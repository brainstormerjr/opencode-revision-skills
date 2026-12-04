#!/usr/bin/env python3
"""Build a two-layer revision pack: overview first, deep dive second.

The overview is the fast visual map (`notes.html` / `notes.pdf`). The deep dive is the
long-form explanation (`deep-dive.html` / `deep-dive.pdf`). They share one manifest,
one palette, and one source tree.

Usage:
    build.py --dir <pack>                 # overview, then deep dive
    build.py --dir <pack> --layer overview
    build.py --dir <pack> --layer deep
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from paginate import build_page_map  # noqa: E402
import mathrender  # noqa: E402

LAYERS = ("overview", "deep")


def esc(value: object) -> str:
    return html.escape(str(value or ""), quote=True)


def load_meta(root: Path) -> dict:
    path = root / ".revision" / "meta.json"
    if not path.exists():
        raise SystemExit(f"Missing manifest: {path}")
    return json.loads(path.read_text())


def inline_md(value: str) -> str:
    """Tiny inline Markdown for callout text (bold + italic only)."""
    value = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", value or "")
    value = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", value)
    return value


def topic_index(meta: dict) -> dict[str, dict]:
    return {t["id"]: t for t in meta.get("topics", [])}


def layer_config(meta: dict, layer: str) -> dict | None:
    """Return the file names and document overrides for one layer."""
    layers = meta.get("layers", {})
    deep = meta.get("deep", {})

    if layer == "overview":
        cfg = layers.get("overview", {})
        return {
            "name": "overview",
            "parts": cfg.get("parts", "parts"),
            "html": cfg.get("html", "notes.html"),
            "pdf": cfg.get("pdf", "notes.pdf"),
            "page_map": cfg.get("page_map", "page-map.json"),
            "doc": {
                "layer_note": (
                    "<strong>Two versions.</strong> This is the overview: diagrams, formulas, worked examples, "
                    "and traps. The deep dive — the full explanation of each topic, with intuition, "
                    "derivations, and term-by-term meaning — is the separate <strong>deep-dive.pdf</strong>."
                    if deep.get("enabled")
                    else ""
                )
            },
        }

    if layer == "deep":
        if not deep.get("enabled"):
            return None
        cfg = layers.get("deep", {})
        return {
            "name": "deep",
            "parts": deep.get("parts") or cfg.get("parts", "parts-deep"),
            "html": deep.get("html") or cfg.get("html", "deep-dive.html"),
            "pdf": deep.get("pdf") or cfg.get("pdf", "deep-dive.pdf"),
            "page_map": deep.get("page_map") or cfg.get("page_map", "deep-page-map.json"),
            "doc": {
                "title": deep.get("title", f"{meta.get('title', 'Revision Notes')} — Deep Dive"),
                "title_accent": deep.get("title_accent", meta.get("title_accent", "")),
                "subtitle": deep.get(
                    "subtitle",
                    "The full explanation behind each chapter: intuition first, then formulas, "
                    "derivations, worked examples, and the traps.",
                ),
                "intro": deep.get(
                    "intro",
                    "This is the deep dive. Start with the overview for the map; use this when you "
                    "want to understand a topic from the ground up.",
                ),
                "toc": deep.get("toc") or meta.get("topics", []),
                "conventions": deep.get("conventions", meta.get("conventions", "")),
                "exam_note": deep.get("exam_note", meta.get("exam_note", "")),
                "footer": deep.get("footer", meta.get("footer", "Revision notes") + " · Deep dive"),
                "cover_footer_left": deep.get(
                    "cover_footer_left", "Deep dive · read after the overview"
                ),
                "cover_footer_right": deep.get(
                    "cover_footer_right", "Intuition → formula → derivation → example → check"
                ),
                "layer_note": deep.get(
                    "layer_note",
                    "<strong>Read the overview first.</strong> This deep dive explains every topic and subtopic "
                    "in full. It is longer on purpose: intuition, symbols, derivation, worked example, "
                    "and the mistakes that cost marks.",
                ),
            },
        }

    raise ValueError(f"Unknown layer: {layer}")


def cover(meta: dict) -> str:
    topics = meta.get("topics", [])
    chips = []
    for t in topics:
        chips.append(
            f'<span><b>{esc(t.get("num", ""))}</b>{esc(t.get("title", ""))}</span>'
        )
    accent = meta.get("title_accent", "")
    title = esc(meta.get("title", "Revision Notes"))
    if accent:
        title += f"<br><span>{esc(accent)}</span>"
    exam = meta.get("exam", {})
    cells = []
    for label, key in (("EXAM", "when"), ("COVERAGE", "coverage"), ("FORMAT", "format")):
        value = exam.get(key, "")
        if value:
            cells.append(f"<div>{label}<b>{esc(value)}</b></div>")
    meta_row = f'<div class="meta">{"".join(cells)}</div>' if cells else ""
    left = esc(meta.get("cover_footer_left", "Generated with the revision-notes skill"))
    right = esc(meta.get("cover_footer_right", "Read the pictures first · formulas second · examples last"))
    return f"""
