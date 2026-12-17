"""
Item 4: model-based test of the reply-direction ("asymmetric damping") result.

Replaces the pooled per-cell two-proportion z-tests with one logistic model per
reply outcome, clustered by video:

  reply_negative ~ fear * C(parent_sentiment)    (GEE Binomial, independence, robust SE by video)
  reply_positive ~ fear * C(parent_sentiment)

Reports the Fear effect within each parent-sentiment cell as an odds ratio and as
predicted probabilities, and the Wald test that the Fear effect is equal across
parent cells (the "asymmetry" claim).

Output: results/reply_direction_gee.md, results/tables/reply_direction_gee.csv
"""

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "master"
SENTS = ["positive", "neutral", "negative"]


def load():
    r = pd.read_csv(MASTER / "replies_master.csv",
                    usecols=["reply_id", "parent_comment_id", "video_id", "llm_label", "roberta_sentiment"],
                    dtype={"reply_id": str, "parent_comment_id": str, "video_id": str}, low_memory=False)
    c = pd.read_csv(MASTER / "comments_master.csv", usecols=["comment_id", "roberta_sentiment"],
                    dtype={"comment_id": str}, low_memory=False)
    df = r.rename(columns={"roberta_sentiment": "reply_s"}).merge(
        c.rename(columns={"comment_id": "parent_comment_id", "roberta_sentiment": "parent_s"}),
        on="parent_comment_id")
    df = df[df["llm_label"].isin(["Fear", "Non-Fear"]) & df["reply_s"].isin(SENTS) & df["parent_s"].isin(SENTS)]
    df["fear"] = (df["llm_label"] == "Fear").astype(int)
    df["parent_s"] = pd.Categorical(df["parent_s"], categories=["neutral", "negative", "positive"])
    df["reply_neg"] = (df["reply_s"] == "negative").astype(int)
    df["reply_pos"] = (df["reply_s"] == "positive").astype(int)
    return df.sort_values("video_id").reset_index(drop=True)


def fit(df, dv):
    m = smf.gee(f"{dv} ~ fear * C(parent_s)", groups="video_id", data=df,
                family=sm.families.Binomial(), cov_struct=sm.cov_struct.Independence()).fit()
    names = list(m.params.index)
    rows = []
    for ps in ["negative", "positive", "neutral"]:
        L = np.zeros(len(names))
        L[names.index("fear")] = 1
        inter = f"fear:C(parent_s)[T.{ps}]"
        if inter in names:
            L[names.index(inter)] = 1
        b = L @ m.params.values
        se = np.sqrt(L @ m.cov_params().values @ L)
        grid = pd.DataFrame({"fear": [1, 0], "parent_s": pd.Categorical([ps, ps], categories=df["parent_s"].cat.categories)})
        p1, p0 = m.predict(grid)
        rows.append(dict(outcome=dv, parent=ps, p_fear=p1, p_nonfear=p0, odds_ratio=np.exp(b),
                         or_lo=np.exp(b - 1.96 * se), or_hi=np.exp(b + 1.96 * se),
                         p=2 * (1 - __import__("scipy").stats.norm.cdf(abs(b / se)))))
    inter_terms = [n for n in names if n.startswith("fear:")]
    R = np.zeros((len(inter_terms), len(names)))
    for i, t in enumerate(inter_terms):
        R[i, names.index(t)] = 1
    wald = m.wald_test(R, scalar=True)
    return rows, float(wald.statistic), float(wald.pvalue), int(m.nobs), df["video_id"].nunique()


def main():
    df = load()
    out, walds = [], {}
    for dv in ["reply_neg", "reply_pos"]:
        rows, w, p, n, k = fit(df, dv)
        out += rows
        walds[dv] = (w, p, n, k)
        print(dv, f"wald={w:.1f} p={p:.1e} n={n:,} videos={k:,}")
        for r in rows:
            print("  ", {k2: (round(v, 4) if isinstance(v, float) else v) for k2, v in r.items()})
    t = pd.DataFrame(out)
    t.to_csv(ROOT / "results/tables/reply_direction_gee.csv", index=False)

    lab = {"reply_neg": "P(reply is negative)", "reply_pos": "P(reply is positive)"}
    L = ["# Reply Direction: Video-Clustered Logistic Models (GEE)", "",
         "Model: outcome ~ fear × parent sentiment, GEE Binomial with independence working "
         "correlation and robust SEs clustered by video. Fear effect per parent cell = fear main "
         "effect + interaction. Wald test: the Fear effect is the same across parent cells.", ""]
    for dv in ["reply_neg", "reply_pos"]:
        w, p, n, k = walds[dv]
        L += [f"## {lab[dv]}", "", f"n = {n:,} reply–parent pairs in {k:,} videos. "
              f"Wald test of equal Fear effect across parent cells: χ² = {w:.1f}, p = {p:.1e}.", "",
              "| Parent sentiment | Fear | Non-Fear | Odds ratio [95% CI] | p |", "|---|---:|---:|---|---:|"]
        for r in t[t.outcome == dv].itertuples():
            L.append(f"| {r.parent} | {r.p_fear:.1%} | {r.p_nonfear:.1%} | "
                     f"{r.odds_ratio:.2f} [{r.or_lo:.2f}, {r.or_hi:.2f}] | {r.p:.1e} |")
        L.append("")
    (ROOT / "results/reply_direction_gee.md").write_text("\n".join(L))


if __name__ == "__main__":
    main()
