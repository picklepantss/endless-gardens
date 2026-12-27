"""The bench where everybody else in the kingdom is made. A Folk is a Puppet with the crew's bones and any proportions you like.
People here are made of what gets lost: glove leather, map linen, painted wood, tram tickets, wool."""
from sculpt import *
WOOD, BRASS, IRON, INK, CREAM, PAPER = hexc('#a5714a'), hexc('#dca747'), hexc('#5f5a52'), hexc('#33283a'), hexc('#efe0bd'), hexc('#f0dfb8')
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def A3(*p): return np.array(p, float)
IDLE = {'uarm': (-.08, 0, .10), 'farm': (-.35, 0, 0), 'fing': (-.25, 0, 0)}          # how the game has people stand (actor.js); z is outwards

class Folk(Puppet):
    def __init__(s, name, hip=.52, chest=.84, neck=1.0, sh=.16, ua=.22, fa=.20, hx=.08, eye=(.07, -.15, 1.2), er=.045, jaw=(-.05, 1.08), nose=None, ear=None, hy=0., sprout=None, whisk=None, knee=None, seat=None, seed=1, an=.055, splay=(.22, .10), q=1.):
        super().__init__(name); s.rng = np.random.default_rng(seed); s.an = an; s.q = q; s.stride = 1.; s.body = None;                       # q: how finely it is made. the ones who come in crowds are made at .7
        s.hip, s.chest, s.neck, s.er, s.sh = hip, chest, neck, er, sh; B = s.bone
        s.sz = chest + .30 * (neck - chest); s.H = A3(0, hy, neck); s.E = {}; s.arms = {}; s.legs = {}
        B('root', (0, 0, 0)); B('hips', (0, 0, hip), 'root'); B('spine', (0, 0, hip + .35 * (chest - hip)), 'hips'); B('chest', (0, hy * .4, chest), 'spine'); B('head', s.H, 'chest'); B('jaw', (0, jaw[0], jaw[1]), 'head')
        if nose is not None: B('nose', nose[0], 'head'); B('nose2', nose[1], 'nose')
        if sprout is not None: B('sprout', sprout[0], 'head'); B('sprout2', sprout[1], 'sprout')
        for q, n in ((1, 'L'), (-1, 'R')):
            m = A3(q, 1, 1); e = m * eye; s.E[n] = e; B('eye' + n, e, 'head'); B('lid' + n, e, 'head')
            if ear is not None: B('ear' + n, m * ear, 'head')
            if whisk is not None: B('whisk' + n, m * whisk, 'head')
            p0, p1 = splay; a = A3(q * sh, 0, s.sz); b = a + A3(q * ua * p0, .012, -ua * (.97 if p0 == .22 else math.sqrt(max(.1, .99 - p0 * p0)))); c = b + A3(q * fa * p1, -.042, -fa * (.98 if p1 == .10 else math.sqrt(max(.1, .97 - p1 * p1)))); s.arms[n] = (a, b, c)
            B('uarm' + n, a, 'chest'); B('farm' + n, b, 'uarm' + n); B('hand' + n, c, 'farm' + n); B('fing' + n, c - [0, .008, .34 * fa], 'hand' + n)
            if seat is None: h, k, f = A3(q * hx, 0, hip), A3(q * hx * 1.06, -.008, hip * .53), A3(q * hx * 1.1, 0, an)
            else: h, k, f = A3(q * hx, 0, hip), m * seat[0], m * seat[1]          # sitting down is how he stands
            s.legs[n] = (h, k, f); B('thigh' + n, h, 'hips'); B('shin' + n, k, 'thigh' + n); B('foot' + n, f, 'shin' + n)
    # ---- weights
    def armline(s, n, upto=1., m=None):
        """the way an arm hangs, with a shoulder on it instead of a corner"""
        a, b, c = s.arms[n]; q = 1 if n == 'L' else -1; w = a[2] - b[2]; K = [a - [q * s.sh * .42, 0, -w * .045], a + [q * w * .02, 0, -w * .03], a + (b - a) * .30, a + (b - a) * .72, b, b + (c - b) * .45, c]; P_ = bez(K, 49); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]); i0 = d[8]; e = i0 + (d[-1] - i0) * upto; x = np.linspace(0, e, m or (11 if s.q == 1 else 9)); L = A3(np.linalg.norm(b - a), np.linalg.norm(c - b))
        Q = np.stack([np.interp(x, d, P_[:, k]) for k in range(3)], -1); f = np.clip((x - i0) / (d[-1] - i0), 0, 1); return Q, f, L[0] / L.sum()          # points, how far down the arm each one is, where the elbow comes
    def bw(s, p=3): h, c, n = s.hip, s.chest, s.neck; return s.seg_w([('hips', (0, 0, h - .3 * (c - h)), (0, 0, h + .08 * (c - h))), ('spine', (0, 0, h + .3 * (c - h)), (0, 0, h + .62 * (c - h))), ('chest', (0, 0, c - .06 * (c - h)), (0, 0, n))], p)
    def aw(s, n, p=6): a, b, c = s.arms[n]; q = 1 if n == 'L' else -1; return s.seg_w([('chest', (q * .02, 0, s.sz), (q * s.sh * .7, 0, s.sz)), ('uarm' + n, a, b), ('farm' + n, b, c)], p)
    def lw(s, n, p=5): h, k, f = s.legs[n]; return s.seg_w([('hips', h + [0, 0, .06], h), ('thigh' + n, h + (k - h) * .2, k + (h - k) * .08), ('shin' + n, k + (f - k) * .08, f)], p)
    def skw(s, p=3):                                          # coats and skirts mostly follow the hips, and a little of whichever leg is under them
        f0 = s.bw(p)
        def f(v):
            w = f0(v); t = np.clip((s.hip - v[:, 2]) / (s.hip * .8), 0, 1) * .55 if s.q == 1 else sm(s.hip * 1.02, s.hip * .86, v[:, 2]) * .96; kz, fz = s.legs['L'][1][2], s.legs['L'][2][2]; b = 0. if s.q == 1 else np.clip((kz - v[:, 2]) / (kz - fz), 0, 1) * .75
            for k in w: w[k] = w[k] * (1 - t)
            for n in 'LR':
                h = s.legs[n][0]; sd = np.clip(.5 + v[:, 0] / (abs(h[0]) * (3 if s.q == 1 else 2 * s.stride)) * (1 if n == 'L' else -1), 0, 1); w['thigh' + n] = t * sd * (1 - b)
                if s.q < 1: w['shin' + n] = t * sd * b
            return w
        return f
    # ---- pieces
    def clay(s, C, lo, hi, res, tris, mat, w, uv=5, shade=1., post=None): v, f, c = C.mesh(lo, hi, res, tris); c = c if post is None else post(v, c); s.add((v, f, uv_box(v, f, uv), c), mat, w, True, shade); return s
    def torso(s, prof, mat, col, seg=20, uv=(6, 6), n=13, rf=None, cap=True):
        """prof: (z, half width, half depth, y)"""
        if s.q < 1: seg, n = int(seg * .8), max(9, int(n * .8))
        P = np.array([(*q, 0)[:4] for q in prof], float); z = np.linspace(P[0, 0], P[-1, 0], n); R = [(np.interp(q, P[:, 0], P[:, 1]), np.interp(q, P[:, 0], P[:, 2])) for q in z]; y = [np.interp(q, P[:, 0], P[:, 3]) for q in z]
        c = np.array([col((q - z[0]) / (z[-1] - z[0])) if callable(col) else col for q in z]); s.prof = P; s.body = len(s.parts); s.add(tube([(0, yy, q) for q, yy in zip(z, y)], R, seg, c, uv, rfun=rf), mat, s.bw() if s.q == 1 else s.skw()); return s          # what is under a coat has to move the way the coat does, or it comes out
    def on(s, a, z, off=.01):                                 # a point on the body. a: degrees round from the front, + is his left
        P = s.prof; a = math.radians(a); rx, ry, y = (np.interp(z, P[:, 0], P[:, k]) for k in (1, 2, 3)); return A3(math.sin(a) * (rx + off), y - math.cos(a) * (ry + off), z)
    def coat(s, z0, z1, col, line=None, open_=26, flare=.05, mat='canvas', off=.016, wrap=360, skirt=None, uv=(3, 2.4), hem=None, nu=25, nv=13, wave=.010):
        """a coat, a waistcoat or an apron, depending how much of it there is. open_: degrees left undone at the front (negative: how far round an apron goes)"""
        if s.q < 1:
            nu, nv = int(nu * .8), max(5, int(nv * .7))
            if z0 < s.hip and open_ >= 0 and s.body is not None: v = s.parts[s.body][0]; v[:, :2] *= (1 - .13 * sm(s.hip * 1.10, s.hip * .95, v[:, 2]))[:, None]; s.body = None          # breathe in. nobody will see
        def f(u, v, o=off):
            z = z1 + (z0 - z1) * v; low = max(0., (s.hip - z) / max(.05, s.hip - z0)) if z0 < s.hip else 0; a = (open_ / 2 + low * open_ * .25) + u * (360 - open_ - low * open_ * .5) if open_ >= 0 else (u - .5) * -open_ * (1 + .25 * low)
            zz = max(z, s.prof[0, 0] + .01) if z0 < s.prof[0, 0] else z; q = s.on(a, zz, o + flare * low + wave * low * math.sin(u * TAU * 5)); q[2] = z; return q
        c = col if callable(col) else (lambda u, v: col * (.96 + .06 * math.sin(u * 34))); w = s.skw() if z0 < s.hip else s.bw(); q = sheet(f, nu, nv, c, uv); s.add(flip(q), mat, w); ln = line if line is not None else col * .55 if not callable(col) else INK
        q = sheet(lambda u, v: f(u, v, off - max(.012 * min(1, s.neck), off * .55)), nu, nv, ln, uv); s.add(q, mat, w); s.cf = f          # the cloth looks out and the lining looks in. the game only draws the side that is looking at you
        if hem is not None:
            e = [f(0, v) for v in np.linspace(.02, .98, 9)] + [f(u, .975) for u in np.linspace(.02, .98, 22)] + [f(1, v) for v in np.linspace(.98, .02, 9)]; s.add(stitches([p + (p - [0, p[1] * .2, p[2]]) * .02 for p in e], 40, .016, .0024, hem, seed=5), 'felt', w) if s.q == 1 else s.tack([p + (p - [0, p[1] * .2, p[2]]) * .02 for p in e], .022 * max(1, s.neck / .8), .0024 * max(1, s.neck / 1.1), hem, w, .9, seg=3)
        return s
    def sleeve(s, n, r, col, mat='canvas', cuff=None, uv=(5, 5), seg=11, band=None, puff=.05):
        a, b, c = s.arms[n]; q = 1 if n == 'L' else -1; t = np.linspace(0, 1, 11); st = a - [q * s.sh * .30, 0, -.004]; P_ = np.array([np.interp(t, (0, .10, .53, 1), (st[k], a[k], b[k], c[k])) for k in range(3)]).T; r0, r1, r2 = r
        R = np.interp(t, (0, .10, .53, 1), (r0 * .78, r0, r1, r2)) * (1 + puff * np.sin(np.arange(11) * 2.1 + (q > 0))); k = np.array([band if band is not None and i in (4,) else col for i in range(11)]); s.add(tube(P_, R, seg, k, uv), mat, s.aw(n))
        if cuff is not None: d = unit_(c - b); s.add(tube([c - d * r2 * .9, c - d * r2 * .8, c + d * r2 * .15, c + d * r2 * .2], [r2 * .9, r2 * 1.18, r2 * 1.2, r2 * .85], seg, cuff, uv), mat, 'farm' + n)
        return s
    def hand(s, n, col, mat='felt', k=1., fl=1., nf=3, tip=None, fr=1., res=None):
        """palm turned in, thumb forward. fl: how long the fingers have got"""
        w = s.arms[n][2]; q = 1 if n == 'L' else -1; C = Clay(); hc = w - [0, .004, .052 * k]; C.add(ell(hc, (.026 * k, .040 * k, .044 * k)), col); C.add(cap(w + [0, 0, .01 * k], hc, .026 * k, .030 * k), col, .015 * k); sp = .030 * k * (3 / nf) ** .4; T_ = col if tip is None else tip
        for i in range(nf): y = (i - (nf - 1) / 2) * sp * (2 if nf == 2 else 1); r_ = .0135 * k * fr * (3 / nf) ** .3; b = hc + [0, y, -.026 * k]; C.add(path([b, b + [q * .004 * k, y * .22, -.042 * k * fl], b + [-q * .008 * k, y * .28, -.074 * k * fl], b + [-q * .024 * k, y * .26, -.096 * k * fl]], [r_ * 1.15, r_ * 1.05, r_, r_ * .92]), mix(col, T_, .6), .008 * k)
        C.add(path([hc + [0, -.030 * k, .012 * k], hc + [-q * .010 * k, -.060 * k, -.012 * k * fl], hc + [-q * .020 * k, -.068 * k, -.040 * k * fl]], [.016 * k * fr, .0145 * k * fr, .013 * k * fr]), mix(col, T_, .5), .010 * k); L = .135 * k * max(fl, 1)
        v, f, c = C.mesh(hc - [.08 * k, .11 * k, L + .02 * k], hc + [.08 * k, .09 * k, .075 * k], res or .0085 * k, int(560 * (1 + .25 * (nf - 3)) * (1 if s.q == 1 else .57))); s.add((v, f, uv_box(v, f, 6), c), mat, s.seg_w([('hand' + n, w, hc), ('fing' + n, hc - [0, 0, .055 * k], hc - [0, 0, .11 * k * fl])], 4)); return s
    def leg(s, n, r, col, mat='canvas', uv=(5, 5), seg=11, bands=None, stripe=None):
        if s.q < 1: seg = min(seg, 9)
        h, k, f = s.legs[n]; t = np.linspace(0, 1, 8); P_ = np.array([np.interp(t, (0, .5, 1), (h[j], k[j], f[j])) for j in range(3)]).T; R = np.interp(t, (0, .5, 1), r) * (1 + .03 * np.sin(np.arange(8) * 2.4)); c = np.array([bands[i % len(bands)] for i in range(8)]) if bands is not None else col; s.add(tube(P_, R, seg, c, uv) if stripe is None else tick(tube(P_, R, len(stripe) * 4, (1, 1, 1), uv), 8, stripe), mat, s.lw(n)); return s
    def ankle(s, n, r, up, col, mat='knit'):
        """as much leg as anybody is going to see under a long skirt"""
        h, k, f = s.legs[n]; d = unit_(k - f); s.add(tube([f, f + d * up * .5, f + d * up], [r * .92, r, r * 1.1], 8, col, (5, 5), capA=False, capB=False), mat, 'shin' + n); return s
    def shoe(s, n, col, k=1., L=1., mat='wood', sole=None, up=.0, w=1., toe=0.):
        f = s.legs[n][2]; x, y0, z0 = f[0], f[1], f[2] - s.an; q = 1 if n == 'L' else -1; C = Clay(); x += q * .004; C.add(ell((x, y0 + .006, z0 + .044 * k), (.046 * k * w, .060 * k, .046 * k)), col); C.add(ell((x + q * .005, y0 - .062 * k * L, z0 + .034 * k), (.049 * k * w, .076 * k * L, .038 * k)), col, .03 * k)
        if toe: C.add(path([(x + q * .005, y0 - .12 * k * L, z0 + .035 * k), (x + q * .006, y0 - .175 * k * L, z0 + .060 * k), (x + q * .006, y0 - .190 * k * L, z0 + (.075 + toe) * k)], [.026 * k, .018 * k, .010 * k]), col, .02 * k)
        if up: C.add(cap((x, y0 + .004, z0 + .05 * k), (x, y0 + .006, z0 + (.05 + up) * k), .046 * k, .052 * k), col, .015 * k)
        C.cut(ell((x, y0 + .010, z0 + (.098 + up) * k), (.036 * k, .040 * k, .030 * k)), .008 * k, col * .5); C.cut(rbox((x, y0, z0 - .047 * k), (.2 * k, .5 * k * L, .05 * k), .003), .003); 
        if sole is not None: C.tint(rbox((x, y0, z0), (.2 * k, .5 * k * L, .016 * k), .002), sole, .006)
        v, f_, c = C.mesh((x - .08 * k * w, y0 - .24 * k * L, z0 - .01), (x + .08 * k * w, y0 + .10 * k, z0 + (.13 + up + toe) * k), .009 * k, 560 if s.q == 1 else 300); s.add((v, f_, uv_box(v, f_, 4), c), mat, 'foot' + n); return s
    # ---- the face. eyes first
    def eyes(s, mat='eye_crew', lid=WOOD, lmat='wood', low=None, half=1.5, lash=None, k=1.10, w='head', flat=None, seg=14, rim=None):
        if s.q < 1: seg = 11
        sh_ = 1. if s.q == 1 else .45                          # eyelids keep out of the shade, or nobody has a face past ten paces
        for n, e in s.E.items():
            q = 1 if n == 'L' else -1; R = s.er; s.add(eyeball(e, R) if s.q == 1 else frontball(e, R), mat, 'eye' + n); c = lid if callable(lid) else (lambda p, lid=lid: lid * (.94 + .08 * math.sin(p[0] * 26))); s.add(flip(ball(e, R * k, c, seg, 7 if s.q == 1 else 5, rotm(-2.0, 0, 0), (0, half))), lmat, 'lid' + n, True, sh_); R_ = rotm(-2.0, 0, 0)
            s.add(tube([e + R_ @ (A3(math.sin(half) * math.cos(a), -math.cos(half), math.sin(half) * math.sin(a)) * R * (k + .015)) for a in np.linspace(math.pi + .2, TAU - .2, 10 if s.q == 1 else 7)], [R * .085] * (10 if s.q == 1 else 7), 5 if s.q == 1 else 4, rim if rim is not None else (lid if not callable(lid) else INK) * .55), lmat, 'lid' + n, True, sh_)
            if low is not None: s.add(flip(ball(e, R * (k + .02), low, 12 if s.q == 1 else 10, 4 if s.q == 1 else 3, rotm(1.95, 0, 0), (0, 1.10))), lmat, w, True, sh_)
            if lash is not None:
                for a in np.linspace(math.pi + .35, TAU - .35, 6 if s.q == 1 else 4): p = e + R_ @ (A3(math.sin(half) * math.cos(a), -math.cos(half), math.sin(half) * math.sin(a)) * R * k); d = unit_(p - e + A3(0, -.3, .1) * R); s.add(tube([p, p + d * R * .5, p + d * R * .8 + A3(0, 0, R * .25)], [R * .07, R * .05, R * .01], 4 if s.q == 1 else 3, lash, capA=s.q == 1, capB=s.q == 1), 'hair', 'lid' + n)
        return s
    def specs(s, R, y, r=.0065, col=BRASS, dx=0., dz=0., temple=.16, bridge=.02, glint=True):
        P_ = []
        for n, e in s.E.items():
            q = 1 if n == 'L' else -1; c = A3(e[0] + q * dx, y, e[2] + dz); s.add(tube([c + A3(math.cos(a), 0, math.sin(a)) * R for a in np.linspace(0, TAU, 25 if s.q == 1 else 16)], [r] * (25 if s.q == 1 else 16), 6 if s.q == 1 else 4, col, capA=s.q == 1, capB=s.q == 1), 'metal', 'head'); P_.append(c)
            if temple: s.add(tube([c + [q * R, 0, .1 * R], c + [q * (R + .012), temple * .5, .12 * R], c + [q * (R + .004), temple, -.02]], [r * .85] * 3, 5 if s.q == 1 else 4, col, capA=s.q == 1, capB=s.q == 1), 'metal', 'head')
            if glint: s.add(tube([c + A3(math.cos(a), -.012, math.sin(a)) * R * .82 for a in np.linspace(1.9, 2.75, 6)], [(R * .035 * math.sin(math.pi * (i + .6) / 6.2), .0012) for i in range(6)], 5, A3(1.6, 1.5, 1.3), ex=(1, 0, 1)), 'plaster', 'head', shade=0)
        a, b = P_; s.add(tube([a - [R, 0, 0], (a + b) / 2 + [0, -.008, bridge], b + [R, 0, 0]], [r] * 3, 6, col), 'metal', 'head'); return s
    def brow(s, L, r, col, up=.02, out=.03, dy=-.02, dz=.06, droop=.0, mat='hair', n=1, w='head', inn=0.):
        for m, e in s.E.items():
            q = 1 if m == 'L' else -1
            for i in range(n): j = s.rng.normal(0, .004, 3); s.add(tube([e + [-q * L * .45, dy, dz - .012 * min(1, L / .05) + inn] + j, e + [q * .0, dy - .012, dz + up] + j, e + [q * L * .5, dy + .01, dz + up * .5 - droop * .4], e + [q * (L * .75 + out), dy + .035, dz - droop]], [(r * .7, r), (r * 1.1, r * 1.5), (r, r * 1.2), (r * .15, r * .2)], 7, col * s.rng.uniform(.92, 1.08)), mat, w)
        return s
    def loops(s, pts, L, r, col, mat='knit', w='head', dr=(0, 0, -1), seg=4, vary=.25, wide=.55, flop=.35):
        """wool, in loops, like a bath mat that has been kind to people. pts: (root, outward)"""
        for p, d in pts:
            p, d = A3(*p), unit_(A3(*d)); l = L * s.rng.uniform(1 - vary, 1 + vary); D = unit_(A3(*dr) + s.rng.normal(0, .12, 3)); sd = unit_(np.cross(d, D)) * l * wide * .5 * s.rng.uniform(.7, 1.2); c = col * s.rng.uniform(.82, 1.14)
            s.add(tube([p - d * r - sd * .35, p + d * l * flop - sd * .8 + D * l * .30, p + d * l * flop * .95 - sd + D * l * .75, p + d * l * flop * .85 + D * l * 1.0, p + d * l * flop * .95 + sd + D * l * .75, p + d * l * flop + sd * .8 + D * l * .30, p - d * r + sd * .35], [r * .8, r, r * 1.05, r * 1.08, r * 1.05, r, r * .8], seg, c, (9, 9), capA=False, capB=False), mat, w)
        return s
    def bighead(s, k):
        """heads are never big enough the first time"""
        hd = {'head'}; [hd.add(b) for _ in range(5) for b, (h, p) in s.bones.items() if p in hd]; H = s.H; s.parts = [(v + (sum((np.asarray(ww) for b, ww in w.items() if b in hd), np.zeros(len(v))) / sum(np.asarray(ww) for ww in w.values()))[:, None] * (k - 1) * (v - H), f, u, c, m, w, sm, sh) for v, f, u, c, m, w, sm, sh in s.parts]
        for b in hd - {'head'}: s.bones[b] = (H + k * (s.bones[b][0] - H), s.bones[b][1])
        return s
    def locks(s, pts, L, r, col, mat='hair', w='head', dr=(0, 0, -1), curl=.02, seg=5, vary=.3):
        """tufts. pts: (root, outward direction)"""
        for i, (p, d) in enumerate(pts): p, d = A3(*p), unit_(A3(*d)); l = L * s.rng.uniform(1 - vary, 1 + vary); j = s.rng.normal(0, curl, 3); D = A3(*dr); s.add(tube([p - d * r, p + d * l * .28 + D * l * .08 + j * .4, p + d * l * .42 + D * l * .45 + j, p + d * l * .40 + D * l * .92 + j * 1.6], [r * .9, r * 1.1, r * .8, r * .10], seg, col * s.rng.uniform(.88, 1.1), (4, 4)), mat, w)
        return s
    def fluff(s, pts, L, r, col, mat='felt', w='head', seg=4, vary=.25, up=0., tip=None):
        """short and soft and pointing outwards, like a chick or a powder puff"""
        for p, d in pts: p, d = A3(*p), unit_(A3(*d) + s.rng.normal(0, .16, 3)); l = L * s.rng.uniform(1 - vary, 1 + vary); c = col * s.rng.uniform(.90, 1.10); s.add(tube([p - d * r * .7, p + d * l * .50 + [0, 0, up * l * .4], p + d * l + [0, 0, up * l]], [r, r * .82, r * .10], seg, np.array([c * .92, c, c * 1.08 if tip is None else tip]), (4, 4), capA=False, capB=False), mat, w)
        return s
    def lin(s, w, a, b):
        """whatever is stuck along an edge moves the way the edge does"""
        a, b = A3(*a), A3(*b); wa, wb = w(a[None]), w(b[None]); ab = b - a
        def f(v): t = np.clip((v - a) @ ab / (ab @ ab), 0, 1); return {k: wa[k][0] * (1 - t) + wb[k][0] * t for k in wa}
        return f
    # ---- haberdashery
    def spin(s, o, d, prof, col, mat='metal', w='head', seg=16, uv=(4, 4), smooth_=True):
        """anything turned on a lathe, hats included. prof: (distance along d, radius); it may double back on itself"""
        c = np.asarray(col, float); c = [c] * len(prof) if c.ndim == 1 else c; s.add(turned(o, d, [(a, max(b, .0004)) for a, b in prof], seg, c, uv), mat, w, smooth_); return s
    def slim(s, n, r, col, mat='canvas', uv=(5, 5), seg=None, upto=1., cap=True, stripe=None):
        """a sleeve or a bare arm that knows where its shoulder is. r: shoulder, elbow, wrist. col: one colour, or as many as you like"""
        Q, f, el = s.armline(n, upto, 9 if not isinstance(col, list) else len(col)); R = np.interp(f, (0, .12, el, 1), (r[0] * .92, r[0], r[1], r[2])); R[0] *= .80; s.add(tube(Q, R, seg or (11 if s.q == 1 else 9), np.array(col), uv, capB=cap) if stripe is None else tick(tube(Q, R, len(stripe) * 4, (1, 1, 1), uv, capB=cap), len(Q), stripe), mat, s.aw(n)); return Q, R
    def rearm(s, n, b, c):
        """an arm that is already holding something"""
        a = s.arms[n][0]; b, c = A3(*b), A3(*c); s.arms[n] = (a, b, c); d = unit_(c - b); s.bones['farm' + n] = (b, 'uarm' + n); s.bones['hand' + n] = (c, 'farm' + n); s.bones['fing' + n] = (c + d * .06, 'hand' + n); return s
    def busy(s, *names):
        """arms that hold something up all day. Everybody in the game stands with their elbows a little bent (IDLE), so these are made unbent by exactly that much:
        once they are standing about, whatever is in the hand is where it was drawn. Last thing before going home, as it moves what has been made"""
        for n in names:
            q = 1 if n == 'L' else -1; a, b, c = s.arms[n]; U = rotm(IDLE['uarm'][0], 0, 0) @ rotm(0, -q * IDLE['uarm'][2], 0); F = U @ rotm(IDLE['farm'][0], 0, 0); b2 = a + U.T @ (b - a); c2 = b2 + F.T @ (c - b); far = lambda k: k == 'hand' + n or (s.bones[k][1] is not None and far(s.bones[k][1]))
            R = {k: (F, c, c2) for k in s.bones if far(k)}; R['uarm' + n] = (U, a, a); R['farm' + n] = (F, b, b2)
            for i, (v, f, u, col, m, w, *z) in enumerate(s.parts):
                if not any(k in R for k in w): continue
                v = np.asarray(v, float); tot = sum(w.values()); M = np.zeros((len(v), 3, 3)); T = np.zeros((len(v), 3))
                for k, ww in w.items(): r_, to, fr = R.get(k, (np.eye(3), A3(0, 0, 0), A3(0, 0, 0))); ww = ww / tot; M += ww[:, None, None] * r_; T += ww[:, None] * (to - r_ @ fr)
                s.parts[i] = (np.linalg.solve(M, (v - T)[..., None])[..., 0], f, u, col, m, w, *z)
            for k in [k for k in s.bones if k in R]: _, to, fr = R[k]; s.bones[k] = (fr + R[k][0].T @ (s.bones[k][0] - to), s.bones[k][1])
        return s
    def fist(s, n, col, k=1., r=.013, mat='felt'):
        """closed round an upright pole. gives back where the pole goes"""
        a, b, c = s.arms[n]; q = 1 if n == 'L' else -1; d = unit_(c - b); o = c + d * .048 * k; C = Clay(); sd = unit_(np.cross(A3(0, 0, 1), d)); C.add(ell(o - d * .012 * k + sd * .004, (.036 * k, .036 * k, .040 * k)), col); C.add(cap(c - d * .012 * k, o - d * .01, .026 * k, .030 * k), col, .015 * k)
        for i in range(4): z = (.026 - .0175 * i) * k; C.add(path([o + d * .012 * k - sd * q * -.026 * k + [0, 0, z], o + d * .036 * k + [0, 0, z], o + d * .020 * k + sd * q * -.030 * k + [0, 0, z], o - d * .006 * k + sd * q * -.032 * k + [0, 0, z]], [.0115 * k] * 4), col, .005 * k)
        C.add(path([o - d * .012 * k + sd * q * -.024 * k + [0, 0, .034 * k], o + d * .016 * k + sd * q * -.020 * k + [0, 0, .044 * k], o + d * .034 * k + [0, 0, .040 * k]], [.012 * k, .012 * k, .010 * k]), col * .96, .006 * k); v, f, cc = C.mesh(o - .085 * k, o + .085 * k, .0078 * k, 420); s.add((v, f, uv_box(v, f, 6), cc), mat, 'hand' + n); return o + d * .006 * k
    def rolled(s, n, r, col, mat='canvas', upto=.62, roll=.012, uv=(5, 5), seg=None, inner=None):
        """a sleeve that has been pushed up out of the way"""
        Q, R = s.slim(n, (r[0], r[1], r[1]), col, mat, uv, seg, upto, False); m = 11 if s.q < 1 else 15
        e, d = Q[-1], unit_(Q[-1] - Q[-2]); u = unit_(np.cross(d, A3(0, 1, 0))); v = np.cross(d, u)
        for i in range(2): s.add(tube([e - d * roll * (.2 + 1.3 * i) + (u * math.cos(x) + v * math.sin(x)) * (R[-1] + roll * (.30 - .12 * i)) for x in np.linspace(0, TAU, m)], [roll * (1 - .1 * i)] * m, 5 if s.q == 1 else 4, (inner if inner is not None else col) * (1.05 - .1 * i), uv, capA=False, capB=False), mat, s.aw(n))
        return s
    def flatcap(s, c, r, col, band=None, tip=.10, peak=.55, puff=.42, w='head', mat='canvas', uv=(5, 5), turn=0., btn=True):
        """a flat cap. c: the middle of the opening, r: how wide the head is there, tip: how far it has been pulled down at the front"""
        c = A3(*c); R_ = rotm(tip, 0, turn); f = lambda p: c + R_ @ A3(*p); k = col if callable(col) else (lambda u, v: col * (.94 + .10 * (math.sin(u * 25) * math.sin(v * 17) > .2)))
        prof = [(1.00, -.02), (1.02, .10), (1.14, .20), (1.26, .28), (1.24, .36), (1.02, puff), (.60, puff + .06), (.0, puff + .07)]
        def g(u, v): i = v * (len(prof) - 1); j = min(int(i), len(prof) - 2); q = i - j; a, z = (prof[j][m] * (1 - q) + prof[j + 1][m] * q for m in (0, 1)); th = u * TAU; fr = max(0, -math.sin(th)); bk = max(0, math.sin(th)); return f((math.cos(th) * a * r, math.sin(th) * a * r * (1.06 + .16 * fr * (a > 1.05)), r * z * (1 - .30 * fr * (z > .3)) + bk * r * .05))
        s.add(sheet(g, 20 if s.q == 1 else 17, 15 if s.q == 1 else 11, k, uv, closed=True), mat, w); nb, mb = (11, 5) if s.q == 1 else (9, 4)
        def b(u, v, dz=0): th = -math.pi / 2 + (u - .5) * 2.1; e = math.cos((u - .5) * math.pi) ** .6; return f((math.cos(th) * r * (1.02 + peak * v * e), math.sin(th) * r * (1.06 + peak * v * e), r * (.03 - .30 * v * v - .20 * (u - .5) ** 2 * v * 4) + dz))
        kb = (band if band is not None else (col * .82 if not callable(col) else INK)); s.add(flip(sheet(b, nb, mb, kb, uv)), mat, w); s.add(sheet(lambda u, v: b(u, v, -r * .07), nb, mb, kb * .6, uv), mat, w); s.add(tube([b(u, 1, -r * .03) for u in np.linspace(0, 1, nb)], [r * .045] * nb, 5, kb * .9, uv, capA=False, capB=False), mat, w)
        if btn: s.lump(f((0, 0, r * (puff + .08))), (r * .10, r * .10, r * .06), kb, mat, w, seg=8, rings=5)
        return s
    def tack(s, pts, L, r, col, w, gap=.6, mat='felt', seg=4):
        """tacking: long loose stitches with the spaces left in"""
        Q = np.array(pts, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); at_ = lambda x: A3(*(np.interp(x, d, Q[:, k]) for k in range(3))); x = 0.
        while x < d[-1] - L * .3: e = min(x + L * s.rng.uniform(.85, 1.15), d[-1]); s.add(tube([at_(x), at_(e)], [r, r], seg, col * s.rng.uniform(.9, 1.1), capA=seg > 3, capB=seg > 3), mat, w); x = e + L * gap * s.rng.uniform(.8, 1.2)
        return s
    def fold(s, faces, col, mat='plaster', w='chest', crease=.0016, uv=3., back=None, ccol=None, thick=.0024):
        """folded paper. faces: lists of 3 or 4 corners, each its own flat plane; every edge is a crease"""
        V, F, U, C = [], [], [], []; k = 0; cen = np.mean([np.mean(q, 0) for q in faces], 0)
        for i, q in enumerate(faces):
            q = [A3(*p) for p in q]; n = unit_(np.cross(q[1] - q[0], q[2] - q[0])); c = np.asarray(col[i % len(col)] if isinstance(col, list) else col, float) * s.rng.uniform(.93, 1.07); e1 = unit_(q[1] - q[0]); e2 = np.cross(n, e1)
            for sd in (1, -1):
                o = n * thick * .5 * sd; V += [p + o for p in q]; idx = [k + j for j in range(len(q))]; idx = idx if sd > 0 else idx[::-1]; idx = idx + [idx[-1]] * (4 - len(idx)); F.append(idx); U.append([((V[j] @ e1) * uv, (V[j] @ e2) * uv) for j in idx]); C += [c if sd > 0 else (c if back is None else np.asarray(back, float))] * len(q); k += len(q)
        v, f, u, c = np.array(V), np.array(F), np.array(U, float), np.array(C); s.parts.append((v, f, u, c, mat, {w: np.ones(len(v))} if isinstance(w, str) else w(v), False, 1.))
        if crease:
            seen = set()
            for q in faces:
                for a, b in zip(q, q[1:] + q[:1]):
                    ky = tuple(sorted((tuple(np.round(a, 4)), tuple(np.round(b, 4)))))
                    if ky in seen: continue
                    seen.add(ky); s.add(tube([A3(*a), A3(*b)], [crease] * 2, 3, ccol if ccol is not None else (col[0] if isinstance(col, list) else col) * .62, capA=False, capB=False), mat, w)
        return s
    def buttons(s, a, zs, r=.012, col=BRASS, off=.02, mat='metal', w=None):
        for z in zs: p = s.on(a, z, off); s.add(ball(p, (r, r * .5, r), col, 9, 5) if s.q == 1 else flip(ball(p, (r, r * .5, r), col, 7, 2, rotm(0, 0, math.radians(a)), (0, 1.7))), mat, w or s.bw())
        return s
    def pocket(s, a, z, w, h, col, off=.022, label=None, st=None):
        P_ = s.prof; r = np.interp(z, P_[:, 0], P_[:, 1]) + off; da = math.degrees(w / r) / 2; f = lambda u, v: s.on(a - da + 2 * da * u, z + h / 2 - h * v, off + .012 * math.sin(math.pi * u) * (1 - v)); s.add(flip(sheet(f, 6, 4, col, (1, 1))), 'canvas', s.bw())
        if st is not None: s.add(stitches([f(u, v) + unit_(f(u, v) - A3(0, 0, z)) * .003 for u, v in [(0, .05), (0, .95), (.5, .97), (1, .95), (1, .05)]], 11, .012, .0022, st, seed=3), 'felt', s.bw())
        if label is not None: f2 = lambda u, v: s.on(a - da * .55 + 1.1 * da * u, z + h * .52 - h * .5 * v, off + .016 + .012 * math.sin(math.pi * u) * (1 - v)); s.add(flip(sheet(f2, 4, 3, label, (.4, .4))), 'canvas', s.bw())
        return s
    def collar(s, r, z, col, mat='canvas', t=.02, y=0, w='chest', n=17, dz=.008):
        if s.q < 1: n = 14
        s.add(tube([(math.cos(a) * r[0], y + math.sin(a) * r[1], z + dz * math.sin(a)) for a in np.linspace(0, TAU, n)], [t] * n, 7 if s.q == 1 else 6, col, (7, 7), capA=s.q == 1, capB=s.q == 1), mat, w); return s
    def line(s, pts, r, col, mat='canvas', w='chest', seg=6, smooth_=True, ex=None): s.add(tube([A3(*p) for p in pts], r if np.ndim(r) else [r] * len(pts), seg, col, (5, 5), ex=ex), mat, w, smooth_); return s
    def lump(s, c, r, col, mat='felt', w='head', rot=None, seg=None, rings=None): seg, rings = seg or (12 if s.q == 1 else 9), rings or (8 if s.q == 1 else 5); s.add(ball(c, r, col, seg, rings, rot), mat, w); return s
    def leaf(s, fn, col, mat='felt', w='head', nu=7, nv=8, back=None, uv=(.5, .7), gap=.004, face=None):
        """a thin thing with two sides: ears, feathers, petals. col is the side that looks the way of face (forwards, or backwards if it is on somebody's back)"""
        q = sheet(fn, nu, nv, col, uv); V, F = q[0], q[1]; D = A3(*face) if face is not None else A3(0, 1, 0) if V[:, 1].mean() > .05 * s.neck and w not in ('earL', 'earR') else A3(0, -1, 0); N = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]).sum(0)
        b = sheet(lambda u, v: A3(*fn(u, v)) - D * gap, nu, nv, back if back is not None else col, uv); ok = N @ D >= 0; s.add(q if ok else flip(q), mat, w); s.add(flip(b) if ok else b, mat, w); return s
def frontball(c, r, seg=13, rings=6):
    """the half of a glass eye anybody will see, and a bit more in case it rolls"""
    v, f, u, k = ball(c, r, (1, 1, 1), seg, rings, None, (0, 2.1)); q = (v - np.asarray(c)) / r; m = np.c_[q[:, 0], q[:, 2]] * .5 + .5; m[q[:, 1] > .25] = [.5, .02]; return flip((v, f, m[f], k))          # a half shell has no outside unless it is told
def tick(part, n, cols):
    """stripes that run the long way, as on pyjamas and mattresses"""
    v, f, u, c = part; m = len(cols) * 4; c = np.array(np.broadcast_to(c, (len(v), 3)), float); c[:n * m] = np.tile(np.array([cols[j % len(cols)] for j in range(m)]), (n, 1)); c[n * m:] = cols[0]; return v, f, u, c
def unit_(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-9)
def bez(pts, n=8):                                           # a smooth line through a few points
    P = np.array(pts, float); t = np.linspace(0, len(P) - 1, n); out = []
    for q in t: i = min(int(q), len(P) - 2); u = q - i; p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]; out.append(.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u ** 2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3))
    return np.array(out)
