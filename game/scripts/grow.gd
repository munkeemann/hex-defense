class_name Grow
extends RefCounted
## THE GROWING VALLEY: land that is added piece by piece during a run. The roads wind, part and squeeze, and the land makes them do it. tools/growtest.sh proves the promises, tools/growstat.sh measures and draws every card.
## Rules in plain words: art/LAND.md. In short: a run is a tree of valley lines (nodes 1.5 units apart). The level of any hexagon is a stair of its distance beyond the nearest floor. A card adds one line (a fork: two) at an open
## mouth, starting with exactly what that mouth ended with; then it sets its landforms. What is owned is never written again; every mouth keeps a free way north; the old gate becomes a milestone, so roads never move.
##     var g := Grow.new(seed); var w := World.new(g.first.land)                     a run begins
##     g.offers()   g.places(card)   g.preview(card, mouth, turn, mirror)            the choice; nothing changes
##     var p := g.add(card, mouth, turn, mirror); Grow.join(w, p)                    the land grows
##     g.save()     Grow.from(saved)                                                 seed and choices are all that is kept
## ONE GROW BELONGS TO ONE THREAD. Asked while add() works on it elsewhere, it gives half-finished answers. So work beside the game is always done on a copy, and the copy takes its place:
##     var next := g.add_later(card, mouth, turn, mirror)                            a thread begins; g goes on answering as before
##     if next.done(): next.wait(); Grow.join(w, next.piece); g = next.grow          a few frames later, on the main thread
##     var cards := g.prepare_later()  ...  cards.wait().cards                       the same for the three cards, with all their places
## What the cards may promise beyond the ground itself. The game names here the rules it knows ("wade", "boulders", "mana", "frost", "oak", "kings", "loot"; art/LAND.md, chapter 3): Grow.gifts = ["loot"]. Only then does describe() speak of them, so no card promises what does not happen.
static var gifts: PackedStringArray = []
const RULES := 4                          ## goes into every save: other rules would give another land
const NC := 512; const NR := 372; const NN := NC * NR; const C0 := -256; const R0 := -337          # the sheet all land is written on. A hexagon's number: (row - R0) * 512 + column - C0, so number & 1 says whether its column is odd
const OFF: PackedInt32Array = [-512, -511, 1, 512, -1, -513, -512, 1, 513, 512, 511, -1]          # to the six neighbours: even column, odd column
const WEST := 340.0; const NORTH := -525.0
const W0 := 8.0; const OWN := 5.0; const MOUTHS := 4; const RIDGE := 11.4; const HIGH := 3; const ZONE := 19.0; const MIST := 8
const RAD := PI / 180.0; const FAN := 80.001 * RAD; const FAR := 1 << 40; const NOWHERE := -9; const VOID := 12
enum {NONE, FOREST, CRYSTAL, ROCKS, ICE, TARN, FALL, FIELD, OAK, KING, RUIN, PIER, CASTLE, GATE, TURF, BROOK, MOOR, FOOT, POST}
const SOLID: PackedByteArray = [0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1]          # nobody walks or builds there
const HOLY: PackedByteArray = [0, 0, 0, 0, 1, 1, 1, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 1, 1]          # never levelled for a glade
const TURNS: PackedInt32Array = [-45, -22, 0, 22, 45]
const LEADS := [[], [0], [22], [-22], [45], [-45], [0, 0], [22, 22], [-22, -22]]
const SIZES: PackedFloat64Array = [19, 62, 8, 17, 18, 19, 20, 21, 9, 21, 13]
const FADE: PackedFloat64Array = [1.0, 0.85, 0.75, 0.6, 0.4]
## Four characters of wall: distance beyond the floor, level.
const WALLS_A: PackedFloat64Array = [0, 3.4, 6.6, 9.4, 12.6, 16,  0, 2.2, 6.0, 10.6, 14.2, 1e9,  0, 1.9, 4.8, 8.0, 11.6, 15,  0, 2.1, 6.0, 10.5, 1e9, 1e9]
const WALLS_L: PackedInt32Array = [1, 2, 5, 9, 13, 15,  1, 4, 8, 12, 14, 0,  1, 3, 7, 11, 14, 15,  1, 9, 13, 15, 0, 0]
const CAPS := [[16, 15], [15, 13], [14, 12], [13, 12], [12, 9], [11, 9], [9, 7], [8, 7], [7, 5], [5, 4], [4, 3], [3, 2]]
const N := 14                             # numbers of a node: 0 x, 1 z, 2 heading, 3 floor half width, 4 u, 5 s (way from the castle), 6 river v, 7 river half width, 8 lane v, 9 wall left, 10 wall right, 11 floor level, 12 cosine and 13 sine of the heading
static var S3 := sqrt(3.0)
static var LOW := PackedInt32Array()      # the sight rule: LOW[k * 17 + level] is what may stand k rows south of a floor
static var CARDS := {}
static var HOMES := {}
static var PLAIN: Card
## The card of that name, also those that only Three Roads lays (roads3.gd holds them itself: a list in here would be emptied again when this script is loaded after that one).
static func card_of(k: String) -> Card: return CARDS[k] if CARDS.has(k) else Roads3.MORE.get(k)

# ==================================================================== small things: only + - * / and roots, so every machine grows the same land
## Whole 32-bit steps only.
class Dice:
	var s := 0x9E3779B9
	func _init(seeds: Array) -> void: for k: int in seeds: s = mix(s ^ (k & 0xFFFFFFFF))
	static func mix(z: int) -> int:
		z = ((z ^ (z >> 16)) * 0x21F0AAAD) & 0xFFFFFFFF; z = ((z ^ (z >> 15)) * 0x735A2D97) & 0xFFFFFFFF; return z ^ (z >> 15)
	func next() -> int: s = (s + 0x9E3779B9) & 0xFFFFFFFF; return mix(s)
	func integers(n: int) -> int: return (next() * n) >> 32
	func uniform(a: float, b: float) -> float: return a + (b - a) * (next() / 4294967296.0)
	func choice(w: PackedInt32Array) -> int:
		var sum := 0; for q in w: sum += q
		var x := integers(sum); var i := 0
		while x >= w[i]: x -= w[i]; i += 1
		return i
	func permutation(n: int) -> Array:
		var p := range(n)
		for i in range(n - 1, 0, -1): var j := integers(i + 1); var t: int = p[i]; p[i] = p[j]; p[j] = t
		return p
# Long decimals are not read to the last bit everywhere, so these are whole numbers over powers of two.
const P30 := 1073741824.0; const PA := 1686629713 / P30; const PB := 4701928774853425 / (P30 * P30 * 67108864.0)
const SN: PackedFloat64Array = [-6004799503160649 / (P30 * 33554432.0), 4803839602522278 / (P30 * 536870912.0), -7320136532976085 / (P30 * P30 * 32.0), 6506786730409597 / (P30 * P30 * 2048.0), -7571127717829867 / (P30 * P30 * 262144.0), 6149819165824380 / (P30 * P30 * 33554432.0)]
const CN: PackedFloat64Array = [6004799503160652 / (P30 * 134217728.0), -6405119470031223 / (P30 * P30 * 4.0), 7320136533611920 / (P30 * P30 * 256.0), -5205429506036397 / (P30 * P30 * 16384.0), 5047440159060420 / (P30 * P30 * 2097152.0), -7031281271978196 / (P30 * P30 * 536870912.0)]
var _s := 0.0; var _c := 0.0
func _trig(a: float) -> void:             # sine and cosine from plain sums and products
	var k := floorf(a * 0.636619772367581 + 0.5); var y := (a - k * PA) - k * PB; var z := y * y
	var s := y + y * z * (SN[0] + z * (SN[1] + z * (SN[2] + z * (SN[3] + z * (SN[4] + z * SN[5]))))); var c := 1.0 - z * 0.5 + z * z * (CN[0] + z * (CN[1] + z * (CN[2] + z * (CN[3] + z * (CN[4] + z * CN[5])))))
	match int(k) & 3:
		0: _s = s; _c = c
		1: _s = c; _c = -s
		2: _s = -s; _c = -c
		3: _s = -c; _c = s
static func _smooth(t: float) -> float: t = minf(maxf(t, 0.0), 1.0); return t * t * (3 - 2 * t)
static func id_of(v: Vector2i) -> int: return (v.y - R0) * NC + v.x - C0
static func cell_of(i: int) -> Vector2i: return Vector2i((i & 511) + C0, (i >> 9) + R0)
static func _fx(i: int) -> float: return 1.5 * ((i & 511) + C0)
static func _fz(i: int) -> float: return S3 * ((i >> 9) + R0 + 0.5 * (i & 1))
static func _cell(x: float, z: float) -> int:          # the hexagon a point lies in
	var c := int(floorf(x / 1.5 + 0.5)); var r := int(floorf(z / S3 - 0.5 * (c & 1) + 0.5)); var b := clampi(r - R0, 0, NR - 1) * NC + clampi(c - C0, 0, NC - 1)
	var dx := 1.5 * c - x; var dz := S3 * (r + 0.5 * (c & 1)) - z; var best := dx * dx + dz * dz
	if best < 0.74: return b          # inside the inner circle: nothing can be nearer
	var out := b; var o := (b & 1) * 6
	for d in 6:
		var v := b + OFF[o + d]; dx = 1.5 * ((v & 511) + C0) - x; dz = S3 * ((v >> 9) + R0 + 0.5 * (v & 1)) - z; var q := dx * dx + dz * dz
		if q < best: best = q; out = v
	return out

# ==================================================================== the cards
class Card:
	var name := ""; var role := ""; var often := 0; var look := ""; var why := ""; var danger := ""
	var L := 18.0; var w := 8.5; var river: PackedFloat64Array = [0.5, 3.4]; var walls: PackedFloat64Array = [0, 0]
	var road: PackedFloat64Array = []; var road2: PackedFloat64Array = []; var L2 := 0.0          # the road: points (u, v) it winds through; the same for the other arm of a fork (none: the same, mirrored), and how long that arm is (0: as long)
	var out := 1; var out2 := 1          # on which side the road leaves: 1 left, -1 right (and the river on the other one). Always across from the last bend, so that it swings once more
	var part: PackedFloat64Array = []; var ways := []; var up := [0, 0]          # a road that parts and joins again: where (u, v near the castle, u, v further out), the points of its two ways, and how high each of them climbs
	var does := ""                       # what its road does: bend (once, wide), winds (two bends), gap (one that everybody has to pass), climbs, long (a long way on little ground), parts (and joins again), fork (two valleys)
	var fork: PackedInt32Array = []; var turns: PackedInt32Array = [0, -22, 22, -45, 45]; var needs := -1          # turns: the straightest first
	var level: PackedFloat64Array = []; var level2: PackedFloat64Array = []; var dry: PackedFloat64Array = []; var ford := -1.0; var wide := 1.0; var once := false
	var hang := -1.0; var gift: PackedStringArray = []          # hang: where along the valley a shelf with a lake hangs in the wall; gift: a rule the game itself must know, and what the card says about it (see Grow.gifts)
	var castle: PackedFloat64Array = [0.30, -7.2]; var rock := 1; var bend := 0
	func _init(d := {}) -> void: for k: String in d: set(k, d[k])
const SEE := [2, 4, 5, 7, 9, 11, 13]          ## how much higher the land may stand 1, 2, 3 ... rows south of something the player must see
static func _static_init() -> void:
	for k in 8:
		for l in 17:
			var q := l
			for c: Array in CAPS: if k and 1 + 2.4 * k < c[0] and c[0] <= q: q = c[1]
			LOW.append(q)
	PLAIN = Card.new({"w": 11.0, "river": [0.5, 1.0]})
	for c: Array in [
		["Long Meadow", "room", 120, "a wide calm meadow, the road bends round one long green hill", "Most room for big towers", "One long bend, no gap", {"does": "bend", "L": 20.0, "w": 13.5, "river": [0.36, 12.2, 0.7, 10.5], "road": [0.37, 7.8, 0.60, 4.0, 0.80, -2.2], "walls": [-0.5, -0.3]}],
		["Crescent Lake", "room", 90, "a still lake with a wooded isle, the road runs along two of its shores", "Road rounds half a lake", "Lake: less room", {"does": "winds", "L": 23.0, "out": -1, "w": 13.5, "river": [0.34, 12.6, 0.56, 12.4, 0.76, 3.0], "road": [0.22, 4.6, 0.42, 8.8, 0.58, 3.0, 0.70, -8.8], "walls": [-0.5, -0.1]}],
		["Twin Tables", "strong", 90, "two flat-topped rocks, one from each side, the road winds between them", "Road bends round two rocks", "Rocks: less meadow", {"does": "winds", "L": 21.0, "out": -1, "w": 13.0, "river": [0.28, 13.2, 0.64, 3], "road": [0.28, 8.4, 0.46, 0, 0.64, -8.4], "walls": [0.1, -0.2]}],
		["The Narrows", "strong", 100, "two rock spurs reach out of the ridges and almost touch", "One gap for all", "Little room", {"does": "gap", "w": 11.0, "river": [0.5, 12.2], "road": [0.50, 7.2], "walls": [0.6, 0.6]}],
		["The Balcony", "strong", 90, "a long shelf high in the ridge, the road runs right below it", "High shelf over a long bend", "One strong side only", {"does": "bend", "w": 11.0, "river": [0.5, -3.4], "road": [0.27, 8.0, 0.50, 7.4, 0.73, 8.0], "walls": [0.1, 0.3]}],
		["Ford of the Islands", "strong", 70, "the river spreads out, the road wades slantwise between two rocks", "Two bends, one ford", "Banks far apart", {"does": "winds", "gift": ["wade", "Ford slows enemies"], "L": 20.0, "w": 12.8, "river": [0.5, 0], "road": [0.31, -8.2, 0.50, 0, 0.69, 8.2], "walls": [-0.2, 0.2]}],
		["The Stair", "strong", 70, "the road climbs in three sharp bends from step to step", "Three climbing bends", "Enemies come from above", {"does": "climbs", "L": 27.0, "w": 12.4, "river": [0.22, 12.9, 0.48, 3, 0.74, 12.9], "road": [0.22, 8.3, 0.48, -8.5, 0.74, 8.1], "walls": [0.2, 0.2], "needs": 0, "level": [0, 0, 0.14, 0, 0.86, HIGH, 1, HIGH]}],
		["The Old Wood", "riches", 90, "two old forests reach across the valley, the road winds round both", "Two bends, much forest", "Forest: less room", {"does": "winds", "L": 20.0, "out": -1, "w": 12.8, "river": [0.30, 13.1, 0.65, 3], "road": [0.29, 8.4, 0.47, 0, 0.65, -8.5], "walls": [-0.3, -0.2]}],
		["Crystal Gorge", "riches", 80, "a deep side gorge full of blue crystal, the road bends to its mouth", "Crystal, one bend for all", "No towers above the gorge", {"does": "bend", "L": 19.0, "w": 11.6, "river": [0.5, -4.6], "road": [0.32, 6.6, 0.50, 8.8, 0.68, 6.6], "walls": [0.2, 0.8]}],
		["Rock Steps", "riches", 90, "a flight of giant stone steps bars the valley, the road goes round it", "One wide bend, four steps", "No forest near", {"does": "bend", "gift": ["boulders", "Rock for mines"], "w": 11.0, "river": [0.5, 12.4], "road": [0.35, 7.2, 0.50, 7.8, 0.65, 7.2], "walls": [0.3, -0.2]}],
		["Broken Bridge", "riches", 70, "the piers of a giants' bridge, the road passes under its last arch", "One arch for all, two rocks above", "Little room for big towers", {"does": "gap", "L": 21.0, "gift": ["boulders", "Rock for a mine"], "out": -1, "w": 12.4, "river": [0.25, 12.9, 0.59, 2.4], "road": [0.25, 8.3, 0.42, 0.6, 0.58, -7.9], "walls": [0.5, 0.5]}],
		["Hanging Valley", "wonder", 70, "a high green shelf with a lake that falls down the wall into a pool", "High shelf over two bends", "Wet ground by the pool", {"does": "winds", "gift": ["mana", "Falls: mana each dawn"], "L": 21.0, "out": -1, "w": 12.4, "river": [0.24, 12.9, 0.48, 3.4, 0.74, 2], "road": [0.24, 8.1, 0.46, -1, 0.72, -8.5], "walls": [-0.2, 0.7], "hang": 0.48}],
		["Glacier Bowl", "wonder", 70, "a round bowl under blue ice, the road bends in below it", "Two bends below the ice", "No building on ice", {"does": "winds", "gift": ["frost", "Frost near the ice: stronger"], "L": 21.0, "out": -1, "w": 12.4, "river": [0.25, 12.9, 0.60, 3], "road": [0.25, 8.1, 0.42, 0, 0.60, -8.7], "walls": [0.7, 0]}],
		["The Golden Oak", "wonder", 60, "an old golden oak on an isle, the road parts and runs round its lake", "Isle between two roads", "Enemies split on both shores", {"does": "parts", "out": 1, "gift": ["oak", "Towers near the oak: faster"], "L": 26.0, "w": 13.6, "river": [0.5, 0.0], "part": [0.17, 5.4, 0.83, -5.4], "ways": [[0.29, -6.4, 0.47, -10.6, 0.68, -9.8], [0.32, 9.8, 0.53, 10.6, 0.71, 6.4]], "walls": [-0.4, -0.4]}],
		["Stone Kings", "wonder", 60, "two giant kings of stone guard a sheer pass", "One pass for all", "Few sites for towers", {"does": "gap", "gift": ["kings", "Kings slow enemies"], "L": 24.0, "out": -1, "w": 12.4, "river": [0.22, 12.9, 0.62, 6.4], "road": [0.21, 8.3, 0.35, 1, 0.50, -8.1, 0.70, -8.1], "walls": [0.9, 0.9]}],
		["Lake beyond the Pass", "wonder", 160, "the high road winds down through a pass and round a new lake", "Enemies climb to your towers", "Low land past the pass", {"does": "climbs", "L": 23.0, "out": -1, "w": 12.0, "river": [0.2, 1, 0.70, 1.0], "road": [0.23, 7.2, 0.33, 0.6, 0.44, -6.6, 0.62, -8.8, 0.78, -8.4], "walls": [-0.2, 0.1], "needs": HIGH, "level": [0, HIGH, 0.04, HIGH, 0.60, 0, 1, 0], "dry": [0.12, 0.50]}],
		["The Serpent", "strong", 80, "three rock spurs from both sides, the road creeps round each of them", "Three bends, long road", "Narrow, uneven ground", {"does": "long", "L": 28.0, "w": 12.6, "turns": [0, -22, 22], "river": [0.24, 13.3, 0.49, 3, 0.75, 13.3], "road": [0.23, 8.5, 0.36, 0, 0.49, -8.7, 0.62, 0, 0.75, 8.5], "walls": [0.3, 0.3]}],
		["The Horseshoe", "strong", 80, "one flat-topped table, the road runs almost all the way round it", "One table, three road stretches", "One strong place only", {"does": "long", "L": 28.0, "out": 1, "w": 13.0, "turns": [0, -22, 22], "river": [0.3, 12.8, 0.7, 12.8], "road": [0.14, 3.6, 0.24, 8.2, 0.46, 8.6, 0.66, 8.0, 0.735, 3.0, 0.66, -2.2, 0.46, -2.4, 0.35, -5.2, 0.46, -8.6, 0.72, -8.8, 0.87, -7.0], "walls": [0.0, 0.0]}],
		["Island Rock", "strong", 80, "a great rock stands in the way, the road parts and runs round it", "One great rock reaches both roads", "Each enemy picks a side", {"does": "parts", "out": 1, "L": 26.0, "w": 13.6, "river": [0.3, 14.6, 0.7, 14.6], "part": [0.17, 5.6, 0.83, -5.6], "ways": [[0.29, -5.6, 0.47, -10.4, 0.68, -10.2], [0.32, 10.2, 0.53, 10.4, 0.71, 5.6]], "walls": [0.1, 0.1]}],
		["High Road, Low Road", "strong", 80, "a short high road along the wall, a long low one through the meadow", "Two roads, a wall between", "High road short, low road long", {"does": "parts", "out": -1, "L": 26.0, "w": 13.4, "turns": [0, -22, 22], "river": [0.35, 13.4, 0.60, 12.4], "part": [0.17, -5.2, 0.83, 5.2], "ways": [[0.30, -9.0, 0.50, -9.4, 0.68, -6.6], [0.27, 4.6, 0.38, 10.2, 0.49, 4.0, 0.60, -1.2, 0.72, 1.4]], "up": [HIGH, 0], "walls": [0.3, -0.2]}],
		["Raven Gate", "strong", 80, "crags close the valley, one gate two steps wide stands open", "One gap for all, high shelves", "Little room, all steep", {"does": "gap", "out": -1, "w": 11.0, "river": [0.25, 12.0, 0.60, 3.0], "road": [0.25, 7.2, 0.42, 1.0, 0.59, -7.0, 0.70, -6.6], "walls": [0.9, 0.9]}],
		["Two Rivers", "fork", 100, "two valleys and two rivers meet at a wooded prow", "Both roads pass one hill", "Enemies come from two sides", {"does": "fork", "gift": ["loot", "Second road: double gold"], "L": 21.0, "w": 11.4, "fork": [-52, 52], "turns": [0, -18, 18], "river": [0.5, -1.8], "road": [0.24, -1, 0.64, 5.8], "walls": [-0.1, 0.2]}],
		["Fortress Rock", "fork", 70, "a ruined fortress on a great rock between two roads", "One great rock reaches both roads", "Enemies come from two sides", {"does": "fork", "gift": ["loot", "Second road: double gold"], "L": 21.0, "w": 11.4, "fork": [-52, 52], "turns": [0, -15, 15], "river": [0.5, -4.4], "road": [0.30, -1, 0.66, 5.4], "walls": [0.3, 0.3], "wide": 0.8, "once": true}],
		["Wide Basin", "fork", 70, "a great round bowl with a lake, two winding valleys leave it", "Room for everything", "Two roads, far apart", {"does": "fork", "gift": ["loot", "Second road: double gold"], "L": 22.0, "w": 12.5, "fork": [-54, 54], "turns": [0, -12, 12], "river": [0.4, 2.0], "road": [0.36, -7.4, 0.68, 7.8], "walls": [-0.7, -0.7]}],
		["High Side Valley", "fork", 80, "a green side valley winds away up the flank of the ridge", "High corner over both roads", "Second road from above", {"does": "fork", "gift": ["loot", "Second road: double gold"], "L": 21.0, "L2": 21.0, "out2": -1, "w": 11.4, "fork": [-40, 62], "turns": [0, -15, 15], "river": [0.5, -3.4], "road": [0.30, 0, 0.64, 5.4], "road2": [0.48, 3.4, 0.62, 0, 0.77, -7.6], "walls": [0.1, 0.1], "wide": 0.8, "needs": 0, "level2": [0, 0, 0.40, 0, 0.94, HIGH, 1, HIGH]}],
		["Long Way, Short Way", "fork", 80, "two valleys part: one short and straight, one long and winding", "One road clearly shorter", "Two sides, one very near", {"does": "fork", "gift": ["loot", "Second road: double gold"], "L": 20.0, "L2": 26.0, "out2": -1, "w": 10.0, "fork": [-60, 60], "turns": [0, -15, 15], "river": [0.5, -4.4], "road": [0.50, 0], "road2": [0.45, 3.4, 0.60, 0, 0.75, -7.6], "walls": [0.2, 0.2], "wide": 0.8}]]:
		var k := Card.new(c[6]); k.name = c[0]; k.role = c[1]; k.often = c[2] * 1000; k.look = c[3]; k.why = c[4]; k.danger = c[5]; k.once = k.once or (k.role == "wonder" and k.name != "Lake beyond the Pass"); CARDS[k.name] = k
	var home := {"w": 12.8, "L": 38.0, "out": -1, "river": [0.3, 6.6, 0.58, 13.6, 0.79, 3.0], "road": [0.30, -2.6, 0.45, 0.0, 0.58, 8.7, 0.69, 0.6, 0.80, -8.6], "walls": [-0.5, 0.1]}
	for c: Array in [["The King's Meadow", {"walls": [-0.2, -0.4]}], ["Lake Home", {"river": [0.3, 7.4, 0.60, 3.6], "out": 1, "road": [0.30, -2.4, 0.46, -7.4, 0.60, -8.4, 0.71, -1.0, 0.81, 8.6], "walls": [0.2, -0.6], "bend": 10}], ["Falls Home", {"out": 1, "river": [0.3, 6.0, 0.48, 3.0, 0.75, 13.6], "road": [0.30, -2.6, 0.38, 0.6, 0.51, -7.4, 0.64, 0.6, 0.76, 8.7], "walls": [-0.5, 0.5], "bend": -8}],
		["Table Home", {"river": [0.3, 6.6, 0.60, 13.6, 0.81, 3.0], "road": [0.30, -2.6, 0.46, 1.6, 0.60, 8.6, 0.71, 1.4, 0.81, -8.6], "walls": [0.3, -0.4], "bend": 14}],
		["Castle Rock", {"river": [0.14, 8.0, 0.34, 7.6, 0.62, -3.0], "road": [0.14, 2.6, 0.34, 2.0, 0.48, 4.8, 0.59, 8.6, 0.71, 0.0, 0.81, -8.6], "walls": [-0.4, 0.3], "castle": [0.26, -4.6], "rock": 3, "bend": -12}],
		["Twin Shores", {"river": [0.3, -0.6, 0.62, 1.0], "road": [0.30, -3.8, 0.44, -2.0, 0.57, 8.8, 0.69, 0.4, 0.81, -8.8], "walls": [-0.6, -0.6], "castle": [0.30, -9.0], "bend": 6}]]:
		var d: Dictionary = home.duplicate(); d.merge(c[1], true); var k := Card.new(d); k.name = c[0]; k.role = "home"; HOMES[k.name] = k
