"""The workshop every place is built in: ground, walls with holes in, crooked houses, rooms, stairs, shelves, and the lamp it is all lit by.
A place script says `from place import *`, puts things into the Kit `K`, fills in `P`, and calls finish()."""
import json, time, types, signs, oldstone, pools
from oldstone import *
from things import *
QUICK = os.environ.get('QUICK'); T0 = time.time()
def log(*a): print(f'[{time.time() - T0:6.1f}s]', *a, flush=True)
reset(); K = Kit(); UVS = signs.UV
WOODC, TEAL, CREAM, ROSE, BUT, TERRA, MOSS = [hexc(h) for h in ('#a8805c', '#6f8c72', '#ecd9b0', '#cc7468', '#f3cf8c', '#c8714d', '#8f8c50')]
GREY, IRON, BRASS, INK = hexc('#a08c70'), hexc('#54463a'), hexc('#e0a844'), hexc('#20130c'); STONE = np.array([1.0, .97, .94]); SILVER = hexc('#c2ae8c'); LEAD, UP = hexc('#7d7a70'), np.array([0, 0, 1.])
rnd = np.random.default_rng(77); O = Old(K, rnd); wall, spire, hole = O.wall, O.spire, O.hole; O_ROOT = ROOTC
# what a place has to say about itself
P = types.SimpleNamespace(name='', x=(-10, 10), y=(-10, 10), st=.5, see=.5, cuts=((), ()), gh=lambda x, y: np.zeros(np.broadcast(np.asarray(x), np.asarray(y)).shape), path=None, soil=None, tosun=None, sun=((1, .75, .48), 4.7, .035), fill=((-.32, .74, -.60), (1, .81, .62), .62, 1.5), env='sky_world', envk=1.75, envc=(1, .8, .6), least=(.160, .130, .096), leaf=(.19, .155, .115), lamps=[], panes=[], pools=None, lampk=30, hide=set(), dark=set(), lit=None, own=[], res=2048, at={}, ponds=[], extra={}, spare=(1.5, 1.35, 1.25), knobs={}, props=set(), groundc=(.34, .27, .15), scale=4., bounce=3, rough=1.1)
def gh(x, y): return P.gh(x, y)
def sunfrom(az, el): a, e = math.radians(az), math.radians(el); return np.array([math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)])
def at(name, x, y, f=None, z=None):
    """a named spot, for the game. f = compass bearing to face, degrees clockwise from north (+y)"""
    P.at[name] = dict(p=(x, y, float(gh(x, y)) if z is None else z), f=None if f is None else round(math.pi - math.radians(f), 3)); return x, y

# ==================================================================== boards, words, marks
def sign(g, n, c, w, h, right, up, back=WOODC, off=.012, frame=True):
    """lettered board; right/up are unit vectors as seen by the reader"""
    r, u = unit(right), unit(up); nrm = np.cross(r, u); c = np.array(c, float); (a, b, c2, d) = UVS[n]
    if frame: K.add(g, plank(c - r * (w / 2 + .02), c + r * (w / 2 + .02), h + .04, .022, nrm, back), 'wood')
    p = [c + r * sx * w / 2 + u * sy * h / 2 + nrm * off for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; K.add(g, quad(p, (1, 1, 1), ((a, b), (c2, b), (c2, d), (a, d))), 'signs')
def seg_dist(P_, pts):
    d = np.full(P_.shape[:-1], 1e9)
    for a, b in zip(pts[:-1], pts[1:]):
        a = np.array(a, float); ab = np.array(b, float) - a; t = np.clip((P_ - a) @ ab / (ab @ ab), 0, 1); d = np.minimum(d, np.linalg.norm(P_ - a - t[..., None] * ab, axis=-1))
    return d
STAMPS = {     # each pair of marks has its own little picture, a stroke or two in the stone
    'spoon': [[(-.009 + .0075 * math.sin(t * 3.0), .078 - .11 * t) for t in np.linspace(0, 1, 7)], [(-.003 + .020 * math.cos(t), -.055 + .027 * math.sin(t)) for t in np.linspace(0, TAU, 13)]],
    'bell': [[(.013 * math.cos(t), .062 + .013 * math.sin(t)) for t in np.linspace(0, TAU, 7)], [(-.045, -.045), (-.040, -.030), (-.030, -.005), (-.026, .025), (-.014, .046), (.014, .046), (.026, .025), (.030, -.005), (.040, -.030), (.045, -.045), (.0, -.050), (-.02, -.048), (-.045, -.045)]],
    'key': [[(0, .030), (0, -.075), (.022, -.075), (0, -.075), (0, -.052), (.018, -.052)], [(.026 * math.cos(t), .055 + .026 * math.sin(t)) for t in np.linspace(0, TAU, 13)]],
    'drawer': [[(-.045, -.045), (-.045, .045), (.045, .045), (.045, -.045), (-.045, -.045), (-.045, 0), (.045, 0)], [(.012 * math.cos(t), -.022 + .010 * math.sin(t)) for t in np.linspace(0, TAU, 13)]],
    'thimble': [[(-.034, -.050), (-.026, .030), (-.012, .055), (.012, .055), (.026, .030), (.034, -.050), (-.034, -.050)], [(-.030 + .060 * t, -.022 + .006 * math.sin(t * 9)) for t in np.linspace(0, 1, 13)]],
    'lantern': [[(-.024, .035), (-.034, -.045), (.034, -.045), (.024, .035), (-.024, .035)], [(.020 * math.cos(t), .055 + .018 * math.sin(t)) for t in np.linspace(-.6, math.pi + .6, 9)] ]}
def mark(name, c, right, up, col, rim=None, stamp='spoon'):
    """a worn oval, with a small picture in it. rim = separate node the game reveals"""
    r, u = unit(right), unit(up); n = np.cross(r, u); c = np.array(c, float); a, b = .092, .125; q = np.linspace(0, TAU, 25); Q = lambda x, y, z=0: c + r * x + u * y + n * z; S_ = [[Q(x, y, .007) for x, y in s] for s in STAMPS[stamp]]
    g = K.group(name + '_oval', c); V = np.vstack([[Q(0, 0, .004)], [Q(a * .6 * math.cos(t), b * .6 * math.sin(t), .004) for t in q[:-1]], [Q(a * math.cos(t), b * math.sin(t), .002) for t in q[:-1]]]); F = [(0, i + 1, (i + 1) % 24 + 1, (i + 1) % 24 + 1) for i in range(24)] + [(i + 1, i + 25, (i + 1) % 24 + 25, (i + 1) % 24 + 1) for i in range(24)]
    K.add(g, (V, np.array(F), V[np.array(F)][..., [0, 2]] * 3, np.vstack([[col * 1.25], [col * 1.2] * 24, [col * .8] * 24])), 'plaster', True)
    for s in S_: K.add(g, tube(s, [.0045] * len(s), 5, col * .35), 'plaster', True)
    g = K.group(name + '_rim', c, light='none'); K.add(g, tube([Q(a * 1.04 * math.cos(t), b * 1.04 * math.sin(t), .006) for t in q], [.0095] * 25, 7, BRASS * 1.25), 'metal', True); P.dark.add(name + '_rim')
    for s in S_: K.add(g, tube([p + n * .004 for p in s], [.005] * len(s), 5, BRASS * 1.4), 'metal', True)
    for t in np.linspace(0, TAU, 9)[:-1]: K.add(g, ball(Q(a * 1.22 * math.cos(t), b * 1.22 * math.sin(t), .006), .007, BRASS * 1.3, 6, 4), 'metal', True)
    K.anchors.setdefault('marks', {})[name] = dict(p=c.tolist(), n=n.tolist())

# ==================================================================== walls with holes in
def spans(L, cuts, cell): 
    e = np.unique(np.round(np.concatenate([[0, L], [q for q in cuts if 0 < q < L]]), 4)); return np.concatenate([np.linspace(a, b, max(1, int(round((b - a) / cell))) + 1)[:-1] for a, b in zip(e[:-1], e[1:])] + [[L]])
def pierced(g, a, b, z0, z1, holes=(), thick=.24, mat=('plaster', 'plaster'), col=((1, 1, 1), (1, 1, 1)), uv=(.5, .5), cell=.6, reveal=None, wob=.012, solid=True, id=None, top=True, ends=(False, False), dado=None, seed=0, lean=(0., 0.), zmax=None, m='wood', shade=(.80, 1.06), only=None, **kw):
    """a wall from a to b, seen from its right-hand side first (as a walks to b). holes: (s0, s1, z0, z1[, 'door'|'window'|'open'|'arch']). Returns the mapping (s, z, out) -> xyz"""
    o, d, n, L = frame2(a, b); H = z1 - z0; hs = [(*h[:4], h[4] if len(h) > 4 else ('door' if h[2] <= z0 + .03 else 'window')) for h in holes]; S = spans(L, [q for h in hs for q in h[:2]], cell); Z = z0 + spans(H, [q - z0 for h in hs for q in h[2:4]], cell); rv = reveal if reveal is not None else (mat[0], col[0])
    def pos(s, z, out): lz = (z - z0); q = o + d * s + n * (out + lean[0] * lz) + d * lean[1] * lz; return np.array([q[0], q[1], z])
    def face(side):
        G = np.array([[pos(s, z, side * thick / 2) for s in S] for z in Z]); w = n3(G.reshape(-1, 3), .9, seed + 3).reshape(G.shape[:2]) * wob; G[..., :2] += (n * side)[None, None] * w[..., None]; ns, nz = len(S), len(Z); idx = np.arange(ns * nz).reshape(nz, ns); F, U = [], []; k = uv[0 if side > 0 else 1]; off = seed * .37
        for i in range(nz - 1):
            for j in range(ns - 1):
                sm, zm = (S[j] + S[j + 1]) / 2, (Z[i] + Z[i + 1]) / 2
                if any(h[0] < sm < h[1] and h[2] < zm < h[3] for h in hs): continue
                F.append((idx[i, j], idx[i, j + 1], idx[i + 1, j + 1], idx[i + 1, j])); U.append([((S[q] if side > 0 else -S[q]) * k + off, (Z[p] - z0) * k) for p, q in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))])
        c = np.asarray(col[0 if side > 0 else 1], float); V = G.reshape(-1, 3); t = np.clip((V[:, 2] - z0) / max(H, .1), 0, 1)[:, None]; C = c * (shade[0] + (shade[1] - shade[0]) * t ** .7) * (1 + .09 * n3(V, .55, seed + 9))[:, None]
        if dado: hd, cd = dado; C = np.where((V[:, 2] < z0 + hd)[:, None], np.asarray(cd, float) * (1 + .09 * n3(V, .55, seed + 9))[:, None], C)
        K.add(g, facing((V, np.array(F), np.array(U), C), [*(n * side), 0]), mat[0 if side > 0 else 1])
    for side in (1, -1):
        if only is None or only == side: face(side)
    edge = lambda p4, nn, c=None: K.add(g, facing(quad(p4, rv[1] if c is None else c, [(0, 0), (np.linalg.norm(np.subtract(p4[1], p4[0])) * .5, 0), (np.linalg.norm(np.subtract(p4[1], p4[0])) * .5, np.linalg.norm(np.subtract(p4[2], p4[1])) * .5), (0, np.linalg.norm(np.subtract(p4[2], p4[1])) * .5)]), nn), rv[0]); t2 = thick / 2
    for s0, s1, h0, h1, _ in hs:
        for s, q in ((s0, 1), (s1, -1)):
            if 0 < s < L: edge([pos(s, h0, -t2), pos(s, h0, t2), pos(s, h1, t2), pos(s, h1, -t2)], [*(d * q), 0])
        if h1 < z1: edge([pos(s0, h1, -t2), pos(s0, h1, t2), pos(s1, h1, t2), pos(s1, h1, -t2)], (0, 0, -1))
        if h0 > z0 + .03: edge([pos(s0, h0, -t2), pos(s0, h0, t2), pos(s1, h0, t2), pos(s1, h0, -t2)], (0, 0, 1))
    if top: edge([pos(0, z1, -t2), pos(0, z1, t2), pos(L, z1, t2), pos(L, z1, -t2)], (0, 0, 1))
    for e, s, q in ((ends[0], 0, -1), (ends[1], L, 1)):
        if e: edge([pos(s, z0, -t2), pos(s, z0, t2), pos(s, z1, t2), pos(s, z1, -t2)], [*(d * q), 0], col[0])
    if solid:
        ang = math.atan2(d[1], d[0]); ds = sorted([h for h in hs if h[4] in ('door', 'open', 'arch')]); x = 0.; cb = lambda s0, s1, za, zb, **q: s1 - s0 > .02 and K.box(*(o + d * (s0 + s1) / 2), (s1 - s0) / 2, t2, ang, za, zb, m, **({'id': id} if id else {}), **kw, **q); zt = z1 if zmax is None else zmax
        for h in ds: cb(x, h[0], z0 - (.6 if z0 < .5 else 0), zt); h[3] < z1 - .05 and cb(h[0], h[1], h[3], zt); h[2] > z0 + .03 and cb(h[0], h[1], z0, h[2]); x = h[1]
        cb(x, L, z0 - (.6 if z0 < .5 else 0), zt)
    return pos
