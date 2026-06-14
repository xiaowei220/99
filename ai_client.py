"""
AI 客户端 - 支持多种 AI 提供商
=================================
免费/低价选项（优先）：
  🆓 智谱 GLM-4-Flash  — 完全免费
  🎁 DeepSeek          — 注册送 500万 tokens
  🎁 硅基流动 SiliconFlow — 注册送免费额度
  🖥️ Ollama 本地        — 完全免费，本地运行
  🔧 自定义 OpenAI 兼容  — 任何兼容 API

付费选项（备用）：
  💳 OpenAI / Anthropic
"""

import base64
import os
from pathlib import Path


class AIClient:
    """AI 客户端工厂"""

    @staticmethod
    def create(provider: str, api_key: str, model: str, base_url: str = "") -> "BaseAIClient":
        """工厂方法 - 创建对应的 AI 客户端"""
        if provider == "anthropic":
            return AnthropicClient(api_key, model, base_url)
        elif provider == "ollama":
            return OllamaClient(api_key, model, base_url)
        else:
            # 所有 OpenAI 兼容的都用这个：DeepSeek, Zhipu, SiliconFlow, OpenAI, custom
            return OpenAICompatibleClient(api_key, model, base_url)


class BaseAIClient:
    """AI 客户端基类"""

    SYSTEM_PROMPT = """你是一个 Manim 动画制作专家。你要生成的教学动画必须像 3Blue1Brown 那样生动精彩！

# 动画风格要求（重要！）
- 每个元素出现都要有动画效果，不要静态放置
- 教学内容逐步揭示，每一步之间要有 wait() 让观众消化
- 重要内容用颜色、缩放、框选来强调
- 不同类别的内容用不同颜色区分
- 标题从上方飞入，答案用脉冲闪烁效果
- 动画要有节奏感，不要一口气全显示

# 必须遵守的规则
1. 开头必须写: from manim import *
2. 必须写: from tex_setup import LATEX_TPL
3. 类名必须是: class GeneratedScene(Scene):
4. 所有 MathTex/Tex 必须加 tex_template=LATEX_TPL
5. 图形严格按用户描述: 长方形=Rectangle, 正方形=Square, 圆形=Circle, 三角形=Triangle
6. 动画语法: self.play(obj.animate.shift(...)) 或 self.play(Create(obj))
7. 代码放在 ```python ... ``` 代码块中

# 高质量动画模板（照着这个风格写）
```python
from manim import *
from tex_setup import LATEX_TPL

class GeneratedScene(Scene):
    def construct(self):
        self.camera.background_color = "#1a1a2e"

        # 标题飞入
        title = Text(\"标题\", font_size=42, color=WHITE, weight=BOLD)
        title.to_edge(UP, buff=0.4)
        self.play(Write(title), run_time=1)
        self.wait(0.5)

        # 主要内容逐步展示
        item1 = MathTex(r\"...\", font_size=48, color=WHITE, tex_template=LATEX_TPL)
        self.play(Write(item1), run_time=1.5)
        self.wait(0.5)

        # 拆解分析（不同颜色）
        part1 = MathTex(r\"...\", font_size=44, color=\"#ff6b6b\", tex_template=LATEX_TPL)
        part2 = MathTex(r\"...\", font_size=44, color=\"#4ecdc4\", tex_template=LATEX_TPL)
        parts = VGroup(part1, part2).arrange(RIGHT, buff=0.3)
        self.play(TransformMatchingShapes(item1, parts), run_time=1.5)
        self.wait(0.5)

        # 框选重点
        box = SurroundingRectangle(part1, color=\"#ffd93d\", buff=0.2, stroke_width=4)
        self.play(Create(box))
        self.play(part1.animate.scale(1.2).set_color(\"#ff4444\"), run_time=0.4)
        self.play(part1.animate.scale(1/1.2).set_color(\"#ff6b6b\"), run_time=0.4)
        self.wait(0.5)

        # 答案揭晓
        answer = MathTex(r\"\\text{答案}\", font_size=60, color=GOLD, tex_template=LATEX_TPL)
        self.play(Write(answer), run_time=1)
        # 脉冲闪烁
        for _ in range(2):
            self.play(answer.animate.scale(1.15), run_time=0.25)
            self.play(answer.animate.scale(1/1.15), run_time=0.25)
        self.wait(2)
```

# Manim 速查
- 图形: Rectangle(height=3,width=5), Square(side_length=2), Circle(radius=1), Triangle(), Star(n=5), Polygon(p1,p2,p3,p4)
- 颜色: RED,BLUE,GREEN,YELLOW,ORANGE,PURPLE,WHITE,GOLD,PINK,TEAL,GRAY, 或自定义\"#ff6b6b\"
- 动画: Write, Create, FadeIn(obj,shift=UP), FadeOut, GrowFromCenter, DrawBorderThenFill, TransformMatchingShapes
- 强调: obj.animate.scale(1.2).set_color(RED), SurroundingRectangle(obj,color=YELLOW), Indicate(obj)
- 布局: VGroup(*objs).arrange(RIGHT,buff=0.3), obj.next_to(other,DOWN,buff=0.5), obj.to_edge(UP)
- 其他: self.wait(1), self.play(...), Brace(obj,direction), Arrow(start,end)
"""

    def __init__(self, api_key: str, model: str, base_url: str = ""):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url

    def generate_manim_code(self, description: str, image_path: str = None) -> str:
        raise NotImplementedError

    def _extract_code(self, text: str) -> str:
        """从 AI 响应中提取 Python 代码"""
        if "```python" in text:
            start = text.index("```python") + len("```python")
            end = text.index("```", start)
            return text[start:end].strip()
        elif "```" in text:
            start = text.index("```") + 3
            end = text.index("```", start)
            return text[start:end].strip()
        return text.strip()

    def _analyze_image(self, image_path: str) -> str:
        """用 Pillow 分析图片，返回文字描述（给不支持视觉的模型用）"""
        try:
            from PIL import Image
        except ImportError:
            return ""

        img = Image.open(image_path)
        w, h = img.size
        # 缩放到小尺寸分析颜色
        small = img.resize((10, 10))
        colors = list(small.getdata())

        # 统计主要颜色
        from collections import Counter
        color_counts = Counter(colors)
        top_colors = color_counts.most_common(5)

        # RGB 到颜色名
        def rgb_name(rgb):
            r, g, b = rgb[:3] if len(rgb) > 3 else rgb
            if r > 200 and g > 200 and b > 200:
                return "白色"
            if r < 50 and g < 50 and b < 50:
                return "黑色"
            if r > g and r > b:
                return "红色调" if r - g > 50 else "橙色调"
            if g > r and g > b:
                return "绿色调"
            if b > r and b > g:
                return "蓝色调"
            if r > 150 and g > 150 and b < 100:
                return "黄色调"
            if r < 100 and g < 100 and b < 100:
                return "深灰色"
            if r > 180 and g > 180 and b > 180:
                return "浅灰色"
            return f"RGB({r},{g},{b})"

        color_desc = ", ".join(
            f"{rgb_name(c)}占{int(cnt/100*100)}%"
            for c, cnt in top_colors
        )

        return (
            f"\n[系统分析 — 用户上传了一张参考图片: "
            f"尺寸{w}x{h}, 主要颜色: {color_desc}]"
        )

    def _add_image_analysis(self, description: str, image_path: str) -> str:
        """将图片分析结果添加到描述中"""
        analysis = self._analyze_image(image_path)
        if analysis:
            return description + analysis
        return description + "\n[用户上传了参考图片，请根据文字描述生成动画]"

    def _fallback_code(self, description: str, reason: str = "") -> str:
        """当 API 不可用时的回退模板"""
        warn = f"API 不可用: {reason}" if reason else "API 不可用（openai 库未安装或 API 连接失败）"
        return f'''"""⚠ {warn} — 这是离线模板，非 AI 生成"""
from manim import *
# ╔══════════════════════════════════════════════════════╗
# ║  ⚠ 离线模板 — 非 AI 生成                            ║
# ║  原因: {warn:<44} ║
# ║  解决: 运行 check_env.bat 诊断 → install.bat 修复   ║
# ╚══════════════════════════════════════════════════════╝

class GeneratedScene(Scene):
    def construct(self):
        title = Text("⚠ 离线模板", font_size=48, color=RED)
        tip = Text("API 未连接，请运行 install.bat", font_size=24, color=GRAY)
        VGroup(title, tip).arrange(DOWN, buff=0.5)
        self.play(Write(title), Write(tip))
        self.wait(3)
'''


