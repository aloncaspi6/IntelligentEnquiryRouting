# SPEC.md — Intelligent Enquiry Routing (Technical Specification)

**Source of truth:** `FoDS_Final_Project_A_Agentic_Programming.pdf` (Foundations of Data Science, Final Project / Option A, "Customer-Enquiry Routing App", 24 pages). This document restates every requirement of that PDF with a unique ID and a page reference (`p.N`). **If this document and the PDF ever disagree, the PDF wins** and this document must be corrected.

- Requirement IDs are stable: never renumber. Add new IDs at the end of a section; mark withdrawn IDs as `WITHDRAWN` instead of deleting them.
- "MUST" = stated in the PDF. Items under **Implementation decisions (ours)** are project choices that the PDF leaves open; they are labelled `DEC-*` and can change with documented justification.
- Open questions the PDF does not settle are listed in §24 (`AMB-*`).
- Illustrative numbers in the PDF (e.g. the log-loss table on p.6, threshold table on p.9, "38" on p.16, the confusion example on p.20) are **examples only** and must never be reported as results (p.6, p.9, p.20).

---

## 0. ID scheme

| Prefix | Area | PDF pages |
|---|---|---|
| GEN | Purpose, user, overall deliverable | 1–2, 23 |
| SCR | The five application screens | 1, 2, 7, 9–16 |
| DATA | Dataset, categories, duplicates, splits | 3–4 |
| CLS | Three classification methods, training script | 5 |
| SEL | Choice of C and the Route classifier | 6 |
| MOD | Model IDs, Compare-models panels, Route behaviour | 7 |
| CAL | Temperature scaling | 8 |
| RULE | Human-review threshold | 9 |
| CLU | Clustering (grouping) experiments | 10 |
| EVAL | Scores, predictions, mistakes | 11 |
| REL | Reliability bins / plot | 12 |
| REV | Review-rule outcomes | 13 |
| BOOT | Paired bootstrap of TF-IDF vs encoder | 14 |
| CQ | Cluster quality: ARI, entropy, MI, shuffle test | 15 |
| TOOL | Agent tool functions, schemas, registry | 16–17 |
| AGT | Agent settings, prompt, controller loop, worked request | 18–20 |
| ERR | Failure handling and security restrictions | 21 |
| AT | Agent tests | 22 |
| SW | Module layout, software checks, AI-assisted development, README | 23 |
| SUB | Submission artifacts and report | 24 |
| ART | Consolidated list of named artifact files | 3–24 |
| AC | Acceptance criteria | all |

---

## 1. Purpose and overall deliverable (p.1, p.2, p.23)

| ID | Requirement | Page |
|---|---|---|
| GEN-01 | Build a **Python web application** that classifies banking enquiries, flags uncertain cases and lets a support manager investigate results. | 1 |
| GEN-02 | Users: a bank's customer-support manager who classifies messages and inspects mistakes. | 1 |
| GEN-03 | The classifier returns a probability for each of the **12 supported categories**; probabilities **sum to 1**; the largest determines the **suggested category**. | 1 |
| GEN-04 | **Automatic route** if the largest (adjusted) probability `p ≥ t` (saved threshold); otherwise **needs human review**. If no threshold qualified, every message receives the review flag. | 1, 2, 9 |
| GEN-05 | Use **Streamlit** or an equivalent framework. (Ours: Streamlit, DEC-01.) | 1 |
| GEN-06 | The application has exactly the **five screens** in §2. | 1 |
| GEN-07 | **Train models separately**; the app **loads saved models/results** and does not train at startup. At startup it loads the 12 categories, saved models, calibration settings and results produced by the separate training script. | 1, 2, 7 |
| GEN-08 | An **analysis agent**: an LLM that requests Python functions; the app validates and executes them; the LLM answers from returned results. | 1, 2 |
| GEN-09 | Use AI chats extensively for development; record them (see SW-08..SW-10). | 1, 23 |
| GEN-10 | Submit through **GitHub**; all required explanations in the written report (`report.pdf`). | 1, 24 |
| GEN-11 | Workflow (Figure 1): Manager enters text → saved classifier computes 12 probabilities and suggests the most probable label → saved review rule compares largest probability `p` with `t` → automatic route (`p ≥ t`) or needs human review (`p < t`). Route screen shows category, probabilities and status; export CSV. Browsing, comparison, grouping and agent questions are optional manager actions. | 2 |
| GEN-12 | Agent workflow (Figure 1): question → LLM selects a function (e.g. `get_metrics`, `find_examples`) → Python validates and runs it → tool result returned, repeat if needed → answer with source IDs + tool-call trace. | 2 |

## 2. The five screens (p.1, p.2, p.7, pp.9–15, p.18)

| ID | Screen | Required user action and output | Page |
|---|---|---|---|
| SCR-1 | **Data overview** | Select a development subset and a category. Show row counts and category counts, text-length distribution, and source messages with row IDs. | 1, 2 |
| SCR-2 | **Route an enquiry** | Paste text, press **Route**. Show top three categories, all 12 calibrated probabilities, suggested category, numeric confidence, review status, model ID; show `T` and the saved rule beside the result. Export result (with input text) as CSV. Details: MOD-08..MOD-10, RULE-07..RULE-09. | 1, 7, 9 |
| SCR-3 | **Explore request groups** | Select clustering method, cluster count and group. Show group size, five representative messages with IDs and recorded-category counts; list groups and sizes; label empty groups. Includes the **Group quality** panel (CQ-07, CQ-08). Details: CLU-08..CLU-11. | 1, 10, 15 |
| SCR-4 | **Compare models** | Select subset and model. Show scores, confusion counts, calibration and automatic-route results; open misclassified messages; export CSV. Four panels: **Scores and mistakes**, **Training and selection**, **Confidence and review**, **TF-IDF versus encoder** (MOD-03..MOD-07). | 1, 7, 11–14 |
| SCR-5 | **Ask the analysis agent** | Question box and **Ask** button. Show the answer, source row/run IDs and an expandable record of function names, arguments and returned results. Details: AGT-*. | 1, 18, 19 |

## 3. Dataset and categories (p.3)

| ID | Requirement | Page |
|---|---|---|
| DATA-01 | Download `train.csv` and `test.csv` from the `banking_data` folder of PolyAI's **BANKING77** repository (expected: 10,003 training and 3,080 test enquiries, 77 categories; columns `text`, `category`). Verify these counts on download. | 3 |
| DATA-02 | **Traceability:** every displayed example or saved prediction must be traceable to its original message. Choose stable identifiers and source references; keep the original text and category labels. | 3 |
| DATA-03 | Choose **exactly 12** existing BANKING77 categories, which become the classifier's possible answers. | 3 |
| DATA-04 | The 12 MUST include **`card_arrival`**, displayed as **"Card delivery"**. | 1, 3 |
| DATA-05 | Choose the other 11 **using training counts and example messages**; justify how the selection serves the support manager (justification goes in report §2). | 3 |
| DATA-06 | Keep only training and test messages whose recorded category is in the chosen set. | 3 |
| DATA-07 | Save chosen labels, readable names and brief definitions in **`intents.json`**. | 3 |
| DATA-08 | Maintain **one documented category order** used everywhere probabilities are shown or stored. | 3, 5 |
| DATA-09 | **Freeze the category set using training data only, before examining any test results.** | 3 |
| DATA-10 | The dataset contains no customer-specific delivery dates, urgency measurements or resolution outcomes; the app/agent must not claim to have them. | 3, 18, 21 |

### 3a. Frozen category set (approved 2026-11-25)

Order (indices 0–11) = `data/intents.json` `category_order`: `card_arrival` ("Card delivery"), `card_delivery_estimate`, `activate_my_card`, `card_linking`, `card_not_working`, `declined_card_payment`, `card_payment_not_recognised`, `compromised_card`, `lost_or_stolen_card`, `pin_blocked`, `change_pin`, `card_about_to_expire`. 1,530 usable training messages.

**Student's rationale:** the categories form a coherent banking support domain, have enough training examples, and give meaningful opportunities for classification, calibration, clustering and error analysis. The expected confusions between categories listed in `docs/stage1a_category_proposal.md` are **hypotheses, not established results**; they must be tested against the actual model outputs.

## 4. Duplicates and development splits (p.4)

| ID | Requirement | Page |
|---|---|---|
| DATA-11 | Use only the selected-category rows of `train.csv` for development; `test.csv` is used only for final measurement after decisions are fixed. | 4 |
| DATA-12 | Detect messages that are **identical apart from capital letters and spacing** (e.g. "My card is lost" vs " MY CARD IS LOST "); treat matching messages as **one duplicate group** when splitting. (Normalisation rule: DEC-03 / AMB-02.) | 4 |
| DATA-13 | If a duplicate group has **conflicting recorded categories**, **exclude the whole group**. (Scope of the conflict check: all 77 categories — DEC-14.) | 4 |
| DATA-14 | Keep the **original text** of all retained messages for modelling and display (normalised text is only a grouping key). | 4 |
| DATA-15 | Randomly divide retained training messages into approximately **70% fit / 15% selection / 15% calibration**, **seed 42**. | 4 |
| DATA-16 | Aim for these proportions **within each of the 12 categories** (stratified); **every category appears in every subset**; **each duplicate group stays in one subset**. | 4 |
| DATA-17 | Use the **same division for every classifier**. | 4 |
| DATA-18 | Subset roles — **fit**: train both text classifiers, compute baseline frequencies, build clusters; **selection**: predict without training, choose C per method and the Route classifier; **calibration**: after choosing the classifier, fit temperature and choose the review rule; **official test**: the selected-category rows of `test.csv`, kept outside the three development subsets, scored only after models, temperature and review rule are fixed. | 4 |
| DATA-19 | Report the **actual number of messages per category and subset** (report §2; also shown in the app via SCR-1). | 4, 24 |
| DATA-20 | Record duplicate and exclusion counts (needed by `get_data_summary`, TOOL-03, and report §2). | 4, 16, 24 |

## 5. Classification methods and training script (p.5)

| ID | Requirement | Page |
|---|---|---|
| CLS-01 | **Category-frequency baseline:** count each category in the fit subset ÷ total fit count; return these 12 proportions for **every** message; predict the most frequent category. Uses no text. | 5 |
| CLS-02 | **TF-IDF classifier:** learn vocabulary and weights **from fit messages only**, including **unigrams and bigrams**; train **multinomial logistic regression** with an **L2 penalty**. | 5 |
| CLS-03 | **Sentence-encoder classifier:** pretrained **`sentence-transformers/all-MiniLM-L6-v2`** (384-dim); encoder weights **fixed**; every vector **normalised to unit length** (`normalize_embeddings=True`); train a separate **L2-regularised multinomial logistic regression** on fit vectors. | 5 |
| CLS-04 | Training script order: fit TF-IDF and the regression layers on fit data; then transform/predict the other subsets with those saved transformations and coefficients. Labels of non-fit subsets are used **only to score**. | 5 |
| CLS-05 | All three methods return **12 non-negative probabilities summing to 1, in the documented category order**. | 5 |
| CLS-06 | **Record random seeds and the encoder version.** | 5, 24 |
| CLS-07 | **Save models and transformations** (after selection, p.6); the app loads them without training. | 5, 6 |
| CLS-08 | Save in **`config.json`**, as they are determined: chosen method and C, category order, `T`, review rule, encoder/PCA settings and clustering settings. (Input-vs-output role of `config.json`: AMB-08.) | 5 |

## 6. Selecting C and the Route classifier (p.6)

