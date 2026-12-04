# Component cookbook

Every chapter is a `<section class="chapter">` with an `id` that matches `meta.json`.
Use one topic accent colour per chapter via CSS variables:

```html
<section class="chapter" id="trees"
  style="--c:#6d28d9; --cl:#f5f3ff; --cm:#ddd6fe">
```

## Chapter header

```html
<header class="chapter-head">
  <div class="chapter-num">04</div>
  <div class="chapter-body">
    <div class="chapter-kicker">Week 4 · Textbook Ch. 7–9</div>
    <h2>Interest rate trees</h2>
    <p class="lede">One sentence on what this chapter lets the reader do.</p>
  </div>
  <div class="chapter-mark">
    <span class="weight">CORE TOOL</span>
    <div class="dots">●●●●●</div>
  </div>
</header>
```

## Section heading

```html
<h3><span class="h3n">4.1</span>Calibrating the tree</h3>
<p class="section-intro">Optional one-line framing.</p>
```

## Cards

```html
<div class="cards">        <!-- 2 columns -->
<div class="cards three">  <!-- 3 columns -->
<div class="cards four">   <!-- 4 columns -->
  <div class="card">
    <h5>Title</h5>
    <p>Short body.</p>
    <p class="cap">Small caption.</p>
  </div>
</div>
```

## Callouts

```html
<div class="callout key"><span class="label">The one idea</span><p>…</p></div>
<div class="callout trap"><span class="label">Common exam traps</span><ul>…</ul></div>
<div class="callout exam"><span class="label">Worked example</span><p>…</p></div>
<div class="callout check"><span class="label">Check yourself · answers below</span>…</div>
<div class="callout ref"><span class="label">Read further · textbook</span><p>…</p></div>
<div class="callout warn"><span class="label">Warning</span><p>…</p></div>
```

## Formula

```html
<div class="formula">
  <div class="flabel">Par swap rate</div>
  <div class="fbody">s = <span class="frac"><span class="num">1 − d(T)</span><span class="den">Σ δ d(t<sub>i</sub>)</span></span></div>
  <div class="fnote">δ = accrual; d(t) = discount factor.</div>
</div>
```

Use `sub`/`sup` in HTML text freely. Do **not** put `<sub>`/`<sup>` inside SVG `<text>`; use Unicode (`r₀`, `σ²`) or plain text (`F(T)`).

## Table

```html
<div class="table-wrap">
  <table>
    <thead><tr><th>Case</th><th class="num">Value</th><th>Note</th></tr></thead>
    <tbody>
      <tr><td>Base</td><td class="num">4.81%</td><td>Par swap</td></tr>
    </tbody>
  </table>
  <div class="tcap">Optional caption.</div>
</div>
```

## Flow

```html
<div class="flow">
  <div class="step"><b>1 · Setup</b>What you know.</div>
  <div class="arrow">→</div>
  <div class="step"><b>2 · Rule</b>What you apply.</div>
  <div class="arrow">→</div>
  <div class="step"><b>3 · Check</b>Units and sign.</div>
</div>
```

## Chart / diagram

```html
<div class="svg-box">
  <svg viewBox="0 0 800 250" xmlns="http://www.w3.org/2000/svg">
    <!-- shapes, lines, text -->
  </svg>
  <div class="svg-cap">What the reader should notice.</div>
</div>
```

If the chart lands at the top of a printed page, WeasyPrint may clip it. Run:

```bash
python3 scripts/safe_chart.py --file .revision/parts/03_topic.html --width 1600
```

This replaces the SVG with a base64 PNG `<img class="chart-img">`.

## Two columns

```html
<div class="two-col">
  <div>Left block.</div>
  <div class="callout key" style="margin-top:0">Right block.</div>
</div>
```

## Q&A / self-check

```html
<table class="qa">
  <tr><td class="q">Question?</td><td class="a">Answer.</td></tr>
</table>
```

## Cheat-sheet table

Inside a section with `class="chapter cheat"`, use a compact table:

```html
<div class="table-wrap"><table>
  <thead><tr><th>Quantity</th><th>Formula</th><th>Note</th></tr></thead>
  <tbody><tr><td>DV01</td><td>…</td><td>…</td></tr></tbody>
</table></div>
```

## Big numbers / stat strip

```html
<div class="big-stat">
  <div class="stat"><div class="v">$2,266</div><div class="l">DV01 per bp</div></div>
  <div class="stat"><div class="v">−$56,384</div><div class="l">+25 bp P&amp;L</div></div>
</div>
```

## Keep blocks together

