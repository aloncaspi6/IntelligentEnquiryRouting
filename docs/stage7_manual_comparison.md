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
