"""Everything anybody ever left behind. Each thing is a short list of (part, material, smooth) standing at the origin, z up, in metres.
   put(K, group, 'teapot', (x, y, z), rz=.4) sets one down."""
from setkit import *
C = {k: hexc(v) for k, v in dict(wood='#a8805c', dark='#6b4c30', pale='#c9a878', teal='#5f8c80', cream='#ecd9b0', rose='#cc7468', butter='#f3cf8c', terra='#c8714d', moss='#8f8c50', iron='#54463a', brass='#e0a844', ink='#20130c', paper='#ecd9b0',
    brown='#b98a58', red='#b8443a', plum='#7a4a62', blue='#5b7a94', green='#5f7a4e', mustard='#d9a648', bone='#e8dcc0', silver='#c2ae8c', leather='#8a5236', pink='#d98fa8').items()}
FLAME = np.array([1.9, 1.15, .52]); GLOW = np.array([1.35, .92, .50])
def bar(a, b, w, t, col, mat='wood', up=(0, 0, 1), n=2, **k): return (plank(a, b, w, t, up, col, n=n, **k), mat, False)
def box(c, s, col, mat='wood', rz=0, r=None):
    """a small plain box, soft at the edges"""
    c = np.array(c, float); d = np.array([math.cos(rz), math.sin(rz), 0]) * s[0] / 2; return (plank(c - d, c + d, s[1], s[2], (0, 0, 1), col, n=2, ch=r), mat, False)
def lt(prof, col, seg=12, mat='clay', c=(0, 0, 0), smooth=True, **k): return (lathe(c, prof, np.array(col) if np.ndim(col) < 2 else np.array(col, float), seg, **k), mat, smooth)
def tb(P, r, col, seg=6, mat='metal', smooth=True, **k): P = np.array(P, float); return (tube(P, r if np.ndim(r) else [r] * len(P), seg, col, **k), mat, smooth)
def bl(c, r, col, seg=9, rings=6, mat='clay', rot=None): return (ball(np.array(c, float), r, col, seg, rings, rot), mat, True)
def ring(c, r, t, col, axis='z', n=14, seg=6, mat='metal', a0=0, a1=TAU):
    q = np.linspace(a0, a1, n + 1); c = np.array(c, float); u, v = {'z': ((1, 0, 0), (0, 1, 0)), 'y': ((1, 0, 0), (0, 0, 1)), 'x': ((0, 1, 0), (0, 0, 1))}[axis]; return tb([c + np.array(u) * r * math.cos(t_) + np.array(v) * r * math.sin(t_) for t_ in q], t, col, seg, mat)
def disc(c, r, col, axis='y', seg=14, mat='clay'):
    """a flat face, looking along -y (or up, for z)"""
    c = np.array(c, float); q = np.linspace(0, TAU, seg + 1)[:-1]; u, v = {'y': ((1, 0, 0), (0, 0, 1)), 'z': ((1, 0, 0), (0, 1, 0)), 'x': ((0, 1, 0), (0, 0, 1))}[axis]; r = (r, r) if np.ndim(r) == 0 else r
    V = np.vstack([[c]] + [[c + np.array(u) * r[0] * math.cos(t) + np.array(v) * r[1] * math.sin(t)] for t in q]); F = np.array([(0, i + 1, (i + 1) % seg + 1) for i in range(seg)]); n = {'y': (0, -1, 0), 'z': (0, 0, 1), 'x': (1, 0, 0)}[axis]; return (facing((V, F, V[F][..., [0, 2 if axis != 'z' else 1]] * 4, np.tile(col, (seg + 1, 1))), n), mat, False)
def shift(parts, d=(0, 0, 0), R=None, s=1.): return [(move(p, lambda v: (np.asarray(v) * s @ (np.eye(3) if R is None else np.asarray(R)).T) + np.array(d, float)), m, sm) for p, m, sm in parts]
W = {}          # name -> function(rng, col)
def thing(f): W[f.__name__.rstrip('_')] = f; return f
pickc = lambda r, *n: C[n[r.integers(len(n))]] * r.uniform(.88, 1.12)

# ------------------------------------------------------------ on shelves
@thing
def book(r, c=None): h, w, t = r.uniform(.17, .25), r.uniform(.12, .17), r.uniform(.025, .055); c = pickc(r, 'red', 'teal', 'plum', 'mustard', 'blue', 'leather', 'green') if c is None else c; return [box((0, 0, t / 2), (h, w, t), c), box((0, -.004, t / 2), (h * .96, w, t * .76), C['bone'], 'canvas')]
@thing
def books(r, c=None):
    o, z = [], 0
    for _ in range(int(r.integers(2, 6))): b = book(r); t = b[0][0][0][:, 2].max(); o += shift(b, (r.normal(0, .012), r.normal(0, .012), z), rotm(0, 0, r.normal(0, .16))); z += t
    return o
@thing
def bookrow(r, c=None):
    o, x = [], -.24
    while x < .22: h, t, w = r.uniform(.17, .27), r.uniform(.022, .055), r.uniform(.12, .16); l = r.normal(0, .02) if r.random() < .85 else .2; c = pickc(r, 'red', 'teal', 'plum', 'mustard', 'blue', 'leather', 'green', 'brown'); o.append((plank((x + t / 2, 0, 0), (x + t / 2 + l * h, 0, h), t, w, (0, 1, 0), c, n=2), 'canvas', False)); o.append((plank((x + t / 2 + l * h * .72, -w / 2 - .001, h * .72), (x + t / 2 + l * h * .8, -w / 2 - .001, h * .80), t * .96, .004, (0, 1, 0), C['brass'], n=2), 'metal', False)); x += t + .003 + abs(l) * h
    return o
@thing
def jar(r, c=None): h, w = r.uniform(.12, .22), r.uniform(.045, .075); c = pickc(r, 'cream', 'teal', 'terra', 'mustard', 'blue') if c is None else c; return [lt([(w * .8, 0), (w, .015), (w, h * .72), (w * .72, h * .86), (w * .74, h * .92)], c), lt([(w * .80, h * .90), (w * .82, h * .97), (w * .25, h), (w * .2, h * 1.08), (.004, h * 1.1)], C['brown'], 10, 'wood')]
@thing
def bottle(r, c=None): h, w = r.uniform(.16, .28), r.uniform(.03, .05); c = pickc(r, 'green', 'teal', 'blue', 'mustard', 'rose') if c is None else c; return [lt([(w * .9, 0), (w, .012), (w, h * .55), (w * .42, h * .74), (w * .36, h * .92), (w * .46, h * .93), (w * .46, h * .97)], c * 1.15, 11, 'glass'), lt([(w * .3, h * .9), (w * .34, h * 1.02), (.004, h * 1.03)], C['brown'], 8, 'wood')]
@thing
def teapot(r, c=None):
    c = pickc(r, 'rose', 'teal', 'mustard', 'blue') if c is None else c; q = C['cream']; return [lt([(.06, 0), (.075, .01), (.10, .06), (.105, .10), (.09, .15), (.055, .175)], [q, c, c, c, c, q], 14), lt([(.058, .172), (.05, .19), (.012, .198), (.018, .215), (.004, .225)], [q, c, C['brass'], C['brass'], C['brass']], 12), tb([(-.08, 0, .07), (-.14, 0, .09), (-.18, 0, .16)], [.027, .02, .013], c, 8, 'clay'), tb([(.09 + .06 * math.sin(a), 0, .095 + .045 * math.cos(a)) for a in np.linspace(0, math.pi, 7)], .010, q, 6, 'clay')]
