"""Clay and cloth: signed-distance sculpting, tubes, sheets, stitches, skinning."""
from lib import *
from skimage import measure

def rotm(rx=0, ry=0, rz=0): return np.array(Euler((rx, ry, rz)).to_matrix())

# ------------------------------------------------------------------ primitives (distance functions)
def ell(c, r, rot=None):
    c = np.array(c, float); r = np.array(r if np.ndim(r) else (r,) * 3, float)
    def f(p):
        q = p - c
        if rot is not None: q = q @ rot
        k0 = np.linalg.norm(q / r, axis=-1); k1 = np.linalg.norm(q / (r * r), axis=-1) + 1e-9
        return k0 * (k0 - 1) / k1
    return f
def cap(a, b, ra, rb=None):
    a = np.array(a, float); b = np.array(b, float); rb = ra if rb is None else rb; ab = b - a; L2 = ab @ ab + 1e-12
    def f(p):
        t = np.clip((p - a) @ ab / L2, 0, 1); return np.linalg.norm(p - a - t[..., None] * ab, axis=-1) - (ra + (rb - ra) * t)
    return f
def path(pts, rs):
    fs = [cap(pts[i], pts[i + 1], rs[i], rs[i + 1]) for i in range(len(pts) - 1)]
    def f(p): return np.min([g(p) for g in fs], 0)
    return f
def rbox(c, h, r=.01, rot=None):
    c = np.array(c, float); h = np.array(h, float) - r
    def f(p):
        q = p - c
        if rot is not None: q = q @ rot
        q = np.abs(q) - h; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - r
    return f

