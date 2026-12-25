extends SceneTree
## godot --headless --path game --script res://tests.gd -- --x      rules only: the land, roads, bridge and growing; then the twelve grounds that turn with their reach (art/HUMANS.md), and whether the quick answers are the true ones
var bad := 0
func ok(c: bool, what: String) -> void:
	if not c: bad += 1
	if loud or not c: print("ok   " if c else "FAIL ", what)
var loud := true          ## the long rows of checks only say what is wrong
## A little land of its own: rows of levels, and any of the lists of valley.gd.
func small(rows: Array, more := {}) -> World:
	var s := GDScript.new(); var c := {"ROWS": rows, "CASTLE": Vector2i(-50, -50), "DOOR": Vector2i(-49, -50), "GATE": Vector2i(0, 0), "MARSHAL": Vector2i(-60, -60), "SPAWN": []}; c.merge(more, true)
	s.source_code = "\n".join(c.keys().map(func(k): return "const %s := %s" % [k, var_to_str(c[k])])); s.reload(); return World.new(Land.from(s))
func price(w: World, p: Array) -> float:
	var n := 0.0
	for i in range(1, p.size()): var up := maxi(w.level_on(p, i), -1) - maxi(w.level_on(p, i - 1), -1); n += 1.0 + 1.2 * maxi(up, 0) + float(w.level_on(p, i) < 0)
	return n
## The old plain search, to check the quick one against.
func slow(w: World, from: Vector2i, to: Vector2i, climb: int, floats: bool) -> float:
	var cost := {from: 0.0}; var open := [from]
	while open:
		var u: Vector2i = open.pop_front()
		for d in 6:
			var v := Hex.next(u, d)
			if not w.h.has(v) or (v != to and w.blocked(v)) or (w.h[v] <= -2 and not floats): continue
			var up := maxi(w.h[v], -1) - maxi(w.h[u], -1); var n: float = cost[u] + 1.0 + 1.2 * maxi(up, 0) + float(w.h[v] < 0 and not floats)
			if absi(up) <= climb and n < cost.get(v, INF) - 0.0001: cost[v] = n; open.append(v)
	return cost.get(to, -1.0)
func _init() -> void:
	if "--skills" in OS.get_cmdline_user_args(): load("res://skilltest.gd").new().all(ok); print("RULES failures: ", bad); quit(mini(bad, 1)); return          # the commanders' skills alone: tools/rules.sh --skills
	var w := World.new(); var l := w.land; var n := 0
	for v in w.h:
		var c := Hex.centre(v)
		if Hex.at(c.x + 0.3, c.y - 0.4) != v: n += 1
		for d in 6:
			var u := Hex.next(v, d)
			if Hex.dist(u, v) != 1 or (Hex.centre(u) - c).normalized().distance_to(Hex.DIRS[d]) > 0.01: n += 1
	ok(n == 0, "hexagon maths")
	for i in l.spawn.size():
		for k in [[1, false, "walk"], [2, false, "climb"], [1, true, "float"]]:
			var p := w.path(l.spawn[i], l.gate, k[0], k[1]); print("     gate %d %s %d cells: %s" % [i, k[2], p.size(), " ".join(p.map(func(v): return "%d,%d(%d)" % [v.x, v.y, w.h[v]]))]); ok(p.size() > 5, "gate %d has a way to %s" % [i, k[2]])
			if l.under.is_empty(): ok(absf(slow(w, l.spawn[i], l.gate, k[0], k[1]) - price(w, p) + (p.filter(func(v): return w.h[v] < 0).size() if k[1] else 0)) < 0.01, "  and it is the quickest")
	for v in l.moor + l.crystal + l.spawn + [l.gate, l.door, l.marshal]: if not w.h.has(v) or w.h[v] < 0: ok(false, "%s stands on dry land" % v)
	for v in l.bridge: if w.h.get(v, -9) < l.under[v] + 2: ok(false, "bridge %s leaves air below it" % v)
	# speed
	var t := Time.get_ticks_usec(); for i in 20: w._ways = {}; w.path(l.spawn[0], l.gate)
	t = (Time.get_ticks_usec() - t) / 20; ok(t < 6000, "one search on %d cells: %d us" % [w.h.size(), t])
	t = Time.get_ticks_usec(); for i in 20: w.reach([l.gate], 4)
	print("     reach %d us" % ((Time.get_ticks_usec() - t) / 20))
	# digging and building keep the answers true
	var road := w.path(l.spawn[0], l.gate).duplicate(); var plain := road.filter(func(v): return not l.under.has(v)); var mid: Vector2i = plain[plain.size() / 2]          # not the hexagon under the bridge: what stands on the deck leaves the way below open
	w.build([mid]); ok(not mid in w.path(l.spawn[0], l.gate), "the road goes round a building"); w.clear([mid]); ok(w.path(l.spawn[0], l.gate) == road, "and comes back when it is gone")
	var was: int = w.h[mid]; w.set_level(mid, was + 3); ok(not mid in w.path(l.spawn[0], l.gate), "nobody climbs three levels at once"); w.set_level(mid, was); ok(w.path(l.spawn[0], l.gate) == road, "dug back, the old road again"); w.open_if([mid], 5); w.open_if([mid]); ok(w.path(l.spawn[0], l.gate) == road and w.h[mid] == was and not w.occ.has(mid), "asking changes nothing")
	# a bridge over deep water, then one with dry ground below it
	var g := small([[0, 1, 2, 2, 2, 1, 0], [-2, -2, -2, -2, -2, -2, -2]], {"BRIDGE": [Vector2i(3, 0)], "UNDER": {Vector2i(3, 0): -2}, "GATE": Vector2i(6, 0)})
	var over := g.path(Vector2i(0, 0), Vector2i(6, 0)); ok(Vector2i(3, 0) in over and g.level_on(over, over.find(Vector2i(3, 0))) == 2, "one walks over the bridge at its height"); ok(absf(g.along(over, over.find(Vector2i(3, 0)), 0.5)[0].y - 1.4) < 0.01, "and stands on it")
	g = small([[0, 0, 3, 0, 0]], {"BRIDGE": [Vector2i(2, 0)], "UNDER": {Vector2i(2, 0): 0}}); var low := g.path(Vector2i(0, 0), Vector2i(4, 0)); ok(low.size() == 5 and g.level_on(low, 2) == 0 and g.along(low, 2, 0.5)[0].y < 0.01, "and under it on the ground")
	ok(g.reach([Vector2i(0, 0)], 4).has(Vector2i(4, 0)), "a shot flies under the bridge"); g.land.under = {}; ok(not g.reach([Vector2i(0, 0)], 4).has(Vector2i(4, 0)), "but not through a rock of the same height")
	g = small([[0, 0, 3, 0, 0]], {"BRIDGE": [Vector2i(2, 0)], "UNDER": {Vector2i(2, 0): -2}}); ok(g.path(Vector2i(0, 0), Vector2i(4, 0)).is_empty() and g.path(Vector2i(0, 0), Vector2i(4, 0), 1, true).size() == 5, "over deep water only floaters pass below")
	# the high places
	g = small([[8, 8, 8], [8, 8, 8], [8, 8, 8], [8, 8, 8]], {"MOOR": [Vector2i(0, 0)], "ICE": [Vector2i(1, 0)], "TARN": {"cells": [Vector2i(2, 0)], "level": 8}, "KINGS": [[Vector2i(1, 2), 3]], "GATE": Vector2i(0, 3)})
	ok(not g.steep(Vector2i(0, 0)) and g.steep(Vector2i(0, 1)) == true, "table tops carry every tower, crags do not"); ok(g.blocked(Vector2i(1, 0)) and g.blocked(Vector2i(2, 0)) and g.blocked(Vector2i(1, 1)) and g.blocked(Vector2i(1, 3)), "glacier, lake and stone king are walls"); ok(g.name_of(Vector2i(0, 0)) == "Table top" and g.name_of(Vector2i(1, 0)) == "Glacier", "and have names")
	# growing: a strip far to the left of column 0 and above row 0, with a hole and a gate of its own
	g = small([[0, 0, 0], [0, 0, 0]]); var more := small([[0, 0, 0, 0], [0, Land.NONE, 1, 0]], {"AT": Vector2i(-4, -1), "SPAWN": [Vector2i(-4, -1)], "SPAWN_DIR": [2], "FOREST": [Vector2i(-2, 0)]}); var fresh := g.extend(more.land)
	ok(fresh.size() == 7 and g.h.size() == 13 and not g.h.has(Vector2i(-3, 0)), "land grows to the left and beyond, holes stay holes"); ok(g.feat.get(Vector2i(-2, 0)) == "forest" and g.path(g.land.spawn[0], Vector2i(2, 1)).size() == 7, "its woods and its gate belong to it (%d)" % g.path(g.land.spawn[0], Vector2i(2, 1)).size()); ok(g.land.box.position.x < -5.9, "the camera may go there")
	loud = false; colds(); grounds(); shapes(); paints(); fans(); heights(); room(); same_reach(); speed(); sites(w)
	folded()
	trims()
	load("res://skilltest.gd").new().all(ok)          # what every skill of the commanders does
	if not "--quick" in OS.get_cmdline_user_args(): same_roads()
	print("RULES failures: ", bad); quit(1 if bad else 0)

