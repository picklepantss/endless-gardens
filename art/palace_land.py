"""The landing: where the tram gives up. Flagstones, a stair that somebody woke on the twenty-second step of, and arches with the light left on behind them."""
from palace_kit import *
g, f = 'land', 'land_fl'; K.group(f, shadow=False); P.hide.add(f); q = np.random.default_rng(12); X0, X1, Y0, Y1 = -7.2, 7.2, -21.0, -9.2
def flags(g, x0, x1, y0, y1, z, sx, sy, keep=None, seed=0, col=SAND, t=.14, mat='slabs', tilt=.012, uv=.42):
    """flagstones, each laid by somebody who had looked at the last one"""
    r = np.random.default_rng(seed); ny = int(round((y1 - y0) / sy)); sy = (y1 - y0) / ny
    for j in range(ny):
        x = x0 - r.uniform(0, sx * .6)
        while x < x1:
            w = sx * r.uniform(.75, 1.3); a, b = max(x, x0), min(x + w, x1); x += w
            if b - a < .16: continue
            c = np.array([(a + b) / 2, y0 + (j + .5) * sy, z - t / 2 + r.normal(0, .004)]); e = 1. if keep is None else keep(c[0], c[1])
            if e < r.random(): continue
            K.add(g, unseen(block(c, (b - a - .014, sy - .014, t), rotm(r.normal(0, tilt), r.normal(0, tilt), 0), np.asarray(col) * r.uniform(.84, 1.12) * [1, r.uniform(.97, 1.02), r.uniform(.94, 1.04)], .018, .006, uv, int(r.integers(99))), (0, 0, -1)), mat)
edge = lambda x, y: min(x - X0, X1 - x, y - Y0 + .0) + .35 * math.sin(x * 2.1 + y) + .3 * math.sin(y * 1.7)
flags(f, X0, X1, Y0, Y1, LZ, 1.0, .74, lambda x, y: 1. if edge(x, y) > .42 else .35 if edge(x, y) > .1 else 0., 4)
# what it all stands on: a bite taken out of somewhere bigger
rim = lambda a: np.array([max(-7.0, min(7.0, 11 * math.cos(a))), -14.9 + max(-6.0, min(6.6, 11 * math.sin(a)))]); K.add(g, flip(sheet(lambda u, v: (lambda p: np.array([p[0] * (1 - v ** 1.5 * .8) + .5 * math.sin(u * 40 + v * 5) * v, -14.6 + (p[1] + 14.6) * (1 - v ** 1.5 * .8), LZ - .10 - v * 7.5 + .5 * math.sin(u * 31) * v]))(rim(u * TAU)), 64, 7, lambda u, v: SAND * (.8 - .3 * v) * (1 + .2 * math.sin(u * 60 + v * 9)), (14, 3), closed=True)), 'stone', True)
for i in range(26): a = q.uniform(0, TAU); p = rim(a); K.add(g, block((p[0] * .97, -14.9 + (p[1] + 14.9) * .97, LZ - q.uniform(.3, 1.4)), q.uniform(.5, 1.2, 3), rotm(*q.normal(0, .3, 3)), SAND * q.uniform(.7, 1.0), .06, .06, .5, i), 'slabs')
# three steps up to the door
for i in range(3): [K.add(g, block((x, Y1 + .17 + i * .34, LZ + (i + 1) * .18 - .10), (1.02 + (i == 1) * .06, .38, .20), None, SAND * q.uniform(.95, 1.12), .025, .008, .45, i * 5 + k), 'slabs') for k, x in enumerate(np.arange(-1.56, 1.6, 1.04))]; K.box(0, Y1 + .17 + i * .34, 2.05, .19, 0, -2, LZ + (i + 1) * .18, 'stone', stair=1)
K.box(0, -8.05, 2.05, .30, 0, -2, 0, 'stone')
for s in (-1, 1):
    K.add(g, block((s * 2.28, Y1 + .52, LZ + .38), (.44, 1.2, .78), None, SAND * 1.02, .04, .01, .5, 3), 'slabs'); K.box(s * 2.28, Y1 + .52, .22, .6, 0, -2, LZ + .78, 'stone', climb=1); spiral(g, (s * 2.28, Y1 - .09, LZ + .40), (1, 0, 0), UP, .15, 2.2, .024, SAND * 1.2, n=26, hand=s)
    K.add(g, lathe((s * 2.28, Y1 + .20, LZ + .78), [(.15, 0), (.13, .04), (.05, .08), (.035, .7), (.05, .74), (.10, .80), (.02, .81)], BRASS, 10), 'metal', True); [candle(g, (s * 2.28 + math.cos(a) * .06, Y1 + .20 + math.sin(a) * .06, LZ + 1.59), .17 + .05 * k, .02, 'land_gl', s=1.7) for k, a in enumerate((.3, 2.4, 4.4))]; light(s * 2.28, Y1 + .05, LZ + 1.98, 95, (1, .70, .40), .12)
