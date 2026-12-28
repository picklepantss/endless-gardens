// Thimble lives in her coat. There is a hole in one of the pockets and the lining does the rest, so he comes out wherever the view is best.
// He never does anything with the controls. He looks at things, ducks when she runs, and now and then somebody asks him what he has got.
import * as THREE from 'three';
import * as SK from '../vendor/utils/SkeletonUtils.js';
import { Rig, Spring, damp } from './puppetry.js'; import { dressPuppet } from './assets.js'; import { shade } from './fuse.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), S = (a, b, x) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); }, clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const A = V(), B = V(), C = V(), D = V(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), m1 = new THREE.Matrix4(), m2 = new THREE.Matrix4();
// where he can come out: which part of her he is sitting in, where he is when he is up and when he is down, the way he faces and leans, and what he puts his hands on
export const SEATS = {
  hood: { bone: 'hood', p: [-.055, -.176, -.036], q: [-.040, -.200, -.030], f: Math.PI, x: .30, squat: .4, rim: [[-.116, -.012, -.098], [.010, -.012, -.120]], pole: [.3, -.8, -.6], hook: [0, -.80, .60], maxY: 1.5 },
  pocket: { bone: 'hips', p: [-.112, -.030, .018], q: [-.095, -.150, .010], f: -.75, x: .26, squat: 1, rim: [[-.136, .124, .072], [-.166, .124, .008]], pole: [.8, .2, -.6], maxY: 1.2 }
};
export class Lodger extends Rig {
  constructor(G, src) { super(SK.clone(src)); this.G = G; this.probe = dressPuppet(this.root, G.gain, null, true); shade(this.root); this.s = .86; this.root.scale.setScalar(this.s); this.seat = 'hood'; this.up = 0; this.to = 0; this.out = 0; this.hid = 2; this.br = 0; this.mouth = 0; this.sleep = 0; this.eye = V(); this.eyeT = 0; this.at = V(); this.sp = {}; for (const n of ['up', 'jaw', 'nose', 'ear', 'spr', 'sprz']) this.sp[n] = new Spring(n === 'up' ? 130 : n === 'jaw' ? 260 : 95, n === 'up' ? 15 : n === 'jaw' ? 20 : 4.5); for (const s of ['L', 'R']) this.b['thigh' + s].scale.setScalar(.02); this.sit(); }
  sit() { G_bone(this.G, SEATS[this.seat].bone).add(this.root); }
  // is he the one we can see, or is he out there somewhere being himself?
  get in() { const G = this.G, c = G.area?.crew?.thimble; return !!G.state.flags.thimble && !G.state.flags.bo_bye && G.mode !== 'title' && !(c && !c.gone && c.root.visible) && !this.lent; }
  // somewhere the camera can see him from
  best() { const G = this.G, p = G.pl.p, c = G.c3.position, a = G.pl.face, d = (c.x - p.x) * Math.sin(a) + (c.z - p.z) * Math.cos(a); return d > .35 * Math.hypot(c.x - p.x, c.z - p.z) ? 'pocket' : 'hood'; }
  duck(t = 1.2) { this.hid = Math.max(this.hid, t); }
  update(dt) { const { G, b, sp } = this, n = G.nell, pl = G.pl, on = this.in; if (!on) { this.root.visible = false; this.up = sp.up.x = sp.up.v = 0; this.hid = 1; n.room = 0; return; }
    const cur = G.talk.cur, speaking = cur?.who === 'thimble', busy = !!cur, low = pl.mode === 'crawl' || pl.mode === 'climb' || pl.prone || pl.st.crawl, run = S(2.9, 3.9, pl.speed), still = pl.speed < .12 ? (this.still = (this.still || 0) + dt) : (this.still = 0); this.br += dt * 2.1; this.hid = Math.max(0, this.hid - dt);
    // up, or half up, or not at home. coming out somewhere else means going in first
    this.eyeT -= dt; const want = this.best(), wrong = want !== this.seat && (speaking || busy || G.cam.fix || still > 1.2); let to = 0;
    if (speaking) to = 1; else if (this.hid > 0 || low || run > .5) to = 0; else if (busy) to = .72; else if (still > .7) to = 1; else { this.peep = (this.peep ?? 3) - dt; if (this.peep < 0) { this.half = this.half ? 0 : 1; this.peep = this.half ? 3 + Math.random() * 5 : 2 + Math.random() * 6; } to = this.half ? .68 : .34; }
    if (wrong) { to = 0; if (this.up < .06) { this.seat = want; this.sit(); this.hid = speaking ? 0 : .25; } } if (G.knock.busy && G.knock.hit) { if (!this.heard) { this.heard = 1; this.duck(.5); } } else this.heard = 0;
    this.to = to; this.up = clamp(sp.up.step(to, dt), 0, 1.12); const up = this.up; this.root.visible = up > .03 && n.root.visible;
    if (this.root.visible) this.probe.amb.value.copy(G.nProbe.amb.value), this.probe.sun.value = G.nProbe.sun.value;
    const Q = SEATS[this.seat], bone = n.b[Q.bone]; this.root.position.set(Q.q[0], Q.q[1], Q.q[2]).lerp(A.set(...Q.p), up); this.root.scale.setScalar(this.s * (.62 + .38 * Math.min(1, up * 1.4))); this.root.rotation.set(Q.x * up, Q.f, Math.sin(this.br * .3) * .03, 'YXZ'); n.room = this.seat === 'pocket' ? up : 0; bone.updateWorldMatrix(true, false); this.root.updateMatrixWorld(true); b.head.getWorldPosition(this.at);
    // asleep, if nothing has happened for a good long time
    this.sleep = damp(this.sleep, still > 26 && !busy && !G.co ? 1 : 0, still > 26 ? .8 : 9, dt); const z = this.sleep, br = Math.sin(this.br * (1 - z * .45));
    b.hips.position.y = this.rest.hips.y + br * .0012; for (const k of ['spine', 'chest', 'head']) b[k].position.y = this.rest[k].y * Q.squat; b.spine.rotation.set(.05 + z * .22, 0, 0); b.chest.rotation.set(.06 + z * .20 + br * .012, 0, 0); b.chest.scale.setScalar(1 + br * .012);
    // both hands on the edge, if there is enough of him out to have hands
    const h = S(.30, .58, up); for (const [s, i, q] of [['L', 0, 1], ['R', 1, -1]]) { b['uarm' + s].rotation.set(-.2, 0, q * .2); b['farm' + s].rotation.set(-.6, 0, 0); b['hand' + s].rotation.set(0, 0, 0); b['fing' + s].rotation.x = -.35 + Math.sin(this.br * .9 + q) * .08; if (h > .01) { A.set(...Q.rim[i]).applyMatrix4(bone.matrixWorld); this.reach('uarm' + s, 'farm' + s, 'hand' + s, A, B.set(q * Q.pole[0], Q.pole[1], Q.pole[2]).transformDirection(this.root.matrixWorld), h); if (Q.hook) this.hook(b['hand' + s], Q.hook, h, q); } }
    // what he is looking at. mostly it is whatever you would not want him to have
    if (this.eyeT < 0 || speaking !== this.was) { this.was = speaking; this.eyeT = 1.1 + Math.random() * 2.4; this.pick(speaking || busy); } const tgt = z > .5 ? null : typeof this.tgt === 'function' ? this.tgt() : this.tgt;
    this.mouth = speaking ? Math.max(0, Math.sin(G.talk.t * 21 + Math.sin(G.talk.t * 8) * 2)) * S(0, .1, G.talk.t) * (G.talk.t < G.talk.dur(cur.text) * .72 ? 1 : 0) : 0; const jw = sp.jaw.step(this.mouth * .46, dt); b.jaw.rotation.x = jw; this.lidBase = damp(this.lidBase, z > .3 ? 1.5 : -.26, 3, dt);
    this.gaze(dt, tgt || null, { eyeH: .06, lag: 5.2, think: .16, maxY: Q.maxY, lidRange: 1.15, lidMax: 1.25 }); b.head.rotation.set(this.headP - jw * .12 + z * .5, this.headY, Math.sin(this.br * .37) * .07 + z * .25);
    const c = x => clamp(x, -9, 9), k = 1 / Math.max(dt, .001), hv = c((this.headY - (this.lh || 0)) * k), uv = c(sp.up.v * 3); this.lh = this.headY; const e = sp.ear.step((busy ? .10 : 0) - run * .5 + (1 - S(.4, .9, up)) * .5 - z * .4, dt, -uv); b.earL.rotation.z = e; b.earR.rotation.z = -e; b.nose.rotation.x = sp.nose.step(Math.sin(this.br * 6) * .06 * (busy ? 1 : .4), dt, uv * .5); b.nose2.rotation.x = b.nose.rotation.x * 1.4; b.sprout.rotation.set(sp.spr.step(0, dt, -uv), 0, sp.sprz.step(0, dt, hv * 3)); b.whiskL.rotation.x = b.whiskR.rotation.x = b.nose.rotation.x; }
  // fingers over the edge and down the other side
  hook(H, d, k, q) { const P = H.parent; P.updateWorldMatrix(true, false); const y = A.set(d[0], d[1], d[2]).transformDirection(this.root.matrixWorld).negate(), z = B.set(-q, 0, .12).transformDirection(this.root.matrixWorld), x = C.crossVectors(y, z).normalize(); z.crossVectors(x, y); q1.setFromRotationMatrix(m1.makeBasis(x, y, z)); q2.setFromRotationMatrix(m2.extractRotation(P.matrixWorld)).invert(); H.quaternion.slerp(q2.multiply(q1), k); }
  pick(heed) { const G = this.G, p = G.pl.p, cur = G.talk.cur, who = cur?.at?.p ? cur.at : null; const head = g => () => C.copy(g.p).setY(g.p.y + (g.tall || 1) - .15);
    if (heed) { if (cur?.who === 'thimble') { this.tgt = G.busyWith && Math.random() < .3 ? head(G.busyWith) : () => G.nellHead; return; } if (cur?.who === 'nell') { this.tgt = () => G.nellHead; return; } const g = who || Object.values(G.area.crew).find(g => g.name === cur?.who); this.tgt = g ? head(g) : () => G.nellHead; return; }
    const r = Math.random(), f = G.pl.face; if (r < .16) { this.tgt = () => G.nellHead; return; } if (r < .5) { let b = null, d = 4.5; for (const k in G.area.crew) { const g = G.area.crew[k], q = g.gone || !g.root.visible ? 9 : G.dist(g.p); if (q < d) { d = q; b = g; } } if (b) { this.tgt = head(b); return; } }
    if (r < .75) { let b = null, d = 3.6; for (const a of G.actions) { if (a.g || (a.on && !a.on())) continue; const q = a.at ? a.at() : a.p, e = G.dist(q); if (e < d) { d = e; b = q; } } if (b) { this.tgt = V(b.x, b.y, b.z); return; } }
    const a = f + (this.seat === 'hood' ? Math.PI * (Math.random() < .55 ? 1 : 0) : 0) + (Math.random() - .5) * 1.8; this.tgt = D.set(p.x + Math.sin(a) * 4, p.y + .3 + Math.random() * 2.2, p.z + Math.cos(a) * 4).clone(); }
}
const G_bone = (G, n) => G.nell.b[n];
// asking him. she looks into her pocket, and he is in it
export function* ask(G, lines) { const pl = G.pl, T = G.pals.lodger, a = pl.face, p = pl.p; G.talk.stop(); let best = null; for (const [s, d, y] of [[-.85, 1.25, 1.28], [-.45, 1.45, 1.25], [-1.25, 1.15, 1.25], [.55, 1.4, 1.25], [-.85, .95, 1.22]]) { const f = a + s, q = V(p.x + Math.sin(f) * d, p.y + y, p.z + Math.cos(f) * d), o = V(p.x, p.y + 1.15, p.z), v = q.clone().sub(o), L = v.length(); if (!G.w.ray(o, v.normalize(), L + .12, .12)) { best = q; break; } }
  if (best) G.shot(best, V(p.x + Math.cos(a) * -.06 + Math.sin(a) * .06, p.y + 1.08, p.z + Math.sin(a) * .06 + Math.cos(a) * .06), 1); G.glance(T.at, 60); G.feel('pleased', 6); G.snd.play('squeak', p, { v: .4 }); yield* G.waitS(.5); yield* G.say(lines); G.nellListen = 0; G.unshot(); }
