# LLM vs Human Agreement (Fear/Non-Fear classification)

Zero-shot `gemini-3-flash-preview` labels vs.\ human annotation. Fear is the positive class for precision/recall/F1.

| Comparison | n | Accuracy | Cohen's kappa | Fear-F1 | Fear-Prec | Fear-Rec |
|---|---:|---:|---:|---:|---:|---:|
| LLM vs Annotator 1 | 819 | 0.941 | 0.787 | 0.821 | 0.701 | 0.991 |
| LLM vs Annotator 2 | 819 | 0.889 | 0.597 | 0.662 | 0.567 | 0.795 |
| LLM vs Human consensus | 734 / 819 | 0.963 | 0.814 | 0.834 | 0.723 | 0.986 |

Consensus n is over videos where both annotators agreed (of double-labeled).