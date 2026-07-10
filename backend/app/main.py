from pathlib import Path
import shutil
import uuid
import json
import time
import requests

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


class ApproveCarouselRequest(BaseModel):
    filenames: list[str]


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
    Generate multiple AI fashion model variations.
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
            "images": [
                {
                    "filename": image.name,
                    "image_url": f"http://127.0.0.1:8000/images/{image.name}",
                }
                for image in generated_images
            ],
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


@app.post("/approve-carousel")
async def approve_carousel(request: ApproveCarouselRequest):
    """
    Approves multiple generated images and publishes them as an Instagram carousel.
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

    # Create Instagram media containers for each image (is_carousel_item=true)
    container_ids = []
    for url in public_urls:
        endpoint = (
            f"https://graph.facebook.com/"
            f"{instagram.GRAPH_API_VERSION}/"
            f"{instagram.account_id}/media"
        )
        payload = {
            "image_url": url,
            "is_carousel_item": "true",
            "access_token": instagram.access_token,
        }
        response = requests.post(endpoint, data=payload)
        if not response.ok:
            raise HTTPException(
                status_code=response.status_code,
                detail=f"Failed to create Instagram media container for {url}: {response.text}",
            )
        container_ids.append(response.json()["id"])

    # Wait / poll until all child containers are status_code="FINISHED"
    for cid in container_ids:
        # Poll up to 15 times with 2 second interval (max 30 seconds)
        for _ in range(15):
            url = f"https://graph.facebook.com/{instagram.GRAPH_API_VERSION}/{cid}"
            params = {
                "fields": "status_code",
                "access_token": instagram.access_token
            }
            try:
                r = requests.get(url, params=params)
                if r.ok:
                    status = r.json().get("status_code")
                    if status == "FINISHED":
                        break
                    elif status == "ERROR":
                        raise HTTPException(
                            status_code=500,
                            detail=f"Instagram media container {cid} failed to process.",
                        )
            except Exception as e:
                if isinstance(e, HTTPException):
                    raise e
                pass
            time.sleep(2)

    # Create the parent carousel container
    carousel_endpoint = (
        f"https://graph.facebook.com/"
        f"{instagram.GRAPH_API_VERSION}/"
        f"{instagram.account_id}/media"
    )
    carousel_payload = {
        "media_type": "CAROUSEL",
        "children": json.dumps(container_ids),
        "access_token": instagram.access_token,
    }
    response = requests.post(carousel_endpoint, data=carousel_payload)
    if not response.ok:
        raise HTTPException(
            status_code=response.status_code,
            detail=f"Failed to create Instagram carousel container: {response.text}",
        )
    carousel_container_id = response.json()["id"]

    # Publish the carousel container
    instagram_response = instagram.publish_media(carousel_container_id)

    return JSONResponse(
        {
            "status": "success",
            "message": "Carousel successfully posted to Instagram.",
            "filenames": request.filenames,
            "image_urls": public_urls,
            "instagram_response": instagram_response,
        }
    )