# Stage 1A — Category proposal (approved 2026-11-25)

**Status: APPROVED 2026-11-25. The recommended set is frozen without substitutions in `data/intents.json`.** The two alternatives below were not adopted. Student's rationale: a coherent banking support domain, enough training examples, and meaningful opportunities for classification, calibration, clustering and error analysis. **The "potential confusion" entries are hypotheses, not established experimental results.**

- **Evidence used:** `train.csv` only (BANKING77, PolyAI, commit `9d08145`). The official test file was checked only for structure and total row count; no test messages, labels or distributions were looked at.
- **Generated from:** `results/stage1a/train_category_summary.csv` (output of `python data.py explore`). Representative messages are `data.sample_examples(…, n=3, seed=42)`, drawn at random from usable rows, so they aren't hand-picked.
- **Usable** means after excluding conflicting-label duplicate groups across all 77 categories (DEC-14). The training file has **0 conflicting groups**, so usable = original for every category.

## Training-data facts relevant to selection
- 10,003 messages, 77 labels (they match `categories.json`). Per-category counts: min 35 (`contactless_not_working`), median 127, max 187 (`card_payment_fee_charged`).
- Text length over all training messages: median 47 characters / 10 words; 5th–95th percentile 26–152 characters; maximum 433 characters / 79 words.
- Normalised duplicates (DEC-03): 4 groups, 8 rows, each pair differing only in leading/trailing newlines or spaces, and all with the same label: `card_not_working`, `pin_blocked`, `atm_support`, `change_pin`. **Conflicting groups: 0.**
- Sensitivity check (information only; not adopted): if punctuation were also ignored, there would be 12 groups / 24 rows, still with 0 conflicts.

## Recommended set — "Card services desk" (12 categories, 1,530 usable messages)

Theme: the full card lifecycle (delivery → activation/linking → PIN → faults/declines → fraud/loss → expiry). This gives the manager one coherent queue. It also includes several deliberately close pairs, so the confusion matrix, review rule and agent mistake question (PDF p.20) have real errors to inspect.

Usable counts range 82–168 (max/min ratio 2.05). At 15%, the smallest category gives about 12 messages in each of the selection and calibration subsets. Three of the four duplicate groups fall in this set (6 rows), so the grouped split gets exercised on real data.

| # | Label | Display name | Definition | Original | Usable | Representative training messages (seed 42) |
|---|---|---|---|---|---|---|
| 1 | `card_arrival` | Card delivery | A card the customer has ordered or been sent has not arrived yet; asks where it is or how to track it. | 153 | 153 | `train-00084` If I ordered my new card last week, how much longer should I wait to receive it?<br>`train-00086` Where is my new card if I haven't received it yet?<br>`train-00097` Is there a reason my new card hasn't arrived? |
| 2 | `card_delivery_estimate` | Card delivery time | How long delivery takes, delivery options, or expediting/fast-tracking a card before it is overdue. | 112 | 112 | `train-01046` When will my card come? I need it as soon as possible!<br>`train-01071` Send me my card now! ASAP<br>`train-01010` Can I get my card fast tracked? |
| 3 | `activate_my_card` | Card activation | How to activate a newly received card. | 159 | 159 | `train-09257` I need to activate my card, how is that done?<br>`train-09334` My new card has arrived, what's the activation procedure?<br>`train-09307` I need to do a card activation. |
| 4 | `card_linking` | Link card to app | Adding/linking a card to the app, or re-linking a card that was found after being reported lost. | 139 | 139 | `train-00288` if i found a lost card can i put it back in app<br>`train-00219` I found my card in my jacket this morning, so can I reactivate it?<br>`train-00184` I want my card I just received to show up in the app. How do I do that? |
| 5 | `card_not_working` | Card not working | The card does not work in general (broken, rejected by machines) without a specific payment being named. | 112 | 112 | `train-01285` Something's wrong my card won't work.<br>`train-01310` Currently I can't get my card to work.<br>`train-01249` How do I fix a broken card? |
| 6 | `declined_card_payment` | Declined card payment | A specific card payment or purchase was declined and the customer asks why. | 153 | 153 | `train-05920` Why was my new card declined?<br>`train-05922` Why do you keep declining my payment? I tried several times already with this card and it is just not working.<br>`train-05933` Why would you decline my card? |
| 7 | `card_payment_not_recognised` | Unrecognised card payment | A card payment appears that the customer does not recognise or did not make. | 168 | 168 | `train-03619` I believe there is a mistake because a payment I didn't make shows in my app.<br>`train-03512` I looked at my statement and found a payment I and found a mistake.<br>`train-03601` I didn't make this payment and it's on my app |
| 8 | `compromised_card` | Compromised card | The customer believes someone else is using the card or card details (fraud). | 86 | 86 | `train-04534` Somebody used my card without my knowledge!<br>`train-04459` I think someone is using my card without my permission!<br>`train-04529` How do I report possible fraudulent activity on my account? |
| 9 | `lost_or_stolen_card` | Lost or stolen card | The physical card is lost or stolen; asks to freeze, block or replace it. | 82 | 82 | `train-01505` My wallet was stolen, along with my cards. How do I put a freeze on my cards and order a new one?<br>`train-01475` Has there been any activity on my card today?<br>`train-01497` I thought I left my card at a restaurant, but they claim not to have it and now I don't have any idea where it is. I'm so worried that someone might be using it fraudulently. Is there any way to look into this? |
| 10 | `pin_blocked` | PIN blocked | The PIN is blocked after too many wrong attempts; asks how to unblock. | 115 | 115 | `train-01748` What if I type in the wrong PIN too many times?<br>`train-01671` I locked myself out of my account, how do I unblock my PIN?<br>`train-01707` I entered in the wrong PIN.  Please help me unlock my account. |
| 11 | `change_pin` | Change PIN | How or where to change the card PIN. | 122 | 122 | `train-06901` If i want to change my pin number can I directly from an ATM?<br>`train-06928` I must change my PIN as soon as possible.<br>`train-06930` Where do I need to go to change my PIN? |
| 12 | `card_about_to_expire` | Card expiring / replacement | The card is expiring or has expired; asks about getting a replacement, cost and timing. | 129 | 129 | `train-09570` I will need a new card because mine is almost expired.  How fast do I get a replacement and what is the cost?<br>`train-09555` When will I get a new card when I order it, and how much will it cost.<br>`train-09534` My card's expiring a month from now, should I place an order for the new card? |

