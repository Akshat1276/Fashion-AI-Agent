from pathlib import Path
import shutil
import uuid

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from backend.agents.fashion_generator import FashionGenerator
from backend.services.instagram_service import InstagramService
from backend.services.cloudinary_service import upload_image, upload_video
from backend.services.cloudinary_cleanup_service import cleanup_old_assets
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


class ApproveCarouselRequest(BaseModel):
    filenames: list[str]
    caption: str = ""


class ApproveReelRequest(BaseModel):
    video_filename: str
    caption: str = ""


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
    Generate multiple AI fashion model variations (images only).
    """

    unique_name = f"{uuid.uuid4()}.png"

    uploaded_image = UPLOAD_DIR / unique_name

    with uploaded_image.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    generated_images = agent.generate(
        image_path=uploaded_image,
        prompt="",
        output_dir=GENERATED_DIR,
        filename=unique_name,
    )

    return JSONResponse(
        {
            "status": "success",
            "uploaded_image": unique_name,
            "images": [
                {
                    "filename": image.name,
                    "image_url": f"http://127.0.0.1:8000/images/{image.name}",
                }
                for image in generated_images
            ],
        }
    )


@app.post("/generate-video")
async def generate_video(file: UploadFile = File(...)):
    """
    Upload outfit image.
    Generate a single ~8s fashion reel video.
    """

    unique_name = f"{uuid.uuid4()}.png"

    uploaded_image = UPLOAD_DIR / unique_name

    with uploaded_image.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    generated_video = agent.generate_video(
        image_path=uploaded_image,
    )

    return JSONResponse(
        {
            "status": "success",
            "video": {
                "filename": generated_video.name,
                "video_url": f"http://127.0.0.1:8000/videos/{generated_video.name}",
            },
        }
    )


@app.post("/generate-caption")
async def generate_caption(file: UploadFile = File(...)):
    """
    Upload outfit image.
    Generate an Instagram caption and hashtags using AI.
    """

    unique_name = f"{uuid.uuid4()}.png"

    uploaded_image = UPLOAD_DIR / unique_name

    with uploaded_image.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    result = agent.generate_caption_and_hashtags(
        image_path=uploaded_image,
    )

    return JSONResponse(
        {
            "status": "success",
            "caption": result["caption"],
            "hashtags": result["hashtags"],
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


@app.get("/videos/{filename}")
async def get_generated_video(filename: str):
    """
    Return a generated video file.
    """

    video_path = GENERATED_DIR / filename

    if not video_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Video not found.",
        )

    return FileResponse(
        video_path,
        media_type="video/mp4",
    )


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


@app.post("/approve-carousel")
async def approve_carousel(request: ApproveCarouselRequest):
    """
    Approves multiple generated images and publishes them as an
    Instagram carousel with an optional caption + hashtags.
    """
    if not request.filenames:
        raise HTTPException(
            status_code=400,
            detail="No filenames provided.",
        )

    # Validate that all files exist first
    for filename in request.filenames:
        image_path = GENERATED_DIR / filename
        if not image_path.exists():
            raise HTTPException(
                status_code=404,
                detail=f"Image {filename} not found.",
            )

    # Upload each image to Cloudinary and collect public URLs
    public_urls = []
    for filename in request.filenames:
        image_path = GENERATED_DIR / filename
        public_url = upload_image(str(image_path))
        public_urls.append(public_url)

    # Publish carousel via InstagramService
    instagram_response = instagram.post_carousel(
        public_urls,
        caption=request.caption,
    )

    return JSONResponse(
        {
            "status": "success",
            "message": "Carousel successfully posted to Instagram.",
            "filenames": request.filenames,
            "image_urls": public_urls,
            "instagram_response": instagram_response,
        }
    )


@app.post("/approve-reel")
async def approve_reel(request: ApproveReelRequest):
    """
    Approves a generated video and publishes it as an Instagram Reel
    with an optional caption + hashtags.
    """
    video_path = GENERATED_DIR / request.video_filename
    if not video_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Video {request.video_filename} not found.",
        )

    # Upload video to Cloudinary
    public_video_url = upload_video(str(video_path))

    # Publish as Reel via InstagramService
    instagram_response = instagram.post_reel(
        public_video_url,
        caption=request.caption,
    )

    return JSONResponse(
        {
            "status": "success",
            "message": "Reel successfully posted to Instagram.",
            "video_filename": request.video_filename,
            "video_url": public_video_url,
            "instagram_response": instagram_response,
        }
    )

@app.post("/cloudinary/cleanup")
async def cleanup_cloudinary():
    """
    Deletes Cloudinary assets older than 15 days.
    """
    result = cleanup_old_assets(days=15)

    return JSONResponse(
        {
            "status": "success",
            **result,
        }
    )