Add `class="avoid"` to a wrapper that must not split across pages (a heading + chart, a formula + table).

## End-of-chapter pair

To save a page, put the check and the textbook reference side by side:

```html
<div class="two-col endpair">
  <div class="callout check">…</div>
  <div class="callout ref">…</div>
</div>
```

## Deep-dive chapter pattern

The deep dive uses the same components, but the rhythm is different. Use prose between the blocks,
not a stack of bullets.

```html
<div class="callout key">
  <span class="label">The one-line answer</span>
  <p>One or two plain sentences. No symbols yet.</p>
</div>

<h3><span class="h3n">4.1</span>Why this exists</h3>
<p>Problem → concrete situation → analogy. Short paragraphs.</p>

<h3><span class="h3n">4.2</span>The setup, symbol by symbol</h3>
<div class="table-wrap"><table>
  <thead><tr><th>Symbol</th><th>Meaning</th><th>Units / convention</th></tr></thead>
  <tbody><tr><td>r</td><td>short rate</td><td>annual, decimal</td></tr></tbody>
</table></div>

<h3><span class="h3n">4.3</span>The formula, term by term</h3>
<div class="formula">
  <div class="flabel">The core equation</div>
  <div class="fbody">dP/P = f(T) dt − D dr + ½ C σ² dt</div>
  <div class="fnote">D = duration; C = convexity; f(T) = roll-down/carry.</div>
</div>
<p>Explain each term in words before moving on.</p>

<h3><span class="h3n">4.4</span>Where it comes from</h3>
<div class="flow">
  <div class="step"><b>1 · Start</b>Definition or law.</div>
  <div class="arrow">→</div>
  <div class="step"><b>2 · Substitute</b>Model for the underlying.</div>
  <div class="arrow">→</div>
  <div class="step"><b>3 · Expand</b>Keep surviving terms.</div>
  <div class="arrow">→</div>
  <div class="step"><b>4 · Interpret</b>Name each term.</div>
</div>

<h3><span class="h3n">4.5</span>Worked example</h3>
<div class="callout exam">
  <span class="label">Setup → substitution → result → check</span>
  <p>Show the numbers and units at each stage.</p>
</div>

<h3><span class="h3n">4.6</span>What the result means</h3>
<p>Translate the algebra back into finance. Which term dominates? Which sign?</p>

<h3><span class="h3n">4.7</span>What breaks, and what it connects to</h3>
<div class="callout warn"><span class="label">What breaks</span><p>Assumption → failure case → symptom.</p></div>

<div class="callout trap"><span class="label">Common mistakes</span><ul>…</ul></div>
<div class="callout check"><span class="label">Check yourself · answers below</span>…</div>
<div class="callout ref"><span class="label">Read further · textbook</span><p>…</p></div>
```

Rules for the deep dive:

- Paragraphs, not bullet fragments. Bullets are for inventories and traps.
- Define a symbol before the equation that uses it.
- Say what each term does, not just what it is called.
- Point to the one algebraic step where the intuition becomes visible.
- Add a “what breaks” box: assumptions and failure symptoms.
- Add a “connections” paragraph: which later chapter reuses the result.
- Do not repeat the overview verbatim. Rebuild the topic from the ground up.

## Mathematics (LaTeX)

Prefer LaTeX for notation. Write it directly in the HTML:

```html
<p>Inline: \(\mathbf{A}\mathbf{x} = \lambda \mathbf{x}\).</p>

<div class="formula">
  <div class="flabel">Eigenvalue equation</div>
  <div class="fbody">\[\det(\mathbf{A} - \lambda \mathbf{I}) = 0\]</div>
  <div class="fnote">\(\lambda\) is an eigenvalue.</div>
</div>

\[
\begin{aligned}
\nabla f(\mathbf{x}) &= \mathbf{A}\mathbf{x} - \mathbf{b}, \\
\mathbf{x}_{t+1} &= \mathbf{x}_t - \eta \nabla f(\mathbf{x}_t).
\end{aligned}
\]
```

Supported delimiters: `\(...\)` inline; `\[...\]` and `$$...$$` display. Inline `$...$` is intentionally not supported because it is ambiguous with currency.
Environments such as `aligned`, `matrix`, `cases`, and `pmatrix` work.

Rules:

- Do not put math inside `<code>` or `<pre>`.
- Do not hand-build fractions for new notes; use `\frac`, `\sum`, `\sqrt`, `\mathbf`, `\mathbb`.
- Keep display equations inside a `.formula` or a `.math-display` wrapper.
- If MathJax cannot render an expression, it leaves the raw TeX visible; check the PDF.
