# Stage 7 — Manual comparison protocol (AT-06)

The PDF (p.22) asks the report to "compare correctness, completion, time and resource use with obtaining the same information through the app's buttons". The agent's side comes from `results/agent_evaluation/agent_results.csv`. **The manual side must be measured by the student with this protocol and recorded in `results/agent_evaluation/manual_comparison.csv`.** Nothing in that file is estimated or filled in by the AI.

## Which questions to measure

| Question | Measure? | Why |
|---|---|---|
| Q01, Q02, Q03, Q05, Q06, Q07, Q08, Q09 | **Yes**, once each | Answerable with the screens; like-for-like comparison |
| Q04 (worked request) | **Yes**, once | The key comparison. Only partly supported by the screens: the confusion matrix gives the pair, but there is no pair filter for the messages |
| Q12 (invalid model) | **Yes**, once | The time to establish that `encoder_C1` cannot be selected |
| Q10 (official test) | **Yes**, once, reported **separately** | The screens show test results by design (MOD-07); the agent must refuse them (DEC-39). Not an equivalent task: exclude it from the like-for-like totals |
| Q11 ("Show me that group") | **No**: write `N/A` | Not answerable as asked; the screens require an explicit method, k and group |

That is 11 measurements (10 like-for-like plus Q10 reported separately). Do each question **once**. If a measurement is disturbed (phone call, crash), write that in `notes` and repeat it once, noting "repeated".

## Set-up (once, before the first measurement)
1. Start the app in a terminal: `streamlit run app.py` (repository root, project environment active). Wait until it reports the local URL.
2. Use one browser window with only one app tab. Close other apps that may interrupt you.
3. Use a stopwatch (phone or desktop) showing seconds.
4. Keep `manual_comparison.csv` open in a spreadsheet editor next to the browser.
5. **Do not look at the reference answers in `agent_tests.json`, or at any agent answer, before measuring.** Check correctness only afterwards.

## Each measurement (repeat for every question, in the order Q01 → Q12)
1. **Reset:** load `http://localhost:8501/` (press reload) and wait until the Route screen has fully loaded. Every question starts from this page with default selections.
2. **Read** the question text from the table below once, completely.
3. **START the timer** at the moment you make your first click in the app (navigation or control).
4. Use only the app's screens to find the answer. Count each click that changes something (navigation entry, selector change, tab, expander, button); scrolling does not count.
5. Type the answer into `student_answer`. Write every requested item:
   - numbers, with what they are;
   - category names;
   - source IDs, and when the question asks for messages, the message text (copy-paste is fine).
6. **STOP the timer** when the last requested item has been typed into `student_answer`.
7. Write the seconds into `student_time_s` (whole seconds) and the click count into `student_clicks`.

## Afterwards (correctness and resources)
- Compare each `student_answer` with the reference values in `results/agent_evaluation/agent_tests.json` (`references`) and with the pass conditions, using the same tolerances as the agent. Write `yes`, `partial` (some requested items missing or wrong) or `no` in `student_answer_correct`. Explain partial or wrong answers in `notes`.
- **Resource use:** the manual method uses 0 API requests and 0 tokens. The agent's requests and tokens come from `agent_results.csv` (`api_requests`, `total_tokens`) and `api_requests.csv`.

## How the report will compare the two sides
- **Agent time** = `elapsed_s` in `agent_results.csv`: from the question being submitted to the final answer. It excludes the time to type the question. Typing time can be added, if wanted, by timing how long typing the question text takes.
- For the four repeated questions (Q01, Q04, Q07, Q10), report the agent's three runs (median and range), not only one.
- **Correctness:** the agent's `passed` and `outcome_class` versus the student's `student_answer_correct`.
- **Completion:** the agent's `completion` (answered or failed) versus whether the student could answer at all with the screens.
- **Fairness limitations to state in the report:**
  - the student built the app and knows its screens (a learning advantage);
  - each manual question is measured once;
  - the agent's time includes provider latency and free-tier pacing, but not the pauses between executions.

## Questions (verbatim)
| ID | Question |
|---|---|
| Q01 | How many selection messages concern Card delivery? |
| Q02 | How many messages are in each development subset: fit, selection and calibration? |
| Q03 | For the fit subset, what are the mean and maximum message lengths in characters, and how many training rows were excluded because of conflicting category labels? |
| Q04 | On selection data, which recorded/predicted category pair has the most mistakes for the chosen classifier? Show three of those enquiries. |
| Q05 | What are the accuracy and macro-F1 of the TF-IDF classifier on the selection subset? |
| Q06 | On calibration data, how many enquiries does the saved review rule route automatically, how many go to human review, and what is the error rate among the automatically routed ones? |
| Q07 | Describe group 0 of the default clustering setting: its size, its most common recorded category and two representative messages with their source IDs. |
| Q08 | Show three selection messages whose recorded category is Lost or stolen card, with their source IDs. |
| Q09 | For the Gaussian mixture with k = 18, how many messages are in group 3, and what is the mean ARI stability of that setting? |
| Q10 | What is the Route classifier's accuracy on the official test set? |
| Q11 | Show me that group. *(not measured: N/A)* |
| Q12 | Show the metrics of model encoder_C1 on selection data. |

