class_name Data
## Every number and word in the game.
const START := {"gold": 280, "wood": 90, "stone": 60, "mana": 30}          ## three or four small towers, or two and two works, on the first day
const RES := ["gold", "wood", "stone", "mana"]
const CASTLE_HP := 100.0
const DAWN := {"gold": 90, "wood": 35, "stone": 25}          ## with what one night brings: enough to raise the castle to its second rank, or for another tower
const WORKERS := [4, 5, 6]
const AGAIN := 0.0          ## in the long run every further tower of the same kind, from the third tier on, costs so much of its first price more gold. 0.0: no such rule
const HIRE := [80, 50]          ## gold for one more worker for a day, and how much dearer every further one is
## By the number of hexagons a tower stands on: footing = extra stone on bare rock, scale = how high its scaffold stands, ring = how far its dust and rings go, body = how far from its middle the mouse still finds the tower itself.
const WORK_DRAWN := Vector3(1.10, 1.20, 1.10)          ## farms, camps, mines and wells are drawn so much larger than they were made, as towers are (Tower.drawn)
const SIZES := {
	1: {"footing": 15, "scale": 1.0, "ring": 1.0, "body": 0.5}, 2: {"footing": 15, "scale": 1.1, "ring": 1.35, "body": 0.8},
	3: {"footing": 20, "scale": 1.45, "ring": 1.65, "body": 1.1}, 4: {"footing": 25, "scale": 1.6, "ring": 1.9, "body": 1.2},
	5: {"footing": 35, "scale": 1.8, "ring": 2.2, "body": 1.3}, 6: {"footing": 40, "scale": 2.1, "ring": 2.4, "body": 1.4},
	7: {"footing": 45, "scale": 2.4, "ring": 2.5, "body": 1.9}, 8: {"footing": 45, "scale": 2.4, "ring": 2.7, "body": 1.6}, 9: {"footing": 45, "scale": 2.4, "ring": 2.9, "body": 1.6}}
