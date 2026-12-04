#!/usr/bin/env python3
"""Extract text from source PDFs / docs into .revision/source-text and index it."""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import shutil
import subprocess
import tempfile
from pathlib import Path


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def pdf_pages(path: Path) -> int | None:
    try:
        out = subprocess.check_output(["pdfinfo", str(path)], text=True)
        for line in out.splitlines():
            if line.startswith("Pages:"):
                return int(line.split()[1])
    except Exception:
        pass
    return None


def convert_with_libreoffice(path: Path, outdir: Path) -> Path | None:
    if not shutil.which("libreoffice"):
        return None
    subprocess.run(
        ["libreoffice", "--headless", "--convert-to", "pdf", "--outdir", str(outdir), str(path)],
        check=False, capture_output=True,
    )
    candidate = outdir / (path.stem + ".pdf")
    return candidate if candidate.exists() else None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, help="pack directory")
    ap.add_argument("sources", nargs="+")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    root = Path(args.dir).expanduser().resolve()
    rev = root / ".revision"
    outdir = rev / "source-text"
    outdir.mkdir(parents=True, exist_ok=True)
    index_path = rev / "sources.json"
    index = []
    if index_path.exists():
        try:
            index = json.loads(index_path.read_text())
        except Exception:
            index = []

    for raw in args.sources:
        src = Path(raw).expanduser().resolve()
        if not src.exists():
            print(f"SKIP missing: {src}")
            continue
        stem = src.stem
        text_path = None
        pages = None
        kind = src.suffix.lower().lstrip(".")
        try:
            if src.suffix.lower() == ".pdf":
                text_path = outdir / f"{stem}.txt"
                subprocess.run(["pdftotext", "-layout", str(src), str(text_path)], check=True)
                pages = pdf_pages(src)
            elif src.suffix.lower() in {".md", ".txt", ".markdown"}:
                text_path = outdir / f"{stem}{src.suffix.lower()}"
                shutil.copyfile(src, text_path)
            elif src.suffix.lower() in {".docx", ".pptx", ".doc", ".ppt"}:
                with tempfile.TemporaryDirectory() as td:
                    converted = convert_with_libreoffice(src, Path(td))
                    if converted:
                        text_path = outdir / f"{stem}.txt"
                        subprocess.run(["pdftotext", "-layout", str(converted), str(text_path)], check=True)
                        pages = pdf_pages(converted)
                    else:
                        print(f"SKIP {src.name}: install libreoffice to convert {kind}")
            else:
                print(f"SKIP unsupported: {src.name}")
                continue
        except Exception as exc:
            print(f"FAIL {src.name}: {exc}")
            continue

        entry = {
            "path": str(src),
            "kind": kind,
            "pages": pages,
            "text": str(text_path) if text_path else None,
            "sha256": sha256(src),
            "extracted_at": dt.datetime.now().isoformat(timespec="seconds"),
        }
        index = [e for e in index if e.get("path") != entry["path"]]
        index.append(entry)
        print(f"OK {src.name}" + (f" ({pages}p)" if pages else "") + f" -> {text_path}")

    index_path.write_text(json.dumps(index, indent=2) + "\n")
    print(f"\nWrote {index_path} ({len(index)} sources)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
