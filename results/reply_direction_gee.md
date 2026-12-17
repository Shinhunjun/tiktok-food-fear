# Reply Direction: Video-Clustered Logistic Models (GEE)

Model: outcome ~ fear × parent sentiment, GEE Binomial with independence working correlation and robust SEs clustered by video. Fear effect per parent cell = fear main effect + interaction. Wald test: the Fear effect is the same across parent cells.

## P(reply is negative)

n = 271,960 reply–parent pairs in 19,543 videos. Wald test of equal Fear effect across parent cells: χ² = 63.3, p = 1.8e-14.

| Parent sentiment | Fear | Non-Fear | Odds ratio [95% CI] | p |
|---|---:|---:|---|---:|
| negative | 37.8% | 37.5% | 1.01 [0.93, 1.10] | 7.5e-01 |
| positive | 22.1% | 13.7% | 1.78 [1.56, 2.03] | 0.0e+00 |
| neutral | 25.9% | 21.3% | 1.29 [1.13, 1.48] | 2.2e-04 |

## P(reply is positive)

n = 271,960 reply–parent pairs in 19,543 videos. Wald test of equal Fear effect across parent cells: χ² = 65.1, p = 7.3e-15.

| Parent sentiment | Fear | Non-Fear | Odds ratio [95% CI] | p |
|---|---:|---:|---|---:|
| negative | 18.9% | 21.8% | 0.84 [0.77, 0.91] | 8.6e-05 |
| positive | 39.6% | 57.8% | 0.48 [0.41, 0.55] | 0.0e+00 |
| neutral | 23.9% | 28.4% | 0.79 [0.72, 0.87] | 1.7e-06 |
