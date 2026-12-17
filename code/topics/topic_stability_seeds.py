"""
N4: BERTopic seed stability for the RQ3 topic categories.

Re-fits the master BERTopic pipeline (same hyperparameters as
topic_model_master_bertopic.py) under several fixed UMAP random seeds and checks
whether the paper's manually audited Fear-overrepresented categories
(topic_category_summary_master.py) are re-discovered in every seed.

Corpora:
  transcripts  76,713 transcripts (same doc set as the master run), min_topic_size 30
  comments     100K stratified sample (same sample as the sample100k run),
               min_topic_size 50. Category documents come from the full-corpus
               comment run and are intersected with the sample.

Steps:
  python scripts/topic_stability_seeds.py fit --corpus transcripts --seed 0
  python scripts/topic_stability_seeds.py analyze

Stability metrics:
  1. Pairwise ARI / NMI of document assignments across seeds (and vs. the
     original unseeded run), on documents that are non-outliers in both runs.
  2. Per category: best-matching topic in each seed by document overlap with the
     category's original documents -> coverage, fear share, lift vs. baseline.
  3. Share of category documents that land in Fear-overrepresented topics
     (fear share > baseline, and >= 2x baseline) in each seed.

Outputs:
  data/topic_stability/{corpus}_seed{seed}_doc_topics.csv   (per-seed assignments)
  data/topic_stability/comments_sample100k_embeddings.npy   (embedding cache)
  results/topic_stability_seeds.md
"""

from __future__ import annotations

import argparse
import itertools
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from topic_category_summary_master import CATEGORY_MAP  # noqa: E402
from topic_model_master_bertopic import load_docs, stratified_sample  # noqa: E402

TABLES = ROOT / "results" / "tables"
OUT_DIR = ROOT / "data" / "topic_stability"
SEEDS = [0, 1, 2, 3, 4]
MIN_TOPIC_SIZE = {"transcripts": 30, "comments": 50}
ID_COL = {"transcripts": "video_id", "comments": "comment_id"}
ORIG_DOCS = {  # original runs whose topic IDs define the paper categories
    "transcripts": TABLES / "transcripts_bertopic_master_doc_topics.csv",
    "comments": TABLES / "comments_bertopic_master_doc_topics.csv",
}
ORIG_SAME_SET = {  # original unseeded run on the identical doc set (for ARI)
    "transcripts": TABLES / "transcripts_bertopic_master_doc_topics.csv",
    "comments": TABLES / "comments_bertopic_master_sample100k_doc_topics.csv",
}
PAPER_CATEGORIES = {
    "GMO / bioengineered / industrial ingredients",
    "Toxicity and food-safety risk",
    "Institutional distrust",
    "Seed oils and industrial fats",
    "Hormone-risk food lists",
    "Zoonotic disease and outbreak risk",
}


def load_corpus(corpus: str) -> tuple[pd.DataFrame, np.ndarray]:
    df = load_docs(corpus)
    if corpus == "comments":
        df = stratified_sample(df, 100_000)
    df = df.reset_index(drop=True)
    ids = df[ID_COL[corpus]].tolist()

    if corpus == "transcripts":
        cache_ids = pd.read_csv(TABLES / "_transcript_embed_ids.csv", dtype=str)["video_id"]
        pos = pd.Series(np.arange(len(cache_ids)), index=cache_ids.values)
        emb = np.load(TABLES / "_transcript_embeddings.npy")[pos.loc[ids].to_numpy()]
        return df, emb

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    emb_path = OUT_DIR / "comments_sample100k_embeddings.npy"
    ids_path = OUT_DIR / "comments_sample100k_ids.csv"
    if emb_path.exists() and ids_path.exists():
        if pd.read_csv(ids_path, dtype=str)["comment_id"].tolist() == ids:
            return df, np.load(emb_path)
    import torch
    from sentence_transformers import SentenceTransformer

    device = "mps" if torch.backends.mps.is_available() else "cpu"
    embedder = SentenceTransformer("all-MiniLM-L6-v2", device=device)
    emb = embedder.encode(df["text"].tolist(), batch_size=256, show_progress_bar=True,
                          convert_to_numpy=True)
    np.save(emb_path, emb)
    pd.DataFrame({"comment_id": ids}).to_csv(ids_path, index=False)
    return df, emb


