"""Set-building kit: planks, stones, hedges, cards. Painted with vertex colour, lit once in Cycles."""
from sculpt import *

RNG = np.random.default_rng(1989)
def n3(p, f=1.0, seed=0):
    """cheap smooth 3d wobble, about -1..1"""
    p = np.asarray(p) * f + seed * 7.3; x, y, z = p[..., 0], p[..., 1], p[..., 2]
    return (np.sin(x * 1.7 + 1.3 * np.sin(y * 1.1 + z)) + np.sin(y * 1.9 + 1.7 * np.sin(z * 1.3 + x * .7)) + np.sin(z * 2.1 + 1.1 * np.sin(x * 1.5 + y))) / 3 * .7 + .3 * np.sin(x * 4.1 + y * 3.3) * np.sin(z * 3.7 + y * 2.9)

class Kit:
    def __init__(s): s.g = {}; s.cards = []; s.anchors = {}; s.col = []; s.objs = {}
    def group(s, name, origin=(0, 0, 0), light='bake', shadow=True, extras=None, parent=None):
        if name not in s.g: s.g[name] = dict(parts=[], o=np.array(origin, float), light=light, shadow=shadow, extras=extras or {}, parent=parent)
        return name
    def add(s, group, part, mat, smooth=False):
        s.group(group); v, f, u, c = part; f = np.asarray(f)
        if f.shape[1] == 3: v, f, u, c = tri4(v, f, u, c)
        f, u = outward(v, f, u)
        s.g[group]['parts'].append((np.asarray(v, float), f, np.asarray(u, float), np.broadcast_to(np.asarray(c, float), (len(v), 3)), mat, smooth))
    # ------------- collision: everything is an upright extruded box or cylinder
    def box(s, x, y, hw, hd, rot=0, z0=-.5, z1=3., m='stone', **k): s.col.append(dict(t='b', x=x, y=y, hw=hw, hd=hd, rot=rot, z0=z0, z1=z1, m=m, **k))
    def cyl(s, x, y, r, z0=-.5, z1=3., m='stone', **k): s.col.append(dict(t='c', x=x, y=y, r=r, z0=z0, z1=z1, m=m, **k))
    def card(s, kind, p, w, h, rot, up=(0, 0, 1), tint=(1, 1, 1), sway=1., grp='cards'): s.cards.append((kind, np.array(p, float), w, h, rot, np.array(up, float), np.array(tint, float), sway, grp))
    def build(s):
        for name, g in s.g.items():
            if not g['parts']:
                o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o)
            else:
                V, C, F, U, M, SM, mats = [], [], [], [], [], [], []; k = 0
                for v, f, u, c, m, sm in g['parts']:
                    if m not in mats: mats.append(m)
                    tri = f[:, 2] == f[:, 3]
                    F += [tuple(int(a) + k for a in q[:3 if t else 4]) for q, t in zip(f, tri)]; U += [q[:3 if t else 4] for q, t in zip(u, tri)]
                    M += [mats.index(m)] * len(f); SM += [sm] * len(f); V.append(v); C.append(c); k += len(v)
                V = np.concatenate(V) - g['o']; o = mesh_obj(name, V, F, np.concatenate(C)); me = o.data
                me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(U).ravel().astype(np.float32))
                me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', SM)
                for m in mats: me.materials.append(tex_material(m))
            o.location = g['o']; o.visible_shadow = g['shadow']
            for k, v in g['extras'].items(): o[k] = v
            s.objs[name] = o
        for name, g in s.g.items():
            if g['parent']: p = s.objs[g['parent']]; s.objs[name].parent = p; s.objs[name].location = g['o'] - s.g[g['parent']]['o']

