"""The painted sky: layers of horizontal cloud, no photographs. Also used as the light source for the bake."""
from lib import *
def grad(stops, x):
    xs = np.array([s[0] for s in stops], float); cs = np.array([hexc(s[1]) for s in stops]); return np.stack([np.interp(x, xs, cs[:, i]) for i in range(3)], -1)
W, H = 2048, 768
# where the sun goes down (degrees east of north), the sky near it and the sky behind you, from the horizon up; then the cloud: (from, to, how little, how flat, body, lit edge, strength)
GARDEN = dict(az=-6, stars=110, near=[(-12, '#b5643a'), (-3, '#f0a055'), (1, '#ffd88f'), (7, '#fcc070'), (15, '#f29a54'), (24, '#e07d50'), (36, '#c86852'), (52, '#a9564a'), (66, '#8a4842'), (78, '#703c3a')],
    far=[(-12, '#8a5238'), (-2, '#cf8652'), (3, '#e09a64'), (10, '#cf8058'), (22, '#b26853'), (38, '#94564a'), (56, '#784742'), (78, '#623b39')],          # one long amber evening, salmon going to rust overhead. nothing blue in it anywhere
    bands=[(30, 62, .57, 5, '#a05a4c', '#ec9a6c', .75), (17, 40, .555, 7, '#bb6a50', '#fab272', .85), (8, 24, .56, 9, '#d2845a', '#ffd596', .9), (1.5, 12, .55, 13, '#dc9564', '#ffe2a8', .85), (-2, 5, .52, 16, '#d58c60', '#ffdba0', .7)])