## THE HUMANS (art/HUMANS.md). tier = the rank the castle needs. shape = the ground it takes (Hex.SHAPES), which turns together with its reach.
## arc = how wide it sees, in degrees round its front: 360 = all round, 0 = one straight row of hexagons. range = how far, near = how close is too close.
## sees = a range painted by hand instead: the steps to exactly the hexagons it hits, at turn 0 (Tower.painted). Height adds nothing to it; arc is then only a word, range the furthest of them.
## kind: arrow, volley (arrows at so many at once), ball (lobbed over hills, splash = radius), pierce (through everyone in the row), melee (sweep = the share for everyone in reach who was not aimed at), bolt (leaps to chain enemies), frost (slows all in reach: slow = the share of their pace that is left, a boss feels half of it), blast (hits all in reach), beam (hotter the longer it stays on one enemy: up to so many times), quake (all in reach, and they stagger for so many seconds). What each kind needs beside the common numbers: Tower.KINDS.
## If wanted: short = its name on the card, wind = seconds from the order to the blow (else by its kind), thrust = it stabs instead of sweeping, throws = whom such a stab takes off his feet, and for how many seconds, steep = it fits on crags, anvil = its quake is a smith's blow: sparks instead of leaping stones, slow_for = so many seconds after a pulse the cold holds, lamp = what shines beside it in the evening: [colour, power, reach, height], shell = "stone" or "boulder" (else by its splash), "animal": a pig, a cow or a goat (Game.throw_beasts), for the plain shooter "spear": it flies flat and may go through (Game.throw_spear).
## No rule asks for a tower by name: a new one is a row here, its ground in Hex.SHAPES and its name in TOWER_IDS. python tools/addtower.py writes all three. A commander has five of a tier at most (Commanders.ALL, towers).
## can = the kinds of enemy it has an answer to: "air" strikes flyers (nobody else can), "armor" breaks armor (all others do only ARMOR of their damage), "sight" sees the stealthed (whom it has in reach, everybody may strike). Its upgrades teach it more (Ups).
## summon = soldiers who walk up their road and hold them (Drill): many = how many, hp = health of each, dmg and cd = the blows of one, again = seconds until the fallen are replaced, door = which of its hexagons they come out of (counted from 0).
## Of the Thane: axe = a thrown axe, spit = burning oil over all in the fan, rocket = many at once with a small splash each, vent = fire out of the ground at all in reach, lava = many lobbed bombs, flame = a stream of fire along the way to one enemy, through all on it. burn = [share of the blow each second, seconds].
const ARMOR := 0.35
static var TOWERS := {
	"archer": {"tier": 1, "can": ["air"], "name": "Archer Tower", "text": "Shoots all round.", "cost": {"gold": 60, "wood": 15}, "shape": "dot", "arc": 360, "range": 2, "dmg": 22.0, "cd": 0.8, "kind": "arrow", "crew": 0.3, "short": "Archer", "steep": true, "lamp": ["ffb868", 0.35, 2.0, 1.2]},
	"pikes": {"tier": 1, "can": ["sight"], "name": "Pike Wall", "text": "Stabs all who pass.\nThrows wolf riders.", "cost": {"gold": 75, "wood": 20}, "shape": "pair", "arc": 170, "range": 1, "dmg": 10.0, "cd": 1.7, "kind": "melee", "sweep": 1.0, "short": "Pikes", "thrust": true, "throws": {"wolf_rider": 0.9}, "wind": 0.18},
	"mangonel": {"tier": 1, "can": ["armor"], "name": "Mangonel", "text": "Lobs over hills. Small splash.", "cost": {"gold": 120, "wood": 30, "stone": 10}, "shape": "triangle", "arc": 60, "near": 2, "range": 5, "dmg": 45.0, "cd": 2.6, "kind": "ball", "splash": 1.45, "short": "Mangonel"},
	"axes": {"tier": 1, "can": ["air", "armor"], "name": "Axe Throwers", "text": "Heavy axes. Short reach.", "cost": {"gold": 65, "wood": 15}, "shape": "dot", "arc": 180, "range": 2, "dmg": 38.0, "cd": 1.2, "kind": "axe", "short": "Axes", "steep": true, "lamp": ["ff9a50", 0.4, 2.0, 1.0]},
	"kettle": {"tier": 1, "can": ["sight"], "name": "Fire Kettle", "text": "Boiling oil. Burns 3 s.", "cost": {"gold": 85, "wood": 15}, "shape": "pair", "arc": 120, "range": 2, "dmg": 7.5, "cd": 1.6, "kind": "spit", "burn": [0.35, 3.0], "short": "Kettle", "lamp": ["ff7a30", 0.6, 2.6, 0.9]},
	"spear_thrower": {"tier": 1, "name": "Spear Thrower", "text": "Squire throws spears from a platform", "cost": {"gold": 85, "wood": 15, "stone": 5}, "shape": "dot", "arc": 30, "range": 3, "dmg": 112.0, "cd": 2.4, "kind": "arrow", "short": "Spears", "wind": 0.18, "shell": "spear", "steep": true},
	"little_trebuchet": {"tier": 1, "name": "Little Trebuchet", "text": "Small trebuchet", "cost": {"gold": 110, "wood": 20, "stone": 15}, "shape": "little_trebuchet", "arc": 30, "near": 2, "range": 5, "dmg": 23.0, "cd": 2.6, "kind": "ball", "splash": 2.35, "short": "Small Treb", "shell": "animal"},
	"ballista": {"tier": 2, "can": ["armor"], "name": "Ballista", "text": "Pierces a whole row.", "cost": {"gold": 160, "wood": 40, "stone": 15}, "shape": "row", "arc": 0, "range": 7, "dmg": 27.0, "cd": 2.6, "kind": "pierce", "short": "Ballista"},
	"frost": {"tier": 2, "can": ["air", "sight"], "name": "Frost Crystal", "text": "Slows all in reach.", "cost": {"gold": 150, "mana": 45}, "shape": "chevron", "arc": 180, "range": 2, "slow": 0.67, "dmg": 4.0, "cd": 1.1, "kind": "frost", "slow_for": 1.6, "short": "Frost", "lamp": ["7fd4ff", 0.8, 3.0, 0.9]},
	"knight": {"tier": 2, "can": ["armor"], "name": "Marble Knight", "text": "Sweeps all before him.", "cost": {"gold": 190, "stone": 55}, "shape": "rhombus", "arc": 180, "range": 1, "dmg": 42.0, "cd": 1.8, "kind": "melee", "sweep": 0.70, "short": "Knight", "lamp": ["9cc8ff", 0.7, 2.6, 1.5]},
	"hammer": {"tier": 2, "can": ["armor"], "name": "Forge Hammer", "text": "One huge blow. Staggers.", "cost": {"gold": 185, "stone": 50}, "shape": "chevron", "arc": 120, "range": 1, "dmg": 68.0, "cd": 2.4, "kind": "quake", "anvil": true, "stagger": 0.35, "short": "Hammer", "lamp": ["ff8a40", 0.7, 2.6, 1.0]},
	"boiling_oil": {"tier": 2, "name": "Boiling Oil", "text": "Pours red-hot oil.", "cost": {"gold": 170, "wood": 30, "stone": 20}, "shape": "dot", "arc": 30, "range": 1, "dmg": 130.0, "cd": 4.0, "kind": "pour", "blaze": [0.243, 4.0], "short": "Hot Pot", "steep": true, "lamp": ["ff8a40", 0.5, 2.4, 1.1]},
	"drill_ring": {"tier": 2, "name": "Drill Ring", "text": "Stone military barracks drums up men", "cost": {"gold": 175, "wood": 20, "stone": 25}, "shape": "ring", "arc": 30, "range": 1, "dmg": 55.0, "cd": 1.1, "kind": "summon", "many": 4, "hp": 125.0, "again": 9.0, "door": 3, "short": "Barracks"},
	"rockets": {"tier": 2, "can": ["air"], "name": "Rocket Battery", "text": "Three rockets at a time.", "cost": {"gold": 170, "wood": 30}, "shape": "triangle", "arc": 180, "range": 4, "dmg": 34.0, "cd": 1.9, "kind": "rocket", "many": 3, "splash": 0.7, "short": "Rockets"},
	"trebuchet": {"tier": 3, "can": ["armor"], "name": "Trebuchet", "text": "Huge boulders. Blind up close.", "cost": {"gold": 330, "wood": 75, "stone": 65}, "shape": "hook", "arc": 60, "near": 4, "range": 9, "dmg": 160.0, "cd": 4.4, "kind": "ball", "splash": 2.3, "short": "Trebuchet"},
	"spire": {"tier": 3, "can": ["air", "sight"], "name": "Wizard Spire", "text": "Lightning leaps to 5.", "cost": {"gold": 300, "mana": 80}, "shape": "propeller", "arc": 360, "range": 3, "dmg": 105.0, "cd": 1.5, "kind": "bolt", "chain": 5, "short": "Spire", "lamp": ["5aa8ff", 1.0, 3.8, 1.5]},
	"cannon": {"tier": 3, "name": "Bear Cannon", "text": "A fan of fire.", "cost": {"gold": 340, "stone": 80, "wood": 30}, "shape": "zigzag", "arc": 120, "range": 3, "dmg": 48.0, "cd": 3.5, "kind": "blast", "short": "Cannon", "lamp": ["ff8a40", 0.7, 2.6, 0.9]},
	"magma": {"tier": 3, "can": ["sight"], "name": "Magma Vent", "text": "Burns all around it.", "cost": {"gold": 310, "stone": 70, "mana": 40}, "shape": "propeller", "arc": 360, "range": 2, "dmg": 29.0, "cd": 1.6, "kind": "vent", "burn": [0.4, 2.0], "short": "Magma", "lamp": ["ff5a20", 1.0, 3.8, 0.8]},
	"bastion": {"tier": 4, "can": ["air"], "name": "Crown Bastion", "text": "Four targets at once.", "cost": {"gold": 620, "stone": 170, "wood": 80}, "shape": "crescent", "arc": 180, "range": 5, "dmg": 140.0, "cd": 1.1, "kind": "volley", "many": 4, "short": "Bastion"},
	"cathedral": {"tier": 4, "can": ["air", "armor", "sight"], "name": "Cathedral of Dawn", "text": "Burns one giant down.", "cost": {"gold": 700, "stone": 150, "mana": 120}, "shape": "cross", "arc": 60, "range": 8, "dmg": 72.0, "cd": 0.25, "kind": "beam", "hotter": 5.0, "short": "Cathedral"},
	"colossus": {"tier": 4, "can": ["armor"], "name": "King's Colossus", "text": "Its quake staggers all.", "cost": {"gold": 780, "stone": 300}, "shape": "flower", "arc": 180, "range": 2, "dmg": 126.0, "cd": 3.0, "kind": "quake", "stagger": 0.6, "short": "Colossus"},
	"volcano": {"tier": 4, "can": ["armor"], "name": "Volcano Forge", "text": "Lava bombs. Three at once.", "cost": {"gold": 760, "stone": 260, "mana": 60}, "shape": "flower", "arc": 360, "near": 2, "range": 7, "dmg": 150.0, "cd": 3.4, "kind": "lava", "many": 3, "splash": 1.9, "short": "Volcano", "lamp": ["ff5a20", 1.2, 5.0, 2.2]},
	"dragon": {"tier": 4, "can": ["air", "sight"], "name": "Iron Dragon", "text": "A row of dragon fire.", "cost": {"gold": 700, "stone": 160, "wood": 60, "mana": 60}, "shape": "crescent", "arc": 60, "range": 6, "dmg": 74.0, "cd": 0.5, "kind": "flame", "burn": [0.2, 2.0], "short": "Dragon", "lamp": ["ff7a30", 0.9, 4.0, 1.6]}}
