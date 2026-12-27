"""The ballroom: milk and pearls. Somebody was about to be sung to here, and then it was twenty past seven."""
from palace_kit import *
g, tk, gl = 'ball', 'ball_tk', 'ball_gl'; q = np.random.default_rng(31); X0, X1, Y, HW = -25.0, -8.8, 5.0, 6.2; MK, MK2, GT = hexc('#cfdad8') * 1.12, hexc('#a9c4c2') * 1.1, GOLD * 1.7; K.group('ball_fl', shadow=False); P.hide.add('ball_fl')
COL = [-22.0 + 2.4 * i for i in range(6)]; TX0, TX1 = -20.9, -12.1; CX = -16.5
# ---- walls
S_pos, SL = flatmap((X1, -Y - .2), (X0, -Y - .2)); sx = lambda x: X1 - x; wins = [Arch(sx(x), .82, .62, 3.35) for x in (-10.4, -13.4, -16.5, -19.6, -22.6)]
arcwall(g, S_pos, SL, 0, HW, wins, 'plaster', MK, thick=.4, cell=.9, uv=.4, seed=1, shade=(.92, 1.04)); [stones(g, S_pos, h, 11, .15, .07, .2, MK * 1.08, 'plaster', 1.6, i, jambs=.7) for i, h in enumerate(wins)]
for i, h in enumerate(wins):
    x = X1 - h['s']; glowpane((x, -Y - .62, .3), (1, 0, 0), 2.3, 4.3, lampc(.86, .95, 1.06), .66, gl, arch=False); light(x, -Y - .15, 2.3, 26, (.86, .92, 1), .4); b = lambda u, z, w=.045: None
    for u in (-.27, .27): K.add(g, plank((x + u, -Y - .3, .62), (x + u, -Y - .3, 4.05), .05, .05, (0, 1, 0), CREAM * 1.05, n=2), 'wood')
    for z in (1.5, 2.4, 3.3): K.add(g, plank((x - .82, -Y - .3, z), (x + .82, -Y - .3, z), .05, .05, (0, 1, 0), CREAM * 1.05, n=2), 'wood')
    K.add(g, block((x, -Y + .06, .56), (2.0, .34, .10), None, MK * 1.05, .02, 0, .5, i), 'plaster')
    for s in (-1, 1): K.add(g, facing(sheet(lambda u, v: (x + s * (1.18 - (u * (.62 if v < .5 else .62 - .40 * math.sin((v - .5) * math.pi)) if v < 1 else 0)) , -Y + .10 + .05 * math.sin(u * 17), 4.35 - v * 4.1), 9, 8, lambda u, v: hexc('#d9cfe0') * (1.02 + .12 * math.sin(u * 17)), (1, 3)), (0, 1, 0)), 'canvas', True)
    pearls(g, (x - 1.15, -Y + .24, 4.4), (x + 1.15, -Y + .24, 4.4), .55, .03, .085); pearls(g, (x - 1.15, -Y + .22, 4.42), (x + 1.15, -Y + .22, 4.42), .95, .024, .085)
N_pos, NL = flatmap((X0, Y + .2), (X1, Y + .2)); nx = lambda x: x - X0; nich = [Arch(nx(x), .82, .0, 2.75) for x in (-10.4, -13.4, -16.5, -19.6)]; LOG = Arch(nx(-24.2), .55, ZU, ZU + 1.55)
arcwall(g, N_pos, NL, 0, ZU - .2, [h for h in nich], 'plaster', MK, thick=.4, cell=.9, uv=.4, seed=2, shade=(.92, 1.0)); arcwall(g, N_pos, NL, ZU - .2, HW, [LOG], 'plaster', MK, thick=.4, cell=.9, uv=.4, seed=2, shade=(1.0, 1.04)); stones(g, N_pos, LOG, 9, .16, .07, .2, MK * 1.1, 'plaster', 1.5, 3, jambs=.6)
for i, h in enumerate(nich):          # looking-glasses, gone the way old ones do, with dancers that were only ever drawn
    x = X0 + h['s']; stones(g, N_pos, h, 11, .15, .07, .2, MK * 1.08, 'plaster', 1.6, i, jambs=.7); K.add(g, facing(sheet(lambda u, v: (x + (u - .5) * 1.7, Y + .34, v * 3.65), 5, 8, lambda u, v: mix(hexc('#7fa0a4'), hexc('#d9d3c4'), .35 + .5 * v) * 1.0, (1.2, 2.5)), (0, -1, 0)), 'metal')
    for s, ph in ((-1, i), (1, i + 2)):
        cx = x + s * .28; zz = lambda *p: [(cx + s * a * (1 if s > 0 else 1), Y + .27, z) for a, z in p]; w = .07 * math.sin(ph * 2.1); tack(tk, [(cx + w + .115 * math.cos(t), Y + .27, 1.92 + .14 * math.sin(t)) for t in np.linspace(0, TAU, 13)], .07, .05, .006, seed=i); tack(tk, zz((-.02, 1.76), (.03, 1.60), (.17, 1.45), (.10, 1.15), (.30, .55), (.40, .14), (-.05, .10)), .07, .05, .006, seed=i + 5); tack(tk, zz((-.02, 1.76), (-.10, 1.5), (-.26, 1.42 + w), (-.30, 1.5)), .07, .05, .006, seed=i + 9)
