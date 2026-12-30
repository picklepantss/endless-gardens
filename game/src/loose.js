// Things left lying about that aren't fixed to anything: a ball, a tin, windfalls, somebody's wool. Nell walks into one and off it goes. They aren't for anything.
import * as THREE from 'three';
import { puppetMaterial } from './look.js';
// r: how big. m: what it's made of. hold: how soon it slows. up: how much of a knock goes upwards. bounce. snd: what it sounds like
const KIND = {
  ball: { r: .115, m: 'clay', hold: .45, up: .42, bounce: .62, snd: 'knock.cloth', v: .55 },
  tin: { r: .044, m: 'metal', hold: 1.1, up: .30, bounce: .38, snd: 'knock.metal', v: .30, tin: 1 },
  apple: { r: .046, m: 'clay', hold: 1.7, up: .18, bounce: .22, snd: 'step.lawn', v: .7 },
  wool: { r: .095, m: 'knit', hold: 1.5, up: .25, bounce: .30, snd: 'step.lawn', v: .6 } };
const LEFT = {
  street: [['ball', 16.4, 2.3], ['tin', 9.4, 1.8]], home: [['ball', 6.1, 2.4]], garden: [['apple', -2.5, 13.3], ['apple', -2.9, 11.4], ['apple', -4.6, 13.9], ['wool', 1.7, 17.2]], maze: [['wool', .9, -4.4]],
  borough: [['ball', 3.4, 5.9], ['tin', -3.3, 3.4]], valley: [['wool', 15.4, -9.2, 2.6], ['apple', 24.2, 9.6], ['apple', 26.8, 7.5]], palace: [['ball', 1.9, 13.7, -.5]] };
function shape(k, K) {
  let g; const C = [], c = new THREE.Color(), set = (...a) => { c.setRGB(...a); C.push(c.r, c.g, c.b); }; if (k === 'tin') { g = new THREE.CylinderGeometry(K.r, K.r, .108, 16, 4); g.rotateZ(Math.PI / 2); } else g = new THREE.SphereGeometry(K.r, 20, 14);
  const p = g.attributes.position, v = new THREE.Vector3(); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const y = v.y / K.r;
    if (k === 'ball') Math.abs(y) < .27 ? set(.92, .78, .55) : set(.62, .16, .10); else if (k === 'tin') Math.abs(v.x) < .04 && Math.hypot(v.y, v.z) > .02 ? set(.18, .42, .40) : set(.62, .58, .50);
    else if (k === 'wool') { const w = 1 + .035 * Math.sin(v.x * 190 + v.y * 120) * Math.sin(v.z * 170); p.setXYZ(i, v.x * w, v.y * w, v.z * w); set(.48, .20, .30); }
    else { const dip = Math.max(0, Math.abs(y) - .72) / .28; p.setXYZ(i, v.x, v.y * (1 - .42 * dip) * .92, v.z); const q = .5 + .5 * Math.sin(v.x * 60 + v.z * 25), d = 1 - dip * .75; set((.62 + .14 * q) * d, (.20 + .34 * q) * d, .10 * d); } }
  g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.computeVertexNormals(); return g; }
