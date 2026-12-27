import * as THREE from 'three';
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
// A free camera that minds the hedges, and leans in over a shoulder when something deserves it.
export class Cam {
  constructor(c, world, S) { this.c = c; this.w = world; this.S = S; this.yaw = 0; this.pitch = .13; this.dist = 3.7; this.want = 3.7; this.cur = 3.7; this.pivot = new THREE.Vector3(); this.side = .28; this.focus = null; this.fk = 0; this.nudge = 0; this.shake = 0; this.sh = 0; this.o = new THREE.Vector3(); this.d = new THREE.Vector3(); this.low = 0; }
  snap(p, yaw) { this.yaw = yaw; this.pitch = .13; this.pivot.copy(p); this.pivot.y += 1.22; this.cur = this.want; this.focus = null; this.fk = 0; }
  look(p, k = 1, dist = 2.1, side = .52) { this.focus = { p: p.clone(), k, dist, side }; }
  free() { this.focus = null; }
  hint(yaw) { if (!this.S.reduced) this.nudge = Math.max(-.34, Math.min(.34, wrap(yaw - this.yaw))); }     // a glance, never a grab
  update(dt, now, p, face, speed, input, live) { const S = this.S, sens = .0024 * S.sens; if (live) { const lx = input.look.x * sens, ly = input.look.y * sens * (S.invert ? -1 : 1); this.yaw -= lx; this.pitch = Math.max(-.42, Math.min(1.05, this.pitch + ly)); if (lx || ly) this.nudge = 0; this.want = Math.max(this.lens?.min || 2.1, Math.min(this.lens?.max || 5.6, this.want + input.wheel * .002)); }
    if (this.nudge) { const s = this.nudge * Math.min(1, dt * 2.4); this.yaw += s; this.nudge -= s; if (Math.abs(this.nudge) < .003) this.nudge = 0; }
    if (live && S.follow && now - input.lastLook > 1.6 && speed > .6) { const d = wrap(face + Math.PI - this.yaw), a = Math.abs(d); if (a < 2.5) this.yaw += d * Math.min(1, dt * .75 * Math.min(1, speed / 3)); this.pitch = damp(this.pitch, .13, .5, dt); }
    const f = this.focus; this.fk = damp(this.fk, f ? f.k : 0, S.reduced ? 9 : 3.4, dt); const k = this.fk; this.low = damp(this.low, p.low || 0, 5, dt);
    const tx = p.x, ty = p.y + 1.22 - this.low * .72, tz = p.z; this.pivot.x = damp(this.pivot.x, tx, 13, dt); this.pivot.z = damp(this.pivot.z, tz, 13, dt); this.pivot.y = damp(this.pivot.y, ty, 7, dt);
    let yaw = this.yaw, pitch = this.pitch, dist = this.want, side = this.side; if (f) { this._f = f; } if (this._f && k > .002) { const q = this._f, dx = q.p.x - p.x, dz = q.p.z - p.z, fy = Math.atan2(-dx, -dz) + (q.yo ?? .30); yaw = this.yaw + wrap(fy - this.yaw) * k; const dy = q.p.y - this.pivot.y, fp = -Math.atan2(dy, Math.max(.6, Math.hypot(dx, dz) + q.dist)) * .9 + .06; pitch += (fp - pitch) * k; dist += (q.dist - dist) * k; side += (q.side - side) * k; if (f && k > .9 && live === false) { this.yaw = yaw; this.pitch = pitch; } }
    const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), o = this.o.copy(this.pivot);
    const rx = cy, rz = -sy; let sideOk = side; const h0 = this.w.ray(o, this.d.set(rx * Math.sign(side), 0, rz * Math.sign(side)), Math.abs(side) + .2, 0); if (h0) sideOk = Math.sign(side) * Math.max(0, h0.t - .2); this._s = damp(this._s ?? side, sideOk, 8, dt); o.x += rx * this._s; o.z += rz * this._s;
    this.d.set(sy * cp, sp, cy * cp); const low = c => c.air?.() || (c.z1 - c.z0 < 2.3 && c.z1 < p.y + .8); let hit = this.w.ray(o, this.d, dist + .1, .20, low);
    if (hit?.inside && !this.w.ray(o, this.d, .32, 0, low)) { const q = this.q ||= new THREE.Vector3(); q.copy(o).addScaledVector(this.d, .32); const h = this.w.ray(q, this.d, dist - .22, .20, low); if (!h?.inside) { hit = h; if (h) h.t += .32; } }      // brushing a wall that we are leaving is not hitting it
     let D = hit ? Math.max(.35, hit.t - .04) : dist; const g = this.w.ground(o.x + this.d.x * D, o.z + this.d.z * D) + .28; if (this.d.y < 0 && o.y + this.d.y * D < g) D = Math.min(D, Math.max(.5, (g - o.y) / this.d.y));
    if (this.w.banks) for (let i = 1, c0 = 1, q0 = 0; i <= 9; i++) { const q = D * i / 9, c1 = o.y + this.d.y * q - this.w.ground(o.x + this.d.x * q, o.z + this.d.z * q) - .22; if (c1 < 0) { D = Math.max(.6, q0 + (q - q0) * c0 / (c0 - c1)); break; } c0 = c1; q0 = q; }          // where there are hills (world.banks): a bank behind her is as good as a wall
    this.cur = D < this.cur ? damp(this.cur, D, 22, dt) : damp(this.cur, D, 3.2, dt); if (hit && this.cur > D + .02) this.cur = D; this.clear = !hit;
    this.sh = Math.max(0, this.sh - dt * 3.2); const j = S.reduced ? 0 : this.sh * this.sh * .035; this.c.position.set(o.x + this.d.x * this.cur + Math.sin(now * 61) * j, o.y + this.d.y * this.cur + Math.sin(now * 73) * j, o.z + this.d.z * this.cur); this.squeeze(this.c.position); this.c.rotation.set(0, 0, 0); this.c.rotation.order = 'YXZ'; this.c.rotation.y = yaw; this.c.rotation.x = -pitch; this.c.updateMatrixWorld(); }
  // thin things (lamp posts, trunks) can be nearer than the closest the camera may come. step round them
  squeeze(c) { for (const q of this.w.list) { if (!q.on || q.t !== 'c' || q.r > .45 || q.crew || c.y > q.z1 + .1 || c.y < q.z0) continue; const dx = c.x - q.x, dz = c.z - q.z, d = Math.hypot(dx, dz), m = q.r + .14; if (d < m) { const k = d > 1e-3 ? m / d : 0; c.x = q.x + (k ? dx * k : m); c.z = q.z + dz * k; } } }
}
export { damp, wrap };
