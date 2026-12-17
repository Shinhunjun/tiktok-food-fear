# C1 Full-Scale Hypothesis Re-Verification
**Date**: 2026-05-26
**Dataset**: `data/master/videos_master.csv` + `data/master/comments_master.csv`

## 1. Analysis Sample

- Classified videos: 97,234
- Fear videos: 12,698
- Non-Fear videos: 84,536
- Sentiment-labeled comments used: 728,560

## 2. H1 Engagement

| Metric | Fear median | Non-Fear median | Fear/Non-Fear | p-value | Cohen's d |
|---|---:|---:|---:|---:|---:|
| Views | 1033 | 2741 | 0.38x | p < 0.001 | -0.014 |
| Likes | 36 | 84 | 0.43x | p < 0.001 | -0.011 |
| Comments | 2 | 3 | 0.67x | p < 0.001 | 0.038 |
| Shares | 2 | 2 | 1.00x | p = 0.0410 | 0.049 |
| Saves | 3 | 5 | 0.60x | p < 0.001 | -0.014 |
| Like rate | 0.02895 | 0.03246 | 0.89x | p < 0.001 | -0.044 |
| Comment rate | 0.0006476 | 0.0005747 | 1.13x | p = 0.8176 | 0.035 |
| Share rate | 0.001417 | 0.0006101 | 2.32x | p < 0.001 | 0.065 |
| Save rate | 0.002083 | 0.001761 | 1.18x | p = 0.1173 | 0.034 |

## 3. H3 Comment Sentiment

| Video label | Positive | Neutral | Negative | Total | Negative % |
|---|---:|---:|---:|---:|---:|
| Fear | 35,163 | 55,311 | 43,547 | 134,021 | 32.5% |
| Non-Fear | 252,709 | 217,846 | 123,984 | 594,539 | 20.9% |

Chi-square label x sentiment: χ²=14393.32, df=2, p < 0.001, Cramer's V=0.141.
Per-video negative rate (videos with >=5 sentiment-labeled comments): Fear mean=0.303, median=0.286, n=2,602; Non-Fear mean=0.174, median=0.133, n=17,863. Mann-Whitney U=32346718, p < 0.001.

## 4. H4 Temporal Fear-Rate Trend

| Year | Fear | Non-Fear | Total | Fear % |
|---:|---:|---:|---:|---:|
| 2020 | 197 | 4,685 | 4,882 | 4.0% |
| 2021 | 421 | 6,325 | 6,746 | 6.2% |
| 2022 | 1,039 | 11,353 | 12,392 | 8.4% |
| 2023 | 2,248 | 15,686 | 17,934 | 12.5% |
| 2024 | 3,191 | 18,778 | 21,969 | 14.5% |
| 2025 | 4,717 | 25,175 | 29,892 | 15.8% |
| 2026 | 885 | 2,534 | 3,419 | 25.9% |

Spearman year vs Fear%: ρ=1.000, p < 0.001. Chi-square year x label: χ²=1601.08, df=6, p < 0.001.

## 5. Summary

- H1: Fear videos have a 2.32x median share-rate ratio but a 1.13x median comment-rate ratio relative to Non-Fear.
- H3: Fear comments are more negative at the aggregate level (32.5% vs 20.9%).
- H4: Fear prevalence varies significantly by year; the monotonic year correlation is ρ=1.000.

---
*Generated 2026-05-26 23:22*