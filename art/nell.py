"""Nell Vale, fifteen. Roomy cornflower coat with a hood, lining repaired in orange thread."""
from sculpt import *
from scipy.interpolate import PchipInterpolator as Pchip, LinearNDInterpolator
import face
SKIN, BLUSH = hexc('#d9a27e'), hexc('#cf7f68')
COAT, COATD = hexc('#6f92d6'), hexc('#5273b4'); LINING, LINE2 = hexc('#e9c98e'), hexc('#d9a878'); ORANGE = hexc('#ee7a2c'); SHIRT = hexc('#fff3da')
HAIR, HAIRL = hexc('#5b3527'), hexc('#9a5a3a'); TROUS, SHOE, RUB = hexc('#7a4a5c'), hexc('#fff3da'), hexc('#f3b77d')
LEATH, BRASS = hexc('#8a5437'), hexc('#d9a441')

def build():
    P = Puppet('nell'); B = P.bone
    B('root', (0, 0, 0)); B('hips', (0, 0, .70), 'root'); B('spine', (0, .005, .80), 'hips'); B('chest', (0, .01, .95), 'spine')
    B('neck', (0, .015, 1.12), 'chest'); B('head', (0, .01, 1.17), 'neck')
    HC = np.array([0, -.002, 1.295])
    for s, n in ((1, 'L'), (-1, 'R')):
        B('uarm' + n, (s * .125, .012, 1.055), 'chest'); B('farm' + n, (s * .172, .012, .865), 'uarm' + n); B('hand' + n, (s * .205, -.004, .675), 'farm' + n)
        B('thigh' + n, (s * .068, 0, .68), 'hips'); B('shin' + n, (s * .07, -.004, .37), 'thigh' + n); B('foot' + n, (s * .072, .006, .075), 'shin' + n)
        B('coF' + n, (s * .10, -.10, .76), 'hips'); B('coS' + n, (s * .15, 0, .76), 'hips'); B('coB' + n, (s * .09, .10, .76), 'hips')
    B('tail', (0, .098, 1.428), 'head'); B('tail2', (0, .195, 1.43), 'tail'); B('fringe', (0, -.12, 1.42), 'head'); B('hood', (0, .11, 1.12), 'chest')
    B('satchel', (.17, .02, .80), 'hips'); B('hang', (-.196, -.03, .76), 'hips'); B('grip', (-.215, -.03, .60), 'handR'); face.bones(B)

    # ---- head: the face is its own piece of work (face.py). this is the back of the skull, the ears and the neck
    h = Clay(); h.add(ell(HC + [0, .037, .040], (.113, .102, .106)), SKIN)
    for s in (1, -1): h.add(ell(HC + [s * .106, .014, -.012], (.012, .020, .030), rotm(0, 0, s * .4)), mix(SKIN, BLUSH, .35), .012)
    v, f, c = h.mesh(HC - [.17, .17, .15], HC + [.17, .17, .18], .0068, 900); P.add((v, f, uv_box(v, f, 3), c), 'plaster', 'head')
    zz = np.array([1.055, 1.085, 1.110, 1.130, 1.146, 1.158, 1.168, 1.176, 1.184, 1.192, 1.202, 1.212, 1.224, 1.250]); P.add(tube([(0, .015 - .004 * (z - 1.05) / .16, z) for z in zz], np.interp(zz, (1.055, 1.10, 1.15, 1.176, 1.192, 1.212, 1.224, 1.250), (.060, .0445, .0408, .0418, .0448, .0535, .0585, .0620)), 16, np.array([SKIN * (1 - .06 * (z > 1.15)) for z in zz]) * [1.06, 1.03, 1.0], (3, 3), ex=(1, 0, 0)), 'plaster', P.seg_w([('neck', (0, .015, 1.10), (0, .015, 1.15)), ('head', (0, .0, 1.23), HC + [0, 0, .05])], 6))
    face.build(P, HAIR, HAIRL)

    # ---- hair: chunky locks, bob to the jaw, a stubby tail tied in orange
    hr = Clay(); top = HC + np.array([0, .02, .045])
    hr.add(ell(top, (.139, .142, .13)), HAIR)
    for c_, r_ in face.OPENING: hr.cut(ell(HC + c_, r_), .012, HAIR * .7)
    rng = np.random.default_rng(12)
    for i in range(30):                                           # side and back locks
        a = math.radians(-123 + 246 * i / 29) + float(np.clip(rng.normal(0, .04), -.026, .026)); d = np.array([math.sin(a), math.cos(a), 0]); L0 = .128 - .05 * max(0, math.cos(a)) + rng.uniform(-.022, .026)
        p0 = top + d * [.10, .10, 0] + [0, 0, .05]; p1 = top + d * [.142, .145, 0] + [0, 0, -.03]; p2 = top + d * [.146, .15, 0] + [0, 0, -.03 - L0 * .55]; fl = rng.uniform(.17, .20); p3 = top + d * [fl, fl + .006, 0] + [rng.normal(0, .02), 0, -.03 - L0 + rng.uniform(0, .018)]
        hr.add(path([p0, p1, p2, p3], [.024, .027, .023, .006]), mix(HAIR, HAIRL, .10 + .62 * rng.uniform(0, .55)), .011)
    for x, w, dz in ((-.088, .023, -.012), (-.055, .025, .0), (-.02, .026, .008), (.016, .022, .016), (.048, .024, .006), (.082, .023, -.01)):  # fringe
        b_ = 1 - .16 * (x / .088) ** 2; hr.add(path([HC + [x * .5, -.050, .150], HC + [x * .92, -.103 * b_, .112 + dz], HC + [x * 1.04 + .003, -.116 * b_, .083 + dz], HC + [x * 1.10 + .007, -.115 * b_, .056 + dz]], [w, w * .85, w * .60, .004]), mix(HAIR, HAIRL, rng.uniform(.1, .6)), .009)
    for s in (1, -1):                                             # a lock at each temple, falling past her cheek
        hr.add(path([HC + [s * .080, -.066, .100], HC + [s * .099, -.076, .045], HC + [s * .101, -.073, -.015], HC + [s * .096, -.074, -.070 - .012 * s]], [.016, .0145, .0125, .003]), mix(HAIR, HAIRL, .38 - .1 * s), .008)
    v, f, c = hr.mesh(HC - [.21, .21, .24], HC + [.21, .22, .22], .0070, 5000)
    P.add((v, f, uv_flow(v, f, lambda q: np.c_[(q - HC)[:, :2] / np.linalg.norm((q - HC)[:, :2], axis=1)[:, None] * .5 * np.clip((HC[2] - .045 - q[:, 2]) / .05, 0, 1)[:, None], -np.ones(len(q))], np.arctan2(v[:, 0], -(v[:, 1] - HC[1])), 4, 4.6, 3.2, lambda q, n: ((q - HC)[:, :2] * n[:, :2]).sum(1) < -.25 * np.linalg.norm((q - HC)[:, :2], axis=1)), c), 'hair', 'head')
    tl = Clay(); tc = np.array([0, .134, 1.432])                    # it grows out of the crown: the first length of it is inside the bob
    tl.add(cap(tc + [0, -.050, -.010], tc + [0, .012, 0], .040, .025), mix(HAIR, HAIRL, .3))
    for i in range(9):
        a = TAU * i / 9; tl.add(path([tc, tc + [math.cos(a) * .032, .04, math.sin(a) * .03 + .012], tc + [math.cos(a) * .058, .082, math.sin(a) * .046 - .004], tc + [math.cos(a) * .072, .112, math.sin(a) * .05 - .045]], [.021, .024, .019, .003]), mix(HAIR, HAIRL, rng.uniform(.2, .8)), .01)
    assert np.max(hr.eval(tc + np.array([[0, -.05, -.01]]))) < 0, 'her ponytail has come off'
    v, f, c = tl.mesh(tc - [.12, .05, .15], tc + [.12, .16, .11], .008, 800)
    P.add((v, f, uv_flow(v, f, lambda q: np.tile([0, 1., -.55], (len(q), 1)), np.arctan2(v[:, 0] - tc[0], v[:, 2] - tc[2]), 1, 4.6, 3.2), c), 'hair', P.seg_w([('tail', tc, tc + [0, .03, .01]), ('tail2', tc + [0, .06, 0], tc + [0, .1, -.05])], 3))
    rr_ = np.linspace(.085, 0, 171)
    def round_(a, y, h=0.): d = np.array([math.cos(a), 0, math.sin(a)]); e_ = tl.eval(tc + [0, y, 0] + rr_[:, None] * d); return tc + [0, y, 0] + d * (rr_[np.argmax(e_ < 0)] + h)          # a point on the ponytail
    P.add(tube([round_(a, .017, .0022) for a in np.linspace(0, TAU + .3, 20)], [(.0100, .0052)] * 20, 6, ORANGE, capA=False, capB=False, ex=(0, 1, 0)), 'felt', 'tail')
    kn = round_(math.pi / 2, .017, .0085); P.add(ball(kn, (.0125, .0105, .0095), ORANGE * .92, 9, 6), 'felt', 'tail')
    for s in (1, -1):                                             # a bow with two real loops and two tails, tied on top of it
        lp_ = [kn + [s * (.004 + .070 * math.sin(q * .5) ** 2), -.002, .026 * math.sin(q) + .030 * math.sin(q * .5) ** 2] for q in np.linspace(0, TAU, 13)]
        P.add(tube(lp_, [(.0035, .011)] * 13, 6, ORANGE), 'felt', 'tail')
        P.add(tube([kn + [s * .003, .004, 0]] + [round_(math.pi / 2 - s * q, y, .0045) for q, y in ((.20, .034), (.42, .050), (.58, .068), (.66, .086))], [(.0065, .0025), (.0075, .0026), (.0085, .0026), (.0095, .0026), (.0105, .0024)], 6, ORANGE * .85, ex=(1, 0, 0)), 'felt', lambda q: (lambda k: {'tail': 1 - k, 'tail2': k})(np.clip((q[:, 1] - tc[1] - .035) / .05, 0, 1)))

    # ---- coat. u runs round from the front opening; v from collar to hem
    zs = np.array([1.135, 1.09, 1.02, .93, .82, .70, .56, .435]); ax_ = np.array([.062, .135, .152, .152, .16, .184, .215, .243]); ay = np.array([.066, .095, .113, .117, .126, .152, .185, .212])
    def surf(u, v, off=0.):
        z = np.interp(v, np.linspace(0, 1, 8), zs); a_ = np.interp(v, np.linspace(0, 1, 8), ax_); b_ = np.interp(v, np.linspace(0, 1, 8), ay)
        g = .10 + .28 * max(0, v - .42); th = g + (TAU - 2 * g) * u; fl = max(0, v - .4) / .6
        k = 1 + fl * (.055 * math.sin(th * 7 + .6) + .03 * math.sin(th * 11 + 2)) + .012 * math.sin(th * 5 + v * 14)
        return np.array([math.sin(th) * (a_ * k + off), .006 - math.cos(th) * (b_ * k + off), z + .006 * math.sin(th * 7) * fl])
    waist = lambda v: None
    def coat_w(vv):
        z = vv[:, 2]; low = np.clip((.80 - z) / .16, 0, 1); up = 1 - low; o = {}
        t = np.clip((z - .80) / .20, 0, 1); o['hips'] = up * (1 - t) * .5; o['spine'] = up * (1 - np.abs(2 * t - 1)) + up * (1 - t) * .5; o['chest'] = up * np.clip(2 * t - 1, 0, 1)
        th = np.arctan2(vv[:, 0], -vv[:, 1])                        # 0 = front
        for n, a in (('coFL', .7), ('coSL', math.pi / 2), ('coBL', 2.5), ('coBR', -2.5), ('coSR', -math.pi / 2), ('coFR', -.7)):
            d = np.abs(np.angle(np.exp(1j * (th - a)))); o[n] = low * np.exp(-(d / .55) ** 2)
        T = sum(o.values()); return {k: x / T for k, x in o.items()}
    cc = lambda u, v: mix(COAT, COATD, .5 * (.5 + .5 * math.sin((u * 7.2) * TAU + .3)) * max(0, v - .3) + .45 * (v > .955)) * (1.04 - .12 * v)
    P.add(flip(sheet(lambda u, v: surf(u, v), 45, 19, cc, (7, 6))), 'canvas', coat_w)
    v, f, u, c = sheet(lambda u, v: surf(u, .12 + .88 * v, -.0065), 40, 14, lambda u, v: mix(LINING, LINE2, .5 + .5 * math.sin(u * 60)), (6, 6)); P.add((v, f, u, c), 'canvas', coat_w)
    hem = [surf(u, 1.0, 0) + [0, 0, -.001] for u in np.linspace(0, 1, 60)]; P.add(tube(hem, [.0052] * 60, 5, COATD), 'canvas', coat_w)
    P.add(stitches([surf(u, .955, .003) for u in np.linspace(.01, .99, 70)], 52, .015, .0021, ORANGE, seed=1), 'felt', coat_w)
    for e in (0, 1):
        ed = [surf(e, v, .001) for v in np.linspace(.02, 1, 26)]; P.add(tube(ed, [.0055] * 26, 5, COATD), 'canvas', coat_w)
        P.add(stitches([surf(.018 if e == 0 else .982, v, .003) for v in np.linspace(.12, .95, 24)], 20, .014, .002, ORANGE, seed=2 + e), 'felt', coat_w)
    # a proper mend: butter patch low on the back, crossed in orange
    pu, pv = .59, .80
    P.add(flip(sheet(lambda u, v: surf(pu + (u - .5) * .10, pv + (v - .5) * .17, .0045), 7, 6, mix(LINING, hexc('#C87591'), .55), (.6, .6))), 'knit', coat_w)
    bd = [surf(pu + dx * .05, pv + dy * .085, .006) for dx, dy in [(-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1)]]
    P.add(stitches(bd, 26, .02, .0026, ORANGE, side=lambda q: q - surf(pu, pv, .006), jitter=.3, seed=5), 'felt', coat_w)
    sz = [.692, .70, .74, .80, .90, 1.00, 1.045, 1.075, 1.092, 1.101, 1.103, 1.092]; def_ = lambda *r: np.array(r)                 # and something on underneath it
    P.add(tube([(0, .006 + .007 * (z > 1.06), z) for z in sz], np.c_[def_(.140, .143, .138, .132, .132, .130, .116, .086, .062, .0545, .0505, .046), def_(.106, .109, .104, .100, .100, .092, .080, .068, .058, .0530, .0490, .045)], 18, np.array([SHIRT * (.86 if i in (0, 9, 10, 11) else 1) for i in range(12)]), (6, 6), capA=False, capB=False, ex=(1, 0, 0)), 'canvas', lambda q: (lambda t: {'hips': np.clip(1 - 2 * t, 0, 1), 'spine': 1 - np.abs(2 * t - 1), 'chest': np.clip(2 * t - 1, 0, 1)})(np.clip((q[:, 2] - .74) / .24, 0, 1)))
    for s in (0, 1):                                                # patch pockets
        cu = .215 if s == 0 else .785
        P.add(flip(sheet(lambda u, v: surf(cu + (u - .5) * .125, .67 + (v - .5) * .19, .004 + .008 * math.sin(math.pi * u) * (1.2 - v)), 7, 6, COAT * .90, (.9, .9))), 'canvas', coat_w)
        P.add(tube([surf(cu + (u - .5) * .132, .575 + .010 * (2 * u - 1) ** 2, .0055 - .0025 * (2 * u - 1) ** 4) for u in np.linspace(0, 1, 9)], [(.004, .002)] + [(.010, .0042)] * 7 + [(.004, .002)], 6, COATD, ex=(0, 0, 1)), 'canvas', coat_w)
    v_of = lambda z: float(np.interp(-z, -zs, np.linspace(0, 1, 8)))
    for z in (1.094, 1.047, .912):                                  # toggles, each in two loops of cord. the strap crosses between the second and the third
        vz = v_of(z); m_ = (surf(0, vz, .006) + surf(1, vz, .006)) / 2 + [0, -.0075, 0]; hw_ = max(.019, abs(surf(0, vz)[0]) + .007)
        P.add(tube([m_ + [x * hw_, 0, 0] for x in (-1, -.86, -.4, 0, .4, .86, 1)], [.0036, .0054, .0068, .0072, .0068, .0054, .0036], 8, hexc('#b98650')), 'wood', coat_w)
        for e, s in ((0, 1), (1, -1)):
            an_ = surf(e + s * .034, vz, .0035); ed = surf(e + s * .006, vz, .0095); up_ = np.array([0, 0, .0052])
            P.add(tube([an_, mix(an_, ed, .35) + up_ * .7, ed + up_ * .8, m_ + [s * .0045, .0045, .0030], m_ + [s * .0045, .0045, -.0030], ed - up_ * .8, mix(an_, ed, .35) - up_ * .7, an_], [.0020] * 8, 5, ORANGE), 'felt', coat_w)
            P.add(tube([an_ + [0, -.0012, t] for t in (-.0062, 0, .0062)], [.0016, .0023, .0016], 5, ORANGE * .88), 'felt', coat_w)          # and a stitch across the end of it
        P.add(tube([m_ + [.0008 * math.sin(3 * a), -math.cos(a) * .0083, math.sin(a) * .0083] for a in np.linspace(0, TAU + .3, 12)], [.0021] * 12, 5, ORANGE * .95, capA=False, capB=False), 'felt', coat_w)
    # hood lying on the back, lining outward, visibly mended: this is what we follow for the whole game.
    # one pouch: the lining runs from her neck out to the rim, the blue goes back under from there, and both ends come round over her shoulders and meet at the top toggle
    TH = (0, .8, 1.35, 1.75, 2.1, 2.45, 2.75, 2.95); K = lambda *y: Pchip(TH, y)
    rx, ry, rz, rc = K(.188, .190, .190, .180, .150, .112, .080, .062), K(.223, .222, .208, .172, .124, .092, .078, .071), K(1.070, 1.077, 1.092, 1.099, 1.099, 1.110, 1.124, 1.133), K(.022, .022, .021, .018, .012, .008, .006, .006)
    nx, ny, nz = K(.056, .056, .056, .056, .057, .058, .060, .060), K(.060, .060, .059, .059, .061, .064, .066, .067), K(1.164, 1.163, 1.160, 1.157, 1.151, 1.145, 1.140, 1.137); dr, tk = K(.120, .112, .078, .052, .036, .024, .015, .010), K(.48, .52, .64, .73, .83, .90, .94, .96)
    tu = lambda u: -2.95 + 5.9 * u
    def rim_(th): a = abs(th); return np.array([math.sin(th) * rx(a), rc(a) + math.cos(th) * ry(a), rz(a) + .007 * math.sin(th * 5) * max(0, 1 - a / 2.4)])
    def hoodin(u, v):
        th = tu(u); a = abs(th); n_ = np.array([math.sin(th) * nx(a), .008 + math.cos(th) * ny(a), nz(a)]); b = math.sin(math.pi * v)
        return mix(n_, rim_(th), v) + [0, 0, -.048 * max(0, math.cos(th)) ** 3 * b + .020 * math.exp(-((a - 1.85) / .55) ** 2) * b + .003 * math.sin(th * 9) * b]
    def hood(u, w):
        th = tu(u); a = abs(th); R0 = rim_(th); c_ = np.array([0, rc(a), 0]); d = (R0 - c_) * [1, 1, 0]; A = c_ + d * tk(a) + [0, 0, R0[2] - dr(a)]; C = c_ + d * (1.07 + .03 * math.sin(th * 6)) + [0, 0, R0[2] - dr(a) * .72]
        return (1 - w) ** 2 * R0 + 2 * w * (1 - w) * C + w * w * A
    hw = P.seg_w([('chest', (0, .02, 1.02), (0, .02, 1.10)), ('hood', (0, .12, 1.10), (0, .20, 1.03))], 3)
    P.add(sheet(hood, 41, 8, lambda u, v: mix(COAT, COATD, .5 + .5 * math.sin(u * 40)) * (1 - .15 * v), (4, 1.6)), 'canvas', hw)
    v, f, u, c = sheet(hoodin, 41, 8, lambda u, v: mix(LINING, LINE2, .5 + .5 * math.sin(u * 60)), (4, 1.6)); P.add((v, f, u, c), 'canvas', hw)
    P.add(flip(sheet(lambda u, v: mix(hoodin(u, 0), np.array([.0475 * math.sin(tu(u)), .012 + .0465 * math.cos(tu(u)), 1.096]), v), 41, 3, lambda u, v: LINE2 * (.92 - .30 * v), (2, .5))), 'canvas', hw)        # and down inside, against her neck
    uu = np.linspace(0, 1, 44); rim = [hoodin(u, 1.) for u in uu]; tuck = lambda p: [p + [-np.sign(p[0]) * .004, .016, -.016], p + [-np.sign(p[0]) * .003, .006, -.005]]
    P.add(tube(tuck(rim[0]) + rim + tuck(rim[-1])[::-1], np.r_[.0030, .0050, .0092 - .0035 * np.abs(2 * uu - 1) ** 4, .0050, .0030], 6, COATD), 'canvas', hw)          # its ends turn in and go down behind the top toggle
    P.add(stitches([hoodin(u, .80) + [0, .0, .0025] for u in np.linspace(.08, .92, 90)], 31, .0165, .0026, ORANGE, seed=8, jitter=.18), 'felt', hw)
    mend = [hoodin(.52 + .11 * (t - .5) + .008 * math.sin(t * 9), .18 + .58 * t) + [0, .001, .004] for t in np.linspace(0, 1, 14)]
    P.add(stitches(mend, 11, .03, .003, ORANGE, side=lambda q: (1, .0, .15), jitter=.35, seed=9), 'felt', hw)

    # ---- arms, cuffs, hands
    for s, n in ((1, 'L'), (-1, 'R')):
        sh, el, wr = np.array([s * .112, .012, 1.065]), np.array([s * .172, .012, .865]), np.array([s * .203, -.003, .69])
        aw = P.seg_w([('chest', (s * .05, .01, 1.06), (s * .095, .01, 1.065)), ('uarm' + n, sh, el), ('farm' + n, el, wr)], 7)
        pts = [sh + [-s * .02, 0, .012], sh, mix(sh, el, .35), mix(sh, el, .7), el, mix(el, wr, .3), mix(el, wr, .65), wr]; rr = np.array([.045, .062, .064, .061, .061, .06, .062, .064])
        rr = np.repeat(rr, 2)[:15]; pp = np.array([[np.interp(t, np.linspace(0, 1, 8), np.array(pts)[:, k]) for k in range(3)] for t in np.linspace(0, 1, 15)]); rr = rr * (1 + .05 * np.sin(np.arange(15) * 2.3)); pp[-1] = mix(wr, el, .13); pp[-2] = mix(wr, el, .19); rr[-2:] = .061, .056
        P.add(tube(pp, rr, 11, np.array([mix(COAT, COATD, .5 * (i % 2)) for i in range(15)]), (6, 6), capB=False), 'canvas', aw)
        d = (wr - el) / np.linalg.norm(wr - el)
        P.add(turned(wr, d, [(-.030, .058), (-.038, .064), (-.034, .0725), (-.004, .074), (.002, .068), (-.004, .062), (-.024, .056), (-.030, .0)], 14, [LINING * .8, LINING, LINING, LINING, LINING * .95, LINE2 * .72, LINE2 * .42, LINE2 * .3], (7, 7)), 'canvas', 'farm' + n)
        P.add(stitches([wr - d * .012 + rotm(0, 0, 0) @ np.array([math.cos(q) * .0745, math.sin(q) * .0745, -s * 0 * math.cos(q)]) for q in np.linspace(0, TAU, 24)], 13, .016, .0024, ORANGE, seed=20 + s), 'felt', 'farm' + n)
        hd = Clay(); hc = wr + d * .038
        hd.add(ell(hc, (.021, .032, .036)), SKIN); hd.add(cap(wr - d * .01, hc, .02, .022), SKIN, .01)
        for i, y in enumerate((-.024, -.008, .008, .022)):
            L1 = (.030, .036, .034, .026)[i]; a = hc + [0, y, -.026]; hd.add(path([a, a + [s * .004, y * .1, -L1 * .6], a + [-s * .010, y * .1, -L1 * 1.15]], [.0098, .0092, .0076]), mix(SKIN, BLUSH, .25), .006)
        hd.add(path([hc + [0, -.024, .012], hc + [-s * .008, -.045, -.008], hc + [-s * .013, -.047, -.028]], [.012, .0105, .0085]), mix(SKIN, BLUSH, .2), .008)
        v, f, c = hd.mesh(hc - [.05, .08, .11], hc + [.05, .06, .07], .0052, 620); P.add((v, f, uv_box(v, f, 3), c), 'plaster', 'hand' + n)
        # legs
        hp, kn, an = np.array([s * .066, .004, .73]), np.array([s * .07, -.004, .37]), np.array([s * .072, .004, .105])
        lw = P.seg_w([('hips', hp + [0, 0, .06], hp), ('thigh' + n, hp - [0, 0, .05], kn), ('shin' + n, kn, an)], 7)
        t = np.linspace(0, 1, 11); lp = np.array([np.interp(t, (0, .56, 1), (hp[k], kn[k], an[k] + (.05 if k == 2 else 0))) for k in range(3)]).T; lr = np.interp(t, (0, .3, .56, .75, 1), (.074, .068, .054, .055, .05)) * (1 + .03 * np.sin(np.arange(11) * 2.1))
        P.add(tube(lp, lr, 10, TROUS, (8, 3)), 'canvas', lw)
        P.add(tube([an + [0, 0, .035], an + [0, 0, .037], an + [0, 0, .068], an + [0, 0, .07]], [.045, .059, .060, .05], 11, TROUS * 1.35, (7, 7)), 'canvas', 'shin' + n)
        P.add(tube([an + [0, .0, z] for z in (-.045, -.02, -.005, .008, .02, .045)], [.036, .034, .034, .034, .034, .036], 9, np.array([hexc('#f0dcb4'), hexc('#f0dcb4'), hexc('#C87591'), hexc('#f0dcb4'), hexc('#C87591'), hexc('#f0dcb4')]), (6, 6)), 'knit', P.seg_w([('shin' + n, an + [0, 0, .02], an + [0, 0, .05]), ('foot' + n, an - [0, 0, .04], an - [0, 0, .01])], 4))
        # canvas plimsolls: an upper you can get a foot into, a flat gum sole, a rubber toe, and laces that go somewhere
        fx = s * .076; up = Clay(); up.add(ell((fx, .014, .048), (.0400, .049, .050)), SHOE); up.add(cap((fx, .008, .056), (fx, .008, .082), .0385, .0365), SHOE, .014); up.add(ell((fx + s * .004, -.062, .034), (.0420, .078, .033)), SHOE, .03)
        up.add(cap((fx, -.018, .066), (fx + s * .003, -.080, .040), .028, .025), SHOE, .022); up.cut(rbox((fx, 0, .1365), (.2, .3, .05), .002), .003); up.cut(rbox((fx, 0, -.035), (.2, .3, .05), .002), .003)
        v, f, c = up.mesh((fx - .07, -.17, .0), (fx + .07, .09, .12), .0062, 760); P.add((v, f, uv_flow(v, f, lambda q: np.tile([0, .35, -1.], (len(q), 1)), np.arctan2(v[:, 0] - fx, -(v[:, 1] + .03)), 2, 7, 7), c), 'canvas', 'foot' + n)
        def edge(q, k=1.):
            y = -.041 + .1055 * math.cos(q); return np.array([fx + s * .0045 * np.clip(-y / .1, -.3, 1) + math.copysign(abs(math.sin(q)) ** .72, math.sin(q)) * np.interp(y, [-.147, -.085, -.02, .03, .065], [.040, .0470, .0415, .0390, .0375]) * k, -.041 + (y + .041) * (1 - (1 - k) * .45), 0.])
        SL = [(.0, .0), (.93, .0), (.985, .0035), (.995, .0150), (.965, .0185), (.0, .0190)]
        P.add(sheet(lambda u, w: edge(u * TAU, SL[round(w * 5)][0]) + [0, 0, SL[round(w * 5)][1]], 26, 6, lambda u, w: RUB * (.7, .75, .95, 1.05, 1.1, 1.0)[round(w * 5)], (3, .5), closed=True), 'plaster', 'foot' + n)
        P.add(tube([edge(math.pi + q, .925) + [0, .0015, .0245 + .0035 * math.cos(q)] for q in np.linspace(-1.22, 1.22, 15)], [(.003, .002)] + [(.0100, .0046)] * 13 + [(.003, .002)], 6, hexc('#fbe3bd'), (6, 6), ex=(0, 0, 1)), 'plaster', 'foot' + n)
        P.add(tube([(fx + math.cos(q) * .0365, .008 + math.sin(q) * .0365, .0850 + .004 * math.sin(q)) for q in np.linspace(0, TAU + .3, 18)], [.0046] * 18, 6, SHOE * .90, (6, 6), capA=False, capB=False), 'canvas', 'foot' + n)
        zz_ = np.linspace(.13, .02, 111)
        def on(x, y, h=.0018): e_ = up.eval(np.array([[fx + x, y, z] for z in zz_])); return np.array([fx + x, y, zz_[np.argmax(e_ < 0)] + h])
        P.add(tube([on(0, -.056, -.001), on(0, -.042, .001), (fx, -.0365, .092), (fx, -.0400, .104)], [(.015, .003), (.0165, .0032), (.0175, .0032), (.0145, .0024)], 8, SHOE * .96, (6, 6), ex=(1, 0, 0)), 'canvas', 'foot' + n)
        ly = (-.046, -.058, -.070, -.082)
        for i in range(3):
            for m in (1, -1): P.add(tube([on(m * .0165 * (1 - 2 * t), mix(ly[i], ly[i + 1], t), .0022 + .0012 * (m > 0) * math.sin(math.pi * t)) for t in np.linspace(0, 1, 5)], [.0022] * 5, 5, ORANGE * (1 if m > 0 else .9)), 'felt', 'foot' + n)
        P.add(tube([on(x, ly[3]) for x in np.linspace(-.0165, .0165, 5)], [.0022] * 5, 5, ORANGE * .95), 'felt', 'foot' + n)
        kn_ = on(0, -.046, .0065); P.add(ball(kn_, (.0042, .0038, .0034), ORANGE * .92, 6, 4), 'felt', 'foot' + n)
        for m in (1, -1):
            P.add(tube([kn_ + np.array(q) * [m, 1, 1] for q in ((0, 0, 0), (.012, -.006, .007), (.024, -.007, .003), (.028, .000, -.004), (.020, .004, -.002), (.009, .002, .002), (0, 0, 0))], [.0021] * 7, 5, ORANGE), 'felt', 'foot' + n)
            P.add(tube([kn_, kn_ + [m * .009, -.010, .001], kn_ + [m * .017, -.021, -.010]], [.0020, .0020, .0024], 5, ORANGE * .92), 'felt', 'foot' + n)

    # ---- satchel and strap
    sw = 'satchel'; c0 = np.array([.232, .02, .615])
    b = Clay(); b.add(rbox(c0, (.036, .118, .088), .020), LEATH); b.add(ell(c0 + [.016, 0, -.03], (.036, .10, .058)), LEATH * .92, .03)
    v, f, c = b.mesh(c0 - [.09, .17, .14], c0 + [.1, .17, .14], .009, 760); P.add((v, f, uv_box(v, f, 4), c), 'felt', sw)
    rr_ = np.linspace(.16, .01, 151)
    def lies(y, a, h): d = np.array([math.cos(a), 0, math.sin(a)]); o = c0 + [0, y * .84, .01]; e_ = b.eval(o + rr_[:, None] * d); return o + d * (rr_[np.argmax(e_ < 0)] + h) + [0, y * .16, 0]          # a point lying h off the bag, a round it from the front (0) over the top (pi/2)
    A1 = math.radians(118); flap = lambda u, w, h: lies((u - .5) * .246, A1 + (w ** .9) * (-math.radians(21) - math.radians(13) * math.sin(math.pi * u) - A1), h)
    P.add(flip(sheet(lambda u, w: flap(u, w, .0068), 13, 13, LEATH * .82, (1, .8))), 'felt', sw); P.add(sheet(lambda u, w: flap(u, w, .0020), 13, 13, LEATH * .55, (1, .8)), 'felt', sw)          # the flap has a thickness, and lies on the bag
    rim = [flap(0, w, .0044) for w in np.linspace(0, 1, 13)] + [flap(u, 1, .0044) for u in np.linspace(0, 1, 13)[1:-1]] + [flap(1, w, .0044) for w in np.linspace(1, 0, 13)]; P.add(tube(rim, [.0034] * len(rim), 5, LEATH * .70), 'felt', sw)
    P.add(stitches([flap(u, .915, .0082) for u in np.linspace(.06, .94, 30)], 14, .012, .0019, hexc('#f0dcb4'), seed=40, jitter=.12), 'felt', sw)
    ta = np.radians([30, 18, 6, -8, -22, -36, -46]); P.add(tube([lies(0, a, .0095 if a > -.6 else .0045) for a in ta], [(.010, .0022)] + [(.0125, .0028)] * 5 + [(.010, .0022)], 6, LEATH * .52, ex=(0, 1, 0)), 'felt', sw)
    r0, r1 = lies(0, math.radians(-8), .0125), lies(0, math.radians(-30), .0125); rc_, rt_ = (r0 + r1) / 2, (r1 - r0) / np.linalg.norm(r1 - r0)
    P.add(tube([rc_ + np.array([0, 1, 0]) * math.cos(a) * .0185 + rt_ * math.sin(a) * .0165 for a in np.linspace(0, TAU + .3, 16)], [.0033] * 16, 6, BRASS, capA=False, capB=False), 'metal', sw)          # a ring through the tab, lying on it
    def on_coat(x, z, side, h=.0075):                               # side -1 front, 1 back
        vz = v_of(z); a_, b_ = np.interp(vz, np.linspace(0, 1, 8), ax_) * 1.012 + h, np.interp(vz, np.linspace(0, 1, 8), ay) * 1.012 + h; e = math.sqrt(max(.02, 1 - (x / a_) ** 2)); p = np.array([x, .006 + side * b_ * e, z]); n_ = np.array([x / a_ ** 2, side * e / b_, 0]); return p, n_ / np.linalg.norm(n_)
    # strap: from the front corner of the bag, across her, over the right shoulder under the hood, down her back, to the other corner
    fr = [on_coat(-.088 + .190 * t, 1.115 - .260 * t, -1, .0075 + .005 * max(0, 1 - 3 * t)) for t in np.linspace(0, 1, 9)]; bk = [on_coat(-.088 + .190 * t, 1.115 - .260 * t, 1, .0085) for t in np.linspace(0, 1, 9)]
    ends = [c0 + [-.016, y, .066] for y in (-.1215, .1215)]; sd = lambda s, e: [(mix(s[-1][0], e, t), mix(s[-1][1], np.array([.25, np.sign(e[1] - c0[1]), 0]), t)) for t in (.33, .66, .92)] + [(e + [0, 0, -.028], np.array([.05, np.sign(e[1] - c0[1]), 0]))]
    way = (bk + sd(bk, ends[1]))[::-1] + [(np.array([-.091, .046, 1.1255]), np.array([-.1, .1, 1])), (np.array([-.091, .012, 1.1295]), np.array([-.1, 0, 1])), (np.array([-.0895, -.022, 1.1255]), np.array([-.1, -.3, 1])), (fr[0][0] - [0, 0, .007], np.array([-.1, -.8, .6]))] + fr[1:] + sd(fr, ends[0])
    wp = np.array([q[0] for q in way]); wn = np.array([q[1] for q in way]); sm = np.r_[wp[:1], (wp[:-2] + 2 * wp[1:-1] + wp[2:]) / 4, wp[-1:]]; far = np.abs(np.arange(len(wp)) - (len(wp) - 1) / 2) > 7; wp[far] = sm[far]; T_ = np.gradient(wp, axis=0); lie = -np.cross(T_, wn); lie /= np.linalg.norm(lie, axis=1)[:, None]; lie[1:-1] = (lie[:-2] + 2 * lie[1:-1] + lie[2:]) / 4
    def sw2(vv):                                                    # it hands over from her to the bag gradually, or it folds up when she runs
        k = np.clip((.99 - vv[:, 2]) / .30, 0, 1); k = k * k * (3 - 2 * k); c = np.clip((vv[:, 2] - .84) / .16, 0, 1); return {'chest': (1 - k) * c, 'spine': (1 - k) * (1 - c) + 1e-4, 'satchel': k}
    sv, sf, su, sc = tube(wp, [(.0165, .0034)] * len(wp), 6, LEATH * .8, (7, 5), ex=lie); P.add((sv, sf, su, sc), 'felt', sw2)
    for e in ends: P.add(tube([e + [0, np.sign(e[1] - c0[1]) * .0035, -.004] + np.array([math.cos(a) * .0195, 0, math.sin(a) * .0055]) for a in np.linspace(0, TAU + .3, 14)], [.0024] * 14, 5, BRASS, capA=False, capB=False), 'metal', sw)          # and a brass loop to hold each end
    lin_ = np.array([hoodin(u, v) for u in np.linspace(0, 1, 160) for v in np.linspace(0, 1, 30)]); gap = np.nanmin(LinearNDInterpolator(lin_[:, :2], lin_[:, 2])(sv[:, :2]) - sv[:, 2]); assert gap > .004, f'the strap comes through the hood ({gap * 1000:.1f} mm)'
    # brass loop on the right hip where the knocker hangs
    P.add(tube([(-.164, -.03, .815), (-.174, -.030, .795), (-.190, -.030, .776), (-.200, -.030, .758)], [(.012, .003)] * 4, 6, LEATH * .7, ex=(0, 1, 0)), 'felt', 'hips')
    return P

if __name__ == '__main__':
    import sys
    reset(); P = build(); a = P.build(ao_dist=.16, ao_floor=.32, soft={'face_nell': .64, 'eye_nell': .35, 'plaster': .40})
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'art', 'nell.blend'))
    export_glb([a], os.path.join(ASSETS, 'people', 'nell.glb'))
    O = sys.argv[1] if len(sys.argv) > 1 else PREV
    if not os.environ.get('QUICK'):
      for i, (c, l, ln) in enumerate([((1.5, -2.6, 1.3), (0, 0, .75), 62), ((-1.0, 2.7, 1.5), (0, 0, .75), 62), ((.35, -.95, 1.38), (0, 0, 1.26), 70)]): studio(c, l, ln, 620, 900, f'{O}/nell{i}.png', 16)
