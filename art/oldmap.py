"""Pell's first edition: the wall at the end of the yard, with an arch in it, sewn from life. A picture taken from where he stood (tests/oldmap.mjs) is cut into patches,
each patch is filled with one thread, going one way, and then he has gone round the edges of everything that mattered.   python oldmap.py"""
import os, sys, math, json, numpy as np
from PIL import Image
from scipy import ndimage as nd
from skimage import measure
HERE = os.path.dirname(os.path.abspath(__file__)); RAW, OUT = os.path.join(HERE, 'tex', '_raw_oldmap.png'), os.path.join(HERE, 'tex', 'oldmap.png'); GAME = os.path.join(HERE, '..', 'game', 'assets', 'tex', 'oldmap.webp')
rng = np.random.default_rng(8); hx = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)]) / 255
W, H = 1088, 800; Y, X = np.mgrid[0:H, 0:W].astype(float); KEY = json.load(open(RAW.replace('.png', '_ids.json'))); idm = np.asarray(Image.open(RAW.replace('.png', '_ids.png')).convert('RGB').resize((W, H), Image.NEAREST)).astype(int)
code = {(i % 256, (i >> 8) * 80, i * 173 % 256): n for n, i in KEY.items()}; code[(0, 0, 0)] = 'sky'; names = ['?'] + sorted(set(code.values())); num = {n: i for i, n in enumerate(names)}; pal = np.array(list(code)); pn = np.array([num[code[tuple(c)]] for c in pal])
u_, inv = np.unique(idm.reshape(-1, 3), axis=0, return_inverse=True); d_ = ((u_[:, None] - pal[None]) ** 2).sum(-1); best = pn[d_.argmin(1)]; best[d_.min(1) > 40] = 0; ID = best[inv.reshape(H, W)]
i0, i1 = nd.distance_transform_edt(ID == 0, return_distances=False, return_indices=True); ID = ID[i0, i1]
# what there was in the workbox, and what he used it for
SKY, WALL, RING, ROAD, YARD, RAIL, LAMP, IRON, WOOD, ROOF, HILL, TOWER, FAR, WASH, LEFT, RIGHT, CLOTH, DARK = range(18); ROWS = 20
THREAD = {SKY: '#d8c49a', WALL: '#b0774a', RING: '#efc76c', ROAD: '#d8b888', YARD: '#9a7450', RAIL: '#e6e4e0', LAMP: '#ffe690', IRON: '#4a3a44', WOOD: '#6b4a3a', ROOF: '#b04a3a', HILL: '#8c7690', TOWER: '#6c4a78', FAR: '#b8a8a0', WASH: '#8fc0b4', LEFT: '#cf9c94', RIGHT: '#a8b0a0', CLOTH: '#f0e2c4', DARK: '#352638'}
for i, c in enumerate(('#7fb0a4', '#dd8474', '#e8c080', '#b088b0', '#86a8c0', '#dc9a78')): THREAD[ROWS + i] = c
def thread_of(n):
    if n == 'sky': return SKY
    g, m, *h = (n + '||').split('|'); row = g in ('st_row', 'row_stop', 'row_supper', 'row_cups', 'st_gran', 'gran_door') or g.startswith('stop_b')
    if m == 'lamp': return LAMP
    if g == 'arch_ring': return RING
    if g == 'st_rails' or (g == 'Scene' and m == 'metal'): return RAIL
    if m == 'cobble': return ROAD
    if g in ('st_wall',) or m == 'signs' and g in ('st_props', 'st_sq', 'arch_paper'): return WALL
    if g == 'palace' or g == 'far': return TOWER if m == 'shingle' else HILL
    if row and m == 'plaster': return ROWS + min(5, int(h[0] or 0)) if g == 'st_row' else CLOTH
    if row and m == 'canvas': return CLOTH
    if g == 'sea_end' or g == 'Scene' and m == 'lamp': return DARK
    if m == 'metal': return IRON
    if m == 'shingle': return ROOF
    if m in ('wood', 'boards'): return WOOD
    if g in ('st_wash', 'st_flags'): return WASH
    if m == 'plaster': return FAR if g in ('st_nlane', 'st_vroad') else LEFT if g in ('st_wlane', 'st_flat', 'st_arc') else RIGHT
    if m == 'none': return YARD
    if m == 'oldstone': return FAR if row or g in ('st_end', 'st_par') else WALL
    return CLOTH
