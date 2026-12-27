"""The whole kingdom, on a table as big as a pond. Felt, paper, buttons and a very steady hand.
It is built here the way it lies when it is right: seen from E1 its little town covers the big one outside to the last chimney."""
from palace_kit import *
import signs
g = K.group('model', (0, 0, 0)); q = np.random.default_rng(5); Z0 = .80; TC = np.array([1.25, 0.])
def pol(r, d): return np.array([r * math.cos(math.radians(d)), r * math.sin(math.radians(d))])
S = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(max((x - a) / (b - a), 0.), 1.))
def H(x, y):
    r = math.hypot(x, y); d = math.degrees(math.atan2(y, x)); t = math.hypot(x - TC[0], y - TC[1]); sea = S(1.75, 1.95, r) * S(44, 36, abs(d)); val = S(40, 62, d) * S(138, 118, d) * S(.7, 1.2, r); gar = S(132, 142, d) if d > 0 else S(-142, -150, d)
    h = Z0 + .035 + .15 * math.exp(-(t / .42) ** 2.6) + .07 * math.exp(-(r / .55) ** 2) + val * (.075 + .055 * math.sin(d * .16 + r * 3.1) * math.sin(r * 2.7 + 1) - .07 * math.exp(-((r - 2.08) / .20) ** 2)) + gar * .022 * round(1.5 + math.sin(r * 4 + d * .05)) + .004 * math.sin(x * 23) * math.sin(y * 19)
    return h * (1 - sea) + (Z0 - .012 + .010 * math.sin(r * 34 + d * .3 + 2 * math.sin(d * .21))) * sea if r < 2.93 else Z0 + .01
def tone(x, y):
    r = math.hypot(x, y); d = math.degrees(math.atan2(y, x)); sea = S(1.75, 2.02, r) * S(45, 37, abs(d)); w = .10 * math.sin(x * 9 + y * 5) + .08 * math.sin(y * 17 - x * 6)
    land = hexc('#8f9a52') * 1.25 if 40 < d < 134 else hexc('#7f9455') * 1.2 if d > 134 or d < -146 else hexc('#d3a765') * 1.15 if d < -38 else hexc('#a98f5e') * 1.1
    if math.hypot(x - TC[0], y) < .62: land = hexc('#a88a5e') * 1.1
    if r < .75: land = hexc('#8f9a5a') * 1.15
    beach = sea * (1 - sea) * 4; c = land * (1 + w) * (1 - sea) + mix(np.array([.30, .78, .82]), np.array([.045, .27, .52]), S(1.95, 2.9, r)) * (1 + 2.0 * max(0, math.sin(r * 34 + d * .3 + 2 * math.sin(d * .21)) - .80)) * sea; return c * (1 - beach * .6) + hexc('#f0d9a0') * 1.2 * beach * .6
rs = np.unique(np.concatenate([np.linspace(0, 2.93, 34), [2.935, 2.95]])); ds = np.arange(0, 360, 3.); V = [(0, 0, H(0, 0))] + [(*pol(r, d), H(*pol(r, d))) for r in rs[1:] for d in ds]; C_ = [tone(0, .01)] + [tone(*pol(r, d)) for r in rs[1:] for d in ds]; n = len(ds); F = [(0, 1 + j, 1 + (j + 1) % n, 1 + (j + 1) % n) for j in range(n)] + [(1 + i * n + j, 1 + (i + 1) * n + j, 1 + (i + 1) * n + (j + 1) % n, 1 + i * n + (j + 1) % n) for i in range(len(rs) - 2) for j in range(n)]
V = np.array(V); F = np.array(F); isea = np.array([math.hypot(*v[:2]) > 1.9 and abs(math.degrees(math.atan2(v[1], v[0]))) < 40 for v in V]); fs = isea[F].all(1)
for m, k in (('felt', ~fs), ('canvas', fs)): K.add(g, facing((V, F[k], V[F[k]][..., :2] * (1.6 if m == 'felt' else 2.6), np.array(C_)), UP), m, True)
def bx(x, y, z, w, d, h, rz=0., col=SAND, m='plaster', grp=g, top=1.12):
    """a very small box with no bottom"""
    c, s = math.cos(rz), math.sin(rz); P4 = [(x + a * w / 2 * c - b * d / 2 * s, y + a * w / 2 * s + b * d / 2 * c) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; v = np.array([(*p, z) for p in P4] + [(*p, z + h) for p in P4]); f = np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); f2 = f + np.arange(5)[:, None] * 0; vv = v[f2].reshape(-1, 3); ff = np.arange(20).reshape(5, 4); cc = np.repeat(np.array([.80, .95, .86, .72, top]), 4)[:, None] * np.asarray(col); K.add(grp, (vv, ff, np.tile(np.array([(0, 0), (w * 2, 0), (w * 2, h * 2), (0, h * 2)]), (5, 1, 1)), cc), m)
