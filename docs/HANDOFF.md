# HANDOFF — Intelligent Enquiry Routing

_Snapshot: 2026-11-26, end of the Stage 4 development session. Repository HEAD `493c912` ("stage 3") = `origin/main`. Stages 0–3 and both cleanups are completed, independently reviewed, approved, committed and pushed. **Stage 4 (clustering) is implemented, approved in principle by the student and audited (one defect fixed), but NOT yet committed.** G-FREEZE and Stages 5–8 are not started; G-FREEZE needs separate explicit approval._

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
| `app.py` | Streamlit app (five screens); loads saved artifacts only |
| `agent.py` / `llm_client.py` | Bounded agent controller and LLM provider adapter |
| `tools.py` | Five agent tools: schemas, registry, validation |
| `checks/` | pytest checks |

Existing so far: `data.py`, `models.py`, `train_evaluate.py` (Stages 2, 3 and 4) and `checks/`.

## 2. Current implementation status
| Done | Not done |
|---|---|
| Stage 0: environment, docs, checks (approved, committed) | **Stage 4 independent review and commit** (implemented, uncommitted) |
| Stage 1A/1B: pinned download, exploration, frozen categories, grouped stratified split (approved, committed) | **No official test preparation or evaluation** (G-FREEZE, not started) |
| Pre-Stage-2 test cleanup (approved, committed) | **No official test preparation or evaluation.** `test.csv` was checked only for structure and total row count |
| **Stage 2: classifiers and selection** (reviewed, approved, committed `3e01aa4`); **pre-Stage-3 cleanup**: stage-independent temperature checks and overwrite protection DEC-34 (reviewed, approved, committed `76e0547`) | No `app.py`, `tools.py`, `agent.py`, `llm_client.py`, prompts or agent tests |
| **Stage 3: temperature, review rule, development evaluation** (approved, committed `493c912`) | No bootstrap result or test mistakes (functions exist; run at G-FREEZE) |
| **Stage 4: PCA, 18 clustering runs, group quality, default** (implemented 2026-11-26; **approved in principle, audited, uncommitted**) | No Streamlit app (Stage 5) |

Review: the student approved every completed stage. Before approving, the student had ChatGPT independently review the GitHub repository: Stages 0–1 and the pre-Stage-2 cleanup (including checking all 1,530 development messages against the original `train.csv`), then Stage 2 (which produced the two pre-Stage-3 cleanup items), then the cleanup itself. The review's prompts and full findings are not stored in the repository; only the student-reported outcomes are recorded (`ai_log.md`, "Roles and review record").

