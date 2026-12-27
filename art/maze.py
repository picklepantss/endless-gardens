"""The Maze. One walk that doesn't end, one yard with a staircase going round it, a stroll along the tops of the walls, and the hedges.
Plan: x east, y north. The Long Walk runs north, towards a tower that keeps its distance. Two modules of it are built; the game lays them end to end."""
from place import *
P.name = 'maze'; P.x, P.y = (-62, 14), (-10, 74); P.st = .5; P.see = 1.0; P.tosun = sunfrom(-15, 17); P.sun = ((1, .70, .40), 8.2, .03); P.fill = ((-.35, -.60, -.70), (1, .76, .54), .95, 1.5); P.env = 'w_maze'; P.envk = 2.9; P.least = (.205, .158, .118); P.res = 2560; P.own = ['signs']
IN_, PA_, G, KO, MI, RE = '#3a2a38', '#ecd9b0', 'goudy-bookletter-1911', 'kotta-one', 'milonga', 'reenie-beanie'; SANDY = np.array([1.06, .92, .74])
signs.atlas('maze', [('nowalk', 420, 190, '#d9c294', IN_, [('NO WALKING ON THE WALLS', KO, 30), ('unless you already are', RE, 44)]), ('town', 620, 130, '#5d4c39', '#ffe0a0', ('THE CROOKED BOROUGH', G, 46)), ('town2', 460, 100, '#d9c294', IN_, ('Mind the houses', MI, 44)),
    *[(f'arm{i}', 420, 96, c, i_, (s, f, z)) for i, (c, i_, s, f, z) in enumerate((('#d9c294', IN_, 'THAT WAY', G, 54), ('#8f5a3c', '#ffe6b0', 'not that way', MI, 48), ('#5f7a68', '#f6e6bd', 'BACK, IF YOU MUST', KO, 34), ('#d9c294', '#8a3a2c', 'you were just there', RE, 54)))], ('later', 200, 90, '#b49a70', IN_, ('LATER', G, 54), dict(border=False)), ('live', 330, 150, PA_, IN_, [('NOT PART OF THE MAZE', KO, 24), ('we only live here', RE, 44)]), ('stairs', 330, 120, PA_, '#8a3a2c', ('THIS WAY UP', KO, 40), dict(border=False))], .8)
rr = np.random.default_rng(31)

# ------------------------------------------------------------ the Long Walk, x -1.5 .. 1.5
WX, WH, ML = 1.55, 7.2, 12.
def lean_(part, x0, k, y0=0.):          # walls that have been listening to each other for a long time
    v, f, u, c = part; v = v.copy(); z = np.clip(v[:, 2], 0, 9); v[:, 0] += k * z * .055 + k * .22 * np.sin(v[:, 1] * TAU / ML * 1. + x0) * (z / 7.) ** 2; return v, f, u, c
def walkwall(g, y0, y1, sd, seed, door_=None):
    a, b = ((sd * (WX + .55), y0), (sd * (WX + .55), y1)); inner = 1 if sd > 0 else -1; keep = [(1, 1), (1, -1)]; keep.remove((1, 1) if sd > 0 else (1, -1)); hw = .74
    e_ = .16; segs = [(y0 - e_, y1 + e_, 0)] if door_ is None else [(y0 - e_, door_ - hw, 0), (door_ + hw, y1 + e_, 0), (door_ - hw, door_ + hw, 2.42)]
    for i, (p, q, z0) in enumerate(segs):
        part, zt = block_wall((a[0], p), (a[0], q), z0, WH - z0, 1.1, .50, seed + i * 3, .62 if z0 == 0 else .3, (), [(0, 1), (0, -1), keep[0]], batter=.0, amp=1.25, tint=SANDY); K.add(g, lean_(part, 0, sd), 'oldstone', True)
    L = y1 - y0
    for k in range(2):          # a rib of bigger stones, going up out of sight
        y = y0 + L * (.02 + .5 * k) + .1
        for j in range(12): z = .30 + j * .58; w = .50 - .018 * j + rr.normal(0, .02); K.add(g, lean_(slab((sd * (WX - .06), y + rr.normal(0, .02), z), (.40, w, .54), .05, (2, 3, 3), rotm(0, 0, rr.normal(0, .03)), SANDY * rr.uniform(.82, 1.08), .03, USC, seed + j + k * 20), 0, sd), 'oldstone', True)
    n = K.objs.get('x')
    for y in np.arange(y0 + 1.1, y1, 2.0): O.spire(sd * (WX + .35 + .40) + rr.normal(0, .08), y + rr.normal(0, .25), WH - .3 + rr.uniform(-.2, .3), rr.uniform(1.1, 2.5), rr.uniform(.20, .32), int(seed + y * 7) % 997, g=g)
    for _ in range(5): y = rr.uniform(y0 + .4, y1 - .4); O.rock(sd * (WX - .12 - rr.uniform(0, .25)), y, 0, rr.uniform(.12, .34), int(rr.integers(900)), g=g)
