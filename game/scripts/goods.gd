class_name Goods
## What a land is worth beside its defense: golden wheat for farms and crystals for mana wells. The strong lands have next to none of it, the rich ones are harder to hold: that is the choice of every second morning.
## Laid when the land is (Grow.add), like the old sites from a stream of its own: heights, roads and water stay as they are. Runs kept before 25 December 2026 (evening) have none (Grow.goods).
## wheat = golden hexagons, crystal = springs; of what the land has by its own shape (a gorge, a field) nothing is taken away but the rim of a very wide field. Forest and rock come with the shape of the land itself. Tests: tools/goods.sh.
const LANDS := {
	"Long Meadow": [14, 0], "Crescent Lake": [7, 1], "Wide Basin": [14, 1], "Two Rivers": [12, 0], "The Golden Oak": [10, 0], "Lake beyond the Pass": [7, 1], "Long Way, Short Way": [7, 0],
	"Crystal Gorge": [0, 5], "Glacier Bowl": [0, 3], "Hanging Valley": [0, 2], "High Side Valley": [0, 3], "Fortress Rock": [0, 2], "Ford of the Islands": [0, 1], "Broken Bridge": [0, 1],
	"The Long Bend": [10, 0], "Blue Bend": [0, 3], "Meeting Waters": [7, 0], "Three Kings' Meet": [10, 0]}          ## (these four: Three Roads)
const HOME := [7, 2]
## The run of fifty nights has new land after every fifth night only (Long.RULES.land), nine pieces instead of fifteen: so its home and each of its lands carry more (Grow.lush). A land that has none stays without: that is the choice.
const HOME_LUSH := [14, 3]
const LUSH := [7, 1]                      ## so much more wheat, one field, and so many more springs
static func want(g: Grow, card: String, home := false) -> Array:
	var o: Array = (HOME_LUSH if g.lush else HOME) if home else LANDS.get(card, [0, 0]); if not g.lush or home: return o
	return [o[0] + LUSH[0] if o[0] else 0, o[1] + LUSH[1] if o[1] else 0]
const MOST := 19                          ## one middle and two rings: three farms
const PATCH := 7                          ## one field: a farm in its middle and six round it
## Which lands are clearly the stronger ones, and which the richer: one of each lies among the three (Grow.offers).
static func strong(k: String) -> bool: return Grow.card_of(k).role == "strong" or k == "Stone Kings"
static func rich(k: String) -> bool: return Grow.card_of(k).role == "riches" or gives(k, "wheat") >= PATCH or gives(k, "crystal") > 1
static func gives(k: String, what: String) -> int: return LANDS.get(k, [0, 0])[0 if what == "wheat" else 1]
## Of which of the two this run has got few so far, "" if of neither: what one who takes any land has by then.
const USUAL := {"wheat": [6.0, 4.0], "crystal": [2.0, 1.0]}          ## from the home, and with every land
const USUAL_LUSH := {"wheat": [12.0, 7.0], "crystal": [3.0, 1.5]}
static func short(g: Grow) -> String:
	var n := {"wheat": 0, "crystal": 0}
	for i in g.kind.size():
		if g.own[i] < 0: continue
		if g.kind[i] == Grow.FIELD: n.wheat += 1
		elif g.kind[i] == Grow.CRYSTAL: n.crystal += 1
	var o := ""; var least := 0.999
	for k: String in n: var usual: Array = (USUAL_LUSH if g.lush else USUAL)[k]; var part: float = n[k] / (usual[0] + usual[1] * g.log.size()); if part < least: least = part; o = k
	return o

## The new land gets its goods. Never beside a road, a gate or the castle: what is free there is for towers.
static func lay(g: Grow, p: Grow.Piece) -> void:
	var want: Array = want(g, p.card, p.index == 0); var r := Grow.Dice.new([g.seed_, p.index, 91]); var road := Sites._road(g, p); var x := p.extra
	var gates: Array = p.gates.map(func(m): return Grow.cell_of(g.gates[m].cell)) + ([p.closed] if p.index else []) + p.also; if p.index == 0: gates.append(Grow.cell_of(g.castle))
	var free := {}
	for i in p.cells:
		var v := Grow.cell_of(i); if g.lev[i] >= 0 and g.kind[i] in [Grow.NONE, Grow.TURF, Grow.MOOR] and road.get(v, 9) > 1 and not g._skin(i) in [4, 5] and v != p.land.marshal and gates.all(func(q): return Hex.dist(q, v) > 3): free[v] = g.lev[i]
	var luck := {}; for v in free: luck[v] = r.uniform(0.0, 1.0)
	x.field = whole(g, p, road); for v in x.field: free.erase(v); g.kind[Grow.id_of(v)] = Grow.FIELD
	springs(g, p, want[1] - p.land.crystal.size(), free, road, luck); var left: int = want[0] - x.field.size()
	while left > 2:          # one field after the other
		var got := patch(g, free, road, luck, mini(left, PATCH), x.field); if got.size() < 3: break
		for v: Vector2i in got: free.erase(v); x.field.append(v); g.kind[Grow.id_of(v)] = Grow.FIELD
		left -= got.size()
	p.sown = true
