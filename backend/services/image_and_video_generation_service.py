import os
import shutil
import time
import uuid
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
)

OUTPUT_DIR = Path("backend/output/generated")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

VIDEO_GENERATION_MODE = os.getenv("VIDEO_GENERATION_MODE", "mock")
VEO_MODEL_ID = "veo-3.1-generate-preview"
VIDEO_POLL_INTERVAL = 10  # seconds
VIDEO_POLL_TIMEOUT = 300  # 5 minutes max
SAMPLE_VIDEO_PATH = Path("backend/tests/sample_videos/sample_reel.mp4")


def generate_fashion_model(
    image_path: Path | list[Path],
    prompt: str,
    prompt_name: str,
) -> Path:
    """
    Generates an AI fashion model wearing the uploaded outfit.
    Saves the generated image and returns its path.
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

    if len(image_paths) > 1:
        multi_image_instruction = (
            "\n\nNote: The uploaded images represent the same outfit photographed from different angles and detail shots. "
            "Combine the visual information from all images to accurately reconstruct a single outfit. "
            "Preserve all visible details including colors, embroidery, textures, stitching, neckline, sleeves, borders, patterns, and other design elements. "
            "Do not invent missing features or average conflicting details."
        )
        prompt = prompt + multi_image_instruction

    response = client.models.generate_content(
        model="gemini-3.1-flash-image",
        contents=uploaded_files + [prompt],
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


def _poll_video_operation(operation):
    """
    Polls a Veo video generation operation until done or timeout.
    Returns the completed operation. Raises RuntimeError on failure or timeout.
    """
    elapsed = 0

    while not operation.done:
        if elapsed >= VIDEO_POLL_TIMEOUT:
            raise RuntimeError(
                f"Video generation timed out after {VIDEO_POLL_TIMEOUT}s."
            )
        time.sleep(VIDEO_POLL_INTERVAL)
        elapsed += VIDEO_POLL_INTERVAL
        operation = client.operations.get(operation)

    if operation.error:
        raise RuntimeError(
            f"Video generation failed: {operation.error}"
        )

    return operation


def generate_fashion_reel(
    image_path: Path | list[Path],
    prompt: str,
) -> Path:
    """
    Generates a single ~8s vertical fashion reel from the reference outfit
    image using Gemini's video generation (Veo) model.

    In mock mode (VIDEO_GENERATION_MODE=mock), copies a sample mp4 instead
    of calling the paid API.

    In real mode, makes one Veo call for an 8-second 9:16 video.
    """
    if isinstance(image_path, list):
        primary_image = image_path[0]
    else:
        primary_image = image_path

    if not primary_image.exists():
        raise FileNotFoundError(f"Image not found: {primary_image}")

    reel_filename = f"reel_{uuid.uuid4()}.mp4"

    # ── Mock mode: copy sample video, skip paid API ──
    if VIDEO_GENERATION_MODE == "mock":
        if not SAMPLE_VIDEO_PATH.exists():
            raise FileNotFoundError(
                f"Sample video not found for mock mode: {SAMPLE_VIDEO_PATH}"
            )
        output_path = OUTPUT_DIR / reel_filename
        shutil.copy2(SAMPLE_VIDEO_PATH, output_path)
        return output_path

    # ── Real mode: single Veo call ──
    input_image = types.Image.from_file(
        location=str(primary_image),
    )

    operation = client.models.generate_videos(
        model=VEO_MODEL_ID,
        prompt=prompt,
        image=input_image,
        config=types.GenerateVideosConfig(
            aspect_ratio="9:16",
            duration_seconds=8,
        ),
    )

    operation = _poll_video_operation(operation)

    generated_video = operation.response.generated_videos[0]
    client.files.download(file=generated_video.video)

    output_path = OUTPUT_DIR / reel_filename
    generated_video.video.save(str(output_path))

    return output_path