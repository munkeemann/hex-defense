# The growing valley

Every second or third night the player adds a piece of land to the map. This page says how that works: first in plain words, then the exact rules, then how to build it in Godot.

- `game/scripts/grow.gd` is the system itself. One call grows a piece: `g.add(card, mouth, turn, mirror)`.
- `tools/growstat.sh` measures it, without a window: `road` (how the road of every card winds, bends and narrows), `room` (places for the twelve shapes of towers), `runs` (whole runs of twenty pieces and everything that goes wrong in them), `draw` (all cards from above, `out/growplan.png`). `--only="The Serpent;The Stair"` takes only these cards, `--seeds=8 --places=4` makes the count bigger.
- `tools/growtest.sh speed`, `runs`, `told`: three tests that may run at the same time. They prove the promises in a true `World`, every card against what stands on the ground, the roads that part, and the speed.
- Since the roads wind (rules number 4) there is no twin in Python any more. `tools/grow.py` and `tools/growdraw.py` still give the land of rules 3; only the old paintings (`tools/round7.py`) need them.

The land grows in Godot and is tested there (chapter 7). Chapter 8 says what the choice screen, the drawing of a growing board and the play around it need from it.

## 1. In plain words

You start in a small home valley with a castle, a river and one open end. Out of that open end the enemies come.

When it is time to grow, you get three land cards. You pick a card, an open end, one of a few turns, and which way round it lies. The land grows there. The old gate is gone and a new one stands at the far end of the new land. A fork has two far ends: one more front, and more loot.

The land always looks like one valley, because it is not made of tiles. The game keeps a tree of **valley lines**. The height of every hexagon follows from one question: how far is it from the nearest valley floor? Close by it is meadow, further out terraces, then crags, then snow. A new card only makes the line longer. So the ridges run on through ten pieces in a row, and the river is one river. (One card breaks the river on purpose: behind Lake beyond the Pass a new one begins.)

Three promises hold in every run:

1. **There is always a next piece.** Every open end keeps a free strip of land for itself, all the way north to the rim of the world. A card that would take that strip from any end is not offered there, and four of the cards always fit along the strip.
2. **There is always a road.** Through every new piece runs a lane where no step is higher than one level. It winds, and the land makes it wind: rock walls from both ridges, water, great rocks in the way.
3. **What you own stays as it is.** No height, no wood, no road that you have is ever changed by a new piece. Nor does the player move it: roads and water are fixed (`World.lay`), only other ground can be raised and lowered.

## 2. A run

| | |
|---|---|
| Home valley | put together by the seed: eight characters over six proven roads, each also mirrored |
| A new piece | after every second night, later after every third |
| Offer | three cards whose roads do three different things, nearly always with three different purposes |
| Open ends | one at first, never more than four |
| End of a run | 20 pieces |

**Since 24 Dec the seed puts the home together** (`VALLEYS`, `_any_card`, `_valley_forms` in `grow.gd`): King's, Lake, Falls, Table, Rock, Ridge, Forest or Gorge Valley. The roads are those of the six homes below; the landforms, woods, crystal and stone round them are the seed's. `Run.new_seed` never takes one of the last three kinds again. The names of the six old homes are kept: a save names its home, so a run from before gets exactly its old land, and `RULES` stays 4. **Never change what the old names give.**

The six old homes: **The King's Meadow** (castle and knoll on one side, broad river on the other), **Lake Home** (a wooded isle in a lake), **Falls Home** (a waterfall opposite the castle), **Table Home** (a table mountain watches the way in), **Castle Rock** (the castle high on a rock, the river bends round it), **Twin Shores** (meadow on both sides of the river).

## 3. The cards

**Winding** is the length of the new road as it is walked, divided by the straight way between the two gates. **Steps** is its length. **Places** are the ways to stand and turn a tower, without digging, from which it strikes three hexagons of the road: Archer Tower / Ballista / the scarcest of the third tier / King's Colossus. (`tools/growstat.sh road` and `room`, averages over seeds, turns and mirrors.)

