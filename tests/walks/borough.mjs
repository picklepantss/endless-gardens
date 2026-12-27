// Down from the maze with Pell, up the east lane to where a street isn't, and into the archive the polite way.
export const flags = { gap: 1, linen: 1, ma_town: 1 }, pal = 'pell', at = 'maze';
export default async ({ path, go, act, until, ok, ev, wait, choose, knock, face }) => {
  await ev('G.area.arrive("maze", "maze"); 0'); await ok('Pell shows her the town', until('G.area.f.bo_in && !!G.co', 6)); await ok('and remembers he is cross', until('!G.co && G.state.pal === null', 60)); await ok('and goes home', until('G.area.region === "elbow" && G.area.crew.pell.p.z > 7.9 && G.area.crew.pell.p.x < -7', 40));
  await ok('across the yard', path([[-.6, 8.4], [-.9, 5.2], [2.2, .2], [3.6, -4.2], [6.6, -7.2]], { near: .5 })); await ok('and up the lane', path([[6.7, -11.5], [6.6, -15]], { near: .5 }));
  await ok('to where somebody is lighting lamps that aren’t there', until('!!G.co', 60, { to: [6.2, -30], near: .4 })); await ok('there used to be a street', until('G.state.flags.bo_gap && !G.co', 90)); await ok('one of them stayed lit a moment', ev('G.area.ghosts.some(h => h.k > .01)'));
  await ev('G.area.chased = 1; 0'); await ok('a front door opens a crack', path([[8.0, -28.9]], { near: .5, secs: 20 })); await face(9.1, -28.9); await knock(2.5); await ok('and somebody says something', until('!!G.talk.cur || Object.values(G.talk.n).length > 0', 4, { skip: false })); await wait(1);
  await ok('back to the yard', path([[6.7, -20], [6.7, -11], [6.4, -7.4], [2.6, -3.6], [-6.6, 1.8], [-10.6, .2]], { near: .6, secs: 24, run: true }));
  for (let i = 0; i < 3; i++) { await ok('the sentry says ' + ['no', 'no again', 'too much'][i], act('say hello|talk')); await until('!G.talk.busy || !!G.co', 30); await wait(.6); }
  await ok('somebody very small has heard enough', until('!!G.choice', 90)); await choose(1); await ok('an inspection', until('G.state.flags.bo_inspect && !G.co', 60)); await ok('with his boots off the ground', ev('Math.abs(G.area.crew.latch.p.y + .17) < .1'));
  await ok('up the steps', path([[-10.9, .5], [-12.4, .2]], { near: .4 })); await ok('the doors open for her', until('G.area.swings.ar_L.s.x > .5 || G.area.swings.ar_L.to === 1', 4)); await ok('in', act('go in')); await ok('to the archive', until('G.going?.id === "archive" || G.area?.id === "archive"', 20));
};
