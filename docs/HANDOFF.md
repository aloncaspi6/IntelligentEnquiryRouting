# HANDOFF — Intelligent Enquiry Routing

_Snapshot: 2026-11-25, end of the Stage 2 development session. Repository HEAD `76e0547` ("stage 2 fix") = `origin/main`. Stages 0–2 and both cleanups are completed, independently reviewed (ChatGPT via GitHub), approved, committed and pushed. **Next: Stage 3, not started.**_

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

Existing so far: `data.py`, `models.py`, `train_evaluate.py` (Stage 2 only) and `checks/`.

## 2. Current implementation status
| Done | Not done |
|---|---|
| Stage 0: environment, docs, checks (approved, committed) | **No temperature calibration, review threshold or evaluation outputs** (Stage 3) |
| Stage 1A/1B: pinned download, exploration, frozen categories, grouped stratified split (approved, committed) | **No PCA or clustering** (Stage 4) |
| Pre-Stage-2 test cleanup (approved, committed) | **No official test preparation or evaluation.** `test.csv` was checked only for structure and total row count |
| **Stage 2: classifiers and selection** (reviewed, approved, committed `3e01aa4`); **pre-Stage-3 cleanup**: stage-independent temperature checks and overwrite protection DEC-34 (reviewed, approved, committed `76e0547`) | No `app.py`, `tools.py`, `agent.py`, `llm_client.py`, prompts or agent tests |

Review: the student approved every completed stage. Before approving, the student had ChatGPT independently review the GitHub repository: Stages 0–1 and the pre-Stage-2 cleanup (including checking all 1,530 development messages against the original `train.csv`), then Stage 2 (which produced the two pre-Stage-3 cleanup items), then the cleanup itself. The review's prompts and full findings are not stored in the repository; only the student-reported outcomes are recorded (`ai_log.md`, "Roles and review record").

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
- **`config.json`:** `inputs` holds the fixed settings (paths, dataset pin, category order, split, seeds, C grid, TF-IDF n-grams, encoder name and revision `1110a243…`, threshold grid, bins, bootstrap, clustering grid). `determined.classification` holds the Stage 2 decisions (selected C, retained models with hashes, Route method, effective settings). `train_evaluate.py` rewrites only `determined` and keeps the `inputs` text byte-for-byte.

