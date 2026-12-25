class_name Roads3
extends Grow
## THREE ROADS: the castle lies in the middle, the enemy comes at 12, 4 and 8 o'clock. Pieces with a bend turn the two side roads up toward the north, and pieces that JOIN lead them into the middle road:
## first three weak fronts, in the end one gate for all. The land itself is made by grow.gd: only its lines, its cards and the rules where they fit are different here. tools/roads3.sh proves and draws it.
## Every open mouth keeps a free way north, as there. The middle road always has room for a next piece; whoever builds it further north first needs longer side roads to reach it.
const LEVEL := "three"                    ## in every save and in what the title asks for
const RIM := 35.0                         ## no line comes nearer to the player than this
const LONG := 84.0                        ## no road that is led over is longer than this
const NEAR := 7.0                         ## so far before the end of the new middle road the others come in
static var MORE := {}                     ## the cards only this level lays: bends, and where roads meet
static var DRAWN := {}                    ## the three arms of the first home land: runs kept before 25 December 2026 still begin on it, and only they
const FIRST := "Three Roads"              ## its name in their saves
var idle: Array[int] = []                 ## closed gates at the end of side roads that were led over: nobody comes that way any more, but the road still lies there (old_roads)
var _ends: Array = []                     ## for every line [where it begins, where it ends, how far from there]: 0 = the castle, n = gate n - 1
var _net: Array = []; var _netted := -1   ## how far it is along the valleys between any two of these

static func _static_init() -> void:
	for c: Array in [
		["The Long Bend", "bend", 100, "a wide green bend round one low hill", "Much room", "Long, no gap", {"does": "turn", "w": 10.5, "L": 33.0, "river": [0.30, 8.2, 0.70, 7.4], "road": [0.20, 4.6, 0.42, -3.4, 0.62, -4.6, 0.80, 2.4], "walls": [-0.4, -0.3]}],
		["Hook Rock", "bend", 100, "the road bends sharply round a flat-topped rock", "One rock sees it all", "Little room outside", {"does": "turn", "w": 10.0, "L": 33.0, "river": [0.30, 8.8, 0.72, 8.4], "road": [0.24, 5.2, 0.42, 3.8, 0.62, 3.8, 0.80, -4.4], "walls": [0.3, 0.2]}],
		["Willow Bend", "bend", 90, "the road bends between two dark woods", "Much forest", "Forest: less room", {"does": "turn", "w": 10.0, "L": 33.0, "river": [0.32, 8.6, 0.70, 3.0], "road": [0.24, 5.4, 0.46, 0, 0.72, -5.4], "walls": [-0.2, -0.1]}],
		["Blue Bend", "bend", 70, "crystals stand in the outer wall of a bend", "Crystal in the wall", "Little room", {"does": "turn", "w": 9.6, "L": 33.0, "river": [0.30, 3.0, 0.70, 8.0], "road": [0.30, 4.8, 0.55, -4.4, 0.78, 3.4], "walls": [0.4, 0.4]}],
		["Meeting Waters", "join", 100, "two rivers and two roads meet on a broad meadow", "One gate less", "Towers on the side road stand idle", {"does": "join", "gift": ["market", "Market: +30 gold each dawn"], "w": 11.0, "river": [0.4, 8.6], "road": [0.30, -5.0, 0.56, 3.6], "road2": [0.24, 4.4, 0.50, -4.4, 0.74, 3.6], "walls": [-0.3, -0.3]}],
		["Old Crossroads", "join", 90, "an old watch stands on the rock where two roads meet", "One gate less, rock over both roads", "Towers on the side road stand idle", {"does": "join", "gift": ["market", "Market: +30 gold each dawn"], "w": 10.5, "river": [0.4, 7.8], "road": [0.34, -4.6, 0.62, 3.2], "road2": [0.28, 4.6, 0.54, -4.4, 0.76, 3.2], "walls": [0.2, 0.2]}],
		["Three Kings' Meet", "join", 100, "three roads and three rivers run together on one broad meadow", "One gate for all", "Towers on both side roads stand idle", {"does": "join", "gift": ["market", "Market: +90 gold each dawn"], "w": 11.5, "river": [0.4, 8.2], "road": [0.30, -5.0, 0.56, 3.6], "road2": [0.24, 4.4, 0.50, -4.4, 0.74, 3.6], "walls": [0.0, 0.0]}]]:
		var k := Card.new(c[6]); k.name = c[0]; k.role = c[1]; k.often = c[2] * 1000; k.look = c[3]; k.why = c[4]; k.danger = c[5]; MORE[k.name] = k
	for c: Array in [["12", {"w": 12.0, "L": 35.0, "out": 1, "river": [0.24, 6.4, 0.42, 9.4, 0.68, 8.4], "road": [0.20, 0.4, 0.42, 4.6, 0.56, -0.6, 0.69, -8.2, 0.84, -3.4], "walls": [-0.5, -0.2]}],
			["4", {"w": 10.5, "L": 27.0, "out": -1, "river": [0.35, -7.0, 0.66, -7.6], "road": [0.34, 5.6, 0.64, -4.6, 0.84, 3.0], "walls": [-0.5, -0.4]}],
			["8", {"w": 10.5, "L": 27.0, "out": -1, "river": [0.30, -7.8, 0.66, -7.0], "road": [0.35, -4.0, 0.65, 5.6, 0.86, 1.6], "walls": [-0.5, -0.4]}]]:
		var k := Card.new(c[1]); k.name = c[0]; k.role = "arm"; DRAWN[k.name] = k

func _init(seed := 1, with_home := "", with_mirror := 0, empty := false) -> void:
	_named = with_home; super(seed, "", with_mirror, empty)
func _blank() -> Grow: return Roads3.new(0, "", 0, true)
func clone() -> Grow: var g: Roads3 = super(); g.idle = idle.duplicate(); g._ends = _ends.duplicate(); return g
func save() -> Dictionary: var d := super(); d.level = LEVEL; return d

# ------------------------------------------------------------------ home
func _home(_c: Card, m: int, r: Dice) -> void:
	if _named != FIRST: _any_home(m, r); return
	home = FIRST; _drawn = [DRAWN["12"], DRAWN["4"], DRAWN["8"]]; var g := Gate.new(); g.z = 7.0; g.w = 11.0; g.rv = 5.4 * m; g.rw = 3.0; g.lv = 0.0
	var s := g.clone(); s.a = PI; s.rv = -5.4 * m; s.rw = 3.4; var k := Card.new({"w": 9.0, "L": 60.0, "river": [0.3, -7.0 * m], "wide": 1.4}); _south = _line(s, 0, k, false, 1.0, 1, false, true)          # all water runs on toward the player
	for b in range(0, _south.size(), N): _south[b + 3] = 9.0 + 6 * _south[b + 4]; _south[b + 5] = 0.0; _south[b + 7] = maxf(_south[b + 7], 3.4)
	_lines = [_line(g, r.integers(9) - 4, DRAWN["12"], false, 1.0, m, false, false)]
	for side: int in [m, -m]:          # the river of the one comes in before the castle, that of the other further south
		var a := Gate.new(); a.x = 2.0 * side; a.z = 7.5; a.a = 120.0 * RAD * side; a.w = 9.0; a.rw = 1.5; a.lv = 0.0; a.rv = -6.8 * m if side == m else -13.5 * m
		_lines.append(_line(a, -(38 + r.integers(9)) * side, DRAWN["4" if side == m else "8"], false, 1.0, m, false, false))
	_par = [-1, -1, -1]; _up = [1, 2, 4]; _ends = [[0, 1, 0.0], [0, 2, 0.0], [0, 3, 0.0]]; for i in 3: gates.append(_end(_lines[i], i)); _keep_way(gates[i], _first_ways(gates[i]))
	_lay_home("home", m)
