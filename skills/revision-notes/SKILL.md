---
name: Revision Notes
description: Create visual, exam-focused revision packs (HTML + PDF + README) with two layers: a fast visual overview and a long-form deep dive that explains every topic and subtopic. Use when the user asks to make revision notes, study notes, a final-exam guide, a cram sheet, a visual summary, or asks for deeper explanations of a course.
---

# Revision Notes

Build a **two-layer visual revision pack**: a folder with

- `notes.html` / `notes.pdf` — the **overview**: the map, formulas, one worked example, traps;
- `deep-dive.html` / `deep-dive.pdf` — the **deep dive**: the full explanation of every topic and
  subtopic, in the style of a good tutor. PDFs are optional; HTML always works.
- `README.md` and an agent-facing `.revision/` source tree.

The output is the artifact bundle, not a long chat answer.

**Build the overview first.** Tell the user it is ready. Then build the deep dive. The user should be
able to start revising while the long layer is still being written.

## 1. Parameter contract

Normalise the request into this block before writing. Ask only for what is genuinely missing.

| Parameter | Required | Default | Notes |
|---|---|---|---|
| `topics` | yes | — | Weeks, chapters, a syllabus range, or a list of concepts |
| `sources` | yes* | infer from cwd | PDFs, slides, notes, homework, textbook, past papers |
| `output` | no | `revision/<slug>/` | Where the pack lives |
| `emphasis` | no | calculations + exam traps | e.g. “proofs”, “institutional detail”, “past-paper style” |
| `exam` | no | — | Date, duration, format, allowed sheet/calculator |
| `style` | no | visual, colour-coded, concise | e.g. “pastel”, “minimal”, “dense cram sheet” |
| `textbook` | no | — | Author/edition; used for “Read further” boxes |
| `layers` | no | `["overview", "deep"]` | Build both unless the user asks for a cram sheet |
| `depth` | no | `dual` | `overview` (overview only), `dual` (default), `deep` (overview + extra-deep) |
| `audience` | no | course level | e.g. undergrad, MSc, professional |
| `language` | no | `en` | Output language |
| `include` | no | formula sheet, worked examples, self-check, study plan, deep dive | Features to add |
| `exclude` | no | — | Material to leave out |
| `overview_budget` | no | 3–5 pages/topic | Hard cap for the overview only |
| `deep_budget` | no | no hard cap; normally 6–12 pages/topic | Do not pad; split the topic instead |

\* If sources are obvious from the working directory (handouts, lecture PDFs, a `notes/` folder),
use them and say what you used. Ask only if the scope is ambiguous.

Examples:

- “Make notes for weeks 4–12, focus on calculations, put them in `revision/final`” →
  `topics=["weeks 4-12"]`, `emphasis=["calculations"]`, `layers=["overview","deep"]`,
  `output="revision/final"`.
- “Cram sheet for chapter 8 only, 6 pages max” →
  `topics=["chapter 8"]`, `depth="overview"`, `overview_budget=6`, `layers=["overview"]`.
- “Same as last time but more diagrams and a pastel palette” →
  reuse the previous `meta.json`, change `style`, keep the sources and layers.

## 2. Workflow

### 0. Check tools

```bash
SKILL_DIR="$HOME/.config/opencode/skills/revision-notes"
python3 "$SKILL_DIR/scripts/doctor.py"
```

If Python 3.9+ is missing, stop and give the user a no-sudo Python installer link. If only the
optional PDF tools are missing, continue in **HTML-only mode** (`--html-only`). Do not use `sudo`,
Homebrew, or system package installs just to make a PDF.

The skill install itself is only two folders and two symlinks. PDF generation is optional.

### 1. Check for an existing pack

```bash
python3 "$SKILL_DIR/scripts/locate.py" --root . --json
```

If a pack for the same course/topic exists, ask: **update it** or **create a new pack**? Never
overwrite without confirmation.

### 2. Survey the sources

- `find`, `pdfinfo`, `pdftotext -layout`; read the syllabus and exam announcement.
- Read homework/quizzes/past papers for **assessment signals**.
- Read the textbook table of contents if available.
- Note any explanation the user already liked; reuse its structure and level of detail in the deep
  dive.
- Write `.revision/source-map.md` with: source, pages, topics, what you will use it for.

Full method: `references/content-playbook.md`.

### 3. Plan the two spines

Make two topic tables before writing:

**Overview** — one chapter per topic, 3–5 pages:

| # | Topic | Week | Textbook | Pages | Visual | Worked example |
|---|---|---|---|---|---|---|