## Every choice of a tower whose trims are made shows something, and what rides on a moving part finds that part.
func trims() -> void:
	for id: String in Ups.STEPS:
		if not ResourceLoader.exists("res://assets/upgrades/%s.glb" % id): continue
		var all := Models.make("upgrades", id); var plain := Models.make("towers", id); var bare := []; var lost := []
		for i in 3: for l in ["A", "B"]:
			var k: String = l + str(i + 1); var on := all.find_children(k + "_*", "Node3D", true, false)
			if on.is_empty() and not all.find_child(k, true, false) and not all.find_child("H" + k, true, false): bare.append(k)
			for q in on: if not plain.find_child(String(q.name).get_slice("_", 1), true, false): lost.append(q.name)
		ok(bare.is_empty() and lost.is_empty(), "%s: all six trims are there and find their place %s %s" % [id, bare, lost]); all.free(); plain.free()

## A choice can take the place of something the tower had (part "NotA2"): the dragon spreads his wings, so the folded ones are gone; with the other choice they stay.
func folded() -> void:
	for l: String in ["a", "b"]:
		var t := Tower.new(); t.id = "dragon"; t.model = Models.make("towers", "dragon"); t.add_child(t.model); t.picks = ["", l]; t.trim(); var old := t.model.find_child("NotA2", true, false) as Node3D
		ok(old != null and old.visible == (l == "b") and t.trimmed.get(l.to_upper() + "2", []).size() == 1, "the dragon has one pair of wings, folded or spread (%s2)" % l); t.free()

# ------------------------------------------------------------------ the ground of towers, and how it turns
func grounds() -> void:          # the castle's seven, and what stands on one
	for v: Vector2i in [Vector2i(4, 4), Vector2i(5, 4)]:
		ok(Hex.foot(v) == ([v] as Array[Vector2i]), "one hexagon")
		var s := Hex.foot(v, 7); ok(s.size() == 7 and Hex.middle(s).distance_to(Hex.centre(v)) < 0.001 and s.slice(1).all(func(u): return Hex.dist(u, v) == 1), "seven")
## Turned clockwise by so many times 60 degrees round the middle of o: where that hexagon comes to lie, worked out with angles and not with the steps the game counts.
func turned(u: Vector2i, o: Vector2i, turn: int) -> Vector2i: var c := Hex.centre(o); var p := c + (Hex.centre(u) - c).rotated(turn * PI / 3.0); return Hex.at(p.x, p.y)
func set_of(l: Array) -> Dictionary:
	var o := {}; for v in l: o[v] = true
	return o
func same(a: Array, b: Array) -> bool: return a.size() == b.size() and set_of(a).size() == a.size() and set_of(a).has_all(b)
## Two towers of different cold on one enemy: he feels the stronger, and never less than the weaker one alone would do to him.
func colds() -> void:
	var walk := func(net: bool) -> Array:
		var f := Foe.new(); var way := 0.0; var most := 0.0
		for i in 1200:
			if i % 66 == 30: f.take_cold(0.67, 1.6)
			if net and i % 132 == 0: f.take_cold(0.5, 0.6)
			if f.colds: f.thaw(1.0 / 60)          # as Foe.step does
			f.slow -= 1.0 / 60
			way += f.rate(); if i > 30: most = maxf(most, f.rate())
		f.free(); return [way, most]
	var one: Array = walk.call(false); var both: Array = walk.call(true); ok(is_equal_approx(one[1], 0.67) and is_equal_approx(both[1], 0.67) and both[0] < one[0] - 40.0, "a net beside a crystal only makes them slower: %.0f steps instead of %.0f, never quicker than %.2f" % [both[0], one[0], both[1]])
	var f := Foe.new(); f.take_cold(0.67, 3.0); f.take_cold(0.5, 1.0); f.take_cold(0.67, 1.6); f.take_cold(0.9, 0.5); ok(f.chill == 0.5 and f.colds == [[0.67, 1.6]], "the strongest first, each kind of cold once, and none that is over before it: %s" % [f.colds]); f.free()
