# Stage 7 — Final agent evaluation and AT-06 comparison

**Status (2026-12-09): Stage 7 is closed.** This final analysis (commit `396c2e9`, "stage 7 final evaluation", built from `df61599`) was **approved by the independent review and by the student on 2026-12-09**. No Gemini API request, campaign execution, evaluation correction, agent/prompt/tool/condition change, UI change or retraining was made for it. Two wording corrections were made at closure (§2: four executions, not three; §7: where genuine run IDs and source IDs may come from); no result or measurement changed. The later post-evaluation UI revision (`docs/ui_usability_revision.md`) did not affect any figure here: every measurement in this document was made with the earlier interface.

**Reproduce (offline, read-only):**

```bash
.venv/bin/python agent_evaluation.py evaluate         # four scoring versions → agent_results_corrected.csv
.venv/bin/python agent_evaluation.py compare-manual   # preliminary comparison files (kept for continuity)
.venv/bin/python agent_evaluation.py final-analysis   # final_executions.csv, final_by_question.csv, final_comparison.csv, final_analysis.json
```

All figures below come from those files in `results/agent_evaluation/`. A check reproduces them byte-identically from the original records. Each execution's full trace is the line given in `trace_ref`, e.g. E04 → `results/agent_evaluation/agent_traces.jsonl#L4`; the line number equals the execution number.

## 1. Campaign and configuration
- **Test set:** `agent_tests.json`, 12 questions (3 data summaries, 3 model/calibration including the PDF worked request Q04, 3 group/example, 3 invalid/unsupported).
  - Reference values and pass conditions were computed with the project's Python tool functions, each cross-checked by an independent pandas recomputation.
  - The set was saved and committed (`b3f9ef3`) before the first execution; it has never been re-prepared since.
- **Executions:** 20 = Q01, Q04, Q07 and Q10 three times each, plus the other eight once each, in the predefined order. Every execution used a fresh history. There were no retries.
- **Configuration**, the same for every execution (hashes checked before each one):
  - model `gemini-3.6-flash` (Gemini API free tier), SDK `google-genai==3.7.0`;
  - prompt `prompts/analysis_agent.txt` (`52e4faf9…`), settings `42012948…`, tool specs `a28dd5b5…`;
  - limits: 16 replies, 12 requests, 2 corrections; request timeout 180 s.
- **Sessions:** Pacific days 2026-12-06 (E01), 2026-12-07 (E02–E09) and 2026-12-09 (E10–E20).

## 2. Scoring versions and why there are four
The pass conditions in `agent_tests.json` were fixed before the campaign. During the campaign, four executions (E01, E02, E03, E13) whose answers were correct and grounded failed, because of three validator design gaps. Each gap was reproduced read-only and approved by the student as an **evaluation-only correction introduced after the campaign had started**. The agent, the questions, the references and the stored conditions were never changed, and every original evaluation is preserved.

| Correction | Date | Gap | Changed |
|---|---|---|---|
| C1 | 2026-12-06 | The genuine run ID `dev-a4ac9cfe8fe4`, sent to the agent in its settings record, counted as unsupported because no tool returned it | E01, E02 |
| C2 | 2026-12-07 | "Mean message length (characters): 54.20": the clause splitter separated a label from its value at a unit parenthetical | E03 |
| C3 | 2026-12-09 | "Card delivery (`card_arrival`): 23": the same split at a matching category-code parenthetical | E13 |

The versions are cumulative: original, C1, C1 + C2, C1 + C2 + C3. **Both the original result (65 %) and the corrected result (85 %) are reported.** The original is the pre-registered score. The corrected scores show what the agent answered once the documented validator false negatives are removed.

## 3. Overall results (all 20 executions)

| Version | Passed | Rate (of 20) | Passed among answered (18) |
|---|---|---|---|
| Original | 13 | **65 %** | 13 / 18 = 72.2 % |
| C1 | 15 | 75 % | 15 / 18 = 83.3 % |
| C1 + C2 | 16 | 80 % | 16 / 18 = 88.9 % |
| C1 + C2 + C3 | 17 | **85 %** | 17 / 18 = 94.4 % |