def pane(g, pos, s0, s1, z0, z1, col=TEAL, bars=(2, 2), lit=None, w=.055, out=0., glow='g_lamp', dim=1., curtain=None, side=1, frame=True, deep=.05, fw=.07):
    """a window in a pierced wall. lit: None = dark glass, else its glow. curtain: colour"""
    m = lambda s, z, q=0: pos(s, z, out + side * q); up = (0, 0, 1); n = unit(pos(s0, z0, 1) - pos(s0, z0, 0)) * side; L = s1 - s0; H = z1 - z0; K.group(glow, light='none')
    if lit is not None: P.panes.append((m(s0, z0), m(s1, z0), m(s0, z1), m(s0, z0) + n, tuple(np.asarray(lit, float) * dim)))
    if lit is not None: K.add(glow, facing(sheet(lambda u, v: m(s0 + L * u, z0 + H * v, -deep), 5, 5, lambda u, v: np.asarray(lit, float) * dim * (1.35 - .45 * abs(u - .5) - .5 * (1 - v))), n), 'lamp')
    else: K.add(g, facing(sheet(lambda u, v: m(s0 + L * u, z0 + H * v, -deep), 3, 3, lambda u, v: hexc('#4a3a30') * (1 + .8 * v)), n), 'glass')
    if curtain is not None:
        for q in (0, 1): K.add(g, facing(sheet(lambda u, v: m((s0 + u * L * (.30 - .10 * math.sin(v * 2.4))) if q == 0 else (s1 - u * L * (.30 - .10 * math.sin(v * 2.4))), z1 - v * H, -deep + .03 + .015 * math.sin(u * 20)), 8, 4, curtain, (.8, .9)), n), 'canvas')
    if frame:
        for s in (s0, s1): K.add(g, plank(m(s, z0 - fw / 2, 0), m(s, z1 + fw / 2, 0), fw, .06, n, col), 'wood')
        for z in (z0, z1): K.add(g, plank(m(s0, z, 0), m(s1, z, 0), fw, .06, n, col), 'wood')
    for i in range(1, bars[0]): K.add(g, plank(m(s0 + L * i / bars[0], z0, -.01), m(s0 + L * i / bars[0], z1, -.01), w * .7, .03, n, col, n=2), 'wood')
    for i in range(1, bars[1]): K.add(g, plank(m(s0, z0 + H * i / bars[1], -.01), m(s1, z0 + H * i / bars[1], -.01), w * .7, .03, n, col, n=2), 'wood')
def door(name, pos, s0, s1, z0, z1, col=TEAL, hinge=0, side=1, style='planks', out=0., light='bake', knob=True, lamp=None, hide=True):
    """a door in a pierced wall, as its own node, hinged at s0 (0) or s1 (1). side: which face is painted best. The game turns it"""
    s = s1 if hinge else s0; q = -1 if hinge else 1; W = s1 - s0 - .02; H = z1 - z0 - .02; n = unit(pos(s0, z0, 1) - pos(s0, z0, 0)); d = unit(pos(s1, z0, 0) - pos(s0, z0, 0)) * q; o = pos(s, z0, out) + d * .01; g = K.group(name, o, light=light); A_ = lambda x, z, y=0.: o + d * x + UP * (z + .01) + n * y; hide and P.hide.add(name); c = np.asarray(col, float)
    if style == 'planks':
        k = max(3, int(W / .17))
        for i in range(k): K.add(g, plank(A_((i + .5) * W / k, 0), A_((i + .5) * W / k, H), W / k - .006, .045, n, c), 'wood')
        for z in (.2, H * .52, H - .22):
            for sd in (1, -1): K.add(g, plank(A_(.03, z, sd * .035), A_(W - .03, z, sd * .035), .12, .025, n, c * .85), 'wood')
    else:                                                          # panelled; 'glass' has a window in its upper half
        for x in (.055, W - .055): K.add(g, plank(A_(x, 0), A_(x, H), .11, .045, n, c), 'wood')
        zs = (.10, H * .42, H - .06) if style == 'glass' else (.10, H * .34, H * .62, H - .06)
        for z in zs: K.add(g, plank(A_(.10, z), A_(W - .10, z), .14, .045, n, c * .97), 'wood')
        for i, (za, zb) in enumerate(zip(zs[:-1], zs[1:])):
            if style == 'glass' and i == 1:
                gg = g; K.add(gg, facing(sheet(lambda u, v: A_(.10 + (W - .20) * u, za + (zb - za) * v), 3, 4, np.asarray(lamp if lamp is not None else hexc('#5a4a3a'), float)), n), 'lamp' if lamp is not None else 'glass'); K.add(gg, facing(sheet(lambda u, v: A_(.10 + (W - .20) * u, za + (zb - za) * v, -.004), 3, 4, np.asarray(lamp if lamp is not None else hexc('#5a4a3a'), float)), -n), 'lamp' if lamp is not None else 'glass')
                for x in (.36, .64): K.add(g, plank(A_(W * x, za), A_(W * x, zb), .025, .035, n, c), 'wood')
                K.add(g, plank(A_(.1, (za + zb) / 2), A_(W - .1, (za + zb) / 2), .025, .035, n, c), 'wood')
            else:
                for xa, xb in ((.12, W / 2 - .04), (W / 2 + .04, W - .12)): K.add(g, slab(A_((xa + xb) / 2, (za + zb) / 2), np.abs(d) * (xb - xa) + np.abs(n) * .035 + UP * (zb - za - .10), .012, (2, 2, 2), None, c * 1.08, .001, .8, i), 'wood')
                K.add(g, plank(A_(W / 2, za), A_(W / 2, zb), .09, .045, n, c * .98), 'wood')
    if knob:
        for sd in (1, -1): K.add(g, ball(A_(W - .075, .98, sd * .065), (.028,) * 3, BRASS * 1.1, 9, 6), 'metal', True); K.add(g, tube([A_(W - .075, .98, sd * .02), A_(W - .075, .98, sd * .055)], [.024, .012], 8, BRASS), 'metal', True)
    P.at[name] = dict(p=(o + d * W / 2).tolist(), f=round(math.pi - math.atan2(n[0], n[1]), 3)); P.knobs[name] = dict(p=o.tolist(), d=[*d.tolist()], w=round(float(W), 3)); return A_
def casing(g, pos, s0, s1, z0, z1, col=WOODC, w=.10, sides=(1, -1), thick=.24, sill=False, hood=False):
    """the trim round a hole"""
    n = unit(pos(s0, z0, 1) - pos(s0, z0, 0))
    for sd in sides:
        q = sd * (thick / 2 + .012); K.add(g, plank(pos(s0 - w / 2, z0, q), pos(s0 - w / 2, z1 + w, q), w, .03, n, col), 'wood'); K.add(g, plank(pos(s1 + w / 2, z0, q), pos(s1 + w / 2, z1 + w, q), w, .03, n, col), 'wood'); K.add(g, plank(pos(s0 - w, z1 + w / 2, q * 1.02), pos(s1 + w, z1 + w / 2, q * 1.02), w * 1.1, .035, n, col * 1.04), 'wood')
        if sill: K.add(g, plank(pos(s0 - w * 1.4, z0 - .02, q + sd * .05), pos(s1 + w * 1.4, z0 - .02, q + sd * .05), .18, .05, UP, col * 1.05), 'wood')
        if hood and sd > 0: K.add(g, plank(pos(s0 - w * 1.8, z1 + w + .06, q + .10), pos(s1 + w * 1.8, z1 + w + .06, q + .10), .28, .04, unit(UP + n * .5), col * .9), 'wood')