# ---- the end of the line
Yr = -18.7; [K.add(g, tube([(-15.5, Yr + s * .72, LZ + .035), (.35, Yr + s * .72, LZ + .035)], [(.032, .036)] * 2, 4, IRON * 1.6), 'metal') for s in (-1, 1)]
for x in np.arange(-15.2, .3, .78): K.add(g, block((x, Yr, LZ - .03), (.22, 2.1, .10), rotm(0, 0, q.normal(0, .02)), WDD * q.uniform(.8, 1.1), .015, .004, .8, int(x * 7) % 50), 'wood')
for x in (-9.2, -12.2, -15.0): [K.add(g, plank((x + s * .4, Yr + t * .9, LZ - .1), (x + s * .8, Yr + t * 1.3, LZ - 5.), .24, .24, (0, 1, 0), WDD * .9, n=3), 'wood') for s in (-1, 1) for t in (-1, 1)]; K.add(g, plank((x, Yr - 1.2, LZ - .22), (x, Yr + 1.2, LZ - .22), .28, .26, UP, WDD), 'wood')
for y in (-.72, .72): K.add(g, plank((-15.4, Yr + y, LZ - .16), (-7., Yr + y, LZ - .16), .24, .26, UP, WDD, n=8), 'wood'); K.add(g, plank((.55, Yr + y, LZ), (.55, Yr + y, LZ + .95), .20, .20, (0, 1, 0), WD), 'wood'); K.add(g, plank((1.15, Yr + y, LZ), (.60, Yr + y, LZ + .72), .15, .15, (0, 1, 0), WD * .9), 'wood'); K.add(g, lathe((.34, Yr + y, LZ + .70), [(.05, -.12), (.05, .02), (.17, .03), (.18, .06), (.0, .08)], IRON * 1.4, 12, rot=rotm(0, -math.pi / 2, 0)), 'metal', True)
K.add(g, plank((.55, Yr - 1.05, LZ + .70), (.55, Yr + 1.05, LZ + .70), .30, .12, (1, 0, 0), hexc('#a8402f') * 1.2, n=3), 'wood'); K.box(.7, Yr, .32, 1.1, 0, -1, LZ + .95, 'wood', id='buffer'); K.box(-3.4, Yr, 3.8, .98, 0, -1, 1.4, 'wood', id='tramway', nocam=1)
sx, sy = 2.7, -17.35; K.add(g, lathe((sx, sy, LZ), [(.13, 0), (.12, .05), (.05, .09), (.04, .5), (.055, .56), (.034, .62), (.030, 2.5), (.05, 2.54), (.02, 2.62)], hexc('#3f6a68'), 10), 'metal', True); K.add(g, tube([(sx, sy, LZ + 2.55), (sx - .15, sy, LZ + 2.86), (sx - .44, sy, LZ + 2.90), (sx - .56, sy, LZ + 2.66)], [.024, .022, .018, .014], 7, hexc('#3f6a68')), 'metal', True); K.cyl(sx, sy, .12, -1, 2.2, 'metal', id='stop')
lx = (sx - .56, sy, LZ + 2.40); K.add(g, lathe(lx, [(.20, .10), (.13, .18), (.03, .24), (.012, .27)], hexc('#3f6a68'), 8), 'metal'); K.group('land_gl', light='none'); K.add('land_gl', ball(lx, (.085, .085, .11), BUT * 2.2, 10, 7), 'lamp', True); light(lx[0], lx[1], lx[2] - .05, 190, (1, .72, .42), .10); sign(g, 'stop', (sx, sy - .05, LZ + 1.78), .66, .38, (1, 0, 0), UP, WDD)
set_(g, 'suitcase', 3.5, -17.1, LZ, 24, 1.1, 5, 'plum'); set_(g, 'suitcase', 3.62, -17.1, LZ + .32, 60, .85, 8, 'mustard'); K.cyl(3.5, -17.1, .36, -1, LZ + .6, 'wood', id='luggage')
# ---- west: the great stair. it was going very well
SX0, SX1, SY, RI, RU, NS = -7.35, -4.75, -15.9, .18, .325, 24; sc = (SX0 + SX1) / 2; ztop = lambda s: LZ + RI * min(NS, max(0, s / RU + .2)) - .03; pos, L_ = flatmap((SX1, SY), (SX1, SY + NS * RU)); hs = [Arch(2.05, .50, LZ, LZ + .30), Arch(3.75, .62, LZ, LZ + .92), Arch(5.85, .82, LZ, LZ + 1.55)]
arcwall(g, pos, L_, LZ, 5, hs, zt=ztop, thick=.5, off=0., cell=.6, seed=2)
for i, h in enumerate(hs): stones(g, pos, h, 9, .20, .10, .04, SAND * 1.08, seed=i, jambs=.40); y = SY + h['s']; glowpane((SX1 - .62, y, LZ), (0, 1, 0), h['w'] * 2.6, h['zc'] + h['w'] - LZ + .25, PALE, .62, 'land_gl', arch=False); light(SX1 - .30, y, LZ + h['zc'] * .5 + .5, 22 + 14 * i, (.94, .86, 1), .2)
for i in range(NS):
    z = LZ + (i + 1) * RI; y = SY + (i + .5) * RU; lost = i > NS - 4; K.add(g, block((sc + (q.normal(0, .05) if lost else 0), y, z - .11), (SX1 - SX0 + .10 - (q.uniform(.2, .9) if lost else 0), RU + .05, .22), rotm(0, q.normal(0, .02) if lost else 0, 0), SAND * q.uniform(.94, 1.12), .025, .008, .45, i), 'slabs'); K.box(sc, y, 1.3, RU / 2 + .02, 0, -2, z, 'stone', stair=1, id='greatstair')