## The landforms of a card, in valley coordinates: u along 0..1, v across in units (v > 0 is right of someone walking outward).
func _forms(name: String) -> void:
	match name:
		"Long Meadow": _bluff(-1, .37, 6.4, 3, 2.7, TURF, 1.6); _field(.74, -9.4, 2.6, 2.4); _table(.14, -8.0, 3.0, 1)
		"Crescent Lake": _bluff(-1, .41, -4.0, 4, 2.4); _lake(.42, -.4, 4.8, 7.2); _table(.44, -1.0, 2.6, 1, 2.2, true); _wood(.44, -1.2, 1.9, 1.5); _bluff(-1, .70, -10.8, 4, 1.9, TURF); _bluff(1, .70, -7.4, 4, 2.2, TURF)
		"Twin Tables": _bluff(-1, .28, 7, 6, 2.5); _bluff(1, .28, 9.4, 4, 1.7); _bluff(1, .65, -7, 5, 2.5)
		"The Narrows": _bluff(-1, .5, 5.8, 5, 2.3, MOOR, 2.4); _bluff(1, .52, 8.6, 6, 2.0, MOOR, 1.6)
		"The Balcony": _ledge(1, .08, .92, .4, 8.4, 5); _bluff(1, .27, 9.6, 4, 1.7); _bluff(-1, .27, 6.7, 4, 1.9); _bluff(-1, .73, 6.7, 4, 1.9)
		"Ford of the Islands": _lake(.5, 0, 3.8, 10.0); _bluff(1, .31, -6.8, 5, 2.2); _bluff(-1, .69, 6.8, 5, 2.2)
		"The Stair": _bluff(-1, .22, 6.9, 4, 1.8); _gate(.48, -10.3, -7.1, 4, 1.8); _bluff(-1, .74, 6.7, 4, 1.8)
		"The Old Wood": _bluff(-1, .29, 7, 2, 2.4, FOREST); _bluff(1, .66, -7.1, 2, 2.3, FOREST); _rock(.29, 2.6, 1.9, 2.8, 4, TURF); _rock(.66, -2.6, 1.9, 2.6, 4, TURF)
		"Crystal Gorge": _bluff(-1, .5, 7.3, 5, 2.8); _gorge(1, .5, 11); _put(CRYSTAL, .5, 13.2, 1.2); _put(CRYSTAL, .5, 15.4); _put(CRYSTAL, .5, 18.0, 1.8); _put(CRYSTAL, .5, 20.8, 1.8)
		"Rock Steps": _bluff(1, .50, 9.3, 4, 2.0); _bluff(-1, .50, 6.4, 3, 3.3, NONE, .6); _bluff(-1, .50, 2.0, 5, 3.1); _bluff(-1, .50, -2.4, 7, 3.1); _bluff(-1, .50, -6.8, 9, 3.1); _put(ROCKS, .22, -7.4, 1.2); _put(ROCKS, .78, -8.4, 1.8); _put(ROCKS, .86, 5.6, 1.2)
		"Broken Bridge": _gate(.25, 6.9, 9.9); _bluff(-1, .59, -11.6, 7, 2.2); _bluff(1, .59, -6.6, 4, 2.0); _bluff(1, .59, 7.0, 7, 2.2); _pier(.59, -10.7); _pier(.59, 5.4); _put(ROCKS, .84, 7.4, 1.2); _put(ROCKS, .42, -8.6, 1.2)
		"Hanging Valley": _gate(.24, 6.7, 9.7, 4, 2.0); _bluff(1, .73, -7.1, 4, 1.9); _hang(1, .48, 6.2, 5.2, 7); _wood(.48, -9.6, 2.2, 1.6); _put(CRYSTAL, .1, 7.2)
		"Glacier Bowl": _gate(.25, 6.7, 9.7, 4, 1.9); _bowl(-1, .59, 6.0, 9); _fan(-1, .59, 3.4); _bluff(1, .61, -7.3, 4, 2.6)
		"The Golden Oak": _bluff(-1, .15, 3.8, 4, 1.4, TURF); _lake(.5, 0, 5.8, 8.2); _table(.5, 0, 3.6, 1, 0, true); _put(OAK, .5, 0); _bluff(1, .85, -3.8, 4, 1.4, TURF)
		"Stone Kings": _bluff(-1, .21, 6.9, 4, 1.8); _bluff(-1, .62, -14.6, 5, 2.6); _bluff(1, .62, -1.0, 5, 2.6); _king(.62, -13.0); _king(.62, -3.2)
		"Lake beyond the Pass": _bluff(-1, .23, 5.8, 4, 1.8); _gate(.44, -8.2, -5.2); _lake(.68, 1.0, 4.4, 7.0); _table(.68, 1.4, 2.3, 1, 0, true); _wood(.68, 1.4, 1.7, 1.7); _bluff(1, .68, 6.0, 4, 2.0)
		"The Serpent": _bluff(-1, .23, 7.1, 4, 1.9); _gate(.49, -10.3, -7.3, 4, 2.0, TURF); _bluff(-1, .75, 7.1, 4, 1.9)
		"The Horseshoe": _wall(.16, -13.0, .25, 1.0, 1.5, 4); _wall(.38, 3.1, .56, 3.1, 3.7, 5); _wall(.47, -5.4, .80, -5.4, 1.4, 4); _bluff(1, .82, -5.0, 4, 1.4)
		"Island Rock": _bluff(-1, .15, 4.0, 4, 1.4); _rock(.50, 0.0, 5.0, 8.0, 6); _bluff(1, .85, -4.0, 4, 1.4)
		"High Road, Low Road": _bluff(1, .15, -3.8, 4, 1.4); _wall(.28, -4.8, .69, -4.9, 1.7, 7); _wall(.38, -4.0, .38, 6.8, 1.8, 4); _bluff(1, .60, .4, 4, 1.8); _bluff(-1, .85, 3.6, 4, 1.4)
		"Raven Gate": _bluff(-1, .25, 5.8, 4, 1.8); _bluff(-1, .60, -8.3, 5, 2.5, MOOR, 1.6); _bluff(1, .60, -5.7, 5, 2.5, MOOR, 1.6)
		"Two Rivers": _crotch(0.0); _table_at(_px, _pz, 3.8, 3, 0, -1, false, TURF); _wood(.40, 6.0, 1.6, 1.6); _arm(0); _bluff(-1, .64, 4.4, 4, 2.0); _arm(1); _bluff(-1, .64, 4.4, 4, 2.0)
		"Fortress Rock": _crotch(1.4); var x := _px; var z := _pz; _table_at(x, z, 6.0, 6); _trio(RUIN, x, z - 3.3, 6); _arm(0); _bluff(-1, .64, 4, 4, 2.0); _arm(1); _bluff(-1, .64, 4, 4, 2.0)
		"Wide Basin": _lake(.34, 2.0, 5.4, 4.6); _table(.18, -8.6, 3.4, 1, 2.8); _wood(.12, 8.6, 2.6, 2.0); _arm(0); _bluff(-1, .68, 6.4, 4, 2.3); _arm(1); _bluff(-1, .68, 6.4, 4, 2.3)
		"High Side Valley": _crotch(1.6); _table_at(_px, _pz, 4.6, 6); _arm(0); _bluff(-1, .64, 4, 4, 2.0); _arm(1); _bluff(-1, .48, 2, 4, 1.8); _bluff(1, .77, -6.2, 4, 1.8)
		"Long Way, Short Way": _crotch(1.0); _table_at(_px, _pz, 4.0, 5); _arm(1); _bluff(-1, .45, 2, 4, 1.8); _bluff(1, .75, -6.2, 4, 2.0)
		"valley": _valley_forms(_card)
		"The King's Meadow": _bluff(-1, .58, 7.3, 4, 2.3, TURF); _gate(.80, -10.2, -7.2, 4, 1.9); _wood(.44, -11.4, 2.6, 2.0); _wood(.24, 14.0, 4.6, 2.8); _put(CRYSTAL, .44, 10.4); _put(ROCKS, .2, 1.0)
		"Lake Home": _lake(.60, 3.2, 5.6, 7.0); _table(.60, 3.6, 2.6, 1, 0, true); _wood(.60, 3.8, 1.9, 1.9); _bluff(1, .58, 9.6, 4, 2.4); _gate(.81, 7.2, 10.2, 4, 2.0); _wood(.30, -15.0, 3.6, 2.2); _wood(.46, -13.4, 2.4, 1.8); _put(CRYSTAL, .30, 12.4)
		"Falls Home": _bluff(1, .52, -6.0, 4, 1.8); _gate(.76, 7.3, 10.3, 4, 2.1); _hang(1, .33, 6.0, 5.2, 7); _wood(.14, 14.6, 4.0, 2.0); _wood(.58, -11.6, 3.0, 1.8); _put(CRYSTAL, .92, 7.4)
		"Table Home": _bluff(-1, .60, -2.0, 4, 1.8); _rock(.60, 2.2, 4.4, 5.1, 7); _bluff(1, .81, -7.2, 4, 2.0); _wood(.36, 13.4, 4.0, 2.6); _wood(.76, -12.2, 2.8, 2.0); _put(CRYSTAL, .44, 10.8); _put(ROCKS, .74, -7.0)
		"Castle Rock": _bluff(-1, .59, 7.2, 4, 2.2); _bluff(1, .81, -7.2, 4, 2.0); _wood(.76, -11.6, 2.6, 2.0); _wood(.26, 15.2, 4.0, 2.2); _put(CRYSTAL, .48, 10.4); _put(ROCKS, .46, -10.4)
		"Twin Shores": _bluff(-1, .57, 7.4, 4, 2.3, TURF); _bluff(1, .81, -7.4, 4, 2.1); _field(.36, 10.4, 3.0, 2.2); _wood(.70, 12.4, 2.8, 1.8); _wood(.22, 14.4, 3.2, 2.0); _put(CRYSTAL, .42, -11.6)

# ==================================================================== the run
class Gate:                               ## the end of a line. open: a mouth where land can be added and the enemy comes in; closed: a milestone
	var x := 0.0; var z := 0.0; var a := 0.0; var w := 0.0; var s := 0.0; var rv := 0.0; var rw := 0.0; var lv := 0.0; var b := 0
	var seg := 0; var open := true; var cell := -1; var was := -1; var tail: Array[PackedInt32Array] = [[], []]          # tail: the road from here to the gate before, for climb 1 and 2
	var turns: PackedInt32Array = []; var way: PackedFloat64Array = []; var long: Nodes          # the free way north: its four turns, its nodes, and all it needs up to the rim of the world
	func clone() -> Gate:
		var g := Gate.new()
		for k: String in ["x", "z", "a", "w", "s", "rv", "rw", "lv", "b", "seg", "open", "cell", "was", "turns", "way", "long"]: g.set(k, get(k))
		g.tail = tail.duplicate(); return g
class Nodes:                              ## what keeping a distance needs of a line, with a box round every eight nodes
	var x: PackedFloat64Array = []; var z: PackedFloat64Array = []; var w: PackedFloat64Array = []; var s: PackedFloat64Array = []; var box: PackedFloat64Array = []
	func take(p: PackedFloat64Array, from: int, to: int, by := 1) -> Nodes:
		for i in range(from * N, to * N, by * N): x.append(p[i]); z.append(p[i + 1]); w.append(p[i + 3]); s.append(p[i + 5])
		return self
	func boxed() -> Nodes:
		box.clear()
		for i in range(0, x.size(), 8):
			var a := INF; var b := -INF; var c := INF; var d := -INF; var e := 0.0
			for j in range(i, mini(i + 8, x.size())): a = minf(a, x[j]); b = maxf(b, x[j]); c = minf(c, z[j]); d = maxf(d, z[j]); e = maxf(e, w[j])
			box.append_array([a, b, c, d, e])
		return self
class Fit:                                ## what laying a card would do to the free ways
	var sway := true; var old := {}; var new: Array[PackedInt32Array] = []
class Piece:                              ## what a step of growth gave
	var card := ""; var index := 0; var cells: PackedInt32Array = []          ## its hexagons, by number (see cell_of)
	var land: Land                        ## what World.extend() takes: heights, lists, the new enemy gates and the misty land round it. The first piece is a whole Land
	var splits: Array[Dictionary] = []    ## where its road parts and joins again: {"from": cell, "to": cell, "ways": [[cells], [cells]]}; from lies nearer to the enemy's gate, and whoever walks through all cells of one way takes that way
	var closed := NONE_CELL               ## the enemy gate that is gone now: a milestone on the road
	var also: Array[Vector2i] = []        ## and the others, where a piece joins roads (Three Roads)
	var led: Array = []                    ## and those roads themselves: from where each comes in back to its old gate, for the picture of the choice
	var gates: Array[int] = []            ## its new mouths
	var sown := false                     ## are all its fields wheat that counts (Goods)
	var site := {}                        ## the neutral site on it, if there is one: {"kind", "cells"} (Sites)
	var extra := {}                       ## what Land has no list for yet: brook (fords in high water), oak, ruin, pier, field, cells of falling water; as Array[Vector2i]
const NONE_CELL := Vector2i(-9999, -9999)

var seed_ := 0; var home := ""; var mirror := 1
var names: PackedStringArray = []; var log: Array = []          ## [card, mouth, turn, mirror] of every step
var shown: PackedStringArray = []         ## the three cards of the last choice: what was left lying comes back seldom. Set by whoever lets the player choose (Run), not by offers(), which is also asked in the night on a copy
var far := 0                             ## a mouth further than so many steps of road from the castle takes no more land, as long as there is another (the long run: Long.RULES.road); 0 = any
var goods := false                        ## do wheat and crystals come with new land (Goods.lay), and are the three cards dealt by what each is worth
var sites := false; var sited: Array = []          ## do neutral sites come with new land (Sites.seat), and which have come
var gates: Array[Gate] = []; var castle := 0; var door := 0; var post := 0; var first: Piece; var last: Piece
var lev: PackedInt32Array = []            ## level of owned land, VOID elsewhere
var own: PackedInt32Array = []            ## which piece a hexagon belongs to, -1 nobody
var arm: PackedInt32Array = []; var kind: PackedByteArray = []; var rule: PackedInt32Array = []; var flo: PackedByteArray = []          # its line, what stands there, what the height rule alone said when it was made, floor
var sight: PackedInt32Array = []; var out: PackedByteArray = []; var outk: PackedByteArray = []          ## owned land and mist together, VOID unknown; out: known mist; outk: its water and green
var _lines: Array[PackedFloat64Array] = []; var _par: PackedInt32Array = []; var _up: PackedInt64Array = []          # nodes; the line before; itself and all before it, as bits
var _south: PackedFloat64Array = []; var _sway := 0.0; var _bends := {}; var _cache := {}; var _stamp := -1; var _minz := 0.0
var _wa: PackedVector4Array = []; var _wb: PackedVector4Array = []; var _wc: PackedVector4Array = []; var _wd: PackedVector4Array = []
var _P: Nodes; var _plast: PackedInt32Array = []; var _pline: PackedInt32Array = []; var _chain: Array[PackedInt32Array] = []; var _kings: PackedInt32Array = []; var _mistn: PackedInt32Array = []

## Any whole number is a seed; its lowest 32 bits count, so it also survives a save in JSON.
func _init(seed := 1, with_home := "", with_mirror := 0, empty := false) -> void:
	if empty: return          # clone() fills it
	seed_ = seed & 0xFFFFFFFF; var r := Dice.new([seed_, 1]); var ph := PackedFloat64Array(); var di := PackedFloat64Array()
	for i in 48: ph.append(r.uniform(0.0, 2 * PI))
	for i in 48: di.append(r.uniform(0.0, PI))
	_sway = ph[45]; _waves(ph, di)
	lev.resize(NN); lev.fill(VOID); sight = lev.duplicate(); own.resize(NN); own.fill(-1); arm.resize(NN); arm.fill(-1); rule.resize(NN); rule.fill(0); kind.resize(NN); kind.fill(0); flo = kind.duplicate(); out = kind.duplicate(); outk = kind.duplicate()
	r.next(); var m := 1 if r.integers(2) else -1; home = with_home if with_home else kind_of(seed_); mirror = with_mirror if with_mirror else m; _home(HOMES[home] if HOMES.has(home) else _any_card(), mirror, r)
## The same run once more, free to try things on: arrays are only copied when one of the two changes them.
func clone() -> Grow:
	var g := _blank()
	for k: String in ["seed_", "home", "mirror", "castle", "door", "post", "first", "last", "lev", "own", "arm", "kind", "rule", "flo", "sight", "out", "outk", "_south", "_sway", "_stamp", "_minz", "_wa", "_wb", "_wc", "_wd", "_P", "_plast", "_pline"]: var v: Variant = get(k); g.set(k, v.duplicate() if typeof(v) >= TYPE_PACKED_BYTE_ARRAY else v)          # duplicate() is what makes them its own; the copying itself waits
	g.goods = goods; g.sites = sites; g.sited = sited.duplicate()
	g.passed = passed.duplicate(); g.shown = shown.duplicate(); g.names = names.duplicate(); g.log = log.duplicate(); g._lines = _lines.duplicate(); g._par = _par.duplicate(); g._up = _up.duplicate(); g._bends = _bends.duplicate(); g._cache = _cache.duplicate()
	for q in gates: g.gates.append(q.clone())
	return g
func _blank() -> Grow: return Grow.new(0, "", 0, true)
## A new run of the level that is asked for, or of the kept one (its land is still to be laid piece by piece, as in log).
static func begin(d: Dictionary) -> Grow: return Roads3.new(int(d.get("seed", 1)), d.get("home", ""), int(d.get("mirror", 0))) if d.get("level", "") == Roads3.LEVEL else Grow.new(int(d.get("seed", 1)), d.get("home", ""), int(d.get("mirror", 0)))
## All that has to be kept of a run. Grow.from() plays it again.
func save() -> Dictionary: return {"rules": RULES, "seed": seed_, "home": home, "mirror": mirror, "log": log.duplicate(true), "shown": Array(shown), "sites": sites, "goods": goods, "passed": Array(passed)}
static func from(d: Dictionary) -> Grow:
	if d.get("rules") != RULES: return null
	var g := begin(d); g.sites = d.get("sites", false); if d.get("goods", false): g.enrich()
	for c: Array in d.log: if g.add(c[0], int(c[1]), int(c[2]), int(c[3])) == null: return null
	g.shown = PackedStringArray(d.get("shown", [])); g.passed = PackedStringArray(d.get("passed", [])); return g

