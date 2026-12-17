"""
LLM Classification of All GCS Videos (~4,000)
Skips already-classified videos (from llm_classification_1000.csv).
Uses gemini-3-flash-preview via GCS URI.

Usage:
    python scripts/llm_classify_video_4000.py
    python scripts/llm_classify_video_4000.py --summary
"""

import os
import sys
import json
import time
import argparse
from pathlib import Path
from datetime import datetime

import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.cloud import storage

load_dotenv()

GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "YOUR_GCP_PROJECT")
GCS_BUCKET = "fear-research-new-video"
GCS_PREFIX = "videos"

MODEL_NAME = "gemini-3-flash-preview"

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "multimodal_sample"
MANIFEST_PATH = DATA_DIR / "sample_manifest.csv"
PREV_RESULTS_PATH = DATA_DIR / "llm_classification_1000.csv"
OUTPUT_PATH = DATA_DIR / "llm_classification_4000.csv"

RATE_LIMIT_DELAY = 2.0
CHECKPOINT_INTERVAL = 50

CLASSIFICATION_PROMPT = """Watch this TikTok video carefully and classify it as either **Fear** or **Non-Fear** based on BOTH what you hear AND what you see.

**Fear**: Content that uses fear-inducing language, alarmist claims, urgency, or sensationalized framing to create unnecessary fear about food or nutrition.

Must have 2 or more of these indicators:
1. Alarmist terminology: "toxic", "poison", "deadly", "killing you", "destroying your health"
2. Urgency language: "stop eating NOW", "before it's too late", "throw this away immediately"
3. Absolutist claims: "never eat this", "always avoid", "the worst thing you can eat"
4. Hidden-truth framing: "what they don't tell you", "the secret they're hiding", "exposed"
5. Conspiracy undertones: "banned in other countries", "FDA is lying", "big food doesn't want you to know"
6. Alarming on-screen text: ALL CAPS warnings, exclamation marks, red text overlays
7. Fear imagery: skull/danger icons, red warning symbols, hazard imagery
8. Dramatic editing: sudden zoom-ins, flashing effects, shaking screen
9. Shock visuals: disturbing before/after images, fear-inducing visuals
10. Rejection imagery: products shown with X marks, crossed out, thrown in trash

**Non-Fear**: Everything else — neutral, balanced, educational, recipe content, or legitimate warnings (FDA recalls, allergen alerts) presented responsibly.

Key question: "Would a reasonable person feel unnecessarily fearful about food after watching this?"

**Video Metadata:**
- Search keyword: {keyword}
- Keyword group: {keyword_group}

**Response Format (JSON only, no markdown):**
{{"label": "Fear" or "Non-Fear", "confidence": 0.5-1.0, "indicators": ["list of specific indicators detected"], "reasoning": "brief explanation (1-2 sentences)"}}"""


def get_client() -> genai.Client:
    return genai.Client(vertexai=True, project=GCP_PROJECT_ID, location="global")


def list_gcs_videos() -> list[str]:
    """List all video IDs in GCS bucket."""
    client = storage.Client(project=GCP_PROJECT_ID)
    bucket = client.bucket(GCS_BUCKET)
    blobs = bucket.list_blobs(prefix=f"{GCS_PREFIX}/")
    video_ids = []
    for blob in blobs:
        name = blob.name
        if name.endswith(".mp4"):
            vid = name.replace(f"{GCS_PREFIX}/", "").replace(".mp4", "")
            video_ids.append(vid)
    return video_ids


def classify_video(video_id: str, keyword: str, keyword_group: str,
                   client: genai.Client) -> dict:
    try:
        gcs_uri = f"gs://{GCS_BUCKET}/{GCS_PREFIX}/{video_id}.mp4"
        video_part = types.Part.from_uri(file_uri=gcs_uri, mime_type="video/mp4")

        prompt = CLASSIFICATION_PROMPT.format(
            keyword=keyword, keyword_group=keyword_group
        )

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=[prompt, video_part],
            config=types.GenerateContentConfig(
                temperature=0.1,
                max_output_tokens=1024,
            )
        )

        content = response.text.strip()

        if content.startswith("```"):
            content = content.split("```")[1]
            if content.startswith("json"):
                content = content[4:]
            content = content.strip()

        result = json.loads(content)

        if "label" not in result:
            result["label"] = "Non-Fear"
        if "confidence" not in result:
            result["confidence"] = 0.5

        label = result["label"].strip()
        if label.lower() in ["fear", "fm"]:
            result["label"] = "Fear"
        else:
            result["label"] = "Non-Fear"

        result["confidence"] = max(0.5, min(1.0, float(result["confidence"])))
        return result

    except json.JSONDecodeError as e:
        raw = content if 'content' in dir() else ""
        if '"fear"' in raw.lower() and '"non-fear"' not in raw.lower():
            return {"label": "Fear", "confidence": 0.7, "indicators": [],
                    "reasoning": f"Partial parse: {raw[:100]}"}
        return {"label": "Non-Fear", "confidence": 0.5, "indicators": [],
                "reasoning": f"Parse error: {str(e)} | raw: {raw[:100]}"}
    except Exception as e:
        return {"label": "error", "confidence": 0.0, "indicators": [],
                "reasoning": str(e)[:200]}


def save_checkpoint(results: list, output_path: Path):
    df = pd.DataFrame(results)
    if output_path.exists():
        existing = pd.read_csv(output_path, dtype={"video_id": str})
        df = pd.concat([existing, df], ignore_index=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)