def shy(g, name, y, seed):
    """a doorway with its hands over its eyes"""
    x = -WX; F = lambda q, z, o=0.: np.array([x + o - .02 * z, y + q, z])
    for s in (-1, 1):
        for j in range(5): K.add(g, slab(F(s * .82, .24 + j * .47, .04), (.32, .27, .46), .05, (3, 2, 3), rotm(0, 0, rr.normal(0, .03)), SANDY * rr.uniform(.92, 1.15), .02, USC, seed + j), 'oldstone', True)
    K.add(g, slab(F(0, 2.62, .06), (.46, 2.25, .44), .07, (3, 9, 3), None, SANDY * 1.12, .03, USC, seed + 9), 'oldstone', True); K.add(g, slab(F(0, .05, .05), (.8, 1.5, .12), .04, (3, 5, 2), None, SANDY * .95, .015, USC, seed + 8), 'oldstone', True)
    c = Clay(); S1 = SANDY * 1.12; o = F(0, 3.12, .10); c.add(ell((0, 0, 0), (.15, .25, .28)), S1); c.add(ell((.10, 0, -.05), (.07, .045, .075)), S1, .04); c.cut(path([(.12, -.08, -.155), (.142, 0, -.145), (.12, .08, -.155)], [.012] * 3), .015); c.add(ell((-.02, 0, .22), (.13, .21, .10)), S1, .05)
    for s in (-1, 1): c.add(path([(.06, s * .34, -.32), (.11, s * .27, -.10), (.13, s * .15, .03)], [.052, .046, .050]), S1, .03); [c.add(cap((.135, s * (.125 + k * .001), .035 + (k - 1.5) * .034), (.150, s * .035, .055 + (k - 1.5) * .040), .017, .014), S1, .012) for k in range(4)]
    v, f, cc = c.mesh((-.2, -.45, -.45), (.25, .45, .36), .020, 2600); K.add(g, (v + o, f, uv_box(v, f, 1.0), cc), 'oldstone', True)
    d = K.group(name, (x - .16, y, 0)); K.add(d, slab(F(0, 1.20, -.20), (.24, 1.40, 2.38), .05, (3, 6, 9), None, SANDY * .92, .05, USC, seed + 20), 'oldstone', True)
    for k, (q, z, w, h) in enumerate(((-.36, .5, .6, .8), (.34, .42, .62, .66), (.02, 1.32, 1.2, .62), (-.30, 1.98, .66, .5), (.38, 1.96, .52, .54))): K.add(d, slab(F(q, z, -.08), (.10, w, h), .04, (2, 3, 3), rotm(rr.normal(0, .03), 0, 0), SANDY * rr.uniform(.86, 1.05), .02, USC, seed + 30 + k), 'oldstone', True)
    q = K.group(name + '_glow', (x - .3, y, 0), light='none'); K.add(q, facing(sheet(lambda u, v: F(-.70 + 1.4 * u, .06 + 2.36 * v, -.52), 6, 8, lambda u, v: np.array([1.45, .92, .44]) * (1 - .55 * abs(u - .5) * 2) * (.55 + .5 * v)), (1, 0, 0)), 'lamp')
def module(name, y0, seed, prop=False):
    g = K.group(name, (0, y0, 0)); walkwall(g, y0, y0 + ML, -1, seed, y0 + 6.); walkwall(g, y0, y0 + ML, 1, seed + 50)
    if not prop: shy(g, 'shy_' + name[-1], y0 + 6., seed)
    return g
YA, YB = 34., 46.
module('mod_a', YA, 11); module('mod_b', YB, 71)
for k, y in enumerate((10, 22, 58)): P.props.add(module(f'px{k}', y, 11 if k % 2 == 0 else 71, True))
# the same again from a long way off: what is left of it once you can't count the stones
mf = K.group('mod_f', (0, 70, 0))
for sd in (-1, 1):
    a, b = (sd * (WX + .55), 70), (sd * (WX + .55), 70 + ML); keep = [(1, 1), (1, -1)]; keep.remove((1, 1) if sd > 0 else (1, -1)); part, _ = block_wall(a, b, 0, WH, 1.1, .95, 300 + sd, .62, (), [(0, 1), (0, -1), keep[0]], batter=.0, amp=1.25, tint=SANDY); K.add(mf, lean_(part, 0, sd), 'oldstone', True)
    for y in np.arange(71.1, 82, 2.0): O.spire(sd * (WX + .75) + rr.normal(0, .08), y, WH - .3 + rr.uniform(-.2, .3), rr.uniform(1.1, 2.5), rr.uniform(.20, .32), int(y * 7) % 997, g=mf)
    for k in range(2): K.add(mf, lean_(slab((sd * (WX - .06), 70.3 + 6 * k, 3.4), (.40, .46, 6.8), .05, (2, 3, 7), None, SANDY, .06, USC, 40 + k), 0, sd), 'oldstone', True)
K.add(mf, facing(sheet_uv(lambda u, v: (-1.6 + 3.2 * u, 70 + 12 * v, .0), 4, 9, SANDY * .8, lambda u, v: (u * 1.6, v * 6)), UP), 'paving')
K.parentless = True
for n in ('shy_a', 'shy_b', 'shy_a_glow', 'shy_b_glow'): P.dark.add(n) if 'glow' in n else P.hide.add(n)
# where she comes in: the bottom of the garden steps
g = K.group('mod_e', (0, -2, 0)); walkwall(g, -2, 10, 1, 131); walkwall(g, -2, 10, -1, 171)
ep = pierced(g, (-2.4, -2.45), (2.4, -2.45), 0, WH, [(1.62, 3.18, 0, 2.5, 'arch')], .9, ('oldstone', 'oldstone'), (SANDY, SANDY), (USC, USC), .5, solid=False, seed=4, wob=.05); O.arch(lambda x, y, o=0.: ep(2.4 + x, y, .02 + o), 1.56, 2.5, g, r=.15, seed=5)
for i in range(8): K.add(g, slab((0, -2.9 - i * .32, .08 + i * .155), (1.7, .36, .30), .04, (5, 2, 2), None, SANDY * rr.uniform(.9, 1.06), .012, USC, 300 + i), 'oldstone', True); K.box(0, -2.9 - i * .32, .8, .19, 0, -1, .16 + i * .155, 'stone', id='steps')
for s in (-1, 1): wall((s * 1.25, -2.9), (s * 1.25, -8.), .7, 4.6, 'mod_e', seed=20 + s, caps=.8); K.box(s * 1.75, -2.45, .95, .45, 0, -1, WH, 'stone')
K.group('g_lamp', light='none'); K.add('g_lamp', facing(sheet(lambda u, v: (-.9 + 1.8 * u, -5.9, 1.2 + 2.6 * v), 5, 5, lambda u, v: np.array([1.25, .80, .42]) * (.5 + .5 * v)), (0, 1, 0)), 'lamp'); K.box(0, -5.75, 1., .1, 0, -1, 6, 'stone', id='top'); light(0, -4.6, 2.4, 14, (1, .72, .40), .3)
at('garden', 0, -1.4, 0); at('start', 0, -1.4, 0); at('back', 0, 3, 180)
for s in (-1, 1): K.box(s * (WX + .6), 80, .6, 90, 0, -1, WH, 'stone', id='walk', wall=1)
for y0, k in ((-2, 5), (YA, 7), (YB, 7)):          # what comes down off walls in the course of a century
    gg = 'mod_e' if y0 < 0 else 'mod_a' if y0 == YA else 'mod_b'
    for _ in range(k): y = rr.uniform(y0 + .5, y0 + 11.5); x = rr.choice([-1, 1]) * rr.uniform(.9, 1.35); K.card(['c_straw', 'c_grass', 'c_straw'][rr.integers(3)], (x, y, -.02), rr.uniform(.4, .8), rr.uniform(.35, .7), rr.uniform(0, 3), tint=(1, .9, .7), grp='c_' + gg)
    for _ in range(9): y = rr.uniform(y0 + .5, y0 + 11.5); x = rr.uniform(-1.2, 1.2); a = rr.uniform(0, 3); K.add(gg, tube([(x - .28 * math.cos(a), y - .28 * math.sin(a), .02), (x, y, .045), (x + .26 * math.cos(a + .4), y + .26 * math.sin(a + .4), .02)], [.012, .010, .004], 5, ROOTC * .8), 'bark')
    for k_ in range(2): y = y0 + rr.uniform(1.5, 10.5); O.root([(-1.5, y, 2.6 + k_), (-1.36, y + .3, 1.6), (-1.30, y + .1, .7), (-1.1, y + .4, .06), (-.7, y + .8, .02)], .05, .02, gg)