## From the first day on: the home gets its goods too. To be called once, before the world is made of it.
func enrich() -> void: goods = true; Goods.lay(self, first)

# ------------------------------------------------------------------ the slow waves
## sin(a + b) = sin a cos b + cos a sin b: one table for the columns, one for the rows, and a wave of four costs two products of four small numbers.
func _waves(ph: PackedFloat64Array, di: PackedFloat64Array) -> void:
	for t: int in SIZES.size():
		var kx := PackedFloat64Array(); var kz := PackedFloat64Array()
		for k in 4: _trig(di[t * 4 + k]); var f := 2 * PI / (SIZES[t] * (0.75 + 0.24 * k)); kx.append(_c * f); kz.append(_s * f)
		for i in NC:
			var c := i + C0; var x := 1.5 * c; var z := S3 * (0.5 * (c & 1)); var a := Vector4(); var b := Vector4()
			for k in 4: _trig(kx[k] * x + kz[k] * z + ph[t * 4 + k]); a[k] = _s / 2.4; b[k] = _c / 2.4
			_wa.append(a); _wb.append(b)
		for i in NR:
			var z := S3 * (i + R0); var a := Vector4(); var b := Vector4()
			for k in 4: _trig(kz[k] * z); a[k] = _c; b[k] = _s
			_wc.append(a); _wd.append(b)
func _noise(t: int, i: int) -> float: var c := t * NC + (i & 511); var r := t * NR + (i >> 9); return _wa[c].dot(_wc[r]) + _wb[c].dot(_wd[r])

# ------------------------------------------------------------------ lines
func _bend(a0: float, turn: int, L: float, k: int, early: float, sway: float) -> Array:          # the shape of a line, remembered: the same few bends come again and again
	var key := [a0, turn, L, k, early, sway]
	if _bends.has(key): return _bends[key]
	var n := 5 * k; var ds := L / n; var a1 := a0 + turn * RAD
	if absf(a1) < 0.21: a1 = 0.0          # nearly north becomes north
	var us := PackedFloat64Array(); var hs := PackedFloat64Array(); var xs := PackedFloat64Array(); var zs := PackedFloat64Array(); var qs := PackedFloat64Array(); var cx := 0.0; var cz := 0.0; var was := 0.0
	for i in n + 1:
		var u := i / float(n); _trig(2 * PI * u); var a := a0 + (a1 - a0) * _smooth(u / early) + sway * _s * _smooth(u * 4) * _smooth(4 - 4 * u)
		if i: _trig((a + was) * 0.5); cx += _s; cz += _c
		was = a
		if i % 5 == 0: _trig(PI * u); us.append(u); hs.append(a); xs.append(cx * ds); zs.append(cz * ds); qs.append(_s * _s)
	var o := [us, hs, xs, zs, qs]; _bends[key] = o; return o
static func _through(from: float, pts: PackedFloat64Array, by: float, to: float, u: float) -> float:          # a value led softly through (u, value) points; flat at both ends, so joints have no kink
	var o := from; var a := 0.0; var x := from
	for i in range(0, pts.size() + 2, 2):
		var b := pts[i] if i < pts.size() else 1.0; var y := pts[i + 1] * by if i < pts.size() else to
		if u >= a: o = x + (y - x) * _smooth((u - a) / (b - a + 1e-9))
		a = b; x = y
	return o
## second: the other arm of a fork. bare: only place, heading and width (enough to see whether it fits).
func _line(g: Gate, turn: int, c: Card, second: bool, early: float, m: int, bare: bool, sway: bool) -> PackedFloat64Array:
	var level := c.level2 if second else c.level; var far := minf(1.0, maxf(0.0, (g.s - 120) / 60)); var hi := g.b > 0 or not level.is_empty()
	var L := c.L2 if second and c.L2 > 0 else c.L; var k := maxi(6, int(floorf(L / 1.5 + 0.5)))          # far from home pieces are a little wider
	var sw := 0.0
	if sway and c.fork.is_empty(): _trig(2.4 * g.seg + _sway); sw = 0.34 * _s
	var q := _bend(g.a, turn, L, k, early, sw); var us: PackedFloat64Array = q[0]; var hs: PackedFloat64Array = q[1]; var xs: PackedFloat64Array = q[2]; var zs: PackedFloat64Array = q[3]; var qs: PackedFloat64Array = q[4]
	var o := PackedFloat64Array(); o.resize((k + 1) * N); o.fill(0.0); var by := -1.0 * m if second else 1.0 * m; var end := c.out2 if second else c.out; var r1 := (2.1 if hi else maxf(2.25, 2.75 - 0.004 * g.s)) * c.wide; var wl := c.walls[0 if m > 0 else 1]; var wr := c.walls[1 if m > 0 else 0]
	for i in k + 1:
		var u := us[i]; var b := i * N; o[b] = g.x + xs[i]; o[b + 1] = g.z - zs[i]; o[b + 2] = hs[i]; o[b + 3] = g.w + (W0 - g.w) * _smooth(u) + (c.w + 1.2 * far - W0) * qs[i]; o[b + 4] = u; o[b + 5] = g.s + u * L; _trig(hs[i]); o[b + 12] = _c; o[b + 13] = _s; o[b + 11] = g.b
		if bare: continue
		o[b + 6] = _through(g.rv, c.river, by, 3.0 * by * end, u); o[b + 8] = g.lv + (-2.6 * by * end - g.lv) * _smooth(u); o[b + 7] = -2.0 if c.dry and u > c.dry[0] and u < c.dry[1] else g.rw + (r1 - g.rw) * _smooth(u * 1.6); o[b + 9] = wl * qs[i]; o[b + 10] = wr * qs[i]
		if level:
			var f := level[1]
			for j in range(0, level.size() - 2, 2): if u >= level[j]: f = level[j + 1] + (level[j + 3] - level[j + 1]) * minf((u - level[j]) / (level[j + 2] - level[j]), 1.0)
			o[b + 11] = f
	return o
func _end(p: PackedFloat64Array, seg: int) -> Gate:
	var e := p.size() - N; var g := Gate.new(); g.x = p[e]; g.z = p[e + 1]; g.a = floorf(p[e + 2] * 16777216.0 + 0.5) / 16777216.0; g.w = p[e + 3]; g.s = p[e + 5]; g.rv = p[e + 6]; g.rw = p[e + 7]; g.lv = p[e + 8]; g.b = int(floorf(p[e + 11] + 0.5)); g.seg = seg; return g
func _arms(g: Gate, c: Card, turn: int, m: int, bare: bool, sway: bool) -> Array[PackedFloat64Array]:          # the line of a card, or the two lines of a fork
	if c.fork.is_empty(): return [_line(g, turn, c, false, 1.0, m, bare, sway)]
	return [_line(g, turn + c.fork[0] * m, c, false, 0.62, m, bare, sway), _line(g, turn + c.fork[1] * m, c, true, 0.62, m, bare, sway)]

# ------------------------------------------------------------------ every mouth keeps a free way north
func _stamped() -> void:
	if _stamp == _lines.size(): return
	_stamp = _lines.size(); _cache = {}; _P = Nodes.new(); _plast = []; _pline = []
	for i in _lines.size(): _P.take(_lines[i], 0, _lines[i].size() / N, 2); _plast.append(_P.x.size() - 1); _pline.resize(_P.x.size()); for j in range(_plast[i - 1] + 1 if i else 0, _P.x.size()): _pline[j] = i
	_P.boxed()
## How far along the valleys from the far end of line seg back to every node of every line.
func _far(seg: int) -> PackedFloat64Array:
	_stamped()
	if _cache.has(seg): return _cache[seg]
	var home_way := _up[seg]; var o := PackedFloat64Array(); o.resize(_P.x.size()); var e: float = _lines[seg][_lines[seg].size() - N + 5]; var j := 0
	for i in _lines.size():
		var root := -1; var k := i
		while not (home_way >> k) & 1: root = k; k = _par[k]          # where the way to line i leaves the way home
		var leave: float = _lines[root][5] if root >= 0 else 0.0
		while j <= _plast[i]: o[j] = e - _P.s[j] if root < 0 else e - leave + _P.s[j] - leave; j += 1
	_cache[seg] = o; return o
static func _add(a: PackedFloat64Array, v: float) -> PackedFloat64Array:
	var o := a.duplicate()
	for i in o.size(): o[i] += v
	return o
## Nodes t (st: way from the common mouth), nodes P (sp: way to them). Is there room for a ridge between any two floors? More if one lies south of the other.
static func _apart(t: Nodes, st: PackedFloat64Array, P: Nodes, sp: PackedFloat64Array, slack: float) -> bool:
	var A := t.box; var B := P.box; var tn := t.x.size(); var pn := P.x.size()
	for a in range(0, A.size(), 5):
		var x0 := A[a]; var x1 := A[a + 1]; var z0 := A[a + 2]; var z1 := A[a + 3]; var tw := A[a + 4] + RIDGE + 5.01; var i0 := a / 5 * 8; var i1 := mini(i0 + 8, tn)
		for b in range(0, B.size(), 5):
			var need := tw + B[b + 4]
			if B[b + 2] - z1 > need or z0 - B[b + 3] > need or B[b] - x1 > need or x0 - B[b + 1] > need: continue
			var gx := maxf(0.0, maxf(B[b] - x1, x0 - B[b + 1])); var gz := maxf(0.0, maxf(B[b + 2] - z1, z0 - B[b + 3])); need *= need
			if gx * gx + gz * gz > need: continue
			var j0 := b / 5 * 8; var j1 := mini(j0 + 8, pn)
			for i in range(i0, i1):
				var x := t.x[i]; var z := t.z[i]; var w := t.w[i]; var s := st[i]
				for j in range(j0, j1):
					var dx := x - P.x[j]; var dz := z - P.z[j]; var q := dx * dx + dz * dz
					if q > need: continue
					var d := sqrt(q) + 1e-6
					if d < minf(w + P.w[j] + RIDGE + 5 * absf(dz) / d, 0.54 * (s + sp[j])) - slack: return false
	return true
func _open(p: PackedFloat64Array, from: int) -> bool:          # may a floor lie along p, seen from the owned land?
	var n := p.size()
	for b in range(0, n, N): if absf(p[b]) >= WEST or p[b + 1] <= NORTH: return false
	for b in range(from * N, n, N):
		if p[b + 1] + 16.0 < _minz: continue          # north of everything
		for f: float in [-0.85, -0.4, 0.0, 0.4, 0.85]: var v := f * p[b + 3]; if own[_cell(p[b] + v * p[b + 12], p[b + 1] + v * p[b + 13])] >= 0: return false
	return true
static func _long(q: PackedFloat64Array) -> Nodes:          # what a kept way needs for itself: its bends, then straight north to the rim of the world. Its shape belongs to the place, not to the mouth, so what is left of it after one more card is still the same way
	var o := Nodes.new().take(q, 1, q.size() / N, 2); var e := q.size() - N; var x := q[e]; var z := q[e + 1]; var s := q[e + 5]; var stop := maxf(5.0, z - NORTH + 25); var k := 4.5
	while k < stop: o.x.append(x); o.z.append(z - k); o.s.append(s + k); o.w.append(PLAIN.w + 1.2 * minf(maxf((s + k - 120) / 60, 0.0), 1.0)); k += 4.5
	return o.boxed()
static func _snap(a: float) -> float: return 0.0 if absf(a) < 12 else a
func _along(g: Gate, ts: PackedInt32Array, bare: bool) -> PackedFloat64Array:          # the nodes of a plain valley that takes these turns from mouth g
	var o := PackedFloat64Array(); var h := g
	for t in ts: var p := _line(h, t, PLAIN, false, 1.0, 1, bare, false); h = _end(p, g.seg); h.b = g.b; o.append_array(p.slice(N))
	return o
## A free way north from mouth g: the turns it takes. clear: [nodes, way to them] it must keep a distance from; rest: what is left of the old way. _found: its nodes.
var _found: Nodes
func _way(g: Gate, clear: Array, rest: PackedInt32Array, slack: float) -> PackedInt32Array:
	var deg := g.a / RAD
	for i in range(-1 if rest else 0, LEADS.size()):
		var lead: PackedInt32Array = rest if i < 0 else PackedInt32Array(LEADS[i]); var a := deg; var ts := PackedInt32Array(); var sl := slack if i < 0 else 0.0
		for k in 4:
			var t := 0
			if k < lead.size(): t = lead[k]
			else:
				var best := INF
				for q in TURNS: if absf(a + q) < best: best = absf(a + q); t = q
			a = _snap(a + t); ts.append(t)
		if absf(_snap(deg + ts[0])) > 80.001 or absf(_snap(_snap(deg + ts[0]) + ts[1])) > 80.001: continue
		var p := _along(g, ts, true)
		if absf(p[p.size() - N + 2]) > 1e-6 or not _open(p, p.size() / N / 3): continue
		var t := _long(p); var st := _add(t.s, -g.s); var ok := true
		for c: Array in clear: if not _apart(t, st, c[0], c[1], sl): ok = false; break
		if ok: _found = t; return ts
	return []
func _fit(gate: int, c: Card, turn: int, m: int) -> Fit:          # null, or the ways all mouths would have afterwards
	var g := gates[gate]; var far := _far(g.seg); var key := [gate, turn, c.L, c.L2, c.w, c.fork, m if c.fork else 0, c.level.is_empty(), c.hang]
	if not _cache.has(key):
		var f := _fits(g, gate, c, turn, m, far, false)
		if not f and c.fork.is_empty() and turn == g.turns[0] and c.L == PLAIN.L and c.w <= PLAIN.w: f = _fits(g, gate, c, turn, m, far, true)
		_cache[key] = f
	return _cache[key]
func _fits(g: Gate, gate: int, c: Card, turn: int, m: int, far: PackedFloat64Array, keep: bool) -> Fit:          # keep: the card follows the kept way exactly (no swing of its own). Then only what was true before has to be true again
	if c.fork and mouths().size() >= MOUTHS: return null
	var ps := _arms(g, c, turn, m, true, not keep); var sl := 1.5 if keep else 0.0
	for p in ps:
		var n := p.size() / N
		if absf(p[(n - 1) * N + 2]) > FAN or not _open(p, n / 2 if c.fork else n / 3): return null
		var t := Nodes.new().take(p, n / 2, n).boxed()
		if not _apart(t, _add(t.s, -g.s), _P, far, sl): return null
	var fit := Fit.new(); fit.sway = not keep; var old: Array[int] = []; var done := []
	for i in gates.size(): if gates[i].open and i != gate: old.append(i)
	for q in old.size():          # the other mouths: is the way they keep still free? otherwise look for another one
		var i := old[q]; var x := gates[i]; var f := _far(x.seg); var clear := []; var ok := true; var t := x.long; var st := _add(t.s, -x.s)
		for p in ps: var o := Nodes.new().take(p, 2, p.size() / N).boxed(); clear.append([o, _add(_add(o.s, -g.s), f[_plast[g.seg]])])
		for k: Array in clear: if not _apart(t, st, k[0], k[1], sl): ok = false; break
		if not ok:
			clear.append([_P, f])
			for y: Array in done: clear.append([y[1], _add(y[2], _far(y[0].seg)[_plast[x.seg]])])
			for j in range(q + 1, old.size()): var y := gates[old[j]]; clear.append([y.long, _add(_add(y.long.s, -y.s), _far(y.seg)[_plast[x.seg]])])
			var ts := _way(x, clear, [], 0.0)
			if ts.is_empty(): return null
			fit.old[i] = ts; t = _found; st = _add(t.s, -x.s)
		done.append([x, t, st])
	var n_old := done.size()
	for k in ps.size():
		var n := _end(ps[k], _lines.size() + k); var L := n.s - g.s; var clear := [[_P, _add(far, L)]]
		for j in ps.size():
			var o := Nodes.new().take(ps[j], 1, ps[j].size() / N - 3).boxed(); var sp := PackedFloat64Array()
			for s in o.s: sp.append(absf(n.s - s) if j == k else L + s - g.s)
			clear.append([o, sp])
		for j in done.size(): var y: Array = done[j]; clear.append([y[1], _add(_add(y[2], L), far[_plast[y[0].seg]] if j < n_old else y[0].s - g.s)])
		var ts := _way(n, clear, g.turns.slice(1) if keep else PackedInt32Array(), sl)
		if ts.is_empty(): return null
		fit.new.append(ts); done.append([n, _found, _add(_found.s, -n.s)])
	return fit if c.hang < 0 or _hangs(gate, ps[0], fit, c.hang) else null
## Where a shelf with a lake may hang, the wanted place first: further along the wall, on the other side, at last a smaller lake nearer to the floor. Place k of 28: [side, u, distance of the lake from the floor, half its width,
## the lake and the pool (ax, az, bx, bz), the hexagons it needs].
static func _hook(p: PackedFloat64Array, side: int, u: float, k: int) -> Array:
	var small := k > 13; var sd := side if k % 14 < 7 else -side; u += [0.0, -0.1, 0.1, -0.2, 0.2, -0.3, 0.3][k % 7]; var back := 4.4 if small else 6.6; var x := _node(p, u, 0); var z := _node(p, u, 1); var w := _node(p, u, 3); var cs := _node(p, u, 12); var sn := _node(p, u, 13)
	var a := sd * (w + back); var b := sd * (w - 2.0); var ax := x + a * cs; var az := z + a * sn; var bx := x + b * cs; var bz := z + b * sn; var v := PackedInt32Array(); var was := -1
	for i in 33:
		var c := _cell(ax + (bx - ax) * (i / 32.0), az + (bz - az) * (i / 32.0))
		if c == was: continue
		was = c; if not c in v: v.append(c)
		for d in 6: var q := c + OFF[(c & 1) * 6 + d]; if not q in v: v.append(q)
	return [sd, u, back, 2.0 if small else 2.9, PackedFloat64Array([ax, az, bx, bz]), v]
func _hangs(gate: int, p: PackedFloat64Array, fit: Fit, at: float) -> bool:          # would one of these places be free if this card were laid? Asked of the land as it would be then
	var n := _lines.size(); var open: Array[Gate] = []; var all := [[-1, _south]]; var e := _end(p, n); e.way = p.slice(p.size() - N); e.way.append_array(_along(e, fit.new[0], true)); var ready := false
	for i in n: all.append([i, _lines[i]])
	all.append([n, p])
	for i in gates.size():
		if not gates[i].open or i == gate: continue
		var g := gates[i]
		if fit.old.has(i): g = g.clone(); var l := _lines[g.seg]; g.way = l.slice(l.size() - N); g.way.append_array(_along(g, fit.old[i], true))
		open.append(g)
	open.append(e)
	for g in open: all.append([1000 + g.seg, g.way])
	for k in 28:
		var v: PackedInt32Array = _hook(p, 1, at, k)[5]; var ok := true
		for i in v: if own[i] >= 0: ok = false; break
		if not ok: continue
		if not ready:
			var x0 := INF; var x1 := -INF; var z0 := INF; var z1 := -INF; ready = true
			for b in range(0, p.size(), N): x0 = minf(x0, p[b]); x1 = maxf(x1, p[b]); z0 = minf(z0, p[b + 1]); z1 = maxf(z1, p[b + 1])
			_up.append(_up[gates[gate].seg] | (1 << n)); _gather(x0 - 20, x1 + 20, z0 - 20, z1 + 20, all); _up.resize(n)
		for i in v: if _nearest(_fx(i), _fz(i)) != n or _barred(i, open, n, 0.0): ok = false; break
		if ok: return true
	return false
func _nearest(x: float, z: float) -> int:          # the line whose floor is nearest, among those of _gather()
	var raw := 1e9; var o := -1
	for k in _hx.size():
		var a := x - _hx[k]; var b := z - _hz[k]; var lim := raw + _hr[k]
		if lim < 0.0 or a * a + b * b > lim * lim: continue
		for j in range(_h0[k], _h0[k + 1]):
			var t := minf(maxf(((x - _ax[j]) * _dx[j] + (z - _az[j]) * _dz[j]) * _iv[j], 0.0), 1.0); var px := x - _ax[j] - t * _dx[j]; var pz := z - _az[j] - t * _dz[j]; var d := sqrt(px * px + pz * pz) - _aw[j] - _dw[j] * t
			if d < raw: raw = d; o = _no[_hs[k]]
	return o
func _barred(i: int, open: Array[Gate], line: int, raw: float) -> bool:          # the land before every mouth stays free, and no landform takes a hexagon of a way that a mouth keeps
	if line >= 1000 and raw < 1.5: return true
	var x := _fx(i); var z := _fz(i)
	for g in open:
		if not g.open: continue
		_trig(g.a); var dx := x - g.x; var dz := z - g.z; var t := dx * _s - dz * _c
		if t > -0.1 and t < 13 and absf(dx * _c + dz * _s) < W0 + 4: return true
		if g.way: var e := g.way.size() - N; if z < g.way[e + 1] and absf(x - g.way[e]) < PLAIN.w + 2.7: return true
	return false