# ==================================================================== roofs and crooked houses
SHING = [hexc(h) for h in ('#b06a4e', '#9a5f52', '#b58a5a', '#8c6a5c', '#a8764a', '#77705a')]
def roof(g, c, along, w, d, z, rh, over=.35, sag=.10, col=None, seed=0, tip=(0., 0.), bell=.22, thick=.09, ends=True, mat='shingle', hip=0., barge=None):
    """a pitched roof over a w (across) x d (along the ridge) box centred at c, eaves at z. tip: how far the ridge has wandered (along, across)"""
    q = np.random.default_rng(seed + 60); u = np.array([*unit(along), 0.]); v = np.array([u[1], -u[0], 0]); c = np.array([c[0], c[1], 0.]); col = SHING[q.integers(len(SHING))] * q.uniform(.9, 1.15) if col is None else np.asarray(col, float); D = d / 2 + over; Wd = w / 2 + over
    def top(s, t):                                                 # s along -1..1, t 0 eaves .. 1 ridge, side
        a = s * D * (1 - hip * t); x = Wd * (1 - t); zz = z - over * rh / (w / 2) * .55 + (rh + over * rh / (w / 2) * .55) * (t * (1 - bell) + bell * t ** 2.2); zz -= sag * (1 - s * s) * t * rh; return a, x, zz
    for sd in (1, -1):
        def fn(a, b): al, x, zz = top(a * 2 - 1, b); return c + u * (al + tip[0] * b ** 2) + v * (sd * x + tip[1] * b ** 2) + UP * (zz + .03 * math.sin(a * 17 + seed + b * 5) + .02 * math.sin(a * 41 + b * 23))
        ns, nt = max(5, int(d / .55) + 2), max(5, int(math.hypot(rh, w / 2) / .5) + 2); m = lambda a, b: col * (.86 + .22 * b + .10 * math.sin(a * 13 + seed) * math.sin(b * 9 + seed)); K.add(g, facing(sheet(fn, ns, nt, m, (d * .55, math.hypot(rh, w / 2) * .55)), v * sd + UP), mat, True)
        K.add(g, facing(sheet(lambda a, b: fn(a, b) - UP * thick - v * sd * .02, ns, 3, col * .45, (d * .5, 1)), -(v * sd + UP)), 'wood', True); K.add(g, facing(sheet(lambda a, b: fn(a, 0) - UP * thick * b, ns, 2, col * .7, (d * .5, .1)), v * sd), 'wood')
        for e in (0, 1):
            bc = WOODC * .75 if barge is None else np.asarray(barge, float); Pp = [fn(e, b) - UP * .06 + u * (1 if e else -1) * .02 for b in np.linspace(0, 1, 6)]; K.add(g, tube(Pp, [(.085, .025)] * 6, 6, bc, ex=UP), 'wood', True)
    K.add(g, tube([c + u * (top(s, 1)[0] + tip[0]) + v * tip[1] + UP * (top(s, 1)[2] + .03) for s in np.linspace(-1, 1, 6)], [.07] * 6, 7, col * .8), 'clay', True)
    if ends:
        for e in (-1, 1):                                          # the triangle of wall under each end
            pass
    return top
def timber(g, pos, L, z0, z1, col, seed=0, out=.13, posts=None, braces=True, w=.14, holes=()):
    """black-and-white work, by somebody who owned one saw"""
    q = np.random.default_rng(seed + 5); n = unit(pos(0, z0, 1) - pos(0, z0, 0)); B = lambda s0, a, s1, b, ww=w: K.add(g, plank(pos(s0, a, out), pos(s1, b, out), ww * q.uniform(.85, 1.15), .07, n, col, wob=.008), 'wood')
    for z in (z0 + .07, z1 - .07): B(-.04, z, L + .04, z + q.normal(0, .015), w * 1.2)
    xs = np.linspace(.07, L - .07, posts or max(2, int(L / 1.2) + 1)); free = lambda s, a, b: not any(h[0] - .05 < s < h[1] + .05 and h[2] < b and h[3] > a for h in holes)
    for i, x in enumerate(xs):
        if free(x, z0, z1): B(x, z0, x + q.normal(0, .02), z1)
        if braces and i < len(xs) - 1 and q.random() < .55:
            m, e = (x + xs[i + 1]) / 2, xs[i + 1]
            if not any(h[0] < e and h[1] > x for h in holes): (B(x + .05, z0 + .1, e - .05, z1 - .1, w * .8) if q.random() < .5 else B(x + .05, z1 - .1, e - .05, z0 + .1, w * .8))
