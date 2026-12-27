// Friends. One of them walks with her at a time; the rest are somewhere, getting on with things.
// They keep to the path she took, never stand in a doorway for long, and never say what the answer is unless they are asked.
import * as THREE from 'three';
import { damp, wrap } from './puppetry.js'; import { linenCloth } from './linen.js'; import { wear } from './bottles.js'; import { Lodger, ask } from './pocket.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), T = V();
export const FRIENDS = {
  pell: { tall: 1.80, r: .24, gap: 1.5, v: 3.1, gait: 1 },
  brindle: { tall: .78, r: .16, gap: 1.15, v: 3.3, gait: 1.35 },
  morrow: { tall: 2.45, r: .52, gap: 2.4, v: 2.9, gait: .62 }
};
export class Friends {
  constructor(G) { this.G = G; this.path = []; this.g = null; this.hold = false; this.quiet = 0; }
  get id() { return this.G.state.pal; }
  // which puppets a place needs beyond its own
  cast() { const q = []; if (this.id && FRIENDS[this.id]) q.push(this.id); if (this.G.state?.flags.thimble && !this.G.state.flags.bo_bye) q.push('thimble'); return q; }
  // somebody she knows, standing in this place already or made for it now
  make(id) { const A = this.G.area; if (A.crew[id]) return A.crew[id]; if (!A.A.cast[id]) return null; const g = A.friend(id); A.targets.push(...A.crewTarget(g)); return g; }
  // everybody arrives together
  seat() { this.g = null; this.hold = false; this.path.length = 0; if (!this.id) return; const g = this.make(this.id); if (g) this.join(g, true); }
  join(g, now) { const G = this.G, n = G.pl; this.g = g; g.pal = true; g.show(true); g.co_locked = false; g.stare = null; g.taskLook = null; g.rest_(); g.col.on = false; g.held = true; this.path.length = 0; if (now) { const q = this.beside(FRIENDS[g.id].gap * .8); g.put(q.x, q.z, n.face, q.y); g.high = undefined; } this.path.push(n.p.clone()); g.run(follow(g, G, this)); const a = G.area.actions.find(a => a.g === g); if (a) { a.label = 'Talk'; a.pri = -.75; a.r = 1.9; a.on = () => !g.gone && !g.busy && G.pl.speed < .3 && (G.pl.still > 3.5 || this.facing(g)) && (G.busyWith !== g || !G.talk.busy); } }
  // she asks, they come. whoever was with her goes home by themselves
  take(id) { const G = this.G, was = this.g; if (was && was.id !== id) this.part(was); G.state.pal = id; const g = this.make(id); if (g) this.join(g); G.checkpoint(true); return g; }
  part(g = this.g) { if (!g) return; g.pal = false; g.held = false; g.col.on = true; g.run(null); if (this.g === g) { this.g = null; this.G.state.pal = null; } }
  facing(g) { const p = this.G.pl.p, d = Math.atan2(g.p.x - p.x, g.p.z - p.z); return Math.abs(wrap(d - this.G.pl.face)) < 1.0; }
  // a bit of floor next to her that nobody is using
  beside(d) { const G = this.G, p = G.pl.p, w = G.w; for (const a of [2.5, -2.5, 2, -2, 3.1, 1.4, -1.4, .8, -.8]) { const f = G.pl.face + a; T.set(p.x + Math.sin(f) * d, p.y, p.z + Math.cos(f) * d); const q = T.clone(); w.resolve(q, .26); if (Math.hypot(q.x - T.x, q.z - T.z) < .05 && Math.abs(w.floor(q.x, q.z, p.y + .2, .5, 0) - p.y) < .5) return q; } return p.clone(); }
  seen(p) { T.copy(p).setY(p.y + .9).project(this.G.c3); return T.z < 1 && Math.abs(T.x) < 1.1 && Math.abs(T.y) < 1.2; }
  update(dt) { const G = this.G, p = G.pl.p, P = this.path; this.quiet = Math.max(0, this.quiet - dt); this.linen?.update(dt); wear(G, dt); if (!this.lodger && G.state.flags.thimble && G.area.A.cast.thimble) this.lodger = new Lodger(G, G.area.A.cast.thimble); this.lodger?.update(dt); if (!this.g) return; const l = P[P.length - 1]; if (!l || l.distanceTo(p) > .38) { P.push(p.clone()); if (P.length > 90) P.shift(); } }
  // what they have to say when she asks. the place knows best; failing that, they are themselves
  lines(g) { const A = this.G.area, W = A.words.pal?.[g.id]; return (W && A.speak('pal_' + g.id, W)) || this.G.talk.next('pal.' + g.id, this.G.data.words.pal[g.id]); }
  // Thimble can be asked too, if she has stood about long enough for him to come and see why
  get asked() { const G = this.G, T = this.lodger; return !!T && T.in && T.up > .8 && T.sleep < .4 && G.pl.mode === 'free' && G.pl.still > (this.toldAt === G.area.id ? 14 : 4) && !G.talk.busy; }
  chat() { const G = this.G, A = G.area, W = A.words.pal?.thimble, i = W ? W.findIndex(q => A.is(q.if)) : -1, l = i >= 0 && (G.talk.n[`${A.id}.pal_thimble.${W[i].k ?? i}`] || 0) < W[i].say.length ? A.speak('pal_thimble', W) : G.talk.next('pal.thimble', G.data.words.pal.thimble);          // about here first, and then about pockets
    this.toldAt = A.id; G.co = ask(G, l); }
  // and what they remark on, once, when she first gets somewhere
  remark(k) { const G = this.G, A = G.area, f = G.state.flags, seen = f.said ||= {}; for (const id of [this.id, f.thimble && 'thimble']) { const l = id && A.words.remarks?.[id]?.[k], key = A.id + '.' + k + '.' + id; if (!l || seen[key]) continue; seen[key] = 1; G.after(.7, () => { if (!G.co && !G.talk.busy) G.talk.say(l, { soft: 1, at: this.g || undefined }); }); return; } }
}
// where she has walked, a couple of steps later
// a place beside her, on the side where there is room and where they are not in front of the camera. null if it is too narrow or there is a step
Friends.prototype.alongside = function (g, O, dt) { const G = this.G, n = G.pl.p, w = G.w, f = G.pl.face, c = G.cam.yaw; this.sideT = (this.sideT || 0) - dt; const spot = (s, o) => o.set(n.x + Math.cos(f) * s * (.80 + O.r) + Math.sin(f) * .15, n.y, n.z - Math.sin(f) * s * (.80 + O.r) + Math.cos(f) * .15), clear = q => { const r = q.clone(); w.resolve(r, O.r + .06); if (r.distanceTo(q) > .03) return false; const a = V(n.x, n.y + .7, n.z), d = q.clone().sub(n).setY(0), L = d.length(); if (w.ray(a, d.normalize(), L, .08)) return false; const u = w.under, y = w.floor(q.x, q.z, n.y + .5, .5, 0); w.under = u; if (Math.abs(y - n.y) > .30) return false; const b = V(g.p.x, g.p.y + .7, g.p.z), e = q.clone().sub(g.p).setY(0), M = e.length(); return M < .3 || M < 5 && !w.ray(b, e.normalize(), M, .08); };
  if (!this.side) this.side = ((g.p.x - n.x) * Math.cos(f) - (g.p.z - n.z) * Math.sin(f)) > 0 ? 1 : -1; const q = spot(this.side, this.q1 ||= V()); if (clear(q)) return q; if (this.sideT > 0) return null; const r = spot(-this.side, this.q2 ||= V()); if (clear(r)) { this.side *= -1; this.sideT = 1.2; return r; } return null; };
