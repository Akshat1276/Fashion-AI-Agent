"""
Caption generation service.

Analyzes an outfit image using Gemini and produces a compelling
Instagram caption optimized for engagement.
"""

import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
)

CAPTION_PROMPT = """You are a professional social media copywriter for a premium Indian ethnic fashion brand.

Analyze the provided outfit image and write a single Instagram caption.

Rules:
- 2-3 sentences maximum. Keep it concise and punchy.
- Highlight the outfit's key design elements (fabric, embroidery, colors, style).
- Use an aspirational, luxury tone (think Sabyasachi, Manish Malhotra campaigns).
- Include a subtle call-to-action (e.g., "Shop now", "DM to order", "Link in bio").
- Do NOT use hashtags — those are generated separately.
- Do NOT use markdown formatting, emojis-only where tasteful (max 2-3 emojis).
- Write ONLY the caption text, nothing else. No quotes around it.

Example output:
Handcrafted elegance meets modern charm ✨ This exquisite salwar suit features intricate threadwork on pure georgette, designed for the woman who commands every room she walks into. DM to order yours.
"""


def generate_caption(image_path: Path | list[Path]) -> str:
    """
    Analyzes the outfit image and generates a compelling Instagram caption.

    Args:
        image_path: Path to the outfit image (or list of paths).

    Returns:
        A ready-to-post Instagram caption string.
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
        model="gemini-2.5-flash",
        contents=uploaded_files + [CAPTION_PROMPT],
    )

    caption = response.text.strip()

    # Remove surrounding quotes if Gemini wraps the output
    if caption.startswith('"') and caption.endswith('"'):
        caption = caption[1:-1].strip()

    return caption
