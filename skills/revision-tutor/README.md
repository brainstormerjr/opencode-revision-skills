# revision-tutor

A user-scoped OpenCode skill for **asking questions while studying revision notes**. It finds the
generated `revision-notes` pack first, chooses the right layer, cites the relevant section/page, and
teaches with intuition, formulas, worked examples, and check questions.

It is designed to be loaded automatically by `revision-notes` after the PDF/HTML/README are built.

## Two layers

A pack may contain:

| Layer | Files | Use it for |
|---|---|---|
| Overview | `notes.pdf` / `notes.html` | quick recap, formula lookup, the picture, traps |
| Deep dive | `deep-dive.pdf` / `deep-dive.html` | “explain”, “why”, derivations, term-by-term meaning, what breaks |

The tutor prefers the **deep dive** for explanation questions and the **overview** for quick recaps.
`context.py --layer auto` does this automatically.

## Install

```text
~/.config/opencode/skills/revision-tutor
```

No dependencies beyond Python 3.9+ and the standard library. It reads the pack produced by
`revision-notes`; for PDF page citations it uses `pdftotext` (poppler).

## Quick start

```bash
SKILL_DIR="$HOME/.config/opencode/skills/revision-tutor"

# find packs
python3 "$SKILL_DIR/scripts/locate.py" --root . --json

# read a topic (auto: deep if available)
python3 "$SKILL_DIR/scripts/context.py" --dir revision/my-final --topic trees

# force a layer
python3 "$SKILL_DIR/scripts/context.py" --dir revision/my-final --topic trees --layer overview
python3 "$SKILL_DIR/scripts/context.py" --dir revision/my-final --topic trees --layer deep

# search inside a topic
python3 "$SKILL_DIR/scripts/context.py" --dir revision/my-final --topic trees --query "risk-neutral"
```

Then ask questions normally:

- “Explain the difference between the risk-neutral and real probabilities.”
- “Why does a receive-fixed swap gain when rates fall?”
- “Quiz me on the five most likely traps.”
- “I’m stuck on the CDS spread calculation — here is my line …”

## What it does

1. Finds a pack by:
   - the path named in the handoff,
   - `.revision/meta.json`,
   - the `<!-- revision-notes:manifest -->` README marker,
   - fallback note files.
2. Reads `README.md`, `meta.json`, `layers`, both page maps, and the relevant chapter fragment.
3. Chooses the layer:
   - explanation → deep dive;
   - quick formula / recap → overview;
   - both → cite the deep dive first, then the overview picture.
4. Answers with:
   - a one-line answer,
   - intuition / picture,
   - formula + symbols,
   - term-by-term meaning,
   - a worked example,
   - what breaks / common mistake,
   - a check question,
   - a citation (“Deep dive §4.5, p.7; overview p.5”).
5. Logs real gaps to `.revision/tutor/questions.md`.
6. Offers to patch the notes through `revision-notes` update mode.

## If there is no pack

It asks one question with three options:

1. generate a pack from the project files (`revision-notes`);
2. teach directly from the project files;
3. use a folder/PDF the user points to.

It does not silently answer from general knowledge when the user expected notes.

## Files

| Path | Purpose |
|---|---|
| `SKILL.md` | the workflow the agent follows |
| `scripts/locate.py` | find generated packs, layers, and fallback notes |
| `scripts/context.py` | print a topic’s text and page for a chosen layer |
| `scripts/tutor_log.py` | append a question/gap to the pack |
| `references/artifact-discovery.md` | how to find and identify two-layer packs |
| `references/explanation-patterns.md` | teaching patterns for common questions |

## Integration

`revision-notes` ends its workflow with:

```text
call skill(id="revision-tutor")
```

The tutor then reads the new pack and invites the first question. If the user asks for a note patch,
the tutor loads `revision-notes` update mode, rebuilds, and returns.

## Design principle

The notes are the source of truth; the tutor is the conversation layer. If the notes are wrong or
missing something, fix the notes — do not create a second, divergent explanation. When the deep
dive and the overview differ, the deep dive carries the explanation and the overview carries the
quick map; flag the conflict rather than silently choosing one.
