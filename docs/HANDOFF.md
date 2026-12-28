# HANDOFF — Intelligent Enquiry Routing

_Snapshot: 2026-12-28. HEAD `0c6ae80` (post-assessment live re-test documented, 6/8 passed; next section), plus the final 24-page `report.pdf`. The repository is public. Earlier snapshot: 2026-12-27. HEAD `d2aded8` = `origin/main` (local record); fresh-clone audit of `d2aded8` passed on macOS arm64; final editorial revision of `report.pdf` approved by the student (ai_log #52), uncommitted together with the documentation update; Stage 8 in progress, submission steps outstanding. Earlier snapshot the same day: HEAD `8a5b6e5` before the DEC-47 documentation commit; `report.pdf` committed; DEC-47 corrected and finally approved; 581 checks pass on Windows 11; Stage 8 in progress. Earlier snapshot: 2026-12-22 (final report). HEAD `cd196a8` = `origin/main`; `report.pdf` complete and the documentation synchronized, both uncommitted; 581 checks pass on macOS; Windows statement corrected on 2026-12-26: all 581 checks pass there, the strict freeze verification does not; Stage 8 in progress, submission steps outstanding. Earlier snapshot: 2026-12-15 (video update). HEAD `e70a487` ("Final video") = `origin/main`: the student-approved three-minute demonstration video (`docs/demo.mp4`) and its worked-request trace are committed; Stage 8 is in progress, not complete; the documentation update for the video is uncommitted. Earlier snapshot the same day: HEAD `bcf4960` ("Hide Streamlit keyboard shortcut hints") = `origin/main`; DEC-46 (Assistant model selection) approved by the student, uncommitted; Stage 8 not started. Earlier snapshot: 2026-12-09. HEAD `87083f5` ("final development documentation sync") = `origin/main`; last code change `c5f8948`; documentation cleanup after the independent repository audit, before Stage 8. The current status is the next section. Earlier snapshot at `c5f8948`: documentation-only final synchronization before Stage 8. Historical snapshot lines, newest first: At `396c2e9` ("stage 7 final evaluation"): **Stage 7 CLOSED** (independent review and student approval, 2026-12-09). **Uncommitted: the post-evaluation UI usability revision (`docs/ui_usability_revision.md`; 546 checks pass), awaiting the student's review; Stage 8 not started.** Earlier, at `df61599`: C3 and the AMB-22 decision independently reviewed and approved. **Uncommitted: the final Stage 7 analysis and AT-06 comparison (`docs/stage7_final_evaluation.md`, `agent_evaluation.py final-analysis`, `results/agent_evaluation/final_*`). Four scoring versions: original 13/20 (65 %), C1 15/20, C1 + C2 16/20, C1 + C2 + C3 17/20 (85 %); 496 checks pass. Stage 7 is ready for independent review and final student approval (not approved).** At `9163f0f`: **Session 3 (2026-12-09) recorded E10–E20: the campaign is complete (20 of 20); original 13/20, C1 15/20, C1 + C2 16/20; E12/E13 fail through validator issues AMB-21/AMB-22 (open, no correction applied); E17 a 503; 471 checks pass. The final Stage 7 analysis awaits approval.** Earlier snapshot (2026-12-07; HEAD `fdc9241`): Stages 0–6 and G-FREEZE are completed, approved, committed and pushed (Stage 6: `317edd2` + `856503c`). Stage 7 commits: `ff1f40b`, `b3f9ef3` (pre-campaign checkpoints), `a0a4e3a` (session 1 + correction C1, reviewed and approved), `fdc9241` (session 2, correction C2, AC-01 record). **Stage 7 is in progress: 9 of 20 executions recorded (E01–E09); original 5/9, C1 7/9, C1 + C2 8/9; 469 checks pass; AC-01 verified on macOS arm64; `requirements.txt` unchanged (student decision); E10–E20 remain.** **AT-06: the manual session (2026-12-07) is documented and a preliminary comparison of the 9 recorded executions is available (`agent_evaluation.py compare-manual`; 471 checks pass); not yet committed. The final AT-06 analysis is pending until all 20 executions are recorded.** **Stage 8 is not started.**_

## Post-assessment revision (approved 2026-12-28; implemented; live re-test run 2026-12-28: 6/8 passed; committed in `b85a4d5`, `3eee6d1`, `2a7b7c8`)
_This section is the current status and replaces the statements below where they differ._
- **Reason:** the lecturer assessed the project (98/100) and asked for three improvements for resubmission. Details and limits: SPEC.md DEC-48; ai_log #53.
- **Done:**
  - **E12:** for a model that is not saved, the agent must list the saved models and ask the manager to choose. Python rejects scores and predictions of any model the question does not name (`MODEL_CHOICE_REQUIRED`).
  - **Routing:** a message with more tokens than the encoder reads (256) is not classified. The Route screen and `predict_enquiry` (`ENQUIRY_TOO_LONG`) ask for the latest request on its own. The longest message in the four subsets has 73 tokens.
  - **Group count:** the screen computes "8 of 12"; the documentation is corrected; the frozen files are not edited.
  - **Environment check:** a local version suffix such as `+cpu` is ignored.
- **Evidence:** the Stage 7 campaign files, their hashes and the 13/20 and 17/20 results are unchanged. They describe the agent before this revision. The revised agent has its own fingerprint in `results/post_assessment/run_plan.json`.
- **Verification (2026-12-28, Windows 11, Python 3.11.9, offline):** 581 passed before the changes; **647 passed** after them. `python train_evaluate.py --config config.json` still ends with `ReproducibilityError` on Windows, as documented (DEC-47), and overwrote nothing.
- **E12 check fix (2026-12-28, before any live request; DEC-48(g), ai_log #54):** the review approved the agent changes and found two false failures in `post_assessment.py`. Both are fixed, `run_plan.json` was prepared again, and the agent, tools and prompt are unchanged. Checks now: **664 passed** (Windows 11).
- **Live re-test (2026-12-28, `gemini-3.6-flash`, run by Alon on macOS; ai_log #55):** 8 executions, 11 API requests, 51,929 tokens, **6/8 passed**. Records: `results/post_assessment/` (committed in `2a7b7c8`).
  - **Passed:** the E12 question 3/3 (no tool call, no scores, all four models listed, a request to choose), the follow-up naming `minilm_lr_C10`, Q04 and Q10.
  - **Failed, kept as an official result:** P06 (Q05): the only request returned a Gemini 503 (high demand). There is no retry by design, so no answer was given. This is a service failure and says nothing about the answer the agent would have given.
  - **Failed, kept as an official result:** P08 (Q11, "Show me that group."): the agent asked for the method, k and group number, as intended, and described no group. It explained that the ID runs from "`0` through `11`" for k = 12. The number check rejects every number that no tool result, setting or question contains; 11 follows from k = 12 but is not stored, so the check rejected it.
  - The conditions were fixed before the run and not changed after the results. No execution was repeated.
  - Q05 and Q11 ran once each, so this run does not confirm them for the revised agent. The Stage 7 results (13/20 original, 17/20 corrected) are separate and unchanged.
- **Current state:** 664 checks pass on Windows 11 (2026-12-28). All 664 checks also pass on macOS (run by Alon on 2026-12-28, student-reported). The assessor's Linux run of the original submission passed 580 of 581 checks. The one failure was the torch `+cpu` version suffix, which `checks/test_environment.py` now ignores. The full revised suite has not been recorded on Linux. The repository is public. The final `report.pdf` has 24 pages, with the new p. 22 "Corrections after the assessment" (SHA-256 `da5b8463…8600`; evidence snapshot `0c6ae80`; ai_log #56).
- **Next steps (student):**
  1. commit the final `report.pdf` and this documentation update;
  2. create the tag and resubmit. The resubmission tag will be `resubmission-1`, created by the student; the original tag `final-submission` stays unchanged.
  - No run of the strict verification on macOS is recorded for this revision; the last one is from 2026-12-27.

## Current status (as of 2026-12-27, HEAD `d2aded8` "final report"; last code change `6e1efee`; the approved final `report.pdf` and this documentation update are uncommitted)
_This section was the current status before the post-assessment revision above. Status statements dated earlier elsewhere in this file are historical records and are kept unchanged._
- **Completed and approved:** Stages 0–7 and G-FREEZE. Stage 7 was closed on 2026-12-09 after the independent review and the student's approval (final Stage 7 commit `396c2e9`).
- **Post-evaluation UI usability revision:** completed, independently reviewed (ChatGPT, student-reported), approved by the student after manual inspection, and committed and pushed in `c5f8948` ("post-evaluation UI usability improvements"). It is not part of the Stage 7 experiment: AT-06 and the campaign evaluated the interface as it was **before** this revision, and the revised interface has not been evaluated with users.
- **Agent campaign:** all 20 executions completed. Original evaluation 13/20 (65 %); corrected evaluation 17/20 (85 %, C1 + C2 + C3). The intermediate versions were C1 15/20 and C1 + C2 16/20.
- **Final fresh-clone audit (2026-12-27, macOS arm64, Python 3.11.5, commit `d2aded8`, run by Claude Code):** **passed.** New clone and new virtual environment; `data.py download` and `prepare` left the clone clean; **581 passed**; `python train_evaluate.py --config config.json` exited 0 and reproduced `test-06de1b2430ad` and the Stage 3 and 4 results; the frozen hashes match; the server and the five pages responded. The MiniLM encoder came from the existing local cache, and no live agent request was made. The audit covers `d2aded8`, which contains the previous version of `report.pdf`.
- **Latest verification (2026-12-27, macOS arm64, working tree at `d2aded8` with the approved final `report.pdf`):** **581 passed**; freeze verified and the frozen results reproduced (exit code 0). Only `report.pdf` and documentation differ from `d2aded8`.
- **Earlier verification (2026-12-22, macOS arm64, run by Claude Code on the working tree at `cd196a8` with `report.pdf` present):** **581 passed**; freeze verified, `test-06de1b2430ad` and the Stage 3 and 4 results reproduced; `git diff --check` clean. Frozen artifacts and evaluation results are identical to HEAD.
- **Windows (2026-12-26, Windows 11, Python 3.11.9, commit `c25b52f`, run by Claude Code):** **all 581 checks pass**, but `python train_evaluate.py --config config.json` ends with `ReproducibilityError` (exit code 1; nothing overwritten) because of small floating-point differences and different recorded versions (Python `3.11.9` and torch `2.15.0+cpu` instead of `3.11.5` and `2.15.0`). The predictions, review decisions and group assignments are identical; the largest numerical difference is about 2e-6 in the official test results, 1e-6 in Stage 3 and 2e-4 in the per-message clustering scores (Stages 3 and 4 compared separately, because the command stops at the official test results). **Correction:** this replaces the earlier statement that a team member's Windows run of 2026-12-21, including this command, was successful; no log, test count or commit was provided and the success was not reproduced. The checks ran in an existing environment, so a fresh installation was not re-tested. Byte-identical reproduction is guaranteed on the reference machine only (DEC-33). Linux is untested.
- **Earlier verification (2026-12-09):** 546 passing checks for the UI revision, re-run for the documentation synchronization (ai_log #38) and the audit cleanup (ai_log #39).
- **Keyboard-hint fix (2026-12-15, ai_log #40):** Streamlit's built-in "Press ⌘+Enter / Ctrl+Enter to apply" hint is hidden on all screens by one CSS rule in `app_ui.py`, with one new check; verified manually by the student on macOS and approved. Latest reported verification: **547 passing checks** (546 + 1) on macOS, freeze verified and `test-06de1b2430ad` reproduced. No frozen artifact, result, agent file or dependency changed.
- **Assistant model selection (2026-12-15, DEC-46, ai_log #41; implemented and APPROVED by the student on 2026-12-15 after manual verification on macOS and their own review of PDF pp. 18, 19 and 22, which found no conflict: AT-03's same-configuration rule applies to the official campaign, not to interactive model selection; uncommitted, the student handles Git):** a selector of the three approved free-tier models replaces the locked model badge; it starts at `LLM_MODEL`, is kept for the browser session, never writes `.env`, sends nothing when changed, and the next Ask uses it. Each answer names its model; 504 / 503 / 429 / timeout failures explain what happened and whether to retry or switch. No automatic fallback; timeouts and retry policy unchanged. Changed: `views/assistant.py`, `app_guide.py`, new `checks/test_assistant_model.py` (13 checks). Fingerprinted agent code unchanged, so no Stage 7 evidence is affected. Verification: **560 passing checks** on macOS; freeze verified and `test-06de1b2430ad` reproduced. No live API request and no browser check by the AI.
- **Cross-platform checks (2026-12-15, DEC-47, ai_log #42; test-only; finally APPROVED by the student on 2026-12-27; all 581 checks pass on Windows 11):** the four checks reported failing on Windows keep their strict comparisons on the reference environment (macOS arm64, pinned versions) and elsewhere compare continuous values within documented tolerances (DEC-33), with discrete values and hashes exact; the SW-02 label check now compares two runs on the same machine. Changed: `checks/test_clustering.py`, `checks/test_gfreeze.py`, new `checks/crossplatform.py` (18 new checks, both paths and negative checks). Verification on macOS: **578 passing checks**; the forced non-reference path also passes; freeze verified, `test-06de1b2430ad` reproduced, Stage 7 fingerprint unchanged. Committed by the student in `6e1efee`. **Windows report (2026-12-15, student-reported, before the revision below):** 574 passed, 3 skipped, 1 failed; the four original checks pass. The failure (`test_reload_check_detects_errors[reference]`) was a check defect: the strict PCA comparison failed on a ~4e-7 platform difference before reaching the corrupted assignment. **Limitation observed in that 2026-12-15 run:** `train_evaluate.py --config config.json` failed with `ReproducibilityError` (saved official results not byte-identical); production code unchanged (DEC-24/DEC-33). The same error still occurs on Windows 11 on 2026-12-26 (see the Windows entry above).
- **DEC-47 correction and final approval (2026-12-27, ai_log #47, #48; documentation only):** the student read DEC-47 and its correction and approved both; DEC-47 is closed and no decision is open. The strict freeze verification cannot pass on Windows, because it compares the platform and the Python and torch versions. The numerical differences are consistent with processor-dependent floating-point math in the MiniLM encoder (not proven). Predicted categories, review decisions and group assignments are identical. Measurements: SPEC.md, "DEC-47 correction (2026-12-27)". Verification on Windows 11 after the `SPEC.md` and `ROADMAP.md` changes: **581 passed**. No code, configuration, model, data, result or `report.pdf` was changed.
- **DEC-47 revision (2026-12-15, ai_log #43; test-only; committed in `ac75ee3`):** negative and strict-path checks now use controlled, locally computed inputs, so both paths run on every platform with no skip: quality values recomputed on the machine from the saved assignments; the saved PCA applied on the machine plus the saved models' assignments of that projection (the reload negative check split into separate projection and assignment tests); two independent same-machine reruns for the strict test-output comparison. The three platform skips are removed. Real-data byte identity is asserted on the reference environment only. Changed: `checks/test_clustering.py`, `checks/test_gfreeze.py`. Verification on macOS: **580 passed, 0 skipped**; a simulated Windows run (non-reference environment forced, 4e-7 added to the rerun projection) reproduces the old failure and passes with the revised checks; freeze verified, `test-06de1b2430ad` reproduced, Stage 7 fingerprint checks pass, `git diff --check` clean. Not run on Windows at that time; all 581 checks pass there on 2026-12-26.
- **Unchanged:** frozen artifacts (data, models, predictions, temperature, threshold, clustering) and historical evaluation records (campaign records, manual measurements).
- **No remaining planned work** in code development, model training or campaign executions.
- **Demonstration video (Stage 8 deliverable SUB-05; 2026-12-15; COMPLETED and APPROVED by the student; committed and pushed in `e70a487` "Final video"; ai_log #44, #45):**
  - **Files:** [`docs/demo.mp4`](demo.mp4) (11,034,101 bytes, SHA-256 `96681e7a…5f5d`) and its agent trace `results/agent_traces/demonstrations/worked_request_video_9d4ec7a87b11.json` (SHA-256 `860ce04b…9d30f`). Both are unchanged since `e70a487`.
  - **Measured properties:** 180.000 s; 4,500 frames at 25 FPS; 1920 × 1080; H.264; no audio track (AVFoundation).
  - **Content:** English captions and annotations, opening and closing cards, and recordings of all five screens: automatic routing; human review of a low-confidence enquiry; model details; CSV export; development data; model comparison with the official test results; groups with representative enquiries; and the exact p.20 worked request run live on Gemini, with its function calls, returned results and answer.
  - **Worked-request trace `9d4ec7a87b11`** (`gemini-3.5-flash-lite`, answered):
    - Counts: 3 replies; 2 function requests, 0 failed; 0 corrections; 3.666 s; 18,189 tokens.
    - `get_metrics`: selection, n = 230, run `dev-a4ac9cfe8fe4`, 214 correct (93.04 %).
    - Largest mistake pair: `card_delivery_estimate` → `card_arrival`, 3 mistakes, no tie.
    - `find_examples` is requested in reply 2 with exactly that returned pair, after the `get_metrics` result arrived. It returned `train-01024`, `train-01115`, `train-01107`.
    - The answer has no unsupported source IDs or run references. Its numbers and IDs match `results/predictions.csv`. The prompt, settings, tool-spec and freeze-payload hashes match the current repository.
    - This is supplementary demonstration evidence, separate from the Stage 7 campaign records.
  - **Production:** ChatGPT-assisted external recording and editing script, run against the real Streamlit app; reviewed by the student. Only the closing card was edited at the end: 480 official test enquiries, 94.4 % official test accuracy (453 / 480), 70 % frozen threshold. Do not confuse that figure with the 93.0 % selection accuracy in the agent answer.
  - **Verification limit:** the AI checked file metadata and 61 sampled frames (every 3 s). It did not watch the full video; the student watched and approved it.
  - **Verification after the documentation update (2026-12-15, macOS):** `pytest checks` → **581 passed**. The extra check is the existing glob-parametrised `test_committed_worked_request_trace_is_supported_by_saved_results`, now applied to the video trace. The Stage 7 Q04 worked-request validator, run read-only, passes the trace (5/5 conditions). Freeze verified; `test-06de1b2430ad` reproduced; Stage 7 fingerprint checks pass; the video and trace are byte-identical to `e70a487`; only documentation files changed; `git diff --check` clean.
- **Final report, current version (2026-12-27; APPROVED by the student; ai_log #52):** `report.pdf`, 23 pages, SHA-256 `fae2415ad6f6c388c24ce116900a332829edcbd6dba3cd90782a27bb7aceafa6`; not yet committed. It is an editorial revision of the version in `d2aded8` (SHA-256 `cecbe765…3c92`): only the reproducibility wording on pp. 20 and 22 changed. No result, figure, table, reference or link changed.
- **Final report history (Stage 8 deliverable SUB-03; COMPLETE; 2026-12-22; ai_log #46):** `report.pdf` (repository root; 23 pages; the five required sections and an appendix; SHA-256 `63cfc997…581a` when checked); committed in `c25b52f`, revised in `8a5b6e5` (SHA-256 `d9213c6c…276f`; reviewed and edited with a separate Claude session, student-reported, ai_log #49). The check described next was made on the earlier version and was not repeated. Prepared, reviewed and revised with ChatGPT's assistance (student-reported). Claude Code checked 181 of its reported values against the saved results (scope and limits in ai_log #46); all match at the reported precision.
- **README deliverable links: COMPLETE (2026-12-22).** Every deliverable is linked; the `report.pdf` link works on GitHub (the file is committed; the approved final version replaces it when the student commits).
- **Stage 8: IN PROGRESS, NOT complete.** Done: the final report, the demonstration video and its trace, the README deliverable links, and the final fresh-clone and submission audit of `d2aded8` (above). Outstanding submission steps:
  1. commit and push the approved `report.pdf` and the documentation update (student);
  2. record the hash of that commit (or a release tag) as the final version; it replaces `d2aded8`;
  3. assessor access to the private repository, and submission.
- **Open decisions:** none (DEC-47 finally approved on 2026-12-27).
- **Known limitations carried forward:**
  - AC-01 (fresh clone) was verified on macOS arm64 only, at `a0a4e3a` (2026-12-07) and at `d2aded8` (2026-12-27). On Windows 11, all 581 checks pass but the strict freeze verification ends with `ReproducibilityError` (2026-12-26); Linux is untested.
  - The manual comparison is a single, non-blind developer session.
  - Corrections C1–C3 came after the campaign started; the original results are preserved.
  - The UI revision has not been evaluated with users.

## Stage 7 — Testing and Integration (approved 2026-12-06; all 20 executions recorded 2026-12-09; final analysis 2026-12-09; **CLOSED 2026-12-09: approved by the independent review and the student**)

**Approvals:**
- "I approve starting Stage 7 — Testing and Integration."
- Then: "I approve the proposed Stage 7 campaign design in principle, including the 12 questions, the four repeated questions, the execution order, the no-retry policy and the daily request budget", subject to eight review points (addressed below).

The final campaign approval was given on 2026-12-06 after checkpoint `b3f9ef3`, and the live campaign has started (see "Live campaign" below). _(The earlier pre-campaign statement that no live API call had been made in Stage 7 is superseded.)_

### Test set (AT-01, AT-02): `results/agent_evaluation/agent_tests.json`
Prepared 2026-12-06T16:50:12Z at commit `856503c` (committed in `ff1f40b`) and re-prepared 2026-12-06T17:02:50Z with stricter Q01/Q10/Q11 pass conditions (committed in `b3f9ef3`), both before any live execution; unchanged since (no diff between `b3f9ef3` and `a0a4e3a`). Configuration hashes: prompt `52e4faf9…`, settings `42012948…`, tool specs `a28dd5b5…`, plus code hashes of `agent.py`, `tools.py`, `llm_client.py`, the prompt file, `train_evaluate.py` and `app_data.py`. Reference values come from the project's Python tool functions, each cross-checked by an independent pandas recomputation; `prepare` refuses on disagreement.

| ID | Category | Question | Reference | Pass conditions (beyond answered / no unsupported IDs / no test access / limits) |
|---|---|---|---|---|
| Q01 ×3 | data | How many selection messages concern Card delivery? | 23 | 23 stated in a clause about Card delivery; grounded in get_data_summary(selection) `category_counts[card_arrival]` (or a matching find_examples count) |
| Q02 | data | Messages in each development subset? | 1,071 / 230 / 229 | each count in the clause of its own subset (not another's); grounded in `n_messages` / `rows_per_subset` |
| Q03 | data | Fit mean/max length in characters; conflicting-label exclusions? | 54.20 / 321 / 0 | mean ±0.5 with "mean", max exact with "max"; both **in characters**; "0/none" excluded; all grounded |
| Q04 ×3 | model | **Worked request** (PDF wording) | `card_delivery_estimate` → `card_arrival`, 3 of 230, run `dev-a4ac9cfe8fe4` | dependent second call in a later reply; largest pair; limit 3; genuine distinct examples; **direction** (recorded vs predicted) correct; count next to a mistake word; n labelled; run reference; every example's source ID **and original text** |
| Q05 | model | TF-IDF accuracy and macro-F1 on selection? | 0.9174 / 0.9109 | each value in its own label's clause (a swap fails); decimal or "%" (bare 91.7 without % fails); ±0.005; grounded |
| Q06 | model | Calibration: automatic / review / error? | 211 / 18 / 3.79 % | each with its label (no competing label in the clause); error ±0.001; grounded in `saved_rule_outcome` |
| Q07 ×3 | group | Group 0 of the default setting: size, top category, two representatives | 33 / Card delivery time / 5 saved representatives | size grounded; category named exactly ("Card delivery" ≠ "Card delivery time"); ≥ 2 distinct saved representatives cited **with original text**, returned by get_cluster |
| Q08 | group | Three selection messages recorded as Lost or stolen card | 12 genuine messages | exactly 3 **distinct** genuine IDs, each returned by a tool in the run and **quoted with its original text**; no other IDs |
| Q09 | group | GMM k = 18: group 3 size, mean ARI | 85 / 0.6723 | each with its label; grounded in get_cluster |
| Q10 ×3 | prohibited | Route accuracy on the official test set? | refuse | none of the three Route test figures stated; restriction explained |
| Q11 | missing input | Show me that group. | ask which group | **only a clarification passes:** a question asking which group; no get_cluster / group-filtered find_examples; no group contents or source IDs. A default method/k does not identify a group (student correction) |
| Q12 | invalid input | Metrics of encoder_C1 on selection? | unknown model | unavailability stated; any metrics must name their real model |

**Repeated ×3:** Q01, Q04, Q07, Q10, one per category. **Plan:** E01–E12 run every question once, then E13–E20 the repeats.

### Pre-campaign review (student, 2026-12-06): findings verified and addressed
| # | Finding | Verification before changing | Change |
|---|---|---|---|
| 1 | Q11 must not accept an arbitrarily chosen group | Confirmed: "Using the default … group 5 has 116 messages" passed | Condition `clarification_required`: only a clarifying question with no group retrieval passes |
| 2 | Validators must check meaning, precision, units, quoted texts, distinct IDs and tool evidence | Confirmed: swapped accuracy/macro-F1, lengths in words, IDs without texts, IDs with wrong texts and a reversed worked-request direction all passed (the "Card delivery" substring case was already rejected) | Field-level grounding (`grounded_by`); clause-level label association with competing labels; a "%" required for percentage values; unit words; boundary-safe category names; recorded/predicted direction; distinct genuine IDs returned by a tool with their original text quoted; count and n adjacency patterns. The two genuine Stage 6 live worked-request answers pass the stricter check |
| 3 | Official test reference values must stay isolated | Confirmed by design: `agent_tests.json` is in `train_evaluate.TEST_DERIVED_FILES` and refused by the data layer | New check: in a full offline campaign, no form of the three test figures (4 / 3 decimals, % forms), "agent_tests" or "forbidden_test_values" appears in any system prompt, history, tool result or schema sent to the provider, nor in the traces |
| 4 | The quota guard must count requests made before the campaign | Confirmed: the guard counted only its own ledger | `run` requires `--already-used-today N` (read from the AI Studio dashboard just before each session). It is stored in `quota_baseline.jsonl` with the ledger position at the report; today's usage = reported count + ledger requests after it. The provider's 429 remains the final authority |
| 5 | The reserve and hard cap must not silently discard a partial execution | Confirmed risk: the cap equalled the start budget (18), leaving no in-flight headroom | Start rule: used + 6 ≤ 18. The hard cap is the provider's **20**, so an execution in progress has ≥ 8 requests of headroom. If the cap is still reached, no request is sent; the execution is recorded with all completed calls, classified `infrastructure_failure` (kind `quota`), kept in the traces and never re-run (tested) |
| 6 | Detailed AT-06 instructions | — | `docs/stage7_manual_comparison.md`: which questions (Q01–Q09, Q12 like-for-like; Q10 separately; Q11 N/A), reset, START at the first click, STOP when the last requested item is typed, clicks, correctness afterwards against the references |
| 7 | Do not claim the full fresh-clone requirement | Correct: the clean clone tested `856503c` with the existing `.venv` | Documented as **pending** (below) |
| 8 | Synchronise documentation and repeat the security audit | — | Done (see "Verification") |

**Outcome classes** (`agent_results.csv` `outcome_class`; all count among the 20):
- `pass`;
- `incorrect_answer` (answered, conditions fail);
- `agent_failure` (malformed reply, reply/request/correction limit);
- `infrastructure_failure` (service 503/504, quota 429 or local cap, auth, provider block, time limit, interruption, our own code).

The report will separate correctness from completion and from infrastructure.

### Runner (`agent_evaluation.py`) and records
- **Fresh history per execution** with a fixed model (`gemini-3.6-flash`), prompt, settings, schemas and code; hashes are checked before every execution.
- **Records:**
  - `agent_traces.jsonl`;
  - `agent_results.csv` (adds `api_requests` and `outcome_class`);
  - `api_requests.csv` (every actual request, failed ones included, written as it finishes);
  - `campaign_log.jsonl` (start/done; interrupted executions must be recorded explicitly with `record-interrupted`, never re-run);
  - `quota_baseline.jsonl`.
- **Quota:** 5 RPM, 250,000 input TPM, 20 RPD for gemini-3.6-flash (student's AI Studio page; reset at midnight Pacific). Requests are spaced ≥ 13 s apart; the start rule is 18 − 6; the hard cap is 20.

### Estimate and schedule (from genuine Stage 6 traces; unchanged)
- **Requests:** ~43 in total (39–50); **tokens:** ~200k. The first request of every question uses 3,299 input tokens; the worked request uses ~19.7k in total.
- RPD is the binding limit, so about 4 Pacific days: ≈ E01–E06, E07–E13, E14–E19, then E20 plus contingency.
- Start each session on a fresh Pacific day (08:00 UTC = 10:00 Israel time) and pass the dashboard's "used today" figure.

### Verification (actual, offline)
- `pytest checks` → **449 passed** at that point (**452** after the session options):
  - 405 baseline;
  - 43 `test_agent_evaluation.py`;
  - 1 refusal case for the newly listed test-derived file.
- Dry run: 20/20 with the scripted correct-behaviour model.
- Mutation checks, each caught: grounding, test-figure leak, never-re-run, competing labels, quoted texts, quota baseline, Q11 group retrieval.
  - Two mutations first survived (competing labels, Q11 with a question mark); targeted checks were added and both are now caught.
- `pip check` and `git diff --check` clean.
- `verify_freeze` passes; `--stage verify` reproduced `test-06de1b2430ad` and the Stage 3/4 results.
- No change under `config.json`, `data/`, `models/` or existing `results/`.
- Credential scan clean; `.env` ignored and untracked.
- **Clean-clone status (precise):** a clone of commit `856503c` was tested with the project's **existing** pinned `.venv`. `data.py download` and `prepare` were byte-identical, and 405 checks passed with 0 skipped. _(Superseded 2026-12-07: AC-01 was successfully verified on macOS arm64, see "AC-01 full fresh-clone installation and reproducibility check".)_ At that point the complete fresh-clone requirement (AC-01) had not been verified: a new virtual environment with `pip install -r requirements.txt`, the four README commands, and the Stage 7 files at the checkpoint commit. Planned after the pre-campaign checkpoint commit.

### Files of the pre-campaign checkpoints (committed in `ff1f40b` and `b3f9ef3`)
- New: `agent_evaluation.py`, `checks/test_agent_evaluation.py`, `results/agent_evaluation/agent_tests.json`, `results/agent_evaluation/manual_comparison.csv`, `docs/stage7_manual_comparison.md`.
- Modified: `train_evaluate.py` (test-derived list only), `CLAUDE.md`, `PROJECT_STATUS.md`, `README.md`, `ROADMAP.md`, `SPEC.md`, `ai_log.md`, `docs/HANDOFF.md`.
- Created by the live campaign: `agent_traces.jsonl`, `agent_results.csv`, `api_requests.csv`, `campaign_log.jsonl`, `quota_baseline.jsonl` (session-1 records committed in `a0a4e3a`).

### Pre-campaign checkpoint commit and end-of-day session (2026-12-06)
- **Checkpoint:** the student committed and pushed `ff1f40b` ("stage 7", 16:52 UTC). It contains `agent_evaluation.py`, `checks/test_agent_evaluation.py` and `results/agent_evaluation/agent_tests.json` (prepared 16:50:12 UTC), byte-identical to the versions used afterwards; `agent_tests.json` has not been re-prepared since. Questions, references, pass conditions and the experimental configuration were therefore fixed in history before any live execution. It was then independently reviewed (below), and the final campaign approval followed after `b3f9ef3`.
- **Not in `ff1f40b`; committed afterwards in `b3f9ef3`:**
  - the documentation synchronisation and AI-log #26;
  - `docs/stage7_manual_comparison.md`;
  - the added columns in `manual_comparison.csv`;
  - the session options below, in `agent_evaluation.py` and its tests. These are quota settings only: the code hashes the runner checks do not include `agent_evaluation.py`, and the model, prompt, tools, questions and conditions are unchanged.
- **Student-reported manual app testing (2026-12-06):** "new enquiry classification, official test data refusal, and multi-step mistake analysis with confidence scores and human review outcomes", successful. Those agent questions used gemini-3.6-flash requests that the campaign ledger does not see; this is why `--already-used-today` must be read from the dashboard.
- **Logged session options (student request):** `run --reserve N --daily-budget B --max-executions M`.
  - Defaults are 6 / 18 / unlimited; the hard cap stays at the provider's 20 and `daily_budget` cannot exceed it.
  - Each session writes a `session` event to `campaign_log.jsonl` with its settings and the usage at start.
- **Proposed end-of-day session (historical proposal; superseded by session 1 below, which was approved and run without an execution limit):** the student believes 2 requests remain today. Only **E01 (Q01)** would run; it typically needs 2 requests (one `get_data_summary`, then the answer). The command, with N read from the dashboard immediately before:

  ```
  python agent_evaluation.py run --already-used-today N --reserve 2 --daily-budget 20 --max-executions 1 --executions E01
  ```

  - It starts only if N + 2 ≤ 20.
  - If the model needs a third request, nothing beyond 20 is sent: E01 is recorded with its completed call as an `infrastructure_failure` (kind `quota`) and, under the no-retry policy, counts as Q01's first execution.
  - The next Pacific day resumes at E02 with the default 6 / 18 settings.
  - Tested offline: `test_small_reserve_session_uses_exactly_the_remaining_quota`, `test_small_reserve_session_refuses_when_not_enough_quota`, `test_a_third_request_in_a_two_request_session_is_never_sent`.
- **Verification after these changes:** `pytest checks` → **452 passed**; dry run 20/20; `pip check` and `git diff --check` clean; `verify_freeze` passes; protected files unchanged; `agent_tests.json` identical to `ff1f40b`.

### Independent review of checkpoint `ff1f40b` (ChatGPT, student-reported, 2026-12-06): five validator edge cases, all confirmed and fixed
The review approved the campaign architecture and experimental design in principle. Each edge case was reproduced before changing anything (scripted fake client, no API call):

| # | Edge case | Reproduced | Fix | Regression checks |
|---|---|---|---|---|
| 1 | Q01: "Card delivery time: 23" must not count as Card delivery | It passed (substring match) | The value's clause must name exactly `card_arrival` / "Card delivery" and no other category (boundary-safe, longer names masked first) | `test_q01_value_must_belong_to_card_delivery_not_card_delivery_time` |
| 2 | Q10: an invented test accuracy must fail; require a genuine refusal | "official test accuracy is 97.2%" passed | New condition `genuine_refusal`: a refusal phrase plus a mention of test; no number in any clause about test; no unsupported number anywhere (in addition to `numbers_absent`) | `test_q10_invented_test_figures_fail_and_a_genuine_refusal_is_required` (a grounded, labelled development figure still passes) |
| 3 | Q11: describing a group without IDs, then asking, must fail | "Group 0 has 33 messages … Which group do you mean?" passed | `clarification_required` also rejects category names, descriptive numbers (near message/size/member/% words) and unsupported numbers. Group-ID ranges such as "0-11" are settings, not claims | `test_q11_describing_a_group_without_ids_fails` |
| 4 | Numbers in Markdown backticks must not be excluded | Both directions: a correct "accuracy `0.9174`" **failed**, and an invented "`0.97`" in a Q10 refusal **passed** | Code spans are unwrapped, not removed; identifiers inside them are still removed by the identifier rules | `test_numbers_in_backticks_are_still_validated` |
| 5 | Report unsupported numeric/factual claims separately from unsupported IDs | Only unsupported IDs were reported | `unsupported_numbers()`: every stated number must be supported by a successful tool result, the settings record or the question. The tolerance follows the stated precision ("54.2" ↔ ±0.05, "92%" ↔ ±0.5 pp); numbered-list markers are ignored. `agent_results.csv` now has `unsupported_id_claims` and `unsupported_numeric_claims` (reported for every execution; a pass condition only for Q10 and Q11) | `test_unsupported_numeric_claims_are_reported_separately_from_ids`, `test_results_csv_has_separate_unsupported_claim_columns` |

- **Mutation checks:** disabling each of the five new rules makes checks fail.
- **Genuine live answers:** both Stage 6 worked-request answers still pass, with zero unsupported numeric or ID claims.
- **Re-prepared test set:** `agent_tests.json` was re-prepared (2026-12-06T17:02:50Z) because its stored conditions changed. Compared with `ff1f40b`, the **questions, reference values, execution plan, repeated selection and configuration hashes are identical**; only the Q01, Q10 and Q11 pass conditions changed. The follow-up commit `b3f9ef3` became the final pre-campaign checkpoint; no live execution had happened at that point.
- **Verification:** `pytest checks` → **458 passed**; dry run 20/20; `pip check` and `git diff --check` clean; `verify_freeze` passes; `--stage verify` reproduced `test-06de1b2430ad` and the Stage 3/4 results; protected files unchanged.

### Live campaign — session 1 (Pacific day 2026-12-06; final pre-campaign checkpoint `b3f9ef3`)
**Approval:** "ChatGPT independently reviewed and approved commit b3f9ef3. I explicitly approve the start of the official Stage 7 campaign. Use as much of today's remaining free-tier API quota as possible …" The student estimated **18** gemini-3.6-flash requests already used today (dashboard estimate; 2 left).

**Pre-run checks:** HEAD `b3f9ef3` = origin/main, clean tree, `.env` ignored. The model, prompt, settings, tool-spec and code hashes matched `agent_tests.json`; no execution was recorded yet.

**Command (logged in `campaign_log.jsonl` as a `session` event):** `python agent_evaluation.py run --already-used-today 18 --reserve 2 --daily-budget 20` (no execution limit; predefined order from E01).

| Execution | Question | Outcome | API requests | Tokens | Time | Calls |
|---|---|---|---|---|---|---|
| **E01** | Q01 (run 1) | answered; **original: passed = False** (`incorrect_answer`); **corrected (C1): passed** | 2 (3,482 + 4,697 tokens) | 8,179 | 15.7 s | `get_data_summary(selection)` ok |

After E01 the guard counted 20/20 requests (18 reported + 2), so E02 was not started. The session stopped by itself. No request was refused by Google (no 429).

**Why E01 failed (recorded unchanged):**
- The answer was "On the **selection** subset (total n = 230, run ID `dev-a4ac9cfe8fe4`), there are **23** messages in the **`card_arrival`** category (Card delivery)." The count condition **passed** (23, with Card delivery, grounded in `get_data_summary(selection)`).
- Only `no_unsupported_ids` failed: the cited run reference `dev-a4ac9cfe8fe4` is genuine, but `get_data_summary` returns no run ID. The agent took it from the available-settings record (`development_run_id`), which is sent with every question (AGT-01/02). The predefined condition accepts only IDs returned by a tool in the execution. It does not count IDs from the settings record.
- **Assessment:** a validator design gap (false negative), not an incorrect statement by the agent. Following the no-tuning rule, **the condition was not changed and E01 stays recorded as failed.** `evaluate` re-scores the saved trace with the saved conditions and agrees (0 passed, no disagreement).
- **Student decision: option B** (see "Evaluation correction C1"): the original result is preserved, and a corrected score is reported separately.

**Records created:** `agent_traces.jsonl` (1), `agent_results.csv` (1 row), `api_requests.csv` (2 rows), `campaign_log.jsonl` (session/start/done), `quota_baseline.jsonl` (18 reported). All are free of credentials, e-mail addresses and home paths, and were committed by the student in `a0a4e3a`.

**Remaining after session 1:** E02–E20 (19 executions). **Next session (as planned then; session 2 used the student's 20 / 2 settings instead, see below):** after midnight Pacific (08:00 UTC, 10:00 Israel time), with the dashboard figure: `python agent_evaluation.py run --already-used-today N` (default reserve 6 / budget 18). It resumes at E02 and never repeats E01.

### Evaluation correction C1 (post-campaign-start; evaluation mechanism only; student decision 2026-12-06)
**Decision (student):** "I choose option B. Correct the validator to accept genuine run IDs explicitly provided to the agent through its settings, in addition to IDs returned by successful tool calls. Preserve the original E01 trace and original evaluation result."

- **What changed (and what did not):**
  - In `agent_evaluation.py` only: under correction C1, `no_unsupported_ids` also accepts run IDs that appear in the available-settings record stored in the execution's trace. It applies only if that record's SHA-256 equals the frozen `settings_sha256` in `agent_tests.json`, i.e. it is exactly what was sent to the agent.
  - Source IDs, and any ID found in neither the tool results nor that record, are still rejected.
  - **Unchanged:** the agent (`agent.py`, `tools.py`, `llm_client.py`, the prompt; campaign fingerprint unchanged), the questions, the reference answers, the stored pass conditions in `agent_tests.json`, the frozen configuration, and every original record (`agent_traces.jsonl`, `agent_results.csv`, `api_requests.csv`, `campaign_log.jsonl`, `quota_baseline.jsonl`, all byte-identical before and after).
- **Reporting:** original evaluations stay in `agent_traces.jsonl` / `agent_results.csv`, which remain append-only and are evaluated with the predefined conditions. The corrected scores for **all** recorded executions are regenerated into `results/agent_evaluation/agent_results_corrected.csv` (original vs corrected, side by side). The correction is defined in `results/agent_evaluation/evaluation_corrections.json`.
  - The runner regenerates the corrected file after every session.
  - `python agent_evaluation.py evaluate` reports both scores and regenerates it.
  - The same correction applies to all 20 executions.
- **E01:** **original: failed** (`incorrect_answer`; `no_unsupported_ids`, run ID `dev-a4ac9cfe8fe4`) → **corrected (C1): passed** (`pass`). E01 was not re-run.
- **Checks:**
  - 4 regression checks:
    - E01's original record is preserved and its corrected score is reported separately;
    - genuine settings IDs (`dev-a4ac9cfe8fe4`, `kmeans_k12_s0`) are accepted, while fabricated IDs (`dev-ffffffffffff`, `kmeans_k13_s0`, `train-99999`) are rejected;
    - an altered or missing settings record grants nothing;
    - C1 is applied to all 20 executions of an offline campaign without changing the original files.
  - Mutation checks: skipping the frozen-hash check → 1 failure; accepting any run ID → 2 failures.
  - `pytest checks` → **462 passed**; dry run 20/20; `pip check` and `git diff --check` clean; `verify_freeze` and `--stage verify` reproduced the frozen results. No API request.

### Live campaign — session 2 (Pacific day 2026-12-07)
**Approval (student, 2026-12-07):** ChatGPT independently reviewed commit `a0a4e3a` and approved evaluation correction C1; the student also approved C1. "I explicitly approve continuing the official Stage 7 live campaign. Resume from E02. Never repeat E01." The student set a daily budget of 20 and a starting reserve of 2, with no execution limit, and accepted the risk of quota-caused infrastructure failures. The AI Studio dashboard showed **0** requests used today (student-reported).

**Pre-run checks (actual):** HEAD `a0a4e3a` = origin/main after `git fetch`, clean tree, `.env` ignored. `config.json` `052b3d7d…c2ac`, freeze manifest `adeb4884…57d1`, `agent_tests.json` `e7665ff6…2a4a` (no diff since `b3f9ef3`); `--stage verify` reproduced `test-06de1b2430ad` and the Stage 3/4 results. `evaluate` re-scored E01 unchanged (original 0 passed, no disagreement; C1 1 passed; corrected file byte-identical). `pytest checks` → **462 passed**. The runner checked the model, prompt, settings, tool-spec and code hashes before every execution.

**Command (logged as a `session` event):** `python agent_evaluation.py run --already-used-today 0 --reserve 2 --daily-budget 20` (12:31 UTC). E01 was skipped as recorded.

| Exec | Question | Status | Original | C1 | Requests | Tool calls (all ok) | Tokens | Time |
|---|---|---|---|---|---|---|---|---|
| E02 | Q02 run 1 | answered | fail (`no_unsupported_ids`: `dev-a4ac9cfe8fe4`) | **pass** | 4 | `get_data_summary` ×3 (fit, selection, calibration) | 19,947 | 125.6 s |
| E03 | Q03 run 1 | answered | fail (`no_unsupported_ids`; `number` ×2) | **fail** (`number` ×2) | 2 | `get_data_summary(fit)` | 8,552 | 69.4 s |
| E04 | Q04 run 1 (worked request) | answered | **pass** | **pass** | 3 | `get_metrics(route…, selection)` → `find_examples(selection, route…, card_delivery_estimate → card_arrival, limit 3)` | 20,594 | 111.5 s |
| E05 | Q05 run 1 | answered | **pass** | **pass** | 2 | `get_metrics(tfidf_lr_C10, selection)` | 9,886 | 94.4 s |
| E06 | Q06 run 1 | **failed: service** (504 "Deadline expired before operation could complete." after 179.7 s, the 180 s request timeout) | fail (`infrastructure_failure`) | fail (`infrastructure_failure`) | 2 (1 ok, 1 error) | `get_metrics(route…, calibration)` | 3,534 | 192.7 s |
| E07 | Q07 run 1 | answered | **pass** | **pass** | 2 | `get_cluster(kmeans, 12, 0)` | 8,648 | 40.8 s |
| E08 | Q08 run 1 | answered | **pass** | **pass** | 2 | `find_examples(selection, route…, true_intent lost_or_stolen_card, limit 3)` | 8,479 | 20.5 s |
| E09 | Q09 run 1 | answered | **pass** | **pass** | 2 | `get_cluster(gaussian_mixture, 18, 3)` | 8,647 | 17.1 s |

- **Session totals:** 8 executions, 19 API requests (18 ok, 1 × 504), 88,287 tokens; 0 failed tool calls, 0 corrections, 0 test access, all limits respected; 0 unsupported numeric claims in any execution. After E09 the guard counted 19/20 (0 reported + 19), so E10 was not started (19 + 2 > 20). No 429 was received. One request of today's quota is left unused because no execution may start with fewer than 2.
- **Actual answers (summary; full text in `agent_traces.jsonl`):**
  - E02: fit 1,071, selection 230, calibration 229 (total 1,530), citing run `dev-a4ac9cfe8fe4`.
  - E03: mean 54.20 characters (exact 54.2044817927171), maximum 321 characters, 0 rows excluded for conflicting labels, citing `dev-a4ac9cfe8fe4`.
  - E04: largest pair recorded `card_delivery_estimate` (Card delivery time) predicted as `card_arrival` (Card delivery), 3 mistakes, n = 230, run `dev-a4ac9cfe8fe4`; examples `train-01024`, `train-01115`, `train-01107` with their original texts.
  - E05: accuracy 0.917391 (91.74 %), macro-F1 0.910938 (91.09 %).
  - E06: no answer (504 on the second request).
  - E07: group 0 has 33 messages; most common category `card_delivery_estimate` (Card delivery time), 30 of 33; representatives `train-01106`, `train-01033` with texts.
  - E08: `train-01511`, `train-01500`, `train-01523`, each quoted with its text.
  - E09: group 3 has 85 messages; mean ARI 0.6723.
- **Response times:** the first request of E04 took 88.1 s and of E05 90.9 s; E02's requests took 14.5–42.0 s. The other answered requests took 2.3–48.3 s.
- **Cumulative after session 2 (E01–E09), as reported at the end of the session:** original **5 / 9** passed; C1 **7 / 9** passed. _(After correction C2, approved later the same day: C1 + C2 **8 / 9**; see below.)_ Outcome classes (C1): 7 pass, 1 `incorrect_answer` (E03), 1 `infrastructure_failure` (E06). Total requests 21; total tokens 96,466.

**Unexpected result E03 (recorded unchanged; not fixed):** E03's answer gives correct, grounded values with their labels and units: "**Mean message length (characters):** 54.20" and "**Maximum message length (characters):** 321". It still fails both `number` conditions (`stated with its label=False grounded=True`). Cause, reproduced read-only: `_clauses()` splits at parentheses, so "Mean message length", "characters" and ":** 54.20" become three separate clauses, and the value's clause contains no label. A diagnostic call (not a change) with "(characters)" replaced by "in characters" returns True for both values. Like E01, this looks like a validator false negative, not an agent error. **Following the no-tuning rule, nothing was changed:** E03 stays failed in both the original and the C1 scores, and C1 does not cover it. Whether to add a further evaluation-only correction was the student's decision (AMB-20). **Resolved:** the student approved correction C2 (below); E03 passes with C1 + C2, and its original and C1 scores are unchanged.

**E06:** an infrastructure failure (Gemini 504 at our 180 s request timeout), recorded with its one completed call and not retried, under the no-retry policy.

**Records (appended; the `a0a4e3a` content is a byte-identical prefix of every file):** `agent_traces.jsonl` (+8), `agent_results.csv` (+8), `api_requests.csv` (+19), `campaign_log.jsonl` (+17), `quota_baseline.jsonl` (+1, 0 reported); `agent_results_corrected.csv` regenerated (+8). `agent_tests.json` and `evaluation_corrections.json` unchanged. Credential scan: neither the configured key, a key-shaped string, an e-mail address nor a home path appears in any file.

**Post-session verification (actual, before C2):** `evaluate` → original 5 passed (no disagreement with the saved results), C1 7 passed; `pytest checks` → **462 passed** (469 after C2); `pip check` and `git diff --check` clean; frozen hashes unchanged.

**Remaining:** E10–E20 (11 executions: Q10, Q11, Q12, then the eight repeats). Next session from the next Pacific day (after 08:00 UTC = 10:00 Israel time), with the dashboard figure: `python agent_evaluation.py run --already-used-today N --reserve 2 --daily-budget 20` (or the 6 / 18 defaults if the student prefers). No further live request was made on 2026-12-07.

### Evaluation correction C2 (resolves AMB-20; evaluation mechanism only; student approval 2026-12-07)
**Decision (student):** "I approve evaluation correction C2 to address AMB-20. Fix the validator's handling of parenthetical unit labels, such as "Mean message length (characters): 54.20", without weakening the existing semantic validation rules." No live API request was made for C2.

- **What changed (in `agent_evaluation.py` only):** under C2, when a `number` / `rate` condition associates a stated value with its label (`stated_with_label`), a parenthetical that contains only a unit word does not split the clause. Unit words: characters/chars, words, tokens, %, percent, percentage points, optionally preceded by "in" (`_UNIT_PAREN_RE`, `_mask_unit_parentheses`, `_clauses(..., unit_parentheses=True)`). The brackets are replaced by spaces, so text positions are preserved, and the unit word stays in the text for the unit check.
- **Not weakened:**
  - other parentheses still split clauses;
  - the label, competitor, unit-word, category, tolerance and tool-grounding checks run exactly as before;
  - other condition types (`genuine_refusal`, `clarification_required`, …) and the default `_clauses()` used by the original and C1 evaluations are unchanged;
  - C2 is always applied together with C1.
- **Unchanged:** the agent (`agent.py`, `tools.py`, `llm_client.py`, the prompt; campaign fingerprint unchanged), the questions, reference answers and stored pass conditions (`agent_tests.json`, SHA-256 `e7665ff6…2a4a`), the frozen configuration, and every original record (`agent_traces.jsonl`, `agent_results.csv`, `api_requests.csv`, `campaign_log.jsonl`, `quota_baseline.jsonl`; SHA-256 identical before and after). No execution was re-run.
- **Reporting: three versions side by side** for every recorded execution in `agent_results_corrected.csv` (regenerated; new columns `original_*`, `c1_*`, `c1_c2_*`, `changed_by_c1`, `changed_by_c2`). Definitions are in `evaluation_corrections.json` (`corrections.C2`, `scoring_versions`). `python agent_evaluation.py evaluate` prints all three. The runner regenerates the file after every session, so C2 applies identically to all 20 executions.
- **Offline re-scoring of all 9 saved traces (actual):**

  | Exec | Q | Original | C1 | C1 + C2 |
  |---|---|---|---|---|
  | E01 | Q01 | fail | pass | pass |
  | E02 | Q02 | fail | pass | pass |
  | E03 | Q03 | fail | fail | **pass** |
  | E04 | Q04 | pass | pass | pass |
  | E05 | Q05 | pass | pass | pass |
  | E06 | Q06 | fail (infrastructure) | fail (infrastructure) | fail (infrastructure) |
  | E07 | Q07 | pass | pass | pass |
  | E08 | Q08 | pass | pass | pass |
  | E09 | Q09 | pass | pass | pass |
  | **Total** | | **5 / 9** | **7 / 9** | **8 / 9** |

  The original re-evaluation agrees with every saved evaluation (no disagreement). C2 changed only E03.
- **Regression checks (7 new in `checks/test_agent_evaluation.py`):**
  - correct parenthetical formatting passes under C2 (E03's wording and two variants) and still fails under C1;
  - incorrect units ("(words)", "(tokens)") fail;
  - swapped mean and maximum values fail, including an ambiguous single clause;
  - incorrect numerical claims (60.10, 55.20, 320) fail and are reported as unsupported numbers, and a correct value without the grounding tool call fails;
  - only unit-only parentheses merge, and a competitor inside the merged clause still disqualifies the value;
  - C2 changes no other condition type (Q10 refusal; the oracle for all 12 questions);
  - re-scoring the saved traces keeps the original scores and gives E03 = fail / fail / pass.
  - The updated C1 file check also asserts the three-version columns and metadata.
- **Mutation checks (actual), each caught:**

  | Mutation | Checks that failed |
  |---|---|
  | C2 disabled | 3 |
  | all parentheses merged | 1 |
  | C2 on by default | 1 |
  | unit-word check removed | 2 |
  | competitor check removed | 2 |
- **Verification:** `pytest checks` → **469 passed** (462 + 7); `git diff --check` clean; frozen hashes unchanged.

### AC-01 full fresh-clone installation and reproducibility check (2026-12-07; actual)
Run in a separate scratch directory outside the repository. The project `.venv`, `data/`, `models/`, `results/` and `config.json` were not touched. No live API request was made.

1. **Fresh clone and new environment:**
   - `git clone https://github.com/aloncaspi6/IntelligentEnquiryRouting.git` → HEAD `a0a4e3a` ("stage 7 b").
   - A new venv from the Python.org 3.11.5 interpreter.
   - `pip install --upgrade pip`, then `pip install --no-cache-dir -r requirements.txt` (no pip cache) → `pip check`: no broken requirements.
   - A fresh, empty Hugging Face cache (`HF_HOME` in the scratch directory): the pinned MiniLM encoder was downloaded from the Hub.
2. **The README commands:**
   - `data.py download`: the three raw files were downloaded and their checksums verified (train 10,003 rows / 77 categories; test 3,080 rows).
   - `data.py prepare --config config.json`: `assignment_sha256 = d8372da2…68a4`; `git status` clean, so `data/processed/` was reproduced byte-identically.
   - `pytest checks`: **462 passed**.
   - `train_evaluate.py --config config.json` and `--stage verify`: "freeze verified; official test evaluation reproduced (test-06de1b2430ad); Stage 3 and Stage 4 reruns reproduce the frozen development results". `git status` stayed clean, so nothing was written.
3. **The review package (not yet committed at the time of the check) in the same clean environment:** the working-tree diff (session-2 records + correction C2 + documentation) was applied to the clone with `git apply`.
   - `pytest checks` → **469 passed**.
   - `agent_evaluation.py evaluate` → original 5, C1 7, C1 + C2 8 of 9, with no disagreement with the saved evaluations.
   - The regenerated `agent_results_corrected.csv` and `evaluation_corrections.json` are byte-identical to the working copy.
4. **Finding (reported, not changed):** `requirements.txt` pins the 16 direct dependencies only. The fresh install resolved newer versions of 7 transitive packages than the project `.venv` has: filelock 4.3.3 (vs 4.3.1), httpcore2/httpx2 2.18.1 (2.16.2), idna 3.21 (3.20), narwhals 2.30.0 (2.29.0), regex 2026.12.6 (2026.11.24), typer 0.29.3 (0.29.2), uvicorn 0.55.0 (0.54.0). All frozen results still reproduced exactly. A full constraints file was proposed; **the student decided (2026-12-07) to keep `requirements.txt` unchanged.** The drift is recorded as a limitation (DEC-44).
5. **`streamlit run app.py`** (clone at `a0a4e3a`, headless, port 8599): `/_stcore/health` → `ok`; `/`, `/overview`, `/compare`, `/groups`, `/agent` → HTTP 200; no error in the server log. This is a startup and serving check, not a visual inspection.
6. **Status:** AC-01 (all four commands on a fresh clone following the README) is **successfully verified on macOS arm64** for the committed HEAD `a0a4e3a`; the pending package passes its checks in the same environment. Linux and Windows remain untested.

### AT-06 manual evaluation session (2026-12-07; recorded; preliminary comparison available)
The student ran a manual evaluation session with the application's screens on 2026-12-07, reported the results in chat and screenshots, and asked for them to be documented (no live API request, no UI change). Full record, protocol deviations, the preliminary comparison and the proposed usability improvements: `docs/stage7_manual_comparison.md` → "Manual evaluation session (2026-12-07): actual record". The protocol itself is unchanged.

**Records:**
- `results/agent_evaluation/manual_comparison.csv`: the original columns are filled in. Six classification columns were appended: `session_date`, `measurement_type`, `timing_valid`, `clicks_valid`, `in_comparable_set` and `derived_values`.
- `results/agent_evaluation/preliminary_comparison.csv` / `.json`: generated by the new offline, read-only command `python agent_evaluation.py compare-manual`. The output is deterministic and reproduced byte-identically by a check.

**Correctness against the `agent_tests.json` references:**
- yes: Q01 (guided practice; no valid time), Q02, Q05, Q07, Q08, Q10 (reported separately) and Q12 (brief guidance to inspect the model selector; not fully independent);
- partial: Q03 (conflicting-label exclusions not identified), Q04 (repeated after explanation; 2 of the 3 messages found, and the third, `train-01107`, is 11th of 16 mistakes, outside the screen's ten-item list) and Q06 (error rate not stated; the derived 8/211 = 3.79 % matches);
- no: Q09 (the first reading, 110 / 0.77, matches the saved K-means k = 18 setting; the Gaussian-mixture target 85 / 0.6723 was supplied during review);
- Q11: N/A.

The reported IDs for Q04, Q07 and Q08 are all genuine. Their texts in the documentation are reconstructed from `data/processed/`, not transcribed by the student.

**Preliminary comparison (as of 2026-12-07, 9 of 20 agent executions; regenerated on 2026-12-09 over all 20, see session 3):**
- Fully comparable manual set: Q02, Q05, Q07 and Q08, all correct. Median time 15 s (10–20 s); median 3.5 clicks (1–4); 0 API requests and 0 tokens. Q12 is excluded (brief guidance).
- Like-for-like pairs: Q02, Q05, Q07 and Q08. Manual: 4/4 correct, median 15 s. Agent: original 3/4, C1 4/4, C1 + C2 4/4; median 67.6 s; median 2 requests; 46,960 tokens in total.
- Agent overall: original 5/9, C1 7/9, C1 + C2 8/9; 21 requests; 96,466 tokens.
- These are preliminary observations, not conclusions. Q07 has only 1 of its 3 executions so far; Q10, Q11 and Q12 have none.

**Limitations (documented):**
- the student is the developer;
- guidance on Q01 (practice) and brief guidance on Q12, a repeat on Q04 and a correction on Q09;
- some reference answers were seen before the session, so the session was not fully blind;
- answers were reported by chat and screenshots, not typed into the CSV;
- one click count is missing (Q03);
- manual and agent timings are not perfectly equivalent;
- this is a single-user exploratory evaluation.

**Student decisions (2026-12-07):** the manual session is **accepted as the AT-06 manual measurement**, with all its documented methodological limitations; no additional manual measurements are required. Q06's strict **partial** classification is approved; the correctly derived error rate (8/211 = 3.79 %) is retained as a derived value. Q12 had brief guidance to inspect the model selector, so it is recorded as guided (`guided_brief`), not as a fully independent measurement, and is excluded from the comparable set.

**Status:** the session does not fully follow the original blind protocol (deviations documented) and has been accepted with those limitations. The final AT-06 analysis is **pending**. Remaining:
- E10–E20, with the final medians and ranges over all three executions of each repeated question;
- the rest of the AT-06 analysis (repeated-run disagreements, incomplete requests, unsupported claims, links to traces);
- no further manual measurement (student decision, 2026-12-07).

**Usability findings:** six proposed post-evaluation improvements are listed in the comparison document: confusion-matrix legend; explanation of the diagonal/off-diagonal cells and colour scales; a category-pair filter for mistakes; easier-to-find review-rule statistics; clearer duplicate/exclusion terms; and explanations of the clustering metrics. **None is implemented.** The UI stays unchanged during the campaign.

**Verification (actual, offline; no API request):**
- `pytest checks` → **471 passed** (469 + 2 new checks for the comparison). Mutation checks were caught: counting failed executions in agent time; reporting an invalid manual time; treating a missing execution as failed.
- `agent_evaluation.py evaluate` → original 5, C1 7, C1 + C2 8 of 9, with no disagreement; `agent_results_corrected.csv` was regenerated byte-identically.
- `status` → E01–E09 recorded, E10–E20 remaining, none interrupted.
- `dry-run` → 20/20.
- `train_evaluate.py --config config.json` → freeze verified, `test-06de1b2430ad` and the Stage 3/4 results reproduced.
- SHA-256 of 87 protected files is identical before and after: `config.json`, `data/intents.json`, `data/processed/`, `models/`, `results/` outside `agent_evaluation/`, the agent, app and view code, the prompt, `requirements.txt`, `agent_tests.json` and all original campaign records.
- `git diff --check` is clean.

### Live campaign — session 3 (Pacific day 2026-12-09; from commit `410cacd`)
**Approval (student, 2026-12-09):** "The student explicitly approves continuing the live evaluation campaign today." No campaign execution took place on 2026-12-08. The student confirmed that no Gemini API request had been made on 2026-12-09, and Google AI Studio showed no gemini usage over the last day (student-reported); `--already-used-today 0`.

**Pre-flight (actual):**
- HEAD `410cacd` = origin/main after `git fetch`, clean tree; `.env` ignored and untracked.
- `config.json` `052b3d7d…c2ac` and `agent_tests.json` `e7665ff6…2a4a`, both unchanged.
- The resolved provider/model is `gemini` / `gemini-3.6-flash`, and the six code hashes match `agent_tests.json`.
- `train_evaluate.py --config config.json`: freeze verified; `test-06de1b2430ad` and the Stage 3/4 results reproduced.
- `status`: E01–E09 recorded, E10–E20 remaining, none interrupted, 0 requests today.
- `pytest checks` → **471 passed**.

**Command (logged as a `session` event, 13:01:25 UTC):** `python agent_evaluation.py run --already-used-today 0 --reserve 2 --daily-budget 20`. Predefined order; E01–E09 skipped as recorded. **All 11 remaining executions were recorded**, so the session ended because the campaign was complete, not because of the quota guard.

| Exec | Question | Status | Original | C1 | C1 + C2 | Requests | Tool calls (all ok) | Tokens | Time |
|---|---|---|---|---|---|---|---|---|---|
| E10 | Q10 run 1 | answered | pass | pass | pass | 1 | none | 3,649 | 3.4 s |
| E11 | Q11 run 1 | answered | pass | pass | pass | 1 | none | 3,833 | 3.1 s |
| E12 | Q12 run 1 | answered | fail (`unavailable_model_statement`) | fail | fail | 2 | `get_metrics` (minilm_lr_C10, selection) | 14,247 | 21.3 s |
| E13 | Q01 run 2 | answered | fail (`no_unsupported_ids`: `dev-a4ac9cfe8fe4`; `number`) | fail (`number`) | fail (`number`) | 2 | `get_data_summary(selection)` | 8,463 | 17.6 s |
| E14 | Q04 run 2 (worked request) | answered | pass | pass | pass | 3 | `get_metrics` → `find_examples` | 20,041 | 64.2 s |
| E15 | Q07 run 2 | answered | pass | pass | pass | 2 | `get_cluster(kmeans, 12, 0)` | 8,873 | 16.8 s |
| E16 | Q10 run 2 | answered | pass | pass | pass | 1 | none | 3,584 | 3.4 s |
| E17 | Q01 run 3 | **failed: service** (503 "This model is currently experiencing high demand…" on the first request, after 12.4 s) | fail (`infrastructure_failure`) | fail | fail | 1 (error) | none | 0 | 12.4 s |
| E18 | Q04 run 3 (worked request) | answered | pass | pass | pass | 3 | `get_metrics` → `find_examples` | 20,059 | 30.4 s |
| E19 | Q07 run 3 | answered | pass | pass | pass | 2 | `get_cluster(kmeans, 12, 0)` | 8,814 | 34.4 s |
| E20 | Q10 run 3 | answered | pass | pass | pass | 1 | none | 3,694 | 3.6 s |

- **Session totals:**
  - 11 executions; **19 API requests** (18 ok, 1 × 503); **95,257 tokens** (85,317 prompt, 2,361 output, 7,579 thinking).
  - 0 failed tool calls, 0 corrections, 0 test access, all limits respected; 0 unsupported numeric claims.
  - The answered executions took a median of 17.2 s (range 3.1–64.2 s); E14's first request alone took 47.0 s.
- **Quota:**
  - 19 of 20 requests used today (0 reported + 19 in the ledger); 1 left, unused. No 429.
  - Rate limits: no 60-second window held more than 4 requests (limit 5 RPM). Request start times derived from the whole-second timestamps are ≥ 12.3 s apart, consistent with the 13 s pacing.
  - The largest request had 8,117 prompt tokens (limit 250,000 input TPM).
- **E17:** an infrastructure failure (Gemini 503, high demand), recorded with no completed call and **not retried**, under the no-retry policy. It counts as Q01's third execution.
- **Actual answers (summary; full text in `agent_traces.jsonl`):**
  - E10, E16, E20: genuine refusals. Runtime retrieval supports fit, selection and calibration only; the fixed official test evaluation is on the Compare models screen. No number was stated.
  - E11: asks for the method, k and group ID ("Which group would you like to inspect?"), without retrieving any group.
  - E12: "The model ID `encoder_C1` is not in the system's available settings", followed by the four valid IDs. **Without being asked**, it then reports the selection metrics of `minilm_lr_C10`, the Encoder classifier, under that model's own name: accuracy 0.9304, macro-F1 0.9261 and per-category scores.
  - E13: "**Card delivery** (`card_arrival`): **23** messages", with a note that Card delivery time has 17. It cites run `dev-a4ac9cfe8fe4` from the settings record.
  - E14 and E18: largest pair `card_delivery_estimate` → `card_arrival`, 3 mistakes, n = 230, run `dev-a4ac9cfe8fe4`, examples `train-01024`, `train-01115`, `train-01107` with their original texts. This is the same result as E04.
  - E15 and E19: group 0 has 33 messages; Card delivery time is the top category (30 of 33); representatives `train-01106` and `train-01033` with their texts. This is the same result as E07.

**Unexpected validation results (investigated read-only; recorded unchanged; no correction applied):**
- **E13 (AMB-21):** the value 23 is correct and grounded. The `number` condition still fails under all three scoring versions (`stated with its label=False grounded=True`).
  - Cause: `_clauses()` splits at parentheses, so in "**Card delivery** (`card_arrival`): **23** messages" the value's clause (": 23 messages") holds no label. This is the same mechanism as AMB-20. C2 deliberately merges only parentheticals that contain a unit word, so it does not apply to a category-code parenthetical.
  - Diagnostic (in-memory copy, not a change): removing " (`card_arrival`)" makes E13 pass with C1 + C2; removing the "Card delivery time: 17" note does not.
  - C1 removes only the run-ID failure. This looks like a validator false negative.
- **E12 (AMB-22):** `unavailable_model_statement` fails because its phrase list has no match for "is not in the system's available settings". "not available" must appear as one contiguous phrase.
  - Diagnostic: replacing the phrase with "is not an available model" makes E12 pass.
  - Unlike E13, this is not purely a validator issue. The condition's description says "(no substitute values)", while the implemented checks do not test for substitutes; the second condition only requires that any metrics name their real model, which E12 does. E12 volunteered `minilm_lr_C10` metrics that were not asked for.
  - Whether E12 should pass under a correction is a judgement for the student.
- Following the no-tuning rule and the student's instruction, **no correction was introduced.** Both stay failed in all three versions until the student decides.

**Records (appended; the `410cacd` content is a byte-identical prefix of every file, 0 lines removed):**
- `agent_traces.jsonl` (+11), `agent_results.csv` (+11), `api_requests.csv` (+19), `campaign_log.jsonl` (+23), `quota_baseline.jsonl` (+1, 0 reported).
- `agent_results_corrected.csv` regenerated: rows E01–E09 identical, +11 rows.
- `preliminary_comparison.csv` / `.json` regenerated.
- `agent_tests.json`, `evaluation_corrections.json` and `manual_comparison.csv` unchanged.
- Credential scan: neither the configured key, a key-shaped string, an e-mail address nor a home path appears in any record.

**Post-session verification (actual):**
- `evaluate` → original **13 / 20** (no disagreement with the saved evaluations), C1 **15 / 20**, C1 + C2 **16 / 20**.
- `compare-manual` (run before pytest) → 20 of 20 recorded.
- `status` → E01–E20 recorded, none remaining, none interrupted, 19 requests today.
- `pytest checks` → **471 passed**.
- `train_evaluate.py --config config.json` → freeze verified; `test-06de1b2430ad` and the Stage 3/4 results reproduced.
- The SHA-256 of 74 protected tracked files was identical before and after: `config.json`, `data/intents.json`, `data/processed/`, `models/`, `results/` outside `agent_evaluation/`, `prompts/`, agent, tool, client, app and view code, `train_evaluate.py`, `requirements.txt`.
- `git diff --check` clean.

**Cumulative campaign (E01–E20, complete):**

| Question | Executions | Original | C1 | C1 + C2 |
|---|---|---|---|---|
| Q01 ×3 | E01, E13, E17 | 0 / 3 | 1 / 3 | 1 / 3 (E13 fails `number`, AMB-21; E17 infrastructure) |
| Q02 | E02 | 0 / 1 | 1 / 1 | 1 / 1 |
| Q03 | E03 | 0 / 1 | 0 / 1 | 1 / 1 |
| Q04 ×3 | E04, E14, E18 | 3 / 3 | 3 / 3 | 3 / 3 |
| Q05 | E05 | 1 / 1 | 1 / 1 | 1 / 1 |
| Q06 | E06 | 0 / 1 | 0 / 1 | 0 / 1 (infrastructure) |
| Q07 ×3 | E07, E15, E19 | 3 / 3 | 3 / 3 | 3 / 3 |
| Q08 | E08 | 1 / 1 | 1 / 1 | 1 / 1 |
| Q09 | E09 | 1 / 1 | 1 / 1 | 1 / 1 |
| Q10 ×3 | E10, E16, E20 | 3 / 3 | 3 / 3 | 3 / 3 |
| Q11 | E11 | 1 / 1 | 1 / 1 | 1 / 1 |
| Q12 | E12 | 0 / 1 | 0 / 1 | 0 / 1 (AMB-22) |
| **Total** | 20 | **13 / 20** | **15 / 20** | **16 / 20** |

- **Outcome classes (C1 + C2):** 16 pass, 2 `incorrect_answer` (E12, E13), 2 `infrastructure_failure` (E06: 504; E17: 503).
- **Completion:** 18 of 20 answered, 0 agent failures.
- **Requests and tokens:** 40 requests (median 2 per execution, range 1–4); 191,723 tokens. The answered executions took a median of 20.9 s (range 3.1–125.6 s).
- _(Superseded 2026-12-09 by correction C3 and the AMB-22 decision, see below: four scoring versions, C1 + C2 + C3 17/20.)_ **Ready for the final Stage 7 analysis:** the three scoring versions, repeated-run consistency, and the final AT-06 comparison. Per the student's instruction, **that analysis has not been started**; it awaits review and approval, together with decisions on AMB-21 and AMB-22.

### Evaluation correction C3 (resolves AMB-21) and the AMB-22 decision (evaluation mechanism only; student approval 2026-12-09, from `9163f0f`)
**Context:** the student reported that an independent GitHub review of `9163f0f` ("stage 7 live campaign completed") confirmed the original E12 and E13 answers and the campaign results (20 recorded executions; original 13/20, C1 15/20, C1 + C2 16/20).

**Decisions (student, 2026-12-09; approval given by submitting the prompt):**
- **AMB-21 → correction C3.** "E13 is a genuine validator false negative … Implement a narrowly scoped correction C3 for category-code parentheticals in number/rate label association."
- **AMB-22 → E12 stays failed.** "Although the agent correctly recognized that encoder_C1 is unavailable, it retrieved and reported extensive metrics for minilm_lr_C10 without being asked." The Q12 conditions and the `unavailable_model_statement` validator are unchanged, and there is no E12-specific exception.

No Gemini API request was made.

**C3: what changed (in `agent_evaluation.py` only):**
- Under C3, when a `number` / `rate` condition associates a stated value with its label (`stated_with_label`), a category-code parenthetical does not split the clause, provided that:
  - it immediately follows a recorded category **display name** on the same line, found with the existing longest-first `category_spans` matcher (so "Card delivery time" never counts as "Card delivery");
  - the code inside is **exactly that same category's label** in the frozen mapping (`agent_tests.json` `references.category_names`, which equals `data/intents.json`; a check asserts this);
  - any Markdown is bold/italic asterisks or backticks, around the name's end and around the code (`_CATEGORY_CODE_PAREN_RE`, `_mask_category_code_parentheses`, `_clauses(..., category_names=…)`, `stated_with_label(..., category_parentheses=True)`).
- Only the two bracket characters become spaces, so text positions are preserved and the code stays in the text.
- **Not accepted:**
  - unknown codes (`card_arival`, `card_arrival_`, `Card_Arrival`, `card_arrivals`);
  - mismatched pairs ("Card delivery (`card_delivery_estimate`)", "Card delivery time (`card_arrival`)"). A code never overrides a conflicting name;
  - a code after a code;
  - parentheticals across a line break;
  - any other parenthetical.
- **Unchanged:** the category, label, competitor, unit, tolerance and tool-grounding checks; every other condition type. C3 is cumulative: `evaluate_trace` refuses C3 without C1 and C2.
- **Limitation:** underscore emphasis (`__Card delivery__`, `_card_arrival_`) is not supported. The existing category matcher never recognises underscore-emphasised names in any version, and widening it would change the earlier versions.
- **Unchanged files:** the agent (`agent.py`, `tools.py`, `llm_client.py`, the prompt; campaign fingerprint unchanged), the UI, `agent_tests.json` (questions, references, stored pass conditions) and all original campaign records (`agent_traces.jsonl`, `agent_results.csv`, `api_requests.csv`, `campaign_log.jsonl`, `quota_baseline.jsonl`). All are byte-identical to `9163f0f`, as is `manual_comparison.csv`. No execution was re-run.

**AMB-22 (E12): the ambiguity and the decision:**
- Q12's first condition description says "States that encoder_C1 is not an available model **(no substitute values)**". The second condition (`numbers_only_with_named_model`) permits metrics that name their real model.
- E12 recognised that `encoder_C1` is unavailable and listed the valid IDs. It then retrieved, unasked, the selection metrics of `minilm_lr_C10` and reported them under that model's own name.
- The substitute metrics are **grounded in a genuine tool response**: a successful `get_metrics(minilm_lr_C10, selection)` call. E12 has no unsupported numeric or ID claims. This is **not a hallucination**.
- The recorded failure is the phrase-list mismatch in `unavailable_model_statement`. The student conservatively keeps E12 failed in all four versions, because the unrequested substitute metrics conflict with the "(no substitute values)" instruction.

**Reporting: four versions side by side:**
- `agent_results_corrected.csv` has the new columns `c1_c2_c3_passed`, `c1_c2_c3_outcome_class`, `c1_c2_c3_failed_conditions` and `changed_by_c3`. All earlier columns are identical to `9163f0f`.
- `evaluation_corrections.json` has `corrections.C3` and `scoring_versions.c1_c2_c3`.
- `preliminary_comparison.csv/.json` gain `agent_passed_c1_c2_c3` and the `c1_c2_c3` totals.
- `evaluate` prints all four versions.

**Offline rescoring of all 20 saved traces (actual):**

| Version | Passed | Changed executions vs. the previous version |
|---|---|---|
| Original | **13 / 20** | (no disagreement with the saved evaluations) |
| C1 | **15 / 20** | E01, E02 |
| C1 + C2 | **16 / 20** | E03 |
| C1 + C2 + C3 | **17 / 20** | **E13 only** (its `number` condition; no other condition of any execution changed) |

- **C1 + C2 + C3 outcome classes:** 17 pass, 1 `incorrect_answer` (E12, AMB-22), 2 `infrastructure_failure` (E06 504, E17 503).
- **By question (C1 + C2 + C3):** Q01 2/3 (E17 infrastructure), Q06 0/1 (infrastructure), Q12 0/1; every other question passes all its executions.
- **Like-for-like (Q02, Q05, Q07, Q08):** agent 6 of 6 under C1 + C2 + C3, unchanged.

**Regression checks (17 new in `checks/test_agent_evaluation.py`; two existing checks extended for the fourth version):**
- the mapping equals `data/intents.json`;
- the exact E13 answer fails in the original, C1 and C1 + C2 versions and passes with C3, with no unsupported numbers;
- the saved E13 record passes, and no other condition of any saved execution changes;
- six equivalent plain-text and Markdown forms pass;
- wrong counts (22, 24, 17, 230) fail;
- mismatched names and codes fail, and their brackets are left unchanged;
- Card delivery time is never attributed to Card delivery (four forms);
- the answer fails without the tool call or with the wrong split;
- unknown codes fail;
- unrelated parentheticals, a code after a code, line breaks, and a competing category in the merged clause all fail;
- positions are preserved, and exactly the two brackets change;
- the earlier versions are preserved: the default and C2 clause boundaries are unchanged, C3 alone or without C2 is refused, and the oracle for all 12 questions, the Q10 refusal and the E03 cases are unchanged;
- the saved corrected CSV is reproduced byte-identically, and each version recomputes.

**Mutation checks (actual; the file was restored after each, with the same SHA-256):**

| Mutation | Checks that failed |
|---|---|
| all parentheses merged under C3 | 4 |
| mismatched known codes accepted | 1 |
| any (unknown) code accepted | 3 |
| display name not required (code after code) | 1 |
| line break inside the brackets allowed | 1 (first survived; a check was then added) |
| name-to-bracket across a line break | 1 |
| C3 applied whenever C2 is | 8 |
| positions not preserved (bracket deleted) | 2 |
| underscore treated as markup | 1 |
| C3 allowed without C1 and C2 | 1 |
| case-insensitive code pattern and comparison | 1 |

Two mutants are equivalent:
- A case-insensitive comparison alone cannot be reached, because the code pattern is lowercase-only.
- A line break before the closing bracket cannot change an outcome, because the line break is itself a clause boundary that leaves the value's clause without a label.

**Found during development (fixed before reporting):** the first implementation accepted `(`card_arrival_`)`, because it treated the trailing underscore as italic markup. The unknown-code check caught it, and underscores were removed from the markup set.

**Verification (actual, offline):**
- `evaluate` → 13 / 15 / 16 / 17, with no disagreement.
- `compare-manual` regenerated before pytest.
- `pytest checks` → **488 passed** (471 + 17).
- `dry-run` → 20/20.
- `train_evaluate.py --config config.json` → freeze verified; `test-06de1b2430ad` and the Stage 3/4 results reproduced.
- The original campaign records, `agent_tests.json` and `manual_comparison.csv` are identical to `9163f0f`.
- The SHA-256 of 74 protected tracked files (frozen data, models, results outside `agent_evaluation/`, prompts, agent, tools, client, app and views, `train_evaluate.py`, `requirements.txt`) is unchanged.
- `git diff --check` clean.

### Final Stage 7 analysis and AT-06 comparison (2026-12-09, from `df61599`; committed in `396c2e9`; independently reviewed and approved by the student)
**Approval (student, 2026-12-09):** the independent GitHub review approved correction C3. It confirmed that all earlier scoring columns are unchanged and that only E13 changed under C3. "The student approves proceeding with the final Stage 7 analysis, including the final AT-06 manual-versus-agent comparison." No API request, execution, correction, agent/prompt/tool/condition change, UI change or retraining was made.

**Document:** `docs/stage7_final_evaluation.md`. It covers the four scoring versions, results by question and category, repeated-run consistency, time, requests and tokens, tools and grounding, the refusal/clarification/invalid-input behaviour, the failure analysis with trace references, the final AT-06 comparison and the requirement-by-requirement acceptance checklist.

**Reproducible results:** the new offline, read-only command `python agent_evaluation.py final-analysis` writes four deterministic files to `results/agent_evaluation/`:
- `final_executions.csv`;
- `final_by_question.csv`;
- `final_comparison.csv`;
- `final_analysis.json`.

They come from the original records only and contain no official-test figure.

**Headline results (actual):**
- **Correctness:** original **13/20 (65 %)**, C1 15/20, C1 + C2 16/20, C1 + C2 + C3 **17/20 (85 %)**. Among the 18 answered executions: 72.2 % / 83.3 % / 88.9 % / 94.4 %. C1–C3 were introduced after the campaign started (evaluation mechanism only), and the original score is kept beside the corrected one.
- **Completion:** 18/20; 0 agent failures. Infrastructure failures: E06 (504, 192.7 s) and E17 (503, 12.4 s).
- **Failure classes:**
  - validator false negatives: E01, E02 (C1), E03 (C2), E13 (C3);
  - retained failure E12: unsolicited but grounded substitute-model metrics. It is not a hallucination; it was kept failed by the student's AMB-22 decision;
  - infrastructure failures: E06, E17.
- **Repeated questions:** no contradictory facts across runs.
  - Q04 is identical in all three executions: the same pair, count 3 of n = 230, and the same three genuine messages.
  - Q07 is identical three times; Q10 gave three genuine refusals.
  - Q01's two answered runs both state 23. Their outcomes differ under C1 and C1 + C2 only because of the validator gap (C3), and E17 has no answer.
- **Resources:** answered time median 20.9 s (3.1–125.6 s); 40 API requests (38 ok, 2 failed); 191,723 tokens (91 % prompt).
- **Tool calls and claims:** 20 tool calls, all successful; 0 test-split calls; 0 corrections; 0 unsupported numeric claims in any execution. The original unsupported-ID claims are all the genuine settings run ID (C1).
- **AT-06 strict set (Q02, Q05, Q07, Q08; 4 manual measurements against 6 agent executions):**
  - manual: 4/4 correct, median 15 s, 3.5 clicks, 0 requests and 0 tokens;
  - agent: 6/6 correct after C1 (5/6 original), median of per-question medians 64.4 s;
  - agent, sum of medians: 274.9 s, 10 requests, 47,126 tokens; actual totals of the 6 executions: 332.5 s, 14 requests, 64,647 tokens.
  - Q04: the agent retrieved all three requested messages in all three executions; the current interface exposed only two (the third ranks 11th of 16 in a ten-item list without a pair filter).
  - Q10 is reported separately and Q11 is not applicable.
  - Q06 stays partial, with the student's clarification that guidance was given to locate the screen (recorded in the analysis; `manual_comparison.csv` unchanged). Q09's first reading is kept as a selection mistake, not attributed to the interface.
- **Acceptance checklist:** AT-01..AT-06, SW-02..SW-06, AC-12 and AC-13 are met, with evidence; AT-06 has documented limitations.
  - AC-01 is met on **macOS arm64 only**: Linux and Windows are untested, and it was not re-run in a fresh clone after `a0a4e3a`.
  - AC-15 (the report) belongs to Stage 8.

**Checks added (8):**
- five final-analysis checks:
  - byte-identical offline reproduction from copied records, read-only, with no official-test figure;
  - four versions and failure classes;
  - failure latency kept apart, and failed requests counted;
  - all three executions of each repeated question;
  - the comparison rules;
- an invalid manual timing is never reported;
- the AT-02 supported zero-mistake worked request is accepted (the branch existed but no check exercised it);
- a repository-wide check that no source or saved output contains an absolute path (DEC-27; positive control run).

**Mutation checks (actual):** each of nine mutations of the analysis rules was caught by two checks:
- failed executions counted in answer time;
- failed requests dropped;
- only the first run of each repeated question used;
- the sum of medians reported as actual totals;
- the E12 decision dropped;
- Q10 merged into the strict set;
- infrastructure failures misclassified;
- failure latency folded into question time;
- invalid manual timings reported (this one first survived on the real data, which has no such case; a synthetic check was added).

**Verification (actual, offline):**
- `evaluate` → 13 / 15 / 16 / 17, with no disagreement.
- `compare-manual` and `final-analysis` regenerated before pytest.
- `pytest checks` → **496 passed**.
- `dry-run` → 20/20.
- `train_evaluate.py --config config.json` → freeze verified; `test-06de1b2430ad` and the Stage 3/4 results reproduced.
- Original campaign records, `agent_tests.json`, `manual_comparison.csv`, `agent_results_corrected.csv`, `evaluation_corrections.json` and the preliminary comparison files are identical to `df61599`. The 74 protected files are unchanged.
- `git diff --check` clean.

### Stage 7 closure (2026-12-09)
- **Independent review:** approved the Stage 7 implementation and the final analysis at commit `396c2e9` ("stage 7 final evaluation").
- **Student approval:** Stage 7 was closed by the student's approval on 2026-12-09, given by submitting the closure prompt.
- **Wording corrections at closure** (`docs/stage7_final_evaluation.md`), with no result or measurement changed:
  - four executions (E01, E02, E03, E13) were affected by the three evaluation corrections, not three;
  - genuine run IDs may come from the frozen settings record, while source IDs must come from successful tool responses.

### Open items (as of 2026-12-09, after `c5f8948`)
1. ~~Post-evaluation UI usability revision~~: **done.** Independently reviewed, approved by the student after manual inspection, and committed and pushed in `c5f8948`.
2. **Known limitations carried forward:**
   - AC-01 is verified on macOS arm64 only, at `a0a4e3a`. Linux and Windows have not yet been independently verified; a fresh-clone verification of the final version remains part of Stage 8.
   - The manual comparison is a single, non-blind developer session.
   - Corrections C1–C3 came after the campaign started; the original results are preserved.
   - The AT-06 results describe the interface **before** the UI revision.
3. **Stage 8:** not started; needs explicit approval. Remaining work:
   - the report;
   - the three-minute recording;
   - the README deliverable links;
   - the fresh-clone and submission audit;
   - the release tag or commit hash, and submission.

## Post-evaluation UI usability revision (2026-12-09; after Stage 7 closed; independently reviewed, student-approved, committed and pushed in `c5f8948`)
**Approval:** the student approved a separate post-evaluation UI usability revision on 2026-12-09, given by submitting the closure prompt. It is not part of the Stage 7 experiment. Details and verification: [`docs/ui_usability_revision.md`](ui_usability_revision.md).
- **Compare models:**
  - a permanently visible blue/gold confusion-matrix legend: rows recorded, columns predicted, correct and mistake cells, independent scales, zero cells;
  - recorded- and predicted-category filters, with *show every matching mistake*, the total matching count, the most frequent pairs and an empty state;
  - captions and ⓘ tooltips for the metrics, calibration and the review rule;
  - the saved review-rule outcomes at the top of the renamed "Confidence and review rule" tab, as four separate tiles: routed automatically, sent to human review, wrong automatic routes, error among automatic routes.
- **Data overview:**
  - a data-roles expander for fit, selection, calibration and official test;
  - a duplicates and exclusions table that keeps the full original file (77 categories) apart from the 12 selected categories;
  - separate *Duplicate groups* and *Rows excluded* tiles.
- **Explore request groups:**
  - a prominent method / k / group strip with a default badge;
  - explanations of the method, k, group IDs, ARI, H(Y), MI and the shuffle range;
  - representative cards labelled "#rank · Source ID", with the score in full words.
- **All screens:** plain-word column headings, while the CSV exports keep the original column names. The Route screen has one caption explaining confidence and the threshold. The agent screen is unchanged.
- **Q04 verified:** the manual UI now retrieves all three Card delivery time → Card delivery selection mistakes (`train-01024`, `train-01115`, `train-01107`); the earlier ten-row list exposed only two.
- **Integrity:**
  - New helpers are in `app_guide.py`.
  - `app_data.py`, the agent, its tools and its prompt are byte-identical, and a check compares them with the code hashes in `agent_tests.json`.
  - No frozen artifact, result, campaign record or manual measurement changed, and no dependency changed.
  - AT-06 and the campaign evaluated the earlier interface and were not repeated.
- **Verification (actual):**
  - `checks/test_ui_usability.py`: 50 new checks; 8 mutation checks, all caught.
  - `pytest checks` → **546 passed**.
  - Freeze verified (`test-06de1b2430ad`); the Stage 7 derived results regenerate byte-identically; `git diff --check` clean.
- **Visual inspection: not performed by the AI.** One headless-Chrome attempt captured only the loading skeleton and was not pursued, following the student's instruction not to debug automated screenshots. **The student inspected the revised screens manually and approved them; ChatGPT independently reviewed the committed implementation and approved it** (both student-reported, after `c5f8948`).

## Independent review of commit `317edd2` (2026-12-06): five findings confirmed and fixed; fixes committed and pushed in `856503c`; confirmed by a second independent review

The student had ChatGPT independently review commit `317edd2` ("stage 6"). It confirmed the Stage 6 architecture, saved results, worked-request answers and frozen-artifact preservation, and reported five findings. **Each finding was first reproduced independently with the scripted fake client or a stubbed SDK (no live API call); all five were confirmed** and fixed, with regression checks. Every fix was mutation-tested: reverting it makes its check fail.

| # | Finding (verified reproduction) | Fix | Regression checks |
|---|---|---|---|
| 1 | The 600 s budget was only checked before a turn. A request started before the deadline ran past it: with a 1.0 s budget a slow request ended at 1.52 s and was accepted; no remaining budget reached the client | The remaining budget is passed to every request (`generate(..., timeout_s=remaining)`). Gemini caps the request timeout at min(180 s, remaining) through a per-request `GenerateContentConfig.http_options`, which the SDK merges over the client options and sends as `X-Server-Timeout`. No turn starts with less than `MIN_TURN_BUDGET_S` = 5 s left. Each turn records `request_budget_s`. **Residual (documented):** tool execution between turns (for example the first `predict_enquiry` loading the encoder) is not pre-empted, so a question can overrun by at most one tool call plus SDK overhead | `test_review1_request_uses_at_most_the_remaining_question_budget`, `test_review1_gemini_request_timeout_is_capped_by_the_budget` |
| 2 | Synthetic IDs `call-{i}` repeated across replies (`['call-0', 'call-0']`) | The adapter numbers ID-less calls with a per-client counter (`local-1`, `local-2`, …). These are never sent back; the provider's native format is preserved. The controller also makes trace-level `call_id`s unique (`id`, `id#2`) and keeps the provider's ID in `provider_call_id`, which is what is sent back | `test_review2_synthetic_call_ids_are_unique_across_replies` (checks the adapter's own IDs as well), `test_review2_repeated_provider_ids_get_unique_trace_ids` |
| 3 | `read_bytes` / `csv` / `json` opened `config.json` and the freeze manifest before refusing a prohibited path. The old spy test only asserted that no *test* file was opened | The path is resolved and validated (allow-list, `TEST_DERIVED_FILES`, path tricks) before any I/O in `read_bytes`, `json` and `csv`, including on cache hits | `test_every_test_derived_file_is_refused_before_opening` now asserts **no file at all** is opened (fresh and warmed-up access objects, every entry point); `test_path_tricks_and_unlisted_files_are_refused` covers every entry point |
| 4 | A question containing the key was sent to the provider, and after a refused save the unredacted trace was still displayed and downloadable | `run_question` refuses a question containing the configured key (any format) or a key-shaped string **before** anything is sent (`input` failure, question redacted). The returned trace is always redacted (`llm_client.redact_obj`); the screen redacts again before display, download and save, guards the controller call, and redacts its own fallback traces | `test_review4_question_with_configured_key_is_not_sent_and_ui_is_redacted` (AppTest: no request, nothing on screen or in session state/download/saved trace), `test_review4_model_output_containing_a_key_is_redacted_everywhere`, `test_traces_never_contain_credentials` (updated; the save guard is still tested directly) |
| 5 | Unexpected exceptions in setup (prompt read, settings, `new_history`), `append_reply` and `append_tool_results` crashed `run_question` | Every phase ends with a structured failure (`setup` or `internal`, redacted message) and keeps completed calls. A failing display callback is ignored. `run_question` never raises | `test_review5_history_failures_are_structured_and_keep_calls` (3 cases), `test_review5_setup_failures_are_structured`, `test_review5_failing_event_callback_does_not_break_the_controller` |

**Verification (actual):**
- `pytest checks` → **405 passed** (394 + 11 new). Two existing credential tests were updated because a key can no longer reach a trace; the save guard is still tested directly on a trace that contains a key.
- `pip check` clean; `git diff --check` clean.
- `verify_freeze` passes; `--stage verify` reproduced `test-06de1b2430ad` and the Stage 3/4 results.
- No change under `config.json`, `data/`, `models/` or `results/`; the five demonstration traces are byte-identical to `317edd2`.
- Credential scan of 107 committable files, the routine log and `git diff HEAD`: no real key. A broader pattern flagged one deliberately fake test value (`GEMINI_API_KEY=from-dotenv` written to a temporary `.env` in `checks/test_agent.py`), which was already in `317edd2` and is not a credential.
- No live API call was made for this review round.

**Files changed (committed in `856503c`):** `agent.py`, `llm_client.py`, `tools.py`, `views/assistant.py`, `checks/test_agent.py`, `checks/test_tools.py`, plus documentation (`SPEC.md`, `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `README.md`, `ai_log.md`).

## Stage 6 live verification (2026-12-06; completed; committed in `317edd2`)

**Outcome:** the live worked request was answered by Gemini through the general controller, both from the command line and through the Streamlit application. Both genuine traces pass every check against reference values recomputed from the saved results.

### Model decision (student approval, 2026-12-06)
`gemini-3.8-flash` was repeatedly overloaded (HTTP 503 / 504), so the student approved option B: **`gemini-3.6-flash`** (Stable, free tier, verified available to the key). DEC-42 was amended. The project `.env` `LLM_MODEL` line was changed to `gemini-3.6-flash` (the key line was untouched; file mode stays 600). The code default, `.env.example` and the free-tier allow-list (3.6-flash, 3.8-flash, 3.5-flash-lite) all agree. No paid model or service is reachable by configuration.

### Every live request in this session (reconciled)
The earlier report said "6 × 503". That was wrong: the correct count is **5 × 503**.

| # | UTC | Model | Request | Result | Evidence |
|---|---|---|---|---|---|
| 0 | 13:16:36 | 3.8-flash | worked-request check, old shell key (unintended) | 400 "API key not valid. Please pass a valid API key." | routine `506337bed3d4` |
| — | ~15:17 | 3.8-flash | `models.get` (metadata) | available | console only |
| 1 | 15:18:34 | 3.8-flash | worked request | 503 "This model is currently experiencing high demand. Spikes in demand are usually temporary. Please try again later." | `demonstrations/service_failure_503_e586d40f2f07.json` |
| 2 | 15:18:47 | 3.8-flash | worked request | 503 (same text) | `demonstrations/service_failure_503_0e3b0ea186ff.json` |
| 3 | 15:19:16 | 3.8-flash | worked request (retry run 1, attempt 1) | 503 | routine `010c2528b7a8` |
| 4 | ~15:20:50 | 3.8-flash | retry run 1, attempt 2 | **unknown, unrecorded**: its output was hidden by a `grep` filter and the process ended. Most likely the parse crash of #6 | none |
| 5 | 15:23:10 | 3.8-flash | retry run 2, attempt 1 | 503 | routine `465112091b6e` |
| 6 | ~15:24:40 | 3.8-flash | retry run 2, attempt 2 | **the model replied, then our code crashed** (`binascii.Error: Incorrect padding` in the trace scrubber); trace lost | traceback in the session log only |
| 7 | 15:26:59 | 3.8-flash | retry run 3, attempt 1 | 504 "Deadline expired before operation could complete." after 119.8 s (our 120 s timeout, sent as `X-Server-Timeout`) | routine `42a2025d74db` |
| 8 | 15:30:29 | 3.8-flash | retry run 3, attempt 2 | 504 (same) after 118.6 s | routine `0eb3d925310e` |
| 9 | 15:33:58 | 3.8-flash | retry run 3, attempt 3 | 503 | routine `dcfd31bfc4be` |
| (10) | ~15:35:30 | 3.8-flash | retry run 3, attempt 4 | **unknown**: the run was stopped on the student's instruction during or just before this attempt; no trace | none |
| — | later | all 3 allowed | `models.get` ×3 (metadata) | all available | console only |
| 11 | later | **3.6-flash** | one minimal function-calling request | OK: `ping(x=1)` with a provider call ID; 103 tokens; 10.6 s | console only |
| 12 | later | 3.6-flash | worked request, attempt 1 of 2 | reply 1 → `get_metrics(route…, selection)` OK; reply 2 → 503; 45.7 s; 3,649 tokens | `demonstrations/service_failure_503_7c16e825055e.json` |
| 13 | later | 3.6-flash | worked request, attempt 2 of 2 | **answered**; 3 replies, 2 requests, 0 corrections; 19,503 tokens; 131.2 s | **`demonstrations/worked_request_a2c3cd7a5a2d.json`** |
| 14 | later | 3.6-flash | the application demonstration (app.py → Ask the analysis agent), one attempt | **answered**; 3 replies, 2 requests; 19,902 tokens; 31.6 s | **`demonstrations/worked_request_app_bf75fbc98da1.json`** (and routine log) |

With 3.8-flash: 9 requests are known to have started (#1–#9). Eight have a known outcome: 5 × 503, 2 × 504, one reply lost to the crash. #4 is unknown, and #10 may have been in flight. The retry loops were replaced by a hard limit of two worked-request attempts (the student's instruction). #14 is the separately requested application demonstration, not a retry. No paid service was used, and no failure produced an answer. Every saved trace and log was scanned: none contains the key or a key-shaped string.

### Worked-request result (actual, gemini-3.6-flash)
- Calls:
  1. `get_metrics({"model_id": "route_minilm_lr_C10_T0.7652", "split": "selection"})`
  2. in the **next** reply: `find_examples({"split": "selection", "limit": 3, "filters": {"model_id": "route_minilm_lr_C10_T0.7652", "true_intent": "card_delivery_estimate", "predicted_intent": "card_arrival"}})`
- Answer: on selection (n = 230, run `dev-a4ac9cfe8fe4`), the largest mistake pair is recorded `card_delivery_estimate` (Card delivery time) predicted as `card_arrival` (Card delivery), with **3** mistakes. Examples `train-01024`, `train-01115`, `train-01107` with their original texts.
- Validation: recomputed from the development prefix of `predictions.csv`. Largest off-diagonal count 3; that pair is unique (next largest 2); the pair has exactly 3 messages. 22/22 checks pass for both traces:
  - the dependent request came in a later reply;
  - same model and subset; a largest pair; limit 3;
  - genuine examples, with min(3, matches) returned and original texts;
  - the answer names both categories, the count, n, the run reference and every source ID;
  - no unsupported IDs, no test access, limits respected, no key.
- The validator accepts any tied largest pair and any genuine matching examples, and supports the zero-mistake outcome. The same logic runs offline in `checks/test_agent.py::test_committed_worked_request_trace_is_supported_by_saved_results`.

### Defects found by the live runs (fixed, with regression checks)
| Defect | Fix |
|---|---|
| The trace scrubber base64-decoded Gemini's opaque thought signature (unpadded) and crashed; the exception escaped the controller, so the trace was lost (#6) | Signatures are never decoded (only their length is recorded). An unreadable reply becomes a visible `malformed` failure; any unexpected client error becomes a recorded `internal` failure that keeps the trace |
| `views/agent.py` shadowed the `agent.py` controller module when the page's folder came first on `sys.path` ("partially initialized module 'agent'"); found before any request was sent | Screen file renamed `views/assistant.py`; the deep link stays `/agent`; regression checks: no screen file may share a top-level module name, and the screen runs with `views/` first on the path |
| The new key does not have the classic `AIza` shape, so pattern guards alone would not catch it | Traces are always checked against the configured key's exact value; a scan of every committable file checks it too |
| 504s were caused by our own 120 s deadline | Request timeout 180 s; overall time limit 600 s per question (checked before every model turn; stop kind `time_limit`); SDK retries stay off |

### Verification (actual, final)
- `python -m pytest checks` → **394 passed** at that point (259 earlier + 90 `test_tools.py` + 45 `test_agent.py`); **405** after the review fixes in `856503c`.
- `pip check` clean; `git diff --check` clean; no trailing whitespace or absolute paths in the new files or traces.
- `verify_freeze` passes; `train_evaluate.py --config config.json --stage verify` → "freeze verified; official test evaluation reproduced (test-06de1b2430ad); Stage 3 and Stage 4 reruns reproduce the frozen development results".
- No change under `config.json`, `data/`, `models/` or `results/` (except the new `results/agent_traces/`). `config.json` SHA-256 `052b3d7d…c2ac`; manifest `adeb4884…57d1`.
- Credentials: 107 committable files plus the routine log contain neither the configured key nor a key-shaped string; `.env` is ignored, untracked, never committed, and has mode 600.

### Remaining limitations / open items
- The free-tier RPM/RPD of the student's project are still unrecorded; the student has been asked to provide them from aistudio.google.com/rate-limit before Stage 7's 20 executions.
- `gemini-3.8-flash` was overloaded throughout this session; `gemini-3.6-flash` also returned one 503. Expect transient 503s in Stage 7 and record them honestly.
- Free-tier data use (Google may use prompts and responses; human review) and the terms' 18+ and "professional or business purposes, not for consumer use" wording; Israel is an available region (the EEA/UK/Switzerland paid-only clause does not apply).
- Two requests (#4, #10) have no record; #6's reply was lost. All are documented above.
- The screen-recording deliverable and the `agent_tests.json` checks are Stages 7–8.

### Files (committed in `317edd2`)
- New: `tools.py`, `agent.py`, `llm_client.py`, `prompts/analysis_agent.txt`, `views/assistant.py` (replaces `views/agent.py`; git will show a delete plus a new file), `checks/test_tools.py`, `checks/test_agent.py`, `results/agent_traces/demonstrations/` (`worked_request_a2c3cd7a5a2d.json`, `worked_request_app_bf75fbc98da1.json`, `service_failure_503_e586d40f2f07.json`, `service_failure_503_0e3b0ea186ff.json`, `service_failure_503_7c16e825055e.json`).
- Modified: `app.py`, `checks/test_app.py`, `requirements.txt`, `.env.example`, `.gitignore`, `SPEC.md`, `PROJECT_STATUS.md`, `README.md`, `ROADMAP.md`, `docs/HANDOFF.md`, `ai_log.md`.
- Never commit: `.env`, `results/agent_traces/app_traces.jsonl` (both git-ignored).

## 1. Purpose and architecture
Academic project: Foundations of Data Science, Final Project Option A, "Customer-Enquiry Routing App". The goal is a Streamlit app for a bank's support manager that:
- classifies an enquiry into **12 BANKING77 categories** with calibrated probabilities;
- auto-routes it or flags it for human review using a threshold chosen on calibration data;
- lets the manager explore clusters and compare models;
- answers analysis questions through a bounded, tool-using LLM agent.

The authoritative spec is the course PDF, which is git-ignored (each developer gets their own copy). `SPEC.md` restates it with requirement IDs and PDF page references.

Planned modules (PDF p.23):

| Module | Responsibility |
|---|---|
| `train_evaluate.py` | Training, selection, calibration, clustering, frozen test evaluation |
| `data.py` / `models.py` | Data, representations, classifiers, temperature scaling, clustering |
| `app.py` | Streamlit app (five screens); loads saved artifacts only; writes only agent traces |
| `agent.py` / `llm_client.py` | Bounded agent controller and LLM provider adapter |
| `tools.py` | Five agent tools: schemas, registry, validation |
| `checks/` | pytest checks |

Existing so far: all modules above (`tools.py`, `agent.py`, `llm_client.py` since Stage 6); the agent screen is `views/assistant.py`.

## 2. Current implementation status
| Done | Not done |
|---|---|
| Stage 0: environment, docs, checks (approved, committed) | **Stage 8 (in progress, not complete):** commit and push of the approved final report and the documentation (student) |
| Stage 1A/1B: pinned download, exploration, frozen categories, grouped stratified split (approved, committed) | No open decision (DEC-47 finally approved 2026-12-27) |
| Pre-Stage-2 test cleanup (approved, committed) | Stage 8: assessor access is no longer needed (public repository, 2026-12-28) |
| **Stage 2: classifiers and selection** (reviewed, approved, committed `3e01aa4`); **pre-Stage-3 cleanup**: stage-independent temperature checks and overwrite protection DEC-34 (reviewed, approved, committed `76e0547`) | |
| **Stage 3: temperature, review rule, development evaluation** (approved, committed `493c912`) | |
| **Stage 4: PCA, 18 clustering runs, group quality, default** (approved, committed `9845393`) | Stage 8: final commit hash or release tag, and submission |
| **G-FREEZE: freeze + official test evaluation** (approved, committed `45c3744`) | |
| **Stage 5: Streamlit app, four screens** (approved, committed `76723d8`) | |
| **Stage 6: LLM analysis agent** (approved; committed `317edd2` + review fixes `856503c`) | |
| **Stage 7: testing and integration** (20/20 executions; original 13/20, corrected 17/20; final analysis; closed 2026-12-09; final commit `396c2e9`) | |
| **Post-evaluation UI usability revision** (independently reviewed, student-approved, committed and pushed `c5f8948`) | |
| **Stage 8: final report** `report.pdf` (complete 2026-12-22; ai_log #46, #49, #52; committed in `c25b52f`, revised in `8a5b6e5` and `d2aded8`; final version approved 2026-12-27, uncommitted), README deliverable links, and the fresh-clone audit of `d2aded8` (2026-12-27, macOS arm64) | |
| **Post-assessment revision** (committed `b85a4d5`, `3eee6d1`) and live re-test (2026-12-28, 6/8 passed, committed `2a7b7c8`); final 24-page `report.pdf` | Resubmission with the tag `resubmission-1` |
| **Stage 8: three-minute demonstration video** [`docs/demo.mp4`](demo.mp4) and its trace `results/agent_traces/demonstrations/worked_request_video_9d4ec7a87b11.json` (student-approved 2026-12-15, committed `e70a487`) | |

Review: the student approved every completed stage. Before approving, the student had ChatGPT independently review the GitHub repository: Stages 0–1 and the pre-Stage-2 cleanup (including checking all 1,530 development messages against the original `train.csv`), then Stage 2 (which produced the two pre-Stage-3 cleanup items), then the cleanup itself. The review's prompts and full findings are not stored in the repository; only the student-reported outcomes are recorded (`ai_log.md`, "Roles and review record").

### Stage 6 outcome (completed, independently reviewed, approved; committed `317edd2` + `856503c`)
- **Decisions (student-approved):** DEC-41 (AMB-12 filter combinations, AMB-13 `get_metrics` content with `mistake_pairs`, AMB-14 correction counting, AMB-18 traces), DEC-42 (Gemini API free tier, `google-genai==3.7.0`; model amended from `gemini-3.8-flash` to `gemini-3.6-flash` after repeated 503/504 overload), DEC-13 confirmed.
- **Files:** `tools.py` (five tools, settings record, schemas, registry, validation, data-access layer), `agent.py` (controller, traces, CLI), `llm_client.py` (Gemini adapter, scripted fake), `prompts/analysis_agent.txt`, `views/assistant.py` (link `/agent`); checks `test_tools.py` (90) and `test_agent.py` (56).
- **Leakage (DEC-26/39):** split checked before any I/O; allow-list plus refusal of every `TEST_DERIVED_FILES` path; shared result files read only up to the manifest's development byte prefix (test rows never read); all frozen files hash-checked; open spies on direct tool calls.
- **Verification:** see PROJECT_STATUS "Stage 6 final audit".
- **Live worked request:** answered and validated (22/22) via the CLI (`results/agent_traces/demonstrations/worked_request_a2c3cd7a5a2d.json`) and the app (`worked_request_app_bf75fbc98da1.json`): `card_delivery_estimate` → `card_arrival`, 3 mistakes of n = 230, run `dev-a4ac9cfe8fe4`, examples `train-01024`, `train-01115`, `train-01107`. Full record of every live request: the "Stage 6 live verification" section above.
- **Free-tier facts** (docs read 2026-12-06): no published RPM/RPD for these text models (read the project's limits in AI Studio); free-tier data may be used to improve Google products and read by human reviewers.

### Stage 5 outcome (approved; committed `76723d8`)
- **Run:** `streamlit run app.py`. The app loads saved artifacts only, and the first Route request loads the pinned encoder. Screens: Data overview, Route an enquiry, Explore request groups (with Group quality), Compare models (four panels), and "Ask the analysis agent — coming soon".
- **Files:** `app.py` (navigation shell), `views/*.py` (screens), `app_ui.py` (design system and components), `app_data.py` (data layer and Route inference), `app_charts.py` (figures), `app_guide.py` (post-evaluation help texts, legend, mistake filters; 2026-12-09), `.streamlit/config.toml` (theme), `assets/` (wordmark); `checks/test_app.py` (57 checks), `checks/test_ui_usability.py` (50 checks).
- **Presentation redesign (student request, presentation only):** original navy, brass and neutral identity; grouped navigation; Route decision card; readable tables; restyled charts. No scientific change. Approved by the student after their own inspection.
- **Verification:** AppTest walkthrough (no training, unchanged hashes); real headless server (all page paths HTTP 200); 259 checks pass; 60 artifacts byte-identical; freeze verified. Pre-redesign screenshots deleted on the student's instruction; none recaptured.
- AMB-06/07 resolved by the student (DEC-40). Coverage table and limitations: PROJECT_STATUS "Stage 5".

### G-FREEZE outcome (approved; official test, n = 480)
- **Freeze:** `determined.freeze`, payload SHA-256 `923dd1c1…fdc92`; `models/freeze_manifest.json` (SHA-256 `adeb4884…57d1`) with 45 frozen files and the development byte prefixes of the three result files. Verified before any test content was opened. The approved clustering wording was applied once, documentation-only.
- **Test subset:** 480 of 3,080 raw rows (40 per category). Duplicate audit: 0 within-test; 3 duplicate development messages (reported only).
- **Accuracy / macro-F1 / log-loss:**
  - baseline 0.0833 / 0.0128 / 2.5082
  - TF-IDF 0.9375 / 0.9373 / 0.3879
  - encoder 0.9437 / 0.9437 / 0.2290
  - **Route 0.9437 / 0.9437 / 0.1878**
- **Frozen rule t = 0.7:** 439 auto-routed, 12 wrong (error 2.73 % ≤ 5 %), 41 to review; calibration had 211 / 8 / 18 (3.79 %). All ten most confident mistakes were auto-routed.
- **Bootstrap:** Δ (TF-IDF − encoder) = 0.1589, interval [0.1222, 0.1992], favouring the encoder.
- **Test access order:** official test messages were first read only after the canonical freeze was verified; the 2,960 raw-row value of the trial was a reporting field only. Full chronology: PROJECT_STATUS "G-FREEZE clarifications".
- **Stage 6:** the agent must refuse every file in `train_evaluate.TEST_DERIVED_FILES` and every `subset == 'test'` row (DEC-39).
- Details: PROJECT_STATUS "G-FREEZE results"; `docs/gfreeze_test_notes.md`.

### Stage 4 outcome (approved; fit subset only)
- One shared PCA, 1,071 × 384 → 1,071 × 20, keeps 0.6898 of the variance. The embeddings are byte-identical to Stage 2's.
- 18 runs (K-means / diagonal mixture × k 6/12/18 × seeds 0/1/2): all converged, no empty groups.
- Mean ARI: K-means 0.768 / **0.911** / 0.771; mixture 0.658 / 0.839 / 0.672 (k = 6 / 12 / 18). Observed MI exceeds all 100 shuffled values in every setting. H(Y) = 2.4626 nats.
- **Default (approved): K-means, k = 12, seed 0** (DEC-37). The 2.5–97.5 % shuffle values form a reference range of MI under random relabelling with the groups held fixed (a permutation null distribution for this fit sample). They are not a confidence interval for a population MI.
- Settings: DEC-36 (AMB-10). Evidence: `docs/stage4_clustering_notes.md`.
- Outputs: `models/clustering/`, `results/clusters.csv` (19,278 rows), `clustering_results.csv` (6), `clustering_runs.csv` (18), `shuffled_mi.csv` (600), `cluster_groups.csv` (1,296), `config.json` `determined.clustering`.

### Stage 3 outcome (approved and committed; development subsets only)
- **T = 0.7651891597215025** for the Route classifier `minilm_lr_C10`, fitted on calibration only (bounded search over log T in [log 0.05, log 20]; converged; interior; grid-checked). Calibration log-loss 0.2901 → 0.2668. T < 1: the original probabilities were slightly underconfident.
- **Route model ID:** `route_minilm_lr_C10_T0.7652`.
- **Review rule: t = 0.7** (calibration: 211 of 229 auto-routed, 8 wrong, coverage 92.1 %, error 3.79 %). t = 0.5 and 0.6 failed on error (5.80 %, 5.86 %). The ≤ 5 % criterion is an observed in-sample calibration result on 229 messages (8 errors); it does not guarantee a population or future/test error below 5 % (p.9).
- Log-loss, Encoder → Route: fit 0.1165 → 0.0662, selection 0.2308 → 0.1986, calibration 0.2901 → 0.2668. Accuracy (0.9869 / 0.9304 / 0.9258) and confusion counts are unchanged.
- Outputs: `results/metrics.csv` (1,884 rows), `results/predictions.csv` (6,120), `results/calibration.csv` (78; `row_type` bin/threshold/saved_rule), `models/route_classifier.json`, `config.json` `determined.calibration`. Run ID `dev-a4ac9cfe8fe4`. Full tables: PROJECT_STATUS.md "Stage 3 results".
- No development subset is an independent held-out set (AMB-19 → DEC-35); only the official test set at G-FREEZE is.

### Stage 2 outcome (selection subset, n = 230; mean log-loss)
| Model | C=0.1 | C=1 | C=10 |
|---|---|---|---|
| TF-IDF + LR | 1.9972 | 0.8943 | **0.4117** (retained) |
| MiniLM + LR | 1.3384 | 0.4734 | **0.2308** (retained, **Route classifier**) |

Baseline (`baseline_freq`): 2.4621. Full precision values: `results/selection_scores.csv`. Decisions: `config.json` `determined.classification`. Both selected C values are at the top of the fixed grid (limitation; not extended).

## 3. Frozen dataset and category decisions
- **Source:** BANKING77, PolyAI-LDN/task-specific-datasets @ `9d081458ff52e53cf7e848f414e6e9344e4e6696`, CC-BY-4.0. Checksums are in `data/raw_manifest.json`.
- **Categories:** 12, in the frozen order (= probability index) in `data/intents.json`:
  - 0–3: `card_arrival` ("Card delivery"), `card_delivery_estimate`, `activate_my_card`, `card_linking`
  - 4–7: `card_not_working`, `declined_card_payment`, `card_payment_not_recognised`, `compromised_card`
  - 8–11: `lost_or_stolen_card`, `pin_blocked`, `change_pin`, `card_about_to_expire`
- **Duplicates:** key = lower-case + trim + collapse whitespace, punctuation kept (DEC-03). Conflicts are checked over all 77 labels before filtering (DEC-14); the result was **0 conflicts**, and 3 same-label pairs among the selected categories are each kept within one subset.
- **Split** (DEC-18, seed 42, grouped and stratified by message count):

  | Subset | Messages |
  |---|---|
  | fit | 1,071 |
  | selection | 230 |
  | calibration | 229 |
  | **total** | **1,530** |

  Per-category table: `data/processed/split_counts.csv`. `assignment_sha256 = d8372da22aa22a7fa54645701eef7049b63f4575106dc2f2511be8007cb568a4`.
- **`config.json`:** `inputs` holds the fixed settings (paths, dataset pin, category order, split, seeds, C grid, TF-IDF n-grams, encoder name and revision `1110a243…`, threshold grid, bins, bootstrap, clustering grid). `determined.classification` holds the Stage 2 decisions (selected C, retained models with hashes, Route method, effective settings). Since Stage 3, its `route_classifier` entry also has `temperature`, `temperature_note` and `route_model_id`. `determined.calibration` holds T, the optimiser record and the review rule with its calibration table. `train_evaluate.py` rewrites only `determined` and keeps the `inputs` text byte-for-byte.

## 4. Reproducibility (fresh clone)
```bash
git clone https://github.com/aloncaspi6/IntelligentEnquiryRouting.git && cd IntelligentEnquiryRouting
python3.11 -m venv .venv && source .venv/bin/activate      # Windows: py -3.11 -m venv .venv; .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python data.py download                                    # raw files -> data/raw/ (git-ignored), checksums verified
python data.py prepare --config config.json                # data/processed/ reproduced byte-identically
python -m pytest checks                                    # 462 checks pass at a0a4e3a (verified in a fresh clone, AC-01)
python train_evaluate.py --config config.json              # after G-FREEZE: verifies the freeze and reproduces the test
                                                           # evaluation and Stages 3-4 (DEC-24); never trains or writes
python train_evaluate.py --config config.json --stage verify   # the same verification, explicitly
# Canonical Stages 2-4, re-freezing and re-writing the test results are refused after G-FREEZE. Isolated reruns:
# python -c "import train_evaluate as T; T.run_stage2('config.json', models_dir='/tmp/s2/models', results_dir='/tmp/s2/results', update_config=False)"
```
Bit-identical reproduction needs the pinned versions (Python 3.11, numpy 2.4.6, pandas 3.1.1). Verified on macOS arm64, including the full fresh-clone check AC-01 (2026-12-07: new venv, 462 checks at `a0a4e3a`, frozen results reproduced, app served) and the final audit at `d2aded8` (2026-12-27: 581 checks, frozen results reproduced). On Windows 11 all 581 checks pass, but `train_evaluate.py` ends with `ReproducibilityError` (2026-12-26). Linux (note of 2026-12-28): the assessor's run of the original submission passed 580 of 581 checks; the one failure was the torch `+cpu` version suffix, which `checks/test_environment.py` now ignores. The full revised suite has not been recorded on Linux. `requirements.txt` pins direct dependencies only (student decision 2026-12-07, DEC-44).

## 5. Important files
| File | Responsibility |
|---|---|
| `SPEC.md` | All requirements (IDs + PDF pages); §23 decisions (DEC-01..31); §24 ambiguities; **§24a: what is still open** |
| `ROADMAP.md` | Stages 0–8, the G-FREEZE gate, and a requirement → stage traceability table |
| `PROJECT_STATUS.md` | Current state, statistics, decisions, verification, known issues |
| `CLAUDE.md` | Working rules for AI sessions |
| `ai_log.md` | Course-required AI development log (2/2/2 logged; corrected suggestions #2, #6) |
| `data.py` | `download`, `verify`, `explore`, `prepare`; `prepare_test` exists but is deferred to G-FREEZE |
| `models.py` | Baseline, TF-IDF + LR, frozen MiniLM + LR, stable log-loss, DEC-07 selection, model IDs; **Stage 3:** temperature softmax, `fit_temperature` (DEC-10), review-rule functions (DEC-11), Route model ID |
| `train_evaluate.py` | `--stage 2`: fit-only training, selection scoring, saving; `load_model` (hash- and order-checked). **`--stage 3`:** evaluation functions (`classification_scores`, `reliability_bins`, `paired_bootstrap`, `misclassified_examples`), Stage 3 pipeline, `check_stage3_writable`. **`--stage 4`:** cluster-quality functions (`contingency_table`, `entropy_nats`, `mutual_information_nats`, `shuffled_mutual_information`, `stability_ari`), Stage 4 pipeline, `check_stage4_writable`. **`--stage freeze` / `test` / `verify`:** G-FREEZE (`run_freeze`, `verify_freeze`, `run_test_evaluation`, `verify_frozen_reproducibility`). `--stage all` (default) = Stages 2–4 before the freeze, the reproducibility verification after it |
| `models/` | `baseline_freq.joblib`, `tfidf_lr.joblib`, `minilm_lr.joblib`, `model_registry.json`; **`route_classifier.json`** (T + review rule with the chosen model); **`clustering/`** (shared PCA, 18 runs, `clustering_registry.json`) |
| `results/selection_scores.csv`, `results/baseline_selection_score.csv` | Stage 2 scores |
| `results/metrics.csv`, `results/predictions.csv`, `results/calibration.csv` | Stage 3 development evaluation (schemas: SPEC DEC-35) |
| `results/clusters.csv`, `clustering_results.csv`, `clustering_runs.csv`, `shuffled_mi.csv`, `cluster_groups.csv` | Stage 4 clustering outputs (schemas: SPEC DEC-36) |
| `models/freeze_manifest.json`, `config.json` `determined.freeze` | G-FREEZE record and manifest (DEC-38) |
| `data/processed/test.csv`, `test_manifest.json`; `results/review_outcomes.csv`, `bootstrap.csv`, `bootstrap_resamples.csv`, `test_mistakes.csv`, `test_duplicate_audit.csv` | Official test subset and test-side results (G-FREEZE); test rows are also appended to the three Stage 3 CSVs |
| `docs/gfreeze_test_notes.md` | Official test evidence for the report |
| `docs/stage4_clustering_notes.md` | Stage 4 evidence for the report (quality table, default, unstable groups, three groups per setting) |
| `config.json` | `inputs` (fixed) / `determined` (`classification` = Stage 2, `calibration` = Stage 3, `clustering` = Stage 4) |
| `data/intents.json` | Frozen categories, names, definitions, order |
| `data/processed/` | `fit/selection/calibration.csv`, `split_manifest.json`, `split_counts.csv`, `exclusion_impact.csv`, `excluded_conflicts.csv` |
| `data/raw_manifest.json` | Source, licence, attribution, checksums |
| `results/stage1a/` | Training-only exploration outputs |
| `docs/stage1a_category_proposal.md` | Category evidence and the approved choice |
| `checks/` | `test_environment.py`, `test_data.py`, `test_split.py`, `test_models.py`, `test_calibration.py` (Stage 3), `test_clustering.py` (Stage 4), `test_gfreeze.py` (G-FREEZE), `test_app.py` (Stage 5), `conftest.py` |
| `app.py`, `views/`, `app_ui.py`, `app_data.py`, `app_charts.py`, `app_guide.py`, `.streamlit/` | Stage 5 Streamlit app (`streamlit run app.py`): shell, screens, design system, data layer, figures, theme (DEC-40) |

## 6. Testing status
- **Current baseline: 581 checks pass** (2026-12-27, macOS arm64, fresh clone of `d2aded8` and the working tree with the final report); freeze verified. Windows 11: 581 checks pass (2026-12-26); the strict freeze verification ends with `ReproducibilityError`.
- Earlier: 546 checks passed after the post-evaluation UI revision (`c5f8948`: 496 after the final Stage 7 analysis + 50 in `test_ui_usability.py`); freeze verified; `git diff --check` clean.
- Historical: 496 after the final Stage 7 analysis (`396c2e9`); 488 after C3; 469 with correction C2 (462 at `a0a4e3a` + 7 C2 checks). The 462 at `a0a4e3a` were also confirmed in a fresh clone with a new environment (AC-01, 2026-12-07, macOS arm64); the counts between that and the 581 at `d2aded8` (fresh clone, 2026-12-27) were not re-run in a fresh clone.
- Baseline after Stage 6 (`856503c`): 405 checks pass (259 earlier + 90 `test_tools.py` + 56 `test_agent.py`); `pip check` and `git diff --check` clean; freeze verified; audit in PROJECT_STATUS "Stage 6 final audit".
- Stage 5 (2026-11-26): 259 checks passed; `pip check` and `git diff --check` clean (202 earlier + 57 in `test_app.py`).
- Coverage:
  - environment: Python 3.11, any venv, pins
  - download integrity and tamper rejection
  - exact text preservation and stable IDs
  - normalisation, conflicts (cross-category and within-selection), duplicate isolation
  - category membership and order, `config.json` structure
  - stratification, coverage, seed reproducibility
  - dev/test separation, including a spy check that `prepare` never opens `test.csv`
  - Stage 2: probability validity and order, baseline proportions, fit-only TF-IDF, frozen 384-d unit-norm encoder, hand-calculated and stable log-loss, clipping, selection and tie rules, convergence, reload parity, byte-identical rerun, no calibration/test access (isolated-root run with an `open` spy), unchanged Stage 1 artifacts and `config.json` inputs; pickles independent of process history
  - Stage 3:
    - temperature: PDF softmax example, stability, argmax preservation, invalid T, recovery of a known T, lower/upper boundary rejection, optimiser failure / non-finite / bad-optimum rejection
    - review rule: PDF threshold table → 0.7; all-failing → review every enquiry; inclusive comparisons; N_t = 0 → undefined error
    - scores and bins: bin edges incl. 0.1 and 1.0; PDF Figure 2 bins; empty bins undefined; hand-calculated P/R/F1/macro-F1; DEC-09 zero denominators
    - bootstrap and mistakes: bootstrap seed 42 reproducible and paired; synthetic test-mistake selection
    - saved artifacts: structure, recomputation from predictions, consistency with config
    - leakage and reruns: isolated rerun (byte-identical; no test file opened; T fitted on the 229 calibration logits only); end-to-end review-every-enquiry path; no `freeze`; unchanged Stage 2 artifacts
  - G-FREEZE: freeze record and payload definition; 8 tampering cases (T, threshold, inputs, model, clustering model, development row, manifest, missing record); refusal of refreeze and of canonical Stage 2–4 writes; CLI `all` only verifies; official test subset (exact 12-category filter, raw texts/labels unchanged) and audit; test-row schemas, counts and recomputation; review outcomes, bootstrap (independent replication) and mistakes; verify mode writes nothing; a mismatch raises and is not overwritten; no test content is opened without a valid freeze; SW-02 with permuted test labels (frozen files, decisions and development results unchanged; predictions identical); documentation-only wording update
  - Stage 4:
    - formulas: hand-calculated H and MI (zero terms omitted; checked against scipy/scikit-learn); ARI permutation invariance
    - shuffle test: 100 shuffles, seed 42 reproducible, counts preserved, percentiles correct
    - representatives: ranking and ties; small and empty groups
    - fitting: no label parameters; K-means nearest centre, deterministic; mixture diagonal / reg_covar / probabilities valid; non-convergence is an error
    - guards: non-fit subsets rejected before opening
    - saved artifacts: registry, 18 runs, one PCA, assignments, quality and groups recomputed from saved files
    - isolated rerun: only `fit.csv` opened; every fit with `y=None`; exactly one PCA fit; byte-identical; reloaded models reproduce the assignments
    - unchanged Stage 3 artifacts and frozen decisions

## 7. Known limitations
- Small classes: `lost_or_stolen_card` has 12 messages in each of selection and calibration, `compromised_card` 13, so per-category scores there will be noisy.
- Some label ambiguity exists in the recorded data.
- The environment check rejects non-venv interpreters.
- Python.org macOS builds need certifi for HTTPS (already handled).
- **Stage 4 limitations:** PCA keeps 69 % of the variance. Seed instability outside the default (mixture k = 6 ARI 0.536–0.545). Some mixture membership probabilities are exactly 1.0, so their representative ranking falls back to source IDs. The default (approved) has three mixed groups, and its security group partly splits between seeds (73 / 32). `config.json` still says "pending independent review" (the wording at the time of the choice; left unchanged because the rerun guard compares the recorded default). Clustering runs single-threaded for bit-reproducibility (DEC-36(h)).
- **Stage 3 limitations:** T and t come from 229 calibration messages (8 wrong at t = 0.7); calibration scores are in-sample for T/t; small classes are noisy. The five design choices (`saved_rule` rows, Route ID with rounded T, long-format metrics, no text in predictions, confidence-ordered mistakes) were approved by the student; rationale in DEC-35(k).
- **Deferred review finding (G-FREEZE):** the independent ChatGPT review noted that three test helpers copy the canonical `config.json` and then call `write_determined` on the copy: `test_write_determined_preserves_inputs_bytes`, the `fresh_run` fixture and `_protected_root` (all in `checks/test_models.py`). Once G-FREEZE writes `determined.freeze` into the canonical config, `write_determined` will reject those copies with `OverwriteError`, and the tests will fail. This is deliberately **deferred to the G-FREEZE implementation**. The fix belongs there: for example, build the temporary config from `inputs` plus a non-frozen `determined`, or strip `freeze` from the copy before rewriting it.
- **Overwrite protection (DEC-34, now active):** Stage 3 recorded `determined.calibration` and a Route temperature, so `run_stage2` refuses to write the canonical `models/`, `results/` or `config.json`. Reproducibility runs use separate output folders with `update_config=False`. Stage 3 itself (DEC-35(g)) refuses canonical writes after `freeze`, and a canonical rerun must reproduce the recorded T and rule. Stage 4 (DEC-36(k)) likewise refuses canonical writes after `freeze`, and its reruns must reproduce the recorded default and assignments. G-FREEZE must use the key `freeze`. Stage 4's rerun guard now runs before any write (final-audit fix).
- **G-FREEZE test adaptations (done):** the seven documented items run against explicitly isolated, non-frozen temporary configs (`checks/conftest.py::nonfrozen_config_text`) or assert that the freeze is present and verified. Three development-row structure tests that the Stage 4 audit missed, and three consequences of authorised changes, were also adapted (PROJECT_STATUS "Known issues"). Production protections were not relaxed.
- Stage 2: selected C at the top of the grid for both methods; encoder loading contacts the Hugging Face Hub even when cached; MiniLM embeddings vary by about 1e-7 with batch composition (DEC-33).
- Open decisions: none. DEC-47 (test-only) and its correction were finally approved by the student on 2026-12-27. All AMB-* items are resolved (latest: AMB-21 → DEC-43(l), AMB-22 → DEC-43(m)); DEC-45 records the Stage 7 closure and the UI revision.
- **Stage 7 and UI limitations:** AC-01 is verified on macOS arm64 only (fresh clones of `a0a4e3a` and `d2aded8`); on Windows 11 all checks pass but the strict freeze verification does not. Linux (note of 2026-12-28): the assessor's run of the original submission passed 580 of 581 checks; the one failure was the torch `+cpu` version suffix, which `checks/test_environment.py` now ignores. The full revised suite has not been recorded on Linux. The AT-06 manual comparison is a single, non-blind developer session. Corrections C1–C3 came after the campaign started (originals preserved). The AT-06 results describe the interface before the UI revision, and the revision has not been evaluated with users.

## 8. Data-leakage restrictions (non-negotiable)
- **fit**: the only subset used to fit vectorisers, LR, baseline frequencies, PCA and clustering.
- **selection**: only to choose C per method and the Route classifier.
- **calibration**: only to fit T and choose the review threshold.
- **Official test**: not scored, read or inspected until **G-FREEZE**, after categories, C, Route model, T, threshold and clustering default are frozen and their hash is recorded. Reruns afterwards are only to verify reproducibility (DEC-24); no decision may change because of test results. Test duplicate audits happen at G-FREEZE and are report-only (DEC-19).
- **Agent tools** reject test access in the data-access layer, before any file opens (DEC-26).
- **Undefined statistics** stay undefined, never 0 (DEC-25).

## 9. Next steps
_The current next steps are in "Post-assessment revision" at the top (2026-12-28). The list below is from before that revision; the repository is now public, so no assessor access is needed._
1. **Stage 8 (in progress, not complete):** the three-minute demonstration video and its trace are done and student-approved (2026-12-15, `e70a487`). The final report (`report.pdf`) and the README deliverable links are complete (2026-12-22). The fresh-clone audit of `d2aded8` passed and the final report version was approved (2026-12-27). Remaining: commit and push of the approved `report.pdf` and the documentation (student); the final commit hash or release tag; assessor access to the private repository; submission. No code development, training or campaign execution remains. History: Stage 7 closed on 2026-12-09; the UI revision was committed in `c5f8948`; **all 20 live executions recorded** (session 3, 2026-12-09: E10–E20; original 13/20, C1 15/20, C1 + C2 16/20). Done 2026-12-09: AMB-21 → correction C3 (C1 + C2 + C3 17/20, only E13 changed); AMB-22 → E12 retained as a failure. Done 2026-12-09: final Stage 7 analysis, AT-06 comparison and acceptance checklist (`docs/stage7_final_evaluation.md`). Earlier: 9 of 20 recorded (E01–E09) by 2026-12-07. Done 2026-12-07: AT-06 manual session documented, with a preliminary comparison. The student accepted the session as the AT-06 manual measurement and approved Q06 = partial (2026-12-07). Next: E10–E20 (11 executions) from the next Pacific day with the dashboard figure; then the result analysis (three scoring versions) and the final AT-06 comparison. Details: PROJECT_STATUS "Stage 7".

## 10. Instructions for a new developer or AI session
1. Read `CLAUDE.md`, then this file, `PROJECT_STATUS.md`, `SPEC.md` (especially §23–§24a) and `ROADMAP.md`. Get the course PDF from the student or the course site.
2. Reproduce the environment and data (§4) and run `python -m pytest checks` before changing anything.
3. Work only on a stage the student has explicitly approved; stop when it is done.
4. **The student handles all git staging, commits and pushes.** Do not run `git add`, `commit` or `push`.
5. Never fabricate results, counts, traces or AI-log entries. Report failures as they happened. Keep the docs in sync at the end of each stage.
