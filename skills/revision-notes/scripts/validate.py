#!/usr/bin/env python3
"""Validate a two-layer revision-notes pack before handing it to the user."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


def check_html(path: Path, label: str, errors: list[str], warnings: list[str]) -> str:
    if not path.exists():
        errors.append(f"{label}: {path.name} missing; run build.py")
        return ""
    text = path.read_text()
    visible = re.sub(r"<script\b[\s\S]*?</script>", "", text, flags=re.I)
    visible = re.sub(r"<style\b[\s\S]*?</style>", "", visible, flags=re.I)
    for token in ("__ACCENT__", "__FOOTER__", "{{"):
        if token in visible:
            errors.append(f"{label}: unresolved template token in {path.name}: {token}")
    for m in re.finditer(r'(?:src|href)="([^"]+)"', visible):
        url = m.group(1)
        if url.startswith(("http://", "https://", "file://")):
            errors.append(f"{label}: external asset/reference in {path.name}: {url}")
    if "<script" in text.lower():
        warnings.append(
            f"{label}: {path.name} uses a runtime script (math browser fallback); PDF may ignore it"
        )
    if len(text.encode()) > 12_000_000:
        warnings.append(f"{label}: {path.name} is larger than 12 MB; consider compressing images")
    return text


def check_parts(
    rev: Path,
    part_dir: str,
    topics: list[dict],
    toc_entries: list[dict],
    label: str,
    errors: list[str],
    part_key: str = "part",
) -> list[Path]:
    parts_dir = rev / part_dir
    if not parts_dir.exists():
        errors.append(f"{label}: missing parts directory: {parts_dir}")
        return []
    parts = sorted(parts_dir.glob("*.html"))
    if not parts:
        errors.append(f"{label}: no HTML parts in {parts_dir}")
        return []

    for t in topics:
        part_name = t.get(part_key) or t.get("part", "")
        part = parts_dir / part_name
        if not part_name:
            errors.append(f"{label}: topic missing {part_key}: {t}")
            continue
        if not part.exists():
            errors.append(f"{label}: missing part for {t.get('id')}: {part}")
            continue
        text = part.read_text()
        if f'id="{t["id"]}"' not in text:
            errors.append(f'{label}: part {part.name} has no id="{t["id"]}"')
        if "{{" in text:
            errors.append(f"{label}: part {part.name} still has {{{{placeholders}}}}")

    body = "\n".join(p.read_text() for p in parts)
    for e in toc_entries or topics:
        tid = e.get("id")
        if tid and f'id="{tid}"' not in body:
            errors.append(f"{label}: TOC id not found in parts: {tid}")
    return parts


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=".")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()
    root = Path(args.dir).expanduser().resolve()
    rev = root / ".revision"
    meta_path = rev / "meta.json"
    errors: list[str] = []
    warnings: list[str] = []

    if not meta_path.exists():
        print(f"ERROR missing {meta_path}")
        return 1
    try:
        meta = json.loads(meta_path.read_text())
    except Exception as exc:
        print(f"ERROR meta.json is not valid JSON: {exc}")
        return 1

    for key in ("title", "slug", "topics"):
        if not meta.get(key):
            errors.append(f"meta.{key} is required")
    topics = meta.get("topics", [])
    if not topics:
        errors.append("meta.topics is empty")

    # ---------- overview ----------
    check_parts(rev, "parts", topics, meta.get("toc", []), "overview", errors)
    html = check_html(root / "notes.html", "overview", errors, warnings)
    del html

    pdf_path = root / "notes.pdf"
    if pdf_path.exists():
        if pdf_path.stat().st_size < 10_000:
            warnings.append("overview: notes.pdf looks very small")
    else:
        warnings.append("overview: notes.pdf missing (HTML-only pack; use notes.html and print from the browser)")

    if not (rev / "page-map.json").exists():
        warnings.append("overview: page-map.json missing; page citations unavailable in HTML-only mode")

    # ---------- deep dive ----------
    deep = meta.get("deep", {})
    if deep.get("enabled"):
        deep_toc = deep.get("toc") or meta.get("topics", [])
        deep_parts = check_parts(rev, deep.get("parts", "parts-deep"), topics, deep_toc, "deep", errors, "deep_part")
        if deep_parts:
            deep_body = "\n".join(p.read_text() for p in deep_parts).lower()
            for phrase, hint in (
                ("one-line answer", "open with a one-line answer"),
                ("why this exists", "add the problem/intuition section"),
                ("term by term", "explain the formula term by term"),
                ("where it comes from", "add the derivation"),
                ("what breaks", "add assumptions / failure cases"),
                ("common mistakes", "add the mistake box"),
                ("check yourself", "add the self-check"),
            ):
                if phrase not in deep_body:
                    warnings.append(f"deep: no '{phrase}' section; {hint}")
        deep_html = root / (deep.get("html") or "deep-dive.html")
        if deep_html.exists():
            check_html(deep_html, "deep", errors, warnings)
        else:
            warnings.append("deep: deep-dive.html missing; the overview can be handed off first")

        deep_pdf = root / (deep.get("pdf") or "deep-dive.pdf")
        if deep_pdf.exists():
            if deep_pdf.stat().st_size < 10_000:
                warnings.append("deep: deep-dive.pdf looks very small")
        else:
            warnings.append("deep: deep-dive.pdf missing (HTML-only pack; use deep-dive.html)")

        if not (rev / deep.get("page_map", "deep-page-map.json")).exists():
            warnings.append("deep: deep-page-map.json missing; page citations unavailable in HTML-only mode")

        if not (rev / deep.get("parts", "parts-deep")).exists():
            errors.append("deep: parts-deep/ missing while meta.deep.enabled is true")

    # ---------- README ----------
    readme = root / "README.md"
    if not readme.exists():
        warnings.append("README.md missing")
    else:
        readme_text = readme.read_text()
        if "<!-- revision-notes:manifest -->" not in readme_text:
            warnings.append("README.md lacks the revision-notes manifest marker")
        if deep.get("enabled") and "deep-dive" not in readme_text and "Deep dive" not in readme_text:
            warnings.append("README.md does not mention the deep dive")

    print(f"Pack: {root}")
    print(f"Topics: {len(topics)}")
    print(f"Deep layer: {'on' if deep.get('enabled') else 'off'}")
    for w in warnings:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    if errors:
        return 1
    print("OK")
    if args.strict and warnings:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
