class_name Lanterns
extends Node3D
## Lanterns along the stone road, every fourth hexagon at most, at its side (model: art/lanterns.py). At dusk they are lit one after another from the castle outward; their light on the ground is a spot of
## Glow. They are only looks: they stand on the road's own hexagon, at the edge of it, in nobody's way. Where a tower or a workplace is built beside one, it goes or changes the side.
const EVERY := 4
const SIDE := 0.74               ## so far from the middle of the road's hexagon
var g: Node3D
var spots: Array[Glow.Spot] = []
var mm := MultiMesh.new()
var feet := {}                   ## the hexagon each stands on -> the side of it
var _was := 0
func setup(game: Node3D) -> void:
	g = game; name = "Lanterns"; var mesh := Models.mesh("landmarks", "roadlamp").duplicate() as Mesh; mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = mesh
	var glass := ShaderMaterial.new(); glass.shader = load("res://shaders/lampglass.gdshader")
	for i in mesh.get_surface_count(): if mesh.surface_get_material(i) == Models.mat("glow_window"): mesh.surface_set_material(i, glass)
	var mi := MultiMeshInstance3D.new(); mi.multimesh = mm; mi.name = "Posts"; add_child(mi)
func _exit_tree() -> void: Focus.leave(self)
## Where the road runs now, and what stands beside it: from the castle's end outward.
func lay() -> void:
	var b: Board = g.board; var w: World = g.w; var key := hash([b.road, w.occ.keys(), w.h.hash()]); if key == _was: return
	_was = key; Focus.lay(b, w, self); var at := {}; var on := {}; var home: Vector3 = w.pos(w.land.castle); for p: Array in b.road: for v: Vector2i in p: on[v] = true
	for p: Array in b.road:
		var since := 2          # the first one two steps before the gate
		for i in range(p.size() - 2, 0, -1):
			var v: Vector2i = p[i]; since += 1; if since < EVERY or at.keys().any(func(o): return Hex.dist(o, v) < EVERY): continue
			var l := b.level(v); if l < 0 or w.occ.has(v) or b.level(p[i - 1]) != l or b.level(p[i + 1]) != l or w.land.under.has(v): continue
			var best := -1; var good := -1.0
			for d in 6:
				var u := Hex.next(v, d); if on.has(u) or not b.known(u) or w.occ.has(u) or b.level(u) > l + 1: continue          # not before a wall, not where something stands
				var score := (1.0 if b.level(u) == l else 0.4) + (0.5 if d in [5, 0, 1] else 0.0) + (absi(hash(Vector3i(v.x, v.y, d))) % 100) / 400.0
				if score > good: good = score; best = d
			if best >= 0: at[v] = best; since = 0
	feet = at; for s in spots: s.end()
	spots.clear(); mm.instance_count = at.size(); var i := 0
	for v: Vector2i in at:
		var d: int = at[v]; var out_: Vector2 = Hex.DIRS[d]; var pos := b.spot(v) + Vector3(out_.x, 0, out_.y) * SIDE; pos.y = b.ground_at(Vector2(pos.x, pos.z)); var yaw := atan2(-out_.x, -out_.y); var turn := Basis(Vector3.UP, yaw)          # the arm (+Z) hangs over the road
		var from := 0.43 + 0.13 * clampf(pos.distance_to(home) / 70.0, 0.0, 1.0); mm.set_instance_transform(i, Transform3D(turn.scaled(Vector3.ONE * 1.3), pos)); mm.set_instance_custom_data(i, Color(from, 0, 0, 0)); i += 1
		var s := Glow.spot(pos + turn * Vector3(0, 1.45, 0.5), Color("ff9640"), 4.4, 1.4); s.from = from; spots.append(s)