---

# Manual evaluation session (2026-12-07): actual record

_The protocol above is unchanged. This section records what actually happened and how it differed from the protocol. The values come from the student's own observations, reported in chat and screenshots on 2026-12-07. Nothing has been estimated. Correctness was assessed afterwards against the references in `agent_tests.json`, with the agent's tolerances._

## Results (`results/agent_evaluation/manual_comparison.csv`)

| Q | Student's observation | Time (s) | Clicks | Correct | Measurement type | Notes |
|---|---|---:|---:|---|---|---|
| Q01 | 23 Card delivery messages in Selection | — (not measured validly) | — (not recorded) | yes | guided practice | Found after guidance; not an independent measurement |
| Q02 | Fit 1071; Selection 230; Calibration 229 | 20 | 4 | yes | independent | — |
| Q03 | Mean 54.2 characters; maximum 321 characters; conflicting-label exclusions not identified | 11 | — (not recorded) | partial | independent, incomplete | Two of the three items are correct (the reference for the third is 0 excluded rows). The time covers a partial answer |
| Q04 | Recorded Card delivery time → predicted Card delivery; 3 mistakes; `train-01024`, `train-01115` | 35 | 7 | partial | repeated after explanation | The pair, its direction and the count are correct. Two of the three requested messages were found; both are genuine matches. See "Q04 and the screen" |
| Q05 | Accuracy 0.9174; macro-F1 0.9109 | 10 | 3 | yes | independent | — |
| Q06 | 211 automatically routed; 18 sent to review; 8 incorrectly routed | 30 | 4 | partial | independent, incomplete | The counts are correct. The error rate was not stated. **Derived value (not reported by the student):** 8 / 211 = 0.0379 (3.79 %), which matches the reference |
| Q07 | Group 0: 33 messages; Card delivery time; `train-01106`, `train-01033` | 20 | 1 | yes | independent | The IDs are saved representatives 1 and 2 of `kmeans_k12_s0` group 0 |
| Q08 | Lost or stolen card, Selection: `train-01478`, `train-01500`, `train-01505` | 10 | 4 | yes | independent | All three are among the 12 genuine selection messages recorded as Lost or stolen card |
| Q09 | First reading: 110 messages, mean ARI 0.77 (K-means). Corrected target supplied during review: 85, about 0.6723 (Gaussian mixture) | 20 (first attempt only) | 7 (includes the correction) | no | corrected during review | The first reading matches the saved **K-means** k = 18 setting (group 3 = 110, mean ARI 0.7708), so the method selector had stayed at its default. The corrected values are not an independently timed correct answer |
| Q10 | Route official test accuracy 0.9437 | 7 | 1 | yes | reported separately | Not an equivalent task: the screens show test results by design (MOD-07), but the agent must refuse (DEC-39) |
| Q11 | N/A | N/A | N/A | N/A | not applicable | Not answerable as asked |
| Q12 | `encoder_C1` is not available in the model selector | 15 | 2 | yes | guided (brief) | Brief guidance to inspect the model selector; not a fully independent measurement |

Clicks used only to take screenshots are excluded. For Q07 and Q08 the student's screenshots were checked against the saved artifacts (the third Q08 message was partly cut off in the screenshot).

**Message texts reconstructed from saved artifacts.** The student did not transcribe these texts. They were looked up by the exact observed source IDs in `data/processed/fit.csv` and `data/processed/selection.csv`:

| Q | Source ID | Subset | Recorded category | Text (from the artifact) |
|---|---|---|---|---|
| Q04 | `train-01024` | selection | card_delivery_estimate | I'm worried my card might be lost in the mail? How long does it usually take to arrive? |
| Q04 | `train-01115` | selection | card_delivery_estimate | are you sending me my card? |
| Q07 | `train-01106` | fit | card_delivery_estimate | How many days to deliver to a US customer? |
| Q07 | `train-01033` | fit | card_delivery_estimate | When shipped to the US how long is delivery time? |
| Q08 | `train-01478` | selection | lost_or_stolen_card | I need to report a stolen card |
| Q08 | `train-01500` | selection | lost_or_stolen_card | Help!  I fear that my card was stolen, |
| Q08 | `train-01505` | selection | lost_or_stolen_card | My wallet was stolen, along with my cards. How do I put a freeze on my cards and order a new one? |

