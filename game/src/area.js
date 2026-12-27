// What a place is. Its set, its people, what can be knocked on, what can be done there. The engine (game.js) asks; the place answers.
// Everything here has a sensible default, so a place only says what is particular to it.
import * as THREE from 'three';
import { World } from './collide.js'; import { buildSky, evening } from './look.js'; import { Probe, dressPuppet } from './assets.js'; import { Actor } from './actor.js'; import { Windows } from './windows.js'; import { Wild } from './wild.js'; import { wrap } from './camera.js';
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), ease = (a, b, x) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); }, pick = a => a[Math.random() * a.length | 0];
export class Area {
  constructor(G, A, def) {
    Object.assign(this, { G, A, def, id: def.id, L: A.L, N: A.nodes, words: A.words }); this.root = new THREE.Group(); this.root.add(A.root); this.w = new World(A.L); this.look = evening(def.look); this.sky = this.look.sky && buildSky(this.look.sky);
    this.probe = new Probe(A.L, A.own.ground_light.image); this.mask = A.own.ground_mask && this.reader(A.own.ground_mask); this.crew = {}; this.targets = []; this.actions = []; this.bg = []; this.glow = {}; this.windows = new Windows(A, this.root, G); this.wild = new Wild(A, this.root, G, this.look.sun); this.marks = A.L.marks || {}; this.t = 0;
  }
  // ---- things a place may answer for itself
  build() { }                                             // once, when the set arrives: people, targets, actions
  reset() { }                                             // make the set agree with G.state
  jobs() { }                                              // everybody back to work
  arrive(at) { const e = this.def.at[at] || this.def.at.start; this.G.stand(e); }          // walk in by one of the ways in
  leave() { }
  wake(p) { return p; }                                   // somewhere sensible to stand, given where she was
  safe() { return this.def.at.start; }                    // 'Go back to the path'
  tick() { }
  title(dt, c) { return false; }                          // the picture behind the title. true if it placed the camera
  strike(T, n) { return false; }                          // the knocker lands (1, then 2). true if that was all there was to say about it
  first(T) { return T.kind === 'mark' ? T.id : null; }    // which genuine mark, if any, a knock counts for
  woke() { } shake() { } join() { }                       // a route stirs, its other end feels it, it opens
  lines(g) { return null; }                               // what somebody has to say
  hint() { return null; }                                 // what a friend would say if she asked
  aim() { return this.words.objective; }                  // the note on the back of her hand
  markCam() { return false; }
  // ---- common to all of them
  get f() { return this.G.state.flags; }
  get seen() { return this.G.state.places[this.id] ||= []; }
  reader(tex) { const im = tex.image, c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0, 512, 512); const d = x.getImageData(0, 0, 512, 512).data, B = this.L.bounds; return (wx, wz) => { const u = Math.min(511, Math.max(0, (wx - B[0]) / (B[1] - B[0]) * 511)) | 0, v = Math.min(511, Math.max(0, (B[3] + wz) / (B[3] - B[2]) * 511)) | 0; return d[(v * 512 + u) * 4] / 255; }; }
  paved(x, z) { return this.mask ? this.mask(x, z) > .5 : true; }
  floorAt(x, z) { return this.paved(x, z) ? 'paving' : 'lawn'; }
  person(id, src, o = {}, tint) { const root = this.A.clone(src), pr = dressPuppet(root, this.G.gain, tint); this.root.add(root); const g = new (o.as || Actor)(root, id, this.w, o); g.probe = pr; this.crew[id] = g; if (!o.mute) this.actions.push({ id: 'hello_' + id, g, label: 'Say hello', at: () => g.p, r: o.reach || 1.75, on: () => !g.gone && !g.busy && (this.G.busyWith !== g || !this.G.talk.busy), go: () => this.G.hello(g) }); return g; }
  work(gen) { this.bg.push(gen); return gen; }            // a script that runs alongside
  // a target that turns to face whoever knocks: posts, trunks, people
  toward(c, r, y) { return { at: () => { const p = this.G.pl.p, d = Math.hypot(p.x - c[0], p.z - c[1]) || 1; return V(c[0] + (p.x - c[0]) / d * r, typeof y === 'function' ? y() : y, c[1] + (p.z - c[1]) / d * r); }, nAt: p => V(p.x - c[0], 0, p.z - c[1]).normalize() }; }
  commonTargets() { const T = this.targets, G = this.G, D = G.data.routes.marks;
    for (const id in this.marks) { const M = this.marks[id]; T.push({ kind: 'mark', id, p: V(...M.p), n: V(...M.n), r: D[id]?.reach || 1.4, m: D[id]?.material || 'stone', pri: .5, wide: 0, stand: .36, on: () => this.markOn(id) }); }
    for (const w of this.windows.list) T.push({ kind: 'window', w, m: 'wood', p: V(w.p[0] + w.N.x * .06, Math.min(w.p[1], 1.5), w.p[2] + w.N.z * .06), n: w.N, r: 1.5, pri: .1 });
    for (const k in this.crew) { const g = this.crew[k]; T.push({ kind: 'crew', g, m: 'cloth', r: .95, pri: -.12, follow: 1, on: () => !g.gone, at: () => { const p = G.pl.p, d = Math.hypot(p.x - g.p.x, p.z - g.p.z) || 1; return V(g.p.x + (p.x - g.p.x) / d * .2, g.p.y + g.rest.chest.y * g.s + .30, g.p.z + (p.z - g.p.z) / d * .2); }, nAt: p => V(p.x - g.p.x, 0, p.z - g.p.z).normalize() }); } }
  markOn() { return true; }
  showMarks() { const s = this.G.state; for (const m in this.marks) { const r = this.N[m + '_rim'], o = this.N[m + '_oval']; if (r) { r.visible = s.marks.includes(m); r.scale.setScalar(1); } if (o) o.visible = true; } this.rimT = null; }
  // the oval rims: how bright, and the moment one appears
  rims(dt) { const N = this.N; for (const m in this.glow) { this.glow[m] = Math.max(0, this.glow[m] - dt * .45); N[m + '_rim']?.traverse(o => { if (o.isMesh) { if (!o.userData.own) { o.material = this.A.fresh(o.material.name); o.userData.own = 1; } o.material.uniforms.uFlash.value = this.glow[m] * 1.1 + (this.G.S.contrast ? .3 : .10); } }); }
    if (this.rimT) { const q = this.rimT; q.t += dt * 2.1; const e = Math.min(1, q.t), s = 1 + Math.sin(e * Math.PI) * .25; N[q.id + '_rim'].scale.setScalar(e < .3 ? e / .3 * s : s); if (q.t >= 1) { N[q.id + '_rim'].scale.setScalar(1); this.rimT = null; } } }
  settle() { const G = this.G; for (const k in this.crew) { const g = this.crew[k]; g.stare = null; g.freeze = 0; g.startle = 0; g.hushed = false; g.co_locked = false; g.busy = false; g.rest_(); g.taskLook = null; g.put(g.home.x, g.home.z, g.home.f, g.high); } for (const a of this.actions) if (a.g) a.label = G.state.flags.met?.[a.g.id] ? 'Talk' : 'Say hello'; for (const w of this.windows.list) { w.to = 0; w.lines = null; w.up = 0; w.sp.x = 0; } this.bg.length = 0; }
  frame(dt) { const G = this.G; this.t += dt; for (let i = 0; i < this.bg.length; i++) if (this.bg[i].next(dt).done) this.bg.splice(i--, 1); for (const k in this.crew) { const g = this.crew[k]; g.update(dt, G); if (!g.gone) this.probe.apply(g.probe, g.p.x, g.p.z, .2); } this.windows.update(dt); this.wild.update(dt); this.tick(dt); this.rims(dt); }
  free() { this.A && this.G.assets.free(this.A); this.sky?.free(); }
}
export { wrap };