def mini(x, y, z, w, h, rh, seed, k=1.):
    """one town house, leaning over to hear what the next one said. returns its pieces, so that it can also stand a long way off"""
    r = np.random.default_rng(seed); L_ = rotm(r.normal(0, .05), r.normal(0, .07), r.uniform(0, 1.5)); a0 = r.uniform(0, 6); T = lambda v: np.asarray(v) @ L_.T + [x, y, z]; o = []
    v, f, u, c = lathe((0, 0, 0), [(w * .62, -.02), (w * .50, h * .42), (w * .52, h * .55), (w * .70, h * .60), (w * .62, h * .97), (w * .60, h)], (1, 1, 1), 6, (3, 3), rfun=lambda a, t: 1 + .10 * np.cos(a * 2 + a0)); o.append(((T(v), f, u, np.tile([hexc('#f0d9a8'), hexc('#e6b98a'), hexc('#d9c0a0'), hexc('#e8c9c0')][r.integers(4)] * r.uniform(.95, 1.2) * k, (len(v), 1))), 'plaster', True))
    v, f, u, c = lathe((0, 0, h - .004), [[(w * .92, 0), (w * .72, rh * .14), (w * .50, rh * .42), (w * .24, rh * .76), (.04 * w, rh)], [(w * .90, 0), (w * .86, rh * .14), (w * .70, rh * .40), (w * .36, rh * .62), (w * .06, rh)], [(w * 1.0, 0), (w * .80, rh * .10), (w * .62, rh * .36), (w * .30, rh * .60), (.03 * w, rh)]][seed % 3], (1, 1, 1), 7, (3, 3)); t = np.clip((v[:, 2] - h) / rh, 0, 1); v[:, 0] += r.choice([-1, 1]) * r.uniform(.12, .45) * rh * t ** 2.4; o.append(((T(v), f, u, np.tile([hexc('#b8563f'), hexc('#5f7f78'), hexc('#8a5a72'), hexc('#c08a4c')][r.integers(4)] * 2.1 * k, (len(v), 1))), 'shingle', True))
    for i in range(r.integers(3, 6)):
        a = (-math.pi / 2 + r.normal(0, .5)) if i == 0 else r.uniform(0, TAU); zz = r.uniform(.25, .9) * h; r_ = w * (.735 if zz > h * .58 else .63) ; n_ = np.array([-math.sin(a), math.cos(a), 0]); n_ = np.array([math.cos(a + math.pi / 2), math.sin(a + math.pi / 2), 0]); c_ = L_ @ (n_ * r_ + UP * zz) + [x, y, z]; t_ = np.array([-n_[1], n_[0], 0]); qw, qh = w * .10, w * .26; n2 = L_ @ n_; o.append((facing(quad([c_ - t_ * qw, c_ + t_ * qw, c_ + t_ * qw + UP * qh, c_ - t_ * qw + UP * qh], lampc(1.7, 1.05, .45) * r.uniform(.8, 1.2)), n2), 'lamp', False))
    return o