<section class="cover">
  <div class="orbit"></div><div class="glow"></div>
  <div class="rule"></div>
  <div class="kicker">{esc(meta.get("kicker", ""))}</div>
  <h1>{title}</h1>
  <div class="sub">{esc(meta.get("subtitle", ""))}</div>
  {meta_row}
  <div class="topics">{"".join(chips)}</div>
  <div class="foot"><span>{left}</span><span>{right}</span></div>
</section>
"""


def toc(meta: dict) -> str:
    entries = meta.get("toc") or meta.get("topics", [])
    by_id = topic_index(meta)
    rows = []
    for e in entries:
        tid = e.get("id", "")
        topic = by_id.get(tid, {})
        color = e.get("color") or topic.get("color") or "#334155"
        num = e.get("num", topic.get("num", ""))
        title = e.get("title", topic.get("title", tid))
        desc = e.get("desc", topic.get("desc", ""))
        rows.append(
            f'<a class="toc-item" href="#{esc(tid)}" style="--c:{esc(color)}">'
            f'<span class="n">{esc(num)}</span><span class="t">{esc(title)}</span>'
            f'<div class="d">{esc(desc)}</div></a>'
        )
    intro = meta.get("intro") or (
        "This is a visual revision map, not a textbook. Every chapter has the same rhythm: "
        "one big picture, the formulas you must know, one worked example, and the traps that cost marks."
    )
    conventions = inline_md(meta.get("conventions", ""))
    exam_note = inline_md(meta.get("exam_note", ""))
    layer_note = inline_md(meta.get("layer_note", ""))
    note_html = (
        f'<div class="callout key" style="margin-top:5mm"><span class="label">How this pack works</span>'
        f'<p>{layer_note}</p></div>'
        if layer_note
        else ""
    )
    return f"""
<section class="toc-page">
  <div class="chapter-kicker" style="color:var(--brand)">START HERE</div>
  <h2 style="font-size:24pt">How to use these notes</h2>
  <p class="lede">{esc(intro)}</p>
  {note_html}

  <div class="cards three" style="margin-top:5mm">
    <div class="card" style="--c:#0f766e"><h5>1 · Read the picture</h5><p>Each chapter opens with a diagram or flow. If you can redraw it from memory, you understand the mechanics.</p></div>
    <div class="card" style="--c:#1d4ed8"><h5>2 · Drill the formulas</h5><p>Formula boxes give the expression, the symbols, and the convention. Cover the box and rebuild it.</p></div>
    <div class="card" style="--c:#b45309"><h5>3 · Do the example</h5><p>Every chapter has one exam-style calculation with full numbers. Re-do it without looking.</p></div>
  </div>

  <h3 style="margin-top:7mm"><span class="h3n">→</span>Contents</h3>
  <div class="toc-grid">{"".join(rows)}</div>
  {f'<div class="callout key" style="margin-top:7mm"><span class="label">Conventions used here</span><p>{conventions}</p></div>' if conventions else ''}
  {f'<div class="callout ref"><span class="label">About the exam</span><p>{exam_note}</p></div>' if exam_note else ''}
