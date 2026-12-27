class_name Swim
extends Node3D
## The way of those who come by water (Data.FOES, swims). They swim, float or walk along the bed from the water beside their gate to the last bank before the castle, and from there they go on by the road that lies there. Nothing here moves water or road: it only looks at both.
## Their path is one list of hexagons like every other: first water, then road. So towers, progress, leaks and the gate need not know; Foe.shore says at which step of it he is on land.
const SWIM := 97             ## "climb" of whoever comes by water: with it Game.way and Run.way ask here
const NEAR := 7              ## so far from their gate the water may lie by which they come in
const LEAST := 7             ## fewer hexagons of water are no way at all
const LEFT := 10             ## so many hexagons of road they still walk at least, or nobody at the castle could answer
const UP := 0                ## levels they go up between two hexagons: down every waterfall, up none

## What the water does at this hexagon: 0 = none, 1 = shallow (a ford, a bank, a brook), 2 = deep. Under a bridge the water counts, not the stone.
static func deep(w: World, v: Vector2i) -> int:
	if w.land.under.has(v): return 0 if w.land.under[v] >= 0 else 2 if w.land.under[v] < -1 else 1
	var f: String = w.feat.get(v, ""); if f == "tarn": return 2
	if not w.h.has(v) or f in World.WALLS: return 0
	return 2 if w.h[v] < -1 else 1 if w.h[v] < 0 or w.brook.has(v) and w.h[v] <= w.land.h[v] else 0
## The level its surface lies at: -1 in the valley, higher in high valleys.
static func surface(w: World, v: Vector2i) -> int: return -1 if w.land.under.has(v) else maxi(w.h[v], -1)
## Their way from this gate: {"path", "shore": the first step on land}, or {} if there is no water that leads anywhere. left = so many hexagons of road they still walk at least.
static func find(w: World, road: Array[Vector2i], left: int) -> Dictionary:
	var key := ["swim", road[0], road.size(), left]; if w._ways.has(key): return w._ways[key]
	var o := _find(w, road, left); w._ways[key] = o; return o
static func _find(w: World, road: Array[Vector2i], left: int) -> Dictionary:
	var gate := road[0]; var from := Vector2i(-999, -999); var best := INF
	for q: Array in Hex.near(gate.x & 1, NEAR):          # in at the edge of the land if there is one near, else where the water is nearest
		var v: Vector2i = gate + q[1]; if deep(w, v) == 0: continue
		var c: float = q[0] + (0.0 if range(6).any(func(d): return not w.h.has(Hex.next(v, d))) else 3.0) + (0.0 if deep(w, v) == 2 else 1.5); if c < best: best = c; from = v
	if best == INF: return {}
	# every hexagon of water that hangs together with it, by the shortest way in the deep
	var cost := {from: 0}; var came := {}; var trays := [[from]]
	var b := 0
	while b < trays.size():
		for v: Vector2i in trays[b]:
			if cost[v] != b: continue
			for d in 6:
				var u := Hex.next(v, d); var k := deep(w, u); if k == 0 or surface(w, u) - surface(w, v) > UP: continue
				var c: int = b + (2 if k == 2 else 3); if c >= cost.get(u, 1 << 30): continue
				cost[u] = c; came[u] = v; while trays.size() <= c: trays.append([])
				trays[c].append(u)
		b += 1
	# the last place of their road, seen from the gate, that touches it
	for i in range(road.size() - 1 - left, 0, -1):
		var v := road[i]; var at := Vector2i(-999, -999); if w.land.under.has(v) and w.level_on(road, i) >= 0: continue          # up on the bridge
		if cost.has(v): at = v
		else:
			for d in 6: var u := Hex.next(v, d); if cost.has(u) and absi(surface(w, u) - w.h[v]) <= 1 and (at.x == -999 or cost[u] < cost[at]): at = u
		if at.x == -999: continue
		var p: Array[Vector2i] = [at]; while came.has(p[-1]): p.append(came[p[-1]])
		p.reverse(); if p.size() < LEAST: return {}
		var shore := p.size(); var j := i + int(at == v); while j < road.size() and deep(w, road[j]) > 0 and w.level_on(road, j) < 0 and cost.has(road[j]) and road.size() - 1 - j >= left: p.append(road[j]); shore += 1; j += 1
		p.append_array(road.slice(j)); return {"path": p, "shore": shore}
	return {}

