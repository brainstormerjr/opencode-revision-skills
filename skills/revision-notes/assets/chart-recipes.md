# Chart recipes

Write inline SVG in the part file. Keep the `viewBox` and let CSS set width to 100%.
Use the topic accent colour for the main shape, a light tint for fills, and slate for axes.
Always add a `.svg-cap` that tells the reader what to notice — not what the shapes are.

## 1. Horizontal flow

```html
<div class="svg-box">
  <svg viewBox="0 0 800 150" xmlns="http://www.w3.org/2000/svg">
    <defs><marker id="a" markerWidth="9" markerHeight="9" refX="7" refY="3" orient="auto">
      <path d="M0,0 L0,6 L8,3 z" fill="#1d4ed8"/></marker></defs>
    <rect x="30" y="45" width="180" height="60" rx="9" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
    <text x="120" y="72" text-anchor="middle" font-size="13" font-weight="700" fill="#1d4ed8">Input</text>
    <text x="120" y="91" text-anchor="middle" font-size="11" fill="#475569">what you know</text>
    <line x1="215" y1="75" x2="300" y2="75" stroke="#1d4ed8" stroke-width="2" marker-end="url(#a)"/>
    <rect x="305" y="45" width="180" height="60" rx="9" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
    <text x="395" y="80" text-anchor="middle" font-size="13" fill="#1d4ed8">Rule</text>
    <line x1="490" y1="75" x2="575" y2="75" stroke="#1d4ed8" stroke-width="2" marker-end="url(#a)"/>
    <rect x="580" y="45" width="180" height="60" rx="9" fill="#eff6ff" stroke="#1d4ed8" stroke-width="2"/>
    <text x="670" y="80" text-anchor="middle" font-size="13" fill="#1d4ed8">Output</text>
  </svg>
  <div class="svg-cap">Read left to right: the rule turns the input into the answer.</div>
</div>
```

## 2. Binomial / rate tree

```html
<div class="svg-box">
  <svg viewBox="0 0 760 260" xmlns="http://www.w3.org/2000/svg">
    <defs><marker id="t" markerWidth="9" markerHeight="9" refX="7" refY="3" orient="auto">
      <path d="M0,0 L0,6 L8,3 z" fill="#6d28d9"/></marker></defs>
    <line x1="150" y1="130" x2="300" y2="65" stroke="#a78bfa" stroke-width="2" marker-end="url(#t)"/>
    <line x1="150" y1="130" x2="300" y2="195" stroke="#a78bfa" stroke-width="2" marker-end="url(#t)"/>
    <text x="205" y="85" font-size="12" fill="#6d28d9">p</text>
    <text x="205" y="190" font-size="12" fill="#6d28d9">1−p</text>
    <rect x="30" y="105" width="120" height="50" rx="8" fill="#ede9fe" stroke="#6d28d9" stroke-width="2"/>
    <text x="90" y="136" text-anchor="middle" font-size="14" fill="#4c1d95">r₀</text>
    <rect x="300" y="40" width="120" height="50" rx="8" fill="#f5f3ff" stroke="#8b5cf6"/>
    <text x="360" y="71" text-anchor="middle" font-size="14" fill="#4c1d95">r up</text>
    <rect x="300" y="170" width="120" height="50" rx="8" fill="#f5f3ff" stroke="#8b5cf6"/>
    <text x="360" y="201" text-anchor="middle" font-size="14" fill="#4c1d95">r down</text>
  </svg>
  <div class="svg-cap">Calibrate p so the tree reprices the traded bond.</div>
</div>
```

## 3. Timeline

```html
<div class="svg-box">
  <svg viewBox="0 0 800 160" xmlns="http://www.w3.org/2000/svg">
    <line x1="70" y1="90" x2="730" y2="90" stroke="#94a3b8" stroke-width="1.5"/>
    <circle cx="150" cy="90" r="6" fill="#0891b2"/>
    <circle cx="400" cy="90" r="6" fill="#0891b2"/>
    <circle cx="650" cy="90" r="6" fill="#0891b2"/>
    <text x="150" y="70" text-anchor="middle" font-size="11" fill="#0e7490">today</text>
    <text x="400" y="70" text-anchor="middle" font-size="11" fill="#0e7490">reset</text>
    <text x="650" y="70" text-anchor="middle" font-size="11" fill="#0e7490">payment</text>
    <text x="275" y="115" text-anchor="middle" font-size="10" fill="#64748b">accrual</text>
  </svg>
  <div class="svg-cap">Label the dates the formula uses; most errors are date errors.</div>
</div>
```

## 4. Two-series line chart

```html
<div class="svg-box">
  <svg viewBox="0 0 760 250" xmlns="http://www.w3.org/2000/svg">
    <line x1="70" y1="205" x2="720" y2="205" stroke="#cbd5e1" stroke-width="1.5"/>
    <line x1="70" y1="30" x2="70" y2="205" stroke="#cbd5e1" stroke-width="1.5"/>
    <path d="M70,70 C220,110 400,150 720,185" fill="none" stroke="#c2410c" stroke-width="3"/>
    <path d="M70,50 L720,190" fill="none" stroke="#94a3b8" stroke-width="2" stroke-dasharray="6 4"/>
    <text x="540" y="160" font-size="10" fill="#9a3412">actual</text>
    <text x="540" y="120" font-size="10" fill="#64748b">benchmark</text>
    <text x="720" y="225" text-anchor="end" font-size="10" fill="#64748b">x</text>
    <text x="60" y="35" text-anchor="end" font-size="10" fill="#64748b">y</text>
  </svg>
  <div class="svg-cap">Say which line is which in the caption; do not rely on colour alone.</div>
</div>
```

## 5. 2×2 matrix

```html
<div class="svg-box">
  <svg viewBox="0 0 600 300" xmlns="http://www.w3.org/2000/svg">
    <line x1="300" y1="20" x2="300" y2="280" stroke="#cbd5e1"/>
    <line x1="30" y1="150" x2="570" y2="150" stroke="#cbd5e1"/>
    <text x="165" y="80" text-anchor="middle" font-size="12" fill="#334155">Low risk / high carry</text>
    <text x="435" y="80" text-anchor="middle" font-size="12" fill="#334155">High risk / high carry</text>
    <text x="165" y="230" text-anchor="middle" font-size="12" fill="#334155">Low risk / low carry</text>
    <text x="435" y="230" text-anchor="middle" font-size="12" fill="#334155">High risk / low carry</text>
  </svg>
  <div class="svg-cap">A matrix is for trade-offs; put the axes in the caption.</div>
</div>
```

## Rules

- One idea per chart. If it needs a paragraph to explain, split it.
- Label axes, units, and the direction of a move.
- Use colour plus text/shape; never colour alone.
- Keep text at 10–14 px in the `viewBox`.
- Avoid `<sup>`/`<sub>` inside `<text>`; use Unicode or plain text.
- Run `safe_chart.py` before the final build if a chart lands at a page top.
