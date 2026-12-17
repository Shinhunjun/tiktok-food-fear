"""
N2: Counter-speech / stance detection in replies with Gemini.

Samples 3,000 English replies (1,500 Fear-video, 1,500 Non-Fear-video), stratified
by parent-comment RoBERTa sentiment (500 per sentiment per group), and labels each
reply relative to its parent comment and the video's claim:
  stance_to_parent: agree | disagree | neutral
  corrective:       true if the reply challenges/corrects a food/health claim
  amplifying:       true if the reply escalates fear or alarm

Usage:
  python scripts/reply_stance_gemini.py --pilot     # 40 replies, print only
  python scripts/reply_stance_gemini.py --label     # full run (resumable)
  python scripts/reply_stance_gemini.py --analyze   # write results/reply_stance_analysis.md

Outputs:
  data/master/reply_stance_sample.csv
  results/reply_stance_analysis.md
"""

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "data" / "master"
SAMPLE = MASTER / "reply_stance_sample_input.csv"
OUT = MASTER / "reply_stance_sample.csv"
REPORT = ROOT / "results" / "reply_stance_analysis.md"

MODEL = "gemini-3-flash-preview"
BATCH = 20
PER_CELL = 500
SEED = 0

CODEBOOK = """You are annotating TikTok reply comments under food and nutrition videos.
Each item gives: the video's description/transcript snippet (VIDEO), a top-level
comment (PARENT), and a reply to that comment (REPLY). Label the REPLY only.

stance_to_parent:
  "agree"    - reply supports, affirms, thanks, or builds on the parent's point.
  "disagree" - reply pushes back on, mocks, contradicts, or rejects the parent.
  "neutral"  - neither: questions, jokes unrelated to the point, tagging friends,
               off-topic, or unclear.

corrective (true/false):
  true if the reply challenges or corrects a food/health/nutrition claim made by
  the parent or the video - e.g., says it is false, misinformation, fear-mongering,
  exaggerated, cites evidence/science/dose ("the dose makes the poison"), or
  offers a factual correction. Disagreeing about taste or personal preference is
  NOT corrective. Correcting a non-health detail is NOT corrective.

amplifying (true/false):
  true if the reply escalates fear or alarm about a food, ingredient, brand, or
  institution - e.g., adds new dangers, says "this is poison", "they are killing
  us", "never eating this again", conspiracy or distrust claims. Simply agreeing
  "wow" without added alarm is NOT amplifying.

corrective and amplifying can both be false; they are rarely both true.

Return ONLY a JSON array, one object per item, in the same order:
[{"id": "<id>", "stance_to_parent": "agree|disagree|neutral", "corrective": true|false, "amplifying": true|false}]
"""


def build_sample():
    r = pd.read_csv(MASTER / "replies_master.csv",
                    dtype={"reply_id": str, "parent_comment_id": str, "video_id": str},
                    low_memory=False)
    r = r[(r["comment_language"] == "en") & r["text"].notna()
          & r["llm_label"].isin(["Fear", "Non-Fear"])]
    r = r[r["text"].str.strip().str.len() > 0]
    c = pd.read_csv(MASTER / "comments_master.csv",
                    usecols=["comment_id", "text", "roberta_sentiment"],
                    dtype={"comment_id": str}, low_memory=False)
    c = c.rename(columns={"comment_id": "parent_comment_id", "text": "parent_text",
                          "roberta_sentiment": "parent_sentiment"})
    m = r.merge(c, on="parent_comment_id")
    m = m[m["parent_text"].notna() & m["parent_sentiment"].isin(["positive", "neutral", "negative"])]
    m = m[m["parent_text"].str.strip().str.len() > 0]

    s = (m.groupby(["llm_label", "parent_sentiment"], group_keys=False)
          .apply(lambda d: d.sample(PER_CELL, random_state=SEED)))

    v = pd.read_csv(MASTER / "videos_master.csv",
                    usecols=["video_id", "desc", "transcript"],
                    dtype={"video_id": str}, low_memory=False)
    s = s.merge(v, on="video_id", how="left")
    s["video_text"] = (s["desc"].fillna("") + " | " + s["transcript"].fillna("").str[:600]).str.strip(" |")
    cols = ["reply_id", "parent_comment_id", "video_id", "llm_label", "parent_sentiment",
            "roberta_sentiment", "digg_count", "text", "parent_text", "video_text"]
    s = s[cols].sample(frac=1, random_state=SEED).reset_index(drop=True)
    s.to_csv(SAMPLE, index=False, escapechar="\\", quoting=1)
    print(f"sample: {len(s)} rows -> {SAMPLE}")
    print(pd.crosstab(s["llm_label"], s["parent_sentiment"]))
    return s


