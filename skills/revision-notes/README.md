# revision-notes

A user-scoped OpenCode skill for building **two-layer visual revision packs**:

- **Overview** — the fast map: one big picture per chapter, formulas, one worked example, traps,
  self-check.
- **Deep dive** — the full explanation: intuition, symbols, term-by-term meaning, derivation,
  worked example, what breaks, connections.

The pack is self-contained HTML, an optional A4 PDF, and a README, plus an agent-facing
`.revision/` source tree.

## Install

Copy this folder to:

```text
~/.config/opencode/skills/revision-notes
```

**Core dependency:** Python 3.9+ only. No `sudo`, Homebrew, or system packages are needed.

**Optional PDF tools:**

```bash
pip install weasyprint cairosvg pillow
# Debian/Ubuntu
sudo apt install poppler-utils fonts-noto
# macOS
brew install poppler
```

Check:

```bash
python3 scripts/doctor.py
```

If only the optional PDF tools are missing, `doctor.py` still succeeds. Build HTML-only:

```bash
python3 scripts/build.py --dir revision/my-final --html-only
```

Open `notes.html` / `deep-dive.html` and print to PDF from the browser. No system install is required.

## Mathematics

Write LaTeX directly in the HTML: `\( ... \)` inline and `\[ ... \]` display. The build pipeline
renders it to MathJax SVG.

- **Node + `mathjax-full`** → math is pre-rendered, so both HTML and PDF work.
- **No Node** → the HTML includes a bundled MathJax and renders in the browser. PDF math needs Node,
  so use `--html-only` or install Node.
- Setup for PDF math:

  ```bash
  cd scripts/math
  npm install
  ```

No `sudo` is required. MathJax is Apache-2.0; see `assets/MATHJAX_LICENSE`.

## Quick start

```bash
SKILL_DIR="$HOME/.config/opencode/skills/revision-notes"

python3 "$SKILL_DIR/scripts/new_notes.py" \
  --dir revision/my-final \
  --title "Final Revision" \
  --title-accent "Weeks 4–12" \
  --course "FINA4303" \
  --topics "Topic A,Topic B,Topic C"

python3 "$SKILL_DIR/scripts/extract_sources.py" --dir revision/my-final handout1.pdf handout2.pdf

# edit revision/my-final/.revision/meta.json and parts/*.html
# build the overview first and tell the user it is ready
python3 "$SKILL_DIR/scripts/build.py" --dir revision/my-final --layer overview
# if PDF tools are missing: add --html-only to either build command

# then write the deep dive in parts-deep/*.html
python3 "$SKILL_DIR/scripts/build.py" --dir revision/my-final --layer deep

python3 "$SKILL_DIR/scripts/validate.py" --dir revision/my-final
python3 "$SKILL_DIR/scripts/qa.py" --dir revision/my-final --layer all
```

`build.py` with no `--layer` builds the overview first, prints that it is ready, then builds the
deep dive.

Then load `revision-tutor` (the skill does this automatically at the end of a normal run).

## Artifacts

| Path | Audience | Purpose |
|---|---|---|
| `README.md` | user + agent | index, coverage, how to use, tutor prompts |
| `notes.pdf` | user | overview, print/tablet |
| `notes.html` | user | overview, browser, self-contained |
| `deep-dive.pdf` | user | deep dive, print/tablet |
| `deep-dive.html` | user | deep dive, browser, self-contained |
| `.revision/meta.json` | agent | topics, layers, deep config, sources, exam, style |
| `.revision/parts/` | agent | editable overview chapters |
| `.revision/parts-deep/` | agent | editable deep-dive chapters |
| `.revision/notes.css` | agent | design system |
| `.revision/page-map.json` | agent | overview topic → PDF page |
| `.revision/deep-page-map.json` | agent | deep-dive topic → PDF page |
| `.revision/qa/` | agent | overview page renders, contact sheets, report |
| `.revision/qa-deep/` | agent | deep-dive page renders, contact sheets, report |
| `.revision/tutor/questions.md` | both | gaps logged by the tutor |

## Scripts

| Script | What it does |
|---|---|
| `doctor.py` | checks Python; reports optional PDF tools without failing |
| `new_notes.py` | scaffolds a two-layer pack from the examples |
| `extract_sources.py` | extracts PDF/doc text into `.revision/source-text` |
| `build.py` | builds overview and/or deep dive + README + page maps |
| `validate.py` | checks IDs, placeholders, external assets, both layers |
| `qa.py` | renders pages, flags blank/sparse pages, builds contact sheets per layer |
| `paginate.py` | maps topic IDs to PDF pages for either layer |
| `locate.py` | finds packs and fallback note files |
| `context.py` | prints a topic’s text for the tutor |
| `safe_chart.py` | rasterises inline SVG to PNG data URIs |
| `mathrender.py` | pre-renders LaTeX to MathJax SVG; browser fallback |
| `scripts/math/render.js` | Node MathJax renderer (optional, for PDF math) |

## Design

- A4, 15 mm top/bottom, 13 mm sides.
- One accent colour per chapter; palette in `assets/design-tokens.md`.
- Component snippets in `assets/components.md` (overview + deep-dive patterns).
- SVG recipes in `assets/chart-recipes.md`.
- Content method in `references/content-playbook.md` (§2 overview spine, §4 deep-dive ladder).
- Pre-handoff checklist in `references/quality-checklist.md`.

## Why HTML + PDF?

HTML is the master format: diagrams, formula cards, colour, tables, and responsive layout are all
easy to author and edit. PDF is the stable artifact for printing and annotating. Both HTML files are
self-contained, so they work offline and do not depend on a build server.

## License

MIT-style personal use. Adapt it to your course.
