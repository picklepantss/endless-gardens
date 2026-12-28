"""Lantern Row. Five tall houses that have been leaning on each other for so long that it counts as conversation, and Gran's at the end.
It has been to sea and it has been in a gap in a town, so it is built by itself and put down wherever it is wanted:

    from place import *; import row
    signs.atlas('sea', row.SIGNS + [...])            # its lettering has to be in the place's own atlas
    R = row.row((x, y), bearing)                     # the middle of the fronts, and the compass bearing they look towards
                                                     # row.row(…, tram='m_tram') also puts that mark in the stone of the stop, behind `stop_b0` and `stop_b1`
    R.W(s, t, z)                                     # s metres to the right along the fronts as you face them, t metres out into the street

Every house is a node of its own, `row_0` … `row_5`, standing on the middle of its own cellar, so that it can lean: the windows (`rowl_i`), the lantern (`lamp_i`),
the flowers and Gran's side door (`gran_door`) go with it. `row_supper` is the tables, `row_cups` is everything on them that can slide."""
import place
from place import *
RED, WHITE, SOOT = np.array([1.5, .72, .55]) * .92, hexc('#f0e2c6') * 1.02, hexc('#4a3a30')
WARM = np.array([1.35, .92, .50])
SIGNS = [('lr_stop', 420, 116, '#2f5f5c', '#f0dfb8', ('LANTERN ROW', 'goudy-bookletter-1911', 50), {'wear': .8}), ('lr_name', 340, 84, '#33506a', '#f0dfb8', ('LANTERN ROW', 'goudy-bookletter-1911', 38), {'wear': .9}),
    ('lr_time', 170, 210, '#ecd9b0', '#3a2a38', [('No. 9', 'milonga', 44), ('every so\noften', 'reenie-beanie', 46)], {'border': True}), ('lr_duck', 190, 92, '#ecd9b0', '#a8516c', ('PLEASE DUCK', 'kotta-one', 25), {'border': False}),
    ('lr_pencil', 84, 560, '#d9c39c', '#4a4048', [], {'draw': signs.growth})] + \
    [(f'lr_{n}', 64, 64, bg, ink, (str(n), 'milonga', 42), {'wear': .4}) for n, bg, ink in ((1, '#2f5f5c', '#f0dfb8'), (2, '#a8516c', '#f0dfb8'), (3, '#f0dfb8', '#2f5f5c'), (4, '#33506a', '#f0dfb8'), (5, '#c9983c', '#3a2a38'), (6, '#f0dfb8', '#a8516c'))]
# as they stand in the photograph, left to right. col, width, floors, storey, hat, (lean across, lean out, belly across, twist), door, shutters, what it has on its hat
HOUSES = [dict(col='#c9705a', w=3.9, n=4, st=2.22, hat=4.1, bend=(-.040, .014, .42, .05), door='#4f8078', shut='#7a5a6a', top='bird'),
          dict(col='#8fb0a0', w=3.5, n=3, st=2.05, hat=3.5, bend=(.072, .030, .16, -.10), door='#8a4a62', shut='#c9a45c', top='star'),
          dict(col='#e0a08a', w=3.5, n=4, st=2.02, hat=4.0, bend=(.020, -.010, -.42, .06), door='#c9983c', shut='#5f8c80', top='fish'),
          dict(col='#d9c08a', w=3.6, n=4, st=2.10, hat=4.4, bend=(.060, .024, -.10, -.09), door='#a8483a', shut='#a8516c', top='moon'),
          dict(col='#a87a98', w=3.6, n=4, st=2.16, hat=3.2, bend=(-.012, -.016, .40, .10), door='#5f7a4e', shut='#d9b36c', top='ball'),
          dict(col='#d98a4a', w=4.2, n=3, st=2.16, hat=3.3, bend=(.046, .016, .20, -.05), door='#5b7a94', shut='#ecd9b0', top='kettle')]
DEEP, FIRST, GAP = 4.7, 2.55, .34

class Yard:
    """build something round its own corner, with a kit of its own, before it is carried to where it belongs"""
    def __enter__(s): s.keep = (place.K, P.at, P.knobs, P.hide, P.lamps, P.panes); s.K = place.K = Kit(); P.at, P.knobs, P.hide, P.lamps, P.panes = {}, {}, set(), [], []; return s
    def __exit__(s, *a): s.at, s.knobs, s.hide, s.lamps, s.panes = P.at, P.knobs, P.hide, P.lamps, P.panes; place.K, P.at, P.knobs, P.hide, P.lamps, P.panes = s.keep
    def carry(s, fx, names, origin, parent=None):
        """names: group here -> group there. fx: points -> points"""
        for g, q in s.K.g.items():
            to = names.get(g, g); own = g in s.knobs; o = fx(np.array(q['o'], float)) if own or q.get('keep') else np.array(origin, float); main = names.get('main'); K.group(to, o, light=q['light'], shadow=q['shadow'], extras=q['extras'], parent=None if to == main else main or parent)
            for v, f, u, c, m, sm in q['parts']: K.g[to]['parts'].append((fx(v), f, u, c, m, sm))
            if q['light'] == 'none': P.dark.add(to)
        for kind, p, w, h, rot, up, tint, sway, grp in s.K.cards: K.cards.append((kind, fx(p), w, h, rot + s.turn, up, tint, sway, 'c_' + (names.get('main') or 'st_props')))
        for n, e in s.at.items(): q = np.array(e['p'], float); P.at[n] = dict(p=fx(q), f=None if e['f'] is None else round(e['f'] + s.turn, 3))
        for n, e in s.knobs.items(): a = fx(np.array(e['p'], float)); d = fx(np.array(e['p'], float) + np.array(e['d'], float)) - a; P.knobs[n] = dict(p=a.tolist(), d=unit(d).tolist(), w=e['w'])
        P.hide |= s.hide; P.lamps += [(tuple(fx(np.array(p, float))), e, c, r) for p, e, c, r in s.lamps]; P.panes += [(*[fx(np.array(v, float)) for v in p], c) for *p, c in s.panes]
        for k, l in s.K.anchors.items():
            if k in ('smoke', 'lamps', 'perches'): K.anchors.setdefault(k, []).extend([fx(np.array(p, float)).tolist() for p in l])
    turn = 0.