# ------------------------------------------------------------------ the rule that gives every hexagon its height
# What _rule() found, by hexagon: distance beyond the floor, line (-1 south of home, 1000 and more: the way a mouth keeps), u along, v across, distance beyond the river (9 far), level above the floor, floor level
var f_raw: PackedFloat64Array = []; var f_line: PackedInt32Array = []; var f_u: PackedFloat64Array = []; var f_v: PackedFloat64Array = []; var f_rd: PackedFloat64Array = []; var f_L: PackedInt32Array = []; var f_base: PackedInt32Array = []
var _fl: PackedByteArray = []             # is it floor? 0 not looked at, 1 no, 2 yes
var _ax: PackedFloat64Array = []; var _az: PackedFloat64Array = []; var _dx: PackedFloat64Array = []; var _dz: PackedFloat64Array = []; var _iv: PackedFloat64Array = []; var _aw: PackedFloat64Array = []; var _dw: PackedFloat64Array = []; var _at: PackedInt32Array = []          # all pieces of line near by
var _hx: PackedFloat64Array = []; var _hz: PackedFloat64Array = []; var _hr: PackedFloat64Array = []; var _h0: PackedInt32Array = []; var _hs: PackedInt32Array = []          # and a circle round every four of them
var _strand: Array[PackedFloat64Array] = []; var _no: PackedInt32Array = []; var _kin: PackedByteArray = []; var _alone: PackedByteArray = []
func _gather(x0: float, x1: float, z0: float, z1: float, only: Array) -> void:          # the lines near a place; only: just these
	_ax = []; _az = []; _dx = []; _dz = []; _iv = []; _aw = []; _dw = []; _at = []; _hx = []; _hz = []; _hr = []; _h0 = []; _hs = []; _strand = []; _no = []; _kin = []; _alone = []; var all := only
	if only.is_empty():
		all = [[-1, _south]]
		for i in _lines.size(): all.append([i, _lines[i]])
		for g in gates: if g.open and g.way: all.append([1000 + g.seg, g.way])
	for q: Array in all:
		var p: PackedFloat64Array = q[1]; var n := p.size() / N; var k := _strand.size(); var some := false
		for i in range(0, n - 1, 4):
			var e := mini(i + 4, n - 1); var x := (p[i * N] + p[e * N]) * 0.5; var z := (p[i * N + 1] + p[e * N + 1]) * 0.5; var r := 0.0; var w := 0.0
			for j in range(i, e + 1): var a := p[j * N] - x; var b := p[j * N + 1] - z; r = maxf(r, a * a + b * b); w = maxf(w, p[j * N + 3])
			r = sqrt(r) + w + 1e-6; var m := r + 30.0
			if x + m < x0 or x - m > x1 or z + m < z0 or z - m > z1: continue
			some = true; _hx.append(x); _hz.append(z); _hr.append(r); _h0.append(_ax.size()); _hs.append(k)
			for j in range(i, e): var a := j * N; var dx := p[a + N] - p[a]; var dz := p[a + N + 1] - p[a + 1]; _ax.append(p[a]); _az.append(p[a + 1]); _dx.append(dx); _dz.append(dz); _iv.append(1.0 / (dx * dx + dz * dz)); _aw.append(p[a + 3]); _dw.append(p[a + N + 3] - p[a + 3]); _at.append(a)
		if some: _strand.append(p); _no.append(q[0])
	_h0.append(_ax.size()); var K := _strand.size(); _kin.resize(K * K); _alone.resize(K)
	for a in K:
		var one := 1
		for b in K:
			var i := _no[a]; var j := _no[b]; var kin := i == j or i < 0 or j < 0
			if not kin: kin = (j < 1000 and (_up[i % 1000] >> j) & 1 == 1) or (i < 1000 and (_up[j % 1000] >> i) & 1 == 1)
			_kin[a * K + b] = int(kin); if not kin: one = 0
		_alone[a] = one
func _floor(x: float, z: float, below: float) -> bool:          # does any floor come nearer than that?
	for k in _hx.size():
		var a := x - _hx[k]; var b := z - _hz[k]; var q := _hr[k] + below
		if q <= 0.0 or a * a + b * b > q * q: continue
		for j in range(_h0[k], _h0[k + 1]):
			var t := minf(maxf(((x - _ax[j]) * _dx[j] + (z - _az[j]) * _dz[j]) * _iv[j], 0.0), 1.0); var px := x - _ax[j] - t * _dx[j]; var pz := z - _az[j] - t * _dz[j]
			if sqrt(px * px + pz * pz) - _aw[j] - _dw[j] * t < below: return true
	return false
func _rule(ids: PackedInt32Array) -> void:          # ids from north to south
	if f_raw.is_empty(): f_raw.resize(NN); f_u.resize(NN); f_v.resize(NN); f_rd.resize(NN); f_line.resize(NN); f_L.resize(NN); f_base.resize(NN)
	_fl = []; _fl.resize(NN); _fl.fill(0); var x0 := INF; var x1 := -INF
	for i in ids: var x := _fx(i); x0 = minf(x0, x); x1 = maxf(x1, x); f_rd[i] = 9.0
	_gather(x0, x1, _fz(ids[0]) - 1, _fz(ids[ids.size() - 1]) + 1, [])
	var K := _strand.size(); var H := _hx.size(); var near := 0
	for j in _ax.size():          # the river: only hexagons at its edge or in it matter
		var p := _strand[_hs[near]]
		while _h0[near + 1] <= j: near += 1; p = _strand[_hs[near]]
		var a := _at[j]; var b := a + N; var ax := p[a] + p[a + 6] * p[a + 12]; var az := p[a + 1] + p[a + 6] * p[a + 13]; var dx := p[b] + p[b + 6] * p[b + 12] - ax; var dz := p[b + 1] + p[b + 6] * p[b + 13] - az; var wa := p[a + 7]; var dw := p[b + 7] - wa; var iv := 1.0 / (dx * dx + dz * dz); var m := maxf(wa, p[b + 7]) + 0.8
		if m <= 0.0: continue
		var c1 := mini(NC - 1, int(floorf((maxf(ax, ax + dx) + m) / 1.5)) - C0)
		for c in range(maxi(0, int(ceilf((minf(ax, ax + dx) - m) / 1.5)) - C0), c1 + 1):
			var x := 1.5 * (c + C0); var o := 0.5 * (c & 1); var r1 := mini(NR - 1, int(floorf((maxf(az, az + dz) + m) / S3 - o)) - R0)
			for r in range(maxi(0, int(ceilf((minf(az, az + dz) - m) / S3 - o)) - R0), r1 + 1):
				var z := S3 * (r + R0 + o); var t := minf(maxf(((x - ax) * dx + (z - az) * dz) * iv, 0.0), 1.0); var px := x - ax - t * dx; var pz := z - az - t * dz; var d := sqrt(px * px + pz * pz) - wa - dw * t; var i := r * NC + c
				if d < f_rd[i]: f_rd[i] = d
	near = 0
	for i in ids:
		var c := i & 511; var r := i >> 9; var x := 1.5 * (c + C0); var z := S3 * (r + R0 + 0.5 * (i & 1)); var raw := 1e9; var bj := 0; var bt := 0.0
		for q in range(-1, H):          # the nearest floor; first where the last hexagon had it
			var k := near if q < 0 else q; var a := x - _hx[k]; var b := z - _hz[k]; var lim := raw + _hr[k]
			if q == near or lim < 0.0 or a * a + b * b > lim * lim: continue
			for j in range(_h0[k], _h0[k + 1]):
				var t := minf(maxf(((x - _ax[j]) * _dx[j] + (z - _az[j]) * _dz[j]) * _iv[j], 0.0), 1.0); var px := x - _ax[j] - t * _dx[j]; var pz := z - _az[j] - t * _dz[j]; var d := sqrt(px * px + pz * pz) - _aw[j] - _dw[j] * t
				if d < raw or (d == raw and j < bj): raw = d; bj = j; bt = t; near = k
		var s := _hs[near]; var p := _strand[s]; var a := _at[bj]; var n := a + N; var side := (x - (p[a] + (p[n] - p[a]) * bt)) * (p[a + 12] + (p[n + 12] - p[a + 12]) * bt) + (z - (p[a + 1] + (p[n + 1] - p[a + 1]) * bt)) * (p[a + 13] + (p[n + 13] - p[a + 13]) * bt)
		f_raw[i] = raw; f_line[i] = _no[s]; f_u[i] = p[a + 4] + (p[n + 4] - p[a + 4]) * bt; f_v[i] = side; _fl[i] = 2 if raw < -0.6 else 1
		var e := raw + 1.7 * (_wa[c].dot(_wc[r]) + _wb[c].dot(_wd[r])) * minf(maxf((raw + 3) * 0.25, 0.0), 1.0)          # slow waves push the walls in and out
		if e > 0 and not _alone[s]:          # the nearest valley that is neither this one nor in line with it: between the two a real crest stands in the middle
			var e2 := 26.0 - raw
			for k in H:
				if _kin[s * K + _hs[k]]: continue
				var gx := x - _hx[k]; var gz := z - _hz[k]; var lim := e2 + _hr[k]
				if lim < 0.0 or gx * gx + gz * gz > lim * lim: continue
				for j in range(_h0[k], _h0[k + 1]): var t := minf(maxf(((x - _ax[j]) * _dx[j] + (z - _az[j]) * _dz[j]) * _iv[j], 0.0), 1.0); var px := x - _ax[j] - t * _dx[j]; var pz := z - _az[j] - t * _dz[j]; e2 = minf(e2, sqrt(px * px + pz * pz) - _aw[j] - _dw[j] * t)
			var gap := raw + e2
			if gap > 3 and e2 < 26.0 - raw: e *= minf(maxf(26.0 / maxf(gap, 0.1), 1.0), 2.4)
		e = e - maxf(0.0, z - 10) * 0.6          # the ridges come down towards the player
		var L := 0
		if e >= -0.8:
			var steep := 0.60 * _noise(1, i) + 0.62 * (p[a + 10] + (p[n + 10] - p[a + 10]) * bt if side > 0 else p[a + 9] + (p[n + 9] - p[a + 9]) * bt); var w := 0 if steep < -0.34 else 6 if steep < 0 else 12 if steep < 0.36 else 18; L = 1 if e >= 0 else 0
			for k in range(1, 6):
				var from := WALLS_A[w + k]
				if e < from - 2.6: break
				if e >= from + 2.6 or e >= from + 1.5 * _noise(2 + k, i): L = WALLS_L[w + k]
		if L == 0 and raw < -1.6 and _noise(9, i) > 0.80: L = 1          # low swells in the meadow
		if L > 2:          # the sight rule: south of a floor the land rises slowly
			for k in range(1, 8):
				var v := i - NC * k; var fl := _fl[v]
				if own[v] >= 0: fl = 1 + flo[v]
				elif fl == 0: fl = 2 if _floor(x, S3 * (r - k + R0 + 0.5 * (i & 1)), -0.6) else 1; _fl[v] = fl
				if fl == 2: L = LOW[k * 17 + L]; break
		var base := p[a + 11] + (p[n + 11] - p[a + 11]) * bt; f_base[i] = int(base) if base == floorf(base) else int(floorf(base + 0.5 + 0.26 * _noise(8, i)))
		if raw >= 6: f_rd[i] = 9.0
		if f_rd[i] < 0: L = -2 if f_rd[i] < -1.15 else -1
		f_L[i] = L

# ------------------------------------------------------------------ growing
var _zone: PackedByteArray = []           # 1 free land near the new floor, 2 owned land beside it
var _ids: PackedInt32Array = []           # the ones
var gL: PackedInt32Array = []; var gK: PackedByteArray = []; var gOwn: PackedByteArray = []          # what the brushes write: level above the floor, kind, wanted
var _p: PackedFloat64Array = []; var _p2: PackedFloat64Array = []; var _m := 1; var _px := 0.0; var _pz := 0.0; var _b: PackedInt32Array = []; var _bd: PackedFloat64Array = []; var _bt: PackedFloat64Array = []
static func _put_in(v: float, lo: float, hi: float) -> int: return int(floorf(minf(maxf(v, lo), hi) + 0.5))
static func _node(p: PackedFloat64Array, u: float, c: int) -> float: var n := p.size() / N; var i := u * (n - 1); var k := mini(int(i), n - 2); return p[k * N + c] + (p[k * N + N + c] - p[k * N + c]) * (i - k)
func _on(p: PackedFloat64Array, u: float, c: int) -> int: var v := _node(p, u, c); return _cell(_node(p, u, 0) + v * _node(p, u, 12), _node(p, u, 1) + v * _node(p, u, 13))          # the hexagon under the river (6) or the lane (8)
## Carries a difference into the hexagons beside it, ring by ring: the mean of what is known, a little weaker each time. D: known at rim.
static func _fade(D: PackedFloat64Array, rim: PackedInt32Array, free: PackedByteArray) -> PackedFloat64Array:
	var know := PackedByteArray(); know.resize(NN); know.fill(0); var front := rim
	for i in rim: know[i] = 1
	for q in FADE:
		var next := PackedInt32Array()
		for i in front:
			var o := (i & 1) * 6
			for d in 6: var v := i + OFF[o + d]; if free[v] == 1 and know[v] == 0: know[v] = 2; next.append(v)
		var t := PackedFloat64Array()
		for i in next:
			var o := (i & 1) * 6; var a := 0.0; var n := 0
			for d in 6: var v := i + OFF[o + d]; if know[v] == 1: a += D[v]; n += 1
			t.append(a / n * q)
		for k in next.size(): D[next[k]] = t[k]; know[next[k]] = 1
		front = next
	return D
## No hexagon alone, long smooth outlines; what is still smaller than `least` hexagons becomes its surroundings. mark: 1 where L may change (the same as ids).
static func _tidy(L: PackedInt32Array, ids: PackedInt32Array, mark: PackedByteArray, times: int, least: int) -> PackedInt32Array:
	var ln := PackedInt32Array(); ln.resize(6)
	for _i in times:
		var who := PackedInt32Array(); var what := PackedInt32Array()
		for i in ids:
			var l := L[i]
			if l < 0: continue
			var o := (i & 1) * 6; var same := 0
			for d in 6: var q := L[i + OFF[o + d]]; ln[d] = q; if q == l: same += 1
			if same > 1: continue
			var most := 0; var b := 0
			for d in 6:
				var n := 0; var q := ln[d]
				for e in 6: if ln[e] == q: n += 1
				if n > most: most = n; b = q
				if n > 3: break
			if b >= 0 and most > 2: who.append(i); what.append(b)
		if who.is_empty(): break
		for k in who.size(): L[who[k]] = what[k]
	var seen := PackedByteArray(); seen.resize(NN); seen.fill(0); var who := PackedInt32Array(); var what := PackedInt32Array(); var count := PackedInt32Array(); count.resize(32)
	for i in ids:
		var h := L[i]
		if h < 0 or seen[i]: continue
		var g := PackedInt32Array([i]); var k := 0; var whole := true; seen[i] = 1; count.fill(0); var some := false
		while k < g.size():
			var a := g[k]; k += 1; var o := (a & 1) * 6
			for d in 6:
				var v := a + OFF[o + d]; var l := L[v]
				if l == h:
					if mark[v] != 1: whole = false
					elif seen[v] == 0: seen[v] = 1; g.append(v)
				elif l >= 0: count[l] += 1; some = true
		if not whole or not some or g.size() >= least: continue
		var best := -1
		for l in 32: if count[l] > 0 and (best < 0 or count[l] > count[best] or (count[l] == count[best] and absi(l - h) < absi(best - h))): best = l
		for v in g: who.append(v); what.append(best)
	for k in who.size(): L[who[k]] = what[k]
	return L
