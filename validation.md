# Client Metadata Outreach Prioritizer — final validation

**Team T5 | December 4, 2026 | Final product validation**

This app helps a MetaBrainz outreach coordinator decide which ListenBrainz submission-client maintainers to investigate for a recording-identifier pilot. Missing identifiers can signal an opportunity to investigate; they do not prove who caused a gap or what intervention would work. The app organizes aggregate evidence for human review and sends no messages.

**Live app:** [Client Metadata Outreach Prioritizer](https://appapppy-mdilrzqijilc29whq52tc2.streamlit.app/). The live deployment uses the repository’s `main` branch. The repository bundles the complete course sample of 21,276 events, with unused columns removed and account numbers consistently replaced. This is sampled submitted listening data, not all client users, a complete playback history, or the full raw dump. Counts, rates, eligibility, and rankings can differ from full-data results.

The five supplied individual cases appear in full in Section 2. Their original observations are historical evidence and may describe earlier app versions. The final `demo.mov` is included at the repository root. It is encoded at 568 × 320 pixels. A frame audit on December 4, 2026, confirmed a 277-second recording with the app, the README live URL in the browser bar, the opening 3,121 / 2,652 metrics, the scenario-comparison view, and the briefing view visible in sampled frames. Table text is small at normal playback size; no higher-resolution duplicate was found in the checked Desktop, Downloads, or Movies locations. The spoken narration was not independently transcribed. Direct access to the deployment from the final-audit environment did not return app content, so this document does not claim a current independent browser check of the live deployment.

## 1. Design

### Users, research and the decision

The intended user is a coordinator allocating limited investigation effort before proposing a pilot to client maintainers. This role and workflow are a design scenario, not an interview with an actual MetaBrainz employee. The goal is a defensible shortlist and a reproducible comparison, not the highest missing-ID percentage in isolation.

The MetaBrainz ListenBrainz project's [JSON Documentation](https://listenbrainz.readthedocs.io/en/latest/users/json.html) distinguishes the software submitting listens from the media player and distinguishes submitted identifiers from server-resolved mappings. These distinctions support a design judgment: show submitted-ID gaps without blaming a client or claiming that a syntactically valid identifier identifies the correct recording. The project's [Metadata API documentation](https://listenbrainz.readthedocs.io/en/latest/users/api/metadata.html) documents text-based recording lookup and manual mapping. Those are alternatives to investigate alongside client outreach, not validated remedies for this sample. The [course sampling methodology](https://github.com/USC-DSO-576-PS/dataset_listenbrainz/blob/main/sample/README.md) explains uniform random sampling and historical playback within a submission-day dump. Therefore the interface labels sample scope and uses playback dates rather than treating the dump date as the date of every listen.

Nora's case in Section 2 develops these sources and implications in a specific decision. No adoption study, maintainer interview or causal experiment was documented in these supplied cases. Current maintainer activity, willingness, costs and technical feasibility require evidence outside this dataset.

### Comparison with the current tool and practice (R5)

Our Module 3 alternatives note describes no purpose-built report for deciding which submission clients to investigate. The comparison baseline is the manual workflow documented there: pull a relevant ListenBrainz daily-dump subset, filter and aggregate client volume and identifier fields, compare candidates, then consult people with domain knowledge. This is our design assumption about a plausible current practice; we did not interview MetaBrainz staff and do not claim this is their verified workflow.

The named ListenBrainz tools serve adjacent parts of that workflow. The [Core API](https://listenbrainz.readthedocs.io/en/latest/users/api/core.html) returns listens for an individual user, including recent or time-bounded records. The [User History Export API](https://listenbrainz.readthedocs.io/en/latest/users/api/export.html) provides that user's full or time-bounded history and requires that user's authorization token. The [JSON documentation](https://listenbrainz.readthedocs.io/en/latest/users/json.html) distinguishes the submitting client and its submitted recording ID from the player and from server-resolved mappings. From these user-scoped routes and outputs, we infer that the APIs help retrieve or inspect records but do not directly produce a cross-client outreach shortlist; an analyst still needs a dataset covering the comparison population and a separate aggregation step.

For the same screening decision and the same selection, the existing Section 2 audit compares Navidrome with Pano Scrobbler in sample mode, over inclusive UTC playback dates 2005-02-13 to 2026-09-03, with classified importers excluded, a minimum of 100 accounts, 50% reach weight and a 1% scenario target. The independent CSV calculation recorded in Section 3 reports Navidrome at 889 listens, 469 syntactically valid recording IDs (469/889 = 52.7559%), 719 distinct accounts and 318 affected accounts; Pano has 520 listens, 0 valid IDs, 360 distinct accounts and 360 affected accounts. At the 1% target, the recorded approximate/minimum additions are 0/0 for Navidrome and 5/6 for Pano. The committed [`calculation-evidence.json`](cases/tinyu/calculation-evidence.json) records these independent figures and a PASS result. A manual analyst can reproduce the aggregate by applying the same filters and groupings. In the app code, [`views.py`](outreach-app/outreach/views.py) implements shortlist ranks and weight sensitivity, the selected-client scenario table, and aggregate briefing exports.

The manual dump-and-analysis workflow is better when the coordinator needs records outside the bundled sample, arbitrary fields or row-level inspection, or wants to bring in current support reports, release evidence and maintainer knowledge. The app contains a uniform random course sample of 21,276 events, so its shortlist is a reproducible first-pass screen, not a current full-population estimate or evidence that a client caused the missing IDs. For a MetaBrainz outreach coordinator who regularly screens two or three candidates using this sample, we judge the app worth switching to for the first-pass step: it puts the shared selection, ranking basis and scenario evidence in one aggregate comparison and briefing. A coordinator making a final outreach decision still needs the broader source data and human feasibility checks. This is a design judgment, not a claim of observed adoption or user research.

### Why the implemented features fit

| Feature | Decision served | Evidence or design reason |
|---|---|---|
| Shortlist and reach/volume weight | Identify candidates worth investigating | Distinct and affected accounts prevent event volume from being mistaken for people; sensitivity shows the value judgment in the weight. |
| Account floor and importer exclusion | Avoid basing a pilot on a tiny or inappropriate group | Exact classification is inspectable. Unknown types remain unverified; the floor is not an anonymity guarantee. |
| Absent/invalid-ID breakdown | Distinguish kinds of submitted-ID gaps | Different problems may need different investigation; neither category establishes client causation. |
| Client version and weekly evidence | Inspect concentration and observation scope | Unknown versions are disclosed. Unavailable weeks remain gaps, and edge weeks are marked partial. |
| Three scenario measures | Distinguish an approximate count from a threshold | Pano's 1% case requires 5 approximate additions but 6 minimum additions. Achieved coverage makes that mismatch visible. |
| Complete comparison plus individual briefing | Share a reproducible recommendation | All selected candidates and common settings travel together; users can still export one inspected client. |
| Portable sample and locked environment | Make the app usable by reviewers | A fresh environment and deployment need no sibling dataset folder or raw archive. |

The score uses affected-account reach and unusable-ID volume after logarithmic normalization within the complete eligible population. Its explicit weight is a user preference, not a learned probability. The app deliberately does not predict pilot impact, infer maintainer activity, verify every UUID against MusicBrainz, send outreach, or expose event-level downloads. Those actions need additional evidence or authority. The deployed sample supports interaction and exact sample counts at modest size; it does not justify population market shares or current install-base estimates.

Earlier design notes proposed DuckDB and percentile ranking. The implemented app uses Arrow/Parquet batches, exact account sets with a spill path, and the explicit logarithmic score in Section 3. This validation describes the actual source and deployed behavior, not those earlier proposals.

### Work beyond the starting build

The existing case identified CR-03 (threshold interpretation) and CR-04 (incomplete comparison export). The MVP preserves the original nearest-rounded measure and adds achieved coverage and minimum-to-reach counts. It adds complete CSV and Markdown comparison exports, while preserving individual-client exports. CR-02 adds absent/invalid columns to the shortlist. Version-gap ranking and contextual coverage address CR-05/06; all-client sensitivity and the account-distribution view address CR-07/08. The shortlist now labels its outreach status as unverified, addressing CR-09 without claiming an ownership verification that the data do not contain. The public sample launcher, portable run instructions, project dependency lock and redeployment-cache repair address reproducibility. These changes have dedicated regression checks and new live evidence, rather than being credited solely from a feature list.

## 2. Cases

### Case coverage

The five supplied individual cases cover different people and decisions. They include a MetaBrainz screening analyst, an outreach coordinator comparing candidates, a Navidrome version investigator, a Pano maintainer making a support decision, and a coordinator verifying an unknown client label. Together they include difficult cases: a low target that exposes rounding, changing ranks under different priorities, version traffic that does not measure support burden, and a high-ranked label with unverified ownership. All five supplied PDFs are preserved as submitted; Rachel's PDF does not identify an author, so this document does not infer one.

| Supplied case | Person and decision | Evidence and limitation |
|---|---|---|
| Tinyu: Nora | Whether the two-client comparison supports a pilot recommendation | Live Pano/Navidrome evidence, 1% threshold and complete-briefing concern; does not predict impact. |
| Leyna: Morgan | Whether Pano version traffic justifies keeping compatibility support | Live version evidence and official release/issue context; sample listens are not installations or support requests. |
| Zhongze: Alex | Which Navidrome version to investigate first | Live version counts and coverage, with official Navidrome/ListenBrainz context; a truncated version label is not a verified release identity. |
| Gigi: Ana | Which client merits the first diagnostic review under different weights | Live rank comparisons and documented sources; ranking stability at three weights is not a promise of causality or future stability. |
| Supplied Rachel case | Whether to add the unknown `listenbrainz` label to an outreach list | Live unknown classification and external documentation; a top score does not establish ownership or eligibility. |

The source index below supplies clickable links for the preserved Rachel and Zhongze PDFs, whose original pages show URLs but do not contain clickable link annotations. It also points readers directly to the principal sources in the other cases:

- ListenBrainz, [JSON documentation](https://listenbrainz.readthedocs.io/en/latest/users/json.html): client-submitted metadata, client/version fields, and server-resolved mappings.
- ListenBrainz, [Core API](https://listenbrainz.readthedocs.io/en/latest/users/api/core.html): listen submissions; relevant to Rachel's eligibility and submission-context decision.
- Navidrome, [scrobbling documentation](https://www.navidrome.org/docs/usage/features/scrobbling/): ListenBrainz integration; relevant to Alex's version investigation.
- Pano Scrobbler, [releases](https://github.com/kawaiiDango/pano-scrobbler/releases) and [historical issue 488](https://github.com/kawaiiDango/pano-scrobbler/issues/488): release context and an example of a version-specific user report for Morgan's support decision.
- MusicBrainz, [MusicBrainz Identifier](https://musicbrainz.org/doc/MusicBrainz_Identifier): identifiers distinguish database entities, relevant to Ana's diagnosis.
- ListenBrainz, [Metadata API](https://listenbrainz.readthedocs.io/en/latest/users/api/metadata.html): lookup and manual-mapping alternatives, relevant to Nora's comparison.

Each original PDF follows in full, including its source information and genuine live-app screenshots. The original screenshot values and change-request statuses document the app as observed on November 7–8; the subsequent MVP changes are summarized after the cases. A case may propose an investigation without asserting that the software caused a gap or that a maintainer has been contacted.

<!-- INSERT_FIVE_CASE_PDFS -->

### Updated live outcome for Nora

With sample mode, UTC playback dates 2005-02-13 to 2026-09-03, importer exclusion on, minimum accounts 100, reach weight 50%, Pano and Navidrome selected, and target 1%, the repaired comparison reports Pano's approximate additions as 5, achieved coverage about 0.9615%, and minimum additions as 6. Navidrome already exceeds 1%, so both addition measures are zero. The complete comparison briefing now contains both clients even with no inspected client selected. The downloaded live CSV was opened and independently inspected: it contained exactly two client rows, the 1% target, sample mode, playback dates, 5 and 0 approximate additions, 6 and 0 minimum additions, and no account identifier column. It also preserves the common filters. It contains aggregate results rather than account identifiers.

The recommendation after repair is narrower and more useful: the app can document the arithmetic and a two-client comparison, but Nora must still investigate metadata pathways and maintainer feasibility before preferring an intervention. A minimum hypothetical count is not an estimate of a maintainer's impact. The fixes improve the briefing without turning the scenario into causal evidence.

![Updated live scenario comparison, left side](screenshots/mvp-scenario.jpg)

![Same scenario table, scrolled right to show minimum additions](screenshots/mvp-scenario-right.jpg)

![Updated complete comparison briefing](screenshots/mvp-comparison-briefing.jpg)

### Updated outcomes from the other cases

Alex can inspect the new version-gap table sorted by unusable-ID count and see the valid-ID numerator, denominator, computed coverage and sample/date scope together. Morgan can use the same reported-version evidence as an investigation lead, while still consulting actual support requests, release history and operating-system evidence before making a support decision. Ana can compare all eligible client ranks at 0%, 50% and 100% reach weight beside their affected-account and unusable-event counts. Independent counting reproduces the Android/Web reversal in her case. Rachel sees that the list is a screening rank and that outreach status is **Not verified** for every label: the dataset contains no verified ownership directory. No row is labeled outreach-ready merely because it is classified regular.

![Live Navidrome detail and account distribution](screenshots/mvp-distribution.jpg)

![Live Navidrome version gaps sorted by missing IDs](screenshots/mvp-version-gaps.jpg)

![Live ranking comparison, left side](screenshots/mvp-rankings.jpg)

![Live ranking comparison, scrolled right to show the 100% reach column](screenshots/mvp-rankings-right.jpg)

The new account-distribution view directly addresses CR-08. For Navidrome, an independent CSV grouping yields 401 observed accounts with zero unusable-ID listens, 279 with one and 39 with two or more. These sum to 719 distinct accounts; 279 + 39 = 318 affected accounts. This does not represent the full client user population. The aggregate is computed once per account across the selected date range and versions, and the temporary account keys are not displayed or exported.

### Additional workflow checks

The default screen opens with 5 eligible clients and no preselected client. Raising the account minimum to an extreme value returns an explanatory empty result and clears stale selections. Restoring the minimum recovers the shortlist. A two-client briefing can be generated without selecting an inspected client. Source scope, unknown classification and hypothetical-scenario cautions remain visible. These checks concern workflow robustness.

![Live empty-result recovery check](screenshots/mvp-empty.jpg)

## 3. Numbers

### Definitions and counting population

One source row is a submitted listen. Preparation groups accepted events by UTC playback date, normalized submission client, version, internal account key and classification. One prepared row is therefore a group of events, not one unique person. Account identifiers remain private internal keys; public outputs contain only aggregate counts.

| Measure | Definition and units | Correctness condition |
|---|---|---|
| Total listens | Accepted event count in selected playback dates and filters | Matches direct source counting; valid + absent + invalid equals total. |
| Submitted-MBID coverage | Syntactically valid recording-UUID events / all selected events | Same denominator as total; not an identity/existence check. |
| Distinct accounts | Unique valid account keys across the entire selected client/date set | A repeated account counts once per group, not once per day or version. |
| Affected accounts | Unique valid accounts with at least one absent/invalid-ID event | At most distinct accounts; counts across clients are not additive. |
| Unusable-ID volume | Absent plus populated-invalid submitted recording IDs | Complements syntactically valid events; does not measure missing server mappings. |
| Score | w log(1+affected)/log(1+max affected) + (1-w) log(1+unusable)/log(1+max unusable) | Maxima use all eligible clients; a zero maximum contributes zero; sort by score, gap volume, then name. |
| Approximate additions | Nearest integer to min(unusable, max(0, target × total - valid)); ties to even, computed using decimal arithmetic | Preserves the documented original scenario; may fall below the target. At 7% of 150 listens, 10.5 rounds to 10; the minimum needed to reach the target is 11. |
| Achieved coverage | (valid + approximate additions) / total | Describes the rounded hypothetical count, not observed improvement. |
| Minimum additions | Smallest nonnegative integer reaching at least target coverage, capped at unusable events | Exact decimal target arithmetic avoids a false extra addition at integer boundaries. |

A client must be named and meet the chosen distinct-account threshold after filters. Importer exclusion removes exactly classified importer events; unknown labels remain unverified. Invalid account values contribute listens but no reach. Versions inherit parent eligibility; their account counts must not be added across versions to recover client reach.

### Independent audit and measured results

Run `uv run python scripts/validate_mvp.py` from the repository root. This audit independently reads the portable CSV using Python counters and sets, rather than the production adapters, groupings or rank function. It compares the app against those direct counters. Rank expectations use a separately written natural-log calculation; scenario thresholds use exact fractions and an exhaustive integer search. The report is saved in `evidence/mvp-numbers.json`.

| Source sample measure — all events, before eligibility filters | Independent result |
|---|---:|
| Events | 21,276 |
| Syntactically valid recording IDs | 654 |
| Absent IDs | 20,622 |
| Populated-invalid IDs | 0 |
| Distinct accounts | 4,060 |
| Affected accounts | 3,546 |
| Submitted-ID coverage | 3.073886% |

The default eligible-client population is different: 5 clients, 3,121 observed listens and 2,652 unusable-ID events. Do not compare its coverage denominator with the whole-source percentage above. The precise Pano/Navidrome values and the independent 1% calculation appear in the included case. The sample-source SHA-256 is `ac66335410c79c991c3b9609bbe0829789399be056652626119a5497bc84f0ee`.

| Independent comparison | Scope | Result |
|---|---|---|
| Client metrics and rank | Default filters, 5 eligible clients | PASS |
| Account distribution and version gaps | All 5 default eligible clients, including Navidrome 401 / 279 / 39 | PASS |
| All-client ranking comparison | 0%, 50%, and 100% reach; independent score ordering | PASS |
| Client metrics and rank | Importers included, minimum accounts 5, 27 eligible clients | PASS |
| Client metrics and rank | Single playback day 2026-09-03, 5 eligible clients | PASS |
| Empty threshold | Minimum accounts 100,000,000, 0 eligible clients | PASS |
| Version and measured-week metrics | Every default eligible client | PASS |
| Scenario counts and threshold minimality | Every default eligible client at 1%, 75%, 100% | PASS |

Portable-data parity was also checked against the original course sample: every event and measurement field is retained, with a one-to-one account replacement. No inverse lookup is packaged. The source identifier transformation changes source/preparation fingerprints but does not change equality-based counts.

The original live table displayed a 75% target as 70% because percentage precision was too coarse; the table formatting was corrected. Nora's historical screenshot shows Navidrome coverage as 52.7%, while exact counts give 469/889 = 52.7559%; the current table uses finer precision. These are display precision issues, not unexplained differences in event totals. Full-data figures and historical timing claims from earlier build reports are not presented as newly measured public-app results.

### R4: original-publisher independent verification

The original publisher source was the MetaBrainz ListenBrainz incremental archive
`listenbrainz-listens-dump-2828-20261204-000003-incremental.tar.zst`, downloaded on
2026-12-04. The publisher URL was
`https://data.metabrainz.org/pub/musicbrainz/listenbrainz/incremental/listenbrainz-dump-2828-20261204-000003-incremental/listenbrainz-listens-dump-2828-20261204-000003-incremental.tar.zst`.
The recorded download is 938,843,768 bytes and the audit script calculated SHA-256
`8ef9e7880905c1cd2c3b8e45b67d02f18ef1c61f88850af238af28d90ad651b9`. The raw archive
and publisher checksum sidecar were not present in this final checkout, so this pass
does not independently re-check that recorded hash against the publisher's sidecar.
The compressed archive was not unpacked; the raw
`listens/0.listens` member is streamed directly. Because the full member is about
9.56 GB, the permitted verification subset is the first 100,000 records from that
original member. The independent input was the exact copied slice, not the bundled
course sample or an unverified processed file; the app-side capture then prepared
that slice through the normal app flow. The raw archive and slice remain outside
the team repository.

The independent calculation is in `scripts/verify_r4_original.py`. It parses the
nested publisher records, applies its own client normalization, importer exclusion,
UUID check, account sets, log-score ranking, calendar-week grouping, and exact
scenario arithmetic. It does not import `outreach` or any application calculation
function. The app capture is deliberately separate in
`scripts/capture_r4_app_results.py`; `scripts/compare_r4_results.py` compares the
two outputs. Reproduce the audit from the team repository with:

```text
uv run --with zstandard python scripts/verify_r4_original.py --archive /path/to/listenbrainz-listens-dump-2828-20261204-000003-incremental.tar.zst --limit 100000 --write-slice /path/to/r4-slice/0.listens --output evidence/r4-original-audit.json
uv run python scripts/capture_r4_app_results.py --config /path/to/r4-slice-config.toml --client navidrome --compare navidrome "pano scrobbler" --output evidence/r4-app-slice-results.json
uv run python scripts/compare_r4_results.py --independent evidence/r4-original-audit.json --app evidence/r4-app-slice-results.json --output evidence/r4-comparison.json
```

The first command requires the `zstandard` package; the second command runs the
actual Streamlit app through `AppTest`, and the third command writes the complete
comparison output. The JSON files in `evidence/` contain the actual script outputs
and the source hash. All 53 comparison rows passed:

| Main result | Selection and scope | Independent result | App result | Difference | Status and explanation |
|---|---|---|---|---:|---|
| Opening eligible-client metrics | 100,000 original records; UTC 2012-12-21 through 2026-12-03; importers excluded; minimum 100 accounts | 5 clients; 4,576 listens; 3,810 unusable IDs | 5 clients; 4,576 listens; 3,810 unusable IDs | 0 | PASS; direct counts match |
| Opening shortlist counts | Same filters, all five eligible clients | ListenBrainz 1,618/182/182/1,618; Pano 757/319/318/754; Navidrome 1,383/618/294/620; Android 480/206/206/480; Web Scrobbler 338/107/107/338 (total/distinct/affected/unusable) | ListenBrainz 1,618/182/182/1,618; Pano 757/319/318/754; Navidrome 1,383/618/294/620; Android 480/206/206/480; Web Scrobbler 338/107/107/338 | 0 | PASS; every count matches |
| Opening shortlist scores | Same filters, reach weight 50% | ListenBrainz 0.951805; Pano 0.948384; Navidrome 0.928380; Android 0.880370; Web Scrobbler 0.800273 | ListenBrainz 0.951805; Pano 0.948384; Navidrome 0.928380; Android 0.880370; Web Scrobbler 0.800273 | 0 | PASS; displayed scores match independent log-score calculations |
| Opening rank and classification | Reach weights 0%, 50%, and 100% | 0%: ListenBrainz, Pano, Navidrome, Android, Web; 50%: same; 100%: Pano, Navidrome, Android, ListenBrainz, Web; regular list matches for four clients and ListenBrainz unknown | Same ranks and classifications | n/a | PASS; independently calculated order and explicit labels match |
| Client detail and account distribution | Navidrome, same dates and minimum | 763 valid of 1,383; 618 distinct; 294 affected; accounts 324 zero, 110 one, 184 multiple | 763 valid of 1,383; 618 distinct; 294 affected; accounts 324 zero, 110 one, 184 multiple | 0 | PASS; selected-client counts and groups match |
| Version gaps and coverage | Navidrome, all reported versions in the slice | 44 version groups with matching total, valid, missing, distinct, affected, and coverage inputs | Same 44 groups and values; coverage hidden where listens < 5 | 0 | PASS; every version comparison matches the under-five display rule |
| Weekly result | Navidrome, week beginning 2026-11-30 | 1,383 total; 763 valid; 620 missing; 618 distinct; 294 affected; 55.1699% coverage | 1,383 total; 763 valid; 620 missing; 618 distinct; 294 affected; 55.1699% coverage; marked partial | 0 | PASS; the edge week is correctly identified as partial |
| 75% scenario | Navidrome and Pano; same target and exact arithmetic | Navidrome: 274 approximate / 275 minimum / 74.9819% achieved; Pano: 565 / 565 / 75.0330% | Navidrome: 274 / 275 / 74.9819%; Pano: 565 / 565 / 75.0330% | 0 | PASS; independent decimal and ties-to-even calculations match |

The five opening clients were also inspected using three representative original
records each. The inspection retained only playback date, normalized client,
reported version, recording-ID status, and whether an account key was present:
ListenBrainz 3 missing-ID records; Pano Scrobbler 3 missing; Navidrome 2 missing
and 1 valid; ListenBrainz Android 3 missing; Web Scrobbler 3 missing. This supports
the displayed client/version/identifier interpretation without exposing user names
or account keys. These 15 records are representative evidence, not a claim that
15 rows alone prove the aggregate counts, ownership, causation, or outreach
feasibility. These records are from the original publisher subset and are not
records behind the bundled live-app Shortlist. The complete privacy-preserving
inspection is in the
`record_inspection` field of `evidence/r4-original-audit.json`.

For the bundled live-app sample, a separate inspection selected the first three
sample rows encountered for each R7 opening-Shortlist client. It used
`outreach-app/demo-input/listens_20260904.csv` (SHA-256
`ac66335410c79c991c3b9609bbe0829789399be056652626119a5497bc84f0ee`) and retained
only date, normalized client, reported version, recording-ID status, and boolean
account-key presence. ListenBrainz's three inspected rows were missing-ID records
with no reported version; Pano's three were missing-ID records with versions 4.42,
4.42, and 4.38; Navidrome's three were valid-ID records with versions 0.62.0 and
0.63.2. All nine had an account key present. This supports the interpretation of
the actual bundled Shortlist rows without exposing user identifiers. The complete
privacy-preserving sample inspection is in
`evidence/r4-sample-record-inspection.json`.

### Bundled course sample cross-check for the R7 demo

The existing `scripts/validate_mvp.py` was run against the actual bundled
21,276-row course sample with its full observed playback range (UTC 2005-02-13 to
2026-09-03), importer exclusion enabled, minimum 100 accounts, and 50% reach
weight. It independently parses the CSV and calculates counters, ranks, and exact
scenario arithmetic, then compares them with the application's loaded results.
It reproduced the R7 values:

| R7 result | Direct CSV calculation | Application comparison | Difference | Status |
|---|---:|---:|---:|---|
| ListenBrainz rank / listens / affected / score / classification | 1 / 1,090 / 765 / 1.000000 / unknown | 1 / 1,090 / 765 / 1.000000 / unknown | 0 | PASS |
| Pano Scrobbler rank / listens / distinct / affected / valid submitted MBIDs | 2 / 520 / 360 / 360 / 0 | 2 / 520 / 360 / 360 / 0 | 0 | PASS |
| Navidrome rank / listens / distinct / affected / valid MBIDs / coverage | 3 / 889 / 719 / 318 / 469 / 52.7559% | 3 / 889 / 719 / 318 / 469 / 52.7559% | 0 | PASS |
| Pano 1% scenario: approximate / achieved / minimum | 5 / 0.9615% / 6 | 5 / 0.9615% / 6 | 0 | PASS |
| Navidrome 1% scenario: approximate / minimum | 0 / 0 | 0 / 0 | 0 | PASS |

The script reported 21,276 source events, source SHA-256
`ac66335410c79c991c3b9609bbe0829789399be056652626119a5497bc84f0ee`, four query
checks passed, version and weekly checks passed for every default eligible client,
and scenario checks passed at 1%, 75%, and 100%. This is a separate verification
of the bundled sample values used in the R7 demo. It is not R4 independent evidence
under the three final-product rules because `validate_mvp.py` imports application
data-loading and calculation functions. The original-publisher audit above uses a
separate calculator and a different 100,000-record input.

This R4 check establishes parity between the independent calculation and the app
when both use the stated 100,000-record subset from the original publisher archive.
It does not establish that the public deployment's 21,276-row course sample has the
same values as the full publisher dump, and it does not replace a full-dataset
verification. The exact September course-sample source archive was no longer
available at its publisher URL when checked, so the original-source subset is
reported explicitly rather than being presented as the sample's hidden source.

## 4. Tests

### What the suite protects

The suite uses hand-checkable fixtures, public-sample UI flows, independent audits and a simulated deployment update. The **historical MVP baseline** is recorded in `evidence/test-summary.json`: **31 passed, 1 skipped, 0 failures**, from the November 9, 2026 checkout at commit `c9d8b0b` (Python 3.14.7). This is not the final-product test run. The final-product run is dated December 4, 2026, and its 41 passed / 1 skipped result is reported below and on page 50 of this PDF. The skipped integration test requires a separately prepared full dataset; the deployed MVP used the bundled sample. Full-data deployment and arbitrary concurrency are not claimed.

| Risk or property | Test evidence | Why it matters |
|---|---|---|
| Wrong rows, units or date boundaries | January fixture; single-day and cross-month checks; raw/CSV adapter parity | A correct-looking chart can otherwise answer the wrong date/population question. |
| Double-counted reach | Shared accounts across clients/versions; forced spill equals in-memory results | Event totals can be added, but distinct people cannot be recovered by summing subgroup counts. |
| Reconciliation and bad inputs | Missing/invalid ID split; malformed JSON/timestamps; unsupported schema; duplicate inputs | Defective inputs must be counted or rejected explicitly. |
| Cache validity and interrupted preparation | Changed input/rule checks; failed write retains old completed cache | Reusing stale or half-written data can silently change decisions. |
| Ranking and scenario boundaries | Zero maxima, ties, invalid targets; exact fixture counts | Rankings must stay deterministic and estimates remain bounded. |
| Honest milestone interpretation | New exact-fraction regression: 1%, 7%, 50%, 75%, 100% on multiple totals; one fewer addition cannot reach the target | Protects the difference between an approximation and a threshold, including decimal boundaries. |
| Account distribution and all-client sensitivity | New fixture checks plus an independent per-account CSV grouping, and a live-sample UI check for the 401 / 279 / 39 split and Android/Web rank swap | The observed reach distribution and rank changes must be exact and understandable. |
| Complete and private exports | New two-client CSV/Markdown test; source/filter fields; injected private sentinel discarded | The exported evidence must support the comparison without carrying internal identifiers. |
| Usable comparison workflow | New two-client briefing test with no inspected client; individual-client briefing retained | A user should not lose the comparison when preparing a recommendation. |
| Launcher startup smoke test | The isolated launcher test starts the app and reruns after a source timestamp change | This demonstrates startup in that situation; it does not show that removing timestamp-based invalidation is detected. |
| UI edge states | Real bundled sample; extreme account minimum; empty and selection states; no raw-data reads during control changes | Common interactions must work from the packaged repository. |

The seven MVP-specific regression tests are in `outreach-app/tests/test_mvp_regressions.py`. The account-distribution audit and all-client ranking cross-check are in `scripts/validate_team_findings.py`, with aggregate results in `evidence/team-findings.json`. Two older UI tests were repaired to prepare and use the bundled sample rather than depending on a neighboring dataset/cache; that fixture repair is distinguished from new test coverage. Existing Module 10 gap tests were retained. Historical starting-build tests are described in `BUILD_FINDINGS.md`; they are not credited as new MVP work.

### R3: evidence that tests catch calculation errors

The main results used in the opening screen and supplied cases include eligible-client counts and listen totals; client rankings, scores, account counts and coverage; version counts and gaps; and scenario additions, achieved coverage, and minimum additions. Weekly totals and the small-group rule were checked as well. A new opening-screen test checks 5 eligible clients, 3,121 listens, and 2,652 listens without a usable recording MBID.

On December 3, 2026, a clean checkout at commit `ac981eb` reported **40 passed, 1 skipped in 12.38s**. The skipped test requires separately prepared full data. In a disposable copy, we introduced one error at a time; 18 checks failed for the intended mistake. They covered eligible clients, totals, missing IDs, account counts, coverage, score and rank, version counts and gaps, weekly counts, scenario additions and thresholds, achieved coverage, decimal tie rounding, account distribution, and the small-group and chart rules. The original code passed. Full captured output is in `evidence/r3-mutation-output.txt`; the R3 appendix in `validation.pdf` shows failing-output excerpts and commands. This is historical mutation evidence from that commit, not a mutation run in the final hand-in audit.

These checks cover results in the opening view and supplied cases. The December 3 mutation run preceded the final video. The December 4 frame audit saw the opening 3,121 / 2,652 metrics, shortlist rows, a scenario comparison, and a briefing; those displayed results are covered by the listed mutation checks and the separate bundled-sample audit. The audio was not transcribed. R3 does not replace the separate original-data check required by R4.

### R6: Hardening report

**Heavy everyday use.** We exercised the shortlist and client detail through repeated AppTest reruns, changing ranking weights, client selections and comparisons in different orders, then raising the account minimum to an extreme value and restoring it. No exceptions occurred; the empty shortlist explained how to recover. The suite also checks that control reruns do not reopen raw data files. Browser rendering, network latency and extended concurrent use were not measured.

**Unusual selections.** A minimum of 100,000,000 accounts produced an explicit empty-result message, and lowering it to 5 restored the candidates. A reversed date interval raised `start/end: start must be on or before end; choose an inclusive UTC range`. An unknown client returned an empty detail result. UI tests cover an invalid minimum and its retained valid value; a nonnumeric entry was not typed into Streamlit's number control.

**Tiny groups.** In the default sample, Navidrome has 42 version labels; 26 have one or two listens. The week beginning 2026-07-06 has one listen and a raw coverage rate of 100%. The current app applies the team's R9 policy: coverage for groups with fewer than five listens is hidden, the listen count remains visible, and the row is labeled “Coverage hidden (under 5 listens)” beside an explanation that one listen can change the rate sharply. `outreach-app/tests/test_r6_tiny_group_hardening.py` checks 1, 2, 4, 5 and 100-listen version/week groups, retained counts and caution notes, and the weekly chart's denominator tooltip. Rates at five or more listens remain visible. This is a display safeguard, not a statistical confidence threshold.

**Data problems.** The prepared sample manifest records 21,276 accepted rows, zero rejected rows, 847 listens with no reported client, 18,814 with no reported version, 654 valid recording UUIDs, 20,622 absent recording IDs and zero populated invalid IDs. It warns that the sample's source submission interval is unknown and that `archivetune` is retained as an unverified client label. Existing preparation tests exercise malformed JSON, duplicate source files, overlapping source intervals, missing/invalid identifiers, aliases and cache invalidation. Because this sample has no submission-end metadata, it cannot establish whether a playback timestamp exceeds the source interval; the app reports the missing interval instead of asserting that check.

**Consistency (December 3 R6 run).** For Navidrome, 469 valid UUID listens + 420 absent IDs + 0 populated invalid IDs = 889 total listens. The weekly listen totals sum to the same client total for the selected dates. The prepared sample reconciles 21,276 parsed records with 21,278 physical CSV lines, including the header and quoted multiline record. The final video was not available and the hosted app could not be browser-checked during that R6 run. The later December 4 checks and their remaining limits are recorded below.

The December 3 clean-checkout run was from `outreach-app` at `ac981eb`: `./.venv/bin/python -m pytest -q`. Result: **40 passed, 1 skipped in 12.38s**; the skip requires separately prepared full data. The R6 synthetic-group regression tests passed **2/2**. Full observations and command notes are in `outreach-app/R6-hardening.md`. These are dated historical results.

### Final hand-in checks — December 4, 2026

On the final code checkout, `UV_CACHE_DIR=/private/tmp/t5-uv-cache uv run --locked python -m pytest -q` from `outreach-app` reported **41 passed, 1 skipped in 22.72s**. The skip requires a separately prepared full dataset. The README's two root-level audit commands were also run: `uv run --locked python scripts/validate_mvp.py` reproduced the 21,276-row bundled-sample source hash and passed its four default/importer/single-day/empty-threshold query checks, version/week checks, and scenario checks at 1%, 75%, and 100%; `uv run --locked python scripts/check_case.py` reported the independent aggregate check passed and reproduced the case figures. Both commands emitted Arrow CPU `sysctlbyname` permission warnings in this environment, but completed successfully.

The README launch command was also started successfully with `uv run --locked streamlit run streamlit_app.py --server.headless true`; Streamlit reported the app at `http://localhost:8501`. The process was then stopped normally.

The 53-row R4 result in `evidence/r4-comparison.json` was checked against the committed independent audit, app capture, selection settings, and the R4 summary in this document. All 53 stored rows report PASS. The original 938 MB publisher archive and its extracted slice were not present in this checkout, so the raw-source audit was not rerun on December 4; use the publisher URL and commands in Part 3 to reproduce it.

The hosted app could not be independently opened from this audit environment. A direct request redirected to Streamlit's internal `/-/login` path and then repeated redirects, without returning the app page. This does not establish that the public app requires sign-in; the team supplied current browser screenshots, and the video frame audit shows the app page. However, app interactions and current deployed results were not independently verified in this run.

The five supplied case PDFs in pages 5–31 contain screenshots dated November 7–8, as stated on page 4. The supplemental screenshots on pages 32–39 provide follow-on evidence for some outcomes, but they are not a complete verified set of final-live-app case screenshots. For example, the shortlist in page 37 uses “Without usable MBID,” while the current app screenshot supplied by the team says “Without usable submitted MBID.” This audit did not obtain a final-live-app screenshot for every case with that case's selections visible. That final case-evidence check remains outstanding.

### Reproduce and interpret the evidence

From the repository root, run `uv sync --locked`, then `uv run python scripts/validate_mvp.py` and `uv run python scripts/validate_team_findings.py`. For the test suite, change into `outreach-app` and run `uv run python -m pytest -q`. The ZIP excludes `.venv`, private prepared data, secrets, raw archives and caches. A recipient can recreate the environment and sample preparation from committed files.

The live checks and unit/integration results establish the tested sample behavior and key arithmetic; they do not establish current maintainer activity, UUID semantic accuracy, causal effects, arbitrary data-size limits, Windows execution or high-concurrency performance.

#### Subsequent team-supplied final-live screenshots

After the December 4 final hand-in check recorded on PDF page 50, the team supplied six Chrome screenshots captured on December 4 with the hosted app URL visible. They are preserved at full resolution under `evidence/final-live-screenshots/` and reproduced on PDF pages 51-56. Page 51 shows the current shortlist and its five ranked clients. Pages 52-56 support the five supplied cases: Nora's Pano/Navidrome 1% coverage comparison; Morgan's Pano version-gap table; Alex's Navidrome version-gap table; Ana's ranking comparison across reach weights; and Rachel's ListenBrainz detail with unknown classification. These are team-supplied screenshots, not a browser session independently captured by this audit. Their visible controls and results are evidence of the displayed state; they do not establish maintainer activity, defect status, causal impact, or feasibility of outreach. The audit environment still could not independently interact with the hosted deployment.
