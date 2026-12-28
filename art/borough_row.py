"""Lantern Row, back in the gap. It is only fetched once it has been given its way home: the same six houses as at sea, on their own street again, with the arch at one end of it
and, at the other, a tunnel that has the sea in it. Plan as in borough.py: x east, y north."""
from place import *
import row, oldstone
GX, GY, AX = (-9.8, 5.4), (10.25, 42.2), 1.0; Y0 = 24.25; DIP, MOUTH = 37.2, 41.55
def sm(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def lane(y): return 2.4 * sm(12.5, 41., y)
dip = lambda y: -1.55 * sm(DIP, MOUTH + .4, y)              # where the rails go down to the sea
P.name = 'borough_row'; P.x, P.y = (-10.5, 6.2), (9.5, 43.); P.gh = lambda x, y: np.full(np.broadcast(np.asarray(x), np.asarray(y)).shape, -7.); P.st = 1.
P.tosun = sunfrom(-38, 13); P.sun = ((1, .60, .34), 5.6, .035); P.fill = ((.45, .55, -.75), (.86, .66, .82), .50, 1.6); P.env = 'w_borough'; P.envk = 2.1; P.least = (.170, .128, .124); P.leaf = (.17, .13, .11); P.res = 256; P.gs = 8; P.own = ['signs']; P.lampk = 30; P.path = None
G_, KO, MI, RE = 'goudy-bookletter-1911', 'kotta-one', 'milonga', 'reenie-beanie'
signs.atlas('borough_row', row.SIGNS + [('lr_sea', 360, 120, '#2f5f5c', '#f0dfb8', [('THE SEA', G_, 50), ('mind your feet', RE, 40)]), ('lr_tram', 250, 96, '#ecd9b0', '#a8516c', ('TRAM', RE, 78), dict(border=False, wear=.4)), ('lr_new', 34, 49, '#d9c39c', '#6a2f5a', [], dict(draw=signs.grown))], .9)
rr = np.random.default_rng(41)
R = row.row((-3.9, Y0), 90, supper=2.55, stop=True, bow=.55)
# at sea every house leans by itself. here they have stopped, so they can be one thing. the lamps stay separate: they come on one at a time
K.group('st_row'); K.group('stop_lamp', light='none'); P.dark.add('stop_lamp'); K.g['stop_lamp']['parts'] += K.g['g_lamp2']['parts']; K.g['g_lamp2']['parts'] = []
for i in range(6):
    n = f'row_{i}'; K.g['st_row']['parts'] += K.g[n]['parts']; del K.g[n]
    for q in K.g.values(): q['parent'] = None if q['parent'] == n else q['parent']
K.cards[:] = [(*q[:-1], 'cards') if str(q[-1]).startswith('c_row_') and str(q[-1])[6:].isdigit() else q for q in K.cards]
# ==================================================================== the street: cobbles, a worn way down the middle of them, and flags along the fronts
def cob(x, y):
    c = np.array([.98, .82, .68]) * (.90 + .13 * n3(np.array([x * .9, y * .9, 3.]), 1., 5)); e = min(abs(x - AX) / 1.1, 1); return c * (.80 + .20 * e)
ny = 66; xs, ys = np.unique(np.round(np.concatenate([np.linspace(GX[0], GX[1], 33), AX + np.array([-1.95, -1.55, 1.55, 1.95])]), 4)), np.linspace(9.92, 43.2, ny + 1); nx = len(xs) - 1; ramp = lambda x: 1 - sm(1.55, 1.95, abs(x - AX))
V_, F_, U_, C_ = [], [], [], []
for j, y in enumerate(ys):
    for i, x in enumerate(xs): z = float(dip(y) * ramp(x)); V_.append((x, y, z - .004)); U_.append((x * .42, y * .42)); C_.append(cob(x, y))
for j in range(ny):
    for i in range(nx): a = j * (nx + 1) + i; F_.append((a, a + 1, a + nx + 2, a + nx + 1))
K.group('st_road'); K.add('st_road', facing((np.array(V_), F_, [[U_[i] for i in f] for f in F_], np.array(C_)), UP), 'cobble')
for i in range(26):                                         # flags along the fronts, and a kerb that has been sat on
    y = 12.3 + i * .92
    for k in range(2): w = .62; x = -3.66 + k * .66 + .55 * (1 - ((y - Y0) / 12) ** 2) * -0.6; K.add('st_kerb', slab((x + rr.normal(0, .015), y + .3 * (k % 2), .012), (w, .88, .07), .02, (2, 2, 1), rotm(rr.normal(0, .012), rr.normal(0, .012), rr.normal(0, .02)), hexc('#c9a98a') if rr.random() < .5 else hexc('#bb9a80'), .05, .5, i * 3 + k), 'oldstone')
def rail(x):
    for a, b in zip(np.arange(9.95, 48.5, .8), np.arange(10.75, 49.3, .8)):
        za, zb = float(dip(a)), float(dip(b)); K.add('st_rails', plank((x, a, za + .014), (x, b, zb + .014), .065, .05, UP, SILVER * .92, n=2), 'metal'); K.add('st_rails', plank((x * .92 + AX * .08, a, za + .004), (x * .92 + AX * .08, b, zb + .004), .05, .03, UP, hexc('#4a3a30'), n=2), 'metal')
for s in (-.47, .47): rail(AX + s)
# ==================================================================== what holds the lanes up on either side
def bank(a, b, top, seed, g='st_bank', z0=lambda y: 0.):
    o, e = np.array([*a, 0.]), np.array([*b, 0.]); d = e - o; L = np.linalg.norm(d); d /= L; n = np.array([-d[1], d[0], 0.]); nu, nv = max(3, int(L / .62)), 5
    def f(u, v): p = o + d * L * u; t, z = top(p[1]) + .02, z0(p[1]) - .1; zz = z + (t - z) * v; w = .16 * (1 - v) + .07 * n3(np.array([u * L * 1.1, zz * 1.4, seed]), 1., seed); return p + n * w + UP * zz
    K.add(g, facing(sheet_uv(f, nu, nv, lambda u, v: hexc('#b5937a') * (.70 + .34 * v) * (1 + .10 * math.sin(u * L * 1.7 + seed)), lambda u, v: (u * L * .36, (top((o + d * L * u)[1]) - z0(0)) * v * .36)), n), 'oldstone')
bank((GX[1] - .06, 12.4), (GX[1] - .06, 27.), lane, 3); bank((GX[1] - .06, 27.), (GX[1] - .06, MOUTH + .1), lane, 4); bank((GX[0] + .06, 27.), (GX[0] + .06, 12.4), lane, 5); bank((GX[0] + .06, MOUTH + .1), (GX[0] + .06, 27.), lane, 6)
for x in (GX[0] + .06, GX[1] - .06): K.box(x, 27., .16, 16.5, 0, -3, .2, 'stone', id='bank')
# the end of the street. the arch is just wide enough, and she has to duck
tw, th = 1.52, 3.42; zb = -1.55; TP = 2.42; g = 'st_end'; nx_ = 40; X_ = np.linspace(GX[0], GX[1], nx_ + 1); ah = lambda x: zb + th - tw * .72 + math.sqrt(max(0, 1 - ((x - AX) / tw) ** 2)) * tw * .72 if abs(x - AX) < tw else -9.
for i in range(nx_):
    x0, x1 = X_[i], X_[i + 1]; lo0, lo1 = max(ah(x0), -.12 if abs(x0 - AX) >= tw else -9), max(ah(x1), -.12 if abs(x1 - AX) >= tw else -9)
    if abs(x0 - AX) < tw + .5: lo0 = ah(x0) if abs(x0 - AX) < tw else zb - .1
    if abs(x1 - AX) < tw + .5: lo1 = ah(x1) if abs(x1 - AX) < tw else zb - .1
    pt = lambda x, z: np.array([x, MOUTH - .05 * n3(np.array([x, z, 2.]), 1., 8), z])
    for k in range(4): a0, a1 = lo0 + (TP - lo0) * k / 4, lo0 + (TP - lo0) * (k + 1) / 4; b0, b1 = lo1 + (TP - lo1) * k / 4, lo1 + (TP - lo1) * (k + 1) / 4; K.add(g, facing(quad([pt(x0, a0), pt(x1, b0), pt(x1, b1), pt(x0, a1)], hexc('#b5937a') * (.72 + .09 * k), ((x0 * .36, a0 * .36), (x1 * .36, b0 * .36), (x1 * .36, b1 * .36), (x0 * .36, a1 * .36))), [0, -1, 0]), 'oldstone')
for i in range(17):                                         # its stones
    a = math.pi * i / 16; c = np.array([AX - math.cos(a) * (tw + .14), MOUTH - .12, zb + th - tw * .72 + math.sin(a) * (tw * .72 + .14)]); K.add(g, slab(c, (.40, .34, .34), .04, (2, 2, 2), rotm(0, -a + math.pi / 2 + (0 if i % 2 else .06), 0), hexc('#c9a98a') * rr.uniform(.85, 1.08), .03, .4, i), 'oldstone', True)
for s in (-1, 1):
    for k in range(4): K.add(g, slab((AX + s * (tw + .14), MOUTH - .12, zb + .22 + k * .42), (.38 + .08 * (k % 2), .36, .40), .04, (2, 2, 2), rotm(0, 0, rr.normal(0, .03)), hexc('#c9a98a') * rr.uniform(.80, 1.02), .03, .4, k + 30 * s), 'oldstone', True)
# inside it: dark, and then not
K.group('sea_end', light='none'); P.dark.add('sea_end'); D = lambda a, x, z, y: np.array([AX + x, y, z])
sec = [(-tw, zb - .14), (-tw, zb + 1.1), (-tw, zb + th - tw * .72), (-tw * .72, zb + th - .30), (-tw * .3, zb + th - .02), (tw * .3, zb + th - .02), (tw * .72, zb + th - .30), (tw, zb + th - tw * .72), (tw, zb + 1.1), (tw, zb - .14)]
run = np.concatenate([[0], np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(sec[:-1], sec[1:])])]); NJ = 13; glow_ = lambda q: np.array([.78, .50, .40]) * (1.0 - .70 * math.sin(math.pi * min(1, (q + .6) / 7.5))) * (1 + 1.5 * sm(4.3, 6.2, q))          # stone, with the sea's morning coming in at the far end of it
def side(j, i): x, z = sec[i]; y = MOUTH + j * 13.2 / NJ; w = .10 * n3(np.array([y * .9, run[i] * .9, 4.]), 1., 6) if 0 < i < len(sec) - 1 and 0 < j else 0; return np.array([AX + x * (1 - w * .5), y, z - (w if 2 < i < 7 else 0) * .8])
for j in range(NJ):
    q0, q1 = j * 6 / NJ, (j + 1) * 6 / NJ
    for i in range(len(sec) - 1):
        k_ = lambda q, m: glow_(q) * (.84 + .16 * min(1, max(0, (sec[m][1] - zb) / 1.6))); pts = [side(j, i), side(j, i + 1), side(j + 1, i + 1), side(j + 1, i)]; mid_ = (np.array(sec[i]) + sec[i + 1]) / 2
        K.add('sea_end', facing((np.array(pts), [(0, 1, 2, 3)], [[(run[m] * .36, n * 13.2 / NJ * .36) for m, n in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]], np.array([k_(q0, i), k_(q0, i + 1), k_(q1, i + 1), k_(q1, i)])), [-mid_[0], 0, zb + 1.4 - mid_[1]]), 'oldstone')
    y0, y1 = MOUTH + j * 13.2 / NJ, MOUTH + (j + 1) * 13.2 / NJ; K.add('sea_end', facing((np.array([[AX - tw, y0, zb - .02], [AX + tw, y0, zb - .02], [AX + tw, y1, zb - .02], [AX - tw, y1, zb - .02]]), [(0, 1, 2, 3)], [[((AX + s * tw) * .42, y * .42) for s, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))]], np.array([glow_(q0) * .8, glow_(q0) * .8, glow_(q1) * .9, glow_(q1) * .9])), UP), 'cobble')
