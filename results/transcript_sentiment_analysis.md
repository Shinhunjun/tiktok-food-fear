# Transcript Sentiment Analysis (RoBERTa)
**Date**: 2026-04-06
**Model**: cardiffnlp/twitter-roberta-base-sentiment-latest
**Total transcripts**: 19,820

---

## 1. Overall Sentiment Distribution

| Sentiment | Count | % |
|-----------|------:|--:|
| neutral | 8,313 | 41.9% |
| negative | 6,282 | 31.7% |
| positive | 5,225 | 26.4% |

## 2. Sentiment by Fear / Non-Fear

| Label | Positive | Neutral | Negative | Total |
|-------|------:|------:|------:|------:|
| Fear | 265 (7.6%) | 1,295 (37.2%) | 1,925 (55.2%) | 3,485 |
| Non-Fear | 4,960 (30.4%) | 7,018 (43.0%) | 4,357 (26.7%) | 16,335 |

**Chi-square test**: χ²=1326.84, df=2, p=7.61e-289
Significant at α=0.05

## 3. Mean Sentiment Score by Label

| Label | Mean Score | Std | Median |
|-------|----------:|----:|-------:|
| Fear | 0.7198 | 0.1377 | 0.7381 |
| Non-Fear | 0.7250 | 0.1528 | 0.7373 |

**Mann-Whitney U**: U=27821918, p=3.63e-02

## 4. Sentiment by Keyword Group

| Group | Positive | Neutral | Negative | Total |
|-------|------:|------:|------:|------:|
| control | 1,202 (37.4%) | 1,696 (52.8%) | 316 (9.8%) | 3,214 |
| fear | 3,867 (23.8%) | 6,458 (39.7%) | 5,936 (36.5%) | 16,261 |
| unknown | 156 (45.2%) | 159 (46.1%) | 30 (8.7%) | 345 |

---
*Generated 2026-04-06 from live data*