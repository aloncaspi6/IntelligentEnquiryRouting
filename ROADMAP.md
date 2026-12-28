# ROADMAP.md — Intelligent Enquiry Routing

**Update (2026-12-28):** post-assessment revision ✅ (`b85a4d5`, `3eee6d1`); live re-test ✅ recorded, 6/8 passed (`2a7b7c8`); 664 checks pass on Windows 11 and macOS; final 24-page `report.pdf` ✅. Remaining: the tag `resubmission-1` and resubmission. Details at the end of this file.

**Progress (2026-12-27; Stage 8 in progress: final report ✅ `report.pdf`; fresh-clone audit ✅ `d2aded8`; demonstration video ✅ `e70a487`, student-approved; README deliverable links ✅; submission steps remain):** Stage 0 ✅ · Stage 1 (1A + 1B) ✅ · pre-Stage-2 cleanup ✅ · Stage 2 ✅ (`3e01aa4`) · pre-Stage-3 cleanup ✅ (`76e0547`) · Stage 3 ✅ (`493c912`) · Stage 4 ✅ (`9845393`) · G-FREEZE ✅ (`45c3744`) · Stage 5 ✅ (`76723d8`) · **Stage 6 ✅** (`317edd2` + review fixes `856503c`; independently reviewed and approved) · **Stage 7 ✅** · **post-evaluation UI revision ✅** (`c5f8948`) — all committed and pushed. **Latest verification: 581 checks pass and the frozen results are reproduced (2026-12-27, macOS arm64, fresh clone of `d2aded8`); all 581 also pass on Windows 11 (2026-12-27), where the strict freeze verification cannot pass (DEC-47 correction in SPEC.md).** No planned code development, model training or campaign execution remains. **Stage 7: CLOSED 2026-12-09** (independent review and student approval; final commit `396c2e9`. The post-evaluation UI usability revision was independently reviewed, approved by the student after manual inspection, and committed and pushed in `c5f8948`. Live campaign complete: 20/20 executions recorded after session 3 on 2026-12-09; original 13/20, C1 15/20, C1 + C2 16/20, C1 + C2 + C3 17/20; AMB-21 → C3 and AMB-22 → E12 kept failed, 2026-12-09; final analysis done 2026-12-09; original 13/20, corrected 17/20). **Stage 8: in progress** (done: final report, three-minute recording, README deliverable links, final fresh-clone and submission audit; remaining: commit and push of the approved `report.pdf` and the documentation (student); the final commit hash or release tag; assessor access to the private repository; submission).

Requirement IDs refer to [SPEC.md](SPEC.md). Each stage starts only after the previous stage's completion criteria are met **and the user has approved the next stage**. Every stage ends by updating `PROJECT_STATUS.md`, `SPEC.md` (new `DEC-*` / resolved `AMB-*`), `README.md` and `ai_log.md` where relevant.

## Leakage-control principle and the Freeze Gate

The official test set (`test.csv`, 12 selected categories) is **not scored by anything** until the **Freeze Gate (G-FREEZE)**, which sits between Stage 4 and Stage 5:

```
Stage 1 ─ categories frozen (training data only)            DATA-09
Stage 2 ─ C per method + Route classifier frozen (selection) SEL-05
Stage 3 ─ T + review rule frozen (calibration)               CAL-03, RULE-06
Stage 4 ─ clustering default frozen (fit only)               CLU-11
   ▼
G-FREEZE ─ record frozen config hash → first official test evaluation      EVAL-02, REV-05
           (+ test duplicate audit, report-only; reruns only to verify reproducibility)
   ▼
Stage 5 … 8 (consume saved results; no decision may change after this point)
```