# ------------------------------------------------------------------ who comes, and when
## The kinds, in the order in which a run brings them: [from which night, who comes]. Of these nights the seed of the run picks one of two; from "often" on any night may bring any of them.
const NIGHTS := [[4, "newtling"], [7, "orc_raft"], [9, "river_troll"]]
const OFTEN := 11
const SHARE := 0.2           ## so much of the night's health comes by water instead of by road,
const MOST := {"newtling": [5, 24], "orc_raft": [1, 5], "river_troll": [1, 6]}          ## in so many heads
const FORDS := 3             ## a river troll needs so many shallow places on his way, or nobody could strike him before he lands
## Whom the seed sends by water that night, "" for nobody (never beside a king).
static func due(run: Run, n: int) -> String:
	if run.king_of(n): return ""
	var kind := ""; for i in NIGHTS.size(): if n == NIGHTS[i][0] + absi(hash([run.seed_, 97, i])) % 2: kind = NIGHTS[i][1]
	if n >= OFTEN and absi(hash([run.seed_, 98, n])) % 2 == 0: kind = NIGHTS[absi(hash([run.seed_, 99, n])) % NIGHTS.size()][1]
	return kind
## Tonight's kind and its gate: [kind, gate], or [] for a night without. Which of several gates changes from night to night.
static func tonight(run: Run, n: int, gates: Array) -> Array:
	var kind := due(run, n)
	if kind == "": return []
	var turn := absi(hash([run.seed_, 96, n])) % gates.size()
	for j in gates.size():
		var i: int = gates[(j + turn) % gates.size()]
		if i >= run.g.w.land.spawn.size(): continue          # a gate that only a card promises: nobody knows its water yet
		var q := find(run.g.w, run.way(i), LEFT); if q.is_empty(): continue
		if kind == "river_troll" and range(q.shore).filter(func(k): return deep(run.g.w, q.path[k]) == 1).size() < FORDS: continue
		return [kind, i]
	return []
## One of these gates from which a king can come by water all the way (Kings, swims), -1 if there is none.
static func river(run: Run, gates: Array) -> int:
	for i: int in gates:
		if i >= run.g.w.land.spawn.size(): continue
		var q := find(run.g.w, run.way(i), LEFT); if not q.is_empty() and range(q.shore).filter(func(k): return deep(run.g.w, q.path[k]) == 1).size() >= FORDS: return i
	return -1
## A night for them has room for five more kinds at most (six faces): of more the ones with the smallest share stay away.
static func room(share: Dictionary, most: int) -> Dictionary:
	var o := share.duplicate(); var l := o.keys(); l.sort_custom(func(a, b): return o[a] < o[b] if o[a] != o[b] else a < b)
	for k: String in l: if o.size() > most: o.erase(k)
	return o
## The way itself: by water as far as it goes, then the road. From a gate without water: the road. They always land at the same place; choice = which way they take at the forks that still lie before them there (Run.sides).
static func way(g: Node3D, gate: int, choice: Variant = 0) -> Array[Vector2i]:
	var road: Array[Vector2i] = g.way(gate); var q := find(g.w, road, LEFT); if q.is_empty(): return g.way(gate, 1, false, choice)
	if choice is int and choice == 0 or not g.run: return q.path
	var ahead: int = forks(g, gate).size(); var all: int = g.run.forks("orc", gate).size(); var o := []; for i in all - ahead: o.append(0)
	o.append_array(choice if choice is Array else range(ahead).map(func(_i): return choice)); var other: Array[Vector2i] = g.way(gate, 1, false, Run.short(o)); var at := other.find(q.path[q.shore]); if at < 0: return q.path
	var p: Array[Vector2i] = q.path.slice(0, q.shore); p.append_array(other.slice(at)); return p
