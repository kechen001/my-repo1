FROM python:3.10-slim

# 在 Render 容器内部安装音视频合并神器 FFmpeg
RUN apt-get update && apt-get install -y ffmpeg && rm -rf /var/lib/apt/lists/*

WORKDIR /code

# 先复制并安装 Python 依赖包
COPY ./requirements.txt /code/requirements.txt
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# 复制其余所有的业务代码（app.py）
COPY . .

# 暴露 Render 默认的 10000 端口
EXPOSE 10000

# 启动 FastAPI 服务
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "10000"]