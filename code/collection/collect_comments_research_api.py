"""
Collect comments for Research API videos using Playwright.

Reads video_ids from data/tiktok_videos_research_api.csv (fear) or
data/control_videos_research_api.csv (control), collects comments via
TikTok's internal API using Playwright, saves to
data/research_api_comments.csv with resume support.

Usage:
    python src/collect_comments_research_api.py
    python src/collect_comments_research_api.py --group control --max-videos 500
    python src/collect_comments_research_api.py --group both
    python src/collect_comments_research_api.py --max-comments 100
"""

import argparse
import asyncio
import os
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
from playwright.async_api import async_playwright

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from tiktok_config import COOKIE_STRING

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
FEAR_VIDEOS_CSV = DATA_DIR / "tiktok_videos_research_api.csv"
CONTROL_VIDEOS_CSV = DATA_DIR / "control_videos_research_api.csv"
COMMENTS_CSV = DATA_DIR / "research_api_comments.csv"
KEYWORD_DIR = DATA_DIR / "research_api_data"


def parse_cookies(cookie_string: str) -> list:
    cookies = []
    for item in cookie_string.split("; "):
        if "=" in item:
            name, value = item.split("=", 1)
            cookies.append({
                "name": name, "value": value,
                "domain": ".tiktok.com", "path": "/",
            })
    return cookies


def get_collected_video_ids() -> set:
    """Get video IDs already collected."""
    if COMMENTS_CSV.exists():
        try:
            df = pd.read_csv(COMMENTS_CSV, usecols=["video_id"], dtype={"video_id": str})
            return set(df["video_id"].unique())
        except Exception:
            pass
    return set()


def save_comments(comments: list):
    """Append comments to CSV."""
    if not comments:
        return
    df = pd.DataFrame(comments)

    # Extract _group column before saving to CSV (don't persist it)
    groups = df.pop("_group") if "_group" in df.columns else None

    header = not COMMENTS_CSV.exists() or COMMENTS_CSV.stat().st_size == 0
    df.to_csv(COMMENTS_CSV, mode="a", header=header, index=False, escapechar="\\", quoting=1)

    # Also save to keyword-level folders (under fear/ or control/ subfolder)
    if groups is not None:
        df["_group"] = groups
    for (grp, keyword), group_df in df.groupby(
        ["_group", "search_keyword"] if "_group" in df.columns else ["search_keyword"]
    ):
        if "_group" not in df.columns:
            grp = "fear"
        folder_name = keyword.replace(" ", "_").replace("'", "")
        kw_dir = KEYWORD_DIR / grp / folder_name
        kw_dir.mkdir(parents=True, exist_ok=True)
        kw_file = kw_dir / "comments.csv"
        save_df = group_df.drop(columns=["_group"], errors="ignore")
        kw_header = not kw_file.exists() or kw_file.stat().st_size == 0
        save_df.to_csv(kw_file, mode="a", header=kw_header, index=False, escapechar="\\", quoting=1)


async def collect_video_comments(page, video_id: str, search_keyword: str,
                                  max_comments: int = 50) -> list:
    """Collect comments for a single video."""
    all_comments = []
    cursor = 0
    count = 20

    while len(all_comments) < max_comments:
        result = await page.evaluate(f'''
            async () => {{
                const api_url = `https://www.tiktok.com/api/comment/list/?aid=1988&aweme_id={video_id}&count={count}&cursor={cursor}`;
                try {{
                    const response = await fetch(api_url, {{
                        credentials: 'include',
                        headers: {{ 'Accept': 'application/json' }}
                    }});
                    const data = await response.json();
                    return {{ success: true, data: data }};
                }} catch (e) {{
                    return {{ success: false, error: e.toString() }};
                }}
            }}
        ''')

        if not result.get("success"):
            break

        data = result.get("data", {})
        if data.get("status_code") != 0:
            break

        items = data.get("comments") or []
        if not items:
            break

        for item in items:
            user = item.get("user", {})
            all_comments.append({
                "comment_id": item.get("cid"),
                "video_id": video_id,
                "search_keyword": search_keyword,
                "text": item.get("text", ""),
                "create_time": item.get("create_time"),
                "digg_count": item.get("digg_count", 0),
                "reply_count": item.get("reply_comment_total", 0),
                "comment_language": item.get("comment_language", ""),
                "user_id": user.get("uid"),
                "user_unique_id": user.get("unique_id"),
                "user_nickname": user.get("nickname"),
                "is_reply": False,
                "parent_comment_id": None,
                "collected_at": datetime.now().isoformat(),
            })

        if not data.get("has_more", False):
            break

        cursor = data.get("cursor", cursor + count)
        await asyncio.sleep(0.5)

    return all_comments


