// The engine: walking, knocking, looking, talking, remembering, and getting from one place to the next.
// What is in a place, that place knows (area.js, areas/). The rule of the kingdom lives in routes.js. The words live in data/words/.
import * as THREE from 'three';
import { look, SUN, PuppetShadow, Post, dress, textures } from './look.js';
import { Cam, damp, wrap } from './camera.js'; import { Nell } from './nell.js'; import { Player } from './player.js';
import { Routes } from './routes.js'; import { Save, fresh, sound } from './save.js'; import { Talk } from './talk.js'; import { Sound } from './audio.js'; import { Fx } from './fx.js';
import { Knocker } from './knock.js'; import { Inspect } from './inspect.js'; import { dressPuppet } from './assets.js'; import { Input } from './input.js'; import { UI } from './ui.js';
import { V, UP, ease } from './area.js'; import { PLACES, FIRST } from './areas/index.js';
const KEEP = 2;          // how many sets stay up after Nell has left them
export class Game {
  constructor(assets, core, renderer, canvas, S, data, uiRoot) {
    Object.assign(this, { assets, gain: assets.gain, r: renderer, S, data, words: data.words, now: 0, mode: 'away', tasks: [], action: null, aspect: 1, state: fresh(), area: null, kept: [], hints: {}, iris: 1, irisTo: 1, co: null });
    const sc = this.scene = new THREE.Scene(); this.c3 = new THREE.PerspectiveCamera(50, 1, .08, 1500); this.cam = new Cam(this.c3, null, S); this.post = new Post(renderer); this.shadow = new PuppetShadow(); this.fx = new Fx(sc, S); this.input = new Input(canvas, S); this.talk = new Talk(data.words, S); this.snd = new Sound(S, data.audio); this.routes = new Routes(data.routes);
    const p0 = this.nProbe = dressPuppet(core.nell, this.gain); dressPuppet(core.knocker, this.gain); core.knocker.traverse(o => { if (o.isMesh) { o.material.uniforms.uAmb = p0.amb; o.material.uniforms.uSunny = p0.sun; } });
    this.nell = new Nell(core.nell, core.knocker.getObjectByName('knocker')); sc.add(this.nell.root); this.pl = new Player(null, this.nell); this.nellHead = V(); this.nellShadow = V();
    this.nell.onStep = (i, run) => { const p = this.pl.p, f = this.pl.forward(), on = this.w.under, m = on ? on.m : this.area.floorAt(p.x, p.z), s = m === 'wood' ? 'wood' : m === 'lawn' ? 'lawn' : 'paving'; this.snd.play('step.' + s, null, { v: .8 + run * .8 }); if (run > .6) this.fx.dust(p.x - f.x * .1, p.y + .03, p.z - f.z * .1, 2, { s: .035, a: s === 'paving' ? .26 : .10, g: .1, life: .6 }); };
    this.pl.onLand = v => { this.snd.play('step.paving', null, { v: 1.8 }); this.fx.dust(this.pl.p.x, this.pl.p.y + .03, this.pl.p.z, 8, { s: .05, a: .32, spread: .35, g: .1 }); if (v > 3) this.cam.sh = .5; }; this.pl.onClimb = i => this.snd.play(i === 2 ? 'step.paving' : 'climb', null, { v: 1.3 });
    this.knock = new Knocker(this); this.inspect = new Inspect(this); this.ui = new UI(uiRoot, this);
  }
  // the place she is in answers for its own set and people
  get L() { return this.area.L; } get N() { return this.area.N; } get w() { return this.area.w; } get crew() { return this.area.crew; } get wild() { return this.area.wild; } get windows() { return this.area.windows; } get targets() { return this.area.targets; } get actions() { return this.area.actions; } get sky() { return this.area.sky; }
  get armed() { return !!this.state.flags.knocker; }          // she has the brass knocker
  dist(p) { return Math.hypot(p.x - this.pl.p.x, p.z - this.pl.p.z); }
  after(t, f, tag) { this.tasks.push({ t, f, tag }); }
  stand(q) { this.pl.place(q.x, q.z, q.f, q.y ?? 0); this.cam.snap(this.pl.p, wrap(q.yaw ?? q.f + Math.PI)); }

