// Over the sentry's head with the pillowcases.
export const area = 'borough', flags = { gap: 1, linen: 1, bo_in: 1, bo_open: 1, bo_gap: 1 }, at = 'stop';
export default async ({ path, act, until, ok, ev }) => {
  await ok('up the outside stairs', path([[3.4, -4.2], [6.6, -7.2], [6.9, -10.9], [8.5, -10.9], [8.5, -5]], { near: .4 })); await ok('along the gallery', path([[8.5, 0], [8.5, 3.4], [9.3, 3.62]], { near: .35 })); await ok('and up on to the roof', path([[13.6, 3.55], [13.2, 2.2], [10.2, -.4]], { near: .4 })); await ok('which is a roof', ev('G.pl.p.y > 5.2'));
  await ok('there is a basket', act('get in')); await ok('which goes', until('G.area.riding && G.area.rideK > .2', 40)); await ok('high over everything', ev('G.pl.p.y > 4.7')); await ok('a street is not there', until('G.area.rideK > .55', 60)); await ok('over his head', until('G.area.rideK > .9', 60)); await ok('and in at the top drawer', until('G.state.flags.bo_loft && (G.going?.id === "archive" || G.area?.id === "archive")', 40));
};