# ---- the town: as seen from E1, t is how far to the right (north), dist how far off
TOWN = []; house = lambda t, dist, w, h, rh, seed: TOWN.extend(mini(E1[0] - dist, t * dist / 2.2, H(E1[0] - dist, t * dist / 2.2) - .004, w, h, rh, seed))
for t, dist, w, h, rh, sd in [(-.355, 2.16, .040, .07, .07, 1), (-.30, 2.22, .050, .13, .09, 4), (-.225, 2.20, .046, .24, .17, 3), (-.155, 2.26, .056, .14, .11, 7), (-.065, 2.24, .078, .27, .23, 5), (.022, 2.18, .050, .16, .12, 10), (.215, 2.20, .050, .13, .12, 13), (.285, 2.26, .056, .23, .16, 8), (.355, 2.18, .042, .09, .09, 11)]: house(t, dist, w, h, rh, sd)
for i, (t, dist) in enumerate([(-.40, 2.35), (-.32, 2.40), (-.26, 2.42), (-.19, 2.48), (-.11, 2.46), (-.02, 2.50), (.045, 2.42), (.20, 2.44), (.25, 2.52), (.33, 2.44), (.39, 2.34), (-.34, 1.98), (-.25, 1.95), (-.17, 1.93), (-.09, 1.90), (-.01, 1.92), (.05, 1.98), (.19, 1.96), (.26, 1.95), (.33, 2.0), (-.12, 1.76), (-.04, 1.74), (.20, 1.79), (-.21, 1.80), (-.15, 2.68), (.0, 2.70), (.26, 2.70), (-.28, 2.62)]): house(t, dist, q.uniform(.034, .044), q.uniform(.045, .085), q.uniform(.045, .08), 20 + i)
for p, m, sm in TOWN: K.add(g, p, m, sm)
def post(x, y, z, h, k): return [(tube([(x, y, z), (x, y, z + h)], [.0035 * k] * 2, 4, INK * 2), 'metal', False), (ball((x, y, z + h + .006 * k), .010 * k, lampc(2.2, 1.5, .8), 6, 4), 'lamp', True)]
GP = (E1[0] - 2.2, .118); LP = post(*GP, H(*GP), .075, 1.); TOWN += LP; [K.add(g, *p) for p in LP]                     # the gap, with one lamp still on
E_, KF = E1, 15.; ft = K.group('far_town', shadow=False); P.hide.add('far_town')
for p, m, sm in TOWN: v, f_, u, c = onto(p, E_, KF); K.add(ft, (v, f_, u, c * (1.35 if m != 'lamp' else 1.)), m, sm)
hl = sheet(lambda u, v: (lambda r, a: np.array([TC[0] + r * math.cos(a) * 1.1, r * math.sin(a), (H(TC[0] + r * math.cos(a), r * math.sin(a)) - .004) if r < .6 else .82 - (r - .6) * 1.3]))(1.0 * v, u * TAU), 40, 12, hexc('#6a5a4a') * 1.3, (6, 2), closed=True); K.add(ft, facing(onto(hl, E_, KF), UP), 'felt', True)
# ---- the sea, with a pier
for i, r_ in enumerate((2.02, 2.20, 2.38, 2.56, 2.74)):
    wv = lambda u, v, k: (lambda d: (*pol(r_ + .010 * v + k * .002, d), Z0 - .02 + v * (.040 + .007 * i + (.013 + .003 * i) * abs(math.sin(d * .155 * (1 - .06 * i) * math.pi / 2 + i * 1.3)))))(-35.5 + 71 * u); wc = lambda u, v: mix(mix(np.array([.16, .56, .62]), np.array([.05, .26, .50]), i / 4) * 1.15, PEARL * 1.0, max(0., (v - .74) / .26) ** 1.5)
    K.add(g, facing(sheet(lambda u, v: wv(u, v, 1), 47, 4, wc, (6, .3)), (1, 0, 0)), 'canvas'); K.add(g, facing(sheet(lambda u, v: wv(u, v, -1), 47, 2, lambda u, v: mix(np.array([.16, .56, .62]), np.array([.05, .26, .50]), i / 4) * .9, (6, .3)), (-1, 0, 0)), 'canvas')
