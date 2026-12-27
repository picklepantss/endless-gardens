"""The Valley of Bells. Lavender to the shoulder, towers that lean over to listen, a brook, a bridge that dislikes being hurried, an old wood,
a house with the front taken off, and a tram that would rather not. Plan: x east, y north. The sun is going down in the east-north-east, where it likes it."""
from place import *
P.name = 'valley'; P.x, P.y = (-4, 96), (-18, 26); P.st = .5; P.see = .7; P.rough = 1.5; P.tosun = sunfrom(62, 13); P.sun = ((1, .74, .46), 7.4, .03); P.fill = ((.80, .16, -.58), (1, .80, .68), 1.55, 1.5); P.env = 'w_valley'; P.envk = 2.7; P.envc = (1, .82, .66)
P.least = (.215, .160, .135); P.leaf = (.30, .235, .235); P.res = 2560; P.own = ['signs']; P.cuts = ((84.05, 84.40), (3.25, 6.75)); P.groundc = (.36, .27, .27)
IN_, PA_, G_, KO, MI, RE = '#3a2a38', '#ecd9b0', 'goudy-bookletter-1911', 'kotta-one', 'milonga', 'reenie-beanie'; SANDY = np.array([1.06, .94, .78]); MAU = np.array([1.0, .90, .92]); LAV = hexc('#b79bd8')
LB = (('RAIN ON A TIN ROOF', 'Tuesday'), ('TWO PEOPLE', 'not arguing'), ('KETTLE,', 'just before'), ('A CAT', 'changing its mind'), ('NELL', 'laughing so hard she has to sit down'), ('SNOW', 'landing on snow'), ('SOMEBODY', 'being let in'), ('A PENNY', 'found'))
signs.atlas('valley', [('vale', 640, 170, '#d9c294', IN_, [('THE VALLEY OF BELLS', G_, 50), ('Kindly listen where you are going', RE, 54)]), ('notfar', 420, 110, '#d9c294', IN_, ('NOT FAR NOW', KO, 46)), ('planks', 330, 74, '#b98a44', IN_, ('PLANKS TO DATE', G_, 32), dict(border=False)),
    ('front', 440, 150, PA_, '#8a3a2c', [('FRONT STEPS', KO, 36), ('Please come round the back.', RE, 46)]), ('knock', 230, 90, '#5f7a68', '#f6e6bd', ('Do knock', MI, 40)), ('stop', 330, 330, '#b98f5a', '#6a4a34', [('REQUEST', KO, 44), ('STOP', KO, 74), ('ask nicely', RE, 50)]), ('nine', 170, 170, '#7a3a2c', '#ffe0a0', ('9', MI, 130)), ('nottoday', 300, 130, PA_, IN_, [('Not today,', RE, 54), ('thank you.', RE, 54)], dict(border=False)),
    ('time', 330, 250, PA_, IN_, [('NUMBER NINE', KO, 38), ('Lantern Row and back', G_, 28), ('LAST CAR', KO, 26), ('31 Aug. 1982, before supper', RE, 42)]), ('crack', 330, 120, '#8a7a4a', '#ffe6b0', [('ONE BELL, LARGE', KO, 30), ('Said it all at once.', RE, 40)], dict(border=False)), ('ringer', 270, 110, PA_, IN_, [('RINGER OUT.', KO, 30), ('You will have heard.', RE, 38)]),
    *[(f'arm{i}', 380, 84, c, i_, (s, f, z)) for i, (c, i_, s, f, z) in enumerate((('#d9c294', IN_, 'THE BRIDGE', G_, 44), ('#8f5a3c', '#ffe6b0', 'trams (resting)', MI, 44), ('#5f7a68', '#f6e6bd', 'THE BOROUGH, UP', KO, 34), ('#d9c294', '#8a3a2c', 'Morrow. quietly', RE, 54)))],
    *[(f'bb{i}', 190, 62, '#e2cfa2', IN_, (s, G_, 27), dict(border=False, wear=.3)) for i, s in enumerate(('FRONT DOOR', 'NURSERY', 'THE SEA', 'LATER', 'COOK', 'NOBODY'))],
    *[(f'lb{i}', 230, 110, '#f0dfb8', IN_, [(a, KO, 23), ('laughing so hard', RE, 25), ('she has to sit down', RE, 25)] if i == 4 else [(a, KO, 25), (b, RE, 31)], dict(border=False, wear=.25)) for i, (a, b) in enumerate(LB)]], .8)
rr = np.random.default_rng(62)
def slab(c, size, r=.03, n=(3, 3, 2), rot=None, col=(1, 1, 1), jit=.01, uv=.5, seed=0, f=2.):
    """setkit's soft-cornered block with one bevel instead of two. nobody has counted yet"""
    h = np.array(size, float) / 2; r = min(r, h.min() * .98); V, F = [], []; k = 0
    for ax in range(3):
        i, j = [(1, 2), (2, 0), (0, 1)][ax]; gi, gj = [np.unique(np.concatenate([[-1, 1], np.linspace(-1 + r / h[a], 1 - r / h[a], max(2, n[a] - 1 if n[a] > 3 else 2))])) for a in (i, j)]
        for sg in (1, -1):
            A, B = np.meshgrid(gi, gj, indexing='ij'); P = np.zeros((*A.shape, 3)); P[..., ax] = sg; P[..., i] = A; P[..., j] = B; P = P * h; q = np.clip(P, -(h - r), h - r); d = P - q; P = q + d / (np.linalg.norm(d, axis=-1, keepdims=True) + 1e-9) * r
            m = P.shape[0] * P.shape[1]; ix = np.arange(m).reshape(P.shape[:2]) + k; fq = np.stack([ix[:-1, :-1], ix[1:, :-1], ix[1:, 1:], ix[:-1, 1:]], -1).reshape(-1, 4); V.append(P.reshape(-1, 3)); F.append(fq if sg > 0 else fq[:, ::-1]); k += m
    V = np.concatenate(V); F = np.concatenate(F); nn = V / (np.linalg.norm(V, axis=1, keepdims=True) + 1e-9); V = V + nn * (n3(V + np.array([seed * 3.1, seed * 1.7, seed]), f, seed)[:, None] * jit); U = uv_box(V, F, uv) + np.random.default_rng(abs(int(seed))).random(2) * 3
    if rot is not None: V = V @ np.asarray(rot).T
    return V + np.asarray(c, float), F, U, np.tile(np.asarray(col, float), (len(V), 1))
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def curve(pts, n=4):
    p = np.array(pts, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(q) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = q[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out + [p[-1]])

# ------------------------------------------------------------ the lie of the land
BROOK = curve([(-6, 10.5), (1, 7.8), (7, 5.0), (12, 4.3), (18, 5.0), (26, 6.4), (33, 7.2), (37.4, 6.0)]); RAV = curve([(36.9, 6.6), (39.4, 4.2), (40.8, 0), (40.6, -5), (40.4, -10), (41.2, -14), (40, -20)])
ROAD = curve([(-4, -6.6), (3, -6), (9, -4.4), (16, -4.6), (24, -2.8), (30, -1.7), (35.6, -1.0)]); ROAD2 = curve([(45.8, 1.45), (48.2, 3.0), (50.6, 4.5), (55, 4.1), (59, 2.5), (62.4, 2.75)]); LEDGE = curve([(50.2, 4.6), (49.4, 8.4), (46.2, 11.6), (40, 13.3), (33, 14.0), (27, 12.7), (22, 10.9)]); RAIL = curve([(93, 5), (84, 5), (76, 5), (71, 5), (67, 4.4), (63, 3.1), (59.6, 1.0), (57.4, -2.6), (56.6, -7.4), (57, -13), (58.5, -19)], 5)
BA, BB = np.array([35.3, -1.05]), np.array([46.1, 1.5]); BL = math.dist(BA, BB); BD = (BB - BA) / BL; BN = np.array([-BD[1], BD[0]])          # along the bridge; BN = to the left of somebody going east
rect = lambda p, x0, x1, y0, y1: np.maximum(np.abs(p[..., 0] - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(p[..., 1] - (y0 + y1) / 2) - (y1 - y0) / 2)
def land(x, y):
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); p = np.stack([x, y], -1); yb = np.interp(x, BROOK[:, 0], BROOK[:, 1]); wob = .09 * np.sin(.41 * x + .3) * np.cos(.53 * y + .4) + .05 * np.sin(1.1 * x + .8 * y)
    z = wob + 2.4 * (1 - ss(4.5, 16.5, x)) + .25 * ss(44, 50, x); k = ss(1.0, 2.9, y - yb) * (1 - ss(46, 50, x)); z = z * (1 - k) + (2.6 - 2.25 * ss(33, 49, x) + wob * .6) * k
    z = z + 4.4 * ss(16.4, 26, y) + 3.6 * ss(-12.0, -18, y); dr = seg_dist(p, RAIL); z = z + 3.2 * ss(59.6, 63.6, x) * (1 - ss(69.4, 72.0, x)) * ss(2.05, 4.3, dr) * (1 - .35 * ss(6, 14, np.abs(y - 3)))
    q = ss(3.6, 7.4, np.abs(y - 5)); foot = ss(84.05 - 4.4 * q, 84.38 + 3.8 * q, x); z = z + (4.8 + 5.4 * ss(86, 96, x)) * foot * np.where((np.abs(y - 5) < 1.72) & (x > 83), 0, 1)
    z = np.where((np.abs(y - 5) < 1.72) & (x > 82), .12, z)
    st = (np.abs(x - 11.5) < .98) & (y > 5.7) & (y < 10.0); z = np.where(st, np.minimum(z, np.maximum((y - 6.4) / 3.3 * 2.6 - .16, .02)), z)
    d = seg_dist(p, BROOK); k = ss(.75, 2.0, d); z = np.where(x < 38.2, -.52 * (1 - k) + z * k, z); d = seg_dist(p, RAV); k = ss(1.6, 4.7, d); return (-3.2 + .22 * np.sin(x * 1.7) * np.cos(y * 1.3)) * (1 - k) + z * k
P.gh = land
trunks = []
def path_(p):
    q = np.minimum.reduce([seg_dist(p, ROAD) - 1.12, seg_dist(p, ROAD2) - 1.0, seg_dist(p, LEDGE) - .74, rect(p, 13.4, 22.4, 9.2, 12.4) + .1, seg_dist(p, [(13.6, 10.2), (11.5, 10.1), (11.5, 9.4)]) - .62, seg_dist(p, [(11.5, 6.6), (11.4, 5.5)]) - .6, seg_dist(p, [(11.3, 3.3), (10.4, -.6), (9.4, -4.4)]) - .52, rect(p, 71.4, 83.8, 1.4, 8.3), seg_dist(p, [(71.4, 7.0), (74.4, 9.0)]) - .7])
    return np.where(seg_dist(p, RAV) < 3.6, 9., q)
def soil_(p): return np.minimum.reduce([seg_dist(p, RAIL) - 1.15, seg_dist(p, RAV) - 3.0, seg_dist(p, BROOK) - 1.35] + [np.hypot(p[..., 0] - t[0], p[..., 1] - t[1]) - t[2] * 1.9 for t in trunks])
P.path = path_; P.soil = soil_
def fence(pts, h=.55, id='edge', thick=.10, z=None):
    """as far as she goes. low, so that the camera may look over it"""
    p = [np.array(q, float) for q in pts]
    for a, b in zip(p[:-1], p[1:]):
        L = np.linalg.norm(b - a); n = max(1, int(L / 2.2))
        for i in range(n): u, v = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; m = (u + v) / 2; zs = [float(land(*q)) for q in (u, m, v)] if z is None else [z]; K.box(*m, np.linalg.norm(v - u) / 2 + .04, thick, math.atan2(*(b - a)[::-1]), min(zs) - 1, max(zs) + h, 'leaf', id=id)

# ------------------------------------------------------------ trees that were here first
BARK, MOSSC = np.array([.80, .60, .50]), np.array([.86, .84, .40]); RUS = [np.array(q) for q in ((2.05, 1.25, .58), (1.85, 1.00, .58), (1.75, .92, .88), (1.95, 1.45, .58), (1.60, .84, .92))]
def normals(v, f): n = np.zeros_like(v); t = v[f[:, :3]]; m = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); [np.add.at(n, f[:, i], m) for i in range(3)]; return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
def giant(name, x, y, r=1.1, H=8., seed=0, lean=(0., 0.), limbs=5, tris=2700, vines=1., canopy=1., hollow=None, fork=None, face=0., g=None, low=0, bare=()):
    q = np.random.default_rng(seed + 7000); z0 = float(land(x, y)) - .12; g = K.group(g or name, (x, y, 0)); trunks.append((x, y, r)); c = Clay(); ph = q.uniform(0, TAU); T = np.linspace(0, 1, 9); hT = H * .62
    ax = lambda t: np.array([lean[0] * t ** 1.4 + .34 * r * math.sin(t * 5.2 + ph) * t, lean[1] * t ** 1.4 + .34 * r * math.cos(t * 4.4 + ph) * t, hT * t]); rad = lambda t: r * (1.0 + .62 * math.exp(-t * hT / .8) - .30 * t + .06 * math.sin(t * 17 + ph)); c.add(path([ax(t) for t in T], [rad(t) for t in T]), BARK, .1)
    for k in range(7):                                             # feet
        a = TAU * k / 7 + q.normal(0, .22); w = q.uniform(-.5, .5); u = lambda R, z, b=0.: np.array([math.cos(a + b) * R * r, math.sin(a + b) * R * r, z]); c.add(path([u(.62, q.uniform(1.2, 2.1)), u(1.12, .78, w * .2), u(1.75, .30, w * .5), u(2.6, .10, w * .8), u(3.5, -.10, w * 1.1)], [.40 * r, .33 * r, .23 * r, .13 * r, .05]), BARK * q.uniform(.9, 1.08), .16)
    for k in range(6): a = q.uniform(0, TAU); t = q.uniform(.12, .85); s = q.uniform(.22, .48) * r; c.add(ell(ax(t) + rad(t) * .86 * np.array([math.cos(a), math.sin(a), 0]), (s, s, s * q.uniform(.7, 1.2))), BARK * 1.05, .18)          # things it has thought better of
    for k in range(6):                                             # and the grooves the years went down
        a = ph + TAU * k / 6 + q.normal(0, .2); tw = q.uniform(.5, 1.3); c.cut(path([ax(t) + rad(t) * 1.03 * np.array([math.cos(a + tw * t), math.sin(a + tw * t), 0]) for t in np.linspace(.03, .97, 8)], [.055 * r, .10 * r, .11 * r, .10 * r, .10 * r, .09 * r, .08 * r, .05 * r]), .14, BARK * .55)
    if hollow: a, hz, hs = hollow; t = hz / hT; c.cut(ell(ax(t) + rad(t) * .95 * np.array([math.cos(a), math.sin(a), 0]), (hs * .8, hs * .8, hs * 1.25)), .10, BARK * .22)
    tips = []; L_ = [(math.radians(q_[0]), *q_[1:]) for q_ in fork] if fork else [(ph + TAU * k / limbs + q.normal(0, .25), q.uniform(.72, 1.0), q.uniform(.40, .90), q.uniform(3.0, 4.8)) for k in range(limbs)]
    for a, t, lift, ln in L_:
        p = ax(t); Q = [p]; b, e = a, lift
        for i in range(9): b += q.normal(0, .20); e += q.normal(0, .20) - (.08 if i > 4 else 0); Q.append(Q[-1] + ln / 9 * np.array([math.cos(b) * math.cos(e), math.sin(b) * math.cos(e), math.sin(e)]))
        R_ = np.interp(np.linspace(0, 1, 10), (0, .15, .5, 1), (.52 * r, .36 * r, .22 * r, .05)); c.add(path(Q[:4], list(R_[:4])), BARK, .22); Qw = np.array(Q[3:]) + [x, y, z0]; K.add(g, tube(Qw, R_[3:] * 1.04, 8, BARK * q.uniform(.92, 1.08), (.55, .45), rfun=lambda a_, u_: 1 + .18 * np.cos(a_ * 3 + u_ * 7)), 'bole', True); tips.append((np.array(Q) + [x, y, z0], R_))
    ex = r * 3.7 + .2; tp = ax(1.); reach = max(np.abs(np.array([q_ - [x, y, z0] for Q, _ in tips for q_ in Q[:4]])).max() if tips else 0, ex) + r * .5
    v, f, cc = c.mesh((-ex, -ex, -.35), (ex, ex, max(hT, *(Q[3][2] - z0 for Q, _ in tips)) + r * .9), max(.10, r * .125), tris); f = np.asarray(f); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; f = f[np.sort(np.unique(np.sort(f, 1), axis=0, return_index=True)[1])]; n = normals(v, f); w = v + [x, y, z0]; v = v + n * (n3(w * [1, 1, .35], 3.1, seed)[:, None] * .055 * r); up = np.clip(n[:, 2] * 1.1 - .12 + .45 * n3(w, 1.2, seed + 4), 0, 1)[:, None] * np.clip(1.5 - v[:, 2:3] / hT * .8, .2, 1)
    cc = mix(cc * (.92 + .16 * n3(w, .8, seed + 2))[:, None], MOSSC * (.9 + .25 * n3(w, 2.2, seed + 5))[:, None], up * .85); U = uv_box(v, f, .42 / max(r, .7)); K.add(g, (v + [x, y, z0], f, U, cc), 'bole', True); K.cyl(x, y, r * 1.12, z0 - 1, z0 + H, 'tree', id=name)
    for k in range(5): a = q.uniform(0, TAU); R = r * q.uniform(1.5, 2.6); K.card('c_fern', (x + math.cos(a) * R, y + math.sin(a) * R, float(land(x + math.cos(a) * R, y + math.sin(a) * R)) - .04), q.uniform(.8, 1.3), q.uniform(.6, 1.0), a + math.pi / 2 + q.normal(0, .5), tint=(1.05, .98, .9))
    for li, (Q, R_) in enumerate(tips):
        for i in range(2, 10):
            if q.random() < .62 * vines and i < 9 and li not in bare: h = min(q.uniform(1.1, 2.7), Q[i][2] - float(land(Q[i][0], Q[i][1])) - 1.9 - low); h > .7 and K.card('c_vine', Q[i] - [0, 0, R_[i] * .6], q.uniform(.9, 1.5), -h, q.uniform(0, TAU), tint=np.array([1.16, .98, .96]) * q.uniform(.95, 1.25), sway=.8)
        for i in (4, 6, 8):                                        # and a few twigs that never settled on a direction
            b, e = q.uniform(0, TAU), q.uniform(-.2, .9); W_ = [np.array(Q[i])]
            for _ in range(5): b += q.normal(0, .55); e += q.normal(0, .45); W_.append(W_[-1] + .36 * np.array([math.cos(b) * math.cos(e), math.sin(b) * math.cos(e), math.sin(e)]))
            K.add(g, tube(W_, np.linspace(R_[i] * .55 + .02, .012, 6), 4, BARK * .9, (.8, .6)), 'bole', True)
        if canopy:
            for i in ((9,) if li in bare else (6, 8, 9)):
                s = .34 if li in bare else q.uniform(.62, 1.10) * (1.15 if i == 9 else .85); tn = RUS[q.integers(5)] * q.uniform(.85, 1.1); o = Q[i] + q.normal(0, .25, 3) + [0, 0, s * .40]; pt = ball(o, (s * 1.2, s * 1.2, s * .66), tn, 9, 6); pv = np.asarray(pt[0]); K.add(g, (pv + (n3(pv, 1.9, seed) * .42 + n3(pv, 4.3, seed + 1) * .16)[:, None] * (pv - o), pt[1], uv_box(pv, pt[1], .45), pt[3] * (.72 + .38 * np.clip((pv[:, 2:3] - o[2]) / s + .4, 0, 1))), 'hedge', True)
                for j in range(int(13 * canopy)): d = unit(q.normal(0, 1, 3) * [1, 1, .55]); e_ = o + d * s * [1.15, 1.15, .66]; w_ = s * q.uniform(.75, 1.25); K.card('c_leaves', e_ - [0, 0, w_ * .42], w_, w_ * q.uniform(.75, 1.0), q.uniform(0, TAU), tint=tn * q.uniform(.66, 1.05), sway=.5)
    return ax, rad, z0