raw = np.array([thread_of(n) if n != '?' else SKY for n in names])[ID]
print({n: int((ID == num[n]).sum()) for n in names if (ID == num[n]).sum() > 1500})
kinds = np.unique(raw); lb = kinds[np.stack([nd.uniform_filter((raw == k).astype(float), 5) * (1.9 if k in (LAMP, RAIL) else 1.25 if k in (IRON, RING) else 1) for k in kinds]).argmax(0)]
# the wall is a great many stones, and he did every one of them
q = np.random.default_rng(3); py, px = np.mgrid[20:H:62, 10:W:84].astype(float); px += (np.arange(px.shape[0]) % 2)[:, None] * 42; pts = np.stack([py.ravel() + q.normal(0, 9, py.size), px.ravel() + q.normal(0, 12, py.size)], -1); cell = np.zeros((H, W), int); bd = np.full((H, W), 1e9)
for i, (cy, cx) in enumerate(pts): d = np.hypot((Y - cy) * 1.25, X - cx); m = d < bd; bd[m] = d[m]; cell[m] = i + 1
key = lb * 1000 + np.where(lb == WALL, cell, 0); reg = measure.label(key + 1, connectivity=1); props = measure.regionprops(reg); small = np.isin(reg, [p.label for p in props if p.area < 26]); i0, i1 = nd.distance_transform_edt(small, return_distances=False, return_indices=True); reg = reg[i0, i1]; lb = lb[i0, i1]; props = measure.regionprops(reg)
ang = np.zeros(reg.max() + 1); col = np.zeros((reg.max() + 1, 3)); bare = np.zeros(reg.max() + 1); kind = np.zeros(reg.max() + 1, int)
FLAT = {ROAD: 0., YARD: .06, HILL: 1.2, RAIL: 1.3, SKY: 0}
for p in props:
    k = kind[p.label] = lb[tuple(p.coords[0])]; a = FLAT.get(k, p.orientation + math.pi / 2 if p.eccentricity > .8 else q.choice([.5, -.6, 1.2, -1.1])); ang[p.label] = a + q.normal(0, .10); col[p.label] = hx(THREAD[k]) * q.uniform(.88 if k == WALL else .95, 1.10 if k == WALL else 1.05); bare[p.label] = k == SKY
