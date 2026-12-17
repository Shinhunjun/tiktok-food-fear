"""LLM sentiment as a check on RoBERTa (WWW 2027 rebuttal: jahm Q, R3pq W3).

Uses the paper's model (gemini-3-flash-preview, temperature 0.1, via the same
Vertex client as reply_stance_gemini.py).

  --step validate : label the human-validated comments; agreement vs human for Gemini and RoBERTa
  --step sample   : label a stratified comment sample (2,000 Fear + 2,000 Non-Fear); negativity gap
  --step pairs    : label the 3,000 stance-sample replies WITH parent context; reply transitions
Outputs: data/llm_sentiment/*.csv, results/rebuttal_llm_sentiment.md (appended per step)
"""

import argparse
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
from sklearn.metrics import accuracy_score, cohen_kappa_score, f1_score


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "data" / "llm_sentiment"
REPORT = ROOT / "results" / "rebuttal_llm_sentiment.md"
MODEL = "gemini-3-flash-preview"
LABELS = ["positive", "neutral", "negative"]

PROMPT = """You label the sentiment of TikTok comments posted under food and nutrition videos.
For each item, return the sentiment the COMMENT expresses: "positive", "neutral", or "negative".
{context_rule}
Return a JSON list of objects: {{"id": <id>, "sentiment": "positive"|"neutral"|"negative"}}, one per item.
ITEMS:
"""
NO_CTX = "Judge the comment text alone."
CTX = ("A REPLY is shown with the PARENT comment it answers. Judge the sentiment the REPLY expresses, "
       "using the parent only to interpret it (e.g. 'Exactly!!' agreeing with an angry parent is negative).")


def client():
    from google import genai
    from google.genai import types
    return genai.Client(vertexai=True, project="YOUR_GCP_PROJECT", location="global",
                        http_options=types.HttpOptions(timeout=120_000))


def label(items, ctx, batch=25, workers=8):
    from google.genai import types
    cl = client()
    chunks = [items[i:i + batch] for i in range(0, len(items), batch)]

    def run(chunk):
        prompt = PROMPT.format(context_rule=CTX if ctx else NO_CTX) + json.dumps(chunk, ensure_ascii=False)
        for attempt in range(6):
            try:
                r = cl.models.generate_content(
                    model=MODEL, contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.1, response_mime_type="application/json",
                        thinking_config=types.ThinkingConfig(thinking_level="low")))
                got = {str(o["id"]): str(o["sentiment"]).lower() for o in json.loads(r.text)}
                if set(got) >= {c["id"] for c in chunk}:
                    return got
                raise ValueError("missing ids")
            except Exception as e:
                if "403" in str(e) or "401" in str(e):
                    raise
                print(f"  retry {attempt}: {repr(e)[:150]}", flush=True)
                time.sleep(2 ** attempt * 3)
        print(f"  GAVE UP on chunk starting {chunk[0]['id']}", flush=True)
        return {}

    res = {}
    with ThreadPoolExecutor(workers) as ex:
        for k, got in enumerate(ex.map(run, chunks), 1):
            res.update(got)
            if k % 10 == 0 or k == len(chunks):
                print(f"  {k}/{len(chunks)} chunks", flush=True)
    return res


def append(lines):
    with open(REPORT, "a") as f:
        f.write("\n".join(lines) + "\n\n")
    print("\n".join(lines))


def agreement(name, pred, human):
    return (f"| {name} | {len(human)} | {accuracy_score(human, pred):.3f} | "
            f"{cohen_kappa_score(human, pred, labels=LABELS):.3f} | "
            f"{f1_score(human, pred, labels=LABELS, average='macro'):.3f} | "
            f"{((pred == 'negative') & (human == 'negative')).sum() / (human == 'negative').sum():.3f} |")


