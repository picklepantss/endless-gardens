# Audio slots

Nothing in the kingdom is a recording. `game/src/audio.js` makes every sound while you play, and `game/src/music.js`
writes out every tune and plays it on instruments made of a few plain waves, so there are no licences to clear and no
missing files. Every one of these sounds also has a caption, something you can see, or both.

To replace a sound, put a file in `game/audio/` (create the folder) and name it in `game/data/audio.json`:

```json
"knock.wood": "knock-wood.ogg"
```

Leave a slot as `null` to keep the synthesised version. Files for `music.*`, `amb.*` and the sounds that go on are looped.

**To listen to them outside the game:** `node tests/sound.mjs wav out` writes every one to `out/` as a `.wav`.
Add names for just a few: `node tests/sound.mjs wav out tune.return laugh.small voice.pell amb.sea`.
**To see how loud each one is beside the others:** `node tests/sound.mjs table`.

## The one tune
There is a lullaby, the *Row tune*, in three parts: how it starts (A), the middle (B), and how it gets home (C).
It starts the way somebody knocks on a door on Lantern Row: two slow, three quick.
The shop has only the middle, in a jar. Mrs. Tolley hums the start. Morrow has kept the end. Nobody hears the whole of
it until they are on the tram, and `tests/sound.mjs` checks that no other tune gives it away.

| Slot | What it is | How long before it comes round |
| --- | --- | --- |
| `music.street` | Somebody's wireless, two windows along, and the man who reads the notices | 1 min 10 |
| `music.shop` | The middle of the Row tune on a music box, running down. Then only clocks | 45 s |
| `music.garden` | The garden's own walk, and then a rest for the crickets | 2 min 20 |
| `music.maze` | Plucked, in five, because it keeps thinking of one more thing | 1 min 30 |
| `music.borough` | The town band, which is four people. Afterwards the tuba practises | 1 min 45 |
| `music.archive` | A small organ, two drawers and a typewriter | 1 min 35 |
| `music.valley` | Two towers calling each other in to supper | 2 min 10 |
| `music.tram` | The whole Row tune, on wheels | 1 min 30 |
| `music.palace` | Other people's tunes on wet glasses. Each stops one note too soon | 2 min |
| `music.sea` | A concertina with only the beginning of something | 1 min 25 |
| `music.home` | The Row tune, said once, properly | 1 min 25 |
| `music.credits` | Everybody, in their own clothes. It ends with a knock | 2 min 20 |
| `music.photo` | The middle again, slowly: four people she can't quite place | staged |
| `music.party` | A waltz, all but the one who had the tune | staged |
| `music.gran` | The clock over the cooker, and three notes | staged |
| `music.undo` | The Row tune with its shoes on the wrong feet | staged |
| `music.plan` | Setting off; one more friend joins in every eight bars | staged |
| `music.return` | The first tram home | staged |
| `music.chase` | It only wants to give you something | staged |

`amb.street` to `amb.credits` are the air in each place: traffic two streets over, clocks that don't agree, wind in the
walls, supper being laid, drawers a long way off, sheep, wheels, a party behind a door, water on wood, the first birds.

## Everything else

