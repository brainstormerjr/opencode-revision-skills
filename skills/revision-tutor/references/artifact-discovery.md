# Artifact discovery

## What a two-layer pack looks like

```text
<somewhere>/
├── README.md              # contains <!-- revision-notes:manifest -->
├── notes.pdf              # overview
├── notes.html
├── deep-dive.pdf          # deep dive (optional but expected for new packs)
├── deep-dive.html
└── .revision/
    ├── meta.json          # schema: revision-notes/v2; topics, layers, deep config
    ├── page-map.json      # overview {topic_id: {page, title}}
    ├── deep-page-map.json # deep dive {topic_id: {page, title}}
    ├── parts/*.html       # overview chapters
    ├── parts-deep/*.html  # deep-dive chapters
    └── tutor/questions.md
```

Older packs may be v1: overview only, no `deep-dive.*`. Treat them as valid packs with one layer.

`meta.json` is the source of truth:

```json
{
  "schema": "revision-notes/v2",
  "title": "Final Revision",
  "course": "FINA4303",
  "topics": [
    {"id": "trees", "title": "Interest rate trees", "week": "Week 4", "textbook": "Ch. 7–9"}
  ],
  "layers": {
    "overview": {"html": "notes.html", "pdf": "notes.pdf", "parts": "parts", "page_map": "page-map.json"},
    "deep": {"html": "deep-dive.html", "pdf": "deep-dive.pdf", "parts": "parts-deep", "page_map": "deep-page-map.json"}
  },
  "deep": {"enabled": true, "title": "Deep Dive"},
  "exam": {"when": "...", "format": "..."},
  "sources": ["..."]
}
```

## Search order

1. Path named by the user or by the `revision-notes` handoff.
2. `python3 scripts/locate.py --root . --json` — finds `.revision/meta.json` and README markers.
3. Walk up from the current directory; a course folder may contain several packs.
4. Fallback files: `*note*.pdf`, `*summary*.md`, `*revision*.html`, `*cheatsheet*.pdf`,
   `*deep-dive*.pdf`.

Do not scan the whole home directory. Stop at the project root or three parents up.

## Which layer?

| User asks | Layer |
|---|---|
| “What is the formula?” / “Quick recap” / “Exam answer” | Overview |
| “Explain” / “Why?” / “I don’t get it” / “Show the derivation” | Deep dive |
| “What breaks?” / “What’s the intuition?” | Deep dive |
| “I’m stuck on this calculation” | The layer with the worked example; often deep dive |
| “Compare X and Y” | Both: deep dive for mechanism, overview for the table |

`context.py --layer auto` prefers the deep dive. Use `--layer overview` when the user wants speed.

## Multiple packs

If two packs match, show:

- title, course, topic list, layers, last modified;
- the path.

Ask: “Which pack — FINA4303 final, or the macro midterm?” Do not merge them silently.

## Pre-existing notes (no manifest)

The user may have notes from before this skill existed. Treat them as a lightweight pack:

1. `pdfinfo` / `pdftotext -layout` for a PDF; `read` for Markdown/HTML.
2. Find the table of contents or headings; build a topic list.
3. Check whether there is a separate “deep dive” or “full explanations” file.
4. Cite by section title and page (from `pdftotext` form feeds), not by invented numbers.
5. Say: “I’m using `FINAL_NOTES.pdf` directly; it has no manifest, so page references come from the
   PDF text.”

Do not ask the user to regenerate just to ask a question.

## No pack, but fallback notes exist

If `locate.py` returns `fallbacks`, name the best 1–3:

> I found `FINAL_W4-12_NOTES.pdf` and `FINAL_W4-12_DEEP_DIVE.pdf`. I can use those directly, or
> generate a structured pack with page maps. Which do you prefer?

Default to using the existing notes; generating a pack is an upgrade, not a prerequisite.

## No notes at all

Ask one question with three options:

1. Generate a pack from the project files (`revision-notes`).
2. Teach from the project files directly.
3. Use a folder/PDF the user points to.

If the user chooses 1, load `revision-notes`, build, then return. If 2 or 3, say which files you are
using and build a topic index.

## Page citations

- `page-map.json` gives the overview chapter start page.
- `deep-page-map.json` gives the deep-dive chapter start page.
- For a precise citation, `pdftotext -f <page> -l <page> -layout deep-dive.pdf -`.
- If the section spans pages, cite the range: “Deep dive §4.5, pp. 7–8”.
- If the deep dive does not exist, cite the overview and say it is overview-only.
- If you cannot verify the page, cite the section only. Never invent a page.