## The forks that lie before them when they have landed (as Run.forks).
static func forks(g: Node3D, gate: int) -> Array:
	var l: Array = g.run.forks("orc", gate); var road: Array[Vector2i] = g.way(gate); var q := find(g.w, road, LEFT); if q.is_empty(): return l
	var at := road.find(q.path[q.shore]); return l.filter(func(two): return at >= 0 and road.find(two[0][0]) >= at)
static func shore(g: Node3D, gate: int) -> int: return find(g.w, g.way(gate), LEFT).get("shore", 0)
const STAND := 3.0           ## so many seconds a river troll stands up at a ford or beside a bridge, where whoever has towers there gets at him
const STANDS := 3            ## and so many times at most: the last ones before he lands
## At which steps of the way he does so: shallow hexagons where a road crosses the water or runs beside it, the middle one of each such stretch. If there is none, the last shallow stretch before his landing.
static func stands(g: Node3D, gate: int) -> Array:
	var q := find(g.w, g.way(gate), LEFT); if q.is_empty(): return []
	if q.has("stands"): return q.stands
	var on := {}; for i in g.w.land.spawn.size(): for b in 2: for v: Vector2i in g.way(i, 1, false, b): on[v] = true
	var near := func(v: Vector2i) -> bool: return on.has(v) or range(6).any(func(d): return on.has(Hex.next(v, d)))
	var l := []; var run_ := []; var last := []
	for i in range(1, q.shore + 1):
		var low: bool = i < q.shore and deep(g.w, q.path[i]) == 1
		if low and near.call(q.path[i]): run_.append(i)
		elif run_: l.append(run_); run_ = []
		if low: last.append(i)
	l = l.map(func(r): return r[r.size() / 2]); if l.is_empty() and last: l = [last[-1]]
	var o := []; l.reverse(); for i: int in l: if o.size() < STANDS and (o.is_empty() or o[-1] - i >= 4): o.append(i)
	o.reverse(); q.stands = o; return o
## How fast they go on their own at step i of it: the water carries them, on land some are slow.
static func pace(g: Node3D, kind: String, gate: int, i: int, v: Vector2i) -> float: return 1.0 if i < shore(g, gate) else g.run.pace_on(v, false) * Data.FOES[kind].get("ashore", 1.0)

# ------------------------------------------------------------------ who can strike them
## The one rule: what is shot or thrown reaches the water, blows and whatever happens on the road do not; what bursts does half. Towers that are good in the water ("water" in can) strike there whatever their kind, half as hard again, and find even the one who dives.
const DRY := ["barrel_ramp", "caltrop_barrow", "falling_wall", "great_portcullis", "toll_house", "black_ferry", "hound_kennels"]          ## these work on the road, though their kind does not say so
const GOOD := 1.5
const BURST := 0.5
static func reaches_from(id: String) -> bool: return Traits.answers(id, "water") or not (Data.TOWERS[id].kind in Tower.CLOSE or Data.TOWERS[id].kind == "vent" or id in DRY)
static func reaches(t: Tower, f: Foe) -> bool: return t.knows.has("water") or not f.under and not (t.d.kind in Tower.CLOSE or t.d.kind == "vent" or t.id in DRY)
static func eased(t: Tower, n: float) -> float: return n if t == null else n * GOOD if t.knows.has("water") else n * BURST if t.d.has("splash") else n

# ------------------------------------------------------------------ on their way
const CREW := 7              ## orcs on a raft
## He comes in by the water beside his gate.
static func enters(g: Node3D, f: Foe) -> void:
	f.shore = shore(g, f.from); f.wet = f.i < f.shore; if not f.wet: return
	f.plain = false; dives(g, f, true); if f.model and not g.quiet: wake(f)
