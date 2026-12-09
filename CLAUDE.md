# CLAUDE.md — Instructions for Claude Code sessions

Academic project (Foundations of Data Science, Final Project Option A): a Streamlit app that routes BANKING77 enquiries (12 categories), calibrates confidence, clusters messages, and runs a bounded LLM analysis agent.

## Before making any change
1. Read, in this order: `docs/HANDOFF.md` (orientation), `PROJECT_STATUS.md` (current stage, decisions, verification, next steps), `SPEC.md` (requirements with IDs; §23 decisions, §24/§24a open items), `ROADMAP.md` (stage plan and the G-FREEZE gate), and the relevant `checks/` files. Read the course PDF if it is present locally (it is git-ignored).
2. Confirm which stage the student has **explicitly approved** in the current conversation. If none, do not start one: summarise status and ask.
3. The original PDF `FoDS_Final_Project_A_Agentic_Programming.pdf` is the single source of truth. If SPEC.md conflicts with the PDF, follow the PDF and fix SPEC.md. Never simplify, omit or silently modify an academic requirement; record open questions as `AMB-*` in SPEC.md and ask the user.

## Working rules
- **One approved stage at a time.** Every development stage requires the student's explicit approval before it starts. Work only on that stage; when it is complete, update the docs and **stop**. Do not start the next stage.
- **Tests throughout.** Write checks in `checks/` alongside the code and run `.venv/bin/python -m pytest checks` before reporting completion. Report failures faithfully.
- **Never fabricate** experimental results, metrics, counts, traces, AI-log entries or verification outcomes. Numbers in the PDF are illustrations, not results. If something was not run, say so.
- **Prevent data leakage.** Fit vectorisers, models, PCA and clustering on the fit subset only; choose C on selection; fit T and the review threshold on calibration; the official test set is first scored at the Freeze Gate (ROADMAP.md), after categories, models, C, T, threshold and clustering default are frozen. Later reruns are only to verify reproducibility, with an unchanged frozen hash (DEC-24). Never choose anything from test results. Agent tools must reject test retrieval.
- **Reproducibility.** Use seeds from `config.json` (split 42, bootstrap 42, shuffle 42, clustering 0/1/2). Pin package versions in `requirements.txt`. Record the encoder name and revision. Training happens in `train_evaluate.py`; the app only loads saved artifacts.
- **Keep documentation synchronized** with the implementation: update `PROJECT_STATUS.md` every session; add new decisions as `DEC-*` and resolve `AMB-*` in `SPEC.md`; keep `README.md` truthful (never claim an unimplemented feature works); log genuine AI interactions in `ai_log.md`.
- **Test-set access.** Before G-FREEZE, `test.csv` may be opened only for structure/row-count checks, the 12-category filter and counts — never read messages or label distributions. Agent tools reject test access at the data-access layer before opening any test artifact (DEC-26). Test duplicate auditing happens only at G-FREEZE and is report-only (DEC-19). Frozen reruns are for reproducibility only (DEC-24).
- **Undefined stays undefined.** Review error with `N_t = 0` and empty reliability-bin statistics are NaN / empty CSV cell / `null`, never 0 (DEC-25). Temperature fitting must check convergence and boundary solutions (DEC-10).
- **Portability.** No hard-coded absolute paths; use `pathlib` relative to the repository root or relative paths in `config.json`; store repository-relative paths in outputs; explicit UTF-8; code must run on macOS, Linux and Windows (DEC-27).
- **AI log honesty.** Corrected/rejected suggestions in `ai_log.md` must be substantive technical corrections that actually happened; do not count process or tooling preferences (for example, the declined GitHub automation).
- **Secrets.** Never commit API keys or credentials. Real values live in `.env` (git-ignored); `.env.example` holds variable names only.
- **Git: the student handles all staging, commits and pushes manually.** Never run `git add`, `git commit`, `git push`, tag, or create branches/PRs. Read-only git commands (`status`, `log`, `diff`, `fetch`) are fine. When work is ready, list the files for the student to review.
- **Frozen data.** `data/intents.json` (12 categories, order), `config.json` `inputs`, and `data/processed/` (split, `assignment_sha256 = d8372da2…68a4`) are frozen. Do not change them without the student's explicit approval and a documented reason. `config.json` `determined` is where later stages write learned settings.
- **Environment.** Use the project interpreter `.venv/bin/python` (Python 3.11.5). The system `python3` on the original machine is 3.14 — do not use it. Install new dependencies only when a stage needs them, pin them, and record them in `requirements.txt`.

## Layout (create new files only when their stage needs them)
`app.py` + `views/` (screens; the agent screen is `views/assistant.py`; `app_guide.py` holds the post-evaluation help texts, legend and mistake filters — never put UI helpers in `app_data.py`, whose bytes are part of the Stage 7 agent fingerprint) · `data.py` / `models.py` (data, representations, classifiers, temperature, clustering) · `train_evaluate.py` (training, selection, frozen evaluation, saving) · `tools.py` (agent tools, schemas, registry, validation) · `agent.py` / `llm_client.py` (bounded controller, provider adapter, traces) · `agent_evaluation.py` (Stage 7 test set, campaign runner, quota guard, evaluation and the documented corrections C1/C2/C3; records in `results/agent_evaluation/`) · `checks/` (pytest) · `data/` · `models/` · `results/` · `prompts/` · `docs/`.

## Commands
```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python data.py download                         # raw BANKING77 (git-ignored), checksum-verified
.venv/bin/python data.py prepare --config config.json     # reproduces data/processed/ byte-identically
.venv/bin/python train_evaluate.py --config config.json   # after G-FREEZE: verifies the freeze and reproduces results (never trains)
.venv/bin/python -m pytest checks
.venv/bin/streamlit run app.py                            # five screens; the agent needs GEMINI_API_KEY in .env
.venv/bin/python agent_evaluation.py status               # Stage 7 campaign: recorded / remaining executions, today's requests (offline)
.venv/bin/python agent_evaluation.py evaluate             # offline re-scoring: original, C1, C1 + C2, C1 + C2 + C3 (never re-runs an execution)
.venv/bin/python agent_evaluation.py compare-manual       # offline AT-06 preliminary comparison (manual vs recorded executions)
.venv/bin/python agent_evaluation.py final-analysis       # offline final Stage 7 results (final_*.csv/json; see docs/stage7_final_evaluation.md)
```
Live campaign sessions (`agent_evaluation.py run --already-used-today N …`) need the student's explicit approval and the AI Studio "used today" figure; never repeat a recorded execution.