## Towers with a file of their own (Rows): any number in a tier, the commander's own before the shared ones; drafts are not offered.
func shared() -> void:
	ok(Commanders.SHARED.all(func(id): return Data.TOWERS.has(id) and Data.TOWERS[id].get("shared", false)) and Commanders.ALL.tollkeeper.towers.all(func(id): return Data.TOWERS.has(id)) and Commanders.SHARED.size() == 18 and Commanders.ALL.tollkeeper.towers.size() == 17, "18 shared towers and 17 black ones have a row")
	for c: String in Commanders.ORDER:
		var l := Commanders.all_of(c); var tiers := l.map(func(id): return Data.tier(id)); var up := tiers.duplicate(); up.sort(); var turn := range(1, l.size()).all(func(i): return tiers[i] != tiers[i - 1] or not (l[i - 1] in Commanders.SHARED and not l[i] in Commanders.SHARED))
		ok(tiers == up and turn and Commanders.SHARED.all(func(id): return id in l) and l.size() == Commanders.ALL[c].towers.size() + 18, "%s: %d towers, tier by tier, his own first" % [c, l.size()]); ok(Commanders.towers(c).all(func(id): return not Data.TOWERS[id].get("draft", false)) or Commanders.drafts, "     and no drafts among those he is offered")
func shapes() -> void:
	var sizes := {"dot": 1, "pair": 2, "triangle": 3, "row": 3, "chevron": 3, "rhombus": 4, "hook": 4, "propeller": 4, "zigzag": 4, "crescent": 5, "cross": 6, "flower": 7}; ok(sizes.keys().all(func(k): return Hex.SHAPES.has(k) and Hex.SHAPES[k].cells.size() == sizes[k]), "the first twelve shapes"); for k: String in Hex.SHAPES: sizes[k] = Hex.SHAPES[k].cells.size()          # and whatever tools/addtower.py has added
	var used := {}
	for id: String in Data.TOWERS: used[Data.shape(id)] = true; ok(Data.SIZES.has(Data.size(id)), "%s: its size is known" % id)
	ok(same(Data.TOWER_IDS, Data.TOWERS.keys().filter(func(id): return not Alliance.is_seat(id))) and used.size() == Hex.SHAPES.size(), "every tower is in the list, and every shape has a tower that stands on it"); ok(range(1, 5).all(func(t): return Commanders.ORDER.all(func(c): return Commanders.ALL[c].towers.filter(func(id): return Data.tier(id) == t).size() > 1)) and range(1, Data.TOWER_IDS.size()).all(func(i): return Data.tier(Data.TOWER_IDS[i]) >= Data.tier(Data.TOWER_IDS[i - 1])), "two towers or more in each tier for each commander, one tier after the other")
	shared()
	for id: String in Data.TOWERS: var d: Dictionary = Data.TOWERS[id]; ok(Tower.KINDS.has(d.kind) and Tower.KINDS[d.kind].needs.all(func(k): return float(d[k][0] if d.get(k) is Array else d.get(k, 0.0)) > 0.0) and (d.kind == "deed" or d.dmg > 0.0 and d.cd >= 0.2 and d.get("near", 0) < d.range), "%s: its row says all that its kind needs" % id); ok(Data.short(id).length() <= 10, "%s: its name fits on the card" % id)
	var yards := ["dot", "pair", "triangle", "row", "chevron", "rhombus", "hook", "propeller", "zigzag", "crescent", "cross", "flower"].filter(func(k): return range(6).any(func(c): return Tower.hollow_of(Hex.stand(k, Vector2i(8, 8), c)))); ok(yards == ["crescent"], "of the first twelve only the bastion has a yard: %s" % [yards])
	for k: String in Hex.SHAPES:
		for v: Vector2i in [Vector2i(8, 8), Vector2i(9, 8), Vector2i(-7, -3)]:          # even and odd columns, and left of the middle
			var first := Hex.stand(k, v, 0)
			for t in 6:
				var on := Hex.stand(k, v, t); ok(on.size() == sizes[k] and set_of(on).size() == sizes[k] and on[0] == v, "%s, turn %d: %d hexagons, the first is the one it is named by" % [k, t, sizes[k]])
				var over := Hex.at_steps(Data.TOWERS.get(k, {}).get("arch", []), v, t); var held := {v: true}; var open := [v]; while open: var u: Vector2i = open.pop_back(); for x in on + over: if not held.has(x) and Hex.dist(u, x) == 1: held[x] = true; open.append(x)          # over: an arch joins what stands on both sides of a road
				ok(held.size() == on.size() + over.size(), "%s, turn %d: all of it hangs together" % [k, t]); ok(range(on.size()).all(func(i): return on[i] == turned(first[i], v, t)), "%s: turn %d is turn 0 swung round by %d degrees" % [k, t, t * 60])
				ok(Hex.front(k, t).distance_to(Hex.front(k, 0).rotated(t * PI / 3.0)) < 0.001, "%s, turn %d: and it looks that way too" % [k, t]); ok(Hex.guns(k, on).all(func(u): return u in on), "%s: it shoots from its own ground" % k)
			ok(Hex.stand(k, v, 6) == first and Hex.stand(k, v, -1) == Hex.stand(k, v, 5), "%s: six turns are none, one back is five on" % k)
## A range painted by hand: the steps turn with their ground, in even and odd columns alike, and the land has its say but height has none.
const PAINT: Array[Vector2i] = [Vector2i(0, -1), Vector2i(0, -2), Vector2i(1, -2), Vector2i(-1, 0), Vector2i(-2, 1), Vector2i(3, -3), Vector2i(-3, -2), Vector2i(4, 1), Vector2i(0, 5)]
func paints() -> void:
	for v: Vector2i in [Vector2i(16, 16), Vector2i(17, 16), Vector2i(-7, -3), Vector2i(-8, -3)]:
		var first := Hex.at_steps(PAINT, v); ok(same(first, PAINT.map(func(a): var p := Hex.centre(v) + Vector2(1.5 * a.x, Hex.S3 * (a.y + a.x * 0.5)); return Hex.at(p.x, p.y))), "painted at %s: where it was drawn" % v)
		for t in range(-1, 7): ok(range(PAINT.size()).all(func(i): return Hex.at_steps(PAINT, v, t)[i] == turned(first[i], v, t)), "painted at %s, turn %d: swung round by %d degrees" % [v, t, t * 60])
	var v := Vector2i(16, 16)
	for up in [0, 2, 5]:
		for t in 6:
			var w := wide(); var on := Hex.stand("chevron", v, t); for u in on: w.set_level(u, 1 + up)
			var cells := Hex.at_steps(PAINT, v, t); var r := w.painted(on, cells); ok(same(r.keys(), cells.filter(func(u): return not u in on)) and r.values().all(func(n): return n == 0), "painted, %d up, turn %d: exactly these, nothing owed to height" % [up, t])
	var w := wide(); for x in 34: w.set_level(Vector2i(x, 15), 5)
	var on: Array[Vector2i] = [v]; var up := Hex.at_steps(PAINT, v); ok(not w.painted(on, up).has(Vector2i(16, 14)) and w.painted(on, up).has(Vector2i(16, 15)) and w.painted(on, up, true).has(Vector2i(16, 14)), "a wall hides what is painted behind it, not from what is lobbed")
	var edge: Array[Vector2i] = [Vector2i(0, 0)]; ok(wide().painted(edge, Hex.at_steps(PAINT, edge[0])).keys().all(func(u): return flat_.h.has(u)), "what the land does not have is not hit")
	var rough := 0; var wrong := 0          # against the slow words, on rough land
	for x: World in lands().slice(0, 6):
		var keys := x.h.keys()
		for i in 40:
			var o: Vector2i = keys[(i * 53) % keys.size()]; var t := i % 6; var foot := Hex.stand("chevron", o, t); if not foot.all(func(u): return x.h.has(u)): continue
			var seen := {}; for q in foot: seen.merge(old_reach(x, q, 20, false, foot))
			rough += 1; wrong += int(not same(x.painted(foot, Hex.at_steps(PAINT, o, t)).keys(), Hex.at_steps(PAINT, o, t).filter(func(u): return seen.has(u) and not u in foot)))
	ok(wrong == 0 and rough > 100, "painted on rough land: %d of %d wrong" % [wrong, rough]); print("painted ranges held against the slow words: ", rough)