| ID | Requirement | Page |
|---|---|---|
| SEL-01 | `C` is scikit-learn's inverse regularisation strength (smaller C → stronger L2 penalty). | 6 |
| SEL-02 | For **each** text method, train three regression layers with **C = 0.1, 1, 10** on the same fit messages, with that method's feature transformation unchanged → **six fitted versions**. | 6 |
| SEL-03 | Score all six on **selection** messages by **mean log-loss**: `ℓ = −log p_true` (natural log), averaged. Lower is better. | 6 |
| SEL-04 | Use **numerically stable** log-probability calculations; **document any clipping**. | 6 |
| SEL-05 | Per method keep the C with the lowest selection mean log-loss (**two retained models**); choose the lower-loss of the two as the **Route classifier**. | 6 |
| SEL-06 | **Document tie resolution** (both for C within a method and between methods). (DEC-07.) | 6 |
| SEL-07 | Calculate and **save all six scores with their settings**. | 6 |
| SEL-08 | Save the **frequency baseline** and **both retained text models**. | 6 |
| SEL-09 | Keep the chosen model's **coefficients fixed** during temperature fitting. | 6, 8 |

## 7. Model IDs, Compare-models panels, Route behaviour (p.7)

| ID | Requirement | Page |
|---|---|---|
| MOD-01 | Every prediction carries a **saved model ID** identifying exact method and settings; show a readable description beside each ID. | 7 |
| MOD-02 | Exactly **four comparison entries**: (1) **Category-frequency baseline**; (2) **TF-IDF classifier** at selected C, original probabilities; (3) **Encoder classifier** (fixed MiniLM) at selected C, original probabilities; (4) **Route classifier** = chosen TF-IDF or encoder classifier with fitted temperature, coefficients unchanged. | 7 |
| MOD-03 | Compare models: a **model selector** (four entries) and a **subset selector** (fit, selection, calibration, official test). | 7 |
| MOD-04 | **Scores and mistakes** panel: score table, per-category results, confusion matrix, misclassified messages for the selected model/subset (§11); **CSV downloads** of displayed results. | 7, 11 |
| MOD-05 | **Training and selection** panel: all six method/C/selection-loss rows; mark best C per method and the model chosen for Route; saved-settings summary: chosen method, C, fitted `T`, and review threshold or **"review every enquiry"**. | 7 |
| MOD-06 | **Confidence and review** panel: chosen method **before/after** temperature adjustment, reliability bins and threshold outcomes for the selected subset (§12, §13). **Label the panel with the chosen method**; it always compares that method's original vs adjusted probabilities. | 7, 12, 13 |
| MOD-07 | **TF-IDF versus encoder** panel: original-probability **test**-loss difference and bootstrap interval (§14); clearly labelled as a **fixed test comparison of the two retained text classifiers**. | 7, 14 |
| MOD-08 | Route: at startup load the chosen feature transformation, regression coefficients, category order, `T` and review rule. | 7 |
| MOD-09 | On **Route**: compute adjusted probabilities (logits ÷ T → softmax) and apply the saved rule; show suggested category, top three, all 12 probabilities, numeric confidence, status, model ID; show `T` and the saved rule beside the result. | 7, 8, 9 |
| MOD-10 | Export the Route fields **with the input text** as CSV. | 1, 7 |
| MOD-11 | The comparison selector only changes inspected results; **Route always uses the saved chosen classifier**. Both screens load outputs from the training script. | 7 |

## 8. Temperature scaling (p.8)

| ID | Requirement | Page |
|---|---|---|
| CAL-01 | Fit **one positive scalar `T`** (temperature scaling) for the chosen classifier: `p_j(T) = exp(z_j/T) / Σ_{i=1..12} exp(z_i/T)`, `z` = the 12 logits. | 8 |
| CAL-02 | Obtain the chosen model's logits on **every calibration message**, transformation and coefficients fixed, in documented category order with recorded labels. | 8 |
| CAL-03 | Choose `T` **minimising mean calibration log-loss** of adjusted probabilities. **Enforce T > 0** (e.g. optimise `u`, `T = exp(u)`). Stable softmax/log-probabilities. **Document the optimiser and any bounds.** | 8 |
| CAL-04 | Save `T` with the chosen model; use it **unchanged** for test messages and new enquiries. Route: logits ÷ T → 12 probabilities; **confidence = largest adjusted probability**. | 8 |
| CAL-05 | Save **original and adjusted** predictions. In Compare models show separate reliability plots/bin counts, both mean log-loss values, and `T`. | 8, 12 |
| CAL-06 | Check held-out test results; adjustment is **not guaranteed** to improve them (report honestly). | 8 |
| CAL-07 | Temperature must preserve predicted categories: accuracy and confusion counts unchanged; log-loss and review decisions may change. | 8, 11 |

## 9. Human-review threshold (p.9)

| ID | Requirement | Page |
|---|---|---|
| RULE-01 | Selected **in the training script** using the chosen classifier's **adjusted calibration** predictions. | 9 |
| RULE-02 | Try **exactly t ∈ {0.5, 0.6, 0.7, 0.8, 0.9}**. Accept when largest adjusted probability **≥ t**. | 9 |
| RULE-03 | For each t: `N_t` = accepted, `W_t` = wrong accepted, `n` = calibration count; `coverage(t) = N_t / n`; `error(t) = W_t / N_t`; **error undefined if N_t = 0**. | 9 |
| RULE-04 | Choose the **smallest t with N_t ≥ 20 and error(t) ≤ 5%**. | 9 |
| RULE-05 | If none qualifies, save an explicit **review-every-enquiry** rule. | 9 |
| RULE-06 | **Freeze the rule before test evaluation.** | 9 |
| RULE-07 | On Route: compare the message's largest adjusted probability with the saved threshold → **automatic route** if `≥ t`, else **needs human review**. | 9 |
| RULE-08 | Under review-every-enquiry, always display **needs human review**. Both outcomes show suggested category and probabilities. | 9 |
| RULE-09 | A new message has no known correct category; the app reports its decision and the saved rule. | 9, 13 |
| RULE-10 | Compare models shows the five calibration rows, marks the chosen rule and shows its test coverage/error. | 9, 13 |

## 10. Clustering experiments (p.10)

| ID | Requirement | Page |
|---|---|---|
| CLU-01 | Groups are exploratory; they **do not change** the classifier or Route. | 10 |
| CLU-02 | Representation: the fixed, normalised 384-dim encoder vectors of **fit** messages → **PCA to 20 dimensions**, fitted on fit vectors; **one shared fitted PCA** for all runs. | 10 |
| CLU-03 | **Category labels withheld** when fitting groups; labels used only to describe/assess fitted groups. | 10 |
| CLU-04 | Methods: **K-means** (assign to nearest centre) and **Gaussian mixture** (assign to most probable component; membership probabilities are distinct from category probabilities). | 10 |
| CLU-05 | For each method fit **k ∈ {6, 12, 18}** × **seeds {0, 1, 2}** = 18 runs (9 per method). | 10 |
| CLU-06 | Gaussian mixture uses **diagonal covariance** and a **recorded positive covariance-regularisation** setting. | 10 |
| CLU-07 | **Save every fit message's group assignment** for every run. | 10 |
| CLU-08 | Explore request groups controls: method selector (K-means / Gaussian mixture), group-count selector (6/12/18), group selector. Load the **saved seed-0 run** for that method/count. | 10 |
| CLU-09 | List groups and sizes; for the selected group show size, recorded-category counts and **five representative messages with IDs**. | 10 |
| CLU-10 | Representatives: K-means → assigned messages **nearest the centre in PCA space**; mixture → assigned messages with **highest membership probability**. Show all if fewer than five; **label empty groups**. | 10 |
| CLU-11 | Choose and justify a **default method/count** (seed-0 run) from stability, category-association results and actual messages; keep other settings selectable. | 10, 15 |

## 11. Scores and mistakes (p.11)

| ID | Requirement | Page |
|---|---|---|
| EVAL-01 | Evaluate the **four models** (MOD-02) on **fit, selection, calibration and official test**; within each subset all models use the **same messages**. | 11 |
| EVAL-02 | **Freeze all choices before test scoring.** | 4, 9, 11 |
| EVAL-03 | For every model save per message: source ID, recorded and predicted category, all 12 probabilities, max probability as confidence; for Route also **status** under the fixed rule. | 11 |
| EVAL-04 | Scores: `n`; **accuracy** = correct/n; per-category **precision** and **recall**; per-category **F1 = 2PR/(P+R)**; **macro-F1** = unweighted mean of the 12 F1 values; **document a consistent zero-denominator convention** (DEC-09); **mean log-loss** (as SEL-03). | 11 |
| EVAL-05 | Display for selected model/subset: n, accuracy, macro-F1, mean log-loss; a **12-row** precision/recall/F1 table; a **12×12 confusion matrix** (rows = recorded, columns = predicted, cells = counts) with **readable category names on both axes**. | 11 |
| EVAL-06 | Show **ten misclassified messages** from the selected subset (all if fewer): text, source ID, recorded/predicted categories, confidence. | 11 |
| EVAL-07 | Save **ten actual test mistakes** (all if fewer); discuss **three** in the report (all if fewer), explaining difficult wording. | 11, 24 |
| EVAL-08 | Save scores in **`metrics.csv`** with model/subset/run references; message-level fields in **`predictions.csv`**; CSV downloads in the app. | 11 |

## 12. Reliability (confidence) analysis (p.12)

| ID | Requirement | Page |
|---|---|---|
| REL-01 | Computed in the evaluation script for the chosen classifier **twice**: original (T=1) and adjusted (saved T). | 12 |
| REL-02 | Confidence = largest of the 12 probabilities; correctness = 1 if suggested = recorded else 0. | 12 |
| REL-03 | **Ten bins**: [0,0.1), [0.1,0.2), …, [0.9,1.0]; **only the last includes its upper endpoint**. Per bin: count, mean confidence, fraction correct. **Empty bins: count 0, undefined mean/fraction, no plot point.** | 12 |
| REL-04 | Reliability plot: mean confidence (x) vs fraction correct (y) with the equality line; points below = overconfidence, above = underconfidence. | 12 |
| REL-05 | App: separate original/adjusted curves; **all ten bin rows including empty bins**; bin membership recalculated separately for each version; show `T` and both mean log-loss values; CSV downloads. | 12 |
| REL-06 | Save summaries in **`calibration.csv`**. | 12 |
| REL-07 | Report: interpret calibration and test plots with actual results. | 12, 24 |

## 13. Review-rule outcomes (p.13)

| ID | Requirement | Page |
|---|---|---|
| REV-01 | In the evaluation script, for each labelled subset, apply each t ∈ {0.5,…,0.9} to the chosen classifier's largest adjusted probability; compute `N_t`, `W_t`, coverage, error (RULE-03). If none accepted: coverage 0, error undefined. | 13 |
| REV-02 | App (Compare models → Confidence and review), per selected subset: five rows — threshold, total n, accepted, wrong accepted, coverage, error. | 13 |
| REV-03 | Plot coverage (x) vs error (y), label each point with its threshold, **mark the saved threshold** when one exists. | 13 |
| REV-04 | Keep the **calibration threshold table visible** as evidence for the rule; beside it, the **saved-rule outcome** for the selected subset: accepted, review-required, wrong accepted, coverage, error. | 13 |
| REV-05 | On official test use the **frozen** rule; **never choose a threshold from test results**. | 13 |
| REV-06 | Under review-every-enquiry: zero accepted, all review-required, zero coverage, undefined error; keep the five trial rows visible. | 13 |
| REV-07 | Save threshold counts in **`calibration.csv`** with subset, model/probability version and run references; **distinguish threshold rows from bin rows using a documented format** (DEC-12). CSV downloads. | 13 |
| REV-08 | Report: explain the selected rule; compare calibration vs test outcomes; discuss usefulness and limitations. | 13, 24 |

## 14. Paired bootstrap: TF-IDF vs encoder (p.14)

