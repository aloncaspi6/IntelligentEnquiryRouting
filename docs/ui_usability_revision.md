# Post-evaluation UI usability revision (2026-12-09)

**Status (current, 2026-12-09):** completed, **independently reviewed** (ChatGPT reviewed the committed implementation and approved it), **approved by the student after manual inspection** (both student-reported), and **committed and pushed in `c5f8948`** ("post-evaluation UI usability improvements"). No later change. _History:_ the revision was implemented and handed over for review uncommitted. It was started from commit `396c2e9` ("stage 7 final evaluation") after Stage 7 was closed. The independent review and the student approved Stage 7, and the student approved this separate revision.

## Why it was made, and what it does not change
The AT-06 manual session (`docs/stage7_manual_comparison.md`) and the Stage 7 final analysis (`docs/stage7_final_evaluation.md` §10, §12) found six usability problems. The clearest was the worked request (Q04): the agent retrieved all three Card delivery time → Card delivery mistakes in every run, but the manual interface showed only two. The third ranks 11th and the list showed only the ten most confident mistakes, with no filter.

This is a **post-evaluation improvement**:
- **The experiment used the earlier interface.** The AT-06 manual measurements and the 20 agent executions evaluated the interface as it was before this revision. Those results are kept exactly as recorded.
- **Nothing was repeated or replaced.** No measurement was repeated or replaced, and no result claims that the revised interface was used.
- **No new statistic.** Every value shown is read from the saved, frozen artifacts through the existing data layer. Nothing is trained, refitted, recalibrated or re-selected.
- **The agent is untouched.** `app_data.py`, the agent, its tools, its prompt and its evaluation conditions are byte-identical. A check compares them with the code hashes recorded in `agent_tests.json`, and the new helpers live in a separate module, `app_guide.py`.
- **No frozen artifact or record changed.** Data, models, predictions, the temperature, the threshold, the clustering artifacts, the campaign records and `manual_comparison.csv` are unchanged.
- **No dependency or design change.** No dependency was added. Colours, navigation, screens and existing functions are unchanged.

## Changes by screen

### Compare models
- **Confusion-matrix legend (permanently visible above the matrix):**
  - rows = recorded category (true label), columns = predicted category (model suggestion);
  - blue diagonal = correct, with the total and the darkest value;
  - gold off-diagonal = mistakes, with the total and the darkest value;
  - a dot means 0 messages with that pair;
  - the blue and gold scales are independent, so colours are compared only within one colour; the number in each cell is the exact count.
  - The axis titles now also name the true label and the model suggestion.
- **Misclassified messages:**
  - *Recorded category* and *Predicted category* filters, offering only categories that have mistakes for the selected model and subset. A filter resets to "Any" when that category has no mistakes after the model or subset changes.
  - A *Show every matching mistake* switch. When it is off, the view stays compact: the ten most confident mistakes, exactly as before.
  - The total number of matching mistakes, with a hint when more exist than are shown.
  - The five most frequent recorded → predicted pairs.
  - A clear empty-state message when a filter combination has no mistakes.
  - Full message text, source IDs and confidence are kept, and the full-message reader works on the filtered list. The download exports the displayed (filtered) rows with the original column names.
- **Short explanations:** captions and ⓘ tooltips for accuracy, precision, recall, F1, macro-F1, log-loss, C, confidence, temperature scaling, calibration, coverage and the review threshold.
- **Saved review-rule outcomes are easier to find:**
  - The third tab is renamed "Confidence and review rule". The outcomes now open the tab, under "Saved review rule · what happens to the messages", for the selected subset and the official test set.
  - Four separate tiles: *Routed automatically* (with coverage), *Sent to human review*, *Wrong automatic routes* and *Error among automatic routes* (wrong ÷ routed automatically).
  - An undefined error stays "Undefined" (DEC-25).