SKIES = {
    # 1989: an ordinary evening in a town with a launderette. honey, then peach, then the colour of an old photograph
    'street': dict(az=-104, stars=0, near=[(-12, '#c98f5c'), (-2, '#ffdf9c'), (2, '#ffeab4'), (8, '#ffd58e'), (17, '#fbb978'), (28, '#eba378'), (42, '#cf957f'), (58, '#a98a84'), (78, '#8c7f86')], far=[(-12, '#a98066'), (0, '#ecc096'), (8, '#e4b08c'), (20, '#cfa08a'), (36, '#b3928a'), (56, '#978688'), (78, '#827b86')],
        bands=[(26, 60, .60, 6, '#b98a80', '#ffd2a0', .55), (12, 34, .575, 8, '#d99a78', '#ffe0a6', .75), (3, 15, .565, 12, '#e8aa76', '#fff0c0', .8), (-2, 6, .53, 16, '#e0a06c', '#ffe8b0', .6)]),
    # the maze: redder and later, streaked like the back of an old set
    'maze': dict(az=-15, stars=170, near=[(-12, '#8c4630'), (-3, '#dc7c42'), (1, '#ffc06c'), (6, '#f79a50'), (14, '#dd6e44'), (24, '#b9513f'), (38, '#8c3d3a'), (56, '#693237'), (78, '#4c2a33')], far=[(-12, '#5c3428'), (0, '#b0603f'), (6, '#b45c42'), (18, '#8e463c'), (34, '#6c3838'), (56, '#542f36'), (78, '#422831')],
        bands=[(28, 66, .55, 4, '#743840', '#d97a58', .8), (14, 40, .54, 6, '#8f4540', '#f39a5c', .9), (5, 22, .545, 9, '#ad5a42', '#ffc27a', .9), (-1, 9, .53, 14, '#b8643f', '#ffd28a', .8)]),
    # the town: violet that has been warmed up, with the fire still showing underneath it
    'borough': dict(az=-38, stars=260, near=[(-12, '#8a4a34'), (-3, '#e07f40'), (1, '#ffb45e'), (5, '#f28c4c'), (11, '#d06a50'), (20, '#a25560'), (34, '#76486a'), (54, '#54395e'), (78, '#3e2f52')], far=[(-12, '#5a3a38'), (0, '#a86450'), (7, '#935660'), (18, '#784c66'), (36, '#5b4062'), (56, '#483658'), (78, '#382e4e')],
        bands=[(26, 64, .56, 5, '#5f4266', '#c47c78', .7), (12, 36, .55, 7, '#7e4c62', '#ef9a6a', .85), (3, 17, .55, 11, '#a35c54', '#ffb868', .9), (-2, 7, .53, 15, '#b06448', '#ffc878', .8)]),
    # the valley: the last of the light, lying on its side in the lavender
    'valley': dict(az=62, stars=420, near=[(-12, '#a86a52'), (-3, '#f0a870'), (1, '#ffd59c'), (6, '#fdbb86'), (13, '#ec9a80'), (24, '#c98090'), (38, '#9d6f97'), (56, '#77608e'), (78, '#5c507c')], far=[(-12, '#7a5a60'), (0, '#cc9088'), (8, '#bd8290'), (20, '#9f7496'), (38, '#806694'), (58, '#685a86'), (78, '#544b74')],
        bands=[(26, 62, .575, 5, '#8c6c98', '#f0b098', .6), (12, 34, .56, 7, '#b07a90', '#ffc89a', .8), (3, 16, .555, 11, '#d08f80', '#ffe0ac', .85), (-2, 7, .53, 15, '#d8946c', '#ffe0a4', .7)]),
    # over the palace: no particular time at all
    'palace': dict(az=0, stars=900, near=[(-12, '#7a4a3c'), (-2, '#c9804c'), (3, '#e8a45e'), (10, '#c07a5c'), (22, '#8a5a68'), (38, '#5e4668'), (56, '#443a60'), (78, '#352f54')], far=[(-12, '#4c3a4c'), (0, '#8a5c5c'), (10, '#735268'), (24, '#58466a'), (42, '#443c62'), (78, '#322d50')],
        bands=[(22, 60, .57, 5, '#54426a', '#b08494', .6), (6, 28, .56, 8, '#80566a', '#e8a878', .8), (-2, 10, .54, 13, '#a2685c', '#ffc884', .8)]),
    # the sea, a little before anybody is up. peach, and the tide coming in over it
    'sea': dict(az=8, stars=60, near=[(-12, '#d9a084'), (-2, '#ffdcae'), (2, '#fff0c8'), (7, '#ffdfb0'), (15, '#fbc49c'), (27, '#efac98'), (42, '#d79c9c'), (60, '#b58f9e'), (78, '#988498')], far=[(-12, '#b08c88'), (0, '#eec0a4'), (9, '#e4b0a0'), (22, '#cf9f9f'), (40, '#b392a0'), (60, '#98869a'), (78, '#837a92')],
        bands=[(24, 60, .58, 5, '#c0949c', '#ffd8b4', .6), (10, 32, .565, 8, '#e0a898', '#ffeac4', .8), (2, 14, .56, 12, '#f0b890', '#fff6d4', .85), (-2, 6, .53, 16, '#e8ac84', '#fff0c8', .7)]),
    # home again, and it is morning. the same honey as the evening it started with, let down with a good deal of milk
    'home': dict(az=98, stars=14, near=[(-12, '#d2a27c'), (-2, '#ffe6b4'), (2, '#fff4d0'), (8, '#ffe7b8'), (17, '#fbd2a4'), (28, '#ecc2a4'), (42, '#d0b8ac'), (58, '#b2aeb4'), (78, '#9ba4b4')], far=[(-12, '#a8968c'), (0, '#ecccb4'), (8, '#e0beb0'), (20, '#c8b0b0'), (36, '#aea8b2'), (56, '#989eb0'), (78, '#8b98ae')],
        bands=[(26, 60, .60, 6, '#c4aeb0', '#ffe4c4', .5), (12, 34, .575, 8, '#e4b8a0', '#fff0cc', .75), (3, 15, .565, 12, '#f2c49a', '#fff8dc', .8), (-2, 6, .53, 16, '#e8b890', '#fff2cc', .6)]) }