## 4. Reproducibility (fresh clone)
```bash
git clone https://github.com/aloncaspi6/IntelligentEnquiryRouting.git && cd IntelligentEnquiryRouting
python3.11 -m venv .venv && source .venv/bin/activate      # Windows: py -3.11 -m venv .venv; .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python data.py download                                    # raw files -> data/raw/ (git-ignored), checksums verified
python data.py prepare --config config.json                # data/processed/ reproduced byte-identically
python train_evaluate.py --config config.json --stage 2    # Stage 2 models/results (byte-identical on the reference platform)
python -m pytest checks                                    # 109 checks pass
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
| `models.py` | Baseline, TF-IDF + LR, frozen MiniLM + LR, stable log-loss, DEC-07 selection, model IDs |
| `train_evaluate.py` | `--stage 2`: fit-only training, selection scoring, saving, `determined` update; `load_model` (hash- and order-checked) |
| `models/` | `baseline_freq.joblib`, `tfidf_lr.joblib`, `minilm_lr.joblib`, `model_registry.json` |
| `results/selection_scores.csv`, `results/baseline_selection_score.csv` | Stage 2 scores |
| `config.json` | `inputs` (fixed) / `determined` (learned, empty) |
| `data/intents.json` | Frozen categories, names, definitions, order |
| `data/processed/` | `fit/selection/calibration.csv`, `split_manifest.json`, `split_counts.csv`, `exclusion_impact.csv`, `excluded_conflicts.csv` |
| `data/raw_manifest.json` | Source, licence, attribution, checksums |
| `results/stage1a/` | Training-only exploration outputs |
| `docs/stage1a_category_proposal.md` | Category evidence and the approved choice |
| `checks/` | `test_environment.py`, `test_data.py`, `test_split.py`, `test_models.py`, `conftest.py` |

## 6. Testing status
- 109 checks pass and `pip check` is clean (pre-Stage-3 cleanup verification, 2026-11-25).
- Coverage:
  - environment: Python 3.11, any venv, pins
  - download integrity and tamper rejection
  - exact text preservation and stable IDs
  - normalisation, conflicts (cross-category and within-selection), duplicate isolation
  - category membership and order, `config.json` structure
  - stratification, coverage, seed reproducibility
  - dev/test separation, including a spy check that `prepare` never opens `test.csv`
  - Stage 2: probability validity and order, baseline proportions, fit-only TF-IDF, frozen 384-d unit-norm encoder, hand-calculated and stable log-loss, clipping, selection and tie rules, convergence, reload parity, byte-identical rerun, no calibration/test access (isolated-root run with an `open` spy), unchanged Stage 1 artifacts and `config.json` inputs

## 7. Known limitations
- Small classes: `lost_or_stolen_card` has 12 messages in each of selection and calibration, `compromised_card` 13, so per-category scores there will be noisy.
- Some label ambiguity exists in the recorded data.
- The environment check rejects non-venv interpreters.
- Python.org macOS builds need certifi for HTTPS (already handled).
- **Deferred review finding (G-FREEZE):** the independent ChatGPT review noted that three test helpers copy the canonical `config.json` and then call `write_determined` on the copy: `test_write_determined_preserves_inputs_bytes`, the `fresh_run` fixture and `_protected_root` (all in `checks/test_models.py`). Once G-FREEZE writes `determined.freeze` into the canonical config, `write_determined` will reject those copies with `OverwriteError`, and the tests will fail. This is deliberately **deferred to the G-FREEZE implementation**. The fix belongs there: for example, build the temporary config from `inputs` plus a non-frozen `determined`, or strip `freeze` from the copy before rewriting it.
- **Overwrite protection (DEC-34):** once `config.json` `determined` holds any non-Stage-2 key, a non-null Route temperature, or `freeze`, `run_stage2` refuses to write the canonical `models/`, `results/` or `config.json`, before touching anything. Reproducibility runs use separate output folders with `update_config=False`. **Stage 3 must record its decisions in `determined`** (e.g. a `calibration` key and/or `classification.route_classifier.temperature`), and G-FREEZE must use the key `freeze`. Temperature checks accept `None` before calibration and require a finite value > 0 afterwards.
- Stage 2: selected C at the top of the grid for both methods; encoder loading contacts the Hugging Face Hub even when cached; MiniLM embeddings vary by about 1e-7 with batch composition (DEC-33).
- Open decisions: SPEC §24a (proposed DEC-09..13; AMB-06/07/10/11/19; agent AMBs; LLM provider).

## 8. Data-leakage restrictions (non-negotiable)
- **fit**: the only subset used to fit vectorisers, LR, baseline frequencies, PCA and clustering.
- **selection**: only to choose C per method and the Route classifier.
- **calibration**: only to fit T and choose the review threshold.
- **Official test**: not scored, read or inspected until **G-FREEZE**, after categories, C, Route model, T, threshold and clustering default are frozen and their hash is recorded. Reruns afterwards are only to verify reproducibility (DEC-24); no decision may change because of test results. Test duplicate audits happen at G-FREEZE and are report-only (DEC-19).
- **Agent tools** reject test access in the data-access layer, before any file opens (DEC-26).
- **Undefined statistics** stay undefined, never 0 (DEC-25).

## 9. Next steps: Stage 3 (not started; needs the student's explicit approval)
1. Get the student's **explicit approval** to start Stage 3. Until then, only summarise the status.
2. The student must confirm the still-proposed DEC-09 (P/R/F1 zero division = 0), DEC-10 bounds (`u ∈ [log 0.05, log 20]`), DEC-11 (inclusive comparisons) and DEC-12 (`row_type`).
3. Load the Route classifier with `train_evaluate.load_model(models_dir, "minilm", order)`. Compute calibration logits with coefficients fixed, fit T over `u = log T`, and check convergence and boundaries (DEC-10). Save T in `determined` without modifying the Stage 2 entries (`_stage2_view` must stay unchanged; the checks enforce this).
4. Choose the review threshold on calibration (RULE-*), including review-every-enquiry.
5. Evaluate the four models on fit, selection and calibration only; write `metrics.csv`, `predictions.csv` and `calibration.csv` (DEC-25: undefined ≠ 0).
6. **Do not** open or score the official test set; G-FREEZE comes after Stage 4. The G-FREEZE fixture adjustment (§7) is part of the G-FREEZE work, not Stage 3.

## 10. Instructions for a new developer or AI session
1. Read `CLAUDE.md`, then this file, `PROJECT_STATUS.md`, `SPEC.md` (especially §23–§24a) and `ROADMAP.md`. Get the course PDF from the student or the course site.
2. Reproduce the environment and data (§4) and run `python -m pytest checks` before changing anything.
3. Work only on a stage the student has explicitly approved; stop when it is done.
4. **The student handles all git staging, commits and pushes.** Do not run `git add`, `commit` or `push`.
5. Never fabricate results, counts, traces or AI-log entries. Report failures as they happened. Keep the docs in sync at the end of each stage.
