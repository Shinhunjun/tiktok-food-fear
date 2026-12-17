# Everyday Food-Fear on TikTok — Code & Materials

Anonymized code and supporting materials for a study of everyday food-fear
("fear-mongering") content on TikTok: how it is identified, how it spreads and
persists, what topics it raises, and how audiences respond in the comments.

This repository is provided for **anonymous peer review**. It contains the
analysis code, the codebook and annotation guides, the full query list, and the
aggregate result tables. It does **not** contain raw TikTok videos, comments, or
any user-level data (see *Data availability* below).

---

## Repository structure

```
QUERIES.md                 All 146 search queries (97 fear + 49 control)
requirements.txt           Python dependencies

docs/
  CODEBOOK.md              Fear-mongering coding scheme (textual + visual indicators)
  ANNOTATION_GUIDE.md      Human annotation protocol (video labels)
  VIDEO_ANNOTATION_GUIDE.md
  TEXT_ANNOTATION_GUIDE.md
  SENTIMENT_VALIDATION_GUIDE.md

code/
  collection/              TikTok Research API client, comment & follower collection
  classification/          Multimodal LLM fear/non-fear labeling + human validation
  sentiment/               RoBERTa comment/reply sentiment & emotion; LLM sentiment check
  topics/                  BERTopic topic modeling + category summaries + seed stability
  reply_interaction/       Reply direction / stance / contagion / temporal cascade
  analysis/                Controlled regressions, robustness, spread, t50, hooks
  figures/                 Plot scripts for the paper figures

results/
  *.md                     Aggregate result summaries
  tables/*.csv             Aggregate result tables
```

## Data availability

Raw data are not redistributed here. Videos and comments were collected through
the **TikTok Research API** and, for the multimodal classifier, video files were
retrieved for creators who permitted downloads. Because the data include
user-generated content and user identifiers, we do not release them in this
repository. The code documents every processing step, and `QUERIES.md` lists the
exact queries used so that the collection can be reproduced with API access.

Scripts expect derived tables under a local `data/` directory (e.g.
`data/master/videos_master.csv`); these are produced by the collection and
preprocessing steps and are not included.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

Credentials are read from environment variables (never hard-coded):

| Variable | Used by |
|---|---|
| `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET` | TikTok Research API collection |
| `YOUR_GCP_PROJECT` (set in the script config) | Gemini / Vertex AI classification & sentiment |

Set `YOUR_GCP_PROJECT` and `YOUR_GCS_BUCKET` placeholders in the relevant scripts
to your own Google Cloud project and bucket before running the LLM steps.

## Reproducing the pipeline

1. **Collect** — `code/collection/` (video metadata, comments, follower counts).
2. **Classify** — `code/classification/` (multimodal fear/non-fear labels; validate against human labels).
3. **Sentiment & emotion** — `code/sentiment/` (RoBERTa; optional LLM cross-check).
4. **Topics** — `code/topics/` (BERTopic on comments and transcripts; seed-stability check).
5. **Reply interaction** — `code/reply_interaction/` (reply direction, stance, contagion).
6. **Main analysis** — `code/analysis/` (controlled regressions, robustness, spread, persistence).
7. **Figures** — `code/figures/`.

Queries are used only for retrieval; every sampled video is labeled by its
content, and all regressions include keyword-group fixed effects.
