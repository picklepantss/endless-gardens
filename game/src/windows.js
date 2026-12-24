// The hedges are flats. Knock at a shutter and somebody may come to it.
import * as THREE from 'three';
import * as SK from '../vendor/utils/SkeletonUtils.js';
import { Rig, Spring, damp } from './puppetry.js';
import { dressPuppet } from './assets.js';
const TINT = ['#ffffff', '#e9ffe2', '#ffe2d0', '#ffffff', '#ffe9f0', '#d8e6ff', '#fff0c8'];
const AJAR = 2.02;      // shutters rest nearly shut, with a chink of light
export class Windows {
  constructor(A, scene, G) { this.G = G; this.list = A.L.windows.map((w, k) => { const src = A.puppets[w.i % 2 ? 'res_b' : 'res_a'], root = SK.clone(src); root.traverse(o => { if (o.isMesh) o.material = o.material.clone(); }); const probe = dressPuppet(root, A.L, TINT[w.i % TINT.length]); const N = new THREE.Vector3(...w.n), rig = new Rig(root); probe.amb.value.setRGB(.62, .44, .38); probe.sun.value = .05; root.visible = false; scene.add(root); rig.lidBase = .05;
      return { ...w, N, rig, root, probe, L: A.nodes[`shut_${w.i}_L`], R: A.nodes[`shut_${w.i}_R`], open: 0, to: 0, sp: new Spring(38, 6.5), up: 0, t: 0, y0: w.p[1] + .03, id: 'res' + w.i }; }); this.speaking = null; }
  knock(w, lines) { const G = this.G; w.t = 9; if (w.to < 1) { w.to = 1; G.snd.play('shutter', { x: w.p[0], z: w.p[2] }); w.delay = .75; w.lines = lines; } else { w.delay = .25; w.lines = lines; w.rig.wide = 1.2; } }
  update(dt) { const G = this.G; for (const w of this.list) { const d = Math.hypot(G.pl.p.x - w.p[0], G.pl.p.z - w.p[2]); const ang = Math.max(-.05, w.sp.step(w.to, dt)), leaf = AJAR - ang * (AJAR + .12); if (w.L) w.L.rotation.y = -leaf; if (w.R) w.R.rotation.y = leaf; if (w.to && !w.lines) { w.t -= dt; if (w.t < 0 || (d > 6.5 && w.t < 7)) { w.to = 0; G.snd.play('shutter', { x: w.p[0], z: w.p[2] }); } }
      w.up = damp(w.up, w.to && ang > .5 ? 1 : 0, w.to ? 6 : 14, dt); w.root.visible = ang > .04 || w.up > .02; if (!w.root.visible) continue; const talk = G.talk.cur?.at === w; const q = -.46 + .56 * w.up; w.root.position.set(w.p[0] + w.N.x * q, w.y0 - (1 - w.up) * .08 + Math.sin(G.now * 1.4 + w.i) * .004, w.p[2] + w.N.z * q); w.root.rotation.y = Math.atan2(w.N.x, w.N.z); w.rig.gaze(dt, G.nellHead, { eyeH: .17, lag: 2.6, think: .35, maxY: .9, lidRange: 1.3, lidMax: 1.3 }); w.rig.wide = damp(w.rig.wide, 0, 1.4, dt); const j = talk ? Math.sin(G.talk.t * 17) * .05 : 0; w.rig.b.head.rotation.set(w.rig.headP + j, w.rig.headY, Math.sin(G.now * .5 + w.i) * .05); w.rig.b.pawL.rotation.x = Math.max(0, Math.sin(G.now * 6)) * .10 * (talk ? 0 : 1) * (Math.sin(G.now * .7 + w.i) > .5 ? 1 : 0);
      if (w.lines && (w.delay -= dt) < 0) { const l = w.lines; w.lines = null; w.t = 4.2 + l.join('').length * .05; G.talk.say(l.map(s => ['res', s]), { at: w }); } } }
}
