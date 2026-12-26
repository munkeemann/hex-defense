class_name Wonders
extends Node3D
## The landmarks of the growing land, each made for the card that brings it: the Golden Oak, the fortress ruin, the giants' bridge, wheat, slabs through high water, crystals, and one small thing for lands that lack a face.
##     var o := Wonders.new(); add_child(o); o.setup(board, light)
##     Grow.join(w, p); Wonders.claim(w, p); board.grow(); board.paving(); o.take(p)          each time land is added; claim() and take() for the first piece too
##     o.built(w)                                                                             after something was built, taken down or paved: wheat and leaves make way
## Models: art/wonders.py -> assets/wonders. Everything of one kind in one piece of land is one batch.
const PLACES := {"oak": "The Golden Oak", "pier": "Giants' bridge", "ruin": "Fallen fortress", "cutstone": "Cut stone", "ore": "Ore rock"}          ## for Data.PLACES
const WHY := {"oak": "The Golden Oak", "pier": "Old bridge", "ruin": "Ruin", "cutstone": "Fallen stones in the way", "ore": "Ore rock in the way", "site": "Old site: build beside it"}          ## for World.taken
const KEPT := ["oak", "pier", "ruin", "cutstone", "ore", "site"]          ## for World.WALLS: nobody walks or builds there, and Board draws nothing of its own
var b: Board
var light: Node3D
var stands := {}                         ## cell -> [[batch, number, transform], ...]: what makes way for a building or a road
var hearts := {}                         ## number of the piece -> where the eye should go (x, z)
var hidden := {}
var oaks: Array[MeshInstance3D] = []
var _skins := {}                         ## models with the materials of this board; they go when the run goes
var _warm := {}

func setup(board: Board, lamps: Node3D = null) -> void: b = board; light = lamps; name = "Wonders"; warm()
## Reads all models once, while a run begins: later nothing waits for the disk.
func warm() -> void:
	for f in ResourceLoader.list_directory("res://assets/wonders"): if f.ends_with(".glb"): Models.mesh("wonders", f.get_basename())
	for f in ["oak", "leaf_fall", "warm"]: load("res://shaders/%s.gdshader" % f)
	for n: String in ["oak", "waypost"]: skin(n, Models.mat("vc"))
	for n: String in ["fort_keep", "fort_wall_a", "fort_wall_b", "fort_wall_c", "fort_wall_d", "fort_wall_e", "menhir_a", "menhir_b", "ward"]: skin(n, warm_mat("keep" if n == "fort_keep" else "stone"))
	for n: String in ["pier_a", "pier_b", "pier_c"]: skin(n, b.tile_mat)
	for n: String in ["wheat_a", "wheat_b"]: skin(n, warm_mat("wheat"))

# ------------------------------------------------------------------ the rules' side
## Tells the world what stands on the new land. Nothing that was free is closed.
static func claim(w: World, p: Grow.Piece) -> void:
	var x := p.extra
	for k: String in ["oak", "pier", "ruin"]: for v: Vector2i in x.get(k, []): w.feat[v] = k
	for k: String in ["cutstone", "ore"]: for v in loose(p, k): w.feat[v] = k
	var coat: Dictionary = w.get_meta("coat", {}); for v in fields(w, p) + x.get("brook", []): coat[v] = true          # wheat and fords: the board plants no grass of its own there
	w.set_meta("coat", coat); Regions.claim(w, p); Sites.mark(w, p)
## Is this hexagon under wheat or high water? Board.nature_in() leaves it bare.
static func coated(w: World, v: Vector2i) -> bool: return w.has_meta("coat") and w.get_meta("coat").has(v)
## The wheat of a piece: a little wider than the cells the map names, for it is only a coat; anybody may walk and build in it.
static func fields(w: World, p: Grow.Piece) -> Array:
	var all: Array = p.extra.get("field", []).duplicate(); if all.is_empty() or p.sown: return all
	for v: Vector2i in p.land.h:
		if v in all or p.land.h[v] < 0 or w.feat.get(v, "") != "": continue
		if range(6).filter(func(d): return Hex.next(v, d) in all and p.land.h.get(Hex.next(v, d), -9) == p.land.h[v]).size() > 1: all.append(v)
	return all
