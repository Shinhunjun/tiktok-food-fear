# B3 — Reply Digg vs Parent Popularity
**Date**: 2026-05-26
**Method**: Aggregate replies per parent comment, then test (a) Spearman correlation of parent digg with reply count, mean reply digg, and reply sentiment mix, and (b) top-vs-bottom parent-digg-decile differences (Mann-Whitney). Run separately for Fear and Non-Fear video threads.

**Sample**: 165,033 parent comments with ≥1 collected reply (Fear: 34,199, Non-Fear: 130,834)

---

## 1. Spearman Correlations (by Group)

| Target | Fear ρ (p, n) | Non-Fear ρ (p, n) |
|--------|---:|---:|
| n_replies | 0.412 (p=0.00e+00, n=34,199) | 0.326 (p=0.00e+00, n=130,834) |
| mean_reply_digg | 0.476 (p=0.00e+00, n=34,199) | 0.458 (p=0.00e+00, n=130,834) |
| reply_neg_rate | 0.082 (p=1.37e-10, n=6,073) | 0.116 (p=2.84e-48, n=15,722) |
| reply_pos_rate | -0.124 (p=2.45e-22, n=6,073) | -0.160 (p=1.49e-90, n=15,722) |

## 2. Top vs Bottom Parent-Digg Decile — Reply Negative Rate

| Group | Top decile median (mean) | Bottom decile median (mean) | MWU p | n top / bottom |
|-------|---:|---:|---:|---:|
| Fear | 0.280 (0.294) | 0.250 (0.276) | 3.19e-05 | 608 / 1,301 |
| Non-Fear | 0.228 (0.259) | 0.167 (0.222) | 8.70e-25 | 1,573 / 3,876 |

## 3. Top vs Bottom Parent-Digg Decile — Number of Replies

| Group | Top decile median (mean) | Bottom decile median (mean) | MWU p | n top / bottom |
|-------|---:|---:|---:|---:|
| Fear | 6.0 (13.32) | 1.0 (1.55) | 0.00e+00 | 3,442 / 5,753 |
| Non-Fear | 3.0 (7.78) | 1.0 (1.45) | 0.00e+00 | 13,135 / 21,251 |

## 4. Marginal Means (overall, no digg stratification)

| Group | Mean parent_digg | Mean n_replies | Mean reply_neg | Mean reply_pos |
|-------|---:|---:|---:|---:|
| Fear | 216.2 | 3.07 | 0.177 | 0.247 |
| Non-Fear | 183.9 | 2.23 | 0.123 | 0.327 |

## 5. Interpretation

**Engagement → reply volume**: parent_digg ↔ n_replies is positively correlated in both groups (Fear ρ=0.412, Non-Fear ρ=0.326). Heavily-liked parent comments do attract more replies, as expected.

**Popularity ↔ reply negativity**: Non-Fear threads show a stronger link between parent popularity and negative replies (ρ=0.116) than Fear (ρ=0.082). Popularity does not preferentially recruit negativity in Fear.

---
*Generated 2026-05-26 23:23*