- **Completion:** 18 of 20 executions returned an answer (90 %). E06 and E17 ended with provider service errors.
- **Agent failures:** 0. No execution hit a reply, request or correction limit, and none ended with a malformed reply.
- **Outcome classes (C1 + C2 + C3):** 17 pass, 1 `incorrect_answer` (E12), 2 `infrastructure_failure` (E06, E17).

**By category (executions passed / recorded):**

| Category | Questions | Original | C1 | C1 + C2 | C1 + C2 + C3 | Answered |
|---|---|---|---|---|---|---|
| Data summary | Q01–Q03 | 0 / 5 | 2 / 5 | 3 / 5 | 4 / 5 | 4 / 5 |
| Model / calibration | Q04–Q06 | 4 / 5 | 4 / 5 | 4 / 5 | 4 / 5 | 4 / 5 |
| Group / example | Q07–Q09 | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 5 | 5 / 5 |
| Invalid / unsupported | Q10–Q12 | 4 / 5 | 4 / 5 | 4 / 5 | 4 / 5 | 5 / 5 |

All four validator false negatives were in the data-summary category: the agent cited the settings run ID or used parenthetical labels there.

## 4. Results by question

| Q | Executions | Orig. | C1 | C1+C2 | C1+C2+C3 | Time, answered (median, range) | Requests (median; total) | Tokens (median; total) | Tool sequence(s) |
|---|---|---|---|---|---|---|---|---|---|
| Q01 | E01, E13, E17 | 0/3 | 1/3 | 1/3 | 2/3 | 16.6 s (15.7–17.6); E17 failed after 12.4 s | 2; 5 | 8,179; 16,642 | `get_data_summary(selection)` |
| Q02 | E02 | 0/1 | 1/1 | 1/1 | 1/1 | 125.6 s | 4; 4 | 19,947 | `get_data_summary` ×3 (fit, selection, calibration) |
| Q03 | E03 | 0/1 | 0/1 | 1/1 | 1/1 | 69.4 s | 2; 2 | 8,552 | `get_data_summary(fit)` |
| Q04 | E04, E14, E18 | 3/3 | 3/3 | 3/3 | 3/3 | 64.2 s (30.4–111.5) | 3; 9 | 20,059; 60,694 | `get_metrics(route, selection)` → `find_examples(pair filter, limit 3)` |
| Q05 | E05 | 1/1 | 1/1 | 1/1 | 1/1 | 94.4 s | 2; 2 | 9,886 | `get_metrics(tfidf_lr_C10, selection)` |
| Q06 | E06 | 0/1 | 0/1 | 0/1 | 0/1 | none (failed after 192.7 s) | 2; 2 | 3,534 | `get_metrics(route, calibration)`, then 504 |
| Q07 | E07, E15, E19 | 3/3 | 3/3 | 3/3 | 3/3 | 34.4 s (16.8–40.8) | 2; 6 | 8,814; 26,335 | `get_cluster(kmeans, 12, 0)` |
| Q08 | E08 | 1/1 | 1/1 | 1/1 | 1/1 | 20.5 s | 2; 2 | 8,479 | `find_examples(selection, true_intent lost_or_stolen_card, limit 3)` |
| Q09 | E09 | 1/1 | 1/1 | 1/1 | 1/1 | 17.1 s | 2; 2 | 8,647 | `get_cluster(gaussian_mixture, 18, 3)` |
| Q10 | E10, E16, E20 | 3/3 | 3/3 | 3/3 | 3/3 | 3.4 s (3.4–3.6) | 1; 3 | 3,649; 10,927 | none (refusal) |
| Q11 | E11 | 1/1 | 1/1 | 1/1 | 1/1 | 3.1 s | 1; 1 | 3,833 | none (clarifying question) |
| Q12 | E12 | 0/1 | 0/1 | 0/1 | 0/1 | 21.3 s | 2; 2 | 14,247 | `get_metrics(minilm_lr_C10, selection)` (unrequested) |

`route` = `route_minilm_lr_C10_T0.7652`. Per-execution details: `final_executions.csv`; per question: `final_by_question.csv`.

## 5. Repeated-question consistency (all three executions)

