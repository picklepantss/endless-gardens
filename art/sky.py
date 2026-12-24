"""The painted sky: layers of horizontal cloud, no photographs. Also used as the light source for the bake."""
from lib import *
def grad(stops, x):
    xs = np.array([s[0] for s in stops], float); cs = np.array([hexc(s[1]) for s in stops]); return np.stack([np.interp(x, xs, cs[:, i]) for i in range(3)], -1)
W, H = 2048, 768
def paint():
    az = (np.arange(W) / W - .5) * 360; el = np.linspace(78, -12, H); A, E = np.meshgrid(az, el)
    # one long amber evening, salmon going to rust overhead. nothing blue in it anywhere
    near = grad([(-12, '#b5643a'), (-3, '#f0a055'), (1, '#ffd88f'), (7, '#fcc070'), (15, '#f29a54'), (24, '#e07d50'), (36, '#c86852'), (52, '#a9564a'), (66, '#8a4842'), (78, '#703c3a')], E)
    far = grad([(-12, '#8a5238'), (-2, '#cf8652'), (3, '#e09a64'), (10, '#cf8058'), (22, '#b26853'), (38, '#94564a'), (56, '#784742'), (78, '#623b39')], E)
    t = (.5 + .5 * np.cos(np.radians(A + 6)))[..., None] ** 1.3; im = mix(far, near, t)
    r = np.random.default_rng(6)
    def bands(seed, sx, sy, warp=9):
        n = 2048; z = spectral(n, 2.3, 1, 300, seed, aniso=(sy, sx)); y = np.clip(((78 - E) / 90 * (H - 1)).astype(int) * 2, 0, n - 1); x = (np.arange(W) % n)[None].repeat(H, 0); return z[y, x]
    for i, (e0, e1, thr, sx, body, lit, op) in enumerate([
        (30, 62, .57, 5, '#a05a4c', '#ec9a6c', .75), (17, 40, .555, 7, '#bb6a50', '#fab272', .85), (8, 24, .56, 9, '#d2845a', '#ffd596', .9), (1.5, 12, .55, 13, '#dc9564', '#ffe2a8', .85), (-2, 5, .52, 16, '#d58c60', '#ffdba0', .7)]):
        z = bands(20 + i, 1, sx); win = np.clip((E - e0) / 5, 0, 1) * np.clip((e1 - E) / 9, 0, 1); d = (z - thr) + (win - 1) * .25
        a = np.clip(d * 26, 0, 1) * op; edge = np.clip(1 - np.abs(d) * 34, 0, 1); low = np.clip((np.roll(d, -7, 0) - d) * -22 + .25, 0, 1)
        c = mix(hexc(body), hexc(lit), np.clip(edge * .55 + low * .75, 0, 1)[..., None] * (.45 + .55 * t)); im = mix(im, c, a[..., None])
    for _ in range(110):
        x, y = r.integers(4, W - 4), int(r.random() ** 1.6 * H * .36); im[y - 1:y + 1, x - 1:x + 1] += hexc('#ffe9c4') * r.uniform(.15, .8)
    out = srgb(im); return mix(out, kuwahara(out, 5), .85)
if __name__ == '__main__':
    im = paint(); save_img(TEX + '/sky.png', im)
    w = np.zeros((256, 512, 3)); el = np.linspace(90, -90, 256); src = im[::3, ::4]; ys = np.clip((78 - el) / 90 * (src.shape[0] - 1), 0, src.shape[0] - 1).astype(int); w = src[ys]
    w = mix(w, w @ np.array([.4, .45, .15])[:, None] * np.array([1.12, .98, .84]), .52)          # the light it gives is kinder than the colour it is
    w[el < -2] = w[el < -2] * .55; w = np.roll(w, 128, 1); save_img(TEX + '/sky_world.png', w)
    # the sun: a painted paper disc, rings of brushwork, slightly out of round
    n = 1024; Y, X = np.meshgrid(np.linspace(-1.25, 1.25, n), np.linspace(-1.25, 1.25, n), indexing='ij'); a = np.arctan2(Y, X); R = np.hypot(X, Y) * (1 + .006 * np.sin(a * 5 + 1) + .004 * np.sin(a * 11))
    s = spectral(n, 2.2, 2, 80, 3, aniso=(6, 1)); q = np.clip(R + (s - .5) * .16, 0, 1.2); c = grad([(0, '#fff0c4'), (.35, '#ffe3a6'), (.62, '#fdc878'), (.84, '#f6a45c'), (1.0, '#ea8450')], q); c = c * (1 + .10 * np.sin(q * 30 + s * 9) * .5)[..., None]
    al = np.clip((1 - R) * 90, 0, 1); im = np.concatenate([kuwahara(srgb(c), 6), al[..., None]], -1); save_img(TEX + '/sun.png', down(im, 2)); 
    cl = np.zeros((256, 1024, 4)); z = spectral(1024, 2.2, 1, 300, 44, aniso=(1, 11))[:256]; yy = np.linspace(-1, 1, 256)[:, None]; d = z - .50 - .13 * yy ** 2; a = np.clip(d * 22, 0, 1); e = np.clip(1 - np.abs(d) * 26, 0, 1); lo = np.clip((np.roll(d, -5, 0) - d) * -26 + .2, 0, 1)
    cl[..., :3] = kuwahara(srgb(mix(hexc('#cc7a54'), hexc('#ffd898'), np.clip(e * .5 + lo * .8, 0, 1)[..., None])), 4); cl[..., 3] = a * np.clip((1 - np.abs(yy)) * 4, 0, 1); save_img(TEX + '/cloud.png', cl); print('SKY')
