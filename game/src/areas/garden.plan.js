// Which side of the gate is which, and where to wake up. No rendering: node checks this file against the walls (tests/set.test.mjs).
import { sound } from '../save.js';
export const isPrivate = (x, z) => x < 6.95 && x > -13.6 && z < -.8;      // behind the gate, and inside the shed
export const SAFE = { public: { x: 0, z: 22.5, f: Math.PI }, private: { x: 5.08, z: -7.4, f: Math.PI } };
export function placeFor(p, routes) { if (!sound(p)) return { ...SAFE.public }; if (isPrivate(p.x, p.z) && !routes.joined('teaspoon')) return { ...SAFE.public }; return { x: p.x, y: p.y || 0, z: p.z, f: p.f }; }