def crooked(name, a, b, depth, floors, seed=0, wallc=None, mat='plaster', timberc=None, jetty=.22, lean=None, roofc=None, rh=None, gable=True, windows=None, doorat=None, doorname=None, doorc=None, shop=None, lit=.75, chim=True, solid=True, back=False, first=2.5, storey=2.15, sides=True, grp='st_house', cell=.8, shutters=.5, roofed=True, stone=.0, flank=None):
    """a house on a street. its front runs from a to b, seen from the right-hand side of a->b; it is `depth` deep and `floors` high, and it has settled.
    windows: {floor: [(s, w, h[, index])]}; doorat: s of the door centre.
    flank: {side: {floor: [(s, w, h[, lit])]}} for a side that people will see: beams, and windows (side 0 is a's end, measured from the back; 1 is b's, from the front). Returns {floor: pos}"""
    q = np.random.default_rng(seed + 300); o, d, n, L = frame2(a, b); g = K.group(grp); wc = np.asarray(wallc if wallc is not None else [CREAM, hexc('#d9b380'), hexc('#d99a78'), hexc('#c9b48a'), hexc('#c98f6a'), hexc('#b7b08a')][q.integers(6)], float) * q.uniform(.92, 1.08); tc = np.asarray(timberc if timberc is not None else [hexc('#5a3f2c'), hexc('#6b4a34'), hexc('#4a3a2e')][q.integers(3)], float)
    ln = (q.normal(0, .020), q.normal(0, .018)) if lean is None else lean; out = {}; z = 0.; ox = 0.; sh = 0.
    for f in range(floors):
        h = first if f == 0 else storey * q.uniform(.94, 1.06); j = 0 if f == 0 else jetty * q.uniform(.7, 1.2); ox += j; ex = min(.16, j * .7) if f else 0; A0 = o - d * (ex * f) + n * ox + d * sh; B0 = o + d * (L + ex * f) + n * ox + d * sh; Lf = L + 2 * ex * f; hs = []
        W = (windows or {}).get(f); dr = None
        if f == 0 and doorat is not None: dw, dh = .92, 2.02; hs.append((doorat - dw / 2, doorat + dw / 2, 0, dh, 'window')); dr = hs[0]
        if W is None: k = max(1, int(Lf / 1.75)); W = [((i + .5) * Lf / k + q.normal(0, .08), q.uniform(.62, .86), q.uniform(.80, 1.08)) for i in range(k)]; W = [w_ for w_ in W if dr is None or abs(w_[0] - doorat) > .95]
        wz = []
        for w_ in W: s, ww, hh = w_[:3]; zc = z + (1.42 if f == 0 else h * .52); wz.append((s - ww / 2, s + ww / 2, zc - hh / 2, zc + hh / 2, w_[3] if len(w_) > 3 else None)); hs.append((*wz[-1][:4], 'window'))
        mt = 'oldstone' if (f == 0 and q.random() < stone) else mat; pc = np.array([1., .95, .86]) if mt == 'oldstone' else wc * (1 if f else .94); pos = pierced(g, A0, B0, z, z + h, hs, .26, (mt, mt), (pc, pc), (.36 if mt == 'oldstone' else .5,) * 2, cell, solid=False, seed=int(q.integers(99)), lean=ln, only=1, top=False, wob=.03); out[f] = pos
        Dp = depth + ox
        for sd, (Aq, Bq) in enumerate(((o + d * (sh - ex * f) - n * depth, A0), (B0, o + d * (sh + L + ex * f) - n * depth))):
            if not sides: continue
            fw = (flank or {}).get(sd, {}).get(f); hq = [(w_[0] - w_[1] / 2, w_[0] + w_[1] / 2, z + h * .54 - w_[2] / 2, z + h * .54 + w_[2] / 2, 'window') for w_ in fw or ()]; sq = f * 7 + sd * 3 + seed
            ps = pierced(g, Aq, Bq, z, z + h, hq, .26, (mt, mt), (pc * .97,) * 2, (.36 if mt == 'oldstone' else .5,) * 2, max(cell, 1.), solid=False, seed=int(q.integers(99)), only=1, top=False, wob=.03, lean=(ln[1] * (-1 if sd == 0 else 1), ln[0] * (1 if sd == 0 else -1)))
            if fw is not None:
                timber(g, ps, float(np.linalg.norm(Bq - Aq)), z, z + h, tc, sq, holes=hq); qf = np.random.default_rng(sq)
                for w_, (s0, s1, h0, h1, _) in zip(fw, hq): on = len(w_) < 4 or w_[3]; pane(g, ps, s0, s1, h0, h1, tc * 1.15, (2, 2), np.array([1.35, .92, .50]) * qf.uniform(.8, 1.15) if on else None, out=.10, curtain=[ROSE, hexc('#b9a05c'), hexc('#d98a55'), TEAL, CREAM][qf.integers(5)] if on else None); casing(g, ps, s0, s1, h0, h1, tc, .09, (1,), .28, sill=True, hood=True)
            if f and ex * f > .01: so = d * (-1 if sd == 0 else 1); K.add(g, facing(quad([[*(Aq - so * (ex + .16)), z], [*(Bq - so * (ex + .16)), z], [*(Bq + so * .13), z], [*(Aq + so * .13), z]], tc * .7), (0, 0, -1)), 'wood')      # its feet, or the sky shows between the floors
        if back: pierced(g, o + d * (sh + L + ex * f) - n * depth, o + d * (sh - ex * f) - n * depth, z, z + h, (), .26, (mt, mt), (pc * .95,) * 2, (.5, .5), 1.1, solid=False, seed=3, only=1, top=False)
        if f and j > .05: K.add(g, facing(quad([[*(A0 - n * (j + .1)), z + .0], [*(B0 - n * (j + .1)), z + .0], [*(B0 + n * .13), z + .0], [*(A0 + n * .13), z + .0]], tc * .7), (0, 0, -1)), 'wood'); [K.add(g, plank([*(A0 + d * x - n * (j + .05)), z - .06], [*(A0 + d * x + n * .17), z - .06], .12, .13, UP, tc), 'wood') for x in np.arange(.15, Lf, .62)]
        if mt != 'oldstone' and mat == 'plaster': timber(g, pos, Lf, z, z + h, tc, int(q.integers(99)), holes=hs)
        for s0, s1, h0, h1, ix in wz:
            on = q.random() < lit; warm = np.array([1.35, .92, .50]) * q.uniform(.75, 1.15); cc = [ROSE, hexc('#b9a05c'), hexc('#d98a55'), TEAL, CREAM][q.integers(5)]; pane(g, pos, s0, s1, h0, h1, tc * 1.15 if q.random() < .5 else [TEAL, ROSE, hexc('#b9a05c')][q.integers(3)], (2, 2) if s1 - s0 < 1.1 else (3, 2), warm if on or ix is not None else None, out=.10, curtain=cc if on and ix is None else None); casing(g, pos, s0, s1, h0, h1, tc, .09, (1,), .28, sill=True, hood=q.random() < .4)
            if ix is not None: K.anchors.setdefault('windows', []).append(dict(i=ix, p=pos((s0 + s1) / 2, h0, .12).tolist(), n=[*n.tolist(), 0], w=s1 - s0, h=h1 - h0))
            if ix is not None or q.random() < shutters:
                sc = [TEAL, ROSE, hexc('#c9a45c'), hexc('#7a5a6a')][q.integers(4)]
                for x, e in ((-1, s0), (1, s1)):
                    hg = pos(e + x * .06, (h0 + h1) / 2, .17); gg = K.group(f'shut_{ix}_{"L" if x < 0 else "R"}', hg, extras=dict(side=x)) if ix is not None else g; an = .5 if ix is not None else q.uniform(.12, .5); dr_ = unit(np.array([*(d * x * math.cos(an) + n * math.sin(an)), 0])); ww = (s1 - s0) / 2; hh = h1 - h0; nn = np.cross(dr_, UP)
                    for k in range(3): K.add(gg, plank(hg + dr_ * ww * (k + .5) / 3 - UP * hh / 2, hg + dr_ * ww * (k + .5) / 3 + UP * hh / 2, ww / 3 - .006, .03, nn, sc), 'wood')
                    for y in (-.3, .3): K.add(gg, plank(hg + UP * y * hh + nn * .025, hg + dr_ * ww + UP * y * hh + nn * .025, .07, .02, nn, sc * .85), 'wood')
            if q.random() < .35 and f: bx = (s0 + s1) / 2; K.add(g, plank(pos(s0, h0 - .16, .28), pos(s1, h0 - .16, .28), .22, .20, UP, TERRA), 'clay'); [K.card(['c_fox', 'c_daisy', 'c_leaves'][q.integers(3)], pos(bx + (k - 1) * (s1 - s0) * .3, h0 - .10, .28), .5, .5, math.atan2(d[1], d[0]) + q.normal(0, .3)) for k in range(3)]
        if dr is not None:
            dc = np.asarray(doorc if doorc is not None else [TEAL, ROSE, hexc('#c9983c'), hexc('#7a5a6a')][q.integers(4)], float); casing(g, pos, dr[0], dr[1], 0, dr[3], tc, .11, (1,), .28, hood=True)
            if doorname: door(doorname, pos, dr[0], dr[1], 0, dr[3], dc, style='planks' if q.random() < .5 else 'panel', out=.02)
            else:
                k = 5; [K.add(g, plank(pos(dr[0] + (i + .5) * .92 / k, .02, .04), pos(dr[0] + (i + .5) * .92 / k, dr[3], .04), .18, .04, [*n, 0], dc), 'wood') for i in range(k)]; K.add(g, ball(pos(dr[1] - .10, 1.0, .10), .03, BRASS, 8, 6), 'metal', True)
            K.add(g, slab(pos(doorat, .06, .32), np.abs([*d, 0]) * 1.3 + np.abs([*n, 0]) * .45 + UP * .14, .03, (3, 2, 2), None, (1.02, .96, .86), .01, .5, seed), 'oldstone', True)
        z += h; sh += ln[1] * h; ox += ln[0] * h
    # the hat
    ex = min(.16, jetty * .7) * (floors - 1); rh = rh or L * q.uniform(.62, .95) * (1 if gable else .7); cen = o + d * (L / 2 + sh) + n * (ox - (depth + ox) / 2 + .0); wv = L + 2 * ex
    if roofed:
        if gable:
            tp = (q.normal(0, .12), q.normal(0, .22) * rh); roof(g, cen, n, wv, depth + ox, z, rh, .34, q.uniform(.02, .10), roofc, seed, tp); A0, B0 = o + d * (sh - ex) + n * ox, o + d * (sh + L + ex) + n * ox; apex = (A0 + B0) / 2 + d * tp[1] * -1 * 0; vv = np.array([n[1], -n[0]]); ap = [*(cen + n * (depth + ox) / 2 + vv * tp[1]), z + rh * .97]; T = [[*A0, z - .02], [*B0, z - .02], ap]
            rows = 6; tri = lambda u, v: mix(mix(np.array(T[0]), np.array(T[1]), u), np.array(T[2]), v) + np.array([*n, 0]) * .13; K.add(g, facing(sheet(tri, 5, rows, wc * .98, (wv * .5, rh * .5)), [*n, 0]), mat); mid = tri(.5, .36)
            if q.random() < lit: K.group('g_lamp', light='none'); r_ = .17; c_ = mid + np.array([*n, 0]) * .03; dd = np.array([*d, 0]); K.add('g_lamp', facing((np.vstack([[c_]] + [[c_ + dd * r_ * math.cos(t) + UP * r_ * 1.25 * math.sin(t)] for t in np.linspace(0, TAU, 11)[:-1]]), np.array([(0, i + 1, (i + 1) % 10 + 1) for i in range(10)]), np.zeros((10, 3, 2)), np.tile(np.array([1.2, .8, .42]), (11, 1))), [*n, 0]), 'lamp'); K.add(g, tube([c_ + dd * r_ * 1.08 * math.cos(t) + UP * r_ * 1.33 * math.sin(t) for t in np.linspace(0, TAU, 11)], [.035] * 11, 6, tc), 'wood', True)
            for s in (0, 1): K.add(g, plank(tri(s, 0) + np.array([*n, 0]) * .02, tri(s, .96) + np.array([*n, 0]) * .02, .14, .06, [*n, 0], tc), 'wood')
        else: roof(g, cen, d, depth + ox, wv, z, rh, .34, q.uniform(.03, .10), roofc, seed, (q.normal(0, .1), q.normal(0, .12)))
    if chim and roofed: x = q.uniform(.2, .8); p_ = o + d * L * x - n * depth * q.uniform(.35, .6); chimney(p_[0], p_[1], z + rh * .35, q.uniform(.75, 1.05))
    if solid: c = o + d * L / 2 - n * depth / 2; K.box(c[0], c[1], L / 2, depth / 2 + .13, math.atan2(d[1], d[0]), -1, z, 'wood', id=name)
    P.at[name] = dict(p=[*(o + d * (doorat if doorat is not None else L / 2)), 0], f=round(math.pi - math.atan2(n[0], n[1]), 3)); return out
def chimney(x, y, z, s=1., g='st_props'):
    lean = rotm(rnd.normal(0, .05), rnd.normal(0, .05), rnd.uniform(0, 1)); K.add(g, slab((x, y, z + .5 * s), (.8 * s, .6 * s, 1.5 * s), .05, (3, 3, 4), lean, hexc('#b9746a'), .02, .7, int(x * 7) % 50), 'clay')
    for q in (-.18, .16): K.add(g, lathe((x + q * s, y, z + 1.2 * s), [(.11 * s, 0), (.13 * s, .05), (.10 * s, .3), (.13 * s, .42), (.10 * s, .44)], TERRA, 9, rot=lean), 'clay')
    K.anchors.setdefault('smoke', []).append([x, y, z + 1.7 * s])

