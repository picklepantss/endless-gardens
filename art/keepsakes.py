"""What Nell carries, and may turn over in her hands anywhere. The photograph was taken by tests/photo.mjs; this is only the chemist's."""
from sculpt import *
import signs
from PIL import Image
def develop(src):
    a = np.asarray(Image.open(src).convert('RGB'), float) / 255; h, w = a.shape[:2]; a = a[: int(w * .667)]; h = a.shape[0]; rng = np.random.default_rng(82)
    a = lin(a); g = a @ [.3, .59, .11]; a = mix(g[..., None], a, .92); a = srgb(a); a = blur3(a, 1); a = .085 + a * .86; a = a * [1.02, .985, .93] + [.02, .0, .025]; a = 1 - (1 - np.clip(a, 0, 1)) ** 1.08
    Y, X = np.meshgrid(np.linspace(-1, 1, h), np.linspace(-1, 1, w), indexing='ij'); r = np.hypot(X, Y); a = mix(a, a * [1.02, .92, .80], np.clip((r - .75) * 1.1, 0, .55)[..., None]); lk = np.clip(1 - np.hypot(X - 1.05, (Y + .2) * .6) * 2.2, 0, 1) ** 2; a = 1 - (1 - a) * (1 - lk[..., None] * np.array([.75, .38, .16]))          # somebody opened the back of the camera a second too soon
    a += rng.normal(0, .018, a.shape[:2])[..., None]; return np.clip(a, 0, 1)
def unit_n(v): return v / np.linalg.norm(v)
def n3b(v): return np.sin(v * 900 + v[:, [1, 2, 0]] * 700)
def blur3(a, n): return np.stack([box(a[..., k], n) for k in range(3)], -1)
def paper(w, h, col, seed=1): z = spectral(1024, 1.8, 3, 200, seed)[:h, :w]; z2 = spectral(1024, 2.4, 1, 14, seed + 3)[:h, :w]; return np.clip(srgb(hexc(col))[None, None] * (.93 + .10 * z + .07 * z2)[..., None], 0, 1)
def draw_text(a, s, xy, font, size, col, op=.9, angle=0):
    from PIL import ImageDraw, ImageFont
    H, W = a.shape[:2]; im = Image.new('L', (W * 2, H * 2)); d = ImageDraw.Draw(im); f = ImageFont.truetype(os.path.join(ROOT, 'art', 'fonts', font + '.ttf'), size * 2); d.multiline_text((xy[0] * 2, xy[1] * 2), s, 255, f, anchor='mm', align='center', spacing=size * .5)
    if angle: im = im.rotate(angle, center=(xy[0] * 2, xy[1] * 2), resample=Image.BICUBIC)
    m = np.asarray(im.resize((W, H), Image.LANCZOS), float) / 255 * op; m = m * (.72 + .5 * spectral(1024, 1.2, 8, 300, 5)[:H, :W]); return a * (1 - m[..., None]) + srgb(hexc(col)) * m[..., None]