func _grow(segs: PackedInt32Array, c: Card, m: int, claim: float) -> void:
	var ps: Array[PackedFloat64Array] = []; var only := []; var x0 := INF; var x1 := -INF; var z0 := INF; var z1 := -INF; var is_home := c.role == "home"
	for i in segs: ps.append(_lines[i]); only.append([i, _lines[i]]); for j in range(0, _lines[i].size(), N): x0 = minf(x0, _lines[i][j]); x1 = maxf(x1, _lines[i][j]); z0 = minf(z0, _lines[i][j + 1]); z1 = maxf(z1, _lines[i][j + 1])
	x0 -= 34; x1 += 34; z0 -= 34; z1 += 34; _gather(x0, x1, z0, z1, only)
	var r0 := maxi(8, int(floorf(z0 / S3)) - R0); var r1 := mini(NR - 2, int(floorf(z1 / S3)) - R0 + 2); var c0 := maxi(2, int(floorf(x0 / 1.5)) - C0); var c1 := mini(NC - 2, int(floorf(x1 / 1.5)) - C0 + 2)
	_zone = []; _zone.resize(NN); _zone.fill(0); _ids = []; var ids := PackedInt32Array(); var rim := PackedInt32Array(); var none := _zone.duplicate()
	for r in range(r0, r1):
		for q in range(c0, c1):
			var i := r * NC + q
			if _floor(1.5 * (q + C0), S3 * (r + R0 + 0.5 * (q & 1)), ZONE): _zone[i] = 1 if own[i] < 0 else 3
	for r in range(r0, r1):
		for i in range(r * NC + c0, r * NC + c1):
			var k := _zone[i]
			if k == 0: continue
			if k == 1: ids.append(i); _ids.append(i); continue
			var o := (i & 1) * 6
			for d in 6: if _zone[i + OFF[o + d]] == 1: ids.append(i); rim.append(i); _zone[i] = 2; break
	_rule(ids)
	# what the card wants
	var first_line := segs[0]; var last_line := segs[segs.size() - 1]; _p = ps[0]; _p2 = ps[ps.size() - 1]; _m = m; gL = f_L.duplicate(); gK = none.duplicate(); gOwn = none.duplicate(); _still = none.duplicate(); _firm = none.duplicate(); _spill = []
	for i in _ids:
		var l := f_line[i]
		if l < first_line or l > last_line: continue
		var raw := f_raw[i]
		if raw < claim - 2.1 or (raw < claim + 2.1 and raw < claim + 1.2 * _noise(10, i)): gOwn[i] = 1
	if is_home:
		for i in _ids: if _fz(i) >= 17.0: gOwn[i] = 0
	_both = []; _forms(c.name)
	if _both: _p = _both[0]; _m = _both[2]
	if is_home:
		castle = _cell(_node(_p, c.castle[0], 0) + c.castle[1] * m * _node(_p, c.castle[0], 12), _node(_p, c.castle[0], 1) + c.castle[1] * m * _node(_p, c.castle[0], 13)); var x := _fx(castle); var z := _fz(castle); _oval(x, z, 8.6, 8.6, -1, 1.0)
		for k in _b.size(): if _bd[k] < 1: gOwn[_b[k]] = 1
		_table_at(x, z, 5.2, 1)
		if c.rock > 1: _table_at(x, z, 3.7, c.rock, 0, -1, false, TURF)
		_disc(CASTLE, x, z, 1.9)
	# heights above the floor -> true heights; water and green on high land
	var L := lev.duplicate(); var K := none.duplicate(); var B := PackedInt32Array(); B.resize(NN); var D := PackedFloat64Array(); D.resize(NN); D.fill(0.0); var some := false
	for i in _ids:
		var b := f_base[i]; var l := gL[i]; var k := gK[i]
		if l < 0:
			if b > 0: l = b; k = TARN
		else:
			if b >= 2 and l < 2 and k == NONE: k = TURF
			l = mini(16, l + b)
		L[i] = l; K[i] = k
	for i in ids: var b := f_base[i]; var l := f_L[i]; B[i] = (b if b > 0 else l) if l < 0 else mini(16, l + b)
	# the joint: on the floor what the rule said when the owned rim was made, in the walls what really stands there, against what the rule says now; faded out over five hexagons
	for i in rim: if f_L[i] >= 0 and rule[i] >= 0: D[i] = (lev[i] if f_raw[i] > 0.5 else rule[i]) - B[i]; some = some or D[i] != 0
	if some:
		D = _fade(D, rim, _zone)
		for i in _ids:
			var b := f_base[i]
			if D[i] == 0.0 or gL[i] < 0 or _still[i] or absf(D[i]) < 0.6 or (f_raw[i] < -1 and L[i] <= b + 1): continue
			L[i] = mini(16, maxi(b, int(floorf(L[i] + D[i] + 0.5))))
	# what is taken. near: a strip of mist up to four hexagons wide between owned lands too
	var near := none.duplicate(); var more := PackedInt32Array(); var ring := PackedInt32Array(); var new := gOwn
	for i in _ids: near[i] = new[i]
	for i in ids: if _zone[i] == 2: near[i] = 1
	for _k in 2:
		ring = []
		for i in _ids:
			if near[i]: continue
			var o := (i & 1) * 6
			for d in 6: var v := i + OFF[o + d]; if near[v] or own[v] >= 0: ring.append(i); break
		for i in ring: near[i] = 1
		more.append_array(ring)
	for i in more:
		if f_line[i] >= 1000 and f_raw[i] < 3: continue
		var ok := true; var o := (i & 1) * 6
		for d in range(-1, 6):
			var v := i if d < 0 else i + OFF[o + d]
			if _zone[v] == 0: ok = own[v] >= 0
			else:
				var q := (v & 1) * 6
				for e in 6: var w := v + OFF[q + e]; if near[w] == 0 and own[w] < 0: ok = false; break
			if not ok: break
		if ok: new[i] = 1
	for g in gates:          # the land before every open mouth stays free, and the way it keeps
		if not g.open: continue
		_trig(g.a); var sn := _s; var cs := _c; var strip := g.way.size() > 0; var wx := g.way[g.way.size() - N] if strip else 0.0; var wz := g.way[g.way.size() - N + 1] if strip else 0.0
		for i in _ids:
			if new[i] == 0: continue
			var x := _fx(i); var z := _fz(i); var dx := x - g.x; var dz := z - g.z; var t := dx * sn - dz * cs
			if t > -0.1 and t < 13 and absf(dx * cs + dz * sn) < W0 + 4: new[i] = 0
			elif strip and z < wz and absf(x - wx) < PLAIN.w + 2.7: new[i] = 0
	for i in _ids: if new[i] and f_line[i] >= 1000 and f_raw[i] < 1.5: new[i] = 0
	for _k in 2:
		ring = []
		for i in _ids:
			if new[i] == 0: continue
			var o := (i & 1) * 6; var n := 0
			for d in 6: var v := i + OFF[o + d]; if new[v] or own[v] >= 0: n += 1
			if n < 3: ring.append(i)
		for i in ring: new[i] = 0
	# one connected land, beginning at the lane
	var lines := _roads(ps, c, m); var lanes: Array[PackedInt32Array] = []; var n := PackedInt32Array(); var on := none.duplicate()
	for q in lines:
		var l := PackedInt32Array()
		for k in range(0, q.size(), 2): l.append(_cell(q[k], q[k + 1]))
		lanes.append(l)
		for i in l: if new[i] and on[i] == 0: on[i] = 1; n.append(i)
	var at := 0
	while at < n.size():
		var i := n[at]; at += 1; var o := (i & 1) * 6
		for d in 6: var v := i + OFF[o + d]; if new[v] and on[v] == 0: on[v] = 1; n.append(v)
	n.sort(); new = on; gOwn = []; L = _tidy(L, n, new, 3, 6)
	# the river: one unbroken deep channel, open only at the fords and where the road crosses
	var wet := PackedInt32Array(); wet.resize(NN); wet.fill(0); var pin := none.duplicate(); var laned := none.duplicate()
	for i in n: if gL[i] < 0: wet[i] = -2 if f_base[i] > 0 else gL[i]
	for p in ps:
		var q := int(4 * (p[p.size() - N + 5] - p[5]))
		for k in q: var u := k / float(q - 1); if _node(p, u, 7) > 1.2: var i := _on(p, u, 6); if new[i] and wet[i] < 0: wet[i] = -2
	if c.ford >= 0:
		for p in ps:
			var a := int(c.ford * (p.size() / N - 1)) * N; var cs := p[a + 12]; var sn := p[a + 13]; var x := p[a] + p[a + 6] * cs; var z := p[a + 1] + p[a + 6] * sn
			for i in n: if wet[i] < -1: var dx := _fx(i) - x; var dz := _fz(i) - z; if absf(dx * sn - dz * cs) < 1.5 and absf(dx * cs + dz * sn) < 5: wet[i] = -1
	# the lane: whatever the landforms do, a way stays open: two hexagons wide, and never into the walls it winds round
	var lift := none.duplicate()
	for q in lines.size():
		var up: int = c.up[0 if q < ps.size() else 1] if c.part else 0; var line := lines[q]; var e := line.size() / 2 - 1; var k0 := _mid[0] if q < ps.size() else 0; var k1 := _mid[2] if q < ps.size() else e
		for k in e + 1:
			var x := line[k * 2]; var z := line[k * 2 + 1]; var i := lanes[q][k]; var o := (i & 1) * 6; var h := 0
			if up: h = clampi(int((mini(k - k0, k1 - k) * STRIDE - 1.0) / 2.0), 0, up)          # up one step for every two units, and down again
			for d in range(-1, 6): var j := i if d < 0 else i + OFF[o + d]; if new[j] and (d < 0 or K[j] != PIER): var dx := _fx(j) - x; var dz := _fz(j) - z; if dx * dx + dz * dz < (2.1 if _firm[j] else 3.6) and (laned[j] == 0 or h > lift[j]): laned[j] = 1; lift[j] = h
	for i in n:          # a pier the road would run over in a sharp turn steps aside
		if K[i] != PIER or laned[i] == 0: continue
		var to := -1; var best := 25.0; for j in n: var dx := _fx(j) - _fx(i); var dz := _fz(j) - _fz(i); var d := dx * dx + dz * dz; if d < best and new[j] and laned[j] == 0 and K[j] != PIER and wet[j] >= 0: best = d; to = j
		if to >= 0: L[to] = L[i]; K[to] = PIER; _firm[to] = 1
	for i in n: if _firm[i]: pin[i] = 1
	for i in n:
		var b := f_base[i]
		if laned[i]: wet[i] = maxi(wet[i], -1) if lift[i] == 0 else 0; L[i] = b + lift[i]; K[i] = NONE; pin[i] = 1; _firm[i] = 0; _still[i] = 1
		if wet[i] < 0 and K[i] != PIER: L[i] = b if b > 0 else wet[i]; K[i] = (TARN if wet[i] < -1 else BROOK) if b > 0 else NONE; pin[i] = 1
		elif L[i] < 0: L[i] = b
	_chain = []          # and along its middle no step is higher than one level: that is why there is always a road
	for l in lanes:
		var h := -99; var was := -1; var o := PackedInt32Array()
		for i in l:
			if i == was: continue
			was = i
			if new[i] == 0: if own[i] >= 0: h = maxi(lev[i], -1); continue
			if new[i] == 0: continue
			var a := maxi(L[i], -1); var b := a if h == -99 else mini(maxi(a, h - 1), h + 1); o.append(i); h = b
			if b != a: L[i] = b; if b >= 0 and f_base[i] == 0: wet[i] = 0
		_chain.append(o)
	var steep := lanes.size() > 1          # two roads share hexagons where they part and join: what one has set may be too high a step for the other. Only down, until both are content
	while steep:
		steep = false
		for l in lanes:
			for k in range(1, l.size()):
				var x := l[k - 1]; var y := l[k]; if x == y or new[x] == 0 or new[y] == 0: continue
				if maxi(L[x], -1) < maxi(L[y], -1): x = y; y = l[k - 1]
				var h := maxi(L[y], -1) + 1; if L[x] > h: L[x] = h; steep = true; if f_base[x] == 0: wet[x] = 0
	for i in n:          # and the player sees it: whatever rises right south of it does so in steps of three, over which he looks down on the road
		if not laned[i]: continue
		for k in range(1, 6):
			var v := i + k * NC; var h := maxi(L[i], -1) + 3 * k
			if new[v] and not laned[v] and wet[v] == 0 and L[v] > h and not HOLY[K[v]]: L[v] = h; if h < 4 and K[v] == MOOR: K[v] = NONE
	# a stone king stands on seven level hexagons, or there is only a heap of stone
	_kings = []
	for i in n:
		if K[i] != KING: continue
		var o := (i & 1) * 6; var ok := pin[i] == 0
		for d in 6: var v := i + OFF[o + d]; ok = ok and new[v] == 1 and pin[v] == 0
		if not ok: K[i] = ROCKS; continue
		pin[i] = 1; _kings.append(i)
		for d in 6: var v := i + OFF[o + d]; L[v] = L[i]; K[v] = FOOT; pin[v] = 1
	# falling water really falls: from the lake on the shelf straight to the pool, all that is high carries water at the lake's level, and what comes next is the pool
	_fell = []; var course := PackedInt32Array()
	if _spill:
		var top := -1; var was := -1; var h := 0
		for k in 49:
			var i := _cell(_spill[0] + (_spill[2] - _spill[0]) * (k / 32.0), _spill[1] + (_spill[3] - _spill[1]) * (k / 32.0))
			if i == was: continue
			if k == 0:
				h = int(_spill[4]) + f_base[i]
				for v in n: if wet[v] == 0 and (K[v] == TARN or K[v] == FALL): L[v] = h; pin[v] = 1
			was = i
			if new[i] == 0: break
			if L[i] > h - 4 and wet[i] == 0 and laned[i] == 0: L[i] = h; K[i] = FALL if top >= 0 else TARN; pin[i] = 1; top = i; course.append(i); continue
			if wet[i] == 0: wet[i] = -1; L[i] = f_base[i] if f_base[i] > 0 else -1; K[i] = BROOK if f_base[i] > 0 else NONE; pin[i] = 1
			K[top] = FALL; _fell = [top, i]; break
	# between two valleys nobody finds a short cut: where the new rim meets the land of another valley, at least three levels of cliff
	var root := _up[segs[0]]; var cliff := PackedInt32Array()
	for i in n:
		if pin[i]: continue
		var o := (i & 1) * 6; var hi := -99; var lo := 99; var ok := true
		for d in 6: var v := i + OFF[o + d]; if own[v] >= 0 and (root >> arm[v]) & 1 == 0: hi = maxi(hi, lev[v]); lo = mini(lo, lev[v]); ok = ok and absi(lev[v] - L[i]) >= 3
		if hi == -99: continue
		if not ok: L[i] = mini(16, hi + 3) if hi <= 13 else maxi(0, lo - 3)
		cliff.append(i)
	for i in cliff: pin[i] = 1
	# the glades: beside the lane two level places for towers of seven hexagons, where the least has to change
	var got := PackedInt32Array(); var seven := PackedInt32Array(); seven.resize(7)
	for q in ps.size():
		var line := lines[q]; var pn := line.size() / 2
		for sd: int in [-1, 1, -1, 1]:
			var least := 240; var where := -1; var mid := 0
			for off: float in [3.6, 4.6, 5.8]:
				var least2 := 1 << 30; var where2 := -1; var mid2 := 0
				for k in range(maxi(2, int(pn * 0.10)), int(pn * 0.92), 2):
					var a := k * 2; var tx := line[a + 2] - line[a - 2]; var tz := line[a + 3] - line[a - 1]; var tl := sqrt(tx * tx + tz * tz) + 1e-9; var i := _cell(line[a] - sd * off * tz / tl, line[a + 1] + sd * off * tx / tl); var o := (i & 1) * 6; var ok := true; var solid := 0; var walls := 0
					for d in 7:
						var w := i if d == 6 else i + OFF[o + d]
						if new[w] == 0 or wet[w] != 0 or laned[w] or HOLY[K[w]] or (_firm[w] and SOLID[K[w]]): ok = false; break
						seven[d] = L[w]; solid += SOLID[K[w]]
					if not ok: continue
					for d in 7: var w := i if d == 6 else i + OFF[o + d]; if _firm[w]: walls = maxi(walls, L[w] + 1)
					seven.sort(); var h := seven[3]; var cost := 20 * solid + 3 * absi(h - f_base[i])
					if h > f_base[i] + 8: continue
					if walls: h = walls - 1          # the walls of the road stay as high as they are: what lies beside them comes up to them
					for d in 7: cost += 10 * absi(seven[d] - h); if walls and seven[d] > h: ok = false
					if not ok: continue
					for g in got: var dx := _fx(i) - _fx(g); var dz := _fz(i) - _fz(g); if dx * dx + dz * dz < 5.4 * 5.4: cost += 990
					if cost < least2: least2 = cost; where2 = i; mid2 = h
				if least2 < least: least = least2; where = where2; mid = mid2
			if where < 0: continue
			got.append(where); var o := (where & 1) * 6
			for d in 7: var w := where if d == 6 else where + OFF[o + d]; L[w] = mid; K[w] = NONE if SOLID[K[w]] else K[w]; K[w] = MOOR if K[w] == NONE and mid > 3 else K[w]; pin[w] = 1
	var loose := PackedInt32Array(); var may := none.duplicate()
	for i in n: if pin[i] == 0: loose.append(i); may[i] = 1
	L = _tidy(L, loose, may, 2, 6)
	if _fell:          # the lake runs out nowhere else: its shore toward lower ground is grass
		var h := L[_fell[0]]; var dry := PackedInt32Array()
		for i in n:
			if K[i] != TARN or wet[i] != 0 or L[i] != h or i in course: continue
			for d in 6:
				var v := i + OFF[(i & 1) * 6 + d]
				if new[v] == 0 and own[v] < 0: continue
				var l := L[v] if new[v] else lev[v]
				if l >= 0 and l < h and not (K[v] if new[v] else kind[v]) in [TARN, FALL, BROOK]: dry.append(i); break
		for i in dry: K[i] = TURF
	# and now it is land
	var no := names.size()
	for i in n:
		var l := L[i]; var k := K[i]; var b := f_base[i]
		if l < 0 or (k == FOREST and l > 6): k = NONE
		if k == NONE and b >= 2 and l <= b + 1 and l >= 2: k = TURF
		if (k == TURF and l < 2) or (k == MOOR and l < 4): k = NONE
		rule[i] = -1 if f_L[i] < 0 else _put_in(B[i] + D[i], 0, 16); lev[i] = l; sight[i] = l; kind[i] = k; own[i] = no; var q := f_line[i]; arm[i] = q if q >= first_line and q <= last_line else first_line; flo[i] = 1 if f_raw[i] < -0.6 else 0; out[i] = 0; outk[i] = 0; _minz = minf(_minz, _fz(i))
	names.append(c.name); last = Piece.new(); last.card = c.name; last.index = no; last.cells = n
	if c.road: _seal(n, lanes, laned, ps.size())
	if c.part: _parts(lanes)
	if c.name == "Crystal Gorge": _show(n)

## Of the crystals in a gorge the player sees at least half: what is hidden behind the land south of it and too much goes.
func _show(n: PackedInt32Array) -> void:
	var no := own[n[0]]; var on := 0; var hid := PackedInt32Array()
	for i in n:
		if own[i] != no or kind[i] != CRYSTAL: continue
		var free := true; for k in range(1, 20): var v := i + k * NC; if v < NN and own[v] >= 0 and lev[v] - lev[i] > 1.4 + (k - 0.5) * 1.79: free = false; break
		if free: on += 1
		else: hid.append(i)
	while hid.size() > maxi(on, 1): kind[hid[-1]] = NONE; hid.remove_at(hid.size() - 1)

# ------------------------------------------------------------------ the road: it winds, and the land makes it wind
const STRIDE := 0.5                       # so far apart are the points a road is laid through
var _mid := PackedInt32Array([0, 0, 0])   # a road that parts: at which of its points it does, its middle, and where it joins again
var _firm: PackedByteArray = []           # the walls of the road: nothing that comes later makes them lower
## A soft curve through points (x, z), in steps of STRIDE. marks: at which step it passes each point.
static func _curve(q: PackedFloat64Array, marks: PackedInt32Array) -> PackedFloat64Array:
	var n := q.size() / 2; var len := PackedFloat64Array(); var tx := PackedFloat64Array(); var tz := PackedFloat64Array(); var o := PackedFloat64Array()
	for i in n - 1: var dx := q[i * 2 + 2] - q[i * 2]; var dz := q[i * 2 + 3] - q[i * 2 + 1]; len.append(sqrt(dx * dx + dz * dz) + 1e-9)
	for i in n:          # which way it goes at each point: between the two stretches, the shorter one counts more
		var a := maxi(i - 1, 0); var b := mini(i, n - 2); var la := len[a]; var lb := len[b]; var s := la + lb
		tx.append(((q[a * 2 + 2] - q[a * 2]) / la * lb + (q[b * 2 + 2] - q[b * 2]) / lb * la) / s); tz.append(((q[a * 2 + 3] - q[a * 2 + 1]) / la * lb + (q[b * 2 + 3] - q[b * 2 + 1]) / lb * la) / s)
	for i in n - 1:
		var k := maxi(1, int(len[i] * 1.12 / STRIDE)); marks.append(o.size() / 2)
		for j in k: var t := j / float(k); var a := t * t * (3 - 2 * t); var b := t * (1 - t) * (1 - t) * len[i]; var e := t * t * (t - 1) * len[i]; o.append(q[i * 2] * (1 - a) + q[i * 2 + 2] * a + tx[i] * b + tx[i + 1] * e); o.append(q[i * 2 + 1] * (1 - a) + q[i * 2 + 3] * a + tz[i] * b + tz[i + 1] * e)
	marks.append(o.size() / 2); o.append(q[n * 2 - 2]); o.append(q[n * 2 - 1]); return o
## The roads of a card as fine lines: one for each new mouth, then the second way of a road that parts.
func _roads(ps: Array[PackedFloat64Array], c: Card, m: int) -> Array[PackedFloat64Array]:
	var o: Array[PackedFloat64Array] = []; _mid = PackedInt32Array([0, 0, 0])
	for k in ps.size():
		var p := ps[k]; var L := p[p.size() - N + 5] - p[5]; var by := -m if k else m; var a := p[8]; var z := p[p.size() - N + 8]; var pts: PackedFloat64Array = c.road2 if k and c.road2 else c.road; var way := PackedFloat64Array(); var marks := PackedInt32Array(); var u := PackedFloat64Array([0.0, 1.6 / L]); var v := PackedFloat64Array([a, a])
		if c.part: pts = PackedFloat64Array([c.part[0], c.part[1]]); pts.append_array(PackedFloat64Array(c.ways[0])); pts.append(c.part[2]); pts.append(c.part[3])
		for i in range(0, pts.size(), 2): u.append(pts[i]); v.append(pts[i + 1] * by)
		u.append(1 - 2.4 / L); u.append(1.0); v.append(z); v.append(z)
		for i in u.size(): _at_uv(p, u[i], v[i], way)
		o.append(_curve(way, marks))
		if c.part: _mid = PackedInt32Array([marks[2], (marks[2] + marks[marks.size() - 3]) / 2, marks[marks.size() - 3]])
	if c.part:
		var p := ps[0]; var way := PackedFloat64Array(); _at_uv(p, c.part[0], c.part[1] * m, way); var w := PackedFloat64Array(c.ways[1])
		for i in range(0, w.size(), 2): _at_uv(p, w[i], w[i + 1] * m, way)
		_at_uv(p, c.part[2], c.part[3] * m, way); o.append(_curve(way, PackedInt32Array()))
	return o
static func _at_uv(p: PackedFloat64Array, u: float, v: float, to: PackedFloat64Array) -> void: to.append(_node(p, u, 0) + v * _node(p, u, 12)); to.append(_node(p, u, 1) + v * _node(p, u, 13))
## Nobody cuts the road short, not even who climbs two levels: where a way far from the road is a good deal quicker, the land rises (water gets deep) until it is not.
func _seal(n: PackedInt32Array, lanes: Array[PackedInt32Array], laned: PackedByteArray, mains: int) -> void:
	var near := PackedByteArray(); near.resize(NN); near.fill(0); var front := PackedInt32Array(); var no := own[n[0]]          # steps from the road, up to 9
	for i in n: if laned[i]: near[i] = 1; front.append(i)
	for k in range(2, 10):
		var next := PackedInt32Array()
		for i in front: var o := (i & 1) * 6; for d in 6: var v := i + OFF[o + d]; if near[v] == 0 and own[v] == no: near[v] = k; next.append(v)
		front = next
	for q in mains:
		var a := -1; var b := -1; var long := 0; var was := -1
		for i in lanes[q]:
			if own[i] != no or i == was: continue
			if a < 0: a = i
			b = i; was = i; long += 1
		if lanes.size() > mains:          # it parts: the quicker way counts
			var other := 0; was = -1
			for i in lanes[mains]: other += int(i != was); was = i
			long = mini(long, long - (_mid[2] - _mid[0]) * long / lanes[0].size() + other)
		for _t in 12:
			var came := {a: -1}; var line := PackedInt32Array([a]); var k := 0
			while k < line.size() and not came.has(b):
				var i := line[k]; k += 1; var o := (i & 1) * 6; var h := maxi(lev[i], -1)
				for d in 6: var v := i + OFF[o + d]; if own[v] == no and lev[v] > -2 and not SOLID[kind[v]] and absi(maxi(lev[v], -1) - h) < 3 and not came.has(v): came[v] = i; line.append(v)
			if not came.has(b): break
			var steps := 0; var at := b; var worst := -1; var far := 3
			while at >= 0:
				steps += 1
				if near[at] > far: far = near[at]; worst = at
				at = came[at]
			if worst < 0 or steps * 100 > long * 80: break
			var o := (worst & 1) * 6
			for d in range(-1, 6):
				var v := worst if d < 0 else worst + OFF[o + d]
				if own[v] != no or laned[v] or HOLY[kind[v]] or lev[v] >= f_base[v] + (3 if laned[v - NC] else 4) or kind[v] == BROOK: continue
				if lev[v] < 0: lev[v] = -2; sight[v] = -2
				else: lev[v] = mini(16, f_base[v] + (3 if laned[v - NC] else 4)); sight[v] = lev[v]; kind[v] = MOOR if lev[v] > 3 else NONE
## A road that parts and joins again, in the words the enemies understand (Piece.splits): from is nearer to their gate. Three hexagons on each way, on the quickest line there, are enough to lead them.
func _parts(lanes: Array[PackedInt32Array]) -> void:
	var main := lanes[0]; var side := lanes[1]; var a := main[_mid[2]]; var b := main[_mid[0]]; var no := own[last.cells[0]]; var o := []
	for mid: int in [main[_mid[1]], side[side.size() / 2]]:
		if own[mid] != no or own[a] != no or own[b] != no: return
		var way := []
		for e: Array in [[a, mid], [mid, b]]:
			var D := _search(e[1], 1, e[0], no, 0.0); var v: int = e[0]
			if D[v] >= FAR: return
			while v != e[1]:
				var best := FAR; var to := -1; var t := (v & 1) * 6
				for d in 6: var w := v + OFF[t + d]; if D[w] < FAR: var x := D[w] + _price(v, w, d, 1); if x < best: best = x; to = w
				v = to; way.append(v)
		way.pop_back(); var k := way.find(mid); o.append([cell_of(way[k / 2]), cell_of(mid), cell_of(way[(k + way.size()) / 2])] as Array[Vector2i])
	last.splits.append({"from": cell_of(a), "to": cell_of(b), "ways": o})

# ------------------------------------------------------------------ brushes: what a card may do. Nothing owned is ever touched
func _spot(u: float, v: float) -> void: v *= _m; _px = _node(_p, u, 0) + v * _node(_p, u, 12); _pz = _node(_p, u, 1) + v * _node(_p, u, 13)
func _edge(u: float) -> float: return _node(_p, u, 3)
## Free hexagons in a soft oval that lies along the valley at u (-1: along nothing), 0 in the middle, 1 at its rim: _b their numbers, _bd how far out, up to `lim`.
func _oval(x: float, z: float, ru: float, rv: float, u: float, lim: float) -> void:
	_b = []; _bd = []; var cs := -1.0; var sn := 0.0; var R := lim * maxf(ru, rv) * 1.16
	if u >= 0: cs = _node(_p, u, 12); sn = _node(_p, u, 13)
	for c in range(maxi(0, int(ceilf((x - R) / 1.5)) - C0), mini(NC - 1, int(floorf((x + R) / 1.5)) - C0) + 1):
		var dx := 1.5 * (c + C0) - x; var o := 0.5 * (c & 1)
		for r in range(maxi(0, int(ceilf((z - R) / S3 - o)) - R0), mini(NR - 1, int(floorf((z + R) / S3 - o)) - R0) + 1):
			var i := r * NC + c
			if _zone[i] != 1: continue
			var dz := S3 * (r + R0 + o) - z; var t := 0.0; var n := 0.0
			if u >= 0: t = (dx * sn - dz * cs) / ru; n = (dx * cs + dz * sn) / rv
			else: t = dx / ru; n = dz / rv
			var b := sqrt(t * t + n * n) * (1 + 0.08 * _noise(2, i))
			if b < lim: _b.append(i); _bd.append(b)
