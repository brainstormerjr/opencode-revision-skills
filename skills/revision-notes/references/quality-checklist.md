# Quality checklist

## Scope

- [ ] Every requested topic/week/chapter has an overview chapter and a deep-dive chapter.
- [ ] Nothing from the “exclude” list is included.
- [ ] The chapter order matches the exam’s dependency order.
- [ ] The README table matches the actual chapters.
- [ ] Exam date, duration, format, and allowed materials are correct or marked “check Canvas”.
- [ ] The overview was built and handed over before the deep dive finished.

## Overview chapter

- [ ] One “one idea” box.
- [ ] One big-picture diagram or flow.
- [ ] At least one formula box with defined symbols.
- [ ] One comparison table or card set.
- [ ] One worked example with real numbers.
- [ ] 4–6 exam traps.
- [ ] 3 self-check Q&A.
- [ ] A textbook / handout reference.
- [ ] No paragraph longer than ~6 lines.

## Deep-dive chapter

- [ ] Opens with a one-line answer in plain language, before symbols.
- [ ] “Why this exists” gives a problem, concrete situation, or analogy before the formal definition.
- [ ] Every symbol is defined before the equation that uses it.
- [ ] The core formula is explained term by term in financial language, not just named.
- [ ] The derivation shows the steps that make the result believable; one algebraic step per line.
- [ ] The worked example has setup → substitution → result → sanity check.
- [ ] A variant changes one input and shows which term moves.
- [ ] “What the result means” translates algebra back into finance.
- [ ] “What breaks” states assumptions and failure symptoms.
- [ ] A connections paragraph links to earlier/later chapters.
- [ ] Common mistakes explain why the mistake is tempting.
- [ ] 3 check questions with answers.
- [ ] A textbook / handout reference with what to read it for.
- [ ] Paragraphs carry the reasoning; bullets are only inventories, traps, or checks.
- [ ] The deep dive is not the overview with longer bullets.

## Mathematics

- [ ] Inline math uses `\( ... \)`; display uses `\[ ... \]` or `$$ ... $$`.
- [ ] No math inside `<code>` or `<pre>` (MathJax skips those by design).
- [ ] MathJax pre-rendered with Node for PDFs; if not, the build used `--html-only` or warned.
- [ ] No raw `\[` / `\(` visible in the PDF.
- [ ] Display equations do not split across pages.
- [ ] Currency such as `$5` is not parsed as math.
- [ ] Math font size matches the surrounding text.

## Accuracy

- [ ] Conventions stated once and used consistently.
- [ ] Units (bp, %, 32nds, days) are explicit.
- [ ] Signs and directions are checked.
- [ ] Every worked number is recalculated.
- [ ] Historical vs risk-neutral probabilities are labelled.
- [ ] Price vs rate is labelled.
- [ ] Annual vs semiannual is labelled.
- [ ] No invented page numbers or citations.

## Visuals

- [ ] Each chart has a caption that says what to notice.
- [ ] Axes and units are labelled.
- [ ] Colour is not the only cue.
- [ ] Text in SVG is at least 10 px in the viewBox.
- [ ] No `<sup>`/`<sub>` inside SVG `<text>`.
- [ ] Charts that land at a page top are rasterised with `safe_chart.py`.
- [ ] No chart is split across pages.

## Build

- [ ] `doctor.py` passes.
- [ ] `build.py --layer overview` produces `notes.html`, `notes.pdf`, `README.md`.
- [ ] `build.py --layer deep` produces `deep-dive.html`, `deep-dive.pdf`.
- [ ] TOC page numbers resolve in both PDFs.
- [ ] `notes.html` and `deep-dive.html` have no external `http`, `file`, or missing `src`.
- [ ] `validate.py` reports OK.
- [ ] `qa.py --layer all` reports no blank pages; sparse pages are intentional.
- [ ] Both PDFs are A4 and fonts are embedded.
- [ ] `page-map.json` and `deep-page-map.json` map every topic.

## Handoff

- [ ] `README.md` has the `<!-- revision-notes:manifest -->` marker.
- [ ] `.revision/meta.json` has topics, layers, sources, exam, and build paths.
- [ ] The final message names the overview PDF/HTML first, then the deep-dive PDF/HTML and README.
- [ ] `revision-tutor` is loaded automatically after the build.
- [ ] The tutor is told to use the deep dive for “explain” questions and the overview for quick recaps.
- [ ] The user is invited to ask a first question, with two concrete examples.
