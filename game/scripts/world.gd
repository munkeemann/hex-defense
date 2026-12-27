class_name World
extends RefCounted
## The valley as rules only (no pictures): heights, what stands where, who can walk where, what a tower can reach.
const WALLS := ["castle", "forest", "crystal", "rocks", "marshal", "ice", "tarn", "king", "oak", "pier", "ruin", "cutstone", "ore", "site"]        ## nobody walks here
var land: Land
var h := {}                 ## cell -> level now, -2..20 (land.h is how it was made)
var feat := {}              ## cell -> one of WALLS, "portal" or "bridge"
var occ := {}               ## cell -> the first hexagon of the building that stands on it
var base := {}              ## cell -> key of the tower on whose floor others may stand (Tower.key): nobody walks there, but it is free to build on

func _init(l: Land = null) -> void:
	land = l if l else Land.from(Valley); _settle(land.h, land)
	for v in [land.castle] + range(6).map(func(d): return Hex.next(land.castle, d)): feat[v] = "castle"
	for v in land.spawn: feat[v] = "portal"
	feat[land.marshal] = "marshal"; _index()
	if l == null:
		var all := []; for s in land.spawn: for k: Array in [[1, false], [2, false], [1, true]]: all.append([lay(s, land.gate, k[0], k[1]), k[0], k[1]])
		fix(all)          # the first valley: its roads lie from the start (a run lays its own: Run.lay_roads)
## The land grows by a piece (see Land.extend). Gives back the new cells; Board.grow() shows them. Only what is new is worked out.
func extend(piece: Land) -> Array[Vector2i]:
	var fresh := land.extend(piece); var on := {}; for v in fresh: on[v] = true
	_settle(on, piece); _index_more(fresh); return fresh
func _settle(on: Dictionary, from: Land) -> void:
	for v in on: h[v] = land.h[v]
	for k in ["forest", "crystal", "rocks", "bridge", "ice", "tarn"]: for v in from.get(k): if on.has(v): feat[v] = k
	for k: Array in from.kings: for v in [k[0]] + range(6).map(func(d): return Hex.next(k[0], d)): feat[v] = "king"
	for v in from.spawn: if on.has(v): feat[v] = "portal"
	for v in from.moor: moor[v] = true
	for v in from.lawn: lawn[v] = true
var moor := {}              ## land.moor and land.lawn as sets
var lawn := {}
# What only a run knows (run.gd fills it after every change of the land). In the first valley all of it stays empty.
var kept := {}              ## cell -> why nobody builds or digs there: right before their gates
var loose := false          ## loose rock and old stones feed a mine beside them
var wheat := {}             ## golden fields (Goods): a farm beside them earns more. One may build in them, then that hexagon is gone
var brook := {}             ## fords and brooks in high valleys, where the water stands at the height of the ground (Grow.Piece.extra)
## Does one wade here? In a brook as long as nobody has raised its bed: dug deeper it is water still.
func wades(v: Vector2i) -> bool: return h[v] < 0 or brook.has(v) and h[v] <= land.h[v]

# ------------------------------------------------------------------ changing it: only through these, so the ways below stay true
func set_level(v: Vector2i, l: int) -> void: _dig(v, l); _stale()
func _dig(v: Vector2i, l: int) -> void:
	_give_way([v], true); h[v] = l; var i: int = _id[v]; _lv[i] = l; _join(i)
	for k: int in _steps:
		_price(k, i)
		for d in 6: var u := Hex.next(v, d); if _id.has(u): _price(k, _id[u]); if _low.has(u): _price(k, _low[u])
## A building stands on these hexagons; every one of them remembers the first.
func build(cells: Array[Vector2i]) -> void:
	for v in cells: occ[v] = cells[0]; _shut[_id[v]] = -1
	_give_way(cells, false); _stale()
func floor_(cells: Array[Vector2i], key: Vector2i) -> void:
	for v in cells: base[v] = key; _shut[_id[v]] = -1
	_give_way(cells, false); _stale()
func clear(cells: Array[Vector2i]) -> void:
	for v in cells: occ.erase(v); _shut[_id[v]] = -1 if blocked(v) else FAR
	_give_way(cells, true); _stale()
## Does a big building stand here? Its paving lies on this hexagon.
func paved(v: Vector2i) -> bool: return occ.has(v) and (occ[v] != v or range(6).any(func(d): return occ.get(Hex.next(v, d)) == v))
func _stale() -> void: _ways = {}; _roads = {}; age += 1
var age := 0          ## goes up whenever the land or a building has changed: what somebody has worked out from them holds as long as it stays
## A day starts again: heights as they were, nothing built. Land that came later stays.
func put_back(heights: Dictionary) -> void: h.merge(heights, true); occ.clear(); base.clear(); _index()