# ------------------------------------------------------------------ carpentry
def unit(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)
def plank(a, b, w, t, up=(0, 0, 1), col=(1, 1, 1), n=None, ch=None, uv=(.9, .55), wob=.0, taper=1., bow=0., seed=None):
    """a sawn board from a to b. up = direction of its thickness"""
    r = np.random.default_rng(seed) if seed is not None else RNG; a = np.asarray(a, float); b = np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d /= L
    u = unit(np.asarray(up, float) - d * (np.asarray(up, float) @ d)); s_ = np.cross(d, u); n = n or max(2, int(L / .5) + 1); ch = min(w, t) * .16 if ch is None else ch
    X = [(-w / 2 + ch, -t / 2), (w / 2 - ch, -t / 2), (w / 2, -t / 2 + ch), (w / 2, t / 2 - ch), (w / 2 - ch, t / 2), (-w / 2 + ch, t / 2), (-w / 2, t / 2 - ch), (-w / 2, -t / 2 + ch)]
    X = np.array(X); per = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(X, -1, 0) - X, axis=1))]); off = r.random(2) * 5; V, C = [], []; c = np.asarray(col, float) * r.uniform(.86, 1.12)
    for i in range(n):
        q = i / (n - 1); k = 1 + (taper - 1) * q; j = r.normal(0, wob, 2) if wob else (0, 0)
        V.append(a + d * L * q + np.outer(X[:, 0] * k + j[0], s_) + np.outer(X[:, 1] * k + j[1] + bow * math.sin(math.pi * q), u)); C += [c] * 8
    V = np.concatenate(V); F, U = [], []
    for i in range(n - 1):
        for j in range(8):
            k = (j + 1) % 8; F.append((i * 8 + j, i * 8 + k, i * 8 + 8 + k, i * 8 + 8 + j)); u0, u1 = per[j] * uv[0], per[j + 1] * uv[0]; v0, v1 = i / (n - 1) * L * uv[1], (i + 1) / (n - 1) * L * uv[1]
            U.append(np.array([(u0, v0), (u1, v0), (u1, v1), (u0, v1)]) + off)
    for ring, rev in ((0, True), (n - 1, False)):
        i0 = ring * 8
        for q in ((0, 1, 2, 7), (2, 3, 6, 7), (3, 4, 5, 6)):
            idx = [i0 + z for z in (q[::-1] if rev else q)]; F.append(idx); U.append(np.array([X[z] * uv[0] for z in (q[::-1] if rev else q)]) + off)
    return V, np.array(F), np.array(U), np.array(C)
def slab(c, size, r=.03, n=(3, 3, 2), rot=None, col=(1, 1, 1), jit=.01, uv=.5, seed=0, f=2.):
    """soft-cornered block: stone, crate, loaf"""
    size = np.array(size, float) / 2; r = min(r, size.min() * .98); V, F, C = [], [], []; k = 0
    for ax in range(3):
        i, j = [(1, 2), (2, 0), (0, 1)][ax]; ni, nj = n[i], n[j]
        gi = np.unique(np.concatenate([[-1, -1 + r / size[i] * .5, 1 - r / size[i] * .5, 1], np.linspace(-1 + r / size[i], 1 - r / size[i], ni)])); gj = np.unique(np.concatenate([[-1, -1 + r / size[j] * .5, 1 - r / size[j] * .5, 1], np.linspace(-1 + r / size[j], 1 - r / size[j], nj)]))
        for s in (1, -1):
            A, B = np.meshgrid(gi, gj, indexing='ij'); P = np.zeros((*A.shape, 3)); P[..., ax] = s; P[..., i] = A; P[..., j] = B; P = P * size
            q = np.clip(P, -(size - r), size - r); d = P - q; P = q + d / (np.linalg.norm(d, axis=-1, keepdims=True) + 1e-9) * r
            m = P.shape[0] * P.shape[1]; idx = np.arange(m).reshape(P.shape[:2]) + k; fq = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
            V.append(P.reshape(-1, 3)); F.append(fq if s > 0 else fq[:, ::-1]); k += m
    V = np.concatenate(V); F = np.concatenate(F); nn = unit_rows(V); V = V + nn * (n3(V + np.array([seed * 3.1, seed * 1.7, seed]), f, seed)[:, None] * jit)
    U = uv_box(V, F, uv) + np.random.default_rng(abs(int(seed))).random(2) * 3
    if rot is not None: V = V @ np.asarray(rot).T
    return V + np.asarray(c, float), F, U, np.tile(np.asarray(col, float), (len(V), 1))
def unit_rows(v): return v / (np.linalg.norm(v, axis=1, keepdims=True) + 1e-9)
def lathe(c, prof, col, seg=16, uv=(2, 2), capA=False, capB=True, rot=None, sq=(1, 1), rfun=None):
    """prof: [(r,z)]; col single or per ring"""
    q = tube([(0, 0, z + i * 1e-5) for i, (_, z) in enumerate(prof)], [(max(r, 1e-4) * sq[0], max(r, 1e-4) * sq[1]) for r, _ in prof], seg, col, uv, capA, capB, ex=(1, 0, 0), rfun=rfun)
    v = q[0] if rot is None else q[0] @ np.asarray(rot).T
    return v + np.asarray(c, float), q[1], q[2], q[3]