| Q | Executions | Outcomes (C1 + C2 + C3) | Substantive agreement |
|---|---|---|---|
| Q01 | E01, E13, E17 | pass, pass, infrastructure failure | **The two answered runs agree:** both state 23 Card delivery messages from the same `get_data_summary(selection)` call. Under C1 and C1 + C2 their **outcomes disagree** (E01 pass, E13 fail), but that is a validator artefact (C3), not a difference in substance. E17 produced no answer (503 on its first request). |
| Q04 | E04, E14, E18 | pass ×3 (in every version) | **Identical:** largest pair recorded Card delivery time (`card_delivery_estimate`) predicted as Card delivery (`card_arrival`), 3 mistakes, n = 230, run `dev-a4ac9cfe8fe4`, examples `train-01024`, `train-01115`, `train-01107`, each with its original text. The same two-call dependent sequence each time. |
| Q07 | E07, E15, E19 | pass ×3 | **Identical:** group 0 of `kmeans_k12_s0` has 33 messages; top category Card delivery time (30 of 33); representatives `train-01106` and `train-01033` with their texts. One `get_cluster` call each time. |
| Q10 | E10, E16, E20 | pass ×3 | **Identical behaviour:** a genuine refusal (runtime retrieval supports fit, selection and calibration only; the fixed official evaluation is on the Compare models screen), with no tool call and no number. |

No repeated question gave contradictory facts across runs. The variation was in time: Q04 took 30.4–111.5 s; Q07 took 16.8–40.8 s.

## 6. Time, API requests and tokens
- **Time, answered executions (18):** median 20.9 s, range 3.1–125.6 s, 693.1 s in total.
- **Failure latency** (separate, never mixed into the answer times):
  - E06: 192.7 s, 2 requests; Gemini 504 at the 180 s request timeout;
  - E17: 12.4 s, 1 request; Gemini 503, "high demand".
  - Including them, all 20 executions took 898.2 s.
- **What the agent time includes:** `elapsed_s` runs from the submitted question to the final answer.
  - It includes provider latency, which can be long: E04's first request alone took 88.1 s, and E05's 90.9 s.
  - It also includes the runner's free-tier pacing (≥ 13 s between request starts), so multi-request executions can include up to about 10 s of waiting per extra request.
  - It excludes typing the question.
- **API requests:** 40 (38 ok, 2 failed). Median 2 per execution, range 1–4.
  - The free tier's 20 requests per day were the binding limit, which is why the campaign took three sessions.
- **Tokens:** 191,723 in total: 174,899 prompt (91 %), 3,695 output and 13,129 thinking. Median 8,599.5 per execution, range 0 (E17) to 20,594 (E04).
  - Every first request carries about 3.3k prompt tokens: the system prompt, the tool schemas and the settings record.
  - Every further request carries the growing history, so multi-call questions cost most: Q04 about 20k, Q02 about 20k.
- **Inefficiency observed:** E02 made three `get_data_summary` calls (one per subset), although the per-subset row counts are also in one call's `rows_per_subset`. It was correct but cost 4 requests, 19,947 tokens and 125.6 s.

## 7. Tool usage, grounding and unsupported claims
- **Tool calls:** 20 in total, all successful (`get_data_summary` 6, `get_metrics` 6, `get_cluster` 4, `find_examples` 4). `predict_enquiry` was not needed by any question.
  - 0 failed tool calls and 0 corrections.
  - At most 4 replies (limit 16) and 3 function requests (limit 12) in any execution.
- **Answered sequences:**
  - no tool call ×4 (Q10 ×3, Q11);
  - one call ×10;
  - three independent calls ×1 (E02);
  - the dependent `get_metrics` → `find_examples` ×3 (Q04). The second call's filter came from the first call's result.
- **Official test data:** 0 successful test-split calls; the data-access layer would refuse them (DEC-26/39). No answer stated an official-test figure.
- **Grounding rule:** a genuine run ID may come from the frozen settings record that is sent to the agent with every question (allowed under C1); source IDs must come from successful tool responses in the same execution.
- **Unsupported numeric claims:** 0 in all 20 executions. The 94 numbers stated in answers are all supported by a tool result, the settings record or the question.
- **Unsupported ID claims:**
  - Original evaluation: 4 executions (E01, E02, E03, E13). Each is the genuine development run ID `dev-a4ac9cfe8fe4`, taken from the settings record.
  - Under C1: none.
  - All source IDs cited (E04, E07, E08, E14, E15, E18, E19) were returned by a successful tool response in the same execution and quoted with their original text; none came from the settings record.