from setkit import sheet_uv, facing
AT = {'front': (0, 0, 660, 456), 'back': (0, 456, 660, 456), 'receipt': (660, 0, 364, 512), 'notice': (660, 512, 364, 512)}
def atlas(src):
    A = np.ones((1024, 1024, 3)) * .7
    def put(k, a): x, y, w, h = AT[k]; A[y:y + h, x:x + w] = a[:h, :w]
    f = develop(src); im = Image.fromarray((f * 255).astype(np.uint8)).resize((616, 412), Image.LANCZOS); fr = paper(660, 456, '#efe6d2', 4); fr[22:434, 22:638] = np.asarray(im, float) / 255; put('front', fr)
    b = paper(660, 456, '#e9dfc8', 9); b = draw_text(b, 'Please don’t let me\nforget this place\nagain.', (318, 214), 'reenie-beanie', 92, '#2b4a86', .92, 3); b = draw_text(b, '31 AUG 82', (556, 414), 'goudy-bookletter-1911', 21, '#8a3f34', .55, -2); put('back', b)
    r = paper(364, 512, '#ead9ae', 12); r = draw_text(r, 'LOST PROPERTY OFFICE', (182, 38), 'goudy-bookletter-1911', 25, '#3a2a38'); r = draw_text(r, 'Received for safe keeping', (182, 72), 'goudy-bookletter-1911', 19, '#3a2a38'); r = draw_text(r, 'ONE STREET,\nWITH PEOPLE IN IT', (182, 134), 'reenie-beanie', 46, '#2b4a86', .95, 1.5)
    r = draw_text(r, 'from', (60, 204), 'goudy-bookletter-1911', 18, '#3a2a38'); r = draw_text(r, 'NELL VALE\nAGE 8', (200, 226), 'reenie-beanie', 52, '#a8402f', .95, -3); r = draw_text(r, 'to be kept until its owner\ncomes back for it', (182, 312), 'goudy-bookletter-1911', 19, '#3a2a38')
    yy, xx = np.meshgrid(np.arange(512), np.arange(364), indexing='ij')
    for k, (cx, cy, s) in enumerate(((72, 404, 1.0), (134, 418, .74), (190, 398, .60), (246, 420, .92), (304, 404, .42))):          # one thumb, and four smaller ones that wanted to be in it too
        q = np.hypot((xx - cx) / (25 * s), (yy - cy) / (33 * s)); w = np.sin((np.hypot((xx - cx) * 1.25, yy - cy - 9 * s) + 3 * np.sin(xx * .16 / s + k)) * 1.55 / s ** .5); m = np.clip((1 - q) * 7, 0, 1) * np.clip(.42 + .8 * w, 0, 1) * .72; r = r * (1 - m[..., None]) + srgb(hexc(['#7a4a5c', '#8a5468', '#b8443a', '#7d3d2a', '#8a6a2c'][k])) * m[..., None]
    r = draw_text(r, '31 August 1982', (182, 482), 'goudy-bookletter-1911', 20, '#3a2a38'); put('receipt', r)
    n = paper(364, 512, '#e6ddc6', 16); n = draw_text(n, 'NOTICE', (182, 52), 'goudy-bookletter-1911', 54, '#3a2a38'); n = draw_text(n, 'This house will be\ntaken down\non the first of September.', (182, 158), 'goudy-bookletter-1911', 27, '#3a2a38'); n = draw_text(n, 'Occupants are asked to have\nremoved everything they wish\nto keep.', (182, 268), 'goudy-bookletter-1911', 21, '#3a2a38')
    for k in range(4):
        for ax in (0, 1): c = np.abs((yy if ax else xx) - (512 if ax else 364) * (k + .5) / 4); n *= (1 - .22 * np.clip(1 - c / 2.2, 0, 1) + .06 * np.clip(1 - np.abs(c - 4) / 4, 0, 1))[..., None]
    n = draw_text(n, 'for Gran. it is a house.\nyou can keep it', (182, 404), 'reenie-beanie', 40, '#a8402f', .92, 4); put('notice', n); save_img(os.path.join(TEX, 'keep.png'), A)
def uvr(k): x, y, w, h = AT[k]; return x / 1024, 1 - (y + h) / 1024, (x + w) / 1024, 1 - y / 1024
def card(k, w, h, back=None, bend=.004, crease=0):
    def f(u, v, o=0): z = (.5 - v) * h; x = (u - .5) * w; return np.array([x, bend * math.sin(u * 3.0) + .002 * math.sin(v * 5 + u * 3) + (crease * (abs(((u * 4) % 1) - .5) + abs(((v * 4) % 1) - .5)) if crease else 0) + o, z])
    a, b, c, d = uvr(k); P = [(facing(sheet_uv(f, 13, 13, (1, 1, 1), lambda u, v: (a + (c - a) * u, d - (d - b) * v)), (0, -1, 0)), 'keep')]
    if back: a2, b2, c2, d2 = uvr(back); P.append((facing(sheet_uv(lambda u, v: f(1 - u, v, .0012), 13, 13, (1, 1, 1), lambda u, v: (a2 + (c2 - a2) * u, d2 - (d2 - b2) * v)), (0, 1, 0)), 'keep'))
    else: P.append((facing(sheet_uv(lambda u, v: f(1 - u, v, .0012), 13, 13, hexc('#efe2c4'), lambda u, v: (u * .5, v * .7)), (0, 1, 0)), 'canvas'))
    return P