func _lay_home(forms: String, m: int) -> void:
	var c := Card.new({"road": [0.5, 0], "walls": [0, 0]}); c.name = forms; c.role = "arm"; _grow([0, 1, 2], c, m, OWN + 1.0); _porch(2 if m > 0 else 4)
	if forms == "any": _clear_gates()
	_doors(-1)
	_misty(_mist_round(last.cells, [])); last.card = ""; names[0] = FIRST; first = last; _hand_over([0, 1, 2]); var l := first.land; var v := cell_of(castle); var at := Hex.centre(v)
	l.castle = v; l.gate = cell_of(door); l.door = Hex.next(v, 2 if m > 0 else 4); l.marshal = cell_of(post); l.look = at + Vector2(6.0 * m, 4.0); if forms == "any": l.look.y += minf(0.0, Hex.centre(cell_of(gates[0].cell)).y + 23.6)          # the north gate stands clear of the bar
	l.normal = 60.0; l.far = 90.0; l.stand = Vector4(l.look.x, 2.5, l.look.y - 4.0, 46.0); l.notch = Vector2(gates[0].x, gates[0].z)
func _first_ways(g: Gate) -> PackedInt32Array: return _bow(roundi(g.a / RAD), 2)
## From this heading back to north in even bends.
static func _bow(deg: int, least := 1) -> PackedInt32Array:
	var n := maxi(least, ceili(absf(deg) / 48.0)); var o := PackedInt32Array(); var was := 0
	for k in range(1, n + 1): var q := -deg * k / n; o.append(q - was); was = q
	return o
func _forms(name: String) -> void:
	match name:
		"home":
			var ps := [_lines[0], _lines[1], _lines[2]]; _p = ps[0]
			_bluff(-1, .42, 2.8, 4, 1.8); _bluff(1, .69, -6.2, 4, 1.9); _wood(.52, 12.8, 2.6, 2.0); _wood(.86, -10.4, 2.4, 1.8); _put(CRYSTAL, .80, 11.0)
			_p = ps[1]; _bluff(-1, .34, 3.2, 3, 1.8, TURF); _bluff(1, .66, -2.2, 4, 1.8); _wood(.80, 10.0, 2.6, 1.8); _put(ROCKS, .52, 9.6)
			_p = ps[2]; _bluff(1, .35, -2.0, 3, 1.7, TURF); _bluff(-1, .65, 3.6, 4, 1.7); _wood(.90, 9.6, 2.4, 1.6); _put(ROCKS, .30, -10.6)
			_south_meadow(); _p = ps[0]; var x := -6.6 * _m; var z := -0.6; castle = _cell(x, z); x = _fx(castle); z = _fz(castle); _oval(x, z, 8.2, 8.2, -1, 1.0)
			for k in _b.size(): if _bd[k] < 1: gOwn[_b[k]] = 1
			_table_at(x, z, 5.0, 1); _disc(CASTLE, x, z, 1.9)
			for i in _ids: if _fz(i) > 26.5 + 1.8 * _noise(10, i): gOwn[i] = 0          # toward the player the land ends in one soft line
		"any": _any_forms()
		"The Long Bend": _bluff(1, .50, 2.0, 3, 2.6, TURF, 1.6); _field(.50, -9.0, 2.6, 2.0)
		"Hook Rock": _bluff(-1, .52, -1.0, 6, 3.0); _put(ROCKS, .50, 10.6, 1.2)
		"Willow Bend": _bluff(-1, .26, 3.4, 2, 2.2, FOREST); _bluff(1, .72, -3.2, 2, 2.2, FOREST); _wood(.50, -10.2, 2.4, 1.6)
		"Blue Bend": _bluff(-1, .30, 2.8, 4, 1.8); _bluff(1, .55, -2.2, 4, 1.8); _put(CRYSTAL, .55, 12.4, 1.8)
		"Meeting Waters": _bluff(1, .32, -3.4, 4, 1.8, TURF); _shore(1); _wedge(TURF, 3, 3.0); _pits()
		"Old Crossroads": _bluff(1, .34, -3.0, 4, 1.8); _shore(1); _wedge(MOOR, 5, 3.6); _pits()
		"Three Kings' Meet": _bluff(1, .32, -3.4, 4, 1.8); _shore(1); _shore(2); _wedge(MOOR, 4, 2.6); _pits()
		_: super(name)
# ------------------------------------------------------------------ a home land from the seed
## No two runs begin alike. The gates (12, 4 and 8 o'clock), the castle and the middle lines of the three valleys stay, so all that grows later fits as before; what lies between is put together from parts: one of eight characters (what one remembers the land by),
## and by the seed the course of each road and river, what stands on the two shoulders beside the north road, what lies in the south, and where crystals, rocks and woods are. The run keeps only the name of its character; the seed gives the rest.
const KINDS := ["The Great Lake", "The High Ridge", "The Castle Rock", "The Wide Meadow", "The Old Forest", "The Deep Gorge", "The Table Rocks", "The High Falls"]
static func kind_of(seed: int) -> String: return KINDS[Dice.new([seed & 0xFFFFFFFF, 48]).integers(KINDS.size())]
## The north road: the points it winds through, its walls [side, u, tip, half], where the river runs east of the castle or west of it (then the road leaves on the other side).
const MIDDLE := [
	{"road": [0.20, 0.4, 0.42, 4.6, 0.56, -0.6, 0.69, -8.2, 0.84, -3.4], "walls": [[-1, .42, 2.8, 1.8], [1, .69, -6.2, 1.9]], "east": [0.24, 6.4, 0.42, 9.4, 0.68, 8.4]},
	{"road": [0.20, 0.4, 0.37, 4.4, 0.55, 8.0, 0.73, 5.6, 0.87, -2.0], "walls": [[-1, .56, 5.8, 3.4]], "east": [0.24, 6.6, 0.40, 10.4, 0.58, 12.6, 0.76, 10.0]},
	{"road": [0.20, 0.8, 0.36, 3.2, 0.52, -4.2, 0.67, -8.8, 0.82, -6.6], "walls": [[-1, .36, 1.4, 1.6], [1, .66, -6.6, 3.0]], "east": [0.24, 6.4, 0.44, 7.8, 0.68, 4.0]},
	{"road": [0.20, 0.4, 0.36, 5.6, 0.47, 0.0, 0.58, -7.6, 0.70, 0.0, 0.82, 6.6], "walls": [[-1, .37, 3.8, 1.6], [1, .58, -5.6, 1.7], [-1, .82, 4.8, 1.6]], "east": [0.24, 7.0, 0.36, 10.4, 0.58, 4.0, 0.82, 11.4]},
	{"road": [0.20, 0.8, 0.35, 4.6, 0.51, 8.2, 0.67, 1.6, 0.81, -4.4], "walls": [[-1, .49, 6.0, 2.2], [1, .80, -2.4, 1.9]], "west": [0.16, -13.6, 0.34, -13.0, 0.54, -10.8, 0.80, -9.0]},
	{"road": [0.20, 0.8, 0.34, 6.4, 0.50, 4.0, 0.63, -4.6, 0.78, 0.6, 0.88, 4.6], "walls": [[-1, .35, 4.6, 1.6], [1, .63, -2.6, 2.0]], "west": [0.16, -13.6, 0.34, -13.2, 0.62, -9.4, 0.84, -6.0]}]