## The boulders of these two cards are something better.
static func loose(p: Grow.Piece, what: String) -> Array:
	if p.card != {"cutstone": "Broken Bridge", "ore": "Rock Steps"}[what]: return []
	return p.land.rocks.filter(func(v): return not v in p.extra.pier and not v in p.extra.ruin)
## The great tower of the ruin stands on three hexagons: the corner they share.
static func keep_at(p: Grow.Piece) -> Vector2: return middle(p.extra.ruin)
static func middle(cells: Array) -> Vector2: return cells.reduce(func(sum, v): return sum + Hex.centre(v) / cells.size(), Vector2.ZERO)
## The crystal of one spring (Board.nature): in a gorge full of them great ones stand in the middle, low ones at the rim. A lone spring looks as it always did.
static func spring(board: Board, v: Vector2i) -> Node3D:
	var n := 0; for d in 6: n += int(board.w.land.h.has(Hex.next(v, d)) and Hex.next(v, d) in board.w.land.crystal)
	var o := Models.make("wonders", "gem_" + ("a" if n > 4 or n > 2 and board.turn(v, 5) % 2 else "b" if n > 2 else "c")) if n > 1 else Models.make("terrain", "crystals")
	o.set_meta("yaw", board.turn(v, 6) % 6 * PI / 3.0 if n > 1 else PI); return o

## The high waters of the whole land with the fords in them: what Grow.ponds() gives, plus the hexagons where a lane wades from one lake to the next. For Scenery.pond(): each group is one sheet of water, its first hexagon a lake if it has one.
static func waters(pieces: Array) -> Array:
	var left := {}; var lakes := {}; var o := []
	for p in pieces:
		for v: Vector2i in p.land.tarn: left[v] = p.land.tarn_level[v]; lakes[v] = true
		for v: Vector2i in p.extra.get("brook", []): left[v] = p.land.h[v]
	for v: Vector2i in lakes.keys() + left.keys():
		if not left.has(v): continue
		var g: Array[Vector2i] = [v]; var l: int = left[v]; left.erase(v)
		for u in g: for d in 6: var x := Hex.next(u, d); if left.get(x, -99) == l: left.erase(x); g.append(x)
		o.append(g)
	return o

# ------------------------------------------------------------------ helpers
static func rolled(v: Vector2i, salt := 0) -> float: return absi(hash(Vector3i(v.x, v.y, salt))) % 1000 / 1000.0
static func turned(yaw: float, at: Vector3, size := 1.0) -> Transform3D: return Transform3D(Basis(Vector3.UP, yaw) * Basis.from_scale(Vector3.ONE * size), at)
func at(v: Vector2i, up := 0.0) -> Vector3: var c := Hex.centre(v); return Vector3(c.x, b.level(v) * Hex.LEVEL + up, c.y)
func own_level(p: Grow.Piece, v: Vector2i) -> int: return p.land.h.get(v, b.level(v))
## A model whose parts take the board's own materials: "vc" the given one, "leaf" the oak's.
func skin(n: String, vc: Material) -> Mesh:
	var key := [n, vc]
	if not _skins.has(key):
		var m: Mesh = Models.mesh("wonders", n).duplicate()
		for i in m.get_surface_count():
			var k: String = _kinds(n)[i]
			if k == "leaf": var lm := ShaderMaterial.new(); lm.shader = load("res://shaders/oak.gdshader"); m.surface_set_material(i, lm)
			elif k == "vc": m.surface_set_material(i, vc)
		_skins[key] = m
	return _skins[key]
