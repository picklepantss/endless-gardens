// Makes dist/: the game with its models as text, for hosts that won't serve .glb files.   node tools/pack.mjs
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), out = path.join(root, 'dist');
fs.rmSync(out, { recursive: true, force: true }); fs.cpSync(path.join(root, 'game'), out, { recursive: true }); const A = path.join(out, 'assets'); let n = 0;
const walk = d => { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const f = path.join(d, e.name); if (e.isDirectory()) walk(f); else if (e.name.endsWith('.glb')) { fs.writeFileSync(f + '.txt', fs.readFileSync(f).toString('base64')); fs.unlinkSync(f); n++; } } }; walk(A);
for (const h of ['index.html', 'nell.html']) { const i = path.join(out, h); fs.writeFileSync(i, fs.readFileSync(i, 'utf8').replace('<html lang="en">', '<html lang="en" data-pack="text">')); } console.log(`dist/ is ready. ${n} models packed as text.`);