| Label | Justification for inclusion | Potential confusion with other selected categories (hypothesis) |
|---|---|---|
| `card_arrival` | Mandatory (PDF p.1, p.3); anchors the delivery theme. | `card_delivery_estimate` ("it hasn't come" vs "when will it come"); `card_about_to_expire` (timing of a replacement card). |
| `card_delivery_estimate` | Separates "not yet arrived" complaints from "how long / can it be faster" questions, which need different handling. | `card_arrival`: the hardest expected pair. In training, wording overlaps (e.g. `card_delivery_estimate` includes "How long until the card arrives?"; `card_arrival` includes "How much longer until I get my new card?"). |
| `activate_my_card` | Simple self-service request and one of the larger selected classes (159); a plausible candidate for automatic routing. | `card_linking` ("activate and link", "reactivate"). |
| `card_linking` | Covers the PDF's own example ("Can I reactivate a card?" → `card_linking`, p.3); a distinct back-office action. | `activate_my_card`; `lost_or_stolen_card` (found/lost wording). |
| `card_not_working` | General card faults; tests whether the model separates these from declined payments. | `declined_card_payment` ("wouldn't go through"); `pin_blocked`. |
| `declined_card_payment` | Time-sensitive payment issue with a clear support action (explain the decline). | `card_not_working`; `pin_blocked` (PIN-related declines). |
| `card_payment_not_recognised` | Entry point for dispute/fraud triage; the largest selected class (168). | `compromised_card` ("a payment I didn't make" vs "someone is using my card"). |
| `compromised_card` | Security-critical; these enquiries need fast escalation. | `card_payment_not_recognised`; `lost_or_stolen_card`. |
| `lost_or_stolen_card` | Urgent, security-relevant request. Smallest selected class (82). One seed-42 example ("Has there been any activity on my card today?") shows label ambiguity inside the recorded data. | `compromised_card`; `card_linking` (found card). |
| `pin_blocked` | Lock-out with a clear operational action. | `change_pin` (e.g. "…I was blocked. Can you assist me in changing it?"); `card_not_working`. |
| `change_pin` | Routine self-service request; pairs with `pin_blocked` as a fine-grained distinction. | `pin_blocked`. |
| `card_about_to_expire` | Planned replacement demand; completes the card-lifecycle theme. | `card_arrival` / `card_delivery_estimate` (delivery timing of the replacement). |

**Known trade-offs of the recommended set:** two smaller classes (`compromised_card` 86, `lost_or_stolen_card` 82) give about 12–13 messages each in the selection and calibration subsets, so per-category scores there will be noisy. The `card_arrival` / `card_delivery_estimate` pair may account for a large share of errors. That's useful for the analysis, but may lower calibration-set coverage under the 5% error rule. Possible swap to improve balance: `lost_or_stolen_card` → `getting_spare_card` (129), at the cost of losing a security-relevant topic.

## Alternative A — "Money movement & disputes" (1,947 usable; range 133–187, ratio 1.41)
`card_arrival`, `transfer_not_received_by_recipient` (171), `pending_transfer` (148), `failed_transfer` (137), `declined_transfer` (133), `transaction_charged_twice` (175), `card_payment_fee_charged` (187), `pending_card_payment` (159), `request_refund` (169), `Refund_not_showing_up` (162), `balance_not_updated_after_bank_transfer` (171), `direct_debit_payment_not_recognised` (182).

- **Pros:** best balance and the most data (smallest class gives about 20 messages per 15% subset); longer messages (mean ≈ 75 characters); a high-value payments/disputes queue with many confusable transfer states.
- **Cons:** `card_arrival` is thematically isolated, so its required example (p.1) is likely trivial. No duplicate groups, so the grouped split isn't exercised on real data. The many transfer-status distinctions may be very hard, and the threshold rule could end up as "review every enquiry".

## Alternative B — "Broad service mix" (1,632 usable; range 82–177, ratio 2.16)
`card_arrival`, `activate_my_card` (159), `lost_or_stolen_card` (82), `top_up_failed` (145), `pending_transfer` (148), `exchange_rate` (112), `verify_my_identity` (104), `change_pin` (122), `terminate_account` (108), `request_refund` (169), `cash_withdrawal_charge` (177), `declined_card_payment` (153).

- **Pros:** one category per support domain, so it covers what the whole bank's front line sees; probably the highest accuracy and coverage; clustering will probably line up closely with categories.
- **Cons:** few genuinely confusable pairs, so the mistake analysis, calibration and agent error question have fewer interesting cases. Less coherent for a single manager's queue. Similar imbalance to the recommended set.

## Decision
Approved by the student on 2026-11-25: the recommended set, unchanged. Frozen in `data/intents.json`; split built in Stage 1B (see `data/processed/split_counts.csv`).
