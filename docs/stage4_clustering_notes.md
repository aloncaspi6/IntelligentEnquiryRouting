# Stage 4 — clustering notes for the report (evidence, 2026-11-26)

_Approved in principle by the student (2026-11-26). Every number and message below comes from the saved Stage 4 artifacts (`results/clustering_results.csv`, `results/cluster_groups.csv`, `results/clusters.csv`, `data/processed/fit.csv`); the group listings were generated from those files, not written by hand. Recorded categories were used only after fitting, to describe and assess the groups._

## Setup
- **Data:** the 1,071 fit messages only. Embeddings are the frozen MiniLM vectors (384-d, unit length), byte-identical to the Stage 2 fit embeddings (SHA-256 matches `model_registry.json`).
- **PCA:** one shared PCA (`svd_solver="full"`), 384 → 20 dimensions, fitted on the fit embeddings only. Cumulative explained variance at 20 components: **0.6898** (PC1 0.1185; 5 PCs 0.3875; 10 PCs 0.5398; 15 PCs 0.6299).
- **Runs:** K-means (`n_init=10`, `max_iter=300`, `tol=1e-4`) and a diagonal Gaussian mixture (`reg_covar=1e-6`, `n_init=5`, `max_iter=300`, `tol=1e-3`, k-means initialisation), k ∈ {6, 12, 18} × seeds {0, 1, 2}. All 18 runs converged (K-means 8–15 iterations, mixtures 5–29). No run has an empty group.

## Group-quality table (seed pairs on the same 1,071 messages; association and shuffles on seed 0)

| Method | k | ARI 0–1 | ARI 0–2 | ARI 1–2 | Mean ARI | H(Y) | Observed MI | Shuffled mean | Shuffled 2.5–97.5 % |
|---|---|---|---|---|---|---|---|---|---|
| K-means | 6 | 0.684 | 0.956 | 0.665 | 0.768 | 2.4626 | 1.3170 | 0.0261 | 0.0192–0.0340 |
| K-means | **12** | 0.896 | 0.876 | 0.961 | **0.911** | 2.4626 | 1.8586 | 0.0589 | 0.0457–0.0727 |
| K-means | 18 | 0.750 | 0.800 | 0.762 | 0.771 | 2.4626 | 1.9186 | 0.0932 | 0.0776–0.1101 |
| Gaussian mixture | 6 | 0.536 | 0.545 | 0.893 | 0.658 | 2.4626 | 1.2515 | 0.0260 | 0.0174–0.0352 |
| Gaussian mixture | 12 | 1.000 | 0.759 | 0.759 | 0.839 | 2.4626 | 1.7059 | 0.0589 | 0.0465–0.0724 |
| Gaussian mixture | 18 | 0.676 | 0.614 | 0.727 | 0.672 | 2.4626 | 1.9434 | 0.0951 | 0.0831–0.1147 |

- The 2.5–97.5 % shuffle values form a reference range of MI under random relabelling with the groups held fixed (a permutation null distribution for this fit sample). They are not a confidence interval for a population MI.
- In every setting the observed MI is far above all 100 shuffled values (`n_shuffled_ge_observed = 0`): the groups are strongly associated with the recorded categories, far beyond what group sizes alone produce.
- **MI is not a quality ranking.** The shuffled reference itself rises with k (≈0.026 at k=6, ≈0.059 at k=12, ≈0.093–0.095 at k=18), and more groups can always split categories more finely. The highest MI (mixture k=18) comes with the second-lowest stability. MI was therefore not the deciding criterion.

