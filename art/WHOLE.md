READY 83b1456

Branch d2-whole = d2-sizes-on-first (the valley, towers on one or three hexagons) + d2-ui (86d1e3e: the finished interface) + the testers' faults mended here + d2-first as it stood at 03:45 (03be820, with all four polish branches: light, rock, marks, land). After the commit above only this file changed.

d2-first goes on: 2d7be5e and later are looks only and not in here. d2-first in turn lacks the last commit of this branch, the red dots over unhurt foes (game.gd `draw_bars`, bar.gdshader): merge d2-whole there once more.

## The two testers' faults, 23 December
- Wall of Light only on a road somebody will still walk (`their_way()`); else "Put it on the road they walk." and it costs nothing. With the wall in the hand that road is outlined.
- A mine counts the wall of a table mountain as rock: `w.is_face(u, v)`, `w.faces(v)` for the permit, the income and the way it looks.
- "Damage dealt" stands in the panel all night and counts on (`hud.dealt_num`).
- Undo gives back every worker of that day (`tower.hands`). An old farm takes its own worker along. "Try this day again" forgets kills, gold and damage of the lost try (`save()` holds stats, hands, dealt).
- U always answers. Delete finishes only the work on that very ground. A second click on a card within 0.35 s does nothing. No panel beside the end card.
- Words: a tower has a level, the ground has a height. "Needs three level hexagons. Raise the red one first."
- Banner 66 high instead of 106, one row of words (art/ui.py `_hang`, new hang_day/hang_night): both crowns are free.
- Cards: their models sink behind the sill while something is in the hand, in the evening's wide view, at dusk and at dawn (`hud.sink()`), and rise under the pointer.
- Hints about ground stand where they hide least of roads, gates, towers and castle (`hud.beside()`), with a thin line to the ground.
- Road arrows: 1.55 times as large, 48 instead of 80. Colours that share a road take turns.
- Gold: what falls close together is one small number beside the road, three at most (`fx.coin`). The frost ring is faint.
- On brown and grey rock the preview has a broad pale ring; it breathes slowly.
- Kings: `low_sun` in monument.gdshader fades with the sun's own strength, so they are not brown at moonrise; day and evening did not change. The pale jagged sheet beside the right king was the foot of a mountain; it is gone with the new mountains of d2-first-marks.
- From further away than 24 every unhurt foe has a small red dot over its head, small ones a narrower ring: at 1280x800 each one on the road can be counted.

## Which file from which side
- hud.gd: the interface's. Changed: footing words come from `footing(v)` = `g.footing(g.tool, v)` and show only above 0; `t.foot` and `g.w.occ` where a big tower's ground is meant; names of the land from the world.
- marks.gd: the interface's. Changed: `top(v)` lifts marks over paving; `is_fresh(v)`; lines get broader when the camera is far; `dress()` draws the preview in two steps.
- game.gd, world.gd, valley.gd, board, scenery, land: the valley's. game.gd `refresh_marks` collects all rings and calls `marks.points(rings)` once.
- data.gd: the valley's, prices and damage of towers untouched. New: `PLACES`; from d2-first-land the hired hand (`HIRE`) and other waves for nights 2 and 3.
- demo.gd, smoke.gd: both sides joined. Places come from `Valley.TRY` and `ground_for`, never fixed numbers.
- models.gd: `ghost()` is gone, over.gdshader is gone. The preview is preview.gdshader.

## New names
- `Data.PLACES`: what a landmark is called (Stone bridge, Glacier, Mountain lake, Woods, Their gate). A new landmark needs a line here, else its ground is named.
- `marks.on` = all hexagons under the hand, `marks.top(v)`, `marks.is_fresh(v)`; `hud.land(v, by)`, `hud.place(v)`, `hud.footing(v)`, `hud.way()`.
- shaders/preview_depth.gdshader: writes only how near the preview is, so its insides do not show. It runs before preview.gdshader (render_priority 4, then 5).
- `REACH` in game.gd is stronger, because this valley is played from further away.
- `Valley.LOOK` z 41.3 -> 43.5, so the cards do not cover the castle's foot. The same number is in tools/valley.py; valley.gd was changed by hand, not generated again.
- fall.gdshader: lamps and gates only light falling water within their range. Before, half a waterfall turned orange at night.
- tools/smoke.sh waits up to 180 s (`SECS=`), it was 100.

## Pictures
- `title` first in a call. Day 3 and nights in a call of their own, or they show the day of the picture before. A `hold` picture not first, or its hint sits wrong.
- `night2sec12wall` / `night2sec12wallbad` = the wall of light in the hand, over their road or beside it. `night3crowd_ford` stays empty here: with all towers of day 3 nobody gets that far.
- `day2holdknight28_19c3` fits, `day2holdknight19_27c1` is refused, `day2bigfits` / `day2bigbad` find such ground themselves, `day2pickbig` = a big tower chosen, `day3tipfoe`, `day3over22_18`, `hero2` = evening.

## Checks
tools/smoke.sh 0 failures (121 ok), tools/rules.sh 0 failures, import, script check and glbcheck clean. Good bot won 3 of 3 (castle 86), fair bot 2 of 3 (it lost with 53 of 54 slain).
Speed at 1280x800: day 3.75 ms, 1440 draws, 1.44 million triangles; night 3.63 ms, 1465 draws, 1.48 million (before: 4.4 ms, 1650 to 1708 draws). A new place for the hint costs 0.3 ms, once per hexagon.

## Open
- Draws and triangles: FIRST.md wants 900 and 1.3 million. That is the valley with its shadows, not the interface.
- Right in front of a gate, where a wave bursts out, dots still overlap; further along each foe can be counted.
- The knight hides a stretch of the road behind him; arrows shine through him only faintly.
- In the low day view the road arrows are foreshortened and small in the far half; with a building in the hand the view tips and they read well.
- With the wider view (`framed`, d2-first-light) everything on the ground is about an eighth smaller than before.
- out/base and out/fresh are old scratch copies (123 MB, not in git). They were left because deleting them was blocked; the owner may remove them.