| Card | Purpose | What the road does | What it looks like | Why you want it | The danger | How common | Winding | Steps | Places |
|---|---|---|---|---|---|---|---|---|---|
| **Long Meadow** | room | one wide bend | a wide calm meadow, the road bends round one long green hill | Most room for the biggest towers | One long bend, and no gap to hold | often | 1.49 | 17 | 150 / 6 / 53 / 6 |
| **Crescent Lake** | room | two bends or more | a still lake with a wooded isle, the road runs along two of its shores | The road runs round half a lake | The lake takes ground from the towers | often | 1.33 | 19 | 164 / 8 / 43 / 14 |
| **Twin Tables** | strong place | two bends or more | two flat-topped rocks, one from each side, the road winds between them | The road bends round two flat rocks | The rocks take room from the meadow | often | 1.54 | 21 | 205 / 7 / 39 / 13 |
| **The Narrows** | strong place | a gap for all | two rock spurs reach out of the ridges and almost touch | Everybody must pass one gap | Little room between the spurs | often | 1.34 | 15 | 119 / 2 / 27 / 9 |
| **The Balcony** | strong place | one wide bend | a long shelf high in the ridge, the road runs right below it | One high shelf above a long bend | Only one side is strong | often | 1.95 | 20 | 210 / 9 / 48 / 17 |
| **Ford of the Islands** | strong place | two bends or more | the river spreads out, the road wades slantwise between two rocks | Two bends, and a ford between them | Towers on the banks stand far apart | less often | 1.51 | 18 | 149 / 4 / 41 / 17 |
| **The Stair** | strong place | climbs or comes down | the road climbs in three sharp bends from step to step | Three bends, each higher than the last | Enemies come down from a high valley | less often | 1.36 | 21 | 260 / 6 / 32 / 7 |
| **The Old Wood** | riches | two bends or more | two old forests reach across the valley, the road winds round both | Two bends, and much timber to cut | Forest stands where towers could | often | 1.49 | 20 | 124 / 4 / 17 / 14 |
| **Crystal Gorge** | riches | one wide bend | a deep side gorge full of blue crystal, the road bends to its mouth | Crystal, and one bend everybody takes | No towers on the wall above the gorge | less often | 1.52 | 18 | 157 / 8 / 50 / 24 |
| **Rock Steps** | riches | one wide bend | a flight of giant stone steps bars the valley, the road goes round it | One wide bend round four broad steps | Bare steps, no wood near | often | 1.71 | 18 | 125 / 3 / 15 / 4 |
| **Broken Bridge** | riches | a gap for all | the piers of a giants' bridge, the road passes under its last arch | All pass under one arch, below two rocks | Little room for large towers | less often | 1.57 | 21 | 189 / 7 / 42 / 16 |
| **Hanging Valley** | wonder | two bends or more | a high green shelf with a lake that falls down the wall into a pool | A high green shelf above two bends | The pool makes the ground beside it wet | less often | 1.54 | 22 | 174 / 5 / 49 / 20 |
| **Glacier Bowl** | wonder | two bends or more | a round bowl under blue ice, the road bends in below it | The road bends twice below the ice | Nothing can be built on the ice | less often | 1.46 | 21 | 194 / 9 / 54 / 17 |
| **The Golden Oak** | wonder | parts and joins again | an old golden oak on an isle, the road parts and runs round its lake | The oak's isle lies between two roads | Enemies share out over both shores | less often | 1.24 | 20 | 394 / 18 / 117 / 46 |
| **Stone Kings** | wonder | a gap for all | two giant kings of stone guard a sheer pass | Everybody passes between the two kings | A narrow pass, few places for towers | less often | 1.42 | 22 | 292 / 10 / 69 / 31 |
| **Lake beyond the Pass** | wonder | climbs or comes down | the high road winds down through a pass and round a new lake | Enemies must climb up to your towers | Beyond the pass the land lies low | often | 1.55 | 22 | 251 / 7 / 26 / 5 |
| **The Serpent** | strong place | a long way on little ground | three rock spurs from both sides, the road creeps round each of them | The road winds three times: a long walk | Narrow ground, high and low | less often | 1.83 | 31 | 272 / 7 / 53 / 5 |
| **The Horseshoe** | strong place | a long way on little ground | one flat-topped table, the road runs almost all the way round it | One table sees three stretches of road | Everything hangs on that one table | less often | 2.14 | 37 | 431 / 5 / 83 / 22 |
| **Island Rock** | strong place | parts and joins again | a great rock stands in the way, the road parts and runs round it | One great rock reaches both roads | Goblins go short, wolf riders go long | less often | 1.20 | 19 | 381 / 15 / 108 / 41 |
| **High Road, Low Road** | strong place | parts and joins again | a short high road along the wall, a long low one through the meadow | Two roads side by side, a wall between | The high road is quick, the low one long | less often | 1.37 | 22 | 379 / 14 / 58 / 12 |
| **Raven Gate** | strong place | a gap for all | crags close the valley, one gate two steps wide stands open | One gap for all, high shelves above it | Little room, and all of it is steep | less often | 1.46 | 18 | 155 / 5 / 18 / 3 |
| **Two Rivers** | fork | two valleys | two valleys and two rivers meet at a wooded prow | Both roads bend in to one wooded hill | Enemies come from two sides | often | 1.31 | 16 | 185 / 11 / 39 / 15 |
| **Fortress Rock** | fork | two valleys | a ruined fortress on a great rock between two roads | One great rock reaches both roads | Enemies come from two sides | less often | 1.39 | 16 | 236 / 9 / 30 / 10 |
| **Wide Basin** | fork | two valleys | a great round bowl with a lake, two winding valleys leave it | Room for everything | Two roads, with long ways between | less often | 1.18 | 14 | 133 / 9 / 22 / 8 |
| **High Side Valley** | fork | two valleys | a green side valley winds away up the flank of the ridge | A high corner of rock sees both roads | The second road comes from above | less often | 1.31 | 16 | 228 / 7 / 21 / 6 |
| **Long Way, Short Way** | fork | two valleys | two valleys part: one short and straight, one long and winding | You know which of them comes first | Two sides, and one is very near | less often | 1.17 | 16 | 247 / 8 / 44 / 12 |

Wonders and Fortress Rock come once per run. Lake beyond the Pass comes only from high land. The homes wind 1.3 to 1.7 times, Castle Rock most.

The two lines "why" and "danger" stand on the card as they are: never longer than 40 letters, and true in the game as it is today.

### What the game must learn first

Some cards could do more than give ground. These words stay off the card until the game knows the rule. It says so once: `Grow.gifts = ["loot", "kings"]`. From then on `describe()` gives the words as `gift`, and Rock Steps and Broken Bridge count their loose stones for a mine. Before that `gift` is empty and `rule` names what is missing.

| Rule | Words on the card | Cards | What the game must do | Where it finds the place |
|---|---|---|---|---|
| `wade` | Whoever wades is slow | Ford of the Islands | enemies on foot are slower in water | level below 0, or a cell of `extra.brook` |
| `boulders` | Loose rock feeds the mines beside it / The old stones feed a mine beside them | Rock Steps, Broken Bridge | a mine counts loose rock, piers and ruins as rock faces | `land.rocks` (piers and ruins are in it) |
| `mana` | The falls give mana | Hanging Valley | mana each dawn | `land.falls`: always at least one |
| `frost` | Frost towers near the ice are stronger | Glacier Bowl | a frost tower near the ice gets a bonus | `land.ice` |
| `oak` | Towers near the oak strike faster | The Golden Oak | a tower near the oak gets a bonus | `extra.oak` |
| `kings` | Between the kings enemies walk slower | Stone Kings | enemies near the kings are slower | `land.kings` |
| `loot` | The second road pays double loot | all five forks | enemies from that gate, and from every gate that grows out of it, leave double | `piece.gates[1]`; `gates[i].was` leads from every mouth back to it |

### Rules for the offer

Since 25 December 2026 (`goods` in the save, `Grow._deal`): one of the three is strong, one is rich (a riches card, a whole field or two springs), in seven of ten draws one brings what the run is short of; then a fork if one is due (rule 4) and different purposes (rule 6). Rule 5 fell away. Three Roads does the same beside the road that goes on toward one gate (`Roads3._worth`). Runs without `goods` still draw by the rules below. How much each land brings: `Goods.LANDS`, measured by `tools/goods.sh stat`.