### Stage 4 outcome (approved in principle; fit subset only)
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
python -m pytest checks                                    # 179 checks pass (uses the committed models/results)
python train_evaluate.py --config config.json --stage 3    # Stage 3 outputs (byte-identical on the reference platform)
# Stage 2 can no longer be rerun into the canonical folders (DEC-34: Stage 3 decisions exist). Reproduce it in
# separate folders: python -c "import train_evaluate as T; T.run_stage2('config.json', models_dir='/tmp/s2/models', results_dir='/tmp/s2/results', update_config=False)"
```
Bit-identical reproduction needs the pinned versions (Python 3.11, numpy 2.4.6, pandas 3.1.1). Verified on macOS arm64; Linux/Windows commands are untested.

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
| `train_evaluate.py` | `--stage 2`: fit-only training, selection scoring, saving; `load_model` (hash- and order-checked). **`--stage 3`:** evaluation functions (`classification_scores`, `reliability_bins`, `paired_bootstrap`, `misclassified_examples`), Stage 3 pipeline, `check_stage3_writable`. **`--stage 4`:** cluster-quality functions (`contingency_table`, `entropy_nats`, `mutual_information_nats`, `shuffled_mutual_information`, `stability_ari`), Stage 4 pipeline, `check_stage4_writable`. `--stage all` (default) = Stage 2 (skipped when DEC-34 protects it), Stage 3, Stage 4 |
| `models/` | `baseline_freq.joblib`, `tfidf_lr.joblib`, `minilm_lr.joblib`, `model_registry.json`; **`route_classifier.json`** (T + review rule with the chosen model); **`clustering/`** (shared PCA, 18 runs, `clustering_registry.json`) |
| `results/selection_scores.csv`, `results/baseline_selection_score.csv` | Stage 2 scores |
| `results/metrics.csv`, `results/predictions.csv`, `results/calibration.csv` | Stage 3 development evaluation (schemas: SPEC DEC-35) |
| `results/clusters.csv`, `clustering_results.csv`, `clustering_runs.csv`, `shuffled_mi.csv`, `cluster_groups.csv` | Stage 4 clustering outputs (schemas: SPEC DEC-36) |
| `docs/stage4_clustering_notes.md` | Stage 4 evidence for the report (quality table, default, unstable groups, three groups per setting) |
| `config.json` | `inputs` (fixed) / `determined` (`classification` = Stage 2, `calibration` = Stage 3, `clustering` = Stage 4) |
| `data/intents.json` | Frozen categories, names, definitions, order |
| `data/processed/` | `fit/selection/calibration.csv`, `split_manifest.json`, `split_counts.csv`, `exclusion_impact.csv`, `excluded_conflicts.csv` |
| `data/raw_manifest.json` | Source, licence, attribution, checksums |
| `results/stage1a/` | Training-only exploration outputs |
| `docs/stage1a_category_proposal.md` | Category evidence and the approved choice |
| `checks/` | `test_environment.py`, `test_data.py`, `test_split.py`, `test_models.py`, `test_calibration.py` (Stage 3), `test_clustering.py` (Stage 4), `conftest.py` |

## 6. Testing status
- **179 checks pass**, `pip check` and `git diff --check` are clean (Stage 4 final audit, 2026-11-26): 157 earlier (one Stage 3 assertion generalized to allow the later `clustering` key; original guarantees intact) + 22 in `test_clustering.py`.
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
- **G-FREEZE test adaptations (complete list, verified in the Stage 4 final audit).** Once `determined.freeze` exists, these checks will fail by design and must be adapted as part of G-FREEZE (for example, by building temporary configs from `inputs` plus a non-frozen `determined`, or by asserting the frozen state instead of its absence):
  - (1)–(3) `checks/test_models.py`: `test_write_determined_preserves_inputs_bytes`, the `fresh_run` fixture, `_protected_root` (they copy the canonical config and call `write_determined`; the original review finding).
  - (4) `checks/test_calibration.py::test_config_inputs_and_stage2_view_unchanged_by_stage3` (asserts `freeze` is absent).
  - (5) `checks/test_calibration.py` `stage3_rerun` fixture (copies the canonical config and reruns Stage 3 with `update_config=True`; `check_stage3_writable` will refuse).
  - (6) `checks/test_clustering.py` `stage4_rerun` fixture (same pattern for Stage 4).
  - (7) `checks/test_clustering.py::test_frozen_decisions_unchanged` (asserts `freeze` is absent).
  - Not affected: the synthetic guard tests that build their own configs, and `test_review_every_enquiry_path_end_to_end` (separate folders, `update_config=False`).
- Stage 2: selected C at the top of the grid for both methods; encoder loading contacts the Hugging Face Hub even when cached; MiniLM embeddings vary by about 1e-7 with batch composition (DEC-33).
- Open decisions: SPEC §24a (proposed DEC-13; AMB-06/07; agent AMBs; LLM provider). AMB-10 → DEC-36 and AMB-11 → DEC-37 (Stage 4, approved); AMB-19 → DEC-35.

## 8. Data-leakage restrictions (non-negotiable)
- **fit**: the only subset used to fit vectorisers, LR, baseline frequencies, PCA and clustering.
- **selection**: only to choose C per method and the Route classifier.
- **calibration**: only to fit T and choose the review threshold.
- **Official test**: not scored, read or inspected until **G-FREEZE**, after categories, C, Route model, T, threshold and clustering default are frozen and their hash is recorded. Reruns afterwards are only to verify reproducibility (DEC-24); no decision may change because of test results. Test duplicate audits happen at G-FREEZE and are report-only (DEC-19).
- **Agent tools** reject test access in the data-access layer, before any file opens (DEC-26).
- **Undefined statistics** stay undefined, never 0 (DEC-25).

## 9. Next steps
1. **Close Stage 4:** approved in principle and audited (PROJECT_STATUS "Stage 4 final audit"); the student commits and pushes.
2. **G-FREEZE: NOT started; do not start without separate explicit approval.** Its tasks:
   - record the frozen hash in `determined.freeze`
   - prepare the test set and audit test duplicates (report-only)
   - score the four entries on test (test rows in `metrics.csv` / `predictions.csv` / `calibration.csv`)
   - run `bootstrap_text_models` (original logits) on test → `results/bootstrap.csv`; save ten test mistakes with `misclassified_examples` → `results/test_mistakes.csv`
   - adapt the seven G-FREEZE test items listed in §7
3. **Do not** open or score the official test set before G-FREEZE. Stages 5–8: not started.

## 10. Instructions for a new developer or AI session
1. Read `CLAUDE.md`, then this file, `PROJECT_STATUS.md`, `SPEC.md` (especially §23–§24a) and `ROADMAP.md`. Get the course PDF from the student or the course site.
2. Reproduce the environment and data (§4) and run `python -m pytest checks` before changing anything.
3. Work only on a stage the student has explicitly approved; stop when it is done.
4. **The student handles all git staging, commits and pushes.** Do not run `git add`, `commit` or `push`.
5. Never fabricate results, counts, traces or AI-log entries. Report failures as they happened. Keep the docs in sync at the end of each stage.
