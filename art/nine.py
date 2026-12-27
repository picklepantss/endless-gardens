"""Number Nine. One small tram, two ends, four wheels, one eye. It was put away seven years ago and has been shy since.
Front is -y. Floor centre at the origin, rails at x +-.72. Lit in the game like a puppet, so it can turn up anywhere."""
from sculpt import *
from setkit import *
import signs, sys
from PIL import Image
G_, KO, MI, RE = 'goudy-bookletter-1911', 'kotta-one', 'milonga', 'reenie-beanie'; RBh = '#a9553f'
CR, RB, TE, BR, IR, WO, RF, INKY = hexc('#f6dca0') * np.array([1.08, 1.0, .84]), hexc(RBh) * 1.42, hexc('#4f7f76'), hexc('#dda53c') * 1.15, hexc('#5a5250'), hexc('#9a683e'), hexc('#8d9276'), hexc('#2f2230'); W, LY, EB = .97, 1.92, .62; rr = np.random.default_rng(9); LP = lambda c: np.asarray(c, float) / 4
UVN = signs.atlas('nine', [('blind', 700, 140, '#2b2230', '#ffe6a4', ('LANTERN ROW', G_, 86), dict(wear=.2)), ('nine', 170, 190, '#f3e6c4', '#33242f', ('9', MI, 150), dict(wear=.3)), ('side', 1000, 84, RBh, '#f2cf80', ('CROOKED BOROUGH & VALLEY TRAMWAYS', G_, 39), dict(border=False, wear=.5)), ('step', 330, 84, '#f3e6c4', '#33242f', ('MIND THE STEP. IT MINDS.', KO, 24), dict(wear=.3)), ('seats', 330, 120, '#f3e6c4', '#33242f', [('SEATS 14 · STANDING 6', KO, 23), ('humming, two at most', RE, 40)], dict(wear=.3)), ('blind2', 700, 140, '#2b2230', '#ffe6a4', ('NOT IN SERVICE', G_, 74), dict(wear=.2))])
im = Image.open(os.path.join(TEX, 'signs_nine.png')).convert('RGB'); im.save(os.path.join(TEX, 'nine.png')); im.resize((768, 768), Image.LANCZOS).save(os.path.join(ASSETS, 'tex', 'nine.webp'), quality=90, method=5); os.remove(os.path.join(TEX, 'signs_nine.png'))
def end(th, sg, o=0., z=0.): return np.array([(W + o) * math.sin(th), sg * (LY + (EB + o) * math.cos(th)), z])
def endn(th, sg): return unit([math.sin(th) / W, sg * math.cos(th) / EB, 0])
# once round the body, anticlockwise from the front-left corner: (point at offset o, height z), outward normal
def OUT(s, o=0., z=0.):
    s = s % 1.; k = s * 4
    if k < 1: return end(-math.pi / 2 + k * math.pi, -1, o, z)
    if k < 2: return np.array([W + o, -LY + (k - 1) * 2 * LY, z])
    if k < 3: return end(math.pi / 2 - (k - 2) * math.pi, 1, o, z)
    return np.array([-W - o, LY - (k - 3) * 2 * LY, z])
def rail(z, h, t, col, o=0., n=72):          # a board all the way round
    X = [(o, z - h / 2), (o + t, z - h / 2 + .01), (o + t, z + h / 2 - .01), (o, z + h / 2), (o, z - h / 2)]; return sheet(lambda u, v: OUT(u, X[round(v * 4)][0], X[round(v * 4)][1]), n, 5, col, (12, .4), closed=True)
def sgn(k, c, w, h, right, up, off=.0, col=(1, 1, 1)): r, u = unit(right), unit(up); n = np.cross(r, u); a, b, d, e = UVN[k]; c = np.array(c, float) + n * off; return quad([c + r * sx * w / 2 + u * sy * h / 2 for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], col, ((a, b), (d, b), (d, e), (a, e)))
B = []; A = lambda p, m: B.append((p, m)); DY = (-1.83, -1.01)          # the body, and where its doors are
def shut(p): return abs(abs(p[0]) - W) < .02 and DY[0] - .03 < p[1] < DY[1] + .03
for k in range(118):
    s = (k + .5) / 118; p, q = OUT(s, -.035, .50), OUT(s, 0., 1.35); n = unit(OUT(s, 1) - OUT(s, 0))
    if shut(OUT(s)): continue
    c = RB * rr.uniform(.86, 1.10); A(plank(p, q, .118 if abs(n[0]) > .98 else .106, .035, n, c, 3, .006, (1.1, .7), seed=k), 'wood')
