# How the garden is put together

Milestone one, *The tea tray*. One corner of the Endless Gardens, playable from the back of the shop to the terrace.

## The two halves

**Blender makes everything you can see** (`art/`). Each file is a Python script for Blender 5.3 (`bpy`); there are no
downloaded models and no generated images.

| Script | Makes |
| --- | --- |
| `textures.py`, `sky.py`, `signs.py` | Tiling painted textures, sky layers, hand-lettered signs. Noise put through a brush filter, so they read as gouache |
| `sculpt.py` | The clay: soft blends of solids turned into meshes, plus cloth, stitches, eyes, rigs |
| `face.py` | Nell's face. One skin wrapped over a sculpted head, with openings cut for the eyes and mouth. The eyes are shallow pieces behind the openings, and only the irises slide |
| `nell.py`, `gardeners.py`, `smalls.py` | Nell; six gardeners from one pattern; window neighbours; the brass ear |
| `oldstone.py` | Everything that has been standing a long time: fitted stone walls with broken tops, spires, arches, holes in the wall, roots and vines |
| `setkit.py`, `world.py` | Carpentry, hedges, shed, bench, pond, terrace, the maze and the crooked town beyond them, and the collision that matches the near part |
| `light.py` | Cycles light baked into vertex colour and one ground map |
| `perches.py` | Tests the finished stone for places a glove could sit and be seen. Its list goes into `world.py` |
| `check_winding.py` | Finds any solid that is inside out |

**The browser runs it** (`game/`). Three.js, plain modules, no build step.

| Module | Owns |
| --- | --- |
| `routes.js` | The rule. Dormant → heard → joined. No rendering; tested on its own |
| `knock.js` | Aiming, the swing, the moment of contact |
| `player.js`, `collide.js` | Movement, climbing, crawling, what is solid |
| `nell.js`, `puppetry.js` | Live posing: planted feet, swinging coat and knocker, eyes before heads |
| `crew.js`, `windows.js` | Gardeners and their jobs, neighbours |
| `wild.js` | Eyes in the wall holes, odd gloves that fly about in pairs, shafts of low sun. None of it is needed to finish |
| `music.js` | The tune. Written out note by note in the code and played live; it dips when somebody speaks |
| `talk.js` | Lines and sound captions. Never holds the player still |
| `save.js` | Checkpoints, and where to wake up if one is wrong |
| `camera.js`, `input.js`, `ui.js`, `map.js`, `inspect.js`, `audio.js`, `fx.js`, `look.js` | What they say |
| `game.js` | The cues that connect them |

Data is separate: `data/routes.json` (paired marks, stable IDs), `data/words.json` (every line), `data/audio.json`.

## Rules worth keeping

- A knock is decided on **first contact**, not when the animation ends. Walking off early can't lose it.
- `routes.js` has no way to move a route backwards.
- Loading a save from behind the gate without a joined route puts Nell on the public side.
- Eyes move first. Heads wait until they have thought about it.
- One amber light. Shadows are umber, never blue or black. Nell's coat is the only strong blue in the garden, which is how you find her.
- The bench is not labelled. If players miss it, move the light, don't add a sign.

## Adding a pair of marks

1. Call `mark(...)` twice in `art/world.py` and rebuild.
2. Add the route to `data/routes.json` with a new `id`, both `ends`, a `reply` and a `passage`.
3. Say in `game.js` what the far end does when it is knocked (`shake`) and how the route opens (`join`).

## Not in this milestone

The street, the shop, the clock and the photograph; Pell; travelling companions; the paper courier; the other four regions.
`crew.js` is where companion behaviour would grow from, but there is no companion yet and so no companion recovery.