def fit(corpus: str, seed: int, variant: str = "auto") -> None:
    from bertopic import BERTopic
    from sklearn.feature_extraction.text import CountVectorizer
    from umap import UMAP

    df, emb = load_corpus(corpus)
    t0 = time.time()
    vectorizer = CountVectorizer(
        stop_words="english", min_df=10, max_df=0.95, ngram_range=(1, 2),
        token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z]{2,}\b",
    )
    # BERTopic's default UMAP settings, with a fixed random_state
    umap_model = UMAP(n_neighbors=15, n_components=5, min_dist=0.0,
                      metric="cosine", low_memory=False, random_state=seed)
    model = BERTopic(
        vectorizer_model=vectorizer, umap_model=umap_model,
        nr_topics="auto" if variant == "auto" else None,
        min_topic_size=MIN_TOPIC_SIZE[corpus], verbose=False,
    )
    topics, _ = model.fit_transform(df["text"].tolist(), emb)
    df["topic"] = topics
    reps = {t: ", ".join(w for w, _ in model.get_topic(t)[:6]) for t in set(topics) if t != -1}
    df["representation"] = df["topic"].map(reps).fillna("(outlier)")
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df[[ID_COL[corpus], "llm_label", "topic", "representation"]].to_csv(
        OUT_DIR / f"{corpus}_{variant}_seed{seed}_doc_topics.csv", index=False, escapechar="\\", quoting=1)
    n_topics = len(set(topics) - {-1})
    print(f"{corpus} {variant} seed={seed}: {n_topics} topics, outliers {np.mean(np.array(topics) == -1):.1%}, "
          f"{(time.time() - t0) / 60:.1f} min")


def pairwise_agreement(runs: dict[str, pd.Series]) -> pd.DataFrame:
    from sklearn.metrics import adjusted_rand_score, normalized_mutual_info_score

    rows = []
    for a, b in itertools.combinations(runs, 2):
        x, y = runs[a], runs[b]
        mask = (x != -1) & (y != -1)
        rows.append({"run_a": a, "run_b": b, "n_docs": int(mask.sum()),
                     "ari": adjusted_rand_score(x[mask], y[mask]),
                     "nmi": normalized_mutual_info_score(x[mask], y[mask])})
    return pd.DataFrame(rows)


def topic_fear_table(d: pd.DataFrame) -> pd.DataFrame:
    s = d[d["topic"] != -1].groupby("topic").agg(
        size=("is_fear", "size"), fear_pct=("is_fear", "mean"), rep=("representation", "first"))
    s["fear_pct"] *= 100
    return s


def analyze_corpus(corpus: str, variant: str) -> dict:
    idc = ID_COL[corpus]
    seeds = {}
    for s in SEEDS:
        p = OUT_DIR / f"{corpus}_{variant}_seed{s}_doc_topics.csv"
        if p.exists():
            seeds[s] = pd.read_csv(p, dtype={idc: str})
    base = seeds[next(iter(seeds))][[idc, "llm_label"]].copy()
    base["is_fear"] = (base["llm_label"] == "Fear").astype(float)
    baseline = base["is_fear"].mean() * 100

    # 1. agreement
    same = pd.read_csv(ORIG_SAME_SET[corpus], dtype={idc: str}).set_index(idc)["topic"]
    runs = {"orig": same.reindex(base[idc]).reset_index(drop=True)}
    runs.update({f"seed{s}": d["topic"] for s, d in seeds.items()})
    agree = pairwise_agreement(runs)
    n_topics = {s: d.loc[d["topic"] != -1, "topic"].nunique() for s, d in seeds.items()}
    outliers = {s: (d["topic"] == -1).mean() * 100 for s, d in seeds.items()}

    # category document sets from the original (paper) run
    orig = pd.read_csv(ORIG_DOCS[corpus], dtype={idc: str}, usecols=[idc, "topic"])
    orig = orig[orig[idc].isin(set(base[idc]))]
    cmap = pd.DataFrame(CATEGORY_MAP, columns=["mode", "topic", "direction", "category", "note"])
    cmap = cmap[cmap["mode"] == corpus]

    cat_rows, top_rows = [], []
    for s, d in seeds.items():
        d = d.copy()
        d["is_fear"] = (d["llm_label"] == "Fear").astype(float)
        ft = topic_fear_table(d)
        topic_of = d.set_index(idc)["topic"]
        for (direction, cat), g in cmap.groupby(["direction", "category"], sort=False):
            docs = orig.loc[orig["topic"].isin(g["topic"]), idc]
            assigned = topic_of.reindex(docs)
            non_out = assigned[assigned != -1]
            if len(non_out) == 0:
                continue
            counts = non_out.value_counts()
            best = counts.index[0]
            in_fear_topics = non_out.map(ft["fear_pct"]) > baseline
            in_2x = non_out.map(ft["fear_pct"]) >= 2 * baseline
            cat_rows.append({
                "seed": s, "direction": direction, "category": cat, "n_cat_docs": len(docs),
                "outlier_pct": (assigned == -1).mean() * 100,
                "best_topic": best, "best_rep": ft.loc[best, "rep"],
                "coverage_pct": counts.iloc[0] / len(docs) * 100,
                "best_size": int(ft.loc[best, "size"]),
                "best_fear_pct": ft.loc[best, "fear_pct"],
                "best_lift_pp": ft.loc[best, "fear_pct"] - baseline,
                "in_fear_topics_pct": in_fear_topics.mean() * 100,
                "in_2x_topics_pct": in_2x.mean() * 100,
            })
        big = ft[ft["size"] >= MIN_TOPIC_SIZE[corpus]].sort_values("fear_pct", ascending=False).head(8)
        for t, r in big.iterrows():
            top_rows.append({"seed": s, "topic": t, "size": int(r["size"]),
                             "fear_pct": r["fear_pct"], "rep": r["rep"]})
    return dict(baseline=baseline, n_docs=len(base), agree=agree, n_topics=n_topics,
                outliers=outliers, cats=pd.DataFrame(cat_rows), top=pd.DataFrame(top_rows))