## A side road, first turn toward the south; mirrored it turns north first. v > 0 is south here. Walls: [side the wall comes from, u, tip, half].
const SIDE := [
	{"road": [0.34, 5.4, 0.64, -4.8, 0.85, 2.0], "walls": [[-1, .34, 3.2, 1.8], [1, .65, -2.4, 1.8]]},
	{"road": [0.28, 2.4, 0.50, 6.8, 0.72, 4.6, 0.87, -1.4], "walls": [[-1, .51, 4.6, 2.8]]},
	{"road": [0.27, 4.2, 0.46, -4.6, 0.64, 4.4, 0.82, -3.8], "walls": [[-1, .27, 2.2, 1.4], [1, .46, -2.6, 1.4], [-1, .64, 2.6, 1.4]]}]
var _named := ""; var _drawn: Array[Card] = []; var _plan := {}          # the name that was asked for; the three arms; what the seed has chosen
func _any_card() -> Card: return null          # that of the growing valley
func _any_home(m: int, r: Dice) -> void:
	home = _named if _named in KINDS else kind_of(seed_); _dice = Dice.new([seed_, 32]); var P := {}; _plan = P; var K := home
	# the north road and the main river
	P.north = _pick({"The Great Lake": [0, 1, 2, 3], "The High Ridge": [0, 1, 3, 4], "The Castle Rock": [4, 5, 1, 0], "The Wide Meadow": [1, 2, 5], "The Old Forest": [0, 2, 3, 5], "The Deep Gorge": [0, 2, 3], "The Table Rocks": [0, 3, 1, 2], "The High Falls": [1, 0, 3]}[K])
	var n: Dictionary = MIDDLE[P.north]; P.west = n.has("west"); P.dry = K == "The Table Rocks" and not P.west
	# the side roads: which course, which turn first, and where the water is: "in" joins the main river, "pond" ends on the way, "" none near the road
	P.side = []
	for k in 2:
		var turn: int = _pick([1, -1]); if K == "The Great Lake": turn = -1
		var way: int = _pick([1, 1, 0] if K == "The Great Lake" else [0, 1, 2]); var water: String = _pick(["in", "in", "pond"])
		if K == "The High Ridge" and k == 0: water = "pond"
		if K == "The Table Rocks": water = "pond"
		if k == 0 and P.west and K != "The Great Lake": water = "pond"
		P.side.append({"turn": turn, "way": way, "water": water})
	# shoulders (beside the north road, 0 on the river's usual side, 1 behind the castle) and the south
	var all := ["peak", "wood", "meadow", "tarn", "steps"]
	P.shoulder = {"The Great Lake": [_pick(["wood", "meadow", "peak"]), _pick(["wood", "steps"])], "The High Ridge": [_pick(["ridge"]), _pick(["meadow", "wood", "steps"])], "The Castle Rock": [_pick(["meadow", "wood", "tarn"]), _pick(["", "wood"])], "The Wide Meadow": [_pick(["meadow", "field"]), _pick(["meadow", "field"])],
		"The Old Forest": [_pick(["wood", "tarn"]), "wood"], "The Deep Gorge": [_pick(["", "peak", "tarn"]), _pick(["", "", "wood"])], "The Table Rocks": ["tables", "tables"], "The High Falls": [_pick(all), "falls"]}[K]
	P.south = {"The Great Lake": "lake", "The Table Rocks": "tables", "The Wide Meadow": "field", "The Old Forest": "wood"}.get(K, _pick(["river", "wood", "field", "lake"] if K != "The Deep Gorge" else ["river", "wood"]))
	var lake: bool = P.south == "lake"
	# the three lines
	var g := Gate.new(); g.z = 7.0; g.w = 11.0; g.rv = (-13.6 if P.west else 5.4) * m; g.rw = 3.0; g.lv = 0.0
	var s := g.clone(); s.a = PI; s.rv = -g.rv; s.rw = 3.4; var k_ := Card.new({"w": 9.0, "L": 60.0, "river": [0.3, (12.0 if P.west else -7.0) * m], "wide": 1.4}); _south = _line(s, 0, k_, false, 1.0, 1, false, true)
	for b in range(0, _south.size(), N): _south[b + 3] = 9.0 + 6 * _south[b + 4]; _south[b + 5] = 0.0; _south[b + 7] = -2.0 if P.dry else maxf(_south[b + 7], 3.4)
	var meadow := K == "The Wide Meadow"; var hw: Array = [-0.6, -0.5] if meadow else [0.5, 0.3] if K in ["The High Ridge", "The Deep Gorge"] else [-0.5, -0.2]
	var c := Card.new({"w": 12.0, "L": 35.0, "out": -1 if P.west else 1, "river": n.west if P.west else n.east, "road": n.road, "walls": hw}); if P.dry: c.dry = PackedFloat64Array([-1.0, 0.74])
	_drawn = [c]; _lines = [_line(g, r.integers(9) - 4, c, false, 1.0, m, false, false)]
	for k in 2:
		var side := m if k == 0 else -m; var q: Dictionary = P.side[k]; var f := 1 if k == 0 else -1; var a := Gate.new(); a.x = 2.0 * side; a.z = 7.5; a.a = 120.0 * RAD * side; a.w = 9.0; a.rw = 1.5; a.lv = 0.0
		var road := PackedFloat64Array(); var pts: Array = SIDE[q.way].road; for i in range(0, pts.size(), 2): road.append(pts[i]); road.append(pts[i + 1] * q.turn * f)
		var last_: float = pts[-1] * q.turn; var water := 1 if last_ < 0 else -1          # the road leaves across from its last turn, the river on the other side: 1 south
		if q.water == "in" and not lake: water = -1 if k == 0 else 1          # to the main river it comes north of this road and south of that one
		if lake: water = 1
		c = Card.new({"w": 10.5, "L": 27.0, "out": water * f, "road": road, "river": [0.30, 7.4 * water * f, 0.66, 7.4 * water * f], "walls": hw if meadow else [-0.5, -0.4]}); a.rv = (6.8 if k == 0 else 13.5) * water * side
		if lake: c.dry = PackedFloat64Array([-1.0, 0.36])
		elif q.water != "in": c.dry = PackedFloat64Array([-1.0, 0.80])
		q.river = water; _drawn.append(c); _lines.append(_line(a, -(44 + r.integers(9)) * side, c, false, 1.0, m, false, false))          # six degrees further north than the old land: with fewer, one run in ten had its one gate only on day 10
	_par = [-1, -1, -1]; _up = [1, 2, 4]; _ends = [[0, 1, 0.0], [0, 2, 0.0], [0, 3, 0.0]]; for i in 3: gates.append(_end(_lines[i], i)); _keep_way(gates[i], _first_ways(gates[i]))
	_lay_home("any", m)
