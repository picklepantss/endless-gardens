"""What the palace is made of: walls with properly round holes in, stone that has stopped falling, pearls, candles,
and white cotton for everything nobody got round to. (`from palace_kit import *` gives a script the whole workshop as well.)"""
from place import *
G_, KO, MI, RE = 'goudy-bookletter-1911', 'kotta-one', 'milonga', 'reenie-beanie'
PAPER, SAND, PLUM, NIGHT, MILK, GOLD = hexc('#f0dfb8'), np.array([1.10, .95, .76]), hexc('#4a2f52'), hexc('#20274C'), hexc('#91BCB3'), hexc('#C99655'); PEARL, CARPET = hexc('#efe6da') * 1.15, hexc('#b0402f'); COTTON = np.array([1.75, 1.66, 1.48]); ZU = 4.35
R, RW, LZ, XS, E1 = 7.5, 7.8, -.54, -16.5, np.array([3.45, 0, 1.06])          # the hall, the middle of its wall, how much lower the landing is, where the second view comes right, and where one's eye has to be for the first
WD, WDD = hexc('#8a5636') * 1.2, hexc('#5c3a2c') * 1.2
lampc = lambda r, g, b: np.array([r / 1.4, g / .8, b / .3375])          # the lamp shader warms everything. this is the colour to write down for the colour one wants
PALE, WARM, ROSY = lampc(.95, .90, 1.02), lampc(1.35, .86, .42), lampc(1.0, .30, .62)
import setkit as _sk
def lathe(c, prof, col, seg=16, uv=(2, 2), capA=False, capB=True, rot=None, sq=(1, 1), rfun=None):
    """setkit's, but a profile that goes up and comes down again (a cup, a rim) keeps its rings the same way round. there the inside came out mirrored, which put a lid on it"""
    v, f, u, k = _sk.lathe((0, 0, 0), prof, col, seg, uv, capA, capB, None, sq, rfun); v = np.array(v); f = np.array(f); n = len(prof); r = v[:n * seg].reshape(n, seg, 3); bad = np.sign(r[:, 1, 1]) != np.sign(r[0, 1, 1])
    if bad.any():
        r[bad, :, 1] *= -1; v[:n * seg] = r.reshape(-1, 3); a = v[f]; t = np.concatenate([a[:, [0, 1, 2]], a[:, [0, 2, 3]]])
        if (np.cross(t[:, 0], t[:, 1]) * t[:, 2]).sum() < 0: f = f[:, ::-1]; u = np.array(u)[:, ::-1]
    return (v if rot is None else v @ np.asarray(rot, float).T) + np.asarray(c, float), f, u, k

# ------------------------------------------------------------------ stone
def block(c, size, rot=None, col=(1, 1, 1), b=.03, jit=0., uv=.5, seed=0):
    """a squared stone with its edges rubbed off: forty-four triangles, and glad of the work"""
    s = np.array(size, float) / 2; b = min(b, s.min() * .8); sg = np.array([(x, y, z) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float); V = []
    for q in sg:
        for ax in range(3): p = q * (s - b); p[ax] = q[ax] * s[ax]; V.append(p)
    V = np.array(V); ix = lambda x, y, z, ax: ((x > 0) * 4 + (y > 0) * 2 + (z > 0)) * 3 + ax; F = []
    for ax in range(3):
        i, j = [(1, 2), (2, 0), (0, 1)][ax]
        for sd in (-1, 1):
            f = []
            for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): q = [0, 0, 0]; q[ax] = sd; q[i] = u; q[j] = v; f.append(ix(*q, ax))
            F.append(f if sd > 0 else f[::-1])
        for u in (-1, 1):
            for v in (-1, 1): q0 = [0, 0, 0]; q0[i] = u; q0[j] = v; q0[ax] = -1; q1 = list(q0); q1[ax] = 1; f = [ix(*q0, i), ix(*q1, i), ix(*q1, j), ix(*q0, j)]; F.append(f if u * v > 0 else f[::-1])
    for x in (-1, 1):
        for y in (-1, 1):
            for z in (-1, 1): f = [ix(x, y, z, 0), ix(x, y, z, 1), ix(x, y, z, 2)]; f = f if x * y * z > 0 else f[::-1]; F.append([*f, f[2]])
    F = np.array(F)
    if jit: V = V + n3(V + seed * 1.7, 2.1, seed)[:, None] * V / (np.linalg.norm(V, axis=1, keepdims=True) + 1e-6) * jit
    U = uv_box(V, F, uv) + np.random.default_rng(abs(int(seed)) + 3).random(2) * 3; V = V if rot is None else V @ np.asarray(rot, float).T; return V + np.asarray(c, float), F, U, np.tile(np.asarray(col, float), (len(V), 1))
