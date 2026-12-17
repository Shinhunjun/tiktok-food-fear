# Robustness Checks — Master Dataset
**Date**: 2026-05-27

Videos: 97,234 classified videos. Comments: 728,560 sentiment-labeled comments.

## 1. View-Threshold Sensitivity

Primary concern: rate metrics may be inflated by low-view videos.

| Subset | Metric | Fear median | Non-Fear median | Ratio | p-value |
|---|---|---:|---:|---:|---:|
| play_count >= 0 | share_rate | 0.00142 | 0.00061 | 2.32x | 1.08e-185 |
| play_count >= 0 | comment_rate | 0.00065 | 0.00057 | 1.13x | 0.8176 |
| play_count >= 100 | share_rate | 0.00165 | 0.00064 | 2.56x | 1.33e-255 |
| play_count >= 100 | comment_rate | 0.00076 | 0.00060 | 1.27x | 1.54e-04 |
| play_count >= 1,000 | share_rate | 0.00221 | 0.00084 | 2.62x | 0.00e+00 |
| play_count >= 1,000 | comment_rate | 0.00091 | 0.00064 | 1.42x | 2.73e-54 |
| play_count >= 10,000 | share_rate | 0.00279 | 0.00104 | 2.69x | 2.94e-177 |
| play_count >= 10,000 | comment_rate | 0.00074 | 0.00044 | 1.67x | 2.65e-74 |
| play_count >= 100,000 | share_rate | 0.00331 | 0.00132 | 2.51x | 1.45e-56 |
| play_count >= 100,000 | comment_rate | 0.00059 | 0.00031 | 1.93x | 1.07e-47 |

## 2. Sampling and Label-Confidence Sensitivity

| Subset | Metric | Fear median | Non-Fear median | Ratio | p-value |
|---|---|---:|---:|---:|---:|
| all classified | share_rate | 0.00142 | 0.00061 | 2.32x | 1.08e-185 |
| sample_type == primary | share_rate | 0.00138 | 0.00060 | 2.29x | 8.41e-152 |
| llm_confidence >= 0.8 | share_rate | 0.00150 | 0.00061 | 2.47x | 4.01e-159 |
| llm_confidence >= 0.9 | share_rate | 0.00178 | 0.00061 | 2.93x | 2.42e-182 |
| primary and confidence >= 0.9 | share_rate | 0.00175 | 0.00060 | 2.92x | 8.04e-150 |

## 3. Keyword-Group Internal Comparison

Primary concern: effects are caused by keyword-group assignment rather than Fear labeling.

| Subset | Metric | Fear median | Non-Fear median | Ratio | p-value |
|---|---|---:|---:|---:|---:|
| group == fear | share_rate | 0.00141 | 0.00051 | 2.75x | 7.42e-190 |
| group == control | share_rate | 0.00151 | 0.00072 | 2.10x | 3.40e-22 |

## 4. Temporal Trend Excluding 2026

- 2020-2026: Spearman rho=1.000, p=0.00e+00; chi-square p=0.00e+00.
- 2020-2025 only: Spearman rho=1.000, p=0.00e+00; chi-square p=2.27e-240.

| Subset | Year | Fear % | Fear | Non-Fear |
|---|---:|---:|---:|---:|
| 2020-2026 | 2020 | 4.0% | 197 | 4,685 |
| 2020-2026 | 2021 | 6.2% | 421 | 6,325 |
| 2020-2026 | 2022 | 8.4% | 1,039 | 11,353 |
| 2020-2026 | 2023 | 12.5% | 2,248 | 15,686 |
| 2020-2026 | 2024 | 14.5% | 3,191 | 18,778 |
| 2020-2026 | 2025 | 15.8% | 4,717 | 25,175 |
| 2020-2026 | 2026 | 25.9% | 885 | 2,534 |
| 2020-2025 only | 2020 | 4.0% | 197 | 4,685 |
| 2020-2025 only | 2021 | 6.2% | 421 | 6,325 |
| 2020-2025 only | 2022 | 8.4% | 1,039 | 11,353 |
| 2020-2025 only | 2023 | 12.5% | 2,248 | 15,686 |
| 2020-2025 only | 2024 | 14.5% | 3,191 | 18,778 |
| 2020-2025 only | 2025 | 15.8% | 4,717 | 25,175 |

## 5. Minimum-Comment Sensitivity

Primary concern: per-video negativity is driven by sparse videos.

| Min comments | Fear n | Non-Fear n | Fear mean neg | Non-Fear mean neg | Difference | p-value |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 6,504 | 45,972 | 0.277 | 0.147 | +0.130 | 6.39e-281 |
| 5 | 2,602 | 17,863 | 0.303 | 0.174 | +0.129 | 5.52e-234 |
| 10 | 1,720 | 10,516 | 0.310 | 0.190 | +0.120 | 4.58e-151 |
| 20 | 1,128 | 6,111 | 0.322 | 0.208 | +0.113 | 3.28e-95 |
| 50 | 538 | 2,307 | 0.325 | 0.232 | +0.093 | 7.58e-35 |
| 100 | 313 | 1,034 | 0.332 | 0.246 | +0.087 | 2.51e-17 |

## 6. Bottom Line

- The share-rate advantage persists across view thresholds (Fear/Non-Fear median ratio range: 2.32x-2.69x).
- Primary-only sampling preserves the share-rate result (2.29x, p=8.41e-152).
- High-confidence labels preserve the share-rate result (2.93x, p=2.42e-182).
- The temporal trend remains monotonic after excluding partial-year 2026 (rho=1.000).
- Fear videos retain higher per-video negativity at every minimum-comment threshold (smallest mean difference: +0.087).

---
*Generated 2026-05-27 18:14*