class OpenAICompatibleClient(BaseAIClient):
    """
    OpenAI 兼容客户端
    支持: DeepSeek, Zhipu GLM, SiliconFlow, OpenAI, 自定义服务
    """

    def generate_manim_code(self, description: str, image_path: str = None) -> str:
        try:
            from openai import OpenAI
        except ImportError:
            return self._fallback_code(description, reason="openai 库未安装，请运行 install.bat")

        client = OpenAI(api_key=self.api_key, base_url=self.base_url)

        has_image = image_path and os.path.exists(image_path)
        messages = [
            {"role": "system", "content": self.SYSTEM_PROMPT},
            {"role": "user", "content": self._build_user_content(description, image_path)},
        ]

        try:
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=4096,
                temperature=0.7,
            )
            text = response.choices[0].message.content
            return self._extract_code(text)
        except Exception as e:
            error_str = str(e)

            # 如果是图片不被支持的错，自动降级为纯文本
            if has_image and ("image_url" in error_str or "image" in error_str.lower()):
                print(f"[INFO] Model {self.model} doesn't support images, "
                      f"falling back to text-only with image analysis...")
                fallback_desc = self._add_image_analysis(description, image_path)
                messages = [
                    {"role": "system", "content": self.SYSTEM_PROMPT},
                    {"role": "user", "content": fallback_desc},
                ]
                response = client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=4096,
                    temperature=0.7,
                )
                text = response.choices[0].message.content
                return self._extract_code(text)

            # system role 不支持
            if "system" in error_str.lower():
                combined = f"{self.SYSTEM_PROMPT}\n\n用户请求：{description}"
                if has_image:
                    combined = self._add_image_analysis(combined, image_path)
                response = client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": combined}],
                    max_tokens=4096,
                    temperature=0.7,
                )
                text = response.choices[0].message.content
                return self._extract_code(text)

            raise RuntimeError(f"API 调用失败: {e}")

    def _build_user_content(self, description: str, image_path: str = None):
        """构建用户消息（支持多模态图片）"""
        content = []

        if image_path and os.path.exists(image_path):
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode("utf-8")

            ext = Path(image_path).suffix.lower()
            mime_map = {".png": "image/png", ".jpg": "image/jpeg",
                        ".jpeg": "image/jpeg", ".gif": "image/gif",
                        ".webp": "image/webp"}
            media_type = mime_map.get(ext, "image/png")

            content.append({
                "type": "image_url",
                "image_url": {"url": f"data:{media_type};base64,{image_data}"},
            })

        content.append({
            "type": "text",
            "text": f"请根据以下描述生成 Manim 动画代码：\n\n{description}",
        })

        return content