def bent(w, d, H, lx, ly, belly, tw):
    """the way a house goes when nobody has told it to stand up straight"""
    c = np.array([w / 2, d / 2])
    def fx(v):
        v = np.array(v, float); z = v[..., 2]; q = np.clip(z / H, 0, 1.7); a = tw * q; x, y = v[..., 0] - c[0], v[..., 1] - c[1]
        v[..., 0], v[..., 1] = c[0] + x * np.cos(a) - y * np.sin(a) + lx * z + belly * np.sin(q * 2.6) * .8, c[1] + x * np.sin(a) + y * np.cos(a) - ly * z; return v
    return fx
def square(k): return lambda a, t: 1 / np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))) ** k
def hat(g, w, d, z, h, seed, over=.42):
    """four sides, a point, and second thoughts about the point"""
    q = np.random.default_rng(seed + 9); W_, D_ = w / 2 + over, d / 2 + over; prof = [(1.0, 0), (.93, .035), (.80, .13), (.64, .30), (.46, .50), (.27, .72), (.11, .90), (.02, 1.0)]; n = 28
    v, f, u, c = tube([(w / 2, d / 2, z - .16 + a * h) for _, a in prof], [(r * W_, r * D_) for r, _ in prof], n, RED, (.50, .50), ex=(1, 0, 0), rfun=lambda a, t: square(.86 + .1 * t)(a, t) * (1 - .012 * np.cos(a * 14 + t * 9)))
    t = np.clip((v[:, 2] - z) / h, 0, 1); side = q.choice([-1, 1]) * q.uniform(.10, .20); v[:, 0] += side * h * t ** 2.3; v[:, 1] += q.normal(0, .05) * h * t ** 2; v[:, 2] += .035 * np.sin(v[:, 0] * 3.1 + seed) * (1 - t) - .02 * h * t ** 4; c = np.tile(RED, (len(v), 1)) * (.80 + .30 * t + .10 * np.sin(v[:, 0] * 5 + v[:, 1] * 4 + seed))[:, None]
    place.K.add(g, (v, f, u, c), 'shingle', True); tip = np.array([w / 2 + side * h, d / 2 + 0., z - .16 + h * .97]); return tip
def topper(g, p, kind):
    """something for the wind to push"""
    k = place.K; B = BRASS * 1.05; k.add(g, tube([p - UP * .25, p + UP * .55], [.028, .016], 6, IRON), 'metal', True); k.add(g, ball(p + UP * .06, .07, B, 8, 6), 'metal', True); c = p + UP * .62; fl = lambda pts, col=B: k.add(g, tube(pts, [.022] * len(pts), 5, col), 'metal', True)
    if kind == 'ball': k.add(g, ball(c, .13, B, 10, 8), 'metal', True)
    elif kind == 'star': [fl([c, c + np.array([math.cos(a) * .20, 0, math.sin(a) * .20])]) for a in np.linspace(math.pi / 2, math.pi / 2 + TAU, 6)[:-1]]
    elif kind == 'moon': fl([c + np.array([math.cos(a) * .17, 0, math.sin(a) * .17]) for a in np.linspace(.8, 5.5, 12)])
    elif kind == 'fish': k.add(g, ball(c, (.22, .035, .09), B, 10, 6), 'metal', True); fl([c + [.2, 0, 0], c + [.34, 0, .09]]); fl([c + [.2, 0, 0], c + [.34, 0, -.09]]); fl([c + [-.30, 0, -.06], c + [.36, 0, -.06]], IRON)
    elif kind == 'bird': k.add(g, ball(c, (.17, .06, .09), B, 10, 6), 'metal', True); k.add(g, ball(c + [-.15, 0, .10], .055, B, 7, 5), 'metal', True); fl([c + [-.19, 0, .10], c + [-.28, 0, .08]], ROSE); fl([c + [.12, 0, .02], c + [.32, 0, .12]]); fl([c + [.12, 0, .0], c + [.34, 0, .04]])
    else: put(k, g, 'kettle', c - UP * .1, .4, 1.5, 3, 'brass')
def lamppost(g, x, y, h=2.75, seed=0, lamp='L2', e=55):
    """an iron one, with a proper lantern on it, and a bar for the lamplighter's ladder"""
    k = place.K; q = np.random.default_rng(seed + 31); t = np.array([x + q.normal(0, .05), y + q.normal(0, .04), h]); b = np.array([x, y, 0.])
    k.add(g, lathe(b, [(.17, 0), (.17, .10), (.11, .16), (.10, .42), (.075, .48), (.06, .56)], IRON * 1.15, 10), 'metal', True); k.add(g, tube([b + UP * .5, (b + t) / 2 + [.02, 0, .2], t], [.05, .042, .036], 8, IRON * 1.15), 'metal', True); k.add(g, tube([t - UP * .36 - [.26, 0, 0], t - UP * .36 + [.26, 0, 0]], [.018] * 2, 6, IRON * 1.2), 'metal', True)
    for s in (-1, 1): k.add(g, ball(t - UP * .36 + [.27 * s, 0, 0], .032, BRASS, 7, 5), 'metal', True)
    k.add(g, lathe(t, [(.05, 0), (.12, .05), (.13, .08), (.11, .09)], TEAL * .75, 8), 'metal'); k.add(g, lathe(t + UP * .48, [(.25, 0), (.17, .07), (.07, .15), (.05, .20), (.06, .22), (.015, .30)], TEAL * .75, 8), 'metal')
    for i in range(4): a = TAU * i / 4 + .4; r = np.array([math.cos(a), math.sin(a), 0]); k.add(g, tube([t + r * .12 + UP * .08, t + r * .19 + UP * .49], [.011] * 2, 4, TEAL * .75), 'metal')
    k.group(lamp, light='none'); k.g[lamp]['keep'] = True; k.g[lamp]['o'] = t + UP * .27; k.add(lamp, lathe(t + UP * .09, [(.095, 0), (.125, .14), (.150, .30), (.158, .38), (.05, .39)], np.array([[1.5, 1.0, .5], [2.1, 1.5, .85], [1.9, 1.35, .72], [1.4, .95, .5], [1.2, .8, .4]]), 8), 'lamp', True); place.light(*(t + UP * .30 + [0, -.0, .0]), e, r=.12); k.anchors.setdefault('lamps', []).append((t + UP * .28).tolist())