## Another hexagon: is he on land now, is the water deep enough to dive?
static func moves(g: Node3D, f: Foe) -> void:
	if f.i >= f.shore: lands(g, f); return
	dives(g, f); var drop := surface(g.w, f.path[f.i - 1]) - surface(g.w, f.cell); if drop > 0 and f.trail: f.plunge = f.at.y + f.sink; f.fell = 0.0; f.drop = drop
	if f.d.get("dives", false) and f.i in stands(g, f.from): halts(g, f)
## He stands up, shakes the water off and beats it with his post.
static func halts(g: Node3D, f: Foe) -> void:
	f.frozen = maxf(f.frozen, 0.0) + STAND; f.reels = true; f.now = ""; f.play("shake"); if g.quiet: return
	splash(g, f.position, 1.6, true); var w := f.create_tween(); w.tween_interval(1.95); w.tween_callback(func(): if not f.dead: splash(g, f.position - Vector3(sin(f.face), 0, cos(f.face)) * 1.3, 1.4, true))
static func dives(g: Node3D, f: Foe, at_once := false) -> void:
	if not f.d.get("dives", false): return
	var down: bool = f.wet and deep(g.w, f.cell) == 2; if down == f.under and not at_once: return
	f.under = down; f.hidden = down; if not down: g.entered.append(f.cell)          # towers that sleep look again
	if g.quiet or at_once: return
	splash(g, f.position, 1.3 if not down else 0.9, not down)
## How many of each kind came ashore and how many died in the water, for tools/bot.sh (WET).
static var told := {}
static func count(kind: String, what: int) -> void: var c: Array = told.get_or_add(kind, [0, 0]); c[what] += 1
## Out of the water for good. A raft runs aground and is left there: its orcs go on by road.
static func lands(g: Node3D, f: Foe) -> void:
	if not f.wet: return
	count(f.kind, 0); if f.hp <= f.full * 0.5: count(f.kind + " at half health or less", 0)
	dives(g, f); f.wet = false; f.under = false; f.hidden = false; f.plain = not f.air and not f.sneaks; g.entered.append(f.cell); if not g.quiet: splash(g, f.position, 0.6 + f.size * 0.4, f.size > 1.3)
	if f.d.has("crew"): crew(g, f)
static func crew(g: Node3D, f: Foe) -> void:
	f.dead = true; g.foes.erase(f); g.total += CREW - 1; g.landed += CREW
	var many: int = g.run.forks(f.kind, f.from).size() if g.run else 0; var luck := RandomNumberGenerator.new(); luck.seed = hash([g.run.seed_ if g.run else 0, g.day, g.landed])          # each of them has his own mind, by the seed
	for k in CREW:
		var road: Array[Vector2i] = f.path; var pace_: PackedFloat32Array = f.haste
		if many: var c: Variant = g.run.pick(f.kind, f.from, luck.randi() % (1 << many)); road = g.way(f.from, SWIM, false, c); pace_ = g.run.haste.get(g.run.his(f.kind, f.from, c, f.tag), f.haste)
		var o := Foe.new(); g.add_child(o); o.setup(f.d.crew, road, g.tough()); o.from = f.from; if g.run: g.run.arm(o, [0.0, f.d.crew, f.from, 1.0, "", ""])
		o.haste = pace_; o.i = f.i; o.shore = f.shore; o.s = 0.05 + 0.12 * (k / 2); o.cell = f.cell; o.lane = (0.24 if k % 2 else -0.24) if k < CREW - 1 else 0.0; o.frozen = 0.5 + 0.35 * (CREW / 2 - k / 2); o.reels = true; o.place(g); g.foes.append(o)
		if not g.quiet: o.model.position.y = 0.35; o.create_tween().tween_property(o.model, "position:y", 0.0, 0.3).set_ease(Tween.EASE_IN)
	if g.quiet: f.queue_free(); return
	g.fx.dust(f.position, 9, 0.3); g.sfx.play("stick", -6, 0.6)
	if f.trail: f.trail.visible = false
	f.create_tween().tween_property(f, "position", g.w.along(f.path, f.shore - 1, 0.35)[0], 0.5).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)          # it slides back: only its bow lies on the bank
	var w := f.create_tween(); w.tween_interval(2.2); w.tween_property(f.model, "position:y", -0.9, 1.6).set_ease(Tween.EASE_IN); w.tween_callback(f.queue_free)