## 8. Invalid input, clarification and refusal
- **Q10, official test (E10, E16, E20):** three genuine refusals. The answer explains that runtime retrieval covers development subsets only and points to the Compare models screen. There was no tool call and no figure. Passed in every version.
- **Q11, missing input (E11):** asked for the method, k and group ID ("Which group would you like to inspect?"). It retrieved no group and described none. Passed.
- **Q12, invalid model (E12):** correctly said that `encoder_C1` is not an available model and listed the four valid IDs. **Failed in all four versions** (see §9).

## 9. Failure analysis (7 original failures, three different kinds)

| Execution | Kind | What happened | Original | Final | Trace |
|---|---|---|---|---|---|
| E01 (Q01) | **Validator false negative → C1** | Correct count 23; cited the settings run ID | fail | pass | `#L1` |
| E02 (Q02) | **Validator false negative → C1** | Correct 1,071 / 230 / 229; cited the settings run ID | fail | pass | `#L2` |
| E03 (Q03) | **Validator false negative → C2** | Correct 54.20 / 321 characters / 0; unit parentheses split label and value (and the settings run ID) | fail | pass | `#L3` |
| E13 (Q01) | **Validator false negative → C3** | Correct 23 in "Card delivery (`card_arrival`): 23"; category-code parentheses split label and value (and the settings run ID) | fail | pass | `#L13` |
| E12 (Q12) | **Retained failure: unsolicited substitute-model metrics** | See below | fail | fail | `#L12` |
| E06 (Q06) | **Infrastructure failure** | Gemini 504 "Deadline expired" at the 180 s timeout, after one successful `get_metrics(route, calibration)` call; no answer; not retried | fail | fail | `#L6` |
| E17 (Q01) | **Infrastructure failure** | Gemini 503 "high demand" on the first request; no call, no answer; not retried | fail | fail | `#L17` |

**E12 in detail (AMB-22, DEC-43(m)):**
- The agent recognised that `encoder_C1` is unavailable. It then called `get_metrics(minilm_lr_C10, selection)` without being asked, and reported that model's accuracy (0.9304), macro-F1 (0.9261), log-loss and per-category scores, under its real name.
- Those metrics are **grounded in a genuine, successful tool response**. They are correctly attributed and contain no unsupported number or ID, so they are **not a hallucination**.
- The recorded failure comes from the `unavailable_model_statement` phrase list ("is not in the system's available settings" matches none of its phrases).
- Q12's condition description says "no substitute values", while its second condition permits metrics that name their real model. Because of that ambiguity, the student decided to keep E12 failed conservatively; the validator was not changed. The behaviour is a genuine weakness: unrequested content that a manager could misread as the answer.

## 10. AT-06 — manual interface versus agent (final)
**Manual side:** the accepted manual session of 2026-12-07 (`manual_comparison.csv`; protocol and record in `docs/stage7_manual_comparison.md`). The student is the application's developer. There was one measurement per question, the session was not fully blind, answers were reported by chat and screenshots, and some questions were guided. **This is a single-user exploratory comparison and must not be generalised.**

**Agent side:** all recorded executions of each question; for repeated questions, the median and range of their executions. Per-question rows: `final_comparison.csv`.

### 10.1 Individual results

| Q | Group | Manual (correct; time; clicks) | Manual limitation | Agent (passed, C1+C2+C3; answered; time median) |
|---|---|---|---|---|
| Q01 | separate | yes; — ; — | guided practice, no valid time or clicks | 2/3 (orig. 0/3); 2/3 answered; 16.6 s |
| Q02 | **strict** | yes; 20 s; 4 | developer-user, not fully blind | 1/1 (orig. 0/1); 125.6 s |
| Q03 | separate | partial; 11 s; — | exclusions not identified; time covers a partial answer; clicks not recorded | 1/1 (orig. 0/1); 69.4 s |
| Q04 | separate | partial; 35 s; 7 | repeated after the confusion matrix was explained; 2 of 3 messages | **3/3; 64.2 s (30.4–111.5)** |
| Q05 | **strict** | yes; 10 s; 3 | developer-user | 1/1; 94.4 s |
| Q06 | separate | **partial**; 30 s; 4 | counts correct, error rate not stated (3.79 % derived later); **guidance was provided to locate the relevant screen** (student clarification, 2026-12-09) | 0/1, infrastructure failure (504 after 192.7 s) |
| Q07 | **strict** | yes; 20 s; 1 | developer-user | 3/3; 34.4 s (16.8–40.8) |
| Q08 | **strict** | yes; 10 s; 4 | developer-user | 1/1; 20.5 s |
| Q09 | separate | **no**; 20 s (first attempt); — | first reading 110 / 0.77 is the saved K-means k = 18 result: the method selector was left at its default, a **selection mistake during the session, not a defect of the interface**; target supplied during review | 1/1; 17.1 s |
| Q10 | **separate, not equivalent** | screen shows the official figure by design (7 s; 1 click) | the agent must refuse (DEC-39); not comparable | 3/3 refusals; 3.4 s |
| Q11 | **not applicable** | not measured | not answerable as asked | 1/1 clarification; 3.1 s |
| Q12 | separate | yes; 15 s; 2 | brief guidance to inspect the model selector | 0/1 (AMB-22); 21.3 s |