## The board's light, but warm in the shade (warm.gdshader): "stone" for old walls, "keep" the same with a fire inside, "wheat".
func warm_mat(k: String) -> ShaderMaterial:
	if not _warm.has(k):
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/warm.gdshader"); _warm[k] = m
		if k == "keep": m.set_shader_parameter("fire", Vector4(0.1, 0.9, -0.1, 4.4))
		if k == "wheat": m.set_shader_parameter("wind", 0.075); m.set_shader_parameter("through_", Vector3(0.12, 0.08, 0.01)); m.set_shader_parameter("shade", Vector3(0.20, 0.16, 0.08)); m.set_shader_parameter("shade_eve", Vector3(0.22, 0.14, 0.05))
	return _warm[k]
## Would the player see something this high on v, looking north from the usual height? The land south of it may hide it.
static func seen(w: World, v: Vector2i, up := 1.0, more := {}) -> bool:          # more: land that is chosen but not laid yet, so the world does not know its heights
	var y := World.foot(w.h.get(v, more.get(v, 0)))
	for k in range(1, 20): var u := v + Vector2i(0, k); if (w.h.has(u) or more.has(u)) and World.foot(w.h.get(u, more.get(u, 0))) > y + up + (k * Hex.S3 - Hex.S3 * 0.5) * 0.7265: return false
	return true
static func _kinds(n: String) -> Array: return ["vc", "leaf"] if n == "oak" else ["vc", "metal"] if n.begins_with("ore") else ["vc"]
## Many of one thing. list: [transform, custom data, cell or null]: with a cell it makes way there. A fourth, the cell again: it stays under a building and only goes up and down with its ground.
func many(home: Node3D, n: String, vc: Material, list: Array, shadow := true, gone := 0.0) -> MultiMeshInstance3D:
	if list.is_empty(): return null
	var mi := MultiMeshInstance3D.new(); var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = skin(n, vc); mm.instance_count = list.size(); mi.multimesh = mm
	for i in list.size():
		mm.set_instance_transform(i, list[i][0]); mm.set_instance_custom_data(i, list[i][1])
		if list[i].size() > 2 and list[i][2] != null: stands.get_or_add(list[i][2], []).append([mm, i, list[i][0]])
		if list[i].size() > 3: along.get_or_add(list[i][3], []).append([mm, i, list[i][0], b.y_of(list[i][3])])
	if not shadow: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if gone > 0.0: mi.visibility_range_end = gone; mi.visibility_range_end_margin = 3.0
	home.add_child(mi); return mi
const PLAIN := Color(0, 0, 0, 0)

# ------------------------------------------------------------------ the pictures' side
## Lays everything a piece of land brings.
func take(p: Grow.Piece) -> void:
	var home := Node3D.new(); home.name = "Piece%d" % p.index; add_child(home); var x := p.extra
	for v: Vector2i in x.get("oak", []): oak(home, p, v)
	if x.get("ruin", []): fortress(home, p)
	if x.get("pier", []): bridge(home, p)
	if x.get("field", []): wheat(home, p)
	if x.get("brook", []): ford(home, p)
	rubble(home, "cutstone", loose(p, "cutstone")); rubble(home, "ore", loose(p, "ore"))
	Sites.stage(self, home, p)
	match p.card:
		"Crescent Lake": lilies(home, p)
		"The Old Wood": elders(home, p)
		"The Balcony", "Hanging Valley": vines(home, p)
		"Wide Basin": circle(home, p); waypost(home, p)
		"Two Rivers", "High Side Valley": waypost(home, p)
		"Lake beyond the Pass": pass_stones(home, p)
		"The Narrows": wards(home, p)
		"Twin Tables", "Ford of the Islands": pines(home, p)
		_: if p.card in Market.CARDS: Market.stand(self, home, p)
	for v: Vector2i in stands: if not base.has(v): base[v] = b.y_of(v); dry[v] = p.land.h.get(v, 0) >= 0
	hearts[p.index] = _heart(p); built(b.w)
