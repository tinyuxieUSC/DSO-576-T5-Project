# Team T5 — response to MVP feedback (working draft)

This is a working document, not the final response letter. Open items and proposed choices must be resolved and checked against the final live app and submission PDFs before hand-in. The professor's feedback numbers and order are retained below.

## Required items

**R1.1(a):** The live Shortlist identifies the bundled sample as listens submitted on one day and distinguishes that day from the selectable playback-date range. Client detail repeats the same scope beside the coverage calculation. Check the live app's opening screen and select Navidrome on Client detail.

**R1.1(b):** Weekly total and unusable-ID bars no longer stack; each represents its own count. Check Client detail → Weekly playback evidence. The chart test is `test_weekly_bars_do_not_stack_and_use_plain_language`.

**R1.1(c):** The Shortlist now uses “Client classification” and “Outreach status”; the weekly chart legend uses “Total listens” and “Without usable recording MBID.” Detail table headers were also given plain labels. Check these on the live app. Additional final-screen review is needed.

**R2.1(a):** Entering a minimum below 5 displays the valid minimum retained for the results. With the previous minimum at 100, entering 1 says the app is keeping 100. Check the live app and `test_invalid_minimum_accounts_keeps_previous_results_and_explains_value`.

**R2.1(b):** When filters remove a selected client, a persistent notice identifies the client, the affected selections, active filters, and last displayed account count. Selecting Web Scrobbler in both controls and raising the minimum to 400 produces the notice. See `test_filter_removals_are_explained_and_persist_across_reruns`.

**R3.1:** The R3 supplement to part 4 of `validation.pdf` lists the opening-view and case main results and shows failing-test excerpts after deliberate calculation errors in a disposable copy. The full captured outputs are in `evidence/r3-mutation-output.txt`. A clean checkout at commit `ac981eb` reported 40 passed and one skipped; the skipped test needs separately prepared full data. The final video was not yet available for review, so any additional result it uses must be checked after the video is completed. R4's original-data verification is separate.

**R4.1: OPEN.** The independent audit currently starts with the bundled course sample, which does not by itself establish equality to the publisher's original 2026-09-03/04 daily file. A different original daily dump is available locally, but it cannot be represented as the original file underlying the app. Obtain the matching original file or another input permitted by the instructions, implement the independent check, and document its provenance and command.

**R4.2(a): OPEN.** Show the independent result beside the final app result for each main result and explain all differences in part 3 of the final `validation.pdf`.

**R4.2(b): OPEN.** Inspect and describe several records behind the opening shortlist, using the permitted original-data evidence and preserving privacy.

**R5.1(a): DRAFT RESPONSE READY.** Section 1 of `validation.md` and page 2 of `validation.pdf` identify the intended user as a MetaBrainz outreach coordinator who regularly screens two or three candidates in the bundled sample. They explain why the app is worth switching to for that repeatable first-pass screen and briefing, while stating that final outreach still needs broader data and human feasibility checks. This is a design judgment, not a claim of observed adoption.

**R5.1(b): DRAFT RESPONSE READY.** The same page compares the app with the team's documented manual ListenBrainz daily-dump workflow and names the ListenBrainz Core API, User History Export API and JSON documentation. It uses the existing independent CSV results for the same Navidrome/Pano selection and 1% target, explains what the app adds, and says when manual analysis and human evidence are better. The manual workflow is labeled as a team design assumption, not verified staff practice; no new live-app result or test run is claimed.

**R6.1(a)–(e):** Part 4 now records the five hardening categories, what was tried, findings, and fixes or data limits. The R6 addendum is also in `outreach-app/R6-hardening.md`. The current app retains the team's R9 rule that hides coverage below five listens while keeping the counts and caution visible; `test_r6_tiny_group_hardening.py` checks that behavior for version and weekly groups. A clean checkout at commit `ac981eb` reported 40 passed and one skipped; the skipped test needs separately prepared full data. The live hosted app was not browser-checked during this run.

**R7.1: OPEN.** Record a new demo of the final live app, with its address bar shown, and include the actual video file as directed in the assignment. No final video is claimed here.

**R8.1(a): OPEN.** Remove the remaining notes to the team from the final `validation.pdf` and README once all required files have been assembled.

**R8.1(b): PARTIAL.** The code on main changes approximate scenario additions to exact decimal arithmetic with ties to even; the case of 7% of 150 gives 10 approximate additions and 11 minimum additions. The regression test passes locally. Verify the live deployment and ensure the final report matches the implementation.

**R8.1(c): OPEN.** Remove or accurately revise the “deployment update recovery” claim in the final report unless a test is shown to fail when the timestamp fix is removed.

