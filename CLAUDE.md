# CLAUDE.md — Instructions for Claude Code sessions

Academic project (Foundations of Data Science, Final Project Option A): a Streamlit app that routes BANKING77 enquiries (12 categories), calibrates confidence, clusters messages, and runs a bounded LLM analysis agent.

## Before making any change
1. Read `PROJECT_STATUS.md` (current stage, decisions, next steps), then `SPEC.md` (requirements with IDs) and `ROADMAP.md` (stage plan and Freeze Gate).
2. The original PDF `FoDS_Final_Project_A_Agentic_Programming.pdf` is the single source of truth. If SPEC.md conflicts with the PDF, follow the PDF and fix SPEC.md. Never simplify, omit or silently modify an academic requirement; record open questions as `AMB-*` in SPEC.md and ask the user.

## Working rules
- **One approved stage at a time.** Work only on the stage the user has approved. When it is complete, update docs and **stop** — do not start the next stage.
- **Tests throughout.** Write checks in `checks/` alongside the code and run `.venv/bin/python -m pytest checks` before reporting completion. Report failures faithfully.
- **Never fabricate** experimental results, metrics, counts, traces, AI-log entries or verification outcomes. Numbers in the PDF are illustrations, not results. If something was not run, say so.
- **Prevent data leakage.** Fit vectorisers, models, PCA and clustering on the fit subset only; choose C on selection; fit T and the review threshold on calibration; the official test set is scored only once at the Freeze Gate (ROADMAP.md), after categories, models, C, T, threshold and clustering default are frozen. Never choose anything from test results. Agent tools must reject test retrieval.
- **Reproducibility.** Use seeds from `config.json` (split 42, bootstrap 42, shuffle 42, clustering 0/1/2). Pin package versions in `requirements.txt`. Record the encoder name and revision. Training happens in `train_evaluate.py`; the app only loads saved artifacts.
- **Keep documentation synchronized** with the implementation: update `PROJECT_STATUS.md` every session; add new decisions as `DEC-*` and resolve `AMB-*` in `SPEC.md`; keep `README.md` truthful (never claim an unimplemented feature works); log genuine AI interactions in `ai_log.md`.
- **Test-set access.** Before G-FREEZE, `test.csv` may be opened only for structure/row-count checks, the 12-category filter and counts — never read messages or label distributions. Agent tools reject test access at the data-access layer before opening any test artifact (DEC-26). Test duplicate auditing happens only at G-FREEZE and is report-only (DEC-19). Frozen reruns are for reproducibility only (DEC-24).
- **Undefined stays undefined.** Review error with `N_t = 0` and empty reliability-bin statistics are NaN / empty CSV cell / `null`, never 0 (DEC-25). Temperature fitting must check convergence and boundary solutions (DEC-10).
- **Portability.** No hard-coded absolute paths; use `pathlib` relative to the repository root or relative paths in `config.json`; store repository-relative paths in outputs; explicit UTF-8; code must run on macOS, Linux and Windows (DEC-27).
- **AI log honesty.** Corrected/rejected suggestions in `ai_log.md` must be substantive technical corrections that actually happened; do not count process or tooling preferences (for example, the declined GitHub automation).
- **Secrets.** Never commit API keys or credentials. Real values live in `.env` (git-ignored); `.env.example` holds variable names only.
- **Git.** Do not commit, push, tag or create branches/PRs without explicit user approval for that specific action.
- **Environment.** Use the project interpreter `.venv/bin/python` (Python 3.11.5). The system `python3` on this machine is 3.14 — do not use it. Install new dependencies only when a stage needs them, pin them, and record them in `requirements.txt`.

## Planned layout (create files only when their stage needs them)
`app.py` (screens) · `data.py` / `models.py` (data, representations, classifiers, temperature, clustering) · `train_evaluate.py` (training, selection, frozen evaluation, saving) · `tools.py` (agent tools, schemas, registry, validation) · `agent.py` / `llm_client.py` (bounded controller, provider adapter, traces) · `checks/` (pytest) · `data/` · `models/` · `results/` · `prompts/` · `docs/`.

## Commands
```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python train_evaluate.py --config config.json   # from Stage 2
.venv/bin/python -m pytest checks
.venv/bin/streamlit run app.py                            # from Stage 5
```