def unseen(part, n, lim=.5):
    """leave out the sides that look along n: into a wall, or at the floor's own feet. nobody paints the back of the scenery"""
    nm = lambda p: np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]) + np.cross(p[:, 2] - p[:, 0], p[:, 3] - p[:, 0]); v = np.asarray(part[0], float); p = v[np.asarray(part[1])]; part = flip(part) if np.einsum('ij,ij->i', nm(p), p.mean(1) - v.mean(0)).sum() < 0 else part; v, f, u, c = part; v = np.asarray(v, float); f = np.asarray(f); m = nm(v[f]); m = m / (np.linalg.norm(m, axis=1, keepdims=True) + 1e-12); k = m @ np.asarray(n, float) < lim; ids, inv = np.unique(f[k], return_inverse=True); return v[ids], inv.reshape(-1, 4), np.asarray(u, float)[k], np.asarray(c, float)[ids]
def flatmap(a, b):
    """a plain wall from plan point a to b: (s, z, out) -> xyz. out is to the right of somebody walking from a to b. returns the map and its length"""
    o, d, n, L = frame2(a, b); return (lambda s, z, out=0.: np.array([o[0] + d[0] * s + n[0] * out, o[1] + d[1] * s + n[1] * out, z])), L
def roundmap(c, R, b0, b1):
    """a wall round a centre, from compass bearing b0 to b1. walked clockwise its right-hand side is the inside, so out>0 is into the room"""
    w = math.radians(b1 - b0); return (lambda s, z, out=0.: (lambda a: np.array([c[0] + math.sin(a) * (R - out * (1 if w > 0 else -1)), c[1] + math.cos(a) * (R - out * (1 if w > 0 else -1)), z]))(math.radians(b0) + s / R * (1 if w > 0 else -1))), abs(w) * R