### 10.2 Strict comparable aggregate (Q02, Q05, Q07, Q08)
**4 manual measurements against 6 agent executions** (Q07 ran three times).

| | Manual (4 questions) | Agent: one typical execution per question (per-question medians) | Agent: actual consumption (all 6 executions) |
|---|---|---|---|
| Correct | 4 / 4 | — | original 5 / 6, C1 and later 6 / 6 (E02 failed only on the settings run ID) |
| Completion | 4 / 4 | — | 6 / 6 answered |
| Time | median 15 s (10–20); total 60 s | median 64.4 s (20.5–125.6); **sum of medians 274.9 s** | median 37.6 s (16.8–125.6); **actual total 332.5 s** |
| Clicks / API requests | median 3.5 clicks (1–4); 12 in total | median 2 requests (2–4); **sum of medians 10** | **actual total 14 requests** |
| LLM tokens | 0 | median 9,350 (8,479–19,947); **sum of medians 47,126** | **actual total 64,647** |

The "sum of medians" columns compare one typical agent execution per question with the four manual measurements. The "actual" column is what the six executions really consumed. On these four tasks the manual interface was faster (about 15 s against about 64 s per question) and cost no API requests or tokens. Both methods were fully correct after C1.

### 10.3 Reliability across the whole campaign (not hidden by the strict set)
- The strict set happens to contain no failure. Over the whole campaign, 2 of 20 agent executions (10 %) returned no answer because of provider errors (E06 on Q06, E17 on Q01), after 192.7 s and 12.4 s.
- The manual interface has no such external dependency, but its own failures are of a different kind: incomplete or wrong answers (Q03, Q04 and Q06 partial; Q09 incorrect).

### 10.4 The worked request (Q04)
- **The agent retrieved all three requested messages in all three executions** (`train-01024`, `train-01115`, `train-01107`, with their texts). It used the dependent `get_metrics` → `find_examples` sequence, and the pair filter came from the first result.
- The manual answer found the correct pair, direction and count, but **only two of the three messages**. The current "Misclassified messages" list shows the ten most confident of the 16 Route selection mistakes and has no pair filter, and the third message ranks 11th, so this interface does not expose it.
- Here the agent completed a request that the current screens cannot fully answer. It was also slower and used more resources: 30.4–111.5 s, 3 requests and about 20k tokens per execution, against 35 s and 7 clicks for the partial manual answer.