[A(plank((sg * (W - .012), y, .50), (sg * (W - .012), y, 1.41), .13, .04, (sg, 0, 0), RB * .62, 3, .004, seed=int(y * 9) % 97), 'wood') for sg in (-1, 1) for y in (DY[0] - .035, DY[1] + .035)]          # jambs, so that nobody can peep
for z, h, t, c in ((1.385, .085, .055, CR), (2.355, .15, .045, CR), (.505, .10, .05, WO * .8)): A(rail(z, h, t, c), 'wood' if z < 1 else 'plaster')
for z in (1.335, 1.437): A(tube([OUT(s, .052, z) for s in np.linspace(0, 1, 73)], [.0095] * 73, 5, BR, (4, 4)), 'metal')
posts = [('s', y) for y in (-1.92, -.98, -.02, .94, 1.90)] + [('e', a) for a in (-1.30, -.44, .44, 1.30)]
for kind, v in posts:
    for sg in (-1, 1):
        if kind == 's': a, n = np.array([sg * W, v, 0]), (sg, 0, 0)
        else: a, n = end(v, sg), endn(v, sg)
        A(plank(a + [0, 0, 1.40], a + [0, 0, 2.32], .105, .06, n, CR * rr.uniform(.95, 1.05), 3, .008, seed=int(v * 50) % 97), 'plaster')
LAMP = []; L = lambda p: LAMP.append((p, 'lamp')); WARM = np.array([1.12, .80, .48])
def glass(f, n, k=1., seats=True):          # f(u, out, z). lit from inside, with the backs of the seats and a strap or two
    n = np.asarray(n, float); L(facing(sheet(lambda u, v: f(u, -.022, 1.42 + .87 * v), 9, 7, lambda u, v: LP(WARM * k * (.42 + .72 * v ** 1.4) * (1 - .42 * (2 * u - 1) ** 2))), n))
    A(facing(sheet(lambda u, v: f(u, .012, (2.30 - .15 * abs(2 * u - 1) ** 3.2) * (1 - v) + 2.32 * v), 13, 2, CR, (2, .3)), n), 'plaster')
    if seats:
        L(facing(sheet(lambda u, v: f(.08 + .84 * u, -.018, 1.42 + v * (.17 + .05 * math.sin(u * math.pi) ** .5)), 9, 3, LP(np.array([.20, .09, .05]))), n))
        for u0 in (.30, .70): L(facing(sheet(lambda u, v: f(u0 + (u - .5) * .018, -.017, 2.08 + .22 * v), 2, 2, LP([.17, .09, .05])), n)); L(facing(sheet(lambda u, v: f(u0 + math.cos(u * TAU) * (.050 + .022 * v), -.017, 2.04 + math.sin(u * TAU) * (.045 + .018 * v)), 11, 2, LP([.17, .09, .05])), n))
Y = (-.98, -.02, .94, 1.90)
for sg in (-1, 1):
    for a, b in zip(Y[:-1], Y[1:]): glass(lambda u, o, z, a=a, b=b, sg=sg: np.array([sg * (W + o), a + .05 + (b - a - .10) * u, z]), (sg, 0, 0))
    for a, b in ((-1.27, -.47), (-.41, .41), (.47, 1.27)): glass(lambda u, o, z, a=a, b=b, sg=sg: end(a + (b - a) * u, sg, o, z), (0, sg, 0), .95, False)
    A(facing(sgn('side', (sg * (W + .021), .46, 1.14), 2.6, .22, (0, sg, 0), (0, 0, 1)), (sg, 0, 0)), 'nine'); A(facing(sgn('seats', (sg * (W + .022), 1.62, .80), .36, .13, (0, sg, 0), (0, 0, 1)), (sg, 0, 0)), 'nine')
    A(slab((sg * (W + .09), -1.42, .335), (.30, .92, .05), .012, (2, 4, 2), None, WO, .003, 1., 3), 'wood'); A(facing(sgn('step', (sg * (W + .245), -1.42, .335), .30, .04, (0, sg, 0), (0, 0, 1)), (sg, 0, 0)), 'nine'); [A(tube([(sg * (W - .04), y, .50), (sg * (W + .06), y, .36), (sg * (W + .20), y, .32)], [.016] * 3, 5, IR), 'metal') for y in (-1.80, -1.04)]
    for y in (DY[0] - .05, DY[1] + .08): A(tube([(sg * (W + .02), y, .86), (sg * (W + .085), y, .92), (sg * (W + .085), y, 1.80), (sg * (W + .02), y, 1.86)], [.014] * 4, 7, BR), 'metal')
