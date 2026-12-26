class_name Torches
extends Node3D
## Torches, fire bowls and lamps on all that is built: towers, workplaces, the castle (models: art/torches.py, places: Sconces, measured on the models by art/sconces.py). Each house has its own: iron torches and
## fire bowls, the Admiral's ship lanterns, the Druid's glowing bells, the Toll Keeper's black cages with a violet flame. When the horn has sounded they are lit one after another from the castle outward,
## each flickers in its own time, at dawn they go out; by day they hang there unlit. Only looks.
## What they cost: one batch of models for each house that stands there, one for all flames; the pool on the ground is one spot of Glow for each building, two for the largest; the walls round a flame are lit by built.gdshader (fire_a and so on), no real lamp.
const KIND := {"marshal": "fire", "thane": "fire", "work": "fire", "admiral": "ship", "druid": "bloom", "tollkeeper": "black"}
const FLAME := {"fireW": Vector3(0, 0.24, 0.21), "fireG": Vector3(0, 0.34, 0), "shipW": Vector3(0, -0.08, 0.19), "shipG": Vector3(0, 0.37, 0.12), "bloomW": Vector3(0, -0.03, 0.22), "bloomG": Vector3(0, 0.33, 0.12), "blackW": Vector3(0, 0.13, 0.18), "blackG": Vector3(0, 0.52, 0)}          ## where it burns, seen from the place
const HUES := [Color("ffa62e"), Color("ff962a"), Color("ffb84a"), Color("ffc84a"), Color("9a62ff"), Color("4dff9a")]          ## Marshal and workplaces, Thane, Admiral, Druid, Toll Keeper, and
const LIGHT := [[Color("ffa03c"), 1.0], [Color("ff8c34"), 1.0], [Color("ffb050"), 0.95], [Color("ffb848"), 0.9], [Color("c8a0ff"), 0.42], [Color("90f0b0"), 0.45]]          ## and what falls on walls and ground, how much of it: a violet or a green flame only tints, or one would no longer see whose tower it is
const GREEN := ["grave_lantern", "burial_cart", "locked_mausoleum"]          ## where the dead lie the flame is green
const HUE := {"marshal": 0, "work": 0, "thane": 1, "admiral": 2, "druid": 3, "tollkeeper": 4}
const MANY := [0, 2, 2, 3, 3, 4, 4, 5, 5, 5]          ## how many, by its hexagons; one more at the fourth level
const BRIGHT := [0.0, 0.85, 0.95, 1.08, 1.30]          ## and how large and bright, by its level (from the fourth on the same: in the Fifty Nights they grow to the eighth)
const NEXT := 0.3                ## seconds until it looks again who stands there
var g: Node3D
var got := {}                    ## a building (its instance number) -> [what was looked at, its torches [transform, at a wall, flame, hue, brightness, hour], its spots]
var batch := {}                  ## kind of house -> its models
var fires := MultiMeshInstance3D.new()
var also := []                   ## buildings that are not the game's own, for pictures of a row of them (sheetshow.gd): [node, id, level]
var _size := {}                  ## how large each of them was at the last look
var _wait := 0.0
var _lit := false
func setup(game: Node3D) -> void:
	g = game; name = "Torches"; fires.multimesh = flames(); fires.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; fires.visible = false; add_child(fires)