# ------------------------------------------------------------ the yard with the staircase in it. x -19 .. -5, y 9 .. 23
CX0, CX1, CY0, CY1, CH = -19., -5., 9., 23., 4.7; TOP = 2.5; NX0, NX1 = -10.6, -7.6; T_ = 1.4
wall((CX0, CY0 - T_ / 2), (CX1, CY0 - T_ / 2), T_, CH, vines=.8, seed=41, spires=((2, 1.5, .28), (7, 2.2, .32), (12, 1.2, .26)), vside=(1,)); wall((CX0 - T_ / 2, CY1 + T_), (CX0 - T_ / 2, CY0 - T_), T_, CH, vines=.5, seed=42, spires=((4, 1.8, .3), (11, 1.4, .26)), vside=(1,))
hp = pierced('st_wall', (CX1 + T_ / 2, CY0 - T_), (CX1 + T_ / 2, CY1 + T_), 0, CH, [(7.7, 9.1, 0, 2.4, 'arch')], T_, ('oldstone', 'oldstone'), (SANDY, SANDY), (USC, USC), .5, solid=True, id='yard', seed=43, wob=.06, m='stone'); O.arch(lambda x, y, o=0.: hp(8.4 - x, y, -(T_ + .02 + o)), 1.4, 2.4, 'st_wall', r=.14, seed=44); K.box(CX1 + T_, CY0 - T_ + 8.4, .06, .75, 0, -1, 2.4, 'stone', id='yarddoor'); K.add('g_lamp', facing(sheet(lambda u, v: (CX1 + T_ - .1, CY0 - T_ + 7.6 + 1.6 * u, 2.45 * v), 4, 5, lambda u, v: np.array([.55, .30, .13]) * (.12 + .75 * v ** 2)), (-1, 0, 0)), 'lamp'); light(CX1 + .5, CY0 - T_ + 8.4, 1.6, 9, (1, .66, .36), .2)
at('yard', CX1 - .9, CY0 - T_ + 8.4, 270); at('yarddoor', CX1 - .4, CY0 - T_ + 8.4, 90)
wall((NX0, CY1 + T_ / 2), (CX0, CY1 + T_ / 2), T_, CH, seed=45, vines=.7, vside=(1,), spires=((3, 2., .3),)); wall((CX1, CY1 + T_ / 2), (NX1, CY1 + T_ / 2), T_, CH, seed=46, vines=.7, vside=(1,), spires=((1, 1.7, .3),))
def top_(x0, x1, y0, y1, seed):          # a stretch of wall that is comfortable to walk along
    a, b = ((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1); th = x1 - x0
    if x1 - x0 > y1 - y0: a, b, th = (x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2), y1 - y0
    part, _ = block_wall(a, b, 0, TOP - .10, th, .42, seed, .0, (), (), amp=.8); K.add('st_wall', part, 'oldstone', True); K.box((x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2, 0, -1, TOP, 'stone', id='top')
    nx, ny = max(1, round((x1 - x0) / .72)), max(1, round((y1 - y0) / .72))
    for i in range(nx):
        for j in range(ny): w, d = (x1 - x0) / nx, (y1 - y0) / ny; K.add('st_wall', slab((x0 + (i + .5) * w, y0 + (j + .5) * d, TOP - .09 + rr.normal(0, .010)), (w - .03, d - .03, .20), .035, (3, 3, 2), rotm(rr.normal(0, .010), rr.normal(0, .010), rr.normal(0, .02)), SANDY * rr.uniform(.92, 1.16), .012, USC, int(rr.integers(97))), 'oldstone', True)
def rail(x0, y0, x1, y1): K.box((x0 + x1) / 2, (y0 + y1) / 2, max(abs(x1 - x0) / 2, .08), max(abs(y1 - y0) / 2, .08), 0, TOP - .1, TOP + .65, 'stone', id='rail'); n = int(max(abs(x1 - x0), abs(y1 - y0)) / .62); [K.add('st_wall', chip((x0 + (x1 - x0) * (i + .5) / n + rr.normal(0, .04), y0 + (y1 - y0) * (i + .5) / n + rr.normal(0, .04), TOP + .08), rr.uniform((.26, .26, .16), (.46, .44, .36)), rotm(0, 0, rr.uniform(0, 3)), SANDY * rr.uniform(.85, 1.1), .1, i + 50, 8, 6), 'oldstone', True) for i in range(n) if rr.random() < .82]
WXc = (NX0 + NX1) / 2; W0, W1 = WXc - .8, WXc + .8; JY = 35.
top_(NX0, NX1, CY1 + .02, CY1 + T_, 51); top_(W0, W1, CY1 + T_, JY - .8, 52); top_(-22.4, W1 + .9, JY - .8, JY + .8, 53)
rail(W0, CY1 + T_, W0, JY - .8); rail(W1, CY1 + T_, W1, JY - .8); rail(W1 + .9, JY - .8, W1 + .9, JY + .8); rail(W1, JY - .8, W1 + .9, JY - .8); rail(-20.4, JY + .8, W1 + .9, JY + .8); rail(-22.4, JY - .8, W0, JY - .8); rail(-22.4, JY - .8, -22.4, JY + .8); rail(NX0, CY1 + T_, W0, CY1 + T_); rail(W1, CY1 + T_, NX1, CY1 + T_); rail(NX0 - .05, CY1 + .1, NX0 - .05, CY1 + T_); rail(NX1 + .05, CY1 + .1, NX1 + .05, CY1 + T_)
for i in range(10): z = TOP - .25 * (i + 1) + .0; y = JY + .8 + .16 + i * .32; K.add('st_wall', slab((-21.4, y, z / 2), (1.9, .36, max(z, .1)), .04, (5, 2, 3), None, SANDY * rr.uniform(.9, 1.08), .015, USC, 330 + i), 'oldstone', True); z > .1 and K.box(-21.4, y, .95, .17, 0, -1, z, 'stone', id='down')
for s in (-1, 1): K.box(-21.4 + s * 1.05, JY + 2.3, .08, 1.5, 0, -1, TOP + .5, 'stone', id='rail')
sign('st_props', 'nowalk', (W1 + .05, CY1 + T_ + 3.2, TOP + .62), .62, .28, (0, -1, 0), (.1, 0, 1)); K.add('st_props', plank((W1 + .09, CY1 + T_ + 3.2, TOP - .1), (W1 + .11, CY1 + T_ + 3.2, TOP + .5), .07, .05, (1, 0, 0), WOODC), 'wood')
at('gap', WXc, CY1 + .7, 0, TOP); at('junction', WXc, JY, 270, TOP); at('steps', -21.4, JY + 4.6, 0); P.extra['court'] = [CX0, CX1, -CY1, -CY0]; P.extra['notch'] = [NX0, NX1, TOP]
# things people lost down there, seen from above
for k, (x, y) in enumerate(((-13.4, 28.6), (-5.6, 28.), (-13.8, 31.4))): set_('st_props', ['umbrella', 'ball', 'chair'][k], x, y, 0, 40 * k, 1., k, col=['#a8432f', '#c99a3c', None][k])
cloth_line((-18.4, 31.6, 2.5), (-12.4, 26.9, 2.6), .5, 5, 9)
# ---- the signpost, who has opinions
px, py = W1 + .28, JY + .1; O_ = np.array([px, py, TOP]); K.add('st_props', tube([O_ - [0, 0, .1], O_ + [.02, 0, 1.0], O_ + [-.02, .02, 2.42]], [.085, .070, .060], 9, WOODC * .95, (3, 1.4)), 'wood', True); K.add('st_props', lathe(O_ + [-.02, .02, 2.40], [(.10, 0), (.13, .05), (.09, .12), (.02, .22)], TERRA * .9, 9), 'wood', True)
c = Clay(); WW = WOODC * 1.05; c.add(ell((-.05, 0, 0), (.06, .085, .13)), WW); c.add(ell((-.11, 0, -.015), (.035, .022, .040)), WW, .02)
for s in (-1, 1): c.cut(ell((-.098, s * .036, .040), (.02, .020, .020)), .008); c.add(ell((-.092, s * .036, .072), (.02, .026, .010)), WW * .8, .008)
c.cut(path([(-.10, -.035, -.068), (-.108, 0, -.076), (-.10, .035, -.068)], [.007] * 3), .008); v, f, cc = c.mesh((-.18, -.13, -.16), (.05, .13, .16), .010, 1400); K.add('st_props', (v + O_ + [.0, 0, 1.55], f, uv_box(v, f, 2), cc), 'wood', True)
for s, n in ((-1, 'L'), (1, 'R')): w = O_ + [-.088, s * .036, 1.588]; gg = K.group('post_eye' + n, w); q = eyeball((0, 0, 0), .017); K.add(gg, (q[0] @ rotm(0, 0, -math.pi / 2).T + w, *q[1:]), 'eye_misc', True)
for i, (z, a) in enumerate(((2.18, 200), (1.98, 300), (1.80, 95), (1.30, 20))):
    o = O_ + [0, 0, z]; gg = K.group(f'arm_{i}', o); d = np.array([0, 1., 0]); K.add(gg, plank(o + d * .10, o + d * .86, .19, .035, (1, 0, 0), WOODC * rr.uniform(.8, 1.1), n=5), 'wood')
    for sd in (1, -1): p4 = [o + [sd * .022, sd * q * .37 + .48, h] for q, h in ((-1, -.078), (1, -.078), (1, .078), (-1, .078))]; (a_, b_, c_, d_) = UVS[f'arm{i}']; K.add(gg, facing(quad(p4, (1, 1, 1), ((a_, b_), (c_, b_), (c_, d_), (a_, d_))), (sd, 0, 0)), 'signs')
K.cyl(px, py, .16, TOP - .1, TOP + 2.4, 'wood', id='signpost'); P.extra['signpost'] = g2t(O_)

# ------------------------------------------------------------ the staircase itself. carried in from somewhere grander
from shared import staircase
staircase('stair', (-15., 12.0, 0.))
fx, fy = -12.2, 13.4; K.add('st_wall', lathe((fx, fy, 0), [(1.16, 0), (1.20, .10), (1.04, .16), (1.02, .42), (1.18, .50), (1.18, .58), (1.02, .60), (.96, .40), (.1, .36)], SANDY * 1.08, 20, (USC, USC)), 'oldstone', True); K.cyl(fx, fy, 1.16, -1, .58, 'stone', id='fountain', climb=1); K.add('st_wall', lathe((fx, fy, .3), [(.26, 0), (.18, .2), (.20, .42), (.30, .50), (.02, .52)], SANDY * 1.1, 12, (USC, USC)), 'oldstone', True)
c = Clay(); FC = SANDY * 1.14; c.add(ell((0, 0, 0), (.20, .30, .24)), FC); c.add(ell((0, -.30, -.02), (.12, .10, .10)), FC, .08); c.add(ell((0, -.385, -.02), (.075, .035, .055)), FC * 1.04, .02); c.cut(ell((0, -.43, -.02), (.034, .04, .024)), .01)
for s in (-1, 1): c.add(ell((s * .185, -.13, .00), (.10, .14, .13)), FC * 1.03, .05); c.add(ell((s * .13, -.20, .155), (.05, .05, .05)), FC * 1.05, .02); c.cut(ell((s * .155, -.235, .165), (.02, .016, .02)), .006); c.add(path([(s * .16, .02, -.10), (s * .30, .10, -.16), (s * .34, .20, -.12)], [.05, .035, .012]), FC, .04)
c.add(path([(0, .24, .04), (0, .40, .16), (0, .46, .34)], [.12, .07, .03]), FC, .06); c.add(ell((0, .50, .40), (.17, .06, .10), rotm(.5, 0, 0)), FC, .04); c.add(path([(0, -.10, .22), (0, .05, .33), (0, .18, .24)], [.02, .035, .02]), FC, .04); v, f, cc = c.mesh((-.42, -.50, -.28), (.42, .62, .52), .020, 3200); fo = np.array([fx, fy, 1.02]); K.add(K.group('fish', fo), (v + fo, f, uv_box(v, f, 1.1), cc), 'oldstone', True); P.extra['fish'] = g2t(fo); None
set_('st_props', 'trunk', -17.6, 10.4, 0, 20, 1., 3, solid=(.5, .6)); set_('st_props', 'basket', -16.6, 10.1, 0, 0, 1., 2)

# ------------------------------------------------------------ the hedges. a 5 x 5 plan with one way through
HX, HY, CS = -30.6, 40.3, 4.2; cen = lambda i, j: (HX + (i + .5) * CS, HY + (j + .5) * CS)
WAY = [(2, 0), (1, 0), (1, 1), (1, 2), (2, 2), (3, 2), (3, 1), (4, 1), (4, 2), (4, 3), (3, 3), (3, 4)]; OPEN = {frozenset(q) for q in zip(WAY[:-1], WAY[1:])} | {frozenset(q) for q in (((1, 0), (0, 0)), ((0, 0), (0, 1)), ((2, 2), (2, 1)), ((4, 1), (4, 0)), ((4, 0), (3, 0)), ((1, 2), (1, 3)), ((1, 3), (0, 3)), ((0, 3), (0, 4)), ((0, 4), (1, 4)), ((1, 4), (1, 3)), ((3, 3), (2, 3)), ((2, 3), (2, 4)), ((4, 3), (4, 4)), ((0, 2), (0, 3)))}
def hed(a, b, h=2.55): L = math.dist(a, b); hedge(a, b, 1.05, h * rr.uniform(.94, 1.06), tint=(.70, 1.06, .62), cards=1.15, cell=.55, rnd_=.42, seed=int(rr.integers(999)))
for j in range(6):          # rows
    run = None
    for i in range(6):
        shut = i < 5 and (not ((j == 0 and i == 2) or (j == 5 and i == 3))) and (j in (0, 5) or frozenset(((i, j - 1), (i, j))) not in OPEN)
        if shut and run is None: run = i
        if not shut and run is not None: hed((HX + run * CS - .5, HY + j * CS), (HX + i * CS + .5, HY + j * CS)) if j < 5 else None; run = None
for i in range(6):
    run = None
    for j in range(6):
        shut = j < 5 and (i in (0, 5) or frozenset(((i - 1, j), (i, j))) not in OPEN)
        if shut and run is None: run = j
        if not shut and run is not None: hed((HX + i * CS, HY + run * CS - .5), (HX + i * CS, HY + j * CS + .5)); run = None
P.extra['way'] = [[round(a, 2), round(-b, 2)] for a, b in [(-21.4, 39.)] + [cen(*q) for q in WAY] + [(cen(3, 4)[0], 60.6)]]
for x0, x1 in ((HX - .5, HX + 2 * CS), (HX + 3 * CS, HX + 5 * CS + .5)): wall((x0, HY - .9), (x1, HY - .9), .8, 2.7, seed=int(x0 * 3) % 97, vines=.6, colh=2.7)
wall((HX - .9, HY - 5.), (HX - .9, HY + 21.6), .9, 3.0, seed=61, vines=.4); wall((HX + 21.6, HY + 21.6), (HX + 21.6, HY - 5.), .9, 3.0, seed=62, vines=.4); wall((HX - .9, JY - .9), (-22.4, JY - .9), 1., 2.8, seed=63, vines=.4); wall((-20.2, JY + 3.9), (HX + 21.6, JY + 3.9), .9, 2.8, seed=64, vines=.4)
# a head somebody was going to stand on something. he has been lying in cell (0, 0..1) for a very long time
hx, hy = cen(0, 0); hx -= .55; hy += 2.4; c = Clay(); S1 = SANDY * 1.0; c.add(ell((0, 0, .45), (1.15, 1.75, 1.05)), S1); c.add(ell((.10, -1.35, .42), (.85, .80, .75)), S1, .3); c.add(path([(0, .10, 1.38), (0, -.42, 1.70), (0, -.62, 1.62)], [.20, .24, .22]), S1, .12)
for s in (-1, 1): c.add(ell((s * .46, .35, 1.30), (.40, .15, .14)), S1, .10); c.cut(ell((s * .44, .06, 1.40), (.27, .19, .13)), .06); c.add(ell((s * .44, .06, 1.26), (.25, .17, .14)), S1 * 1.04, .02); c.cut(path([(s * .22, -.02, 1.385), (s * .44, -.09, 1.39), (s * .66, -.02, 1.35)], [.022] * 3), .02); c.add(ell((s * 1.10, .15, .55), (.16, .32, .42)), S1, .06)
c.add(path([(-.36, -1.02, 1.22), (0, -1.08, 1.32), (.36, -1.02, 1.22)], [.09, .13, .09]), S1 * 1.03, .06); c.add(path([(-.30, -1.26, 1.16), (0, -1.30, 1.22), (.30, -1.26, 1.16)], [.08, .12, .08]), S1 * 1.03, .06); c.cut(path([(-.44, -1.13, 1.20), (0, -1.18, 1.27), (.44, -1.13, 1.20)], [.025] * 3), .02)
for a in np.linspace(-2.6, 2.6, 9): c.add(path([(math.sin(a) * .8, 1.2, .7 + .5 * math.cos(a * .5)), (math.sin(a) * 1.15, 1.9, .5 + .3 * math.cos(a * .5)), (math.sin(a) * 1.35, 2.35, .20)], [.20, .20, .10]), S1 * .95, .08)
v, f, cc = c.mesh((-1.7, -2.4, -.2), (1.7, 2.8, 2.1), .055, 6500); R_ = rotm(0, 0, .06); v = v + n3(v, 2.2, 3)[:, None] * .02; K.add(K.group('sleeper', (hx, hy, 0)), (v @ R_.T + [hx, hy, 0], f, uv_box(v, f, USC * 1.4), cc * mix(np.array([.80, .84, .50]), np.ones(3), np.clip(v[:, 2:3] / .9, 0, 1))), 'oldstone', True); K.box(hx, hy, 1.05, 2.2, .06, -1, 1.25, 'stone', id='sleeper', climb=1); at('sleeper', hx + 1.6, hy - 1.6, 300)
for _ in range(16): a = rr.uniform(0, TAU); K.card(['c_grass', 'c_daisy', 'c_leaves'][rr.integers(3)], (hx + 1.2 * math.cos(a), hy + 2.0 * math.sin(a), -.05), .7, rr.uniform(.5, .9), rr.uniform(0, 3))
# two old gardeners' pebble game, a sundial, an urn that has the bench to itself, and a front door in a hedge
gx, gy = cen(0, 4); K.add('st_stone', slab((gx, gy, .30), (.86, .86, .60), .05, (4, 4, 3), rotm(0, 0, .3), SANDY, .02, USC, 3), 'oldstone', True); K.box(gx, gy, .45, .45, .3, -1, .62, 'stone', id='board', climb=1)
for i in range(8):
    for j in range(8):
        if (i + j) % 2: K.add('st_stone', facing(quad([(rotm(0, 0, .3) @ np.array([(i - 4 + a) * .095, (j - 4 + b) * .095, 0])) + [gx, gy, .617] for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))], hexc('#6a4a3a')), UP), 'plaster')