def Arch(s, w, lo, hi): return dict(s=s, w=w, lo=lambda x: lo, hi=lambda x: hi + math.sqrt(max(0., w * w - (x - s) ** 2)), zc=hi, z0=lo, kind='arch')
def Ring(s, r, zc, lo=-99.): return dict(s=s, w=r, lo=lambda x: max(lo, zc - math.sqrt(max(0., r * r - (x - s) ** 2))), hi=lambda x: max(lo, zc + math.sqrt(max(0., r * r - (x - s) ** 2))), zc=zc, z0=lo, kind='ring')
def Rect(s0, s1, z0, z1): return dict(s=(s0 + s1) / 2, w=(s1 - s0) / 2, lo=lambda x: z0, hi=lambda x: z1, zc=z1, z0=z0, kind='rect')
def arcwall(g, pos, L, z0, z1, holes=(), mat='slabs', col=SAND, cell=.75, uv=.52, side=1, thick=.4, reveal=None, n=14, shade=(.80, 1.06), wob=0., seed=0, off=None, zt=None, tint=None, s0=0.):
    """a wall with holes that are really round. side: which face to build (1: the one toward out>0). zt(s): a top that somebody stopped at. tint(s, z): extra colour"""
    hs = sorted(holes, key=lambda h: h['s']); lines, x = [], s0; o = thick / 2 if off is None else off; top = zt or (lambda s: z1); V, F, U, C, ix = [], [], [], [], {}
    for h in hs: a, b = h['s'] - h['w'], h['s'] + h['w']; (a - x > .01) and lines.append((np.linspace(x, a, max(1, int(round((a - x) / cell))) + 1), None)); k = 2 if h['kind'] == 'rect' else n + 1; lines.append((np.linspace(a, b, k) if h['kind'] == 'rect' else h['s'] - h['w'] * np.cos(np.linspace(0, math.pi, k)), h)); x = b
    if L - x > .01: lines.append((np.linspace(x, L, max(1, int(round((L - x) / cell))) + 1), None))
    c = np.asarray(col, float)
    def vert(s, z):
        k = (round(s, 3), round(z, 3))
        if k not in ix:
            ix[k] = len(V); p = pos(s, z, side * o); V.append(p)
            t = min(max((z - z0) / max(z1 - z0, .1), 0), 1); q = c * (shade[0] + (shade[1] - shade[0]) * t ** .7) * (1 + .10 * float(n3(p, .55, seed + 9))); C.append(q * np.asarray(tint(s, z), float) if tint else q)
        return ix[k]
    def strip(sa, sb, lo, hi):
        la, lb, ha, hb = lo(sa), lo(sb), hi(sa), hi(sb); m = max(1, int(math.ceil(max(ha - la, hb - lb) / cell)))
        if max(ha - la, hb - lb) < .012: return
        for i in range(m):
            f = lambda s, a, b, t: (s, a + (b - a) * t); q = [f(sa, la, ha, i / m), f(sb, lb, hb, i / m), f(sb, lb, hb, (i + 1) / m), f(sa, la, ha, (i + 1) / m)]; q = q if side > 0 else q[::-1]; id_ = [vert(*p) for p in q]
            if len(set(id_)) < 3: continue
            if len(set(id_)) == 3: k = next(j for j in range(4) if id_[j] == id_[(j + 1) % 4]); id_ = id_[k + 1:] + id_[:k + 1]; q = q[k + 1:] + q[:k + 1]; id_ = [id_[0], id_[1], id_[2], id_[2]]; q = [q[0], q[1], q[2], q[2]]
            F.append(id_); U.append([(p[0] * uv * side + seed * .37, (p[1] - z0) * uv) for p in q])
    for S, h in lines:
        for sa, sb in zip(S[:-1], S[1:]):
            if h is None: strip(sa, sb, lambda s: z0, top)
            else: strip(sa, sb, lambda s: z0, lambda s: max(z0, h['lo'](s))); strip(sa, sb, h['hi'], top)
    K.add(g, (np.array(V), np.array(F), np.array(U), np.array(C)), mat)
    if reveal is not False:
        rm, rc = reveal or (mat, c * .92)
        for h in hs:
            P_ = outline(h, n); q = np.array([[pos(s, z, -thick / 2), pos(s, z, thick / 2)] for s, z in P_]); m = len(P_); ln = np.concatenate([[0], np.cumsum([math.dist(P_[i], P_[i + 1]) for i in range(m - 1)])]) * uv; fs = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(m - 1)]; us = [[(0, ln[i]), (thick * uv, ln[i]), (thick * uv, ln[i + 1]), (0, ln[i + 1])] for i in range(m - 1)]; v = q.reshape(-1, 3)
            cc = pos(h['s'], h['zc'], 0); p4 = v[np.array(fs)]; nn = np.cross(p4[:, 1] - p4[:, 0], p4[:, 2] - p4[:, 0]); turn = np.einsum('ij,ij->i', nn, cc - p4.mean(1)) < 0; fs = [f[::-1] if t else f for f, t in zip(fs, turn)]; us = [u[::-1] if t else u for u, t in zip(us, turn)]; K.add(g, (v, np.array(fs), np.array(us, float), np.tile(np.asarray(rc, float), (len(v), 1))), rm)
def outline(h, n=14, base=True):
    """the edge of a hole, from its bottom left over the top to its bottom right"""
    s, w = h['s'], h['w']
    if h['kind'] == 'rect': return [(s - w, h['z0']), (s - w, h['zc']), (s + w, h['zc']), (s + w, h['z0'])]
    if h['kind'] == 'arch': return [(s - w, h['z0'])] * bool(base) + [(s - w * math.cos(a), h['zc'] + w * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)] + [(s + w, h['z0'])] * bool(base)
    lo = h['z0']; a0 = -math.pi / 2 if lo < h['zc'] - w else math.asin((lo - h['zc']) / w); return [(s - w * math.cos(a), h['zc'] + w * math.sin(a)) for a in np.linspace(a0, math.pi - a0, 2 * n + 1)]