@thing
def cup(r, c=None): c = pickc(r, 'rose', 'teal', 'mustard', 'blue', 'cream') if c is None else c; q = C['cream']; return [lt([(.035, 0), (.07, .010), (.074, .014), (.03, .009)], q), lt([(.02, .008), (.026, .014), (.044, .045), (.048, .07), (.042, .068), (.03, .04), (.0, .036)], [q, q, c, c, q, C['leather'], C['leather']], 12, capB=False), tb([(.044 + .022 * math.sin(a), 0, .045 + .016 * math.cos(a)) for a in np.linspace(0, math.pi, 6)], .0055, q, 5, 'clay')]
@thing
def kettle(r, c=None): c = pickc(r, 'terra', 'iron', 'brass', 'teal') if c is None else c; return [lt([(.10, 0), (.125, .02), (.12, .09), (.07, .16), (.05, .17), (.045, .185), (.012, .19), (.014, .21), (.003, .215)], c, 14, 'metal'), tb([(-.10, 0, .06), (-.17, 0, .11), (-.20, 0, .15)], [.026, .017, .014], c, 8), tb([(.10 * math.cos(a), 0, .15 + .12 * math.sin(a)) for a in np.linspace(.25, math.pi - .25, 9)], .009, C['dark'])]
@thing
def jug(r, c=None): c = pickc(r, 'cream', 'teal', 'terra', 'blue') if c is None else c; return [lt([(.05, 0), (.075, .03), (.08, .09), (.05, .16), (.058, .21), (.05, .208), (.04, .16)], [c * .8, c, c, C['cream'], c, c, c * .5], 13, capB=False), tb([(.06 + .06 * math.sin(a), 0, .125 + .065 * math.cos(a)) for a in np.linspace(0, math.pi, 7)], .010, c, 6, 'clay')]
@thing
def candle(r, c=None): h = r.uniform(.07, .17); return [lt([(.055, 0), (.06, .008), (.02, .012), (.022, .03)], C['brass'], 12, 'metal'), lt([(.018, .02), (.017, h), (.010, h + .004)], C['bone'] * 1.1, 9), (ball(np.array([0, 0, h + .026]), (.0085, .0085, .021), FLAME, 7, 6), 'lamp', True)]
@thing
def candles(r, c=None): return [q for i in range(3) for q in shift(candle(r), (r.uniform(-.07, .07) + (i - 1) * .10, r.uniform(-.03, .03), 0))]
@thing
def clock(r, c=None): c = pickc(r, 'dark', 'red', 'teal', 'wood') if c is None else c; return [box((0, 0, .02), (.26, .12, .04), c * .9), box((0, 0, .13), (.20, .10, .20), c), (tube([(0, -.05, .22), (0, .05, .22)], [.10, .10], 14, c), 'wood', True), disc((0, -.056, .165), .078, C['bone'] * 1.1), ring((0, -.057, .165), .080, .008, C['brass'], 'y'), bar((0, -.060, .165), (.03, -.060, .205), .007, .003, C['ink'], 'metal', (0, 1, 0)), bar((0, -.060, .165), (-.045, -.060, .185), .006, .003, C['ink'], 'metal', (0, 1, 0))]
@thing
def alarm(r, c=None): c = pickc(r, 'red', 'teal', 'brass', 'mustard') if c is None else c; return [(tube([(0, -.028, .075), (0, .028, .075)], [.062, .062], 14, c), 'metal', True), disc((0, -.034, .075), .052, C['bone'] * 1.1), bar((0, -.037, .075), (.0, -.037, .112), .006, .003, C['ink'], 'metal', (0, 1, 0)), bar((0, -.037, .075), (.024, -.037, .066), .006, .003, C['ink'], 'metal', (0, 1, 0))] + [q for s in (-1, 1) for q in (bl((s * .042, 0, .145), (.03, .03, .022), C['brass'], 9, 5, 'metal'), tb([(s * .035, 0, .03), (s * .055, 0, 0)], .007, c))]
@thing
def globe(r, c=None): c = pickc(r, 'teal', 'blue', 'moss') if c is None else c; return [lt([(.09, 0), (.09, .012), (.02, .03), (.014, .09)], C['dark'], 12, 'wood'), (ball(np.array([0, 0, .20]), .098, lambda p: mix(c, C['mustard'], .8) if n3(np.array(p), 2.6, 4) > .12 else c, 16, 10, rotm(1.2, .4, 0)), 'plaster', True), ring((0, 0, .20), .112, .006, C['brass'], 'y', 16, 5, a0=-1.3, a1=1.8)]
@thing
def hourglass(r, c=None): c = C['wood']; return [lt([(.05, 0), (.05, .012)], c, 10, 'wood'), lt([(.05, .188), (.05, .20)], c, 10, 'wood'), lt([(.034, .012), (.040, .05), (.006, .10), (.040, .15), (.034, .188)], C['cream'], 10, 'glass'), lt([(.034, .014), (.02, .05), (.002, .06)], C['mustard'], 9)] + [tb([(.044 * math.cos(a), .044 * math.sin(a), .01), (.044 * math.cos(a), .044 * math.sin(a), .19)], .004, c, 5, 'wood') for a in (0, 2.1, 4.2)]
@thing
def lantern_(r, c=None, lit=True):
    c = pickc(r, 'teal', 'iron', 'red', 'brass') if c is None else c; return [lt([(.07, 0), (.075, .02), (.055, .035)], c, 10, 'metal'), lt([(.06, .185), (.05, .215), (.018, .24), (.012, .25)], c, 10, 'metal'), (ball(np.array([0, 0, .105]), (.036, .036, .055), GLOW * 1.6 if lit else C['bone'], 9, 7), 'lamp' if lit else 'glass', True), ring((0, 0, .285), .045, .005, C['iron'], 'y', 12, 5)] + [tb([(.058 * math.cos(a), .058 * math.sin(a), .03), (.062 * math.cos(a), .062 * math.sin(a), .19)], .005, c, 4) for a in np.arange(4) * TAU / 4 + .4]