## Default: K-means, k = 12 (seed-0 run `kmeans_k12_s0`) — approved
- **Most stable:** all three ARIs ≥ 0.876 (mean 0.911). The next best is the mixture with k=12 (0.839), whose seed 2 disagrees with seeds 0/1 (0.759).
- **No empty or tiny groups:** sizes 33–116.
- **Groups are support themes.** 8 of 12 groups have one recorded category for ≥ 85 % of members: activation (g1, 95 %), change PIN (g4, 98 %), PIN blocked (g7, 95 %), expiry (g9, 96 %), linking a card in the app (g11, 92 %), US delivery time (g0, 91 %), declined payment (g8, 90 %), unrecognised payment (g3, 85 %).
  - _Correction (2026-12-28, after the assessment): this line said "9 of 12". The saved group sizes and category counts give 8, the eight groups listed here. The choice of K-means, k = 12, is unchanged. The frozen decision texts in `config.json` and `clustering_registry.json` (and the constant in `train_evaluate.py` that must match them) still say "9 of 12" and are deliberately not edited; the application computes the count instead._
- **The mixed groups are interpretable.** g6 is a card-security group (compromised 57, lost/stolen 31, unrecognised payment 17). g5 is card arrival 67 + delivery estimate 38, i.e. one delivery theme. g2 is card not working 69 + declined 25. g10 is a "where is my card / find my card" group (arrival 37, lost/stolen 26, linking 20; top share 0.32).
- **Why not the others.** k=18 splits themes that a manager would want together (K-means k=18: PIN blocked in g0 (53) and with change PIN in g16 (37/23); card arrival in g10, g12 and g6) and is less stable. k=6 merges distinct themes (K-means k=6 g0: change PIN 86 + PIN blocked 75; g2: unrecognised 111 + declined 83 + compromised 17) and is less stable. The mixtures produce a large catch-all group (k=6: 341 messages at top share 0.32; k=12: 215 messages at top share 0.27).

## Mixed and unstable groups (actual cross-tabulations of seed pairs)
- **K-means k=6, seed 0 vs seed 1 (ARI 0.684):** seed-0 group 4 (delivery estimate / expiry / arrival, 191 messages) splits into seed-1 groups 0 (69) and 3 (100). Seed-0 groups 3 (135 of 138) and 5 (223 of 238) merge into seed-1 group 5 (384 messages). The coarse delivery/expiry/arrival grouping is not stable at k=6.
- **Gaussian mixture k=6, seed 0 vs seed 1 (ARI 0.536):** seed-0 group 1 (activation/linking/not working, 341) splits 258 / 78, and seed-0 group 5 (arrival/delivery, 171) splits 82 / 89.
- **Gaussian mixture k=12, seed 0 vs seed 2 (ARI 0.759):** seed 0 and seed 1 are identical (ARI 1.000), but the 215-message mixed group 7 (compromised 59, lost/stolen 50, unrecognised 31, …) splits into seed-2 groups 1 (142) and 8 (58). Seed-0 group 8 (card tracking, 68) also splits 32 / 34.
- **K-means k=12 (default), seed 0 vs seed 2 (ARI 0.876):** nearly one-to-one. The only notable change: security group 6 (105) splits 73 / 32, the 32 joining the "where is my card" group. This is the expected boundary between "card possibly stolen" and "card missing".

## Notes and limitations
- Group-membership probabilities (mixture) are not category probabilities and are never used by Route.
- Mixture representatives: membership probabilities are often essentially 1. 181 of 9,639 mixture assignments have probability exactly 1.0 in float64, as do 35 of the 180 seed-0 mixture representatives. Among exact ties the source-ID tie-breaker decides, so those representatives are "certain members" rather than uniquely "most typical".
- Recorded labels contain some ambiguity (e.g. lost vs compromised), which limits how pure any unsupervised group can be.
- PCA keeps 69 % of the embedding variance. The grouping describes that representation, not the full 384-d space.
- The decision may not be changed because of official test results.

## Three groups per method/count (seed-0 runs)
Selection rule, applied identically to every setting and with no hand-picking: the most coherent non-empty group (highest top-category share, then larger), the largest group, and the most mixed group (lowest top-category share); the next candidate is used when a group was already listed. Representatives are listed in rank order (K-means: nearest to the centre in PCA space; mixture: highest membership probability; ties by source ID).

### kmeans_k6_s0 (mean ARI 0.768; MI 1.317 nats; shuffled 97.5th pct 0.034)