# ------------------------------------------------------------ towers. they lean because they are listening
def tower(name, x, y, H, w, seed, lean=(.0, .0), near=False, z=None, swing=False, tint=1., bell=True, g=None):
    q = np.random.default_rng(seed + 8000); z = float(land(x, y)) - .4 if z is None else z; g = K.group(g or name, (x, y, z)); hb = H * .66; S_ = SANDY * tint; bw = w * 1.06; hr = H * .34; k_ = USC if near else USC * .6
    def bend(v): v = np.array(v, float); t = np.clip(v[..., 2:3] / H, 0, 1.4); out = v.copy(); out[..., :2] += np.array(lean) * H * t ** 1.7; return out + [x, y, z]
    put = lambda part, mat, sm=True, gg=g: K.add(gg, (bend(part[0]), *part[1:]), mat, sm); sq = lambda a, t: (np.abs(np.cos(a)) ** 5 + np.abs(np.sin(a)) ** 5) ** (-.2)
    n = 9 if near else 5; pr = [(w * .62 * (1.10 - .16 * i / n + (.10 if i == 0 else 0)), hb * i / n) for i in range(n + 1)]; p = lathe((0, 0, 0), pr, S_, 20 if near else 12, (k_, k_), rfun=sq); v = p[0] + wob3(p[0], .05 * w, 1.1 / w, seed); t = (v[:, 2:3] / hb); put((v, p[1], p[2], S_ * mix(.86, 1.08, t) * (1 + .13 * n3(v, .7, seed))[:, None]), 'oldstone')
    for zz, e, h in ((hb * .52, .56, .30), (hb, .66, .42), (H * .845, .68, .34)): put(slab((0, 0, zz), (w * e * 2.0, w * e * 2.0, h * w * .28 + .10), .06, (3, 3, 2), None, S_ * 1.1, .03, k_, seed) if near else plank((-w * e, 0, zz), (w * e, 0, zz), w * e * 2, h * w * .28 + .10, UP, S_ * 1.1, n=2, uv=(k_, k_)), 'oldstone')
    zb, zt = hb + .1, H * .845
    for i in range(4):                                             # where the bell lives
        a = math.pi / 2 * i; c_, s_ = math.cos(a), math.sin(a); R2 = np.array([[c_, -s_, 0], [s_, c_, 0], [0, 0, 1.]]); hw = w * .56
        for sx in (-1, 1): put(slab(R2 @ np.array([sx * hw * .80, -hw * .80, (zb + zt) / 2]), (w * .26, w * .26, zt - zb), .04, (2, 2, 4), rotm(0, 0, a), S_ * q.uniform(.95, 1.08), .03, k_, seed + i) if near else plank(R2 @ np.array([sx * hw * .80, -hw * .80, zb]), R2 @ np.array([sx * hw * .80, -hw * .80, zt]), w * .26, w * .26, R2 @ np.array([0, 1., 0]), S_, n=2, uv=(k_, k_)), 'oldstone') if sx > 0 else None
        m = 6 if near else 4; A_ = [(-hw * .62 + hw * 1.24 * j / m) for j in range(m + 1)]; top = lambda X: zt - .02; arc = lambda X: zt - w * .16 - (w * .50) * (1 - math.sqrt(max(0, 1 - (X / (hw * .62)) ** 2))); V, F = [], []
        for X in A_:
            for Y in (-hw * .98, -hw * .74): V += [R2 @ np.array([X, Y, arc(X)]), R2 @ np.array([X, Y, top(X)])]
        for j in range(m): b = j * 4; F += [(b, b + 4, b + 5, b + 1), (b + 2, b + 3, b + 7, b + 6), (b, b + 2, b + 6, b + 4)]
        V = np.array(V); F = np.array(F); put((V, F, uv_box(V, F, k_), np.tile(S_ * 1.02, (len(V), 1))), 'oldstone', False)
    rc = [hexc('#9a5f52'), hexc('#b58a5a'), hexc('#8c6a70'), hexc('#a8764a')][q.integers(4)] * 1.25; sg = 12 if near else 8; pr = [(w * .86, 0), (w * .70, hr * .07), (w * .50, hr * .22), (w * .34, hr * .45), (w * .17, hr * .75), (.03 * w, hr)]; p = lathe((0, 0, zt + .02), pr, rc, sg, (.5, .5), rfun=sq, capA=True); put((p[0], p[1], p[2], rc * (1 + .12 * n3(p[0], 1.1, seed))[:, None]), 'shingle', near)
    put(lathe((0, 0, zt + hr - .05), [(.05, 0), (.03, .3), (.10, .42), (.10, .52), (.02, .62)], BRASS, 8), 'metal')
    if near:          # an ear trumpet. the vane is not for the wind
        e = np.array([0, 0, zt + hr + .75]); put(tube([e + [-.55, 0, -.05], e + [-.20, 0, -.06], e + [.10, 0, .0], e + [.42, 0, .14], e + [.62, 0, .24]], [.035, .05, .09, .20, .36], 12, BRASS * .95, capB=False), 'metal'); put(flip(tube([e + [-.20, 0, -.06], e + [.10, 0, .0], e + [.42, 0, .14], e + [.61, 0, .238]], [.03, .07, .18, .34], 12, BRASS * .5, capB=False)), 'metal'); put(tube([e - [0, 0, .75], e - [0, 0, .02]], [.03, .025], 6, IRON), 'metal')
    if bell:
        bs = w * .40; cb = bend(np.array([[0, 0, zt - w * .14]]))[0]; bc = BRASS * [.80, .82, .85]; bp = lathe(cb - [0, 0, bs * 1.55], [(bs * .98, 0), (bs * .84, bs * .12), (bs * .66, bs * .45), (bs * .55, bs * .9), (bs * .46, bs * 1.2), (bs * .20, bs * 1.42), (bs * .06, bs * 1.55)], bc, 16 if near else 10); gb = K.group(name + '_bell', cb) if swing else g; K.add(gb, bp, 'metal', True); K.add(gb, flip(lathe(cb - [0, 0, bs * 1.55], [(bs * .95, 0), (bs * .60, bs * .5), (bs * .42, bs * 1.2), (.02, bs * 1.3)], bc * .45, 12)), 'metal', True); K.add(gb, tube([cb - [0, 0, bs * .4], cb - [0, 0, bs * 1.62]], [.03, .05], 6, IRON), 'metal', True); K.add(gb, ball(cb - [0, 0, bs * 1.66], bs * .15, IRON * 1.4, 8, 6), 'metal', True)
        K.add(g, plank(bend([[-w * .5, 0, zt - w * .12]])[0], bend([[w * .5, 0, zt - w * .12]])[0], .20, .20, UP, WOODC * .8), 'wood')
    return bend

