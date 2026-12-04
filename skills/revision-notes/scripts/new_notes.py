#!/usr/bin/env python3
"""Scaffold a two-layer revision-notes pack.

Creates:
  <dir>/.revision/meta.json
  <dir>/.revision/notes.css
  <dir>/.revision/parts/NN_topic.html          # overview
  <dir>/.revision/parts-deep/NN_topic.html     # deep dive
  <dir>/.revision/qa/
  <dir>/.revision/qa-deep/
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

PALETTE = [
    ("#6d28d9", "#f5f3ff", "#ddd6fe"),
    ("#0f766e", "#f0fdfa", "#99f6e4"),
    ("#1d4ed8", "#eff6ff", "#bfdbfe"),
    ("#0891b2", "#ecfeff", "#a5f3fc"),
    ("#15803d", "#f0fdf4", "#bbf7d0"),
    ("#b45309", "#fffbeb", "#fde68a"),
    ("#c2410c", "#fff7ed", "#fed7aa"),
    ("#be185d", "#fdf2f8", "#fbcfe8"),
]

DEFAULT_CONVENTIONS = (
    "Rates are annual unless a formula says otherwise. State the compounding "
    "convention and the accrual factor before substituting numbers. "
    "<strong>bp</strong> means basis point = 0.01% = 0.0001."
)


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "topic"


def render_template(template: str, topic: dict) -> str:
    return (template
            .replace("{{ID}}", topic["id"])
            .replace("{{NUM}}", topic["num"])
            .replace("{{TITLE}}", topic["title"])
            .replace("{{WEEK}}", topic["week"])
            .replace("{{TEXTBOOK}}", topic["textbook"])
            .replace("{{DESC}}", topic["desc"])
            .replace("{{WEIGHT}}", topic["weight"])
            .replace("{{DOTS}}", topic["dots"])
            .replace("{{COLOR}}", topic["color"])
            .replace("{{LIGHT}}", topic["light"])
            .replace("{{MID}}", topic["mid"]))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, help="output pack directory")
    ap.add_argument("--title", default="Revision Notes")
    ap.add_argument("--title-accent", default="")
    ap.add_argument("--course", default="")
    ap.add_argument("--kicker", default="")
    ap.add_argument("--subtitle", default="A visual revision guide.")
    ap.add_argument("--topics", default="Topic 1,Topic 2", help="comma-separated topic names")
    ap.add_argument("--accent", default="#f59e0b")
    ap.add_argument("--deep-title", default="Deep Dive")
    ap.add_argument("--deep-subtitle", default=(
        "The full explanation behind each chapter: intuition first, then formulas, "
        "derivations, worked examples, and the traps."
    ))
    ap.add_argument("--no-deep", action="store_true", help="build overview only")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    root = Path(args.dir).expanduser().resolve()
    if root.exists() and any(root.iterdir()) and not args.force:
        print(f"Refusing to overwrite non-empty directory: {root}\nUse --force if you mean it.")
        return 1
    rev = root / ".revision"
    parts = rev / "parts"
    parts_deep = rev / "parts-deep"
    qa = rev / "qa"
    qa_deep = rev / "qa-deep"
    for p in (parts, qa):
        p.mkdir(parents=True, exist_ok=True)
    if not args.no_deep:
        for p in (parts_deep, qa_deep):
            p.mkdir(parents=True, exist_ok=True)

    skill = Path(__file__).resolve().parent.parent
    css_src = skill / "assets" / "notes.css"
    css_dst = rev / "notes.css"
    shutil.copyfile(css_src, css_dst)

    names = [n.strip() for n in args.topics.split(",") if n.strip()] or ["Topic 1"]
    topics = []
    for i, name in enumerate(names, 1):
        color, light, mid = PALETTE[(i - 1) % len(PALETTE)]
        sid = slugify(name)
        part = f"{i:02d}_{sid}.html"
        topics.append({
            "id": sid,
            "num": f"{i:02d}",
            "title": name,
            "week": "",
            "textbook": "",
            "desc": "What this chapter covers.",
            "part": part,
            "deep_part": part,
            "weight": "CORE",
            "dots": "●●●○○",
            "color": color,
            "light": light,
            "mid": mid,
        })

    deep_enabled = not args.no_deep
    meta = {
        "schema": "revision-notes/v2",
        "title": args.title,
        "title_accent": args.title_accent,
        "subtitle": args.subtitle,
        "kicker": args.kicker or args.course,
        "course": args.course,
        "slug": slugify(args.title),
        "exam": {"when": "", "coverage": "", "format": ""},
        "topics": topics,
        "toc": [{k: t[k] for k in ("id", "num", "title", "desc", "color")} for t in topics],
        "layers": {
            "overview": {
                "html": "notes.html",
                "pdf": "notes.pdf",
                "parts": "parts",
                "page_map": "page-map.json",
            },
            "deep": {
                "html": "deep-dive.html",
                "pdf": "deep-dive.pdf",
                "parts": "parts-deep",
                "page_map": "deep-page-map.json",
            },
        },
        "deep": {
            "enabled": deep_enabled,
            "title": args.deep_title,
            "title_accent": args.title_accent,
            "subtitle": args.deep_subtitle,
            "parts": "parts-deep",
            "html": "deep-dive.html",
            "pdf": "deep-dive.pdf",
            "page_map": "deep-page-map.json",
            "intro": (
                "This is the deep dive. Start with the overview for the map; use this when you "
                "want to understand a topic from the ground up."
            ),
            "toc": [{k: t[k] for k in ("id", "num", "title", "desc", "color")} for t in topics],
        },
        "conventions": DEFAULT_CONVENTIONS,
        "exam_note": "Check Canvas / the course announcement for the exact exam format.",
        "sources": [],
        "footer": (args.course + " · Revision notes") if args.course else "Revision notes",
        "theme": {"accent": args.accent},
    }
    (rev / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")

    overview_example = (skill / "assets" / "example-topic.html").read_text()
    deep_example = (skill / "assets" / "example-deep-topic.html").read_text()
    for t in topics:
        (parts / t["part"]).write_text(render_template(overview_example, t))
        if deep_enabled:
            (parts_deep / t["deep_part"]).write_text(render_template(deep_example, t))

    print(f"Created {root}")
    print("Next:")
    print(f"  1. Edit {rev / 'meta.json'}")
    print(f"  2. Write the overview in {parts}")
    if deep_enabled:
        print(f"  3. Write the deep dive in {parts_deep}")
    step = 4 if deep_enabled else 3
    print(f"  {step}. Extract sources: python3 scripts/extract_sources.py --dir {root} <files...>")
    print(f"  {step + 1}. Build overview:  python3 scripts/build.py --dir {root} --layer overview")
    if deep_enabled:
        print(f"  {step + 2}. Build deep dive: python3 scripts/build.py --dir {root} --layer deep")
        print(f"  {step + 3}. Build both:      python3 scripts/build.py --dir {root}")
        print(f"  {step + 4}. QA:              python3 scripts/qa.py --dir {root} --layer all")
    else:
        print(f"  {step + 2}. QA:              python3 scripts/qa.py --dir {root} --layer overview")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