def bracket(g, p, n, e=14, lamp='L'):
    """a small lantern on a wall"""
    k = place.K; n = np.array(n, float); c = p + n * .30 - UP * .10; k.add(g, tube([p, p + n * .16 + UP * .08, c + UP * .16], [.016, .013, .010], 6, IRON * 1.2), 'metal', True); k.add(g, lathe(c + UP * .08, [(.10, 0), (.06, .05), (.015, .10)], TEAL * .75, 8), 'metal'); k.add(g, lathe(c - UP * .12, [(.03, -.02), (.07, 0), (.07, .015)], TEAL * .75, 8), 'metal'); k.group(lamp, light='none'); k.add(lamp, ball(c - UP * .02, (.055, .055, .085), WARM * 1.7, 9, 7), 'lamp', True); place.light(*c, e)
def flowers(g, pos, s0, s1, z, q, kind, out=.32):
    """a window box, and whatever came up"""
    k = place.K; k.add(g, plank(pos(s0 - .04, z, out), pos(s1 + .04, z, out), .20, .18, UP, [TERRA, TEAL * .9, hexc('#b9834c')][q.integers(3)]), 'wood')
    for i in range(3): s = s0 + (s1 - s0) * (i + .5) / 3; k.card(kind, pos(s, z + .04, out + q.normal(0, .02)), q.uniform(.38, .52), q.uniform(.36, .50), q.normal(0, .3), tint=np.ones(3) * q.uniform(.95, 1.2), sway=.4)

