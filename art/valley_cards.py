"""What grows in the Valley of Bells: lavender, fern, and the bell-vine, which hangs. Uses the workshop in textures.py."""
import sys; ONLY = sys.argv[1:]; sys.argv = [sys.argv[0], '-']
from textures import *
def mine(n): return not ONLY or n in ONLY
class Strips:
    """blades, stalks and blobs, all in one heap"""
    def __init__(s, seed): s.V, s.F, s.C, s.k, s.r = [], [], [], 0, np.random.default_rng(seed)
    def strip(s, pts, w0, w1, c0, c1, z=0., bulge=0.):
        n = len(pts)
        for j, p in enumerate(pts):
            t = j / (n - 1); d = np.subtract(pts[min(j + 1, n - 1)], pts[max(j - 1, 0)]); d = d / (np.hypot(*d) + 1e-9); w = (w0 + (w1 - w0) * t) + bulge * math.sin(math.pi * t); s.V.extend([(p[0] - d[1] * w, p[1] + d[0] * w, z), (p[0] + d[1] * w, p[1] - d[0] * w, z + .006)]); s.C.extend([mix(c0, c1, t)] * 2)
            if j: s.F.append((s.k + 2 * j - 2, s.k + 2 * j - 1, s.k + 2 * j + 1, s.k + 2 * j))
        s.k += 2 * n
    def blob(s, x, y, z, r, c, n=7, sq=1., rot=0.):
        s.V.append((x, y, z + r * .6)); s.C.append(c * 1.25); ca, sa = math.cos(rot), math.sin(rot)
        for j in range(n): a = TAU * j / n; u, v = math.cos(a) * r, math.sin(a) * r * sq; s.V.append((x + u * ca - v * sa, y + u * sa + v * ca, z)); s.C.append(c * (.62 + .3 * (j % 2)))
        s.F.extend([(s.k, s.k + 1 + j, s.k + 1 + (j + 1) % n, s.k + 1 + (j + 1) % n) for j in range(n)]); s.k += n + 1
    def bell(s, x, y, z, h, c, lean=0.):          # hangs toward +y, because the whole picture is going to be turned over
        q = [(0, .10), (.12, .34), (.45, .46), (.80, .52), (1.0, .74)]; ca, sa = math.cos(lean), math.sin(lean); R = lambda u, v: (x + u * ca + v * sa, y - u * sa + v * ca)
        for j, (t, w) in enumerate(q): a, b = R(-w * h * .5, t * h), R(w * h * .5, t * h); s.V.extend([(*a, z), (*R(0, t * h), z + .02), (*b, z)]); s.C.extend([c * (.62 + .3 * t), c * (1.05 + .2 * t), c * (.75 + .3 * t)])
        for j in range(len(q) - 1): i = s.k + j * 3; s.F.extend([(i, i + 1, i + 4, i + 3), (i + 1, i + 2, i + 5, i + 4)])
        s.k += 15; m = R(0, h * 1.10); s.blob(m[0], m[1], z + .015, h * .09, hexc('#f0c46a'), 6)
    def put(s, m): mesh_obj('g', s.V, s.F, s.C, mat=m)
if mine('c_lav'):          # taller than sense, and it whispers
    def b(m):
        S_ = Strips(61); r = S_.r; H_ = L('#a487d6', '#c3a3e6', '#8d6cc0', '#d9b6e4', '#b884c4', '#caa0dc'); G_ = L('#8f8258', '#a5925c', '#7c7560', '#b39a68')
        for i in range(46): x = .5 + r.normal(0, .15); H = r.uniform(.22, .52); be = (x - .5) * 1.0 + r.normal(0, .14); S_.strip([(x + be * t * t * H, H * t) for t in np.linspace(0, 1, 6)], .0075, .0015, G_[r.integers(4)] * .55, G_[r.integers(4)] * 1.0, r.uniform(-.06, -.01))
        for i in range(27):
            x = .5 + r.normal(0, .125); H = r.uniform(.58, .97) * (1 - abs(x - .5) * .5); be = (x - .5) * .62 + r.normal(0, .075); z = r.uniform(-.04, .05); f = lambda t: (x + be * t * t, H * t); g = G_[r.integers(4)]; S_.strip([f(t) for t in np.linspace(0, 1, 8)], .0042, .0026, g * .55, g * 1.05, z); c = np.asarray(H_[r.integers(6)]) * r.uniform(.85, 1.2); lo = r.uniform(.56, .70)
            for t in np.linspace(lo, 1.0, int(9 + (1 - lo) * 16)):
                u = (t - lo) / (1 - lo); w = .017 * (.55 + .8 * math.sin(math.pi * min(1, u * .82 + .16)))
                for sd in (-1, 1): p = f(t); S_.blob(p[0] + sd * w * .8, p[1] + r.normal(0, .003), z + .02 + r.uniform(0, .01), w * r.uniform(.72, 1.0), c * (.72 + .5 * u) * r.uniform(.85, 1.15), 6, 1.35, sd * -.5)
            p = f(1.0); S_.blob(p[0], p[1] + .008, z + .035, .010, c * 1.3, 6, 1.6)
        S_.put(m)
    card('c_lav', b)