def far_sea(u, v):                                          # the pale hour, as wide as a door
    x = u * 2 - 1; hz = .40; sky = mix(np.array([1.22, .74, .50]), np.array([.62, .46, .62]), min(1, max(0, (v - hz) / .6))) if v > hz else mix(np.array([.90, .58, .50]), np.array([.24, .24, .36]), min(1, (hz - v) / hz)); return sky * 1.05 + np.array([1.2, .80, .40]) * (math.exp(-(x / .30) ** 2 * 3) * (math.exp(-((v - hz) / .10) ** 2) + (.55 if v < hz else 0) * (.6 + .4 * math.sin(v * 90))))
ye = MOUTH + 13.2; K.add('sea_end', facing(sheet(lambda u, v: np.array([AX + (u * 2 - 1) * (tw + .1), ye, zb - .05 + v * (th + .1)]), 13, 25, far_sea), [0, -1, 0]), 'lamp')
K.box(AX, MOUTH + .9, tw, .1, 0, -3, 3, 'stone', id='sea_end'); K.box((GX[0] + AX - tw) / 2 - .1, MOUTH + .2, (AX - tw - GX[0]) / 2, .25, 0, -3, 3.4, 'stone', id='end'); K.box((GX[1] + AX + tw) / 2 + .1, MOUTH + .2, (GX[1] - AX - tw) / 2, .25, 0, -3, 3.4, 'stone', id='end')
sign(g, 'lr_sea', (AX + 2.55, MOUTH - .10, 1.30), .98, .33, (1, 0, 0), UP)
for s in (-1, 1):                                           # low walls either side of where it goes down
    for j in range(8): y = DIP + .1 + j * .56; x = AX + s * 1.86; K.add('st_end', slab((x + rr.normal(0, .02), y, .17), (.34, .58, .40), .05, (2, 2, 2), rotm(0, rr.normal(0, .03), rr.normal(0, .03)), hexc('#c9a98a') * rr.uniform(.82, 1.05), .03, .4, j + 9 * s), 'oldstone', True)
    K.box(AX + s * 1.86, (DIP + MOUTH) / 2, .20, (MOUTH - DIP) / 2, 0, -3, .38, 'stone', id='dipwall')
