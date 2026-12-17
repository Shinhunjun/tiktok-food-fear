"""
Gemini Model Comparison for Video Fear Classification
Runs 100 videos through multiple Gemini models to compare Fear/Non-Fear classification.
Uses google.genai SDK with Vertex AI backend.

Usage:
    python scripts/llm_classify_video_compare.py
    python scripts/llm_classify_video_compare.py --limit 50
    python scripts/llm_classify_video_compare.py --summary
"""

import os
import sys
import json
import time
import argparse
from pathlib import Path
from datetime import datetime

import pandas as pd
import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

GCP_PROJECT_ID = os.getenv("GCP_PROJECT_ID", "YOUR_GCP_PROJECT")
GCS_BUCKET = "fear-research-new-video"
GCS_PREFIX = "videos"

# Gemini 3.x preview models require global endpoint
GLOBAL_MODELS = {"gemini-3-flash-preview", "gemini-3.1-pro-preview", "gemini-3-pro-preview"}
REGIONAL_LOCATION = "us-central1"

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "multimodal_sample"
VIDEOS_DIR = DATA_DIR / "videos"
SAMPLE_PATH = DATA_DIR / "video_annotation_sample.csv"
OUTPUT_DIR = DATA_DIR / "llm_comparison"

MODELS = [
    "gemini-3-flash-preview",
    "gemini-3.1-pro-preview",
]

SAMPLE_SIZE = 100
RANDOM_SEED = 2026
RATE_LIMIT_DELAY = 2.0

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


def get_client(model_name: str) -> genai.Client:
    """Get genai client with correct location for the model."""
    if model_name in GLOBAL_MODELS:
        return genai.Client(vertexai=True, project=GCP_PROJECT_ID, location="global")
    return genai.Client(vertexai=True, project=GCP_PROJECT_ID, location=REGIONAL_LOCATION)


def select_comparison_sample(sample_path: Path, n: int = SAMPLE_SIZE) -> pd.DataFrame:
    """Select stratified subsample for model comparison."""
    df = pd.read_csv(sample_path, dtype={"video_id": str})
    np.random.seed(RANDOM_SEED)

    fear = df[df["group"] == "fear"]
    control = df[df["group"] == "control"]

    n_fear = n // 2
    n_control = n - n_fear

    fear_sample = fear.sample(n=min(n_fear, len(fear)), random_state=RANDOM_SEED)
    control_sample = control.sample(n=min(n_control, len(control)), random_state=RANDOM_SEED)

    sample = pd.concat([fear_sample, control_sample], ignore_index=True)
    sample = sample.sample(frac=1, random_state=RANDOM_SEED).reset_index(drop=True)

    print(f"Comparison sample: {len(sample)} videos")
    print(f"  Fear keywords: {len(fear_sample)}")
    print(f"  Control keywords: {len(control_sample)}")

    return sample


