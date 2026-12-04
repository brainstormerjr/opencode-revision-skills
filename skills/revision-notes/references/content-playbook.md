# Content playbook

The goal is not to summarise the slides. It is to build a **route through the material** that a
student can follow under exam pressure, plus a **deep explanation** they can read when the route is
too compressed.

Every pack now has two layers:

| Layer | File | Job |
|---|---|---|
| **Overview** | `notes.pdf` / `notes.html` | The map: one picture per chapter, formulas, one worked example, traps, self-check. Fast to read. |
| **Deep dive** | `deep-dive.pdf` / `deep-dive.html` | The lesson: intuition, symbols, term-by-term meaning, derivation, example, what breaks, connections. Slow to read. |

Build the **overview first**. Tell the user it is ready. Then build the deep dive. The user should be
able to start revising while the long layer is still being written.

## 0. Normalise the request

Write a parameter block before touching content:

```json
{
  "course": "FINA4303",
  "topics": ["weeks 4-12"],
  "sources": ["week4_handout.pdf", "week5_handout.pdf", "homeworks/"],
  "output": "revision/fina4303-final",
  "emphasis": ["calculations", "past-paper style", "textbook refs"],
  "exam": {"when": "10 Dec, 4:30-6:30 pm", "format": "2 hours, closed book"},
  "style": {"visual": "high", "tone": "concise", "accent": "#f59e0b"},
  "textbook": "Tuckman & Serrat, 4th ed.",
  "layers": ["overview", "deep"],
  "depth": "dual",
  "include": ["formula-sheet", "worked-examples", "self-check", "study-plan", "deep-dive"],
  "exclude": ["group project"]
}
```

Rules:

- If the user says “weeks 4–12”, map the range to actual files and headings before writing.
- If the user names a textbook, use its chapter structure for references; otherwise cite handouts.
- If the user says “cram sheet”, build the overview only and keep it to 8–12 pages.
- If the user says “explain deeply” or “I want the reasoning”, build both layers and make the deep
  dive the priority.
- Never overwrite an existing pack without asking. `new_notes.py` refuses unless `--force`.

## 1. Survey the sources

Run, in this order:

```bash
find <source-dir> -maxdepth 2 -type f | sort
pdfinfo <file>.pdf | grep Pages
pdftotext -layout <file>.pdf /tmp/<file>.txt
```

Read for:

- **Scope**: which weeks/chapters are actually covered.
- **Assessment signals**: homework, quizzes, past papers, exam announcements. These tell you what
  to work out in full and what to mention in a table.
- **Notation**: annual vs semiannual, δ vs q, price vs rate, sign conventions.
- **Examples**: any number that can become a worked example. Prefer numbers from homework
  solutions because they are already checked.
- **Institutional material**: names, dates, market sizes, case studies. Summarise in boxes; do not
  let it crowd out calculable content.
- **Explanations the user liked**: if the tutor has already explained a topic well, reuse that
  structure and level of detail in the deep dive.

Write a one-page `source-map.md` in `.revision/`:

| Source | Pages | Topics | Use |
|---|---|---|---|
| week4_handout.pdf | 43 | trees, OAS, Vasicek | definitions + figures |
| hw4_solution.pdf | 3 | tree calibration | worked example |

## 2. Plan the two spines

### Overview spine

One chapter per topic, 3–5 pages. Order by dependency, not by week number if the course jumps
around. A good overview chapter:

1. **One idea** — the mental model in 2–3 sentences.
2. **Big picture** — one diagram or flow that shows the mechanism.
3. **Mechanics** — 3–6 short subsections; each has a definition, a formula, and a decision rule.
4. **Comparison table** — the cases the exam confuses.
5. **Worked example** — one full calculation with numbers.
6. **Exam traps** — 4–6 bullets.
7. **Self-check** — 3 Q&A.
8. **Read further** — textbook chapter + section names.

If a topic cannot fill 3 pages, merge it with a neighbour. If it needs more than 6, split it.

### Deep-dive spine

One chapter per topic, normally 6–12 pages. This is not the overview with more bullets. It rebuilds
the topic from the ground up. A good deep-dive chapter:

1. **One-line answer** — the whole idea in plain language, no symbols.
2. **Why this exists** — the problem, a concrete situation, an analogy. Do not open with a formal
   definition.
3. **Setup and symbols** — define every object before the equation. State what is held fixed and
   the convention.
4. **The formula, term by term** — write it, read it in words, then explain each term in financial
   language.
5. **Where it comes from** — derive the steps that matter. One algebraic step per line. Name what
   cancels and why. Point to the line where intuition becomes algebra.