def stones(g, pos, h, n=11, d=.30, t=.12, out=.2, col=SAND, mat='slabs', key=1.35, seed=0, jambs=.42, gap=.012, both=False):
    """the ring of stones round a hole, a hair proud of the wall, with somebody important in the middle"""
    q = np.random.default_rng(abs(int(seed)) + 5); s, w, zc = h['s'], h['w'], h['zc']; e = lambda a, b, o_: unit(pos(a + .01, b, o_) - pos(a, b, o_)); a0 = 0. if h['kind'] == 'arch' else (-math.pi / 2 if h['z0'] < zc - w else math.asin((h['z0'] - zc) / w)); an = np.linspace(a0, math.pi - a0, n + 1)
    for sd in (1, -1) if both else (1,):
        for i in range(n):
            a = (an[i] + an[i + 1]) / 2; k = key if i == n // 2 and n % 2 else 1.; r = w + d * k / 2 - .02; x, z = s - math.cos(a) * r, zc + math.sin(a) * r; es = e(x, z, out * sd); nn = unit(pos(x, z, out * sd + .1) - pos(x, z, out * sd)); rad = -math.cos(a) * es + math.sin(a) * UP; tan = math.sin(a) * es + math.cos(a) * UP
            K.add(g, unseen(block(pos(x, z, out * sd), ((an[1] - an[0]) * (w + d / 2) - gap, t * q.uniform(.9, 1.25) * (1.3 if k > 1 else 1), d * k), np.stack([tan, nn, rad], 1), np.asarray(col) * q.uniform(.88, 1.12), .025, .006, .5, i + seed), -nn), mat)
        if h['kind'] == 'arch' and jambs:
            m = max(1, int(round((zc - h['z0']) / jambs))); hz = (zc - h['z0']) / m
            for i in range(m):
                for q_ in (-1, 1): x = s + q_ * (w + d * (.5 if i % 2 else .62) - .02); z = h['z0'] + (i + .5) * hz; es = e(x, z, out * sd); nn = unit(pos(x, z, out * sd + .1) - pos(x, z, out * sd)); K.add(g, unseen(block(pos(x, z, out * sd), (d * (1. if i % 2 else 1.24), t * q.uniform(.9, 1.2), hz - gap), np.stack([es, nn, UP], 1), np.asarray(col) * q.uniform(.88, 1.12), .025, .006, .5, i * 3 + seed), -nn), mat)
def moulding(g, P_, prof, col=SAND, mat='stone', closed=False, up=UP, uv=.6):
    """a cornice: a profile [(out, up)] dragged along a line. the line's right-hand side is out"""
    P_ = np.asarray(P_, float); T = np.gradient(P_, axis=0) if not closed else np.roll(P_, -1, 0) - np.roll(P_, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; N = np.cross(T, up); N /= np.linalg.norm(N, axis=1)[:, None]; m, n = len(prof), len(P_); V = np.array([[P_[i] + N[i] * o + np.asarray(up) * z for o, z in prof] for i in range(n)]).reshape(-1, 3); F, U = [], []; ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([P_, P_[:1]]), axis=0), axis=1))]) * uv; pr = np.concatenate([[0], np.cumsum([math.dist(prof[j], prof[j + 1]) for j in range(m - 1)])]) * uv
    for i in range(n if closed else n - 1):
        k = (i + 1) % n
        for j in range(m - 1): F.append((i * m + j, k * m + j, k * m + j + 1, i * m + j + 1)); U.append([(ln[i], pr[j]), (ln[i + 1], pr[j]), (ln[i + 1], pr[j + 1]), (ln[i], pr[j + 1])])
    K.add(g, (V, np.array(F), np.array(U), np.tile(np.asarray(col, float), (len(V), 1)) * (1 + .08 * n3(V, .8, 4))[:, None]), mat)
def column(g, x, y, z0, h, r=.16, col=SAND, mat='stone', seg=12, solid=True, id='column', broke=False, flute=.05):
    """base, a shaft with a swelling in it, and a capital like a folded napkin"""
    p = [(r * 1.55, 0), (r * 1.55, .09), (r * 1.25, .12), (r * 1.38, .18), (r * 1.08, .22), (r, .30), (r * 1.03, h * .4), (r * .88, h - .34)] + ([] if broke else [(r * 1.06, h - .32), (r * .92, h - .28), (r * 1.25, h - .16), (r * 1.7, h - .08), (r * 1.7, h)])
    K.add(g, lathe((x, y, z0), p, np.asarray(col) * rnd.uniform(.94, 1.06), seg, (.9, .6), rfun=lambda a, t: 1 + flute * np.cos(a * seg / 2) * (.18 < t < .74)), mat, True); solid and K.cyl(x, y, r * 1.5, z0 - .5, z0 + h, 'stone', id=id)
