@echo off
chcp 65001 >nul
title AI 动画生成器 - 一键安装

echo.
echo   ╔══════════════════════════════════════════╗
echo   ║     AI 动画生成器 - 一键安装脚本         ║
echo   ║     适配 Windows 7/10/11                 ║
echo   ╚══════════════════════════════════════════╝
echo.

:: ============================================
:: 1. 检查 Python
:: ============================================
echo [1/4] 检查 Python ...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo   [X] 未检测到 Python，请先安装 Python 3.8+
    echo       下载地址: https://www.python.org/downloads/
    echo       安装时请勾选 "Add Python to PATH"
    echo.
    pause
    exit /b 1
)
python --version
echo   [OK] Python 已就绪
echo.

:: ============================================
:: 2. 安装 Python 依赖
:: ============================================
echo [2/4] 安装 Python 依赖 ...
echo.

:: 优先用清华镜像，失败则回退默认源
echo   尝试清华镜像 ...
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt
if %errorlevel% neq 0 (
    echo   清华镜像失败，尝试阿里镜像 ...
    pip install -i https://mirrors.aliyun.com/pypi/simple -r requirements.txt
)
if %errorlevel% neq 0 (
    echo   阿里镜像失败，尝试默认源 ...
    pip install -r requirements.txt
)
if %errorlevel% neq 0 (
    echo   [X] 依赖安装失败，请检查网络后重试
    pause
    exit /b 1
)
echo   [OK] Python 依赖安装完成
echo.

:: ============================================
:: 3. 检查/安装 FFmpeg
:: ============================================
echo [3/4] 检查 FFmpeg（Manim 渲染必需）...
ffmpeg -version >nul 2>&1
if %errorlevel% neq 0 (
    echo   [!] FFmpeg 未安装，尝试用 winget 安装 ...
    winget install ffmpeg --accept-package-agreements >nul 2>&1
    if %errorlevel% neq 0 (
        echo   [!] winget 安装失败，请手动安装 FFmpeg
        echo       下载地址: https://ffmpeg.org/download.html
        echo       下载后解压，把 bin 目录加入系统 PATH 环境变量
        echo       详细教程: https://zhuanlan.zhihu.com/p/347837292
    ) else (
        echo   [OK] FFmpeg 安装完成，请重启命令行后生效
    )
) else (
    echo   [OK] FFmpeg 已安装
)
echo.

:: ============================================
:: 4. 验证安装
:: ============================================
echo [4/4] 验证安装 ...
echo.

python -c "import manim; print('  manim   : OK')" 2>nul || echo   manim   : FAILED
python -c "from PIL import Image; print('  Pillow  : OK')" 2>nul || echo   Pillow  : FAILED
python -c "import openai; print('  openai  : OK')" 2>nul || echo   openai  : FAILED
python -c "import anthropic; print('  anthropic: OK')" 2>nul || echo   anthropic: 跳过（可选）

echo.

:: ============================================
:: 完成
:: ============================================
echo   ╔══════════════════════════════════════════╗
echo   ║     ✅ 安装完成！                        ║
echo   ║                                          ║
echo   ║  启动方式：                              ║
echo   ║    双击 run.bat  或  命令行运行：        ║
echo   ║    python main.py                        ║
echo   ║                                          ║
echo   ║  首次使用请配置 API 密钥：               ║
echo   ║    设置 → API 设置 → 选提供商 → 填密钥   ║
echo   ║                                          ║
echo   ║  免费推荐（支持图片识别）：              ║
echo   ║    Google Gemini: aistudio.google.com     ║
echo   ║    智谱 GLM:     open.bigmodel.cn        ║
echo   ╚══════════════════════════════════════════╝
echo.

:: 如果 FFmpeg 刚装完，提示重启
ffmpeg -version >nul 2>&1
if %errorlevel% neq 0 (
    echo   ⚠ FFmpeg 刚安装，需要重启电脑或重新打开命令行才能生效
)

pause