  // ------------------------------------------------------------ from one place to another
  // fetch a set (or find it still standing) and put it up. nothing here decides where she stands
  async raise(id) {
    let a = this.kept.find(q => q.id === id); if (!a) { const M = await PLACES[id](), A = await this.assets.place(M.def); a = new M.default(this, A, M.def); a.build(); }
    if (this.area) { this.area.leave(); this.scene.remove(this.area.root); } this.kept = [a, ...this.kept.filter(q => q !== a)]; while (this.kept.length > KEEP) this.kept.pop().free();
    this.area = a; Object.assign(textures, a.A.own); this.scene.add(a.root); this.pl.w = this.cam.w = a.w; this.words = { ...this.data.words, ...a.words }; dress(a.look, this.post); this.fx.place(a.L, a.look); this.snd.scene?.(a.def.sound || id); this.cam.lens = a.def.cam || {}; this.resize(); return a;
  }
  // forget whatever was going on, and make the set agree with what has happened
  still() { this.tasks.length = 0; this.co = null; this.choice = null; this.input.asking = false; this.knock.cancel(); this.talk.stop(); this.talk.note = null; this.pl.mode = 'free'; this.busyWith = null; this.talkCam = null; this.focusT = 0; this.cam.free(); this.cam.fix = null; this.poke = 0; this.crawling = 0; this.leafLook = 0; this.nellListen = 0; this.nell.look2 = null; this.nell.hand.L.w = this.nell.hand.R.w = 0; }
  settleIn() { this.still(); const a = this.area; if (this.nell.k) this.nell.k.visible = this.armed; a.settle(); a.showMarks(); a.reset(); a.jobs(); }
  // walk out of here and in there. o.then runs once she has arrived
  go(id, at, o = {}) { if (this.going) return; this.going = { id, at, ...o }; this.irisTo = 1; this.pl.mode = 'script'; this.state.back[this.area.id] = 1; this.snd.play('paper'); }
  async cross() { const q = this.going; q.on = true; this.mode = 'away'; this.ui.wait(this.area?.id !== q.id && q.id); const from = this.area?.id;
    try { await this.raise(q.id); } catch (e) { console.error(e); this.ui.wait(null, 'Part of the kingdom didn’t arrive. Check the connection, then reload the page. You haven’t lost anything.'); return; }
    this.settleIn(); this.area.arrive(q.at, from); this.state.area = q.id; if (!this.state.seen.includes(q.id)) this.state.seen.push(q.id); this.ui.wait(null); this.going = null; this.mode = 'play'; this.iris = 1; this.irisTo = 0; this.input.end(); q.then?.(); this.checkpoint(true); }

