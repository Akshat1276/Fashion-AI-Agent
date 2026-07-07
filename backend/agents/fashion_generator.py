from pathlib import Path

from backend.services.image_generation_service import (
    generate_fashion_model,
)


class FashionGenerator:
    """
    Main AI Agent responsible for generating
    fashion model images.
    """

    def generate(
        self,
        image_path: Path,
        prompt: str,
        output_dir: Path,
        filename: str,
    ) -> Path:
        """
        Complete generation workflow.

        Generates the image and returns
        the saved image path.
        """

        generated_image = generate_fashion_model(
            image_path=image_path,
            prompt=prompt,
        )

        return generated_image