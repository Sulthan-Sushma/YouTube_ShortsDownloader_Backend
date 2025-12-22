# Run this server with:
# cd "C:\Users\sulth\OneDrive\เอกสาร\Major projects\YouTube_shortsDownloader\backend"
# python -m uvicorn main:app --reload

from fastapi import FastAPI, Form
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from yt_dlp import YoutubeDL
import uuid
import os
from threading import Timer

app = FastAPI()

# CORS (allow Vercel / public access)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Folder to store videos
VIDEOS_DIR = "videos"
os.makedirs(VIDEOS_DIR, exist_ok=True)


def auto_delete(file_path, delay=600):
    """Delete file after delay (seconds)"""
    def delete():
        if os.path.exists(file_path):
            os.remove(file_path)
    Timer(delay, delete).start()


@app.post("/download")
async def download_video(link: str = Form(...)):
    try:
        video_id = str(uuid.uuid4())
        output_file = os.path.join(VIDEOS_DIR, f"{video_id}.mp4")

        ydl_opts = {
            "outtmpl": output_file,
            "format": "best[ext=mp4]/best",
            "quiet": True,
        }

        with YoutubeDL(ydl_opts) as ydl:
            ydl.download([link])

        # Public download URL
        public_url = (
            f"https://{os.getenv('RAILWAY_PUBLIC_DOMAIN')}/videos/{video_id}.mp4"
        )

        # Auto delete after 10 minutes
        auto_delete(output_file, 600)

        return {
            "status": "success",
            "file": public_url
        }

    except Exception as e:
        return JSONResponse(
            {"status": "error", "error": str(e)},
            status_code=400
        )


@app.get("/videos/{filename}")
async def get_video(filename: str):
    file_path = os.path.join(VIDEOS_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="video/mp4")
    return JSONResponse({"error": "File not found"}, status_code=404)
