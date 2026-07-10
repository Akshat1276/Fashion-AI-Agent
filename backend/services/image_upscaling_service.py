from pathlib import Path
import requests

UPSCALE_URL = "http://localhost:8001/upscale"


def upscale_image(image_path: Path) -> Path:
    """
    Sends an image to the Real-ESRGAN microservice
    and overwrites it with the upscaled version.
    """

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
            timeout=300,
        )

    if not response.ok:
        print("Upscaler response:", response.status_code)
        print(response.text)
        response.raise_for_status()

    with open(image_path, "wb") as f:
        f.write(response.content)

    return image_path