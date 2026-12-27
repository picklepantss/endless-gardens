export const flags = { knocker: 0 };
export default async ({ go, path, act, until, ok, ev, knock, face }) => {
  await ok('a finger on the knot', go(.4, -4.2)); await face(.9, -5.4); await ok('is wanted', act('hold the knot')); await ok('the clock is tied up', until('G.state.flags.knot && !G.co', 120));
  await ok('up the crates and along the gallery', path([[-1.7, -1.5], [-2.42, -1.3], [-2.48, -2.2], [-2.5, -4], [-2.45, -6], [-2.45, -9.6]], { near: .45 })); await ok('to a box with her name on it', act('take it down')); await ok('which ends up on the counter', until('G.state.flags.box', 90));
  for (let i = 0; i < 9 && !await ev('G.state.flags.knocker'); i++) { if (!await until('!!G.choice || G.state.flags.knocker || G.mode === "inspect"', 60)) break; if (await ev('!!G.choice')) await ev(`G.answer(${i ? 1 : 0})`); await until('G.mode === "inspect"', 6, { skip: false }); await ev(`if (G.mode === "inspect") { T.run(.4); G.inspect.hold.rotation.y = 3.14; T.run(.8); T.tap("act"); }`); }
  await ok('marble, mitten, knocker, photograph', until('G.state.flags.knocker && !G.co', 160)); await ok('the back door wants a knock', path([[-.3, -7.2], [1.7, -7.2], [2.07, -10.3]], { near: .45 })); await face(2.07, -11);
  for (let i = 0; i < 3 && await ev('G.area?.id === "shop"'); i++) { await knock(3); await until('G.area?.id !== "shop"', 8); } await ok('and opens on a garden', until('G.area?.id === "garden"', 30));
};