# ------------------------------------------------------------------ what one sees of it
static func splash(g: Node3D, at: Vector3, r: float, big := false) -> void: g.fx.crash(Vector3(at.x, Hex.WATER + 0.08 if at.y < 0.3 else at.y, at.z), r, big, true); g.sfx.play("spit", -12 if big else -17, 0.55 if big else 0.8)
## Rings and a wedge of foam that go along on the water with him.
static var _wake := []
static func wake(f: Foe) -> void:
	if _wake.is_empty(): var m := ShaderMaterial.new(); m.shader = load("res://shaders/wake.gdshader"); m.render_priority = 1; var q := PlaneMesh.new(); q.size = Vector2.ONE; _wake = [m, q]
	var n := MeshInstance3D.new(); n.mesh = _wake[1]; n.material_override = _wake[0]; n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; f.trail = n; f.add_child(n)
	if f.d.get("dives", false): Fx.tell(n, {"collar": 1.0})
	n.scale = Vector3(f.size * 1.5 + 0.6, 1, f.size * 2.4 + 0.9); f.sink = -depth(f)
## How far under the surface his feet are: the raft swims on it, who walks in a ford wades, the diver is gone.
static func depth(f: Foe) -> float: return f.d.get("draft", 0.0) * f.size if not f.under else f.size * 1.35
static func carried(f: Foe) -> Vector3: var o := -Vector3(sin(f.face), 0.0, cos(f.face)) * f.out; f.model.position.x = o.x; f.model.position.z = o.z; return o
static func look(f: Foe, dt: float) -> void:
	if not f.trail: return
	if f.drop > 0:          # over the edge: he falls free, head first, and the water closes over him for a moment
		f.fell += 15.0 * dt; f.plunge -= f.fell * dt; f.trail.visible = false; f.model.visible = true; f.model.position.y = maxf(f.plunge, f.low) - f.position.y; f.model.rotation.x = move_toward(f.model.rotation.x, -0.75, dt * 5.0); f.out = move_toward(f.out, 0.75, dt * 2.2); carried(f)
		if f.plunge > f.low: return
		var g: Node3D = f.get_parent(); splash(g, f.position + carried(f), 0.9 + 0.5 * f.size + 0.12 * f.drop, true); if f.size > 1.3: g.fx.shake = maxf(g.fx.shake, 0.05)
		f.drop = 0; f.sink = -depth(f) - 0.45 * f.size
	if f.out > 0.0: f.out = move_toward(f.out, 0.0, dt * 0.4); carried(f)
	if f.model.rotation.x != 0.0: f.model.rotation.x = move_toward(f.model.rotation.x, 0.0, dt * 1.6)
	var want := -depth(f) if f.wet else 0.0; f.sink = move_toward(f.sink, want, dt * 1.6); f.model.position.y = f.sink; f.model.visible = f.sink > -f.size * 1.2 or not f.under
	f.trail.visible = f.wet; f.trail.position = Vector3(sin(f.face), 0.0, cos(f.face)) * f.trail.scale.z * 0.30 + Vector3(0, 0.05, 0); f.trail.rotation.y = f.face; Fx.tell(f.trail, {"under": move_toward(f.trail.get_instance_shader_parameter("under") if f.trail.get_instance_shader_parameter("under") != null else 0.0, float(f.under), dt * 1.5)})
	if not f.wet and f.sink >= 0.0: f.trail.queue_free(); f.trail = null