func _any_forms() -> void:
	var P := _plan; var K := home; var ps := [_lines[0], _lines[1], _lines[2]]; _roads_off([_lines[0], _lines[1], _lines[2]], Card.new({"role": "arm"})); _p = ps[0]; var m := _m; var n: Dictionary = MIDDLE[P.north]; var south: String = P.south
	for i in _ids: if f_line[i] < 0 and f_raw[i] < 1.6: gOwn[i] = 1          # the south, between the roads from 4 and 8 o'clock
	# the walls the roads wind round, each in the manner of the land
	var skin: Array = {"The Wide Meadow": [3, TURF, 0.5], "The Old Forest": [2, FOREST, 0.4], "The Table Rocks": [6, MOOR, 0.4], "The High Ridge": [5, MOOR, 0.2], "The Great Lake": [4, TURF, 0.2]}.get(K, [4, MOOR, 0.0])
	var castle_at := Vector2(-6.6 * m, -0.6)
	if K == "The Deep Gorge": _canyon(castle_at, _pick([[.34, 6.0, .50, .50], [.62, 2.0, .36, .66], [.46, -7.0, .70, .40]]))
	for w: Array in n.walls: _bluff(w[0], w[1], w[2], skin[0], w[3] + skin[2], skin[1])
	for k in 2:
		var q: Dictionary = P.side[k]; var f := 1 if k == 0 else -1; _p = ps[k + 1]
		for w: Array in SIDE[q.way].walls: _bluff(w[0] * q.turn * f, w[1], w[2] * q.turn * f, skin[0] if w[0] * q.turn < 0 else mini(skin[0], 4), w[3] + skin[2], skin[1])
		if q.water != "in" and south != "lake": _pond(.80, 6.4 * q.river * f)
	_p = ps[0]; if P.dry: _pond(.74, 6.6)
	# the shoulders
	for k in 2: _shoulder(P.shoulder[k], 1 if k == 0 else -1)
	match south:
		"lake": _lake_at(_dice.integers(7) - 3, 20.4 if K == "The Great Lake" else 21.6, 14.6 if K == "The Great Lake" else 8.6, 8.0 if K == "The Great Lake" else 5.0); if K == "The Great Lake": _spread(1.5, 20.4, 4.2, 3.2); for i in _b: gL[i] = 1; gK[i] = FOREST if _bd[_b.find(i)] < 0.75 else NONE
		"wood": _wood_at(-9.0, 21.0, 6.0, 4.2); _wood_at(11.0, 22.0, 5.4, 3.6)
		"field": _field_at(-6.0, 21.0, 5.0, 3.4); _field_at(12.0, 21.0, 4.2, 3.2); _wood_at(-14.0, 24.0, 3.0, 2.4)
		"tables": _mesa(-8.0, 21.5, 3.6, 3, TURF); _mesa(9.0, 22.5, 3.2, 3, TURF)
		_: _wood_at(-7.0, 23.0, 4.0, 2.6); _field_at(-1.0 if P.west else -4.0, 18.0, 3.0, 2.6); _wood_at(13.0, 23.0, 3.0, 2.4)
	# the castle
	var rock := K == "The Castle Rock"; var x := (-7.8 if rock else -6.6) * m; var z := -0.6; castle = _cell(x, z); x = _fx(castle); z = _fz(castle); _oval(x, z, 8.2, 8.2, -1, 1.0)
	for k in _b.size(): if _bd[k] < 1: gOwn[_b[k]] = 1
	if rock:
		_oval(x, z, 8.8, 8.8, -1, 1.0); for i in _b: if _off[i] > 2.0 and f_rd[i] > -0.4: gL[i] = 1; gK[i] = NONE; gOwn[i] = 1
		_oval(x, z, 7.4, 7.4, -1, 1.0); for i in _b: if _off[i] > 2.0 and f_rd[i] > -0.4: gL[i] = 3; gK[i] = TURF; _still[i] = 1
		_table_at(x, z, 3.9, 4, 0, -1, false, TURF)
	else: _table_at(x, z, 5.0, 1)
	_disc(CASTLE, x, z, 1.9); _low(); _greens(6 if K == "The Old Forest" else 3, Vector2(x, z)); _stores([[13.0, -14.0], [-14.0, -15.0], [14.0, -2.0], [-15.0, 4.0], [16.0, 16.0], [-17.0, 15.0], [10.0, -20.0], [-10.0, -21.0], [18.0, 8.0], [-20.0, 9.0], [4.0, 14.0], [-8.0, 13.0]], 34, Vector2(x, z))
	for i in _ids: if _fz(i) > 26.5 + 1.8 * _noise(10, i): gOwn[i] = 0          # toward the player the land ends in one soft line
func _pond(u: float, v: float) -> void: _lake(u, v, 3.0, 2.6)
## What stands beside the north road, on the river's usual side (s 1) or behind the castle (-1).
func _shoulder(what: String, s: int) -> void:
	var x := 16.0 * s; var z := -6.0 if s > 0 else -9.0
	match what:
		"ridge": _mount(27.0 * s, -15.0, 11.0 * s, -1.0, 8.0, 5.6, 13); _mount(22.0 * s, -20.0, 15.0 * s, -15.0, 5.0, 4.0, 10)
		"peak": _mount(24.0 * s, z - 6, 16.0 * s, z - 1, 6.4, 5.0, 13)
		"wood": _wood_at(x, z, 7.4, 8.4, 3)
		"meadow": _field_at(x, z, 9.4, 9.4, NONE); _wood_at(x + 5 * s, z - 6, 3.2, 2.8, 1)
		"field": _field_at(x, z, 9.4, 9.0, NONE); _field_at(x - s, z + 1, 4.4, 3.4)
		"tarn": _field_at(x, z, 8.0, 8.0, NONE); _lake_at(x + s, z - 1, 4.8, 5.2)
		"steps": for l: Array in [[8.4, 2], [6.8, 4], [5.0, 6], [3.2, 9]]: _spread(x + (9.4 - l[0]) * s, z - (9.0 - l[0]) * 0.7, l[0], l[0], 2.8); for i in _b: gOwn[i] = 1; if f_rd[i] > 0.4: gL[i] = l[1]; gK[i] = MOOR if l[1] > 3 else TURF
		"tables": _field_at(x, z, 8.4, 8.4, NONE); _mesa(x + 1.5 * s, z + 2.0, 3.8, 5); _mesa(x + 0.5 * s, z - 6.4, 3.3, 7)
		"falls": _falls_at(s, z)
## The meadow before the castle, between the roads from 4 and 8 o'clock, where the three rivers have become one.
func _south_meadow() -> void:
	for i in _ids: if f_line[i] < 0 and f_raw[i] < 1.6: gOwn[i] = 1
	_p = _south; var m := _m; _m = 1; _wood(.26, 7.4, 2.4, 1.8); _wood(.20, -9.0, 2.0, 1.6); _field(.22, 2.6 * -m, 2.4, 2.2); _m = m
