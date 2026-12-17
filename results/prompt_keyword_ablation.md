# Prompt Keyword Ablation

Human-labeled videos re-classified under both prompts: n=770. with_meta = production prompt (search keyword + keyword group); no_meta = same prompt without the metadata block.

| Condition | vs. human: accuracy | kappa | Fear precision | Fear recall | Fear-labeled share |
|---|---:|---:|---:|---:|---:|
| with_meta | 0.944 | 0.775 | 0.720 | 0.918 | 0.162 |
| no_meta | 0.942 | 0.765 | 0.712 | 0.908 | 0.162 |

Agreement between conditions: 0.984 (kappa 0.943).

## By keyword group (share labeled Fear)

| Group | n | with_meta | no_meta | human |
|---|---:|---:|---:|---:|
| control | 365 | 0.022 | 0.016 | 0.008 |
| fear | 405 | 0.289 | 0.294 | 0.235 |

## Label changes (rows with_meta, columns no_meta)

| with_meta   |   Fear |   Non-Fear |
|:------------|-------:|-----------:|
| Fear        |    119 |          6 |
| Non-Fear    |      6 |        639 |
