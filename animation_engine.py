"""
动画引擎 - 生成、渲染和播放 Manim 动画
"""

import os
import subprocess
import tempfile
import uuid
from pathlib import Path

from config_manager import ConfigManager
from ai_client import AIClient


class AnimationEngine:
    """动画引擎 - 管理动画的生成和渲染流程"""

    def __init__(self, config: ConfigManager):
        self.config = config
        self.current_code = ""
        self.current_video_path = ""
        self._ai_client = None

    def _get_ai_client(self) -> AIClient:
        """获取或创建 AI 客户端"""
        if not self.config.is_configured():
            raise ValueError("请先在设置中配置 API 密钥")

        if self._ai_client is None:
            provider = self.config.api_provider
            self._ai_client = AIClient.create(
                provider=provider,
                api_key=self.config.get_provider_key(provider),
                model=self.config.get_provider_model(provider),
                base_url=self.config.api_base_url,
            )
        return self._ai_client

    def generate_code(self, description: str, image_path: str = None) -> str:
        """
        根据描述生成 Manim 代码

        Args:
            description: 用户对动画的文字描述
            image_path: 可选的上传图片路径

        Returns:
            生成的 Manim Python 代码
        """
        client = self._get_ai_client()
        code = client.generate_manim_code(description, image_path)
        self.current_code = code
        return code

    def render(self, code: str = None, quality: str = "l") -> str:
        """
        渲染 Manim 动画

        Args:
            code: Manim Python 代码（为 None 时使用上次生成的代码）
            quality: 渲染质量 "l"=480p, "m"=720p, "h"=1080p, "k"=4K

        Returns:
            渲染后的视频文件路径
        """
        if code is not None:
            self.current_code = code

        if not self.current_code:
            raise ValueError("没有可渲染的代码，请先生成动画代码")

        # 检查代码用到了 MathTex 但 LaTeX 是否可用
        if "MathTex" in self.current_code or "Tex(" in self.current_code:
            if not self.check_latex():
                raise RuntimeError(
                    "此动画使用了数学公式 (MathTex)，但系统未安装 LaTeX。\n\n"
                    "请在 GUI 中点击：工具 → 安装 MiKTeX\n"
                    "或手动下载: https://miktex.org/download"
                )

        # 自动补全常见缺失的 import + LaTeX 模板
        code_to_render = self.current_code
        if "from manim import *" in code_to_render:
            insert_pos = code_to_render.index("from manim import *") + len("from manim import *")
            injections = []

            if "np." in code_to_render and "import numpy" not in code_to_render:
                injections.append("import numpy as np")

            # MathTex/Tex 用了但没导入模板 → 自动注入
            if ("MathTex" in code_to_render or "Tex(" in code_to_render):
                if "from tex_setup import LATEX_TPL" not in code_to_render \
                   and "LATEX_TPL" not in code_to_render:
                    injections.append("from tex_setup import LATEX_TPL")

            if injections:
                code_to_render = (
                    code_to_render[:insert_pos]
                    + "\n" + "\n".join(injections)
                    + code_to_render[insert_pos:]
                )

        # 确保输出目录存在且可写
        output_dir = Path(self.config.output_dir)
        try:
            output_dir.mkdir(parents=True, exist_ok=True)
            # 测试写入权限
            test = output_dir / ".test"
            test.write_text("")
            test.unlink()
        except (PermissionError, OSError) as e:
            # 回退到临时目录
            import tempfile
            output_dir = Path(tempfile.gettempdir()) / "manim_animations"
            output_dir.mkdir(parents=True, exist_ok=True)

        # 将代码写入临时文件
        scene_file = output_dir / f"scene_{uuid.uuid4().hex[:8]}.py"
        with open(scene_file, "w", encoding="utf-8") as f:
            f.write(code_to_render)

        # 把 tex_setup.py 也复制到输出目录，确保 manim 能 import
        import shutil
        tex_setup_src = Path(__file__).parent / "tex_setup.py"
        tex_setup_dst = output_dir / "tex_setup.py"
        if tex_setup_src.exists() and "from tex_setup import" in code_to_render:
            shutil.copy2(tex_setup_src, tex_setup_dst)

        # 运行 manim 渲染
        # manim -ql scene.py GeneratedScene
        cmd = [
            "manim",
            f"-q{quality}",
            str(scene_file),
            "GeneratedScene",
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",     # 强制 UTF-8 避免 Windows GBK 乱码
                errors="replace",
                cwd=str(output_dir),
                timeout=300,
            )

            if result.returncode != 0:
                error_msg = result.stderr or result.stdout
                # 尝试从输出中找到视频路径
                video_path = self._find_video_in_output(result.stdout)
                if video_path and os.path.exists(video_path):
                    self.current_video_path = video_path
                    return video_path
                # 兜底查找
                video_path = self._find_video_by_glob(output_dir)
                if video_path:
                    self.current_video_path = video_path
                    return video_path
                raise RuntimeError(f"Manim 渲染失败:\n{error_msg[-500:]}")

            video_path = self._find_video_in_output(result.stdout)
            if video_path and os.path.exists(video_path):
                self.current_video_path = video_path
                return video_path

            # 兜底：遍历目录查找 mp4 文件
            video_path = self._find_video_by_glob(output_dir)
            if video_path:
                self.current_video_path = video_path
                return video_path

            raise RuntimeError(f"渲染完成但未找到输出视频。输出:\n{result.stdout[-500:]}")

        except subprocess.TimeoutExpired:
            raise RuntimeError("渲染超时（超过 5 分钟），请简化动画")

    def _find_video_in_output(self, output: str) -> str:
        """从 manim 输出中查找视频文件路径"""
        for line in output.split("\n"):
            if "File ready at" in line:
                path = line.split("File ready at")[-1].strip().strip("'").strip('"')
                if os.path.exists(path):
                    return path
            # 新版 manim 格式: "Writing to: path"
            if "Writing to:" in line or "writing to:" in line.lower():
                path = line.split(":", 1)[-1].strip().strip("'").strip('"')
                if os.path.exists(path):
                    return path
        return ""

    def _find_video_by_glob(self, scene_dir: Path) -> str:
        """从场景目录中查找生成的视频文件"""
        mp4_files = list(scene_dir.rglob("*.mp4"))
        if mp4_files:
            # 返回最新的
            mp4_files.sort(key=lambda p: p.stat().st_mtime, reverse=True)
            return str(mp4_files[0])
        return ""

    def play(self, video_path: str = None):
        """在默认播放器中打开视频"""
        if video_path is None:
            video_path = self.current_video_path

        if not video_path or not os.path.exists(video_path):
            raise ValueError("视频文件不存在，请先渲染动画")

        os.startfile(video_path)

    @staticmethod
    def check_latex() -> bool:
        """检测 LaTeX (xelatex) 是否可用"""
        try:
            r = subprocess.run(
                ["xelatex", "--version"],
                capture_output=True, timeout=10,
            )
            return r.returncode == 0
        except Exception:
            return False

    def check_manim_installed(self) -> bool:
        """检查 manim 是否已安装"""
        try:
            result = subprocess.run(
                ["manim", "--version"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            return result.returncode == 0
        except (FileNotFoundError, subprocess.TimeoutExpired):
            return False

    # 国内 PyPI 镜像源
    MIRRORS = [
        "https://pypi.tuna.tsinghua.edu.cn/simple",   # 清华
        "https://mirrors.aliyun.com/pypi/simple",      # 阿里云
        "https://pypi.mirrors.ustc.edu.cn/simple",     # 中科大
    ]

    @staticmethod
    def install_manim(progress_callback=None):
        """安装 manim（优先使用国内镜像）"""
        import sys

        for mirror in AnimationEngine.MIRRORS:
            try:
                if progress_callback:
                    progress_callback(f"尝试镜像: {mirror}")
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "install", "-i", mirror, "manim"],
                    capture_output=True,
                    text=True,
                    timeout=300,
                )
                if result.returncode == 0:
                    if progress_callback:
                        progress_callback("安装成功!")
                    return True
            except subprocess.TimeoutExpired:
                if progress_callback:
                    progress_callback(f"镜像 {mirror} 超时，尝试下一个...")
                continue

        # 回退到默认 PyPI
        if progress_callback:
            progress_callback("尝试默认 PyPI...")
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "manim"],
                capture_output=True,
                text=True,
                timeout=300,
            )
            if result.returncode == 0:
                return True
        except subprocess.TimeoutExpired:
            pass

        return False