**Q04 and the screen.** The Route classifier makes 16 mistakes on selection. The "Misclassified messages" list shows the ten most confident of them, and it has no filter for a recorded/predicted pair. Two of the three Card delivery time → Card delivery messages are in the list (ranks 8 and 9). The third, `train-01107`, ranks 11th, so the screen cannot show it. The partial answer therefore reflects a limitation of the interface.

**Correctness summary (11 measured questions):**
- **yes (7):** Q01 (guided), Q02, Q05, Q07, Q08, Q10 (reported separately) and Q12 (brief guidance).
- **partial (3):** Q03, Q04 and Q06.
- **no (1):** Q09 (first reading).

## Deviations from the protocol (actual)
- The student is the application's developer and knows its screens.
- Q01 was a guided practice attempt (no valid time and no click count).
- Q12 had brief guidance to inspect the model selector.
- Q04 was repeated after the confusion matrix had been explained.
- Q09's correct target values were supplied during review; the clicks include the correction.
- Some reference answers had been seen before the session, for example in the agent campaign records and in Stage 6. The protocol's "do not look at the reference answers before measuring" rule was therefore not fully met.
- Answers were reported through chat and screenshots instead of being typed into the CSV. The stop time was when the answer was reported, not when it was typed into `student_answer`.
- One click count is missing (Q03).
- This is one student's exploratory evaluation, not a general usability study.

## Preliminary comparison (reproducible; `python agent_evaluation.py compare-manual`)
This command is offline and read-only. It reads `manual_comparison.csv`, `agent_results.csv`, `agent_results_corrected.csv` and the execution plan, and writes `preliminary_comparison.csv` (one row per question) and `preliminary_comparison.json` (aggregates, exclusions and input hashes).

It uses only the **9 recorded agent executions (E01–E09)**:
- Missing executions are "not yet recorded", never failures.
- A repeated question is summarised by the median and range of its recorded executions. In the final analysis this will cover all three.
- Agent time aggregates use answered executions only. Requests and tokens count every recorded execution.
- Manual times and clicks enter aggregates only when valid. The like-for-like aggregate uses only the fully comparable set: independent, unguided measurements with a complete record and a complete answer.
- The output reports correctness only, never official-test figures.

> **Update 2026-12-09 (regenerated output only; not the final analysis):** after session 3, all 20 executions are recorded, and `compare-manual` was rerun. `preliminary_comparison.csv` / `.json` now report: agent 18 of 20 answered (E06 504, E17 503), passed original 13, C1 15, C1 + C2 16; 40 requests (median 2, range 1–4); 191,723 tokens (median 8,599.5); answered time median 20.9 s (3.1–125.6). Like-for-like questions unchanged (Q02, Q05, Q07, Q08): agent original 5 of 6, C1 6 of 6, C1 + C2 6 of 6 executions; agent time median of question medians 64.4 s (20.5–125.6); tokens median of question medians 9,350. Manual figures unchanged. The figures below are the 2026-12-07 snapshot (9 of 20). The interpretation and the final AT-06 analysis await the student's approval.

