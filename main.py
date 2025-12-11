# Run this server with:
# cd "C:\Users\sulth\OneDrive\เอกสาร\Major projects\YouTube_shortsDownloader\backend"
# python -m uvicorn main:app --reload

from fastapi import FastAPI, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from yt_dlp import YoutubeDL
import uuid
import os
import shutil
from threading import Timer

app = FastAPI()

# Allow all origins (Vercel frontend, etc.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Folder to store downloaded videos
VIDEOS_DIR = "videos"
os.makedirs(VIDEOS_DIR, exist_ok=True)


def schedule_delete(file_path, delay=600):
    """Delete a file after `delay` seconds (10 minutes default)"""
    def delete_file():
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except Exception as e:
            print(f"Failed to delete {file_path}: {e}")
    Timer(delay, delete_file).start()


@app.post("/download")
async def download_video(link: str = Form(...)):
    # Generate a unique filename
    unique_id = str(uuid.uuid4())
    temp_folder = os.path.join(VIDEOS_DIR, unique_id)
    os.makedirs(temp_folder, exist_ok=True)

    output_path = os.path.join(temp_folder, "%(title)s.%(ext)s")

    ydl_opts = {
        "outtmpl": output_path,
        "format": "best",
        "quiet": True,
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(link, download=True)
            filename = ydl.prepare_filename(info)

        # Generate a public path for download
        # The URL will point to /videos/{unique_id}/{file}
        public_url = f"{app.root_path}/videos/{unique_id}/{os.path.basename(filename)}"
        # On Railway, you can use the actual domain + path:
        # public_url = f"https://your-backend.up.railway.app/videos/{unique_id}/{os.path.basename(filename)}"

        # Schedule automatic deletion after 10 minutes
        schedule_delete(filename, delay=600)
        # Optionally remove temp folder after delay
        schedule_delete(temp_folder, delay=600)

        return JSONResponse({
            "status": "success",
            "file": public_url  # frontend can use this link for download
        })

    except Exception as e:
        return JSONResponse({"status": "error", "error": str(e)}, status_code=400)