# ------------------------------------------------------------------ their roads: part of the land, like its rivers
## Neither is ever moved by an order of the player: the paved road with its stairs, bridges and fords, and all water. (Who climbs or floats leaves it here and there: such a trail does give way, see below.) A road is laid when its land comes, in pieces from stop to stop and between two forks (Run.legs), and from then on it is only looked up: whatever is dug or built, they walk where they walked. New land lays new pieces and leaves the old ones alone. Kept with the run.
var laid := {}              ## [from, to, climb, floats] -> that piece of road; with a fifth word: [..., 0 or 1] the way that is left where one of the two sides of a fork is shut
var fixed := {}             ## every hexagon of the paved roads -> why nothing is built or dug there (ROAD)
var stones := {}            ## the old roads that nobody walks any more (Three Roads): one may build on them, not dig
const ROAD := "Roads are fixed"
const OLD := "Old road under it"          ## its stones are gone here since somebody has built on it
const WATER := "Water is fixed"
## A piece of road. The first time it is looked for on the land as it lies then, and laid for good; a trail lies there as long as nobody disturbs it.
func lay(from: Vector2i, to: Vector2i, climb := 1, floats := false) -> Array[Vector2i]:
	var key := [from, to, climb, floats]; if not laid.has(key): laid[key] = _search(from, to, climb * 2 + int(floats), false)
	return trail(key) if strays(climb, floats) else laid[key]
## The same past these hexagons (shut), the other side of a fork: which = the side that is shut.
func lay_past(from: Vector2i, to: Vector2i, shut: Dictionary, which: int) -> Array[Vector2i]:
	var key := [from, to, 1, false, which]; if laid.has(key): return laid[key]
	var on: Array = shut.keys().filter(func(v): return _id.has(v)); var was := on.map(func(v): return _shut[_id[v]]); for v in on: _shut[_id[v]] = -1
	laid[key] = _search(from, to, 2, false); for i in on.size(): _shut[_id[on[i]]] = was[i]
	return laid[key]
## All of them are known: [[way, climb, floats], ...]. Only what is paved stays free.
func fix(ways: Array) -> void:
	fixed = {}; for q: Array in ways: if not strays(q[1], q[2]): for v: Vector2i in q[0]: fixed[v] = ROAD
# ---- trails: who climbs or floats leaves the paved road, and there the player may build and dig (owner, 25 December 2026: "only the road unchangeable")
## A trail lies as it was laid until something stands on it or its ground is dug; then it is the quickest way on the land as it is now, and it comes back when all is as it was. So it hangs on nothing but the land and what stands there, and a kept run needs no word about it. The paved road is always open to them: nobody can be walled in.
static func strays(climb: int, floats: bool) -> bool: return climb > 1 or floats
var strayed := 0            ## goes up whenever a trail may lie elsewhere,
var moved := {}             ## and which one it was: as laid -> strayed then
var afresh := 0             ## strayed when all of them were forgotten
var _trails := {}           ## as laid -> [its way now, what it costs; -1: it lies as it was laid]
func trail(key: Array) -> Array[Vector2i]:
	if not _trails.has(key):
		var p: Array[Vector2i] = laid[key]; var whole := range(1, p.size() - 1).all(func(i): return _shut[_id[p[i]]] > 0 and h[p[i]] == land.h[p[i]])
		if whole: _trails[key] = [p, -1]
		else: p = _search(key[0], key[1], key[2] * 2 + int(key[3]), false, true); _trails[key] = [p, _paid]
	return _trails[key][0]
## Something changed on these hexagons: only the trails it can matter to are looked for anew. opens: it may also have opened a shorter way; that would lead over one of them, and no step costs less than a thousand.
func _give_way(cells: Array, opens: bool) -> void:
	var l := _trails.keys().filter(func(k): return _minds(k, cells, opens)); if l: strayed += 1; for k in l: _trails.erase(k); moved[k] = strayed
func _forget() -> void: _trails = {}; strayed += 1; afresh = strayed
func _minds(key: Array, cells: Array, opens: bool) -> bool:
	var q: Array = _trails[key]; for v in cells: if q[0].has(v) or opens and q[1] >= 0 and ((Hex.dist(key[0], v) + Hex.dist(v, key[1])) * 1000 <= q[1] or laid[key].has(v)): return true
	return false