for s, x in ((1, SX1), (-1, SX0)):
    for k in range(6): a, b = k * 4, k * 4 + 4; K.box(x + s * .06, SY + (a + b) / 2 * RU, .10, 2 * RU + .02, 0, LZ + a * RI, LZ + b * RI + 1.0, 'stone', nocam=1, id='bannister')
    for i in range(0, NS - 3, 2): p = np.array([x - s * .10, SY + (i + .5) * RU, LZ + (i + 1) * RI]); K.add(g, lathe(p, [(.05, 0), (.045, .04), (.07, .16), (.04, .34), (.028, .46), (.05, .56), (.05, .60)], SAND * 1.08, 7), 'stone', True)
    K.add(g, plank((x - s * .10, SY + .1, LZ + .84), (x - s * .10, SY + (NS - 3) * RU, LZ + (NS - 3) * RI + .84), .22, .14, UP, SAND * 1.05, n=9, uv=(.5, .5)), 'slabs'); K.add(g, block((x - s * .10, SY - .06, LZ + .54), (.34, .34, 1.10), None, SAND, .03, .008, .5, 5), 'slabs'); K.add(g, ball((x - s * .10, SY - .06, LZ + 1.24), .17, SAND * 1.1, 12, 8), 'stone', True); K.cyl(x - s * .1, SY - .06, .22, -2, LZ + 1.4, 'stone')
