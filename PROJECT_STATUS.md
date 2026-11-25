# PROJECT_STATUS.md

_Last updated: 2026-11-25 (end of the Stage 2 development session; session handoff)_

## Current stage
- **Completed, reviewed, approved, committed and pushed:** Stage 0, Stage 1 (1A + 1B), the pre-Stage-2 test cleanup, Stage 2 (classification models), and the pre-Stage-3 cleanup (stage-independent temperature checks; overwrite protection DEC-34).
- Stage 2 and the pre-Stage-3 cleanup were independently reviewed by ChatGPT through the GitHub repository before the student approved them (see the review record below).
- **Next stage: Stage 3 — Calibration and Evaluation. NOT started.** It requires the student's explicit approval. DEC-09, DEC-10 (bounds), DEC-11 and DEC-12 must be confirmed by the student first.
- Not yet done:
  - no temperature calibration or review threshold
  - no evaluation outputs (`metrics.csv`, `predictions.csv`, `calibration.csv`)
  - no PCA or clustering
  - no official test preparation or evaluation
  - no application UI
  - no LLM agent
  - calibration-subset embeddings and logits have not been computed

## Repository status
- Remote: `origin` = `https://github.com/aloncaspi6/IntelligentEnquiryRouting.git` (private).
- Branch `main`: latest commit HEAD = `76e054785f48d967aab1c1f62895013c65c1db0e` ("stage 2 fix" = pre-Stage-3 cleanup), identical to `origin/main` (checked after `git fetch` at the session handoff). The working tree was clean before this handoff's documentation edits.
- History (all commits and pushes made by the student):

  | Commit | Message | Content |
  |---|---|---|
  | `2732133` | first | Stage 0 |
  | `a1a2c03` | - | Stage 1 (1A + 1B) |
  | `cd7a48c` | -- | pre-Stage-2 test cleanup |
  | `79f753a` | --- | first session handoff documentation |
  | `3e01aa4` | stage 2 | Stage 2: classifiers, selection, saved models |
  | `76e0547` | stage 2 fix | pre-Stage-3 cleanup: temperature checks, DEC-34 overwrite protection |

- This handoff's documentation edits are uncommitted (only `.md` files; no code, data or model changes).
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
| DEC-09, 11, 12 | P/R/F1 zero-division = 0; inclusive thresholds; `row_type` | **Proposed — confirm in Stage 3** |
| DEC-10 | T optimiser on log T; convergence + boundary checks mandatory | Checks approved; bounds proposed |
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
| DEC-34 | Overwrite protection for canonical Stage 2 artifacts/config after downstream decisions or G-FREEZE | Implemented (pre-Stage-3 cleanup) |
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
- **Stage 2:** `predictions.csv` and per-message selection predictions are not saved yet (Stage 3 deliverable).
- **Deferred review finding (G-FREEZE):** the independent ChatGPT review noted that three test helpers copy the canonical `config.json` and then call `write_determined` on the copy: `test_write_determined_preserves_inputs_bytes`, the `fresh_run` fixture and `_protected_root` (all in `checks/test_models.py`). Once G-FREEZE writes `determined.freeze` into the canonical config, `write_determined` will reject those copies with `OverwriteError`, and the tests will fail. This is deliberately **deferred to the G-FREEZE implementation**. The fix belongs there: for example, build the temporary config from `inputs` plus a non-frozen `determined`, or strip `freeze` from the copy before rewriting it.
- **DEC-34 limits:** the protection is enforced inside `train_evaluate.py`. It does not stop manual edits, `joblib.dump` calls from other code, or git operations, and the files are not made read-only. It detects downstream state from `config.json` `determined`, so Stage 3/4/G-FREEZE must record their decisions there (any non-Stage-2 key counts) for the protection to apply. The `freeze` key name is fixed now; G-FREEZE must use it.
- Open ambiguities: AMB-06, AMB-07, AMB-10, AMB-11, AMB-19 (later stages); AMB-12/13/14/18 (Stage 6); AMB-15 (provider). See SPEC.md §24a.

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

## Next steps (Stage 3 — not started; needs the student's explicit approval)
0. Start a session by reading `CLAUDE.md`, `docs/HANDOFF.md`, this file, `SPEC.md` §23–§24a and `ROADMAP.md`, then run `.venv/bin/python -m pytest checks` (expect 109 passed).
1. The student confirms (or changes) the still-proposed DEC-09 (P/R/F1 zero division = 0), DEC-10 bounds (`u ∈ [log 0.05, log 20]`), DEC-11 (inclusive `p ≥ t`, `N_t ≥ 20`, `error ≤ 0.05`) and DEC-12 (`calibration.csv` `row_type`), and explicitly approves Stage 3.
2. Compute the Route classifier's (`minilm_lr_C10`) logits on the calibration subset with its coefficients fixed; fit T on log T and check convergence and boundaries (DEC-10).
3. Choose the review threshold on calibration (RULE-*), including the review-every-enquiry path.
4. Implement the evaluation functions and run them on fit, selection and calibration only; write `metrics.csv`, `predictions.csv` and `calibration.csv` for the development subsets.
5. Record T and the review rule in `config.json` `determined` (for example a `calibration` key and/or `classification.route_classifier.temperature`) without changing the Stage 2-owned entries. The temperature checks and DEC-34 depend on this.
6. **Do not** score the official test set (G-FREEZE comes after Stage 4). The G-FREEZE fixture adjustment (Known issues) is deferred until then.
