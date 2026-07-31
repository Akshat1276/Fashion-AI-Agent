from pathlib import Path

from backend.services.image_and_video_generation_service import (
    generate_fashion_model,
    generate_fashion_reel,
)
from backend.services.image_upscaling_service import (
    upscale_image,
)
from backend.services.caption_service import generate_caption
from backend.services.hashtag_service import generate_hashtags


PROMPTS_DIR = Path("backend/prompts")
VIDEO_PROMPTS_DIR = Path("backend/prompts/video")


class FashionGenerator:
    """
    Main AI Agent responsible for generating
    multiple fashion model images using
    different prompt styles.
    """

    def generate(
        self,
        image_path: Path | list[Path],
        prompt: str,
        output_dir: Path,
        filename: str,
    ) -> list[Path]:

        generated_images = []

        prompt_files = sorted(PROMPTS_DIR.glob("*.txt"))

        for prompt_file in prompt_files:

            prompt_text = prompt_file.read_text(
                encoding="utf-8"
            )

            generated_image = generate_fashion_model(
                image_path=image_path,
                prompt=prompt_text,
                prompt_name=prompt_file.stem,
            )

            upscaled_image = upscale_image(
                generated_image,
            )

            generated_images.append(
                upscaled_image
            )

        return generated_images

    def generate_video(
        self,
        image_path: Path | list[Path],
    ) -> Path:
        """
        Generates a single short fashion reel from the reference image(s).
        Reads the video prompt file and calls generate_fashion_reel.
        """
        prompt = (
            VIDEO_PROMPTS_DIR / "salwar_suit_reel.txt"
        ).read_text(encoding="utf-8")

        return generate_fashion_reel(
            image_path=image_path,
            prompt=prompt,
        )

    def generate_caption_and_hashtags(
        self,
        image_path: Path | list[Path],
    ) -> dict:
        """
        Generates an Instagram caption and hashtags by analyzing
        the outfit image(s). Returns both as strings.
        """
        caption = generate_caption(image_path)
        hashtags = generate_hashtags(image_path)

        return {
            "caption": caption,
            "hashtags": hashtags,
        }