def load_sample():
    if SAMPLE.exists():
        return pd.read_csv(SAMPLE, dtype={"reply_id": str, "parent_comment_id": str, "video_id": str},
                           escapechar="\\", low_memory=False)
    return build_sample()


def client():
    from google import genai
    return genai.Client(vertexai=True, project="YOUR_GCP_PROJECT", location="global")


def label_batch(cl, rows, retries=6):
    from google.genai import types
    # short positional ids: the model occasionally mangles 19-digit reply ids
    items = [{"id": str(k),
              "VIDEO": str(r.video_text)[:700],
              "PARENT": str(r.parent_text)[:500],
              "REPLY": str(r.text)[:500]} for k, r in enumerate(rows.itertuples())]
    prompt = CODEBOOK + "\nITEMS:\n" + json.dumps(items, ensure_ascii=False)
    for attempt in range(retries):
        try:
            if attempt > 0:
                cl = client()  # fresh connection after a dropped one
            resp = cl.models.generate_content(
                model=MODEL, contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.1, response_mime_type="application/json",
                    # default thinking makes long batches stall until the server drops them
                    thinking_config=types.ThinkingConfig(thinking_level="low")))
            out = json.loads(resp.text)
            got = {str(o["id"]): o for o in out}
            want = [str(k) for k in range(len(rows))]
            if set(got) >= set(want):
                return [got[k] for k in want]
            raise ValueError(f"missing ids: {len(set(want) - set(got))}")
        except Exception as e:  # retry API, JSON, and id-mismatch errors
            if "403" in str(e) or "401" in str(e) or "credentials" in str(e).lower():
                raise
            wait = 2 ** attempt * 3
            print(f"  retry {attempt + 1}: {str(e)[:150]} (sleep {wait}s)")
            time.sleep(wait)
    raise RuntimeError("batch failed after retries")


def to_records(rows, labels):
    recs = rows.copy()
    recs["stance_to_parent"] = [l.get("stance_to_parent") for l in labels]
    recs["corrective"] = [bool(l.get("corrective")) for l in labels]
    recs["amplifying"] = [bool(l.get("amplifying")) for l in labels]
    return recs


def pilot():
    s = load_sample()
    rows = pd.concat([s[s["llm_label"] == "Fear"].head(20), s[s["llm_label"] == "Non-Fear"].head(20)])
    cl = client()
    recs = pd.concat([to_records(b, label_batch(cl, b)) for b in (rows.iloc[:20], rows.iloc[20:])])
    pd.set_option("display.width", 250, "display.max_colwidth", 70)
    print(recs[["llm_label", "parent_text", "text", "stance_to_parent", "corrective", "amplifying"]])


def label():
    s = load_sample()
    done = pd.read_csv(OUT, dtype={"reply_id": str}, escapechar="\\", low_memory=False) if OUT.exists() else None
    todo = s if done is None else s[~s["reply_id"].isin(done["reply_id"])]
    print(f"{len(todo)} to label")
    cl = client()
    n_req = 0
    for i in range(0, len(todo), BATCH):
        b = todo.iloc[i:i + BATCH]
        recs = to_records(b, label_batch(cl, b))
        n_req += 1
        recs.to_csv(OUT, mode="a", header=not OUT.exists(), index=False, escapechar="\\", quoting=1)
        if n_req % 10 == 0:
            print(f"  {i + len(b)}/{len(todo)} labeled ({n_req} requests)")
    print(f"done: {n_req} requests")