  // ------------------------------------------------------------ state, saving, starting over
  hasSave() { return !!Save.load(); }
  newState(s) { this.talk.n = s?.said || {}; this.routes = new Routes(this.data.routes, s?.routes); const f = this.state = { ...fresh(), ...(s ? Object.fromEntries(Object.entries(s).filter(([k]) => k in fresh())) : {}) }; this.saveT = 0; this.hints = { move: s ? 0 : 1, walked: 0, knock: f.flags.knocked ? 0 : 1, map: 0 }; }
  checkpoint(force) { const p = this.pl.p; if (!this.area || this.mode === 'title' || this.mode === 'away' || this.going || (!force && (this.pl.mode !== 'free' || this.co))) return false; const s = this.state; for (const k in s.trail) s.trail[k] = s.trail[k].slice(-420); return Save.write({ ...s, area: this.area.id, p: { x: p.x, y: p.y, z: p.z, f: this.pl.face }, routes: this.routes.save(), said: this.talk.n }); }
  // begin at the beginning, or where she left off. ready() resolves once the iris may open
  async play(cont) { this.snd.start(); this.lock(); const s = cont ? Save.load() : null; if (!cont) Save.clear(); this.newState(s); this.ui.title.hidden = true; const id = s && PLACES[s.area] ? s.area : FIRST.id; if (!cont) Object.assign(this.state.flags, FIRST.flags); this.iris = this.irisTo = 1;
    if (this.area?.id !== id) { this.mode = 'away'; this.ui.wait(id); await this.raise(id); this.ui.wait(null); } this.mode = 'play'; this.settleIn(); this.state.area = id; if (!this.state.seen.includes(id)) this.state.seen.push(id);
    if (cont) this.stand(this.area.wake(sound(s.p) ? s.p : null) || this.area.def.at.start); else { this.area.arrive('start'); this.area.begin?.(); } this.iris = 1; this.irisTo = 0; this.r.domElement.focus({ preventScroll: true }); this.checkpoint(true); }
  // the title is painted on whatever place she would wake up in
  async openTitle() { const s = Save.load(), id = s && PLACES[s.area] ? s.area : 'garden'; if (this.area?.id !== id) await this.raise(id); this.newState(s); this.mode = 'title'; this.titleT = 0; this.settleIn(); const w = this.area.wake(sound(s?.p) ? s.p : null) || this.area.def.at.start; this.stand(w); this.iris = this.irisTo = 0; this.ui.showTitle(); }
  toTitle() { this.checkpoint(); this.letGo(); this.openTitle(); }
  lock() { this.r.domElement.requestPointerLock?.()?.catch?.(() => { }); }
  letGo() { if (document.pointerLockElement) { this.released = true; document.exitPointerLock(); } }          // our own doing, so not a reason to pause
  pauseGame() { if (this.mode !== 'play') return; this.checkpoint(); this.mode = 'pause'; this.letGo(); this.ui.showPause(); }
  resume() { this.ui.pause.hidden = true; this.mode = 'play'; this.input.end(); this.r.domElement.focus({ preventScroll: true }); this.lock(); }
  openMap() { if (this.mode === 'title') return; this.mode = 'map'; this.hints.map = 0; this.snd.play('paper'); this.letGo(); this.ui.openMap(); }
  closeMap() { this.ui.map.hidden = true; this.snd.play('paper'); this.resume(); }
  unstick() { const a = this.area.safe(); this.still(); this.area.reset(); this.irisTo = this.iris = 0; this.stand(a); this.checkpoint(true); }
  settingsChanged() { this.ui.apply(); this.snd.volumes(); if (this.post.lines !== this.S.lines) { this.post.lines = this.S.lines; this.resize(); } Save.writeSettings(this.S); }
  hintNow() { const h = this.hints; if (this.co) return null; if (h.move && this.state.time > 1.5) return 'move'; if (h.knock && this.armed && this.state.time > 15 && this.knock.count < 1 && this.nearSomething) return 'knock'; if (h.map > 0) return 'map'; return null; }
  learn(clue) { if (this.state.clues.includes(clue)) return false; this.state.clues.push(clue); this.checkpoint(true); return true; }

  // ------------------------------------------------------------ the knocker lands. n = 1 or 2
  strike(T, n) { const at = { x: T.p.x, z: T.p.z }, m = T.m === 'tree' ? 'wood' : T.m === 'crew' ? 'cloth' : T.m === 'paving' ? 'stone' : T.m, A = this.area; this.state.flags.knocked = 1; this.hints.knock = 0; A.wild.startle(T.p); this.snd.play('knock.' + (['wood', 'stone', 'metal', 'clay', 'hedge', 'cloth', 'lawn', 'water', 'glass'].includes(m) ? m : 'wood'), at, { h: T.kind === 'tree' ? .82 : 1 });
    const c = { hedge: [.72, .62, .26], lawn: [.80, .64, .32], stone: [1, .82, .56], paving: [1, .78, .62], wood: [.85, .66, .52], cloth: [.46, .33, .30], clay: [.95, .6, .42], metal: [1, .9, .6], water: [.7, .85, .95], tree: [.8, .6, .5] }[T.m] || [.9, .75, .6]; this.fx.dust(T.p.x, T.p.y, T.p.z, T.m === 'hedge' ? 9 : 5, { c, n: [T.n.x, T.n.y, T.n.z], s: T.m === 'hedge' ? .05 : .035, a: .42 }); if (T.m === 'water') this.fx.ripple(T.p.x, T.p.z, 1); if (T.m === 'hedge' && Math.random() < .6) this.fx.leaf(T.p.clone().addScaledVector(T.n, .1), (x, z) => this.w.floor(x, z, this.pl.p.y + .2), { c: '#b8923a', s: .55, life: 5 });
    // the rule is decided on the FIRST contact, so walking off early can't lose it
    const mark = A.first(T); if (n === 1 && mark) this.contact(mark); if (A.strike(T, n) || n === 1 || mark) return;
    if (T.kind === 'window') { const l = A.windowLines?.(T.w) || A.words.windows?.[T.w.i]; if (l) { const k = 'w' + (T.w.k ?? T.w.i); A.windows.knock(T.w, l[Math.min(this.talk.n[k] || 0, l.length - 1)]); this.talk.n[k] = (this.talk.n[k] || 0) + 1; } return; }
    if (T.kind === 'crew') { const g = T.g; g.startle = .9; this.busyWith = g; this.busyT = 3; this.after(.4, () => { const l = A.knocked?.(g) || A.words.knocked?.[g.id]; if (l) this.talk.say(l, { at: g }); }); return; }
    this.material(String(T.id).startsWith('lamp') ? 'lamp' : this.words.materials[T.m] ? T.m : 'stone'); }
  material(k) { this.talk.hear(this.talk.roll('m_' + k, this.words.materials[k])); }
  sayNext(key, list, o = {}) { return this.talk.say(this.talk.next(key, list), { key, ...o }); }