static func flames() -> MultiMesh:
	var q := QuadMesh.new(); q.size = Vector2(2, 2); var m := ShaderMaterial.new(); m.shader = load("res://shaders/torchfire.gdshader"); m.set_shader_parameter("hues", PackedColorArray(HUES)); q.material = m
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = q; return mm
static var _made := {}
## Both models of a house in one mesh of one surface; which of the two is drawn says each instance. UV2: 0 = at a wall, 1 = on the ground; 0 = wood and stone, 1 = metal, 2 = what glows.
static func both(kind: String) -> Mesh:
	if _made.has(kind): return _made[kind]
	var all := Models.make("landmarks", "torches"); var v := PackedVector3Array(); var n := PackedVector3Array(); var c := PackedColorArray(); var u := PackedVector2Array(); var ix := PackedInt32Array()
	for i in 2:
		var mi := all.find_child(kind + "_" + "WG"[i], true, false) as MeshInstance3D
		for s in mi.mesh.get_surface_count():
			var a := mi.mesh.surface_get_arrays(s); var what := String(mi.mesh.surface_get_material(s).resource_name) if mi.mesh.surface_get_material(s) else "vc"; var glows := mi.mesh.surface_get_material(s) == Models.mat("glow_window"); var metal := mi.mesh.surface_get_material(s) == Models.mat("metal")
			var from := v.size(); v.append_array(a[Mesh.ARRAY_VERTEX]); n.append_array(a[Mesh.ARRAY_NORMAL]); var k: int = a[Mesh.ARRAY_VERTEX].size(); if a[Mesh.ARRAY_COLOR]: c.append_array(a[Mesh.ARRAY_COLOR]) 
			else: for q in k: c.append(Color.WHITE)
			for q in k: u.append(Vector2(i, 2 if glows else 1 if metal or what.contains("metal") else 0))
			for q: int in a[Mesh.ARRAY_INDEX]: ix.append(from + q)
	all.free(); var o := []; o.resize(Mesh.ARRAY_MAX); o[Mesh.ARRAY_VERTEX] = v; o[Mesh.ARRAY_NORMAL] = n; o[Mesh.ARRAY_COLOR] = c; o[Mesh.ARRAY_TEX_UV2] = u; o[Mesh.ARRAY_INDEX] = ix
	var out := ArrayMesh.new(); out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, o); var m := ShaderMaterial.new(); m.shader = load("res://shaders/torch.gdshader"); m.set_shader_parameter("hues", PackedColorArray(HUES)); out.surface_set_material(0, m); _made[kind] = out; return out
static func models(kind: String) -> MultiMeshInstance3D:
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = both(kind); var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; return mi          # too small for a shadow
## The hour one is lit: after the horn, from the castle outward, as the lanterns along the road.
static func hour_of(at: Vector3, home: Vector3) -> float: return 0.445 + 0.12 * clampf(at.distance_to(home) / 70.0, 0.0, 1.0) + 0.006 * sin(at.x * 9.0 + at.z * 5.0)

## Which of its places are taken: [the place, at a wall?]. The ones the player sees (he looks from the south, however it is turned), far apart, and with a fire bowl at the foot of every large one.
static func pick(id: String, yaw: float, size: int, lvl: int) -> Array:
	var own := "%s_%d" % [id, lvl] if Sconces.AT.has("%s_%d" % [id, lvl]) else id; if not Sconces.AT.has(own): return []          # what grows has other walls at every rank
	var at: Dictionary = Sconces.AT[own]; var free := []; var out := []; var many: int = MANY[size] + int(lvl > 3); var turn := Basis(Vector3.UP, yaw)
	for k: String in ["W", "G"]: for i in at[k].size(): var p: Array = at[k][i]; free.append([p, k == "W", 0.05 * i + (0.35 if k == "G" and size == 1 else 0.0) - 0.75 * (turn * Vector3(p[3], 0, p[4])).z])
	while free and out.size() < many:
		var best := []; var low := 1e9; var bowls := out.filter(func(o): return not o[1]).size()
		for f: Array in free:
			var here := Vector3(f[0][0], f[0][1], f[0][2]); var c: float = f[2] + (0.0 if size < 4 else -0.8 if not f[1] and bowls < (out.size() + 2) / 3 else 0.4 if not f[1] else 0.0)
			for o: Array in out: c += maxf(0.0, 1.7 - here.distance_to(Vector3(o[0][0], o[0][1], o[0][2])))
			if c < low: low = c; best = f
		free.erase(best); out.append([best[0], best[1]])
	return out

func _process(dt: float) -> void:
	_wait -= dt; if _wait <= 0.0: _wait = NEXT; tend()
	var on: bool = g.light.hour > 0.44; if on != _lit: _lit = on; fires.visible = on and fires.multimesh.instance_count > 0
