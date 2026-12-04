# Explanation patterns

Each pattern is a shape, not a script. Keep the user’s notation and the notes’ examples.

## 1. “I don’t understand X”

1. One-line plain-language answer.
2. Analogy or concrete story.
3. The smallest formula that captures it.
4. A numerical example with easy numbers.
5. A check question.

Do not open with the formal definition. The definition lands after the intuition.

## 2. “Why does X happen?”

Trace the mechanism:

- cause → first effect → second effect → observed result;
- name the actor whose behaviour changes;
- name the constraint or arbitrage that forces the result.

Example: “Why do forwards exceed expected rates?” → investors dislike the bad state → the forward
price embeds a risk premium → the forward rate is above the expected rate; convexity pushes the
other way.

## 3. “Show me the math”

1. State the starting equation.
2. Define every symbol and the convention.
3. Do one algebraic step per line.
4. Say what cancels and why.
5. End with the result and a sanity check.

Do not skip the setup. If the user is stuck, ask to see their line and correct the first wrong one.

## 4. “Give me an exam answer”

Use a mark scheme shape:

- **Setup:** what is given, what is asked, convention.
- **Formula:** the expression.
- **Substitution:** numbers in the right units.
- **Result:** value + units.
- **Interpretation:** one sentence on what it means / sign / direction.

For a “discuss” question: point → mechanism → evidence/example → caveat.

## 5. “Quiz me”

- One question at a time.
- Wait for the answer.
- Mark: correct / partially correct / wrong.
- Explain the gap in 2–3 sentences.
- Increase difficulty only after two correct answers.

Mix:

- one definition;
- one direction/sign;
- one calculation;
- one “what if”;
- one trap.

## 6. “Compare X and Y”

A table with rows = features:

| Feature | X | Y |
|---|---|---|
| Cash flow | | |
| Risk | | |
| Sign / direction | | |
| Exam signal | | |

Then one sentence: “The exam usually distinguishes them by …”.

## 7. “I’m stuck on this calculation”

1. Ask for the user’s line (or read it if pasted).
2. Check the setup first: formula, units, sign, timeline.
3. Check the arithmetic second.
4. Say the **first** wrong line, not every wrong line.
5. Give a one-line repair and let the user continue.

## 8. “Explain like I’m 12”

- One analogy.
- No symbols in the first pass.
- One tiny numerical example (1, 2, 10).
- Then map the analogy back to the technical term.

Do not be condescending; keep the technical term visible.

## 9. “What if …?”

Use a sensitivity frame:

- Which term moves?
- Which direction?
- Which case switches (e.g. CTD, positive/negative basis, in/out of the money)?
- Is the effect first-order or second-order?

A tiny table beats a paragraph.

## 10. “The notes are wrong”

1. Check the notes and the source.
2. If the notes are right, explain the user’s misreading.
3. If the notes are wrong, say so plainly: “You’re right — the sign is wrong.”
4. Offer a patch: “I can fix §4.2 and rebuild the PDF.”
5. Do not silently teach a different convention from the notes.

## 11. “I have an exam tomorrow”

Cut to:

- the 5 formulas that cover most marks;
- the 3 direction rules;
- the 2 traps;
- one worked example.

Do not dump the whole pack. Ask which topic is weakest.

## 12. “Teach me the whole chapter”

If the pack has a deep dive, use its chapter spine: one-line answer → why → setup → formula term by
term → derivation → worked example → what breaks. If it is overview-only, use:

1. one idea;
2. picture;
3. three mechanics;
4. one example;
5. traps;
6. three questions.

Stop after each block and ask “Does that land?”. Do not monologue for 2,000 words unless the user
asked for the full walkthrough.

## 13. “Talk me through it” / “Explain deeply”

This is the pattern for a two-layer pack. Use the deep dive as the spine, not the overview.

1. **One-line answer** — plain language, no symbols.
2. **Why it exists** — problem, concrete situation, analogy.
3. **Setup** — the object, the variables, the convention. Define every symbol.
4. **Formula** — the smallest equation that captures the idea.
5. **Term by term** — what each piece does in financial language. Say why the sign is what it is.
6. **Where it comes from** — the 3–5 derivation steps that make the result believable. One step per
   line. Say what cancels and why.
7. **Worked example** — setup → substitution → result → sanity check. Then a variant with one input
   changed.
8. **What it means** — which term dominates, what a trader/risk manager concludes.
9. **What breaks** — assumptions, failure cases, symptoms.
10. **Common mistake** — why it is tempting, then the correct move.
11. **Check question** — one question that tests the mechanism.
12. **Source** — “Deep dive §4.6, pp. 5–6; overview p.5”.

Rules:

- Do not open with the formal definition. The definition lands after the intuition.
- Do not just list the deep dive's headings. Explain the links between them.
- If the user asks “why” about one term, go deeper on that term, not the whole chapter.
- If the deep dive is missing, say the pack is overview-only and teach from the overview.
- If the deep dive's explanation is too long for the chat, give the first 600 words and offer the
  rest as a follow-up.

## 14. “What’s the difference between the overview and the deep dive?”

Answer briefly:

> The overview is the map: the picture, the formula, one example, the traps. The deep dive is the
> lesson: why the idea exists, what every term means, where the formula comes from, and what breaks.
> Start with the overview; open the deep dive when a step is compressed.

Then point to the two files and their page maps.
