import os
import uuid
import shutil
from fastapi import FastAPI, File, UploadFile
from fastapi.responses import JSONResponse
import base64
from app.tryon import generate_watch_tryon

app = FastAPI()

# Ensure tmp folder exists
TMP_DIR = os.path.join(os.getcwd(), "tmp")
os.makedirs(TMP_DIR, exist_ok=True)

# Folder to save results
RESULTS_DIR = os.path.join(os.getcwd(), "results")
os.makedirs(RESULTS_DIR, exist_ok=True)

@app.post("/watch-tryon")
async def watch_tryon_endpoint(
    hand_image: UploadFile = File(...),
    watch_image: UploadFile = File(...)
):
    hand_path = os.path.join(TMP_DIR, f"{uuid.uuid4()}_{hand_image.filename}")
    watch_path = os.path.join(TMP_DIR, f"{uuid.uuid4()}_{watch_image.filename}")

    try:
        # Save uploaded images
        with open(hand_path, "wb") as f:
            shutil.copyfileobj(hand_image.file, f)

        with open(watch_path, "wb") as f:
            shutil.copyfileobj(watch_image.file, f)

        # Run AI try-on
        result_bytes = generate_watch_tryon(hand_path, watch_path)

        # Save result to results folder
        result_filename = f"tryon_result_{uuid.uuid4()}.png"
        result_path = os.path.join(RESULTS_DIR, result_filename)
        with open(result_path, "wb") as f:
            f.write(result_bytes)

        return {
            "success": True,
            "saved_path": result_path
        }

    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"success": False, "error": str(e)}
        )

    finally:
        # Clean up temp files
        if os.path.exists(hand_path):
            os.remove(hand_path)
        if os.path.exists(watch_path):
            os.remove(watch_path)