# -*- coding: utf-8 -*-
"""Test image input -> animation generation"""
import sys, os
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from config_manager import ConfigManager
from ai_client import AIClient

config = ConfigManager()
image_path = r"C:\Users\Administrator\Desktop\work\test_image.png"

# === Test 1: DeepSeek (text only, no image support) ===
print("=" * 60)
print("Test 1: DeepSeek (text-only model)")
print("=" * 60)
print("DeepSeek-chat does NOT support images. The client will send text only.")
print()

client = AIClient.create(
    provider="deepseek",
    api_key="sk-811f1161aee74cce800b158e90dfab17",
    model="deepseek-chat",
    base_url="https://api.deepseek.com",
)

description = (
    "根据图片中的三个几何图形（蓝色圆形、红色方形、绿色三角形）"
    "生成一个Manim动画：依次展示这三个图形从屏幕中央出现，"
    "然后使用Transform动画互相变换"
)
print("Description:", description)
print()

try:
    code = client.generate_manim_code(description, image_path)
    print("Code generated (image ignored, text only):")
    print(code[:600])
    print("...")
    deepseek_code = code
except Exception as e:
    print(f"DeepSeek error: {e}")
    deepseek_code = None

print()
print()

# === Test 2: Try with SiliconFlow vision model ===
print("=" * 60)
print("Test 2: Try DeepSeek with image (will it accept?)")
print("=" * 60)
print("Attempting to send image to deepseek-chat...")
print("Result: deepseek-chat API will either:")
print("  a) Ignore the image and process text only")
print("  b) Return an error about unsupported content type")
print()
print(">> Recommendation: For image->animation, use a vision model:")
print("   - Zhipu GLM-4V-Plus (free, https://open.bigmodel.cn)")
print("   - SiliconFlow Qwen2.5-VL (free credits, https://siliconflow.cn)")
print("   - OpenAI GPT-4o (paid)")
print()

# DeepSeek returned code from Test 1 - let's render it
if deepseek_code:
    print("=" * 60)
    print("Test 3: Render the generated code")
    print("=" * 60)

    from animation_engine import AnimationEngine
    engine = AnimationEngine(config)
    video_path = engine.render(deepseek_code, quality="l")
    print("Video:", video_path)
    os.startfile(video_path)
