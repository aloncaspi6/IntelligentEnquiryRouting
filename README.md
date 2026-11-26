# Intelligent Enquiry Routing

A Python/Streamlit application that classifies banking customer enquiries into 12 categories, flags uncertain predictions for human review, groups similar messages for exploration, and lets a support manager query results through a bounded, tool-using LLM analysis agent.

Final project for **Foundations of Data Science — Final Project, Option A ("Customer-Enquiry Routing App")**.

> **Status (2026-11-26):** Stages 0–4 and G-FREEZE are complete, approved and committed (latest commit `45c3744`). **Stage 5 — the Streamlit application with four statistical screens — is implemented and approved by the student (not yet committed).** The three classifiers are trained on the fit subset; C and the Route classifier were chosen on selection; T and the review threshold were fitted on calibration; the message groups are fitted on the fit subset only. **The LLM analysis agent does not exist yet** (screen 5 is a placeholder; Stages 6–8 have not started). See [PROJECT_STATUS.md](PROJECT_STATUS.md) and [docs/HANDOFF.md](docs/HANDOFF.md).

## Implemented vs planned

| Implemented and tested | Planned (not implemented) |
|---|---|
| Reproducible, checksum-verified BANKING77 download (`data.py download` / `verify`) | |
| Training-only exploration (`data.py explore`, `results/stage1a/`) | Screen 5: LLM analysis agent (Stage 6) |
| Frozen 12 categories (`data/intents.json`) and `config.json` inputs | LLM analysis agent (Stage 6); agent tests, report, video (Stages 7–8) |
| Duplicate/conflict handling and the grouped stratified 70/15/15 split (`data.py prepare`, `data/processed/`) | |
| Stage 2 classifiers (`models.py`, `train_evaluate.py --stage 2`): frequency baseline, TF-IDF + LR, frozen MiniLM + LR; six selection scores; saved models in `models/` | |
| Stage 3 (`train_evaluate.py --stage 3`, approved and committed): temperature scaling on calibration, review threshold, `metrics.csv` / `predictions.csv` / `calibration.csv` for fit/selection/calibration; paired-bootstrap and test-mistake functions (tested on synthetic data, not yet run on test) | |
| Stage 4 (`train_evaluate.py --stage 4`, approved in principle): one shared PCA (20 dims) on fit embeddings; K-means and diagonal Gaussian mixture for k = 6/12/18 × seeds 0/1/2; representatives; ARI stability, entropy/mutual information, 100-shuffle test; default K-means k = 12 | |
| G-FREEZE (`--stage freeze` / `test` / `verify`, approved in principle): hash-verified freeze record and manifest; official test subset (480) with duplicate audit; test rows for all four models; frozen review rule on test; paired bootstrap; ten test mistakes; reproducibility verification | |
| Overwrite protection for canonical artifacts once later decisions exist or after G-FREEZE (DEC-34, DEC-35, DEC-36, DEC-38) | |
| Streamlit application (`streamlit run app.py`, approved): Data overview, Route an enquiry, Explore request groups, Compare models — from saved files only | |
| 252 automated checks (`checks/`) | |

## Purpose

A bank's customer-support manager pastes an enquiry and gets:
- calibrated probabilities for 12 supported categories (e.g. `card_arrival`, shown as "Card delivery"),
- a suggested category and either **automatic route** or **needs human review**, based on a confidence threshold chosen from held-out calibration data,
- tools to inspect data, compare models, browse message groups and ask an analysis agent questions answered from saved results with traceable evidence.

## Application screens (Stage 5; screen 5 planned)

| Screen | What it will do |
|---|---|
| 1. Data overview | Subset/category selection, counts, text-length distribution, source messages with IDs |
| 2. Route an enquiry | 12 calibrated probabilities, top three, suggested category, review status, model ID, CSV export |
| 3. Explore request groups | K-means / Gaussian-mixture groups (k = 6, 12, 18), representative messages, stability and mutual-information quality panel |
| 4. Compare models | Baseline vs TF-IDF vs MiniLM-encoder vs calibrated Route classifier; scores, confusion matrix, mistakes, reliability, review-rule outcomes, paired bootstrap |
| 5. Ask the analysis agent | LLM requests five validated Python tools; answer with source IDs and an expandable call trace |

## Planned architecture