- Test-evaluation code is written and unit-tested on **synthetic / development data** in Stage 3; it is executed on official test rows **only at G-FREEZE**.
- Before G-FREEZE, `test.csv` may be opened only for structural/total-count verification (Stage 1A), to apply the 12-category filter, and to count rows (DATA-06, DATA-19). No predictions, scores, message reading or label/distribution inspection beyond those counts.
- **Reruns (DEC-24):** frozen evaluation may be rerun to verify reproducibility, provided the frozen hash is unchanged. Reruns must reproduce the saved results, and no decision changes because of test results.
- **Test duplicate audit (DEC-19):** within-test and train–test duplicate counts are computed at G-FREEZE and reported only. The test set is never modified and models are never tuned in response.
- **Undefined statistics (DEC-25):** review error with `N_t = 0` and empty-bin means stay undefined (NaN / empty / null), never 0.
- **Portability (DEC-27):** no absolute paths; `pathlib` relative to the repository root; runs on macOS, Linux and Windows.
- If a frozen decision must change after G-FREEZE (e.g. a bug), the change, its reason, and the re-run are documented in `PROJECT_STATUS.md` and the report; the threshold is never re-chosen from test results (REV-05).

---

## Stage 0 — Project Setup and Planning — ✅ completed, reviewed and approved