# inside: enough to see when the door is open
L(facing(quad([(-W + .07, -LY, .62), (W - .07, -LY, .62), (W - .07, LY, .62), (-W + .07, LY, .62)], LP([.55, .31, .15])), (0, 0, 1)))
for sg in (-1, 1): L(facing(sheet(lambda u, v: (sg * (W - .07), -LY + 2 * LY * u, .62 + 1.7 * v), 14, 7, lambda u, v: LP(np.array([.95, .60, .31]) * (.55 + .5 * v) * (.92 + .08 * math.cos(u * 60)))), (-sg, 0, 0))); L(facing(sheet(lambda u, v: end(-1.5 + 3.0 * u, sg, -.07, .62 + 1.7 * v), 10, 5, lambda u, v: LP(np.array([.85, .52, .27]) * (.5 + .5 * v))), (0, -sg, 0))); A(slab((sg * .66, .55, 1.02), (.46, 2.5, .06), .02, (2, 6, 2), None, WO * 1.2, .003, 1., 5), 'wood'); A(slab((sg * .86, .55, 1.28), (.06, 2.5, .46), .02, (2, 6, 2), None, RB * .9, .003, 1., 6), 'felt')
# roof, and what seven years have put on it
def roof(u, r, o=.13): p = OUT(u, o); f = np.array([0, float(np.clip(p[1], -LY, LY)), 0]); q = f + (p - f) * r; return np.array([q[0], q[1], 2.425 + .315 * (1 - r ** 2.4)])
A(sheet(lambda u, v: roof(u, 1 - v), 72, 8, lambda u, v: RF * (1 + .10 * math.sin(u * 40) * math.sin(v * 9 + 1) - .18 * (v < .05)), (9, 2), closed=True), 'canvas'); A(rail(2.415, .07, .03, CR * .96, .115), 'plaster')
A(slab((0, 0, 2.80), (.84, 2.7, .20), .03, (3, 8, 2), None, CR * .95, .004, 1., 8), 'plaster'); A(facing(sheet(lambda u, v: ((u - .5) * 1.0, -1.45 + 2.9 * v, 2.905 + .055 * math.sin(u * math.pi)), 7, 6, RF * .95, (3, 4)), (0, 0, 1)), 'canvas'); A(facing(sheet(lambda u, v: ((u - .5) * 1.0, -1.45 + 2.9 * v, 2.893 + .055 * math.sin(u * math.pi)), 7, 2, CR * .6, (3, 4)), (0, 0, -1)), 'plaster'); [A(tube([(x, -1.45, 2.905), (x, 1.45, 2.905)], [.022] * 2, 6, CR * .9), 'wood') for x in (-.5, .5)]
for sg in (-1, 1):
    for y in np.linspace(-1.08, 1.08, 6): L(facing(sheet(lambda u, v: (sg * .426, y - .15 + .30 * u, 2.765 + .085 * v), 4, 2, lambda u, v: LP(WARM * 1.1)), (sg, 0, 0)))
