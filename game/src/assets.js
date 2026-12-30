// Fetching and dressing. The shelf (textures, people) is shared by every place; a set is fetched when somebody is on the way to it.
import * as THREE from 'three';
import { GLTFLoader } from '../vendor/GLTFLoader.js';
import { MeshoptDecoder } from '../vendor/meshopt_decoder.js';
import * as SK from '../vendor/utils/SkeletonUtils.js';
import { openTextures, fetchTexture, texture, texturesReady, textures, setMaterial, groundMaterial, shadeMaterial, waterMaterial, puppetMaterial } from './look.js';
MeshoptDecoder.ready?.catch(() => { }); const BASE = new URL('../assets/', import.meta.url).href, WORDS = new URL('../data/words/', import.meta.url).href, bare = n => n.replace(/\.\d+$/, '');
export class Assets {
  constructor(renderer) { openTextures(renderer, BASE); this.gl = new GLTFLoader(); this.ready = this.unpacker().then(d => this.gl.setMeshoptDecoder(d)); this.people = {}; this.todo = 0; this.done = 0; this.onProgress = null; }
  // the models are unpacked by a little WebAssembly. where a page isn't allowed any, the long way round
  async unpacker() { try { await MeshoptDecoder.ready; if (MeshoptDecoder.supported) return MeshoptDecoder; } catch { } return (await import('../vendor/meshopt_decoder_reference.js')).MeshoptDecoder; }
  async track(p) { this.todo++; try { return await p; } finally { this.done++; this.onProgress?.(this.done / this.todo); } }
  async get(u) { const q = await fetch(u); if (!q.ok) throw new Error(u); return q; }
  json(u) { return this.track(this.get(u).then(q => q.json())); }
  // tools/pack.mjs can turn the models into text, for hosts that won't hand out .glb files
  glb(n) { const pack = !!document.documentElement.dataset.pack; return this.track(this.get(BASE + n + (pack ? '.glb.txt' : '.glb')).then(async q => { let b; if (pack) { const t = atob(await q.text()), a = new Uint8Array(t.length); for (let i = 0; i < t.length; i++) a[i] = t.charCodeAt(i); b = a.buffer; } else b = await q.arrayBuffer(); await this.ready; return this.gl.parseAsync(b, BASE); })); }
  person(n) { return this.people[n] ||= this.glb('people/' + n).then(g => { g.scene.traverse(o => { const m = o.isMesh && bare(o.material.name); if (m && m !== 'lamp') texture(m); }); return g.scene; }); }          // and send for their paint, before anybody needs to look them in the eye
  async core() { this.gain = await this.json(BASE + 'people/gain.json'); const [nell, knocker, keep] = await Promise.all([this.person('nell'), this.person('knocker'), this.person('keepsakes')]); return { nell, knocker, keep }; }
  // one place: its set, its plan, its words, and everybody who lives there
  async place(def) {
    const dir = def.id + '/', cast = {}, own = {}, bits = [this.json(BASE + dir + 'layout.json'), this.glb(dir + def.id), this.json(WORDS + def.id + '.json').catch(() => ({})), ...(def.people || []).map(n => this.person(n).then(s => { cast[n] = s; }))];
    const [L, set, words] = await Promise.all(bits); for (const n of L.own || def.own || []) own[n] = fetchTexture(n, dir); await texturesReady(); Object.assign(textures, own);
    const nodes = {}, mats = {}, lk = def.look || {}, make = n => setMaterial(n, L.gain[n] || 1, L.scale, lk.coat, lk.panes), get = n => mats[n] ||= make(n);
    set.scene.traverse(o => { if (o.name && !nodes[o.name]) nodes[o.name] = o; if (!o.isMesh) return; const n = bare(o.material.name);
      if (o.name.startsWith('ground')) o.material = groundMaterial(L, lk.ground); else if (n === 'water') o.material = waterMaterial(lk.sky?.map); else if (n === 'shade') { o.material = shadeMaterial(textures.shade_lawn, .74, false); o.renderOrder = 2; } else if (n === 'shade_cloth') { o.material = shadeMaterial(textures.shades, .90, true); o.material.uniforms.uPh.value = Math.random() * 6; o.renderOrder = 3; } else o.material = get(n); });
    await texturesReady(); return { L, words, root: set.scene, nodes, own, cast, fresh: make, clone: n => SK.clone(cast[n]) };
  }
  // let go of a place nobody is in: the set, the people, and all that was hung up in it. (whatever the next place has too, a face or a tin of paint, is on the shelf
  // here, and goes back onto the card by itself the first time it is wanted. an evening is long and a phone is small)
  free(A, root = A.root) { const T = new Set(), F = new Set(); root.traverse(o => { if (o.geometry) F.add(o.geometry); if (o.skeleton) F.add(o.skeleton); for (const m of [o.material].flat()) if (m) { F.add(m); if (m.map) T.add(m.map); for (const k in m.uniforms || {}) if (m.uniforms[k].value?.isTexture) T.add(m.uniforms[k].value); } }); for (const n in A.own) T.add(A.own[n]); for (const q of [...F, ...T]) q.dispose(); }
}
export function dressPuppet(root, gain, tint, solid) { const probe = { solid, amb: { value: new THREE.Color(.4, .35, .4) }, sun: { value: 1 }, tint: { value: new THREE.Color(1, 1, 1) } }; if (tint) probe.tint.value.set(tint); root.traverse(o => { if (!o.isMesh) return; const n = bare(o.material.name); if (n === 'lamp') { o.material = setMaterial('lamp', 1, 1); return; } o.material = puppetMaterial(n, gain[n] || 1, probe); o.frustumCulled = false; o.layers.enable(1); }); root.userData.probe = probe; return probe; }
// read the baked ground light under somebody's feet, so they belong to the place they stand in
export class Probe { constructor(L, im) { this.L = L; const c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0, 256, 256); this.d = x.getImageData(0, 0, 256, 256).data; }
  at(x, z) { const B = this.L.bounds, u = Math.min(255, Math.max(0, (x - B[0]) / (B[1] - B[0]) * 255)) | 0, v = Math.min(255, Math.max(0, (B[3] + z) / (B[3] - B[2]) * 255)) | 0, i = (v * 256 + u) * 4, f = c => { c /= 255; return (c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4) * this.L.scale; }; return [f(this.d[i]), f(this.d[i + 1]), f(this.d[i + 2])]; }
  sample(x, z) { let r = 0, g = 0, b = 0; for (const [a, c] of [[0, 0], [.3, 0], [-.3, 0], [0, .3], [0, -.3]]) { const q = this.at(x + a, z + c); r += q[0]; g += q[1]; b += q[2]; } r /= 5; g /= 5; b /= 5; if (this.L.lit) { const k = this.L.lit; return { s: 0, r: Math.max(k[0], r), g: Math.max(k[1], g), b: Math.max(k[2], b) }; } const s = Math.min(1, Math.max(0, (r - b * .95) / .46)); return { s, r: Math.max(.17, r - .70 * s), g: Math.max(.17, g - .48 * s), b: Math.max(.21, b - .27 * s) }; }
  apply(probe, x, z, k = 1, dy = 0) { const q = dy > .5 && !this.L.lit ? { s: .85, r: .36, g: .29, b: .27 } : this.sample(x, z), lo = this.L.lit || [.30, .25, .25]; probe.sun.value += (q.s - probe.sun.value) * k; const a = probe.amb.value; a.r += (Math.max(q.r, lo[0]) - a.r) * k; a.g += (Math.max(q.g, lo[1]) - a.g) * k; a.b += (Math.max(q.b, lo[2]) - a.b) * k; } }
