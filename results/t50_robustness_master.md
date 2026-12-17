# t50 Robustness Checks — Comment Half-Life
**Date**: 2026-06-23

**Metric**: t50 is the per-video median comment arrival time (days since upload) inside a 0-365 day window. Higher t50 means discussion is sustained longer after upload.
**Test**: Mann-Whitney U on per-video t50, Fear vs Non-Fear. Baseline uses min 20 comments per video.

**Baseline (min 20)**: Fear median 3.00 d vs Non-Fear 1.70 d (1.77x, +1.30 d, p=1.35e-24); Fear n=1,486, Non-Fear n=9,527.

## 1. Minimum-Comment Threshold

Primary concern: t50 from sparse threads is a noisy quantile.

| Min comments | Fear n | Non-Fear n | Fear median (d) | Non-Fear median (d) | Ratio | Diff (d) | p-value |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 5 | 3,362 | 25,822 | 1.82 | 1.03 | 1.76x | +0.78 | 5.14e-32 |
| 10 | 2,225 | 15,819 | 2.33 | 1.28 | 1.82x | +1.05 | 3.23e-36 |
| 20 | 1,486 | 9,527 | 3.00 | 1.70 | 1.77x | +1.30 | 1.35e-24 |
| 50 | 749 | 3,918 | 4.42 | 2.84 | 1.56x | +1.59 | 2.12e-08 |
| 100 | 432 | 1,785 | 5.62 | 3.24 | 1.74x | +2.38 | 2.68e-05 |
| 200 | 242 | 813 | 7.36 | 4.40 | 1.67x | +2.97 | 0.0167 |

## 2. By Upload Year

Per-video t50 with min 20 comments, split by upload year.

| Year | Fear n | Non-Fear n | Fear median (d) | Non-Fear median (d) | Ratio | Diff (d) | p-value |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2020 | 42 | 455 | 1.69 | 1.03 | 1.65x | +0.66 | 0.5469 |
| 2021 | 87 | 695 | 0.74 | 0.71 | 1.04x | +0.03 | 0.1218 |
| 2022 | 112 | 920 | 1.85 | 0.92 | 2.02x | +0.93 | 0.0128 |
| 2023 | 209 | 1,278 | 3.88 | 1.61 | 2.42x | +2.28 | 6.39e-07 |
| 2024 | 315 | 1,952 | 3.83 | 2.14 | 1.79x | +1.69 | 2.61e-04 |
| 2025 | 661 | 4,126 | 3.57 | 2.09 | 1.71x | +1.48 | 2.14e-11 |
| 2026 | 60 | 101 | 2.70 | 1.45 | 1.86x | +1.25 | 0.0340 |

## 3. By View-Count Bin

Per-video t50 with min 20 comments, split by play_count bin.

| View bin | Fear n | Non-Fear n | Fear median (d) | Non-Fear median (d) | Ratio | Diff (d) | p-value |
|---|---:|---:|---:|---:|---:|---:|---:|
| <10K | 136 | 1,300 | 0.87 | 0.49 | 1.76x | +0.38 | 3.47e-06 |
| 10K-100K | 600 | 3,603 | 2.16 | 1.07 | 2.02x | +1.09 | 1.84e-16 |
| 100K-1M | 606 | 3,635 | 4.51 | 2.99 | 1.51x | +1.52 | 4.63e-05 |
| >=1M | 144 | 989 | 8.94 | 7.58 | 1.18x | +1.36 | 0.1973 |

## 4. By Keyword Group

Primary concern: the gap reflects keyword-group assignment rather than Fear labeling.

| Group | Fear n | Non-Fear n | Fear median (d) | Non-Fear median (d) | Ratio | Diff (d) | p-value |
|---|---:|---:|---:|---:|---:|---:|---:|
| fear | 1,376 | 5,550 | 2.87 | 1.31 | 2.19x | +1.55 | 4.31e-37 |
| control | 110 | 3,977 | 5.28 | 2.34 | 2.26x | +2.94 | 8.30e-05 |

## 5. Bottom Line

- The Fear t50 advantage holds at every minimum-comment threshold tested (6/6 significant and positive; ratio range 1.56x-1.82x).
- It is positive and significant in 5/7 upload years.
- It is positive and significant in 3/4 view-count bins.
- It persists inside both keyword groups (fear group 2.19x, p=4.31e-37; control group 2.26x, p=8.30e-05).

---
*Generated 2026-06-23 00:02*