@thing
def birdcage(r, c=None): c = C['brass']; n = 10; return [lt([(.13, 0), (.135, .02), (.12, .025)], C['wood'], 14, 'wood'), ring((0, 0, .18), .126, .004, c), ring((0, 0, .40), .03, .004, c, 'y', 10, 4)] + [tb([(.125 * math.cos(a), .125 * math.sin(a), .02), (.128 * math.cos(a), .128 * math.sin(a), .20), (.09 * math.cos(a), .09 * math.sin(a), .31), (0, 0, .365)], .0032, c, 4) for a in np.arange(n) * TAU / n] + [tb([(-.06, 0, .15), (.06, 0, .15)], .005, C['wood'], 5, 'wood')]
@thing
def gramophone(r, c=None): c = pickc(r, 'red', 'teal', 'mustard') if c is None else c; q = [(0, .02, .16), (-.04, .06, .30), (-.02, .02, .42), (.04, -.12, .46), (.08, -.24, .48)]; return [box((0, 0, .07), (.30, .28, .13), C['dark']), lt([(.12, .137), (.12, .145)], C['ink'], 16), (sheet(lambda u, v: np.array([np.interp(v, np.linspace(0, 1, 5), [p[k] for p in q]) for k in range(3)]) + np.interp(v, (0, .5, .8, 1), (.012, .03, .09, .19)) * (np.array([1, 0, 0.]) * math.cos(u * TAU) + np.array([0, .25, .97]) * math.sin(u * TAU)), 13, 9, lambda u, v: c * (1.15 if v > .9 else .9), (2, 2), True), 'metal', True), (flip(sheet(lambda u, v: np.array([np.interp(v, np.linspace(0, 1, 5), [p[k] for p in q]) for k in range(3)]) + np.interp(v, (0, .5, .8, 1), (.012, .03, .09, .19)) * (np.array([1, 0, 0.]) * math.cos(u * TAU) + np.array([0, .25, .97]) * math.sin(u * TAU)), 13, 9, lambda u, v: C['brass'] * (.5 + .5 * v), (2, 2), True)), 'metal', True)]
@thing
def frame(r, c=None):
    w, h = r.uniform(.16, .28), r.uniform(.2, .32); c = pickc(r, 'brass', 'dark', 'red', 'teal') if c is None else c; q = pickc(r, 'moss', 'blue', 'cream', 'rose', 'brown'); t = .035; o = [bar((-w / 2 - t / 2, .03, 0), (-w / 2 - t / 2, .09, h + t), t, .025, c, 'wood', (0, 1, 0)), bar((w / 2 + t / 2, .03, 0), (w / 2 + t / 2, .09, h + t), t, .025, c, 'wood', (0, 1, 0)), bar((-w / 2 - t, .03, t / 2), (w / 2 + t, .03, t / 2), t, .025, c, 'wood', (0, 1, 0)), bar((-w / 2 - t, .088, h + t * .8), (w / 2 + t, .088, h + t * .8), t, .025, c, 'wood', (0, 1, 0))]
    return o + [(quad([(-w / 2, .03, t), (w / 2, .03, t), (w / 2, .085, h + t * .6), (-w / 2, .085, h + t * .6)], q), 'canvas', False), (ball(np.array([0, .052, h * .55]), (w * .2, .006, h * .2), mix(q, C['bone'], .7), 8, 6), 'canvas', True)]
@thing
def mirror(r, c=None): c = C['brass'] if c is None else c; return [ring((0, 0, .24), .15, .018, c, 'y', 18, 7), disc((0, .004, .24), .145, np.array([.95, .9, .78]), 'y', 18, 'metal'), tb([(0, .01, .09), (0, .03, 0)], .012, c), lt([(.08, 0), (.07, .015)], c, 12, 'metal')]
@thing
def trophy(r, c=None): c = C['brass']; return [lt([(.05, 0), (.05, .03)], C['dark'], 10, 'wood'), lt([(.03, .03), (.012, .06), (.012, .10), (.05, .15), (.062, .22), (.055, .218), (.04, .15)], c, 12, 'metal', capB=False)] + [tb([(s * (.055 + .035 * math.sin(a)), 0, .18 + .03 * math.cos(a)) for a in np.linspace(0, math.pi, 6)], .005, c, 5) for s in (-1, 1)]
@thing
def typewriter(r, c=None): c = pickc(r, 'teal', 'iron', 'red') if c is None else c; return [box((0, .02, .05), (.30, .26, .08), c), box((0, .08, .12), (.27, .12, .07), c), tb([(-.19, .10, .17), (.19, .10, .17)], .022, C['ink'], 9), (quad([(-.10, .11, .17), (.10, .11, .17), (.10, .16, .34), (-.10, .16, .34)], C['bone'] * 1.1), 'canvas', False)] + [bl((-.105 + i * .03 + j * .012, -.055 - j * .034, .10 - j * .016), (.011, .011, .006), C['bone'], 6, 4) for j in range(3) for i in range(8)]
@thing
def radio(r, c=None): c = pickc(r, 'wood', 'leather', 'red') if c is None else c; return [box((0, 0, .11), (.34, .15, .22), c, r=.03), disc((-.06, -.0775, .12), .075, C['mustard'] * .7, 'y', 14, 'canvas'), disc((.10, -.078, .15), .032, C['bone'], 'y', 10), bl((.10, -.085, .07), (.018, .012, .018), C['brass'], 8, 5, 'metal')]
@thing
def phone(r, c=None): c = C['ink'] * 2.2 if c is None else c; return [lt([(.10, 0), (.10, .02), (.06, .08), (.055, .095)], c, 10, sq=(1, .8)), disc((0, -.066, .055), .036, C['bone'], 'y', 12), tb([(-.11, 0, .12), (-.09, 0, .135), (.09, 0, .135), (.11, 0, .12)], [.026, .014, .014, .026], c, 8, 'clay')]
@thing
def sewing(r, c=None): c = C['ink'] * 2; return [box((0, 0, .02), (.38, .17, .04), C['wood']), tb([(.13, 0, .04), (.13, 0, .20), (.09, 0, .24), (-.10, 0, .235), (-.13, 0, .20), (-.13, 0, .08)], [.035, .032, .032, .026, .026, .010], c, 9, 'metal'), (tube([(.165, 0, .19), (.18, 0, .19)], [.06, .06], 12, C['brass']), 'metal', True)]
@thing
def scales(r, c=None): c = C['brass']; return [lt([(.08, 0), (.07, .02), (.012, .04), (.010, .30), (.02, .31), (.004, .33)], c, 10, 'metal'), tb([(-.17, 0, .29), (0, 0, .305), (.17, 0, .27)], .006, c)] + [q for s, z in ((-1, .12), (1, .10)) for q in [lt([(.06, z), (.065, z + .012), (.05, z + .008)], c, 12, 'metal', c=(s * .17, 0, 0))] + [tb([(s * .17, 0, .28), (s * .17 + .055 * math.cos(a), .055 * math.sin(a), z + .01)], .002, c, 3) for a in (0, 2.1, 4.2)]]
@thing
def skull_(r, c=None): return [bl((0, 0, .06), .06, C['bone'])]          # a ball. somebody lost a ball
@thing
def ball_(r, c=None): s = r.uniform(.07, .12); c = pickc(r, 'red', 'teal', 'mustard', 'blue') if c is None else c; return [(ball(np.array([0, 0, s]), s, lambda p: c if abs(p[1]) > .35 else C['cream'], 14, 10, rotm(r.uniform(0, 3), r.uniform(0, 3), 0)), 'clay', True)]
@thing
def top(r, c=None): c = pickc(r, 'red', 'teal', 'mustard') if c is None else c; return [(move(lathe((0, 0, 0), [(.004, 0), (.03, .03), (.06, .06), (.05, .075), (.012, .085), (.008, .13)], np.array([C['iron'], c, C['mustard'], c, c, C['wood']]), 12), lambda v: v @ rotm(.5, .2, 0).T), 'wood', True)]
@thing
def blocks(r, c=None): return [q for i, (x, y, z) in enumerate(((0, 0, 0), (.075, .01, 0), (.03, .0, .06), (-.07, .03, 0))) for q in [box((x, y, z + .03), (.058, .058, .058), [C['red'], C['mustard'], C['teal'], C['blue']][i], rz=r.uniform(0, 1.5))]]
@thing
def boat(r, c=None): c = pickc(r, 'red', 'teal', 'blue') if c is None else c; return [(sheet(lambda u, v: np.array([(v - .5) * .36, (u - .5) * .12 * math.sin(math.pi * min(1, .10 + v * .9)) ** .6, .07 - .07 * (1 - abs(2 * u - 1) ** 2.4)]), 7, 8, c, (.5, 1)), 'wood', True), (flip(sheet(lambda u, v: np.array([(v - .5) * .36, (u - .5) * .118 * math.sin(math.pi * min(1, .10 + v * .9)) ** .6, .072 - .06 * (1 - abs(2 * u - 1) ** 2.4)]), 7, 8, C['pale'], (.5, 1))), 'wood', True), tb([(.02, 0, .01), (.02, 0, .34)], .005, C['wood'], 5, 'wood'), (quad([(.03, 0, .09), (.15, 0, .09), (.03, 0, .32), (.03, 0, .32)], C['cream']), 'canvas', False), (quad([(.03, .001, .32), (.03, .001, .32), (.15, .001, .09), (.03, .001, .09)], C['cream']), 'canvas', False), (quad([(.01, 0, .09), (.01, 0, .28), (-.11, 0, .09), (-.11, 0, .09)], c), 'canvas', False), (quad([(-.11, .001, .09), (-.11, .001, .09), (.01, .001, .28), (.01, .001, .09)], c), 'canvas', False)]
@thing
def horse(r, c=None):
    c = pickc(r, 'cream', 'brown', 'blue') if c is None else c; o = [(tube([(-.13, 0, .27), (0, 0, .255), (.13, 0, .27)], [.06, .065, .055], 9, c), 'wood', True), (tube([(.12, 0, .28), (.19, 0, .38), (.21, 0, .43)], [.05, .036, .034], 8, c), 'wood', True), (tube([(.20, 0, .43), (.28, 0, .39)], [.036, .024], 8, c), 'wood', True), (tube([(-.18, 0, .28), (-.24, 0, .24), (-.25, 0, .14)], [.02, .03, .012], 6, C['mustard']), 'felt', True)]
    for x in (-.11, .11):
        for s in (-1, 1): o.append(tb([(x, s * .035, .23), (x * 1.35, s * .06, .05)], [.022, .015], c, 6, 'wood'))
    for s in (-1, 1): o.append(tb([(x, s * .065, .035 + .9 * (x / .3) ** 2 * .10) for x in np.linspace(-.3, .3, 9)], [(.010, .018)] * 9, C['red'], 6, 'wood'))
    return o + [box((0, 0, .315), (.13, .10, .03), C['red'], 'felt')]