for k in range(11): p_ = rotm(0, 0, .3) @ np.array([(rr.integers(8) - 3.5) * .095, (rr.integers(8) - 3.5) * .095, 0]); K.add('st_props', ball(p_ + [gx, gy, .64], (.030, .028, .024), [CREAM, hexc('#5a4038')][k % 2] * rr.uniform(.9, 1.1), 7, 5), 'clay', True)
for a in (.3, .3 + math.pi): K.add('st_stone', slab((gx + math.cos(a) * 1.05, gy + math.sin(a) * 1.05, .19), (.5, .5, .40), .06, (3, 3, 2), rotm(0, 0, a), SANDY * .95, .02, USC, 5), 'oldstone', True)
P.extra['board'] = [round(gx, 2), .6, round(-gy, 2)]
sx, sy = cen(3, 0); K.add('st_stone', lathe((sx, sy, 0), [(.42, 0), (.40, .10), (.20, .16), (.16, .70), (.24, .82), (.34, .88), (.34, .96), (.05, .965)], SANDY * 1.05, 14, (1, 1)), 'oldstone', True); K.add('st_props', facing((np.array([(sx, sy - .20, .97), (sx, sy + .16, .97), (sx, sy + .16, 1.22)]), np.array([(0, 1, 2)]), np.zeros((1, 3, 2)), np.tile(BRASS, (3, 1))), (1, 0, 0)), 'metal'); K.add('st_props', flip(facing((np.array([(sx, sy - .20, .97), (sx, sy + .16, .97), (sx, sy + .16, 1.22)]), np.array([(0, 1, 2)]), np.zeros((1, 3, 2)), np.tile(BRASS, (3, 1))), (1, 0, 0))), 'metal'); sign('st_props', 'later', (sx, sy - .345, .92), .20, .09, (1, 0, 0), (0, 0, 1), frame=False, off=.003); K.cyl(sx, sy, .42, -1, 1., 'stone', id='dial'); P.extra['dial'] = [round(sx, 2), .95, round(-sy, 2)]
ux, uy = cen(4, 4); ux += .9; K.add('st_stone', slab((ux, uy, .42), (.55, 1.7, .12), .04, (3, 7, 2), None, SANDY * 1.05, .015, USC, 7), 'oldstone', True); [K.add('st_stone', slab((ux, uy + s * .6, .18), (.42, .24, .38), .04, (3, 2, 2), None, SANDY, .015, USC, 8), 'oldstone', True) for s in (-1, 1)]; K.add('st_props', lathe((ux, uy + .1, .48), [(.10, 0), (.13, .03), (.05, .08), (.17, .22), (.24, .40), (.20, .52), (.26, .56), (.25, .59), (.17, .55)], hexc('#8a6a3a') * 1.2, 16), 'metal', True); K.box(ux, uy, .30, .88, 0, -1, .5, 'stone', id='bench', climb=1); K.card('c_fox', (ux, uy + .1, .95), .6, .9, 1.); K.card('c_grass', (ux, uy + .1, .95), .6, .7, 2.4); P.extra['urn'] = [round(ux, 2), .9, round(-uy, 2)]
dx, dy = cen(2, 1); dy = HY + CS + .52; g = 'st_props'; K.add(g, slab((dx, dy - .02, .55), (.86, .14, 1.12), .06, (4, 2, 5), None, SANDY, .02, USC, 12), 'oldstone', True)
for i in range(4): K.add(g, plank((dx - .20 + i * .133, dy + .07, .05), (dx - .20 + i * .133, dy + .07, .88), .128, .03, (0, 1, 0), hexc('#a8432f') * 1.05), 'wood')
K.add(g, ball((dx + .16, dy + .10, .45), .022, BRASS, 8, 6), 'metal', True); K.add('g_lamp', facing(quad([(dx - .08, dy + .088, .64), (dx + .08, dy + .088, .64), (dx + .08, dy + .088, .80), (dx - .08, dy + .088, .80)], BUT * [1.6, 1.1, .7]), (0, 1, 0)), 'lamp'); sign(g, 'live', (dx + .62, dy + .10, .62), .34, .155, (-1, 0, 0), (0, 0, 1)); roof(g, (dx, dy), (1, 0), .34, 1.0, 1.08, .42, .06, .04, TERRA, 3); pot(g, dx - .62, dy + .2, 0, .10, ROSE * .9, 'c_daisy'); light(dx, dy + .5, .8, 3.5, (1, .74, .4), .06); P.extra['front'] = [round(dx, 2), .5, round(-dy, 2)]