## The whole land at once, if it is not handed over piece by piece.
func take_all(pieces: Array) -> void: for p in pieces: take(p)
## Where the eye should go on a piece of land (x, z): for the camera after a choice, for pictures, for a name over the land.
func heart(p: Grow.Piece) -> Vector2: return hearts[p.index] if hearts.has(p.index) else _heart(p)
func _heart(p: Grow.Piece) -> Vector2:
	for k in ["oak", "pier", "field"]: if p.extra.get(k, []): return middle(p.extra[k])
	if p.extra.get("ruin", []): return keep_at(p)
	if p.index == 0: return Hex.centre(p.land.castle)
	if p.card == "Crystal Gorge" and p.land.crystal:          # toward its mouth, where the blue can be seen
		var l: Array = p.land.crystal.filter(func(v): return seen(b.w, v, 1.0, p.land.h)); if l.is_empty(): l = p.land.crystal
		var c := middle(p.land.h.keys()); l.sort_custom(func(u, v): return Hex.centre(u).distance_to(c) < Hex.centre(v).distance_to(c)); return middle(l.slice(0, 5))
	if p.land.kings: return middle(p.land.kings.map(func(k): return k[0]))
	if p.land.falls and p.card == "Hanging Valley": return Hex.centre(p.land.falls[0].foot)
	return middle(p.land.h.keys())
## Buildings and roads: what grows there makes way, and comes back when they are gone.
func built(w: World) -> void:
	for v: Vector2i in stands:
		var off: bool = w.occ.has(v) or b.on_road(v) or dry.get(v, false) and w.h[v] < 0          # what grew on dry ground does not stand in the water that was let in
		if afloat.has(v) and w.h[v] >= 0: off = true          # and what swam there does not lie on dry land
		if off == hidden.has(v): continue
		if off: hidden[v] = true
		else: hidden.erase(v)
		ride(v)
## The player digs: what stands on that ground goes along.
func ride(v: Vector2i) -> void:
	for s in stands.get(v, []): var tr: Transform3D = s[2]; tr.origin.y += 0.0 if afloat.has(v) else b.y_of(v) - base.get(v, b.y_of(v)); s[0].set_instance_transform(s[1], tr.scaled_local(Vector3.ONE * 0.001) if hidden.has(v) else tr)
	for s in along.get(v, []): var tr: Transform3D = s[2]; tr.origin.y += b.y_of(v) - s[3]; s[0].set_instance_transform(s[1], tr)
var along := {}                          ## cell -> [[batch, number, transform, how high the cell lay], ...]: walls that nothing makes way for
var base := {}                           ## cell -> how high it lay when its things were laid
var dry := {}                            ## cells that were no water then
var afloat := {}                         ## cells whose things swim: they stay on the water when its bed is dug

## ---- the Golden Oak: the most beautiful thing in a run. Its trunk takes one hexagon; below its crown towers find room.
func oak(home: Node3D, p: Grow.Piece, v: Vector2i) -> void:
	var o := MeshInstance3D.new(); o.mesh = skin("oak", Models.mat("vc")); o.transform = turned((rolled(v) - 0.5) * 0.5, at(v)); o.lod_bias = 6.0; home.add_child(o); oaks.append(o)
	var a := []; var c := []
	for q: Array in Hex.near(v.x & 1, 3):
		var u: Vector2i = v + q[1]
		if own_level(p, u) < 0 or q[0] == 0 or rolled(u, 2) < 0.12 * q[0] * q[0] - 0.2: continue
		(a if rolled(u, 3) < 0.5 else c).append([turned(rolled(u, 4) * TAU, at(u)), PLAIN, u])
	many(home, "oak_litter_a", b.plant_mat, a, false, 50.0); many(home, "oak_litter_b", b.plant_mat, c, false, 50.0)
	var fm := ShaderMaterial.new(); fm.shader = load("res://shaders/leaf_fall.gdshader"); var fall := []
	for i in 22: fall.append([Transform3D(Basis(), at(v)), Color(rolled(v, 20 + i), rolled(v, 50 + i), 1.2 + 2.6 * rolled(v, 80 + i), 0.06 + 0.05 * rolled(v, 110 + i))])
	var mi := many(home, "oak_leaf", fm, fall, false, 60.0); mi.custom_aabb = AABB(at(v) - Vector3(6, 1, 6), Vector3(12, 8, 12))
	if light and light.has_method("lamp"): light.lamp(at(v, 3.1) + Vector3(0, 0, 1.6), Color("ffbf52"), 1.5, 7.0).set_meta("eve", 0.8)          # a warm glow under the crown in the evening