def spiral(g, c, right, up, R, turns=2.6, r=.05, col=SAND, mat='stone', a0=0., hand=1, n=46, seg=5, out=.0, grow=.75):
    """a carved curl. they are on everything here; somebody was thinking of the sea"""
    e, u = unit(right), unit(up); nn = np.cross(e, u); P_ = [np.asarray(c, float) + (e * math.cos(a0 + hand * t * turns * TAU) + u * math.sin(a0 + hand * t * turns * TAU)) * R * (1 - t) ** grow + nn * (out + .02 * t) for t in np.linspace(0, .97, n)]; K.add(g, tube(P_, [r * (1 - .62 * t) for t in np.linspace(0, 1, n)], seg, col, (1.2, .8)), mat, True)

def balus(g, a, b, z=LZ, gap=(), n=None, col=SAND, solid=True):
    """a balustrade, less whatever has gone over the edge. gap: stretches (from, to) in metres"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; ang = math.atan2(d[1], d[0]); m = n or int(L / .30); solid and K.box(*((a + b) / 2), L / 2, .13, ang, z - 2, z + 1.1, 'stone', id='balustrade', nocam=1); q = np.random.default_rng(int(abs(a[0] * 7 + b[1] * 3)) + 1)
    for i in range(m):
        s = (i + .5) * L / m; p = a + d * s
        if any(u < s < v for u, v in gap): continue
        K.add(g, lathe((*p, z), [(.07, 0), (.055, .05), (.085, .20), (.045, .42), (.035, .54), (.06, .66), (.06, .70)], col * q.uniform(.94, 1.08), 7), 'stone', True)
    s = 0.; cuts = sorted([v for r in gap for v in r]); segs = list(zip([0] + cuts[1::2], cuts[0::2] + [L]))
    for u, v in segs:
        if v - u > .3: K.add(g, plank((*(a + d * u), z + .78), (*(a + d * v), z + .78), .30, .16, UP, col * 1.04, uv=(.5, .5)), 'slabs')
    for s in (0, L): p = a + d * s; K.add(g, block((*p, z + .48), (.36, .36, .98), rotm(0, 0, ang), col, .03, .01, .5, int(s) + 2), 'slabs'); K.add(g, ball((*p, z + 1.10), .15, col * 1.08, 10, 7), 'stone', True)

# ------------------------------------------------------------------ cotton, pearls, candles
def tack(g, pts, dash=.105, gap=.075, r=.0075, col=COTTON, jit=.10, seed=0, closed=False):
    """a line of white tacking stitches: this is where something is going to go"""
    P_ = np.asarray(pts, float); P_ = np.vstack([P_, P_[:1]]) if closed else P_; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]); q = np.random.default_rng(abs(int(seed)) + 11); x = q.uniform(0, gap); at_ = lambda t: np.array([np.interp(t, s, P_[:, a]) for a in range(3)]); V, F, U = [], [], []; k = 0; K.group(g, light='none', shadow=False)
    while x < s[-1] - dash * .3:
        L_ = dash * q.uniform(1 - jit * 2, 1 + jit * 2); a, b = at_(x), at_(min(x + L_, s[-1])); d = b - a; m = np.linalg.norm(d)
        if m > 1e-4:
            d /= m; u = np.cross(d, UP if abs(d[2]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); w = np.cross(d, u); V += [p + (u * math.cos(t) + w * math.sin(t)) * r * k_ for p, k_ in ((a, .7), (b, .7)) for t in (0, TAU / 3, 2 * TAU / 3)]; F += [(k + j, k + (j + 1) % 3, k + 3 + (j + 1) % 3, k + 3 + j) for j in range(3)]; U += [[(0, 0), (.1, 0), (.1, .1), (0, .1)]] * 3; k += 6
        x += L_ + gap * q.uniform(.8, 1.2)
    if F: K.add(g, (np.array(V), np.array(F), np.array(U, float), np.tile(np.asarray(col, float), (len(V), 1))), 'canvas')
def bead(c, r, col=PEARL, seg=4, seed=0):
    """a pearl. lit from the top left, whatever the light is doing"""
    z = np.array([-1, -.5, .5, 1.]); R = np.sqrt(np.maximum(0, 1 - z * z)); V = np.array([(R[i] * math.cos(TAU * (j + i * .5) / seg), R[i] * math.sin(TAU * (j + i * .5) / seg), z[i]) for i in range(4) for j in range(seg)]); F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(3) for j in range(seg)]; C_ = np.asarray(col) * (.62 + .30 * (V[:, 2] + 1) + .10 * V[:, 0])[:, None]; F = np.array(F); return V * r + np.asarray(c, float), F, np.zeros((len(F), 4, 2)), C_
def pearls(g, a, b, sag=.5, r=.024, step=.066, col=PEARL, seg=4):
    """a string of them, let go of in the middle"""
    a, b = np.asarray(a, float), np.asarray(b, float); n = max(3, int(np.linalg.norm(b - a) * (1 + 2.2 * (sag / max(np.linalg.norm(b - a), .1)) ** 2) / step)); K.add(g, merge([bead(a + (b - a) * t - UP * sag * 4 * t * (1 - t), r * (1.25 if i % 7 == 3 else 1.), col, seg) for i, t in enumerate(np.linspace(0, 1, n))]), 'clay', True)
def drops(g, p, L, r=.022, step=.062, col=PEARL):
    n = max(2, int(L / step)); K.add(g, merge([bead(np.asarray(p, float) - UP * (i * step), r * (1 if i < n - 1 else 1.7), col) for i in range(n)]), 'clay', True)
def flame(p, s=1., g='g_flame', col=(1.55, 1.10, .62)): K.group(g, light='none'); K.add(g, lathe(p, [(.004 * s, 0), (.013 * s, .012 * s), (.015 * s, .026 * s), (.007 * s, .052 * s), (.001 * s, .078 * s)], np.asarray(col), 6), 'lamp', True)
def candle(g, p, h=.16, r=.016, fl='g_flame', col=PAPER * 1.15, s=1.):
    p = np.asarray(p, float); K.add(g, lathe(p, [(r * 1.5, 0), (r * 1.15, .012), (r, .02), (r * .96, h * .9), (r * 1.1, h), (0, h - .004)], col, 7), 'clay', True); fl and flame(p + UP * (h + .006), s, fl)
def hoop(g, c, R, n, col=BRASS, r=.022, h=.17, fl='g_flame', cups=True):
    """a brass hoop of candles"""
    c = np.asarray(c, float); K.add(g, tube([c + (R * math.cos(a), R * math.sin(a), 0) for a in np.linspace(0, TAU, 37)], [r] * 37, 6, col, capA=False, capB=False), 'metal', True)
    for i in range(n): a = TAU * (i + .5) / n; p = c + (R * math.cos(a), R * math.sin(a), 0); cups and K.add(g, lathe(p, [(.012, .01), (.02, .035), (.045, .05), (.048, .06), (.018, .058)], col, 8), 'metal', True); candle(g, p + UP * .055, h * rnd.uniform(.55, 1.1), .017, fl, s=1.5)

# ------------------------------------------------------------------ what floats
def streak(c, d, L, w=.02, col=ROSY, g='g_streak'):
    """a scratch of light on the dark, thin at both ends"""
    c, d = np.asarray(c, float), unit(d); K.group(g, light='none', shadow=False); u = unit(np.cross(d, (.3, .2, 1.))); v = np.cross(d, u)
    for e in (u, v): q = [c - d * L / 2, c - e * w, c + d * L / 2, c + e * w]; [K.add(g, quad(p_, col), 'lamp') for p_ in (q, q[::-1])]
def adrift(g, c, s=1., seed=0, kind=None, mat='slabs', col=SAND):
    """a piece of palace that hasn't arrived, or has already left"""
    q = np.random.default_rng(abs(int(seed)) + 31); c = np.asarray(c, float); R_ = rotm(q.normal(0, .5), q.normal(0, .5), q.uniform(0, TAU)); kind = kind or ['block', 'arch', 'shaft', 'steps', 'curl', 'block', 'arch'][q.integers(7)]; at_ = lambda p: c + R_ @ (np.asarray(p, float) * s); co = np.asarray(col) * q.uniform(.85, 1.1)
    if kind == 'block':
        K.add(g, block(c, np.array([1.1, .7, .6]) * s * q.uniform(.7, 1.2, 3), R_, co, .07 * s, .10 * s, .5, seed), mat); K.add(g, block(at_((.55, .1, .55)), np.array([.42, .36, .30]) * s, R_ @ rotm(.4, .2, .5), co * 1.05, .05 * s, .06 * s, .5, seed + 1), mat)
    elif kind == 'arch':
        n = int(q.integers(4, 7)); r = 1.1
        for i in range(n): a = .35 + i * .36; K.add(g, block(at_((math.cos(a) * r, 0, math.sin(a) * r - .8)), np.array([.39, .42, .46]) * s, R_ @ np.stack([(-math.sin(a), 0, math.cos(a)), (0, 1, 0), (-math.cos(a), 0, -math.sin(a))], 1), co * q.uniform(.9, 1.1), .04 * s, .03 * s, .5, seed + i), mat)
        spiral(g, at_((math.cos(.35) * r, -.22, math.sin(.35) * r - 1.15)), R_[:, 0], R_[:, 2], .30 * s, 2., .045 * s, co * 1.1, n=30)
    elif kind == 'shaft': K.add(g, lathe(c, [(.30 * s, -.9 * s), (.27 * s, -.86 * s), (.25 * s, .5 * s), (.20 * s, .72 * s), (.08 * s, .8 * s)], co, 12, (.9, .6), capA=True, rot=R_, rfun=lambda a, t: 1 + .06 * np.cos(a * 6)), 'stone', True)
    elif kind == 'steps': [K.add(g, block(at_((0, i * .30, i * .19)), np.array([1.2, .34, .22]) * s, R_, co * q.uniform(.92, 1.08), .03 * s, .02 * s, .5, seed + i), mat) for i in range(4)]
    elif kind == 'curl': K.add(g, block(c, np.array([1.3, .34, 1.3]) * s, R_, co, .07 * s, .05 * s, .5, seed), mat); spiral(g, at_((0, -.18, 0)), R_[:, 0], R_[:, 2], .50 * s, 2.6, .06 * s, co * 1.12, n=40)