1. The draw depends only on the seed, on how many pieces were added, and on the land as it is. Loading a game gives the same three cards.
2. Weight of a card = how common it is x 0.45 for every time it is already in this run x 0.12 if it is among the last three pieces.
3. Wonders come once per run, Fortress Rock too. Only Lake beyond the Pass may come again. `places()` gives an empty list for a card that may not come.
4. A **fork** is due from the second draw on as long as there is none, and later when forks have become rare (more than 5 x forks + 2 pieces) and fewer than three ends are open. Then one of the three is a fork, **if one fits anywhere**. At the second draw it nearly always does (93 of 96 times). Over whole runs it often does not: in 636 of 1,402 draws where one was due, none was offered. Players who always turn left or right almost never see one. No forks while four ends are open.
5. One of the three is a **room** card if the last three pieces had none and one fits.
6. The rest have a road that does something no other card on the table does (`Card.does`: bend, winds, gap, climbs, long, parts, fork), and a purpose that is not on the table yet, as long as such a card fits.
7. A card is only shown if it fits somewhere now.
8. The Stair and High Side Valley need an end on the low floor. Lake beyond the Pass needs an end on the high floor. That is how a run climbs and comes down again.

## 4. Exact rules

### Numbers

- One small dice of our own (`Dice`, 32-bit whole numbers). Offers are drawn with whole-number weights.
- Waves are sums of four sines. Sine and cosine are our own, made from plain sums and products. Only + - * / and square root are used, because the rest may differ in the last bit from machine to machine.
- Prices of roads are whole numbers, as in `World.path`: 1000 a step, 1200 more for a level up, 1000 more into water, and the direction (0 to 5) so that equal roads are no matter of luck.
- The sheet all land is written on has 512 columns and 372 rows. No line goes further than 340 units to the side or 525 north.
- Only hexagons within 19 units of the new floor are worked on.

### A piece

- A piece is not a fixed shape. It is a line of nodes 1.5 units apart, 18 to 28 units long, plus landforms placed along it: `u` = 0..1 along the line, `v` = units to the side.
- The player owns every hexagon closer than 5 units to its floor, with a soft edge, and whatever the landforms add. That gives about 200 to 590 (middle 325) hexagons per piece.
- Turns: -45, -22, 0, 22, 45 degrees. Forks have three smaller turns. Each also mirrored. No piece **ends** more than 80 degrees away from north. On the way it swings a little and may point further: 274 of 2,311 valley lines did, 261 of them in runs that always turned left or always right, the worst 97 degrees.
- Far from home (more than 120 units of road) pieces get a little wider. They no longer get shorter: a shorter piece would lose its bends.

### What a node knows

`x, z, heading, floor half width, u, way from the castle, river side, river half width, lane side, wall left, wall right, floor level`

### The joint, and why it is exact

- A mouth stores the last node of its line: place, heading, width, river side, river width, lane side, floor level.
- The first node of the new line **is** that node. Every value starts there and changes with a soft curve that is flat at both ends. At the joint itself every card is the same: half width 8, river 3 to one side, lane 2.6 to the other. Which side is which each card says for itself (`out`): the road leaves across from its last bend.
- Both sides of a joint therefore answer to the same height rule with the same numbers. That is why floor, river and lane meet.
- A new line can also change the rule beside land that is already owned (at a bend, or at a fork). Then the difference is carried into the new hexagons and fades over five of them: 100, 85, 75, 60, 40%.
- Owned hexagons are never written, only read.

### The road

This is what makes the land worth fighting for. A road that runs straight is over soon and every tower sees it alike.

- A card gives its road as points `(u, v)`; a soft curve leads through them (`road`, for the other arm of a fork `road2`). Along that curve a lane is kept open, about two hexagons wide, whatever stands there.
- The land forces the bends. `_bluff(side, u, tip)` is a wall of rock from one ridge to `tip`, three levels or more above the road and four units thick; it stops one unit short of the lane. The next wall comes from the other side. `_gate` sets walls from both sides with a gap between them, `_wall` stands free, `_rock` lies in the middle. The river cuts through walls in a deep gorge.
- These walls are firm (`_firm`): no glade, no smoothing and no joint makes them lower. Glades beside a wall come up to its height instead.
- One dug hexagon does not open a wall: it is thicker than that. With one hexagon dug wherever it helps most, the road still winds almost 1.3 times on average.
- `_seal()` looks for what was missed: if somebody who climbs two levels could walk a new piece on less than 80% of its lane, the land is raised there (or the water made deep), up to twelve times.
- A card lies so that its first bend is across the valley from where the road comes in (`_across`). So a card with one road has one mirror at each mouth, not two. Forks may lie either way round.
- What rises right south of the road does so in steps of three levels, so the player looks over it and sees the road.
- **Roads that part** (The Golden Oak, Island Rock, High Road Low Road): `part` says where the road parts and joins, `ways` gives the points of both ways, `up` how high each climbs. `Piece.splits` tells the enemies: `{"from": cell, "to": cell, "ways": [[3 cells], [3 cells]]}`, `from` nearer to their gate. Whoever goes through all cells of one way takes that way. The two are 9 or more steps apart in the middle.

### Height of a hexagon

1. `raw` = distance to the nearest line, minus the floor half width there. Below 0 is floor.
2. Slow waves from the seed push `raw` in and out, mostly by less than 2 units and never by more than 2.9, so walls are not straight.
3. Between two valleys the walls are drawn together so that a real crest stands in the middle.
4. One of four stairs turns distance into a level:
   - meadow terraces: 1 at 0, 2 at 3.4, 5 at 6.6, 9 at 9.4, 13 at 12.6, 15 at 16
   - broad crag shelves: 1 at 0, 4 at 2.2, 8 at 6, 12 at 10.6, 14 at 14.2
   - giant stairs: 1 at 0, 3 at 1.9, 7 at 4.8, 11 at 8, 14 at 11.6, 15 at 15
   - a sheer wall: 1 at 0, 9 at 2.1, 13 at 6, 15 at 10.5

   Every edge after the first also swings by about 1.5 units. A slow wave and the card together pick the stair. One kind of wall runs on for about one piece on average (19 units), at most for about five. The ridge itself runs on; only its steps change.
5. **Sight rule:** south of a floor the land rises at most 2.4 levels per row, for seven rows. The game camera looks from the south and must see the floor. South of the road itself even the landforms keep to three levels a row, for five rows, so walls of rock do not hide it. Elsewhere landforms and joints come on top of the rule.
6. The card's landforms are set on top. Then single hexagons and patches smaller than six are smoothed away **inside the new piece**. At the joints some are left (see chapter 10).
7. Land outside what is owned (the mist) follows the same rule. So the mist already shows how the valley could go on.

