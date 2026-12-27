"""The hall. Round, because whoever dreamt it had been told about corners. It has everything except a ceiling."""
from palace_kit import *
g, o = 'hall', 'drum'; q = np.random.default_rng(21); H = 7.0; B0 = 101.25; pos, L_ = roundmap((0, 0), RW, B0, B0 + 360); S_ = lambda b: math.radians((b - B0) % 360) * RW; P2 = lambda b, r, z=0.: np.array([math.sin(math.radians(b)) * r, math.cos(math.radians(b)) * r, z]); T_ = .6
GATE = Ring(S_(270), 1.85, 1.58, 0.); EYE = Ring(S_(0), 1.12, 3.0, 0.); DOOR = Arch(S_(180), 1.25, 0., 2.55); BORO = Arch(S_(90), 1.0, 0., 2.15); LOGE = Arch(S_(315), .82, ZU, 5.95)
LOW = [22.5, 45, 67.5, 112.5, 135, 157.5, 202.5, 225, 337.5]; HIGH = [22.5 * k for k in range(16) if 22.5 * k != 315]; lows = [Arch(S_(b), .86, 0., 2.25) for b in LOW]; highs = [Arch(S_(b), .52, 4.95, 5.80) for b in HIGH if b not in (270, 0, 180)]
class Two(dict): pass
def both(a, b):          # two holes one above the other are one column of wall with two gaps in it
    return a, b
# the wall is built in two storeys so that every hole can have the whole width to itself
ZM = 4.28; zt = lambda s: H + .30 * math.sin(s * .9) + .22 * math.sin(s * 2.3 + 1) - (.9 * max(0, math.sin(s * .31 + 2.2)) ** 4); low = [GATE, EYE, DOOR, BORO] + lows; high = highs + [LOGE, Arch(S_(270), .52, 4.95, 5.80), Arch(S_(0), .52, 4.95, 5.80), Arch(S_(180), .52, 4.95, 5.80)]
arcwall(g, pos, L_, 0, ZM, low, thick=T_, seed=1, shade=(.86, 1.02), cell=.8); arcwall(g, pos, L_, ZM, H, high, thick=T_, seed=2, zt=zt, shade=(1.0, .92), cell=.8)
arcwall(o, pos, L_, -3.4, ZM, [dict(h, lo=(lambda h: lambda x: h['lo'](x))(h)) for h in (GATE, EYE, DOOR, BORO)], thick=T_, side=-1, seed=3, reveal=False, cell=1.1, col=SAND * .96); arcwall(o, pos, L_, ZM, H, high, thick=T_, side=-1, seed=4, zt=zt, reveal=False, cell=1.1, col=SAND * .96)
for i, s in enumerate(np.arange(0, L_, .66)): p = pos(s, zt(s) + .06); a = math.atan2(p[1], p[0]); K.add(o, block(p, (.72, q.uniform(.55, .78), q.uniform(.2, .36)), rotm(q.normal(0, .05), q.normal(0, .06), a + math.pi / 2), SAND * q.uniform(.86, 1.1), .035, .02, .5, i), 'slabs')
circ = lambda r, z, b0=0, b1=360, n=96: np.array([P2(b, r, z) for b in np.linspace(b0, b1, n)]); close = lambda r, z, n=96: np.array([P2(b, r, z) for b in np.linspace(0, 360, n, endpoint=False)])
moulding(g, close(R, 4.20), [(0, 0), (.07, .01), (.12, .08), (.25, .13), (.30, .20), (.30, .27), (0, .29)], SAND * 1.08, 'stone', True); moulding(g, close(R, 6.45), [(0, 0), (.08, .02), (.13, .09), (.13, .13), (0, .15)], SAND * .98, 'stone', True); moulding(o, close(RW + T_ / 2, 4.20)[::-1], [(0, 0), (.10, .03), (.16, .12), (.26, .20), (.26, .28), (0, .30)], SAND * 1.05, 'stone', True)
# columns between the bays, a skirting that minds the doors, and a ring of stones round every hole
for k in range(16):
    b = 11.25 + 22.5 * k
    if abs(b - 270) < 20: continue
    p = P2(b, R - .02); column(g, p[0], p[1], 0, 4.18, .15, SAND * 1.05, seg=10, solid=False)
    if abs(b - 315) > 20: K.add(g, lathe(P2(b, R - .02, 4.48), [(.12, 0), (.09, .04), (.075, .5), (.07, 1.5), (.10, 1.62), (.13, 1.72)], SAND, 8), 'stone', True)