## ---- Fortress Rock: one tall broken tower at the far brink, with a light inside; from it the ring wall runs along the brink to both sides, lower and lower. The rock before it is free: there towers stand as the garrison once did.
func fortress(home: Node3D, p: Grow.Piece) -> void:
	var k := keep_at(p); var r: Array = p.extra.ruin; var l := own_level(p, r[0]); var top := r.duplicate(); var seen_ := {}; var y := l * Hex.LEVEL; for v in r: seen_[v] = true
	for v in top: for d in 6: var u := Hex.next(v, d); if not seen_.has(u) and own_level(p, u) == l and p.land.h.has(u) and Hex.centre(u).distance_to(k) < 12.0: seen_[u] = true; top.append(u)
	var stone := warm_mat("stone"); many(home, "fort_keep", warm_mat("keep"), [[turned(0.0, Vector3(k.x, y, k.y)), PLAIN]]); var walls := {}; var c := middle(top)
	var line := []          # [middle of the edge, kind, how it lies, the hexagon it stands on]
	for v: Vector2i in top:
		for d in 6:
			if d == 3 or v in r or own_level(p, Hex.next(v, d)) > l - 3 or b.on_road(v): continue          # open toward the player: whoever stands there is seen
			var m: Vector2 = Hex.centre(v) + Hex.DIRS[d] * 0.866; var far := absf(angle_difference((k - c).angle(), (m - c).angle())); var side := signf(angle_difference((k - c).angle(), (m - c).angle()))
			if far > 1.95: continue
			var tall := 3 if far < 0.95 else 2 if far < 1.45 else 1; var kind: String = "abc"[3 - tall]
			if tall == 3 and far > 0.75: kind = "e" if side < 0 else "d"
			line.append([m, kind, turned(Hex.dir_yaw(d), at(v)), v])
	while line:          # only where a real piece of wall comes together, never a stone alone
		var run := [line.pop_back()]
		for e: Array in run: for q: Array in line.duplicate(): if q[0].distance_to(e[0]) < 0.95: line.erase(q); run.append(q)
		if run.size() > 2: for e: Array in run: (walls.get_or_add(e[1], []) as Array).append([e[2], PLAIN, null, e[3]])
	for n: String in walls: many(home, "fort_wall_" + n, stone, walls[n])
	if light and light.has_method("lamp"): light.lamp(Vector3(k.x + 0.1, y + 1.25, k.y + 0.15), Color("ff9d3c"), 4.5, 5.0).set_meta("eve", 0.9)          # somebody still keeps a fire there

## ---- the giants' bridge: a pier before each table top, their deck still lies on the rock; between them only a stump in the river.
func bridge(home: Node3D, p: Grow.Piece) -> void:
	var l: Array = p.extra.pier.duplicate(); l.sort_custom(func(u, v): return Hex.centre(u).y < Hex.centre(v).y); var c := middle(l)
	for i in l.size():
		var v: Vector2i = l[i]; var y := Hex.centre(v); var rock: Array = p.land.moor.filter(func(u): return Hex.centre(u).distance_to(y) < 6.0 and own_level(p, u) >= own_level(p, v) + 3)
		var deck := own_level(p, rock[0]) if rock else own_level(p, v) + 7; var to := c - y if l.size() > 1 else y - middle(rock) if rock else Vector2(1, 0); to = to.normalized()
		many(home, "pier_" + ("a" if i == 0 else "b"), b.tile_mat, [[turned(Hex.yaw(to), Vector3(y.x, deck * Hex.LEVEL, y.y)), PLAIN]])
		if i > 0: continue
		var best := Vector2i.ZERO; var least := 99.0          # the third one: only its foot still stands, in the middle of the river
		for n in range(4, 24):
			var q := y + to * n * 0.5; var u := Hex.at(q.x, q.y); var wet := range(6).filter(func(d): return own_level(p, Hex.next(u, d)) < 0).size()
			if own_level(p, u) >= 0 or b.on_road(u) or wet < 4: continue
			var off := absf(n * 0.5 - 6.0) - wet; if off < least: least = off; best = u
		if least < 90.0: var e := Hex.centre(best); many(home, "pier_c", b.tile_mat, [[turned(Hex.yaw(to), Vector3(e.x, deck * Hex.LEVEL, e.y)), PLAIN, best]])
