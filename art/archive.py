"""THE ARCHIVE. A round room that goes up more than it does outside. Every wall of it is drawers, and the stairs are the alphabet: twenty-six of them, A to Z, that come out when they are wanted.
Plan: angles in degrees, going round from the front door (0, in the east) the way the stairs climb. r is from the middle. Drawers that move are built pulled out; the game shuts them."""
from place import *
import keepsakes as kp_
P.name = 'archive'; R, H = 7.0, 15.; P.x, P.y = (-8, 8.6), (-8, 8); P.path = None; P.fill = None; P.env = None; P.least = (.085, .060, .044); P.lit = [.80, .60, .42]; P.own = ['signs']; P.res = 1280; P.gs = 160; P.bounce = 4; P.lampk = 1
P.tosun = sunfrom(262, 80); P.sun = ((1, .62, .44), 7.5, .05)
DEG = math.radians; WALL, RIB, TRIM, PAPER = hexc('#a06a42'), hexc('#74412c') * 1.12, hexc('#54301f') * 1.1, hexc('#ecd9b0'); GREEN = hexc('#4f8a68'); BR = BRASS * .92
pol = lambda a, r, z=0.: np.array([math.cos(DEG(a)) * r, math.sin(DEG(a)) * r, z])
def fr(a): c, s = math.cos(DEG(a)), math.sin(DEG(a)); return np.array([-s, c, 0.]), np.array([-c, -s, 0.])          # on round the wall, and out into the room
A0, DA, RISE = 18., 10.4, .30; Zk = lambda k: RISE * (k + 1); Ak = lambda k: A0 + DA * k; TOP = 7.8; B0, B1 = 283.4, 361.; HOLE = (Ak(8), 2.70, 3.98, 4.5); MISC = (347., 7.90, 8.98, 4.9); CAB = 318.
# ==================================================================== lettering
G_, KO, MI, RE = 'goudy-bookletter-1911', 'kotta-one', 'milonga', 'reenie-beanie'; PA_, IN_ = '#ecd9b0', '#3a2a38'
AZ = ['APOLOGIES', 'BIRTHDAYS', 'CORNERS', 'DENTS', 'ECHOES', 'FEATHERS', 'GOODBYES (short)', 'HICCUPS', 'ITCHES', 'JOKES, no ends', 'KNEES', 'LETTERS, UNSENT', 'MONDAYS', 'NAPS', 'OWLS', 'PROMISES', 'QUIET', 'REASONS', 'SHADOWS', 'TUESDAYS', 'UNDERS', 'VOICES, inside', 'WHATSITS', 'X', 'YAWNS', 'ZIPS']
ODD = ['DUPLICATES', 'DUPLICATES', 'LIDS', 'HALVES', 'STRING', 'STRING, short', 'HOLES', 'NOT THIS ONE', 'NOR THIS', 'SMALL HOURS', 'CRUMBS', 'LEFT TURNS', 'FULL. Sorry', 'RAIN, indoor', 'ODD SOCKS', 'ENDS, loose', 'ELBOWS', 'EARLY', 'LATE', 'BUTTONS (1)']
signs.atlas('archive', [(f'L{chr(65 + i)}', 76, 76, '#2f4f3f', '#f0d48a', (chr(65 + i), G_, 58), dict(border=False, wear=.4)) for i in range(26)] + [(f'c{i}', 250, 54, PA_, IN_, (t, G_, 27 if len(t) > 13 else 31), dict(border=False, wear=.6)) for i, t in enumerate(AZ)] + [(f'o{i}', 196, 50, PA_, IN_, (t, RE, 36 if len(t) < 11 else 31), dict(border=False, wear=.7)) for i, t in enumerate(ODD)]
    + [('handed', 420, 76, '#7a3f34', '#f0d48a', ('HANDED IN', G_, 54)), ('pier', 300, 110, PA_, IN_, [('AT THE PIER.', G_, 34), ('ring if you like', RE, 38)], dict(wear=.4)), ('quiet', 300, 110, '#2f4f3f', '#f0d48a', [('QUIET, PLEASE.', G_, 32), ('things are being remembered', RE, 27)]), ('lift', 200, 76, '#2f4f3f', '#f0d48a', [('FILING', G_, 30), ('down', RE, 30)]), ('misc', 260, 50, PA_, IN_, ('MISCELLANEOUS', G_, 28), dict(border=False)), ('lost_', 180, 50, PA_, IN_, ('ENQUIRIES', G_, 29), dict(border=False))] + [(f'y{i}', 74, 46, PA_, IN_, (f'19{76 + i}', G_, 27), dict(border=False, wear=.5)) for i in range(12)], .985)
def ledger():
    """a page of the book everything is written down in. the last entry isn't in anybody's best handwriting"""
    W, Hh = 760, 1024; a = kp_.paper(W, Hh, '#eadbb6', 21); yy, xx = np.meshgrid(np.arange(Hh), np.arange(W), indexing='ij'); q = np.random.default_rng(8)
    for y in range(168, 980, 58): a *= (1 - .30 * np.clip(1.3 - np.abs(yy - y - 1.5 * np.sin(xx * .008 + y)), 0, 1))[..., None] * 1.
    for x, c in ((118, [1, .72, .66]), (124, [1, .72, .66])): a = mix(a, a * c, np.clip(1.4 - np.abs(xx - x), 0, 1)[..., None])
    T = lambda s, xy, f, size, col, op=.88, an=0.: kp_.draw_text(a, s, xy, f, size, col, op, an)
    a = T('HANDED IN', (390, 62), G_, 58, '#3a2a38'); a = T('1982, August', (390, 124), RE, 50, '#6a4a38', .8)
    for y, d, s in ((197, '27', 'one temper (hot). Mr. Spill. Collected it himself'), (255, '28', 'a place in a queue. Mrs. Ladle'), (313, '29', 'umbrella.  Not an umbrella. Bat.  Let out'), (371, '30', 'eleven left gloves. Will not say')): a = T(d, (72, y - 6), RE, 46, '#6a4a38', .85); a = T(s, (430, y - 6), RE, 44, '#6a4a38', .85)
    a = T('31', (72, 452), RE, 46, '#6a4a38', .85)
    def kid(a, s, x, y, size, col):                         # capitals, one at a time, pressing hard
        for ch in s:
            z = size * q.uniform(.90, 1.10); f = kp_.draw_text(a, ch, (x, y + q.normal(0, 4.5)), RE, int(z), col, .96, q.normal(0, 4.5)); a = f; x += size * {' ': .30, 'I': .27, ',': .24, 'W': .60, 'N': .47, 'O': .46}.get(ch, .41) * 1.02
        return a
    a = kid(a, 'ONE STREET,', 168, 470, 128, '#2b4a86'); a = kid(a, 'WITH PEOPLE', 160, 592, 128, '#2b4a86'); a = kid(a, 'IN IT', 176, 708, 128, '#2b4a86'); a = kid(a, 'NELL VALE', 420, 742, 82, '#a8402f'); a = kid(a, 'AGE 8', 520, 808, 82, '#a8402f')
    a = T('Last carried by: Number Nine.', (420, 886), RE, 46, '#3a2a38', .9); a = T('Put away: the sheds, Valley of Bells.', (420, 940), RE, 46, '#3a2a38', .9)
    b = np.ones((1024, 1024, 3)) * .82; b[:, :W] = a; m = np.clip((np.minimum(np.minimum(xx, W - xx), np.minimum(yy, Hh - yy)) + 9 * np.sin(xx * .05) * np.sin(yy * .043)) / 26., 0, 1)[..., None]; b[:, :W] = b[:, :W] * (mix(np.array([.80, .66, .50]), np.ones(3), m)); save_img(os.path.join(TEX, 'ledger.png'), np.clip(b, 0, 1))
