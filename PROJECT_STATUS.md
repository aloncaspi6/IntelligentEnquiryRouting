# PROJECT_STATUS.md

_Last updated: 2026-11-25 (Stage 0 decisions finalised; remote connected)_

## Current stage
**Stage 0 — Project Setup and Planning: complete.** Remote `origin` connected; the **initial commit and push are to be performed manually by the user** (the user withdrew the earlier authorisation for Claude to commit/push).
Stage 1 — Dataset Preparation has **not** been started and requires explicit approval.

## Completed tasks
- Read all 24 pages of `FoDS_Final_Project_A_Agentic_Programming.pdf` (text extraction + visual check of figure pages 2 and 12).
- Created `.venv` with Python 3.11.5; installed and pinned dependencies in `requirements.txt`.
- Initialised git repository (branch `main`, **no commits**).
- Created `.gitignore`, `.env.example` (no credentials), `.vscode/settings.json` (project interpreter + pytest on `checks/`).
- Wrote `SPEC.md`, `ROADMAP.md`, `README.md`, `CLAUDE.md`, `ai_log.md`, this file; added `checks/test_environment.py`.
- Recorded user decisions (2026-11-25): AMB-01 deferred to Stage 1; AMB-03 → DEC-14; AMB-17 → DEC-15; AMB-15 deferred to Stage 6; DEC-16 keep G-FREEZE; DEC-17 keep pinned dependencies while checks pass.
- `.gitignore` extended: course PDF and all other `*.pdf` (except `report.pdf`, `docs/report.pdf`), model-weight files (`*.safetensors`, `*.bin`, `*.pt`, `*.pth`, `*.onnx`).
- README: how collaborators obtain their own copy of the course PDF.
- Remote `origin` → `https://github.com/aloncaspi6/IntelligentEnquiryRouting.git` (private repository created manually by the user).

## Pending tasks
- **User (manual):** set git identity, stage, make the initial commit, push `main`, and verify on GitHub.
- User: complete the "My decisions" notes in `ai_log.md` interactions #1–#2 if desired.
- User approval of the remaining proposed decisions (see "Decisions awaiting approval").
- Stage 1 (on approval): category selection from training data (AMB-01).

## Technical decisions (details in SPEC.md §23)
| ID | Decision | Status |
|---|---|---|
| DEC-01 | Streamlit UI | Fixed |
| DEC-02 | Python 3.11.5 `.venv`, exact pins | Fixed |
| DEC-03 | Duplicate key: lower-case + collapse whitespace | Proposed (Stage 1) |
| DEC-04 | LLM provider deferred; isolated in `llm_client.py` | Fixed (user: defer to Stage 6) |
| DEC-05 | Plotly, joblib, CSV/JSON | Fixed |
| DEC-06 | All seeds in `config.json` | Fixed |
| DEC-07 | Ties → smaller C; between methods → TF-IDF | Proposed (Stage 2) |
| DEC-08 | Log-loss via log-softmax; clip 1e-15 for prob-only inputs | Proposed (Stage 2) |
| DEC-09 | Zero-denominator → 0 | Proposed (Stage 3) |
| DEC-10 | T optimiser: bounded `minimize_scalar` on log T | Proposed (Stage 3) |
| DEC-11 | `p ≥ t`, `N_t ≥ 20`, `error ≤ 0.05` inclusive | Proposed (Stage 3) |
| DEC-12 | `calibration.csv` `row_type` ∈ {bin, threshold} | Proposed (Stage 3) |
| DEC-13 | Paths `data/raw`, `data/processed`, `models`, `results`, … | Proposed (Stage 1) |
| DEC-14 | Conflicting-label duplicates detected over all 77 categories; report per-category effect | **Approved 2026-11-25** |
| DEC-15 | Course PDF never committed; git-ignored; collaborators get own copy | **Approved 2026-11-25** |
| DEC-16 | Keep G-FREEZE gate | **Approved 2026-11-25** |
| DEC-17 | Keep pinned dependencies while compatibility checks pass | **Approved 2026-11-25** |

### Decisions awaiting approval (material first)
1. **AMB-05 split algorithm** — per-category random assignment of duplicate groups (seed 42) targeting 70/15/15 by message count. Affects every downstream number. *Stage 1.*
2. **DEC-03 / AMB-02 duplicate key** — lower-case + trim + collapse whitespace; punctuation kept ("card lost." ≠ "card lost"). *Stage 1.*
3. **AMB-04 test-set duplicates** — leave `test.csv` untouched apart from the 12-category filter; only report within-test and train–test duplicate counts. *Stage 1.*
4. **AMB-16 what gets committed** — processed subsets, small models and results committed; raw CSVs downloaded by script (`data/raw/` is already ignored); encoder weights downloaded from Hugging Face at a pinned revision. *Stage 1/2.*
5. **AMB-08 `config.json` role** — one file, with input keys and a section written by the training script. *Stage 1.*
6. **DEC-07 tie-breaks** — prefer smaller C; between methods prefer TF-IDF. Exact ties are unlikely, but the rule must be documented (p.6). *Stage 2.*
7. **AMB-09 TF-IDF/LR settings** — scikit-learn defaults except `ngram_range=(1,2)`; no extra tuning beyond the C grid. *Stage 2.*
8. **AMB-12, AMB-13, AMB-14, AMB-18 agent interpretations** — `find_examples` filter combinations, what `get_metrics` returns, how "two corrected requests" is counted, trace location. *Stage 6.*
9. Lower impact (documented defaults; confirm or change when the stage arrives): DEC-08 clipping, DEC-09 zero-denominator = 0, DEC-10 optimiser bounds, DEC-11 inclusive comparisons, DEC-12 `row_type`, DEC-13 paths, AMB-06 Data overview excludes test, AMB-07 text length in characters and words, AMB-10 clustering `n_init`/`reg_covar`, AMB-19 Route scores on calibration are in-sample for T.