mg = np.random.default_rng(4)
for _ in range(34): u, r = mg.random(), mg.uniform(.60, .97); p = roof(u, r); A(ball(p, (mg.uniform(.05, .13), mg.uniform(.05, .13), .022), mix(hexc('#7d8a3c'), hexc('#a8a04c'), mg.random()) * mg.uniform(.8, 1.1), 8, 5), 'felt')
nest = np.array([.12, .92, 2.965]); A(merge([tube([nest + [math.cos(a) * r, math.sin(a) * r, z], nest + [math.cos(a + .5) * r, math.sin(a + .5) * r, z + .014], nest + [math.cos(a + 1.0) * (r + .02), math.sin(a + 1.0) * (r + .02), z + mg.uniform(-.01, .03)]], [.008, .009, .004], 4, mix(hexc('#c89a4c'), hexc('#8a6238'), mg.random())) for a, r, z in zip(mg.uniform(0, TAU, 60), mg.normal(.155, .018, 60), mg.uniform(-.01, .06, 60))]), 'canvas'); [A(ball(nest + np.array(q), (.034, .034, .044), hexc('#a9cfc6') * 1.1, 9, 7), 'clay') for q in ((.04, .02, .03), (-.045, .03, .03), (.0, -.05, .03))]
# both ends: dash, number, blind, bumper, and at the front something like an expression
for sg in (-1, 1):
    A(slab((0, sg * (LY + EB + .045), 2.52), (1.12, .16, .30), .03, (4, 2, 2), None, RB * .95, .004, 1., 11), 'wood'); A(facing(sgn('blind' if sg < 0 else 'blind2', (0, sg * (LY + EB + .127), 2.52), 1.0, .20, (-sg, 0, 0), (0, 0, 1), col=(2.1, 1.9, 1.6)), (0, sg, 0)), 'nine')
    A(tube([(x, sg * (LY + EB * math.cos(math.asin(min(1, abs(x) / W))) + .085), .665 - .085 * (1 - (x / .66) ** 2)) for x in np.linspace(-.66, .66, 13)], [.030] + [.036] * 11 + [.030], 8, IR * 1.15), 'metal'); [A(ball((x, sg * (LY + EB * math.cos(math.asin(.66 / W)) + .085), .667), .052, BR, 10, 7), 'metal') for x in (-.66, .66)]
A(facing(sgn('nine', (.50, -(LY + EB * math.cos(math.asin(.50 / W)) + .030), 1.12), .19, .21, unit([1, .30, 0]), (0, 0, 1)), (.25, -1, 0)), 'nine'); A(facing(sgn('nine', (0, LY + EB + .028, 1.04), .24, .27, (-1, 0, 0), (0, 0, 1)), (0, 1, 0)), 'nine')
EY = np.array([0, -(LY + EB) - .115, 1.045]); A(turned(EY + [0, .16, 0], (0, -1, 0), [(0, .19), (.02, .235), (.13, .255), (.165, .262), (.172, .250), (.165, .234), (.12, .230)], 26, [BR * k for k in (.8, .9, 1, 1.12, 1.15, 1., .5)]), 'metal'); A(ball(EY + [0, .17, 0], (.232, .02, .232), INKY * .8, 18, 4), 'metal')
A(tube([EY + [math.cos(a) * .285, -.028 - .035 * math.sin(a), math.sin(a) * .285] for a in np.linspace(.42, math.pi - .42, 13)], [(.012, .030)] * 13, 6, BR * 1.05), 'metal')
for s in (-1, 1): A(turned(end(s * .78, -1, .0, .83) , endn(s * .78, -1), [(0, .058), (.02, .062), (.032, .056), (.028, .046)], 14, [BR] * 4), 'metal'); A(ball(end(s * .78, -1, .018, .83), (.046, .046, .046), hexc('#a83a2c'), 10, 7), 'glass')
[A(tube([end(a, -1, .02, .90), end(a, -1, .09, .96), end(a, -1, .09, 1.24), end(a, -1, .02, 1.30)], [.013] * 4, 6, BR), 'metal') for a in (-1.12, 1.12)]
# underneath
A(slab((0, 0, .555), (1.80, 4.3, .10), .02, (3, 6, 2), None, WO * .6, .003, 1., 12), 'wood')
for sg in (-1, 1):
    A(plank((sg * .80, -1.72, .43), (sg * .80, 1.72, .43), .16, .05, (1, 0, 0), IR), 'metal')
    for y in (-1.0, 1.0): A(slab((sg * .82, y, .345), (.10, .22, .20), .03, (2, 2, 2), None, IR * 1.1, .003, 2., 13), 'metal'); A(ball((sg * .875, y, .345), (.02, .055, .055), BR * .8, 9, 6), 'metal'); [A(tube([(sg * .80, y + o - .10, .44), (sg * .80, y + o, .52), (sg * .80, y + o + .10, .44)], [.016] * 3, 5, IR * 1.2), 'metal') for o in (-.02, .02)]
