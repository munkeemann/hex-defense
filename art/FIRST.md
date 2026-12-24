# The first level, from the picture (23 Dec 2026)
The owner saw `MAIN/concept/round6/blend.jpg` and said: "This is much better look! Nice job. Now let's try to make that into the first level."
So: **that picture is the level.** While it is being played it must look like that picture. `MAIN` = `../hex-defense` (read only). Read `art/BRIEF2.md` for the tools (true pictures in seconds, checks, commits); this page wins where they differ.
Earlier wishes that still hold: high ridges ("i'm liking the high"), "bigger, more sweeping terrain", room "to place towers, especially of different sizes" (1, 3 and later 7 hexagons), terrain decides paths, reach and building; stylized but rich in crafted detail; calm, uncluttered ground; sun by day, moon by night; later the map grows piece by piece during a run ("a roguelite where every few rounds you add to the map").
## What is in the picture
1. **Two high ridges**, sheer grey walls of hewn hexagonal pillars 12 to 16 levels up, rows of pillars at several heights with broad grey terraces, thick snow with a rounded lip and icicles on the crests, a few single snowy stumps on top. Behind them **smooth snowy mountains**, not hexagons.
2. **Valley floor**: calm bright turf with fine seams; low green terraces (one level each) on the right like wide steps; brown rock strips at the feet of the walls; the castle on its green rise at the lower left; the flat **watch hill** beside it; pine wood left behind the castle and at the lower right.
3. **The river** from the notch at the back to the front right, deep blue with few white crests, one ford of stepping stones right of the watch hill.
4. **Table mountains** with flat golden-brown cracked tops of 7 to 14 hexagons: LEFT table (tallest of the front ones, with lower steps on its left side), MIDDLE table further back on the left bank, RIGHT table (low, in front, on the right bank), two more far back left and right of the river. A **natural stone bridge** runs from the right terrace to the right table and over the river to the left table; the pale road lies on it.
5. **Waterfall** on the right: a small green lake with grass around it, high on the ridge, spills down the wall into a pool, then a second small fall, then a stream to the river.
6. **Glacier bowl** on the left ridge: pale blue ice with facets, a frozen fall hanging from its lip.
7. **Two colossal stone kings** left and right of the notch, dark against the sun. 8. **The red gate**. 9. **Sunset light**: huge soft sun in the notch, gold on every edge that faces it, violet-blue shade on the walls, rose sky with thin clouds, light haze, long shadows toward us, the river shining toward the sun, lit windows and lanterns.
## The camera of the picture
Exactly our `turn75` view: `Valley.STAND` (28.5, 2.5, 20, 46), 27 degrees up, `Daylight.WIDE`. The land lies in the world at x 0..60, z 0..48 (40 x 28 hexagons). New picture name **`hero`** (`hero2clean`, `hero3`) = that camera with the evening light, day buildings as in day2/day3.
## Land data (game/scripts/valley.gd, written by tools/valley.py) - new lists, all optional
- `LOOKS`: level -> look (0 turf, 1 deep green, 2 golden grass, 3 brown rock, 4 grey crag, 5 snow).
- `MOOR := [cells]`: table tops: golden-brown cracked flat stone, whatever their level. Towers of every kind may stand there.
- `BRIDGE := [cells]`: the natural bridge. ROWS holds the height one WALKS on; `UNDER := {cell: level}` is what lies below it (water or ground). Walkable, nothing can be built, raised or lowered there.
- `ICE := [cells]`: glacier (walkable by nobody, no building).
- `TARN := {"cells": [...], "level": n}`: the high lake. `FALLS := [{"top": cell, "foot": cell, "wide": hexagons}]`: falling water, first the big one. Cells of the tarn are walls for everyone.
- `KINGS := [[cell, direction], ...]`: each covers its cell and the six around it (walls for everyone).
- Two roads: **the river road** (gate 0, all nights) from the notch past the kings along the right bank, below the right table, over the ford to the castle; **the high road** (gate 1, from night 3) from the ridge beside the waterfall down the green terraces, over the stone bridge and the tables, down the steps of the left table to the castle.
## Parts (terrain models), names
- Rock and snow (`art/high.py`): `cliff3_a..d` one side of a pillar, 3 levels tall (2.1); `cliff1_a..c` one level; `cliffcap_a..c` the top level of a grey pillar; `crag_*` tops get a bevelled rim so that every pillar stands apart; `snowcap_a..c` + `snowlip_a..c` (one side, rounded, with icicles) + `snowflat_a..b`; `moor_a..c` tops, `moorlip_a..b`; `ice_a..c`, `icewall_a..b`, `icelip`; `scree` fans.
- Landmarks (`art/landmarks.py`, `game/scripts/scenery.gd` = class Scenery, a node that Board or Game adds with one line): waterfall (moving water, foam, mist), tarn, natural bridge pieces, kings, mountains behind the ridges, mist beyond the edge.
## Speed
The whole valley must stay fluid: play view under 7 ms on this card and under about 1.3 million triangles with shadows, under 900 draws. Inner sides that nobody can see are not built; far rows use simple parts; big batches per piece of map.
## While the owner plays League
The picture tool refuses while League is open. Then: run every heavy command through `python tools/quiet.py <seconds> <command...>` (lowest priority, few threads), do work that needs no picture, try the picture again later. Never `tools/shot_soft.sh`.
## Seen by the main session at 12:26 am in first_land's hero3clean (for whoever joins and polishes)
- The left foreground mountain (scenery.gd) fades out with a dotted, see-through pattern over the ridge: a big dotted wedge at the left edge of the picture. No dotted fading in the hero, title or default play view: move that peak back or leave it out there.
- The white crests on the river read as fish or small whales lying on the water. They must read as waves: thinner, softer, joined to the flow, none with a dark belly.
- Compared with the painting: mountains and snow need more rose and gold on the sides that face the sun; the kings are washed out by haze (they should stand dark against the sun); the glacier hardly shows from this camera.
## Finished towers (main session, 12:50 am): take them along when you join
Branch **d2-towers** now holds ALL finished towers, castle, work buildings, enemy gate and scaffold (0 failures there). When joining the parts, also `git merge d2-towers` into d2-first. Only icon_farm.png and icon_mine.png conflict: take the d2-towers versions. It also brings two small code fixes (tower.gd play() queues "idle"; game.gd hold() hides Lv2 on the ghost).
Then: weaken the two castle lamps in game.gd (energy 1.1 and 0.8) or the window glow in the evening, the stone washes out; keep sun.light_angular_distance at 0; the mine at (8, 15) turns its mouth away from the camera (mine_yaw should prefer directions that show it); the second gate at (38, 9) hides behind high rock from the normal camera; level ground or one straight stair in front of the castle gate instead of a pit; art/terrain.py still has old builders of farm, lumber_camp, mine, mana_well, scaffold, portal: remove those functions (the new ones are in art/works.py). Never run them.
Three-hexagon towers (d2-map-sizes) and the new interface (d2-ui) are merged afterwards by the main session: leave them out.
## Seen beside the painting at 12:58 am (first_light/out/joined/hero_beside_target.jpg), biggest differences first
1. Colour of shade: the painting's walls are cool blue-violet in shade with rose-gold only on faces and rims that see the sun; ours are mauve-brown all over. Snow peaks: rose and gold on the sunny side, violet shade; ours are plain white.
2. Haze in the notch: ours is a flat orange fog that swallows the far tables and the kings' feet. The painting keeps them clear, dark against the sun, with the river shining all the way to it.
3. The kings: smaller and darker in the painting, their heads at the height of the far crest plus one body; ours are too tall, too close and washed out.
4. The river: deep blue nearly up to the bank, one thin foam thread; no orange or dotted beach. The red gate glows clearly on open green ground in the painting; ours cannot be found from this camera.
5. The straight line that cuts the sun's lower edge (Scenery.country, probably).
## Big towers and the new interface (main session, 2:00 am): for whoever POLISHES and for the LAST CHECK
Branch **d2-whole** (worktree hex-wt/whole) = d2-first (57020a1) + towers on one or three hexagons + the new interface (d2-ui). Someone is joining it now. As soon as `git show d2-whole:art/WHOLE.md` exists and its first line says READY: `git merge d2-whole` into d2-first BEFORE anything else (read that file: it says what goes where), then polish the whole. Not ready yet when you begin: start with the look (land, light, rock, landmarks), leave hud.gd, marks.gd, tower.gd, data.gd, bot.gd and smoke.gd alone, and merge later, at the latest before you hand over. The last check merges d2-whole once more (small late fixes). Pictures to hand over then show the new interface.
## 2:30 am: the polish is split over four people (this replaces the note above about merging d2-whole)
look (first_light), rock (first_rock), vista (first_marks), play (first_land); then one person joins all four AND d2-whole into d2-first. Only "play" and the joiner merge d2-whole. Last uncommitted touches of an interrupted polish (haze.gdshader, monument.gdshader) are committed here as they were: judge them, keep or drop.
## For the joiner of the polish and the last check (main session, 2:30 am)
- d2-ui is finished (86d1e3e); only demo.gd differs from d2-whole: merge it too.
- fx.gd belongs to nobody yet: gold numbers at night lie on top of each other (ui/out/final/ui_night2fight.png): size 18 instead of 27, outline 8 instead of 14 for ordinary enemies, big only for troll and lich; add up kills within 0.4 s and 1.5 hexagons; start beside the road. The frost ring is overexposed white at night (ui_night3lich.png): much softer.
- The low hint stands behind its hexagon and may cover the castle roofs: find it a better place.

