# -*- coding: utf-8 -*-
"""Generate AND render animation in one shot"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

from config_manager import ConfigManager
from animation_engine import AnimationEngine

config = ConfigManager()
engine = AnimationEngine(config)

description = (
    "画一个蓝色的圆形，它旋转一圈后变成红色正方形，"
    "然后正方形分裂成四个小三角形飞到屏幕四角，"
    "最后显示文字 DeepSeek 生成"
)

print(">>> Step 1: Generate code via DeepSeek")
code = engine.generate_code(description)
print("Code generated successfully!")
print()

print(">>> Step 2: Render animation (low quality for speed)")
video_path = engine.render(code, quality="l")
print("Video rendered:", video_path)
