"""
Prompt ablation: does passing the search keyword and keyword group bias the
Fear/Non-Fear classifier?

Re-classifies every human-labeled video (final_label) twice with the production
model and settings: (a) the original prompt, which includes the search keyword and
keyword group, and (b) the same prompt with the "Video Metadata" block removed.
Running both conditions now separates the metadata effect from run-to-run noise.

Output: data/annotations/prompt_ablation_labels.csv (resumable checkpoint)
        results/prompt_keyword_ablation.md
"""

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
from sklearn.metrics import cohen_kappa_score, precision_recall_fscore_support

sys.path.insert(0, str(Path(__file__).parent))
from transcribe_and_classify import CLASSIFICATION_PROMPT, classify_video, get_classify_client  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data/annotations/prompt_ablation_labels.csv"
REPORT = ROOT / "results/prompt_keyword_ablation.md"

i = CLASSIFICATION_PROMPT.index("**Video Metadata:**")
j = CLASSIFICATION_PROMPT.index("**Response Format")
PROMPT_NO_META = (CLASSIFICATION_PROMPT[:i] + CLASSIFICATION_PROMPT[j:]).replace("{{", "{").replace("}}", "}")


def classify(vid, prompt, client):
    """Same model, settings, and parsing as transcribe_and_classify.classify_video, with an explicit prompt."""
    import json
    from google.genai import types
    import transcribe_and_classify as tc
    part = types.Part.from_uri(file_uri=f"gs://{tc.GCS_BUCKET}/{tc.GCS_PREFIX}/{vid}.mp4", mime_type="video/mp4")
    r = client.models.generate_content(model=tc.CLASSIFY_MODEL, contents=[prompt, part],
                                       config=types.GenerateContentConfig(temperature=0.1, max_output_tokens=1024))
    content = r.text.strip()
    if content.startswith("```"):
        content = content.split("```")[1]
        content = content[4:] if content.startswith("json") else content
    res = json.loads(content.strip())
    lab = str(res.get("label", "Non-Fear")).strip().lower()
    return {"label": "Fear" if lab in ["fear", "fm"] else "Non-Fear", "confidence": res.get("confidence")}


def run_one(args):
    vid, kw, grp, cond, client = args
    prompt = CLASSIFICATION_PROMPT.format(keyword=kw, keyword_group=grp) if cond == "with_meta" else PROMPT_NO_META
    for attempt in range(3):
        try:
            r = classify(vid, prompt, client)
            return {"video_id": vid, "condition": cond, **r}
        except Exception as e:
            err = str(e)[:120]
            time.sleep(3 + 3 * attempt)
    return {"video_id": vid, "condition": cond, "label": "error", "confidence": None, "error": err}


def label_all():
    v = pd.read_csv(ROOT / "data/master/videos_master.csv", dtype={"video_id": str},
                    usecols=["video_id", "search_keyword", "group", "final_label"], low_memory=False)
    v = v[v.final_label.isin(["Fear", "Non-Fear"])]
    done = pd.read_csv(OUT, dtype={"video_id": str}) if OUT.exists() else pd.DataFrame(columns=["video_id", "condition"])
    done_keys = set(zip(done.video_id, done.condition))
    client = get_classify_client()
    jobs = [(r.video_id, r.search_keyword, r.group, c, client)
            for r in v.itertuples() for c in ["with_meta", "no_meta"] if (r.video_id, c) not in done_keys]
    print(f"{len(jobs)} classifications to run")
    rows = []
    with ThreadPoolExecutor(10) as ex:
        for k, res in enumerate(ex.map(run_one, jobs), 1):
            rows.append(res)
            if k % 50 == 0:
                pd.concat([done, pd.DataFrame(rows)]).to_csv(OUT, index=False)
                print(k, "/", len(jobs), flush=True)
    pd.concat([done, pd.DataFrame(rows)]).to_csv(OUT, index=False)


def analyze():
    lab = pd.read_csv(OUT, dtype={"video_id": str})
    lab = lab[lab.label.isin(["Fear", "Non-Fear"])]
    v = pd.read_csv(ROOT / "data/master/videos_master.csv", dtype={"video_id": str},
                    usecols=["video_id", "group", "final_label", "llm_label"], low_memory=False)
    w = lab.pivot_table(index="video_id", columns="condition", values="label", aggfunc="first").dropna()
    w = w.join(v.set_index("video_id"))
    L = ["# Prompt Keyword Ablation", "",
         f"Human-labeled videos re-classified under both prompts: n={len(w)}. "
         "with_meta = production prompt (search keyword + keyword group); no_meta = same prompt without the metadata block.", "",
         "| Condition | vs. human: accuracy | kappa | Fear precision | Fear recall | Fear-labeled share |",
         "|---|---:|---:|---:|---:|---:|"]
    for c in ["with_meta", "no_meta"]:
        y, p = w.final_label, w[c]
        pr, rc, _, _ = precision_recall_fscore_support(y, p, labels=["Fear"], zero_division=0)
        L.append(f"| {c} | {(y == p).mean():.3f} | {cohen_kappa_score(y, p):.3f} | {pr[0]:.3f} | {rc[0]:.3f} | {(p == 'Fear').mean():.3f} |")
    agree = (w.with_meta == w.no_meta).mean()
    L += ["", f"Agreement between conditions: {agree:.3f} (kappa {cohen_kappa_score(w.with_meta, w.no_meta):.3f}).", "",
          "## By keyword group (share labeled Fear)", "", "| Group | n | with_meta | no_meta | human |", "|---|---:|---:|---:|---:|"]
    for g, s in w.groupby("group"):
        L.append(f"| {g} | {len(s)} | {(s.with_meta == 'Fear').mean():.3f} | {(s.no_meta == 'Fear').mean():.3f} | {(s.final_label == 'Fear').mean():.3f} |")
    flips = pd.crosstab(w.with_meta, w.no_meta)
    L += ["", "## Label changes (rows with_meta, columns no_meta)", "", flips.to_markdown()]
    REPORT.write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    if "--analyze" not in sys.argv:
        label_all()
    analyze()
