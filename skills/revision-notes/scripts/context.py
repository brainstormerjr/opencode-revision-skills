#!/usr/bin/env python3
"""Print the relevant part of a revision-notes pack for a topic or query.

The pack may have two layers:
  overview  -> .revision/parts, .revision/page-map.json
  deep      -> .revision/parts-deep, .revision/deep-page-map.json

`--layer auto` prefers the deep dive when it exists, because the user is asking a question.
"""
from __future__ import annotations

import argparse
import html as html_lib
import json
import re
from html.parser import HTMLParser
from pathlib import Path

BLOCK = {"p", "div", "section", "article", "h1", "h2", "h3", "h4", "h5",
         "h6", "li", "tr", "br", "td", "th", "table", "ul", "ol"}
SKIP = {"script", "style", "svg"}


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip_depth += 1
        if tag in BLOCK:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in SKIP and self.skip_depth:
            self.skip_depth -= 1
        if tag in BLOCK:
            self.parts.append("\n")

    def handle_data(self, data):
        if not self.skip_depth:
            self.parts.append(data)

    def text(self):
        raw = "".join(self.parts)
        raw = html_lib.unescape(raw)
        raw = re.sub(r"[ \t]+", " ", raw)
        raw = re.sub(r"\n\s*\n+", "\n\n", raw)
        return raw.strip()


def strip_html(text: str) -> str:
    p = TextExtractor()
    p.feed(text)
    return p.text()


def read_page_map(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text())
    except Exception:
        return {}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=".")
    ap.add_argument("--topic", default="")
    ap.add_argument("--query", default="")
    ap.add_argument("--layer", choices=("auto", "overview", "deep"), default="auto")
    ap.add_argument("--max-chars", type=int, default=24000)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    root = Path(args.dir).expanduser().resolve()
    meta = json.loads((root / ".revision" / "meta.json").read_text())
    topics = meta.get("topics", [])
    if not args.topic:
        deep = meta.get("deep", {})
        print("Topics:")
        for t in topics:
            print(f"  {t.get('id'):24} {t.get('num','')}  {t.get('title','')}")
        print(f"\nLayers: overview{' + deep' if deep.get('enabled') else ''}")
        return 0

    needle = args.topic.lower().strip()
    matches = [t for t in topics if t.get("id") == needle]
    if not matches:
        matches = [t for t in topics if needle in t.get("id", "").lower() or needle in t.get("title", "").lower()]
    if not matches:
        print(f"No topic matched: {args.topic}")
        print("Available: " + ", ".join(t.get("id", "") for t in topics))
        return 1
    if len(matches) > 1:
        print("Multiple topics matched:")
        for t in matches:
            print(f"  {t.get('id'):24} {t.get('title')}")
        return 1
    t = matches[0]

    deep = meta.get("deep", {})
    deep_parts = root / ".revision" / deep.get("parts", "parts-deep")
    deep_part = deep_parts / t.get("deep_part", t.get("part", ""))
    deep_available = bool(deep.get("enabled")) and deep_part.exists()

    layer = args.layer
    if layer == "auto":
        layer = "deep" if deep_available else "overview"
    if layer == "deep" and not deep_available:
        if args.layer == "deep":
            print("Deep dive requested but not available; falling back to overview.")
        layer = "overview"

    if layer == "overview":
        part = root / ".revision" / "parts" / t.get("part", "")
        page_map_path = root / ".revision" / "page-map.json"
    else:
        part = deep_part
        page_map_path = root / ".revision" / deep.get("page_map", "deep-page-map.json")

    text = strip_html(part.read_text()) if part.exists() else ""
    if args.query:
        low = text.lower()
        q = args.query.lower()
        pos = low.find(q)
        if pos >= 0:
            half = args.max_chars // 2
            text = text[max(0, pos - half): pos + half]
            text = "… " + text + " …"
    if len(text) > args.max_chars:
        text = text[:args.max_chars] + "\n… [truncated]"

    page = read_page_map(page_map_path).get(t["id"], {}).get("page")
    overview_page = read_page_map(root / ".revision" / "page-map.json").get(t["id"], {}).get("page")
    deep_page = read_page_map(root / ".revision" / deep.get("page_map", "deep-page-map.json")).get(t["id"], {}).get("page")

    payload = {
        "root": str(root),
        "topic": t,
        "layer": layer,
        "deep_available": deep_available,
        "page": page,
        "overview_page": overview_page,
        "deep_page": deep_page,
        "part": str(part),
        "text": text,
    }
    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    print(f"# {t.get('title')}")
    print(f"Week: {t.get('week','')} | Textbook: {t.get('textbook','')}")
    print(f"Layer: {layer}" + (" (deep dive)" if layer == "deep" else " (overview)"))
    if page:
        label = "Deep dive page" if layer == "deep" else "Overview page"
        print(f"{label}: {page}")
    if layer == "deep" and overview_page:
        print(f"Overview page: {overview_page}")
    if layer == "overview" and deep_page:
        print(f"Deep dive also available at page: {deep_page}")
    print(f"Part: {part}")
    print("\n---\n")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