## The same for a bar from a to b that is wa wide at one end and wb at the other: _bd distance beyond it, _bt how far along.
func _bar(ax: float, az: float, bx: float, bz: float, wa: float, wb: float, lim: float) -> void:
	_b = []; _bd = []; _bt = []; var dx := bx - ax; var dz := bz - az; var iv := 1.0 / (dx * dx + dz * dz); var R := maxf(wa, wb) + lim + 0.6
	for c in range(maxi(0, int(ceilf((minf(ax, bx) - R) / 1.5)) - C0), mini(NC - 1, int(floorf((maxf(ax, bx) + R) / 1.5)) - C0) + 1):
		var x := 1.5 * (c + C0); var o := 0.5 * (c & 1)
		for r in range(maxi(0, int(ceilf((minf(az, bz) - R) / S3 - o)) - R0), mini(NR - 1, int(floorf((maxf(az, bz) + R) / S3 - o)) - R0) + 1):
			var i := r * NC + c
			if _zone[i] != 1: continue
			var z := S3 * (r + R0 + o); var t := minf(maxf(((x - ax) * dx + (z - az) * dz) * iv, 0.0), 1.0); var px := x - ax - t * dx; var pz := z - az - t * dz; var d := sqrt(px * px + pz * pz) - wa - (wb - wa) * t + 0.35 * _noise(2, i)
			if d < lim: _b.append(i); _bd.append(d); _bt.append(t)
func _table(u: float, v: float, r: float, level: int, rv := 0.0, water := false, what := NONE) -> void: _spot(u, v); _table_at(_px, _pz, r, level, rv, u, water, what)          # flat-topped land: a rise, a hill, a table mountain
func _table_at(x: float, z: float, r: float, level: int, rv := 0.0, u := -1.0, water := false, what := NONE) -> void:
	if rv == 0.0: rv = r
	if level > 3 and what == NONE and not water:
		_oval(x, z, r + 1.9, rv + 1.9, u, 1.0)          # a green foot
		for i in _b: if f_rd[i] > 0.3 and gL[i] < 2 and gL[i] >= 0: gL[i] = 1
	_oval(x, z, r, rv, u, 1.0); var k := what if what != NONE else MOOR if level > 3 else NONE
	for i in _b:
		if not water and f_rd[i] <= 0: continue
		if level > 2 or gL[i] <= level + 1: gL[i] = level
		gK[i] = k; if f_raw[i] < 9: gOwn[i] = 1
func _step(side: int, u: float, v: float, r: float, level: int) -> void:          # one broad step against the wall
	_spot(u, side * v); _oval(_px, _pz, r, r * 1.5, u, 1.0)
	for i in _b: if f_rd[i] > 0.6: gL[i] = level; gK[i] = MOOR if level > 3 else NONE; gOwn[i] = 1
func _spur(side: int, u: float, reach: float, level: int, bluff := 3) -> void:          # a rock bow out of the ridge; reach: how far from the middle its tip stands
	_spot(u, side * (_edge(u) + 8)); var ax := _px; var az := _pz; _spot(u, side * reach); _bar(ax, az, _px, _pz, 4.6, 2.0, 0.0)
	for k in _b.size(): var i := _b[k]; if f_rd[i] > 0.4: gL[i] = maxi(gL[i], level + bluff if _bt[k] < 0.42 else level if _bt[k] < 0.78 else maxi(4, level - bluff)); if f_raw[i] < 7: gOwn[i] = 1
## THE WALLS THAT MAKE THE ROAD WIND, three levels or more above it and two hexagons thick or more, flat on top: whoever stands there sees far. The river cuts its way through them in a deep gorge.
func _raise(i: int, level: int, what: int) -> void:
	_firm[i] = 1; _still[i] = 1
	if f_rd[i] < -0.8: gL[i] = -2; gK[i] = NONE
	else: gL[i] = level; gK[i] = what
	if f_raw[i] < 7: gOwn[i] = 1
func _bluff(side: int, u: float, tip: float, level := 4, half := 1.9, what := MOOR, root := 1.3) -> void:          # from the ridge on one side to `tip` (v): behind it goes up into the ridge
	_spot(u, side * (_edge(u) + 8)); var ax := _px; var az := _pz; _spot(u, tip + side * (half - 0.7)); _bar(ax, az, _px, _pz, half + root, half, 0.0)
	for i in _b: _raise(i, level if f_raw[i] < 4.4 else mini(level + 4, 12), what if f_raw[i] < 4.4 else NONE)
func _gate(u: float, a: float, b: float, level := 4, half := 1.8, what := MOOR) -> void: _bluff(-1, u, a, level, half, what); _bluff(1, u, b, level, half, what)          # walls from both sides, the road goes through between a and b
func _wall(u0: float, v0: float, u1: float, v1: float, half: float, level := 4, what := MOOR) -> void:          # a wall that stands free in the valley
	_spot(u0, v0); var ax := _px; var az := _pz; _spot(u1, v1); _bar(ax, az, _px, _pz, half, half, 0.0)
	for i in _b: _raise(i, level, what)
func _rock(u: float, v: float, ru: float, rv: float, level: int, what := MOOR) -> void:          # a great rock the road goes round
	_spot(u, v); _oval(_px, _pz, ru, rv, u, 1.0)
	for i in _b: _raise(i, level, what)
func _pier(u: float, v: float) -> void: _spot(u, v); var i := _cell(_px, _pz); if _zone[i] == 1: gL[i] = 0; gK[i] = PIER; _firm[i] = 1; gOwn[i] = 1          # a stone pier in the way
func _king(u: float, v: float) -> void:          # level ground for a stone king: seven hexagons at the foot of his cliff
	_spot(u, v); var i := _cell(_px, _pz)
	for d in range(-1, 6): var w := i if d < 0 else i + OFF[(i & 1) * 6 + d]; if _zone[w] == 1: gL[w] = 0; gK[w] = KING if d < 0 else NONE; _firm[w] = 0; _still[w] = 1; f_rd[w] = maxf(f_rd[w], .5); gOwn[w] = 1
func _arm(k: int) -> void:          # what follows stands beside this arm of a fork; v > 0 is the side toward the other arm
	if not _both: _both = [_p, _p2, _m]
	_p = _both[k]; _m = -_both[2] if k else _both[2]
var _both := []
func _gorge(side: int, u: float, depth: float) -> void:          # a deep cut into the wall
	_spot(u, side * (_edge(u) - 2)); var ax := _px; var az := _pz; _spot(u, side * (_edge(u) + depth)); _bar(ax, az, _px, _pz, 3.2, 2.5, 2.2)
	for k in _b.size():
		var i := _b[k]; var d := _bd[k]; var t := _bt[k]
		if d < 0: gL[i] = mini(gL[i], 0) if t < 0.30 else 1 if t < 0.68 else 2
		elif f_raw[i] > 1.6: gL[i] = maxi(gL[i], 9)
		if d < 2.0: gOwn[i] = 1
	var cap := {}; var close := {}          # and the player looks into it from the south: there the wall goes up in steps, never higher than the line of sight
	for k in _b.size():
		if _bd[k] >= 0: continue
		for r in SEE.size(): var j := _b[k] + (r + 1) * NC; if j < NN and _zone[j] == 1: cap[j] = mini(cap.get(j, 99), gL[_b[k]] + SEE[r]); if r < 5: close[j] = true
	for k in _b.size(): if _bd[k] < 0: cap.erase(_b[k])
	for j: int in cap: if gL[j] > cap[j]: gL[j] = cap[j]; if close.has(j): gOwn[j] = 1
var _still: PackedByteArray = []; var _spill: PackedFloat64Array = []; var _fell: PackedInt32Array = []          # hexagons that keep their level at a joint; the lake, the pool and the level of falling water; its last high hexagon and the one below
func _hang(side: int, u: float, ru: float, rv: float, level: int) -> void:          # a green shelf with a lake that spills over its lip, at the first place where the land can be taken
	var line := _lines.size() - 1
	for k in 28:
		var q := _hook(_p, side * _m, u, k); var v: PackedInt32Array = q[5]; var ok := true
		for i in v: if _zone[i] != 1 or f_line[i] != line or _barred(i, gates, line, 0.0): ok = false; break
		if not ok: continue
		_shelf(q[0] * _m, q[1], ru, rv, level); _fall(q[0] * _m, q[1], level, q[2], q[3])
		for i in v: gOwn[i] = 1
		_spill = q[4]; _spill.append(level); return
func _shelf(side: int, u: float, ru: float, rv: float, level: int) -> void:          # a green valley hanging in the wall
	_spot(u, side * (_edge(u) + 2.4 + rv)); _oval(_px, _pz, ru, rv, u, 1.45)
	for k in _b.size():
		var i := _b[k]; var b := _bd[k]
		if b < 1: gL[i] = level; gK[i] = TURF; _still[i] = 1
		elif gL[i] < level + 5 and f_raw[i] > 3: gL[i] = level + 5
		if b < 1.25: gOwn[i] = 1
func _fall(side: int, u: float, level: int, back: float, wide: float) -> void:          # a lake on the shelf that spills over its lip into a pool, and a brook from there to the river
	_spot(u, side * (_edge(u) + back)); _oval(_px, _pz, 2.6, wide, u, 1.0)
	for i in _b: gL[i] = level; gK[i] = TARN
	_spot(u, side * (_edge(u) + back - 2.6)); var ax := _px; var az := _pz; _spot(u, side * (_edge(u) + 0.4)); _bar(ax, az, _px, _pz, 1.1, 1.1, 0.0)
	for i in _b: if gL[i] >= 2: gL[i] = level; gK[i] = FALL
	_spot(u, side * (_edge(u) - 2.0)); ax = _px; az = _pz; _oval(ax, az, 2.9, 2.4, u, 1.0)
	for i in _b: if gK[i] == NONE: gL[i] = -1
	_oval(ax, az, 1.7, 1.4, u, 1.0)
	for i in _b: if gK[i] == NONE: gL[i] = -2
	_spot(u, _node(_p, u, 6) * _m); _bar(ax, az, _px, _pz, 1.2, 1.2, 0.0)
	for i in _b: if gL[i] < level and gL[i] >= 0 and gK[i] == NONE: gL[i] = -1
func _bowl(side: int, u: float, r: float, level: int) -> void:          # a round bowl with a glacier
	_spot(u, side * (_edge(u) + 3.4 + r)); var ax := _px; var az := _pz; _oval(ax, az, r, r, -1, 1.5)
	for k in _b.size():
		var i := _b[k]; var b := _bd[k]
		if b < 1: gL[i] = level; if b < 0.9: gK[i] = ICE
		if b >= 1 and f_raw[i] > 5: gL[i] = level + 5
		if b < 1.2: gOwn[i] = 1
	_spot(u, side * (_edge(u) + 1.6)); _bar(ax, az, _px, _pz, 2.7, 1.8, 0.0)
	for k in _b.size(): var i := _b[k]; gL[i] = level if _bt[k] < 0.72 else 6; gK[i] = ICE
func _fan(side: int, u: float, r: float) -> void:          # fallen rock: a gentle ramp up to the wall
	_spot(u, side * _edge(u)); var x := _px; var z := _pz
	for l: int in [1, 2]:
		var q := r if l == 1 else r * 0.66; _oval(x, z, q, q, -1, 1.0)
		for i in _b: if gL[i] < l and gL[i] >= 0 and f_rd[i] > 0.3: gL[i] = l
func _ledge(side: int, u0: float, u1: float, a: float, b: float, level: int) -> void:          # a long shelf in the wall
	var line := _lines.size() - 1
	for i in _ids:
		var q := f_raw[i]
		if f_line[i] != line or f_v[i] * side * _m <= 0 or f_u[i] <= u0 or f_u[i] >= u1 or q <= a - 0.8 + 0.8 * _noise(2, i): continue
		if q < b: gL[i] = level; gK[i] = MOOR
		elif gL[i] < level + 5: gL[i] = level + 5
		if q < b + 1.5: gOwn[i] = 1
func _lake(u: float, v: float, ru: float, rv: float) -> void:
	_spot(u, v); _oval(_px, _pz, ru, rv, u, 1.0)
	for i in _b: if gL[i] < 3: gL[i] = -1
	for k in _b.size(): if _bd[k] < 0.72 and gL[_b[k]] < 0: gL[_b[k]] = -2
func _wood(u: float, v: float, ru: float, rv: float) -> void:
	_spot(u, v); _oval(_px, _pz, ru, rv, u, 1.0)
	for i in _b: if gL[i] >= 0 and gL[i] < 7: gK[i] = FOREST
func _field(u: float, v: float, ru: float, rv: float) -> void:
	_spot(u, v); _oval(_px, _pz, ru, rv, u, 1.0)
	for i in _b: if gL[i] >= 0 and gL[i] < 4 and gK[i] == NONE: gK[i] = FIELD
func _put(what: int, u: float, v: float, r := 0.9) -> void: _spot(u, v); _disc(what, _px, _pz, r)
func _disc(what: int, x: float, z: float, r: float) -> void:
	var i := _cell(x, z); var o := (i & 1) * 6
	for d in range(-1, 6):
		var v := i if d < 0 else i + OFF[o + d]; var dx := _fx(v) - x; var dz := _fz(v) - z
		if _zone[v] == 1 and (d < 0 if r <= 1 else dx * dx + dz * dz < r * r): gL[v] = maxi(gL[v], 0); gK[v] = what
func _trio(what: int, x: float, z: float, level: int) -> void:          # three hexagons round one corner, level: room for one building
	var i := _cell(x, z); var o := (i & 1) * 6
	for v: int in [i, i + OFF[o + 5], i + OFF[o]]: if _zone[v] == 1 and f_rd[v] > 0: gL[v] = level; gK[v] = what; gOwn[v] = 1
func _crotch(back: float) -> void:          # the point between the two ways of a fork where the ridge begins
	var n := mini(_p.size(), _p2.size()); var i := n - N
	for b in range(0, n, N):
		var dx := _p[b] - _p2[b]; var dz := _p[b + 1] - _p2[b + 1]
		if sqrt(dx * dx + dz * dz) - _p[b + 3] - _p2[b + 3] > 0: i = b if b > 0 else n - N; break
	var x := (_p[i] + _p2[i]) * 0.5; var z := (_p[i + 1] + _p2[i + 1]) * 0.5; var dx := x - _p[0]; var dz := z - _p[1]; var q := sqrt(dx * dx + dz * dz); _px = x - dx / q * (back - 4); _pz = z - dz / q * (back - 4)

# ------------------------------------------------------------------ brushes for a home that the seed puts together. x is counted toward the river's side and mirrored with the land; no brush covers a road
var _dice: Dice; var _off: PackedFloat64Array = []          # the dice of the home; how far from the nearest road a hexagon lies
func _pick(l: Array) -> Variant: return l[_dice.integers(l.size())]
## How far every hexagon lies from the nearest road, up to 9 units; 99 beyond.
func _roads_off(ps: Array[PackedFloat64Array], c: Card) -> void:
	_off = []; _off.resize(NN); _off.fill(99.0); var d := PackedFloat64Array(); d.resize(NN); d.fill(81.0)
	for q in _roads(ps, c, _m):
		for k in range(0, q.size() - 1, 4):
			var x := q[k]; var z := q[k + 1]
			for a in range(int(ceilf((x - 9) / 1.5)) - C0, int(floorf((x + 9) / 1.5)) - C0 + 1):
				var dx := 1.5 * (a + C0) - x; var o := 0.5 * (a & 1); dx *= dx
				for b in range(int(ceilf((z - 9) / S3 - o)) - R0, int(floorf((z + 9) / S3 - o)) - R0 + 1): var dz := S3 * (b + R0 + o) - z; var e := dx + dz * dz; var i := b * NC + a; if e < d[i]: d[i] = e; _off[i] = e
	for i in _ids: if _off[i] < 99.0: _off[i] = sqrt(_off[i])
## Free land round a place in the world, x counted toward the side of the main river (mirrored with the land). keep: so far from every road.
func _spread(x: float, z: float, rx: float, rz: float, keep := 0.0, lim := 1.0) -> void:
	_oval(x * _m, z, rx, rz, -1, lim)
	if keep > 0.0:
		var b := PackedInt32Array(); var d := PackedFloat64Array(); for k in _b.size(): if _off[_b[k]] >= keep: b.append(_b[k]); d.append(_bd[k])
		_b = b; _bd = d
func _lake_at(x: float, z: float, rx: float, rz: float) -> void:
	_spread(x, z, rx, rz, 2.6, 1.16)
	for k in _b.size():
		var i := _b[k]; gOwn[i] = 1
		if _bd[k] >= 1.0: gL[i] = mini(gL[i], 1)
		else: gL[i] = -2 if _bd[k] < 0.80 and _off[i] > 3.6 else -1; gK[i] = NONE
func _wood_at(x: float, z: float, rx: float, rz: float, hill := 2) -> void:
	_spread(x, z, rx, rz, 2.8)
	for k in _b.size(): var i := _b[k]; gOwn[i] = 1; if f_rd[i] > 0.2 and gL[i] >= 0 and not _firm[i]: gL[i] = mini(gL[i], hill if _bd[k] < 0.7 else 1); gK[i] = FOREST
func _field_at(x: float, z: float, rx: float, rz: float, what := FIELD) -> void:
	_spread(x, z, rx, rz, 2.4)
	for i in _b: gOwn[i] = 1; if f_rd[i] > 0.2 and gL[i] >= 0 and not _firm[i]: gL[i] = mini(gL[i], 1); gK[i] = what
## A mountain from the wall inwards: broad steps up to `top`, highest in its middle.
func _mount(ax: float, az: float, bx: float, bz: float, wa: float, wb: float, top: int, keep := 3.0) -> void:
	_bar(ax * _m, az, bx * _m, bz, wa, wb, 1.6)
	for k in _b.size():
		var i := _b[k]; if _off[i] < keep: continue
		gOwn[i] = 1; var d := -_bd[k]; if f_rd[i] < 0.2 and d < 1.5: continue
		var l := 1 if d < 0.0 else 4 if d < 1.7 else 7 if d < 3.2 else 10 if d < 4.6 else 13; gL[i] = maxi(gL[i] if gL[i] < 14 else 0, mini(l, top)); gK[i] = MOOR if gL[i] in range(4, 8) else NONE
func _mesa(x: float, z: float, r: float, level: int, what := MOOR) -> void:
	_spread(x, z, r + 1.7, r + 1.7, 2.4); for i in _b: gOwn[i] = 1; if f_rd[i] > 0.3 and not _firm[i]: gL[i] = 1; gK[i] = NONE
	_spread(x, z, r, r, 2.8); for i in _b: if f_rd[i] > -0.6: gL[i] = level; gK[i] = what; _still[i] = 1
## Whoever looks down on the land sees every road: what stands south of one goes up in steps he can look over.
const OVER: PackedInt32Array = [2, 4, 5, 7, 9, 11]
func _low() -> void:
	for i in _ids:
		if _off[i] > 1.3: continue
		for k in 6: var v := i + (k + 1) * NC; if gL[v] > OVER[k] and gK[v] != CASTLE: gL[v] = OVER[k]; if gK[v] == MOOR and OVER[k] < 4: gK[v] = NONE
## A green shelf high behind the castle; its lake falls down the wall into a pool.
func _falls_at(s: int, z: float) -> void:
	var level := 7; _mount(26.0 * s, z - 6, 19.0 * s, z, 7.0, 7.4, 12); _spread(18.0 * s, z + 0.4, 5.6, 6.4)
	for i in _b: gL[i] = level; gK[i] = TURF; _still[i] = 1; gOwn[i] = 1
	_spread(17.6 * s, z, 3.2, 3.6); for i in _b: gL[i] = level; gK[i] = TARN
	var px := 10.4 * s; _spread(px, z, 3.0, 2.8, 2.4); for k in _b.size(): var i := _b[k]; gOwn[i] = 1; gL[i] = -2 if _bd[k] < 0.62 else -1; gK[i] = NONE; _still[i] = 1
	_spill = PackedFloat64Array([17.6 * s * _m, z, px * _m, z, level])
## Rock on both sides of every road, two broad steps of it; only round the castle and toward the player it is open.
func _canyon(castle_at: Vector2, at: Array, south := 19.0) -> void:
	var rim: int = _pick([4, 4, 5]); var top: int = _pick([6, 8]); var near: float = _pick([3.2, 3.8])
	for i in _ids:
		var o := _off[i] + 0.9 * _noise(7, i); var dx := _fx(i) - castle_at.x; var z := _fz(i); if o < near or f_raw[i] > 7.5 or dx * dx + (z - castle_at.y) * (z - castle_at.y) < 90.0 or z > south: continue
		if f_line[i] >= 1000: continue
		_raise(i, 4 if z > south - 7.0 else rim if o < 6.6 else top, MOOR); gOwn[i] = 1
	for k in _lines.size():          # and here and there it stands back: green ground beside the road
		_p = _lines[k]; _spot([at[0], at[2], at[3]][k], [at[1], 0.0, 0.0][k]); _oval(_px, _pz, 4.4, 4.4, -1, 1.0); for i in _b: if _firm[i]: _firm[i] = 0; _still[i] = 0; gL[i] = 1; gK[i] = NONE
	_p = _lines[0]
## Where their gates will stand nothing south of them hides them. They stand far up in the first view, where one looks flatter: one level a row, and the hexagons beside count too.
func _clear_gates() -> void:
	for l in _chain:
		for i in l.slice(-4):
			for k in 6: for d in [-2, -1, 0, 1, 2]: var v: int = i + (k + 1) * NC + d; var h := maxi(lev[i], 0) + k + 1; if own[v] >= 0 and lev[v] > h and not v in l and not kind[v] in [CASTLE, POST, KING, FOOT]: _set_level(v, h, NONE if kind[v] == MOOR and h < 4 or kind[v] == FOREST and h > 6 else kind[v])