if mine('c_fern'):         # bronze going to gold where the light gets at it
    def b(m):
        S_ = Strips(62); r = S_.r; P_ = L('#8f8a42', '#a99a4a', '#6f7a3e', '#c2a552', '#987a3c')
        for i, a in enumerate(np.linspace(-1.12, 1.12, 11)):
            a += r.normal(0, .07); L0 = r.uniform(.62, .92) * (1 - .16 * abs(a)); z = r.uniform(-.05, .05); c = np.asarray(P_[r.integers(5)]) * r.uniform(.85, 1.15); dr = math.copysign(r.uniform(.25, .55), a) if abs(a) > .1 else r.normal(0, .3); pts = []; x, y, q = .5 + r.normal(0, .02), .0, a * .62
            for t in np.linspace(0, 1, 17): pts.append((x, y)); x += math.sin(q) * L0 / 16; y += math.cos(q) * L0 / 16; q += dr * (.03 + .13 * t)
            S_.strip(pts, .0055, .0015, c * .45, c * .9, z)
            for j in range(2, 16):
                t = j / 16; p, d = np.array(pts[j]), np.subtract(pts[min(16, j + 1)], pts[j - 1]); d = d / np.hypot(*d); w = .125 * math.sin(math.pi * (t * .86 + .10)) ** .8 * L0 * 1.15
                for sd in (-1, 1): e = np.array([d[1], -d[0]]) * sd; S_.strip([tuple(p + e * w * u + d * w * (.42 * u + .10 * u * u)) for u in np.linspace(0, 1, 5)], .0085, .0012, c * (.50 + .40 * t), c * (.95 + .35 * t), z + .012 + .004 * (j % 2), .0045)
        S_.put(m)
    card('c_fern', b)
if mine('c_vine'):         # drawn standing up; hung the other way
    def b(m):
        S_ = Strips(63); r = S_.r; B_ = L('#b79be0', '#d8b4e2', '#a07fce', '#e6c2d8', '#c69adf'); ST = hexc('#7a6038'); LF = L('#8f8a46', '#a8984e', '#767a40')
        for i in range(9):
            x = .5 + (i - 4) * .086 + r.normal(0, .02); H = r.uniform(.55, .97) * (1 - abs(i - 4) * .055); ph = r.uniform(0, 6); z = r.uniform(-.04, .04); f = lambda t: (x + .018 * math.sin(t * 9 + ph) + (x - .5) * .10 * t, H * t); S_.strip([f(t) for t in np.linspace(0, 1, 14)], .0050, .0016, ST * .6, ST * 1.2, z); c = np.asarray(B_[r.integers(5)]) * r.uniform(.9, 1.15)
            for t in np.arange(.10, .99, .048):
                p = f(t); sd = -1 if int(t * 20.8) % 2 else 1
                if t < .42 and r.random() < .75: a = sd * r.uniform(.8, 1.3); lf = np.asarray(LF[r.integers(3)]); S_.strip([(p[0] + math.sin(a) * u * .062, p[1] + math.cos(a) * u * .062 + .012 * u * u) for u in np.linspace(0, 1, 5)], .003, .001, lf * .7, lf * 1.15, z + .01, .012)
                if t > .20: h = .058 * (1.18 - .55 * t) * r.uniform(.85, 1.15); S_.bell(p[0] + sd * h * .42, p[1] + .004, z + .02 + r.uniform(0, .015), h, c * r.uniform(.85, 1.12), sd * r.uniform(.15, .45))
        S_.put(m)
    card('c_vine', b)
if mine('bole'):           # the skin of something four hundred years old: long folds, soft with moss. painted by vertex colour
    q = spectral(S, 1.9, 2, 40, 71, aniso=(1, 3)); w = (spectral(S, 2.2, 1, 12, 72) - .5) * .16; ix = (np.arange(S)[None] + (w * S)).astype(int) % S; warp = lambda a: a[np.arange(S)[:, None], ix]
    fold = np.clip(np.abs(warp(spectral(S, 1.7, 2, 26, 73, aniso=(1, 7))) - .5) * 4.2, 0, 1) ** .8; fine = warp(spectral(S, 1.3, 8, 160, 74, aniso=(1, 9))); h = fold * .72 + (fine - .5) * .34 + (q - .5) * .30
    v = .40 + .30 * fold + .34 * (fine - .5) + .22 * (q - .5); col = np.stack([v * 1.0, v * .90, v * .78], -1); col = mix(col, hexc('#a39c62') * (.62 + .8 * fine)[..., None], np.clip((spectral(S, 2.3, 1, 22, 75) - .57) * 5, 0, 1)[..., None] * .55)
    height_render('bole', h, col, .045, kuw=5)
