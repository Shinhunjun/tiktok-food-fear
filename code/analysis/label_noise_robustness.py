"""
A3: Label-noise robustness for the headline Fear vs. Non-Fear gaps.

The LLM classifier has Fear recall 0.99 but precision 0.72, so the Fear group
contains misclassified Non-Fear videos. Re-run the three headline outcomes with
stricter label definitions:
  - LLM (all)               : reference
  - LLM confidence >= 0.9   : both groups restricted to confident labels
  - LLM confidence == 1.0
  - Human final label       : 817 double-annotated videos, human label replaces LLM

For each: raw medians, Cliff's delta (MWU), and the M1 controlled estimate from
controlled_models_master.py (creator-clustered SEs). Also reports the precision
of each LLM subset against the human labels.

Output: results/label_noise_robustness.md, results/tables/label_noise_robustness.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import mannwhitneyu

from controlled_models_master import CONTROLS, fit, load

ROOT = Path(__file__).resolve().parents[1]


def cliffs(a, b):
    u, p = mannwhitneyu(a, b, alternative="two-sided")
    return 2 * u / (len(a) * len(b)) - 1, p


def main():
    v, t50, neg = load()
    lab = pd.read_csv(ROOT / "data/master/videos_master.csv", dtype={"video_id": str},
                      usecols=["video_id", "llm_confidence", "final_label"], low_memory=False)
    lab["llm_confidence"] = pd.to_numeric(lab["llm_confidence"], errors="coerce")

    defs = {
        "LLM (all)": lambda d: d.assign(fear=(d.llm_label == "Fear").astype(int)),
        "LLM confidence >= 0.9": lambda d: d[d.llm_confidence >= 0.9].assign(fear=(d.llm_label == "Fear").astype(int)),
        "LLM confidence = 1.0": lambda d: d[d.llm_confidence >= 1.0].assign(fear=(d.llm_label == "Fear").astype(int)),
        "Human final label": lambda d: d[d.final_label.isin(["Fear", "Non-Fear"])].assign(fear=(d.final_label == "Fear").astype(int)),
    }
    outcomes = [
        ("Share rate", v, "share_rate_raw", "log_share_rate", "log", ""),
        ("Comment t50", t50, "t50_days", "log_t50", "log", " + log_n"),
        ("Negative-comment rate", neg, "neg_rate", "neg_rate", "ols", " + log_n"),
    ]
    v["share_rate_raw"] = v["share_count"] / v["play_count"]

    rows = []
    for dname, f in defs.items():
        for oname, df, raw, dv, kind, extra in outcomes:
            d = f(df.merge(lab, on="video_id", how="left"))
            a, b = d.loc[d.fear == 1, raw], d.loc[d.fear == 0, raw]
            delta, p_mwu = cliffs(a, b)
            row = dict(labels=dname, outcome=oname, n_fear=len(a), n_nonfear=len(b),
                       med_fear=a.median(), med_nonfear=b.median(), cliffs_delta=delta, p_mwu=p_mwu)
            try:
                r = fit(f"{dv} ~ fear + {CONTROLS}{extra}", d, kind)
                row.update(adj=r["effect"], adj_lo=r["ci_lo"], adj_hi=r["ci_hi"], p_adj=r["p"])
            except Exception as e:  # tiny human subsets can be singular
                row.update(adj=np.nan, adj_lo=np.nan, adj_hi=np.nan, p_adj=np.nan)
                print(f"fit failed for {dname} / {oname}: {e}")
            rows.append(row)
            print({k: (round(x, 4) if isinstance(x, float) else x) for k, x in row.items()})
    res = pd.DataFrame(rows)
    res.to_csv(ROOT / "results/tables/label_noise_robustness.csv", index=False)

    # precision / recall of each LLM subset against human labels
    h = lab.merge(v[["video_id", "llm_label"]], on="video_id")
    h = h[h.final_label.isin(["Fear", "Non-Fear"])]
    prec = []
    for name, thr in [("LLM (all)", 0), ("LLM confidence >= 0.9", 0.9), ("LLM confidence = 1.0", 1.0)]:
        s = h[h.llm_confidence >= thr]
        tp = ((s.llm_label == "Fear") & (s.final_label == "Fear")).sum()
        prec.append((name, len(s), tp / (s.llm_label == "Fear").sum(), tp / (s.final_label == "Fear").sum()))

    L = ["# A3: Label-Noise Robustness", "",
         "Headline outcomes re-estimated under stricter Fear/Non-Fear label definitions. "
         "Adjusted = M1 from `controlled_models_master.py` (log views, duration bin, year FE, "
         "keyword-group FE; t50 and negativity also log #comments; creator-clustered SEs). "
         "Ratios for share rate and t50; difference in proportion for negativity.", "",
         "## LLM label quality by subset (vs. human final label, 817 videos)", "",
         "| Subset | n human-labeled | Fear precision | Fear recall |", "|---|---:|---:|---:|"]
    for name, n, p, r in prec:
        L.append(f"| {name} | {n} | {p:.3f} | {r:.3f} |")
    L += ["", "## Headline outcomes", "",
          "| Labels | Outcome | n Fear / Non-Fear | Median Fear | Median Non-Fear | Cliff's δ | Adjusted [95% CI] | p (adj) |",
          "|---|---|---:|---:|---:|---:|---|---:|"]
    for r in res.itertuples():
        adj = "n/a" if np.isnan(r.adj) else f"{r.adj:.3f} [{r.adj_lo:.3f}, {r.adj_hi:.3f}]"
        padj = "n/a" if np.isnan(r.p_adj) else f"{r.p_adj:.1e}"
        L.append(f"| {r.labels} | {r.outcome} | {r.n_fear:,} / {r.n_nonfear:,} | {r.med_fear:.4g} | "
                 f"{r.med_nonfear:.4g} | {r.cliffs_delta:+.3f} | {adj} | {padj} |")
    (ROOT / "results/label_noise_robustness.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
