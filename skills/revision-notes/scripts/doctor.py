#!/usr/bin/env python3
"""Check the tools needed to build and QA revision notes.

The skill itself installs with only Python. PDF generation is an optional
extra: HTML-only mode works on a clean macOS/Linux machine with no Homebrew,
no sudo, and no Poppler.
"""
from __future__ import annotations

import importlib.util
import shutil
import sys
from pathlib import Path

CHECKS = [
    ("python3", "required", "Python 3.9+ (needed to build the HTML pack)"),
    ("weasyprint", "optional", "HTML -> PDF renderer (enables PDF output)"),
    ("pdftoppm", "optional", "PDF -> PNG (QA contact sheets)"),
    ("pdfinfo", "optional", "PDF metadata / page count"),
    ("pdftotext", "optional", "PDF text extraction / page map"),
    ("cairosvg", "optional", "SVG -> PNG (prevents WeasyPrint chart clipping)"),
    ("PIL", "optional", "Pillow: QA contact sheets and blank-page checks"),
    ("fc-list", "optional", "font inspection"),
]


def module_ok(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def main() -> int:
    missing_core = []
    missing_optional = []
    print("revision-notes · dependency check\n")
    for name, level, why in CHECKS:
        if name == "python3":
            ok = sys.version_info >= (3, 9)
            version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
            shown = f"python {version}"
        elif name in {"cairosvg", "PIL"}:
            ok = module_ok(name)
            shown = "installed" if ok else "missing"
        else:
            path = shutil.which(name)
            ok = bool(path)
            shown = path or "missing"
        mark = "OK " if ok else ("!! " if level == "required" else "-- ")
        print(f"{mark}{name:<12} {level:<12} {shown}")
        if not ok:
            print(f"    why: {why}")
            if level == "required":
                missing_core.append(name)
            else:
                missing_optional.append(name)

    mathjax = (Path(__file__).resolve().parent / "math" / "node_modules" / "mathjax-full")
    print("\nMath rendering")
    print(f"  node:       {'found' if shutil.which('node') else 'missing'} (optional)")
    print(f"  mathjax-full: {'installed' if mathjax.exists() else 'missing'} (optional)")
    print("  Node + mathjax-full: embed MathJax SVG in HTML and PDF.")
    print("  Browser fallback: math renders in HTML; use HTML-only if PDF tools are missing.")
    print("  Setup for PDF math: cd scripts/math && npm install")

    print("\nHTML-only mode")
    print("  The skill can build notes.html / deep-dive.html without any of the optional PDF tools.")
    print("  Open the HTML in a browser and print to PDF if you want a PDF copy.")
    print("  No sudo, Homebrew, or system package install is required.")

    if missing_optional:
        print("\nOptional PDF tools missing: " + ", ".join(missing_optional))
        print("  To enable automated PDF output later, install WeasyPrint + Poppler.")
        print("  macOS (existing Homebrew): brew install pango libffi poppler")
        print("  Debian/Ubuntu: sudo apt install poppler-utils fonts-noto")
        print("  Python packages: pip install weasyprint cairosvg pillow")

    if missing_core:
        print("\nMissing required core: " + ", ".join(missing_core))
        print("  Install Python 3.9+ without sudo from https://www.python.org/downloads/")
        return 1
    print("\nCore is ready. Optional PDF tools are not required to install or use the skill.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