| Slot | When it plays | What stands in for it when muted |
| --- | --- | --- |
| `knock.wood` `stone` `metal` `clay` `hedge` `cloth` `lawn` `water` `glass` | The knocker lands, twice per knock | A puff in the colour of the material, and a caption |
| `reply.tap` `reply.scrape` | A genuine mark answers | High-contrast ring per beat, rhythm dots, a caption that ignores the "Describe sounds" switch |
| `reply.far` | A mark answers from a long way off | Slower, larger rings, hollow rhythm dots, a caption |
| `rim.appear` | Dust falls and the brass rim shows | The rim itself |
| `route.join` `door.stone` `door.wood` | A pair joins and both ends open | Doors swing, dust, a caption for the end you can't see |
| `fits` | What she is holding up matches what is there | The two pictures join |
| `step.paving` `step.lawn` `step.wood` `crawl` `climb` `squeak` | Nell moves | Animation, dust when running |
| `paper` `pick` `rummage` | Something in the hand, or nearly | The thing itself |
| `hum.a` `hum.b` `hum.c` | Mrs. Tolley, the jar, Morrow's bottle: the tune in its three pieces | A caption, and rings in the tune's own time |
| `far.call` | "Lantern Row! Change here for home!" let out of a bottle across the water | A caption, and the rings going over |
| `shopbell` `lampon` `string` `clocktick` `boxopen` `keys` | The street and the shop | The door, the lamp, the knot, the clock, the box, the rack |
| `tray.rattle` `tray.lift` | The shed is knocked, or the bench is; she picks it up | The tray, pot and cups jump; steam; a caption |
| `vane` `shutter` `leaf` `pot.move` `eye` `peep` `giggle` `flap` | Small lives in the garden | The weathervane, the shutters, the leaf, the pot, the eye, the glove |
| `pin` `unstitch` `gate.iron` | Pell's map; Pell, no longer upside down; the gate | The map, Pell, the gate |
| `shy.door` `stair.lift` `stair.put` `barrow` `hedge` `signpost` `grit` `steam` `window` | The maze | Each of them can be seen doing it |
| `bolt` `town.door` | The door to the town | The door |
| `piano.bump` `piano.note` `piano.whole` `crate` | Heave, Ho, and Tuesday's piano | The piano |
| `line.pulley` `chop` `paper.flap` `paper.unfold` `stamp` `hanger` `sash` `steam.iron` | The borough going about its evening | The washing, the sandwich, the courier, the form, the window |
| `march` `drumroll` `salute` `padlock` | Dame Brindle and Corporal Latch | Both of them, very upright |
| `drawer.slide` `drawer.shut` `drawer.many` `cabinet.open` `card.flip` `ladder` | The archive | The drawers |
| `bell.tower` `sheep.bell` `sheep.baa` `bridge.grow` `bridge.creak` | The valley | The bell swings, the sheep, one more plank |
| `bottle.open` `bottle.catch` `bottle.cork` `laugh.small` | Morrow keeps a sound, or lets one go | The bottle's light, rings in the sound's own time, a caption |
| `tram.bell` `tram.breath` `tram.shy` `tram.start` `tram.stop` `lamp.lid` | Number Nine | Its bell, its eyelid, its colour |
| `model.turn` `window.slide` `stair.deliver` `candle.light` `party.blower` | The palace | The model, the window, the staircase, the flame, the guest |
| `kettle` `cup` `tea.pour` `pencil` `house.unfold` | Gran's kitchen | Steam, the cup, the line on the doorframe, the paper house |
| `splash` `rope` `buoy` `reel` `ferry.start` | The sea | Rings on the water, the rope, the buoy, the rod, smoke |
| `street.tilt` `road.curl` `shout.many` `street.settle` | The answer that isn't one, and putting it back | The whole street |
| `lamp.on` | Each lamp, as it lights, has the next note of the Row tune | The lamps |
| `milk` `mum.door` | Morning | The bottles, the door |
| `tram.run` `ferry.run` `sea.wash` `iron.steam` `ladder.roll` `stream` `crowd` | For as long as something is going on | The thing that is going |

## Voices
Voices are felt mumbles made from the text of each line, and are always captioned. Each speaker has a pitch, a size of
mouth, a pace, and something of what they are made of: Pell has a beak, Dame Brindle is pear wood, Morrow is an
armchair, Thimble is small and round and never says much. The table is `VOICES` in `audio.js`. Anybody who isn't in it
gets a voice made from the letters of their name. They have no file slots. If lines are ever recorded, they should be
keyed by line, not by speaker.

## Using them from the game
```js
snd.play('drawer.shut', at)                       // once. { v: .5 } quieter, { h: 1.2 } higher, { delay: .3 } later, { n: 3 } which one (piano.note, bell.tower, lamp.on, bridge.grow)
const h = snd.play('hum.a', her.p); h.stop()      // long ones follow their place, and can be cut short
snd.loop('tram', 'tram.run', tram.p, { k: .8 })   // goes on. snd.loopSet('tram', { rate: 1.4 }), snd.loopStop('tram')
snd.tune('photo'); snd.tune(null)                 // a tune for one moment, and back to the place's own. 'none' is no tune at all
snd.hush(6)                                       // the band minds its manners for six seconds
```
Arriving somewhere (`snd.scene(id)`) stops every loop from the last place, so an area starts its loops in `reset()` or
`arrive()`, never in `build()`. On the tram the wheels are already going: they are the loop called `'bed'`, so
`snd.loopSet('bed', { rate: .4, k: .5 })` slows them down.
