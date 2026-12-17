# B2 — Sentiment Contagion
**Date**: 2026-05-26
**Method**: Per video, sort comments chronologically. Compute negative-comment rate in the first 10 comments (early window) and the next ≤100 comments (late window, ≥20 required). Test whether early predicts late, and whether the relationship is steeper for Fear videos.

**Sample**: Fear 867 videos, Non-Fear 4,290 videos

---

## 1. Within-Group Correlation (early_neg → late_neg)

| Group | Pearson r | Pearson p | Spearman ρ | Spearman p |
|-------|---------:|---------:|----------:|----------:|
| Fear     | 0.680 | 1.67e-118 | 0.672 | 4.18e-115 |
| Non-Fear | 0.713 | 0.00e+00 | 0.687 | 0.00e+00 |

## 2. Marginal Distributions

| Group | Mean early_neg | Mean late_neg | Δ (late − early) |
|-------|--------------:|-------------:|-----------------:|
| Fear     | 0.315 | 0.323 | +0.008 |
| Non-Fear | 0.200 | 0.223 | +0.023 |

## 3. OLS with Interaction

Model: `late_neg ~ early_neg + fear + early_neg:fear`. `fear` is 1 if video is Fear-labeled, 0 if Non-Fear. Reference group is Non-Fear.

| Term | Coefficient | Std Err | t | p |
|------|-----------:|-------:|---:|--:|
| const | 0.0986 | 0.0026 | 37.35 | 2.10e-270 |
| early_neg | 0.6227 | 0.0094 | 66.14 | 0.00e+00 |
| fear | 0.0479 | 0.0080 | 6.02 | 1.86e-09 |
| interaction | -0.0618 | 0.0220 | -2.81 | 5.00e-03 |

R² = 0.5235, adj R² = 0.5232, n = 5157

## 4. Interpretation

Non-Fear contagion slope (late_neg per unit early_neg) = **0.623**; Fear slope = **0.561** (difference = -0.062, p = 5.00e-03).

Fear threads show a **shallower** early-to-late slope, suggesting Non-Fear is the stronger contagion environment.

## 5. Figure

- `figures/b2_contagion_scatter.png` — early-vs-late scatter with per-group OLS fit lines

---
*Generated 2026-05-26 23:23*