static var TOWER_IDS := ["archer", "pikes", "mangonel", "axes", "kettle", "spear_thrower", "little_trebuchet", "ballista", "frost", "knight", "hammer", "boiling_oil", "drill_ring", "rockets", "trebuchet", "spire", "cannon", "magma", "bastion", "cathedral", "colossus", "volcano", "dragon"]
## Towers with a file of their own (Rows) join the tables: those above first, then these, tier by tier.
static func _static_init() -> void:
	for id: String in Rows.all(): TOWERS[id] = Rows.all()[id].row; if not TOWERS[id].has("seat"): TOWER_IDS.append(id)          # (the house of an ally is no tower one buys: Alliance)
	var was := TOWER_IDS.duplicate(); TOWER_IDS.sort_custom(func(a, b): return TOWERS[a].tier < TOWERS[b].tier or TOWERS[a].tier == TOWERS[b].tier and was.find(a) < was.find(b))
const TIERS := ["", "Militia", "Guard", "Crown", "Legends"]
## What it costs to raise the castle to that rank (a worker for the day as well): it opens the towers of that tier at once. In the first valley, which has only three days, so much of it.
const RANKS := [{}, {}, {"gold": 100, "wood": 30, "stone": 40}, {"gold": 280, "wood": 60, "stone": 110, "mana": 30}, {"gold": 480, "wood": 90, "stone": 200, "mana": 50}]
const RANKS_FIRST := 0.5
## gives: each dawn; the camp for every forest, the mine for every rock face beside it; wheat: gold more for every golden hexagon beside the farm (Goods). A work should pay for itself in two or three days, not in one: then it is a choice against a tower.
const WORKS := {
	"farm": {"name": "Farm", "text": "+30 gold a dawn\n+5 for each wheat beside it\n+1 worker a day", "gives": {"gold": 30}, "cost": {"gold": 40, "wood": 10}, "wheat": 5, "need": "Valley floor or wheat"},
	"lumber_camp": {"name": "Lumber Camp", "text": "Per forest, each dawn:\n+12 wood", "gives": {"wood": 12}, "cost": {"gold": 30}, "need": "Beside a forest only", "short": "Lumber"},
	"mine": {"name": "Mine", "text": "Per rock face, each dawn:\n+10 stone, +4 gold", "gives": {"stone": 10, "gold": 4}, "cost": {"gold": 40, "wood": 15}, "need": "Beside a rock face only"},
	"mana_well": {"name": "Mana Well", "text": "+30 mana a dawn", "gives": {"mana": 30}, "cost": {"gold": 40, "stone": 10}, "need": "Crystal spring only"}}
const WORK_IDS := ["farm", "lumber_camp", "mine", "mana_well"]
const TOOLS := {
	"raise": {"name": "Raise Land", "text": "+1 height: more reach\nNot roads or water", "cost": {}, "short": "Raise"},
	"lower": {"name": "Lower Land", "text": "-1 height: level ground\nNot roads or water", "cost": {}, "short": "Lower"}}
## What a tower is worth at level 1 to 4 (level 4 only in a run, see RUN.levels); each step is also a choice of two (Ups): damage and seconds between two blows times this, range plus this. cost = gold for that step, as a share of the tower's own price.
const LEVELS := [{}, {"dmg": 1.0, "range": 0, "cd": 1.0}, {"dmg": 1.35, "range": 0, "cd": 0.94, "cost": 0.6}, {"dmg": 1.9, "range": 1, "cd": 0.88, "cost": 0.9}, {"dmg": 2.8, "range": 1, "cd": 0.78, "cost": 1.4},
	{"dmg": 3.6, "range": 1, "cd": 0.78, "cost": 2.4}, {"dmg": 4.6, "range": 1, "cd": 0.78, "cost": 3.4}, {"dmg": 5.9, "range": 1, "cd": 0.78, "cost": 4.6}, {"dmg": 7.5, "range": 1, "cd": 0.78, "cost": 6.2}]          ## 5 to 8: only in the long run, one more in each chapter (Long.RULES, levels_from). They bring no pick, only force