def wheels(y):
    P = []
    for sg in (-1, 1):
        c = np.array([sg * .72, y, .345]); P += [(turned(c - [sg * .045, 0, 0], (sg, 0, 0), [(0, .28), (0, .345), (.02, .355), (.03, .325), (.09, .318), (.09, .28)], 24, [IR * 1.3, IR * 1.6, IR * 1.6, IR * 1.2, IR, IR]), 'metal'), (turned(c - [sg * .05, 0, 0], (sg, 0, 0), [(0, .0), (0, .07), (.10, .07), (.12, .03), (.12, 0)], 12, [IR] * 5), 'metal')]
        for a in np.linspace(0, TAU, 9)[:-1]: d = np.array([0, math.cos(a), math.sin(a)]); P.append((tube([c + d * .05, c + d * .29], [(.018, .030), (.014, .022)], 5, RB * .8), 'metal'))
    return P + [(tube([(-.70, y, .345), (.70, y, .345)], [.035, .035], 8, IR), 'metal')]
def door(sg):
    x = sg * (W + .055); P = []
    for k in range(6): y = DY[0] + .02 + (k + .5) * .13; P += [(plank((x, y, .60), (x, y, 1.40), .126, .035, (sg, 0, 0), RB * rr.uniform(.9, 1.1), 3, .006, seed=k + 40), 'wood')]
    for a, b, w in (((x, DY[0] + .055, 1.36), (x, DY[0] + .055, 2.30), .11), ((x, DY[1] - .055, 1.36), (x, DY[1] - .055, 2.30), .11), ((x, DY[0] + .112, 2.27), (x, DY[1] - .112, 2.27), .09), ((x, DY[0] + .112, 1.40), (x, DY[1] - .112, 1.40), .09)): P.append((plank(a, b, w, .042, (sg, 0, 0), CR, 3, .008), 'plaster'))
    P += [(turned((x + sg * .02, DY[0] + .13, 1.18), (sg, 0, 0), [(0, .03), (.012, .034), (.02, .022), (.045, .022), (.05, 0)], 12, [BR] * 5), 'metal'), (tube([(x + sg * .05, DY[0] + .13, 1.18), (x + sg * .055, DY[0] + .13, 1.02)], [.013, .017], 7, BR), 'metal')]; q = lambda u, v, o: (x + sg * o, DY[0] + .11 + .60 * u, 1.44 + .79 * v)
    return P + [(facing(sheet(lambda u, v: q(u, v, .0), 5, 5, lambda u, v: LP(WARM * (.42 + .72 * v ** 1.4) * (1 - .4 * (2 * u - 1) ** 2))), (sg, 0, 0)), 'lamp'), (facing(sheet(lambda u, v: q(u, v, -.004), 5, 5, LP([.5, .33, .18])), (-sg, 0, 0)), 'lamp')]
def model(name, parts, piv=(0, 0, 0), par=None, ao=.45, floor=.42):
    piv = np.array(piv, float); out = []
    for lampy in (False, True):
        PP = [q for q in parts if (q[1] == 'lamp') == lampy]
        if not PP: continue
        V, F, U, C, M, mats = [], [], [], [], [], []; k = 0
        for (v, f, u, c), m in PP:
            if m not in mats: mats.append(m)
            f, u = outward(v, f, u)
            for q, w in zip(f, u): n = 3 if len(q) == 3 or q[2] == q[3] else 4; F.append(tuple(int(i) + k for i in q[:n])); U.append(w[:n]); M.append(mats.index(m))
            V.append(np.asarray(v) - piv); C.append(np.broadcast_to(c, (len(v), 3))); k += len(v)
        first = not out; o = mesh_obj(name if first else name + '_light', np.concatenate(V), F, np.concatenate(C), smooth=True); o.data.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(U).ravel().astype(np.float32)); [o.data.materials.append(tex_material(m)) for m in mats]; o.data.polygons.foreach_set('material_index', M)
        if first: o.location = piv if par is None else piv - par['piv']; o.parent = par and par['o']; o['piv'] = piv.tolist()
        else: o.parent = out[0]
        out.append(o); lampy or TODO.append((o, ao, floor))
    return dict(o=out[0], piv=piv)
