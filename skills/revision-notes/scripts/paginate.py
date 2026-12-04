#!/usr/bin/env python3
"""Map topic ids to PDF page numbers by searching the rendered text.

Works for either layer:
    paginate.py --dir <pack> --layer overview
    paginate.py --dir <pack> --layer deep
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path


def norm(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


def build_page_map(pdf_path: Path, meta: dict) -> dict:
    try:
        text = subprocess.check_output(
            ["pdftotext", "-layout", str(pdf_path), "-"], text=True
        )
    except Exception:
        return {}
    pages = text.split("\f")
    if pages and not pages[-1].strip():
        pages = pages[:-1]

    # Skip cover and front matter. Find the last front-matter page in the first
    # few pages, so a two-page TOC or a "how to use" page does not create false
    # matches for chapter titles.
    start = 2
    for i, page_text in enumerate(pages[:6]):
        n = norm(page_text)
        if "contents" in n or "how to use" in n:
            start = max(start, i + 1)

    result = {}
    for t in meta.get("topics", []):
        title = t.get("page_match") or t.get("title", "")
        needle = norm(title)
        page = None
        if needle:
            for i, page_text in enumerate(pages[start:], start + 1):
                if needle in norm(page_text):
                    page = i
                    break
        result[t["id"]] = {"page": page, "title": t.get("title", "")}
    return result


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=".")
    ap.add_argument("--layer", choices=("overview", "deep"), default="overview")
    args = ap.parse_args()
    root = Path(args.dir).expanduser().resolve()
    meta = json.loads((root / ".revision" / "meta.json").read_text())
    if args.layer == "overview":
        pdf = root / "notes.pdf"
        out = root / ".revision" / "page-map.json"
    else:
        deep = meta.get("deep", {})
        pdf = root / deep.get("pdf", "deep-dive.pdf")
        out = root / ".revision" / deep.get("page_map", "deep-page-map.json")
    if not pdf.exists():
        raise SystemExit(f"Missing {pdf}; build first.")
    mapping = build_page_map(pdf, meta)
    out.write_text(json.dumps(mapping, indent=2) + "\n")
    for tid, item in mapping.items():
        print(f"{tid:24} page {item['page']}  {item['title']}")
    print(f"\nWrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
