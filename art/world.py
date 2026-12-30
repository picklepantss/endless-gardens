"""The Endless Gardens, first corner. Plan coordinates: x east, y north, z up, metres. Nell is 1.46 tall."""
import json, time, signs
from oldstone import *
QUICK = os.environ.get('QUICK'); T0 = time.time()
def log(*a): print(f'[{time.time()-T0:6.1f}s]', *a, flush=True)
reset(); K = Kit(); UVS = signs.build()
WOODC, TEAL, CREAM, ROSE, BUT, TERRA, MOSS = [hexc(h) for h in ('#a8805c', '#6f8c72', '#ecd9b0', '#cc7468', '#f3cf8c', '#c8714d', '#8f8c50')]
GREY, IRON, BRASS, INK = hexc('#a08c70'), hexc('#54463a'), hexc('#e0a844'), hexc('#20130c'); STONE = np.array([1.0, .97, .94])
SUN_AZ, SUN_EL = math.radians(-14), math.radians(25)
TOSUN = np.array([math.sin(SUN_AZ) * math.cos(SUN_EL), math.cos(SUN_AZ) * math.cos(SUN_EL), math.sin(SUN_EL)])
import oldstone; rnd = np.random.default_rng(77); O = Old(K, rnd); wall, spire, hole = O.wall, O.spire, O.hole; SILVER = hexc('#c2ae8c')
def sign(g, n, c, w, h, right, up, back=WOODC, off=.012, frame=True):
    """lettered board; right/up are unit vectors as seen by the reader"""
    r, u = unit(right), unit(up); nrm = np.cross(r, u); c = np.array(c, float); (a, b, c2, d) = UVS[n]
    if frame: K.add(g, plank(c - r * (w / 2 + .02), c + r * (w / 2 + .02), h + .04, .022, nrm, back), 'wood')
    p = [c + r * sx * w / 2 + u * sy * h / 2 + nrm * off for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; K.add(g, quad(p, (1, 1, 1), ((a, b), (c2, b), (c2, d), (a, d))), 'signs')

# =================================================================== ground
PATHS = [([(0, -31), (0, -29), (.3, -22), (-.5, -14), (-1.6, -7), (-2, -1), (-2, 6)], 1.35), ([(-1.5, -5.2), (2, -3.2), (5.2, -1.7), (7.6, .1)], 1.05),
         ([(-.6, -14.2), (4, -17), (7.5, -19), (13, -19.4), (17.4, -17.2), (18.2, -12.5), (16.6, -7), (14.6, -2.6), (12.6, 1.2), (11.3, 3.6)], 1.0),
         ([(-2, 5.5), (0, 8.6), (3.4, 8.2), (5.1, 6.2), (5.1, 3.4)], 1.05), ([(-2, 5), (-3.4, 10), (-3.5, 16)], 1.05)]
POND = (12.3, -13.2, 4.2, 3.4)
def seg_dist(P, pts):
    d = np.full(P.shape[:-1], 1e9)
    for a, b in zip(pts[:-1], pts[1:]):
        a = np.array(a, float); ab = np.array(b, float) - a; t = np.clip((P - a) @ ab / (ab @ ab), 0, 1); d = np.minimum(d, np.linalg.norm(P - a - t[..., None] * ab, axis=-1))
    return d
def path_d(P): return np.min([seg_dist(P, p) - w for p, w in PATHS], 0)
def pond_d(P): return (np.hypot((P[..., 0] - POND[0]) / POND[2], (P[..., 1] - POND[1]) / POND[3]) - 1) * 3.6
def gh(x, y):
    P = np.stack(np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)), -1); q = np.concatenate([P, np.zeros((*P.shape[:-1], 1))], -1)
    d = path_d(P); lawn = np.clip(d / 1.6, 0, 1); h = lawn * (.10 + .10 * n3(q, .35, 2)) + .015 * n3(q, 1.3, 5)
    pd = pond_d(P); h = h * np.clip((pd - .3) / 1.5, 0, 1); return np.where(pd < .1, -.75 * np.clip((.1 - pd) / .7, 0, 1), h)
X0, X1, Y0, Y1 = -23, 25, -37, 23
WELL = np.array([-1.75, 19.0])                                          # on the terrace: the top of a stair
def ground():
    st = .5; nx, ny = int((X1 - X0) / st) + 1, int((Y1 - Y0) / st) + 1; X, Y = np.meshgrid(np.linspace(X0, X1, nx), np.linspace(Y0, Y1, ny)); Z = gh(X, Y)
    V = np.stack([X, Y, Z], -1).reshape(-1, 3); idx = np.arange(nx * ny).reshape(ny, nx); F = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); F = F[np.hypot(*(V[F].mean(1)[:, :2] - WELL).T) > 1.]
    o = fast_mesh('ground', V, F, np.tile([.34, .27, .15], (len(V), 1)), True); me = o.data; uv = np.stack([(V[:, 0] - X0) / (X1 - X0), (V[:, 1] - Y0) / (Y1 - Y0)], -1)
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', uv[F.ravel()].ravel().astype(np.float32)); return o, dict(x0=X0, y0=Y0, st=st, nx=nx, ny=ny, h=[round(float(z), 3) for z in Z.ravel()])

# =================================================================== hedges and the people in them
def window(a, b, thick, s, z, w=1.0, h=1.15, g='st_win', lit=True, tint=TEAL, shut=True, box=True, i=None, side=1, round_top=True):
    """a real window let into a hedge. i = index for windows somebody may answer"""
    o, d, n, L = frame2(a, b); n = n * side; d3 = np.array([*d, 0]) * side; n3_ = np.array([*n, 0]); c = np.array([*(o + frame2(a, b)[1] * s + n * (thick / 2 + .21)), z]); up = np.array([0, 0, 1.])
    r = -d3                                                       # reader's right when facing the hedge
    P = lambda x, y, q=0: c + r * x + up * y + n3_ * q
    lp = 'g_lamp' if lit else 'st_dark'; K.group('g_lamp', light='none')
    if lit: K.add(lp, facing(grid_on(P(-w / 2, -h / 2, -.03), r * w, up * h, 5, 5, lambda u, v: BUT * (1.35 - .5 * abs(u - .5) - .55 * (1 - v)) * np.array([1.15, .95, .75])), n3_), 'lamp')
    else: K.add(lp, facing(grid_on(P(-w / 2, -h / 2, -.03), r * w, up * h, 2, 2, hexc('#3a2618')), n3_), 'plaster')
    if lit and i is None:                                         # a curtain, half drawn
        cs = rnd.choice([-1, 1]); cc = [ROSE, hexc('#b9a05c'), hexc('#d98a55'), hexc('#a86a4c')][rnd.integers(4)]
        K.add(g, facing(sheet(lambda u, v: P(cs * (w / 2 - .02 - u * w * .36 * (1 - .4 * math.sin(v * 2.2))), h / 2 - v * h, .0 + .02 * math.sin(u * 22)), 9, 4, cc, (.8, .9)), n3_), 'canvas')
    f = .10; T = tint
    for x in (-1, 1): K.add(g, plank(P(x * (w / 2 + f / 2), -h / 2 - f, -.02), P(x * (w / 2 + f / 2), h / 2 + f, -.02), f, .24, n3_, T), 'wood')
    K.add(g, plank(P(-w / 2 - f, h / 2 + f / 2, -.01), P(w / 2 + f, h / 2 + f / 2, -.01), f, .26, n3_, T), 'wood')
    K.add(g, plank(P(-w / 2 - f * 1.7, -h / 2 - f / 2, .08), P(w / 2 + f * 1.7, -h / 2 - f / 2, .08), .26, .07, up, T * 1.05), 'wood')
    if i is None:
        K.add(g, plank(P(0, -h / 2, .01), P(0, h / 2, .01), .04, .04, n3_, T), 'wood'); K.add(g, plank(P(-w / 2, h * .08, .01), P(w / 2, h * .08, .01), .04, .04, n3_, T), 'wood')
    K.add(g, plank(P(-w / 2 - .2, h / 2 + f + .10, .16), P(w / 2 + .2, h / 2 + f + .10, .16), .42, .04, unit(up + n3_ * .7), hexc('#9a6248')), 'wood')          # little rain hood
    if shut:
        sc = mix(T, ROSE, .75) if rnd.random() < .5 else T * .9
        for x in (-1, 1):
            hg = P(x * (w / 2 + f), 0, .10); ang = .32 if i is None else .5
            if i is not None: gg = K.group(f'shut_{i}_{"L" if x < 0 else "R"}', hg, extras=dict(side=int(x)))
            else: gg = g
            dr = unit(r * x * math.cos(ang) + n3_ * math.sin(ang))
            for q in range(3): K.add(gg, plank(hg + dr * (w / 2) * (q + .5) / 3 + up * (-h / 2 - .02), hg + dr * (w / 2) * (q + .5) / 3 + up * (h / 2 + .02), w / 6 - .008, .035, np.cross(dr, up), sc), 'wood')
            for y in (-.3, .3): K.add(gg, plank(hg + up * y * h + np.cross(dr, up) * .03, hg + dr * w / 2 + up * y * h + np.cross(dr, up) * .03, .08, .025, np.cross(dr, up), sc * .85), 'wood')
    if box:
        y = -h / 2 - .30; K.add(g, plank(P(-w / 2, y, .24), P(w / 2, y, .24), .24, .26, up, TERRA), 'clay')
        for q in range(3): K.card(['c_fox', 'c_daisy', 'c_leaves'][rnd.integers(3)], P((q - 1) * w * .3, y + .06, .26), .6, .62, math.atan2(d[1], d[0]) + rnd.normal(0, .3))
    if i is not None: K.anchors.setdefault('windows', []).append(dict(i=i, p=P(0, -h / 2, 0).tolist(), n=[*n.tolist(), 0], w=w, h=h))
def hedge(a, b, thick, h, name='st_hedge', z0=0., cards=.9, solid=True, seed=None, mat='hedge', shadow=True, windows=None, skip=(), cell=.6, rnd_=.35, climb=False, **kw):
    seed = seed if seed is not None else int(rnd.integers(999)); g = name if shadow else name + '_ns'; K.group(g, shadow=shadow)
    K.add(g, hedge_box(a, b, z0, z0 + h, thick, cell, rnd_, seed=seed, skip=skip), mat, True); o, d, n, L = frame2(a, b); c = o + d * L / 2
    if solid: K.box(c[0], c[1], L / 2 - .02, thick / 2, math.atan2(d[1], d[0]), -1, z0 + h, 'hedge', **kw)
    # leaves break the clipped edge. more on the top line, fewer on the face
    def crd(s, t, z, face, sc=1.): 
        p = o + d * s + n * t; K.card('c_leaves', (p[0], p[1], z), rnd.uniform(.75, 1.25) * sc, rnd.uniform(.7, 1.15) * sc, face, tint=np.array([1, 1, 1]) * rnd.uniform(.85, 1.2), sway=.5)
    ang = math.atan2(d[1], d[0]); top = min(z0 + h, 99)
    for _ in range(int(L * 2.2 * cards)):
        s = rnd.uniform(0, L); sd = rnd.choice([-1, 1]); crd(s, sd * (thick / 2 - .15), top - .42, ang + rnd.normal(0, .5))
    for _ in range(int(L * min(h, 4) * .42 * cards)):
        s = rnd.uniform(0, L); sd = rnd.choice([-1, 1]); crd(s, sd * (thick / 2 + .02), z0 + rnd.uniform(.1, min(h, 4.5)) - .3, ang + math.pi / 2 + rnd.normal(0, .55), .75)
def holes(a, b, thick, h, side=1, z0=2.6, seed=0, dens=.42, step=2.7, storey=2.1, lit=.62):
    """small crooked openings up an old wall. some have a candle in, some have somebody"""
    r = np.random.default_rng(seed); L = frame2(a, b)[3]; z = z0
    while z < h - 1.3:
        for q in np.arange(step * .5, L - .6, step):
            if r.random() < dens: w = r.uniform(.42, .72); hole(a, b, thick, q + r.normal(0, .45), z + r.normal(0, .35), side, w, w * r.uniform(1.25, 1.9), lit=r.random() < lit, eyes=False, seed=int(seed * 31 + z * 7 + q))
        z += storey
def chimney(x, y, z, s=1.):
    lean = rotm(rnd.normal(0, .05), rnd.normal(0, .05), rnd.uniform(0, 1)); K.add('st_props', slab((x, y, z + .5 * s), (.8 * s, .6 * s, 1.5 * s), .05, (3, 3, 4), lean, hexc('#b9746a'), .02, .7, int(x * 7) % 50), 'clay')
    for q in (-.18, .16): K.add('st_props', lathe((x + q * s, y, z + 1.2 * s), [(.11 * s, 0), (.13 * s, .05), (.10 * s, .3), (.13 * s, .42), (.10 * s, .44)], TERRA, 9, rot=lean), 'clay')
    K.anchors.setdefault('smoke', []).append([x, y, z + 1.7 * s])

# --- the way in: old, high, and closer together at the top
W1, E1, S1_ = ((-5.4, -32.5), (-5.4, -21.4)), ((5.6, -21.8), (5.6, -32.5)), ((9.4, -33), (-9.4, -33))
wall(*W1, 7.0, 8.0, seed=1, rag=.6, cell=.5, spires=((1.6, 3.0, .5), (10.2, 4.2, .62)), vines=.7, vside=(1,)); wall(*E1, 7.2, 7.0, seed=2, rag=.6, cell=.5, spires=((.9, 3.6, .55), (6.4, 2.2, .4)), vines=.7, vside=(1,)); wall(*S1_, 3.0, 8.6, seed=3, rag=.6, cell=.6)
holes(*W1, 7.0, 8.0, 1, 4.9, 1, .5); holes(*E1, 7.2, 7.0, 1, 2.7, 2, .5); holes((-9, -21.4), (-1.9, -21.4), 0, 7.6, -1, 2.9, 3); holes((2.0, -21.8), (9.2, -21.8), 0, 6.8, -1, 2.9, 4)
window(*W1, 7.0, 7.7, 2.45, 1.05, 1.05, i=0, tint=CREAM * .9); hole(*W1, 7.0, 3.6, .55, 1, .62, .62, seed=5); hole(*E1, 7.2, 6.4, 1.05, 1, .5, .56, seed=6)
for i, t in enumerate(np.linspace(.10, math.pi - .10, 11)):          # an arch over the lane that nobody has asked to leave
    r_ = np.random.default_rng(i + 60); x, z = .05 + 2.35 * math.cos(t), 4.75 + 1.75 * math.sin(t); K.add('st_wall', slab((x, -24.4 + r_.normal(0, .05), z), (.72, 1.05, .62), .08, (4, 4, 3), rotm(r_.normal(0, .06), math.pi / 2 - t + r_.normal(0, .06), 0), np.array([1.08, .98, .84]) * r_.uniform(.85, 1.1), .06, USC, i + 60), 'oldstone', True)