## What stands along a road that is led over: two spurs it winds round, a wood.
func _shore(k: int) -> void:
	var was := _p; var m := _m; _p = _lines[_lines.size() - _laid + k]; _m = _by[k]
	_bluff(-1, .24, 2.4, 4, 1.8); _bluff(1, .50, -2.4, 4, 1.8); _bluff(-1, .74, 1.6, 4, 1.6); _wood(.38, -9.0, 2.6, 1.6); _p = was; _m = m
## What the roads have closed in from all sides is a mountain between them, not a hole in the land.
func _pits() -> void:
	var a := NC; var b := 0; var c := NR; var d := 0
	for i in NN: if own[i] >= 0 or gOwn[i]: a = mini(a, i & 511); b = maxi(b, i & 511); c = mini(c, i >> 9); d = maxi(d, i >> 9)
	var out_ := PackedByteArray(); out_.resize(NN); out_.fill(0); var line := PackedInt32Array([(c - 1) * NC + a - 1]); out_[line[0]] = 1; var k := 0
	while k < line.size():
		var i := line[k]; k += 1; var o := (i & 1) * 6
		for e in 6:
			var v := i + OFF[o + e]; var x := v & 511; var y := v >> 9
			if out_[v] == 0 and own[v] < 0 and not gOwn[v] and x >= a - 1 and x <= b + 1 and y >= c - 1 and y <= d + 1: out_[v] = 1; line.append(v)
	for i in _ids: if out_[i] == 0 and own[i] < 0 and (i & 511) >= a and (i & 511) <= b and (i >> 9) >= c and (i >> 9) <= d: gOwn[i] = 1
## The rock between the two roads, where they come together: whoever stands there reaches both.
func _wedge(what: int, level: int, r: float) -> void:
	for k in range(1, _laid):
		var q := _lines[_lines.size() - _laid + k]; var n := q.size() / N; var side := signf(q[0] - _p[0]); var x := _p[_p.size() - N] + side * 9.5; var z := q[(n - 1) * N + 1] + 11.5; _table_at(x, z, r, level, 0, -1, false, what)

# ------------------------------------------------------------------ which cards there are, and where they fit
func turned(g: Gate) -> int: return 1 if g.a > 0 else -1          ## 1: it comes from the right, -1: from the left
func trunk() -> int:          ## the middle road: the one mouth that every other can be led to
	for i in mouths(): if _root(i) == 0: return i
	return -1
func _root(i: int) -> int:
	while gates[i].was >= 0: i = gates[i].was
	return i
func side_of(i: int) -> int: return 0 if _root(i) == 0 else 1 if gates[_root(i)].x > 0 else -1
func allowed(card: String) -> bool:
	var c := card_of(card); if c == null: return false
	if c.role == "join": return mouths().size() == 3 if card == "Three Kings' Meet" else mouths().size() > 1
	if c.role == "bend": return mouths().size() > 1
	return c.fork.is_empty() and c.level.is_empty() and not (c.once and card in names)
func turns_of(c: Card, i: int) -> Array:
	var g := gates[i]; var s := side_of(i); var deg := g.a / RAD
	if c.role == "join": return [0] if s != 0 else []
	if c.role == "bend": return [] if s == 0 or deg * s < 34 else [-70, -100, -130].map(func(t): return t * s).filter(func(t): return (deg + t) * s > -63 and (deg + t) * s < 48)
	return Array(c.turns).filter(func(t): return absf(t) < 23 and absf(deg + t) < 24) if s == 0 else Array(c.turns).filter(func(t): return absf(t) < 46 and (deg + t) * s > -46 and (deg + t) * s < 116)
func places(card: String, quick := false) -> Array:
	var o := []; if not allowed(card): return o
	var c := card_of(card)
	for i in mouths():
		for t: int in turns_of(c, i):
			for m: int in [1, -1]:
				if (_across(gates[trunk() if c.role == "join" else i], c, m)) and _fit3(card, i, t, m): o.append([i, t, m])
				if quick and o: return o
	return o
func fits(card: String, mouth: int, turn: int, m: int) -> bool:
	var c := card_of(card); return allowed(card) and gates[mouth].open and turn in turns_of(c, mouth) and _across(gates[trunk() if c.role == "join" else mouth], c, m) and not _fit3(card, mouth, turn, m).is_empty()
## How far along the valleys from gate `mouth` to every node there is.
func _from(mouth: int) -> PackedFloat64Array:
	_stamped(); var key := ["from", mouth]
	if _cache.has(key): return _cache[key]
	if _netted != _lines.size():
		_netted = _lines.size(); var n := gates.size() + 1; _net = []
		for a in n: var row := []; row.resize(n); row.fill(1e6); row[a] = 0.0; _net.append(row)
		for i in _lines.size(): var e: Array = _ends[i]; var L: float = _lines[i][_lines[i].size() - N + 5] - _lines[i][5] + e[2]; if L < _net[e[0]][e[1]]: _net[e[0]][e[1]] = L; _net[e[1]][e[0]] = L
		for k in n: for a in n: for b in n: _net[a][b] = minf(_net[a][b], _net[a][k] + _net[k][b])
	var o := PackedFloat64Array(); o.resize(_P.x.size()); var to: Array = _net[mouth + 1]
	for j in o.size(): var i := _pline[j]; var e: Array = _ends[i]; var a := _P.s[j] - _lines[i][5]; var L: float = _lines[i][_lines[i].size() - N + 5] - _lines[i][5]; o[j] = minf(a + to[e[0]], L - a + e[2] + to[e[1]])
	_cache[key] = o; return o
static func _inside(p: PackedFloat64Array) -> bool:
	for b in range(0, p.size(), N): if p[b + 1] > RIM: return false
	return true
## {} or what laying this card here would do: "ps" its lines, "way" the free way of its new mouth, "old" what other mouths have to change.
func _fit3(card: String, mouth: int, turn: int, m: int) -> Dictionary:
	_stamped(); var key := ["fit", card, mouth, turn, m]; var join_ := card_of(card).role == "join"
	if not _cache.has(key): _cache[key] = _led_over(card_of(card), mouth, m) if join_ else _laid_on(card_of(card), mouth, turn, m)
	if _cache[key] or join_ or side_of(mouth) != 0 or not _scarce(): return _cache[key]
	key = ["loose", card, mouth, turn, m]; if not _cache.has(key): _cache[key] = _laid_on(card_of(card), mouth, turn, m, true)
	return _cache[key]
## Fewer than two cards fit here: the middle road stands at the edge of where it may go and leans outward. Then it may go as far out as STRAY if it turns back at once. Only then, so what was offered and kept before stays as it was. The land knows it by itself: a kept run is laid again without its offers.
const STRAY := 24.0
func _scarce() -> bool:
	_stamped(); if not _cache.has("scarce"): offers(); _cache.erase("offers")          # while a kept run is laid, what was shown last is not known yet
	return _cache.scarce
