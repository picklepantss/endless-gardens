# Audio slots

Nothing in the garden is a recording. `game/src/audio.js` synthesises every sound while you play, so there are no
licences to clear and no missing files. Every one of these sounds also has a caption, a visible event, or both.

To replace a sound, put a file in `game/audio/` (create the folder) and name it in `game/data/audio.json`:

```json
"knock.wood": "knock-wood.ogg"
```

Leave a slot as `null` to keep the synthesised version.

| Slot | When it plays | What stands in for it when muted |
| --- | --- | --- |
| `knock.wood` `stone` `metal` `clay` `hedge` `cloth` `lawn` `water` | The knocker lands, twice per knock | A puff in the colour of the material, and a caption |
| `reply.tap` `reply.scrape` | A genuine mark answers | High-contrast ring per beat, rhythm dots, a caption that ignores the "Describe sounds" switch |
| `reply.far` | The terrace mark answers | Slower, larger rings, hollow rhythm dots, a caption |
| `rim.appear` | Dust falls and the brass rim shows | The rim itself |
| `route.join` `door.stone` `door.wood` | A pair joins and both ends open | Doors swing, dust, a caption for the end you can't see |
| `tray.rattle` | The shed is knocked, or the bench is | The tray, pot and cups jump; steam; a caption |
| `tray.lift` | Nell picks up the tray | The animation, and her line |
| `vane` | The bench is knocked | The weathervane spins above the wall; a caption |
| `shutter` | Somebody comes to a window | The shutters open |
| `leaf` | A tree lets one go | The leaf |
| `pot.move` | You know when | The pot |
| `eye` | The bust opens one | The eye |
| `step.paving` `step.lawn` `step.wood` `crawl` `climb` | Nell moves | Animation, dust when running |
| `paper` | Map or label in the hand | The map or label |
| `peep` `giggle` | Something in a wall hole ducks, or thinks better of it | The eyes themselves |
| `flap` | A glove takes off | The glove |
| `music.garden` | All the time, from the first step. `src/music.js` plays the tune; a file here is looped instead of it | None needed |
| `amb.garden` | Reserved. Wind and crickets; a file here is **not wired up yet** | None needed |

Voices (`voice.<name>`) are felt mumbles generated from the text of each line, and are always captioned.
They have no file slots yet. If lines are ever recorded, they should be keyed by line, not by speaker.