## As if something stood on these hexagons already (up = 0), or as if the one were dug: what is asked of the ways now is what they would be, until back(). false = no trail cares, and there is nothing to take back.
var _real := []
func suppose(cells: Array[Vector2i], up: int) -> bool:
	if _real or cells.any(func(v): return not _id.has(v)) or not _trails.keys().any(func(k): return _minds(k, cells, up != 0)): return false
	_real = [_trails, _ways, cells, up, cells.map(func(v): return _shut[_id[v]])]; _trails = _trails.duplicate(); _ways = _ways.duplicate(); _ways.erase("drill")
	if up: _dig(cells[0], h[cells[0]] + up)
	else: for v in cells: _shut[_id[v]] = -1
	if up == 0: _give_way(cells, false)
	return true
func back() -> void:
	var r := _real; _real = []; if r[3]: _dig(r[2][0], h[r[2][0]] - r[3])
	for i in r[2].size(): _shut[_id[r[2][i]]] = r[4][i]
	strayed += 1; for k in r[0]: if not _trails.has(k) or not is_same(_trails[k], r[0][k]): moved[k] = strayed
	_trails = r[0]; _ways = r[1]
## Is this water of any kind, a ford, a brook in high land or a mountain lake?
func wet(v: Vector2i) -> bool: return wades(v) or feat.get(v, "") == "tarn"

## What a level looks like: 0 light turf, 1 deep green, 2 golden grass, 3 brown rock, 4 grey crag, 5 snow. High land takes several levels for each.
static func look(l: int) -> int: return l if l < 0 else Valley.LOOKS[mini(l, Valley.LOOKS.size() - 1)]
## The same for a cell, and what only some cells are: 6 table top (moor), 7 glacier.
func skin(v: Vector2i) -> int: return 6 if moor.has(v) else 0 if lawn.has(v) else 7 if feat.get(v, "") == "ice" else look(h[v])
## Called by its height, not by its colours: the words then agree with what may be built there.
func name_of(v: Vector2i, dig := 0) -> String:
	var f: String = feat.get(v, "")
	return Data.PLACES[f] if f in ["bridge", "tarn", "ice"] else "Table top" if moor.has(v) else "High meadow" if lawn.has(v) and h[v] > 3 else Data.land_name(h[v] + dig)
## Steep ground carries light towers only; table tops are flat however high they lie.
func steep(v: Vector2i) -> bool: return skin(v) in [4, 5]
func footing(v: Vector2i) -> bool: return skin(v) in [3, 4, 5]
## Rock a mine on v can be driven into: bare rock, or the wall of a table mountain that rises beside it.
func is_face(u: Vector2i, v: Vector2i) -> bool: return h.has(u) and (footing(u) or moor.has(u) and h[u] > h[v] or loose and feat.get(u, "") in ["rocks", "pier", "ruin", "cutstone", "ore"])
func faces(v: Vector2i) -> int: return near(v, is_face.bind(v))
func golden(v: Vector2i) -> int: return near(v, func(u): return wheat.has(u) and not occ.has(u) and fixed.get(u, "") != ROAD)
## The same, and also where something is only supposed to stand (suppose): what the hand is shown has to be what comes.
func shut(v: Vector2i) -> bool: return _shut[_id[v]] < 0
func blocked(v: Vector2i) -> bool: return occ.has(v) or base.has(v) or feat.get(v, "") in WALLS

## Height feet stand at on a level. In water people use the stepping stones; floaters glide over it.
static func foot(l: int) -> float: return l * Hex.LEVEL if l >= 0 else Hex.WATER + 0.05
func ground(v: Vector2i) -> float: return foot(h[v])
func pos(v: Vector2i) -> Vector3:
	var c := Hex.centre(v)
	return Vector3(c.x, ground(v), c.y)

# ------------------------------------------------------------------ the way on foot
## Every cell has a number, and so has the ground below each bridge cell: one may walk over the bridge and under it. One search on 1,200 cells takes about a millisecond, and answers are kept until something changes.
const FAR := 1 << 40
var _id := {}                              ## cell -> number
var _low := {}                             ## bridge cell -> number of the ground below it
var _at: Array[Vector2i] = []
var _lv := PackedInt32Array()              ## level at each number
var _nb := PackedInt32Array()              ## 6 per number: the neighbours, -1 where the land ends
var _shut := PackedInt64Array()            ## FAR where one may walk, -1 where something stands
var _steps := {}                           ## climb * 2 + floats -> the price of each step, a thousand for a plain one
var _ways := {}                            ## answers, kept until something changes
func _index() -> void:
	_id = {}; _low = {}; _at = []; _steps = {}; _forget(); _stale()
	for v: Vector2i in h: _id[v] = _at.size(); _at.append(v)
	for v: Vector2i in land.under: _low[v] = _at.size(); _at.append(v)
	var n := _at.size(); _lv.resize(n); _nb.resize(n * 6); _shut.resize(n)
	for i in n: var v := _at[i]; _lv[i] = h[v] if i < h.size() else land.under[v]; _shut[i] = -1 if blocked(v) else FAR
	for i in n: _join(i)
