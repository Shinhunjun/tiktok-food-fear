"""Re-cluster comment topics at finer granularity (mirrors recluster_transcripts_bertopic.py).

The master comment model used nr_topics="auto", which merges a large share of
comments into one generic catch-all topic and makes some fear categories
seed-dependent (see results/topic_stability_seeds.md). Here auto-merging is
disabled and HDBSCAN outliers are reassigned to their nearest topic, matching
the transcript method behind Fig 4.

Corpus: the full English comment corpus with the same filtering as
topic_model_master_bertopic.py (load_docs("comments")).

Run:
    python scripts/recluster_comments_bertopic.py

Outputs:
    data/topic_refined/comments_embeddings.npy, comments_embed_ids.csv  (cache)
    data/topic_refined/comments_bertopic_refined_doc_topics.csv          (>5MB, kept out of results/)
    results/tables/comments_bertopic_refined_topic_stats.csv
    data/topic_refined/comments_refined_audit_samples.csv  (docs for manual labeling)
"""
import argparse
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from bertopic import BERTopic
from sklearn.feature_extraction.text import CountVectorizer
from umap import UMAP

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from topic_model_master_bertopic import load_docs  # noqa: E402

TABLES = ROOT / "results" / "tables"
OUT = ROOT / "data" / "topic_refined"
STATS = TABLES / "comments_bertopic_refined_topic_stats.csv"
DOCS = OUT / "comments_bertopic_refined_doc_topics.csv"
SAMPLES = OUT / "comments_refined_audit_samples.csv"
EMB_CACHE = OUT / "comments_embeddings.npy"
IDS_CACHE = OUT / "comments_embed_ids.csv"


def stamp(t0, msg):
    print(f"[{(time.time() - t0) / 60:5.1f} min] {msg}", flush=True)


def embeddings_for(df, t0):
    ids_now = df["comment_id"].tolist()
    if EMB_CACHE.exists() and IDS_CACHE.exists():
        if pd.read_csv(IDS_CACHE, dtype=str)["comment_id"].tolist() == ids_now:
            stamp(t0, "loaded cached embeddings")
            return np.load(EMB_CACHE)
    from sentence_transformers import SentenceTransformer

    embedder = SentenceTransformer("all-MiniLM-L6-v2", device="mps")
    emb = embedder.encode(df["text"].tolist(), batch_size=256, show_progress_bar=False,
                          convert_to_numpy=True)
    np.save(EMB_CACHE, emb)
    pd.DataFrame({"comment_id": ids_now}).to_csv(IDS_CACHE, index=False)
    stamp(t0, f"embedded {len(emb):,} comments")
    return emb


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-topic-size", type=int, default=50)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)

    df = load_docs("comments").reset_index(drop=True)
    years = pd.read_csv(ROOT / "data/master/videos_master.csv", usecols=["video_id", "year"],
                        dtype={"video_id": str}, low_memory=False).drop_duplicates("video_id")
    df = df.merge(years, on="video_id", how="left")
    docs = df["text"].tolist()
    stamp(t0, f"docs: {len(docs):,} (Fear {(df.llm_label == 'Fear').mean():.1%})")
    embeddings = embeddings_for(df, t0)

    vectorizer = CountVectorizer(
        stop_words="english", min_df=10, max_df=0.95, ngram_range=(1, 2),
        token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z]{2,}\b",
    )
    umap_model = UMAP(n_neighbors=15, n_components=5, min_dist=0.0, metric="cosine",
                      low_memory=True, random_state=args.seed)
    model = BERTopic(
        vectorizer_model=vectorizer, umap_model=umap_model,
        min_topic_size=args.min_topic_size, nr_topics=None,
        calculate_probabilities=False, verbose=True,
    )
    topics, _ = model.fit_transform(docs, embeddings)
    n_out = int((pd.Series(topics) == -1).sum())
    stamp(t0, f"topics: {len(set(topics)) - 1} | outliers: {n_out:,} ({n_out / len(topics):.1%})")
    df["topic_hdbscan"] = topics
    topics = model.reduce_outliers(docs, topics, strategy="embeddings", embeddings=embeddings)
    model.update_topics(docs, topics=topics, vectorizer_model=vectorizer)
    df["topic"] = topics
    stamp(t0, f"after reduce_outliers -> outliers: {int((df.topic == -1).sum())}")
    if args.seed != 42:  # stability refit: keep assignments only
        df[["comment_id", "llm_label", "topic", "topic_hdbscan"]].to_csv(
            OUT / f"comments_refined_seed{args.seed}_doc_topics.csv", index=False)
        stamp(t0, f"wrote seed {args.seed} assignments")
        return
    print("top-5 topic sizes (catch-all check):", df.topic.value_counts().head(5).to_dict())

    baseline = (df["llm_label"] == "Fear").mean() * 100
    g = df.groupby("topic")
    stats = pd.DataFrame({
        "count": g.size(),
        "fear": g["llm_label"].apply(lambda s: int((s == "Fear").sum())),
        "n_videos": g["video_id"].nunique(),
        "hdbscan_core_share": g["topic_hdbscan"].apply(lambda s: (s != -1).mean()),
    })
    stats["fear_pct"] = (stats["fear"] / stats["count"] * 100).round(1)
    stats["lift_pp"] = (stats["fear_pct"] - baseline).round(1)
    stats["representation"] = [", ".join(w for w, _ in model.get_topic(t)[:8]) for t in stats.index]
    stats = stats.reset_index().sort_values("count", ascending=False)
    stats.to_csv(STATS, index=False, escapechar="\\", quoting=1)
    df[["comment_id", "video_id", "year", "llm_label", "topic", "topic_hdbscan"]].to_csv(
        DOCS, index=False, escapechar="\\", quoting=1)

    # samples for manual audit: fear-overrepresented topics, core docs preferred
    cand = stats[(stats["fear_pct"] >= 2 * baseline) & (stats["count"] >= 100)]["topic"]
    rows = []
    for t in cand:
        sub = df[df.topic == t]
        core = sub[sub.topic_hdbscan == t]
        pick = (core if len(core) >= 8 else sub).sample(n=min(8, len(sub)), random_state=0)
        rows.append(pick.assign(topic=t)[["topic", "comment_id", "video_id", "llm_label", "text"]])
    pd.concat(rows).to_csv(SAMPLES, index=False, escapechar="\\", quoting=1)
    stamp(t0, f"baseline {baseline:.1f}% | audit candidates: {len(cand)} | wrote {STATS}, {DOCS}")


if __name__ == "__main__":
    main()