- **Group 1** (most coherent; 122 messages; top category share 0.89): `activate_my_card` 108, `card_linking` 14
  - `train-09283` (activate_my_card): "Do you know the process how to activate my card?"
  - `train-09259` (activate_my_card): "I have my card now how do I activate it?"
  - `train-09197` (activate_my_card): "Activate my card"
  - `train-09184` (activate_my_card): "How do i activate my card"
  - `train-09265` (activate_my_card): "I would like to have assistance with activating my card."
- **Group 5** (largest; 238 messages; top category share 0.29): `card_not_working` 68, `lost_or_stolen_card` 54, `compromised_card` 42, `card_arrival` 27, `declined_card_payment` 24, `card_linking` 8, `card_payment_not_recognised` 6, `pin_blocked` 4, `card_about_to_expire` 3, `activate_my_card` 2
  - `train-01284` (card_not_working): "What do I do if the machine rejects my card?"
  - `train-01524` (lost_or_stolen_card): "I can't find my card! What should I do?"
  - `train-01269` (card_not_working): "What do I do? My card is broken."
  - `train-01343` (card_not_working): "Please help me! My physical card isn't working right."
  - `train-01299` (card_not_working): "Out of the blue, my card stopped working."
- **Group 4** (most mixed; 191 messages; top category share 0.39): `card_delivery_estimate` 74, `card_about_to_expire` 72, `card_arrival` 44, `compromised_card` 1
  - `train-01008` (card_delivery_estimate): "When can I expect my card? I live in the US."
  - `train-01113` (card_delivery_estimate): "what is the leadtime for a new card to show up in the mail?"
  - `train-01094` (card_delivery_estimate): "When will I get my card shipped to me?"
  - `train-00137` (card_arrival): "I was issued a new card a week ago but still haven't received it. How long will it be until I receive it?"
  - `train-00027` (card_arrival): "When will I recieve my new card?"

### kmeans_k12_s0 (mean ARI 0.911; MI 1.859 nats; shuffled 97.5th pct 0.073)

- **Group 4** (most coherent; 86 messages; top category share 0.98): `change_pin` 84, `pin_blocked` 2
  - `train-07001` (change_pin): "At what ATM can I change my PIN?"
  - `train-06908` (change_pin): "Is there a way yo change my PIN?"
  - `train-06923` (change_pin): "I am on vacation in Spain and need to change my pin."
  - `train-06958` (change_pin): "I want to change my PIN."
  - `train-06883` (change_pin): "Is it possible for me to change my PIN number?"
- **Group 10** (largest; 116 messages; top category share 0.32): `card_arrival` 37, `lost_or_stolen_card` 26, `card_linking` 20, `card_about_to_expire` 18, `card_delivery_estimate` 10, `compromised_card` 2, `pin_blocked` 2, `card_payment_not_recognised` 1
  - `train-01549` (lost_or_stolen_card): "Is there any way for you to find my card?"
  - `train-00233` (card_linking): "Where do I scan my card?"
  - `train-01531` (lost_or_stolen_card): "I misplaced my card and I dont know where the last place is where I used the card last. Can you look at my account and tell me the last place I used the card?"
  - `train-01012` (card_delivery_estimate): "i need to expedite my card"
  - `train-00111` (card_arrival): "Can you please tell me where my card is? I ordered it 2 weeks ago!"
- **Group 6** (most mixed; 105 messages; top category share 0.54): `compromised_card` 57, `lost_or_stolen_card` 31, `card_payment_not_recognised` 17
  - `train-04541` (compromised_card): "My card data has been exposed."
  - `train-04512` (compromised_card): "my card details could be stolen, as i didnt make these transactions"
  - `train-04518` (compromised_card): "What do I do if I think someone has used my card?"
  - `train-04535` (compromised_card): "I think my card has been compromised in some way."
  - `train-04478` (compromised_card): "What can I do if my card details where stolen from my car? I think they used my card to buy gas."

### kmeans_k18_s0 (mean ARI 0.771; MI 1.919 nats; shuffled 97.5th pct 0.110)