func _laid_on(c: Card, mouth: int, turn: int, m: int, loose := false) -> Dictionary:
	var g := gates[mouth]; var p := _line(g, turn, c, false, 1.0, m, false, c.role != "bend" and side_of(mouth) != 0); var n := p.size() / N; var far := _from(mouth)
	if not _inside(p) or not _open(p, n / 3): return {}
	if side_of(mouth) == 0 and absf(p[p.size() - N]) > 14 and not (loose and absf(p[p.size() - N]) < STRAY and (g.a / RAD + turn) * p[p.size() - N] < 20.0): return {}          # the middle road stays in the middle: only so both others can reach it
	var t := Nodes.new().take(p, n / 2, n).boxed(); if not _apart(t, _add(t.s, -g.s), _P, far, 0.0): return {}
	return _ways([p], [mouth], _end(p, _lines.size()), g, far)
## The other mouths keep a free way north, and the new one gets its own.
func _ways(ps: Array, gone: Array, e: Gate, g: Gate, far: PackedFloat64Array) -> Dictionary:
	var o := {"ps": ps, "old": {}}; var done := []; var mine := []; for p: PackedFloat64Array in ps: mine.append(Nodes.new().take(p, 2, p.size() / N).boxed())
	for i in mouths():
		if i in gone: continue
		var x := gates[i]; var t := x.long; var st := _add(t.s, -x.s); var ok := true; var clear := []
		for q: Nodes in mine: clear.append([q, _far_off(q)])
		for k: Array in clear: if not _apart(t, st, k[0], k[1], 0.5): ok = false; break
		if not ok:
			clear.append([_P, _from(i)]); var ts := _way3(x, clear); if ts.is_empty(): return {}
			o.old[i] = ts; t = _found
		done.append(t)
	var L := e.s - g.s; var clear := [[_P, _add(far, L)]]; var own := Nodes.new().take(ps[0], 1, ps[0].size() / N - 3).boxed(); var sp := PackedFloat64Array(); for s in own.s: sp.append(e.s - s)
	clear.append([own, sp])
	for k in range(1, ps.size()): var q := Nodes.new().take(ps[k], 1, ps[k].size() / N).boxed(); var sq := PackedFloat64Array(); var end: float = ps[k][ps[k].size() - N + 5]; for s in q.s: sq.append(end - s + NEAR); clear.append([q, sq])
	for t: Nodes in done: clear.append([t, _far_off(t)])
	var ts := _way3(e, clear); if ts.is_empty(): return {}
	o.way = ts; return o
static func _far_off(t: Nodes) -> PackedFloat64Array: var o := PackedFloat64Array(); o.resize(t.x.size()); o.fill(1e6); return o
func _way3(g: Gate, clear: Array) -> PackedInt32Array:
	var deg := roundi(g.a / RAD)
	for lead: int in [0, 1, 2]:
		var ts := PackedInt32Array(); for _i in lead: ts.append(0)
		ts.append_array(_bow(deg)); var p := _along(g, ts, true); if not _inside(p) or not _open(p, p.size() / N / 3): continue
		var t := _straight(p); var st := _add(t.s, -g.s); var ok := true
		for c: Array in clear: if not _apart(t, st, c[0], c[1], 0.5): ok = false; break
		if ok: _found = t; return ts
	return PackedInt32Array()
static func _straight(p: PackedFloat64Array) -> Nodes:          # a way may be narrow: three of them lie side by side
	var o := _long(p); o.w.fill(W0); return o.boxed()
func _keep_way(g: Gate, ts: PackedInt32Array) -> void: super(g, ts); g.long = _straight(g.way.slice(N))

# ------------------------------------------------------------------ roads that are led together
var _laid := 1; var _by := [1, 1, 1]       # how many lines the piece has that is being laid, and which way round each of them lies
## The middle road goes on, and the side road (or both) is led into it NEAR units before its end. mouth: the side road that is asked about.
func _led_over(c: Card, mouth: int, m: int) -> Dictionary:
	var h := trunk(); var g := gates[h]; var who := mouths().filter(func(i): return i != h) if c.name == "Three Kings' Meet" else [mouth]
	for L: float in [23.0, 29.0, 35.0, 42.0, 50.0]:
		var d := Card.new(); for k: String in ["w", "river", "walls", "out", "road"]: d.set(k, c.get(k))
		d.L = L; var p := _line(g, -roundi(g.a / RAD), d, false, 0.8, m, false, false); var n := p.size() / N; if not _open(p, n / 3): continue
		var ps := [p]; var ok := true
		for i: int in who:
			var q := PackedFloat64Array()
			for k: PackedFloat64Array in [[0.36, 0.36], [0.45, 0.45], [0.36, 0.55], [0.55, 0.36], [0.55, 0.55], [0.7, 0.5], [0.5, 0.7]]:          # softer and wider curves, one after the other
				q = _lead(gates[i], p, c, side_of(i), k); if q.is_empty(): continue
				var t := Nodes.new().take(q, q.size() / N / 3, q.size() / N).boxed(); if _inside(q) and _open(q, q.size() / N / 3) and _beside(t, _add(t.s, -gates[i].s), _from(i), q[q.size() - N + 5] - gates[i].s + p[p.size() - N + 5] - NEAR - g.s, _from(h)): break
				q = PackedFloat64Array()
			if q.is_empty(): ok = false; break
			ps.append(q)
		if not ok: continue
		var t := Nodes.new().take(p, n / 2, n).boxed(); if not _apart(t, _add(t.s, -g.s), _P, _from(h), 0.0): continue
		var o := _ways(ps, [h] + who, _end(p, _lines.size()), g, _from(h)); if o.is_empty(): continue
		o.who = who; return o
	return {}
## As _apart, for a line that begins and ends at roads there are: the way to what stands there leads over either end. on: from its beginning, by its own length and what is left to the middle mouth.
func _beside(t: Nodes, st: PackedFloat64Array, far: PackedFloat64Array, on: float, far2: PackedFloat64Array) -> bool:
	for i in t.x.size():
		for j in _P.x.size():
			var dx := t.x[i] - _P.x[j]; var dz := t.z[i] - _P.z[j]; var q := dx * dx + dz * dz; if q > 1200.0: continue
			var d := sqrt(q) + 1e-6; if d < minf(t.w[i] + _P.w[j] + RIDGE + 5 * absf(dz) / d, 0.54 * minf(st[i] + far[j], on - st[i] + far2[j])) - 4.0: return false          # (their ridge may be a little lower than elsewhere)
	return true