## The rule in its own slow words (no list worked out before, no short cut), to hold the quick answer against. base = how far.
## Whoever reaches somebody: no stores and walls (range 0), and no drafts, their numbers are not made yet.
func tried() -> Array: return Data.TOWER_IDS.filter(func(id): return Data.TOWERS[id].range > 0 and not Data.TOWERS[id].get("draft", false))
func slow_reach(w: World, id: String, v: Vector2i, turn: int, base: int) -> Dictionary:
	var d: Dictionary = Data.TOWERS[id]; var on := Hex.stand(d.shape, v, turn); var guns := Hex.guns(d.shape, on); var front := Hex.front(d.shape, turn); var eye := Hex.middle(guns); var close: bool = d.kind in Tower.CLOSE; var out := {}; var see := {}
	if not close: for g in guns: see[g] = old_reach(w, g, base, d.kind in Tower.LOBS or d.has("over"), on)
	if d.has("sees"):          # painted by hand
		if not close: for g in guns: see[g] = old_reach(w, g, 20, d.kind in Tower.LOBS, on)
		for a: Vector2i in d.sees: var u := turned(Hex.unaxial(Hex.axial(v) + a), v, turn); if w.h.has(u) and not u in on and (w.h[u] >= 0 and w.h[v] - w.h[u] >= Tower.DROP if d.kind == "pour" else close or guns.any(func(g): return see[g].has(u))): out[u] = 0
		return out
	for u: Vector2i in w.h:
		if u in on: continue
		var far: int = guns.map(func(g): return Hex.dist(g, u)).min(); var to := Hex.centre(u) - eye; var off := absf(rad_to_deg(front.angle_to(to)))
		if d.arc == 0:          # one straight row from its first gun
			var a := Hex.centre(u) - Hex.centre(guns[0]); if absf(front.cross(a)) > 0.1 or front.dot(a) < 0.0: continue
		elif d.arc < 360 and off > d.arc * 0.5 + rad_to_deg(0.012): continue          # the same patience as World._fan
		if far < d.get("near", 0): continue
		if close:
			if d.kind == "pour":          # oil runs down only, and never into water
				if far <= base and w.h[u] >= 0 and w.h[v] - w.h[u] >= Tower.DROP: out[u] = 0
				continue
			if far <= base and ([w.h[u], w.land.under[u]] if w.land.under.has(u) else [w.h[u]]).any(func(l): return absi(maxi(l, -1) - w.h[v]) <= base): out[u] = 0
			continue
		var l := guns.filter(func(g): return see[g].has(u)).map(func(g): return maxi(Hex.dist(g, u) - base, 0)); if l: out[u] = l.min()
	return out
func plain_reach(w: World, id: String, v: Vector2i, turn: int, more := 0) -> Dictionary: return Tower.cells_for(w, id, Hex.stand(Data.shape(id), v, turn), turn, Data.TOWERS[id].range + more)
## On level ground: how much each tower sees, that it turns with its ground, that rows are straight and blind rings blind.
func fans() -> void:
	var w := wide(); var many := {"archer": 18, "pikes": 3, "mangonel": 18, "ballista": 7, "frost": 12, "knight": 5, "trebuchet": 42, "spire": 33, "cannon": 18, "bastion": 57, "cathedral": 40, "colossus": 16}; var is_ := {}
	for id: String in tried():
		var d: Dictionary = Data.TOWERS[id]; if d.has("sees"): continue          # (paints)
		for v: Vector2i in [Vector2i(16, 16), Vector2i(17, 16)]:
			var first := plain_reach(w, id, v, 0); is_[id] = first.size()
			for t in 6:
				var on := Hex.stand(d.shape, v, t); var r := plain_reach(w, id, v, t); var guns := Hex.guns(d.shape, on); ok(same(r.keys(), first.keys().map(func(u): return turned(u, v, t))), "%s, turn %d: its reach turns with it" % [id, t]); ok(r.values().all(func(x): return x == 0), "%s: on level ground nothing is owed to height" % id)
				ok(not on.any(func(u): return r.has(u)), "%s: not its own ground" % id); ok(r.keys().all(func(u): return guns.any(func(g): return Hex.dist(g, u) <= d.range)), "%s: no further than %d" % [id, d.range]); ok(r.keys().all(func(u): return guns.all(func(g): return Hex.dist(g, u) >= d.get("near", 0))), "%s: blind to what is close" % id); ok(r == slow_reach(w, id, v, t, d.range), "%s, turn %d: the slow words say the same" % [id, t])
				if d.arc == 0: var l := r.keys(); l.sort_custom(func(a, b): return Hex.dist(a, guns[0]) < Hex.dist(b, guns[0])); var dir := Hex.dir_to(guns[0], l[0]); ok(range(l.size()).all(func(i): return Hex.dist(l[i], guns[0]) == i + 1 and (i == 0 or Hex.next(l[i - 1], dir) == l[i])) and Hex.DIRS[dir].distance_to(Hex.front(d.shape, t)) < 0.01, "%s, turn %d: one straight row before it" % [id, t])
				if d.arc == 360: ok(range(6).all(func(k): return r.has(Hex.next(guns[0], k)) or Hex.next(guns[0], k) in on), "%s: all round" % id)
	print("reach on level ground: ", is_); for id in many: ok(is_[id] == many[id], "%s reaches %d hexagons, not %d" % [id, many[id], is_[id]])
	var fuller := plain_reach(w, "archer", Vector2i(16, 16), 0, 1); ok(fuller.size() > is_.archer and fuller.values().all(func(x): return x == 0), "one hexagon more by level 2 is not owed to height")
	# at the edge of the land and beside a hole nothing breaks, and what is not there is not in reach
	for id: String in tried(): for t in 6: for v: Vector2i in [Vector2i(0, 0), Vector2i(33, 33), Vector2i(2, 31)]:
		var on := Hex.stand(Data.shape(id), v, t); if not on.all(func(u): return w.h.has(u)): continue
		var r := plain_reach(w, id, v, t); ok(r.keys().all(func(u): return w.h.has(u)) and r == slow_reach(w, id, v, t, Data.TOWERS[id].range), "%s at the edge %s, turn %d" % [id, v, t])