def tall(i, h, open_=None, gran=False):
    """one house, upright, with its front along the x axis and its face to the south. bent() does the rest"""
    q = np.random.default_rng(510 + i); k = place.K; g = 'H'; w, col = h['w'], mix(hexc(h['col']), WHITE, .16) * 1.10; d = DEEP; wc = lambda f: col * (1.0 - .05 * (f == 0)) * q.uniform(.97, 1.03); z = 0.; fr = WHITE * q.uniform(.94, 1.02); sc = hexc(h['shut']); top = {}
    for f in range(h['n']):
        H = FIRST if f == 0 else h['st'] * q.uniform(.97, 1.03); jf, js = (0, 0) if f == 0 else (.24, .10); A0, B0 = (-js - .12, -jf), (w + js + .12, -jf); L_ = w + 2 * js + .24; c = wc(f); hs, wins = [], []; xs = (.27, .73) if f else ((.72,) if i % 2 == 0 else (.28,)); dx = (.27 if i % 2 == 0 else .73) * w + .12
        if f == 0: hs.append((dx - .44, dx + .44, 0, 2.02, 'window'))
        for x in xs: ww, hh, zc = (.80, 1.02, 1.42) if f == 0 else (.70, 1.02 if h['st'] > 2.1 else .94, z + H * .54); big = open_ == (f, x); ww, hh = (1.06, 1.10) if big else (ww, hh); s = x * L_; wins.append((s - ww / 2, s + ww / 2, zc - hh / 2, zc + hh / 2, big)); hs.append((*wins[-1][:4], 'window'))
        dado = (.55, c * np.array([1.10, 1.08, 1.06])) if f == 0 else None                                          # as far up as the tide has ever got
        pos = pierced(g, A0, B0, z, z + H, hs, .24, ('plaster',) * 2, (c, c * .8), (.42, .42), .55, (('plaster', WHITE * .9)), solid=False, seed=i * 7 + f, only=1, top=False, wob=.022, dado=dado); top[f] = pos
        for sd, (Aq, Bq) in enumerate((((-js, d + js + .12), (-js, -jf - .12)), ((w + js, -jf - .12), (w + js, d + js + .12)))):              # the sides
            Ls = d + js + jf + .24; hh_ = [];
            if gran and sd == 1 and f == 0: hh_ = [(1.62, 2.50, 0, 2.0, 'window')]
            elif (sd == 1 and i in (0, 5) or sd == 0 and i in (0, 2)) and f: hh_ = [(Ls * .5 - .34, Ls * .5 + .34, z + H * .54 - .46, z + H * .54 + .46, 'window')]
            ps = pierced(g, Aq, Bq, z, z + H, hh_, .24, ('plaster',) * 2, (c * .98, c * .8), (.42, .42), .65, (('plaster', WHITE * .9)), solid=False, seed=i * 5 + f + sd, only=1, top=False, wob=.022, dado=dado)
            for a in hh_:
                if f: on = q.random() < .6; pane(g, ps, *a[:4], fr, (2, 2), WARM * q.uniform(.7, 1.05) if on else None, out=.09, curtain=[ROSE, hexc('#b9a05c'), TEAL, CREAM][q.integers(4)] if on else None, glow='L'); casing(g, ps, *a[:4], fr, .08, (1,), .24, sill=True)
                else: top['side'] = ps
        ps = pierced(g, (w + js + .12, d + js), (-js - .12, d + js), z, z + H, bk := ([(L_ * .5 - .36, L_ * .5 + .36, z + H * .54 - .46, z + H * .54 + .46, 'window')] if f else [(L_ * .30 - .3, L_ * .30 + .3, 1.2, 1.9, 'window')]), .24, ('plaster',) * 2, (c * .96, c * .8), (.42, .42), .8, (('plaster', WHITE * .9)), solid=False, seed=i + f * 3, only=1, top=False, wob=.022, dado=dado)
        for a in bk: pane(g, ps, *a[:4], fr, (2, 2), WARM * q.uniform(.7, 1.1) if q.random() < .7 else None, out=.09, glow='L'); casing(g, ps, *a[:4], fr, .08, (1,), .24, sill=True)
        if f:                                                                                                          # what the next floor stands on
            for a, b in ((A0, B0), (B0, (w + js, d + js)), ((w + js, d + js), (-js, d + js)), ((-js, d + js), A0)): k.add(g, plank([*a, z + .02], [*b, z + .02], .20, .15, UP, c * 1.10 * np.array([1.04, 1, .94]), n=5), 'plaster')
            k.add(g, facing(quad([[-js, -jf, z], [w + js, -jf, z], [w + js, .1, z], [-js, .1, z]], c * .6), (0, 0, -1)), 'plaster')
            for x in np.linspace(.25, w - .25, 4 if f == 1 else 2): k.add(g, slab((x, -.10, z - .13), (.13, .26, .20), .03, (2, 2, 2), None, fr * .9, .004, .6, i), 'wood') if f == 1 else None
        for n_, (s0, s1, a, b, big) in enumerate(wins):
            if big: casing(g, pos, s0, s1, a, b, fr, .10, (1,), .24, sill=True); continue
            on = q.random() < .82 or f == 0; cc = [ROSE, hexc('#b9a05c'), hexc('#d98a55'), TEAL, CREAM][q.integers(5)]; pane(g, pos, s0, s1, a, b, fr, (2, 2), WARM * q.uniform(.8, 1.15) if on else None, out=.09, curtain=cc if on else None, glow='L'); casing(g, pos, s0, s1, a, b, fr, .085, (1,), .24, sill=True, hood=f == 0)
            if on and q.random() < .55: put(k, g, ['jug', 'plant', 'bottle', 'jar', 'candle', 'clock', 'teapot', 'books'][q.integers(8)], pos((s0 + s1) / 2 + q.uniform(-.2, .2), a + .045, .10), 0, .8, int(q.integers(99)))
            if q.random() < (.75 if f in (1, 3) else .3) and f:
                for x, e in ((-1, s0), (1, s1)):
                    an = q.uniform(.10, .40); hg = pos(e + x * .05, a, .16); dr = np.array([x * math.cos(an), -math.sin(an), 0]); nn = np.cross(dr, UP)
                    for j in range(3): k.add(g, plank(hg + dr * .12 * (j + .5), hg + dr * .12 * (j + .5) + UP * (b - a), .115, .028, nn, sc, n=2), 'wood')
                    for y in (.2, .8): k.add(g, plank(hg + UP * y * (b - a) + nn * .02, hg + dr * .36 + UP * y * (b - a) + nn * .02, .06, .018, nn, sc * .85, n=2), 'wood')
            if f == 1 or f == 2 and q.random() < .4: flowers(g, pos, s0, s1, a - .15, q, ['c_fox', 'c_daisy', 'c_leaves', 'c_fox', 'c_daisy', 'c_daisy'][i])
        if f == 0:
            dc = hexc(h['door']); casing(g, pos, dx - .44, dx + .44, 0, 2.02, fr, .11, (1,), .24, hood=True); m = 5
            for j in range(m): k.add(g, plank(pos(dx - .44 + (j + .5) * .88 / m, .02, .03), pos(dx - .44 + (j + .5) * .88 / m, 1.72, .03), .88 / m - .008, .05, (0, -1, 0), dc), 'wood')
            for zz in (.30, 1.45): k.add(g, plank(pos(dx - .40, zz, .065), pos(dx + .40, zz, .065), .11, .03, (0, -1, 0), dc * .86), 'wood')
            k.add('L', facing(sheet(lambda u, v: pos(dx - .42 + .84 * u, 1.74 + .27 * v, .0), 4, 3, WARM * 1.05), (0, -1, 0)), 'lamp'); k.group('L', light='none'); k.add(g, plank(pos(dx - .44, 1.73, .04), pos(dx + .44, 1.73, .04), .06, .06, (0, -1, 0), fr), 'wood'); [k.add(g, plank(pos(dx + x, 1.75, .03), pos(dx + x, 2.0, .03), .03, .04, (0, -1, 0), fr, n=2), 'wood') for x in (-.14, .14)]
            k.add(g, ball(pos(dx + .32, .98, .09), .034, BRASS * 1.1, 8, 6), 'metal', True); k.add(g, tube([pos(dx, 1.30, .07), pos(dx - .05, 1.22, .09), pos(dx, 1.16, .10), pos(dx + .05, 1.22, .09), pos(dx, 1.30, .07)], [.011] * 5, 5, BRASS), 'metal', True)
            sgn = lambda *a, **kw: place.sign(g, *a, **kw); sgn(f'lr_{i + 1}', pos(dx + (.72 if i % 2 == 0 else -.72), 1.72, .135), .19, .19, (1, 0, 0), UP, frame=False)
            for n_, (zz, dp, ww) in enumerate(((.30, .34, 1.12), (.15, .68, 1.34))): k.add(g, slab((dx - .12, -.12 - dp / 2, zz - .16), (ww, dp, .32), .035, (4, 2, 2), None, np.array([1.02, .95, .84]) * (1 - .05 * n_), .014, .5, i * 3 + n_), 'oldstone', True)
            put(k, g, ['boots', 'plant', 'basket', 'umbrella', 'plant', 'plant'][i], (dx - .12 + (.44 if i % 2 else -.44), -.62 if i != 3 else -.28, .15 if i != 3 else .30), .5, .9, 20 + i)
        z += H
    tip = hat(g, w, d + .1, z, h['hat'], i); topper(g, tip, h['top']); x = w * (.22 if i % 2 else .80); y = d * .60; k.add(g, slab((x, y, z + 1.0), (.62, .50, 2.3), .05, (3, 3, 4), rotm(.03, -.04, .1), hexc('#b9746a') * 1.05, .02, .7, i), 'clay')
    for p in (-.15, .15): k.add(g, lathe((x + p, y, z + 2.1), [(.09, 0), (.11, .04), (.08, .28), (.11, .38), (.085, .40)], TERRA, 8, rot=rotm(.03, p, 0)), 'clay')
    k.anchors.setdefault('smoke', []).append([x, y, z + 2.6]); px = w + .02 if i % 2 else -.02; k.add(g, tube([(px, -.42, z + .02), (px, -.34, z - .3), (px, -.36, FIRST + .4), (px, -.16, FIRST - .1), (px, -.16, .35), (px, -.34, .22)], [.045] * 6, 7, hexc('#7f8a80') * .9), 'metal', True)
    lamppost(g, w - .1, -1.5, 2.7 + .12 * (i % 3), i); return top, z
