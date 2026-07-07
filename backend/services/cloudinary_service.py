import os

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv

load_dotenv()

cloudinary.config(
    cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
    api_key=os.getenv("CLOUDINARY_API_KEY"),
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),
)


def upload_image(image_path: str) -> str:
    """
    Uploads an image to Cloudinary and returns its public HTTPS URL.
    """

    result = cloudinary.uploader.upload(image_path)

    return result["secure_url"]