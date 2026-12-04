#!/usr/bin/env python3
"""Pre-render LaTeX math in the generated HTML.

Two modes:
  node    -> MathJax SVG embedded in the HTML (works in browsers AND WeasyPrint PDFs)
  browser -> leave delimiters in place and inject the bundled MathJax at runtime
             (works in a browser; WeasyPrint cannot run JavaScript)

The build script calls this automatically. Node + mathjax-full are optional.
"""
from __future__ import annotations

import re
import shutil
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RENDER_JS = HERE / "math" / "render.js"
MATHJAX_DIR = HERE / "math" / "node_modules" / "mathjax-full"
BUNDLE = ROOT / "assets" / "mathjax-tex-svg.js"

MATH_DELIM = re.compile(r"\\\(|\\\[|\$\$")


def has_math(html: str) -> bool:
    return bool(MATH_DELIM.search(html or ""))


def node_available() -> bool:
    return bool(shutil.which("node")) and RENDER_JS.exists() and MATHJAX_DIR.exists()


def render(html: str) -> tuple[str, str]:
    """Return (html, mode). Mode is none | node | browser | browser-missing."""
    if not has_math(html):
        return html, "none"
    if node_available():
        proc = subprocess.run(
            ["node", str(RENDER_JS)],
            input=html,
            text=True,
            capture_output=True,
        )
        if proc.returncode == 0:
            return proc.stdout, "node"
        # Fall through to browser mode if MathJax errors on this document.
    if BUNDLE.exists():
        return html, "browser"
    return html, "browser-missing"


def browser_script() -> str:
    """The runtime MathJax bootstrap, including the bundled TeX->SVG engine."""
    if not BUNDLE.exists():
        return ""
    bundle = BUNDLE.read_text()
    return (
        "<!-- MathJax (Apache-2.0) bundled for offline math rendering; see assets/MATHJAX_LICENSE. -->\n"
        "<script>\n"
        "window.MathJax = {\n"
        "  tex: {\n"
        "    inlineMath: [['\\\\\\(', '\\\\\\)']],\n"
        "    displayMath: [['\\\\[', '\\\\]'], ['$$', '$$']],\n"
        "    processEscapes: true\n"
        "  },\n"
        "  svg: { fontCache: 'global' },\n"
        "  options: { skipHtmlTags: ['script', 'noscript', 'style', 'textarea', 'pre', 'code'] }\n"
        "};\n"
        "</script>\n"
        "<script>\n"
        + bundle
        + "\n</script>\n"
    )
