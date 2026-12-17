## Validation against human labels (stratified by RoBERTa label and keyword group)

| Model | n | Accuracy | kappa | Macro-F1 | Negative recall |
|---|---:|---:|---:|---:|---:|
| RoBERTa (paper) | 208 | 0.683 | 0.525 | 0.688 | 0.907 |
| gemini-3-flash-preview | 208 | 0.644 | 0.474 | 0.645 | 0.767 |

Gemini vs RoBERTa agreement: 0.745 (kappa 0.617).

## Negativity gap on a random comment sample (English, 2,000 per group)

| Group | Gemini negative | RoBERTa negative (same comments) |
|---|---:|---:|
| Fear | 36.4% | 33.4% |
| Non-Fear | 16.3% | 18.1% |
| Gap (Fear - Non-Fear) | +20.1% | +15.3% |

## Reply transitions with parent context (stance sample, n=3,000; parent sentiment from RoBERTa)

| Parent -> reply | Fear (Gemini w/ context) | Non-Fear (Gemini w/ context) | Fear (RoBERTa) | Non-Fear (RoBERTa) |
|---|---:|---:|---:|---:|
| negative -> negative | 50.8% | 42.6% | 37.0% | 36.6% |
| negative -> positive | 15.4% | 25.8% | 19.2% | 20.2% |
| positive -> positive | 51.8% | 69.0% | 40.6% | 60.2% |
| positive -> negative | 25.8% | 11.6% | 22.8% | 13.6% |

