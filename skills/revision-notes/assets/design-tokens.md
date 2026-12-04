# Design tokens

## Topic accents

Use one row per chapter. `--c` is the accent; `--cl` is the light background; `--cm` is the border.

| Name | Accent | Light | Border |
|---|---|---|---|
| Violet | `#6d28d9` | `#f5f3ff` | `#ddd6fe` |
| Teal | `#0f766e` | `#f0fdfa` | `#99f6e4` |
| Blue | `#1d4ed8` | `#eff6ff` | `#bfdbfe` |
| Cyan | `#0891b2` | `#ecfeff` | `#a5f3fc` |
| Green | `#15803d` | `#f0fdf4` | `#bbf7d0` |
| Amber | `#b45309` | `#fffbeb` | `#fde68a` |
| Orange | `#c2410c` | `#fff7ed` | `#fed7aa` |
| Pink | `#be185d` | `#fdf2f8` | `#fbcfe8` |
| Slate | `#111827` | `#f8fafc` | `#e2e8f0` |

## Meaning of boxes

| Class | Meaning | Reader action |
|---|---|---|
| `key` | the one idea / definition | remember |
| `exam` | worked example / exam habit | practise |
| `trap` | common mistake | avoid |
| `check` | self-check Q&A | test |
| `ref` | textbook / source pointer | read further |
| `warn` | sign / unit / direction warning | slow down |

## Type scale

- Chapter number: 30 pt
- Chapter title: 21 pt
- Section heading: 12.2 pt
- Body: 9.6 pt / 1.46
- Table: 8.3 pt
- Card body: 8.5 pt
- Caption: 7.6 pt

Keep body text at 9–10 pt for A4. If the user asks for a cram sheet, drop to 8.5 pt and cut prose, not formulas.

## Spacing

- Page margins: 15 mm top/bottom, 13 mm sides.
- Chapter starts on a new page.
- Cards: 2–4 per row; never more than 4.
- Tables: keep the header row repeating; use `.table-wrap` with `break-inside: avoid` unless it is a cheat sheet.

## Colour rules

- Accent for structure, not decoration.
- Red/orange = risk or trap; green = exam habit; amber = caution.
- Use at least one non-colour cue (label, shape, line style).
- Do not use more than one accent per chapter.
