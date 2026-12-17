"""
A2: Confound-controlled models for the headline Fear vs. Non-Fear gaps.

Tests whether the Fear effect on (1) share rate, (2) comment half-life t50, and
(3) per-video comment negativity survives controls for reach, video duration,
upload year, and keyword group, with standard errors clustered by creator.

Specifications per outcome:
  M0  unadjusted
  M1  + log views, duration bin, upload-year FE, keyword-group FE
  M2  M1 estimated separately within each keyword group (fear / control seeds)
  M3  within-creator: M1 + creator fixed effects, creators with both labels only

Note: author_follower_count is all zeros in videos_master (not returned by the
Research API), so creator size cannot be controlled directly; M3 absorbs it.

Inputs:
  data/master/videos_master.csv
  results/tables/c2_per_video_comment_velocity_master.csv  (t50, >=5 comments)
  results/tables/c1_per_video_negative_rates_master.csv    (neg_rate, >=5 comments)
Outputs:
  results/tables/controlled_models_master.csv
  results/controlled_models_master.md
"""

from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results" / "tables"

CONTROLS = "log_views + C(dur_bin) + C(year) + C(group)"


def load():
    v = pd.read_csv(
        ROOT / "data/master/videos_master.csv",
        dtype={"video_id": str, "author_unique_id": str},
        usecols=["video_id", "group", "year", "author_unique_id", "duration",
                 "play_count", "share_count", "llm_label"],
        low_memory=False,
    )
    v = v[v["llm_label"].isin(["Fear", "Non-Fear"]) & (v["play_count"] > 0)].copy()
    v["fear"] = (v["llm_label"] == "Fear").astype(int)
    v["log_views"] = np.log(v["play_count"])
    # duration == 0 means missing (7.5K videos); keep as its own bin
    v["dur_bin"] = pd.cut(v["duration"], [-1, 0, 15, 30, 60, 180, np.inf],
                          labels=["unknown", "<=15", "15-30", "30-60", "60-180", ">180"])
    v["log_share_rate"] = np.log((v["share_count"] + 0.5) / v["play_count"])

    t50 = pd.read_csv(TABLES / "c2_per_video_comment_velocity_master.csv",
                      dtype={"video_id": str})[["video_id", "n_comments", "t50_days"]]
    neg = pd.read_csv(TABLES / "c1_per_video_negative_rates_master.csv",
                      dtype={"video_id": str})[["video_id", "total_comments", "neg_rate"]]
    t50 = v.merge(t50, on="video_id")
    t50["log_t50"] = np.log(t50["t50_days"])
    t50["log_n"] = np.log(t50["n_comments"])
    neg = v.merge(neg, on="video_id")
    neg["log_n"] = np.log(neg["total_comments"])
    return v, t50, neg


def fit(formula, df, kind):
    df = df.dropna(subset=["author_unique_id"])
    groups = pd.factorize(df["author_unique_id"])[0]
    cov = dict(cov_type="cluster", cov_kwds={"groups": groups})
    if kind == "ppml":
        res = smf.glm(formula, df, family=sm.families.Poisson(), offset=df["log_views"]).fit(maxiter=200, **cov)
    else:
        res = smf.ols(formula, df).fit(**cov)
    b, se, p = res.params["fear"], res.bse["fear"], res.pvalues["fear"]
    lo, hi = b - 1.96 * se, b + 1.96 * se
    if kind in ("ppml", "log"):  # report as multiplicative ratio
        return dict(effect=np.exp(b), ci_lo=np.exp(lo), ci_hi=np.exp(hi), p=p, n=int(res.nobs))
    return dict(effect=b, ci_lo=lo, ci_hi=hi, p=p, n=int(res.nobs))


def mixed_creators(df):
    k = df.groupby("author_unique_id")["fear"].nunique()
    return df[df["author_unique_id"].isin(k[k == 2].index)]


def run_outcome(name, df, dv, kind, extra=""):
    ctrl = CONTROLS + extra
    rows = [("M0 unadjusted", f"{dv} ~ fear", df),
            ("M1 controls", f"{dv} ~ fear + {ctrl}", df)]
    for g in ["fear", "control"]:
        rows.append((f"M2 within {g} keywords",
                     f"{dv} ~ fear + {ctrl.replace(' + C(group)', '')}", df[df["group"] == g]))
    rows.append(("M3 within-creator FE",
                 f"{dv} ~ fear + {ctrl} + C(author_unique_id)", mixed_creators(df)))
    out = []
    for spec, formula, d in rows:
        r = fit(formula, d, kind)
        r.update(outcome=name, spec=spec, n_fear=int(d["fear"].sum()))
        out.append(r)
        print(f"{name:28s} {spec:26s} effect={r['effect']:.3f} "
              f"[{r['ci_lo']:.3f}, {r['ci_hi']:.3f}] p={r['p']:.2e} n={r['n']}")
    return out


def main():
    v, t50, neg = load()
    res = []
    res += run_outcome("Share rate (PPML, ratio)", v, "share_count", "ppml")
    res += run_outcome("Share rate (OLS log, ratio)", v, "log_share_rate", "log")
    res += run_outcome("Comment t50 (OLS log, ratio)", t50, "log_t50", "log", extra=" + log_n")
    res += run_outcome("Negative-comment rate (OLS, diff)", neg, "neg_rate", "ols", extra=" + log_n")

    df = pd.DataFrame(res)[["outcome", "spec", "effect", "ci_lo", "ci_hi", "p", "n", "n_fear"]]
    df.to_csv(TABLES / "controlled_models_master.csv", index=False)

    lines = [
        "# A2: Confound-Controlled Models (Fear vs. Non-Fear)",
        "",
        "Fear coefficient per outcome and specification. Ratios are exp(coef); the negativity "
        "effect is a difference in proportion. 95% CIs and p-values use creator-clustered SEs.",
        "",
        f"Controls (M1): log views, duration bin (incl. unknown), upload-year FE, keyword-group FE; "
        f"t50 and negativity also control for log #comments. M3 adds creator FE "
        f"on creators with both Fear and Non-Fear videos. Creator follower counts are unavailable "
        f"(all zero in the Research API pull), so creator size is only absorbed in M3.",
        "",
        "| Outcome | Spec | Effect | 95% CI | p | n (Fear) |",
        "|---|---|---:|---|---:|---:|",
    ]
    for r in df.itertuples():
        lines.append(f"| {r.outcome} | {r.spec} | {r.effect:.3f} | [{r.ci_lo:.3f}, {r.ci_hi:.3f}] "
                     f"| {r.p:.1e} | {r.n:,} ({r.n_fear:,}) |")
    (ROOT / "results" / "controlled_models_master.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