**Deep dive** — one chapter per topic, 6–12 pages:

| # | Topic | Subtopics | Explanation ladder | Worked example | Common confusion |
|---|---|---|---|---|---|

Order by dependency. If a topic is thin, merge it; if it is huge, split it. Confirm with the user
only if the scope is ambiguous.

### 4. Scaffold

```bash
python3 "$SKILL_DIR/scripts/new_notes.py" \
  --dir revision/<slug> \
  --title "Final Revision" \
  --title-accent "Weeks 4–12" \
  --course "FINA4303" \
  --kicker "HKUST · FINA4303 · Fall 2026" \
  --topics "Interest rate trees,Repo,Bond futures,Short rates,Swaps,CDS,Mortgages,Options"
```

This creates `.revision/meta.json`, `.revision/notes.css`, `parts/` (overview),
`parts-deep/` (deep dive), `qa/`, and `qa-deep/`. Use `--no-deep` for an overview-only cram sheet.

### 5. Extract source text (optional but useful)

```bash
python3 "$SKILL_DIR/scripts/extract_sources.py" --dir revision/<slug> \
  path/to/week4.pdf path/to/week5.pdf path/to/hw4_solution.pdf
```

It writes `.revision/source-text/` and `.revision/sources.json`. It never modifies the originals.

### 6. Write the overview

Edit `.revision/meta.json` first (exam, conventions, topic descriptions, colours, sources), then
`.revision/parts/*.html`.

Use:

- `assets/components.md` for the HTML component snippets.
- `assets/chart-recipes.md` for SVG patterns.
- `assets/design-tokens.md` for the palette and type scale.
- `references/content-playbook.md` for the overview architecture and writing rules.

Overview chapter minimum:

1. one-idea box;
2. one diagram / flow;
3. 3–6 mechanics subsections with formula boxes;
4. one comparison table;
5. one worked example with real numbers;
6. 4–6 traps;
7. 3 self-check Q&A;
8. “Read further” textbook/handout box.

### 7. Build the overview and tell the user

```bash
python3 "$SKILL_DIR/scripts/build.py" --dir revision/<slug> --layer overview
```

If the PDF tools are unavailable, use:

```bash
python3 "$SKILL_DIR/scripts/build.py" --dir revision/<slug> --layer overview --html-only
```

This writes `notes.html`, `README.md`, and the overview HTML (no PDF/page map). Tell the user the
overview is ready and where it is. They can read it in a browser and print to PDF from there. Then
continue with the deep dive.

### 8. Write the deep dive

Edit `.revision/parts-deep/*.html`. Use `assets/example-deep-topic.html` as the scaffold and
`references/content-playbook.md` for the full method.

Deep-dive chapter minimum:

1. **one-line answer** in plain language, before symbols;
2. **why this exists** — problem, concrete situation, analogy;
3. **setup and symbols** — every object defined, units and convention stated;
4. **formula, term by term** — explain each term in financial language;
5. **where it comes from** — the derivation steps that matter, one algebraic step per line;
6. **worked example** — setup → substitution → result → sanity check, plus a variant;
7. **what the result means** — translate algebra back into finance;
8. **what breaks** — assumptions and failure symptoms;
9. **connections** — link forward and backward through the course;
10. **common mistakes** — explain why each is tempting;
11. **check yourself** — 3 Q&A;
12. **read further** — textbook chapter/sections and what to read them for.

The deep dive is **not** the overview with longer bullets. It rebuilds the topic from the ground up.
Paragraphs carry the reasoning; bullets are for inventories, traps, and checks. See
`references/content-playbook.md` §4 for the full voice and ladder, including a short voice example
in §4.1a.

### 9. Build the deep dive

```bash
python3 "$SKILL_DIR/scripts/build.py" --dir revision/<slug> --layer deep
```

Add `--html-only` if PDF tools are unavailable. This writes `deep-dive.html` (and the PDF/page map
when the tools exist). Running `build.py` with no `--layer` builds overview first, prints that it is
ready, then builds the deep dive.

### 10. QA both layers

```bash
python3 "$SKILL_DIR/scripts/validate.py" --dir revision/<slug>
python3 "$SKILL_DIR/scripts/qa.py" --dir revision/<slug> --layer all
```

Read the contact sheets in `.revision/qa/contact/` and `.revision/qa-deep/contact/`. Fix:

