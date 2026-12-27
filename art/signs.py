"""Hand-lettered signs and tags, drawn with fonts and then roughed up."""
from lib import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
F = lambda n, s: ImageFont.truetype(os.path.join(ROOT, 'art', 'fonts', n + '.ttf'), s)
def text(d, box, s, font, size, fill, gap=1.12, seed=0):
    r = random.Random(seed); lines = s.split('\n'); f = F(font, size); H = size * gap * len(lines); y = (box[1] + box[3]) / 2 - H / 2
    for ln in lines:
        w = d.textlength(ln, font=f); d.text(((box[0] + box[2]) / 2 - w / 2 + r.uniform(-2, 2), y + r.uniform(-1.5, 1.5)), ln, font=f, fill=fill); y += size * gap
def panel(w, h, bg, ink, items, seed=0, border=True, wear=.5):
    k = 2; im = Image.new('RGB', (w * k, h * k), bg); d = ImageDraw.Draw(im)
    if border: d.rounded_rectangle((9 * k, 9 * k, (w - 9) * k, (h - 9) * k), 9 * k, outline=ink, width=2 * k)
    for (x0, y0, x1, y1), s, font, size in items: text(d, (x0 * k, y0 * k, x1 * k, y1 * k), s, font, size * k, ink, seed=seed)
    a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float) / 255; n = 512
    z = spectral(n, 2.0, 2, 200, seed + 60)[:h, :w] if max(w, h) <= n else np.kron(spectral(n, 2.0, 2, 200, seed + 60), np.ones((2, 2)))[:h, :w]
    a = a * (.86 + .28 * z[..., None]); m = np.clip((z - .66) * 12, 0, 1)[..., None] * wear; a = mix(a, a * .55 + np.array([.55, .42, .36]) * .45, m); return np.clip(a, 0, 1)
CR, TE, RO, IN, PA = '#f0dfb8', '#2f5f5c', '#a8516c', '#3a2a38', '#ecd9b0'
A = np.ones((1024, 1024, 3)) * .5; UV = {}
def put(n, x, y, p): h, w = p.shape[:2]; A[y:y + h, x:x + w] = p; UV[n] = (x / 1024, 1 - (y + h) / 1024, (x + w) / 1024, 1 - y / 1024)
def atlas(name, items, k=1.):
    """one sheet of lettering for one place. items: (name, w, h, paper, ink, lines[(text, font, size)] or text, font, size, extra). packed in rows"""
    global A
    A = np.ones((1024, 1024, 3)) * .5; UV.clear(); rows = []; y = 0
    for i, (n, w, h, bg, ink, lines, *o) in enumerate(sorted(items, key=lambda q: -q[2])):
        o = o[0] if o else {}; w, h = int(w * k), int(h * k); lines = [(t, f, s * k) for t, f, s in ([lines] if isinstance(lines, tuple) else lines)]; tot = sum(s * 1.12 * (t.count('\n') + 1) for t, _, s in lines); gap = o.get('gap', 6); y0 = (h - tot - gap * (len(lines) - 1)) / 2; it = []
        for t, f, s in lines: e = s * 1.12 * (t.count('\n') + 1); it.append(((0, y0, w, y0 + e), t, f, s)); y0 += e + gap
        r = next((q for q in rows if q[2] + w <= 1024 and h <= q[1]), None)
        if r is None: assert y + h <= 1024, (name, n, 'does not fit'); r = [y, h, 0]; rows.append(r); y += h
        put(n, r[2], r[0], o['draw'](w, h) if 'draw' in o else panel(w, h, bg, ink, it, i + 20, o.get('border', True), o.get('wear', .5))); r[2] += w
    save_img(os.path.join(TEX, f'signs_{name}.png'), A); return UV