ledger()
def rug():
    """one repeat of a round rug: borders along the top and bottom, a flower that is also a keyhole in the middle"""
    n = 512; Y, X = np.meshgrid(np.linspace(0, 1, n), np.linspace(-1, 1, n), indexing='ij'); q = spectral(n, 1.6, 4, 90, 31) - .5; X = X + q * .05; V_ = Y + q * .02; c = lambda h: srgb(hexc(h)); a = np.ones((n, n, 3)) * c('#8a3530'); e = np.minimum(V_, 1 - V_)
    def lay(m, col, s=.012): nonlocal a; k = np.clip(m / s, 0, 1)[..., None]; a = a * (1 - k) + c(col) * k
    x, y = X * 1.0, (V_ - .5) * 2 * 1.32; r_, th = np.hypot(x, y), np.arctan2(y, x); d = np.abs(x) + np.abs(y) * .82
    lay(.92 - d, '#2c5a4e'); lay(.86 - d, '#d9a850'); lay(.81 - d, '#8a3530'); lay(.46 + .10 * np.cos(th * 8) - r_, '#d9a850'); lay(.41 + .10 * np.cos(th * 8) - r_, '#c06a5a'); lay(.26 + .05 * np.cos(th * 4) - r_, '#ecd2a0'); lay(.085 - np.hypot(x, y - .05), '#3a2422'); lay(np.minimum(.045 + (.06 - y) * .16 - np.abs(x), np.minimum(y + .17, .06 - y)), '#3a2422')
    for s in (-1, 1): z = np.hypot(np.abs(X) - 1, y - s * .52); lay(.17 - z, '#d9a850'); lay(.125 - z, '#2c5a4e'); lay(.06 - z, '#c06a5a')
    lay(.155 - e, '#24483f'); lay(np.minimum(.155 - e, e - .135), '#d9a850'); lay(np.minimum(.040 - e, e - .022), '#d9a850'); zz = np.abs(((X * 3) % 1) - .5) * 2; lay(.018 - np.abs(e - .062 - .052 * zz), '#c06a5a'); lay(.022 - np.hypot((((X * 3) % 1) - .5) * .33, e - .100), '#ecd2a0'); lay(.012 - e, '#ecd2a0')
    w = .5 + .5 * np.sin(np.arange(n) * math.pi * .5)[:, None] * np.sin(np.arange(n) * math.pi * .5 + np.arange(n)[:, None] * math.pi)[:, :]; a = a * (.86 + .20 * w[..., None]) * (.86 + .28 * spectral(n, 2.0, 2, 200, 12)[..., None]); worn = np.clip((spectral(n, 2.2, 1, 40, 14) - .62) * 5, 0, .5)[..., None]; a = a * (1 - worn) + (a * .5 + c('#b08a64') * .5) * worn; save_img(os.path.join(TEX, 'rug.png'), np.clip(a, 0, 1))
rug()
# ==================================================================== joinery. t: along, n: towards whoever is reading
def bd(g, c, t, n, w, h, th, col, mat='wood', seed=None): K.add(g, plank(c - t * w / 2, c + t * w / 2, h, th, n, np.asarray(col, float), n=2, seed=seed), mat)
def bail(g, c, t, n, w=.20, col=BR, mat='wood'): K.add(g, tube([c - t * w / 2 + n * .01, c - t * w / 2 + n * .05 - UP * .01, c - t * w * .3 + n * .06 - UP * .045, c + t * w * .3 + n * .06 - UP * .045, c + t * w / 2 + n * .05 - UP * .01, c + t * w / 2 + n * .01], [.013] * 6, 5, col), mat, True)
def knob(g, c, n, r=.022, col=BR, mat='wood'): K.add(g, ball(c + n * .03, (r, r, r), col, 6, 4), mat, True)
def front(g, c, t, n, w, h, col, label=None, lw=.62, fine=True, seed=0):
    """one drawer front"""
    q = np.random.default_rng(seed + 5); col = np.asarray(col, float) * q.uniform(.84, 1.14) * [1, q.uniform(.94, 1.04), q.uniform(.90, 1.06)]; bd(g, c, t, n, w - .045, h - .045, .05, col)
    if fine: bd(g, c + n * .030, t, n, w - .17, h - .17, .030, col * 1.12)
    m = c + n * .048; up = h * (.15 if label else 0)
    if label: sign(g, label, m + UP * up, min(lw, w * .72), min(.17, h * .36), -t, UP, BR * .85, .014)
    elif fine: bd(g, m + UP * h * .16, t, n, min(.40, w * .4), .11, .010, PAPER * q.uniform(.7, 1), 'wood')
    bail(g, m - UP * h * .16, t, n) if fine else bd(g, c + n * .035 - UP * h * .12, t, n, .20, .05, .03, BR * .8)
def tray(g, c, t, n, w, h, L, zp, seed=0, full=True, tabs=7):
    """what is behind a front once it is out: sides, a bottom, and more paper than there is room for. c = middle of the front, zp = height of the papers"""
    q = np.random.default_rng(seed + 90); b = c[2] - h / 2; hs = zp - b + .015; IN = WALL * .72
    for s in (-1, 1): p = c + t * s * (w / 2 - .035); p = np.array([p[0], p[1], b + hs / 2]); K.add(g, plank(p, p - n * L, hs, .03, t * s, IN * 1.1, n=2), 'wood')
    p = np.array([c[0], c[1], b + .015]); K.add(g, plank(p, p - n * L, w - .05, .03, UP, IN, n=2), 'wood')
    if full:
        m = max(5, int(L / .055)); tint = [PAPER * k for k in (1., .92, 1.06, .84)] + [hexc('#d9b08a'), hexc('#c9c0a0')]; cs = [tint[q.integers(len(tint))] * q.uniform(.86, 1.08) for _ in range(m)]; zz = [q.uniform(-.012, .016) for _ in range(m)]
        def pap(u, v): i = min(m - 1, int(round(v * (m - 1)))); e = c - n * (.035 + (L - .05) * v) + t * (u - .5) * (w - .08); return np.array([e[0], e[1], zp + zz[i] + (.012 if i % 2 else -.012)])
        K.add(g, facing(sheet(pap, 3, m, lambda u, v: cs[min(m - 1, int(round(v * (m - 1))))], (w, L)), UP), 'wood')
        for i in range(tabs): v = (i + .6) / tabs; bd(g, np.array([*(c - n * (L * v))[:2], zp + .020]) + t * q.uniform(-.32, .32) * w, t, n, q.uniform(.10, .19), .075, .006, [ROSE, TEAL, BUT, PAPER, TERRA][q.integers(5)] * .95, 'wood', 3)
    else: K.group('g_dark', light='none')
# ==================================================================== what is where on the wall
hits = lambda a0, a1, z0, z1, b0, b1, y0, y1: a0 < b1 and a1 > b0 and z0 < y1 and z1 > y0
def taken(a0, a1, z0, z1):
    for off in (0, 360):
        x0, x1 = a0 + off, a1 + off
        for k in range(26):
            if hits(x0, x1, z0, z1, Ak(k) - 5.25, Ak(k) + 5.25, Zk(k) - .50, Zk(k) + 1.31): return True
        if hits(x0, x1, z0, z1, 360 - 7.6, 360 + 7.6, -1, 3.0) or hits(x0, x1, z0, z1, B0 - 1, B1 + 1, TOP - .27, TOP + .06) or hits(x0, x1, z0, z1, CAB - 8.4, CAB + 8.4, TOP - .2, TOP + 2.55) or hits(x0, x1, z0, z1, MISC[0] - 6, MISC[0] + 6, MISC[1] - .1, MISC[2] + .34): return True
    return False
COL = 24; W0 = 2 * R * math.sin(math.pi / COL); FID = {}; q0 = np.random.default_rng(1982); cells = []
for c in range(COL):
    a = 360 / COL * c; hi = B0 - 4 < a < B1 or a == 0
    for j in range(17):
        z = .05 + .9 * j + .45
        if hi and z > TOP - .3: z += .37                      # the balcony is a hand's breadth out from everything else, like the rest of the building
        if z > H - .3: continue
        if not taken(a - 7.4, a + 7.4, z - .43, z + .43): cells.append((a, z, W0 * .985, .9, j)); continue
        for sx in (-1, 1):
            for sz in (-1, 1):
                b, y = a + sx * 3.75, z + sz * .225
                if not taken(b - 3.6, b + 3.6, y - .21, y + .21): cells.append((b, y, W0 * .49, .45, j))
