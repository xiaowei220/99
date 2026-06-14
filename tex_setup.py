"""LaTeX 模板 — xelatex + 中文支持"""
from manim import TexTemplate

LATEX_TPL = TexTemplate(
    tex_compiler="xelatex",
    output_format=".xdv",
    preamble=r"""
\usepackage{amsmath}
\usepackage{amssymb}
\usepackage{xeCJK}
\setCJKmainfont{SimHei}
""",
)