## The line from a side mouth into the new middle road p: a soft curve that comes in nearly at a right angle and crosses its lane.
func _lead(g: Gate, p: PackedFloat64Array, c: Card, side: int, k: PackedFloat64Array) -> PackedFloat64Array:
	var len := p[p.size() - N + 5] - p[5]; var u := 1.0 - NEAR / len; var bx := _node(p, u, 0) - 3.2 * side; var bz := _node(p, u, 1); _trig(g.a); var ax := _s; var az := -_c; _trig(-87.0 * RAD * side); var ex := _s; var ez := -_c
	var gap := sqrt((bx - g.x) * (bx - g.x) + (bz - g.z) * (bz - g.z))
	var x1 := g.x + ax * gap * k[0]; var z1 := g.z + az * gap * k[0]; var x2 := bx - ex * gap * k[1]; var z2 := bz - ez * gap * k[1]; var fine := PackedFloat64Array(); var way := PackedFloat64Array(); var L := 0.0
	for i in 121:
		var t := i / 120.0; var r := 1.0 - t; fine.append(r * r * r * g.x + 3 * r * r * t * x1 + 3 * r * t * t * x2 + t * t * t * bx); fine.append(r * r * r * g.z + 3 * r * r * t * z1 + 3 * r * t * t * z2 + t * t * t * bz)
		if i: var dx := fine[i * 2] - fine[i * 2 - 2]; var dz := fine[i * 2 + 1] - fine[i * 2 - 1]; L += sqrt(dx * dx + dz * dz)
		way.append(L)
	if L > LONG or L < 18.0: return PackedFloat64Array()
	var n := int(floorf(L / 1.5 + 0.5)); var o := PackedFloat64Array(); o.resize((n + 1) * N); o.fill(0.0); var j := 0; var lx := ax; var lz := az
	for i in n + 1:
		var at := L * i / n
		while j < 119 and way[j + 1] < at: j += 1
		var t := (at - way[j]) / (way[j + 1] - way[j]); var b := i * N; var v := i / float(n); o[b] = fine[j * 2] + (fine[j * 2 + 2] - fine[j * 2]) * t; o[b + 1] = fine[j * 2 + 1] + (fine[j * 2 + 3] - fine[j * 2 + 1]) * t
		var dx := fine[j * 2 + 2] - fine[j * 2]; var dz := fine[j * 2 + 3] - fine[j * 2 + 1]; var q := sqrt(dx * dx + dz * dz); dx /= q; dz /= q
		if i == 0: dx = ax; dz = az
		if i > 1 and absf(lx * dz - lz * dx) > 0.19: return PackedFloat64Array()          # a bend tighter than its own floor is wide
		lx = dx; lz = dz; _trig(PI * v); var hump := _s * _s; o[b + 2] = g.a; o[b + 3] = g.w + (W0 - g.w) * _smooth(v) + (c.w - 1.5 - W0) * hump; o[b + 4] = v; o[b + 5] = g.s + at; o[b + 12] = -dz; o[b + 13] = dx
		var rs := 1.0 if g.rv > 0 else -1.0; o[b + 6] = _through(g.rv, PackedFloat64Array([0.25, 7.6, 0.5, 4.0, 0.76, 7.2]), rs, 2.0 * rs, v); o[b + 7] = g.rw + (2.4 - g.rw) * _smooth(v * 1.6); var ls := 1.0 if g.lv > 0 else -1.0; o[b + 8] = g.lv + (2.2 * ls - g.lv) * _smooth(v); o[b + 9] = c.walls[0] * hump; o[b + 10] = c.walls[1] * hump
	return o
## Of a home the three roads that come together before the castle; of a piece that joins roads the middle one and those that are led into it.
func _roads(ps: Array[PackedFloat64Array], c: Card, m: int) -> Array[PackedFloat64Array]:
	if ps.size() == 1: return super(ps, c, m)
	var o: Array[PackedFloat64Array] = []; _mid = PackedInt32Array([0, 0, 0])
	for k in ps.size():
		var p := ps[k]; var L := p[p.size() - N + 5] - p[5]; var is_home := c.role == "arm"; var pts: PackedFloat64Array = _drawn[k].road if is_home else c.road2 if k else c.road; var by: int = m if is_home else _by[k]; var a := p[8]; var z := p[p.size() - N + 8]
		var u := PackedFloat64Array([0.0, 1.6 / L]); var v := PackedFloat64Array([a, a]); var way := PackedFloat64Array()
		for i in range(0, pts.size(), 2): u.append(pts[i]); v.append(pts[i + 1] * by)
		u.append(1 - 2.4 / L); u.append(1.0); v.append(z); v.append(z)
		for i in u.size(): _at_uv(p, u[i], v[i], way)
		o.append(_curve(way, PackedInt32Array()))
	return o
func add(card: String, mouth: int, turn: int, m: int) -> Piece:
	if card_of(card) == null or mouth < 0 or mouth >= gates.size() or not fits(card, mouth, turn, m): return null
	var c := card_of(card); var fit := _fit3(card, mouth, turn, m); var join_ := c.role == "join"; var h := trunk() if join_ else mouth; var g := gates[h]; var who: Array = fit.get("who", []); var segs := PackedInt32Array(); var moved: Array[Gate] = []; var J := gates.size()
	_laid = fit.ps.size(); _by = [m, 1, 1]; var up := _up[g.seg]
	for k in _laid:
		var i := _lines.size(); segs.append(i); var from: int = who[k - 1] if k else h; _par.append(gates[from].seg); _up.append(_up[gates[from].seg] | (1 << i)); _lines.append(fit.ps[k]); _ends.append([from + 1, J + 1, NEAR if k else 0.0]); up |= _up[i]
		if k: _by[k] = -1 if gates[from].lv > 0 else 1
	var e := _end(fit.ps[0], segs[0]); gates.append(e); var also: Array[Vector2i] = []; var tails := []
	for i: int in [h] + who: gates[i].open = false; if i != h: also.append(cell_of(gates[i].cell))
	for i: int in fit.old: if fit.old[i] != gates[i].turns: moved.append(gates[i]); _keep_way(gates[i], fit.old[i])
	_keep_way(e, fit.way); var alone := _up[segs[0]]; if join_: _up[segs[0]] = up          # while it is laid all these valleys are one
	_grow(segs, c, m, OWN); _up[segs[0]] = alone; log.append([card, mouth, turn, m]); _doors(h)
	for k in who.size():          # the end of a road nobody comes along any more
		var x := _end(fit.ps[k + 1], segs[k + 1]); x.open = false; x.was = who[k]; x.cell = _chain[k + 1][-1]; x.tail = [_tail(x, 1), _tail(x, 2)]; idle.append(gates.size()); gates.append(x); var l := Array(x.tail[0]); var cut := 0; for i in l.size(): if l[i] in e.tail[0]: cut = i
		last.led.append(l.slice(cut).map(func(v): return cell_of(v)))          # from where it meets the new road, not from beyond it
	_misty(_mist_round(last.cells, moved)); _hand_over([J]); last.closed = cell_of(gates[mouth].cell); if join_: also.append(cell_of(g.cell)); also.erase(last.closed)
	last.also = also
	if goods: Goods.lay(self, last)
	if sites: Sites.seat(self, last)
	return last
## What a join does to the numbers: how long each of the roads was that are led together, the middle one first.
func describe(card: String, mouth: int, turn: int, m: int) -> Dictionary:
	var d := super(card, mouth, turn, m); if d.get("role", "") == "join": d.joined = ([trunk()] + _fit3(card, mouth, turn, m).who).map(steps)
	return d
## The roads that were led over: they still lie there, from where they came in to the castle. Stops, as milestones() gives them.
func old_roads() -> Array: return idle.map(milestones)
const STUMP := 7                          ## hexagons: a shorter piece of an old road leads nowhere, grass grows over it
## What of a piece of old road still lies there: every stretch off the walked roads that is no stump, with the step at either end that ties it to one of them.
static func lasting(p: Array[Vector2i], on: Dictionary) -> Array:
	var o := []; var from := 0
	for i in p.size() + 1:
		if i < p.size() and not on.has(p[i]): continue
		if i - from >= STUMP: o.append(p.slice(maxi(from - 1, 0), i + 1))
		from = i + 1
	return o
