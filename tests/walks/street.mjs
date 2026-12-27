export const flags = { knocker: 0 };
export default async ({ go, path, act, until, ok, ev }) => {
  await ok('she can walk home along the street', go(-3.05, 1.1, { secs: 40 })); await ok('the key is at the bottom of the bag', act('find your key'));
  await ok('and while she looks for it there is a lane where there was a wall', until('G.state.flags.lane && !G.co', 90)); await ok('the lane can be walked', path([[.85, 1.6], [.85, -3.2]]));
  await ok('somebody is taking down a sign', until('G.state.flags.sign && !G.co', 90, { to: [.85, -6.5] })); await ok('she gets to the door', go(.6, -10.1, { near: .5 })); await ok('and goes in', act('go in')); await ok('to the shop', until('G.area?.id === "shop"', 30));
};