# ==================================================================== rooms
def floor(g, x0, x1, y0, y1, z, mat='boards', col=(1, 1, 1), uv=.8, cell=.6, thick=.12, solid=True, under=True, id=None, m='wood', rot=False, **kw):
    """a floor you can stand on, with its own ceiling underneath"""
    nx, ny = max(2, int((x1 - x0) / cell) + 1), max(2, int((y1 - y0) / cell) + 1); f = (lambda a, b: ((y0 + (y1 - y0) * b) * uv, (x0 + (x1 - x0) * a) * uv)) if rot else (lambda a, b: ((x0 + (x1 - x0) * a) * uv, (y0 + (y1 - y0) * b) * uv)); c = np.asarray(col, float)
    K.add(g, facing(sheet_uv(lambda a, b: (x0 + (x1 - x0) * a, y0 + (y1 - y0) * b, z), nx, ny, lambda a, b: c * (1 + .08 * n3(np.array([a * 9, b * 9, z]), 1, 2)), f), (0, 0, 1)), mat)
    if under: K.add(g, facing(sheet_uv(lambda a, b: (x0 + (x1 - x0) * a, y0 + (y1 - y0) * b, z - thick), nx, ny, c * .8, f), (0, 0, -1)), 'boards' if mat == 'boards' else 'plaster')
    for p4, n in (([(x0, y0), (x1, y0)], (0, -1, 0)), ([(x0, y1), (x1, y1)], (0, 1, 0)), ([(x0, y0), (x0, y1)], (-1, 0, 0)), ([(x1, y0), (x1, y1)], (1, 0, 0))): (a, b) = p4; K.add(g, facing(quad([(*a, z - thick), (*b, z - thick), (*b, z), (*a, z)], c * .7), n), 'wood')
    if solid: K.box((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, 0, z - thick, z, m, **({'id': id} if id else {}), **kw)
def beams(g, x0, x1, y0, y1, z, n=4, col=WOODC, across=True, w=.16, h=.18):
    for i in range(n): t = (i + .5) / n; (K.add(g, plank((x0, y0 + (y1 - y0) * t, z - h / 2), (x1, y0 + (y1 - y0) * t, z - h / 2), w, h, UP, col, wob=.006), 'wood') if across else K.add(g, plank((x0 + (x1 - x0) * t, y0, z - h / 2), (x0 + (x1 - x0) * t, y1, z - h / 2), w, h, UP, col, wob=.006), 'wood'))
def stairs(g, p, bearing, w, n, rise=.19, run=.27, z=0., col=WOODC, mat='wood', open_=False, rail=None, id=None, m='wood', solid=True, nose=.03):
    """n steps up from p (the middle of the foot), climbing toward a compass bearing"""
    a = math.radians(bearing); d = np.array([math.sin(a), math.cos(a), 0]); s = np.array([d[1], -d[0], 0]); p = np.array([p[0], p[1], z]); c = np.asarray(col, float)
    for i in range(n):
        q = p + d * run * (i + .5) + UP * rise * (i + 1)
        if mat == 'wood': K.add(g, plank(q - s * w / 2 - d * nose - UP * .02, q + s * w / 2 - d * nose - UP * .02, run + nose * 2, .045, UP, c), 'wood')
        else: K.add(g, slab(q - UP * (rise / 2 + .02), np.abs(s) * w + np.abs(d) * (run + .05) + UP * (rise + .04), .03, (3, 2, 2), None, c, .012, .4, i), mat, True)
        if not open_ and mat == 'wood': K.add(g, plank(q - s * w / 2 - d * run / 2 - UP * (rise / 2 + .02), q + s * w / 2 - d * run / 2 - UP * (rise / 2 + .02), rise, .02, d, c * .8), 'wood')
        if solid: K.box(q[0], q[1], w / 2, run / 2 + .02, math.atan2(s[1], s[0]), z - .5 if not open_ else q[2] - .1, q[2], m, stair=1, **({'id': id} if id else {}))
    e = p + d * run * n + UP * rise * n
    if mat == 'wood':
        for sd in (-1, 1): K.add(g, plank(p + s * sd * w / 2 + UP * .02, e + s * sd * w / 2 + UP * .02 - d * .02, .26, .045, s, c * .85), 'wood')
    if rail is not None:
        for sd in (rail if isinstance(rail, (tuple, list)) else (rail,)):
            K.add(g, tube([p + s * sd * (w / 2 - .03) + UP * .92 - d * .05, e + s * sd * (w / 2 - .03) + UP * .92], [.034, .034], 8, c * 1.1), 'wood', True)
            for i in range(n): q = p + d * run * (i + .5) + s * sd * (w / 2 - .03); K.add(g, lathe(q + UP * rise * (i + 1), [(.016, 0), (.024, .12), (.013, .24), (.022, .5), (.014, .80)], c, 6), 'wood', True)
            K.add(g, lathe(p + s * sd * (w / 2 - .03) - d * .05, [(.05, 0), (.05, .8), (.035, .84), (.06, .92), (.05, 1.0), (.005, 1.04)], c * .95, 9), 'wood', True)
    return e
def shelves(g, a, b, zs, depth=.30, col=WOODC, fill=.8, seed=0, kinds=None, posts=1.1, back=None, z0=0., solid=True, front=True, lamp=0., scale=1., top=None, id='shelf'):
    """boards along a wall from a to b (things on the right-hand side), with what people have left on them"""
    q = np.random.default_rng(seed + 900); o, d, n, L = frame2(a, b); D3, N3 = np.array([*d, 0]), np.array([*n, 0]); ang = math.atan2(d[1], d[0]); c = np.asarray(col, float); P_ = lambda s, y, z: np.array([*(o + d * s + n * y), z]); kinds = kinds or SMALL; ht = (top or zs[-1] + .5); k = max(1, int(round(L / posts)))
    for i in range(k + 1): s = min(max(L * i / k, .02), L - .02); K.add(g, plank(P_(s, depth / 2, z0), P_(s, depth / 2, ht), depth, .035, D3, c * .9), 'wood')
    if back is not None: K.add(g, facing(sheet(lambda u, v: P_(L * u, .01, z0 + (ht - z0) * v), max(3, int(L / .6)), max(3, int((ht - z0) / .6)), np.asarray(back, float), (L * .9, (ht - z0) * .5)), N3), 'wood')
    for j, z in enumerate(zs):
        K.add(g, plank(P_(0, depth / 2, z - .018), P_(L, depth / 2, z - .018), depth, .036, UP, c, n=max(2, int(L / .5) + 1), bow=-.006 * L), 'wood'); room = (zs[j + 1] if j + 1 < len(zs) else ht) - z - .05; s = .14
        while s < L - .12:
            if q.random() > fill: s += .28; continue
            kd = kinds[q.integers(len(kinds))]; pr = W[kd](np.random.default_rng(int(q.integers(9999))), None); V_ = np.concatenate([p[0] for p, _, _ in pr]); lo, hi = V_.min(0), V_.max(0); ww = hi[0] - lo[0]; sc = min(1.05 * scale, room / max(hi[2], .01), (depth + .06) / max(hi[1] - lo[1], .01), (L - s - .02) / max(ww, .01))
            if sc < .55: s += .12; continue
            rz = ang + q.normal(0, .22); drop(g, shift(pr, P_(s + ww * sc / 2, depth * .52, z - lo[2] * sc), rotm(0, 0, rz), sc)); s += ww * sc + q.uniform(.02, .10)
    if solid: m_ = o + d * L / 2 + n * depth / 2; K.box(m_[0], m_[1], L / 2, depth / 2 + .02, ang, z0 - .5, ht, 'wood', id=id)
def drop(g, parts, lamps='g_lamp2'):
    """put loose parts down. anything that glows goes with the lamps, unless it is going to be carried about"""
    for p, m, sm in parts:
        if m == 'lamp' and g.startswith('st_'): K.group(lamps, light='none'); K.add(lamps, p, m, sm)
        else: K.add(g, p, m, sm)
def set_(g, kind, x, y, z=0., rz=0., s=1., seed=0, col=None, tilt=None, solid=None, **k):
    """one thing from things.py, stood somewhere. rz in degrees, clockwise from facing south. solid: (radius, height[, climb])"""
    r = np.random.default_rng(seed + 7); R = rotm(0, 0, -math.radians(rz)); R = R if tilt is None else R @ rotm(*tilt); pr = shift(W[kind](r, col if col is None or np.ndim(col) else (C[col] if col in C else hexc(col)), **k), (x, y, z), R, s); drop(g, pr)
    if solid: K.cyl(x, y, solid[0], z - .3, z + solid[1], 'wood', id=kind, **({'climb': 1} if len(solid) > 2 else {}))
    return pr
def light(x, y, z, e=30, col=(1, .72, .38), r=.08): P.lamps.append(((x, y, z), e, col, r))
def hanglamp(x, y, z, top, col=TEAL, e=30, s=1., g='st_props', glow=(1.9, 1.3, .7)):
    """a shaded lamp on a long flex"""
    K.add(g, tube([(x, y, top), (x + .01, y, (top + z) / 2), (x, y, z + .20 * s)], [.007] * 3, 5, INK * 1.6), 'canvas'); K.add(g, lathe((x, y, z), [(.20 * s, 0), (.18 * s, .05 * s), (.09 * s, .15 * s), (.035 * s, .18 * s), (.03 * s, .24 * s)], col, 14, capB=True), 'metal', True); K.add(g, flip(lathe((x, y, z - .002), [(.190 * s, .014 * s), (.175 * s, .050 * s), (.087 * s, .143 * s)], np.array([.62, .46, .30]), 14)), 'metal', True); K.group('g_lamp2', light='none'); K.add('g_lamp2', flip(lathe((x, y, z - .004), [(.1975 * s, .002 * s), (.172 * s, .047 * s), (.083 * s, .140 * s)], [np.array([1.0, .52, .18]) * k for k in (.8, 1.1, 1.5)], 14)), 'lamp', True); K.add('g_lamp2', ball((x, y, z + .045 * s), .055 * s, np.array(glow), 10, 7), 'lamp', True); light(x, y, z - .03, e, r=.05)

def flatrug(g, c, w, h, rz, col, col2, col3, z=.012, fringe=True):
    """a rug that has been unrolled. three borders and a middle somebody's aunt designed"""
    a = -math.radians(rz); d, n = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]); c = np.array([*c, z]); nu, nv = int(w / .085) + 1, int(h / .085) + 1
    def cl(u, v):
        x, y = min(u, 1 - u) * w, min(v, 1 - v) * h; e = min(x, y); q = abs(u - .5) * w * .9 + abs(v - .5) * h * .55; k = col2 if .10 < e < .19 else col3 if e < .30 else col2 if abs(q - .42) < .07 else col3 if q < .30 else col if q > .62 or int(q * 9) % 2 else col * 1.25
        return k * (.90 + .12 * math.sin(v * h * 40))
    K.add(g, facing(sheet(lambda u, v: c + d * (u - .5) * w + n * (v - .5) * h + UP * (.004 * math.sin(u * 7 + v * 5)), nu, nv, cl, (w * 3, h * 3)), UP), 'knit'); K.group(g, shadow=False)
    if fringe: [K.add(g, tube([c + d * (u - .5) * w + n * s * h / 2, c + d * ((u - .5) * w + rnd.normal(0, .012)) + n * s * (h / 2 + .07)], [.006, .003], 3, CREAM), 'canvas') for s in (-1, 1) for u in np.linspace(.01, .99, int(w / .06))]

