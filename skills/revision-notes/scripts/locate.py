#!/usr/bin/env python3
"""Locate generated revision-notes packs and fallback note files."""
from __future__ import annotations

import argparse
import json
import os
import time
from pathlib import Path

SKIP = {".git", ".hg", ".svn", "node_modules", ".venv", "venv", "__pycache__",
        "dist", "build", ".next", ".cache", "target", ".tox"}
MARKER = "<!-- revision-notes:manifest -->"


def load_set(pack: Path) -> dict | None:
    meta_path = pack / ".revision" / "meta.json"
    if not meta_path.exists():
        return None
    try:
        meta = json.loads(meta_path.read_text())
    except Exception:
        return None
    html = pack / "notes.html"
    pdf = pack / "notes.pdf"
    deep = meta.get("deep", {})
    deep_html = pack / deep.get("html", "deep-dive.html")
    deep_pdf = pack / deep.get("pdf", "deep-dive.pdf")
    deep_enabled = bool(deep.get("enabled")) and (deep_html.exists() or deep_pdf.exists())
    layer_names = list((meta.get("layers") or {}).keys()) or ["overview"]
    return {
        "root": str(pack),
        "schema": meta.get("schema", "revision-notes/v1"),
        "title": meta.get("title", ""),
        "course": meta.get("course", ""),
        "slug": meta.get("slug", ""),
        "layers": layer_names,
        "topics": [{"id": t.get("id"), "title": t.get("title"), "week": t.get("week")}
                   for t in meta.get("topics", [])],
        "html": str(html) if html.exists() else None,
        "pdf": str(pdf) if pdf.exists() else None,
        "deep": {
            "enabled": deep_enabled,
            "html": str(deep_html) if deep_html.exists() else None,
            "pdf": str(deep_pdf) if deep_pdf.exists() else None,
            "page_map": str(pack / ".revision" / deep.get("page_map", "deep-page-map.json")),
        },
        "manifest": str(meta_path),
        "mtime": max((p.stat().st_mtime for p in (meta_path, html, pdf, deep_html, deep_pdf) if p.exists()), default=0),
    }


def scan(root: Path, max_depth: int = 5) -> list[dict]:
    found = {}
    base = len(root.parts)
    for dirpath, dirnames, filenames in os.walk(root):
        depth = len(Path(dirpath).parts) - base
        if depth >= max_depth:
            dirnames[:] = []
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        p = Path(dirpath)
        if p.name == ".revision" and "meta.json" in filenames:
            pack = p.parent
            item = load_set(pack)
            if item:
                found[str(pack)] = item
        if "README.md" in filenames:
            try:
                if MARKER in (p / "README.md").read_text(errors="ignore"):
                    item = load_set(p)
                    if item:
                        found[str(p)] = item
            except Exception:
                pass
    return list(found.values())


def fallbacks(root: Path, max_depth: int = 3) -> list[dict]:
    out = []
    base = len(root.parts)
    for dirpath, dirnames, filenames in os.walk(root):
        depth = len(Path(dirpath).parts) - base
        if depth >= max_depth:
            dirnames[:] = []
        dirnames[:] = [d for d in dirnames if d not in SKIP and d != ".revision"]
        for name in filenames:
            low = name.lower()
            if not low.endswith((".pdf", ".md", ".html")):
                continue
            if any(k in low for k in ("note", "revision", "summary", "cheatsheet", "study", "deep", "dive")):
                p = Path(dirpath) / name
                out.append({
                    "path": str(p),
                    "kind": p.suffix.lstrip("."),
                    "size": p.stat().st_size,
                    "mtime": p.stat().st_mtime,
                })
    return sorted(out, key=lambda x: x["mtime"], reverse=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".", help="directory to search")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-depth", type=int, default=5)
    args = ap.parse_args()

    root = Path(args.root).expanduser().resolve()
    sets = sorted(scan(root, args.max_depth), key=lambda x: x["mtime"], reverse=True)
    fb = fallbacks(root)
    payload = {"root": str(root), "sets": sets, "fallbacks": fb}

    if args.json:
        print(json.dumps(payload, indent=2))
        return 0

    if not sets:
        print("No generated revision-notes packs found.")
    for s in sets:
        print(f"\n{s['title']}  ({s['course']})")
        print(f"  {s['root']}")
        print(f"  topics: {', '.join(t['title'] for t in s['topics'][:8])}")
        print(f"  layers: {', '.join(s.get('layers', ['overview']))}")
    if fb:
        print("\nFallback note files:")
        for f in fb[:12]:
            print(f"  {f['path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
