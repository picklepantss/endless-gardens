import * as THREE from 'three';
const Q = new URLSearchParams(location.search), canvas = document.getElementById('view'), ui = document.getElementById('ui');
async function open() {
  if (Q.has('peek')) { (await import('./peek.js')).peek(canvas); return; }
  const wait = document.createElement('div'); wait.id = 'load'; wait.className = 'layer'; wait.innerHTML = '<i></i><p>Somebody is unlocking the garden.</p>'; ui.append(wait);
  const fail = t => { wait.querySelector('p').textContent = t; wait.querySelector('i').remove(); };
  let r; try { r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: Q.has('test') }); } catch { fail('This garden needs WebGL 2, and this browser is keeping it switched off. Try turning on hardware acceleration, or a different browser.'); return; }
  r.outputColorSpace = THREE.LinearSRGBColorSpace; r.autoClear = false; r.info.autoReset = false;
  const { load } = await import('./assets.js'), { Game } = await import('./game.js'), { SETTINGS } = await import('./ui.js'), { Save } = await import('./save.js');
  const js = n => fetch(new URL(`../data/${n}.json`, import.meta.url)).then(q => { if (!q.ok) throw new Error(n); return q.json(); });
  let A, data; try { const [a, routes, words, audio] = await Promise.all([load(r, p => wait.style.setProperty('--p', Math.round(p * 100) + '%')), js('routes'), js('words'), js('audio')]); A = a; data = { routes, words, audio }; } catch (e) { console.error(e); fail('Part of the garden didn’t arrive. Check the connection and reload the page.'); return; }
  const d = SETTINGS(), got = Save.settings(), S = { ...d, ...got, keys: { ...d.keys, ...(got.keys || {}) } }; const G = new Game(A, r, canvas, S, data, ui); G.resize(); addEventListener('resize', () => G.resize()); r.compile(G.scene, G.c3);
  document.addEventListener('visibilitychange', () => { if (document.hidden && G.mode === 'play') G.pauseGame(); }); addEventListener('pagehide', () => G.checkpoint()); document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement) { if (G.mode === 'play' && G.hadLock && !G.released && document.hasFocus()) G.pauseGame(); G.released = false; } G.hadLock = !!document.pointerLockElement; });
  window.claude?.hot?.snapshot?.(() => ({ save: Save.load() }));
  G.ui.showTitle(); wait.classList.add('gone'); setTimeout(() => wait.remove(), 1000);
  if (Q.has('test')) { window.G = G; window.THREE = THREE; G.tick(1 / 60); G.render(); window.READY = true; return; }      // tests turn the handle themselves
  let last = performance.now(), slow = 0; const step = now => { requestAnimationFrame(step); const raw = (now - last) / 1000, dt = Math.min(.05, raw); last = now; G.ui.pad(dt); r.info.reset(); G.tick(dt); G.render(); slow = raw > .030 && raw < .3 ? slow + 1 : Math.max(0, slow - 2); if (slow > 90 && G.post.lines > 480) { slow = 0; G.post.msaa = 0; G.post.lines = G.S.lines = G.post.lines > 720 ? 720 : 480; G.resize(); } }; requestAnimationFrame(step);
}
open();
