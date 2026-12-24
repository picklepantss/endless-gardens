// Shared hands-inside-the-puppet tools: springs, two-bone reaches, eyes that move before heads.
import * as THREE from 'three';
import { damp, wrap } from './camera.js';
const V = () => new THREE.Vector3(), Q = () => new THREE.Quaternion();
const t1 = V(), t2 = V(), t3 = V(), t4 = V(), q1 = Q(), q2 = Q(), m1 = new THREE.Matrix4();
export class Spring { constructor(k = 90, d = 9) { this.k = k; this.d = d; this.x = 0; this.v = 0; } step(to, dt, push = 0) { const n = Math.min(4, Math.ceil(dt / .012)), h = dt / n; for (let i = 0; i < n; i++) { this.v += ((to - this.x) * this.k - this.v * this.d + push) * h; this.x += this.v * h; } return this.x; } }
export class Rig {
  constructor(root) { this.root = root; this.b = {}; this.rest = {}; root.traverse(o => { if (o.isBone) { this.b[o.name] = o; this.rest[o.name] = o.position.clone(); } }); this.lookT = V(); this.eyeY = 0; this.eyeP = 0; this.headY = 0; this.headP = 0; this.blinkT = 1 + Math.random() * 3; this.blink = 0; this.lidBase = 0; this.wide = 0; this.saccade = 0; this.sx = 0; this.sy = 0; }
  // aim upper+lower so the end lands on a world point. pole is a direction (world) the elbow prefers
  reach(up, lo, end, target, pole, w = 1) { if (w <= 0) return; const U = this.b[up], L = this.b[lo], E = this.b[end]; U.parent.updateWorldMatrix(true, false); const P = U.parent; m1.copy(P.matrixWorld).invert(); const tgt = t1.copy(target).applyMatrix4(m1).sub(U.position), pl = t2.copy(pole).transformDirection(m1);
    const rU = this.rest[lo], rL = this.rest[end], a = rU.length(), b = rL.length(); let d = tgt.length(); const D = Math.min(Math.max(d, Math.abs(a - b) + .005), a + b - .002); const dir = tgt.divideScalar(d || 1); const ca = (a * a + D * D - b * b) / (2 * a * D), sa = Math.sqrt(Math.max(0, 1 - ca * ca)); const side = pl.addScaledVector(dir, -pl.dot(dir)).normalize();
    const uDir = t3.copy(dir).multiplyScalar(ca).addScaledVector(side, sa), elbow = t4.copy(uDir).multiplyScalar(a); q1.setFromUnitVectors(_n(rU), uDir); U.quaternion.slerp(q1, w); const lDir = dir.multiplyScalar(D).sub(elbow).normalize(); q2.copy(q1).invert(); lDir.applyQuaternion(q2); q1.setFromUnitVectors(_n(rL), lDir); L.quaternion.slerp(q1, w); }
  // eyes lead, the head follows once it has thought about it
  gaze(dt, target, o = {}) { const H = this.b.head, par = H.parent; par.updateWorldMatrix(true, false); let ty = 0, tp = 0; if (target) { const p = t1.copy(target).applyMatrix4(m1.copy(par.matrixWorld).invert()).sub(H.position); p.y -= o.eyeH ?? .15; ty = Math.atan2(p.x, p.z); tp = -Math.atan2(p.y, Math.hypot(p.x, p.z)); }
    const my = o.maxY ?? 1.15, lim = Math.max(-my, Math.min(my, ty)), behind = Math.abs(ty) > 2.1; const gy = behind ? 0 : lim, gp = behind ? 0 : Math.max(-.55, Math.min(.6, tp)); this.saccade -= dt; if (this.saccade < 0) { this.saccade = .5 + Math.random() * 2.2; this.sx = (Math.random() - .5) * .10; this.sy = (Math.random() - .5) * .06; }
    const lag = o.lag ?? 3.2, diff = Math.abs(gy - this.headY) + Math.abs(gp - this.headP); this.mull = diff > .16 ? (this.mull || 0) + dt : 0; const k = this.mull > (o.think ?? .22) || diff < .16 ? lag : .35; this.headY = damp(this.headY, gy * (o.head ?? .82), k, dt); this.headP = damp(this.headP, gp * .75, k, dt);
    const ey = Math.max(-.62, Math.min(.62, gy - this.headY + this.sx)), ep = Math.max(-.42, Math.min(.42, gp - this.headP + this.sy)); this.eyeY = damp(this.eyeY, ey, 24, dt); this.eyeP = damp(this.eyeP, ep, 24, dt); if (o.own) return; for (const n of ['eyeL', 'eyeR']) if (this.b[n]) { this.b[n].rotation.set(this.eyeP, this.eyeY, 0); }
    this.blinkT -= dt; if (this.blinkT < 0) { this.blinkT = 1.8 + Math.random() * 3.6; this.blink = 1; if (Math.random() < .18) this.blinkT = .22; } this.blink = Math.max(0, this.blink - dt * 6.5); const bl = Math.sin(Math.min(1, this.blink) * Math.PI); const rot = this.lidBase - this.wide * .55 + this.eyeP * .7 + bl * (o.lidRange ?? 1.35) * (1 - Math.max(0, this.lidBase) * .5); for (const n of ['lidL', 'lidR']) if (this.b[n]) this.b[n].rotation.x = Math.min(o.lidMax ?? 1.5, rot); }
}
const _c = V(); function _n(v) { return _c.copy(v).normalize(); }
export { damp, wrap };