## Their paving, from where it meets a road that is still walked (no stump goes on behind it, no gap stays before it) to the castle.
static func stones(w: World, old: Array, live: Array) -> Array:
	var on := {}; for l in live: for v in l: on[v] = true
	var o := []
	for l: Array in old:
		var p := Grow.way(w, l); if p.size() < 2: continue
		var k := range(p.size() / 2).filter(func(i): return on.has(p[i])); var q: Array[Vector2i] = []
		if k: p = p.slice(k[0])
		else:
			var near := on.keys().filter(func(v): return Hex.dist(v, p[0]) < 14); near.sort_custom(func(a, b): return Hex.dist(a, p[0]) < Hex.dist(b, p[0]))
			for v in near.slice(0, 6): q = w.lay(v, p[0]).duplicate(); if q.size() > 1 and q.size() < 24: break
			if q.size() > 1 and q.size() < 24: q.append_array(p.slice(1)); p = q
		o.append_array(lasting(p, on))
	return o

# ------------------------------------------------------------------ the offer
## One of the three always goes on toward one gate for all: it joins roads where that is possible, else it bends one. The other two tempt with what the growing valley knows, at any mouth.
func offers() -> PackedStringArray:
	_stamped(); if _cache.has("offers"): return _cache.offers
	var again := not passed.is_empty(); if again: var p := passed; passed = PackedStringArray(); offers(); _cache.erase("offers"); passed = p          # whether land is scarce here the first three decide: a kept run is laid without knowing that there were others
	else: _cache.scarce = false
	var rng := Dice.new([seed_, log.size(), 8 if again else 7]); var may := []; var w := {}; var o := []; var late := names.slice(-3); var room := false
	for k: String in CARDS.keys() + MORE.keys():
		if not allowed(k) or k in passed: continue
		var c := card_of(k); var q := c.often
		for _i in names.count(k): q = q * 45 / 100
		if k in shown and c.role != "join": q = q / 4
		may.append(k); w[k] = maxi(1, q * 12 / 100 if k in late else q)
	for k in late: if card_of(k) and card_of(k).role == "room": room = true
	if not (_draw(may.filter(func(k): return k == "Three Kings' Meet"), w, o, rng) or _draw(may.filter(func(k): return card_of(k).role == "join"), w, o, rng)): _draw(may.filter(func(k): return card_of(k).role == "bend"), w, o, rng)
	may = may.filter(func(k): return card_of(k).role != "join")
	var bends := may.filter(func(k): return card_of(k).role == "bend")
	if o and mouths().size() == 3 and o[0] != "Three Kings' Meet": if not goods or o.any(Goods.rich) or not _draw(bends.filter(Goods.rich), w, o, rng): _draw(bends, w, o, rng)          # join these two now, or bend the third road first and join all at once
	may = may.filter(func(k): return card_of(k).role != "bend" or o.is_empty() or card_of(o[0]).role == "join")
	if goods: _worth(may, w, o, rng)          # beside the road that goes on: one clearly strong and one clearly rich, as in the growing valley
	if not room and o.size() < 2: _draw(may.filter(func(k): return card_of(k).role == "room"), w, o, rng)
	while o.size() < 3:
		var seen := o.map(func(k): return card_of(k).role); var did := o.map(func(k): return card_of(k).does); var fresh := may.filter(func(k): return not card_of(k).does in did)
		if not _draw(fresh.filter(func(k): return not card_of(k).role in seen), w, o, rng) and not _draw(fresh, w, o, rng) and not _draw(may, w, o, rng): break
	if o.size() < 2 and not again:
		_cache.scarce = true; may = w.keys().filter(func(k): return card_of(k).role != "join")
		while o.size() < 3:
			var did := o.map(func(k): return card_of(k).does)
			if not _draw(may.filter(func(k): return not card_of(k).does in did), w, o, rng) and not _draw(may, w, o, rng): break
	var out_ := PackedStringArray(rng.permutation(o.size()).map(func(i): return o[i])); _cache.offers = out_; return out_
## In seven of ten draws the rich one brings what this run has got few of (Grow._deal). A road that goes on may be the rich one itself.
func _worth(may: Array, w: Dictionary, o: Array, rng: Dice) -> void:
	var few := Goods.short(self); var need := func(k): return Goods.gives(k, few) >= (Goods.PATCH if few == "wheat" else 2)
	if o.size() < 3 and not o.any(Goods.strong): _draw(may.filter(Goods.strong), w, o, rng)
	if few == "" or rng.integers(10) > 6: need = Goods.rich
	if o.size() < 3 and not o.any(need) and not (_draw(may.filter(need), w, o, rng) or o.any(Goods.rich)): _draw(may.filter(Goods.rich), w, o, rng)
## How a card lies before the player turns it (Choose): a side road leans thirty degrees past north, toward the middle one, where the next piece joins them best; the middle one goes straight on.
func wish(m: int) -> int: return roundi(-gates[m].a / RAD) - 30 * side_of(m)
## [the gate the picture goes to, which place of each card]: to where roads are joined, else to where one is bent, else to a side road, for only that one has to come nearer. What does not fit there shows itself at the gate where it lies best.
func first_places(l: Array) -> Array:
	var lead := -1; for r in ["join", "bend"]: for i in l.size(): if lead < 0 and l[i].role == r: lead = i
	var cost := func(d: Dictionary) -> float: return absf(d.turn - wish(d.mouth)) + 4.0 * d.get("hidden", 0.0) + (60.0 if side_of(d.mouth) == 0 and d.role != "join" else 0.0)
	var best := func(c: Dictionary, m: int) -> int:
		var o := -1
		for k in c.at.size(): if (m < 0 or c.at[k].mouth == m) and (o < 0 or cost.call(c.at[k]) < cost.call(c.at[o])): o = k
		return o
	var m := -1; if lead >= 0: m = l[lead].at[best.call(l[lead], -1)].mouth
	else: var low := INF; for c: Dictionary in l: var d: Dictionary = c.at[best.call(c, -1)]; if cost.call(d) < low: low = cost.call(d); m = d.mouth
	return [m, l.map(func(c): var k: int = best.call(c, m); return k if k >= 0 else best.call(c, -1))]
## What one takes who wants a single gate (bots and tests): what brings roads together, else what bends one, turned so that the next join fits best. wait: both side roads first, then all at once.
func aim(wait := false) -> Array:
	var best := []; var top := -INF
	for k in offers():
		var c := card_of(k)
		for q: Array in places(k):
			var s := 100.0 if k == "Three Kings' Meet" else (10.0 if wait and mouths().size() == 3 else 60.0) if c.role == "join" else 0.0
			if c.role != "join":
				var x: Gate = gates[q[0]]; var deg: float = x.a / RAD; var side := side_of(q[0]); s = (30.0 if c.role == "bend" else 0.0) - absf((deg + q[1]) * side + 30.0) * 0.1 if side else -40.0
			if s > top: top = s; best = [k] + q
	return best