pr = np.array([pol(r, 9) for r in np.linspace(1.80, 2.55, 14)]); K.add(g, plank((*pr[0], Z0 + .075), (*pr[-1], Z0 + .075), .055, .008, UP, WD * 1.3, n=3), 'wood'); [bx(*(p + s * .022 * np.array([-math.sin(math.radians(9)), math.cos(math.radians(9))])), Z0 - .02, .008, .008, .095, 0, WD) for p in pr for s in (-1, 1)]; [K.add(g, *p) for x in (4, 9, 13) for p in post(*pr[x], Z0 + .08, .06, .9)]
for r, d, a in ((2.3, -14, .4), (2.62, 24, 1.9), (2.5, -27, 2.6)): c = pol(r, d); K.add(g, lathe((*c, Z0 - .008), [(.012, 0), (.026, .016), (.028, .020)], [hexc('#b8443a'), hexc('#e8d9b0'), hexc('#5f8c80')][int(d) % 3] * 1.2, 7, sq=(2.0, 1), rot=rotm(0, 0, a), capB=True), 'wood', True); K.add(g, tube([(*c, Z0), (*c, Z0 + .10)], [.0028] * 2, 3, WDD), 'wood'); K.add(g, quad([(*c, Z0 + .03), (c[0] + .045 * math.cos(a), c[1] + .045 * math.sin(a), Z0 + .035), (*c, Z0 + .10), (*c, Z0 + .10)], PAPER * 1.2), 'canvas'); K.add(g, flip(quad([(*c, Z0 + .03), (c[0] + .045 * math.cos(a), c[1] + .045 * math.sin(a), Z0 + .035), (*c, Z0 + .10), (*c, Z0 + .10)], PAPER * 1.2)), 'canvas')
for i in range(26): r, d = q.uniform(2.0, 2.88), q.uniform(-36, 36); c = pol(r, d); e = pol(1, d + 90) * q.uniform(.02, .05); K.add(g, facing(quad([(*(c - e), Z0 - .004), (*(c + e), Z0 - .004), (*(c + e * .6 + pol(.008, d)), Z0 - .003), (*(c - e * .6 + pol(.008, d)), Z0 - .003)], PEARL * 1.3), UP), 'plaster')
# ---- the bells, and the line that goes past them
rail = [pol(1.38 + .72 * S(30, 66, d), d) for d in np.linspace(28, 86, 30)]
for s in (-.016, .016): K.add(g, tube([(*(p + s * unit(np.append(p, 0))[:2]), H(*p) + .010) for p in rail], [.0032] * 30, 4, IRON * 1.8), 'metal')
for i in range(1, 30, 1): p = rail[i]; bx(p[0], p[1], H(*p), .012, .058, .007, math.radians(28 + i * 2), WD)
tp = rail[22]; ta = math.radians(28 + 22 * 2) + math.pi / 2; bx(*tp, H(*tp) + .015, .085, .042, .050, ta, hexc('#a9553f') * 1.4); bx(*tp, H(*tp) + .040, .080, .040, .016, ta, lampc(1.6, 1.0, .5), 'lamp'); bx(*tp, H(*tp) + .058, .092, .048, .010, ta, CREAM * 1.1)
for r, d, h in ((1.35, 52, .13), (1.62, 74, .17), (1.45, 98, .15), (2.42, 58, .15), (2.52, 74, .12), (2.45, 108, .18), (1.9, 116, .16), (1.15, 84, .11)):
    c = pol(r, d); z = H(*c) - .005; a = q.uniform(0, 1.5); bx(*c, z, .060, .060, h * .6, a, hexc('#d9b98a') * 1.1); [bx(c[0] + .022 * math.cos(a + k * TAU / 4 + .785) * 1.2, c[1] + .022 * math.sin(a + k * TAU / 4 + .785) * 1.2, z + h * .6, .008, .008, h * .36, a, WD) for k in range(4)]; K.add(g, lathe((*c, z + h * .64), [(.020, 0), (.017, .008), (.012, .022), (.002, .028)], BRASS * 1.3, 8), 'metal', True); K.add(g, lathe((*c, z + h * .95), [(.046, 0), (.026, .022), (.003, .065)], hexc('#5f7f78') * 2.0, 6), 'shingle')