function* follow(g, G, F) { const O = FRIENDS[g.id], P = F.path, w = G.w; let idle = 0, bit = 6 + Math.random() * 5;
  while (true) { const dt = yield, n = G.pl.p; if (F.hold) { g.speed = damp(g.speed, 0, 8, dt); continue; }
    while (P.length > 1 && Math.hypot(P[0].x - g.p.x, P[0].z - g.p.z) < .34 && Math.abs(P[0].y - g.p.y) < .5) P.shift();
    const to = P[0] || n, near = Math.hypot(n.x - g.p.x, n.z - g.p.z); let left = Math.hypot(to.x - g.p.x, to.z - g.p.z); for (let i = 1; i < P.length; i++) left += P[i].distanceTo(P[i - 1]); left += Math.hypot(n.x - (P[P.length - 1] || n).x, n.z - (P[P.length - 1] || n).z);
    if ((left > 9 && !F.seen(g.p)) || left > 17) { const q = F.beside(O.gap); if (!F.seen(q) || left > 17) { g.put(q.x, q.z, G.pl.face, q.y); g.high = undefined; P.length = 0; P.push(n.clone()); continue; } }
    let vx = 0, vz = 0, go = 0; const by = G.pl.speed > .6 && F.alongside(g, O, dt);          // if there is room to walk next to her, that is where a friend walks
    if (by) { idle = 0; P.length = Math.min(P.length, 1); if (P[0]) P[0].copy(n); const dx = by.x - g.p.x, dz = by.z - g.p.z, d = Math.hypot(dx, dz) || 1; go = d < .10 ? 0 : Math.min(O.v * 1.65, G.pl.speed * .92 + d * 1.6 - .25); vx = dx / d; vz = dz / d; if (d < .45) { vx = Math.sin(G.pl.face); vz = Math.cos(G.pl.face); go = G.pl.speed; } }
    else if (left > O.gap + (idle > .2 ? .45 : 0)) { idle = 0; const dx = to.x - g.p.x, dz = to.z - g.p.z, d = Math.hypot(dx, dz) || 1; go = Math.min(left > 5 ? O.v * 1.6 : O.v, (left - O.gap) * 1.9 + .35); vx = dx / d; vz = dz / d; }
    else { idle += dt; if (near < .62 && G.pl.speed > .1) { const dx = g.p.x - n.x, dz = g.p.z - n.z, d = Math.hypot(dx, dz) || 1, q = V(g.p.x + dx / d * .3, g.p.y, g.p.z + dz / d * .3), r = q.clone(); w.resolve(r, .22); if (r.distanceTo(q) < .06) { go = .9; vx = dx / d; vz = dz / d; } } }
    g.speed = damp(g.speed, go, go > g.speed ? 6 : 9, dt); if (go > 0 || g.speed > .05) { if (go > 0) { const a = Math.atan2(vx, vz), q = wrap(a - g.face); g.face = wrap(g.face + Math.sign(q) * Math.min(Math.abs(q), dt * 6)); const k = Math.max(.25, Math.cos(q)); g.p.x += vx * g.speed * k * dt; g.p.z += vz * g.speed * k * dt; } }
    const y = w.under, fl = w.floor(g.p.x, g.p.z, Math.max(g.p.y, to.y) + .06, .36, 0); w.under = y; g.p.y = damp(g.p.y, fl, Math.abs(fl - g.p.y) > .3 ? 9 : 14, dt);
    if (idle > .8 && go === 0) { const a = Math.atan2(n.x - g.p.x, n.z - g.p.z), q = wrap(a - g.face); if (Math.abs(q) > 1.3 && near < 3) { g.face = wrap(g.face + Math.sign(q) * dt * 1.7); g.shuffle = 1; } if (idle > bit && !G.co && !G.talk.busy) { bit = idle + 11 + Math.random() * 9; const b = BITS[g.id](g, G, F); let t = 0; while (t < 7) { const e = yield; t += e; if (G.pl.speed > .4 || G.co || G.talk.cur?.at === g || b.next(e).done) break; } g.rest_(); g.taskLook = null; g.tilt = 0; F.linen?.put(null); idle = 1; bit = 10; } } } }
