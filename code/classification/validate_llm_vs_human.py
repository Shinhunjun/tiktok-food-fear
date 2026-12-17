"""Validate the zero-shot LLM Fear/Non-Fear classifier against human annotation.

Compares videos_master.llm_label to annotator1/annotator2 labels and to their
consensus (both annotators agree). Writes results/llm_human_agreement.md.
"""
import pandas as pd
from sklearn.metrics import (accuracy_score, cohen_kappa_score, f1_score,
                             precision_score, recall_score)

SRC = "data/master/videos_master.csv"
OUT = "results/llm_human_agreement.md"
V = ["Fear", "Non-Fear"]


def row(name, human, model, extra_n=None):
    n = len(human)
    acc = accuracy_score(human, model)
    k = cohen_kappa_score(human, model, labels=V)
    f1 = f1_score(human, model, labels=V, pos_label="Fear")
    p = precision_score(human, model, labels=V, pos_label="Fear", zero_division=0)
    r = recall_score(human, model, labels=V, pos_label="Fear", zero_division=0)
    ncol = f"{n}" + (f" / {extra_n}" if extra_n else "")
    return f"| {name} | {ncol} | {acc:.3f} | {k:.3f} | {f1:.3f} | {p:.3f} | {r:.3f} |"


def main():
    df = pd.read_csv(SRC, dtype={"video_id": str}, low_memory=False,
                     usecols=["video_id", "llm_label",
                              "annotator1_label", "annotator2_label"])
    df = df[df.llm_label.isin(V)]

    rows = []
    for i in (1, 2):
        c = f"annotator{i}_label"
        s = df[df[c].isin(V)]
        rows.append(row(f"LLM vs Annotator {i}", s[c], s.llm_label))

    both = df[df.annotator1_label.isin(V) & df.annotator2_label.isin(V)]
    cons = both[both.annotator1_label == both.annotator2_label]
    rows.append(row("LLM vs Human consensus", cons.annotator1_label,
                    cons.llm_label, extra_n=len(both)))

    out = [
        "# LLM vs Human Agreement (Fear/Non-Fear classification)", "",
        "Zero-shot `gemini-3-flash-preview` labels vs.\ human annotation. "
        "Fear is the positive class for precision/recall/F1.", "",
        "| Comparison | n | Accuracy | Cohen's kappa | Fear-F1 | Fear-Prec | Fear-Rec |",
        "|---|---:|---:|---:|---:|---:|---:|",
        *rows, "",
        "Consensus n is over videos where both annotators agreed (of double-labeled).",
    ]
    with open(OUT, "w") as f:
        f.write("\n".join(out))
    print("\n".join(out))
    print(f"\nwrote {OUT}")


if __name__ == "__main__":
    main()
