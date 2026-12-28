// Makes the models small enough to send to a phone: every .glb under game/assets that Blender has just written is packed in place.
//   node tools/squeeze.mjs [file.glb ...]        needs gltfpack (npx fetches it, or point GLTFPACK at its cli.js)
import fs from 'fs'; import path from 'path'; import { execFileSync } from 'child_process'; import { fileURLToPath } from 'url'; import { MeshoptSimplifier } from './vendor/meshopt_simplifier.js';
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'game', 'assets'), walk = d => fs.readdirSync(d, { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]);
// sets carry their light painted on, so only puppets need to know which way they face
const plain = (raw, f) => { if (f.includes('people')) return raw; const n = raw.readUInt32LE(12), j = JSON.parse(raw.subarray(20, 20 + n)); for (const m of j.meshes) for (const p of m.primitives) delete p.attributes.NORMAL; let s = Buffer.from(JSON.stringify(j)); s = Buffer.concat([s, Buffer.alloc((4 - s.length % 4) % 4, 32)]); const h = Buffer.from(raw.subarray(0, 20)); h.writeUInt32LE(20 + s.length + raw.length - 20 - n, 8); h.writeUInt32LE(s.length, 12); return Buffer.concat([h, s, raw.subarray(20 + n)]); };
// thinner(): fewer triangles, but never at the cost of the light. The light of every place is painted onto its corners, so a corner may only go if the shape
// hardly moves AND the light hardly changes. (gltfpack's own way of thinning looks at shapes alone, and wiped the evening sun off the gables.)
// How far is "hardly" depends on the piece: 8 mm on a wall, well under one on a wire, a teacup or the little picture inside a knocking mark.
const STEPS = [.0006, .0012, .0024, .0045, .008], SHARE = .09, EYE = .03; await MeshoptSimplifier.ready;
function pieces(I, P, n) {      // which triangles hang together, and how stout each piece is: its surface shared out along its length
  const at = new Map(), up = new Uint32Array(n), F = new Float32Array(3), B = new Uint32Array(F.buffer), root = i => { while (up[i] !== i) i = up[i] = up[up[i]]; return i; };
  for (let i = 0; i < n; i++) { F[0] = P[i * 3]; F[1] = P[i * 3 + 1]; F[2] = P[i * 3 + 2]; const k = B[0] + '_' + B[1] + '_' + B[2]; if (at.has(k)) up[i] = at.get(k); else { at.set(k, i); up[i] = i; } }
  for (let i = 0; i < I.length; i += 3) { const a = root(I[i]), b = root(I[i + 1]); up[b] = a; up[root(I[i + 2])] = root(a); }
  const all = new Map(); for (let i = 0; i < I.length; i += 3) { const r = root(I[i]); let q = all.get(r); if (!q) all.set(r, q = { t: [], s: 0, lo: [1e9, 1e9, 1e9], hi: [-1e9, -1e9, -1e9] }); q.t.push(i); const [a, b, c] = [0, 1, 2].map(k => [0, 1, 2].map(m => P[I[i + k] * 3 + m])); for (const v of [a, b, c]) for (let m = 0; m < 3; m++) { if (v[m] < q.lo[m]) q.lo[m] = v[m]; if (v[m] > q.hi[m]) q.hi[m] = v[m]; }
    const u = b.map((v, m) => v - a[m]), w = c.map((v, m) => v - a[m]); q.s += Math.hypot(u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]) / 2; }
  const by = STEPS.map(() => []); for (const q of all.values()) { const e = q.s / (Math.hypot(...q.hi.map((v, m) => v - q.lo[m])) * 2 * Math.PI + 1e-9) * SHARE; let k = 0; while (k < STEPS.length - 1 && STEPS[k + 1] <= e) k++; for (const i of q.t) by[k].push(I[i], I[i + 1], I[i + 2]); } return by; }
