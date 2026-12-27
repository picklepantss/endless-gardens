"""Light the set, bake it into vertex colour and a ground map, write the files. Runs inside world.py."""
K.build(); GO, HGT = ground(); K.objs['ground'] = GO; m = vcol_material('groundm'); GO.data.materials.append(m)
S_ = bpy.context.scene; s = S_
w = s.world; nt = w.node_tree; world_color((1, 1, 1), 1.0)
env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(TEX + '/sky_world.png'); bg = nt.nodes['Background']; nt.links.new(env.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.75
sun(-TOSUN, (1.0, .75, .48), 4.7, .035)
sun((-.32, .74, -.60), (1.0, .81, .62), .62, 1.5)          # the big soft lamp behind the camera: walls facing us should look lived in, not switched off
def lampl(p, e, col=(1, .72, .38), r=.08): l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.color = col; l.shadow_soft_size = r; o = bpy.data.objects.new('p', l); s.collection.objects.link(o); o.location = p
for p in K.anchors['lamps']: near = abs(p[0] - 11.78) < .1; lampl((p[0], p[1] - (.12 if near else 0), p[2] - .02), 62 if near else 30, r=.12)
lampl((5.1, 2.25, 1.6), 30); lampl((11.2, 5.75, .36), 3.2, r=.04)
for wn in K.anchors['windows']: lampl((np.array(wn['p']) + np.array(wn['n']) * .45 + [0, 0, .5]).tolist(), 5)
for n in ('g_lamp', 'g_lamp2', 'far_lamp', 'g_dark', 'water', 'shade_lawn', 'm_shed_rim', 'm_bench_rim', 'm_terrace_rim') + tuple(f'shade_{i}' for i in range(4)): K.objs[n].visible_shadow = False; K.objs[n].hide_render = True
# doors stand open while the light is measured, so nothing inside bakes black
hid = [n for n in K.objs if n in ('door_low', 'door_up', 'bdoor_L', 'bdoor_R')]
SCALE = 4.0; ns = 16 if QUICK else 72; s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 3; s.cycles.sample_clamp_indirect = 3
def setcol(o, L):
    n = len(o.data.vertices); c = np.empty(n * 4, np.float32); at = o.data.color_attributes['Col']; at.data.foreach_get('color', c); c = c.reshape(-1, 4); c[:, :3] = np.clip(c[:, :3] * L / SCALE, 0, 1); at.data.foreach_set('color', c.ravel())
# cards first need their proxies, or the leaves would shade themselves
order = K.cards; pv, pf = [], []
for i, (kind, p, cw, ch, rot, up, tint, sway, grp) in enumerate(order):
    c = p + [0, 0, ch * .62]; e = .05; pv += [c + [-e, -e, 0], c + [e, -e, 0], c + [e, e, 0], c + [-e, e, 0]]; pf.append((i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 3))
prox = mesh_obj('proxy', pv, pf, np.ones((len(pv), 3))); prox.data.materials.append(m); prox.visible_shadow = False
bpy.context.view_layer.update()
light = lambda o, n=ns: bake_vertex(o, 'DIFFUSE', n, pass_filter={'DIRECT', 'INDIRECT'})
for n in hid: K.objs[n].hide_render = True
PL = light(prox).reshape(-1, 4, 3).mean(1); bpy.data.objects.remove(prox)
tot = 0
for name, g in K.g.items():
    o = K.objs[name]
    if not g['parts']: continue
    if g['light'] == 'none': setcol(o, np.ones(3) if name != 'x' else 1); continue
    hr = o.hide_render; o.hide_render = False
    if g['light'] == 'ao': setcol(o, np.array([.68, .54, .42]) if name == 'label' else np.array([1.5, 1.35, 1.25])); o.hide_render = hr; continue
    L = light(o)
    if name.startswith(('tree_', 'topi_')): L = L * .62 + L.mean(0) * .32 + np.array([.13, .075, .045])      # leaves let some evening through
    L = np.maximum(L, np.array([.160, .130, .096]));  lum = L.mean(1, keepdims=True); L = L * (1 + .10 * np.clip(lum - .7, 0, 1)); setcol(o, L); tot += len(L); o.hide_render = hr
log('vertex light', tot)
# ground: lightmap plus a separate mask saying where the sun itself lands
RES = 768 if QUICK else 2048
def bake_ground(filt, spp):
    im = bpy.data.images.new('lm', RES, RES, float_buffer=True); nt = m.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = im; nt.nodes.active = tx
    for o in s.objects: o.select_set(False)
    GO.select_set(True); bpy.context.view_layer.objects.active = GO; s.cycles.samples = spp; bpy.ops.object.bake(type='DIFFUSE', pass_filter=filt, margin=4, target='IMAGE_TEXTURES')
    a = np.empty(RES * RES * 4, np.float32); im.pixels.foreach_get(a); nt.nodes.remove(tx); return a.reshape(RES, RES, 4)[::-1, :, :3].astype(float)
IND = bake_ground({'INDIRECT', 'DIRECT'}, 12 if QUICK else 40)
def smooth(a, it=2):                                      # small edge-preserving clean-up of render noise
    for _ in range(it):
        l = a.mean(-1, keepdims=True); num = 0; den = 0
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1): b = np.roll(a, (dy, dx), (0, 1)); wt = np.exp(-((b.mean(-1, keepdims=True) - l) / (.10 + .10 * l)) ** 2); num = num + b * wt; den = den + wt
        a = num / den
    return a