def paint(o=GARDEN):
    az = (np.arange(W) / W - .5) * 360; el = np.linspace(78, -12, H); A, E = np.meshgrid(az, el); near, far = grad(o['near'], E), grad(o['far'], E)
    t = (.5 + .5 * np.cos(np.radians(A - o['az'])))[..., None] ** 1.3; im = mix(far, near, t)
    r = np.random.default_rng(6)
    def bands(seed, sx, sy, warp=9):
        n = 2048; z = spectral(n, 2.3, 1, 300, seed, aniso=(sy, sx)); y = np.clip(((78 - E) / 90 * (H - 1)).astype(int) * 2, 0, n - 1); x = (np.arange(W) % n)[None].repeat(H, 0); return z[y, x]
    for i, (e0, e1, thr, sx, body, lit, op) in enumerate(o['bands']):
        z = bands(20 + i + o.get('seed', 0), 1, sx); win = np.clip((E - e0) / 5, 0, 1) * np.clip((e1 - E) / 9, 0, 1); d = (z - thr) + (win - 1) * .25
        a = np.clip(d * 26, 0, 1) * op; edge = np.clip(1 - np.abs(d) * 34, 0, 1); low = np.clip((np.roll(d, -7, 0) - d) * -22 + .25, 0, 1)
        c = mix(hexc(body), hexc(lit), np.clip(edge * .55 + low * .75, 0, 1)[..., None] * (.45 + .55 * t)); im = mix(im, c, a[..., None])
    for _ in range(o['stars']):
        x, y = r.integers(4, W - 4), int(r.random() ** 1.6 * H * .36); im[y - 1:y + 1, x - 1:x + 1] += hexc('#ffe9c4') * r.uniform(.15, .8)
    out = srgb(im); return mix(out, kuwahara(out, 5), .85)
def world(im, fn):                                             # the same sky as a lamp. the light it gives is kinder than the colour it is
    el = np.linspace(90, -90, 256); src = im[::3, ::4]; ys = np.clip((78 - el) / 90 * (src.shape[0] - 1), 0, src.shape[0] - 1).astype(int); w = src[ys]; w = mix(w, w @ np.array([.4, .45, .15])[:, None] * np.array([1.12, .98, .84]), .52); w[el < -2] = w[el < -2] * .55; save_img(fn, np.roll(w, 128, 1))
if __name__ == '__main__':
    import sys
    for n in [q for q in (sys.argv[1:] or SKIES) if q in SKIES]: im = paint(dict(SKIES[n], seed=7 * (1 + list(SKIES).index(n)))); save_img(f'{TEX}/sky_{n}.png', im); world(im, f'{TEX}/w_{n}.png'); print('SKY', n)
    if sys.argv[1:] and 'garden' not in sys.argv[1:]: raise SystemExit
    im = paint(); save_img(TEX + '/sky.png', im)
    world(im, TEX + '/sky_world.png')
    # the sun: a painted paper disc, rings of brushwork, slightly out of round
    n = 1024; Y, X = np.meshgrid(np.linspace(-1.25, 1.25, n), np.linspace(-1.25, 1.25, n), indexing='ij'); a = np.arctan2(Y, X); R = np.hypot(X, Y) * (1 + .006 * np.sin(a * 5 + 1) + .004 * np.sin(a * 11))
    s = spectral(n, 2.2, 2, 80, 3, aniso=(6, 1)); q = np.clip(R + (s - .5) * .16, 0, 1.2); c = grad([(0, '#fff0c4'), (.35, '#ffe3a6'), (.62, '#fdc878'), (.84, '#f6a45c'), (1.0, '#ea8450')], q); c = c * (1 + .10 * np.sin(q * 30 + s * 9) * .5)[..., None]
    al = np.clip((1 - R) * 90, 0, 1); im = np.concatenate([kuwahara(srgb(c), 6), al[..., None]], -1); save_img(TEX + '/sun.png', down(im, 2)); 
    cl = np.zeros((256, 1024, 4)); z = spectral(1024, 2.2, 1, 300, 44, aniso=(1, 11))[:256]; yy = np.linspace(-1, 1, 256)[:, None]; d = z - .50 - .13 * yy ** 2; a = np.clip(d * 22, 0, 1); e = np.clip(1 - np.abs(d) * 26, 0, 1); lo = np.clip((np.roll(d, -5, 0) - d) * -26 + .2, 0, 1)
    cl[..., :3] = kuwahara(srgb(mix(hexc('#cc7a54'), hexc('#ffd898'), np.clip(e * .5 + lo * .8, 0, 1)[..., None])), 4); cl[..., 3] = a * np.clip((1 - np.abs(yy)) * 4, 0, 1); save_img(TEX + '/cloud.png', cl); print('SKY')