@thing
def bear(r, c=None):
    c = pickc(r, 'brown', 'mustard', 'leather') if c is None else c; d = c * .75; o = [bl((0, 0, .10), (.075, .065, .09), c, 10, 8, 'felt'), bl((0, -.01, .235), (.068, .060, .060), c, 10, 8, 'felt'), bl((0, -.062, .222), (.028, .022, .022), mix(c, C['bone'], .6), 8, 6, 'felt'), bl((0, -.084, .230), (.010, .007, .008), C['ink'], 6, 4)]
    for s in (-1, 1): o += [bl((s * .052, .004, .288), (.024, .013, .024), d, 8, 5, 'felt'), bl((s * .024, -.060, .250), .0065, C['ink'], 6, 4), tb([(s * .055, 0, .16), (s * .10, -.03, .11), (s * .105, -.05, .075)], [.026, .024, .024], c, 7, 'felt'), tb([(s * .04, -.02, .04), (s * .07, -.10, .032), (s * .075, -.125, .04)], [.032, .030, .032], c, 7, 'felt')]
    return o
@thing
def boots(r, c=None):
    c = pickc(r, 'leather', 'red', 'mustard', 'ink') if c is None else c; o = []
    for s in (-1, 1): R = rotm(0, 0, s * .2 + r.normal(0, .1)); o += shift([(tube([(0, .03, .0), (0, .03, .10), (0, .035, .22)], [(.042, .05), (.04, .048), (.05, .058)], 9, c, capB=False), 'canvas', True), bl((0, -.045, .032), (.04, .085, .034), c, 9, 6, 'canvas'), ring((0, .035, .22), .052, .008, c * .7, mat='canvas')], (s * .055, 0, 0), R)
    return o
@thing
def hat(r, c=None): c = pickc(r, 'dark', 'plum', 'teal', 'mustard', 'iron') if c is None else c; h = r.choice([.09, .12, .20]); return [lt([(.16, .012), (.165, .004), (.15, .0), (.09, .008)], c, 16, 'felt', sq=(1, .85)), lt([(.088, .006), (.090, h * .8), (.080, h), (.02, h * 1.03 if h > .15 else h * .92)], c, 14, 'felt', sq=(1, .85)), ring((0, 0, .03), .087, .010, pickc(r, 'red', 'mustard', 'cream'), mat='canvas')]
@thing
def hatbox(r, c=None): c = pickc(r, 'rose', 'teal', 'cream', 'plum') if c is None else c; return [lt([(.15, 0), (.15, .15)], c, 16, 'canvas', False), lt([(.156, .14), (.156, .175), (.0, .176)], c * 1.12, 16, 'canvas', False), ring((0, 0, .156), .158, .006, C['mustard'], n=16, mat='canvas')]
@thing
def parcel(r, c=None):
    w, d, h = r.uniform(.18, .42), r.uniform(.16, .30), r.uniform(.08, .24); c = C['brown'] * r.uniform(.9, 1.15) if c is None else c; s = C['bone']; o = [(slab((0, 0, h / 2), (w, d, h), .012, (3, 3, 2), None, c, .006, 2., int(r.integers(99))), 'onion', False)]
    x, y = r.uniform(-.1, .1) * w, r.uniform(-.1, .1) * d; e = .004; return o + [tb([(x, -d / 2 - e, 0), (x, -d / 2 - e, h + e), (x, d / 2 + e, h + e), (x, d / 2 + e, 0)], .0045, s, 4, 'canvas'), tb([(-w / 2 - e, y, 0), (-w / 2 - e, y, h + e), (w / 2 + e, y, h + e), (w / 2 + e, y, 0)], .0045, s, 4, 'canvas')] + [tb([(x, y, h + .006), (x + q * .05, y + .02, h + .03), (x + q * .06, y - .02, h + .02), (x, y, h + .006)], .004, s, 4, 'canvas') for q in (-1, 1)] + ([(quad([(w * .1, -d / 2 - .006, h * .25), (w * .42, -d / 2 - .006, h * .25), (w * .42, -d / 2 - .006, h * .75), (w * .1, -d / 2 - .006, h * .75)], C['bone'] * 1.15), 'canvas', False)] if r.random() < .6 else [])