LM = smooth(IND, 3); OUT = ASSETS + '/garden'; os.makedirs(OUT, exist_ok=True); save_img(TEX + '/ground_light.png', srgb(LM / SCALE)); log('ground light', RES, 'mean', LM.mean().round(3), 'max', LM.max().round(2))
MR = 1024; X, Y = np.meshgrid(np.linspace(X0, X1, MR), np.linspace(Y1, Y0, MR)); P = np.stack([X, Y], -1); jit = (spectral(MR, 1.7, 6, 200, 8) - .5) * 1.1
pv_ = np.clip(.5 - (path_d(P) + jit * .55) / .34, 0, 1); soil = np.clip(.5 - (np.abs(pond_d(P)) - .5 + jit * .5) / .5, 0, 1); save_img(TEX + '/ground_mask.png', np.stack([pv_, soil, spectral(MR, 2.4, 1, 24, 14)], -1))
# foliage cards
by = {}
for i, c in enumerate(order): by.setdefault((c[8], c[0]), []).append(i)
rr = np.random.default_rng(2)
for (grp, kind), ids in by.items():
    V, F, U, C, SW = [], [], [], [], []
    par = K.objs.get(grp[2:]) if grp != 'cards' else None; org = np.array(par.location) if par else np.zeros(3)
    for k, i in enumerate(ids):
        _, p, cw, ch, rot, up, tint, sway, _g = order[i]; d = np.array([math.cos(rot), math.sin(rot), 0]) * cw / 2; tl = np.array([rr.normal(0, .12), rr.normal(0, .12), 1]) * ch
        V += [p - d - org, p + d - org, p + d + tl - org, p - d + tl - org]; F.append((4 * k, 4 * k + 1, 4 * k + 2, 4 * k + 3)); fx = rr.random() < .5; U += [(1 if fx else 0, 0), (0 if fx else 1, 0), (0 if fx else 1, 1), (1 if fx else 0, 1)]
        L = np.maximum(PL[i], [.50, .32, .23] if kind == 'c_blossom' else [.58, .47, .38] if kind == 'c_bloom' else [.19, .155, .115]) * tint; ground_ = kind not in ('c_leaves', 'c_blossom', 'c_bloom'); lo = L * (.55 if ground_ else .8); hi = L * 1.12; C += [lo, lo, hi, hi]; ph = rr.random(); SW += ([(0, ph), (0, ph)] if ground_ else [(.25 * sway, ph)] * 2) + [(sway, ph)] * 2
    o = mesh_obj(('cards_' if grp == 'cards' else grp + '_') + kind, V, F, np.clip(np.array(C) / SCALE, 0, 1)); o.data.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(U, np.float32).ravel()); o.data.uv_layers.new(name='Sway').data.foreach_set('uv', np.array(SW, np.float32).ravel()); o.data.materials.append(tex_material(kind)); K.objs[o.name] = o
    if par: o.parent = par
# ------------------------------------------------------------ out
g2t = lambda p: [round(float(p[0]), 3), round(float(p[2]) if len(p) > 2 else 0., 3), round(-float(p[1]), 3)]
col = []
for c in K.col:
    e = {k: v for k, v in c.items() if k not in ('x', 'y', 'rot')}; e['x'] = c['x']; e['z'] = -c['y']
    if c['t'] == 'b': e['a'] = c['rot']
    col.append({k: (round(float(v), 3) if isinstance(v, (float, np.floating)) else v) for k, v in e.items()})
an = K.anchors; out = dict(scale=SCALE, gain=GAIN, colliders=col, height=HGT, sun=g2t(TOSUN), bounds=[X0, X1, Y0, Y1],
    marks={k: dict(p=g2t(v['p']), n=g2t(v['n'])) for k, v in an['marks'].items()}, windows=[dict(i=v['i'], p=g2t(v['p']), n=g2t(v['n']), w=v['w'], h=v['h']) for v in an['windows']],
    trees=[dict(id=t['id'], p=g2t((t['x'], t['y'], 0)), top=g2t(t['top']), r=t['r']) for t in an['trees']], lamps=[g2t(p) for p in an['lamps']], smoke=[g2t(p) for p in an['smoke']],
    peeps=[dict(p=g2t(q['p']), n=g2t(q['n']), w=round(q['w'], 3), h=round(q['h'], 3)) for q in an['peeps']], perches=[g2t(p) for p in an['perches']], rays=[g2t(p) for p in an['rays']],
    roll=dict(p=g2t(an['roll']['p']), axis=g2t(an['roll']['axis']), dir=g2t(an['roll']['dir'])), pond=[POND[0], -POND[1], POND[2], POND[3]], nobody=dict(p=g2t(an['nobody']['p']), rot=an['nobody']['rot']), label=g2t(an['label']))
out['doors'] = {k: dict(p=g2t(v['p']), d=g2t(v['d']), w=v['w']) for k, v in an.get('doors', {}).items()}; out['own'] = ['ground_light', 'ground_mask', 'signs', 'shades', 'shade_lawn']; json.dump(out, open(OUT + '/layout.json', 'w'))
for n in K.objs: K.objs[n].hide_render = False
export_glb([o for o in K.objs.values() if o.parent is None], OUT + '/garden.glb', export_normals=False)
from PIL import Image
for f in ('ground_light', 'ground_mask', 'signs', 'shades', 'shade_lawn'): im = Image.open(f'{TEX}/{f}.png'); im.save(f'{OUT}/{f}.webp', quality=94 if f in ('ground_light', 'signs', 'ground_mask') else 86, method=5, exact=im.mode == 'RGBA')          # its own; everything that tiles lives in assets/tex (place.shelf)
bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/art/garden.blend', compress=True)
log('done', sum(os.path.getsize(OUT + '/' + f) for f in os.listdir(OUT)) // 1024, 'KB')