def branch(g, p, d, L=1.2, r=.03, seed=0, depth=4, col=hexc('#d9c4a8') * 1.2, tips='g_flame', dots=1.):
    """a bare branch with something bright caught in it"""
    q = np.random.default_rng(abs(int(seed)) + 3)
    def go(p, d, L, r, k):
        e = [p]; dd = np.asarray(d, float)
        for _ in range(3): dd = unit(dd + q.normal(0, .18, 3) + UP * .05); e.append(e[-1] + dd * L / 3)
        K.add(g, tube(e, np.linspace(r, r * .55, 4), 5 if k > 1 else 3, np.asarray(col) * q.uniform(.85, 1.1), (3, 1), capA=False, capB=k == 0), 'bark', True)
        if q.random() < .8 * dots: K.group(tips, light='none'); [K.add(tips, bead(e[-1] + q.normal(0, .05, 3), .011 * q.uniform(.7, 1.5), PALE * 1.3, 4), 'lamp', True) for _ in range(2)]
        if k: [go(e[-1 - (j % 2)], unit(dd + q.normal(0, .62, 3)), L * q.uniform(.62, .8), r * .58, k - 1) for j in range(2 if k < 3 else 3)]
    go(np.asarray(p, float), d, L, r, depth)
def glowpane(c, right, w, h, col=PALE, k=1., g='g_glow', soft=True, arch=True):
    """light with nothing behind it. c: the middle of its foot"""
    K.group(g, light='none', shadow=False); c, e = np.asarray(c, float), unit(right); nn = np.cross(e, UP); K.add(g, facing(sheet(lambda u, v: c + e * (u - .5) * w * (1 if not arch or v < .62 else math.sqrt(max(.0, 1 - ((v - .62) / .38) ** 2))) + UP * v * h, 7, 9, lambda u, v: np.asarray(col, float) * k * ((1.12 - .75 * abs(u - .5) * 1.3 - .55 * v ** 1.5) if soft else 1.)), nn), 'lamp')
def onto(part, E, k): v, f, u, c = part; return E + (np.asarray(v) - E) * k, f, u, c           # the same thing further off, exactly as big to somebody standing at E