def model(name, parts, ao=.02):
    V, F, U, C, M, mats = [], [], [], [], [], []; k = 0
    for (v, f, u, c), m in parts:
        if m not in mats: mats.append(m)
        for q, w in zip(f, u): tri = len(q) == 3 or q[2] == q[3]; n = 3 if tri else 4; F.append(tuple(int(i) + k for i in q[:n])); U.append(w[:n]); M.append(mats.index(m))
        V.append(v); C.append(np.broadcast_to(c, (len(v), 3))); k += len(v)
    o = mesh_obj(name, np.concatenate(V), F, np.concatenate(C), smooth=True); o.data.uv_layers.new(name='UVMap').data.foreach_set('uv', np.concatenate(U).ravel().astype(np.float32)); [o.data.materials.append(tex_material(m)) for m in mats]; o.data.polygons.foreach_set('material_index', M); bake_ao(o, ao, .5); return o
if __name__ == '__main__':
    import sys
    atlas(sys.argv[1]); reset(); O = [model('k_photo', card('front', .165, .114, 'back')), model('k_receipt', card('receipt', .114, .160, None, .006)), model('k_notice', card('notice', .150, .211, None, .004, .010))]
    n = 61; sw = lambda p: math.sin(p[2] * 3.1 + p[0] * 1.9 + 1.5 * math.sin(p[1] * 2.4 + 1) + 1.1 * math.sin(p[0] * 3.0)); mb = ball((0, 0, 0), .022, lambda p: hexc('#e2502f') * 1.3 if sw(p) > .72 else hexc('#2f8fb0') * 1.3 if sw(p) < -.72 else hexc('#f0c04a') * 1.1 if abs(sw(p)) < .10 else hexc('#dcecdf') * 1.15, n, 40); v = mb[0]; d = unit_n(np.array([.5, -.8, .45])); t = v @ d; v = v - np.outer(np.maximum(t - .0195, 0) * 1.0, d); v = v + np.where((t > .0192)[:, None], n3b(v) * .0006, 0); O.append(model('k_marble', [((v, *mb[1:]), 'glass')], .01))
    C = Clay(); GR = hexc('#5f9a5c'); C.add(ell((0, 0, .030), (.034, .015, .040)), GR); C.add(cap((0, 0, -.01), (0, 0, .03), .026, .030), GR, .01); C.add(path([(.022, 0, .008), (.042, 0, .022), (.050, 0, .040)], [.012, .0115, .010]), GR, .008); v, f, c = C.mesh((-.05, -.04, -.04), (.075, .04, .085), .0032, 900); v[:, 1] *= .62
    cu = tube([(0, 0, -.052), (0, 0, -.050), (0, 0, -.012), (0, 0, -.010)], [(.022, .012), (.028, .016), (.027, .015), (.022, .012)], 16, GR * .75, (8, 8)); sn = stitches([(x, -.0095, .048 - 10 * x * x) for x in np.linspace(-.018, .018, 7)], 6, .008, .0014, hexc('#efe0bd'), seed=2); O.append(model('k_mitten', [((v, f, uv_box(v, f, 14), c), 'knit'), (cu, 'knit'), (sn, 'felt')], .01))
    export_glb(O, os.path.join(ASSETS, 'people', 'keepsakes.glb')); Image.open(os.path.join(TEX, 'keep.png')).save(os.path.join(ASSETS, 'tex', 'keep.webp'), quality=92, method=5); print('KEEP')