## Whoever is new, went, was turned or raised a level: only his torches are laid anew.
func tend() -> void:
	var now := {}; var lead := Commanders.now          # instance number -> [what he is, his node]
	for t: Tower in g.towers.values(): if t.visible and rests(t): now[t.get_instance_id()] = [[t.id, t.lvl, t.side, t.position, t.picks.size(), lead], t]
	for x: Dictionary in g.works.values(): if x.node.visible and rests(x.node): now[x.node.get_instance_id()] = [[x.id, 1, 0, x.node.position, 0, lead], x.node]
	if is_instance_valid(g.castle) and g.castle.visible: now[g.castle.get_instance_id()] = [["castle_" + g.commander, clampi(g.rank, 1, 4), 0, g.castle.position, 0, lead], g.castle]
	for q: Array in also: if is_instance_valid(q[0]): now[q[0].get_instance_id()] = [[q[1], q[2], 0, q[0].global_position, 0, lead], q[0]]
	var changed := false
	for i: int in got.keys(): if not now.has(i) or now[i][0] != got[i][0]: snuff(i); changed = true
	for i: int in now: if not got.has(i): got[i] = hang(now[i][1], now[i][0]); changed = true
	if changed: draw()
## It has grown to its full size, however large that is: as large as at the last look. Whoever has his torches keeps them while a blow shakes him.
func rests(n: Node3D) -> bool: var i := n.get_instance_id(); var was: Variant = _size.get(i); _size[i] = n.scale; return got.has(i) or was != null and n.scale.y > 0.8 and n.scale.is_equal_approx(was)
## Where a place lies on the building as it is drawn: all of it is larger than it was made, only the paving of a tower keeps its size.
static func stand(id: String, p: Array, wall: bool) -> Vector3: var at := Vector3(p[0], p[1], p[2]); return at * Tower.drawn(id) if wall or p.size() > 5 or not Data.TOWERS.has(id) else at          # (a sixth number: it stands on the tower itself)
func snuff(i: int) -> void:
	for s: Glow.Spot in got[i][2]: s.end()
	got.erase(i); _size.erase(i)
func hang(n: Node3D, key: Array) -> Array:
	var id: String = key[0]; var tower := n as Tower; var model: Node3D = tower.model if tower else n; var size: int = tower.foot.size() if tower else 7 if id.begins_with("castle_") else 1; var lvl: int = mini(key[1], 4); var own := House.of(id); var who: String = own if own else Commanders.now
	var kind: String = KIND.get(who, "fire"); var hue: int = 5 if id in GREEN else HUE.get(who, 0); var base := Transform3D(Basis(Vector3.UP, model.global_rotation.y), model.global_position); var home: Vector3 = g.castle.position; var fires_ := []; var bright: float = BRIGHT[lvl]
	for q: Array in pick(id, base.basis.get_euler().y, size, lvl):
		var p := stand(id, q[0], q[1]); var much := (Tower.drawn(id).y if q[1] else 1.0) * lerpf(1.0, 1.25, smoothstep(1.0, 6.0, size)); var at := base * Transform3D(Basis(Vector3.UP, atan2(q[0][3], q[0][4])).scaled(Vector3.ONE * much), p)
		fires_.append([at, q[1], at * (FLAME[kind + ("W" if q[1] else "G")] as Vector3), hue, bright, hour_of(at.origin, home)])
	light(model, fires_, hue); return [key, fires_, pools(n, id, fires_, size, bright), kind]
