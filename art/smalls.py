"""People who live in the hedges, and one brass ear."""
from sculpt import *
import sys
RES = {
 'res_a': dict(fur='#8f86a8', fur2='#5d5578', face='#d8b7a0', brow='#ece0cc', w=.23, h=.20, mat='felt', specs=False, hat='#C87591'),
 'res_b': dict(fur='#4f8a80', fur2='#2f5f5c', face='#e6c79a', brow='#c98a45', w=.20, h=.24, mat='knit', specs=True, hat=None),
}
def resident(name, o):
    P = Puppet(name); B = P.bone; B('root', (0, 0, 0)); B('head', (0, .12, .10), 'root'); W, H = o['w'], o['h']; c0 = np.array([0, .12, .24]); FU, F2, FA, BR = hexc(o['fur']), hexc(o['fur2']), hexc(o['face']), hexc(o['brow'])
    c = Clay(); c.add(ell(c0, (W, W * .85, H)), FU); c.add(ell(c0 + [0, -W * .62, -.03], (W * .66, .09, H * .52)), FA, .05); c.add(ell(c0 + [0, -W * .98, -.035], (.05, .055, .036)), mix(FA, hexc('#c8604f'), .5), .02)
    for s in (1, -1): c.cut(ell(c0 + [s * .078, -W * .93, .035], (.045, .05, .042)), .02, FA * .6); c.add(path([c0 + [s * W * .55, 0, H * .75], c0 + [s * W * .85, .0, H * 1.15], c0 + [s * W * 1.25, -.02, H * .85]], [.055, .05, .02]), F2, .03)
    c.cut(path([c0 + [-.045, -W * .97, -.105], c0 + [0, -W * 1.0, -.098], c0 + [.045, -W * .97, -.105]], [.006, .009, .006]), .008, hexc('#5a2a30'))
    v, f, k = c.mesh(c0 - [W * 1.5, W * 1.35, H * 1.2], c0 + [W * 1.5, W, H * 1.5], .012, 1700); P.add((v, f, uv_box(v, f, 5), k), o['mat'], 'head')
    for s, n in ((1, 'L'), (-1, 'R')):
        e = c0 + [s * .078, -W * .86, .035]; B('eye' + n, e, 'head'); B('lid' + n, e, 'head'); P.add(eyeball(e, .04), 'eye_misc', 'eye' + n); P.add(ball(e, .0435, F2, 12, 6, rotm(-2.0, 0, 0), (0, 1.5)), 'felt', 'lid' + n)
        P.add(tube([e + [-s * .03, -.03, .055], e + [s * .01, -.045, .066], e + [s * .06, -.02, .045]], [(.012, .016), (.016, .02), (.006, .008)], 7, BR), 'hair', 'head')
        if o['specs']: P.add(tube([e + [.052 * math.cos(q), -.045, .046 * math.sin(q)] for q in np.linspace(0, TAU, 17)], [.0055] * 17, 5, hexc('#dca747')), 'metal', 'head')
        h = c0 + [s * .20, -.25, -.20]; B('paw' + n, h, 'root'); g = Clay(); g.add(ell(h, (.045, .05, .03)), mix(FA, FU, .3)); [g.add(path([h + [q, -.03, 0], h + [q * 1.1, -.075, -.012], h + [q * 1.1, -.085, -.045]], [.016, .015, .012]), mix(FA, FU, .3), .008) for q in (-.03, 0, .03)]; g.add(cap(h + [0, .03, 0], h + [0, .16, .02], .036, .05), FU, .02)
        v, f, k = g.mesh(h - [.09, .13, .08], h + [.09, .24, .10], .0095, 420); P.add((v, f, uv_box(v, f, 6), k), 'felt', 'paw' + n)
    if o['specs']: P.add(tube([c0 + [-.028, -W * .86 - .045, .04], c0 + [0, -W * .86 - .055, .048], c0 + [.028, -W * .86 - .045, .04]], [.005] * 3, 5, hexc('#dca747')), 'metal', 'head')
    if o['hat']:
        q = tube([c0 + [0, .0, H * .62], c0 + [0, .01, H * .95], c0 + [.03, .02, H * 1.35], c0 + [.13, .03, H * 1.62], c0 + [.21, .0, H * 1.35]], [W * .88, W * .7, W * .42, W * .2, .02], 14, hexc(o['hat']), (6, 6)); P.add(q, 'knit', 'head'); P.add(ball(c0 + [.215, 0, H * 1.28], .036, hexc('#f3d591'), 8, 6), 'felt', 'head'); P.add(tube([c0 + [W * .9 * math.cos(a), W * .82 * math.sin(a), H * .62] for a in np.linspace(0, TAU, 17)], [.026] * 17, 7, hexc('#f3d591'), (6, 6)), 'knit', 'head')
    return P
