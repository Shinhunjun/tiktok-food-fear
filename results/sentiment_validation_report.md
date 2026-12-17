# Sentiment Validation (A1)

Single annotator (Annotator 1) labeled 208 of the 360 stratified comments (stratified by RoBERTa label x keyword group). Labeling stopped early because the positive/neutral boundary was hard to judge consistently.

- Accuracy 0.683, macro-F1 0.688, Cohen's kappa 0.525
- Recall of human-negative comments: 0.907

## Confusion matrix

|                |   model positive |   model neutral |   model negative |
|:---------------|-----------------:|----------------:|-----------------:|
| human positive |               44 |               6 |                2 |
| human neutral  |               26 |              59 |               28 |
| human negative |                1 |               3 |               39 |

## Calibrated negative share by video label

Comments with a video label: 161 (Fear 28, Non-Fear 133). 2,000 stratified bootstrap draws.

| | Model share | Calibrated share [95% CI] |
|---|---:|---|
| Fear | 0.325 | 0.244 [0.162, 0.325] |
| Non-Fear | 0.209 | 0.129 [0.091, 0.173] |
| Difference | +0.116 | +0.115 [+0.019, +0.196] |