def pike_room(pos, s0, s1, z0, z1):
    """a bedroom, first floor front. there's a bed in it somewhere under the tackle"""
    k = place.K; g = 'H'; A_ = lambda s, y, z: np.array([*pos(s, z, 0)[:2], z]) + np.array([0, y, 0]); x0, x1, d, zf, zt = s0 - .75, s1 + .55, 2.0, z0 - .78, z1 + .35; wc = hexc('#c99a72'); o = pos(0, z0, 0); X = lambda s: o[0] + s; Y = o[1]
    k.add(g, facing(sheet(lambda u, v: (X(x0 + (x1 - x0) * u), Y + d, zf + (zt - zf) * v), 7, 6, lambda u, v: wc * (.9 + .2 * v), (2, 1.6)), (0, -1, 0)), 'plaster'); k.add(g, facing(sheet(lambda u, v: (X(x0 + (x1 - x0) * u), Y + d * v, zf), 5, 4, WOODC * .9, (2, 1.6)), UP), 'wood'); k.add(g, facing(sheet(lambda u, v: (X(x0 + (x1 - x0) * u), Y + d * v, zt), 5, 4, WHITE * .8, (2, 1.6)), -UP), 'plaster')
    for x, n in ((x0, 1), (x1, -1)): k.add(g, facing(sheet(lambda u, v: (X(x), Y + d * u, zf + (zt - zf) * v), 5, 6, wc * .92, (1.6, 1.6)), (n, 0, 0)), 'plaster')
    put(k, g, 'bed', (X(x0 + .95), Y + 1.42, zf), math.pi / 2, .78, 4); put(k, g, 'frame', (X(x1 - .75), Y + d - .03, zf + 1.15), 0, 1.1, 9); put(k, g, 'fish' if 'fish' in W else 'boat', (X(x0 + .8), Y + d - .10, zf + 1.35), 0, 1.0, 2); place.light(X((x0 + x1) / 2), Y + 1.0, zt - .3, 16, (1, .74, .42)); k.group('L', light='none'); k.add('L', ball((X(x1 - .35), Y + 1.5, zf + 1.05), .10, WARM * 1.6, 9, 7), 'lamp', True); put(k, g, 'stool', (X(x1 - .35), Y + 1.5, zf + .30), 0, 1.1, 3); k.add(g, tube([(X(x1 - .35), Y + 1.5, zf + .75), (X(x1 - .35), Y + 1.5, zf + .96)], [.05, .02], 8, BRASS), 'metal', True)
    k.add(g, slab((X((s0 + s1) / 2), Y + .42, zf + .19), (.95, .55, .38), .02, (3, 2, 2), None, WOODC * .95, .006, .8, 4), 'wood')                    # the box he stands on, for the view
def gran_hall(ps):
    """what there is behind the side door: a mat, a coat, and the bottom of the stairs"""
    k = place.K; g = 'H'; o, d_ = ps(1.62, 0, 0), 1.45; wc = hexc('#d9b98a'); B = lambda u, y, z: np.array([o[0] - y, o[1] + u, z])
    k.add(g, facing(sheet(lambda u, v: B(-.22 + 1.32 * u, .10 + d_ * v, .02), 5, 5, WOODC, (1.4, 1.6)), UP), 'wood'); k.add(g, facing(sheet(lambda u, v: B(-.22 + 1.32 * u, .10 + d_, 2.3 * v), 5, 6, wc, (1.3, 2)), (1, 0, 0)), 'plaster'); k.add(g, facing(sheet(lambda u, v: B(-.22 + 1.32 * u, .10 + d_ * v, 2.25), 4, 4, WHITE * .85, (1.3, 1.4)), -UP), 'plaster')
    for u, n in ((-.22, 1), (1.10, -1)): k.add(g, facing(sheet(lambda a, v: B(u, .10 + d_ * a, 2.3 * v), 4, 6, wc * .96, (1.4, 2)), (0, n, 0)), 'plaster')
    for j in range(5): k.add(g, plank(B(.30, .75 + .16 * j, .17 * (j + 1)), B(1.10, .75 + .16 * j, .17 * (j + 1)), .20, .04, UP, WOODC * 1.05, n=2), 'wood'); k.add(g, plank(B(.30, .67 + .16 * j, .17 * j + .085), B(1.10, .67 + .16 * j, .17 * j + .085), .17, .02, (1, 0, 0), WHITE * .9, n=2), 'wood')
    k.add(g, facing(sheet(lambda a, v: B(.46 + .5 * a, .20 + .42 * v, .032), 5, 4, ROSE * .9, (2, 2)), UP), 'knit'); place.light(*B(.35, .7, 1.95), 9, (1, .74, .42)); k.group('L', light='none'); k.add('L', ball(B(.35, .75, 2.05), .07, WARM * 1.5, 8, 6), 'lamp', True); k.add(g, tube([B(.35, .75, 2.05), B(.35, .75, 2.25)], [.01] * 2, 4, SOOT), 'metal')
    k.add(g, tube([B(-.17, .55, 1.62), B(-.10, .55, 1.62)], [.02, .03], 6, BRASS), 'metal', True); k.add(g, tube([B(-.13, .55, 1.62), B(-.10, .55, 1.40), B(-.09, .55, 1.0), B(-.09, .55, .72)], [(.03, .05), (.10, .19), (.09, .21), (.10, .25)], 9, hexc('#7a4a62'), ex=(1, 0, 0)), 'canvas', True)

