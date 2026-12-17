"""
TikTok Research API data collection script.

Two modes:
  --mode validate    : Collect 2026-01 data for cross-validation with Playwright
  --mode historical  : Collect 2020-01 ~ 2025-12 monthly data (resumable)

Usage:
  python src/tiktok_research_api.py --mode validate
  python src/tiktok_research_api.py --mode historical
  python src/tiktok_research_api.py --mode historical --group control
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

# Force unbuffered output so logs appear immediately when redirected to file
sys.stdout.reconfigure(line_buffering=True)
sys.stderr.reconfigure(line_buffering=True)

import pandas as pd
import requests as http_requests
from dotenv import load_dotenv
from tqdm import tqdm

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
PROGRESS_DIR = PROJECT_ROOT / ".progress"
PROGRESS_DIR.mkdir(exist_ok=True)

FEAR_OUTPUT = DATA_DIR / "tiktok_videos_research_api.csv"
CONTROL_OUTPUT = DATA_DIR / "control_videos_research_api.csv"
KEYWORD_DIR = DATA_DIR / "research_api_data"

# ---------------------------------------------------------------------------
# Keywords (from docs/keywords_and_data_period.md)
# ---------------------------------------------------------------------------
FEAR_KEYWORDS = [
    "artificial ingredients", "aspartame danger", "avoid these foods",
    "banned foods america", "bread toxic", "cancer causing food", "cancer food",
    "canola oil toxic", "carnivore diet warning", "cereal toxic",
    "check your pantry", "contaminated food", "dairy bad", "dangerous food",
    "deadly food", "detox food myth", "disease causing food",
    "doctor says avoid", "doctors never eat", "fake food products",
    "fast food toxic", "food additives", "food chemicals",
    "food destroying health", "food dyes harmful", "food industry exposed",
    "food industry lies", "food industry secrets", "food lies",
    "food making you sick", "food poison", "food recall warning",
    "food safety warning", "food warning signs", "foods aging you",
    "foods banned other countries", "foods causing acne",
    "foods causing bloating", "foods causing brain fog",
    "foods causing fatigue", "foods causing inflammation",
    "foods destroying health", "foods doctors never eat",
    "foods making you fat", "foods making you sick",
    "foods nutritionists avoid", "foods ruining your gut", "foods to avoid",
    "foods you should never eat", "gluten danger", "grocery store lies",
    "gut destroying food", "harmful food", "hidden ingredients",
    "hidden poison kitchen", "hidden toxins food",
    "high fructose corn syrup", "hormone disrupting foods",
    "inflammation food", "keto food danger", "mcdonald's unhealthy",
    "mcdonalds unhealthy", "meat toxic", "milk danger", "msg poison",
    "never buy this food", "never eat this", "nutritionist warns",
    "organic food truth", "packaged food toxic", "pasta unhealthy",
    "pesticides food", "poison food", "preservatives food",
    "processed food danger", "red flags food", "restaurant food unhealthy",
    "scary food facts", "seed oils toxic", "snack food danger",
    "stop eating", "stop eating this now", "sugar poison",
    "supermarket food danger", "this food is killing you",
    "throw away this food", "toxic food", "truth about food",
    "ultra processed food", "unsafe food", "vegan food toxic",
    "vegetable oil danger", "what happens when you eat",
    "what they don't tell you food", "worst foods", "yogurt toxic",
    "your body on processed food",
]

CONTROL_KEYWORDS = [
    "antioxidant foods", "balanced diet", "batch cooking",
    "benefits of vegetables", "brain food benefits", "budget meal prep",
    "calcium rich foods", "clean eating recipes", "cooking for beginners",
    "cooking tips", "easy healthy meals", "energy boosting foods",
    "family meal ideas", "fiber rich foods", "food education",
    "food prep tips", "freezer meal prep", "gut healthy foods",
    "healthy breakfast ideas", "healthy eating tips", "healthy food swaps",
    "healthy kids meals", "healthy lifestyle tips", "healthy lunch ideas",
    "healthy recipes", "healthy snacks", "heart healthy foods",
    "how to eat healthy", "immunity boosting foods", "intuitive eating tips",
    "kitchen tips", "meal planning tips", "meal prep ideas", "mindful eating",
    "nutrition facts", "nutrition for beginners", "nutritional benefits",
    "omega 3 foods", "plant based meals", "portion control tips",
    "protein rich foods", "quick healthy dinner", "simple healthy recipes",
    "superfoods benefits", "sustainable eating", "vitamin rich foods",
    "weeknight dinners", "wellness nutrition", "whole foods recipes",
]

# Research API fields to request
API_FIELDS = (
    "id,video_description,create_time,username,region_code,"
    "view_count,like_count,comment_count,share_count,favorites_count,"
    "video_duration,hashtag_names,voice_to_text,video_tag,is_stem_verified"
)

# ---------------------------------------------------------------------------
# Field mapping: Research API → existing CSV schema
# ---------------------------------------------------------------------------
def map_api_row(row: dict, keyword: str) -> dict:
    """Map a single Research API video record to our CSV schema."""
    hashtags_raw = row.get("hashtag_names") or []
    if isinstance(hashtags_raw, str):
        hashtags_raw = [hashtags_raw]
    hashtags = "|".join(hashtags_raw)

    create_ts = row.get("create_time", 0)
    if isinstance(create_ts, (int, float)) and create_ts > 1_000_000_000:
        create_time_dt = datetime.utcfromtimestamp(create_ts).strftime("%Y-%m-%d %H:%M:%S")
    else:
        create_time_dt = str(create_ts)

    now_str = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S.%f")

    def safe_int(val, default=0):
        try:
            if pd.isna(val):
                return default
        except (TypeError, ValueError):
            pass
        try:
            return int(val)
        except (TypeError, ValueError):
            return default

    play = safe_int(row.get("view_count"))
    digg = safe_int(row.get("like_count"))
    comment = safe_int(row.get("comment_count"))
    share = safe_int(row.get("share_count"))
    collect = safe_int(row.get("favorites_count"))
    dur = safe_int(row.get("video_duration"))

    return {
        "video_id": str(row.get("id", "")),
        "desc": row.get("video_description", ""),
        "create_time": create_ts,
        "author_id": "",
        "author_unique_id": row.get("username", ""),
        "author_nickname": "",
        "author_follower_count": 0,
        "play_count": play,
        "digg_count": digg,
        "comment_count": comment,
        "share_count": share,
        "collect_count": collect,
        "duration": dur,
        "hashtags": hashtags,
        "search_keyword": keyword,
        "collected_at": now_str,
        "create_time_dt": create_time_dt,
        "collected_at_dt": now_str,
        "engagement_score": play + digg + comment + share + collect,
        # Research API exclusive fields
        "region_code": row.get("region_code", ""),
        "voice_to_text": row.get("voice_to_text", ""),
        "video_tag": str(row.get("video_tag", "")),
        "is_stem_verified": row.get("is_stem_verified", ""),
        "source": "research_api",
    }


# ---------------------------------------------------------------------------
# Token management
# ---------------------------------------------------------------------------
class TokenManager:
    """Auto-refreshing token wrapper (tokens expire every 2 hours)."""

    TOKEN_URL = "https://open.tiktokapis.com/v2/oauth/token/"

    def __init__(self, client_key: str, client_secret: str):
        self.client_key = client_key
        self.client_secret = client_secret
        self._token = None
        self._expires_at = 0

    def get_token(self) -> str:
        now = time.time()
        if self._token is None or now >= self._expires_at - 120:
            print("[token] Refreshing access token...")
            resp = http_requests.post(
                self.TOKEN_URL,
                headers={"Content-Type": "application/x-www-form-urlencoded"},
                data={
                    "client_key": self.client_key,
                    "client_secret": self.client_secret,
                    "grant_type": "client_credentials",
                },
            )
            data = resp.json()
            self._token = data["access_token"]
            expires_in = data.get("expires_in", 7200)
            self._expires_at = now + expires_in
            print(f"[token] Token refreshed, expires in {expires_in}s")
        return self._token


# ---------------------------------------------------------------------------
# Progress tracking (for historical mode resume)
# ---------------------------------------------------------------------------
def load_progress(group: str) -> dict:
    path = PROGRESS_DIR / f"research_api_progress_{group}.json"
    if path.exists():
        with open(path) as f:
            return json.load(f)
    return {"completed": {}}  # {keyword: [list of completed "YYYYMM" months]}


def save_progress(group: str, progress: dict):
    path = PROGRESS_DIR / f"research_api_progress_{group}.json"
    with open(path, "w") as f:
        json.dump(progress, f, indent=2)


# ---------------------------------------------------------------------------
# Core collection function
# ---------------------------------------------------------------------------
QUERY_URL = (
    "https://open.tiktokapis.com/v2/research/video/query/"
    f"?fields={API_FIELDS}"
)
MAX_RETRIES = 3
RETRY_WAIT = 15  # seconds


class DailyQuotaExceeded(Exception):
    """Raised when the API daily quota is exceeded."""
    pass


def _query_videos(token: str, query_body: dict) -> dict:
    """Single API request with retry logic for transient errors."""
    for attempt in range(MAX_RETRIES):
        resp = http_requests.post(
            QUERY_URL,
            headers={"authorization": f"bearer {token}",
                     "Content-Type": "application/json"},
            json=query_body,
        )
        if resp.status_code == 200:
            return resp.json()
        if resp.status_code == 429:
            # Check if it's daily quota vs rate limit
            try:
                err_data = resp.json()
                err_code = err_data.get("error", {}).get("code", "")
            except Exception:
                err_code = ""
            if "daily_quota" in err_code:
                print(f"    [429] Daily quota exceeded!")
                raise DailyQuotaExceeded()
            wait = RETRY_WAIT * (attempt + 1)
            print(f"    [429 rate limit] waiting {wait}s...")
            time.sleep(wait)
            continue
        if resp.status_code >= 500:
            if attempt < MAX_RETRIES - 1:
                print(f"    [500 server error] retry {attempt+1}/{MAX_RETRIES}...")
                time.sleep(RETRY_WAIT)
                continue
            else:
                print(f"    [500 server error] giving up after {MAX_RETRIES} retries")
                return {}
        # Other client errors
        print(f"    [error {resp.status_code}] {resp.text[:200]}")
        return {}
    return {}


def collect_keyword_month(
    keyword: str,
    start_date: str,
    end_date: str,
    token_mgr: TokenManager,
    max_videos: int = 5000,
) -> tuple[pd.DataFrame, int]:
    """Collect videos for one keyword in one date range.

    Uses direct API calls with bounded retries (no infinite loops).
    Returns (DataFrame, actual_request_count).
    """
    token = token_mgr.get_token()

    query_body = {
        "query": {
            "and": [
                {
                    "field_name": "keyword",
                    "operation": "EQ",
                    "field_values": [keyword],
                }
            ]
        },
        "start_date": start_date,
        "end_date": end_date,
        "max_count": 100,
    }

    all_videos = []
    cursor = 0
    search_id = None
    request_count = 0

    while len(all_videos) < max_videos:
        if cursor > 0:
            query_body["cursor"] = cursor
        if search_id:
            query_body["search_id"] = search_id

        if request_count > 0:
            time.sleep(1)  # 1s delay between requests to avoid QPS limit
        request_count += 1
        data = _query_videos(token, query_body)
        if not data:
            break

        videos = data.get("data", {}).get("videos", [])
        if not videos:
            break

        all_videos.extend(videos)

        has_more = data.get("data", {}).get("has_more", False)
        cursor = data.get("data", {}).get("cursor", 0)
        search_id = data.get("data", {}).get("search_id", search_id)

        if not has_more:
            break

    if not all_videos:
        return pd.DataFrame(), request_count

    records = [map_api_row(v, keyword) for v in all_videos[:max_videos]]
    return pd.DataFrame(records), request_count


# ---------------------------------------------------------------------------
# Request counter (daily limit tracking)
# ---------------------------------------------------------------------------
class RequestCounter:
    """Track daily API requests to stay within 1000/day limit."""

    def __init__(self):
        self.count = 0
        self.date = datetime.utcnow().date()
        self.DAILY_LIMIT = 1000

    def increment(self, n: int = 1):
        today = datetime.utcnow().date()
        if today != self.date:
            self.count = 0
            self.date = today
        self.count += n

    def can_continue(self) -> bool:
        today = datetime.utcnow().date()
        if today != self.date:
            self.count = 0
            self.date = today
            return True
        return self.count < self.DAILY_LIMIT

    def remaining(self) -> int:
        return max(0, self.DAILY_LIMIT - self.count)


# ---------------------------------------------------------------------------
# Append to CSV
# ---------------------------------------------------------------------------
def append_to_csv(df: pd.DataFrame, output_path: Path, group: str = "fear"):
    """Append DataFrame to CSV, creating it with header if it doesn't exist."""
    if df.empty:
        return
    header = not output_path.exists() or output_path.stat().st_size == 0
    df.to_csv(output_path, mode="a", header=header, index=False)

    # Also save to keyword-level folders (under fear/ or control/ subfolder)
    for keyword, group_df in df.groupby("search_keyword"):
        folder_name = keyword.replace(" ", "_").replace("'", "")
        kw_dir = KEYWORD_DIR / group / folder_name
        kw_dir.mkdir(parents=True, exist_ok=True)
        kw_file = kw_dir / "videos.csv"
        kw_header = not kw_file.exists() or kw_file.stat().st_size == 0
        group_df.to_csv(kw_file, mode="a", header=kw_header, index=False)


