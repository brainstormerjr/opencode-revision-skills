# OpenCode Revision Skills

Two related [OpenCode](https://opencode.ai) skills for building and tutoring **visual revision packs**.

| Skill | What it does |
|---|---|
| [`revision-notes`](skills/revision-notes/) | Builds a two-layer study pack: a fast visual overview (`notes.pdf`) and a long-form deep dive (`deep-dive.pdf`), plus editable source and a README. |
| [`revision-tutor`](skills/revision-tutor/) | Finds that pack and teaches from it. Uses the deep dive for explanations and the overview for quick recaps, with page citations. |

They live in **one repository** because they share one artefact schema: the `.revision/` source tree and the `notes` / `deep-dive` page maps. A change to that structure affects both skills, so they are versioned together.

## Install

```bash
git clone https://github.com/brainstormerjr/opencode-revision-skills.git
cd opencode-revision-skills
./install.sh
```

The installer symlinks both skill folders into your global OpenCode skills directory:

```text
~/.config/opencode/skills/revision-notes
~/.config/opencode/skills/revision-tutor
```

If a real (non-symlink) folder already exists at either path, it is backed up first. Override the
destination with `OPENCODE_SKILLS_DIR=/path/to/skills ./install.sh`.

Manual install: symlink the two folders under `skills/` into `~/.config/opencode/skills/`.

## Requirements

- Python 3.9+
- `weasyprint`, `cairosvg`, `pillow`
- Poppler utilities: `pdfinfo`, `pdftotext`, `pdftoppm`
- Noto fonts (recommended)

Check the toolchain:

```bash
python3 skills/revision-notes/scripts/doctor.py
```

## Quick start

Ask OpenCode:

> Build revision notes for weeks 4–12 of my course. Use the handouts and homework solutions in this
> folder. Put the pack in `revision/final`.

`revision-notes` will:

1. Survey the sources and plan two spines.
2. Build the **overview** first and tell you it is ready.
3. Write the **deep dive** next: one-line answer → intuition → symbols → formula term by term →
   derivation → worked example → what it breaks → connections → common mistakes → check yourself.
4. Run QA on both PDFs and load the tutor.

Then ask the tutor:

> Explain why the convexity term in Itô's lemma is positive for an option-free bond but negative for
> an MBS.

The tutor reads the deep dive first, cites the section and page, and can fall back to the overview for
a quick recap.

## What a pack looks like

```text
revision/final/
├── README.md
├── notes.pdf              # overview
├── notes.html
├── deep-dive.pdf          # deep dive
├── deep-dive.html
└── .revision/
    ├── meta.json
    ├── parts/             # overview chapters
    ├── parts-deep/        # deep-dive chapters
    ├── page-map.json
    ├── deep-page-map.json
    ├── qa/
    └── qa-deep/
```

The overview is a map: one big picture per chapter, formulas, one worked example, traps. The deep dive
is the lesson: why the idea exists, what every term means, where the formula comes from, and what
breaks. The overview is built first so you can start reading while the deep dive is still being written.

## Repository layout

```text
.
├── README.md
├── LICENSE
├── install.sh
└── skills/
    ├── revision-notes/
    │   ├── SKILL.md
    │   ├── README.md
    │   ├── assets/
    │   ├── references/
    │   ├── scripts/
    │   └── params.example.json
    └── revision-tutor/
        ├── SKILL.md
        ├── README.md
        ├── references/
        └── scripts/
```

Each folder under `skills/` is one OpenCode skill: a directory containing `SKILL.md` and its
supporting files. OpenCode loads a skill by its directory-derived ID.

## License

MIT. See [LICENSE](LICENSE).