**R9.1:** In Client detail, version and weekly coverage for fewer than five listens is hidden while the number of listens remains visible. The screen explains the rule. On the live app, Navidrome version 0.60.2 has 3 listens and hidden coverage; version 0.63.0 has 5 listens and 40% coverage. `test_small_group_coverage.py` checks 1, 2, 4, 5 and 100 listens and weekly coverage. Verify again on the final deployment.

## Optional items

**O1 — Submitted identifiers.** We clarified the Shortlist tile and column as "Without usable submitted MBID" and its scatter axis as listens without a usable submitted MBID. The opening limitation explains that these are client-submitted identifiers and that ListenBrainz may resolve recordings on its server. See the live Shortlist and `outreach-app/outreach/views.py`. The downloadable CSV still uses the field name `missing_recording_mbid`; its limitations metadata describes submitted identifiers. A missing submitted MBID must not be interpreted as an unresolved server mapping.

**O2 — Other identifiers.** We did not add a breakdown of release or artist MBIDs, ISRCs, Spotify IDs or text-only rows. The portable app retains the five fields needed for the current recording-MBID screening measure, and those other fields are not available in that input. Expanding the retained data and validating additional measures would be a separate change; the existing coverage measure must not be read as evidence that a client sends no other identifiers. See `outreach-app/demo-input/README.md` and Client detail's coverage explanation.

**O3 — Combined reach.** We did not add a union of affected accounts or the incremental reach of the second client. This would require a distinct-account union under the same filters, rather than adding the individual account counts. The comparison and briefing instead warn that counts are not additive. See Scenario comparison and Briefing, and `NONADDITIVE` in `outreach-app/outreach/views.py`. This warning avoids a false total but does not provide the requested combined reach.

**O4 — Briefing and export.** We retained aggregate CSV and Markdown downloads and included a limitations statement explaining that identifiers are submitted by clients and may be resolved by the server; selected playback dates appear in the export metadata. The Shortlist marks outreach status as not verified, but the exported columns do not carry that status. The downloads also do not provide the requested per-client other-identifier breakdown, and we have not verified that every exported date is formatted without Python object notation. We did not expand the export for those suggestions; confirm ownership separately before outreach and use the on-screen sample-scope statement when interpreting the export. See Briefing and `export_table` / `briefing_markdown` in `outreach-app/outreach/views.py`.

**O5 — Explaining the score.** We retained the formula, the statement that the score is a screening aid rather than a probability, and the ranking comparison at 0%, 50% and 100% reach weight. The Shortlist notes that these use the same eligible population and filters; changing eligibility can change the normalization and scores. We did not add the requested numerical worked example beside the score; the formula and weight comparison support sensitivity inspection but require the reader to calculate an example. See Shortlist → Compare rankings across reach weights and the formula in Client detail.

**O6 — Client detail extras.** We kept reported version labels as free text rather than grouping them into inferred releases, because a reported label is not a verified release identity. The full version table includes account metrics, while the compact "Version gaps" table shows listens, missing IDs and coverage rather than accounts. The client-level account-distribution table reports zero, one and two-or-more unusable-ID listens per account; it is not the requested always/sometimes/never identifier table. A sidebar selector chooses a client, but we do not claim it automatically opens the detail tab. There is a general query spinner and an initial sample-preparation message; a separate first-load client-detail progress message was not added. See the sidebar, Client detail and `outreach-app/app.py` / `outreach-app/outreach/views.py`. We retained these existing views to avoid treating free-text labels as verified releases and to keep the current aggregate interface; the omitted additions remain possible future enhancements.

**O7 — Rows excluded by each step.** We did not add a step-by-step exclusion waterfall. The opening view reports source-event scope and eligible-client results, and the provenance and quality panel gives source preparation information. A waterfall would need explicitly ordered, non-overlapping filter counts under the current settings; the existing totals should not be presented as that breakdown. See Shortlist and Source provenance, quality, and methodology.

**O8 — Layout polish.** We retained the scenario comparison table and the separate scenario chart. The table includes minimum additions, but we have not established that every column fits without horizontal scrolling at a 1,400-pixel window. We did not claim the requested layout change: users can scroll the table to the minimum-additions column. See Scenario comparison.

**O9 — Several daily files.** We did not build a multi-day submission comparison for the final live app. The bundled input is a sample of one submission day, while the date filter selects playback dates, which can span years. Additional publisher daily files and a validated submission-day comparison would be needed before drawing a multi-day trend. See the opening sample-scope caption and `outreach-app/demo-input/README.md`.
