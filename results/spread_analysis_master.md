# C2 Spread Analysis Re-Verification
**Date**: 2026-05-26
**Dataset**: `data/master/videos_master.csv` + `data/master/comments_master.csv`

**Videos**: Fear=12,698 / Non-Fear=84,536
**Comments in velocity window**: Fear=188,422 / Non-Fear=958,565

## 1. Engagement and Play-Normalized Rates

| Metric | Fear median | Non-Fear median | Fear/Non-Fear | p-value |
|---|---:|---:|---:|---:|
| play_count | 1033 | 2741 | 0.38x | 0.00e+00 |
| digg_count | 36 | 84 | 0.43x | 0.00e+00 |
| comment_count | 2 | 3 | 0.67x | 1.21e-62 |
| share_count | 2 | 2 | 1.00x | 0.0410 |
| collect_count | 3 | 5 | 0.60x | 3.00e-106 |
| share_rate | 0.001417 | 0.0006101 | 2.32x | 1.08e-185 |
| comment_rate | 0.0006476 | 0.0005747 | 1.13x | 0.8176 |
| digg_rate | 0.02895 | 0.03246 | 0.89x | 5.37e-37 |
| collect_rate | 0.002083 | 0.001761 | 1.18x | 0.1173 |

## 2. Comment Velocity

Videos with at least 5 comments; times are days from video upload.

| Metric | Fear median | Non-Fear median | Fear/Non-Fear | p-value |
|---|---:|---:|---:|---:|
| t25_days | 0.572 | 0.285 | 2.01x | 2.72e-54 |
| t50_days | 1.82 | 1.03 | 1.76x | 5.14e-32 |
| t75_days | 6.89 | 4.37 | 1.58x | 9.89e-18 |
| t90_days | 22.6 | 16.9 | 1.34x | 2.78e-07 |
| mean_arrival_days | 9.76 | 7.47 | 1.31x | 4.25e-12 |

## 3. Cumulative Growth Rates

Monthly cumulative sums fitted to `A * exp(r * t)`.

| Metric | Fear r | Non-Fear r | Fear - Non-Fear |
|---|---:|---:|---:|
| play_count | 0.0451 | 0.0446 | +0.0006 |
| share_count | 0.0517 | 0.0500 | +0.0017 |
| comment_count | 0.0361 | 0.0390 | -0.0029 |
| collect_count | 0.0479 | 0.0456 | +0.0023 |

## 4. Monthly Volume, Last 24 Months

| Month | Fear | Non-Fear | Fear % |
|---|---:|---:|---:|
| 2024-02 | 167 | 1,039 | 13.8% |
| 2024-03 | 226 | 1,362 | 14.2% |
| 2024-04 | 224 | 1,373 | 14.0% |
| 2024-05 | 193 | 1,380 | 12.3% |
| 2024-06 | 260 | 1,610 | 13.9% |
| 2024-07 | 252 | 1,565 | 13.9% |
| 2024-08 | 294 | 1,751 | 14.4% |
| 2024-09 | 299 | 1,689 | 15.0% |
| 2024-10 | 371 | 1,764 | 17.4% |
| 2024-11 | 325 | 1,811 | 15.2% |
| 2024-12 | 357 | 1,966 | 15.4% |
| 2025-01 | 257 | 1,811 | 12.4% |
| 2025-02 | 288 | 1,780 | 13.9% |
| 2025-03 | 327 | 1,992 | 14.1% |
| 2025-04 | 356 | 1,930 | 15.6% |
| 2025-05 | 312 | 1,966 | 13.7% |
| 2025-06 | 391 | 2,014 | 16.3% |
| 2025-07 | 425 | 2,247 | 15.9% |
| 2025-08 | 421 | 2,159 | 16.3% |
| 2025-09 | 376 | 2,164 | 14.8% |
| 2025-10 | 435 | 2,363 | 15.5% |
| 2025-11 | 537 | 2,217 | 19.5% |
| 2025-12 | 592 | 2,532 | 19.0% |
| 2026-01 | 885 | 2,534 | 25.9% |

## 5. Summary

- Fear share rate remains higher: median 0.00142 vs 0.00061 (2.32x).
- Fear comment half-life remains slower/sustained: median 1.82 days vs 1.03 days (1.76x).
- Cumulative play growth r: Fear=0.0451, Non-Fear=0.0446.

---
*Generated 2026-05-26 23:25*