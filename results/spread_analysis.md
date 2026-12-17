# Spread Analysis: Fear vs Non-Fear (Cinelli-style)
**Date**: 2026-04-13
**Approach**: Cinelli et al. (2020) — engagement trajectory & growth rate comparison
**Videos**: Fear=12230 / Non-Fear=47532
**Comments (labeled)**: Fear=184276 / Non-Fear=592131

---

## 1. Video-Level Engagement Metrics

| Metric | Fear Median | Fear Mean | NF Median | NF Mean | p-value | Direction |
|--------|------------:|----------:|----------:|--------:|--------:|-----------|
| play_count | 1014 | 75228 | 2008 | 73641 | 8.24e-111 | Non-Fear > Fear |
| digg_count | 35 | 3564 | 72 | 4145 | 4.90e-177 | Non-Fear > Fear |
| comment_count | 2 | 80 | 3 | 49 | 3.69e-46 | Non-Fear > Fear |
| share_count | 2 | 551 | 2 | 249 | 2.49e-31 | Non-Fear > Fear |
| collect_count | 3 | 396 | 3 | 349 | 0.0506 | Non-Fear > Fear |
| author_follower_count | 0 | 0 | 0 | 0 | 1.0000 | Non-Fear > Fear |

## 2. Play-Normalized Engagement Rates

*(share_count / play_count, etc. — controls for video reach)*

| Metric | Fear Median | NF Median | p-value | Direction |
|--------|------------:|----------:|--------:|-----------|
| share_rate | 0.00146 | 0.00052 | 4.39e-212 | Fear > Non-Fear |
| comment_rate | 0.00064 | 0.00074 | 5.69e-14 | Non-Fear > Fear |
| digg_rate | 0.02882 | 0.03658 | 3.67e-113 | Non-Fear > Fear |
| collect_rate | 0.00206 | 0.00126 | 3.26e-59 | Fear > Non-Fear |

## 3. Comment Velocity (Time-to-Engagement, days from video post)

*Videos with ≥5 comments only. Fear=3175 / NF=14833 videos.*

| Metric | Fear Median (days) | NF Median (days) | p-value | Direction |
|--------|-------------------:|-----------------:|--------:|-----------|
| Time to 25% of comments | 0.3 | 0.1 | 5.73e-88 | Fear > Non-Fear |
| Time to 50% of comments (half-life) | 1.4 | 0.6 | 7.10e-62 | Fear > Non-Fear |
| Time to 75% of comments | 5.1 | 2.3 | 8.56e-42 | Fear > Non-Fear |
| Time to 90% of comments | 17.1 | 8.5 | 3.65e-29 | Fear > Non-Fear |
| Mean comment arrival time | 12.1 | 7.5 | 1.27e-28 | Fear > Non-Fear |

## 4. Cumulative Engagement Growth Rate (Exponential Fit)

*Monthly cumulative sum fitted to A·e^(r·t). Higher r = faster growth.*

| Metric | Fear r | Non-Fear r | Fear faster? |
|--------|-------:|-----------:|:------------:|
| play_count cumsum | 0.0465 | 0.0424 | Yes |
| share_count cumsum | 0.0532 | 0.0512 | Yes |
| comment_count cumsum | 0.0368 | 0.0372 | No |

## 5. Monthly Video Volume (last 24 months)

| Month | Fear Videos | NF Videos | Fear% |
|-------|------------:|----------:|------:|
| 2024-02 | 158 | 550 | 22.3% |
| 2024-03 | 223 | 747 | 23.0% |
| 2024-04 | 213 | 720 | 22.8% |
| 2024-05 | 176 | 689 | 20.3% |
| 2024-06 | 247 | 811 | 23.3% |
| 2024-07 | 240 | 825 | 22.5% |
| 2024-08 | 283 | 895 | 24.0% |
| 2024-09 | 290 | 812 | 26.3% |
| 2024-10 | 361 | 851 | 29.8% |
| 2024-11 | 312 | 951 | 24.7% |
| 2024-12 | 342 | 1017 | 25.2% |
| 2025-01 | 248 | 835 | 22.9% |
| 2025-02 | 270 | 942 | 22.3% |
| 2025-03 | 304 | 1095 | 21.7% |
| 2025-04 | 344 | 1083 | 24.1% |
| 2025-05 | 303 | 1077 | 22.0% |
| 2025-06 | 371 | 1087 | 25.4% |
| 2025-07 | 418 | 1300 | 24.3% |
| 2025-08 | 397 | 1233 | 24.4% |
| 2025-09 | 360 | 1137 | 24.0% |
| 2025-10 | 418 | 1369 | 23.4% |
| 2025-11 | 522 | 1401 | 27.1% |
| 2025-12 | 562 | 1645 | 25.5% |
| 2026-01 | 914 | 2570 | 26.2% |

## 6. Key Findings

- **Views (play_count)**: Fear median=1014 vs NF median=2008 (p=8.24e-111, Non-Fear > Fear)
- **Share rate** (share/play): Fear=0.00146 vs NF=0.00052 (p=4.39e-212, Fear > Non-Fear)
- **Comment half-life** (time to 50% of comments): Fear=1.4 days vs NF=0.6 days (p=7.10e-62, Fear > Non-Fear)
- **Play growth rate**: Fear r=0.0465 vs NF r=0.0424
- **Share growth rate**: Fear r=0.0532 vs NF r=0.0512

---
*Generated 2026-04-13*