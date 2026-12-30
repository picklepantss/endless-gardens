// A place as the game understands it: upright boxes and cylinders, a height field, and any water. A box marked cam is only there for the camera.
export class World {
  constructor(L) { this.L = L; this.list = L.colliders.map((c, i) => ({ ...c, i, ca: Math.cos(c.a || 0), sa: Math.sin(c.a || 0), on: true })); this.H = L.height; this.ponds = L.ponds || (L.pond ? [L.pond] : []); }
  // a bank too steep to walk up, for somebody going that way (a unit's length). anything lower than her knee is only a bump
  steep(x, z, dx, dz) { return this.ground(x + dx * .3, z + dz * .3) - this.ground(x - dx * .15, z - dz * .15) > .62; }
  byId(id) { return this.list.find(c => c.id === id); }
  add(c) { const o = { on: true, ca: Math.cos(c.a || 0), sa: Math.sin(c.a || 0), ...c, i: this.list.length }; this.list.push(o); return o; }
  ground(x, z) { const H = this.H, fx = Math.min(Math.max((x - H.x0) / H.st, 0), H.nx - 1.001), fy = Math.min(Math.max((-z - H.y0) / H.st, 0), H.ny - 1.001), i = fx | 0, j = fy | 0, u = fx - i, v = fy - j, k = j * H.nx + i, h = H.h;
    return (h[k] * (1 - u) + h[k + 1] * u) * (1 - v) + (h[k + H.nx] * (1 - u) + h[k + H.nx + 1] * u) * v; }
  // something only the camera should keep out of: a thin upright panel from a to b (x, z), between two heights
  veil(ax, az, bx, bz, z0, z1, hd = .05) { return this.add({ t: 'b', cam: 1, x: (ax + bx) / 2, z: (az + bz) / 2, hw: Math.hypot(bx - ax, bz - az) / 2, hd, a: Math.atan2(az - bz, bx - ax), z0, z1, m: 'canvas', id: 'veil' }); }
  // plan axes: a collider turned by a in plan has its long axis along (cos a, -sin a) in x,z
  local(c, x, z) { const dx = x - c.x, dz = z - c.z; return [dx * c.ca - dz * c.sa, dx * c.sa + dz * c.ca]; }
  inside(c, x, z, pad = 0) { if (c.t === 'c') return Math.hypot(x - c.x, z - c.z) < c.r + pad; const [u, v] = this.local(c, x, z); return Math.abs(u) < c.hw + pad && Math.abs(v) < c.hd + pad; }
  floor(x, z, y, step = .36, pad = .1) { let f = this.ground(x, z), on = null; for (const c of this.list) if (c.on && !c.cam && c.z1 <= y + step && c.z1 > f && this.inside(c, x, z, pad)) { f = c.z1; on = c; } this.under = on; return f; }
  resolve(p, r, step = .36, tall = 1.35) { const hits = [];
    for (let it = 0; it < 3; it++) for (const c of this.list) { if (!c.on || c.cam || c.z1 <= p.y + step || c.z0 >= p.y + tall) continue;
      if (c.t === 'c') { const dx = p.x - c.x, dz = p.z - c.z, d = Math.hypot(dx, dz), m = c.r + r; if (d < m) { const n = d > 1e-4 ? [dx / d, dz / d] : [1, 0]; p.x = c.x + n[0] * m; p.z = c.z + n[1] * m; hits.push({ c, nx: n[0], nz: n[1] }); } continue; }
      const [u, v] = this.local(c, p.x, p.z), qx = Math.min(Math.max(u, -c.hw), c.hw), qz = Math.min(Math.max(v, -c.hd), c.hd); let du = u - qx, dv = v - qz, d = Math.hypot(du, dv);
      if (d >= r) continue; let nu, nv, push;
      if (d > 1e-5) { nu = du / d; nv = dv / d; push = r - d; } else { const ex = c.hw - Math.abs(u), ez = c.hd - Math.abs(v); if (ex < ez) { nu = Math.sign(u) || 1; nv = 0; push = ex + r; } else { nu = 0; nv = Math.sign(v) || 1; push = ez + r; } }
      const nx = nu * c.ca + nv * c.sa, nz = -nu * c.sa + nv * c.ca; p.x += nx * push; p.z += nz * push; hits.push({ c, nx, nz }); }
    for (const [px, pz, a, b] of this.ponds) { const ex = (p.x - px) / a, ez = (p.z - pz) / b, q = Math.hypot(ex, ez); if (q < 1.03) { const k = 1.03 / (q || 1e-3); p.x = px + ex * k * a; p.z = pz + ez * k * b; hits.push({ c: { m: 'water', id: 'pond' }, nx: ex, nz: ez }); } }
    const B = this.L.bounds; p.x = Math.min(Math.max(p.x, B[0] + 1), B[1] - 1); p.z = Math.min(Math.max(p.z, -B[3] + 1), -B[2] - 1); return hits; }
  // nearest solid thing along a ray. rad fattens everything, for cameras; and only the camera (eye) minds shutters, washing and signs
  ray(o, d, max, rad = 0, skip = null, eye = false) { let best = null, bt = max;
    for (const c of this.list) { if (!c.on || (c.cam && !eye) || (skip && skip(c))) continue; let t0 = 0, t1 = bt, n = null; const lo = c.z0 - rad, hi = c.z1 + rad;
      const slab = (p, v, a, b, ax) => { if (Math.abs(v) < 1e-7) return p >= a && p <= b; let q0 = (a - p) / v, q1 = (b - p) / v; if (q0 > q1) [q0, q1] = [q1, q0]; if (q0 > t0) { t0 = q0; n = ax; } if (q1 < t1) t1 = q1; return t0 <= t1; };
      if (!slab(o.y, d.y, lo, hi, 'y')) continue;
      if (c.t === 'c') { const ox = o.x - c.x, oz = o.z - c.z, R = c.r + rad, A = d.x * d.x + d.z * d.z, Bq = ox * d.x + oz * d.z, C = ox * ox + oz * oz - R * R; if (A < 1e-9) { if (C > 0) continue; } else { const D = Bq * Bq - A * C; if (D < 0) continue; const s = Math.sqrt(D), a = (-Bq - s) / A, b = (-Bq + s) / A; if (a > t0) { t0 = a; n = 'r'; } t1 = Math.min(t1, b); if (t0 > t1) continue; } }
      else { const [u, v] = this.local(c, o.x, o.z), du = d.x * c.ca - d.z * c.sa, dv = d.x * c.sa + d.z * c.ca; if (!slab(u, du, -c.hw - rad, c.hw + rad, 'u') || !slab(v, dv, -c.hd - rad, c.hd + rad, 'v')) continue; if (n === 'u') n = { u: -Math.sign(du), v: 0 }; else if (n === 'v') n = { u: 0, v: -Math.sign(dv) }; }
      if (t0 < bt && t1 >= t0) { let nx = 0, ny = 0, nz = 0; if (n === 'y') ny = -Math.sign(d.y); else if (n === 'r') { nx = (o.x + d.x * t0 - c.x) / (c.r + rad); nz = (o.z + d.z * t0 - c.z) / (c.r + rad); } else if (n) { nx = n.u * c.ca + n.v * c.sa; nz = -n.u * c.sa + n.v * c.ca; } bt = t0; best = { c, t: t0, x: o.x + d.x * t0, y: o.y + d.y * t0, z: o.z + d.z * t0, nx, ny, nz, inside: !n }; } }
    return best; }
}