## The land has grown: the new hexagons get the next numbers, and only their neighbours are joined anew. If anything else has changed unseen, everything is numbered again.
func _index_more(fresh: Array[Vector2i]) -> void:
	var n0 := _at.size(); var same := land.under.is_empty() and n0 + fresh.size() == h.size()
	if same: for i in n0: if _lv[i] != h[_at[i]] or (_shut[i] < 0) != blocked(_at[i]): same = false; break
	if not same: _index(); return
	_forget(); _stale(); for v in fresh: _id[v] = _at.size(); _at.append(v)
	var n := _at.size(); _lv.resize(n); _nb.resize(n * 6); _shut.resize(n); var edge := {}
	for i in range(n0, n): var v := _at[i]; _lv[i] = h[v]; _shut[i] = -1 if blocked(v) else FAR
	for i in range(n0, n):
		_join(i)
		for d in 6: var j := _nb[i * 6 + d]; if j >= 0 and j < n0: edge[j] = true
	for j: int in edge: _join(j)
	for k: int in _steps:
		var s: PackedInt64Array = _steps[k]; s.resize(n * 6); _steps[k] = s
		for i in range(n0, n): _price(k, i)
		for j: int in edge: _price(k, j)
## Next to a bridge one comes to whichever of its two floors is nearer in height.
func _join(i: int) -> void:
	for d in 6:
		var u := Hex.next(_at[i], d); var j: int = _id.get(u, -1)
		if _low.has(u) and absi(_lv[_low[u]] - _lv[i]) < absi(_lv[j] - _lv[i]): j = _low[u]
		_nb[i * 6 + d] = j
func _price(kind: int, i: int) -> void:
	var s: PackedInt64Array = _steps[kind]; var climb := kind >> 1; var floats := kind & 1 == 1; var a := maxi(_lv[i], -1)
	for d in 6:
		var j := _nb[i * 6 + d]; var b := _lv[j] if j >= 0 else -9; var up := maxi(b, -1) - a
		s[i * 6 + d] = FAR if j < 0 or (b <= -2 and not floats) or absi(up) > climb else 1000 + 1200 * maxi(up, 0) + (0 if floats or b >= 0 else 1000) + d + (0 if _at[j] in land.high_road else 8)      # d and the liked cells: equal roads are not a matter of luck

## The quickest way as the land lies now, for whoever is no enemy (they walk what is laid: lay). climb: the tallest step it can take (1 = slopes only). float: crosses deep water. The answer is shared: do not change it.
func path(from: Vector2i, to: Vector2i, climb := 1, floats := false, ignore_blocks := false) -> Array[Vector2i]:
	var key := [from, to, climb, floats, ignore_blocks]
	if not _ways.has(key): _ways[key] = _search(from, to, climb * 2 + int(floats), ignore_blocks)
	return _ways[key]
## firm: of ways that cost the same always the same one, by where they lie, not by the order in which they were found. So a trail stays when something is built beside it, and is the same after loading.
var _paid := 0                             ## what the last one costs
func _search(from: Vector2i, to: Vector2i, kind: int, ignore_blocks: bool, firm := false) -> Array[Vector2i]:
	var out: Array[Vector2i] = []; var n := _at.size()
	if not _id.has(from) or not _id.has(to): return out
	if not _steps.has(kind):
		var s := PackedInt64Array(); s.resize(n * 6); _steps[kind] = s
		for i in n: _price(kind, i)
	var start: int = _id[from]; var goal: int = _id[to]; var nb := _nb; var steps: PackedInt64Array = _steps[kind]; var cost := _shut.duplicate(); var came := PackedInt32Array(); came.resize(n)
	if ignore_blocks: cost.fill(FAR)
	cost[goal] = FAR; cost[start] = 0
	var trays := []; for i in 32: trays.append(PackedInt32Array())          # by whole price: no step costs less than 1, so a tray is final once it is reached, nor more than 31, so they can go round
	trays[0].append(start); var left := 1; var b := 0
	while left > 0 and cost[goal] >= b * 1000:
		var tray: PackedInt32Array = trays[b & 31]; trays[b & 31] = PackedInt32Array(); left -= tray.size()
		for u in tray:
			var c := cost[u]; var e := u * 6
			if c / 1000 != b: continue                 # found a cheaper way meanwhile
			for i in range(e, e + 6):
				var p := c + steps[i]
				if p >= FAR: continue
				var v := nb[i]
				if p < cost[v]: cost[v] = p; came[v] = u; trays[(p / 1000) & 31].append(v); left += 1
		b += 1
	_paid = cost[goal]
	if cost[goal] >= FAR: return out
	if firm:
		var x := goal
		while x != start:
			var best := -1
			for d in 6:
				var v := Hex.next(_at[x], d)
				for u: int in [_id.get(v, -1), _low.get(v, -1)]:
					if u < 0 or cost[u] < 0 or best >= 0 and _at[best] <= _at[u]: continue
					for i in range(u * 6, u * 6 + 6): if nb[i] == x and cost[u] + steps[i] == cost[x]: best = u; break
			came[x] = best; x = best
	var w := goal
	while w != start: out.append(_at[w]); w = came[w]
	out.append(from); out.reverse(); return out
