"""The old walls. Fitted blocks, crooked spires, climbing blossom, roots, and holes that somebody is looking out of.
Runs inside world.py, on top of setkit.py."""
from setkit import *
HM = np.load(TEX + '/_oldstone_h.npy'); USC = .36            # the same blocks as the painted texture, so evening light falls into the real joints
MOSSY, SAND, ROOTC = hexc('#8c8440'), hexc('#d9b27a'), hexc('#b08c62') * 1.25
def relief(u, v): n = HM.shape[0]; return HM[(((1 - v) % 1) * n).astype(int) % n, ((u % 1) * n).astype(int) % n]
def wob3(P, a, f=.9, s=0):
    """smooth wander in all three directions; depends only on where you are, so corners stay shut"""
    return np.stack([n3(P, f, s), n3(P + 11.3, f, s + 2), n3(P + 23.9, f, s + 5)], -1) * a
def topline(L, h, rag, seed, notch=()):
    """blocks go missing from the top of a wall one at a time"""
    r = np.random.default_rng(seed + 4000); xs, zs = [-1.], [h]; x = 0.;
    while x < L: w = r.uniform(.55, 1.25); z = h + rag * r.choice([-1.25, -.7, -.35, -.1, .1, .3, .65]); xs += [x + .03, x + w - .03]; zs += [z, z + r.normal(0, .05)]; x += w
    xs.append(L + 9); zs.append(h)
    def f(s):
        z = np.interp(s, xs, zs)
        for a, b, lo in notch: q = np.clip(np.minimum(s - a, b - s) / max((b - a) * .34, .1), 0, 1); z = np.minimum(z, np.where(q > 0, h + (lo - h) * np.floor(q * 5 + .5) / 5 + .12 * np.sin(s * 5), 99))
        return z
    return f
def block_wall(a, b, z0, h, thick, cell=.42, seed=0, rag=.3, notch=(), skip=(), batter=.03, uv=USC, amp=1., tint=(1, 1, 1)):
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; nr = np.array([-d[1], d[0]]); zt = topline(L, h, rag, seed, notch); V, F, U, C = [], [], [], []; k = 0; off = seed * .37
    ns = max(3, int(L / cell) + 1); nz = max(3, int(h / cell) + 1); nt = max(3, int(thick / max(cell, .4)) + 1); S = np.linspace(0, L, ns); T = np.linspace(-1, 1, nt); Zq = np.linspace(0, 1, nz)
    def put(s, t, zq, nrm, eu, ev, turn):
        nonlocal k
        z = zq * zt(s); w = thick / 2 - batter * np.clip(z, 0, 9); P = np.stack([a[0] + d[0] * s + nr[0] * t * w, a[1] + d[1] * s + nr[1] * t * w, z0 + z], -1)
        u, v = {'side': (s, z), 'end': (t * thick / 2, z), 'top': (s, t * thick / 2)}[nrm[0]]; u, v = u * uv + off, v * uv + off * .6
        N = nrm[1]; m = P.shape[0] * P.shape[1]; i = np.arange(P.shape[0])[:, None]; j = np.arange(P.shape[1])[None]; e = np.minimum(np.minimum(i, P.shape[0] - 1 - i), np.minimum(j, P.shape[1] - 1 - j)); keep = np.clip(e, 0, 1)
        P = P + wob3(P, .10 * amp, .8, seed) + N * ((relief(u, v) - .55) * .26 * amp * keep)[..., None]
        idx = np.arange(m).reshape(P.shape[:2]) + k; q = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); q = q[:, ::-1] if turn else q; uvv = np.stack([u, v], -1).reshape(-1, 2); V.append(P.reshape(-1, 3)); F.append(q); U.append(uvv[q - k]); k += m
        t_ = np.clip(z / max(h, .1), 0, 1); g = mix(np.array([.86, .74, .60]), np.array([1.12, 1.04, .92]), t_[..., None] ** .7) * (1 + .20 * n3(P, .45, seed + 9))[..., None]; g = mix(g, np.array([.80, .78, .42]), (np.clip(.62 - z / 1.3 + .5 * n3(P, .8, seed + 3), 0, 1) * .55)[..., None]); C.append((g * np.array(tint)).reshape(-1, 3))
    A, B = np.meshgrid(S, Zq, indexing='ij')
    if (1, 1) not in skip: put(A, np.ones_like(A), B, ('side', np.array([*nr, 0.])), 0, 0, True)
    if (1, -1) not in skip: put(A, -np.ones_like(A), B, ('side', np.array([*-nr, 0.])), 0, 0, False)
    A, B = np.meshgrid(T, Zq, indexing='ij')
    if (0, 1) not in skip: put(np.full_like(A, L), A, B, ('end', np.array([*d, 0.])), 0, 0, False)
    if (0, -1) not in skip: put(np.zeros_like(A), A, B, ('end', np.array([*-d, 0.])), 0, 0, True)
    A, B = np.meshgrid(S, T, indexing='ij'); put(A, B, np.ones_like(A), ('top', np.array([0, 0, 1.])), 0, 0, False)
    if z0 > 0: put(A, B, np.zeros_like(A), ('top', np.array([0, 0, -1.])), 0, 0, True)
    return (np.concatenate(V), np.concatenate(F), np.concatenate(U), np.concatenate(C)), zt