W_pos, WL = flatmap((X0 - .2, -Y), (X0 - .2, Y)); arcwall(g, W_pos, WL, 0, HW + 1.0, [Ring(5.6, .95, 5.35)], 'plaster', MK * .98, thick=.4, cell=.9, uv=.4, seed=4, shade=(.92, 1.04)); glowpane((X0 - .7, .6, 3.8), (0, 1, 0), 2.6, 3., lampc(.86, .95, 1.06), .62, gl, arch=False); stones(g, W_pos, Ring(5.6, .95, 5.35), 17, .16, .08, .2, MK * 1.1, 'plaster', 1., 6); [spiral(g, (X0 - .16, .6 + .42 * math.cos(a), 5.35 + .42 * math.sin(a)), (0, 1, 0), UP, .42, 2.2, .035, CREAM * 1.05, a0=a + math.pi, n=30) for a in (.5, 2.6, 4.7)]
GR = Ring(Y, 1.85, 1.58, 0.); E_pos, EL = flatmap((X1 + .15, Y), (X1 + .15, -Y)); arcwall(g, E_pos, EL, 0, HW + 1.0, [GR], 'plaster', MK, thick=.3, cell=.9, uv=.4, seed=5, reveal=False, shade=(.92, 1.04)); stones(g, E_pos, GR, 25, .26, .10, .15, MK * 1.1, 'plaster', 1., 7)
Pg = outline(GR, 14); K.add(g, (lambda pt: pt)(sheet(lambda u, v: (lambda sz: np.array([X1 + .02 + v * 1.15, -(sz[0] - Y), sz[1]]))(Pg[min(len(Pg) - 1, int(round(u * (len(Pg) - 1))))]), len(Pg), 3, lambda u, v: mix(MK * .95, SAND * .95, v), (6, .6))), 'plaster')
sg = K.g[g]['parts'][-1]; v_, f_, u_, c_ = sg[:4]; cc = np.array([-8.2, 0, 1.58]); m_ = np.cross(v_[f_[:, 1]] - v_[f_[:, 0]], v_[f_[:, 2]] - v_[f_[:, 0]]); wrong = np.einsum('ij,ij->i', m_, cc - v_[f_].mean(1)) < 0; f_[wrong] = f_[wrong][:, ::-1]; u_[wrong] = u_[wrong][:, ::-1]; K.add('ball_fl', facing(quad([(X1 - .1, -.93, .004), (-7.5, -.93, .004), (-7.5, .93, .004), (X1 - .1, .93, .004)], SAND, [(0, 0), (.6, 0), (.6, .8), (0, .8)]), UP), 'slabs')
for a, b in (((X1, -Y), (X0, -Y)), ((X0, Y), (X1, Y))):          # skirting, dado, and the gilt line that holds the ceiling on
    d = np.array(b) - a; k = [np.array([*(np.array(a) + d * t)]) for t in np.linspace(0, 1, 9)]
    moulding(g, [(*p, 0) for p in k], [(0, .0), (.05, 0), (.05, .22), (.02, .27), (0, .27)], CREAM * .95, 'plaster'); moulding(g, [(*p, HW - .06) for p in k], [(0, 0), (.06, .02), (.10, .08), (.20, .12), (.22, .20), (0, .22)], GT, 'plaster')
K.add(g, facing(sheet(lambda u, v: (X1 + (X0 - X1) * u, -Y + 2 * Y * v, HW + .1 + 1.35 * math.sin(v * math.pi) ** .7), 18, 13, lambda u, v: hexc('#c4d0d4') * 1.05, (7, 4)), (0, 0, -1)), 'plaster', True)
# ---- floor: somebody's idea of a sensible number of squares
sq = .81
for i in range(20):
    for j in range(13):
        x0, y0 = X0 + i * sq, -5.265 + j * sq; a, b, c, d = max(x0, X0), min(x0 + sq, X1), max(y0, -Y), min(y0 + sq, Y); co = (hexc('#e9e2d2') * 1.05 if (i + j) % 2 else hexc('#9fb9b8') * 1.0) * q.uniform(.93, 1.07); b - a > .02 and d - c > .02 and K.add('ball_fl', quad([(a, c, .005), (b, c, .005), (b, d, .005), (a, d, .005)], co, [(p * .23 + i * .37, r_ * .23 + j * .61) for p, r_ in ((a, c), (b, c), (b, d), (a, d))]), 'clay')