## The level a walker has at step i of a path: on a bridge or below it, whichever is nearer to where it came from.
func level_on(p: Array, i: int) -> int:
	var v: Vector2i = p[i]
	if not land.under.has(v) or i == 0: return h[v]
	var from := level_on(p, i - 1); return land.under[v] if absi(land.under[v] - from) < absi(h[v] - from) else h[v]

# ------------------------------------------------------------------ what a tower can hit
## Cells a tower can hit from the hexagons it shoots from (guns), and for each how many hexagons further that is than its own reach: 0 = in reach anyway, more = only thanks to its height. +1 cell of range per level it stands above the target, 3 at most; higher ground blocks a straight shot, a bridge only where its stone is.
## front, arc: it sees only so many degrees round that direction (360 = all round, 0 = one straight row of hexagons). too_near: closer than that to any of its guns it cannot shoot. only: nobody asks about any other hexagon (the bots look at the roads alone).
func reach(on: Array[Vector2i], base: int, lob := false, guns: Array[Vector2i] = [], front := Vector2.ZERO, arc := 360, too_near := 0, only := {}) -> Dictionary:
	var from := guns if guns else on; var top := -2; for t in from: top = maxi(top, h[t])
	return _struck(on, _fan(on, from, base + clampi(top + 1, 0, 3), front, arc, too_near), base, lob, only)
## A range painted by hand: exactly these hexagons, as far as the land has them. No height makes it wider, and nothing is owed to height. lob: whatever stands between does not matter, else one of its guns must see the hexagon, as in reach().
func painted(on: Array[Vector2i], cells: Array[Vector2i], lob := false, guns: Array[Vector2i] = [], only := {}) -> Dictionary: return _struck(on, _strokes(on, guns if guns else on, cells), 99, lob, only)
## What the land leaves of a fan (_fan, _strokes).
func _struck(on: Array[Vector2i], fan: Array, base: int, lob: bool, only: Dictionary) -> Dictionary:
	var out := {}; var o := on[0]; var under: Dictionary = land.under; var tall := {}; var top := -99          # how high each gun stands, asked once
	for t in on: var ht: int = h[t]; tall[t - o] = ht; top = maxi(top, ht)          # (its guns stand on its own ground)
	for c: Array in fan:
		var v: Vector2i = o + c[0]; var l: int = h.get(v, -99); if l == -99 or only and not only.has(v): continue
		l = maxi(l, -1); var low := l
		if under.has(v): low = maxi(under[v], -1); var both := low; low = mini(l, low); l = maxi(l, both)          # the ground below a bridge
		var most := base + clampi(top - low, 0, 3)
		for g: Array in c[1]:          # its guns, the nearest first
			var d: int = g[1][0]; if d > most: break          # those that follow are no nearer
			var t: Vector2i = o + g[0]; var ht: int = tall[g[0]]
			if d > base + clampi(ht - low, 0, 3): continue
			if lob or d == 1 or d <= base + clampi(ht - l, 0, 3) and _sees(t, v, g[2], g[1], l, on) or low < l and _sees(t, v, g[2], g[1], low, on): out[v] = maxi(d - base, 0); break
	return out
