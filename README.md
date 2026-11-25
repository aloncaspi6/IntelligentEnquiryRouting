# Intelligent Enquiry Routing

A Python/Streamlit application that classifies banking customer enquiries into 12 categories, flags uncertain predictions for human review, groups similar messages for exploration, and lets a support manager query results through a bounded, tool-using LLM analysis agent.

Final project for **Foundations of Data Science — Final Project, Option A ("Customer-Enquiry Routing App")**.

> **Status: Stage 0 (setup and planning) complete. No application features are implemented yet.** Nothing below marked *planned* works yet. See [PROJECT_STATUS.md](PROJECT_STATUS.md).

## Purpose

A bank's customer-support manager pastes an enquiry and gets:
- calibrated probabilities for 12 supported categories (e.g. `card_arrival`, shown as "Card delivery"),
- a suggested category and either **automatic route** or **needs human review**, based on a confidence threshold chosen from held-out calibration data,
- tools to inspect data, compare models, browse message groups and ask an analysis agent questions answered from saved results with traceable evidence.

## Planned features (not yet implemented)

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
| Encoder | `sentence-transformers/all-MiniLM-L6-v2`, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` (observed 2026-11-25; to be pinned in `config.json` in Stage 2) |
| LLM provider | Not chosen yet (Stage 6) |

All versions are pinned in [requirements.txt](requirements.txt).

## Installation

```bash
git clone <repository-url>
cd IntelligentEnquiryRouting
python3.11 -m venv .venv            # use a Python 3.11 interpreter explicitly
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env                # fill in LLM settings later (Stage 6); never commit .env
python -m pytest checks             # currently: environment checks only
```

On first use of the encoder, Sentence Transformers downloads the MiniLM model (~90 MB) from the Hugging Face Hub into the user cache.

### Planned run commands (available from later stages)

```bash
python train_evaluate.py --config config.json   # Stage 2+: train, select, calibrate, cluster, evaluate
python -m pytest checks
streamlit run app.py                            # Stage 5+
```

## Data

The project will use the **BANKING77** dataset (PolyAI): `train.csv` and `test.csv` from the `banking_data` folder of the PolyAI `task-specific-datasets` repository. The data is **not downloaded yet** (Stage 1). Exact download instructions, paths and attribution will be added in Stage 1.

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
checks/            pytest checks (Stage 0: environment)
```

Planned directories (created when needed): `data/`, `models/`, `results/`, `prompts/`, `docs/`.

## Deliverables (to be linked here as they are produced)

`report.pdf` · 3-minute demonstration video · `intents.json` · `config.json` · `metrics.csv` · `predictions.csv` · `calibration.csv` · `clusters.csv` · `clustering_results.csv` · `prompts/analysis_agent.txt` · `agent_tests.json` · `agent_traces.jsonl` · `agent_results.csv` · [`ai_log.md`](ai_log.md)

## References

- BANKING77 dataset — Casanueva et al., "Efficient Intent Detection with Dual Sentence Encoders" (2020), PolyAI.
- `all-MiniLM-L6-v2` model card — Sentence Transformers / Hugging Face.
- scikit-learn documentation: probability calibration; clustering.