### The river

- Every node knows where the river runs and how wide it is. Deep channel with a wadeable edge. The width shrinks slowly from the castle upstream.
- A deep channel is forced along the middle, also through the walls of rock: there it runs in a gorge. It is open where the road crosses, and at about five more hexagons in a whole land, mostly where a fork begins. The isles of The Golden Oak and Lake Home stand in it.
- Lake beyond the Pass has a dry stretch. Behind it the water has no link with the castle's river any more.
- In a high valley (floor level 3) the water stands at the height of the floor. All of it is deep (TARN, which the game knows), except where the lane or a ford crosses (BROOK: whoever walks through it is slowed as in low water, `World.wades`).

### Falling water

Hanging Valley and Falls Home carry a lake on a green shelf in the wall. It falls into a pool at its foot, always at least three levels at once.

- The shelf needs a place where every hexagon under the lake, the fall and the pool, and one ring round them, can become the player's: free land, nearest to the new line, outside all kept ways. The wanted place is tried first, then up to 0.3 of the length further along, on both sides, then a smaller lake nearer to the floor. Three in ten shelves hang at another place than the wanted one. No wall of rock is set where the water falls.
- If there is no such place, Hanging Valley does not fit there (2 of 4,402 places).
- From the lake straight to the pool everything high carries water at the level of the lake. The next hexagon is the pool. No ledge stays between them.
- The lake runs out nowhere else. Where its shore would stand open toward lower ground, that hexagon is grass.
- `land.falls` names the last high hexagon and the one below it.

### Castle, kings, table tops

- The castle covers seven hexagons. Its gate looks in direction 2, two steps from the middle, as the game's model has it (direction 4 in a mirrored home). The marshal stands beside the step. From the gate an even stair of one level per hexagon goes down to the lane. All ground within 8.6 units of the castle is owned.
- A stone king stands on seven level hexagons. Where there is no such place, there is only a heap of stone.
- The great tower of Fortress Rock stands on three level hexagons that share a corner, at the back of the rock. The rock is 5.5 units wide round its middle, so four towers of three hexagons fit in front of the ruin (on each of 22 rocks). Both roads run close under it.
- The piers of Broken Bridge are written after the loose stones, and glades never level a pier or the ruin. So every bridge has both piers.
- Crystal Gorge: the player must see into it. South of the gorge the wall goes up in terraces: at most 2, 4, 5, 7, 9, 11 and 13 levels above the floor of the gorge, 1 to 7 rows away. The nearest five of these rows belong to the piece. One group of crystals stands at the mouth. At least half of all crystals are in sight in every gorge that was counted (24). Where the piece has little room beside old land, only two to four crystals are left.
- Tops of tables, steps and ledges above level 3 are MOOR: any tower may stand there. High green shelves are turf. Ice is solid, nobody walks on it.

### The misty land

After every piece, eight rings of hexagons round it get the level that the height rule gives them, joined softly to what is owned. The next piece does not have to keep to it. Only these rings are worked out again, and the land round a mouth whose kept way had to change.

### Room for towers

After the landforms, four glades are laid along every lane, two on each side: where seven hexagons can be made level with the least change, they are. Next to a wall a glade takes the height of the wall, so there is ground for big towers up there too.

### No shortcuts

Where the new rim meets land of a valley that is not on its own way home, there are at least three levels of cliff (in new runs at all but 4 of 3,864 such places).

### Roads and gates

- The gate stands on one of the last six hexagons of the lane, just inside the mouth. It wants dry ground: the lane, then the ground right beside it, only then the water. Before, one Ford of the Islands in ten had its gate at the wrong end, two steps from the old one, because the rest of its lane was wet.
- It looks down its valley. If a wall, a wood or a lake is right before it, or if the road leaves more than one turn to the side, it looks where the road goes. Stone kings always look down the valley.
- When a piece is added, the old gate becomes a **milestone**. Only the road from the new gate to the milestone is worked out, over the new land. The rest of the road stays exactly where it is.
- It is worked out for climb 1 and for climb 2 (goblins), with the costs of `World.path`.
- In the game enemies walk from milestone to milestone by the world's own search (`Grow.way(w, g.milestones(mouth), climb, floats)`), so walls and digging count. Where a road parts, they go through the cells of one way of `Piece.splits`, and through the other if that one is shut. If the world looks for the whole way at once instead, about a tenth of the old road jumps to another place whenever land is added (4,179 of 44,469 hexagons; from milestone to milestone 27).
- The lane never has a step above one level. If a landform makes one, the lane hexagon is moved.

### When a card fits

All of this must be true for the mouth, turn and mirror:

1. The heading stays within 80 degrees of north.
2. The new floor touches no owned hexagon.
3. The new floor keeps its distance from every other floor: both half widths + 11.4 units, and up to 5 more if one lies south of the other. Close to the mouth they share, less is enough. A card laid exactly along a kept way may come 1.5 units closer.
4. Not more than four open mouths.
5. **Every** open mouth, old and new, still has a **kept way** (next section).
6. Hanging Valley: its shelf finds a place (see "Falling water").

### The kept way, and why no run can dry up

- A kept way is four plain pieces that turn towards north, then a straight strip to the rim of the world. It is 11 wide to each side (up to 12.2 far from home) and keeps the same distances as in rule 3 from all floors and all other kept ways.
- Its shape belongs to the place, not to the mouth. After a card is laid along it, the rest of it is still the same way.
- The Narrows, The Balcony, Rock Steps and Raven Gate are never wider or longer than a kept way (`PLAIN`: 18 long, 11 wide). Laid along it, without a swing of their own, they always fit. So every mouth can always grow, and three cards can always be offered.
- When another card gets in the way, nine other ways are tried for the mouth it blocks. If none is free, that card does not fit at that place.
- No landform ever takes a hexagon of a kept way.
- The first version kept only 60 units free. Run 115 of the proof dried up after 16 pieces because of that.

## 5. The camera

