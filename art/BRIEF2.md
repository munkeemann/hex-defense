# Detail pass brief (22 Dec 2026)
The owner liked the round 4 concept art ("Very nice! Now put that into the first level. Take the same approach with the towers and ui."). The original wish: "something that keeps it stylized, but really shows detail on the terrain. grass, rocks, pebbles, waves, etc."
So: the first level must LOOK like the round 4 pictures while it is being played, and towers and interface get the same richness: chunky, heroic, stylized, and full of crafted detail.

`MAIN` = `../hex-defense` (read only for you; you work in your own copy, a git worktree on your own branch).
## Targets: LOOK at these first (Read tool)
- `MAIN/concept/round4/look_valley_b.jpg` : THE target. The first level from the game camera.
- `MAIN/concept/round4/look_ford_b.jpg` : the same at the ford, closer. (Its small crowded waves at the lower right are the one thing NOT to copy: fewer, larger, calmer.)
- Close-ups: `MAIN/concept/round4/` meadow, rock, pebbles, waves, falls, forest, summit, road (.jpg)
- `MAIN/concept/round4/judges.json` : what three critics said, with building advice ("build" lens) for this very code.
- True frames of the game today: `MAIN/out/hex_day2.png`, `hex_day2clean_ford.png`, `hex_night3.png`, `hex_title.png`.
## Taste rules (from the owner, over months)
Big shapes first, then rich detail at rims, corners, seams, feet and shores; calm middles. The owner dislikes busy, cluttered ground. One idea per tower; one hero shape; no scattered props; no collections of little buildings. Nothing modern. Fantasy only. Blows visibly land. Hexagons stay readable: six straight edges, flat top, bright rim, clear heights. The road is the palest, calmest strip on the land. Towers and enemies must pop from the ground at 1280x800 with the camera at its normal distance.
"Detail" means crafted things (a chipped stone, a carved groove, a folded hem, a pebble with a light dab), never noise.
## How to work
- Models: `art/kit.py` + your script, run by `python art/build.py <script> --only=name` (background Blender, low priority). Read `art/BRIEF.md` for the model rules; they still hold. After new or changed .glb/.png/.wav: `cd game && "~/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe" --headless --path . --import -- --x`
- TRUE PICTURES OF THE GAME in seconds: `tools/shot.sh <names> [WxH]` -> `out/hex_<name>.png`. It checks the scripts, then draws on the graphics card on a hidden desktop; runs wait their turn, so ask for several pictures in one call. Names combine words: `title day1 day2 day3 dusk3 night2 night3` + `clean` (no interface) + `_ford _crag _meadow _gorge` or any view `at<x>_<z>_<distance>[_y<degrees>]`, e.g. `day2cleanat8.2_5.4_14_y30`. The valley spans x 0..24, z 0..18; castle about x 3.5 z 9; ford about x 14.6 z 8.9; normal play distance is 27.5, closest is about 10. Also `place raise pick close mid far fight lich late`.
- `tools/shot.sh gpu 1280x800` prints the cost of a frame. Baseline before this pass: day normal 4.05 ms card, 0.6 ms draw thread, 485 draws, 302k triangles. After everything is joined we want day normal under 6 ms and under 900k triangles. Say what your part adds.
- If the picture tool says NOT RUN because the user is in a game: do other work, try again later; `tools/shot_soft.sh` (slow, software) is the fallback. NEVER open a visible window. Never touch programs you did not start.
- Look, criticise, fix. At least four rounds of true pictures beside the target, near and at play distance, by day AND by night. Be a harsh critic: put your picture and the target side by side (`python tools/sheet.py out/cmp.jpg 1250 2 a b`) and list what is still missing.
- Checks before you hand over: `tools/smoke.sh` (must end with 0 failures), `python tools/glbcheck.py game/assets`, no script errors.
- Edit only the files you own (listed in your task). If you need a change elsewhere, describe it in your report instead.
- Commit to your branch (small clear commits, ending with the line `Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>`). Never push, never merge into main. `out/`, `art/shots/` stay uncommitted. Never print or store keys; no paid services.
- Code style of this project: compact GDScript, few comments that say why, plain words in anything the player reads.
## Light has its own artist (added 22 Dec, 9:06 pm)
Sun by day, moon by night is built on branch d2-light (`../hex-wt/light`): daylight.gd, sky.gdshader, the light parts of game.gd and models.gd. Nobody else edits those. This overrides any line in a task that says you own the light. Merging of d2-light is done by the main session at the end.
## Notes from the lighting artist (22 Dec, 9:46 pm), for whoever joins the ground
Branch d2-light is finished. When you merge it:
- `water.gdshader`: its sparkle plus the new moon glitter covers the river in white dots at night. In its light() change `LIGHT_COLOR / PI` to `LIGHT_COLOR * SPECULAR_AMOUNT * 1.6 / PI` (tried: lively by day, calm by night), then look.
- `board.gd`, the mist by distance (`clampf(0.30 + d * 0.14, 0, 1)`): use about `clampf(0.16 + d * 0.125, 0, 1)` so more of the outer land shows through. Flat pale mist hexagons in the foreground stand out during the change from day to night (`turn50`, `turn75`, `back60` pictures): give them a softer end.
- New global uniforms for shaders: `sun_dir` (towards the sun or moon that is up), `sun_color` (colour times strength), `moon_amount`, `night_amount` (0 to 1), `day_clock` (seconds).
- Look at the change itself too: `turn25clean3 turn50clean3 turn75clean3 back60clean3 title`. The gorge has not been checked in the new light.
