#!/usr/bin/env python3
"""Check the tools needed to build and QA revision notes."""
from __future__ import annotations

import importlib.util
import shutil
import sys

CHECKS = [
    ("python3", "required", "Python 3.9+"),
    ("weasyprint", "required", "HTML -> PDF renderer"),
    ("pdftoppm", "required", "PDF -> PNG (QA contact sheets)"),
    ("pdfinfo", "required", "PDF metadata / page count"),
    ("pdftotext", "required", "PDF text extraction / page map"),
    ("cairosvg", "recommended", "SVG -> PNG (prevents WeasyPrint chart clipping)"),
    ("PIL", "recommended", "Pillow: QA contact sheets and blank-page checks"),
    ("fc-list", "optional", "font inspection"),
]


def module_ok(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def main() -> int:
    missing_required = []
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
                missing_required.append(name)

    print("\nInstall hints")
    print("  pip install weasyprint cairosvg pillow")
    print("  Debian/Ubuntu: sudo apt install poppler-utils fonts-noto")
    print("  macOS: brew install poppler && pip install weasyprint cairosvg pillow")

    if missing_required:
        print("\nMissing required tools: " + ", ".join(missing_required))
        return 1
    print("\nAll required tools are present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
