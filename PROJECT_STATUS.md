# PROJECT_STATUS.md

_Last updated: 2026-11-26 (end of the Stage 5 session; Stage 5 approved by the student; not committed)_

## Current stage
- **Completed, reviewed, approved, committed and pushed:** Stage 0, Stage 1 (1A + 1B), the pre-Stage-2 test cleanup, Stage 2 (classification models), and the pre-Stage-3 cleanup (stage-independent temperature checks; overwrite protection DEC-34).
- Stage 2 and the pre-Stage-3 cleanup were independently reviewed by ChatGPT through the GitHub repository before the student approved them (see the review record below).
- **Stage 3 — Calibration and Evaluation (development subsets): completed:** implemented 2026-11-26, approved together with the five DEC-35(k) design choices and the serialization fix, final audit done, then independently reviewed, approved, committed and pushed by the student (commit `493c912`).
- **Stage 4 — Clustering: completed** — approved (all design decisions), final audit done, committed and pushed by the student (commit `9845393`).
- **G-FREEZE — completed:** approved by the student (DEC-38, DEC-39, the new result files, message text in `test_mistakes.csv`), committed and pushed (commit `45c3744`, "G").
- **Stage 5 — Statistical web application: implemented 2026-11-26 on the student's explicit approval; redesigned UI and implementation APPROVED by the student (2026-11-26); NOT committed (the student commits manually).** Four statistical screens plus an agent placeholder; presentation redesigned on the student's request (same stage, no scientific change).
- **Stages 6–8: NOT started.** Stage 6 needs explicit approval and must enforce DEC-39.
- Not yet done:
  - no application UI
  - no LLM agent

## Repository status
- Remote: `origin` = `https://github.com/aloncaspi6/IntelligentEnquiryRouting.git` (private).
- Branch `main`: latest commit HEAD = `45c3744230fbab5ee55c6598ee19c248c7b5a588` ("G"), identical to `origin/main` (checked after `git fetch` at the start of Stage 5). The working tree was clean before Stage 5.
- History (all commits and pushes made by the student):

  | Commit | Message | Content |
  |---|---|---|
  | `2732133` | first | Stage 0 |
  | `a1a2c03` | - | Stage 1 (1A + 1B) |
  | `cd7a48c` | -- | pre-Stage-2 test cleanup |
  | `79f753a` | --- | first session handoff documentation |
  | `3e01aa4` | stage 2 | Stage 2: classifiers, selection, saved models |
  | `76e0547` | stage 2 fix | pre-Stage-3 cleanup: temperature checks, DEC-34 overwrite protection |
  | `577f087` | stage 2 done | Stage 2 session-handoff documentation |
  | `493c912` | stage 3 | Stage 3: calibration, review rule, development evaluation, final audit |
  | `9845393` | stage 4 | Stage 4: PCA, clustering, group quality, default, final audit |
  | `45c3744` | G | G-FREEZE: freeze, official test evaluation, clarifications |

- **Stage 5 changes are uncommitted** (only new files; list under "Stage 5 files"). G-FREEZE is committed in `45c3744`.
- **Git rule:** the student performs all staging, commits and pushes manually. AI sessions must not run `git add`, `commit` or `push`.