# ---- columns, and pearls from everything that would hold still
CZ = 4.9
for x in COL:
    for s in (-1, 1):
        if x < -21 and s > 0: continue
        column(g, x, s * 3.75, 0, CZ, .12, MK * 1.1, 'plaster', 10, id='column'); K.add(g, tube([(x, s * 3.75, CZ + .02), (x, s * 3.4, CZ + .9), (x, s * 2.2, CZ + 1.9), (x, 0, HW + 1.35)], [(.05, .09)] * 4, 6, GT), 'plaster', True)
        for a in range(3): t = TAU * a / 3 + .5; K.add(g, tube([(x, s * 3.75, 1.9), (x + .2 * math.cos(t), s * 3.75 + .2 * math.sin(t), 1.86), (x + .22 * math.cos(t), s * 3.75 + .22 * math.sin(t), 2.0)], [.012] * 3, 4, BRASS), 'metal'); candle(g, (x + .22 * math.cos(t), s * 3.75 + .22 * math.sin(t), 2.0), q.uniform(.1, .2), .016, gl, s=1.5)
for s in (-1, 1):
    C_ = [x for x in COL if not (x < -21 and s > 0)]
    for a, b in zip(C_[:-1], C_[1:]): pearls(g, (a, s * 3.75, CZ - .15), (b, s * 3.75, CZ - .15), .62, .034, .098); pearls(g, (a, s * 3.72, CZ - .10), (b, s * 3.72, CZ - .10), 1.05, .026, .098)
for i, (a, b) in enumerate(zip(COL[:-1], COL[1:])):          # gauze
    for s in (-1, 1):
        if a < -21 and s > 0: continue
        K.add(g, sheet(lambda u, v: (a + (b - a) * u, s * (.25 + 3.45 * v), HW + 1.15 - 2.2 * v ** 1.6 - .42 * math.sin(v * math.pi) * (1 - .55 * abs(2 * u - 1)) - .10 * (1 - (2 * u - 1) ** 2)), 9, 8, lambda u, v: hexc('#d9d4e2') * (.98 + .10 * math.sin(u * 9)), (3, 4)), 'canvas', True); K.add(g, flip(K.g[g]['parts'][-1][:4]), 'canvas', True)
# ---- three chandeliers, all candles, no wax, ever
for i, x in enumerate((-20.3, CX, -12.7)):
    z = 3.75; [hoop(g, (x, 0, z + dz), r, n, BRASS, .02, .17, gl) for r, dz, n in ((.82, 0, 9), (.42, .46, 5))]
    for k in range(5): a = TAU * k / 5; e = np.array([math.cos(a), math.sin(a), 0]); c = np.array([x, 0, z]); K.add(g, tube([c + e * .82, c + e * .62 + UP * .28, c + e * .42 + UP * .46, c + UP * 1.0], [.012] * 4, 4, BRASS), 'metal', True); a2 = TAU * (k + 1) / 5; e2 = np.array([math.cos(a2), math.sin(a2), 0]); pearls(g, c + e * .80, c + e2 * .80, .26, .026, .088); pearls(g, c + e * .42 + UP * .44, c + e * .80, .10, .022, .088)
    drops(g, c + UP * .4, .85, .028, .085); K.add(g, tube([(x, 0, z + 1.0), (x, 0, HW + 1.4)], [.014] * 2, 5, BRASS), 'metal'); light(x, 0, z - .2, 330, (1, .84, .63), .35)