def show_summary(output_path: Path):
    if not output_path.exists():
        print("No results file found.")
        return

    df = pd.read_csv(output_path, dtype={"video_id": str})
    valid = df[df["label"] != "error"]
    n_fear = (valid["label"] == "Fear").sum()
    n_nonfear = (valid["label"] == "Non-Fear").sum()
    n_err = (df["label"] == "error").sum()

    print(f"\n{'='*60}")
    print(f"LLM Classification Summary ({MODEL_NAME})")
    print(f"{'='*60}")
    print(f"Total: {len(df)}")
    print(f"Fear: {n_fear} ({n_fear/len(valid)*100:.1f}%)")
    print(f"Non-Fear: {n_nonfear} ({n_nonfear/len(valid)*100:.1f}%)")
    print(f"Errors: {n_err}")
    print(f"Mean confidence: {valid['confidence'].mean():.3f}")

    print(f"\nBy keyword group:")
    for g in ["fear", "control"]:
        gv = valid[valid["keyword_group"] == g]
        if len(gv) == 0:
            continue
        gf = (gv["label"] == "Fear").sum()
        print(f"  {g}: {len(gv)} videos, Fear={gf} ({gf/len(gv)*100:.1f}%)")

    print(f"\nBy year:")
    if "year" in df.columns:
        for year in sorted(df["year"].dropna().unique()):
            yv = valid[valid["year"] == year]
            if len(yv) == 0:
                continue
            yf = (yv["label"] == "Fear").sum()
            print(f"  {int(year)}: {len(yv)} videos, Fear={yf} ({yf/len(yv)*100:.1f}%)")


def main():
    parser = argparse.ArgumentParser(
        description="LLM Classification of All GCS Videos (~4,000)")
    parser.add_argument("--summary", action="store_true",
                        help="Show summary only")
    args = parser.parse_args()

    if args.summary:
        show_summary(OUTPUT_PATH)
        return

    # Load manifest for keyword/group metadata lookup
    manifest = pd.read_csv(MANIFEST_PATH, dtype={"video_id": str})
    manifest_lookup = manifest.set_index("video_id")[["search_keyword", "group", "year"]].to_dict("index")
    print(f"Manifest loaded: {len(manifest_lookup)} videos with metadata")

    # List all videos in GCS
    print("Listing GCS videos...")
    gcs_video_ids = list_gcs_videos()
    print(f"GCS videos: {len(gcs_video_ids)}")

    # Seed output with previous successful results (error 제외)
    if PREV_RESULTS_PATH.exists() and not OUTPUT_PATH.exists():
        prev_df = pd.read_csv(PREV_RESULTS_PATH, dtype={"video_id": str})
        prev_ok = prev_df[prev_df["label"] != "error"]
        prev_ok.to_csv(OUTPUT_PATH, index=False)
        print(f"Copied {len(prev_ok)} successful results from previous 1000-classification")

    # Load existing results for resume
    existing_ids = set()
    if OUTPUT_PATH.exists():
        existing_df = pd.read_csv(OUTPUT_PATH, dtype={"video_id": str})
        existing_ids = set(existing_df["video_id"])
        print(f"Already classified: {len(existing_ids)}")

    # Filter to remaining
    remaining_ids = [vid for vid in gcs_video_ids if vid not in existing_ids]
    print(f"Remaining: {len(remaining_ids)}")

    if len(remaining_ids) == 0:
        print("All videos already classified!")
        show_summary(OUTPUT_PATH)
        return

    print(f"\nModel: {MODEL_NAME}")
    print(f"{'='*60}")

    client = get_client()
    results = []
    processed = 0
    errors = 0

    for i, video_id in enumerate(remaining_ids):
        # Lookup metadata from manifest
        meta = manifest_lookup.get(video_id, {})
        keyword = meta.get("search_keyword", "unknown")
        group = meta.get("group", "unknown")
        year = meta.get("year", "")

        print(f"  [{i+1}/{len(remaining_ids)}] {video_id}...", end=" ", flush=True)

        classification = classify_video(video_id, keyword, group, client)

        result = {
            "video_id": video_id,
            "keyword": keyword,
            "keyword_group": group,
            "year": year,
            "label": classification["label"],
            "confidence": classification["confidence"],
            "indicators": "|".join(str(x) for x in classification.get("indicators", [])),
            "reasoning": classification.get("reasoning", ""),
            "model": MODEL_NAME,
            "classified_at": datetime.now().isoformat(),
        }
        results.append(result)

        if result["label"] == "error":
            errors += 1
            print(f"ERROR - {result['reasoning'][:60]}")
        else:
            processed += 1
            print(f"{result['label']} ({result['confidence']:.2f})")

        time.sleep(RATE_LIMIT_DELAY)

        # Checkpoint
        if len(results) % CHECKPOINT_INTERVAL == 0 and results:
            save_checkpoint(results, OUTPUT_PATH)
            results = []
            total_done = len(existing_ids) + processed + errors
            print(f"  [Checkpoint: {total_done}/{len(gcs_video_ids)} done]")

    if results:
        save_checkpoint(results, OUTPUT_PATH)

    print(f"\n{'='*60}")
    print(f"Done: processed={processed}, errors={errors}")
    print(f"Total classified: {len(existing_ids) + processed + errors}/{len(gcs_video_ids)}")
    show_summary(OUTPUT_PATH)


if __name__ == "__main__":
    main()