## Level green ground for a tower of seven hexagons, beside a road and out of the woods, at n places.
func _greens(n: int, castle_at: Vector2) -> void:
	var may := PackedInt32Array(); var got := []
	for i in _ids: if _off[i] > 4.0 and _off[i] < 5.8 and gOwn[i] and f_rd[i] > 1.4 and not _firm[i] and gL[i] < 7 and _fz(i) < 24.0 and Vector2(_fx(i), _fz(i)).distance_squared_to(castle_at) > 56.0: may.append(i)
	for _t in 60:
		if may.is_empty() or got.size() >= n: return
		var i := may[_dice.integers(may.size())]; var at := Vector2(_fx(i), _fz(i)); var on := PackedInt32Array([i]); for d in 6: on.append(i + OFF[(i & 1) * 6 + d])
		var ok := true; for v in on: ok = ok and _zone[v] == 1 and not _firm[v] and gL[v] >= 0 and _off[v] > 2.2 and not gK[v] in [TARN, FALL, CASTLE]
		if not ok or got.any(func(g): return g.distance_squared_to(at) < 36.0): continue
		got.append(at); var l := mini(gL[i], 2); for v in on: gL[v] = l; gK[v] = NONE; gOwn[v] = 1; _still[v] = 1; _firm[v] = 1
## Crystal, loose rock and wood: at the first good places of a list the seed has shuffled. Every land has them, near enough to a road that they can be guarded, not in its way.
func _stores(spots: Array, woods: int, castle_at: Vector2) -> void:
	var got := []; var near := func(i: int) -> bool: return Vector2(_fx(i), _fz(i)).distance_squared_to(castle_at) < 52.0
	var place := func(what: int, r: float) -> void:
		for t in _dice.permutation(spots.size()):
			for q: Array in [[0.0, 0.0], [2.6, 0.0], [-2.6, 0.0], [0.0, 2.6], [0.0, -2.6], [3.6, 3.0], [-3.6, -3.0]]:
				var x: float = (spots[t][0] + q[0]) * _m; var z: float = spots[t][1] + q[1]; var i := _cell(x, z)
				if _zone[i] != 1 or gL[i] < 0 or gL[i] > 2 or _firm[i] or not gOwn[i] or _off[i] < 3.4 or _off[i] > 8.0 or f_rd[i] < 0.6 or near.call(i) or gK[i] in [CASTLE, FOREST, TARN] or got.any(func(g): return (g[0] - x) ** 2 + (g[1] - z) ** 2 < 90.0): continue
				got.append([x, z]); _disc(what, x, z, r); _firm[i] = 1; return
		for _t in 400:          # none of them is good here: anywhere beside the road
			var i := _ids[_dice.integers(_ids.size())]
			if gL[i] < 0 or gL[i] > 2 or _firm[i] or not gOwn[i] or _off[i] < 2.8 or _off[i] > 9.0 or f_rd[i] < 0.6 or _fz(i) > 25.0 or near.call(i) or gK[i] in [CASTLE, TARN]: continue
			_disc(what, _fx(i), _fz(i), r); _firm[i] = 1; return
	place.call(CRYSTAL, 0.9); place.call(CRYSTAL, 0.9); place.call(ROCKS, 0.9); place.call(ROCKS, 1.2)
	var n := 0; for i in _ids: if gK[i] == FOREST and gOwn[i] and gL[i] >= 0 and gL[i] < 7: n += 1
	for low: int in [2, 5]:          # where there is little low ground the trees climb the rock
		for t in _dice.permutation(spots.size()):
			if n >= woods: return
			_spread(spots[t][0], spots[t][1], 3.0, 2.6, 2.8)
			for i in _b: if (gK[i] == NONE or low > 2 and gK[i] == MOOR) and (low > 2 or not _firm[i]) and gK[i] != CRYSTAL and gL[i] >= 0 and gL[i] <= low and f_rd[i] > 0.4 and not near.call(i): gK[i] = FOREST; gOwn[i] = 1; n += 1

# ------------------------------------------------------------------ a home valley from the seed
## What one remembers the beginning by. The homes of runs kept before (HOMES) stay as they were: a save names its home, and only these names are new.
const VALLEYS := ["The King's Valley", "The Lake Valley", "The Falls Valley", "The Table Valley", "The Rock Valley", "The Ridge Valley", "The Forest Valley", "The Gorge Valley"]
static func kind_of(seed: int) -> String: return VALLEYS[Dice.new([seed & 0xFFFFFFFF, 59]).integers(VALLEYS.size())]
var _card: Card; var _base := ""; var _flanks := []          # whose road this home has (of HOMES), and what stands on its four flanks
func _any_card() -> Card:          # one of the proven roads, in new country
	var K := home; _dice = Dice.new([seed_, 42]); _base = _pick({"The King's Valley": ["The King's Meadow", "Twin Shores", "Falls Home"], "The Lake Valley": ["Lake Home"], "The Falls Valley": ["Falls Home"], "The Table Valley": ["Table Home", "The King's Meadow"], "The Rock Valley": ["Castle Rock"], "The Ridge Valley": ["The King's Meadow", "Twin Shores", "Table Home"], "The Forest Valley": ["The King's Meadow", "Falls Home", "Castle Rock"], "The Gorge Valley": ["The King's Meadow", "Falls Home", "Twin Shores"]}[K])
	var old: Card = HOMES[_base]; var c := Card.new({"walls": old.walls}); for k: String in ["w", "L", "out", "river", "road", "castle", "bend"]: c.set(k, old.get(k))
	if K in ["The King's Valley", "The Forest Valley"]: c.walls = PackedFloat64Array([-0.6, -0.6])
	c.rock = 3 if K == "The Rock Valley" else 1; c.name = "valley"; c.role = "home"
	var all: Array = {"The King's Valley": ["meadow", "field", "meadow", "wood"], "The Lake Valley": ["tarn", "wood", "meadow", "tarn", "steps"], "The Falls Valley": ["wood", "steps", "meadow", "peak"], "The Table Valley": ["mesa", "mesa", "mesa", "steps"], "The Rock Valley": ["meadow", "tarn", "wood", "peak"], "The Ridge Valley": ["wood", "meadow", "steps"], "The Forest Valley": ["wood", "wood", "tarn", "wood"], "The Gorge Valley": ["", "", "peak", "tarn"]}[K]
	_flanks = []; for k in 4: _flanks.append(_pick(all))
	if K == "The Ridge Valley": var s: int = _pick([0, 2]); _flanks[s] = "ridge"; _flanks[s + 1] = "peak"
	return c
func _valley_forms(c: Card) -> void:
	var K := home; var m := _m; _roads_off([_lines[0]], c); _spot(c.castle[0], c.castle[1]); var castle_at := Vector2(_px, _pz)
	if K == "The Gorge Valley": _canyon(castle_at, _pick([[.62, 1.0, 0, 0], [.46, 5.0, 0, 0], [.70, 3.0, 0, 0]]), 14.0)
	var skin: Array = {"The King's Valley": [3, TURF, 0.5], "The Forest Valley": [2, FOREST, 0.4], "The Table Valley": [6, MOOR, 0.5], "The Ridge Valley": [5, MOOR, 0.2], "The Lake Valley": [4, TURF, 0.2]}.get(K, [4, MOOR, 0.0]); var l: int = skin[0]; var w: int = skin[1]; var h: float = skin[2]
	match _base:          # the walls its road winds round
		"The King's Meadow": _bluff(-1, .58, 7.3, l, 2.3 + h, w); _gate(.80, -10.2, -7.2, l, 1.9 + h, w)
		"Lake Home": _lake(.60, 3.2, 5.6 + h * 3, 7.0); _table(.60, 3.6, 2.6, 1, 0, true); _wood(.60, 3.8, 1.9, 1.9); _bluff(1, .58, 9.6, l, 2.4 + h, w); _gate(.81, 7.2, 10.2, l, 2.0 + h, w)
		"Falls Home": _bluff(1, .52, -6.0, l, 1.8 + h, w); _gate(.76, 7.3, 10.3, l, 2.1 + h, w)
		"Table Home": _bluff(-1, .60, -2.0, l, 1.8 + h, w); _rock(.60, 2.2, 4.4, 5.1, 7); _bluff(1, .81, -7.2, l, 2.0 + h, w)
		"Castle Rock": _bluff(-1, .59, 7.2, l, 2.2 + h, w); _bluff(1, .81, -7.2, l, 2.0 + h, w)
		"Twin Shores": _bluff(-1, .57, 7.4, l, 2.3 + h, w); _bluff(1, .81, -7.4, l, 2.1 + h, w)
	if K == "The Falls Valley": _hang(_pick([1, 1, -1]), .33, 6.0, 5.2, 7)
	for k in 4: if not (_spill and k % 2 == 0): _flank(_flanks[k], 1 if k < 2 else -1, [.36, .68][k % 2] + 0.02 * (_dice.integers(5) - 2))
	_low(); _greens(4, castle_at); var spots := []; for q: Array in [[.20, 12.4], [.36, 13.0], [.45, 10.4], [.52, -11.6], [.70, 12.0], [.72, -11.6], [.44, -12.6], [.90, 7.4], [.60, 11.0], [.16, 9.0], [.88, -8.0], [.62, -9.0]]: _spot(q[0], q[1]); spots.append([_px * m, _pz])
	_stores(spots, 17, castle_at)
## What stands in the wall beside the valley at u.
func _flank(what: String, side: int, u: float) -> void:
	_spot(u, side * (_edge(u) + 3.6)); var x := _px * _m; var z := _pz; _spot(u, side * (_edge(u) + 14.0)); var fx := _px * _m; var fz := _pz; _spot(u, side * (_edge(u) - 1.0)); var nx := _px * _m; var nz := _pz
	match what:
		"ridge": _mount(fx, fz - 3, nx, nz, 7.6, 5.2, 13)
		"peak": _mount(fx, fz, x, z, 6.0, 4.6, 13)
		"wood": _wood_at(x, z, 6.0, 5.4, 3)
		"meadow": _field_at(x, z, 6.4, 6.4, NONE); _wood_at((x + fx) / 2, (z + fz) / 2, 2.6, 2.4, 1)
		"field": _field_at(x, z, 6.6, 6.4, NONE); _field_at(x, z, 4.0, 3.2)
		"tarn": _field_at(x, z, 6.4, 6.4, NONE); _lake_at(x, z, 4.0, 4.2)
		"steps": for q: Array in [[7.0, 2, 0.0], [5.4, 4, 0.2], [3.8, 6, 0.4]]: _spread(lerpf(x, fx, q[2]), lerpf(z, fz, q[2]), q[0], q[0], 2.8); for i in _b: gOwn[i] = 1; if f_rd[i] > 0.4: gL[i] = q[1]; gK[i] = MOOR if q[1] > 3 else TURF
		"mesa": _field_at(x, z, 6.4, 6.4, NONE); _mesa(x, z, 3.7, _pick([5, 6, 8]))

# ------------------------------------------------------------------ home, gates and roads
func _home(c: Card, m: int, r: Dice) -> void:
	_card = c; var g := Gate.new(); g.z = 21.0; g.w = 13.5; g.rv = 5.4 * m; g.rw = 3.9; g.lv = -4.0 * m; var turn := r.integers(13) - 6 + c.bend * m
	var s := g.clone(); s.a = PI; s.rv = -5.4 * m; var k := Card.new({"w": 9.0, "L": 45.0, "river": [0.3, -7.0 * m], "wide": 1.4}); _south = _line(s, 0, k, false, 1.0, 1, false, true)          # the river runs on toward the player
	for b in range(0, _south.size(), N): _south[b + 3] = 13.5 + 7 * _south[b + 4]; _south[b + 5] = 0.0; _south[b + 7] = 3.9
	_lines = [_line(g, turn, c, false, 1.0, m, false, true)]; _par = [-1]; _up = [1]; gates = [_end(_lines[0], 0)]; _grow([0], c, m, OWN + 1.0); last.card = home; names[0] = home; _porch(2 if m > 0 else 4)
	if c.name == "valley": _clear_gates()
	_doors(-1)
	var ts := _way(gates[0], [[_nodes_now(), _far(0)]], [], 0.0); _keep_way(gates[0], ts); _misty(_mist_round(last.cells, [])); first = last; _hand_over([0]); var l := first.land; var v := cell_of(castle); var at := Hex.centre(v)
	l.castle = v; l.gate = cell_of(door); l.door = Hex.next(v, 2 if m > 0 else 4); l.marshal = cell_of(post); l.look = at + Vector2(9.0 * m, -5.5); l.normal = 36.0; l.far = 80.0; l.stand = Vector4(l.look.x + 1.5 * m, 2.5, l.look.y - 4.0, 46.0); l.notch = Vector2(gates[0].x, gates[0].z)
func _nodes_now() -> Nodes: _stamped(); return _P
func _keep_way(g: Gate, ts: PackedInt32Array) -> void:          # the way it keeps, with the true river of its last card
	var e := _lines[g.seg]; g.turns = ts; g.way = e.slice(e.size() - N); g.way.append_array(_along(g, ts, false)); g.long = _long_of(g.way)
static func _long_of(way: PackedFloat64Array) -> Nodes: return _long(way.slice(N))
## Before the castle: its gate looks in direction d (the game's model has it two steps from the middle), the marshal beside it, and an even stair down to the lane.
func _porch(d: int) -> void:
	var a := castle; var h := maxi(1, lev[a]); var o := (a & 1) * 6
	for k in range(-1, 6): var v := a if k < 0 else a + OFF[o + k]; _set_level(v, h, CASTLE)
	var step := a + OFF[o + d]; o = (step & 1) * 6; door = step + OFF[o + d]; post = step + OFF[o + 3]; _set_level(post, h, POST); _set_level(door, h, NONE); var v := door; var way := PackedInt32Array()
	for _i in h: v += OFF[(v & 1) * 6 + d]; way.append(v)
	var e := -1; var best := INF
	for i in _chain[0]: var dx := _fx(i) - _fx(v); var dz := _fz(i) - _fz(v); if dx * dx + dz * dz < best: best = dx * dx + dz * dz; e = i
	for i in range(1, 25): var u := i / 24.0; way.append(_cell(_fx(v) + (_fx(e) - _fx(v)) * u, _fz(v) + (_fz(e) - _fz(v)) * u))
	var done := {door: true}
	for i in way:
		if kind[i] == CASTLE or kind[i] == POST or own[i] < 0: continue
		if done.has(i): h = lev[i]; continue
		done[i] = true; h = mini(maxi(lev[i], maxi(h - 1, -1)), h + 1); _set_level(i, h, NONE if SOLID[kind[i]] or h < 2 else kind[i])
func _set_level(i: int, l: int, k: int) -> void: lev[i] = l; sight[i] = l; kind[i] = k
## Where the enemy gate stands: on the lane near x, z, on dry ground. If the lane is wet for the last three steps: dry ground right beside it, else in the water.
func _at_end(lane: PackedInt32Array, x: float, z: float) -> int:
	var near := func(v: int) -> float: var dx := _fx(v) - x; var dz := _fz(v) - z; return dx * dx + dz * dz
	for beside: bool in [false, true]:
		var best := INF; var to := -1
		for i in lane:
			for d in (6 if beside else 1):
				var v := i + OFF[(i & 1) * 6 + d] if beside else i
				if lev[v] < 0 or kind[v] == BROOK or (beside and (own[v] != names.size() - 1 or SOLID[kind[v]] or absi(lev[v] - maxi(lev[i], -1)) > 1)): continue
				var q: float = near.call(v)
				if q < best: best = q; to = v
		if best <= 25.0: return to
	var most := INF; var o := -1
	for i in lane: var q: float = near.call(i); if q < most: most = q; o = i
	return o
func _doors(was: int) -> void:
	var c := 0
	for g in gates:
		if not g.open or g.cell >= 0: continue
		var p := _lines[g.seg]; var a := p.size() - 3 * N; g.cell = _at_end(_chain[c].slice(-6), p[a] + g.lv * p[a + 12], p[a + 1] + g.lv * p[a + 13]); c += 1; g.was = was; g.tail = [_tail(g, 1), _tail(g, 2)]
func _price(a: int, b: int, d: int, climb: int) -> int:          # one step from a to b, as in world.gd
	var up := maxi(lev[b], -1) - maxi(lev[a], -1); return FAR if absi(up) > climb else 1000 + 1200 * maxi(up, 0) + (1000 if lev[b] < 0 or kind[b] == BROOK else 0) + d
## The new road: from the new gate to the old one (the milestone), over new land and the last few steps of the old.
func _tail(g: Gate, climb: int) -> PackedInt32Array:
	var goal := door if g.was < 0 else gates[g.was].cell; var p := _lines[g.seg]; var dx := p[0] + p[8] * p[12] - _fx(goal); var dz := p[1] + p[8] * p[13] - _fz(goal); var r := maxf(9.0, 5 + sqrt(dx * dx + dz * dz))
	var D := _search(goal, climb, g.cell, names.size() - 1 if g.was >= 0 else -1, r); var v := g.cell; var o := PackedInt32Array([v])
	if D[v] >= FAR: return []
	while v != goal:          # down the prices; of two equal ways the one in the lower direction
		var best := FAR; var to := -1; var e := (v & 1) * 6
		for d in 6: var w := v + OFF[e + d]; if D[w] < FAR: var q := D[w] + _price(v, w, d, climb); if q < best: best = q; to = w
		v = to; o.append(v)
	return o
## The quickest line on foot through all these hexagons one after the other, without steps to and fro; [] if there is none.
func _led(stops: Array) -> Array:
	var o := [stops[0]]
	for i in stops.size() - 1:
		var D := _search(stops[i + 1], 1, stops[i]); var v: int = stops[i]; if D[v] >= FAR: return []
		while v != stops[i + 1]:
			var best := FAR; var to := -1; var e := (v & 1) * 6
			for d in 6: var w := v + OFF[e + d]; if D[w] < FAR: var x := D[w] + _price(v, w, d, 1); if x < best: best = x; to = w
			v = to; var k := o.find(v); if k >= 0: o.resize(k + 1)
			else: o.append(v)
	return o
## Outward from the goal: what the way from there costs, a thousand for a plain step. only: just that piece and whatever lies nearer to the goal than r.
func _search(goal: int, climb: int, stop := -1, only := -1, r := 0.0) -> PackedInt64Array:
	var D := PackedInt64Array(); D.resize(NN); D.fill(FAR); D[goal] = 0; var trays: Array[PackedInt32Array] = [[goal]]; var b := 0; var gx := _fx(goal); var gz := _fz(goal); r *= r          # trays by whole price: no step costs less than one, so a tray is final once it is reached
	while b < trays.size() and (stop < 0 or D[stop] >= b * 1000):
		for u in trays[b]:
			var c := D[u]
			if c / 1000 != b: continue
			var hu := maxi(lev[u], -1); var w := c + (2000 if lev[u] < 0 or kind[u] == BROOK else 1000); var o := (u & 1) * 6
			for d in 6:
				var v := u + OFF[o + d]; var l := lev[v]
				if own[v] < 0 or l <= -2 or SOLID[kind[v]]: continue
				var st := hu - maxi(l, -1)          # walked from v to u
				if st > climb or -st > climb: continue
				var n := w + (1200 * st if st > 0 else 0) + (d + 3) % 6
				if n >= D[v]: continue
				if only >= 0 and own[v] != only: var dx := _fx(v) - gx; var dz := _fz(v) - gz; if dx * dx + dz * dz >= r: continue
				D[v] = n; var t := n / 1000
				while trays.size() <= t: trays.append(PackedInt32Array())
				trays[t].append(v)
		b += 1
	return D
## From a mouth to the castle's gate, tail by tail. An old tail never changes, so what was right beside the road stays right.
func road(mouth: int, climb := 1) -> Array[Vector2i]:
	var o: Array[Vector2i] = []; var i := mouth
	while i >= 0:
		var t := gates[i].tail[climb - 1]; i = gates[i].was
		for k in t.size() - int(i >= 0): o.append(cell_of(t[k]))
	return o
## The same as stops: the enemy gate, every milestone (an enemy gate of earlier days), the castle's gate.
func milestones(mouth: int) -> Array[Vector2i]:
	var o: Array[Vector2i] = []; var i := mouth
	while i >= 0: o.append(cell_of(gates[i].cell)); i = gates[i].was
	o.append(cell_of(door)); return o
## The way of an enemy in the game: from stop to stop, each piece laid for good (World.lay), so the old road stays where it was when land is added. A stretch that is shut: the whole way at once.
static func way(w: World, stops: Array[Vector2i], climb := 1, floats := false) -> Array[Vector2i]:
	var o: Array[Vector2i] = [stops[0]]
	for i in stops.size() - 1:
		var p := w.lay(stops[i], stops[i + 1], climb, floats)
		if p.is_empty(): return w.lay(stops[0], stops[-1], climb, floats)
		o.append_array(p.slice(1))
	return o
func steps(mouth: int) -> int:
	var n := 0; var i := mouth
	while i >= 0: n += gates[i].tail[0].size() - int(gates[i].was >= 0); i = gates[i].was
	return n

# ------------------------------------------------------------------ the misty land that nobody owns
func _mist_round(n: PackedInt32Array, moved: Array[Gate]) -> PackedInt32Array:          # rings round a piece, and round mouths whose free way had to change
	var mark := PackedByteArray(); mark.resize(NN); mark.fill(0); var o := PackedInt32Array(); var front := n
	for _k in MIST:
		var next := PackedInt32Array()
		for i in front:
			var e := (i & 1) * 6
			for d in 6: var v := i + OFF[e + d]; if own[v] < 0 and mark[v] == 0: mark[v] = 1; next.append(v)
		o.append_array(next); front = next
	for g in moved:
		for r in range(maxi(0, int((g.z - 22) / S3) - R0 - 1), mini(NR, int((g.z + 22) / S3) - R0 + 2)):
			for i in range(r * NC + maxi(0, int((g.x - 22) / 1.5) - C0 - 1), r * NC + mini(NC, int((g.x + 22) / 1.5) - C0 + 2)):
				if out[i] and mark[i] == 0: var dx := _fx(i) - g.x; var dz := _fz(i) - g.z; if dx * dx + dz * dz < 22.0 * 22.0: mark[i] = 1; o.append(i)
	o.sort(); return o