def row(origin, bearing, z=0., solid=True, supper=True, stop=True, lights=1., bow=.55, only=None, tram=None):
    """put the street down. returns a namespace: W(s, t, z) -> world, x0/x1 (its ends along s), T and S (unit vectors: out of the doors, and to the right), house (list of dicts)"""
    a = math.radians(bearing); T = np.array([math.sin(a), math.cos(a), 0.]); S = np.array([-T[1], T[0], 0.]); o = np.array([*origin[:2], z], float); tot = sum(h['w'] + GAP for h in HOUSES) - GAP; x0 = -tot / 2; rz = math.atan2(S[1], S[0]); W_ = lambda s, t, h=0.: o + S * s + T * t + UP * h
    R = types.SimpleNamespace(W=W_, T=T, S=S, x0=x0, x1=-x0, rz=rz, bearing=bearing, house=[], o=o); s = x0
    for i, h in enumerate(HOUSES):
        w = h['w']; m = s + w / 2; back = bow * (1 - (2 * m / tot) ** 2); yaw = -.10 * (2 * m / tot) + [0, .02, -.03, .02, -.02, .0][i]; cs, sn = math.cos(yaw), math.sin(yaw)          # a shallow bow, so that they can all see the table
        H_ = FIRST + h['st'] * (h['n'] - 1); fx0 = bent(w, DEEP, H_, *h['bend'])
        def fx(v, m=m, w=w, back=back, cs=cs, sn=sn, fx0=fx0): v = fx0(v); x, y = v[..., 0] - w / 2, v[..., 1]; X, Y = x * cs - y * sn, x * sn + y * cs + back; return o + S * (m + X)[..., None] - T * Y[..., None] + UP * v[..., 2:3] if v.ndim > 1 else o + S * (m + X) - T * Y + UP * v[2]
        gran = i == 5; name = f'row_{i}'; c = fx(np.array([w / 2, DEEP / 2, 0.]))
        if only is None or i in only:
            with Yard() as Q:
                top, z_ = tall(i, h, (1, .73) if i == 2 else None, gran);
                if i == 2: L_ = w + .2; hh = 1.10; zc = FIRST + h['st'] * .54; pike_room(top[1], .73 * L_ - .53, .73 * L_ + .53, zc - .55, zc + .55)
                if gran:
                    ps = R.gran = top['side']; gran_hall(ps); plain = hexc('#b99468'); place.door('gran_door', ps, 1.62, 2.50, .0, 2.0, plain, hinge=1, style='planks', out=-.02); casing('H', ps, 1.62, 2.50, 0, 2.0, hexc('#d9c39c'), .13, (1,), .24); place.K.add('H', slab(ps(2.06, .06, .34), (.50, 1.2, .16), .03, (2, 3, 2), None, np.array([1.02, .95, .84]), .012, .5, 8), 'oldstone', True)
                    p = ps(1.62 - .065, sum(signs.GROWN) / 2, .140); place.sign('H', 'lr_pencil', p, .118, signs.GROWN[1] - signs.GROWN[0], (0, 1, 0), UP, frame=False)                                     # up the left-hand side of the frame
                    if 'lr_new' in signs.UV: b0, b1, xx = signs.NEW; place.sign('newmark', 'lr_new', ps(1.62 - .065 + .118 * xx / 2, (b0 + b1) / 2, .1425), .118 * (1 - xx), b1 - b0, (0, 1, 0), UP, frame=False)
                    bracket('H', ps(2.06, 2.42, .12), (1, 0, 0), 12); put(place.K, 'H', 'plant', ps(2.86, 0, .36), 0, 1.7, 6); put(place.K, 'H', 'boots', ps(1.25, 0, .30), math.pi / 2, .9, 8)
                if i == 0: place.sign('H', 'lr_name', top[1](w * .5, FIRST + .30, .135), 1.02, .25, (1, 0, 0), UP, frame=False)
            Q.turn = rz + yaw * 1.; Q.lamps = [(p, e * lights, c_, r) for p, e, c_, r in Q.lamps]; Q.carry(fx, {'main': name, 'H': name, 'L': f'rowl_{i}', 'L2': f'lamp_{i}'}, c)
        mid = fx(np.array([w / 2, DEEP / 2, 0.])); R.house.append(dict(name=name, s=m, w=w, back=back, yaw=yaw, h=H_, fx=fx, c=mid))
        dx = (.27 if i % 2 == 0 else .73) * w; p = fx(np.array([dx, -1.25, 0.])); at(f'row_door_{i}', p[0], p[1], (bearing + 180) % 360, z=z)
        if solid:
            rot = rz + yaw; K.box(c[0], c[1], w / 2 + .10, DEEP / 2 + .10, rot, z - 1, z + H_, 'plaster', id=name); l = fx(np.array([w - .1, -1.5, 0.])); K.cyl(l[0], l[1], .13, z - .5, z + 2.7, 'metal', id=f'lamppost_{i}')
            st = fx(np.array([dx, -.30, 0.])); K.box(st[0], st[1], .56, .20, rot, z - .5, z + .30, 'stone', stair=1); st = fx(np.array([dx, -.46, 0.])); K.box(st[0], st[1], .67, .36, rot, z - .5, z + .15, 'stone', stair=1)
        s += w + GAP
    g5 = R.house[5]['fx']; w5 = HOUSES[5]['w']; p, e = g5(np.array([w5 + 1.35, 2.06 - .0, 0.])), g5(np.array([w5, 2.06, 0.])); v = e - p; at('gran_side', p[0], p[1], math.degrees(math.atan2(v[0], v[1])), z=z)
    if supper: _supper(R, z, solid, 3.05 if supper is True else supper)                      # supper=2.6: how far out from the fronts the tables are
    if stop: _stop(R, z, solid, tram)
    k = place.K; swap = dict(felt='canvas', knit='canvas', glass='metal', clay='plaster')                    # every kind of paint on a house is one more errand for the machine
    for g in [h['name'] for h in R.house] + ['row_supper', 'row_cups', 'row_stop']:
        if g not in k.g: continue
        l = [(*q[:4], swap.get(q[4], q[4]), q[5]) for q in k.g[g]['parts']]; k.g[g]['parts'] = [q for q in l if q[4] != 'lamp']; lamps = [q for q in l if q[4] == 'lamp']
        if lamps: to = g.replace('row_', 'rowl_') if g[-1].isdigit() else 'g_lamp2'; k.group(to, light='none'); k.g[to]['parts'] += lamps
    return R

