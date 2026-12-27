// On the terrace, above the maze: somebody upside down, a photograph with a hole in the view, and a gate.
export const area = 'garden', flags = { tray: 1, arrived: 1 }, at = 'm_terrace', routes = 'G.routes.s.teaspoon.state = "joined"; G.routes.s.teaspoon.used = 1;';
export default async ({ go, path, act, until, ok, ev }) => {
  await ok('along the terrace', go(-5.6, -18.4, { near: .4 })); await ok('somebody is checking a map', until('!!G.co', 10, { to: [-7.0, -18.6] })); await ok('and is not pleased to see her', until('G.state.flags.met?.pell && !G.co', 60)); await ok('she shows him the photograph', act('photograph')); await ev('window.TI = setInterval(() => { if (G.sight) { G.sight.y = Math.atan2(-2.6, 27.1); G.sight.p = Math.atan2(.5, 27.2); } }, 5); 0');
  await ok('it fits, all but a piece', until('!!G.state.flags.gap', 70)); await ok('he comes too', until('!G.co && G.state.pal === "pell" && G.pals.g?.id === "pell"', 40)); await ok('the gate is open', ev('G.area.f.gap === 1')); await ok('along to it', go(-11.35, -19.3, { near: .3 })); await ok('down to the maze', until('G.going?.id === "maze" || G.area?.id === "maze"', 25, { to: [-11.35, -23.5] }));
};
