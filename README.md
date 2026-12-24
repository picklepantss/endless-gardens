# The Kingdom of Lost Things

**Part one: the tea tray.** One corner of the Endless Gardens, an old stone maze at sundown, with a locked gate.

## Play

```
npm start
```

Then open <http://localhost:5173>. You need Node 18 or later, and nothing has to be installed.
Any other static file server works too, pointed at the `game` folder. Opening `index.html` straight from disk will not work,
because browsers block modules loaded that way.

![An old stone wall with spires at sundown, and a root-covered gate with a town showing over the top of it](docs/shots/8-please-shut-the-gate.jpg)

**First thing to do:** walk up the path to the gate. It's shut. Knock on things.

## Controls

| | Keyboard and mouse | Gamepad | Touch |
| --- | --- | --- | --- |
| Walk | W A S D or arrows | Left stick | Left pad |
| Run | Shift | RB, RT or click the left stick | Push the pad all the way |
| Look | Mouse | Right stick | Drag |
| **Knock** | F or left click | X | Knock |
| Talk, read, lift, crawl | E | A | The button that appears |
| Nell's map | M | Y | Map |
| Pause | Esc | Start | Pause |

If a page won't let the game hold the mouse, drag to look and click to knock. Low steps are climbed by walking into them. When you hold something, move the mouse or stick to turn it over.

Settings has rebindable keys, caption size and speed, sound descriptions, bolder reply rings, reduced motion, look speed and
inversion, and volume. Nothing in the garden depends on hearing or on timing.

The game saves by itself, in this browser. **Start again** is in the pause menu, and asks first.

## Look at Nell

With `npm start` running, open <http://localhost:5173/nell.html>. It shows her from the front, three-quarter and side in plain
light, and from the camera the game really uses. Drag to turn her, move the pointer to catch her eye, and try the buttons for
each expression and a blink. Stills are in [docs/nell](docs/nell).

![Nell from the front, three-quarter and side](docs/nell/1-front-three-quarter-side.png)

## Tests

```
npm run test:rules    the route rules and the walls. No browser, a few seconds
npm test              everything, about a minute. Needs Playwright with Chromium
```

## Put it on the web

`node tools/pack.mjs` makes `dist/`, the same game with its models stored as text, for hosts that won't serve `.glb` files.

## Rebuild the art

Everything you see is made by the Python scripts in `art/`, using Blender 5.3 as a module (`pip install bpy`, Python 3.13,
plus `numpy scipy scikit-image pillow`). There are no downloaded models and no generated images.

```
python art/nell.py out          one puppet, a few seconds. `out` is where previews go
python art/face.py              repaint Nell's face and eyes. Their shapes are in the same file, and nell.py builds them
python art/gardeners.py plumb out
python art/textures.py oldstone repaint one texture, or all of them with no name
python art/world.py             the whole garden and its light, about eight minutes. QUICK=1 for a rough one
python art/check_winding.py game/assets/*.glb
```

`node tests/portrait.mjs 1600 1464 2 out.png` photographs the preview page.

More in [docs/PLAN.md](docs/PLAN.md) and [docs/AUDIO_SLOTS.md](docs/AUDIO_SLOTS.md).

Fonts are Milonga, Kotta One, Reenie Beanie and, on the painted signs, Goudy Bookletter 1911 (SIL Open Font License). The renderer is Three.js (MIT). Licences are beside each.