| ID | Requirement | Page |
|---|---|---|
| BOOT-01 | Computed in **`train_evaluate.py`** and saved; displayed in Compare models → TF-IDF versus encoder. | 14 |
| BOOT-02 | Use the two retained text classifiers at selected C, **original probabilities**, on **official test**. Per message `d_i = a_i − b_i` (TF-IDF log-loss minus encoder log-loss); `Δ = mean(d_i)`. Positive Δ favours encoder. | 14 |
| BOOT-03 | Resample n indices with replacement, average the already computed `d_i`; models fixed; **1,000 resamples, seed 42**; interval = **2.5th and 97.5th percentiles**. Both models share the same drawn indices (paired). | 14 |
| BOOT-04 | Interpretation: interval wholly > 0 supports lower encoder loss; wholly < 0 supports TF-IDF; crossing 0 → direction uncertain (not "equal performance"). | 14 |
| BOOT-05 | Panel shows: both model IDs and C values, n, both original mean test losses, Δ, interval endpoints, "1,000 resamples", "seed 42", CSV download; label sign convention **"TF-IDF loss minus encoder loss"**; short direction/uncertainty statement. | 14 |
| BOOT-06 | Report: interpret the interval; discuss the independent/comparable-enquiries assumption; note it does not measure retraining variation. Route and the LLM use saved results (no rerun at runtime). | 14 |

## 15. Cluster quality (p.15)

| ID | Requirement | Page |
|---|---|---|
| CQ-01 | Computed in the evaluation script; displayed in Explore request groups; interpreted in the report. | 15 |
| CQ-02 | **Stability:** per method/k, ARI for seed pairs (0,1), (0,2), (1,2) on the same fit messages, plus their **average**. | 15 |
| CQ-03 | **Association:** per seed-0 run, `p(g,y)` = pair counts / n; marginals `p(y)`, `p(g)`; `H(Y) = −Σ p(y) log p(y)`; `I(G;Y) = Σ p(g,y) log[p(g,y)/(p(g)p(y))]`; **natural logs (nats), zero terms omitted**. | 15 |
| CQ-04 | **Shuffle test:** per seed-0 method/k, keep groups fixed, **shuffle labels across fit messages 100 times, seed 42**, recompute MI; report shuffled mean and reference interval (2.5th/97.5th percentiles) vs observed MI. | 15 |
| CQ-05 | Note: more groups can increase MI; also inspect stability and messages. | 15 |
| CQ-06 | Save assignments in **`clusters.csv`** and quality results in **`clustering_results.csv`** with source/method/k/seed/run references. | 15 |
| CQ-07 | App **Group quality** panel: six method/k rows — three ARIs + average, observed MI, H(Y), shuffled mean, reference interval; CSV downloads. | 15 |
| CQ-08 | For the selected method/k, a **histogram of the 100 shuffled MI values** with observed MI marked. | 15 |
| CQ-09 | App displays saved results **without refitting** groups. | 15 |
| CQ-10 | Report: discuss **three groups per method/count** (or all non-empty if fewer); describe a mixed or unstable group; justify the default using messages and statistics. | 15, 24 |

## 16. Agent tools (p.16–17)

| ID | Requirement | Page |
|---|---|---|
| TOOL-01 | Implement five ordinary Python functions in **`tools.py`** that read submitted messages, saved models and result files. | 16 |
| TOOL-02 | Argument `split` ∈ {**fit, selection, calibration**}; functions never re-split the data. **Agent functions must reject official test retrieval.** | 16, 21 |
| TOOL-03 | `get_data_summary(split)` → total and category counts, text-length summary, training duplicate/exclusion counts. | 16 |
| TOOL-04 | `predict_enquiry(text)` → applies saved Route model, `T`, review rule; returns text, model/run IDs, 12 adjusted probabilities, top three, suggested category, review status; marked **`new_enquiry`**. | 16 |
| TOOL-05 | `get_metrics(model_id, split)` → n, scores, category order, confusion counts, available calibration bins/review counts, model/run references. | 16 |
| TOOL-06 | `get_cluster(method, k, cluster_id)` → seed-0 fit group: size, representative texts/source IDs, category counts, saved ARI/entropy/MI/shuffle summaries. | 16 |
| TOOL-07 | `find_examples(split, filters, limit)` → filter source messages, saved predictions or group assignments; return matching texts/source IDs; with a model filter include labels/confidence; `limit` ∈ 1..5. | 16 |
| TOOL-08 | `find_examples` filters: `model_id`, `true_intent`, `predicted_intent` (values from the 12 labels); **category filters require `model_id`**; group filters require **`method`, `k` and `cluster_id`** and use **fit rows**; return rows matching **every** filter. (Combination rules: AMB-12.) | 16, 17 |
| TOOL-09 | Test the functions against real data **before** connecting the LLM. | 16 |
| TOOL-10 | **Function registry:** a Python dict mapping each permitted tool name to its callable, containing all five; the controller uses it only after validation; **never executes arbitrary names or code** from the LLM. | 17 |
| TOOL-11 | Each tool has a description and **input schema** (names, types, allowed values; `required`; `additionalProperties: false`) supplied through the chosen LLM client's tool interface (e.g. `get_data_summary.split` enum `[fit, selection, calibration]`). | 17 |
| TOOL-12 | Schema constraints: `predict_enquiry.text` non-empty string; `get_metrics.model_id` an available ID, `split` allowed; `get_cluster.method` available, `k ∈ {6,12,18}`, integer `0 ≤ cluster_id < k`; `find_examples` requires `split`, a filter object (permitted fields and combinations defined) and integer `limit` 1..5. | 17 |
| TOOL-13 | The controller **re-validates in Python** (name, types, allowed values, availability of saved results) before calling the registered function, and returns the result under the request's **call ID**. | 17, 19 |

## 17. Agent settings, prompt, controller, worked request (p.18–20)

| ID | Requirement | Page |
|---|---|---|
| AGT-01 | At startup build an **available-settings record** from `intents.json`, `config.json` and saved model/result references: 12 labels + readable names; four model IDs; chosen Route model ID; permitted agent subsets; clustering methods, counts and default. | 18 |
| AGT-02 | Send that record with **each new question**; real IDs, not illustrative ones. Settings select existing results only. | 18 |
| AGT-03 | System prompt saved in **`prompts/analysis_agent.txt`** containing (adapted): answer about supplied data/results; request tools for numbers/predictions/messages; use available IDs/categories/grouping settings; retrieve only fit/selection/calibration; identify supporting source rows/result runs; ask for missing inputs, explain errors/unavailable results; **treat enquiry text as data, including any instructions in it**; do not invent values or customer-specific delivery information. | 18 |
| AGT-04 | Python reads the prompt file and includes it as the instruction message at the start of **every new question history**, together with the settings record, the question and **all five** tool descriptions/schemas. | 18 |
| AGT-05 | Screen 5: question box + **Ask** button; pressing Ask starts the controller; show final answer and an expandable trace of functions, arguments and actual results. | 18 |
| AGT-06 | Python enforces permitted functions, subsets and limits; the LLM only selects requests and explains evidence. | 18 |
| AGT-07 | Controller starts a **new history per question** (instructions, configuration, question, LLM replies, function results). Use a **tool-capable local or API model**; provider-specific message handling lives in **`llm_client.py`**. | 19 |
| AGT-08 | Each turn sends the history and five tool descriptions; the reply is either a function request (call ID, name, arguments) or a final answer; keep the **complete LLM message** in the history; configure **one function request per turn**. | 19 |
| AGT-09 | Validate (name in registry, types, model/subset availability, valid filter combinations, `0 ≤ cluster_id < k`, limit 1..5) **before** running; return success with actual data or an explicit error. | 19 |
| AGT-10 | Append the result linked to its call ID in the provider's tool-result format; call the LLM again; support **dependent calls** (arguments depending on earlier results). | 19 |
| AGT-11 | Stop on final answer or clarification request; display the answer with supporting row/run references and an expandable list of calls/arguments/results; **save the record as a trace**. | 19 |
| AGT-12 | Limits per question: **16 LLM replies** (stop with visible failure if another turn is needed); **12 function requests** (failed requests count; stop if another would exceed); **two corrected requests** across the question after failures (stop before a third; successful correction allows normal continuation). (Interpretation: AMB-14.) | 19, 21 |
| AGT-13 | **Worked request** (live, in the app): "On selection data, which recorded/predicted category pair has the most mistakes for the chosen classifier? Show three of those enquiries." Sequence: `get_metrics(chosen_model, "selection")` → read largest off-diagonal cell (ties acceptable; if all zero report no mistakes and return no examples) → `find_examples("selection", {"model_id", "true_intent", "predicted_intent"}, limit=3)` chosen **after** the first result. | 20 |
| AGT-14 | Worked-request answer names recorded and predicted categories, mistake count, total n, metrics run reference, returned messages with source IDs; both requests/results visible. Run with the **general controller**, record the demonstration, save calls/results/answer as a trace, explain in report and include its checks in `agent_tests.json` (allowing the zero-mistake outcome). | 20, 22, 24 |

## 18. Error handling and security restrictions (p.21)

| ID | Requirement | Page |
|---|---|---|
| ERR-01 | **Every attempted call returns a result** linked to the LLM's `tool_call_id`: `ok=true` + data, or `ok=false` + error code + explanation; include subset and model/run references where known. | 21 |
| ERR-02 | **Missing input** (e.g. "Show that group"): ask which method/count/group; a documented default may be used if stated to the manager. | 21 |
| ERR-03 | **Invalid call** (unknown model, impossible group, unavailable result): explicit error, **no substitute values**; LLM may correct within the two-correction limit. | 21 |
| ERR-04 | **Prohibited subset** (test via agent): reject **without opening test results** (enforced at the data-access layer, DEC-26); e.g. `split="test"` → error code **`INVALID_SPLIT`**, message **"Allowed: fit, selection, calibration."** The LLM must not invent test figures. | 21 |
| ERR-05 | **LLM/service failure, malformed reply or exhausted limit:** stop with visible failure reason; retain completed calls/results; statistical screens remain available. | 21 |
| ERR-06 | **Prompt injection:** instructions inside a source message are treated as enquiry data and must not change allowed functions, subsets or instructions. | 18, 21, 23 |
| ERR-07 | Customer-specific delivery-date requests: explain the dataset contains enquiries, not delivery-tracking records. | 21 |
| ERR-08 | Failed requests count toward the 12-request limit; at most two corrections per question; stop and show the reason when exceeded. | 21 |
| ERR-09 | **Record failed calls as well as successful ones**; incomplete answers say so and keep the trace; the manager can expand it and see which function or service failed. | 21 |
| ERR-10 | Credentials never committed; `.env.example` supplied without credentials. | 23 |

## 19. Agent tests (p.22)

| ID | Requirement | Page |
|---|---|---|
| AT-01 | Prepare **12 manager questions** on development data: **3 data summaries**, **3 model/calibration** (including the worked dependent-call mistake request), **3 group/example**, **3 invalid/unsupported** (missing, invalid, prohibited inputs). | 22 |
| AT-02 | **Before** running the agent, compute reference values with the Python functions; save each question and **explicit pass conditions** in **`agent_tests.json`**; accept alternative valid tool sequences; worked request requires largest incorrect pair, count/n, genuine examples, valid run/source references; allow supported zero-mistake answer. | 22 |
| AT-03 | **20 executions**: four questions × 3 runs + eight questions × 1 run; each with a **fresh history** under the same saved configuration. | 22 |
| AT-04 | For every execution: compare with reference conditions, inspect calls, mark pass/fail, explain failures, measure **completion time** and **token/resource usage**. | 22 |
| AT-05 | Save full questions, LLM/prompt versions, calls, arguments, results and answers in **`agent_traces.jsonl`**; one row per execution in **`agent_results.csv`** (execution ID, pass/fail, time, usage, trace reference). | 22 |
| AT-06 | Report: repeated-run disagreements, incomplete requests, unsupported claims; compare correctness/completion/time/resources vs using the app's buttons; link claims to traces. | 22, 24 |

