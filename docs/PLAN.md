# How the kingdom is put together

A street, a shop, five places and the way home. This page says how it's built and how to add to it. It gives none of the story
away. [SPOILERS-the-whole-story.md](SPOILERS-the-whole-story.md) gives away all of it, along with how the places hand over to one another.

## The two halves

**Blender makes everything you can see** (`art/`). Each file is a Python script for Blender 5.3 (`bpy`). There are no
downloaded models and no generated images: only shapes, noise, light and brush filters.

| Script | Makes |
| --- | --- |
| `textures.py`, `sky.py`, `signs.py` | Tiling painted textures, backcloth skies, hand-lettered signs |
| `sculpt.py`, `folk.py` | The clay: soft blends of solids turned into meshes, cloth, stitches, eyes, bones. `folk.py` is a puppet with any proportions you like |
| `nell.py`, `face.py`, `people.py`, `gardeners.py`, `smalls.py`, `nine.py` | Nell, her face, and everybody else |
| `things.py`, `keepsakes.py`, `jumble.py` | Sixty-nine lost objects, what Nell carries, and heaps |
| `setkit.py`, `oldstone.py`, `shared.py` | Carpentry, hedges, old walls, spires, arches, roots. Whatever is solid is written down as it's built |
| `place.py` | The workshop. Ground, walls with holes in, crooked houses, doors, stairs, shelves, lamps, and the light, baked into vertex colour and one map of the ground |
| `street.py` `shop.py` `maze.py` `borough.py` `archive.py` `valley.py` `tram.py` `palace.py` `sea.py` `home.py` | One place each, built in that workshop |
| `world.py`, `light.py` | The garden, which came first and does it its own way |
| `photo.py`, `oldmap.py` | Pictures of the kingdom that turn up inside it. The game itself is the camera |

**The browser runs it** (`game/`). Three.js, plain modules, no build step.

| Module | Owns |
| --- | --- |
| `game.js` | The engine: walking, knocking, looking, talking, remembering, getting from one place to the next. It knows nothing about any one place |
| `area.js` | What a place is, with sensible defaults |
| `areas/*.js` | One file per place: who lives there, what can be done, what happens. `areas/index.js` is the list |
| `routes.js` | The rule about knocking. Dormant → heard → joined. No drawing; tested on its own |
| `knock.js`, `player.js`, `collide.js` | Aiming and the swing; walking, climbing, crawling; what's solid, and what only the camera has to go round (`veil`: shutters, washing, signs) |
| `camera.js`, `walls.js` | Where to look from. It minds the plan of the place, and then the walls as they were really built, because houses here lean out over the street. With a wall at one of her shoulders it looks over the other |
| `nell.js`, `actor.js`, `puppetry.js`, `seat.js` | Live posing: planted feet, swinging coat, eyes before heads, sitting down |
| `friends.js`, `pocket.js` | Whoever is walking with her, and whoever lives in her coat |
| `loose.js` | What has been left lying about and goes when she walks into it: a ball, a tin, windfalls, somebody's wool |
| `bottles.js`, `nine.js`, `glow.js`, `windows.js`, `wild.js` | Things that turn up in more than one place |
| `talk.js` | Lines and sound captions. Never holds the player still |
| `map.js`, `linen.js` | Her map, in biro. His map, in thread |
| `audio.js`, `music.js` | Every sound and every tune, made as you play |
| `look.js`, `fx.js`, `fuse.js`, `assets.js` | Light, fog, grading; dust and leaves; fewer trips to the graphics card; fetching |
| `save.js` | Checkpoints, and where to wake up if one is wrong |
| `credits.js` | The end |

Data is separate: `data/routes.json` (paired marks, with ids that never change), `data/words/<place>.json` (every line anybody
says), `data/words/all.json` (what isn't said in any one place), `data/audio.json`.

## Rules worth keeping

- A knock is decided on **first contact**, not when the animation ends. Walking off early can't lose it.
- `routes.js` has no way to move a route backwards. Asking again gives the same clue.
- Nothing is ever used up, timed, or needs ears. If it makes a sound that matters, it can also be seen.
- Time of night moves when Nell finds something out, and at no other time.
- Eyes move first. Heads wait until they have thought about it.
- Whoever you knock for was in the middle of something.
- One warm lamp in every place. Shadows are umber, never blue or black. Nell's coat is the strongest blue there is, which is how you find her.
- If players miss something, move the light. Don't add a sign.
- A place reads other places' flags and never writes them. Its private ones start with its own first letters.
- When a scene goes wrong it must still let go: every wait in it has an end.

## Adding a pair of marks

1. Call `mark(...)` at each end, in the scripts of the places they're in, and build those again.
2. Add the route to `data/routes.json` with a new `id`, both `ends`, a `reply` and a `passage`.
3. In the place's file, say what the far end does when it's knocked (`shake`, `woke`) and how the way opens (`join`).

## Adding a place

1. `art/<id>.py`: `from place import *`, put things in the kit, fill in `P`, call `finish()`. Try it with `QUICK=1`.
2. `game/src/areas/<id>.js`: `export const def = {…}` and a class that extends `Area`. Add it to `areas/index.js`.
3. `game/data/words/<id>.json`: what everybody says.
4. `tests/walks/<id>.mjs`: somebody has to be able to walk through it.
5. `node tools/squeeze.mjs game/assets/<id>/<id>.glb`. It takes away the triangles nobody would miss. The light is painted on the
   corners of the triangles, so it looks at the light as well as the shape: a patch of evening sun on a flat wall stays. Then it sews
   up the seams (`sew.mjs`), or the sky would glint through wherever a long edge runs past somebody else's corner. And it looks into the
   brick houses to see which are empty, and writes that down in `layout.json`, so that the game can give those a dark inside.
6. If there are lamps out of doors, set `P.pools`. `art/pools.py` then lays a warm pool under every lantern and the shape of every
   lit window on the ground, over the finished light. `python pools.py <id>` does that step alone.

## Tests

`tests/walk.mjs` plays a place with the stick, the talk button and the knocker, using the script in `tests/walks`. `THUMB=1` plays
the same script on a phone with real touches (`tests/thumb.mjs`), and `PAD=1` on a gamepad (`tests/pad.mjs`). So a script asks for
what a player does (go there, answer the second thing, put it back) and never reaches into the game to do it.
`tests/nosy.mjs` starts where each of those scripts starts, and then does everything there is a button for, talks to everybody and
knocks at everything, several times over, with the sound on. It finds what a story forgets: a bench that nobody has sat on.
`tests/whole.mjs` plays all of them, one after another, on one save. `tests/acceptance.mjs` is older and looks hard at the
garden: what every surface says, the route both ways round, saves, speed, faces. `tests/sound.mjs` listens.
`tests/slow.mjs` lives a long way from the exchange: every painting arrives late, and still nobody may see a place before all of it is there.
`tests/move.mjs` is about her feet: they stay where they are put, walls are slid along, turning round is turning round, a hop goes over nothing she couldn't have walked to, and it is the same on a slow machine, a fast one and a phone.
`tests/tidy.mjs` goes twice round the whole kingdom and finds nothing left lying about: no place but the one she is in and the one before it.
`tests/film.mjs` and `tests/peek.mjs` take pictures; `tests/shots.mjs` takes the ones in `docs/shots`. `tests/doorway.mjs` takes the one that hangs inside the archive's front door.

They run in Chromium without a graphics card, with the test turning the handle, so they say nothing about how fast it is on
a real phone.
