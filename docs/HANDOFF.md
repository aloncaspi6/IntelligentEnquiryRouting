# HANDOFF — Intelligent Enquiry Routing

_Snapshot: 2026-11-25, end of the first development session. Repository HEAD `cd7a48c` (= `origin/main`)._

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

Only `data.py` and `checks/` exist so far.

## 2. Current implementation status
| Done (reviewed, approved, committed) | Not done |
|---|---|
| Stage 0: environment, docs, checks | **No classifiers trained** |
| Stage 1A: pinned, checksum-verified download; training-only exploration; category proposal | **No embeddings generated for the project dataset.** Stage 0 encoded one toy sentence only, to smoke-test the library |
| Stage 1B: frozen categories, `config.json`, grouped stratified split | **No temperature calibration, review threshold, PCA or clustering** |
| Pre-Stage-2 test cleanup | **No official test preparation or evaluation.** `test.csv` was checked only for structure and total row count |
| | No `train_evaluate.py`, `models.py`, `app.py`, `tools.py`, `agent.py`, `llm_client.py`, prompts or agent tests |

Review: the student approved every completed stage. The student reports an independent ChatGPT review through GitHub, including checking all 1,530 development messages against the original `train.csv` (see `ai_log.md`, "Roles and review record").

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
- **`config.json`:** `inputs` holds the fixed settings (paths, dataset pin, category order, split, seeds, C grid, TF-IDF n-grams, encoder name and revision `1110a243…`, threshold grid, bins, bootstrap, clustering grid). `determined` is **empty**; later stages write learned settings there.

## 4. Reproducibility (fresh clone)
```bash
git clone https://github.com/aloncaspi6/IntelligentEnquiryRouting.git && cd IntelligentEnquiryRouting
python3.11 -m venv .venv && source .venv/bin/activate      # Windows: py -3.11 -m venv .venv; .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python data.py download                                    # raw files -> data/raw/ (git-ignored), checksums verified
python data.py prepare --config config.json                # data/processed/ reproduced byte-identically
python -m pytest checks                                    # 63 checks pass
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
| `config.json` | `inputs` (fixed) / `determined` (learned, empty) |
| `data/intents.json` | Frozen categories, names, definitions, order |
| `data/processed/` | `fit/selection/calibration.csv`, `split_manifest.json`, `split_counts.csv`, `exclusion_impact.csv`, `excluded_conflicts.csv` |
| `data/raw_manifest.json` | Source, licence, attribution, checksums |
| `results/stage1a/` | Training-only exploration outputs |
| `docs/stage1a_category_proposal.md` | Category evidence and the approved choice |
| `checks/` | `test_environment.py`, `test_data.py`, `test_split.py`, `conftest.py` |

## 6. Testing status
- 63 checks pass and `pip check` is clean (handoff verification, 2026-11-25).
- Coverage:
  - environment: Python 3.11, any venv, pins
  - download integrity and tamper rejection
  - exact text preservation and stable IDs
  - normalisation, conflicts (cross-category and within-selection), duplicate isolation
  - category membership and order, `config.json` structure
  - stratification, coverage, seed reproducibility
  - dev/test separation, including a spy check that `prepare` never opens `test.csv`

## 7. Known limitations
- Small classes: `lost_or_stolen_card` has 12 messages in each of selection and calibration, `compromised_card` 13, so per-category scores there will be noisy.
- Some label ambiguity exists in the recorded data.
- The environment check rejects non-venv interpreters.
- Python.org macOS builds need certifi for HTTPS (already handled).
- Open decisions: SPEC §24a (proposed DEC-08..13; AMB-06/07/10/11/19; agent AMBs; LLM provider).

## 8. Data-leakage restrictions (non-negotiable)
- **fit**: the only subset used to fit vectorisers, LR, baseline frequencies, PCA and clustering.
- **selection**: only to choose C per method and the Route classifier.
- **calibration**: only to fit T and choose the review threshold.
- **Official test**: not scored, read or inspected until **G-FREEZE**, after categories, C, Route model, T, threshold and clustering default are frozen and their hash is recorded. Reruns afterwards are only to verify reproducibility (DEC-24); no decision may change because of test results. Test duplicate audits happen at G-FREEZE and are report-only (DEC-19).
- **Agent tools** reject test access in the data-access layer, before any file opens (DEC-26).
- **Undefined statistics** stay undefined, never 0 (DEC-25).

## 9. Exact next steps for Stage 2 (not started; needs the student's explicit approval)
1. Create `models.py` and the training part of `train_evaluate.py --config config.json`. Read paths and settings from `config.json` `inputs`; use no absolute paths.
2. Load `data/processed/fit.csv` and `selection.csv` only. Use the category order from `data/intents.json`.
3. **Baseline:** fit-subset category proportions, returned for every message.
4. **TF-IDF:** `TfidfVectorizer(ngram_range=(1,2))` fitted on fit text; multinomial L2 `LogisticRegression` for C ∈ {0.1, 1, 10} (DEC-22). Check convergence.
5. **Encoder:** `SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2", revision=<config>)`, `normalize_embeddings=True`, weights frozen; same LR grid.
6. Score the 6 versions by **selection mean log-loss**, using stable log-softmax and documented clipping (DEC-08, to be confirmed). Keep the best C per method; choose the Route classifier; break ties with DEC-07 (smaller C; TF-IDF between methods).
7. Save the baseline and both retained models in `models/`, the six scores in `results/selection_scores.csv`, and write the chosen method, C and model IDs to `config.json` `determined`. Define model IDs and descriptions (MOD-01/02).
8. Tests:
   - valid 12-probability vectors in the frozen order
   - baseline equals fit proportions
   - vocabulary learned from fit only
   - 384-dim unit-norm embeddings
   - hand-computed log-loss (0.80 → 0.223, 0.20 → 1.609)
   - tie-break rule
   - saved models reload with identical predictions
   - no calibration or test data used
9. **Do not** fit T, choose thresholds, cluster, open test data, or start Stage 3.

## 10. Instructions for a new developer or AI session
1. Read `CLAUDE.md`, then this file, `PROJECT_STATUS.md`, `SPEC.md` (especially §23–§24a) and `ROADMAP.md`. Get the course PDF from the student or the course site.
2. Reproduce the environment and data (§4) and run `python -m pytest checks` before changing anything.
3. Work only on a stage the student has explicitly approved; stop when it is done.
4. **The student handles all git staging, commits and pushes.** Do not run `git add`, `commit` or `push`.
5. Never fabricate results, counts, traces or AI-log entries. Report failures as they happened. Keep the docs in sync at the end of each stage.
