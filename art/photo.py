"""Lantern Row, as it looked from the garden terrace when it was still there. Only the camera ever sees this: it is stood in the garden for one photograph (tests/photo.mjs)."""
from place import *
rng = np.random.default_rng(9); g = 'row'; XY = [(-37, 127), (-33, 124.6), (-28.6, 123.4), (-24, 123.6), (-19.6, 125), (-15.4, 127.6), (-11.8, 131)]; P_ = np.array([(x, y, -6.7 + 22 * ((y - 34) / 100) ** 1.12 + 7 * math.exp(-(((x - 31) / 1.5) ** 2 + (y - 152) ** 2) / 578) + .6) for x, y in XY])
cols = ['#e8b45c', '#c9705a', '#8fb0a0', '#e0a08a', '#d9c08a', '#a87a98', '#d98a4a']
for i, (x, y, z) in enumerate(P_):
    w, h, d = rng.uniform(3.4, 4.1), rng.uniform(8, 12), unit(P_[min(i + 1, 6)] - P_[max(i - 1, 0)]); a = math.atan2(d[1], d[0]); R = rotm(rng.normal(0, .03), rng.normal(0, .05), a); c = np.array([x, y, z - 1.5]); k = hexc(cols[i]) * 1.5
    for part, m in ((box((0, 0, h / 2), (w, 4, h), k, 'plaster')[0], 'plaster'), (box((0, -.2, h * .62), (w * 1.1, 4.5, h * .76), k * 1.05, 'plaster')[0], 'plaster')): K.add(g, move(part, lambda v: v @ R.T + c), m)
    rh = rng.uniform(3.2, 4.8); v, f, u, cc = lathe((0, 0, h - .1), [(w * .86, 0), (w * .66, rh * .14), (w * .46, rh * .42), (w * .22, rh * .76), (.1, rh)], np.array([1.5, .72, .55]), 4, (.35, .35), rot=rotm(0, 0, math.pi / 4)); K.add(g, (v @ R.T + c, f, u, cc), 'shingle')
    for zz in np.arange(1.6, h - 1.2, 2.0):
        for sx in (-.27, .27): q = quad([(sx * w - .36, -2.52 if zz > h * .24 else -2.03, zz), (sx * w + .36, -2.52 if zz > h * .24 else -2.03, zz), (sx * w + .36, -2.52 if zz > h * .24 else -2.03, zz + 1.05), (sx * w - .36, -2.52 if zz > h * .24 else -2.03, zz + 1.05)], np.array([7.5, 5.2, 2.2])); K.add('row_lamp', facing(move(q, lambda v: v @ R.T + c), R @ [0, -1, 0]), 'plaster')
    l = c + R @ [w * .5, -4.0, 0]; K.add(g, tube([l, l + [0, 0, 4.2]], [.10, .07], 6, INK * 2), 'metal'); K.add('row_lamp', ball(l + [0, 0, 4.5], .40, np.array([8, 6, 3]), 9, 6), 'plaster', True)
K.build(); export_glb([o for o in bpy.context.scene.objects if o.type == 'MESH' or o.type == 'EMPTY'], os.path.join(ASSETS, 'people', 'row_far.glb')); print('ROW')