if __name__ == '__main__':
    reset(); TODO = []; R = model('nine', B + LAMP); K_ = dict(par=R)
    model('door', door(1), (W + .055, (DY[0] + DY[1]) / 2, .60), **K_); model('door2', door(-1), (-W - .055, (DY[0] + DY[1]) / 2, .60), **K_); model('wheels_a', wheels(-1.0), (0, -1.0, .345), **K_); model('wheels_b', wheels(1.0), (0, 1.0, .345), **K_)
    def eye(p): a = math.acos(min(1, max(-1, -p[1]))); return LP([.16, .10, .12]) if a < .26 else LP(np.array([1.02, 1.32, 1.90]) * (1.0 - .30 * min(1, max(0, a - .3) / .7))) if a < .98 else LP([.8, .6, .6])
    model('lamp_glow', [(flip(ball(EY, .206, eye, 26, 22, half=(0, 2.0))), 'lamp')], EY, **K_); model('lamp_lid', [(flip(ball(EY, .222, RB * .9, 24, 9, rotm(-2.004, 0, 0), (0, 1.46))), 'felt'), (tube([EY + rotm(-2.004, 0, 0) @ np.array([math.sin(1.46) * math.cos(a), -math.cos(1.46), math.sin(1.46) * math.sin(a)]) * .224 for a in np.linspace(0, TAU, 25)], [.007] * 25, 5, BR), 'metal')], EY, ao=.05, **K_)
    BL = np.array([0, -2.36, 2.99]); A2 = [(tube([(0, -2.28, 2.66), (0, -2.30, 2.96), (0, -2.36, 3.02)], [.016, .014, .012], 6, IR), 'metal')]; model('hook', A2, **K_); model('bell', [(turned(BL, (0, 0, -1), [(0, .012), (.012, .040), (.04, .058), (.09, .070), (.125, .098), (.13, .104), (.122, .092), (.09, .062)], 20, [BR * 1.1] * 8), 'metal'), (ball(BL - [0, 0, .128], .022, IR, 8, 6), 'metal')], BL, **K_)
    PB = np.array([0, .30, 2.95]); model('pole', [(turned(PB, (0, 0, 1), [(0, .09), (.03, .09), (.05, .05), (.12, .045), (.12, 0)], 14, [IR] * 5), 'metal'), (tube([PB + [0, 0, .10], PB + [0, 1.2, .55], PB + [0, 2.5, .98]], [.024, .019, .014], 7, IR * 1.2), 'metal'), (turned(PB + [-.03, 2.52, .99], (1, 0, 0), [(0, .0), (0, .06), (.02, .045), (.04, .045), (.06, .06), (.06, 0)], 12, [BR] * 6), 'metal')], PB, **K_)
    BLU = [(facing(sheet(lambda u, v: end(s * .60 + math.cos(u * TAU) * .13 * v, -1, .028, .845 + math.sin(u * TAU) * .085 * v), 17, 3, lambda u, v: LP(np.array([1.0, .42, .80]) * (1 - .55 * v))), (0, -1, 0)), 'lamp') for s in (-1, 1)]; model('blush', BLU, **K_)
    for o, ao, fl in TODO: bake_ao(o, ao, fl)
    export_glb([R['o']], os.path.join(ASSETS, 'people', 'nine.glb')); print('TRIS', sum(len(o.data.loop_triangles) or (o.data.calc_loop_triangles() or len(o.data.loop_triangles)) for o in bpy.data.objects if o.type == 'MESH'))
    if len(sys.argv) > 1: O = sys.argv[1]; studio((-3.4, -7.4, 2.4), (0, -.4, 1.35), 50, 900, 700, f'{O}/nine_a.png', 8); studio((6.2, -3.2, 2.0), (0, 0, 1.4), 45, 900, 600, f'{O}/nine_b.png', 8); studio((.7, -4.6, 1.35), (0, -2.5, 1.35), 60, 700, 700, f'{O}/nine_c.png', 8)