async def main():
    parser = argparse.ArgumentParser(description="Collect comments for Research API videos")
    parser.add_argument("--max-comments", type=int, default=50,
                        help="Max comments per video (default: 50)")
    parser.add_argument("--max-videos", type=int, default=None,
                        help="Max videos to process this session")
    parser.add_argument("--min-comment-count", type=int, default=1,
                        help="Only collect from videos with at least N comments (default: 1)")
    parser.add_argument("--group", default="fear", choices=["fear", "control", "both"],
                        help="Which keyword group to collect comments for (default: fear)")
    args = parser.parse_args()

    # Load videos based on group
    videos_csv = FEAR_VIDEOS_CSV if args.group != "control" else CONTROL_VIDEOS_CSV
    if args.group == "both":
        df_fear = pd.read_csv(FEAR_VIDEOS_CSV, dtype={"video_id": str})
        df_fear["_group"] = "fear"
        df_control = pd.read_csv(CONTROL_VIDEOS_CSV, dtype={"video_id": str})
        df_control["_group"] = "control"
        df = pd.concat([df_fear, df_control], ignore_index=True)
    else:
        df = pd.read_csv(videos_csv, dtype={"video_id": str})
        df["_group"] = args.group
    df = df[df["comment_count"] >= args.min_comment_count]
    df = df.drop_duplicates(subset=["video_id"], keep="first")
    df = df.sort_values("comment_count", ascending=False)

    # Skip already collected
    collected = get_collected_video_ids()
    df = df[~df["video_id"].isin(collected)]

    if args.max_videos:
        df = df.head(args.max_videos)

    print("=" * 60)
    print("  Comment Collection for Research API Videos")
    print("=" * 60)
    print(f"  Videos to process: {len(df):,}")
    print(f"  Already collected: {len(collected):,}")
    print(f"  Max comments/video: {args.max_comments}")
    print(f"  Group: {args.group}")
    print(f"  Output: {COMMENTS_CSV}")
    print("=" * 60)

    if len(df) == 0:
        print("No videos to process.")
        return

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context()
        await context.add_cookies(parse_cookies(COOKIE_STRING))
        page = await context.new_page()

        print("\nEstablishing session...")
        await page.goto("https://www.tiktok.com", timeout=30000)
        await page.wait_for_timeout(3000)

        total_comments = 0
        batch = []
        errors = 0
        consecutive_errors = 0

        for i, (_, row) in enumerate(df.iterrows()):
            video_id = str(row["video_id"])
            keyword = row.get("search_keyword", "")
            video_group = row.get("_group", args.group)

            try:
                comments = await collect_video_comments(
                    page, video_id, keyword, args.max_comments
                )

                if comments:
                    for c in comments:
                        c["_group"] = video_group
                    batch.extend(comments)
                    total_comments += len(comments)
                    consecutive_errors = 0
                    if (i + 1) % 10 == 0 or len(batch) >= 500:
                        print(f"  [{i+1}/{len(df)}] total comments: {total_comments:,} "
                              f"(last: {video_id} +{len(comments)})")
                else:
                    # Empty comments are normal (deleted/private videos)
                    # Only count as error if it's truly consecutive
                    consecutive_errors += 1
                    if (i + 1) % 100 == 0:
                        print(f"  [{i+1}/{len(df)}] no comments (streak: {consecutive_errors}), "
                              f"total: {total_comments:,}")

                # Save batch periodically
                if len(batch) >= 500:
                    save_comments(batch)
                    batch = []

            except Exception as e:
                errors += 1
                consecutive_errors += 1
                if (i + 1) % 50 == 0:
                    print(f"  [{i+1}] Error: {e}")

            # Stop if too many consecutive errors (session expired?)
            # Use 100 instead of 20 since many videos may have no comments
            if consecutive_errors >= 100:
                print(f"\n[stop] {consecutive_errors} consecutive empty responses. "
                      "Session may have expired. Saving and stopping.")
                break

            await asyncio.sleep(1)

        # Final save
        if batch:
            save_comments(batch)

        await browser.close()

    print(f"\nDone! Total comments collected: {total_comments:,}")
    print(f"Errors: {errors}")
    print(f"Output: {COMMENTS_CSV}")


if __name__ == "__main__":
    asyncio.run(main())
