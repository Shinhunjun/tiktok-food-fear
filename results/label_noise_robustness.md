# A3: Label-Noise Robustness

Headline outcomes re-estimated under stricter Fear/Non-Fear label definitions. Adjusted = M1 from `controlled_models_master.py` (log views, duration bin, year FE, keyword-group FE; t50 and negativity also log #comments; creator-clustered SEs). Ratios for share rate and t50; difference in proportion for negativity.

## LLM label quality by subset (vs. human final label, 817 videos)

| Subset | n human-labeled | Fear precision | Fear recall |
|---|---:|---:|---:|
| LLM (all) | 817 | 0.635 | 0.900 |
| LLM confidence >= 0.9 | 715 | 0.782 | 0.944 |
| LLM confidence = 1.0 | 598 | 0.938 | 0.833 |

## Headline outcomes

| Labels | Outcome | n Fear / Non-Fear | Median Fear | Median Non-Fear | Cliff's δ | Adjusted [95% CI] | p (adj) |
|---|---|---:|---:|---:|---:|---|---:|
| LLM (all) | Share rate | 12,579 / 84,236 | 0.001417 | 0.0006101 | +0.158 | 1.712 [1.666, 1.759] | 0.0e+00 |
| LLM (all) | Comment t50 | 3,359 / 25,815 | 1.816 | 1.033 | +0.125 | 1.618 [1.503, 1.742] | 1.3e-37 |
| LLM (all) | Negative-comment rate | 2,599 / 17,857 | 0.2857 | 0.1333 | +0.392 | 0.096 [0.087, 0.104] | 2.9e-105 |
| LLM confidence >= 0.9 | Share rate | 7,284 / 80,990 | 0.001783 | 0.0006075 | +0.200 | 1.934 [1.868, 2.002] | 9.4e-305 |
| LLM confidence >= 0.9 | Comment t50 | 1,947 / 24,849 | 1.801 | 1.027 | +0.122 | 1.618 [1.474, 1.775] | 4.0e-24 |
| LLM confidence >= 0.9 | Negative-comment rate | 1,563 / 17,136 | 0.3077 | 0.125 | +0.443 | 0.111 [0.101, 0.122] | 1.4e-92 |
| LLM confidence = 1.0 | Share rate | 1,442 / 74,941 | 0.003428 | 0.0006031 | +0.348 | 2.991 [2.782, 3.217] | 6.4e-192 |
| LLM confidence = 1.0 | Comment t50 | 372 / 22,990 | 2.106 | 1.017 | +0.178 | 2.170 [1.774, 2.655] | 4.9e-14 |
| LLM confidence = 1.0 | Negative-comment rate | 306 / 15,762 | 0.3483 | 0.125 | +0.550 | 0.154 [0.131, 0.177] | 3.6e-39 |
| Human final label | Share rate | 110 / 707 | 0.003827 | 0.001405 | +0.404 | 2.685 [1.879, 3.836] | 5.9e-08 |
| Human final label | Comment t50 | 96 / 607 | 2.967 | 3.436 | +0.000 | 1.230 [0.840, 1.803] | 2.9e-01 |
| Human final label | Negative-comment rate | 80 / 455 | 0.307 | 0.1667 | +0.405 | 0.056 [0.018, 0.094] | 3.8e-03 |