## The wheat a land had before, with the seam round it that was only painted.
static func whole(g: Grow, p: Grow.Piece, road: Dictionary) -> Array:
	var all: Array = p.extra.field.duplicate(); if all.is_empty(): return all
	for v in all: if road.get(v, 9) == 0: g.kind[Grow.id_of(v)] = Grow.NONE          # what the road runs over is no wheat
	all = all.filter(func(v): return road.get(v, 9) > 0)
	for i in p.cells:
		var v := Grow.cell_of(i); if v in all or g.lev[i] < 0 or not g.kind[i] in [Grow.NONE, Grow.TURF] or road.get(v, 9) == 0: continue
		if range(6).filter(func(d): var u := Hex.next(v, d); return u in all and g.lev[Grow.id_of(u)] == g.lev[i]).size() > 1: all.append(v)
	if all.size() <= MOST: return all
	var mid: Vector2 = Wonders.middle(all); all.sort_custom(func(a, b): var x := Hex.centre(a).distance_squared_to(mid); var y := Hex.centre(b).distance_squared_to(mid); return x < y if x != y else a < b)
	for v in all.slice(MOST): g.kind[Grow.id_of(v)] = Grow.NONE
	return all.slice(0, MOST)
## A field on level ground: the place where most of it fits, round one middle, low rather than high, clear of the other fields.
static func patch(g: Grow, free: Dictionary, road: Dictionary, luck: Dictionary, many: int, others: Array) -> Array:
	var best := []; var most := -INF
	for v: Vector2i in free:
		var l: int = free[v]; if l > 3 or road.get(v, 9) < 3 or others.any(func(u): return Hex.dist(u, v) < 3): continue
		var on := [v]; for d in 6: var u := Hex.next(v, d); if free.get(u, -9) == l: on.append(u)
		if on.size() < 3: continue
		on = on.slice(0, many); var s: float = on.size() + luck[v] - 0.4 * l + (1.0 if Sites._seen(g, v, 0.5) else -1.5)
		if others.is_empty() and g.log.is_empty(): var c := Grow.cell_of(g.castle); s -= 0.25 * maxf(Hex.dist(v, c) - 6, 0.0) + 0.6 * maxf(Hex.centre(v).y - Hex.centre(c).y, 0.0)          # at home near the castle and beyond it, where one looks first
		if s > most: most = s; best = on
	return best
## Springs stand together, at the foot of a wall if there is one, where nobody would build a tower.
static func springs(g: Grow, p: Grow.Piece, many: int, free: Dictionary, road: Dictionary, luck: Dictionary) -> void:
	var group := []
	for n in many:
		var best := Grow.NONE_CELL; var most := -INF
		for v: Vector2i in free:
			if road.get(v, 9) < 3 or not Sites._seen(g, v, 0.9): continue
			var wall := 0; var open := 0
			for d in 6:
				var i := Grow.id_of(Hex.next(v, d)); if g.own[i] < 0: continue
				if g.lev[i] > free[v] + 1: wall += 1
				elif g.lev[i] >= 0 and absi(g.lev[i] - free[v]) < 2 and not Grow.SOLID[g.kind[i]]: open += 1
			if open < 1: continue
			var s: float = luck[v] + 0.35 * mini(wall, 3) - 0.12 * free[v] + (0.5 if road.get(v, 9) > 3 else 0.0); if group: var far: int = group.map(func(u): return Hex.dist(u, v)).min(); s += 2.0 if far == 1 else -0.1 * far
			if s > most: most = s; best = v
		if best == Grow.NONE_CELL: return
		group.append(best); free.erase(best); g.kind[Grow.id_of(best)] = Grow.CRYSTAL; p.land.crystal.append(best)