# ==================================================================== a street's worth of ground to stand on
K.box((GX[0] + AX - 1.8) / 2, 26., (AX - 1.8 - GX[0]) / 2 + .1, 16.2, 0, -1., 0., 'stone', id='road'); K.box((GX[1] + AX + 1.8) / 2, 26., (GX[1] - AX - 1.8) / 2 + .1, 16.2, 0, -1., 0., 'stone', id='road'); K.box(AX, (9.8 + DIP) / 2, 1.9, (DIP - 9.8) / 2, 0, -1., 0., 'stone', id='road')
for j in range(14): y0 = DIP + j * .36; K.box(AX, y0 + .18, 1.9, .19, 0, -4, float(dip(y0 + .18)), 'stone', id='road')
# ==================================================================== Gran's end: a bench, a tree that leans on the wall, and somewhere to put a boot
tree('g', -7.9, 40.0, 3.6, 1.7, 5, (.5, -.3)); K.cyl(-7.9, 40.0, .24, -.5, 2.4, 'wood', id='tree'); g = 'st_gran'
for i, x in enumerate((-4.6, -3.4)): set_(g, 'plant', x, 40.6, 0, 0, 1.6, i + 4, None)
set_(g, 'chair', -4.55, 38.9, 0, 200, 1., 3, None, None, (.26, .46, 1)); set_(g, 'watering' if 'watering' in W else 'bucket' if 'bucket' in W else 'barrel', -9.0, 37.3, 0, 40, .8, 5, None, None, (.28, .7))
for i, (x, y, k, s) in enumerate(((3.9, 35.2, 'crate', 1.), (4.5, 34.5, 'trunk', 1.), (4.3, 36.2, 'suitcase', 1.1), (4.55, 21.6, 'barrel', 1.), (4.7, 22.6, 'crate', .9), (4.6, 30.0, 'plant', 2.0), (4.75, 27.3, 'plant', 1.7))): set_(g, k, x, y, 0, rr.uniform(0, 360), s, i + 11, None, None, (.32, .6))
lantern(GX[1] - .52, 20.0, 1.9, (GX[1] - .08, 20.0, 2.35), 1., 26); lantern(GX[1] - .52, 31.0, 1.9, (GX[1] - .08, 31.0, 2.35), 1., 26); lantern(AX - 2.3, MOUTH - .55, 1.55, (AX - 2.3, MOUTH - .06, 2.05), 1., 30)
lantern(AX, 9.28, 4.42, (AX, 9.74, 4.92), 1.25, 34); K.group('arch_lamp', light='none'); P.dark.add('arch_lamp'); K.g['arch_lamp']['parts'].append(K.g['g_lamp2']['parts'].pop())          # the eighth
# (R.gran is in the house's own frame, and measures from the middle of the wall, which is .3 thick)
# her rose has gone on without her. it has gone over the door, and nobody liked to stop it. and the first of the sun comes over the end wall, on to the doorframe
q_ = np.random.default_rng(77); on = lambda s, z, o: np.asarray(R.house[5]['fx'](np.asarray(R.gran(s, z, o + .15), float))); print('gran door at', on(2.06, 1., 0).round(2)); wd = on(2., 1., 0) - on(1., 1., 0); wa = math.atan2(wd[1], wd[0])
def rose(pts, r0, n, lo=.7):
    pts = np.array(pts, float); s = np.linspace(0, len(pts) - 1, 26); k = np.minimum(s.astype(int), len(pts) - 2); f = (s - k)[:, None]; f = f * f * (3 - 2 * f) * .5 + f * .5; Q = pts[k] * (1 - f) + pts[k + 1] * f
    K.add('st_gran', tube([on(x + .03 * math.sin(i * 1.1), z, .06 + .025 * math.sin(i * 1.7)) for i, (x, z) in enumerate(Q)], np.linspace(r0, r0 * .4, 26), 5, oldstone.ROOTC * 1.1, (3, 1.2)), 'bark', True)
    for _ in range(n):
        x, z = Q[q_.integers(3, 26)] + q_.normal(0, .15, 2); w = q_.uniform(.50, .82)
        if z < lo or x < .12 or (1.18 < x < 2.95 and z < 2.42) or (abs(x - 2.06) < .42 and z < 2.95): continue
        K.card('c_bloom', on(x, z - w * .5, q_.uniform(.07, .17)), w, w * q_.uniform(.9, 1.15), wa + q_.normal(0, .16), tint=np.array([1.12, 1.0, .96]) * q_.uniform(.95, 1.2), sway=.10)
