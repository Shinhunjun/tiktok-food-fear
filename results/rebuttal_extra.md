# Additional rebuttal checks

## A2. Hooks by share-rate quintile (Fear videos)

Fear videos with views > 0: 12,579. Threat = toxic/poison or cancer/killing-you; threat+hook = threat and at least one other hook family.

| q            |   any_hook |   threat |   threat_and_hook |
|:-------------|-----------:|---------:|------------------:|
| Q1 (lowest)  |       57.4 |     35.1 |               9.7 |
| Q2           |       56.6 |     32.2 |               8.3 |
| Q3           |       61.8 |     32.6 |               7.5 |
| Q4           |       62.6 |     33.5 |               9.5 |
| Q5 (highest) |       69.8 |     43   |              15.6 |

Top 10% share rate vs rest: any hook 72.8% vs 60.4%; threat+hook 18.8% vs 9.1%.

Spearman correlation (share rate, threat+hook indicator): 0.066.

## A3. Most-liked negative comments under Fear videos

Top 15 by likes (RoBERTa negative):

| Likes | Comment |
|---:|---|
| 131,142 | you did not just do what you did😑 |
| 110,406 | bro really got patience if that was me my phone would've been out the window by like 3 attempts |
| 104,061 | So you are telling me that I’m a survivor??? 😳😳😳 |
| 95,989 | what if someone poison my almonds? |
| 75,972 | they dun tried taking out Keith Lee 💀💀 |
| 57,476 | What’s really messed up is the Heinz company is the reason the FDA exists😅 |
| 55,971 | The food can trigger an autoimmune disease, but it can’t cause it. You have to have an underlying basis (generics, other factors) and the trigger is just a push |
| 49,285 | if you food send keith lee to the hospital is over lil bro 😭😭 |
| 46,987 | this should be made into a documentary |
| 46,762 | You’re allergic to chemicals. Not to the nature products itself. That’s why a lot of US foods are banned in the EU. |
| 44,651 | new fear unlocked 😭😭😭 |
| 40,042 | I feel like this is death roulette?! But I suppose if it fails you won’t know?! 🫣🫣 |
| 39,630 | Are we a joke to you |
| 37,844 | yeah that's restaurant is gonna be a ghost town |
| 37,831 | It’s not just the food. It’s literally everything. The food. The clothing. The culture. It’s all designed to keep us busy and sick. |

Emotion labels (p > 0.5) among negative comments in the emotion sample, by like tier (top 10% of likes within group vs rest):

| Group | Tier | n | anger | disgust | fear | sadness | pessimism |
|---|---|---:|---:|---:|---:|---:|---:|
| Fear | top 10% liked | 2,496 | 52.3% | 61.3% | 11.2% | 52.8% | 10.5% |
| Fear | rest | 21,869 | 55.2% | 64.2% | 10.0% | 49.7% | 9.1% |
| Non-Fear | top 10% liked | 1,596 | 49.3% | 59.3% | 10.3% | 55.1% | 12.0% |
| Non-Fear | rest | 14,045 | 50.7% | 60.4% | 10.4% | 53.5% | 9.8% |

## A5. Verified creators (follower subsample)

Creators: 891; verified: 16 (1.8%). Videos: 1,071.

| Label | Verified | Videos | Median views | Median share rate |
|---|---|---:|---:|---:|
| Fear | False | 494 | 853 | 0.00128 |
| Fear | True | 6 | 16,958 | 0.00127 |
| Non-Fear | False | 557 | 2,939 | 0.00077 |
| Non-Fear | True | 14 | 103,742 | 0.00136 |

Too few verified creators for inference; descriptive only. Full 4,000-creator sample due 12/19.

## A6. Download outcome by keyword group

The downloader logs failures without a reason, so removal cannot be separated from other errors. Failed primary videos were replaced from a backup pool (backup used: 8,888).

| group   |   downloaded |   failed |   not attempted |
|:--------|-------------:|---------:|----------------:|
| control |          6   |      1   |            92.9 |
| fear    |         75.6 |     14.4 |            10   |

Median engagement score by outcome:

| group   |   downloaded |   failed |   not attempted |
|:--------|-------------:|---------:|----------------:|
| control |       277098 |   253370 |            3689 |
| fear    |         1934 |     1308 |            1429 |

## A7. Returning commenters within the same video

A returner commented on the same video on two or more distinct days.

| Group | User-video pairs | Returner share | Commented 2+ times |
|---|---:|---:|---:|
| Fear | 191,713 | 0.25% | 2.22% |
| Non-Fear | 972,724 | 0.27% | 2.17% |

Per-video returner share (videos with 20+ distinct commenters), mean: Fear 0.24%, Non-Fear 0.28%

Median days between first and last comment among returners: Fear 8, Non-Fear 9