# ---- the table, laid for a birthday
g2 = 'ball_table'; WT = hexc('#f0e9dc') * 1.12; TW, TH = .66, .75; K.add(g2, facing(sheet(lambda u, v: (TX0 + (TX1 - TX0) * u, (v - .5) * 2 * TW, TH + .003 * math.sin(u * 40 + v * 7)), 34, 6, WT, (14, 2)), UP), 'canvas', True)
per = lambda t: (lambda L, s: np.array([TX0 + s, -TW]) if s < L else np.array([TX1, -TW + (s - L)]) if s < L + 2 * TW else np.array([TX1 - (s - L - 2 * TW), TW]) if s < 2 * L + 2 * TW else np.array([TX0, TW - (s - 2 * L - 2 * TW)]))(TX1 - TX0, (t % 1) * 2 * (TX1 - TX0 + 2 * TW))
def nrm(t): a, b = per(t - .002), per(t + .002); d = b - a; return np.array([d[1], -d[0]]) / (np.linalg.norm(d) + 1e-9)
K.add(g2, facing(sheet(lambda u, v: (lambda p, n: np.array([p[0] + n[0] * (.05 * v + .035 * v * math.sin(u * 260)), p[1] + n[1] * (.05 * v + .035 * v * math.sin(u * 260)), TH - v * (.56 + .045 * math.sin(u * 130))]))(per(u), nrm(u)), 210, 4, lambda u, v: WT * (.98 + .07 * math.sin(u * 260)), (24, 1), closed=True), (0, 0, 0) if False else (0, 0, 1)), 'canvas', True); sk = K.g[g2]['parts'][-1]; v_, f_, u_, c_ = sk[:4]; m_ = np.cross(v_[f_[:, 1]] - v_[f_[:, 0]], v_[f_[:, 2]] - v_[f_[:, 0]]); ce = v_[f_].mean(1); wrong = np.einsum('ij,ij->i', m_, ce - np.stack([np.clip(ce[:, 0], TX0 + .6, TX1 - .6), 0 * ce[:, 1], ce[:, 2]], 1)) < 0; f_[wrong] = f_[wrong][:, ::-1]; u_[wrong] = u_[wrong][:, ::-1]
K.add(g2, facing(sheet(lambda u, v: (TX0 + (TX1 - TX0) * u, (v - .5) * .46, TH + .008 + .004 * math.sin(u * 31)), 30, 3, lambda u, v: hexc('#c98a9a') * 1.15, (10, .6)), UP), 'knit', True)
K.box((TX0 + TX1) / 2, 0, (TX1 - TX0) / 2 + .04, TW + .04, 0, -1, TH + .02, 'cloth', id='party', nocam=1)
SEAT = [(-13.4, 1), (-15.4, 1), (-17.6, 1), (-19.6, 1), (-13.4, -1), (-15.4, -1), (-17.6, -1), (-19.6, -1)]; HOST, HERS = (TX0 - .62, 0), (TX1 + .55, 0)
for i, (x, s) in enumerate(SEAT): set_(g2, 'chair', x, s * 1.02, 0, 0 if s > 0 else 180, 1.0, 3, ['rose', 'teal', 'cream', 'mustard'][i % 4]); K.box(x, s * 1.04, .22, .24, 0, -1, .92, 'wood', id='seat', nocam=1)
for (x, y), rz, k in ((HOST, -90, 'red'), (HERS, 90, 'cream')): set_(g2, 'chair', x, y, 0, rz, 1.06, 3, k)
K.box(HOST[0], 0, .24, .24, 0, -1, .95, 'wood', id='seat', nocam=1); K.box(HERS[0] + .05, 0, .22, .24, 0, -1, .95, 'wood', id='herchair', nocam=1)
for i, (x, s) in enumerate(SEAT + [(TX0 + .3, 0), (TX1 - .3, 0)]):
    y = s * .46; K.add(g2, lathe((x, y, TH + .004), [(.055, 0), (.11, .010), (.125, .018), (.105, .014), (0, .010)], CREAM * 1.15, 16), 'clay', True); k = i % 5; ox, oy = (.20, 0) if s else (0, .22)
    K.add(g2, lathe((x + ox, y + oy, TH + .004), [(.026, 0), (.030, .004), (.034, .055), (.040, .085), (.036, .085), (.030, .02)], [hexc('#d98fa8'), hexc('#9fd0c4'), hexc('#f0d48a')][i % 3] * 1.1, 10), 'clay', True)
    if k == 0: K.add(g2, lathe((x, y, TH + .014), [(.070, 0), (.066, .03), (.052, .034), (.048, .07), (.034, .074), (.028, .105), (.0, .12)], hexc('#d9566a') * 1.3, 10, rfun=lambda a, t: 1 + .10 * np.cos(a * 8)), 'glass', True)
    elif k in (1, 3): K.add(g2, block((x, y, TH + .035), (.09, .09, .045), rotm(0, 0, .3 + i), PAPER * 1.1, .006, 0, 2, i), 'canvas'); K.add(g2, block((x + .03, y + .01, TH + .072), (.09, .07, .035), rotm(.1, .2, i), PAPER * 1.05, .006, 0, 2, i), 'canvas')
    else: K.add(g2, lathe((x, y, TH + .014), [(.045, 0), (.052, .03), (.040, .045), (.020, .06), (.0, .064)], hexc('#8a5236') * 1.2, 10), 'felt', True); K.add(g2, bead((x, y, TH + .08), .013, hexc('#c0303a') * 1.2), 'clay', True)
    K.add(g2, tube([(x - .20, y * 1.02 - .06, TH + .02), (x - .19, y * 1.02, TH + .02), (x - .21, y * 1.02 + .06, TH + .02)], [.020, .017, .020], 7, [hexc('#a8402f'), hexc('#c9a23c'), hexc('#2f5f8c')][i % 3] * 1.3), 'felt', True)