func rubble(home: Node3D, n: String, cells: Array) -> void:
	var kinds := {"a": [], "b": []}; var vc: Material = b.tile_mat
	for v: Vector2i in cells: kinds["ab"[int(rolled(v, 9) * 1.999)]].append([turned(int(rolled(v, 8) * 6) * PI / 3.0 + 0.2, at(v)), PLAIN])
	for k: String in kinds: many(home, "%s_%s" % [n, k], vc, kinds[k])

## ---- wheat: calm gold, its rows run on from one hexagon to the next.
func wheat(home: Node3D, p: Grow.Piece) -> void:
	var kinds := {"a": [], "b": []}
	for v: Vector2i in fields(b.w, p): kinds["ab"[int(rolled(v, 7) * 1.999)]].append([turned(0.0, at(v)), PLAIN, v])          # on a road it lies hidden, see built()
	for k: String in kinds: many(home, "wheat_" + k, warm_mat("wheat"), kinds[k], false)

## ---- where the lane wades through high water it runs over broad old slabs.
func ford(home: Node3D, p: Grow.Piece) -> void:
	var kinds := {"a": [], "b": [], "c": []}
	for v: Vector2i in p.extra.brook:
		var way: Array = b.ways.get(v, [])
		for e: int in way: var u := Hex.next(v, e); if not u in p.extra.brook and b.level(u) == b.level(v) and b.level(u) >= 0: kinds.c.append([turned(Hex.dir_yaw((e + 3) % 6), at(u)), PLAIN])          # and on over the bank
		if way.is_empty(): continue
		var d: Vector2 = Hex.DIRS[way[0]] - (Hex.DIRS[way[1]] if way.size() > 1 else -Hex.DIRS[way[0]]); kinds["ab"[int(rolled(v, 7) * 1.999)]].append([turned(Hex.yaw(d if d.length() > 0.2 else Hex.DIRS[way[0]]), at(v)), PLAIN])
	for k: String in kinds: many(home, "slab_" + k, b.tile_mat, kinds[k])

## ---- small things, one for each land that has no face of its own
func lilies(home: Node3D, p: Grow.Piece) -> void:          ## Crescent Lake: still water, unlike the river
	var c := middle(p.land.forest) if p.land.forest else middle(p.land.h.keys()); var kinds := {"a": [], "b": []}
	for v: Vector2i in p.land.h:
		if p.land.h[v] >= 0 or Hex.centre(v).distance_to(c) > 6.2 or rolled(v, 5) > 0.42 or b.on_road(v): continue
		var y := Hex.centre(v); kinds["ab"[int(rolled(v, 7) * 1.999)]].append([turned(rolled(v, 6) * TAU, Vector3(y.x, Hex.WATER + 0.015, y.y)), PLAIN, v]); afloat[v] = true
	for k: String in kinds: many(home, "lily_" + k, b.plant_mat, kinds[k], false)
func elders(home: Node3D, p: Grow.Piece) -> void:          ## The Old Wood: a few trees far older than the rest
	var l: Array = p.land.forest.duplicate(); l.sort_custom(func(u, v): return own_level(p, u) * 1.0 + rolled(u, 3) > own_level(p, v) * 1.0 + rolled(v, 3)); var got := []
	for v in l: if got.size() < 3 and got.all(func(u): return Hex.dist(u[2], v) > 2) and range(1, 5).all(func(k): return not b.on_road(v + Vector2i(0, -k))): got.append([turned(rolled(v, 4) * TAU, at(v), 0.72 + 0.2 * rolled(v, 5)), PLAIN, v])          # never where they hide the road behind them
	many(home, "elder", b.plant_mat, got)
