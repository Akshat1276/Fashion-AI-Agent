import logging
from pathlib import Path
import requests

logger = logging.getLogger(__name__)

UPSCALE_URL = "http://localhost:8001/upscale"


def upscale_image(image_path: Path) -> Path:
    """
    Sends an image to the Real-ESRGAN microservice
    and overwrites it with the upscaled version.
    If the upscaler fails or is unreachable, it logs a warning
    and falls back to returning the original image.
    """

    try:
        with open(image_path, "rb") as image_file:
            response = requests.post(
                UPSCALE_URL,
                files={
                    "file": (
                        image_path.name,
                        image_file,
                        "image/png",
                    )
                },
                timeout=20,
            )

        if not response.ok:
            logger.warning(
                f"Upscaler failed with status code {response.status_code}: {response.text}"
            )
            return image_path

        with open(image_path, "wb") as f:
            f.write(response.content)

    except Exception as e:
        logger.warning(
            f"Upscaler failed due to exception: {str(e)}", exc_info=True
        )

    return image_path