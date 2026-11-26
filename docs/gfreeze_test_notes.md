# G-FREEZE — official test evaluation notes for the report (2026-11-26)

_Approved in principle by the student (2026-11-26). Official test messages were first read only after the canonical freeze was verified (chronology: PROJECT_STATUS "G-FREEZE clarifications"). Every number below comes from the saved artifacts (`results/metrics.csv`, `results/calibration.csv`, `results/review_outcomes.csv`, `results/bootstrap.csv`, `results/test_mistakes.csv`, `results/test_duplicate_audit.csv`, `data/processed/test_manifest.json`). All decisions were frozen and verified before any test message was opened; nothing was tuned or changed afterwards._

## Freeze
- `config.json` `determined.freeze` holds the frozen payload SHA-256 `923dd1c13b9e46eae7d8e070b215f852992a2bf51ed86c22ea2fca9771fcdc92` (payload = `inputs` + `determined` without `freeze`; definition in the record) and the SHA-256 of `models/freeze_manifest.json`, `adeb48840fd277c1082df3f17bc020fba0abf73f0335a466cf2df6c6314957d1`.
- The manifest lists 45 frozen files (data subsets, intents, raw manifest, the three classifiers, the registry, `route_classifier.json`, the PCA and 18 clustering models, the clustering registry, the Stage 2 and Stage 4 result files, and the Stage 1A outputs).
- It also records the development blocks of `metrics.csv` / `predictions.csv` / `calibration.csv` as byte prefixes (1,884 / 6,120 / 78 rows).
- Frozen decisions: the 12 categories and their order; split seed 42; baseline; TF-IDF LR C = 10; MiniLM LR C = 10; Route = MiniLM with T = 0.7651891597215025; review threshold t = 0.7; K-means k = 12 seed 0.

## Official test subset
- Raw `test.csv`: 3,080 rows (checksum-verified). The 12-category filter keeps **480 messages, 40 per category**. Texts, labels and source IDs are unchanged; nothing was removed, corrected or resampled.
- **Duplicate audit (DEC-19, report-only):** 0 within-test duplicates. **3 test messages have a normalised duplicate in `train.csv`**, all with the same label and all in the development data:
  - `test-00554` ↔ `train-01722` (pin_blocked, selection)
  - `test-01432` ↔ `train-04476` (compromised_card, fit)
  - `test-02149` ↔ `train-06984` (change_pin, selection)

  One of the three (0.2 % of the test set) duplicates a fit message seen in training. Nothing was changed.

## Four models on the official test set (n = 480)

| Model | Accuracy | Macro-F1 | Mean log-loss |
|---|---|---|---|
| Category-frequency baseline (`baseline_freq`) | 0.0833 | 0.0128 | 2.5082 |
| TF-IDF (`tfidf_lr_C10`), original | 0.9375 | 0.9373 | 0.3879 |
| Encoder (`minilm_lr_C10`), original | 0.9437 | 0.9437 | 0.2290 |
| **Route** (`route_minilm_lr_C10_T0.7652`), adjusted | **0.9437** | **0.9437** | **0.1878** |

- Temperature scaling kept every predicted category (accuracy and confusion counts identical to the encoder) and **lowered test log-loss from 0.2290 to 0.1878**. CAL-06 says improvement on test was not guaranteed; here it occurred.
- Route on the development subsets for comparison:
  - fit: accuracy 0.9869, log-loss 0.0662
  - selection: accuracy 0.9304, log-loss 0.1986
  - calibration: accuracy 0.9258, log-loss 0.2668

  Test accuracy (0.944) is slightly higher than selection and calibration. With 230/229/480 messages this difference is within sampling noise and is not evidence of a better model.
- **Hardest categories (Route, test F1):** card_arrival 0.872, card_delivery_estimate 0.889, compromised_card 0.902, card_not_working 0.914. card_about_to_expire is perfect (1.000).
- **Largest confusions:**
  - card_arrival → card_delivery_estimate: 5
  - card_delivery_estimate → card_arrival: 4
  - card_payment_not_recognised → compromised_card: 4
  - compromised_card → card_not_working: 2
  - pin_blocked → change_pin: 2

