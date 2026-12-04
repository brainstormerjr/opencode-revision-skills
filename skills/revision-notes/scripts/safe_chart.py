#!/usr/bin/env python3
"""Rasterise inline SVG charts in an HTML fragment and inline them as PNG data URIs.

WeasyPrint can clip an inline SVG that lands at the top of a printed page. Replacing
the SVG with an <img> is the reliable fix. Requires cairosvg.
"""
from __future__ import annotations

import argparse
import base64
import re
import shutil
from pathlib import Path

SVG_RE = re.compile(r"<svg\b.*?</svg>", re.S | re.I)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True, help="HTML fragment to edit in place")
    ap.add_argument("--width", type=int, default=1600, help="output PNG width in pixels")
    ap.add_argument("--backup", action="store_true")
    args = ap.parse_args()

    try:
        import cairosvg
    except Exception:
        raise SystemExit("cairosvg not installed. Run: pip install cairosvg")

    path = Path(args.file).expanduser().resolve()
    text = path.read_text()
    if args.backup:
        shutil.copyfile(path, path.with_suffix(path.suffix + ".bak"))

    count = 0
    warnings = []

    def repl(match: re.Match) -> str:
        nonlocal count
        svg = match.group(0)
        if re.search(r"<text[^>]*>[^<]*<su[bp]>", svg):
            warnings.append("SVG text contains <sup>/<sub>; use Unicode or plain text for reliable rendering")
        try:
            png = cairosvg.svg2png(bytestring=svg.encode(), output_width=args.width)
        except Exception as exc:
            warnings.append(f"could not rasterise one SVG: {exc}")
            return svg
        b64 = base64.b64encode(png).decode()
        count += 1
        return (
            '<img class="chart-img" '
            f'src="data:image/png;base64,{b64}" alt="chart">'
        )

    new = SVG_RE.sub(repl, text)
    path.write_text(new)
    print(f"Replaced {count} inline SVG(s) in {path}")
    for w in sorted(set(warnings)):
        print(f"WARN {w}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
