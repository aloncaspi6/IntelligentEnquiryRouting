# AI-Assisted Development Log

Required by the project specification (PDF p.23, SPEC.md SW-08..SW-10).

## Requirements for this log
- At least **six** documented interactions: **2 design**, **2 implementation**, **2 checking/debugging**.
- Each entry records: the **prompt**, a **response excerpt**, **my decision**, the **executed verification**, and the **generated code or its commit/file reference**.
- **At least two** entries must show an AI suggestion that was **corrected or rejected**.
- Entries are written only for interactions that actually happened. No future interactions or results are recorded in advance.

## Progress tracker

| Category | Required | Logged | Entries |
|---|---|---|---|
| Design | 2 | 2 | #1, #2 |
| Implementation | 2 | 0 | — |
| Checking / debugging | 2 | 0 | — |
| Corrected or rejected suggestion | ≥ 2 | 1 | #2 |

_The student should confirm each entry's category before submission._

---

## Interaction #1 — Design: Stage 0 project setup and planning

- **Date:** 2026-11-25
- **Tool / model:** Claude Code (model: Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Design
- **Corrected / rejected suggestion:** No

### Prompt (excerpt; full prompt kept in the session)
> We are starting a new academic software project for a Foundations of Data Science course. Project name: Intelligent Enquiry Routing … For now, complete Stage 0 only. Do not implement machine learning models, download the dataset, build the application UI, or integrate an LLM. … Read the entire 24-page project specification … Treat the original PDF as the single source of truth … Set up the development environment (`.venv`, Git, `.gitignore`, `.env.example`, VS Code, `requirements.txt`) … Create SPEC.md, ROADMAP.md, PROJECT_STATUS.md, README.md, CLAUDE.md, ai_log.md … Ensure that final test evaluation does not occur before all relevant model, calibration, threshold and clustering choices have been frozen. … Do not commit or push anything. Stop after completing Stage 0.

### What the AI did (response excerpt)
- Read all 24 pages: text extracted with PyMuPDF (in a throwaway environment outside the repo, because the PDF page-rendering tool was unavailable) and diagram pages (p.2 workflow, p.12 reliability figures) visually checked against the extracted text.
- Noticed the default `python3` on this machine is 3.14.3 and created `.venv` explicitly with `/Library/Frameworks/Python.framework/Versions/3.11/bin/python3.11` (3.11.5).
- Produced `SPEC.md` with ~200 requirement IDs across 20 areas, each with a PDF page reference, plus 13 implementation decisions (`DEC-*`), 19 ambiguities (`AMB-*`) and 16 acceptance criteria.
- Proposed a **Freeze Gate (G-FREEZE)** between Stage 4 and Stage 5 so that the official test set is scored exactly once, after categories, C, Route classifier, T, review rule and clustering default are frozen.
  > "Test-evaluation code is written and unit-tested on synthetic / development data in Stage 3; it is executed on official test rows only at G-FREEZE."
- Created only Stage 0 files; did not create placeholder modules for later stages.

### My decisions
<!-- To be completed by the student after reviewing the Stage 0 output. Record what you accepted, changed or rejected and why. -->
- Decisions stated in the prompt itself: Stage 0 only; LLM provider not chosen yet; no commit or push.
- Pending my review: the requirement-ID scheme, the Freeze Gate design, and the proposed `DEC-*` defaults.
- Open for my approval before/during Stage 1: the 11 additional categories (AMB-01) and the conflict-check scope (AMB-03).
- Git identity (`user.name` / `user.email`) is not configured on this machine; to be set before the first commit.

### Executed verification
See `PROJECT_STATUS.md` → "Verification results (Stage 0)" for the commands and outputs actually run in this session (Python version, dependency install, import/pin checks via `python -m pytest checks`, `pip check`, git status).

### Generated files
`SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `CLAUDE.md`, `ai_log.md`, `requirements.txt`, `.gitignore`, `.env.example`, `.vscode/settings.json`, `checks/test_environment.py` (not yet committed).

---

## Interaction #2 — Design: finalising Stage 0 decisions and repository setup

- **Date:** 2026-11-25
- **Tool / model:** Claude Code (model: Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Design (data-handling and repository decisions)
- **Corrected / rejected suggestion:** **Yes.** The student rejected the AI's proposed GitHub setup route and withdrew the earlier commit/push authorisation (details below).

### Prompts (excerpts)
First prompt:
> AMB-03: Check conflicting duplicate labels across all 77 categories in the training dataset. Document how exclusions affect the selected categories. AMB-17: Do not commit or publish the original course PDF. Keep it locally and add it to .gitignore. … Create a private GitHub repository named `IntelligentEnquiryRouting` … Create the initial commit … Push the main branch to GitHub. … I explicitly authorize the initial commit and push for this repository only.

Second prompt, after rejecting the AI's question:
> I have manually created a private GitHub repository: https://github.com/aloncaspi6/IntelligentEnquiryRouting. Connect the existing local Git repository to this remote as origin. … Do not stage files, commit or push anything. I will perform these actions manually. This overrides my previous authorization to commit and push.

### What the AI did (response excerpt)
- Recorded the decisions in SPEC.md as DEC-14 (conflict check over all 77 categories, with a required per-category impact report), DEC-15 (course PDF never committed), DEC-16 (keep G-FREEZE) and DEC-17 (keep pins while checks pass). Marked AMB-01 and AMB-15 as deferred by the user. Added the PDF and model-weight patterns to `.gitignore`, and README instructions for collaborators to get their own copy of the PDF.
- Found that `gh` was not installed and that no git identity was configured. **Suggested** installing `gh` with Homebrew (`brew install gh`), having the student authenticate with `gh auth login`, and using either a GitHub no-reply email or a typed name/email as the commit identity.
- After the second prompt: added `origin`, checked that it is reachable, checked the ignore rules with `git check-ignore`, listed the would-be staged files with `git add -A --dry-run` (nothing staged), and grepped those files for secrets.

### My decisions
- **Rejected** the suggestion to install `gh` and have the AI create the repository, commit and push. I created the private repository manually and will stage, commit and push myself.
- Approved DEC-14, DEC-15, DEC-16, DEC-17. Deferred AMB-01 (Stage 1) and AMB-15 (Stage 6).
<!-- Student: add your reasoning for the rejection here if you want it in the report. -->

### Executed verification
| Command | Result |
|---|---|
| `which gh` | not found |
| `git config user.name` / `user.email` | not set |
| `git remote -v` | `origin https://github.com/aloncaspi6/IntelligentEnquiryRouting.git` (fetch/push) |
| `git ls-remote origin` | exit 0, no refs (empty repository) |
| `git check-ignore -v --no-index <paths>` | `.env*`, `.venv/`, course PDF, caches, `data/raw/`, `*.safetensors`/`*.bin`/`*.pt` ignored; `.env.example`, `report.pdf`, `.vscode/settings.json` kept |
| `git add -A --dry-run` | 11 documentation/config files; no secrets, PDF, venv or caches |
| secret-pattern `grep` over those 11 files | no matches |

Repository privacy was not checked programmatically, because `gh` is not installed.

### Generated / changed files
`SPEC.md` (DEC-14..DEC-17, AMB-01/03/15/17 status), `ROADMAP.md` (Stage 1 dependencies), `.gitignore`, `README.md`, `PROJECT_STATUS.md`, `ai_log.md`. Not yet committed; the student will make the commit.