# ---------- analysis ----------

def cohen_h(p1, p2):
    return 2 * np.arcsin(np.sqrt(p1)) - 2 * np.arcsin(np.sqrt(p2))


def cliffs_delta(a, b):
    from scipy.stats import mannwhitneyu
    u = mannwhitneyu(a, b, alternative="two-sided")
    return 2 * u.statistic / (len(a) * len(b)) - 1, u.pvalue


def analyze():
    from statsmodels.stats.multitest import multipletests
    from statsmodels.stats.proportion import proportions_ztest
    import statsmodels.api as sm
    import statsmodels.formula.api as smf

    d = pd.read_csv(OUT, dtype={"reply_id": str, "video_id": str}, escapechar="\\", low_memory=False)
    d = d.drop_duplicates("reply_id")
    d["disagree"] = d["stance_to_parent"] == "disagree"
    for c in ["corrective", "amplifying"]:
        d[c] = d[c].astype(str).str.lower() == "true"
    d["fear"] = (d["llm_label"] == "Fear").astype(int)
    for c in ["disagree", "corrective", "amplifying"]:
        d[f"{c}_i"] = d[c].astype(int)  # patsy treats bool outcomes as categorical
    d["digg_count"] = pd.to_numeric(d["digg_count"], errors="coerce").fillna(0)

    # Group rates, overall and by parent sentiment
    tests = []
    for outcome in ["disagree", "corrective", "amplifying"]:
        for ps in ["all", "positive", "neutral", "negative"]:
            sub = d if ps == "all" else d[d["parent_sentiment"] == ps]
            f, n = sub[sub["fear"] == 1][outcome], sub[sub["fear"] == 0][outcome]
            _, p = proportions_ztest([f.sum(), n.sum()], [len(f), len(n)])
            tests.append(dict(outcome=outcome, parent=ps, fear=f.mean(), nonfear=n.mean(),
                              h=cohen_h(f.mean(), n.mean()), p=p, n_f=len(f), n_n=len(n)))
    t = pd.DataFrame(tests)
    t["p_holm"] = multipletests(t["p"], method="holm")[1]

    # Video-clustered logistic regression
    groups = pd.factorize(d["video_id"])[0]
    reg = {}
    for outcome in ["corrective", "amplifying", "disagree"]:
        res = smf.glm(f"{outcome}_i ~ fear * C(parent_sentiment, Treatment('neutral'))", d,
                      family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": groups})
        reg[outcome] = res

    # Traction: likes on corrective vs. non-corrective replies within each group
    traction = []
    for g in ["Fear", "Non-Fear"]:
        sub = d[d["llm_label"] == g]
        a, b = sub[sub["corrective"]]["digg_count"], sub[~sub["corrective"]]["digg_count"]
        delta, p = cliffs_delta(a, b) if len(a) > 0 else (np.nan, np.nan)
        traction.append(dict(group=g, n_corr=len(a), med_corr=a.median(), mean_corr=a.mean(),
                             n_non=len(b), med_non=b.median(), mean_non=b.mean(), delta=delta, p=p))
    tr = pd.DataFrame(traction)
    # Corrective-reply likes: Fear vs. Non-Fear
    cf = d[(d["llm_label"] == "Fear") & d["corrective"]]["digg_count"]
    cn = d[(d["llm_label"] == "Non-Fear") & d["corrective"]]["digg_count"]
    delta_cc, p_cc = cliffs_delta(cf, cn)

    L = ["# N2: Reply Stance and Counter-Speech (Gemini-labeled sample)", "",
         f"Sample: {len(d):,} English replies ({(d.fear == 1).sum():,} Fear-video, "
         f"{(d.fear == 0).sum():,} Non-Fear-video), stratified 500 per parent RoBERTa sentiment "
         f"per group (seed {SEED}). Labels: `{MODEL}`, temperature 0.1, 20 replies per request, thinking level low, "
         "codebook in `scripts/reply_stance_gemini.py`.", "",
         "Because the sample is stratified by parent sentiment, the `all` rows weight "
         "positive/neutral/negative parents equally; they are not corpus prevalence estimates.", "",
         "> **Validation pending:** these are zero-shot LLM labels. Jun should spot-check about "
         "100 labels (stratified by group and label) before any number goes into the paper.", "",
         "## 1. Rates by group (two-proportion z-test, Cohen's h, Holm-adjusted)", "",
         "| Outcome | Parent sentiment | Fear | Non-Fear | h | p (Holm) |",
         "|---|---|---:|---:|---:|---:|"]
    for r in t.itertuples():
        L.append(f"| {r.outcome} | {r.parent} | {r.fear:.1%} | {r.nonfear:.1%} | {r.h:+.3f} | {r.p_holm:.2g} |")

    L += ["", "## 2. Video-clustered logistic regression", "",
          "`outcome ~ fear * parent_sentiment` (reference: neutral parent), Binomial GLM, SEs "
          "clustered by video. Coefficients are log-odds.", ""]
    for outcome, res in reg.items():
        L += [f"**{outcome}**", "", "| Term | Coef | SE | p |", "|---|---:|---:|---:|"]
        for name in res.params.index:
            L.append(f"| `{name}` | {res.params[name]:+.3f} | {res.bse[name]:.3f} | {res.pvalues[name]:.2g} |")
        L.append("")

    L += ["## 3. Do corrective replies get traction? (reply likes)", "",
          "Cliff's delta > 0 means corrective replies get more likes than non-corrective "
          "replies in the same group (Mann-Whitney U).", "",
          "| Group | Corrective n | Median likes | Mean likes | Non-corrective n | Median likes | Mean likes | Cliff's δ | p |",
          "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for r in tr.itertuples():
        L.append(f"| {r.group} | {r.n_corr} | {r.med_corr:.0f} | {r.mean_corr:.1f} | {r.n_non} | "
                 f"{r.med_non:.0f} | {r.mean_non:.1f} | {r.delta:+.3f} | {r.p:.2g} |")
    L += ["", f"Corrective replies, Fear vs. Non-Fear threads: Cliff's δ = {delta_cc:+.3f}, p = {p_cc:.2g} "
          f"(n = {len(cf)} vs {len(cn)}).", ""]

    L += ["## 4. Example labels (for eyeballing)", "",
          "| Group | Parent | Reply | Stance | Corr. | Ampl. |", "|---|---|---|---|---|---|"]
    ex = pd.concat([d[d["llm_label"] == g].sample(5, random_state=1) for g in ["Fear", "Non-Fear"]])
    clean = lambda s: str(s).replace("|", "/").replace("\n", " ")[:140]
    for r in ex.itertuples():
        L.append(f"| {r.llm_label} | {clean(r.parent_text)} | {clean(r.text)} | {r.stance_to_parent} | "
                 f"{r.corrective} | {r.amplifying} |")
    L += ["", "## Caveats", "",
          "- Zero-shot LLM labels without human validation yet; `corrective` and `amplifying` are "
          "subjective constructs.",
          "- Video labels are themselves LLM-assigned (Fear precision 0.72 vs. human consensus).",
          "- Reply likes are a weak traction proxy: they depend on reply age and parent visibility.",
          "- Stratified sample; `all` rates are not corpus prevalence.", ""]
    REPORT.write_text("\n".join(L))
    print("\n".join(L[:60]))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--label", action="store_true")
    ap.add_argument("--analyze", action="store_true")
    a = ap.parse_args()
    if a.pilot:
        pilot()
    if a.label:
        label()
    if a.analyze:
        analyze()