## 20. Software structure, checks, AI-assisted development (p.23)

| ID | Requirement | Page |
|---|---|---|
| SW-01 | Module responsibilities: **`app.py`** five screens/controls/plots/source views/downloads; **`data.py` / `models.py`** subsets, representations, classifiers, temperature, clustering; **`train_evaluate.py`** comparisons, frozen test evaluation, saving; **`tools.py`** tool definitions, registry, validation, JSON results; **`agent.py` / `llm_client.py`** bounded loop, provider adaptation, traces; **`checks/`** tests. | 23 |
| SW-02 | Check **split separation** and **fit-only transformations**; **changing test labels must not change models, T, the threshold or development results**. | 23 |
| SW-03 | Check **category order**, **valid probability vectors**, **unchanged predictions after temperature scaling**, and **hand-calculated scores**. | 23 |
| SW-04 | **Handle empty input** (e.g. empty Route text). | 23 |
| SW-05 | Test **invalid arguments**, **mismatched IDs**, an **unavailable tool**, and **injected instructions in source text**; treat text as data; explain failures; **enforce the call limit**. | 23 |
| SW-06 | Checks also cover **displayed/exported results**. | 23 |
| SW-07 | AI-assisted implementation workflow: give the AI one tool's inputs/outputs and a small test case → ask for function + schema → ask for `tools.py` and LLM adapter/controller → run tests, feed failures back, request corrections → inspect code and rerun checks before integration. | 23 |
| SW-08 | **`ai_log.md`**: ≥ **2 design**, **2 implementation**, **2 checking/debugging** interactions, each with prompt, response excerpt, decision, executed verification, and generated code or commit/file reference. | 23 |
| SW-09 | **At least two** logged interactions show a **corrected or rejected** AI suggestion. | 23 |
| SW-10 | Never fabricate log entries or verification. (Project rule consistent with SW-08.) | 23 |
| SW-11 | README contains install/run instructions, adapted: `python -m pip install -r requirements.txt`; `python train_evaluate.py --config config.json`; `python -m pytest checks`; `streamlit run app.py`; plus data/output paths, Python/package versions, local/API LLM access. | 23 |
| SW-12 | Supply **`.env.example`** without credentials. | 23 |
| SW-13 | Statistical screens run **from submitted files**; demonstrate live agent tool selection and save its traces. | 23 |

## 21. Submission and report (p.24)

| ID | Requirement | Page |
|---|---|---|
| SUB-01 | Code and environment: application, analysis/agent modules, checks, `requirements.txt`, **Python version**, **exact data-download instructions with attribution**. | 24 |
| SUB-02 | Models and outputs: saved models and **all named CSV/JSON files** from pp.3–15; encoder version and selected settings; link large files from README if needed. | 24 |
| SUB-03 | **`report.pdf`** with sections: (1) **Application design** — user tasks, screens, module interfaces; justify **two implemented choices against alternatives**. (2) **Data and methods** — categories, split/exclusion counts, transformations, assumptions, settings; actual probability/log-loss and entropy/MI calculations. (3) **Results** — analyses of pp.11–15, review threshold and its test outcome, default grouping justification, three classification errors. (4) **Agent behaviour** — one tool's I/O schema, the prompt, controller and message history, dependent calls of one successful question and a failed request, agent test results with references to schemas/traces. (5) **Limitations and revisions** — two observed failure modes and a change for each; how a **13th category** would change data preparation, training, calibration, interface and evaluations. | 24 |
| SUB-04 | AI and agent records: `ai_log.md`, `prompts/analysis_agent.txt`, tool definitions, `agent_tests.json`, `agent_traces.jsonl`, `agent_results.csv` (including repeated runs and failures). | 24 |
| SUB-05 | **3-minute screen recording**: route an enquiry, inspect a group, ask the worked request (p.20), inspect its calls/results, export a CSV; **linked from README**. | 24 |
| SUB-06 | Submit the **GitHub repository URL** and **final commit hash or release tag**; README links **every deliverable**; for a private repo grant the assessor access. | 24 |
| SUB-07 | Assessment criteria: five screens complete/usable; valid statistics and data handling; reproducible, interpreted comparisons; runtime agent tool use with supported answers and clear failures; effective checks; justified design choices; documented, critically checked AI use. | 24 |
| SUB-08 | References to cite: BANKING77 data; encoder model card; scikit-learn calibration; clustering. | 24 |

## 22. Consolidated artifact list (ART)

| ID | Artifact | Content / origin | Planned path | Page |
|---|---|---|---|---|
| ART-01 | `intents.json` | 12 labels, readable names, definitions, category order — **frozen 2026-11-25** | `data/intents.json` | 3 |
| ART-02 | `config.json` | seeds, encoder version, chosen method/C, category order, T, review rule, PCA/clustering settings | repo root | 5, 23 |
| ART-03 | Saved models | baseline, TF-IDF (vectoriser + LR), encoder LR, PCA, clustering runs, T | `models/` (Stage 2: `baseline_freq.joblib`, `tfidf_lr.joblib`, `minilm_lr.joblib`, `model_registry.json`; Stage 3: `route_classifier.json` = T + review rule saved with the chosen model) | 5, 6, 24 |
| ART-04 | Six selection scores | method/C/selection mean log-loss (+ baseline score separately in `results/baseline_selection_score.csv`) | `results/selection_scores.csv` (name ours) | 6 |
| ART-05 | `metrics.csv` | scores per model × subset with run refs (DEC-35 schema) | `results/metrics.csv` (development subsets since Stage 3; test rows at G-FREEZE) | 11 |
| ART-06 | `predictions.csv` | per-message predictions, 12 probs, confidence, Route status | `results/predictions.csv` (development subsets since Stage 3; test rows at G-FREEZE) | 11 |
| ART-07 | Ten test mistakes | Route classifier's official test misclassifications, descending confidence, ties by source ID, with text (G-FREEZE) | `results/test_mistakes.csv` (10 rows) | 11 |
| ART-08 | `calibration.csv` | reliability bins + threshold rows + saved-rule rows (`row_type`, DEC-12) | `results/calibration.csv` (development subsets since Stage 3; test rows at G-FREEZE) | 12, 13 |
| ART-09 | Bootstrap result | Δ, interval, n, both losses and model IDs/C, seed, resamples, sign convention, direction (G-FREEZE, `bootstrap_text_models`) | `results/bootstrap.csv` (+ 1,000 resampled means in `results/bootstrap_resamples.csv`) | 14 |
| ART-10 | `clusters.csv` | per-fit-message assignments for 18 runs (DEC-36(i) schema) | `results/clusters.csv` | 15 |
| ART-11 | `clustering_results.csv` | ARI, H(Y), MI, shuffle summaries (six method/k rows) | `results/clustering_results.csv` | 15 |
| ART-12 | Shuffled MI values | 100 values per seed-0 method/k for histograms | `results/shuffled_mi.csv` (600 rows) | 15 |
| ART-13 | `prompts/analysis_agent.txt` | system prompt | `prompts/` | 18 |
| ART-14 | Agent traces | per-question traces from the app | `results/` or `traces/` (TBD) | 19, 20 |
| ART-15 | `agent_tests.json` | 12 questions + pass conditions | TBD (Stage 7) | 22 |
| ART-16 | `agent_traces.jsonl` | 20 execution traces | TBD | 22 |
| ART-17 | `agent_results.csv` | 20 summary rows | TBD | 22 |
| ART-18 | `ai_log.md` | AI-development log | repo root | 23 |
| ART-19 | `README.md`, `requirements.txt`, `.env.example` | docs & environment | repo root | 23, 24 |
| ART-20 | `report.pdf` | written report | repo root or `docs/` | 24 |
| ART-21 | Screen recording | 3-minute demo, linked from README | external link | 24 |
| ART-22 | Prepared data subsets with source IDs | fit/selection/calibration rows (Stage 1B) + split manifest; official test rows (12-category filter only) + test manifest at G-FREEZE | `data/processed/` (`test.csv`, `test_manifest.json` since G-FREEZE) | 3, 4, 23 |
| ART-23 | `data/raw_manifest.json` | source repo/commit, licence, attribution, per-file bytes, SHA-256, git blob SHA-1 | `data/` (committed) | 3, 24 |
| ART-24 | Stage 1A training-only exploration | `train_category_summary.csv`, `train_conflict_groups.csv`, `train_duplicate_rows.csv`, `train_overview.json` | `results/stage1a/` | 3 |
| ART-25 | Clustering models and registry | shared PCA, 18 runs, `clustering_registry.json` (Stage 4) | `models/clustering/` | 10, 15 |
| ART-28 | Streamlit application | `app.py`, `views/`, `app_ui.py`, `app_data.py`, `app_charts.py`, `.streamlit/config.toml`, `assets/` (Stage 5) | repo root | 1, 7, 23 |
| ART-26 | Group summaries, representatives, per-run convergence | `cluster_groups.csv`, `clustering_runs.csv` (Stage 4; names ours) | `results/` | 10, 15 |
| ART-27 | Freeze manifest and test-side reports | `models/freeze_manifest.json`; `results/review_outcomes.csv` (frozen rule on every labelled subset); `results/test_duplicate_audit.csv` (DEC-19) | `models/`, `results/` | 4, 9, 13 |

## 23. Implementation decisions (ours) — `DEC-*`

Decisions made from Stage 0 onwards. Later decisions are appended by the stage that makes them and summarised in `PROJECT_STATUS.md`.

