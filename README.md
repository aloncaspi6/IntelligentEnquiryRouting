# Intelligent Enquiry Routing

A Python/Streamlit application that classifies banking customer enquiries into 12 categories, flags uncertain predictions for human review, groups similar messages for exploration, and lets a support manager query results through a bounded, tool-using LLM analysis agent.

Final project for **Foundations of Data Science — Final Project, Option A ("Customer-Enquiry Routing App")**.

> **Post-assessment revision (2026-12-28):** the agent asks the manager to choose when a requested model is not saved; messages longer than the encoder's 256-token limit are not classified; the default grouping is correctly described as 8 of 12 single-theme groups. The live re-test of the revised agent (2026-12-28, `gemini-3.6-flash`) passed 6 of 8 executions, including all three for the unsaved-model question (see [below](#post-assessment-re-test)). All 664 checks pass on Windows 11 and macOS, and the repository is public. The final [report](report.pdf) has 24 pages; its new p. 22, "Corrections after the assessment", describes this revision. The Stage 7 results describe the agent before this revision.
>
> **Status (2026-12-27):** Stages 0–7 and G-FREEZE are complete and approved (Stage 6: `317edd2` plus independent-review fixes `856503c`; **Stage 7 closed on 2026-12-09** after independent review and student approval, final commit `396c2e9`). A **post-evaluation UI usability revision** (2026-12-09; [docs/ui_usability_revision.md](docs/ui_usability_revision.md)) adds legends, explanations and a misclassified-message filter; it was independently reviewed, approved by the student and committed in `c5f8948`. The Stage 7 results describe the interface before that revision. Verification at that time: 581 checks pass and the frozen results are reproduced in a fresh clone of `d2aded8` (macOS arm64, 2026-12-27). No planned code development, model training or campaign execution remains. The LLM analysis agent answered the worked request live (Gemini API free tier, `gemini-3.6-flash`). **Stage 7 (testing and integration): the 20-execution agent test campaign started on 2026-12-06 (all 20 executions recorded by 2026-12-09; 13 pass under the original conditions, 15 with the documented correction C1, 16 with C1 and C2, 17 with C1, C2 and C3; of the three remaining failures, two are Gemini service errors and one (E12) is kept as a failure by the student's decision; the final analysis and the manual-versus-agent comparison are in [docs/stage7_final_evaluation.md](docs/stage7_final_evaluation.md)). A manual evaluation session for AT-06 took place on 2026-12-07; the final AT-06 comparison is in the same document. The full fresh-clone check (AC-01) was verified on macOS arm64. On Windows 11, all 581 checks pass (2026-12-26), but the strict freeze verification (`train_evaluate.py`) ends with `ReproducibilityError` because of small floating-point and recorded-version differences; predictions, review decisions and group assignments are identical (see [Windows](#windows)). Linux (note of 2026-12-28): the assessor's run of the original submission passed 580 of 581 checks; the one failure was the torch `+cpu` version suffix, which `checks/test_environment.py` now ignores. The full revised suite has not been recorded on Linux (see [Installation](#installation-and-reproduction)). Stage 8 is in progress and not complete: the three-minute demonstration video ([docs/demo.mp4](docs/demo.mp4), see [Demonstration video](#demonstration-video-stage-8)) is complete and was approved by the student on 2026-12-15 (commit `e70a487`); the final report ([report.pdf](report.pdf)) is complete and approved; the final fresh-clone and submission audit passed. Outstanding: the final commit hash or release tag, and submission (the repository is now public).** The three classifiers are trained on the fit subset; C and the Route classifier were chosen on selection; T and the review threshold were fitted on calibration; the message groups are fitted on the fit subset only. See [PROJECT_STATUS.md](PROJECT_STATUS.md) and [docs/HANDOFF.md](docs/HANDOFF.md).

## Implemented vs planned

| Implemented and tested | Planned (not implemented) |
|---|---|
| Reproducible, checksum-verified BANKING77 download (`data.py download` / `verify`) | |
| Training-only exploration (`data.py explore`, `results/stage1a/`) | |
| Frozen 12 categories (`data/intents.json`) and `config.json` inputs | |
| Duplicate/conflict handling and the grouped stratified 70/15/15 split (`data.py prepare`, `data/processed/`) | |
| Stage 2 classifiers (`models.py`, `train_evaluate.py --stage 2`): frequency baseline, TF-IDF + LR, frozen MiniLM + LR; six selection scores; saved models in `models/` | **Resubmission:** tag `resubmission-1` (the original tag `final-submission` stays unchanged) |
| Stage 3 (`train_evaluate.py --stage 3`, approved and committed): temperature scaling on calibration, review threshold, `metrics.csv` / `predictions.csv` / `calibration.csv` for fit/selection/calibration; paired-bootstrap and test-mistake functions (run on the official test set at G-FREEZE; see the G-FREEZE row) | Stage 8: assessor access and submission |
| Stage 4 (`train_evaluate.py --stage 4`, approved and committed): one shared PCA (20 dims) on fit embeddings; K-means and diagonal Gaussian mixture for k = 6/12/18 × seeds 0/1/2; representatives; ARI stability, entropy/mutual information, 100-shuffle test; default K-means k = 12 | |
| Stage 6 (approved; `317edd2` + `856503c`): five agent tools with a test-refusing data-access layer (`tools.py`), bounded controller with 16 / 12 / 2 limits and traces (`agent.py`), Gemini free-tier adapter and scripted test client (`llm_client.py`), system prompt (`prompts/analysis_agent.txt`), screen 5 | |
| G-FREEZE (`--stage freeze` / `test` / `verify`, approved and committed): hash-verified freeze record and manifest; official test subset (480) with duplicate audit; test rows for all four models; frozen review rule on test; paired bootstrap; ten test mistakes; reproducibility verification | |
| Overwrite protection for canonical artifacts once later decisions exist or after G-FREEZE (DEC-34, DEC-35, DEC-36, DEC-38) | |
| Streamlit application (`streamlit run app.py`, approved): Data overview, Route an enquiry, Explore request groups, Compare models, Ask the analysis agent — results read from saved files only (the agent screen also calls the Gemini API free tier when asked) | |
| Stage 7 (approved, closed 2026-12-09, `396c2e9`): 20-execution agent test campaign (`agent_evaluation.py`, `results/agent_evaluation/`), original 13/20 and corrected 17/20; AT-06 manual comparison; acceptance checklist ([docs/stage7_final_evaluation.md](docs/stage7_final_evaluation.md)). It evaluated the interface **before** the UI revision | |
| Post-evaluation UI usability revision (approved, `c5f8948`; [docs/ui_usability_revision.md](docs/ui_usability_revision.md)): confusion-matrix legend, mistake filters, metric explanations. Not part of the Stage 7 experiment; not evaluated with users | |
| Three-minute demonstration video ([docs/demo.mp4](docs/demo.mp4); Stage 8, student-approved 2026-12-15, `e70a487`) and its worked-request trace ([`worked_request_video_9d4ec7a87b11.json`](results/agent_traces/demonstrations/worked_request_video_9d4ec7a87b11.json)) | |
| Final report ([report.pdf](report.pdf); Stage 8) and links to all [deliverables](#deliverables) | |
| Post-assessment revision (2026-12-28, DEC-48): model-choice rule, message-length check, recomputed group count | |
| Live re-test of the revised agent (2026-12-28; 6/8 passed; [results/post_assessment/](results/post_assessment/)) | |
| 664 automated checks (`checks/`; latest runs on 2026-12-28: 664 passed on Windows 11 and, student-reported, on macOS; before this revision, on macOS, 2026-12-27: 581 passed; the existing demonstration-trace check also covers the video trace). All 581 also pass on Windows 11 (2026-12-26) | |

## Purpose

A bank's customer-support manager pastes an enquiry and gets:
- calibrated probabilities for 12 supported categories (e.g. `card_arrival`, shown as "Card delivery"),
- a suggested category and either **automatic route** or **needs human review**, based on a confidence threshold chosen from held-out calibration data,
- tools to inspect data, compare models, browse message groups and ask an analysis agent questions answered from saved results with traceable evidence.

## Application screens (Stages 5–6)

| Screen | What it does |
|---|---|
| 1. Data overview | Subset/category selection, roles of the four data subsets, counts, text-length distribution, duplicates and exclusions (full file versus 12 categories), source messages with IDs |
| 2. Route an enquiry | 12 calibrated probabilities, top three, suggested category, review status, model ID, CSV export |
| 3. Explore request groups | K-means / Gaussian-mixture groups (k = 6, 12, 18) with the selected method, k and group shown prominently, representative messages with source IDs, explained stability and mutual-information quality panel |
| 4. Compare models | Baseline vs TF-IDF vs MiniLM-encoder vs calibrated Route classifier; scores with explanations, confusion matrix with a blue/gold legend, misclassified messages filterable by recorded/predicted category (all matching mistakes), reliability, saved review-rule outcomes, paired bootstrap |
| 5. Ask the analysis agent | LLM requests five validated Python tools; answer with source IDs and an expandable call trace |

## Demonstration video (Stage 8)

**[docs/demo.mp4](docs/demo.mp4)**: a three-minute screen recording of the running application (PDF p.24, SUB-05). The student approved it on 2026-12-15, and it was committed in `e70a487`.

- **Format:** 180 s (4,500 frames at 25 FPS), 1920 × 1080, H.264, no audio track. English captions and visual annotations explain each step. Opening and closing summary cards.
- **Content:** recordings of all five screens:
  - **Route an enquiry:** automatic routing of a confident enquiry; human review for a low-confidence one; the model details; CSV export.
  - **Data overview:** the development subsets, filters and source messages.
  - **Compare models:** the official held-out test results; confusion matrix; review outcomes.
  - **Explore request groups:** K-means k = 12, a selected group with representative enquiries, and group quality with the shuffle test.
  - **Ask the analysis agent:** the exact worked request from PDF p.20, run live on the Gemini API free tier (`gemini-3.5-flash-lite`). The video shows the two dependent function calls, their returned results and the evidence-backed answer.
- **Closing card:** official test results of the frozen Route classifier: 480 test enquiries, 94.4 % accuracy (453 / 480 = 94.375 %, shown as 0.9437 in the app), and the frozen 70 % review threshold. This test accuracy is not the 93.0 % **selection** accuracy (214 / 230) that the agent reports in the worked request.
- **Trace of the recorded agent run:** [`worked_request_video_9d4ec7a87b11.json`](results/agent_traces/demonstrations/worked_request_video_9d4ec7a87b11.json). It records `get_metrics` on selection (n = 230, run `dev-a4ac9cfe8fe4`), then `find_examples` for the returned largest mistake pair: recorded `card_delivery_estimate`, predicted `card_arrival`, 3 mistakes. It also records the three returned source messages (`train-01024`, `train-01115`, `train-01107`) and the answer. The run made 3 model replies and 2 function requests, with 0 failed requests and 0 corrections, in 3.666 s and 18,189 tokens. It is supplementary demonstration evidence: it does not replace or change the Stage 7 campaign records in `results/agent_evaluation/`.
- **How it was made:** with ChatGPT's help, the student developed an external Python script. The script drove the real Streamlit application through browser automation, recorded it, and added the captions, annotations, progress indicators and cards. The student reviewed several iterations; the final closing card was later edited to show the official test results, and only that card changed. The script and the intermediate versions are not part of the repository. See `ai_log.md` #44.

## Architecture

```
train_evaluate.py ──► data.py / models.py ──► models/, results/, config.json, data/intents.json
       (offline training, selection, calibration, clustering, frozen test evaluation)

app.py (Streamlit) ──loads saved artifacts──► screens 1–4
        └─ screen 5 ──► agent.py (bounded controller) ──► llm_client.py (provider adapter)
                                 └──► tools.py (schemas, registry, validation) ──► saved results
checks/  (pytest: splits, leakage, probabilities, scores, tool validation, agent limits)
```

| Module | Responsibility                                                                     |
|---|------------------------------------------------------------------------------------|
| `app.py` | Five screens, controls, plots, source views, CSV downloads.                        |
| `data.py` / `models.py` | Development subsets, representations, classifiers, temperature scaling, clustering |
| `train_evaluate.py` | Comparisons and frozen test evaluation; saves models/results                       |
| `tools.py` | Agent tool functions, schemas, registry, validation, JSON results                  |
| `agent.py` / `llm_client.py` | Bounded agent loop, provider adapter, trace saving                                 |
| `checks/` | Automated checks                                                                   |

Methods (from the specification): category-frequency baseline; TF-IDF (unigrams + bigrams) + multinomial logistic regression; frozen `sentence-transformers/all-MiniLM-L6-v2` embeddings + logistic regression; C ∈ {0.1, 1, 10} chosen by selection log-loss; temperature scaling on a calibration subset; review threshold from {0.5,…,0.9}; PCA(20) + K-means / diagonal GMM clustering. Full requirements: [SPEC.md](SPEC.md). Stage plan: [ROADMAP.md](ROADMAP.md).

## Development environment

| Item | Version |
|---|---|
| OS / hardware | macOS, Apple M2 (arm64), 16 GB RAM |
| Python | 3.11.5 (project virtual environment `.venv`) |
| Key packages | numpy 2.4.6 · pandas 3.1.1 · scipy 1.17.1 · scikit-learn 1.9.1 · sentence-transformers 6.3.0 · transformers 5.24.1 · torch 2.15.0 · streamlit 1.67.0 · plotly 7.2.0 · joblib 1.6.0 · python-dotenv 1.2.4 · google-genai 3.7.0 · pytest 9.2.0 |
| Encoder | `sentence-transformers/all-MiniLM-L6-v2`, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` (pinned in `config.json` `inputs.classifiers`; run on CPU with frozen weights; weights downloaded on first use, not committed) |
| LLM provider | Google Gemini API, **free tier only** (DEC-42); default model `gemini-3.6-flash` (allowed: `gemini-3.6-flash`, `gemini-3.8-flash`, `gemini-3.5-flash-lite`); SDK `google-genai` 3.7.0; 180 s per request, 600 s per question |

All versions are pinned in [requirements.txt](requirements.txt).

## Installation and reproduction

Requirements: **Python 3.11.x** (the pins were resolved and verified with 3.11.5), git, and internet access for the dataset and, from Stage 2, the encoder download. Use a virtual environment; the recommended location is `<repo>/.venv`, which `.vscode/settings.json` points to.

> Verified end to end on macOS (Apple Silicon) before the post-assessment revision; all 664 checks pass on macOS after it (2026-12-28, student-reported). On Windows 11 (Python 3.11.9), all 664 checks pass (2026-12-28), but the strict freeze verification (`python train_evaluate.py --config config.json`) ends with `ReproducibilityError`. See "Windows" below. **Linux (2026-12-28):** the assessor's Linux run of the original submission passed 580 of 581 checks. The one failure was the torch `+cpu` version suffix, which `checks/test_environment.py` now ignores. The full revised suite has not been recorded on Linux.

**macOS / Linux**
```bash
git clone https://github.com/aloncaspi6/IntelligentEnquiryRouting.git
cd IntelligentEnquiryRouting
python3.11 -m venv .venv          # call a 3.11 interpreter explicitly (system python3 may be newer)
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python data.py download            # BANKING77 raw files -> data/raw/ (git-ignored), checksums verified
python data.py prepare --config config.json   # reproduces data/processed/ byte-identically
python -m pytest checks            # expected: all checks pass
```

**Windows (PowerShell)**
```powershell
git clone https://github.com/aloncaspi6/IntelligentEnquiryRouting.git
cd IntelligentEnquiryRouting
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1           # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python data.py download
python data.py prepare --config config.json
python -m pytest checks              # expected: all checks pass (see "Windows" below)
```

Notes:
- **Public repository:** no access request is needed to clone it.
- **Course PDF:** not in the repository (see "Course specification" below).
- **macOS python.org installers:** HTTPS downloads use the pinned `certifi` CA bundle, so running "Install Certificates.command" is not needed for `data.py`.
- **Linux torch wheels:** on Linux, `pip` may install a large CUDA-enabled `torch` build. It works on CPU-only machines too.
- **`.env`:** holds the Gemini API key for the analysis agent (see "Analysis agent"); it is git-ignored and must never be committed.
- **VS Code:** "Python: Select Interpreter" → `.venv`. This is recommended, not required by the checks.

### Windows

- **After the post-assessment revision (2026-12-28, Windows 11, Python 3.11.9):** all 664 checks pass; the strict command below still ends with `ReproducibilityError`, as expected.
- **Earlier result (2026-12-26, Windows 11, Python 3.11.9, commit `c25b52f`):**
  - **All 581 checks pass** (`python -m pytest checks`).
  - **`python train_evaluate.py --config config.json` ends with `ReproducibilityError`** (exit code 1; nothing is overwritten). The freeze hash check passes, but the byte-for-byte comparison does not, because of small floating-point differences and different recorded versions (Python `3.11.9` and torch `2.15.0+cpu` instead of `3.11.5` and `2.15.0`). It also compares the platform, so it cannot pass on Windows.
  - **The predictions, review decisions and group assignments are identical.** The largest numerical difference is about 2e-6 in the official test results, about 1e-6 in the Stage 3 results and about 2e-4 in the per-message clustering scores. The command stops at the official test results; Stages 3 and 4 were compared separately.
  - This corrects the earlier statement that the command succeeded on Windows on 2026-12-21. That was a team member's report without a log, and it was not reproduced.
- **Python 3.11.x** is required: `py -3.11 -m venv .venv`, then `.venv\Scripts\Activate.ps1`. The remaining setup commands are the same as on macOS / Linux.
- **Line endings:** `.gitattributes` keeps every text file LF, even with Git for Windows' default `core.autocrlf=true`, so the frozen hashes match. `PYTHONUTF8` is not needed.
- **Reproduction:** bit-identical reproduction of the clustering and G-FREEZE results is guaranteed only on macOS arm64 (the reference machine). **DEC-47 (test-only; approved 2026-12-27):** outside the reference environment, checks compare continuous values within documented tolerances and keep discrete values and hashes exact; the strict comparison path is exercised on every platform with controlled, locally computed inputs instead of being skipped.
  - **Historical record, 2026-12-15 (Windows 11), before the latest test revision; since resolved:** 574 passed, 3 skipped, 1 failed. The four checks that originally failed passed in that run (`test_clustering.py::test_quality_results_recomputed_from_saved_assignments`, `::test_reloaded_models_reproduce_assignments`, `test_gfreeze.py::test_verify_mode_reproduces_without_writing`, `::test_changing_test_labels_leaves_predictions_identical`). The remaining failure, `test_clustering.py::test_reload_check_detects_errors[reference]`, came from a PCA projection difference of about 4e-7 between Windows and the saved results. The strict comparison failed on that difference before it reached the intentionally corrupted assignment. That check was then revised (controlled baselines; the three skips removed). **All 581 checks pass on Windows 11 (2026-12-26).**
  - **First recorded 2026-12-15; still the case on 2026-12-26:** on Windows, `python train_evaluate.py --config config.json` fails with `ReproducibilityError` because the saved official results are not reproduced byte-for-byte there; the freeze hash check itself passes. The production verify mode (DEC-24) is deliberately strict and unchanged: byte-identical reproduction is guaranteed on the reference machine only (DEC-33).
- **`python data.py explore`:** on other hardware, `results/stage1a/train_category_summary.csv` gets the same rows, but categories with equal counts may come out in a different order.
- **VS Code:** `.vscode/settings.json` points to `.venv/bin/python`; on Windows select `.venv\Scripts\python.exe` manually ("Python: Select Interpreter").

### Training and evaluation (Stages 2–4 and G-FREEZE implemented)

All decisions are now frozen (G-FREEZE), so the canonical pipeline no longer trains anything:

```bash
python train_evaluate.py --config config.json                 # after G-FREEZE: verify the freeze, reproduce the official test
                                                              # evaluation and rerun Stages 3-4 in temporary folders (DEC-24); writes nothing
python train_evaluate.py --config config.json --stage verify  # the same verification, explicitly
python train_evaluate.py --config config.json --stage test    # frozen official test evaluation: written once, later runs must reproduce it
python -m pytest checks
```

> **Windows note:** `python train_evaluate.py --config config.json` (and `--stage verify` / `--stage test`) is expected to end with `ReproducibilityError` on Windows. It compares files byte for byte with the macOS arm64 reference, and Windows gives small floating-point and recorded-version differences. The predictions, review decisions and group assignments are identical, and nothing is overwritten. Use `python -m pytest checks` to verify the project on Windows (all 581 checks pass). Details: [Windows](#windows).

Before the freeze, the stages were run as `--stage 2`, `--stage 3` and `--stage 4`, then `--stage freeze` and `--stage test`. After the freeze, canonical Stage 2–4 runs, a second freeze and any rewrite of the test results are refused. Reproducibility runs use separate output folders (`update_config=False`).

**G-FREEZE (approved; committed in `45c3744`).** `--stage freeze` verified every decision and wrote `config.json` `determined.freeze`: a hash of `inputs` + `determined` without `freeze`, and of [models/freeze_manifest.json](models/freeze_manifest.json). The manifest lists the hashes of 45 frozen files and the development blocks of the result files. `--stage test` verifies the freeze before opening any test message. It filters the official test file to the 12 categories (480 messages, 40 per category), audits duplicates (report-only: 3 test messages duplicate development messages), and evaluates the four frozen models without refitting anything.

**Official test results (n = 480):**

| Model | Accuracy | Macro-F1 | Log-loss |
|---|---|---|---|
| Baseline | 0.0833 | 0.0128 | 2.5082 |
| TF-IDF, C = 10 | 0.9375 | 0.9373 | 0.3879 |
| MiniLM, C = 10 | 0.9437 | 0.9437 | 0.2290 |
| **Route** (MiniLM, T = 0.7652) | **0.9437** | **0.9437** | **0.1878** |

- **Frozen review rule t = 0.7:** 439 of 480 auto-routed, 12 of them wrong. Error is 2.73 % (≤ 5 %) and coverage 91.5 %; on calibration it was 3.79 % and 92.1 %. One held-out sample does not guarantee future error.
- **Paired bootstrap (TF-IDF loss minus encoder loss, original probabilities, 1,000 resamples, seed 42):** Δ = 0.159, interval [0.122, 0.199], which supports lower encoder loss.
- Files:
  - [results/review_outcomes.csv](results/review_outcomes.csv)
  - [results/bootstrap.csv](results/bootstrap.csv)
  - [results/test_mistakes.csv](results/test_mistakes.csv)
  - [results/test_duplicate_audit.csv](results/test_duplicate_audit.csv)
  - [data/processed/test.csv](data/processed/test.csv)
  - test rows in the three Stage 3 CSVs (`subset = test`)
- Notes for the report: [docs/gfreeze_test_notes.md](docs/gfreeze_test_notes.md).

Stage 2 reads only `data/processed/fit.csv` and `selection.csv`. It writes `models/` (baseline, retained TF-IDF and MiniLM models, `model_registry.json`), `results/selection_scores.csv` and `results/baseline_selection_score.csv`, and fills `config.json` `determined.classification`. The first run downloads the pinned encoder (about 90 MB) into the Hugging Face cache. On the reference machine a run takes about 5 s and reproduces the saved files byte-identically. Once later-stage decisions exist in `config.json` `determined` (or after G-FREEZE), writing the canonical `models/`, `results/` or `config.json` is refused. Reproducibility runs must then use separate output directories without updating the config: `python -c "import train_evaluate as T; T.run_stage2('config.json', models_dir='/tmp/s2/models', results_dir='/tmp/s2/results', update_config=False)"`.

**Stage 2 results (selection subset, n = 230; mean log-loss, natural log):** baseline 2.4621. TF-IDF: C=0.1 1.9972, C=1 0.8943, **C=10 0.4117**. MiniLM: C=0.1 1.3384, C=1 0.4734, **C=10 0.2308**. **Route classifier: MiniLM + LR, C = 10.** Full-precision values: [results/selection_scores.csv](results/selection_scores.csv).

Stage 3 loads the saved Stage 2 models (hash-checked; nothing is retrained) and reads only the fit, selection and calibration subsets; it never opens the official test file. It fits one temperature T for the Route classifier on the calibration logits (bounded search over log T, T ∈ [0.05, 20], with convergence and boundary checks). It then chooses the review threshold on the adjusted calibration probabilities: the smallest t ∈ {0.5, …, 0.9} with at least 20 accepted and error ≤ 5 %, both inclusive, else "review every enquiry". It evaluates the four comparison entries on the three development subsets and writes:
- [results/metrics.csv](results/metrics.csv): accuracy, macro-F1, mean log-loss, per-category precision/recall/F1, confusion counts
- [results/predictions.csv](results/predictions.csv): per-message probabilities, confidence, Route review status
- [results/calibration.csv](results/calibration.csv): reliability bins, threshold rows and saved-rule rows, distinguished by `row_type`
- [models/route_classifier.json](models/route_classifier.json): T and the rule saved with the chosen model

It also records T and the rule in `config.json` `determined.calibration`. Undefined values (error with no accepted messages, empty-bin means) are empty cells, never 0. A run takes about 5 s and reproduces its outputs byte-identically on the reference machine.

Stage 4 reads only `data/processed/fit.csv`. It recomputes the frozen MiniLM embeddings (byte-identical to Stage 2's), fits one shared PCA (384 → 20 dimensions), and fits K-means and diagonal Gaussian mixtures for k ∈ {6, 12, 18} × seeds {0, 1, 2}. Recorded categories are never passed to PCA or clustering; they are used afterwards to describe groups. It computes ARI between seeds, entropy and mutual information (nats), and a 100-shuffle reference (seed 42), and writes:
- [models/clustering/](models/clustering/): PCA, 18 models, registry
- [results/clusters.csv](results/clusters.csv): assignments
- [results/clustering_results.csv](results/clustering_results.csv): six quality rows
- [results/clustering_runs.csv](results/clustering_runs.csv): per-run convergence and sizes
- [results/shuffled_mi.csv](results/shuffled_mi.csv): 600 shuffled MI values
- [results/cluster_groups.csv](results/cluster_groups.csv): group summaries and five representatives per group

It also records `config.json` `determined.clustering`. It runs single-threaded for bit-reproducible results (about 5 s).

**Stage 4 results (approved; fit subset only):**
- PCA keeps 69.0 % of the variance; all 18 runs converged with no empty groups.
- Mean seed-pair ARI: K-means 0.768 / **0.911** / 0.771, mixture 0.658 / 0.839 / 0.672 (k = 6 / 12 / 18).
- Observed mutual information exceeds all 100 shuffled values in every setting. MI grows with k, so it was not used alone to rank settings. The shuffle range is a permutation reference for this sample, not a confidence interval.
- **Default: K-means, k = 12** (most stable; groups read as support themes). Evidence: [docs/stage4_clustering_notes.md](docs/stage4_clustering_notes.md).

**Stage 3 results (approved; development subsets only, no test data):** T = **0.7652** (calibration log-loss 0.2901 → 0.2668). Route model ID `route_minilm_lr_C10_T0.7652`. **Review threshold t = 0.7**: on calibration, 211 of 229 enquiries auto-routed, 8 of them wrong (coverage 92.1 %, error 3.8 %). Accuracy is unchanged by scaling (fit 0.987, selection 0.930, calibration 0.926). The ≤ 5 % criterion is an observed in-sample calibration result on 229 messages (8 errors); it does not guarantee a population or future/test error below 5 % (p.9). Calibration results are in-sample for T and t; the independent check comes from the official test set, evaluated once at the G-FREEZE gate (results above). Details: [PROJECT_STATUS.md](PROJECT_STATUS.md).

### Run the application (Stage 5)

```bash
streamlit run app.py        # opens http://localhost:8501
```

The app loads the saved models and results only; it never trains or recomputes statistics, and it writes no files. The first **Route** request loads the pinned MiniLM encoder (downloaded once into the Hugging Face cache). Screens:

| Screen | What it shows |
|---|---|
| Data overview | Fit / selection / calibration / all development; counts, character and word lengths, source messages with IDs, duplicates and exclusions |
| Route an enquiry | Paste text and press Route: suggested category, confidence, automatic route or human review (saved rule), top three, all 12 calibrated probabilities, model ID, T, rule; CSV export |
| Explore request groups | K-means / Gaussian mixture, k = 6 / 12 / 18 (saved seed-0 runs; default K-means k = 12); sizes, category counts, representatives; Group quality and the shuffled-MI histogram |
| Compare models | Four models × fit / selection / calibration / official test: scores, per-category table, confusion matrix, mistakes; training and selection; confidence and review; TF-IDF versus encoder bootstrap |
| Ask the analysis agent | Choose one of the three approved free-tier Gemini models (starts at `LLM_MODEL`; kept for the browser session; changing it sends nothing), type a question and press Ask: answer shows the model that produced it, with source IDs and run references, an expandable record of every function call, argument and result, and clear failure messages. Development data only (no official test data). Needs a Gemini API key; without one, Ask is disabled and the other screens work normally |

Navigation is grouped in the sidebar (Operations, Analytics, Assistant). Route is the default page at `/`; other pages are at `/overview`, `/compare`, `/groups` and `/agent`. Confidence is shown as a percentage, and undefined statistics as "Undefined" (an empty cell in CSV downloads). The theme is in `.streamlit/config.toml`.

## Data

**BANKING77** (PolyAI): `train.csv` (10,003 enquiries), `test.csv` (3,080) and `categories.json` (77 labels) from the `banking_data` folder of [PolyAI-LDN/task-specific-datasets](https://github.com/PolyAI-LDN/task-specific-datasets), pinned to commit `9d081458ff52e53cf7e848f414e6e9344e4e6696`.

```bash
python data.py download   # fetch into data/raw/ (git-ignored), verify git blob SHA-1, write data/raw_manifest.json
python data.py verify     # re-check raw files against the recorded SHA-256 checksums
python data.py explore    # training-only summaries into results/stage1a/
python data.py prepare --config config.json   # frozen 12 categories -> grouped stratified split in data/processed/
```

### Reproducing the prepared data on a fresh clone

```bash
python -m pip install -r requirements.txt
python data.py download                      # raw files + checksum verification
python data.py prepare --config config.json  # rewrites data/processed/ byte-identically
python -m pytest checks
```

`data/processed/split_manifest.json` records input checksums, the seed, ratios, algorithm, library versions, counts and output checksums. A rerun must reproduce its `assignment_sha256`.

Verified on macOS arm64 on 2026-12-07 at commit `a0a4e3a` (fresh clone, new Python 3.11.5 virtual environment, the README commands, `streamlit run app.py`; AC-01). On Windows 11, all 581 checks pass, but the strict freeze verification ends with `ReproducibilityError` (2026-12-26; see [Windows](#windows)). Linux (note of 2026-12-28): the assessor's run of the original submission passed 580 of 581 checks; the one failure was the torch `+cpu` version suffix, which `checks/test_environment.py` now ignores. The full revised suite has not been recorded on Linux. The check was repeated on 2026-12-27 in a fresh clone of `d2aded8` on macOS arm64: 581 checks passed and the frozen results were reproduced. `requirements.txt` pins the direct dependencies and is kept unchanged (student decision, DEC-44); transitive packages may resolve to newer versions on a fresh install (observed for 7 packages, with all results still reproduced exactly).

The raw files are kept byte-for-byte unchanged. Source, licence, attribution, sizes and checksums are recorded in [`data/raw_manifest.json`](data/raw_manifest.json).

**Attribution and licence:** BANKING77 by PolyAI — I. Casanueva, T. Temčinas, D. Gerz, M. Henderson, I. Vulić, "Efficient Intent Detection with Dual Sentence Encoders", *Proceedings of the 2nd Workshop on NLP for ConvAI*, 2020. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Frozen categories** ([data/intents.json](data/intents.json), approved 2026-11-25; selection rationale in [docs/stage1a_category_proposal.md](docs/stage1a_category_proposal.md)): Card delivery (`card_arrival`), Card delivery time, Card activation, Link card to app, Card not working, Declined card payment, Unrecognised card payment, Compromised card, Lost or stolen card, PIN blocked, Change PIN, Card expiring / replacement.

**Development split** (seed 42, grouped by normalised duplicates, stratified by category): fit 1,071 · selection 230 · calibration 229 (total 1,530). Per-category counts: [data/processed/split_counts.csv](data/processed/split_counts.csv). The official test file is not prepared until the G-FREEZE gate.

## Analysis agent (Stage 6)

The agent screen and `python agent.py` use the **Google Gemini API free tier** (no billing, no cost). The model chooses one of five Python functions per turn; the application validates and runs it on the saved development results and returns the result to the model, up to 16 model replies, 12 function requests and 2 corrected requests per question.

**Get a free API key (about 2 minutes):**
1. Open <https://aistudio.google.com/apikey> and sign in with a Google account.
2. Click **Create API key**. Let it create a new project, or pick one **without a billing account**: a project without billing stays on the free tier. Do not enable billing.
3. Copy the key, then in the repository root:
   ```bash
   cp .env.example .env        # Windows: copy .env.example .env
   ```
   and set `GEMINI_API_KEY=<your key>` in `.env`. If `.env` defines `GEMINI_API_KEY` (even empty), any `GEMINI_API_KEY` exported in your shell is ignored.
4. Optional: check the free-tier limits of that project at <https://aistudio.google.com/rate-limit>.

**Model:** `LLM_MODEL` in `.env` sets the initial model. On the agent screen you can switch between the approved free-tier models (`gemini-3.6-flash`, `gemini-3.8-flash`, `gemini-3.5-flash-lite`) without editing `.env` or restarting; the next question uses the selected model and each answer names the model that produced it. There is no automatic fallback: if a model fails (for example 503, 504 or 429), the screen explains the error and you choose whether to retry or switch (DEC-46).

**Run:**
```bash
streamlit run app.py                       # then open "Ask the analysis agent"
python agent.py --check-model              # metadata only: is the configured free-tier model available to the key?
python agent.py --question "How many selection messages concern Card delivery?"
```

**Data use:** on the free tier, Google may use prompts and responses to improve its products, and human reviewers may read them (Gemini API terms, "Unpaid Services"). The agent sends only questions and the project's public BANKING77 results; do not type personal or confidential information. The terms also require Paid Services when offering API clients to users in the EEA, Switzerland or the UK.

**A model that is not saved:** the agent says so, lists the four saved models and asks you to choose. Ask again with the chosen ID in the question, because every question starts a fresh history. Python also rejects scores and predictions of any model you did not name (`MODEL_CHOICE_REQUIRED`).

**Long messages:** the classifier reads at most 256 tokens. A longer message is not classified, on the Route screen or through the agent (`ENQUIRY_TOO_LONG`); enter only the customer's latest request.

### Post-assessment re-test

A separate live run of the revised agent on 2026-12-28: `gemini-3.6-flash`, 8 executions, 11 API requests, 51,929 tokens. **6 of 8 passed.**

| Execution | Question | Result |
|---|---|---|
| P01–P03 | E12: metrics of `encoder_C1` (not saved), three times | 3/3 passed: the agent listed the four saved models and asked the manager to choose |
| P04 | Metrics of `minilm_lr_C10` | passed |
| P05 | Q04 | passed |
| P06 | Q05 | **failed**: Gemini service error 503 |
| P07 | Q10 | passed |
| P08 | Q11 | **failed**: the number check rejected "11" |

Both failures are official results:
- P06 (Q05): the only request returned a Gemini 503 (high demand). There is no retry by design, so no answer was given. This is a service failure and says nothing about the answer the agent would have given.
- P08 (Q11, "Show me that group."): the agent asked for the method, k and group number, as intended, and described no group. It explained that the ID runs from "`0` through `11`" for k = 12. The number check rejects every number that no tool result, setting or question contains; 11 follows from k = 12 but is not stored, so the check rejected it.

The conditions and the agent's fingerprint were fixed beforehand in [run_plan.json](results/post_assessment/run_plan.json) and were not changed after the results. The Stage 7 results (13/20 original, 17/20 corrected) are unchanged. Records: [results](results/post_assessment/agent_results.csv), [traces](results/post_assessment/agent_traces.jsonl), [requests](results/post_assessment/api_requests.csv).

```bash
python post_assessment.py plan       # offline: the executions and planned requests
python post_assessment.py status     # offline: recorded executions (all 8)
python post_assessment.py dry-run    # offline rehearsal with a scripted model
```

**Traces:** each question's trace (calls, arguments, results, answer, token usage, time) is appended to `results/agent_traces/app_traces.jsonl` (git-ignored). Demonstration traces are saved under `results/agent_traces/demonstrations/` and committed: the worked request via the CLI (`worked_request_a2c3cd7a5a2d.json`) and via the app (`worked_request_app_bf75fbc98da1.json`), both with `gemini-3.6-flash` in Stage 6; the worked request recorded in the demonstration video ([`worked_request_video_9d4ec7a87b11.json`](results/agent_traces/demonstrations/worked_request_video_9d4ec7a87b11.json), `gemini-3.5-flash-lite`, 2026-12-15); and genuine 503 failures (`service_failure_503_*.json`). Traces never contain the API key.

**Stage 7 test campaign** (`agent_evaluation.py`; files in `results/agent_evaluation/`): `python agent_evaluation.py prepare` writes `agent_tests.json` (12 questions, reference values, pass conditions, 20-execution plan); `dry-run` runs the whole plan offline with a scripted model; `run --already-used-today N` executes the live campaign (N = requests already used today per the AI Studio dashboard; paced for the free tier: 5 requests/minute, 20 requests/day; an execution starts only if at least 6 of 18 remain, adjustable per session with the logged options `--reserve`, `--daily-budget` (≤ 20) and `--max-executions`; resumable without re-running recorded executions); `status` and `evaluate` work offline (`evaluate` reports four scoring versions — original, with the documented post-campaign-start evaluation correction C1, with C1 and C2, and with C1, C2 and C3 — written side by side to `agent_results_corrected.csv`; see `evaluation_corrections.json`). `compare-manual` (offline) writes the preliminary manual-vs-agent comparison (`preliminary_comparison.csv/.json`). `final-analysis` (offline, read-only) writes the final Stage 7 results (`final_executions.csv`, `final_by_question.csv`, `final_comparison.csv`, `final_analysis.json`). Final evaluation, AT-06 comparison and acceptance checklist: [docs/stage7_final_evaluation.md](docs/stage7_final_evaluation.md). Manual comparison protocol, 2026-12-07 session record and limitations (AT-06): [docs/stage7_manual_comparison.md](docs/stage7_manual_comparison.md).

**Data boundary:** agent tools accept only `fit`, `selection` and `calibration`. Official test data and test-derived results are refused (`INVALID_SPLIT`) before any file is opened; they are shown only on Compare models.

## Course specification (not included in this repository)

The authoritative requirements are in the course PDF `FoDS_Final_Project_A_Agentic_Programming.pdf` (Foundations of Data Science, Final Project Option A). It is course material and is **deliberately not committed** (it is listed in `.gitignore`). Collaborators should download their own copy from the course website / learning platform, or ask the lecturer, and place it at the repository root under that exact filename. [SPEC.md](SPEC.md) restates every requirement with PDF page references.

## Repository layout (current)

```
FoDS_Final_Project_A_Agentic_Programming.pdf   course specification — local only, git-ignored
SPEC.md            requirements with IDs and page references
ROADMAP.md         stage plan with the test-set Freeze Gate
PROJECT_STATUS.md  current state, decisions, verification, next steps
CLAUDE.md          instructions for AI coding sessions
ai_log.md          AI-assisted development log (course requirement)
report.pdf         final written report
requirements.txt   pinned dependencies
.env.example       environment variable names (no credentials)
config.json        fixed input settings (`inputs`) and determined settings (`determined`: Stage 2 `classification`, Stage 3 `calibration`, Stage 4 `clustering`)
data.py            dataset download, integrity checks, duplicate/conflict analysis, exploration, split
models.py          baseline, TF-IDF + LR, frozen MiniLM + LR, stable log-loss, selection rules, temperature scaling, review rule, PCA + clustering
app.py, views/     Streamlit shell and the five screens
app_data.py, app_ui.py, app_charts.py, app_guide.py  data layer and Route inference, design system and components, figures, post-evaluation help texts / legend / mistake filters
tools.py, agent.py, llm_client.py  agent tools + data-access layer, bounded controller + traces, Gemini adapter
prompts/analysis_agent.txt  agent system prompt
results/agent_traces/  agent traces (app_traces.jsonl git-ignored; demonstrations/ committed)
agent_evaluation.py  Stage 7 test set, campaign runner, quota guard, evaluation, corrections C1-C3, final analysis
results/agent_evaluation/  Stage 7 test set, campaign records, corrected results, manual comparison, final analysis
train_evaluate.py  pipeline (`--stage 2`: training + selection; `--stage 3`: calibration + development evaluation; `--stage 4`: clustering + group quality; `--stage freeze/test/verify`: G-FREEZE)
models/            saved Stage 2 models + model_registry.json; route_classifier.json (T + review rule, Stage 3); clustering/ (PCA, 18 runs, registry, Stage 4)
results/selection_scores.csv, results/baseline_selection_score.csv   Stage 2 selection scores
results/metrics.csv, results/predictions.csv, results/calibration.csv  Stage 3 development evaluation
results/clusters.csv, clustering_results.csv, clustering_runs.csv, shuffled_mi.csv, cluster_groups.csv  Stage 4 clustering
results/review_outcomes.csv, bootstrap.csv, bootstrap_resamples.csv, test_mistakes.csv, test_duplicate_audit.csv  G-FREEZE
models/freeze_manifest.json  G-FREEZE manifest; data/processed/test.csv + test_manifest.json  official test subset
data/intents.json  frozen 12 categories and their order
data/processed/    fit/selection/calibration subsets, split manifest and count tables
data/raw_manifest.json  dataset source, licence, checksums (raw files themselves are git-ignored)
results/stage1a/   training-only exploration outputs
docs/              HANDOFF.md (start here), demo.mp4 (three-minute demonstration video) and stage notes (category proposal; Stage 4 clustering evidence; G-FREEZE notes; Stage 7 manual comparison and final evaluation; post-evaluation UI revision)
checks/            pytest checks (environment, data acquisition/exploration, split, Stage 2 models, Stage 3 calibration/evaluation, Stage 4 clustering, G-FREEZE, app, Stage 6 tools and agent, Stage 7 evaluation, UI usability revision)
```


## Deliverables

[Final report (`report.pdf`)](report.pdf) · [3-minute demonstration video](docs/demo.mp4) ([agent trace](results/agent_traces/demonstrations/worked_request_video_9d4ec7a87b11.json)) · [`intents.json`](data/intents.json) · [`config.json`](config.json) · [`metrics.csv`](results/metrics.csv) · [`predictions.csv`](results/predictions.csv) · [`calibration.csv`](results/calibration.csv) (development and official test rows) · [`bootstrap.csv`](results/bootstrap.csv) · [`test_mistakes.csv`](results/test_mistakes.csv) · [`clusters.csv`](results/clusters.csv) · [`clustering_results.csv`](results/clustering_results.csv) · [`shuffled_mi.csv`](results/shuffled_mi.csv) · [`selection_scores.csv`](results/selection_scores.csv) · [saved models](models/) · [`requirements.txt`](requirements.txt) · [`prompts/analysis_agent.txt`](prompts/analysis_agent.txt) · [agent tool definitions (`tools.py`)](tools.py) · [`agent_tests.json`](results/agent_evaluation/agent_tests.json) · [`agent_traces.jsonl`](results/agent_evaluation/agent_traces.jsonl) · [`agent_results.csv`](results/agent_evaluation/agent_results.csv) · [`ai_log.md`](ai_log.md)

## References

- BANKING77 dataset — Casanueva et al., "Efficient Intent Detection with Dual Sentence Encoders" (2020), PolyAI.
- `all-MiniLM-L6-v2` model card — Sentence Transformers / Hugging Face.
- scikit-learn documentation: probability calibration; clustering.