spire(.35, -24.4, 6.5, 2.3, .34, 8, (.05, .12)); spire(-1.0, -24.5, 6.2, 1.5, .24, 9, (0, -.14))
for x, y, z in ((-4.4, -25, 8.0), (-7, -28, 8.0), (5, -26, 7.0), (-16, -14, 7.4), (15, -24, 5.4)): chimney(x, y, z)
# --- west, east and south walls
WW, WM, WN, EE, ES, SO = ((-16.8, -24.4), (-16.8, -9)), ((-17.6, -7.4), (-17.6, 3)), ((-17, 4.6), (-17, 22)), ((22.6, 3), (22.6, -9)), ((23, -10.4), (23, -23.5)), ((21, -23.6), (8.4, -23.6))
wall(*WW, 6.5, 7.4, seed=5, rag=.6, shadow=False, cell=.55, spires=((3, 3.4, .5), (9.5, 4.6, .7), (14.6, 2.4, .4)), vines=.7, vside=(1,)); holes(*WW, 6.5, 7.4, 1, 2.9, 5)
wall(*WM, 6.8, 6.2, seed=6, rag=.5, shadow=False, cell=.55, spires=((2.4, 2.6, .42), (8.6, 3.8, .6)), vines=.8, vside=(1,)); holes(*WM, 6.8, 6.2, 1, 2.8, 6); hole(*WM, 6.8, 4.4, .5, 1, .6, .6, seed=7)
wall((-13.7, -24.2), (-9, -21.9), 2.4, 5.6, seed=7, cell=.5, spires=((2.2, 2.4, .4),)); wall(*WN, 6, 6.6, seed=8, rag=.5, shadow=False, cell=.6, spires=((4, 3.4, .5), (12, 4.4, .7))); holes(*WN, 6, 6.6, 1, 3.0, 8)
hedge((-14.6, -9.6), (-14.6, -6.6), 1.6, 3.3, seed=81, shadow=False); hedge((20.5, -11.2), (20.5, -8.2), 1.6, 3.6, seed=82)
wall(*EE, 6, 6.4, seed=9, rag=.5, cell=.55, spires=((2.2, 2.8, .45), (8.4, 4.0, .62)), vines=.8, vside=(1,)); holes(*EE, 6, 6.4, 1, 2.8, 9); hole(*EE, 6, 6.2, .7, 1, .55, .6, seed=10)
wall(*ES, 5.5, 7.4, seed=10, rag=.6, cell=.55, spires=((3.4, 4.4, .66), (10.4, 2.8, .44)), vines=.7, vside=(1,)); holes(*ES, 5.5, 7.4, 1, 3.0, 10)
zSO = wall(*SO, 2.8, 5.2, seed=11, rag=.5, cell=.5, spires=((1.2, 2.6, .4), (7.4, 3.6, .55), (11.6, 2.2, .36)), vines=.9, vside=(1,)); window(*SO, 2.8, 8.2, 2.2, i=4, tint=TEAL); hole(*SO, 2.8, 4.6, .75, 1, .6, .6, seed=11); holes(*SO, 2.8, 5.2, 1, 3.3, 11, .4, 3.1)
# --- the garden wall: public path to the south of it
GA, GB = ((-14.4, .9), (-3.65, .9)), ((-.35, .9), (3.35, .9))
zGA = wall(*GA, 1.7, 3.55, seed=12, rag=.42, cell=.36, spires=((1.3, 2.4, .36), (4.4, 1.5, .26), (8.9, 2.0, .32)), vines=1.0); window(*GA, 1.7, 7.2, 2.15, .95, .9, i=1, tint=hexc('#c98f62')); hole(*GA, 1.7, 3.1, .42, 1, .58, .56, seed=12); hole(*GA, 1.7, 9.6, .30, 1, .46, .46, seed=13)
zGB = wall(*GB, 1.7, 3.35, seed=13, rag=.38, cell=.36, spires=((2.9, 1.7, .28),), vines=.8); window(*GB, 1.7, 1.9, 2.1, .85, .85, i=2, tint=CREAM * .9, box=False)
# --- diagonal hedge with the clipped window we see the tray through
DA, DB = np.array([6.9, 2.1]), np.array([14.2, -2.9]); DL = np.linalg.norm(DB - DA); dd = (DB - DA) / DL; at = lambda s: tuple(DA + dd * s)
hedge(at(0), at(.75), 1.0, 2.7, seed=14, solid=False, skip=((0, 1),), rnd_=.22); hedge(at(3.25), at(DL), 1.0, 2.7, seed=15, solid=False, rnd_=.25)
hedge(at(.55), at(3.45), .95, .84, seed=16, solid=False, rnd_=.2, cards=.35); hedge(at(.55), at(3.45), .95, .75, z0=1.98, seed=17, solid=False, rnd_=.2)
K.box(*(DA + dd * DL / 2), DL / 2, .5, math.atan2(dd[1], dd[0]), -1, 2.7, 'hedge', id='portal')
nn = np.array([dd[1], -dd[0]])                                       # a bent root round the opening, tied with string
for off in (.50, -.50):
    pts = [(*(np.array(at(2.0 + 1.24 * math.copysign(abs(math.cos(q)) ** .6, math.cos(q)))) + nn * off), 1.42 + .60 * math.copysign(abs(math.sin(q)) ** .6, math.sin(q))) for q in np.linspace(0, TAU, 25)]
    K.add('st_props', tube(pts, [.045 + .012 * math.sin(i * 1.7) for i in range(25)], 6, ROOTC, (3, 1)), 'bark', True)
PW = ((10.4, -.6), (9.3, -10.6)); zPW = wall(*PW, 1.7, 3.5, seed=18, rag=.42, cell=.38, spires=((9.2, 2.6, .38), (6.0, 1.5, .26)), vines=1.0); window(*PW, 1.7, 3.6, 2.15, .9, .9, i=3, tint=hexc('#a87848'), side=1); hole(*PW, 1.7, 7.4, .34, 1, .5, .5, seed=18); hole(*PW, 1.7, 5.4, .5, -1, .56, .56, seed=19)
# --- the bench court. the back wall has come down in the middle, and the evening comes through on to the bench
BW, BE = ((8.0, 6.95), (10.35, 6.95)), ((12.05, 6.95), (18.6, 6.95))
wall((7.55, 3.9), (7.55, 10.2), 1.35, 3.6, seed=19, cell=.38, spires=((1.0, 1.8, .28),), vines=1.0, vside=(1,)); wall(*BW, 1.7, 4.1, seed=20, cell=.36, notch=((1.2, 3.7, 2.45),), colh=4.4, spires=((.6, 2.4, .38),), caps=0, vines=.9, vside=(1,)); zBE = wall(*BE, 1.7, 4.1, seed=21, cell=.36, notch=((-1.6, 1.5, 2.45),), colh=4.4, spires=((5.2, 2.6, .4),), caps=.3, vines=.8, vside=(1,))
wall((10.2, 6.95), (12.2, 6.95), 1.7, 3.5, z0=.62, seed=22, cell=.36, notch=((-1.4, 3.4, 1.80),), solid=False, caps=.8); K.box(11.2, 7.05, 1.0, .85, 0, -1, 4.4, 'stone', wall=1)
hole(*BE, 1.7, 1.7, 1.0, 1, .5, .56, seed=21)
wall((18.9, 7.4), (18.9, 1.5), 1.6, 3.8, seed=23, spires=((1.4, 2.0, .3),), vines=.8, vside=(1,)); window(*BE, 1.7, 3.3, 2.3, 1., 1., i=5, tint=TEAL, box=True)
for x, y, h_, r_, q in ((7.9, 13.6, 6.0, .7, 31), (14.6, 14.4, 7.2, .85, 32), (17.4, 17.0, 5.0, .6, 33), (13.4, 20, 4.0, .5, 34)): spire(x, y, -.2, h_, r_, q)
spire(9.35, -22.35, -.2, 6.4, .80, 61, (.03, 0)); K.cyl(9.35, -22.35, .74, -1, 5, 'stone')          # the corner by the lane, where two walls had to agree
# --- private garden bounds
PE = ((6.6, 10.2), (6.6, 21.5)); zPE = wall(*PE, 1.7, 4.1, seed=25, spires=((2.0, 2.0, .3), (8.8, 2.8, .42)), vines=.8, vside=(-1,)); window(*PE, 1.7, 4.0, 2.25, .95, .95, i=6, tint=ROSE * .95, side=-1); hole(*PE, 1.7, 6.6, .4, -1, .52, .52, seed=25)
PWW = ((-13.4, 1.8), (-13.4, 21.5)); zPWW = wall(*PWW, 1.6, 3.4, seed=26, shadow=False, cell=.5, spires=((4, 2.2, .36), (13, 3.0, .46)), vines=.6, vside=(1,)); hole(*PWW, 1.6, 10.4, .5, 1, .55, .55, seed=26)
# --- roots, which were here first
def climber(pts, r0, seed, sides=(-1, 1), full=.55):
    """a trunk that thins as it goes up, forks, and flowers near the top"""
    q = np.random.default_rng(seed); P = np.array(pts, float); t = np.linspace(0, 1, len(P)); tt = np.linspace(0, 1, 22); Q = np.stack([np.interp(tt, t, P[:, k]) for k in range(3)], -1); Q[1:] += oldstone.wob3(Q, .075, 2.6, seed)[1:] * [1, .35, .6]
    K.add('st_vine', tube(Q, r0 * (1 - tt) ** .8 + .012, 8, oldstone.ROOTC * 1.15, (1.2, .8), rfun=lambda a, u: 1 + .20 * np.cos(a * 3 + u * 9)), 'bark', True)
    for i in range(6, 21, 2):
        s_ = q.choice(sides); B = [Q[i]]; dx = s_ * q.uniform(.10, .19)
        for k in range(q.integers(3, 7)): B.append(B[-1] + [dx * q.uniform(.6, 1.3), q.normal(0, .012), q.uniform(.02, .20)])
        K.add('st_vine', tube(B, np.linspace(r0 * (1 - tt[i]) * .5 + .010, .006, len(B)), 5, oldstone.ROOTC * 1.2, (2, 1)), 'bark', True)
        for p in B[1:]:
            if q.random() < full: K.card('c_bloom', p - [0, .06, .28], q.uniform(.5, .8), q.uniform(.5, .8), q.normal(0, .25), tint=np.ones(3) * q.uniform(.95, 1.2), sway=.18)
for k_, (pts, r0, sd_, fl_) in enumerate((([(-12.0, -1.2, -.04), (-12.4, -.5, .12), (-12.8, -.10, 1.1), (-12.5, -.14, 2.2), (-12.1, .02, 3.3)], .11, (-1, 1), .55), ([(2.35, -1.0, -.05), (2.7, -.45, .10), (2.95, -.10, 1.0), (2.70, -.12, 2.0), (2.95, .02, 3.1)], .085, (1,), .50), ([(13.6, 4.9, -.05), (13.25, 5.5, .12), (12.85, 5.92, .8), (13.05, 5.98, 1.9), (13.6, 6.05, 3.0)], .10, (1,), .26),
                    ([(8.5, 4.9, -.05), (8.8, 5.5, .10), (9.2, 5.9, .8), (8.95, 5.98, 1.7), (9.25, 6.05, 2.9)], .09, (-1, 1), .42), ([(7.9, -9.0, -.05), (8.45, -8.5, .08), (8.86, -8.1, 1.0), (8.72, -8.3, 2.1), (9.2, -8.2, 3.1)], .10, (-1, 1), .5))): climber(pts, r0, 300 + k_, sd_, fl_)
for pts, r0, r1 in (([(-1.86, -31, .05), (-1.62, -29.6, .16), (-1.72, -28.2, .06), (-1.50, -26.8, .15), (-1.68, -25.4, .02)], .11, .04), ([(-14.3, -5.2, .0), (-13.9, -4.0, .2), (-14.05, -2.6, .08), (-13.8, -1.4, .0)], .05, .12)): O.root(pts, r0, r1)

# =================================================================== the gate
def pier(x, y, s):
    r_ = np.random.default_rng(int(x * 9) + 90); z = 0.
    for i, (w, h) in enumerate(((.98, .50), (.84, .52), (.80, .56), (.76, .50), (.80, .44), (.98, .30))): K.add('st_wall', slab((x + s * (w / 2 - .33) + r_.normal(0, .012), y + r_.normal(0, .03), z + h / 2), (w, w * 1.05, h + .05), .07, (5, 5, 4), rotm(r_.normal(0, .015), r_.normal(0, .015), r_.normal(0, .06)), np.array([1.08, 1.0, .86]) * r_.uniform(.85, 1.12), .035, USC * 1.3, i + int(x * 9)), 'oldstone', True); z += h
    spire(x + s * .16, y, z - .08, 3.5, .44, 40 + (s > 0), (.0, s * .07), ball_=False); K.cyl(x, y, .42, -1, 3, 'stone')
pier(-3.35, .55, -1); pier(-.65, .55, 1)
for i, t in enumerate(np.linspace(.0, math.pi, 10)):                  # two hands of stone that never quite met, so somebody wedged a button in
    if i in (4, 5): continue
    r_ = np.random.default_rng(i + 80); K.add('st_wall', slab((-2.0 + 1.34 * math.cos(t), .55 + r_.normal(0, .03), 2.86 + .92 * math.sin(t)), (.50, .66, .46), .07, (4, 4, 3), rotm(r_.normal(0, .06), math.pi / 2 - t + r_.normal(0, .08), r_.normal(0, .04)), np.array([1.1, 1.0, .86]) * r_.uniform(.88, 1.1), .04, USC * 1.3, i + 80), 'oldstone', True)