for i, h in enumerate(lows): stones(g, pos, h, 11, .24, .10, T_ / 2, SAND * 1.1, seed=i, jambs=.45)
for i, h in enumerate(high): stones(g, pos, h, 7, .16, .08, T_ / 2, SAND * 1.05, seed=i + 40, jambs=0)
stones(g, pos, DOOR, 13, .34, .14, T_ / 2, SAND * 1.12, seed=8, jambs=.5); stones(o, pos, DOOR, 13, .46, .26, -T_ / 2, SAND * 1.1, seed=9, jambs=.5, key=1.5); stones(g, pos, BORO, 11, .28, .12, T_ / 2, SAND * 1.12, seed=10); stones(g, pos, GATE, 25, .40, .20, T_ / 2, SAND * 1.16, seed=11, key=1.); stones(g, pos, EYE, 21, .30, .14, T_ / 2, SAND * 1.16, seed=12, key=1.)
# lights that somebody left on behind. there is no behind
for i, b in enumerate(LOW):
    c = P2(b, RW + .95, -.05); e = P2(b + 90, 1); glowpane(c, e, 2.9, 3.6, PALE if i % 3 else PALE * [1.12, 1.0, .82], .62, 'hall_gl', arch=False); lp = P2(b, RW + .55, 1.35); light(*lp, 24, (.95, .87, 1), .25)
    if b in (22.5, 45, 67.5, 112.5, 337.5):
        for k in range(8): r_ = RW + .62; K.add(g, block(P2(b, r_, 0) + e * ((k - 3.5) * .25) * (1 if i % 2 else -1) + UP * (.16 + k * (.24 if i % 3 else -.24) + (0 if i % 3 else 1.7)), (.27, .5, .16), rotm(0, 0, -math.radians(b)), SAND * .82, .02, .004, .5, k + i), 'slabs')
    K.box(*P2(b, RW + .1)[:2], .9, .3, -math.radians(b), 0, 3.2, 'stone', id=f'pale{i}')
# the wall one bumps into: short straight pieces, with the ways through left out
for k in range(64):
    b = (k + .5) * 360 / 64; free = abs(b - 180) < 9.4 or abs(b - 90) < 7.6 or abs(b - 270) < 7.4
    p = P2(b, RW); K.box(p[0], p[1], .40, .30, -math.radians(b), 3.6 if free else -1, 7.4, 'stone', id='hall'); abs(b - 315) > 7 and K.box(p[0], p[1], .40, .30, -math.radians(b), ZU, 7.4, 'stone', id='hall')
for b, w in ((180, 1.25), (90, 1.0), (270, .98)):
    for s in (-1, 1): p = P2(b, RW) + P2(b + 90, w + .16) * s; K.box(p[0], p[1], .16, .32, -math.radians(b), -1, 4.2, 'stone', id='jamb')