- **Group 0** (most coherent; 53 messages; top category share 1.00): `pin_blocked` 53
  - `train-01765` (pin_blocked): "My PIN got blocked, help."
  - `train-01769` (pin_blocked): "Too many times I entered the incorrect PIN. How can I get my account unblocked?"
  - `train-01772` (pin_blocked): "I was blocked by using the wrong pin too many times, can you help me?"
  - `train-01728` (pin_blocked): "My PIN has been blocked."
  - `train-01775` (pin_blocked): "I entered the pin incorrectly too many times and now it is blocked. Can you help?"
- **Group 3** (largest; 110 messages; top category share 0.95): `activate_my_card` 104, `card_linking` 6
  - `train-09283` (activate_my_card): "Do you know the process how to activate my card?"
  - `train-09197` (activate_my_card): "Activate my card"
  - `train-09184` (activate_my_card): "How do i activate my card"
  - `train-09259` (activate_my_card): "I have my card now how do I activate it?"
  - `train-09257` (activate_my_card): "I need to activate my card, how is that done?"
- **Group 14** (most mixed; 62 messages; top category share 0.52): `declined_card_payment` 32, `card_payment_not_recognised` 26, `card_not_working` 3, `card_arrival` 1
  - `train-05881` (declined_card_payment): "My card payment wasn't accepted."
  - `train-05883` (declined_card_payment): "My card payment did not go through."
  - `train-05891` (declined_card_payment): "My card payment didn't go through."
  - `train-05860` (declined_card_payment): "The payment for the card did not go through"
  - `train-05963` (declined_card_payment): "The card payment I made didn't work."

### gaussian_mixture_k6_s0 (mean ARI 0.658; MI 1.252 nats; shuffled 97.5th pct 0.035)

- **Group 3** (most coherent; 70 messages; top category share 0.97): `card_about_to_expire` 68, `activate_my_card` 1, `compromised_card` 1
  - `train-09569` (card_about_to_expire): "When my card expires what is the cost of a replacement and how fast?"
  - `train-09597` (card_about_to_expire): "How do I order a new card if my current one is about to expire?"
  - `train-09572` (card_about_to_expire): "My card will expire next month, will I need to order a new one?"
  - `train-09611` (card_about_to_expire): "If my card is going to expire this month, do I need to order a new one?"
  - `train-09600` (card_about_to_expire): "Do I need to order a new card before it expires?"
- **Group 1** (largest; 341 messages; top category share 0.32): `activate_my_card` 108, `card_linking` 96, `card_not_working` 55, `lost_or_stolen_card` 53, `compromised_card` 13, `card_arrival` 5, `card_delivery_estimate` 3, `pin_blocked` 3, `declined_card_payment` 2, `card_about_to_expire` 2, `card_payment_not_recognised` 1
  - `train-09261` (activate_my_card): "How do I activate my card so I can start using it?"
  - `train-09238` (activate_my_card): "What do I do to activate?"
  - `train-09257` (activate_my_card): "I need to activate my card, how is that done?"
  - `train-09259` (activate_my_card): "I have my card now how do I activate it?"
  - `train-09222` (activate_my_card): "I want to start using my card, how do I activate it?"
- **Group 4** (most mixed; 296 messages; top category share 0.40): `card_payment_not_recognised` 117, `declined_card_payment` 103, `compromised_card` 46, `card_not_working` 18, `lost_or_stolen_card` 4, `pin_blocked` 4, `card_arrival` 2, `activate_my_card` 2
  - `train-03494` (card_payment_not_recognised): "I have an unusual payment in my statement"
  - `train-03496` (card_payment_not_recognised): "Hi something is going on with the app. I see some payments I didn't make?"
  - `train-03503` (card_payment_not_recognised): "I don't recognize what this payment on my statement would be for."
  - `train-03508` (card_payment_not_recognised): "A payment on my statement is wrong."
  - `train-03516` (card_payment_not_recognised): "There is payment showing that I didn't do."

### gaussian_mixture_k12_s0 (mean ARI 0.839; MI 1.706 nats; shuffled 97.5th pct 0.072)