for x, kk in ((-14.5, 0), (-18.6, 1), (-20.2, 0), (-12.75, 1)):
    c = (x, 0, TH + .01)
    if kk: K.add(g2, lathe(c, [(.10, 0), (.02, .02), (.015, .10), (.17, .115), (.175, .13), (.02, .13), (.015, .24), (.11, .25), (.115, .265), (.01, .265), (.008, .34)], CREAM * 1.1, 14), 'clay', True); [K.add(g2, block(np.array(c) + [r * math.cos(a), r * math.sin(a), z], (.055, .045, .03), rotm(0, 0, a), PAPER * q.uniform(.95, 1.2) * ([1, .85, .8] if k % 2 else [1, 1, .9]), .005, 0, 2, k), 'canvas') for r, z, m in ((.12, .148, 7), (.075, .282, 5)) for k, a in enumerate(np.arange(m) * TAU / m)]
    else: K.add(g2, lathe(c, [(.07, 0), (.06, .02), (.018, .05), (.014, .26), (.03, .28)], BRASS, 9), 'metal', True); [(K.add(g2, tube([np.array(c) + [0, 0, .22], np.array(c) + [.09 * math.cos(a), .09 * math.sin(a), .20], np.array(c) + [.13 * math.cos(a), .13 * math.sin(a), .27]], [.008] * 3, 4, BRASS), 'metal'), candle(g2, np.array(c) + [.13 * math.cos(a), .13 * math.sin(a), .27], .14, .013, gl, s=1.3)) for a in np.arange(4) * TAU / 4 + .4]; candle(g2, np.array(c) + [0, 0, .28], .17, .013, gl, s=1.3); light(x, 0, TH + .62, 16, (1, .70, .40), .1)
