// Copies Mol*'s prebuilt viewer into the skill, with the licenses of everything compiled into it.
import { copyFileSync, existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const assets = '../../plugins/science-skills/skills/view-protein-structure/assets';
const viewer = 'node_modules/molstar/build/viewer';

copyFileSync(join(viewer, 'molstar.js'), join(assets, 'molstar.js'));
copyFileSync(join(viewer, 'molstar.css'), join(assets, 'molstar.css'));

const { sources } = JSON.parse(readFileSync(join(viewer, 'molstar.js.map'), 'utf8'));
const names = new Set(['molstar']);
for (const source of sources) {
  const match = source.match(/node_modules\/((?:@[^/]+\/)?[^/]+)/);
  if (match) names.add(match[1]);
}

const rule = '='.repeat(72);
const out = ['Third-party software in molstar.js and molstar.css\n'];
for (const name of [...names].sort()) {
  const dir = join('node_modules', name);
  if (!existsSync(dir)) throw new Error(`${name} is compiled into the viewer but is not installed`);
  const pkg = JSON.parse(readFileSync(join(dir, 'package.json'), 'utf8'));
  out.push(`\n${rule}\n${pkg.name} ${pkg.version} (${pkg.license ?? 'see package'})\n${rule}\n`);
  for (const file of readdirSync(dir).sort()) {
    if (/^(license|licence|copying|notice)/i.test(file)) out.push(readFileSync(join(dir, file), 'utf8'));
  }
}
writeFileSync(join(assets, 'THIRD-PARTY-LICENSES.txt'), out.join('\n'));
