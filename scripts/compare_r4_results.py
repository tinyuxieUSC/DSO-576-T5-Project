"""Compare the independent R4 report with values captured from the app."""
import argparse
import json
import math
from pathlib import Path


def close(left, right):
    return left is not None and right is not None and math.isclose(float(left), float(right), rel_tol=1e-9, abs_tol=1e-9)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--independent", type=Path, required=True)
    parser.add_argument("--app", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    independent = json.loads(args.independent.read_text())
    app = json.loads(args.app.read_text())
    app_tables = app["tables"]
    shortlist = {item["client"]: item for item in app_tables["shortlist"]}
    results = []
    expected_opening = {
        "eligible_clients": len(independent["eligible_clients"]),
        "observed_listens": sum(item["total_listens"] for item in independent["eligible_clients"].values()),
        "unusable_submitted_mbids": sum(item["missing_recording_mbid"] for item in independent["eligible_clients"].values()),
    }
    observed_opening = {
        "eligible_clients": len(shortlist),
        "observed_listens": sum(item["total_listens"] for item in shortlist.values()),
        "unusable_submitted_mbids": sum(item["missing_recording_mbid"] for item in shortlist.values()),
    }
    results.append({"main_result": "opening eligible-client metrics",
                    "independent_result": expected_opening, "app_result": observed_opening,
                    "difference": None, "status": "PASS" if expected_opening == observed_opening else "FAIL",
                    "explanation": "same original-record slice, date range, importer exclusion, and account minimum"})
    for client, expected in independent["eligible_clients"].items():
        observed = shortlist[client]
        for field in ("total_listens", "with_recording_mbid", "missing_recording_mbid",
                      "invalid_recording_mbid", "distinct_accounts", "affected_accounts", "coverage"):
            left = expected[field]
            if field == "with_recording_mbid":
                right = observed["total_listens"] - observed["missing_recording_mbid"]
            else:
                right = observed[field]
            difference = float(right) - float(left)
            results.append({"main_result": f"shortlist {client} {field}",
                            "independent_result": left, "app_result": right,
                            "difference": difference,
                            "status": "PASS" if close(left, right) else "FAIL",
                            "explanation": "same filters and 100,000 original records"})
        results.append({"main_result": f"shortlist {client} score at reach weight 0.5",
                        "independent_result": next(item["score"] for item in independent["ranking"]["0.5"] if item["client"] == client),
                        "app_result": observed["score"],
                        "difference": observed["score"] - next(item["score"] for item in independent["ranking"]["0.5"] if item["client"] == client),
                        "status": "PASS" if close(next(item["score"] for item in independent["ranking"]["0.5"] if item["client"] == client), observed["score"]) else "FAIL",
                        "explanation": "independent log-score calculation matches the displayed score"})
        results.append({"main_result": f"shortlist {client} classification",
                        "independent_result": expected["client_type"], "app_result": observed["client_type"],
                        "difference": None, "status": "PASS" if expected["client_type"] == observed["client_type"] else "FAIL",
                        "explanation": "same explicit regular-client list; other labels remain unknown"})
    sensitivity = {item["client"]: item for item in app_tables["ranking_sensitivity"]}
    for weight, column in (("0.0", "rank_0"), ("0.5", "rank_50"), ("1.0", "rank_100")):
        expected = {item["client"]: item["rank"] for item in independent["ranking"][weight]}
        observed = {client: item[column] for client, item in sensitivity.items()}
        results.append({"main_result": f"ranking at reach weight {weight}",
                        "independent_result": expected, "app_result": observed,
                        "difference": None,
                        "status": "PASS" if expected == observed else "FAIL",
                        "explanation": "independent log score and app rank order match"})
    expected_dist = independent["account_distribution"]
    observed_dist = {"zero": app_tables["account_distribution"][0]["Zero"],
                     "one": app_tables["account_distribution"][0]["One"],
                     "multiple": app_tables["account_distribution"][0]["Two or more"]}
    results.append({"main_result": "navidrome account distribution", "independent_result": expected_dist,
                    "app_result": observed_dist, "difference": None,
                    "status": "PASS" if expected_dist == observed_dist else "FAIL",
                    "explanation": "same account grouping and selected client"})
    app_versions = {item["client_version"]: item for item in app_tables["versions"]}
    version_ok = set(app_versions) == set(independent["versions"])
    for version, expected in independent["versions"].items():
        observed = app_versions.get(version, {})
        fields_ok = all(close(expected[field], observed.get(field))
                        for field in ("total_listens", "with_recording_mbid", "missing_recording_mbid",
                                      "distinct_accounts", "affected_accounts"))
        if expected["total_listens"] >= 5:
            fields_ok = fields_ok and close(expected["coverage"], observed.get("coverage"))
        else:
            fields_ok = fields_ok and (not observed.get("coverage") == observed.get("coverage"))
        version_ok = version_ok and fields_ok
    results.append({"main_result": "navidrome version counts and coverage inputs",
                    "independent_result": {v: {k: r[k] for k in ("total_listens", "with_recording_mbid", "missing_recording_mbid", "coverage")}
                                           for v, r in independent["versions"].items()},
                    "app_result": {v: {k: r[k] for k in ("total_listens", "with_recording_mbid", "missing_recording_mbid", "coverage")}
                                    for v, r in app_versions.items()},
                    "difference": None, "status": "PASS" if version_ok else "FAIL",
                    "explanation": "raw coverage is compared to displayed coverage where listens >= 5; app hides smaller rates by documented rule"})
    app_week = app_tables["weeks"][0]
    expected_week = next(iter(independent["weeks"].values()))
    week_ok = all(close(expected_week[field], app_week[field])
                  for field in ("total_listens", "with_recording_mbid", "missing_recording_mbid",
                                "distinct_accounts", "affected_accounts", "coverage"))
    results.append({"main_result": "navidrome weekly total and coverage inputs",
                    "independent_result": expected_week, "app_result": app_week,
                    "difference": None, "status": "PASS" if week_ok else "FAIL",
                    "explanation": "same inclusive playback slice; the app labels the edge week partial"})
    app_scenarios = {item["client"]: item for item in app_tables["scenarios"]}
    scenario_ok = True
    for client in app_scenarios:
        expected = independent["scenarios"]["0.75"][client]
        observed = app_scenarios[client]
        for field in ("total_listens", "with_recording_mbid", "coverage", "target_coverage",
                      "additional_tagged_listens", "minimum_additions_to_target", "achieved_coverage"):
            right = observed["total_listens"] * observed["coverage"] if field == "with_recording_mbid" else observed[field]
            scenario_ok = scenario_ok and close(expected[field], right)
    results.append({"main_result": "75% scenario additions and achieved coverage",
                    "independent_result": {c: independent["scenarios"]["0.75"][c] for c in app_scenarios},
                    "app_result": app_scenarios, "difference": None,
                    "status": "PASS" if scenario_ok else "FAIL",
                    "explanation": "same selected clients, target, and exact decimal/half-even formulas"})
    report = {"source_scope": independent["source"], "selection": independent["selection"],
              "comparison_count": len(results), "results": results,
              "all_pass": all(item["status"] == "PASS" for item in results)}
    rendered = json.dumps(report, indent=2, sort_keys=True, default=str)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(rendered + "\n")
    print(rendered)


if __name__ == "__main__":
    main()