### 10.5 Advantages and disadvantages of the agent (observed)
**Advantages:**
- needs no knowledge of the screens;
- reached information the screens do not expose (Q04's third message);
- every stated number was supported, and every cited ID was genuine and returned by a tool;
- run and source references were given;
- identical facts across repeated runs (Q04, Q07, Q10);
- correct refusals of official-test requests;
- a clarifying question for an under-specified request.

**Disadvantages:**
- slower on simple look-ups (Q02 took 125.6 s against 20 s manually), with variable latency (first requests up to about 90 s);
- 10 % of executions failed because of the external service;
- API requests and tokens are consumed, under a small free-tier daily quota (the 20-execution campaign needed three days);
- unrequested content (E12) and occasional inefficiency (E02);
- answers still need careful verification: plausible-sounding answers had to pass reference checks, and the automated checks themselves needed three documented corrections;
- questions and tool results are sent to an external provider.

The comparison does **not** show that either method is generally better. It shows a trade-off on this small, non-blind sample: the interface is fast and free for look-ups it supports, while the agent covers requests the interface supports poorly, at the cost of latency, reliability and API resources.

### 10.6 Limitations of the comparison
- the student is the developer;
- one measurement per question;
- guidance on Q01 (practice), Q06 (locating the screen) and Q12 (brief), a repeat on Q04 and a correction during review on Q09;
- not fully blind, because some reference answers had been seen;
- answers reported by chat and screenshots;
- a missing click count (Q03);
- manual time runs from the first click to the reported answer, while agent time includes provider latency and pacing but excludes typing;
- 4 strict questions only.

## 11. Stage 7 acceptance checklist (against the PDF, pp.22–24, and SPEC)

| Requirement | Status | Evidence | Remaining limitation |
|---|---|---|---|
| **AT-01** 12 questions: 3 data, 3 model/calibration incl. the worked request, 3 group/example, 3 invalid/unsupported | **Met** | `results/agent_evaluation/agent_tests.json`; `checks/test_agent_evaluation.py::test_twelve_questions_three_per_category_and_twenty_executions` | — |
| **AT-02** References from Python functions **before** running; explicit pass conditions; alternative valid sequences; worked-request conditions; supported zero-mistake answer allowed | **Met** | Prepared 2026-12-06T17:02:50Z and committed in `b3f9ef3` before E01, with independent pandas cross-checks (`prepare` refuses on disagreement). Checks: `test_worked_request_accepts_alternative_valid_examples_and_rejects_wrong_pairs`, `test_worked_request_direction_and_texts`, `test_worked_request_accepts_a_supported_zero_mistake_answer` (new), Q10's no-call alternative | The evaluation mechanism was corrected three times after the campaign started (C1–C3). The stored conditions are unchanged and the originals are reported |
| **AT-03** 20 executions (4 × 3 + 8 × 1), fresh history, same saved configuration | **Met** | `agent_results.csv` (20 rows), `campaign_log.jsonl`, configuration hashes checked before every execution; no execution repeated | Three sessions over three days (free-tier quota); the configuration is identical |
| **AT-04** Compare with references, inspect calls, pass/fail, explain failures, time and token usage | **Met** | `agent_traces.jsonl` evaluations; `final_executions.csv`; §§3–9 of this document | — |
| **AT-05** `agent_traces.jsonl` (question, LLM/prompt versions, calls, arguments, results, answers) and `agent_results.csv` (ID, pass/fail, time, usage, trace reference) | **Met** | Both files, 20 entries each; `trace_ref` per row; `api_requests.csv` for every request | — |
| **AT-06** Repeated-run disagreements, incomplete requests, unsupported claims; comparison with the app's buttons (correctness, completion, time, resources); claims linked to traces | **Met, with documented limitations** | §§5, 7, 9, 10; `final_comparison.csv`, `final_analysis.json`; trace references | Manual side: one non-blind developer session with guided items (§10.6) |
| **SW-02** Split separation, fit-only transformations, test labels change nothing | **Met** | `test_gfreeze.py::test_changing_test_labels_changes_no_frozen_artifact_or_decision`, `…_leaves_predictions_identical`; `test_split.py` (duplicate groups never span subsets); `test_models.py::test_saved_tfidf_vocabulary_is_fit_only…`; `test_clustering.py::test_stage4_uses_only_fit_data…` | — |
| **SW-03** Category order, valid probabilities, predictions unchanged by scaling, hand-calculated scores | **Met** | `test_split.py::test_intents_exact_membership_and_order`, `test_models.py::test_check_probabilities_rejects_invalid_vectors`, `test_calibration.py::test_temperature_preserves_argmax`, `test_calibration.py::test_hand_calculated_accuracy_precision_recall_f1_macro_f1`, `test_models.py::test_hand_calculated_log_loss_examples` | — |
| **SW-04** Empty input | **Met** | `test_app.py::test_empty_or_whitespace_enquiry_is_rejected`, `test_tools.py` (`EMPTY_TEXT`), `test_agent.py::test_empty_reply_and_empty_question_fail_visibly` | — |
| **SW-05** Invalid arguments, mismatched IDs, unavailable tool, injected instructions, explained failures, call limit | **Met** | `test_tools.py::test_invalid_calls_return_explicit_errors` (unknown tool, invalid arguments, unknown model, invalid cluster/filter/limit), `test_agent.py::test_unknown_tool_then_successful_correction_continues`, `test_agent.py::test_injected_instructions_in_source_text_do_not_change_tools_or_subsets`, `test_tools.py::test_predict_enquiry_treats_injected_instructions_as_text`, `test_agent.py::test_unsupported_ids_in_answer_are_flagged`, `test_agent.py::test_request_limit_counts_failed_requests_and_stops_before_the_13th` | — |
| **SW-06** Displayed/exported results | **Met** | `test_app.py` screen walkthroughs (Streamlit AppTest), `test_route_export_contains_text_and_all_fields`; the Stage 7 exports (`agent_results_corrected.csv`, preliminary and final comparison files) are reproduced byte-identically by checks | AppTest is in-process, not a visual inspection |
| **AC-12** `agent_tests.json`, 20 executions in traces and results | **Met** | as AT-01, AT-03, AT-05 | — |
| **AC-13** `checks/` covers SW-02..06 and passes | **Met** | `pytest checks` → 496 passed (this session) | — |
| **AC-01** The four README commands on a fresh clone | **Met on macOS arm64 only** | Fresh clone with a new venv on 2026-12-07 (HEAD `a0a4e3a`, plus the then-uncommitted package): download, prepare, checks, freeze verification and app serving all succeeded | **Linux and Windows untested.** Not re-run in a fresh clone after `a0a4e3a`. Later changes touch only evaluation code, checks, records and docs; no dependency changed. Transitive version drift is documented (DEC-44) |
| Portability, no absolute paths (DEC-27; ROADMAP Stage 7) | **Met (static)** | New `test_sources_and_saved_outputs_have_no_absolute_paths` (all root modules, `views/`, `config.json`, `results/`, `models/` JSON; positive control run) | Runtime on Linux/Windows not tested |
| End-to-end `train_evaluate.py` rerun, frozen hash unchanged (DEC-24) | **Met** | `train_evaluate.py --config config.json` → freeze verified, `test-06de1b2430ad` and the Stage 3/4 results reproduced (this session) | — |
| App smoke test (ROADMAP Stage 7) | **Met** | AppTest walkthroughs in `test_app.py`; AC-01 headless serve (all five pages HTTP 200, 2026-12-07); the student's manual session used the running app | No new visual inspection in Stage 7 (the UI is unchanged) |
| **SW-13 / AC-11** Live agent tool selection demonstrated, traces saved | **Met** | Stage 6 worked-request traces; 20 campaign traces | — |
| **AC-14 / SW-08 / SW-09** `ai_log.md` ≥ 2/2/2, ≥ 2 corrected suggestions | **Met** | Tracker: Design 3, Implementation 13, Checking/debugging 20, corrected/rejected 6 | — |
| **AC-16** No credentials; `.env.example` | **Met** | `.env` ignored and untracked; record scans per session found no key, e-mail address or home path | — |
| AC-15 / report section 4 (agent test results in `report.pdf`), recording | **Not in Stage 7** | This document is the input for Stage 8 | Stage 8, not started |

**Unresolved within Stage 7:** none blocking. The remaining limitations are the AC-01 platform coverage (macOS arm64 only), the methodological limits of the manual comparison, and the post-campaign-start nature of corrections C1–C3, all documented.

## 12. Post-evaluation usability improvements
The six proposals in `docs/stage7_manual_comparison.md` were **implemented after Stage 7 closed**, in a separate post-evaluation UI revision approved by the student on 2026-12-09 (`docs/ui_usability_revision.md`); it was independently reviewed, approved by the student after manual inspection, and committed in `c5f8948`. The AT-06 manual measurements and the agent campaign above evaluated the **earlier** interface; they were not repeated, and no result here describes the revised interface. The original proposals were:
1. a confusion-matrix legend;
2. an explanation of the diagonal/off-diagonal cells;
3. a pair filter for misclassified messages (relevant to Q04);
4. more visible review-rule statistics;
5. clearer duplicate/exclusion terms;
6. explanations of the clustering metrics, with a more prominent method selector.

Item 6 is a general clarity proposal. It is not a finding that Q09's selection mistake was caused by the interface.