# ------------------------------------------------------------ the town wall, and the door in it
TY = 62.4; TX = cen(3, 4)[0]; tw = pierced('st_town', (-38, TY), (-3.0, TY), 0, 5.6, [(TX + 38 - 1.15, TX + 38 + 1.15, 0, 3.3, 'arch')], 1.1, ('oldstone', 'oldstone'), (SANDY * 1.02,) * 2, (USC, USC), .62, solid=True, id='town', seed=70, wob=.07, m='stone', only=1); O.arch(lambda x, y, o=0.: tw(TX + 38 + x, y, .05 + o), 2.3, 3.3, 'st_town', r=.20, seed=72); g = K.group('st_town')
wall((HX + 15.2, TY - .6), (HX + 15.2, TY - 1.8), .7, 3.6, seed=71) if False else None
door('town_door', tw, TX + 38 - 1.13, TX + 38 + 1.13, 0, 3.28, hexc('#7a4a34') * 1.15, side=1, out=-.28); K.box(TX, TY, 1.15, .16, 0, -1, 3.3, 'wood', id='town_door_')
for z in (.5, 1.7, 2.7): K.add('town_door', plank(tw(TX + 38 - 1.05, z, -.215), tw(TX + 38 + .7, z, -.215), .13, .02, (0, -1, 0), IRON * 1.2), 'metal')
K.add('town_door', ring((TX + .45, TY - .39, 1.24), .125, .022, BRASS, 'y', 18, 7)[0], 'metal', True); K.add('town_door', ball((TX + .45, TY - .365, 1.37), .045, BRASS, 9, 7), 'metal', True)
K.add(K.group('hatch_dark', (TX - .25, TY - .30, 1.52), light='none'), facing(quad([(TX - .43, TY - .352, 1.42), (TX - .07, TY - .352, 1.42), (TX - .07, TY - .352, 1.64), (TX - .43, TY - .352, 1.64)], INK * .25), (0, -1, 0)), 'lamp'); P.dark.add('hatch_dark'); hh = K.group('hatch', (TX - .25, TY - .37, 1.53)); K.add(hh, plank((TX - .25, TY - .37, 1.40), (TX - .25, TY - .37, 1.66), .40, .03, (0, -1, 0), hexc('#8a5a3c')), 'wood'); K.add(hh, ball((TX - .25, TY - .395, 1.53), .022, BRASS, 8, 6), 'metal', True)
for s, n in ((-1, 'L'), (1, 'R')): w = np.array([TX - .25 + s * .075, TY - .345, 1.535]); gg = K.group('hatch_eye' + n, w); q = eyeball((0, 0, 0), .040); K.add(gg, (q[0] + w, *q[1:]), 'eye_misc', True); P.hide.add('hatch_eye' + n)
sign('st_town', 'town', (TX, TY - .72, 3.98), 1.9, .48, (1, 0, 0), (0, 0, 1)); sign('st_town', 'town2', (TX + 2.35, TY - .66, 1.75), .92, .21, (1, 0, -.05), (.05, 0, 1)); lantern(TX - 1.75, TY - 1.05, 2.45, (TX - 1.75, TY - .55, 2.75), 1.15, 42); lantern(TX + 1.75, TY - 1.05, 2.45, (TX + 1.75, TY - .55, 2.75), 1.15, 42)
light(TX, TY - 1.5, 3.1, 26, (1, .70, .38), .25); at('town', TX, TY - 1.5, 180); at('town_door', TX, TY - 1.35, 0); P.extra['hatch'] = [round(TX - .25, 3), 1.53, round(-(TY - .37), 3)]
for x0, x1, s in ((HX - .9, TX - 2.4, 5), (TX + 2.4, HX + 21.6, 6)): bed_ = [(rr.uniform(x0, x1), TY - rr.uniform(.8, 1.7)) for _ in range(18)]; [K.card(['c_fox', 'c_grass', 'c_daisy'][rr.integers(3)], (x, y, -.03), .7, rr.uniform(.7, 1.2), rr.uniform(0, 3)) for x, y in bed_]
# houses that couldn't wait to see who it was, and the rest of the town going up behind them. The tall ones stand exactly at the end of the Long Walk
q = np.random.default_rng(5); K.group('far'); K.group('far_lamp', light='none', shadow=False); HC = np.array([-1., TY + 62.]); hz = lambda x, y: 11.5 * math.exp(-(((x - HC[0]) / 1.6) ** 2 + (y - HC[1]) ** 2) / (2 * 21. ** 2)) - 1.; placed = []
for i, x in enumerate(np.arange(-37, -4, 3.7)): w = 2.1 * q.uniform(.85, 1.2); y = TY + 3.6 + q.uniform(-.3, 1.4); far(x + q.normal(0, .5), y, w, 6.6 + q.uniform(-1.4, 2.2), 400 + i, -.4); placed.append((x, y, w))
for i in range(900):
    a, r_ = q.uniform(0, TAU), 52 * q.random() ** .62; x, y = HC[0] + math.cos(a) * r_ * 1.35, HC[1] + math.sin(a) * r_; w = q.uniform(2.6, 4.5)
    if y < TY + 6 or y > HC[1] + 12 or x < -56 or x > 30 or r_ < 6 or (abs(x) < 6 and y < 110) or len(placed) > 92 or any(math.hypot(x - u, y - v) < (w + ww) * .62 for u, v, ww in placed): continue
    placed.append((x, y, w)); far(x, y, w * .86, q.uniform(5, 9.5) + max(0, 15 - r_) * .5, 500 + i, hz(x, y) - .5)