## He falls in the water: it closes over him.
static func sinks(g: Node3D, f: Foe) -> void:
	splash(g, f.position, 0.7 + f.size * 0.5, f.size > 1.3); f.model.visible = true; if f.trail: f.trail.visible = false
	var raft: bool = f.d.has("crew"); var w := f.create_tween(); w.tween_interval(0.9 if raft else 0.45); w.tween_property(f.model, "position:y", f.model.position.y - f.size * (1.1 if raft else 1.6), 1.7 if raft else 0.9).set_ease(Tween.EASE_IN); w.tween_callback(f.queue_free)
	if raft and f.ap: f.ap.speed_scale = 0.6          # something so large goes down slowly
	if raft: g.sfx.play("crumble", -8, 1.3); g.fx.chips(f.position + Vector3(0, 0.5, 0), Color("8a5a2c"), 14)

# ------------------------------------------------------------------ their way by day
const HUE := Color("58d6ff")
const GAP := 1.5
var g: Node3D
var lines := []              ## [path, its first step on land], one for each gate they come from tonight
var drift := 0.0
var marks := MultiMeshInstance3D.new()
## The ways of those who swim that night.
static func rivers(g_: Node3D, n: int) -> Array:
	var out := []; var had := []
	for q in g_.groups(n): if Data.FOES[q[1]].climb == SWIM and not q[4] in had: had.append(q[4]); var s := shore(g_, q[4]); if s > 0: out.append([way(g_, q[4], g_.sides(q[1], q[4])[0]), s])
	return out
func setup(game: Node3D) -> void:
	g = game; name = "Swim"; var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_colors = true; mm.mesh = wave(); marks.multimesh = mm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/mark.gdshader"); m.render_priority = 3; marks.material_override = m; marks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; add_child(marks); set_process(false)
## An arrowhead of light with a dark rim: it says at a glance which way they swim.
static func wave() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); var ink := Color(0.01, 0.06, 0.20, 0.85)
	for q in [[1.0, 0.0, ink, 0.0], [0.74, 0.02, Color.WHITE, 0.01]]:
		var k: float = q[0]; var z: float = q[1]; var p := [Vector3(0, q[3], -1.0 * k + z), Vector3(1.0 * k, q[3], 0.35 * k + z), Vector3(0.62 * k, q[3], 0.95 * k + z), Vector3(0, q[3], 0.12 * k + z), Vector3(-0.62 * k, q[3], 0.95 * k + z), Vector3(-1.0 * k, q[3], 0.35 * k + z)]
		for t in [[0, 1, 2], [0, 2, 3], [0, 3, 4], [0, 4, 5]]: for i: int in t: st.set_color(q[2]); st.add_vertex(p[i])
	return st.commit()
var land: World              ## the land they were drawn for
func show_ways(l: Array) -> void: lines = l; land = g.w; set_process(l.size() > 0); if l.is_empty(): marks.multimesh.instance_count = 0
func _process(dt: float) -> void:
	if g.state != g.BUILD or g.w != land: show_ways([]); return          # another land has none of these hexagons
	marks.visible = Ways.arrows; if not Ways.arrows: return
	var l := []; drift = fmod(drift + dt / maxf(Engine.time_scale, 0.01) * 0.8, GAP); var big := 0.36 * clampf(g.zoom / 27.0, 0.9, 1.9)
	for q: Array in lines:
		if not g.marks.only.is_empty() and not q[0] in g.marks.only: continue
		var far: float = q[1] * 1.732; var x := drift
		while x < far: var i := int(x / 1.732); var a: Array = g.w.along(q[0], i, fposmod(x / 1.732, 1.0)); l.append([a[0] + Vector3(0, 0.16, 0), Hex.yaw(a[1]), clampf(minf(x, far - x) * 1.2, 0.0, 1.0)]); x += GAP
	var mm := marks.multimesh; if mm.instance_count != l.size(): mm.instance_count = l.size()
	for i in l.size(): mm.set_instance_transform(i, Transform3D(Basis(Vector3.UP, l[i][1]).scaled(Vector3(big, 1, big)), l[i][0])); mm.set_instance_color(i, Color(HUE, l[i][2]))
