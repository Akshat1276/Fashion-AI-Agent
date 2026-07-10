import os
import cv2
import numpy as np
import torch
from fastapi import FastAPI, UploadFile, File, Response, HTTPException
from contextlib import asynccontextmanager
from basicsr.archs.rrdbnet_arch import RRDBNet
from basicsr.utils.download_util import load_file_from_url
from realesrgan import RealESRGANer

# Resolve paths relative to this file
APP_DIR = os.path.dirname(os.path.abspath(__file__))
REAL_ESRGAN_DIR = os.path.abspath(os.path.join(APP_DIR, "../Real-ESRGAN"))
WEIGHTS_DIR = os.path.join(REAL_ESRGAN_DIR, "weights")
MODEL_PATH = os.path.join(WEIGHTS_DIR, "RealESRGAN_x4plus.pth")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure weights directory exists
    os.makedirs(WEIGHTS_DIR, exist_ok=True)
    
    # Download weights if not existing
    if not os.path.exists(MODEL_PATH):
        url = "https://github.com/xinntao/Real-ESRGAN/releases/download/v0.1.0/RealESRGAN_x4plus.pth"
        load_file_from_url(
            url=url,
            model_dir=WEIGHTS_DIR,
            progress=True,
            file_name=None
        )
    
    # Initialize RRDBNet model
    model = RRDBNet(num_in_ch=3, num_out_ch=3, num_feat=64, num_block=23, num_grow_ch=32, scale=4)
    
    # Set up GPU if available, else fallback to CPU (and FP32 to avoid unsupported CPU half-precision operations)
    half = torch.cuda.is_available()
    
    # Initialize RealESRGANer upsampler
    try:
        app.state.upsampler = RealESRGANer(
            scale=4,
            model_path=MODEL_PATH,
            model=model,
            tile=0,
            tile_pad=10,
            pre_pad=0,
            half=half,
            gpu_id=0 if torch.cuda.is_available() else None
        )
    except Exception as e:
        raise RuntimeError(f"Failed to initialize RealESRGAN: {e}")
    yield

app = FastAPI(
    title="Real-ESRGAN Upscaler",
    version="1.0.0",
    lifespan=lifespan,
)

@app.get("/")
def health():
    return {
        "status": "running",
        "service": "Real-ESRGAN Upscaler",
    }

@app.post("/upscale")
async def upscale(
    file: UploadFile = File(...)
):
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="Only image uploads are supported."              
        )

    try:
        contents = await file.read()
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Failed to read uploaded file: {str(e)}"
        )
        
    nparr = np.frombuffer(contents, dtype=np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(status_code=400, detail="Invalid image format or failed to decode image.")
        
    try:
        upsampler = getattr(app.state, "upsampler", None)
        if upsampler is None:
            raise HTTPException(status_code=500, detail="Upscaler model not initialized.")

        with torch.inference_mode():
            output, _ = upsampler.enhance(img, outscale=4)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference failed: {str(e)}")

    finally:
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        
    success, img_encoded = cv2.imencode(".png", output) 
    if not success:
        raise HTTPException(status_code=500, detail="Failed to encode upscaled image.")
        
    return Response(
        content=img_encoded.tobytes(),
        media_type="image/png",
        headers={
            "Content-Disposition": "inline; filename=upscaled.png"
        }
    )                                                                                                                                                                                                           