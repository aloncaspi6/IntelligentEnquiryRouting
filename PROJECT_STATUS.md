# PROJECT_STATUS.md

_Last updated: 2026-11-25 (end of development session; handoff)_

## Current stage
- **Stages 0 and 1 (1A + 1B) and the pre-Stage-2 test cleanup: completed, reviewed and approved.**
- **Next stage: Stage 2 — Classification Models. NOT started.** It requires explicit approval from the student before any work begins.
- Nothing beyond dataset preparation exists:
  - no classifiers trained
  - no embeddings generated for the project dataset
  - no temperature calibration or review threshold
  - no PCA or clustering
  - no official test preparation or evaluation
  - no application UI
  - no LLM agent

## Repository status
- Remote: `origin` = `https://github.com/aloncaspi6/IntelligentEnquiryRouting.git` (private).
- Branch `main`: HEAD = `cd7a48c7a99f9553db4dcad503fd00395e376970`, identical to `origin/main`.
- At the start of the handoff the working tree was clean. This handoff's documentation edits are uncommitted.
- History: `2732133` (Stage 0), `a1a2c03` (Stage 1), `cd7a48c` (pre-Stage-2 test cleanup). All commits and pushes were made by the student.
- **Git rule:** the student performs all staging, commits and pushes manually. AI sessions must not run `git add`, `commit` or `push`.

## Review and approval record
| Work | Built by | Reviewed / approved |
|---|---|---|
| Stage 0: environment, SPEC/ROADMAP/docs | Claude Code | Student approved; student corrections recorded (ai_log #2) |
| Stage 1A: download, training-only exploration, category proposal | Claude Code | Student approved; selected the recommended set without substitutions |
| Stage 1B: frozen categories, config, grouped stratified split | Claude Code | Student approved |
| Pre-Stage-2 test cleanup | Claude Code, from the student's correction list (ai_log #6) | Student approved |
| Independent review of Stages 0, 1A, 1B and the cleanup | ChatGPT, via the GitHub repository (arranged by the student) | Reported by the student: the review included checking all 1,530 development messages against the original BANKING77 `train.csv`, and the work was approved. The review's prompts and findings are not stored in this repository. |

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
| DEC-07 | Ties → smaller C; between methods → TF-IDF | Approved (apply in Stage 2) |
| DEC-08, 09, 11, 12 | Log-loss clipping; P/R/F1 zero-division = 0; inclusive thresholds; `row_type` | **Proposed — confirm in Stages 2–3** |
| DEC-10 | T optimiser on log T; convergence + boundary checks mandatory | Checks approved; bounds proposed |
| DEC-13 | Data paths confirmed; `models/`, `results/`, `prompts/` proposed | Partly confirmed |
| DEC-14 | Conflicts detected over all 77 categories | Implemented (0 conflicts) |
| DEC-15 | Course PDF never committed | Approved |
| DEC-16 / 24 | G-FREEZE; reruns only to verify reproducibility | Approved |
| DEC-18 | Grouped + stratified split by message count, seed 42 (permute-and-cut) | Implemented |
| DEC-19 / 30 | Test unchanged except filter; test prep, test counts and duplicate audits at G-FREEZE | Approved |
| DEC-20 | Commit processed data/small models/results after licence/size checks | Approved |
| DEC-21 | `config.json` `inputs` / `determined` | Implemented |
| DEC-22 | TF-IDF (1,2) + multinomial L2 LR; C grid only | Approved (apply in Stage 2) |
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
| Handoff (this session) | `python -m pytest checks -q`; `pip check`; Stage 1 artifact SHA-256 | see "Handoff verification" below |

### Handoff verification (2026-11-25)
- `python -m pytest checks -q`: **63 passed**.
- `python -m pip check`: no broken requirements.
- SHA-256 of `data/processed/*`, `data/intents.json`, `config.json`, `data/raw_manifest.json`, `results/stage1a/*`: identical to the Stage 1B values (unchanged).
- `git status`: clean at HEAD `cd7a48c` before the handoff's documentation edits; HEAD = `origin/main`.

## Next steps (Stage 2 — not started; needs approval)
See `docs/HANDOFF.md` §"Exact next steps for Stage 2" and ROADMAP Stage 2. In short:
1. Fit the category-frequency baseline, TF-IDF(1,2)+LR and MiniLM (pinned revision)+LR on `fit` only.
2. Score the six text versions (C ∈ {0.1, 1, 10}) by selection mean log-loss.
3. Choose C per method and the Route classifier (DEC-07).
4. Save models and the six scores; write the results to `config.json` `determined`.
5. **Do not** touch calibration-subset decisions or test data.
