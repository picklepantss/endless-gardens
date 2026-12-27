// Checkpoints. Browser storage if we are allowed it, otherwise memory for as long as the page is open.
const KEY = 'lost-things.save.2', OLD = 'lost-things.garden.1', SET = 'lost-things.settings.1', mem = {};
const get = k => { try { const s = localStorage.getItem(k); if (s) return JSON.parse(s); } catch { } return mem[k] ? JSON.parse(mem[k]) : null; };
const put = (k, o) => { const s = JSON.stringify(o); mem[k] = s; try { localStorage.setItem(k, s); return true; } catch { return false; } };
const del = k => { delete mem[k]; try { localStorage.removeItem(k); } catch { } };
// what a kingdom remembers about you
export const fresh = () => ({ area: null, flags: {}, clues: [], places: {}, marks: [], trail: {}, seen: [], back: {}, pal: null, hour: 0, time: 0 });
// saves from when there was only a garden. everything found there stays found
export function fromGarden(s) {
  return { v: 2, area: 'garden', p: s.p, routes: s.routes, said: s.said, ...fresh(), flags: { prologue: 1, ...(s.flags || {}) }, clues: s.clues || [], places: { garden: s.places || [] }, marks: s.marks || [], trail: { garden: s.trail || [] }, seen: ['garden'], time: s.time || 0, hour: 1 };
}
export const Save = {
  load() { const s = get(KEY); if (s?.v === 2) return s; const o = get(OLD); return o?.v === 1 ? fromGarden(o) : null; },
  write: s => put(KEY, { v: 2, ...s }), clear() { del(KEY); del(OLD); }, settings: () => get(SET) || {}, writeSettings: s => put(SET, s)
};
// If a save, a bug or an earthquake leaves Nell somewhere she shouldn't be, the place itself says where she wakes up (Area.wake).
export const sound = p => !!p && ['x', 'z', 'f'].every(k => Number.isFinite(p[k]));
