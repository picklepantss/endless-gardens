// Makes dist/: the game with its models as text, for hosts that won't serve .glb files.   node tools/pack.mjs
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), out = path.join(root, 'dist');
fs.rmSync(out, { recursive: true, force: true }); fs.cpSync(path.join(root, 'game'), out, { recursive: true }); const A = path.join(out, 'assets'); let n = 0;
for (const f of fs.readdirSync(A)) if (f.endsWith('.glb')) { fs.writeFileSync(path.join(A, f + '.txt'), fs.readFileSync(path.join(A, f)).toString('base64')); fs.unlinkSync(path.join(A, f)); n++; }
for (const h of ['index.html', 'nell.html']) { const i = path.join(out, h); fs.writeFileSync(i, fs.readFileSync(i, 'utf8').replace('<html lang="en">', '<html lang="en" data-pack="text">')); } console.log(`dist/ is ready. ${n} models packed as text.`);
