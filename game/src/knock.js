// Fitting the knocker to something and finding out what it is.
// Aiming picks a target; the swing is an animation; what happens is decided on the first strike, so nothing is lost by walking off early.
import * as THREE from 'three';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), S = (a, b, x) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); };
const Z = V(0, 0, 1), m4 = new THREE.Matrix4();
export const STRIKE = .30, SECOND = .50, FREE = .62, END = 1.35;
export class Knocker {
  constructor(G) { this.G = G; this.t = -1; this.cur = null; this.k = G.nell.k; this.q0 = new THREE.Quaternion(); this.q1 = new THREE.Quaternion(); this.p0 = V(); this.count = 0; }
  get busy() { return this.t >= 0; }
  // (the one her note means, once she's standing at it, she needn't be facing exactly)
  // special things first, if she's facing them; then whatever wall there is; then the ground, which is always there
  aim() { const G = this.G, p = G.pl.p, f = G.pl.forward(), W = G.way, w = W?.reach ? W.g.p : null; let best = null, bs = -1;
    for (const t of G.targets) { if (t.on && !t.on()) continue; const q = t.at ? t.at() : t.p, dx = q.x - p.x, dz = q.z - p.z, d = Math.hypot(dx, dz); if (d > (t.r || 1.3) || Math.abs(q.y - p.y - .9) > 1.35) continue; const dot = d < .3 ? 1 : (dx * f.x + dz * f.z) / d, meant = w && Math.hypot(w.x - q.x, w.z - q.z) < .25 && Math.abs(w.y - q.y) < .4; if (dot < (meant ? W.due ? -1 : -.35 : t.wide ? -.2 : .28)) continue; const s = dot * 1.2 - d * .55 + (t.pri || 0) + (meant ? W.due ? 3 : 1 : 0); if (s > bs) { bs = s; best = { ...t, p: q.clone(), n: (t.nAt ? t.nAt(p) : t.n).clone() }; } }
    if (best) return best;
    let hit = null; for (const y of [.98, .52, .25]) { const h = G.w.ray({ x: p.x, y: p.y + y, z: p.z }, f, 1.05, 0, c => c.on === false); if (h && !h.inside && (!hit || h.t < hit.t - .15)) hit = h; }
    if (hit) { const c = hit.c; if (c.z1 < p.y + .8 && c.z1 > p.y + .2) { return { kind: 'surface', m: c.m, id: c.id, c, p: V(hit.x + f.x * .12, c.z1 + .005, hit.z + f.z * .12), n: V(0, 1, 0) }; } return { kind: 'surface', m: c.m, id: c.id, c, p: V(hit.x, hit.y, hit.z), n: V(hit.nx, 0, hit.nz) }; }
    const g = V(p.x + f.x * .52, 0, p.z + f.z * .52); for (const [px, pz, a, b, y = .07] of G.w.ponds) if (Math.hypot((g.x + f.x * .3 - px) / a, (g.z + f.z * .3 - pz) / b) < 1) { g.x += f.x * .25; g.z += f.z * .25; g.y = y; return { kind: 'surface', m: 'water', id: 'pond', p: g, n: V(0, 1, 0) }; }
    g.y = G.w.floor(g.x, g.z, p.y, .3); const on = G.w.under; return { kind: 'surface', m: on ? on.m : G.area.floorAt(g.x, g.z), id: 'ground', p: g, n: V(0, 1, 0) }; }
  start() { const G = this.G; if (this.busy && this.t < SECOND + .04) { this.again = true; return false; } if (!this.k || !G.armed || (G.pl.mode !== 'free' && !this.busy)) return false; const T = this.aim(); if (this.busy) this.release(true); this.cur = T; this.t = 0; this.hit = 0; this.again = false; this.count++;
    const pl = G.pl, dx = T.p.x - pl.p.x, dz = T.p.z - pl.p.z, d = Math.hypot(dx, dz) || 1; this.face = Math.atan2(dx, dz); const st = T.stand ?? (T.n.y > .5 ? .44 : .36); this.a = pl.p.clone(); this.b = V(T.p.x - dx / d * st, pl.p.y, T.p.z - dz / d * st); if (T.n.y < .5) { const k = T.n; this.face = Math.atan2(-k.x * .7 + dx / d * .3, -k.z * .7 + dz / d * .3); } const q = this.b.clone(); if (T.n.y < .5 || T.m === 'water') G.w.resolve(q, .24); else G.w.resolve(q, .16); this.b.x = q.x; this.b.z = q.z; if (this.b.distanceTo(this.a) > .8) this.b.copy(this.a);
    pl.mode = 'hold'; if (T.kind === 'mark') { if (!G.area.markCam(T)) { G.cam.look(T.p.clone().add(V(0, .12, 0)), .9, T.n.y > .5 ? 2.3 : 2.75, T.n.y > .5 ? .7 : 1.12); G.cam.focus.yo = .05; } G.focusT = 2.4; } const k = this.k; k.updateWorldMatrix(true, false); k.getWorldPosition(this.p0); k.getWorldQuaternion(this.q0); G.scene.add(k); G.nell.gripped = true; const n = T.n, up = n.y > .5 ? V(-Math.sin(this.face), 0, -Math.cos(this.face)).negate() : V(0, 1, 0); const x = V().crossVectors(up, n).normalize(); const y = V().crossVectors(n, x); m4.makeBasis(x, y, n); this.q1.setFromRotationMatrix(m4); return true; }
  release(quick) { const G = this.G, n = G.nell; this.t = -1; n.gripped = false; n.b.hang.add(this.k); this.k.position.set(0, -.085, 0); this.k.rotation.set(0, -Math.PI / 2, 0); if (!quick) { n.hand.R.w = 0; } n.look = null; G.pl.st.crouch = 0; G.pl.st.tilt = 0; if (G.pl.mode === 'hold') G.pl.mode = 'free'; }
  cancel() { if (this.busy) this.release(); }
  update(dt, wantsMove) { if (!this.busy) return; const G = this.G, T = this.cur, n = G.nell, pl = G.pl, was = this.t; this.t += dt; const t = this.t; const a = S(0, .20, t), out = S(END - .30, END, t); if (T.at && T.follow) T.p.copy(T.at());
    pl.turnTo(this.face, dt, 16); const m = S(0, .22, t); if (t < .24) { pl.p.x = this.a.x + (this.b.x - this.a.x) * m; pl.p.z = this.a.z + (this.b.z - this.a.z) * m; }
    const low = Math.min(1.15, Math.max(0, (.92 - (T.p.y - pl.p.y)) * 1.45)); pl.st.crouch = low * (a - out); pl.st.tilt = S(SECOND + .05, SECOND + .3, t) * (1 - out) * .30; n.look = T.p;
    // ring: lift, strike, lift, strike, settle
    const lift = x => -1.15 * Math.max(0, Math.sin(Math.min(1, Math.max(0, x)) * Math.PI)); n.kSwing = t < STRIKE ? lift((t - .10) / (STRIKE - .10)) : t < SECOND ? lift((t - STRIKE) / (SECOND - STRIKE)) * .8 : -.12 * Math.exp(-(t - SECOND) * 9) * Math.abs(Math.sin((t - SECOND) * 30));
    n.b.hang.updateWorldMatrix(true, false); const home = V(0, -.085, 0).applyMatrix4(n.b.hang.matrixWorld), k = this.k; k.position.lerpVectors(this.p0, T.p, a).addScaledVector(T.n, .012 + Math.sin(a * Math.PI) * .05); k.quaternion.slerpQuaternions(this.q0, this.q1, a); if (out > 0) { k.position.lerp(home, out); k.quaternion.slerp(this.q0, out); }
    const h = n.hand.R; h.p.copy(k.position).addScaledVector(T.n, .035); h.p.y += T.n.y > .5 ? .02 : .055; h.w = S(0, .14, t) * (1 - S(END - .12, END, t)); h.rx = undefined;
    if (was < STRIKE && t >= STRIKE) { this.hit = 1; G.strike(T, 1); } if (was < SECOND && t >= SECOND) { this.hit = 2; G.strike(T, 2); }
    if (this.again && t > SECOND + .06) { this.again = false; this.start(); return; } if (t >= END || (t > FREE && wantsMove)) this.release(); }
}
