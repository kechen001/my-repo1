# PROJECT: Whisper AI Audio Transcription Pipeline
import os, uuid
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.responses import FileResponse
from yt_dlp import YoutubeDL

app = FastAPI()
OUTPUT_DIR = "/tmp/downloads"
os.makedirs(OUTPUT_DIR, exist_ok=True)

class DownloadRequest(BaseModel):
    url: str

@app.post("/download_and_merge")
async def download_and_merge(request: DownloadRequest):
    unique_id = str(uuid.uuid4())[:8]
    ydl_opts = {
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'outtmpl': os.path.join(OUTPUT_DIR, f"video_{unique_id}.%(ext)s"),
        'merge_output_format': 'mp4',
        'quiet': True,
        'socket_timeout': 60,
        'retries': 5,
        'extractor_args': {
            'youtube': {
                'player_client': ['android'],
                'visitor_data': 'CgtVbVNoY01YSm1YWSRCbU04YmclM0Q%3D',
                'headless': True
            }
        }
    }
    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(request.url, download=True)
            filename = ydl.prepare_filename(info)
            if not filename.endswith('.mp4'):
                filename = os.path.splitext(filename)[0] + '.mp4'
            if os.path.exists(filename):
                return {"status": "success", "download_url": f"/get_file/{os.path.basename(filename)}"}
            else:
                raise HTTPException(status_code=500, detail="Not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/get_file/{filename}")
async def get_file(filename: str):
    file_path = os.path.join(OUTPUT_DIR, filename)
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="video/mp4", filename=filename)
    raise HTTPException(status_code=404, detail="Not found")