Leakage control: official test set scored once at **G-FREEZE** (after Stage 4), see ROADMAP.md.

## Known issues / risks
- System `python3` is 3.14.3; always use `.venv/bin/python` (3.11.5). VS Code is configured accordingly.
- Git `user.name` / `user.email` are **not configured** (neither global nor local). The user will set them before committing.
- GitHub CLI (`gh`) is **not installed**. It isn't needed now: the remote uses HTTPS with the macOS keychain credential helper (`osxkeychain`).
- Pinned packages are very recent major versions (pandas 3.x, numpy 2.4, transformers 5.x, sentence-transformers 6.x); API differences from older tutorials are possible.
- MiniLM weights download from the Hugging Face Hub on first use (cached outside the repo).
- `.gitignore` ignores **all** `*.pdf` except `report.pdf` / `docs/report.pdf`; any other PDF meant for the repo needs an explicit `!` exception.
- Open ambiguities remain in SPEC.md §24.

## Verification results
### Stage 0 environment (executed 2026-11-25)
| Check | Command | Result |
|---|---|---|
| Interpreter | `.venv/bin/python --version` | Python 3.11.5, arm64 |
| Dependency consistency | `.venv/bin/python -m pip check` | No broken requirements found |
| Reinstall from pins | `pip install -r requirements.txt --dry-run` | All requirements already satisfied |
| Check suite | `.venv/bin/python -m pytest checks -q` | 15 passed |
| Functional smoke test | TF-IDF(1,2) + LogisticRegression on 4 toy strings | probability rows sum to 1 |
| Torch | `torch.backends.mps.is_available()` | torch 2.15.0, MPS available |
| Encoder | load `all-MiniLM-L6-v2`, encode 1 sentence normalised | shape (1, 384), norm 1.0; HF revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` |
| Streamlit CLI | `streamlit version` | 1.67.0 |
| SPEC coverage | script over SPEC.md tables | all PDF pages 1–24 referenced; no duplicate IDs; every ID prefix present in ROADMAP |

### Repository setup (executed 2026-11-25)
| Check | Command | Result |
|---|---|---|
| gh CLI | `which gh` | not installed |
| Git identity | `git config user.name` / `user.email` | not set |
| Remote | `git remote -v` | `origin https://github.com/aloncaspi6/IntelligentEnquiryRouting.git` (fetch/push) |
| Remote reachable | `git ls-remote origin` | exit 0, no refs (empty repository) |
| Ignore rules | `git check-ignore -v --no-index` on test paths | ignored: `.env`, `.env.local`, `.venv/`, course PDF, `other.pdf`, `__pycache__/`, `.pytest_cache/`, `.cache/`, `huggingface/`, `*.safetensors`, `*.bin`, `*.pt`, `data/raw/`, `.streamlit/secrets.toml`, `*.pem`, `.DS_Store`, `.vscode/launch.json`. Not ignored (intended): `.env.example`, `report.pdf`, `.vscode/settings.json` |
| Would-be staged set | `git add -A --dry-run` (nothing staged) | 11 files: `.env.example`, `.gitignore`, `.vscode/settings.json`, `CLAUDE.md`, `PROJECT_STATUS.md`, `README.md`, `ROADMAP.md`, `SPEC.md`, `ai_log.md`, `checks/test_environment.py`, `requirements.txt` |
| Secret scan | grep for key/token/password patterns and email addresses in those 11 files | no matches |
| Index | `git diff --cached --name-only` | empty (nothing staged, no commits) |

The private visibility of the GitHub repository was **not** verified by Claude (`gh` unavailable); the user reports creating it as private.

## Next steps
1. User: `git config user.name "…"` and `git config user.email "…"` (e.g. the GitHub no-reply address), then `git add -A`, review `git status`, `git commit -m "Initialize project structure and academic requirements"`, `git push -u origin main`.
2. User: confirm the repository shows **Private** on GitHub, then invite teammates (Settings → Collaborators → Add people).
3. User: review the decisions awaiting approval above.
4. On approval, start **Stage 1**: download BANKING77, verify counts, analyse **training** counts/examples, propose 12 categories (incl. `card_arrival`) for approval, apply DEC-14 conflict exclusion with a per-category impact report, and build the seed-42 grouped stratified split with checks.