## hit = what he takes from the castle, blow = from a soldier who stands in his way (Drill).
const FOES := {
	"goblin": {"name": "Goblin", "hp": 30.0, "speed": 1.45, "gold": 3, "hit": 2.0, "blow": 10.0, "climb": 2, "tactic": "wanders", "size": 0.65, "color": Color("a8dc4a"), "text": "Climbs low cliffs.", "weak": "Mangonel, Cannon"},
	"orc": {"name": "Orc", "hp": 90.0, "speed": 0.95, "gold": 6, "hit": 4.0, "blow": 18.0, "climb": 1, "tactic": "wanders", "size": 0.95, "color": Color("ff7a52"), "text": "Keeps to the road."},
	"wolf_rider": {"name": "Wolf Rider", "hp": 70.0, "speed": 2.3, "gold": 7, "hit": 4.0, "blow": 20.0, "climb": 1, "tactic": "shortest", "size": 1.15, "color": Color("ff7a52"), "text": "Very fast. Pikes throw him.", "weak": "Pikes, Frost"},
	"troll": {"name": "Troll", "hp": 520.0, "speed": 0.7, "gold": 30, "hit": 15.0, "blow": 60.0, "climb": 1, "tactic": "wanders", "size": 1.75, "traits": ["big"], "color": Color("ff7a52"), "text": "Very tough.", "weak": "Cathedral"},
	"lich": {"name": "Lich", "hp": 1100.0, "speed": 0.72, "gold": 100, "hit": 25.0, "blow": 70.0, "climb": 1, "float": true, "tactic": "shortest", "size": 1.9, "traits": ["big"], "color": Color("5cffb0"), "text": "Crosses deep water."},
	"harpy": {"name": "Harpy", "hp": 60.0, "speed": 1.5, "gold": 6, "hit": 3.0, "climb": 99, "fly": 1.7, "size": 0.9, "color": Color("d9a0ff"), "traits": ["air"], "text": "Flies straight."},
	"wyvern": {"name": "Wyvern", "hp": 620.0, "speed": 1.0, "gold": 40, "hit": 14.0, "climb": 99, "fly": 2.3, "size": 1.7, "color": Color("d9a0ff"), "traits": ["air", "big"], "text": "Flies straight. Tough."},
	"sneak": {"name": "Goblin Sneak", "hp": 65.0, "speed": 1.35, "gold": 7, "hit": 3.0, "blow": 14.0, "climb": 2, "tactic": "careful", "size": 0.65, "color": Color("9aa4c8"), "traits": ["stealth"], "text": "Climbs low cliffs."},
	"shade": {"name": "Shade", "hp": 210.0, "speed": 1.7, "gold": 16, "hit": 7.0, "blow": 26.0, "climb": 1, "float": true, "tactic": "shortest", "size": 1.05, "color": Color("9aa4c8"), "traits": ["stealth"], "text": "Fast. Crosses deep water."},
	"ironclad": {"name": "Ironclad Orc", "hp": 140.0, "speed": 0.8, "gold": 11, "hit": 6.0, "blow": 24.0, "climb": 1, "tactic": "longest", "size": 1.05, "color": Color("c9d2de"), "traits": ["armor"], "text": "Keeps to the road."},
	"juggernaut": {"name": "Juggernaut", "hp": 900.0, "speed": 0.55, "gold": 55, "hit": 20.0, "blow": 75.0, "climb": 1, "tactic": "shortest", "size": 1.8, "color": Color("c9d2de"), "traits": ["armor", "big"], "text": "Very tough. Slow."},
	"shaman": {"name": "Orc Shaman", "hp": 170.0, "speed": 0.9, "gold": 18, "hit": 4.0, "blow": 12.0, "climb": 1, "tactic": "careful", "size": 1.0, "color": Color("7dffb0"), "traits": [], "heals": {"share": 0.06, "every": 3.0, "near": 2}, "text": "Heals those around him."},
	"necromancer": {"name": "Necromancer", "hp": 380.0, "speed": 0.7, "gold": 45, "hit": 10.0, "blow": 25.0, "climb": 1, "tactic": "careful", "size": 1.2, "color": Color("7dffb0"), "traits": [], "raises": {"what": "skeleton", "near": 3, "most": 12, "every": 2.5}, "text": "Raises the fallen."},
	"champion": {"name": "Ogre Champion", "hp": 1400.0, "speed": 0.5, "gold": 90, "hit": 20.0, "blow": 80.0, "climb": 1, "tactic": "proud", "size": 2.2, "traits": ["big"], "color": Color("ff9a52"), "text": "Huge and proud."},
	"newtling": {"name": "Newtling", "hp": 62.0, "speed": 1.7, "ashore": 0.75, "gold": 6, "hit": 3.0, "blow": 14.0, "climb": 97, "tactic": "wanders", "size": 0.8, "draft": 0.42, "color": Color("58d6ff"), "traits": ["water"], "text": "Swims fast, walks slowly."},
	"orc_raft": {"name": "Orc Raft", "hp": 180.0, "speed": 0.95, "gold": 30, "hit": 14.0, "blow": 40.0, "climb": 97, "tactic": "wanders", "size": 1.9, "draft": 0.0, "crew": "orc", "color": Color("58d6ff"), "traits": ["water"], "text": "Seven orcs. Sink it before it lands."},
	"river_troll": {"name": "River Troll", "hp": 480.0, "speed": 0.8, "gold": 32, "hit": 14.0, "blow": 55.0, "climb": 97, "tactic": "shortest", "size": 1.7, "draft": 0.3, "dives": true, "color": Color("58d6ff"), "traits": ["water", "big"], "text": "Dives. Stands up at fords."},
	"skeleton": {"name": "Skeleton", "hp": 45.0, "speed": 1.0, "gold": 0, "hit": 1.0, "blow": 9.0, "climb": 1, "size": 0.85, "color": Color("7dffb0"), "traits": [], "text": "Raised by a necromancer."},
	"brood_sac": {"name": "Brood Sac", "hp": 150.0, "speed": 0.001, "gold": 0, "hit": 1.0, "blow": 1.0, "climb": 1, "size": 1.05, "color": Color("d9ccff"), "traits": [], "text": "Break it before it hatches."},
	"spiderling": {"name": "Spiderling", "hp": 28.0, "speed": 1.5, "gold": 0, "hit": 1.0, "blow": 8.0, "climb": 1, "size": 0.55, "color": Color("d9ccff"), "traits": [], "text": "The Night Mother's brood."}}
## traits: "air" flies straight over the land and only towers that can "air" strike it. "armor": see ARMOR. "stealth": nobody aims at it unless a tower that can "sight" has it in reach. "big": trolls and all their size. fly = how high above the ground (with climb 99, Flight.FLY). "water" (with climb 97, Swim.SWIM): comes by the river, see swim.gd; ashore = the share of his pace he has on land, draft = how deep he lies in the water, crew = who gets off where it lands, dives = nobody sees him in the deep.
const TRAITS := {"air": {"name": "Flying", "text": "Only some towers reach it", "color": Color("d9a0ff")}, "armor": {"name": "Armored", "text": "Takes 35% unless broken", "color": Color("c9d2de")}, "stealth": {"name": "Stealthed", "text": "Hidden until seen", "color": Color("9aa4c8")}, "water": {"name": "Swims", "text": "Walls, blows and traps miss it", "color": Color("58d6ff")}}
## tactic = which way it takes where a road parts (Run.sides): chosen at the horn from the towers as they stand, never changed in the night. Without a fork, and for flyers, it means nothing. The kings go the shortest way.
## say = its few words under the name, color = its roads on the land while one points at it.
const TACTICS := {
	"wanders": {"say": "Wanders: any road", "color": Color("fff0c4")},          ## each one picks at every fork by himself, by the seed of the run
	"shortest": {"say": "Takes the shortest road", "color": Color("ff4a2e")},
	"longest": {"say": "Takes the longest road", "color": Color("58d0ff")},
	"careful": {"say": "Avoids tower fire", "color": Color("c86bff")},          ## the way on which the towers would do the least to him,
	"proud": {"say": "Seeks the most tower fire", "color": Color("ffd21f")}}          ## and the most
## The proud one, late and alone: from this night on so many a night (Data.RUN.first says when at the earliest), never beside a king.
const CHAMPIONS := {8: 1, 11: 2}
## Groups: [start second, foe, how many, seconds between them, gate]. The high road (gate 1) is half as long again: who is slow starts first.
const WAVES := [
	[[0.0, "goblin", 8, 1.0, 0], [10.0, "orc", 5, 1.7, 0], [23.0, "goblin", 8, 0.7, 0], [32.0, "orc", 3, 1.2, 0]],
	[[0.0, "goblin", 12, 0.7, 0], [6.0, "orc", 8, 1.4, 0], [20.0, "wolf_rider", 6, 0.9, 0], [27.0, "troll", 1, 1.0, 0], [31.0, "goblin", 10, 0.6, 0], [34.0, "orc", 5, 1.1, 0]],
	[[0.0, "troll", 1, 1.0, 1], [0.0, "orc", 6, 1.3, 0], [4.0, "orc", 5, 1.1, 1], [6.0, "goblin", 11, 0.6, 1], [16.0, "troll", 1, 1.0, 0], [18.0, "wolf_rider", 5, 0.8, 1], [22.0, "orc", 2, 1.3, 1], [26.0, "lich", 1, 1.0, 0], [36.0, "goblin", 6, 0.9, 0], [13.0, "ironclad", 2, 2.4, 0], [15.0, "sneak", 3, 0.9, 1]]]
