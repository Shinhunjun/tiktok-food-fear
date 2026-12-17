# B1 — Temporal Comment Cascade
**Date**: 2026-05-26
**Method**: For each video with ≥20 comments arriving within 30 days of upload, compute the time-to-kth-percentile of comment arrival. Compare distributions between Fear and Non-Fear using Mann-Whitney U.

**Sample**: Fear 1,287 videos, Non-Fear 8,158 videos

---

## 1. Cumulative Arrival Snapshot

Mean share of a video's comments that have arrived by time t (averaged across videos).

| Time after upload | Fear | Non-Fear | Δ (Fear − NF) |
|---|---:|---:|---:|
| 6h | 0.201 | 0.295 | -0.094 |
| 24h | 0.407 | 0.502 | -0.095 |
| 3d | 0.623 | 0.685 | -0.062 |
| 7d | 0.758 | 0.795 | -0.037 |
| 30d | 1.000 | 1.000 | +0.000 |

## 2. Per-Video Time-to-Percentile (hours)

Median (mean) hours from upload at which the kth comment arrived, per video.

| Percentile | Fear median (mean) | Non-Fear median (mean) | MWU p |
|---|---:|---:|---:|
| p10 | 5.5 (19.2) | 2.0 (13.7) | 1.69e-52 |
| p25 | 15.6 (40.1) | 7.3 (28.8) | 1.68e-45 |
| p50 | 40.1 (85.6) | 23.6 (63.7) | 4.61e-33 |
| p75 | 100.3 (171.1) | 69.3 (138.3) | 4.98e-17 |
| p90 | 250.7 (289.0) | 201.3 (254.5) | 5.86e-09 |

## 3. Figures

- `figures/b1_cumulative_arrival.png` — average cumulative share over time
- `figures/b1_hazard.png` — average per-bin share (arrival hazard)

## 4. Interpretation

Fear videos reach their 50th-percentile comment later (median 40.1h) than Non-Fear (23.6h), consistent with a more *sustained* arrival pattern.

---
*Generated 2026-05-26 23:23*