- **Group 1** (most coherent; 79 messages; top category share 0.99): `activate_my_card` 78, `card_linking` 1
  - `train-09283` (activate_my_card): "Do you know the process how to activate my card?"
  - `train-09184` (activate_my_card): "How do i activate my card"
  - `train-09258` (activate_my_card): "I would like to activate my card what do I need to do?"
  - `train-09308` (activate_my_card): "I want to activate my card, how do I do it?"
  - `train-09265` (activate_my_card): "I would like to have assistance with activating my card."
- **Group 7** (largest; 215 messages; top category share 0.27): `compromised_card` 59, `lost_or_stolen_card` 50, `card_payment_not_recognised` 31, `activate_my_card` 26, `card_linking` 23, `card_arrival` 10, `card_not_working` 6, `pin_blocked` 5, `declined_card_payment` 3, `change_pin` 1, `card_about_to_expire` 1
  - `train-01540` (lost_or_stolen_card): "How do I deactivate a stolen card?"
  - `train-04468` (compromised_card): "There are strange transactions on my account. What should I do if I think someone stole my details?"
  - `train-04481` (compromised_card): "What should I do if I think someone is using my card without my permission?"
  - `train-04494` (compromised_card): "What should I do if I think there are unauthorized transactions?"
  - `train-09329` (activate_my_card): "If you to to account, hit activate, and follow the instructions, you can activate it in just a few seconds."
- **Group 8** (most mixed; 68 messages; top category share 0.50): `card_arrival` 34, `card_about_to_expire` 17, `card_delivery_estimate` 10, `card_linking` 4, `lost_or_stolen_card` 3
  - `train-00130` (card_arrival): "how can i track card you sent"
  - `train-00098` (card_arrival): "I would like to track a card sent to me, how do I do that?"
  - `train-00133` (card_arrival): "I need to track the card sent to me."
  - `train-09563` (card_about_to_expire): "Is there a way to order a new card while in China?"
  - `train-09524` (card_about_to_expire): "Is it possible to get a new card in China?"

### gaussian_mixture_k18_s0 (mean ARI 0.672; MI 1.943 nats; shuffled 97.5th pct 0.115)

- **Group 5** (most coherent; 43 messages; top category share 1.00): `change_pin` 43
  - `train-06892` (change_pin): "Can I change my PIN at my local bank?"
  - `train-06904` (change_pin): "Can I change my pin at an atm?"
  - `train-06952` (change_pin): "Am I able to change my PIN at certain cash machines?"
  - `train-06903` (change_pin): "Can I change my PIN at any ATM?"
  - `train-06976` (change_pin): "Can I change my PIN without going to a bank branch?"
- **Group 0** (largest; 118 messages; top category share 0.43): `compromised_card` 51, `card_payment_not_recognised` 31, `activate_my_card` 14, `lost_or_stolen_card` 7, `card_not_working` 5, `declined_card_payment` 4, `card_arrival` 2, `pin_blocked` 2, `change_pin` 2
  - `train-04462` (compromised_card): "I don't recognize some transactions. Is someone else using it?"
  - `train-04464` (compromised_card): "How do I stop fraud to my account?"
  - `train-04468` (compromised_card): "There are strange transactions on my account. What should I do if I think someone stole my details?"
  - `train-04494` (compromised_card): "What should I do if I think there are unauthorized transactions?"
  - `train-04524` (compromised_card): "Questionable transactions on my account."
- **Group 16** (most mixed; 80 messages; top category share 0.35): `lost_or_stolen_card` 28, `card_linking` 25, `card_arrival` 11, `card_delivery_estimate` 10, `pin_blocked` 3, `activate_my_card` 1, `compromised_card` 1, `card_about_to_expire` 1
  - `train-01492` (lost_or_stolen_card): "I can't find my card, it is lost."
  - `train-01012` (card_delivery_estimate): "i need to expedite my card"
  - `train-01493` (lost_or_stolen_card): "My card is lost! Please help me!"
  - `train-01034` (card_delivery_estimate): "Give me my card, I need it now!"
  - `train-01553` (lost_or_stolen_card): "I lost my card. Can you help me?"