```
train_evaluate.py ──► data.py / models.py ──► models/, results/, config.json, data/intents.json
       (offline training, selection, calibration, clustering, frozen test evaluation)

app.py (Streamlit) ──loads saved artifacts──► screens 1–4
        └─ screen 5 ──► agent.py (bounded controller) ──► llm_client.py (provider adapter)
                                 └──► tools.py (schemas, registry, validation) ──► saved results
checks/  (pytest: splits, leakage, probabilities, scores, tool validation, agent limits)
```

| Module | Responsibility |
|---|---|
| `app.py` | Five screens, controls, plots, source views, CSV downloads |
| `data.py` / `models.py` | Development subsets, representations, classifiers, temperature scaling, clustering |
| `train_evaluate.py` | Comparisons and frozen test evaluation; saves models/results |
| `tools.py` | Agent tool functions, schemas, registry, validation, JSON results |
| `agent.py` / `llm_client.py` | Bounded agent loop, provider adapter, trace saving |
| `checks/` | Automated checks |

Methods (from the specification): category-frequency baseline; TF-IDF (unigrams + bigrams) + multinomial logistic regression; frozen `sentence-transformers/all-MiniLM-L6-v2` embeddings + logistic regression; C ∈ {0.1, 1, 10} chosen by selection log-loss; temperature scaling on a calibration subset; review threshold from {0.5,…,0.9}; PCA(20) + K-means / diagonal GMM clustering. Full requirements: [SPEC.md](SPEC.md). Stage plan: [ROADMAP.md](ROADMAP.md).

## Development environment

| Item | Version |
|---|---|
| OS / hardware | macOS, Apple M2 (arm64), 16 GB RAM |
| Python | 3.11.5 (project virtual environment `.venv`) |
| Key packages | numpy 2.4.6 · pandas 3.1.1 · scipy 1.17.1 · scikit-learn 1.9.1 · sentence-transformers 6.3.0 · transformers 5.24.1 · torch 2.15.0 · streamlit 1.67.0 · plotly 7.2.0 · joblib 1.6.0 · python-dotenv 1.2.4 · pytest 9.2.0 |
| Encoder | `sentence-transformers/all-MiniLM-L6-v2`, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` (pinned in `config.json` `inputs.classifiers`; run on CPU with frozen weights; weights downloaded on first use, not committed) |
| LLM provider | Not chosen yet (Stage 6) |

All versions are pinned in [requirements.txt](requirements.txt).

## Installation and reproduction

Requirements: **Python 3.11.x** (the pins were resolved and verified with 3.11.5), git, and internet access for the dataset and, from Stage 2, the encoder download. Use a virtual environment; the recommended location is `<repo>/.venv`, which `.vscode/settings.json` points to.

> Verified end to end on macOS (Apple Silicon). The Linux and Windows commands below are the standard equivalents but have **not** been run on those platforms yet.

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
python -m pytest checks
```

Notes:
- **Private repository:** collaborators need access first (owner: GitHub → Settings → Collaborators → Add people).
- **Course PDF:** not in the repository (see "Course specification" below).
- **macOS python.org installers:** HTTPS downloads use the pinned `certifi` CA bundle, so running "Install Certificates.command" is not needed for `data.py`.
- **Linux torch wheels:** on Linux, `pip` may install a large CUDA-enabled `torch` build. It works on CPU-only machines too.
- **`.env`:** copy `.env.example` to `.env` only when the LLM agent is implemented (Stage 6); never commit `.env`.
- **VS Code:** "Python: Select Interpreter" → `.venv`. This is recommended, not required by the checks.

### Training and evaluation (Stages 2–4 and G-FREEZE implemented)

All decisions are now frozen (G-FREEZE), so the canonical pipeline no longer trains anything:

```bash
python train_evaluate.py --config config.json                 # after G-FREEZE: verify the freeze, reproduce the official test
                                                              # evaluation and rerun Stages 3-4 in temporary folders (DEC-24); writes nothing
python train_evaluate.py --config config.json --stage verify  # the same verification, explicitly
python train_evaluate.py --config config.json --stage test    # frozen official test evaluation: written once, later runs must reproduce it
python -m pytest checks
```

Before the freeze, the stages were run as `--stage 2`, `--stage 3` and `--stage 4`, then `--stage freeze` and `--stage test`. After the freeze, canonical Stage 2–4 runs, a second freeze and any rewrite of the test results are refused. Reproducibility runs use separate output folders (`update_config=False`).

