# Intelligent Enquiry Routing

A Python/Streamlit application that classifies banking customer enquiries into 12 categories, flags uncertain predictions for human review, groups similar messages for exploration, and lets a support manager query results through a bounded, tool-using LLM analysis agent.

Final project for **Foundations of Data Science — Final Project, Option A ("Customer-Enquiry Routing App")**.

> **Status (2026-11-25):** Stages 0, 1 and 2 and the pre-Stage-3 cleanup (overwrite protection, DEC-34) are complete, independently reviewed, approved and committed (latest commit `76e0547`). **Stage 3 (calibration and evaluation) is next and has not started.** The three classifiers are trained on the fit subset, and C and the Route classifier were chosen on the selection subset. No calibration, clustering, test evaluation, application screens or LLM agent exist yet. See [PROJECT_STATUS.md](PROJECT_STATUS.md) and [docs/HANDOFF.md](docs/HANDOFF.md).

## Implemented vs planned

| Implemented and tested | Planned (not implemented) |
|---|---|
| Reproducible, checksum-verified BANKING77 download (`data.py download` / `verify`) | Temperature scaling, review threshold, evaluation outputs (Stage 3) |
| Training-only exploration (`data.py explore`, `results/stage1a/`) | PCA + K-means / Gaussian-mixture clustering (Stage 4) |
| Frozen 12 categories (`data/intents.json`) and `config.json` inputs | Frozen official test evaluation (G-FREEZE) |
| Duplicate/conflict handling and the grouped stratified 70/15/15 split (`data.py prepare`, `data/processed/`) | Streamlit app with five screens (Stage 5) |
| Stage 2 classifiers (`models.py`, `train_evaluate.py --stage 2`): frequency baseline, TF-IDF + LR, frozen MiniLM + LR; six selection scores; saved models in `models/` | LLM analysis agent (Stage 6); agent tests, report, video (Stages 7–8) |
| Overwrite protection for canonical Stage 2 artifacts once later decisions exist or after G-FREEZE (DEC-34) | |
| 109 automated checks (`checks/`) | |

## Purpose

A bank's customer-support manager pastes an enquiry and gets:
- calibrated probabilities for 12 supported categories (e.g. `card_arrival`, shown as "Card delivery"),
- a suggested category and either **automatic route** or **needs human review**, based on a confidence threshold chosen from held-out calibration data,
- tools to inspect data, compare models, browse message groups and ask an analysis agent questions answered from saved results with traceable evidence.

## Planned application screens (not yet implemented)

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

### Training (Stage 2 implemented)

```bash
python train_evaluate.py --config config.json --stage 2   # Stage 2 only: classifiers + selection
python train_evaluate.py --config config.json             # every implemented stage (currently Stage 2 only)
python -m pytest checks
```

Stage 2 reads only `data/processed/fit.csv` and `selection.csv`. It writes `models/` (baseline, retained TF-IDF and MiniLM models, `model_registry.json`), `results/selection_scores.csv` and `results/baseline_selection_score.csv`, and fills `config.json` `determined.classification`. The first run downloads the pinned encoder (about 90 MB) into the Hugging Face cache. On the reference machine a run takes about 5 s and reproduces the saved files byte-identically. Once later-stage decisions exist in `config.json` `determined` (or after G-FREEZE), writing the canonical `models/`, `results/` or `config.json` is refused. Reproducibility runs must then use separate output directories without updating the config: `python -c "import train_evaluate as T; T.run_stage2('config.json', models_dir='/tmp/s2/models', results_dir='/tmp/s2/results', update_config=False)"`.

**Stage 2 results (selection subset, n = 230; mean log-loss, natural log):** baseline 2.4621. TF-IDF: C=0.1 1.9972, C=1 0.8943, **C=10 0.4117**. MiniLM: C=0.1 1.3384, C=1 0.4734, **C=10 0.2308**. **Route classifier: MiniLM + LR, C = 10.** Full-precision values: [results/selection_scores.csv](results/selection_scores.csv).

### Planned (later stages)

```bash
streamlit run app.py                            # Stage 5+
```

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
config.json        fixed input settings (`inputs`) and determined settings (`determined`; Stage 2 classification filled)
data.py            dataset download, integrity checks, duplicate/conflict analysis, exploration, split
models.py          baseline, TF-IDF + LR, frozen MiniLM + LR, stable log-loss, selection rules
train_evaluate.py  training pipeline (`--stage 2`: fit-only training, selection, saving)
models/            saved Stage 2 models + model_registry.json
results/selection_scores.csv, results/baseline_selection_score.csv   Stage 2 selection scores
data/intents.json  frozen 12 categories and their order
data/processed/    fit/selection/calibration subsets, split manifest and count tables
data/raw_manifest.json  dataset source, licence, checksums (raw files themselves are git-ignored)
results/stage1a/   training-only exploration outputs
docs/              HANDOFF.md (start here) and stage notes (category proposal)
checks/            pytest checks (environment, data acquisition/exploration, split, Stage 2 models)
```

Planned directories (created when needed): `prompts/`.

## Deliverables (to be linked here as they are produced)

`report.pdf` · 3-minute demonstration video · [`intents.json`](data/intents.json) · [`config.json`](config.json) · `metrics.csv` · `predictions.csv` · `calibration.csv` · `clusters.csv` · `clustering_results.csv` · `prompts/analysis_agent.txt` · `agent_tests.json` · `agent_traces.jsonl` · `agent_results.csv` · [`ai_log.md`](ai_log.md)

## References

- BANKING77 dataset — Casanueva et al., "Efficient Intent Detection with Dual Sentence Encoders" (2020), PolyAI.
- `all-MiniLM-L6-v2` model card — Sentence Transformers / Hugging Face.
- scikit-learn documentation: probability calibration; clustering.