# the ones that can't keep still
big = [i for i, q in enumerate(cells) if q[2] > 1.2 and q[1] > 2.2 and not (B0 - 9 < q[0] and q[1] < TOP + 3)]; pick_ = [big[int(i)] for i in np.linspace(3, len(big) - 5, 12)]
sec = lambda a, z: f'st_w{int((a % 360) // 60)}{"abc"[min(2, int(z // 5.2))]}'
for i, (a, z, w, h, j) in enumerate(cells):
    t, n = fr(a); rr = R * math.cos(DEG(7.5)) - .02 if w > 1.2 else R * math.cos(DEG(3.75)) - .03; g = sec(a, z); fine = z < 9.2; sm = w < 1.2; lab = f'o{q0.integers(len(ODD))}' if z < 10.5 and q0.random() < .8 else None; col = WALL * (1 - .10 * (z / H))
    if i in pick_:
        f = pick_.index(i); L = .95; g = K.group(f'fd_{f}', pol(a, rr - L, z)); P.hide.add(g); front(g, pol(a, rr - L, z), t, n, w, h, col, f'o{(f * 7) % len(ODD)}', seed=i); tray(g, pol(a, rr - L, z), t, n, w - .10, h - .16, L, z + .10, i, tabs=5); FID[f'fd_{f}'] = dict(a=a, z=z, L=L); K.add('g_dark', facing(quad([pol(a, rr + .03, z) + t * x * w * .46 + UP * y * h * .45 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], INK * .28), n), 'lamp'); continue
    out = q0.uniform(.05, .26) if (z > 2.1 and q0.random() < .13) else 0.; front(g, pol(a, rr - out, z), t, n, w, h, col, lab, .52 if sm else .62, fine, i)
    if out: tray(g, pol(a, rr - out, z), t, n, w - .10, h - .16, out + .05, z + h * .18, i, tabs=1); q0.random() < .6 and K.add(g, plank(pol(a, rr - out * .5, z + h * .2) + t * q0.uniform(-.4, .3), pol(a, rr - out * .9 - .05, z + h * .5) + t * q0.uniform(-.2, .3), .22, .006, n, PAPER, n=3, bow=.03), 'canvas')
# the wood it is all let into
def backing():
    As = np.unique(np.round(np.concatenate([np.arange(0, 361, 5), [7.5, 352.5, HOLE[0] - HOLE[3], HOLE[0] + HOLE[3], MISC[0] - MISC[3], MISC[0] + MISC[3]]]), 3)); Zs = np.unique(np.round(np.concatenate([np.arange(0, H + .01, .75), [2.75, HOLE[1], HOLE[2], MISC[1], MISC[2]]]), 3)); r = R + .09
    for i in range(len(As) - 1):
        for j in range(len(Zs) - 1):
            a, z = (As[i] + As[i + 1]) / 2, (Zs[j] + Zs[j + 1]) / 2
            if (min(a, 360 - a) < 7.5 and z < 2.75) or (abs(a - HOLE[0]) < HOLE[3] and HOLE[1] < z < HOLE[2]) or (abs(a - MISC[0]) < MISC[3] and MISC[1] < z < MISC[2]): continue
            u0, u1 = As[i] * .12, As[i + 1] * .12; K.add(sec(a, z), facing(quad([pol(As[i], r, Zs[j]), pol(As[i + 1], r, Zs[j]), pol(As[i + 1], r, Zs[j + 1]), pol(As[i], r, Zs[j + 1])], TRIM * .8, ((Zs[j] * .8, u0), (Zs[j] * .8, u1), (Zs[j + 1] * .8, u1), (Zs[j + 1] * .8, u0))), pol(a, -1)), 'wood')
backing()
sk = lambda u, v: pol(7.3 + 345.4 * u, [6.84, 6.84, 6.86, 7.06][min(3, int(round(v * 3)))], [0, .075, .095, .095][min(3, int(round(v * 3)))]); SK = sheet_uv(sk, 97, 4, TRIM * 1.2, lambda u, v: (v * .12, u * 42)); f0 = SK[1][0]; q_ = [np.asarray(SK[0][i]) for i in f0[:3]]; m_ = np.mean(q_, 0); K.group('st_w0a'); K.add('st_w0a', SK if np.dot(np.cross(q_[1] - q_[0], q_[2] - q_[0]), [-m_[0], -m_[1], 0]) > 0 else flip(SK), 'wood')
for i in range(COL):                                       # posts, all the way up to where nobody can see
    a = 360 / COL * (i + .5)
    for z0, z1 in ((0, 5), (5, 10), (10, H)):
        ks = [k for k in range(26) if abs(Ak(k) - a) < 5.4]; lo, hi_ = (min(Zk(k) for k in ks) - .5, max(Zk(k) for k in ks) + 1.3) if ks else (99, -99)
        for s0, s1 in ((z0, min(z1, lo)), (max(z0, hi_), z1)) if ks else ((z0, z1),):
            if s1 - s0 > .1: t, n = fr(a); K.add(sec(a, (z0 + z1) / 2), plank(pol(a, R - .02, s0), pol(a, R - .02, s1), .13, .09, n, TRIM * 1.15, n=2), 'wood')
# ==================================================================== the alphabet
STEPR, LK = 5.72, 1.25; steps = []
for k in range(26):
    a, z = Ak(k), Zk(k); t, n = fr(a); g = K.group(f'ab_{k}', pol(a, STEPR, z)); P.hide.add(g); c = pol(a, STEPR, z - .12); bd(g, c, t, n, 1.05, .56, .055, RIB * 1.05, seed=k); bd(g, c + n * .035, t, n, .88, .38, .03, RIB * 1.25, seed=k + 40); sign(g, f'L{chr(65 + k)}', c + n * .055 + UP * .035, .235, .235, -t, UP, BR, .014); bail(g, c + n * .05 - UP * .135, t, n, .24); tray(g, c, t, n, 1.03, .54, LK, z, k)
    K.box(*pol(a, STEPR + LK / 2)[:2], .665, LK / 2 + .02, DEG(a + 90), z - .42, z, 'paper', id=f'ab_{k}'); steps.append([round(a, 2), round(z, 3)])
    if k > 1: K.box(*pol(a, STEPR - .02)[:2], .60, .03, DEG(a + 90), z - .1, z + .95, 'wood', id=f'gd_{k}', nocam=1)
    K.add('g_dark', facing(quad([pol(a, R - .03, z - .12) + t * x * .53 + UP * y * .285 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], INK * .28), n), 'lamp')
    # its frame, some card drawers that are nobody's business, and the drawer of things that begin with it
    s = f'st_r{k // 5}'
    for y, hh in ((z - .455, .09), (z + .205, .09), (z + .700, .05), (z + 1.255, .10)): bd(s, pol(a, R - .055, y), t, n, 1.30, hh, .10, TRIM * 1.25, seed=k)
    e = Ak(k) + DA / 2; te, ne = fr(e); K.add(s, plank(pol(e, R - .045, z - .50), pol(e, R - .045, z + 1.60), .17, .10, ne, TRIM * 1.15, n=2), 'wood'); k == 0 and K.add(s, plank(pol(a - DA / 2, R - .045, 0), pol(a - DA / 2, R - .045, z + 1.30), .17, .10, fr(a - DA / 2)[1], TRIM * 1.15, n=2), 'wood')
    s2 = K.group('plug', pol(a, R, z)) if k == 8 else s
    for x in (-.36, 0, .36): c = pol(a, R - .05, z + .452) + t * x; bd(s2, c, t, n, .335, .40, .05, RIB * q0.uniform(.95, 1.35)); bd(s2, c + n * .028 + UP * .06, t, n, .17, .09, .008, PAPER * q0.uniform(.75, 1)); knob(s2, c - UP * .07, n, .020)
    front(s2, pol(a, R - .06, z + .975), t, n, 1.10, .50, RIB * 1.35, f'c{k}', .74, True, k)
    if k == 8: K.add('plug', facing(quad([pol(a, R + .04, y) + t * x for x, y in ((-.6, HOLE[1] - .05), (.6, HOLE[1] - .05), (.6, HOLE[2] + .05), (-.6, HOLE[2] + .05))], TRIM * .7), n), 'wood')
