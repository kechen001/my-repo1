from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import yt_dlp

app = FastAPI()

# 允许你的 GoDaddy 网页跨域敲大门
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 线上生产环境可以改成你的具体域名如 ["http://huanlepu.com"]
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/analyze")
async def analyze(url: str):
    if not url:
        raise HTTPException(status_code=400, detail="URL 不能为空")
        
    # 核心配置：download=False 意味着绝对不下载，只复制直链！速度极快
    ydl_opts = {
        'format': 'best',
        'skip_download': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # 抓取视频元数据
            info = ydl.extract_info(url, download=False)
            
            # 提取纯视频和纯音频的真实隐藏直链
            formats = info.get('formats', [])
            video_url = None
            audio_url = None
            
            # 寻找最优秀的 DASH 隔离流
            for f in formats:
                if f.get('vcodec') != 'none' and f.get('acodec') == 'none' and f.get('ext') == 'mp4':
                    video_url = f.get('url')
                if f.get('acodec') != 'none' and f.get('vcodec') == 'none':
                    audio_url = f.get('url')
            
            # 如果没找到分离流，用兜底策略
            if not video_url: video_url = info.get('url')
            if not audio_url: audio_url = info.get('url')

            return {
                "status": "success",
                "video_url": video_url,
                "audio_url": audio_url,
                "title": info.get('title', 'youtube_video')
            }
            
    except Exception as e:
        # 核心防御：只要 ytdlp 报错（比如18+），把原始英文错误原封不动扔回给 GoDaddy 前端
        return {
            "status": "error",
            "message": str(e)
        }