@thing
def suitcase(r, c=None): w, d, h = r.uniform(.42, .6), .17, r.uniform(.3, .4); c = pickc(r, 'leather', 'teal', 'red', 'mustard') if c is None else c; return [(slab((0, 0, h / 2), (w, d, h), .03, (3, 2, 3), None, c, .004, 1.6, 3), 'canvas', False), ring((0, 0, h * .98), .05, .010, c * .6, 'y', 10, 6, 'canvas', 0, math.pi)] + [box((s * w * .30, 0, h / 2), (.035, d + .012, h + .012), c * .62, 'canvas') for s in (-1, 1)] + [box((s * (w / 2 - .03), q * (d / 2 - .02), z), (.07, .05, .06), C['brass'] * .8, 'metal') for s in (-1, 1) for q in (-1, 1) for z in (.03, h - .03)] + [(quad([(-.08, -d / 2 - .012, h * .45), (.02, -d / 2 - .012, h * .43), (.03, -d / 2 - .012, h * .66), (-.07, -d / 2 - .012, h * .68)], pickc(r, 'mustard', 'bone', 'rose')), 'canvas', False)]
@thing
def trunk(r, c=None): c = pickc(r, 'dark', 'teal', 'leather') if c is None else c; w, d, h = .85, .48, .36; return [(slab((0, 0, h / 2), (w, d, h), .02, (4, 3, 2), None, c, .004, 1.2, 5), 'wood', False), (tube([(-w / 2, 0, h), (w / 2, 0, h)], [(d / 2, .13), (d / 2, .13)], 14, c * 1.08, ex=(0, 1, 0)), 'wood', True)] + [tb([(x, -d / 2 - .006, 0), (x, -d / 2 - .006, h), (x, -d * .36, h + .10), (x, 0, h + .137), (x, d * .36, h + .10), (x, d / 2 + .006, h), (x, d / 2 + .006, 0)], [(.007, .022)] * 7, C['brass'] * .8, 6, ex=(1, 0, 0)) for x in (-.3, .3)] + [box((0, -d / 2 - .01, h - .01), (.09, .02, .11), C['brass'], 'metal')]
@thing
def crate(r, c=None):
    w = r.uniform(.42, .56); h = w * r.uniform(.75, .95); c = C['pale'] * r.uniform(.85, 1.05) if c is None else c; o = []
    for i in range(3):
        z = h * (i + .5) / 3
        for s in (-1, 1): o += [(plank((-w / 2, s * w / 2, z), (w / 2, s * w / 2, z), h / 3 - .012, .018, (0, 1, 0), c, n=2), 'wood', False), (plank((s * w / 2, -w / 2, z), (s * w / 2, w / 2, z), h / 3 - .012, .018, (1, 0, 0), c, n=2), 'wood', False)]
        o.append((plank((-w / 2, (i - 1) * w / 3, h), (w / 2, (i - 1) * w / 3, h), w / 3 - .010, .018, (0, 0, 1), c * 1.05, n=2), 'wood', False))
    return o + [bar((s * w * .46, q * (w / 2 + .012), 0), (s * w * .46, q * (w / 2 + .012), h), .05, .016, c * .85, 'wood', (0, 1, 0)) for s in (-1, 1) for q in (-1, 1)]
@thing
def basket(r, c=None): c = C['pale'] if c is None else c; return [lt([(.11, 0), (.15, .06), (.165, .15), (.17, .16), (.15, .158), (.12, .04)], c, 16, 'canvas', uv=(4, 4), capB=False), ring((0, 0, .16), .166, .011, c * .8, n=16, mat='canvas'), tb([(.165 * math.cos(a), 0, .155 + .19 * math.sin(a)) for a in np.linspace(0, math.pi, 10)], .010, c * .8, 6, 'canvas')]
@thing
def umbrella(r, c=None): c = pickc(r, 'red', 'teal', 'plum', 'mustard', 'ink') if c is None else c; return shift([(lathe((0, 0, 0), [(.004, 0), (.012, .04), (.040, .52), (.030, .60), (.010, .62)], c, 9, (3, 3), rfun=lambda a, t: 1 + .22 * np.cos(a * 8)), 'canvas', True), tb([(0, 0, .6), (0, 0, .80), (.02, 0, .84), (.055, 0, .835), (.065, 0, .79)], .009, C['wood'], 6, 'wood')], (0, 0, 0), rotm(r.normal(0, .12), r.normal(0, .12), 0))
@thing
def brolly(r, c=None):
    c = pickc(r, 'red', 'teal', 'plum', 'mustard') if c is None else c; n = 8; f = lambda u, v: np.array([math.cos(u * TAU) * .46 * math.sin(v * 1.45), math.sin(u * TAU) * .46 * math.sin(v * 1.45), .28 * math.cos(v * 1.45) + .02 * v * abs(math.sin(u * TAU * n / 2))]); s = sheet(f, 24, 6, lambda u, v: c * (1 if int(u * n) % 2 else .86), (4, 1), True); return [(s, 'canvas', True), (flip(sheet(lambda u, v: f(u, v) - [0, 0, .006], 24, 6, c * .7, (4, 1), True)), 'canvas', True), tb([(0, 0, .30), (0, 0, -.42), (.02, 0, -.46), (.055, 0, -.45), (.06, 0, -.41)], .008, C['wood'], 6, 'wood')]
