# A2: Confound-Controlled Models (Fear vs. Non-Fear)

Fear coefficient per outcome and specification. Ratios are exp(coef); the negativity effect is a difference in proportion. 95% CIs and p-values use creator-clustered SEs.

Controls (M1): log views, duration bin (incl. unknown), upload-year FE, keyword-group FE; t50 and negativity also control for log #comments. M3 adds creator FE on creators with both Fear and Non-Fear videos. Creator follower counts are unavailable (all zero in the Research API pull), so creator size is only absorbed in M3.

| Outcome | Spec | Effect | 95% CI | p | n (Fear) |
|---|---|---:|---|---:|---:|
| Share rate (PPML, ratio) | M0 unadjusted | 2.444 | [1.992, 2.997] | 9.7e-18 | 96,815 (12,579) |
| Share rate (PPML, ratio) | M1 controls | 2.047 | [1.673, 2.505] | 3.4e-12 | 96,815 (12,579) |
| Share rate (PPML, ratio) | M2 within fear keywords | 2.147 | [1.747, 2.637] | 3.4e-13 | 58,797 (11,840) |
| Share rate (PPML, ratio) | M2 within control keywords | 1.312 | [0.961, 1.791] | 8.8e-02 | 38,018 (739) |
| Share rate (PPML, ratio) | M3 within-creator FE | 1.307 | [0.954, 1.790] | 9.6e-02 | 3,228 (1,614) |
| Share rate (OLS log, ratio) | M0 unadjusted | 2.343 | [2.280, 2.407] | 0.0e+00 | 96,815 (12,579) |
| Share rate (OLS log, ratio) | M1 controls | 1.712 | [1.666, 1.759] | 0.0e+00 | 96,815 (12,579) |
| Share rate (OLS log, ratio) | M2 within fear keywords | 1.695 | [1.647, 1.744] | 3.8e-288 | 58,797 (11,840) |
| Share rate (OLS log, ratio) | M2 within control keywords | 1.576 | [1.426, 1.741] | 4.4e-19 | 38,018 (739) |
| Share rate (OLS log, ratio) | M3 within-creator FE | 1.219 | [1.107, 1.342] | 5.4e-05 | 3,228 (1,614) |
| Comment t50 (OLS log, ratio) | M0 unadjusted | 1.533 | [1.418, 1.657] | 6.2e-27 | 29,174 (3,359) |
| Comment t50 (OLS log, ratio) | M1 controls | 1.618 | [1.503, 1.742] | 1.3e-37 | 29,174 (3,359) |
| Comment t50 (OLS log, ratio) | M2 within fear keywords | 1.570 | [1.453, 1.696] | 2.2e-30 | 17,599 (3,090) |
| Comment t50 (OLS log, ratio) | M2 within control keywords | 2.055 | [1.594, 2.651] | 2.8e-08 | 11,575 (269) |
| Comment t50 (OLS log, ratio) | M3 within-creator FE | 1.069 | [0.721, 1.584] | 7.4e-01 | 634 (317) |
| Negative-comment rate (OLS, diff) | M0 unadjusted | 0.129 | [0.121, 0.137] | 6.4e-201 | 20,456 (2,599) |
| Negative-comment rate (OLS, diff) | M1 controls | 0.096 | [0.087, 0.104] | 2.9e-105 | 20,456 (2,599) |
| Negative-comment rate (OLS, diff) | M2 within fear keywords | 0.092 | [0.083, 0.101] | 9.4e-88 | 13,069 (2,418) |
| Negative-comment rate (OLS, diff) | M2 within control keywords | 0.129 | [0.102, 0.157] | 2.3e-20 | 7,387 (181) |
| Negative-comment rate (OLS, diff) | M3 within-creator FE | 0.030 | [-0.010, 0.071] | 1.4e-01 | 438 (219) |
