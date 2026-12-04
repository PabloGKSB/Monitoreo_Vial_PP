import {execFileSync} from 'node:child_process';
import {readFileSync} from 'node:fs';
import {transform} from 'esbuild';
import {fileURLToPath} from 'node:url';

process.chdir(fileURLToPath(new URL('.', import.meta.url)));
for (const name of ['client.js', 'workspace.js', 'view-filters.js', 'v0-view.js',
  'shared-map-view.js', 'candidate-labels.js', 'mobile-map.js', 'session.js', 'google-auth.js', 'build.mjs'])
  execFileSync(process.execPath, ['--check', name], {stdio: 'inherit'});
for (const name of ['styles.css', 'v0.css'])
  await transform(readFileSync(name, 'utf8'), {loader: 'css', logLevel: 'error'});
const html = readFileSync('index.html', 'utf8');
const ids = [...html.matchAll(/\sid="([^"]+)"/g)].map(match => match[1]);
if (ids.length !== new Set(ids).size) throw new Error('IDs HTML duplicados');
for (const match of html.matchAll(/<label\b[^>]*for="([^"]+)"/g))
  if (!ids.includes(match[1])) throw new Error('Etiqueta sin control: ' + match[1]);
console.log('Sintaxis JS/CSS, IDs únicos y controles etiquetados: OK.');