# one spare drawer, for looking in: it is put wherever she is looking
ka = Ak(12); t, n = fr(ka); zt = Zk(12) + .975; TR = pol(ka, R - .48, zt); g = K.group('look', TR); P.hide.add(g); front(g, TR, t, n, 1.10, .50, RIB * 1.35, None, .74, True, 12); tray(g, TR, t, n, 1.05, .42, .48, zt + .06, 5, full=False); g = K.group('look_l', TR + n * .048 + UP * .075, parent='look'); P.hide.add(g); sign(g, 'c0', TR + n * .048 + UP * .075, .74, .17, -t, UP, BR * .85, .014)
K.group('look_b', TR, light='none'); P.dark.add('look_b'); K.add('look_b', facing(quad([TR - n * .352 + t * x * .53 + UP * (.118 + y * .118) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], INK * .42), n), 'lamp')
def inside_(name): g = K.group(name, TR, parent='look'); P.hide.add(g); return g
Z_ = lambda x, y, z=0.: TR + t * x - n * (.06 + y) + UP * (-.17 + z)                 # inside the drawer: across, away from her, up
g = inside_('in_papers'); tray(g, TR + UP * .001, t, n, 1.02, .40, .46, zt + .055, 77, tabs=5)
g = inside_('in_letters'); [bd(g, Z_(.02 * (i % 2), .20, .025 + .032 * i), t, UP, .40, .27, .024, PAPER * (.86 + .04 * i), seed=i) for i in range(7)]; K.add(g, tube([Z_(-.22, .20, .0), Z_(-.215, .20, .25), Z_(.215, .20, .25), Z_(.23, .20, 0)], [.007] * 4, 5, ROSE), 'canvas'); K.add(g, tube([Z_(.0, .05, .0), Z_(.0, .06, .25), Z_(.0, .335, .25), Z_(.0, .345, 0)], [.007] * 4, 5, ROSE), 'canvas'); [K.add(g, tube([Z_(0, .20, .255), Z_(s * .06, .18, .285), Z_(s * .10, .20, .265), Z_(s * .05, .22, .258), Z_(0, .20, .255)], [.006] * 5, 5, ROSE * 1.1), 'canvas') for s in (-1, 1)]
g = inside_('in_tuesday'); K.group(g); drop(g, shift(W['kettle'](np.random.default_rng(3), C['teal']), Z_(-.22, .22, 0), rotm(0, 0, DEG(ka + 60)), .9)); drop(g, shift(W['radio'](np.random.default_rng(5), C['red']), Z_(.20, .24, 0), rotm(0, 0, DEG(ka - 100)), .85)); drop(g, shift(W['cup'](np.random.default_rng(4), C['cream']), Z_(.02, .10, 0), rotm(0, 0, 1), 1.1)); gl = K.group('in_glow', TR, light='none', parent='look'); P.dark.add('in_glow'); K.add('in_glow', facing(sheet(lambda u, v: Z_(-.5 + u, .02 + .40 * v, .006), 7, 5, lambda u, v: np.array([1.7, 1.02, .42]) * (1.1 - 1.1 * abs(u - .5))), UP), 'lamp')
g = inside_('in_owls'); OW = hexc('#a8845c')
for i, (x, y, s) in enumerate(((-.26, .24, 1.), (.02, .20, 1.15), (.28, .26, .92))):
    c = Z_(x, y, 0); K.add(g, lathe(c, [(.050 * s, 0), (.088 * s, .06 * s), (.092 * s, .13 * s), (.080 * s, .19 * s), (.074 * s, .235 * s), (.045 * s, .27 * s), (.004, .28 * s)], [OW * (.85 + .1 * j) * [1, 1 - .04 * i, 1 - .1 * i] for j in range(7)], 12), 'felt', True); [K.add(g, tube([c + UP * .255 * s + t * u * .05 * s, c + UP * .315 * s + t * u * .068 * s], [.018 * s, .003], 5, OW * .8), 'felt', True) for u in (-1, 1)]; [K.add(g, ball(c + UP * .205 * s + n * .070 * s + t * u * .036 * s, .030 * s, lambda p: INK * .4 if p @ n > .80 else hexc('#f3c35a') * 1.2, 12, 8), 'clay', True) for u in (-1, 1)]; K.add(g, tube([c + UP * .185 * s + n * .085 * s, c + UP * .155 * s + n * .098 * s], [.013 * s, .002], 5, hexc('#d99a4a')), 'clay', True)
# ==================================================================== the balcony, and the tall cabinet
def ring_(g, a0, a1, r0, r1, z, col, mat='boards', na=None, nr=5, uv=(.8, .8), up=True, fn=None):
    na = na or max(3, int((a1 - a0) / 4) + 1); f = fn or (lambda u, v: np.asarray(col, float) * (1 + .10 * math.sin(u * 97 + v * 31))); K.add(g, facing(sheet_uv(lambda u, v: pol(a0 + (a1 - a0) * u, r0 + (r1 - r0) * v, z), na, nr, f, lambda u, v: ((r0 + (r1 - r0) * v) * uv[0], DEG(a0 + (a1 - a0) * u) * (r0 + r1) / 2 * uv[1])), UP if up else -UP), mat)
