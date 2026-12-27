"""The garden crew. Bulbs, more or less: papery onion-skin heads, soft felt noses, wooden eyelids on brass
hinges polished by use, root whiskers, and cardigans somebody's sister knitted."""
from sculpt import *

CREW = {
 # name: squash (w,h), skin, skin2, nose, knit, knit2, apron, hat, lobes, belly, height of legs
 'plumb':  dict(w=1.0,  h=1.04, skin='#e0a765', skin2='#b56f4d', nose='#cf8a76', knit='#C87591', knit2='#f0d3a6', apron='#8a9b86', hat='pot',   lobes=9,  belly=1.0,  leg=1.0, seed=1),
 'haw':    dict(w=1.16, h=.86,  skin='#b9607c', skin2='#7c3f63', nose='#d68f92', knit='#5d8a80', knit2='#f0c98a', apron='#c7a585', hat='seed',  lobes=11, belly=1.18, leg=.82, seed=2),
 'tansy':  dict(w=.84,  h=1.26, skin='#ecd6a8', skin2='#a9a06a', nose='#d9a08c', knit='#c98a45', knit2='#6d4a66', apron='#7f93a8', hat='none',  lobes=7,  belly=.86, leg=1.16, seed=3),
 'dibber': dict(w=1.08, h=.95,  skin='#efe0cf', skin2='#b295b8', nose='#d8a0a8', knit='#7a6494', knit2='#e9b98a', apron='#d6c8a8', hat='cosy',  lobes=6,  belly=1.12, leg=.9, seed=4),
 'osk':    dict(w=.92,  h=1.14, skin='#d06a5a', skin2='#8a3a4c', nose='#e0a08a', knit='#d8b25e', knit2='#a8516c', apron='#9aa88a', hat='seed',  lobes=8,  belly=.94, leg=1.1, seed=5),
 'nim':    dict(w=.72,  h=.62,  skin='#f3e6cf', skin2='#c9b0d0', nose='#e6a9a0', knit='#7fb0a4', knit2='#f0c98a', apron='#d98fa0', hat='none',  lobes=6,  belly=.74, leg=.55, seed=6),
}
WOOD, BRASS = hexc('#a5714a'), hexc('#dca747')

