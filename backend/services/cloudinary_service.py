import io
import os

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv
from PIL import Image

load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
)


def upload_image(image_path: str) -> str:
    """
    Compresses the image and uploads it to Cloudinary.
    Returns the public HTTPS URL.
    """

    image = Image.open(image_path)

    # Convert RGBA/PNG images to RGB for JPEG
    if image.mode in ("RGBA", "P"):
        image = image.convert("RGB")

    buffer = io.BytesIO()

    image.save(
        buffer,
        format="JPEG",
        quality=95,
        optimize=True,
    )

    buffer.seek(0)

    result = cloudinary.uploader.upload(
        buffer,
        resource_type="image",
        format="jpg",
    )

    return result["secure_url"]


def upload_video(video_path: str) -> str:
    """
    Uploads a video to Cloudinary and returns its public HTTPS URL.
    """

    result = cloudinary.uploader.upload(
        video_path,
        resource_type="video",
        timeout=120,
    )

    return result["secure_url"]