g = 'st_balc'; r0 = 4.95; ring_(g, B0, B1, r0, R + .1, TOP, hexc('#a8744a')); ring_(g, B0, B1, r0, R + .1, TOP - .14, hexc('#7a5236'), up=False); nb = 9
K.add(g, facing(sheet(lambda u, v: pol(B0 + (B1 - B0) * u, r0, TOP - .20 + .24 * v), 25, 2, TRIM * 1.5, (7, .2)), pol(B0 / 2 + B1 / 2, -1)), 'wood'); K.add(g, tube([pol(a, r0 - .01, TOP + .035) for a in np.linspace(B0, B1, 25)], [.035] * 25, 6, TRIM * 1.7), 'wood', True)
for e in (B0, B1): K.add(g, facing(quad([pol(e, r0, TOP - .14), pol(e, R, TOP - .14), pol(e, R, TOP), pol(e, r0, TOP)], TRIM * 1.4), fr(e)[0] * (1 if e == B1 else -1)), 'wood')
rail = [pol(a, r0 + .04, TOP) for a in np.arange(B0 + .4, B1 + .1, 4.55)] + [pol(B1 - .4, r, TOP) for r in (5.55, 6.1, 6.6)]
for p in rail: K.add(g, lathe(p, [(.035, 0), (.030, .1), (.048, .17), (.022, .32), (.032, .68), (.050, .77), (.022, .86), (.030, .94)], RIB * 1.5, 8), 'wood', True)
K.add(g, tube([pol(a, r0 + .04, TOP + .96) for a in np.linspace(B0 + .2, B1 - .3, 25)] + [pol(B1 - .4, r, TOP + .96) for r in (5.6, 6.9)], [.040] * 27, 7, RIB * 1.6), 'wood', True); K.add(g, tube([pol(a, r0 + .04, TOP + .13) for a in np.linspace(B0 + .2, B1 - .3, 25)], [.022] * 25, 5, RIB * 1.3), 'wood', True)
for a in np.arange(B0 + 6, B1, 13): t, n = fr(a); K.add(g, tube([pol(a, R, TOP - 1.05), pol(a, R - .35, TOP - .80), pol(a, R - .9, TOP - .40), pol(a, R - 1.5, TOP - .16)], [(.055, .05), (.06, .05), (.055, .05), (.045, .05)], 7, TRIM * 1.5), 'wood', True); K.add(g, ball(pol(a, R - .05, TOP - 1.10), .075, BR, 9, 6), 'wood', True)
for i in range(nb): a = B0 + (B1 - B0) * (i + .5) / nb; w = (B1 - B0) / nb; K.box(*pol(a, (r0 + R) / 2 + .1)[:2], R * math.sin(DEG(w / 2)) + .05, (R + .2 - r0) / 2, DEG(a + 90), TOP - .14, TOP, 'wood', id='balcony'); K.box(*pol(a, r0 + .03)[:2], r0 * math.sin(DEG(w / 2)) + .04, .05, DEG(a + 90), TOP - .1, TOP + 1.0, 'wood', id='rail', nocam=1)
K.box(*pol(B1, 6)[:2], 1.05, .05, DEG(B1), TOP - .1, TOP + 1.0, 'wood', id='rail', nocam=1)
g = 'st_cab'; t, n = fr(CAB); C0 = pol(CAB, R - .30, TOP); cw = 1.72; CF = lambda x, z, o=0.: C0 + t * x + n * (.28 + o) + UP * z; CC = hexc('#5f7f66') * .9
K.add(g, slab(C0 + UP * 1.22, (cw, .52, 2.36), .015, (3, 2, 4), np.stack([t, n, UP], 1), CC * .75, .002, .8, 2), 'wood'); K.add(g, slab(C0 + UP * .06, (cw + .12, .62, .12), .02, (3, 2, 2), np.stack([t, n, UP], 1), CC * .7, .002, .8, 3), 'wood'); K.add(g, slab(C0 + UP * 2.42, (cw + .18, .66, .10), .02, (3, 2, 2), np.stack([t, n, UP], 1), CC * .9, .002, .8, 4), 'wood'); K.add(g, slab(C0 + UP * 2.50, (cw + .06, .60, .07), .02, (3, 2, 2), np.stack([t, n, UP], 1), CC * 1.0, .002, .8, 4), 'wood')
K.box(*pol(CAB, R - .30)[:2], cw / 2 + .04, .30, DEG(CAB + 90), TOP - .1, TOP + 2.5, 'wood', id='cabinet'); sign(g, 'handed', CF(0, 2.20, .0), 1.20, .22, -t, UP, BR * .9); [bd(g, CF(s * (cw / 2 - .035), 1.2, .0), t, n, .07, 2.2, .05, CC * 1.05) for s in (-1, 1)]
DY = {}; ys = [(-.56, 1.82), (0, 1.82), (.56, 1.82), (-.56, 1.42), (0, 1.42), (-.56, 1.02), (0, 1.02), (.56, .99)]          # by year. the middle one is hers
for i, (x, z) in enumerate(ys):
    if i == 4: continue
    c = CF(-x, z, .0); y = [3, 4, 5, 2, 6, 7, 8, 9][i]; bd(g, c, t, n, .53, .36, .04, CC * 1.12, seed=i); bd(g, c + n * .024, t, n, .43, .26, .02, CC * 1.25, seed=i); sign(g, f'y{y}', c + n * .036 + UP * .05, .20, .12, -t, UP, BR * .85, .012); bail(g, c + n * .036 - UP * .06, t, n, .13)
c = CF(0, 1.42, .40); g2 = K.group('cab_82', c); P.hide.add(g2); bd(g2, c, t, n, .53, .36, .045, CC * 1.12); bd(g2, c + n * .026, t, n, .43, .26, .02, CC * 1.25); sign(g2, 'y6', c + n * .038 + UP * .05, .20, .12, -t, UP, BR, .012); bail(g2, c + n * .038 - UP * .06, t, n, .13); tray(g2, c, t, n, .51, .33, .42, c[2] + .10, 9, tabs=3); K.add('g_dark', facing(quad([CF(x * .25, 1.42 + y * .17, -.012) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], INK * .28), n), 'lamp')
c = CF(0, .43, .95); g2 = K.group('cab_big', c); P.hide.add(g2); front(g2, c, t, n, 1.60, .60, CC * 1.1, None, .5, True, 4); tray(g2, c, t, n, 1.52, .52, .95, c[2] - .06, 11, tabs=4); K.add('g_dark', facing(quad([CF(x * .78, .43 + y * .28, -.012) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], INK * .28), n), 'lamp')
mc = CF(-.56, 1.42, .015); K.add(g, slab(mc - n * .005, (.34, .035, .40), .012, (2, 2, 2), np.stack([t, n, UP], 1), hexc('#8a8a80'), .003, .8, 8), 'stone', True); mark('m_cabinet', mc + n * .016, -t, UP, STONE * .95, stamp='drawer')
# the page. it lies on top of 1982, where somebody has been looking at it
eo = CF(0, 1.42, .40) - n * .21 + UP * .125; g2 = K.group('entry', eo); P.hide.add(g2); pw, ph = .30, .404; TL = lambda u, v, o=0.: eo + t * (-(u - .5) * pw) * 1 - n * ((v - .5) * ph) + UP * (.012 * math.sin(v * 3.1) + .006 * math.sin(u * 5) + o); ux = 760 / 1024
K.add(g2, facing(sheet_uv(TL, 9, 11, (1, 1, 1), lambda u, v: (.002 + u * (ux - .004), .002 + v * .996)), UP), 'ledger', True); K.add(g2, facing(sheet(lambda u, v: TL(u, v, -.003), 5, 6, PAPER * .8, (.3, .4)), -UP), 'canvas', True)
# …and the same page held up to the light
K.group('page', (0, 0, 0), light='none'); P.dark.add('page'); P.hide.add('page'); PG = lambda u, v, o=0.: np.array([(u - .5) * pw, -(.010 * math.sin(v * 3.1) + .006 * math.sin(u * 5)) - o, (.5 - v) * ph]); K.add('page', facing(sheet_uv(PG, 9, 11, (.97, .92, .84), lambda u, v: (.002 + u * (ux - .004), .998 - v * .996)), np.array([0, -1, 0])), 'ledger', True); K.add('page', facing(sheet(lambda u, v: PG(u, v, -.003), 5, 6, PAPER * .62, (.3, .4)), np.array([0, 1, 0])), 'canvas', True)
# in at the top: the drawer that has never been shut
g = 'st_misc'; a, z0, z1, hw = MISC; t, n = fr(a); wm = R * math.sin(DEG(hw)); q = lambda x, y, z: pol(a, R + y) + t * x + UP * z
for s in (-1, 1): K.add(g, facing(sheet(lambda u, v: q(s * wm, -.02 + 1.0 * u, z0 + (z1 - z0) * v), 4, 4, WALL * .75, (.8, .8)), -t * s), 'wood'); K.add(g, plank(q(s * (wm + .05), -.03, z0 - .05), q(s * (wm + .05), -.03, z1 + .1), .11, .10, n, TRIM * 1.5, n=3), 'wood')
K.add(g, facing(sheet(lambda u, v: q(-wm + 2 * wm * u, -.02 + 1.0 * v, z0), 4, 4, WALL * .7, (.8, .8)), UP), 'wood'); K.add(g, facing(sheet(lambda u, v: q(-wm + 2 * wm * u, -.02 + 1.0 * v, z1), 4, 4, WALL * .6, (.8, .8)), -UP), 'wood'); K.add('g_dark', facing(quad([q(-wm, .95, z0), q(wm, .95, z0), q(wm, .95, z1), q(-wm, .95, z1)], np.array([.20, .13, .16])), n), 'lamp')
for z in (z0 - .05, z1 + .05): K.add(g, plank(q(-wm - .1, -.03, z), q(wm + .1, -.03, z), .11, .10, n, TRIM * 1.5, n=3), 'wood')
sign(g, 'misc', q(0, -.09, z1 + .19), .92, .17, -t, UP, BR * .85); c = q(0, -.52, z0 + .16); bd(g, c, t, n, 1.10, .36, .05, WALL * 1.1); bail(g, c + n * .03, t, n, .24); [K.add(g, plank(c + t * s * .52, c + t * s * .52 - n * .52, .32, .03, t * s, WALL * .8, n=2), 'wood') for s in (-1, 1)]; K.add(g, plank(c - UP * .15, c - n * .52 - UP * .15, 1.05, .03, UP, WALL * .7, n=2), 'wood')
# ==================================================================== the wrong side of the wallpaper: somebody's front room, with a piano in it at last
g = 'st_nook'; a, z0, z1, hw = HOLE; t, n = fr(a); q = lambda x, y, z: pol(a, R + .09 + y) + t * x + UP * z; WP = hexc('#b9834f'); hh = 2.3; xa, xb, yb = -1.05, 1.5, 2.3
K.add(g, facing(sheet(lambda u, v: q(xa + (xb - xa) * u, yb, z0 + hh * v), 7, 6, WP, (2, 1.8)), n), 'paper'); [K.add(g, facing(sheet(lambda u, v: q(x, yb * u, z0 + hh * v), 7, 6, WP * .95, (1.8, 1.8)), t * s), 'paper') for x, s in ((xa, 1), (xb, -1))]; K.add(g, facing(sheet(lambda u, v: q(xa + (xb - xa) * u, yb * v, z0 - .004), 7, 6, hexc('#a8744a'), (2, 1.8)), UP), 'boards'); K.add(g, facing(sheet(lambda u, v: q(xa + (xb - xa) * u, yb * v, z0 + hh), 5, 5, hexc('#8a6a52'), (2, 1.8)), -UP), 'plaster')
K.add(g, facing(sheet(lambda u, v: q(xa + (xb - xa) * u, .0, z0 + hh * v) if not (.0 < 0) else 0, 2, 2, WP, (1, 1)), -n), 'paper') if False else None
px = q(.28, 1.98, z0); set_(g, 'piano', px[0], px[1], z0, -(a - 90), 1., 3, '#6a3f2e'); px = q(1.12, .75, z0); set_(g, 'lampstand', px[0], px[1], z0, 0, 1.05, 4, 'butter'); light(*q(1.12, .75, z0 + 1.55), 26, (1, .74, .40)); px = q(.28, 1.24, z0); set_(g, 'stool', px[0], px[1], z0, 10, .9, 3); px = q(-.62, 1.9, z0); set_(g, 'plant', px[0], px[1], z0, 0, 1.2, 6)
wm = R * math.sin(DEG(hw)); g = 'st_hole'; [K.add(g, plank(q(s * (wm + .02), -.12, z0), q(s * (wm + .02), -.12, z1 + .05), .11, .24, n, TRIM * 1.4, n=3, wob=.006), 'wood') for s in (-1, 1)]; K.add(g, plank(q(-wm - .08, -.12, z1 + .03), q(wm + .08, -.12, z1 + .03), .12, .24, n, TRIM * 1.4, n=3), 'wood')
for i in range(7): u = -wm + 2 * wm * (i + .5) / 7; L = [.22, .10, .30, .16, .06, .20, .12][i]; K.add(g, facing(quad([q(u - .08, .01, z1), q(u + .08, .01, z1), q(u + .05, -.03 - .05 * (i % 2), z1 - L), q(u - .06, -.02, z1 - L * .8)], WP * 1.1, ((0, 0), (.2, 0), (.2, .3), (0, .3))), n), 'paper')
# ==================================================================== the way in
g = 'st_door'; pos = pierced(g, (R + .06, .93), (R + .06, -.93), 0, 2.95, [(.23, 1.63, 0, 2.5, 'door')], .3, ('wood', 'wood'), (TRIM * 1.3, TRIM), (.8, .8), .5, seed=4, only=1, top=False); casing(g, pos, .23, 1.63, 0, 2.5, RIB * 1.5, .15, (1,), .3, hood=True); door('ex_L', pos, .23, .93, 0, 2.5, TEAL * .9, hinge=0, style='panel', out=.05); door('ex_R', pos, .93, 1.63, 0, 2.5, TEAL * .9, hinge=1, style='panel', out=.05); K.box(R + .06, 0, .12, .75, 0, -1, 3, 'wood', id='exit')
K.group('dusk', (R + .6, 0, 1.2), light='none'); P.dark.add('dusk'); K.add('dusk', facing(sheet(lambda u, v: (R + .62, -.95 + 1.9 * u, 2.7 * v), 7, 7, lambda u, v: mix(np.array([.95, .50, .30]), np.array([.40, .20, .30]), v)), (-1, 0, 0)), 'lamp')
for i in range(COL):
    a = 360 / COL * i
    if i: K.box(*pol(a, R + .26)[:2], W0 / 2 + .06, .26, DEG(a + 90), -1, H, 'wood', id='wall')