  // ------------------------------------------------------------ genuine seams
  // what her face is doing. feel() is for moments; the rest follows from what she is up to
  feel(k, secs, wait = 0) { const go = () => { this.moodK = k; this.moodT = secs; }; if (wait) this.after(wait, go); else go(); }
  mood(dt) { const pl = this.pl; this.moodT = Math.max(0, (this.moodT || 0) - dt); return this.moodT > 0 ? this.moodK : pl.mode === 'climb' || pl.st.crawl || this.effort ? 'effort' : (this.knock.busy && this.knock.hit === 2) || this.nellListen > 0 || this.busyWith || this.leafLook > 0 ? 'curious' : 'rest'; }
  glance(p, t) { this.nell.look2 = p.isVector3 ? p : V(p.x, p.y, p.z); this.nellListen = t; }
  contact(id) { const A = this.area, res = this.routes.knock(id), M = A.marks[id], far = !A.marks[res.mate], tag = 'reply' + res.route, R = res.reply, t0 = .78; this.reveal(id, .22); this.tasks = this.tasks.filter(t => t.tag !== tag); this.nellListen = 3; this.feel('pleased', res.event === 'joined' ? 4.5 : 2.6, res.event === 'joined' ? .5 : 2.5);
    for (const e of R.rhythm) this.after(t0 + e.t, () => { this.fx.pulse(M.p, M.n, { scrape: e.k === 'scrape', d: e.k === 'scrape' ? .95 : e.k === 'far' ? 1.1 : .62, size: e.k === 'far' ? 1.25 : 1.05 }); this.snd.play('reply.' + e.k, { x: M.p[0], z: M.p[2] }); if (!far) A.shake(res.mate, e); }, tag);
    this.after(t0, () => this.talk.hear(R.caption, R.rhythm, { t: 4.2, must: 1 }), tag); this.lastReply = { id, event: res.event, caption: R.caption };
    if (res.event === 'joined') this.after(t0 + 1.75, () => { A.join(res.route, id); this.checkpoint(true); }); else A.woke(id, res, tag, t0); this.checkpoint(true); }
  reveal(id, t = 0) { const A = this.area; if (this.state.marks.includes(id)) { A.glow[id] = 1; return; } this.state.marks.push(id); const M = A.marks[id], rim = A.N[id + '_rim']; if (!M || !rim) return; this.after(t, () => { rim.visible = true; rim.scale.setScalar(.01); A.glow[id] = 1.4; A.rimT = { id, t: 0 }; this.snd.play('rim.appear', { x: M.p[0], z: M.p[2] }); }); for (let i = 0; i < 3; i++) this.after(t * .4 + i * .11, () => this.fx.dust(M.p[0], M.p[1] + .04, M.p[2] + M.n[2] * .03, 14, { c: [.93, .82, .70], n: M.n.map(v => v * .35), spread: .20, s: .035, g: 1.5, gr: .06, life: 1.1, a: .6 })); }

