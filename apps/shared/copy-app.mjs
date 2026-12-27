// Copies the program into the folder of an app at build time: node apps/shared/copy-app.mjs <target folder>
// One source: nothing here is edited, and the copy is never committed (see docs/apps-plan.md).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const PARTS = ['index.html', 'manuals', 'vendor', 'sw.js', 'manifest.webmanifest', 'icon.svg', 'LICENSE'];

export function copyApp(target) {
  const out = path.resolve(target);
  if (out === root || root.startsWith(out + path.sep)) throw new Error('The target would replace the repository: ' + out);
  if (fs.existsSync(out) && fs.readdirSync(out).length) throw new Error('The target is not empty: ' + out);
  fs.mkdirSync(out, { recursive: true });
  for (const p of PARTS) fs.cpSync(path.join(root, p), path.join(out, p), { recursive: true });
  // Every local file that the page or the offline list names must be in the copy, or the app opens with a part missing
  const named = new Set();
  const page = fs.readFileSync(path.join(out, 'index.html'), 'utf8');
  for (const m of page.matchAll(/<(?:script|link|img)\b[^>]*?\b(?:src|href)="(?!https?:|data:|blob:|#|\/\/)([\w./-]+)"/g)) named.add(m[1]);
  for (const m of fs.readFileSync(path.join(out, 'sw.js'), 'utf8').matchAll(/'\.\/([^']+)'/g)) named.add(m[1]);
  const missing = [...named].filter(f => !fs.existsSync(path.join(out, f.split(/[?#]/)[0])));
  if (missing.length) throw new Error('Named by the program but not copied: ' + missing.join(', '));
  if (!page.includes('محاكاة — ليست نتائج ميدانية')) throw new Error('The simulation notice is missing from index.html');
  return { out, named: named.size };
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  if (!process.argv[2]) { console.error('usage: node copy-app.mjs <target folder>'); process.exit(2); }
  const r = copyApp(process.argv[2]);
  console.log(`copied to ${r.out}, ${r.named} named files present`);
}