# ==================================================================== growing things (as in the garden)
def tree(i, x, y, H=3.4, r=1.7, seed=0, bend=(.3, .2), kind='c_bloom', dens=1.):
    """old, bent, and still putting out a few leaves to be polite"""
    rr = np.random.default_rng(seed); g = f'tree_{i}'; K.group(g, (x, y, 0)); z0 = float(gh(x, y)) - .08; tp = np.array([x + bend[0], y + bend[1], z0 + H]); tt = np.linspace(0, 1, 14); ph = rr.uniform(0, TAU)
    P_ = np.stack([x + bend[0] * (1.5 * tt ** 2 - .5 * tt) + .17 * np.sin(tt * 7 + ph) * np.sin(math.pi * tt), y + bend[1] * tt + .15 * np.cos(tt * 6 + ph) * np.sin(math.pi * tt), z0 + (H * .74) * tt], -1)
    K.add(g, tube(P_, np.interp(tt, (0, .08, .25, .6, 1), (.40, .27, .20, .165, .13)), 12, np.array([1.1, 1, .9]), (1.0, .7), rfun=lambda a, t: 1 + .26 * np.cos(a * 5 + 1 + t * 3) * (1 - t) ** 3 + .09 * np.cos(a * 3 + t * 9)), 'bark', True)
    for k in range(5): a = TAU * k / 5 + ph; d = np.array([math.cos(a), math.sin(a), 0]); O.root([np.array([x, y, z0 + .30]) + d * .16, np.array([x, y, z0 + .13]) + d * .42, np.array([x, y, z0 + .02]) + d * .8], .09, .03, g, 1.2, 6)
    def limb(q0, a, lift, ln, r0, depth):                              # it goes where it likes, and then thinks better of it
        Q = [np.array(q0, float)]; st = .26; a0 = a
        for i_ in range(max(3, int(ln / st))): a += rr.normal(0, .34) - .15 * math.sin(a - a0); lift += rr.normal(0, .26) - .05 * (lift - .25); c_ = math.cos(lift); Q.append(Q[-1] + st * np.array([math.cos(a) * c_, math.sin(a) * c_, math.sin(lift)]))
        m_ = len(Q); K.add(g, tube(Q, np.linspace(r0, r0 * .22 + .004, m_), 7 if depth > 1 else 5, O_ROOT * rr.uniform(.9, 1.2), (1.2, .8), rfun=(lambda a_, u_: 1 + .15 * np.cos(a_ * 3 + u_ * 9)) if depth > 1 else None), 'bark', True)
        for i_ in range(2, m_):
            if depth and rr.random() < (.62 if depth > 1 else .5): limb(Q[i_], a0 + rr.choice([-1, 1]) * rr.uniform(.5, 1.25), lift + rr.uniform(-.2, .7), ln * rr.uniform(.38, .62), max(.010, r0 * (1 - i_ / m_ * .78) * .55), depth - 1)
            if depth < 2 and rr.random() < (.42 if depth else .62) * dens: p = Q[i_]; K.card(kind, p - [0, 0, .30], rr.uniform(.55, .9), rr.uniform(.55, .85), rr.uniform(0, TAU), tint=np.array([1.05, 1., .96]) * rr.uniform(.95, 1.2), sway=.3)
            elif depth < 2 and rr.random() < .10 * dens: p = Q[i_]; K.card('c_blossom', p - [0, 0, .34], rr.uniform(.4, .6), rr.uniform(.4, .55), rr.uniform(0, TAU), tint=np.ones(3) * rr.uniform(.95, 1.15))
    for k in range(6): limb(P_[8 + k % 5], TAU * k / 6 + rr.uniform(-.3, .3), rr.uniform(.1, .75), r * rr.uniform(.95, 1.35), .085, 2)
    limb(P_[-1], rr.uniform(0, TAU), 1.2, r * .7, .10, 2); K.cyl(x, y, .30, -1, H, 'tree', id=g); K.anchors.setdefault('trees', []).append(dict(id=g, x=x, y=y, top=tp.tolist(), r=r))
def hedge(a, b, thick, h, name='st_hedge', z0=0., cards=.9, solid=True, seed=None, mat='hedge', shadow=True, skip=(), cell=.6, rnd_=.35, tint=None, **kw):
    seed = seed if seed is not None else int(rnd.integers(999)); g = name if shadow else name + '_ns'; K.group(g, shadow=shadow); hb = hedge_box(a, b, z0, z0 + h, thick, cell, rnd_, seed=seed, skip=skip); hb = hb if tint is None else (*hb[:3], hb[3] * np.array(tint)); K.add(g, hb, mat, True); o, d, n, L = frame2(a, b); c = o + d * L / 2; ang = math.atan2(d[1], d[0])
    if solid: K.box(c[0], c[1], L / 2 - .02, thick / 2, ang, -1, z0 + h, 'hedge', **kw)
    def crd(s, t, z, face, sc=1.): p = o + d * s + n * t; K.card('c_leaves', (p[0], p[1], z), rnd.uniform(.75, 1.25) * sc, rnd.uniform(.7, 1.15) * sc, face, tint=(np.ones(3) if tint is None else np.array(tint)) * rnd.uniform(.85, 1.2), sway=.5)
    for _ in range(int(L * 2.2 * cards)): crd(rnd.uniform(0, L), rnd.choice([-1, 1]) * (thick / 2 - .15), z0 + h - .42, ang + rnd.normal(0, .5))
    for _ in range(int(L * min(h, 4) * .42 * cards)): crd(rnd.uniform(0, L), rnd.choice([-1, 1]) * (thick / 2 + .02), z0 + rnd.uniform(.1, min(h, 4.5)) - .3, ang + math.pi / 2 + rnd.normal(0, .55), .75)
def topiary(name, c, x, y, res=.085, tris=2600, shadow=True, cards=40, r=.7):
    K.group(name, (x, y, 0), shadow=shadow); lo, hi = c.bounds; v, f, _ = c.mesh(lo, hi, res, tris); v = v + n3(v, 5, 3)[:, None] * .012; t = np.clip(v[:, 2] / hi[2], 0, 1)[:, None]; z = float(gh(x, y)) - .04
    K.add(name, (v + [x, y, z], f, uv_box(v, f, .5), mix(np.array([.84, .74, .58]), np.array([1.15, 1.08, .92]), t)), 'hedge', True); idx = np.random.default_rng(5).choice(len(v), cards); ce = np.array([0, 0, hi[2] * .5])
    for i in idx: d = v[i] - ce; K.card('c_leaves', v[i] + [x, y, z - .16], .34, .34, math.atan2(d[1], d[0]) + math.pi / 2, sway=.3)
    K.cyl(x, y, r, -1, hi[2], 'hedge', id=name); return c
def pot(g, x, y, z, s, col, plant=None):
    K.add(g, lathe((x, y, z), [(s * .66, 0), (s * .90, s * 1.35), (s * 1.06, s * 1.36), (s * 1.08, s * 1.72), (s * .94, s * 1.72), (s * .86, s * 1.5)], col, 14), 'clay', True); K.add(g, lathe((x, y, z + s * 1.5), [(s * .9, 0), (s * .4, .02)], hexc('#5a3d42'), 12), 'felt', True)
    if plant: gr = 'cards' if g.startswith('st_') else 'c_' + g; K.card(plant, (x, y, z + s * 1.4), s * 3.6, s * 4.2, rnd.uniform(0, 3), grp=gr); K.card(plant, (x, y, z + s * 1.4), s * 3.2, s * 3.8, rnd.uniform(0, 3) + 1.5, grp=gr)
def scatter(n, f, kinds, sz=(.5, .8), seed=0, asp=1., pad=.0):
    """loose tufts wherever f(x, y) is true"""
    r = np.random.default_rng(seed + 40); k = 0; t = 0
    while k < n and t < n * 40:
        t += 1; x, y = r.uniform(*P.x), r.uniform(*P.y)
        if not f(x, y): continue
        w = r.uniform(*sz); K.card(kinds[r.integers(len(kinds))], (x, y, float(gh(x, y)) - .03), w, w * asp * r.uniform(.8, 1.2), r.uniform(0, TAU), tint=np.ones(3) * r.uniform(.85, 1.2)); k += 1
def inside(x, y, pad=.0):
    for c in K.col:
        if c['t'] == 'c':
            if math.hypot(x - c['x'], y - c['y']) < c['r'] + pad: return True
        else:
            ca, sa = math.cos(c['rot']), math.sin(c['rot']); dx, dy = x - c['x'], y - c['y']
            if abs(dx * ca + dy * sa) < c['hw'] + pad and abs(-dx * sa + dy * ca) < c['hd'] + pad: return True
    return False
def lantern(x, y, z, arm=None, s=1., e=30, g='st_props'):
    """a hanging lantern. arm: the wall point its bracket grows out of"""
    c = np.array([x, y, z], float); K.group('g_lamp2', light='none')
    if arm is not None: A_ = np.array(arm, float); K.add(g, tube([A_, A_ + (c - A_) * [.4, .4, 0] + UP * .20, c + UP * .52 * s, c + UP * .42 * s, c + UP * .32 * s], [.022, .02, .016, .012, .010], 7, IRON), 'metal', True)
    K.add(g, lathe(c + UP * .20 * s, [(.17 * s, 0), (.11 * s, .06 * s), (.03 * s, .11 * s), (.012 * s, .16 * s)], TEAL * .8, 8), 'metal'); K.add(g, lathe(c - UP * .06 * s, [(.02 * s, -.05 * s), (.11 * s, 0), (.12 * s, .02 * s)], TEAL * .8, 8), 'metal')
    for k in range(6): a = TAU * k / 6; K.add(g, tube([c + np.array([math.cos(a) * .112, math.sin(a) * .112, -.05]) * s, c + np.array([math.cos(a) * .15, math.sin(a) * .15, .20]) * s], [.009 * s] * 2, 4, TEAL * .8), 'metal')
    K.add('g_lamp2', ball(c + UP * .06 * s, (.07 * s, .07 * s, .10 * s), BUT * 2.4, 10, 7), 'lamp', True); K.anchors.setdefault('lamps', []).append(c.tolist()); light(x, y, z + .04, e)
def cloth_line(a, b, sag=.35, items=6, seed=0, g='st_props', kinds=('shirt', 'sheet', 'sock', 'trousers', 'dress')):
    """washing. a and b are high points"""
    q = np.random.default_rng(seed + 11); a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); f = lambda t: a + (b - a) * t - UP * sag * 4 * t * (1 - t); K.add(g, tube([f(t) for t in np.linspace(0, 1, 12)], [.008] * 12, 4, CREAM * .7), 'canvas'); d = (b - a) / L; d[2] = 0; d = unit(d); n = np.array([-d[1], d[0], 0]); t = .08
    for i in range(items):
        k = kinds[q.integers(len(kinds))]; w = {'shirt': .52, 'sheet': 1.15, 'sock': .12, 'trousers': .42, 'dress': .50}[k]; h = {'shirt': .62, 'sheet': .95, 'sock': .34, 'trousers': .88, 'dress': .92}[k]
        if t * L + w > L * .95: break
        c = [CREAM, ROSE, hexc('#c9a45c'), TEAL, hexc('#d9b8a0'), hexc('#8a6a7a'), hexc('#d98a55')][q.integers(7)] * q.uniform(.9, 1.1); ph = q.uniform(0, 6); p0 = t; wd = lambda v: {'shirt': 1, 'sheet': 1, 'sock': 1 - .15 * v, 'trousers': 1, 'dress': .7 + .6 * v}[k]
        fn = lambda u, v: f(p0 + w / L * (.5 + (u - .5) * wd(v))) * [1, 1, 0] + UP * (f(p0 + w / L * .5)[2] - h * v) + n * (.05 * math.sin(u * 7 + ph) * v + .10 * v * v * math.sin(ph)); s = sheet(fn, 7, 6, c, (w * 2.4, h * 2.4)); K.add(g, s, 'canvas', True); K.add(g, flip(sheet(lambda u, v: fn(u, v) + n * .004, 7, 6, c * .85, (w * 2.4, h * 2.4))), 'canvas', True)
        if k == 'shirt':
            for e in (0, 1): p = fn(e, .10); K.add(g, tube([p, p + d * (.16 if e else -.16) - UP * .16, p + d * (.20 if e else -.20) - UP * .42], [(.075, .012), (.06, .012), (.05, .012)], 7, c, ex=n * -1 if e else n), 'canvas', True)
        if k == 'trousers': K.add(g, plank(fn(.5, .42) + n * .01, fn(.5, 1) + n * .012, .035, .006, n, INK * 2), 'canvas')
        for e in (.12, .88): K.add(g, tube([fn(e, 0) + UP * .035, fn(e, .03) - UP * .02], [.012, .010], 5, WOODC * 1.2), 'wood')
        t += (w + q.uniform(.06, .28)) / L