@thing
def violin(r, c=None): c = C['terra'] if c is None else c; o = [(tube([(0, 0, .0), (0, 0, .05), (0, 0, .12), (0, 0, .18), (0, 0, .24), (0, 0, .31), (0, 0, .34)], [(.03, .012), (.095, .025), (.10, .028), (.062, .028), (.082, .028), (.074, .025), (.02, .012)], 14, c, ex=(1, 0, 0)), 'wood', True), bar((0, -.02, .28), (0, -.012, .56), .022, .014, C['ink'] * 2, 'wood', (0, 1, 0)), bl((0, -.01, .585), (.012, .018, .02), c, 7, 5, 'wood')]; return shift(o, (0, 0, 0), rotm(-.18, r.normal(0, .1), 0))
@thing
def drum(r, c=None): c = pickc(r, 'red', 'blue', 'teal') if c is None else c; return [lt([(.15, 0), (.15, .20)], c, 16, 'wood', False), lt([(.152, .2), (.0, .202)], C['bone'], 16, 'canvas', False), ring((0, 0, .195), .155, .010, C['mustard'], n=16, mat='wood'), ring((0, 0, .01), .155, .010, C['mustard'], n=16, mat='wood')] + [tb([(.153 * math.cos(a), .153 * math.sin(a), .19), (.153 * math.cos(a + .2), .153 * math.sin(a + .2), .01)], .003, C['bone'], 3, 'canvas') for a in np.arange(0, TAU, .39)]
@thing
def trumpet(r, c=None): c = C['brass']; return [(lathe((0, 0, 0), [(.10, 0), (.06, .03), (.022, .10), (.012, .22), (.010, .42), (.016, .44)], c, 12, (3, 3)), 'metal', True), tb([(.0, 0, .16), (.05, 0, .17), (.06, 0, .25), (.05, 0, .33), (0, 0, .34)], .008, c, 6)]
@thing
def keys(r, c=None): return [ring((0, 0, .008), .035, .003, C['iron'], n=12)] + [q for i in range(4) for q in shift([tb([(0, .035, .006), (0, .11, .006)], .004, C['brass'], 5), ring((0, .025, .006), .012, .004, C['brass'], n=8, seg=5), box((.010, .10, .006), (.02, .012, .004), C['brass'], 'metal')], (0, 0, .004 * i), rotm(0, 0, .5 * i + r.normal(0, .1)))]
@thing
def kite(r, c=None): c = pickc(r, 'red', 'teal', 'mustard') if c is None else c; P = [(-.24, .0, .52), (0, -.02, .08), (.24, 0, .52), (0, .02, .82)]; return [(quad(P, c), 'canvas', False), (quad([(x, y + .004, z) for x, y, z in P[::-1]], c * .8), 'canvas', False), bar((0, -.008, .08), (0, .012, .82), .010, .008, C['wood'], 'wood', (0, 1, 0)), bar((-.24, -.008, .52), (.24, -.008, .52), .010, .008, C['wood'], 'wood', (0, 1, 0)), tb([(0, 0, .08), (.06, -.02, .03), (.02, -.08, .01), (.12, -.12, .008), (.10, -.22, .008)], .004, C['bone'], 4, 'canvas')] + [bl((x, y, z), (.03, .008, .014), C['cream'], 6, 4, 'canvas') for x, y, z in ((.05, -.03, .03), (.07, -.10, .014), (.11, -.17, .014))]
@thing
def plant(r, c=None): s = r.uniform(.08, .13); c = pickc(r, 'terra', 'teal', 'cream') if c is None else c; return [lt([(s * .66, 0), (s * .9, s * 1.35), (s * 1.06, s * 1.36), (s * 1.08, s * 1.72), (s * .94, s * 1.72)], c, 13), lt([(s * .93, s * 1.55), (.002, s * 1.6)], hexc('#5a3d42'), 10, 'felt')] + [(sheet(lambda u, v, a=a, l=l: np.array([math.cos(a), math.sin(a), 0]) * l * v ** 1.3 * .8 + np.array([-math.sin(a), math.cos(a), 0]) * (u - .5) * .045 * math.sin(math.pi * min(1, v + .12)) + np.array([0, 0, s * 1.55 + l * (v - .55 * v ** 2.6)]), 3, 6, lambda u, v: mix(C['green'], C['moss'], v) * 1.25, (.3, .8)), 'felt', True) for a, l in zip(np.arange(8) * TAU / 8 + r.uniform(0, 1), r.uniform(.14, .30, 8))]
@thing
def rug(r, c=None): c = pickc(r, 'red', 'teal', 'plum') if c is None else c; q = pickc(r, 'mustard', 'cream'); return [(tube([(-.6, 0, .08), (.6, 0, .08)], [.08, .08], 12, c), 'knit', True)] + [ring((x, 0, .08), .082, .006, q, 'x', 12, 5, 'canvas') for x in (-.35, .35)] + [disc((s * .602, 0, .08), .078, q * .8, 'x', 12, 'canvas') for s in (1,)]
@thing
def sack(r, c=None): c = C['pale'] if c is None else c; return [(slab((0, 0, .17), (.34, .28, .36), .12, (3, 3, 3), None, c, .02, 2., int(r.integers(50))), 'canvas', True), (tube([(0, 0, .32), (0, 0, .38), (.02, 0, .44)], [.06, .03, .06], 9, c, capB=False), 'canvas', True)]
@thing
def barrel(r, c=None): c = C['wood'] if c is None else c; return [(lathe((0, 0, 0), [(.20, 0), (.245, .16), (.26, .32), (.245, .48), (.20, .64), (.18, .63), (.0, .62)], c, 14, (2, 2), rfun=lambda a, t: 1 + .012 * np.cos(a * 14)), 'wood', True)] + [lt([(q + .006, z - .02), (q + .008, z), (q + .006, z + .02)], C['iron'], 14, 'metal', capA=False, capB=False) for q, z in ((.225, .10), (.257, .26), (.257, .38), (.225, .54))]
@thing
def wheel(r, c=None): c = C['wood'] if c is None else c; R = r.uniform(.28, .42); return shift([ring((0, 0, R), R, .028, c, 'y', 20, 7, 'wood'), (tube([(0, -.05, R), (0, .05, R)], [.05, .05], 9, c * .8), 'wood', True)] + [bar((0, 0, R), (R * math.cos(a), 0, R + R * math.sin(a)), .03, .022, c, 'wood', (0, 1, 0)) for a in np.arange(8) * TAU / 8], (0, 0, 0), rotm(-.16, 0, 0))
@thing
def ladder(r, c=None): c = C['pale'] if c is None else c; return [bar((s * .19, 0, 0), (s * .15, 0, 2.3), .05, .03, c, 'wood', (0, 1, 0), 3) for s in (-1, 1)] + [bar((-.18, 0, z), (.18, 0, z), .035, .025, c, 'wood', (0, 1, 0)) for z in np.arange(.25, 2.2, .29)]

# ------------------------------------------------------------ to sit on, and at
@thing
def stool(r, c=None): c = C['wood'] if c is None else c; return [lt([(.15, .40), (.16, .415), (.16, .44), (.15, .45), (.0, .445)], c, 14, 'wood')] + [bar((.09 * math.cos(a), .09 * math.sin(a), .41), (.16 * math.cos(a), .16 * math.sin(a), 0), .034, .034, c * .9, 'wood', (math.cos(a), math.sin(a), 0)) for a in (.5, 2.6, 4.7)] + [ring((0, 0, .17), .125, .010, c * .8, n=12, mat='wood')]
@thing
def chair(r, c=None):
    c = pickc(r, 'wood', 'teal', 'red', 'mustard', 'cream') if c is None else c; o = [(slab((0, 0, .44), (.42, .40, .045), .02, (3, 3, 2), None, c, .003, 1.4, 2), 'wood', False)]
    for x in (-.17, .17): o += [bar((x, -.16, .43), (x * 1.08, -.18, 0), .036, .036, c, 'wood', (0, 1, 0)), bar((x, .17, 0), (x * 1.02, .17, .45), .036, .036, c, 'wood', (0, 1, 0)), bar((x * 1.02, .17, .45), (x * .98, .25, .94), .036, .032, c, 'wood', (0, 1, 0))]
    return o + [bar((-.17, .243, .89), (.17, .243, .89), .09, .025, c, 'wood', (0, 1, 0))] + [bar((x, .19, .47), (x * .95, .237, .86), .025, .014, c, 'wood', (0, 1, 0)) for x in (-.09, 0, .09)] + [bar((-.17, y, .2), (.17, y, .2), .024, .024, c * .9, 'wood', (0, 1, 0)) for y in (-.17, .17)]