BR = rotm(math.pi / 2, .16, 0) ; BC = np.array([-2.0, .56, 3.86]); K.add('st_wall', lathe(BC, [(.05, -.13), (.36, -.13), (.44, -.08), (.455, 0), (.44, .08), (.38, .105), (.34, .06), (.05, .05)], hexc('#d6b27c') * 1.1, 22, (2, 2), rot=BR), 'clay', True); QB = [BC + BR @ np.array([a * .11, b * .11, .06]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
for q in QB: K.add('st_wall', ball(q, .045, INK, 8, 6), 'clay', True)
for a, b in ((0, 2), (1, 3)): K.add('st_wall', tube([QB[a], (QB[a] + QB[b]) / 2 + BR @ np.array([0, 0, .06]), QB[b]], [.018] * 3, 6, ROSE), 'canvas', True)
K.box(-2, .55, 1.7, .3, 0, 2.62, 4.2, 'stone', id='gatearch')
for nm, hx, s in (('gate_L', -3.02, 1), ('gate_R', -.98, -1)):
    g = K.group(nm, (hx, .55, 0)); W_ = .99
    K.add(g, tube([(hx, .55, .10), (hx, .55, 2.0)], [.032, .032], 8, IRON), 'metal', True)
    for z in (.32, 1.18): K.add(g, tube([(hx, .55, z), (hx + s * W_, .55, z)], [.022, .022], 6, IRON), 'metal', True)
    top = [(hx + s * W_ * t, .55, 1.98 + .28 * math.sin(t * math.pi / 2)) for t in np.linspace(0, 1, 8)]; K.add(g, tube(top, [.026] * 8, 6, IRON), 'metal', True)
    for i in range(5):                                                # bulrushes and onions, in iron
        t = (i + 1) / 5.6; x = hx + s * W_ * t; zt = 1.98 + .28 * math.sin(t * math.pi / 2) + (.16 if i % 2 else .30); K.add(g, tube([(x, .55, .12), (x + .01, .55, 1.1), (x, .55, zt)], [.013] * 3, 5, IRON), 'metal', True)
        K.add(g, lathe((x, .55, zt - .02), [(.012, 0), (.045, .05), (.05, .09), (.02, .16), (.006, .22)] if i % 2 == 0 else [(.012, 0), (.03, .02), (.032, .16), (.012, .19), (.005, .26)], mix(IRON, BRASS, .55), 8), 'metal', True)
        if i < 4: q = [(x + s * .10 + .075 * math.cos(a) * (1 - a / 14), .55, .75 + (.2 if i % 2 else -.1) + .13 * math.sin(a) * (1 - a / 14)) for a in np.linspace(0, 9, 22)]; K.add(g, tube(q, [.009] * 22, 5, IRON), 'metal', True)
DOOR = hexc('#6b4c30'); BRZ = mix(hexc('#7a5a34'), IRON, .35)
for nm, hx, s in (('gate_L', -3.02, 1), ('gate_R', -.98, -1)):          # old doors below, sky above
    r_ = np.random.default_rng(70 + (s > 0)); xs = np.linspace(.035, .985, 6); zt = lambda t: 1.52 + .20 * math.cos(min(1., max(0., t)) * math.pi / 2)
    for i in range(5):
        a_, b_ = xs[i], xs[i + 1]; h_ = zt((a_ + b_) / 2) + r_.normal(0, .012); K.add(nm, slab((hx + s * (a_ + b_) / 2, .575 + r_.normal(0, .004), .09 + h_ / 2), (b_ - a_ - .008, .055, h_), .012, (2, 1, 6), rotm(0, r_.normal(0, .003), 0), DOOR * r_.uniform(.85, 1.2), .006, 1.1, i), 'wood', True)
    rim = [(hx + s * t, .540, .10 + zt(t) + .012) for t in np.linspace(.0, .99, 9)]; K.add(nm, tube(rim, [(.030, .026)] * 9, 7, BRZ * 1.3), 'metal', True)
    for z_, h_ in ((.20, .15), (.86, .11), (1.44, .11)): K.add(nm, slab((hx + s * .50, .535, z_), (.98, .030, h_), .010, (6, 1, 2), None, BRZ, .004, 2), 'metal', True)
    for x_ in (.045, .955): K.add(nm, slab((hx + s * x_, .537, .84), (.085, .030, 1.42), .010, (1, 1, 6), None, BRZ, .004, 2), 'metal', True)
    for z_ in (.20, .86, 1.44):
        for x_ in np.linspace(.09, .91, 6): K.add(nm, ball((hx + s * x_, .515, z_), (.021, .014, .021), BRASS * r_.uniform(.8, 1.15), 8, 5), 'metal', True)
    for z0_, z1_ in ((.30, .78), (.94, 1.36)):                          # a spiral in each panel. nobody knows which came first, the spiral or the root
        cx, cz = hx + s * .50, (z0_ + z1_) / 2; R_ = (z1_ - z0_) * .46; K.add(nm, tube([(cx + s * R_ * 1.5 * (1 - t / 15) * math.cos(t), .540, cz + R_ * (1 - t / 15) * math.sin(t)) for t in np.linspace(0, 13.2, 44)], [.013] * 44, 5, mix(BRASS, IRON, .35)), 'metal', True)
for nm, hx, s in (('gate_L', -3.02, 1), ('gate_R', -.98, -1)):          # silver roots, trained through the bars by someone with a lot of evenings
    r_ = np.random.default_rng(17 + (s > 0))
    for k in range(5):
        z, a_, P_ = .16 + k * .40, r_.uniform(.1, .9), []; x = 0.
        for i in range(22): P_.append((hx + s * x, .505 - .020 * math.sin(i * .9 + k), min(1.98, max(.14, z)))); a_ += r_.normal(0, .42) - .10 * (z - .3 - k * .38); x = min(.93, x + .05 * max(.25, math.cos(a_))); z += .062 * math.sin(a_)
        K.add(nm, tube(P_, np.linspace(.030, .010, 22), 6, SILVER * (1.35 - .06 * k)), 'metal', True)
        for i in range(4, 22, 4): p_ = np.array(P_[i]); K.add(nm, ball(p_ + [r_.normal(0, .02), -.03, .045], (.034, .010, .050), mix(SILVER * 1.3, BRASS, r_.random() * .5), 7, 5, rotm(0, r_.uniform(-.9, .9), 0)), 'metal', True)
        q_ = np.array(P_[-1]); K.add(nm, tube([q_ + [s * .0 - s * .05 * math.cos(t) * (1 - t / 9), -.01, .05 * math.sin(t) * (1 - t / 9)] for t in np.linspace(0, 8, 18)], [.009] * 18, 5, SILVER), 'metal', True)
K.add('gate_L', slab((-2.03, .475, 1.18), (.30, .07, .30), .02, (2, 2, 2), None, BRASS * .9, .004, 2), 'metal', True); K.add('gate_L', tube([(-2.03 + .035 * math.cos(a), .428, 1.20 + .035 * math.sin(a)) for a in np.linspace(0, TAU, 11)], [.012] * 11, 5, INK), 'metal', True)
g = K.group('sign_gate', (-1.62, .47, 1.62)); sign(g, 'gate', (-1.55, .46, 1.36), .74, .30, (1, 0, -.06), (.06, 0, 1), TEAL); sign(g, 'gate2', (-1.52, .46, 1.10), .46, .13, (1, 0, .04), (-.04, 0, 1), ROSE)
for q in (-.28, .26): K.add(g, tube([(-1.55 + q, .47, 1.5), (-1.60 + q * .7, .50, 1.86)], [.006, .006], 4, BRASS), 'canvas')
K.box(-2, .55, 1.0, .10, 0, -1, 2.6, 'metal', id='gate')

# =================================================================== the potting shed
SX0, SX1, SY0, SY1 = 3.35, 6.95, .0, 3.55; lean = lambda z: .035 * z
def shed():
    g = 'st_shed'; H = 2.25; col = lambda: mix(hexc('#c09a64'), hexc('#8f9470'), rnd.random() ** 2)
    for face in 'SNEW':
        n = 11; 
        for i in range(n):
            t0 = (i + .5) / n; w = 3.6 / n - .012
            if face in 'SN':
                x = SX0 + t0 * 3.6; y = SY0 if face == 'S' else SY1; zt = H + 1.15 * (1 - abs(2 * t0 - 1)) - .04
                if face == 'N' and 5.1 - .56 < x < 5.1 + .56: z0 = 1.92
                else: z0 = .16 + rnd.uniform(0, .05)
                K.add(g, plank((x + lean(z0), y + rnd.normal(0, .008), z0), (x + lean(zt), y, zt), w, .05, (0, 1, 0), col(), n=7, wob=.002, bow=rnd.normal(0, .012)), 'wood')
            else:
                y = SY0 + t0 * 3.55; x = SX0 if face == 'W' else SX1; K.add(g, plank((x + lean(.16), y, .16 + rnd.uniform(0, .05)), (x + lean(H), y, H), w, .05, (1, 0, 0), col(), n=6, wob=.002), 'wood')
    for x in (SX0, SX1):
        for y in (SY0, SY1): K.add(g, plank((x, y, .05), (x + lean(H), y, H + .05), .15, .15, (0, 1, 0), hexc('#8a6a58'), n=6), 'wood')
    for x0, x1, y in ((SX0, SX1, SY0 - .035), (SX0, 4.5, SY1 + .035), (5.7, SX1, SY1 + .035)): K.add(g, plank((x0, y, .62), (x1, y, .62), .13, .03, (0, 1, 0), hexc('#8a6a58'), n=6), 'wood') if y > 1 else K.add(g, plank((x0, y, 2.18), (x1, y, 2.18), .13, .03, (0, 1, 0), hexc('#8a6a58'), n=6), 'wood')
    for i in range(9): K.add('st_stone', slab((SX0 + .2 + i * .4, SY0 - .02, .07), (.40, .22, .24), .05, (3, 3, 3), rotm(0, 0, rnd.normal(0, .06)), STONE * rnd.uniform(.8, 1), .015, .6, i), 'stone', True)
    for s in (-1, 1):                                               # roof: sagging, slated, overhanging
        def rf(u, v, s=s): x = 5.15 + s * (v * 2.16); y = SY0 - .38 + u * 4.3; sag = -.13 * math.sin(math.pi * u) * (1 - .4 * v); return np.array([x + .1, y, 3.56 - v * 1.42 + sag + .05 * math.sin(v * 3)])
        q = sheet(rf, 13, 9, lambda u, v: np.array([1, 1, 1.]) * (1.05 - .2 * v), (1.9, 1.05)); q = (q[0], q[1], q[2] * [1, -1], q[3]); K.add(g, q if s < 0 else flip(q), 'shingle', True); q2 = sheet(lambda u, v, s=s: rf(u, v) - [0, 0, .07], 13, 5, WOODC * .5, (2, 2)); K.add(g, flip(q2) if s < 0 else q2, 'wood')
        for y in (0, 1): K.add(g, plank(rf(y, 0) - [0, 0, .05], rf(y, 1) - [0, 0, .05], .16, .05, (0, 1, 0), CREAM * .8, n=6), 'wood')
        K.add(g, plank(rf(0, 1) - [0, 0, .04], rf(1, 1) - [0, 0, .04], .07, .07, (0, 0, 1), CREAM * .75, n=8), 'wood')
    K.add(g, tube([(5.25, SY0 - .42 + 4.38 * t, 3.60 - .13 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 9)], [.085] * 9, 8, hexc('#a06d66')), 'clay', True)
    # rear wall: round window, sign, the things that end up behind sheds
    c = np.array([5.2, SY0 - .05, 2.72]); K.add('g_lamp', tri4(*(lambda a: (np.vstack([[c], [c + [.27 * math.cos(q), 0, .27 * math.sin(q)] for q in a]]), np.array([[0, i + 1, (i + 1) % 14 + 1] for i in range(14)]), np.zeros((14, 3, 2)), np.vstack([[BUT * 1.5], [BUT * [1.1, .8, .55]] * 14])))(np.arange(14) / 14 * TAU)), 'lamp')
    K.add(g, tube([c + [.29 * math.cos(q), -.02, .29 * math.sin(q)] for q in np.linspace(0, TAU, 19)], [.05] * 19, 6, CREAM * .9, (2, 2)), 'wood', True); K.add(g, plank(c + [-.27, -.01, 0], c + [.27, -.01, 0], .035, .03, (0, 1, 0), CREAM * .9), 'wood'); K.add(g, plank(c + [0, -.01, -.27], c + [0, -.01, .27], .035, .03, (0, 1, 0), CREAM * .9), 'wood')
    sign('st_shed', 'back', (4.18, SY0 - .07, 1.62), .78, .25, (1, 0, .05), (-.05, 0, 1), TEAL)
    K.add(g, tube([(3.72, -.14, .02), (3.66, -.09, 1.5)], [.018, .016], 6, WOODC), 'wood', True); [K.add(g, tube([(3.66 + q, -.09, 1.5), (3.66 + q * 1.1, -.13, 1.74)], [.008, .005], 5, IRON), 'metal') for q in np.linspace(-.16, .16, 7)]; K.add(g, plank((3.47, -.09, 1.5), (3.85, -.09, 1.5), .04, .03, (0, 1, 0), IRON), 'metal')
    K.add(g, tube([(6.55 + (.19 - .002 * i) * math.cos(i * .5), -.13 - .0006 * i, 1.62 + (.19 - .002 * i) * math.sin(i * .5)) for i in range(44)], [.017] * 44, 5, hexc('#9a8a4c')), 'felt', True)          # hose
    for x, y, s_, n in ((3.95, -.36, .17, 3), (4.28, -.30, .13, 2)):
        for i in range(n): K.add('st_props', lathe((x, y, i * .075), [(s_ * .72, 0), (s_ * .95, s_ * 1.5), (s_ * 1.1, s_ * 1.5), (s_ * 1.1, s_ * 1.85), (s_ * .95, s_ * 1.85), (s_ * .8, s_ * .6)], TERRA * rnd.uniform(.85, 1.15), 12), 'clay', True)
    K.cyl(4.05, -.3, .26, -1, .45, 'clay', id='pots')
    K.box(5.15 + .03, 1.78, 1.86, 1.80, 0, -1, 2.6, 'wood', id='shed')
    # weather vane: a crooked teaspoon
    v = K.group('vane', (5.25, 1.4, 3.5)); K.add(v, tube([(5.25, 1.4, 3.4), (5.25, 1.4, 4.12)], [.018, .012], 6, IRON), 'metal', True); K.add(v, tube([(5.25, .98, 4.13), (5.25, 1.25, 4.16), (5.25, 1.42, 4.10), (5.25, 1.66, 4.15)], [.012, .013, .013, .012], 6, BRASS), 'metal', True)
    K.add(v, ball((5.25, .84, 4.13), (.05, .16, .11), BRASS, 10, 6), 'metal', True); K.add(v, tube([(5.0, 1.4, 3.92), (5.5, 1.4, 3.92)], [.01, .01], 5, IRON), 'metal')
    # inside, seen through the front: a little lit set
    q = [(3.6, 2.35), (6.7, 2.35)]
    K.add('st_shed', grid_on((3.5, 1.6, 0.02), (3.3, 0, 0), (0, 1.9, 0), 6, 5, hexc('#7b5a48')), 'wood'); K.add('st_shed', grid_on((6.8, 1.6, 0.0), (-3.3, 0, 0), (0, 0, 2.4), 8, 6, hexc('#8a6a5a'), ((0, 0), (3, 2.2))), 'wood')
    for z in (.95, 1.35, 1.75):
        K.add('st_shed', plank((4.0, 1.78, z), (6.3, 1.78, z), .26, .035, (0, 0, 1), WOODC), 'wood')
        for x in np.arange(4.15, 6.2, .27):
            if rnd.random() < .8: s_ = rnd.uniform(.05, .09); K.add('st_shed', lathe((x, 1.78, z + .02), [(s_ * .7, 0), (s_, s_ * 1.6), (s_ * 1.1, s_ * 1.6), (s_ * 1.1, s_ * 2.1), (s_ * .5, s_ * 1.7)], [TERRA, CREAM * .9, TEAL, ROSE][rnd.integers(4)], 8), 'clay', True)
    K.group('g_lamp2', light='none'); K.add('g_lamp2', ball((5.1, 2.2, 1.78), (.09, .09, .12), BUT * 2.0, 10, 8), 'lamp', True); K.add('st_shed', lathe((5.1, 2.2, 1.86), [(.17, 0), (.09, .09), (.03, .13), (.01, .4)], TEAL, 10), 'metal', True)
    # front: a stable door in two halves
    f = SY1 + .02
    for x in (4.50, 5.70): K.add('st_shed', plank((x, f, .05), (x + .05, f, 2.0), .13, .12, (0, 1, 0), CREAM * .85, n=5), 'wood')
    K.add('st_shed', plank((4.42, f, 1.96), (5.82, f, 1.99), .14, .13, (0, 1, 0), CREAM * .85, n=4), 'wood')
    for nm, z0, z1 in (('door_low', .10, .94), ('door_up', .97, 1.90)):
        g2 = K.group(nm, (5.64, SY1 + .05, z0))
        for i in range(6): x = 4.60 + i * .187 + .035; K.add(g2, plank((x, f + .01, z0), (x, f + .01, z1), .18, .045, (0, 1, 0), mix(ROSE, hexc('#9a6248'), rnd.random() * .7), n=4), 'wood')
        for z in (z0 + .14, z1 - .14): K.add(g2, plank((4.6, f + .045, z), (5.68, f + .045, z), .10, .03, (0, 1, 0), hexc('#8a4f5c'), n=4), 'wood'); K.add(g2, tube([(5.68, f + .07, z), (5.3, f + .07, z), (5.24, f + .07, z + .04)], [(.03, .008)] * 3, 6, IRON, ex=(0, 0, 1)), 'metal')
        K.add(g2, ball((4.70, f + .09, (z0 + z1) / 2), .035, BRASS, 9, 7), 'metal', True)
    K.add('st_stone', slab((5.12, SY1 + .32, .04), (1.5, .5, .12), .04, (5, 3, 2), None, STONE, .012, .5, 4), 'stone', True)
shed()
def mark(name, c, right, up, col, rim, stamp='spoon'):
    """a worn oval, stamped with a crooked teaspoon. rim = separate node the game reveals"""
    r, u = unit(right), unit(up); n = np.cross(r, u); c = np.array(c, float); a, b = .092, .125; q = np.linspace(0, TAU, 25)
    P = lambda x, y, z=0: c + r * x + u * y + n * z
    if stamp == 'spoon': S1 = [P(-.009 + .0075 * math.sin(t * 3.0), .078 - .11 * t, .007) for t in np.linspace(0, 1, 7)]; S2 = [P(-.003 + .020 * math.cos(t), -.055 + .027 * math.sin(t), .007) for t in np.linspace(0, TAU, 13)]
    else: S1 = [P(.026 * math.cos(t) * .5 - .0, .062 + .013 * math.sin(t), .007) for t in np.linspace(0, TAU, 7)]; S2 = [P(x, y, .007) for x, y in ((-.045, -.045), (-.040, -.030), (-.030, -.005), (-.026, .025), (-.014, .046), (.014, .046), (.026, .025), (.030, -.005), (.040, -.030), (.045, -.045), (.0, -.050), (-.02, -.048), (-.045, -.045))]
    g = K.group(name + '_oval', c); V = np.vstack([[P(0, 0, .004)], [P(a * .6 * math.cos(t), b * .6 * math.sin(t), .004) for t in q[:-1]], [P(a * math.cos(t), b * math.sin(t), .002) for t in q[:-1]]]); F = [(0, i + 1, (i + 1) % 24 + 1, (i + 1) % 24 + 1) for i in range(24)] + [(i + 1, i + 25, (i + 1) % 24 + 25, (i + 1) % 24 + 1) for i in range(24)]
    K.add(g, (V, np.array(F), V[np.array(F)][..., [0, 2]] * 3, np.vstack([[col * 1.25], [col * 1.2] * 24, [col * .8] * 24])), 'plaster', True)
    sp = S1; K.add(g, tube(sp, [.0045] * 7, 5, col * .35), 'plaster', True)
    bo = S2; K.add(g, tube(bo, [.0045] * 13, 5, col * .35), 'plaster', True)
    g = K.group(name + '_rim', c, light='none'); K.add(g, tube([P(a * 1.04 * math.cos(t), b * 1.04 * math.sin(t), .006) for t in q], [.0095] * 25, 7, BRASS * 1.25), 'metal', True)
    K.add(g, tube([p + n * .004 for p in sp], [.005] * 7, 5, BRASS * 1.4), 'metal', True); K.add(g, tube([p + n * .004 for p in bo], [.005] * 13, 5, BRASS * 1.4), 'metal', True)
    for t in np.linspace(0, TAU, 9)[:-1]: K.add(g, ball(P(a * 1.22 * math.cos(t), b * 1.22 * math.sin(t), .006), .007, BRASS * 1.3, 6, 4), 'metal', True)
    K.anchors.setdefault('marks', {})[name] = dict(p=c.tolist(), n=n.tolist())
mark('m_shed', (5.72, SY0 - .062, 1.02), (1, 0, 0), (0, 0, 1), hexc('#c9b394'), 1)

# =================================================================== the bench and the tray
bx, by = 11.2, 5.28
K.add('st_stone', slab((bx, by, .55), (2.25, .84, .15), .05, (9, 5, 2), rotm(0, .008, 0), STONE * 1.05, .012, .55, 31), 'stone', True)
for s in (-1, 1): K.add('st_stone', slab((bx + s * .86, by + .02, .24), (.34, .70, .50), .07, (4, 5, 4), None, STONE * .95, .016, .6, 33 + s), 'stone', True); K.add('st_stone', tube([(bx + s * .86 + .17 * math.cos(q) * (1 - q / 11), by - .36, .27 + .15 * math.sin(q) * (1 - q / 11)) for q in np.linspace(0, 8, 20)], [.022] * 20, 6, STONE * .9), 'stone', True)
K.add('st_stone', slab((bx, by + .52, .95), (2.0, .16, .62), .07, (8, 2, 4), rotm(.10, 0, 0), STONE, .02, .6, 37), 'stone', True)
for nm, hx, s in (('bdoor_L', bx - .69, 1), ('bdoor_R', bx + .69, -1)):
    g = K.group(nm, (hx, by - .30, .24)); K.add(g, slab((hx + s * .345, by - .30, .235), (.68, .06, .455), .015, (4, 2, 3), None, STONE * .88, .008, .6, 40 + s), 'stone', True); K.add(g, ball((hx + s * .62, by - .345, .25), .022, BRASS, 8, 6), 'metal', True)
    K.add(g, tube([(hx + s * .345 + .2 * math.cos(q), by - .335, .235 + .13 * math.sin(q)) for q in np.linspace(0, TAU, 17)], [.012] * 17, 5, STONE * .8), 'stone', True)
def tunnel(c, dirn, w, h, L, g):
    """the short way: a crockery cupboard that has been going on for some time"""
    d = np.array([*dirn, 0.]); s_ = np.array([d[1], -d[0], 0]); c = np.array([*c, 0.])
    P = lambda x, y, z: c + s_ * x + d * y + np.array([0, 0, z]); wc = hexc('#8a5a52'); f = lambda u, v: wc * (1.2 - .9 * v)
    for q in (sheet(lambda u, v: P(-w / 2 + w * u, v * L, .015), 4, 9, f, (.6, 1.2)), sheet(lambda u, v: P(w / 2 - w * u, v * L, h), 4, 9, f, (.6, 1.2)), sheet(lambda u, v: P(-w / 2, v * L, h - u * h), 4, 9, f, (.5, 1.2)), sheet(lambda u, v: P(w / 2, v * L, u * h), 4, 9, f, (.5, 1.2))): K.add(g, q, 'wood')
    K.group('g_dark', light='none'); K.add('g_dark', quad([P(w / 2, L, 0), P(-w / 2, L, 0), P(-w / 2, L, h), P(w / 2, L, h)], INK * .3), 'lamp')
    for i in range(5):
        for x in (-1, 1): K.add(g, ball(P(x * (w / 2 - .05), .25 + i * .3, .27), (.035, .045, .05), [CREAM, ROSE, TEAL, BUT][rnd.integers(4)] * (1.1 - .15 * i), 8, 6), 'clay', True)
        for x in (-1, 1): K.add(g, plank(P(x * (w / 2 - .05), .1 + i * .3, .21), P(x * (w / 2 - .05), .38 + i * .3, .21), .09, .015, (0, 0, 1), WOODC * (1 - .15 * i)), 'wood')
    K.group('g_lamp2', light='none'); K.add('g_lamp2', ball(P(0, .75, h - .06), .035, BUT * 2, 8, 6), 'lamp', True)
tunnel((bx, by - .26), (0, 1), 1.36, .47, 1.9, 'st_tun')
mark('m_bench', (bx - .05, by - .06, .632), (1, 0, 0), (0, 1, 0), hexc('#b7a690'), 1)
def crockery():
    tc = np.array([bx, by - .04, .64]); g = K.group('tray', tc, light='bake'); TR = hexc('#4f8a84')
    K.add(g, lathe(tc, [(.40, .012), (.44, .02), (.50, .055), (.515, .06), (.505, .045), (.44, .006), (.05, .0)], TR, 26, (2, 2), sq=(1, .64), capB=True), 'metal', True)
    K.add(g, lathe(tc + [0, 0, .013], [(.42, 0), (.30, .001), (.12, .002)], np.array([BUT, ROSE, BUT]) * .9, 26, sq=(1, .64)), 'metal', True)
    for s in (-1, 1): K.add(g, tube([tc + [s * (.49 + .07 * math.sin(q)), .11 * math.cos(q), .06 + .035 * math.sin(q)] for q in np.linspace(0, math.pi, 9)], [.013] * 9, 6, BRASS), 'metal', True)
    p = tc + [-.10, .05, .02]; g = K.group('teapot', p, parent='tray'); RC = hexc('#d9788f')
    K.add(g, lathe(p, [(.10, 0), (.11, .012), (.155, .07), (.168, .13), (.15, .20), (.10, .245), (.092, .25)], np.array([RC * .8, CREAM, RC, RC, RC, CREAM, RC]), 18, (2, 2)), 'clay', True)
    K.add(g, lathe(p + [0, 0, .25], [(.10, 0), (.085, .025), (.03, .045), (.014, .055), (.028, .08), (.02, .10)], np.array([CREAM, RC, RC, RC, BRASS, BRASS]), 14), 'clay', True)
    K.add(g, tube([p + [-.13, 0, .09], p + [-.22, 0, .10], p + [-.245, 0, .17], p + [-.31, 0, .235]], [.042, .034, .026, .02], 9, RC), 'clay', True); K.add(g, tube([p + [.14 + .11 * math.sin(q), 0, .13 + .075 * math.cos(q)] for q in np.linspace(0, math.pi, 9)], [.015] * 9, 7, CREAM), 'clay', True)
    for i in range(7): a = TAU * i / 7; K.add(g, ball(p + [.168 * math.cos(a), .168 * math.sin(a), .13], .018, BUT, 6, 5), 'clay', True)
    for i, (dx, dy, c1) in enumerate(((.20, -.12, TEAL * 1.3), (.27, .10, BUT))):
        p = tc + [dx, dy, .02]; g = K.group(f'cup{i}', p, parent='tray'); K.add(g, lathe(p, [(.045, 0), (.09, .012), (.095, .018), (.04, .012)], CREAM, 14), 'clay', True); K.add(g, lathe(p + [0, 0, .012], [(.028, 0), (.034, .01), (.06, .05), (.065, .085), (.058, .083), (.045, .05), (.0, .045)], np.array([CREAM, CREAM, c1, c1, CREAM, hexc('#8a4a2a'), hexc('#8a4a2a')]), 14, capB=False), 'clay', True)
        K.add(g, tube([p + [.06 + .03 * math.sin(q), 0, .055 + .022 * math.cos(q)] for q in np.linspace(0, math.pi, 7)], [.007] * 7, 5, CREAM), 'clay', True)
    p = tc + [-.32, -.06, .02]; g = K.group('sugar', p, parent='tray'); K.add(g, lathe(p, [(.035, 0), (.06, .03), (.065, .06), (.055, .08), (.045, .075)], TEAL * 1.2, 12), 'clay', True); [K.add(g, slab(p + [rnd.normal(0, .02), rnd.normal(0, .02), .08 + .012 * i], (.026,) * 3, .003, (2, 2, 2), rotm(*rnd.normal(0, .5, 3)), CREAM * 1.2, 0, 1), 'plaster') for i in range(4)]
    p = tc + [.04, -.20, .032]; g = K.group('spoon', p, parent='tray'); spoon(g, p)
def spoon(g, p, s=1.):
    pts = [p + np.array(q) * s for q in ((.16, .012, .006), (.10, .0, .012), (.04, .022, .010), (.0, .004, .008), (-.05, .014, .004))]; K.add(g, tube(pts, [(.004 * s, .010 * s), (.004 * s, .006 * s), (.004 * s, .005 * s), (.004 * s, .005 * s), (.004 * s, .010 * s)], 7, BRASS * 1.1, ex=(0, 0, 1)), 'metal', True); K.add(g, ball(p + np.array([-.085, .018, .004]) * s, (.042 * s, .027 * s, .008 * s), BRASS * 1.1, 10, 6), 'metal', True)
crockery(); K.box(bx, by + .06, 1.15, .52, 0, -1, .63, 'stone', id='bench', climb=0); K.box(bx, by + .56, 1.0, .10, 0, -1, 1.25, 'stone', id='benchback')
K.anchors['bench'] = dict(p=[bx, by - .75, 0], tray=[bx - 1.55, by - .35, 0], look=[0, 1])

from oldstone import ROOTC as O_ROOT
# =================================================================== trees that expect to be asked
def tree(i, x, y, H=3.4, r=1.7, seed=0, bend=(.3, .2)):
    """old, bent, and still putting out a few leaves to be polite"""
    rr = np.random.default_rng(seed); g = f'tree_{i}'; K.group(g, (x, y, 0)); z0 = float(gh(x, y)) - .08; tp = np.array([x + bend[0], y + bend[1], H]); tt = np.linspace(0, 1, 14); ph = rr.uniform(0, TAU)
    P = np.stack([x + bend[0] * (1.5 * tt ** 2 - .5 * tt) + .17 * np.sin(tt * 7 + ph) * np.sin(math.pi * tt), y + bend[1] * tt + .15 * np.cos(tt * 6 + ph) * np.sin(math.pi * tt), z0 + (H * .74 - z0) * tt], -1)
    K.add(g, tube(P, np.interp(tt, (0, .08, .25, .6, 1), (.40, .27, .20, .165, .13)), 12, np.array([1.1, 1, .9]), (1.0, .7), rfun=lambda a, t: 1 + .26 * np.cos(a * 5 + 1 + t * 3) * (1 - t) ** 3 + .09 * np.cos(a * 3 + t * 9)), 'bark', True)
    for k in range(5): a = TAU * k / 5 + ph; d = np.array([math.cos(a), math.sin(a), 0]); O.root([np.array([x, y, z0 + .30]) + d * .16, np.array([x, y, z0 + .13]) + d * .42, np.array([x, y, z0 + .02]) + d * .8], .09, .03, g, 1.2, 6)
    def limb(q0, a, lift, ln, r0, depth):                              # it goes where it likes, and then thinks better of it
        P_ = [np.array(q0, float)]; st = .26; a0 = a
        for i_ in range(max(3, int(ln / st))): a += rr.normal(0, .34) - .15 * math.sin(a - a0); lift += rr.normal(0, .26) - .05 * (lift - .25); c_ = math.cos(lift); P_.append(P_[-1] + st * np.array([math.cos(a) * c_, math.sin(a) * c_, math.sin(lift)]))
        m_ = len(P_); K.add(g, tube(P_, np.linspace(r0, r0 * .22 + .004, m_), 7 if depth > 1 else 5, O_ROOT * rr.uniform(.9, 1.2), (1.2, .8), rfun=(lambda a_, u_: 1 + .15 * np.cos(a_ * 3 + u_ * 9)) if depth > 1 else None), 'bark', True)
        for i_ in range(2, m_):
            if depth and rr.random() < (.62 if depth > 1 else .5): limb(P_[i_], a0 + rr.choice([-1, 1]) * rr.uniform(.5, 1.25), lift + rr.uniform(-.2, .7), ln * rr.uniform(.38, .62), max(.010, r0 * (1 - i_ / m_ * .78) * .55), depth - 1)
            if depth < 2 and rr.random() < (.42 if depth else .62): p = P_[i_]; K.card('c_bloom', p - [0, 0, .30], rr.uniform(.55, .9), rr.uniform(.55, .85), rr.uniform(0, TAU), tint=np.array([1.05, 1., .96]) * rr.uniform(.95, 1.2), sway=.3)
            elif depth < 2 and rr.random() < .10: p = P_[i_]; K.card('c_blossom', p - [0, 0, .34], rr.uniform(.4, .6), rr.uniform(.4, .55), rr.uniform(0, TAU), tint=np.ones(3) * rr.uniform(.95, 1.15))
    for k in range(6): limb(P[8 + k % 5], TAU * k / 6 + rr.uniform(-.3, .3), rr.uniform(.1, .75), r * rr.uniform(.95, 1.35), .085, 2)
    limb(P[-1], rr.uniform(0, TAU), 1.2, r * .7, .10, 2)
    K.cyl(x, y, .30, -1, H, 'tree', id=g); K.anchors.setdefault('trees', []).append(dict(id=g, x=x, y=y, top=tp.tolist(), r=r))
tree(0, -3.7, -12.6, 3.3, 1.75, 1); tree(1, 4.9, -10.9, 3.7, 1.9, 2, (-.3, .3)); tree(2, 19.0, -18.6, 3.2, 1.6, 3, (-.4, .1)); tree(3, 16.2, 3.6, 3.5, 1.75, 4, (.2, -.3)); tree(4, -8.8, 13.6, 3.6, 1.9, 5); tree(5, -9.6, -3.6, 3.1, 1.6, 6, (.4, -.2))

# =================================================================== topiary, and the business with the shadows
def topiary(name, c, x, y, res=.085, tris=2600, shadow=True, cards=40, r=.7):
    K.group(name, (x, y, 0), shadow=shadow); lo, hi = c.bounds; v, f, _ = c.mesh(lo, hi, res, tris); v = v + n3(v, 5, 3)[:, None] * .012; t = np.clip(v[:, 2] / hi[2], 0, 1)[:, None]; z = float(gh(x, y)) - .04
    K.add(name, (v + [x, y, z], f, uv_box(v, f, .5), mix(np.array([.84, .74, .58]), np.array([1.15, 1.08, .92]), t)), 'hedge', True); idx = np.random.default_rng(5).choice(len(v), cards); ce = np.array([0, 0, hi[2] * .5])
    for i in idx: d = v[i] - ce; K.card('c_leaves', v[i] + [x, y, z - .16], .34, .34, math.atan2(d[1], d[0]) + math.pi / 2, sway=.3)
    K.cyl(x, y, r, -1, hi[2], 'hedge', id=name); return c
def hare():
    c = Clay(); W1 = np.ones(3); c.add(ell((0, .10, .62), (.52, .62, .60)), W1); c.add(ell((0, -.18, 1.12), (.36, .38, .52)), W1, .2); c.add(ell((0, -.30, 1.78), (.30, .38, .29)), W1, .12); c.add(ell((0, -.60, 1.70), (.17, .16, .15)), W1, .1)
    for s in (1, -1): c.add(path([(s * .13, -.18, 1.95), (s * .22, -.05, 2.42), (s * .20, .10, 2.95)], [.09, .15, .06]), W1, .06); c.add(ell((s * .22, -.50, .16), (.15, .32, .15)), W1, .1); c.add(path([(s * .24, -.38, 1.05), (s * .16, -.56, .82)], [.13, .10]), W1, .1); c.add(ell((s * .40, .12, .42), (.28, .42, .40)), W1, .12)
    c.add(ell((0, .74, .42), .19), W1, .05); c.bounds = np.array([-.9, -1.1, -.05]), np.array([.9, 1.1, 3.1]); return c
def hand():
    c = Clay(); W1 = np.ones(3); c.add(path([(0, 0, 0), (0, 0, .8)], [.34, .30]), W1); c.add(ell((0, 0, 1.25), (.50, .27, .52)), W1, .2)
    for x, h, b in ((-.40, 2.35, -.16), (-.14, 2.75, -.04), (.13, 2.68, .05), (.38, 2.30, .15)): c.add(path([(x * .85, 0, 1.55), (x + b * .5, -.03, (1.55 + h) / 2 + .1), (x + b, -.10, h)], [.155, .145, .115]), W1, .07)
    c.add(path([(.38, 0, 1.05), (.72, -.05, 1.42), (.80, -.10, 1.85)], [.17, .15, .11]), W1, .1); c.bounds = np.array([-1., -.6, -.05]), np.array([1.1, .6, 3.0]); return c
def swirl():
    c = Clay(); W1 = np.ones(3); c.add(cap((0, 0, 0), (0, 0, 2.6), .20, .07), W1); q = np.linspace(0, TAU * 3.6, 40); c.add(path([((.62 - .52 * t / q[-1]) * math.cos(t), (.62 - .52 * t / q[-1]) * math.sin(t), .32 + 2.4 * t / q[-1]) for t in q], list(np.linspace(.24, .11, 40))), W1, .05); c.add(ell((0, 0, 2.92), .19), W1, .05); c.bounds = np.array([-1., -1., -.05]), np.array([1., 1., 3.2]); return c
HARE, HAND, SWIRL = hare(), hand(), swirl(); HX, HY = -8.4, -11.2
topiary('topi_hare', HARE, HX, HY, shadow=False); topiary('topi_hand', HAND, -11.2, -16.2, r=.5, cards=30); topiary('topi_sw1', SWIRL, 2.7, -20.2, r=.7, cards=26); topiary('topi_sw2', SWIRL, -3.0, -19.9, r=.7, cards=26); topiary('topi_hare2', HARE, 1.0, 13.6, shadow=True)
def shade_textures():
    """silhouettes: one as it falls on the lawn, the rest as they hang on the line"""
    n = 256; atlas = np.zeros((n, n * 4)); r = np.random.default_rng(3)
    for i, c in enumerate((HARE, HAND, SWIRL)):
        lo, hi = c.bounds; X, Z = np.meshgrid(np.linspace(-1.15, 1.15, n), np.linspace(3.25, -.02, n)); m = np.full((n, n), 9.)
        for y in np.linspace(lo[1], hi[1], 14): m = np.minimum(m, c.eval(np.stack([X, np.full_like(X, y), Z], -1)))
        atlas[:, i * n:(i + 1) * n] = m
    X, Z = np.meshgrid(np.linspace(-1, 1, n), np.linspace(2, 0, n)); q = Clay(); q.add(ell((0, 0, .8), (.55, 1, .5)), np.ones(3)); q.add(path([(.45, 0, .7), (.75, 0, .8), (.86, 0, 1.15)], [.16, .11, .08]), np.ones(3)); q.add(ell((0, 0, 1.36), (.14, 1, .12)), np.ones(3), .05); q.add(ell((0, 0, 1.52), .07), np.ones(3)); q.add(path([(-.5, 0, 1.05), (-.85, 0, 1.0), (-.85, 0, .62), (-.5, 0, .55)], [.06] * 4), np.ones(3)); atlas[:, 3 * n:] = q.eval(np.stack([X, np.zeros_like(X), Z], -1))
    fray = (spectral(1024, 1.4, 4, 300, 5)[:n] - .5) * .10; a = np.clip(.5 - (atlas + fray) * 18, 0, 1); im = np.ones((n, n * 4, 4)); im[..., :3] = 1; im[..., 3] = a; save_img(TEX + '/shades.png', im)
    m = np.full((384, 256), 9.); X, S_ = np.meshgrid(np.linspace(-1.15, 1.15, 256), np.linspace(0, 7.2, 384)); hz = -TOSUN[:2] / np.linalg.norm(TOSUN[:2]); lat = np.array([-hz[1], hz[0]])                      # march each patch of lawn back toward the sun
    for t in np.linspace(0, 8.4, 90): P = np.stack([hz[0] * S_ + lat[0] * X + TOSUN[0] * t, hz[1] * S_ + lat[1] * X + TOSUN[1] * t, TOSUN[2] * t * np.ones_like(X)], -1); m = np.minimum(m, HARE.eval(P))
    a = np.clip(.5 - m * 16, 0, 1); im = np.ones((384, 256, 4)); im[..., 3] = a; save_img(TEX + '/shade_lawn.png', im); return hz, lat
hz, lat = shade_textures(); ROLL = 3.7
def lawnpt(x, s, up=.0): p = np.array([HX, HY]) + hz * s + lat * x; return np.array([p[0], p[1], float(gh(*p)) + up])
K.group('shade_lawn', light='none', shadow=False); K.add('shade_lawn', sheet_uv(lambda u, v: lawnpt(-1.15 + 2.3 * u, v * ROLL, .028), 9, 14, np.ones(3), lambda u, v: (u, 1 - v * ROLL / 7.2)), 'shade', True)
rc = lawnpt(0, ROLL, .17); g = K.group('shade_roll', rc); SH = hexc('#54403f')
K.add(g, tube([rc + np.array([*lat, 0]) * x for x in np.linspace(-.95, .95, 8)], [.165, .172, .168, .175, .17, .173, .168, .16], 14, SH, (3, 3)), 'felt', True)
for s in (-1, 1): K.add(g, tube([rc + np.array([*lat, 0]) * (s * .955) + (np.array([*hz, 0]) * math.cos(q) + np.array([0, 0, 1]) * math.sin(q)) * (.15 - .0085 * q) for q in np.linspace(0, 15, 40)], [.010] * 40, 4, SH * 1.7), 'felt', True)
for x in (-.5, .45): K.add(g, tube([rc + np.array([*lat, 0]) * x + (np.array([*hz, 0]) * math.cos(q) + np.array([0, 0, 1]) * math.sin(q)) * .18 for q in np.linspace(0, TAU, 15)], [.009] * 15, 5, CREAM), 'canvas', True)
K.anchors['roll'] = dict(p=rc.tolist(), axis=[*lat.tolist(), 0], dir=[*hz.tolist(), 0]); K.cyl(rc[0], rc[1], .5, -1, .34, 'cloth', id='shroll')
# washing line
A_, B_ = np.array([-12.2, -13.0]), np.array([-7.2, -19.4]); 
for p in (A_, B_): z = float(gh(*p)); K.add('st_props', plank((*p, z - .1), (p[0] + .05, p[1], 2.5), .11, .11, (0, 1, 0), WOODC, n=6), 'wood'); K.add('st_props', plank((*(p - (B_ - A_) / 16), 2.38), (*(p + (B_ - A_) / 16), 2.42), .07, .07, (0, 0, 1), WOODC), 'wood'); K.cyl(*p, .12, -1, 2.5, 'wood')
rope = [(*(A_ + (B_ - A_) * t), 2.44 - .28 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 17)]; K.add('st_props', tube(rope, [.012] * 17, 4, CREAM), 'canvas', True)
rp = lambda t: np.array([*(A_ + (B_ - A_) * t), 2.44 - .28 * math.sin(math.pi * t)]); ld = unit(np.array([*(B_ - A_), 0]))
for i, t in enumerate((.15, .36, .59, .82)):
    h_ = 1.75; w_ = 1.35; c = rp(t); g = K.group(f'shade_{i}', c, light='none', shadow=False); K.add(g, sheet_uv(lambda u, v: c + ld * (u - .5) * w_ + [0, 0, -.02 - v * h_ - .05 * math.sin(u * math.pi) * (1 - v)], 8, 10, np.ones(3), lambda u, v, i=i: ((i + .01 + u * .98) / 4, .99 - v * .98)), 'shade_cloth', True)
    for s in (-.36, .36): q = c + ld * s * w_ * (.45 if i == 1 else .8 if i == 3 else .5); K.add('st_props', plank(q + [0, 0, -.09], q + [0, 0, .05], .03, .03, ld, BUT), 'wood')
K.add('st_props', lathe((-8.9, -18.6, float(gh(-8.9, -18.6))), [(.26, 0), (.34, .3), (.36, .32), (.33, .30), (.24, .05)], hexc('#b98a5a'), 14, (3, 3)), 'canvas', True); K.add('st_props', ball((-8.9, -18.6, .28), (.29, .29, .12), SH, 12, 6), 'felt', True); K.cyl(-8.9, -18.6, .38, -1, .45, 'cloth', id='basket')
sg = np.array([-5.3, -15.2]); K.add('st_props', plank((*sg, -.1), (*sg, .75), .06, .05, (0, 1, 0), WOODC), 'wood'); sign('st_props', 'keep', (sg[0], sg[1] - .04, .84), .52, .24, (.97, -.24, .03), (0, 0, 1), TEAL); K.cyl(*sg, .1, -1, .9, 'wood')

# =================================================================== the pond
px, py, pa, pb = POND
for i in range(30):
    a = TAU * i / 30; r_ = 1.075; x, y = px + math.cos(a) * pa * r_, py + math.sin(a) * pb * r_; K.add('st_stone', slab((x, y, .10 + rnd.normal(0, .02)), (.52, rnd.uniform(.78, .98), .36), .10, (3, 4, 3), rotm(rnd.normal(0, .04), rnd.normal(0, .05), math.atan2(math.sin(a) * pa, math.cos(a) * pb)), STONE * rnd.uniform(.82, 1.05), .03, .6, i), 'stone', True)
for i in range(14): a = TAU * (i + .5) / 14; K.box(px + math.cos(a) * pa * 1.04, py + math.sin(a) * pb * 1.04, .34, 1.02, math.atan2(math.sin(a) * pa, math.cos(a) * pb), -1, .30, 'stone', id='rim', climb=0)
K.group('water', light='none', shadow=False); K.add('water', facing(sheet_uv(lambda u, v: (px + math.cos(u * TAU) * pa * 1.02 * v, py + math.sin(u * TAU) * pb * 1.02 * v, .06), 33, 7, np.ones(3), lambda u, v: (.5 + .5 * math.cos(u * TAU) * v, .5 + .5 * math.sin(u * TAU) * v)), (0, 0, 1)), 'water', True)
pads = []
for i in range(60):
    a, q = rnd.uniform(0, TAU), rnd.uniform(.15, .9) ** .6; x, y, r_ = px + math.cos(a) * pa * q, py + math.sin(a) * pb * q, rnd.uniform(.22, .46)
    if all(math.hypot(x - u, y - v) > r_ + w + .03 for u, v, w in pads) and q < .92: pads.append((x, y, r_))
for i, (x, y, r_) in enumerate(pads[:22]):
    g = K.group(f'pad_{i}', (x, y, .075), extras=dict(r=r_)); a0 = rnd.uniform(0, TAU); gc = [hexc('#8f924a'), hexc('#aaa055'), hexc('#767c40'), hexc('#b8a25c')][rnd.integers(4)]
    K.add(g, facing(sheet(lambda u, v: (x + math.cos(a0 + .25 + u * (TAU - .5)) * r_ * v, y + math.sin(a0 + .25 + u * (TAU - .5)) * r_ * v, .078 + .035 * v ** 6 + .008 * math.sin(u * 40) * v), 22, 5, lambda u, v: gc * (.7 + .5 * v) * (1 + .12 * math.sin(u * 40)), (2, .6)), (0, 0, 1)), 'felt', True)
for i, (x, y, r_) in enumerate([p for p in pads if p[2] > .27][:7]):
    g = K.group(f'lily_{i}', (x + .05, y, .10)); pc = [hexc('#f2c2c0'), hexc('#f6e3c0'), hexc('#d98fa8')][i % 3]; base = np.array([x + .05, y, .10])
    for ring, (n, L_, el) in enumerate(((8, .24, .35), (7, .20, .85), (5, .14, 1.2))):
        for k in range(n):
            a = TAU * (k + ring * .5) / n; d = np.array([math.cos(a), math.sin(a), 0]); s_ = np.array([-d[1], d[0], 0]); q = sheet(lambda u, v: base + d * L_ * v * math.cos(el * v ** .6) + s_ * (u - .5) * .13 * math.sin(math.pi * (.12 + .82 * v)) + np.array([0, 0, 1]) * (L_ * v * math.sin(el) + .02 * ring + abs(u - .5) * .03), 4, 5, lambda u, v: mix(pc * 1.1, ROSE, .55 * (1 - v)), (.3, .3)); K.add(g, q, 'felt', True); K.add(g, flip(q), 'felt', True)
    K.add(g, ball(base + [0, 0, .07], .04, BUT * 1.2, 8, 6), 'felt', True)
K.anchors['pond'] = list(POND)
for i in range(34):
    a = rnd.choice([rnd.uniform(.2, 1.3), rnd.uniform(3.3, 4.3), rnd.uniform(2.2, 2.8)]); q = rnd.uniform(.84, .95); K.card('c_grass', (px + math.cos(a) * pa * q, py + math.sin(a) * pb * q, -.05), .8, rnd.uniform(.9, 1.4), rnd.uniform(0, 3.1), tint=(.95, 1, .9))
def lamp(x, y, i):
    z = float(gh(x, y)); K.add('st_props', tube([(x, y, z), (x, y, 1.6), (x + .02, y, 2.2), (x + .22, y, 2.5), (x + .46, y, 2.42), (x + .5, y, 2.28)], [.055, .035, .032, .028, .024, .02], 8, IRON), 'metal', True); K.add('st_props', lathe((x, y, z), [(.16, 0), (.15, .08), (.07, .16), (.05, .3)], IRON, 10), 'metal', True)
    c = np.array([x + .5, y, 1.98]); K.add('st_props', lathe(c + [0, 0, .20], [(.15, 0), (.10, .06), (.03, .10), (.015, .14)], TEAL * .8, 6), 'metal'); K.add('st_props', lathe(c - [0, 0, .06], [(.02, -.04), (.09, 0), (.10, .02)], TEAL * .8, 6), 'metal')
    for k in range(6): a = TAU * k / 6; K.add('st_props', tube([c + [math.cos(a) * .095, math.sin(a) * .095, -.05], c + [math.cos(a) * .13, math.sin(a) * .13, .20]], [.008, .008], 4, TEAL * .8), 'metal')
    K.add('g_lamp2', ball(c + [0, 0, .06], (.055, .055, .085), BUT * 2.2, 10, 7), 'lamp', True); K.anchors.setdefault('lamps', []).append(c.tolist()); K.cyl(x, y, .13, -1, 2.6, 'metal', id=f'lamp{i}')
def lantern(x, y, z, hy):                 # hung out of the hedge on a bent iron arm, for whoever was having tea
    K.add('st_props', tube([(x + .06, hy, z + .42), (x + .03, hy - .30, z + .56), (x, y + .10, z + .52), (x, y, z + .42), (x, y, z + .32)], [.022, .02, .016, .012, .010], 7, IRON), 'metal', True); c = np.array([x, y, z])
    K.add('st_props', lathe(c + [0, 0, .20], [(.17, 0), (.11, .06), (.03, .11), (.012, .16)], TEAL * .8, 8), 'metal'); K.add('st_props', lathe(c - [0, 0, .06], [(.02, -.05), (.11, 0), (.12, .02)], TEAL * .8, 8), 'metal')
    for k in range(6): a = TAU * k / 6; K.add('st_props', tube([c + [math.cos(a) * .112, math.sin(a) * .112, -.05], c + [math.cos(a) * .15, math.sin(a) * .15, .20]], [.009, .009], 4, TEAL * .8), 'metal')
    K.add('g_lamp2', ball(c + [0, 0, .06], (.07, .07, .10), BUT * 2.4, 10, 7), 'lamp', True); K.anchors.setdefault('lamps', []).append(c.tolist())
lamp(7.0, -16.4, 0); lamp(14.9, -4.6, 1); lamp(1.9, -7.4, 2); lamp(-4.6, 8.0, 3); lantern(11.78, 5.35, 1.72, 6.05); lantern(4.86, -.52, 2.02, -.04)

# =================================================================== nobody in particular
nx_, ny_ = 4.3, -6.6; fz = rotm(0, 0, -.65)
def bust():
    K.add('st_stone', slab((nx_, ny_, .16), (.86, .86, .34), .06, (4, 4, 3), fz, STONE * .9, .02, .6, 61), 'stone', True); K.add('st_stone', slab((nx_, ny_, .66), (.60, .60, .74), .05, (4, 4, 5), fz, STONE, .015, .6, 62), 'stone', True); K.add('st_stone', slab((nx_, ny_, 1.08), (.74, .74, .12), .04, (4, 4, 2), fz, STONE * 1.05, .012, .6, 63), 'stone', True)
    o = np.array([nx_, ny_, 1.13]); c = Clay(); S1 = STONE * 1.05
    c.add(ell((0, .02, .10), (.33, .20, .18)), S1); c.add(cap((0, 0, .15), (0, 0, .34), .085, .085), S1, .06); c.add(ell((0, -.01, .52), (.165, .185, .22)), S1, .04); c.add(ell((0, -.19, .49), (.032, .05, .05)), S1, .04)
    for s in (1, -1): c.add(ell((s * .175, .02, .50), (.03, .05, .075)), S1, .02); c.add(ell((s * .068, -.150, .575), (.055, .035, .018)), S1, .03); c.cut(ell((s * .066, -.190, .525), (.042, .035, .030)), .015)
    c.cut(path([(-.05, -.195, .395), (0, -.20, .388), (.05, -.195, .395)], [.008] * 3), .012); c.add(ell((0, .03, .70), (.24, .24, .03)), S1, .03); c.add(ell((0, .03, .78), (.15, .15, .12)), S1, .04)
    v, f, cc = c.mesh((-.42, -.34, -.08), (.42, .32, .96), .017, 3000); K.add('st_stone', ((v @ fz.T) + o, f, uv_box(v, f, 1.1), cc), 'stone', True)
    for s, n in ((1, 'L'), (-1, 'R')):
        e = np.array([s * .066, -.156, .525]); w = (fz @ e) + o; g = K.group('nob_eye' + n, w); q = eyeball((0, 0, 0), .034); K.add(g, (q[0] @ fz.T + w, *q[1:]), 'eye_misc', True); g = K.group('nob_lid' + n, w); q = ball((0, 0, 0), .0375, S1 * .97, 12, 6, rotm(-.95, 0, 0), (0, 1.62), 1.2); K.add(g, (q[0] @ fz.T + w, *q[1:]), 'stone', True)
    ring = [(fz @ np.array([math.cos(q) * .135, math.sin(q) * .13, .25 + .02 * math.sin(q * 2)])) + o for q in np.linspace(0, TAU, 17)]; K.add('st_props', tube(ring, [.055] * 17, 9, np.array([ROSE if (i // 2) % 2 else BUT for i in range(17)]), (5, 5)), 'knit', True)
    K.add('st_props', tube([(fz @ np.array(q)) + o for q in ((.05, -.16, .26), (.07, -.24, .12), (.06, -.27, -.06), (.08, -.40, -.16), (.075, -.41, -.34))], [(.05, .02), (.058, .02), (.06, .02), (.062, .02), (.064, .02)], 8, np.array([BUT, ROSE, BUT, ROSE, BUT]), (5, 5), ex=tuple(fz @ np.array([1., 0, 0]))), 'knit', True)
    c0 = np.array([nx_, ny_, .72]) + fz @ np.array([0, -.312, 0]); sign('st_props', 'nobody', c0, .44, .14, fz @ np.array([1., 0, 0]), (0, 0, 1), frame=False, off=.004); K.cyl(nx_, ny_, .48, -1, 2.0, 'stone', id='nobody'); K.anchors['nobody'] = dict(p=(o + [0, 0, .52]).tolist(), rot=-.65)
bust()

# =================================================================== where we come in
def spawn_door():
    y = -31.42; g = 'st_props'; K.add('st_stone', slab((0, y - .1, 1.2), (1.9, .5, 2.5), .06, (5, 2, 7), None, STONE * .9, .02, .5, 71), 'stone', True); K.group('door_in', (.5, y + .22, .1))
    for i in range(6): x = -.42 + i * .168; K.add('door_in', plank((x, y + .22, .08), (x, y + .22, 2.02), .162, .05, (0, 1, 0), mix(TEAL, hexc('#3f6f78'), rnd.random()), n=6), 'wood')
    for x in (-.58, .58): K.add(g, plank((x, y + .2, 0), (x, y + .2, 2.1), .15, .14, (0, 1, 0), CREAM * .85, n=5), 'wood')
    K.add(g, plank((-.72, y + .2, 2.12), (.72, y + .2, 2.15), .17, .16, (0, 1, 0), CREAM * .85, n=5), 'wood'); K.add('door_in', ball((-.36, y + .30, 1.0), .042, BRASS, 9, 7), 'metal', True); K.add('door_in', plank((.0 - .13, y + .255, .86), (.13, y + .255, .86), .05, .012, (0, 1, 0), BRASS), 'metal')
    sign(g, 'num1', (0, y + .29, 2.32), .2, .2, (-1, 0, 0), (0, 0, 1), TEAL); g2 = K.group('sign_five', (0, y + .27, 1.72)); sign(g2, 'five', (0, y + .28, 1.42), .46, .28, (-1, 0, .03), (.03, 0, 1), PAPER, frame=False); K.add(g2, tube([(-.2, y + .275, 1.55), (0, y + .27, 1.74), (.2, y + .275, 1.55)], [.005] * 3, 4, CREAM), 'canvas')
    K.add(g, slab((0, y + .75, .03), (1.05, .6, .05), .02, (5, 3, 2), None, hexc('#a86a5a'), .006, 2.5, 72), 'canvas'); K.box(0, y, .95, .30, 0, -1, 2.5, 'wood', id='door_in')
    c = np.array([-1.05, y + .35, 2.15]); K.add(g, tube([(-1.05, y + .1, 2.5), (-1.05, y + .35, 2.55), (-1.05, y + .35, 2.38)], [.018] * 3, 6, IRON), 'metal'); K.add(g, lathe(c + [0, 0, .16], [(.14, 0), (.09, .06), (.02, .1)], TEAL * .8, 6), 'metal'); K.add('g_lamp2', ball(c, (.06, .06, .10), BUT * 2.2, 10, 7), 'lamp', True); K.anchors['lamps'].append(c.tolist())
PAPER = hexc('#ecd9b0'); spawn_door()
# washing across the street
for a, b, z0, z1, seed in (((-1.8, -29.0), (2.0, -29.6), 5.6, 6.0, 2),):
    r = np.random.default_rng(seed); L_ = np.array([*a, z0]), np.array([*b, z1]); q = lambda t, L_=L_: L_[0] * (1 - t) + L_[1] * t - np.array([0, 0, .3 * math.sin(math.pi * t)]); K.add('st_props', tube([q(t) for t in np.linspace(0, 1, 11)], [.011] * 11, 4, CREAM), 'canvas')
    for t in np.arange(.12, .95, .19):
        cl = [ROSE, CREAM, hexc('#c4a56a'), hexc('#d99a55'), TEAL * 1.2][r.integers(5)]; w_, h_ = r.uniform(.42, .66), r.uniform(.55, .95); c = q(t); dr = unit(L_[1] - L_[0]); s = sheet(lambda u, v: c + dr * (u - .5) * w_ * (1 - .25 * abs(v - .5)) + [0, .05 * math.sin(u * 9 + v * 3), -v * h_], 7, 6, lambda u, v: cl * (1 if int(v * 7) % 2 or r.random() < 2 else .8), (1.2, 1.4)); m = ['canvas', 'knit'][r.integers(2)]; K.add('st_props', s, m, True); K.add('st_props', flip(s), m, True)

# =================================================================== the private side
def bed(x, y, w, d, rot, kinds, seed):
    R = rotm(0, 0, rot); o = np.array([x, y, 0]); r = np.random.default_rng(seed); P = lambda a, b, c: R @ np.array([a, b, c]) + o
    for s in (-1, 1): K.add('st_props', plank(P(-w / 2, s * d / 2, .17), P(w / 2, s * d / 2, .17), .36, .07, R @ np.array([0, 1., 0]), hexc('#9a7458'), n=5), 'wood'); K.add('st_props', plank(P(s * w / 2, -d / 2, .17), P(s * w / 2, d / 2, .17), .36, .07, R @ np.array([1., 0, 0]), hexc('#9a7458'), n=4), 'wood')
    K.add('st_props', sheet(lambda u, v: P((u - .5) * w, (v - .5) * d, .28 + .05 * math.sin(u * 19) * math.sin(v * 9)), 12, 7, hexc('#5a3d42'), (3, 2)), 'felt', True)
    for _ in range(int(w * d * 5)): q = P(r.uniform(-.46, .46) * w, r.uniform(-.44, .44) * d, .22); K.card(kinds[r.integers(len(kinds))], q, r.uniform(.6, .85), r.uniform(.6, 1.05), r.uniform(0, 3.1))
    K.box(x, y, w / 2, d / 2, rot, -1, .36, 'wood', id='bed', climb=0)
bed(-6.6, 5.0, 3.4, 1.3, .08, ('c_fox', 'c_fox', 'c_grass'), 1); bed(3.1, 12.2, 1.3, 3.8, -.05, ('c_daisy', 'c_grass'), 2); bed(-10.6, 9.6, 1.4, 4.2, .04, ('c_fox', 'c_daisy'), 3)
# potting table
tx, ty = 2.2, 6.0; K.add('st_props', plank((tx - .85, ty, .74), (tx + .85, ty, .74), .72, .06, (0, 0, 1), hexc('#b08a66'), n=5), 'wood'); [K.add('st_props', plank((tx + a * .74, ty + b * .27, 0), (tx + a * .74, ty + b * .27, .72), .09, .09, (0, 1, 0), hexc('#8a6a52')), 'wood') for a in (-1, 1) for b in (-1, 1)]; K.box(tx, ty, .9, .38, 0, -1, .78, 'wood', id='table')
def pot(g, x, y, z, s, col, plant=None):
    K.add(g, lathe((x, y, z), [(s * .66, 0), (s * .90, s * 1.35), (s * 1.06, s * 1.36), (s * 1.08, s * 1.72), (s * .94, s * 1.72), (s * .86, s * 1.5)], col, 14), 'clay', True); K.add(g, lathe((x, y, z + s * 1.5), [(s * .9, 0), (s * .4, .02)], hexc('#5a3d42'), 12), 'felt', True)
    if plant: K.card(plant, (x, y, z + s * 1.4), s * 3.6, s * 4.2, rnd.uniform(0, 3), grp='c_' + g if g.startswith('mpot') else 'cards'); K.card(plant, (x, y, z + s * 1.4), s * 3.2, s * 3.8, rnd.uniform(0, 3) + 1.5, grp='c_' + g if g.startswith('mpot') else 'cards')
for x, y, s, c, p in ((1.6, 6.1, .12, TERRA, 'c_daisy'), (2.0, 5.88, .09, CREAM * .8, None), (2.5, 6.15, .14, TEAL, 'c_fox'), (2.85, 5.9, .10, TERRA * .85, 'c_grass')): pot('st_props', x, y, .77, s, c, p)
for x, y, s, c, p in ((3.0, 4.3, .20, TERRA, 'c_grass'), (6.55, 4.5, .24, TERRA * .9, 'c_fox'), (3.55, 3.95, .15, ROSE * .9, 'c_daisy'), (-.35, 2.4, .26, TERRA, 'c_fox'), (-3.75, 2.4, .26, TERRA * .9, 'c_fox')): pot('st_props', x, y, .0, s, c, p); K.cyl(x, y, s * 1.1, -1, s * 1.8, 'clay', id='pot')
K.group('mpot', (5.12, 4.95, 0)); pot('mpot', 5.12, 4.95, .02, .19, hexc('#d08a5a'), 'c_daisy')          # the pot that gets moved
def watering(x, y, z, a, col):
    R = rotm(0, 0, a); o = np.array([x, y, z]); P = lambda *q: R @ np.array(q, float) + o; K.add('st_props', lathe(o, [(.13, 0), (.14, .02), (.13, .24), (.11, .28), (.09, .285), (.09, .25)], col, 14), 'metal', True); K.add('st_props', tube([P(.12, 0, .06), P(.26, 0, .16), P(.40, 0, .34)], [.032, .024, .02], 8, col), 'metal', True); K.add('st_props', lathe(P(.40, 0, .33), [(.02, 0), (.065, .06), (.06, .07)], BRASS, 10, rot=R @ rotm(0, .75, 0)), 'metal', True); K.add('st_props', tube([P(-.12, 0, .08), P(-.26, 0, .18), P(-.20, 0, .34), P(.0, 0, .38), P(.08, 0, .28)], [.014] * 5, 6, col), 'metal', True)
watering(1.0, 4.9, .02, 2.2, TEAL); watering(-5.4, 6.6, .06, .5, ROSE * .9); watering(3.3, -.42, .02, -.5, hexc('#c98f62'))
# the linen press, where shadows go
lx, ly = -11.2, 4.7; LR = rotm(0, 0, .55); LP = lambda *q: LR @ np.array(q, float) + np.array([lx, ly, .06]); lc = hexc('#a87e54') * .9
for x in (-.75, .75): K.add('st_props', plank(LP(x, 0, 0), LP(x, 0, 2.3), .62, .06, LR @ np.array([1., 0, 0]), lc, n=6), 'wood')
for z in (.1, .62, 1.12, 1.62, 2.28): K.add('st_props', plank(LP(-.75, 0, z), LP(.75, 0, z), .62, .045, (0, 0, 1), lc * 1.05, n=5), 'wood')
K.add('st_props', plank(LP(-.75, .30, 1.2), LP(.75, .30, 1.2), 2.3, .04, LR @ np.array([0, 1., 0]), lc * .7, n=6), 'wood'); K.add('st_props', plank(LP(-.9, -.02, 2.36), LP(.9, -.02, 2.36), .76, .10, (0, 0, 1), lc * 1.15, n=6), 'wood')
for z in (.13, .65, 1.15, 1.65):
    for x in (-.46, .0, .46):
        n = int(rnd.integers(3, 7))
        for k in range(n): K.add('st_props', slab(LP(x + rnd.normal(0, .012), -.02, z + .045 + k * .058), (.40, .46, .052), .024, (4, 4, 2), LR @ rotm(0, 0, rnd.normal(0, .04)), SH * rnd.uniform(.8, 1.35), .006, 2.4, k), 'felt', True)
        c = LP(x, -.27, z + .10); K.add('st_props', plank(c + LR @ np.array([-.05, 0, 0]), c + LR @ np.array([.05, 0, 0]), .06, .006, LR @ np.array([0, 1., 0]), CREAM), 'canvas')
for s in (-1, 1): a = .9; d = np.array([s * math.sin(a) * .0 + s * .30, -.68, 0]); K.add('st_props', plank(LP(s * .77 + s * .16, -.62, .1), LP(s * .77 + s * .16, -.62, 2.28), .74, .045, LR @ rotm(0, 0, s * 1.33) @ np.array([0, 1., 0]), lc * 1.05, n=6), 'wood')
sign('st_props', 'shadows', LP(0, -.42, 2.52), .86, .22, LR @ np.array([1., 0, 0]), (0, 0, 1), TEAL); K.box(lx, ly, .85, .36, .55, -1, 2.5, 'cloth', id='press'); K.anchors['press'] = [lx, ly, 0]
# the plant label, stuck in the bed nearest the press
g = K.group('label', (-9.35, 8.0, .0), light='ao'); L0 = np.array([-9.35, 8.0, .0]); K.add(g, plank(L0 + [0, 0, .0], L0 + [0, 0, .42], .045, .016, (0, 1, 0), CREAM * .9), 'wood')
def lab(n, s): a, b, c, d = UVS[n]; P = lambda x, z: L0 + [x * s, -.013 * s, .56 + z]; return quad([P(-.17, -.11), P(.17, -.11), P(.17, .11), P(-.17, .11)], (1, 1, 1), ((a, b), (c, b), (c, d), (a, d)))
K.add(g, plank(L0 + [-.18, 0, .56], L0 + [.18, 0, .56], .24, .016, (0, 1, 0), CREAM * .8), 'wood'); K.add(g, lab('label_a', 1), 'signs'); K.add(g, lab('label_b', -1), 'signs')
K.anchors['label'] = L0.tolist()

# --- the terrace: low climb, long look
TZ = 1.05
for i in range(18): x = -12.2 + i * 1.0; [K.add('st_stone', slab((x + (.5 if j % 2 else 0), 16.1, .17 + j * .35), (rnd.uniform(.9, 1.04), .42, .36), .06, (4, 2, 3), rotm(0, 0, rnd.normal(0, .02)), STONE * rnd.uniform(.85, 1.03), .018, .6, i * 5 + j), 'stone', True) for j in range(3)]
K.add('st_terr', opening(sheet_uv(lambda u, v: (-12.8 + 18.6 * u, 15.98 + 5.0 * v, TZ + .02 + .012 * math.sin(u * 40) * math.sin(v * 13)), 40, 12, np.array([1., .96, .95]), lambda u, v: (18.6 * u * .36, 5.0 * v * .36)), (*WELL, TZ), np.eye(3), (-.61, -.61, -1), (.61, .61, 1)), 'paving', True); K.box(-3.5, 18.6, 9.4, 2.6, 0, -1, TZ, 'stone', id='terrace', climb=1)
for i in range(4): z = TZ * (i + 1) / 5; K.add('st_stone', slab((-3.4, 15.75 - (3 - i) * .36, z / 2), (2.3, .40, z), .04, (7, 2, 3), None, STONE * rnd.uniform(.95, 1.05), .012, .6, 90 + i), 'stone', True); K.box(-3.4, 15.75 - (3 - i) * .36, 1.15, .2, 0, -1, z, 'stone', id='step')
GX0, GX1 = -11.95, -10.75                                                # the way down: a small gate at the west end
for i in range(15):                                                  # parapet: bulbous balusters
    x = -12.2 + i * 1.22
    if GX0 - .25 < x < GX1 + .25: continue
    K.add('st_stone', lathe((x, 20.55, TZ), [(.12, 0), (.12, .07), (.07, .11), (.15, .30), (.13, .40), (.06, .56), (.10, .64), (.11, .70)], STONE * rnd.uniform(.9, 1.05), 10, (1, 1)), 'stone', True)
K.add('st_stone', slab(((GX1 + 5.8) / 2, 20.55, TZ + .78), (5.8 - GX1, .46, .16), .05, (24, 3, 2), None, STONE * 1.05, .02, .6, 99), 'stone', True); K.box((GX1 + 5.9) / 2, 20.6, (5.9 - GX1) / 2, .26, 0, -1, TZ + .86, 'stone', id='parapet')
K.add('st_stone', slab(((GX0 - 12.8) / 2, 20.55, TZ + .78), (GX0 + 12.8, .46, .16), .05, (3, 3, 2), None, STONE * 1.05, .02, .6, 98), 'stone', True); K.box((GX0 - 12.9) / 2, 20.6, (GX0 + 12.9) / 2, .26, 0, -1, TZ + .86, 'stone', id='parapet')
for x in (GX0 - .10, GX1 + .10): K.add('st_stone', slab((x, 20.55, TZ + .62), (.42, .52, 1.26), .05, (3, 3, 6), None, STONE * 1.03, .015, .6, int(x * 9) + 200), 'stone', True); K.add('st_stone', slab((x, 20.55, TZ + 1.29), (.52, .62, .12), .04, (3, 3, 2), None, STONE * 1.08, .01, .6, int(x * 9) + 210), 'stone', True); K.add('st_stone', ball((x, 20.55, TZ + 1.51), .175, STONE * 1.06, 14, 10), 'stone', True); K.box(x, 20.55, .22, .27, 0, -1, TZ + 1.3, 'stone', id='gatepost')
def tgate():
    w = GX1 - GX0 - .24; o = np.array([GX0 + .12, 20.55, TZ + .06]); g = K.group('tgate', o); Q = lambda x, z: o + [x, 0, z]
    for z in (.08, .86): K.add(g, plank(Q(0, z), Q(w, z), .045, .03, (0, 1, 0), IRON * 1.1, n=4), 'metal', True)
    for i in range(7): x = .05 + (w - .1) * i / 6; top = 1.02 + .16 * math.sin(math.pi * i / 6); K.add(g, tube([Q(x, .02), Q(x, top)], [.013, .011], 6, IRON), 'metal', True); K.add(g, ball(Q(x, top + .02), .024, BRASS * .9, 7, 5), 'metal', True)
    for s in (-1, 1): c = Q(w / 2 + s * w * .21, .47); K.add(g, tube([c + [s * .17 * math.cos(t) * (1 - t / 9), 0, .17 * math.sin(t) * (1 - t / 9)] for t in np.linspace(0, 7.2, 22)], [.011] * 22, 5, IRON * 1.1), 'metal', True)
    K.add(g, ball(Q(w - .06, .60) - [0, .05, 0], .030, BRASS, 8, 6), 'metal', True); K.anchors.setdefault('doors', {})['tgate'] = dict(p=(o + [0, 0, 0]).tolist(), d=[1, 0, 0], w=round(w, 3))
    for i in range(9): z = TZ - .02 - i * .155; y = 20.98 + i * .31; K.add('st_stone', slab(((GX0 + GX1) / 2, y, z - .5), (1.5, .36, 1.), .04, (5, 2, 3), None, STONE * rnd.uniform(.92, 1.04), .014, .6, 240 + i), 'stone', True); K.box((GX0 + GX1) / 2, y, .60, .20, 0, -3, z, 'stone', id='down')
    for s, x in ((-1, GX0 - .28), (1, GX1 + .28)): K.add('st_stone', slab((x, 22.4, -.10), (.34, 3.3, 1.7), .06, (2, 8, 5), rotm(-.44, 0, 0), STONE * .95, .03, .6, 260 + s), 'stone', True)
tgate()
for x in (-9.2, 1.8): K.add('st_stone', slab((x, 20.5, TZ + .5), (.8, .8, 1.02), .06, (4, 4, 4), None, STONE, .015, .6, int(x) + 80), 'stone', True); pot('st_props', x, 20.5, TZ + 1.0, .24, TERRA, 'c_fox')
K.anchors['far_mark'] = 1; 
def bell_mark():
    global sp_done; c = np.array([-3.4, 20.55 - .245, TZ + .0]); 
    K.add('st_stone', slab((-3.4, 20.52, TZ + .44), (.72, .50, .80), .05, (4, 3, 4), None, STONE * 1.02, .01, .6, 101), 'stone', True)
bell_mark(); mark('m_terrace', (-3.4, 20.255, TZ + .47), (1, 0, 0), (0, 0, 1), hexc('#b7a690'), 1, 'bell')
def stairhead(R=.60, n=15, share=.45, rise=.21):
    """the top of the stair that begins in the town's bell tower (borough.py): steps going down and round towards a light, a ring of old stones, and a lid with a bell on it, which the game slides aside"""
    z = TZ + .02; c = np.array([*WELL, z]); q = np.random.default_rng(31); P3 = lambda r, a, h: c + [r * math.cos(a), r * math.sin(a), h]
    spiral(K, 'st_well', c, R, z - 3.6, z + .03, c + [.30, -.24, -1.45], STONE, .6, n, 2.6 - share * (n - .5), share, rise, base=z - rise * (n + 1), newel=.06, amb=(.16, .10, .08), glow=(3.8, 1.9, .7), reach=1.0, sky=(1.15, .74, .46), wall=.72, tread=1.5, riser=.55, steps='stone')
    e = np.cumsum(q.uniform(.8, 1.2, 11)); e = np.concatenate([[0], e / e[-1] * TAU])
    for a, b in zip(e[:-1], e[1:]):                        # the ring, each stone its own height
        a, b = a + .007, b - .007; h = .05 + q.normal(0, .008); r0, r1 = .575 + q.uniform(0, .012), .925 + q.uniform(-.03, .03); T_ = np.linspace(a, b, 4); k = q.uniform(.9, 1.08); top = STONE * 1.04 * k; side = STONE * .78 * k
        for s, t in zip(T_[:-1], T_[1:]):
            m = (s + t) / 2; o = np.array([math.cos(m), math.sin(m), 0]); w = lambda *p: np.array([[(r * .6 * math.cos(x) + a, r * .6 * math.sin(x) + b) for r, x in p]])
            K.add('st_kerb', facing((np.array([P3(r0, s, h), P3(r1, s, h), P3(r1, t, h), P3(r0, t, h)]), np.array([[0, 1, 2, 3]]), w((r0, s), (r1, s), (r1, t), (r0, t)), np.tile(top, (4, 1))), (0, 0, 1)), 'stone')
            for r, d in ((r0, -1), (r1, 1)): K.add('st_kerb', facing((np.array([P3(r, s, -.10), P3(r, t, -.10), P3(r, t, h), P3(r, s, h)]), np.array([[0, 1, 2, 3]]), np.array([[(s * r * .6, 0), (t * r * .6, 0), (t * r * .6, .09), (s * r * .6, .09)]]), np.tile(side, (4, 1))), o * d), 'stone')
        for x, d in ((a, -1), (b, 1)): K.add('st_kerb', facing((np.array([P3(r0, x, -.04), P3(r1, x, -.04), P3(r1, x, h), P3(r0, x, h)]), np.array([[0, 1, 2, 3]]), np.array([[(0, 0), (.17, 0), (.17, .05), (0, .05)]]), np.tile(side * .8, (4, 1))), np.array([-math.sin(x), math.cos(x), 0]) * d), 'stone')
    g = K.group('bell_lid', c); L_ = hexc('#c9b89c') * 1.12; v, f, u, k = lathe(c + [0, 0, -.035], [(.50, 0), (.555, .012), (.568, .03), (.566, .078), (.545, .094), (.50, .098), (.49, .090), (.47, .090), (.46, .099), (.30, .103), (.15, .105), (1e-4, .106)], np.array([L_ * k for k in (.6, .6, .7, .95, 1.1, 1.06, .62, .62, 1.06, 1.04, 1.03, 1.03)]), 30, (3, .1), capA=True, capB=False); top = v[f][..., 2].min(1) > z + .05; u[top] = (v[f][top][..., :2] - c[:2]) * .6; K.add(g, (v, f, u, k), 'stone', True)
    B = [(-.045, -.045), (-.040, -.030), (-.030, -.005), (-.026, .025), (-.014, .046), (.014, .046), (.026, .025), (.030, -.005), (.040, -.030), (.045, -.045), (.0, -.050), (-.02, -.048), (-.045, -.045)]
    for s in (B, [(.013 * math.cos(t), .062 + .013 * math.sin(t)) for t in np.linspace(0, TAU, 9)], [(-.013, -.052), (-.010, -.066), (0, -.071), (.010, -.066), (.013, -.052)]): K.add(g, tube([c + [x * 4.6, y * 4.6 - .01, .066] for x, y in s], [.012] * len(s), 6, L_ * .42), 'stone', True)
stairhead()

# =================================================================== the rest of the kingdom: a maze as far as the evening goes, and a town at the other end of it
far = np.random.default_rng(12); K.group('far'); K.group('far_lamp', light='none', shadow=False); HILL = np.array([31., 152.])
sm = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def fz(x, y): x, y = np.asarray(x, float), np.asarray(y, float); r2 = ((x - HILL[0]) / 1.5) ** 2 + (y - HILL[1]) ** 2; return -.12 - 6.6 * sm(y, 21.8, 31) + 22 * np.clip((y - 34) / 100, 0, 1.25) ** 1.12 + 7 * np.exp(-r2 / (2 * 17. ** 2)) + 1.3 * n3(np.stack(np.broadcast_arrays(x, y, 0. * x), -1), .05, 3) * sm(y, 30, 50) - 14 * sm(y, 168, 215)
def warp(x, y): x, y = np.asarray(x, float), np.asarray(y, float); return x + 5 * np.sin(y * .043 + .6) + 2.2 * np.sin(y * .12) + .14 * (y - 60), y + 3.6 * np.sin(x * .05) + 1.6 * np.sin(x * .13 + 1)
def lamp_quad(c, n, q, h, k): n = unit(np.array([*n, 0.])); t = np.array([-n[1], n[0], 0]); c = np.array(c, float); K.add('far_lamp', facing(quad([c - t * q, c + t * q, c + t * q + [0, 0, h], c - t * q + [0, 0, h]], BUT * k * [1.15, .85, .6]), n), 'lamp')
def farland():
    X, Y = np.meshgrid(np.linspace(-120, 150, 70), np.concatenate([np.linspace(21.8, 34, 9), np.linspace(38, 215, 46)])); V = np.stack([X, Y, fz(X, Y)], -1).reshape(-1, 3); n_, m_ = X.shape; ix = np.arange(n_ * m_).reshape(n_, m_); F = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4)
    K.add('far', facing((V, F, V[F][..., :2] * .11, np.tile([.78, .55, .29], (len(V), 1)) * (1 + .22 * n3(V, .09, 4))[:, None]), (0, 0, 1)), 'plaster', True)
    cs, nx, ny, x0, y0 = 7.4, 28, 17, -92., 31.; vis = np.zeros((nx, ny), bool); H = np.ones((nx, ny + 1), bool); Vw = np.ones((nx + 1, ny), bool); st = [(nx // 2, 0)]; vis[st[0]] = True            # a proper one: there is a way through it
    while st:
        i, j = st[-1]; nb = [(a, b) for a, b in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)) if 0 <= a < nx and 0 <= b < ny and not vis[a, b]]
        if not nb: st.pop(); continue
        a, b = nb[far.integers(len(nb))]
        if a != i: Vw[max(a, i), j] = False
        else: H[i, max(b, j)] = False
        vis[a, b] = True; st.append((a, b))
    runs = []
    for j in range(ny + 1):
        i = 0
        while i < nx:
            if H[i, j]:
                k = i
                while k < nx and H[k, j] and k - i < 7: k += 1
                runs.append(((i, j), (k, j))); i = k
            else: i += 1
    for i in range(nx + 1):
        j = 0
        while j < ny:
            if Vw[i, j]:
                k = j
                while k < ny and Vw[i, k] and k - j < 7: k += 1
                runs.append(((i, j), (i, k))); j = k
            else: j += 1
    acc = {}
    for a, b in runs:
        a, b = np.array(a, float) * cs + [x0, y0], np.array(b, float) * cs + [x0, y0]; m = max(2, int(np.linalg.norm(b - a) / 2.9) + 1); q = np.linspace(0, 1, m)[:, None]; P = a * (1 - q) + b * q; x, y = warp(P[:, 0], P[:, 1]); P = np.stack([x, y], -1); r2 = np.hypot((P[:, 0] - HILL[0]) / 1.5, P[:, 1] - HILL[1])
        if r2.min() < 17 or far.random() < .06: continue
        z = fz(x, y); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; n = np.stack([-d[:, 1], d[:, 0]], -1); c = P.mean(0); leafy = n3(np.array([c[0], c[1], 0]), .055, 8) > .16; w = 1.0 if leafy else .72; h = (2.0 if leafy else 1.75) + .5 * n3(np.array([c[0], c[1], 5.]), .04, 2) + far.normal(0, .16, m)
        s_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); R = [np.stack([P[:, 0] + n[:, 0] * e, P[:, 1] + n[:, 1] * e, zz], -1) for e, zz in ((w, z - .6), (w * .8, z + h), (-w * .8, z + h), (-w, z - .6))]; V, F, U, k = acc.setdefault('hedge' if leafy else 'oldstone', ([], [], [], [0]))
        V.append(np.concatenate(R)); vv = (0, .9, 1.35, 2.25); base = k[0]
        for e in range(3):
            for i in range(m - 1): F.append((base + e * m + i, base + e * m + i + 1, base + (e + 1) * m + i + 1, base + (e + 1) * m + i)); U.append([(s_[i] * .3, vv[e]), (s_[i + 1] * .3, vv[e]), (s_[i + 1] * .3, vv[e + 1]), (s_[i] * .3, vv[e + 1])])
        for i in (0, m - 1): f = [base + e * m + i for e in range(4)]; F.append(tuple(f if i == 0 else f[::-1])); U.append([(0, 0), (0, .9), (.4, .9), (.4, 0)])
        k[0] += 4 * m; k.append(np.repeat([.9, 3.0, 3.0, .9], m))
        if far.random() < .20 and c[1] < 140: e = 0 if far.random() < .5 else m - 1; spire(P[e, 0], P[e, 1], z[e] - .3, far.uniform(4, 8) * (1 + c[1] / 260), far.uniform(.55, .9), int(far.integers(900)), g='far')
        if far.random() < .16 and abs(d[m // 2, 0]) > .93: e = m // 2; lamp_quad((P[e, 0], P[e, 1] - w * 1.0 - .10, z[e] + .55), n[e] * -np.sign(n[e, 1]), .20, .52, far.uniform(.7, 1.2))
    for mt, (V, F, U, k) in acc.items(): V = np.concatenate(V); K.add('far', (V, np.array(F), np.array(U, float), np.array([1.75, 1.18, .52]) * np.concatenate(k[1:])[:, None] * (1 + .2 * n3(V, .2, 5))[:, None]), mt, True)
    for i in range(70):                                              # trees that got in and have not found the way out
        x, y = far.uniform(-80, 110), far.uniform(34, 135); q = far.uniform(.7, 1.3); z = float(fz(x, y)); col_ = mix(np.array([1.5, 1.25, .8]), np.array([1.9, 1.35, .85]), far.random()); K.add('far', tube([(x, y, z - .3), (x + .2 * q, y, z + 1.6 * q), (x - .1 * q, y, z + 2.9 * q)], [.26 * q, .17 * q, .10 * q], 5, (1.2, 1, .8)), 'bark', True)
        for k_ in range(4): a = far.uniform(0, TAU); r_ = q * far.uniform(.55, .95); v, f, u, c = ball((0, 0, 0), (r_, r_, r_ * .5), (1, 1, 1), 7, 5); v = v + wob3(v, r_ * .3, 2.2 / r_, i + k_); K.add('far', (v + [x + math.cos(a) * q * .8, y + math.sin(a) * q * .8, z + (2.1 + .45 * k_) * q], f, u * .4, np.tile(col_ * (.85 + .1 * k_), (len(v), 1))), 'hedge', True)
def house(x, y, w, h, seed, roof=None, z=None):
    """town houses, each leaning over to hear what the next one said"""
    q = np.random.default_rng(seed); z = float(fz(x, y)) - 1 if z is None else z; L_ = rotm(q.normal(0, .06), q.normal(0, .10), q.uniform(0, 1.5)); h *= .84; rh = roof * .82 if roof else w * q.uniform(.75, 1.7); a0 = q.uniform(0, 6)
    v, f, u, c = lathe((0, 0, 0), [(w * .62, 0), (w * .50, h * .42), (w * .52, h * .55), (w * .70, h * .60), (w * .62, h * .97), (w * .60, h)], (1, 1, 1), 6, (.5, .5), rfun=lambda a, t: 1 + .10 * np.cos(a * 2 + a0)); K.add('far', (v @ L_.T + [x, y, z], f, u, np.tile(np.array([1.75, 1.55, 1.25]) * q.uniform(.8, 1.1), (len(v), 1))), 'oldstone', True)
    v, f, u, c = lathe((0, 0, h - .1), [[(w * .92, 0), (w * .72, rh * .14), (w * .50, rh * .42), (w * .24, rh * .76), (.04 * w, rh)], [(w * .90, 0), (w * .86, rh * .14), (w * .70, rh * .40), (w * .36, rh * .62), (w * .10, rh * .78), (.02 * w, rh)], [(w * 1.0, 0), (w * .80, rh * .10), (w * .66, rh * .34), (w * .58, rh * .40), (w * .30, rh * .60), (.03 * w, rh)]][int(seed) % 3], (1, 1, 1), 7, (.35, .35)); t = np.clip((v[:, 2] - h) / rh, 0, 1); v[:, 0] += q.choice([-1, 1]) * q.uniform(.12, .55) * rh * t ** 2.4; v[:, 1] += q.normal(0, .15) * rh * t ** 2; v[:, 2] -= .10 * rh * t ** 4; K.add('far', (v @ L_.T + [x, y, z], f, u, np.tile([hexc('#c08a5c'), hexc('#b0764e'), hexc('#a68a5a')][q.integers(3)] * 1.9, (len(v), 1))), 'shingle', True)
    for _ in range(q.integers(2, 6)): a = q.uniform(-1.0, 1.0); zz = q.uniform(.35, .92) * h; r_ = w * (.70 if zz > h * .56 else .60) + .12; lamp_quad(L_ @ np.array([0, 0, zz]) + [x + math.sin(a) * r_, y - math.cos(a) * r_, z], (math.sin(a), -math.cos(a)), w * .075, w * .20, q.uniform(.9, 1.7))
farland(); tw = np.random.default_rng(44); placed = []
for i in range(400):
    a, r_ = tw.uniform(0, TAU), 26 * tw.random() ** .6; x, y = HILL[0] + math.cos(a) * r_ * 1.45, HILL[1] + math.sin(a) * r_ * .9; w = tw.uniform(3.0, 5.2)
    if math.hypot((x - HILL[0]) / 1.5, y - HILL[1]) < 5.5 or any(math.hypot(x - u, y - v) < (w + ww) * .60 for u, v, ww in placed) or len(placed) > 62: continue
    placed.append((x, y, w)); house(x, y, w, tw.uniform(5, 9) + max(0, 12 - r_) * .6, 500 + i)
for dx, dy, w, h, rf, sd in ((0, 0, 6.6, 25, 13, 901), (-6.2, -2, 5.0, 17, 10, 902), (6.4, 1, 5.2, 19, 9, 903), (2.6, -5, 4.2, 12, 8, 904), (-2.8, 5, 4.6, 21, 11, 905), (11.5, -1, 4.2, 11, 9, 906), (-11.6, 1, 4.0, 10, 8, 907)): house(HILL[0] + dx, HILL[1] + dy, w, h, sd, rf)          # nobody has ever agreed which of these is the front
for i in range(34): a = far.uniform(1.25, 5.03); r_ = far.uniform(36, 66); q = far.uniform(9, 20) * (1.25 if i % 4 == 0 else .8); spire(math.sin(a) * r_, -8 + math.cos(a) * r_, -2, q, q * far.uniform(.11, .16), 300 + i, g='far')

# =================================================================== odd gloves. they go about in pairs once they have found somebody
K.anchors['perches'] = [[8.76, -9.38, 3.83], [-8.4, -11.58, 2.11], [1.28, 0.3, 3.22], [8.98, 0.52, 2.74], [9.64, -6.08, 3.62], [13.82, -2.56, 2.69], [-5.98, 0.3, 3.72], [4.36, -6.96, 1.14], [-14.34, -8.06, 3.27], [10.52, 7.12, 2.89], [17.12, 6.46, 3.91], [18.44, 1.84, 4.02], [19.98, -10.92, 3.48], [-0.48, 20.54, 1.91], [-4.44, 20.54, 1.91], [3.04, 20.54, 1.91], [6.12, 11.74, 4.3], [-8.4, 20.54, 1.91], [7.22, 7.56, 3.52]]          # from perches.py, which checks that each one can be seen
K.anchors['rays'] = [[-2, .55, 2.0], [10.6, 6.95, 2.6], [-6.0, .9, 3.6], [5.0, -4.2, 3.0], [15.5, 6.95, 4.2], [.0, -21.5, 6.0]]
def glove(i, c1, c2):
    o = np.array([0, 0, -20. - i]); g = K.group(f'glove_{i}', o, light='ao', shadow=False); K.add(g, ball(o + [0, .0, .055], (.050, .066, .045), c1, 12, 8), 'knit', True); K.add(g, tube([o + [0, .055, .05], o + [0, .12, .055], o + [0, .165, .075]], [.040, .030, .012], 9, c2), 'knit', True)
    for s in (-1, 1): K.add(g, ball(o + [s * .024, -.056, .072], (.015, .009, .015), BRASS * 1.2, 9, 6), 'metal', True); K.add(g, ball(o + [s * .024, -.066, .072], (.005, .003, .005), INK, 6, 4), 'clay', True); K.add(g, tube([o + [s * .02, -.01, .02], o + [s * .024, -.03, .0]], [.006, .005], 5, INK), 'clay')
    K.add(g, ball(o + [0, -.070, .056], (.008, .016, .008), hexc('#d98a3a'), 7, 5), 'clay', True)
    for s, sd in ((-1, 'L'), (1, 'R')):
        h = o + np.array([s * .040, .0, .065]); w = K.group(f'glove_{i}{sd}', h, light='ao', shadow=False, parent=g); K.add(w, tube([h, h + [s * .05, 0, .004]], [(.050, .026), (.056, .024)], 10, c2, ex=(0, 1, 0)), 'knit', True); K.add(w, ball(h + [s * .105, .0, .006], (.070, .062, .020), c1, 12, 7), 'knit', True)
        for k, (y, L_) in enumerate(((-.045, .10), (-.016, .125), (.014, .118), (.042, .090))): K.add(w, tube([h + [s * .15, y, .006], h + [s * (.15 + L_ * .55), y * 1.25, .012], h + [s * (.15 + L_), y * 1.5, .004]], [(.015, .012), (.0145, .012), (.009, .008)], 8, c1), 'knit', True)
        K.add(w, tube([h + [s * .07, -.045, .006], h + [s * .10, -.085, .008], h + [s * .135, -.105, .006]], [.016, .015, .009], 8, c1), 'knit', True)
for i, (a, b) in enumerate((('#b84a3c', '#cfae74'), ('#d9a648', '#7a4a2e'), ('#7d9a86', '#cba566'), ('#cdb68c', '#c4584a'), ('#8a5a74', '#e0a858'), ('#8a4a5e', '#cdb68c'))): glove(i, hexc(a), hexc(b))

# =================================================================== small growing things
def scatter(n, f, kinds, sz, seed, asp=(1., .95)):
    r = np.random.default_rng(seed); k = 0; tries = 0
    while k < n and tries < n * 40:
        tries += 1; x, y = r.uniform(X0 + 8, X1 - 4), r.uniform(Y0 + 4, 15.5)
        if not f(x, y): continue
        s = r.uniform(*sz); K.card(kinds[r.integers(len(kinds))], (x, y, float(gh(x, y)) - .05), s * asp[0], s * asp[1] * r.uniform(.84, 1.16), r.uniform(0, 3.14), tint=np.ones(3) * r.uniform(.9, 1.15)); k += 1
COLB = [c for c in K.col if c['t'] == 'b' and c['z1'] > 1.5]
def inside(x, y, pad=0.):
    for c in COLB:
        ca, sa = math.cos(c['rot']), math.sin(c['rot']); dx, dy = x - c['x'], y - c['y']
        if abs(dx * ca + dy * sa) < c['hw'] + pad and abs(-dx * sa + dy * ca) < c['hd'] + pad: return True
    return False
pdx = lambda x, y: float(path_d(np.array([x, y]))); pnd = lambda x, y: float(pond_d(np.array([x, y])))
scatter(230, lambda x, y: .05 < pdx(x, y) < .55 and pnd(x, y) > .6 and not inside(x, y), ('c_grass',), (.28, .5), 1)
clear = lambda x, y: float(seg_dist(np.array([x, y]), [(7.6, .4), (11.2, 5.2)])) > 1.25 and math.hypot(x - 5.72, y + .7) > 1.5 and math.hypot(x - 11.2, y - 4.0) > 1.7 and math.hypot(x + 2, y - .5) > 1.8 and y > -30.4          # nothing tall in front of anything that matters
scatter(120, lambda x, y: not inside(x, y) and inside(x, y, .5) and pdx(x, y) > .25 and pnd(x, y) > .7, ('c_fox', 'c_daisy', 'c_grass', 'c_daisy'), (.55, .9), 2)
scatter(330, lambda x, y: not inside(x, y) and inside(x, y, .62) and pdx(x, y) > .15 and pnd(x, y) > .5 and clear(x, y), ('c_straw',), (.85, 1.5), 5, (.62, 1.1))
scatter(260, lambda x, y: pdx(x, y) > .9 and pnd(x, y) > .5 and not inside(x, y, .1) and clear(x, y) and n3(np.array([x, y, 0.]), .55, 6) > .12, ('c_straw',), (.7, 1.25), 6, (.62, 1.0))
rk = np.random.default_rng(8); k_ = 0
while k_ < 60:
    x, y = rk.uniform(X0 + 8, X1 - 4), rk.uniform(Y0 + 4, 15.5)
    if inside(x, y) or not inside(x, y, .34) or pdx(x, y) < .05 or pnd(x, y) < .8 or not clear(x, y): continue
    O.rock(x, y, float(gh(x, y)) - .04, rk.uniform(.16, .52), k_ + 200); k_ += 1
scatter(110, lambda x, y: pdx(x, y) > .9 and pnd(x, y) > .8 and not inside(x, y, .1), ('c_grass', 'c_daisy', 'c_grass'), (.3, .55), 3)
if QUICK: print(sorted(((sum(len(p[0]) for p in g['parts']), n) for n, g in K.g.items()), reverse=True)[:14])
log('modelled', sum(len(p[0]) for g in K.g.values() for p in g['parts']), 'verts', len(K.cards), 'cards', len(K.col), 'colliders')
exec(open(os.path.join(ROOT, 'art', 'light.py')).read())
