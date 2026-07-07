from pathlib import Path
import shutil
import uuid

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from backend.agents.fashion_generator import FashionGenerator
from backend.services.instagram_service import InstagramService
from backend.services.cloudinary_service import upload_image

app = FastAPI(
    title="Fashion AI Agent",
    version="1.0.0",
)

agent = FashionGenerator()
instagram = InstagramService()

UPLOAD_DIR = Path("backend/output/uploads")
GENERATED_DIR = Path("backend/output/generated")

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
GENERATED_DIR.mkdir(parents=True, exist_ok=True)


class ApproveRequest(BaseModel):
    filename: str


@app.get("/")
def health_check():
    return {
        "status": "running",
        "service": "Fashion AI Agent",
    }


@app.post("/generate")
async def generate(file: UploadFile = File(...)):
    """
    Upload outfit image.
    Generate AI fashion model.
    """

    unique_name = f"{uuid.uuid4()}.png"

    uploaded_image = UPLOAD_DIR / unique_name

    with uploaded_image.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    prompt = Path(
        "backend/prompts/fashion_catalogue_prompt.txt"
    ).read_text(encoding="utf-8")

    generated_image = agent.generate(
        image_path=uploaded_image,
        prompt=prompt,
        output_dir=GENERATED_DIR,
        filename=unique_name,
    )

    return JSONResponse(
        {
            "status": "success",
            "filename": generated_image.name,
            "image_url": f"http://127.0.0.1:8000/images/{generated_image.name}",
        }
    )


@app.get("/images/{filename}")
async def get_generated_image(filename: str):
    """
    Return a generated image.
    """

    image_path = GENERATED_DIR / filename

    if not image_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Image not found.",
        )

    return FileResponse(image_path)


@app.post("/approve")
async def approve(request: ApproveRequest):
    """
    Approves a generated image and publishes it to Instagram.
    """

    image_path = GENERATED_DIR / request.filename

    if not image_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Image not found.",
        )

    # Upload to Cloudinary
    public_url = upload_image(str(image_path))

    # Publish to Instagram
    instagram_response = instagram.post_image(public_url)

    return JSONResponse(
        {
            "status": "success",
            "message": "Image successfully posted to Instagram.",
            "filename": request.filename,
            "image_url": public_url,
            "instagram_response": instagram_response,
        }
    )