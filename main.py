# Run this server with:
# cd "C:\Users\sulth\OneDrive\เอกสาร\Major projects\YouTube_shortsDownloader\backend"
# python -m uvicorn main:app --reload

from fastapi import FastAPI, Form
from fastapi.middleware.cors import CORSMiddleware
import yt_dlp
import os
import random
import time

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def download_video(link: str) -> str:
    save_path = r"C:\Users\sulth\Videos\videos of utube"
    os.makedirs(save_path, exist_ok=True)

    # Generate a unique filename using timestamp + random number
    random_number = random.randint(1000, 9999)
    timestamp = int(time.time())
    unique_filename = f"{timestamp}_{random_number}"

    ydl_opts = {
        'outtmpl': os.path.join(save_path, f'{unique_filename}.%(ext)s'),
        'format': 'bv*+ba* / bestvideo+bestaudio / best',
        'merge_output_format': 'mp4',
        'noplaylist': True,
        'quiet': False,
        'ignoreerrors': True,  # Continue even if some formats fail
        'postprocessors': [
            {
                'key': 'FFmpegVideoConvertor',
                'preferedformat': 'mp4'
            }
        ],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([link])

    return f"{unique_filename}.mp4"


@app.post("/download")
async def download(link: str = Form(...)):
    """
    Download a YouTube video from the given link and save it
    with a unique random-number filename.
    """
    try:
        filename = download_video(link)
        return {"status": "success", "saved_as": filename}
    except Exception as e:
        return {"status": "error", "message": f"Download failed: {str(e)}"}
