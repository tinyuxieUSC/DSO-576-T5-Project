"""Verify app-facing aggregates from an original ListenBrainz dump slice.

This script deliberately does not import the application.  It reads the
publisher's nested-JSON archive through zstandard/tar streaming, applies the
documented filters, and calculates counts, ranks, version/week detail, and
scenario values with its own counters and formulas.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, ROUND_CEILING, ROUND_HALF_EVEN
import hashlib
import json
import math
from pathlib import Path
import re
import tarfile

import zstandard


UUID = re.compile(r"^[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}$")
IMPORTERS = {
    "listenbrainz lastfm importer v2",
    "listenbrainz archive importer",
    "takeout importer script",
    "node-red plex import",
    "https://github.com/blakealvarez/ytmusic-listenbrainz-importer",
}
REGULAR = {"navidrome", "pano scrobbler", "web scrobbler", "listenbrainz android", "roon"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(4 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def raw_member(archive: Path):
    handle = archive.open("rb")
    decompressor = zstandard.ZstdDecompressor()
    stream = decompressor.stream_reader(handle)
    tar = tarfile.open(fileobj=stream, mode="r|")
    for member in tar:
        if member.name.endswith("/listens/0.listens"):
            return handle, stream, tar, tar.extractfile(member)
    raise ValueError("archive contains no listens/0.listens member")


def archive_metadata(archive: Path) -> dict:
    handle = archive.open("rb")
    decompressor = zstandard.ZstdDecompressor()
    stream = decompressor.stream_reader(handle)
    tar = tarfile.open(fileobj=stream, mode="r|")
    values = {}
    try:
        for member in tar:
            name = member.name.rsplit("/", 1)[-1]
            if name in {"SCHEMA_SEQUENCE", "START_TIMESTAMP", "END_TIMESTAMP"}:
                values[name] = tar.extractfile(member).read().decode().strip()
            if len(values) == 3:
                break
    finally:
        tar.close()
        stream.close()
        handle.close()
    return values


def events_from_archive(archive: Path, limit: int):
    handle, stream, tar, raw = raw_member(archive)
    try:
        for number, line in enumerate(raw, 1):
            if number > limit:
                break
            event = json.loads(line)
            metadata = event.get("track_metadata", {})
            additional = metadata.get("additional_info", {})
            if not isinstance(metadata, dict) or not isinstance(additional, dict):
                raise ValueError(f"record {number}: malformed metadata object")
            timestamp = float(event["timestamp"])
            played = datetime.fromtimestamp(timestamp, timezone.utc).date()
            client = str(additional.get("submission_client") or "").strip().casefold() or "NOT_REPORTED"
            version = str(additional.get("submission_client_version") or "").strip() or "NOT_REPORTED"
            account = event.get("user_id")
            account = str(account) if isinstance(account, int) and account > 0 else None
            submitted = additional.get("recording_mbid")
            submitted = submitted.strip() if isinstance(submitted, str) else ""
            status = "valid" if UUID.fullmatch(submitted) else ("missing" if not submitted else "invalid")
            yield {"date": played, "client": client, "version": version,
                   "account": account, "status": status}
    finally:
        raw.close()
        tar.close()
        stream.close()
        handle.close()


def write_slice(archive: Path, output: Path, limit: int):
    output.parent.mkdir(parents=True, exist_ok=True)
    handle, stream, tar, raw = raw_member(archive)
    try:
        with output.open("wb") as target:
            for number, line in enumerate(raw, 1):
                if number > limit:
                    break
                target.write(line)
    finally:
        raw.close()
        tar.close()
        stream.close()
        handle.close()
    metadata = archive_metadata(archive)
    for name, value in metadata.items():
        output.parent.joinpath(name).write_text(value + "\n")


def aggregate(events, start=None, end=None, exclude_importers=True, minimum=100, group=None):
    groups = defaultdict(lambda: {"total_listens": 0, "valid": 0, "missing": 0,
                                  "invalid": 0, "accounts": set(), "affected": set(),
                                  "first": None, "last": None})
    for event in events:
        if start and event["date"] < start or end and event["date"] > end:
            continue
        if exclude_importers and event["client"] in IMPORTERS:
            continue
        if group == "date":
            grouped_value = event["date"].isoformat()
        elif group == "week":
            grouped_value = (event["date"] - timedelta(days=event["date"].weekday())).isoformat()
        else:
            grouped_value = event[group] if group else None
        key = (event["client"], grouped_value) if group else event["client"]
        result = groups[key]
        result["total_listens"] += 1
        result[event["status"]] += 1
        result["first"] = event["date"] if result["first"] is None else min(result["first"], event["date"])
        result["last"] = event["date"] if result["last"] is None else max(result["last"], event["date"])
        if event["account"] is not None:
            result["accounts"].add(event["account"])
            if event["status"] != "valid":
                result["affected"].add(event["account"])
    rows = {}
    for key, result in groups.items():
        row = {"total_listens": result["total_listens"], "with_recording_mbid": result["valid"],
               "absent_recording_mbid": result["missing"], "invalid_recording_mbid": result["invalid"]}
        row["missing_recording_mbid"] = row["absent_recording_mbid"] + row["invalid_recording_mbid"]
        row["coverage"] = row["with_recording_mbid"] / row["total_listens"]
        row["distinct_accounts"] = len(result["accounts"])
        row["affected_accounts"] = len(result["affected"])
        client_name = key[0] if group else key
        row["client_type"] = "regular" if client_name in REGULAR else "unknown"
        row["first_play_date"] = result["first"].isoformat()
        row["last_play_date"] = result["last"].isoformat()
        if group:
            row[group] = key[1]
            rows.setdefault(key[0], {})[key[1]] = row
        else:
            rows[key] = row
    if group:
        return {client: values for client, values in rows.items()}
    return {client: row for client, row in rows.items()
            if client != "NOT_REPORTED" and row["distinct_accounts"] >= minimum}


def ranked(metrics, reach_weight=0.5):
    max_reach = max((row["affected_accounts"] for row in metrics.values()), default=0)
    max_gap = max((row["missing_recording_mbid"] for row in metrics.values()), default=0)
    scored = {}
    for client, row in metrics.items():
        reach = math.log1p(row["affected_accounts"]) / math.log1p(max_reach) if max_reach else 0
        gap = math.log1p(row["missing_recording_mbid"]) / math.log1p(max_gap) if max_gap else 0
        scored[client] = reach_weight * reach + (1 - reach_weight) * gap
    order = sorted(scored, key=lambda client: (-scored[client], -metrics[client]["missing_recording_mbid"], client))
    return [{"rank": i, "client": client, "score": scored[client]} for i, client in enumerate(order, 1)]


def account_distribution(events, client, start, end):
    counts = defaultdict(int)
    for event in events:
        if event["client"] == client and start <= event["date"] <= end and event["account"] is not None:
            counts[event["account"]] += int(event["status"] != "valid")
    return {"zero": sum(value == 0 for value in counts.values()),
            "one": sum(value == 1 for value in counts.values()),
            "multiple": sum(value > 1 for value in counts.values())}


def scenarios(metrics, target):
    result = {}
    target_decimal = Decimal(str(target))
    for client, row in metrics.items():
        required = max(Decimal(0), target_decimal * row["total_listens"] - row["with_recording_mbid"])
        approximate = min(Decimal(row["missing_recording_mbid"]), required).to_integral_value(rounding=ROUND_HALF_EVEN)
        minimum = min(row["missing_recording_mbid"], max(0, int(required.to_integral_value(rounding=ROUND_CEILING))))
        result[client] = {"total_listens": row["total_listens"],
                          "with_recording_mbid": row["with_recording_mbid"],
                          "coverage": row["coverage"],
                          "target_coverage": float(target_decimal),
                          "additional_tagged_listens": int(approximate),
                          "achieved_coverage": (row["with_recording_mbid"] + int(approximate)) / row["total_listens"],
                          "minimum_additions_to_target": minimum}
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--limit", type=int, default=100_000)
    parser.add_argument("--write-slice", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.write_slice:
        write_slice(args.archive, args.write_slice, args.limit)
    events = list(events_from_archive(args.archive, args.limit))
    if not events:
        raise SystemExit("no events read")
    start, end = min(e["date"] for e in events), max(e["date"] for e in events)
    metrics = aggregate(events, start, end, True, 100)
    selected_client = "navidrome"
    representatives = []
    for client in [row["client"] for row in ranked(metrics)]:
        chosen = [event for event in events if event["client"] == client][:3]
        representatives.extend(
            {"playback_date": event["date"].isoformat(), "client": event["client"],
             "version": event["version"], "recording_mbid_status": event["status"],
             "account_present": event["account"] is not None}
            for event in chosen
        )
    report = {
        "source": {"archive": args.archive.name,
                   "publisher_url": "https://data.metabrainz.org/pub/musicbrainz/listenbrainz/incremental/"
                                    "listenbrainz-dump-2828-20261204-000003-incremental/"
                                    "listenbrainz-listens-dump-2828-20261204-000003-incremental.tar.zst",
                   "sha256": sha256(args.archive), "records_read": len(events),
                   "scope": "first N records in publisher listens/0.listens"},
        "selection": {"playback_start": start.isoformat(), "playback_end": end.isoformat(),
                      "exclude_importers": True, "minimum_accounts": 100, "reach_weight": 0.5},
        "eligible_clients": metrics,
        "ranking": {str(weight): ranked(metrics, weight) for weight in (0.0, 0.5, 1.0)},
        "selected_client": selected_client,
        "account_distribution": account_distribution(events, selected_client, start, end),
        "versions": aggregate(events, start, end, True, 100, "version").get(selected_client, {}),
        "weeks": aggregate(events, start, end, True, 100, "week").get(selected_client, {}),
        "scenarios": {str(target): scenarios(metrics, target) for target in (0.01, 0.75, 1.0)},
        "record_inspection": representatives,
    }
    rendered = json.dumps(report, indent=2, sort_keys=True, default=str)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n")
    print(rendered)


if __name__ == "__main__":
    main()