for dx, dy, w, h, rf, sd in ((0, 0, 5.6, 25, 12, 901), (-6.2, -2, 4.4, 17, 9, 902), (6.4, 1, 4.6, 19, 8, 903), (2.6, -5, 3.8, 12, 7, 904), (-2.8, 5, 4.2, 21, 10, 905), (11.5, -1, 3.8, 11, 8, 906), (-11.6, 1, 3.6, 10, 7, 907)): far(HC[0] + dx, HC[1] + dy, w, h, sd, hz(HC[0] + dx, HC[1] + dy) - 1, rf)
# the rest of it, as far as the evening goes
lo = np.random.default_rng(8); K.group('st_far', shadow=False)
def low(a, b, h): a, b = np.array(a, float), np.array(b, float); L = math.dist(a, b); c = (a + b) / 2; K.add('st_far', slab((c[0], c[1], h / 2 - .3), (L + .8, .9, h + .6), .08, (max(2, int(L / 1.6)), 2, 3), rotm(0, 0, math.atan2(b[1] - a[1], b[0] - a[0])), SANDY * lo.uniform(.86, 1.08), .10, USC, int(lo.integers(97))), 'oldstone', True)
for i in range(9):
    for j in range(17):
        x, y = -61 + i * 3.4, -9 + j * 4.2
        if x > -33: continue
        if lo.random() < .72: low((x, y), (x + 3.4, y), lo.uniform(1.9, 3.2))
        if lo.random() < .72: low((x, y), (x, y + 4.2), lo.uniform(1.9, 3.2))