const TOUGH := [1.0, 1.1, 1.1]          ## enemy health, night by night

# ------------------------------------------------------------------ a run: the valley that grows (run.gd)
## Everything one may want to turn. Lists have one number for each night; after the last one, in a run without end, budget and tough go on by "endless".
const RUN := {
	"allies": [6],          # after so many nights somebody offers an alliance (Alliance); with a second number a second one comes
	"nights": 12,
	"grow_every": 2,          ## new land in the morning after every so many nights
	"start": {"gold": 230, "wood": 60, "stone": 60, "mana": 30},
	"dawn": {"gold": 80, "wood": 15, "stone": 15}, "dawn_more": {"gold": 8},          ## each dawn, and so much more for every night that was held
	"workers": [4, 4, 5, 5, 5, 6, 6, 6, 7, 7, 7, 8],
	"hit": {"goblin": 1, "wolf_rider": 2, "orc": 2, "troll": 7, "lich": 12, "harpy": 2, "wyvern": 8, "sneak": 2, "shade": 4, "ironclad": 3, "juggernaut": 10, "shaman": 2, "necromancer": 5, "champion": 12, "skeleton": 1, "brood_sac": 1, "spiderling": 1, "newtling": 2, "orc_raft": 14, "river_troll": 7},          ## whoever reaches the gate strikes once, takes so much of the castle's 100, and is gone (the two kings: BOSSES)
	"mend": 4,                ## of the castle, each dawn
	"idle": {"stone": 3},     ## what each worker who is still free at the horn has broken by dawn
	"trader": {"gold": 100, "more": 20, "gives": {"wood": 30, "stone": 30, "mana": 25}},          ## what a deal costs, how much more every further one of the same day, and what one gets
	"levels": 4,              ## how far a tower can be made better,
	"goods": [0.0, 0.0, 0.5, 1.0, 1.5],          ## and how much of its own wood, stone or mana the step to that level costs again
	"bow": 0.6,               ## the castle's own arrows hit harder by this share every night: one straggler must not end a run
	"mortar": [0, 0, 5, 10, 20],  ## stone on top for every hexagon the tower stands on
	"dearer": {"farm": 30, "lumber_camp": 15, "mine": 25, "mana_well": 15},          ## gold more for every one that already stands
	"budget": [1300, 2500, 4300, 11000, 20500, 21500, 34500, 54500, 65500, 75500, 90000, 79500],          ## the health of all enemies of a night together (one gate)
	"late": 0.15,             ## from the fourth night on more enemies than that, not tougher ones: a little more every night, on the twelfth and after it so much more
	"tough": [1.0, 1.15, 1.35, 1.6, 1.9, 2.2, 2.6, 3.0, 3.5, 4.0, 4.6, 5.2],          ## how much more each of them has: so the crowd does not grow without end
	"endless": 1.16,
	"front": 0.3,             ## each further gate brings so much more
	"first": {"goblin": 1, "orc": 1, "wolf_rider": 3, "harpy": 4, "troll": 5, "ironclad": 5, "sneak": 7, "shaman": 7, "wyvern": 8, "lich": 9, "shade": 9, "necromancer": 10, "juggernaut": 10, "champion": 8, "skeleton": 99, "brood_sac": 99, "spiderling": 99, "newtling": 4, "orc_raft": 7, "river_troll": 9},          ## the first night of each kind
	"dear": {"harpy": 2.0, "wyvern": 1.8, "sneak": 1.7, "shade": 1.6, "ironclad": 1.7, "juggernaut": 1.7, "shaman": 2.6, "necromancer": 3.2, "champion": 1.6, "wolf_rider": 1.2, "newtling": 1.5, "orc_raft": 3.03, "river_troll": 1.6},          ## one of these asks for so many times his health of the budget: he is harder to fell than he looks
	"news": 2,                ## and never more new kinds than this in one night
	"shy": 0.6,               ## the first night of a new kind brings only so much of its share
	"most": 95,               ## enemies in one night (a mood may say otherwise: "crowd"); if the budget asks for more, each of them is tougher instead. More gates bring more
	"all": 150,               ## but never more than this
	"fade": {"goblin": 0.08},          ## from the fifth night on so much less of the budget goes to them each night: the crowds turn into orcs and trolls
	"hires": true,            ## more than one hand may be hired a day, each dearer than the one before
	"window": [28.0, 60.0],   ## seconds between the first and the last at the castle, first and last night
	"longest": 140.0,         ## seconds a night should last at most: if the roads are too long for that, the slow ones step out,
	"pace": 2.4,              ## but never more than this many times as fast,
	"top": 1.9,               ## nor faster than this near a tower, in units a second (a wolf rider's own pace is 2.3); and then the waves come closer together, 
	"tight": 0.5,             ## down to this share of their pauses
	"unseen": 15.0,           ## seconds they may spend where no tower and no bowman sees them: if that takes longer they run there,
	"dash": 6.0,              ## at most so fast, in units a second
	"twists": 7,              ## from this night on every night has one thing of its own to answer (TWISTS), except those of the bosses
	"clear": 2}               ## so many hexagons round their gate stay free
