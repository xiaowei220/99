"""
动画生成器 GUI - 基于 tkinter 的图形界面
"""

import os
import sys
import time
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from pathlib import Path

# 尝试导入 PIL 用于图片显示
try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

from config_manager import ConfigManager
from animation_engine import AnimationEngine
from presets import get_all_presets, get_presets_by_category


class AnimationGeneratorApp:
    """动画生成器主应用"""

    def __init__(self, config: ConfigManager):
        self.config = config
        self.engine = AnimationEngine(config)
        self.root = tk.Tk()
        self.root.title("AI 动画生成器 - Animation Generator")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)

        # 变量
        self.current_image_path = tk.StringVar()
        self.status_text = tk.StringVar(value="就绪 - 请输入动画描述或选择预设")
        self.api_status_text = tk.StringVar(value=config.get_api_status_text())
        self.is_generating = False
        self.is_rendering = False

        # 设置样式
        self._setup_styles()
        # 构建界面
        self._build_menu()
        self._build_ui()

        # 绑定关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    def _setup_styles(self):
        """设置 ttk 样式"""
        self.style = ttk.Style()
        # 尝试使用现代主题
        try:
            self.style.theme_use("clam")
        except tk.TclError:
            pass

        # 配置颜色
        self.colors = {
            "bg": "#1e1e2e",
            "fg": "#cdd6f4",
            "accent": "#89b4fa",
            "accent2": "#a6e3a1",
            "warning": "#f9e2af",
            "error": "#f38ba8",
            "surface": "#313244",
            "surface2": "#45475a",
            "border": "#585b70",
        }

        self.root.configure(bg=self.colors["bg"])

        self.style.configure("TFrame", background=self.colors["bg"])
        self.style.configure("TLabel", background=self.colors["bg"], foreground=self.colors["fg"])
        self.style.configure("TButton", padding=8, font=("Microsoft YaHei", 10))
        self.style.configure("Accent.TButton", background=self.colors["accent"])
        self.style.configure("TNotebook", background=self.colors["bg"])
        self.style.configure("TNotebook.Tab", padding=[15, 8], font=("Microsoft YaHei", 10))

    def _build_menu(self):
        """构建菜单栏"""
        menubar = tk.Menu(self.root, bg=self.colors["surface"], fg=self.colors["fg"],
                          activebackground=self.colors["surface2"], activeforeground=self.colors["fg"])

        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0,
                            bg=self.colors["surface"], fg=self.colors["fg"],
                            activebackground=self.colors["surface2"])
        file_menu.add_command(label="保存代码...", command=self._save_code)
        file_menu.add_command(label="加载代码...", command=self._load_code)
        file_menu.add_separator()
        file_menu.add_command(label="打开输出目录", command=self._open_output_dir)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self._on_close)
        menubar.add_cascade(label="文件", menu=file_menu)

        # 设置菜单
        settings_menu = tk.Menu(menubar, tearoff=0,
                                bg=self.colors["surface"], fg=self.colors["fg"],
                                activebackground=self.colors["surface2"])
        settings_menu.add_command(label="API 设置...", command=self._open_settings)
        settings_menu.add_command(label="输出目录设置...", command=self._set_output_dir)
        menubar.add_cascade(label="设置", menu=settings_menu)

        # 工具菜单
        tools_menu = tk.Menu(menubar, tearoff=0,
                             bg=self.colors["surface"], fg=self.colors["fg"],
                             activebackground=self.colors["surface2"])
        tools_menu.add_command(label="检查环境状态", command=self._check_environment)
        tools_menu.add_separator()
        tools_menu.add_command(label="安装 / 重装 Manim", command=self._install_manim)
        tools_menu.add_command(label="安装 MiKTeX (LaTeX公式)", command=self._install_miktex_gui)
        menubar.add_cascade(label="工具", menu=tools_menu)

        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0,
                            bg=self.colors["surface"], fg=self.colors["fg"],
                            activebackground=self.colors["surface2"])
        help_menu.add_command(label="使用说明", command=self._show_help)
        help_menu.add_command(label="关于", command=self._show_about)
        menubar.add_cascade(label="帮助", menu=help_menu)

        self.root.config(menu=menubar)

    def _build_ui(self):
        """构建主界面"""
        # 主容器
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # === 顶部: API 状态 + 标题 ===
        top_bar = ttk.Frame(main_frame)
        top_bar.pack(fill=tk.X, pady=(0, 8))

        title_label = tk.Label(
            top_bar, text="AI 动画生成器",
            font=("Microsoft YaHei", 18, "bold"),
            bg=self.colors["bg"], fg=self.colors["accent"],
        )
        title_label.pack(side=tk.LEFT)

        # ★ 右上角：当前模型状态（醒目显示）
        api_status_frame = tk.Frame(top_bar, bg=self.colors["bg"])
        api_status_frame.pack(side=tk.RIGHT, padx=10)

        self.api_status_label = tk.Label(
            api_status_frame, textvariable=self.api_status_text,
            font=("Microsoft YaHei", 10, "bold"),
            bg=self.colors["surface"],
            fg=self.colors["accent2"] if self.config.is_configured() else self.colors["warning"],
            padx=12, pady=4,
            relief=tk.FLAT,
        )
        self.api_status_label.pack(side=tk.RIGHT)

        # === 中间: 左右分栏 ===
        content = ttk.Frame(main_frame)
        content.pack(fill=tk.BOTH, expand=True)

        # 左右分栏权重
        content.columnconfigure(0, weight=1)  # 左侧输入区
        content.columnconfigure(1, weight=1)  # 右侧代码/预览区
        content.rowconfigure(0, weight=1)

        # === 左侧面板 ===
        left_panel = self._build_left_panel(content)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5))

        # === 右侧面板 ===
        right_panel = self._build_right_panel(content)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(5, 0))

        # === 底部: 状态栏 + 进度条 ===
        bottom_bar = ttk.Frame(main_frame)
        bottom_bar.pack(fill=tk.X, pady=(8, 0))

        self.progress = ttk.Progressbar(bottom_bar, mode="indeterminate")
        self.progress.pack(fill=tk.X, pady=(0, 4))

        status_bar = tk.Label(
            bottom_bar, textvariable=self.status_text,
            font=("Microsoft YaHei", 9),
            bg=self.colors["surface"], fg=self.colors["fg"],
            anchor=tk.W, padx=10, pady=4,
        )
        status_bar.pack(fill=tk.X)

    def _build_left_panel(self, parent):
        """构建左侧输入面板"""
        notebook = ttk.Notebook(parent)
        # 注意：不在这里 pack/grid，由调用方用 grid 放置

        # === Tab 1: 文字输入 ===
        text_tab = ttk.Frame(notebook, padding=10)
        notebook.add(text_tab, text="📝 文字输入")

        # 描述标签
        desc_label = tk.Label(
            text_tab, text="描述你想要的动画效果：",
            font=("Microsoft YaHei", 12, "bold"),
            bg=self.colors["bg"], fg=self.colors["fg"],
            anchor=tk.W,
        )
        desc_label.pack(fill=tk.X, pady=(0, 5))

        # 提示文字
        hint = tk.Label(
            text_tab,
            text="示例：画一个圆从左边移动到右边，同时改变颜色从红色到蓝色。最后展示一个数学公式 E=mc²。",
            font=("Microsoft YaHei", 9),
            bg=self.colors["bg"], fg=self.colors["border"],
            anchor=tk.W, wraplength=450, justify=tk.LEFT,
        )
        hint.pack(fill=tk.X, pady=(0, 8))

        # 描述输入框
        self.description_text = scrolledtext.ScrolledText(
            text_tab,
            height=8,
            font=("Consolas", 11),
            bg=self.colors["surface"],
            fg=self.colors["fg"],
            insertbackground=self.colors["fg"],
            relief=tk.FLAT,
            borderwidth=1,
            wrap=tk.WORD,
        )
        self.description_text.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        # 上传图片按钮
        img_frame = ttk.Frame(text_tab)
        img_frame.pack(fill=tk.X, pady=(0, 8))

        upload_btn = tk.Button(
            img_frame, text="📷 上传图片（可选）",
            font=("Microsoft YaHei", 10),
            bg=self.colors["surface2"], fg=self.colors["fg"],
            activebackground=self.colors["accent"], activeforeground=self.colors["bg"],
            relief=tk.FLAT, cursor="hand2",
            padx=12, pady=6,
            command=self._upload_image,
        )
        upload_btn.pack(side=tk.LEFT)

        clear_img_btn = tk.Button(
            img_frame, text="清除图片",
            font=("Microsoft YaHei", 9),
            bg=self.colors["error"], fg=self.colors["bg"],
            activebackground=self.colors["warning"],
            relief=tk.FLAT, cursor="hand2",
            padx=8, pady=4,
            command=self._clear_image,
        )
        clear_img_btn.pack(side=tk.LEFT, padx=8)

        self.img_label = tk.Label(
            img_frame, text="未选择图片",
            font=("Microsoft YaHei", 9),
            bg=self.colors["bg"], fg=self.colors["border"],
        )
        self.img_label.pack(side=tk.LEFT, padx=8)

        # 生成按钮
        generate_btn = tk.Button(
            text_tab, text="✨ 生成动画代码",
            font=("Microsoft YaHei", 12, "bold"),
            bg=self.colors["accent"], fg=self.colors["bg"],
            activebackground=self.colors["accent2"],
            relief=tk.FLAT, cursor="hand2",
            padx=20, pady=10,
            command=self._generate_code,
        )
        generate_btn.pack(fill=tk.X, pady=(0, 8))

        # === Tab 2: 预设模板 ===
        preset_tab = ttk.Frame(notebook, padding=10)
        notebook.add(preset_tab, text="🎬 预设模板")

        preset_label = tk.Label(
            preset_tab, text="选择一个预设动画模板：",
            font=("Microsoft YaHei", 12, "bold"),
            bg=self.colors["bg"], fg=self.colors["fg"],
            anchor=tk.W,
        )
        preset_label.pack(fill=tk.X, pady=(0, 8))

        # 按分类显示预设
        categories = get_presets_by_category()
        for cat_name, presets in categories.items():
            cat_frame = ttk.Frame(preset_tab)
            cat_frame.pack(fill=tk.X, pady=(0, 8))

            cat_label = tk.Label(
                cat_frame, text=f"▸ {cat_name}",
                font=("Microsoft YaHei", 10, "bold"),
                bg=self.colors["bg"], fg=self.colors["accent2"],
                anchor=tk.W,
            )
            cat_label.pack(fill=tk.X)

            for preset in presets:
                preset_btn = tk.Button(
                    cat_frame, text=f"  {preset['name']}",
                    font=("Microsoft YaHei", 9),
                    bg=self.colors["surface"], fg=self.colors["fg"],
                    activebackground=self.colors["accent"], activeforeground=self.colors["bg"],
                    relief=tk.FLAT, cursor="hand2",
                    anchor=tk.W, padx=16, pady=4,
                    command=lambda p=preset: self._load_preset(p),
                )
                preset_btn.pack(fill=tk.X, pady=1)

        return notebook

    def _build_right_panel(self, parent):
        """构建右侧代码和操作面板"""
        frame = ttk.Frame(parent)
        # 注意：不在这里 pack/grid，由调用方用 grid 放置

        # 代码标签
        code_label = tk.Label(
            frame, text="生成的 Manim 代码（可编辑）：",
            font=("Microsoft YaHei", 12, "bold"),
            bg=self.colors["bg"], fg=self.colors["fg"],
            anchor=tk.W,
        )
        code_label.pack(fill=tk.X, pady=(0, 5))

        # 代码编辑区
        self.code_text = scrolledtext.ScrolledText(
            frame,
            height=20,
            font=("Consolas", 11),
            bg=self.colors["surface"],
            fg=self.colors["fg"],
            insertbackground=self.colors["fg"],
            relief=tk.FLAT,
            borderwidth=1,
            wrap=tk.NONE,
        )
        self.code_text.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        # 水平滚动条
        h_scroll = ttk.Scrollbar(frame, orient=tk.HORIZONTAL, command=self.code_text.xview)
        h_scroll.pack(fill=tk.X, pady=(0, 8))
        self.code_text.configure(xscrollcommand=h_scroll.set)

        # 按钮行
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(0, 8))

        render_btn = tk.Button(
            btn_frame, text="🎬 渲染动画",
            font=("Microsoft YaHei", 12, "bold"),
            bg=self.colors["accent2"], fg=self.colors["bg"],
            activebackground="#40a02b",
            relief=tk.FLAT, cursor="hand2",
            padx=16, pady=10,
            command=self._render_animation,
        )
        render_btn.pack(side=tk.LEFT, fill=tk.X, expand=True)

        play_btn = tk.Button(
            btn_frame, text="▶ 播放视频",
            font=("Microsoft YaHei", 11),
            bg=self.colors["surface2"], fg=self.colors["fg"],
            activebackground=self.colors["accent"],
            relief=tk.FLAT, cursor="hand2",
            padx=12, pady=10,
            command=self._play_video,
        )
        play_btn.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

        # 渲染质量选项
        quality_frame = ttk.Frame(frame)
        quality_frame.pack(fill=tk.X)

        tk.Label(
            quality_frame, text="渲染质量:",
            font=("Microsoft YaHei", 9),
            bg=self.colors["bg"], fg=self.colors["fg"],
        ).pack(side=tk.LEFT)

        self.quality_var = tk.StringVar(value="l")
        qualities = [("低 (480p 快速)", "l"), ("中 (720p)", "m"), ("高 (1080p)", "h"), ("4K", "k")]
        for text, val in qualities:
            ttk.Radiobutton(
                quality_frame, text=text, value=val, variable=self.quality_var,
            ).pack(side=tk.LEFT, padx=5)

        return frame

    # ===== 事件处理 =====

    def _upload_image(self):
        """上传图片"""
        file_path = filedialog.askopenfilename(
            title="选择图片",
            filetypes=[
                ("图片文件", "*.png *.jpg *.jpeg *.gif *.webp *.bmp"),
                ("所有文件", "*.*"),
            ],
        )
        if file_path:
            self.current_image_path.set(file_path)
            filename = Path(file_path).name
            self.img_label.configure(text=f"📷 {filename}", fg=self.colors["accent2"])
            self._set_status(f"已选择图片: {filename}")

    def _clear_image(self):
        """清除已上传的图片"""
        self.current_image_path.set("")
        self.img_label.configure(text="未选择图片", fg=self.colors["border"])
        self._set_status("已清除图片")

    def _load_preset(self, preset):
        """加载预设模板"""
        self.code_text.delete(1.0, tk.END)
        self.code_text.insert(1.0, preset["code"])
        # 同时把描述填入输入框
        self.description_text.delete(1.0, tk.END)
        self.description_text.insert(1.0, preset["description"])
        self._set_status(f"已加载预设: {preset['name']}")

    def _generate_code(self):
        """生成动画代码"""
        if self.is_generating:
            return

        description = self.description_text.get(1.0, tk.END).strip()
        if not description:
            messagebox.showwarning("提示", "请输入动画描述")
            return

        if not self.config.is_configured():
            result = messagebox.askyesno(
                "未配置 API",
                "尚未配置 AI API 密钥。\n\n是否现在打开设置进行配置？\n\n"
                "支持的 API:\n"
                "  • Anthropic Claude (推荐)\n"
                "  • OpenAI (GPT-4o)\n\n"
                "（你也可以使用「预设模板」标签页中的内置动画，无需 API）"
            )
            if result:
                self._open_settings()
            return

        self.is_generating = True
        self.progress.start(10)  # 10ms 间隔，确保动画可见
        self._set_status("正在调用 AI 生成动画代码...（可能需要 10-30 秒）")

        image_path = self.current_image_path.get() or None

        # 计时器：每秒更新状态，让用户看到进度
        gen_start = time.time()

        def update_timer():
            if not self.is_generating:
                return
            elapsed = int(time.time() - gen_start)
            self._set_status(f"正在生成动画代码... 已等待 {elapsed} 秒")
            self.root.after(1000, update_timer)

        self.root.after(1000, update_timer)

        def task():
            try:
                code = self.engine.generate_code(description, image_path)
                elapsed = time.time() - gen_start
                self.root.after(0, lambda: self._on_code_generated(code, elapsed))
            except Exception as e:
                self.root.after(0, lambda: self._on_generation_error(str(e)))

        threading.Thread(target=task, daemon=True).start()

    def _on_code_generated(self, code, elapsed=0):
        """代码生成成功的回调"""
        self.is_generating = False
        self.progress.stop()
        self.code_text.delete(1.0, tk.END)
        self.code_text.insert(1.0, code)

        # ★ 检测是否是离线模板
        if "离线模板" in code or "API 不可用" in code:
            self._set_status("✗ 警告：返回的是离线模板，非 AI 生成！请运行 check_env.bat 诊断")
            messagebox.showwarning(
                "⚠ 离线模板",
                "返回的是内置离线模板，不是 AI 生成的代码！\n\n"
                "可能原因：\n"
                "  1. openai 库未安装 → 双击 install.bat\n"
                "  2. API 密钥未配置 → 设置 → API 设置\n"
                "  3. 网络不通 → 检查代理/防火墙\n\n"
                "请运行 check_env.bat 诊断具体问题"
            )
        else:
            self._set_status(f"✓ 代码生成完成！（耗时 {elapsed:.0f} 秒）请检查代码后点击「渲染动画」")

    def _on_generation_error(self, error_msg):
        """代码生成失败的回调"""
        self.is_generating = False
        self.progress.stop()
        self._set_status(f"✗ 生成失败: {error_msg}")
        messagebox.showerror("生成失败", f"AI 代码生成失败：\n\n{error_msg}")

    def _render_animation(self):
        """渲染动画"""
        if self.is_rendering:
            return

        code = self.code_text.get(1.0, tk.END).strip()
        if not code:
            messagebox.showwarning("提示", "没有可渲染的代码")
            return

        # 检查 manim
        if not self.engine.check_manim_installed():
            result = messagebox.askyesno(
                "Manim 未安装",
                "检测到 Manim 未安装。是否现在安装？\n\n"
                "将执行: pip install manim\n"
                "安装可能需要几分钟。"
            )
            if result:
                self._install_manim()
            return

        # ★ 渲染前检查：代码用了 MathTex 但没装 LaTeX → 提示安装
        if ("MathTex" in code or "Tex(" in code) and not self._check_latex():
            result = messagebox.askyesnocancel(
                "建议安装 LaTeX",
                "你的代码使用了数学公式 (MathTex)，\n"
                "但系统未安装 LaTeX (MiKTeX)。\n\n"
                "━━ 安装好处 ━━\n"
                "  ✅ 精美数学排版（分数、根号、上下标）\n"
                "  ✅ 中文公式混排（如「次数 = 2」）\n"
                "  ✅ 免管理员权限，一键安装\n\n"
                "不安装也可渲染，公式用普通文字代替\n\n"
                "【是】一键安装（免管理员，约140MB）\n"
                "【否】打开官网手动下载\n"
                "【取消】跳过，用文字渲染"
            )
            if result is True:
                self._install_miktex_gui()
                return  # 装完再渲染
            if result is False:
                import webbrowser
                webbrowser.open("https://miktex.org/download")
                messagebox.showinfo("手动安装",
                                    "下载安装 MiKTeX 后重启程序即可。\n"
                                    "安装位置可选任意盘（如 D:\\MiKTeX）。")
                return
            # 取消 → 继续渲染（用文字，不装 LaTeX）

        self.is_rendering = True
        self.progress.start()
        quality = self.quality_var.get()
        self._set_status(f"正在渲染动画（质量: {quality}）...")

        def task():
            try:
                video_path = self.engine.render(code, quality)
                self.root.after(0, lambda: self._on_render_complete(video_path))
            except Exception as e:
                self.root.after(0, lambda: self._on_render_error(str(e)))

        threading.Thread(target=task, daemon=True).start()

    def _on_render_complete(self, video_path):
        """渲染完成"""
        self.is_rendering = False
        self.progress.stop()
        self._set_status(f"✓ 渲染完成！视频: {video_path}")

        if messagebox.askyesno("渲染完成", f"动画已渲染完成！\n\n{os.path.basename(video_path)}\n\n是否立即播放？"):
            try:
                self.engine.play(video_path)
            except Exception as e:
                messagebox.showerror("播放失败", str(e))

    def _on_render_error(self, error_msg):
        """渲染失败"""
        self.is_rendering = False
        self.progress.stop()
        self._set_status(f"✗ 渲染失败: {error_msg[:100]}")

        # 检测是否是 LaTeX 缺失
        if "LaTeX" in error_msg or "latex" in error_msg.lower() or "未安装" in error_msg:
            self._show_latex_install_prompt(error_msg)
        else:
            messagebox.showerror("渲染失败", f"动画渲染失败：\n\n{error_msg}")

    def _show_latex_install_prompt(self, error_msg=""):
        """LaTeX 未安装 — 显示引导对话框"""
        result = messagebox.askyesnocancel(
            "需要安装 LaTeX (MiKTeX)",
            "此动画使用了数学公式 (MathTex)，需要 LaTeX 才能渲染。\n\n"
            "安装 MiKTeX 的好处：\n"
            "  ✅  专业数学排版：分数、根号、上下标\n"
            "  ✅  公式和中文混排，效果精美\n"
            "  ✅  一次安装，永久使用\n\n"
            "不安装也能用：\n"
            "  公式会用普通文字代替，效果稍差\n\n"
            "是否现在安装 MiKTeX？\n"
            "（下载约 140MB，需要几分钟）\n\n"
            "选择「是」：自动下载安装\n"
            "选择「否」：打开官网手动下载\n"
            "选择「取消」：跳过（用文字渲染）"
        )
        if result is None:
            return
        if result:
            self._install_miktex_gui()
        else:
            import webbrowser
            webbrowser.open("https://miktex.org/download")
            messagebox.showinfo("手动安装",
                                "下载安装 MiKTeX 后，重启本程序即可使用。\n"
                                "安装时请勾选「Install for all users」。")

    def _play_video(self):
        """播放上次渲染的视频"""
        try:
            self.engine.play()
        except ValueError as e:
            messagebox.showwarning("提示", str(e))

    def _save_code(self):
        """保存代码到文件"""
        code = self.code_text.get(1.0, tk.END).strip()
        if not code:
            messagebox.showwarning("提示", "没有可保存的代码")
            return

        file_path = filedialog.asksaveasfilename(
            title="保存 Manim 代码",
            defaultextension=".py",
            filetypes=[("Python 文件", "*.py"), ("所有文件", "*.*")],
        )
        if file_path:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(code)
            self._set_status(f"代码已保存到: {file_path}")

    def _load_code(self):
        """从文件加载代码"""
        file_path = filedialog.askopenfilename(
            title="加载 Manim 代码",
            filetypes=[("Python 文件", "*.py"), ("所有文件", "*.*")],
        )
        if file_path:
            with open(file_path, "r", encoding="utf-8") as f:
                code = f.read()
            self.code_text.delete(1.0, tk.END)
            self.code_text.insert(1.0, code)
            self._set_status(f"已加载代码: {file_path}")

    def _open_output_dir(self):
        """打开输出目录"""
        output_dir = Path(self.config.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        os.startfile(str(output_dir))

    def _open_settings(self):
        """打开 API 设置对话框"""
        SettingsDialog(self.root, self.config, self._on_settings_changed)

    def _set_output_dir(self):
        """设置输出目录"""
        dir_path = filedialog.askdirectory(
            title="选择动画输出目录",
            initialdir=self.config.output_dir,
        )
        if dir_path:
            self.config.output_dir = dir_path
            self._set_status(f"输出目录已更改为: {dir_path}")

    def _on_settings_changed(self):
        """设置变更后的回调 — 更新右上角状态显示"""
        self.engine._ai_client = None  # 重置 AI 客户端，下次调用时用新配置
        self.api_status_text.set(self.config.get_api_status_text())
        # 同步更新颜色
        if self.config.is_configured():
            self.api_status_label.configure(
                bg=self.colors["surface"],
                fg=self.colors["accent2"],
            )
        else:
            self.api_status_label.configure(
                bg=self.colors["surface"],
                fg=self.colors["warning"],
            )

    def _check_environment(self):
        """检查完整环境状态"""
        lines = []
        # Python
        import sys as _sys
        lines.append(f"Python: {_sys.version_info.major}.{_sys.version_info.minor}.{_sys.version_info.micro}")

        # Manim
        if self.engine.check_manim_installed():
            lines.append("Manim: 已安装")
        else:
            lines.append("Manim: 未安装")

        # LaTeX
        latex_ok = self._check_latex()
        if latex_ok:
            lines.append("LaTeX (MiKTeX): 已安装, MathTex 可用")
        else:
            lines.append("LaTeX (MiKTeX): 未安装, 公式用 Text 渲染")
            lines.append("  提示: 工具 → 安装 MiKTeX 可启用漂亮公式")

        messagebox.showinfo("环境状态", "\n".join(lines))

    def _check_latex(self):
        """检测 LaTeX 是否可用"""
        import subprocess
        try:
            r = subprocess.run(
                ["xelatex", "--version"],
                capture_output=True, timeout=10,
            )
            return r.returncode == 0
        except Exception:
            return False

    def _install_miktex_gui(self):
        """GUI 引导安装 MiKTeX — 带详细好处说明和安装位置提示"""
        if self._check_latex():
            messagebox.showinfo("MiKTeX", "LaTeX 已安装，数学公式可用！")
            return

        result = messagebox.askyesnocancel(
            "安装 MiKTeX (LaTeX 数学排版引擎)",
            "━━━━ 安装好处 ━━━━\n\n"
            "  ✅  专业数学公式排版\n"
            "  ✅  中文公式混排 次数=2\n"
            "  ✅  一次安装永久使用\n\n"
            "━━━━ 安装说明 ━━━━\n"
            "  无需管理员权限！\n"
            "  下载约140MB，自动装到用户目录\n"
            "  不影响系统，随时可卸载\n\n"
            "选择：\n"
            "  【是】一键安装（免管理员）\n"
            "  【否】打开官网手动下载\n"
            "  【取消】暂不安装"
        )
        if result is None:
            return
        if result is False:
            import webbrowser
            webbrowser.open("https://miktex.org/download")
            messagebox.showinfo(
                "手动安装",
                "下载安装时选择「Only for me」\n"
                "就不需要管理员权限了。"
            )
            return

        self._set_status("正在下载 MiKTeX...")
        self.progress.start(10)

        def task():
            def cb(msg):
                self.root.after(0, lambda: self._set_status(f"MiKTeX: {msg}"))

            try:
                self._download_and_install_miktex(cb)
            except Exception as e:
                self.root.after(0, lambda: self._on_miktex_failed(str(e)))

        threading.Thread(target=task, daemon=True).start()

    def _download_and_install_miktex(self, cb):
        """下载并安装 MiKTeX"""
        import subprocess as sp, os, urllib.request, re, tempfile

        mirrors = [
            ("清华", "https://mirrors.tuna.tsinghua.edu.cn/ctan/systems/win32/miktex/setup/windows-x64/"),
            ("阿里", "https://mirrors.aliyun.com/CTAN/systems/win32/miktex/setup/windows-x64/"),
            ("官方", "https://ctan.org/tex-archive/systems/win32/miktex/setup/windows-x64/"),
        ]

        out = os.path.join(tempfile.gettempdir(), "miktex-setup.exe")
        downloaded = False

        for name, url in mirrors:
            try:
                cb(f"扫描 {name} 镜像...")
                html = urllib.request.urlopen(url, timeout=20).read().decode("utf-8", errors="replace")
                files = re.findall(r'href="(basic-miktex-[^"]+\.exe)"', html)
                if not files:
                    cb(f"{name}: 无文件")
                    continue
                newest = sorted(files)[-1]
                dl_url = url + newest
                cb(f"下载 {newest} ({name})...")
                urllib.request.urlretrieve(dl_url, out)
                size = os.path.getsize(out) / (1024*1024)
                if size < 50:
                    cb(f"文件太小({size:.0f}MB)，重试...")
                    continue
                cb(f"下载完成: {size:.0f}MB")
                downloaded = True
                break
            except Exception as e:
                cb(f"{name}: {str(e)[:50]}")
                continue

        if not downloaded:
            raise Exception("所有镜像下载失败。请选「否」手动下载安装。")

        # 安装到用户目录，不需要管理员权限
        import getpass
        user_dir = os.path.expandvars(r"%LOCALAPPDATA%\MiKTeX")
        cb(f"安装到 {user_dir} (免管理员)...")

        r = sp.run(
            [out,
             "--unattended",
             "--auto-install=yes",
             "--paper-size=A4",
             "--private",  # ★ 关键：用户模式安装，不需要管理员！
             f"--install-root={user_dir}"],
            capture_output=True, text=True, timeout=600,
        )
        if r.returncode != 0:
            # 回退：不带 install-root
            cb("重试默认用户安装...")
            r = sp.run(
                [out, "--unattended", "--auto-install=yes", "--private"],
                capture_output=True, text=True, timeout=600,
            )
        if r.returncode != 0:
            raise Exception(f"安装失败: {r.stderr[-200:]}")

        # 找 initexmf
        possible_bins = [
            os.path.join(user_dir, "miktex", "bin", "x64"),
            os.path.join(user_dir, "miktex", "bin", "x64"),
            os.path.expandvars(r"%LOCALAPPDATA%\Programs\MiKTeX\miktex\bin\x64"),
        ]
        initexmf_path = None
        for d in possible_bins:
            p = os.path.join(d, "initexmf.exe")
            if os.path.exists(p):
                initexmf_path = p
                miktex_bin = d
                break

        # 启用自动装包
        if initexmf_path:
            try:
                sp.run([initexmf_path, "--set-config-value", "[MPM]AutoInstall=1"],
                       capture_output=True, timeout=30)
            except Exception:
                pass

        # 加入 PATH（仅当前用户）
        if miktex_bin:
            try:
                sp.run(['setx', 'PATH',
                        os.environ.get('PATH', '') + ';' + miktex_bin],
                       capture_output=True, timeout=10, shell=True)
            except Exception:
                pass

        cb("安装完成！")
        self.root.after(0, lambda: self._on_miktex_installed(miktex_bin or user_dir))

    def _on_miktex_installed(self, install_path="用户目录"):
        self.progress.stop()
        if self._check_latex():
            self._set_status("MiKTeX 安装成功！")
            messagebox.showinfo("安装成功",
                                f"MiKTeX 安装成功！\n\n"
                                f"位置: {install_path}\n"
                                f"免管理员权限 ✓\n\n"
                                f"数学公式现在可以精美渲染了。")
        else:
            self._set_status("请重启程序使 MiKTeX 生效")
            messagebox.showinfo("请重启",
                                f"MiKTeX 已安装到 {install_path}\n"
                                "需要重启程序才能生效。\n请关闭后重新打开。")

    def _on_miktex_failed(self, error_msg):
        self.progress.stop()
        self._set_status("MiKTeX 安装失败")
        import webbrowser
        result = messagebox.askyesno(
            "自动安装失败",
            f"{error_msg}\n\n是否打开官网手动下载？\n"
            "手动安装可以选择安装到哪个盘。"
        )
        if result:
            webbrowser.open("https://miktex.org/download")

    def _check_manim(self):
        """检查 manim 是否安装"""
        if self.engine.check_manim_installed():
            messagebox.showinfo("Manim 状态", "✓ Manim 已正确安装")
        else:
            messagebox.showwarning("Manim 状态", "✗ Manim 未安装\n\n请使用 工具 → 安装 Manim 进行安装")

    def _install_manim(self):
        """安装 manim"""
        self._set_status("正在安装 Manim（使用国内镜像）...")
        self.progress.start()

        def progress_callback(msg):
            self.root.after(0, lambda: self._set_status(f"Manim 安装: {msg}"))

        def task():
            try:
                success = self.engine.install_manim(progress_callback)
                if success:
                    self.root.after(0, lambda: self._on_manim_installed())
                else:
                    self.root.after(0, lambda: self._on_install_error("所有镜像和默认源均安装失败，请检查网络"))
            except Exception as e:
                self.root.after(0, lambda: self._on_install_error(str(e)))

        threading.Thread(target=task, daemon=True).start()

    def _on_manim_installed(self):
        """manim 安装完成"""
        self.progress.stop()
        if self.engine.check_manim_installed():
            self._set_status("✓ Manim 安装成功！")
            messagebox.showinfo("安装成功", "Manim 已成功安装！现在可以渲染动画了。")
        else:
            self._set_status("⚠ Manim 安装可能失败，请检查")

    def _on_install_error(self, error_msg):
        """manim 安装失败"""
        self.progress.stop()
        self._set_status(f"✗ Manim 安装失败: {error_msg[:100]}")
        messagebox.showerror("安装失败", f"Manim 安装失败：\n\n{error_msg}\n\n请手动运行: pip install manim")

    def _show_help(self):
        """显示使用说明"""
        help_text = """AI 动画生成器 - 使用说明

📝 基本使用流程：
  1. 在左侧「文字输入」标签页描述你想要的动画
  2. （可选）上传一张参考图片
  3. 点击「✨ 生成动画代码」让 AI 生成 Manim 代码
  4. 在右侧检查并可以手动编辑生成的代码
  5. 点击「🎬 渲染动画」生成视频
  6. 点击「▶ 播放视频」观看动画

🎬 预设模板：
  - 无需 API 密钥即可使用
  - 包含数学、形状变换、文字特效等模板
  - 可以直接渲染或作为学习参考

🔑 API 设置：
  - 支持 Anthropic Claude 和 OpenAI
  - 在「设置 → API 设置」中配置
  - 需要自行获取 API 密钥

📦 依赖安装：
  pip install -r requirements.txt

💡 提示：
  - 描述越详细，生成的动画越符合预期
  - 可以先用预设模板体验效果
  - 生成的代码可以保存为 .py 文件独立使用
"""
        messagebox.showinfo("使用说明", help_text)

    def _show_about(self):
        """关于对话框"""
        about_text = """AI 动画生成器 v1.0

基于 Manim 的 AI 驱动动画生成工具

功能：
• 文字描述生成 Manim 动画
• 图片参考上传
• 内置预设动画模板
• 代码编辑和预览
• 一键渲染和播放

技术栈：Python + Manim + AI API"""
        messagebox.showinfo("关于", about_text)

    def _set_status(self, text):
        """更新状态栏"""
        self.status_text.set(text)

    def _on_close(self):
        """关闭应用"""
        if self.is_rendering:
            result = messagebox.askyesno("确认退出", "动画正在渲染中，确定要退出吗？")
            if not result:
                return
        self.root.destroy()

    def run(self):
        """运行应用"""
        self.root.mainloop()


class SettingsDialog:
    """API 设置对话框 — 清晰的模型选择 + 保存 + 测试"""

    def __init__(self, parent, config: ConfigManager, callback=None):
        self.config = config
        self.callback = callback
        self._built = False

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("AI 模型设置")
        self.dialog.geometry("600x560")
        self.dialog.resizable(True, True)
        self.dialog.minsize(480, 480)
        self.dialog.configure(bg="#1e1e2e")
        self.dialog.transient(parent)
        self.dialog.grab_set()

        self._build()
        self._built = True
        self.dialog.wait_window()

    def _build(self):
        """构建设置对话框 — 清晰的模型选择布局"""
        C = "#1e1e2e"   # bg
        F = "#cdd6f4"   # fg
        S = "#313244"   # surface
        A = "#89b4fa"   # accent
        G = "#a6e3a1"   # green
        W = "#f9e2af"   # warning
        pad = 16

        # --- 标题 ---
        tk.Label(self.dialog, text="AI 模型设置",
                 font=("Microsoft YaHei", 15, "bold"), bg=C, fg=A
                 ).pack(pady=(20, 5))
        tk.Label(self.dialog, text="选择提供商和模型 → 填入密钥 → 测试 → 保存",
                 font=("Microsoft YaHei", 9), bg=C, fg="#a6adc8"
                 ).pack(pady=(0, 16))

        # --- 提供商下拉 ---
        row1 = tk.Frame(self.dialog, bg=C)
        row1.pack(fill=tk.X, padx=pad, pady=3)
        tk.Label(row1, text="▸ AI 提供商", font=("Microsoft YaHei", 11, "bold"),
                 bg=C, fg=F).pack(anchor=tk.W)

        presets = self.config.PROVIDER_PRESETS
        tier_order = {"free": 0, "credits": 1, "custom": 2, "paid": 3}
        sorted_ids = sorted(presets, key=lambda x: tier_order.get(presets[x]["price_tier"], 99))

        tier_short = {"free": "🆓免费", "credits": "🎁送额度", "paid": "💳付费", "custom": "🔧自定义"}

        self.provider_labels = []
        self.provider_id_map = {}
        provider_names = []
        for pid in sorted_ids:
            p = presets[pid]
            label = f"[{tier_short.get(p['price_tier'], '')}] {p['name_cn']}"
            self.provider_labels.append(label)
            self.provider_id_map[label] = pid
            provider_names.append(label)

        self.provider_var = tk.StringVar()
        self.provider_combo = ttk.Combobox(
            row1, textvariable=self.provider_var,
            values=provider_names,
            state="readonly", width=40, font=("Microsoft YaHei", 10),
        )
        self.provider_combo.pack(fill=tk.X, ipady=2, pady=(4, 0))
        self.provider_combo.bind("<<ComboboxSelected>>", self._on_provider_selected)

        # 当前选中 provider 的详情
        self.detail_var = tk.StringVar()
        tk.Label(row1, textvariable=self.detail_var, font=("Microsoft YaHei", 8),
                 bg=C, fg="#a6adc8", wraplength=560, justify=tk.LEFT
                 ).pack(anchor=tk.W, pady=(2, 0))

        # --- 模型选择区 ---
        row2 = tk.Frame(self.dialog, bg=C)
        row2.pack(fill=tk.X, padx=pad, pady=(10, 3))
        tk.Label(row2, text="▸ 模型（可手动输入自定义模型名）",
                 font=("Microsoft YaHei", 11, "bold"), bg=C, fg=F).pack(anchor=tk.W)

        # 模型输入框 + 快速选择按钮
        model_input_frame = tk.Frame(self.dialog, bg=C)
        model_input_frame.pack(fill=tk.X, padx=pad, pady=(0, 0))

        self.model_var = tk.StringVar()
        self.model_combo = ttk.Combobox(
            model_input_frame, textvariable=self.model_var,
            width=45, font=("Consolas", 10),
        )
        self.model_combo.pack(fill=tk.X, ipady=3, pady=(4, 6))

        # ★ 预设模型快捷按钮（一排小按钮，点击即选）
        self.model_btns_frame = tk.Frame(self.dialog, bg=C)
        self.model_btns_frame.pack(fill=tk.X, padx=pad, pady=(0, 6))

        tk.Label(self.dialog, text="   点击下方按钮快速选择模型，或直接在输入框输入自定义模型名",
                 font=("Microsoft YaHei", 8), bg=C, fg="#6c7086",
                 ).pack(fill=tk.X, padx=pad, pady=(0, 10))

        # --- API 密钥 ---
        row3 = tk.Frame(self.dialog, bg=C)
        row3.pack(fill=tk.X, padx=pad, pady=3)
        tk.Label(row3, text="▸ API 密钥", font=("Microsoft YaHei", 11, "bold"),
                 bg=C, fg=F).pack(anchor=tk.W)

        self.key_var = tk.StringVar()
        self.key_entry = tk.Entry(
            row3, textvariable=self.key_var, show="*",
            font=("Consolas", 11), bg=S, fg=F, insertbackground=F,
            relief=tk.FLAT,
        )
        self.key_entry.pack(fill=tk.X, ipady=5, pady=(4, 0))

        # 显示密钥 + 说明
        key_opt = tk.Frame(self.dialog, bg=C)
        key_opt.pack(fill=tk.X, padx=pad, pady=(0, 6))

        self.show_key = tk.BooleanVar(False)
        tk.Checkbutton(key_opt, text="显示密钥", variable=self.show_key,
                       command=self._toggle_key_visibility, bg=C, fg=F,
                       selectcolor=S, activebackground=C, activeforeground=F
                       ).pack(side=tk.LEFT)

        self.key_hint = tk.StringVar()
        tk.Label(key_opt, textvariable=self.key_hint, font=("Microsoft YaHei", 8),
                 bg=C, fg=A).pack(side=tk.RIGHT)

        # ★ 保存按钮 — 紧贴密钥下方
        save_frame = tk.Frame(self.dialog, bg=C)
        save_frame.pack(fill=tk.X, padx=pad, pady=(0, 12))

        self.preview_var = tk.StringVar(value="")
        tk.Label(save_frame, textvariable=self.preview_var,
                 font=("Microsoft YaHei", 9, "bold"), bg=C, fg=G,
                 ).pack(side=tk.LEFT, pady=(0, 0))

        tk.Button(save_frame, text="💾 保存",
                  font=("Microsoft YaHei", 11, "bold"),
                  bg=G, fg="#1e1e2e",
                  activebackground="#40a02b",
                  relief=tk.FLAT, cursor="hand2",
                  padx=20, pady=6,
                  command=self._save,
                  ).pack(side=tk.RIGHT)

        # --- 测试状态区 ---
        self.test_status_var = tk.StringVar(value="")
        tk.Label(self.dialog, textvariable=self.test_status_var,
                 font=("Microsoft YaHei", 8), bg=C, fg=W,
                 wraplength=560, justify=tk.LEFT
                 ).pack(fill=tk.X, padx=pad, pady=(0, 4))

        # --- 底部按钮 ---
        btn_frame = tk.Frame(self.dialog, bg=C)
        btn_frame.pack(fill=tk.X, padx=pad, pady=(4, 16))
        btn_frame.columnconfigure(0, weight=1)
        btn_frame.columnconfigure(1, weight=1)

        tk.Button(btn_frame, text="🧪 测试模型",
                  font=("Microsoft YaHei", 10),
                  bg="#89b4fa", fg="#1e1e2e",
                  activebackground="#74c7ec",
                  relief=tk.FLAT, cursor="hand2",
                  padx=12, pady=6,
                  command=self._test_model,
                  ).grid(row=0, column=0, padx=4, sticky="ew")

        tk.Button(btn_frame, text="取消",
                  font=("Microsoft YaHei", 10),
                  bg=S, fg=F,
                  relief=tk.FLAT, cursor="hand2",
                  padx=12, pady=6,
                  command=self.dialog.destroy,
                  ).grid(row=0, column=1, padx=4, sticky="ew")

        # 初始化
        self._init_selection()
        self._refresh_preview()
        self.model_var.trace_add("write", lambda *a: self._refresh_preview())

    def _init_selection(self):
        """初始化选中项 — 恢复上次保存的 provider / model / key"""
        current_pid = self.config.api_provider
        for label, pid in self.provider_id_map.items():
            if pid == current_pid:
                self.provider_var.set(label)
                self._update_for_provider(current_pid, is_init=True)
                return
        # fallback: 选第一个
        if self.provider_labels:
            self.provider_var.set(self.provider_labels[0])
            pid = self.provider_id_map[self.provider_labels[0]]
            self._update_for_provider(pid, is_init=True)

    def _on_provider_selected(self, event=None):
        """用户在下拉框中选择了新 provider"""
        label = self.provider_var.get()
        pid = self.provider_id_map.get(label)
        if pid:
            self._update_for_provider(pid)
            self._refresh_preview()

    def _update_for_provider(self, pid, is_init=False):
        """根据选中的 provider 更新模型列表/密钥"""
        preset = self.config.PROVIDER_PRESETS.get(pid, {})

        # 显示 provider 详情
        url = preset.get("get_key_url", "")
        self.detail_var.set(
            f"  说明: {preset.get('desc', '')}\n"
            f"  获取密钥: {url}"
        )

        # 模型列表
        preset_models = list(preset.get("models", []))
        saved_model = self.config.get_provider_model(pid)

        all_models = []
        if saved_model and saved_model not in preset_models:
            all_models.append(saved_model)  # 用户的模型排第一
        all_models.extend(preset_models)

        self.model_combo["values"] = all_models
        self.model_var.set(saved_model or preset.get("default_model", ""))

        # ★ 生成模型快捷按钮（👁️ = 支持图片识别）
        for w in self.model_btns_frame.winfo_children():
            w.destroy()

        vision_models = preset.get("vision_models", [])
        for i, m in enumerate(preset_models[:6]):  # 最多显示6个按钮
            is_vision = m in vision_models
            eye = "👁️" if is_vision else ""
            short = f"{eye}{m}" if len(m) <= 24 else f"{eye}{m[:21]}..."
            is_active = (m == self.model_var.get())
            btn_bg = "#a6e3a1" if is_active else ("#3a3a5c" if is_vision else "#45475a")
            btn_fg = "#1e1e2e" if is_active else ("#89b4fa" if is_vision else "#cdd6f4")
            btn = tk.Button(
                self.model_btns_frame, text=short,
                font=("Consolas", 8),
                bg=btn_bg, fg=btn_fg,
                activebackground="#89b4fa", activeforeground="#1e1e2e",
                relief=tk.FLAT, cursor="hand2",
                padx=6, pady=3,
                command=lambda m=m: self._select_model(m),
            )
            btn.grid(row=i // 3, column=i % 3, padx=2, pady=2, sticky="ew")
            self.model_btns_frame.columnconfigure(i % 3, weight=1)

        # 密钥
        if pid == "ollama":
            self.key_var.set("ollama")
            self.key_entry.configure(state="disabled")
            self.key_hint.set("Ollama 本地运行，无需密钥")
        else:
            saved_key = self.config.get_provider_key(pid)
            self.key_var.set(saved_key)
            self.key_entry.configure(state="normal")
            self.key_hint.set(f"注册获取密钥: {url}" if url else "")

        self.test_status_var.set("")
        self._refresh_preview()

    def _select_model(self, model_name):
        """点击模型快捷按钮 → 填入输入框"""
        self.model_var.set(model_name)
        # 更新按钮高亮
        for w in self.model_btns_frame.winfo_children():
            if isinstance(w, tk.Button):
                is_active = (w.cget("text").replace("...", "") in model_name
                             or model_name in w.cget("text"))
                w.configure(
                    bg="#a6e3a1" if is_active else "#45475a",
                    fg="#1e1e2e" if is_active else "#cdd6f4",
                )
        self._refresh_preview()

    def _refresh_preview(self):
        """刷新底部预览"""
        label = self.provider_var.get()
        pid = self.provider_id_map.get(label, "")
        preset = self.config.PROVIDER_PRESETS.get(pid, {})
        model = self.model_var.get()
        if model:
            self.preview_var.set(
                f"✓ 当前选择: {preset.get('name_cn', pid)} → 模型: {model}"
            )
        else:
            self.preview_var.set("⚠ 请输入或选择一个模型")

    def _toggle_key_visibility(self):
        self.key_entry.configure(show="" if self.show_key.get() else "*")

    def _test_model(self):
        """测试模型是否可用 — 发一个极短的 API 请求"""
        label = self.provider_var.get()
        pid = self.provider_id_map.get(label)
        if not pid:
            return

        api_key = self.key_var.get().strip()
        model = self.model_var.get().strip()
        preset = self.config.PROVIDER_PRESETS.get(pid, {})

        if pid != "ollama" and not api_key:
            self.test_status_var.set("❌ 请先填入 API 密钥")
            return
        if not model:
            self.test_status_var.set("❌ 请先选择或输入模型名")
            return

        base_url = preset.get("base_url", "")
        if pid == "ollama":
            base_url = self.key_var.get().strip() or "http://localhost:11434/v1"

        self.test_status_var.set(f"⏳ 正在测试 {model} ...")

        def do_test():
            try:
                from openai import OpenAI
                client = OpenAI(api_key=api_key or "ollama", base_url=base_url)
                # 极短请求：只让模型说一个词 "OK"
                response = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": "Say just the word OK"}],
                    max_tokens=5,
                    timeout=15,
                )
                reply = response.choices[0].message.content.strip()
                self.dialog.after(0, lambda: self.test_status_var.set(
                    f"✅ 模型可用！响应: {reply}"
                ))
            except Exception as e:
                err = str(e)[:200]
                self.dialog.after(0, lambda: self.test_status_var.set(
                    f"❌ 测试失败: {err}\n\n请检查密钥和模型名是否正确"
                ))

        threading.Thread(target=do_test, daemon=True).start()

    def _save(self):
        """保存设置到 config.json，立即生效"""
        label = self.provider_var.get()
        pid = self.provider_id_map.get(label)
        if not pid:
            messagebox.showwarning("提示", "请先选择一个 AI 提供商", parent=self.dialog)
            return

        api_key = self.key_var.get().strip()
        model = self.model_var.get().strip()
        preset = self.config.PROVIDER_PRESETS.get(pid, {})

        if not model:
            messagebox.showwarning("提示", "请输入或选择一个模型名", parent=self.dialog)
            return

        if pid != "ollama" and not api_key:
            result = messagebox.askyesno(
                "未填密钥",
                f"{preset.get('name_cn', pid)} 需要 API 密钥。\n\n"
                f"去注册: {preset.get('get_key_url', '')}\n\n"
                "是否仍然保存？（没有密钥无法使用）",
                parent=self.dialog,
            )
            if not result:
                return

        # ★ 保存所有设置
        self.config.config["api_provider"] = pid
        self.config.config["api_key"] = api_key
        self.config.config["model"] = model
        self.config.config["api_base_url"] = preset.get("base_url", "")
        self.config.set_provider_model(pid, model)
        self.config.set_provider_key(pid, api_key)
        self.config.save()
        self.config.load()

        # ★ 通知外部更新右上角显示
        if self.callback:
            self.callback()

        messagebox.showinfo(
            "✅ 保存成功",
            f"提供商: {preset.get('name_cn', pid)}\n"
            f"模型: {model}\n"
            f"密钥: {'已设置 ✅' if api_key else '未设置 ⚠'}\n\n"
            f"右上角已更新，现在可以使用该模型生成动画！",
            parent=self.dialog,
        )
        self.dialog.destroy()