- blank or sparse pages (page-break rules, `avoid` wrappers, trim content);
- split charts (rasterise with `safe_chart.py`);
- TOC page numbers (IDs must match; `.toc-item::after` must use `target-counter`);
- clipped tables or overflowing formulas (reduce font/padding, split the table);
- text overflow at the right edge;
- a deep dive that is only a longer overview;
- a deep dive that opens with a definition instead of the problem/intuition.

If a chart lands at the top of a printed page, rasterise it:

```bash
python3 "$SKILL_DIR/scripts/safe_chart.py" --file .revision/parts/03_topic.html --width 1600
python3 "$SKILL_DIR/scripts/safe_chart.py" --file .revision/parts-deep/03_topic.html --width 1600
```

Then rebuild and re-run QA. Do not hand off with a known blank page.

### 11. Hand off to the tutor — automatic

After both PDFs, both HTMLs, the README, and QA exist:

1. Call the `skill` tool with id **`revision-tutor`**. Do this in the same turn, without waiting for
   the user to ask.
2. Then send a short message:

> Notes are ready at `<path>/notes.pdf` (overview) and `<path>/deep-dive.pdf` (full explanations).
> I’ve loaded the tutor — ask me anything. Good first questions: “Explain the hardest formula in
> Chapter 3” or “Quiz me on the five most likely traps.”

If the deep dive is still building, hand off the overview first and say the deep dive will follow.
If the `skill` tool is unavailable, tell the user to run `/revision-tutor`.

## 3. Artifact layout

```text
<output>/
├── README.md              # user + agent index (has manifest marker)
├── notes.pdf              # overview, A4
├── notes.html             # overview, self-contained
├── deep-dive.pdf          # deep dive, A4
├── deep-dive.html         # deep dive, self-contained
└── .revision/             # agent-facing
    ├── meta.json          # topics, layers, deep config, sources, exam, style
    ├── notes.css          # shared design system
    ├── assets/            # MathJax bundle + license
    ├── scripts/math/       # optional Node MathJax pre-renderer
    ├── parts/             # overview chapter fragments
    ├── parts-deep/        # deep-dive chapter fragments
    ├── source-text/       # extracted text (optional)
    ├── sources.json       # provenance + hashes
    ├── page-map.json      # overview topic -> page
    ├── deep-page-map.json # deep-dive topic -> page
    ├── build.json         # build result per layer
    ├── qa/                # overview page PNGs, contact sheets, report
    ├── qa-deep/           # deep-dive page PNGs, contact sheets, report
    ├── tutor/questions.md # gaps logged by revision-tutor
    └── CHANGELOG.md       # update history
```

Why this split:

- The user sees `README.md`, the overview pair, and the deep-dive pair.
- The agent gets a machine-readable manifest, editable source for both layers, and QA evidence.
- The tutor can find the pack by `.revision/meta.json` or the README marker, then choose the deep
  dive for explanations and the overview for quick recaps.
- Rebuilding never touches the user-facing PDF/HTML by hand.

## 4. Content rules

### Overview

- One idea per paragraph. Short sentences. Active voice.
- Define symbols on first use; keep notation consistent across chapters.
- State the convention before the formula (annual/semiannual, price/rate, long/short).
- Put the decision rule next to the formula: “If X, use Y.”
- Use a table for 3+ cases; a chart for a mechanism; cards for definitions.
- Worked example: setup → substitution → result → sanity check. Never skip the setup.
- Traps: the mistakes that actually cost marks, not generic advice.
- References: chapter + named sections; page numbers only if verified.
- Do not paste large source chunks. Paraphrase and rebuild the argument.

### Deep dive

- Start with the problem or the picture, not the formal definition.
- Explain every term in financial language. “This is the duration term” is not enough; say what it
  does, why it has that sign, and what happens when it is zero.
- Show the derivation only for the steps that make the result believable. One algebraic step per
  line. Say what cancels and why.
- Use short paragraphs. One idea per paragraph. Bullets are for inventories, traps, and checks.
- Add a “what breaks” box: assumptions, failure cases, symptoms.
- Add a “connections” paragraph: which earlier idea does this generalise? Which later chapter reuses
  it?
- Add a variant of the worked example that changes one input, so the reader sees which term moves.
- No hard page cap. A deep-dive topic is normally 6–12 pages. If it is shorter than 4, it is
  probably still an overview. If it is longer than 15, split it or move institutional detail to a
  box.
- Do not repeat the overview verbatim. Rebuild from the ground up.

## 4b. Mathematics (LaTeX)

Use LaTeX for mathematical notation. The build pipeline renders it to MathJax SVG.

