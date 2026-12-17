# Sampling-weight robustness (rebuttal)

Videos matched to a stratum weight: 96,815 of 96,815. Weight = N_stratum / n_stratum (median 3.1, fear-keyword 2.3, control-keyword 5.3).

## Median views, Fear vs Non-Fear

| | Fear | Non-Fear | Ratio |
|---|---:|---:|---:|
| Raw (sample) | 1,054 | 2,772 | 0.38x |
| Weighted to population | 3,472 | 6,039 | 0.57x |

## M1 Fear coefficient, unweighted vs inverse-sampling-fraction weighted

| Outcome | Unweighted | Weighted | n (Fear) |
|---|---|---|---:|
| Share rate PPML (ratio) | 2.047 [1.673, 2.505], p=3.4e-12 | 1.835 [1.442, 2.334], p=7.6e-07 | 96,815 (12,579) |
| Share rate OLS log (ratio) | 1.712 [1.666, 1.759], p=0.0e+00 | 1.834 [1.764, 1.908], p=6.7e-201 | 96,815 (12,579) |
| Comment t50 (ratio) | 1.618 [1.503, 1.742], p=1.3e-37 | 1.836 [1.671, 2.016], p=7.5e-37 | 29,174 (3,359) |
| Negative-comment rate (diff) | 0.096 [0.087, 0.104], p=2.9e-105 | 0.100 [0.089, 0.111], p=8.2e-73 | 20,456 (2,599) |