## Who stands high reaches further, one hexagon for each level, three at most; and is told which hexagons he owes to that.
func heights() -> void:
	var v := Vector2i(16, 16)
	for id: String in tried():
		if Data.TOWERS[id].has("sees"): continue
		var d: Dictionary = Data.TOWERS[id]; var low := plain_reach(wide(), id, v, 0); var was := low.size()
		for up in range(1, 6):
			var w := wide(); var on := Hex.stand(d.shape, v, 0); for u in on: w.set_level(u, 1 + up)
			var r := plain_reach(w, id, v, 0); var more := mini(up, 3)
			if d.kind == "pour": ok(r.is_empty() == (up < Tower.DROP) and r == slow_reach(w, id, v, 0, d.range), "%s, %d up: pours %s" % [id, up, "on nobody" if up < Tower.DROP else "down"]); continue
			if d.kind in Tower.CLOSE: ok(r.is_empty() == (up > d.range), "%s, %d up: strikes %s" % [id, up, "nobody" if up > d.range else "on"]); continue
			var guns := Hex.guns(d.shape, on); var far := func(u): return guns.map(func(g): return Hex.dist(g, u)).min()
			ok(r.keys().all(func(u): return far.call(u) <= d.range + more) and (r.size() > was or up > 3 and r.size() == was), "%s, %d up: %d hexagons, before %d" % [id, up, r.size(), was]); ok(low.keys().all(func(u): return r.get(u) == 0), "%s, %d up: what it saw before is not owed to height" % [id, up]); ok(r.keys().all(func(u): return r[u] == maxi(far.call(u) - d.range, 0)), "%s, %d up: the rest is, by as many hexagons as it is further away" % [id, up]); ok(r == slow_reach(w, id, v, 0, d.range), "%s, %d up: the slow words say the same" % [id, up]); was = r.size()
	# from below: nothing more, and a wall hides what lies behind it, except from what is lobbed
	var w := wide(); for x in 34: w.set_level(Vector2i(x, 13), 4)
	var over := func(id: String, base: int) -> int: return plain_reach(w, id, v, 0, base).keys().filter(func(u): return u.y < 12).size()
	ok(over.call("ballista", 0) == 0 and over.call("archer", 3) == 0 and over.call("mangonel", 2) > 5, "a wall of rock stops bolts and arrows, not stones"); var row := plain_reach(w, "ballista", v, 0); ok(row.size() == 3, "the row of a ballista ends at the wall: %s" % [row.keys()])
	w = wide(); for y in 16: w.set_level(Vector2i(16, y), -2)
	row = plain_reach(w, "ballista", v, 0); ok(row.size() == 9 and row[Vector2i(16, 7)] == 2, "deep water counts as its surface: two levels down, two hexagons further: %s" % row)
	# rough land, dug about, built on, with a bridge: every tower, every turn
	var rng := RandomNumberGenerator.new(); rng.seed = 11; var n := 0; var wrong := []; var level: Array = lands().slice(0, 14)
	for i in level.size():
		var x: World = level[i]; var keys := x.h.keys()
		for k in 24:
			var ids_ := tried(); var id: String = ids_[(k + i) % ids_.size()]; var u: Vector2i = keys[rng.randi() % keys.size()]; var t := rng.randi() % 6; var on := Hex.stand(Data.shape(id), u, t); if not on.all(func(q): return x.h.has(q)): continue
			var keep := on.map(func(q): return x.h[q]); for q in on: x.set_level(q, x.h[u])          # its own ground is level, as the game wants it
			var far: int = Data.TOWERS[id].range + (k % 2 if not Data.TOWERS[id].has("sees") else 0); n += 1; if Tower.cells_for(x, id, on, t, far) != slow_reach(x, id, u, t, far): wrong.append([i, id, u, t])
			for q in on.size(): x.set_level(on[q], keep[q])
	ok(wrong.is_empty() and n > 200, "%d towers on rough land: %d see something else than they should: %s" % [n, wrong.size(), wrong.slice(0, 5)]); print("towers on rough land held against the slow words: ", n)
var flat_: World
func wide() -> World:
	if not flat_:
		var row := []; row.resize(34); row.fill(1); var rows := []; for i in 34: rows.append(row)
		flat_ = small(rows)
	flat_.put_back(flat_.land.h); return flat_
## A flat land of our own: what fits, what the player is told, what a building blocks and reaches, and how it leaves.
func flat(l := 1) -> World:
	var row := []; row.resize(17); row.fill(l); var rows := []; for i in 17: rows.append(row)          # room for seven in a line, whichever way they are turned
	return small(rows)