- **Game view:** 52 degrees down, from the south, as now. The sight rule keeps the floor visible (numbers below).
- **Hero view:** low behind the castle, looking north up the valley into the sun. It starts 18.5 high and rises to 29.5 at 20 pieces, tilt 13.6 to 17 degrees, and never turns more than about 14 degrees to the side. Use it at dawn, at dusk, and when a run ends.
- **Choice view:** 44 above the mouth, 49 south of it, looking down on it. The three cards float beyond the mouth as separate blocks.
- Fog must hide the rim: the far land takes the colour of the sky behind it.

## 6. Game rules that go with it

- Height for building and range is counted from the land as it grew, not from what the player dug or raised. Otherwise raising land next to a mouth would change the fit.
- Nothing may be built, dug or raised within three hexagons of an open mouth.
- All enemies of one kind use one road table (next step for every hexagon, worked out once from the castle outward), not a search for each enemy.
- Paved road costs 0.6 when the player has blocked something, so enemies return to the road.
- Long roads: where no tower sees them enemies walk up to `RUN.dash` units a second, and near the towers the slow ones step out (`RUN.top`, `RUN.pace`), if a night would last longer than `RUN.longest` seconds (`Run.muster`).
- Late in a run all enemies of a night arrive within 25 seconds, at all gates at once.
- One more front brings about 30% more enemies in total, not twice as many (`RUN.front`). A card with a fork must say so: `Run.more_words(d.fronts_added, d.fronts)`; `hud.foresee(d.fronts)` shows tonight's numbers with that card, `hud.foresee()` those without it. The kind of night does not depend on the number of gates (only `storm` takes another one's place), so the number with a fork is always higher.
- The card shows: how much longer the road gets, number of fronts, places for 3 and 7, high places, wood, crystal and stone.
- The preview is made by the same code on a copy, so it is what you get.

These numbers come from thinking and from the reviews. They are not play-tested.

## 7. Proof

All of it runs without a window: `tools/growtest.sh speed`, `runs`, `told`, then `tools/growstat.sh runs --seeds=70 --from=1000` for whole runs (about five seconds each), `road` and `room` for the cards. While somebody plays on this computer: through `python tools/quiet.py`.

### Whole runs, rules 4 (23 December 2026)

```
320 runs of twenty pieces (seeds 2000 to 2119, 3000 to 3199), three tastes: any card anywhere, always the first place, always the longest road
FAULTS (ran dry, under three cards, a mouth shut in, no road, a broken or moved road, a shut way, owned land changed, another land from the same choices): 0
hexagons of a piece 199 / 325 / 603 (least / middle / most) | open gates at the end 1 / 4 / 4 | steps from a gate to the castle 76 / 239 / 485
winding of a new road 1.45 on average, 1.0 / 1.42 / 2.79
roads that part: 905 pieces, all with both ways told to the enemies, 9 to 13 steps between the two in the middle
hidden from the player behind higher land at 52 degrees: floor 4.3%, road 1.0% | three cards of a morning with three kinds of road: always
```

Before that, 2 of 94 runs had a fault, and both are whole now. In one a mouth was shut in at the north rim of the sheet: the sheet is longer now. In the other a piece had no road: where two ways join, the second had changed the steps of the first. Now both settle together.

### How the roads changed

| | rules 3 | rules 4 |
|---|---|---|
| winding (road as walked / straight way), average over the cards and homes | 1.05 | 1.49 |
| the least and the most winding card or home | 1.00 / 1.39 | 1.17 / 2.14 |
| pieces with a gap of three hexagons or less that everybody must pass | 40% | 89% |
| winding when the player digs one hexagon where it helps most | 1.01 | 1.29 |

For goblins, who climb two levels: 1.01 before, 1.44 now, because the walls are three levels high or more.

### Room, rules 3 and rules 4

Ways to stand and turn a tower, without digging, that strike at least three hexagons of the road, per piece / towers that fit side by side:

| | Archer | Pikes | Mangonel | Ballista | Frost | Knight | Trebuchet | Spire | Cannon | Bastion | Cathedral | Colossus |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| rules 3 | 104 / 38 | 5 / 3 | 60 / 17 | 2 / 1 | 28 / 8 | 6 / 2 | 34 / 10 | 38 / 4 | 21 / 6 | 44 / 6 | 15 / 4 | 12 / 1.5 |
| rules 4 | 232 / 82 | 9 / 6 | 159 / 35 | 9 / 5 | 72 / 18 | 9 / 4 | 92 / 21 | 77 / 8 | 55 / 14 | 103 / 13 | 29 / 8 | 20 / 2.6 |

8 pieces in 100 have no place for a King's Colossus (before 23), 2 in 100 none for a Star Cathedral or a Ballista (before 2 and 42).

### Every card keeps its word

`tools/growtest.sh`, with other work going on:

- **told:** 132 pieces, every card five times: water falls three levels or more at all 232 falls, all 1,054 gates look at free ground, The Stair goes up and the Pass goes down, every bridge has two piers, every wonder stands. Three cards whose road parts, laid 18 times: both ways can be walked, all 18 are told to the enemies, nine steps or more between them. **0 faults.**
- **runs:** 126 pieces in a true `World`: three offers that fit, a road from every gate on foot, for climbers and floating, owned land untouched, previews come true, a saved run is the same land. **0 faults.**
- **speed:** a piece 59 ms (95 of 100 under 92), a preview 68 ms, three offers 6 ms, a new run 138 ms, loading 20 pieces 1.8 s. Not measured on the Steam Deck.
- `tools/wondertest.sh`: every fortress rock carries two to four towers of three hexagons, in every gorge at least half of the crystals are in sight.

## 8. How to build it in Godot

### What is there

`game/scripts/grow.gd`, class `Grow`:

```gdscript
var g := Grow.new(seed)                       # any whole number; or Grow.new(seed, "Lake Home", -1): home and mirror by hand
var w := World.new(g.first.land)              # the home valley, a whole Land with castle, gate, camera
g.offers()                                    # three card names
g.places(card)                                # [[mouth, turn, mirror], ...], the straightest first; [] if the card may not come (again)
g.preview(card, mouth, turn, mirror)          # a Piece; nothing has changed
g.describe(card, mouth, turn, mirror)         # the same as "piece", with everything the card says (below)
var p := g.add(card, mouth, turn, mirror)     # the one call that changes the land; null if it does not fit
Grow.join(w, p)                               # the world takes it: the old enemy gate goes, the new ones come
g.milestones(mouth); Grow.way(w, stops, climb, floats)      # how enemies walk
g.save(); Grow.from(saved)                    # seed, home, mirror, choices, number of the rules. null if the rules have changed since: now 4
g.add_later(...); g.prepare_later(); Grow.from_later(saved)      # the slow ones on a thread (below)
Grow.gifts = ["loot"]                         # what the game has learned (chapter 3)
```