# ------------------------------------------------------------ the gate, and the town behind it
g = K.group('st_gate'); GY = -6.35; GS = GY + 18.4; gz = 2.36; gp = pierced(g, (-2.4, -18.4), (-2.4, 26), -.6, 8.4, [(GS - .98, GS + .98, gz, gz + 3.0, 'arch')], 1.3, ('oldstone', 'oldstone'), (SANDY, SANDY), (USC, USC), .8, solid=False, seed=4, wob=.12, only=1, top=True)
O.arch(lambda x, y, o=0.: gp(GS + x, gz + y, .66 + o), 1.96, 3.0, g, r=.17, seed=5); K.box(-2.4, -13.0, .65, 5.6, 0, -1, 9, 'stone', wall=1); K.box(-2.4, 10.4, .65, 15.7, 0, -1, 9, 'stone', wall=1); K.box(-3.0, GY, .08, 1.0, 0, 0, 6, 'stone', id='gate')
for y, s in ((-12.6, 1.), (-9.2, 1.15), (-3.4, 1.15), (1.6, 1.), (8.4, .9)): K.add(g, slab((-1.72, y, 3.6 * s), (.75, 1.05, 7.4 * s), .08, (2, 3, 8), rotm(0, -.045, 0), SANDY * rr.uniform(.9, 1.05), .05, USC, int(y * 7) % 90), 'oldstone', True)
K.group('g_lamp', light='none'); K.add('g_lamp', facing(sheet(lambda u, v: (-3.02, GY - 1.0 + 2.0 * u, gz + 3.0 * v), 5, 6, lambda u, v: np.array([1.2, .80, .44]) * (.35 + .65 * v)), (1, 0, 0)), 'lamp'); light(-1.6, GY, gz + 2.1, 26, (1, .70, .40), .2)
lantern(-1.25, GY + 1.75, gz + 2.5, arm=(-1.75, GY + 1.75, gz + 2.7), s=1.3, e=34); lantern(-1.25, GY - 1.75, gz + 2.5, arm=(-1.75, GY - 1.75, gz + 2.7), s=1.3, e=34); sign(g, 'vale', (-1.66, GY, gz + 3.72), 2.3, .60, (0, 1, 0), (0, 0, 1))
for i in range(4): K.add(g, slab((-2.6 + i * .42, GY, gz - .03 - i * .015), (.44, 2.1, .16), .03, (2, 5, 2), None, SANDY * rr.uniform(.9, 1.08), .012, USC, 300 + i), 'oldstone', True)
at('borough', -.9, GY, 90); at('start', -.9, GY, 90)
g = K.group('far_town'); q = np.random.default_rng(9)          # up there: everybody one has just met, having their supper
for i in range(34): d_ = i % 3; y = -24 + (i // 3) * 4.3 + d_ * 1.5 + q.normal(0, .9); far(-5.0 - d_ * 4.4 - q.uniform(0, 1.6), y, q.uniform(1.5, 2.9) * (1 + .12 * d_), q.uniform(2.6, 5.2) + d_ * 2.2 + (5.5 if i in (13, 20) else 0), 60 + i, 5.0 + d_ * 2.0 + 1.6 * math.sin(y * .16 + 1), k=.66 * q.uniform(.85, 1.15), g=g)
for i in range(5): y = -20 + i * 10.4; K.add(g, slab((-14, y, 4), (17, 12, 9 + 2 * math.sin(i * 2.1)), 1.5, (4, 4, 3), rotm(0, 0, i), SANDY * .8, .5, .18, i), 'oldstone', True)

# ------------------------------------------------------------ the road down
g = K.group('st_near')
for (x, y), h in (((2.6, -8.1), 1.0), ((6.8, -6.9), .8), ((3.2, -3.9), 1.1), ((7.6, -2.6), .9)): O.rock(x, y, float(land(x, y)) - .05, h * .8, int(x * 31), g=g); O.rock(x + .7, y - .3, float(land(x + .7, y)) - .08, h * .45, int(x * 37), g=g)
fence([(-1.7, GY - 1.3), (1.6, -7.7), (6.0, -8.0), (9.0, -12.9)]); fence([(-1.7, GY + 1.3), (2.2, -4.3), (4.4, -.4), (4.8, 3.4)])          # the lavender is too thick to push through up here
px, py = 12.6, -2.7; pz = float(land(px, py)); O_ = np.array([px, py, pz]); K.add(g, tube([O_ - [0, 0, .2], O_ + [.03, .02, 1.2], O_ + [-.03, .0, 2.55]], [.085, .070, .055], 9, WOODC * .95, (3, 1.4)), 'wood', True); K.add(g, lathe(O_ + [-.03, 0, 2.52], [(.09, 0), (.15, .10), (.12, .20), (.03, .30)], BRASS, 12), 'metal', True); K.cyl(px, py, .15, pz - 1, pz + 2.6, 'wood', id='signpost')
for i, (z, a) in enumerate(((2.26, 88), (2.03, 77), (1.80, 246), (1.57, 24))):
    d = np.array([math.sin(math.radians(a)), math.cos(math.radians(a)), .03 * (-1) ** i]); n_ = np.array([d[1], -d[0], 0]); o = O_ + [0, 0, z]; K.add(g, plank(o + d * .02, o + d * 1.02, .20, .032, n_, WOODC * rr.uniform(.8, 1.1), n=4), 'wood'); K.add(g, plank(o + d * 1.0, o + d * 1.12, .20, .032, n_, WOODC, taper=.1, n=2), 'wood')
    for sd in (1, -1): p4 = [o + n_ * sd * .021 + d * (.52 + sd * q_ * .44) + UP * h for q_, h in ((-1, -.085), (1, -.085), (1, .085), (-1, .085))]; (a_, b_, c_, d_) = UVS[f'arm{i}']; K.add(g, facing(quad([p4[0], p4[1], p4[2], p4[3]] if sd > 0 else p4, (1, 1, 1), ((a_, b_), (c_, b_), (c_, d_), (a_, d_))), n_ * sd), 'signs')
P.extra['signpost'] = g2t(O_)
# a board of servants' bells, from a house that has gone. it still answers
bx, by = 17.4, -9.2; bz = float(land(bx, by)); dB = unit(np.array([.94, .34, 0])); nB = np.array([-dB[1], dB[0], 0]); BP = lambda s, z, o=0.: np.array([bx, by, bz]) + dB * s + nB * o + UP * z
for s in (-1.12, 1.12): K.add(g, tube([BP(s, -.3), BP(s * 1.01, 1.0), BP(s, 2.25)], [.075, .06, .055], 8, WOODC * .8), 'wood', True); K.cyl(*BP(s, 0)[:2], .10, bz - 1, bz + 2.2, 'wood', id='bellboard')
K.add(g, plank(BP(-1.3, 1.78), BP(1.3, 1.78), .52, .05, nB, hexc('#7a5a44'), n=7), 'wood'); K.add(g, plank(BP(-1.42, 2.13, .10), BP(1.42, 2.13, .10), .42, .035, UP + nB * .5, WOODC * .8, n=5), 'wood'); K.box(*BP(0, 0)[:2], 1.2, .06, math.atan2(dB[1], dB[0]), bz + 1.3, bz + 2.2, 'wood', id='bellboard')
P.extra['board'] = [g2t(BP((i - 2.5) * .42, 1.62, .10)) for i in range(6)]; P.extra['boardn'] = g2t(nB)
for i in range(6):
    s = -(i - 2.5) * .42; gb = K.group(f'sbell_{i}', BP(s, 1.93, .11)); K.add(gb, tube([BP(s, 1.93, .02), BP(s, 1.96, .10), BP(s + .03, 1.88, .15), BP(s, 1.82, .12), BP(s, 1.76, .115)], [.008] * 5, 5, IRON * 1.4), 'metal', True); K.add(gb, lathe(BP(s, 1.665, .115), [(.066, 0), (.058, .012), (.040, .05), (.030, .085), (.010, .10)], BRASS, 12), 'metal', True); K.add(gb, ball(BP(s, 1.662, .115), .014, IRON * 1.6, 6, 4), 'metal', True); (a_, b_, c_, d_) = UVS[f'bb{i}']; K.add(g, facing(quad([BP(s + e * .185, z, .029) for e, z in ((1, 1.54), (-1, 1.54), (-1, 1.63), (1, 1.63))], (1, 1, 1), ((a_, b_), (c_, b_), (c_, d_), (a_, d_))), nB), 'signs')
at('board', *BP(0, 0, 1.3)[:2], math.degrees(math.atan2(-nB[0], -nB[1])) % 360)
# the bell tree
tree('bell', 25.6, -8.6, 3.9, 1.9, 5, (.5, -.3), 'c_leaves', .62); tb = K.anchors['trees'][-1]; K.g['tree_bell']['shadow'] = True
for k in range(3): K.group(f'tbells_{k}', (25.6, -8.6, 3.4))
q = np.random.default_rng(12)
for i in range(44): a = q.uniform(0, TAU); R = 2.1 * math.sqrt(q.uniform(.08, 1)); zt = 3.55 + .5 * math.cos(R) + q.normal(0, .22); ln = q.uniform(.15, .75); s = q.uniform(.045, .10); p = np.array([25.9 + math.cos(a) * R, -8.75 + math.sin(a) * R, zt]); gb = f'tbells_{i % 3}'; K.add(gb, tube([p, p - [0, 0, ln]], [.005] * 2, 3, CREAM * .8), 'canvas'); K.add(gb, lathe(p - [0, 0, ln + s * 1.5], [(s, 0), (s * .82, s * .18), (s * .60, s * .7), (s * .42, s * 1.25), (s * .10, s * 1.5)], [BRASS, hexc('#d9b98a'), hexc('#c98f5a')][i % 3] * q.uniform(.9, 1.15), 8), 'metal', True); K.add(gb, ball(p - [0, 0, ln + s * 1.52], s * .22, IRON, 5, 4), 'metal')
P.extra['belltree'] = g2t((25.6, -8.6, float(land(25.6, -8.6))))
fence([(9.0, -12.9), (36.8, -12.9)]); fence([(4.8, 3.4), (5.0, 5.0), (3.0, 7.6)], .9)
for x in np.arange(-1.2, 36, 2.1): O.rock(x + rr.normal(0, .3), float(np.interp(x, BROOK[:, 0], BROOK[:, 1])) + 1.75 + rr.normal(0, .15), .15, rr.uniform(.35, .8), int(rr.integers(900)), g=g) if not 10.2 < x < 12.8 else None
yb = lambda x: float(np.interp(x, BROOK[:, 0], BROOK[:, 1]))
for x in np.arange(-1.0, 36.4, .92):
    if 10.1 < x < 12.9: continue
    for k in range(2): e = rr.uniform(1.5, 3.0); O.rock(x + rr.normal(0, .3), yb(x) + e, float(land(x, yb(x) + e)) - .12, rr.uniform(.45, 1.15), int(rr.integers(900)), g='st_bank')
    if rr.random() < .55: y = yb(x) + 3.05; K.card('c_vine', (x, y - .18, float(land(x, y)) + .10), rr.uniform(.9, 1.5), -rr.uniform(.9, 1.7), rr.normal(0, .35), tint=(1.12, .98, .95), sway=.5)
    if rr.random() < .30: y = yb(x) + 3.2; O.root([(x, y, float(land(x, y)) + .05), (x + .2, y - .5, float(land(x, y - .5)) + .10), (x + rr.normal(0, .5), y - 1.2, float(land(x, y - 1.2)) + .08), (x + rr.normal(0, .8), y - 1.8, float(land(x, y - 1.8)) + .02)], .07, .02, 'st_bank')
fence([(x, yb(x) + 1.35) for x in np.linspace(-1.6, 10.55, 6)], .5); fence([(x, yb(x) + 1.35) for x in np.linspace(12.45, 35.8, 10)], .5); fence([(35.8, yb(35.8) + 1.4), (35.8, 4.4), (35.3, 2.4), (35.75, .18)], .55); fence([(36.3, -2.1), (35.7, -5), (35.7, -9), (36.4, -12.9)], .55)
for i, (x, y) in enumerate(((11.40, 5.30), (11.18, 4.62), (11.42, 3.92), (11.20, 3.28))): K.add(g, chip((x, y, -.20), (.66, .56, .50), rotm(0, 0, i), SANDY * rr.uniform(.92, 1.08), .10, 40 + i, 12, 8, USC), 'oldstone', True); K.cyl(x, y, .31, -1, .02, 'stone', id='stone')

# ------------------------------------------------------------ the bridge
zA, zB = float(land(*BA)) + .02, float(land(*BB)) + .02; ZD = lambda s: zA + (zB - zA) * s / BL + .55 * math.sin(math.pi * min(max(s / BL, 0), 1)); PB = lambda s, t, z=0.: np.array([*(BA + BD * s + BN * t), ZD(s) + z]); D3, N3_ = np.array([*BD, 0]), np.array([*BN, 0]); PIT = .42; S0, S1 = PIT * 10, PIT * 22; nP = int(BL / PIT) + 1
g = K.group('st_bridge')
SINK = .07          # the part that grows lies a little lower, so that a new plank can come out from under the last one
def board(gg, s, t0, t1, seed, dz=0.): q = np.random.default_rng(seed); K.add(gg, plank(PB(s + PIT / 2, t0, -.03 - dz), PB(s + PIT / 2, t1, -.03 - dz + q.normal(0, .004)), PIT - .035, .06, UP, WOODC * q.uniform(.82, 1.18) * [1.05, .97, .9], n=3, seed=seed), 'wood')
for i in range(-1, nP):
    s = i * PIT
    if S0 - PIT - .01 <= s < S1 + PIT - .01: K.group('belt_L', (*BA, 0)); K.group('belt_R', (*BA, 0)); board('belt_L', s, .03, 1.24, 500 + i, SINK); board('belt_R', s, -1.24, -.03, 540 + i, SINK)
    if not S0 - .01 <= s < S1 - .01: board(g, s, -1.27 - rr.uniform(0, .06), 1.27 + rr.uniform(0, .06), 580 + i)
for t in (-1.1, 0., 1.1): K.add(g, tube([PB(s, t, -.17) for s in np.linspace(-.3, BL + .3, 14)], [(.10, .075)] * 14, 6, WOODC * .72, ex=UP), 'wood', True)
for s in (2.6, 5.4, 8.2):                                          # legs, going down to where it is cooler
    for t in (-1.2, 1.2): f = PB(s, t * 1.35, 0); f[2] = float(land(f[0], f[1])) - .3; K.add(g, tube([PB(s, t, -.15), (PB(s, t, -.15) + f) / 2 + N3_ * .05, f], [.10, .115, .13], 8, WOODC * .7), 'wood', True)
    K.add(g, plank(PB(s, -1.45, -.32), PB(s, 1.45, -.32), .20, .16, UP, WOODC * .75), 'wood'); K.add(g, plank(PB(s, -1.2, -.4), PB(s, 1.45, -1.9), .14, .07, D3, WOODC * .7), 'wood')
for t in (-1.34, 1.34):
    pp = np.linspace(0, BL, 7)
    for i, s in enumerate(pp):
        big = i in (0, 6); h = 3.15 if big else 1.06; K.add(g, tube([PB(s, t, -.45), PB(s + .01, t * 1.01, h * .5), PB(s, t, h)], [.13, .11, .10] if big else [.062, .052, .048], 9, WOODC * rr.uniform(.8, 1.0)), 'wood', True); K.add(g, ball(PB(s, t, h + .03), .13 if big else .066, WOODC * 1.05, 9, 6), 'wood', True); big and K.cyl(*PB(s, t)[:2], .15, -1, ZD(s) + 3, 'wood', id='bridgepost')
    for z in (.94, .52):
        for a, b in zip(pp[:-1], pp[1:]): K.add(g, tube([PB(a + (b - a) * u, t, z - .13 * 4 * u * (1 - u)) for u in np.linspace(0, 1, 7)], [.017] * 7, 5, CREAM * .72), 'canvas', True)
    for i in range(12): s = (i + .5) / 12 * BL; m = PB(s, t * 1.0); K.box(m[0], m[1], BL / 24 + .03, .05, math.atan2(BD[1], BD[0]), ZD(s) - .5, ZD(s) + .62, 'wood', id='rope')
for i in range(int(BL / .5) + 1): s = i * .5 + .1; m = PB(s, 0); K.box(m[0], m[1], .27, 1.30, math.atan2(BD[1], BD[0]), ZD(s) - .5, ZD(s) - (SINK if S0 + .2 < s < S1 - .2 else 0), 'wood', id='bridge')
K.group('parcel', (34.25, .62, float(land(34.25, .62)))); set_('parcel', 'parcel', 34.25, .62, float(land(34.25, .62)), 24, 1.5, 5, tilt=(.05, .03, .0)); P.extra['parcel'] = g2t((34.25, .62, float(land(34.25, .62)) + .2))          # somebody has left it on the wrong side
for s, sd in ((0., -1), (BL, 1)):                                   # over each end, a board, and somebody keeping count
    K.add(g, plank(PB(s, -1.75, 3.02), PB(s, 1.75, 3.06), .24, .16, UP, WOODC * .8, n=6, bow=.05), 'wood'); r_ = -N3_ * (-sd); sign(g, 'notfar', PB(s, 0, 2.80) + D3 * sd * .02 + D3 * sd * .10, 1.45, .36, N3_ * sd, UP)
    r_ = N3_ * -sd; K.add(g, slab(PB(s, 0, 2.66) - D3 * sd * .12, (.16, 1.02, .46), .04, (3, 3, 3), rotm(0, 0, math.atan2(BD[1], BD[0])), BRASS * .95, .004, 1.2, 3), 'metal', True); (a_, b_, c_, d_) = UVS['planks']; c = PB(s, 0, 2.785) - D3 * sd * .206; K.add(g, facing(quad([c + r_ * e * .40 + UP * z for e, z in ((-1, -.055), (1, -.055), (1, .055), (-1, .055))], (1, 1, 1), ((a_, b_), (c_, b_), (c_, d_), (a_, d_))), -D3 * sd), 'signs')
    P.extra.setdefault('counter', []).append(dict(p=g2t(PB(s, 0, 2.60) - D3 * sd * .206), n=g2t(-D3 * sd)))
    lantern(*PB(s, 1.72, 2.55), arm=PB(s, 1.72, 3.0), s=1.0, e=24)
P.extra['bridge'] = dict(a=[float(BA[0]), float(-BA[1])], b=[float(BB[0]), float(-BB[1])], len=BL, za=zA, zb=zB, rise=.55, s0=S0, s1=S1, pitch=PIT, sink=SINK)
at('bridge_w', *PB(-1.2, 0)[:2], 77); at('bridge_e', *PB(BL + 1., 0)[:2], 257); fence([PB(-.1, 1.36)[:2], (35.75, .18)], .7); fence([PB(-.1, -1.36)[:2], (36.3, -2.1)], .7); fence([PB(BL + .1, 1.4)[:2], (45.4, 4.2), (45.2, 7.4), (42.6, 10.4), (38.6, 11.6), (33, 11.9), (28, 10.9), (23.4, 9.0), (14.2, 8.9), (12.7, 8.8)], .5); fence([PB(BL + .1, -1.4)[:2], (45.6, -4), (45.1, -8.4), (46, -12.9)], .55)
K.group('water', light='none'); wc = (1, 1, 1)
# water goes where the ground goes: along the top, down in steps, along the bottom. u: from bank to bank. v: how far it has come (4 m to one)
def stream(line, hw, top, low, step=0., each=.30):
    L = np.array(line, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; n = int(s[-1] / each) + 2; q_ = np.linspace(0, s[-1], n); C = np.stack([np.interp(q_, s, L[:, 0]), np.interp(q_, s, L[:, 1])], -1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.stack([-T[:, 1], T[:, 0]], -1)
    Z = np.minimum.accumulate(np.clip(land(C[:, 0], C[:, 1]) + .20, low, top)); k = (top - Z) / step if step else Z * 0; Z = np.maximum(low, top - step * (np.floor(k) + ss(.62, .98, k % 1))) if step else Z; j = lambda v: int(round(v * (n - 1)))
    W = np.where(Z < top - .05, hw * .66, hw) if step else np.full(n, hw); bend = lambda u: (.34 * (1 - (u * 2 - 1) ** 2) + .10 * math.sin(u * 11 + 1)) if step else 0.; return C, Z, facing(sheet_uv(lambda u, v: (*(C[j(v)] + N[j(v)] * W[j(v)] * (u * 2 - 1)), float(np.interp(q_[j(v)] - bend(u), q_, Z))), 8 if step else 5, n, wc, lambda u, v: (u, q_[j(v)] / 4)), UP)
bl_ = BROOK[BROOK[:, 0] < 37.0]; BC_, BZ_, part_ = stream(bl_, 1.9, -.30, -2.60, .56, .22); K.add('water', part_, 'water'); K.add('water', stream([(35.0, 8.45), *RAV], 4.2, -2.55, -2.55)[2], 'water'); FALL = [i for i in range(1, len(BZ_)) if BZ_[i] < -.36 and BZ_[i - 1] >= -.36] + [i for i in range(1, len(BZ_)) if BZ_[i] <= -2.5 and BZ_[i - 1] > -2.5]; print('the brook goes over at', [(round(float(BC_[i][0]), 1), round(float(BC_[i][1]), 1), round(float(BZ_[i]), 2)) for i in FALL])
P.extra['fall'] = [g2t((*BC_[FALL[0]], -.30)), g2t((*BC_[FALL[-1]], -2.55))]
g = K.group('st_ravine')
for i in range(34): t = i / 33; k = min(int(t * (len(RAV) - 1)), len(RAV) - 2); p = RAV[k]; e = RAV[k + 1] - RAV[k]; e = np.array([-e[1], e[0]]) / np.linalg.norm(e); sd = (-1) ** i; o = p + e * sd * rr.uniform(2.6, 4.4); O.rock(o[0], o[1], float(land(*o)) - .1, rr.uniform(.6, 1.5), int(rr.integers(900)), g=g)
for i in range(26): t = rr.uniform(0, 1); k = min(int(t * (len(RAV) - 1)), len(RAV) - 2); p = RAV[k] + rr.normal(0, 1, 2) * [2.6, .8]; K.card('c_fern', (p[0], p[1], max(float(land(*p)), -2.6) - .05), rr.uniform(1.0, 1.9), rr.uniform(.8, 1.5), rr.uniform(0, 3), tint=(1.05, .95, .9))
for i in range(FALL[0] - 1, FALL[-1] + 2, 2): t_ = BC_[min(i + 1, len(BC_) - 1)] - BC_[i - 1]; t_ /= np.linalg.norm(t_); [O.rock(*(BC_[i] + np.array([-t_[1], t_[0]]) * sd * rr.uniform(1.0, 1.45)), float(BZ_[i]) - .12, rr.uniform(.45, .85), 70 + i * 2 + sd, g=g) for sd in (-1, 1)]          # and on both sides, whoever was sitting there first
# ------------------------------------------------------------ the old wood
giant('t_a', 48.9, -2.5, 1.15, 9., 1, (-1.1, .7), g='wood_a'); giant('t_b', 47.5, 6.7, 1.0, 8.4, 2, (.8, -.3), g='wood_a', hollow=(-2.0, 1.5, .34)); giant('t_e', 50.8, 12.0, 1.15, 9., 6, (.4, -.9), g='wood_a')
ax, rad, z0 = giant('t_lamb', 54.3, 8.1, 1.05, 7.6, 3, (.2, .5), g='wood_b', fork=[(-118, .43, .16, 2.7), (18, .95, .5, 4.2), (96, .86, .5, 4.), (196, .92, .6, 4.2), (-42, .88, .5, 4.4)], bare=(0,)); p = ax(.43); a = math.radians(-118); lp = np.array([54.3 + p[0] + math.cos(a) * 1.02, 8.1 + p[1] + math.sin(a) * 1.02, z0 + p[2] + .52]); P.extra['lamb'] = g2t(lp); P.extra['lambtree'] = g2t((54.3, 8.1, float(land(54.3, 8.1))))
giant('t_d', 58.0, 7.7, 1.05, 8.2, 5, (-.7, .5), g='wood_b'); giant('t_f', 55.8, 12.9, 1.1, 9., 7, (0, -.8), g='wood_b')
giant('t_c', 53.3, -1.6, 1.2, 9., 4, (.6, -.8), g='wood_c', hollow=(1.9, 1.2, .42)); giant('t_g', 50.2, -7.6, 1.3, 10., 8, (.3, .9), g='wood_c'); giant('t_h', 53.4, -11.0, 1.1, 9., 9, (.5, .5), g='wood_c'); giant('t_i', 60.6, -6.8, 1.1, 9., 10, (-.9, .3), g='wood_c')
giant('t_j', 35.4, 16.5, 1.0, 8., 11, (.2, -1.2), g='wood_d'); giant('t_k', 42.2, 16.2, 1.1, 8.6, 12, (-.3, -1.), g='wood_d'); giant('t_l', 27.6, 16.8, .95, 7.4, 13, (-.5, -.6), g='wood_d')
giant('t_m', 33.4, -12.6, 1.1, 8.2, 14, (.6, .9)); giant('t_n', 80.6, 14.4, 1.2, 9., 15, (-.9, -.8), g='wood_e'); giant('t_o', 72.6, -2.2, 1.0, 8., 16, (.6, .4), g='wood_e')
g = 'wood_a'; K.add(g, tube([(51.6, 9.6, .62), (52.4, 9.9, .58), (53.3, 10.6, .55), (54.2, 11.0, .62)], [.30, .34, .32, .27], 12, BARK, (1, .7), rfun=lambda a, t: 1 + .12 * np.cos(a * 3 + t * 5)), 'bark', True); K.box(52.9, 10.3, 1.45, .30, .52, -1, .92, 'wood', id='log', climb=1)
for i in range(46):
    x, y = rr.uniform(46.5, 61), rr.uniform(-12, 14)
    if path_(np.array([x, y])) > .5 and float(seg_dist(np.array([x, y]), RAIL)) > 1.6 and all(math.hypot(x - t[0], y - t[1]) > t[2] * 1.7 for t in trunks): O.rock(x, y, float(land(x, y)) - .05, rr.uniform(.18, .6), int(rr.integers(900)), g='wood_c')
# the edges of it
fence([(45.2, 7.4), (45.4, 4.2)]); fence([(10.55, 5.95), (10.45, 9.9), (10.5, 11.6), (12.35, 12.4), (12.35, 16.9), (14.5, 16.9)], .7); fence([(12.5, 5.9), (12.5, 8.85)], .7, z=2.6); fence([(23.2, 16.9), (24, 16.3), (46.4, 16.1), (47, 14.7), (60.4, 14.6), (60.9, 9), (61.5, 5.0)], .6); fence([(62.2, .5), (61.6, -4), (61.3, -12.9), (46, -12.9)], .6)
cut = [q for q in RAIL if 61.2 < q[0] < 71.3]; T = np.gradient(np.array(cut), axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; Nn = np.stack([-T[:, 1], T[:, 0]], -1); fence([np.array(q) + n * 2.25 for q, n in zip(cut, Nn)][::-1], .7, thick=.14); fence([np.array(q) - n * 2.25 for q, n in zip(cut, Nn)][::-1], .7, thick=.14)
g = K.group('st_cutting'); q = np.random.default_rng(3)
for (a, n) in zip(cut, Nn):
    for sd in (-1, 1):
        for k in range(2): p = np.array(a) + n * sd * q.uniform(2.3, 3.3) + q.normal(0, .3, 2); O.rock(p[0], p[1], float(land(*p)) - .1, q.uniform(.4, 1.0), int(q.integers(900)), g=g)
        if q.random() < .6: p = np.array(a) + n * sd * 3.0; O.root([(*(p + n * sd * .5), float(land(*(p + n * sd * .5))) + .1), (*p, float(land(*p)) + .12), (*(p - n * sd * .7), float(land(*(p - n * sd * .7))) + .06), (*(p - n * sd * 1.0), .1)], .08, .02, g)

# ------------------------------------------------------------ rails, going where they used to
g = K.group('st_rails'); T = np.gradient(RAIL, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; NR = np.stack([-T[:, 1], T[:, 0]], -1)
for sd in (-1, 1):
    for i in range(0, len(RAIL) - 1, 8): seg = RAIL[i:i + 9] + NR[i:i + 9] * sd * .72; K.add(g, tube([(*p, max(float(land(*p)), .06) + .10) for p in seg], [(.028, .05)] * len(seg), 6, hexc('#a8815e'), ex=UP), 'metal', True)
s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(RAIL, axis=0), axis=1))])
for d_ in np.arange(.3, s[-1], .74): p = np.array([np.interp(d_, s, RAIL[:, k]) for k in (0, 1)]); n = np.array([np.interp(d_, s, NR[:, k]) for k in (0, 1)]); z = max(float(land(*p)), .06) + .01; K.add(g, plank((*(p - n * 1.12), z), (*(p + n * 1.12), z), .22, .12, UP, WOODC * rr.uniform(.6, .85), n=2, wob=.01), 'wood')
P.extra['rail'] = [g2t((*p, max(float(land(*p)), .06) + .15)) for p in RAIL]

# ------------------------------------------------------------ Morrow's. he had the front taken off
HX0, HX1, HY0, HY1, HZ = 14.4, 20.8, 12.7, 16.7, 2.74; g = K.group('st_house'); WC = hexc('#e8c79a'); WI = hexc('#e0a878'); TC = hexc('#5f4230')
floor(g, HX0 - .1, HX1 + .1, HY0 - .1, HY1 + .1, HZ, 'boards', (1.02, .84, .66), .8, .6, thick=.30, id='morrowfloor')
bp = pierced(g, (HX0, HY1), (HX1, HY1), HZ, HZ + 3.5, (), .24, ('plaster', 'plaster'), (WI, WC), seed=11, id='morrow', dado=(1.0, hexc('#b06a58'))); wp = pierced(g, (HX0, HY0), (HX0, HY1), HZ, HZ + 3.5, [(1.5, 2.5, HZ + 1.2, HZ + 2.3)], .24, ('plaster', 'plaster'), (WI, WC), seed=12, id='morrow', ends=(True, True), dado=(1.0, hexc('#b06a58'))); pane(g, wp, 1.5, 2.5, HZ + 1.2, HZ + 2.3, TEAL, (2, 2), None, side=-1, out=-.10)
ep = pierced(g, (HX1, HY1), (HX1, HY0), HZ, HZ + 3.5, [(1.1, 2.9, HZ, HZ + 1.56, 'open')], .24, ('plaster', 'plaster'), (WI, WC), seed=13, id='morrow', ends=(True, True), dado=(1.0, hexc('#b06a58')))
RH = 2.7; RT = roof(g, ((HX0 + HX1) / 2, (HY0 + HY1) / 2), (1, 0), HY1 - HY0, HX1 - HX0, HZ + 3.5, RH, .55, .10, hexc('#b86a4c') * 1.05, 5, (.0, .18), bell=.34)
for x, sd in ((HX0, -1), (HX1, 1)):
    def gab(u, v, o): t = .18 + .80 * v; _, xx, zz = RT(sd * .86, t); k_ = min(1., (HY1 - HY0) / 2 / max(xx, .01)); return np.array([x + sd * o, (HY0 + HY1) / 2 - .18 * t * t + (u * 2 - 1) * xx * k_, max(zz - .10, HZ + 3.42) if v < .02 else zz - .10])
    for o, c_, n in ((.12, WC * .98, sd), (-.12, WI * .9, -sd)): K.add(g, facing(sheet(lambda u, v: gab(u, v, o), 7, 8, c_, (2, 1.4)), (n, 0, 0)), 'plaster')
for x in (HX0 + .02, HX1 - .02): K.add(g, plank((x, HY0 - .02, HZ), (x, HY0 - .02, HZ + 3.5), .26, .24, (0, 1, 0), TC, n=6, wob=.012), 'wood')
K.add(g, plank((HX0 - .3, HY0 - .03, HZ + 3.42), (HX1 + .3, HY0 - .03, HZ + 3.38), .28, .26, UP, TC, n=8, bow=-.05), 'wood'); beams(g, HX0, HX1, HY0, HY1, HZ + 3.5, 4, TC, across=False)
for a, b in (((HX0 + .1, HY0, HZ + 2.7), (HX0 + .8, HY0, HZ + 3.35)), ((HX1 - .1, HY0, HZ + 2.7), (HX1 - .8, HY0, HZ + 3.35))): K.add(g, plank(a, b, .14, .10, (0, 1, 0), TC), 'wood')
# the front itself, which he kept
fp = pierced(g, (13.35, 16.7), (13.35, 12.75), HZ - .12, HZ + 2.95, [(2.35, 3.32, HZ - .12, HZ + 1.92, 'window'), (.62, 1.62, HZ + .95, HZ + 1.95)], .12, ('plaster', 'plaster'), (WC, WC * .8), (.5, .5), .6, solid=False, seed=14, lean=(-.24, 0), ends=(True, True), wob=.02); pane(g, fp, .62, 1.62, HZ + .95, HZ + 1.95, TC, (2, 2), None, out=.05, curtain=ROSE); casing(g, fp, .62, 1.62, HZ + .95, HZ + 1.95, TC, .10, (1,), .12, sill=True); casing(g, fp, 2.35, 3.32, HZ - .12, HZ + 1.92, TC, .11, (1,), .12)
for i in range(5): K.add(g, plank(fp(2.35 + (i + .5) * .97 / 5, HZ - .10, .02), fp(2.35 + (i + .5) * .97 / 5, HZ + 1.90, .02), .185, .05, (-1, 0, 0), hexc('#c9983c') * 1.05), 'wood')
kp = fp(2.83, HZ + 1.30, .07); K.add(g, tube([kp + [0, .055 * math.cos(a), .055 * math.sin(a) - .05] for a in np.linspace(.3, TAU - .3, 11)], [.012] * 11, 6, BRASS * 1.2), 'metal', True); K.add(g, ball(kp, .026, BRASS, 8, 6), 'metal', True); K.add(g, ball(fp(3.20, HZ + .92, .08), .032, BRASS, 8, 6), 'metal', True); sign(g, 'knock', fp(2.83, HZ + 1.58, .06), .42, .16, (0, -1, 0), (.23, 0, 1), frame=False)
K.box(13.55, 14.72, .42, 1.98, 0, HZ - 1, HZ + 2.8, 'wood', id='front'); at('frontdoor', 12.95, 16.7 - 2.83, 90); P.extra['frontdoor'] = g2t(fp(2.83, HZ + 1.25, .09)); flatrug(g, (12.86, 16.7 - 2.83), 1.0, .6, 90, hexc('#a0603c'), hexc('#6f8c72'), hexc('#c9a45c'), z=2.635); P.extra['window'] = g2t(fp(1.12, HZ + 1.45, .06))
# too many chimneys
def stack(x, y, s, lean, col, pots, seed):
    q = np.random.default_rng(seed); t = min(1, (y - (HY0 - .55)) / ((HY1 - HY0) / 2 + .55)) if y < 14.7 else min(1, (HY1 + .55 - y) / ((HY1 - HY0) / 2 + .55)); z = RT(0, t)[2]; L_ = rotm(lean[0], lean[1], q.normal(0, .10)); c0 = np.array([x, y, z - .45]); h = 1.25 * s + .45; P_ = lambda v: c0 + L_ @ np.array(v, float)
    K.add(g, slab(P_((0, 0, h / 2)), (.62 * s, .50 * s, h), .03, (3, 3, 5), L_, col, .014, .9, seed), 'brick'); K.add(g, slab(P_((0, 0, h)), (.78 * s, .66 * s, .13), .03, (3, 3, 2), L_, col * 1.1, .012, .9, seed + 1), 'brick'); K.add(g, slab(P_((0, 0, h - .22)), (.71 * s, .59 * s, .09), .02, (3, 3, 2), L_, col * 1.05, .012, .9, seed + 2), 'brick')
    for dx in np.linspace(-.17, .17, pots) if pots > 1 else (0.,): r_ = q.uniform(.075, .10) * s; hh = q.uniform(.32, .62) * s; K.add(g, lathe(P_((dx * s, 0, h + .04)), [(r_ * 1.1, 0), (r_ * 1.2, .04), (r_ * .95, hh * .6), (r_ * 1.25, hh * .84), (r_ * 1.0, hh), (r_ * .8, hh * .96)], TERRA * q.uniform(.85, 1.1), 9, rot=L_), 'clay', True)
    K.add(g, slab((x, y - .05, z + .02), (.78 * s, .70 * s, .10), .03, (3, 3, 2), rotm(math.atan2(RT(0, min(1, t + .05))[2] - RT(0, t)[2], .127) * (1 if y < 14.7 else -1), 0, 0), LEAD, .01, .6, seed + 3), 'metal'); K.anchors.setdefault('smoke', []).append(P_((0, 0, h + .6)).tolist())
for a in ((14.95, 13.95, .9, (.05, .04), 2, 41), (15.95, 14.55, 1.25, (-.03, -.05), 3, 42), (16.95, 13.6, .75, (.08, -.03), 1, 43), (17.85, 14.6, 1.6, (.02, .05), 2, 44), (18.75, 15.3, .9, (-.06, .06), 2, 45), (19.55, 13.85, 1.15, (.04, -.07), 3, 46), (18.35, 13.35, .6, (.10, .02), 1, 47)): stack(a[0], a[1], a[2], a[3], np.array([1.02, .74, .60]) * rr.uniform(.85, 1.1), a[4], a[5])
for (a, b), h, z0, sd in ((((23.1, 13.2), (23.1, 16.2)), 4.4, 2.2, 1), (((20.9, 13.2), (23.1, 13.2)), 4.4, 2.2, 1), (((23.1, 16.2), (20.9, 16.2)), 4.4, 2.2, 1)): wall(a, b, .3, h, name=g, z0=z0, seed=int(a[0] * 9 + a[1]), rag=.05, caps=0, solid=False, cell=.5)
K.box(22.05, 14.7, 1.25, 1.6, 0, 0, 7, 'stone', id='stack'); K.add(g, slab((22.0, 14.7, 7.6), (1.7, 2.2, 2.6), .08, (3, 3, 4), rotm(.03, .02, .04), SANDY, .05, USC, 7), 'oldstone', True); [K.add(g, lathe((22.0 + dx, 14.7 + dy, 8.85), [(.24, 0), (.27, .1), (.21, .55), (.27, .75), (.22, .8)], TERRA, 10), 'clay', True) for dx, dy in ((-.35, -.5), (.3, .1), (-.2, .65))]; K.anchors.setdefault('smoke', []).append([22.0, 14.7, 9.9])
# the hearth. fire on the left, visitors on the right
FY0, FY1 = 13.8, 15.6; BRK = np.array([.80, .56, .46])
for q4, n in (([(20.7, FY0, HZ + .015), (22.6, FY0, HZ + .015), (22.6, FY1, HZ + .015), (20.7, FY1, HZ + .015)], (0, 0, 1)), ([(20.7, FY0, HZ), (22.6, FY0, HZ), (22.6, FY0, HZ + 1.8), (20.7, FY0, HZ + 1.8)], (0, 1, 0)), ([(20.7, FY1, HZ), (22.6, FY1, HZ), (22.6, FY1, HZ + 1.8), (20.7, FY1, HZ + 1.8)], (0, -1, 0))): a, b, c_, d_ = [np.array(q_) for q_ in q4]; K.add(g, facing(sheet(lambda u, v: mix(mix(a, b, u), mix(d_, c_, u), v), 7, 6, lambda u, v: BRK * (1.05 - .55 * u) * (1 - .3 * v), (1.8, 1.6)), n), 'brick')
K.add(g, facing(sheet(lambda u, v: (22.6, FY0 + (FY1 - FY0) * u, HZ + 1.8 * v), 9, 9, lambda u, v: BRK * .55, (1.8, 1.8)), (-1, 0, 0)), 'brick'); K.group('g_dark', light='none'); cy = 14.30; K.add('g_dark', facing(quad([(22.58, cy - .42, HZ + .02), (22.58, cy + .42, HZ + .02), (22.58, cy + .42, HZ + .92), (22.58, cy - .42, HZ + .92)], INK * .5), (-1, 0, 0)), 'lamp')
for i, (y, z) in enumerate([(cy - .50, .14), (cy - .50, .44), (cy - .49, .74), (cy - .36, 1.0), (cy - .12, 1.10), (cy + .14, 1.10), (cy + .37, 1.0), (cy + .49, .74), (cy + .50, .44), (cy + .50, .14)]): K.add(g, chip((22.54, y, HZ + z), (.22, .24, .26), rotm(rr.normal(0, .2), 0, 0), SANDY * rr.uniform(.7, .9), .1, 60 + i, 8, 5), 'oldstone', True)
for y in (13.52, 15.88): K.add(g, slab((20.62, y, HZ + .85), (.34, .52, 1.72), .05, (2, 3, 6), None, SANDY * 1.05, .02, USC, int(y * 10)), 'oldstone', True)
K.add(g, slab((20.56, 14.7, HZ + 1.80), (.52, 3.1, .30), .06, (3, 9, 2), None, SANDY * 1.12, .02, USC, 33), 'oldstone', True); K.add(g, facing(sheet(lambda u, v: (20.42 + .24 * v, 13.35 + 2.7 * u + (.5 - u) * v * .9, HZ + 1.95 + 1.6 * v), 7, 5, WI * .95, (1.4, .8)), (-1, 0, .2)), 'plaster'); K.box(20.64, 13.52, .17, .26, 0, HZ - 1, HZ + 2, 'stone', id='hearth'); K.box(20.64, 15.88, .17, .26, 0, HZ - 1, HZ + 2, 'stone', id='hearth'); K.box(21.4, 15.2, .55, .42, 0, HZ - 1, HZ + .6, 'metal', id='fire')
for i, (k_, x_) in enumerate((('clock', 13.7), ('candle', 14.2), ('teapot', 14.9), ('jar', 15.4), ('trumpet', 15.8))): set_('st_house2', k_, 20.50, x_, HZ + 1.955, 90, 1., 20 + i)
fire = K.group('fire', (21.45, 15.15, HZ + .16), light='none'); q = np.random.default_rng(5)
for i in range(9): a = q.uniform(0, TAU); r_ = q.uniform(0, .22); h = q.uniform(.25, .62) * (1 - r_ * 1.6); o = np.array([21.45 + math.cos(a) * r_, 15.15 + math.sin(a) * r_, HZ + .16]); K.add(fire, tube([o, o + [q.normal(0, .03), q.normal(0, .03), h * .45], o + [q.normal(0, .05), q.normal(0, .05), h]], [.075, .065, .005], 6, [np.array([2.0, 1.15, .45]), np.array([2.4, 1.7, .8]), np.array([1.5, .62, .2])][i % 3]), 'lamp', True)
for i in range(5): a = i * .62; K.add('st_house2', tube([(21.45 - .33 * math.cos(a), 15.15 - .33 * math.sin(a), HZ + .10 + .03 * (i % 3)), (21.45 + .33 * math.cos(a), 15.15 + .33 * math.sin(a), HZ + .12 + .03 * (i % 2))], [.05, .045], 7, WOODC * .5), 'wood', True)
light(21.0, 15.1, HZ + .55, 60, (1, .58, .26), .18); P.dark.add('fire')
mark('m_chimney', (20.445, 13.52, HZ + 1.18), (0, -1, 0), (0, 0, 1), hexc('#c9a06a'), stamp='thimble'); at('chimney', 19.7, 14.25, 90, HZ)
# the shelf. thirty years of listening
SH = [HZ + .62, HZ + 1.20, HZ + 1.78, HZ + 2.36]; sx0, sx1 = 15.2, 20.0
for x in (sx0, (sx0 + sx1) / 2, sx1): K.add('st_house2', plank((x, 16.42, HZ), (x, 16.42, HZ + 2.9), .30, .04, (1, 0, 0), TC * 1.1), 'wood')
for z in SH: K.add('st_house2', plank((sx0 - .1, 16.42, z), (sx1 + .1, 16.42, z), .32, .04, UP, TC * 1.25, n=9, bow=-.02), 'wood')
K.group('g_lamp2', light='none'); q = np.random.default_rng(29); GLOWS = [np.array(c_) for c_ in ((1.5, 1.35, .9), (.55, 1.55, 2.1), (1.55, .85, 1.5), (1.0, 1.1, 3.6), (1.7, 1.0, .5), (.8, 1.7, 1.4), (1.35, .75, 2.6), (1.6, 1.5, 1.9))]; shelfb = []
def jarlet(x, z, s, col, lab, seed, gg='g_lamp2', gs='st_house2', y=16.40):
    k_ = seed % 4; pr = [[(.052, 0), (.066, .012), (.068, .10), (.050, .135), (.022, .155)], [(.040, 0), (.074, .03), (.080, .075), (.052, .12), (.020, .14)], [(.046, 0), (.052, .01), (.052, .15), (.034, .175), (.020, .19)], [(.060, 0), (.070, .02), (.052, .11), (.030, .15), (.019, .165)]][k_]; pr = [(a * s, b * s) for a, b in pr]; h = pr[-1][1]; c0 = np.array([x, y, z + .02])
    K.add(gg, lathe(c0, pr, [col * f for f in (.55, 1.0, .85, .50, .32)], 12, capA=True), 'lamp', True); K.add(gs, lathe(c0 + [0, 0, h - .004], [(.021 * s, 0), (.019 * s, .035 * s), (.026 * s, .04 * s), (.024 * s, .05 * s)], hexc('#8fa08a'), 10), 'glass', True); K.add(gs, lathe(c0 + [0, 0, h + .040 * s], [(.017 * s, 0), (.021 * s, .03 * s), (.017 * s, .036 * s)], hexc('#b98a5a'), 8), 'wood', True)
    if lab is not None: (a_, b_, c_, d_) = UVS[f'lb{lab}']; w = .062 * s * (1.35 if lab == 4 else 1.); R = max(p_[0] for p_ in pr) + .004; K.add(gs, facing(quad([c0 + [e * w, -R, h * f] for e, f in ((-1, .26), (1, .26), (1, .26 + w * .96 / h), (-1, .26 + w * .96 / h))], (1, 1, 1), ((a_, b_), (c_, b_), (c_, d_), (a_, d_))), (0, -1, 0)), 'signs')
    return c0 + [0, -.06, h * .5]
lab = iter((0, 1, 2, 3, 5, 6, 7)); n = 0
for zi, z in enumerate(SH):
    x = sx0 + .20
    while x < sx1 - .12:
        s = q.uniform(1.35, 2.0)
        if zi == 1 and 17.75 < x < 18.35: x = 18.42; continue
        if q.random() < .12: x += .2; continue
        l_ = next(lab, None) if (zi in (1, 2) and n % 3 == 0) else None; n += 1; s = 1.95 if l_ is not None else s; p = jarlet(x, z, s, GLOWS[q.integers(8)] * q.uniform(.8, 1.15), l_, int(q.integers(99))); shelfb.append(dict(p=g2t(p), i=-1 if l_ is None else l_)); x += .11 * s + q.uniform(.04, .16)
P.extra['bottles'] = shelfb; K.group('laugh', (18.08, 16.38, SH[1] + .02), light='none'); K.group('laugh_c', (18.08, 16.38, SH[1] + .02)); jarlet(18.08, SH[1], 2.35, np.array([2.0, .95, .85]), 4, 1, 'laugh', 'laugh_c', 16.36); P.extra['laugh'] = g2t((18.08, 16.30, SH[1] + .20))
light(17.6, 15.7, HZ + 1.6, 34, (1, .74, .50), .3); light(17.6, 13.6, HZ + 3.0, 30, (1, .70, .42), .2)
# furniture, his size
g = 'st_house2'; flatrug(g, (17.6, 14.35), 3.4, 2.0, 4, hexc('#a8503c'), hexc('#d9a45c'), hexc('#5f7a68'), z=HZ + .012); set_(g, 'armchair', 15.75, 15.25, HZ, -38, 1.75, 3, '#8a6a4a', solid=(.72, .9)); set_(g, 'stool', 17.25, 15.05, HZ, 0, 1.25, 2, solid=(.22, .55, 1)); set_(g, 'round', 17.95, 13.45, HZ, 0, 1.12, 4, solid=(.46, .82)); P.extra['table'] = g2t((17.95, 13.45, HZ + .735 * 1.12)); set_(g, 'lampstand', 14.85, 16.25, HZ, 0, 1.25, 6)
hanglamp(17.95, 13.6, HZ + 2.45, HZ + 3.4, TEAL, 26, 1.3, g); set_(g, 'cup', 17.72, 13.55, HZ + .825, 20, 1.5, 3); set_(g, 'books', 20.2, 16.35, HZ, 0, 1.2, 8); set_(g, 'boots', 14.85, 13.05, HZ, 200, 1.9, 4); set_(g, 'gramophone', 20.35, 12.98, HZ + .02, 60, 1.25, 5, solid=(.26, .6))
bz_ = np.array([15.55, 13.25, HZ]); K.add(g, lathe(bz_, [(.20, 0), (.27, .10), (.31, .13), (.29, .135), (.25, .10), (.18, .03), (.0, .025)], CREAM * 1.05, 20), 'clay', True); K.add(g, lathe(bz_ + [0, 0, .128], [(.313, 0), (.318, .008), (.310, .014)], hexc('#5a7a8a') * [1.1, .95, .8], 20, capA=False, capB=False), 'clay', True); K.add('water', facing(sheet_uv(lambda u, v: bz_ + [math.cos(u * TAU) * .26 * v, math.sin(u * TAU) * .26 * v, .095], 17, 4, (1, 1, 1), lambda u, v: (.5 + .45 * v * math.cos(u * TAU), .5 + .45 * v * math.sin(u * TAU))), UP), 'water'); P.extra['basin'] = g2t(bz_ + [0, 0, .10]); P.extra['drip'] = g2t(bz_ + [0, -.02, 3.30]); K.cyl(bz_[0], bz_[1], .30, HZ - .5, HZ + .14, 'metal', id='basin')
at('morrow', 17.6, 11.0, 0, 2.6); at('basin', 16.6, 12.2, 300, 2.6)
g = K.group('st_yard'); set_(g, 'barrel', 21.6, 12.3, 2.6, 0, 1.25, 3, solid=(.34, .85)); set_(g, 'basket', 13.4, 12.2, 2.6, 30, 1.2, 2); set_(g, 'bicycle', 24.6, 14.9, float(land(24.6, 14.9)), 80, 1., 3); pot(g, 14.0, 12.25, 2.6, .15, TERRA, 'c_fox'); pot(g, 21.3, 11.9, 2.6, .13, ROSE, 'c_lav'); lantern(20.95, 12.35, HZ + 2.3, arm=(20.8, 12.6, HZ + 2.5), s=1.15, e=30); cloth_line((23.3, 13.3, 4.7), (27.0, 15.7, 4.9), .4, 6, 21, g, ('sock', 'sock', 'shirt', 'sock', 'sheet')); K.add(g, tube([(27.0, 15.7, 2.5), (27.05, 15.7, 5.0)], [.07, .05], 7, WOODC * .8), 'wood', True)
K.add(g, plank((18.2, 9.35, 3.02), (21.0, 9.30, 3.02), .40, .07, UP, WOODC, n=6, wob=.01), 'wood'); [K.add(g, slab((x, 9.33, 2.80), (.16, .34, .40), .03, (2, 2, 2), None, SANDY, .02, USC, int(x)), 'oldstone', True) for x in (18.5, 20.7)]; K.box(19.6, 9.33, 1.42, .21, 0, 2, 3.055, 'wood', id='bench', climb=1); at('bench', 19.2, 9.75, 180, 2.6)
# the front steps, with their little gate
S2 = SANDY * 1.02
for i in range(14): K.add(g, slab((11.5, 6.52 + i * .24, .10 + i * .186), (1.72, .30, .26), .035, (5, 2, 2), rotm(0, 0, rr.normal(0, .012)), S2 * rr.uniform(.9, 1.08), .012, USC, 350 + i), 'oldstone', True); K.box(11.5, 6.52 + i * .24, .86, .14, 0, -1, .22 + i * .186, 'stone', stair=1, id='steps')
for sd in (-1, 1): wall((11.5 + sd * 1.08, 6.0), (11.5 + sd * 1.08, 9.7), .34, 1.1, name=g, z0=-.1, seed=70 + sd, solid=False, caps=.7, cell=.4); K.add(g, slab((11.5 + sd * .98, 6.05, .72), (.34, .34, 1.5), .04, (2, 2, 4), None, SANDY * 1.06, .02, USC, 80 + sd), 'oldstone', True); K.add(g, ball((11.5 + sd * .98, 6.05, 1.56), .17, SANDY * 1.08, 12, 8), 'oldstone', True); K.box(11.5 + sd * .98, 6.05, .17, .17, 0, -1, 1.6, 'stone', id='gatepost')
o = np.array([10.70, 6.05, .06]); gg = K.group('stepgate', o); P.hide.add('stepgate'); GC = hexc('#7f9a78')
for i in range(8): x = .06 + i * .212; h = 1.05 + .12 * math.sin(i / 7 * math.pi); K.add(gg, plank(o + [x, 0, .04], o + [x, 0, h], .11, .035, (0, 1, 0), GC, n=2), 'wood')
for z in (.28, .84): K.add(gg, plank(o + [0, .035, z], o + [1.58, .035, z], .11, .035, (0, 1, 0), GC * .9, n=4), 'wood')
K.add(gg, tube([o + [1.28, .075, .86], o + [1.62, .075, .86]], [.018] * 2, 7, BRASS), 'metal', True); sign(gg, 'front', (11.48, 6.02, .68), .86, .30, (1, 0, 0), UP, off=.03, frame=True); P.at['stepgate'] = dict(p=(11.5, 5.6, 0), f=round(math.pi, 3)); P.knobs['stepgate'] = dict(p=o.tolist(), d=[1., 0, 0], w=1.60); P.extra['stepgate'] = g2t((11.5, 6.0, .75)); at('steps', 11.5, 10.6, 180, 2.6); at('stones', 11.35, 2.6, 0)

# ------------------------------------------------------------ the stop, and the shed that has its own opinion of it
g = K.group('st_stop'); floor(g, 71.9, 79.9, 1.5, 3.82, .46, 'slabs', (1.05, .92, .80), .5, .7, thick=.5, id='platform', m='stone', under=False); stairs(g, (71.35, 2.7), 90, 1.7, 1, .20, .5, .12, SANDY, 'oldstone', id='platform', m='stone'); stairs(g, (80.45, 2.7), 270, 1.7, 1, .20, .5, .12, SANDY, 'oldstone', id='platform', m='stone')
[K.add(g, slab((72.3 + i * .80, 3.72, .43), (.77, .34, .14), .03, (3, 2, 2), rotm(0, 0, rr.normal(0, .006)), CREAM * rr.uniform(.92, 1.06), .008, USC, 40 + i), 'oldstone', True) for i in range(10)]
SC_, SD_ = hexc('#c9a070'), hexc('#a8604c')
def boarding(a, b, z0, z1, hole=None):
    o, d, n, L = frame2(a, b); k = max(2, int(L / .21)); m_ = o + d * L / 2; K.box(m_[0], m_[1], L / 2, .06, math.atan2(d[1], d[0]), z0 - .3, z1, 'wood', id='shelter')
    for i in range(k):
        s_ = (i + .5) * L / k; p = o + d * s_; q_ = [(z0, z1)] if hole is None or not hole[0] < s_ < hole[1] else [(z0, hole[2]), (hole[3], z1)]
        for za, zb in q_: K.add(g, plank((*p, za), (*p, zb), L / k - .012, .035, [*n, 0], (SD_ if za < z0 + .1 and False else SC_) * rr.uniform(.80, 1.10), n=3, wob=.003), 'wood')
    for z in (z0 + .95, z1 - .05): K.add(g, plank((*(o + n * .035), z), (*(o + d * L + n * .035), z), .10, .04, [*n, 0], SD_, n=5), 'wood')
boarding((73.0, 1.62), (77.6, 1.62), .46, 2.72, (2.85, 3.85, 1.55, 2.32)); boarding((77.6, 1.62), (77.6, 2.55), .46, 2.72); boarding((73.0, 2.55), (73.0, 1.62), .46, 2.72)
for x in (73.0, 77.6): K.add(g, plank((x, 2.55, .46), (x, 2.55, 2.74), .12, .12, (0, 1, 0), SD_, n=4), 'wood')
roof(g, (75.3, 2.15), (1, 0), 1.35, 4.7, 2.72, .62, .30, .06, hexc('#a8604c'), 8, bell=.2); K.add(g, plank((73.25, 2.02, .92), (77.35, 2.02, .92), .40, .05, UP, WOODC * 1.05, n=6), 'wood'); [K.add(g, plank((x, 2.02, .46), (x, 2.02, .90), .34, .07, (1, 0, 0), WOODC * .8), 'wood') for x in (73.6, 75.3, 77.0)]; K.box(75.3, 2.02, 2.05, .20, 0, .3, .945, 'wood', id='stopbench', climb=1)
sign(g, 'time', (74.5, 1.70, 1.82), .74, .56, (-1, 0, 0), UP, WOODC * .8); set_(g, 'suitcase', 76.75, 2.05, .945, 10, .9, 4); set_(g, 'umbrella', 73.45, 1.78, .5, 30, 1., 2)
K.add(g, tube([(79.3, 3.3, .3), (79.32, 3.3, 1.8), (79.3, 3.3, 3.05)], [.06, .05, .045], 8, IRON * 1.3), 'metal', True); sign(g, 'stop', (79.26, 3.3, 2.72), .62, .62, (0, -1, 0), UP, IRON * 1.2, off=.03); K.cyl(79.3, 3.3, .10, 0, 3, 'metal', id='stoppost'); P.extra['stoppost'] = g2t((79.3, 3.3, 1.5))
for x, y in ((72.4, 1.75), (82.6, 8.0)): K.add(g, lathe((x, y, float(land(x, y)) if y > 4 else .46), [(.12, 0), (.10, .15), (.045, .25), (.040, 2.5), (.07, 2.6), (.03, 2.7)], TEAL * .75, 9), 'metal', True); K.cyl(x, y, .12, 0, 3, 'metal', id='lamppost'); lantern(x, y + .48, 2.55, arm=(x, y, 2.75), s=1.35, e=46)
P.extra['bay'] = dict(home=g2t((88.6, 5, .27)), stop=g2t((75.4, 5, .27))); at('stop', 77.2, 3.0, 0, .46); at('shed', 80.4, 5.6, 90); at('queue', 73.4, 3.2, 0, .46)
g = K.group('st_shed'); BR_ = np.array([.94, .68, .54]); sp = pierced(g, (84, 10.3), (84, -.3), -.3, 4.72, [(3.80, 6.80, .12, 3.42, 'arch')], .7, ('brick', 'brick'), (BR_, BR_), (.62, .62), .5, solid=False, seed=9, wob=.05, ends=(True, True), shade=(.62, 1.10), top=False); K.box(84, 8.45, .35, 1.95, 0, -1, 6, 'stone', wall=1); K.box(84, 1.5, .35, 2.0, 0, -1, 6, 'stone', wall=1); K.box(84, 5, .35, 1.6, 0, 3.4, 6, 'stone')
crest = lambda s_: 4.72 + 1.15 * math.sqrt(max(0, 1 - ((s_ - 5.3) / 2.45) ** 2)) + .10 * math.sin(s_ * 2.1)
K.add(g, facing(sheet(lambda u, v: sp(10.6 * u, 4.68 + (crest(10.6 * u) - 4.68) * v, .35), 40, 5, lambda u, v: BR_ * 1.08, (10.6 * .62, .8)), (-1, 0, 0)), 'brick'); K.add(g, facing(sheet(lambda u, v: sp(10.6 * u, crest(10.6 * u), .36 - .8 * v), 40, 2, SANDY * .8, (4, .3)), UP), 'oldstone')
for s_ in np.arange(.2, 10.6, .47): z_ = crest(s_); K.add(g, slab(sp(s_ + rr.normal(0, .02), z_ + .08, .04), (.86, .44, .22), .05, (2, 2, 2), rotm(-math.atan2(crest(s_ + .1) - crest(s_ - .1), .2) * -1, 0, 0), SANDY * rr.uniform(.85, 1.1), .02, USC, int(s_ * 10)), 'oldstone', True)
for i, t in enumerate(np.linspace(.0, math.pi, 15)): K.add(g, slab(sp(5.3 - 1.78 * math.cos(t), 3.02 + .98 * math.sin(t), .38), (.32, .46, .40), .05, (2, 2, 2), rotm(math.pi / 2 - t, 0, 0), SANDY * rr.uniform(.92, 1.12), .02, USC, 90 + i), 'oldstone', True)
for s_ in (3.58, 7.02, .32, 10.28):
    for j in range(9 if s_ in (.32, 10.28) else 6): K.add(g, slab(sp(s_, .32 + j * .50, .38), (.30, .50 - .07 * (j % 2), .47), .05, (2, 2, 2), None, SANDY * rr.uniform(.86, 1.08), .02, USC, 110 + j), 'oldstone', True)
sign(g, 'nine', sp(5.3, 4.86, .39), .78, .78, (0, -1, 0), UP, IRON); DC = hexc('#9a5240'); lantern(*sp(7.75, 3.0, .95), arm=sp(7.75, 3.25, .38), s=1.35, e=36)
for i in range(46): s_ = rr.uniform(.1, 10.5); s_ = s_ if abs(s_ - 5.3) > 1.3 or rr.random() < .3 else s_ + 2.6; K.card('c_vine', sp(min(s_, 10.5), crest(min(s_, 10.5)) + .12, .52), rr.uniform(.8, 1.4), -rr.uniform(.7, 1.9) * (1.1 if abs(s_ - 5.3) > 2.2 else .5), math.pi / 2 + rr.normal(0, .3), tint=(1.1, .98, .95), sway=.6)
for i in range(60): s_ = rr.uniform(.1, 10.5); K.card(['c_leaves', 'c_leaves', 'c_grass'][i % 3], sp(s_, crest(s_) - .10, rr.uniform(.2, .55)), rr.uniform(.5, .9), rr.uniform(.4, .75), math.pi / 2 + rr.normal(0, .5), tint=(1.3, 1.05, .75), sway=.4)
door('shed_L', sp, 3.82, 5.29, .14, 3.36, DC, 0, 1, 'planks', out=.10); door('shed_R', sp, 5.31, 6.78, .14, 3.36, DC, 1, 1, 'planks', out=.10); sign('shed_R', 'nottoday', sp(6.04, 1.72, .165), .60, .26, (0, -1, .04), (0, .04, 1), frame=False)
vault = lambda u, x, k=1.: np.array([x, 5 + 1.66 * k * math.cos(math.pi * (1 - u)) if .0 < u < 1 else 5 + (1.66 * k if u >= 1 else -1.66 * k), 0]); prof = [(-1.66, .10), (-1.66, .9), (-1.66, 1.8), (-1.60, 2.5), (-1.30, 3.1), (-.75, 3.5), (0, 3.64), (.75, 3.5), (1.30, 3.1), (1.60, 2.5), (1.66, 1.8), (1.66, .9), (1.66, .10)]; X_ = np.linspace(84.3, 93.0, 13); V = np.array([[(x, 5 + a, b) for a, b in prof] for x in X_]).reshape(-1, 3); m = len(prof); F = np.array([(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(12) for j in range(m - 1)]); ln = np.concatenate([[0], np.cumsum([math.dist(a, b) for a, b in zip(prof[:-1], prof[1:])])]); U = np.array([[(ln[q_ % m] * .55, X_[q_ // m] * .55) for q_ in f] for f in F]); part = (V, F, U, np.tile(BR_ * .95, (len(V), 1)))
c_mid = V.mean(0); K.g[g]['parts'].append((V, F if np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]]) @ (np.array([V[F[0][0]][0], 5, 1.5]) - V[F[0][0]]) > 0 else F[:, ::-1], U if np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]]) @ (np.array([V[F[0][0]][0], 5, 1.5]) - V[F[0][0]]) > 0 else U[:, ::-1], np.tile(BR_ * .95, (len(V), 1)), 'brick', False))
K.add(g, facing(sheet(lambda u, v: (92.9, 3.3 + 3.4 * u, .1 + 3.6 * v), 6, 6, BR_ * .9, (1.9, 1.9)), (-1, 0, 0)), 'brick'); light(91.6, 5, 2.4, 40, (1, .66, .36), .15); light(86.6, 5, 2.9, 16, (1, .70, .42), .2); K.box(88.6, 3.2, 4.2, .12, 0, -1, 4, 'stone'); K.box(88.6, 6.8, 4.2, .12, 0, -1, 4, 'stone'); K.box(92.4, 5, .2, 1.8, 0, -1, 4, 'stone', id='shedend')
set_('st_shed', 'armchair', 92.1, 3.9, .12, 50, 1., 5, '#7a5a6a'); set_('st_shed', 'round', 92.1, 6.1, .12, 0, .9, 5); set_('st_shed', 'tablelamp', 92.1, 6.15, .12 + .66, 0, 1., 2); set_('st_shed', 'frame', 92.75, 5.0, 1.55, 90, 1.7, 4)
K.add(g, sheet(lambda u, v: (84.4 + 9.2 * u, 2.6 + 4.8 * v, 4.9 + 5.2 * float(ss(86, 96, 84.4 + 9.2 * u))), 10, 5, (.72, .62, .60), (4, 2)), 'lawn')          # the hill goes on over the top as if nothing had happened
# one bell, large
g = K.group('st_bell'); bc = np.array([78.6, 11.2, float(land(78.6, 11.2)) - .18]); RB = rotm(math.radians(-17), math.radians(7), 0); prof = [(2.00, 0), (1.99, .10), (1.90, .24), (1.72, .46), (1.55, .78), (1.42, 1.20), (1.33, 1.70), (1.26, 2.15), (1.15, 2.55), (.92, 2.86), (.52, 3.04), (.10, 3.10)]; hs_ = [p_[1] for p_ in prof]; rs_ = [p_[0] for p_ in prof]; HB = 3.10; CA = math.radians(-104); crk = lambda z: .30 * (1 - z / 2.5) ** .75 if z < 2.5 else 0.; zig = lambda z: .30 * (abs((z * 1.5) % 1 - .5) - .25) * (1 if z < 2.5 else 0) + .04 * math.sin(z * 17)
RIB = ((.34, .035), (.62, .05), (.74, .05), (2.02, .045), (2.14, .045), (2.62, .04)); rib = lambda z: sum(h * math.exp(-((z - c_) / .035) ** 2) for c_, h in RIB); VZ = np.unique(np.concatenate([np.linspace(0, 1, 16)] + [[(c_ - .05) / HB, c_ / HB, (c_ + .05) / HB] for c_, _ in RIB])); NV = len(VZ)
def bellskin(k):
    def f(u, v): z = VZ[int(round(v * (NV - 1)))] * HB; R = (np.interp(z, hs_, rs_) + (rib(z) if k == 1 else 0)) * k; w = crk(z) + .010; a = CA + zig(z) * (1 if k == 1 else .9) * max(0., 1 - min(u, 1 - u) * 9) + w + (TAU - 2 * w) * u; return bc + RB @ np.array([math.cos(a) * R, math.sin(a) * R, z * (1 if k == 1 else .965)])
    return f
BZ = np.array([.60, .34, .15]); VD = np.array([.25, .42, .31]); fo_, fi_ = bellskin(1.), bellskin(.91)
def bcol(u, v): z = VZ[int(round(v * (NV - 1)))] * HB; return mix(BZ * (1.35 if rib(z) > .03 else 1.), VD, np.clip(.30 + .55 * math.sin(u * 23 + 2 * math.sin(v * 5)) * (.5 + .5 * math.sin(v * 7 + 1 + u * 5)), 0, .8)) * (.62 + .30 * v)
c0_ = bc + RB @ np.array([0, 0, 1.4]); sk = sheet(fo_, 49, NV, bcol, (7, 2.4)); si = sheet(fi_, 49, NV, lambda u, v: BZ * .30, (5, 2)); nn_ = lambda part, s_: (part if np.sum(np.cross(np.asarray(part[0])[part[1][:, 1]] - np.asarray(part[0])[part[1][:, 0]], np.asarray(part[0])[part[1][:, 2]] - np.asarray(part[0])[part[1][:, 0]]) * (np.asarray(part[0])[part[1][:, 0]] - c0_), axis=1).mean() * s_ > 0 else flip(part)); K.add(g, nn_(sk, 1), 'metal', True); K.add(g, nn_(si, -1), 'metal', True)
for e in (0, 1): K.add(g, facing(sheet(lambda u, v: mix(fo_(e, v), fi_(e, v), u), 3, NV, BZ * .85, (.2, 2)), np.array([math.cos(CA + (math.pi / 2 if e == 0 else -math.pi / 2)), math.sin(CA + (math.pi / 2 if e == 0 else -math.pi / 2)), 0]) * (-1)), 'metal')
K.add(g, facing(sheet(lambda u, v: mix(fo_(u, 0), fi_(u, 0), v), 49, 2, BZ * .7), -(RB @ np.array([0, 0, 1.]))), 'metal'); tp_ = bc + RB @ np.array([0, 0, 3.02]); [K.add(g, tube([tp_ + RB @ np.array([.16 * math.cos(a), .16 * math.sin(a), 0]), tp_ + RB @ np.array([.34 * math.cos(a), .34 * math.sin(a), .24]), tp_ + RB @ np.array([.30 * math.cos(a), .30 * math.sin(a), .50]), tp_ + RB @ np.array([.04 * math.cos(a), .04 * math.sin(a), .62])], [.08, .085, .08, .08], 8, BZ * 1.05), 'metal', True) for a in np.arange(4) * TAU / 4]
cl_ = bc + RB @ np.array([.1, .35, 2.6]); K.add(g, tube([cl_, cl_ + [.05, .2, -1.0], cl_ + [.05, .3, -1.75]], [.05, .06, .08], 8, IRON), 'metal', True); K.add(g, ball(cl_ + [.05, .32, -1.95], .24, IRON * 1.3, 12, 8), 'metal', True)
K.cyl(78.75, 11.75, 1.62, -1, 3.0, 'metal', id='cracked'); K.box(77.15, 10.35, .40, .60, .5, -1, 2.6, 'metal', id='cracked'); K.box(79.75, 10.15, .40, .60, -.5, -1, 2.6, 'metal', id='cracked')
for i in range(16): a = rr.uniform(0, TAU); R = 2.15 + rr.uniform(0, .5); (abs((a - CA + math.pi) % TAU - math.pi) > .55) and K.card(['c_lav', 'c_fern', 'c_grass'][i % 3], (bc[0] + math.cos(a) * R, bc[1] + math.sin(a) * R, .15), rr.uniform(.7, 1.1), rr.uniform(.7, 1.1), a + math.pi / 2, tint=(1.1, .98, .95))
ma = CA + .66; mz = 1.28; R_ = np.interp(mz, hs_, rs_); mp = bc + RB @ np.array([math.cos(ma) * (R_ + .02), math.sin(ma) * (R_ + .02), mz]); mn = unit(RB @ np.array([math.cos(ma), math.sin(ma), .10])); mr = unit(np.cross([0, 0, 1.], mn)); mark('m_cracked', mp, mr, np.cross(mn, mr), hexc('#c0a468'), stamp='thimble')
P.extra['bell'] = dict(p=g2t(bc + [0, 0, 1.8]), mouth=g2t((bc[0] + math.cos(CA) * 2.0, bc[1] + math.sin(CA) * 2.0, float(land(78.2, 9.2)))), a=CA); at('cracked', 78.1, 8.3, 0); sign(g, 'crack', (76.35, 9.05, .62), .62, .24, (.94, -.34, 0), UP, WOODC * .8); K.add(g, plank((76.35, 9.09, -.1), (76.35, 9.09, .6), .06, .05, (0, 1, 0), WOODC * .8), 'wood')
fence([(71.0, 7.0), (71.8, 9.6), (72.8, 12.7), (83.4, 12.8), (83.5, 10.2)], .6); fence([(71.2, 2.2), (71.3, .9), (79.9, 1.15), (83.6, 1.3)], .6)

# ------------------------------------------------------------ the towers
hero = tower('hero', 60.6, 24.6, 21.5, 3.5, 1, (-.13, -.05), True, swing=True); tower('t2', 26.6, -15.9, 13.5, 2.7, 2, (.06, .12), True, swing=True); tower('t3', 73.6, -11.6, 15.5, 3.0, 3, (-.05, .10), True, swing=True)
b2 = np.array([26.6, -15.9, float(land(26.6, -15.9)) - .4])
for i, (x, y, H, w, s, l) in enumerate(((103, 41, 27, 4.4, 11, (.10, .03)), (34, 49, 24, 4.0, 12, (.12, -.06)), (4, 40, 20, 3.6, 13, (.10, -.05)), (87, 66, 30, 4.8, 14, (-.12, 0)), (126, 6, 28, 4.6, 15, (-.12, .05)), (47, -47, 24, 4.0, 16, (-.06, .12)), (84, -48, 27, 4.4, 17, (.08, .10)), (12, -42, 20, 3.6, 18, (.10, .12)), (118, -40, 26, 4.4, 19, (-.12, .06)), (60, 78, 26, 4.4, 20, (.12, -.04)), (133, 58, 33, 5.2, 21, (-.08, 0)))): tower(f'far{i}', x, y, H, w, 30 + s, l, False, z=2.5 + .055 * math.hypot(x - 46, y - 4), g='far_towers', tint=.95)
# ------------------------------------------------------------ and lavender as far as it goes
def hill(x, y): d = np.hypot(np.asarray(x) - 46, (np.asarray(y) - 4) * 1.3); a = np.arctan2(np.asarray(x) - 46, np.asarray(y) - 4); open_ = np.exp(-((a - math.radians(62)) / .34) ** 2); return 1.5 + (.055 * d + 6.5 * np.sin(a * 5 + 1.) * ss(30, 120, d) + 4.5 * np.sin(x * .035 + 2) * np.cos(y * .04) * ss(20, 80, d)) * (1 - .72 * open_)
def skirt():
    X0, X1, Y0, Y1 = P.x[0], P.x[1], P.y[0], P.y[1]; per = [(X0 + (X1 - X0) * i / 40, Y0) for i in range(40)] + [(X1, Y0 + (Y1 - Y0) * i / 18) for i in range(18)] + [(X1 - (X1 - X0) * i / 40, Y1) for i in range(40)] + [(X0, Y1 - (Y1 - Y0) * i / 18) for i in range(18)]; n = len(per); E = [-.35, 2, 5, 9, 15, 24, 38, 60, 95, 150, 240, 380]; V, C_ = [], []; cx, cy_ = 46, 4
    for e in E:
        for x, y in per:
            a = np.array([x - cx, (y - cy_) * 1.9]); a = a / np.linalg.norm(a); px_, py_ = x + a[0] * e, y + a[1] * e; k = float(ss(0, 26, e)); z = float(land(np.clip(px_, X0, X1), np.clip(py_, Y0, Y1))) * (1 - k) + float(hill(px_, py_)) * k - (.03 if e < 0 else 0); V.append((px_, py_, z)); r_ = .5 + .5 * math.sin((-.469 * px_ + .883 * py_) * .42 + 1.6 * math.sin(px_ * .02)); C_.append(mix(mix(np.array([.92, .74, .86]), np.array([1.08, .92, .72]), r_), np.array([.86, .66, .80]), .5 + .5 * math.sin(px_ * .045) * math.cos(py_ * .05)))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(E) - 1) for i in range(n)]; V = np.array(V); F = np.array(F); K.add('far_hills', facing((V, F, V[F][..., :2] * .22, np.array(C_)), UP), 'lawn', True)