rose([(.62, -.05), (.48, .8), (.72, 1.6), (.86, 2.35), (1.3, 2.85), (2.06, 3.22), (3.0, 3.12), (3.7, 2.75)], .055, 44); rose([(.55, .4), (.26, 1.2), (.24, 2.0), (.38, 2.9), (.8, 3.6)], .036, 26); rose([(.76, 2.0), (.52, 2.7), (1.05, 3.45), (1.9, 3.95)], .030, 24); rose([(3.0, 3.12), (3.35, 2.4), (3.25, 1.6), (3.6, 1.0)], .024, 18)
light(-11.6, 44.6, 5.2, 3000, (1, .62, .30), .30)
# a line of flags that somebody has kept, folded, for seven years
def bunting(a, b, sag, n, seed):
    a, b = np.array(a, float), np.array(b, float); q = np.random.default_rng(seed); Q = lambda t: a + (b - a) * t - UP * sag * 4 * t * (1 - t); K.add('st_flags', tube([Q(t) for t in np.linspace(0, 1, 15)], [.008] * 15, 4, hexc('#d9c39c')), 'canvas'); d = unit(b - a)
    for i in range(n):
        t = (i + .5) / n; p = Q(t); c = [hexc(h) for h in ('#c9705a', '#8fb0a0', '#e0b85c', '#a87a98', '#ecd9b0')][i % 5] * 1.1; o = np.array([-d[1], d[0], 0]) * q.normal(0, .06); v = np.array([p - d * .13, p + d * .13, p - UP * q.uniform(.26, .32) + o]); K.add('st_flags', (np.concatenate([v, v]), np.array([(0, 1, 2), (5, 4, 3)]), np.array([[(0, 0), (.3, 0), (.15, .3)]] * 2, float), np.tile(c, (6, 1))), 'canvas')
