// The photographs in docs/shots.   node tests/shots.mjs [name or number …]      SIZE=640x360 for a quick look, OUT=folder to put them somewhere else
// Each is the real game, stopped: where she stands, what has already happened, and where the camera was put. None of them gives anything away.
import path from 'path'; import fs from 'fs'; import { fileURLToPath } from 'url'; import { stage } from './stage.mjs';
const OUT = process.env.OUT || path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'docs', 'shots'), [W, H] = (process.env.SIZE || '1280x720').split('x').map(Number), want = process.argv.slice(2), J = JSON.stringify, PI = Math.PI;
const GONE = { knocker: 1, tray: 1, arrived: 1, gap: 1, linen: 1 }, TOWN = { ...GONE, ma_door: 1, ma_yard: 1, ma_stairs: 1, ma_town: 1, bo_in: 1, bo_open: 1 };
const SHOTS = [
  { n: '1-the-last-friday-of-summer', area: 'street', nell: [15.4, 1.5, -PI / 2 + .1], view: [17.7, 1.35, 3.1, 6, 2.35, -.9, 50] },
  { n: '2-mind-the-clock', area: 'shop', at: 'start', run: 3, view: [1.5, 1.45, -.4, -.3, 1.25, -3.4, 50] },
  { n: '3-please-shut-the-gate', area: 'garden', flags: { knocker: 1 }, nell: [-2.1, 3.3, PI - .35], run: 2, view: [-3.6, 1.25, 6.2, -1.6, 1.95, 0, 56] },
  { n: '4-whose-idea-was-this', area: 'maze', flags: { ...GONE, ma_door: 1, ma_yard: 1 }, pal: 'pell', nell: [-8.0, -15.4, PI + .5], run: 2, view: [-6.5, 1.35, -12.9, -10.5, 2.5, -21, 58] },
  { n: '5-the-crooked-borough', area: 'borough', flags: TOWN, pal: 'pell', nell: [.2, 2.7, PI + .25], pell: [-.95, 1.9, PI - .3], run: 3, view: [-1.9, 1.65, 7.4, 1.6, 3.6, -10, 50] },
  { n: '6-look-under-a', area: 'archive', flags: { ...TOWN, bo_gap: 1, bo_loft: 1, ar_in: 1 }, nell: [2.6, -2.9, PI * 1.05], run: 2, view: [4.7, 1.0, .4, -3.2, 5.2, -5.4, 66] },
  { n: '7-the-valley-of-bells', area: 'valley', flags: { ...TOWN, bo_road: 1, va_in: 1 }, clues: ['registry'], pal: 'brindle', nell: [5.2, 5.4, 1.75], run: 2, view: [-1.2, 4.15, 8.0, 26, 2.6, -2.5, 50] },
  { n: '8-number-nine', area: 'tram', at: 'valley', flags: { ...TOWN, va_in: 1, tr_in: 1, morrow: 1, nine: 1, thimble: 1 }, clues: ['registry'], run: 4, js: 'for (let i = 0; i < 110; i++) { G.area.crew.morrow.taskLook = new THREE.Vector3(-.3, 2.1, -.6); G.tick(1 / 60); } G.talk.stop(); G.ui.pencil(null); G.area.title(1/60, G.c3)' },
  { n: '9-nobody-finished-it', area: 'palace', flags: { ...TOWN, va_in: 1, morrow: 1, nine: 1, thimble: 1, faces: 1, pa_in: 1 }, clues: ['registry'], pal: 'pell', nell: [1.6, 15.2, PI + .2], run: 2, view: [4.4, .75, 17.2, -1.2, 2.9, 8.6, 50] },
  { n: '10-something-for-the-fire', area: 'sea', flags: { ...TOWN, morrow: 1, nine: 1, thimble: 1, faces: 1, pa_in: 1, se_in: 1 }, clues: ['registry', 'notice'], nell: [-5.75, 8.9, .15], run: 3, view: [-3.0, 1.7, 5.2, -6.9, 2.75, 16, 54] }
];
for (const q of SHOTS) { const num = q.n.split('-')[0]; if (want.length && !want.includes(num) && !want.includes(q.n)) continue;
  const s = await stage({ w: W, h: H, dpr: process.env.SIZE ? 1 : 2, area: q.area, settings: { mute: true } });
  await s.ev(`G.play(false).then(async () => { const S = G.state; for (const k in S.flags) delete S.flags[k]; Object.assign(S.flags, ${J(q.flags || {})}); S.clues.push(...${J(q.clues || [])}); S.pal = ${J(q.pal || null)}; await G.raise(${J(q.area)}); G.talk.stop(); G.tasks.length = 0; G.co = null; const w = G.area.spot(${J(q.at || 'start')}); G.pl.place(w.x, w.z, w.f || 0, w.y); ${q.nell ? `G.pl.place(${q.nell.join(', ')});` : ''} G.cam.snap(G.pl.p, G.pl.face + Math.PI); G.settleIn(); G.pl.mode = 'free'; G.pals.seat(); G.hints.move = G.hints.map = G.hints.knock = 0; G.iris = G.irisTo = 0; window.OK = 1; }).catch(e => { console.error(String(e.stack || e)); }); 0`);
  for (let i = 0; !(await s.ev('!!window.OK')) && i < 400 && !s.errors.length; i++) await new Promise(r => setTimeout(r, 100));
  await s.ev(`T.run(${q.run || 1.5}); G.ui.pencil(null); G.talk.stop(); G.iris = G.irisTo = 0; ${q.pell ? `{ const g = G.pals.g; g.run?.(null); g.put(${q.pell.join(', ')}); G.tick(1 / 60); }` : ''} ${q.view ? `T.view(${q.view.join(', ')});` : ''} ${q.js || ''}; G.c3.updateMatrixWorld(); 0`);
  await s.p.addStyleTag({ content: '#ui > *, #hud, #touch { visibility: hidden !important }' }); await s.ev('G.render()'); fs.mkdirSync(OUT, { recursive: true }); await s.p.screenshot({ path: path.join(OUT, q.n + '.jpg'), type: 'jpeg', quality: 86 }); console.log((s.errors.length ? 'ERR ' + s.errors[0].slice(0, 300) : 'ok  ') + ' ' + q.n); await s.close(); }
