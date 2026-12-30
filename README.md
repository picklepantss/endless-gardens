# The Kingdom of Lost Things

It's the last Friday of summer, 1989. Nell Vale is fifteen and walking home with some photographs. Between the launderette and
the little yellow house there is a street that wasn't there this morning, and somebody at the end of it is taking down a sign.

A small adventure about getting lost on purpose. A maze that isn't a wall, a town with a hole in it, a valley that everybody
whispers in, a palace nobody finished, and the sea. Nothing in it can hurt you and nothing is on a clock.

![An old stone wall with spires at sundown, and a root-covered gate with a town showing over the top of it](docs/shots/3-please-shut-the-gate.jpg)

## Play

**In the browser: <https://picklepantss.github.io/endless-gardens/>**

Or on your own computer:

```
npm start
```

Then open <http://localhost:5173>. You need Node 18 or later, and nothing has to be installed.
Any other static file server works too, pointed at the `game` folder. Opening `index.html` straight from disk will not work,
because browsers block modules loaded that way.

**First thing to do:** walk home. You won't get there. From then on, what Nell means to do next is written at the top of the
screen. If you don't know where that is, press **H** (or tap **Which way?**) and she chalks an arrow on the ground, with a plain line beside it: which side, how many steps, and what to press when you get there. One turns up by
itself, too, if you've been going round in circles. And knock on things.

## Controls

| | Keyboard and mouse | Gamepad | Touch |
| --- | --- | --- | --- |
| Walk | W A S D or arrows | Left stick | Left thumb down, low on the left, and push |
| Run | Shift (or always, in Settings) | Push the stick all the way, or RB | Push further |
| Look | Mouse | Right stick | Drag |
| Hop | Space | A, when there's nothing to do | Hop |
| **Knock** | F or left click | X | Knock |
| Talk, read, lift, sit, climb in | E | A | The button that appears |
| **Which way?** | H | LB | Which way? |
| Nell's map | M | Y | Map |
| Turn the map over, once there are two | E | A | The button on it |
| Pause | Esc | Start | Pause |

If a page won't let the game hold the mouse, drag to look and click to knock. Low steps are climbed by walking into them. When
you hold something, move the mouse or stick to turn it over. If somebody asks Nell something, there are up to four answers: keys
1 to 4, or up and down and E.

All of this is in the game as well, under **How to play**, on the title page and in the pause menu.

Settings has rebindable keys, how often the chalk arrow helps (always, when you're lost, or only when asked), caption size and speed, sound descriptions, bolder reply rings, reduced motion, look speed and
inversion, volume, and how sharp the picture is (turn that down first if it's slow). Nothing depends on hearing or on timing.

The game saves by itself, in this browser. **Start again** is in the pause menu, and asks first. So is **I'm stuck**.

![A yard with washing lines, a soup stall, and a street of crooked houses going up behind it](docs/shots/5-the-crooked-borough.jpg)

There are more photographs in [docs/shots](docs/shots). They were all taken inside the game.

## Look at Nell

With `npm start` running, open <http://localhost:5173/nell.html>. It shows her from the front, three-quarter and side in plain
light, and from the camera the game really uses. Drag to turn her, move the pointer to catch her eye, and try the buttons for
each expression and a blink. Stills are in [docs/nell](docs/nell).

![Nell from the front, three-quarter and side](docs/nell/1-front-three-quarter-side.png)

## Tests

```
npm run test:rules    the route rules and the walls. No browser, a few seconds
npm test              every place, from the way in to the way out, four times: at the keyboard, on a gamepad, and by thumb on a
                      phone held upright and sideways. Then once more by somebody nosy, who tries everything there is a
                      button for and knocks at the rest, by somebody who only goes where the arrow points, by somebody on a slow connection, and twice round the
                      whole kingdom to see that nothing is left lying about. Needs Playwright with Chromium, and
                      about 25 minutes on four cores
npm run test:whole    the whole game on one save, first street to credits. THUMB=1 plays it on a phone,
                      PAD=1 on a gamepad
npm run test:way      somebody who knows nothing, and only goes where the chalk arrow points, from every place
                      the story can leave her, and from anywhere else she could have wandered off to
npm run test:door     the front page as a visitor finds it: does it say how to walk, and does she?
```

## Put it on the web

The `game` folder is the whole thing: any static host will do. `node tools/pack.mjs` makes `dist/`, the same game with its models
stored as text, for hosts that won't serve `.glb` files.

## Rebuild the art

Everything you see is made by the Python scripts in `art/`, using Blender 5.3 as a module (`pip install bpy`, Python 3.13,
plus `numpy scipy scikit-image pillow`). There are no downloaded models and no generated images. Every sound and every tune is
made in the browser as you play.

```
python art/nell.py out          one puppet, a few seconds. `out` is where previews go
python art/people.py morrow out anybody else
python art/valley.py            a whole place and its light, five to twenty-five minutes. QUICK=1 for a rough one
python art/world.py             the garden, which is older and does it its own way
cd art; python pools.py borough only the lamplight on the ground, laid again over a finished place. A minute
node tools/squeeze.mjs          then pack what Blender wrote, so that a phone can fetch it
```

How it's put together, and how to add to it: [docs/PLAN.md](docs/PLAN.md). Sounds: [docs/AUDIO_SLOTS.md](docs/AUDIO_SLOTS.md).
The story from beginning to end, with everything given away: [docs/SPOILERS-the-whole-story.md](docs/SPOILERS-the-whole-story.md).

Fonts are Milonga, Kotta One, Reenie Beanie and, on the painted signs, Goudy Bookletter 1911 (SIL Open Font License). The renderer
is Three.js, and the models are thinned, packed and unpacked by meshoptimizer (both MIT). Licences are beside each.