// what they do when nobody is asking them to do anything
export const BITS = {
  *pell(g, G, F) { F.linen ||= linenCloth(G); F.linen.put(g); const c = () => g.local(0, .98, .34); g.hand.L.follow = () => g.local(.17, .98, .33); g.hand.R.follow = () => g.local(-.17, .98, .33); g.hand.L.to = g.hand.R.to = 1; for (let i = 0; i < 3; i++) { g.taskLook = c(); yield* g.wait(1.1); g.taskLook = g.local(1.2 - i * 1.2, 1.7, 3); yield* g.wait(.8); } g.tilt = .5; g.taskLook = c(); yield* g.wait(1.4); },
  *brindle(g, G) { g.taskLook = g.local(0, .9, 4); yield* g.wait(.5); g.reachFor('R', g.local(-.08, .74, .10)); G.snd.play('salute', g.p); yield* g.wait(1.1); g.rest_(); g.bowTo = .3; yield* g.wait(.7); g.bowTo = 0; yield* g.wait(1); },
  *morrow(g, G) { g.tilt = .22; g.reachFor('R', g.local(-.32, 1.95, .20)); g.lidBase = .5; yield* g.wait(3.2); g.lidBase = .04; g.tilt = 0; g.reachFor('L', g.local(.16, 1.1, .5)); g.reachFor('R', g.local(-.1, 1.1, .5)); G.snd.play('bottle.cork', g.p); yield* g.wait(1.2); }
};