func room() -> void:
	var w := flat(); var v := Vector2i(8, 8)
	for id: String in tried(): for t in 6:
		var f := Hex.stand(Data.shape(id), v, t); var size := f.size(); ok(w.misfits(id, f).is_empty(), "%s on %d level hexagons, turn %d" % [id, size, t])
		for u in f:
			w.build(Hex.foot(u)); var m := w.misfits(id, f); ok(m.size() == 2 and m.has(u) and m.why == "Already built on", "one is taken"); w.clear(Hex.foot(u))
			if size == 1: continue
			var words := "Needs %s level hexagons" % World.HOW_MANY[size]
			for q in [[1, ". Lower the red one"], [-1, ". Raise the red one"], [2, ". Red one: 2 too high"]]:
				w.set_level(u, 1 + q[0]); m = w.misfits(id, f); if size > 2: ok(m.size() == 2 and m.has(u) and m.why == words + q[1], "%s, one is %d off: %s" % [id, q[0], m])
				else: ok(m.size() == 2 and m.why.begins_with(words) and (m.why.contains("Raise the red one") or m.why.contains("Lower the red one") or m.why.contains("Red one: 2 too")), "%s, the two are %d apart: %s" % [id, q[0], m])
			w.set_level(u, -1); m = w.misfits(id, f); ok(m.size() == 2 and m.has(u) and m.why.begins_with("Not in water"), "%s, one is wet: %s" % [id, m])
			w.set_level(u, 1); w.feat[u] = "forest"; ok(w.misfits(id, f).size() == 2, "one is wooded"); w.feat.erase(u)
	var t := Hex.stand("chevron", v, 2)
	var crag: int = range(20).filter(func(l): return World.look(l) >= 4)[0]          # the lowest level that looks like one
	for u in t: w.set_level(u, crag)
	ok(w.misfits("frost", t).size() == 4 and w.misfits("frost", t).why == World.STEEP and w.misfits("archer", [t[0]] as Array[Vector2i]).is_empty(), "crags carry archers only")
	w.set_level(t[0], crag - 1); w.set_level(t[1], crag - 1); var m := w.misfits("frost", t); ok(m.size() == 2 and m.has(t[2]) and m.why.ends_with("Lower the red one"), "one crag: %s" % m)
	w.set_level(t[0], 0); w.set_level(t[1], -1); w.set_level(t[2], 0); m = w.misfits("frost", t); ok(m.why == "Not in water. Raise the red one", "a wet one beside two dry ones: %s" % m)
	for u in t: w.set_level(u, -1)
	ok(w.misfits("frost", t).size() == 4 and w.misfits("frost", t).why == World.WET, "all wet")
	var out_ := Hex.stand("flower", Vector2i(0, 3), 1); ok(w.misfits("colossus", out_).size() == 1 + out_.filter(func(u): return not w.h.has(u)).size() and w.misfits("colossus", out_).why == "Out in the mist", "beyond the edge")
	# standing there: every hexagon knows it, the road goes round all of it; taken down, all of them are free again
	for id: String in tried(): for turn in 6:
		w = flat(0); var f := Hex.stand(Data.shape(id), v, turn); w.build(f); ok(w.occ.size() == f.size() and f.all(func(u): return w.occ[u] == v and w.blocked(u)), "%s takes %d hexagons" % [id, f.size()])
		var p := w.path(Vector2i(8, 0), Vector2i(8, 16)); ok(not p.is_empty() and not p.any(func(u): return u in f), "the road goes round %s, turn %d" % [id, turn]); ok(f.size() == 1 or f.all(func(u): return w.paved(u)), "%s: its paving lies on all of it" % id)
		w.clear(f); ok(w.occ.is_empty() and not f.any(func(u): return w.blocked(u) or w.paved(u)) and w.path(Vector2i(8, 0), Vector2i(8, 16)) == flat(0).path(Vector2i(8, 0), Vector2i(8, 16)), "%s leaves nothing behind" % id)
	ok(w.beside(Hex.foot(v)).size() == 6 and w.beside(Hex.foot(v, 7)).size() == 12, "without a front one strikes all round")
	# a gap of two hexagons in a wall: a pike wall would close it
	w = flat(0)
	for x in 17: if not x in [8, 9]: w.set_level(Vector2i(x, 5), 5)
	var gap := Hex.stand("pair", Vector2i(8, 5), 1); ok(same(gap, [Vector2i(8, 5), Vector2i(9, 5)]), "a pike wall lies right in it: %s" % [gap]); w.suppose(gap); ok(w.path(Vector2i(8, 0), Vector2i(8, 9)).is_empty(), "a tower can close a gap"); w.suppose(); ok(w.path(Vector2i(8, 0), Vector2i(8, 9)).size() == 10, "only while it is supposed")
	w.suppose([Vector2i(8, 5)]); ok(not w.path(Vector2i(8, 0), Vector2i(8, 9)).is_empty(), "a small one leaves a way"); w.suppose()
	# round a bridge: the quick look at the ground knows the way over it and the way under it
	var g := small([[0, 1, 2, 2, 2, 1, 0], [-2, -2, -2, -2, -2, -2, -2]], {"BRIDGE": [Vector2i(3, 0)], "UNDER": {Vector2i(3, 0): -2}, "SPAWN": [Vector2i(0, 0)], "SPAWN_DIR": [2], "GATE": Vector2i(6, 0)})
	ok(not g.open_if([Vector2i(2, 0)]) and not g.open_if([Vector2i(4, 0)]), "nothing may stand before a bridge that is the only way"); ok(not g.open_if([Vector2i(2, 0)], 1) and g.open_if([Vector2i(2, 0)], -1), "nor may its ramp be raised out of reach, but lowered")
	g = small([[0, 0, 3, 0, 0], [0, 0, 0, 0, 0], [9, 9, 9, 9, 9]], {"BRIDGE": [Vector2i(2, 0)], "UNDER": {Vector2i(2, 0): 0}, "SPAWN": [Vector2i(0, 0)], "SPAWN_DIR": [2], "GATE": Vector2i(4, 0)})
	for u in [Vector2i(1, 0), Vector2i(1, 1), Vector2i(2, 1), Vector2i(3, 1)]: g.build([u]); var free_ := not g.path(Vector2i(0, 0), Vector2i(4, 0)).is_empty(); g.clear([u]); ok(g.open_if([u]) == free_, "a tower at %s, the road runs under the bridge: %s" % [u, free_])
	ok(not g.open_if([Vector2i(1, 0), Vector2i(1, 1)] as Array[Vector2i]) and g.open_if([Vector2i(2, 1)]), "two of them close it, one beside the arch does not")
	var three := g.reach([Vector2i(0, 0), Vector2i(0, 1)] as Array[Vector2i], 4); ok(three.has(Vector2i(4, 0)) and not three.has(Vector2i(0, 1)), "a tower on more hexagons shoots under it too")

# ------------------------------------------------------------------ the quick answers are the old answers
static func old_path(w: World, from: Vector2i, to: Vector2i, climb := 1, floats := false, ignore_blocks := false) -> Array[Vector2i]:
	var cost := {from: 0.0}; var prev := {}; var open := {from: 0.0}
	while not open.is_empty():
		var u: Vector2i; var best := INF
		for k in open: if open[k] < best: best = open[k]; u = k
		open.erase(u)
		if u == to: break
		for d in 6:
			var v := Hex.next(u, d)
			if not w.h.has(v) or (not ignore_blocks and v != to and w.blocked(v)): continue
			if w.h[v] <= -2 and not floats: continue
			var a: int = maxi(w.h[u], -1); var b: int = maxi(w.h[v], -1); var s := b - a
			if absi(s) > climb: continue
			var n: float = cost[u] + 1.0 + (1.2 * s if s > 0 else 0.0) + (0.0 if floats or w.h[v] >= 0 else 1.0) + 0.001 * d
			if n < cost.get(v, INF): cost[v] = n; prev[v] = u; open[v] = n
	var out: Array[Vector2i] = []
	if not cost.has(to): return out
	var x := to
	while x != from: out.push_front(x); x = prev[x]
	out.push_front(from); return out