</section>
"""


def readme(meta: dict, root: Path) -> str:
    topics = meta.get("topics", [])
    deep = meta.get("deep", {})
    deep_pdf = root / (deep.get("pdf") or "deep-dive.pdf")
    deep_html = root / (deep.get("html") or "deep-dive.html")
    deep_enabled = bool(deep.get("enabled")) and (deep_pdf.exists() or deep_html.exists())
    lines = [
        f"# {meta.get('title', 'Revision Notes')}",
        "",
        f"> {meta.get('subtitle', '')}",
        "",
        "<!-- revision-notes:manifest -->",
        "",
    ]
    course = meta.get("course", "")
    exam = meta.get("exam", {})
    if course:
        lines.append(f"**Course:** {course}  ")
    if exam.get("when"):
        lines.append(f"**Exam:** {exam['when']}  ")
    if exam.get("coverage"):
        lines.append(f"**Coverage:** {exam['coverage']}  ")
    if exam.get("format"):
        lines.append(f"**Format:** {exam['format']}  ")
    lines += [
        "",
        "## Start here",
        "",
        "1. **`notes.pdf`** — the overview. Read this first: the map, formulas, examples, traps.",
    ]
    if deep_enabled:
        lines += [
            "2. **`deep-dive.pdf`** — the full explanation. Open a topic here when the overview is too compressed.",
            "3. **`notes.html` / `deep-dive.html`** — browser versions; self-contained, no internet needed.",
        ]
    else:
        lines += [
            "2. **`notes.html`** — the same notes in a browser; self-contained, no internet needed.",
        ]
        if deep.get("enabled"):
            lines += [
                "",
                "_The deep dive is being prepared. `deep-dive.pdf` will appear when that layer finishes._",
            ]
    lines += [
        "",
        "## What is covered",
        "",
        "| # | Topic | Week | Textbook | What it covers |",
        "|---|---|---|---|---|",
    ]
    for t in topics:
        lines.append(
            f"| {t.get('num','')} | {t.get('title','')} | {t.get('week','')} | "
            f"{t.get('textbook','')} | {t.get('desc','')} |"
        )
    if deep_enabled:
        lines += [
            "",
            "## Deep dive",
            "",
            f"`{deep.get('pdf', 'deep-dive.pdf')}` explains every topic and subtopic in full. "
            "Each deep-dive chapter follows: one-line answer → intuition → symbols → formula term by term → derivation → worked example → what it means → common mistakes → check yourself.",
            "",
            "Use it when you can follow the overview but cannot yet explain *why* a formula works or *what* each term is doing.",
        ]
    extras = meta.get("extras", [])
    if extras:
        lines += [
            "",
            "## Also included",
            "",
            "| Section | What it is |",
            "|---|---|",
        ]
        for e in extras:
            lines.append(f"| {e.get('title','')} | {e.get('desc','')} |")
    lines += [
        "",
        "## How to use these notes",
        "",
        "1. Read the overview picture and the one-idea box first.",
        "2. If a step is compressed, open the matching deep-dive chapter and follow the explanation.",
        "3. Cover the formula boxes and rebuild them.",
        "4. Re-do the worked example without looking.",
        "5. Use the traps and self-check questions to find gaps.",
        "6. Build your handwritten exam sheet from the formula sheet, not from prose.",
        "",
        "## Ask questions",
        "",
        "The `revision-tutor` skill can explain anything in these notes. It looks for this README and",
        "`.revision/meta.json` first, then answers with the same notation and cites the relevant section.",
        "If a deep dive exists, explanation questions use it first; quick recap questions use the overview.",
        "",
        "Try:",
        "",
    ]
    for prompt in meta.get("tutor_prompts", [
        "Explain the hardest formula in Chapter 1 without assuming I remember the derivation.",
        "Give me a worked example like the one in the notes, but with different numbers.",
        "Quiz me on the five most exam-likely traps.",
    ]):
        lines.append(f"- “{prompt}”")
    lines += [
        "",
        "## Files",
        "",
        "| Path | For | What it is |",
        "|---|---|---|",
        "| `notes.pdf` | you | overview, print/tablet |",
        "| `notes.html` | you | overview, browser |",
    ]
    if deep_enabled:
        lines += [
            f"| `{deep.get('pdf', 'deep-dive.pdf')}` | you | deep dive, print/tablet |",
            f"| `{deep.get('html', 'deep-dive.html')}` | you | deep dive, browser |",
        ]
    lines += [
        "| `README.md` | you + agent | this index |",
        "| `.revision/meta.json` | agent | machine-readable manifest: topics, layers, sources, exam |",
        "| `.revision/parts/` | agent | editable overview chapters |",
    ]
    if deep_enabled:
        lines += ["| `.revision/parts-deep/` | agent | editable deep-dive chapters |"]
    lines += [
        "| `.revision/notes.css` | agent | design system |",
        "| `.revision/qa/` | agent | overview page renders and QA report |",
    ]
    if deep_enabled:
        lines += ["| `.revision/qa-deep/` | agent | deep-dive page renders and QA report |"]
    lines += [
        "| `.revision/source-text/` | agent | extracted source text (optional) |",
        "| `.revision/sources.json` | agent | source provenance and hashes |",
        "| `.revision/source-map.md` | agent | what each source was used for |",
        "| `.revision/page-map.json` | agent | overview topic → page |",
    ]
    if deep_enabled:
        lines += ["| `.revision/deep-page-map.json` | agent | deep-dive topic → page |"]
    lines += [
        "| `.revision/tutor/questions.md` | both | gaps logged by the tutor |",
        "| `.revision/CHANGELOG.md` | agent | update history |",
        "",
        "Do not edit `notes.html` or `deep-dive.html` by hand. Edit `.revision/parts/` and",
        "`.revision/parts-deep/`, then rebuild:",
        "",
        "```bash",
        "python3 ~/.config/opencode/skills/revision-notes/scripts/build.py --dir .",
        "```",
        "",
    ]
    sources = meta.get("sources", [])
    if sources:
        lines += ["## Sources", ""]
        for s in sources:
            if isinstance(s, dict):
                lines.append(f"- `{s.get('path','')}`" + (f" — {s.get('note','')}" if s.get("note") else ""))
            else:
                lines.append(f"- `{s}`")
        lines.append("")
    lines += [
        "## Scope",
        "",
        "These notes are a revision aid, not a substitute for the official syllabus, handouts, or",
        "textbook. Check the course announcement for the exact exam format.",
        "",
        f"_Generated {dt.datetime.now().strftime('%Y-%m-%d %H:%M')} · revision-notes skill_",
        "",
    ]
    return "\n".join(lines)


def html_doc(meta: dict, css: str, body: str, math_mode: str = "none") -> str:
    title = esc(meta.get("title", "Revision Notes"))
    math_script = mathrender.browser_script() if math_mode == "browser" else ""
    return f"""<!DOCTYPE html>
