import os
import re
from googleapiclient.discovery import build
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def get_authenticated_service():
    """
    Initializes and returns an authenticated YouTube API client.
    Requires YOUTUBE_API_KEY to be set in the environment or .env file.
    """
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        raise ValueError("YOUTUBE_API_KEY not found in environment variables. Please check your .env file.")
    
    return build("youtube", "v3", developerKey=api_key)

def extract_commercial_links(text):
    """
    Analyzes text (description or transcript) for commercial intent.
    Returns a dictionary with 'has_commercial' (bool) and 'matches' (list).
    
    Patterns detected:
    1. 'Link in bio' variations
    2. Common affiliate domains (amzn.to, iherb.com, etc.)
    3. Discount codes conventions
    """
    if not text or not isinstance(text, str):
        return {"has_commercial": False, "matches": []}
        
    patterns = [
        r"(link\s+in\s+bio)",                   # "Link in bio" phrase
        r"(check\s+the\s+link)",                # "Check the link"
        r"(discount\s+code)",                   # Mentions of discount codes
        r"(use\s+code\s+[\w\d]+)",              # "Use code X"
        r"(amzn\.to|amazon\.com\/shop)",        # Amazon affiliate
        r"(iherb\.com)",                        # iHerb
        r"(bit\.ly|tinyurl\.com)",              # Shortened links (often tracking)
        r"(shop\s+my)",                         # "Shop my..."
        r"(get\s+yours\s+at)",                  # Call to action
        r"(tiktok\.com\/t\/)",                  # TikTok shop links cross-promotion
    ]
    
    # Compile regex for performance on large batches
    combined_pattern = "|".join([f"({p})" for p in patterns])
    regex = re.compile(combined_pattern, re.IGNORECASE)
    
    matches = regex.findall(text)
    # matches will be list of tuples due to groups, flatten it
    flat_matches = [m for group in matches for m in group if m]
    
    return {
        "has_commercial": len(flat_matches) > 0,
        "matches": list(set(flat_matches))  # dedup
    }

if __name__ == "__main__":
    # Test stub
    test_text = "Check out this toxic food! Link in bio for full guide. Get yours at amzn.to/example"
    print(f"Testing with: {test_text}")
    print(extract_commercial_links(test_text))

def parse_duration(duration_iso):
    """
    Parses ISO 8601 duration (e.g., 'PT1M', 'PT59S') into seconds.
    """
    import re
    if not duration_iso:
        return 0
        
    match = re.match(r'PT(\d+H)?(\d+M)?(\d+S)?', duration_iso)
    if not match:
        return 0
        
    hours = int(match.group(1)[:-1]) if match.group(1) else 0
    minutes = int(match.group(2)[:-1]) if match.group(2) else 0
    seconds = int(match.group(3)[:-1]) if match.group(3) else 0
    
    total_seconds = hours * 3600 + minutes * 60 + seconds
    return total_seconds
