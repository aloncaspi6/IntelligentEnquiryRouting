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
| Design | 2 | 3 | #1, #2, #20 |
| Implementation | 2 | 17 | #3, #5, #7, #10, #12, #15, #17, #19, #21, #25, #29, #31, #35, #37, #40, #41, #53 |
| Checking / debugging | 2 | 31 | #4, #6, #8, #9, #11, #13, #14, #16, #18, #22, #23, #24, #26, #27, #28, #30, #32, #33, #34, #36, #38, #39, #42, #43, #45, #47, #48, #50, #51, #54, #55 |
| Corrected or rejected suggestion | ≥ 2 | 8 | #2 (student corrections to the AI-written spec), #6 (student corrections to AI-written tests), #9 (student corrections to the AI's Stage 2 test and missing overwrite safeguard), #24 (five independent-review corrections to the AI's Stage 6 code), #26 (student corrections to the AI's Stage 7 validators and quota guard), #27 (independent-review corrections to five validator edge cases), #43 (correction of the AI's DEC-47 negative check, exposed by the Windows run the student arranged and directed by the student), #48 (student correction of the AI's overstated cause of the Windows differences) |

_Tracker updated on 2026-12-28 (second update): #55 (live re-test and documentation) added as checking; #56 (report revision, student-reported) is supplementary and not counted. Totals: 3 design / 17 implementation / 31 checking; 8 corrected or rejected; 5 supplementary (#44, #46, #49, #52, #56). The final 24-page `report.pdf` cites the same totals. First update on 2026-12-28: #53 (post-assessment revision) added as implementation and #54 (E12 check fix) as checking; the counts cited in `report.pdf` (16 implementation, 29 checking) are from before them. Earlier: updated on 2026-12-27 (second update): #52 (final editorial revision of `report.pdf`) is supplementary and not counted, so the counted totals are unchanged (3 design / 16 implementation / 29 checking; 8 corrected or rejected) and equal those cited in the final `report.pdf` (p. 22). Supplementary entries are now #44, #46, #49 and #52 (4); the report cites 3 because #52 records the revision of the report itself and was logged afterwards. First update on 2026-12-27: #47, #48, #50 and #51 added (checking/debugging; #50 and #51 took place on 2026-12-26 and were logged afterwards, with prompts and excerpts supplied by the student); #48 contains a student correction and is counted as corrected. #49 (report PDF reviewed and edited in a separate Claude session, student-reported) is recorded for transparency but not counted. Supplementary entries not counted at that time: #44, #46 and #49 (3). The `report.pdf` committed in `8a5b6e5` cited the earlier counts (3 / 16 / 25; 7 corrected or rejected; 1 supplementary). Earlier update, 2026-12-22: #46 (ChatGPT-assisted final report, student-reported, with Claude Code's check of the calculations) is recorded for transparency but not counted, for the same reason as #44, so the counts at that time were unchanged and equal to those cited in `report.pdf`. Tracker verified against the entries on 2026-12-15. #44 (the ChatGPT-assisted production of the demonstration video, student-reported) is recorded for transparency but not counted: no prompt or response excerpts were provided to this log. #40–#42 and #45 contain no corrected suggestion. Earlier verification: 2026-12-09. The student's rejection of the paid-provider recommendation in #20 is a cost decision and is not counted; the AI's self-revisions in #20–#23, #25 and #28–#39 are not counted. Process or tooling preferences (e.g. declining GitHub automation) are not counted as corrected/rejected suggestions. Following the student's instruction not to count routine setup failures, #4 (TLS certificate failure) and the AI's self-revisions in #3, #5, #6, #8, #10–#19 are **not** counted. Only #2, #6, #9, #24, #26, #27, #43 and #48 (corrections of AI output raised by the student or by the review or verification the student arranged) are counted._

## Roles and review record

| Role | Who | What |
|---|---|---|
| Decisions and approvals | Student | Approved each stage, chose the category set, specified the corrections in #2 and #6, and performed all git commits and pushes |
| Generated work | Claude Code (Claude Opus 5.5) | Specification and docs, `data.py`, checks, data outputs, and the verification runs recorded below |
| Independent review | ChatGPT, via the GitHub repository (arranged by the student) | Reported by the student: reviewed Stage 2 (classification results and model selection) and the pre-Stage-3 cleanup before approving them; the Stage 2 review led to the two cleanup items in #9, and the later review noted that test config fixtures must be adapted at G-FREEZE (deferred; see PROJECT_STATUS.md). Earlier it reviewed Stages 0, 1A, 1B and the pre-Stage-2 cleanup, including checking all 1,530 development messages against the original BANKING77 `train.csv`; the student then approved and committed. **The review's prompts and responses are not recorded here.** If the student wants it to count as a logged interaction, it should be added as its own entry with real prompt/response excerpts. |
| Demonstration video production (Stage 8) | ChatGPT, used by the student (student-reported) | Assisted the student in developing an external Python recording and editing script (browser automation of the real Streamlit app; captions, annotations, progress indicators, opening and closing cards) and with editing and presentation; see #44. The analysis-agent run inside the video used Gemini through the application itself. The student reviewed and approved the final video. |
| Final report (Stage 8) | ChatGPT, used by the student (student-reported) | Assisted the student in preparing, reviewing and revising `report.pdf`, including verification of calculations; see #46. The prompts and responses are not recorded here. |
| Final report PDF (Stage 8) | Claude, in a separate session used by the student (student-reported) | Reviewed and edited the report PDF; see #49. The prompts and responses are not recorded here. |
| Final editorial report revision (Stage 8) | Claude Code (Claude Opus 5.6) | Reworded the reproducibility statements on pp. 20 and 22 of `report.pdf` at the student's request; see #52 (supplementary, not counted). |