skirt()
q = np.random.default_rng(88)
def growable(x, y):
    p = np.stack([x, y], -1); ok = (path_(p) > .22) & (seg_dist(p, BROOK) > 1.7) & (seg_dist(p, RAV) > 3.4) & (seg_dist(p, RAIL) > 1.35); ok &= ~((x > HX0 - 1.2) & (x < 23.4) & (y > HY0 - .4) & (y < HY1 + .3)) & ~((np.abs(x - 11.5) < 1.35) & (y > 5.4) & (y < 10.6)) & ~((x > 71) & (x < 80.4) & (y > .9) & (y < 4)) & ~((x > 83.4) & (np.abs(y - 5) < 1.9)) & ~((np.abs(x - 78.5) < 2.0) & (y > 9.0) & (y < 13.2)) & ~((x > 76.6) & (x < 80.6) & (y > 7.0) & (y < 9.4)) & (x > -1.3) & ~((np.abs(x - 11.35) < .75) & (y > 2.2) & (y < 6)) & ~((np.abs(x - 19.75) < 1.5 + .22 * (9.4 - y)) & (y > 5.7) & (y < 9.6))
    for t in trunks: ok &= np.hypot(x - t[0], y - t[1]) > t[2] * 1.35
    for (a, b) in ((26.6, -15.9), (60.6, 24.6), (73.6, -11.6)): ok &= np.hypot(x - a, y - b) > 2.1
    return ok & ~((np.abs(x - 40.7) < 6.2) & (np.abs(y - (-1.05 + (x - 35.3) * .236)) < 1.9))