def far(x, y, w, h, seed, z=0., roof_=None, k=1., g='far'):
    """town houses a long way off, each leaning over to hear what the next one said"""
    q = np.random.default_rng(seed); L_ = rotm(q.normal(0, .06), q.normal(0, .10), q.uniform(0, 1.5)); rh = roof_ or w * q.uniform(.75, 1.7); a0 = q.uniform(0, 6)
    v, f, u, c = lathe((0, 0, 0), [(w * .62, 0), (w * .50, h * .42), (w * .52, h * .55), (w * .70, h * .60), (w * .62, h * .97), (w * .60, h)], (1, 1, 1), 6, (.5, .5), rfun=lambda a, t: 1 + .10 * np.cos(a * 2 + a0)); K.add(g, (v @ L_.T + [x, y, z], f, u, np.tile(np.array([1.75, 1.55, 1.25]) * q.uniform(.8, 1.1) * k, (len(v), 1))), 'oldstone', True)
    v, f, u, c = lathe((0, 0, h - .1), [[(w * .92, 0), (w * .72, rh * .14), (w * .50, rh * .42), (w * .24, rh * .76), (.04 * w, rh)], [(w * .90, 0), (w * .86, rh * .14), (w * .70, rh * .40), (w * .36, rh * .62), (w * .10, rh * .78), (.02 * w, rh)], [(w * 1.0, 0), (w * .80, rh * .10), (w * .66, rh * .34), (w * .58, rh * .40), (w * .30, rh * .60), (.03 * w, rh)]][int(seed) % 3], (1, 1, 1), 7, (.35, .35)); t = np.clip((v[:, 2] - h) / rh, 0, 1); v[:, 0] += q.choice([-1, 1]) * q.uniform(.12, .55) * rh * t ** 2.4; v[:, 1] += q.normal(0, .15) * rh * t ** 2; v[:, 2] -= .10 * rh * t ** 4; K.add(g, (v @ L_.T + [x, y, z], f, u, np.tile([hexc('#c08a5c'), hexc('#b0764e'), hexc('#a68a5a')][q.integers(3)] * 1.9 * k, (len(v), 1))), 'shingle', True)
    K.group('far_lamp', light='none')
    for _ in range(q.integers(2, 6)): a = q.uniform(0, TAU); zz = q.uniform(.35, .92) * h; r_ = w * (.70 if zz > h * .56 else .60) + .12; lamp_quad(L_ @ np.array([0, 0, zz]) + [x + math.sin(a) * r_, y - math.cos(a) * r_, z], (math.sin(a), -math.cos(a)), w * .075, w * .20, q.uniform(.9, 1.7))
def lamp_quad(c, n, q, h, k, g='far_lamp'): K.group(g, light='none'); n = unit(np.array([*n, 0.])); t = np.array([-n[1], n[0], 0]); c = np.array(c, float); K.add(g, facing(quad([c - t * q, c + t * q, c + t * q + [0, 0, h], c - t * q + [0, 0, h]], BUT * k * [1.15, .85, .6]), n), 'lamp')
def tunnel(c, dirn, w, h, L, g, cups=True, wc=hexc('#8a5a52')):
    """the short way: a crockery cupboard that has been going on for some time"""
    d = np.array([*dirn, 0.]); s_ = np.array([d[1], -d[0], 0]); c = np.array([*c, 0.]) if len(c) == 2 else np.array(c, float); Q = lambda x, y, z: c + s_ * x + d * y + np.array([0, 0, z]); f = lambda u, v: wc * (1.2 - .9 * v)
    for q in (sheet(lambda u, v: Q(-w / 2 + w * u, v * L, .015), 4, 9, f, (.6, 1.2)), sheet(lambda u, v: Q(w / 2 - w * u, v * L, h), 4, 9, f, (.6, 1.2)), sheet(lambda u, v: Q(-w / 2, v * L, h - u * h), 4, 9, f, (.5, 1.2)), sheet(lambda u, v: Q(w / 2, v * L, u * h), 4, 9, f, (.5, 1.2))): K.add(g, q, 'wood')
    K.group('g_dark', light='none'); K.add('g_dark', quad([Q(w / 2, L, 0), Q(-w / 2, L, 0), Q(-w / 2, L, h), Q(w / 2, L, h)], INK * .3), 'lamp')
    if cups:
        for i in range(5):
            for x in (-1, 1): K.add(g, ball(Q(x * (w / 2 - .05), .25 + i * .3, .27), (.035, .045, .05), [CREAM, ROSE, TEAL, BUT][rnd.integers(4)] * (1.1 - .15 * i), 8, 6), 'clay', True); K.add(g, plank(Q(x * (w / 2 - .05), .1 + i * .3, .21), Q(x * (w / 2 - .05), .38 + i * .3, .21), .09, .015, (0, 0, 1), WOODC * (1 - .15 * i)), 'wood')
    K.group('g_lamp2', light='none'); K.add('g_lamp2', ball(Q(0, .75, h - .06), .035, BUT * 2, 8, 6), 'lamp', True)

# ==================================================================== the lamp it is all seen by
UNLIT = ('g_lamp', 'g_lamp2', 'far_lamp', 'g_dark', 'water')
def ground():
    X0, X1, Y0, Y1 = *P.x, *P.y; st = P.st; nx, ny = int(round((X1 - X0) / st)) + 1, int(round((Y1 - Y0) / st)) + 1; X, Y = np.meshgrid(np.linspace(X0, X1, nx), np.linspace(Y0, Y1, ny)); ZH = np.broadcast_to(gh(X, Y), X.shape); hx, hy = nx, ny
    lx, ly = (np.unique(np.concatenate([np.arange(a, b + 1e-6, P.see), [b], c])) for (a, b), c in zip((P.x, P.y), P.cuts)); nx, ny = len(lx), len(ly); X, Y = np.meshgrid(lx, ly); Z = np.broadcast_to(gh(X, Y), X.shape)          # what is seen can be cut finer, or coarser, than what is walked on
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); idx = np.arange(nx * ny).reshape(ny, nx); F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); o = fast_mesh('ground', V, F, np.tile(P.groundc, (len(V), 1)), True); uv = np.stack([(V[:, 0] - X0) / (X1 - X0), (V[:, 1] - Y0) / (Y1 - Y0)], -1)
    o.data.uv_layers.new(name='UVMap').data.foreach_set('uv', uv[F.ravel()].ravel().astype(np.float32)); return o, dict(x0=X0, y0=Y0, st=st, nx=hx, ny=hy, h=[round(float(z), 3) for z in ZH.ravel()])
g2t = lambda p: [round(float(p[0]), 3), round(float(p[2]) if len(p) > 2 else 0., 3), round(-float(p[1]), 3)]
def calm(a, it=2):                                      # small edge-preserving clean-up of render noise
    for _ in range(it):
        l = a.mean(-1, keepdims=True); num = 0; den = 0
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1): b = np.roll(a, (dy, dx), (0, 1)); wt = np.exp(-((b.mean(-1, keepdims=True) - l) / (.10 + .10 * l)) ** 2); num = num + b * wt; den = den + wt
        a = num / den
    return a
def settle(a, k=3):                                     # sparks: a texel much brighter or darker than everything round it takes after its neighbours
    from scipy.ndimage import median_filter
    m = np.stack([median_filter(a[..., i], k) for i in range(3)], -1); l, q = a.mean(-1), m.mean(-1); bad = (l > q * 1.22 + .02) | (l < q * .74 - .02); return np.where(bad[..., None], m, a)
def again(I):
    """ground that repeats: P.again = [(x0, x1, y0, y1, dy), ...] is copied dy further north (pictures here have their first row in the south or north; both are handled by the caller's order)"""
    if not getattr(P, 'again', None): return I
    I = I.copy(); n = I.shape[0]; px = lambda x: int(round((x - P.x[0]) / (P.x[1] - P.x[0]) * n)); py = lambda y: int(round((P.y[1] - y) / (P.y[1] - P.y[0]) * n))
    for x0, x1, y0, y1, dy in P.again: a, b = py(y1), py(y0); s = py(y1 + dy) - a; lo = max(0, a + s); I[lo:b + s, px(x0):px(x1)] = I[lo - s:b, px(x0):px(x1)]
    return I