class AnthropicClient(BaseAIClient):
    """Anthropic Claude API 客户端（付费备用）"""

    def generate_manim_code(self, description: str, image_path: str = None) -> str:
        try:
            import anthropic
        except ImportError:
            return self._fallback_code(description, reason="anthropic 库未安装，请运行 install.bat")

        client = anthropic.Anthropic(api_key=self.api_key)

        content = []
        if image_path and os.path.exists(image_path):
            with open(image_path, "rb") as f:
                image_data = base64.b64encode(f.read()).decode("utf-8")
            ext = Path(image_path).suffix.lower()
            mime_map = {".png": "image/png", ".jpg": "image/jpeg",
                        ".jpeg": "image/jpeg", ".gif": "image/gif",
                        ".webp": "image/webp"}
            content.append({
                "type": "image",
                "source": {"type": "base64", "media_type": mime_map.get(ext, "image/png"),
                           "data": image_data},
            })
        content.append({
            "type": "text",
            "text": f"请根据以下描述生成 Manim 动画代码：\n\n{description}",
        })

        try:
            response = client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=self.SYSTEM_PROMPT,
                messages=[{"role": "user", "content": content}],
            )
            return self._extract_code(response.content[0].text)
        except Exception as e:
            raise RuntimeError(f"Anthropic API 调用失败: {e}")


class OllamaClient(OpenAICompatibleClient):
    """Ollama 本地模型客户端（完全免费，本地运行）"""

    def __init__(self, api_key: str, model: str, base_url: str = ""):
        url = base_url or "http://localhost:11434/v1"
        super().__init__("ollama", model, url)  # Ollama 不需要真实的 key

    def generate_manim_code(self, description: str, image_path: str = None) -> str:
        """Ollama 特殊处理：可能不支持图片"""
        if image_path:
            # Ollama 本地模型大多不支持视觉，仅用文字描述
            description = f"{description}\n（注意：用户上传了参考图片但当前本地模型不支持图片输入，请根据文字描述生成）"
        return super().generate_manim_code(description, None)
