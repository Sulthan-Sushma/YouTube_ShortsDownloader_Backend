# Run this server with:
# cd "C:\Users\sulth\OneDrive\เอกสาร\Major projects\YouTube_shortsDownloader\backend"
# python -m uvicorn main:app --reload

from fastapi import FastAPI, Form
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from yt_dlp import YoutubeDL
import uuid
import os
import shutil

app = FastAPI()

# Allow all frontend domains (Vercel etc.)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/download")
async def download_video(link: str = Form(...)):

    # Generate unique filename
    unique_id = str(uuid.uuid4())
    temp_folder = f"temp_{unique_id}"
    os.makedirs(temp_folder, exist_ok=True)

    output_path = os.path.join(temp_folder, "%(title)s.%(ext)s")

    # yt-dlp options
    ydl_opts = {
        "outtmpl": output_path,
        "format": "best",
        "quiet": True,
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(link, download=True)
            filename = ydl.prepare_filename(info)

        # Return video to user
        return FileResponse(
            filename,
            media_type="video/mp4",
            filename=os.path.basename(filename),
            background=lambda _: shutil.rmtree(temp_folder, ignore_errors=True)
        )

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=400)
