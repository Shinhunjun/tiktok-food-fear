# Reply-Level Sentiment Analysis (RoBERTa)
**Date**: 2026-04-20
**Model**: cardiffnlp/twitter-roberta-base-sentiment-latest
**Total replies analyzed**: 345,304
**Unique videos**: 25,940

This extends the reply-level echo chamber analysis introduced in the 2026-04-13 report §6.5 with actual reply sentiment classification (previously only parent-comment sentiment was available).

---

## 1. Overall Reply Sentiment Distribution

| Sentiment | Count | % |
|-----------|------:|--:|
| neutral | 144,529 | 41.9% |
| positive | 111,783 | 32.4% |
| negative | 88,992 | 25.8% |

## 2. Reply Sentiment by Parent Video Label

| Video Label | Positive | Neutral | Negative | Total |
|-------------|------:|------:|------:|------:|
| Fear | 19,451 (24.5%) | 36,248 (45.7%) | 23,578 (29.7%) | 79,277 |
| Non-Fear | 72,434 (34.6%) | 86,636 (41.4%) | 50,044 (23.9%) | 209,114 |

**Chi-square (label × sentiment)**: χ²=3039.06, df=4, p=0.00e+00
Significant at α=0.05

## 3. Video-Level Reply Negative Rate

Per-video mean of `reply_sentiment == negative`. Compared to the comment-level version in 2026-04-13 §6.5.

| Video Label | Videos (≥5 replies) | Mean Neg Rate | Median Neg Rate |
|-------------|--------------------:|--------------:|----------------:|
| Fear | 1,573 | 0.2718 | 0.2500 |
| Non-Fear | 6,607 | 0.1976 | 0.1667 |

**Mann-Whitney U (per-video neg rate)**: U=6460221, p=1.45e-51

---
*Generated 2026-04-20 14:48 from reply_sentiments_roberta.csv*