class Clay:
    """add / carve with soft blends; colour is carried through the blend like coloured clay"""
    def __init__(s): s.ops = []
    def add(s, f, col, k=.02): s.ops.append(('+', f, np.array(col, float), k)); return s
    def cut(s, f, k=.01, col=None): s.ops.append(('-', f, None if col is None else np.array(col, float), k)); return s
    def tint(s, f, col, soft): s.ops.append(('c', f, np.array(col, float), soft)); return s
    def eval(s, p, want_col=False):
        d = np.full(p.shape[:-1], 1e3); c = np.zeros(p.shape) if want_col else None
        for kind, f, col, k in s.ops:
            e = f(p)
            if kind == '+':
                h = np.clip(.5 + .5 * (d - e) / k, 0, 1); d2 = d * (1 - h) + e * h - k * h * (1 - h)
                if want_col: c = c * (1 - h[..., None]) + col * h[..., None]
                d = d2
            elif kind == '-':
                h = np.clip(.5 - .5 * (d + e) / k, 0, 1); d2 = d * (1 - h) - e * h + k * h * (1 - h)
                if want_col and col is not None: c = c * (1 - h[..., None]) + col * h[..., None]
                d = d2
            elif want_col:
                h = np.clip(.5 - e / k, 0, 1)[..., None]; c = c * (1 - h) + col * h
        return (d, c) if want_col else d
    def mesh(s, lo, hi, res, tris=None, smooth=1):
        lo = np.array(lo, float); hi = np.array(hi, float); n = np.maximum(((hi - lo) / res).astype(int) + 1, 4)
        ax = [lo[i] + np.arange(n[i]) * res for i in range(3)]
        P = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
        d = np.concatenate([s.eval(ch) for ch in np.array_split(P, max(1, P.shape[0] // 16))], 0)
        v, f, _, _ = measure.marching_cubes(d, 0, spacing=(res,) * 3); v = v + lo; f = f[:, ::-1]
        if tris and len(f) > tris: v, f = decimate(v, f, tris)
        return v, f, s.eval(v, True)[1]

def decimate(v, f, tris):
    ob = fast_mesh('dec', v, f, None, True); m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = tris / len(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh()
    vv = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', vv)
    me.calc_loop_triangles(); ff = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', ff)
    ob.to_mesh_clear(); bpy.data.objects.remove(ob)
    return vv.reshape(-1, 3).astype(float), ff.reshape(-1, 3)

# ------------------------------------------------------------------ mapping
def uv_box(v, f, scale):
    """project from the nearest axis; good for felt, clay, stone"""
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ax = np.abs(n).argmax(1)
    p = v[f] * scale; o = np.empty((*f.shape, 2))
    for a, (i, j) in enumerate([(1, 2), (0, 2), (0, 1)]):
        m = ax == a; o[m] = p[m][..., [i, j]]
    return o
def uv_cyl(v, f, c, scale, vscale=None, turns=None):
    """wrap around a vertical axis; good for onion skin and hair"""
    a = np.arctan2(v[:, 0] - c[0], -(v[:, 1] - c[1])) / TAU; u = a[f]
    u = np.where(u - u[:, :1] > .5, u - 1, np.where(u - u[:, :1] < -.5, u + 1, u))
    return np.stack([u * (turns or 3), v[:, 2][f] * (vscale or scale)], -1)

def uv_flow(v, f, along, ang, turns, us, vs, unseen=None):
    """strands that run the way the hair falls. along(face centres)->direction of fall; ang: angle round the head per vertex.
    unseen(centres, normals)->bool: faces nobody looks at, which take up the slack. the map is the one whose gradient is closest to: us per metre across the fall, vs per metre along it (a sparse least-squares fit, so there are no seams)"""
    from scipy.sparse import coo_matrix, identity; from scipy.sparse.linalg import splu
    q = v[f]; e1, e2 = q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]; nn = np.cross(e1, e2); vol = (q[:, 0] * nn).sum(); A2 = np.linalg.norm(nn, axis=1) + 1e-12; n = nn / A2[:, None]
    G = np.stack([np.cross(n, q[:, 2] - q[:, 1]), np.cross(n, q[:, 0] - q[:, 2]), np.cross(n, q[:, 1] - q[:, 0])], 1) / A2[:, None, None]           # gradient of each corner's hat
    s = along(q.mean(1)); s = s - n * (s * n).sum(1)[:, None]; l = np.linalg.norm(s, axis=1); s /= l[:, None] + 1e-9; w = A2 * np.clip(l, .05, 1) * (1 if unseen is None else np.where(unseen(q.mean(1), n * np.sign(vol)), .01, 1)); t = np.cross(n, s)
    a = ang[f] / TAU; a = np.where(a - a[:, :1] > .5, a - 1, np.where(a - a[:, :1] < -.5, a + 1, a)) * turns; N_ = len(v); I = f[:, [0, 0, 0, 1, 1, 1, 2, 2, 2]].ravel(); J = f[:, [0, 1, 2] * 3].ravel()
    L = coo_matrix((np.einsum('fia,fja,f->fij', G, G, w).ravel(), (I, J)), (N_, N_)).tocsc(); K = splu(L + identity(N_, format='csc') * 1e-7)
    if ((t * np.einsum('fia,fi->fa', G, a)).sum(1) * w).sum() < 0: t = -t
    fit = lambda g: K.solve(np.bincount(f.ravel(), weights=np.einsum('fia,fa,f->fi', G, g, w).ravel(), minlength=N_))
    return np.stack([a + fit(t * us - np.einsum('fia,fi->fa', G, a))[f], fit(-s * vs)[f]], -1)

# ------------------------------------------------------------------ cloth & string
def frames(P):
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9
    up = np.array([0, 1, 0.]) if abs(T[0][1]) < .9 else np.array([1, 0, 0.])
    N = [np.cross(up, T[0])]; N[0] = N[0] / np.linalg.norm(N[0])
    for i in range(1, len(P)):
        n = N[-1] - T[i] * (N[-1] @ T[i]); N.append(n / (np.linalg.norm(n) + 1e-9))
    N = np.array(N); return T, N, np.cross(T, N)
def tube(P, R, seg=8, col=(1, 1, 1), uvs=(6, 6), capA=True, capB=True, rfun=None, ex=None):
    """swept tube. R: radius per ring, or (a,b) per ring. returns verts, faces, loop-uv, cols"""
    P = np.asarray(P, float); n = len(P); T, N, B = frames(P)
    R = np.asarray(R, float); R = np.stack([R, R], -1) if R.ndim == 1 else R
    if ex is not None: N = np.array(ex, float); N = np.tile(N, (n, 1)) if N.ndim == 1 else N; N -= T * (N * T).sum(1)[:, None]; N /= np.linalg.norm(N, axis=1)[:, None]; B = np.cross(T, N)
    a = np.arange(seg) / seg * TAU; V = np.empty((n, seg, 3))
    for i in range(n):
        m = np.ones(seg) if rfun is None else rfun(a, i / (n - 1))
        V[i] = P[i] + (np.cos(a) * R[i, 0] * m)[:, None] * N[i] + (np.sin(a) * R[i, 1] * m)[:, None] * B[i]
    ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); circ = TAU * R.mean()
    F, U = [], []
    for i in range(n - 1):
        for j in range(seg):
            k = (j + 1) % seg; F.append((i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j))
            u0, u1 = j / seg * circ * uvs[0], (j + 1) / seg * circ * uvs[0]; U.append([(u0, ln[i] * uvs[1]), (u1, ln[i] * uvs[1]), (u1, ln[i + 1] * uvs[1]), (u0, ln[i + 1] * uvs[1])])
    V = V.reshape(-1, 3); c = np.asarray(col, float); C = np.repeat(c, seg, 0) if c.ndim == 2 else np.tile(c, (len(V), 1))
    F = np.array(F); U = np.array(U, float)
    for flag, ring, cc, rev in ((capA, 0, P[0], True), (capB, n - 1, P[-1], False)):
        if not flag: continue
        k0 = len(V); V = np.vstack([V, cc + T[ring] * (-1 if rev else 1) * R[ring].mean() * .25]); C = np.vstack([C, C[ring * seg]])
        f = [(ring * seg + (j + 1) % seg, ring * seg + j, k0, k0) if rev else (ring * seg + j, ring * seg + (j + 1) % seg, k0, k0) for j in range(seg)]
        F = np.vstack([F, f]); U = np.vstack([U, V[np.array(f)][..., :2] * uvs[0]])
    return V, F, U, C
def sheet(fn, nu, nv, col, uvs=(1, 1), closed=False):
    """fn(u,v)->xyz over a grid"""
    u = np.arange(nu) / (nu if closed else nu - 1); v = np.arange(nv) / (nv - 1)
    V = np.array([[fn(a, b) for a in u] for b in v], float).reshape(-1, 3); F, U = [], []
    for i in range(nv - 1):
        for j in range(nu if closed else nu - 1):
            k = (j + 1) % nu; F.append((i * nu + j, i * nu + k, (i + 1) * nu + k, (i + 1) * nu + j)); d = nu if closed else nu - 1
            U.append([(j / d * uvs[0], v[i] * uvs[1]), ((j + 1) / d * uvs[0], v[i] * uvs[1]), ((j + 1) / d * uvs[0], v[i + 1] * uvs[1]), (j / d * uvs[0], v[i + 1] * uvs[1])])
    c = np.array([[col(a, b) for a in u] for b in v]).reshape(-1, 3) if callable(col) else np.tile(col, (len(V), 1))
    return V, np.array(F), np.array(U, float), c
def turned(o, d, prof, seg, col, uvs=(6, 6)):
    """a shape turned on an axis: prof = [(distance along d, radius)]. unlike tube it can double back on itself"""
    o = np.asarray(o, float); d = np.asarray(d, float) / np.linalg.norm(d); n = np.cross(d, [0, 1, 0.] if abs(d[1]) < .9 else [1, 0, 0.]); n /= np.linalg.norm(n); b = np.cross(d, n); m = len(prof); k = lambda w: round(w * (m - 1)); ln = sum(math.dist(prof[i], prof[i + 1]) for i in range(m - 1))
    return sheet(lambda u, w: o + d * prof[k(w)][0] + (n * math.cos(u * TAU) + b * math.sin(u * TAU)) * prof[k(w)][1], seg, m, lambda u, w: col[k(w)], (max(p[1] for p in prof) * TAU * uvs[0], ln * uvs[1]), closed=True)
def stitches(P, n, length, r, col, side=None, jitter=.25, seed=0, cross=False):
    """real little lengths of thread lying along a path"""
    rng = np.random.default_rng(seed); P = np.asarray(P, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    out = []; T, N, B = frames(P)
    for i in range(n):
        t = (i + .5) / n * s[-1]; k = min(np.searchsorted(s, t), len(P) - 1); c = np.array([np.interp(t, s, P[:, a]) for a in range(3)])
        d = T[k] if side is None else np.asarray(side(c), float); d = d / np.linalg.norm(d) + rng.normal(0, jitter, 3) * .5
        if cross: d = d + T[k] * (.8 if i % 2 else -.8)
        d = d / np.linalg.norm(d) * length * rng.uniform(.8, 1.2) / 2
        out.append(tube([c - d, c, c + d], [r * .7, r, r * .7], 4, np.asarray(col) * rng.uniform(.85, 1.15)))
    return merge(out)
def merge(parts):
    V, F, U, C = [], [], [], []; k = 0
    for v, f, u, c in parts: V.append(v); F.append(np.asarray(f) + k); U.append(u); C.append(np.broadcast_to(c, (len(v), 3))); k += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(U), np.concatenate(C)
def tri4(v, f, u, c):
    """pad triangles to degenerate quads so everything can be merged"""
    return v, np.c_[f, f[:, 2]], np.concatenate([u, u[:, 2:]], 1), c
def ball(c, r, col, seg=12, rings=8, rot=None, half=None, uvs=6):
    """uv sphere whose pole faces -Y (so irises can be painted as rings); half=(a0,a1) polar range"""
    a0, a1 = half or (0, math.pi); r = np.array(r if np.ndim(r) else (r,) * 3, float); V = []
    for i in range(rings + 1):
        p = a0 + (a1 - a0) * i / rings
        for j in range(seg):
            q = TAU * j / seg; V.append((math.sin(p) * math.cos(q), -math.cos(p), math.sin(p) * math.sin(q)))
    V = np.array(V); pol = V.copy(); V = V * r
    if rot is not None: V = V @ rot.T
    V = V + c; F = [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(rings) for j in range(seg)]
    F = np.array(F); C = np.array([col(p) for p in pol]) if callable(col) else np.tile(col, (len(V), 1))
    return V, F, V[F][..., [0, 2]] * uvs, C
def eyeball(c, r):
    """glass eye; iris is painted on a flat map projected from the front"""
    v, f, u, k = ball(c, r, (1, 1, 1), 16, 12); q = (v - c) / r
    back = np.where(q[:, 1:2] > 0, 1.0, 1.0); m = np.c_[q[:, 0], q[:, 2]] * .5 * back + .5
    far = q[:, 1] > .25; m[far] = [.5, .02]
    return v, f, m[f], k
def outward(v, f, u):
    """turn any closed shell that is inside out. open sheets are left the way they were cut"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    v = np.asarray(v, float); f = np.array(f); u = np.array(u, float)
    if f.shape[1] == 3: f = f[:, [0, 1, 2, 2]]; u = u[:, [0, 1, 2, 2]]
    _, w = np.unique(np.round(v, 6), axis=0, return_inverse=True); g = w.ravel()[f]; n = g.max() + 1; e = np.stack([g, np.roll(g, -1, 1)], -1).reshape(-1, 2); own = np.repeat(np.arange(len(f)), 4)
    ok = e[:, 0] != e[:, 1]; e, own = e[ok], own[ok]; _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False); fl = lab[g[:, 0]]
    q = np.sort(e, 1); _, inv, cnt = np.unique(q[:, 0] * n + q[:, 1], return_inverse=True, return_counts=True); nl = lab.max() + 1; lone = np.bincount(fl[own], weights=cnt[inv.ravel()] == 1, minlength=nl); openish = lone / np.maximum(np.bincount(fl[own], minlength=nl), 1) > .015   # thinned clay has a few cracks and is still a solid
    for k in np.unique(fl):
        if openish[k]: continue
        m = np.where(fl == k)[0]; P = v[f[m]]; P = P - P.mean((0, 1)); vol = (np.einsum('ij,ij->i', P[:, 0], np.cross(P[:, 1], P[:, 2])) + np.einsum('ij,ij->i', P[:, 0], np.cross(P[:, 2], P[:, 3]))).sum()
        if vol >= 0: continue
        t = m[f[m, 2] == f[m, 3]]; r = m[f[m, 2] != f[m, 3]]
        for a in (f, u): a[t] = a[t][:, [0, 2, 1, 1]]; a[r] = a[r][:, ::-1]
    return f, u
def flip(part):
    v, f, u, c = part; f = np.array(f); u = np.array(u, float)
    if f.shape[1] == 3: return v, f[:, ::-1], u[:, ::-1], c
    t = f[:, 2] == f[:, 3]
    for a in (f, u): a[t], a[~t] = a[t][:, [0, 2, 1, 1]], a[~t][:, ::-1]
    return v, f, u, c
def move(part, fn): v, f, u, c = part; return fn(v), f, u, c

# ------------------------------------------------------------------ puppet assembly
class Puppet:
    def __init__(s, name): s.name = name; s.bones = {}; s.parts = []
    def bone(s, n, head, parent=None): s.bones[n] = (np.array(head, float), parent)
    def add(s, part, mat, w, smooth=True, shade=1.):
        """w: bone name | callable(verts)->{bone: weights}. shade: how much baked shade it takes (0 for things that start out hidden)"""
        v, f, u, c = part; f = np.asarray(f)
        if f.shape[1] == 3: v, f, u, c = tri4(v, f, u, c)
        f, u = outward(v, f, u)
        s.parts.append((v, f, u, np.broadcast_to(c, (len(v), 3)), mat, {w: np.ones(len(v))} if isinstance(w, str) else w(v), smooth, shade))
    def seg_w(s, segs, p=5):
        """segs: [(bone, a, b)] — nearest-bone weighting with a soft joint"""
        def f(v):
            d = []
            for _, a, b in segs:
                a = np.array(a, float); ab = np.array(b, float) - a; t = np.clip((v - a) @ ab / (ab @ ab + 1e-12), 0, 1)
                d.append(1 / (np.linalg.norm(v - a - t[:, None] * ab, axis=1) + 1e-3) ** p)
            d = np.array(d); d /= d.sum(0); o = {}
            for (n, *_), w in zip(segs, d): o[n] = o.get(n, 0) + w
            return o
        return f
    def build(s, ao=True, ao_dist=.25, ao_floor=.35, soft=None):
        """soft: {material: 0..1} takes that much of the baked shade back off (faces want less of it than coats)"""
        V, C, FF, UU, MM, W, SM = [], [], [], [], [], {}, []; k = 0; mats = []
        tot = sum(len(p[0]) for p in s.parts)
        for v, f, u, c, m, w, sm, _ in s.parts:
            if m not in mats: mats.append(m)
            for face, uv in zip(f, u):
                if face[2] == face[3]: FF.append(tuple(int(i) + k for i in face[:3])); UU.append(uv[:3])
                else: FF.append(tuple(int(i) + k for i in face)); UU.append(uv)
                MM.append(mats.index(m)); SM.append(sm)
            for b, ww in w.items(): W.setdefault(b, np.zeros(tot))[k:k + len(v)] = ww
            V.append(v); C.append(c); k += len(v)
        V = np.concatenate(V); C = np.concatenate(C)
        ob = mesh_obj(s.name, V, FF, C); me = ob.data
        ul = me.uv_layers.new(name='UVMap'); ul.data.foreach_set('uv', np.concatenate([np.asarray(u) for u in UU]).ravel().astype(np.float32))
        me.polygons.foreach_set('material_index', MM); me.polygons.foreach_set('use_smooth', SM)
        for m in mats: me.materials.append(tex_material(m))
        if ao: bake_ao(ob, ao_dist, ao_floor, np.concatenate([np.full(len(q[0]), q[7] * (1 - (soft or {}).get(q[4], 0))) for q in s.parts]))
        ad = bpy.data.armatures.new(s.name + '_rig'); ao_ = bpy.data.objects.new(s.name + '_rig', ad); bpy.context.scene.collection.objects.link(ao_)
        bpy.context.view_layer.objects.active = ao_; bpy.ops.object.mode_set(mode='EDIT')
        for n, (h, p) in s.bones.items():
            b = ad.edit_bones.new(n); b.head = Vector(h); b.tail = Vector(h) + Vector((0, 0, .05)); b.roll = 0
            if p: b.parent = ad.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT')
        T = np.zeros(tot)
        for b in W: T += W[b]
        for b, ww in W.items():
            g = ob.vertex_groups.new(name=b); ww = ww / T
            for i in np.nonzero(ww > .02)[0]: g.add([int(i)], float(ww[i]), 'REPLACE')
        ob.parent = ao_; md = ob.modifiers.new('a', 'ARMATURE'); md.object = ao_
        s.ob, s.arm = ob, ao_
        print('PUPPET', s.name, 'tris', sum(len(f) - 2 for f in FF), 'verts', len(V)); return ao_

# neutral textures sit at ~.6 linear; lift them back so painted colours land where they were chosen (PS2 'modulate 2x')
GAIN = dict(hedge=1.35, oldstone=1.35, blossom=1.35, bark=1.3, shingle=1.2, felt=1.6, knit=1.75, canvas=1.6, onion=1.6, hair=1.9, metal=1.7, clay=1.65, wood=1.5, plaster=1.45)
CARD = {'c_blossom', 'c_leaves', 'c_grass', 'c_fox', 'c_daisy', 'c_straw', 'c_bloom'}
def tex_material(name):
    """material = tiling texture x painted vertex colour. The game re-links these by name."""
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); L(bs.outputs[0], out.inputs[0])
    bs.inputs['Roughness'].default_value = .25 if name.startswith('eye') or name == 'glass' else (.45 if name == 'metal' else .95)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'Col'
    fn = os.path.join(TEX, name + '.png')
    if os.path.exists(fn):
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(fn, check_existing=True)
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        L(im.outputs[0], mx.inputs[6]); L(at.outputs['Color'], mx.inputs[7]); g = nt.nodes.new('ShaderNodeVectorMath'); g.operation = 'SCALE'; g.inputs['Scale'].default_value = GAIN.get(name, 1); L(mx.outputs[2], g.inputs[0]); L(g.outputs[0], bs.inputs['Base Color'])
        if name in CARD: L(im.outputs[1], bs.inputs['Alpha'])
    else: L(at.outputs['Color'], bs.inputs['Base Color'])
    return m

def bake_vertex(ob, kind, samples=32, **kw):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = samples
    me = ob.data; a = me.color_attributes.new('Bake', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = a
    bpy.context.view_layer.update()
    for o in list(bpy.context.scene.objects): o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type=kind, target='VERTEX_COLORS', **kw)
    b = np.empty(len(me.vertices) * 4, np.float32); me.color_attributes['Bake'].data.foreach_get('color', b)
    me.color_attributes.remove(me.color_attributes['Bake']); me.color_attributes.active_color = me.color_attributes['Col']
    return b.reshape(-1, 4)[:, :3].astype(float)
def bake_ao(ob, dist, floor, keep=None):
    bpy.context.scene.world.light_settings.distance = dist
    a = bake_vertex(ob, 'AO', 48).mean(1); a = floor + (1 - floor) * np.clip(a, 0, 1) ** 1.15
    if keep is not None: a = 1 - (1 - a) * keep
    c = np.empty(len(ob.data.vertices) * 4, np.float32); at = ob.data.color_attributes['Col']; at.data.foreach_get('color', c); c = c.reshape(-1, 4)
    warm = np.stack([a ** .82, a, a ** .92], -1)              # occlusion goes warm-plum rather than grey
    c[:, :3] *= warm; at.data.foreach_set('color', c.ravel())

def export_glb(objs, path, **kw):
    bpy.context.view_layer.update()
    for o in list(bpy.context.scene.objects): o.select_set(False)
    def sel(o):
        o.select_set(True)
        for c in o.children: sel(c)
    for o in objs: sel(o)
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_image_format='NONE', export_vertex_color='ACTIVE',
        export_all_vertex_colors=False, export_animations=False, export_yup=True, export_extras=True, export_apply=False, **kw)
    print('GLB', os.path.basename(path), os.path.getsize(path) // 1024, 'KB')

def studio(cam, look, lens=50, w=900, h=900, path='x.png', samples=24, bg='#C87591'):
    """plain preview photograph"""
    s = bpy.context.scene
    for o in list(s.objects):
        if o.type in ('CAMERA', 'LIGHT') or o.name.startswith('studio'): bpy.data.objects.remove(o)
    c = bpy.data.cameras.new('c'); c.lens = lens; o = bpy.data.objects.new('c', c); s.collection.objects.link(o); s.camera = o
    o.location = cam; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (Vector(look) - Vector(cam)).to_track_quat('-Z', 'Y')
    world_color(hexc('#a89bb4'), .75); sun((-.6, .8, -.7), (1, .8, .58), 2.6, .3); sun((.8, -.5, -.4), (1, .62, .45), 1.6, .3)
    mesh_obj('studiofloor', [(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [(0, 1, 2, 3)], [hexc(bg)] * 4, mat=vcol_material('studio'))
    return render_to_array(path, w, h, samples)
