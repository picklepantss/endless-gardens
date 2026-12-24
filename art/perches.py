"""Finds places a glove could sit: level, clear overhead, and in plain sight from where Nell walks.   python art/perches.py
Prints a list for K.anchors['perches'] in world.py. Run it again if the walls change."""
import os, sys, math, numpy as np, bpy
from mathutils import Vector; from mathutils.bvhtree import BVHTree
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=os.path.join(R, 'game/assets/garden.glb'))
SKIP = ('glove', 'far', 'sun', 'cloud', 'shade', 'g_dark'); V, F, k = [], [], 0
for o in bpy.context.scene.objects:
    n = o.name; p = o
    while p.parent: p = p.parent; n += '/' + p.name
    if o.type != 'MESH' or any(s in n for s in SKIP): continue
    me = o.data; me.calc_loop_triangles(); M = o.matrix_world; mats = [m.name if m else '' for m in me.materials]; vs = [M @ v.co for v in me.vertices]; V += vs
    F += [tuple(k + i for i in t.vertices) for t in me.loop_triangles if not mats[t.material_index].startswith('c_')]; k += len(vs)
T = BVHTree.FromPolygons(V, F); DN, UP = Vector((0, 0, -1)), Vector((0, 0, 1)); print(len(F), 'triangles')
PUB = [(0, -26), (0, -21), (-2, -15), (-2, -9), (-2, -4), (3, -6), (-8, -6), (-8, -14), (6, -16), (12, -18), (15, -10), (16, -4), (13, 2), (11.2, 3), (6, -2)]; PRI = [(-2, 4), (3, 6), (-3, 10), (2, 13), (-6, 15), (-2, 18), (3, 18)]
def look(x, y):
    h = T.ray_cast(Vector((x, y, 14)), DN)
    if h[0] is None or not 1.0 < h[0].z < 5.4 or h[1].z < .86: return None
    z = h[0].z; q = [T.ray_cast(Vector((x + .10 * math.cos(a), y + .10 * math.sin(a), 14)), DN)[0] for a in np.linspace(0, 6.28, 6, endpoint=False)]
    if any(p is None or abs(p.z - z) > .07 for p in q): return None
    c = Vector((x, y, z + .13)); best = []
    for side, E in (('pub', PUB), ('pri', PRI)):
        n = 0
        for ex, ey in E:
            e = Vector((ex, ey, 1.9)); d = c - e; L = math.hypot(d.x, d.y)
            if not 2.5 < L < 13 or d.z / L > .40: continue
            if T.ray_cast(e, d.normalized(), d.length - .16)[0] is None: n += 1 + (L < 8)
        best.append((n, side))
    n, side = max(best); return (n, side, z) if n >= 2 else None
C = []
for x in np.arange(-15, 21, .22):
    for y in np.arange(-25, 21.5, .22):
        r = look(float(x), float(y)); r = None if r and r[1] == 'pri' and r[2] < 1.3 else r          # not on the terrace floor
        if r: C.append((r[0], r[1], float(x), float(y), r[2]))
C.sort(key=lambda c: -c[0]); out = []; print(len(C), 'places')
for side, want in (('pub', 13), ('pri', 6)):
    for c in C:
        if c[1] == side and sum(1 for o in out if o[1] == side) < want and all(math.hypot(c[2] - o[2], c[3] - o[3]) > 3.2 for o in out): out.append(c)
for c in out: print(c[0], c[1], [round(v, 2) for v in c[2:]])
print('PERCHES =', [[round(v, 2) for v in c[2:]] for c in out])