@thing
def armchair(r, c=None):
    c = pickc(r, 'rose', 'teal', 'moss', 'plum') if c is None else c; s = lambda ce, sz, rr, rot=None, k=1.: (slab(ce, sz, rr, (4, 4, 3), rot, c * k, .012, 1.4, 4), 'felt', True)
    return [s((0, 0, .26), (.76, .74, .28), .07, None, .85), s((0, -.05, .44), (.52, .60, .16), .07, None, 1.08), s((0, .30, .68), (.70, .20, .78), .09, rotm(-.16, 0, 0)), s((-.34, -.02, .50), (.17, .70, .40), .08), s((.34, -.02, .50), (.17, .70, .40), .08)] + [bar((x, y, .13), (x * 1.05, y * 1.05, 0), .05, .05, C['dark'], 'wood', (0, 1, 0)) for x in (-.28, .28) for y in (-.28, .28)]
@thing
def table(r, c=None): c = C['wood'] if c is None else c; return [(plank((-.6, (i - 1) * .24, .72), (.6, (i - 1) * .24, .72), .235, .04, (0, 0, 1), c, n=4), 'wood', False) for i in range(3)] + [bar((x, y, .70), (x * 1.04, y * 1.04, 0), .06, .06, c * .85, 'wood', (0, 1, 0)) for x in (-.5, .5) for y in (-.28, .28)] + [bar((-.5, y, .65), (.5, y, .65), .08, .025, c * .8, 'wood', (0, 1, 0)) for y in (-.28, .28)]
@thing
def round_(r, c=None): c = C['wood'] if c is None else c; return [lt([(.42, .69), (.44, .70), (.44, .725), (.42, .735), (.0, .734)], c, 20, 'wood'), lt([(.05, .7), (.035, .5), (.055, .3), (.045, .12), (.06, .08)], c * .85, 9, 'wood')] + [tb([(0, 0, .10), (.16 * math.cos(a), .16 * math.sin(a), .09), (.27 * math.cos(a), .27 * math.sin(a), .0)], [.035, .028, .022], c * .8, 6, 'wood') for a in (.4, 2.5, 4.6)]
@thing
def drawers(r, c=None): c = pickc(r, 'wood', 'teal', 'cream', 'dark') if c is None else c; return [(slab((0, 0, .46), (.86, .44, .90), .02, (4, 3, 4), None, c, .004, 1., 6), 'wood', False), (slab((0, -.01, .925), (.92, .50, .04), .015, (4, 3, 2), None, c * 1.08, .003, 1., 7), 'wood', False)] + [q for i in range(3) for q in [(slab((0, -.225, .20 + i * .27), (.76, .03, .23), .010, (3, 2, 2), None, c * 1.12, .002, 1.2, 8 + i), 'wood', False)] + [bl((s * .2, -.25, .20 + i * .27), (.02, .016, .02), C['brass'], 8, 5, 'metal') for s in (-1, 1)]]
@thing
def wardrobe(r, c=None): c = pickc(r, 'dark', 'wood', 'teal') if c is None else c; return [(slab((0, 0, .98), (1.0, .52, 1.88), .02, (4, 3, 6), None, c, .006, .9, 9), 'wood', False), (slab((0, -.02, 1.95), (1.12, .60, .09), .03, (4, 3, 2), None, c * 1.1, .004, .9, 10), 'wood', False), box((0, 0, .04), (1.04, .54, .08), c * .8)] + [q for s in (-1, 1) for q in [(slab((s * .24, -.265, 1.0), (.44, .03, 1.62), .010, (3, 2, 6), None, c * 1.1, .003, 1., 11), 'wood', False), (slab((s * .24, -.285, 1.32), (.30, .02, .80), .010, (3, 2, 4), None, c * 1.22, .002, 1., 12), 'wood', False), bl((s * .05, -.30, .98), (.018, .02, .018), C['brass'], 8, 5, 'metal')]]
@thing
def longclock(r, c=None):
    c = C['dark'] if c is None else c; o = [(slab((0, 0, .22), (.50, .32, .44), .02, (3, 3, 3), None, c, .004, 1.2, 1), 'wood', False), (slab((0, 0, .92), (.36, .24, 1.0), .015, (3, 2, 5), None, c * 1.05, .004, 1.2, 2), 'wood', False), (slab((0, 0, 1.62), (.50, .30, .46), .02, (3, 3, 3), None, c, .004, 1.2, 3), 'wood', False), (slab((0, 0, 1.87), (.58, .36, .06), .02, (3, 3, 2), None, c * 1.1, .003, 1.2, 4), 'wood', False), (tube([(0, -.13, 1.90), (0, .13, 1.90)], [(.22, .13)] * 2, 14, c, ex=(1, 0, 0)), 'wood', True), disc((0, -.156, 1.63), .175, C['bone'] * 1.12, 'y', 20), ring((0, -.156, 1.63), .18, .012, C['brass'], 'y', 20), bar((0, -.166, 1.63), (.03, -.166, 1.76), .012, .004, C['ink'], 'metal', (0, 1, 0)), bar((0, -.166, 1.63), (-.075, -.166, 1.68), .012, .004, C['ink'], 'metal', (0, 1, 0))]
    return o + [tb([(.145 * math.sin(a), -.160, 1.63 + .145 * math.cos(a)), (.16 * math.sin(a), -.160, 1.63 + .16 * math.cos(a))], .005, C['ink'], 4) for a in np.arange(12) * TAU / 12] + [box((0, -.122, .92), (.20, .02, .72), C['ink'] * 1.6), disc((.02, -.134, .74), .06, C['brass'], 'y', 14, 'metal'), tb([(.0, -.133, 1.25), (.02, -.133, .76)], .005, C['brass'], 4)]
@thing
def bed(r, c=None): c = C['brass']; q = C['rose']; o = [(slab((0, 0, .34), (.95, 1.9, .16), .05, (4, 6, 2), None, C['bone'], .01, 1., 3), 'canvas', True), (slab((0, -.22, .42), (1.0, 1.5, .10), .05, (6, 9, 2), None, q, .02, 1.6, 5), 'knit', True), (slab((0, .74, .46), (.7, .34, .14), .07, (4, 3, 2), None, C['bone'] * 1.1, .012, 1.6, 6), 'canvas', True)]; return o + [tb([(-.48, y, 0), (-.48, y, h), (-.30, y, h + .10), (0, y, h + .13), (.30, y, h + .10), (.48, y, h), (.48, y, 0)], .018, c, 7) for y, h in ((.96, .85), (-.96, .58))] + [tb([(x, y, .3), (x, y, h + .06)], .008, c, 5) for y, h in ((.96, .85), (-.96, .58)) for x in (-.28, -.10, .10, .28)]
@thing
def piano(r, c=None):
    c = C['dark'] * 1.25 if c is None else c; o = [(slab((0, .10, .62), (1.42, .46, 1.24), .02, (6, 3, 5), None, c, .005, .9, 2), 'wood', False), (slab((0, .10, 1.26), (1.50, .54, .05), .02, (6, 3, 2), None, c * 1.12, .004, .9, 3), 'wood', False), (slab((0, -.24, .68), (1.42, .30, .10), .02, (6, 2, 2), None, c * 1.05, .004, .9, 4), 'wood', False), box((0, -.27, .742), (1.26, .17, .02), C['bone'] * 1.15, 'clay')]
    o += [box((-.60 + i * .0327, -.23, .757), (.016, .10, .016), C['ink'] * 1.4, 'clay') for i in range(38) if i % 7 not in (2, 6)] + [bar((s * .64, -.34, .64), (s * .64, -.32, 0), .08, .08, c, 'wood', (0, 1, 0)) for s in (-1, 1)] + [q for s in (-1, 1) for q in (tb([(s * .42, -.14, 1.0), (s * .42, -.24, 1.0)], .010, C['brass'], 6), lt([(.03, 0), (.028, .02), (.012, .025), (.011, .12)], C['bone'], 8, c=(s * .42, -.24, 1.0)))]
    return o + [(quad([(-.24, -.15, .86), (.24, -.15, .86), (.24, -.135, 1.10), (-.24, -.135, 1.10)], C['bone'] * 1.1), 'canvas', False)]
