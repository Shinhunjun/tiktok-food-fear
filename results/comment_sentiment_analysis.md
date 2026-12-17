# Comment Sentiment Analysis (RoBERTa)
**Date**: 2026-04-08
**Model**: cardiffnlp/twitter-roberta-base-sentiment-latest
**Total comments**: 937,782
**Unique videos**: 71,144

---

## 1. Overall Sentiment Distribution

| Sentiment | Count | % |
|-----------|------:|--:|
| positive | 374,912 | 40.0% |
| neutral | 349,750 | 37.3% |
| negative | 213,120 | 22.7% |

## 2. Comment Sentiment by Video Label (Fear vs Non-Fear)

| Video Label | Positive | Neutral | Negative | Total |
|-------------|------:|------:|------:|------:|
| Fear | 27,945 (25.1%) | 47,129 (42.3%) | 36,473 (32.7%) | 111,547 |
| Non-Fear | 152,318 (38.5%) | 153,559 (38.8%) | 90,211 (22.8%) | 396,088 |

**Chi-square test**: χ²=8103.44, df=2, p=0.00e+00
Significant at α=0.05

## 3. Video-Level Sentiment (Mean Negative Rate per Video)

Do Fear-labeled videos attract more negative comments?

| Video Label | Videos (≥3 comments) | Mean Neg Rate | Median Neg Rate |
|-------------|---------------------:|--------------:|----------------:|
| Fear | 2,209 | 0.3056 | 0.3000 |
| Non-Fear | 10,232 | 0.1926 | 0.1516 |

**Mann-Whitney U**: U=15112826, p=7.70e-139

## 4. Sentiment by Keyword Group

| Group | Positive | Neutral | Negative | Total |
|-------|------:|------:|------:|------:|
| control | 151,282 (48.2%) | 114,706 (36.5%) | 47,893 (15.3%) | 313,881 |
| fear | 221,307 (35.8%) | 232,596 (37.6%) | 164,262 (26.6%) | 618,165 |
| unknown | 2,323 (40.5%) | 2,448 (42.7%) | 965 (16.8%) | 5,736 |

---
*Generated 2026-04-08 from live data*