## The reach as it was asked for one hexagon, a bridge open below.
static func old_reach(w: World, t: Vector2i, base: int, lob := false, own: Array = []) -> Dictionary:
	var out := {}; var ht: int = w.h[t]; var a := Hex.centre(t); var under := w.land.under
	for v: Vector2i in w.h:
		var d := Hex.dist(t, v)
		if d == 0: continue
		for l: int in ([w.h[v], under[v]] if under.has(v) else [w.h[v]]):
			if d > base + clampi(ht - maxi(l, -1), 0, 3): continue
			var sees := true; var b := Hex.centre(v); var y0: float = w.h[t] + 1.3; var y1: float = maxi(l, -1) + 0.7
			for i in ([] if lob else range(1, d * 4)):
				var f := float(i) / (d * 4); var p := a.lerp(b, f); var u := Hex.at(p.x, p.y); var y := lerpf(y0, y1, f) + 0.05 + 1e-6          # what only touches the line does not stand higher than it, whatever the last digit says
				if u != t and u != v and not u in own and w.h.has(u) and w.h[u] > y and (not under.has(u) or under[u] > y or y > w.h[u] - 0.9): sees = false; break
			if sees: out[v] = true
	return out
## Lands: the level itself as it is, dug about and built on; smooth made-up hills; plain noise; and two with walls up to 17 levels high.
func lands() -> Array:
	var out := []; var rng := RandomNumberGenerator.new(); rng.seed = 7
	for i in 16:
		var w := World.new()
		if i >= 5:
			var f := FastNoiseLite.new(); f.seed = i; f.frequency = 0.09 if i < 11 else 0.9
			for v in w.h: w.h[v] = clampi(roundi(1.0 + f.get_noise_2d(v.x * 1.5, v.y * 1.73) * (7.0 if i < 11 else 4.0 if i < 14 else 30.0)), -2, 5 if i < 14 else 15)
			w._index()
		var keys := w.h.keys()
		if i > 0: for k in 8 * i: var v: Vector2i = keys[rng.randi() % keys.size()]; w.set_level(v, clampi(w.h[v] + rng.randi_range(-1, 1), -2, 15))
		if i > 0: for k in 2 * i: var v: Vector2i = keys[rng.randi() % keys.size()]; var f := Hex.foot(v, [1, 3][k % 2], k % 6); if f.all(func(u): return w.h.has(u) and not w.blocked(u)): w.build(f)
		out.append(w)
	return out
## What a road costs, in thousandths, as the search counts.
static func toll(w: World, p: Array[Vector2i], floats: bool) -> int:
	var n := 0
	for i in range(1, p.size()): var there := w.level_on(p, i); n += 1000 + 1200 * maxi(maxi(there, -1) - maxi(w.level_on(p, i - 1), -1), 0) + (0 if floats or there >= 0 else 1000) + Hex.dir_to(p[i - 1], p[i])
	return n
## Every road is as good as the one the old plain search finds; a supposed building or dig gives the very road that the real one gives (or, seldom, another one of exactly the same price); and the quick look whether the gates stay open is right.
func same_roads() -> void:
	var rng := RandomNumberGenerator.new(); rng.seed = hash(OS.get_cmdline_user_args()); var n := 0; var wrong := 0; var made := 0; var guess := 0; var flips := 0; var looks := 0; var shut := 0
	for w: World in lands():
		var keys := w.h.keys(); var asks := []; var l := w.land
		for s in l.spawn: for k in [[1, false], [2, false], [1, true]]: asks.append([s, l.gate, k[0], k[1], false])
		for i in 14: asks.append([keys[rng.randi() % keys.size()], keys[rng.randi() % keys.size()], rng.randi_range(1, 2), i % 4 == 0, false])
		for i in 3: asks.append([l.gate, keys[rng.randi() % keys.size()], 24, true, true])          # the workers climb anything
		for a in asks:
			var p := w.path(a[0], a[1], a[2], a[3], a[4]); n += 1; made += int(not p.is_empty())
			if l.under.is_empty(): var o := old_path(w, a[0], a[1], a[2], a[3], a[4]); if p.is_empty() != o.is_empty() or toll(w, p, a[3]) != toll(w, o, a[3]): wrong += 1
			for i in 4:
				var on: Vector2i = p[rng.randi() % p.size()] if p.size() > 2 and i < 3 else keys[rng.randi() % keys.size()]; var f := Hex.foot(on, [1, 3, 7, 1][i], i); var d := 0
				if i == 3 or rng.randi() % 4 == 0: f = [on] as Array[Vector2i]; d = 1 if w.h[on] < -1 or (w.h[on] < 15 and rng.randi() % 2) else -1          # one level up or down
				else: f = f.filter(func(u): return w.h.has(u) and not w.blocked(u) and u != a[0] and u != a[1])
				if f.is_empty() or (l.bridge + l.spawn + [l.gate]).any(func(u): return u in f): continue          # nobody may touch those
				w.suppose(f, d); var q := w.path(a[0], a[1], a[2], a[3], a[4]); w.suppose(); var out := {}; var roads := l.spawn.all(func(s): return not w.path(s, l.gate).is_empty()); var open := roads and w.open_if(f, d)
				if d: w.set_level(on, w.h[on] + d)
				else: w.build(f)
				var r := w.path(a[0], a[1], a[2], a[3], a[4]); guess += 1
				if q != r:
					if q.is_empty() == r.is_empty() and toll(w, q, a[3]) == toll(w, r, a[3]): flips += 1
					else: wrong += 1
				if roads: looks += 1; shut += int(not open); if open != l.spawn.all(func(s): return not w.path(s, l.gate).is_empty()): wrong += 1
				if d: w.set_level(on, w.h[on] - d)
				else: w.clear(f)
	ok(wrong == 0, "roads: %d of %d differ" % [wrong, n + guess + looks]); print("roads: %d asked (%d open), %d supposed, %d times looked whether the gates stay open (%d times not), %d wrong, %d other roads of the same price" % [n, made, guess, looks, shut, wrong, flips])