func _misty(free: PackedInt32Array) -> void:          # the rule there, joined softly to what is owned
	var mark := PackedByteArray(); mark.resize(NN); mark.fill(0); var rim := PackedInt32Array(); var ids := free.duplicate(); var D := PackedFloat64Array(); D.resize(NN); D.fill(0.0); var some := false; var base := 0; var t := PackedInt32Array()
	for i in free: mark[i] = 1
	for i in free:
		var o := (i & 1) * 6
		for d in 6: var v := i + OFF[o + d]; if own[v] >= 0 and mark[v] == 0: mark[v] = 2; rim.append(v)
	ids.append_array(rim); ids.sort(); _rule(ids)
	for i in rim:
		base = f_base[i]; var l := f_L[i]; l = (base if base > 0 else l) if l < 0 else mini(16, l + base)
		if rule[i] >= 0 and l >= 0: D[i] = rule[i] - l; some = some or D[i] != 0
	if some: D = _fade(D, rim, mark)
	for i in free:
		base = f_base[i]; var l := f_L[i]; var k := NONE
		if l < 0 and base > 0: l = base; k = TARN
		elif l >= 0: k = TURF if base >= 2 and l < 2 else NONE; l = mini(16, l + base)
		sight[i] = l if l < 0 else _put_in(l + D[i], 0, 16); out[i] = 1; outk[i] = k
	sight = _tidy(sight, free, mark, 3, 5); _mistn = free

# ------------------------------------------------------------------ the choice
func mouths() -> Array[int]:
	var o: Array[int] = []
	for i in gates.size(): if gates[i].open: o.append(i)
	return o
## Which front a gate belongs to, 0 for the road of the first day: where a road forks one of the two keeps the number, the other opens the next one. So a front keeps its number however far its gate moves.
func front_of(mouth: int) -> int:
	var of := {-1: 0}; var led := {}; var next := 1
	for i in gates.size():
		var w: int = gates[i].was; if led.has(w): of[i] = next; next += 1
		else: of[i] = of.get(w, 0); led[w] = true
	return of.get(mouth, 0)
## In the long run every chapter opens a front of its own: from fronts[i] pieces on all three cards are forks (as far as three find room) until there are i + 2 gates, and before that there are never more. [] = only the seed says when a road forks.
var fronts: Array = []
func new_front(n: int, ends: int) -> bool: var k := fronts.filter(func(x): return n >= x).size(); return k > 0 and ends < k + 1
func most_now(n: int) -> int: return MOUTHS if fronts.is_empty() else mini(MOUTHS, 1 + fronts.filter(func(x): return n >= x).size())          # one gate until the first king has fallen
func near_mouths() -> Array[int]:
	var l := mouths(); if far == 0 or l.size() < 2: return l
	var o: Array[int] = []; var least := l[0]; for i in l: if steps(i) < steps(least): least = i
	for i in l: if i == least or steps(i) <= far: o.append(i)
	return o
func fits(card: String, mouth: int, turn: int, m: int) -> bool:
	var c: Card = CARDS[card]; return gates[mouth].open and allowed(card) and (c.needs < 0 or gates[mouth].b == c.needs) and turn in c.turns and _across(gates[mouth], c, m) and _fit(mouth, c, turn, m) != null
## A card lies so that its first bend is on the other side of the valley from where the road comes in: only so it winds as it should. Forks may lie either way round.
func _across(g: Gate, c: Card, m: int) -> bool: return not c.fork.is_empty() or (c.part[1] if c.part else c.road[1]) * m * g.lv < 0
## Every [mouth, turn, mirror] where the card fits, the straightest first.
func places(card: String, quick := false) -> Array:
	var c: Card = CARDS[card]; var o := []
	if not allowed(card): return o
	for i in near_mouths():
		if c.needs >= 0 and gates[i].b != c.needs: continue
		for t in c.turns:
			for m: int in [1, -1]:
				if _across(gates[i], c, m) and _fit(i, c, t, m): o.append([i, t, m])
				if quick and o: return o
	return o
func allowed(card: String) -> bool:
	var c: Card = CARDS[card]; return not (c.once and card in names) and not (c.fork and mouths().size() >= MOUTHS)
## Three cards that fit, with roads that do three different things, and nearly always with three different purposes; the same seed and the same choices always give the same three.
func offers() -> PackedStringArray:
	_stamped()
	if _cache.has("offers"): return _cache.offers
	if goods or passed: _cache.offers = _deal(); return _cache.offers
	var rng := Dice.new([seed_, log.size(), 7]); var n := log.size(); var may := []; var w := {}; var o := []; var ends := mouths().size(); var forks := 0; var late := names.slice(-3); var room := false
	for k: String in CARDS:
		if not allowed(k) or CARDS[k].fork and most_now(n) <= ends: continue
		var q: int = CARDS[k].often
		for _i in names.count(k): q = q * 45 / 100
		if k in shown: q = q / 4          # it lay there last time and was left: something else first
		may.append(k); w[k] = maxi(1, q * 12 / 100 if k in late else q)
	for k in names: if CARDS.has(k) and CARDS[k].fork: forks += 1
	for k in late: if CARDS.has(k) and (CARDS[k].role == "room" or k == "Wide Basin"): room = true
	for k in shown: if CARDS.has(k) and CARDS[k].role == "room": room = true          # refused: he knows what he does, it is not laid before him every time
	var want := []          # what must be among the three
	if new_front(n, ends): room = true; _draw(may.filter(func(k): return CARDS[k].fork), w, o, rng); _draw(may.filter(func(k): return CARDS[k].fork), w, o, rng); _draw(may.filter(func(k): return CARDS[k].fork), w, o, rng)
	elif most_now(n) <= ends: pass
	elif ends < MOUTHS and ((n >= 1 and forks == 0) or (n > 5 * forks + 2 and ends < 3)): want.append("fork")
	if not room:
		want.append("room"); for k in may: if CARDS[k].role == "room": w[k] = maxi(1, w[k] * 100 / (CARDS[k].often / 1000))          # there are only two of them: when one has to be there, they take turns
	for r: String in want: _draw(may.filter(func(k): return CARDS[k].role == r), w, o, rng)
	if n < 4 and not CARDS.keys().any(func(k): return CARDS[k].does == "parts" and (k in names or k in shown)): _draw(may.filter(func(k): return CARDS[k].does == "parts" and not CARDS[k].fork), w, o, rng)          # the enemies choose their roads (Data.TACTICS): a road that parts lies there from the first choice on. Who left it lying is not asked again at once
	while o.size() < 3:
		var seen := o.map(func(k): return CARDS[k].role); var did := o.map(func(k): return CARDS[k].does); var fresh := may.filter(func(k): return not CARDS[k].does in did)          # three roads that do three different things come first, three purposes after that
		if not _draw(fresh.filter(func(k): return not CARDS[k].role in seen), w, o, rng) and not _draw(fresh, w, o, rng) and not _draw(may, w, o, rng): break
	var out_ := PackedStringArray(rng.permutation(o.size()).map(func(i): return o[i])); _cache.offers = out_; return out_
## The scouts are sent out once more (Reroll): from now on three others lie here, none of these. The same seed gives the same others, and the next land begins anew.
var passed: PackedStringArray = []
func pass_over(three: PackedStringArray) -> void: passed = three.duplicate(); _stamp = -1
## The three of a run with goods: one land that is clearly the stronger and one that is clearly the richer, and whatever this run has got few of so far more often than not in one of them.
func _deal() -> PackedStringArray:
	var rng := Dice.new([seed_, log.size(), 7 if passed.is_empty() else 8]); var n := log.size(); var may := []; var w := {}; var o := []; var forks := 0; var late := names.slice(-3); var few := Goods.short(self); var luck := rng.integers(10)
	for k: String in CARDS:
		if not allowed(k) or k in passed: continue
		var q: int = CARDS[k].often
		for _i in names.count(k): q = q * 45 / 100
		if k in shown: q = q / 4
		may.append(k); w[k] = maxi(1, q * 12 / 100 if k in late else q)
	for k in names: if CARDS.has(k) and CARDS[k].fork: forks += 1
	var draw := func(what: Callable) -> bool:          # three roads that do three different things if it can be
		if o.any(what): return true
		var pool := may.filter(what); var did := o.map(func(k): return CARDS[k].does); return _draw(pool.filter(func(k): return not CARDS[k].does in did), w, o, rng) or _draw(pool, w, o, rng)
	var first_parts := n < 4 and not CARDS.keys().any(func(k): return CARDS[k].does == "parts" and (k in names or k in shown))          # the enemies choose their roads: one that parts lies there early
	if not (first_parts and draw.call(func(k): return CARDS[k].does == "parts" and Goods.strong(k))): draw.call(Goods.strong)
	if few and luck < 7: draw.call(func(k): return Goods.gives(k, few) >= (Goods.PATCH if few == "wheat" else 2))          # not each time
	else: draw.call(Goods.rich)
	if mouths().size() < MOUTHS and ((n >= 1 and forks == 0) or (n > 5 * forks + 2 and mouths().size() < 3)): draw.call(func(k): return CARDS[k].role == "fork")
	while o.size() < 3:
		var seen := o.map(func(k): return CARDS[k].role); var did := o.map(func(k): return CARDS[k].does); var fresh := may.filter(func(k): return not CARDS[k].does in did)
		if not _draw(fresh.filter(func(k): return not CARDS[k].role in seen), w, o, rng) and not _draw(fresh, w, o, rng) and not _draw(may, w, o, rng): break
	return PackedStringArray(rng.permutation(o.size()).map(func(i): return o[i]))
func _draw(pool: Array, w: Dictionary, o: Array, rng: Dice) -> bool:
	pool = pool.filter(func(k): return not k in o)
	while pool:
		var k: String = pool[rng.choice(PackedInt32Array(pool.map(func(a): return w[a])))]
		if places(k, true): o.append(k); return true
		pool.erase(k)
	return false
## THE ONE CALL THAT CHANGES THE LAND; null if the card does not fit there. The same seed and the same calls always give the same land.
func add(card: String, mouth: int, turn: int, m: int) -> Piece:
	if not CARDS.has(card) or mouth < 0 or mouth >= gates.size() or not fits(card, mouth, turn, m): return null
	var c: Card = CARDS[card]; var g := gates[mouth]; var fit := _fit(mouth, c, turn, m); var ps := _arms(g, c, turn, m, false, fit.sway); var segs := PackedInt32Array(); var moved: Array[Gate] = []; var new: Array[int] = []
	for p in ps: var i := _lines.size(); segs.append(i); _par.append(g.seg); _up.append(_up[g.seg] | (1 << i)); _lines.append(p); new.append(gates.size()); gates.append(_end(p, i))
	g.open = false
	for i: int in fit.old: if fit.old[i] != gates[i].turns: moved.append(gates[i]); _keep_way(gates[i], fit.old[i])
	for k in new.size(): _keep_way(gates[new[k]], fit.new[k])
	_grow(segs, c, m, OWN); log.append([card, mouth, turn, m]); _doors(mouth); _misty(_mist_round(last.cells, moved)); _hand_over(new); last.closed = cell_of(g.cell)
	if goods: Goods.lay(self, last)
	if sites: Sites.seat(self, last)
	return last
## The same on a copy: what add() would give, and nothing has changed.
func preview(card: String, mouth: int, turn: int, m: int) -> Piece: return clone().add(card, mouth, turn, m)

# ------------------------------------------------------------------ for the game: a piece in the words of land.gd
func _hand_over(new: Array[int]) -> void:
	var l := Land.new(); last.land = l; last.gates = new; var x := {"brook": [], "oak": [], "ruin": [], "pier": [], "field": [], "fall": []}; last.extra = x
	for i in last.cells:
		var v := cell_of(i); var h := lev[i]; l.h[v] = h
		match kind[i]:
			FOREST: l.forest.append(v)
			CRYSTAL: l.crystal.append(v)
			ROCKS: l.rocks.append(v)
			ICE: l.ice.append(v)
			TARN: l.tarn.append(v); l.tarn_level[v] = h
			FALL: l.tarn.append(v); l.tarn_level[v] = h; x.fall.append(v)
			TURF: if h > 3: l.lawn.append(v)          # lower land is green anyway
			MOOR: l.moor.append(v)
			FIELD: x.field.append(v)
			OAK: l.forest.append(v); x.oak.append(v)
			RUIN: l.rocks.append(v); x.ruin.append(v); l.moor.append(v)          # the same golden slabs as the rock around it
			PIER: l.rocks.append(v); x.pier.append(v)
			BROOK: x.brook.append(v)
	var along := -1
	for g in new:          # a gate looks down its valley, but never at a wall or away from the road: then it looks where the enemies go
		var q := gates[g]; var t := q.tail[0]; _trig(q.a); var d := _toward(Vector2(-_s, _c)); along = d if along < 0 else along
		if t.size() > 1: var to := Hex.dir_to(cell_of(t[0]), cell_of(t[1])); var turn := absi(to - d); if mini(turn, 6 - turn) > 1 or not _free_step(t[0], d): d = to
		l.spawn.append(cell_of(q.cell)); l.spawn_dir.append(d)
	for i in _kings: l.kings.append([cell_of(i), along, 0.7])
	for i in _mistn: l.beyond[cell_of(i)] = sight[i]
	_waterfalls(l); l.far = minf(140.0, 80.0 + 3.0 * log.size()); l.measure()
func _free_step(i: int, d: int) -> bool: var v := i + OFF[(i & 1) * 6 + d]; return own[v] >= 0 and lev[v] > -2 and not SOLID[kind[v]] and absi(maxi(lev[v], -1) - maxi(lev[i], -1)) <= 1
static func _toward(d: Vector2) -> int:
	var o := 0
	for k in 6: if d.dot(Hex.DIRS[k]) > d.dot(Hex.DIRS[o]) + 1e-4: o = k
	return o
func _waterfalls(l: Land) -> void:          # over the lip of a shelf, and down every step of a river on high land
	if _fell: l.falls.append({"top": cell_of(_fell[0]), "foot": cell_of(_fell[1]), "wide": 1.4})
	for s in range(arm_first(), _lines.size()):
		var p := _lines[s]; var was := -1
		for k in 81:
			var i := _on(p, k / 80.0, 6)
			if i == was or own[i] < 0: continue
			if was >= 0 and _watery(i) and _watery(was) and maxi(lev[i], 0) != maxi(lev[was], 0): var up := lev[i] > lev[was]; l.falls.append({"top": cell_of(i if up else was), "foot": cell_of(was if up else i), "wide": clampf(_node(p, k / 80.0, 7) * 1.15, 1.0, 2.4)})
			was = i
func arm_first() -> int: var n := _lines.size(); return n - last.gates.size()
func _watery(i: int) -> bool: return lev[i] < 0 or kind[i] == TARN or kind[i] == BROOK or kind[i] == FALL
## High water in patches that hang together at one level, [[cells], ...]: each wants a mesh of its own (Scenery.pond), for one mesh over a whole river takes seconds. l: a piece, or the whole land.
static func ponds(l: Land) -> Array:
	var left := {}; var o := []; for v in l.tarn: left[v] = true
	for v: Vector2i in l.tarn:
		if not left.has(v): continue
		var g: Array[Vector2i] = [v]; left.erase(v)
		for u in g: for d in 6: var x := Hex.next(u, d); if left.has(x) and l.tarn_level[x] == l.tarn_level[v]: left.erase(x); g.append(x)
		o.append(g)
	return o
## Lets the world of the game grow by a piece: the old gate goes, the new ones come. Gives back the new cells for Board.
static func join(w: World, p: Piece) -> Array[Vector2i]:
	var i := w.land.spawn.find(p.closed)
	if i >= 0: w.land.spawn.remove_at(i); w.land.spawn_dir.remove_at(i); if w.feat.get(p.closed) == "portal": w.feat.erase(p.closed)
	for v in p.also: i = w.land.spawn.find(v); if i >= 0: w.land.spawn.remove_at(i); w.land.spawn_dir.remove_at(i); w.feat.erase(v)
	return w.extend(p.land)
## What the choice screen says about a card at a place; "piece" is what preview() gives. {} if it does not fit. Counted by the rules of World and Game:
## steps_before, steps_after (one for each new gate): road from the enemy gate to the castle; the way enemies walk may differ by some steps, so write "about". room3, room7: places for towers of 3 and 7 hexagons, side by side, that every kind of tower may use.
## wood: forest hexagons. crystal: springs, one mana well each. stone: rock faces beside the three best places for a mine (a mine earns by the face). roads: the new road of each new gate, hexagon by hexagon; where it parts, both ways.
## why, danger: what the card brings and what it costs, one line each, never longer than 40 letters. gift: what it promises beyond the ground, "" unless the game knows that rule (see gifts); rule: its name.
func describe(card: String, mouth: int, turn: int, m: int) -> Dictionary:
	var c: Card = card_of(card); var g := clone(); var p := g.add(card, mouth, turn, m)
	if not p: return {}
	var after: Array[int] = []; for i in p.gates: after.append(g.steps(i))
	var lines: Array = p.gates.map(func(i): return Array(g.gates[i].tail[0]))          # the new road of each new gate; where it parts, both ways from the gate to the old one
	for q: Dictionary in p.splits: var e: Gate = g.gates[p.gates[0]]; var two: Array = q.ways.map(func(y): return g._led([e.cell] + ([q.from] + y + [q.to]).map(func(v): return id_of(v)) + [g.gates[e.was].cell if e.was >= 0 else g.door])); if two.all(func(l): return l.size() > 1): lines = two
	var rule_: String = c.gift[0] if c.gift else ""; var o := {"card": card, "role": c.role, "look": c.look, "why": c.why, "danger": c.danger, "rule": rule_, "gift": c.gift[1] if rule_ in gifts else "", "mouth": mouth, "turn": turn, "mirror": m, "piece": p, "roads": lines.map(func(l): return l.map(func(v): return cell_of(v))), "steps_before": steps(mouth), "steps_after": after, "hexagons": p.cells.size(), "fronts_added": p.gates.size() - 1 - p.also.size(), "fronts": g.mouths().size(), "wood": p.land.forest.size(), "crystal": p.land.crystal.size(), "wheat": p.extra.field.size()}
	var near := PackedByteArray(); near.resize(NN); near.fill(0); var good := near.duplicate(); var ring := PackedInt32Array(); var faces := PackedInt32Array([0, 0, 0])          # room for towers within two steps of the new road
	for i in p.cells: var k := g.kind[i]; if g.lev[i] >= 0 and not SOLID[k] and k != BROOK and not g._skin(i) in [4, 5]: good[i] = 1
	for v: Vector2i in p.site.get("cells", []): good[id_of(v)] = 0          # nobody builds on an old site
	for l: Array in lines: for v: int in l: good[v] = 0; near[v] = 1; ring.append(v)
	for i in p.cells: if good[i]: faces.append(g._faces(i))
	faces.sort(); faces.reverse(); o.stone = faces[0] + faces[1] + faces[2]
	for _k in 2:
		var next := PackedInt32Array()
		for i in ring: for d in 6: var v := i + OFF[(i & 1) * 6 + d]; if near[v] == 0: near[v] = 1; next.append(v)
		ring = next
	for size: int in [3, 7]:
		var free := good.duplicate(); var n := 0
		for i in p.cells:
			if free[i] == 0: continue
			var e := (i & 1) * 6; var l := g.lev[i]
			for t: Array in ([[1, 2], [2, 3]] if size == 3 else [[0, 1, 2, 3, 4, 5]]):
				var ok := true; var by := near[i]
				for d: int in t: var v := i + OFF[e + d]; if free[v] == 0 or g.lev[v] != l: ok = false; break
				if not ok: continue
				for d: int in t: by |= near[i + OFF[e + d]]
				if by == 0: continue
				n += 1; free[i] = 0; for d: int in t: free[i + OFF[e + d]] = 0
				break
		o["room%d" % size] = n
	return o
func _skin(i: int) -> int: var k := kind[i]; return 6 if k == MOOR or k == RUIN else 7 if k == ICE else 0 if k == TURF and lev[i] > 3 else World.look(lev[i])          # World.skin()
func _faces(i: int) -> int:          # what a mine there could be driven into: World.faces(); boulders, piers and ruins too, once the game knows that rule
	var n := 0; var loose := "boulders" in gifts
	for d in 6: var v := i + OFF[(i & 1) * 6 + d]; if own[v] >= 0 and (_skin(v) in [3, 4, 5] or (kind[v] in [MOOR, RUIN] and lev[v] > lev[i]) or (loose and kind[v] in [ROCKS, PIER, RUIN])): n += 1
	return n
## Everything the choice needs, worked out in advance: three cards, each with all its places ([mouth, turn, mirror]) and with what it brings at the first of them. every: at all of them, "at" holds one description per place.
## Takes a while (3 to 6 s for all places): prepare_later() does it on a thread during the night.
func prepare(every := false) -> Array[Dictionary]:
	var o: Array[Dictionary] = []
	for k in offers():
		var all := places(k); var d := describe(k, all[0][0], all[0][1], all[0][2]); d.places = all; d.at = [d.duplicate()]; o.append(d)
		if every: for i in range(1, all.size()): d.at.append(describe(k, all[i][0], all[i][1], all[i][2]))
	return o

## Work beside the game, done on a copy. done(): is it finished? wait(): take it (blocks until it is); then piece and grow, or cards, may be read. Always call wait() once, on the main thread.
class Later:
	var grow: Grow                        ## the run with the new piece: it takes the place of the old one
	var piece: Piece                      ## for Grow.join(); null if the card does not fit
	var cards: Array[Dictionary] = []     ## what prepare() gives
	var _task := -1
	func begin(work: Callable) -> Later: _task = WorkerThreadPool.add_task(work); return self
	func done() -> bool: return _task < 0 or WorkerThreadPool.is_task_completed(_task)
	func wait() -> Later:
		if _task >= 0: WorkerThreadPool.wait_for_task_completion(_task); _task = -1
		return self
func add_later(card: String, mouth: int, turn: int, m: int) -> Later: var o := Later.new(); o.grow = clone(); return o.begin(func() -> void: o.piece = o.grow.add(card, mouth, turn, m))
func prepare_later(every := true) -> Later: var o := Later.new(); o.grow = clone(); return o.begin(func() -> void: o.cards = o.grow.prepare(every))
static func from_later(saved: Dictionary) -> Later: var o := Later.new(); return o.begin(func() -> void: o.grow = Grow.from(saved))