function thinner(raw) {
  const f = Buffer.from(raw), jl = f.readUInt32LE(12), J = JSON.parse(f.subarray(20, 20 + jl)), base = 28 + jl; let a = 0, b = 0;
  const view = (i, T, k) => { const A = J.accessors[i], o = base + (J.bufferViews[A.bufferView].byteOffset || 0) + (A.byteOffset || 0); return new T(f.buffer.slice(f.byteOffset + o, f.byteOffset + o + A.count * k * T.BYTES_PER_ELEMENT)); };
  for (const m of J.meshes) for (const p of m.primitives) {
    const A = J.accessors[p.indices], T = A.componentType === 5125 ? Uint32Array : Uint16Array, I = Uint32Array.from(view(p.indices, T, 1)), P = view(p.attributes.POSITION, Float32Array, 3), n = P.length / 3, C = J.accessors[p.attributes.COLOR_0]?.componentType === 5123 && view(p.attributes.COLOR_0, Uint16Array, 4), U = p.attributes.TEXCOORD_0 !== undefined && view(p.attributes.TEXCOORD_0, Float32Array, 2);
    a += I.length / 3; if (!C || p.attributes.TEXCOORD_1 !== undefined) { b += I.length / 3; continue; }      // leaves and petals are as thin as they get
    const at = new Float32Array(n * 5); for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) at[i * 5 + k] = Math.pow(C[i * 4 + k] / 65535 * 4, 1 / 2.2); if (U) { at[i * 5 + 3] = U[i * 2]; at[i * 5 + 4] = U[i * 2 + 1]; } }
    const N = []; pieces(I, P, n).forEach((t, k) => { if (!t.length) return; const e = STEPS[k], w = e / EYE, [r] = MeshoptSimplifier.simplifyWithAttributes(Uint32Array.from(t), P, 3, at, 5, [w, w, w, w, w], null, 0, e, ['LockBorder', 'ErrorAbsolute', 'Sparse']); for (const i of r) N.push(i); });
    if (!N.length) { b += I.length / 3; continue; } b += N.length / 3; const V = J.bufferViews[A.bufferView], w = Buffer.from(T.from(N).buffer); w.copy(f, base + (V.byteOffset || 0) + (A.byteOffset || 0)); A.count = N.length; V.byteLength = w.length; }
  let s = Buffer.from(JSON.stringify(J)); s = Buffer.concat([s, Buffer.alloc((4 - s.length % 4) % 4, 32)]); const h = Buffer.from(f.subarray(0, 20)); h.writeUInt32LE(20 + s.length + f.length - base + 8, 8); h.writeUInt32LE(s.length, 12); console.log('  ', a, '->', b, 'triangles'); return Buffer.concat([h, s, f.subarray(base - 8)]); }
const files = process.argv.length > 2 ? process.argv.slice(2).map(f => path.resolve(f)) : walk(root).filter(f => f.endsWith('.glb')); let a = 0, b = 0;
for (const f of files) { const raw = fs.readFileSync(f); if (raw.subarray(0, Math.min(raw.length, 4e6)).includes('meshopt_compression')) continue; const out = f.replace(/\.glb$/, '.tmp.glb'), src = f.replace(/\.glb$/, '.raw.glb'); const set = !f.includes('people'); fs.writeFileSync(src, set ? thinner(plain(raw, f)) : raw);
  // puppets keep all of their triangles
  // names, extras and unused-looking attributes are kept: the game drives nodes by name, and cards sway by their second uv set
  const args = ['-i', src, '-o', out, '-cc', '-kn', '-km', '-ke', '-kv', '-vpf', '-vtf', '-vp', '16', '-vt', '16', '-vn', '10', '-vc', '12']; process.env.GLTFPACK ? execFileSync(process.execPath, [process.env.GLTFPACK, ...args]) : execFileSync('npx', ['--yes', 'gltfpack@1.3.0', ...args]);
  const n = fs.statSync(out).size; fs.renameSync(out, f); fs.unlinkSync(src); a += raw.length; b += n; console.log(path.relative(root, f).padEnd(28), (raw.length / 1e6).toFixed(2), '->', (n / 1e6).toFixed(2), 'MB'); }
console.log(files.length ? `${(a / 1e6).toFixed(1)} -> ${(b / 1e6).toFixed(1)} MB` : 'nothing to do');