for i in range(3):
    for j in range(8): x, y = -31.5 + i * 4., -9 + j * 4.6; (x < -20.6 or y < 6) and x < -20 and y < 33 and (low((x, y), (x + 3.4, y), lo.uniform(2.2, 3.4)) if lo.random() < .6 else low((x, y), (x, y + 4.4), lo.uniform(2.2, 3.4)))
for k in range(15): x, y = lo.uniform(-58, -34), lo.uniform(-6, 64); O.spire(x, y, 0, lo.uniform(3.4, 6.5), lo.uniform(.4, .6), k + 600, g='st_far')
for i, (x, y, h) in enumerate(((-39, 47, 4.6), (-44, 30, 5.2), (-36, 14, 4.2), (-24, 29.5, 3.6))): tree(i, x, y, h, 2.0, 30 + i, kind='c_leaves', dens=.7)
wall((-11.6, 26.6), (-19.6, 26.6), .8, 2.9, seed=81); wall((-14.6, 26.6), (-14.6, 33.6), .8, 2.7, seed=82); wall((-7.0, 30.6), (-3.4, 30.6), .8, 3.0, seed=83)
part, _ = block_wall((-2.95, 9), (-2.95, 60), 0, WH + .5, .9, 1.05, 97, .22, (), [(0, 1), (0, -1), (1, -1)], amp=1.1, tint=SANDY * .95); K.add('st_far', part, 'oldstone', True)
for y in np.arange(10, 60, 2.6): O.spire(-2.95 + rr.normal(0, .06), y + rr.normal(0, .3), WH - .5, rr.uniform(1.0, 2.6), rr.uniform(.22, .34), int(y * 13) % 997, g='st_far')