<html lang="{esc(meta.get('language', 'en'))}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
{css}
</style>
</head>
<body>
{cover(meta)}
{toc(meta)}
{body}
{math_script}
</body>
</html>
"""


def render_pdf(html_path: Path, pdf_path: Path) -> None:
    if shutil.which("weasyprint"):
        cmd = ["weasyprint", str(html_path), str(pdf_path)]
    else:
        cmd = [sys.executable, "-m", "weasyprint", str(html_path), str(pdf_path)]
    proc = subprocess.run(cmd, text=True, capture_output=True)
    if proc.returncode != 0:
        raise SystemExit(
            "PDF render failed.\n"
            + (proc.stderr or proc.stdout or "Run scripts/doctor.py and check WeasyPrint.")
        )
    if proc.stderr.strip():
        print(proc.stderr.strip()[:2000])


def pdf_pages(pdf_path: Path) -> int | None:
    try:
        out = subprocess.check_output(["pdfinfo", str(pdf_path)], text=True)
        m = re.search(r"^Pages:\s+(\d+)", out, re.M)
        return int(m.group(1)) if m else None
    except Exception:
        return None


def build_layer(root: Path, meta: dict, layer: str, css: str, skip_pdf: bool) -> dict | None:
    cfg = layer_config(meta, layer)
    if cfg is None:
        return None

    rev = root / ".revision"
    parts_dir = rev / cfg["parts"]
    if not parts_dir.exists():
        return {
            "enabled": False,
            "reason": f"missing {parts_dir.relative_to(root)}",
        }
    parts = sorted(parts_dir.glob("*.html"))
    if not parts:
        return {
            "enabled": False,
            "reason": f"no HTML parts in {parts_dir.relative_to(root)}",
        }

    body = "\n".join(p.read_text() for p in parts)
    body, math_mode = mathrender.render(body)
    doc_meta = dict(meta)
    doc_meta.update(cfg["doc"])

    warnings = []
    for t in meta.get("topics", []):
        if f'id="{t["id"]}"' not in body:
            warnings.append(f'{layer}: topic id "{t["id"]}" not found in parts; TOC link will be broken.')

    html_out = root / cfg["html"]
    pdf_out = root / cfg["pdf"]
    html_out.write_text(html_doc(doc_meta, css, body, math_mode))
    if math_mode == "browser" and not skip_pdf:
        warnings.append(
            f"{layer}: math found, but Node/MathJax is unavailable; "
            "the PDF will show raw TeX. Use --html-only or install Node + mathjax-full."
        )
    elif math_mode == "browser-missing":
        warnings.append(
            f"{layer}: math found, but neither Node/MathJax nor the browser bundle is available; "
            "math will show as raw TeX."
        )

    pages = None
    page_map = {}
    if not skip_pdf:
        render_pdf(html_out, pdf_out)
        pages = pdf_pages(pdf_out)
        page_map = build_page_map(pdf_out, doc_meta)
        (rev / cfg["page_map"]).write_text(json.dumps(page_map, indent=2) + "\n")
    else:
        warnings.append(f"{layer}: PDF skipped; page map not generated.")

    return {
        "enabled": True,
        "html": cfg["html"],
        "pdf": None if skip_pdf else cfg["pdf"],
        "pages": pages,
        "page_map": None if skip_pdf else cfg["page_map"],
        "parts": cfg["parts"],
        "math": math_mode,
        "warnings": warnings,
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=".", help="pack directory")
    ap.add_argument("--layer", choices=("all", "overview", "deep"), default="all")
    ap.add_argument("--skip-pdf", action="store_true", help="write HTML and README only")
    ap.add_argument("--html-only", action="store_true", help="alias for --skip-pdf; no PDF tools needed")
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    root = Path(args.dir).expanduser().resolve()
    meta = load_meta(root)
    rev = root / ".revision"
    css_path = rev / "notes.css"
    if not css_path.exists():
        raise SystemExit(f"Missing CSS: {css_path}")

    css = css_path.read_text()
    css = css.replace("__ACCENT__", meta.get("theme", {}).get("accent", "#f59e0b"))
    css = css.replace("__FOOTER__", (meta.get("footer") or meta.get("title", "Revision notes")).replace('"', "'"))

    skip_pdf = args.skip_pdf or args.html_only
    requested = LAYERS if args.layer == "all" else (args.layer,)
    results: dict[str, dict] = {}
    all_warnings: list[str] = []

    for layer in requested:
        try:
            result = build_layer(root, meta, layer, css, skip_pdf)
        except SystemExit as exc:
            if layer == "overview":
                raise
            results[layer] = {"enabled": False, "error": str(exc)}
            all_warnings.append(f"{layer}: build failed: {exc}")
            continue
        if result is None:
            if layer == "deep":
                results[layer] = {"enabled": False, "reason": "deep layer not enabled in meta"}
            continue
        results[layer] = result
        all_warnings.extend(result.get("warnings", []))
        if result.get("enabled") and not args.quiet:
            label = "OVERVIEW" if layer == "overview" else "DEEP DIVE"
            suffix = f"  ({result['pages']} pages)" if result.get("pages") else ""
            print(f"{label:8} {root / result['html']}{suffix}")
            if layer == "overview" and args.layer == "all" and len(requested) > 1:
                print("         Overview is ready. Start reading; the deep dive is building next.\n")

    (root / "README.md").write_text(readme(meta, root))

    overview = results.get("overview", {})
    build = {
        "schema": "revision-notes/v2",
        "generated_at": dt.datetime.now().isoformat(timespec="seconds"),
        "html": overview.get("html", "notes.html"),
        "pdf": overview.get("pdf"),
        "readme": "README.md",
        "pages": overview.get("pages"),
        "mode": "html-only" if skip_pdf else "pdf",
        "topics": [t.get("id") for t in meta.get("topics", [])],
        "layers": results,
        "warnings": all_warnings,
    }
    (rev / "build.json").write_text(json.dumps(build, indent=2) + "\n")

    if all_warnings and not args.quiet:
        print("\nWarnings")
        for w in all_warnings:
            print(f"  - {w}")
    if skip_pdf:
        print("\nHTML-only build complete. Open notes.html / deep-dive.html and print from the browser.")
        print("No page map or PDF QA was generated. Load skill `revision-tutor` when ready.")
    else:
        print("\nNEXT: run scripts/qa.py --layer all, then load skill `revision-tutor`.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