# ---------------------------------------------------------------------------
# VALIDATE mode
# ---------------------------------------------------------------------------
def run_validate(token_mgr: TokenManager, group: str):
    """Collect 2026-01 data for cross-validation with Playwright."""
    keywords = FEAR_KEYWORDS if group == "fear" else CONTROL_KEYWORDS
    output_path = FEAR_OUTPUT if group == "fear" else CONTROL_OUTPUT

    start_date = "20260101"
    end_date = "20260131"

    print(f"\n{'='*60}")
    print(f"VALIDATE MODE - {group} group")
    print(f"Period: {start_date} - {end_date}")
    print(f"Keywords: {len(keywords)}")
    print(f"Output: {output_path}")
    print(f"{'='*60}\n")

    all_dfs = []
    counter = RequestCounter()

    for keyword in tqdm(keywords, desc=f"Collecting {group}"):
        if not counter.can_continue():
            print(f"\n[limit] Daily request limit reached ({counter.count}). "
                  "Run again tomorrow to continue.")
            break

        df, req_count = collect_keyword_month(keyword, start_date, end_date, token_mgr)
        counter.increment(req_count)

        if not df.empty:
            all_dfs.append(df)
            print(f"  {keyword}: {len(df)} videos ({req_count} reqs, total: {counter.count})")
        else:
            print(f"  {keyword}: 0 videos ({req_count} req, total: {counter.count})")

    if all_dfs:
        result = pd.concat(all_dfs, ignore_index=True)
        # Deduplicate by video_id
        before = len(result)
        result = result.drop_duplicates(subset=["video_id"], keep="first")
        after = len(result)
        if before != after:
            print(f"\nDeduplicated: {before} → {after} ({before - after} duplicates)")

        result.to_csv(output_path, index=False)
        print(f"\nSaved {len(result)} videos to {output_path}")

        # Print voice_to_text stats
        vtt_count = result["voice_to_text"].notna() & (result["voice_to_text"] != "")
        vtt_ratio = vtt_count.sum() / len(result) * 100 if len(result) > 0 else 0
        print(f"\nvoice_to_text available: {vtt_count.sum()}/{len(result)} ({vtt_ratio:.1f}%)")
    else:
        print("\nNo videos collected.")