# ==================================================================== the desk. it is round so that there is no wrong side to be on
g = 'st_desk'; r1, r2, dz = 1.34, 1.94, .96; DA0, DA1 = -152., 152.; DC = hexc('#7a4a30') * 1.2; eo_ = lambda a: (fr(a)[0], -fr(a)[1])          # along, and out towards whoever is asking
ring_(g, DA0, DA1, r1 - .05, r2 + .07, dz, DC * 1.25, 'wood', 62, 4, (.9, .5)); K.add(g, tube([pol(a, r2 + .07, dz - .02) for a in np.linspace(DA0, DA1, 50)], [(.030, .025)] * 50, 6, DC * 1.4), 'wood', True); K.add(g, tube([pol(a, r1 - .05, dz - .02) for a in np.linspace(DA0, DA1, 44)], [(.030, .025)] * 44, 6, DC * 1.4), 'wood', True); ring_(g, DA0, DA1, r1, r2, .02, INK, 'wood', 40, 2); K.add(g, facing(sheet(lambda u, v: pol(DA0 + (DA1 - DA0) * u, r1, dz * v), 40, 3, DC * .8, (8, .8)), pol(0, 1) * 0 + UP * 0 + pol(180, 1) * 0 + np.array([1e-6, 0, 0])), 'wood')
for e, s in ((DA0, -1), (DA1, 1)): t, _ = fr(e); K.add(g, facing(quad([pol(e, r1, 0), pol(e, r2, 0), pol(e, r2, dz), pol(e, r1, dz)], DC), t * s), 'wood')
na = 19; BIGA, MA = -33., 25.
for i in range(na):
    a = DA0 + (DA1 - DA0) * (i + .5) / na; t, n = eo_(a); w = 2 * r2 * math.tan(DEG((DA1 - DA0) / na / 2)) + .01; rr = r2 * math.cos(DEG((DA1 - DA0) / na / 2)) + .008
    if abs(a) < 7: # where the answers come from
        for z, h_ in ((.24, .40), (.915, .05)): bd(g, pol(a, rr, z), t, n, w, h_, .05, DC)
        for s in (-1, 1): bd(g, pol(a, rr, .68) + t * s * (w / 2 - .02), t, n, .045, .46, .05, DC)
        continue
    bd(g, pol(a, rr, .48), t, n, w, .96, .05, DC)
    if abs(a - MA) > 9 and abs(a - BIGA) > 17: [front(g, pol(a, rr + .02, z), t, n, w - .04, .27, DC * 1.15, None, .3, True, i * 3 + j) for j, z in enumerate((.76, .48, .20))]
    bd(g, pol(a, rr + .03, .045), t, n, w + .02, .09, .06, TRIM * 1.3)
