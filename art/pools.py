"""What lanterns and lit windows lay on the ground.
The bake knows about both, but only just, and a street at dusk is made of them. Every lamp gets a soft round pool; every lit window near enough
to the ground gets its own shape, glazing bars and all, lying on the cobbles in front of it, as if the lamp in the room stood a little way back from the glass.
The lit ground then warms the foot of whatever stands on it. place.py calls run() after a bake; `python pools.py borough` does only this step again, in a minute, over the last bake."""
import json, os, pickle, struct, sys
import numpy as np
UP = np.array([0, 0, 1.])
def sm(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def stopped(A, B, solid):
    """which of the lines from A (one point) to B (many) run into something solid. Whatever A itself stands in is let off"""
    hit = np.zeros(len(B), bool); d = B - A
    for c in solid:
        o = A[:2] - (c['x'], c['y']); z0, z1 = c['z0'], c['z1']
        with np.errstate(divide='ignore', invalid='ignore'):
            if c['t'] == 'b':
                k, s = np.cos(c['rot']), np.sin(c['rot']); a = np.array([o[0] * k + o[1] * s, -o[0] * s + o[1] * k]); e = np.stack([d[:, 0] * k + d[:, 1] * s, -d[:, 0] * s + d[:, 1] * k], 1); h = np.array([c['hw'], c['hd']])
                if (np.abs(a) < h + .12).all() and z0 - .1 < A[2] < z1 + .1: continue
                t0, t1 = (-h - a) / e, (h - a) / e; lo, hi = np.nanmax(np.minimum(t0, t1), 1), np.nanmin(np.maximum(t0, t1), 1)
            else:
                r = c['r']
                if o @ o < (r + .12) ** 2 and z0 - .1 < A[2] < z1 + .1: continue
                qa = (d[:, :2] ** 2).sum(1) + 1e-9; qb = (d[:, :2] * o).sum(1); q = qb * qb - qa * (o @ o - r * r); w = np.sqrt(np.maximum(q, 0)); lo, hi = np.where(q > 0, (-qb - w) / qa, 9), np.where(q > 0, (-qb + w) / qa, -9)
            tz0, tz1 = (z0 - A[2]) / d[:, 2], (z1 - A[2]) / d[:, 2]; lo = np.maximum(lo, np.minimum(tz0, tz1)); hi = np.minimum(hi, np.maximum(tz0, tz1))
        hit |= (hi > np.maximum(lo, 0)) & (lo < .985)
    return hit

def lay(n, X, Y, gh, lamps, panes, solid, lamp=2.2, spill=.4, beam=.8, reach=5.5, back=1.3, rise=.9, amber=(1, .86, .72), seed=3):
    """light on an n x n picture of the ground (its first row is the north). lamps: ((x, y, z), watts, colour, size). panes: (corner, corner along, corner up, a point in front, colour)"""
    amber = np.array(amber); m = n // 2; out = np.zeros((m, m, 3)); xs = X[0] + (np.arange(m) + .5) / m * (X[1] - X[0]); ys = Y[1] - (np.arange(m) + .5) / m * (Y[1] - Y[0]); rr = np.random.default_rng(seed)
    def patch(c, R):
        i = np.where(np.abs(xs - c[0]) < R)[0]; j = np.where(np.abs(ys - c[1]) < R)[0]
        if not len(i) or not len(j): return None
        gx, gy = np.meshgrid(xs[i], ys[j]); return (slice(j[0], j[-1] + 1), slice(i[0], i[-1] + 1)), gx.shape, np.stack([gx, gy, np.broadcast_to(gh(gx, gy), gx.shape) + .02], -1).reshape(-1, 3)
    near = lambda c, R: [q for q in solid if (q['x'] - c[0]) ** 2 + (q['y'] - c[1]) ** 2 < (R + (max(q['hw'], q['hd']) * 1.42 if q['t'] == 'b' else q['r'])) ** 2]
    for p, e, col, size in lamps:
        p = np.array(p, float); q = patch(p, reach)
        if q is None or not lamp: continue
        at, sh, G = q; S = near(p, reach); d = p - G; r2 = (d ** 2).sum(1); up = d[:, 2] > .15; f = np.where(up, d[:, 2] / np.sqrt(r2 + 1e-6), 0) / (r2 + .25) * sm(reach, reach * .45, np.sqrt(r2)); lit = np.zeros(len(G)); k = 5
        for _ in range(k): lit += ~stopped(p + rr.normal(0, .10, 3) * [1, 1, .5], G, S)
        out[at] += (np.outer(f * lit / k, col * amber) * lamp * e / 39.5).reshape(*sh, 3)
    for a, b, c, o, col in panes:
        a, b, c, o = (np.array(v, float) for v in (a, b, c, o)); W, H = np.linalg.norm(b - a), np.linalg.norm(c - a); d, u, n_ = (b - a) / W, (c - a) / H, o - a; n_ = n_ / np.linalg.norm(n_); mid = (b + c) / 2; R = reach + .6; q = patch(mid + n_ * R * .5 * [1, 1, 0], R * .8)
        if q is None or abs(n_[2]) > .5: continue
        at, sh, G = q; low = mid[2] - np.median(G[:, 2])
        if low > 6.5: continue
        col = np.array(col, float) * amber; s = (G - mid) @ n_; front = s > .03; src = mid + n_ * .22; S = near(mid, R * 1.5); L = mid - n_ * back + UP * rise; e = G - L; t = back / (back + np.maximum(s, 0)); hit = L + e * t[:, None]; U, V = (hit - mid) @ d / W, (hit - mid) @ u / H; w = .05 + .035 * s
        m1 = sm(.5 + w, .5 - w, np.abs(U)) * sm(.5 + w, .5 - w, np.abs(V)); bar = 1 - .62 * np.exp(-(U / (.035 + .012 * s)) ** 2) * sm(6, 2, s); bar = bar * (1 - .5 * np.exp(-(V / (.040 + .014 * s)) ** 2) * sm(6, 2, s)); r2 = (e ** 2).sum(1); I = m1 * bar * np.maximum(-e[:, 2], 0) / np.sqrt(r2) / r2 * beam * 14
        q2 = G - mid; rr2 = (q2 ** 2).sum(1); I2 = np.maximum(s, 0) / np.sqrt(rr2) * np.maximum(-q2[:, 2], 0) / np.sqrt(rr2) / (rr2 + .4) * spill * 2.2
        F = (I + I2) * front * W * H * sm(R * 1.15, R * .5, np.sqrt(rr2)); ok = F > 1e-4
        if not ok.any(): continue
        lit = np.zeros(ok.sum()); k = 3
        for i in range(k): lit += ~stopped(src + d * W * .3 * (i - 1), G[ok], S)
        F[ok] *= lit / k; out[at] += np.outer(F, col).reshape(*sh, 3)
    big = np.repeat(np.repeat(out, 2, 0), 2, 1); big = (big + np.roll(big, 1, 0) + np.roll(big, 1, 1) + np.roll(big, (1, 1), (0, 1))) / 4; o = np.zeros((n, n, 3)); o[:big.shape[0], :big.shape[1]] = big[:n, :n]; return o

def heights(h):
    a = np.array(h['h'], float).reshape(h['ny'], h['nx'])
    def f(x, y):
        u = np.clip((np.asarray(x, float) - h['x0']) / h['st'], 0, h['nx'] - 1.001); v = np.clip((np.asarray(y, float) - h['y0']) / h['st'], 0, h['ny'] - 1.001); i, j = u.astype(int), v.astype(int); u, v = u - i, v - j
        return (a[j, i] * (1 - u) + a[j, i + 1] * u) * (1 - v) + (a[j + 1, i] * (1 - u) + a[j + 1, i + 1] * u) * v
    return f

def bounce(src, dst, light, X, Y, gh, scale, dark, k=.55, tall=1.5, blur=.55, usual=(.36, .29, .28)):
    """warm the vertex colours of a freshly written .glb by the light lying on the ground beside them. Nothing but colours is touched, so the file keeps its shape"""
    from scipy.ndimage import gaussian_filter
    n = light.shape[0]; sx, sy = blur / (X[1] - X[0]) * n, blur / (Y[1] - Y[0]) * n; B = np.stack([gaussian_filter(light[..., i], (sy, sx)) for i in range(3)], -1); f = bytearray(open(src, 'rb').read()); jl = struct.unpack('<I', f[12:16])[0]; J = json.loads(bytes(f[20:20 + jl])); base = 28 + jl; up = {}
    for i, q in enumerate(J['nodes']):
        for c in q.get('children', []): up[c] = i
    for i, q in enumerate(J['nodes']):
        if 'mesh' not in q or q.get('name') in dark or q.get('name') == 'ground': continue
        off = np.zeros(3); j = i
        while j is not None: off = off + J['nodes'][j].get('translation', [0, 0, 0]); j = up.get(j)
        for pr in J['meshes'][q['mesh']]['primitives']:
            if J['materials'][pr['material']]['name'] == 'lamp': continue
            A, C = (J['accessors'][pr['attributes'][w]] for w in ('POSITION', 'COLOR_0')); oa, oc = (base + J['bufferViews'][w['bufferView']].get('byteOffset', 0) + w.get('byteOffset', 0) for w in (A, C)); assert A['componentType'] == 5126 and C['componentType'] == 5123 and C['type'] == 'VEC4'
            v = np.frombuffer(f, '<f4', A['count'] * 3, oa).reshape(-1, 3) + off; c = np.frombuffer(f, '<u2', C['count'] * 4, oc).reshape(-1, 4).copy(); x, y = v[:, 0], -v[:, 2]; ci = np.clip(((x - X[0]) / (X[1] - X[0]) * n).astype(int), 0, n - 1); ri = np.clip(((Y[1] - y) / (Y[1] - Y[0]) * n).astype(int), 0, n - 1); h = v[:, 1] - gh(x, y)
            rgb = c[:, :3] / 65535 * scale; g = B[ri, ci] * k * np.exp(-np.maximum(h, 0) / tall)[:, None] * (h > -.4)[:, None] / np.array(usual); g = g * (1 - .75 * sm(.35, 1.1, rgb.max(1)))[:, None]; c[:, :3] = np.clip(rgb * (1 + np.minimum(g, 1.6)) / scale * 65535, 0, 65535).astype(np.uint16); f[oc:oc + c.nbytes] = c.astype('<u2').tobytes()
    open(dst, 'wb').write(f)

def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def run(tmp, out, **more):
    """tmp: where the last bake left ground_raw.npy, raw.glb and pools.pkl. out: the place's folder in the game"""
    from PIL import Image
    d = pickle.load(open(f'{tmp}/pools.pkl', 'rb')); o = {**d['opts'], **more}; tint, bk = o.pop('tint', 1.), o.pop('bounce', {}); LM = np.load(f'{tmp}/ground_raw.npy').astype(float); gh = heights(d['h']); light = lay(len(LM), d['x'], d['y'], gh, d['lamps'], d['panes'], d['solid'], **o); LM = LM * tint + light
    Image.fromarray((srgb(LM / d['scale']) * 255 + .5).astype(np.uint8)).save(f'{out}/ground_light.webp', quality=94, method=5); bounce(f'{tmp}/raw.glb', f'{out}/{d["name"]}.glb', light, d['x'], d['y'], gh, d['scale'], d['dark'], **bk); print('pools:', len(d['lamps']), 'lamps,', len(d['panes']), 'lit windows; ground now', LM.mean().round(3), 'at most', LM.max().round(2), flush=True)
if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for n in sys.argv[1:]: run(f'{root}/art/preview/{n}', f'{root}/game/assets/{n}')
