import {build} from 'esbuild';
import {copyFile, mkdir} from 'node:fs/promises';
import {fileURLToPath} from 'node:url';

process.chdir(fileURLToPath(new URL('.', import.meta.url)));
await mkdir('dist/assets', {recursive: true});
await build({entryPoints: ['client.js', 'mobile-map.js'], outdir: 'dist/assets', bundle: true,
  minify: true, format: 'esm', target: 'es2022', loader: {'.png': 'dataurl'}});
await copyFile('index.html', 'dist/index.html');
await copyFile('styles.css', 'dist/assets/styles.css');
await copyFile('v0.css', 'dist/assets/v0.css');
await mkdir('dist/assets/brand', {recursive: true});
for (const name of ['logo-dark.png', 'logo-light.png', 'icon.png'])
  await copyFile(`brand/${name}`, `dist/assets/brand/${name}`);
