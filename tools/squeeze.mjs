// Makes the models small enough to send to a phone: every .glb under game/assets that Blender has just written is packed in place.
//   node tools/squeeze.mjs [file.glb ...]        needs gltfpack (npx fetches it, or point GLTFPACK at its cli.js)
import fs from 'fs'; import path from 'path'; import { execFileSync } from 'child_process'; import { fileURLToPath } from 'url';
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'game', 'assets'), walk = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
// sets carry their light painted on, so only puppets need to know which way they face
const plain = (raw, f) => { if (f.includes('people')) return raw; const n = raw.readUInt32LE(12), j = JSON.parse(raw.subarray(20, 20 + n)); for (const m of j.meshes) for (const p of m.primitives) delete p.attributes.NORMAL; let s = Buffer.from(JSON.stringify(j)); s = Buffer.concat([s, Buffer.alloc((4 - s.length % 4) % 4, 32)]); const h = Buffer.from(raw.subarray(0, 20)); h.writeUInt32LE(20 + s.length + raw.length - 20 - n, 8); h.writeUInt32LE(s.length, 12); return Buffer.concat([h, s, raw.subarray(20 + n)]); };
const KEEP = { street: '0.8', home: '0.8' };          // how many of the triangles: these two have kerbs and wires, and thinner ones show daylight
const files = process.argv.length > 2 ? process.argv.slice(2).map(f => path.resolve(f)) : walk(root).filter(f => f.endsWith('.glb')); let a = 0, b = 0;
for (const f of files) { const raw = fs.readFileSync(f); if (raw.subarray(0, Math.min(raw.length, 4e6)).includes('meshopt_compression')) continue; const out = f.replace(/\.glb$/, '.tmp.glb'), src = f.replace(/\.glb$/, '.raw.glb'); fs.writeFileSync(src, plain(raw, f));
  // scenery loses the triangles nobody can see; puppets keep all of theirs
  // names, extras and unused-looking attributes are kept: the game drives nodes by name, and cards sway by their second uv set
  const args = ['-i', src, '-o', out, '-cc', '-kn', '-km', '-ke', '-kv', '-vpf', '-vtf', '-vp', '16', '-vt', '16', '-vn', '10', '-vc', '12', ...(f.includes('people') ? [] : ['-si', KEEP[path.basename(f, '.glb')] || '0.42', '-slb'])]; process.env.GLTFPACK ? execFileSync(process.execPath, [process.env.GLTFPACK, ...args]) : execFileSync('npx', ['--yes', 'gltfpack@1.3.0', ...args]);
  const n = fs.statSync(out).size; fs.renameSync(out, f); fs.unlinkSync(src); a += raw.length; b += n; console.log(path.relative(root, f).padEnd(28), (raw.length / 1e6).toFixed(2), '->', (n / 1e6).toFixed(2), 'MB'); }
console.log(files.length ? `${(a / 1e6).toFixed(1)} -> ${(b / 1e6).toFixed(1)} MB` : 'nothing to do');
