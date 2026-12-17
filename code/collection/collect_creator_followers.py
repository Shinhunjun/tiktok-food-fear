"""Collect follower counts for a random creator subsample (WWW 2027 rebuttal, jahm W1).

The Research API video endpoint does not return follower counts, so
author_follower_count is all zeros in videos_master.csv. This script samples
creators (half with at least one Fear video, half Non-Fear only), queries
/v2/research/user/info/ once per creator, and appends results to a CSV.
It is resumable and stops before the 1,000 requests/day quota.

Usage:
  python scripts/collect_creator_followers.py --test       # token + 1 creator
  python scripts/collect_creator_followers.py --max 990    # one day's batch
"""

import argparse
import os
import sys
import time
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from tiktok_research_api import TokenManager  # noqa: E402

OUT_DIR = ROOT / "data" / "creator_followers"
SAMPLE_PATH = OUT_DIR / "sample_creators.csv"
OUT_PATH = OUT_DIR / "creator_followers.csv"
N_PER_GROUP = 2000
SEED = 42
FIELDS = "display_name,is_verified,follower_count,following_count,video_count,likes_count"
URL = f"https://open.tiktokapis.com/v2/research/user/info/?fields={FIELDS}"


def build_sample() -> pd.DataFrame:
    if SAMPLE_PATH.exists():
        return pd.read_csv(SAMPLE_PATH)
    v = pd.read_csv(ROOT / "data/master/videos_master.csv",
                    usecols=["author_unique_id", "llm_label"], low_memory=False)
    v = v[v.llm_label.isin(["Fear", "Non-Fear"])]
    has_fear = v.groupby("author_unique_id").llm_label.apply(lambda s: (s == "Fear").any())
    fear = has_fear[has_fear].index.to_series().sample(N_PER_GROUP, random_state=SEED)
    nonfear = has_fear[~has_fear].index.to_series().sample(N_PER_GROUP, random_state=SEED)
    # Interleave so every daily batch is balanced between the two groups.
    rows = []
    for f, n in zip(fear, nonfear):
        rows += [(f, "has_fear"), (n, "nonfear_only")]
    df = pd.DataFrame(rows, columns=["author_unique_id", "creator_group"])
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(SAMPLE_PATH, index=False)
    return df


def query_user(token: str, username: str) -> tuple[str, dict]:
    resp = requests.post(URL, headers={"authorization": f"bearer {token}",
                                       "Content-Type": "application/json"},
                         json={"username": username}, timeout=30)
    try:
        body = resp.json()
    except ValueError:
        body = {}
    code = (body.get("error") or {}).get("code", "")
    if resp.status_code == 429 and "daily_quota" in code:
        return "quota", {}
    if resp.status_code == 200 and code in ("", "ok"):
        return "ok", body.get("data", {})
    return f"{resp.status_code}:{code}", {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=990)
    ap.add_argument("--test", action="store_true")
    args = ap.parse_args()

    load_dotenv(ROOT / ".env")
    tm = TokenManager(os.environ["TIKTOK_CLIENT_KEY"], os.environ["TIKTOK_CLIENT_SECRET"])
    sample = build_sample()
    done = set(pd.read_csv(OUT_PATH).author_unique_id) if OUT_PATH.exists() else set()
    todo = sample[~sample.author_unique_id.isin(done)]
    limit = 1 if args.test else args.max
    print(f"sample={len(sample)} done={len(done)} todo={len(todo)} this_run={min(limit, len(todo))}")

    n = 0
    for row in todo.itertuples():
        if n >= limit:
            break
        status, data = query_user(tm.get_token(), row.author_unique_id)
        if status == "quota":
            print("daily quota reached; stopping")
            break
        rec = {"author_unique_id": row.author_unique_id, "creator_group": row.creator_group,
               "status": status, **{k: data.get(k) for k in FIELDS.split(",")},
               "collected_at": pd.Timestamp.utcnow().isoformat()}
        pd.DataFrame([rec]).to_csv(OUT_PATH, mode="a", header=not OUT_PATH.exists(), index=False)
        n += 1
        if args.test or n % 50 == 0:
            print(f"{n} requests; last={row.author_unique_id} status={status} "
                  f"followers={data.get('follower_count')}")
        time.sleep(0.5)
    print(f"finished: {n} requests this run")


if __name__ == "__main__":
    main()