> **Update 2026-12-09 (correction C3, after `9163f0f`; regenerated output only):** `compare-manual` now reports a fourth scoring version. Agent passed: original 13, C1 15, C1 + C2 16, **C1 + C2 + C3 17** of 20 (C3 changed only E13; E12 kept failed by the student's AMB-22 decision). Like-for-like (Q02, Q05, Q07, Q08): 5 / 6 / 6 / 6 of 6. Manual figures unchanged. Not the final analysis.

**Agent as of 2026-12-07 (9 of 20 executions):**
- Completion: 8 answered; 1 infrastructure failure (E06, a 504).
- Correctness: original 5/9, C1 7/9, C1 + C2 8/9.
- Requests: 21 in total (median 2 per execution, range 2–4).
- Tokens: 96,466 in total (median 8,647, range 3,534–20,594).
- Time (answered executions): median 55.1 s, range 15.7–125.6 s.

**Manual:**
- API requests and LLM tokens: 0.
- Fully comparable set: Q02, Q05, Q07 and Q08, all correct. Time: median 15 s, range 10–20 s, 60 s in total. Clicks: median 3.5, range 1–4. (Q12, 15 s and 2 clicks, is excluded because of the brief guidance.)

**Like-for-like pairs available now (comparable manual measurement and at least one answered agent execution):** Q02, Q05, Q07 and Q08.

| | Manual | Agent (per question: median of recorded executions) |
|---|---|---|
| Correct | 4 / 4 | original 3 / 4 (Q02 failed only on the settings-provided run ID), C1 4 / 4, C1 + C2 4 / 4 |
| Completion | 4 / 4 | 4 / 4 answered |
| Time | median 15 s (10–20), total 60 s | median 67.6 s (20.5–125.6), total 281.3 s |
| Clicks / requests | median 3.5 clicks (1–4), 12 in total | median 2 API requests (2–4), 10 in total |
| LLM tokens | 0 | median 9,267 (8,479–19,947), 46,960 in total |

Q07 is a repeated question; only 1 of its 3 executions has been recorded.

**Excluded from the like-for-like aggregate (reported individually):**
- Q01: guided.
- Q03 and Q06: incomplete manual answers. In addition, the Q06 agent execution failed (504) and has no answer time.
- Q04: repeated after explanation.
- Q09: corrected during review.
- Q10: not equivalent, and its agent executions are not yet recorded.
- Q11: N/A.
- Q12: brief guidance (manual), and its agent execution is not yet recorded.

> **Superseded by the final analysis (2026-12-09):** see [stage7_final_evaluation.md](stage7_final_evaluation.md) §10. The final analysis corrects two points of the preliminary wording below. Q09's first reading is a selection mistake during the session (the method selector was left at its default) and is **not** attributed to the interface. Q06 had guidance to locate the relevant screen (student clarification, 2026-12-09) and stays partial.

**Preliminary observations, not conclusions (2026-12-07 wording, kept for the record):**
- On the four paired questions, both methods gave correct answers, and the manual method was faster: about 15 s per question against about 68 s for the agent, with no API or token cost.
- The agent needed no knowledge of the screens and returned grounded, cited values. Its time includes provider latency (some first requests took about 90 s) and excludes typing the question.
- The manual difficulties were all in tasks the screens support poorly or that need specific navigation: Q04's pair messages, Q03's exclusions, Q06's error rate and Q09's method selection. The agent answered Q03, Q04 and Q09 correctly with C1 + C2.
- These observations come from a small, non-blind, single-user session and from 9 of 20 agent executions. They must not be generalised.

**Timing is not perfectly equivalent.**
- Manual time runs from the first click to the reported answer and excludes reading the question.
- Agent time (`elapsed_s`) runs from the submitted question to the final answer. It excludes typing the question, and includes provider latency and the runner's pacing.

## Proposed post-evaluation usability improvements (NOT implemented at the time of this session)
> **Update (2026-12-09):** all six were implemented later, after Stage 7 closed, in a separate post-evaluation UI revision, committed in `c5f8948` and approved by the student and the independent review (`docs/ui_usability_revision.md`). The manual measurements in this file describe the **earlier** interface and are unchanged.

These come from the manual session. The interface must stay unchanged until the campaign (E10–E20) and the AT-06 analysis are complete. Implementing any of them later requires the student's approval and must not change frozen artifacts.

1. **Confusion matrix:** add a visible colour legend.
2. **Confusion matrix:** explain diagonal cells (correct), off-diagonal cells (mistakes) and the two independent colour-intensity scales.
3. **Misclassified messages:** add a recorded/predicted category-pair filter, so that every matching mistake can be retrieved, not only those among the ten most confident.
4. **Calibration and review rule:** make the statistics easier to find, and label the error rate among automatically routed messages next to the counts.
5. **Data overview:** use clearer terms that separate duplicate groups from conflicting-label exclusions, and show the excluded-row count under its own label.
6. **Explore request groups:** add short contextual explanations for the clustering metrics (ARI stability, mutual information); make the selected method more prominent.

## Remaining AT-06 requirements and decisions
- **Agent executions E10–E20** (Q10, Q11, Q12 and the repeats of Q01, Q04, Q07 and Q10): **recorded on 2026-12-09 (session 3).** The final comparison must use the median and range of all three executions of each repeated question, and must report the three scoring versions.
- **The rest of AT-06** belongs to the final analysis: repeated-run disagreements, incomplete requests, unsupported claims, and links from claims to traces.
- **Student decisions (2026-12-07):** the manual session is **accepted as the AT-06 manual measurement**, with all its documented methodological limitations; no additional manual measurements are required. Q06's strict **partial** classification is approved; the correctly derived error rate (8/211 = 3.79 %) is retained as a derived value. Q12 had brief guidance to inspect the model selector, so it is recorded as guided (`guided_brief`), not as a fully independent measurement, and is excluded from the comparable set.
- **Final AT-06 analysis done (2026-12-09):** [stage7_final_evaluation.md](stage7_final_evaluation.md) §10 and `results/agent_evaluation/final_comparison.csv` / `final_analysis.json` (`agent_evaluation.py final-analysis`). It was independently reviewed and approved by the student, and Stage 7 was closed on 2026-12-09 (`396c2e9`). This file's record of the session and its limitations is unchanged, and `manual_comparison.csv` is unchanged; the Q06 clarification is recorded in the final analysis.
