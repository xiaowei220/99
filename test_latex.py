"""
Test MathTex with Chinese support via xelatex
"""
from manim import *

# Custom LaTeX template for Chinese
chinese_tpl = TexTemplate(
    tex_compiler="xelatex",
    output_format=".xdv",
    preamble=r"""
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{xeCJK}
\setCJKmainfont{SimHei}
""",
)


class GeneratedScene(Scene):
    def construct(self):
        f = MathTex(
            r"f(x) = 3x^2 + 2x + 1",
            font_size=48,
            tex_template=chinese_tpl,
        )
        f.move_to(UP)
        self.play(Write(f))
        self.wait(0.5)

        a = MathTex(
            r"\text{次数} = 2",
            font_size=64, color=GOLD,
            tex_template=chinese_tpl,
        )
        a.next_to(f, DOWN, buff=0.8)
        self.play(Write(a))
        self.wait(1)

        t = MathTex(
            r"S = \frac{(a+b) \times h}{2}",
            font_size=48,
            tex_template=chinese_tpl,
        )
        t.next_to(a, DOWN, buff=0.8)
        self.play(Write(t))
        self.wait(2)
