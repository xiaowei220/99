# -*- coding: utf-8 -*-
"""
API 连通性测试 — 测试你的 AI 提供商是否在其他环境可用
运行: python test_api.py
"""
import sys
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

print("=" * 60)
print("  API 连通性测试")
print("=" * 60)
print()

# 1. 检查 openai 库
try:
    from openai import OpenAI
    print("  [OK] openai 库已安装")
except ImportError:
    print("  [X] openai 库未安装")
    print("  请在其他电脑运行: pip install openai")
    sys.exit(1)

# 2. 测试所有配置的 API
PROVIDERS = [
    {
        "name": "Agnes AI (当前默认)",
        "base_url": "https://apihub.agnes-ai.com/v1",
        "api_key": "sk-o22OBBDuahyBMeNWg5aCDprtgM6HA6I36DFfoDaLCumCF17G",
        "model": "agnes-2.0-flash",
    },
    {
        "name": "DeepSeek",
        "base_url": "https://api.deepseek.com",
        "api_key": "sk-811f1161aee74cce800b158e90dfab17",
        "model": "deepseek-chat",
    },
    {
        "name": "智谱 GLM",
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "api_key": "67d86f985dce47acb06d93b34395d666.qagA6exw78pP9K3S",
        "model": "glm-4-flash",
    },
    {
        "name": "Google Gemini",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "api_key": "AQ.Ab8RN6LiIgSUiZ1xxGYF4m4IdnH3I72mgFUvdV1TqY14s0rM_A",
        "model": "gemini-2.5-flash",
    },
]

print("测试 " + str(len(PROVIDERS)) + " 个 API 提供商：")
print()

all_ok = []
all_fail = []

for p in PROVIDERS:
    name = p["name"]
    print(f"  [{name}] 测试 {p['model']}...")
    try:
        client = OpenAI(api_key=p["api_key"], base_url=p["base_url"])
        response = client.chat.completions.create(
            model=p["model"],
            messages=[{"role": "user", "content": "Say just the word OK, nothing else."}],
            max_tokens=5,
            timeout=20,
        )
        reply = response.choices[0].message.content.strip()
        print(f"    [OK] 可用! 响应: {reply}")
        all_ok.append(name)
    except Exception as e:
        err = str(e)[:200]
        print(f"    [X] 不可用: {err}")
        all_fail.append((name, err))
    print()

# 总结
print("=" * 60)
print("  测试结果汇总")
print("=" * 60)

print(f"\n  可用 ({len(all_ok)}):")
for n in all_ok:
    print(f"    [OK] {n}")

if all_fail:
    print(f"\n  不可用 ({len(all_fail)}):")
    for n, err in all_fail:
        print(f"    [X] {n}")
        print(f"        原因: {err[:120]}")

print()
print("在其他电脑使用需要:")
print("  1. 复制整个 work 文件夹")
print("  2. pip install -r requirements.txt")
print("  3. python main.py")
print("=" * 60)
