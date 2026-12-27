// Out of the archive knowing whose name it was. A friend who has decided, a friend who is told, and the road to the valley.
export const area = 'borough', flags = { gap: 1, linen: 1, bo_in: 1, bo_open: 1, bo_gap: 1, bo_loft: 1, registry: 1 }, clues = ['registry'], at = 'archive';
export default async ({ path, act, until, ok, ev, choose, wait }) => {
  await ev('G.area.arrive("archive", "archive"); 0'); await ok('she has not been past him', until('G.state.flags.bo_out && !G.co', 60)); await ok('and has company', until('G.state.pal === "brindle" && G.pals.g?.id === "brindle"', 5)); await ok('Pell is outside his door', path([[-9.4, 2.6], [-7.8, 4.6]], { near: .5 })); await ok('she tells him', until('!!G.co || G.state.flags.bo_told', 6)); await ok('he takes it quietly', until('G.state.flags.bo_told && !G.co', 90));
  await ok('east, past the soup', path([[-3, 6.6], [3.6, 6.4], [9.2, 5.7]], { near: .6 })); await ok('to the gate', until('!!G.co', 12, { to: [13.6, 6.0] })); await choose(0); await ok('which opens', until('G.state.flags.bo_road && !G.co', 60)); await ok('on to the valley', until('G.going?.id === "valley" || G.area?.id === "valley"', 20, { to: [17, 6.0] }));
};
