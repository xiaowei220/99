from manim import *
from tex_setup import LATEX_TPL

class GeneratedScene(Scene):
    def construct(self):
        self.camera.background_color = "#1a1a2e"

        # 标题飞入
        title = Text("形状与颜色变换", font_size=42, color=WHITE, weight=BOLD)
        title.to_edge(UP, buff=0.4)
        self.play(Write(title), run_time=1)
        self.wait(0.5)

        # 显示提示文字
        hint = Text("观察红色长方形如何翻转变成蓝色正方形", font_size=24, color=GRAY, weight=NORMAL)
        hint.next_to(title, DOWN, buff=0.3)
        self.play(FadeIn(hint, shift=UP), run_time=0.8)
        self.wait(0.5)

        # 创建红色长方形
        rect = Rectangle(height=3, width=5, color=RED, fill_color=RED, fill_opacity=0.5, stroke_width=4)
        rect.move_to(ORIGIN)
        self.play(Create(rect), run_time=1.5)
        self.wait(0.5)

        # 标记长方形
        rect_label = MathTex(r"\text{长方形}", font_size=32, color=RED, tex_template=LATEX_TPL)
        rect_label.next_to(rect, DOWN, buff=0.3)
        self.play(Write(rect_label), run_time=0.8)
        self.wait(0.5)

        # 开始翻转动画：先缩小宽度变成正方形
        # 第一步：宽度缩小到3（变成正方形）
        self.play(
            rect.animate.stretch_to_fit_width(3).set_color(BLUE).set_fill(BLUE, opacity=0.5),
            run_time=1.5
        )
        self.wait(0.3)

        # 第二步：旋转90度模拟翻转效果
        self.play(
            rect.animate.rotate(PI/2),
            run_time=1.0
        )
        self.wait(0.3)

        # 第三步：再旋转回来并调整位置
        self.play(
            rect.animate.rotate(-PI/2),
            run_time=0.8
        )
        self.wait(0.3)

        # 现在它已经变成了蓝色正方形，添加正方形标签
        square_label = MathTex(r"\text{正方形}", font_size=32, color=BLUE, tex_template=LATEX_TPL)
        square_label.next_to(rect, DOWN, buff=0.3)

        # 移除旧标签，显示新标签
        self.play(
            FadeOut(rect_label, shift=DOWN),
            Write(square_label),
            run_time=0.8
        )
        self.wait(0.5)

        # 框选强调变换结果
        box = SurroundingRectangle(rect, color="#ffd93d", buff=0.2, stroke_width=4)
        self.play(Create(box), run_time=0.6)
        self.wait(0.3)

        # 脉冲闪烁效果强调
        for _ in range(2):
            self.play(rect.animate.scale(1.1), run_time=0.25)
            self.play(rect.animate.scale(1/1.1), run_time=0.25)
        self.wait(0.3)

        # 显示最终状态文字
        final_text = MathTex(r"\text{完成变换！}", font_size=48, color=GOLD, tex_template=LATEX_TPL)
        final_text.next_to(rect, DOWN, buff=0.8)
        self.play(Write(final_text), run_time=0.8)
        # 脉冲闪烁
        for _ in range(2):
            self.play(final_text.animate.scale(1.15), run_time=0.2)
            self.play(final_text.animate.scale(1/1.15), run_time=0.2)
        self.wait(2)