import { createHash } from 'node:crypto';
import { readdirSync, readFileSync, writeFileSync, statSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const pkgPath = join(dirname(fileURLToPath(import.meta.url)), '..', 'package.json');
const pkg = JSON.parse(readFileSync(pkgPath, 'utf8'));
const version = String(pkg.version || '').trim();
if (!version) throw new Error('Missing version in apps/windows/package.json');

const outDir = resolve(process.argv[2] || join(dirname(pkgPath), 'dist'));
const files = readdirSync(outDir)
  .filter((name) => /\.exe$/i.test(name) && statSync(join(outDir, name)).isFile())
  .sort();

if (!files.length) {
  throw new Error(`No .exe artifacts found in ${outDir}`);
}

const lines = files.map((name) => {
  const hash = createHash('sha256').update(readFileSync(join(outDir, name))).digest('hex');
  return `${hash}  ${name}`;
});

writeFileSync(join(outDir, 'SHA256SUMS.txt'), lines.join('\n') + '\n', 'utf8');
writeFileSync(join(outDir, 'VERSION.txt'), `${version}\n`, 'utf8');
console.log(`Wrote SHA256SUMS.txt (${files.length} files) and VERSION.txt (${version}) in ${outDir}`);
