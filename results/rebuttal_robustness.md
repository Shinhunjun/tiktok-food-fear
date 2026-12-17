# Rebuttal robustness checks

## R1. Indicator threshold

Indicator count in Gemini output by label (5 = 5+):

|   k |   Fear |   Non-Fear |
|----:|-------:|-----------:|
|   0 |   3377 |      84327 |
|   1 |      0 |        203 |
|   2 |   1678 |          5 |
|   3 |   3297 |          0 |
|   4 |   2309 |          1 |
|   5 |   2037 |          0 |

Agreement with human consensus (both annotators agree):

| Rule | n | Fear precision | Fear recall | kappa |
|---|---:|---:|---:|---:|
| >=2 (production) | 734 | 0.723 | 0.986 | 0.814 |
| >=3 | 734 | 0.694 | 0.855 | 0.739 |
| >=3, also drop Fear with no listed indicators | 734 | 1.000 | 0.841 | 0.905 |

M1 re-fit (Fear videos removed under the stricter rule; Non-Fear unchanged):

| Sample | Outcome | Effect | 95% CI | p | n (Fear) |
|---|---|---:|---|---:|---:|
| All (production) | Share rate PPML (ratio) | 2.047 | [1.673, 2.505] | 3.4e-12 | 96,815 (12,579) |
| All (production) | Share rate OLS log (ratio) | 1.712 | [1.666, 1.759] | 0.0e+00 | 96,815 (12,579) |
| All (production) | Comment t50 (ratio) | 1.618 | [1.503, 1.742] | 1.3e-37 | 29,174 (3,359) |
| All (production) | Negative-comment rate (diff) | 0.096 | [0.087, 0.104] | 2.9e-105 | 20,456 (2,599) |
| >=3 indicators | Share rate PPML (ratio) | 2.137 | [1.735, 2.633] | 9.9e-13 | 95,146 (10,910) |
| >=3 indicators | Share rate OLS log (ratio) | 1.781 | [1.730, 1.833] | 0.0e+00 | 95,146 (10,910) |
| >=3 indicators | Comment t50 (ratio) | 1.644 | [1.521, 1.778] | 9.1e-36 | 28,754 (2,939) |
| >=3 indicators | Negative-comment rate (diff) | 0.097 | [0.088, 0.106] | 5.9e-98 | 20,139 (2,282) |
| >=3, drop no-indicator Fear | Share rate PPML (ratio) | 2.094 | [1.657, 2.646] | 6.3e-10 | 91,786 (7,550) |
| >=3, drop no-indicator Fear | Share rate OLS log (ratio) | 1.888 | [1.826, 1.953] | 6.4e-299 | 91,786 (7,550) |
| >=3, drop no-indicator Fear | Comment t50 (ratio) | 1.619 | [1.478, 1.774] | 5.0e-25 | 27,828 (2,013) |
| >=3, drop no-indicator Fear | Negative-comment rate (diff) | 0.102 | [0.091, 0.112] | 9.1e-81 | 19,475 (1,618) |

## R2. Region

Classified videos: 97,234; missing region: 10

| Region | Share |
|---|---:|
| US | 54.6% |
| GB | 12.0% |
| AU | 3.1% |
| NG | 2.3% |
| PH | 2.2% |
| MY | 1.6% |
| PK | 1.5% |
| ZA | 1.3% |
| FR | 1.2% |
| DE | 1.2% |

Fear share within top regions: US 13.6%, GB 12.5%, AU 8.9%, NG 18.4%, PH 13.0%

| Sample | Outcome | Effect | 95% CI | p | n (Fear) |
|---|---|---:|---|---:|---:|
| US only | Share rate PPML (ratio) | 2.256 | [1.678, 3.034] | 7.3e-08 | 52,932 (7,195) |
| US only | Share rate OLS log (ratio) | 1.837 | [1.772, 1.903] | 1.1e-245 | 52,932 (7,195) |
| US only | Comment t50 (ratio) | 1.728 | [1.570, 1.903] | 7.2e-29 | 16,349 (1,986) |
| US only | Negative-comment rate (diff) | 0.118 | [0.107, 0.128] | 7.4e-102 | 13,044 (1,676) |
| Non-US | Share rate PPML (ratio) | 1.775 | [1.446, 2.179] | 4.0e-08 | 43,883 (5,384) |
| Non-US | Share rate OLS log (ratio) | 1.565 | [1.501, 1.632] | 1.7e-97 | 43,883 (5,384) |
| Non-US | Comment t50 (ratio) | 1.480 | [1.321, 1.657] | 1.2e-11 | 12,825 (1,373) |
| Non-US | Negative-comment rate (diff) | 0.056 | [0.042, 0.069] | 5.1e-15 | 7,412 (923) |

## R3. Reply context (stance sample, n=3,000)

Among replies Gemini labels as **agreeing** with a parent (Gemini saw the parent), share whose context-free RoBERTa sentiment differs from the parent's:

| Parent sentiment | Group | n agree | RoBERTa same as parent | RoBERTa opposite | RoBERTa neutral |
|---|---|---:|---:|---:|---:|
| negative | Fear | 292 | 39.0% | 21.2% | 39.7% |
| negative | Non-Fear | 314 | 40.1% | 25.5% | 34.4% |
| positive | Fear | 317 | 57.4% | 15.1% | 27.4% |
| positive | Non-Fear | 357 | 72.0% | 9.2% | 18.8% |

Stance distribution by parent sentiment and group (row %):

|                          |   agree |   disagree |   neutral |
|:-------------------------|--------:|-----------:|----------:|
| ('negative', 'Fear')     |    58.4 |       24.2 |      17.4 |
| ('negative', 'Non-Fear') |    62.8 |       17.6 |      19.6 |
| ('neutral', 'Fear')      |    54.4 |       14.6 |      31   |
| ('neutral', 'Non-Fear')  |    53   |       13.6 |      33.4 |
| ('positive', 'Fear')     |    63.4 |       17.8 |      18.8 |
| ('positive', 'Non-Fear') |    71.4 |        6.8 |      21.8 |


## R1b. >=4 indicator threshold (added 2026-12-16 for R3pq Q1 "why not 3 or 4")

Fear videos with exactly 2 or 3 listed indicators removed (no-indicator Fear kept, as in the >=3 row). Fear kept: 7,723.

| Rule | Human consensus n | Fear precision | Fear recall | kappa |
|---|---:|---:|---:|---:|
| >=2 (production) | 734 | 0.723 | 0.986 | 0.814 |
| >=3 | 734 | 0.694 | 0.855 | 0.739 |
| >=4 | 734 | 0.544 | 0.449 | 0.445 |

| Sample | Outcome | Effect | 95% CI | p | n (Fear) |
|---|---|---:|---|---:|---:|
| >=4 indicators | Share rate PPML (ratio) | 2.427 | [1.938, 3.038] | 1.0e-14 | 91,873 (7,637) |
| >=4 indicators | Share rate OLS log (ratio) | 1.902 | [1.838, 1.968] | 8.6e-301 | 91,873 (7,637) |
| >=4 indicators | Comment t50 (ratio) | 1.672 | [1.525, 1.833] | 4.9e-28 | 27,887 (2,072) |
| >=4 indicators | Negative-comment rate (diff) | 0.101 | [0.091, 0.112] | 1.6e-76 | 19,435 (1,578) |