# the floor: slabs, and a ring of small tiles that somebody was paid by the tile for
fl = 'hall_fl'; K.group(fl, shadow=False); P.hide.add(fl)
def band(r0, r1, col, nr=1, n=96, mat='slabs', uv=.44, z=.006, alt=None, mod=1):
    rs = np.linspace(r0, r1, nr + 1)
    for j in range(nr):
        V, F, U, C_ = [], [], [], []
        for i in range(n):
            a, b = i / n * 360, (i + 1) / n * 360; pp = [P2(a, rs[j], z), P2(b, rs[j], z), P2(b, rs[j + 1], z), P2(a, rs[j + 1], z)]; c = np.asarray(alt if alt is not None and (i // mod + j) % 2 else col) * (1 + .10 * float(n3(pp[0], .7, 3))) * (q.uniform(.9, 1.1) if alt is not None else 1); F.append((4 * i + 3, 4 * i + 2, 4 * i + 1, 4 * i)[::-1] if False else (4 * i, 4 * i + 3, 4 * i + 2, 4 * i + 1)); V += pp; U.append([(p[0] * uv, p[1] * uv) for p in (pp[0], pp[3], pp[2], pp[1])]); C_ += [c] * 4
        K.add(fl, facing((np.array(V), np.array(F), np.array(U), np.array(C_)), UP), mat)
TILE_A, TILE_B, TILE_C = NIGHT * 2.4 + .03, MILK * 1.05, GOLD * 1.35
band(0, 2.2, SAND * .8, 1, 48); band(2.2, 3.34, SAND * .92, 2); band(3.34, 3.46, TILE_C, 1, 96, 'plaster'); band(3.46, 3.86, TILE_A, 2, 96, 'plaster', alt=TILE_B, mod=2); band(3.86, 3.98, TILE_C, 1, 96, 'plaster'); band(3.98, 6.55, SAND, 5); band(6.55, 6.64, TILE_C, 1, 96, 'plaster'); band(6.64, 6.86, TILE_B, 1, 96, 'plaster', alt=TILE_A, mod=1); band(6.86, 6.95, TILE_C, 1, 96, 'plaster'); band(6.95, 8.15, SAND * .96, 2)
for b in np.arange(0, 360, 45): K.add(fl, facing(quad([P2(b - .7, 4.02, .010), P2(b, 6.5, .010), P2(b + .7, 4.02, .010), P2(b, 3.98, .010)], TILE_C), UP), 'plaster')
# what there is of a ceiling
for k in range(16): b = 22.5 * k + 11.25; tack('hall_tk', [P2(b, (R + .2) * math.cos(t) ** .8 + .001, H - .1 + 4.6 * math.sin(t)) for t in np.linspace(0, 1.28 if k != 5 else .74, 16)], .15, .10, .012, seed=k)
for t in (.42, .84, 1.28): tack('hall_tk', close((R + .2) * math.cos(t) ** .8, H - .1 + 4.6 * math.sin(t), 48), .15, .10, .012, seed=int(t * 9), closed=True)
b = 11.25 + 22.5 * 5; nd = P2(b, (R + .2) * math.cos(.74) ** .8, H - .1 + 4.6 * math.sin(.74)); K.add('hall', tube([nd, nd + [-.15, .10, .75], nd + [-.30, .22, 1.5]], [.004, .022, .026], 7, SILVER * 1.6), 'metal', True); K.add('hall_tk', tube([nd + [-.29, .21, 1.42], nd + [-.1, .5, 1.1], nd + [.2, .3, .2], nd + [.1, -.1, -1.3], nd + [.16, 0, -2.6]], [.007] * 5, 3, COTTON), 'canvas', True); P.extra['needle'] = g2t(nd + [-.1, .1, .6])
# a chandelier on a drawing of a chain
ch = 'hall_ch'; K.group(ch, shadow=False)
for r, z, n in ((1.75, 4.05, 18), (1.05, 4.62, 11), (.45, 5.05, 5)): hoop(ch, (0, 0, z), r, n, BRASS * .95, .026, .2, 'hall_gl')
for i in range(6):
    a = TAU * i / 6; e = np.array([math.cos(a), math.sin(a), 0]); K.add(ch, tube([e * 1.75 + UP * 4.05, e * 1.5 + UP * 4.4, e * 1.05 + UP * 4.62, e * .7 + UP * 4.95, e * .45 + UP * 5.05, UP * 5.6], [.016] * 6, 5, BRASS * .9), 'metal', True); a2 = TAU * (i + 1) / 6; e2 = np.array([math.cos(a2), math.sin(a2), 0]); pearls(ch, e * 1.72 + UP * 4.0, e2 * 1.72 + UP * 4.0, .34, .026, .075); pearls(ch, e * 1.05 + UP * 4.6, e * 1.72 + UP * 4.02, .16, .022, .075); drops(ch, e * 1.75 + UP * 4.0, .42, .024, .07)
drops(ch, (0, 0, 5.0), 1.0, .03, .085); tack('hall_tk', [UP * z + [.03 * (-1) ** i, 0, 0] for i, z in enumerate(np.arange(5.6, 11.0, .12))], .08, .04, .008); P.extra['chain'] = g2t((0, 0, 5.4))
for i in range(3): a = TAU * i / 3 + .4; light(1.2 * math.cos(a), 1.2 * math.sin(a), 3.75, 270, (1, .77, .50), .45)
# candles that stand about
def stand(x, y, z=0., g=g, fl='hall_gl', n=5, h=1.35, e=70):
    K.add(g, lathe((x, y, z), [(.20, 0), (.18, .03), (.05, .07), (.03, .14), (.024, h * .5), (.045, h * .54), (.024, h * .6), (.022, h)], BRASS * .8, 10), 'metal', True)
    for i in range(n): a = TAU * i / n + .3; r = .20 if i else 0; p = np.array([x + r * math.cos(a), y + r * math.sin(a), z + h + (.0 if i else .10)]); i and K.add(g, tube([(x, y, z + h * .8), (x + r * .7 * math.cos(a), y + r * .7 * math.sin(a), z + h * .78), p], [.012] * 3, 5, BRASS * .8), 'metal', True); K.add(g, lathe(p, [(.012, -.01), (.04, .0), (.042, .012), (.015, .012)], BRASS * .8, 8), 'metal', True); candle(g, p + UP * .01, q.uniform(.10, .22), .016, fl, s=1.5)
    light(x, y, z + h + .42, e, (1, .68, .36), .15); K.cyl(x, y, .16, z - .5, z + h, 'metal', id='stand')
for b in (28, 146, 214, 326): stand(*P2(b, 5.9)[:2])
# the way west: a step, and then not a step
def rope(name, sg, posts=True):
    K.group(name, shadow=False); a, b = P2(270 - 9.5, 7.25, .86), P2(270 + 9.5, 7.25, .86); m = (a + b) / 2 - UP * .22 + [.05, 0, 0]
    if sg == 'notyet': K.add(name, tube([a + (b - a) * t + np.array([.05 * math.sin(t * math.pi), 0, -.24 * math.sin(t * math.pi)]) for t in np.linspace(0, 1, 13)], [.024] * 13, 7, hexc('#8f2f3f') * 1.15), 'felt', True); sign(name, sg, m + [.05, 0, -.10], .52, .23, (0, 1, 0), (-.12, 0, 1), WDD)
    else: K.add(name, tube([a, a + [.03, .05, -.25], a + [.05, .02, -.52], a + [.10, .06, -.80], a + [.28, .16, -.84], a + [.42, .02, -.845]], [.024] * 6, 7, hexc('#8f2f3f') * 1.15), 'felt', True); sign(name, sg, b + [.10, .02, -.36], .52, .23, (0, 1, 0), (-.10, .10, 1), WDD)
rope('rope0', 'notyet'); rope('rope1', 'goon'); P.hide |= {'rope0', 'rope1'}
for s in (-1, 1): p = P2(270 + 9.5 * s, 7.25); K.add(g, lathe(p, [(.15, 0), (.14, .03), (.03, .05), (.024, .84), (.05, .88), (.035, .95), (.004, .97)], BRASS, 10), 'metal', True); K.cyl(p[0], p[1], .10, -1, 1, 'metal', id='post'); spiral(g, P2(270 + 21.5 * s, R - .04, 2.35), P2(0 + 21.5 * s, 1) * s, UP, .62, 3.0, .085, SAND * 1.2, hand=1, a0=math.pi * .5, n=60, seg=6); K.add(g, lathe(P2(270 + 21.5 * s, R - .06), [(.30, 0), (.28, .10), (.15, .16), (.11, .6), (.10, 1.6), (.16, 1.72)], SAND * 1.05, 9), 'stone', True)
# a round eye to the north, with its curls
c0 = P2(0, RW, 3.0)
for k in range(5): a = TAU * k / 5 + .3; spiral(g, c0 + [math.cos(a) * .60, -.02, math.sin(a) * .60], (1, 0, 0), UP, .44, 2.2, .055, SAND * .95, a0=a + math.pi, hand=1 if k % 2 else -1, n=34, seg=5)
spiral(g, c0, (1, 0, 0), UP, .30, 2.2, .05, SAND * .95, a0=.4, n=30); light(0, 8.9, 3.2, 26, (.62, .66, 1), .4); K.add(g, block((0, 7.05, .24), (1.9, .52, .48), None, SAND, .05, .01, .5, 4), 'slabs'); K.box(0, 7.05, .95, .26, 0, -1, .48, 'stone', id='bench', climb=1)
# the way down to the Borough
for i in range(9): K.add(g, block((8.15 + i * .30, 0, -.09 - i * .19), (.34, 2.1, .20), None, SAND * .9, .02, .005, .5, i), 'slabs')
for s in (-1, 1): K.add(g, facing(quad([(8.1, s * 1.05, -2.6), (11.2, s * 1.05, -2.6), (11.2, s * 1.05, 3.2), (8.1, s * 1.05, 3.2)], SAND * .8, [(0, 0), (1.6, 0), (1.6, 3), (0, 3)]), (0, -s, 0)), 'slabs')
glowpane((11.15, 0, -2.4), (0, 1, 0), 2.1, 4.4, lampc(1.1, .72, .40), .85, 'hall_gl', arch=False); K.add(g, facing(quad([(8.1, -1.05, 3.1), (11.2, -1.05, 2.2), (11.2, 1.05, 2.2), (8.1, 1.05, 3.1)], SAND * .7, [(0, 0), (1.5, 0), (1.5, 1), (0, 1)]), (0, 0, -1)), 'slabs'); light(10.2, 0, .8, 26, (1, .62, .32), .2); K.box(8.0, 0, .85, 1.05, 0, -1, 0, 'stone'); K.box(9.6, 0, .9, 1.05, 0, -1, -.0, 'stone'); [K.box(9.4, s * 1.15, 1.6, .12, 0, -1, 3, 'stone', nocam=1) for s in (-1, 1)]; K.box(10.6, 0, .1, 1.1, 0, -1, 3, 'stone', nocam=1); sign(g, 'boro', P2(90, R - .12, 3.42) - [.05, 0, 0], 1.25, .36, (0, -1, 0), UP, WDD)
K.box(0, 0, 3.02, 0, 0, 0, 0) if False else None
# who has been. it lies open by the door
bx, by = P2(164, 6.2)[:2]; an = .55; K.add(g, lathe((bx, by, 0), [(.22, 0), (.20, .04), (.06, .08), (.045, .5), (.07, .56), (.045, .62), (.05, 1.0)], WD, 10), 'wood', True); Rb = rotm(0, 0, an) @ rotm(.45, 0, 0); at_ = lambda p: np.array([bx, by, 1.08]) + Rb @ np.asarray(p, float); K.add(g, block(at_((0, 0, -.03)), (.66, .46, .05), Rb, WD, .01, 0, .8, 2), 'wood')
for s in (-1, 1): K.add(g, facing(sheet(lambda u, v: at_((s * (.01 + u * .27), (v - .5) * .38, .012 + .035 * math.sin(min(1, u * 1.5) * math.pi) * (1 - u * .6))), 6, 2, PAPER * 1.1), Rb[:, 2]), 'canvas')
a_, b_, c_, d_ = UVS['book']; K.add(g, facing(quad([at_((.02, -.17, .055)), at_((.27, -.17, .030)), at_((.27, .17, .030)), at_((.02, .17, .055))], (1, 1, 1), ((a_, b_), (c_, b_), (c_, d_), (a_, d_))), Rb[:, 2]), 'signs'); K.cyl(bx, by, .26, -1, 1.1, 'wood', id='lectern'); P.extra['guestbook'] = g2t((bx, by, 1.12))
# the balcony over the kingdom, and a banister. nobody has dreamt the stairs yet
Bz = ZU; nb = 'hall'; V_ = [P2(b, r, Bz) for b, r in ((303, R + .3), (303.6, 6.7), (309, 6.25), (315, 6.12), (321, 6.25), (326.4, 6.7), (327, R + .3))]; ctr = P2(315, R + .3, Bz)
for k in range(len(V_) - 1): K.add(nb, facing(quad([ctr, V_[k], V_[k + 1], V_[k + 1]], SAND, [(ctr[0] * .44, ctr[1] * .44), (V_[k][0] * .44, V_[k][1] * .44), (V_[k + 1][0] * .44, V_[k + 1][1] * .44), (V_[k + 1][0] * .44, V_[k + 1][1] * .44)]), UP), 'slabs'); a, b = V_[k], V_[k + 1]; m = (a + b) / 2 - ctr; K.add(nb, facing(quad([a - UP * .26, b - UP * .26, b + UP * .02, a + UP * .02], SAND * 1.05), m), 'stone'); w = P2(315, R, Bz - 1.1); K.add(nb, facing(quad([w, b - UP * .26, a - UP * .26, a - UP * .26], SAND * .9), (m[0], m[1], -.6)), 'stone')
pc = P2(315, 6.95, Bz); K.box(pc[0], pc[1], .85, .82, -math.radians(315), Bz - .26, Bz, 'stone', id='balcony')
for b, r in ((304, 7.1), (305, 6.75), (308, 6.42), (311.5, 6.25), (315, 6.2), (318.5, 6.25)): K.add(nb, lathe(P2(b, r, Bz), [(.06, 0), (.05, .05), (.075, .2), (.04, .42), (.05, .64), (.05, .72)], SAND * 1.1, 7), 'stone', True)
K.add(nb, tube([P2(b, r, Bz + .78) for b, r in ((303.5, 7.4), (304.5, 6.85), (308, 6.42), (311.5, 6.24), (315, 6.18), (318.5, 6.24), (321, 6.3))], [(.10, .07)] * 7, 8, SAND * 1.12, (.6, .6)), 'stone', True)
for b0, r0, b1, r1 in ((303.5, 7.4, 305, 6.7), (305, 6.7, 311, 6.24), (311, 6.24, 320.5, 6.28), (326.6, 6.8, 326.8, 7.4)): a, b = P2(b0, r0), P2(b1, r1); m = (a + b) / 2; d = b - a; K.box(m[0], m[1], np.linalg.norm(d) / 2, .08, math.atan2(d[1], d[0]), Bz - .2, Bz + 1.0, 'stone', nocam=1, id='rail')
SL = [(322 + 76 * t, 6.35 + .45 * t, Bz + .86 - (Bz - .06) * (t ** 1.0 * .5 + .5 * t * t * (3 - 2 * t))) for t in np.linspace(0, 1, 40)]; K.add(nb, tube([P2(*s) for s in SL], [(.075, .05)] * 40, 8, WD * 1.25, (1, 1), ex=None), 'wood', True); P.extra['slide'] = [g2t(P2(*s)) for s in SL[::3]]
for i in range(2, 39, 1): p = P2(*SL[i]); K.add(nb, lathe(p - UP * .78, [(.012, 0), (.024, .10), (.013, .24), (.022, .48), (.014, .76)], CREAM * 1.05, 5), 'wood', True)
stp = [(SL[i][0], SL[i][1], SL[i][2] - .82) for i in range(0, 40, 2)]
for k in range(len(stp) - 1): (b0, r0, z0), (b1, r1, z1) = stp[k], stp[k + 1]; [tack('hall_tk', [P2(b0, r_, z0), P2(b1, r_, z0), P2(b1, r_, z1)], .08, .06, .0065, seed=k) for r_ in (r0 - .06, min(R - .08, r0 + .95))]; tack('hall_tk', [P2(b1, r0 - .06, z1), P2(b1, min(R - .08, r0 + .95), z1)], .08, .06, .0065, seed=k + 3)
for p in (SL[0], SL[-1]): v = P2(*p); z0 = Bz if p is SL[0] else 0; K.add(nb, lathe((v[0], v[1], z0), [(.07, 0), (.07, .3), (.045, .36), (.05, v[2] - z0 - .1), (.075, v[2] - z0), (.08, v[2] - z0 + .1), (.04, v[2] - z0 + .2), (.01, v[2] - z0 + .22)], WD * 1.2, 10), 'wood', True)
v = P2(*SL[-1]); K.cyl(v[0], v[1], .12, -1, 1.2, 'wood', id='newel')
# round the back of the front door: what the outside looks like
for s in (-1, 1): p = P2(180 + s * 14.5, 8.75, 0); column(o, p[0], p[1], LZ, 4.2, .24, SAND * 1.05, seg=14, id='porch'); K.add(o, block((p[0], p[1], LZ + 4.36), (.86, .86, .30), rotm(0, 0, -s * .05), SAND * 1.05, .04, .01, .5, 3), 'slabs')
for i, x in enumerate((-1.75, -.62, .60, 1.72)): K.add(o, block((x, -8.72 + .03 * i, 3.98 + (.05, .16, .10, .0)[i]), (1.08, .80, .44), rotm(0, (-.05, .03, -.02, .05)[i], 0), SAND * (1.08, 1.0, 1.1, 1.02)[i], .04, .012, .5, i), 'slabs')
sign(o, 'over', (0, -9.14, 4.02), 3.3, .44, (1, 0, 0), UP, off=.02, frame=False)
for i, (x, z, a) in enumerate(((-1.9, 5.0, .42), (-1.0, 5.5, .42), (1.05, 5.55, -.42), (1.95, 5.02, -.42))): K.add('drift', block((x, -8.7, z + .1 * (i % 2)), (1.1, .62, .30), rotm(0, -a, 0), SAND * 1.05, .04, .01, .5, i + 6), 'slabs')
spiral('drift', (0, -8.95, 5.0), (1, 0, 0), UP, .46, 2.8, .065, SAND * 1.2, a0=.6)
at('hall', 0, -6.4, 0, 0); at('borough', 7.0, 0, 270, 0); at('turn', 3.62, 0, 270, 0); at('gate', -6.3, 0, 270, 0); at('balcony', *P2(315, 6.9)[:2], 135, ZU); at('slideoff', *P2(36, 6.1)[:2], 200, 0)