## The pool on the ground: before the building, where the player sees it, and a second one for the giants. Whose light is not a flame's (frost, a well of mana) keeps it.
func pools(n: Node3D, id: String, fires_: Array, size: int, bright: float) -> Array:
	var own: Array = Data.TOWERS[id].get("lamp", []) if Data.TOWERS.has(id) else Daylight.HEARTHS.get(id, []) if id == "mana_well" else []; var out := []; var cold := own and Color(own[0]).b > Color(own[0]).r
	if fires_.is_empty() and own.is_empty(): own = ["ffa850", 1.0, 3.0, 0.9]
	if cold or fires_.is_empty(): out.append(Glow.spot(n.global_position + Vector3(0.45, own[3], 0.75), Color(own[0]), own[2] * 1.35, 0.35 + 0.65 * own[1])); out[0].from = hour_of(n.global_position, g.castle.position)
	var two := size > 6; var sum := [Vector3.ZERO, Vector3.ZERO]; var many := [0, 0]
	for f: Array in fires_: var i := int(two and f[2].x > n.global_position.x); sum[i] += f[2]; many[i] += 1
	for i in 2:
		if many[i] == 0 or cold and size < 4: continue
		var at: Vector3 = sum[i] / many[i]; var out_ := Vector3(at.x - n.global_position.x, 0, at.z - n.global_position.z).limit_length(0.5); var s := Glow.spot(at + out_ + Vector3(0, 0.1, 0.25), LIGHT[fires_[0][3]][0], 3.0 + 0.28 * minf(size, 7) + 0.5 * (bright - 0.85), (0.95 + 0.10 * minf(many[i], 4)) * bright * LIGHT[fires_[0][3]][1] * (0.55 if id.begins_with("castle_") else 1.0))          # (the hall has its own pool, and too much of it would take the blue off its roofs)
		s.from = fires_[0][5]; s.flicker = 0.07; s.late = 2.5 if i == 0 and two and many[1] > 0 else 1.6 if id in Data.WORK_IDS else 0.0 if id.begins_with("castle_") else 1.0; out.append(s)          # too many in sight (Glow.MOST): first the second pool of far giants goes, then far workplaces, then far towers, last the lanterns; what is near and the castle stay
	return out
## The walls take the light of the three flames nearest to each part (built.gdshader).
static func light(model: Node3D, fires_: Array, hue: int) -> void:
	for m: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var mat := m.mesh.surface_get_material(0) if m.mesh and m.mesh.get_surface_count() else null; if not mat is ShaderMaterial or mat.shader.resource_path != "res://shaders/built.gdshader": continue
		var mid := m.global_transform * m.mesh.get_aabb().get_center(); var by := fires_.duplicate(); by.sort_custom(func(a, b): return a[2].distance_squared_to(mid) < b[2].distance_squared_to(mid)); var c: Color = LIGHT[hue][0].srgb_to_linear() * LIGHT[hue][1]
		for i in 3: var f: Array = by[i] if i < by.size() else []; m.set_instance_shader_parameter("fire_" + "abc"[i], Vector4(f[2].x, f[2].y, f[2].z, f[4]) if f else Vector4.ZERO)
		m.set_instance_shader_parameter("fire_hue", Vector4(c.r, c.g, c.b, fires_[0][5] if fires_ else 9.0))
## All of them into the batches.
func draw() -> void:
	var by := {}; var all := []
	for q: Array in got.values(): for f: Array in q[1]: by.get_or_add(q[3], []).append(f); all.append([f, q[3]])
	for k: String in KIND.values(): if by.has(k) and not batch.has(k): batch[k] = models(k); add_child(batch[k])
	for k: String in batch:
		var mm: MultiMesh = batch[k].multimesh; var l: Array = by.get(k, []); batch[k].visible = not l.is_empty(); mm.instance_count = l.size()
		for i in l.size(): var f: Array = l[i]; mm.set_instance_transform(i, f[0]); mm.set_instance_custom_data(i, Color(0.0 if f[1] else 1.0, f[5], f[3], f[4]))
	var fm := fires.multimesh; fm.instance_count = all.size(); fires.visible = _lit and not all.is_empty()
	for i in all.size(): var f: Array = all[i][0]; fm.set_instance_transform(i, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * f[0].basis.get_scale().y), f[2])); fm.set_instance_custom_data(i, Color((1.0 if all[i][1] in ["ship", "bloom"] else 0.0) + fposmod(sin(f[2].x * 12.9 + f[2].z * 78.2) * 43758.5, 0.9), f[5], f[3], f[4]))
## Behind the title window: all of them once, very small, so that no shader is made in the first night (Warm).
static func rehearse() -> Node3D:
	var all := Node3D.new(); for k: String in ["fire", "ship", "bloom", "black"]: var m := models(k); m.multimesh.instance_count = 1; m.multimesh.set_instance_transform(0, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * 0.002), Vector3.ZERO)); all.add_child(m)
	var f := MultiMeshInstance3D.new(); f.multimesh = flames(); f.multimesh.instance_count = 1; f.multimesh.set_instance_transform(0, Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * 0.002), Vector3.ZERO)); all.add_child(f); return all