  // ------------------------------------------------------------ hands: the obvious thing to do here
  findAction() { if (this.co || this.going || this.pl.mode !== 'free' || this.knock.busy) return null; const p = this.pl.p, F = this.pl.forward(); let b = null, bs = 1e9; for (const a of this.actions) { if (a.on && !a.on()) continue; const q = a.at ? a.at() : a.p, dx = q.x - p.x, dz = q.z - p.z, d = Math.hypot(dx, dz); if (d > a.r || Math.abs(q.y - p.y) > (a.tall || 1.4)) continue; const dot = (dx * F.x + dz * F.z) / (d || 1); if (!a.wide && dot < .15 && d > .45) continue; const s = d - dot * .5 - (a.pri || 0); if (s < bs) { bs = s; b = a; } } return b; }
  hello(g) { const l = this.area.lines(g); if (!l) return; this.busyWith = g; this.busyT = 9; (this.state.flags.met ||= {})[g.id] = 1; const a = this.actions.find(a => a.g === g); if (a) a.label = 'Talk'; this.talk.say(l, { at: g, done: () => { if (this.busyWith === g) this.busyT = .8; } }); g.awe = 0; const m = g.p.clone().lerp(this.pl.p, .35); this.cam.look(V(m.x, g.p.y + g.tall * .72, m.z), .62, 2.5, .55); this.talkCam = g; }
  // hold something up and turn it over. o as in inspect.js, plus text (one side) or sides, and after(turned)
  examine(o) { this.mode = 'inspect'; this.inspect.side = null; const f = o.after; this.inspect.open({ ...o, done: back => { this.mode = 'play'; this.input.end(); f?.(back); this.checkpoint(true); } }); if (o.text) this.ui.inspectText(o.text); }
  closeInspect() { this.inspect.close(); this.lock(); }

  // ------------------------------------------------------------ little staged pieces (generators: each yield is one frame, and gives back dt)
  *waitS(t) { while (t > 0) t -= yield; }
  // a question. answer(i) from the keyboard, the pad or a tap
  *choose(list) { const c = this.choice = { list, i: 0, got: -1 }; this.input.asking = true; while (c.got < 0) yield; this.choice = null; this.input.asking = false; return c.got; }
  answer(i) { if (this.choice && i < this.choice.list.length) { this.choice.got = i; this.snd.play('pick'); } }
  asking(I) { const c = this.choice, n = c.list.length; if (I.take('up')) c.i = (c.i + n - 1) % n; if (I.take('down')) c.i = (c.i + 1) % n; if (I.wheel) { c.i = (c.i + (I.wheel > 0 ? 1 : n - 1)) % n; I.wheel = 0; } for (let i = 0; i < n; i++) if (I.take('pick' + (i + 1))) this.answer(i); if (I.take('act')) this.answer(c.i); I.take('knock'); }
  *said() { while (this.talk.busy) yield; }
  *say(lines, o) { this.talk.say(lines, o); yield* this.said(); }
  *goTo(x, z, face, v = 1.7) { const pl = this.pl, p = pl.p; pl.mode = 'script'; let t = 3.5 + Math.hypot(x - p.x, z - p.z) / v; while (t > 0) { const dx = x - p.x, dz = z - p.z, d = Math.hypot(dx, dz); if (d < .05) break; const dt = yield; t -= dt; pl.turnTo(Math.atan2(dx, dz), dt, 9); pl.scriptSpeed = Math.min(v, d * 6 + .25); const s = Math.min(d, pl.scriptSpeed * dt); p.x += dx / d * s; p.z += dz / d * s; } pl.scriptSpeed = 0; if (face !== undefined) { let q = .7; while (q > 0 && Math.abs(wrap(face - pl.face)) > .04) { const dt = yield; q -= dt; pl.turnTo(face, dt, 11); } } }
  // put the camera somewhere on purpose. k: 1 cuts, 0 glides
  shot(p, l, k = 1, o = {}) { this.cam.fix = { p, l, ...o }; this.cam.fixK = this.S.reduced ? 1 : k; }
  unshot(yaw) { const c = this.cam.fix, p = this.pl.p; if (!c) return; this.cam.yaw = yaw ?? Math.atan2(c.p.x - p.x, c.p.z - p.z); this.cam.pitch = .12; this.cam.cur = Math.min(this.cam.want, c.p.distanceTo(p)); this.cam.fix = null; }
  *crawlPath(pts, face, T, o = {}) { let done = false, st = 0; this.pl.startCrawl(pts, face, T, o.script, () => { done = true; }); if (o.standAt) this.pl.cr.standAt = o.standAt; while (!done) { const dt = yield; st -= dt; if (st < 0 && (!o.standAt || this.pl.t < o.standAt)) { st = .42; this.snd.play('crawl', this.pl.p); } } }