## Review and approval record
| Work | Built by | Reviewed / approved |
|---|---|---|
| Stage 0: environment, SPEC/ROADMAP/docs | Claude Code | Student approved; student corrections recorded (ai_log #2) |
| Stage 1A: download, training-only exploration, category proposal | Claude Code | Student approved; selected the recommended set without substitutions |
| Stage 1B: frozen categories, config, grouped stratified split | Claude Code | Student approved |
| Pre-Stage-2 test cleanup | Claude Code, from the student's correction list (ai_log #6) | Student approved |
| Stage 2: classifiers and selection | Claude Code (ai_log #7, #8) | **Approved by the student** after an independent ChatGPT review of the GitHub repository. Committed `3e01aa4`, pushed |
| Pre-Stage-3 cleanup (temperature checks, overwrite protection) | Claude Code, from the student's two-item list, itself a result of the review (ai_log #9) | **Approved by the student** after an independent ChatGPT review. Committed `76e0547`, pushed |
| Stage 3: temperature scaling, review rule, development evaluation | Claude Code (ai_log #10, #11) | Started on the student's explicit approval; results, the five design choices and the serialization fix approved; final audit done; **independently reviewed, approved, committed (`493c912`) and pushed** |
| Stage 4: PCA, 18 clustering runs, group quality, default | Claude Code (ai_log #12, #13) | Started on the student's explicit approval; approved (all design decisions); final audit (ai_log #14); **committed (`9845393`) and pushed** |
\1 Started on the student's explicit approval; approved; **committed (`45c3744`) and pushed** |\n| Stage 5: Streamlit application | Claude Code (ai_log #17, #18, #19) | Started on the student's explicit approval (2026-11-26, with the AMB-06/AMB-07 resolutions); redesigned on the student's request; **approved by the student (2026-11-26); not committed** |\n| Independent review of Stages 0, 1A, 1B, the pre-Stage-2 cleanup, Stage 2 and the pre-Stage-3 cleanup | ChatGPT, via the GitHub repository (arranged by the student) | Reported by the student: the review included checking all 1,530 development messages against the original BANKING77 `train.csv`, and the work was approved. For Stage 2 it led to the two pre-Stage-3 cleanup items, and later to the deferred G-FREEZE fixture finding (Known issues). The review's prompts and full findings are not stored in this repository; only the student-reported outcomes above are recorded. |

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

- **Stage 2 (2026-11-25; approved):**
  - `models.py`: frequency baseline, TF-IDF + LR, frozen MiniLM + LR, stable log-loss, DEC-07 selection rules, model IDs
  - `train_evaluate.py --config config.json --stage 2`: fit-only training, selection scoring, persistence, reload-parity self-check, `config.json` `determined.classification`
  - artifacts in `models/` and `results/`; `checks/test_models.py` (26 checks)
  - DEC-08 approved; DEC-22 verified against scikit-learn 1.9.1; DEC-32/33 added

- **Stage 3 (2026-11-26; approved in principle):**
  - `models.py`: stable temperature softmax / log-softmax; `fit_temperature` (DEC-10, with convergence, finiteness, boundary, loss and grid checks); review-rule functions (DEC-11); Route model ID
  - `train_evaluate.py --stage 3`: evaluation functions (`classification_scores` DEC-09, `reliability_bins`, `paired_bootstrap`, `misclassified_examples`) and the Stage 3 pipeline; overwrite rules (DEC-35(g)); `--stage all` now runs Stage 3 (and skips the protected Stage 2 with a message)
  - outputs: `results/metrics.csv`, `results/predictions.csv`, `results/calibration.csv`, `models/route_classifier.json`, `config.json` `determined.calibration`
  - `checks/test_calibration.py` (45 checks) and one check added to `checks/test_models.py`
  - also fixed: a latent Stage 2 pickle-determinism defect found during verification (DEC-35(i), ai_log #11); canonical Stage 2 files unchanged

- **Stage 4 (2026-11-26; approved in principle):**
  - `models.py`: shared PCA, K-means, diagonal Gaussian mixture (DEC-36 settings, single-threaded), assignments, representatives
  - `train_evaluate.py --stage 4`: ARI, entropy, MI, label-shuffle test, Stage 4 pipeline and guards; `--stage all` now runs Stage 3 and Stage 4 after the protected Stage 2
  - outputs: `models/clustering/` (PCA, 18 runs, registry), five CSVs in `results/`, `config.json` `determined.clustering`
  - `checks/test_clustering.py` (21 checks); report evidence in `docs/stage4_clustering_notes.md`

## Stage 5 — Statistical web application (2026-11-26; approved by the student; not committed)
**Launch:** `streamlit run app.py` (from the repository root, with the project environment active), then open http://localhost:8501. The first Route request loads the pinned MiniLM encoder (cached by Hugging Face after the first download).

**Architecture (no new dependencies):**
- `app.py`: the application shell. It applies the theme, defines grouped `st.navigation` pages (Operations: Route an enquiry (default, served at `/`), Data overview; Analytics: Compare models, Explore request groups; Assistant: agent placeholder) and the sidebar status panel (frozen-state check, model, T, rule, plus a "Model details" expander). Page deep links: `/overview`, `/compare`, `/groups`, `/agent`. The `?enquiry=` text deep link was removed (DEC-40 f).
- `views/route.py`, `views/overview.py`, `views/groups.py`, `views/compare.py`, `views/agent.py`: one file per screen.
- `app_ui.py`: design tokens, CSS, presentation components (page header, KPI tiles, callouts, decision card, ranked list, message cards, tables, downloads, full-text reader) and cached loaders.
- `app_data.py`: pure data layer (no Streamlit). It loads saved artifacts and builds every table. `RouteService` loads the saved MiniLM LR (hash-checked), T and rule and runs inference through `models.temperature_softmax` and `models.apply_review_rule`. `load_dev_subset` refuses `test` before opening a file.
- `app_charts.py`: Plotly figures in one restrained palette. `.streamlit/config.toml` holds the theme; `assets/logo.svg` and `assets/mark.svg` hold an original wordmark.

**Presentation redesign (2026-11-26, same stage, on the student's request; presentation only):**
- **References:**
  - Readable: the Stripe Apps design guidelines (neutral base, brand colour confined to one accent, header-then-content layout) and IBM Carbon data-visualisation guidance (highest-contrast data at top left, consistent series colours, alert-colour semantics, no gradients on data).
  - Not readable by the fetch tool, so no lessons are attributed to them: Revolut (HTTP 403), Wise, Visa and American Express (empty shells or redirects). Mastercard, Chase and Capital One were not studied.
  - No logos or proprietary assets were used.
- **Design system:**
  - Colour: warm off-white canvas (#F6F5F1), white surfaces, hairline borders (#E2E0D8), ink text (#1B2533), navy primary (#12294A) and one brass accent (#A8782F). The sidebar is dark navy (#0E1A2B) with a brass active marker.
  - Semantic colours: success, warning, danger and info, each with a text colour and a tint. Status is always written as text as well.
  - Type, space and icons: system font stack, 24 px page titles, 11 px uppercase eyebrows, tabular numbers, 6 px radius, Material icons in navigation and buttons, no emojis, no gradients.
  - Streamlit chrome: header and decoration hidden; `toolbarMode = "minimal"`, so the Deploy menu is not shown.
- **Per screen:**
  - Route: prominent input with an explicit Route button and example buttons that only fill the box. A decision card states "Automatic route" or "Needs human review" and shows the category name, its ID, confidence as a percentage, the runner-up and a threshold meter. The top three are a readable ranked list (fixes the earlier clipping). There is a percentage probability chart with the threshold marked; IDs and full precision stay in the expandable table and the CSV.
  - Data overview: KPI row, category mix, length histogram, readable message table with a full-text reader. Duplicates and exclusions sit in an expander.
  - Groups: the "Explore groups" and "Group quality · statistics" tabs are separate. KPIs, a sizes chart with the selected group highlighted, a composition bar and representative-message cards. The full-scale and zoomed shuffled-MI charts are both kept.
  - Compare: headline table of all four models on the selected subset (best value bold, selected row marked); restyled confusion matrix (diagonal navy, errors brass, zeros as dots); selection curves by C; reliability, coverage–error and bootstrap charts. Every statistic and download from the first version is kept.
  - Agent: a consistent placeholder with no functionality.
- **Tables:** readable names and values come first, with technical IDs in the last columns. Short tables are sized to their rows. CSV downloads keep all columns.
- **Not changed:** data, splits, models, coefficients, T, threshold, clustering, predictions, metrics, bootstrap and `config.json`. Nothing is retrained or recomputed.

**Requirement coverage:**

| Requirement | Where | Status |
|---|---|---|
| GEN-05/06/07, MOD-08, CQ-09, SW-13 | `app.py` loads saved artifacts only (cached); nothing is trained, refitted, recalibrated or re-evaluated | Met (walkthrough test: no fit / stage / temperature call; all hashes unchanged) |
| SCR-1, DATA-02, DATA-19, DATA-20, AMB-06, AMB-07 | Data overview: subset (fit / selection / calibration / all development) and category selectors; counts table and chart; character and word summaries; character histogram; source messages with `source_id`; duplicate/exclusion expander; CSV downloads | Met; official test is not offered or opened |
| SCR-2, MOD-09, MOD-10, MOD-11, RULE-07, RULE-08, RULE-09, CAL-04, GEN-03, GEN-04, SW-04 | Route an enquiry: saved MiniLM LR C = 10 + saved T + saved rule (read from `models/route_classifier.json` / config); suggested category, confidence, status (text + icon), top three, all 12 probabilities (chart + table), model ID, T, rule; CSV export with the text; empty input message; review-every-enquiry supported | Met |
| SCR-3, CLU-08, CLU-09, CLU-10, CLU-11, CQ-07, CQ-08 | Explore request groups: method / k / group selectors on saved seed-0 runs (default K-means k = 12); group list and sizes; counts; saved representatives with text and IDs; empty / small groups; Group quality table (six rows); 100-value shuffled histogram with observed MI; explanations; downloads | Met |
| SCR-4, MOD-03, MOD-04, EVAL-05, EVAL-06, EVAL-08 | Compare models A: four models × four subsets; n, accuracy, macro-F1, log-loss; 12-row table; 12 × 12 confusion (rows recorded, columns predicted, readable names); ≤ 10 mistakes with text; downloads | Met |
| MOD-05 | B: six selection rows, retained C and Route marked, saved method / C / T / rule; statement that test was not used | Met |
| MOD-06, CAL-05, REL-04, REL-05, REV-02..06, RULE-10 | C: always the chosen classifier; original vs adjusted reliability curves with the equality line; 10 bins each (undefined kept); both log-losses; T; five thresholds for the subset; coverage–error plot with the saved threshold marked; calibration evidence table; saved-rule outcome for the subset and the official test; review-every-enquiry text; test outcomes labelled diagnostic | Met |
| MOD-07, BOOT-05 | D: fixed saved official-test bootstrap (IDs, C, n, both losses, Δ, interval, 1,000, seed 42, sign convention, direction, zero marked, download); independent of the selectors | Met |
| SW-06 | Displayed tables are the exact DataFrames exported; checked with export round-trips and AppTest | Met |
| SCR-5 | Placeholder "Ask the analysis agent — coming soon" with no agent code; DEC-39 stated | **Not met by design** (Stage 6) |

**Verification (what was actually done):**
1. **Student review and manual testing:** Manual checks actually performed (as reported by the student): before the redesign, the student tested the Route screen by hand, and automatic routing and human review both worked. The student then inspected the redesigned website themselves before approving; the details of that inspection were not reported, so no further manual results are recorded. Outcome: the student approved the redesigned UI and the Stage 5 implementation (2026-11-26: "The student approves the redesigned UI and Stage 5 implementation.").
2. **Automated interaction tests (Streamlit AppTest):** every page renders with no exception (navigation via `switch_page`). The main interactions are exercised. Displayed tables equal the data-layer tables that the downloads export. The Route decision card is checked for both outcomes. AppTest does not run JavaScript or draw charts.
3. **Real headless server:** `/_stcore/health` → `ok`; `/`, `/overview`, `/compare`, `/groups` and `/agent` → HTTP 200. A fresh server log shows no error.
4. **Browser looks during the redesign:** a few headless-Chrome captures were inspected while building. They caught an invisible primary-button label and the fact that the default page is served only at `/`; both were fixed. At the student's request, automated screenshot work stopped. The pre-redesign screenshots were deleted on the student's instruction, and no new screenshots were captured.

**Checks:** `checks/test_app.py` has 57 checks, adapted to the redesign:
- page navigation by file
- decision-card assertions
- tables located by their columns, not their position
- an explicit-Route test covering URL text, typing, the example button and both outcomes
- page-path declarations
- the module scan for training or writing calls, extended to `app_ui.py` and `views/*.py`

Earlier mutation checks (Route ignoring T; a hidden refit in a loader; typing that auto-routes) each made tests fail. The guarantees they protect are unchanged.
- Full suite **259 passed**; `pip check` clean; `git diff --check` clean; `verify_freeze` passes; **all 60 preflight artifacts byte-identical** (data, raw files, models, results, config).

**Known limitations:**
- Charts and visual layout are not verified by automated tests; they were accepted through the student's own inspection.
- Responsive layout was not systematically tested across viewport sizes. Very narrow windows stack the columns (Streamlit default).
- The styling relies on Streamlit's internal `data-testid` CSS hooks, which may change with a future Streamlit version (pinned 1.67.0).
- Wide tables truncate long text in-cell (full text in the reader and the CSV).
- The first Route request needs the encoder download / Hugging Face Hub check (Stage 2 limitation).
- Linux and Windows are untested.

## G-FREEZE results (actual; official test, n = 480; approved)
**Freeze (verified before any test content was opened):**
- `config.json` `determined.freeze`: payload SHA-256 `923dd1c13b9e46eae7d8e070b215f852992a2bf51ed86c22ea2fca9771fcdc92` (definition: `inputs` + `determined` without `freeze`, sorted-key compact JSON, UTF-8); manifest `models/freeze_manifest.json`, SHA-256 `adeb48840fd277c1082df3f17bc020fba0abf73f0335a466cf2df6c6314957d1`; inputs SHA-256 `b9856a9a…54a3` (unchanged).
- The manifest holds 45 frozen file hashes and the development byte prefixes of the three result files (1,884 / 6,120 / 78 rows).
- The approved wording update was applied once, before hashing: `determined.clustering.status` and `default.justification`, plus the registry `default.justification`. No decision field changed.

**Official test subset:**
- 3,080 raw rows → 480 messages after the 12-category filter (40 per category); nothing removed or changed.
- Duplicate audit: 0 within-test duplicates. 3 test messages duplicate development messages (same label): `test-00554`/`train-01722` (selection), `test-01432`/`train-04476` (fit), `test-02149`/`train-06984` (selection). Reported only.

**Four models (official test):**

| Model | Accuracy | Macro-F1 | Mean log-loss |
|---|---|---|---|
| Baseline `baseline_freq` | 0.0833 | 0.0128 | 2.5082 |
| TF-IDF `tfidf_lr_C10` | 0.9375 | 0.9373 | 0.3879 |
| Encoder `minilm_lr_C10` | 0.9437 | 0.9437 | 0.2290 |
| Route `route_minilm_lr_C10_T0.7652` | 0.9437 | 0.9437 | **0.1878** |

Temperature scaling kept every prediction and lowered test log-loss (0.2290 → 0.1878). Hardest categories (Route F1): card_arrival 0.872, card_delivery_estimate 0.889, compromised_card 0.902. Largest confusions: arrival → delivery estimate 5, delivery estimate → arrival 4, unrecognised payment → compromised 4.

**Frozen review rule t = 0.7 — calibration vs test:**

| | Calibration (in-sample) | Official test |
|---|---|---|
| n / auto-routed / review | 229 / 211 / 18 | 480 / 439 / 41 |
| correct / wrong automatic | 203 / 8 | 427 / 12 |
| coverage | 0.9214 | 0.9146 |
| error among automatic routes | 0.0379 | **0.0273** (≤ 5 %: yes) |
| accuracy among automatic routes | 0.9621 | 0.9727 |
| mistakes caught by review / correct sent to review | 9 / 9 | 15 / 26 |

The test threshold table (0.5–0.9) is for reporting only: 469/20, 454/15, **439/12**, 417/7, 382/3 accepted/wrong. All ten most confident test mistakes were routed automatically.

**Paired bootstrap (original probabilities):** TF-IDF 0.3879 vs encoder 0.2290; Δ = 0.1589; 1,000 paired resamples, seed 42; 2.5–97.5 % interval [0.1222, 0.1992], wholly above zero, which supports lower encoder loss. The fitted models are fixed, so retraining variation is not measured.

**Saved artifacts:**

| File | Rows | Content |
|---|---|---|
| `data/processed/test.csv` | 480 | source_id, source_file, source_row, category, text, subset |
| `data/processed/test_manifest.json` | — | raw checksum, filter, counts, duplicate summary, run ID, freeze-manifest hash |
| `results/metrics.csv` | +628 (2,512 total) | test rows, same schema; `independent_held_out = True`, `subset_role = official_test_held_out` |
| `results/predictions.csv` | +1,920 (8,040) | 4 entries × 480 |
| `results/calibration.csv` | +26 (104) | 20 bins, 5 threshold rows (`qualifies` empty), 1 saved_rule |
| `results/review_outcomes.csv` | 4 | frozen rule on fit / selection / calibration / test |
| `results/bootstrap.csv`, `results/bootstrap_resamples.csv` | 1, 1,000 | bootstrap summary and resampled means |
| `results/test_mistakes.csv` | 10 | Route mistakes by descending confidence, with text |
| `results/test_duplicate_audit.csv` | 3 | test messages with duplicates |
| `models/freeze_manifest.json` | — | freeze manifest |

Test run ID `test-06de1b2430ad`. Report evidence and three discussed mistakes: `docs/gfreeze_test_notes.md`.

## Stage 4 results (actual; fit subset only; approved)
Only `fit.csv` (1,071 messages) was opened; no selection, calibration or test data. Recorded categories were never passed to PCA or clustering; they were used only afterwards to describe and assess groups.

- **Embeddings:** 1,071 × 384, unit length, byte-identical to the Stage 2 fit embeddings (SHA-256 equals `model_registry.json`); encoder weights hash unchanged.
- **PCA:** 1,071 × 384 → 1,071 × 20 (`svd_solver="full"`, one shared fit). Explained variance: PC1 0.1185; cumulative 0.3875 (5), 0.5398 (10), 0.6299 (15), **0.6898 (20)**.
- **Runs:** all 18 converged, with no warnings. K-means used 8–15 iterations (inertia 252.5–254.5 at k=6, 174.5–175.9 at k=12, 142.7–143.2 at k=18). The mixtures used 5–29 iterations. **No empty groups in any run.** Group sizes, seed 0:

| Run (seed 0) | Group sizes |
|---|---|
| K-means k=6 | 162, 122, 220, 138, 191, 238 |
| K-means k=12 | 33, 110, 100, 115, 86, 107, 105, 78, 73, 71, 116, 77 |
| K-means k=18 | 53, 78, 55, 110, 51, 68, 61, 44, 50, 71, 89, 83, 35, 33, 62, 34, 60, 34 |
| Mixture k=6 | 32, 341, 161, 70, 296, 171 |
| Mixture k=12 | 70, 79, 76, 32, 95, 72, 84, 215, 68, 108, 101, 71 |
| Mixture k=18 | 118, 48, 90, 85, 101, 43, 74, 71, 32, 30, 78, 70, 35, 17, 31, 30, 80, 38 |

Seeds 1–2: `results/clustering_runs.csv`.

**Group quality** (H(Y) = 2.4626 nats for every row):

| Method | k | ARI 0–1 | ARI 0–2 | ARI 1–2 | Mean ARI | Observed MI | Shuffled mean | Shuffled 2.5–97.5 % |
|---|---|---|---|---|---|---|---|---|
| K-means | 6 | 0.6840 | 0.9562 | 0.6651 | 0.7684 | 1.3170 | 0.0261 | 0.0192–0.0340 |
| **K-means** | **12** | 0.8960 | 0.8763 | 0.9614 | **0.9112** | 1.8586 | 0.0589 | 0.0457–0.0727 |
| K-means | 18 | 0.7497 | 0.8003 | 0.7623 | 0.7708 | 1.9186 | 0.0932 | 0.0776–0.1101 |
| Mixture | 6 | 0.5363 | 0.5445 | 0.8932 | 0.6580 | 1.2515 | 0.0260 | 0.0174–0.0352 |
| Mixture | 12 | 1.0000 | 0.7591 | 0.7591 | 0.8394 | 1.7059 | 0.0589 | 0.0465–0.0724 |
| Mixture | 18 | 0.6757 | 0.6139 | 0.7273 | 0.6723 | 1.9434 | 0.0951 | 0.0831–0.1147 |

- Observed MI exceeds all 100 shuffled values in every setting. The 2.5–97.5 % shuffle values form a reference range of MI under random relabelling with the groups held fixed (a permutation null distribution for this fit sample). They are not a confidence interval for a population MI. MI and its shuffled reference both grow with k, so a higher MI does not make a setting better.
- **Default (approved by the student): K-means, k = 12, seed-0 run `kmeans_k12_s0`** (DEC-37). Reasons:
  - most stable (every ARI ≥ 0.876)
  - no empty groups (sizes 33–116)
  - 9 of 12 groups have ≥ 85 % one category; the mixed groups are interpretable (card security; "where is my card")
  - k = 18 splits themes and is less stable; k = 6 merges themes and is less stable; the mixtures have a large catch-all group

  Evidence, three groups per setting and the unstable splits: `docs/stage4_clustering_notes.md`.

**Saved artifacts:**

| File | Rows / size | Content |
|---|---|---|
| `results/clusters.csv` | 19,278 rows (1,071 × 18) | run_id, method, k, seed, source_id, cluster_id, distance_to_centre (K-means) / membership_probability (mixture) |
| `results/clustering_results.csv` | 6 rows | three ARIs + mean, n, H(Y), observed MI, shuffled mean / 2.5 % / 97.5 %, count of shuffles ≥ observed, MI/H, seed-0 size summary, default flag |
| `results/clustering_runs.csv` | 18 rows | settings, convergence, iterations, objective, group sizes, empty groups, artifact + SHA-256 |
| `results/shuffled_mi.csv` | 600 rows (6 × 100) | run_id, method, k, seed, shuffle_index, shuffle_seed, mi_shuffled, mi_observed (for the Stage 5 histograms) |
| `results/cluster_groups.csv` | 1,296 rows (216 group + 1,080 representative) | per group: size, empty flag, p(g), top category and share, 12 category counts (the contingency table); per representative: rank, source_id, recorded category, distance or membership probability |
| `models/clustering/` | 20 files, 230,051 bytes | `pca.joblib`, 18 `<method>_k<k>_s<seed>.joblib`, `clustering_registry.json` |

A Stage 4 run takes about 5 s, mostly loading the encoder.

## Stage 3 results (actual; development subsets only)
Nothing was retrained. Inputs: the saved Stage 2 models (hash-checked) and `fit` / `selection` / `calibration`. **No official test file was opened.** T was fitted, and the threshold chosen, on **calibration only**.

**Temperature (Route classifier `minilm_lr_C10`; DEC-10):**

| Item | Value |
|---|---|
| T | **0.7651891597215025** (u = log T = −0.267632208111391) |
| Optimiser | `minimize_scalar(method="bounded")` over u ∈ [log 0.05, log 20], xatol 1e-10; success, "Solution found.", 14 evaluations |
| Boundary check | distance 2.728 (lower) and 3.263 (upper) in log T; tolerance 1e-4 → interior |
| Grid check | best of 2,001 grid points T = 0.76596, loss 0.2668193478 ≥ optimiser loss 0.2668190539 |
| Calibration log-loss | 0.2901291128669203 (T = 1) → **0.26681905388714716** (T̂) |
| Route model ID | `route_minilm_lr_C10_T0.7652` |

T < 1 means the encoder classifier's original probabilities were slightly **underconfident** on calibration, so scaling sharpens them. On calibration, the original confidence bins [0.7,0.8), [0.8,0.9) and [0.9,1.0] were 94.7 %, 94.7 % and 99.3 % correct, at mean confidence 0.759, 0.868 and 0.962.

**Scores (n; accuracy; macro-F1; mean log-loss).** Calibration is in-sample for T and t; fit is in-sample for every fitted model; selection chose C and the Route method. None is an independent held-out result (AMB-19 → DEC-35).

| Entry (model ID) | fit (1,071) | selection (230) | calibration (229) |
|---|---|---|---|
| Baseline (`baseline_freq`) | 0.1102 · 0.0165 · 2.4626 | 0.1087 · 0.0163 · 2.4621 | 0.1092 · 0.0164 · 2.4620 |
| TF-IDF (`tfidf_lr_C10`) | 1.0000 · 1.0000 · 0.1355 | 0.9174 · 0.9109 · 0.4117 | 0.8952 · 0.8814 · 0.4948 |
| Encoder (`minilm_lr_C10`), original | 0.9869 · 0.9862 · 0.1165 | 0.9304 · 0.9261 · 0.2308 | 0.9258 · 0.9147 · 0.2901 |
| Route (`route_minilm_lr_C10_T0.7652`), adjusted | 0.9869 · 0.9862 · **0.0662** | 0.9304 · 0.9261 · **0.1986** | 0.9258 · 0.9147 · **0.2668** |

- Accuracy, macro-F1 and confusion counts are identical for Encoder and Route on every subset, as CAL-07 requires (checked in the run and by tests). Only log-loss changes.
- The Stage 2 selection losses are reproduced exactly by the loaded models (TF-IDF 0.41172730639056104, MiniLM 0.23076758923601823, baseline 2.4621094909327628).
- Route also has lower log-loss than the Encoder on selection (0.2308 → 0.1986). That subset was not used to fit T, but it was used to choose the Route classifier, so it is not an independent test.
- DEC-09 in practice: the baseline predicts only `card_payment_not_recognised`, so 11 precision values per subset are 0 by convention (flagged). The text models had no zero denominators.

**Review rule (calibration, adjusted probabilities, n = 229; DEC-11):**

| t | Accepted N_t | Wrong W_t | Review | Coverage | Error | Qualifies |
|---|---|---|---|---|---|---|
| 0.5 | 224 | 13 | 5 | 0.9782 | 0.0580 | No (error > 5 %) |
| 0.6 | 222 | 13 | 7 | 0.9694 | 0.0586 | No (error > 5 %) |
| **0.7** | **211** | **8** | **18** | **0.9214** | **0.0379** | **Yes: smallest → saved rule** |
| 0.8 | 196 | 5 | 33 | 0.8559 | 0.0255 | Yes |
| 0.9 | 174 | 3 | 55 | 0.7598 | 0.0172 | Yes |

Saved rule: `{"type": "threshold", "threshold": 0.7}`. The same rule on the other development subsets (reported only; nothing was chosen from them): fit 1,028/1,071 accepted, 2 wrong (coverage 0.960, error 0.0019); selection 211/230 accepted, 7 wrong (coverage 0.917, error 0.0332). On selection, t = 0.5 and 0.6 also exceed 5 % error (6.17 %, 5.38 %). The ≤ 5 % criterion is an observed in-sample calibration result on 229 messages (8 errors); it does not guarantee a population or future/test error below 5 % (p.9).

**Saved artifacts:**

| File | Bytes | Rows | Content |
|---|---|---|---|
| `results/metrics.csv` | 328,569 | 1,884 | 4 entries × 3 subsets × (1 summary + 12 category + 144 confusion) |
| `results/predictions.csv` | 2,420,947 | 6,120 | 4 entries × 1,530 messages; 12 probabilities, confidence, Route status |
| `results/calibration.csv` | 14,710 | 78 | 60 `bin` (3 subsets × original/adjusted × 10), 15 `threshold`, 3 `saved_rule` |
| `models/route_classifier.json` | 4,431 | — | T, optimiser record, review rule + calibration table, base model ID/hash |

Run reference `run_id = dev-a4ac9cfe8fe4` on every row. A Stage 3 run takes about 4–6 s on the reference machine, mostly loading the encoder and encoding 1,530 messages. Timings are informational and not saved.

## Stage 2 results (actual; selection subset, n = 230)
Training data: fit subset only (n = 1,071). Scored on the selection subset only. Calibration and test data were not opened.

**Baseline (reported separately; not a selection candidate):** `baseline_freq` predicts `card_payment_not_recognised` (118/1,071 = 11.02% of fit) for every message. Selection mean log-loss **2.4621094909327628**; accuracy 0.1087 (25/230); 0 probabilities clipped.

**Six candidates** (`results/selection_scores.csv`; natural-log mean log-loss from log-softmax):

| Method | C | Model ID | Selection mean log-loss | lbfgs iterations | |
|---|---|---|---|---|---|
| TF-IDF | 0.1 | `tfidf_lr_C0.1` | 1.997193233705953 | 11 | |
| TF-IDF | 1 | `tfidf_lr_C1` | 0.8943229709337526 | 27 | |
| TF-IDF | 10 | `tfidf_lr_C10` | **0.41172730639056104** | 39 | best TF-IDF |
| MiniLM | 0.1 | `minilm_lr_C0.1` | 1.338399834168876 | 14 | |
| MiniLM | 1 | `minilm_lr_C1` | 0.4733562077638687 | 29 | |
| MiniLM | 10 | `minilm_lr_C10` | **0.23076758923601823** | 50 | best MiniLM; **Route classifier** |

- **Selected C:** TF-IDF C = 10; MiniLM C = 10. No ties occurred: the losses differ by far more than float precision.
- **Route classifier:** MiniLM + LR, C = 10 (`minilm_lr_C10`), 0.2308 vs 0.4117 for TF-IDF. Temperature T is fitted in Stage 3.
- Feature dimensions: TF-IDF vocabulary 4,270 unigrams + bigrams (fit only); MiniLM 384.
- For information only (not used for any decision): selection accuracy 0.9174 for TF-IDF C=10 and 0.9304 for MiniLM C=10.
- **Both selected C values are at the upper end of the prescribed grid {0.1, 1, 10}.** Loss falls steadily as C increases, so a larger C might score lower. The PDF fixes the grid and DEC-22 forbids extra tuning, so the grid was not extended. This should be stated in the report.

**Saved artifacts:**

| File | Bytes | Content |
|---|---|---|
| `models/baseline_freq.joblib` | 835 | fit category counts / proportions |
| `models/tfidf_lr.joblib` | 510,738 | fitted TfidfVectorizer + LR (C=10) |
| `models/minilm_lr.joblib` | 38,437 | LR (C=10) + encoder name/revision/settings (no encoder weights) |
| `models/model_registry.json` | 8,426 | IDs, descriptions, settings, SHA-256, library versions |
| `results/selection_scores.csv` | 572 | six candidates |
| `results/baseline_selection_score.csv` | 182 | baseline selection score |

All model files together are about 556 KB, well under GitHub limits (DEC-20). The encoder weights (about 90 MB) are not saved: they are downloaded at the pinned revision.

**Timings** (one run, macOS M2, CPU; informational, not saved): encoder load 2.6 s; encoding fit 0.92 s and selection 0.25 s; TF-IDF fit+transform 0.02 s; LR fits 0.01–0.12 s each; whole Stage 2 run ≈ 4.3 s. One-enquiry prediction: TF-IDF 0.29 ms, MiniLM 6.8 ms (encoder already loaded).

**Effective settings** (also in `config.json` `determined.classification` and `models/model_registry.json`):
- TF-IDF: `ngram_range=(1,2)`, otherwise scikit-learn 1.9.1 defaults (lowercase, `token_pattern=(?u)\b\w\w+\b`, `min_df=1`, `norm=l2`, `smooth_idf`, no sublinear tf, no stop words).
- LR: `l1_ratio=0.0` (L2; the `penalty` argument is deprecated in 1.9), `solver=lbfgs` (multinomial), `max_iter=5000`, `tol=1e-4`, intercept, no class weights.
- Encoder: `sentence-transformers/all-MiniLM-L6-v2` @ `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, CPU, batch size 32, `normalize_embeddings=True`, eval mode, `requires_grad=False`; weights SHA-256 `2c705a5e…5799508` re-checked after encoding.
- Randomness: Stage 2 has no stochastic step (deterministic TF-IDF and lbfgs; no dropout at inference). The project seeds are unused here.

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
| DEC-07 | Ties → smaller C; between methods → TF-IDF | Approved; implemented in Stage 2 (no tie occurred) |
| DEC-08 | Log-softmax log-loss; `[1e-15, 1]` clipping for probability-only inputs | **Approved at the start of Stage 2**; implemented |
| DEC-09, 11, 12 | P/R/F1 zero-division = 0; inclusive thresholds; `row_type` (+ `saved_rule` rows) | **Approved 2026-11-26** (Stage 3 instruction); implemented |
| DEC-10 | T optimiser on log T, bounds T ∈ [0.05, 20]; convergence, boundary, loss and grid checks; failures stop | **Approved 2026-11-26**; implemented |
| DEC-13 | Data paths confirmed; `models/`, `results/` in use since Stage 2; `prompts/` proposed | Partly confirmed |
| DEC-14 | Conflicts detected over all 77 categories | Implemented (0 conflicts) |
| DEC-15 | Course PDF never committed | Approved |
| DEC-16 / 24 | G-FREEZE; reruns only to verify reproducibility | Approved |
| DEC-18 | Grouped + stratified split by message count, seed 42 (permute-and-cut) | Implemented |
| DEC-19 / 30 | Test unchanged except filter; test prep, test counts and duplicate audits at G-FREEZE | Approved |
| DEC-20 | Commit processed data/small models/results after licence/size checks | Approved |
| DEC-21 | `config.json` `inputs` / `determined` | Implemented |
| DEC-22 | TF-IDF (1,2) + multinomial L2 LR; C grid only | Approved; implemented and verified against scikit-learn 1.9.1 |
| DEC-32 | Stage 2 artifacts, model IDs, category alignment, encoder handling, data-access guard, deterministic pickling | Implemented (Stage 2) |
| DEC-33 | Stage 2 reproducibility tolerances; MiniLM batch-composition effect | Implemented (Stage 2) |
| DEC-34 | Overwrite protection for canonical Stage 2 artifacts/config after downstream decisions or G-FREEZE | Implemented (pre-Stage-3 cleanup); **now active** (Stage 3 decisions exist) |
| DEC-35 | Stage 3 implementation: data access, Route ID, output schemas, run ID, config keys, overwrite/rerun rules, bootstrap/mistake helpers, pickle determinism | Approved and committed (`493c912`) |
| DEC-36 | Stage 4 settings (AMB-10) and implementation: fit-only data, one shared PCA (`full` SVD), K-means/mixture settings, single-threaded fitting, outputs, guards | Implemented; **approved by the student 2026-11-26**; rerun guard moved before all writes in the final audit |
| DEC-37 | Default clustering setting (AMB-11): K-means, k = 12, seed 0 | Chosen 2026-11-26 from the actual results; **approved by the student 2026-11-26** |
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
- **Stage 2:** both selected C values are at the top of the fixed grid (see Stage 2 results). Not extended, by design.
- **Stage 2:** loading the encoder contacts the Hugging Face Hub even when the pinned revision is cached; it prints "unauthenticated requests" and needs network access. Offline use with a populated cache should work with `HF_HUB_OFFLINE=1`, but this has not been tested. Relevant to Route in Stage 5 (DEC-20: encoder weights are not committed).
- **Stage 2:** MiniLM embeddings vary at the ~1e-7 level with batch composition (DEC-33). Exact bytes depend on platform and BLAS; checks use the documented tolerances.
- **Stage 3:** T and the threshold are each estimated from only 229 calibration messages (8 wrong at t = 0.7). The error at t = 0.7 depends on few mistakes, so the rule is uncertain. Small classes (12–13 messages) make per-category calibration results noisy.
- **Stage 3:** calibration scores are in-sample for T and the threshold, and fit scores are in-sample for all models (TF-IDF reaches 100 % fit accuracy). Every `metrics.csv` row is flagged `independent_held_out = False`. The only independent evaluation will be the official test set at G-FREEZE (CAL-06: improvement there is not guaranteed).
- **Stage 3:** after scaling, the [0.9, 1.0] calibration bin holds 174 of 229 messages, at mean confidence 0.980 with 98.3 % correct (close to the equality line). The other bins are small (0–22 messages) and noisy; e.g. [0.6, 0.7) has 11 messages at mean confidence 0.658 with 54.5 % correct (overconfident).
- **Stage 3 (design choices, approved by the student 2026-11-26; rationale in DEC-35(k)):** `calibration.csv` has a third `row_type`, `saved_rule`, besides `bin`/`threshold`. The Route model ID embeds T at 4 significant digits (`route_minilm_lr_C10_T0.7652`). Long-format `metrics.csv`; no message text in `predictions.csv` (join on `source_id`); test mistakes ordered by descending confidence with `source_id` as tie-breaker.
- **Stage 3:** `--stage all` skips Stage 2 because DEC-34 now protects it. A fresh clone still reproduces Stage 2 through isolated runs (separate folders, `update_config=False`).
- **Stage 3 finding (fixed):** before DEC-35(i), a Stage 2 rerun in a process that had already unpickled a model wrote `tfidf_lr.joblib`/`minilm_lr.joblib` with different bytes but identical content. Cause: CPython string identity / shared key tables. The fix changed Stage 2 code (`__getstate__`), not the canonical Stage 2 files; both clean-process and polluted-process reruns are byte-identical to them.
- **Deferred review finding (G-FREEZE):** the independent ChatGPT review noted that three test helpers copy the canonical `config.json` and then call `write_determined` on the copy: `test_write_determined_preserves_inputs_bytes`, the `fresh_run` fixture and `_protected_root` (all in `checks/test_models.py`). Once G-FREEZE writes `determined.freeze` into the canonical config, `write_determined` will reject those copies with `OverwriteError`, and the tests will fail. This is deliberately **deferred to the G-FREEZE implementation**. The fix belongs there: for example, build the temporary config from `inputs` plus a non-frozen `determined`, or strip `freeze` from the copy before rewriting it.
- **DEC-34 limits:** the protection is enforced inside `train_evaluate.py`. It does not stop manual edits, `joblib.dump` calls from other code, or git operations, and the files are not made read-only. It detects downstream state from `config.json` `determined`, so Stage 3/4/G-FREEZE must record their decisions there (any non-Stage-2 key counts) for the protection to apply. The `freeze` key name is fixed now; G-FREEZE must use it.
- **Stage 4:** the groups describe a 20-component PCA that keeps 69 % of the embedding variance. Instability exists outside the default: mixture k=6 has ARI 0.536/0.545, and the K-means k=6 delivery/expiry group splits between seeds. The mixture k=12 seeds 0/1 are identical, but seed 2 splits its 215-message catch-all group.
- **Stage 4:** mixture membership probabilities are exactly 1.0 for 181 of 9,639 assignments and for 35 of 180 seed-0 representatives. Among those ties, the source-ID tie-breaker decides the ranking.
- **Stage 4:** K-means and the mixtures run single-threaded (`threadpoolctl`; pinned 3.8.0, already installed with scikit-learn). With 8 OpenMP threads, K-means distances/inertia differed by ≤ 1.1e-16 / 2.8e-14 between runs; assignments were unchanged.
- **Stage 4:** the default was chosen from the actual results and approved by the student. It must never be changed because of official test results. `config.json` (`determined.clustering.status`, `default.justification`) still says "pending independent review", the wording at the time of the choice. The rerun guard compares the full recorded default, so that text is left unchanged rather than rewriting a recorded decision; the approval is recorded here, in SPEC DEC-37 and in ai_log.
- **Stage 4 limitations of the default:** k = 12 does not match the 12 categories one-to-one. Three groups are mixed (security, delivery, "where is my card"). The security group partly splits between seeds (73 / 32). The groups describe a 69 %-variance PCA representation.
- **G-FREEZE test adaptations — done.** The seven documented items now run against explicitly isolated, non-frozen temporary configs (`checks/conftest.py::nonfrozen_config_text`: the canonical config without `freeze`) or assert that the freeze is present and verified:
  - (1)–(3) `test_write_determined_preserves_inputs_bytes`, `fresh_run`, `_protected_root` (+ `_later`)
  - (4) `test_config_inputs_and_stage2_view_unchanged_by_stage3`
  - (5) `stage3_rerun`
  - (6) `stage4_rerun`
  - (7) `test_frozen_decisions_unchanged`
  **The Stage 4 audit's "complete" list was not complete.** Three Stage 3 structure tests (`test_predictions_file_structure_and_validity`, `test_metrics_file_structure_and_recomputation`, `test_calibration_file_bins_thresholds_and_saved_rule`) assumed development-only result files. Their fixture now selects the development rows, with all original assertions unchanged, and a new check verifies that the development block precedes the test rows unchanged. Three further adaptations follow from authorised changes:
  - `test_stage3_artifacts_unchanged_by_stage4`: now checks the frozen Stage 3 bytes as a prefix
  - `test_clustering_decision_recorded`: now expects the approved wording
  - `test_canonical_rerun_with_changed_default_writes_nothing`: now uses a non-frozen copy so the rerun guard, not the freeze guard, is exercised
- **Historical record:** `determined.calibration.evaluation.official_test` still reads "not evaluated (G-FREEZE)". It is part of the frozen Stage 3 record and is not rewritten. The official test results live in the files listed under G-FREEZE results.
- Open ambiguities: AMB-12/13/14/18 (Stage 6); AMB-15 (provider). Resolved: AMB-06 and AMB-07 (Stage 5, student decision, → DEC-40); AMB-19 (Stage 3, → DEC-35); AMB-10 (→ DEC-36) and AMB-11 (→ DEC-37) in Stage 4, pending review. See SPEC.md §24a.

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
| Handoff | `python -m pytest checks -q`; `pip check`; Stage 1 artifact SHA-256 | see "Handoff verification" below |
| Stage 2 | dry runs, reruns, full checks | see "Stage 2 verification" below |
| Stage 3 | dry run, two real runs, `--stage all`, full checks, artifact hashes | see "Stage 3 verification" below |

### Handoff verification (2026-11-25)
- `python -m pytest checks -q`: **63 passed**.
- `python -m pip check`: no broken requirements.
- SHA-256 of `data/processed/*`, `data/intents.json`, `config.json`, `data/raw_manifest.json`, `results/stage1a/*`: identical to the Stage 1B values (unchanged).
- `git status`: clean at HEAD `cd7a48c` before the handoff's documentation edits; HEAD = `origin/main`.

### Stage 2 verification (2026-11-25)
- **Before implementation:** `git status` clean at `79f753a` (= `origin/main`); `pytest checks -q` → 63 passed; `pip check` clean; SHA-256 of every Stage 1 artifact recorded.
- **Problems found during verification and fixed** (ai_log #8):
  1. The first dry run failed the probability-validity check: float32 MiniLM features gave float32 regression output, so rows summed to 1 only within about 1e-7. Fixed by casting embeddings to float64 before the regression layer.
  2. Two runs produced different `tfidf_lr.joblib` bytes (coefficients, vocabulary and IDF identical). The cause is scikit-learn's `_stop_words_id = id(...)` cache. It is now dropped when pickling, and reruns are byte-identical.
  3. The first no-test-access check flagged a false positive: pytest's assertion rewriting opens torch's `test_operators.py`. The check now uses an explicit allow-list of data files.
- **Real run:** `python train_evaluate.py --config config.json --stage 2` → results above. In-run checks passed: convergence of all six fits, probability validity, unit-norm embeddings, unchanged encoder-weight hash, and reload parity of all three saved models on the selection subset.
- **Rerun:** a second real run left `models/*`, `results/*.csv` and `config.json` byte-identical. Two scratch runs were also byte-identical.
- **`config.json`:** `git diff` shows changes only inside `determined`. `inputs` equals HEAD (value comparison and canonical SHA-256 `b9856a9a…54a3` checked by a test).
- **`.venv/bin/python -m pytest checks -q`: 89 passed** (63 existing + 26 new in `checks/test_models.py`).
- **`pip check`:** no broken requirements.
- **Stage 1 artifacts:** SHA-256 of `data/processed/*`, `data/intents.json`, `data/raw_manifest.json` and `results/stage1a/*` are identical before and after. The values are hard-coded in `test_stage1_artifacts_unchanged`.
- **Leakage:** the check `test_stage2_never_opens_calibration_or_test` runs Stage 2 in an isolated root that contains only fit/selection data and spies on every `open`. Only allowed inputs and the Stage 2 outputs were opened; no calibration or test file was. A second check shows `load_subset` rejects `calibration`/`test` before opening anything.
- **Not done:** a cross-platform (Linux/Windows) run.

## Stage 2 files (committed in `3e01aa4`)
New: `models.py`, `train_evaluate.py`, `checks/test_models.py`, `models/baseline_freq.joblib`, `models/tfidf_lr.joblib`, `models/minilm_lr.joblib`, `models/model_registry.json`, `results/selection_scores.csv`, `results/baseline_selection_score.csv`.
Modified: `config.json` (`determined` only), `SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `docs/HANDOFF.md`, `ai_log.md`.

## Pre-Stage-3 cleanup (2026-11-25; reviewed, approved, committed `76e0547`)
**Scope:** the two issues the student listed. Nothing else.

1. **Stage-independent temperature checks** (`checks/test_models.py`)
   - The assertion `temperature is None` was removed. `_check_temperature` accepts `None` before calibration; once a temperature is recorded (in `classification.route_classifier.temperature` and/or a later `calibration.temperature`) it must be a finite real number > 0, the same value wherever it is recorded. Booleans and strings are rejected.
   - `_assert_stage2_consistent` checks that later stages have not changed Stage 2:
     - the six CSV scores equal the registry candidates exactly;
     - the selected C values are re-derived from the scores;
     - each retained model's ID and SHA-256 agree in `determined` and the registry, and those file hashes match the registry;
     - the Route method, base model ID and C are consistent.
   - The reproducibility comparison uses `_stage2_view`, which ignores only the Route entry's temperature fields. It stays valid after Stage 3 writes T.
   - A test simulates a populated config in memory (T = 1.7 plus a `calibration` entry) and confirms the Stage 2 checks still pass.
2. **Overwrite protection** (`train_evaluate.py`, DEC-34)
   - `check_stage2_writable` runs before any data read or file write. It raises `OverwriteError` when the canonical `models/`, `results/` or `config.json` would be written while downstream decisions exist (non-Stage-2 keys, or a non-null Route temperature) or after G-FREEZE (`determined.freeze`). The repository's canonical folders are also protected from runs that use another root.
   - `update_config=True` requires the canonical output folders. `write_determined` refuses any change once `freeze` exists.
   - Isolated reproducibility runs (separate output folders, `update_config=False`) remain allowed, even after G-FREEZE. The real config currently has no downstream decision, so a Stage 2 rerun is still permitted today.
   - The reproducibility fixture now runs Stage 2 in a temporary root whose config simulates later-stage decisions, writes to separate output folders, and checks that this config is unchanged and the outputs are byte-identical to the canonical artifacts.

**Verification:**
- Before: `git status` clean at `3e01aa4`; 89 passed. SHA-256 recorded for `data/processed/*`, `data/intents.json`, `data/raw_manifest.json`, `results/stage1a/*`, `models/*`, `results/*.csv` and `config.json`.
- After: **`pytest checks -q` → 109 passed** (89 existing, with 2 rewritten, plus 20 new cases: 10 temperature-validation cases, 1 populated-config simulation, 4 overwrite-refusal cases (simulated calibration, temperature only, clustering, freeze), and one check each for frozen config, `update_config` with non-canonical folders, repository folders protected from another root, isolated runs allowed, and downstream detection). `pip check`: no broken requirements.
- All 21 recorded artifact hashes are identical before and after. No model was retrained, and `models/`, `results/` and `config.json` are untouched.
- Mutation check: with the `check_stage2_writable` call temporarily replaced by `pass`, all 6 overwrite-protection tests failed. The file was restored byte-identically (`cmp`) and the suite rerun (109 passed).
- One defect was found during verification: inside the repository check, `data.repo_path` resolved against its definition-time default root instead of `train_evaluate.REPO_ROOT`. It now passes the root explicitly.

- **Crash recovery (2026-11-25):** after a crash of the previous AI session, a new session inspected `git status`/`git diff` before changing anything. All cleanup changes had survived complete (8 files, +364/−44; both code files compile; no partial edits or stray files). No code or artifact needed redoing. Re-verified in the new session: `pytest checks -q` → 109 passed (twice); `pip check` clean; guard mutation check → 6 failed, then restored (`cmp` identical); all 20 Stage 1/Stage 2 artifacts and `config.json` byte-identical to the approved committed versions at `3e01aa4` (`git show HEAD:<file>` vs working tree).

**Files:** modified `train_evaluate.py`, `checks/test_models.py`, `SPEC.md` (DEC-34), `ROADMAP.md`, `README.md`, `PROJECT_STATUS.md`, `docs/HANDOFF.md`, `ai_log.md`.

### Session-handoff verification (2026-11-25, at HEAD `76e0547`)
- `git status` clean and HEAD = `origin/main` before the documentation edits.
- SHA-256 of all 20 Stage 1/Stage 2 artifacts (`data/processed/*`, `data/intents.json`, `data/raw_manifest.json`, `results/stage1a/*`, `models/*`, `results/*.csv`) and `config.json`: identical to the committed versions (`git show HEAD:<file>` vs working tree; 0 differences), both before and after the edits.
- `.venv/bin/python -m pytest checks -q`: **109 passed**. `pip check`: no broken requirements.
- Only documentation changed; no implementation code, models or data, and no official test data was accessed.

## Stage 3 verification (2026-11-26)
- **Before implementation:**
  - `git status` clean at `577f087` (= `origin/main` after `git fetch`); `pytest checks -q` → 109 passed; `pip check` clean
  - subset sizes confirmed with pandas (1,071 / 230 / 229); Route classifier `minilm_lr_C10` with selection log-loss 0.23076758923601823
  - SHA-256 of 19 Stage 1/2 artifacts and `config.json` recorded
  - PDF pp.5–16 and 23 read (text extracted in a scratch environment)
- **Dry run** into scratch folders with `update_config=False`: canonical files untouched (hash diff).
- **Real run** `python train_evaluate.py --config config.json --stage 3`: results as above. In-run checks passed:
  - hashes of the loaded models and encoder weights; Stage 2 selection losses reproduced
  - unit-norm embeddings; valid probabilities
  - DEC-10 checks; argmax unchanged on all subsets; Route and Encoder accuracy and confusion identical
- **Reproducibility:** a second real run and the default `python train_evaluate.py --config config.json` (Stage 2 skipped by DEC-34, Stage 3 rerun) left all four Stage 3 outputs and `config.json` byte-identical; the CSVs equal the dry-run files. SHA-256:
  - `config.json` `b7b8d0b9…`
  - `models/route_classifier.json` `d67f9e1f…`
  - `results/metrics.csv` `760c6ce6…`
  - `results/predictions.csv` `ba74ec8e…`
  - `results/calibration.csv` `195376b1…`
- **Problems found during verification and fixed** (ai_log #11):
  1. The existing `test_fresh_run_reproduces_saved_results` failed after the Stage 3 tests ran in the same process (pickle bytes depended on process history). Fixed at the root in `models.py`. The test is unchanged and a subprocess regression check was added. Mutation check: without interning → 1 failed; restored (`cmp`) → passed.
  2. A false positive in the new leakage check (pytest's `.pyc` cache for torch's `test_operators`). The check now targets data/result file types.
- **`.venv/bin/python -m pytest checks -q`: 155 passed** (109 existing + 45 in `checks/test_calibration.py` + 1 in `checks/test_models.py`), also in reverse file order. `pip check`: no broken requirements.
- **Stage 1/2 artifacts:** all 19 (`data/processed/*`, `data/intents.json`, `data/raw_manifest.json`, `results/stage1a/*`, `models/{baseline_freq,tfidf_lr,minilm_lr}.joblib`, `models/model_registry.json`, `results/selection_scores.csv`, `results/baseline_selection_score.csv`) byte-identical to the start of Stage 3 and to `HEAD` (`git diff` empty). `config.json`: only `determined` changed (new `calibration`, plus `temperature`, `temperature_note`, `route_model_id` on the Route entry, and `_note`). The `inputs` text is byte-identical.
- **Leakage:** `test_stage3_opens_only_development_data_and_never_test` reruns Stage 3 in an isolated root without any test file and spies on every `open`; no test data or result file was opened. `test_temperature_is_fitted_on_calibration_logits_only` captures the single `fit_temperature` call: its inputs are exactly the 229 calibration logits and labels. `load_subset` rejects `test` before opening anything. No `test` rows exist in any output; `data/processed/test.csv` does not exist; `config.json` has no `freeze` key.
- **Not done:** a cross-platform (Linux/Windows) run; any official test evaluation (deliberately, G-FREEZE).

## Stage 3 final audit (2026-11-26, after the student's approval in principle)
No change to T, the threshold, the frozen models or any frozen artifact; no official test access.
1. **Joins:** `source_id` is unique across the 1,530 development rows and equals `train-` + the zero-padded `train.csv` row; every one of the 6,120 predictions joins to exactly one message (many-to-one validated), with matching subset and recorded category; one row per model × message.
2. **`metrics.csv` = 1,884 rows** = 4 entries (baseline, TF-IDF, encoder, Route) × 3 subsets × 157 rows (1 `summary` + 12 `category` + 144 `confusion`). Summary rows carry n, n_correct, accuracy, macro-F1, mean log-loss, n_clipped and description; category rows precision, recall, F1, support, n_predicted and the zero-division flags; confusion rows recorded/predicted category and count. 0 missing values in any required column or reference column.
3. **IDs/descriptions:** `baseline_freq`, `tfidf_lr_C10`, `minilm_lr_C10`, `route_minilm_lr_C10_T0.7652`; identical across `metrics.csv`, `predictions.csv`, `calibration.csv` (chosen-method entries), `model_registry.json` (IDs and descriptions), `config.json` and `models/route_classifier.json` (Route ID, description and base ID).
4. **T and rule:** T = 0.7651891597215025 (same repr) in `determined.calibration`, `classification.route_classifier`, both `temperature_fit` records, `models/route_classifier.json` and every Route row of `predictions.csv`; the review rule (threshold 0.7, min 20, max error 0.05, calibration table) and the optimiser record are identical in `config.json` and `route_classifier.json`.
5. **Serialization fix:** re-saving the canonical models with the fixed `__getstate__` and reloading gives identical coefficients, intercepts, classes, parameters, TF-IDF vocabulary/IDF and encoder configuration; logits identical on all 1,530 messages; original TF-IDF/encoder and adjusted Route probabilities equal `predictions.csv` exactly. New check `test_serialization_fix_preserves_saved_models`.
6. **Bootstrap:** added the G-FREEZE entry point `bootstrap_text_models` (original logits, T = 1, no temperature argument; 1,000 paired resamples, seed 42, 2.5/97.5 percentiles from `config.json`, other values rejected). New synthetic check `test_bootstrap_entry_point_uses_original_logits_and_required_settings`. Not run on test.
7. **Design choices:** the five approved choices and their rationale are recorded in SPEC DEC-35(k).
8. **5 % criterion:** wording checked in all docs; the caveat above is stated in SPEC DEC-11, here, README and HANDOFF.
9. **Checks:** `pytest checks -q` → **157 passed**; `pip check` clean; 19 Stage 1/2 artifacts and the 5 Stage 3 outputs (`config.json`, `route_classifier.json`, three CSVs) byte-identical to their recorded hashes; `git diff --check` clean.

## Stage 3 files (committed in `493c912`)
- New: `checks/test_calibration.py`, `results/metrics.csv`, `results/predictions.csv`, `results/calibration.csv`, `models/route_classifier.json`.
- Modified: `models.py`, `train_evaluate.py`, `checks/test_models.py` (two checks added; none changed or removed), `config.json` (`determined` only), `SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `docs/HANDOFF.md`, `ai_log.md`.

## Stage 4 verification (2026-11-26)
- **Before implementation:**
  - HEAD `493c912` = `origin/main` (after `git fetch`), tree clean; `pytest checks -q` → 157 passed; `pip check` clean
  - 1,071 / 230 / 229 rows; Route `minilm_lr_C10`, T = 0.7651891597215025, t = 0.7 confirmed
  - SHA-256 of 23 Stage 1–3 artifacts and `config.json` recorded; PDF pp.10 and 15 read
- **Settings probe** (synthetic data): the AMB-10 settings run without warnings on scikit-learn 1.9.1. PCA `svd_solver="auto"` would choose the randomized solver without a seed, so `full` is used.
- **Inspection run** into scratch folders (`update_config=False`, no default), then the default was chosen from the inspected groups (DEC-37), then the real run.
- **Problems found during verification and fixed** (ai_log #13):
  1. K-means was not bit-reproducible with 8 OpenMP threads. Compared with the inspection run, labels were identical, but distances differed by ≤ 1.1e-16 and inertia by 2.8e-14. A synthetic probe (8 identical fits differed; 1 thread → identical) confirmed the cause, and fitting/assignment now run single-threaded. The recorded assignments are unchanged (the rerun guard compares their hashes).
  2. My first rerun comparison was vacuous: zsh did not word-split the file list, so `shasum` hashed nothing. Redone with an explicit array (26 files).
  3. The existing `test_config_inputs_and_stage2_view_unchanged_by_stage3` hard-coded Stage 3's exact `determined` keys (the issue class of ai_log #9). It was generalized to "Stage 2/3 keys present; only `clustering` may be added". The `freeze` and `inputs` assertions are unchanged.
- **Reproducibility:**
  - Two canonical runs: all 26 Stage 4 files plus `config.json` byte-identical.
  - An isolated scratch run in a new process: all five CSVs and all 19 joblib files byte-identical. `clustering_runs.csv` differed only in the `artifact` path column, because the scratch folder is outside the repository.
  - The default `python train_evaluate.py --config config.json` (Stage 2 skipped by DEC-34, Stage 3 and Stage 4 rerun) left everything byte-identical.
- **`.venv/bin/python -m pytest checks -q`: 178 passed** (157 existing, one generalized as described, + 21 in `checks/test_clustering.py`). `pip check`: no broken requirements. `git diff --check`: clean. Mutation check: passing a dummy `y` to the PCA fit made `test_stage4_uses_only_fit_data_and_no_labels_in_fitting` fail; restored (`cmp` identical).
- **Stage 1–3 artifacts:**
  - all 23 byte-identical to the start of Stage 4 and to HEAD (`git diff` empty)
  - `config.json`: `inputs` text byte-identical; `classification` and `calibration` unchanged; new `clustering` key and a regenerated `_note`
- **Leakage:** `test_stage4_uses_only_fit_data_and_no_labels_in_fitting` reruns Stage 4 in a copy that contains only `fit.csv` and spies on every `open` and every `fit`:
  - no selection, calibration or test file was opened
  - every PCA/K-means/mixture fit received `y=None`
  - there was exactly one PCA fit, on 1,071 × 384
- **Not done:** cross-platform runs; any official test access (deliberately).

## Stage 4 final audit (2026-11-26, after the student's approval in principle)
No change to the clustering settings, the default or any frozen decision; no official test access. Independent cross-checks used scikit-learn `adjusted_rand_score` / `mutual_info_score`, `scipy.stats.entropy` and a separate shuffle re-implementation.
1. **Assignments:** the 19,278 rows join many-to-one to the 1,071 unique fit `source_id`s; exactly one row per run × message; 18 runs × 1,071.
2. **Reload:** with freshly computed embeddings (byte-identical to Stage 2) and the single saved PCA (one file), all 18 saved models reproduce their saved assignments.
3. **Groups:** sizes, the 12 category counts, representative rankings and `source_id` tie-breaking match the saved assignments, with 0 mismatches; 18 groups contain tied scores, so the tie-breaker was exercised. **1,296 rows** = 216 `group` rows (Σk = 3 seeds × 2 methods × (6+12+18)) + 1,080 `representative` rows (216 × 5; no group has fewer than 5 members).
4. **Quality:** all six rows (three ARIs, mean, H(Y), observed MI, shuffled mean, 2.5/97.5 percentiles) agree with the independent recomputation within 8.9e-16.
5. **Shuffles:** 600/600 values reproduced with an independent seed-42 re-implementation (fresh `default_rng(42)` per setting, 100 permutations); every permutation preserves the category counts; the groups are fixed; 100 per run, seed 42. The 2.5–97.5 % shuffle values form a reference range of MI under random relabelling with the groups held fixed (a permutation null distribution for this fit sample). They are not a confidence interval for a population MI.
6. **Availability:** seed-0 runs (and seeds 1–2) for all six settings are saved; the default is `kmeans_k12_s0` (the only `default = True` row). Justification and limitations: SPEC DEC-37, Known issues above.
7. **Modified Stage 3 test:** the `git diff` shows only the key-set assertion changed, from `== {_note, classification, calibration}` to "these three present, and nothing else except `clustering`". The original guarantees are intact (Stage 2/3 keys required, any unexpected key fails, `freeze` absent, `inputs` hash); calibration/classification content is checked by other tests. The audit found that the G-FREEZE adaptation list was **incomplete**. Now complete (7 items, Known issues).
8. **Threads:** `single_threaded()` limits OpenMP to 1 only inside its `with` block (8 → 1 → 8 verified). It is used only in the Stage 4 functions (`fit_pca`, `_fit_without_warnings`, `cluster_assignments`, `run_stage4`), never in the Stage 2/3 classifier paths (Stage 3 outputs remain byte-identical). The `threadpoolctl==3.8.0` pin equals the installed version; `pip check` is clean.
9. **Overwrite protection — defect found and fixed:** `run_stage4` called its rerun guard only *after* writing the models and CSVs. Reproduced on a temporary copy: a canonical rerun with a changed default raised `OverwriteError` but had already rewritten `clustering_registry.json` and `clustering_results.csv`. Fix: the guard now runs before any directory is created or file written. New check `test_canonical_rerun_with_changed_default_writes_nothing` (fails with the guard moved back; passes now). Settings, default and outputs are unchanged (canonical rerun byte-identical, 26 files). The freeze guards for Stages 2/3/4 pass (10 guard checks).
10. **Frozen state:** all 23 earlier artifacts byte-identical to HEAD; `config.json` `inputs` text byte-identical; `classification` and `calibration` equal to HEAD.
11. **Stage 5 support, all from saved files with no refitting:**
    - method/k/group selectors: `clusters.csv`, `cluster_groups.csv`
    - group lists, sizes and empty-group flags: `group` rows
    - five representatives with IDs: `representative` rows; text joined on `source_id`
    - category counts: `n_<category>`
    - Group-quality table (three ARIs, mean, observed MI, H(Y), shuffled mean, interval): `clustering_results.csv`
    - histograms: 100 values per setting in `shuffled_mi.csv`
    - default: `config.json` / registry
12. **Checks:** `pytest checks -q` → **179 passed**; `pip check` clean; `git diff --check` clean.
- Operational note: during the audit I accidentally ran `git stash push -- train_evaluate.py`. The stash content was verified identical to the working copy (`cmp`) and dropped; no work was lost and no commit or staging occurred.

## G-FREEZE verification (2026-11-26)
- **Before:** HEAD `9845393` = `origin/main`, clean; 179 passed; `pip check` clean; SHA-256 of 48 artifacts and `config.json` recorded. No `freeze` key, no `data/processed/test*`, no test rows existed (no earlier test evaluation).
- **Rehearsal:** `run_freeze` on a temporary copy, without opening any test content. It found one defect in my code: `_note` was regenerated after the payload was hashed, so verification failed. Fixed by hashing the final `determined` content.
- **Canonical freeze** → verified. Only `config.json` (wording + freeze record) and `models/clustering/clustering_registry.json` (justification text) changed; `models/freeze_manifest.json` is new.
- **Trial test evaluation** on a frozen copy, then the canonical run. The trial found a reporting defect: `n_raw_rows` came from the largest kept row index (2,960 instead of 3,080). Fixed before the canonical run. The trial results equal the canonical ones.
- **Integrity:**
  - `git diff --numstat`: 0 removed lines in the three result files; HEAD bytes are an exact prefix of each
  - added 628 / 1,920 / 26 test rows
  - every frozen file hash verified; clustering outputs byte-identical (the registry differs only in the approved justification text)
- **Independent recomputation** (scikit-learn accuracy/macro-F1/log-loss/precision-recall-F1/confusion, own binning and routing arithmetic, independent bootstrap): agreement within 2.2e-16; the bootstrap interval is identical.
- **Reproducibility (DEC-24):** `python train_evaluate.py --config config.json --stage verify` and the default `python train_evaluate.py --config config.json`:
  - verify the freeze
  - reproduce the test evaluation byte-for-byte
  - rerun Stages 3 and 4 into temporary folders and reproduce the frozen development results
- **Checks:** `pytest checks -q` → **201 passed** (202 after the DEC-39 completeness check was added in the clarification step):
  - 179 earlier, adapted as above
  - +1 development-prefix check in `test_calibration.py`
  - +21 in `checks/test_gfreeze.py`: freeze record, payload definition, 8 tampering cases, overwrite/refreeze refusal, CLI, test subset and audit, schemas and counts, review/bootstrap/mistakes, verify mode, mismatch-not-overwritten, no test access without a freeze, SW-02 (×2), documentation-only wording
- **Mutation checks:**
  - file-hash verification disabled → 2 tampering tests fail
  - a mismatch silently overwriting → the mismatch test fails
  - both restored (`cmp`)
- `pip check` clean; `git diff --check` clean.

## G-FREEZE clarifications (2026-11-26, after the student's approval in principle)
**Chronology of official test access (verified from the session record and the code):**
1. **Preflight (before the freeze):**
   - The existing check `checks/test_data.py:199` ran in the 179-check suite. It is the permitted Stage 1A structure check `verify_test_structure`: row count 3,080, labels within the 77, no empty text. It returns no messages, labels or distributions.
   - Otherwise only file names and sizes were listed. No test message was read.
2. **Two freeze rehearsals on temporary copies:**
   - The copies were made with `rsync --exclude data/raw`, so **the raw test file was not present** in them, and `run_freeze` reads no test content.
   - The first rehearsal failed its own verification (the `_note` ordering defect); the second verified.
3. **Canonical freeze, then `verify_freeze`:** passed. Payload `923dd1c1…`, manifest `adeb4884…`.
4. **Trial test evaluation:**
   - It ran on a copy made **after** step 3, so the copy contained the verified freeze record.
   - `run_test_evaluation` calls `verify_freeze` before its first raw-file access (code order: freeze check, then raw access).
   - **This is the first time official test messages were read.** It reported `n_raw_rows = 2960`.
5. **The 2,960 value was a reporting field only.** It was computed from the largest kept row index and fed no computation: not the metrics, the rule, the bootstrap, the mistakes or the run ID. The fix changed only that field; the trial copy was deleted.
6. **Canonical test evaluation:** the freeze was verified first. Results and run ID (`test-06de1b2430ad`) are identical to the trial; `n_raw_rows = 3080`.
7. **No scientific decision changed after step 3:**
   - `verify_freeze` passes today; the frozen payload hash still equals the value recorded at the freeze, and all 45 frozen files and the development prefixes are unchanged.
   - Code changes after the freeze touched only the test-evaluation reporting field, tests and documentation.

**Manifest integrity:** `verify_freeze` compares the SHA-256 of `models/freeze_manifest.json` with `determined.freeze.manifest_sha256` *before* reading the manifest, and raises `FreezeError` if it differs. `test_tampering_is_detected[manifest]` checks this.

**Historical Stage 3 note:** `determined.calibration.evaluation.official_test` ("not evaluated (G-FREEZE)") is kept unchanged, as the student instructed. It is part of the frozen Stage 3 record.

**Stage 6 restriction (DEC-39, student requirement 2026-11-26):** the agent must never read official test messages or test-derived results. `train_evaluate.TEST_DERIVED_FILES` lists:
- `data/raw/test.csv`, `data/processed/test.csv`, `data/processed/test_manifest.json`
- `results/test_duplicate_audit.csv`, `review_outcomes.csv`, `bootstrap.csv`, `bootstrap_resamples.csv`, `test_mistakes.csv`

`TEST_ROWS_IN_SHARED_FILES` marks the rows with `subset == 'test'` in `metrics.csv`, `predictions.csv`, `calibration.csv` and `review_outcomes.csv`.

The Stage 6 data-access layer must refuse all of these with `INVALID_SPLIT` *before opening* the file (DEC-26), and must filter out test rows when it reads the shared files. A Stage 6 check must spy on file opens to prove it. `test_test_derived_artifact_list_is_complete` keeps the list complete. (The ordinary Compare-models screen may show test results, MOD-07/TOOL-02; the agent may not.)

## G-FREEZE files (committed in `45c3744`)
- New:
  - `checks/test_gfreeze.py` (22 checks, incl. the DEC-39 completeness check), `docs/gfreeze_test_notes.md`, `models/freeze_manifest.json`
  - `data/processed/test.csv`, `data/processed/test_manifest.json`
  - `results/review_outcomes.csv`, `results/bootstrap.csv`, `results/bootstrap_resamples.csv`, `results/test_mistakes.csv`, `results/test_duplicate_audit.csv`
- Modified:
  - `train_evaluate.py`: shared row builders, freeze, test evaluation, verification, CLI
  - `config.json`: `determined` only — the approved wording and `freeze`
  - `models/clustering/clustering_registry.json`: the approved justification text
  - `results/metrics.csv`, `results/predictions.csv`, `results/calibration.csv`: test rows appended
  - tests: `checks/conftest.py`, `checks/test_models.py`, `checks/test_calibration.py`, `checks/test_clustering.py`
  - docs: `SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `docs/HANDOFF.md`, `ai_log.md`

## Stage 4 files (committed in `9845393`)
- New: `checks/test_clustering.py` (22 checks), `docs/stage4_clustering_notes.md`, `models/clustering/` (`pca.joblib`, 18 run models, `clustering_registry.json`), `results/clusters.csv`, `results/clustering_results.csv`, `results/clustering_runs.csv`, `results/shuffled_mi.csv`, `results/cluster_groups.csv`.
- Modified: `models.py`, `train_evaluate.py`, `requirements.txt` (pin `threadpoolctl==3.8.0`, already installed), `checks/test_calibration.py` (one assertion generalized), `config.json` (`determined` only), `SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `docs/HANDOFF.md`, `ai_log.md`.

## Stage 5 files (approved; uncommitted; the student stages and commits)
- New: `app.py`, `app_ui.py`, `app_data.py`, `app_charts.py`, `views/` (5 screens), `.streamlit/config.toml`, `assets/logo.svg`, `assets/mark.svg`, `checks/test_app.py`. No screenshots: the pre-redesign ones were deleted on the student's instruction.
- Modified (documentation only): `SPEC.md`, `ROADMAP.md`, `PROJECT_STATUS.md`, `README.md`, `docs/HANDOFF.md`, `ai_log.md`.
- No dependency was added; no frozen artifact, data, model or result changed.

## Next steps
1. Stage 5 is approved. The student stages, commits and pushes the files listed above (manually).
2. **Stage 6 — LLM analysis agent: NOT started; needs explicit approval and a provider decision (AMB-15).** It must implement the five tools with DEC-26/DEC-39 data-access refusal of all test-derived data, and replace the screen-5 placeholder.
3. Stages 7–8: NOT started.
