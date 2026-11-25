# PROJECT_STATUS.md

_Last updated: 2026-11-25 (pre-Stage-2 test cleanup complete)_

## Current stage
**Stage 1 — Dataset Preparation: complete (1A approved; 1B awaiting the student's review).**
Stage 2 (classification models) has **not** started and requires explicit approval. No models, embeddings, PCA, clustering or test evaluation exist.

Git: the student handles all staging, commits and pushes. Last commit seen: `a1a2c03` (Stage 1 committed by the student); the pre-Stage-2 cleanup changes (`checks/test_environment.py`, `checks/test_split.py`, docs) are uncommitted. Remote `origin` = `https://github.com/aloncaspi6/IntelligentEnquiryRouting.git`.

## Completed tasks
- **Stage 0** (approved): environment, git/remote, core docs, environment checks.
- **Stage 1A** (approved): pinned, checksum-verified BANKING77 download (`data.py download/verify`), training-only exploration (`results/stage1a/`), category proposal (`docs/stage1a_category_proposal.md`).
- **Stage 1B:**
  - `data/intents.json`: 12 categories **frozen 2026-11-25** (student approved the recommended set without substitutions), explicit order, display names, definitions.
  - `config.json`: `inputs` (paths, dataset pin, category order, duplicate rules, split, seeds, PDF-fixed grids/settings, encoder name/revision) and an **empty** `determined` section.
  - `data.py prepare`: conflict detection on all 77 labels → filter → grouped stratified split (DEC-18) → `data/processed/` (subsets, impact table, counts, manifest).
  - `prepare_test` implemented separately; **not run on real data** (deferred to G-FREEZE, DEC-30).
  - `checks/test_split.py`; `raw_manifest.json` now byte-stable on re-download.

## Frozen categories (order = probability index)
0 `card_arrival` (Card delivery) · 1 `card_delivery_estimate` · 2 `activate_my_card` · 3 `card_linking` · 4 `card_not_working` · 5 `declined_card_payment` · 6 `card_payment_not_recognised` · 7 `compromised_card` · 8 `lost_or_stolen_card` · 9 `pin_blocked` · 10 `change_pin` · 11 `card_about_to_expire`.
Rationale (student): a coherent support domain with enough examples and meaningful classification, calibration, clustering and error-analysis opportunities. Expected confusions are **hypotheses only**.

## Development split (actual; seed 42; `data/processed/split_counts.csv`)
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

Per-category shares: fit 69.64–70.73%, selection 14.63–15.50%, calibration 14.63–15.18%. Every count equals its largest-remainder target (0 messages of boundary deviation). The deviations from exactly 70/15/15 are rounding only: the largest per category is lost_or_stolen_card fit (+0.73 percentage points, 58 vs 57.4).

**Duplicates:** 3 same-label pairs among the selected categories, each kept within one subset: `g-train-01246` (card_not_working) → fit; `g-train-01710` (pin_blocked) → calibration; `g-train-06910` (change_pin) → calibration. **Conflict exclusions: 0** (cross-category 0, within-selection 0); usable = 1,530 = expected.
**Reproducibility:** `assignment_sha256 = d8372da22aa22a7fa54645701eef7049b63f4575106dc2f2511be8007cb568a4`.

## Pending tasks
- **Student:** review and commit the pre-Stage-2 test cleanup.
- **Student (optional):** fill in the "Decision" notes in `ai_log.md` #3 and #5.
- AI-log requirement: 2 design, 2 implementation and 2 checking/debugging entries logged; corrected suggestions #2 and #6, both student corrections of AI output. The student should confirm the categorisation before submission.
- **G-FREEZE** (later): `prepare_test` on real data, per-category test counts (DATA-19), test duplicate audits (DEC-19).

## Technical decisions (details in SPEC.md §23)
| ID | Decision | Status |
|---|---|---|
| DEC-01, 05, 06 | Streamlit; Plotly/joblib/CSV/JSON; seeds in `config.json` | Fixed |
| DEC-02 / 17 | Python 3.11.5, exact pins kept while checks pass | Approved |
| DEC-03 | Duplicate key: lower-case + trim + collapse whitespace; punctuation kept | Approved, implemented |
| DEC-04 / 23 | LLM provider and agent decisions deferred to Stage 6 | Approved |
| DEC-07 | Ties → smaller C; between methods → TF-IDF | Approved (Stage 2) |
| DEC-08, 09, 11, 12 | Clipping; P/R/F1 zero-division = 0; inclusive thresholds; `row_type` | Proposed (Stages 2–3) |
| DEC-10 | T optimiser bounded on log T; convergence + boundary checks mandatory | Checks approved; bounds proposed |
| DEC-13 | Data paths confirmed; `models/`, `results/`, `prompts/` proposed | Partly confirmed |
| DEC-14 | Conflicts over all 77 categories | Implemented (0 conflicts) |
| DEC-15 | Course PDF never committed | Approved |
| DEC-16 / 24 | G-FREEZE; reruns only for reproducibility | Approved |
| DEC-18 | Grouped + stratified split by message count, seed 42 (permute-and-cut) | Implemented |
| DEC-19 / 30 | Test unchanged except filter; test prep, test counts and duplicate audits at G-FREEZE | Approved / implemented as deferral |
| DEC-20 | Commit processed data/small models/results after licence/size checks | Approved |
| DEC-21 | `config.json` `inputs` / `determined` | Implemented |
| DEC-22 | TF-IDF (1,2) + multinomial L2 LR; C grid only | Approved (Stage 2) |
| DEC-25, 26, 27 | Undefined ≠ 0; data-layer test rejection; portability | Approved |
| DEC-28, 29, 31 | Pinned source + checksums; source IDs; Stage 1B output formats | Implemented |

## Known issues / risks
- System `python3` is 3.14.3; always use `.venv/bin/python` (3.11.5).
- Small classes: lost_or_stolen_card has 12 selection/12 calibration messages, compromised_card 13/13, so per-category scores on those subsets will be noisy.
- Bit-identical split reproduction depends on the pinned numpy/pandas versions (recorded in `split_manifest.json`).
- The environment check accepts any virtual environment (`sys.prefix != sys.base_prefix`); it does not accept a conda environment that isn't a venv, or a system interpreter. `<repo>/.venv` stays the recommended location (VS Code settings).
- `data/processed/*.csv` and `results/stage1a/` contain BANKING77 text (CC-BY-4.0; attribution in README). Total size ≈ 230 KB on disk.
- Remaining ambiguities: AMB-06, AMB-07, AMB-10, AMB-11, AMB-19; AMB-12/13/14/18 (Stage 6); AMB-15 (provider).

## Verification results
### Stage 0 / 1A (2026-11-25)
Environment checks passed; download integrity verified (git blob SHA-1 + SHA-256); exploration: 4 duplicate groups, 0 conflicts; the first download failed on TLS and was fixed with certifi (ai_log #4).

### Stage 1B (2026-11-25)
| Check | Command | Result |
|---|---|---|
| Preparation | `python data.py prepare --config config.json` | 1,530 rows; fit 1,071 / selection 230 / calibration 229; 0 conflicts excluded |
| First split algorithm | inspection of `split_manifest.json` | all 3 duplicate pairs placed in fit (deterministic artefact); algorithm replaced (ai_log #5) |
| Reproducibility | 3 runs (one from `/tmp`), SHA-256 of all outputs | identical |
| Fresh clone | copy of git-included files → `download` + `prepare` | `data/processed/` byte-identical; 62/63 checks passed (venv-location check failed only because the copy used the main repo's venv) |
| Manifest stability | `python data.py download` re-run | `retrieved_utc` kept (`2026-11-25T12:08:18Z`) |
| Check suite | `python -m pytest checks -q` | **63 passed** |
| Dependencies | `python -m pip check` | no broken requirements |
| Test separation | `test_prepare_is_reproducible_and_never_opens_test` | `test.csv` never read by `prepare`; no `data/processed/test.csv` |

### Pre-Stage-2 test cleanup (2026-11-25)
| Check | Result |
|---|---|
| `python -m pytest checks -q` | **63 passed** |
| `python -m pip check` | no broken requirements |
| SHA-256 of `data/processed/*`, `data/intents.json`, `config.json`, `data/raw_manifest.json`, `results/stage1a/*` before vs after | identical: no Stage 1 artifact changed |
| Config test on a temp config with a populated `determined` (`route_model_id`, `temperature`, `review_rule`) | passes |
| Config test on a temp config with `inputs.split.seed = 7` | fails (as intended) |
| Separation test on a temp processed dir containing a valid `test.csv` (test rows only) | passes |
| Separation test with a `test.csv` that contains a development `train-` ID | fails (as intended) |
| Fresh-clone copy (git-included files + raw data), main repo venv | 63 passed (previously 62/63) |

## Stage 1 completion criteria (ROADMAP)
- Categories approved and frozen before any model saw data: **met** (2026-11-25; no models exist).
- Development counts recorded: **met** (table above). Test counts: deferred to G-FREEZE (DEC-30, user instruction).
- Checks pass: **met** (63/63).

## Next steps
1. Student reviews and commits the test cleanup.
2. On approval, **Stage 2**: baseline, TF-IDF + LR and MiniLM + LR on `fit`; C grid on `selection`; choose the Route classifier (DEC-07, DEC-08, DEC-22); record in `config.json` `determined`.
