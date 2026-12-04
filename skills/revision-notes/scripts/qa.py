#!/usr/bin/env python3
"""Render the PDF(s) and flag near-blank / sparse pages; build contact sheets.

Layers:
    qa.py --dir <pack> --layer all
    qa.py --dir <pack> --layer overview
    qa.py --dir <pack> --layer deep
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from pathlib import Path


def qa_layer(
    root: Path,
    pdf: Path,
    out: Path,
    dpi: int,
    blank_threshold: float,
    sparse_threshold: float,
    no_sheets: bool,
    label: str,
) -> dict:
    if not pdf.exists():
        print(f"\n[{label}]")
        print(f"No PDF at {pdf.name}; skipped. HTML-only mode has no PDF QA.")
        return {"layer": label, "skipped": f"missing {pdf.name}"}
    if not shutil.which("pdftoppm"):
        raise SystemExit("pdftoppm not found. Install poppler-utils.")
    try:
        from PIL import Image, ImageDraw
    except Exception:
        raise SystemExit("Pillow not found. Install with: pip install pillow")

    pages_dir = out / "pages"
    sheets_dir = out / "contact"
    pages_dir.mkdir(parents=True, exist_ok=True)
    sheets_dir.mkdir(parents=True, exist_ok=True)
    for old in pages_dir.glob("p-*.png"):
        old.unlink()
    for old in sheets_dir.glob("*.png"):
        old.unlink()

    subprocess.run(
        ["pdftoppm", "-png", "-r", str(dpi), str(pdf), str(pages_dir / "p")],
        check=True,
    )
    files = sorted(pages_dir.glob("p-*.png"))
    rows = []
    for i, f in enumerate(files, 1):
        im = Image.open(f).convert("L")
        hist = im.histogram()
        total = sum(hist)
        nonwhite = sum(c for v, c in enumerate(hist) if v < 245) / total
        rows.append({
            "page": i,
            "file": str(f.relative_to(root)),
            "nonwhite": round(nonwhite, 4),
            "blank": nonwhite < blank_threshold,
            "sparse": nonwhite < sparse_threshold,
        })

    blank = [r["page"] for r in rows if r["blank"]]
    sparse = [r["page"] for r in rows if r["sparse"]]

    sheets = []
    if not no_sheets:
        cols, rows_per = 3, 2
        per = cols * rows_per
        thumb_w = 700
        for s in range(0, len(files), per):
            chunk = files[s:s + per]
            im0 = Image.open(chunk[0]).convert("RGB")
            aspect = im0.height / im0.width
            thumb_h = int(thumb_w * aspect)
            sheet = Image.new("RGB", (thumb_w * cols, (thumb_h + 24) * rows_per), "white")
            draw = ImageDraw.Draw(sheet)
            for j, f in enumerate(chunk):
                im = Image.open(f).convert("RGB")
                im.thumbnail((thumb_w - 8, thumb_h - 8))
                x = (j % cols) * thumb_w
                y = (j // cols) * (thumb_h + 24)
                sheet.paste(im, (x + 4, y + 22))
                draw.text((x + 6, y + 4), f"{label} · page {s + j + 1}", fill="red")
            out_file = sheets_dir / f"contact-{s // per + 1:02d}.png"
            sheet.save(out_file)
            sheets.append(str(out_file.relative_to(root)))

    report = {
        "layer": label,
        "pdf": str(pdf.relative_to(root)),
        "pages": len(files),
        "blank_pages": blank,
        "sparse_pages": sparse,
        "thresholds": {"blank": blank_threshold, "sparse": sparse_threshold},
        "page_metrics": rows,
        "contact_sheets": sheets,
    }
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")

    print(f"\n[{label}]")
    print(f"PDF: {pdf.name}")
    print(f"Pages: {len(files)}")
    print(f"Blank: {blank or 'none'}")
    print(f"Sparse: {sparse or 'none'}")
    if sheets:
        print("Contact sheets:")
        for s in sheets:
            print(f"  {s}")
    print(f"Report: {out / 'report.json'}")
    return report


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default=".")
    ap.add_argument("--layer", choices=("all", "overview", "deep"), default="all")
    ap.add_argument("--dpi", type=int, default=80)
    ap.add_argument("--blank", type=float, default=0.005, help="non-white fraction below this = blank")
    ap.add_argument("--sparse", type=float, default=0.030, help="non-white fraction below this = sparse")
    ap.add_argument("--no-sheets", action="store_true")
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    root = Path(args.dir).expanduser().resolve()
    rev = root / ".revision"
    meta_path = rev / "meta.json"
    if not meta_path.exists():
        raise SystemExit(f"Missing {meta_path}")
    meta = json.loads(meta_path.read_text())
    deep = meta.get("deep", {})
    deep_pdf = root / deep.get("pdf", "deep-dive.pdf")

    reports = []
    if args.layer in ("all", "overview"):
        reports.append(qa_layer(
            root, root / "notes.pdf", rev / "qa",
            args.dpi, args.blank, args.sparse, args.no_sheets, "overview",
        ))
    if args.layer in ("all", "deep") and deep.get("enabled"):
        reports.append(qa_layer(
            root, deep_pdf, rev / "qa-deep",
            args.dpi, args.blank, args.sparse, args.no_sheets, "deep",
        ))

    bad = any(
        r.get("blank_pages") or r.get("sparse_pages")
        for r in reports
        if not r.get("skipped")
    )
    if args.strict and bad:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
