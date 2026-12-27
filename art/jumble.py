"""One tile of everything anybody ever put down for a minute. The things from things.py are thrown on a floor and photographed from above, so that a heap can be a heap all the way through."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from things import *
S = 1024; M = 2.7                                                          # pixels, and metres across
s = reset(); cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 1; o = bpy.data.objects.new('c', cam); o.location = (.5, .5, 5); s.collection.objects.link(o); s.camera = o
world_color((1, .93, .86), .95); sun((.45, -.55, -1.0), (1, .92, .80), 2.3, .5)
K = Kit(); r = np.random.default_rng(11); HUE = [C[k] for k in 'rose teal mustard plum blue cream red moss brown pink bone green'.split()]
def wrap(p, rad): return [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1) if -rad < p[0] + dx < 1 + rad and -rad < p[1] + dy < 1 + rad]
def drop(parts, p, R, k, rad):
    for d in wrap(p, rad):
        for q, m, sm in shift(parts, (p[0] + d[0], p[1] + d[1], p[2]), R, k): K.add('all', q, m if m != 'lamp' else 'clay', sm)
def rag(w, h, c, c2):
    a, b, e, f = r.uniform(3, 9, 4); st = r.integers(3); return [(sheet(lambda u, v: ((u - .5) * w + .03 * math.sin(v * a), (v - .5) * h + .04 * math.sin(u * b), .05 * math.sin(u * e + v * 3) + .05 * math.sin(v * f)), 14, 12, lambda u, v: c2 if (st == 0 and int(v * 9) % 2) or (st == 1 and (int(v * 7) + int(u * 7)) % 2) or (st == 2 and min(u, v, 1 - u, 1 - v) < .09) else c, (w * 2, h * 2)), 'knit' if r.random() < .4 else 'canvas', True)]
for i in range(46): p = (*r.random(2), r.uniform(-.22, -.05)); drop(rag(r.uniform(.5, 1.0), r.uniform(.4, .9), HUE[r.integers(12)] * r.uniform(.6, .95), HUE[r.integers(12)] * r.uniform(.7, 1.)), p, rotm(r.normal(0, .25), r.normal(0, .25), r.uniform(0, 6.3)), 1 / M, .3)
KIND = dict(book=42, books=9, boots=15, hat=13, boat=8, ball=10, teapot=9, cup=9, jug=7, alarm=8, clock=8, phone=6, radio=6, frame=16, umbrella=13, suitcase=9, basket=6, violin=7, drum=5, kite=4, blocks=9, keys=9, parcel=8, trumpet=5, jar=9, bottle=12, horse=5, bear=5, hatbox=6, birdcage=3, wheel=3, chair=4, gramophone=2, mirror=4, kettle=5, stool=4, top=7, globe=4, crate=4)
for kd, n in KIND.items():
    for i in range(n):
        big = kd in ('chair', 'suitcase', 'wheel', 'crate', 'drum', 'stool', 'birdcage', 'violin', 'umbrella', 'gramophone'); p = (*r.random(2), r.uniform(-.13, .02) if big else r.uniform(-.05, .09)); flat_ = kd in ('book', 'books', 'boat', 'keys', 'frame', 'kite', 'mirror'); t = (1.45, .12) if kd in ('frame', 'mirror', 'violin', 'kite') else (0, .25) if flat_ else (0, 1.0)
        drop(W[kd](np.random.default_rng(int(r.integers(1 << 30))), None), p, rotm(0, 0, r.uniform(0, 6.3)) @ rotm(t[0] + r.normal(0, t[1]), r.normal(0, t[1]), 0), r.uniform(.95, 1.3) * (.8 if big else 1) / M, .35)
K.add('all', facing(sheet(lambda u, v: (u * 3 - 1, v * 3 - 1, -.3), 3, 3, hexc('#4a3428')), (0, 0, 1)), 'canvas'); K.build()
raw = os.path.join(TEX, f'_raw{os.getpid()}.png'); im = render_to_array(raw, S, S, 40); os.remove(raw); im = mix(im, kuwahara(im, 3), .85); im = down(im, 2); im = np.clip(im * [1.02, .98, .94], 0, 1); save_img(os.path.join(TEX, 'jumble.png'), im); print('jumble', im.mean((0, 1)))