## What makes one night unlike the next. share = of the budget, knock = in how many waves, rest = how long the pauses between them are (1 = even), gap = how close they walk, all = every gate at once, crowd = about how many come late in a run. The seed picks which two of the first four open the run.
const MOODS := {
	"horde": {"say": "Goblin horde", "from": 1, "share": {"goblin": 0.75, "orc": 0.25, "sneak": 0.08, "shaman": 0.05}, "knock": 3, "gap": 0.8, "crowd": 120},
	"column": {"say": "Orc column", "from": 1, "share": {"orc": 0.8, "goblin": 0.2, "ironclad": 0.12, "shaman": 0.07}, "knock": 2, "gap": 0.75, "crowd": 65},
	"waves": {"say": "Three waves", "from": 1, "crowd": 90, "share": {"goblin": 0.4, "orc": 0.45, "wolf_rider": 0.15, "harpy": 0.10}, "knock": 3, "gap": 0.7, "rest": 1.35},
	"trickle": {"say": "No pauses", "from": 1, "crowd": 110, "share": {"goblin": 0.35, "orc": 0.5, "wolf_rider": 0.15, "ironclad": 0.10, "sneak": 0.07}, "knock": 5, "gap": 1.3},
	"hunt": {"say": "Wolf riders first", "from": 3, "crowd": 80, "share": {"wolf_rider": 0.6, "goblin": 0.4, "shade": 0.12}, "knock": 4, "gap": 0.9},
	"trolls": {"say": "Trolls", "from": 5, "crowd": 50, "share": {"troll": 0.5, "orc": 0.3, "goblin": 0.2, "shaman": 0.07, "juggernaut": 0.12}, "knock": 2, "gap": 1.0},
	"storm": {"say": "All gates at once", "from": 5, "crowd": 100, "fronts": 2, "share": {"goblin": 0.35, "orc": 0.35, "wolf_rider": 0.3, "harpy": 0.10}, "knock": 2, "gap": 0.7, "all": true},
	"dead": {"say": "Liches", "from": 9, "crowd": 60, "share": {"lich": 0.45, "goblin": 0.3, "orc": 0.25, "shade": 0.10}, "knock": 3, "gap": 1.0},
	"harpies": {"say": "Harpies", "from": 4, "crowd": 85, "share": {"harpy": 0.40, "orc": 0.35, "goblin": 0.25, "wyvern": 0.10}, "knock": 3, "gap": 0.9},
	"ironclads": {"say": "Ironclads", "from": 5, "crowd": 60, "share": {"ironclad": 0.5, "orc": 0.25, "goblin": 0.25, "juggernaut": 0.12}, "knock": 3, "gap": 0.85},
	"thieves": {"say": "Thieves in the dark", "from": 7, "crowd": 85, "share": {"sneak": 0.4, "goblin": 0.25, "orc": 0.35, "shade": 0.12}, "knock": 4, "gap": 0.8},
	"wyverns": {"say": "Wyverns", "from": 8, "crowd": 65, "share": {"wyvern": 0.35, "harpy": 0.2, "orc": 0.45}, "knock": 3, "gap": 1.0},
	"graves": {"say": "The dead rise", "from": 10, "crowd": 80, "share": {"necromancer": 0.16, "orc": 0.45, "goblin": 0.25, "shade": 0.14}, "knock": 3, "gap": 0.9}}
## One thing more to answer, named by day, from night RUN.twists on. The seed deals them out, none twice before all were there. need, never = an enemy that must or must not be in the mood of that night; cost = so much of the budget is left for the enemies themselves.
const TWISTS := {
	"pack": {"say": "Wolf pack up front", "never": "wolf_rider", "share": 0.2},          ## so much of the budget is the pack
	"shields": {"say": "Orc shields: block 3 hits", "need": "orc", "hits": 3, "cost": 0.92},
	"rise": {"say": "Orcs rise once, 1/3 health", "need": "orc", "health": 0.33, "cost": 0.92},
	"haste": {"say": "All 25% faster", "never": "wolf_rider", "pace": 1.25, "cost": 0.92},
	"fog": {"say": "Fog: -1 reach", "range": 1, "cost": 0.9},
	"purse": {"say": "Last troll: 300 gold", "gold": 300, "name": "The Troll with the Purse"}}
## The nights of the bosses: [enemy, how many, how much health and size more]; hit = what his one blow takes from the castle, hoard = what is ours if he falls on the way, one = one of these comes as well, the seed says which (six faces are what the panel holds). The rest of the budget comes with them.
const BOSSES := {
	6: {"say": "The Troll King", "boss": ["troll", 1, 2.0], "hit": 25, "name": "The Troll King", "hoard": {"stone": 120, "mana": 60}, "share": {"troll": 0.25, "orc": 0.45, "goblin": 0.3, "ironclad": 0.08, "harpy": 0.07}, "knock": 3, "gap": 0.8, "all": true},
	12: {"say": "The Lich King. Last night.", "boss": ["lich", 1, 1.1], "hit": 40, "name": "The Lich King", "hoard": {"stone": 200, "mana": 100}, "share": {"lich": 0.2, "troll": 0.2, "orc": 0.3, "wolf_rider": 0.15}, "one": {"necromancer": 0.15, "wyvern": 0.15, "juggernaut": 0.15}, "knock": 4, "gap": 0.75, "all": true}}
## THREE ROADS (roads3.gd): the enemy comes from three sides at once. share: how much of what comes in the growing valley comes here, all gates together, night by night. grow_on 1: new land after nights 1, 3, 5 ...
const ROADS3 := {"grow_on": 1, "share": [0.6, 0.5, 0.42, 0.35, 0.36, 0.4, 0.46, 0.51, 0.58, 0.66, 0.76, 0.82], "more": {"gold": 120, "wood": 40, "stone": 20}, "workers": [5, 5, 6, 6, 6, 6, 7, 7, 7, 7, 7, 8]}          ## more: on top of what a run begins with; with one hand more in the first days it is enough for one tower a side and two works
## What the cards promise beyond the ground (the names are Grow.gifts). near = how many hexagons away it still works.
const GIFTS := {
	"wade": {"pace": 0.6},                                  ## whoever wades walks so much slower
	"kings": {"pace": 0.65, "near": 5},                     ## the same between the stone kings
	"mana": {"mana": 20},                                   ## from falling water, each dawn
	"frost": {"dmg": 2.0, "range": 1, "near": 7},           ## frost towers near the glacier
	"oak": {"cd": 0.75, "near": 6},                         ## all towers near the oak
	"loot": {"gold": 2},                                    ## what the enemies of the second road leave behind
	"market": {"gold": [30, 90]},                           ## each dawn where two roads were joined, where three were (Three Roads)
	"boulders": {}}                                         ## loose rock counts as rock for a mine
const LAND := ["Valley floor", "Low hill", "High hill", "Terrace"]          ## by level; above that it is rock (land_name)
const PLACES := {"castle": "Your castle", "portal": "Their gate", "forest": "Woods", "crystal": "Crystal spring", "rocks": "Boulders", "king": "Stone king", "marshal": "The Marshal's hill", "tarn": "Mountain lake", "bridge": "Stone bridge", "ice": "Glacier", "oak": "The Golden Oak", "pier": "Giants' bridge", "ruin": "Fallen fortress", "cutstone": "Cut stone", "ore": "Ore rock"}

