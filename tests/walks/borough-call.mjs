// Back from the valley with somebody who keeps sounds, for one he hasn't got.
export const area = 'borough', flags = { gap: 1, linen: 1, bo_in: 1, bo_open: 1, bo_gap: 1, bo_inspect: 1, registry: 1, bo_out: 1, bo_told: 1, bo_road: 1, va_bridge: 1, morrow: 1, thimble: 1 }, clues = ['registry'], pal = 'morrow', at = 'valley';
export default async ({ path, act, until, ok, ev }) => {
  await ok('round to the stop', path([[9, 5.6], [4.6, 5.0], [2.2, 3.4], [1.9, 2.6]], { near: .5 })); await ok('Mrs. Tolley is in', act('say hello')); await ok('she puts the lamp on', until('G.state.flags.kept === "call" && !G.co', 120)); await ok('Morrow has it', ev('G.state.flags.kept === "call"')); await ok('and it is time to go back', ev('/bridge|valley|back/i.test(G.area.aim())'));
};