# the cake
ck = np.array([CX, 0, TH + .012]); K.add(g2, lathe(ck, [(.13, 0), (.05, .02), (.045, .07), (.30, .085), (.31, .10), (0, .10)], CREAM * 1.1, 22), 'clay', True)
for r, z, h, c in ((.27, .10, .15, hexc('#f2d9d4') * 1.15), (.19, .25, .12, hexc('#f0ead8') * 1.15), (.115, .37, .09, hexc('#f2d9d4') * 1.15)):
    K.add(g2, lathe(ck + UP * z, [(r, 0), (r * 1.01, h * .5), (r, h * .92), (r * .96, h), (0, h)], c, 26), 'plaster', True); n = int(r * 60); K.add(g2, merge([ball(ck + [r * math.cos(a), r * math.sin(a), z + h * .98], (.018, .018, .014), CREAM * 1.25, 6, 4) for a in np.arange(n) * TAU / n]), 'plaster', True); [K.add(g2, bead(ck + [r * 1.03 * math.cos(a), r * 1.03 * math.sin(a), z + h * .45], .013, hexc('#c0303a') * 1.2), 'clay', True) for a in np.arange(n // 2) * TAU / (n // 2)]
CK = []
for i in range(9): a = TAU * i / 9; r = .145 if i else 0; r = .15; p = ck + [r * math.cos(a), r * math.sin(a), .37]; candle(g2, p, .085, .0075, None, [hexc('#e8a0b0'), hexc('#9fd0c4'), hexc('#f0d48a')][i % 3] * 1.2); flame(p + UP * .09, 1.15, 'cake_gl'); CK.append(p + UP * .12)
p = ck + UP * .46; candle(g2, p, .11, .009, None, hexc('#e8a0b0') * 1.2); flame(p + UP * .115, 1.3, 'cake_gl'); P.extra['cake'] = g2t(p + UP * .14); light(CX, 0, TH + .85, 22, (1, .72, .42), .12)
# three guests who were only ever pencilled in
for x, s in ((-15.4, 1), (-19.6, 1), (-17.6, -1)):
    y = s * .92; f = lambda *p: [(x + a, y - s * (.0 if len(p[0]) == 2 else 0), z) for a, z in p]; hd = [(x + .12 * math.cos(t), y - s * .04, 1.22 + .145 * math.sin(t)) for t in np.linspace(0, TAU, 15)]; tack(tk, hd, .06, .04, .006, seed=int(x)); tack(tk, [(x, y - s * (.04 + .12 * math.cos(t)), 1.22 + .145 * math.sin(t)) for t in np.linspace(0, TAU, 15)], .06, .04, .006, seed=int(x)); tack(tk, f((-.05, 1.07), (-.20, .98), (-.23, .62), (-.17, .46), (.17, .46), (.23, .62), (.20, .98), (.05, 1.07)), .06, .04, .006, seed=int(x) + 1); [tack(tk, [(x + e * .20, y, .96), (x + e * .27, y - s * .16, .80), (x + e * .16, y - s * .36, .80)], .06, .04, .006, seed=int(x) + 2 + e) for e in (-1, 1)]
    K.add(g2, lathe((x, y - s * .04, 1.33), [(.115, 0), (.085, .09), (.05, .18), (.004, .27)], [hexc('#c0303a'), hexc('#2f7f8c'), hexc('#c9a23c')][int(x) % 3] * 1.2, 12), 'canvas', True); K.add(g2, ball((x, y - s * .04, 1.61), .022, CREAM * 1.2, 7, 5), 'felt', True)
    for e in (-1, 1): K.add(g2, chip((x + e * .15, y - s * .37, .79), (.07, .09, .04), None, CREAM * 1.1, .1, 3, 7, 5), 'knit', True)
# the banner. they never got the name
bn = np.array([-21.6, -.55, 3.28]); a_, b_, c_, d_ = UVS['banner']; K.add(g2, facing(sheet_uv(lambda u, v: bn + np.array([.05 * math.sin(u * 9), (u - .5) * 4.6, (v - .5) * .66 - .30 * (1 - (2 * u - 1) ** 2) * .8]), 16, 3, (1.05, 1.05, 1.05), lambda u, v: (a_ + (c_ - a_) * u, b_ + (d_ - b_) * v)), (1, 0, 0)), 'signs'); K.add(g2, facing(sheet(lambda u, v: bn + np.array([.05 * math.sin(u * 9) - .012, (u - .5) * 4.6, (v - .5) * .66 - .30 * (1 - (2 * u - 1) ** 2) * .8]), 12, 2, PAPER), (-1, 0, 0)), 'canvas')
e0 = bn + [0, 2.3, 0]; e1 = np.array([-21.6, 3.75, 4.1]); [K.add(g2, tube([a, (a + b) / 2 - UP * .1, b], [.008] * 3, 4, CREAM), 'canvas') for a, b in ((bn + [0, -2.3, 0], np.array([-21.9, -3.75, 4.2])),)]; tack(tk, [e0 + UP * .33, e0 + [0, 1.35, .60], e0 + [0, 1.35, -.02], e0 - UP * .33], .08, .05, .007); [tack(tk, [e0 + [0, .14 + i * .30 + dx, .10 + i * .06 + dz] for dx, dz in pts], .05, .03, .006, seed=i) for i, pts in enumerate([[(0, -.2), (0, .2), (.2, -.2), (.2, .2)], [(.18, .2), (0, .2), (0, -.2), (.18, -.2)], [(0, .2), (0, -.2), (.18, -.2)], [(0, .2), (0, -.2), (.18, -.2)]])]          # if you squint it might say anything
for i, (x, y, z, c) in enumerate(((-21.7, -3.2, 3.9, '#d98fa8'), (-21.4, -3.0, 4.3, '#c9a23c'), (-21.9, -2.8, 4.45, '#9fd0c4'), (-11.2, 3.4, 3.8, '#c9a23c'), (-11.5, 3.1, 4.2, '#d98fa8'), (-11.0, 3.0, 4.35, '#8a7ab0'))): c0 = (-21.9, -3.75, 2.2) if x < -20 else (-10.6, 3.6, 2.2); K.add(g2, ball((x, y, z), (.19, .19, .23), hexc(c) * 1.25, 12, 9, rot=rotm(math.pi / 2, 0, 0)), 'clay', True); K.add(g2, tube([(x, y, z - .22), ((x + c0[0]) / 2, (y + c0[1]) / 2, (z + c0[2]) / 2 - .1), c0], [.004] * 3, 3, CREAM), 'canvas')
# ---- the grand stair, with a hole in it exactly the size of something
st = 'ball_st'; WX0, WX1, sc = -25.0, -23.5, -24.25; YB = -4.65
for i in range(3): K.add(st, block((sc, YB + .15 + i * .30, .20 * (i + 1) - .11), (WX1 - WX0, .33, .22), None, MK * q.uniform(1.0, 1.1), .02, .003, .5, i), 'slabs'); K.box(sc, YB + .15 + i * .30, .75, .17, 0, -1, .20 * (i + 1), 'stone', stair=1)
WC, RD = hexc('#a06a42') * 1.1, CARPET
def carpeted(y0, z0, n):
    for i in range(n):
        y, z = y0 + i * .30, z0 + (i + 1) * .25; K.add(st, block((sc, y + .15, z - .025), (1.40, .35, .05), None, WC * q.uniform(.95, 1.08), .01, 0, .9, i), 'wood'); K.add(st, block((sc, y + .02, z - .15), (1.36, .03, .23), None, WC * .86, .006, 0, .9, i + 9), 'wood')
        K.add(st, facing(quad([(sc - .27, y - .02, z + .006), (sc + .27, y - .02, z + .006), (sc + .27, y + .30, z + .006), (sc - .27, y + .30, z + .006)], RD), UP), 'knit'); K.add(st, facing(quad([(sc - .27, y - .01, z - .25), (sc + .27, y - .01, z - .25), (sc + .27, y - .01, z), (sc - .27, y - .01, z)], RD * .8), (0, -1, 0)), 'knit'); K.add(st, tube([(sc - .31, y, z - .238), (sc + .31, y, z - .238)], [.008] * 2, 5, BRASS), 'metal')
        K.add(st, tube([(sc + .60, y + .15, z), (sc + .60, y + .15, z + .3), (sc + .60, y + .15, z + .42), (sc + .60, y + .15, z + .8)], [.016, .028, .016, .02], 7, CREAM), 'wood', True); K.box(sc, y + .15, .75, .17, 0, z - (1.4 if z < 2 else .3), z, 'wood', stair=1, id='grand')
carpeted(YB + .90, .60, 2); G0 = np.array([sc, YB + 1.5, 1.10]); G1 = G0 + [0, 3.0, 2.5]; carpeted(G1[1], G1[2], 3); P.extra['gap'] = dict(p=g2t(G0), f=round(math.pi, 3))
K.add(st, block((sc, YB + 1.17, .56), (1.46, .72, 1.02), None, MK, .02, .004, .5, 5), 'slabs'); K.add(st, block((sc, YB + 1.44, .80), (1.5, .16, .5), rotm(.06, .04, 0), MK * 1.02, .03, .02, .5, 7), 'slabs')
LY = G1[1] + .9; K.add(st, facing(sheet(lambda u, v: (WX0 + (WX1 + .12 - WX0) * u, LY + (Y + .45 - LY) * v, ZU + .004), 3, 8, hexc('#a8744a') * 1.15, (1.2, 3)), UP), 'boards'); K.add(st, facing(sheet(lambda u, v: (sc - .27 + .54 * u, LY - .02 + (Y - LY - .4) * v, ZU + .012), 2, 6, RD, (.6, 4)), UP), 'knit')
arcwall(st, flatmap((WX1, LY - .95), (WX1, Y))[0], Y - LY + .95, 0, ZU, [Arch(1.75, .62, 0, 1.55), Arch(3.75, .62, 0, 1.55)], 'slabs', MK * 1.02, thick=.36, off=.0, cell=.8, seed=8); arcwall(st, flatmap((WX0, LY - .95), (WX1, LY - .95))[0], 1.5, 0, G1[2], [Arch(.75, .45, 0, 1.6)], 'slabs', MK * 1.02, thick=.4, off=.0, cell=.7, seed=9); [glowpane((WX1 - .75, LY - .95 + s, 0), (0, 1, 0), 1.7, 2.5, lampc(.95, .85, .8), .55, gl, arch=False) for s in (1.75, 3.75)]; glowpane((sc, LY - .35, 0), (1, 0, 0), 1.4, 2.6, lampc(.95, .85, .8), .5, gl, arch=False)
K.add(st, facing(quad([(WX1, LY - .95, G1[2]), (WX1, LY, G1[2]), (WX1, LY, ZU), (WX1, LY - .9, G1[2] + .1)], MK), (1, 0, 0)), 'slabs'); moulding(st, [(WX1 + .02, y, ZU - .20) for y in np.linspace(LY, Y, 5)], [(0, 0), (.05, .02), (.09, .09), (.15, .13), (.15, .21), (0, .21)], GT, 'plaster')
for y in np.arange(LY + .12, Y, .30): K.add(st, tube([(WX1 - .02, y, ZU), (WX1 - .02, y, ZU + .3), (WX1 - .02, y, ZU + .42), (WX1 - .02, y, ZU + .82)], [.016, .028, .016, .02], 7, CREAM), 'wood', True)
K.add(st, tube([(sc + .60, G1[1], G1[2] + .9), (sc + .62, LY - .1, ZU + .84), (WX1 - .02, LY + .1, ZU + .86), (WX1 - .02, Y - .05, ZU + .86)], [.034] * 4, 8, WC * .8, (2, 1)), 'wood', True); K.add(st, tube([(sc + .60, YB + .82, .60 + .90), (sc + .60, YB + 1.5, 1.10 + 1.0)], [.034] * 2, 8, WC * .8, (2, 1)), 'wood', True)
for y, z in ((YB + .84, .60), (LY + .02, ZU)): K.add(st, lathe((sc + (.60 if z < 2 else .73), y, z), [(.062, 0), (.062, .30), (.040, .36), (.046, .70), (.062, .76), (.062, .92), (.075, 1.0), (.045, 1.1), (.01, 1.12)], WC * .85, 10), 'wood', True)
K.box(WX1 + .02, (LY + Y) / 2, .06, (Y - LY) / 2, 0, 0, ZU + 1.0, 'stone', id='gallery', nocam=1); K.box(sc, (LY + Y + .4) / 2, .80, (Y + .5 - LY) / 2, 0, ZU - .3, ZU, 'wood', id='gallery'); K.box(sc + .66, G1[1] + .45, .06, .45, 0, G1[2] - .2, ZU + .9, 'wood', nocam=1, id='grand'); K.box(sc + .66, YB + 1.2, .06, .32, 0, 0, 2.0, 'wood', nocam=1, id='grand'); K.box(sc, LY - .75, .75, .2, 0, 0, G1[2] - .02, 'stone', id='under'); K.box(WX1 - .1, (LY + Y) / 2 - .4, .12, (Y - LY) / 2 + .45, 0, 0, ZU, 'stone', id='under')
# what ought to go there, in cotton
for sd in (-.47, .47): tack(tk, [p for i in range(10) for p in ((sc + sd, G0[1] + i * .30, G0[2] + i * .25), (sc + sd, G0[1] + i * .30, G0[2] + (i + 1) * .25), (sc + sd, G0[1] + (i + 1) * .30, G0[2] + (i + 1) * .25))], .09, .06, .007, seed=int(sd * 9)); tack(tk, [(sc + sd, G0[1], G0[2] - .02), (sc + sd, G1[1], G1[2] - .28)], .09, .06, .007, seed=4)
tack(tk, [(sc + .44, G0[1], G0[2] + 1.0), (sc + .44, G1[1], G1[2] + .9)], .09, .06, .007, seed=8); sign(st, 'stair', (WX1 + .02, YB + 1.16, .52), .62, .162, (0, 1, 0), UP, WDD); light(-22.6, .3, 4.6, 60, (1, .80, .56), .3)
# ---- what one bumps into
K.box(-16.9, -Y - .2, 8.6, .2, 0, -1, 8, 'plaster', id='wall'); K.box(-16.1, Y + .2, 7.45, .2, 0, -1, 8, 'plaster', id='wall'); K.box(-24.9, Y + .2, .15, .2, 0, ZU - 1, 8, 'plaster', id='wall'); K.box(-24.2, Y + .2, .8, .2, 0, -1, ZU - .02, 'plaster', id='wall'); K.box(-24.2, Y + .2, .8, .2, 0, ZU + 2.1, 8, 'plaster', id='wall'); K.box(X0 - .2, 0, .2, 5.4, 0, -1, 8, 'plaster', id='wall')
for s in (-1, 1): K.box(-8.35, s * (.98 + 2.1), .46, 2.1, 0, -1, 8, 'plaster', id='wall')
K.box(-8.35, 0, .46, 1.0, 0, 3.5, 8, 'plaster', id='wall'); K.box(-8.2, 0, .9, .93, 0, -1, 0, 'stone')
P.extra['seats'] = dict(guests=[[x, -s * 1.02, 0. if s > 0 else 3.1416] for x, s in SEAT], host=[HOST[0], 0, round(math.pi / 2, 3)], hers=[HERS[0], 0, round(-math.pi / 2, 3)])
at('ball', -10.0, 0, 270, 0); at('hers', HERS[0], .62, 200, 0); at('foot', sc, YB + 1.18, 0, 1.1); at('stairs', -22.6, -4.2, 270, 0)
from shared import staircase
staircase('stair', (0, 0, 0), None)