# up the side of a door: how tall she was, in her gran's pencil. and then, in other people's, how tall they thought she must be by now
GROWN = (.95, 2.10)                                         # the metres of doorframe that it covers
NEW = (1.392, 1.492, .60)                                   # the bare bit of it, on the right, where there is one more to come: bottom, top, how far across
def growth(w, h, new=False):
    k = 6; im = Image.new('RGB', (w * k, h * k), '#d9c39c'); d = ImageDraw.Draw(im); r = random.Random(4); Y = lambda m: (GROWN[1] - m) / (GROWN[1] - GROWN[0]) * h * k; W = w * k; G, P, B, N_ = '#4a4048', '#8a4a52', '#4f6f78', '#6a2f5a'
    def mark(m, s, f, z, c, a=.05, b=.58):
        y = Y(m); d.line([(W * a, y + r.uniform(-3, 3)), (W * (a + b) * .5, y + r.uniform(-3, 3)), (W * b, y + r.uniform(-5, 5))], fill=c, width=int(W * .030)); f_ = F(f, int(W * z)); tw = d.textlength(s, font=f_); d.text((W * (a + b) / 2 - tw / 2 + r.uniform(-5, 5), y + W * .02), s, font=f_, fill=c)
    for m, s, f, z, c in ((1.055, '5', 'reenie-beanie', .56, G), (1.125, '6', 'reenie-beanie', .56, G), (1.195, '7', 'reenie-beanie', .56, G), (1.265, '8', 'reenie-beanie', .56, G), (1.335, '9?', 'milonga', .34, P), (1.405, '10?', 'milonga', .31, B), (1.475, '11?', 'milonga', .33, P), (1.56, '12?', 'milonga', .31, B), (1.67, '13?', 'milonga', .34, P), (1.82, '14?', 'milonga', .32, B), (2.045, '15?', 'milonga', .36, P)): mark(m, s, f, z, c)
    if new: mark(1.472, '15', 'goudy-bookletter-1911', .37, N_, .62, .97)
    a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float) / 255; z = np.kron(spectral(512, 2.0, 2, 200, 77), np.ones((2, 2)))[:h, :w]; return np.clip(a * (.88 + .24 * z[..., None]), 0, 1)
def grown(w, h):
    """just that bit of it, with the new mark on"""
    H = round(h * (GROWN[1] - GROWN[0]) / (NEW[1] - NEW[0])); W_ = round(w / (1 - NEW[2])); a = growth(W_, H, True); y = round((GROWN[1] - NEW[1]) / (GROWN[1] - GROWN[0]) * H); return a[y:y + h, W_ - w:W_]
def build():
    put('gate', 0, 0, panel(512, 200, CR, TE, [((0, 0, 512, 200), 'PLEASE SHUT\nTHE GATE', 'goudy-bookletter-1911', 68)], 1))
    put('gate2', 512, 0, panel(400, 110, CR, RO, [((0, 0, 400, 110), 'it has been shut', 'milonga', 46)], 2))
    put('back', 0, 200, panel(400, 130, TE, CR, [((0, 0, 400, 130), 'BACK OF SHED', 'goudy-bookletter-1911', 48)], 3))
    put('five', 400, 200, panel(340, 210, PA, IN, [((0, 0, 340, 210), 'back in\nfive minutes', 'reenie-beanie', 78)], 4, False))
    put('nobody', 0, 330, panel(400, 120, '#c9a45c', '#4a3420', [((0, 0, 400, 120), 'NOBODY\nIN PARTICULAR', 'goudy-bookletter-1911', 38)], 5))
    put('shadows', 0, 450, panel(400, 110, CR, IN, [((0, 0, 400, 110), 'SHADOWS (SUMMER)', 'goudy-bookletter-1911', 32)], 6))
    put('num1', 740, 200, panel(130, 130, TE, CR, [((0, 0, 130, 130), '12½', 'milonga', 46)], 7)); put('num2', 870, 200, panel(130, 130, RO, CR, [((0, 0, 130, 130), '9', 'milonga', 78)], 8))
    put('num3', 740, 330, panel(130, 130, CR, TE, [((0, 0, 130, 130), '31', 'milonga', 72)], 9)); put('keep', 400, 410, panel(330, 150, CR, TE, [((0, 0, 330, 150), 'KEEP OFF\nTHE EVENING', 'goudy-bookletter-1911', 42)], 10))
    put('tag', 740, 460, panel(260, 150, PA, IN, [((0, 0, 260, 150), 'HARE\n(sitting)', 'reenie-beanie', 62)], 11, False))
    # the plant label, big enough to read in the hand
    f = panel(512, 330, '#efe2bf', IN, [((0, 14, 512, 100), 'SHADOW, COMMON', 'goudy-bookletter-1911', 42), ((0, 90, 512, 140), 'umbra vulgaris', 'kotta-one', 28), ((0, 160, 512, 300), 'Lift before first frost.\nStore flat. Do not fold\nalong the ears.', 'kotta-one', 30)], 12); put('label_a', 0, 620, f)
    b = panel(512, 330, '#efe2bf', RO, [((0, 12, 512, 62), 'LOST PROPERTY OFFICE', 'goudy-bookletter-1911', 34), ((0, 56, 512, 104), 'our guarantee', 'milonga', 34), ((0, 110, 512, 310), 'Anything left in our care\nwill be kept quite safe until\nits owner comes back for it.\nHowever long. However large.', 'kotta-one', 30)], 13); put('label_b', 512, 620, b)
    save_img(os.path.join(TEX, 'signs.png'), A); return UV
if __name__ == '__main__': build(); print('SIGNS')