6. **Worked example** — setup → substitution → result → sanity check. Use a real number from the
   homework/lecture; then give a small variant with different numbers.
7. **What the result means** — translate the algebra back into finance. Which term dominates? Which
   sign? What would a trader/risk manager conclude?
8. **What breaks** — state the assumptions and the symptom when they fail.
9. **Connections** — which later chapter reuses this result? Which earlier idea does it generalise?
10. **Common mistakes** — the unit, sign, convention, and “looks right but is wrong” errors.
11. **Check yourself** — 3 questions with answers.
12. **Read further** — textbook chapter + sections, and what to read them for.

## 3. Write the overview

- Short sentences. One idea per sentence.
- Define a symbol the first time it appears. Use the same symbol everywhere.
- State the convention before the formula: annual/semiannual, price/rate, long/short.
- Put the **decision rule** next to the formula: “If X, use Y.”
- Prefer a table to a paragraph when comparing three or more cases.
- Put the number in the formula, then the result. Do not skip the setup; partial credit lives there.
- Use “because” for mechanisms, not just “this is the formula”.
- Flag the sign: “rates up → price down”, “receive fixed gains when rates fall”.

The overview is allowed to be compressed. It is a map, not a lesson.

## 4. Write the deep dive

This is the part the user asked for: the level of detail of a good tutor explanation, not a longer
list of facts.

### 4.1 The voice

- Write in short paragraphs. Three to six sentences is a good paragraph.
- One idea per paragraph. Do not chain three mechanisms into one sentence.
- Use “you” and “the reader” sparingly; prefer direct statements.
- Explain the *why* before the *what*. The definition lands after the intuition.
- When you introduce a symbol, say what it is, what units it has, and what sign it usually takes.
- When a term is easy to forget, say why it is easy to forget and what it does.
- When there are two cases, contrast them explicitly: “In case A … In case B …”.
- Do not use a bullet list for an argument. Bullets are for inventories, traps, and checks. Reasoning
  goes in paragraphs.

### 4.1a A voice example

This is the level of detail to aim for. Notice the order: plain answer → analogy → equation →
term-by-term → why it matters.

> Vasicek is the one-spring model. Rates are pulled back toward a long-run level, but the pull gets
> stronger the farther the rate is from that level.
>
> Write the short rate as `dr = k(θ − r)dt + σdW`. The drift term is `k(θ − r)`. If `r < θ`, the
> drift is positive and rates are pulled up. If `r > θ`, the drift is negative and rates are pulled
> down. `k` is the speed of the spring, not the volatility. `σ` is the size of the random shock.
>
> The expected path is `E[r_t] = θ + (r_0 − θ)e^{−kt}`. The gap to `θ` decays exponentially. The
> half-life is `ln 2 / k`; with `k = 0.30`, half the gap closes in about 2.3 years.
>
> That is the whole model: a spring, a speed, and a shock. The rest is calibration.

Do not copy this text into every chapter. Copy the **shape**: plain answer, analogy, symbols, term
by term, one implication.

### 4.2 The explanation ladder

For every subtopic, climb this ladder:

1. **Plain answer** — one or two sentences.
2. **Picture** — an analogy, a timeline, a two-state example, or a small table.
3. **Setup** — the object, the variables, the convention.
4. **Formula** — the smallest equation that captures the idea.
5. **Term-by-term** — what each piece does, in words and in finance.
6. **Derivation** — only the steps that make the result believable.
7. **Example** — numbers, then a sanity check.
8. **Meaning** — what changes, what dominates, what the sign tells you.
9. **Limits** — assumptions and failure cases.
10. **Check** — one question that tests the mechanism, not memory.

Do not skip steps 1–3 to get to the formula. The formula is the payoff, not the opening.

### 4.3 What “term by term” means

For an equation such as

```text
dP/P = f(T) dt − D dr + ½ C σ² dt
```

do not just say “this is the return”. Say:

- `f(T) dt` is the return if the curve does not move — the roll-down/carry.
- `−D dr` is the first-order gain or loss from the rate move; `D` is duration.
- `+½ C σ² dt` is the second-order convexity term; it is positive for an option-free bond and
  negative for an MBS/callable.

Then explain *why* the second-order term survives: because `(dW)² = dt`. That is the bridge from
the maths to the finance.

### 4.4 Worked examples in the deep dive

- Use one main example from the notes/homework.
- Show the setup before substituting.
- State units at every line where they can go wrong.
- After the result, ask: does the sign make sense? Is the magnitude plausible?
- Add a variant that changes one input, so the reader sees which term moves.
- If the result is surprising, explain the surprise.

### 4.5 Length

