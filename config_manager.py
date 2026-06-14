"""
配置管理器 - 管理 API 密钥和应用设置
支持国内免费大模型：DeepSeek、智谱GLM、通义千问、Ollama本地
"""

import json
import os
from pathlib import Path


class ConfigManager:
    """管理应用配置，包括 API 密钥、输出目录等"""

    # 配置文件保存在应用目录下，复制整个文件夹即可迁移到其他电脑
    APP_DIR = Path(__file__).resolve().parent
    CONFIG_FILE = APP_DIR / "config.json"
    OLD_CONFIG_FILE = Path.home() / ".animation_generator" / "config.json"

    DEFAULT_CONFIG = {
        "api_provider": "deepseek",      # 默认用 DeepSeek（有免费额度）
        "api_key": "",
        "api_base_url": "",              # 自定义 API 地址
        "model": "",
        "provider_models": {},           # 每个 provider 独立记忆模型: {"deepseek": "deepseek-chat", ...}
        "provider_keys": {},             # 每个 provider 独立记忆密钥: {"deepseek": "sk-xxx", ...}
        "output_dir": "",  # 空=自动选：优先用 Documents，不行再用应用目录
        "language": "zh",
    }

    # ====== Provider 预设 ======
    # free: 完全免费 | credits: 注册送免费额度 | paid: 付费
    PROVIDER_PRESETS = {
        "deepseek": {
            "name": "DeepSeek",
            "name_cn": "深度求索 DeepSeek",
            "base_url": "https://api.deepseek.com",
            "default_model": "deepseek-chat",
            "models": ["deepseek-chat", "deepseek-reasoner"],
            "price_tier": "credits",   # 注册送 500万 tokens
            "desc": "注册送免费额度 | 代码能力强 | ⚠ 不支持图片输入",
            "get_key_url": "https://platform.deepseek.com/api_keys",
        },
        "zhipu": {
            "name": "Zhipu GLM",
            "name_cn": "智谱 GLM",
            "base_url": "https://open.bigmodel.cn/api/paas/v4",
            "default_model": "glm-4-flash",
            "models": ["glm-4-flash", "glm-4-plus", "glm-4v-plus"],
            "vision_models": ["glm-4v-plus"],  # 👁️ 支持图片识别的模型
            "price_tier": "free",       # GLM-4-Flash 完全免费
            "desc": "🆓 完全免费 | GLM-4V-Plus 支持图片 | 适合简单动画",
            "get_key_url": "https://open.bigmodel.cn/usercenter/apikeys",
        },
        "siliconflow": {
            "name": "SiliconFlow",
            "name_cn": "硅基流动 SiliconFlow",
            "base_url": "https://api.siliconflow.cn/v1",
            "default_model": "Qwen/Qwen2.5-7B-Instruct",
            "models": [
                "Qwen/Qwen2.5-7B-Instruct",
                "Qwen/Qwen2.5-32B-Instruct",
                "Qwen/Qwen2.5-72B-Instruct",
                "deepseek-ai/DeepSeek-V3",
                "Qwen/Qwen2.5-VL-32B-Instruct",
                "Qwen/Qwen2.5-VL-72B-Instruct",
            ],
            "vision_models": ["Qwen/Qwen2.5-VL-32B-Instruct", "Qwen/Qwen2.5-VL-72B-Instruct"],
            "price_tier": "credits",    # 注册送额度
            "desc": "注册送免费额度 | 有视觉模型 | OpenAI 兼容",
            "get_key_url": "https://cloud.siliconflow.cn/account/ak",
        },
        "ollama": {
            "name": "Ollama",
            "name_cn": "Ollama 本地模型",
            "base_url": "http://localhost:11434/v1",
            "default_model": "qwen2.5:7b",
            "models": ["qwen2.5:7b", "qwen2.5:14b", "qwen2.5:32b", "deepseek-r1:8b", "llama3.2-vision:11b", "minicpm-v:8b"],
            "vision_models": ["llama3.2-vision:11b", "minicpm-v:8b"],
            "price_tier": "free",       # 完全免费，本地运行
            "desc": "完全免费 | 本地运行 | llama3.2-vision 支持图片",
            "get_key_url": "https://ollama.com/download",
        },
        "agnes": {
            "name": "Agnes AI",
            "name_cn": "Agnes AI",
            "base_url": "https://apihub.agnes-ai.com/v1",
            "default_model": "agnes-2.0-flash",
            "models": ["agnes-2.0-flash", "agnes-1.5-flash", "agnes-video-v2.0"],
            "price_tier": "credits",    # 有免费额度
            "desc": "支持视频/图片生成 | OpenAI兼容 | 多模态",
            "get_key_url": "https://platform.agnes-ai.com/settings/apiKeys",
        },
        "gemini": {
            "name": "Google Gemini",
            "name_cn": "Google Gemini",
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
            "default_model": "gemini-2.5-flash",
            "models": ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash"],
            "vision_models": ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash"],  # Gemini 全系列支持视觉
            "price_tier": "free",       # 免费额度，每分钟有限制
            "desc": "🆓 真正免费 | 全系列支持图片识别 | 推荐！",
            "get_key_url": "https://aistudio.google.com/apikey",
        },
        "openai": {
            "name": "OpenAI",
            "name_cn": "OpenAI",
            "base_url": "https://api.openai.com/v1",
            "default_model": "gpt-4o",
            "models": ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "o4-mini"],
            "vision_models": ["gpt-4o", "gpt-4o-mini", "o4-mini"],
            "price_tier": "paid",
            "desc": "付费 | GPT-4o 支持图片 | 能力最强",
            "get_key_url": "https://platform.openai.com/api-keys",
        },
        "anthropic": {
            "name": "Anthropic",
            "name_cn": "Anthropic Claude",
            "base_url": "https://api.anthropic.com",
            "default_model": "claude-sonnet-4-6",
            "models": ["claude-sonnet-4-6", "claude-opus-4-8", "claude-haiku-4-5"],
            "vision_models": ["claude-sonnet-4-6", "claude-opus-4-8", "claude-haiku-4-5"],  # Claude 全系列支持视觉
            "price_tier": "paid",
            "desc": "付费 | Manim 代码质量极高 | 支持图片识别",
            "get_key_url": "https://console.anthropic.com/",
        },
        "custom": {
            "name": "Custom",
            "name_cn": "自定义 OpenAI 兼容",
            "base_url": "",
            "default_model": "",
            "models": [],
            "price_tier": "custom",
            "desc": "任何 OpenAI 兼容的 API 地址 | 自行填模型名",
            "get_key_url": "",
        },
    }

    def __init__(self):
        self.config = self.DEFAULT_CONFIG.copy()
        self._migrate_old_config()
        self.load()

    def _migrate_old_config(self):
        """从旧位置 (用户目录) 迁移配置到应用目录"""
        if self.OLD_CONFIG_FILE.exists() and not self.CONFIG_FILE.exists():
            import shutil
            try:
                shutil.copy2(str(self.OLD_CONFIG_FILE), str(self.CONFIG_FILE))
            except Exception:
                pass

    def load(self):
        """从文件加载配置"""
        if self.CONFIG_FILE.exists():
            try:
                with open(self.CONFIG_FILE, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                    self.config.update(saved)
            except (json.JSONDecodeError, IOError):
                pass

    def save(self):
        """保存配置到文件（保存在应用目录下）"""
        with open(self.CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(self.config, f, indent=2, ensure_ascii=False)

    def get(self, key, default=None):
        return self.config.get(key, default)

    def set(self, key, value):
        self.config[key] = value
        self.save()

    # ====== 便捷属性 ======

    @property
    def api_key(self):
        return self.config.get("api_key", "")

    @api_key.setter
    def api_key(self, value):
        self.config["api_key"] = value
        self.save()

    @property
    def api_provider(self):
        return self.config.get("api_provider", "deepseek")

    @api_provider.setter
    def api_provider(self, value):
        self.config["api_provider"] = value
        # 切换时更新默认 base_url 和 model
        preset = self.PROVIDER_PRESETS.get(value)
        if preset:
            self.config["api_base_url"] = preset["base_url"]
            if not self.config.get("model"):
                self.config["model"] = preset["default_model"]
        self.save()

    @property
    def api_base_url(self):
        """获取 API Base URL"""
        url = self.config.get("api_base_url", "")
        if url:
            return url
        preset = self.PROVIDER_PRESETS.get(self.api_provider)
        return preset["base_url"] if preset else ""

    @api_base_url.setter
    def api_base_url(self, value):
        self.config["api_base_url"] = value
        self.save()

    @property
    def model(self):
        m = self.config.get("model", "")
        if m:
            return m
        preset = self.PROVIDER_PRESETS.get(self.api_provider)
        return preset["default_model"] if preset else ""

    @model.setter
    def model(self, value):
        self.config["model"] = value
        self.save()

    @property
    def output_dir(self):
        """输出目录，自动选可写位置"""
        configured = self.config.get("output_dir", "")
        if configured and os.path.exists(configured):
            return configured

        # 自动选择可写目录
        import os as _os
        candidates = [
            str(self.APP_DIR / "output"),                          # 应用目录下
            str(Path.home() / "Documents" / "AnimationOutput"),    # 用户文档
            str(Path.home() / "Videos" / "animations"),           # 用户视频
        ]
        for d in candidates:
            try:
                Path(d).mkdir(parents=True, exist_ok=True)
                # 测试是否可写
                test_file = Path(d) / ".write_test"
                test_file.write_text("")
                test_file.unlink()
                return d
            except Exception:
                continue
        # 最后的备选
        return str(Path.home() / "animation_output")

    @output_dir.setter
    def output_dir(self, value):
        self.config["output_dir"] = value
        self.save()

    # ====== 辅助方法 ======

    def get_preset(self, provider=None):
        """获取 provider 预设信息"""
        if provider is None:
            provider = self.api_provider
        return self.PROVIDER_PRESETS.get(provider, {})

    def is_configured(self):
        """检查是否已配置（Ollama 本地模型无需 API key）"""
        if self.api_provider == "ollama":
            return True  # Ollama 不需要 key
        return bool(self.config.get("api_key", "").strip())

    def get_api_status_text(self):
        """获取 API 配置状态文本 — 右上角显示用"""
        preset = self.get_preset()
        name = preset.get("name_cn", self.api_provider)

        tier_emoji = {
            "free": "🆓",
            "credits": "🎁",
            "paid": "💳",
            "custom": "🔧",
        }
        emoji = tier_emoji.get(preset.get("price_tier", ""), "")

        if self.api_provider == "ollama":
            return f"🖥️ Ollama 本地 | {self.model}"

        if not self.is_configured():
            return f"⚠ 未配置密钥 — 点击「设置」配置"

        model = self.model
        if not model:
            return f"⚠ {emoji} {name} | 未选择模型"

        return f"{emoji} {name} | {model}"

    # ====== 每个 Provider 独立的模型/密钥记忆 ======

    def get_provider_model(self, provider_id: str) -> str:
        """获取某个 provider 上次使用的模型名（有记忆）"""
        models = self.config.get("provider_models", {})
        if provider_id in models and models[provider_id]:
            return models[provider_id]
        # 回退到预设默认值
        preset = self.PROVIDER_PRESETS.get(provider_id, {})
        return preset.get("default_model", "")

    def set_provider_model(self, provider_id: str, model_name: str):
        """记住某个 provider 的模型名"""
        if "provider_models" not in self.config:
            self.config["provider_models"] = {}
        self.config["provider_models"][provider_id] = model_name
        self.save()

    def get_provider_key(self, provider_id: str) -> str:
        """获取某个 provider 的 API 密钥（独立记忆）"""
        keys = self.config.get("provider_keys", {})
        return keys.get(provider_id, self.config.get("api_key", ""))

    def set_provider_key(self, provider_id: str, key: str):
        """记住某个 provider 的 API 密钥"""
        if "provider_keys" not in self.config:
            self.config["provider_keys"] = {}
        self.config["provider_keys"][provider_id] = key
        self.save()

    def clear_api_key(self):
        """清除 API 密钥"""
        self.config["api_key"] = ""
        self.save()