for i in range(12): c = pol(q.uniform(1.2, 2.7), q.uniform(48, 124)); K.add(g, bead((*c, H(*c) + .010), .012, PEARL * 1.1, 5), 'felt', True)
# ---- the gardens, where she came in
def tuft(x, y, s, col): z = H(x, y); K.add(g, tube([(x, y, z), (x, y, z + s * 1.1)], [s * .13] * 2, 4, WDD), 'wood'); K.add(g, chip((x, y, z + s * 1.7), (s * 1.6, s * 1.6, s * 1.4), None, col, .22, int(x * 91 + y * 37) % 97, 7, 4), 'felt', True)
HG = hexc('#5f8648') * 1.25
for r, d0, d1 in ((1.0, 146, 172), (1.25, 180, 210), (1.62, 150, 166), (1.62, 172, 205), (2.0, 146, 160), (2.0, 184, 212), (2.55, 148, 168), (2.55, 176, 208), (2.80, 146, 212)):
    for d in np.arange(d0, d1, 9 / r): c = pol(r, d); bx(*c, H(*c) - .01, .05, 9.4 / r / 57.3 * r, .065, math.radians(d), HG * q.uniform(.85, 1.15) * 1.5, 'felt')
for d in (150, 166, 184, 200): [bx(*pol(r, d), H(*pol(r, d)) - .01, .10, .045, .06, math.radians(d), HG * q.uniform(.85, 1.1) * 1.5, 'felt') for r in np.arange(1.05, 2.5, .10) if q.random() < .55]
c = pol(1.82, 178); z = H(*c) - .01; K.add(g, lathe((*c, z), [(.075, 0), (.066, .05), (.062, .17), (.074, .18), (.074, .20), (.055, .20), (.05, .17)], SAND * 1.05, 10, (3, 3)), 'plaster', True); [bx(c[0] + .064 * math.cos(a), c[1] + .064 * math.sin(a), z + .20, .018, .018, .022, a, SAND * 1.05) for a in np.arange(8) * TAU / 8]; K.add(g, lathe((c[0], c[1], z + .16), [(.05, 0), (.03, .05), (.004, .11)], hexc('#b8563f') * 2., 8), 'shingle')
c = pol(2.25, 196); K.add(g, lathe((*c, H(*c) - .004), [(.15, 0), (.15, .012), (.125, .014), (.0, .010)], hexc('#5f98a0') * 1.2, 16, sq=(1.3, 1)), 'metal', True)
for i in range(34): r, d = q.uniform(.95, 2.75), q.uniform(144, 213); c = pol(r, d); math.hypot(*(c - pol(2.25, 196))) > .24 and tuft(*c, q.uniform(.028, .05), [hexc('#e8a0b0'), hexc('#8fa85a'), hexc('#f0c8c0'), hexc('#7f9a50')][q.integers(4)] * 1.7)
for r, d in ((1.35, 156), (1.8, 160), (2.3, 172), (2.3, 206), (1.4, 196)): [K.add(g, *p) for p in post(*pol(r, d), H(*pol(r, d)), .07, .9)]
# ---- the long way round
for i, r in enumerate(np.arange(.98, 2.86, .185)):
    m = max(5, int(r * 107 / 57.3 / .20)); gap = set(q.choice(m, max(1, m // 5), replace=False))
    for j in range(m):
        d = -146 + (j + .5) * 104 / m; j not in gap and bx(*pol(r, d), H(*pol(r, d)) - .01, .030, r * 104 / m / 57.3 + .012, .085 + .02 * q.random(), math.radians(d), SAND * q.uniform(.85, 1.1))
        if q.random() < .24 and r < 2.75: c = pol(r + .092, d + 52 / m); bx(*c, H(*c) - .01, .185, .030, .085, math.radians(d + 52 / m), SAND * q.uniform(.85, 1.1))
for r, d in ((1.35, -120), (2.1, -80), (2.5, -132)): [K.add(g, *p) for p in post(*pol(r, d), H(*pol(r, d)), .12, .9)]
# ---- and the palace, on a stalk, because nobody could agree where it stands
pc = pol(2.62, 97); pz = 1.02; K.add(g, tube([(*pc, Z0), (*pc, pz - .06)], [.012, .008], 7, BRASS), 'metal', True); K.add(g, lathe((*pc, Z0 + .005), [(.05, 0), (.045, .012), (.012, .02)], BRASS, 10), 'metal', True); K.add(g, lathe((*pc, pz), [(.02, -.09), (.10, -.045), (.185, -.012), (.19, 0), (.0, .001)], SAND * .95, 18, (3, 3), rfun=lambda a, t: 1 + .05 * np.cos(a * 5)), 'stone', True)
for k in range(20):
    a = TAU * k / 20
    if k not in (0, 1, 13, 14, 15, 16, 17): bx(pc[0] + .125 * math.cos(a), pc[1] + .125 * math.sin(a), pz, .014, .036, .075 + .01 * q.random(), a, SAND * 1.1)
K.add(g, lathe((*pc, pz), [(.036, 0), (.030, .012), (.048, .016), (.048, .022), (0, .023)], WD * 1.3, 14), 'wood', True); [K.add(g, chip((pc[0] + .030 * math.cos(a), pc[1] + .030 * math.sin(a), pz + .026), (.016, .016, .012), None, c_, .1, 3, 6, 4), 'felt', True) for a, c_ in ((.4, hexc('#8fa85a')), (2.2, hexc('#e8a0b0')), (4., hexc('#d3a765')), (5.2, hexc('#5f98a0')))]
for k in range(8): a = TAU * k / 8; tack('model_tk', [(pc[0] + .125 * math.cos(a) * math.cos(t), pc[1] + .125 * math.sin(a) * math.cos(t), pz + .08 + .085 * math.sin(t)) for t in np.linspace(0, 1.4, 7)], .011, .008, .0011)
K.g['model_tk']['parent'] = 'model'; K.g['model_tk']['o'] = np.zeros(3)
me = np.array([pc[0] + .078 * math.cos(-1.9), pc[1] + .078 * math.sin(-1.9), pz + .001]); gm = K.group('model_me', me, parent='model'); BL = hexc('#3f62a8') * 1.35
K.add(gm, lathe(me, [(.0052, 0), (.0050, .010), (.0085, .011), (.0065, .024), (.0050, .031), (.0025, .034)], [hexc('#4a3a34')] * 2 + [BL] * 4, 8), 'felt', True); K.add(gm, ball(me + [0, 0, .0385], .0062, hexc('#f0c8a8') * 1.1, 8, 6), 'clay', True); K.add(gm, ball(me + [.0012, .0022, .0400], .0068, hexc('#6a3f2c') * 1.2, 8, 6), 'felt', True)
ga = K.group('model_arm', me + [.006, 0, .029], parent='model_me'); K.add(ga, tube([me + [.006, 0, .029], me + [.012, 0, .024], me + [.016, 0, .017]], [.0022, .0020, .0018], 5, BL), 'felt', True); P.extra['me'] = g2t(me)
# ---- names, on pins
def pin(k, x, y, h=.16, w=.13, rz=math.pi / 2, hh=None):
    z = H(x, y) if hh is None else hh; K.add(g, tube([(x, y, z - .01), (x, y, z + h)], [.0022] * 2, 4, BRASS), 'metal'); K.add(g, bead((x, y, z + h + .004), .006, hexc('#b8443a') * 1.2, 5), 'clay', True); d = np.array([math.cos(rz), math.sin(rz), 0]); a, b, c2, d2 = UVS[k]; hw = w * .373
    for s in (1, -1): p0 = np.array([x, y, z + h - .012]); L_ = [p0, p0 + d * w * 1.0, p0 + d * w - UP * hw, p0 - UP * hw]; K.add(g, facing(quad([L_[3], L_[2], L_[1], L_[0]] if s > 0 else [L_[2], L_[3], L_[0], L_[1]], (1.1, 1.1, 1.1), ((a, b), (c2, b), (c2, d2), (a, d2))), np.cross(d, UP) * s), 'signs')
pin('f_gard', *pol(2.35, 164), rz=math.radians(75)); pin('f_maze', *pol(2.45, -98), rz=math.radians(-8), w=.16); pin('f_town', 1.15, -.60, .15, rz=math.radians(90)); pin('f_bell', *pol(2.3, 88), rz=math.radians(0)); pin('f_sea', *pol(2.55, -20), .17, rz=math.radians(70)); pin('f_gap', E1[0] - 2.15, .100, .075, .055, math.pi / 2)
# ---- the table it is on. the top turns
K.add(g, lathe((0, 0, 0), [(2.70, .60), (2.98, .62), (3.05, .66), (3.02, .70), (3.07, .74), (3.07, .80), (3.03, .835), (2.96, .84), (2.94, .80)], WD * 1.05, 72, (.8, 2), capB=False), 'wood', True); K.add(g, tube([(3.075 * math.cos(a), 3.075 * math.sin(a), .77) for a in np.linspace(0, TAU, 73)], [.012] * 73, 5, BRASS, capA=False, capB=False), 'metal', True)
for k in range(12): a = TAU * k / 12 + .13; d = np.array([math.cos(a), math.sin(a), 0]); K.add(g, tube([d * 3.03 + UP * .70, d * 3.13 + UP * .70], [.012] * 2, 6, BRASS), 'metal'); K.add(g, lathe(d * 3.12 + UP * .70, [(.012, 0), (.022, .02), (.026, .07), (.014, .11), (.002, .115)], hexc('#a8402f') * 1.2, 8, rot=np.stack([np.cross(UP, d), UP, d], 1)), 'wood', True)
h_ = 'hall'; K.add(h_, lathe((0, 0, 0), [(2.35, 0), (2.35, .07), (2.22, .10), (2.18, .16), (2.18, .50), (2.30, .55), (2.42, .60)], WDD * 1.05, 48, (.8, .8), capB=False), 'wood', True)
for k in range(16): a = TAU * k / 16; d = np.array([math.cos(a), math.sin(a), 0]); K.add(h_, lathe(d * 2.62, [(.10, 0), (.10, .05), (.06, .10), (.085, .30), (.05, .48), (.09, .56), (.09, .60)], WD, 9), 'wood', True); K.add(h_, facing(quad([d * 2.19 + np.cross(UP, d) * s * .24 + UP * z for s, z in ((-1, .20), (1, .20), (1, .46), (-1, .46))], WD * 1.1), d), 'wood')
K.cyl(0, 0, 3.08, -1, .86, 'wood', id='model', nocam=1); P.extra['palacelet'] = g2t((*pc, pz)); P.extra['minitown'] = g2t((TC[0], 0, 1.1))
