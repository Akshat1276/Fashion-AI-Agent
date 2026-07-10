import os
import uuid
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
)

OUTPUT_DIR = Path("backend/output/generated")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def generate_fashion_model(
    image_path: Path,
    prompt: str,
    prompt_name: str,
) -> Path:
    """
    Generates an AI fashion model wearing the uploaded outfit.
    Saves the generated image and returns its path.
    """

    if not image_path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    uploaded_file = client.files.upload(
        file=str(image_path),
    )

    response = client.models.generate_content(
        model="gemini-3.1-flash-image",
        contents=[
            uploaded_file,
            prompt,
        ],
    )

    image_bytes = None
    extension = ".png"

    for part in response.candidates[0].content.parts:

        if hasattr(part, "inline_data") and part.inline_data:

            image_bytes = part.inline_data.data

            mime = part.inline_data.mime_type

            if "jpeg" in mime:
                extension = ".jpg"

            elif "webp" in mime:
                extension = ".webp"

            break

    if image_bytes is None:
        raise RuntimeError("Gemini did not return an image.")

    filename = f"{prompt_name}_{uuid.uuid4()}{extension}"

    output_path = OUTPUT_DIR / filename

    with open(output_path, "wb") as f:
        f.write(image_bytes)

    return output_path