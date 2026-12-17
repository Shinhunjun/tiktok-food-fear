# Methods Robustness (WWW 2027)

## 1. Effect sizes and Holm correction

16 headline tests. Cliff's delta (MWU) thresholds: 0.147 / 0.33 / 0.474; Cohen's h thresholds: 0.2 / 0.5 / 0.8. Positive effect = larger for Fear.

| Test | Fear | Non-Fear | Effect | Size | p (Holm) | n Fear / Non-Fear |
|---|---:|---:|---:|---|---:|---:|
| Views | 1033 | 2741 | Cliff's -0.214 | small | 0.0e+00 | 12,698 / 84,536 |
| Likes | 36 | 84 | Cliff's -0.220 | small | 0.0e+00 | 12,698 / 84,536 |
| Share rate | 0.001417 | 0.0006101 | Cliff's +0.158 | small | 1.1e-184 | 12,579 / 84,236 |
| Like rate | 0.02895 | 0.03246 | Cliff's -0.070 | negligible | 3.2e-36 | 12,579 / 84,236 |
| Comment rate | 0.0006476 | 0.0005747 | Cliff's -0.001 | negligible | 8.2e-01 | 12,579 / 84,236 |
| Comment t25 (days) | 0.5724 | 0.285 | Cliff's +0.164 | small | 2.2e-53 | 3,362 / 25,822 |
| Comment t50 (days) | 1.817 | 1.033 | Cliff's +0.125 | negligible | 2.6e-31 | 3,362 / 25,822 |
| Comment t75 (days) | 6.886 | 4.367 | Cliff's +0.091 | negligible | 3.0e-17 | 3,362 / 25,822 |
| Comment negative share (aggregate) | 0.3249 | 0.2085 | Cohen's +0.265 | small | 0.0e+00 | 134,021 / 594,539 |
| Comment negative rate (per video, >=5) | 0.2857 | 0.1333 | Cliff's +0.392 | medium | 6.6e-233 | 2,602 / 17,863 |
| Reply negative share (aggregate) | 0.2974 | 0.2393 | Cohen's +0.131 | negligible | 6.5e-223 | 79,277 / 209,114 |
| Reply negative rate (per video, >=5) | 0.25 | 0.1667 | Cliff's +0.243 | small | 1.0e-50 | 1,573 / 6,607 |
| Transition neg->neg | 0.3777 | 0.3746 | Cohen's +0.007 | negligible | 6.8e-01 | 31,667 / 64,691 |
| Transition neg->pos | 0.1888 | 0.2175 | Cohen's -0.071 | negligible | 2.3e-24 | 31,667 / 64,691 |
| Transition pos->pos | 0.3962 | 0.5778 | Cohen's -0.365 | small | 1.3e-291 | 12,306 / 55,114 |
| Transition pos->neg | 0.2207 | 0.1373 | Cohen's +0.219 | small | 1.1e-118 | 12,306 / 55,114 |

## 2. Right-censoring and collection cap (comment t50)

Comments were collected 2026-04-06 to 2026-04-08. Share of videos younger than 365 days at collection: Fear 37.6%, Non-Fear 28.1%. Censoring shortens observed t50 and hits Fear more, so it biases against the finding. 169 videos hit the ~500-comment cap.

| Subset | n Fear / Non-Fear | median t50 Fear | Non-Fear | Ratio | Cliff's delta | Adjusted ratio [95% CI] | p (adj) |
|---|---:|---:|---:|---:|---:|---|---:|
| All videos | 3,362 / 25,822 | 1.82 | 1.03 | 1.76x | +0.125 | 1.62x [1.51, 1.74] | 9.2e-38 |
| Uncensored (age >= 365 d) | 2,096 / 17,376 | 1.56 | 0.92 | 1.70x | +0.121 | 1.68x [1.52, 1.86] | 3.2e-25 |
| Uncapped (< 500 collected) | 3,317 / 25,698 | 1.78 | 1.03 | 1.74x | +0.122 | 1.62x [1.51, 1.75] | 1.5e-37 |
| Uncensored and uncapped | 2,077 / 17,323 | 1.53 | 0.91 | 1.68x | +0.119 | 1.68x [1.52, 1.85] | 9.7e-25 |

Adjusted = OLS on log t50 with log views, log #comments, duration bin, year FE, keyword-group FE; creator-clustered SEs.

## 3. Comment decay exponent (N3)

Truncated power-law MLE of comment arrival times on [0.01 d, 365 d] per video (uncensored, uncapped videos with >= 20 comments in range). Smaller alpha = slower decay.

- median alpha: Fear 0.958 (n=849) vs Non-Fear 1.007 (n=5,902); Cliff's delta -0.149, MWU p=2.2e-12
- adjusted difference (Fear - Non-Fear): -0.063 [-0.080, -0.047], p=1.2e-13, n=6,751
