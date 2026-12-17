"""WWW 2027 rebuttal checks (submission 6705).

R1  Indicator threshold (R3pq, 5GDq): drop Fear videos whose Gemini output lists
    exactly 2 indicators (i.e. a >=3 rule), re-fit M1, and report agreement with
    human consensus labels under each rule.
R2  US-only (5GDq): re-fit M1 on videos with region_code == US.
R3  Reply context (R3pq): in the 3,000 stance-labeled replies, how often a reply
    that Gemini (which saw the parent) labels as agreeing with a negative parent
    is scored non-negative by context-free RoBERTa, by Fear group.

Reuses load()/fit() from controlled_models_master.py so specs match the paper's M1.
Output: results/rebuttal_robustness.md
"""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score

from controlled_models_master import CONTROLS, fit, load

ROOT = Path(__file__).resolve().parents[1]

OUTCOMES = [  # (label, which frame, dv, kind, extra controls)
    ("Share rate PPML (ratio)", "v", "share_count", "ppml", ""),
    ("Share rate OLS log (ratio)", "v", "log_share_rate", "log", ""),
    ("Comment t50 (ratio)", "t50", "log_t50", "log", " + log_n"),
    ("Negative-comment rate (diff)", "neg", "neg_rate", "ols", " + log_n"),
]


def n_indicators(s):
    return s.fillna("").map(lambda x: len([p for p in x.split("|") if p.strip()]))


def m1_table(frames, keep, title):
    rows = []
    for name, which, dv, kind, extra in OUTCOMES:
        d = frames[which]
        d = d[d.video_id.isin(keep)]
        r = fit(f"{dv} ~ fear + {CONTROLS}{extra}", d, kind)
        rows.append(f"| {title} | {name} | {r['effect']:.3f} | [{r['ci_lo']:.3f}, {r['ci_hi']:.3f}] "
                    f"| {r['p']:.1e} | {r['n']:,} ({int(d.fear.sum()):,}) |")
        print(rows[-1])
    return rows


def main():
    v, t50, neg = load()
    frames = {"v": v, "t50": t50, "neg": neg}
    meta = pd.read_csv(ROOT / "data/master/videos_master.csv", dtype={"video_id": str},
                       usecols=["video_id", "region_code", "llm_label", "llm_indicators",
                                "annotator1_label", "annotator2_label"], low_memory=False)
    meta = meta[meta.llm_label.isin(["Fear", "Non-Fear"])]
    meta["k"] = n_indicators(meta.llm_indicators)
    out = ["# Rebuttal robustness checks", ""]

    # ---- R1 indicator threshold
    k_tab = pd.crosstab(meta.k.clip(upper=5), meta.llm_label)
    out += ["## R1. Indicator threshold", "",
            "Indicator count in Gemini output by label (5 = 5+):", "",
            k_tab.to_markdown(), ""]
    drop2 = set(meta[(meta.llm_label == "Fear") & (meta.k == 2)].video_id)
    drop_unk = set(meta[(meta.llm_label == "Fear") & (meta.k == 0)].video_id)
    all_ids = set(meta.video_id)

    h = meta[meta.annotator1_label.isin(["Fear", "Non-Fear"]) &
             (meta.annotator1_label == meta.annotator2_label)].copy()
    h["human"] = (h.annotator1_label == "Fear").astype(int)
    out += ["Agreement with human consensus (both annotators agree):", "",
            "| Rule | n | Fear precision | Fear recall | kappa |", "|---|---:|---:|---:|---:|"]
    for name, rule in [(">=2 (production)", lambda d: d.llm_label == "Fear"),
                       (">=3", lambda d: (d.llm_label == "Fear") & (d.k != 2)),
                       (">=3, also drop Fear with no listed indicators",
                        lambda d: (d.llm_label == "Fear") & (d.k >= 3))]:
        pred = rule(h).astype(int)
        tp = ((pred == 1) & (h.human == 1)).sum()
        out.append(f"| {name} | {len(h)} | {tp / pred.sum():.3f} | {tp / h.human.sum():.3f} "
                   f"| {cohen_kappa_score(h.human, pred):.3f} |")
    out += ["", "M1 re-fit (Fear videos removed under the stricter rule; Non-Fear unchanged):", "",
            "| Sample | Outcome | Effect | 95% CI | p | n (Fear) |", "|---|---|---:|---|---:|---:|"]
    out += m1_table(frames, all_ids, "All (production)")
    out += m1_table(frames, all_ids - drop2, ">=3 indicators")
    out += m1_table(frames, all_ids - drop2 - drop_unk, ">=3, drop no-indicator Fear")

    # ---- R2 US only
    region = meta.region_code.str.upper()
    shares = region.value_counts(normalize=True).head(10)
    out += ["", "## R2. Region", "", f"Classified videos: {len(meta):,}; missing region: "
            f"{region.isna().sum()}", "", "| Region | Share |", "|---|---:|"]
    out += [f"| {r} | {s:.1%} |" for r, s in shares.items()]
    fear_share = meta.assign(region=region).groupby("region").llm_label.apply(
        lambda s: (s == "Fear").mean()).loc[shares.index[:5]]
    out += ["", "Fear share within top regions: " +
            ", ".join(f"{r} {s:.1%}" for r, s in fear_share.items()), "",
            "| Sample | Outcome | Effect | 95% CI | p | n (Fear) |", "|---|---|---:|---|---:|---:|"]
    out += m1_table(frames, set(meta[region == "US"].video_id), "US only")
    out += m1_table(frames, set(meta[region != "US"].video_id), "Non-US")

    # ---- R3 reply context
    s = pd.read_csv(ROOT / "data/master/reply_stance_sample.csv")
    out += ["", "## R3. Reply context (stance sample, n=3,000)", "",
            "Among replies Gemini labels as **agreeing** with a parent (Gemini saw the parent), "
            "share whose context-free RoBERTa sentiment differs from the parent's:", "",
            "| Parent sentiment | Group | n agree | RoBERTa same as parent | RoBERTa opposite | RoBERTa neutral |",
            "|---|---|---:|---:|---:|---:|"]
    opp = {"negative": "positive", "positive": "negative"}
    for ps in ["negative", "positive"]:
        for g in ["Fear", "Non-Fear"]:
            d = s[(s.parent_sentiment == ps) & (s.llm_label == g) & (s.stance_to_parent == "agree")]
            out.append(f"| {ps} | {g} | {len(d)} | {(d.roberta_sentiment == ps).mean():.1%} | "
                       f"{(d.roberta_sentiment == opp[ps]).mean():.1%} | "
                       f"{(d.roberta_sentiment == 'neutral').mean():.1%} |")
    out += ["", "Stance distribution by parent sentiment and group (row %):", "",
            (pd.crosstab([s.parent_sentiment, s.llm_label], s.stance_to_parent, normalize="index")
             .mul(100).round(1).to_markdown()), ""]

    path = ROOT / "results" / "rebuttal_robustness.md"
    path.write_text("\n".join(out) + "\n")
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