## Confidence and review
- **Reliability** (test, encoder original vs Route adjusted):
  - the [0.9, 1.0] bin holds 293 → 382 messages after scaling; T < 1 sharpens the probabilities
  - empty bins ([0, 0.1), [0.1, 0.2)) stay undefined
  - full bins: `results/calibration.csv` (`subset = test`)
- **Threshold table on test** (reporting only; the threshold was **not** re-selected):

| t | Accepted | Wrong | Review | Coverage | Error |
|---|---|---|---|---|---|
| 0.5 | 469 | 20 | 11 | 0.9771 | 0.0426 |
| 0.6 | 454 | 15 | 26 | 0.9458 | 0.0330 |
| **0.7 (frozen)** | **439** | **12** | **41** | **0.9146** | **0.0273** |
| 0.8 | 417 | 7 | 63 | 0.8688 | 0.0168 |
| 0.9 | 382 | 3 | 98 | 0.7958 | 0.0079 |

- **Frozen rule t = 0.7, calibration vs official test:**

| | Calibration (rule chosen here, in-sample) | Official test (held out) |
|---|---|---|
| Enquiries | 229 | 480 |
| Automatically routed | 211 | 439 |
| Review required | 18 | 41 |
| Correct / incorrect automatic routes | 203 / 8 | 427 / 12 |
| Coverage | 92.14 % | 91.46 % |
| Error among automatic routes | 3.79 % | **2.73 %** |
| Accuracy among automatic routes | 96.21 % | 97.27 % |
| Classifier mistakes in total | 17 | 27 |
| Mistakes caught by review | 9 | 15 |
| Correct predictions sent to review | 9 | 26 |

- **On the official test set the accepted-error rate is 2.73 %, at most 5 %.** This is one held-out sample of 480 messages (12 errors); it is not a guarantee for future enquiries (p.9).
- The rule caught 15 of the 27 mistakes but sent 26 correct predictions to review. **All ten most confident test mistakes were routed automatically** (confidence 0.72–0.99), so the review rule cannot catch confidently wrong predictions.

## Paired bootstrap (TF-IDF vs encoder, original probabilities, official test)
- `tfidf_lr_C10` (C = 10) vs `minilm_lr_C10` (C = 10); n = 480.
- Mean test log-loss: TF-IDF 0.3879, encoder 0.2290.
- Δ = mean(TF-IDF loss − encoder loss) = **0.1589**.
- 1,000 paired resamples, seed 42; 2.5–97.5 % interval **[0.1222, 0.1992]**.
- **The interval lies wholly above zero, which supports lower encoder log-loss.**
- The interval concerns these fixed trained models and resamples only the test messages, assuming independent, comparable enquiries. It does not measure variation from retraining or from a different category selection.

## Ten test mistakes and three for discussion
The ten saved mistakes are Route's misclassifications, ordered by descending confidence (`results/test_mistakes.csv`). Three are informative:
1. **`test-01103`** (recorded card_payment_not_recognised → predicted compromised_card, confidence 0.990, auto-routed): "What should I do to get transactions off of my account if I didn't make them? My card must have been compromised and I need to freeze it asap!" The message explicitly says the card was compromised. This is label ambiguity between two genuinely overlapping categories rather than a model error in the usual sense, and it is the most confident mistake.
2. **`test-00005`** (card_arrival → card_delivery_estimate, 0.869, auto-routed): "When will I get my card?" This is the largest confusion pair in both directions (5 + 4 mistakes). "When will I get my card" fits both "my card has not arrived" and "how long does delivery take"; the categories differ in context the message does not give.
3. **`test-00555`** (pin_blocked → card_not_working, 0.936, auto-routed): "My card's frozen, what can I do?" The text never mentions a PIN, and "frozen" reads like a non-working card. The recorded label depends on information outside the message.

## Limitations
- One held-out sample of 480 messages; small per-category counts (40) make per-category scores noisy.
- Three test messages duplicate development messages (one in fit).
- Label ambiguity between the confused categories limits achievable accuracy.
- The review rule does not catch confident mistakes.