func same_reach() -> void:
	var n := 0; var wrong := 0; var many := 0
	var over := small(range(9).map(func(r): return range(11).map(func(c): return 4 if r == 4 else [-2, 0, 1, 3][(r * 5 + c * 3) % 4])), {"BRIDGE": range(2, 9).map(func(c): return Vector2i(c, 4)), "UNDER": {Vector2i(4, 4): 0, Vector2i(5, 4): 1}})          # a long bridge over broken ground
	for w: World in lands().slice(0, 9) + [over]:
		var keys := w.h.keys()
		for i in 60:
			var v: Vector2i = keys[(i * 37) % keys.size()]
			for lob in [false, true]:
				var a := w.reach([v] as Array[Vector2i], 2 + i % 2, lob); var b := old_reach(w, v, 2 + i % 2, lob); n += 1; many += b.size()
				if a.size() != b.size() or not b.keys().all(func(u): return a.has(u)): wrong += 1; print("     ", v, " level ", w.h[v], lob, " more: ", a.keys().filter(func(u): return not b.has(u)), " less: ", b.keys().filter(func(u): return not a.has(u)))
	ok(wrong == 0, "reach: %d of %d differ" % [wrong, n]); print("reach as before: %d towers, %d hexagons, %d wrong" % [n, many, wrong])
func speed() -> void:
	var w := World.new(); var l := w.land; var p := w.path(l.spawn[0], l.gate); print("land of %d hexagons, road of %d" % [w.h.size(), p.size()]); var keys := w.h.keys(); var t := 0
	t = Time.get_ticks_usec(); for i in 100: w._stale(); w.path(l.spawn[0], l.gate)
	print("  a road               %.0f us" % ((Time.get_ticks_usec() - t) / 100.0)); t = Time.get_ticks_usec(); for i in 1000: w.path(l.spawn[0], l.gate)
	print("  asked again          %.2f us" % ((Time.get_ticks_usec() - t) / 1000.0)); t = Time.get_ticks_usec(); for i in 200: w.open_if(Hex.foot(p[4 + i % (p.size() - 8)], 3, i % 6).filter(func(u): return w.h.has(u)))
	print("  do three hexagons on the road close it?  %.0f us" % ((Time.get_ticks_usec() - t) / 200.0)); t = Time.get_ticks_usec(); for i in 200: w.open_if([p[4 + i % (p.size() - 8)]], 1 - i % 2 * 2)
	print("  does a dig close it?  %.0f us" % ((Time.get_ticks_usec() - t) / 200.0)); t = Time.get_ticks_usec(); for i in 200: w.reach([keys[i * 41 % keys.size()]] as Array[Vector2i], 2)
	print("  a reach              %.0f us" % ((Time.get_ticks_usec() - t) / 200.0)); t = Time.get_ticks_usec(); for i in 100: w.set_level(p[5], w.h[p[5]])
	print("  a dig                %.0f us" % ((Time.get_ticks_usec() - t) / 100.0)); var slow_ := []
	for id: String in tried():          # what a preview costs each time the hand moves: on this land where it stands, at the lookout of a hill, and seen for the first time
		var spots: Array = keys.filter(func(v): return [0, 1, 4].all(func(c): return Hex.stand(Data.shape(id), v, c).all(func(u): return w.h.has(u)))); spots.sort_custom(func(a, b): return w.h[a] > w.h[b]); spots = spots.slice(0, 60) + spots.slice(spots.size() / 3, spots.size() / 3 + 60); World._fans = {}; var worst := 0; var all_ := []          # the middle one of all counts: one that had to wait for another program says nothing
		var first := Time.get_ticks_usec(); plain_reach(w, id, spots[0], 0); first = Time.get_ticks_usec() - first; for v in spots: for k in 2: plain_reach(w, id, v, k * 3 + 1)
		for v in spots: for k in 2:
			var best := 1 << 30; for i in 3: t = Time.get_ticks_usec(); plain_reach(w, id, v, k * 3 + 1); best = mini(best, Time.get_ticks_usec() - t)
			all_.append(best); worst = maxi(worst, best)          # the best of three at each place
		all_.sort(); var mid: int = all_[all_.size() / 2]
		slow_.append("%s %d (worst %d, first time %d)" % [id, mid, worst, first]); ok(mid < (1500 if Data.size(id) < 8 and Tower.reach_of(id) * Data.TOWERS[id].arc < 2000 else 5000), "a preview of %s takes %d us (about 1000 on a quiet computer)" % [id, mid])
	print("  previews, us: ", ", ".join(slow_))

## The best ground for every tower on this land as it is, for Valley.SHOW and Valley.TRY: [column, row, turn] with how much of the roads it reaches; the places of one tower do not overlap.
func sites(w: World) -> void:
	var on := {}
	for s in w.land.spawn: for u in w.path(s, w.land.gate): on[u] = true
	for id: String in tried():
		var list := []; var used := {}; var out := []
		for v: Vector2i in w.h: for c in 6:
			var f := Hex.stand(Data.shape(id), v, c)
			if not w.misfits(id, f) and not f.any(func(u): return on.has(u)): list.append([Tower.cells_for(w, id, f, c, Data.TOWERS[id].range).keys().filter(func(u): return on.has(u)).size(), v, c])
		list.sort_custom(func(a, b): return a[0] > b[0])
		for x in list:
			var f := Hex.stand(Data.shape(id), x[1], x[2])
			if x[0] == 0 or f.any(func(u): return used.has(u)): continue
			for u in f: used[u] = true
			out.append("[%d, %d, %d] %d" % [x[1].x, x[1].y, x[2], x[0]])
		print("room for %s: %d places side by side; best: %s" % [id, out.size(), "  ".join(out.slice(0, 12))]); ok(out.size() > 0, "the first valley has room for %s" % id)
	var near_ := []          # one dig away from being a place
	for v: Vector2i in w.h: for c in 6:
		var m := w.misfits("knight", Hex.stand("rhombus", v, c))
		if m.size() == 2 and m.why.ends_with("the red one") and not Hex.stand("rhombus", v, c).any(func(u): return on.has(u)): near_.append("[%d, %d, %d]" % [v.x, v.y, c])
	print("one dig away from a place for a knight: %d; %s" % [near_.size(), "  ".join(near_.slice(0, 14))])
	# the land must hold what the click test asks for
	var where := {}; for k in ["big", "uneven"]: where[k] = load("res://scripts/smoke.gd").ground_for(w, k); print("the click test's \"%s\" place: %s (%s)" % [k, where[k], "named by the land" if Valley.TRY.has(k) else "found"]); ok(where[k].size() == 3, "there is ground for it")
	var big := Hex.stand("rhombus", Vector2i(where.big[0], where.big[1]), where.big[2]); var m := w.misfits("knight", Hex.stand("rhombus", Vector2i(where.uneven[0], where.uneven[1]), where.uneven[2]))
	ok(w.misfits("knight", big).is_empty() and World.look(w.h[big[0]]) < 3 and not big.any(func(u): return on.has(u) or u in [Valley.TRY.tower, Valley.TRY.ford, Valley.TRY.farm]), "\"big\" is a free place for a big tower")
	ok(m.size() == 2 and m.why.ends_with("the red one"), "\"uneven\" is one dig away from a place: %s" % m)