def chip(c, size, rot=None, col=(1, 1, 1), jit=.1, seed=0, seg=9, rings=6, uv=.6):
    """a cheap knocked-about stone: a ball that has been told to be a block"""
    v, f, u, _ = ball((0, 0, 0), (1, 1, 1), (1, 1, 1), seg, rings, rotm(.3, .2, .39)); m = np.abs(v).max(1, keepdims=True); v = v * (1 / m) ** .72 * .92; v = v * np.asarray(size) / 2; v = v + wob3(v, jit * min(size), 1.8 / max(size), seed)
    U = uv_box(v, f, uv) + (seed * .37) % 3; v = v if rot is None else v @ np.asarray(rot).T; return v + np.asarray(c, float), f, U, np.tile(np.asarray(col, float), (len(v), 1))
class Old:
    """everything below adds to one Kit"""
    def __init__(s, K, rnd): s.K = K; s.r = rnd; s.walls = []
    def wall(s, a, b, thick, h, name='st_wall', z0=0., seed=None, solid=True, shadow=True, skip=(), cell=.42, rag=.32, notch=(), caps=.5, spires=(), vines=0., grass=1., colh=None, amp=1., vside=(1, -1), **kw):
        K = s.K; r = s.r; seed = int(r.integers(999)) if seed is None else seed; g = name if shadow else name + '_ns'; K.group(g, shadow=shadow); part, zt = block_wall(a, b, z0, h, thick, cell, seed, rag, notch, skip, amp=amp); K.add(g, part, 'oldstone', True)
        o, d, n, L = frame2(a, b); c = o + d * L / 2; ang = math.atan2(d[1], d[0])
        if solid: K.box(c[0], c[1], L / 2 - .02, thick / 2, ang, -1, z0 + (colh or h), 'stone', wall=1, **kw)
        q = np.random.default_rng(seed + 70); x = q.uniform(.2, .9)
        while x < L - .4:                                         # loose coping stones, no two level
            if q.random() < caps: w = q.uniform(.5, .95); p = o + d * x; K.add(g, slab((p[0], p[1], z0 + float(zt(np.array(x))) + .07), (w, min(thick * q.uniform(.7, 1.02), 1.7), q.uniform(.22, .42)), .06, (2, 3, 2), rotm(q.normal(0, .07), q.normal(0, .10), ang + q.normal(0, .12)), np.array([1.08, 1.0, .88]) * q.uniform(.85, 1.1), .05, USC, int(seed + x * 9) % 97), 'oldstone', True)
            x += q.uniform(.75, 1.5)
        for a_, b_, lo in notch:                                  # what is left where a wall came down
            for x in np.arange(max(a_, .12), min(b_, L - .12), .30):
                e = float(zt(np.array(x))); 
                if e > h * .97 and q.random() < .6: continue
                w = q.uniform(.34, .62); p = o + d * x + n * q.normal(0, thick * .16); K.add(g, chip((p[0], p[1], z0 + e + .02), (w, w * q.uniform(.9, 1.4), w * q.uniform(.6, .95)), rotm(q.normal(0, .25), q.normal(0, .25), q.uniform(0, 3)), np.array([1.08, 1., .86]) * q.uniform(.85, 1.1), .12, int(seed + x * 31) % 97, 10, 7), 'oldstone', True)
        for sp in spires: x, hh, rr = sp[:3]; p = o + d * x; s.spire(p[0], p[1], z0 + float(zt(np.array(x))) - .5, hh + .5, rr, int(seed + x * 13), g=g)
        s.walls.append((a, b, thick, h, zt, z0))
        if vines:
            for sd in vside:
                if (1, -1 if sd > 0 else 1) in skip: continue
                for x in np.arange(q.uniform(.3, 1.4), L - .3, 2.3 / vines): s.vine(a, b, thick, x + q.normal(0, .4), sd, min(h, 5.5) * q.uniform(.55, 1.0), int(seed + x * 17) + (sd > 0), z0)
        return zt
    def spire(s, x, y, z, h, r, seed=0, lean=None, g='st_wall', ball_=None):
        """a stone finger, older than whatever it was pointing at"""
        q = np.random.default_rng(seed + 9000); lean = lean if lean is not None else (q.normal(0, .05), q.normal(0, .06)); a0 = q.uniform(0, TAU); ball_ = q.random() < .35 if ball_ is None else ball_
        prof = [(r * 1.30, 0), (r * 1.26, .10 * h), (r * 1.02, .13 * h), (r * .92, .30 * h), (r * .80, .48 * h), (r * .92, .51 * h), (r * .66, .545 * h), (r * .50, .72 * h), (r * .33, .88 * h), (r * .10, h)]
        if ball_: prof = prof[:8] + [(r * .46, .78 * h), (r * .20, .80 * h), (r * .42, .84 * h), (r * .52, .885 * h), (r * .40, .93 * h), (r * .13, .965 * h), (r * .03, 1.03 * h)]
        v, f, u, c = lathe((0, 0, 0), prof, (1, 1, 1), 8, (USC * 1.2, USC * 1.2), rfun=lambda a, t: 1 + .13 * np.cos(a * 2 + a0 + t * 2.2) + .09 * np.cos(a * 3 - a0) + .05 * np.cos(a * 5 + t * 9)); t = np.clip(v[:, 2:3] / h, 0, 1)
        v = v + wob3(v, r * .16, 1.6 / max(r, .25), seed) * (1 - t * .6); bend = np.array([q.normal(0, .06), q.normal(0, .05), 0]) * h; v = v + bend * t ** 2; v = v @ rotm(lean[0], lean[1], 0).T + [x, y, z]
        s.K.add(g, (v, f, u, mix(np.array([.92, .82, .66]), np.array([1.15, 1.05, .92]), t) * (1 + .15 * n3(v, .9, seed))[:, None]), 'oldstone', True)
    def rock(s, x, y, z, sz, seed, g='st_wall'):
        q = np.random.default_rng(seed); v, f, u, c = chip((0, 0, 0), (sz * q.uniform(.9, 1.5), sz * q.uniform(.7, 1.1), sz * q.uniform(.6, 1.05)), rotm(q.normal(0, .2), q.normal(0, .2), q.uniform(0, 3)), (1, 1, 1), .16, seed, 11, 7, USC * 1.5)
        s.K.add(g, (v + [x, y, z + sz * .26], f, u, np.array([1.02, .90, .72]) * q.uniform(.8, 1.1)), 'oldstone', True)
    def surf(s, a, b, thick, x, z, sd, off=.05):
        """a point on the face of a wall, sd=+1 the right-hand side of a->b"""
        o, d, n, L = frame2(a, b); p = o + d * x + n * sd * (thick / 2 - .03 * min(max(z, 0), 9) + off); return np.array([p[0], p[1], z])
    def vine(s, a, b, thick, x, sd, H, seed, z0=0., bloom=1.):
        q = np.random.default_rng(seed + 500); o, d, n, L = frame2(a, b); ang = math.atan2(d[1], d[0]); K = s.K; g = 'st_vine'
        def run(x, z, dirn, ln, r0, depth):
            P = []; st = .24
            for i in range(int(ln / st) + 1): P.append(s.surf(a, b, thick, min(max(x, .06), L - .06), z0 + z, sd, .055 + .04 * math.sin(i * 1.3 + seed))); dirn += q.normal(0, .30); dirn = max(-1.25, min(1.25, dirn * .93)); x += math.sin(dirn) * st; z += math.cos(dirn) * st
            if len(P) < 3: return
            m = len(P); K.add(g, tube(P, np.linspace(r0, r0 * .35, m), 5, ROOTC * q.uniform(.85, 1.25), (3, 1.2)), 'bark', True)
            for i in range(2, m, 2 if depth else 4):
                p = P[i]
                if q.random() < .72 * bloom * (.45 + p[2] / 3): K.card('c_bloom', p + np.array([*n * sd * .07, -.28]), q.uniform(.55, .95), q.uniform(.6, .95), ang + q.normal(0, .22), tint=np.ones(3) * q.uniform(.95, 1.2), sway=.18)
                if depth and q.random() < .40: run(x=float((p[:2] - o) @ d), z=p[2] - z0, dirn=q.choice([-1, 1]) * q.uniform(.6, 1.15), ln=ln * q.uniform(.25, .5), r0=r0 * .55, depth=depth - 1)
        run(x, .0, q.normal(0, .25), H, q.uniform(.035, .06), 1)
    def arch(s, P, w, hh, g, stones=True, col=(1, 1, 1), r=.10, seed=0):
        """surround of fitted stones for a round-topped hole. P(x, y, out)"""
        q = np.random.default_rng(seed + 31); hr = w / 2; nj, na = max(3, int((hh - hr) / (r * 2.3)) + 1), max(5, int(math.pi * hr / (r * 2.5))); js = [(hh - hr) * i / (nj - 1) for i in range(nj)]; pts = [(-hr, y) for y in js] + [(-hr * math.cos(t), hh - hr + hr * math.sin(t)) for t in np.linspace(.35, math.pi - .35, na)] + [(hr, y) for y in js[::-1]]
        for i, (x, y) in enumerate(pts): e = 1 + r * 1.1 / max(math.hypot(x, y - (hh - hr)), .05) if y > hh - hr else 1; X = P(x * e if y > hh - hr else x + math.copysign(r, x), (hh - hr) + (y - hh + hr) * e if y > hh - hr else y + .02, .02); s.K.add(g, chip(X, (r * q.uniform(2.1, 2.9), r * q.uniform(2.0, 2.8), r * q.uniform(2.0, 3.0)), rotm(*q.normal(0, .25, 3)), np.array([1.1, .98, .82]) * q.uniform(.8, 1.1), .10, i + seed, 8, 5), 'oldstone', True)
    def hole(s, a, b, thick, x, z, sd, w=.5, hh=.55, lit=False, eyes=True, seed=0):
        o, d, n, L = frame2(a, b); n3_ = np.array([*(n * sd), 0.]); rt = np.array([*(-d * sd), 0.]); c = s.surf(a, b, thick, x, z, sd, .14 - .02); K = s.K; hr = w / 2; P = lambda X, Y, q=0.: c + rt * X + np.array([0, 0, 1.]) * Y + n3_ * q
        ring = [(-hr, 0), (hr, 0), (hr, hh - hr)] + [(hr * math.cos(t), hh - hr + hr * math.sin(t)) for t in np.linspace(.4, math.pi - .4, 5)] + [(-hr, hh - hr)]; V = np.array([P(0, hh * .45)] + [P(*q) for q in ring]); m = len(ring); F = np.array([(0, i + 1, (i + 1) % m + 1) for i in range(m)]); grp = 'g_lamp' if lit else 'g_dark'; K.group(grp, light='none')
        cc = np.array([[1.5, 1.05, .62]] + [[1.05, .55, .26]] * m) if lit else np.tile(np.array([.0045, .0028, .0016]), (m + 1, 1)); K.add(grp, facing((V, F, np.zeros((m, 3, 2)), cc), n3_), 'lamp')
        g = K.group('st_hole'); s.arch(P, w, hh, g, seed=seed, r=.075 + w * .05); K.add(g, slab(P(0, -.05, .03), (w * 1.5, .22, .14) if abs(d[0]) > .5 else (.22, w * 1.5, .14), .04, (2, 2, 2), None, (1.1, .98, .82), .02, .6, seed), 'oldstone', True)
        if lit:
            for X in (-w * .16, w * .17): K.add('st_hole', tube([P(X, 0, .05), P(X + .01, hh * .5, .06), P(X, hh * .97, .05)], [.014] * 3, 5, hexc('#5a4030')), 'metal', True)
        elif eyes: K.anchors.setdefault('peeps', []).append(dict(p=P(0, hh * .42, .02).tolist(), n=n3_.tolist(), w=w, h=hh))
    def root(s, pts, r0, r1, g='st_vine', col=1., seg=7):
        P = np.array(pts, float); t = np.linspace(0, 1, len(P)); tt = np.linspace(0, 1, len(P) * 3); Q = np.stack([np.interp(tt, t, P[:, k]) for k in range(3)], -1); Q[1:-1] += wob3(Q, .07, 2.2, int(abs(P.sum()) * 7) % 50)[1:-1]
        s.K.add(g, tube(Q, r0 + (r1 - r0) * tt, seg, ROOTC * col, (1.2, .8), rfun=lambda a, u: 1 + .16 * np.cos(a * 3 + u * 9)), 'bark', True)