# a barrow for whatever has been cut, and the ladder that the staircase used to be
bo = np.array([-14., 11.2, 0.]); g = K.group('barrow', bo); B_ = lambda x, y, z: bo + [x, y, z]; BC = hexc('#5f7a68') * 1.15
K.add(g, facing(sheet(lambda u, v: B_(-.19 + .38 * u, -.30 + .56 * v, .27 + .03 * v), 3, 3, BC), UP), 'wood')
for s in (-1, 1): K.add(g, plank(B_(s * .235, -.34, .38), B_(s * .235, .30, .42), .24, .025, (s, 0, .35), BC, n=4), 'wood'); K.add(g, plank(B_(s * .10, -.66, .16), B_(s * .24, .66, .46), .045, .04, UP, WOODC * 1.1), 'wood'); K.add(g, plank(B_(s * .20, .18, .02), B_(s * .20, .20, .32), .05, .04, (1, 0, 0), WOODC), 'wood')
for y, h in ((-.33, .22), (.29, .18)): K.add(g, plank(B_(-.235, y, .39), B_(.235, y, .39), h, .025, (0, 1, .3 if y > 0 else -.3), BC * .95), 'wood')
K.add(g, facing(sheet(lambda u, v: B_(-.21 + .42 * u, -.31 + .58 * v, .40 + .10 * math.sin(u * math.pi) * math.sin(v * math.pi)), 6, 6, hexc('#6a4a3a') * .9), UP), 'felt'); [K.card(k_, B_(x, y, .40), .38, h, r_, grp='barrow') for k_, x, y, h, r_ in ()]
for i in range(7): a = TAU * i / 7; q = np.array([rr.uniform(-.14, .14), rr.uniform(-.22, .18)]); K.add(g, tube([B_(q[0], q[1], .42), B_(q[0] * 1.5, q[1] * 1.4, .62), B_(q[0] * 2.0, q[1] * 1.7 - .04, .74 + .05 * math.sin(i))], [.010, .008, .004], 5, MOSS * 1.2), 'felt'); K.add(g, ball(B_(q[0] * 2.0, q[1] * 1.7 - .04, .76 + .05 * math.sin(i)), (.035, .035, .045), [ROSE, hexc('#a86ab0'), BUT][i % 3] * 1.1, 7, 5), 'felt', True)
gw = K.group('barrow_wheel', B_(0, -.62, .15), parent='barrow'); K.add(gw, ring(B_(0, -.62, .15), .125, .024, IRON * 1.3, 'x', 16, 6)[0], 'metal', True); [K.add(gw, plank(B_(0, -.62 + math.cos(a) * -.12, .15 + math.sin(a) * -.12), B_(0, -.62 + math.cos(a) * .12, .15 + math.sin(a) * .12), .03, .03, (1, 0, 0), WOODC), 'wood') for a in (0, math.pi / 2)]
lx = WXc; g = K.group('ladder', (lx, 21.6, 0)); L0, L1 = np.array([lx, 21.55, 0.]), np.array([lx, 23.08, 2.86])
for s in (-1, 1): K.add(g, plank(L0 + [s * .30, 0, 0], L1 + [s * .27, 0, 0], .075, .05, (1, 0, 0), hexc('#a06a42') * 1.1, n=5), 'wood')
for i in range(9): q = L0 + (L1 - L0) * (.09 + i * .1); K.add(g, tube([q + [-.29, 0, 0], q + [.29, 0, 0]], [.021] * 2, 7, WOODC * 1.2), 'wood')
P.hide.add('ladder'); P.hide.add('barrow'); P.extra['ladder'] = [round(lx, 3), -21.55, -23.08, TOP]
def path_(p): x, y = p[..., 0], p[..., 1]; walk = np.where((y > -9) & (np.abs(x) < 1.7), np.abs(x + .3 * np.sin(y * TAU / 12.)) - .62 + .22 * np.sin(y * TAU / 6.), 9.); yard = seg_dist(p, [(-6, 16), (-9, 17), (-16, 17.6), (-16, 21), (-8, 21.6), (-7, 17.4)]) - .7; way = seg_dist(p, [(-21.4, 38)] + [cen(*q) for q in WAY] + [(cen(3, 4)[0], 63)]) - .62; return np.minimum(np.minimum(walk, yard), way)
P.again = [(-2.4, 2.4, 34, 58, -24), (-2.4, 2.4, 34, 50, 24)]; P.path = path_; P.soil = lambda p: np.where((p[..., 0] > -20) & (p[..., 1] < 38.5) | (p[..., 0] < HX - 1), -1., np.where(p[..., 1] > TY - 2.2, -1., 1.))
scatter(130, lambda x, y: HX < x < HX + 21 and HY - .3 < y < TY - 1 and not inside(x, y, .05), ('c_grass', 'c_daisy', 'c_grass', 'c_straw'), (.4, .7), 4, .8); scatter(60, lambda x, y: CX0 < x < CX1 and CY0 < y < CY1 and min(x - CX0, CX1 - x, y - CY0, CY1 - y) < .9, ('c_straw', 'c_grass'), (.4, .8), 6, .8)
finish()