def _supper(R, z, solid, t0=3.05):
    """one long table made of four that were never introduced, and a chair for everybody, none of them related"""
    q = np.random.default_rng(88); g, u = 'row_supper', 'row_cups'; W_ = R.W; s = -3.6; K.group(g, W_(1.2, t0)); K.group(u, W_(1.2, t0)); K.group('row_candles', W_(1.2, t0), light='none', parent=u); P.dark.add('row_candles'); cloths = [CREAM * 1.08, hexc('#c98a72'), hexc('#9db39a'), hexc('#e6cf9a')]; n = 0; R.seats = []; rz = R.rz
    for i, (L_, h, wd) in enumerate(((2.3, .74, .86), (1.7, .70, .74), (2.6, .78, .90), (1.9, .72, .80))):
        t1 = t0 + q.normal(0, .05); yaw = q.normal(0, .03); A_ = lambda x, y, zz=0.: W_(s + L_ / 2 + (x * math.cos(yaw) - y * math.sin(yaw)), t1 - (x * math.sin(yaw) + y * math.cos(yaw)), zz); c = cloths[i]
        for x in (-1, 1):
            for y in (-1, 1): K.add(g, plank(A_(x * (L_ / 2 - .16), y * (wd / 2 - .12), 0), A_(x * (L_ / 2 - .20), y * (wd / 2 - .14), h - .03), .07, .07, R.S, WOODC * .9, n=2), 'wood')
        K.add(g, plank(A_(-L_ / 2, 0, h - .02), A_(L_ / 2, 0, h - .02), wd, .045, UP, WOODC, n=5), 'wood')
        def top(a, b): x, y = (a - .5) * (L_ - .06), (b - .5) * (wd + .52); over = max(0, abs(y) - wd / 2 - .02); return A_(x, math.copysign(min(abs(y), wd / 2 + .02 + over * .18), y), h + .012 - over * .92 + .012 * math.sin(a * 23 + i) * (over > 0))
        K.add(g, facing(sheet(top, 9, 11, lambda a, b: c * (.93 + .10 * math.sin(a * 40 + b * 9) * (i % 2)), (L_ * .9, 1.2)), UP), 'canvas', True)
        for y in (-1, 1):
            k = int(L_ / .62)
            for j in range(k):
                x = (j + .5) / k * L_ - L_ / 2 + q.normal(0, .03); p = A_(x, y * (wd / 2 - .17), h + .018); kd = ['chair', 'stool', 'chair', 'chair'][q.integers(4)]; far = A_(x, y * (wd / 2 + q.uniform(.24, .36)), 0); R.seats.append((far, y)); pc = [CREAM * 1.1, hexc('#a9c0b8'), hexc('#d9a48c'), CREAM][q.integers(4)]
                put(K, g, kd, far, rz + (0 if y > 0 else math.pi) + q.normal(0, .16), 1., int(q.integers(99)), ['wood', 'teal', 'terra', 'mustard', 'dark', 'cream'][q.integers(6)]); K.add(u, lathe(p, [(.055, 0), (.105, .010), (.112, .016), (.05, .010)], pc, 12), 'clay', True); K.add(u, lathe(p + UP * .012, [(.045, 0), (.070, .030), (.066, .030), (.035, .010)], pc * .92, 10), 'clay', True)
                side = A_(x + .17, y * (wd / 2 - .20), h + .018); put(K, u, 'cup', side, q.uniform(0, 6), .9, int(q.integers(99))); K.add(u, plank(p - R.S * .145 - R.T * .06, p - R.S * .145 + R.T * .08, .016, .006, UP, SILVER, n=2), 'metal'); n += 1
        for j in range(max(2, int(L_ / .8))):
            x = (j + .5) / max(2, int(L_ / .8)) * L_ - L_ / 2; kd = ['teapot', 'jug', 'loaf', 'pie', 'bottle', 'plant', 'loaf', 'pie'][(i * 3 + j) % 8]; p = A_(x + q.normal(0, .04), q.normal(0, .05), h + .018)
            if kd == 'loaf': K.add(u, slab(p + UP * .055, (.24, .13, .12), .055, (3, 3, 3), rotm(0, 0, rz + q.normal(0, .5)), hexc('#c98a4a'), .01, .9, j), 'felt', True)
            elif kd == 'pie': K.add(u, lathe(p, [(.13, 0), (.165, .06), (.17, .065), (.15, .075), (.08, .095), (.0, .10)], np.array([hexc('#b9c4bc'), hexc('#b9c4bc'), hexc('#d9a45c'), hexc('#d9a45c'), hexc('#c98a4a'), hexc('#c98a4a')]), 16), 'felt', True)
            else: put(K, u, kd, p, q.uniform(0, 6), 1.05, int(q.integers(99)))
        for x in (-.32, .36):
            p = A_(x * L_, q.normal(0, .06), h + .018); hc = q.uniform(.12, .20); K.add(u, lathe(p, [(.05, 0), (.055, .008), (.018, .014), (.022, .035)], BRASS, 10), 'metal', True); K.add(u, lathe(p + UP * .02, [(.017, 0), (.016, hc), (.008, hc + .004)], WHITE * 1.1, 8), 'plaster', True); K.add('row_candles', ball(p + UP * (hc + .055), (.012, .012, .032), FLAME * 1.1, 7, 6), 'lamp', True)
            if x > 0: light(*(p + UP * (hc + .10)), 7, r=.04)
        if solid: c_ = A_(0, 0); K.box(c_[0], c_[1], L_ / 2, wd / 2, rz + yaw, z - .5, z + h + .02, 'wood', id='supper', climb=1)
        s += L_ + .03
    R.table = (-3.6, s, t0)

