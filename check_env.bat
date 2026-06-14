@echo off
chcp 65001 >nul
title AI 动画生成器 - 环境诊断

echo.
echo   ╔══════════════════════════════════════════╗
echo   ║        AI 动画生成器 - 环境诊断          ║
echo   ╚══════════════════════════════════════════╝
echo.

echo [1] Python 版本
python --version 2>nul || echo   [X] Python 未安装或不在 PATH 中
echo.

echo [2] 关键依赖
python -c "import openai;  print('   openai   : OK  ver=' + openai.__version__)" 2>nul || echo   [X] openai   : 未安装 ← 这是离线模板的原因！
python -c "import manim;   print('   manim    : OK')" 2>nul || echo   [X] manim    : 未安装
python -c "from PIL import Image; print('   Pillow   : OK')" 2>nul || echo   [X] Pillow   : 未安装
python -c "import anthropic; print('   anthropic: OK')" 2>nul || echo   [!] anthropic: 未安装（可选）
echo.

echo [3] FFmpeg（渲染视频必需）
ffmpeg -version >nul 2>&1 && echo   [OK] FFmpeg 已安装 || echo   [X] FFmpeg 未安装
echo.

echo [4] 配置文件
if exist "config.json" (
    python -c "import json; c=json.load(open('config.json','r',encoding='utf-8')); print('   提供商:', c.get('api_provider','')); print('   模型:', c.get('model','')); print('   密钥:', '已配置' if c.get('api_key','') else '未配置!!!')"
) else (
    echo   [X] config.json 不存在
)
echo.

echo [5] API 连通性测试
python -c "
import json
c = json.load(open('config.json', 'r', encoding='utf-8'))
provider = c.get('api_provider', '')
model = c.get('model', '')
key = c.get('api_key', '')
base = c.get('api_base_url', '')

if not key:
    print('   跳过：未配置 API 密钥')
elif not model:
    print('   跳过：未配置模型')
else:
    try:
        from openai import OpenAI
        client = OpenAI(api_key=key, base_url=base)
        r = client.chat.completions.create(model=model, messages=[{'role':'user','content':'Say OK'}], max_tokens=5, timeout=10)
        print('   [OK] API 连接成功！模型:', model)
    except Exception as e:
        print('   [X] API 连接失败:', str(e)[:150])
" 2>nul || echo   [X] 测试失败（openai 库未安装）
echo.

echo   ─────────────────────────────────────────
if not exist "config.json" (
    echo   请把主电脑的 config.json 复制过来！
)
echo   如果 openai 显示未安装，请运行 install.bat
echo   ═══════════════════════════════════════════
echo.

pause