func vines(home: Node3D, p: Grow.Piece) -> void:          ## The Balcony and the Hanging Valley: green hangs over the brink
	var kinds := {"a": [], "b": []}; var high: Array = p.land.moor if p.card == "The Balcony" else p.land.lawn
	for v: Vector2i in high:
		for d in 6:
			var u := Hex.next(v, d)
			if own_level(p, v) - own_level(p, u) < 3 or not b.known(u) or rolled(v, 30 + d) > 0.55 or u in p.land.tarn or v in p.land.tarn: continue
			kinds["ab"[int(rolled(v, 40 + d) * 1.999)]].append([turned(Hex.dir_yaw(d), at(v)), PLAIN, v])
	for k: String in kinds: many(home, "vine_" + k, b.plant_mat, kinds[k], false)
func circle(home: Node3D, p: Grow.Piece) -> void:          ## Wide Basin: a ring of standing stones on the green rise. They stand where three hexagons meet and take no room
	var best := Vector2i.ZERO; var most := -1.0; var c := middle(p.land.h.keys())
	for v: Vector2i in p.land.h:
		if p.land.h[v] < 0 or p.land.h[v] > 4: continue
		var n := 0.0; for q: Array in Hex.near(v.x & 1, 2): var u: Vector2i = v + q[1]; n += float(p.land.h.get(u, -9) == p.land.h[v] and not b.on_road(u) and b.w.feat.get(u, "") == "")
		n -= 0.12 * Hex.centre(v).distance_to(c) - float(p.land.h[v] % 3 == 1); if n > most: most = n; best = v
	var kinds := {"a": [], "b": []}
	for i in 12:
		var a := i * TAU / 12.0 + PI / 12.0 + 0.0; a = roundi(i / 2) * PI / 3.0 + (0.333 if i % 2 else -0.333) + PI / 6.0; var m := Hex.centre(best) + Vector2.from_angle(a) * 2.6458; var v := Hex.at(m.x, m.y)
		if own_level(p, v) != own_level(p, best) or i == 5 or b.on_road(v): continue
		kinds["a" if i % 3 else "b"].append([turned(-a + PI / 2.0 + 0.1 * sin(i * 5.0), Vector3(m.x, own_level(p, best) * Hex.LEVEL, m.y), 0.9 + 0.25 * rolled(v, i)), PLAIN, v])
	for k: String in kinds: many(home, "menhir_" + k, warm_mat("stone"), kinds[k])
func waypost(home: Node3D, p: Grow.Piece) -> void:          ## every fork: a post where the road parts
	for v: Vector2i in p.land.h:
		var way: Array = b.ways.get(v, [])
		if way.size() < 3: continue
		for d: int in [3, 4, 2, 5, 1, 0]:
			var u := Hex.next(v, d)
			if d in way or b.on_road(u) or own_level(p, u) != own_level(p, v) or not firm(p, u): continue
			var c: Vector2 = Hex.centre(v) + Hex.DIRS[d] * 1.05; many(home, "waypost", Models.mat("vc"), [[turned(0.0, Vector3(c.x, own_level(p, v) * Hex.LEVEL, c.y)), PLAIN, u]]); return
