# AI 动画生成器 - Docker 镜像
# 用于 Railway / Render 部署
FROM python:3.12-slim

# 防止 apt 交互提示
ENV DEBIAN_FRONTEND=noninteractive

# 安装系统依赖
# - ffmpeg: Manim 渲染视频必需
# - texlive: 数学公式渲染（MathTex/Tex）
# - ghostscript: SVG 转换备用
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    texlive-latex-base \
    texlive-latex-recommended \
    texlive-fonts-recommended \
    texlive-latex-extra \
    cm-super \
    ghostscript \
    gcc \
    g++ \
    pkg-config \
    libcairo2-dev \
    libpango1.0-dev \
    && rm -rf /var/lib/apt/lists/*

# 工作目录
WORKDIR /app

# 安装 Python 依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# 复制应用代码
COPY . .

# 创建可写目录
RUN mkdir -p /app/uploads /app/output

# 设置环境变量
ENV PYTHONUNBUFFERED=1
ENV PORT=5001

# 暴露端口（Railway/Render 通过 PORT 变量覆盖）
EXPOSE 5001

# 使用 gunicorn 启动 Flask
CMD ["sh", "-c", "gunicorn web_app:app --bind 0.0.0.0:${PORT:-5001} --workers 2 --timeout 600 --threads 2"]
