"""Things that turn up in more than one place."""
from place import *
STAIR = dict(run=.30, rise=.25, n=10, w=.96)
def staircase(name, S0, card='stairs'):
    """Left and Right's staircase, as its own node: low end at S0, goes up towards +x (3 m along, 2.5 m up), banister on the -y side. card: a key of the place's own sign atlas, or None"""
    S0 = np.array(S0, float); q_ = np.random.default_rng(77); g = K.group(name, S0); RUN, RISE, NS, SW = STAIR['run'], STAIR['rise'], STAIR['n'], STAIR['w']; RD = hexc('#b0402f'); WC = hexc('#a06a42') * 1.1; Q = lambda s, y, z: S0 + [s, y, z]
    for i in range(NS):
        s, z = i * RUN, (i + 1) * RISE; K.add(g, slab(Q(s + RUN / 2, 0, z - .025), (RUN + .05, SW, .05), .012, (2, 5, 2), None, WC * q_.uniform(.92, 1.08), .003, .9, i), 'wood'); K.add(g, slab(Q(s + .012, 0, z - RISE / 2 - .02), (.028, SW - .04, RISE - .02), .008, (2, 4, 2), None, WC * .86, .002, .9, i + 20), 'wood')
        K.add(g, facing(quad([Q(s - .02, -.27, z + .006), Q(s + RUN, -.27, z + .006), Q(s + RUN, .27, z + .006), Q(s - .02, .27, z + .006)], RD), UP), 'knit'); K.add(g, facing(quad([Q(s - .008, -.27, z - RISE), Q(s - .008, .27, z - RISE), Q(s - .008, .27, z), Q(s - .008, -.27, z)], RD * .8), (-1, 0, 0)), 'knit'); K.add(g, tube([Q(s + .004, -.31, z - RISE + .012), Q(s + .004, .31, z - RISE + .012)], [.008] * 2, 5, BRASS), 'metal')
        K.add(g, tube([Q(s + .15, -.44, z), Q(s + .15, -.44, z + .30), Q(s + .15, -.44, z + .42), Q(s + .15, -.44, z + .80)], [.016, .028, .016, .020], 7, CREAM), 'wood', True)
    for sd in (-1, 1): K.add(g, plank(Q(0, sd * .465, .06), Q(NS * RUN, sd * .465, NS * RISE - .04), .30, .045, (0, 1, 0), WC * .9, n=8), 'wood')
    K.add(g, facing(quad([Q(.06, -.45, -.02), Q(NS * RUN, -.45, NS * RISE - .24), Q(NS * RUN, .45, NS * RISE - .24), Q(.06, .45, -.02)], WC * .5), (.6, 0, -.8)), 'wood')
    K.add(g, tube([Q(.0, -.44, 1.0), Q(.15, -.44, 1.08), Q(1.5, -.44, 2.2), Q(2.85, -.44, 3.32), Q(3.0, -.44, 3.40)], [.034] * 5, 9, WC * .8, (2, 1)), 'wood', True)
    for s, z in ((.0, 0.), (3.0, 2.44)): K.add(g, lathe(Q(s, -.44, z), [(.062, 0), (.062, .30), (.040, .36), (.046, .70), (.062, .76), (.062, 1.0), (.050, 1.04), (.070, 1.10), (.075, 1.17), (.045, 1.25), (.01, 1.27)], WC * .85, 10), 'wood', True)
    if card: sign(g, card, Q(1.5, .492, 1.18), .40, .145, (-1, 0, 0), (-.64, 0, .77), frame=False)
    P.hide.add(name); P.extra['stair'] = STAIR; return g
