import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const dir = dirname(fileURLToPath(import.meta.url));
const css = readFileSync(join(dir, 'sun-contrast.css'), 'utf8');

function extractVars(text) {
  const vars = {};
  for (const m of text.matchAll(/(--sun-[a-z-]+)\s*:\s*(#[0-9a-fA-F]{6})\s*;/g)) {
    vars[m[1]] = m[2].toLowerCase();
  }
  return vars;
}

function hexToRgb(hex) {
  const v = hex.replace('#', '');
  return [
    parseInt(v.slice(0, 2), 16),
    parseInt(v.slice(2, 4), 16),
    parseInt(v.slice(4, 6), 16)
  ];
}

function relLuminance([r, g, b]) {
  const lin = (c) => {
    const s = c / 255;
    return s <= 0.03928 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4;
  };
  return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
}

function contrastRatio(fgHex, bgHex) {
  const l1 = relLuminance(hexToRgb(fgHex));
  const l2 = relLuminance(hexToRgb(bgHex));
  const hi = Math.max(l1, l2);
  const lo = Math.min(l1, l2);
  return (hi + 0.05) / (lo + 0.05);
}

const V = extractVars(css);
const PAIRS = [
  ['Body text on page bg', V['--sun-fg'], V['--sun-bg']],
  ['Body text on surface card', V['--sun-fg'], V['--sun-surface']],
  ['Muted text on page bg', V['--sun-muted'], V['--sun-bg']],
  ['Muted text on surface card', V['--sun-muted'], V['--sun-surface']],
  ['Default .btn', V['--sun-btn-fg'], V['--sun-btn-bg']],
  ['Gold .btn-gold', V['--sun-gold-fg'], V['--sun-gold-bg']],
  ['Sky .btn-sky', V['--sun-sky-fg'], V['--sun-sky-bg']],
  ['Green .btn-green', V['--sun-green-fg'], V['--sun-green-bg']],
  ['Red .btn-red', V['--sun-red-fg'], V['--sun-red-bg']],
  ['Purple .btn-purp', V['--sun-purp-fg'], V['--sun-purp-bg']],
  ['Active/Selected .btn.on', V['--sun-on-fg'], V['--sun-on-bg']],
  ['Disabled .btn:disabled (base stripe)', V['--sun-dis-fg'], V['--sun-dis-bg']],
  ['Disabled .btn:disabled (hatch stripe #cbd5e1)', V['--sun-dis-fg'], '#cbd5e1'],
  ['Warning / Simulation banner', V['--sun-warn-fg'], V['--sun-warn-bg']],
  ['Input text on input bg', V['--sun-fg'], V['--sun-bg']]
];

// Verify structural CSS rules for both 2D & 3D looks and clear disabled styling
assert.match(css, /\[data-sun-contrast="1"\]\[data-look="3d"\]/, 'must style 3D look');
assert.match(css, /\[data-sun-contrast="1"\]\[data-look="2d"\]/, 'must style 2D look');
assert.match(css, /:disabled/, 'must style :disabled buttons clearly');
assert.match(css, /border:\s*2px\s+dashed/, 'disabled buttons must use dashed border');

let minRatio = Infinity;
console.log('Sun-Contrast WCAG AAA Audit (threshold >= 7.0:1):');
for (const [label, fg, bg] of PAIRS) {
  assert.ok(fg && bg, `Missing color token for ${label}`);
  const ratio = contrastRatio(fg, bg);
  minRatio = Math.min(minRatio, ratio);
  const pass = ratio >= 7.0;
  console.log(`  ${pass ? 'PASS' : 'FAIL'} | ${ratio.toFixed(2)}:1 | ${label} (${fg} on ${bg})`);
  assert.ok(pass, `${label} failed WCAG AAA 7:1 contrast: got ${ratio.toFixed(2)}:1`);
}
console.log(`ALL ${PAIRS.length} PAIRS PASSED (minimum contrast = ${minRatio.toFixed(2)}:1 >= 7.0:1).`);