def build(name, o):
    P = Puppet(name); B = P.bone; rng = np.random.default_rng(o['seed'])
    W, H = o['w'], o['h']; SK, SK2, NO = hexc(o['skin']), hexc(o['skin2']), hexc(o['nose']); KN, KN2, AP = hexc(o['knit']), hexc(o['knit2']), hexc(o['apron'])
    lg = .17 * o['leg']; zh = lg + .06                      # hips height
    zc = zh + .27; zn = zc + .075                           # chest, neck
    b_ = o['belly']; hw, hh = .205 * W, .40 * H; HB = zn + .015     # head base
    fy = lambda z: 0
    B('root', (0, 0, 0)); B('hips', (0, 0, zh), 'root'); B('spine', (0, 0, zh + .10), 'hips'); B('chest', (0, 0, zc - .03), 'spine'); B('head', (0, .01, zn), 'chest')
    ez = HB + hh * .47; ey = -hw * .84; ex = .075 * W
    B('jaw', (0, -hw * .35, HB + hh * .20), 'head'); B('nose', (0, -hw * .98, HB + hh * .40), 'head'); B('nose2', (0, -hw * .98 - .085, HB + hh * .33), 'nose'); B('sprout', (0, .01, HB + hh * .97), 'head'); B('sprout2', (0, .01, HB + hh * .97 + .1), 'sprout')
    for s, n in ((1, 'L'), (-1, 'R')):
        B('eye' + n, (s * ex, ey, ez), 'head'); B('lid' + n, (s * ex, ey, ez), 'head'); B('whisk' + n, (s * .035, -hw * .98, HB + hh * .27), 'head'); B('ear' + n, (s * hw * .95, .01, HB + hh * .42), 'head')
        B('uarm' + n, (s * .125 * b_, 0, zc - .01), 'chest'); B('farm' + n, (s * (.125 * b_ + .055), 0, zc - .145), 'uarm' + n); B('hand' + n, (s * (.125 * b_ + .085), -.01, zc - .275), 'farm' + n)
        B('fing' + n, (s * (.125 * b_ + .09), -.014, zc - .34), 'hand' + n)
        B('thigh' + n, (s * .065, 0, zh), 'hips'); B('shin' + n, (s * .068, 0, zh * .55), 'thigh' + n); B('foot' + n, (s * .07, 0, .05), 'shin' + n)
    # ---- the bulb
    prof_t = np.array([0, .06, .18, .34, .50, .66, .80, .90, 1.0]); prof_r = np.array([.42, .72, .95, 1.0, .93, .74, .44, .22, .10]) * hw
    def bulb(p):
        q = p - [0, .01, HB]; t = q[..., 2] / hh; a = np.arctan2(q[..., 0], -q[..., 1]) + t * .35
        r = np.interp(np.clip(t, 0, 1), prof_t, prof_r) * (1 + .035 * np.cos(a * o['lobes']) * np.sin(np.clip(t, 0, 1) * math.pi))
        rho = np.hypot(q[..., 0], q[..., 1] * 1.06); d = (rho - r) * .8
        return np.maximum(d, np.maximum(-t, t - 1) * hh * .7)
    h = Clay(); h.add(bulb, SK, .02)
    h.tint(ell((0, .01, HB + hh * 1.02), (hw * .8, hw * .8, hh * .36)), SK2, .10); h.tint(ell((0, .05, HB), (hw * 1.2, hw * 1.2, hh * .16)), SK2 * .9, .07)
    for s in (1, -1):
        h.add(ell((s * .10 * W, -hw * .74, HB + hh * .29), (.062, .05, .046)), mix(SK, NO, .55), .045)           # cheeks
        h.add(ell((s * ex, ey - .008, ez + .052), (.062, .036, .022), rotm(0, s * .22, 0)), mix(SK, SK2, .25), .03)   # brow
        h.cut(ell((s * ex, ey - .045, ez - .004), (.046, .05, .043)), .02, mix(SK, SK2, .8) * .75)
    h.add(cap((0, -hw * .82, ez + .02), (0, -hw * .99, HB + hh * .39), .03, .042), mix(SK, NO, .5), .035)          # bridge
    h.cut(ell((0, -hw * .95, HB + hh * .165), (.088 * W, .10, .022 * H)), .012, hexc('#4a2630'))                   # mouth slot
    v, f, c = h.mesh((-hw * 1.35, -hw * 1.5, HB - .03), (hw * 1.35, hw * 1.35, HB + hh * 1.03), .0095, 2600)
    P.add((v, f, uv_cyl(v, f, (0, .01, 0), 3, 2.4, 3), c), 'onion', 'head')
    # felt nose, stitched down the middle
    n0 = np.array([0, -hw * .97, HB + hh * .40]); nl = .115 * (1.25 if name == 'tansy' else 1); nr = .056 if name != 'haw' else .07
    np_ = [n0, n0 + [0, -nl * .45, -.012], n0 + [0, -nl * .85, -.045], n0 + [0, -nl * .98, -.085]]
    nc = Clay(); nc.add(path(np_, [.040, .043, nr, nr * .92]), NO, .03); nc.add(ell(np_[2] + [0, -.004, -.02], (nr * 1.12, nr, nr * 1.05)), mix(NO, hexc('#e06a5c'), .3), .03)
    for s in (1, -1): nc.cut(ell(np_[3] + [s * .022, .004, -.048], (.010, .010, .014)), .006, NO * .35)
    nw = P.seg_w([('nose', n0, np_[1]), ('nose2', np_[2], np_[3])], 3)
    v, f, c = nc.mesh((-.11, n0[1] - .27, n0[2] - .24), (.11, n0[1] + .05, n0[2] + .08), .0085, 760); P.add((v, f, uv_box(v, f, 5), c), 'felt', nw)
    seam = []
    for t in np.linspace(.05, .95, 12):
        a = np.array([np.interp(t * 3, range(4), np.array(np_)[:, k]) for k in range(3)]); d = np.array([0, -.35 - t * .5, 1.0 - t * .75]); d /= np.linalg.norm(d); a = a + d * .15
        for _ in range(40): a = a - d * nc.eval(a[None])[0] * .8
        seam.append(a)
    P.add(stitches(seam, 11, .019, .0028, KN2 * .9, side=lambda q: (1, 0, 0), jitter=.2, seed=3), 'felt', nw)
    # jaw: a proper hinged puppet mouth
    jz = HB + hh * .115; j = Clay(); j.add(path([(-.085 * W, -hw * .70, jz + .012), (-.05 * W, -hw * .93, jz), (0, -hw * 1.0, jz - .004), (.05 * W, -hw * .93, jz), (.085 * W, -hw * .70, jz + .012)], [.020, .026, .029, .026, .020]), mix(SK, NO, .7), .02)
    j.add(ell((0, -hw * .88, jz - .03), (.07 * W, .05, .036)), mix(SK, NO, .35), .03)
    v, f, c = j.mesh((-.16, -hw * 1.35, jz - .10), (.16, -hw * .3, jz + .06), .009, 520); P.add((v, f, uv_box(v, f, 4), c), 'felt', 'jaw')
    P.add(ball((0, -hw * .80, jz + .014), (.062 * W, .07, .012), hexc('#b34a55'), 10, 5), 'felt', 'jaw')
    P.add(tri4(*(lambda q: (q[0], q[1], q[2], q[3]))((np.array([(0.012, -hw * .985, HB + hh * .20), (.034, -hw * .955, HB + hh * .20), (.030, -hw * .955, HB + hh * .20 - .024), (.014, -hw * .98, HB + hh * .20 - .022)]), np.array([[0, 2, 1], [0, 3, 2]]), np.zeros((2, 3, 2)), hexc('#f2dfb6')))), 'wood', 'head')
    # root whiskers
    nwh = dict(plumb=9, haw=6, tansy=4, dibber=11, osk=3, nim=0)[name]
    for s, n in ((1, 'L'), (-1, 'R')):
        for i in range(nwh):
            t = i / max(1, nwh - 1); a = np.array([s * (.018 + .055 * t), -hw * (1.02 - .10 * t), HB + hh * (.265 + .03 * t)]); L1 = (.17 - .07 * t) * rng.uniform(.75, 1.2) * (.6 if name == 'haw' else 1); wv = rng.normal(0, .012, 3)
            pts = [a, a + [s * (.02 + .02 * t), -.022, -L1 * .3] + wv, a + [s * (.035 + .045 * t), -.018, -L1 * .68] - wv, a + [s * (.028 + .07 * t) + wv[0] * 2, -.006 + wv[1] * 2, -L1]]
            P.add(tube(pts, [.0075, .0062, .0042, .0012], 5, mix(hexc('#f0dfc0'), SK2, rng.uniform(0, .35))), 'canvas', 'whisk' + n)
    # eyes: yellowed glass, wooden lids, a brass pin each side
    for s, n in ((1, 'L'), (-1, 'R')):
        c = np.array([s * ex, ey, ez]); R = .0405
        P.add(eyeball(c, R), 'eye_crew', 'eye' + n)
        P.add(ball(c, R * 1.10, lambda p: WOOD * (.9 + .15 * math.sin(p[0] * 26)), 12, 6, rotm(-2.0, 0, 0), (0, 1.5)), 'wood', 'lid' + n)
        R_ = rotm(-2.0, 0, 0); P.add(tube([c + R_ @ (np.array([math.sin(1.5) * math.cos(q), -math.cos(1.5), math.sin(1.5) * math.sin(q)]) * R * 1.12) for q in np.linspace(math.pi + .2, TAU - .2, 9)], [.0035] * 9, 5, WOOD * .62), 'wood', 'lid' + n)
        P.add(ball(c, R * 1.12, mix(SK, SK2, .6) * .9, 12, 4, rotm(1.95, 0, 0), (0, 1.12)), 'onion', 'head')
        for q in (1, -1): P.add(tube([c + [q * R * 1.02, 0, 0], c + [q * R * 1.30, 0, 0]], [.0085, .0085], 8, BRASS), 'metal', 'head')
        # ears: a dry leaf, cupped
        e0 = np.array([s * hw * .93, .01, HB + hh * .43])
        def ear(u, v, s=s, e0=e0):
            wd = math.sin(math.pi * min(1, v * 1.02) ** .75) * .052 * (1.5 if name == 'haw' else 1); x = (u - .5) * 2
            return e0 + [s * (.02 + v * .15 * (1.35 if name == 'tansy' else 1)), x * wd + .02 * v, -.012 - .10 * v * v + abs(x) * wd * .5]
        P.add(sheet(ear, 7, 8, lambda u, v: mix(mix(SK, NO, .5), SK2, abs(u - .5) * 1.4) * (1.1 - .3 * v), (.4, .6)), 'onion', 'ear' + n)
        vv, ff, uu, cc = sheet(lambda u, v: ear(u, v) + [0, 0, -.004], 7, 8, mix(SK, SK2, .7), (.4, .6)); P.add(flip((vv, ff, uu, cc)), 'onion', 'ear' + n)
    # ---- top of the head
    tz = HB + hh * .97; swt = P.seg_w([('sprout', (0, .01, tz), (0, .01, tz + .08)), ('sprout2', (0, .01, tz + .1), (0, .01, tz + .3))], 3)
    ns, sl = dict(plumb=(3, .20), haw=(5, .13), tansy=(4, .34), dibber=(2, .15), osk=(4, .18), nim=(3, .26))[name]; hat_h = dict(pot=.055, cosy=.05, seed=.015, none=0)[o['hat']]
    for i in range(ns):
        a = TAU * i / ns + .4; L1 = sl * rng.uniform(.8, 1.2); dr = np.array([math.cos(a), math.sin(a), 0])
        def bl(u, v, dr=dr, L1=L1, a=a):
            wd = .020 * math.sin(math.pi * (.12 + .88 * v) ** .8) + .003; x = (u - .5) * 2; sd = np.array([-dr[1], dr[0], 0])
            return np.array([0, .01, tz - .01 + hat_h]) + dr * (.006 + .42 * L1 * v ** 2) + sd * x * wd + [0, 0, L1 * (v - .42 * v ** 3) - abs(x) * wd * -.35]
        g = lambda u, v: mix(hexc('#cfd59a'), hexc('#4f8a5c'), min(1, v * 1.4)) * (1.15 - .3 * abs(u - .5))
        q = sheet(bl, 5, 8, g, (.3, .8)); P.add(q, 'felt', swt); P.add(flip(q), 'felt', swt)
    if o['hat'] == 'pot':
        hb = np.array([.012, .015, HB + hh * .80]); tl = rotm(.10, -.16, 0); CL = hexc('#c26a45')
        ring = [(.128, -.012), (.135, -.008), (.135, .034), (.121, .040), (.104, .150), (.040, .158), (.030, .150)]
        q = tube([(0, 0, z) for _, z in ring], [r for r, _ in ring], 16, np.array([CL * k for k in (.8, 1.1, 1.0, .85, .95, .85, .4)]), (4, 4), capA=False, capB=True); P.add((q[0] @ tl.T + hb, *q[1:]), 'clay', 'head')
        q = tube([(0, 0, z) for z in (-.012, .02, .10)], [.128, .118, .095], 16, CL * .45, (4, 4), capA=False, capB=False); P.add((q[0] @ tl.T + hb, *flip(q)[1:]), 'clay', 'head')
    if o['hat'] == 'seed':                                    # folded from a seed packet
        hb = np.array([0, .015, HB + hh * .70]); PA = hexc('#f1dfb8')
        def ph(u, v): a = TAU * u; r = (.165 - .10 * v); k = 1 - .35 * v; return hb + [math.cos(a) * r * 1.05, math.sin(a) * r * k * .95, .0 + .16 * v + .055 * abs(math.cos(a)) ** 3 * (1 - v)]
        q = sheet(ph, 24, 5, lambda u, v: PA * (.95 + .1 * math.sin(u * 40)) if v > .3 or math.sin(TAU * u * 1 + .4) < .3 else hexc('#C87591'), (3, .6), True); P.add(q, 'canvas', 'head'); P.add(flip(q), 'canvas', 'head')
        P.add(stitches([hb + [math.cos(a) * .172, math.sin(a) * .155, .012 + .055 * abs(math.cos(a)) ** 3] for a in np.linspace(math.pi, TAU, 18)], 14, .015, .0022, hexc('#8a3f55'), seed=4), 'felt', 'head')
    if o['hat'] == 'cosy':
        hb = np.array([0, .012, HB + hh * .60])
        def tc(u, v): a = TAU * u; r = (np.interp(v, (0, .1, .5, .85, 1), (.186, .192, .160, .075, .02))) * W * (1 + .02 * math.cos(a * 12)); return hb + [math.cos(a) * r, math.sin(a) * r * .97, .185 * v]
        P.add(sheet(tc, 26, 9, lambda u, v: [KN, KN2][int(v * 8.9) % 2], (4, 1.2), True), 'knit', 'head')
        P.add(ball(hb + [0, 0, .195], .032, KN2 * 1.05, 9, 7), 'felt', 'head')
        P.add(tube([hb + [.17 * W, .05, .10], hb + [.225 * W, .05, .13], hb + [.235 * W, .05, .06], hb + [.18 * W, .05, .03]], [.012] * 4, 7, KN), 'knit', 'head')   # the handle hole's loop
        P.add(tube([hb + [-.17 * W, .04, .07], hb + [-.23 * W, .04, .10], hb + [-.275 * W, .04, .15]], [.024, .02, .017], 8, KN2), 'knit', 'head')              # and the spout
    # ---- body
    bz = np.array([zh - .055, zh, zh + .09, zc - .06, zc + .02, zc + .075, zn + .01]); br = np.array([.105, .143, .163, .150, .122, .078, .066]) * b_
    bw = P.seg_w([('hips', (0, 0, zh - .06), (0, 0, zh + .03)), ('spine', (0, 0, zh + .07), (0, 0, zh + .16)), ('chest', (0, 0, zc - .05), (0, 0, zn))], 3)
    zz = np.linspace(bz[0], bz[-1], 13); q = tube([(0, 0, z) for z in zz], [(np.interp(z, bz, br) * 1.02, np.interp(z, bz, br) * .92) for z in zz], 20, np.array([KN if i not in (2, 3, 9) else KN2 for i in range(13)]), (6, 6), rfun=lambda a, t: 1 + .012 * np.sin(a * 9 + t * 8)); P.add(q, 'knit', bw)
    P.add(tube([(math.cos(a) * .074 * b_, math.sin(a) * .07 * b_, zn - .005 + .008 * math.sin(a)) for a in np.linspace(0, TAU, 17)], [.021] * 17, 7, KN2, (7, 7)), 'knit', 'chest')
    P.add(tube([(math.cos(a) * br[0] * 1.05, math.sin(a) * br[0] * .96, bz[0] + .012) for a in np.linspace(0, TAU, 19)], [.018] * 19, 6, KN * .85, (7, 7)), 'knit', 'hips')
    # apron with pocket and tools
    def apr(u, v, off=.010):
        a = (u - .5) * (1.3 + 1.1 * min(1, v * 2.2)); z = zc + .02 - v * (zc + .02 - lg * .72); rb = np.interp(z, bz, br) if z > bz[1] else br[1] + .012 * math.sin(u * 14) * (bz[1] - z) / .1
        return np.array([math.sin(a) * (rb * 1.02 + off), -math.cos(a) * (rb * .92 + off), z])
    aw = P.seg_w([('hips', (0, -.12, lg * .7), (0, -.12, zh + .03)), ('spine', (0, -.12, zh + .07), (0, -.12, zh + .16)), ('chest', (0, -.1, zc - .05), (0, -.1, zn))], 3)
    q = sheet(apr, 15, 12, lambda u, v: AP * (.96 + .08 * math.sin(u * 30)), (1.6, 1.8)); P.add(flip(q), 'canvas', aw); P.add(sheet(lambda u, v: apr(u, v, .006), 15, 12, AP * .7, (1.6, 1.8)), 'canvas', aw)
    P.add(flip(sheet(lambda u, v: apr(.5 + (u - .5) * .52, .50 + .24 * v, .018 + .010 * math.sin(math.pi * u) * (1 - v)), 9, 4, AP * .82, (.9, .5))), 'canvas', aw)
    ed = [apr(u, .02) for u in np.linspace(0, 1, 7)] + [apr(1, v) for v in np.linspace(.05, .97, 10)] + [apr(u, .98) for u in np.linspace(.97, .03, 12)] + [apr(0, v) for v in np.linspace(.95, .05, 10)]
    P.add(stitches([e * [1.02, 1.02, 1] for e in ed], 46, .015, .0024, KN2, seed=6), 'felt', aw)
    P.add(tube([apr(.42, .53, .03), apr(.41, .44, .035), apr(.40, .33, .034)], [.009, .010, .012], 7, WOOD), 'wood', aw)
    P.add(tube([apr(.60, .55, .03), apr(.61, .40, .036)], [(.020, .004), (.013, .004)], 7, hexc('#9fb0a8'), ex=(1, 0, 0)), 'metal', aw)
    for s in (1, -1): P.add(tube([apr(.5 + s * .5, .03), (s * .085 * b_, -.055, zc + .06), (s * .055, .02, zn + .012)], [(.004, .011)] * 3, 6, AP * .75), 'canvas', 'chest')
    # arms
    for s, n in ((1, 'L'), (-1, 'R')):
        sh, el, wr = np.array([s * .118 * b_, 0, zc - .005]), np.array([s * (.125 * b_ + .055), 0, zc - .145]), np.array([s * (.125 * b_ + .083), -.008, zc - .262])
        awt = P.seg_w([('chest', (s * .03, 0, zc), (s * .09 * b_, 0, zc)), ('uarm' + n, sh, el), ('farm' + n, el, wr)], 7)
        t = np.linspace(0, 1, 10); pp = np.array([np.interp(t, (0, .1, .52, 1), (sh[k] - s * .03 * (k == 0), sh[k], el[k], wr[k])) for k in range(3)]).T
        P.add(tube(pp, np.interp(t, (0, .1, .5, .85, 1), (.040, .056, .052, .054, .044)) * (1 + .05 * np.sin(np.arange(10) * 2.2)), 11, np.array([KN if i not in (6,) else KN2 for i in range(10)]), (6, 6)), 'knit', awt)
        P.add(tube([wr + [0, 0, .028], wr + [0, 0, .026], wr - [0, 0, .008], wr - [0, 0, .010]], [.040, .052, .053, .038], 11, KN2, (7, 7)), 'knit', 'farm' + n)
        g = Clay(); GL = mix(hexc('#d9b88a'), AP, .25); hc = wr - [0, 0, .055]      # gardening gloves: three fingers, long ones
        g.add(ell(hc, (.030, .044, .045)), GL); g.add(cap(wr, hc, .032, .034), GL, .015)
        for y in (-.030, .0, .030): g.add(path([hc + [0, y, -.026], hc + [s * .004, y * 1.25, -.068], hc + [-s * .012, y * 1.25, -.102], hc + [-s * .030, y * 1.2, -.120]], [.0165, .0155, .0145, .0135]), GL * .97, .009)
        g.add(path([hc + [0, -.034, .012], hc + [-s * .010, -.066, -.012], hc + [-s * .020, -.074, -.040]], [.018, .016, .0145]), GL * .97, .012)
        v, f, c = g.mesh(hc - [.09, .12, .15], hc + [.09, .09, .08], .0085, 640); P.add((v, f, uv_box(v, f, 6), c), 'canvas', P.seg_w([('hand' + n, wr, hc), ('fing' + n, hc - [0, 0, .055], hc - [0, 0, .11])], 4))
        P.add(stitches([hc + [s * .0305 * 1, y, -.012 + .012 * abs(y / .03)] for y in np.linspace(-.032, .032, 6)], 5, .017, .0024, hexc('#8a3f55'), side=lambda q: (0, .2, 1), seed=7), 'felt', 'hand' + n)
        # legs, clogs
        lw = P.seg_w([('hips', (s * .06, 0, zh + .04), (s * .06, 0, zh)), ('thigh' + n, (s * .065, 0, zh - .03), (s * .068, 0, zh * .58)), ('shin' + n, (s * .068, 0, zh * .5), (s * .07, 0, .07))], 5)
        t = np.linspace(0, 1, 7); TR = mix(AP * .55, hexc('#5a3f52'), .6)
        P.add(tube([(s * (.062 + .008 * q), 0, zh + .02 + (.075 - zh - .02) * q) for q in t], [.062, .067, .064, .058, .060, .062, .052], 11, TR, (5, 5)), 'canvas', lw)
        ck = Clay(); fx = s * .074; ck.add(ell((fx, .006, .042), (.050, .062, .044)), WOOD); ck.add(ell((fx + s * .005, -.070, .034), (.052, .078, .038)), WOOD, .03); ck.add(ell((fx + s * .005, -.142, .056), (.020, .024, .020)), WOOD * .9, .03); ck.cut(ell((fx, .010, .092), (.040, .044, .040)), .008, WOOD * .5); ck.cut(rbox((fx, 0, -.047), (.2, .4, .05), .003), .003)
        v, f, c = ck.mesh((fx - .08, -.19, -.01), (fx + .08, .10, .11), .0085, 560); P.add((v, f, uv_box(v, f, 4), c), 'wood', 'foot' + n)
    return P

if __name__ == '__main__':
    import sys
    name = sys.argv[1]; O = sys.argv[2] if len(sys.argv) > 2 else PREV
    reset(); P = build(name, CREW[name]); a = P.build(ao_dist=.2, ao_floor=.35)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, 'art', f'{name}.blend')); export_glb([a], os.path.join(ASSETS, 'people', f'{name}.glb'))
    studio((1.05, -2.5, .95), (0, 0, .50), 74, 420, 540, f'{O}/{name}.png', 8)