## What lies in the fan of a tower before the land has its say: [[step from its first hexagon, [[gun, as a step too, entry of Hex.near, odd column], ... the nearest first]], ...]. Worked out once for each shape, turn and distance.
static var _fans := {}
static func _fan(on: Array[Vector2i], from: Array[Vector2i], far: int, front: Vector2, arc: int, too_near: int) -> Array:
	var o := on[0]
	if arc >= 360:          # who sees all round sees the same however he is turned, as long as his ground is the same (archers, the volcano): one list for all six turns
		front = Vector2.ZERO; if on.size() > 1: on = on.duplicate(); on.sort(); from = from.duplicate(); from.sort()
	var key := [o.x & 1, far, arc, too_near, roundi(front.x * 99.0), roundi(front.y * 99.0), from.size()]; for t in from: key.append(t - o)
	for t in on: key.append(t - o)
	if _fans.has(key): return _fans[key]
	var eye := Hex.middle(from); var half := deg_to_rad(arc * 0.5) + 0.012; var ahead := 0; var cells := {}
	for d in 6: if Hex.DIRS[d].dot(front) > Hex.DIRS[ahead].dot(front): ahead = d
	var never := {}; for t in on: never[t] = true          # its own ground, and what lies too near to any gun: looked up here, not asked of every gun again (a volcano has seven, each with three hundred hexagons round it)
	if too_near > 1: for t in from: for q: Array in Hex.near(t.x & 1, too_near - 1): never[t + q[1]] = true
	for t in (from if arc else from.slice(0, 1)):
		var row := {}; var u := t; if arc == 0: for i in far: u = Hex.next(u, ahead); row[u] = true
		var odd := t.x & 1; var step := t - o
		for q: Array in Hex.near(odd, far):
			var v: Vector2i = t + q[1]
			if q[0] == 0 or never.has(v) or (not row.has(v) if arc == 0 else arc < 360 and absf(front.angle_to(Hex.centre(v) - eye)) > half): continue
			var known: Variant = cells.get(v); if known == null: cells[v] = [[step, q, odd]]; continue
			var l: Array = known; var i := l.size(); while i > 0 and l[i - 1][1][0] > q[0]: i -= 1
			l.insert(i, [step, q, odd])          # the nearest gun first
	var out := []; for v: Vector2i in cells: out.append([v - o, cells[v]])
	var more := _fans.duplicate(); more[key] = out; _fans = more; return out          # threads read this too: the old one is never changed under their eyes
## The same list for hexagons somebody has painted.
static func _strokes(on: Array[Vector2i], from: Array[Vector2i], cells: Array[Vector2i]) -> Array:
	var o := on[0]; var key := ["painted", o.x & 1, on.map(func(t): return t - o), from.map(func(t): return t - o), cells.map(func(v): return v - o)]; if _fans.has(key): return _fans[key]
	var out := []
	for v in cells:
		if v in on: continue
		var l := from.map(func(t): return [t - o, [Hex.dist(t, v), v - t], t.x & 1]); l.sort_custom(func(a, b): return a[1][0] < b[1][0]); out.append([v - o, l])
	var more := _fans.duplicate(); more[key] = out; _fans = more; return out
## Nothing between stands higher than the line from the tower's head to the enemy's chest. The tower's own ground (on) never hides anything from it, however high it stands.
func _sees(t: Vector2i, v: Vector2i, odd: int, q: Array, level: int, on: Array[Vector2i]) -> bool:
	if q.size() < 3: q.append(null)          # painted reaches bring entries of their own (_strokes)
	if q[2] == null: q[2] = _line(odd, q[1], q[0])
	var y0: float = h[t] + 1.35; var dy: float = maxi(level, -1) + 0.75 - y0; var low := 2 if dy < 0.0 else 1; var n: int = q[0] * 4          # (0.05 of it is patience)
	for m: Array in q[2][0]:
		var u: Vector2i = t + m[0]
		if h.get(u, -99) <= y0 + dy * m[low] + HAIR or u in on: continue          # where the line is lowest over this hexagon
		if not land.under.has(u): return false
		for i in range(roundi(m[1] * n), roundi(m[2] * n) + 1): if _in_stone(u, y0 + dy * i / n): return false
	for e: Array in q[2][1]:          # points that lie just between two cells: which of the two counts is only asked if one of them is high enough
		var f: float = e[0]; var y := y0 + dy * f; if h.get(t + e[1], -99) <= y + HAIR and h.get(t + e[2], -99) <= y + HAIR and h.get(t + e[3], -99) <= y + HAIR: continue
		var p := Hex.centre(t).lerp(Hex.centre(v), f); var u := Hex.at(p.x, p.y)
		if u != t and u != v and h.has(u) and _in_stone(u, y) and not u in on: return false
	return true