What `describe()` gives:

| | |
|---|---|
| `card`, `role`, `look`, `why`, `danger` | name, purpose, three texts |
| `gift`, `rule` | what the card promises beyond the ground, empty until the game knows the rule; the name of the rule |
| `mouth`, `turn`, `mirror`, `piece` | where it lies, and the land itself |
| `roads` | the new road of every new gate, hexagon by hexagon, from the gate to the old one |
| `steps_before`, `steps_after` | road to the castle now, and from every new gate. Enemies may find a way that differs by some steps, and digging or walls change it: write "about 40 steps" |
| `fronts`, `fronts_added`, `hexagons` | enemy gates afterwards, how many more, size |
| `room3`, `room7` | places for towers of 3 and 7 hexagons, side by side within two steps of the new road, on ground where every kind of tower may stand. Steep ground does not count |
| `wood`, `crystal` | forest hexagons, springs (one mana well each) |
| `stone` | rock faces beside the three best places for a mine, together. A mine earns 12 stone and 8 gold a day for each. The same count as `World.faces()` |

A `Piece` holds `land` (a `Land` with only the new hexagons, the new enemy gates and the misty land round them), `cells`, `closed` (the enemy gate that is gone), `gates` (numbers of the new mouths) and `extra`: what `Land` has no list for yet (brook, oak, ruin, pier, field, fall), and `splits`: where its road parts and joins again (chapter 4, "The road").

How kinds become land: wood and the oak are forest, loose rock, piers and ruins are rocks, high water is tarn at the level of its ground, table tops are moor, green above level 3 is lawn. Levels are the game's own, so `Valley.LOOKS` colours them like the first level.

### On a thread, and the order of a morning

One `Grow` belongs to one thread. `add()` takes about 60 ms and changes it step by step; whoever asks it meanwhile from another thread gets half-finished answers. So slow work is always done on a copy, and the copy then takes the place of the old one. `Grow.Later` does that:

```gdscript
# dusk: the three cards for the next morning, at all their places (3 to 6 s)
ready = grow.prepare_later()
# morning: the choice opens
var cards := ready.wait().cards               # done long ago; wait() must be called once in any case
# the player has chosen: the block sets off, the land is worked out beside it
next = grow.add_later(card, mouth, turn, mirror)
# every frame while the block flies
if next and next.done():
	next.wait(); grow = next.grow; lay(next.piece); next = null
```

