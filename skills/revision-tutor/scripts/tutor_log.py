#!/usr/bin/env python3
"""Append a question / gap to .revision/tutor/questions.md."""
from __future__ import annotations

import argparse
import datetime as dt
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", required=True, help="revision pack directory")
    ap.add_argument("--question", required=True)
    ap.add_argument("--status", choices=["answered", "gap", "repeated"], default="answered")
    ap.add_argument("--patch", default="", help="suggested note patch, if any")
    ap.add_argument("--layer", choices=("overview", "deep"), default="", help="which layer the gap is in")
    args = ap.parse_args()

    root = Path(args.dir).expanduser().resolve()
    out = root / ".revision" / "tutor" / "questions.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.exists():
        out.write_text("# Tutor log\n\nQuestions and gaps collected while studying.\n")
    stamp = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    lines = [f"\n## {stamp}", f"- **Q:** {args.question}", f"- **Status:** {args.status}"]
    if args.layer:
        lines.append(f"- **Layer:** {args.layer}")
    if args.patch:
        lines.append(f"- **Suggested patch:** {args.patch}")
    with out.open("a") as f:
        f.write("\n".join(lines) + "\n")
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
