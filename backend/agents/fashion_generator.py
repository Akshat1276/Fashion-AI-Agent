from pathlib import Path

from backend.services.image_generation_service import (
    generate_fashion_model,
)
from backend.services.image_upscaling_service import (
    upscale_image,
)


PROMPTS_DIR = Path("backend/prompts")


class FashionGenerator:
    """
    Main AI Agent responsible for generating
    multiple fashion model images using
    different prompt styles.
    """

    def generate(
        self,
        image_path: Path,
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