def fmt_ms(x: pd.Series, digits: int = 1) -> str:
    return f"{x.mean():.{digits}f} ± {x.std(ddof=1):.{digits}f}" if len(x) > 1 else f"{x.mean():.{digits}f}"


def analyze() -> None:
    lines = [
        "# N4: BERTopic Seed Stability for RQ3 Topic Categories",
        f"**Date**: {pd.Timestamp.now().strftime('%Y-%m-%d')}",
        "",
        "The master BERTopic pipeline (all-MiniLM-L6-v2, numeric-filtered CountVectorizer, "
        "`nr_topics=\"auto\"`, default UMAP/HDBSCAN settings) is re-fit with fixed UMAP seeds. "
        "The original runs had no fixed seed. Each paper category is defined by its documents in the "
        "original run; in each seed we locate those documents and ask whether they again fall into "
        "Fear-overrepresented topics.",
        "",
        "Metrics: **coverage** = share of the category's documents in the single best-matching seed topic; "
        "**best fear %** = Fear share of that topic; **in Fear-over topics** = share of the category's "
        "non-outlier documents assigned to any topic whose Fear share exceeds the corpus baseline "
        "(**≥2×** = at least twice the baseline). Mean ± SD across seeds.",
        "",
    ]
    summary = {}
    for corpus, variant in itertools.product(["transcripts", "comments"], ["auto", "fine"]):
        r = analyze_corpus(corpus, variant)
        summary[(corpus, variant)] = r
        seeds_used = sorted(r["n_topics"])
        agree = r["agree"]
        ss = agree[agree["run_a"].str.startswith("seed")]
        vo = agree[agree["run_a"] == "orig"]
        title = "Transcripts" if corpus == "transcripts" else "Comments (100K stratified sample)"
        title += (" · `nr_topics=\"auto\"` (original setting)" if variant == "auto"
                  else " · `nr_topics=None` (no auto-merge)")
        lines += [
            f"## {title}",
            "",
            f"- Documents: {r['n_docs']:,}; Fear baseline: {r['baseline']:.1f}%; seeds: {seeds_used}",
            f"- Topics per seed: {fmt_ms(pd.Series(r['n_topics']), 1)} "
            f"(range {min(r['n_topics'].values())}–{max(r['n_topics'].values())}); "
            f"outliers: {fmt_ms(pd.Series(r['outliers']), 1)}%",
            f"- Seed vs. seed (n={len(ss)} pairs): ARI {fmt_ms(ss['ari'], 3)}, NMI {fmt_ms(ss['nmi'], 3)}",
            f"- Seed vs. original unseeded run (n={len(vo)}): ARI {fmt_ms(vo['ari'], 3)}, NMI {fmt_ms(vo['nmi'], 3)}",
        ]
        if corpus == "comments":
            lines.append("- Category documents come from the full-corpus (649K) comment run, intersected "
                         "with this sample, so categories are smaller here and the 100K model is coarser.")
        lines += [
            "",
            "| Direction | Category | Cat. docs | Coverage % | Best fear % | Best lift (pp) | In Fear-over topics % | In ≥2× topics % | Lift > 0 in all seeds |",
            "|---|---|---:|---:|---:|---:|---:|---:|:---:|",
        ]
        cats = r["cats"]
        order = cats.groupby(["direction", "category"], sort=False)["best_lift_pp"].mean().reset_index()
        order = order.sort_values(["direction", "best_lift_pp"], ascending=[True, False])
        for _, o in order.iterrows():
            g = cats[(cats["direction"] == o["direction"]) & (cats["category"] == o["category"])]
            name = f"**{o['category']}**" if o["category"] in PAPER_CATEGORIES else o["category"]
            expect_pos = o["direction"] == "Fear-overrepresented"
            holds = (g["best_lift_pp"] > 0).all() if expect_pos else (g["best_lift_pp"] < 0).all()
            lines.append(
                f"| {o['direction'].replace('-overrepresented', '-over')} | {name} | {int(g['n_cat_docs'].iloc[0])} | "
                f"{fmt_ms(g['coverage_pct'])} | {fmt_ms(g['best_fear_pct'])} | {fmt_ms(g['best_lift_pp'])} | "
                f"{fmt_ms(g['in_fear_topics_pct'])} | {fmt_ms(g['in_2x_topics_pct'])} | "
                f"{'yes' if holds else 'NO'} |")
        lines += ["", "Last column: for Non-Fear categories it checks lift < 0 instead.", "",
                  "<details><summary>Best-matching topic per seed (paper categories)</summary>", "",
                  "| Category | Seed | Best topic words | Size | Fear % | Coverage % |",
                  "|---|---:|---|---:|---:|---:|"]
        for _, c in cats[cats["category"].isin(PAPER_CATEGORIES)].sort_values(["category", "seed"]).iterrows():
            lines.append(f"| {c['category']} | {c['seed']} | {c['best_rep']} | {c['best_size']} | "
                         f"{c['best_fear_pct']:.1f} | {c['coverage_pct']:.1f} |")
        lines += ["", "</details>", "",
                  "<details><summary>Top-8 most Fear-dense topics per seed (size ≥ min_topic_size)</summary>", "",
                  "| Seed | Topic | Size | Fear % | Words |", "|---:|---:|---:|---:|---|"]
        for _, t in r["top"].iterrows():
            lines.append(f"| {t['seed']} | {t['topic']} | {t['size']} | {t['fear_pct']:.1f} | {t['rep']} |")
        lines += ["", "</details>", ""]
        cats.to_csv(OUT_DIR / f"{corpus}_{variant}_category_stability.csv", index=False)
        agree.to_csv(OUT_DIR / f"{corpus}_{variant}_agreement.csv", index=False)

    # verdict on the headline claim
    lines += ["## Verdict (paper categories)", ""]
    for variant in ["auto", "fine"]:
        paper = pd.concat([summary[(c, variant)]["cats"].assign(corpus=c) for c in ["transcripts", "comments"]])
        paper = paper[paper["category"].isin(PAPER_CATEGORIES)]
        ok = paper.groupby(["corpus", "category"])["best_lift_pp"].apply(lambda x: (x > 0).all())
        lines.append(f"- `{variant}`: positive best-match lift in every seed for {int(ok.sum())}/{len(ok)} "
                     f"categories" + (f" (fail: {', '.join(c for (_, c), v in ok.items() if not v)})" if not ok.all() else ""))
        unrec = paper.groupby("category")["outlier_pct"].apply(lambda x: (x > 80).sum())
        for cat, n in unrec[unrec > 0].items():
            lines.append(f"  - caveat: *{cat}* is >80% HDBSCAN outliers in {n}/{paper['seed'].nunique()} seeds, "
                         f"so its lift in those seeds rests on a handful of documents (not recovered as a topic)")
    lines += [
        "",
        "Notes: ARI vs. the original run is near zero for `fine` because it has ~6x more topics than the "
        "original `auto` model, not because it disagrees; seed-vs-seed ARI is the stability measure. "
        "Under `auto`, the comment model merges 36-48K comments (40-80% of non-outliers) into one generic "
        "catch-all topic whose Fear share sits at the baseline; the original unseeded 100K run shows the "
        "same catch-all, so categories that fail under `auto` are absorbed at this resolution rather than "
        "re-assigned to Non-Fear topics. Comment categories were defined on the full 649K-comment run, "
        "which has finer resolution than any 100K fit.",
        "",
        "---",
        f"*Generated {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')} by `scripts/topic_stability_seeds.py`*",
    ]
    (ROOT / "results" / "topic_stability_seeds.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("wrote results/topic_stability_seeds.md")


def main() -> None:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fit")
    f.add_argument("--corpus", choices=["transcripts", "comments"], required=True)
    f.add_argument("--seed", type=int, required=True)
    f.add_argument("--variant", choices=["auto", "fine"], default="auto")
    sub.add_parser("embed")
    sub.add_parser("analyze")
    args = ap.parse_args()
    if args.cmd == "fit":
        fit(args.corpus, args.seed, args.variant)
    elif args.cmd == "embed":
        load_corpus("comments")
    else:
        analyze()


if __name__ == "__main__":
    main()
