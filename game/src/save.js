// Checkpoints. Browser storage if we are allowed it, otherwise memory for as long as the page is open.
const KEY = 'lost-things.garden.1', SET = 'lost-things.settings.1', mem = {};
const get = k => { try { const s = localStorage.getItem(k); if (s) return JSON.parse(s); } catch { } return mem[k] ? JSON.parse(mem[k]) : null; };
const put = (k, o) => { const s = JSON.stringify(o); mem[k] = s; try { localStorage.setItem(k, s); return true; } catch { return false; } };
const del = k => { delete mem[k]; try { localStorage.removeItem(k); } catch { } };
export const Save = { load: () => { const s = get(KEY); return s && s.v === 1 ? s : null; }, write: s => put(KEY, { v: 1, ...s }), clear: () => del(KEY), settings: () => get(SET) || {}, writeSettings: s => put(SET, s) };
export const isPrivate = (x, z) => x < 6.95 && x > -13.6 && z < -.8;      // behind the gate, and inside the shed. tests/set.test.mjs checks this line against the walls
// If a save, a bug or an earthquake leaves Nell somewhere she shouldn't be, this is where she wakes up.
export const SAFE = { public: { x: 0, z: 22.5, f: Math.PI }, private: { x: 5.08, z: -7.4, f: Math.PI } };
export function placeFor(save, routes) {
  if (!save?.p || !['x', 'z', 'f'].every(k => Number.isFinite(save.p[k]))) return { ...SAFE.public };
  const inside = isPrivate(save.p.x, save.p.z); if (inside && !routes.joined('teaspoon')) return { ...SAFE.public }; return { x: save.p.x, y: save.p.y || 0, z: save.p.z, f: save.p.f };
}