No hard page cap. A deep-dive topic is normally 6–12 pages. If it is shorter than 4 pages, it is
probably still an overview. If it is longer than 15, split the topic or move institutional detail
to a box.

The deep dive can be longer than the overview by design. Do not apologise for length; apologise for
padding.

## 4c. Mathematics

Write math in LaTeX. The build pipeline renders it to MathJax SVG.

- Inline: `\( ... \)`. Inline `$...$` is not supported because it conflicts with currency.
- Display: `\[ ... \]` (or `$$ ... $$`).
- Use `\begin{aligned}`, `\begin{pmatrix}`, `\begin{cases}`, `\frac`, `\sum`, `\sqrt`,
  `\mathbf`, `\mathbb`, `\operatorname`.
- Do not put math inside `<code>` or `<pre>`.
- Do not hand-build fractions for new notes. LaTeX is clearer and handles CS notation far better.
- For a numbered display, put it in a `.formula` box; otherwise use a standalone `\[ ... \]`.

Rendering modes:

1. Node + `mathjax-full` → pre-rendered SVG; works in HTML and PDF.
2. Node missing → browser MathJax bundle; HTML works, PDF shows raw TeX. Use `--html-only` or install
   Node (`cd scripts/math && npm install`).
3. Neither → raw TeX; warn the user.

## 5. Choose visuals that do work

| If the idea is… | Use… |
|---|---|
| a sequence of steps | horizontal flow |
| a branch / state | tree |
| a date or cash-flow schedule | timeline |
| a comparison of 2–4 cases | table or cards |
| a trade-off | 2×2 matrix |
| a distribution / sensitivity | line or bar chart |
| a legal / cash-flow structure | boxes + arrows |

Rules:

- One diagram per chapter minimum; two if the chapter has two distinct mechanisms.
- The caption says **what to notice**, not “this is a diagram”.
- Label axes, units, and direction.
- Use colour plus a text label; never colour alone.
- Do not use a chart for two numbers; use a sentence.
- In the deep dive, a text diagram is often better than a decorative chart. Use it to show the
  mechanism, then explain it in prose.

## 6. Traps

Write the mistakes that actually cost marks:

- wrong compounding / accrual;
- price vs rate;
- sign / direction;
- using the real probability instead of the risk-neutral one;
- forgetting carry / accrued interest;
- using the wrong denominator (annuity vs sum of d);
- mixing historical and risk-neutral default probabilities;
- treating a special repo rate as higher;
- using the nominal spread instead of OAS.

Phrase each as a warning, then the correct move. In the deep dive, add **why** the mistake is
tempting.

## 7. Textbook references

At the end of each chapter, give:

- chapter number and title;
- the named sections that match the chapter;
- what to read them for (derivation, exhibits, case).

Example:

> **Ch. 7** “Arbitrage Pricing with Term Structure Models.” Read the sections on rate and price
> trees, risk-neutral pricing, OAS, and P&L attribution. Focus on the worked exhibits with 1-year
> and 1.5-year zeros.

Do not invent page numbers. If you have the PDF, use section names; if you have page numbers,
include them.

## 8. Adaptations

- **Cram sheet**: overview only; one page per topic; formula table + 3 traps + 1 example.
- **Deep dive**: the default second layer. Add derivations, assumptions, edge cases, and “what
  breaks” boxes.
- **Visual learner**: more diagrams, fewer paragraphs in the overview; keep the deep dive's
  explanation ladder, but use a picture at each rung.
- **Non-native speaker**: shorter sentences, glossary box, avoid idioms.
- **Professional audience**: skip toy examples; use market data and institutional detail.
- **No textbook**: cite handout week/slide and homework number instead.

## 9. Anti-patterns

- A wall of text with no visual break.
- Decorative colour with no meaning.
- A formula with undefined symbols.
- A worked example that skips the setup.
- A table that repeats the prose.
- A chart with no units.
- Claims without a source.
- Ten pages of institutional detail and no calculations.
- Copying the lecture slides instead of rebuilding the argument.
- **A deep dive that is just the overview with longer bullets.** Rebuild from intuition.
- **A deep dive that opens with a formal definition.** Start with the problem or the picture.
- **A deep dive that never says why a term has its sign.** The sign is the finance.

## 10. Build order and handoff

1. Build the **overview** first: `build.py --layer overview`.
2. Tell the user the overview is ready and where it is.
3. Build the **deep dive**: `build.py --layer deep`.
4. Run QA on both: `qa.py --layer all`.
5. Hand off to `revision-tutor` and say both files exist. The tutor should use the deep dive for
   “explain” questions and the overview for quick recaps.