def step_validate():
    sv = ROOT / "data/sentiment_validation"
    h = pd.read_csv(sv / "validation_sheet_annotator1.csv", dtype=str)
    k = pd.read_csv(sv / "validation_key.csv", dtype=str)[["sample_id", "roberta_sentiment"]]
    d = h.merge(k, on="sample_id")
    d["human_sentiment"] = d.human_sentiment.str.strip().str.lower()
    d = d[d.human_sentiment.isin(LABELS)].reset_index(drop=True)
    got = label([{"id": str(i), "COMMENT": str(t)[:500]} for i, t in enumerate(d.text)], ctx=False)
    d["gemini_sentiment"] = [got.get(str(i)) for i in range(len(d))]
    d.to_csv(OUT_DIR / "validation_gemini.csv", index=False)
    d = d[d.gemini_sentiment.isin(LABELS)]
    append(["## Validation against human labels (stratified by RoBERTa label and keyword group)", "",
            "| Model | n | Accuracy | kappa | Macro-F1 | Negative recall |", "|---|---:|---:|---:|---:|---:|",
            agreement("RoBERTa (paper)", d.roberta_sentiment, d.human_sentiment),
            agreement(f"{MODEL}", d.gemini_sentiment, d.human_sentiment), "",
            "Gemini vs RoBERTa agreement: "
            f"{accuracy_score(d.roberta_sentiment, d.gemini_sentiment):.3f} "
            f"(kappa {cohen_kappa_score(d.roberta_sentiment, d.gemini_sentiment, labels=LABELS):.3f})."])


def step_sample(n=2000, seed=42):
    c = pd.read_csv(ROOT / "data/master/comments_master.csv", dtype={"comment_id": str, "video_id": str},
                    usecols=["comment_id", "video_id", "llm_label", "text", "roberta_sentiment",
                             "comment_language"], low_memory=False)
    c = c[c.llm_label.isin(["Fear", "Non-Fear"]) & (c.comment_language == "en") & c.text.notna()]
    s = pd.concat([c[c.llm_label == g].sample(n, random_state=seed) for g in ["Fear", "Non-Fear"]])
    s = s.reset_index(drop=True)
    got = label([{"id": str(i), "COMMENT": str(t)[:500]} for i, t in enumerate(s.text)], ctx=False)
    s["gemini_sentiment"] = [got.get(str(i)) for i in range(len(s))]
    s.to_csv(OUT_DIR / "comment_sample_gemini.csv", index=False)
    s = s[s.gemini_sentiment.isin(LABELS)]
    neg = s.assign(g=s.gemini_sentiment == "negative", r=s.roberta_sentiment == "negative").groupby("llm_label")[["g", "r"]].mean()
    append(["## Negativity gap on a random comment sample (English, 2,000 per group)", "",
            "| Group | Gemini negative | RoBERTa negative (same comments) |", "|---|---:|---:|",
            *[f"| {g} | {r.g:.1%} | {r.r:.1%} |" for g, r in neg.iterrows()],
            f"| Gap (Fear - Non-Fear) | {neg.g['Fear'] - neg.g['Non-Fear']:+.1%} | "
            f"{neg.r['Fear'] - neg.r['Non-Fear']:+.1%} |"])


def step_pairs():
    s = pd.read_csv(ROOT / "data/master/reply_stance_sample.csv", dtype={"reply_id": str})
    items = [{"id": str(i), "PARENT": str(p)[:500], "REPLY": str(t)[:500]}
             for i, (p, t) in enumerate(zip(s.parent_text, s.text))]
    got = label(items, ctx=True)
    s["gemini_reply_sentiment"] = [got.get(str(i)) for i in range(len(s))]
    s.to_csv(OUT_DIR / "reply_pairs_gemini.csv", index=False)
    s = s[s.gemini_reply_sentiment.isin(LABELS)]
    lines = ["## Reply transitions with parent context (stance sample, n=3,000; parent sentiment from RoBERTa)", "",
             "| Parent -> reply | Fear (Gemini w/ context) | Non-Fear (Gemini w/ context) | Fear (RoBERTa) | Non-Fear (RoBERTa) |",
             "|---|---:|---:|---:|---:|"]
    for ps, rs in [("negative", "negative"), ("negative", "positive"), ("positive", "positive"), ("positive", "negative")]:
        cells = []
        for col in ["gemini_reply_sentiment", "roberta_sentiment"]:
            for g in ["Fear", "Non-Fear"]:
                d = s[(s.parent_sentiment == ps) & (s.llm_label == g)]
                cells.append(f"{(d[col] == rs).mean():.1%}")
        lines.append(f"| {ps} -> {rs} | {cells[0]} | {cells[1]} | {cells[2]} | {cells[3]} |")
    append(lines)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", choices=["validate", "sample", "pairs"], required=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    {"validate": step_validate, "sample": step_sample, "pairs": step_pairs}[ap.parse_args().step]()