def classify_video(video_id: str, keyword: str, keyword_group: str,
                   client: genai.Client, model_name: str) -> dict:
    """Classify a single video via GCS URI."""
    try:
        gcs_uri = f"gs://{GCS_BUCKET}/{GCS_PREFIX}/{video_id}.mp4"
        video_part = types.Part.from_uri(file_uri=gcs_uri, mime_type="video/mp4")

        prompt = CLASSIFICATION_PROMPT.format(
            keyword=keyword, keyword_group=keyword_group
        )

        response = client.models.generate_content(
            model=model_name,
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

        # Normalize label
        label = result["label"].strip()
        if label.lower() in ["fear", "fm"]:
            result["label"] = "Fear"
        else:
            result["label"] = "Non-Fear"

        result["confidence"] = max(0.5, min(1.0, float(result["confidence"])))

        return result

    except json.JSONDecodeError as e:
        # Try to extract label from partial/malformed response
        raw = content if 'content' in dir() else ""
        if '"fear"' in raw.lower() and '"non-fear"' not in raw.lower():
            return {"label": "Fear", "confidence": 0.7, "indicators": [], "reasoning": f"Partial parse: {raw[:100]}"}
        return {
            "label": "Non-Fear",
            "confidence": 0.5,
            "indicators": [],
            "reasoning": f"Parse error: {str(e)} | raw: {raw[:100]}"
        }
    except Exception as e:
        return {
            "label": "error",
            "confidence": 0.0,
            "indicators": [],
            "reasoning": str(e)[:200]
        }


def run_model(model_name: str, sample: pd.DataFrame, output_dir: Path):
    """Run classification for one model on the sample."""
    output_path = output_dir / f"results_{model_name.replace('.', '_').replace('-', '_')}.csv"

    # Load existing results
    existing_ids = set()
    if output_path.exists():
        existing_df = pd.read_csv(output_path, dtype={"video_id": str})
        existing_ids = set(existing_df["video_id"])
        print(f"  Resuming: {len(existing_ids)} already classified")

    print(f"\n{'='*60}")
    print(f"Model: {model_name}")
    location = "global" if model_name in GLOBAL_MODELS else REGIONAL_LOCATION
    print(f"Location: {location}")
    print(f"{'='*60}")

    client = get_client(model_name)

    results = []
    processed = 0
    skipped = 0
    errors = 0

    for i, (_, row) in enumerate(sample.iterrows()):
        video_id = str(row["video_id"])
        keyword = row["search_keyword"]
        group = row["group"]

        if video_id in existing_ids:
            skipped += 1
            continue

        print(f"  [{i+1}/{len(sample)}] {video_id}...", end=" ", flush=True)

        classification = classify_video(video_id, keyword, group, client, model_name)

        result = {
            "video_id": video_id,
            "keyword": keyword,
            "keyword_group": group,
            "label": classification["label"],
            "confidence": classification["confidence"],
            "indicators": "|".join(str(x) for x in classification.get("indicators", [])),
            "reasoning": classification.get("reasoning", ""),
            "model": model_name,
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

        # Checkpoint every 25
        if len(results) % 25 == 0 and results:
            _save(results, output_path)
            results = []
            print(f"  [Checkpoint: {processed + skipped} done]")

    if results:
        _save(results, output_path)

    print(f"\n  Done: processed={processed}, skipped={skipped}, errors={errors}")
    return output_path


def _save(results: list, output_path: Path):
    """Append results to CSV."""
    df = pd.DataFrame(results)
    if output_path.exists():
        existing = pd.read_csv(output_path, dtype={"video_id": str})
        df = pd.concat([existing, df], ignore_index=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)


def compare_results(output_dir: Path):
    """Compare classification results across models."""
    result_files = sorted(output_dir.glob("results_*.csv"))
    if not result_files:
        print("No result files found.")
        return

    print(f"\n{'='*60}")
    print("MODEL COMPARISON RESULTS")
    print(f"{'='*60}")

    dfs = {}
    for f in result_files:
        df = pd.read_csv(f, dtype={"video_id": str})
        # Skip if all errors
        if (df["label"] == "error").all():
            print(f"  Skipping {f.name} (all errors)")
            continue
        model = df["model"].iloc[0] if "model" in df.columns else f.stem
        dfs[model] = df

    # Per-model stats
    print(f"\n{'Model':<30s} {'Total':>6s} {'Fear':>6s} {'Non-F':>6s} {'Err':>5s} {'Fear%':>7s} {'Conf':>6s}")
    print("-" * 70)

    for model, df in dfs.items():
        valid = df[df["label"] != "error"]
        n_fear = (valid["label"] == "Fear").sum()
        n_nonfear = (valid["label"] == "Non-Fear").sum()
        n_err = (df["label"] == "error").sum()
        fear_pct = n_fear / len(valid) * 100 if len(valid) > 0 else 0
        mean_conf = valid["confidence"].mean() if len(valid) > 0 else 0

        print(f"{model:<30s} {len(df):>6d} {n_fear:>6d} {n_nonfear:>6d} {n_err:>5d} {fear_pct:>6.1f}% {mean_conf:>5.2f}")

    # Per keyword-group breakdown
    print(f"\n{'Model':<30s} {'Fear-KW→Fear':>14s} {'Fear-KW→NonF':>14s} {'Ctrl-KW→Fear':>14s} {'Ctrl-KW→NonF':>14s}")
    print("-" * 90)

    for model, df in dfs.items():
        valid = df[df["label"] != "error"]
        fk_f = ((valid["keyword_group"] == "fear") & (valid["label"] == "Fear")).sum()
        fk_nf = ((valid["keyword_group"] == "fear") & (valid["label"] == "Non-Fear")).sum()
        ck_f = ((valid["keyword_group"] == "control") & (valid["label"] == "Fear")).sum()
        ck_nf = ((valid["keyword_group"] == "control") & (valid["label"] == "Non-Fear")).sum()
        print(f"{model:<30s} {fk_f:>14d} {fk_nf:>14d} {ck_f:>14d} {ck_nf:>14d}")

    # Agreement between models
    if len(dfs) >= 2:
        print(f"\nPairwise Agreement:")
        models = list(dfs.keys())
        for i in range(len(models)):
            for j in range(i + 1, len(models)):
                m1, m2 = models[i], models[j]
                df1 = dfs[m1].set_index("video_id")
                df2 = dfs[m2].set_index("video_id")
                common = df1.index.intersection(df2.index)

                if len(common) == 0:
                    continue

                labels1 = df1.loc[common, "label"]
                labels2 = df2.loc[common, "label"]

                # Exclude errors
                valid_mask = (labels1 != "error") & (labels2 != "error")
                l1 = labels1[valid_mask]
                l2 = labels2[valid_mask]

                if len(l1) == 0:
                    continue

                agree = (l1 == l2).sum()
                pct = agree / len(l1) * 100

                # Cohen's Kappa
                from sklearn.metrics import cohen_kappa_score
                try:
                    kappa = cohen_kappa_score(l1, l2)
                    print(f"  {m1} vs {m2}: {agree}/{len(l1)} ({pct:.1f}%), kappa={kappa:.3f}")
                except Exception:
                    print(f"  {m1} vs {m2}: {agree}/{len(l1)} ({pct:.1f}%)")

    # Save comparison summary
    summary_path = output_dir / "comparison_summary.txt"
    print(f"\nSummary saved to: {summary_path}")


def main():
    parser = argparse.ArgumentParser(description="Gemini Model Comparison for Video Classification")
    parser.add_argument("--limit", type=int, default=SAMPLE_SIZE,
                        help=f"Number of videos to classify (default: {SAMPLE_SIZE})")
    parser.add_argument("--models", nargs="+", default=MODELS,
                        help="Model names to compare")
    parser.add_argument("--summary", action="store_true",
                        help="Show comparison summary only")
    parser.add_argument("--model", type=str, default=None,
                        help="Run only one specific model")
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    if args.summary:
        compare_results(OUTPUT_DIR)
        return

    # Select sample
    sample = select_comparison_sample(SAMPLE_PATH, n=args.limit)

    # Save sample list for reproducibility
    sample_list_path = OUTPUT_DIR / "comparison_sample.csv"
    if not sample_list_path.exists():
        sample[["video_id", "search_keyword", "group"]].to_csv(sample_list_path, index=False)
        print(f"Sample list saved: {sample_list_path}")
    else:
        # Use existing sample for consistency
        existing_sample = pd.read_csv(sample_list_path, dtype={"video_id": str})
        sample = sample[sample["video_id"].isin(existing_sample["video_id"])]
        print(f"Using existing sample list ({len(sample)} videos)")

    # Run models
    models_to_run = [args.model] if args.model else args.models

    for model_name in models_to_run:
        try:
            run_model(model_name, sample, OUTPUT_DIR)
        except Exception as e:
            print(f"\nERROR with {model_name}: {e}")
            print("Continuing with next model...\n")

    # Show comparison
    compare_results(OUTPUT_DIR)


if __name__ == "__main__":
    main()
