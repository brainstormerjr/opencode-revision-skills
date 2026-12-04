#!/usr/bin/env node
/*
 * Pre-render LaTeX math in an HTML fragment to inline MathJax SVG.
 *
 * Usage: node render.js < input.html > output.html
 * Requires: mathjax-full installed in this folder (`npm install --prefix .`).
 *
 * Supported delimiters:
 *   \( ... \)     inline
 *   \[ ... \]     display
 *   $$ ... $$     display
 *
 * Inline dollar delimiters are intentionally not supported: they are ambiguous
 * with currency in finance notes.
 *
 * Math is skipped inside <code>, <pre>, <script>, <style>, and <textarea>.
 */
"use strict";

let mathjax, TeX, SVG, liteAdaptor, RegisterHTMLHandler, AllPackages;
try {
  ({ mathjax } = require("mathjax-full/js/mathjax.js"));
  ({ TeX } = require("mathjax-full/js/input/tex.js"));
  ({ SVG } = require("mathjax-full/js/output/svg.js"));
  ({ liteAdaptor } = require("mathjax-full/js/adaptors/liteAdaptor.js"));
  ({ RegisterHTMLHandler } = require("mathjax-full/js/handlers/html.js"));
  ({ AllPackages } = require("mathjax-full/js/input/tex/AllPackages.js"));
} catch (err) {
  process.stderr.write(
    "mathjax-full is not installed. Run: cd scripts/math && npm install\n"
  );
  process.exit(3);
}

const adaptor = liteAdaptor();
RegisterHTMLHandler(adaptor);

const tex = new TeX({ packages: AllPackages });
const svg = new SVG({ fontCache: "local" });
const doc = mathjax.document("", { InputJax: tex, OutputJax: svg });

function convert(texString, display) {
  try {
    const node = doc.convert(texString.trim(), { display });
    return adaptor.outerHTML(node);
  } catch (err) {
    return null;
  }
}

function inline(value) {
  const out = convert(value, false);
  return out ? `<span class="math-inline">${out}</span>` : null;
}

function display(value) {
  const out = convert(value, true);
  return out ? `<div class="math-display">${out}</div>` : null;
}

function renderText(text) {
  // Display delimiters first, so $$...$$ is not consumed by $...$.
  text = text.replace(/\\\[([\s\S]+?)\\\]/g, (m, body) => display(body) || m);
  text = text.replace(/\$\$([\s\S]+?)\$\$/g, (m, body) => display(body) || m);
  text = text.replace(/\\\(([\s\S]+?)\\\)/g, (m, body) => inline(body) || m);
  return text;
}

let input = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (chunk) => { input += chunk; });
process.stdin.on("end", () => {
  let skipDepth = 0;
  const parts = input.split(/(<\/?[a-zA-Z][^>]*>|<!--[\s\S]*?-->)/g);
  const output = parts.map((part) => {
    if (!part) return part;
    if (part.startsWith("<")) {
      const match = part.match(/^<\/?\s*([a-zA-Z0-9-]+)/);
      const tag = match ? match[1].toLowerCase() : "";
      const closing = /^<\//.test(part);
      if (["code", "pre", "script", "style", "textarea"].includes(tag)) {
        if (closing) skipDepth = Math.max(0, skipDepth - 1);
        else if (!/\/>$/.test(part)) skipDepth += 1;
      }
      return part;
    }
    return skipDepth === 0 ? renderText(part) : part;
  });
  process.stdout.write(output.join(""));
});