N_ = 7000 if QUICK else 9600; X, Y = q.uniform(-1.2, 95.6, N_ * 7), q.uniform(-17.8, 25.8, N_ * 7); row = np.cos((-.469 * X + .883 * Y + .35 * np.sin(X * .32)) * TAU / 1.32); wood_ = (X > 46.3) & (X < 61.5) & (Y < 15.5); mead = (X < 36) & (Y < 5) & (Y > -13); dens = np.where(wood_, .30, np.where(mead, np.clip(.62 + .75 * row, .04, 1), .62)) * (.72 + .45 * np.sin(X * .33 + 1) * np.sin(Y * .41)); dens = np.where(path_(np.stack([X, Y], -1)) < .7, 1., dens); ok = growable(X, Y) & (q.random(len(X)) < dens); X, Y = X[ok][:N_], Y[ok][:N_]; Z = land(X, Y); w_ = (X > 46.3) & (X < 61.5) & (Y < 15.5); log('lavender', len(X), 'of', int(ok.sum()))
TI = [np.array(c_) for c_ in ((1.10, .96, .98), (1.22, .98, .92), (1.02, .92, 1.05), (1.28, 1.02, .86))]
for x, y, z, w in zip(X, Y, Z, w_):
    b = .5 + .5 * math.sin(x * .19 + 2.) * math.cos(y * .23 + x * .05); tn = mix(TI[0], TI[1], b) * q.uniform(.86, 1.2) if q.random() < .8 else TI[q.integers(4)] * q.uniform(.9, 1.2)
    if w and q.random() < .42: s = q.uniform(.6, 1.1); K.card('c_fern', (x, y, z - .05), s, s * q.uniform(.65, .95), q.uniform(0, TAU), tint=(1.1, .98, .88)); continue
    s = (q.uniform(.48, .82) if q.random() < .7 else q.uniform(.82, 1.12)) * (.85 if w else 1.); K.card('c_lav', (x, y, z - .05), s, s * q.uniform(.92, 1.22), q.uniform(0, TAU), tint=tn)
