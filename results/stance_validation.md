# Stance label verification (100 replies)

One annotator (Jun) saw each Gemini stance label and marked it correct or incorrect (labels visible, so estimates may be optimistic). Data: `data/stance_validation/stance_verified.csv`.

| Label | Accuracy | Precision (Gemini = yes) | NPV (Gemini = no) |
|---|---:|---:|---:|
| Stance (agree/disagree/neutral) | 0.88 | agree 0.84 (n=51), disagree 0.93 (n=30), neutral 0.89 (n=19) | |
| Corrective | 0.90 | 0.81 (n=37) | 0.95 (n=63) |
| Amplifying | 0.93 | 0.82 (n=34) | 0.98 (n=66) |

By video label: stance accuracy 0.85 (Fear, n=79) vs. 1.00 (Non-Fear, n=21).

## Final human labels and agreement
Human labels = Gemini label where marked correct; flipped for wrong binary labels; for the 12 wrong stance labels the annotator chose the correct stance. Columns `human_*` in `stance_verified.csv`.

| Label | Agreement | Cohen's κ | Precision | Recall |
|---|---:|---:|---:|---:|
| Stance | 0.88 | 0.81 | – | – |
| Corrective | 0.90 | 0.78 | 0.81 | 0.91 |
| Amplifying | 0.93 | 0.84 | 0.82 | 0.97 |