const AX = new THREE.Vector3(), Q = new THREE.Quaternion(), S = new THREE.Vector3();
export class Loose {
  constructor(G, area) { this.G = G; this.area = area; this.list = (LEFT[area.id] || []).map(([k, x, z, y = .3]) => { const K = KIND[k], probe = { amb: { value: new THREE.Color(.4, .35, .4) }, sun: { value: 1 } }, o = new THREE.Mesh(shape(k, K), puppetMaterial(K.m, G.gain[K.m] || 1, probe)); o.layers.enable(1); area.root.add(o);
    const q = { k, K, o, probe, home: [x, z, y], p: new THREE.Vector3(), v: new THREE.Vector3(), turn: Math.random() * 6, spin: 0, hush: 0, still: 1 }; return q; }); }
  reset() { for (const q of this.list) this.back(q); }
  // where it was left, or as near as there is room
  back(q) { const [x, z, y] = q.home, w = this.area.w; S.set(x, y, z); w.resolve(S, q.K.r); q.p.set(S.x, w.floor(S.x, S.z, y, .2, 0) + q.K.r, S.z); q.v.set(0, 0, 0); q.still = 1; this.area.probe.apply(q.probe, q.p.x, q.p.z); this.pose(q, 0); }
  pose(q, d) { const { o, K, v } = q, s = Math.hypot(v.x, v.z); o.position.copy(q.p); if (K.tin) { if (s > .05) { const a = Math.atan2(v.x, v.z), e = Math.atan2(Math.sin(a - q.turn), Math.cos(a - q.turn)), n = Math.abs(e) > Math.PI / 2 ? e - Math.sign(e) * Math.PI : e; q.turn += n * Math.min(1, d * 60); q.spin += d / K.r * (Math.abs(e) > Math.PI / 2 ? -1 : 1); } o.rotation.set(q.spin, q.turn, 0, 'YXZ'); } else if (s > 1e-3) { AX.set(v.z / s, 0, -v.x / s); o.quaternion.premultiply(Q.setFromAxisAngle(AX, d / K.r)); } }
  sound(q, hard) { if (q.hush > 0 || hard < .5) return; q.hush = .09; this.G.snd.play(q.K.snd, q.p, { v: q.K.v * Math.min(1.4, hard * .4) }); }
  tick(dt) { if (!this.list.length || dt <= 0) return; const G = this.G, pl = G.pl, on = G.mode === 'play' && pl.mode === 'free', n = Math.max(1, Math.ceil(dt * 90)), h = dt / n; for (const q of this.list) { q.hush -= dt; const dx = q.p.x - pl.p.x, dz = q.p.z - pl.p.z; if (q.still && (!on || dx * dx + dz * dz > 1)) continue; for (let i = 0; i < n; i++) this.step(q, h, on ? pl : null); this.area.probe.apply(q.probe, q.p.x, q.p.z, Math.min(1, dt * 5)); } }
  step(q, h, pl) { const { p, v, K } = q, r = K.r, w = this.area.w;
    // her feet. the harder she comes at it the further it goes
    if (pl) { const dx = p.x - pl.p.x, dz = p.z - pl.p.z, d = Math.hypot(dx, dz) || 1e-3, m = .17 + r; if (d < m && p.y - r < pl.p.y + .5 && p.y + r > pl.p.y) { const nx = dx / d, nz = dz / d, into = (pl.v.x - v.x) * nx + (pl.v.z - v.z) * nz; p.x = pl.p.x + nx * m; p.z = pl.p.z + nz * m; if (into > .05) { v.x += nx * into * 1.3; v.z += nz * into * 1.3; if (into > 1) v.y += into * K.up; this.sound(q, into); } q.still = 0; } }
    if (q.still) return; const x0 = p.x, z0 = p.z; p.x += v.x * h; p.z += v.z * h; S.set(p.x, p.y - r, p.z); for (const c of w.resolve(S, r, .04, r * 2)) { const vn = v.x * c.nx + v.z * c.nz; if (vn < 0) { v.x -= c.nx * vn * (1 + K.bounce); v.z -= c.nz * vn * (1 + K.bounce); this.sound(q, -vn); } } p.x = S.x; p.z = S.z;
    const f = w.floor(p.x, p.z, p.y - r, .06, 0) + r; v.y -= 11 * h; p.y += v.y * h; if (p.y <= f) { const hard = -v.y; p.y = f; if (hard > .7) { v.y = hard * K.bounce; this.sound(q, hard); } else { v.y = 0; const e = .12, gx = (w.ground(p.x + e, p.z) - w.ground(p.x - e, p.z)) / (2 * e), gz = (w.ground(p.x, p.z + e) - w.ground(p.x, p.z - e)) / (2 * e), tilt = w.under ? 0 : Math.hypot(gx, gz), flat = tilt < .05; if (!flat) { v.x -= gx * 6 * h; v.z -= gz * 6 * h; } const k = Math.exp(-K.hold * h); v.x *= k; v.z *= k; const s = Math.hypot(v.x, v.z), drag = .22 * h; if (s <= drag + .02 + .1 * (tilt > 0) && tilt < .22) { v.set(0, 0, 0); q.still = 1; } else { v.x -= v.x / s * drag; v.z -= v.z / s * drag; } } }
    if (p.y < -30) { this.back(q); return; } this.pose(q, Math.hypot(p.x - x0, p.z - z0)); }
}