## Is a shot at this height in the ground of u? A bridge is open below.
const HAIR := 1e-6          ## a line that just touches the ground is free: without this the last digit of the computer would decide
func _in_stone(u: Vector2i, y: float) -> bool: return h[u] > y + HAIR and (not land.under.has(u) or land.under[u] > y or y > h[u] - 0.9)
## The lines of sight to all hexagons so far away, for whoever has a moment (Warm): the first bastion in the hand asks for three hundred of them at once.
static func rehearse(d: int) -> void: for odd in 2: for q: Array in Hex.near(odd, d): if q[0] == d and q[2] == null: q[2] = _line(odd, q[1], d)
## What a straight line passes over, worked out once for each step: [[step to the cell, where the line enters, where it leaves], ...] and the points that lie just between two cells: [where, the three nearest cells].
static func _line(odd: int, step: Vector2i, d: int) -> Array:
	var t := Vector2i(odd, 0); var a := Hex.centre(t); var b := Hex.centre(t + step); var over := {}; var edge := []; var n := d * 4
	for i in range(1, n):
		var f := float(i) / n; var p := a.lerp(b, f); var u := Hex.at(p.x, p.y); var to := p - Hex.centre(u); var r := to.length(); var side := maxf(maxf(absf(to.dot(Hex.DIRS[0])), absf(to.dot(Hex.DIRS[1]))), absf(to.dot(Hex.DIRS[2])))          # how far it lies towards the nearest of the six neighbours
		if sqrt(r * r - 2.0 * Hex.S3 * side + 3.0) - r < 0.001: edge.append([f] + _nearest(p, t))          # just as near to that one's middle
		elif u != t and u != t + step:
			if over.has(u): over[u][2] = f
			else: over[u] = [u - t, f, f]
	return [over.values(), edge]
## The three cells whose middles are nearest to p, as steps from t.
static func _nearest(p: Vector2, t: Vector2i) -> Array:
	var u := Hex.at(p.x, p.y); var l: Array = [u] + range(6).map(func(d): return Hex.next(u, d)); l.sort_custom(func(a, b): return Hex.centre(a).distance_squared_to(p) < Hex.centre(b).distance_squared_to(p)); return l.slice(0, 3).map(func(c): return c - t)
## A melee tower strikes what stands within so many steps of its ground, one level up or down at most (a giant that reaches further: one more).
func beside(on: Array[Vector2i], far := 1, front := Vector2.ZERO, arc := 360) -> Dictionary:
	var out := {}; var eye := Hex.middle(on); var half := deg_to_rad(arc * 0.5) + 0.012
	for t in on:
		for q: Array in Hex.near(t.x & 1, far):
			var v: Vector2i = t + q[1]
			if q[0] == 0 or not h.has(v) or v in on or out.has(v) or arc < 360 and absf(front.angle_to(Hex.centre(v) - eye)) > half: continue
			if absi(maxi(h[v], -1) - h[t]) <= far or absi(maxi(land.under.get(v, 99), -1) - h[t]) <= far: out[v] = 0
	return out

## What lies at least so many levels below it, right before it: for oil that is poured down a wall. Of a bridge the deck counts: that is where it falls.
func below(on: Array[Vector2i], far: int, front: Vector2, arc: int, drop: int) -> Dictionary:
	var out := {}; var eye := Hex.middle(on); var half := deg_to_rad(arc * 0.5) + 0.012
	for t in on:
		for q: Array in Hex.near(t.x & 1, far):
			var v: Vector2i = t + q[1]
			if q[0] == 0 or not h.has(v) or v in on or arc < 360 and absf(front.angle_to(Hex.centre(v) - eye)) > half: continue
			if not wades(v) and h[t] - h[v] >= drop: out[v] = 0          # never into water, a ford neither
	return out
var plain := false          ## level ground without end, only for the little pictures (Glyph.flat)

# ------------------------------------------------------------------ room for buildings
const HOW_MANY := {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}
const WET := "Not in water"
const STEEP := "Too steep: small towers only"
## What stands or lies here and never makes way, in plain words; "" on free ground.
func taken(v: Vector2i) -> String:
	if not h.has(v): return "Out in the mist"
	if v == land.gate: return "Castle gate: keep clear"
	if kept.has(v): return kept[v]
	if fixed.has(v): return "Enemy road: keep clear" if fixed[v] == ROAD else fixed[v]
	return {"castle": "Your castle", "portal": "Enemy gate", "marshal": Commanders.ALL[Commanders.now].short + "'s place", "bridge": "Bridge: fixed", "ice": "Not on ice", "tarn": "Mountain lake", "king": "Stone king"}.get(feat.get(v, ""), Wonders.WHY.get(feat.get(v, ""), ""))