@thing
def pram(r, c=None): c = pickc(r, 'teal', 'plum', 'ink') if c is None else c; return [(sheet(lambda u, v: np.array([(v - .5) * .9, math.cos(u * math.pi) * .23, .62 - .26 * math.sin(u * math.pi) * (1 - (2 * v - 1) ** 4 * .5)]), 9, 9, c, (1, 1)), 'canvas', True), (flip(sheet(lambda u, v: np.array([(v - .5) * .9, math.cos(u * math.pi) * .225, .625 - .25 * math.sin(u * math.pi) * (1 - (2 * v - 1) ** 4 * .5)]), 9, 9, C['bone'], (1, 1))), 'canvas', True), (sheet(lambda u, v: np.array([-.18 - .28 * math.sin(v * 1.5), math.cos(u * math.pi) * .24, .62 + .32 * math.sin(u * math.pi) * (.4 + .6 * math.cos(v * 1.5))]), 9, 5, c, (1, 1)), 'canvas', True), tb([(.42, -.2, .62), (.62, -.2, .82), (.62, .2, .82), (.42, .2, .62)], .012, C['brass'], 6)] + [ring((x, s * .24, .18), .17, .010, C['ink'] * 1.5, 'y', 14, 5, 'canvas') for x in (-.28, .28) for s in (-1, 1)] + [tb([(-.28, s * .23, .18), (.28, s * .23, .18)], .010, C['iron'], 5) for s in (-1, 1)] + [tb([(x, s * .23, .18), (x * .6, s * .20, .42)], .008, C['iron'], 5) for x in (-.28, .28) for s in (-1, 1)]
@thing
def bicycle(r, c=None): c = pickc(r, 'red', 'teal', 'mustard') if c is None else c; o = [ring((x, 0, .31), .30, .014, C['ink'] * 1.6, 'y', 22, 6, 'canvas') for x in (-.50, .50)] + [tb([(x, 0, .31), (x + .29 * math.cos(a), 0, .31 + .29 * math.sin(a))], .002, C['silver'], 3) for x in (-.5, .5) for a in np.arange(8) * TAU / 8]; return o + [tb(p, .013, c, 6) for p in ([(-.5, 0, .31), (-.16, 0, .30), (.34, 0, .68)], [(-.16, 0, .30), (-.24, 0, .78)], [(-.5, 0, .31), (-.22, 0, .66), (.34, 0, .72)], [(.34, 0, .74), (.40, 0, .56), (.50, 0, .31)])] + [tb([(.30, -.22, .86), (.36, -.12, .88), (.34, 0, .84), (.36, .12, .88), (.30, .22, .86)], .011, C['silver'], 6), bl((-.26, 0, .81), (.13, .07, .035), C['leather'], 9, 6, 'canvas'), tb([(.34, 0, .72), (.34, 0, .85)], .011, C['silver'], 6)]
@thing
def bath(r, c=None): c = C['bone'] * 1.05 if c is None else c; f = lambda u, v, k=1.: np.array([math.cos(u * TAU) * (.44 + .32 * v) * k, math.sin(u * TAU) * (.22 + .14 * v) * k, .14 + .44 * v ** 1.6]); return [(sheet(lambda u, v: f(u, v), 20, 7, c, (2, 1), True), 'clay', True), (flip(sheet(lambda u, v: f(u, v, .95) + [0, 0, .015], 20, 7, c * .95, (2, 1), True)), 'clay', True), (flip(sheet(lambda u, v: f(u, 0) * [v, v, 1] + [0, 0, .02], 20, 2, c * .9, (1, 1), True)), 'clay', True), (tube([f(u, 1) for u in np.linspace(0, 1, 21)], [.022] * 21, 6, c), 'clay', True)] + [tb([(x, y, .20), (x * 1.18, y * 1.25, .08), (x * 1.22, y * 1.3, .0)], [.03, .022, .030], C['brass'], 6) for x in (-.34, .34) for y in (-.15, .15)]
@thing
def lampstand(r, c=None, lit=True): c = pickc(r, 'butter', 'rose', 'cream') if c is None else c; o = [lt([(.14, 0), (.13, .02), (.03, .05), (.016, .10), (.014, 1.25)], C['brass'], 10, 'metal')]; f = lambda u, v: np.array([math.cos(u * TAU) * (.12 + .14 * v), math.sin(u * TAU) * (.12 + .14 * v), 1.52 - .30 * v]); return o + [(sheet(f, 16, 4, lambda u, v: (GLOW * (.75 + .35 * math.sin(v * 3))) * c * 1.1 if lit else c, (2, 1), True), 'lamp' if lit else 'canvas', True), (flip(sheet(f, 16, 4, GLOW * 1.4 if lit else c, (2, 1), True)), 'lamp' if lit else 'canvas', True)]
@thing
def tablelamp(r, c=None, lit=True): c = pickc(r, 'butter', 'rose', 'cream') if c is None else c; o = [lt([(.07, 0), (.065, .015), (.03, .03), (.05, .09), (.04, .15), (.012, .19), (.010, .25)], pickc(r, 'teal', 'terra', 'cream'), 12)]; f = lambda u, v: np.array([math.cos(u * TAU) * (.065 + .085 * v), math.sin(u * TAU) * (.065 + .085 * v), .42 - .19 * v]); return o + [(sheet(f, 16, 4, lambda u, v: (GLOW * (.75 + .35 * math.sin(v * 3))) * c * 1.1 if lit else c, (2, 1), True), 'lamp' if lit else 'canvas', True), (flip(sheet(f, 16, 4, GLOW * 1.4 if lit else c, (2, 1), True)), 'lamp' if lit else 'canvas', True)]

SMALL = 'books bookrow jar bottle teapot jug kettle candle clock alarm globe hourglass birdcage frame radio trophy ball top blocks bear hat boots parcel hatbox basket violin drum cup scales phone typewriter plant mirror trumpet boat horse'.split()
def put(K, g, kind, p, rz=0., s=1., seed=0, col=None, R=None, **k):
    """stand one somewhere. a fixed seed always gives the same thing"""
    r = np.random.default_rng(seed + 7); q = shift(W[kind](r, col if col is None or np.ndim(col) else (C[col] if col in C else hexc(col)), **k), p, (np.eye(3) if R is None else np.asarray(R)) @ rotm(0, 0, rz), s)
    for part, m, sm in q: K.add(g, part, m, sm)
    return q