`lay()` is the only step that touches the game: `Grow.join(w, piece)` (or the scenery's own call, if it joins the land on its thread), then gates, roads, towers near the new land, save. No number of an enemy gate outlives it. Cards from `prepare_later()` are only true for the land they were made for; make them again after every new piece.

### Drawing it: `grown.gd` (class `Grown`)

It takes the place of `Scenery` in a run that grows, and `Grown.Ground` the place of `Board`:

```gdscript
Grown.prepare()                              # as early as you like (title): reads the models on other threads
var o := Grown.open(Grow.new(seed))          # or Grown.open(saved): {grow, world, extra}
board = Grown.Ground.new(); add_child(board); board.setup(o.world)
scenery = Grown.new(); add_child(scenery); scenery.extra = o.extra; scenery.setup(board, light)
scenery.grow(o.grow, card, mouth, turn, mirror, lanes)      # lanes(world) -> the roads; asked on the thread
scenery.gates(old_nodes, new_nodes)          # when "taken" comes: the old gate sinks and is freed, new ones come up
scenery.skip()                               # at any time while busy
```

- `grow()` returns at once. A thread works out the piece (`Grow.add`) and everything that is drawn (0.3 to 0.5 s) while mist gathers over the place. Then finished lists go to the graphics card, about 2 ms a frame. Then the land rises for 2.6 s: columns in a wave from the old mouth, the water behind them, trees last. The old misty hexagons stand until the wave is there. `add(piece, lanes)` is the same with a piece that is already there, `finish_now()` does all of it at once (before saving). `refused`: the card did not fit there.
- `taken`: world and board know the new land. `risen`: it stands. Give no orders while `scenery.busy`.
- What rises, and when, is known by the shaders alone (`rise.gdshaderinc`): every hexagon carries the number of its piece, one clock runs.
- Further than 100 units from the eye a hexagon is one plain column of 18 triangles (`far.gdshader`), decided hexagon by hexagon. The enemies' road is painted on it; stairs and stepping stones are drawn at every distance. When a hexagon is dug, its column follows (`Ground.recolumn`).
- **There is one water.** A high brook or lake is the river lifted by so many levels, with its bed, shores, reeds and surface; its ground lies one level deeper than what one walks on (`Ground.wet`). Where the land beside it is lower, a grassy bank holds it, so a hole dug beside a lake stays dry. Where a fall goes over, the bank is left out (`Ground.brink`).
- Misty land: ridges sink ring by ring where they end, what is thicker than `CARVED` is drawn see-through (`far_air.gdshader`), and so is the snow behind the ridges where the mist takes it (`snowfield_air.gdshader`).
- `Grown` leads the evening sun by itself: `_sun_place()` looks for the lowest gap in the skyline of `hero_view`, no mountain is set before it, and `shine()` glides `light.notch` and `light.disc` there.
- `Grown.play_view`, `play_far`, `hero_view`, `choice_view`: the camera of chapter 5.
- Pictures and measurements: `tools/grown.sh p8hero_eve,p14play 1280x800 11`; also `film8`, `dig9`, `time`, `gpu14`, `test9`.

### The country round the grown land

All of this is in `grown.gd` and holds for a run only; the first level is drawn as before.

- **Mountains fit.** A mountain of the wide country is made smaller until no side of it stands over an owned hexagon; one that would get narrower than a tent is left out (`_fit_hills`). This is done again with every new piece. Proof: `tools/runtest.sh --land` sends a ray down on every owned hexagon.
- **Clear hollows.** Mist lies only where the misty land is wide. A small pocket between owned hexagons is found by flooding from outside (`Ground.outline()`) and stays nearly clear (`POCKET`).
- **Columns in the snow.** Behind the ridges stand groups of rock columns with snow on them, close to the ridge many, farther out few (`_crags`, `CRAGS`). They are one MultiMesh with the shader of the far hexagons (`alone = 1`). Low steps of snow lie in shelves two levels high, not in single hexagons.
- **The light stands between the kings.** Once the stone kings are on the land, the evening sun and the moon go down between them (`_sun_place`). Their stone is solid and violet-grey in a run (`in_run` in `monument.gdshader`).
- **Frost is a crust, not a coat.** In a run a frozen enemy gets `rime.gdshader`, thin on the front and bright at its edges, so one still sees who it is.

### No long frames

What is needed for the first time costs far more than later. The shaders and models of the three blocks are read behind the title (`Growth.warm`), the shaders of the building preview are kept for good (`marks.gd`), and the horn and the new day do one job a frame (`Game.later`, `Hud.deal_jobs`). `tools/shot.sh run263_live10` plays from one evening to the next day and says what every frame over 20 ms did.

### What the run does now (23 Dec 2026)

`scripts/run.gd` (class `Run`) and `game.gd` have done points 2 and 4 of the list below. `Run.settle(w)` must follow whenever the world has changed or was swapped: it works out the milestones of every gate and what a run forbids (`w.kept`, `w.loose`). `Grown.setup()` swaps the world once at the start and `Grown.add()` at each growth, both empty those two; `game.gd` calls `settle()` after both. Rules of the cards that work: wade, kings, frost, oak, mana, loot, boulders (`Data.GIFTS`).

### How the game uses it

`game/scripts/growth.gd` (class `Growth`) is the joint. Before the board is set up it claims the places of the landmarks (`Wonders.claim`) and puts `Grown.Ground` and `Grown` in the place of the first level's board and scenery. On the evening before new land it starts the cards on a thread; the three blocks are laid during the night. A chosen piece is made with `add_later()`, then `Grown.add()` lets it rise, and only when it lies there does the camera go home and the day begin. Two grown lands may be worked out at once (title: a new one and the kept one), so whatever is shared between threads must not be changed there: `Hex.near()` fills its table beforehand.

### What the other scripts still need

Measured without a window on one run of 12 pieces of the first version, with the scripts of the first level; the board and the scenery took every piece without an error. Scripts made for the growing land (`choose.gd`, `grown.gd`, `wonders.gd`, `run.gd` on their own branches) already answer most of it.

1. **`scenery.gd`: `renew()` takes up to 2.7 s.** (Settled: grown land uses `grown.gd` instead.) `lake()` makes one pond of all water on the highest level, over the whole length of a high river. One pond per patch (`Grow.ponds(land)`) takes 4 to 75 ms each. Better still: lay only what the new piece brought. `country()` takes 260 ms at 12 pieces and should be laid once or in parts. High water below the highest level is not drawn at all today unless a fall ends there.
2. **`world.gd`:** `extend()` indexes everything again (15 ms, at 20 pieces 30). `skin()` looks through the lists `moor` and `lawn`; make them sets.
3. **`board.gd`:** `grow()` takes 75 to 190 ms on the main thread. (Settled: `Grown.add()` does it on its thread.) `vista` must stay 0 for grown land, because the view through the notch is tied to the rows of the first level.
4. **`game.gd`:** the castle is turned by a fixed `Hex.dir_yaw(2)`; it must be `Hex.dir_yaw(Hex.dir_to(land.castle, land.door))` for mirrored homes, its lamps too. `Valley.LOOK` and `Valley.FAR` become `w.land.look` and `w.land.far`. Which gates are open follows `w.land.spawn`; numbers of gates move up when one is closed, so waves must not keep a gate number over a growth. Enemies ask `Grow.way` for their way. `save()` keeps `g.save()` besides what was built.
5. **Drawn by `wonders.gd`:** brooks across high fords, fields, the giant oak, bridge piers, the ruin (`Piece.extra`), and a landmark for every wonder. How to call it is written at the top of that file.

### A new card

Everything is in `grow.gd`: a line in the list of cards, and its landforms in `_forms()`. The Serpent as an example:

```gdscript
# name, purpose, how common, how it looks, why you want it, its danger, numbers. road and river are u, v, u, v, ...
["The Serpent", "strong", 80, "three rock spurs from both sides, the road creeps round each of them", "The road winds three times: a long walk", "Narrow ground, high and low",
	{"does": "long", "L": 28.0, "w": 12.6, "turns": [0, -22, 22], "river": [0.24, 13.3, 0.49, 3, 0.75, 13.3], "road": [0.23, 8.5, 0.36, 0, 0.49, -8.7, 0.62, 0, 0.75, 8.5], "walls": [0.3, 0.3]}],
# in _forms(): a wall from the left, a gate, another wall from the left
"The Serpent": _bluff(-1, .23, 7.1, 4, 1.9); _gate(.49, -10.3, -7.3, 4, 2.0, TURF); _bluff(-1, .75, 7.1, 4, 1.9)
```

1. Think of the road first: what does it do that no other card does? `does` names it for the offer.
2. Draw it as points in `road`. Then set walls (`_bluff`, `_gate`, `_wall`, `_rock`, a lake, the river) so that nobody can cut the corner. Without them every enemy walks straight.
3. `out` says on which side (-1 left, 1 right) the road leaves. Take the side away from the last bend, or for a road that parts the side where it came in.
4. Look at it: `EACH=6 tools/growstat.sh draw --only="Sunken Garden"`. Measure it: `tools/growstat.sh road --only=...` and `room`. Wanted: it winds 1.3 times or more, one gap of three hexagons or less with high ground beside it, many places for the small towers, some for every big one.
5. Run the three tests of `tools/growtest.sh` and `tools/growstat.sh runs`.

Other brushes: `table, step, spur, gorge, shelf, fall, hang, bowl, fan, ledge, lake, wood, field, put`. `hang` (with `hang` in the numbers of the card) is a shelf with falling water that looks for its own place. A promise that needs a new rule goes into `gift: ["rule", "words"]`, never into `why`. The small picture of the card: `tools/choose.sh faces` and `python art/ui_land.py --faces`.

## 8b. Three Roads (24 Dec 2026)
`scripts/roads3.gd`, class `Roads3`, is `Grow` with another home and other rules of where a card fits; `Grow.begin(save)` makes the right one of the two. Everything else (run, choice, drawing) asks the same questions as before.
- **The home** has three mouths: 12 o'clock is the middle road, 4 and 8 are the side roads. **The seed puts it together** (`KINDS`, `MIDDLE`, `SIDE`, `_any_forms`): The Great Lake, The High Ridge, The Castle Rock, The Wide Meadow, The Old Forest, The Deep Gorge, The Table Rocks, The High Falls, over six courses of the middle road and three of each side road. The home with the old name `Three Roads` is the one land of before; only old saves ask for it. `--home=The Great Lake` forces a kind in the bots and tests.
- **In sight**: `_low` cuts down what stands south of a road, `_clear_gates` what stands before a gate (it lies far up in the first view, where one looks flatter).
- **A bend** (role `bend`) fits only at a side road and turns it north.
- **A join** (role `join`) goes on at the middle road and leads one side road (or both, Three Kings' Meet) into it, `NEAR` units before its end. The way of the side road is searched among seven curves; it may be 84 units long at most. Land that the roads close in is filled with rock, so that nothing lies open that nobody owns.
- **After a join** the enemies of the new gate walk only the middle road. The side roads keep their stones (`old_roads`, `stones`), their gates are `idle`. `fronts_added` is negative.
- **The offer**: the first card is Three Kings' Meet if it fits, else a join of two, else a bend. While all three gates are open and a join of two is offered, the second card is a bend: one may join now, or bend the third road first and join all at once. No forks here, no pieces that change the level.
- **The market** (`Market`, `assets/wonders/market.glb`) stands on a free hexagon where a side road comes in; it makes way for a tower like all that grows. Two of them for Three Kings' Meet, unless both roads come in at the same place.
- **The nights** (`ROADS3` in `data.gd`): what comes in the growing valley with one gate, times `share`, over all gates together. While the roads are apart it is about half and less (least of all in nights 4 to 6), for every tower there watches only one of them; then it rises to four fifths. It never comes to all of it: fewer enemies in the first half also leave less gold. Measured on seeds 31 to 46: the bot of middling skill (`fair`) loses about as much of the castle in nights 1 to 7 as in the growing valley and wins 8 of 16 runs (there 11 of 16), the good one wins all.
- **It never runs dry.** The middle gate has to end within 14 of the middle, so that both side roads can reach it. Where it stood near that edge and leaned outward no card fitted any more, by the sixth or seventh piece in about one run of six. If fewer than two cards fit, it may now go out to `STRAY`, on a card that turns back or goes straight on. All other offers and places are as before, so kept runs are too. `tools/roads3.sh dry --seeds=10` proves it.
- **Check**: `tools/roads3.sh starts --seeds=30` (every home: gates and roads in sight, room, wood, stone and crystal, no short cut, the same land from its save, how alike two homes are; `--level=valley` for the growing valley); `tools/roads3.sh runs --seeds=12 --grow=6`; `tools/runtest.sh whole3 4` plays all twelve nights with real clicks and joins roads as soon as that is offered.

## 9. Where the reviews disagreed

- **Four open ends or five?** Four. With five the northern strips get so narrow that few cards fit, and five fronts are hard to watch.
- **Pave the roads again after each piece, or fix them?** Fix them. A road that jumps to another place makes towers useless that were right yesterday.
- **Dry high valleys?** No. A high valley without water looked like another game. They are green now and have a brook. Only a short stretch of Lake beyond the Pass is dry.

## 10. Known weak points

- **Nobody has played on these roads yet**, neither a person nor the bots, through all twelve nights. What is proven is the land itself (chapter 7). The pictures in this guide still show the land of rules 3.
- **Less mountain than the first level.** Of the first level 40 of 100 hexagons are grey rock or snow, of a grown land 12 to 17; the rest of its ridges is misty land nobody owns.
- **The same land on every machine** was proven on Windows only. The waves use numbers of 32 bits; a Steam Deck should reckon them alike, but a saved run carried from one to the other has not been tried.
- **Lone hexagons at the joints.** A finished land has on average (18 lands counted) about 12 single hexagons and 14 patches of two to five hexagons away from its rim, nearly all of them where two pieces meet. Most differ by one to three levels from what is beside them; one or two per land, at worst eight, stand out as a post or a pit on all sides by two levels or more. The reason: owned hexagons at the rim are never changed, and the next piece sometimes brings another height there. A cure to try: before smoothing, let the new hexagons beside such a lone one take its level. That changes the land of every seed, so the proof and the pictures must then be made again.
- **Joints in the walls can still be found if you look for them.** Steps between neighbours are a little bigger across a joint than inside a piece (see "across joints" in the proof), on the floor as well as in the walls.
- **Roads are much longer than before.** After 20 pieces a gate lies 75 to 450 steps from the castle (middle about 240; before about 120). `RUN.longest`, `RUN.pace` and `RUN.hurry` were weighed on the short roads.
- **Roads that part wind little** (1.2 to 1.4): each of the two ways is a wide bow, not a snake.
- **Only one of the two ways is paved** where a road parts: the one `Grow.way` finds.
- **Some pieces have no place for a King's Colossus** by the road: about 8 in 100, mostly Raven Gate, The Serpent and Rock Steps.
- **A few stretches of road are hidden** behind a rock in the 52 degree view: about one hexagon of the road in a hundred, and four in a hundred of the floor. Turning the camera or fading rocks in front would help.
- **Forks are not common.** They need much free room. When a fork is due, there is often no place for one (chapter 3, rule 4).
- **Forks can close in a patch of mist.** In 38 of 110 runs some land between two arms was enclosed and belonged to nobody, at most 388 hexagons in one run. The game must draw it and nobody can ever build there.
- **All valleys run north.** That keeps the picture and the camera right, but no run goes east or west for long.
- **What some cards could promise needs rules of the game** (chapter 3, the table of seven). The run knows all seven (`Data.GIFTS`); their numbers are first guesses, nobody has weighed them one by one.
- **One rock, two roads, not always for every tower.** In 190 pieces of Fortress Rock a tower of range 2 found a place from which it reaches both roads in 189, of range 3 in all; at High Side Valley in 87 of 90 with range 2, in all with range 3.
- **Pieces are bigger than before**, 200 to 590 hexagons (before 113 to 298), because a winding road needs ground. A finished land is about 7,000 hexagons; how fast it draws on the Steam Deck has not been measured.