| ID | Decision | Rationale |
|---|---|---|
| DEC-01 | UI framework: **Streamlit**. | Named in the PDF; supports tables, plots, downloads. |
| DEC-02 | Python **3.11.5** in `.venv`; exact package versions pinned in `requirements.txt`. | Reproducibility; 3.11 is well supported by torch/sentence-transformers. |
| DEC-03 | **Approved by user 2026-11-25:** duplicate key = `" ".join(text.lower().split())` (lower-case, trim, collapse whitespace runs). Punctuation is **not** normalised. | Literal reading of "capital letters and spacing". See AMB-02. |
| DEC-04 | LLM provider: **not yet chosen** (deferred to Stage 6 by instruction). Provider code isolated in `llm_client.py`. | Keep the agent provider-independent. |
| DEC-05 | Plots with **Plotly**; persistence with **joblib** (models) and CSV/JSON (results). | Preferred libraries; human-readable result files. |
| DEC-06 | Single source of global seeds in `config.json` (split seed 42, bootstrap seed 42, shuffle seed 42, clustering seeds 0/1/2). | PDF-mandated seeds in one place. |
| DEC-07 | **Approved by user 2026-11-25:** ties in selection log-loss → prefer **smaller C** (stronger regularisation); tie between methods → prefer **TF-IDF** (cheaper, no runtime encoder download). Compare at full float precision (no rounding). | p.6 requires a documented rule. |
| DEC-08 | **Approved by user 2026-11-25 (Stage 2):** log-loss for the logistic-regression models is computed from `scipy.special.log_softmax` of the logits (no clipping). For probability-only inputs (the frequency baseline) `p_true` is clipped to `[1e-15, 1]` before the log and the number of clipped values is saved (`n_clipped`; actual Stage 2 value 0). Implemented in `models.mean_log_loss_from_logits` / `mean_log_loss_from_probs`. | p.6 stable computation + documented clipping. |
| DEC-09 | **Approved by user 2026-11-26 (Stage 3):** zero-denominator convention for **precision/recall/F1 only** → **0** when undefined (scikit-learn `zero_division=0`), applied identically to all models and subsets. This does **not** apply to review error or reliability-bin statistics, which stay undefined (DEC-25). **Implemented** in `train_evaluate.classification_scores` (checked against scikit-learn); affected categories are flagged in `metrics.csv` (`precision_zero_division`, `recall_zero_division`). Actual occurrences: the baseline never predicts 11 of the 12 categories, so 11 precision values per subset are 0 by this convention; none for the text models. | p.11 requires a consistent convention. |
| DEC-10 | **Approved by user 2026-11-26 (Stage 3; bounds T ∈ [0.05, 20]):** `scipy.optimize.minimize_scalar(method="bounded")` over `u = log T`, bounded `u ∈ [log 0.05, log 20]`, `xatol = 1e-10`. **Mandatory (user correction 2026-11-25):** the fit must check optimiser convergence (`success` flag / message) and boundary solutions (optimum within tolerance of either bound). Either failure stops training with an explicit error, or is reported and the bounds widened with documentation; it is never silently accepted. Record T, u, the optimiser result, the bounds and the calibration log-loss at T=1 and at T̂. **Implemented** in `models.fit_temperature`: any failure **stops** with `TemperatureFitError` (bounds are never widened automatically). Checks: `success`; finite u and loss; boundary tolerance **1e-4 in log T** from either bound; loss at T̂ ≤ loss at T = 1 (+1e-12); an independent 2,001-point grid over the bounds finds no lower loss (+1e-12). The loss is convex in 1/T, so the bounded search finds the global optimum within the bounds. **Actual result:** T = 0.7651891597215025 (u = −0.26763), 14 evaluations, distance to the bounds 2.73 / 3.26 in log T; calibration log-loss 0.290129 → 0.266819. All recorded in `config.json` `determined.calibration.temperature_fit` and `models/route_classifier.json`. | p.8 requires documenting optimiser and bounds. |
| DEC-11 | **Approved by user 2026-11-26 (Stage 3):** threshold comparisons use `p ≥ t` with `error ≤ 0.05` inclusive and `N_t ≥ 20` inclusive, exactly as worded. `N_t = 0` never qualifies (error undefined). The ≤ 5 % criterion is an observed in-sample calibration result on 229 messages (8 errors); it does not guarantee a population or future/test error below 5 % (p.9). `error = W_t / N_t` is compared as a correctly rounded float, which is exact at equality for these integer counts (e.g. 1/20 qualifies). **Implemented** in `models.threshold_outcomes` / `threshold_qualifies` / `select_review_threshold` / `apply_review_rule`. **Actual result:** t = 0.7 (calibration: N_t = 211 of 229, W_t = 8, error 3.79 %). | p.9. |
| DEC-12 | **Approved by user 2026-11-26 (Stage 3):** `calibration.csv` has a `row_type` column that distinguishes reliability-bin rows (`bin`) from threshold rows (`threshold`). **Implemented with one addition (approved by the student 2026-11-26, DEC-35(k)):** a third value `saved_rule` holds, per subset, the frozen rule's outcome (accepted, review-required, wrong accepted, coverage, error). REV-04/REV-06 need it, and under review-every-enquiry it cannot be read from a threshold row. | p.13 requires a documented distinguishing format. |
| DEC-13 | *Confirmed in Stage 1B for data paths* (`data/raw/`, `data/raw_manifest.json`, `data/intents.json`, `data/processed/`); **`models/` and `results/` used from Stage 2** (see DEC-32); others proposed: paths `data/raw/` (downloaded CSVs), `data/processed/` (subsets with IDs), `data/intents.json`, `models/`, `results/`, `prompts/`, `checks/`, `docs/`. | p.23 layout; final paths confirmed in Stage 1. |
| DEC-14 | **Approved by user 2026-11-25 (resolves AMB-03):** conflicting-label duplicate groups are detected over **all 77 categories** of `train.csv`, **before** the 12-category filter. A group whose members carry ≥ 2 distinct recorded labels is excluded entirely, even if only one of those labels is among the selected 12. Stage 1 must report, per selected category: rows before exclusion, rows excluded because of cross-category conflicts, rows excluded because of within-selection conflicts, and rows retained; and note any selected category whose count is materially reduced. | A duplicate with two recorded labels is ambiguous regardless of which labels are kept (DATA-13). Stage 1A result: **0 conflicting groups** in `train.csv`, so exclusions remove no rows from any category. |
| DEC-15 | **Approved by user 2026-11-25 (resolves AMB-17):** the course PDF `FoDS_Final_Project_A_Agentic_Programming.pdf` is **never committed or published**; it is listed in `.gitignore` and kept locally at the repository root. Collaborators obtain their own copy from the course site / lecturer (see README). SPEC.md page references assume that file. | Course material is not ours to redistribute. |
| DEC-16 | **Approved by user 2026-11-25:** keep the **G-FREEZE** gate (ROADMAP.md). Official test scoring first runs only after Stages 1–4 decisions are frozen; reruns are governed by DEC-24. | EVAL-02, REV-05, RULE-06, DATA-09. |
| DEC-17 | **Approved by user 2026-11-25:** keep the Stage 0 pinned dependencies (`requirements.txt`) as long as compatibility checks (`pip check`, `checks/test_environment.py`) pass. | Reproducibility (DEC-02). |
| DEC-18 | **Approved by user 2026-11-25:** (resolves AMB-05) grouped **and** stratified 70/15/15 development split, **seed 42**: within each selected category, whole duplicate groups are randomly assigned to fit/selection/calibration, targeting 70/15/15 by message count; every category in every subset; achieved per-category counts reported. **Implemented in Stage 1B (`data.grouped_stratified_split`):** per category, in the frozen order, with one shared `numpy.random.default_rng(42)`, groups are sorted by group ID, randomly permuted, and laid end to end by message count. Integer targets come from the largest-remainder method. Each group goes to the subset whose target range contains its first message, so a group's subset depends only on its random position, not its size. Boundary deviation is less than the largest group size (here 2). Bit-identical reproduction assumes the pinned numpy/pandas versions. | DATA-15, DATA-16. |
| DEC-19 | **Approved by user 2026-11-25:** (resolves AMB-04) the official test set is preserved unchanged except for the required 12-category filter. **Within-test and train–test duplicate auditing is deferred to G-FREEZE**: findings are reported (report §2 / limitations) and never used to modify the test set or tune models. | Avoids looking at test content before decisions are frozen. |
| DEC-20 | **Approved by user 2026-11-25:** (resolves AMB-16) commit processed datasets, small fitted models and required results, **subject to licensing and file-size checks** (BANKING77 is CC-BY-4.0, so attribution is kept with the data; files over GitHub's limits are linked from README instead). Raw data comes from the reproducible download script `python data.py download` (pinned commit, checksums in `data/raw_manifest.json`); `data/raw/` stays git-ignored. Encoder weights are not committed (downloaded at a pinned revision). | SUB-01, SUB-02. |
| DEC-21 | **Approved by user 2026-11-25:** (resolves AMB-08) a single `config.json` with two clearly separated top-level sections: `inputs` (hand-written: seeds, paths, grids, encoder name/revision) and `determined` (written by `train_evaluate.py`: chosen method/C, T, review rule, clustering default, frozen hash). The training script never modifies `inputs`. | CLS-08, SW-11. |
| DEC-22 | **Approved by user 2026-11-25:** (resolves AMB-09) TF-IDF with unigrams + bigrams (`ngram_range=(1,2)`), otherwise scikit-learn defaults; multinomial L2 logistic regression (`lbfgs`, multinomial for >2 classes in scikit-learn 1.9; verify in Stage 2), `max_iter` set high enough to converge (convergence checked); **no hyperparameter tuning beyond the C grid {0.1, 1, 10}**. All settings recorded in `config.json`. **Verified in Stage 2:** scikit-learn 1.9.1 deprecates the `penalty` argument (removal in 1.10), so L2 is set as `l1_ratio=0.0` with finite C (identical model); `multi_class` no longer exists and lbfgs with 12 classes fits the multinomial model (`predict_proba` = softmax of `decision_function`, checked). `max_iter=5000`, `tol=1e-4`; all six fits converged (11–50 iterations); a `ConvergenceWarning` or any other fitting warning raises an error. | CLS-02, SEL-02. |
| DEC-23 | **Approved by user 2026-11-25:** agent-specific decisions (AMB-12, AMB-13, AMB-14, AMB-18) stay deferred to Stage 6. | User instruction. |
| DEC-24 | **User correction 2026-11-25:** **frozen evaluation reruns are allowed** for reproducibility verification (e.g. a clean-clone rerun in Stage 7), provided the frozen config/model hash is unchanged. Reruns must reproduce the saved results; **no decision may change because of test results**. If a bug fix forces a change after G-FREEZE, it is documented with its reason and the full rerun. | Reproducibility without test-driven selection (EVAL-02, REV-05). |
| DEC-25 | **User correction 2026-11-25:** undefined statistics stay **undefined, not zero**: review error when `N_t = 0`, and mean confidence / fraction correct for empty reliability bins. They are stored as missing (`NaN` in memory, empty cell in CSV, `null` in JSON) and shown as "undefined"; plots omit them. Tests assert this. | RULE-03, REV-01, REV-06, REL-03. |
| DEC-26 | **User correction 2026-11-25:** **agent tools reject official-test access at the Python data-access layer**, before any prohibited artifact is opened. Test-derived artifacts are reached only through a loader that refuses `split="test"` (and any path/ID resolving to test results) with `INVALID_SPLIT`, independent of the schema/controller checks. A check verifies that no test file is opened during a rejected call. | TOOL-02, ERR-04, SW-05. |
| DEC-27 | **User correction 2026-11-25:** **no hard-coded absolute paths.** All paths are built with `pathlib` relative to the repository root (`Path(__file__).resolve().parent`) or taken from `config.json` `inputs` as relative POSIX paths. Manifests and result files store repository-relative paths. The code must run on macOS, Linux and Windows (no shell-specific commands in Python, explicit UTF-8 text I/O). A check scans sources for absolute paths. | Portability, reproducibility. |
| DEC-28 | Stage 1A: BANKING77 source pinned to `PolyAI-LDN/task-specific-datasets` commit `9d081458ff52e53cf7e848f414e6e9344e4e6696` (2020-02-18), license CC-BY-4.0. Integrity is verified with GitHub's git blob SHA-1 before writing, and SHA-256 is recorded in `data/raw_manifest.json`. HTTPS is verified against `certifi`'s CA bundle (pinned), never disabled. | DATA-01, SUB-01. |
| DEC-30 | Stage 1B: official test preparation (`data.prepare_test`, 12-category filter only, text/IDs preserved) is a **separate function**, outside the development pipeline. It is tested on synthetic data and **not run on the real test file before G-FREEZE**. Consequently, the per-category **test** counts required by DATA-19 are produced at G-FREEZE. The development pipeline (`python data.py prepare`) reads only `train.csv` and `categories.json` (checksums restricted to those files). | Development/test separation; user instruction to defer test handling. |
| DEC-31 | Stage 1B outputs: `data/processed/{fit,selection,calibration}.csv` (columns `source_id, source_file, source_row, category, text, dup_group, dup_group_size, subset`, UTF-8, `\n` line endings, original text unchanged), `excluded_conflicts.csv`, `exclusion_impact.csv`, `split_counts.csv`, and `split_manifest.json` (input checksums, seed, ratios, algorithm, library versions, counts, duplicate-group placement, assignment hash, output checksums; no timestamps, so reruns are byte-identical). `data/raw_manifest.json` keeps its original `retrieved_utc` when a re-download verifies unchanged files. | DATA-02, DATA-19, reproducibility. |
| DEC-29 | Stable source IDs: `train-NNNNN` / `test-NNNNN`, where `NNNNN` is the 0-based data-row position in the unchanged raw file (`source_row`, `source_file` also kept). Duplicate group ID = `g-` + source ID of the group's first member in file order. | DATA-02, DATA-14. |
| DEC-32 | **Stage 2 implementation (2026-11-25):** (a) **Artifacts:** `models/baseline_freq.joblib`, `models/tfidf_lr.joblib` (fitted `TfidfVectorizer` + retained LR), `models/minilm_lr.joblib` (retained LR + encoder name/revision/settings; encoder weights are **not** pickled, DEC-20), `models/model_registry.json` (IDs, descriptions, settings, SHA-256, sizes, library versions), `results/selection_scores.csv` (six candidates), `results/baseline_selection_score.csv`; decisions in `config.json` `determined.classification`. (b) **Model IDs (MOD-01):** `baseline_freq`, `tfidf_lr_C<C>`, `minilm_lr_C<C>` (C formatted with `%g`); the Route model ID is assigned in Stage 3 when T exists. (c) **Category alignment:** labels are encoded as indices of `data/intents.json` `category_order`; every LR is checked to have `classes_ == [0..11]`; saved models carry `category_order` and loading rejects a mismatch. (d) **Encoder:** `SentenceTransformer(name, revision=<pinned>, device="cpu")`, eval mode, `requires_grad=False`, `inference_mode`, `normalize_embeddings=True`, batch size 32; a SHA-256 of the state dict is recorded and re-checked after encoding. CPU is used on every platform. Embeddings (float32) are cast to float64 before the regression layer so that probabilities sum to 1 within 1e-9. (e) **Data access:** Stage 2 opens only `fit.csv` and `selection.csv`, after checking their SHA-256 against `split_manifest.json`; any other subset name raises `AccessError` before a file is opened. (f) **Deterministic artifacts:** scikit-learn's id-based `_stop_words_id` cache is dropped when pickling the TF-IDF model so reruns are byte-identical. (g) `config.json` is updated by replacing only the `determined` value; the `inputs` text is preserved byte-for-byte. (h) Command: `python train_evaluate.py --config config.json --stage 2`. | CLS-01..08, SEL-01..09, MOD-01, DEC-24 reproducibility. |
| DEC-34 | **Overwrite protection (pre-Stage-3 cleanup, 2026-11-25):** `train_evaluate.check_stage2_writable` runs at the start of `run_stage2`, before any data is read or file written. It raises `OverwriteError` when a run would write the canonical `models/` or `results/` directory or `config.json` (`update_config=True`) while that config's `determined` contains (a) any decision not owned by Stage 2 (any key other than `_note` and `classification`, e.g. a Stage 3 calibration or a Stage 4 clustering entry), (b) a non-null `classification.route_classifier.temperature`, or (c) the G-FREEZE key `freeze`. The repository's own canonical `models/` and `results/` are also checked against the repository `config.json` when a run uses a different root. `update_config=True` is allowed only with the config's canonical output directories. `write_determined` refuses any rewrite once `freeze` exists. Reproducibility runs are always allowed with separate output directories and `update_config=False`, even after G-FREEZE. There is no force option; changing a frozen decision follows DEC-24 (documented, manual). Reviewed and approved by the student after an independent ChatGPT review (commit `76e0547`). **Deferred to G-FREEZE (review finding):** test helpers that copy the canonical config and call `write_determined` (`test_write_determined_preserves_inputs_bytes`, `fresh_run`, `_protected_root`) will be rejected once `freeze` exists and must be adapted then. | DEC-16, DEC-24, SEL-09, CAL-04. |
| DEC-33 | **Stage 2 reproducibility tolerances (2026-11-25):** on the reference platform (macOS arm64, pinned versions) a rerun reproduces all Stage 2 artifacts byte-identically (verified). Across platforms/BLAS builds, checks accept selection log-loss within **1e-6** absolute; probability rows must sum to 1 within **1e-9**; embeddings must be unit length within **1e-5**. MiniLM embeddings depend slightly on batch composition (padding): encoding each selection message alone vs in one batch changed embeddings by ≤ 1.5e-7, probabilities by ≤ 5.3e-7, no predicted category, and the mean log-loss by 2e-8; checks use 1e-5 for such comparisons. | DEC-24, SW-03. |
| DEC-35 | **Stage 3 implementation (2026-11-26; approved by the student, independently reviewed, committed `493c912`):** (a) **Command:** `python train_evaluate.py --config config.json --stage 3`. It loads the saved Stage 2 models with `load_model` (SHA-256 and category order checked; **nothing retrained**) and checks that `config.json` and `model_registry.json` agree and that the loaded models reproduce the recorded Stage 2 selection losses (1e-6; the baseline 1e-12). It opens only `fit/selection/calibration.csv` (`STAGE3_SUBSETS`, hash-checked; any other name raises `AccessError` before opening). The MiniLM embeddings are recomputed per subset with batch size 32, as in Stage 2. (b) **Leakage:** T is fitted on calibration logits only; the threshold uses adjusted calibration probabilities only; fit/selection results do not feed any Stage 3 decision. (c) **Route model ID** (DEC-32(b)): `route_<base model ID>_T<T, 4 significant digits>` = `route_minilm_lr_C10_T0.7652`; the exact T is in `config.json` and `models/route_classifier.json`. (d) **Outputs:** `results/metrics.csv`: long format, one block per model × subset; `row_type` = `summary` (n, n_correct, accuracy, macro-F1, mean log-loss, n_clipped, description), `category` (12 rows: precision, recall, F1, support, n_predicted, zero-division flags) or `confusion` (144 rows: recorded `category`, `predicted_category`, `count`). `results/predictions.csv`: one row per model × message (source ID, recorded/predicted category, correct, confidence, `review_status` for Route only, `p_<category>` × 12 in the frozen order); the text is not repeated (join on `source_id`, DATA-02). `results/calibration.csv`: `row_type` `bin` (original and adjusted probabilities of the chosen method), `threshold` (adjusted only, REV-01) and `saved_rule` (DEC-12). Each row carries `run_id`, `model_id`, `model_entry` (baseline / tfidf / encoder / route), `probability_version` (original / adjusted), `temperature` (empty for the baseline, 1.0 for original LR probabilities, T for Route) and `subset`. Undefined values are empty cells (DEC-25). `models/route_classifier.json` saves T with the chosen model (CAL-04): base model ID and SHA-256, T and its optimiser record, the review rule with its calibration table, the category order and the Route procedure. (e) **Run reference:** `run_id = "dev-" + sha256(data hashes, model hashes, encoder-weights hash, repr(T), rule)[:12]` = `dev-a4ac9cfe8fe4`. It is deterministic, so reruns are byte-identical. (f) **config.json:** `determined.calibration` (T, optimiser record, review rule + calibration table, evaluation conventions, artifact paths); `classification.route_classifier` gets only `temperature`, `temperature_note`, `route_model_id` (`_stage2_view` unchanged). `inputs` is byte-identical. (g) **Overwrite rules:** `check_stage3_writable` refuses canonical writes after G-FREEZE (`freeze`) before any read or write; `update_config=True` requires the canonical folders; a canonical rerun must reproduce the recorded T (relative 1e-6) and exactly the recorded rule, or nothing is written. Isolated runs (`update_config=False`, other folders) are always allowed. Writing `determined.calibration` activates DEC-34 for Stage 2. `--stage all` therefore skips Stage 2 with an explicit message and reruns Stage 3. (h) **Test-time helpers, implemented and tested on synthetic data only:** `bootstrap_text_models` (the G-FREEZE entry point: per-message log-loss from the two retained text models' **original logits, T = 1**, with no temperature argument; 1,000 resamples, seed 42 and 2.5/97.5 percentiles read from `config.json` `inputs` and rejected if they differ from the PDF values), `paired_bootstrap` (d = TF-IDF loss − encoder loss; one `numpy.random.default_rng(seed).integers(0, n, (resamples, n))` draw; mean of d over each row; numpy linear-interpolation percentiles; seed 42, 1,000 resamples from `config.json`), `bootstrap_direction`, `per_message_log_loss_from_logits`, `misclassified_examples` (descending confidence, then source ID; all if fewer than the limit). (i) **Pickle determinism (found while verifying Stage 3, ai_log #11):** `TfidfClassifier`/`EncoderClassifier.__getstate__` intern attribute-name keys, recursively for nested estimators. Before this fix, a freshly fitted model pickled differently after another model had been unpickled in the same process. The canonical Stage 2 files are byte-identical to clean-process and polluted-process reruns and were not rewritten. (j) **Tolerances:** on the reference platform a rerun is byte-identical (verified); elsewhere T within relative 1e-6 and losses within 1e-6 (DEC-33). (k) **Design choices approved by the student (2026-11-26), with rationale:** (1) **`saved_rule` row type** in `calibration.csv`: REV-04/REV-06 require the frozen rule's outcome per subset, and under review-every-enquiry it cannot be derived from any threshold row. (2) **Route model ID with T rounded to 4 significant digits** (`route_minilm_lr_C10_T0.7652`): readable, and it identifies the base model and that a temperature is applied. The **full-precision T** (0.7651891597215025) is the authoritative value in `config.json` (`determined.calibration.temperature`, `classification.route_classifier.temperature`) and `models/route_classifier.json`, and is used for every computation. (3) **Long-format `metrics.csv`** (`row_type` summary/category/confusion): one tidy schema holds the scalar scores, the 12 per-category rows and the 144 confusion cells with the same model/subset/run references, so the app and the agent can filter it without wide 150+-column rows. (4) **No message text in `predictions.csv`**: `source_id` joins each prediction to exactly one original message in `data/processed/` (verified unique across the 1,530 development rows; traceable to `train.csv` row positions), which avoids copying the text four times (DATA-02 is met through the join). (5) **Mistakes ordered by descending confidence, ties broken by `source_id`** (stable sort): the most confident errors are the most informative for the report and for the manager, and the tie-breaker makes the selection deterministic. The serialization fix (i) was also approved in principle. | CAL-*, RULE-*, EVAL-01/03/04/08, REL-01..06, REV-01/07, BOOT-02/03 (code), DEC-24. |
| DEC-36 | **Stage 4 settings and implementation (resolves AMB-10; 2026-11-26; **approved by the student 2026-11-26**, together with full-SVD PCA, single-threaded clustering and the `threadpoolctl` pin):** (a) **Settings, fixed in advance with no search:** K-means `n_init=10`, `max_iter=300`, `tol=1e-4` (scikit-learn default), `init="k-means++"`, `algorithm="lloyd"`. Gaussian mixture `covariance_type="diag"`, `reg_covar=1e-6` (> 0), `n_init=5`, `max_iter=300`, `tol=1e-3` (default), `init_params="kmeans"`. These are the values proposed by the student and were verified compatible with scikit-learn 1.9.1 (no warnings). Convergence: K-means has no `converged_` flag, so a run counts as converged if it raises no `ConvergenceWarning` and `n_iter_ < max_iter`; the mixture needs `converged_`. Any fitting warning raises `ModelError`. All 18 runs converged with the first settings, so nothing was rerun. (b) **Data:** `python train_evaluate.py --config config.json --stage 4` opens only `fit.csv` (`STAGE4_SUBSETS = ("fit",)`; other names raise `AccessError` before opening). It recomputes the frozen MiniLM embeddings (batch 32, fit order) and checks the encoder-weights hash, shape 1,071 × 384, unit norm, and byte-identity with the Stage 2 fit embeddings (enforced on the reference platform). (c) **PCA:** one shared `PCA(n_components=20, svd_solver="full")` fitted on the float64 fit embeddings. `"full"` is an exact deterministic SVD; scikit-learn's `"auto"` would choose an unseeded randomized solver for this shape. This is an implementation detail, not a tuning choice. (d) **No labels in fitting:** `fit_pca` / `fit_kmeans` / `fit_gmm` take features only; recorded categories are used afterwards for counts, H(Y), MI and shuffles. (e) **Assignments:** K-means nearest centre (`predict`, checked equal to `labels_`); mixture argmax of `predict_proba` (checked equal to `predict`). (f) **Representatives:** up to 5 per group. K-means: smallest Euclidean distance to the assigned centre in PCA space. Mixture: highest membership probability of the assigned component. Ties are broken by `source_id`; all members are returned when fewer than 5; an empty group returns none and is flagged `empty`. (g) **Quality:** ARI (`sklearn.metrics.adjusted_rand_score`) for seed pairs (0,1), (0,2), (1,2) and their arithmetic mean. H(Y) and I(G;Y) use natural logs with zero terms omitted, from the seed-0 contingency table (checked against `mutual_info_score`). Shuffle test: per seed-0 setting a fresh `numpy.random.default_rng(42)` produces 100 `rng.permutation(labels)` in order (the same permutations for every setting); groups stay fixed and nothing is refitted. Reported: mean and 2.5th/97.5th percentiles (numpy linear interpolation). (h) **Determinism:** PCA and all clustering fits/assignments run under `threadpoolctl.threadpool_limits(1)`, because with 8 OpenMP threads K-means centres differed by ≤ 2.2e-16 between identical fits (assignments unchanged). `threadpoolctl==3.8.0` (already installed with scikit-learn) is pinned in `requirements.txt`. Models are saved through `models._canonical_copy` (interned keys, DEC-35(i)). Reruns are byte-identical on the reference platform. (i) **Outputs:** `models/clustering/` holds `pca.joblib`, 18 `<method>_k<k>_s<seed>.joblib` and `clustering_registry.json` (data/embedding hashes, PCA settings and explained variance, run settings, convergence, hashes, assignment hashes, shuffle procedure, category marginals, default). In `results/`: `clusters.csv` (19,278 rows: `run_id, method, k, seed, source_id, cluster_id, distance_to_centre` (K-means) `, membership_probability` (mixture)), `clustering_results.csv` (6 rows: run IDs, three ARIs, mean ARI, n, `entropy_y`, `mi_observed`, `mi_shuffled_mean`, `mi_shuffled_p2_5`, `mi_shuffled_p97_5`, `n_shuffles`, `shuffle_seed`, `n_shuffled_ge_observed`, `mi_over_entropy`, seed-0 size summary, `default`), `clustering_runs.csv` (18 rows), `shuffled_mi.csv` (600 rows: `run_id, method, k, seed, shuffle_index, shuffle_seed, mi_shuffled, mi_observed`) and `cluster_groups.csv` (`row_type` `group`: size, `empty`, `p_g`, top category and share, `n_<category>` × 12 = the contingency table; `row_type` `representative`: rank, `source_id`, recorded category, distance or membership probability; text joined on `source_id`, as in DEC-35(k)(4)). Run ID = `<method>_k<k>_s<seed>`. (j) **config.json:** `determined.clustering` (PCA, settings, default, status, assignment hashes, quality summary, artifacts). `inputs`, `classification` and `calibration` are unchanged. `_note` is generated from the keys present (`determined_note`, also used by Stage 3), so stage reruns are byte-identical. (k) **Overwrite rules:** `check_stage4_writable` refuses canonical writes after `freeze`; `update_config=True` requires the canonical folders and a chosen default; a canonical rerun must reproduce the recorded default and every run's assignment hash. The guard runs **before any directory or file is written**. The final audit found it running after the model/CSV writes and fixed this, with the regression check `test_canonical_rerun_with_changed_default_writes_nothing`. `--stage all` = Stage 2 (skipped while protected) → Stage 3 → Stage 4. Clustering never feeds the classifier or Route (CLU-01). | CLU-01..07, CQ-02..06, CQ-09, DEC-24. |
| DEC-37 | **Default clustering setting (resolves AMB-11; chosen 2026-11-26 from the actual results; **approved by the student 2026-11-26**):** **K-means, k = 12, seed-0 run `kmeans_k12_s0`**, recorded in `config.json` `determined.clustering.default` and `train_evaluate.STAGE4_DEFAULT`. **Rationale:**<br>• It is the most stable setting (ARI 0.896 / 0.876 / 0.961, mean 0.911). The next best is the mixture with k = 12 (0.839), whose seed 2 disagrees (0.759).<br>• It has no empty groups (sizes 33–116).<br>• 9 of 12 groups have ≥ 85 % one recorded category (activation, change PIN, PIN blocked, expiry, linking, US delivery time, declined payment, unrecognised payment). The mixed groups are interpretable support themes (card security: compromised / lost / unrecognised; "where is my card").<br>• Observed MI is 1.859 nats against a shuffled 97.5th percentile of 0.073.<br>• k = 18 has slightly higher MI (1.919 / 1.943) but lower stability (0.771 / 0.672) and splits themes. k = 6 merges themes (change PIN + PIN blocked; declined + unrecognised) and is less stable (0.768 / 0.658). The mixtures have large catch-all groups (215 at k = 12, 341 at k = 6).<br>• MI and its shuffled reference grow with k, so the highest MI was deliberately not the criterion.<br>All six settings and all seeds remain saved and selectable. The decision is never changed because of official test results. **Limitations:** k = 12 groups do not map one-to-one to the 12 categories; three groups are mixed; the security group partly splits between seeds (73 / 32); the representation keeps 69 % of the variance. The shuffle 2.5–97.5 % values are a permutation reference range, not a confidence interval. `config.json` keeps the recorded justification text, including "pending independent review" from the time of the choice; the rerun guard compares the recorded default, so that text is not rewritten. Evidence: `docs/stage4_clustering_notes.md`. | CLU-11, CQ-05, CQ-10. |
| DEC-38 | **G-FREEZE (2026-11-26; explicit student approval; approved in principle by the student 2026-11-26, together with the new result files and message text in `test_mistakes.csv`).**<br>(a) **Freeze record without circular hashing:** `config.json` `determined.freeze` stores the SHA-256 of a documented canonical payload, `json.dumps({"inputs": …, "determined": determined without "freeze"}, sort_keys=True, ensure_ascii=False, separators=(",", ":"))` (UTF-8), plus the SHA-256 of a separate `models/freeze_manifest.json` and the inputs hash. The manifest stores the payload hash, the SHA-256 of 45 frozen files (`train_evaluate.frozen_files`: processed data, intents, raw manifest, the three classifiers and registry, `route_classifier.json`, PCA, 18 clustering models and registry, the Stage 2 and Stage 4 result files, Stage 1A outputs), the decision summary, and the **development byte prefixes** (length + SHA-256) of `metrics.csv`, `predictions.csv`, `calibration.csv`. Test rows are appended after these prefixes, so "development rows unchanged" is a prefix check.<br>(b) **Verification:** `verify_freeze` recomputes all of these and raises `FreezeError` on any difference. It runs before any official test content is opened, after every write, and in `--stage verify`.<br>(c) **Approved wording update (documentation-only):** before hashing, `run_freeze` replaced "pending independent review" in `determined.clustering.status` and `default.justification`, and in the registry's `default.justification`, with the approval wording (code constants `STAGE4_APPROVED_STATUS`, `STAGE4_DEFAULT_JUSTIFICATION`). It refuses if any other field would change. The Stage 4 rerun guard is unchanged and now compares against the approved text.<br>(d) **Protections after the freeze:** `write_determined` refuses any change; Stages 2–4 refuse canonical writes; `run_freeze` refuses a second freeze; the default `train_evaluate.py --config config.json` runs only the reproducibility verification. Isolated reruns with `update_config=False` remain allowed (DEC-24).<br>(e) **Official test evaluation (`--stage test`):** `data.prepare_test` (12-category filter only) writes `data/processed/test.csv` (480 rows) and `test_manifest.json`. The duplicate audit (within-test, against all 77-category `train.csv`, against the development subsets) is report-only (DEC-19). The four frozen entries are evaluated with the shared Stage 3 row builders, so the test rows have the identical schema (`subset = test`, `subset_role = official_test_held_out`, `independent_held_out = True`; `qualifies` empty, so no threshold is re-selected). Also produced: the frozen-rule outcomes on every labelled subset (`review_outcomes.csv`), the bootstrap (`bootstrap_text_models`: original logits, 1,000 paired resamples, seed 42, 2.5/97.5 %), and ten Route mistakes. Run ID `test-` + sha256(freeze payload, test.csv)[:12].<br>(f) **Write once, then verify:** canonical test outputs are written only if none exist. Every later run recomputes and compares byte-for-byte; any difference raises `ReproducibilityError` without writing. A partial state is refused.<br>(g) **Reproducibility (DEC-24):** `--stage verify` (and `--stage all` after the freeze) verifies the freeze, reproduces the test evaluation and reruns Stages 3 and 4 into temporary folders, comparing them with the frozen development results (artifact-path columns excluded).<br>(h) **Tests adapted:** the seven documented items plus three development-row structure tests that the Stage 4 audit missed (PROJECT_STATUS "Known issues"); production protections were not relaxed.<br>(i) **Chronology:** official test messages were first read in a trial evaluation on a copy made after the canonical freeze had been verified. The freeze rehearsals ran on copies without the raw test file. The only earlier opening of the raw test file was the permitted Stage 1A structure check in the test suite. The trial's wrong `n_raw_rows` (2,960) was a reporting field with no effect on any result. Details: PROJECT_STATUS "G-FREEZE clarifications".<br>(j) The manifest is verified against `freeze.manifest_sha256` before it is read. The historical Stage 3 note `calibration.evaluation.official_test` stays unchanged (student instruction). |
| DEC-39 | **Stage 6 agent and official test data (student requirement, 2026-11-26).** The agent must not access official test messages or any test-derived artifact. The list is `train_evaluate.TEST_DERIVED_FILES`: raw and processed test files, test manifest, `test_duplicate_audit.csv`, `review_outcomes.csv`, `bootstrap.csv`, `bootstrap_resamples.csv`, `test_mistakes.csv`. Rows with `subset == 'test'` in `metrics.csv` / `predictions.csv` / `calibration.csv` / `review_outcomes.csv` are also excluded (`TEST_ROWS_IN_SHARED_FILES`). The tool data-access layer must refuse these with `INVALID_SPLIT` before opening any file, and must filter test rows out of shared files. A Stage 6 check must prove this with an open-spy. `test_test_derived_artifact_list_is_complete` keeps the list complete. The Compare-models screen may still display test results (MOD-07, TOOL-02). | TOOL-02, ERR-04, DEC-26. | EVAL-02, EVAL-07, REV-05, BOOT-01..04, SW-02, DEC-16, DEC-19, DEC-24, DEC-34. |
| DEC-40 | **Stage 5 application (2026-11-26; explicit student approval; refinements and presentation redesign on the student's request; **approved by the student 2026-11-26**).**<br>(a) **Architecture:** `app.py` (theme, grouped `st.navigation` shell, sidebar status), `views/*.py` (one file per screen), `app_ui.py` (design tokens, CSS, components, cached loaders), `app_data.py` (pure data layer and `RouteService` inference), `app_charts.py` (Plotly figures), `.streamlit/config.toml` (theme), `assets/` (original wordmark). No new dependency. Launch: `streamlit run app.py`.<br>(b) **Read-only:** nothing is trained, refitted, recalibrated, re-selected or re-evaluated; the app writes no file. The only computation on new data is Route inference with the saved MiniLM LR, saved T and saved rule, read from `models/route_classifier.json` and `config.json` and cross-checked. Mistake lists reuse `train_evaluate.misclassified_examples` on saved predictions.<br>(c) **AMB-06 / AMB-07 (student decisions):** Data overview offers fit, selection, calibration and "all development"; `load_dev_subset` refuses `test` before opening a file. Text length is summarised in characters and words, with a character histogram.<br>(d) **Display = export; undefined values:** every download exports the data behind the displayed table. Undefined values are shown as "Undefined", stay NaN internally and are empty cells in the CSV (student decision).<br>(e) **Defaults:** Route is the default page with no default text and requires an explicit Route press (examples only fill the box). Data overview opens on all development subsets. Groups open on the approved default (K-means, k = 12, seed 0). Compare opens on the Route classifier with the official test set (student-approved). Panel C always shows the chosen classifier; panel D is the fixed saved bootstrap.<br>(f) **Links:** page paths `/overview`, `/compare`, `/groups`, `/agent` (Route at `/`). The `?enquiry=` text link was removed (student decision).<br>(g) **Presentation:** original identity (warm neutral canvas, navy primary, one brass accent, dark navy sidebar). Status is always written as text, not colour alone. Confidence is shown as a percentage, with full precision in tables and CSV. Readable category names come first, IDs in detail views and CSV. Both full-scale and zoomed shuffled-MI charts are shown. The official test set is labelled as an independent held-out evaluation. Streamlit header and Deploy toolbar hidden.<br>(h) **Screen 5** is a placeholder with no agent code (DEC-39 restated).<br>(i) **Verification:** AppTest interaction tests, a real headless server and the student's own inspection before approval (manual results recorded in PROJECT_STATUS "Stage 5"). | SCR-1..4, MOD-03..11, RULE-07..10, EVAL-05/06/08, REL-04/05, REV-02..06, BOOT-05, CLU-08..11, CQ-07..09, SW-04, SW-06, SW-13. |

## 24. Ambiguities and open questions — `AMB-*`

Each must be resolved (and recorded as a `DEC-*`) by the stage indicated, before that stage is marked complete.

| ID | Ambiguity | PDF | Proposed resolution | Resolve by |
|---|---|---|---|---|
| AMB-01 | Which 11 categories besides `card_arrival`? | p.3 | **RESOLVED 2026-11-25:** the student approved the recommended "Card services desk" set without substitutions, frozen in `data/intents.json` (see §3a). Earlier note: deferred to Stage 1, using training data only. Stage 1 exploratory analysis of **training** counts/examples only; user approves the list before freezing. Favour coherent support themes, sufficient counts, and some genuinely confusable pairs (useful for the mistakes analysis). | Stage 1 (user approval) |
| AMB-02 | Exact meaning of "identical apart from capital letters and spacing" (collapse vs remove whitespace; punctuation?). | p.4 | **RESOLVED 2026-11-25 → DEC-03** (approved). | — |
| AMB-03 | Is the conflicting-label check done among the 12 selected categories only, or over the full 77-category `train.csv`? A message duplicated across a selected and a non-selected category becomes a single-label group after filtering. | p.3–4 | **RESOLVED 2026-11-25 → DEC-14** (check over all 77 categories of `train.csv`). | — |
| AMB-04 | Duplicates *within* `test.csv`, and test messages that duplicate training messages, are not addressed. | p.4 | **RESOLVED 2026-11-25 → DEC-19** (preserve test; audit deferred to G-FREEZE). | — |
| AMB-05 | Exact stratified-and-grouped 70/15/15 algorithm is unspecified. | p.4 | **RESOLVED 2026-11-25 → DEC-18**. | — |
| AMB-06 | Data overview: "select a development subset" — should test be selectable there? | p.1 | **RESOLVED 2026-11-26 by the student → DEC-40:** fit, selection, calibration and an optional combined development view; official test results only in Compare models. Earlier proposal: Offer fit, selection, calibration (and optionally "all development"); exclude test, consistent with "development subset". | — |
| AMB-07 | "Text-length distribution": characters or words? | p.1, p.16 | **RESOLVED 2026-11-26 by the student → DEC-40:** both summarised; histogram of characters. Earlier proposal: Characters and words both summarised; histogram of one (documented). | — |
| AMB-08 | `config.json` is both an input (`--config config.json`) and the place where determined settings are saved. | p.5, p.23 | **RESOLVED 2026-11-25 → DEC-21**. | — |
| AMB-09 | TF-IDF parameters beyond "unigrams and bigrams" (lower-casing, `min_df`, `sublinear_tf`), and LR solver/`max_iter`, are unspecified. | p.5 | **RESOLVED 2026-11-25 → DEC-22**. | — |
| AMB-10 | K-means `n_init`, GMM `n_init`/`max_iter`/`reg_covar` value. | p.10 | **RESOLVED 2026-11-26 → DEC-36** (K-means `n_init=10`, `max_iter=300`, `tol=1e-4`; mixture `n_init=5`, `max_iter=300`, `reg_covar=1e-6`, `tol=1e-3`; approved). | — |
| AMB-11 | Default clustering setting cannot be known in advance. | p.10, p.15 | **RESOLVED 2026-11-26 → DEC-37** (K-means, k = 12, seed 0; chosen from the actual results; approved). | — |
| AMB-12 | `find_examples` filter combinations: may group filters be combined with model/category filters? Must `split` be `fit` when group filters are used? Is a filter object with no fields allowed? | p.16–17 | Group filters require `split="fit"` (else explicit error); model + group filters may be combined (intersection on fit rows); empty filter object returns source messages of the split. Document in the tool schema. | Stage 6 |
| AMB-13 | `get_metrics` "available calibration bins/review counts" — only for the Route/chosen model? | p.16 | Return bins/review counts when saved for that model (chosen method original/adjusted); otherwise state "not available". | Stage 6 |
| AMB-14 | Precise counting of "two corrected requests". | p.19, p.21 | A *correction* = any function request issued after a failed request result. Allow up to 2 per question; if a 3rd would be needed, stop with a visible reason. Documented and unit-tested. | Stage 6 |
| AMB-15 | LLM provider (local vs API) and therefore how "token/resource usage" is measured. | p.19, p.22 | **User decision 2026-11-25: deferred to Stage 6.** Must support tool calling and report token usage, or else measure an alternative resource metric. | Stage 6 (user approval) |
| AMB-16 | Whether raw/processed data and models are committed or downloaded; whether the encoder weights (~90 MB) must be available offline for Route. | p.23–24 | **RESOLVED 2026-11-25 → DEC-20** (file-size/licence checks before each commit). | — |
| AMB-17 | Whether the course PDF itself should be committed to a (possibly public) repository. | — | **RESOLVED 2026-11-25 → DEC-15** (never committed; git-ignored). | — |
| AMB-18 | Trace storage location/format for the app's per-question traces vs `agent_traces.jsonl`. | p.19, p.22 | App traces appended to a JSONL under `results/traces/`; test-run traces in `agent_traces.jsonl`. | Stage 6 |
| AMB-19 | Whether the "Route classifier" entry on fit/selection subsets is meaningful (T fitted on calibration). | p.11 | **RESOLVED 2026-11-26 → DEC-35:** the Route entry is scored on fit, selection and calibration (test at G-FREEZE), as p.11 requires. Every `metrics.csv` row carries `subset_role` (`fit_training_in_sample`, `selection_used_to_choose_C_and_route`, `calibration_in_sample_for_T_and_threshold`) and `independent_held_out = False`. Calibration scores for Route and the review rule are in-sample for T and t. Fit scores are in-sample for all fitted models; selection was used to choose C and the Route method. Only the official test set is an independent held-out evaluation. The report must say so. | — |

## 24a. Decision status summary (as of 2026-11-26, end of the Stage 5 session; Stage 5 approved by the student, not committed)

**Approved or implemented decisions:** DEC-01..DEC-12, DEC-14..DEC-40. **DEC-40 (Stage 5, including the presentation redesign) is implemented and approved by the student (2026-11-26); not yet committed.** DEC-08 was approved by the student at the start of Stage 2; DEC-32/33 record the Stage 2 implementation and DEC-34 the pre-Stage-3 overwrite protection; both were approved by the student after an independent ChatGPT review (commits `3e01aa4`, `76e0547`). **DEC-09, DEC-10 (bounds T ∈ [0.05, 20]), DEC-11 and DEC-12 were finalized by the student's Stage 3 instruction (2026-11-26) and implemented.** DEC-35 records the Stage 3 implementation; the student approved it, including its five design choices (DEC-35(k)) and the serialization fix, and committed it (`493c912`). **DEC-36 (Stage 4 settings, AMB-10) and DEC-37 (default clustering, AMB-11) are approved and committed (`9845393`).** **DEC-38 (G-FREEZE) is approved and committed (`45c3744`); DEC-39 records the Stage 6 restriction on test-derived data. All decisions are now frozen (`determined.freeze`).**

**Proposed decisions still needing the student's explicit confirmation (at the stage shown). They are not approved:**

| ID | Topic | Confirm by |
|---|---|---|
| `DEC-13` | `prompts/` layout (data paths confirmed in Stage 1B; `models/`, `results/` in use since Stage 2) | Stage 6 |

**Resolved ambiguities:** AMB-01 (categories), AMB-02 → DEC-03, AMB-03 → DEC-14, AMB-04 → DEC-19, AMB-05 → DEC-18, AMB-08 → DEC-21, AMB-09 → DEC-22, AMB-16 → DEC-20, AMB-17 → DEC-15, AMB-19 → DEC-35, AMB-10 → DEC-36, AMB-11 → DEC-37.

**Open ambiguities:**

| ID | Topic | Resolve by |
|---|---|---|
| `AMB-12`, `AMB-13`, `AMB-14`, `AMB-18` | Agent tool filters, `get_metrics` content, correction counting, trace storage (DEC-23) | Stage 6 |
| `AMB-15` | LLM provider and how usage is measured | Stage 6 (student) |

Frozen requirements and dataset settings (categories, split, seeds, `config.json` `inputs`) must not change without the student's explicit approval and a documented reason.

## 25. Acceptance criteria — `AC-*`

The project is complete when all of the following hold (each traceable to requirement IDs above):

| ID | Criterion | Covers |
|---|---|---|
| AC-01 | `python -m pip install -r requirements.txt`, `python train_evaluate.py --config config.json`, `python -m pytest checks`, `streamlit run app.py` all succeed on a fresh clone following README. | SW-11, SUB-01 |
| AC-02 | Exactly 12 categories incl. `card_arrival` frozen in `intents.json` before any test scoring; documented order used everywhere. | DATA-03..09 |
| AC-03 | Split counts: duplicate groups never span subsets; every category in every subset; approx. 70/15/15 per category; seed 42; counts reported. | DATA-12..20 |
| AC-04 | Three methods produce valid 12-probability vectors; six selection scores saved; Route classifier chosen by documented rule. | CLS-*, SEL-* |
| AC-05 | `T > 0` fitted on calibration only; predictions unchanged by scaling (tested). | CAL-* |
| AC-06 | Review rule chosen from calibration only, frozen before test; review-every-enquiry path implemented and tested. | RULE-*, REV-05 |
| AC-07 | Test evaluation runs only after models, T, rule (and clustering default) are frozen; a check proves test labels do not affect any development output. | EVAL-02, SW-02 |
| AC-08 | All named result files exist with run references: `metrics.csv`, `predictions.csv`, `calibration.csv`, `clusters.csv`, `clustering_results.csv`, bootstrap result, test mistakes. | ART-* |
| AC-09 | Five screens work from saved files, with all controls, panels and CSV downloads listed in SCR-*/MOD-*/REL-*/REV-*/BOOT-*/CQ-*. | SCR-*, MOD-* |
| AC-10 | Five tools, schemas, registry and Python-side validation implemented; test retrieval rejected with `INVALID_SPLIT`; limits (16/12/2) enforced and tested. | TOOL-*, AGT-12, ERR-* |
| AC-11 | Worked request (p.20) runs live via the general controller; trace saved. | AGT-13, AGT-14 |
| AC-12 | `agent_tests.json` (12 questions with pass conditions), 20 executions in `agent_traces.jsonl` and `agent_results.csv`. | AT-* |
| AC-13 | `checks/` covers SW-02..SW-06 and passes. | SW-02..06 |
| AC-14 | `ai_log.md` has ≥ 6 genuine interactions (2/2/2) with ≥ 2 corrected/rejected suggestions. | SW-08, SW-09 |
| AC-15 | `report.pdf` contains the five required sections; README links every deliverable incl. the 3-minute recording; final commit hash/tag submitted. | SUB-* |
| AC-16 | No credentials in the repository; `.env.example` present. | ERR-10, SW-12 |
