"""
多项式次数求解 + 梯形面积 — 专业 Manim 教学动画（LaTeX 公式版）
直接运行: manim -pqh demo_polynomial.py GeneratedScene
"""
from manim import *

# 自定义 LaTeX 模板，xelatex + 中文支持
LATEX = TexTemplate(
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
        BG = "#1a1a2e"
        self.camera.background_color = BG

        # =============================================
        # 第一幕：多项式次数求解
        # =============================================

        # --- 标题 ---
        title = Text("问题：求多项式的次数", font_size=42, color=WHITE, weight=BOLD)
        title.to_edge(UP, buff=0.4)
        title.scale(0.001).set_opacity(0)
        self.play(
            title.animate.scale(1 / 0.001).set_opacity(1).to_edge(UP, buff=0.4),
            run_time=1.2, rate_func=rush_from,
        )
        self.wait(0.3)

        # --- 多项式（LaTeX 公式） ---
        poly = MathTex(
            r"f(x,y) = 3x^{2}y + 2y - 1",
            font_size=64, tex_template=LATEX,
        )
        poly.next_to(title, DOWN, buff=1.0)
        self.play(Write(poly), run_time=2)
        self.wait(1)

        # --- 提问 ---
        question = Text("这个多项式的次数是几？", font_size=30, color="#aaaacc")
        question.next_to(poly, DOWN, buff=0.6)
        self.play(FadeIn(question, shift=DOWN * 0.3), run_time=1)
        self.wait(1.5)
        self.play(FadeOut(question), run_time=0.3)

        # --- 拆解三项（LaTeX 公式，三色） ---
        terms = VGroup(
            MathTex(r"3x^{2}y", font_size=60, color="#ff6b6b", tex_template=LATEX),
            MathTex(r"+ \, 2y", font_size=60, color="#4ecdc4", tex_template=LATEX),
            MathTex(r"- \, 1", font_size=60, color="#888899", tex_template=LATEX),
        ).arrange(RIGHT, buff=0.2)
        terms.move_to(poly.get_center())

        self.play(TransformMatchingShapes(poly, terms), run_time=1.5)
        self.wait(0.5)

        # 标注 — 二元多项式看总次数
        labels = VGroup(
            Text("x²y → 总次数 2+1=3", font_size=22, color="#ff6b6b"),
            Text("y → 次数 1", font_size=22, color="#4ecdc4"),
            Text("常数 → 次数 0", font_size=22, color="#888899"),
        )
        for lbl, term in zip(labels, terms):
            lbl.next_to(term, DOWN, buff=0.45)
        self.play(LaggedStart(*[Write(l) for l in labels], lag_ratio=0.3), run_time=1.5)
        self.wait(1.5)

        # --- 高亮 3x²y ---
        box = SurroundingRectangle(
            terms[0], color="#ffd93d", buff=0.2, corner_radius=0.1, stroke_width=4,
        )
        self.play(Create(box), run_time=0.6)
        self.play(terms[0].animate.scale(1.3).set_color("#ff4444"), run_time=0.5)
        self.wait(0.2)
        self.play(terms[0].animate.scale(1 / 1.3).set_color("#ff6b6b"), run_time=0.5)
        self.wait(0.3)

        # 箭头 — 解释二元多项式次数
        arrow = Arrow(
            terms[0].get_bottom() + DOWN * 0.3,
            terms[0].get_bottom() + DOWN * 2.2,
            color="#ffd93d", stroke_width=5, max_tip_length_to_length_ratio=0.15,
        )
        hint = Text("x指数2 + y指数1 = 总次数3", font_size=28, color="#ffd93d", weight=BOLD)
        hint.next_to(arrow, DOWN, buff=0.2)

        self.play(GrowArrow(arrow), run_time=0.6)
        self.play(Write(hint), run_time=0.8)
        self.wait(2)

        # --- 答案 ---
        self.play(
            FadeOut(arrow), FadeOut(hint), FadeOut(box), FadeOut(labels),
            run_time=0.6,
        )

        card = RoundedRectangle(
            corner_radius=0.2, height=1.8, width=5.0,
            color="#ffd93d", fill_opacity=0.15, stroke_width=3,
        )
        card.move_to(DOWN * 2.5)

        answer = MathTex(
            r"\text{次数} = \mathbf{3}",
            font_size=72, color="#ffd93d", tex_template=LATEX,
        )
        answer.move_to(card.get_center())

        self.play(DrawBorderThenFill(card), run_time=0.6)
        self.play(Write(answer), run_time=1)
        self.play(answer.animate.scale(1.2), run_time=0.4)
        self.play(answer.animate.scale(1 / 1.2), run_time=0.4)

        for i in range(3):
            self.play(
                answer.animate.set_color(RED if i % 2 == 0 else "#ffd93d"),
                card.animate.set_stroke(
                    color=RED if i % 2 == 0 else "#ffd93d",
                    width=6 if i % 2 == 0 else 3,
                ),
                run_time=0.35,
            )
        self.wait(1.5)

        # --- 转场 ---
        self.play(
            FadeOut(terms), FadeOut(answer), FadeOut(card), FadeOut(title),
            run_time=1.5,
        )
        self.wait(0.3)

        # =============================================
        # 第二幕：梯形面积
        # =============================================

        title2 = Text("梯形的面积", font_size=42, color=WHITE, weight=BOLD)
        title2.to_edge(UP, buff=0.4)
        title2.scale(0.001).set_opacity(0)
        self.play(
            title2.animate.scale(1 / 0.001).set_opacity(1).to_edge(UP, buff=0.4),
            run_time=1.2, rate_func=rush_from,
        )

        # --- 梯形四个顶点 ---
        tl = np.array([-2.0, 1.2, 0])
        tr = np.array([1.5, 1.2, 0])
        bl = np.array([-3.5, -1.5, 0])
        br = np.array([3.5, -1.5, 0])

        dots = VGroup(*[Dot(p, color=YELLOW, radius=0.08) for p in [tl, tr, bl, br]])
        self.play(LaggedStart(*[Create(d) for d in dots], lag_ratio=0.2), run_time=1)

        # 四条边
        ep = [(tl, tr, UP, "#4ecdc4"), (tr, br, RIGHT, "#ff6b6b"),
              (br, bl, DOWN, "#4ecdc4"), (bl, tl, LEFT, "#ff6b6b")]
        edges = VGroup()
        for a, b, _, c in ep:
            edges.add(Line(a, b, color=c, stroke_width=5))

        for i, (edge, (_, _, brace_dir, edge_c)) in enumerate(zip(edges, ep)):
            self.play(Create(edge), run_time=0.6)
            if i == 0:
                a_brace = Brace(edge, UP, color="#4ecdc4")
                a_lbl = MathTex(r"a", font_size=32, color="#4ecdc4", tex_template=LATEX)
                a_lbl.next_to(a_brace, UP, buff=0.1)
                self.play(GrowFromCenter(a_brace), FadeIn(a_lbl), run_time=0.5)
            if i == 2:
                b_brace = Brace(edge, DOWN, color=ORANGE)
                b_lbl = MathTex(r"b", font_size=32, color=ORANGE, tex_template=LATEX)
                b_lbl.next_to(b_brace, DOWN, buff=0.1)
                self.play(GrowFromCenter(b_brace), FadeIn(b_lbl), run_time=0.5)

        self.wait(0.3)

        # 填充
        fill = Polygon(tl, tr, br, bl, fill_color="#4ecdc4", fill_opacity=0.12, stroke_width=0)
        self.play(FadeIn(fill), run_time=1)
        self.wait(0.2)

        # 高
        mx = (tl[0] + tr[0]) / 2
        h_ln = DashedLine(
            [mx, tl[1], 0], [mx, bl[1], 0],
            color="#ff6b6b", stroke_width=3, dash_length=0.15,
        )
        h_lbl = MathTex(r"h", font_size=32, color="#ff6b6b", tex_template=LATEX)
        h_lbl.next_to(h_ln, RIGHT, buff=0.2)
        self.play(Create(h_ln), run_time=0.6)
        self.play(Write(h_lbl), run_time=0.5)
        self.wait(0.5)

        # --- 面积公式（LaTeX） ---
        ftitle = Text("面积公式", font_size=30, color="#ffd93d")
        ftitle.to_edge(RIGHT, buff=0.8).shift(UP * 1.5)

        formula = MathTex(
            r"S = \frac{(a + b) \times h}{2}",
            font_size=44, tex_template=LATEX,
        )
        formula.next_to(ftitle, DOWN, buff=0.3)

        f_box = SurroundingRectangle(
            VGroup(ftitle, formula), color="#ffd93d", buff=0.3, corner_radius=0.1,
        )
        self.play(Write(ftitle), run_time=0.5)
        self.play(Write(formula), run_time=1)
        self.play(Create(f_box), run_time=0.5)
        self.wait(0.5)

        # 分解
        parts = VGroup(
            MathTex(r"a", font_size=30, color="#4ecdc4", tex_template=LATEX),
            Text(" + ", font_size=26, color=WHITE),
            MathTex(r"b", font_size=30, color=ORANGE, tex_template=LATEX),
            Text("  求和  ", font_size=26, color=WHITE),
            Text("× h", font_size=26, color="#ff6b6b"),
            Text("  ÷ 2", font_size=26, color=WHITE),
        ).arrange(RIGHT, buff=0.1)
        parts.next_to(f_box, DOWN, buff=0.5)
        for p in parts:
            self.play(FadeIn(p, shift=UP * 0.15), run_time=0.2)
        self.wait(1.5)

        # 数值实例
        ex = VGroup(
            Text("例：上底 = 4  下底 = 6  高 = 3", font_size=26, color="#aaaacc"),
            MathTex(
                r"S = \frac{(4 + 6) \times 3}{2} = 15",
                font_size=36, color="#ffd93d", tex_template=LATEX,
            ),
        ).arrange(DOWN, buff=0.3)
        ex.next_to(parts, DOWN, buff=0.6)
        self.play(FadeIn(ex[0]), run_time=0.6)
        self.play(FadeIn(ex[1]), run_time=0.8)
        self.wait(2)

        # =============================================
        # 第三幕：总结
        # =============================================
        self.play(*[FadeOut(m) for m in self.mobjects], run_time=1.5)
        self.wait(0.3)

        # 结果
        r1 = MathTex(
            r"3x^{2}y + 2y - 1 \quad \text{次数} = 3",
            font_size=40, tex_template=LATEX,
        )
        r2 = MathTex(
            r"S_{\text{梯形}} = \frac{(a + b) \times h}{2}",
            font_size=40, tex_template=LATEX,
        )
        results = VGroup(r1, r2).arrange(DOWN, buff=0.7)
        results.move_to(UP * 0.3)

        for r in results:
            b = SurroundingRectangle(r, buff=0.3, color="#4ecdc4", corner_radius=0.1)
            self.play(Write(r), Create(b), run_time=1)
            self.wait(0.4)

        thanks = Text("感 谢 观 看", font_size=60, color=WHITE, weight=BOLD)
        thanks.next_to(results, DOWN, buff=1.2)
        self.play(Write(thanks), run_time=1.5)
        self.play(thanks.animate.set_color(GOLD), run_time=1)
        self.wait(2)

        self.play(*[FadeOut(m) for m in self.mobjects], run_time=2)