**G-FREEZE (approved in principle).** `--stage freeze` verified every decision and wrote `config.json` `determined.freeze`: a hash of `inputs` + `determined` without `freeze`, and of [models/freeze_manifest.json](models/freeze_manifest.json). The manifest lists the hashes of 45 frozen files and the development blocks of the result files. `--stage test` verifies the freeze before opening any test message. It filters the official test file to the 12 categories (480 messages, 40 per category), audits duplicates (report-only: 3 test messages duplicate development messages), and evaluates the four frozen models without refitting anything.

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

**Stage 3 results (approved; development subsets only, no test data):** T = **0.7652** (calibration log-loss 0.2901 → 0.2668). Route model ID `route_minilm_lr_C10_T0.7652`. **Review threshold t = 0.7**: on calibration, 211 of 229 enquiries auto-routed, 8 of them wrong (coverage 92.1 %, error 3.8 %). Accuracy is unchanged by scaling (fit 0.987, selection 0.930, calibration 0.926). The ≤ 5 % criterion is an observed in-sample calibration result on 229 messages (8 errors); it does not guarantee a population or future/test error below 5 % (p.9). Calibration results are in-sample for T and t; an independent check comes only from the official test set at the G-FREEZE gate. Details: [PROJECT_STATUS.md](PROJECT_STATUS.md).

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
| Ask the analysis agent | Placeholder only (Stage 6 not started) |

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

The raw files are kept byte-for-byte unchanged. Source, licence, attribution, sizes and checksums are recorded in [`data/raw_manifest.json`](data/raw_manifest.json).

**Attribution and licence:** BANKING77 by PolyAI — I. Casanueva, T. Temčinas, D. Gerz, M. Henderson, I. Vulić, "Efficient Intent Detection with Dual Sentence Encoders", *Proceedings of the 2nd Workshop on NLP for ConvAI*, 2020. Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

**Frozen categories** ([data/intents.json](data/intents.json), approved 2026-11-25; selection rationale in [docs/stage1a_category_proposal.md](docs/stage1a_category_proposal.md)): Card delivery (`card_arrival`), Card delivery time, Card activation, Link card to app, Card not working, Declined card payment, Unrecognised card payment, Compromised card, Lost or stolen card, PIN blocked, Change PIN, Card expiring / replacement.

**Development split** (seed 42, grouped by normalised duplicates, stratified by category): fit 1,071 · selection 230 · calibration 229 (total 1,530). Per-category counts: [data/processed/split_counts.csv](data/processed/split_counts.csv). The official test file is not prepared until the G-FREEZE gate.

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
requirements.txt   pinned dependencies
.env.example       environment variable names (no credentials)
config.json        fixed input settings (`inputs`) and determined settings (`determined`: Stage 2 `classification`, Stage 3 `calibration`, Stage 4 `clustering`)
data.py            dataset download, integrity checks, duplicate/conflict analysis, exploration, split
models.py          baseline, TF-IDF + LR, frozen MiniLM + LR, stable log-loss, selection rules, temperature scaling, review rule, PCA + clustering
app.py, app_data.py, app_charts.py  Streamlit app (UI), data layer and Route inference, figures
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
docs/              HANDOFF.md (start here) and stage notes (category proposal; Stage 4 clustering evidence)
checks/            pytest checks (environment, data acquisition/exploration, split, Stage 2 models, Stage 3 calibration/evaluation, Stage 4 clustering)
```

Planned directories (created when needed): `prompts/`.

## Deliverables (to be linked here as they are produced)

`report.pdf` · 3-minute demonstration video · [`intents.json`](data/intents.json) · [`config.json`](config.json) · [`metrics.csv`](results/metrics.csv) · [`predictions.csv`](results/predictions.csv) · [`calibration.csv`](results/calibration.csv) (development and official test rows) · [`bootstrap.csv`](results/bootstrap.csv) · [`test_mistakes.csv`](results/test_mistakes.csv) · [`clusters.csv`](results/clusters.csv) · [`clustering_results.csv`](results/clustering_results.csv) · [`shuffled_mi.csv`](results/shuffled_mi.csv) · `prompts/analysis_agent.txt` · `agent_tests.json` · `agent_traces.jsonl` · `agent_results.csv` · [`ai_log.md`](ai_log.md)

## References

- BANKING77 dataset — Casanueva et al., "Efficient Intent Detection with Dual Sentence Encoders" (2020), PolyAI.
- `all-MiniLM-L6-v2` model card — Sentence Transformers / Hugging Face.
- scikit-learn documentation: probability calibration; clustering.