def quad(p, col=(1, 1, 1), uv=((0, 0), (1, 0), (1, 1), (0, 1))): return np.array(p, float), np.array([[0, 1, 2, 3]]), np.array([uv], float), np.tile(np.asarray(col, float), (4, 1))
def grid_on(o, ex, ey, nx, ny, col, uv=((0, 0), (1, 1))):
    """flat panel from corner o spanning ex, ey"""
    (u0, v0), (u1, v1) = uv; return sheet_uv(lambda a, b: np.asarray(o) + np.asarray(ex) * a + np.asarray(ey) * b, nx, ny, col, lambda a, b: (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b))
def sheet_uv(fn, nu, nv, col, uvf):
    V, F, U, C = sheet(fn, nu, nv, col); u = np.arange(nu) / (nu - 1); v = np.arange(nv) / (nv - 1); T = np.array([[uvf(a, b) for a in u] for b in v]).reshape(-1, 2); return V, F, T[F], C

# ------------------------------------------------------------------ hedges
def hedge_box(a, b, z0, z1, thick, cell=.55, rnd=.35, amp=.13, seed=0, uv=.36, skip=()):
    """clipped hedge between plan points a and b, with bulges where someone lost interest"""
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; nr = np.array([-d[1], d[0]]); c = (a + b) / 2; H = z1 - z0
    size = np.array([L / 2, thick / 2, H / 2]); r = min(rnd, size.min() * .9); V, F, UV = [], [], []; k = 0
    for ax in range(3):
        i, j = [(1, 2), (2, 0), (0, 1)][ax]
        ni = max(3, int(2 * size[i] / cell) + 1); nj = max(3, int(2 * size[j] / cell) + 1)
        for s in (1, -1):
            if ax == 2 and s < 0 and z0 <= 0: continue
            if (ax, s) in skip: continue
            A, B = np.meshgrid(np.linspace(-1, 1, ni), np.linspace(-1, 1, nj), indexing='ij'); P = np.zeros((ni, nj, 3)); P[..., ax] = s; P[..., i] = A; P[..., j] = B; P = P * size
            lo = -(size - r); hi = size - r
            if z0 <= 0: lo[2] = -size[2]
            q = np.clip(P, lo, hi); dd = P - q; ln = np.linalg.norm(dd, axis=-1, keepdims=True); N = np.where(ln > 1e-6, dd / (ln + 1e-9), np.eye(3)[ax] * s); P = q + N * np.minimum(ln, r)
            W = np.stack([c[0] + d[0] * P[..., 0] + nr[0] * P[..., 1], c[1] + d[1] * P[..., 0] + nr[1] * P[..., 1], z0 + size[2] + P[..., 2]], -1)
            Nw = np.stack([d[0] * N[..., 0] + nr[0] * N[..., 1], d[1] * N[..., 0] + nr[1] * N[..., 1], N[..., 2]], -1)
            W = W + Nw * (amp * (n3(W, 1.1, seed) + .55 * n3(W, 2.9, seed + 3)))[..., None]
            m = ni * nj; idx = np.arange(m).reshape(ni, nj) + k; fq = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4); fq = fq if s > 0 else fq[:, ::-1]
            t = np.stack([P[..., i], P[..., j]], -1) if ax != 0 else np.stack([P[..., 1], P[..., 2]], -1); t = {0: np.stack([P[..., 1], P[..., 2]], -1), 1: np.stack([P[..., 0], P[..., 2]], -1), 2: np.stack([P[..., 0], P[..., 1]], -1)}[ax]
            V.append(W.reshape(-1, 3)); F.append(fq); UV.append((t.reshape(-1, 2) * uv + seed * .37)[fq - k]); k += m
    V = np.concatenate(V); F = np.concatenate(F); U = np.concatenate(UV)
    t = np.clip((V[:, 2] - z0) / max(H, .1), 0, 1)[:, None]; C = mix(np.array([.82, .73, .56]), np.array([1.12, 1.05, .90]), t ** .8) * (1 + .16 * n3(V, .5, seed + 9))[:, None]
    return V, F, U, C
def facing(part, n):
    """an open panel, turned so that its painted side looks along n"""
    v, f, u, c = part; P = np.asarray(v, float)[np.asarray(f)]; m = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]).sum(0); return part if m @ np.asarray(n, float) > 0 else flip(part)
def frame2(a, b):
    a = np.array(a, float); b = np.array(b, float); L = np.linalg.norm(b - a); d = (b - a) / L; return a, d, np.array([d[1], -d[0]]), L        # n = right-hand side of a->b

def add_cards_mesh(kit, light_fn):
    """merge all cut-out foliage; light comes from small proxies so leaves never go black"""
    by = {}
    for i, c in enumerate(kit.cards): by.setdefault((c[8], c[0]), []).append(i)
    return by
