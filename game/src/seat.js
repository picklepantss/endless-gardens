// Sitting down, which is harder than it looks if somebody has a hand up your back.
//   const q = { x, z, f, h }        where, which way they face once they are down, and how high the seat is above the floor in front of it
//   yield* sits(g, q); yield* rises(g)            one of the puppets. seatable(g) once, when they are made
//   yield* nellSits(G, q); yield* nellRises(G)    Nell. nellKneels(G, q) is up on the seat, at a window
import { damp, wrap } from './puppetry.js';
const S = (a, b, x) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t); };
// the knees. everything above them goes down with the rest of whoever it is, so hands and bottles know where they are
export function seatable(g) { if (g.seatK !== undefined) return g; g.seatK = 0; g.seatTo = 0; const was = g.after; g.after = (dt, G) => { was?.call(g, dt, G); const k = g.seatK; if (k < .01) return; const b = g.b, a = 1.42 * k; for (const n of ['L', 'R']) { const o = n === 'L' ? 1 : -1; b['thigh' + n].rotation.set(-a, 0, o * .10 * k); b['shin' + n].rotation.x = a * .98; b['foot' + n].rotation.x = 0; } b.hips.rotation.x *= 1 - k; }; return g; }
// how far somebody of this size has to go down to have the seat under them
const drop = (g, h) => Math.max(0, g.rest.hips.y * g.s - h - (g.sitPad ?? .10 * g.tall));
export function* sits(g, q) { g.held = true; g.seatY = q.y ?? g.under(q.x, q.z); const o = q.out ?? .42 * g.tall * .5; yield* g.walk(q.x + Math.sin(q.f) * o, q.z + Math.cos(q.f) * o, q.v || .9); yield* g.turn(q.x + Math.sin(q.f) * 5, q.z + Math.cos(q.f) * 5); const ax = g.p.x, az = g.p.z, D = drop(g, q.h); let t = 0; while (t < .8) { t += yield; const k = S(0, .8, t); g.seatK = k; g.p.x = ax + (q.x - ax) * k; g.p.z = az + (q.z - az) * k; g.p.y = g.seatY - D * k; g.speed = 0; } g.seated = q; }
// already sitting, before anybody looked
export function put(g, q) { g.held = true; g.put(q.x, q.z, q.f); g.high = undefined; const y = q.y ?? g.under(q.x, q.z); g.seatY = y; g.p.y = y - drop(g, q.h); g.root.position.copy(g.p); g.seatK = 1; g.seated = q; }
export function* rises(g, o = .4) { const q = g.seated; if (!q) return; const ax = g.p.x, az = g.p.z, y = g.p.y; let t = 0; while (t < .7) { t += yield; const k = S(0, .7, t); g.seatK = 1 - k; g.p.y = y + (g.seatY - y) * k; g.p.x = ax + Math.sin(q.f) * o * k; g.p.z = az + Math.cos(q.f) * o * k; } g.seated = null; g.seatK = 0; g.held = !!g.pal; }
export function stood(g) { g.seated = null; g.seatK = 0; }
// Nell. her feet stay where they were; it is only the rest of her that sits
export function* nellSits(G, q) { const pl = G.pl, o = q.out ?? .34; yield* G.goTo(q.x + Math.sin(q.f) * o, q.z + Math.cos(q.f) * o, q.f, 1.6); pl.mode = 'script'; pl.st.seat = q.h; pl.st.sit = 1; const ax = pl.p.x, az = pl.p.z; let t = 0; while (t < .6) { t += yield; const k = S(0, .6, t); pl.p.x = ax + (q.x - ax) * k; pl.p.z = az + (q.z - az) * k; pl.face = q.f; } G.nell.seated = q; }
// up on the seat on her knees with her nose to the glass, the way you do. q.f is where the window is
export function* nellKneels(G, q) { const pl = G.pl, back = q.back ?? .46; yield* G.goTo(q.x - Math.sin(q.f) * back, q.z - Math.cos(q.f) * back, q.f, 1.6); pl.mode = 'script'; pl.settle = () => {}; const ax = pl.p.x, az = pl.p.z, ay = pl.p.y; pl.st.kneel = 1; let t = 0; while (t < .7) { t += yield; const k = S(0, .7, t); pl.p.x = ax + (q.x - ax) * k; pl.p.z = az + (q.z - az) * k; pl.p.y = ay + (q.h - ay) * S(0, .55, t) + Math.sin(k * Math.PI) * .05; pl.face = q.f; } G.nell.seated = { ...q, off: q.off ?? q.f + Math.PI }; }
export function* nellRises(G, o = .36) { const pl = G.pl, q = G.nell.seated; if (!q) return; pl.st.sit = 0; pl.st.kneel = 0; delete pl.settle; const ax = pl.p.x, az = pl.p.z, f = q.off ?? q.f; let t = 0; while (t < .55) { t += yield; const k = S(0, .55, t); pl.p.x = ax + Math.sin(f) * o * k; pl.p.z = az + Math.cos(f) * o * k; } G.nell.seated = null; }
export function nellStood(G) { G.nell.seated = null; const st = G.pl.st; st.sit = st.kneel = 0; delete G.pl.settle; G.nell.sitK = G.nell.kneelK = 0; }
export { damp, wrap };