K.box(sc, SY + NS * RU + .1, 1.4, .12, 0, LZ, LZ + NS * RI + 1.1, 'stone', nocam=1, id='stairend'); TOP = np.array([sc, SY + NS * RU, LZ + NS * RI]); P.extra['stairtop'] = g2t(TOP)
for i in range(9): y = TOP[1] + (i + .5) * RU; z = TOP[2] + (i + 1) * RI; tack('land_tk', [(SX0 + .05, y - RU / 2, z), (SX1 - .05, y - RU / 2, z), (SX1 - .05, y + RU / 2, z), (SX1 - .05, y + RU / 2, z + RI)], seed=i); i % 2 == 0 and i > 1 and K.add('drift', block((sc + q.normal(0, .5), y + q.uniform(.2, .8), z + q.uniform(-.3, .7)), (q.uniform(.9, 1.6), .34, .22), rotm(*q.normal(0, .3, 3)), SAND * 1.0, .03, .01, .5, i), 'slabs')
set_(g, 'chair', sc - .55, TOP[1] - .28, TOP[2] - RI, 20, 1., 3, 'teal')
# ---- east: three arches and what is behind them, which is light
pos, L_ = flatmap((6.9, -9.4), (6.9, -18.2)); hs = [Arch(1.5, .85, LZ, 1.65), Arch(4.2, .85, LZ, 1.65), Arch(6.9, .85, LZ, 1.65)]; zt = lambda s: 4.1 + .5 * math.sin(s * 1.3) + .35 * math.sin(s * 3.1 + 1) - max(0, s - 6.6) * 1.1; arcwall(g, pos, L_, LZ, 4.6, hs, zt=zt, thick=.7, seed=5, cell=.65)
for i, h in enumerate(hs): stones(g, pos, h, 11, .30, .16, .36, SAND * 1.06, seed=i * 3); glowpane((8.4, -9.4 - h['s'], LZ - 1.4), (0, -1, 0), 2.6, 5.2, PALE, .62, 'land_gl', arch=False); light(7.75, -9.4 - h['s'], 1.2, 55, (.95, .87, 1), .3)
for i, s in enumerate(np.arange(.3, 8.6, .62)): K.add(g, block((*pos(s, 0, 0)[:2], zt(s) + .10), (q.uniform(.45, .62), .62, .26), rotm(q.normal(0, .05), q.normal(0, .05), math.pi / 2 + q.normal(0, .06)), SAND * q.uniform(.9, 1.15), .03, .02, .5, i), 'slabs')
for i in range(11): K.add(g, block((7.55, -15.2 + i * .30, LZ + .0 + i * .26), (.9, .34, .28), None, SAND * .9, .02, .005, .5, i), 'slabs'); K.add(g, block((7.7, -12.6 + i * .30, 2.6 - i * .26), (.8, .34, .28), None, SAND * .85, .02, .005, .5, i + 30), 'slabs')
spiral(g, pos(2.85, 2.55, .36), (0, -1, 0), UP, .42, 2.6, .055, SAND * 1.12, a0=1.2); spiral(g, pos(5.55, 2.55, .36), (0, -1, 0), UP, .42, 2.6, .055, SAND * 1.12, a0=1.9, hand=-1); K.box(7.15, -13.8, .45, 4.5, 0, -2, 4, 'stone', id='arches')
# ---- a balustrade round the rest, most of it
balus(g, (1.7, -20.5), (6.7, -20.5), gap=((1.2, 2.3),)); balus(g, (6.8, -20.3), (6.8, -18.6)); balus(g, (-6.9, -17.2), (-6.9, -16.3)); K.box(-3, -20.7, 4.5, .12, 0, -3, LZ + 1.2, 'stone', nocam=1); K.box(-7.1, -18.7, .12, 2.4, 0, -3, LZ + 1.2, 'stone', nocam=1); K.box(-3.9, -9.2, 1.7, .12, 0, -3, LZ + 1.2, 'stone', nocam=1); K.box(4.6, -9.1, 2.2, .12, 0, -3, LZ + 1.2, 'stone', nocam=1); K.box(1.4, -20.6, .5, .12, 0, -3, LZ + 1.2, 'stone', nocam=1)
branch('land', (6.6, -9.7, LZ), (-.25, -.1, 1), 1.6, .07, 5, 4, tips='land_gl'); branch('land', (-4.0, -9.6, LZ), (.15, -.1, 1), 1.3, .06, 9, 4, tips='land_gl'); [K.cyl(x, y, .16, -2, 1.6, 'wood', id='branch') for x, y in ((6.6, -9.7), (-4.0, -9.6))]
at('tram', 1.0, -16.4, 0, LZ); at('start', 1.0, -16.4, 0, LZ); at('land', 0, -11.6, 0, LZ)
