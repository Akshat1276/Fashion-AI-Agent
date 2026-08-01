"""
Hashtag generation service.

Analyzes an outfit image using Gemini and produces a set of
Instagram hashtags optimized for discoverability and reach.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
)

HASHTAG_PROMPT = """You are a social media strategist specializing in Indian ethnic fashion on Instagram.

Analyze the provided outfit image and generate Instagram hashtags.

Rules:
- Generate exactly 20 hashtags.
- Mix of high-reach (1M+ posts), medium-reach (100K-1M), and niche (under 100K) hashtags.
- Include hashtags for: outfit type, fabric, color, occasion, style, Indian fashion, designer wear.
- All hashtags must start with # and be lowercase.
- Separate hashtags with a single space.
- Do NOT include any explanation, numbering, or extra text.
- Output ONLY the hashtags on a single line.

Example output:
#salwarsuit #indianfashion #ethnicwear #designerwear #indianoutfit #festivewear #salwarkameez #indianwedding #traditionalwear #fashionista #ootd #indiandesigner #handembroidery #dupatta #weddingwear #indianstyle #pakistanifashion #anarkali #boutiquefashion #fashionblogger
"""


def generate_hashtags(image_path: Path | list[Path]) -> str:
    """
    Analyzes the outfit image and generates relevant Instagram hashtags.

    Args:
        image_path: Path to the outfit image (or list of paths).

    Returns:
        A string of space-separated hashtags ready to append to a caption.
    """
    if isinstance(image_path, Path):
        image_paths = [image_path]
    else:
        image_paths = image_path

    uploaded_files = []
    for path in image_paths:
        if not path.exists():
            raise FileNotFoundError(f"Image not found: {path}")
        uploaded_file = client.files.upload(
            file=str(path),
        )
        uploaded_files.append(uploaded_file)

    response = client.models.generate_content(
        model="gemini-3.6-flash",
        contents=uploaded_files + [HASHTAG_PROMPT],
    )

    raw = response.text.strip()

    # Clean up: ensure each token starts with # and filter junk
    tokens = raw.split()
    hashtags = [t for t in tokens if t.startswith("#")]

    return " ".join(hashtags)