N3 = 1500 if QUICK else 2800; X, Y = q.uniform(-1.2, 95.6, N3 * 4), q.uniform(-17.8, 25.8, N3 * 4); ok = growable(X, Y) & (q.random(len(X)) < .55 + .45 * np.sin(X * .5 + 2) * np.cos(Y * .37)); X, Y = X[ok][:N3], Y[ok][:N3]; Z = land(X, Y)
for x, y, z in zip(X, Y, Z): s = q.uniform(.38, .78); K.card(['c_grass', 'c_grass', 'c_straw'][q.integers(3)], (x, y, z - .04), s, s * q.uniform(.6, .95), q.uniform(0, TAU), tint=np.array([1.30, 1.06, .74]) * q.uniform(.85, 1.15))
N2 = 700 if QUICK else 1700
for _ in range(N2):
    e = 2 + 46 * q.random() ** 1.6; a = q.uniform(0, TAU); x, y = 46 + math.cos(a) * (51 + e), 4 + math.sin(a) * (23 + e)
    if x < 1 or (P.x[0] < x < P.x[1] and P.y[0] < y < P.y[1]): continue
    k = float(ss(0, 26, max(x - P.x[1], P.x[0] - x, y - P.y[1], P.y[0] - y))); z = float(land(np.clip(x, *P.x), np.clip(y, *P.y))) * (1 - k) + float(hill(x, y)) * k; s = q.uniform(.9, 1.6) + e * .03; K.card('c_lav', (x, y, z - .12), s, s * .9, q.uniform(0, TAU), tint=TI[q.integers(4)] * q.uniform(.85, 1.15))
for _ in range(60): x = q.uniform(5, 36); y = float(np.interp(x, BROOK[:, 0], BROOK[:, 1])) + q.choice([-1, 1]) * q.uniform(1.15, 1.7); (abs(x - 11.4) > 1.4) and K.card(['c_fern', 'c_grass', 'c_fox'][q.integers(3)], (x, y, float(land(x, y)) - .05), q.uniform(.6, 1.1), q.uniform(.6, 1.0), q.uniform(0, 3))
for x, y, z in ((49.6, 3.4, 5.2), (51.6, 6.6, 5.6), (52.6, 1.4, 5.4), (55.6, 5.6, 5.8), (56.8, 2.6, 5.0), (48.0, 9.6, 5.4), (53.4, 11.2, 5.6), (59.4, 4.4, 5.2), (51.4, -4.4, 5.6), (55.6, -4.6, 5.2), (44.6, 13.4, 5.8), (37.6, 14.4, 5.6)): K.anchors.setdefault('beams', []).append([x, y, z])
P.extra['beams'] = [g2t(p) for p in K.anchors['beams']]
finish()
