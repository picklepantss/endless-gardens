import * as THREE from 'three';
const Q = new URLSearchParams(location.search), canvas = document.getElementById('view'), ui = document.getElementById('ui'), wait = document.getElementById('load');
async function open() {
  if (Q.has('peek')) { wait.remove(); (await import('./peek.js')).peek(canvas, Q.get('area') || 'garden'); return; }
  const fail = t => { wait.classList.add('sorry'); wait.querySelector('p').textContent = t; };
  let r; try { r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: Q.has('test') }); } catch { fail('This kingdom needs WebGL 2, and this browser is keeping it switched off. Try turning on hardware acceleration, or a different browser.'); return; }
  r.outputColorSpace = THREE.LinearSRGBColorSpace; r.autoClear = false; r.info.autoReset = false;
  const { Assets } = await import('./assets.js'), { Game } = await import('./game.js'), { SETTINGS } = await import('./ui.js'), { Save } = await import('./save.js'), { FIRST } = await import('./areas/index.js');
  const js = n => fetch(new URL(`../data/${n}.json`, import.meta.url)).then(q => { if (!q.ok) throw new Error(n); return q.json(); }); if (Q.has('area')) Object.assign(FIRST, { id: Q.get('area'), flags: { knocker: 1 } });          // tests may begin anywhere
  let G; try { const A = new Assets(r); A.onProgress = p => wait.style.setProperty('--p', Math.round(p * 100) + '%'); const [core, routes, words, audio] = await Promise.all([A.core(), js('routes'), js('words/all'), js('audio')]);
    const d = SETTINGS(), got = Save.settings(), S = { ...d, ...got, keys: { ...d.keys, ...(got.keys || {}) } }; G = new Game(A, core, r, canvas, S, { routes, words, audio }, ui); G.resize(); await G.openTitle(); } catch (e) { console.error(e); fail('Part of the kingdom didn’t arrive. Check the connection and reload the page.'); return; }
  addEventListener('resize', () => G.resize()); r.compile(G.scene, G.c3);
  document.addEventListener('visibilitychange', () => { if (document.hidden && G.mode === 'play') G.pauseGame(); }); addEventListener('pagehide', () => G.checkpoint()); document.addEventListener('pointerlockchange', () => { if (!document.pointerLockElement) { if (G.mode === 'play' && G.hadLock && !G.released && document.hasFocus()) G.pauseGame(); G.released = false; } G.hadLock = !!document.pointerLockElement; });
  window.claude?.hot?.snapshot?.(() => ({ save: Save.load() })); G.ui.wait(null);
  if (Q.has('test')) { Object.defineProperty(window, 'G', { get() { if (/\/src\//.test(new Error().stack.split('\n')[2])) throw new ReferenceError('G is not defined (it only seems to be, in tests)'); return G; } }); window.THREE = THREE; G.tick(1 / 60); G.render(); window.READY = true; return; }      // tests turn the handle themselves
  let last = performance.now(), slow = 0; const step = now => { requestAnimationFrame(step); const raw = (now - last) / 1000; last = now; G.ui.pad(Math.min(.05, raw)); r.info.reset(); for (let left = Math.min(.15, raw), n = Math.ceil(left / .05) || 1, i = 0; i < n; i++) G.tick(left / n); G.render(); slow = raw > .030 && raw < .3 && G.mode === 'play' ? slow + 1 : Math.max(0, slow - 2); if (slow > 90 && G.post.lines > 480) { slow = 0; G.post.msaa = 0; G.post.lines = G.S.lines = G.post.lines > 720 ? 720 : 480; G.resize(); } }; requestAnimationFrame(step);
}
open();
