"""Tiling materials. Each one is a small physical set (leaves, stones, stitches) that is lit and
photographed from above in Cycles, then given a brush pass."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

S = 1024; RAW = os.path.join(TEX, f'_raw{os.getpid()}.png')          # one each, so several can be painted at once
only = sys.argv[1:]
def want(n): return not only or n in only

def top_scene(soft=.35, key=2.6, fill=.85, dirn=(.55, -.6, -1.0), keyc=(1, .93, .82), fillc=(.82, .88, 1)):
    s = reset()
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 1
    o = bpy.data.objects.new('c', cam); o.location = (.5, .5, 5); s.collection.objects.link(o); s.camera = o
    world_color(fillc, fill); sun(dirn, keyc, key, soft)
    return s

def wrap_copies(v, rad):
    """offsets needed for a clump centred at v (in 0..1) so the tile repeats"""
    out = []
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            x, y = v[0] + dx, v[1] + dy
            if -rad < x < 1 + rad and -rad < y < 1 + rad: out.append((dx, dy))
    return out

def leaves(rng, n, size, cols, zr, tilt=.7, wrap=True, shape=None, area=((0, 1), (0, 1)), weight=None, aspect=.52):
    """batch of folded leaves -> verts, tris-as-quads, colors"""
    base = np.array(shape if shape is not None else
        [[0, 0, 0], [-.5, .35, .1], [0, .4, 0], [.5, .35, .1], [-.42, .68, .08], [0, .72, -.02], [.42, .68, .08], [0, 1.08, -.1]], float)
    base[:, 0] *= aspect
    f0 = np.array([[0, 2, 1, 1], [0, 3, 2, 2], [1, 2, 5, 4], [2, 3, 6, 5], [4, 5, 7, 7], [5, 6, 7, 7]])
    V, F, C = [], [], []; k = 0
    for i in range(n):
        p = np.array([rng.uniform(*area[0]), rng.uniform(*area[1]), rng.uniform(*zr)])
        if weight is not None and rng.random() > weight(p): continue
        sz = size * rng.uniform(.65, 1.3)
        e = Euler((rng.normal(0, tilt), rng.normal(0, tilt), rng.uniform(0, TAU))).to_matrix()
        v = base * sz @ np.array(e).T
        depth = (p[2] - zr[0]) / (zr[1] - zr[0] + 1e-9)
        c = np.asarray(cols[rng.integers(len(cols))]) * rng.uniform(.75, 1.25) * (.45 + .65 * depth)
        cc = np.outer(.8 + .35 * base[:, 1], c); cc[[2, 5]] *= 1.18
        for dx, dy in (wrap_copies(p, size * 1.4) if wrap else [(0, 0)]):
            V.append(v + p + [dx, dy, 0]); F.append(f0 + k); C.append(cc); k += 8
    return np.concatenate(V), np.concatenate(F), np.concatenate(C)

def add_leafset(name, data, mat):
    v, f, c = data
    tri = f[f[:, 2] == f[:, 3]][:, :3]; q = f[f[:, 2] != f[:, 3]]
    fast_mesh(name + 't', v, tri, c, False, mat); fast_mesh(name + 'q', v, q, c, False, mat)

def height_render(name, h, col, amp, samples=40, kuw=3, out=512, brush=1.0, **light):
    """h: SxS height 0..1, col: SxSx3 linear. Real displaced geometry, so real shadows."""
    n = 512
    top_scene(**light)
    pad = 24; idx = np.arange(-pad, n + pad + 1)
    hh = down(h, S // n)[np.ix_(idx % n, idx % n)]; cc = down(col, S // n)[np.ix_(idx % n, idx % n)]
    m = len(idx); gx, gy = np.meshgrid(idx / n, idx / n)
    v = np.stack([gx, 1 - gy, hh * amp], -1).reshape(-1, 3)
    a = np.arange(m * m).reshape(m, m)
    q = np.stack([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]], -1).reshape(-1, 4)
    fast_mesh(name, v, q, cc.reshape(-1, 3), True, vcol_material())
    im = render_to_array(RAW, S, S, samples)
    if kuw: im = mix(im, kuwahara(im, kuw), brush)
    finish(name, im, out)

def finish(name, im, out=512, sat=1.0, tint_mean=None):
    im = down(im, S // out) if out != S else im
    if tint_mean:                       # neutral, bright version meant to be multiplied by a colour
        l = im[..., :3].mean((0, 1)); im = im.copy(); im[..., :3] = im[..., :3] / l * tint_mean
    save_img(os.path.join(TEX, name + '.png'), im)
    print('TEX', name, im.shape)

L = lambda *h: [hexc(x) for x in h]

# ------------------------------------------------------------ foliage
HEDGE = ('#77713a', '#857b40', '#928546', '#6c6836', '#9a8b4c', '#80723c')          # late in the year and lit from behind: gold, olive, a little rust
if want('hedge'):
    rng = np.random.default_rng(4); top_scene(soft=.5, key=2.4, fill=1.0)
    m = vcol_material(translucent=.25)
    mesh_obj('bg', [(-1, -1, -.2), (2, -1, -.2), (2, 2, -.2), (-1, 2, -.2)], [(0, 1, 2, 3)], [hexc('#4a3c1c')] * 4, mat=m)
    add_leafset('l', leaves(rng, 5200, .062, L(*HEDGE), (-.16, 0), .65), m)
    add_leafset('h', leaves(rng, 240, .055, L('#c2a75a', '#b0984e', '#a59d56', '#b98a4a'), (-.02, .02), .5), m)
    im = render_to_array(RAW, S, S, 40); finish('hedge', kuwahara(im, 3) * [1.10, .97, .84])
if want('lawn'):
    rng = np.random.default_rng(5); top_scene(soft=.6, key=1.8, fill=1.1)
    m = vcol_material(translucent=.3)
    mesh_obj('bg', [(-1, -1, -.05), (2, -1, -.05), (2, 2, -.05), (-1, 2, -.05)], [(0, 1, 2, 3)], [hexc('#6b4f26')] * 4, mat=m)
    blade = [[0, 0, 0], [-.5, .3, .05], [0, .3, 0], [.5, .3, .05], [-.35, .65, .1], [0, .65, .08], [.35, .65, .1], [.1, 1.1, .05]]
    add_leafset('b', leaves(rng, 9000, .05, L('#a08a42', '#b39748', '#8c8240', '#c3a452', '#7f783a', '#b88a42'), (-.05, .0), .35, shape=blade, aspect=.16), m)
    add_leafset('c', leaves(rng, 700, .022, L('#99914a', '#b5a352'), (0, .01), .25, aspect=.95), m)
    add_leafset('d', leaves(rng, 60, .012, L('#e9d9b8', '#e3b7a5'), (.012, .02), .2, aspect=.9), m)
    im = render_to_array(RAW, S, S, 40); im = mix(im, box(im, 2), .3); finish('lawn', kuwahara(im, 4) * [1.26, 1.02, .80])

# ------------------------------------------------------------ stone & paving
def voronoi(npts, seed, n=S, relax=2, jitter_noise=.012, tall=1.):
    r = np.random.default_rng(seed); g = np.arange(n) / n; X, Y = np.meshgrid(g, g)
    wx = (spectral(n, 2.2, 2, 40, seed + 1) - .5) * jitter_noise * 5; wy = (spectral(n, 2.2, 2, 40, seed + 2) - .5) * jitter_noise * 5
    P = r.random((npts, 2))
    for it in range(relax + 1):
        d1 = np.full((n, n), 9.); d2 = np.full((n, n), 9.); who = np.zeros((n, n), int)
        for i, (px, py) in enumerate(P):
            dx = np.abs(X + wx - px); dx = np.abs(dx - np.round(dx)); dy = np.abs(Y + wy - py); dy = np.abs(dy - np.round(dy))
            d = np.hypot(dx, dy * tall); c = d < d1
            d2 = np.where(c, d1, np.minimum(d2, d)); who = np.where(c, i, who); d1 = np.where(c, d, d1)
        if it < relax:
            for i in range(npts):
                mk = who == i
                if mk.any():
                    ax = np.angle(np.exp(1j * TAU * X[mk]).mean()) / TAU % 1; ay = np.angle(np.exp(1j * TAU * Y[mk]).mean()) / TAU % 1
                    P[i] = (ax, ay)
    return d1, d2, who
if want('paving'):
    d1, d2, who = voronoi(26, 3)
    e = np.clip((d2 - d1) / .035, 0, 1); e = e * e * (3 - 2 * e)
    r = np.random.default_rng(1); pal = np.array(L('#d3ab78', '#c49a6c', '#dcb887', '#b88d66', '#cba882', '#e2c396'))
    lift = r.random(26) * .35 + .65
    grain = spectral(S, 1.6, 3, 300, 12); blot = spectral(S, 2.4, 1, 30, 13)
    h = e * lift[who] + (grain - .5) * .25 * e + (1 - e) * .1 * grain
    col = pal[r.integers(6, size=26)][who] * (.72 + .5 * blot[..., None]) * (.8 + .4 * grain[..., None])
    moss = mix(hexc('#a87f48'), hexc('#7d7238'), np.clip((blot - .45) * 5, 0, 1)[..., None]) * (.55 + .8 * grain[..., None])
    t = np.clip((1 - e) * 1.5 + np.clip(blot - .62, 0, 1) * 3, 0, 1)[..., None]
    height_render('paving', h, mix(col, moss, t * .92), .032, kuw=4)
if want('stone'):
    blot = spectral(S, 3.0, 1, 14, 22); mid = spectral(S, 2.8, 3, 40, 21); fine = spectral(S, 1.2, 20, 300, 29)
    crack = np.clip(1 - np.abs(spectral(S, 3.0, 2, 30, 27) - .5) * 55, 0, 1) * np.clip((spectral(S, 2.8, 1, 8, 28) - .5) * 6, 0, 1)
    lich = np.clip((spectral(S, 2.6, 4, 26, 24) - .64) * 14, 0, 1)
    h = .5 + (mid - .5) * .9 + (blot - .5) * .5 + (fine - .5) * .05 - crack * .45 + lich * .05
    col = mix(hexc('#d3b78e'), hexc('#a8936f'), np.clip((blot - .3) * 2, 0, 1)[..., None]) * (.9 + .2 * fine[..., None])
    col = mix(col, hexc('#9a9156'), np.clip((spectral(S, 2.8, 2, 14, 26) - .56) * 5, 0, 1)[..., None] * .5)
    col = mix(col, hexc('#cfa456'), lich[..., None] * .5)
    height_render('stone', h, col * (1 - .5 * crack[..., None]), .05, kuw=4, key=2.1, fill=.75)
if want('oldstone'):    # the big old walls: no two blocks the same, fitted by somebody patient
    N_ = 24; d1, d2, who = voronoi(N_, 47, relax=1, jitter_noise=.004, tall=1.5); r = np.random.default_rng(48); gap = d2 - d1; ch = (spectral(S, 2.0, 3, 60, 57) - .5) * .016
    wd = .003 + .009 * np.clip((spectral(S, 2.2, 2, 20, 59) - .3) * 2, 0, 1); e = np.clip((gap - wd * .35 + ch * .8) / wd, 0, 1); e = e * e * (3 - 2 * e); e2 = np.clip(gap / .055, 0, 1) ** .6; pal = np.array(L('#a8967a', '#93846a', '#b9a888', '#857a5e', '#a0886c', '#c4b494', '#928c6a')); lift = r.random(N_)
    grain = spectral(S, 1.5, 4, 340, 49); mid = spectral(S, 2.6, 4, 50, 50); blot = spectral(S, 2.8, 1, 12, 53); drip = spectral(S, 2.2, 2, 80, 58, aniso=(1, 6))
    crack = np.clip(1 - np.abs(spectral(S, 3.0, 2, 26, 54) - .5) * 80, 0, 1) * np.clip((spectral(S, 2.8, 1, 8, 55) - .53) * 7, 0, 1) * e
    pit = np.clip((spectral(S, 1.9, 8, 90, 60) - .60) * 9, 0, 1); h = e * (.34 + .26 * lift[who]) + e2 * .20 * e + (mid - .5) * .46 * e + (grain - .5) * .16 - crack * .2 - pit * .10 * e
    col = pal[r.integers(7, size=N_)][who] * (.70 + .58 * mid[..., None]) * (.74 + .52 * grain[..., None]) * (.78 + .26 * e2[..., None])
    col = col * (1 - .30 * np.clip((drip - .54) * 5, 0, 1))[..., None]; lich = np.clip((spectral(S, 2.6, 6, 34, 56) - .69) * 14, 0, 1); col = mix(col, hexc('#d0a65c'), lich[..., None] * .26); col = mix(col, hexc('#77713f'), np.clip((blot - .52) * 5, 0, 1)[..., None] * .5)
    col = mix(col, mix(hexc('#5f5036'), hexc('#7c7242'), np.clip((blot - .42) * 5, 0, 1)[..., None]), (1 - e)[..., None] * .70)
    hs = box(np.clip(h, 0, 1.4), 5); np.save(TEX + '/_oldstone_h.npy', down((hs - hs.min()) / (hs.max() - hs.min()), 2).astype(np.float32))          # oldstone.py carves the same joints into the walls
    height_render('oldstone', h, col * (1 - .5 * crack[..., None]), .062, kuw=3, key=2.3, fill=.85, fillc=(1, .9, .78))
if want('plaster'):
    grain = spectral(S, 1.8, 2, 300, 31); blot = spectral(S, 2.8, 1, 16, 32)
    height_render('plaster', .5 + (grain - .5) * .4 + (blot - .5) * .5, np.ones((S, S, 3)) * .72 * (.8 + .4 * blot[..., None]), .022, kuw=3, key=1.5, fill=.55, keyc=(1,1,1), fillc=(1,1,1))

# ------------------------------------------------------------ wood
def wood(seed, planks=1, knots=5, warp=.05):
    X, Y = np.meshgrid(np.arange(S) / S, np.arange(S) / S)         # grain runs along Y (v)
    r = np.random.default_rng(seed)
    w = (spectral(S, 2.6, 1, 10, seed, aniso=(1, 3)) - .5) * warp * 6
    u = X + w
    for _ in range(knots):
        kx, ky = r.random(2); dx = X - kx; dx -= np.round(dx); dy = Y - ky; dy -= np.round(dy)
        u = u + np.sign(dx) * .035 * np.exp(-((dx / .05) ** 2 + (dy / .11) ** 2))
    rings = .5 + .5 * np.sin(TAU * (np.round(9) * u + 1.5 * (spectral(S, 2, 1, 6, seed + 3, aniso=(1, 4)) - .5)))
    rings = rings ** 1.6
    fine = spectral(S, .9, 6, 380, seed + 5, aniso=(1, 14))
    streak = spectral(S, 1.4, 2, 120, seed + 6, aniso=(1, 9))
    return rings, fine, streak
if want('wood'):     # pale and neutral: painted by vertex colour
    ri, fi, st = wood(41)
    h = .5 + (ri - .5) * .35 + (fi - .5) * .6
    v = .62 + .22 * (ri - .5) + .5 * (fi - .5) + .35 * (st - .5)
    col = np.stack([v, v * .955, v * .88], -1)
    cr = np.clip((spectral(S, 1.1, 5, 200, 46, aniso=(1, 26)) - .69) * 14, 0, 1)
    height_render('wood', h - cr * .8, col * (1 - .65 * cr[..., None]), .022, kuw=3, brush=.8)
if want('bark'):
    ri, fi, st = wood(51, knots=3, warp=.12)
    rid = np.abs(spectral(S, 1.5, 3, 60, 52, aniso=(1, 5)) - .5) * 5; rid = np.clip(rid, 0, 1)
    col = mix(hexc('#4a3322'), hexc('#a07850'), rid[..., None]) * (.7 + .6 * fi[..., None])
    col = mix(col, hexc('#96904e'), np.clip((spectral(S, 2.2, 1, 30, 54) - .6) * 5, 0, 1)[..., None] * .6)
    height_render('bark', rid * .8 + fi * .3, col, .05, kuw=4)
if want('shingle'):
    X, Y = np.meshgrid(np.arange(S) / S, np.arange(S) / S); rows = 7; r = np.random.default_rng(7)
    h = np.zeros((S, S)); col = np.zeros((S, S, 3)); pal = np.array(L('#a3664a', '#8a5844', '#b87a54', '#7c5a4a', '#a87c58', '#8f7a56'))
    grain = spectral(S, 1.2, 3, 300, 72, aniso=(1, 5))
    for row in range(rows + 1):
        k = 6; off = r.random(); ws = r.uniform(.7, 1.3, k); ws = np.cumsum(ws / ws.sum()); y0 = (row % rows) / rows
        r2 = np.random.default_rng(100 + row % rows); ws = r2.uniform(.75, 1.25, k); ed = np.concatenate([[0], np.cumsum(ws / ws.sum())]); off = r2.random()
        x = (X - off) % 1; idx = np.clip(np.searchsorted(ed, x.ravel(), 'right') - 1, 0, k - 1).reshape(S, S)
        l = ed[idx]; w = ed[idx + 1] - l; t = (x - l) / w
        drop = r2.uniform(-.018, .018, k)[idx] + .03 * (2 * t - 1) ** 2 * -1
        yy = (Y - y0) % 1; ln = 1 / rows * 1.32 + drop
        inside = (yy < ln) & (t > .03) & (t < .97)
        z = .25 + .75 * yy / (1 / rows * 1.3) + r2.uniform(-.08, .08, k)[idx]
        hh = np.where(inside, z, 0); up = hh > h
        c = pal[r2.integers(6, size=k)][idx] * (.7 + .6 * grain[..., None]) * (1.15 - .45 * (1 - yy / (1 / rows * 1.3)))[..., None]
        col = np.where(up[..., None], c, col); h = np.maximum(h, hh)
    height_render('shingle', h + grain * .06, np.maximum(col, .01), .055, kuw=4, soft=.2)

# ------------------------------------------------------------ cloth: bright neutral, tinted per garment
def cloth_light(): return dict(soft=.6, key=2.2, fill=.9, keyc=(1, 1, 1), fillc=(1, 1, 1))
if want('felt'):
    im = np.full((S, S), .5); r = np.random.default_rng(61)
    acc = np.zeros((S, S))
    for i in range(5200):                       # individual curved fibres
        x, y = r.random(2) * S; a = r.random() * TAU; n = int(r.uniform(20, 90)); da = r.normal(0, .035)
        t = np.arange(n); aa = a + da * t; xs = (x + np.cumsum(np.cos(aa))).astype(int) % S; ys = (y + np.cumsum(np.sin(aa))).astype(int) % S
        np.add.at(acc, (ys, xs), r.choice([-1, 1]) * r.uniform(.5, 1))
    acc = box(acc, 1); acc = acc / acc.std()
    v = .78 + .055 * acc + .16 * (spectral(S, 2.2, 2, 40, 63) - .5) + .1 * (spectral(S, .8, 20, 400, 64) - .5)
    im = np.stack([v, v * .985, v * .965], -1); im = mix(im, kuwahara(im, 2), .5); finish('felt', im, tint_mean=.8)
if want('knit'):
    X, Y = np.meshgrid(np.arange(S) / S, np.arange(S) / S); nx, ny = 14, 18
    h = np.zeros((S, S))
    for oy in (-1, 0, 1):
        for s in (-1, 1):
            u = (X * nx) % 1 - .5; vv = (Y * ny) % 1 - .5 + oy
            cx = s * .24; dx = u - cx; dy = vv; a = s * .55
            p = dx * math.cos(a) + dy * math.sin(a) * .75; q = -dx * math.sin(a) + dy * math.cos(a)
            e = 1 - (p / .2) ** 2 - (q / .82) ** 2
            hh = np.sqrt(np.clip(e, 0, 1)) * (1 - .25 * vv)
            tw = .10 * np.sin((q * 26 + p * 18 * s)); h = np.maximum(h, hh * (.9 + tw))
    fz = spectral(S, .8, 10, 400, 71); v = .35 + .55 * h + .15 * (fz - .5) + .12 * (spectral(S, 2.4, 1, 20, 73) - .5)
    top = np.stack([v, v * .98, v * .95], -1)
    height_render('knit', h + fz * .12, top, .035, kuw=2, brush=.6, **cloth_light())
    from PIL import Image
    a = np.asarray(Image.open(TEX + '/knit.png')) / 255.; save_img(TEX + '/knit.png', a / a.mean() * .72)
if want('canvas'):
    X, Y = np.meshgrid(np.arange(S) / S, np.arange(S) / S); n = 64
    th = 1 + .25 * (spectral(S, 1.6, 1, 60, 81, aniso=(1, 12)) - .5) * 4; th2 = 1 + .25 * (spectral(S, 1.6, 1, 60, 82, aniso=(12, 1)) - .5) * 4
    a = np.abs(np.sin(math.pi * n * X)) * th; b = np.abs(np.sin(math.pi * n * Y)) * th2
    chk = ((np.floor(X * n) + np.floor(Y * n)) % 2)
    h = np.where(chk > 0, a * .8 + .2 * b, b * .8 + .2 * a)
    v = .55 + .35 * h + .2 * (spectral(S, 2.6, 1, 14, 83) - .5) + .1 * (spectral(S, 1, 10, 300, 84) - .5)
    im = np.stack([v, v * .98, v * .94], -1); im = mix(im, kuwahara(im, 2), .35); finish('canvas', im, tint_mean=.8)
if want('onion'):
    st = spectral(S, 1.5, 3, 160, 91, aniso=(1, 22)); fi = spectral(S, .8, 20, 400, 92, aniso=(1, 10)); bl = spectral(S, 2.6, 1, 10, 93)
    vein = np.clip((st - .58) * 7, 0, 1); peel = np.clip((spectral(S, 2.4, 1, 12, 94, aniso=(1, 2.2)) - .6) * 14, 0, 1)
    v = .74 + .4 * (st - .5) + .25 * (fi - .5) + .25 * (bl - .5) - .16 * vein
    im = np.stack([v, v * .93, v * .84], -1); im = mix(im, np.stack([v * .8, v * .68, v * .56], -1), peel[..., None] * .55)
    im = mix(im, kuwahara(im, 3), .7); finish('onion', im, tint_mean=.78)
if want('hair'):
    st = spectral(S, 1.1, 3, 260, 95, aniso=(1, 24)); b = spectral(S, 1.6, 2, 40, 96, aniso=(1, 14))
    v = .7 + .75 * (st - .5) + .5 * (b - .5); im = np.stack([v, v * .97, v * .94], -1); im = mix(im, kuwahara(im, 2), .6); finish('hair', im, tint_mean=.72)
if want('metal'):
    fi = spectral(S, .9, 5, 400, 101); bl = spectral(S, 2.5, 1, 24, 102); sc = np.clip((spectral(S, .9, 6, 300, 103, aniso=(1, 20)) - .66) * 8, 0, 1)
    v = .72 + .25 * (fi - .5) + .45 * (bl - .5) + .2 * sc; pat = np.clip((bl - .55) * 5, 0, 1)
    im = np.stack([v, v * .97, v * .92], -1); im = mix(im, np.stack([v * .62, v * .74, v * .68], -1), pat[..., None] * .5)
    im = mix(im, kuwahara(im, 3), .7); finish('metal', im, tint_mean=.76)
if want('clay'):
    fi = spectral(S, 1.0, 5, 400, 111); bl = spectral(S, 2.5, 1, 14, 112); salt = np.clip((spectral(S, 2.0, 2, 50, 113) - .58) * 6, 0, 1)
    v = .74 + .2 * (fi - .5) + .35 * (bl - .5); im = np.stack([v, v * .97, v * .94], -1); im = mix(im, np.ones(3) * .98, salt[..., None] * .35)
    im = mix(im, kuwahara(im, 4), .8); finish('clay', im, tint_mean=.78)

# ------------------------------------------------------------ cut-out cards (alpha)
def card(name, build, w=512, h=512, scale=1.0, kuw=2):
    s = top_scene(soft=.5, key=2.2, fill=1.0); s.render.film_transparent = True
    build(vcol_material(translucent=.3))
    im = render_to_array(RAW, w * 2, h * 2, 32, True)
    a = im[..., 3:]; pre = im[..., :3] * a; w8 = a.copy(); c = pre
    for r in (1, 2, 4, 8, 16, 32):              # bleed colour outward so edges never fringe
        bw = box(w8, r); bc = box(c, r); m = (w8 < .02); c = np.where(m, bc, c); w8 = np.where(m, bw, w8)
    rgb = c / np.maximum(w8, 1e-4); rgb = mix(rgb, kuwahara(rgb, kuw), .8)
    out = down(np.concatenate([rgb, a], -1), 2); save_img(TEX + '/' + name + '.png', out); print('CARD', name)
if want('c_leaves'):
    def b(m):
        rng = np.random.default_rng(14)
        def wgt(p): return 1.0 if math.hypot(p[0] - .5, p[1] - .5) + .08 * math.sin(7 * math.atan2(p[1] - .5, p[0] - .5)) < .36 else 0
        add_leafset('l', leaves(rng, 1100, .085, L(*HEDGE), (-.12, 0), .7, False, weight=wgt), m)
        add_leafset('h', leaves(rng, 90, .075, L('#c2a75a', '#b98a4a', '#a9a058'), (0, .02), .6, False, weight=wgt), m)
    card('c_leaves', b)
if want('c_grass'):
    def b(m):
        rng = np.random.default_rng(15); V, F, C = [], [], []; k = 0; cols = L('#a98f42', '#c0a04c', '#8a8038', '#d6b75f', '#97803a')
        for i in range(95):
            x = .5 + rng.normal(0, .15); L0 = rng.uniform(.35, .92) * (1 - abs(x - .5) * 1.1); bend = (x - .5) * 1.1 + rng.normal(0, .18); w = rng.uniform(.010, .019); c = cols[rng.integers(5)] * rng.uniform(.8, 1.3); z = rng.uniform(-.05, .05)
            for j in range(7):
                t = j / 6; px = x + bend * t * t * L0; py = -.01 + L0 * t * (1 - .12 * abs(bend) * t); ww = w * (1 - t) ** .7
                V += [(px - ww, py, z), (px + ww, py, z + .01)]; C += [c * (.45 + .9 * t)] * 2
                if j: F.append((k + 2 * j - 2, k + 2 * j - 1, k + 2 * j + 1, k + 2 * j))
            k += 14
        mesh_obj('g', V, F, C, mat=m)
    card('c_grass', b)
def flower_card(name, seed, cols, kind):
    def b(m):
        rng = np.random.default_rng(seed); V, F, C = [], [], []; k = 0
        def quadstrip(pts, w, c0, c1):
            nonlocal k
            n = len(pts)
            for j, (px, py, z) in enumerate(pts):
                t = j / (n - 1); V.extend([(px - w * (1 - .6 * t), py, z), (px + w * (1 - .6 * t), py, z + .004)]); C.extend([mix(c0, c1, t)] * 2)
                if j: F.append((k + 2 * j - 2, k + 2 * j - 1, k + 2 * j + 1, k + 2 * j))
            k += 2 * n
        def blob(x, y, z, r, c, n=8, sq=1.):
            nonlocal k
            V.append((x, y, z + r * .5)); C.append(c * 1.25)
            for j in range(n): V.append((x + math.cos(TAU * j / n) * r, y + math.sin(TAU * j / n) * r * sq, z)); C.append(c * (.6 + .3 * (j % 2)))
            F.extend([(k, k + 1 + j, k + 1 + (j + 1) % n) for j in range(n)]); k += n + 1
        for i in range(9 if kind == 'fox' else 13):
            x0 = .5 + rng.normal(0, .13); H = rng.uniform(.5, .93); be = rng.normal(0, .12); z = rng.uniform(-.05, .05)
            pts = [(x0 + be * t * t, H * t, z) for t in np.linspace(0, 1, 8)]; quadstrip(pts, .007, hexc('#6b6030'), hexc('#a9964a'))
            c = np.asarray(cols[rng.integers(len(cols))])
            if kind == 'fox':
                for t in np.linspace(.42, 1, 13):
                    s = -1 if rng.random() < .5 else 1; r = .034 * (1.25 - t * .8); blob(x0 + be * t * t + s * r * .7, H * t, z + .02, r, c * rng.uniform(.8, 1.2), 7, 1.25)
            else:
                blob(x0 + be, H, z + .03, rng.uniform(.03, .055), c, 9); blob(x0 + be, H, z + .06, .015, hexc('#f0cf8a'), 7)
            for _ in range(3):
                t = rng.uniform(.05, .4); s = rng.choice([-1, 1]); quadstrip([(x0 + be * t * t + s * q * .11, H * t + .09 * math.sin(q * 2.2), z) for q in np.linspace(0, 1, 5)], .012, hexc('#6b6430'), hexc('#a59a4a'))
        mesh_obj('f', V, F, C, mat=m)
    card(name, b)
if want('c_fox'): flower_card('c_fox', 16, L('#C87591', '#d98fa0', '#a7628c', '#e3a08c'), 'fox')
if want('c_daisy'): flower_card('c_daisy', 17, L('#F3D9B5', '#F3B77D', '#e8c9c0', '#d98fa0'), 'daisy')

if want('c_straw'):        # tall dry grass with heavy heads: taller than sense, and it whispers
    def b(m):
        rng = np.random.default_rng(18); V, F, C = [], [], []; k = 0; cols = L('#d9b565', '#c79b4c', '#e6c981', '#b0843c', '#a99148')
        for i in range(74):
            x = .5 + rng.normal(0, .12); L0 = rng.uniform(.5, .97); bend = (x - .5) * .9 + rng.normal(0, .13); w = rng.uniform(.0035, .007); c = cols[rng.integers(5)] * rng.uniform(.8, 1.2); z = rng.uniform(-.05, .05); head = rng.random() < .62
            for j in range(10):
                t = j / 9; px = x + bend * t * t * L0; py = -.01 + L0 * t * (1 - .1 * abs(bend) * t); ww = w * (1 - .75 * t) + (.013 * math.sin(math.pi * min(1, max(0, (t - .72) / .28))) if head else 0)
                V += [(px - ww, py, z), (px + ww, py, z + .01)]; C += [c * (.42 + .85 * t)] * 2
                if j: F.append((k + 2 * j - 2, k + 2 * j - 1, k + 2 * j + 1, k + 2 * j))
            k += 20
        mesh_obj('g', V, F, C, mat=m)
    card('c_straw', b)
if want('c_bloom'):        # small pale flowers on bare stems, for climbing old walls
    def b(m):
        rng = np.random.default_rng(19); V, F, C = [], [], []; k = 0; stem = hexc('#6d4c30')
        def strip(pts, w0, w1):
            nonlocal k
            for j, p in enumerate(pts):
                t = j / (len(pts) - 1); d = np.subtract(pts[min(j + 1, len(pts) - 1)], pts[max(j - 1, 0)]); d = d / (np.hypot(*d) + 1e-9); w = w0 + (w1 - w0) * t; V.extend([(p[0] - d[1] * w, p[1] + d[0] * w, 0), (p[0] + d[1] * w, p[1] - d[0] * w, .006)]); C.extend([stem * (.8 + .6 * t)] * 2)
                if j: F.append((k + 2 * j - 2, k + 2 * j - 1, k + 2 * j + 1, k + 2 * j))
            k += 2 * len(pts)
        def flower(x, y, r):
            nonlocal k
            c = L('#ffe9d2', '#f8cdb4', '#f3b3a0', '#fff3df')[rng.integers(4)]; a0 = rng.uniform(0, TAU)
            for q in range(5):
                a = a0 + TAU * q / 5; V.extend([(x, y, .03)] + [(x + math.cos(a + b_) * r * l, y + math.sin(a + b_) * r * l, .03 + z) for b_, l, z in ((-.48, .62, .01), (-.24, 1, .02), (.24, 1, .02), (.48, .62, .01))]); C.extend([c * .72] + [c * 1.08] * 4); F.extend([(k, k + 1, k + 2, k + 2), (k, k + 2, k + 3, k + 3), (k, k + 3, k + 4, k + 4)]); k += 5
            V.append((x, y, .055)); C.append(hexc('#e8a83c')); n = 6
            for j in range(n): V.append((x + math.cos(TAU * j / n) * r * .2, y + math.sin(TAU * j / n) * r * .2, .045)); C.append(hexc('#c97a2c'))
            F.extend([(k, k + 1 + j, k + 1 + (j + 1) % n, k + 1 + (j + 1) % n) for j in range(n)]); k += n + 1
        def twig(x, y, a, L0, w, d):
            pts = [(x, y)]
            for _ in range(8): a += rng.normal(0, .22); x += math.cos(a) * L0 / 8; y += math.sin(a) * L0 / 8; pts.append((min(.96, max(.04, x)), min(.96, max(.02, y))))
            strip(pts, w, w * .45)
            for p in pts[3:]:
                if rng.random() < .55: flower(p[0] + rng.normal(0, .02), p[1] + rng.normal(0, .02), rng.uniform(.022, .042))
            if d:
                for p in pts[2:7:2]: twig(*p, a + rng.choice([-1, 1]) * rng.uniform(.5, 1.1), L0 * .55, w * .6, d - 1)
        for x, a in ((.5, 1.57), (.47, 2.1), (.53, 1.0)): twig(x, .0, a, .85, .0085, 2)
        mesh_obj('g', V, F, C, mat=m)
    card('c_bloom', b)

# ------------------------------------------------------------ painted glass eyes (Nell's are in face.py)
def eye(name, scl, scl2, i1, i2, pup, ri, rp, stretch=1.0, seed=1):
    n = 512; Y, X = np.meshgrid(np.linspace(1, -1, n), np.linspace(-1, 1, n), indexing='ij'); r = np.hypot(X, Y); a = np.arctan2(Y, X); rg = np.random.default_rng(seed)
    ph = rg.uniform(0, TAU, 24); fib = sum(np.sin(a * k + ph[k] + 2 * r) / (1 + .08 * k) for k in range(5, 24)) / 8
    im = mix(hexc(scl), hexc(scl2), np.clip(r, 0, 1)[..., None] ** 2)
    vn = np.clip(np.abs(spectral(n, 1.6, 3, 40, seed + 4) - .5) * 30, 0, 1); im = im * (1 - .18 * (1 - vn) * np.clip(r * 2 - .7, 0, 1))[..., None] ** np.array([.4, 1, 1])
    t = np.clip(r / ri, 0, 1); c = mix(hexc(i1), hexc(i2), np.clip(t * 1.1 + fib * .35, 0, 1)[..., None]) * (1.15 - .6 * np.clip((t - .72) / .28, 0, 1))[..., None]
    ed = lambda d, s: np.clip(.5 - d / s, 0, 1)[..., None]
    im = mix(im, c, ed(r - ri, .025)); im = mix(im, hexc(pup), ed(np.hypot(X / stretch, Y) - rp, .03))
    im = srgb(im); im = kuwahara(im, 3); save_img(os.path.join(TEX, name + '.png'), down(im, 2)); print('TEX', name)
if want('eyes'):
    eye('eye_crew', '#f8e7ac', '#c9964f', '#d98a3a', '#7a3a22', '#180d10', .56, .19, 1.75, 5)
    eye('eye_misc', '#f3efdc', '#a9b8a4', '#7fb3a8', '#2b4f58', '#10151c', .54, .24, 1.0, 9)
    eye('eye_soft', '#f3e6cf', '#c4a284', '#8a5530', '#46261a', '#130a08', .70, .36, 1.0, 12)          # kind ones: mostly pupil
    eye('eye_bird', '#f7dc8a', '#d08a3a', '#f0b548', '#b0521f', '#140c0c', .74, .33, 1.0, 21)          # round, orange, and offended
    eye('eye_old', '#f4ead2', '#b7a98e', '#9cb2a0', '#4f6660', '#141414', .56, .22, 1.0, 31)          # pale with reading

# ------------------------------------------------------------ autumn: the polite trees
BL = L('#f7c795', '#efa583', '#df8a72', '#f4bca6', '#d9805a', '#fbdfb4')
if want('blossom'):
    rng = np.random.default_rng(24); top_scene(soft=.5, key=2.3, fill=1.0); m = vcol_material(translucent=.3)
    mesh_obj('bg', [(-1, -1, -.2), (2, -1, -.2), (2, 2, -.2), (-1, 2, -.2)], [(0, 1, 2, 3)], [hexc('#6e3a30')] * 4, mat=m)
    add_leafset('l', leaves(rng, 3600, .075, BL, (-.16, 0), .65, aspect=.7), m); im = render_to_array(RAW, S, S, 32); finish('blossom', kuwahara(im, 3))
if want('c_blossom'):
    def b(m):
        rng = np.random.default_rng(25)
        def wgt(p): return 1.0 if math.hypot(p[0] - .5, p[1] - .5) + .09 * math.sin(6 * math.atan2(p[1] - .5, p[0] - .5)) < .36 else 0
        add_leafset('l', leaves(rng, 900, .1, BL, (-.12, 0), .7, False, weight=wgt, aspect=.7), m)
    card('c_blossom', b)

# ------------------------------------------------------------ towns and rooms
def courses(rows, per, seed, stagger=.5, warp=.010, jog=.05):
    """rows of blocks. returns distance to the nearest joint (0..1 of the tile), an id per block, and where we are inside it"""
    X, Y = np.meshgrid(np.arange(S) / S, np.arange(S) / S); r = np.random.default_rng(seed); wx = (spectral(S, 2.2, 2, 50, seed + 1) - .5) * warp; wy = (spectral(S, 2.2, 2, 50, seed + 2) - .5) * warp
    v = (Y + wy) * rows; row = np.floor(v).astype(int) % rows; u = (X + wx) * per + (row % 2) * stagger + r.normal(0, jog, rows)[row]; k = np.floor(u).astype(int) % per; fu, fv = u % 1, v % 1
    return np.minimum(np.minimum(fu, 1 - fu) / per, np.minimum(fv, 1 - fv) / rows), row * per + k, fu, fv
step_ = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
if want('brick'):          # a tile is 1.2 m. pale enough to be painted red, or yellow
    d, who, fu, fv = courses(16, 6, 201); r = np.random.default_rng(202); grain = spectral(S, 1.3, 4, 340, 203); blot = spectral(S, 2.6, 1, 16, 204); e = step_(.0025, .0075, d + (grain - .5) * .006); pal = np.array(L('#d2ad92', '#c09a80', '#dcbca2', '#b28b74', '#cfa283', '#c7a998')); N_ = 96
    burnt = (r.random(N_) < .07)[who]; col = pal[r.integers(6, size=N_)][who] * (.78 + .40 * grain[..., None]) * (.82 + .34 * blot[..., None]); col = np.where(burnt[..., None], col * .62, col); mortar = hexc('#cdbda4') * (.70 + .5 * grain[..., None]); chipd = np.clip((spectral(S, 1.9, 10, 90, 205) - .66) * 9, 0, 1)
    height_render('brick', e * (.62 + .2 * r.random(N_)[who]) + (grain - .5) * .16 - chipd * .22 * e, mix(mortar, col, e[..., None]), .020, kuw=3, key=2.0, fill=.8, keyc=(1, .96, .9), fillc=(1, .95, .9))
if want('boards'):         # a tile is 1 m: five boards, run lengthways up the picture
    X, Y = np.meshgrid(np.arange(S) / S, np.arange(S) / S); r = np.random.default_rng(211); n = 5; ri, fi, st = wood(212); k = np.floor(X * n).astype(int) % n; fu = (X * n) % 1; cut = r.random(n)[k]; dy = np.abs(((Y - cut + .5) % 1) - .5); who = k * 2
    sh = r.integers(0, S, n * 2)[who]; iy = (np.arange(S)[:, None] + sh) % S; ix = np.arange(S)[None].repeat(S, 0); ri, fi, st = ri[iy, ix], fi[iy, ix], st[iy, ix]; d = np.minimum(np.minimum(fu, 1 - fu) / n, dy); e = step_(.0015, .006, d); v = .60 + .20 * (ri - .5) + .46 * (fi - .5) + .30 * (st - .5); wear = spectral(S, 2.6, 1, 10, 213)
    col = np.stack([v, v * .93, v * .84], -1) * r.uniform(.80, 1.14, n * 2)[who][..., None] * (.82 + .36 * wear[..., None]); nail = np.exp(-(((fu - .22) / n) ** 2 + (dy - .025) ** 2) / .0045 ** 2) + np.exp(-(((fu - .78) / n) ** 2 + (dy - .025) ** 2) / .0045 ** 2); col = mix(col, np.ones(3) * .10, np.clip(nail, 0, 1)[..., None] * .8)
    height_render('boards', e * (.6 + .25 * r.random(n * 2)[who]) + (fi - .5) * .18 + (ri - .5) * .1, mix(np.array([.055, .035, .025]), col, e[..., None]), .016, kuw=3, brush=.8, key=2.0, fill=.8, keyc=(1, .97, .92), fillc=(1, .96, .9))
if want('paper'):          # wallpaper: eight stripes and a sprig, put up by somebody's grandmother and never regretted
    X, Y = np.meshgrid(np.arange(S) / S, np.arange(S) / S); n = 8; w = (spectral(S, 2.4, 1, 30, 221) - .5) * .006; fu = ((X + w) * n) % 1; k = np.floor((X + w) * n).astype(int) % n; stripe = (k % 2).astype(float); v = np.where(stripe > 0, .80, .72); line = np.exp(-(np.minimum(fu, 1 - fu) / .035) ** 2); im = np.stack([v, v * .985, v * .94], -1); im = mix(im, np.array([.60, .50, .38]), (line * .5)[..., None])
    rows = 6; fv = ((Y + w) * rows + (k // 2 % 2) * .5) % 1; x = (fu - .5) / n; y = (fv - .5) / rows; on = stripe > 0; a = np.arctan2(y + .012, x); rr = np.hypot(x, y + .012); pet = rr < .021 * (.72 + .28 * np.cos(a * 5)); eye_ = rr < .007; stem = (np.abs(x + .006 * np.sin(y * 90)) < .0022) & (y > .004) & (y < .062); lf = (((x - .013) * .8 + (y - .034) * .6) ** 2 / .013 ** 2 + ((y - .034) * .8 - (x - .013) * .6) ** 2 / .0055 ** 2 < 1) | (((x + .013) * .8 - (y - .044) * .6) ** 2 / .013 ** 2 + ((y - .044) * .8 + (x + .013) * .6) ** 2 / .0055 ** 2 < 1)
    fade = .55 + .6 * spectral(S, 2.2, 1, 40, 222); put_ = lambda im, m, c, q=.85: mix(im, hexc(c) * .9, (np.clip(box((m & on).astype(float), 1), 0, 1) * q * fade)[..., None]); im = put_(im, stem | lf, '#8f9a62'); im = put_(im, pet, '#d8846c'); im = put_(im, eye_, '#f2c56a'); foxed = np.clip((spectral(S, 2.6, 1, 18, 223) - .55) * 3, 0, 1); im = im * (1 - foxed[..., None] * [.05, .10, .19]) * (.90 + .2 * spectral(S, 2.6, 1, 14, 224)[..., None]); im = mix(im, kuwahara(im, 2), .6); finish('paper', im)
if want('tile'):           # glazed, eight to the metre, one or two of them put back in the wrong way round
    d, who, fu, fv = courses(8, 8, 231, 0., .003, 0.); r = np.random.default_rng(232); grain = spectral(S, 1.8, 2, 200, 233); e = step_(.002, .006, d); N_ = 64; v = (.70 + .16 * r.random(N_)[who]) * (.92 + .16 * grain); shine = np.clip(1 - np.abs((fu + fv * .55) - .62 - .1 * r.random(N_)[who]) * 9, 0, 1) * .16; col = np.stack([v, v * .985, v * .95], -1) + shine[..., None]
    height_render('tile', e * (.8 + .1 * r.random(N_)[who]) + (grain - .5) * .04, mix(np.array([.30, .25, .20]), col, e[..., None]), .010, kuw=2, key=1.8, fill=.8, keyc=(1, 1, 1), fillc=(1, 1, 1))
if want('cobble'):         # a tile is 1.6 m of yard, and it has been a wet week
    N_ = 84; d1, d2, who = voronoi(N_, 241, relax=2, jitter_noise=.006); gap = d2 - d1; r = np.random.default_rng(242); grain = spectral(S, 1.5, 3, 300, 243); blot = spectral(S, 2.5, 1, 14, 244); e = step_(.003, .016, gap + (grain - .5) * .008); dome = np.clip(gap / .07, 0, 1) ** .5; pal = np.array(L('#a8937a', '#94806a', '#b8a48a', '#86745e', '#9d8a78', '#a58668'))
    col = pal[r.integers(6, size=N_)][who] * (.66 + .5 * grain[..., None]) * (.8 + .4 * blot[..., None]) * (.72 + .36 * dome[..., None]); dirt = mix(hexc('#6b5136'), hexc('#7d7040'), np.clip((blot - .45) * 5, 0, 1)[..., None]) * (.5 + .8 * grain[..., None]); height_render('cobble', e * (.35 + .55 * dome + .2 * r.random(N_)[who]) + (grain - .5) * .10, mix(dirt, col, e[..., None]), .050, kuw=4, key=2.3, fill=.8, fillc=(1, .92, .82))
if want('slabs'):          # pavement. a tile is 1.8 m; the cracks are for not stepping on
    d, who, fu, fv = courses(3, 2, 251, .5, .008, .06); r = np.random.default_rng(252); grain = spectral(S, 1.3, 3, 340, 253); blot = spectral(S, 2.6, 1, 14, 254); crack = np.clip(1 - np.abs(spectral(S, 3., 2, 24, 255) - .5) * 90, 0, 1) * np.clip((spectral(S, 2.8, 1, 8, 256) - .54) * 8, 0, 1); e = step_(.002, .008, d + (grain - .5) * .006); pal = np.array(L('#c4b097', '#b5a088', '#cfbda4', '#aa957e')); N_ = 6
    col = pal[r.integers(4, size=N_)][who] * (.78 + .4 * grain[..., None]) * (.78 + .44 * blot[..., None]) * (1 - .5 * crack[..., None]); weed = mix(hexc('#5c4a34'), hexc('#7c7a40'), np.clip((blot - .42) * 6, 0, 1)[..., None]) * (.6 + .8 * grain[..., None]); height_render('slabs', e * (.6 + .3 * r.random(N_)[who]) + (grain - .5) * .12 - crack * .2, mix(weed, col, e[..., None]), .022, kuw=4, key=2.1, fill=.8, fillc=(1, .94, .86))
if want('glass'):          # bottles and panes: mostly what is reflected in them
    X, Y = np.meshgrid(np.arange(S) / S, np.arange(S) / S); st = spectral(S, 1.8, 1, 40, 261, aniso=(1, 9)); bl = spectral(S, 2.6, 1, 18, 262); v = .52 + .5 * (st - .5) + .4 * (bl - .5)
    for x0, w_, a_ in ((.17, .020, .75), (.23, .008, .45), (.66, .034, .55), (.84, .010, .35)): v = v + a_ * np.exp(-((X - x0 + .02 * np.sin(Y * TAU + x0 * 9)) / w_) ** 2) * (.55 + .45 * np.sin(Y * TAU * 2 + x0 * 20))
    im = np.stack([v, v * .985, v * .94], -1); im = mix(im, kuwahara(np.clip(im, 0, 1.4), 3), .7); finish('glass', np.clip(im, .03, 1))

if os.path.exists(RAW): os.remove(RAW)