- **Objectives:** understand the full PDF; set up a reproducible environment; write SPEC/ROADMAP/STATUS/README/CLAUDE/ai_log.
- **Dependencies:** none.
- **Deliverables:** `.venv` (Python 3.11.5), `requirements.txt` (pinned), `.gitignore`, `.env.example`, `.vscode/settings.json`, git repository (no commits), `SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `CLAUDE.md`, `ai_log.md`, `checks/test_environment.py`.
- **Tests:** `python -m pytest checks` (environment: interpreter version, all preferred libraries import, pinned versions match).
- **Completion criteria:** all imports succeed; SPEC reviewed page-by-page against the PDF; every requirement ID mapped to a stage (traceability table below); ambiguities listed (`AMB-*`).

## Stage 1 — Dataset Preparation — ✅ completed, reviewed and approved

Stage 1 is split into two approval steps.

### Stage 1A — Acquisition and category exploration (training data only) — **done and approved 2026-11-25**
- **Delivered:** `data.py` (`download`, `verify`, `explore` commands; pinned commit + checksums, DEC-28; stable source IDs, DEC-29; DEC-03 normalisation; DEC-14 conflict detection); `data/raw_manifest.json`; `results/stage1a/` training-only summaries; `docs/stage1a_category_proposal.md`; `checks/test_data.py`, `checks/conftest.py`.
- **Constraint honoured:** `test.csv` checked only for structure and total row count.

### Stage 1B — Freeze categories and build the split — **done and approved 2026-11-25**
- **Delivered:** `data/intents.json` (frozen, approved order); `config.json` (`inputs` filled, `determined` empty); `python data.py prepare --config config.json` creates `data/processed/{fit,selection,calibration}.csv`, `exclusion_impact.csv`, `excluded_conflicts.csv`, `split_counts.csv`, `split_manifest.json`; `checks/test_split.py`.
- **Result:** 1,530 development messages split into fit 1,071 / selection 230 / calibration 229. Every category is in every subset, and each per-category count equals its largest-remainder target. 0 conflict exclusions; the 3 duplicate pairs each stay within one subset. Byte-identical across reruns and a simulated fresh clone.
- **Deferred to G-FREEZE (DEC-19, DEC-30):** real test filtering (`prepare_test`), per-category test counts (DATA-19), and the test duplicate audits.

### Pre-Stage-2 test cleanup — **done and approved 2026-11-25**
- Generalised three over-strict checks: the config check now allows a populated `determined`; any virtual environment is accepted; legitimate G-FREEZE test artifacts are allowed while dev/test separation is still enforced. No Stage 1 artifact changed.

### Stage 1 overall
- **Objectives:** download BANKING77; choose and freeze the 12 categories using training data only; build traceable IDs; detect duplicates/conflicts; create the stratified, grouped 70/15/15 split (seed 42).
- **Dependencies:** Stage 0; user approval of the category list (AMB-01). Conflict scope already decided: all 77 categories (DEC-14); report the per-category effect of exclusions.
- **Deliverables:** `data.py` (download/load, normalisation key, duplicate grouping, conflict exclusion, split); `data/raw/` download script or function with source URL + attribution; `data/intents.json` (labels, readable names incl. "Card delivery", definitions, order); `data/processed/` subsets with stable `source_id` (e.g. `train-000123`, `test-000045`) and original text/labels; `config.json` (input section: seeds, split ratios, paths); split-count table (category × subset); category-selection rationale notes for the report.
- **Requirements:** DATA-01..DATA-20, ART-01, ART-02 (partial), ART-22, DEC-03, DEC-13, AMB-01..05, AMB-07, AMB-08, AMB-16.
- **Tests (checks/):** downloaded row counts (10,003 / 3,080; 77 categories) or explicit discrepancy; exactly 12 categories incl. `card_arrival`; no duplicate group spans two subsets; conflicting groups excluded; every category in every subset; per-category proportions ≈ 70/15/15; split reproducible with seed 42 (run twice → identical); no test rows in development subsets; IDs unique and traceable to original rows; category order identical everywhere.
- **Completion criteria:** category list approved and frozen (recorded with date in STATUS) **before any model sees data**; development counts recorded in STATUS; checks pass. (Test-side counts move to G-FREEZE per DEC-30.)

## Stage 2 — Classification Models — ✅ completed and approved 2026-11-25

- **Delivered:** `models.py`, `train_evaluate.py` (`python train_evaluate.py --config config.json --stage 2`), `models/{baseline_freq,tfidf_lr,minilm_lr}.joblib`, `models/model_registry.json`, `results/selection_scores.csv`, `results/baseline_selection_score.csv`, `config.json` `determined.classification`, `checks/test_models.py` (26 checks).
- **Result:** selected C = 10 for both TF-IDF (selection log-loss 0.4117) and MiniLM (0.2308); **Route classifier = MiniLM + LR, C = 10** (`minilm_lr_C10`). Baseline selection log-loss 2.4621. Read only fit and selection; no calibration or test data opened. Details in PROJECT_STATUS.md.

- **Objectives:** implement baseline, TF-IDF + LR, MiniLM + LR; fit on fit subset; C grid {0.1, 1, 10}; score six versions on selection; choose C per method and the Route classifier.
- **Dependencies:** Stage 1 frozen data.
- **Deliverables:** `models.py` (baseline, TF-IDF pipeline, encoder feature extraction with pinned revision, LR training, stable log-loss); training part of `train_evaluate.py`; saved models in `models/`; six selection scores saved (`results/selection_scores.csv`); `config.json` updated with chosen method/C, encoder name + revision, seeds; model IDs and readable descriptions defined (MOD-01, MOD-02).
- **Requirements:** CLS-01..08, SEL-01..09, MOD-01, MOD-02, DEC-07, DEC-08, AMB-09.
- **Tests:** probability vectors non-negative, sum to 1, length 12, in documented order (all methods/subsets); baseline equals fit proportions; TF-IDF vocabulary learned from fit only (vocabulary unchanged when non-fit text changes); encoder vectors unit-norm, dim 384; hand-calculated log-loss on a toy example (e.g. 0.80 → 0.223, 0.20 → 1.609); tie-break rule unit-tested; reload of saved models reproduces predictions.
- **Completion criteria:** Route classifier and both retained models frozen and recorded in STATUS/config; no test predictions produced.

## Stage 3 — Calibration and Evaluation (development subsets) — ✅ completed, approved and committed (`493c912`)

- **Delivered:** `models.py` (temperature scaling, `fit_temperature` with DEC-10 checks, review-rule functions, Route model ID), `train_evaluate.py --stage 3` (evaluation functions; Stage 3 pipeline; overwrite rules DEC-35(g)), `results/metrics.csv` (1,884 rows), `results/predictions.csv` (6,120 rows), `results/calibration.csv` (78 rows), `models/route_classifier.json`, `config.json` `determined.calibration`, `checks/test_calibration.py` (45 checks) and one new pickle-determinism check in `checks/test_models.py`.
- **Result:** T = 0.7652 (calibration log-loss 0.2901 → 0.2668); review threshold **t = 0.7** (calibration: 211 of 229 auto-routed, 8 wrong, coverage 92.1 %, error 3.79 %). No Stage 2 model was retrained and no Stage 1/2 artifact changed. No official test data was opened. Details in PROJECT_STATUS.md.
- **Also fixed:** Stage 2 pickles now have the same bytes regardless of process history (DEC-35(i), ai_log #11). The canonical Stage 2 files are unchanged.


- **Objectives:** fit temperature T on calibration; select review threshold on calibration; implement all evaluation computations (scores, confusion, reliability bins, threshold outcomes, bootstrap) and run them on **fit / selection / calibration only**.
- **Dependencies:** Stage 2 frozen Route classifier.
- **Deliverables:** temperature fitting (`models.py`), threshold selection, evaluation functions; `metrics.csv`, `predictions.csv`, `calibration.csv` (`row_type` = bin/threshold) for development subsets; `config.json` updated with T and rule (or review-every-enquiry); bootstrap and test-mistake functions implemented and tested on synthetic data.
- **Requirements:** CAL-01..07, RULE-01..06, EVAL-01, EVAL-03, EVAL-04, EVAL-08, REL-01..06, REV-01, REV-07, BOOT-02, BOOT-03 (implementation only), DEC-09..12, AMB-19.
- **Tests:** T > 0; optimiser convergence and boundary-solution checks raise or report (DEC-10); argmax unchanged after scaling; softmax example (score 4 vs 0 → 0.832 at T=1, 0.402 at T=2); log-loss at optimum ≤ log-loss at T=1 on calibration; threshold selection on the PDF's illustrative table returns 0.7 and on an all-failing table returns review-every-enquiry; N_t=0 → error is undefined (NaN / empty CSV cell), **not 0** (DEC-25); bin edges ([0.9,1.0] includes 1.0; 0.1 goes to second bin); empty bins → count 0 and undefined mean/fraction, **not 0**; hand-calculated accuracy/precision/recall/F1/macro-F1 incl. zero-denominator case; bootstrap reproducible with seed 42 and paired indices.
- **Completion criteria:** T and rule frozen and recorded; development results saved; no test scoring yet. **Status: all met; approved and committed.**

## Stage 4 — Clustering — ✅ completed, approved and committed (`9845393`)

- **Delivered:** clustering functions in `models.py` (shared PCA, K-means, diagonal mixture, assignments, representatives); `train_evaluate.py --stage 4` (ARI, H(Y), MI, shuffle test, pipeline, guards); `models/clustering/` (PCA + 18 runs + registry); `results/clusters.csv` (19,278 rows), `clustering_results.csv` (6), `clustering_runs.csv` (18), `shuffled_mi.csv` (600), `cluster_groups.csv` (1,296); `config.json` `determined.clustering`; `checks/test_clustering.py` (21 checks); `docs/stage4_clustering_notes.md`.
- **Result:** PCA keeps 69.0 % of the variance; all 18 runs converged with no empty groups. **Default (approved): K-means, k = 12, seed 0** (mean ARI 0.911, the most stable setting; MI 1.859 nats vs a shuffled 97.5th percentile of 0.073). AMB-10 → DEC-36, AMB-11 → DEC-37. Only fit data was used; no Stage 1–3 artifact changed; no test access.

- **Objectives:** PCA(20) on fit encoder vectors; K-means and diagonal GMM for k ∈ {6,12,18} × seeds {0,1,2}; representatives; ARI stability, H(Y), I(G;Y), 100-shuffle MI test; choose default.
- **Dependencies:** Stage 2 (encoder features of fit set). Independent of Stage 3 except for scheduling.
- **Deliverables:** clustering code in `models.py`; saved PCA + 18 runs in `models/`; `clusters.csv`, `clustering_results.csv`, shuffled-MI values; default method/k + reg_covar/n_init recorded in `config.json`; notes on groups for report.
- **Requirements:** CLU-01..11, CQ-01..06, CQ-09, AMB-10, AMB-11.
- **Tests:** labels not passed to PCA/cluster fitting; 18 runs saved, every fit message assigned in each; reg_covar > 0 recorded; hand-computed H and MI on a tiny contingency table (nats, zero terms omitted); ARI = 1 for relabelled identical partitions; shuffle preserves label counts and is reproducible (seed 42); representatives are nearest-to-centre / highest-probability.
- **Completion criteria:** default clustering setting frozen with justification. **Status: met; approved in principle, then finally approved and committed (`9845393`); final audit done (rerun guard moved before all writes).**

## G-FREEZE — Frozen official test evaluation — ✅ completed, approved and committed (`45c3744`)

- **Delivered:** `python train_evaluate.py --config config.json --stage freeze` (freeze record + `models/freeze_manifest.json`, DEC-38); `--stage test` (frozen official test evaluation, written once, then verified); `--stage verify` (DEC-24 reproducibility). Outputs: `data/processed/test.csv` (480), `test_manifest.json`; test rows appended to `metrics.csv` (+628), `predictions.csv` (+1,920), `calibration.csv` (+26); `review_outcomes.csv`, `bootstrap.csv`, `bootstrap_resamples.csv`, `test_mistakes.csv`, `test_duplicate_audit.csv`; `checks/test_gfreeze.py` (21 checks); `docs/gfreeze_test_notes.md`.
- **Result:** Route accuracy 0.9437, macro-F1 0.9437, log-loss 0.1878 (encoder before scaling 0.2290; TF-IDF 0.3879; baseline 2.5082). Frozen rule t = 0.7: 439/480 auto-routed, 12 wrong (error 2.73 %, ≤ 5 %; coverage 91.46 %). Bootstrap Δ = 0.1589 [0.1222, 0.1992], favouring the encoder. Duplicate audit: 3 test messages duplicate development messages (reported only). No decision changed.

- **Preconditions:** Stages 1–4 complete; `config.json` contains categories order, chosen method/C, T, rule, clustering default; STATUS lists all frozen decisions.
- **Actions:** record a hash of `config.json` + model files; run the `python train_evaluate.py --config config.json` test-evaluation step (later reruns only for reproducibility verification, DEC-24); audit within-test and train–test duplicates and report counts only (DEC-19); produce test rows in `metrics.csv`, `predictions.csv`, `calibration.csv`, the bootstrap result (BOOT-01..05 data), and ten test mistakes (EVAL-07).
- **Tests:** "changing test labels does not change models, T, threshold or development results" check (SW-02) passes; frozen hash unchanged after the test run.
- **Test adaptations (done):** the seven documented items run against explicitly isolated, non-frozen temporary configs (`checks/conftest.py::nonfrozen_config_text`) or assert that the freeze is present and verified. Three development-row structure tests that the Stage 4 audit missed, and three consequences of authorised changes, were also adapted (PROJECT_STATUS "Known issues"). Production protections were not relaxed.
- **Completion criteria:** test results saved; hash recorded in STATUS; no decision changed afterwards. **Status: met; approved in principle (2026-11-26), then finally approved and committed (`45c3744`).** The chronology of test access is in PROJECT_STATUS "G-FREEZE clarifications".

## Stage 5 — Statistical Web Application — ✅ completed, approved and committed (`76723d8`)

- **Delivered:** `app.py` (navigation shell), `views/` (one file per screen), `app_ui.py`, `app_data.py`, `app_charts.py`, `.streamlit/config.toml` (run: `streamlit run app.py`). Four statistical screens from saved files only, plus an agent placeholder. `checks/test_app.py` has 57 checks (AppTest walkthrough). The presentation was redesigned on the student's request, with no scientific change. AMB-06/07 were resolved by the student (DEC-40). No frozen artifact changed; no new dependency. Approved by the student (2026-11-26).

- **Objectives:** implement screens 1–4 in Streamlit from saved files only (no training at startup).
- **Dependencies:** G-FREEZE.
- **Deliverables:** `app.py` with Data overview, Route an enquiry, Explore request groups (incl. Group quality), Compare models (four panels); all CSV downloads; Plotly charts (confusion matrix, reliability curves, coverage–error plot, bootstrap summary, MI histogram); screen 5 placeholder clearly labelled "not yet available" only if needed for navigation.
- **Requirements:** SCR-1..4, MOD-03..11, RULE-07..10, EVAL-05, EVAL-06, REL-05, REV-02..06, BOOT-05, CQ-07, CQ-08, CLU-08..10, SW-04, SW-13, AMB-06, AMB-07.
- **Tests:** app helper functions unit-tested (Route result for a known text; empty input handled; review-every-enquiry display path; exported CSV columns/values equal displayed values; ten-bin table always 10 rows; misclassified list ≤ 10); app starts headless (`streamlit run app.py --server.headless true`) without errors; manual walkthrough recorded in STATUS.
- **Completion criteria:** all four statistical screens satisfy their SPEC IDs from saved files. **Status: met (2026-11-26); approved by the student, including the redesigned UI.** Coverage table: PROJECT_STATUS "Stage 5".

## Stage 6 — LLM Analysis Agent — ✅ completed, independently reviewed, approved and committed (`317edd2` + `856503c`)

> **Status (2026-12-06):** completed (DEC-41, DEC-42: Gemini API free tier, `gemini-3.6-flash`); live worked request answered and validated (CLI and app; traces in `results/agent_traces/demonstrations/`); five independent-review findings fixed in `856503c`; 405 checks pass; approved by the student.

- **Objectives:** choose LLM provider (user decision); implement tools, schemas, registry, validation, controller with limits, prompt, trace saving, screen 5; run the worked request live.
- **Dependencies:** Stage 5 (screen integration) and saved results; user approval of provider and API-key handling via `.env`.
- **Deliverables:** `tools.py`, `agent.py`, `llm_client.py`, `prompts/analysis_agent.txt`, settings record builder, screen 5, saved traces, worked-request trace; provider SDK added to `requirements.txt`; `.env.example` updated with provider variable names (no values).
- **Requirements:** TOOL-01..13, AGT-01..14, ERR-01..10, SW-05, SW-07, AMB-12..15, AMB-18.
- **Tests (no LLM needed — use a scripted fake LLM client):** each tool against real saved data (reference values); schema/validation rejects `split="test"` with `INVALID_SPLIT` without opening test files — enforced at the **data-access layer** (DEC-26), covering every file in `train_evaluate.TEST_DERIVED_FILES` and every `subset == 'test'` row (DEC-39), verified by spying on file opens for a direct tool call that bypasses the controller; unknown tool name; unknown model ID; `cluster_id ≥ k`; limit outside 1..5; category filter without `model_id`; group filter missing fields; injected instructions in source text do not alter allowed functions; 16-reply, 12-request and 2-correction limits; malformed reply and service exception produce visible failures with retained trace. Then one live run of the worked request.
- **Completion criteria:** all agent checks pass with the fake client; live worked request succeeds and its trace is saved.

## Stage 7 — Testing and Integration — approved 2026-12-06; CLOSED 2026-12-09

> **Status (2026-12-09, current; HEAD `87083f5`, last code change `c5f8948`): Stage 7 CLOSED** — the independent review and the student approved the implementation and the final analysis (`396c2e9`). Two wording corrections were made at closure, with no result changed. A separate **post-evaluation UI usability revision** (`docs/ui_usability_revision.md`; not part of the Stage 7 experiment) was independently reviewed, approved by the student after manual inspection, and committed and pushed in `c5f8948`; 546 checks pass. _Before closure (from `df61599`):_ **Final Stage 7 analysis and AT-06 comparison done (`docs/stage7_final_evaluation.md`; `agent_evaluation.py final-analysis`); acceptance checklist complete (AC-01 macOS arm64 only); 496 checks pass. Stage 7 is ready for independent review and final student approval; it is not marked complete.** C3 was committed in `df61599` and independently reviewed and approved. _Earlier (after `9163f0f`):_ **Evaluation correction C3 (AMB-21) implemented on the student's approval; AMB-22 resolved by keeping E12 failed. Four scoring versions: original 13/20, C1 15/20, C1 + C2 16/20, C1 + C2 + C3 17/20 (only E13 changed). 488 checks pass. Awaiting independent review; the final Stage 7 analysis has not started.** Session 3 (Pacific 2026-12-09): E10–E20 recorded; all 20 executions recorded; original 13/20, C1 15/20, C1 + C2 16/20.** E17 a 503 infrastructure failure; E12 (Q12) and E13 (Q01 run 2) fail through validator issues AMB-21/AMB-22, open, with no correction applied. 471 checks pass. The final Stage 7 analysis and the final AT-06 comparison await review and approval. _Earlier status (2026-12-07):_ final pre-campaign checkpoint `b3f9ef3` reviewed and approved; **live campaign started**. Session 1 (Pacific 2026-12-06): E01 recorded (answered; original evaluation failed because of a settings-provided run ID; evaluation correction C1, student option B: passed; originals preserved, corrected scores in `agent_results_corrected.csv`). C1 independently reviewed (`a0a4e3a`) and approved by the student on 2026-12-07. Session 2 (Pacific 2026-12-07): E02–E09 recorded (C1: 6 pass; E03 failed, a validator false negative, AMB-20, resolved by evaluation correction C2 on 2026-12-07, under which it passes; E06 a 504 infrastructure failure). **9 of 20 executions recorded: original 5/9, C1 7/9, C1 + C2 8/9.** AC-01 fresh-clone check verified on macOS arm64 (2026-12-07); `requirements.txt` unchanged by student decision (DEC-44). Session 2, C2 and AC-01 committed in `fdc9241`. **AT-06 manual session (2026-12-07) documented, with a preliminary comparison of the 9 recorded executions (`compare-manual`); the session deviates from the blind protocol (documented) and was accepted by the student as the AT-06 manual measurement on 2026-12-07 (Q06 partial approved; Q12 briefly guided).** 471 checks pass. **Remaining: E10–E20 (from the next Pacific day), and the result analysis with the final AT-06 comparison.** Quota for gemini-3.6-flash: 5 RPM, 250k input TPM, 20 RPD.

- **Objectives:** agent test campaign; full-pipeline reproducibility; check coverage of SW-02..06; integration polish.
- **Dependencies:** Stage 6.
- **Deliverables:** `agent_tests.json` (12 questions with reference values and pass conditions computed **before** running), 20 executions (4×3 + 8×1) with `agent_traces.jsonl` and `agent_results.csv` (ID, pass/fail, time, usage, trace ref); clean-clone run of the four README commands; final `checks/` suite.
- **Requirements:** AT-01..06, SW-02..06, AC-01, AC-13.
- **Tests:** full `python -m pytest checks`; end-to-end `train_evaluate.py` rerun (frozen hash unchanged, DEC-24) reproduces saved results (same seeds); portability check (no absolute paths, DEC-27); app smoke test.
- **Completion criteria:** all checks pass; 20 executions recorded honestly, including failures.

## Stage 8 — Final Report and Submission

> **Update (2026-12-28):** the repository is public, so no assessor access is needed. The report was revised after the assessment (24 pages); see "Post-assessment revision" below. The status that follows is from before the assessment.

> **Status (2026-12-27): in progress, NOT complete.** Done: the final report (`report.pdf`, 23 pages, five required sections; ai_log #46, #49, #52; committed in `c25b52f`, revised in `8a5b6e5` and `d2aded8`; final version approved by the student 2026-12-27, uncommitted); the fresh-clone and submission audit of `d2aded8` (2026-12-27, macOS arm64: 581 checks pass, frozen results reproduced); the README deliverable links; and the three-minute demonstration recording ([`docs/demo.mp4`](docs/demo.mp4); 180 s, 1920 × 1080, 25 FPS; all five screens and the live p.20 worked request; trace `results/agent_traces/demonstrations/worked_request_video_9d4ec7a87b11.json`). The student approved it on 2026-12-15, and it was committed in `e70a487`. Remaining work:
> - commit and push of the approved final report and the documentation (student);
> - the final commit hash or release tag;
> - assessor access to the private repository, and submission.
>
> The strict freeze verification is specific to the macOS arm64 reference environment. It cannot pass on Windows, because it compares the platform and the Python and torch versions; the success reported on 2026-12-21 was not reproduced (DEC-47 correction in SPEC.md). Linux (note of 2026-12-28): the assessor's run of the original submission passed 580 of 581 checks; the one failure was the torch `+cpu` version suffix, which `checks/test_environment.py` now ignores. The full revised suite has not been recorded on Linux.

- **Objectives:** written report, recording, final README, submission.
- **Dependencies:** Stage 7.
- **Deliverables:** `report.pdf` (five sections, SUB-03) written by the student with AI assistance logged; 3-minute screen recording linked from README; README links every deliverable, data-download instructions with attribution, versions, LLM access; `ai_log.md` complete (≥ 6 interactions, ≥ 2 corrected/rejected); final commit hash / release tag (user performs or approves).
- **Requirements:** SUB-01..08, SW-08..11, EVAL-07 (discussion), CQ-10, REL-07, REV-08, BOOT-06, AT-06, AC-14..16.
- **Tests:** README link check; fresh-clone run; secret scan (no keys in history); checklist of every ART-* file present.
- **Completion criteria:** every acceptance criterion (AC-01..AC-16) satisfied and verified.

## Post-assessment revision — approved 2026-12-28; implemented; live re-test run (6/8 passed)

> **Result (2026-12-28, `gemini-3.6-flash`):** 8 executions, 11 API requests, 51,929 tokens, 6/8 passed. E12 passed 3/3; the follow-up, Q04 and Q10 passed. P06 failed with a Gemini 503, and P08 failed because the number check rejected the 11 in "`0` through `11`". Both stay official results (DEC-48(h)); the conditions were not changed after the results. Stage 7 stays 13/20 and 17/20. 664 checks pass on Windows 11. All 664 checks also pass on macOS (run by Alon on 2026-12-28, student-reported).
>
> The repository is public. The final `report.pdf` has 24 pages, with the new p. 22 "Corrections after the assessment" (SHA-256 `da5b8463…8600`; evidence snapshot `0c6ae80`; ai_log #56). The resubmission tag will be `resubmission-1`, created by the student; the original tag `final-submission` stays unchanged.

- **Objectives:** the lecturer's three improvements (unsaved-model requests, over-long messages, group count) and one environment-check fix, without changing any frozen artifact or Stage 7 record (DEC-48).
- **Deliverables:** revised prompt, tools and Route screen; `checks/test_post_assessment.py`; `post_assessment.py` with the prepared plan in `results/post_assessment/run_plan.json`.
- **Completion criteria:** all checks pass; the 8 live executions are approved, run and recorded, including failures.

---

## Traceability: requirement → stage

| Requirement IDs | Stage |
|---|---|
| GEN-01..12 | 0 (spec), realised across 1–8 |
| DATA-01..20 | 1 |
| CLS-01..08, SEL-01..09, MOD-01..02 | 2 |
| CAL-01..07, RULE-01..06, EVAL-01, EVAL-03, EVAL-04, EVAL-08, REL-01..06, REV-01, REV-07, BOOT-02..03 (code) | 3 |
| CLU-01..07, CLU-11, CQ-01..06, CQ-09 | 4 |
| EVAL-02, EVAL-07 (saving), REV-05, BOOT-01..04 (test run), SW-02 (test-label check) | G-FREEZE |
| SCR-1..4, MOD-03..11, RULE-07..10, EVAL-05..06, REL-05, REV-02..06, BOOT-05, CLU-08..10, CQ-07..08, SW-04, SW-13 | 5 |
| SCR-5, TOOL-01..13, AGT-01..14, ERR-01..10, SW-05, SW-07, SW-12 (update) | 6 |
| AT-01..06, SW-01..06 (complete suite), SW-13 | 7 |
| SUB-01..08, SW-08..11, REL-07, REV-08, BOOT-06, CQ-10, EVAL-07 (report), AC-* | 8 |
| ART-01..22 | stage that produces each file (see SPEC §22) |
| SW-08..10 (`ai_log.md`) | continuous, every stage |