- Inline: `\( ... \)`
- Display: `\[ ... \]` or `$$ ... $$`
- Environments such as `\begin{aligned} ... \end{aligned}` work.
- Do not wrap math in `<code>` or `<pre>`; MathJax skips those.
- For new notes, prefer LaTeX over hand-built `<span class="frac">` formulas. The old HTML fraction
  components remain supported, but LaTeX is more readable and more capable.

How rendering works:

1. **Node + `mathjax-full` installed** → math is pre-rendered to inline SVG. It works in the browser
   and in the WeasyPrint PDF.
2. **Node missing** → the HTML includes a bundled MathJax (`assets/mathjax-tex-svg.js`) and renders
   in the browser. WeasyPrint cannot run JavaScript, so the PDF would show raw TeX. Use
   `--html-only` or install Node for PDF math.
3. **Neither** → math stays as raw TeX; warn the user.

Optional Node setup (no `sudo`):

```bash
cd "$SKILL_DIR/scripts/math"
npm install
```

MathJax is Apache-2.0; the bundled license is `assets/MATHJAX_LICENSE`.

## 5. Visual rules

- One accent colour per chapter; use the palette in `assets/design-tokens.md`.
- One diagram minimum per overview chapter. The deep dive can use text diagrams where they make the
  mechanism clearer than a decorative chart.
- Caption says what to notice.
- Colour plus text/shape; never colour alone.
- Keep SVG text at 10–14 px in the `viewBox`.
- Do not use `<sup>`/`<sub>` inside SVG `<text>`; use Unicode (`r₀`, `σ²`) or plain text.
- Rasterise charts that land at a page top.
- A4, 15 mm top/bottom, 13 mm sides; chapter starts on a new page.

## 6. Update mode

Trigger: the user asks to fix, expand, or add to an existing pack; or `revision-tutor` logs a gap.

1. Read `.revision/meta.json`, `.revision/tutor/questions.md`, `.revision/CHANGELOG.md`.
2. Decide which layer the fix belongs to:
   - a missing definition or formula → overview and deep dive;
   - a compressed explanation the user struggled with → deep dive;
   - a quick-recap gap → overview.
3. Patch only the relevant part(s); keep the existing style and numbering.
4. Rebuild the affected layer, then both if the change crosses layers.
5. Validate and QA both.
6. Append a dated entry to `.revision/CHANGELOG.md`.
7. Re-load `revision-tutor` and tell the user what changed.

## 7. Failure modes

| Symptom | Fix |
|---|---|
| `weasyprint` missing | Use `--html-only`; do not install system packages just to make a PDF. |
| No Homebrew / no sudo | Install is only symlinks; build HTML-only, print from the browser. |
| PDF has blank page | inspect contact sheet; remove `break-before`, add `avoid`, trim content |
| Chart clipped at page top | `safe_chart.py` to rasterise; add 4 mm padding in CSS |
| TOC has no page numbers | IDs must match; CSS `.toc-item::after { content: target-counter(attr(href), page) }` |
| TOC number is off by one | the anchor is on the wrong section; move `id` to the chapter section |
| Text overflows right edge | reduce table font/padding; split long formulas; shorten labels |
| Fonts look wrong in PDF | install Noto Sans / Noto Serif; WeasyPrint embeds system fonts |
| Huge HTML | compress PNGs; reduce chart width to 1600 px |
| Deep dive is just a longer overview | rebuild from the one-line answer → intuition → setup → formula → derivation |
| Deep dive opens with a definition | move the problem/analogy first; the definition lands after the intuition |
| Deep dive has no derivation | add the 3–5 steps that make the result believable, not a full textbook proof |
| Deep page map is wrong | rerun `paginate.py --layer deep`; check the deep TOC and chapter IDs |

## 8. Minimal example

```bash
SKILL_DIR="$HOME/.config/opencode/skills/revision-notes"
python3 "$SKILL_DIR/scripts/new_notes.py" --dir revision/macro-final \
  --title "Macro Final" --course "ECON3010" --topics "Growth,Inflation,Policy"
# edit revision/macro-final/.revision/meta.json and parts/*.html
python3 "$SKILL_DIR/scripts/build.py" --dir revision/macro-final --layer overview
# tell the user the overview is ready
# edit revision/macro-final/.revision/parts-deep/*.html
python3 "$SKILL_DIR/scripts/build.py" --dir revision/macro-final --layer deep
python3 "$SKILL_DIR/scripts/validate.py" --dir revision/macro-final
python3 "$SKILL_DIR/scripts/qa.py" --dir revision/macro-final --layer all
# then load revision-tutor
```

See `README.md` for the short version and `references/quality-checklist.md` before handoff.