func pass_stones(home: Node3D, p: Grow.Piece) -> void:          ## Lake beyond the Pass: two standing stones left and right of the road, where it begins to go down
	var road := p.land.h.keys().filter(func(v): return b.ways.get(v, []).size() == 2 and own_level(p, v) >= 2 and range(6).any(func(d): return own_level(p, Hex.next(v, d)) < own_level(p, v) and d in b.ways[v]))
	road.sort_custom(func(u, v): return own_level(p, u) > own_level(p, v)); var best := []
	for v: Vector2i in road:          # the first place where both find firm dry ground
		var way: Array = b.ways[v]; var list := []
		for d in 6:
			var u := Hex.next(v, d)
			if d in way or b.on_road(u) or not firm(p, u) or not own_level(p, u) - own_level(p, v) in [0, 1] or list.size() > 1 or list.any(func(x): return absi(posmod(Hex.dir_to(v, x[2]) - d + 3, 6) - 3) < 2): continue
			list.append([turned(Hex.dir_yaw(d) + PI / 2.0, at(u), 1.35), PLAIN, u])
		if list.size() > best.size(): best = list
		if best.size() == 2: break
	many(home, "menhir_a", warm_mat("stone"), best)
func wards(home: Node3D, p: Grow.Piece) -> void:          ## The Narrows: an old boundary. Two carved stones watch the gap, one on each side of the road
	var c := middle(p.land.h.keys()); var road := p.land.h.keys().filter(func(v): return b.ways.get(v, []).size() == 2 and own_level(p, v) >= 0); road.sort_custom(func(u, v): return Hex.centre(u).distance_to(c) < Hex.centre(v).distance_to(c)); var best := []
	for v: Vector2i in road.slice(0, 9):
		var way: Array = b.ways[v]; var list := []
		for d: int in [1, 5, 2, 4, 0, 3]:
			var u := Hex.next(v, d)
			if d in way or list.size() > 1 or b.on_road(u) or not firm(p, u) or absi(own_level(p, u) - own_level(p, v)) > 1 or list.any(func(x): return absi(posmod(Hex.dir_to(v, x[2]) - d + 3, 6) - 3) < 2): continue
			var y: Vector2 = Hex.centre(u) + Hex.DIRS[d] * 0.12; list.append([turned(0.22 * signf(Hex.DIRS[d].x), Vector3(y.x, own_level(p, u) * Hex.LEVEL, y.y)), PLAIN, u])
		if list.size() > best.size(): best = list
		if best.size() == 2: break
	many(home, "ward", warm_mat("stone"), best)
func pines(home: Node3D, p: Grow.Piece) -> void:          ## Twin Tables, Ford of the Islands: on each rock one old pine, bent by the wind, at the far brink where it takes no room
	var left: Array = p.land.moor.filter(func(v): return own_level(p, v) > 4); var list := []
	while left:
		var rock := [left.pop_back()]; for v in rock: for d in 6: var u := Hex.next(v, d); if u in left and own_level(p, u) == own_level(p, v): left.erase(u); rock.append(u)
		if rock.size() < 6: continue
		var c := middle(rock); var rim := rock.filter(func(v): return b.w.feat.get(v, "") == "" and own_level(p, Hex.next(v, 0)) < own_level(p, v) - 2); if rim.is_empty(): continue
		rim.sort_custom(func(u, v): return Hex.centre(u).x < Hex.centre(v).x); var v: Vector2i = rim[0 if c.x < middle(p.land.h.keys()).x else -1]; var y := Hex.centre(v) + (Hex.centre(v) - c).normalized() * 0.25
		list.append([turned(0.5 * (rolled(v) - 0.5) + (PI if Hex.centre(v).x > c.x else 0.0), Vector3(y.x, own_level(p, v) * Hex.LEVEL, y.y), 0.95 + 0.2 * rolled(v, 3)), PLAIN, v])
	many(home, "pine", b.plant_mat, list)
## May something loose stand here: own land, dry, nothing else on it, no falling water over it?
func firm(p: Grow.Piece, v: Vector2i) -> bool:
	return own_level(p, v) >= 0 and p.land.h.has(v) and b.w.feat.get(v, "") == "" and not b.w.occ.has(v) and not v in p.land.tarn and not v in p.extra.get("brook", []) and not range(6).any(func(d): return Hex.next(v, d) in p.land.tarn and own_level(p, Hex.next(v, d)) > own_level(p, v)) and not p.land.falls.any(func(f): return Hex.centre(f.foot).distance_to(Hex.centre(v)) < f.wide * 0.5 + 0.95)