def _stop(R, z, solid, tram=None):
    """the tram stop. worn boards, a bench, a roof with an opinion, and somewhere underneath, stone. tram: the name of the mark that is in the stone, behind two loose boards (`stop_b0`, `stop_b1`)"""
    g = 'row_stop'; W_ = R.W; s0, t0 = R.x0 + 2.3, 7.05; K.group(g, W_(s0, t0)); rz = R.rz; X = lambda x, y, h=0.: W_(s0 + x, t0 + y, h); S, T = R.S, R.T; wood = hexc('#b08a5e'); q = np.random.default_rng(6); hw, hd, pl = 1.75, .72, .34
    # it faces the houses: people sit with their backs to the sea and watch for the tram
    K.add(g, slab(X(0, 0, pl / 2 - .06), (2 * hw, 2 * hd, pl + .06), .05, (8, 4, 3), rotm(0, 0, rz), np.array([1.0, .93, .82]), .02, .45, 4), 'oldstone', True)
    for i in range(9): y = -hd + .08 + i * .162; K.add(g, plank(X(-hw - .05 + q.normal(0, .03), y, pl + .022), X(hw + .05 + q.normal(0, .03), y, pl + .022 + q.normal(0, .004)), .152, .038, UP, wood * q.uniform(.86, 1.12), n=6, bow=q.normal(0, .006)), 'wood')
    for x in (-hw + .16, hw - .16): K.add(g, plank(X(x, hd - .18, pl), X(x + .03, hd - .20, 2.72), .13, .13, S, TEAL * .92, n=5), 'wood'); K.add(g, plank(X(x, hd - .24, 2.10), X(x, -.42, 2.62), .09, .08, S, TEAL * .85), 'wood')
    roof(g, X(0, .06)[:2], S[:2], 2 * hd - .1, 2 * hw - .1, z + 2.66, .62, .26, .10, RED * .78, 4, (0, .10)); K.add(g, plank(X(-hw, hd - .19, 2.66), X(hw, hd - .19, 2.66), .13, .12, UP, TEAL * .92, n=5), 'wood')
    for h in (.98, 1.20, 1.42, 1.64): K.add(g, plank(X(-hw + .18, hd - .14, h), X(hw - .18, hd - .14, h + q.normal(0, .01)), .19, .03, T, wood * q.uniform(.85, 1.05), n=5), 'wood')
    for x in (-1.0, 1.0): K.add(g, plank(X(x, hd - .52, pl), X(x, hd - .50, pl + .42), .07, .30, S, wood * .8, n=2), 'wood')
    for y in (.0, .13, .26): K.add(g, plank(X(-1.25, hd - .66 + y, pl + .44), X(1.25, hd - .66 + y, pl + .44), .115, .035, UP, wood * 1.05, n=5), 'wood')
    p = X(-hw - .42, -.35); K.add(g, tube([p, p + UP * 2.95 + S * .05], [.05, .04], 8, IRON * 1.2), 'metal', True); K.add(g, lathe(p, [(.16, 0), (.15, .08), (.07, .16), (.05, .3)], IRON * 1.2, 10), 'metal', True); K.add(g, ball(p + UP * 3.02 + S * .05, .07, BRASS, 8, 6), 'metal', True)
    for k, n in ((1, -T), (-1, T)): sign(g, 'lr_stop', p + UP * 2.62 + S * .04 + n * .055, 1.18, .33, np.cross(UP, n), UP, back=TEAL * .7, off=.014)
    sign(g, 'lr_time', p + UP * 1.62 - T * .07, .34, .42, np.cross(UP, -T), UP, back=TEAL * .7, off=.014); put(K, g, 'suitcase', X(1.0, hd - .50, pl + .46), rz + .2, .8, 11); put(K, g, 'umbrella', X(-.7, hd - .30, pl + .46), rz + .4, .9, 3)
    lantern(*(X(0, .0, 2.36)), s=.9, e=26, g=g)
    n = -T; fy = -hd - .062                                              # the front of it: boards, so that nobody has to look at the stone
    for i, x in enumerate((-1.36, -.86, .86, 1.36)): K.add(g, plank(X(x, fy, .01), X(x + q.normal(0, .01), fy + .006, pl - .01), .47, .03, n, wood * q.uniform(.80, 1.0), n=2), 'wood')
    for i, x in enumerate((-.31, .31)):
        b = f'stop_b{i}'; K.group(b, X(x, fy, .02)); K.add(b, plank(X(x, fy - .004, .012), X(x + (.012, -.018)[i], fy - .004, pl - .004), .56, .028, n, wood * (1.10, .92)[i], n=3), 'wood'); P.hide.add(b)
        for yy in (.07, .27): K.add(b, ball(X(x + (-.2, .2)[i], fy - .022, yy), (.011,) * 3, IRON * 1.6, 6, 4), 'metal', True)
    if tram: c = X(0, -hd - .012, .178); K.add(g, slab(X(0, -hd + .02, .17), (1.12, .06, .33), .02, (4, 2, 3), rotm(0, 0, rz), np.array([.96, .90, .80]), .006, .5, 12), 'oldstone', True); mark(tram, X(0, -hd - .022, .178), np.cross(UP, n), UP, np.array([1.0, .90, .74]), stamp='lantern')
    R.stop = types.SimpleNamespace(X=X, hw=hw, hd=hd, top=pl + .04, s=s0, t=t0)
    if solid: c = X(0, 0); K.box(c[0], c[1], hw + .04, hd + .02, rz, z - 1, z + pl + .04, 'wood', stair=1, id='stop'); c = X(0, hd - .16); K.box(c[0], c[1], hw, .10, rz, z - 1, z + 2.5, 'wood', id='stopback'); c = X(0, hd - .53); K.box(c[0], c[1], 1.25, .20, rz, z, z + pl + .46, 'wood', id='bench', climb=1); K.cyl(p[0], p[1], .11, z - .5, z + 2.9, 'metal', id='stoppost')
    q_ = X(0, -hd - .75); at('row_stop', q_[0], q_[1], R.bearing, z=z)

def rails(R, s0, s1, t=4.9, z=0., g='st_rails', gauge=.94, col=None):
    """set in the street, and polished by the memory of the thing. z: above the street, which R.W already knows the height of"""
    c = SILVER * .9 if col is None else col
    for y in (-gauge / 2, gauge / 2):
        K.add(g, plank(R.W(s0, t + y, z + .012), R.W(s1, t + y, z + .012), .065, .05, UP, c, n=max(2, int(abs(s1 - s0) / 1.2))), 'metal'); K.add(g, plank(R.W(s0, t + y * .86, z + .002), R.W(s1, t + y * .86, z + .002), .05, .03, UP, SOOT, n=max(2, int(abs(s1 - s0) / 1.2))), 'metal')
