# The Humans: towers with a shape and a direction (23 Dec 2026)

The owner, in his own words: "add a rotate key. i'm loving the map so far... from here we can flesh out gameplay. I want towers to have directional range too. one of the fun things about tower dominion is you have to position towers so they fit on the map AND hit enemies. if everything is a 1 hex tower with circular range, that loses fun. I also want pathing to be less linear. give segments different forks, different s curves, chokepoints, etc. Let's start with Humans. we'll have 4 tiers of tower power. Each tier will have a mix of shapes, with later tiers having increasingly complicated shapes that are difficult to place. Also make it so higher towers have more range."

What his last match showed (six nights held, valley kept in out/owner_match_23dec.run of the main folder): only six towers for six nights against eighteen work buildings, 1,176 gold and 499 stone unspent, and two Frost Crystals on one hexagon each did half of all the damage. Placing must become the puzzle, and money needs somewhere to go.

## The rules
- A tower's ground (Hex.SHAPES) and its reach TURN TOGETHER, in steps of 60 degrees: R clockwise, Shift+R back. The turn stays for the next tower. F raises land, V lowers it (R was raise before).
- All its hexagons: free and of one height. Raising and lowering land is how one makes room.
- Reach: a fan round its front (`arc` degrees), or one straight row (`arc` 0). `near` = blind closer than that. +1 hexagon per level it stands above the target, 3 at most. World.reach gives for each hexagon how much of it is owed to height: 0 = in reach anyway, 1.. = only thanks to the height (painted gold: the owner asked for this rule, so he must SEE it).
- Tiers: Militia, Guard, Crown, Legends. The castle's rank opens them (game.gd: rank, rank_cost, why_not_rank, raise_rank; Data.RANKS). It costs goods and one worker for the day, and works at once.
- Level 2 and 3 of a tower: more damage, faster, +1 range (not for those that strike by hand).
- Picture of all shapes: `out/shapes.png` (game/shapes.gd, tools/shapes.py).

| tier | id | shape | reach | what it does |
|---|---|---|---|---|
| I Militia | archer | dot 1 | all round, 3 | arrows, one enemy; one to four men, each a figure of his own (art/archer.py) |
| | pikes | pair 2 | its long side, 1 | pikes stab everyone right before the wall |
| | mangonel | triangle 3 | 60 deg, 2-5 | stones over hills, small group |
| II Guard | ballista | row 3 | a straight row, 7 | one bolt through everyone in the row |
| | frost | chevron 3 | 180 deg, 2 | slows all |
| | knight | rhombus 4 | 180 deg, 1 | the blade sweeps everyone before him |
| III Crown | trebuchet | hook 4 | 60 deg, 4-9 | huge boulders, blind to what is close |
| | spire | propeller 4 | all round, 3 | lightning leaps to four |
| | cannon | zigzag 4 | 120 deg, 3 | the bear roars fire at all in the fan |
| IV Legends | bastion | crescent 5 (its hollow stays free) | 180 deg, 5 | four great crossbows, four targets |
| | cathedral | cross 6 (a church's own ground plan) | 60 deg, 8 | sunray, hotter the longer it stays on one enemy |
| | colossus | flower 7 | 180 deg, 2 | the stone king's blow staggers everyone |

## Models (Blender, headless, art/kit.py and craft.py)
- `game/assets/towers/<id>.glb`: made at true size for its shape at turn 0. Origin = the middle of its ground (art/shapes.py: centres), on the ground, north = +Y in Blender (-Z in Godot). The game only turns it by 60-degree steps.
- Parts: `Foot` = paving over ALL its hexagons and nothing beyond their edges (each hexagon has corner radius 1; stay inside about 0.93), so that one reads the shape from the game's camera at a glance; it also hides when the ground refuses it. `Head` = what turns to the enemy (front = +Y), never animated itself; what must not turn (walls, church, colossus) stays out of it. `Muzzle` = empty where the shot leaves, under Head if there is one. `Lv2`, `Lv3` = what is added at these levels (hidden by the game).
- Animations: `idle` (loops) and `fire`; the blow lands so many seconds after `fire` begins: Tower.WIND (by tower or by kind).
- One idea per tower, seen from above and behind (the player's camera looks down at about 52 degrees from the south). Nothing modern. The weapon points along the front of the shape. No random heaps of buildings. Humans: warm cream stone, oak, royal blue cloth, gold trim, as the castle has it.
- About 6,000 to 16,000 triangles, by tier.

## Roads that part and join again
A piece of land may hold a place where the road splits round something and joins again. `Grow.Piece.splits` = a list of `{"from": cell, "to": cell, "ways": [[cells...], [cells...]]}`: the road runs through `from`, then through all cells of one of the two ways in this order (a few cells each, enough to force that branch), then through `to`; from is nearer to the enemy's gate, to nearer to the castle. The enemies share themselves out between both ways. If the player has closed one way (towers, raised land) they all take the other; both can never be closed.