# ---------------------------------------------------------------------------
# HISTORICAL mode
# ---------------------------------------------------------------------------
def generate_monthly_ranges(start_year: int, start_month: int,
                            end_year: int, end_month: int):
    """Generate (start_date, end_date) tuples for each month."""
    ranges = []
    year, month = start_year, start_month
    while (year, month) <= (end_year, end_month):
        start = f"{year}{month:02d}01"
        # Last day of month
        if month == 12:
            next_year, next_month = year + 1, 1
        else:
            next_year, next_month = year, month + 1
        last_day = (datetime(next_year, next_month, 1) - timedelta(days=1)).day
        end = f"{year}{month:02d}{last_day:02d}"
        ranges.append((start, end, f"{year}{month:02d}"))

        # Advance
        if month == 12:
            year, month = year + 1, 1
        else:
            month += 1
    return ranges


def run_historical(token_mgr: TokenManager, group: str, counter: RequestCounter = None):
    """Collect 2020-01 ~ 2025-12 monthly data with resume support.

    Returns True if completed, False if stopped due to daily limit.
    """
    keywords = FEAR_KEYWORDS if group == "fear" else CONTROL_KEYWORDS
    output_path = FEAR_OUTPUT if group == "fear" else CONTROL_OUTPUT

    monthly_ranges = generate_monthly_ranges(2020, 1, 2025, 12)

    print(f"\n{'='*60}")
    print(f"HISTORICAL MODE - {group} group")
    print(f"Period: 2020-01 ~ 2025-12 ({len(monthly_ranges)} months)")
    print(f"Keywords: {len(keywords)}")
    print(f"Output: {output_path}")
    print(f"{'='*60}\n")

    progress = load_progress(group)
    if counter is None:
        counter = RequestCounter()
    total_new = 0

    for keyword in keywords:
        if not counter.can_continue():
            print(f"\n[limit] Daily request limit reached ({counter.count}). "
                  f"Saving progress. Run again tomorrow to resume.")
            save_progress(group, progress)
            print(f"Total new videos this session: {total_new}")
            return False

        completed_months = set(progress["completed"].get(keyword, []))
        pending_months = [
            (s, e, label) for s, e, label in monthly_ranges
            if label not in completed_months
        ]

        if not pending_months:
            continue

        print(f"\n[keyword] {keyword} ({len(pending_months)} months remaining)")

        consecutive_empty = 0
        for start_date, end_date, month_label in pending_months:
            if not counter.can_continue():
                save_progress(group, progress)
                print(f"\n[limit] Daily limit reached. Total new: {total_new}")
                return False

            # Skip optimization: if 6+ consecutive empty months,
            # skip ahead (long phrases rarely appear later)
            if consecutive_empty >= 6:
                if keyword not in progress["completed"]:
                    progress["completed"][keyword] = []
                progress["completed"][keyword].append(month_label)
                continue

            try:
                df, req_count = collect_keyword_month(keyword, start_date, end_date, token_mgr)
            except DailyQuotaExceeded:
                save_progress(group, progress)
                print(f"\n[quota] Daily quota exceeded. Saving progress. "
                      f"Total new: {total_new}")
                return False

            counter.increment(req_count)

            if not df.empty:
                append_to_csv(df, output_path, group)
                total_new += len(df)
                consecutive_empty = 0
                print(f"  {month_label}: {len(df)} videos (total new: {total_new}, reqs: {counter.count})")
            else:
                consecutive_empty += 1
                if consecutive_empty <= 3 or consecutive_empty % 6 == 0:
                    print(f"  {month_label}: 0 (empty streak: {consecutive_empty})")

            # Mark as completed
            if keyword not in progress["completed"]:
                progress["completed"][keyword] = []
            progress["completed"][keyword].append(month_label)

            # Save progress every 10 keyword-months
            if sum(len(v) for v in progress["completed"].values()) % 10 == 0:
                save_progress(group, progress)

        if consecutive_empty >= 12:
            print(f"  [skip] {consecutive_empty} consecutive empty months → skipped remaining")

    save_progress(group, progress)
    print(f"\nHistorical collection complete for {group} group.")
    print(f"Total new videos: {total_new}")

    # Deduplicate the final file
    if output_path.exists():
        df_all = pd.read_csv(output_path, dtype={"video_id": str})
        before = len(df_all)
        df_all = df_all.drop_duplicates(subset=["video_id"], keep="first")
        after = len(df_all)
        if before != after:
            df_all.to_csv(output_path, index=False)
            print(f"Deduplicated: {before} → {after} ({before - after} removed)")

    return True


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(
        description="TikTok Research API data collection"
    )
    parser.add_argument(
        "--mode", required=True, choices=["validate", "historical"],
        help="validate: 2026-01 cross-validation; historical: 2020-2025 monthly"
    )
    parser.add_argument(
        "--group", default="fear", choices=["fear", "control", "both"],
        help="Which keyword group to collect (default: fear)"
    )
    args = parser.parse_args()

    load_dotenv(PROJECT_ROOT / ".env")
    client_key = os.getenv("TIKTOK_CLIENT_KEY")
    client_secret = os.getenv("TIKTOK_CLIENT_SECRET")

    if not client_key or not client_secret:
        print("Error: TIKTOK_CLIENT_KEY and TIKTOK_CLIENT_SECRET must be set in .env")
        return

    token_mgr = TokenManager(client_key, client_secret)

    groups = ["fear", "control"] if args.group == "both" else [args.group]
    counter = RequestCounter()

    for group in groups:
        if args.mode == "validate":
            run_validate(token_mgr, group)
        elif args.mode == "historical":
            completed = run_historical(token_mgr, group, counter)
            if not completed:
                print(f"\n[stop] Daily limit reached during {group}. "
                      "Remaining groups skipped. Run again tomorrow.")
                break


if __name__ == "__main__":
    main()