t, n = eo_(0); rr = r2 + .02; g2 = K.group('talk', pol(0, rr, .60)); P.hide.add(g2); front(g2, pol(0, rr, .60), t, n, .50, .25, DC * 1.45, 'lost_', .30, True, 9); tray(g2, pol(0, rr, .60), t, n, .46, .20, .42, .66, 4, tabs=2); K.group('g_dark', light='none'); K.add('g_dark', facing(quad([pol(0, r2 - .16, .62) + t * x * .26 + UP * y * .27 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], INK * .25), n), 'lamp')
for s, nn in ((-1, 'L'), (1, 'R')): c = pol(0, r2 - .045, .815) + t * s * .085; g2 = K.group('tk_eye' + nn, c); q_ = eyeball((0, 0, 0), .058); K.add(g2, (np.asarray(q_[0]) + c, *q_[1:]), 'eye_misc', True); P.hide.add(g2)
t, n = eo_(BIGA); c = pol(BIGA, r2 + .92, .46); g2 = K.group('dk_big', c); P.hide.add(g2); front(g2, c, t, n, 1.02, .66, DC * 1.3, None, .5, True, 6); tray(g2, c, t, n, .96, .58, .92, c[2] - .10, 13, tabs=4); K.add('g_dark', facing(quad([pol(BIGA, r2 + .035, .46) + t * x * .49 + UP * y * .31 for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], INK * .25), n), 'lamp')
t, n = eo_(MA); c = pol(MA, r2 + .035, .60); K.add('st_desk', slab(c, (.34, .035, .40), .012, (2, 2, 2), np.stack([t, -n, UP], 1), hexc('#8a8a80'), .003, .8, 8), 'stone', True); mark('m_desk', c + n * .020, t, UP, STONE * .95, stamp='drawer')
for a in np.arange(-144, 145, 24): K.box(*pol(a, (r1 + r2) / 2 + .02)[:2], .44, .33, DEG(a + 90), -1, dz, 'wood', id='desk')
g = 'st_top'; D = lambda a, r=1.66: pol(a, r, dz)
def on(kind, a, r=1.66, rz=0., s=1., seed=0, col=None): p = D(a, r); set_(g, kind, p[0], p[1], dz, rz, s, seed, col)
for a in (74, -96): on('tablelamp', a, 1.62, 0, 1.15, 3, '#6fae84'); light(*D(a, 1.62)[:2], dz + .36, 34, (1, .76, .42), .05)
on('typewriter', -128, 1.64, 215, 1.0, 5); on('books', 112, 1.66, 20, 1., 2); on('books', 36, 1.72, -20, .9, 7); on('phone', -56, 1.66, 120, 1., 4); on('clock', 140, 1.62, 230, 1., 3); on('cup', 56, 1.52, 0, 1.1, 5); on('bookrow', -76, 1.52, 160, .9, 6)
p = D(4, 1.80); K.add(g, lathe(p, [(.060, 0), (.058, .012), (.050, .016), (.050, .022), (.036, .052), (.012, .062), (.010, .076), (.004, .078)], BRASS * 1.15, 14), 'metal', True); p = D(-15, 1.68); t, n = eo_(-15); sign(g, 'pier', p + UP * .13 + n * .02, .40, .15, t, UP + n * -.25, hexc('#b98a58')); K.add(g, plank(p - n * .07, p + UP * .16, .34, .012, n, hexc('#b98a58'), n=2), 'wood')
for i in range(5): a = 14 + i * 3.2; bd(g, D(a, 1.60 + .05 * (i % 2)) + UP * (.006 + .004 * i), fr(a + 20 * (i % 3))[0], UP, .20, .14, .003, PAPER * (.9 + .03 * i), 'canvas', i)
# the filing lift: a hole, a rope, and a smell of the seaside
K.group('pit', light='none'); P.dark.add('pit'); K.add('pit', facing(sheet(lambda u, v: pol(360 * u, 1.17 * v, .012), 29, 5, lambda u, v: np.array([.030, .024, .030]) * (1 + 3 * v ** 6)), UP), 'lamp'); K.add('st_desk', tube([pol(a, 1.19, .02) for a in np.linspace(0, 360, 37)], [(.045, .025)] * 37, 6, BR * .8), 'wood', True); K.add('st_top', tube([(.78, .30, .02), (.775, .30, 7), (.78, .30, H)], [.016] * 3, 6, hexc('#c9a878')), 'canvas'); K.add('st_top', tube([(.90, .22, .02), (.895, .22, 7), (.90, .22, H)], [.012] * 3, 6, hexc('#c9a878')), 'canvas')
sign('st_top', 'lift', pol(-150, 1.36, .62) + fr(-150)[1] * .04, .34, .13, *(-fr(-150)[0], UP), hexc('#2f4f3f'))
g = K.group('lift', (0, 0, .10)); P.hide.add(g); K.add(g, facing(sheet_uv(lambda u, v: pol(360 * u, 1.13 * v, .10), 29, 4, hexc('#a8744a'), lambda u, v: (math.cos(TAU * u) * v, math.sin(TAU * u) * v)), UP), 'boards'); K.add(g, tube([pol(a, 1.13, .065) for a in np.linspace(0, 360, 29)], [(.05, .03)] * 29, 6, TRIM * 1.7), 'wood', True); [K.add(g, tube([pol(a, 1.06, .10), pol(a, 1.06, 1.05)], [.018, .018], 6, BR), 'metal', True) for a in (-120, -60, 0, 60, 120)]; K.add(g, tube([pol(a, 1.06, 1.05) for a in np.linspace(-122, 122, 21)], [.022] * 21, 6, BR), 'metal', True)
# ==================================================================== the rest of the room
K.add('st_rug', facing(sheet_uv(lambda u, v: pol(360 * u, 2.35 + 2.15 * v, .014 + .004 * math.sin(u * 60 + v * 5)), 97, 9, (1, 1, 1), lambda u, v: (u * 13, v)), UP), 'rug')
g = 'st_props'; t, n = fr(226)
def ladder_(a, r0, r1, z1, w=.46):
    t, n = fr(a); A_, B_ = pol(a, r0, 0), pol(a, r1, z1); [K.add(g, plank(A_ + t * s * w / 2, B_ + t * s * w / 2, .07, .045, t, RIB * 1.7, n=5), 'wood') for s in (-1, 1)]; [K.add(g, tube([A_ + (B_ - A_) * v - t * w / 2, A_ + (B_ - A_) * v + t * w / 2], [.020, .020], 6, RIB * 1.9), 'wood') for v in np.arange(.05, .98, .30 / z1)]
ladder_(196, 5.85, 6.86, 6.6); ladder_(152, 6.0, 6.86, 3.5); K.cyl(*pol(196, 5.98)[:2], .30, -1, 2, 'wood', id='ladder'); K.cyl(*pol(152, 6.1)[:2], .30, -1, 2, 'wood', id='ladder')
p = pol(238, 5.2); set_(g, 'round', p[0], p[1], 0, 0, 1.15, 3, None, None, (.50, .74)); set_(g, 'tablelamp', p[0] - .1, p[1] - .12, .74 * 1.15, 0, 1.1, 3, '#6fae84'); light(p[0] - .1, p[1] - .12, 1.26, 32, (1, .76, .42), .05); set_(g, 'books', p[0] + .2, p[1] + .1, .74 * 1.15, 30, 1., 11); q_ = pol(249, 4.9); set_(g, 'armchair', q_[0], q_[1], 0, 200, 1., 5, '#7a3f3a', None, (.42, .8)); q_ = pol(230, 6.05); set_(g, 'chair', q_[0], q_[1], 0, 40, 1., 2, None, None, (.26, .9))
def stack(a, r, items, seed):
    z = 0.; q = np.random.default_rng(seed)
    for w, h, l in items: c = pol(a, r, z + h / 2) + np.array([q.normal(0, .04), q.normal(0, .04), 0]); b = a + q.normal(0, 9); t, n = fr(b); K.add(g, slab(c, (w, w * .62, h), .012, (3, 2, 2), np.stack([t, n, UP], 1), WALL * q.uniform(.7, 1.25), .003, .8, int(q.integers(99))), 'wood'); sign(g, l, c + n * (w * .31 + .004), w * .55, w * .15, -t, UP, BR * .8); z += h
    return z
