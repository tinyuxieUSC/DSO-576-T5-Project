# Team T5 — response to MVP feedback (working draft)

This is a working document, not the final response letter. Open items and proposed choices must be resolved and checked against the final live app and submission PDFs before hand-in. The professor's feedback numbers and order are retained below.

## Required items

**R1.1(a):** The live Shortlist identifies the bundled sample as listens submitted on one day and distinguishes that day from the selectable playback-date range. Client detail repeats the same scope beside the coverage calculation. Check the live app's opening screen and select Navidrome on Client detail.

**R1.1(b):** Weekly total and unusable-ID bars no longer stack; each represents its own count. Check Client detail → Weekly playback evidence. The chart test is `test_weekly_bars_do_not_stack_and_use_plain_language`.

**R1.1(c):** The Shortlist now uses “Client classification” and “Outreach status”; the weekly chart legend uses “Total listens” and “Without usable recording MBID.” Detail table headers were also given plain labels. Check these on the live app. Additional final-screen review is needed.

**R2.1(a):** Entering a minimum below 5 displays the valid minimum retained for the results. With the previous minimum at 100, entering 1 says the app is keeping 100. Check the live app and `test_invalid_minimum_accounts_keeps_previous_results_and_explains_value`.

**R2.1(b):** When filters remove a selected client, a persistent notice identifies the client, the affected selections, active filters, and last displayed account count. Selecting Web Scrobbler in both controls and raising the minimum to 400 produces the notice. See `test_filter_removals_are_explained_and_persist_across_reruns`.

**R3.1:** The R3 supplement to part 4 of `validation.pdf` lists the opening-view and case main results and shows failing-test excerpts after deliberate calculation errors in a disposable copy. The full captured outputs are in `evidence/r3-mutation-output.txt`. The updated suite reported 39 passed and one skipped in 43.15 seconds; the skipped test needs separately prepared full data. Results shown only in a separate demonstration are outside this report's evidence. R4's original-data verification is separate.

**R4.1: OPEN.** The independent audit currently starts with the bundled course sample, which does not by itself establish equality to the publisher's original 2026-09-03/04 daily file. A different original daily dump is available locally, but it cannot be represented as the original file underlying the app. Obtain the matching original file or another input permitted by the instructions, implement the independent check, and document its provenance and command.

**R4.2(a): OPEN.** Show the independent result beside the final app result for each main result and explain all differences in part 3 of the final `validation.pdf`.

**R4.2(b): OPEN.** Inspect and describe several records behind the opening shortlist, using the permitted original-data evidence and preserving privacy.

**R5.1(a)–(b): OPEN.** Part 1 needs a specific same-decision comparison with what an outreach coordinator uses today, what the app adds, and where the other tool or practice is better. The team must assess the proposed user and claims.

**R6.1(a)–(e): OPEN.** Part 4 needs the five hardening categories: heavy everyday use, unusual selections, tiny groups, data problems, and consistency. For each, record what was tried, what was found, and the fix or evidenced inherent limit. Existing tests and the live R2/R9 checks provide partial evidence but do not complete this report.

**R7.1: OPEN.** Record a new demo of the final live app, with its address bar shown, and include the actual video file as directed in the assignment. No final video is claimed here.

**R8.1(a): COMPLETE IN REPOSITORY.** Removed internal hand-in directions from README and `validation.pdf`, corrected the outdated R3 test count in the PDF, and stated the demo evidence limit as a report scope boundary. The report remains labeled MVP validation because it documents the MVP evidence; it does not claim that the separate final demo or other open rubric items are complete.

**R8.1(b): COMPLETE.** The code uses exact decimal arithmetic with ties to even for approximate additions. Local regression tests pass, including the 7%-of-150 boundary (10 approximate additions; 11 minimum additions). On the live scenario comparison, Pano at a 1% target reports 5 approximate additions, 0.9615% achieved coverage, and 6 minimum additions; Navidrome already exceeds the target and reports zero. The current report's formula and Nora example agree with those results. The live sample does not contain the 7%-of-150 fixture, so that exact tie is verified by the local regression test.

**R8.1(c): COMPLETE IN REPOSITORY.** The launcher test passes after an input timestamp refresh. A new mutation test removes the timestamp cache key and confirms the app then reports the stale prepared input. The validation report now describes both checks accurately. The full suite reports 39 passed, 1 skipped; rerun after the final merge.

**R9.1:** In Client detail, version and weekly coverage for fewer than five listens is hidden while the number of listens remains visible. The screen explains the rule. On the live app, Navidrome version 0.60.2 has 3 listens and hidden coverage; version 0.63.0 has 5 listens and 40% coverage. `test_small_group_coverage.py` checks 1, 2, 4, 5 and 100 listens and weekly coverage. Verify again on the final deployment.

## Optional items

The following are current observations for the team to review; no final decision or reason is attributed to the team without its review.

**O1 — Submitted identifiers:** The Shortlist does not yet explicitly label its counts “submitted.” OPEN; decide whether to clarify the tile and exported results.

**O2 — Other identifiers:** The application does not currently report the extra identifiers in each client's rows. OPEN; team decision and reason needed.

**O3 — Combined reach:** The comparison warns that account counts are not additive; it does not show combined distinct reach. OPEN; team decision and reason needed.

**O4 — Briefing and export:** The requested verified-status, one-day submission, other-identifier and date-format improvements have not all been checked. OPEN; review each and record what was done or the team's reason.

**O5 — Score explanation:** The score formula is displayed; the requested worked example has not been verified. OPEN; team decision and reason needed.

**O6 — Client detail extras:** The requested release grouping, version-account counts, loading progress, per-account identifier table and sidebar shortcut need separate verification. OPEN; record the team's decisions for each.

**O7 — Rows excluded by each step:** The requested per-step breakdown has not been implemented or verified. OPEN; team decision and reason needed.

**O8 — Layout:** The requested narrower scenario table has not been verified at 1,400 pixels. OPEN; team decision and reason needed.

**O9 — Several daily files:** The live app uses one bundled daily sample. Multi-day submission comparison has not been built or verified. OPEN; team decision and reason needed.