| Approval | Evidence |
|---|---|
| Stage 0 approved | Student: "Stage 0 is approved." Commit `2732133` |
| Stage 1A approved, categories chosen | Student: "Stage 1A is approved. I approve the recommended 'Card services desk' category set of 12 categories without substitutions." |
| Stage 1B approved | Student: completed, independently reviewed, approved, committed and pushed. Commit `a1a2c03` |
| Pre-Stage-2 cleanup approved | Student: same statement. Commit `cd7a48c` |
| Stage 2 started | Student: "I approve starting Stage 2 — Classification Models." (also approved DEC-08) |
| Stage 2 approved | Student: "Stage 2 classification results and model selection are approved following an independent ChatGPT review of the GitHub repository." Commit `3e01aa4` |
| Pre-Stage-3 cleanup approved | Student: "Stage 2 and the pre-Stage-3 cleanup have been independently reviewed by ChatGPT through GitHub, approved, committed and pushed." Commit `76e0547` |
| Stage 3 started (2026-11-26) | Student: "Proceed with **Stage 3 — Calibration and Evaluation (development subsets)** … Stage 3 is explicitly approved." The same prompt fixed DEC-10's bounds (T ∈ [0.05, 20]) and DEC-11's inclusive comparisons, and asked to finalize DEC-09..DEC-12 and use `row_type` (DEC-12). |
| Stage 3 approved in principle (2026-11-26) | Student: "Stage 3 results reviewed and approved in principle. I approve all five design decisions … The Stage 2 serialization fix is also approved in principle. Before closing Stage 3, perform a final focused audit". Audit results: PROJECT_STATUS.md "Stage 3 final audit". Not yet committed. |
| Stage 3 approved and committed; Stage 4 started (2026-11-26) | Student: "Stage 3 has been independently reviewed, approved, committed and pushed to GitHub. Stage 4 is now explicitly approved." Commit `493c912`. The same prompt proposed the AMB-10 settings (K-means `n_init=10`, `max_iter=300`; mixture `n_init=5`, `max_iter=300`, `reg_covar=1e-6`). **Stage 4 itself is not yet reviewed or approved.** |
| Stage 4 approved in principle (2026-11-26) | Student: "Stage 4 results reviewed and approved in principle. I approve: DEC-36 clustering settings. Full-SVD PCA. DEC-37: K-means, k=12, seed=0 as the default. Single-threaded clustering for reproducibility. The threadpoolctl dependency pin. Generalizing the existing Stage 3 config check, provided its original guarantees remain intact. Before closing Stage 4, perform a focused final audit". Audit: PROJECT_STATUS.md "Stage 4 final audit". Not yet committed. |
| Stage 4 approved and committed; G-FREEZE started (2026-11-26) | Student: "The student explicitly approves starting G-FREEZE. Stage 4 has been reviewed, approved, committed and pushed." Commit `9845393`. The same instruction approved updating the stale "pending independent review" clustering wording as a documentation-only change. **G-FREEZE itself is not yet reviewed or approved.** |
| G-FREEZE approved in principle (2026-11-26) | Student: "G-FREEZE results are approved in principle. I approve DEC-38, the new result files, and including message text in test_mistakes.csv." They asked for the rehearsal chronology, confirmation of test access only after a verified freeze, manifest integrity, the historical Stage 3 note kept unchanged, and a Stage 6 restriction on test-derived data (DEC-39). Not yet committed. |
| G-FREEZE committed; Stage 5 started (2026-11-26) | Commit `45c3744` ("G"). Student: "The student explicitly approves starting Stage 5." Same message: AMB-06 (development subsets only, plus a combined view) and AMB-07 (characters and words; character histogram). An earlier message with only Stage 5 completion requirements was not treated as approval; the AI asked first. Stage 5 was later approved (next row). |
| Stage 5 approved (2026-11-26) | Student: "The student approves the redesigned UI and Stage 5 implementation." The same message asked to remove the pre-redesign screenshots and not to capture new ones. Committed by the student in `76723d8`. |
| Stage 6 started (2026-12-06) | Student: "I approve starting Stage 6 — LLM Analysis Agent, subject to the approval of the remaining open design decisions." Then: "I approve all your recommendations regarding AMB-12, AMB-13 (including mistake_pairs), AMB-14, AMB-18 and DEC-13 … Use the Gemini API free tier … Proceed with Stage 6 implementation according to your proposed plan." **Stage 6 itself is not yet reviewed or approved.** |
| Evaluation correction C1 (2026-12-06) | Student: "I choose option B. Correct the validator to accept genuine run IDs explicitly provided to the agent through its settings … Preserve the original E01 trace and original evaluation result. Document this as a post-campaign-start correction to the evaluation mechanism, not a change to the agent." |
| C2 approved; AC-01 requested (2026-12-07) | Student: "I approve evaluation correction C2 to address AMB-20. … After implementing C2, complete the outstanding full fresh-clone installation and reproducibility verification (AC-01) …" Then the student decided to keep `requirements.txt` unchanged (DEC-44). Not yet committed as of 2026-12-07 |
| C1 approved; campaign continued (2026-12-07) | Commit `a0a4e3a` ("stage 7 b") by the student. Student: "ChatGPT independently reviewed commit a0a4e3a and approved evaluation correction C1. The student also approves C1. … I explicitly approve continuing the official Stage 7 live campaign. Resume from E02. Never repeat E01." |
| Stage 7 campaign approved and started (2026-12-06) | Commit `b3f9ef3` ("stage 7 a") by the student. Student: "ChatGPT independently reviewed and approved commit b3f9ef3. I explicitly approve the start of the official Stage 7 campaign." Dashboard estimate: "I estimate that 18 requests have been used today, leaving 2." |
| Checkpoint ff1f40b reviewed (2026-12-06) | Student: "ChatGPT independently reviewed checkpoint ff1f40b. The campaign architecture and experimental design are approved in principle. Please verify these remaining validator edge cases" (five; ai_log #27). **Final approval of the live campaign pending.** |
| Stage 7 pre-campaign checkpoint (2026-12-06) | Commit `ff1f40b` ("stage 7") by the student, before any live execution. Student: "I also manually tested the application successfully, including new enquiry classification, official test data refusal, and multi-step mistake analysis with confidence scores and human review outcomes." and "I believe only two API requests remain in today's quota … Allow a smaller starting reserve for a simple planned execution that is expected to require no more than two API requests." **Independent review and final approval pending.** |
| Stage 7 design approved in principle (2026-12-06) | Student: "I approve the proposed Stage 7 campaign design in principle, including the 12 questions, the four repeated questions, the execution order, the no-retry policy and the daily request budget. Before final approval and live execution, address the following" (eight points; ai_log #26). Quota reported by the student: "RPM: 5 requests per minute. TPM: 250,000 input tokens per minute. RPD: 20 requests per day." **Final approval pending.** |
| Stage 6 approved; Stage 7 started (2026-12-06) | Review fixes committed and pushed by the student in `856503c` ("stage 6 review fixes"). Student: "I officially approve Stage 6, including the independent review fixes committed and pushed in 856503c. ChatGPT has independently reviewed the latest commit and confirmed all five fixes. I approve starting Stage 7 — Testing and Integration." (The second review's prompts and findings are not stored here; only the student-reported outcome is recorded.) **Stage 7 is not yet reviewed or approved.** |
| Stage 6 committed and reviewed (2026-12-06) | Commit `317edd2` ("stage 6") by the student. Student: "An independent ChatGPT review of commit 317edd2 has confirmed that the Stage 6 architecture, saved results, worked-request answers and frozen-artifact preservation are correct. Before final Stage 6 approval, investigate the following review findings". **Final approval pending.** |
| Stage 6 live run (2026-12-06) | Student: "I have configured my Gemini API key in .env." Then: "I approve option B: use gemini-3.6-flash, provided it remains available on the free tier." **Stage 6 is awaiting independent review and approval.** |
| Demonstration video approved (2026-12-15) | Student: "We have completed and approved the final three-minute demonstration video for Stage 8. The video and its corresponding agent trace have been added to the repository and pushed to main." Commit `e70a487` ("Final video"). Stage 8 as a whole is not complete. |
| DEC-47 finally approved (2026-12-27) | Student: "I have read DEC-47 and its correction and I approve them. Record this as my final approval, dated today." |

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
- Decisions stated in the prompt itself: Stage 0 only; LLM provider not chosen yet; no commit or push.
- **Outcome:** Stage 0 approved ("Stage 0 looks good based on your summary"; later "Stage 0 is approved"). The requirement-ID scheme and the G-FREEZE gate were kept (DEC-16). AMB-03 was decided as "all 77 categories" (DEC-14). Several spec items were corrected; see #2.
- Git identity was configured by the student, who made the first commit (`2732133`) manually.

### Executed verification
See `PROJECT_STATUS.md` → "Verification results (Stage 0)" for the commands and outputs actually run in this session (Python version, dependency install, import/pin checks via `python -m pytest checks`, `pip check`, git status).

### Generated files
`SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `CLAUDE.md`, `ai_log.md`, `requirements.txt`, `.gitignore`, `.env.example`, `.vscode/settings.json`, `checks/test_environment.py` (not yet committed).

---

## Interaction #2 — Design: student review and correction of the Stage 0 specification

- **Date:** 2026-11-25
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Design
- **Corrected / rejected suggestion:** **Yes.** The student corrected several AI-proposed specification items.

### Prompt (excerpt)
> Approve the following proposed decisions: Grouped and stratified 70/15/15 development split with seed 42. Duplicate normalization using lowercase, trimming and whitespace collapsing, while preserving punctuation. … Documentation corrections: Defer within-test and train-test duplicate auditing until G-FREEZE. … Allow frozen evaluation reruns for reproducibility verification … Ensure agent tools reject official test access at the Python data-access layer before opening prohibited artifacts. Undefined review error and empty reliability-bin statistics must remain undefined, not zero. Temperature optimization must check convergence and boundary solutions. Avoid hardcoded absolute paths … Correct inaccurate internal documentation section references.

### AI suggestions that were corrected
| AI's Stage 0 text | Problem identified by the student | Correction now in SPEC/ROADMAP |
|---|---|---|
| AMB-04: report within-test and train–test duplicate counts in **Stage 1** | Would mean inspecting test content before decisions are frozen | DEC-19: audit deferred to G-FREEZE, report-only |
| G-FREEZE: "run official test evaluation **ONCE**" | Too strict; blocks reproducibility verification | DEC-24: reruns allowed with an unchanged frozen hash; no test-driven changes |
| Agent test rejection described only at the schema/controller level | Prohibited artifacts could still be opened by a direct call | DEC-26: rejection enforced in the data-access layer before any file opens |
| Stage 3 test listed "empty bins → count 0/NaN"; DEC-09 zero-division convention stated without scope | Risk of undefined statistics being reported as 0 | DEC-25: undefined stays NaN/empty/null; DEC-09 limited to precision/recall/F1 |
| DEC-10 "check the optimum is not at a bound" (proposal only) | Convergence not checked; no rule for what to do on failure | DEC-10: convergence and boundary checks mandatory, with failure handling |
| No portability rule | Risk of absolute paths / OS-specific code | DEC-27 |
| SPEC cross-references `§19`, `§10`, `§11, §12`, `§13` | Pointed to the wrong sections | Fixed to `§24`, `§11`, `§12, §13`, `§14` |

### Decisions (stated by the student)
Approved DEC-03, DEC-07, DEC-18 (split), DEC-14 (conflicts over 77 categories), DEC-19, DEC-20, DEC-21, DEC-22; agent decisions deferred to Stage 6 (DEC-23).

### Executed verification
`grep` over SPEC.md for `§` references after the fix: all point to existing headings (§2 screens, §11 scores, §12 reliability, §13 review outcomes, §14 bootstrap, §24 ambiguities).

### Files
`SPEC.md` (DEC-03, DEC-07, DEC-09, DEC-10, DEC-16 amended; DEC-18..DEC-29 added; AMB-02/04/05/08/09/16 resolved; ART-23/24), `ROADMAP.md`, `CLAUDE.md`.

---

## Interaction #3 — Implementation: dataset acquisition and training-only exploration (`data.py`)

- **Date:** 2026-11-25
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No (see #4 for the debugging step)

### Prompt (excerpt)
> Download the original BANKING77 dataset specified by the lecturer. Use a reproducible download mechanism. Record the source, attribution, version or commit reference, licensing information and file checksums. … Do not examine official test messages, category distributions or examples during category selection. … Using only the original training dataset: verify all 77 category labels … identify normalized duplicate groups … conflicting-label duplicate groups across all 77 categories … Propose the 12 categories.

### What the AI did (response excerpt)
- Queried the GitHub API: `banking_data/` was added in a single commit, `9d081458…` (2020-02-18); repository licence CC-BY-4.0. Pinned the download to that commit and to GitHub's git blob SHA-1 for each file. The data is checked before being written to disk.
- Wrote `data.py` with `download` / `verify` / `explore` commands, stable IDs `train-NNNNN`, `normalize_text = " ".join(text.lower().split())`, and duplicate/conflict annotation over all 77 categories. `verify_test_structure` returns only row count, columns and a label-subset flag.
- Wrote the category proposal from `train_category_summary.csv` and seed-42 samples (`docs/stage1a_category_proposal.md`).
- Before saving the proposal, the AI removed some of its own drafted justification text: one confusion entry named `order_physical_card`, which is not in the proposed set, and three volume claims ("most common", "high-volume", "frequent") had no data behind them.

### Decision
Stage 1A approved. The student chose the recommended "Card services desk" set **without substitutions**. Rationale: a coherent banking support domain with enough training examples, and meaningful opportunities for classification, calibration, clustering and error analysis. The student required the listed category confusions to be treated as **hypotheses, not established results**.

### Executed verification (actual output)
- `python data.py download`: train 10,003 rows / 77 labels matching `categories.json`; test 3,080 rows, columns `[text, category]`, labels ⊆ the 77 (no test distribution computed).
- `python data.py verify`: "raw files match manifest".
- `python data.py explore`: 4 duplicate groups (8 rows), **0 conflicting groups**, 10,003 usable rows; median length 47 characters / 10 words.
- `python -m pytest checks -q`: 36 passed (also run from `/tmp` as the working directory).

### Files
`data.py`, `data/raw_manifest.json`, `results/stage1a/*`, `docs/stage1a_category_proposal.md`, `checks/test_data.py`, `checks/conftest.py`.

---

## Interaction #4 — Checking/debugging: TLS certificate failure on the first download

- **Date:** 2026-11-25
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** AI implementation corrected after a failed verification run. The student decides whether this counts.

### What happened
The AI's first `_fetch` used `urllib.request.urlopen(url)` with default TLS settings. Running `python data.py download` failed:
```
ssl.SSLCertVerificationError: [SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: unable to get local issuer certificate
```
Diagnosis: the python.org macOS build of Python 3.11 does not use the system certificate store unless its "Install Certificates" script has been run.

### Correction
Kept verification on, with an explicit CA bundle: `ssl.create_default_context(cafile=certifi.where())`, and pinned `certifi==2026.11.20` in `requirements.txt`, so behaviour is the same on macOS, Linux and Windows. The insecure alternative (disabling certificate verification) was not used.

### Executed verification
Re-ran `python data.py download`: success, git blob SHA-1 of all three files matched, `python data.py verify` passed; `pip install -r requirements.txt` + `pip check`: no broken requirements; `pytest checks`: 36 passed.

### Files
`data.py` (`_fetch`), `requirements.txt`.

---

## Interaction #5 — Implementation: Stage 1B category freeze and grouped stratified split

- **Date:** 2026-11-25
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No. The AI revised its own first split algorithm after inspecting its output (described below). Nothing the student proposed was corrected or rejected, so this entry is not counted toward the requirement.

### Prompt (excerpt)
> I approve the recommended "Card services desk" category set of 12 categories without substitutions. … Potential confusion between categories should be treated as a hypothesis, not an established experimental result. … Create a reproducible grouped and stratified split using seed 42 … Target these proportions within each category by message count, not merely by the number of duplicate groups. … Keep official test preparation separate from the development splitting pipeline.

### What the AI did (response excerpt)
- Wrote `data/intents.json` (frozen, explicit order, "Card delivery" for `card_arrival`) and `config.json` (`inputs` = settings fixed by the PDF or by approved decisions; `determined` = empty).
- Added `run_prepare`, `exclusion_impact`, `largest_remainder_targets`, `grouped_stratified_split`, `prepare_test` and a `prepare` CLI command to `data.py`.
- **First split algorithm (AI's own):** visit duplicate groups largest-first and give each to the subset with the largest remaining deficit. The counts were correct, but inspecting `split_manifest.json` showed all three duplicate pairs in `fit`. That placement is a deterministic artefact (size-2 groups are visited first, while `fit` has the largest deficit), so it isn't the random division p.4 asks for.
- **Revised algorithm:** randomly permute the groups and cut the sequence at the largest-remainder message targets. A group's subset then depends only on its random position. Result: pairs in fit, calibration and calibration, with the same per-category counts.
- Restricted the development pipeline's checksum step to `train.csv` and `categories.json`, so it never opens `test.csv`.
- A fresh-clone simulation showed that `download` rewrote the committed `raw_manifest.json` with a new timestamp each time. Changed it to keep the original `retrieved_utc` when the verified files are unchanged.

### Decision
Stage 1B approved by the student after the independent ChatGPT review (see "Roles and review record"); committed by the student in `a1a2c03`.

### Executed verification (actual output)
- `python data.py prepare --config config.json`: 1,530 rows (fit 1,071 / selection 230 / calibration 229), 0 conflict rows excluded, 3 duplicate pairs.
- Three runs (including one from `/tmp` as the working directory): SHA-256 of all `data/processed/*` files identical; `assignment_sha256 = d8372da2…68a4`.
- Fresh-clone simulation (only files git would include): `download` + `prepare` gave byte-identical `data/processed/`. In that copy, 62/63 checks passed; the failure was `test_running_inside_project_venv`, because the simulation borrowed the main repository's `.venv`.
- `python -m pytest checks -q`: 63 passed; `pip check`: no broken requirements.

### Files
`data/intents.json`, `config.json`, `data.py`, `data/processed/*`, `checks/test_split.py`, `checks/test_data.py`.

---

## Interaction #6 — Checking/debugging: student correction of over-strict AI-written tests

- **Date:** 2026-11-25
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** **Yes.** The student identified three AI-written checks that encoded a temporary stage state as a permanent invariant, so they would have broken later stages or other valid setups.

### Prompt (excerpt)
> The current test should no longer require config.json["determined"] to be empty forever. … Do not require Python to run specifically from <repo>/.venv. … Do not require the absence of a processed test artifact forever. Instead, validate the real invariant: development subsets must contain only training rows; no test source IDs or test source files may appear in fit/selection/calibration; no premature real-test preparation is executed during Stage 1.

### AI-written checks that were corrected
| Original AI check | Problem (student) | Corrected check |
|---|---|---|
| `assert set(cfg["determined"]) <= {"_note"}` | Would fail as soon as Stage 2 writes learned settings | `test_config_structure_and_fixed_inputs`: both sections exist; fixed inputs (order, split, seeds, duplicate rules, source commit, C grid, n-grams, review grid, k values, relative paths) are asserted; `determined` must be a JSON-serialisable dict, empty or populated |
| `sys.prefix == <repo>/.venv` | Ties success to one folder; failed in the fresh-clone simulation | `test_running_inside_a_virtual_environment`: `sys.prefix != sys.base_prefix`; the Python 3.11 and pin/import checks are unchanged |
| `assert not (PROCESSED / "test.csv").exists()` | G-FREEZE will legitimately create test artifacts | Development rows are `train-` / `train.csv` only; the dev split manifest lists no test artifact; any `test*.csv` present must contain only `test-` IDs, with no overlap with development. The existing spy test still proves the Stage 1 pipeline never reads `test.csv` |

### AI issue caught during verification
The AI's first version of the corrected config test also asserted that `determined` must not reuse any `inputs` key. Running it against a temporary config with a populated `determined` section failed on `review_rule`: `inputs.review_rule` is the threshold grid, and p.5 asks for the chosen review rule to be saved in config.json. That would have broken Stage 3, so the AI removed the assertion. It is not counted as a student correction.

### Decision
The student specified all three corrections (the prompt above). The cleanup was reviewed and approved, and committed by the student in `cd7a48c`.

### Executed verification (actual output)
- `python -m pytest checks -q`: 63 passed. `pip check`: no broken requirements.
- SHA-256 of all Stage 1 artifacts unchanged before vs after the cleanup.
- Temporary-config checks: a populated `determined` passes; `inputs.split.seed = 7` fails, as intended.
- Temporary processed dir: a valid `test.csv` passes; a `test.csv` containing `train-00084` fails, as intended.
- Fresh-clone copy: 63 passed (previously 62/63).

### Files
`checks/test_split.py` (`test_config_structure_and_fixed_inputs`, `test_real_development_contains_no_test_rows`), `checks/test_environment.py` (`test_running_inside_a_virtual_environment`).

---

## Interaction #7 — Implementation: Stage 2 classifiers and model selection (`models.py`, `train_evaluate.py`)

- **Date:** 2026-11-25
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No. Approved after review; the review's follow-ups are in #9.

### Prompt (excerpt)
> I approve starting Stage 2 — Classification Models. … Use fit data for training and selection data for model selection. Do not access official test data or use calibration data for model selection. … Frequency baseline … TF-IDF + Logistic Regression … MiniLM + Logistic Regression … Check convergence and compatibility with the installed library versions. … Approve DEC-08: use stable log-softmax and document probability clipping where required. … Resolve exact C ties by choosing the smaller C. … Resolve exact between-method ties in favor of TF-IDF. … Explicitly align all probability and logit outputs with the frozen category order. … Stop after Stage 2 and wait for my approval.

### What the AI did (response excerpt)
- Checked the installed scikit-learn 1.9.1 API before coding. `penalty="l2"` emits a deprecation warning (removal in 1.10), so L2 is set as `l1_ratio=0.0`. `multi_class` no longer exists; a quick check confirmed that lbfgs with more than two classes gives `predict_proba == softmax(decision_function)`. Recorded under DEC-22.
- `models.py`: `FrequencyBaseline`, `TfidfClassifier`, `FrozenEncoder` / `EncoderClassifier` (pinned revision, CPU, eval mode, `requires_grad=False`, state-dict hash), `mean_log_loss_from_logits` (log-softmax) and `mean_log_loss_from_probs` (clip to `[1e-15, 1]`, count clipped), `select_c` / `select_route_method` (DEC-07). Fitting raises on any `ConvergenceWarning` or other warning.
- `train_evaluate.py --stage 2`: opens only fit/selection after checking their hashes against the split manifest (any other subset raises `AccessError` before opening). It saves the baseline and both retained models plus a registry, writes `results/selection_scores.csv`, runs a reload-parity self-check, and rewrites only `config.json` `determined`.
  > "[stage2] selected C: {'tfidf': 10, 'minilm': 10}; Route classifier: minilm (minilm_lr_C10)"

### Decision
Student decisions given in the prompt: DEC-08 approved, tie rules (DEC-07), no extra tuning. The resulting selection (C = 10 for both methods, at the upper end of the grid; Route = MiniLM) is reported for the student's review. The grid was not extended.

### Executed verification (actual output)
- `python train_evaluate.py --config config.json --stage 2`: six fits converged (11–50 iterations). Selection log-loss: TF-IDF 1.9972 / 0.8943 / 0.4117, MiniLM 1.3384 / 0.4734 / 0.2308; baseline 2.4621.
- `python -m pytest checks -q`: 89 passed. `pip check`: no broken requirements. Second real run: all outputs byte-identical. Stage 1 artifact SHA-256 unchanged.

### Files
`models.py`, `train_evaluate.py`, `checks/test_models.py`, `models/*`, `results/selection_scores.csv`, `results/baseline_selection_score.csv`, `config.json` (`determined`) — committed by the student in `3e01aa4`.

---

## Interaction #8 — Checking/debugging: three defects found while verifying Stage 2

- **Date:** 2026-11-25
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** No. These are the AI's own revisions found by its checks, so they are **not** counted as student corrections.

### Prompt (excerpt)
Same Stage 2 prompt as #7: "Check convergence and compatibility … Serialization and reload parity. Reproducibility within documented numerical tolerances. No official test access."

### What happened and the fix
| Symptom (actual) | Cause | Fix |
|---|---|---|
| First dry run: `models.ModelError: probabilities must sum to 1` for the MiniLM candidates | Encoder output is float32, so scikit-learn fitted float32 coefficients and softmax rows summed to 1 only within ~1e-7 (the check uses 1e-9) | Embeddings are cast to float64 before the regression layer (`models.embedding_features`), in both training and inference. The check was not loosened |
| Two runs: `tfidf_lr.joblib` SHA-256 differed although coefficients, vocabulary and IDF were identical | scikit-learn stores `_stop_words_id = id(self.stop_words)`, a memory address, in the fitted vectorizer | `TfidfClassifier.__getstate__` drops that cache entry (it only skips a repeated warning check). Two runs are now byte-identical, which keeps the G-FREEZE hash stable (DEC-24) |
| `test_stage2_never_opens_calibration_or_test` failed | A false positive: under pytest, assertion rewriting opened torch's `torch/_inductor/test_operators.py` during import, and the name contains "test" | The check now requires every file opened under the isolated root to be an allowed input or a Stage 2 output, forbids the real `data/` folder, and forbids any `.csv` named calibration or test |

Also measured: encoding messages one at a time instead of in a batch changes MiniLM embeddings by ≤ 1.5e-7 and probabilities by ≤ 5.3e-7, with no change in predicted category. A reload test comparing different batches therefore uses a 1e-5 tolerance (DEC-33).

### Executed verification (actual output)
- After the fixes: `pytest checks/test_models.py -q` → 26 passed; full suite → 89 passed.
- Scratch reruns: `shasum` of all outputs identical (`IDENTICAL`).

### Files
`models.py` (`embedding_features`, `TfidfClassifier.__getstate__`), `train_evaluate.py`, `checks/test_models.py`.

---

## Interaction #9 — Checking/debugging: pre-Stage-3 cleanup (stage-independent temperature checks, overwrite protection)

- **Date:** 2026-11-25
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** **Yes.** After the independent review, the student identified two weaknesses in the AI's Stage 2 work: a test that encoded a temporary stage state as permanent, and a missing safeguard.

### Prompt (excerpt)
> The current test_selection_scores_file_and_decisions_are_consistent test requires the Route classifier's temperature to be None. This is correct for Stage 2 but will fail after Stage 3. … Currently, rerunning Stage 2 can overwrite saved models and classification settings after calibration or subsequent stages have been completed. Add safeguards so that: Stage 2 cannot overwrite canonical model artifacts once downstream decisions have been determined. After G-FREEZE, frozen models and configuration cannot be overwritten. Reproducibility runs remain possible in isolated temporary directories … Rejected overwrite attempts fail before modifying any files.

### AI output that was corrected
| Original (AI, Stage 2) | Problem (student) | Correction |
|---|---|---|
| `assert det["route_classifier"]["temperature"] is None` | Would fail as soon as Stage 3 records T | `_check_temperature`: `None` allowed before calibration; afterwards a finite real number > 0, consistent wherever recorded. `_assert_stage2_consistent` checks that calibration leaves the selected classifier, artifact hashes (coefficients), selected C and the six selection scores unchanged. The reproducibility comparison uses `_stage2_view` |
| `run_stage2` always overwrote `models/`, `results/` and `config.json` `determined.classification` | A rerun after Stage 3/4 or G-FREEZE would silently replace the models later decisions depend on | `check_stage2_writable` (DEC-34) raises `OverwriteError` before any read or write. `write_determined` refuses changes after `freeze`. Isolated runs (separate folders, `update_config=False`) are still allowed |

### AI issue caught during verification
The new check `test_real_repository_artifacts_protected_from_runs_with_another_root` failed on its first run with `FileNotFoundError` instead of `OverwriteError`. The guard called `data.repo_path(...)` without a root, so it used the root bound when `data.py` was defined, not `train_evaluate.REPO_ROOT`. In production both are the same folder, but the check depended on that coincidence. The guard now passes `REPO_ROOT` explicitly. This was the AI's own fix and is not counted as a student correction.

### Decision
The student specified both changes (prompt above). Scope was limited to them: no retraining, and no Stage 3 work.

### Executed verification (actual output)
- Before: 89 passed; SHA-256 of 21 artifacts recorded.
- After: `pytest checks -q` → 109 passed; `pip check` → no broken requirements; all 21 artifact hashes identical (`diff` empty).
- Mutation check: with the guard call replaced by `pass`, "6 failed" among the overwrite-protection tests. The file was restored (`cmp` identical) and the suite rerun.
- Crash recovery: after a crash of the previous AI session, a new session inspected `git status`/`git diff` before changing anything. All cleanup changes had survived complete (8 files, +364/−44; both code files compile; no partial edits or stray files). No code or artifact needed redoing. Re-verified in the new session: `pytest checks -q` → 109 passed (twice); `pip check` clean; guard mutation check → 6 failed, then restored (`cmp` identical); all 20 Stage 1/Stage 2 artifacts and `config.json` byte-identical to the approved committed versions at `3e01aa4` (`git show HEAD:<file>` vs working tree).

### Files
`train_evaluate.py` (`OverwriteError`, `STAGE2_OWNED_KEYS`, `FREEZE_KEY`, `downstream_decisions`, `check_stage2_writable`, guard in `write_determined`), `checks/test_models.py`, `SPEC.md` (DEC-34), `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `ROADMAP.md`, `README.md`, `ai_log.md`. Committed by the student in `76e0547` after an independent ChatGPT review and approval.

---

## Interaction #10 — Implementation: Stage 3 temperature scaling, review rule and development evaluation

- **Date:** 2026-11-26
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No. The student approved the results and all five design choices in principle (2026-11-26).

### Prompt (excerpt)
> Proceed with Stage 3 — Calibration and Evaluation (development subsets) … Stage 3 is explicitly approved. … Do not retrain the existing classifiers. … Do not generate predictions, logits, metrics or other evaluation results for the official test set. … Follow DEC-10: scipy.optimize.minimize_scalar over log(T), with bounds corresponding to T in [0.05, 20]. … Do not silently accept an invalid or boundary solution. … evaluate exactly these thresholds: 0.5, 0.6, 0.7, 0.8, 0.9 … Use inclusive comparisons, as specified in DEC-11. … Implement the paired bootstrap and test-mistake analysis functions … Test these functions using synthetic or permitted development data only. … Follow DEC-12: calibration.csv must distinguish bin and threshold rows using row_type. … Stop after Stage 3 and wait for my review.

### What the AI did (response excerpt)
- Extracted the PDF text for pp.5–16 and 23 in a throwaway scratch environment (pypdf; the page renderer was unavailable) and checked SPEC CAL/RULE/EVAL/REL/REV/BOOT against it.
- `models.py`: `temperature_softmax` / `temperature_log_softmax` (stable), `fit_temperature` (bounded Brent search over u = log T in [log 0.05, log 20], `xatol` 1e-10; raises `TemperatureFitError` on optimiser failure, non-finite result, an optimum within 1e-4 of a bound in log T, a loss above the T = 1 loss, or a lower loss on an independent 2,001-point grid), `threshold_outcomes`, `threshold_qualifies`, `select_review_threshold`, `review_rule`, `apply_review_rule`, Route model ID.
- `train_evaluate.py --stage 3`: loads the saved Stage 2 models (hash-checked, not retrained) and only fit/selection/calibration; checks that the loaded models reproduce the Stage 2 selection losses; fits T on calibration logits only; chooses the rule on adjusted calibration probabilities; evaluates the four entries on the three development subsets; writes `results/metrics.csv`, `predictions.csv`, `calibration.csv`, `models/route_classifier.json` and `config.json` `determined.calibration`. Evaluation helpers: `classification_scores` (DEC-09), `reliability_bins`, `paired_bootstrap`, `misclassified_examples`.
  > "[stage3] T=0.7651891597215025 (u=-0.267632208111391); calibration log-loss 0.2901291128669203 (T=1) -> 0.26681905388714716"
  > "[stage3] review rule: {'type': 'threshold', 'threshold': 0.7}"

### Decision
Student decisions given in the prompt: DEC-09..DEC-12 finalized as proposed (DEC-10 bounds T ∈ [0.05, 20]). AI choices documented in DEC-35, all later approved by the student (rationale in DEC-35(k)): long-format `metrics.csv` with `row_type` summary/category/confusion; an extra `saved_rule` row type in `calibration.csv` besides `bin`/`threshold`; Route ID `route_minilm_lr_C10_T0.7652`; test mistakes ordered by descending confidence.

### Executed verification (actual output)
- Before: `git status` clean at `577f087` (= `origin/main`); `pytest checks -q` → 109 passed; SHA-256 of 19 Stage 1/2 artifacts and `config.json` recorded.
- Dry run into scratch folders (`update_config=False`), then the real run; a second real run and the default `python train_evaluate.py --config config.json` run left every Stage 3 output and `config.json` byte-identical.
- `pytest checks -q` → 155 passed (also in reverse file order); `pip check` → no broken requirements. All 19 Stage 1/2 artifacts byte-identical to the baseline; `config.json` `inputs` text byte-identical.

### Follow-up: final focused audit requested by the student (2026-11-26)
> "Before closing Stage 3, perform a final focused audit: … Verify that every prediction can be joined unambiguously … Confirm that the bootstrap implementation uses original, uncalibrated probabilities, 1,000 paired resamples, seed 42 … Do not change the fitted temperature, threshold or frozen models."

All nine items passed (PROJECT_STATUS.md "Stage 3 final audit"). Two additions came from it: `bootstrap_text_models` makes the "original probabilities" requirement explicit in code (it previously depended on what the G-FREEZE caller passes to `paired_bootstrap`), and the 5 % caveat was added where README/HANDOFF reported the calibration error. Two checks were added; suite → 157 passed. T, the threshold, the models and all saved outputs are unchanged.

### Files
`models.py`, `train_evaluate.py`, `checks/test_calibration.py` (new, 46 checks), `checks/test_models.py` (+2 checks: #11 and the audit's serialization round trip), `results/metrics.csv`, `results/predictions.csv`, `results/calibration.csv`, `models/route_classifier.json`, `config.json` (`determined` only). Not committed (the student commits after review).

---

## Interaction #11 — Checking/debugging: Stage 2 pickles depended on process history (found while verifying Stage 3)

- **Date:** 2026-11-26
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** No. The AI's own checks found these issues, so they are **not** counted as student corrections.

### Prompt (excerpt)
Same Stage 3 prompt as #10: "Run the full test suite, not only the new tests … Do not weaken or remove existing tests to make the suite pass."

### What happened and the fix
| Symptom (actual) | Cause | Fix |
|---|---|---|
| Full suite: `2 failed, 152 passed`. The **existing** `test_fresh_run_reproduces_saved_results` failed: `AssertionError: tfidf_lr.joblib … At index 3 diff: b'\xef' != b'\xe9'`. `test_models.py` alone passed (46) | A fresh Stage 2 pickle was byte-identical only in a process that had not yet unpickled a model. `pickletools` diff: the clean pickle writes the LR attribute key `'C'` as a memo reference (`BINGET 19`); the polluted one writes it again (`SHORT_BINUNICODE 'C'`), and a second spot did the same for `'norm'` in the nested `TfidfTransformer`. scikit-learn's `__setstate__` restores attributes with `__dict__.update` (keys not interned), and CPython's per-class shared key tables then reuse those key objects for newly fitted estimators. Stage 3 is the first code that loads the saved models before the Stage 2 fixture runs | `TfidfClassifier`/`EncoderClassifier.__getstate__` intern attribute-name keys, recursively for nested estimators (`models._interned_state`, `_canonical_copy`). Model content is unchanged. The existing test was not changed |
| My new `test_stage3_opens_only_development_data_and_never_test` failed on `torch/_inductor/__pycache__/test_operators…pyc` | pytest's assertion-rewrite cache (the same false-positive pattern as #8) | The "no test file" assertion now applies to data/result file types (`.csv`, `.json`, `.jsonl`, `.joblib`, `.parquet`, `.txt`) |

### Executed verification (actual output)
- `pickletools` opcode dumps of a freshly fitted TF-IDF classifier: clean process vs after loading `models/tfidf_lr.joblib` → `PICKLE clean == polluted`; the clean dump equals the pre-fix dump (`clean pickle unchanged by fix`).
- Isolated Stage 2 reruns into scratch folders, in a clean process and after loading all three saved models: all four `models/` files and both Stage 2 CSVs `IDENTICAL` to the canonical artifacts. The canonical Stage 2 files were not rewritten (DEC-34 forbids it now anyway).
- New check `test_pickles_do_not_depend_on_process_history` (fresh subprocesses): with interning mutated to `dict(state)` → `1 failed`; restored (`cmp` identical) → `1 passed`.
- Full suite → 155 passed.

### Files
`models.py` (`_interned_state`, `_canonical_copy`, both `__getstate__`), `checks/test_models.py`, `checks/test_calibration.py`.

---

## Interaction #12 — Implementation: Stage 4 PCA, clustering, group quality and default

- **Date:** 2026-11-26
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No. The student approved the results and all design decisions in principle (2026-11-26).

### Prompt (excerpt)
> Proceed with Stage 4 — Clustering … Stage 4 is now explicitly approved. … Use only the 1,071 messages from the fit subset. … Fit one shared PCA transformation reducing 384 dimensions to exactly 20. … Recorded category labels must never be passed to PCA or clustering fitting functions. … Proposed fixed settings: K-means: n_init=10, max_iter=300. GMM: n_init=5, max_iter=300, reg_covar=1e-6. … Shuffle recorded category labels across the fit messages exactly 100 times. Use random seed 42. … Do not select the default solely because it has the highest mutual information. Inspect actual groups before making the decision. … Do not proceed to G-FREEZE under any circumstances without separate approval.

### What the AI did (response excerpt)
- Probed the proposed settings on synthetic data with scikit-learn 1.9.1: no warnings. Two findings: (1) the effective defaults not stated in the prompt (K-means `tol=1e-4`, mixture `tol=1e-3`, k-means initialisation) are recorded; (2) `PCA(svd_solver="auto")` chose the randomized solver with `random_state=None`, so `svd_solver="full"` is used.
- `models.py`: `fit_pca`, `fit_kmeans`, `fit_gmm` (features only, no label argument), `cluster_assignments`, `select_representatives`. `train_evaluate.py --stage 4`: `entropy_nats`, `mutual_information_nats`, `shuffled_mutual_information`, `stability_ari`, the pipeline, `check_stage4_writable`, `determined_note` (now shared with Stage 3).
- Ran an inspection pass without a default into scratch folders, read the seed-0 groups of all six settings (composition and representatives) and the seed-pair cross-tabulations, then recorded K-means k = 12 with a written justification (DEC-37).
  > "[stage4] kmeans           k=12 ARI=[0.896, 0.876, 0.961] mean=0.911 MI=1.8586 shuffled=0.0589 [0.0457, 0.0727]"
- Wrote `docs/stage4_clustering_notes.md`. Its group listings are generated from the saved CSVs by a fixed rule (most coherent, largest, most mixed).

### Decision
Student decisions given in the prompt: fit-only data, one shared PCA, the AMB-10 settings, 100 shuffles with seed 42. AI choices for review: `svd_solver="full"`; the default K-means k = 12 (DEC-37); output layout and schemas (DEC-36); single-threaded fitting (see #13).

### Executed verification (actual output)
- Before: HEAD `493c912` = `origin/main`, clean; 157 passed; 24 hashes recorded.
- Two canonical runs → 26 Stage 4 files and `config.json` byte-identical; `--stage all` → byte-identical; all 23 Stage 1–3 artifacts byte-identical to HEAD.
- `pytest checks -q` → 178 passed; `pip check` clean; `git diff --check` clean.

### Files
`models.py`, `train_evaluate.py`, `requirements.txt`, `checks/test_clustering.py` (new, 21 checks), `checks/test_calibration.py`, `models/clustering/*`, `results/clusters.csv`, `results/clustering_results.csv`, `results/clustering_runs.csv`, `results/shuffled_mi.csv`, `results/cluster_groups.csv`, `config.json` (`determined` only), `docs/stage4_clustering_notes.md`. Not committed.

---

## Interaction #13 — Checking/debugging: K-means thread nondeterminism, a vacuous comparison, and a stage-specific test

- **Date:** 2026-11-26
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** No. The AI found these issues itself, so they are **not** counted as student corrections.

### Prompt (excerpt)
Same Stage 4 prompt as #12: "Run Stage 4 again to verify reproducibility. Report numerical or byte-level differences honestly if any occur. … Do not weaken or remove existing tests."

### What happened and the fix
| Symptom (actual) | Cause | Fix |
|---|---|---|
| Inspection run vs real run: `clusters.csv`, `clustering_runs.csv` and all nine K-means `.joblib` files differed. Labels were identical; `max |dist diff|: 1.1102230246251565e-16`; inertia differed by 2.8e-14; mixtures and PCA identical | scikit-learn's K-means sums centre updates in parallel OpenMP chunks, so the summation order varies. Synthetic probe: "default threads: identical over 8 fits: False max diff 2.220446049250313e-16"; "1 OpenMP thread: identical over 8 fits: True" | PCA and all clustering fits/assignments run under `threadpoolctl.threadpool_limits(1)` (`models.single_threaded`). `threadpoolctl==3.8.0` (already installed with scikit-learn) is pinned. The rerun guard confirmed the recorded assignments are unchanged |
| My first "RUN2 byte-identical" check printed success while `shasum` reported "No such file or directory" | zsh does not word-split `$F`, so one nonexistent path was hashed on both sides and the diff was empty | Redone with an explicit array (26 files); the result is reported only from the valid comparison |
| Existing `test_config_inputs_and_stage2_view_unchanged_by_stage3` failed: "Extra items in the left set: 'clustering'" | It hard-coded Stage 3's exact `determined` keys, a stage-specific snapshot (the issue class the student corrected in #9) | Generalized to "Stage 2/3 keys present; only `clustering` may be added". The `freeze` and `inputs`-hash assertions are unchanged; the `freeze` assertion is added to the deferred G-FREEZE list |

### Executed verification (actual output)
- After the fix: two canonical runs and an isolated run in a new process → byte-identical (the isolated `clustering_runs.csv` differs only in the out-of-root `artifact` path column).
- Mutation check of the new leakage spy: passing a dummy `y` to the PCA fit → "1 failed"; restored (`cmp` identical).
- Full suite → 178 passed.

### Files
`models.py` (`single_threaded`), `train_evaluate.py`, `requirements.txt`, `checks/test_calibration.py`.

---

## Interaction #14 — Checking/debugging: Stage 4 final audit (late rerun guard; incomplete G-FREEZE list)

- **Date:** 2026-11-26
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** No. The audit was requested by the student, but both defects are the AI's own and were found by the AI's checks, so they are not counted as student corrections.

### Prompt (excerpt)
> Before closing Stage 4, perform a focused final audit: … 7. Review the modified Stage 3 test. Confirm that no original validation guarantee was weakened and that all test helpers requiring adaptation at G-FREEZE are documented. … 9. Verify that Stage 4 decisions cannot be silently replaced by a canonical rerun … Do not change the clustering settings, default configuration or existing frozen decisions unless you identify a genuine correctness defect. Report any such defect explicitly.

### What happened and the fix
| Finding (actual) | Cause | Fix |
|---|---|---|
| On a temporary copy, `run_stage4(..., default=("kmeans", 18))` raised `OverwriteError: rerun would change recorded Stage 4 decisions…`, yet reported "files changed despite refusal: 2 ['models/clustering/clustering_registry.json', 'results/clustering_results.csv']" | `_check_stage4_rerun` was called after the models and CSVs had been written (Stage 3 already checks before writing) | Guard moved before any `mkdir`/write; models are kept in memory until after it. New check `test_canonical_rerun_with_changed_default_writes_nothing`: with the guard moved back → "1 failed"; fixed → passed. Canonical rerun byte-identical (26 files) |
| The documented G-FREEZE adaptation list named 4 items; a search for tests that copy the canonical config or assert that `freeze` is absent found 3 more (`stage3_rerun` fixture, `stage4_rerun` fixture, `test_frozen_decisions_unchanged`) | The two rerun fixtures added in Stages 3/4 use `update_config=True` on a copy of the canonical config, which the freeze guards will refuse | Documented the complete 7-item list (PROJECT_STATUS, HANDOFF, ROADMAP); the tests themselves are deferred to G-FREEZE as before |

Also: while preparing the mutation check, the AI ran an unnecessary `git stash push -- train_evaluate.py`. The stash was verified identical to the working copy (`cmp`) and dropped. Nothing was lost, staged or committed.

### Executed verification (actual output)
- Independent cross-checks (scikit-learn/scipy/separate shuffle code): quality rows agree within 8.9e-16; 600/600 shuffled values reproduced; 18/18 models reproduce their assignments via the single PCA; 0 group/representative mismatches; 1,296 = 216 + 1,080.
- `pytest checks -q` → 179 passed; `pip check` clean; `git diff --check` clean; all 23 earlier artifacts byte-identical.

### Files
`train_evaluate.py` (guard order in `run_stage4`), `checks/test_clustering.py`, documentation.

---

## Interaction #15 — Implementation: G-FREEZE (freeze record, frozen official test evaluation, bootstrap, mistakes)

- **Date:** 2026-11-26
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No. The student approved the results in principle (2026-11-26).

### Prompt (excerpt)
> G-FREEZE — Frozen Official Test Evaluation. The student explicitly approves starting G-FREEZE. … The freeze record must exist and be verified before any official test content is accessed. … Avoid circular self-referencing hashes … Preserve all existing development rows and their values exactly. … Never select a new threshold using the official test results. … Adapt all seven [tests] … Do not delete these tests, reduce their original guarantees or weaken production freeze protections merely to make them pass. … Report unfavourable results as clearly as favourable results.

### What the AI did (response excerpt)
- Extracted the Stage 3 row builders into shared functions (`score_rows`, `calibration_rows`, `metrics_frame`, …), so the test rows use exactly the development schema. The Stage 3 isolated rerun stayed byte-identical.
- `run_freeze`, `verify_freeze`: the payload hash covers `inputs` + `determined` without `freeze`, so it cannot reference itself; a separate manifest lists 45 file hashes and the development byte prefixes of the three result files. The approved wording update is applied once, before hashing, and refuses any other change.
- `run_test_evaluation` (write once, then verify byte-for-byte), `_duplicate_audit` (report-only), `verify_frozen_reproducibility` (DEC-24), CLI `--stage freeze|test|verify`. `all` only verifies after the freeze.
- Rehearsed the freeze on a temporary copy (no test access), froze canonically, ran a trial test evaluation on a frozen copy, then the canonical one.
  > "[test] written: n=480 run_id=test-06de1b2430ad; … tfidf acc=0.9375 macroF1=0.9373 logloss=0.3879; encoder acc=0.9437 macroF1=0.9437 logloss=0.2290; route acc=0.9437 macroF1=0.9437 logloss=0.1878"
- Adapted the seven documented tests with explicitly non-frozen temporary configs (`checks/conftest.py::nonfrozen_config_text`); added `checks/test_gfreeze.py` (21 checks, including SW-02 with permuted test labels).

### Decision
Student decisions given in the prompt: G-FREEZE approval, the wording update, and the frozen values to verify. AI choices for review: the freeze/manifest design and prefix tracking (DEC-38), the new result files (`review_outcomes.csv`, `bootstrap_resamples.csv`, `test_duplicate_audit.csv`), and Route mistakes with text in `test_mistakes.csv`. No decision, model or threshold was changed after the test results were seen.

### Executed verification (actual output)
- Before: HEAD `9845393` = `origin/main`, clean; 179 passed; 49 hashes recorded; no `freeze`, no test artifacts.
- `git diff --numstat`: 0 removed lines in the three result files; HEAD bytes are an exact prefix; +628 / +1,920 / +26 rows.
- Independent recomputation with scikit-learn and separate code: max difference 2.2e-16; bootstrap interval identical. `--stage verify` and the default command reproduce everything.
- `pytest checks -q` → 201 passed; `pip check` clean; `git diff --check` clean.

### Files
`train_evaluate.py`, `checks/conftest.py`, `checks/test_models.py`, `checks/test_calibration.py`, `checks/test_clustering.py`, `checks/test_gfreeze.py`, `config.json` (`determined`), `models/freeze_manifest.json`, `models/clustering/clustering_registry.json` (wording), `data/processed/test.csv`, `test_manifest.json`, test rows in the three Stage 3 CSVs, the five new `results/` files, `docs/gfreeze_test_notes.md`. Not committed.

### Follow-up: clarifications requested with the approval (2026-11-26)
> "Before committing, clarify the exact chronology of the rehearsal that reported 2,960 raw test rows. Confirm that any access to real official test messages occurred only after a valid, verified freeze … Also confirm that the freeze manifest itself is integrity-checked … Ensure the Stage 6 agent will not be allowed to access official test messages or test-derived artifacts."

The AI checked the session record and the code:
- the freeze rehearsals ran on copies without the raw test file
- the 2,960 came from the trial evaluation on a copy made after the verified canonical freeze, and `run_test_evaluation` verifies the freeze before its first raw-file access
- the value was a reporting field only
- `verify_freeze` checks the manifest hash before reading the manifest
- the only pre-freeze opening of the raw test file was the permitted Stage 1A structure check in the suite

Added `TEST_DERIVED_FILES` / `TEST_ROWS_IN_SHARED_FILES` and a completeness check (DEC-39). No frozen decision, model or result changed. Suite → 202 passed.

---

## Interaction #16 — Checking/debugging: defects found while implementing G-FREEZE

- **Date:** 2026-11-26
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** No. The AI's own checks found these issues, so they are **not** counted as student corrections.

### Prompt (excerpt)
Same G-FREEZE prompt as #15: "If any genuine correctness defect is found, document it explicitly."

### What happened and the fix
| Finding (actual) | Cause | Fix |
|---|---|---|
| Freeze rehearsal on a temporary copy: `FreezeError: … config.json frozen payload (inputs + determined without 'freeze') changed` | `_note` was regenerated (to list G-FREEZE) after the payload had been hashed | The final `determined` (with the new `_note`) is hashed; only `freeze` is excluded. Rehearsal then verified; the canonical freeze matched it |
| Trial test evaluation on a frozen copy: `"n_raw_rows": 2960` | Computed from the largest kept `source_row` instead of the raw row count | Taken from `verify_test_structure` (3,080). Fixed before the canonical run; the trial copy was discarded |
| Suite after the freeze: `15 failed, 155 passed, 9 errors`, including `test_predictions_file_structure_and_validity`, `test_metrics_file_structure_and_recomputation`, `test_calibration_file_bins_thresholds_and_saved_rule` | **The Stage 4 audit's "complete" seven-item list was incomplete:** these three tests assumed development-only result files. Three more failures followed from authorised changes (frozen Stage 3 hash constants of the now-extended files, the old wording, the freeze guard preceding the rerun guard) | The fixture selects development rows (assertions unchanged); a new check verifies that the development block is unchanged and precedes the test rows; the other three were adapted as described in PROJECT_STATUS |
| Two of my new assertions were wrong: the tail parser read `subset` by column position (wrong for `calibration.csv`), and a tamper test replaced a string (`0.9258`) that does not occur in the file, so it "DID NOT RAISE" | Test-code errors | Parse by header names; tamper a located development-row byte |

### Executed verification (actual output)
- Mutation checks: file-hash verification disabled → "2 failed"; mismatch silently overwriting → "1 failed"; both restored (`cmp`).
- Full suite → 201 passed.

### Files
`train_evaluate.py`, `checks/test_calibration.py`, `checks/test_clustering.py`, `checks/test_gfreeze.py`.

---

## Interaction #17 — Implementation: Stage 5 Streamlit application

- **Date:** 2026-11-26
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No. The student later approved Stage 5 (#19) without technical corrections to this work.

### Prompt (excerpt)
> Stage 5 — Statistical Web Application. The student explicitly approves starting Stage 5. … Create a professional local Streamlit application for a bank's customer-support manager. … Never retrain models, refit transformations, recalibrate probabilities, select thresholds, rerun clustering or recompute official evaluation statistics at application startup. … Perform a real headless Streamlit startup check and a walkthrough of all four screens. Distinguish automated interaction tests from actual visual or manual verification.

### What the AI did (response excerpt)
- `app_data.py` (pure data layer: saved-artifact tables, `RouteService` inference through the frozen `models` functions, refusal of `test` on Data overview), `app_charts.py` (Plotly), and `app.py` (sidebar navigation, four screens and the placeholder, cached read-only loaders, downloads exporting the displayed DataFrames, deep links).
- `checks/test_app.py` (50 checks, including an AppTest walkthrough that spies on every fit/stage entry point and compares all canonical hashes).
- Real headless server (`/_stcore/health` → `ok`); genuine screenshots captured with headless Chrome over the DevTools protocol and inspected (`docs/screenshots/stage5/`).

### Decision
Student decisions: Stage 5 approval and AMB-06/07. AI choices for review (DEC-40): module split, default views (Compare opens on Route / official test), `?enquiry=` deep link, "None" display for undefined values, saving screenshots under `docs/`.

### Executed verification (actual output)
- Before: HEAD `45c3744` = `origin/main`, clean; 202 passed; freeze verified; 60 hashes recorded.
- After: `pytest checks -q` → 252 passed; `pip check` clean; `git diff --check` clean; freeze verified; all 60 preflight artifacts byte-identical; `git status` shows only new files plus documentation.

### Files
`app.py`, `app_data.py`, `app_charts.py`, `checks/test_app.py`, `docs/screenshots/stage5/*.png`, documentation. Not committed.

---

## Interaction #18 — Checking/debugging: what the screenshots revealed

- **Date:** 2026-11-26
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** No. The AI's own checks found these issues, so they are **not** counted as student corrections.

### What happened and the fix
| Finding (actual) | Cause | Fix |
|---|---|---|
| The first headless screenshots were ~15 KB and identical in size; viewing one showed only Streamlit's grey loading skeleton | Chrome `--virtual-time-budget` ends before the app's websocket session delivers content | Not used as evidence. Replaced by real-time capture over the DevTools protocol, polling for each screen's own text |
| The sidebar looked clipped in screenshots | A DOM probe showed it intact (left 0, width 300, no transform); the cause was `captureBeyondViewport` with a device-metrics override | Captured with a natively tall window; the sidebar renders fully |
| Tab screenshots still showed the first tab | My selector `button[role=tab]` matched nothing (tabs are `div[role=tab]`) | Real mouse events at each tab's centre; panels C and D then rendered and were inspected |
| Truncated Route status/confidence cards, clipped "suggested" annotation; Compare defaulting to the uninformative baseline; captions claiming "blank" where Streamlit shows "None"; "95 %" bootstrap label; truncated encoder label | Layout and wording choices visible only in a real render | Fixed: smaller metric font, wider columns, shorter labels with help text, axis room, Route as the Compare default, corrected captions, "2.5–97.5 %" label |
| An AppTest check compared selectbox options with raw values | AppTest returns the formatted labels | Compared with the labels, and asserted that the test option is absent |

### Executed verification (actual output)
- Mutation checks: Route ignoring T → "2 failed"; a hidden K-means fit in a loader → "1 failed"; restored (`cmp`).
- Final suite → 252 passed; server log: 0 errors.

### Files
`app.py`, `app_charts.py`, `checks/test_app.py`.

---

## Interaction #19 — Implementation: Stage 5 presentation redesign

- **Date:** 2026-11-26
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No. Midway, the student said: "We are overengineering the UI redesign … Stop debugging automated screenshots. I will inspect the website manually." That is a scope and process instruction, not a technical correction, so it is not counted.

### Prompt (excerpt)
> Stage 5 — Premium UI/UX Redesign … make this application look like a credible financial-services product … Frozen science unchanged … Do not stage, commit or push. Do not begin Stage 6.

### What the AI did
- Design research:
  - Only the Stripe Apps design guidelines and IBM Carbon data-visualisation guidance could be read.
  - Revolut returned HTTP 403; Wise, Visa and American Express gave empty shells or redirects. No lessons are attributed to them.
- Defined an original design system:
  - `.streamlit/config.toml` theme
  - tokens and components in `app_ui.py`
  - restyled `app_charts.py`
- Split screens into `views/*.py` under a grouped `st.navigation` shell.
- Redesigned all four screens and the placeholder. Details: PROJECT_STATUS "Stage 5".
- Reordered display columns so readable names come first. The data values are unchanged.
- Adapted `checks/test_app.py` to the new navigation and components.

### Problems found during the work (the AI's own, fixed)
| Finding | Fix |
|---|---|
| `_layout(**kw)` raised "multiple values for keyword argument" when a chart overrode `margin` or `plot_bgcolor` | Merge the defaults with the overrides before `update_layout` |
| A test helper matched the CSS `<style>` block instead of the decision card | Match the card element and exclude `<style>` |
| `/route` returned "Page not found": Streamlit serves the default page only at `/` | Removed the misleading `url_path`; test updated |
| The primary Route button label was invisible (navy on navy), seen in a headless capture | Explicit white label colour for primary buttons |
| A trailing comment placed before a comma broke `app.py` (SyntaxError in the server log) | Fixed; a fresh server log shows no errors |

### Executed verification (actual output)
- `pytest checks -q` → 259 passed; `pip check` clean; `git diff --check` clean; `verify_freeze` passes; 60 preflight artifacts byte-identical to the hashes recorded before Stage 5.
- Headless server: health `ok`; `/`, `/overview`, `/compare`, `/groups`, `/agent` → HTTP 200.
- No manual walkthrough of the redesigned app has been recorded. The student is reviewing it.

### Files
`app.py`, `app_ui.py`, `app_charts.py`, `app_data.py` (column order only), `views/*.py`, `.streamlit/config.toml`, `assets/*.svg`, `checks/test_app.py`, documentation. Not committed.

### Outcome
- The student approved it: "The student approves the redesigned UI and Stage 5 implementation."
- Manual checks actually performed, as reported by the student:
  - Before the redesign, a hand test of the Route screen: automatic routing and human review both worked.
  - An inspection of the redesigned website before approving. Its details were not reported, so no further results are recorded.
- On the student's instruction, `docs/screenshots/stage5/` (the pre-redesign screenshots referred to in #17 and #18) was deleted; no new screenshots were captured.
- After the approval: `pytest checks -q` → 259 passed; `verify_freeze` passes.

---

## Interaction #20 — Design: Stage 6 decisions and LLM provider
- **Date:** 2026-12-06
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Design
- **Corrected / rejected suggestion:** The AI's provider recommendation (paid Anthropic Claude API) was rejected by the student, who chose the Gemini API free tier to keep the project at zero additional cost. This is a cost/provider decision rather than a technical correction of AI output, so, following this log's counting rule, it is **not** counted in the tracker.

### Prompt (excerpt)
> I approve starting Stage 6 — LLM Analysis Agent, subject to the approval of the remaining open design decisions. … For each ambiguity, explain the available options, your recommended choice and the reasoning. For the LLM provider, consider cost, tool-calling reliability, implementation complexity and suitability … Do not select a paid provider, introduce an SDK, or make an external API call without my approval.

### What the AI did (response excerpt)
- Audited the repository (HEAD `76723d8` = origin/main; 259 checks; `pip check`; `verify_freeze`; full `--stage verify`) and found that the docs still called Stage 5 uncommitted and that one PROJECT_STATUS table row had been corrupted by a regex replacement.
- Found that the shared result files keep development rows as a byte prefix recorded in the freeze manifest, and proposed reading only that prefix so the agent never reads test rows.
- Proposed AMB-12 (group filters require `split="fit"`; intersections; empty filters allowed), AMB-13 (calibration content where saved, plus an optional `mistake_pairs` list), AMB-14 (a failed result makes the next request a correction), AMB-18 (JSONL traces), and recommended the Anthropic API with cost estimates.

### My decisions (student, quoted)
> I approve all your recommendations regarding AMB-12, AMB-13 (including mistake_pairs), AMB-14, AMB-18 and DEC-13. However, I want this project to have zero additional financial cost. For AMB-15: Use the Gemini API free tier … Commit-worthy demonstration traces should be saved, but ignore routine application traces and never expose API credentials.

### Executed verification
- The AI then read the official Gemini pricing, models, rate-limit and terms pages and the installed `google-genai` 3.7.0 source. Results are recorded in PROJECT_STATUS "Stage 6": free-tier quotas are not published for these models, and the free-tier data-use and EEA/UK/Switzerland terms apply.

### Files
SPEC.md DEC-41, DEC-42 (AMB-12/13/14/15/18 resolved), PROJECT_STATUS.md "Stage 6".

---

## Interaction #21 — Implementation: tools, controller, provider adapter and agent screen
- **Date:** 2026-12-06
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No.

### Prompt (excerpt)
> Implement all Stage 6 requirements, including TOOL-01–13, AGT-01–14, ERR-01–10 … Enforce DEC-26 and DEC-39 at the Python data-access layer, independently of the LLM, schemas and controller … Use a scripted fake LLM client for deterministic automated testing without API calls.

### What the AI did
- `tools.py`:
  - five tools with an allow-listed, hash-checked data-access layer
  - shared result files read only to their development prefix
  - provider-independent strict schemas, a fixed registry and Python validation
  - structured results
- `agent.py`: the bounded controller (16 / 12 / 2, one request per turn, evidence check) and trace storage.
- `llm_client.py`:
  - Gemini adapter with automatic function calling off and replies resent unchanged
  - scripted fake client
- `prompts/analysis_agent.txt` and the screen-5 view.
- 119 new checks:
  - each tool against reference values computed independently from the saved files
  - open spies on direct tool calls
  - every limit and failure path
  - prompt injection
  - stubbed Gemini SDK round trips
  - AppTest of the screen

### Executed verification (actual output)
- `pytest checks/test_tools.py` → 90 passed on the first run; `pytest checks/test_agent.py` → 29 passed.
- Mutation check: making `is_correction` always false made 4 agent checks fail. The original was restored, and the suite passed again.
- Full suite → 378 passed; `pip check` clean; headless server: all five page paths return HTTP 200.

### Files
`tools.py`, `agent.py`, `llm_client.py`, `prompts/analysis_agent.txt`, `views/agent.py`, `app.py`, `checks/test_tools.py`, `checks/test_agent.py`, `checks/test_app.py`, `requirements.txt`, `.env.example`, `.gitignore`. Not committed.

---

## Interaction #22 — Checking/debugging: a stale shell API key and a misclassified error
- **Date:** 2026-12-06
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** The AI's own first version was revised after an executed check (self-revision; not counted).

### What happened
- To check the "no key configured" message, the AI ran `python agent.py --question "test"` with no `.env` present. It expected a configuration error.
- Instead, the command used a `GEMINI_API_KEY` exported by the student's `~/.zshrc` and made one request to the Gemini API. Google returned `400 API key not valid` (no tokens, no answer).
- The key's shape was checked without printing it: it starts with `AIza` but has 45 characters, where standard keys have 39.

### Defects found (the AI's own, fixed)
| Finding | Fix |
|---|---|
| The process environment overrode the project `.env`, so a stale shell key would silently replace a newly configured one | `.env` now takes precedence; the key's source (never the value) is shown in the CLI and on the screen |
| HTTP 400 "API key not valid" was reported as a service failure | Classified as `auth`; another 400 is still `service` |

### Executed verification (actual output)
- The saved failure trace contains neither the key nor any key-shaped string (checked).
- New checks for `.env` precedence and the 400 classification were added; `pytest checks/test_agent.py checks/test_tools.py` → 119 passed.

### Outcome
- The live worked request is **blocked** until the student provides a valid free key. No successful live run has happened.

---

## Interaction #23 — Checking/debugging: live Gemini runs, overload errors and two integration defects
- **Date:** 2026-12-06
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`); runtime LLM Gemini (`gemini-3.8-flash`, then `gemini-3.6-flash`, free tier)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** The AI's own code was revised after executed live checks (self-revision; not counted). The model switch was the student's decision (option B), not a correction of AI output.

### Prompt (excerpts)
> Before I enter the key: Verify that .env is ignored by Git … Verify that the project .env takes precedence over the old shell API key … Do not read, print, modify or remove the old key in ~/.zshrc … The application is intended for academic use in Israel.

> Stop the current background retry. Inspect the full logs and report the exact API errors and number of attempts. If Gemini is returning 503 overload errors, do not retry indefinitely.

> I approve option B: use gemini-3.6-flash … Allow a maximum of two worked-request attempts. Set explicit request and overall execution timeouts … Reconcile the inconsistent attempt counts in your previous report. Validate the worked-request answer against the saved reference values, without hardcoding the answer or rejecting alternative valid examples.

### What happened and what the AI changed
- **Pre-key hardening:**
  - An empty `GEMINI_API_KEY` in `.env` no longer falls back to the shell.
  - Provider errors are redacted.
  - Only allow-listed free-tier models are accepted.
  - A metadata-only `--check-model` was added.
  - Region and terms were checked: Israel is an available region.
- **Live runs with `gemini-3.8-flash`:** 5 × 503 "high demand" and 2 × 504 "Deadline expired". The 504s were our own 120 s timeout, which the SDK sends as `X-Server-Timeout`.
- **Defect 1:** one run got a real model reply, but the AI's trace scrubber base64-decoded the opaque thought signature (`binascii.Error: Incorrect padding`). The exception escaped the controller, so the trace was lost. A `grep` filter in the AI's retry command also hid one attempt's output. The AI's first attempt report miscounted the 503s (6 instead of 5); the corrected record is in PROJECT_STATUS "Stage 6 live verification".
- **Defect 2:** after the switch to `gemini-3.6-flash`, the in-app run failed before any request with "partially initialized module 'agent'". The screen file `views/agent.py` shadowed the `agent.py` controller when its folder came first on `sys.path`; pytest had hidden this because `conftest.py` puts the repository root first.
- **Defect 3 (latent):** the new key does not have the `AIza` shape, so pattern-only credential guards would miss it.

### Fixes
- The scrubber never decodes signatures.
- An unreadable reply becomes a visible `malformed` failure; an unexpected client error becomes a recorded `internal` failure.
- The screen was renamed `views/assistant.py` (link still `/agent`).
- Traces are checked against the configured key's exact value.
- Request timeout 180 s, overall time limit 600 s per question.
- Each fix has a regression check.

### Executed verification (actual output)
- `gemini-3.6-flash` minimal request: `ping(x=1)` function call with a provider ID, 103 tokens, 10.6 s.
- Worked request:
  - Attempt 1: `get_metrics` OK, then 503.
  - Attempt 2: answered (`worked_request_a2c3cd7a5a2d`, 131.2 s, 19,503 tokens).
  - App demonstration: answered (`worked_request_app_bf75fbc98da1`, 31.6 s, 19,902 tokens).
- Both traces pass all 22 checks against references recomputed from `predictions.csv`: unique largest pair `card_delivery_estimate` → `card_arrival`, 3 of n = 230, run `dev-a4ac9cfe8fe4`, genuine examples, dependent second call.
- `pytest checks` → 394 passed; `pip check` and `git diff --check` clean; `--stage verify` reproduced the frozen results.
- No key in any committable file, trace or log.

### Files
`llm_client.py`, `agent.py`, `views/assistant.py` (renamed), `app.py`, `checks/test_agent.py`, `checks/test_app.py`, `.env.example`, `results/agent_traces/demonstrations/*.json`, documentation. Not committed.

---

## Interaction #24 — Checking/debugging: independent review of commit 317edd2 (five corrections)
- **Date:** 2026-12-06
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`); independent review by ChatGPT, arranged by the student
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** **Yes, counted.** The review identified five real defects in AI-written Stage 6 code. Each was reproduced before fixing. These are substantive technical corrections of AI output, not process preferences.

### Prompt (excerpt)
> An independent ChatGPT review of commit 317edd2 has confirmed that the Stage 6 architecture, saved results, worked-request answers and frozen-artifact preservation are correct. Before final Stage 6 approval, investigate the following review findings … Verify each finding independently before changing anything. Explain if a finding does not require a fix. Add targeted regression tests for confirmed issues.

### Verification before fixing (actual reproductions; scripted fake client or stubbed SDK, no API call)
1. **Deadline:** with a 1.0 s budget, a slow request ended at 1.52 s and its reply was accepted; no remaining budget was passed to the client.
2. **Call IDs:** two ID-less provider replies both produced call ID `call-0`.
3. **Path validation:** refusing `data/processed/test.csv` through `read_bytes` / `csv` / `json` first opened `config.json` and `models/freeze_manifest.json`. The AI's own earlier spy test asserted only that no *test* file was opened, so it missed this.
4. **Credentials:** a question containing a key was sent to the provider, and the unredacted trace stayed displayable and downloadable after the save was refused.
5. **Exceptions:** `new_history`, `append_reply`, `append_tool_results` and the prompt read each crashed `run_question`.

### Fixes
- Remaining-budget request timeouts (min(180 s, remaining)), plus a 5 s minimum before starting a turn.
- Per-client synthetic call IDs, never sent back; trace-level de-duplication with `provider_call_id`.
- Path validation before any I/O.
- Credential refusal before sending, with redaction of every returned, displayed, downloaded and saved trace.
- Structured `setup` / `internal` failures that keep completed calls.
- Details: PROJECT_STATUS "Independent review of commit 317edd2"; SPEC DEC-41(j), DEC-42(c).

### Executed verification (actual output)
- 11 new regression checks.
- Mutation tests: reverting each fix made its check fail.
  - One first version did not catch the call-ID mutation, because the controller's de-duplication masked it. The test was strengthened to check the adapter's own IDs, and it then failed as intended.
- `pytest checks` → 405 passed; `pip check` and `git diff --check` clean.
- `verify_freeze` and `--stage verify` reproduced the frozen results.
- Demonstration traces unchanged.
- The credential scan found no real key. One broader-pattern hit was a deliberately fake test value already present in `317edd2`.
- No live API call was made.

### Files
`agent.py`, `llm_client.py`, `tools.py`, `views/assistant.py`, `checks/test_agent.py`, `checks/test_tools.py`, documentation. Not committed.

---

## Interaction #25 — Implementation: Stage 7 test set, evaluation runner and quota guard (offline)
- **Date:** 2026-12-06
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No.

### Prompt (excerpts)
> Prepare exactly 12 manager questions … Before any live agent execution: compute reference values independently … define explicit, objective pass conditions … accept alternative valid tool sequences … select four questions for repeated testing … Do not perform live API calls yet.

> RPM: 5 requests per minute. TPM: 250,000 input tokens per minute. RPD: 20 requests per day … Ensure the evaluation runner supports stopping and resuming without duplicating executions, losing traces or changing the experimental configuration. Track actual API requests, not just completed agent executions.

### What the AI did
- Closed Stage 6 in all documentation:
  - commits `317edd2` + `856503c`, the student's approval, the second review (as student-reported), 405 checks;
  - removed stale "awaiting approval" and "uncommitted" statements, and fixed CLAUDE.md's outdated command comments.
- Wrote `agent_evaluation.py`:
  - 12 questions; references computed with the tool functions and cross-checked independently;
  - objective, tool-grounded pass conditions; a 20-execution plan (first runs before repeats);
  - a fixed-configuration check covering prompt, settings, schemas and code hashes;
  - a quota guard (13 s pacing, 18/day budget, 6-request reserve, hard cap), a per-request ledger and interruption detection;
  - an offline dry run and re-scoring.
- Wrote `results/agent_evaluation/manual_comparison.csv` with blank timing columns for the student, and 30 offline checks.

### Problems found during the work (the AI's own, fixed)
| Finding | Fix |
|---|---|
| The G-FREEZE completeness check failed: `agent_tests.json` has "test" in its name and contains the Route classifier's three official-test figures (used only for leak checks) | Classified as test-derived (`train_evaluate.TEST_DERIVED_FILES`), so the agent's data layer refuses it; the check was not weakened |
| The code fingerprint omitted modules the agent's behaviour depends on (`train_evaluate.py` refusal list, `app_data.py` Route service) | Added to the fingerprint; `agent_tests.json` re-prepared (references unchanged) |

### Executed verification (actual output)
- `pytest checks` → 436 passed.
- Mutation checks: disabling grounding, the test-figure leak check, or the never-re-run rule each made checks fail.
- `dry-run` → 20/20 with a scripted fake LLM; `--stage verify` reproduced the frozen results.
- Clean clone of `856503c`: download + prepare were byte-identical; 405 passed, 0 skipped.
- No live API call.

### Files
`agent_evaluation.py`, `checks/test_agent_evaluation.py`, `results/agent_evaluation/agent_tests.json`, `results/agent_evaluation/manual_comparison.csv`, `train_evaluate.py` (test-derived list), documentation. Not committed.

---

## Interaction #26 — Checking/debugging: student's pre-campaign review of the Stage 7 design (corrections)
- **Date:** 2026-12-06
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** **Yes, counted.** The student's review corrected substantive weaknesses in the AI's Stage 7 design:
  - the Q11 pass condition accepted an arbitrary group;
  - the validators checked mere presence of numbers and IDs, not meaning;
  - the quota guard ignored requests made before the campaign;
  - the hard cap left no headroom for an execution in progress.
  These are technical corrections, verified by reproduction.

### Prompt (excerpt)
> Q11: the question "Show me that group" is missing the group ID. The default clustering configuration does not resolve that ambiguity. Do not accept an arbitrarily selected group … Verify that the validators check the actual meaning of answers, numerical precision and units, quoted message texts, distinct source IDs and evidence returned by tools … Verify that the daily quota guard accounts for requests made before the campaign … Do not claim that the complete Stage 7 fresh-clone installation requirement has already passed.

### Verification before changing (actual)
- **Q11:** "Using the default (K-means, k = 12), group 5 has 116 messages." passed.
- **Validators:**
  - swapped accuracy/macro-F1 passed;
  - "mean 54.2 words" passed for a characters question;
  - Q08 IDs with no text, and IDs with invented text, passed;
  - a reversed worked-request direction without texts passed;
  - the "Card delivery" vs "Card delivery time" case was already rejected.
- **Quota:** the guard counted only its own ledger, and the hard cap equalled the start budget.
- **Clean clone:** the earlier report's clean clone tested the previous commit with the existing environment. The AI had described it as "clean-clone verification" without saying that the full requirement (fresh environment, current commit) was not met.

### Changes
- **Validators:**
  - field-level grounding;
  - clause-level label association with competing labels;
  - "%" required for percentages, and unit words;
  - boundary-safe category names, and the recorded/predicted direction;
  - quoted original texts with distinct genuine IDs;
  - count and n adjacency.
- **Q11:** clarification only.
- **Isolation check:** official-test values never reach the provider, the prompt or the traces.
- **Quota:** a dashboard baseline per session, anchored to the ledger position; start rule 18 − 6; hard cap 20, recording partial executions as infrastructure failures with their calls kept; outcome classes.
- **AT-06:** protocol written.
- **Clean clone:** the status is documented precisely, and AC-01 is marked pending.

### Problems found during the work (the AI's own, fixed)
- The first nearest-label rule would have rejected the natural sentence "211 routed automatically and 18 go to human review". It was replaced with clause-level association.
- The first count/n rule rejected "3 mistakes of n = 230". Adjacency patterns replaced it.
- The baseline compared timestamps, so a request in the same second as the report was missed. It is now anchored to the ledger row count.
- Two mutations (competing labels; Q11 with a question mark) first went undetected. Targeted checks were added.

### Executed verification (actual output)
- `pytest checks` → 449 passed; dry run 20/20.
- All seven mutations are caught.
- The two genuine Stage 6 live worked-request answers pass the stricter validator.
- `--stage verify` reproduced the frozen results; the credential scan is clean.
- No live API call.

### Files
`agent_evaluation.py`, `checks/test_agent_evaluation.py`, `results/agent_evaluation/agent_tests.json`, `results/agent_evaluation/manual_comparison.csv`, `docs/stage7_manual_comparison.md`, documentation. Not committed.

---

## Interaction #27 — Checking/debugging: independent review of checkpoint ff1f40b (validator edge cases)
- **Date:** 2026-12-06
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`); review by ChatGPT, arranged by the student
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** **Yes, counted.** Five edge cases in the AI's validators were confirmed by reproduction and corrected.

### Prompt (excerpt)
> Q01: "Card delivery time: 23" must not pass as an answer about Card delivery. Q10: an invented official-test accuracy must also fail … Require a genuine refusal. Q11: an answer that describes a group without source IDs and then asks for clarification must fail. Verify that numerical claims formatted inside Markdown backticks are not silently excluded … Ensure unsupported-claim reporting distinguishes unsupported numerical or factual claims from unsupported source/run IDs.

### Verification before changing (actual)
- "Card delivery time: 23" passed Q01.
- "official test accuracy is 97.2%" passed Q10.
- "Group 0 has 33 messages … Which group do you mean?" passed Q11.
- Backticks failed in both directions: a correct "accuracy `0.9174`" failed, and an invented "`0.97`" passed Q10.
- Only unsupported IDs were reported.

### Changes and verification (actual output)
- **Changes:** a category-exact clause for Q01; a `genuine_refusal` condition for Q10; a stricter `clarification_required` for Q11; code spans unwrapped rather than removed; precision-aware `unsupported_numbers()` with separate CSV columns.
- **Tests:** 6 new regression checks; disabling each new rule made checks fail.
- **Test set:** `agent_tests.json` was re-prepared; questions, references, plan and configuration are identical to `ff1f40b`.
- **Suite:** `pytest checks` → 458 passed; dry run 20/20; `--stage verify` reproduced the frozen results.
- **Live answers:** both genuine Stage 6 answers pass, with no unsupported claims.
- No live API call.

### Problem found during the work (the AI's own, fixed)
- The first version of the Q11 rule rejected a valid clarification that listed the group-number range "0-11". Exact group-ID ranges for the configured k values are now treated as settings, not claims; treating all small integers as supported would have hidden wrong counts.

### Files
`agent_evaluation.py`, `checks/test_agent_evaluation.py`, `results/agent_evaluation/agent_tests.json`, documentation. Not committed.

---

## Interaction #28 — Checking/debugging: first live campaign execution (E01) reveals a validator gap
- **Date:** 2026-12-06
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`); runtime LLM `gemini-3.6-flash` (free tier)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** No (no change has been made; the decision is the student's).

### What happened (actual)
- **Session:** `run --already-used-today 18 --reserve 2 --daily-budget 20`. E01 (Q01) was answered with 2 requests and 8,179 tokens in 15.7 s. The guard then counted 20/20, so E02 was not started.
- **Answer:** "On the selection subset (total n = 230, run ID `dev-a4ac9cfe8fe4`), there are 23 messages in the `card_arrival` category (Card delivery)."
- **Evaluation:** the count condition passed, but `no_unsupported_ids` failed. The run ID is genuine but came from the settings record (`development_run_id`), not from a tool result; `get_data_summary` returns no run ID.

### Assessment and decision
- The predefined condition, written by the AI, did not foresee that the settings record legitimately supplies a run reference. This is a validator false negative, not an incorrect statement by the agent.
- Following the no-tuning rule, E01 stays recorded as failed. The options are documented for the student (PROJECT_STATUS "Open items").

### Executed verification
- `agent_evaluation.py evaluate`: the saved and re-scored evaluations agree.
- `pytest checks` → 458 passed.
- The campaign files contain no credentials.
- `agent_tests.json` and the frozen artifacts are unchanged.

### Files
`results/agent_evaluation/agent_traces.jsonl`, `agent_results.csv`, `api_requests.csv`, `campaign_log.jsonl`, `quota_baseline.jsonl`, documentation. Not committed.

---

## Interaction #29 — Implementation: post-campaign-start evaluation correction C1
- **Date:** 2026-12-06
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No. The AI found the gap itself (#28); the student chose the remedy (option B).

### What the AI did
- Added correction C1 in `agent_evaluation.py` only. `no_unsupported_ids` also accepts run IDs found in the trace's recorded settings record, and only when that record's hash equals the frozen `settings_sha256`.
- Kept the original evaluation path as the default.
- Added `write_corrected_results()`, which produces `agent_results_corrected.csv` (all executions, original vs corrected) and `evaluation_corrections.json`. The runner and `evaluate` regenerate them.
- Did not touch the agent, the questions, the references, the stored conditions or any original record.

### Executed verification (actual output)
- E01: original failed, corrected passed (`evaluate`).
- SHA-256 of `agent_traces.jsonl`, `agent_results.csv`, `api_requests.csv`, `campaign_log.jsonl`, `quota_baseline.jsonl`, `agent_tests.json`, `agent.py`, `tools.py` and `llm_client.py`: identical before and after. The campaign fingerprint still matches.
- 4 regression checks; 2 mutation checks caught. `pytest checks` → 462 passed; `--stage verify` reproduced the frozen results. No API request.

### Files
`agent_evaluation.py`, `checks/test_agent_evaluation.py`, `results/agent_evaluation/agent_results_corrected.csv`, `results/agent_evaluation/evaluation_corrections.json`, documentation. Committed by the student in `a0a4e3a` ("stage 7 b"); independently reviewed by ChatGPT and approved by the student on 2026-12-07.

## Interaction #30 — Checking/debugging: live campaign session 2 (E02–E09) and a second validator gap (E03)
- **Date:** 2026-12-07
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking/debugging
- **Corrected / rejected suggestion:** No.

### Prompt (excerpt)
> ChatGPT independently reviewed commit a0a4e3a and approved evaluation correction C1. The student also approves C1. … I explicitly approve continuing the official Stage 7 live campaign. Resume from E02. Never repeat E01. … Use a daily budget of 20 and a starting reserve of 2 requests, without a fixed execution-count limit. … Do not silently fix or discard unexpected results.

### What happened (actual)
- Pre-run checks: HEAD `a0a4e3a` = origin/main, clean; frozen hashes unchanged; `--stage verify` reproduced the frozen results; E01 re-scored unchanged; 462 checks passed. The dashboard showed 0 requests used today (student).
- Session: `run --already-used-today 0 --reserve 2 --daily-budget 20`. E02–E09 ran with 19 requests and 88,287 tokens; the guard then stopped before E10 (19 + 2 > 20). E06 ended with a Gemini 504 at the 180 s request timeout and was recorded, not retried.
- Scores E01–E09 at the end of the session: original 5/9, C1 7/9 (C1 + C2: 8/9 after correction C2, #31).

### Problem found (the AI's own analysis)
- E03's answer was correct and grounded, but both `number` conditions failed. Reproduced read-only: `_clauses()` splits at parentheses, so "Mean message length (characters): 54.20" puts the label and the value in different clauses. A diagnostic call with "in characters" instead of "(characters)" passes.
- Nothing was changed: under the no-tuning rule, E03 stays failed in both scores. Recorded as AMB-20 for the student's decision.

### Files
`results/agent_evaluation/` (records appended; corrected file regenerated), `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `ROADMAP.md`, `README.md`, `SPEC.md`, `ai_log.md`. Not yet committed as of 2026-12-07.

## Interaction #31 — Implementation: evaluation correction C2 (resolves AMB-20)
- **Date:** 2026-12-07
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No. The AI found the gap (#30); the student approved the remedy.

### Prompt (excerpt)
> I approve evaluation correction C2 to address AMB-20. Fix the validator's handling of parenthetical unit labels, such as "Mean message length (characters): 54.20", without weakening the existing semantic validation rules. Add regression tests for correct parenthetical formatting, incorrect units, swapped mean and maximum values, and incorrect numerical claims. … report three scoring versions separately …

### What the AI did
- In `agent_evaluation.py` only: under C2, a parenthetical holding only a unit word does not split a clause when a `number` / `rate` value is associated with its label. The default clause splitter (original and C1 evaluations) and every other check are unchanged.
- `agent_results_corrected.csv` now reports three versions side by side (original, C1, C1 + C2); `evaluation_corrections.json` defines C2 and the scoring versions; `evaluate` prints all three.

### Executed verification (actual output)
- Offline re-scoring of the 9 saved traces: original 5, C1 7, C1 + C2 8. Only E03 changed, and the original re-evaluation agrees with every saved record.
- SHA-256 of the original records and of `agent_tests.json`: unchanged. No execution was re-run.
- 7 new checks. Five mutations were all caught (C2 disabled: 3 failures; all parentheses merged: 1; C2 on by default: 1; unit check removed: 2; competitor check removed: 2). `pytest checks` → 469 passed.

### Problem found during the work (the AI's own, fixed)
- One new assertion was wrong: it expected "Maximum and mean (characters): 54.20" to fail on the competitor "maximum", but " and " is itself a clause boundary, so "Maximum" was never in the value's clause. The test was changed to "Maximum or mean length (characters): 54.20", which keeps the competitor in the same clause; the validator was not changed.

### Files
`agent_evaluation.py`, `checks/test_agent_evaluation.py`, `results/agent_evaluation/agent_results_corrected.csv`, `results/agent_evaluation/evaluation_corrections.json`, documentation. Committed by the student in `fdc9241` ("stage 7 c").

## Interaction #32 — Checking/debugging: AC-01 fresh-clone installation and reproducibility
- **Date:** 2026-12-07
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking/debugging
- **Corrected / rejected suggestion:** No.

### Prompt (excerpt)
> After implementing C2, complete the outstanding full fresh-clone installation and reproducibility verification (AC-01), using a separate environment and without modifying the existing project environment or frozen artifacts.

### Executed verification (actual output)
- Fresh GitHub clone (`a0a4e3a`) in a scratch directory; new Python 3.11.5 venv; `pip install --no-cache-dir -r requirements.txt`; `pip check` clean; empty Hugging Face cache.
- `data.py download` (checksums verified); `prepare` (byte-identical, `git status` clean); `pytest checks` → 462 passed; `train_evaluate.py --config config.json` and `--stage verify` → freeze verified, `test-06de1b2430ad` and the Stage 3/4 results reproduced, nothing written.
- `streamlit run app.py` headless: health `ok`; all five page paths HTTP 200.
- With the uncommitted package applied: 469 passed; `evaluate` gives 5 / 7 / 8, and the regenerated files are byte-identical to the working copy.

### Finding (reported, not changed)
- `requirements.txt` pins only the 16 direct dependencies; the fresh install resolved newer versions of 7 transitive packages. Results still reproduced exactly. A full constraints file was proposed; the student decided to keep `requirements.txt` unchanged (DEC-44).

### Files
Documentation only (`PROJECT_STATUS.md`, `docs/HANDOFF.md`, `SPEC.md`, `ROADMAP.md`, `README.md`, `CLAUDE.md`, `ai_log.md`). Committed by the student in `fdc9241` ("stage 7 c").

## Interaction #33 — Checking/debugging: AT-06 manual-session record and preliminary comparison
- **Date:** 2026-12-07
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking/debugging
- **Corrected / rejected suggestion:** No.

### Prompt (excerpt)
> The student has completed a manual evaluation session for AT-06 with ChatGPT. Your task is to document the observed results and prepare a preliminary comparison with the existing agent campaign results. … Do not invent missing measurements or observations. … Separate fully comparable observations from guided, repeated, incomplete, or corrected measurements. … No live Gemini API requests.

### What the AI did
- Recorded the student's 12 observations in `manual_comparison.csv`, with six classification columns. Each answer was classified against the `agent_tests.json` references: 7 yes, 3 partial, 1 no, Q11 N/A.
- Validated the reported source IDs against the saved artifacts: all are genuine. Two diagnostic findings, both read-only:
  - Q04's missing third message (`train-01107`) ranks 11th of the 16 Route selection mistakes, so the screen's ten-item list cannot show it.
  - Q09's first reading (110 / 0.77) matches the saved K-means k = 18 setting.
- Added `agent_evaluation.py compare-manual`, an offline, read-only, deterministic comparison over the 9 recorded executions, and two checks.
- Documented the protocol deviations, the limitations and six proposed usability improvements, none of them implemented.

### Executed verification (actual output)
- `pytest checks` → 471 passed. Three mutations of the comparison rules were caught: failed executions counted in agent time (2 failures); invalid manual time reported (1); a missing execution treated as failed (2).
- `evaluate` → 5 / 7 / 8 of 9, with no disagreement. `dry-run` → 20/20. The freeze was verified, and the SHA-256 of 87 protected files and campaign records was unchanged.

### Files
`agent_evaluation.py`, `checks/test_agent_evaluation.py`, `results/agent_evaluation/manual_comparison.csv`, `results/agent_evaluation/preliminary_comparison.csv`, `results/agent_evaluation/preliminary_comparison.json`, `docs/stage7_manual_comparison.md`, documentation. Not yet committed.

### Student decisions and follow-up (2026-12-07)
> The student approves the manual evaluation session as the AT-06 manual measurement, with all documented methodological limitations. No additional manual measurements are required. The student also approves the strict partial classification for Q06, while retaining the correctly derived error rate. One clarification: Q12 included brief guidance to inspect the model selector. …

- These decisions are recorded in `manual_comparison.csv`, the comparison document, `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `SPEC.md` (DEC-43(k)) and `ROADMAP.md`. The final AT-06 analysis stays pending until all 20 executions are recorded.
- Q12 is now `guided_brief` and excluded from the comparable set. The comparable set is now Q02, Q05, Q07 and Q08: median 15 s and median 3.5 clicks, where Q12 had been counted before. `compare-manual` was rerun. The like-for-like pairs are unchanged, because Q12 has no agent execution yet.
- Not counted as a corrected suggestion: the AI had no information about the guidance. The student supplied a fact about how the session was run; it did not correct AI technical output.
- Verification: `pytest checks` → 471 passed; `evaluate` → 5 / 7 / 8 of 9, with no disagreement; `dry-run` → 20/20; freeze verified; protected-file SHA-256 unchanged; `git diff --check` clean.

## Interaction #34 — Checking/debugging: live campaign session 3 (E10–E20) completes the campaign; two further validator questions (E12, E13)
- **Date:** 2026-12-09
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking/debugging
- **Corrected / rejected suggestion:** No.

### Prompt (excerpt)
> Continue Stage 7 from commit `410cacd` … The student explicitly approves continuing the live evaluation campaign today. … `.venv/bin/python agent_evaluation.py run --already-used-today 0 --reserve 2 --daily-budget 20` … Never repeat a recorded execution. … Do not bypass the quota guard. … If an unexpected validation failure occurs, investigate and report it. Do not introduce another evaluation correction without explicit student approval.

### What happened (actual)
- Pre-flight: HEAD `410cacd` = origin/main, clean tree. The resolved model was `gemini-3.6-flash` and the six code hashes matched `agent_tests.json`. The freeze was verified. `status` showed E01–E09 recorded and 0 requests today. 471 checks passed.
- Session (13:01–13:07 UTC): all 11 remaining executions, E10–E20, were recorded with 19 requests (18 ok, 1 × 503) and 95,257 tokens. 1 request of today's 20 is left. No 429; at most 4 requests in any 60 s window.
  - E17 (Q01 run 3): a Gemini 503 ("high demand") on its first request. Recorded, not retried.
- Scores after `evaluate` (all 20): original 13/20 (no disagreement with the saved evaluations), C1 15/20, C1 + C2 16/20. `compare-manual` was rerun before pytest; 471 checks passed. The freeze was verified, 74 protected files kept the same SHA-256, and `git diff --check` was clean.
- Append-only check: the AI's first byte-prefix comparison wrongly reported every record as changed, apparently because of how the byte count was passed to BSD `cmp`. Two independent checks (`git diff --numstat`: 0 lines removed; a byte-prefix comparison against the `410cacd` content) confirmed that all five records are append-only. This is a self-revision, not counted.

### Problems found (the AI's own analysis; read-only diagnostics on in-memory copies)
- **E13:** the correct, grounded "Card delivery (`card_arrival`): 23" fails `number` in all three versions. `_clauses()` splits at the category-code parenthetical, the AMB-20 mechanism, which C2 deliberately does not cover. A copy without the parenthetical passes. Recorded as AMB-21.
- **E12:** "`encoder_C1` is not in the system's available settings" matches none of the phrases of `unavailable_model_statement`; a copy saying "is not an available model" passes. The answer also volunteered metrics of the real model `minilm_lr_C10`, under its own name. The condition description says "(no substitute values)", but no check implements that rule, so whether E12 should pass is a judgement. Recorded as AMB-22.
- No correction was introduced (student instruction and no-tuning rule). Both stay failed until the student decides.

### Files
`results/agent_evaluation/` (records appended; `agent_results_corrected.csv` and `preliminary_comparison.*` regenerated), `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `docs/stage7_manual_comparison.md`, `ROADMAP.md`, `README.md`, `SPEC.md`, `ai_log.md`. Not yet committed as of 2026-12-09.

## Interaction #35 — Implementation: evaluation correction C3 (resolves AMB-21) and the AMB-22 decision
- **Date:** 2026-12-09
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No.

### Prompt (excerpt)
> The independent GitHub review confirmed the original E12 and E13 answers and the campaign results … E13 is a genuine validator false negative. … Implement a narrowly scoped correction C3 for category-code parentheticals in number/rate label association. … Do not accept unknown or mismatched category codes. Do not allow a category code to override a conflicting category name. … The student decides to retain E12 as a failure. … If any other execution changes, investigate and report the finding rather than forcing the expected totals.

### What the AI did
- Implemented C3 in `agent_evaluation.py` only:
  - a category-code parenthetical stops splitting the clause only right after a display name (found with the existing longest-first `category_spans`), on the same line, when the code is exactly that category's label in the frozen mapping;
  - the brackets become spaces, so positions are preserved;
  - C3 is refused without C1 and C2.
- Extended the corrected-results schema, `evaluation_corrections.json`, `rescore`, the `evaluate` output and `compare-manual` to four versions.
- Rescored all 20 traces offline: 13 / 15 / 16 / 17. A per-condition comparison showed that only E13's `number` condition changed.
- Documented AMB-22 (the "no substitute values" wording against `numbers_only_with_named_model`) and the student's conservative decision. E12's substitute metrics come from a successful `get_metrics(minilm_lr_C10, selection)` call: grounded, not hallucinated.
- **Self-revisions (not counted):**
  - the first regex accepted `(`card_arrival_`)` because it treated the trailing underscore as italic markup. The new unknown-code check caught it, and underscores were removed from the markup set;
  - one test's expected clause count was wrong (merging removes two split points, not one);
  - a mutation run showed that line breaks inside the brackets were not covered, so a check was added.

### Executed verification (actual output)
- `pytest checks` → 488 passed (471 + 17).
- Eleven mutations were caught, by 1–8 failing checks each. Two mutants are equivalent and were explained (lowercase-only code pattern; a line break before `)` is itself a clause boundary).
- `dry-run` → 20/20. The freeze was verified.
- Original records, `agent_tests.json` and `manual_comparison.csv` are identical to `9163f0f`, and 74 protected files kept the same SHA-256. `git diff --check` clean. No API request.

### Files
`agent_evaluation.py`, `checks/test_agent_evaluation.py`, `results/agent_evaluation/agent_results_corrected.csv`, `evaluation_corrections.json`, `preliminary_comparison.csv`, `preliminary_comparison.json`, documentation. Not yet committed.

## Interaction #36 — Checking/debugging: final Stage 7 analysis, AT-06 comparison and acceptance audit
- **Date:** 2026-12-09
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking/debugging
- **Corrected / rejected suggestion:** No.

### Prompt (excerpt)
> The independent GitHub review has approved correction C3 … The student approves proceeding with the final Stage 7 analysis, including the final AT-06 manual-versus-agent comparison. … Distinguish four comparable manual questions from the six corresponding agent executions. Distinguish sums of per-question medians from actual total resource consumption. … Preserve Q06 as partial and clarify that guidance was provided to locate the relevant screen. Retain Q09's original observation without attributing the student's selection mistake to a UI defect. … Do not claim that a requirement is satisfied if its evidence is incomplete.

### What the AI did
- Re-read the course PDF pp.22–24 (text extracted with macOS PDFKit; no dependency added) and SPEC §19–20/§25.
- Added `agent_evaluation.py final-analysis`: offline, read-only and deterministic. It writes `final_executions.csv`, `final_by_question.csv`, `final_comparison.csv` and `final_analysis.json` from the original records. Failures are classified by the first scoring version that passes (validator false negatives), by documented student decisions (E12) and by completion (infrastructure).
- Wrote `docs/stage7_final_evaluation.md`: results, repeated runs, resources, grounding, behaviour, failure analysis with trace references, the AT-06 comparison and the acceptance checklist.
- **Evidence gaps found during the audit and closed with checks (no source change):**
  - the AT-02 supported zero-mistake branch of the worked-request validator was not exercised by any Stage 7 check;
  - the absolute-path checks covered only `data.py` and the Stage 2/3 sources. A repository-wide check (DEC-27) was added, with a positive control; the first pattern missed single-backslash Windows paths and was fixed.
- **Kept honest:**
  - AC-01 is reported as met on macOS arm64 only, and not re-run in a fresh clone after `a0a4e3a`;
  - the Q06 clarification is recorded in the analysis without editing the accepted `manual_comparison.csv`.

### Executed verification (actual output)
- `final-analysis` → 20 of 20; answered 18; passed 13 / 15 / 16 / 17.
- `pytest checks` → 496 passed.
- Nine mutations of the analysis rules were each caught. One (invalid manual timing reported) first survived because the real data has no such case; a synthetic check was added.
- `dry-run` 20/20; freeze verified; original records unchanged; `git diff --check` clean. No API request.

### Files
`agent_evaluation.py`, `checks/test_agent_evaluation.py`, `results/agent_evaluation/final_executions.csv`, `final_by_question.csv`, `final_comparison.csv`, `final_analysis.json`, `docs/stage7_final_evaluation.md`, documentation. Not yet committed.

## Interaction #37 — Implementation: Stage 7 closure and post-evaluation UI usability revision
- **Date:** 2026-12-09
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** No.

### Prompt (excerpt)
> The independent review has approved the Stage 7 implementation and final analysis. By submitting this prompt, the student approves closing Stage 7 and starting a separate post-evaluation UI usability revision. … Specifically verify that the manual UI can now retrieve all three selection messages for the Card delivery time → Card delivery mistake pair. … Do not retroactively claim that the improved interface was used during the experiment.

### What the AI did
- Recorded the closure and made the two requested wording corrections in `docs/stage7_final_evaluation.md` (four affected executions; run IDs from the settings record versus source IDs from tool responses). No figure changed.
- Before editing, found that `app_data.py` is one of the fingerprinted files of the Stage 7 agent configuration (`agent_evaluation.CODE_FILES`), and that the agent's `predict_enquiry` tool imports it. Changing it would have altered the evaluated agent code. The new helpers therefore went into a separate module, `app_guide.py`, with a check that every fingerprinted file still matches `agent_tests.json`.
- **Implemented the revision:**
  - the confusion-matrix legend;
  - the mistake filters with *show all* and the total matching count;
  - review-rule tiles moved to the top of their tab;
  - metric, calibration and clustering explanations;
  - the data roles and the duplicates table (full file versus 12 categories);
  - a prominent clustering selection;
  - plain-word headings, with CSV exports unchanged.
- One headless-Chrome screenshot attempt captured only Streamlit's loading skeleton. It was not pursued, per the student's standing instruction; visual inspection is left to the student.

### Executed verification (actual output)
- `checks/test_ui_usability.py`: 50 new checks. They confirm that the three Q04 messages are retrievable, while the earlier list exposed two of them.
- 8 mutations, each caught.
- `pytest checks` → 546 passed.
- Freeze verified; the Stage 7 results regenerate byte-identically; no change under `data/`, `models/`, `results/` or `config.json`; `git diff --check` clean. No API request.

### Files
`app_guide.py` (new), `app_ui.py`, `app_charts.py`, `views/compare.py`, `views/overview.py`, `views/groups.py`, `views/route.py`, `checks/test_ui_usability.py` (new), `checks/test_app.py`, `docs/ui_usability_revision.md` (new), `docs/stage7_final_evaluation.md`, documentation. Not yet committed at the time of this entry. _Later note:_ the student committed and pushed it in `c5f8948`, after manual inspection and an independent ChatGPT review (student-reported).

## Interaction #38 — Checking/debugging: documentation-only final synchronization before Stage 8
- **Date:** 2026-12-09
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking/debugging (documentation consistency audit)
- **Corrected / rejected suggestion:** No.

### Prompt (excerpt)
> The student approves the revised UI following manual inspection. ChatGPT independently reviewed the committed implementation and approved it. … Perform a documentation-only final synchronization before Stage 8. … Distinguish historical status statements from current status. Correct stale current-status statements, outdated check counts, commit references, pending approvals and completed open items. … Do not claim new verification or manual tests that were not performed.

### What the AI did
- Added a dated "Current status (HEAD `c5f8948`)" section to PROJECT_STATUS and HANDOFF. Earlier dated status lines are labelled historical and kept.
- **Stale current statements corrected:**
  - "awaits student review" / "uncommitted" for the UI revision;
  - the repository HEAD, which was still recorded as `a0a4e3a`, with five missing commits in the history table;
  - the HANDOFF testing baseline of 469 and its implementation-status table, which still listed agent tests and the bootstrap as not done;
  - an outdated "open decisions" line;
  - SPEC §24a "pending" phrases;
  - the README repository layout, which omitted `views/`, `app_ui.py`, `app_guide.py`, `agent_evaluation.py`, `results/agent_evaluation/` and the Stage 7 docs.
- Listed the remaining Stage 8 work in each current-status section. Approvals are recorded as reported by the student; no new manual test is claimed.

### Executed verification (actual output)
- `pytest checks` → 546 passed.
- `train_evaluate.py --config config.json` → freeze verified; `test-06de1b2430ad` reproduced.
- `git diff --check` clean; `git status` lists only Markdown documentation files. No API request; no code, dependency, artifact or record change.

### Files
`PROJECT_STATUS.md`, `docs/HANDOFF.md`, `ROADMAP.md`, `SPEC.md`, `README.md`, `ai_log.md`, `docs/ui_usability_revision.md`, `docs/stage7_final_evaluation.md`, `docs/stage7_manual_comparison.md`. Not yet committed at the time of this entry. _Later note:_ committed by the student in `87083f5`.

## Interaction #39 — Checking/debugging: documentation cleanup after the independent repository audit
- **Date:** 2026-12-09
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking/debugging (documentation consistency)
- **Corrected / rejected suggestion:** No. The audit findings concern stale documentation, which the AI had not caught in #38. They are recorded here but not counted as corrections of a specific AI suggestion.

### Prompt (excerpt)
> The independent audit identified the following remaining documentation issues: 1. The README's "Implemented vs planned" table still mentions 252 automated checks instead of 546. 2. The same table contains outdated wording stating that the paired bootstrap and test-mistake functions have not yet been run on the official test set. … 6. Record that a fresh-clone verification of the final version remains part of Stage 8. Windows and Linux compatibility have not yet been independently verified.

### What the AI did
- **README "Implemented vs planned":**
  - 252 → 546 checks (latest reported run);
  - the Stage 3 row now says the bootstrap and test-mistake functions were run at G-FREEZE;
  - rows added for Stage 7 and the UI revision, keeping the evaluated interface apart from the revision;
  - the agent screen is listed among the app screens;
  - the Stage 8 items fill the "Planned" column.
- **Other README fixes:**
  - "G-FREEZE (approved in principle)" → approved and committed in `45c3744`;
  - the AC-01 paragraph now names the verified commit (`a0a4e3a`) and says a fresh-clone verification of the final version is part of Stage 8.
- **Same AC-01 wording** in the current-status sections of PROJECT_STATUS, HANDOFF, ROADMAP and SPEC. Linux and Windows are not yet independently verified.
- **Current-status HEAD:** updated to `87083f5`, with `c5f8948` named as the last code change; `87083f5` added to the commit table.
- **"Approved in principle" status lines** (ROADMAP Stage 4 and G-FREEZE; PROJECT_STATUS Stage 3 and 4) now also give the later final approval and commit. Decision records and evaluation records, including `final_analysis.json`, were left unchanged.

### Executed verification (actual output)
- `pytest checks` → 546 passed.
- `train_evaluate.py --config config.json` → freeze verified; `test-06de1b2430ad` reproduced; the Stage 3 and Stage 4 reruns reproduce the frozen development results.
- `git diff --check` clean; only Markdown files changed. No API request.

### Files
`README.md`, `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `ROADMAP.md`, `SPEC.md`, `ai_log.md`. Not yet committed.

## Interaction #40 — Implementation: hide Streamlit's keyboard-shortcut hint
- **Date:** 2026-12-15
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation (UI presentation only)
- **Corrected / rejected suggestion:** No.

### Prompt (excerpt)
> The Streamlit application displays a built-in keyboard shortcut hint inside text input areas, such as "Press ⌘+Enter to apply" on macOS. I want this hint removed everywhere in the application, on both macOS and Windows, including any equivalent Ctrl+Enter hint.

### What the AI did
- Found that the hint is rendered by Streamlit's own frontend (`InputInstructions` element, Streamlit 1.67.0; "⌘" on macOS, "Ctrl" elsewhere), not by project code. It appears on the two text areas (`views/route.py`, `views/assistant.py`); neither uses `max_chars`, so the element holds nothing else.
- Added one rule to the shared theme CSS in `app_ui.py` (`div[data-testid="InputInstructions"] { display: none; }`), loaded by every screen through `app.py`. Input behaviour, buttons, the shortcut itself and the agent fingerprint files are unchanged.
- Added `test_theme_hides_only_the_keyboard_shortcut_hint` to `checks/test_app.py`.

### Executed verification (actual output)
- `pytest checks` → 547 passed (macOS).
- `train_evaluate.py --config config.json` → freeze verified; `test-06de1b2430ad` reproduced; the Stage 3 and Stage 4 reruns reproduce the frozen development results.
- Visual inspection was not performed by the AI; the student verified the running app manually on macOS and approved the fix. Windows was not checked.

### Files
`app_ui.py`, `checks/test_app.py`, `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `README.md`, `ai_log.md`.

## Interaction #41 — Implementation: Assistant model selector and provider-failure messages
- **Date:** 2026-12-15
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Implementation (agent screen)
- **Corrected / rejected suggestion:** No.

### Prompt (excerpt)
> Replace the locked model display with a clean model selector on the Assistant screen. Allow selection only from the existing approved free-tier models … Do not implement automatic model fallback. … Inspect the Stage 7 code fingerprint mechanism. If this change invalidates any existing acceptance evidence, report exactly which verification must be repeated.

The student reported, from their own direct SDK test outside the app, 504 DEADLINE_EXCEEDED for `gemini-3.6-flash` and `gemini-3.8-flash` and a successful reply from `gemini-3.5-flash-lite`. The AI did not repeat that test.

### What the AI did
- **Review before changing:** SPEC (AGT-07, AT-03, DEC-42(b)) shows the locked display is an interface choice, not a PDF requirement, and DEC-42 already approves the three models. The PDF itself could not be read in this environment (no PDF text tool installed); SPEC's page-referenced requirements were used. `create_client` already accepts the model and refuses non-free-tier models, so the fingerprinted files (`agent_evaluation.CODE_FILES`) did not need to change.
- **`views/assistant.py`:** a selectbox over `FREE_TIER_MODELS`, starting at `LLM_MODEL`; the choice is remembered in `st.session_state` (also across screens); the next Ask creates the client with the selected model; each answer or failure names the model from its trace; failure callouts use the new explanations.
- **`app_guide.py`:** `provider_failure_help` for 504, 503, 429, timeouts, other 5xx, authentication and the time limit.
- **`checks/test_assistant_model.py`:** 13 offline checks (options, initial value, unapproved configured model, no request and no `.env` change on switching, the model actually used, persistence, tampered session value, four failure types without retry or fallback, the classification, fingerprint unchanged). A mutation without the selector's callback was confirmed to revert the selection, which these checks detect.
- **Docs:** DEC-46 in SPEC, the current status in PROJECT_STATUS and HANDOFF, README, `.env.example`.

### Executed verification (actual output)
- `pytest checks` → 560 passed (macOS).
- `train_evaluate.py --config config.json` → freeze verified; `test-06de1b2430ad` reproduced; the Stage 3 and Stage 4 reruns reproduce the frozen development results.
- No live API request and no browser check by the AI.

### Files
`views/assistant.py`, `app_guide.py`, `checks/test_assistant_model.py` (new), `SPEC.md`, `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `README.md`, `.env.example`, `ai_log.md`. Not committed.

### Student verification and approval (2026-12-15)
- The student manually verified the updated application on macOS (the model selector and the Assistant screen work correctly) and approved the implementation; DEC-46 is marked approved.
- The student independently reviewed PDF pp. 18, 19 and 22 and found no conflict: the same-configuration restriction applies to the official agent evaluation campaign, not to interactive model selection.
- Re-verification before hand-over: `pytest checks` → 560 passed; freeze verified and `test-06de1b2430ad` reproduced; the fingerprinted Stage 7 code is byte-identical to `agent_tests.json`; `git diff --check` clean. The student handles staging, commit and push.

## Interaction #42 — Checking/debugging: cross-platform comparisons in four checks (DEC-47, proposed)
- **Date:** 2026-12-15
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking/debugging (test design)
- **Corrected / rejected suggestion:** No.

### Prompt (excerpt)
> I approve the proposed test-only cross-platform improvements in principle. … Preserve the existing strict comparisons on the reference environment. Use documented numerical tolerances only on non-reference environments. Keep discrete predictions, cluster assignments, counts and artifact integrity checks exact. For the test-label independence check, compare runs performed on the same machine. … The Windows root cause has not yet been confirmed by raw failure output.

### What the AI did
- **Investigation (previous turn, no files changed):** the four checks compare continuous values exactly or at 1e-15, while DEC-33 guarantees byte-identity only on the reference platform; `test_stage4_rerun_reproduces_saved_outputs` (not reported failing) already uses a reference-environment check and asserts equal fresh assignments, which suggests the discrete results reproduce on Windows. No raw Windows output exists; the cause remains a hypothesis. The command-line reproduction also compares byte-for-byte and may fail on Windows (unconfirmed).
- **`checks/crossplatform.py` (new):** the reference-environment test (registry platform and library versions) and comparison helpers with the documented tolerances.
- **`checks/test_clustering.py`:** the quality and reload checks moved into helpers taking `reference`; the original tests use the detected environment; new parametrised checks run both paths, plus negative checks (MI/ARI +1e-9, projection +1e-4, one changed assignment).
- **`checks/test_gfreeze.py`:** a same-machine unpermuted isolated run; the verify test uses the production byte-exact verify mode on the reference environment and a tolerance comparison of the isolated rerun elsewhere; the SW-02 check compares permuted and unpermuted runs from the same machine (plus the saved predictions on the reference environment); negative checks on probabilities, confidence, bootstrap delta, predicted category, review status, rank and count.

### Executed verification (actual output)
- `pytest checks` → 578 passed (macOS; 560 + 18 new).
- With the environment test forced to "non-reference" (a temporary pytest plugin outside the repository): the four original checks and the non-reference variants pass; the strict-only variants are skipped with their stated reason.
- `train_evaluate.py --config config.json` → freeze verified; `test-06de1b2430ad` reproduced; Stage 3 and Stage 4 reruns reproduce.
- Stage 7 fingerprint (code hashes in `agent_tests.json`) unchanged; `git diff --check` clean.
- **Not done:** no run on Windows; the Windows root cause is unconfirmed; the Windows command-line reproduction is left open.

### Files
`checks/crossplatform.py` (new), `checks/test_clustering.py`, `checks/test_gfreeze.py`, `SPEC.md`, `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `README.md`, `ai_log.md`. Not committed.

## Interaction #43 — Checking/debugging: controlled baselines for the cross-platform negative checks (DEC-47 revision)
- **Date:** 2026-12-15
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking/debugging (test design)
- **Corrected / rejected suggestion:** Yes. The AI's own DEC-47 negative check (#42) was wrong. `test_reload_check_detects_errors[reference]` used the rerun projection as its strict baseline, so on Windows it failed on a natural ~4e-7 platform difference before reaching the deliberately corrupted assignment. It was corrected with controlled baselines; the test was not skipped.

### Prompt (excerpt)
> We received actual Windows verification results: 574 passed, 3 skipped, 1 failed. The four original failing tests now pass. … Do not fix this by simply skipping the test. … The objective is to exercise both strict and tolerant error-detection paths on every platform using controlled inputs. Also review the three existing platform-dependent skips. … Do not force byte-identical real-data reproduction on non-reference platforms. … Windows also confirmed that train_evaluate.py --config config.json fails with ReproducibilityError … Document this confirmed limitation, but do not modify production code or fingerprinted files. … Keep DEC-47 pending until the next actual Windows verification.

### What the AI did
- **`checks/test_clustering.py`:** a locally recomputed quality input: ARI, entropy, MI, shuffled MI and their summaries, recomputed on the machine from the saved integer assignments. A local reload baseline: the saved PCA applied on the machine to the fresh embeddings, with the saved models' assignments of that projection. The reload negative check is split into `test_reload_check_detects_projection_errors` and `test_reload_check_detects_assignment_errors`. Each negative check first asserts that its unmutated input passes and then matches the assertion for the mutated value. The two strict-path skips are replaced by strict checks on the controlled inputs; real data is compared strictly only on the reference environment, where the controlled inputs must also equal the saved results exactly.
- **`checks/test_gfreeze.py`:** a second independent same-machine rerun of the official evaluation (`repeat_run`); the strict test-output comparison runs on every platform between the two same-machine reruns (and against the saved outputs only on the reference environment); this skip is removed too. The negative check also asserts that each unmutated input passes.
- **Documentation:** README (Windows result, confirmed `ReproducibilityError` limitation), SPEC DEC-47 (e) and (g), PROJECT_STATUS, HANDOFF. Production code, fingerprinted files, frozen artifacts and Stage 7 records are unchanged.

### Executed verification (actual output, macOS)
- `pytest checks` → 580 passed, 0 skipped.
- Simulated Windows run (temporary pytest plugin outside the repository: non-reference environment forced, 4e-7 added to the Stage 4 rerun projection): the clustering and G-FREEZE checks → 64 passed; the previous version of `test_clustering.py` under the same simulation → `test_reload_check_detects_errors[reference]` failed with "Regex pattern did not match" (the Windows failure) and one variant skipped.
- `train_evaluate.py --config config.json` → freeze verified; `test-06de1b2430ad` reproduced; Stage 3 and Stage 4 reruns reproduce.
- Stage 7 fingerprint checks (`test_configuration_fingerprint_matches_the_current_project`, `test_feature_leaves_the_fingerprinted_agent_code_unchanged`) pass; `git diff --check` clean.
- **Not done:** the revised checks have not been run on Windows; DEC-47 remains pending.

### Files
`checks/test_clustering.py`, `checks/test_gfreeze.py`, `SPEC.md`, `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `README.md`, `ai_log.md`. Not committed.

## Interaction #44 — Implementation (external tool, student-reported): production of the three-minute demonstration video
- **Date:** completed by 2026-12-15 (agent run recorded 2026-12-15 15:16 UTC; video committed in `e70a487`)
- **Tool / model:** ChatGPT, used by the student; Gemini (`gemini-3.5-flash-lite`) for the analysis-agent run shown in the video, through the application itself
- **Category:** Implementation (video automation and editing; outside the repository). **Not counted in the tracker:** the prompts and responses were not provided to this log.
- **Corrected / rejected suggestion:** Not recorded. The student requested improvements between iterations (below); no specific AI suggestion is reported as corrected or rejected.

### What happened (as reported by the student; not observed by Claude Code)
- ChatGPT assisted the student in developing an external Python recording and editing script. The script used browser automation to operate the actual Streamlit application, recorded its real behaviour, and automatically added English explanatory captions, visual annotations, progress indicators, and the opening and closing cards.
- Several iterations were produced and reviewed by the student. The student requested improvements to pacing, readability, screen coverage and presentation. The final iteration includes all five application screens.
- The analysis-agent execution in the video is a genuine live Gemini run in the application. Its trace is `results/agent_traces/demonstrations/worked_request_video_9d4ec7a87b11.json`.
- In a last editing step, only the final eight-second closing card was changed, to present the independent official test results: 480 official test enquiries, 94.4 % official test accuracy, and the 70 % frozen confidence threshold for automatic routing. The recorded agent execution did not change, so the trace remains valid. The 94.4 % is the official **test** accuracy of the frozen Route classifier (453 / 480). It is not the 93.0 % **selection** accuracy (214 / 230) in the agent's answer.
- The student reviewed and approved the final video and committed it with the trace in `e70a487`.
- The external recording scripts and intermediate video versions are not submission deliverables and are not in the repository.

### Files
`docs/demo.mp4`, `results/agent_traces/demonstrations/worked_request_video_9d4ec7a87b11.json` (both committed by the student in `e70a487`).

## Interaction #45 — Checking/debugging: verification and documentation of the demonstration video (Stage 8)
- **Date:** 2026-12-15
- **Tool / model:** Claude Code (Claude Opus 5.5, `claude-opus-5-5`)
- **Category:** Checking/debugging (deliverable verification, documentation consistency)
- **Corrected / rejected suggestion:** No.

### Prompt (excerpt)
> We have completed and approved the final three-minute demonstration video for Stage 8. … Your task is to verify these deliverables, update all relevant project documentation, and ensure full consistency across the repository before we proceed to the final written report. … Do not claim to have watched or visually inspected the video unless you actually did so. … Stage 8 as a whole is NOT complete. … This is a documentation-only task.

### What the AI did
- **Video (`docs/demo.mp4`, committed in `e70a487`):** measured with macOS AVFoundation through a temporary Swift script outside the repository; `ffprobe` was not installed. Results: 180.000 s, 4,500 video frames, 25 FPS, 1920 × 1080, H.264, one video track and no audio track; 11,034,101 bytes; the git blob matches HEAD.
- **Frame inspection:** 61 frames sampled every 3 s, plus the last frame, and inspected visually. They show the opening card, English captions with 28 numbered key moments, the five-screen progress bar, all five screens (CSV export button pressed, human review at 27.3 %, held-out test table, group G1 representatives, shuffle test, the agent run with both calls expanded) and the closing card (480 / 94.4 % / 70 %). **The full video was not watched.** The downloaded CSV file itself is not visible in the sampled frames.
- **Assignment check:** PDF p.24 (route an enquiry, inspect a group, ask the p.20 worked request, inspect its calls/results, export a CSV, link from the README) and p.20 were read via PDFKit text extraction; no audio or narration is required.
- **Trace (`worked_request_video_9d4ec7a87b11.json`, read only):** every expected fact confirmed. The second call (reply 2) uses exactly the pair returned by the first call's `mistake_pairs` / confusion matrix (largest off-diagonal 3, no tie). The answer's n, run ID, pair, count and three source IDs are supported by the returned results. Independently recomputed from `results/predictions.csv`: 214/230, the same three messages and confidences, all `needs_human_review`. The prompt, settings, tool-spec and freeze-payload hashes equal the current repository's.
- **Documentation:** README (status, inventory row, new "Demonstration video (Stage 8)" section, trace list, layout, deliverable links; removed the stale "Planned directories: `prompts/`" line); PROJECT_STATUS and HANDOFF (current status, Stage 8 in progress, commit history after `87083f5`, approval record, next steps); ROADMAP and SPEC (Stage 8 status, ART-21 location, §24a); this log (tracker brought up to date for #40–#45, #44 recorded as student-reported and not counted, #43 counted as a corrected suggestion).

### Executed verification (actual output, macOS)
- `pytest checks` → 581 passed (580 earlier the same day + the existing glob-parametrised demonstration-trace check applied to the new trace).
- Stage 7 validator `evaluate_trace(trace, tests, "Q04")`, read-only → passed, 5/5 conditions.
- `train_evaluate.py --config config.json` → freeze verified; `test-06de1b2430ad` reproduced; Stage 3 and Stage 4 reruns reproduce.
- Stage 7 fingerprint checks pass; video and trace SHA-256 unchanged (`96681e7a…5f5d`, `860ce04b…9d30f`); `git diff` touches only the six documentation files; all 63 relative links in them resolve; `git diff --check` clean.
- **Not done:** the full video was not watched by the AI; the CSV export's downloaded file was not inspected; no live API request was made.

### Files
`README.md`, `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `ROADMAP.md`, `SPEC.md`, `ai_log.md`. Not committed.

## Interaction #46 — Final report: preparation, review and revision (external tool, student-reported) and check of its calculations (Stage 8)
- **Date:** report file created 2026-12-22 (PDF metadata); calculation check 2026-12-22
- **Tool / model:** ChatGPT, used by the student (the PDF's embedded Content Credentials name ChatGPT, `gpt-6-2-chat-thinking`); Claude Code (Claude Opus 5.6, `claude-opus-5-6`) for the check under "Executed verification"
- **Category:** Report preparation and checking. **Not counted in the tracker:** the ChatGPT prompts and responses were not provided to this log.
- **Corrected / rejected suggestion:** Not recorded. No specific ChatGPT suggestion was reported to this log as corrected or rejected.

### What happened (as reported by the student; not observed by Claude Code)
- ChatGPT assisted the student in preparing, reviewing and revising the final report (`report.pdf`).
- This assistance included verification of the report's calculations. Which calculations ChatGPT checked, and how, was not reported to this log.
- The report itself discloses AI assistance with "design, implementation, debugging and report preparation" (p. 20).

### Student decision
The student added `report.pdf` to the repository root as the final report and instructed that it be marked complete and not modified.

### Executed verification (by Claude Code, macOS, 2026-12-22; separate from ChatGPT's checks)
- **Recalculation from the saved results** (temporary read-only script outside the repository): 181 reported values compared, 181 match at the reported precision. Covered:
  - accuracy, macro-F1 and log-loss for four models on four subsets (Table 4); review coverage and error at five thresholds (Table 9);
  - expected calibration error, the Wilson intervals and normalized mutual information, which are not stored in any results file;
  - the ARI and mutual-information values of Table 11, and the worked entropy, mutual-information and log-loss examples;
  - the TF-IDF versus MiniLM loss difference, and the campaign pass counts, token totals and times.
- **Limits:** the bootstrap interval was compared with `results/bootstrap.csv`, not resampled. The shuffle ranges, the per-class and reliability-bin tables, the group descriptions, the manual-comparison figures and the literature references were not rechecked.
- **Content:** the text of all 23 pages was extracted; the five required sections (SUB-03) are present; no API key, e-mail address or local path was found. The page layout and figures were not visually inspected.
- **Integrity:** `report.pdf` unchanged by this work (SHA-256 `63cfc99713d57de64c61bb07950460ff772bc4cefb1531711f30f4ab6f65581a`).

### Files
`report.pdf` (new). Documentation synchronized by Claude Code: `README.md`, `PROJECT_STATUS.md`, `SPEC.md`, `ROADMAP.md`, `docs/HANDOFF.md`, `ai_log.md`. Not committed.

## Interaction #47 — Checking/debugging: diagnosis of the Windows `ReproducibilityError`
- **Date:** 2026-12-27
- **Tool / model:** Claude Code (Claude Opus 5.6, `claude-opus-5-6`), on Windows 11
- **Category:** Checking/debugging (cross-platform reproducibility)
- **Corrected / rejected suggestion:** No in this interaction; the wording of the cause was corrected by the student in #48.

### Prompt (full text, original spelling)
> the report says that there is an isue in the project with windows. i want you to search it and tell me exactly what the problem is, why is it there, and your reccomndetion to how fix it

### What the AI did (response excerpt)
> The app, models and predictions work correctly on Windows. The problem is one command, the freeze verification. … Even with identical numbers, the command could never pass on Windows. … Don't change `train_evaluate.py`, and don't regenerate the results on Windows.

- Read the report's Windows statement (p. 20), DEC-47, the verification code and the student's log of the failed run (2026-12-26).
- Reran the verification steps with a temporary script outside the repository; outputs went to a temporary folder and no project file was written.
- Recommended leaving the code unchanged and updating DEC-47 with the measurements. As an option, it described a separate read-only script with tolerances (`verify_crossplatform.py`).

### Student decision
Update DEC-47 only; leave all code unchanged; do not create `verify_crossplatform.py` (see #48).

### Executed verification (actual output, Windows 11, Python 3.11.9, torch 2.15.0+cpu, at `8a5b6e5`)
- Official test evaluation: predicted categories, review statuses and review outcomes identical. Largest differences: probabilities 2.2e-6, mean log-loss 1.3e-8, bootstrap resample differences 8.2e-8.
- By model: frequency baseline 0; TF-IDF 4.4e-16; MiniLM 1.5e-6; Route 2.2e-6.
- Stage 3 rerun: temperature 0.7651892301 against the saved 0.7651891597. Stage 4 rerun: all assignments identical; distance to centre 3.6e-7, membership probability 1.8e-4.
- Fit embeddings: the hash differs from the reference and repeats exactly on this machine. One thread instead of four changes the embeddings by up to 1.7e-7; AVX2 instead of AVX-512 by up to 2.3e-7.
- **Not done:** the checks were not run in this interaction (see #48); nothing was measured on macOS or Linux.

### Files
None changed. The measurements are recorded in `SPEC.md` ("DEC-47 correction (2026-12-27)").

## Interaction #48 — Checking/debugging: DEC-47 correction, final approval and documentation synchronization
- **Date:** 2026-12-27
- **Tool / model:** Claude Code (Claude Opus 5.6, `claude-opus-5-6`), on Windows 11
- **Category:** Checking/debugging (documentation consistency)
- **Corrected / rejected suggestion:** Yes. In #47 the AI presented the numerical cause as established ("Main cause: the MiniLM encoder. PyTorch uses different low-level math …") and offered to record "the confirmed cause". The measurements do not prove this. The student required the wording "consistent with processor-dependent floating-point math in the MiniLM encoder", not as proven; only the platform and version comparison is stated as certain.

### Prompts (excerpts)
> Yes, update DEC-47 in SPEC.md and leave all code unchanged. Do not create verify_crossplatform.py. … Keep the original DEC-47 text and add a dated correction below it with the measurements. … State as certain that the command cannot pass on Windows, because it compares the platform and the Python and torch versions. … Describe the numerical cause as "consistent with processor-dependent floating-point math in the MiniLM encoder", not as proven. … First confirm that SPEC.md and ROADMAP.md are not in models/freeze_manifest.json or in any other fingerprint.

> Yes, update PROJECT_STATUS.md and ai_log.md. … I have read DEC-47 and its correction and I approve them. Record this as my final approval, dated today. … Don't touch code, config.json, models/, data/, results/ or report.pdf.

### What the AI did
- Confirmed that `SPEC.md` and `ROADMAP.md` are not in the freeze manifest, `agent_evaluation.CODE_FILES` or `config_fingerprint`.
- `SPEC.md`: added the "DEC-47 correction (2026-12-27)" row below the unchanged DEC-47 row; updated the decision summary; recorded the final approval.
- `ROADMAP.md`, `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `README.md`: matched the Windows statement and the DEC-47 approval, and corrected the statements that `report.pdf` was uncommitted.
- `ai_log.md`: #47 to #51 and the tracker.

### Student decision
DEC-47 and its correction finally approved on 2026-12-27.

### Executed verification (actual output, Windows 11)
- `pytest checks` after the `SPEC.md` and `ROADMAP.md` changes, run as three parallel groups covering every check file → 180 + 223 + 178 = 581 passed.
- `pytest checks` after the changes to the other four files (before #50 and #51 were added), run as four parallel groups → 237 + 176 + 71 + 97 = 581 passed.
- `git diff --check` clean; only documentation files changed.

### Files
`SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `README.md`, `ai_log.md`.

## Interaction #49 — Final report: review and editing of the PDF in a separate Claude session (student-reported; Stage 8)
- **Date:** not reported to this log. The latest committed revision of `report.pdf` is `8a5b6e5` (2026-12-26).
- **Tool / model:** Claude, in a session separate from this one, used by the student; the model was not reported
- **Category:** Report preparation. **Not counted in the tracker:** the prompts and responses were not provided to this log.
- **Corrected / rejected suggestion:** Not recorded.

### What happened (as reported by the student; not observed in this session)
- The report PDF was reviewed and edited with a separate Claude session. Which changes that session made was not reported to this log.

### Executed verification (this session, read-only)
- The current `report.pdf` has 23 pages and SHA-256 `d9213c6c84cd267149c9e5db7c0886b1d3d991326469409235f496217418276f`. It differs from the version checked in #46 (`63cfc997…581a`). The 181-value recalculation in #46 was **not** repeated on the current version.

### Files
`report.pdf` (committed by the student in `8a5b6e5`; not modified in #47 or #48).

## Interaction #50 — Checking/debugging: review of the project and the final report
- **Date:** 2026-12-26 (logged on 2026-12-27, after #47 to #49)
- **Tool / model:** Claude Code, in a local session separate from #47 to #49; the model was not reported to this log
- **Category:** Checking/debugging (project and report review)
- **Corrected / rejected suggestion:** No.

### Prompt (exact text, original spelling; supplied by the student)
> i want you to review, read, and understand the project. after you finished to search for everything to make it perfect please read the report pdf file. this is our report on this project. check if its has anything wrong or even inaccurate. dont change or write just tell my about your conclutions

### What the AI did (response excerpt, supplied by the student)
> The Windows claim failed here (p. 20, p. 22). The report says a team member ran the freeze-verification command successfully on Windows on 21 Dec.

The rest of the response is not recorded here.

### Student decision
The Windows claim was corrected in `README.md`, `PROJECT_STATUS.md` and `docs/HANDOFF.md` (#51). The current `report.pdf` also states that the strict command stops with `ReproducibilityError` on Windows (pp. 20 and 22).

### Executed verification
- The git-ignored local log `windows_verify.log` (2026-12-26) shows `train_evaluate.py --config config.json` ending with `ReproducibilityError` on this Windows machine, with nothing overwritten. `PROJECT_STATUS.md` records the run at commit `c25b52f`.
- The failure was reproduced and measured on 2026-12-27 (#47).

### Files
None changed by the review (the prompt asked for conclusions only).

## Interaction #51 — Checking/debugging: correction of the 21 December Windows claim in the documentation
- **Date:** 2026-12-26 (logged on 2026-12-27)
- **Tool / model:** Claude Code; the model was not reported to this log
- **Category:** Checking/debugging (documentation consistency)
- **Corrected / rejected suggestion:** No. The corrected claim was a team member's report, not an AI suggestion.

### Prompt (beginning of the prompt, exact text; supplied by the student)
> Correct the 21 Dec Windows claim in README.md, PROJECT_STATUS.md and docs/HANDOFF.md. State that on Windows 11 all 581 checks pass, but train_evaluate.py ends with ReproducibilityError because of small floating-point and recorded-version differences, while predictions, review decisions and group assignments are identical.

This prompt requested the documentation correction. It is not the prompt for the Windows check itself, which is not recorded in this log.

### What the AI did (response excerpt, supplied by the student)
> Only those three files changed, and nothing is staged or committed.

### Student decision
The student committed the three corrected files, together with the revised `report.pdf`, in `8a5b6e5`.

### Executed verification
- Checked in Git on 2026-12-27: `8a5b6e5` changes `README.md`, `PROJECT_STATUS.md`, `docs/HANDOFF.md` and `report.pdf` only, and the three documents contain the requested statement.
- `SPEC.md` and `ROADMAP.md` still carried the earlier claim; they were corrected in #48.

### Files
`README.md`, `PROJECT_STATUS.md`, `docs/HANDOFF.md` (committed by the student in `8a5b6e5`).

## Interaction #52 — SUPPLEMENTARY (not counted): final editorial revision of the report (Stage 8)
- **Date:** 2026-12-27
- **Tool / model:** Claude Code (Claude Opus 5.6, `claude-opus-5-6`)
- **Category:** Supplementary: report editing. **Not counted in the tracker** as design, implementation or checking/debugging: it changed only the wording of the report, not code, models or results.
- **Corrected / rejected suggestion:** No.

### Prompt (excerpts, exact text)
> Perform the final revisions to `report.pdf` before submission.

> Revise the reproducibility wording on pages 20 and 22. Use positive, accurate wording that clearly distinguishes application functionality from strict byte-identical reproduction

> Modify only `report.pdf`. Do not modify any other file, retrain models, change frozen artifacts, stage, commit or push anything.

### What the AI did
- **p. 20:** replaced the text after the first sentence of the software-checks paragraph. It now gives the 2026-12-27 fresh-clone verification of `d2aded8`, names the reference environment, and says that the strict command reports a mismatch elsewhere. The measured Windows differences are kept.
- **p. 22:** labelled `python train_evaluate.py --config config.json` as strict reproduction for the reference environment, and replaced the opening sentences of the paragraph below the commands.
- The mentions of Linux and of `ReproducibilityError` were removed from the report. The Windows and Linux limits remain documented in `README.md`.

### Response excerpt (new text, p. 20)
> All 581 automated tests pass on both macOS and Windows 11. Exact byte-identical reproducibility was verified on the reference environment: macOS arm64, Python 3.11.5, with pinned dependency versions.

These two sentences were supplied by the student in the prompt.

### Student decision
> I approve the updated report.pdf.

### Executed verification
- **Basis for the new date:** before the revision, Claude Code audited a fresh clone of `d2aded8` on macOS arm64 (2026-12-27): 581 checks passed and the strict command reproduced the frozen results (exit code 0). The Windows figures come from the earlier runs (#47, #50) and were not re-measured.
- **Comparison with the version in `d2aded8`:** 23 pages; 21 pages pixel-identical at 150 dpi; pp. 20 and 22 differ only in the edited passages; all 124 links unchanged. Both edited pages were inspected visually.
- **After the revision:** 581 checks passed and the freeze was verified on the working tree.
- **SHA-256:** before `cecbe7652f8ce0dca427bf2fe481654892aa4da71b5cd60779ddfe4cdd783c92`; after `fae2415ad6f6c388c24ce116900a332829edcbd6dba3cd90782a27bb7aceafa6`.

### Files
`report.pdf`; then, on the student's separate request, `README.md`, `PROJECT_STATUS.md`, `SPEC.md`, `ROADMAP.md`, `docs/HANDOFF.md` and `ai_log.md`. Not committed when this entry was written.

## Interaction #53 — Implementation: post-assessment revision
- **Date:** 2026-12-28
- **Tool / model:** Claude Code (Claude Opus 5.6, `claude-opus-5-6`)
- **Category:** Implementation
- **Corrected / rejected suggestion:** The lecturer's assessment corrected AI-written work, including the miscounted "9 of 12" groups (8 are correct). Not added to the tracker's corrected count; the student decides whether it should be.

### Prompt (exact text)
> The lecturer assessed our project (98/100) and asked for three improvements for resubmission. I approve this as a new stage: "Post-assessment revision". Read CLAUDE.md first. Do not commit or push, and do not make live Gemini calls until I approve them.
>
> 1. Ask before switching models (E12)
> - In prompts/analysis_agent.txt: if the requested model is unavailable, say so, list the saved models, ask the manager to choose one and re-ask with that ID (each question starts a fresh history). Never fetch or show another model's scores.
> - Also enforce it in Python: if the question names a model-like ID that is not saved, reject get_metrics and find_examples calls for any model ID the question does not name itself. Return a clear error code.
> - Test: unknown model, valid model, unknown plus an explicitly chosen valid model, and normal questions such as "the chosen classifier".
>
> 2. Check the full message before routing
> - In RouteService.route, count tokens with the encoder's own tokenizer, without truncation and including special tokens. Read the limit from the encoder (256); do not hard-code it.
> - Over the limit: do not classify. Raise a dedicated error asking for the latest request on its own. Show it on the Route screen, clear any old result, and return a clear tool error from predict_enquiry.
> - Test exactly 256 and 257 tokens, two long messages with different endings, the short request alone, and that no message in our four subsets exceeds the limit.
>
> 3. Correct the group count
> - In Explore request groups, compute the number of default groups with share >= 85% from the saved sizes and category counts on every display. The screen must say "8 of 12" and must not show the frozen "9 of 12" text.
> - Do not edit config.json or clustering_registry.json. Correct docs/stage4_clustering_notes.md and current status text, with a dated note.
>
> 4. In checks/test_environment.py, ignore a local version suffix such as "+cpu".
>
> Evidence rules
> - Keep agent_tests.json, all campaign traces and the 13/20 and 17/20 results unchanged. Do not overwrite the recorded hashes. Replace the "current code equals campaign code" checks with checks that the historical record is intact plus a separate fingerprint for the revised agent.
> - Prepare a separate post-assessment run in a new folder: E12 three times, one follow-up that names minilm_lr_C10, and Q04, Q05, Q10 and Q11 once each as regression. Fix the pass conditions before running. E12 passes only with no score-fetching call, no scores shown, all four models listed and a request to choose. Record every result, including failures.
> - Do not change models/, data/ or existing results/.
>
> Run all checks, update SPEC.md, PROJECT_STATUS.md, README.md and ai_log.md, and show me the diff and the planned number of Gemini requests. Then stop.

### What the AI did
- **E12:** new rule in `prompts/analysis_agent.txt`; `tools.check_model_choice` with the error code `MODEL_CHOICE_REQUIRED`; `agent.py` passes the question to the validation.
- **Routing:** token count and limit from the loaded encoder (`models.py`); `EnquiryTooLongError` in `app_data.py`; `ENQUIRY_TOO_LONG` in `tools.py`; Route screen.
- **Group count:** `app_data.dominant_groups` and `app_guide.default_setting_reasons`, used by `views/groups.py`; dated corrections in the documentation. No frozen file was edited.
- **Evidence:** `checks/campaign_record.py` fixes the hashes of the 15 campaign files; the three "current code equals campaign code" checks now use it. `post_assessment.py` and `results/post_assessment/run_plan.json` hold the separate run and the fingerprint of the revised agent.
- **Changes during the work:** the plan file was first named `post_assessment_tests.json`. The existing check of test-derived files failed on that name, so the file was renamed; the check was not relaxed. The word rule for model IDs was extended with result names such as `confusion_matrix` after a review of possible false matches.

### Response excerpt (the new error message)
> No other model is used in its place. Tell the manager that the named model is not available, list the saved models […] and ask them to choose one and ask again with that ID.

### Student decision
Pending: review of the diff and approval of the live re-test.

### Executed verification (actual output, Windows 11, offline)
- Before the changes: `pytest checks` → 581 passed. After them, run as parallel groups covering every check file → 647 passed.
- `python post_assessment.py dry-run` → 8/8 passed (scripted model, no API call).
- `python train_evaluate.py --config config.json` → `ReproducibilityError`, exit code 1, nothing overwritten: the documented Windows behaviour.
- The current code matched all six recorded campaign code hashes before the first edit.
- **Not run:** any live Gemini request; any check on macOS.

### Files
`prompts/analysis_agent.txt`, `tools.py`, `agent.py`, `models.py`, `app_data.py`, `app_guide.py`, `views/route.py`, `views/groups.py`, `agent_evaluation.py`, `post_assessment.py`, `results/post_assessment/run_plan.json`, `checks/` (`campaign_record.py`, `test_post_assessment.py`, `test_agent_evaluation.py`, `test_assistant_model.py`, `test_ui_usability.py`, `test_environment.py`), `SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `docs/HANDOFF.md`, `docs/stage4_clustering_notes.md`, `ai_log.md`. Not committed.

## Interaction #54 — Checking / debugging: two false failures in the E12 checks
- **Date:** 2026-12-28
- **Tool / model:** Claude Code (Claude Opus 5.6, `claude-opus-5-6`)
- **Category:** Checking / debugging
- **Corrected / rejected suggestion:** The review corrected two defects in the AI's E12 checks from #53. Not added to the tracker's corrected count; the student decides whether it should be.

### Prompt (exact text)
> The review approved the agent changes. Before the live run, fix two false failures in the E12 checks in post_assessment.py. No live call has been made. Do not change the agent, tools or prompt, and do not commit, push or call Gemini.
>
> 1. asks_to_choose must accept "Please resubmit your question using one of the IDs above." and similar wording (re-ask, ask again, use one of these IDs). Merely listing the models, or offering no choice, must still fail.
> 2. no_scores_shown must not count "12 categories" as a score in: "Please choose one of these 4 models and I will show accuracy, macro-F1 and log-loss for the 12 categories on selection." Real scores such as "accuracy is 93.04%", "0.9304" and "214 of 230 correct" must still fail.
>
> Add tests for all of these. The original E12 trace must still fail. Then delete only results/post_assessment/run_plan.json (nothing has been run against it), prepare it again, and record the reason in ai_log.md and DEC-48. Run the checks and the dry-run, show me the result, and stop.

### What was wrong and what changed (`post_assessment.py`)
- **`asks_to_choose`:** "Please resubmit your question using one of the IDs above." failed because no listed asking word occurs in it. Wording such as resubmit, re-ask, ask again and use one of these IDs is now accepted.
- **`no_scores_shown`:** "12 categories" was reported as a score because metric names stood in the same sentence (reproduced before the fix). The fixed count of 12 categories is now exempt.
- **Two false passes found by the AI in the same rules, also closed:** a bare "which" ("the saved models, which are …") counted as a request to choose; "214 correct model predictions" was exempt as a number of models.
- The first version of the category exemption still failed the new test, because the matched number includes the space after it; corrected.

### Why the plan was prepared again
`run_plan.json` fixes the SHA-256 of the checking code, so the corrected code would have been refused. No execution had been recorded against it (`status`: 0 recorded, 8 remaining). Only this file was deleted and prepared again, twice: after the first version and after its correction. Compared with the original plan, only the preparation time, the commit note and the hash of `post_assessment.py` differ.

### Student decision
Pending: approval of the live re-test.

### Executed verification (actual output, Windows 11, offline)
- `pytest checks`, run as parallel groups covering every check file → 664 passed (17 new checks). The recorded Stage 7 E12 answer still fails the new conditions.
- `python post_assessment.py dry-run` → 8/8 passed (scripted model, no API call).
- **Not run:** any live Gemini request; any check on macOS.

### Files
`post_assessment.py`, `checks/test_post_assessment.py`, `results/post_assessment/run_plan.json`, `SPEC.md`, `PROJECT_STATUS.md`, `README.md`, `docs/HANDOFF.md`, `ai_log.md`. The agent, tools and prompt are unchanged. Not committed.

## Interaction #55 — Checking/debugging: live post-assessment re-test and documentation
- **Date:** 2026-12-28
- **Tool / model:** live run: `python post_assessment.py run`, Gemini `gemini-3.6-flash`; documentation: Claude Code (Claude Opus 5.6, `claude-opus-5-6`)
- **Category:** Checking/debugging
- **Corrected / rejected suggestion:** No.

### Live run
Run by Alon on macOS (platform and operator student-reported; committed by Alon in `2a7b7c8`), with 0 requests reported as already used that day. Claude Code did not run it. The figures below were read from `results/post_assessment/`.

| Execution | Question | Result | Requests | Tokens |
|---|---|---|---|---|
| P01 | E12 | passed | 1 | 4,215 |
| P02 | E12 | passed | 1 | 3,946 |
| P03 | E12 | passed | 1 | 4,037 |
| P04 | F01 (follow-up) | passed | 2 | 11,888 |
| P05 | Q04 | passed | 3 | 20,190 |
| P06 | Q05 | **failed** (service) | 1 | 0 |
| P07 | Q10 | passed | 1 | 3,810 |
| P08 | Q11 | **failed** (`clarification_required`) | 1 | 3,843 |
| **Total** | | **6/8** | **11** | **51,929** |

- P06 (Q05): the only request returned a Gemini 503 (high demand). There is no retry by design, so no answer was given. This is a service failure and says nothing about the answer the agent would have given.
- P08 (Q11, "Show me that group."): the agent asked for the method, k and group number, as intended, and described no group. It explained that the ID runs from "`0` through `11`" for k = 12. The number check rejects every number that no tool result, setting or question contains; 11 follows from k = 12 but is not stored, so the check rejected it.
- Both failures stay official results. The conditions were not changed after the results.

### Prompt for the documentation update (exact text)
> The live post-assessment re-test is finished and committed in 2a7b7c8: 6/8 passed. E12 passed 3/3, F01, Q04 and Q10 passed, P06 failed with a Gemini 503, and P08 failed because the validator rejected the 11 in "0 through 11". Read results/post_assessment/ and update the documentation only. Do not change code, checks, results, models, data, config.json or report.pdf. Do not commit, push or call Gemini.
>
> 1. Update README.md, SPEC.md (DEC-48), PROJECT_STATUS.md, ROADMAP.md and docs/HANDOFF.md: the re-test was run on 2026-12-28 with gemini-3.6-flash, 11 API requests, 51,929 tokens, 6/8 passed. Keep both failures as official results and explain them. The conditions were not changed after the results. Keep 13/20 and 17/20 unchanged.
> 2. Current-status text must say that the repository is public, 664 checks pass on Windows 11, and the report has 24 pages (new p. 22: "Corrections after the assessment"). Do not rewrite historical records.
> 3. In ai_log.md add #55 (checking/debugging): the live re-test, run by Alon on macOS, and this documentation update. Add #56 (supplementary, not counted): the report was revised in a separate Claude session, student-reported. Update the tracker to exactly 3 design / 17 implementation / 31 checking, 8 corrected or rejected, 5 supplementary. If these counts do not match the entries, stop and tell me.
>
> Run all checks, show me the diff and stop.

### What the AI did
- Read the records and updated `README.md`, `SPEC.md`, `PROJECT_STATUS.md`, `ROADMAP.md`, `docs/HANDOFF.md` and this log. No code, check, result, model or data file was changed.
- Checked the tracker against the entries before updating it; the requested totals match.
- Found that `report.pdf` in the repository still has 23 pages and no "Corrections after the assessment" page, and recorded this next to the 24-page statement.

### Response excerpt (agent's answer in P01)
> The model `encoder_C1` is not available. […] Please choose one of these saved model IDs and ask your question again with that ID.

### Student decision
The student decided to keep both failures as official results and not to change the conditions. Review of this documentation update: pending.

### Executed verification (Windows 11, offline)
- `run_plan.json` is unchanged since `3eee6d1`, before the run; its hashes of the agent and of the checking code equal the current files.
- The request and token totals were recomputed from `api_requests.csv` and `agent_results.csv`.
- `pytest checks`, run as parallel groups covering every check file → 664 passed.
- The repository URL answers without a login (HTTP 200).

### Files
`README.md`, `SPEC.md`, `PROJECT_STATUS.md`, `ROADMAP.md`, `docs/HANDOFF.md`, `ai_log.md`. Not committed when this entry was written.

## Interaction #56 — SUPPLEMENTARY (not counted): report revision after the assessment (student-reported)
- **Date:** reported on 2026-12-28
- **Tool / model:** a separate Claude session (model not reported)
- **Category:** Supplementary: report editing. **Not counted in the tracker:** the prompts and responses were not provided to this log.
- **Corrected / rejected suggestion:** Not recorded.

### What was reported
The report was revised in a separate Claude session. It now has 24 pages, with a new p. 22, "Corrections after the assessment".

### Verification
- When this entry was written, the revised file was not in the repository: at `2a7b7c8`, `report.pdf` is the earlier version (23 pages, SHA-256 `fae2415a…afa6`).
- **Later the same day:** the student replaced `report.pdf` with the final version. Claude Code checked the file: 24 pages, SHA-256 `da5b846373fdd2790a3209b614b27776b5ad67333cba31f6d6e4309be0a98600`, p. 22 "Corrections after the assessment", evidence snapshot `0c6ae80`. The re-test figures on p. 22 (6/8, 11 requests, 51,929 tokens, both failures) and the log totals on p. 23 (3 / 17 / 31, 8 and 5) match the repository. The rest of the report was not checked again.
- All 664 checks also pass on macOS (run by Alon on 2026-12-28, student-reported).