K.group('st_flags')
for i, (y, d) in enumerate(((15., .8), (20.5, -1.), (26., .6), (31.5, -.8))):            # high enough for a tram, if it ducks
    h = max(float(lane(y)) + 2.6, 4.75); bunting((-3.3, y + rr.uniform(-.6, .6), 5.0 + rr.uniform(-.1, .2)), (GX[1] + .30, y + d, h), .42, 15, i); K.add('st_flags', tube([(GX[1] + .30, y + d, float(lane(y)) - .1), (GX[1] + .33, y + d, h * .6), (GX[1] + .30, y + d, h + .12)], [.035, .03, .02], 6, hexc('#8a6a4a')), 'wood', True)
# the town, standing in its own light, so that the Row knows what it is in the shade of
K.group('ghost'); [K.add('ghost', slab(c, s, .01, (2, 2, 2), None, hexc('#8a6a58')), 'plaster') for c, s in (((-16.2, 28.5, 5.4), (6, 37, 11)), ((12.2, 28.5, 5.4), (6, 37, 11)), ((-2, 49.5, 8), (40, 5, 14)), ((-8.4, 10.1, 1.2), (12, .4, 3.4)), ((6.4, 10.1, 1.2), (6, .4, 3.4)), ((1, 10.1, 3.7), (4, .4, 1.1)))]
P.props = ['ghost', 'ground']; P.lamps = [q for q in P.lamps]
at('row', AX, 18., 0, 0.); at('row_mid', AX, 27., 0, 0.); at('sea_end', AX, 36.6, 0, 0.); at('gran_out', -4.9, 38.6, 270, 0.)
MD = (GX[1] + .35, 21.2); sign('st_props', 'lr_tram', (MD[0] + .055, MD[1] - .03, float(lane(MD[1])) + 1.18), .62, .24, unit((0, 1, .06)), unit((0, -.06, 1)))          # the other half of a notice
P.extra = dict(table=[round(float(v), 3) for v in R.table], seats=[[g2t(p), float(y)] for p, y in R.seats], stopat=g2t(R.W(R.stop.s, R.stop.t)), tunnel=[AX, MOUTH, zb])
log('built'); finish()