### Data overview
- **"What the four data subsets are for":** an expander with one card each for fit, selection, calibration and official test. The test card states that test data is held out and not shown on this screen.
- **Dataset scope:** a caption explains that every number comes from the 1,530 development messages of the 12 selected categories, unless it is labelled as the full original training file.
- **Duplicates and exclusions:** a visible table keeps the full original training file (77 categories: 10,003 rows, 4 duplicate groups, 8 messages in them, 0 conflicting groups, 0 rows excluded) apart from the selected 12 categories (1,530 rows, 3 groups, 6 messages, 0, 0; 1,530 used for development). A *Meaning* column defines each term.
- **KPI tiles:** separate *Duplicate groups* and *Rows excluded* tiles. The *Categories* tile says "of the 12 selected (BANKING77 has 77)".
- **Long messages:** a caption explains how to read truncated messages.

### Explore request groups
- **Selection strip:** shows the method, k and selected group in large type, with an "Approved default setting" or "Alternative setting" badge and a reminder that group numbers are arbitrary labels.
- **Tooltips:** for the method, k and the group ID.
- **Metric explanations:** stability (mean ARI) is explained under the tiles; mean ARI, H(Y), observed MI and the shuffle range under the quality table.
- **Representative messages:** each card is labelled "#rank · Source ID". It shows the recorded category as a badge and the score in full words (distance to centre, or membership probability), with an explanation of what the score means.

### All screens
- **Readable column headings** in plain words, for example "Recorded category" and "Error among automatic routes". The CSV downloads keep the original column names, so existing exports are unchanged.
- **Route an enquiry:** one caption explains confidence and the review threshold.
- **Ask the analysis agent:** unchanged on purpose. The revision makes no change to the agent or its screen.

## Verification (actual)
- **New checks:** `checks/test_ui_usability.py` (50 checks), plus the new module added to the existing "app never trains" check:
  - The legend totals agree with every saved model × subset matrix.
  - The legend explains every element.
  - The compact view equals the original ten-row list for every model × subset.
  - *Show every matching mistake* returns every saved mistake.
  - Single-side and pair filters work, and empty results are handled.
  - **All three Q04 messages (`train-01024`, `train-01115`, `train-01107`) are retrievable for the encoder and Route classifiers on selection, while the earlier ten-row list exposed only two.**
  - The review tiles add up, and an undefined error stays Undefined.
  - The duplicate table matches the saved facts.
  - No evaluated agent code changed; the new module opens no file; the agent tools still refuse the test split.
  - Streamlit AppTest screens: the legend is visible without a click, the Q04 filter shows exactly the three messages, *show all* shows all 27 official-test mistakes, and the empty state appears.
- **Mutation checks:** 8 deliberate faults were each caught, then the originals were restored and their SHA-256 verified:
  - *show all* ignored;
  - the predicted-category filter ignored;
  - the full list limited to ten;
  - the zero-cell legend removed;
  - zero cells miscounted;
  - the total capped;
  - the development row count wrong;
  - the legend not rendered on the screen.
- **Full suite:** `pytest checks` → 546 passed. The freeze is verified and `test-06de1b2430ad` is reproduced.
- **Stage 7 results:** `evaluate`, `compare-manual` and `final-analysis` regenerate byte-identical files.
- **Clean tree outside the revision:** no change under `data/`, `models/`, `results/` or `config.json`, and `git diff --check` is clean.
- **Visual inspection:** **not performed by the AI.** One headless-Chrome screenshot attempt captured only Streamlit's loading skeleton. Following the student's standing instruction not to debug automated screenshots, it was not pursued. The checks above are automated (AppTest renders the screens in-process, without a browser). The student's manual inspection is the visual check: **after the handover, the student inspected the revised screens manually and approved them** (student-reported). The AI made no visual inspection of its own.

## Limitations
- The revision has not been evaluated with users. Whether it improves manual task performance is untested; the AT-06 results describe the earlier interface only.
- The filters show only the saved predictions. Official-test mistakes are visible on Compare models as before, and agent access is unchanged.
