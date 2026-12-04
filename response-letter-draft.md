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
