// Run after packaging, e.g. node ../shared/verify-bundle.mjs www "$APP/public"
import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';

const [source, bundle] = process.argv.slice(2);
if (!source || !bundle) throw new Error('Usage: verify-bundle.mjs source bundle');
function verify(relative) {
  for (const entry of readdirSync(join(source, relative), { withFileTypes: true })) {
    const file = join(relative, entry.name);
    if (entry.isDirectory()) verify(file);
    else if (!readFileSync(join(source, file)).equals(readFileSync(join(bundle, file)))) {
      throw new Error('Packaged file differs: ' + file);
    }
  }
}
readFileSync(join(source, 'index.html'));
verify('');
console.log('All source files match the packaged application.');