## Joined (23 Dec, d2-first)
- All four parts stand together on d2-first. Mountains: art/landmarks.py mount() (roof-like ridges, broad planes); colours in mount.gdshader; places, sizes and snow lines in Scenery.PEAKS (last number = how high the snow ends, smaller = more snow).
- Evening colours are tuned against each other: haze.gdshader veil_tint (rose walls beside the sun), tile.gdshader lines with `eve` (tops cool grey, walls blue, earth brown), monument.gdshader stone. Change one, then look at hero2clean beside the painting.
- The gold numbers, the frost ring and the hint beside its hexagon are done.
- Open: draws and triangles stand over the goal (about 1440 draws, 1.44 M by day), though the card needs only 3.6 ms; shadows are the largest part.

## Last check (23 Dec, 4:25 am)
- The mountains are one range now: `mount()` has shoulders (knob, where) and round tops; the snow skin (Scenery.country) sinks 4.6 behind the ridge, so their rock shows down to the pillars. Tongues of snow stop at the outline (`slant` in mount.gdshader), or they stand there as dots.
- Evening sky: `long_bank()` in sky.gdshader paints the banks of the picture; six places in degrees from the sun and up (y 0 of hero = 10.8 up, 22.5 pixels a degree).
- Grey terraces: valley.py breaks them into steps and rows after the snow groups (`_grey`, seed 23).
- Sunset on the back meadows: tile.gdshader light(), and the same window in plant.gdshader; `eve` in haze.gdshader keeps the valley floor clear and golden.
- Walls take the mist of their own hexagon (tile.gdshader vertex): no bleached pillars behind the ridge any more.