a = ang[reg]; u, v = X * np.cos(a) + Y * np.sin(a), -X * np.sin(a) + Y * np.cos(a); row = np.floor(v / 4.0); f = v / 4.0 - row; ln = 26.; ph = (np.sin(row * 12.9898 + reg * 3.1) * 43758.5453) % 1; s = (u / ln + ph) % 1
thread = (.70 + .40 * np.sin(np.pi * f) ** .7) * (.80 + .24 * np.sin(np.pi * np.clip(s, 0, 1)) ** .5) * (.92 + .16 * ((np.sin(row * 78.233 + np.floor(u / ln + ph) * 37.7) * 9631.7) % 1))
# the linen
warp = .5 + .5 * np.sin(X * 2.1 + .6 * np.sin(Y * .7)); weft = .5 + .5 * np.sin(Y * 2.1 + .6 * np.sin(X * .7)); slub = nd.gaussian_filter1d(rng.normal(0, 1, (H, W)), 26, axis=1) * 3.2 + nd.gaussian_filter1d(rng.normal(0, 1, (H, W)), 26, axis=0) * 3.2; age = nd.gaussian_filter(rng.normal(0, 1, (H, W)), 60); age /= np.abs(age).max()
linen = hx('#d8c49a')[None, None] * (.84 + .10 * warp + .10 * weft + .05 * slub + .10 * age)[..., None]
b = bare[reg] > 0; edge = nd.gaussian_filter((~b).astype(float), .8)[..., None]; out = linen * (1 - edge) + (col[reg] * thread[..., None]) * edge; shade = nd.gaussian_filter((~b).astype(float), 3.0)[..., None]; out *= 1 - .22 * (shade - edge).clip(0, 1)
# and round the edges, in black wool, going down and coming up
ink = np.zeros((H, W)); hi = np.zeros((H, W)); hole = np.zeros((H, W))
def stitch(P, step=15, gap=6, r=2.1):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; t = rng.uniform(0, 8)
    while t + step < d[-1]:
        p0, p1 = [np.array([np.interp(q, d, P[:, 0]), np.interp(q, d, P[:, 1])]) + rng.normal(0, .5, 2) for q in (t, t + step)]; m = int(np.hypot(*(p1 - p0)) * 2) + 2
        for w in np.linspace(0, 1, m):
            c = p0 + (p1 - p0) * w; y, x = int(c[0]), int(c[1]); R = 4
            if R <= y < H - R and R <= x < W - R:
                yy, xx = np.mgrid[-R:R + 1, -R:R + 1]; k = np.clip(r * (.75 + .35 * math.sin(math.pi * w)) + .6 - np.hypot(yy - (c[0] - y), xx - (c[1] - x)), 0, 1); sl = np.s_[y - R:y + R + 1, x - R:x + R + 1]; ink[sl] = np.maximum(ink[sl], k); hi[sl] = np.maximum(hi[sl], k * np.clip(1 - np.hypot(yy + 1.0, xx + .6) / 1.6, 0, 1) * (.5 + .5 * math.sin(w * 26)))
        for q in (p0, p1):
            y, x = int(q[0]), int(q[1]); hole[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = 1
        t += step + gap
soft = np.zeros((H, W))
for p in props:
    k = kind[p.label]
    if p.area < (120 if k in (LAMP, RING) else 260) or k == SKY and p.area < 4000: continue
    r, st, gp = (2.5, 15, 6) if k == RING else (1.7, 12, 6) if p.area > 5000 else (1.25, 9, 5)
    for c in measure.find_contours(np.pad((reg == p.label).astype(float), 1), .5):
        c = c - 1
        if len(c) < 40: continue
        c = np.stack([nd.gaussian_filter1d(c[:, 0], 1.6, mode='wrap'), nd.gaussian_filter1d(c[:, 1], 1.6, mode='wrap')], -1)
        if k == WALL: ink, soft = soft, ink; stitch(c, 11, 7, 1.2); ink, soft = soft, ink
        else: stitch(c, q.uniform(st - 2, st + 2), gp, r)
# and what it is called
from PIL import ImageDraw, ImageFont
def words(s, xy, size, c, font='kotta-one', turn=0):
    global out
    f = [os.path.join(HERE, 'fonts', n) for n in os.listdir(os.path.join(HERE, 'fonts')) if font in n and n.endswith(('.ttf', '.otf'))][0]; m = Image.new('L', (W, H)); ImageDraw.Draw(m).text(xy, s, font=ImageFont.truetype(f, size), fill=255, anchor='mm'); m = np.asarray(m.rotate(turn, Image.BICUBIC, center=xy)) / 255.
    th = (.74 + .36 * np.sin((X * .5 + Y) * 1.45) ** 2); sh = nd.gaussian_filter(m, 2.2); out = out * (1 - .55 * sh[..., None]); out = out * (1 - m[..., None]) + hx(c) * th[..., None] * m[..., None]
out = out * (1 - .35 * nd.gaussian_filter(ink, 1.6)[..., None]); out = out * (1 - ink[..., None]) + hx('#3a2430') * ink[..., None] * (1 + .0 * hi[..., None]) + hi[..., None] * .20; out *= 1 - .45 * nd.gaussian_filter(hole, .7)[..., None]; s_ = nd.gaussian_filter(soft, .5)[..., None]; out = out * (1 - .55 * s_) + hx('#6a4230') * .55 * s_
words('LANTERN ROW', (546, 722), 46, '#fff0cc'); words('straight on', (546, 762), 26, '#fff0cc', 'reenie')
# the whole thing has been folded in four and carried about
for q, ax in ((W * .5, X), (H * .5, Y)): d = np.abs(ax - q); out *= (1 - .16 * np.exp(-(d / 3.) ** 2) + .07 * np.exp(-((d - 7) / 5.) ** 2))[..., None]
e = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y)); hem = np.clip((e - 14) / 3, 0, 1); out = out * hem[..., None] + linen * .92 * (1 - hem[..., None]); out *= (.80 + .20 * np.clip(e / 40, 0, 1))[..., None]
res = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8)); res.save(OUT); res.save(GAME, quality=88, method=6); print('oldmap', res.size, os.path.getsize(GAME) // 1024, 'KB')
