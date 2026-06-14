"""
内置动画预设 - 无需 AI API 即可使用的动画模板
"""

PRESET_ANIMATIONS = [
    {
        "name": "圆形变方形",
        "description": "展示一个圆形平滑变换为方形的过程",
        "category": "形状变换",
        "code": '''"""圆形变方形 - 展示形状变换"""
from manim import *

class GeneratedScene(Scene):
    def construct(self):
        title = Text("形状变换演示", font_size=48, color=BLUE)
        self.play(Write(title))
        self.wait(0.5)
        self.play(title.animate.to_edge(UP))
        self.wait(0.5)

        circle = Circle(color=GREEN, fill_opacity=0.3, stroke_width=3)
        square = Square(color=RED, fill_opacity=0.3, stroke_width=3)

        circle_text = Text("圆形", font_size=24, color=GREEN)
        circle_text.next_to(circle, DOWN)
        square_text = Text("方形", font_size=24, color=RED)
        square_text.next_to(square, DOWN)

        self.play(Create(circle), Write(circle_text))
        self.wait(1)
        self.play(Transform(circle, square), Transform(circle_text, square_text))
        self.wait(1)
        self.play(circle.animate.set_color(YELLOW))
        self.wait(1)
        self.play(FadeOut(circle), FadeOut(circle_text))
        self.wait(0.5)

        thanks = Text("感谢观看!", font_size=48, color=GOLD)
        self.play(Write(thanks))
        self.wait(2)
''',
    },
    {
        "name": "勾股定理演示",
        "description": "用几何动画直观证明勾股定理 a² + b² = c²",
        "category": "数学",
        "code": '''"""勾股定理动画演示"""
from manim import *

class GeneratedScene(Scene):
    def construct(self):
        title = Title("勾股定理", color=BLUE)
        self.play(Write(title))
        self.wait(0.5)

        formula = MathTex(r"a^2 + b^2 = c^2", font_size=60, color=GOLD)
        formula.next_to(title, DOWN, buff=0.8)
        self.play(Write(formula))
        self.wait(0.5)

        # 画直角三角形
        triangle = Polygon(
            [-2, -1, 0], [2, -1, 0], [-2, 1.5, 0],
            color=WHITE, stroke_width=3
        )
        self.play(Create(triangle))
        self.wait(0.5)

        # 标注边长
        a_label = MathTex("a", font_size=36, color=RED)
        a_label.next_to(triangle, LEFT)
        b_label = MathTex("b", font_size=36, color=GREEN)
        b_label.next_to(triangle, DOWN)
        c_label = MathTex("c", font_size=36, color=YELLOW)
        c_label.move_to(triangle.get_center() + [0.5, 0.7, 0])

        self.play(Write(a_label), Write(b_label), Write(c_label))
        self.wait(1)

        # 在三个边上画正方形
        # a边正方形
        sq_a = Square(side_length=2.5, color=RED, fill_opacity=0.2)
        sq_a.next_to(triangle, LEFT, buff=0)
        self.play(Create(sq_a))
        self.wait(0.5)

        # b边正方形
        sq_b = Square(side_length=3, color=GREEN, fill_opacity=0.2)
        sq_b.next_to(triangle, DOWN, buff=0)
        self.play(Create(sq_b))
        self.wait(0.5)

        # 展示公式
        result = MathTex(r"3^2 + 4^2 = 5^2", font_size=48, color=WHITE)
        result.next_to(formula, DOWN, buff=0.5)
        self.play(Write(result))
        self.wait(1)

        verify = MathTex(r"9 + 16 = 25", font_size=48, color=GREEN)
        verify.next_to(result, DOWN, buff=0.3)
        self.play(Write(verify))
        self.wait(2)

        self.play(*[FadeOut(m) for m in self.mobjects])
        thanks = Text("感谢观看!", font_size=48, color=GOLD)
        self.play(Write(thanks))
        self.wait(2)
''',
    },
    {
        "name": "傅里叶级数可视化",
        "description": "展示正弦波如何叠加形成方波（傅里叶级数）",
        "category": "数学",
        "code": '''"""傅里叶级数 - 正弦波叠加形成方波"""
from manim import *
import numpy as np

class GeneratedScene(Scene):
    def construct(self):
        title = Title("傅里叶级数", color=BLUE)
        subtitle = Text("正弦波叠加 → 方波", font_size=28, color=GRAY)
        subtitle.next_to(title, DOWN, buff=0.3)
        self.play(Write(title), Write(subtitle))
        self.play(title.animate.to_edge(UP), subtitle.animate.next_to(title, DOWN, buff=0.3))
        self.wait(0.5)

        axes = Axes(
            x_range=[0, 2*PI, PI/2],
            y_range=[-2, 2, 1],
            x_length=8,
            y_length=4,
            axis_config={"color": BLUE},
        )
        axes_labels = axes.get_axis_labels(x_label="t", y_label="f(t)")
        self.play(Create(axes), Write(axes_labels))
        self.wait(0.5)

        # 逐步叠加谐波
        n_terms = 5
        colors = [RED, GREEN, YELLOW, PURPLE, ORANGE]

        all_curves = VGroup()
        for n in range(1, n_terms + 1):
            harmonic_curve = axes.plot(
                lambda x, n=n: (4 / (PI * (2*n - 1))) * np.sin((2*n - 1) * x),
                color=colors[n - 1],
                stroke_width=2,
            )
            harmonic_label = MathTex(
                f"n={2*n-1}", font_size=20, color=colors[n - 1]
            ).next_to(harmonic_curve.get_end(), RIGHT, buff=0.2)
            self.play(
                Create(harmonic_curve),
                Write(harmonic_label),
                run_time=0.8,
            )
            all_curves.add(harmonic_curve)
            all_curves.add(harmonic_label)

        self.wait(1)

        # 显示叠加结果
        result_label = Text("叠加结果 →", font_size=28, color=WHITE)
        result_label.to_edge(DOWN, buff=0.5)
        self.play(Write(result_label))
        self.wait(0.5)

        # 近似方波
        square_wave = axes.plot(
            lambda x: (4/PI) * sum(
                (1/(2*k-1)) * np.sin((2*k-1)*x) for k in range(1, n_terms+1)
            ),
            color=WHITE,
            stroke_width=4,
        )
        self.play(Create(square_wave), run_time=2)
        self.wait(2)

        self.play(*[FadeOut(m) for m in self.mobjects])
        thanks = Text("感谢观看!", font_size=48, color=GOLD)
        self.play(Write(thanks))
        self.wait(2)
''',
    },
    {
        "name": "文字动画演示",
        "description": "展示各种文字特效：淡入、旋转、缩放、颜色变化",
        "category": "文字特效",
        "code": '''"""文字动画特效演示"""
from manim import *

class GeneratedScene(Scene):
    def construct(self):
        # 标题动画
        title = Text("文字动画特效", font_size=60, color=BLUE)
        self.play(Write(title), run_time=1.5)
        self.wait(0.5)
        self.play(title.animate.scale(0.6).to_edge(UP))
        self.wait(0.5)

        # 逐个字母出现
        text1 = Text("逐 个 字 母 出 现", font_size=36, color=GREEN)
        self.play(AddTextWordByWord(text1))
        self.wait(0.5)
        self.play(FadeOut(text1))
        self.wait(0.3)

        # 彩虹色文字
        colors = [RED, ORANGE, YELLOW, GREEN, BLUE, PURPLE]
        rainbow_text = VGroup()
        word = "彩 虹 色 文 字"
        for i, (char, color) in enumerate(zip(word.split(), colors)):
            letter = Text(char, font_size=42, color=color)
            rainbow_text.add(letter)

        rainbow_text.arrange(RIGHT, buff=0.3)
        self.play(LaggedStart(*[Write(c) for c in rainbow_text], lag_ratio=0.15))
        self.wait(0.5)
        self.play(Rotate(rainbow_text, angle=TAU, run_time=1.5))
        self.wait(0.3)
        self.play(FadeOut(rainbow_text))
        self.wait(0.3)

        # 缩放脉冲
        pulse_text = Text("脉冲效果", font_size=48, color=YELLOW)
        self.play(GrowFromCenter(pulse_text))
        for _ in range(3):
            self.play(
                pulse_text.animate.scale(1.2),
                rate_func=there_and_back,
                run_time=0.3,
            )
        self.wait(0.3)
        self.play(FadeOut(pulse_text))
        self.wait(0.3)

        # 从各个方向飞入
        directions = [LEFT, RIGHT, UP, DOWN]
        dir_labels = ["左", "右", "上", "下"]
        fly_texts = VGroup()
        for d, label in zip(directions, dir_labels):
            t = Text(label, font_size=36, color=ORANGE)
            t.to_edge(d * -1)
            fly_texts.add(t)

        self.play(
            *[t.animate.to_edge(d) for t, d in zip(fly_texts, directions)],
            run_time=1.5,
        )
        self.wait(1)

        self.play(FadeOut(fly_texts))
        self.wait(0.3)

        # 结束
        thanks = Text("感谢观看!", font_size=48, color=GOLD)
        self.play(Write(thanks))
        self.wait(2)
''',
    },
    {
        "name": "图表动画",
        "description": "创建柱状图并展示数据变化动画",
        "category": "数据可视化",
        "code": '''"""柱状图数据动画"""
from manim import *

class GeneratedScene(Scene):
    def construct(self):
        title = Title("销售数据统计", color=BLUE)
        self.play(Write(title))
        self.wait(0.5)

        chart = BarChart(
            values=[25, 42, 38, 55, 63, 48],
            bar_names=["一月", "二月", "三月", "四月", "五月", "六月"],
            y_range=[0, 80, 20],
            y_length=5,
            x_length=8,
            x_axis_config={"font_size": 24},
            bar_colors=[BLUE, GREEN, YELLOW, ORANGE, RED, PURPLE],
        )
        self.play(Create(chart))
        self.wait(1)

        # 高亮最高的柱子
        max_bar = chart.bars[4]
        max_rect = Rectangle(
            width=max_bar.width + 0.3,
            height=max_bar.height + 0.3,
            color=GOLD,
            stroke_width=3,
        )
        max_rect.move_to(max_bar)
        max_label = Text("最高!", font_size=28, color=GOLD)
        max_label.next_to(max_bar, UP, buff=0.2)

        self.play(Create(max_rect), Write(max_label))
        self.wait(1.5)

        # 更新数据
        new_chart = BarChart(
            values=[30, 48, 42, 65, 72, 55],
            bar_names=["一月", "二月", "三月", "四月", "五月", "六月"],
            y_range=[0, 80, 20],
            y_length=5,
            x_length=8,
            x_axis_config={"font_size": 24},
            bar_colors=[BLUE, GREEN, YELLOW, ORANGE, RED, PURPLE],
        )
        update_label = Text("更新数据  →", font_size=28, color=YELLOW)
        update_label.next_to(title, DOWN, buff=0.5)

        self.play(Write(update_label))
        self.wait(0.5)
        self.play(Transform(chart, new_chart), FadeOut(max_rect), FadeOut(max_label))
        self.wait(1.5)

        self.play(*[FadeOut(m) for m in self.mobjects])
        thanks = Text("感谢观看!", font_size=48, color=GOLD)
        self.play(Write(thanks))
        self.wait(2)
''',
    },
    {
        "name": "微积分 - 导数可视化",
        "description": "用动画展示函数曲线上的切线变化，理解导数概念",
        "category": "数学",
        "code": '''"""导数可视化 - 割线趋近于切线"""
from manim import *
import numpy as np

class GeneratedScene(Scene):
    def construct(self):
        title = Title("导数的几何意义", color=BLUE)
        self.play(Write(title))
        self.wait(0.5)
        self.play(title.animate.to_edge(UP))
        self.wait(0.5)

        axes = Axes(
            x_range=[-3, 5, 1],
            y_range=[-5, 15, 5],
            x_length=8,
            y_length=5,
            axis_config={"color": BLUE},
        )
        self.play(Create(axes))
        self.wait(0.3)

        # f(x) = x^2
        curve = axes.plot(lambda x: x**2, color=YELLOW, stroke_width=3)
        curve_label = MathTex("f(x)=x^2", font_size=30, color=YELLOW)
        curve_label.next_to(curve.get_end(), UR, buff=0.2)
        self.play(Create(curve), Write(curve_label))
        self.wait(0.5)

        # 在 x=2 处找切线
        x0 = 2
        y0 = x0 ** 2
        point = Dot(axes.coords_to_point(x0, y0), color=RED, radius=0.08)
        point_label = MathTex(f"({x0},{y0})", font_size=24, color=RED)
        point_label.next_to(point, UR, buff=0.1)

        self.play(Create(point), Write(point_label))
        self.wait(0.5)

        # 画出割线（从几个不同的 h 值）
        for h in [2, 1, 0.5, 0.25]:
            x1 = x0 + h
            y1 = x1 ** 2

            secant_point = Dot(axes.coords_to_point(x1, y1), color=GREEN, radius=0.06)
            secant_line = Line(
                axes.coords_to_point(x0 - 1, y0 - (2*x0+h)*(-1)),
                axes.coords_to_point(x0 + 2, y0 + (2*x0+h)*2),
                color=GREEN,
                stroke_width=1.5,
            )

            self.play(Create(secant_point), Create(secant_line), run_time=0.6)
            self.wait(0.2)
            if h > 0.25:
                self.play(FadeOut(secant_point), FadeOut(secant_line))

        # 最终切线 (h→0, 斜率 = 2x0 = 4)
        slope = 2 * x0
        tangent_line = Line(
            axes.coords_to_point(x0 - 1.5, y0 - slope * 1.5),
            axes.coords_to_point(x0 + 1.5, y0 + slope * 1.5),
            color=RED,
            stroke_width=3,
        )
        tangent_label = MathTex("f'(2)=4", font_size=30, color=RED)
        tangent_label.next_to(point, DOWN, buff=0.3)

        self.play(Create(tangent_line), Write(tangent_label))
        self.wait(2)

        self.play(*[FadeOut(m) for m in self.mobjects])
        thanks = Text("感谢观看!", font_size=48, color=GOLD)
        self.play(Write(thanks))
        self.wait(2)
''',
    },
]

def get_all_presets():
    """获取所有预设动画"""
    return PRESET_ANIMATIONS


def get_presets_by_category():
    """按分类获取预设动画"""
    categories = {}
    for preset in PRESET_ANIMATIONS:
        cat = preset["category"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(preset)
    return categories


def get_preset_by_name(name):
    """根据名称获取预设"""
    for preset in PRESET_ANIMATIONS:
        if preset["name"] == name:
            return preset
    return None
