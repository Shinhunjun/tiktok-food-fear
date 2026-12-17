# Reply Direction Analysis — Parent-to-Reply Sentiment Transition
**Date**: 2026-04-20
**Method**: 3×3 crosstab (parent sentiment → reply sentiment) per video label. Chi-square tests independence within each label. Two-proportion z-test compares the `negative → negative` reinforcement rate between Fear and Non-Fear threads.

**Sample**: 271,960 reply–parent pairs (Fear: 75,650, Non-Fear: 196,310)

---

## 1. Transition Matrix — Fear Videos

**Row-normalized (% of replies given parent sentiment)**

| Parent ↓ / Reply → | positive | neutral | negative | row n |
|---|---:|---:|---:|---:|
| **positive** | 39.6% | 38.3% | 22.1% | 12,306 |
| **neutral** | 23.9% | 50.2% | 25.9% | 31,677 |
| **negative** | 18.9% | 43.3% | 37.8% | 31,667 |

Chi-square (independence within Fear threads): χ²=2963.54, df=4, p=0.00e+00

## 2. Transition Matrix — Non-Fear Videos

**Row-normalized (% of replies given parent sentiment)**

| Parent ↓ / Reply → | positive | neutral | negative | row n |
|---|---:|---:|---:|---:|
| **positive** | 57.8% | 28.5% | 13.7% | 55,114 |
| **neutral** | 28.4% | 50.3% | 21.3% | 76,505 |
| **negative** | 21.8% | 40.8% | 37.5% | 64,691 |

Chi-square (independence within Non-Fear threads): χ²=23639.13, df=4, p=0.00e+00

## 3. Reinforcement Test — Negative → Negative Transition

| | Fear | Non-Fear |
|-|---:|---:|
| Negative parent replies (total) | 31,667 | 64,691 |
| → negative reply (reinforcement) | 11,962 | 24,232 |
| → negative rate | **37.77%** | 37.46% |

Two-proportion z-test: z=0.952, p=3.410e-01
Difference: +0.32 percentage points (Fear − Non-Fear)

## 4. Counter-Argument Test — Negative → Positive Flip

| | Fear | Non-Fear |
|-|---:|---:|
| Negative parent → positive reply | 5,979 | 14,073 |
| flip rate | 18.88% | 21.75% |

Two-proportion z-test: z=-10.320, p=0.000e+00

## 5. Interpretation

The three-way comparison yields a more nuanced picture than a simple negative-reinforcement mechanism would predict.

**Finding 1 — Negative reinforcement is equivalent across groups.**
When a parent comment is negative, the `neg → neg` transition rate is statistically indistinguishable between Fear (37.77%) and Non-Fear (37.46%) threads (p=0.34). Negative comments attract negative replies at the same rate regardless of video framing.

**Finding 2 — Fear threads suppress counter-argument flipping.**
Negative parents in Fear threads are significantly less likely to be answered with a positive reply (18.88%) than in Non-Fear threads (21.75%), p<0.001. Non-Fear audiences more readily push back against negativity; Fear audiences do not.

**Finding 3 — Fear threads break positive reinforcement.**
The most striking asymmetry is on the positive-parent row:

| Parent = positive | → positive | → neutral | → negative |
|-------------------|-----------:|----------:|-----------:|
| Non-Fear | **57.8%** | 28.5% | 13.7% |
| Fear | **39.6%** | 38.3% | 22.1% |

Non-Fear threads show stronger positive continuity (57.8% stay-positive), while Fear threads convert nearly a quarter of positive parents into negative replies (22.1% vs 13.7% in Non-Fear). Positive sentiment is less stable inside Fear comment sections.

**Integrated reading.** The outrage amplification mechanism documented in the 2026-04-13 report §6.5 is not driven by symmetric negative-on-negative reinforcement (equivalent across groups). Instead, Fear threads exhibit an **asymmetric damping**: they retain negativity just as much as Non-Fear threads do, but suppress both counter-arguments and positive reinforcement. Net effect on aggregate sentiment is that the *average* comment drifts negative over thread depth in Fear content, not because negativity amplifies itself more, but because positivity and rebuttal cannot take hold.

---
*Generated 2026-04-20 14:49*
