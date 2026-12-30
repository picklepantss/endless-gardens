// What a place is. Its set, its people, what can be knocked on, what can be done there. The engine (game.js) asks; the place answers.
// Everything here has a sensible default, so a place only says what is particular to it.
import * as THREE from 'three';
import { cull, resting, shade } from './fuse.js'; import { World } from './collide.js'; import { Walls } from './walls.js'; import { buildSky, evening } from './look.js'; import { Probe, dressPuppet } from './assets.js'; import { Actor, idleJob } from './actor.js'; import { Windows } from './windows.js'; import { Wild } from './wild.js'; import { wrap } from './camera.js'; import { Spring } from './puppetry.js'; import { FRIENDS } from './friends.js';
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), ease = (a, b, x) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); }, pick = a => a[Math.random() * a.length | 0];
export class Area {
  constructor(G, A, def) {
    Object.assign(this, { G, A, def, id: def.id, L: A.L, N: A.nodes, words: A.words }); this.root = new THREE.Group(); this.root.add(A.root); this.w = new World(A.L); this.look = evening(def.look); this.sky = this.look.sky && buildSky(this.look.sky);
    this.probe = new Probe(A.L, A.own.ground_light.image); this.mask = A.own.ground_mask && this.reader(A.own.ground_mask); this.crew = {}; this.targets = []; this.actions = []; this.bg = []; this.glow = {}; this.windows = new Windows(A, this.root, G); for (const w of this.windows.list) { const s = w.w * .62, x = w.p[0] + w.N.x * .24, z = w.p[2] + w.N.z * .24; this.w.veil(x - w.N.z * s, z + w.N.x * s, x + w.N.z * s, z - w.N.x * s, w.p[1] - w.h * .78, w.p[1] + w.h * .72, .24); } this.wild = new Wild(A, this.root, G, this.look.sun); this.marks = A.L.marks || {}; this.t = 0; this.swings = {}; for (const k in A.L.doors || {}) this.swings[k] = { o: A.nodes[k], to: 0, max: 1.75, s: new Spring(16, 5.2) }; this.insides(); this.w.walls = new Walls(A.root, A.L.bounds);
  }
  // a house that is only a front still has an inside, and nobody has lit it: without one the evening shows through wherever two boards don't quite meet.
  // and a garden wall is brick all the way through. (tools/squeeze.mjs has been round to see which houses are empty)
  insides() { for (const wall of [0, 1]) { const P = [], U = [], I = []; for (const [x, z, hw, hd, a, y0, y1, w = 0] of this.L.hollow || []) { if (w !== wall) continue; const ca = Math.cos(a), sa = Math.sin(a), C = [[-1, -1], [-1, 1], [1, 1], [1, -1]].map(([s, t]) => [x + ca * s * hw + sa * t * hd, z - sa * s * hw + ca * t * hd]), face = (...q) => { const n = P.length / 3; for (const [p, y, u, v] of q) { P.push(p[0], y, p[1]); U.push(u * .833, v * .833); } I.push(n, n + 1, n + 2, n, n + 2, n + 3); };
      C.forEach((p, k) => { const q = C[(k + 1) % 4], l = Math.hypot(p[0] - q[0], p[1] - q[1]); face([p, y0, 0, y0], [q, y0, l, y0], [q, y1, l, y1], [p, y1, 0, y1]); }); face(...C.map(p => [p, y1, p[0], p[1]])); }
    if (!I.length) continue; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(P.map((_, i) => (wall ? [.052, .044, .046] : [.010, .007, .006])[i % 3]), 3)); g.setIndex(I); const m = new THREE.Mesh(g, this.A.fresh(wall ? 'brick' : 'plaster')); m.name = 'insides'; (this.dark ||= []).push(m); this.root.add(m); } }
  // ---- things a place may answer for itself
  build() { }                                             // once, when the set arrives: people, targets, actions
  reset() { }                                             // make the set agree with G.state
  jobs() { }                                              // everybody back to work
  arrive(at) { this.G.stand(this.spot(at) || this.spot('start')); }          // walk in by one of the ways in
  leave() { }
  wake(p) { return p; }                                   // somewhere sensible to stand, given where she was
  again() { }                                             // picked up where she left off: whatever was about to happen when the book was closed
  safe() { return this.spot('start'); }                    // 'Go back to the path'
  tick() { }
  title(dt, c) { return false; }                          // the picture behind the title. true if it placed the camera
  strike(T, n) { return false; }                          // the knocker lands (1, then 2). true if that was all there was to say about it
  first(T) { return T.kind === 'mark' ? T.id : null; }    // which genuine mark, if any, a knock counts for
  woke() { } shake() { } join() { }                       // a route stirs, its other end feels it, it opens
  lines(g) { return this.speak(g.id, this.words.people?.[g.id]); }                 // what somebody has to say
  hint() { return null; }                                 // what a friend would say if she asked
  aim() { return this.words.objective; }                  // the note on the back of her hand
  get told() { const w = this.G.way; return !!w.told && w.told === w.k; }          // has she been shown? then the note can say it outright
  goal() { return null; }                                 // and where that is (way.js): one of the three below. null: nowhere in particular
  use(id, o) { const l = this.actions.filter(a => a.id === id), a = l.find(a => !a.on || a.on()) || l[0], q = a.at ? a.at() : a.p; return { do: 'act', id, a, p: V(q.x, q.y, q.z), r: a.r, tall: a.tall, ...o }; }          // something that says what it does when she is near it
  tap(m, o) { const M = this.marks[m] || m, [x, y, z] = M.p, n = M.n, k = n[1] > .5 ? .5 : .62; return { do: 'knock', id: typeof m === 'string' ? m : m.id, p: V(x, y, z), at: V(x + n[0] * k, M.y ?? Math.max(0, y - 1.2), z + n[2] * k), n, near: .42, tall: 1.5, ...o }; }          // something to knock on
  walk(x, z, y = 0, o) { return { do: 'go', p: V(x, y, z), ...o }; }          // just somewhere to be
  markCam() { return false; }
  // ---- common to all of them
  get f() { return this.G.state.flags; }
  get seen() { return this.G.state.places[this.id] ||= []; }
  reader(tex) { const im = tex.image, c = document.createElement('canvas'); c.width = c.height = 512; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0, 512, 512); const d = x.getImageData(0, 0, 512, 512).data, B = this.L.bounds; return (wx, wz) => { const u = Math.min(511, Math.max(0, (wx - B[0]) / (B[1] - B[0]) * 511)) | 0, v = Math.min(511, Math.max(0, (B[3] + wz) / (B[3] - B[2]) * 511)) | 0; return d[(v * 512 + u) * 4] / 255; }; }
  paved(x, z) { return this.mask ? this.mask(x, z) > .5 : true; }
  floorAt(x, z) { return this.paved(x, z) ? 'paving' : 'lawn'; }
  person(id, src, o = {}, tint) { const root = this.A.clone(src), pr = dressPuppet(root, this.G.gain, tint); this.root.add(root); const g = new (o.as || Actor)(root, id, this.w, o); g.probe = pr; this.crew[id] = cull(g); g.shade = shade(root); if (!o.mute) this.actions.push({ id: 'hello_' + id, g, label: 'Say hello', at: () => g.p, r: o.reach || 1.75, on: () => !g.gone && !g.busy && (this.G.busyWith !== g || !this.G.talk.busy), go: () => this.G.hello(g) }); return g; }
  // one of the four. home(id) says where they are when they aren't walking with her; nowhere, unless a place says otherwise
  friend(id) { const F = FRIENDS[id], g = this.person(id, id, { x: 0, z: 0, f: 0, tall: F.tall, r: F.r, gait: F.gait, lid: .04 }); this.friends = [...(this.friends || []), id]; return g; }
  home(id) { return this.def.home?.[id]; }
  atHome() { for (const id of this.friends || []) { const g = this.crew[id], h = this.G.state.pal !== id && this.home(id), a = this.actions.find(a => a.g === g); g.upside = 0; g.pal = g.held = false; g.show(!!h); if (!h) continue; g.home = h; g.put(h.x, h.z, h.f, h.y); g.run(h.job ? h.job(g, this.G, this) : idleJob(g, this.G, [this.G.nellHead])); a.pri = 0; a.r = 1.9; a.on = () => !g.gone && !g.busy && (this.G.busyWith !== g || !this.G.talk.busy); } }
  work(gen) { this.bg.push(gen); return gen; }            // a script that runs alongside
  // a target that turns to face whoever knocks: posts, trunks, people
  toward(c, r, y) { return { at: () => { const p = this.G.pl.p, d = Math.hypot(p.x - c[0], p.z - c[1]) || 1; return V(c[0] + (p.x - c[0]) / d * r, typeof y === 'function' ? y() : y, c[1] + (p.z - c[1]) / d * r); }, nAt: p => V(p.x - c[0], 0, p.z - c[1]).normalize() }; }
  commonTargets() { const T = this.targets, G = this.G, D = G.data.routes.marks;
    for (const id in this.marks) { const M = this.marks[id]; T.push({ kind: 'mark', id, p: V(...M.p), n: V(...M.n), r: D[id]?.reach || 1.4, m: D[id]?.material || 'stone', pri: .5, wide: 0, stand: .36, on: () => this.markOn(id) }); }
    for (const w of this.windows.list) T.push({ kind: 'window', w, m: 'wood', p: V(w.p[0] + w.N.x * .06, Math.min(w.p[1], 1.5), w.p[2] + w.N.z * .06), n: w.N, r: 1.5, pri: .1 });
    for (const k in this.crew) T.push(...this.crewTarget(this.crew[k])); }
  faced(g) { const p = this.G.pl.p, f = this.G.pl.forward(), dx = g.p.x - p.x, dz = g.p.z - p.z; return dx * f.x + dz * f.z > .72 * Math.hypot(dx, dz); }          // a friend at her elbow is only knocked on if that is where she is looking
  crewTarget(g) { const G = this.G; return [{ kind: 'crew', g, m: 'cloth', r: .95, get pri() { return g.pal ? -.75 : -.12; }, follow: 1, on: () => !g.gone && !(g.pal && !this.faced(g)), at: () => { const p = G.pl.p, d = Math.hypot(p.x - g.p.x, p.z - g.p.z) || 1; return V(g.p.x + (p.x - g.p.x) / d * .2, g.p.y + g.rest.chest.y * g.s + .30, g.p.z + (p.z - g.p.z) / d * .2); }, nAt: p => V(p.x - g.p.x, 0, p.z - g.p.z).normalize() }]; }
  markOn() { return true; }
  // a named spot: one of the place's ways in, or one the set was built with
  spot(n) { const e = this.def.at?.[n]; if (e) return e; const q = this.L.at?.[n]; return q && { x: q.p[0], y: q.p[1], z: q.p[2], f: q.f }; }
  // does something hold? 'tram !met:pell clue:receipt route:bell used:bell pal:pell seen:borough back:palace in:yard' (in: whatever part of the place this.region says she is in)
  is(c) { if (!c) return true; const s = this.G.state, R = this.G.routes; return c.split(' ').every(w => { const no = w[0] === '!', [k, v] = (no ? w.slice(1) : w).split(':'), r = v === undefined ? s.flags[k] : k === 'met' ? s.flags.met?.[v] : k === 'clue' ? s.clues.includes(v) : k === 'route' ? R.joined(v) : k === 'heard' ? R.state(v) !== 'dormant' : k === 'used' ? R.used(v) : k === 'pal' ? s.pal === v : k === 'seen' ? s.seen.includes(v) : k === 'back' ? s.back[v] : k === 'been' ? this.seen.includes(v) : k === 'in' ? this.region === v : false; return no ? !r : !!r; }); }
  // conversation kept as data: [{ if, say: [[line, …], …], set }], the first one that holds. or simply [[line, …], …]
  speak(key, list) { if (!list) return null; if (!list[0]?.say) return this.G.talk.next(this.id + '.' + key, list); const i = list.findIndex(q => this.is(q.if)); if (i < 0) return null; const q = list[i], l = [...this.G.talk.next(`${this.id}.${key}.${q.k ?? i}`, q.say)]; l.set = q.set; return l; }
  // something worth looking at. what is said about it is in words.things
  thing(key, p, o = {}) { p = p.isVector3 ? p : V(...p); const G = this.G, a = { id: key, label: o.label || 'Look', p, r: o.r || 1.45, pri: o.pri ?? -.15, wide: o.wide, tall: o.tall, on: () => (!o.on || o.on()) && !(G.talk.busy && this.lastThing === key), go: () => { this.lastThing = key; if (o.look !== false) G.glance(p, 3.4); if (o.go) return o.go(); const l = this.speak('t_' + key, this.words.things?.[key]); if (l) G.talk.say(l, { done: () => { if (l.set) G.state.flags[l.set] = 1; o.then?.(); } }); } }; this.actions.push(a); return a; }
  // ---- doors. a place says swing('home') and the rest is springs. bar() makes one solid for as long as it is shut
  swing(name, to = 1, o = {}) { const q = this.swings[name]; if (!q) return; if (o.max) q.max = o.max; if (o.now) { q.s.x = to; q.s.v = 0; } else if (q.to !== to && o.snd !== false) this.G.snd.play(o.snd || 'door.wood', { x: this.L.doors[name].p[0], z: this.L.doors[name].p[2] }); q.to = to; }
  bar(name, m = 'wood') { const d = this.L.doors[name], q = this.swings[name]; q.col = this.w.add({ t: 'b', x: d.p[0] + d.d[0] * d.w / 2, z: d.p[2] + d.d[2] * d.w / 2, hw: d.w / 2, hd: .05, a: Math.atan2(-d.d[2], d.d[0]), z0: d.p[1] - .1, z1: d.p[1] + 2.1, m, id: 'door_' + name }); return q.col; }
  // every door and every shutter is another trip for whoever has to draw it. while they keep still they go as one
  sewDoors() { const R = this.A.root, L = [...Object.values(this.swings).map(q => q.o), ...this.windows.list.flatMap(w => [w.L, w.R])], sets = [L, (this.quiet || []).map(n => this.N[n])].map(l => [...new Set(l)].filter(o => o && o.parent === R)).filter(l => l.length > 3).map(l => resting(l, R)); this.doors_ = sets.length ? dt => { for (const f of sets) f(dt); } : null; }
  doorTick(dt) { for (const k in this.swings) { const q = this.swings[k]; if (!q.o) continue; const x = q.s.step(q.to, dt); q.o.rotation.y = x * q.max; if (q.col) q.col.on = q.to < .5 || x < .45; } }
  // ---- the map, unless the place would rather draw its own
  draw(B) { B.walls(c => c.z1 - c.z0 > 1.7 && c.z0 < 1.5 && c.id !== 'end' && !c.crew); }
  notes(B) { const P = this.def.places || {}, W = this.words.places || {}; for (const k in P) if (W[k] && B.been(k)) B.label(W[k], P[k][0] + (P[k][3] || 0), P[k][1] + (P[k][4] || 0), 42); }
  showMarks() { const s = this.G.state; for (const m in this.marks) { const r = this.N[m + '_rim'], o = this.N[m + '_oval']; if (r) { r.visible = s.marks.includes(m); r.scale.setScalar(1); } if (o) o.visible = true; } this.rimT = null; }
  // the oval rims: how bright, and the moment one appears
  rims(dt) { const N = this.N; for (const m in this.glow) { this.glow[m] = Math.max(0, this.glow[m] - dt * .45); N[m + '_rim']?.traverse(o => { if (o.isMesh) { if (!o.userData.own) { o.material = this.A.fresh(o.material.name); o.userData.own = 1; } o.material.uniforms.uFlash.value = this.glow[m] * 1.1 + (this.G.S.contrast ? .3 : .10); } }); }
    if (this.rimT) { const q = this.rimT; q.t += dt * 2.1; const e = Math.min(1, q.t), s = 1 + Math.sin(e * Math.PI) * .25; N[q.id + '_rim'].scale.setScalar(e < .3 ? e / .3 * s : s); if (q.t >= 1) { N[q.id + '_rim'].scale.setScalar(1); this.rimT = null; } } }
  settle() { const G = this.G; for (const k in this.crew) { const g = this.crew[k]; g.stare = null; g.freeze = 0; g.startle = 0; g.hushed = false; g.co_locked = false; g.busy = false; g.rest_(); g.taskLook = null; g.put(g.home.x, g.home.z, g.home.f, g.high); } for (const a of this.actions) if (a.g) a.label = G.state.flags.met?.[a.g.id] ? 'Talk' : 'Say hello'; for (const w of this.windows.list) { w.to = 0; w.lines = null; w.up = 0; w.sp.x = 0; } this.bg.length = 0; }
  frame(dt) { const G = this.G; this.t += dt; for (let i = 0; i < this.bg.length; i++) if (this.bg[i].next(dt).done) this.bg.splice(i--, 1); for (const k in this.crew) { const g = this.crew[k]; g.update(dt, G); if (!g.gone) this.probe.apply(g.probe, g.p.x, g.p.z, .2); } this.windows.update(dt); this.wild.update(dt); this.doorTick(dt); this.tick(dt); this.rims(dt); this.doors_?.(dt); }
  free() { this.A && this.G.assets.free(this.A, this.root); this.sky?.free(); this.G.r.renderLists.dispose(); }
}
export { wrap };