## Why a building may not stand on one hexagon, "" when it may.
func why_here(id: String, v: Vector2i) -> String:
	var s := taken(v); var f: String = feat.get(v, "")
	if s != "": return s
	if occ.has(v) or base.has(v) and (not Data.TOWERS.has(id) or Data.TOWERS[id].has("base")): return "Already built on"
	if id == "mana_well":
		if f != "crystal": return Data.WORKS.mana_well.need
	elif f != "": return {"forest": "Forest: lumber camp beside it", "rocks": "Boulders in the way", "crystal": "Crystal spring: mana well only"}.get(f, "Taken")
	if wades(v): return WET
	if id == "farm" and h[v] != 0 and not wheat.has(v): return Data.WORKS.farm.need if wheat else "Valley floor only"
	if id == "lumber_camp" and near(v, func(u): return feat.get(u, "") == "forest") == 0: return Data.WORKS.lumber_camp.need
	if id == "mine" and faces(v) == 0: return Data.WORKS.mine.need
	if steep(v) and not Data.TOWERS.get(id, {}).get("steep", false): return STEEP
	return ""
## The hexagons that keep it from standing on this ground, each with its reason; "why" is the one to tell the player. Empty = it fits.
func misfits(id: String, on: Array[Vector2i]) -> Dictionary:
	var bad := {}; var first := ""
	for v in on:
		var s := why_here(id, v)
		if s == "": continue
		bad[v] = s
		if first in ["", WET, STEEP]: first = s
	if on.size() > 1:
		# all on one level: the one that asks for the least digging
		var sound := on.filter(func(v): return not bad.has(v)); var dry := on.filter(func(v): return not bad.has(v) or bad[v] in [WET, STEEP]); var want := -9; var least := 99
		for s: Vector2i in sound:
			var n := 0
			for v in dry: n += absi(h[v] - h[s]) * 4 + int(h[v] != h[s])
			if n < least: least = n; want = h[s]
		var off := dry.filter(func(v): return h[v] != want) if sound else []
		for v in off: if not bad.has(v): bad[v] = "level"
		if off and first in ["", WET, STEEP]:
			var gap: int = h[off[0]] - want
			if not off.any(wades): first = "Needs %s level hexagons" % HOW_MANY.get(on.size(), str(on.size()))
			if off.size() == 1 and not (gap > 0 and wades(off[0])): first += ". Raise the red one" if gap == -1 else ". Lower the red one" if gap == 1 else ". Red one: %d too %s" % [absi(gap), "high" if gap > 0 else "low"]
	if bad: bad["why"] = first
	return bad

func near(v: Vector2i, what: Callable) -> int:
	var n := 0
	for d in 6:
		var u := Hex.next(v, d)
		if h.has(u) and what.call(u): n += 1
	return n

## Where someone is while crossing cell i of a path, s = 0..1 from edge to edge. Returns [position, direction (x, z)].
## All of a road that along() works out for one place, laid ready for a whole crowd: they ask in every frame, and neither land nor roads change by night.
class Road:
	var mid := PackedVector2Array()          ## the middle of each hexagon
	var come := PackedVector2Array()         ## where one steps into it
	var go := PackedVector2Array()           ## and out of it
	var y := PackedFloat64Array()            ## how high one walks there
	var back := PackedFloat64Array()         ## how much higher the one before lies
	var ahead := PackedFloat64Array()        ## and the next one
	var feet := {}                           ## hexagon of the road -> how much higher the round land is there (Tread.feet)
var _roads := {}
func road_of(p: Array[Vector2i]) -> Road:
	if _roads.has(p): return _roads[p]
	var r := Road.new(); var n := p.size(); for i in n: r.mid.append(Hex.centre(p[i])); r.y.append(foot(level_on(p, i)))
	for i in n:
		var c := r.mid[i]; r.come.append((r.mid[i - 1] + c) * 0.5 if i > 0 else c); r.go.append((r.mid[i + 1] + c) * 0.5 if i < n - 1 else c)
		r.back.append(r.y[i - 1] - r.y[i] if i > 0 else 0.0); r.ahead.append(r.y[i + 1] - r.y[i] if i < n - 1 else 0.0)
	_roads[p] = r; return r
func along(p: Array[Vector2i], i: int, s: float) -> Array:
	var v := p[i]
	var c := Hex.centre(v)
	var a := (Hex.centre(p[i - 1]) + c) * 0.5 if i > 0 else c
	var b := (Hex.centre(p[i + 1]) + c) * 0.5 if i < p.size() - 1 else c
	var q := a.lerp(c, s).lerp(c.lerp(b, s), s)
	var d := (c - a).lerp(b - c, s)
	var y := foot(level_on(p, i))
	var j := i - 1 if s < 0.5 else i + 1
	if j >= 0 and j < p.size():
		var up := foot(level_on(p, j)) - y
		if up > 0.01:
			var z0 := 0.23 if up < 0.75 else 0.66
			y += up * clampf((absf(0.5 - s) * 2.0 - z0) / (0.97 - z0), 0, 1)
	return [Vector3(q.x, y, q.y), d.normalized() if d.length() > 0.01 else Vector2(0, 1)]