static func land_name(l: int) -> String: return "Deep water" if l < -1 else "Shallows" if l < 0 else LAND[l] if l < LAND.size() else {3: "Brown rock", 5: "Snow ridge"}.get(World.look(l), "Crag")
static func size(id: String) -> int: return Hex.SHAPES[shape(id)].cells.size()
static func shape(id: String) -> String: return TOWERS[id].shape if TOWERS.has(id) else "dot"
## What stands on its card.
static func traits(kind: String) -> Array: return FOES[kind].get("traits", [])
## "Harpies", "Wolf Riders".
static func many(kind: String) -> String: return {"lich": "Liches", "harpy": "Harpies"}.get(kind, FOES[kind].name + "s")
static func short(id: String) -> String: var d: Dictionary = TOWERS.get(id, WORKS.get(id, TOOLS.get(id, {}))); return d.get("short", d.get("name", id))
## What a king leaves behind, {} if he has nothing; and the same for his tip.
static func hoard(king: String) -> Dictionary:
	if Long.king(king) and Foe.long: return Long.king(king).hoard
	for b: Dictionary in BOSSES.values(): if b.name == king: return b.get("hoard", {})
	return {}
static func hoard_says(king: String) -> String: var h := hoard(king); return "Hoard: " + ", ".join(h.keys().map(func(k): return "%d %s" % [h[k], k])) if h else ""
static func tier(id: String) -> int: return TOWERS[id].tier if TOWERS.has(id) else 1
static func count(day: int) -> Dictionary:
	var n := {}
	for g in WAVES[day]: n[g[1]] = n.get(g[1], 0) + g[2]
	return n

## The decrees of a run: on these mornings the seed lays three of them before the player, he picks one, and it holds until the run ends. None comes twice in a run (Run.dealt).
## who = the towers or works it speaks of; high = it holds for every tower that stands on this height or above instead. What it does: bite: so much more of the enemy's health with every blow (Blows.bite); dmg, wait (the pause between two blows): so many times as much; range, splash: so much more; colder: so much less of their pace the frost leaves them. gains = each dawn, for every work in who if there is one; up_stone = so much of the stone for making a tower better; whose = only these commanders have any use for it.
## from, until = the days it may lie there: what pays by the dawn is worth nothing at the end, and a tower of the later tiers is no help at the beginning.
const DECREE_DAYS := [2, 6, 10]          ## never a morning with new land
## Three others for gold, once a morning, at the land or at the decrees (Reroll): what the first one costs and how much more each further one of the run.
const WAGER := {
	"from": 3,                ## the first night there may be one (or the one after it), then every second or third (Wager.turn)
	"most": 26,               ## never more enemies on top than this,
	"part": [0.07, 0.27],     ## and what they are of the whole night lies between these: else another wager is offered
	"let": 0.1,               ## so many of all of that kind may come through, rounded down: of nine trolls none
	"goods": {"gold": [40, 12], "wood": [30, 5], "stone": [25, 6], "mana": [20, 5]}}          ## what "1" of them means: so much, and so much more for every night
## foe, share = so much of tonight's enemies comes on top; gain = what tomorrow brings: "worker" hands for the day, goods by the table above, "towers" and "skills" cost only so much of their price for the day
const WAGERS := {
	"column": {"foe": "orc", "share": 0.15, "gain": {"worker": 1}},
	"mob": {"foe": "goblin", "share": 0.12, "gain": {"wood": 1.0}},
	"pack": {"foe": "wolf_rider", "share": 0.15, "gain": {"stone": 1.0}},
	"flock": {"foe": "harpy", "share": 0.13, "gain": {"mana": 1.0}},
	"trolls": {"foe": "troll", "share": 0.17, "gain": {"worker": 1}},
	"iron": {"foe": "ironclad", "share": 0.15, "gain": {"stone": 1.2}},
	"thieves": {"foe": "sneak", "share": 0.13, "gain": {"skills": 0.6}},
	"wings": {"foe": "wyvern", "share": 0.17, "gain": {"gold": 1.0}},
	"shades": {"foe": "shade", "share": 0.15, "gain": {"skills": 0.6}},
	"engine": {"foe": "juggernaut", "share": 0.2, "gain": {"worker": 2}},
	"host": {"foe": "orc", "share": 0.2, "gain": {"towers": 0.8}},
	"riders": {"foe": "wolf_rider", "share": 0.18, "gain": {"gold": 1.0}}}