for a, r, it, sd in ((128, 6.35, ((.72, .40, 'o3'), (.62, .34, 'o7'), (.44, .24, 'o8')), 2), (139, 6.45, ((.66, .36, 'o10'),), 6), (172, 6.4, ((.74, .42, 'o4'), (.70, .38, 'o5')), 3), (268, 6.35, ((.74, .42, 'o0'), (.74, .42, 'o1'), (.60, .30, 'o6'), (.40, .22, 'o19')), 4), (278, 6.35, ((.60, .34, 'o14'),), 5), (300, 6.3, ((.78, .44, 'o12'), (.62, .32, 'o16')), 8), (333, 6.3, ((.62, .38, 'o18'), (.50, .28, 'o17')), 9)): h = stack(a, r, it, sd); K.cyl(*pol(a, r)[:2], .40, -1, h, 'wood', id='stack', climb=1)
rn = np.random.default_rng(4)
for i in range(70): a, r = rn.uniform(110, 350), rn.uniform(4.7, 6.7) if i % 3 else rn.uniform(2.1, 4.6); b = rn.uniform(0, 360); bd(g, pol(a, r, .024 + .002 * (i % 4)), fr(b)[0], unit(UP + fr(b)[1] * rn.normal(0, .10)), .17, .11, .002, PAPER * rn.uniform(.75, 1.05), 'canvas', i)
for a, r, z, seed, k in ((-20, 6.55, 0, 1, 'umbrella'), (22, 2.9, 0, 2, 'stool')): pass
set_(g, 'globe', *pol(205, 5.0)[:2], 0, 0, 1.9, 4, None, None, (.30, .8)); set_(g, 'longclock', *pol(290, 6.6)[:2], 0, -(290 - 270), 1.05, 6, '#8a4f34', None, (.34, 2)); set_(g, 'basket', *pol(150, 4.9)[:2], 0, 0, 1.1, 4)
sign(g, 'quiet', (1.0, 0, 3.05), 1.30, .47, (0, 1, 0), UP, hexc('#2f4f3f')); [K.add(g, tube([(1.0, s * .56, 3.30), (1.0, s * .50, 6.4), (.9, s * .3, H)], [.008] * 3, 4, INK * 1.6), 'canvas') for s in (-1, 1)]; K.add(g, plank((.985, -.66, 3.05), (.985, .66, 3.05), .50, .02, (-1, 0, 0), hexc('#2f4f3f'), n=2), 'wood')
def lampw(a, z, e=20, r=6.42):
    e *= 2.3
    """a green glass shade on a brass arm"""
    t, n = fr(a); c = pol(a, r, z); g = 'st_lamps'; K.add(g, tube([pol(a, R - .04, z + .12), pol(a, R - .18, z + .30), c + UP * .30, c + UP * .16], [.020, .016, .014, .014], 6, BR), 'wood', True); K.add(g, lathe(c, [(.17, -.02), (.165, .02), (.11, .10), (.045, .15), (.02, .18)], GREEN * 1.5, 12), 'wood', True); K.add(g, flip(lathe(c - UP * .002, [(.160, .004), (.159, .024), (.107, .096)], np.array([.62, .46, .30]), 12)), 'wood', True); K.group('g_lamp2', light='none'); K.add('g_lamp2', flip(lathe(c - UP * .004, [(.1655, -.015), (.157, .021), (.103, .093)], [np.array([1.0, .52, .18]) * k for k in (.8, 1.1, 1.5)], 12)), 'lamp', True); K.add('g_lamp2', ball(c + UP * .015, .052, BUT * 2.3, 9, 6), 'lamp', True); K.anchors.setdefault('lamps', []).append(c.tolist()); light(*(c + n * .02 - UP * .05), e, (1, .72, .38), .05)
for k, e in ((2, 15), (6, 15), (11, 15), (15, 15), (19, 15), (23, 15)): lampw(Ak(k) + DA / 2, Zk(k) + 1.98, e)
lampw(303, TOP + 2.35, 22, 6.3); lampw(334, TOP + 2.35, 18, 6.3)
for a, z in ((135, 10.4), (255, 11.6), (30, 11.2)): lampw(a, z, 14)
def hang(x, y, z, e, s=1.5):
    g = 'st_lamps'; K.add(g, tube([(x, y, H), (x + .01, y, (H + z) / 2), (x, y, z + .20 * s)], [.007] * 3, 5, INK * 1.6), 'canvas'); K.add(g, lathe((x, y, z), [(.20 * s, 0), (.18 * s, .05 * s), (.09 * s, .15 * s), (.035 * s, .18 * s), (.03 * s, .24 * s)], GREEN * 1.5, 14, capB=True), 'wood', True); K.add(g, flip(lathe((x, y, z - .002), [(.190 * s, .014 * s), (.175 * s, .050 * s), (.087 * s, .143 * s)], np.array([.62, .46, .30]), 14)), 'wood', True); K.group('g_lamp2', light='none'); K.add('g_lamp2', flip(lathe((x, y, z - .004), [(.1975 * s, .002 * s), (.172 * s, .047 * s), (.083 * s, .140 * s)], [np.array([1.0, .52, .18]) * k for k in (.8, 1.1, 1.5)], 14)), 'lamp', True); K.add('g_lamp2', ball((x, y, z + .045 * s), .050 * s, np.array([2.0, 1.25, .60]), 10, 7), 'lamp', True); light(x, y, z - .03, e, (1, .72, .38), .05)
lampw(12.2, 2.62, 14, 6.5); lampw(347.8, 2.62, 14, 6.5)
for x, y, z, e in ((1.5, 1.2, 3.9, 30), (-1.7, .5, 3.5, 30), (.4, -1.9, 4.3, 30), (-2.6, -2.2, 7.4, 24), (2.3, 2.7, 6.6, 20)): hang(x, y, z, e * 1.9)
# ---- the top. there is a round window in it, and a piece of the evening
ring_('st_lid', 0, 360, 1.45, R + .5, H, hexc('#4a3226'), 'boards', 61, 7, (.8, .8), up=False); K.add('st_lid', tube([pol(a, 1.45, H - .02) for a in np.linspace(0, 360, 33)], [(.10, .08)] * 33, 6, TRIM * 1.5), 'wood', True); [K.add('st_lid', plank(pol(a, 1.5, H - .09), pol(a, R, H - .09), .14, .16, UP, TRIM * 1.1, n=4), 'wood') for a in np.arange(0, 360, 30)]
K.group('g_sky', light='none'); P.dark.add('g_sky'); K.add('g_sky', facing(sheet(lambda u, v: pol(360 * u, 1.5 * v, H + .25), 25, 4, lambda u, v: np.array([1.5, .82, .62]) * (1.05 - .25 * v)), -UP), 'lamp'); [K.add('st_lid', tube([pol(a, 1.42, H + .1), pol(a + 180, 1.42, H + .1)], [.028] * 2, 5, INK * 1.5), 'wood') for a in (0, 60, 120)]
# ==================================================================== spots
at('borough', 4.85, 0, 270); at('start', 4.85, 0, 270); at('desk', 3.1, .25, 270); at('pier', 0, 0, 270, .10); at('pier_out', -2.6, 0, 270); at('lift', -1.5, 0, 90)
sp = lambda name, a, r, z, inward=True, off=0.: (lambda p: at(name, p[0], p[1], (90 - a + (180 if inward else 0) + off) % 360, z))(pol(a, r))
sp('loft', MISC[0], 5.75, TOP); sp('cab', CAB, 5.62, TOP, False); sp('flat', HOLE[0], 6.25, HOLE[1]); sp('foot', 6.5, 6.25, 0, True, -90); sp('talk', 0, 2.75, 0, True); sp('mdesk', MA, 2.6, 0, True); sp('big', BIGA, 3.6, 0, True); sp('q', Ak(15), 6.3, Zk(15), False, -60); sp('child', HOLE[0] - .0, 7.95, HOLE[1], False)
P.extra = dict(steps=steps, step=dict(r=STEPR, out=LK, da=DA, a0=A0, rise=RISE), fid=FID, look=dict(a=round(ka, 2), z=round(zt - Zk(12), 3), r=R - .48), cab=dict(a=CAB), big=dict(a=BIGA), hole=list(HOLE), misc=list(MISC), uv={f'c{i}': [round(float(x), 5) for x in signs.UV[f'c{i}']] for i in range(26)}, odd={f'o{i}': [round(float(x), 5) for x in signs.UV[f'o{i}']] for i in range(len(ODD))}, top=TOP)
log('built'); finish()