def finish():
    """light it, bake the light into vertex colour and a ground map, write the files"""
    out = f'{ASSETS}/{P.name}'; os.makedirs(out, exist_ok=True); tmp = f'{PREV}/{P.name}'; os.makedirs(tmp, exist_ok=True)
    def keep():                                            # what pools.py needs to know, so that the lamplight can be laid again without baking
        import pickle
        pickle.dump(dict(name=P.name, x=P.x, y=P.y, scale=P.scale, h=HGT, opts=P.pools, lamps=P.lamps, panes=P.panes, solid=K.col, dark={n for n, g in K.g.items() if g['light'] in ('none', 'ao')}), open(f'{tmp}/pools.pkl', 'wb'))
    def mask():                                            # where the ground is paved, where it is bare, and how it varies
        MR = 1024; X, Y = np.meshgrid(np.linspace(*P.x, MR), np.linspace(P.y[1], P.y[0], MR)); PP = np.stack([X, Y], -1); jit = (spectral(MR, 1.7, 6, 200, 8) - .5) * P.rough
        pv_ = np.clip(.5 - (P.path(PP) + jit * .55) / .34, 0, 1) if P.path else np.ones((MR, MR)); soil = np.clip(.5 - (P.soil(PP) + jit * .5) / .5, 0, 1) if P.soil else np.zeros((MR, MR)); save_img(f'{out}/ground_mask.webp', again(np.stack([pv_, soil, spectral(MR, 2.4, 1, 24, 14)], -1)), 92)
    if os.environ.get('POOLS'): HGT = ground()[1]; keep(); mask(); return pools.run(tmp, out)
    K.build(); GO, HGT = ground(); K.objs['ground'] = GO; m = vcol_material('groundm'); GO.data.materials.append(m); s = bpy.context.scene; ns = 16 if QUICK else P.extra.pop('samples', 72); SC = P.scale
    world_color(P.envc, P.envk)
    if P.env: nt = s.world.node_tree; env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(f'{TEX}/{P.env}.png'); bg = nt.nodes['Background']; nt.links.new(env.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = P.envk
    if P.tosun is not None and P.sun: sun(-np.asarray(P.tosun), *P.sun)
    if P.fill: sun(*P.fill)
    for p, e, col, r in P.lamps: l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new('p', l); s.collection.objects.link(o); o.location = p
    s.cycles.max_bounces = P.bounce; s.cycles.diffuse_bounces = P.bounce; s.cycles.sample_clamp_indirect = 3
    for n in UNLIT + tuple(P.dark):
        if n in K.objs: K.objs[n].visible_shadow = False; K.objs[n].hide_render = True
    glow = {}                                              # whatever is made of light keeps its own
    def setcol(o, L):
        n = len(o.data.vertices); c = np.empty(n * 4, np.float32); at_ = o.data.color_attributes['Col']; at_.data.foreach_get('color', c); c = c.reshape(-1, 4); L = np.broadcast_to(np.asarray(L, float), (n, 3)).copy(); names = [q.name for q in o.data.materials]
        if 'lamp' in names and len(names) > 1: lk = names.index('lamp'); L[list({v for f in o.data.polygons if f.material_index == lk for v in f.vertices})] = 1
        c[:, :3] = np.clip(c[:, :3] * L / SC, 0, 1); at_.data.foreach_set('color', c.ravel())
    order = K.cards; pv, pf = [], []
    for i, (kind, p, cw, ch, rot, up, tint, sway, grp) in enumerate(order): c = p + [0, 0, ch * .62]; e = .05; pv += [c + [-e, -e, 0], c + [e, -e, 0], c + [e, e, 0], c + [-e, e, 0]]; pf.append((i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3))
    prox = mesh_obj('proxy', pv, pf, np.ones((len(pv), 3))) if pv else None
    if prox: prox.data.materials.append(m); prox.visible_shadow = False
    bpy.context.view_layer.update(); bake = lambda o, n=ns: bake_vertex(o, 'DIFFUSE', n, pass_filter={'DIRECT', 'INDIRECT'})
    for n in P.hide: K.objs[n].hide_render = True
    PL = None
    if prox: PL = bake(prox).reshape(-1, 4, 3).mean(1); bpy.data.objects.remove(prox)
    tot = 0
    for name, g in K.g.items():
        o = K.objs[name]
        if not g['parts'] or name in P.props: continue
        if g['light'] == 'none': setcol(o, 1); continue
        hr = o.hide_render; o.hide_render = False
        if g['light'] == 'ao': setcol(o, np.asarray(P.spare)); o.hide_render = hr; continue
        L = bake(o)
        if name.startswith(('tree_', 'topi_')): L = L * .62 + L.mean(0) * .32 + np.array([.13, .075, .045])      # leaves let some evening through
        L = np.maximum(L, np.array(P.least)); lum = L.mean(1, keepdims=True); L = L * (1 + .10 * np.clip(lum - .7, 0, 1)); setcol(o, L); tot += len(L); o.hide_render = hr
    log('vertex light', tot); RES = 768 if QUICK else P.res
    im = bpy.data.images.new('lm', RES, RES, float_buffer=True); nt = m.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; nt.nodes.active = tx
    for o in s.objects: o.select_set(False)
    GO.select_set(True); bpy.context.view_layer.objects.active = GO; s.cycles.samples = 12 if QUICK else getattr(P, 'gs', 40); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'INDIRECT', 'DIRECT'}, margin=4, target='IMAGE_TEXTURES')
    a = np.empty(RES * RES * 4, np.float32); im.pixels.foreach_get(a); nt.nodes.remove(tx); LM = calm(settle(a.reshape(RES, RES, 4)[::-1, :, :3].astype(float), 5 if QUICK else 3), 3); LM = np.maximum(LM, np.array(P.least) * .8); np.save(f'{tmp}/ground_raw.npy', LM.astype(np.float16)); LM = again(LM); save_img(f'{out}/ground_light.webp', srgb(LM / SC), 94); log('ground light', RES, 'mean', LM.mean().round(3), 'max', LM.max().round(2))
    mask()
    by = {}; rr = np.random.default_rng(2)
    for i, c in enumerate(order): by.setdefault((c[8], c[0]), []).append(i)
    lf = np.array(P.leaf)
    for (grp, kind), ids in by.items():
        V, F, U, C_, SW = [], [], [], [], []; par = K.objs.get(grp[2:]) if grp != 'cards' else None; org = np.array(par.location) if par else np.zeros(3)
        for k, i in enumerate(ids):
            _, p, cw, ch, rot, up, tint, sway, _g = order[i]; d = np.array([math.cos(rot), math.sin(rot), 0]) * cw / 2; tl = np.array([rr.normal(0, .12), rr.normal(0, .12), 1]) * ch
            V += [p - d - org, p + d - org, p + d + tl - org, p - d + tl - org]; F.append((4 * k, 4 * k + 1, 4 * k + 2, 4 * k + 3)); fx = rr.random() < .5; U += [(1 if fx else 0, 0), (0 if fx else 1, 0), (0 if fx else 1, 1), (1 if fx else 0, 1)]
            L = np.maximum(PL[i], lf * [2.6, 2.1, 2.0] if kind == 'c_blossom' else lf * 3.1 if kind == 'c_bloom' else lf) * tint; low_ = kind not in ('c_leaves', 'c_blossom', 'c_bloom'); lo = L * (.55 if low_ else .8); hi = L * 1.12; C_ += [lo, lo, hi, hi]; ph = rr.random(); SW += ([(0, ph), (0, ph)] if low_ else [(.25 * sway, ph)] * 2) + [(sway, ph)] * 2
        o = mesh_obj(('cards_' if grp == 'cards' else grp + '_') + kind, V, F, np.clip(np.array(C_) / SC, 0, 1)); o.data.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(U, np.float32).ravel()); o.data.uv_layers.new(name='Sway').data.foreach_set('uv', np.array(SW, np.float32).ravel()); o.data.materials.append(tex_material(kind)); K.objs[o.name] = o
        if par: o.parent = par
    col = []
    for c in K.col:
        e = {k: v for k, v in c.items() if k not in ('x', 'y', 'rot')}; e['x'] = c['x']; e['z'] = -c['y']
        if c['t'] == 'b': e['a'] = c['rot']
        col.append({k: (round(float(v), 3) if isinstance(v, (float, np.floating)) else v) for k, v in e.items()})
    an = K.anchors; L = dict(scale=SC, gain=GAIN, colliders=col, height=HGT, sun=g2t(P.tosun) if P.tosun is not None else [0, 1, 0], bounds=[*P.x, *P.y], own=['ground_light', 'ground_mask'] + list(P.own), at={k: dict(p=g2t(v['p']), **({'f': v['f']} if v['f'] is not None else {})) for k, v in P.at.items()}, doors={k: dict(p=g2t(v['p']), d=g2t(v['d']), w=v['w']) for k, v in P.knobs.items()})
    if P.lit: L['lit'] = list(P.lit)
    if 'marks' in an: L['marks'] = {k: dict(p=g2t(v['p']), n=g2t(v['n'])) for k, v in an['marks'].items()}
    if 'windows' in an: L['windows'] = [dict(i=v['i'], p=g2t(v['p']), n=g2t(v['n']), w=round(float(v['w']), 3), h=round(float(v['h']), 3)) for v in an['windows']]
    L['trees'] = [dict(id=t['id'], p=g2t((t['x'], t['y'], float(gh(t['x'], t['y'])))), top=g2t(t['top']), r=t['r']) for t in an.get('trees', [])]
    for k in ('lamps', 'smoke', 'perches', 'rays'): L[k] = [g2t(p) for p in an.get(k, [])]
    L['peeps'] = [dict(p=g2t(q['p']), n=g2t(q['n']), w=round(q['w'], 3), h=round(q['h'], 3)) for q in an.get('peeps', [])]; L['ponds'] = [[q[0], -q[1], q[2], q[3]] for q in P.ponds]; L.update(P.extra); json.dump(L, open(out + '/layout.json', 'w'))
    for n in K.objs: K.objs[n].hide_render = False
    for n in P.props: bpy.data.objects.remove(K.objs.pop(n))
    export_glb([o for o in K.objs.values() if o.parent is None], f'{tmp}/raw.glb' if P.pools else f'{out}/{P.name}.glb', export_normals=False)
    if P.pools: keep(); pools.run(tmp, out)
    for f in P.own:                                        # its own lettering, and anything else nobody else wants
        from PIL import Image
        src = f'{TEX}/{f}_{P.name}.png'; im = Image.open(src if os.path.exists(src) else f'{TEX}/{f}.png'); im.save(f'{out}/{f}.webp', quality=94, method=5, exact=im.mode == 'RGBA')
    tri = {n: sum(len(p.vertices) - 2 for p in o.data.polygons) for n, o in K.objs.items() if o.type == 'MESH'}; log('triangles', sum(tri.values()), 'groups', len(tri), sorted(tri.items(), key=lambda q: -q[1])[:8]); shelf(); log('done', sum(os.path.getsize(out + '/' + f) for f in os.listdir(out)) // 1024, 'KB')
def shelf():
    """the tiling textures every place shares, kept on one shelf"""
    from PIL import Image
    d = ASSETS + '/tex'; skip = ('ground_', 'signs', 'shade', 'sky_world', '_', 'w_'); 
    for f in os.listdir(TEX):
        if not f.endswith('.png') or f.startswith(skip): continue
        src, dst = f'{TEX}/{f}', f'{d}/{f[:-4]}.webp'
        if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src): continue
        im = Image.open(src); im.save(dst, quality=90 if f in ('face_nell.png', 'eye_nell.png') else 86, method=5, exact=im.mode == 'RGBA')
