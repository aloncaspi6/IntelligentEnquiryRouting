# PROJECT_STATUS.md

_Last updated: 2026-12-28, from `0c6ae80` (final 24-page `report.pdf`; post-assessment live re-test 6/8 passed; next section). Earlier: 2026-12-27, from `d2aded8` (fresh-clone audit of `d2aded8` passed on macOS arm64; final editorial revision of `report.pdf` approved by the student, ai_log #52; uncommitted; Stage 8 in progress, submission steps outstanding). Earlier the same day, from `8a5b6e5` (DEC-47 corrected and finally approved; ai_log #47 to #51; 581 checks pass on Windows 11; Stage 8 in progress, submission steps outstanding). Earlier: 2026-12-22, from `cd196a8` (final report complete; documentation synchronized; 581 checks pass on macOS; Windows statement corrected on 2026-12-26: all 581 checks pass there, the strict freeze verification does not; Stage 8 in progress, submission steps outstanding; uncommitted). Earlier: 2026-12-15, from `e70a487` ("Final video": the student-approved demonstration video and its trace committed; Stage 8 in progress, not complete; the documentation update for the video is uncommitted). Earlier the same day, from `bcf4960` (keyboard-hint fix committed; DEC-46 Assistant model selection approved, uncommitted; see the current status). Earlier: 2026-12-09, from `c5f8948` (documentation-only final synchronization before Stage 8; the current status is the next section). Historical status lines, newest first: (At `396c2e9`: **Stage 7 CLOSED: approved by the independent review and the student; two wording corrections in `docs/stage7_final_evaluation.md`, no result changed. Post-evaluation UI usability revision implemented (`docs/ui_usability_revision.md`); 546 checks pass; awaits student review; uncommitted; Stage 8 not started.** Earlier, from `df61599`: **Final Stage 7 analysis and AT-06 comparison complete: `docs/stage7_final_evaluation.md` and `agent_evaluation.py final-analysis`; original 13/20 (65 %), C1 15/20, C1 + C2 16/20, C1 + C2 + C3 17/20 (85 %); acceptance checklist done (AC-01 macOS arm64 only); 496 checks pass; Stage 7 ready for independent review and final student approval, not approved; uncommitted.** C3 and the AMB-22 decision were committed in `df61599` and independently reviewed and approved. Earlier, after `9163f0f`: **Evaluation correction C3 (AMB-21, student approval) implemented; AMB-22 resolved by keeping E12 failed; four scoring versions: original 13/20, C1 15/20, C1 + C2 16/20, C1 + C2 + C3 17/20 (only E13 changed); 488 checks pass; uncommitted; stops for independent review; final Stage 7 analysis not started.** Before C3: **Stage 7 live campaign complete: session 3 (2026-12-09) recorded E10–E20; all 20 executions recorded; original 13/20, C1 15/20, C1 + C2 16/20**; E12 and E13 fail through two new validator issues, AMB-21 and AMB-22, which await the student's decision (no correction applied); E17 a 503 infrastructure failure; 471 checks pass; final Stage 7 analysis not started (awaits approval); session-3 records not yet committed. Earlier: Stage 6 approved and closed (`317edd2` + `856503c`); Stage 7 approved and in progress: live campaign sessions 1 (E01, committed in `a0a4e3a`) and 2 (E02–E09) done; **9 of 20 executions recorded; original 5/9, C1 7/9, C1 + C2 8/9**; correction C2 (AMB-20) implemented; **469 checks pass**; **AC-01 verified on macOS arm64**; `requirements.txt` unchanged (student decision); E10–E20 remain; session 2, C2 and AC-01 committed in `fdc9241`; **AT-06 manual session (2026-12-07) documented, with a preliminary comparison of 9 executions (`compare-manual`); 471 checks pass**; final AT-06 analysis pending; **Stage 8 not started**)_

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
  - **Files:** [`docs/demo.mp4`](docs/demo.mp4) (11,034,101 bytes, SHA-256 `96681e7a…5f5d`) and its agent trace `results/agent_traces/demonstrations/worked_request_video_9d4ec7a87b11.json` (SHA-256 `860ce04b…9d30f`). Both are unchanged since `e70a487`.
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
**Approval:** the student approved a separate post-evaluation UI usability revision on 2026-12-09, given by submitting the closure prompt. It is not part of the Stage 7 experiment. Details and verification: [`docs/ui_usability_revision.md`](docs/ui_usability_revision.md).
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

## Current stage
- **Completed, reviewed, approved, committed and pushed:** Stage 0, Stage 1 (1A + 1B), the pre-Stage-2 test cleanup, Stage 2 (classification models), and the pre-Stage-3 cleanup (stage-independent temperature checks; overwrite protection DEC-34).
- Stage 2 and the pre-Stage-3 cleanup were independently reviewed by ChatGPT through the GitHub repository before the student approved them (see the review record below).
- **Stage 3 — Calibration and Evaluation (development subsets): completed:** implemented 2026-11-26, approved together with the five DEC-35(k) design choices and the serialization fix, final audit done, then independently reviewed, approved, committed and pushed by the student (commit `493c912`).
- **Stage 4 — Clustering: completed** — approved (all design decisions), final audit done, committed and pushed by the student (commit `9845393`).
- **G-FREEZE — completed:** approved by the student (DEC-38, DEC-39, the new result files, message text in `test_mistakes.csv`), committed and pushed (commit `45c3744`, "G").
- **Stage 5 — Statistical web application: completed** — approved by the student (2026-11-26), committed and pushed (commit `76723d8`, "stage 5").
- **Stage 6 — LLM analysis agent: completed, independently reviewed, APPROVED by the student (2026-12-06), committed and pushed.** Original commit `317edd2` ("stage 6"). A ChatGPT review of `317edd2` raised five findings; all five were confirmed and fixed, the fixes were committed and pushed in `856503c` ("stage 6 review fixes"), and a second independent ChatGPT review confirmed all five fixes (as reported by the student). DEC-41 and DEC-42 apply; the approved LLM is **`gemini-3.6-flash`, Gemini API free tier**. Baseline after Stage 6: **405 passing checks**. Both genuine worked-request demonstrations (CLI `worked_request_a2c3cd7a5a2d`, app `worked_request_app_bf75fbc98da1`) succeeded and were validated. All frozen artifacts and scientific results are unchanged.
- **Stage 7 — Testing and Integration: CLOSED (2026-12-09): independently reviewed and approved by the student (final commit `396c2e9`).** Started 2026-12-06. Pre-campaign checkpoints `ff1f40b` and `b3f9ef3` (reviewed and approved). **The live campaign was approved and started on 2026-12-06.** Session 1 (2026-12-06, committed `a0a4e3a`): E01. Session 2 (2026-12-07): E02–E09. Session 3 (2026-12-09): E10–E20. **All 20 executions recorded; original 13/20 passed, C1 15/20, C1 + C2 16/20** (E03 a validator false negative, AMB-20, resolved by correction C2 on 2026-12-07; E06 a 504 and E17 a 503 infrastructure failure). C1 was independently reviewed (ChatGPT, `a0a4e3a`) and approved by the student on 2026-12-07. Session 3 committed in `9163f0f`; correction C3 (AMB-21; C1 + C2 + C3 17/20, only E13 changed) and the AMB-22 decision (E12 kept failed) committed in `df61599` and independently reviewed and approved. **Final Stage 7 analysis and AT-06 comparison done (2026-12-09; `docs/stage7_final_evaluation.md`), committed in `396c2e9`, independently reviewed and approved; Stage 7 closed.** See "Stage 7".
- **Post-evaluation UI usability revision (2026-12-09): completed, independently reviewed, student-approved after manual inspection, committed and pushed in `c5f8948`.** See "Post-evaluation UI usability revision".
- **Stage 8: IN PROGRESS, NOT complete.** The final report (`report.pdf`) is complete and its final version is approved by the student (2026-12-27, uncommitted). The fresh-clone audit of `d2aded8` passed (2026-12-27). The three-minute demonstration video and its worked-request trace are complete and approved by the student (2026-12-15, committed in `e70a487`). No planned code development, model training or campaign execution remains.
- Not yet done (Stage 8):
  - commit and push of the approved `report.pdf` and the documentation (student); the final commit hash or release tag; assessor access to the private repository; submission
  - Done in Stage 8 (2026-12-27): final fresh-clone and submission audit of `d2aded8` (macOS arm64); final editorial revision of `report.pdf` (ai_log #52)
  - Done in Stage 8 (2026-12-22): final report `report.pdf`; README deliverable links
  - Done in Stage 8 (2026-12-15): three-minute demonstration video `docs/demo.mp4` and trace `worked_request_video_9d4ec7a87b11.json`
  - Done in Stage 7 (2026-12-07): AT-06 manual session documented; preliminary comparison (`compare-manual`)
  - Done in Stage 7: test set and runner; E01–E20 (campaign complete 2026-12-09); corrections C1, C2 and C3; AC-01 (macOS arm64); final analysis, AT-06 comparison and acceptance checklist (2026-12-09; 496 checks passed at that time)
  - Done after Stage 7: post-evaluation UI usability revision (`c5f8948`; 546 checks pass)

## Repository status
- Remote: `origin` = `https://github.com/aloncaspi6/IntelligentEnquiryRouting.git` (public; checked 2026-12-28. Statements below that call it private are historical).
- Branch `main`: on 2026-12-27, HEAD = `d2aded8`, equal to the local record of `origin/main` (no fetch). Uncommitted: the approved final `report.pdf` and the documentation update (`README.md`, `PROJECT_STATUS.md`, `SPEC.md`, `ROADMAP.md`, `docs/HANDOFF.md`, `ai_log.md`). Earlier record: on 2026-12-27, before the DEC-47 documentation commit, HEAD = `8a5b6e5`, equal to the local record of `origin/main` (no fetch). Earlier record: HEAD `cd196a8`, identical to `origin/main` (checked 2026-12-22). Uncommitted: `report.pdf` (new) and the documentation synchronization (`README.md`, `PROJECT_STATUS.md`, `SPEC.md`, `ROADMAP.md`, `docs/HANDOFF.md`, `ai_log.md`). Earlier record: on 2026-12-15, HEAD `e70a487`, clean tree. The last code change is `6e1efee` (DEC-46 and the DEC-47 checks); `ac75ee3` changed checks and documentation only. Earlier record: on 2026-12-09, HEAD `87083f5`.
- History (all commits and pushes made by the student, except the pull-request #1 commits, which a collaborator authored and merged):

  | Commit | Message | Content |
  |---|---|---|
  | `2732133` | first | Stage 0 |
  | `a1a2c03` | - | Stage 1 (1A + 1B) |
  | `cd7a48c` | -- | pre-Stage-2 test cleanup |
  | `79f753a` | --- | first session handoff documentation |
  | `3e01aa4` | stage 2 | Stage 2: classifiers, selection, saved models |
  | `76e0547` | stage 2 fix | pre-Stage-3 cleanup: temperature checks, DEC-34 overwrite protection |
  | `577f087` | stage 2 done | Stage 2 session-handoff documentation |
  | `493c912` | stage 3 | Stage 3: calibration, review rule, development evaluation, final audit |
  | `9845393` | stage 4 | Stage 4: PCA, clustering, group quality, default, final audit |
  | `45c3744` | G | G-FREEZE: freeze, official test evaluation, clarifications |
  | `76723d8` | stage 5 | Stage 5: Streamlit application (four screens, redesigned UI) |
  | `317edd2` | stage 6 | Stage 6: LLM analysis agent, live worked request, audits |
  | `856503c` | stage 6 review fixes | Stage 6: fixes for the five independent-review findings |
  | `ff1f40b` | stage 7 | Stage 7 pre-campaign checkpoint: test set, references, pass conditions, runner (before any live execution) |
  | `b3f9ef3` | stage 7 a | Final pre-campaign checkpoint: validator edge-case fixes, AT-06 protocol, session options (reviewed and approved) |
  | `a0a4e3a` | stage 7 b | Live campaign session 1 (E01) records and evaluation correction C1 (independently reviewed; C1 approved 2026-12-07) |
  | `fdc9241` | stage 7 c | Session 2 (E02–E09) records, evaluation correction C2, AC-01 record, documentation |
  | `410cacd` | stage 7 manual evaluation | AT-06 manual session record and preliminary comparison |
  | `9163f0f` | stage 7 live campaign completed | Session 3 (E10–E20) records; campaign complete (20/20) |
  | `df61599` | stage 7 evaluation correction C3 | Correction C3 (AMB-21) and the AMB-22 decision (independently reviewed and approved) |
  | `396c2e9` | stage 7 final evaluation | Final Stage 7 analysis, AT-06 comparison, acceptance checklist (independently reviewed and approved; Stage 7 closed) |
  | `c5f8948` | post-evaluation UI usability improvements | Stage 7 closure record and the post-evaluation UI usability revision (independently reviewed and student-approved) |
  | `87083f5` | final development documentation sync | Documentation-only synchronization before Stage 8 (ai_log #38) |
  | `4573b0a` | Finalize documentation consistency before Stage 8 | Documentation cleanup after the independent repository audit (ai_log #39) |
  | `c8b24a6`, `c35dff6`, `1148b69`, `6469b07`, `7816df6` | (pull request #1, `windows-fixes`, by a collaborator) | `.gitattributes` (LF everywhere), explicit UTF-8/LF writes in `data.py` and `checks/test_data.py`, README Windows notes |
  | `7e44f52` | Merge pull request #1 from aloncaspi6/windows-fixes | Merge of the Windows fixes (by the collaborator) |
  | `bcf4960` | Hide Streamlit keyboard shortcut hints | Keyboard-hint fix (ai_log #40) |
  | `6e1efee` | final? stage 7 | DEC-46 Assistant model selection (ai_log #41) and the DEC-47 cross-platform checks (ai_log #42) |
  | `ac75ee3` | Fix cross platform | DEC-47 revision: controlled baselines, no platform skips (ai_log #43; DEC-47 was pending Windows verification at that commit) |
  | `e70a487` | Final video | Stage 8: demonstration video `docs/demo.mp4` and its worked-request trace (student-approved) |
  | `cd196a8` | Document completed Stage 8 demonstration video | Documentation of the demonstration video (ai_log #44, #45); the evidence snapshot cited in `report.pdf` |

- Stage 6 is committed in `317edd2` and its review fixes in `856503c`. Stage 7 commits: pre-campaign checkpoints `ff1f40b`, `b3f9ef3`; session 1 + C1 `a0a4e3a`; session 2 + C2 + AC-01 record `fdc9241`; AT-06 manual session `410cacd`; session 3 `9163f0f`; correction C3 + AMB-22 decision `df61599` ; final Stage 7 analysis `396c2e9`; post-evaluation UI revision `c5f8948` (all committed and pushed; at the time of this line HEAD was `df61599` = `origin/main`, clean tree after `git fetch` at the start of the final-analysis session). **Not yet committed:** the final Stage 7 analysis package (`agent_evaluation.py final-analysis`, eight checks, `results/agent_evaluation/final_*.csv/json`, `docs/stage7_final_evaluation.md`) and this documentation update.
- Documentation fix: commit `76723d8` contained a corrupted row in the approval table below (a literal `\1` and `\n` from a bad regex replacement, which collapsed the G-FREEZE, Stage 5 and independent-review rows into one line). It was rebuilt in Stage 6 from the original row text in `45c3744`.
- **Git rule:** the student performs all staging, commits and pushes manually. AI sessions must not run `git add`, `commit` or `push`.

## Review and approval record
| Work | Built by | Reviewed / approved |
|---|---|---|
| Stage 0: environment, SPEC/ROADMAP/docs | Claude Code | Student approved; student corrections recorded (ai_log #2) |
| Stage 1A: download, training-only exploration, category proposal | Claude Code | Student approved; selected the recommended set without substitutions |
| Stage 1B: frozen categories, config, grouped stratified split | Claude Code | Student approved |
| Pre-Stage-2 test cleanup | Claude Code, from the student's correction list (ai_log #6) | Student approved |
| Stage 2: classifiers and selection | Claude Code (ai_log #7, #8) | **Approved by the student** after an independent ChatGPT review of the GitHub repository. Committed `3e01aa4`, pushed |
| Pre-Stage-3 cleanup (temperature checks, overwrite protection) | Claude Code, from the student's two-item list, itself a result of the review (ai_log #9) | **Approved by the student** after an independent ChatGPT review. Committed `76e0547`, pushed |
| Stage 3: temperature scaling, review rule, development evaluation | Claude Code (ai_log #10, #11) | Started on the student's explicit approval; results, the five design choices and the serialization fix approved; final audit done; **independently reviewed, approved, committed (`493c912`) and pushed** |
| Stage 4: PCA, 18 clustering runs, group quality, default | Claude Code (ai_log #12, #13) | Started on the student's explicit approval; approved (all design decisions); final audit (ai_log #14); **committed (`9845393`) and pushed** |
| G-FREEZE: freeze, official test evaluation, test adaptations | Claude Code (ai_log #15, #16) | Started on the student's explicit approval; approved; **committed (`45c3744`) and pushed** |
| Stage 5: Streamlit application | Claude Code (ai_log #17, #18, #19) | Started on the student's explicit approval (2026-11-26, with the AMB-06/AMB-07 resolutions); redesigned on the student's request; **approved by the student (2026-11-26); committed (`76723d8`) and pushed** |
| Stage 6: LLM analysis agent | Claude Code (ai_log #20–#24) | Started on the student's explicit approval (2026-12-06) with DEC-41 and DEC-42; committed `317edd2`; ChatGPT review → five findings, all confirmed and fixed (ai_log #24), fixes committed `856503c`; a second ChatGPT review confirmed the fixes (student-reported); **approved by the student (2026-12-06)** |
| Stage 7: testing and integration | Claude Code (ai_log #25–#36) | Started on the student's explicit approval (2026-12-06); design reviewed (ai_log #26, #27); checkpoints `ff1f40b`, `b3f9ef3` reviewed and approved; **live campaign approved and started 2026-12-06**; C1 (`a0a4e3a`) independently reviewed and approved 2026-12-07; continuation approved 2026-12-07 (9/20 recorded); C2 approved 2026-12-07 (pending independent review); session 3 approved 2026-12-09 (20/20 recorded, ai_log #34); C3 approved and AMB-22 decided 2026-12-09 (ai_log #35; committed `df61599`, independently reviewed and approved); final analysis 2026-12-09 (ai_log #36; `396c2e9`); **independently reviewed and approved; closed 2026-12-09** |
| Post-evaluation UI usability revision | Claude Code (ai_log #37) | Approved by the student 2026-12-09 as a separate revision after Stage 7 closed; ChatGPT independently reviewed the committed implementation and approved it; **approved by the student after manual inspection; committed and pushed in `c5f8948`** |
| Stage 8: three-minute demonstration video (`docs/demo.mp4`) and its worked-request trace | The student, with ChatGPT assisting an external recording and editing script (ai_log #44); the agent run in the video used Gemini (`gemini-3.5-flash-lite`); verification and documentation by Claude Code (ai_log #45) | **Approved by the student 2026-12-15** after several reviewed iterations; committed and pushed in `e70a487`. Stage 8 as a whole is not complete |
| Independent review of Stages 0, 1A, 1B, the pre-Stage-2 cleanup, Stage 2 and the pre-Stage-3 cleanup | ChatGPT, via the GitHub repository (arranged by the student) | Reported by the student: the review included checking all 1,530 development messages against the original BANKING77 `train.csv`, and the work was approved. For Stage 2 it led to the two pre-Stage-3 cleanup items, and later to the deferred G-FREEZE fixture finding (Known issues). The review's prompts and full findings are not stored in this repository; only the student-reported outcomes above are recorded. |

## Completed work
- **Stage 0:**
  - `.venv` with Python 3.11.5 and pinned `requirements.txt`
  - `.gitignore`, `.env.example` (no credentials), VS Code settings
  - SPEC/ROADMAP/README/CLAUDE/ai_log
  - environment checks
- **Stage 1A:**
  - `data.py download/verify/explore`, pinned to PolyAI commit `9d08145…` (CC-BY-4.0), with git blob SHA-1 and SHA-256 integrity checks
  - `data/raw_manifest.json`
  - training-only exploration in `results/stage1a/`
  - category proposal in `docs/stage1a_category_proposal.md`
- **Stage 1B:**
  - `data/intents.json`: 12 categories **frozen 2026-11-25**, explicit order
  - `config.json`: `inputs` filled; `determined` empty
  - `data.py prepare` builds `data/processed/` (subsets, impact table, counts, manifest)
  - `prepare_test` implemented separately; not run on real data
- **Pre-Stage-2 cleanup:** three over-strict checks generalised:
  - config check: `determined` may be populated later
  - environment check: any virtual environment accepted, not only `<repo>/.venv`
  - test-separation check: legitimate G-FREEZE test artifacts allowed

  Stage 1 artifacts unchanged.

- **Stage 2 (2026-11-25; approved):**
  - `models.py`: frequency baseline, TF-IDF + LR, frozen MiniLM + LR, stable log-loss, DEC-07 selection rules, model IDs
  - `train_evaluate.py --config config.json --stage 2`: fit-only training, selection scoring, persistence, reload-parity self-check, `config.json` `determined.classification`
  - artifacts in `models/` and `results/`; `checks/test_models.py` (26 checks)
  - DEC-08 approved; DEC-22 verified against scikit-learn 1.9.1; DEC-32/33 added

- **Stage 3 (2026-11-26; approved in principle; later finally approved and committed in `493c912`):**
  - `models.py`: stable temperature softmax / log-softmax; `fit_temperature` (DEC-10, with convergence, finiteness, boundary, loss and grid checks); review-rule functions (DEC-11); Route model ID
  - `train_evaluate.py --stage 3`: evaluation functions (`classification_scores` DEC-09, `reliability_bins`, `paired_bootstrap`, `misclassified_examples`) and the Stage 3 pipeline; overwrite rules (DEC-35(g)); `--stage all` now runs Stage 3 (and skips the protected Stage 2 with a message)
  - outputs: `results/metrics.csv`, `results/predictions.csv`, `results/calibration.csv`, `models/route_classifier.json`, `config.json` `determined.calibration`
  - `checks/test_calibration.py` (45 checks) and one check added to `checks/test_models.py`
  - also fixed: a latent Stage 2 pickle-determinism defect found during verification (DEC-35(i), ai_log #11); canonical Stage 2 files unchanged

- **Stage 4 (2026-11-26; approved in principle; later finally approved and committed in `9845393`):**
  - `models.py`: shared PCA, K-means, diagonal Gaussian mixture (DEC-36 settings, single-threaded), assignments, representatives
  - `train_evaluate.py --stage 4`: ARI, entropy, MI, label-shuffle test, Stage 4 pipeline and guards; `--stage all` now runs Stage 3 and Stage 4 after the protected Stage 2
  - outputs: `models/clustering/` (PCA, 18 runs, registry), five CSVs in `results/`, `config.json` `determined.clustering`
  - `checks/test_clustering.py` (21 checks); report evidence in `docs/stage4_clustering_notes.md`

## Stage 6 — LLM analysis agent (2026-12-06; completed, reviewed, approved; committed `317edd2` + `856503c`)

**Approval:** the student approved starting Stage 6 and, after reviewing the decision proposals, approved AMB-12, AMB-13 (with `mistake_pairs`), AMB-14, AMB-18 and DEC-13 as recommended, and chose the **Gemini API free tier** for AMB-15 (zero additional cost; the paid Anthropic API recommendation was declined), with the pinned Google Gen AI SDK. Decisions: SPEC DEC-41, DEC-42.

**What was built**
- `tools.py`: the five tools (`get_data_summary`, `predict_enquiry`, `get_metrics`, `get_cluster`, `find_examples`), the available-settings record, provider-independent schemas, the fixed registry, Python validation, structured `ok`/error results, and the data-access layer `AgentDataAccess` (DEC-41(e)).
- `agent.py`: the bounded, provider-independent controller (fresh history per question; 16 / 12 / 2 limits; one request per turn; every call recorded; evidence check), trace storage, and a command line (`python agent.py --question … [--demo name]`).
- `llm_client.py`: `GeminiClient` (google-genai 3.7.0; automatic calling off, mode AUTO, schemas as `parameters_json_schema`, replies resent unchanged, SDK retries off, visible failure kinds) and `ScriptedFakeClient` for tests.
- `prompts/analysis_agent.txt`: the system prompt with all eight p.18 behaviours, plus one request per turn, matrix orientation and undefined values.
- `views/assistant.py` (originally `views/agent.py`; renamed, see "Stage 6 live verification"): screen 5 (question box, Ask, answer, evidence, expandable calls/results and model replies, failure states, trace download); Ask disabled with instructions when no key is configured. `app.py` navigation title updated.
- `.env.example` (variable names only), `requirements.txt` (`google-genai==3.7.0`), `.gitignore` (routine app traces).

**Gemini free tier, as verified on 2026-12-06** (official docs; ai.google.dev now redirects to aistudio.google.com/docs):
- `gemini-3.8-flash`: Stable; free-tier input/output "Free of charge"; the 2026-12-31 date on the pricing page applies only to paid prices. `gemini-3.5-flash-lite`: Stable, free. Models without a free tier include Gemini 4 Carbon / Neon / Argon and Gemini 3.1 Pro Preview.
- Free-tier RPM/RPD for these text models are **not published** in the docs; they are per project on aistudio.google.com/rate-limit and must be read once a valid key exists (before Stage 7's 20 executions).
- Terms (effective 2026-03-23), Unpaid Services: Google uses free-tier prompts and responses to improve products; human reviewers may read them; do not submit sensitive, confidential or personal information. Only Paid Services may be used when offering API clients to users in the EEA, Switzerland or the UK (to be confirmed by the student for their own use).
- The SDK's own source (google-genai 3.7.0) confirmed: `FunctionDeclaration.parameters_json_schema`, `FunctionCallingConfig` modes AUTO/ANY/NONE/VALIDATED, `AutomaticFunctionCallingConfig(disable=True)`, `FunctionCall.id`, `Part.from_function_response(..., id=)`, `usage_metadata` token fields. There is no setting to disable parallel calls, hence DEC-41(d).

**Requirement coverage (implementation and automated checks; live parts pending)**

| IDs | Status | Where |
|---|---|---|
| TOOL-01..08 | Done | `tools.py`; `checks/test_tools.py` (each tool vs independent reference values) |
| TOOL-09 | Done before any live LLM use | 90 tool checks on the saved development data |
| TOOL-10..13 | Done | `TOOL_REGISTRY`, `tool_specs`, `validate_call`, `execute_call` |
| AGT-01..04 | Done | `build_settings_record`, `prompts/analysis_agent.txt`, `build_system_text` |
| AGT-05, AGT-06 | Done | `views/assistant.py`; Python enforces functions, subsets, limits |
| AGT-07..10 | Done (fake LLM and stubbed Gemini SDK) | `agent.run_question`, `llm_client.GeminiClient` |
| AGT-11 | Done | trace record, `save_trace`, `save_demonstration_trace` |
| AGT-12 | Done | limits and counting (DEC-41(c), (d)); mutation check: disabling correction counting fails 4 checks |
| AGT-13, AGT-14 | **Done live** (gemini-3.6-flash): CLI `worked_request_a2c3cd7a5a2d`, app `worked_request_app_bf75fbc98da1`, both validated (22/22) and checked offline in the suite. The screen recording and `agent_tests.json` belong to Stages 7–8 | `test_worked_request_runs_through_the_general_controller`, `test_committed_worked_request_trace_is_supported_by_saved_results` |
| ERR-01..04, ERR-06..09 | Done | error results, refusal before opening, prompt-injection check, failed calls recorded |
| ERR-05 | Done | provider failures (quota, auth, service, timeout, malformed, blocked) stop visibly; statistical screens unaffected |
| ERR-10, SW-12 | Done | `.env` git-ignored; `.env.example` names only; traces refuse key-shaped strings |
| SW-05 | Done | invalid arguments, mismatched IDs, unavailable tool, injected instructions, call limits |
| SW-07 | Partly | the AI-assisted workflow is logged (ai_log #20–#22); further logging in Stages 7–8 |

**Verification (actual)**
- Baseline before any change: 259 passed; `pip check` clean; `verify_freeze` passes; `--stage verify` reproduced the official test evaluation (`test-06de1b2430ad`) and the Stage 3/4 development results; `git diff --check` clean.
- After Stage 6: see "Stage 6 final audit" below.
- Real headless server: `/`, `/overview`, `/compare`, `/groups`, `/agent` → HTTP 200.
- **Live LLM:** one request was made to the Gemini API, unintentionally, while checking the missing-key path from the command line. The shell already exported a `GEMINI_API_KEY` (45 characters, set in `~/.zshrc`; standard Google keys are 39). Google answered `400 API key not valid`. No tokens were used and no answer was produced. This found two defects, fixed and tested: a shell variable silently overrode the project `.env` (now `.env` wins and the key source is shown) and the rejection was classified as a service error (now `auth`). The failed run's trace is in the git-ignored `results/agent_traces/app_traces.jsonl`; it contains no key (checked).
- _(Superseded later on 2026-12-06: the worked request was answered live; see "Stage 6 live verification".)_ At this point no successful live run existed; the worked request had not yet been answered by a live model. Its expected values exist only as reference values from the saved results (selection, Route classifier, n = 230, run `dev-a4ac9cfe8fe4`), which the live answer must be checked against.

**Limitations / open items**
- Free-tier quotas unknown until read from the student's AI Studio project.
- Gemini Flash is a smaller model than the recommended paid option; Stage 7 will measure its reliability honestly.
- With default limits, the 12-request limit always binds before the 16-reply limit (DEC-41(c)); the reply limit is tested with smaller limits.
- `predict_enquiry` loads the MiniLM encoder on first use (as Route does; it contacts the Hugging Face Hub even when cached).

## Stage 5 — Statistical web application (2026-11-26; approved by the student; committed `76723d8`)
**Launch:** `streamlit run app.py` (from the repository root, with the project environment active), then open http://localhost:8501. The first Route request loads the pinned MiniLM encoder (cached by Hugging Face after the first download).

**Architecture (no new dependencies):**
- `app.py`: the application shell. It applies the theme, defines grouped `st.navigation` pages (Operations: Route an enquiry (default, served at `/`), Data overview; Analytics: Compare models, Explore request groups; Assistant: agent placeholder) and the sidebar status panel (frozen-state check, model, T, rule, plus a "Model details" expander). Page deep links: `/overview`, `/compare`, `/groups`, `/agent`. The `?enquiry=` text deep link was removed (DEC-40 f).
- `views/route.py`, `views/overview.py`, `views/groups.py`, `views/compare.py`, `views/agent.py`: one file per screen (`views/agent.py` was renamed `views/assistant.py` in Stage 6; the link stays `/agent`).
- `app_ui.py`: design tokens, CSS, presentation components (page header, KPI tiles, callouts, decision card, ranked list, message cards, tables, downloads, full-text reader) and cached loaders.
- `app_data.py`: pure data layer (no Streamlit). It loads saved artifacts and builds every table. `RouteService` loads the saved MiniLM LR (hash-checked), T and rule and runs inference through `models.temperature_softmax` and `models.apply_review_rule`. `load_dev_subset` refuses `test` before opening a file.
- `app_charts.py`: Plotly figures in one restrained palette. `.streamlit/config.toml` holds the theme; `assets/logo.svg` and `assets/mark.svg` hold an original wordmark.

**Presentation redesign (2026-11-26, same stage, on the student's request; presentation only):**
- **References:**
  - Readable: the Stripe Apps design guidelines (neutral base, brand colour confined to one accent, header-then-content layout) and IBM Carbon data-visualisation guidance (highest-contrast data at top left, consistent series colours, alert-colour semantics, no gradients on data).
  - Not readable by the fetch tool, so no lessons are attributed to them: Revolut (HTTP 403), Wise, Visa and American Express (empty shells or redirects). Mastercard, Chase and Capital One were not studied.
  - No logos or proprietary assets were used.
- **Design system:**
  - Colour: warm off-white canvas (#F6F5F1), white surfaces, hairline borders (#E2E0D8), ink text (#1B2533), navy primary (#12294A) and one brass accent (#A8782F). The sidebar is dark navy (#0E1A2B) with a brass active marker.
  - Semantic colours: success, warning, danger and info, each with a text colour and a tint. Status is always written as text as well.
  - Type, space and icons: system font stack, 24 px page titles, 11 px uppercase eyebrows, tabular numbers, 6 px radius, Material icons in navigation and buttons, no emojis, no gradients.
  - Streamlit chrome: header and decoration hidden; `toolbarMode = "minimal"`, so the Deploy menu is not shown.
- **Per screen:**
  - Route: prominent input with an explicit Route button and example buttons that only fill the box. A decision card states "Automatic route" or "Needs human review" and shows the category name, its ID, confidence as a percentage, the runner-up and a threshold meter. The top three are a readable ranked list (fixes the earlier clipping). There is a percentage probability chart with the threshold marked; IDs and full precision stay in the expandable table and the CSV.
  - Data overview: KPI row, category mix, length histogram, readable message table with a full-text reader. Duplicates and exclusions sit in an expander.
  - Groups: the "Explore groups" and "Group quality · statistics" tabs are separate. KPIs, a sizes chart with the selected group highlighted, a composition bar and representative-message cards. The full-scale and zoomed shuffled-MI charts are both kept.
  - Compare: headline table of all four models on the selected subset (best value bold, selected row marked); restyled confusion matrix (diagonal navy, errors brass, zeros as dots); selection curves by C; reliability, coverage–error and bootstrap charts. Every statistic and download from the first version is kept.
  - Agent: a consistent placeholder with no functionality.
- **Tables:** readable names and values come first, with technical IDs in the last columns. Short tables are sized to their rows. CSV downloads keep all columns.
- **Not changed:** data, splits, models, coefficients, T, threshold, clustering, predictions, metrics, bootstrap and `config.json`. Nothing is retrained or recomputed.

**Requirement coverage:**

| Requirement | Where | Status |
|---|---|---|
| GEN-05/06/07, MOD-08, CQ-09, SW-13 | `app.py` loads saved artifacts only (cached); nothing is trained, refitted, recalibrated or re-evaluated | Met (walkthrough test: no fit / stage / temperature call; all hashes unchanged) |
| SCR-1, DATA-02, DATA-19, DATA-20, AMB-06, AMB-07 | Data overview: subset (fit / selection / calibration / all development) and category selectors; counts table and chart; character and word summaries; character histogram; source messages with `source_id`; duplicate/exclusion expander; CSV downloads | Met; official test is not offered or opened |
| SCR-2, MOD-09, MOD-10, MOD-11, RULE-07, RULE-08, RULE-09, CAL-04, GEN-03, GEN-04, SW-04 | Route an enquiry: saved MiniLM LR C = 10 + saved T + saved rule (read from `models/route_classifier.json` / config); suggested category, confidence, status (text + icon), top three, all 12 probabilities (chart + table), model ID, T, rule; CSV export with the text; empty input message; review-every-enquiry supported | Met |
| SCR-3, CLU-08, CLU-09, CLU-10, CLU-11, CQ-07, CQ-08 | Explore request groups: method / k / group selectors on saved seed-0 runs (default K-means k = 12); group list and sizes; counts; saved representatives with text and IDs; empty / small groups; Group quality table (six rows); 100-value shuffled histogram with observed MI; explanations; downloads | Met |
| SCR-4, MOD-03, MOD-04, EVAL-05, EVAL-06, EVAL-08 | Compare models A: four models × four subsets; n, accuracy, macro-F1, log-loss; 12-row table; 12 × 12 confusion (rows recorded, columns predicted, readable names); ≤ 10 mistakes with text; downloads | Met |
| MOD-05 | B: six selection rows, retained C and Route marked, saved method / C / T / rule; statement that test was not used | Met |
| MOD-06, CAL-05, REL-04, REL-05, REV-02..06, RULE-10 | C: always the chosen classifier; original vs adjusted reliability curves with the equality line; 10 bins each (undefined kept); both log-losses; T; five thresholds for the subset; coverage–error plot with the saved threshold marked; calibration evidence table; saved-rule outcome for the subset and the official test; review-every-enquiry text; test outcomes labelled diagnostic | Met |
| MOD-07, BOOT-05 | D: fixed saved official-test bootstrap (IDs, C, n, both losses, Δ, interval, 1,000, seed 42, sign convention, direction, zero marked, download); independent of the selectors | Met |
| SW-06 | Displayed tables are the exact DataFrames exported; checked with export round-trips and AppTest | Met |
| SCR-5 | Placeholder "Ask the analysis agent — coming soon" with no agent code; DEC-39 stated | **Not met by design** (Stage 6) |

**Verification (what was actually done):**
1. **Student review and manual testing:** Manual checks actually performed (as reported by the student): before the redesign, the student tested the Route screen by hand, and automatic routing and human review both worked. The student then inspected the redesigned website themselves before approving; the details of that inspection were not reported, so no further manual results are recorded. Outcome: the student approved the redesigned UI and the Stage 5 implementation (2026-11-26: "The student approves the redesigned UI and Stage 5 implementation.").
2. **Automated interaction tests (Streamlit AppTest):** every page renders with no exception (navigation via `switch_page`). The main interactions are exercised. Displayed tables equal the data-layer tables that the downloads export. The Route decision card is checked for both outcomes. AppTest does not run JavaScript or draw charts.
3. **Real headless server:** `/_stcore/health` → `ok`; `/`, `/overview`, `/compare`, `/groups` and `/agent` → HTTP 200. A fresh server log shows no error.
4. **Browser looks during the redesign:** a few headless-Chrome captures were inspected while building. They caught an invisible primary-button label and the fact that the default page is served only at `/`; both were fixed. At the student's request, automated screenshot work stopped. The pre-redesign screenshots were deleted on the student's instruction, and no new screenshots were captured.

**Checks:** `checks/test_app.py` has 57 checks, adapted to the redesign:
- page navigation by file
- decision-card assertions
- tables located by their columns, not their position
- an explicit-Route test covering URL text, typing, the example button and both outcomes
- page-path declarations
- the module scan for training or writing calls, extended to `app_ui.py` and `views/*.py`

Earlier mutation checks (Route ignoring T; a hidden refit in a loader; typing that auto-routes) each made tests fail. The guarantees they protect are unchanged.
- Full suite **259 passed**; `pip check` clean; `git diff --check` clean; `verify_freeze` passes; **all 60 preflight artifacts byte-identical** (data, raw files, models, results, config).

**Known limitations:**
- Charts and visual layout are not verified by automated tests; they were accepted through the student's own inspection.
- Responsive layout was not systematically tested across viewport sizes. Very narrow windows stack the columns (Streamlit default).
- The styling relies on Streamlit's internal `data-testid` CSS hooks, which may change with a future Streamlit version (pinned 1.67.0).
- Wide tables truncate long text in-cell (full text in the reader and the CSV).
- The first Route request needs the encoder download / Hugging Face Hub check (Stage 2 limitation).
- Linux and Windows are untested.

## G-FREEZE results (actual; official test, n = 480; approved)
**Freeze (verified before any test content was opened):**
- `config.json` `determined.freeze`: payload SHA-256 `923dd1c13b9e46eae7d8e070b215f852992a2bf51ed86c22ea2fca9771fcdc92` (definition: `inputs` + `determined` without `freeze`, sorted-key compact JSON, UTF-8); manifest `models/freeze_manifest.json`, SHA-256 `adeb48840fd277c1082df3f17bc020fba0abf73f0335a466cf2df6c6314957d1`; inputs SHA-256 `b9856a9a…54a3` (unchanged).
- The manifest holds 45 frozen file hashes and the development byte prefixes of the three result files (1,884 / 6,120 / 78 rows).
- The approved wording update was applied once, before hashing: `determined.clustering.status` and `default.justification`, plus the registry `default.justification`. No decision field changed.

**Official test subset:**
- 3,080 raw rows → 480 messages after the 12-category filter (40 per category); nothing removed or changed.
- Duplicate audit: 0 within-test duplicates. 3 test messages duplicate development messages (same label): `test-00554`/`train-01722` (selection), `test-01432`/`train-04476` (fit), `test-02149`/`train-06984` (selection). Reported only.

**Four models (official test):**

| Model | Accuracy | Macro-F1 | Mean log-loss |
|---|---|---|---|
| Baseline `baseline_freq` | 0.0833 | 0.0128 | 2.5082 |
| TF-IDF `tfidf_lr_C10` | 0.9375 | 0.9373 | 0.3879 |
| Encoder `minilm_lr_C10` | 0.9437 | 0.9437 | 0.2290 |
| Route `route_minilm_lr_C10_T0.7652` | 0.9437 | 0.9437 | **0.1878** |

Temperature scaling kept every prediction and lowered test log-loss (0.2290 → 0.1878). Hardest categories (Route F1): card_arrival 0.872, card_delivery_estimate 0.889, compromised_card 0.902. Largest confusions: arrival → delivery estimate 5, delivery estimate → arrival 4, unrecognised payment → compromised 4.

**Frozen review rule t = 0.7 — calibration vs test:**

| | Calibration (in-sample) | Official test |
|---|---|---|
| n / auto-routed / review | 229 / 211 / 18 | 480 / 439 / 41 |
| correct / wrong automatic | 203 / 8 | 427 / 12 |
| coverage | 0.9214 | 0.9146 |
| error among automatic routes | 0.0379 | **0.0273** (≤ 5 %: yes) |
| accuracy among automatic routes | 0.9621 | 0.9727 |
| mistakes caught by review / correct sent to review | 9 / 9 | 15 / 26 |

The test threshold table (0.5–0.9) is for reporting only: 469/20, 454/15, **439/12**, 417/7, 382/3 accepted/wrong. All ten most confident test mistakes were routed automatically.

**Paired bootstrap (original probabilities):** TF-IDF 0.3879 vs encoder 0.2290; Δ = 0.1589; 1,000 paired resamples, seed 42; 2.5–97.5 % interval [0.1222, 0.1992], wholly above zero, which supports lower encoder loss. The fitted models are fixed, so retraining variation is not measured.

**Saved artifacts:**

| File | Rows | Content |
|---|---|---|
| `data/processed/test.csv` | 480 | source_id, source_file, source_row, category, text, subset |
| `data/processed/test_manifest.json` | — | raw checksum, filter, counts, duplicate summary, run ID, freeze-manifest hash |
| `results/metrics.csv` | +628 (2,512 total) | test rows, same schema; `independent_held_out = True`, `subset_role = official_test_held_out` |
| `results/predictions.csv` | +1,920 (8,040) | 4 entries × 480 |
| `results/calibration.csv` | +26 (104) | 20 bins, 5 threshold rows (`qualifies` empty), 1 saved_rule |
| `results/review_outcomes.csv` | 4 | frozen rule on fit / selection / calibration / test |
| `results/bootstrap.csv`, `results/bootstrap_resamples.csv` | 1, 1,000 | bootstrap summary and resampled means |
| `results/test_mistakes.csv` | 10 | Route mistakes by descending confidence, with text |
| `results/test_duplicate_audit.csv` | 3 | test messages with duplicates |
| `models/freeze_manifest.json` | — | freeze manifest |

Test run ID `test-06de1b2430ad`. Report evidence and three discussed mistakes: `docs/gfreeze_test_notes.md`.

## Stage 4 results (actual; fit subset only; approved)
Only `fit.csv` (1,071 messages) was opened; no selection, calibration or test data. Recorded categories were never passed to PCA or clustering; they were used only afterwards to describe and assess groups.

- **Embeddings:** 1,071 × 384, unit length, byte-identical to the Stage 2 fit embeddings (SHA-256 equals `model_registry.json`); encoder weights hash unchanged.
- **PCA:** 1,071 × 384 → 1,071 × 20 (`svd_solver="full"`, one shared fit). Explained variance: PC1 0.1185; cumulative 0.3875 (5), 0.5398 (10), 0.6299 (15), **0.6898 (20)**.
- **Runs:** all 18 converged, with no warnings. K-means used 8–15 iterations (inertia 252.5–254.5 at k=6, 174.5–175.9 at k=12, 142.7–143.2 at k=18). The mixtures used 5–29 iterations. **No empty groups in any run.** Group sizes, seed 0:

| Run (seed 0) | Group sizes |
|---|---|
| K-means k=6 | 162, 122, 220, 138, 191, 238 |
| K-means k=12 | 33, 110, 100, 115, 86, 107, 105, 78, 73, 71, 116, 77 |
| K-means k=18 | 53, 78, 55, 110, 51, 68, 61, 44, 50, 71, 89, 83, 35, 33, 62, 34, 60, 34 |
| Mixture k=6 | 32, 341, 161, 70, 296, 171 |
| Mixture k=12 | 70, 79, 76, 32, 95, 72, 84, 215, 68, 108, 101, 71 |
| Mixture k=18 | 118, 48, 90, 85, 101, 43, 74, 71, 32, 30, 78, 70, 35, 17, 31, 30, 80, 38 |

Seeds 1–2: `results/clustering_runs.csv`.

**Group quality** (H(Y) = 2.4626 nats for every row):

| Method | k | ARI 0–1 | ARI 0–2 | ARI 1–2 | Mean ARI | Observed MI | Shuffled mean | Shuffled 2.5–97.5 % |
|---|---|---|---|---|---|---|---|---|
| K-means | 6 | 0.6840 | 0.9562 | 0.6651 | 0.7684 | 1.3170 | 0.0261 | 0.0192–0.0340 |
| **K-means** | **12** | 0.8960 | 0.8763 | 0.9614 | **0.9112** | 1.8586 | 0.0589 | 0.0457–0.0727 |
| K-means | 18 | 0.7497 | 0.8003 | 0.7623 | 0.7708 | 1.9186 | 0.0932 | 0.0776–0.1101 |
| Mixture | 6 | 0.5363 | 0.5445 | 0.8932 | 0.6580 | 1.2515 | 0.0260 | 0.0174–0.0352 |
| Mixture | 12 | 1.0000 | 0.7591 | 0.7591 | 0.8394 | 1.7059 | 0.0589 | 0.0465–0.0724 |
| Mixture | 18 | 0.6757 | 0.6139 | 0.7273 | 0.6723 | 1.9434 | 0.0951 | 0.0831–0.1147 |

- Observed MI exceeds all 100 shuffled values in every setting. The 2.5–97.5 % shuffle values form a reference range of MI under random relabelling with the groups held fixed (a permutation null distribution for this fit sample). They are not a confidence interval for a population MI. MI and its shuffled reference both grow with k, so a higher MI does not make a setting better.
- **Default (approved by the student): K-means, k = 12, seed-0 run `kmeans_k12_s0`** (DEC-37). Reasons:
  - most stable (every ARI ≥ 0.876)
  - no empty groups (sizes 33–116)
  - 8 of 12 groups have ≥ 85 % one category _(corrected 2026-12-28; this line said "9 of 12")_; the mixed groups are interpretable (card security; "where is my card")
  - k = 18 splits themes and is less stable; k = 6 merges themes and is less stable; the mixtures have a large catch-all group

  Evidence, three groups per setting and the unstable splits: `docs/stage4_clustering_notes.md`.

**Saved artifacts:**

| File | Rows / size | Content |
|---|---|---|
| `results/clusters.csv` | 19,278 rows (1,071 × 18) | run_id, method, k, seed, source_id, cluster_id, distance_to_centre (K-means) / membership_probability (mixture) |
| `results/clustering_results.csv` | 6 rows | three ARIs + mean, n, H(Y), observed MI, shuffled mean / 2.5 % / 97.5 %, count of shuffles ≥ observed, MI/H, seed-0 size summary, default flag |
| `results/clustering_runs.csv` | 18 rows | settings, convergence, iterations, objective, group sizes, empty groups, artifact + SHA-256 |
| `results/shuffled_mi.csv` | 600 rows (6 × 100) | run_id, method, k, seed, shuffle_index, shuffle_seed, mi_shuffled, mi_observed (for the Stage 5 histograms) |
| `results/cluster_groups.csv` | 1,296 rows (216 group + 1,080 representative) | per group: size, empty flag, p(g), top category and share, 12 category counts (the contingency table); per representative: rank, source_id, recorded category, distance or membership probability |
| `models/clustering/` | 20 files, 230,051 bytes | `pca.joblib`, 18 `<method>_k<k>_s<seed>.joblib`, `clustering_registry.json` |

A Stage 4 run takes about 5 s, mostly loading the encoder.

## Stage 3 results (actual; development subsets only)
Nothing was retrained. Inputs: the saved Stage 2 models (hash-checked) and `fit` / `selection` / `calibration`. **No official test file was opened.** T was fitted, and the threshold chosen, on **calibration only**.

**Temperature (Route classifier `minilm_lr_C10`; DEC-10):**

| Item | Value |
|---|---|
| T | **0.7651891597215025** (u = log T = −0.267632208111391) |
| Optimiser | `minimize_scalar(method="bounded")` over u ∈ [log 0.05, log 20], xatol 1e-10; success, "Solution found.", 14 evaluations |
| Boundary check | distance 2.728 (lower) and 3.263 (upper) in log T; tolerance 1e-4 → interior |
| Grid check | best of 2,001 grid points T = 0.76596, loss 0.2668193478 ≥ optimiser loss 0.2668190539 |
| Calibration log-loss | 0.2901291128669203 (T = 1) → **0.26681905388714716** (T̂) |
| Route model ID | `route_minilm_lr_C10_T0.7652` |

T < 1 means the encoder classifier's original probabilities were slightly **underconfident** on calibration, so scaling sharpens them. On calibration, the original confidence bins [0.7,0.8), [0.8,0.9) and [0.9,1.0] were 94.7 %, 94.7 % and 99.3 % correct, at mean confidence 0.759, 0.868 and 0.962.

**Scores (n; accuracy; macro-F1; mean log-loss).** Calibration is in-sample for T and t; fit is in-sample for every fitted model; selection chose C and the Route method. None is an independent held-out result (AMB-19 → DEC-35).

| Entry (model ID) | fit (1,071) | selection (230) | calibration (229) |
|---|---|---|---|
| Baseline (`baseline_freq`) | 0.1102 · 0.0165 · 2.4626 | 0.1087 · 0.0163 · 2.4621 | 0.1092 · 0.0164 · 2.4620 |
| TF-IDF (`tfidf_lr_C10`) | 1.0000 · 1.0000 · 0.1355 | 0.9174 · 0.9109 · 0.4117 | 0.8952 · 0.8814 · 0.4948 |
| Encoder (`minilm_lr_C10`), original | 0.9869 · 0.9862 · 0.1165 | 0.9304 · 0.9261 · 0.2308 | 0.9258 · 0.9147 · 0.2901 |
| Route (`route_minilm_lr_C10_T0.7652`), adjusted | 0.9869 · 0.9862 · **0.0662** | 0.9304 · 0.9261 · **0.1986** | 0.9258 · 0.9147 · **0.2668** |

- Accuracy, macro-F1 and confusion counts are identical for Encoder and Route on every subset, as CAL-07 requires (checked in the run and by tests). Only log-loss changes.
- The Stage 2 selection losses are reproduced exactly by the loaded models (TF-IDF 0.41172730639056104, MiniLM 0.23076758923601823, baseline 2.4621094909327628).
- Route also has lower log-loss than the Encoder on selection (0.2308 → 0.1986). That subset was not used to fit T, but it was used to choose the Route classifier, so it is not an independent test.
- DEC-09 in practice: the baseline predicts only `card_payment_not_recognised`, so 11 precision values per subset are 0 by convention (flagged). The text models had no zero denominators.

**Review rule (calibration, adjusted probabilities, n = 229; DEC-11):**

| t | Accepted N_t | Wrong W_t | Review | Coverage | Error | Qualifies |
|---|---|---|---|---|---|---|
| 0.5 | 224 | 13 | 5 | 0.9782 | 0.0580 | No (error > 5 %) |
| 0.6 | 222 | 13 | 7 | 0.9694 | 0.0586 | No (error > 5 %) |
| **0.7** | **211** | **8** | **18** | **0.9214** | **0.0379** | **Yes: smallest → saved rule** |
| 0.8 | 196 | 5 | 33 | 0.8559 | 0.0255 | Yes |
| 0.9 | 174 | 3 | 55 | 0.7598 | 0.0172 | Yes |

Saved rule: `{"type": "threshold", "threshold": 0.7}`. The same rule on the other development subsets (reported only; nothing was chosen from them): fit 1,028/1,071 accepted, 2 wrong (coverage 0.960, error 0.0019); selection 211/230 accepted, 7 wrong (coverage 0.917, error 0.0332). On selection, t = 0.5 and 0.6 also exceed 5 % error (6.17 %, 5.38 %). The ≤ 5 % criterion is an observed in-sample calibration result on 229 messages (8 errors); it does not guarantee a population or future/test error below 5 % (p.9).

**Saved artifacts:**

| File | Bytes | Rows | Content |
|---|---|---|---|
| `results/metrics.csv` | 328,569 | 1,884 | 4 entries × 3 subsets × (1 summary + 12 category + 144 confusion) |
| `results/predictions.csv` | 2,420,947 | 6,120 | 4 entries × 1,530 messages; 12 probabilities, confidence, Route status |
| `results/calibration.csv` | 14,710 | 78 | 60 `bin` (3 subsets × original/adjusted × 10), 15 `threshold`, 3 `saved_rule` |
| `models/route_classifier.json` | 4,431 | — | T, optimiser record, review rule + calibration table, base model ID/hash |

Run reference `run_id = dev-a4ac9cfe8fe4` on every row. A Stage 3 run takes about 4–6 s on the reference machine, mostly loading the encoder and encoding 1,530 messages. Timings are informational and not saved.

## Stage 2 results (actual; selection subset, n = 230)
Training data: fit subset only (n = 1,071). Scored on the selection subset only. Calibration and test data were not opened.

**Baseline (reported separately; not a selection candidate):** `baseline_freq` predicts `card_payment_not_recognised` (118/1,071 = 11.02% of fit) for every message. Selection mean log-loss **2.4621094909327628**; accuracy 0.1087 (25/230); 0 probabilities clipped.

**Six candidates** (`results/selection_scores.csv`; natural-log mean log-loss from log-softmax):

| Method | C | Model ID | Selection mean log-loss | lbfgs iterations | |
|---|---|---|---|---|---|
| TF-IDF | 0.1 | `tfidf_lr_C0.1` | 1.997193233705953 | 11 | |
| TF-IDF | 1 | `tfidf_lr_C1` | 0.8943229709337526 | 27 | |
| TF-IDF | 10 | `tfidf_lr_C10` | **0.41172730639056104** | 39 | best TF-IDF |
| MiniLM | 0.1 | `minilm_lr_C0.1` | 1.338399834168876 | 14 | |
| MiniLM | 1 | `minilm_lr_C1` | 0.4733562077638687 | 29 | |
| MiniLM | 10 | `minilm_lr_C10` | **0.23076758923601823** | 50 | best MiniLM; **Route classifier** |

- **Selected C:** TF-IDF C = 10; MiniLM C = 10. No ties occurred: the losses differ by far more than float precision.
- **Route classifier:** MiniLM + LR, C = 10 (`minilm_lr_C10`), 0.2308 vs 0.4117 for TF-IDF. Temperature T is fitted in Stage 3.
- Feature dimensions: TF-IDF vocabulary 4,270 unigrams + bigrams (fit only); MiniLM 384.
- For information only (not used for any decision): selection accuracy 0.9174 for TF-IDF C=10 and 0.9304 for MiniLM C=10.
- **Both selected C values are at the upper end of the prescribed grid {0.1, 1, 10}.** Loss falls steadily as C increases, so a larger C might score lower. The PDF fixes the grid and DEC-22 forbids extra tuning, so the grid was not extended. This should be stated in the report.

**Saved artifacts:**

| File | Bytes | Content |
|---|---|---|
| `models/baseline_freq.joblib` | 835 | fit category counts / proportions |
| `models/tfidf_lr.joblib` | 510,738 | fitted TfidfVectorizer + LR (C=10) |
| `models/minilm_lr.joblib` | 38,437 | LR (C=10) + encoder name/revision/settings (no encoder weights) |
| `models/model_registry.json` | 8,426 | IDs, descriptions, settings, SHA-256, library versions |
| `results/selection_scores.csv` | 572 | six candidates |
| `results/baseline_selection_score.csv` | 182 | baseline selection score |

All model files together are about 556 KB, well under GitHub limits (DEC-20). The encoder weights (about 90 MB) are not saved: they are downloaded at the pinned revision.

**Timings** (one run, macOS M2, CPU; informational, not saved): encoder load 2.6 s; encoding fit 0.92 s and selection 0.25 s; TF-IDF fit+transform 0.02 s; LR fits 0.01–0.12 s each; whole Stage 2 run ≈ 4.3 s. One-enquiry prediction: TF-IDF 0.29 ms, MiniLM 6.8 ms (encoder already loaded).

**Effective settings** (also in `config.json` `determined.classification` and `models/model_registry.json`):
- TF-IDF: `ngram_range=(1,2)`, otherwise scikit-learn 1.9.1 defaults (lowercase, `token_pattern=(?u)\b\w\w+\b`, `min_df=1`, `norm=l2`, `smooth_idf`, no sublinear tf, no stop words).
- LR: `l1_ratio=0.0` (L2; the `penalty` argument is deprecated in 1.9), `solver=lbfgs` (multinomial), `max_iter=5000`, `tol=1e-4`, intercept, no class weights.
- Encoder: `sentence-transformers/all-MiniLM-L6-v2` @ `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, CPU, batch size 32, `normalize_embeddings=True`, eval mode, `requires_grad=False`; weights SHA-256 `2c705a5e…5799508` re-checked after encoding.
- Randomness: Stage 2 has no stochastic step (deterministic TF-IDF and lbfgs; no dropout at inference). The project seeds are unused here.

## Frozen categories (order = probability index)
0 `card_arrival` (Card delivery) · 1 `card_delivery_estimate` · 2 `activate_my_card` · 3 `card_linking` · 4 `card_not_working` · 5 `declined_card_payment` · 6 `card_payment_not_recognised` · 7 `compromised_card` · 8 `lost_or_stolen_card` · 9 `pin_blocked` · 10 `change_pin` · 11 `card_about_to_expire`

Student's rationale: a coherent banking support domain with enough training examples and meaningful classification, calibration, clustering and error-analysis opportunities. Expected confusions between categories are **hypotheses only**.

## Actual dataset statistics
**Raw BANKING77 (training file unless stated):**
- train.csv: 10,003 rows, 77 labels (= `categories.json`).
- test.csv: 3,080 rows, columns `text, category`, labels ⊆ the 77. **Structure and total count only were checked.**
- Per-category training count: min 35, median 127, max 187.
- Text length: median 47 characters / 10 words; p5–p95 26–152 characters; max 433 characters / 79 words.
- Normalised duplicates over all 77 categories: 4 groups / 8 rows, all same-label and differing only in whitespace. **Conflicting-label groups: 0.**

**Development split** (seed 42; `data/processed/split_counts.csv`):

| Category | Fit | Selection | Calibration | Total |
|---|---|---|---|---|
| card_arrival | 107 | 23 | 23 | 153 |
| card_delivery_estimate | 78 | 17 | 17 | 112 |
| activate_my_card | 111 | 24 | 24 | 159 |
| card_linking | 97 | 21 | 21 | 139 |
| card_not_working | 78 | 17 | 17 | 112 |
| declined_card_payment | 107 | 23 | 23 | 153 |
| card_payment_not_recognised | 118 | 25 | 25 | 168 |
| compromised_card | 60 | 13 | 13 | 86 |
| lost_or_stolen_card | 58 | 12 | 12 | 82 |
| pin_blocked | 81 | 17 | 17 | 115 |
| change_pin | 86 | 18 | 18 | 122 |
| card_about_to_expire | 90 | 20 | 19 | 129 |
| **Total** | **1,071** | **230** | **229** | **1,530** |
| **Share** | 70.00% | 15.03% | 14.97% | |

- **Per-category shares:** fit 69.64–70.73%, selection 14.63–15.50%, calibration 14.63–15.18%. Every count equals its largest-remainder target; the largest gap from exact 70/15/15 is 0.73 percentage points (rounding).
- **Duplicates in the selection:** 3 same-label pairs, each in one subset:
  - `g-train-01246` (card_not_working) → fit
  - `g-train-01710` (pin_blocked) → calibration
  - `g-train-06910` (change_pin) → calibration
- **Conflict exclusions:** 0, so usable = 1,530.
- **Assignment hash:** `assignment_sha256 = d8372da22aa22a7fa54645701eef7049b63f4575106dc2f2511be8007cb568a4`.

## Technical decisions (details in SPEC.md §23; status summary in SPEC.md §24a)
| ID | Decision | Status |
|---|---|---|
| DEC-01, 05, 06 | Streamlit; Plotly/joblib/CSV/JSON; seeds in `config.json` | Fixed |
| DEC-02 / 17 | Python 3.11.5, exact pins kept while checks pass | Approved |
| DEC-03 | Duplicate key: lower-case + trim + collapse whitespace; punctuation kept | Approved, implemented |
| DEC-04 / 23 | LLM provider and agent decisions deferred to Stage 6 | Approved |
| DEC-07 | Ties → smaller C; between methods → TF-IDF | Approved; implemented in Stage 2 (no tie occurred) |
| DEC-08 | Log-softmax log-loss; `[1e-15, 1]` clipping for probability-only inputs | **Approved at the start of Stage 2**; implemented |
| DEC-09, 11, 12 | P/R/F1 zero-division = 0; inclusive thresholds; `row_type` (+ `saved_rule` rows) | **Approved 2026-11-26** (Stage 3 instruction); implemented |
| DEC-10 | T optimiser on log T, bounds T ∈ [0.05, 20]; convergence, boundary, loss and grid checks; failures stop | **Approved 2026-11-26**; implemented |
| DEC-13 | Data paths confirmed; `models/`, `results/` in use since Stage 2; `prompts/` proposed | Partly confirmed |
| DEC-14 | Conflicts detected over all 77 categories | Implemented (0 conflicts) |
| DEC-15 | Course PDF never committed | Approved |
| DEC-16 / 24 | G-FREEZE; reruns only to verify reproducibility | Approved |
| DEC-18 | Grouped + stratified split by message count, seed 42 (permute-and-cut) | Implemented |
| DEC-19 / 30 | Test unchanged except filter; test prep, test counts and duplicate audits at G-FREEZE | Approved |
| DEC-20 | Commit processed data/small models/results after licence/size checks | Approved |
| DEC-21 | `config.json` `inputs` / `determined` | Implemented |
| DEC-22 | TF-IDF (1,2) + multinomial L2 LR; C grid only | Approved; implemented and verified against scikit-learn 1.9.1 |
| DEC-32 | Stage 2 artifacts, model IDs, category alignment, encoder handling, data-access guard, deterministic pickling | Implemented (Stage 2) |
| DEC-33 | Stage 2 reproducibility tolerances; MiniLM batch-composition effect | Implemented (Stage 2) |
| DEC-34 | Overwrite protection for canonical Stage 2 artifacts/config after downstream decisions or G-FREEZE | Implemented (pre-Stage-3 cleanup); **now active** (Stage 3 decisions exist) |
| DEC-35 | Stage 3 implementation: data access, Route ID, output schemas, run ID, config keys, overwrite/rerun rules, bootstrap/mistake helpers, pickle determinism | Approved and committed (`493c912`) |
| DEC-36 | Stage 4 settings (AMB-10) and implementation: fit-only data, one shared PCA (`full` SVD), K-means/mixture settings, single-threaded fitting, outputs, guards | Implemented; **approved by the student 2026-11-26**; rerun guard moved before all writes in the final audit |
| DEC-37 | Default clustering setting (AMB-11): K-means, k = 12, seed 0 | Chosen 2026-11-26 from the actual results; **approved by the student 2026-11-26** |
| DEC-25, 26, 27 | Undefined ≠ 0; data-layer test rejection; portability | Approved |
| DEC-28, 29, 31 | Pinned source + checksums; source IDs; Stage 1B output formats | Implemented |

## Known issues / limitations
- System `python3` on the original machine is 3.14.3; use a Python 3.11 interpreter for the venv.
- The python.org macOS Python lacks system CA certificates; `data.py` uses certifi (pinned).
- Small classes: lost_or_stolen_card has 12 messages in each of selection and calibration, compromised_card 13, so per-category scores on those subsets will be noisy.
- Bit-identical split reproduction depends on the pinned numpy/pandas versions (recorded in `split_manifest.json`).
- The environment check requires a virtual environment (`sys.prefix != sys.base_prefix`); a non-venv conda environment or a system interpreter fails it.
- The recorded labels contain some ambiguity (e.g. "Has there been any activity on my card today?" is labelled `lost_or_stolen_card`).
- Processed data and `results/stage1a/` contain BANKING77 text (CC-BY-4.0, attribution in README); ≈ 230 KB on disk.
- **Stage 2:** both selected C values are at the top of the fixed grid (see Stage 2 results). Not extended, by design.
- **Stage 2:** loading the encoder contacts the Hugging Face Hub even when the pinned revision is cached; it prints "unauthenticated requests" and needs network access. Offline use with a populated cache should work with `HF_HUB_OFFLINE=1`, but this has not been tested. Relevant to Route in Stage 5 (DEC-20: encoder weights are not committed).
- **Stage 2:** MiniLM embeddings vary at the ~1e-7 level with batch composition (DEC-33). Exact bytes depend on platform and BLAS; checks use the documented tolerances.
- **Stage 3:** T and the threshold are each estimated from only 229 calibration messages (8 wrong at t = 0.7). The error at t = 0.7 depends on few mistakes, so the rule is uncertain. Small classes (12–13 messages) make per-category calibration results noisy.
- **Stage 3:** calibration scores are in-sample for T and the threshold, and fit scores are in-sample for all models (TF-IDF reaches 100 % fit accuracy). Every `metrics.csv` row is flagged `independent_held_out = False`. The only independent evaluation will be the official test set at G-FREEZE (CAL-06: improvement there is not guaranteed).
- **Stage 3:** after scaling, the [0.9, 1.0] calibration bin holds 174 of 229 messages, at mean confidence 0.980 with 98.3 % correct (close to the equality line). The other bins are small (0–22 messages) and noisy; e.g. [0.6, 0.7) has 11 messages at mean confidence 0.658 with 54.5 % correct (overconfident).
- **Stage 3 (design choices, approved by the student 2026-11-26; rationale in DEC-35(k)):** `calibration.csv` has a third `row_type`, `saved_rule`, besides `bin`/`threshold`. The Route model ID embeds T at 4 significant digits (`route_minilm_lr_C10_T0.7652`). Long-format `metrics.csv`; no message text in `predictions.csv` (join on `source_id`); test mistakes ordered by descending confidence with `source_id` as tie-breaker.
- **Stage 3:** `--stage all` skips Stage 2 because DEC-34 now protects it. A fresh clone still reproduces Stage 2 through isolated runs (separate folders, `update_config=False`).
- **Stage 3 finding (fixed):** before DEC-35(i), a Stage 2 rerun in a process that had already unpickled a model wrote `tfidf_lr.joblib`/`minilm_lr.joblib` with different bytes but identical content. Cause: CPython string identity / shared key tables. The fix changed Stage 2 code (`__getstate__`), not the canonical Stage 2 files; both clean-process and polluted-process reruns are byte-identical to them.
- **Deferred review finding (G-FREEZE):** the independent ChatGPT review noted that three test helpers copy the canonical `config.json` and then call `write_determined` on the copy: `test_write_determined_preserves_inputs_bytes`, the `fresh_run` fixture and `_protected_root` (all in `checks/test_models.py`). Once G-FREEZE writes `determined.freeze` into the canonical config, `write_determined` will reject those copies with `OverwriteError`, and the tests will fail. This is deliberately **deferred to the G-FREEZE implementation**. The fix belongs there: for example, build the temporary config from `inputs` plus a non-frozen `determined`, or strip `freeze` from the copy before rewriting it.
- **DEC-34 limits:** the protection is enforced inside `train_evaluate.py`. It does not stop manual edits, `joblib.dump` calls from other code, or git operations, and the files are not made read-only. It detects downstream state from `config.json` `determined`, so Stage 3/4/G-FREEZE must record their decisions there (any non-Stage-2 key counts) for the protection to apply. The `freeze` key name is fixed now; G-FREEZE must use it.
- **Stage 4:** the groups describe a 20-component PCA that keeps 69 % of the embedding variance. Instability exists outside the default: mixture k=6 has ARI 0.536/0.545, and the K-means k=6 delivery/expiry group splits between seeds. The mixture k=12 seeds 0/1 are identical, but seed 2 splits its 215-message catch-all group.
- **Stage 4:** mixture membership probabilities are exactly 1.0 for 181 of 9,639 assignments and for 35 of 180 seed-0 representatives. Among those ties, the source-ID tie-breaker decides the ranking.
- **Stage 4:** K-means and the mixtures run single-threaded (`threadpoolctl`; pinned 3.8.0, already installed with scikit-learn). With 8 OpenMP threads, K-means distances/inertia differed by ≤ 1.1e-16 / 2.8e-14 between runs; assignments were unchanged.
- **Stage 4:** the default was chosen from the actual results and approved by the student. It must never be changed because of official test results. `config.json` (`determined.clustering.status`, `default.justification`) still says "pending independent review", the wording at the time of the choice. The rerun guard compares the full recorded default, so that text is left unchanged rather than rewriting a recorded decision; the approval is recorded here, in SPEC DEC-37 and in ai_log.
- **Stage 4 limitations of the default:** k = 12 does not match the 12 categories one-to-one. Three groups are mixed (security, delivery, "where is my card"). The security group partly splits between seeds (73 / 32). The groups describe a 69 %-variance PCA representation.
- **G-FREEZE test adaptations — done.** The seven documented items now run against explicitly isolated, non-frozen temporary configs (`checks/conftest.py::nonfrozen_config_text`: the canonical config without `freeze`) or assert that the freeze is present and verified:
  - (1)–(3) `test_write_determined_preserves_inputs_bytes`, `fresh_run`, `_protected_root` (+ `_later`)
  - (4) `test_config_inputs_and_stage2_view_unchanged_by_stage3`
  - (5) `stage3_rerun`
  - (6) `stage4_rerun`
  - (7) `test_frozen_decisions_unchanged`
  **The Stage 4 audit's "complete" list was not complete.** Three Stage 3 structure tests (`test_predictions_file_structure_and_validity`, `test_metrics_file_structure_and_recomputation`, `test_calibration_file_bins_thresholds_and_saved_rule`) assumed development-only result files. Their fixture now selects the development rows, with all original assertions unchanged, and a new check verifies that the development block precedes the test rows unchanged. Three further adaptations follow from authorised changes:
  - `test_stage3_artifacts_unchanged_by_stage4`: now checks the frozen Stage 3 bytes as a prefix
  - `test_clustering_decision_recorded`: now expects the approved wording
  - `test_canonical_rerun_with_changed_default_writes_nothing`: now uses a non-frozen copy so the rerun guard, not the freeze guard, is exercised
- **Historical record:** `determined.calibration.evaluation.official_test` still reads "not evaluated (G-FREEZE)". It is part of the frozen Stage 3 record and is not rewritten. The official test results live in the files listed under G-FREEZE results.
- Open ambiguities: AMB-12/13/14/18 (Stage 6); AMB-15 (provider). Resolved: AMB-06 and AMB-07 (Stage 5, student decision, → DEC-40); AMB-19 (Stage 3, → DEC-35); AMB-10 (→ DEC-36) and AMB-11 (→ DEC-37) in Stage 4, pending review. See SPEC.md §24a.

## Verification results
| When | Check | Result |
|---|---|---|
| Stage 0 | Python 3.11.5 arm64; `pip check`; environment checks; TF-IDF+LR, torch (MPS), MiniLM smoke test on one toy sentence (not project data), Streamlit 1.67.0 | all passed |
| Stage 1A | First download | failed: `SSLCertVerificationError`; fixed with certifi (verification kept on) |
| Stage 1A | `data.py download` / `verify` / `explore` | git blob SHA-1 matched; counts as above; 0 conflicts |
| Stage 1B | `data.py prepare` | 1,530 rows; 1,071 / 230 / 229 |
| Stage 1B | First split algorithm | all 3 duplicate pairs placed in fit (artefact); replaced by permute-and-cut |
| Stage 1B | 3 reruns + fresh-clone simulation | byte-identical `data/processed/` |
| Cleanup | Temp-config / temp-artifact probes | populated `determined` passes; changed fixed input fails; valid test artifact passes; overlapping artifact fails |
| Handoff | `python -m pytest checks -q`; `pip check`; Stage 1 artifact SHA-256 | see "Handoff verification" below |
| Stage 2 | dry runs, reruns, full checks | see "Stage 2 verification" below |
| Stage 3 | dry run, two real runs, `--stage all`, full checks, artifact hashes | see "Stage 3 verification" below |

### Handoff verification (2026-11-25)
- `python -m pytest checks -q`: **63 passed**.
- `python -m pip check`: no broken requirements.
- SHA-256 of `data/processed/*`, `data/intents.json`, `config.json`, `data/raw_manifest.json`, `results/stage1a/*`: identical to the Stage 1B values (unchanged).
- `git status`: clean at HEAD `cd7a48c` before the handoff's documentation edits; HEAD = `origin/main`.

### Stage 2 verification (2026-11-25)
- **Before implementation:** `git status` clean at `79f753a` (= `origin/main`); `pytest checks -q` → 63 passed; `pip check` clean; SHA-256 of every Stage 1 artifact recorded.
- **Problems found during verification and fixed** (ai_log #8):
  1. The first dry run failed the probability-validity check: float32 MiniLM features gave float32 regression output, so rows summed to 1 only within about 1e-7. Fixed by casting embeddings to float64 before the regression layer.
  2. Two runs produced different `tfidf_lr.joblib` bytes (coefficients, vocabulary and IDF identical). The cause is scikit-learn's `_stop_words_id = id(...)` cache. It is now dropped when pickling, and reruns are byte-identical.
  3. The first no-test-access check flagged a false positive: pytest's assertion rewriting opens torch's `test_operators.py`. The check now uses an explicit allow-list of data files.
- **Real run:** `python train_evaluate.py --config config.json --stage 2` → results above. In-run checks passed: convergence of all six fits, probability validity, unit-norm embeddings, unchanged encoder-weight hash, and reload parity of all three saved models on the selection subset.
- **Rerun:** a second real run left `models/*`, `results/*.csv` and `config.json` byte-identical. Two scratch runs were also byte-identical.
- **`config.json`:** `git diff` shows changes only inside `determined`. `inputs` equals HEAD (value comparison and canonical SHA-256 `b9856a9a…54a3` checked by a test).
- **`.venv/bin/python -m pytest checks -q`: 89 passed** (63 existing + 26 new in `checks/test_models.py`).
- **`pip check`:** no broken requirements.
- **Stage 1 artifacts:** SHA-256 of `data/processed/*`, `data/intents.json`, `data/raw_manifest.json` and `results/stage1a/*` are identical before and after. The values are hard-coded in `test_stage1_artifacts_unchanged`.
- **Leakage:** the check `test_stage2_never_opens_calibration_or_test` runs Stage 2 in an isolated root that contains only fit/selection data and spies on every `open`. Only allowed inputs and the Stage 2 outputs were opened; no calibration or test file was. A second check shows `load_subset` rejects `calibration`/`test` before opening anything.
- **Not done:** a cross-platform (Linux/Windows) run.

## Stage 2 files (committed in `3e01aa4`)
New: `models.py`, `train_evaluate.py`, `checks/test_models.py`, `models/baseline_freq.joblib`, `models/tfidf_lr.joblib`, `models/minilm_lr.joblib`, `models/model_registry.json`, `results/selection_scores.csv`, `results/baseline_selection_score.csv`.
Modified: `config.json` (`determined` only), `SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `docs/HANDOFF.md`, `ai_log.md`.

## Pre-Stage-3 cleanup (2026-11-25; reviewed, approved, committed `76e0547`)
**Scope:** the two issues the student listed. Nothing else.

1. **Stage-independent temperature checks** (`checks/test_models.py`)
   - The assertion `temperature is None` was removed. `_check_temperature` accepts `None` before calibration; once a temperature is recorded (in `classification.route_classifier.temperature` and/or a later `calibration.temperature`) it must be a finite real number > 0, the same value wherever it is recorded. Booleans and strings are rejected.
   - `_assert_stage2_consistent` checks that later stages have not changed Stage 2:
     - the six CSV scores equal the registry candidates exactly;
     - the selected C values are re-derived from the scores;
     - each retained model's ID and SHA-256 agree in `determined` and the registry, and those file hashes match the registry;
     - the Route method, base model ID and C are consistent.
   - The reproducibility comparison uses `_stage2_view`, which ignores only the Route entry's temperature fields. It stays valid after Stage 3 writes T.
   - A test simulates a populated config in memory (T = 1.7 plus a `calibration` entry) and confirms the Stage 2 checks still pass.
2. **Overwrite protection** (`train_evaluate.py`, DEC-34)
   - `check_stage2_writable` runs before any data read or file write. It raises `OverwriteError` when the canonical `models/`, `results/` or `config.json` would be written while downstream decisions exist (non-Stage-2 keys, or a non-null Route temperature) or after G-FREEZE (`determined.freeze`). The repository's canonical folders are also protected from runs that use another root.
   - `update_config=True` requires the canonical output folders. `write_determined` refuses any change once `freeze` exists.
   - Isolated reproducibility runs (separate output folders, `update_config=False`) remain allowed, even after G-FREEZE. The real config currently has no downstream decision, so a Stage 2 rerun is still permitted today.
   - The reproducibility fixture now runs Stage 2 in a temporary root whose config simulates later-stage decisions, writes to separate output folders, and checks that this config is unchanged and the outputs are byte-identical to the canonical artifacts.

**Verification:**
- Before: `git status` clean at `3e01aa4`; 89 passed. SHA-256 recorded for `data/processed/*`, `data/intents.json`, `data/raw_manifest.json`, `results/stage1a/*`, `models/*`, `results/*.csv` and `config.json`.
- After: **`pytest checks -q` → 109 passed** (89 existing, with 2 rewritten, plus 20 new cases: 10 temperature-validation cases, 1 populated-config simulation, 4 overwrite-refusal cases (simulated calibration, temperature only, clustering, freeze), and one check each for frozen config, `update_config` with non-canonical folders, repository folders protected from another root, isolated runs allowed, and downstream detection). `pip check`: no broken requirements.
- All 21 recorded artifact hashes are identical before and after. No model was retrained, and `models/`, `results/` and `config.json` are untouched.
- Mutation check: with the `check_stage2_writable` call temporarily replaced by `pass`, all 6 overwrite-protection tests failed. The file was restored byte-identically (`cmp`) and the suite rerun (109 passed).
- One defect was found during verification: inside the repository check, `data.repo_path` resolved against its definition-time default root instead of `train_evaluate.REPO_ROOT`. It now passes the root explicitly.

- **Crash recovery (2026-11-25):** after a crash of the previous AI session, a new session inspected `git status`/`git diff` before changing anything. All cleanup changes had survived complete (8 files, +364/−44; both code files compile; no partial edits or stray files). No code or artifact needed redoing. Re-verified in the new session: `pytest checks -q` → 109 passed (twice); `pip check` clean; guard mutation check → 6 failed, then restored (`cmp` identical); all 20 Stage 1/Stage 2 artifacts and `config.json` byte-identical to the approved committed versions at `3e01aa4` (`git show HEAD:<file>` vs working tree).

**Files:** modified `train_evaluate.py`, `checks/test_models.py`, `SPEC.md` (DEC-34), `ROADMAP.md`, `README.md`, `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `ai_log.md`.

### Session-handoff verification (2026-11-25, at HEAD `76e0547`)
- `git status` clean and HEAD = `origin/main` before the documentation edits.
- SHA-256 of all 20 Stage 1/Stage 2 artifacts (`data/processed/*`, `data/intents.json`, `data/raw_manifest.json`, `results/stage1a/*`, `models/*`, `results/*.csv`) and `config.json`: identical to the committed versions (`git show HEAD:<file>` vs working tree; 0 differences), both before and after the edits.
- `.venv/bin/python -m pytest checks -q`: **109 passed**. `pip check`: no broken requirements.
- Only documentation changed; no implementation code, models or data, and no official test data was accessed.

## Stage 3 verification (2026-11-26)
- **Before implementation:**
  - `git status` clean at `577f087` (= `origin/main` after `git fetch`); `pytest checks -q` → 109 passed; `pip check` clean
  - subset sizes confirmed with pandas (1,071 / 230 / 229); Route classifier `minilm_lr_C10` with selection log-loss 0.23076758923601823
  - SHA-256 of 19 Stage 1/2 artifacts and `config.json` recorded
  - PDF pp.5–16 and 23 read (text extracted in a scratch environment)
- **Dry run** into scratch folders with `update_config=False`: canonical files untouched (hash diff).
- **Real run** `python train_evaluate.py --config config.json --stage 3`: results as above. In-run checks passed:
  - hashes of the loaded models and encoder weights; Stage 2 selection losses reproduced
  - unit-norm embeddings; valid probabilities
  - DEC-10 checks; argmax unchanged on all subsets; Route and Encoder accuracy and confusion identical
- **Reproducibility:** a second real run and the default `python train_evaluate.py --config config.json` (Stage 2 skipped by DEC-34, Stage 3 rerun) left all four Stage 3 outputs and `config.json` byte-identical; the CSVs equal the dry-run files. SHA-256:
  - `config.json` `b7b8d0b9…`
  - `models/route_classifier.json` `d67f9e1f…`
  - `results/metrics.csv` `760c6ce6…`
  - `results/predictions.csv` `ba74ec8e…`
  - `results/calibration.csv` `195376b1…`
- **Problems found during verification and fixed** (ai_log #11):
  1. The existing `test_fresh_run_reproduces_saved_results` failed after the Stage 3 tests ran in the same process (pickle bytes depended on process history). Fixed at the root in `models.py`. The test is unchanged and a subprocess regression check was added. Mutation check: without interning → 1 failed; restored (`cmp`) → passed.
  2. A false positive in the new leakage check (pytest's `.pyc` cache for torch's `test_operators`). The check now targets data/result file types.
- **`.venv/bin/python -m pytest checks -q`: 155 passed** (109 existing + 45 in `checks/test_calibration.py` + 1 in `checks/test_models.py`), also in reverse file order. `pip check`: no broken requirements.
- **Stage 1/2 artifacts:** all 19 (`data/processed/*`, `data/intents.json`, `data/raw_manifest.json`, `results/stage1a/*`, `models/{baseline_freq,tfidf_lr,minilm_lr}.joblib`, `models/model_registry.json`, `results/selection_scores.csv`, `results/baseline_selection_score.csv`) byte-identical to the start of Stage 3 and to `HEAD` (`git diff` empty). `config.json`: only `determined` changed (new `calibration`, plus `temperature`, `temperature_note`, `route_model_id` on the Route entry, and `_note`). The `inputs` text is byte-identical.
- **Leakage:** `test_stage3_opens_only_development_data_and_never_test` reruns Stage 3 in an isolated root without any test file and spies on every `open`; no test data or result file was opened. `test_temperature_is_fitted_on_calibration_logits_only` captures the single `fit_temperature` call: its inputs are exactly the 229 calibration logits and labels. `load_subset` rejects `test` before opening anything. No `test` rows exist in any output; `data/processed/test.csv` does not exist; `config.json` has no `freeze` key.
- **Not done:** a cross-platform (Linux/Windows) run; any official test evaluation (deliberately, G-FREEZE).

## Stage 3 final audit (2026-11-26, after the student's approval in principle)
No change to T, the threshold, the frozen models or any frozen artifact; no official test access.
1. **Joins:** `source_id` is unique across the 1,530 development rows and equals `train-` + the zero-padded `train.csv` row; every one of the 6,120 predictions joins to exactly one message (many-to-one validated), with matching subset and recorded category; one row per model × message.
2. **`metrics.csv` = 1,884 rows** = 4 entries (baseline, TF-IDF, encoder, Route) × 3 subsets × 157 rows (1 `summary` + 12 `category` + 144 `confusion`). Summary rows carry n, n_correct, accuracy, macro-F1, mean log-loss, n_clipped and description; category rows precision, recall, F1, support, n_predicted and the zero-division flags; confusion rows recorded/predicted category and count. 0 missing values in any required column or reference column.
3. **IDs/descriptions:** `baseline_freq`, `tfidf_lr_C10`, `minilm_lr_C10`, `route_minilm_lr_C10_T0.7652`; identical across `metrics.csv`, `predictions.csv`, `calibration.csv` (chosen-method entries), `model_registry.json` (IDs and descriptions), `config.json` and `models/route_classifier.json` (Route ID, description and base ID).
4. **T and rule:** T = 0.7651891597215025 (same repr) in `determined.calibration`, `classification.route_classifier`, both `temperature_fit` records, `models/route_classifier.json` and every Route row of `predictions.csv`; the review rule (threshold 0.7, min 20, max error 0.05, calibration table) and the optimiser record are identical in `config.json` and `route_classifier.json`.
5. **Serialization fix:** re-saving the canonical models with the fixed `__getstate__` and reloading gives identical coefficients, intercepts, classes, parameters, TF-IDF vocabulary/IDF and encoder configuration; logits identical on all 1,530 messages; original TF-IDF/encoder and adjusted Route probabilities equal `predictions.csv` exactly. New check `test_serialization_fix_preserves_saved_models`.
6. **Bootstrap:** added the G-FREEZE entry point `bootstrap_text_models` (original logits, T = 1, no temperature argument; 1,000 paired resamples, seed 42, 2.5/97.5 percentiles from `config.json`, other values rejected). New synthetic check `test_bootstrap_entry_point_uses_original_logits_and_required_settings`. Not run on test.
7. **Design choices:** the five approved choices and their rationale are recorded in SPEC DEC-35(k).
8. **5 % criterion:** wording checked in all docs; the caveat above is stated in SPEC DEC-11, here, README and HANDOFF.
9. **Checks:** `pytest checks -q` → **157 passed**; `pip check` clean; 19 Stage 1/2 artifacts and the 5 Stage 3 outputs (`config.json`, `route_classifier.json`, three CSVs) byte-identical to their recorded hashes; `git diff --check` clean.

## Stage 3 files (committed in `493c912`)
- New: `checks/test_calibration.py`, `results/metrics.csv`, `results/predictions.csv`, `results/calibration.csv`, `models/route_classifier.json`.
- Modified: `models.py`, `train_evaluate.py`, `checks/test_models.py` (two checks added; none changed or removed), `config.json` (`determined` only), `SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `docs/HANDOFF.md`, `ai_log.md`.

## Stage 4 verification (2026-11-26)
- **Before implementation:**
  - HEAD `493c912` = `origin/main` (after `git fetch`), tree clean; `pytest checks -q` → 157 passed; `pip check` clean
  - 1,071 / 230 / 229 rows; Route `minilm_lr_C10`, T = 0.7651891597215025, t = 0.7 confirmed
  - SHA-256 of 23 Stage 1–3 artifacts and `config.json` recorded; PDF pp.10 and 15 read
- **Settings probe** (synthetic data): the AMB-10 settings run without warnings on scikit-learn 1.9.1. PCA `svd_solver="auto"` would choose the randomized solver without a seed, so `full` is used.
- **Inspection run** into scratch folders (`update_config=False`, no default), then the default was chosen from the inspected groups (DEC-37), then the real run.
- **Problems found during verification and fixed** (ai_log #13):
  1. K-means was not bit-reproducible with 8 OpenMP threads. Compared with the inspection run, labels were identical, but distances differed by ≤ 1.1e-16 and inertia by 2.8e-14. A synthetic probe (8 identical fits differed; 1 thread → identical) confirmed the cause, and fitting/assignment now run single-threaded. The recorded assignments are unchanged (the rerun guard compares their hashes).
  2. My first rerun comparison was vacuous: zsh did not word-split the file list, so `shasum` hashed nothing. Redone with an explicit array (26 files).
  3. The existing `test_config_inputs_and_stage2_view_unchanged_by_stage3` hard-coded Stage 3's exact `determined` keys (the issue class of ai_log #9). It was generalized to "Stage 2/3 keys present; only `clustering` may be added". The `freeze` and `inputs` assertions are unchanged.
- **Reproducibility:**
  - Two canonical runs: all 26 Stage 4 files plus `config.json` byte-identical.
  - An isolated scratch run in a new process: all five CSVs and all 19 joblib files byte-identical. `clustering_runs.csv` differed only in the `artifact` path column, because the scratch folder is outside the repository.
  - The default `python train_evaluate.py --config config.json` (Stage 2 skipped by DEC-34, Stage 3 and Stage 4 rerun) left everything byte-identical.
- **`.venv/bin/python -m pytest checks -q`: 178 passed** (157 existing, one generalized as described, + 21 in `checks/test_clustering.py`). `pip check`: no broken requirements. `git diff --check`: clean. Mutation check: passing a dummy `y` to the PCA fit made `test_stage4_uses_only_fit_data_and_no_labels_in_fitting` fail; restored (`cmp` identical).
- **Stage 1–3 artifacts:**
  - all 23 byte-identical to the start of Stage 4 and to HEAD (`git diff` empty)
  - `config.json`: `inputs` text byte-identical; `classification` and `calibration` unchanged; new `clustering` key and a regenerated `_note`
- **Leakage:** `test_stage4_uses_only_fit_data_and_no_labels_in_fitting` reruns Stage 4 in a copy that contains only `fit.csv` and spies on every `open` and every `fit`:
  - no selection, calibration or test file was opened
  - every PCA/K-means/mixture fit received `y=None`
  - there was exactly one PCA fit, on 1,071 × 384
- **Not done:** cross-platform runs; any official test access (deliberately).

## Stage 4 final audit (2026-11-26, after the student's approval in principle)
No change to the clustering settings, the default or any frozen decision; no official test access. Independent cross-checks used scikit-learn `adjusted_rand_score` / `mutual_info_score`, `scipy.stats.entropy` and a separate shuffle re-implementation.
1. **Assignments:** the 19,278 rows join many-to-one to the 1,071 unique fit `source_id`s; exactly one row per run × message; 18 runs × 1,071.
2. **Reload:** with freshly computed embeddings (byte-identical to Stage 2) and the single saved PCA (one file), all 18 saved models reproduce their saved assignments.
3. **Groups:** sizes, the 12 category counts, representative rankings and `source_id` tie-breaking match the saved assignments, with 0 mismatches; 18 groups contain tied scores, so the tie-breaker was exercised. **1,296 rows** = 216 `group` rows (Σk = 3 seeds × 2 methods × (6+12+18)) + 1,080 `representative` rows (216 × 5; no group has fewer than 5 members).
4. **Quality:** all six rows (three ARIs, mean, H(Y), observed MI, shuffled mean, 2.5/97.5 percentiles) agree with the independent recomputation within 8.9e-16.
5. **Shuffles:** 600/600 values reproduced with an independent seed-42 re-implementation (fresh `default_rng(42)` per setting, 100 permutations); every permutation preserves the category counts; the groups are fixed; 100 per run, seed 42. The 2.5–97.5 % shuffle values form a reference range of MI under random relabelling with the groups held fixed (a permutation null distribution for this fit sample). They are not a confidence interval for a population MI.
6. **Availability:** seed-0 runs (and seeds 1–2) for all six settings are saved; the default is `kmeans_k12_s0` (the only `default = True` row). Justification and limitations: SPEC DEC-37, Known issues above.
7. **Modified Stage 3 test:** the `git diff` shows only the key-set assertion changed, from `== {_note, classification, calibration}` to "these three present, and nothing else except `clustering`". The original guarantees are intact (Stage 2/3 keys required, any unexpected key fails, `freeze` absent, `inputs` hash); calibration/classification content is checked by other tests. The audit found that the G-FREEZE adaptation list was **incomplete**. Now complete (7 items, Known issues).
8. **Threads:** `single_threaded()` limits OpenMP to 1 only inside its `with` block (8 → 1 → 8 verified). It is used only in the Stage 4 functions (`fit_pca`, `_fit_without_warnings`, `cluster_assignments`, `run_stage4`), never in the Stage 2/3 classifier paths (Stage 3 outputs remain byte-identical). The `threadpoolctl==3.8.0` pin equals the installed version; `pip check` is clean.
9. **Overwrite protection — defect found and fixed:** `run_stage4` called its rerun guard only *after* writing the models and CSVs. Reproduced on a temporary copy: a canonical rerun with a changed default raised `OverwriteError` but had already rewritten `clustering_registry.json` and `clustering_results.csv`. Fix: the guard now runs before any directory is created or file written. New check `test_canonical_rerun_with_changed_default_writes_nothing` (fails with the guard moved back; passes now). Settings, default and outputs are unchanged (canonical rerun byte-identical, 26 files). The freeze guards for Stages 2/3/4 pass (10 guard checks).
10. **Frozen state:** all 23 earlier artifacts byte-identical to HEAD; `config.json` `inputs` text byte-identical; `classification` and `calibration` equal to HEAD.
11. **Stage 5 support, all from saved files with no refitting:**
    - method/k/group selectors: `clusters.csv`, `cluster_groups.csv`
    - group lists, sizes and empty-group flags: `group` rows
    - five representatives with IDs: `representative` rows; text joined on `source_id`
    - category counts: `n_<category>`
    - Group-quality table (three ARIs, mean, observed MI, H(Y), shuffled mean, interval): `clustering_results.csv`
    - histograms: 100 values per setting in `shuffled_mi.csv`
    - default: `config.json` / registry
12. **Checks:** `pytest checks -q` → **179 passed**; `pip check` clean; `git diff --check` clean.
- Operational note: during the audit I accidentally ran `git stash push -- train_evaluate.py`. The stash content was verified identical to the working copy (`cmp`) and dropped; no work was lost and no commit or staging occurred.

## G-FREEZE verification (2026-11-26)
- **Before:** HEAD `9845393` = `origin/main`, clean; 179 passed; `pip check` clean; SHA-256 of 48 artifacts and `config.json` recorded. No `freeze` key, no `data/processed/test*`, no test rows existed (no earlier test evaluation).
- **Rehearsal:** `run_freeze` on a temporary copy, without opening any test content. It found one defect in my code: `_note` was regenerated after the payload was hashed, so verification failed. Fixed by hashing the final `determined` content.
- **Canonical freeze** → verified. Only `config.json` (wording + freeze record) and `models/clustering/clustering_registry.json` (justification text) changed; `models/freeze_manifest.json` is new.
- **Trial test evaluation** on a frozen copy, then the canonical run. The trial found a reporting defect: `n_raw_rows` came from the largest kept row index (2,960 instead of 3,080). Fixed before the canonical run. The trial results equal the canonical ones.
- **Integrity:**
  - `git diff --numstat`: 0 removed lines in the three result files; HEAD bytes are an exact prefix of each
  - added 628 / 1,920 / 26 test rows
  - every frozen file hash verified; clustering outputs byte-identical (the registry differs only in the approved justification text)
- **Independent recomputation** (scikit-learn accuracy/macro-F1/log-loss/precision-recall-F1/confusion, own binning and routing arithmetic, independent bootstrap): agreement within 2.2e-16; the bootstrap interval is identical.
- **Reproducibility (DEC-24):** `python train_evaluate.py --config config.json --stage verify` and the default `python train_evaluate.py --config config.json`:
  - verify the freeze
  - reproduce the test evaluation byte-for-byte
  - rerun Stages 3 and 4 into temporary folders and reproduce the frozen development results
- **Checks:** `pytest checks -q` → **201 passed** (202 after the DEC-39 completeness check was added in the clarification step):
  - 179 earlier, adapted as above
  - +1 development-prefix check in `test_calibration.py`
  - +21 in `checks/test_gfreeze.py`: freeze record, payload definition, 8 tampering cases, overwrite/refreeze refusal, CLI, test subset and audit, schemas and counts, review/bootstrap/mistakes, verify mode, mismatch-not-overwritten, no test access without a freeze, SW-02 (×2), documentation-only wording
- **Mutation checks:**
  - file-hash verification disabled → 2 tampering tests fail
  - a mismatch silently overwriting → the mismatch test fails
  - both restored (`cmp`)
- `pip check` clean; `git diff --check` clean.

## G-FREEZE clarifications (2026-11-26, after the student's approval in principle)
**Chronology of official test access (verified from the session record and the code):**
1. **Preflight (before the freeze):**
   - The existing check `checks/test_data.py:199` ran in the 179-check suite. It is the permitted Stage 1A structure check `verify_test_structure`: row count 3,080, labels within the 77, no empty text. It returns no messages, labels or distributions.
   - Otherwise only file names and sizes were listed. No test message was read.
2. **Two freeze rehearsals on temporary copies:**
   - The copies were made with `rsync --exclude data/raw`, so **the raw test file was not present** in them, and `run_freeze` reads no test content.
   - The first rehearsal failed its own verification (the `_note` ordering defect); the second verified.
3. **Canonical freeze, then `verify_freeze`:** passed. Payload `923dd1c1…`, manifest `adeb4884…`.
4. **Trial test evaluation:**
   - It ran on a copy made **after** step 3, so the copy contained the verified freeze record.
   - `run_test_evaluation` calls `verify_freeze` before its first raw-file access (code order: freeze check, then raw access).
   - **This is the first time official test messages were read.** It reported `n_raw_rows = 2960`.
5. **The 2,960 value was a reporting field only.** It was computed from the largest kept row index and fed no computation: not the metrics, the rule, the bootstrap, the mistakes or the run ID. The fix changed only that field; the trial copy was deleted.
6. **Canonical test evaluation:** the freeze was verified first. Results and run ID (`test-06de1b2430ad`) are identical to the trial; `n_raw_rows = 3080`.
7. **No scientific decision changed after step 3:**
   - `verify_freeze` passes today; the frozen payload hash still equals the value recorded at the freeze, and all 45 frozen files and the development prefixes are unchanged.
   - Code changes after the freeze touched only the test-evaluation reporting field, tests and documentation.

**Manifest integrity:** `verify_freeze` compares the SHA-256 of `models/freeze_manifest.json` with `determined.freeze.manifest_sha256` *before* reading the manifest, and raises `FreezeError` if it differs. `test_tampering_is_detected[manifest]` checks this.

**Historical Stage 3 note:** `determined.calibration.evaluation.official_test` ("not evaluated (G-FREEZE)") is kept unchanged, as the student instructed. It is part of the frozen Stage 3 record.

**Stage 6 restriction (DEC-39, student requirement 2026-11-26):** the agent must never read official test messages or test-derived results. `train_evaluate.TEST_DERIVED_FILES` lists:
- `data/raw/test.csv`, `data/processed/test.csv`, `data/processed/test_manifest.json`
- `results/test_duplicate_audit.csv`, `review_outcomes.csv`, `bootstrap.csv`, `bootstrap_resamples.csv`, `test_mistakes.csv`

`TEST_ROWS_IN_SHARED_FILES` marks the rows with `subset == 'test'` in `metrics.csv`, `predictions.csv`, `calibration.csv` and `review_outcomes.csv`.

The Stage 6 data-access layer must refuse all of these with `INVALID_SPLIT` *before opening* the file (DEC-26), and must filter out test rows when it reads the shared files. A Stage 6 check must spy on file opens to prove it. `test_test_derived_artifact_list_is_complete` keeps the list complete. (The ordinary Compare-models screen may show test results, MOD-07/TOOL-02; the agent may not.)

## G-FREEZE files (committed in `45c3744`)
- New:
  - `checks/test_gfreeze.py` (22 checks, incl. the DEC-39 completeness check), `docs/gfreeze_test_notes.md`, `models/freeze_manifest.json`
  - `data/processed/test.csv`, `data/processed/test_manifest.json`
  - `results/review_outcomes.csv`, `results/bootstrap.csv`, `results/bootstrap_resamples.csv`, `results/test_mistakes.csv`, `results/test_duplicate_audit.csv`
- Modified:
  - `train_evaluate.py`: shared row builders, freeze, test evaluation, verification, CLI
  - `config.json`: `determined` only — the approved wording and `freeze`
  - `models/clustering/clustering_registry.json`: the approved justification text
  - `results/metrics.csv`, `results/predictions.csv`, `results/calibration.csv`: test rows appended
  - tests: `checks/conftest.py`, `checks/test_models.py`, `checks/test_calibration.py`, `checks/test_clustering.py`
  - docs: `SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `docs/HANDOFF.md`, `ai_log.md`

## Stage 4 files (committed in `9845393`)
- New: `checks/test_clustering.py` (22 checks), `docs/stage4_clustering_notes.md`, `models/clustering/` (`pca.joblib`, 18 run models, `clustering_registry.json`), `results/clusters.csv`, `results/clustering_results.csv`, `results/clustering_runs.csv`, `results/shuffled_mi.csv`, `results/cluster_groups.csv`.
- Modified: `models.py`, `train_evaluate.py`, `requirements.txt` (pin `threadpoolctl==3.8.0`, already installed), `checks/test_calibration.py` (one assertion generalized), `config.json` (`determined` only), `SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `docs/HANDOFF.md`, `ai_log.md`.

## Stage 5 files (committed in `76723d8`)
- New: `app.py`, `app_ui.py`, `app_data.py`, `app_charts.py`, `views/` (5 screens), `.streamlit/config.toml`, `assets/logo.svg`, `assets/mark.svg`, `checks/test_app.py`. No screenshots: the pre-redesign ones were deleted on the student's instruction.
- Modified (documentation only): `SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `docs/HANDOFF.md`, `ai_log.md`.
- No dependency was added; no frozen artifact, data, model or result changed.

## Stage 6 final audit (2026-12-06, after the live runs)
- Before the live runs: 378 → 389 passed as the hardening was added. At the end of the live runs: **394 passed** (405 after the review fixes in `856503c`) (259 earlier + 90 `test_tools.py` + 45 `test_agent.py`). Adapted existing checks (no check weakened): one walkthrough assertion (placeholder text → functional screen), and the page-file name in `_goto` / `test_pages_declare_url_paths` (`views/assistant.py`, link still `/agent`).
- `pip check` clean; `git diff --check` clean; the new files and traces have no trailing whitespace and no absolute paths.
- `verify_freeze` passes; `--stage verify` reproduced `test-06de1b2430ad` and the Stage 3/4 development results.
- Protected artifacts unchanged (`config.json` `052b3d7d…c2ac`, manifest `adeb4884…57d1`; no change under `data/`, `models/`, `results/` apart from the new `results/agent_traces/`).
- Credentials: none in 107 committable files, the traces or the routine log (exact value and key shapes); `.env` ignored, untracked, never committed, mode 600.
- Live worked request: answered and validated (see "Stage 6 live verification").
- **Pre-commit security and git-hygiene audit (2026-12-06):**
  - `.env` is ignored (`.gitignore:14`), untracked, unstaged, and never committed: the only `.env*` file in history is `.env.example`. `.env.example` has empty or placeholder values only.
  - `.gitignore` gained defensive rules (`*.log`, `*.tmp`, `*.bak`, `*.orig`, `.claude/settings.local.json`). None matches a tracked file, and every deliverable stays committable, including Stage 7's future `agent_traces.jsonl` / `agent_results.csv` / `agent_tests.json` and `report.pdf`.
  - Scans of the 106 committable files, the full `git diff HEAD`, all 12 untracked files, the 5 demonstration/failure traces and all 11 commits found neither the configured key's exact value nor any key-shaped, assigned-key, bearer-token or private-key string, nor the student's e-mail address or a home-directory path. Positive controls confirmed the scanners detect each case.

## Next steps
_The current next steps are in "Post-assessment revision" at the top (2026-12-28). The list below is from before that revision; the repository is now public, so no assessor access is needed._
1. **Stage 8 (in progress, not complete):** the three-minute demonstration video and its trace are done and student-approved (2026-12-15, `e70a487`). The final report (`report.pdf`) and the README deliverable links are complete (2026-12-22). The fresh-clone audit of `d2aded8` passed and the final report version was approved (2026-12-27). Remaining: commit and push of the approved `report.pdf` and the documentation (student); the final commit hash or release tag; assessor access to the private repository; submission. Stages 0–7, G-FREEZE and the post-evaluation UI revision (`c5f8948`) are complete; no code development, training or campaign execution remains. History: Stage 7 closed on 2026-12-09 after independent review and student approval; Stage 7 **all 20 executions recorded** (session 3, 2026-12-09; original 13/20, C1 15/20, C1 + C2 16/20). AT-06 manual session documented and accepted (2026-12-07). Done 2026-12-09: AMB-21 resolved by correction C3 (C1 + C2 + C3 17/20; only E13 changed) and AMB-22 resolved (E12 retained as a failure); 488 checks pass. Done 2026-12-09: final Stage 7 analysis, AT-06 comparison and acceptance checklist (`docs/stage7_final_evaluation.md`; 496 checks pass). See "Stage 7" → "Open items".