const REROLL := {"gold": 40, "more": 30}
const DECREES := {
	"fletchers": {"name": "Fletchers", "text": "Archer Tower: +1 reach, 20% faster", "icon": "chip_archer", "who": ["archer"], "range": 1, "wait": 0.8},
	"shield": {"name": "Shield Wall", "text": "Pike Wall, Marble Knight: +40% damage", "icon": "chip_pikes", "who": ["pikes", "knight"], "dmg": 1.4},
	"siege": {"name": "Siege Masters", "text": "Mangonel, Trebuchets: wider splash, 15% faster", "icon": "chip_mangonel", "who": ["mangonel", "little_trebuchet", "trebuchet"], "splash": 0.5, "wait": 0.85},
	"bolts": {"name": "Long Bolts", "text": "Ballista: +2 reach, +25% damage", "icon": "chip_ballista", "who": ["ballista"], "range": 2, "dmg": 1.25},
	"high": {"name": "High Ground", "text": "Towers at height 3+: +20% damage", "icon": "chip_raise", "high": 3, "dmg": 1.2},
	"quarry": {"name": "Quarrymen", "text": "Each Mine: +5 stone a dawn", "icon": "chip_mine", "who": ["mine"], "gains": {"stone": 5}, "until": 6},
	"tithe": {"name": "Tithe", "text": "+40 gold a dawn", "icon": "mini_gold", "gains": {"gold": 40}, "until": 6},
	"masons": {"name": "Masons", "text": "Upgrades: half the stone", "icon": "mini_stone", "up_stone": 0.5},
	"winter": {"name": "Deep Winter", "text": "Frost Crystal: slows 12% more", "icon": "chip_frost", "who": ["frost"], "colder": 0.12},
	"storm": {"name": "Storm Callers", "text": "Wizard Spire: +25% damage, 15% faster", "icon": "chip_spire", "who": ["spire"], "dmg": 1.25, "wait": 0.85, "from": 6},
	"bears": {"name": "Bear Crews", "text": "Bear Cannon: 20% faster", "icon": "chip_cannon", "who": ["cannon"], "wait": 0.8, "from": 6},
	"crown": {"name": "Crown Works", "text": "Bastion, Cathedral, Colossus: +30% damage", "icon": "chip_bastion", "who": ["bastion", "cathedral", "colossus"], "dmg": 1.3, "from": 6},
	# of the Thane alone (Run.suits: nobody is offered what he cannot build). A commander needs nine that never run out, or in the end cards come back that he has passed over
	"arms": {"name": "Strong Arms", "text": "Axe Throwers: +1 reach, 20% faster", "icon": "chip_axes", "who": ["axes"], "range": 1, "wait": 0.8},
	"coals": {"name": "White Coals", "text": "Fire Kettle, Magma Vent: +30% damage", "icon": "chip_kettle", "who": ["kettle", "magma"], "dmg": 1.3},
	"smiths": {"name": "Master Smiths", "text": "Forge Hammer: +40% damage", "icon": "chip_hammer", "who": ["hammer"], "dmg": 1.4},
	"powder": {"name": "Black Powder", "text": "Rocket Battery: wider splash, 15% faster", "icon": "chip_rockets", "who": ["rockets"], "splash": 0.4, "wait": 0.85},
	"deepfire": {"name": "Deep Fire", "text": "Volcano Forge, Iron Dragon: +30% damage", "icon": "chip_volcano", "who": ["volcano", "dragon"], "dmg": 1.3, "from": 6},
	# of the Toll Keeper alone. own = so much more of a number of the deed itself (Deed.num), only of those who have one of that name; times = so many times as much
	"nails": {"name": "Long Nails", "text": "Coffin Nailer: +1 reach, 20% faster", "icon": "chip_coffin_nailer", "who": ["coffin_nailer"], "range": 1, "wait": 0.8},
	"plumage": {"name": "Thick Plumage", "text": "Quill Fan: +20% damage, balds half as fast", "icon": "chip_quill_fan", "who": ["quill_fan"], "dmg": 1.2, "times": {"sheds": 0.5}},
	"diggers": {"name": "Gravediggers", "text": "Burial Cart, Offering Bowl: +30% silver", "icon": "chip_burial_cart", "who": ["burial_cart", "offering_bowl"], "own": {"per": -1, "most": 3, "silver": 3}},
	"brood": {"name": "Big Brood", "text": "Roost Tree: +1 raven, +10% damage", "icon": "chip_roost_tree", "who": ["roost_tree"], "many": 1, "dmg": 1.1},
	"clerks": {"name": "Keen Clerks", "text": "Ledger House: +1 reach, debtors take +15%", "icon": "chip_ledger_house", "who": ["ledger_house"], "range": 1, "own": {"more": 0.15}},
	"memory": {"name": "Long Memory", "text": "Grudge Urn: full a third sooner", "icon": "chip_grudge_urn", "who": ["grudge_urn"], "own": {"full": -4}},
	"wages": {"name": "Full Wages", "text": "Hiring Hall: duelists +30% damage, health", "icon": "chip_hiring_hall", "who": ["hiring_hall"], "dmg": 1.3, "hp": 1.3, "from": 6},
	"wings": {"name": "Stone Wings", "text": "Gargoyle Ledge, Black Bells: cost 1 health less", "icon": "chip_gargoyle_ledge", "who": ["gargoyle_ledge", "nine_black_bells"], "own": {"fare": -1}, "from": 6},
	"irons": {"name": "Cold Iron", "text": "Black Ferry, Mausoleum: +1 reach, 15% faster", "icon": "chip_locked_mausoleum", "who": ["black_ferry", "locked_mausoleum"], "range": 1, "wait": 0.85, "from": 6},
	"shroud": {"name": "Measured Shrouds", "text": "Coffin Nailer, Old Raven: +2% of health a hit", "icon": "chip_coffin_nailer", "who": ["coffin_nailer", "old_raven"], "bite": 0.02},
	"dues": {"name": "Grave Tax", "text": "+5 silver a dawn", "icon": "mini_silver", "gains": {"silver": 5}, "until": 6, "whose": ["tollkeeper"]},
	# of the Marshal, in the place of his frost and his spire
	"recruits": {"name": "Good Recruits", "text": "Drill Yard: soldiers +30% damage, health", "icon": "chip_drill_ring", "who": ["drill_ring"], "dmg": 1.3, "hp": 1.3},
	"javelins": {"name": "Sharp Spears", "text": "Spear Thrower: +1 reach, +25% damage", "icon": "chip_spear_thrower", "who": ["spear_thrower"], "range": 1, "dmg": 1.25},
	# of the Tide Admiral alone
	"breath": {"name": "Deep Breath", "text": "Conch Horn: throws half a hexagon farther", "icon": "chip_conch_horn", "who": ["conch_horn"], "own": {"push": 0.5}},
	"barbs": {"name": "Long Harpoons", "text": "Harpoon Skiff: +1 reach, +25% damage", "icon": "chip_harpoon_skiff", "who": ["harpoon_skiff"], "range": 1, "dmg": 1.25},
	"monsoon": {"name": "Monsoon", "text": "Rain Drum: +1 reach, soaks 2 s longer", "icon": "chip_rain_drum", "who": ["rain_drum"], "range": 1, "own": {"wet": 2.0}},
	"voltage": {"name": "Angry Eels", "text": "Eel Run: +25% damage, leaps to 1 more", "icon": "chip_eel_run", "who": ["eel_run"], "dmg": 1.25, "chain": 1},
	"depths": {"name": "Out of the Deep", "text": "Whirlpool, Gulper, Kraken: 20% faster", "icon": "chip_kraken_cradle", "who": ["whirlpool_ring", "gulper_serpent", "kraken_cradle"], "wait": 0.8, "from": 6},
	# of the Green Druid alone
	"briars": {"name": "Black Briars", "text": "Thorn Hedge: +40% damage", "icon": "chip_thorn_hedge", "who": ["thorn_hedge"], "dmg": 1.4},
	"burrs": {"name": "Sticky Year", "text": "Burr Thistle: +1 reach, 20% faster", "icon": "chip_burr_thistle", "who": ["burr_thistle"], "range": 1, "wait": 0.8},
	"yew": {"name": "Bows of Yew", "text": "Bough Bow, Treewalk: +25% damage", "icon": "chip_bough_bow", "who": ["bough_bow", "elven_treewalk"], "dmg": 1.25},
	"moonless": {"name": "Moonless Nights", "text": "Owl Hollow: +1 reach, +25% damage", "icon": "chip_owl_hollow", "who": ["owl_hollow"], "range": 1, "dmg": 1.25},
	"clover": {"name": "Clover Summer", "text": "Wild Hives: stings 25% faster", "icon": "chip_wild_hives", "who": ["wild_hives"], "wait": 0.75},
	"elder": {"name": "Elder Beasts", "text": "Vine Serpent, Peacock: +30% damage", "icon": "chip_vine_serpent", "who": ["vine_serpent", "hundredeyed_peacock"], "dmg": 1.3, "from": 6},
	"sapling": {"name": "Good Rain", "text": "+15 wood a dawn", "icon": "mini_wood", "gains": {"wood": 15}, "until": 6, "whose": ["druid"]}}
