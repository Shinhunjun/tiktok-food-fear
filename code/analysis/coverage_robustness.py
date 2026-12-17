"""
Comment-coverage robustness for t50: restrict to videos whose collected comments
cover at least 90% of the reported comment count (near-complete threads), and to
uncensored videos (>= 365 days old at collection).

Output: results/coverage_robustness.md
"""

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import mannwhitneyu

ROOT = Path(__file__).resolve().parents[1]


def main():
    v = pd.read_csv(ROOT / "data/master/videos_master.csv", dtype={"video_id": str, "author_unique_id": str},
                    usecols=["video_id", "llm_label", "comment_count", "play_count", "duration", "year", "group",
                             "author_unique_id", "create_time"], low_memory=False)
    v = v[v.llm_label.isin(["Fear", "Non-Fear"])]
    c = pd.read_csv(ROOT / "data/master/comments_master.csv", usecols=["comment_id", "video_id", "create_time", "collected_at"],
                    dtype={"comment_id": str, "video_id": str}, low_memory=False).drop_duplicates("comment_id")
    n_col = c.groupby("video_id").size()
    coll = pd.to_datetime(c.collected_at, format="mixed", errors="coerce").groupby(c.video_id).min()
    v["coverage"] = v.video_id.map(n_col) / v.comment_count.replace(0, np.nan)
    v["age_days"] = (v.video_id.map(coll) - pd.to_datetime(v.create_time, unit="s")).dt.days
    c = c.merge(v[["video_id", "create_time"]].rename(columns={"create_time": "vt"}), on="video_id")
    c["d"] = (pd.to_numeric(c.create_time, errors="coerce") - c.vt) / 86400
    c = c[(c.d >= 0) & (c.d <= 365)]
    q = c.groupby("video_id").d.agg(n="size", t50="median")
    q = q[q.n >= 5].join(v.set_index("video_id"))
    q["fear"] = (q.llm_label == "Fear").astype(int)
    q["log_t50"], q["log_n"] = np.log(q.t50), np.log(q.n)
    q["log_views"] = np.log(q.play_count.clip(lower=1))
    q["dur_bin"] = pd.cut(q.duration, [-1, 0, 15, 30, 60, 180, np.inf], labels=list("uabcde"))
    L = ["# Comment-Coverage Robustness (t50)", "",
         "| Subset | n Fear / Non-Fear | median t50 Fear | Non-Fear | Ratio | Cliff's delta | Adjusted ratio [95% CI] |",
         "|---|---:|---:|---:|---:|---:|---|"]
    for name, d in [("All", q), ("Coverage >= 90%", q[q.coverage >= 0.9]),
                    ("Coverage >= 90% and age >= 365 d", q[(q.coverage >= 0.9) & (q.age_days >= 365)])]:
        a, b = d[d.fear == 1].t50, d[d.fear == 0].t50
        u, _ = mannwhitneyu(a, b)
        res = smf.ols("log_t50 ~ fear + log_views + log_n + C(dur_bin) + C(year) + C(group)", d).fit(
            cov_type="cluster", cov_kwds={"groups": pd.factorize(d.author_unique_id)[0]})
        bb, se = res.params["fear"], res.bse["fear"]
        L.append(f"| {name} | {len(a):,} / {len(b):,} | {a.median():.2f} | {b.median():.2f} | {a.median() / b.median():.2f}x | "
                 f"{2 * u / (len(a) * len(b)) - 1:+.3f} | {np.exp(bb):.2f}x [{np.exp(bb - 1.96 * se):.2f}, {np.exp(bb + 1.96 * se):.2f}] (p={res.pvalues['fear']:.1e}) |")
    (ROOT / "results/coverage_robustness.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