  // ------------------------------------------------------------ every frame
  tick(dt) { const I = this.input, pl = this.pl, n = this.nell, A = this.area; I.poll(dt, this.now); if (this.mode === 'away' || !A) { I.end(); this.ui.update(dt); return; }
    if (this.mode === 'inspect') { this.now += dt; look.uTime.value = this.now; if (I.take('act') || I.take('pause') || I.take('back2')) this.closeInspect(); this.inspect.update(dt, I); this.talk.update(0); I.end(); this.ui.update(dt); return; } this.inspect.update(dt, I);
    if (this.mode === 'map') { if (I.take('map') || I.take('pause')) this.closeMap(); I.end(); this.ui.update(dt); return; } if (this.mode === 'pause') { if (I.take('pause')) { this.ui.set.hidden ? this.resume() : this.ui.back?.(); } I.end(); this.ui.update(dt); return; }
    this.now += dt; look.uTime.value = this.now; look.uWind.value = this.S.reduced ? .45 : 1; const live = this.mode === 'play'; if (live) { this.state.time += dt; if (I.take('pause')) { this.pauseGame(); I.end(); return; } if (I.take('map') && !this.co) { this.openMap(); I.end(); return; } }
    for (let i = 0; i < this.tasks.length; i++) { const q = this.tasks[i]; q.t -= dt; if (q.t <= 0) { this.tasks.splice(i--, 1); q.f(); } }
    if (this.choice && live) this.asking(I);
    // hands
    if (live) { const wants = I.move.mag > .3; if (I.take('knock') && !this.co && !this.going) this.knock.start(); this.action = this.findAction(); if (I.take('act')) { if (this.action && !this.talk.busy) this.action.go(); else if (this.action && this.action.g === undefined) this.action.go(); else if (!this.talk.skip() && this.action) this.action.go(); } this.knock.update(dt, wants); if (this.co) { const r = this.co.next(dt); if (r.done) { this.co = null; if (pl.mode === 'script' && !this.going) pl.mode = 'free'; } } } else this.action = null;
    n.mood = this.mood(dt); pl.update(dt, I.move, this.cam.yaw, live && !this.co && !this.knock.busy && !this.going); if (pl.mode === 'script') pl.speed = pl.scriptSpeed || 0;
    n.b.head.getWorldPosition(this.nellHead); this.nellHead.y += .1; this.nellShadow.copy(pl.p).addScaledVector(SUN, -1.35); this.nellShadow.y = pl.p.y; A.probe.apply(this.nProbe, pl.p.x, pl.p.z, 1 - Math.exp(-dt * 7), pl.p.y - this.w.ground(pl.p.x, pl.p.z) > .7 ? 1 : 0); if (this.crawling && (pl.mode === 'crawl' || this.poke)) this.nProbe.amb.value.lerp(DIM, .5);
    // where Nell is looking
    if (!this.knock.busy && !this.poke) { this.nellListen = Math.max(0, (this.nellListen || 0) - dt); if (this.leafLook > 0 && this.lastLeaf) { this.leafLook -= dt; n.look = this.lastLeaf.m.position; } else if (this.nellListen > 0 && n.look2) n.look = n.look2; else if (this.busyWith) n.look = (this.eyeOf ||= V()).copy(this.busyWith.p).setY(this.busyWith.p.y + this.busyWith.tall - .15); else { n.look = null; if (!this.co) { let b = 2.6; for (const k in this.crew) { const g = this.crew[k], d = g.gone ? 9 : this.dist(g.p); if (d < b) { b = d; n.look = (this.eyeOf ||= V()).copy(g.p).setY(g.p.y + g.tall - .2); } } } } }
    if (this.busyWith) { this.busyT -= dt; if (this.busyT < 0 || this.dist(this.busyWith.p) > 3.1) { if (this.dist(this.busyWith.p) > 3.1 && this.talk.cur?.at === this.busyWith) this.talk.stop(); this.busyWith = null; } } if (this.talkCam && !this.busyWith) { this.talkCam = null; if (!(this.focusT > 0)) this.cam.free(); } if (this.focusT > 0 && ((this.focusT -= dt) <= 0 || pl.speed > 1.4 || Math.abs(I.look.x) + Math.abs(I.look.y) > 14)) { this.focusT = 0; this.cam.free(); } if (this.talkCam && pl.speed > 1.4) { this.cam.free(); this.talkCam = null; }
    A.frame(dt); this.talk.update(dt); this.fx.update(dt, this.now, this.c3, pl.p); this.wander(dt); if (this.area !== A) return;
    this.camera(dt, live); this.snd.place(pl.p, this.cam.yaw); this.snd.update(dt); const ik = this.S.reduced ? 14 : 5.5; this.iris = damp(this.iris, this.irisTo, ik, dt); if (Math.abs(this.iris - this.irisTo) < .004) this.iris = this.irisTo; if (this.going && !this.going.on && this.iris === 1) this.cross();
    if (live) { this.ui.update(dt); this.hints.map = Math.max(0, this.hints.map - dt); if (this.hints.move) { this.hints.walked += pl.speed * dt; if (this.hints.walked > 7) this.hints.move = 0; } if ((this.saveT += dt) > 6 && pl.mode === 'free' && !this.co) { this.saveT = 0; this.checkpoint(); } } else this.ui.update(dt); I.end(); }
  // she draws what she has been to, and where she walked
  wander() { const p = this.pl.p, A = this.area, P = A.def.places || {}; if (this.mode !== 'play') return; const seen = A.seen; for (const k in P) { if (seen.includes(k)) continue; const [x, z, r] = P[k]; if (Math.hypot(p.x - x, p.z - z) < r && A.found?.(k) !== false) seen.push(k); } const t = this.state.trail[A.id] ||= [], l = t[t.length - 1]; if (this.pl.mode === 'free' && (!l || Math.hypot(l[0] - p.x, l[1] - p.z) > 1.1)) { t.push([+p.x.toFixed(1), +p.z.toFixed(1)]); if (t.length > 420) t.shift(); } this.nearSomething = this.targets.some(q => (!q.on || q.on()) && this.dist(q.at ? q.at() : q.p) < 1.9); }
  camera(dt, live) { const c = this.cam, p = this.pl.p; if (this.mode === 'title') { this.titleT += dt; this.c3.rotation.order = 'YXZ'; if (this.area.title(dt, this.c3)) { this.c3.updateMatrixWorld(); return; } }
    c.update(dt, this.now, p, this.pl.face, this.pl.speed, this.input, live && !this.co ? true : live ? undefined : false); if (c.fix) { const k = c.fixK = Math.min(1, (c.fixK || 0) + dt * (c.fix.v || 1.5)), e = k * k * (3 - 2 * k), f = c.fix; this.c3.position.lerp(f.p, e); const m = (this.m4 ||= new THREE.Matrix4()).lookAt(this.c3.position, f.l, UP), q = (this.fq ||= new THREE.Quaternion()).setFromRotationMatrix(m); this.c3.quaternion.slerp(q, e); this.c3.updateMatrixWorld(); } const hide = !c.fix && c.cur < .72; this.nell.root.traverse(o => { if (o.isMesh) o.layers[hide ? 'disable' : 'enable'](0); }); }
  resize() { const w = innerWidth, h = innerHeight, d = Math.min(devicePixelRatio || 1, 2); this.r.setPixelRatio(d); this.r.setSize(w, h, false); this.aspect = w / h; this.c3.aspect = w / h; this.c3.fov = (w / h < .8 ? 66 : 50) + (this.cam.lens?.fov || 0); this.c3.updateProjectionMatrix(); this.post.lines = this.S.lines; this.post.size(Math.round(w * d), Math.round(h * d)); }
  render() { if (!this.area) return; const U = this.post.out.uniforms, h = this.nellHead.clone(); if (this.crawling) h.y -= .2; h.project(this.c3); U.uIris.value = this.iris; U.uIrisC.value.set(.5 + h.x * .5, .5 + h.y * .5); U.uFlat.value = this.S.reduced ? 1 : 0; look.uNell.value.copy(this.pl.p); this.fx.pts.material.uniforms.uH.value = this.post.rt.height; this.shadow.render(this.r, this.scene, this.pl.p); this.post.render(this.scene, this.c3, this.sky, this.inspect.k > .01 ? this.inspect : null); }
}
const DIM = new THREE.Color(.40, .33, .34);
export { ease };
