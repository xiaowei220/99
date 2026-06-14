"""
AI 动画生成器 - 主入口
========================
类似 Manim 的 AI 驱动动画生成工具。
输入文字描述或上传图片，自动生成 Manim 动画代码并渲染为视频。

使用方式：
    python main.py          # 启动 GUI
    python main.py --cli    # 命令行模式（开发中）
"""

import sys
import os
import subprocess

# 修复 Windows 中文版 GBK 编码问题
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass


def check_python_version():
    """检查 Python 版本"""
    if sys.version_info < (3, 8):
        print("[X] 需要 Python 3.8 或更高版本")
        print(f"    当前版本: {sys.version}")
        sys.exit(1)


def check_and_install_dependencies():
    """检查并安装依赖"""
    print("=" * 60)
    print("  AI 动画生成器 - 启动中...")
    print("=" * 60)
    print()

    missing = []
    required = {
        "PIL": "Pillow",
        "manim": "manim",
    }

    for module, package in required.items():
        try:
            if module == "PIL":
                from PIL import Image  # noqa
            else:
                __import__(module)
            print(f"  [OK] {package} 已安装")
        except ImportError:
            print(f"  [!!] {package} 未安装")
            missing.append(package)

    # 国内镜像源
    MIRRORS = [
        "https://pypi.tuna.tsinghua.edu.cn/simple",
        "https://mirrors.aliyun.com/pypi/simple",
        "https://pypi.mirrors.ustc.edu.cn/simple",
    ]

    if missing:
        print()
        print(f"发现 {len(missing)} 个缺失的依赖: {', '.join(missing)}")
        print()
        response = input("是否现在安装？ [Y/n]: ").strip().lower()
        if response in ("", "y", "yes"):
            print()
            print("正在安装依赖（使用国内镜像加速）...")
            for package in missing:
                installed = False
                for mirror in MIRRORS:
                    print(f"  安装 {package}（镜像: {mirror}）...")
                    try:
                        result = subprocess.run(
                            [sys.executable, "-m", "pip", "install", "-i", mirror, package],
                            capture_output=True,
                            text=True,
                            timeout=300,
                        )
                        if result.returncode == 0:
                            print(f"  [OK] {package} 安装成功")
                            installed = True
                            break
                        else:
                            print(f"    镜像失败，尝试下一个...")
                    except subprocess.TimeoutExpired:
                        print(f"    镜像超时，尝试下一个...")
                        continue

                if not installed:
                    print(f"    回退到默认 PyPI...")
                    try:
                        result = subprocess.run(
                            [sys.executable, "-m", "pip", "install", package],
                            capture_output=True,
                            text=True,
                            timeout=300,
                        )
                        if result.returncode == 0:
                            print(f"  [OK] {package} 安装成功")
                            installed = True
                    except subprocess.TimeoutExpired:
                        pass

                if not installed:
                    print(f"  [X] {package} 安装失败")
                    print()
                    print("请手动运行:")
                    print(f"  pip install -i https://pypi.tuna.tsinghua.edu.cn/simple {' '.join(missing)}")
                    return False

            # 验证安装
            for package in missing:
                try:
                    if package == "Pillow":
                        from PIL import Image  # noqa
                    else:
                        __import__(package)
                except ImportError:
                    print(f"  [X] {package} 安装后仍无法导入，请检查")
                    return False
            print()
            print("[OK] 所有依赖已安装")
            return True
        else:
            print()
            print("请手动运行以下命令安装依赖：")
            print(f"  pip install -i https://pypi.tuna.tsinghua.edu.cn/simple {' '.join(missing)}")
            return False

    print()
    print("[OK] 所有依赖已就绪")
    return True


def main():
    """主入口"""
    check_python_version()

    # 命令行模式（简易）
    if len(sys.argv) > 1 and sys.argv[1] == "--cli":
        print("命令行模式暂未实现，请使用 GUI 模式。")
        print("运行: python main.py")
        return

    # 检查依赖
    if not check_and_install_dependencies():
        print()
        input("按 Enter 键退出...")
        return

    # 启动 GUI
    from config_manager import ConfigManager
    from gui_app import AnimationGeneratorApp

    config = ConfigManager()
    app = AnimationGeneratorApp(config)
    app.run()


if __name__ == "__main__":
    main()
