# R6 hardening check record

Checked December 3, 2026 after pulling the latest `main`, against its portable sample data. These are local checks; the hosted Streamlit page could not be opened with the available browser tool. `validation.pdf` was intentionally skipped at the user's request.

## Heavy everyday use

- Final run of `./.venv/bin/python -m pytest -q` from `outreach-app`: **43 passed, 1 skipped in 9.59s**. The skip is `test_full_mode_ui`, because there is no prepared full-mode cache.
- Ran a local Streamlit `AppTest` interaction sequence in a different order: changed the reach slider, chose three comparison clients, disabled importer exclusion, set the minimum to 100,000,000, then restored it to 5. No Streamlit exceptions occurred. The huge minimum produced the app's explicit “No named clients meet these filters” message; lowering it restored 27 eligible choices.
- Existing `test_app_interactions` and `test_ui_controls_do_not_read_raw_sources` exercise shortlist selection, comparisons, sliders, a high minimum, and reruns without raw-file reads.
- I did not exercise every control in a real browser or measure browser/network latency.

## Unusual selections

- A minimum of 100,000,000 returned a clear empty-result message and recovered after resetting to 5; no exception occurred.
- `DataFilters(end, start)` rejected a reversed range with: `start/end: start must be on or before end; choose an inclusive UTC range`.
- Looking up `__not_a_client__` returned an empty version result rather than an error.
- Existing tests cover invalid configuration values and an empty-result query. The AppTest UI check did not type nonnumeric text into the integer control; Streamlit's number input itself constrains that interaction.

## Tiny groups

- With the opening sample defaults (all observed playback dates, importers excluded, minimum 100 accounts), the shortlist had 5 clients and 3,121 listens. Navidrome had 889 listens from 719 accounts.
- Navidrome's version detail has 42 labels; **26 labels have one or two listens**. The week beginning **2026-07-06** has one listen and 100% raw coverage.
- The pulled `main` already includes the team's R9 handling: `coverage_evidence` hides rates for groups under five listens, keeps their listen counts, and labels those rows “Coverage hidden (under 5 listens)”. A nearby caption explains why. I preserved this existing behavior.
- Added `test_r6_tiny_group_hardening.py`. It uses synthetic version and week groups with 1, 2, 4, 5, and 100 listens to check that low-count rates are hidden, counts and caution notes remain, rates at five or more remain visible, and the weekly chart tooltip includes the denominator and caution.

## Data problems

- The prepared sample manifest reports 21,276 accepted rows, 0 rejected rows, 0 duplicate input files, 847 listens with an unreported client, 18,814 listens with an unreported version, 654 valid recording UUIDs, 20,622 absent recording IDs, 0 populated invalid IDs, and 0 observed unknown-account listens.
- The manifest warns that the sample's submission interval is unavailable and warns that the importer-like `archivetune` label is retained as unverified/unknown. These warnings are in the provenance/quality expander. The sample input has 21,276 parsed records over 21,278 physical CSV lines (header and quoted multiline record included).
- Existing preparation tests cover malformed JSON, duplicate files, overlapping source intervals, missing/invalid values, aliases, interrupted writes, and cache invalidation. The dataset overview flags that a daily submission file contains old playback times and that future playback timestamps can occur; this sample manifest has no source interval, so it cannot establish whether a timestamp is after the publisher's submission end.
- I did not claim that the sample is free of duplicate event rows, nor did I re-download or inspect the unavailable original daily publisher file.

## Consistency

- For Navidrome, the displayed component counts reconcile: 469 valid UUID listens + 420 absent IDs + 0 populated invalid IDs = 889 total listens.
- The weekly aggregation's listen totals sum to the client total for the selected date range.
- Existing UI tests assert fixture metrics, scenario outputs, and export contents. This check did not compare the app with `validation.pdf` or the demo video, which were outside the requested check.

## Commands and outputs

Test suite:

```text
cd outreach-app
./.venv/bin/python -m pytest -q
43 passed, 1 skipped in 9.59s
./.venv/bin/python -m pytest -q tests/test_r6_tiny_group_hardening.py
2 passed in 0.40s
```

The AppTest and data checks were run as inline Python scripts using `streamlit.testing.v1.AppTest`, `load_config`, `open_prepared`, `get_client_metrics`, `get_version_metrics`, and `get_weekly_metrics`. The values recorded above are their printed outputs. A new UI regression test checks that both section warnings appear and the tables retain listen counts. No live browser check was available through the current browser tool.

## Deployment

The R6 changes are the check record and its regression test; the low-count display policy is already in the pulled app code. The live deployment was not checked or updated in this run.
