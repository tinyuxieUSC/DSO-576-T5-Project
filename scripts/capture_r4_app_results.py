"""Capture the app's displayed values for the R4 original-data slice.

This is intentionally separate from verify_r4_original.py.  It exercises the
Streamlit app and records its displayed tables; it is not the independent
calculator.
"""
import argparse
import json
import os
import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest


def records(table, columns=None):
    frame = table.value.copy()
    if columns:
        frame = frame[[column for column in columns if column in frame.columns]]
    frame = frame.where(frame.notna(), None)
    return frame.to_dict(orient="records")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--client", default="navidrome")
    parser.add_argument("--compare", nargs="*", default=["navidrome", "pano scrobbler"])
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output_path = args.output.resolve()
    sys.argv = ["app.py", "--config", str(args.config), "--mode", "full"]
    app_path = Path(__file__).resolve().parents[1] / "outreach-app" / "app.py"
    os.chdir(app_path.parent)
    app = AppTest.from_file(str(app_path), default_timeout=60).run()
    if app.exception:
        raise SystemExit("app exception: " + "; ".join(str(item.value) for item in app.exception))
    if not app.selectbox:
        raise SystemExit("app did not render the client selector; captions=" + repr([item.value for item in app.caption]))
    app.selectbox[0].set_value(args.client).run()
    if app.multiselect:
        app.multiselect[0].set_value(args.compare).run()
    output = {"metrics": [(item.label, item.value) for item in app.metric],
              "captions": [item.value for item in app.caption], "tables": {}}
    for table in app.dataframe:
        columns = set(table.value.columns)
        if {"rank", "client", "total_listens"} <= columns:
            output["tables"]["shortlist"] = records(table)
        elif {"rank_0", "client"} <= columns:
            output["tables"]["ranking_sensitivity"] = records(table)
        elif {"Zero", "One", "Two or more"} <= columns:
            output["tables"]["account_distribution"] = records(table)
        elif "client_version" in columns and "total_listens" in columns:
            output["tables"]["versions"] = records(table)
        elif "week_start" in columns:
            output["tables"]["weeks"] = [row for row in records(table)
                                           if isinstance(row.get("client"), str)]
        elif "target_coverage" in columns:
            output["tables"]["scenarios"] = records(table)
    rendered = json.dumps(output, indent=2, sort_keys=True, default=str)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(rendered + "\n")
    print(rendered)


if __name__ == "__main__":
    main()