def knocker():
    """a brass ear. the ring goes through the lobe, and it does the talking"""
    BR = hexc('#dca747'); c = Clay(); E = lambda x, z, y=0: np.array([x, y, z]); c.add(ell((0, .006, 0), (.066, .012, .092)), BR * .85)
    hel = [E(-.020, -.052, -.010), E(-.046, -.030, -.014), E(-.056, .010, -.016), E(-.046, .052, -.017), E(-.012, .076, -.017), E(.026, .066, -.015), E(.044, .036, -.014), E(.040, .010, -.012)]; c.add(path(hel, [.010, .012, .013, .013, .013, .012, .010, .008]), BR, .008)
    c.add(path([E(-.018, -.020, -.010), E(-.026, .014, -.012), E(-.010, .044, -.012), E(.016, .040, -.010)], [.008, .010, .009, .007]), BR * .95, .008); c.add(ell((.018, -.012, -.012), (.013, .010, .018)), BR, .01); c.add(ell((-.004, -.062, -.010), (.026, .014, .026)), BR * 1.05, .012); c.cut(ell((.006, .004, -.012), (.013, .018, .020)), .008, BR * .3); c.cut(cap((-.004, -.05, -.074), (-.004, .05, -.074), .0055), .003)
    v, f, k = c.mesh((-.08, -.045, -.105), (.08, .025, .105), .0058, 1500); K0 = mesh_glb('knocker', [((v, f, uv_box(v, f, 7), k), 'metal')], (0, 0, 0))
    o = np.array([-.004, -.006, -.074]); rg = tube([o + [.046 * math.sin(q), -.012 - .004 * math.cos(q), -.046 + .048 * math.cos(q)] for q in np.linspace(0, TAU, 21)], [.0062 + .0055 * (1 - math.cos(q)) / 2 for q in np.linspace(0, TAU, 21)], 8, BR * 1.05); bl = ball(o + [0, -.004, -.096], (.017, .015, .015), BR * 1.1, 10, 7)
    R = mesh_glb('ring', [(rg, 'metal'), (bl, 'metal')], o); R.parent = K0; return K0
def mesh_glb(name, parts, org):
    V, F, U, C, M = [], [], [], [], []; k = 0
    for (v, f, u, c), m in parts:
        f, u = outward(v, f, u)
        for q, w in zip(f, u): tri = len(q) == 3 or q[2] == q[3]; n = 3 if tri else 4; F.append(tuple(int(i) + k for i in q[:n])); U.append(w[:n])
        V.append(v); C.append(np.broadcast_to(c, (len(v), 3))); k += len(v)
    o = mesh_obj(name, np.concatenate(V) - org, F, np.concatenate(C), smooth=True); o.data.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(U).ravel().astype(np.float32)); o.data.materials.append(tex_material(parts[0][1])); o.location = org; bake_ao(o, .03, .45); return o
if __name__ == '__main__':
    O = sys.argv[1]; reset(); a = [resident(n, o).build(ao_dist=.12, ao_floor=.35) for n, o in RES.items()]
    for x, n in zip(a, RES): export_glb([x], os.path.join(ASSETS, 'people', n + '.glb'))
    k = knocker(); export_glb([k], os.path.join(ASSETS, 'people', 'knocker.glb')); a[0].location = (-.35, 0, 0); a[1].location = (.35, 0, 0); k.location = (0, -.55, .16); k.scale = (1.6,) * 3
    bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/art/smalls.blend'); studio((.15, -2.4, .5), (0, 0, .24), 70, 900, 560, O + '/smalls.png', 12)
