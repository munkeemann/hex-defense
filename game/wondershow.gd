extends SceneTree
## True pictures of the landmarks on real grown land (tools/wonders.sh): the board, the light and the wonders of the game, without its interface.
##   tools/wonders.sh "bridge|play1,oak_close,oak_play,oak_eve,oak_night"      before the | = the run (RUNS below)
## A name is <card>_<view>: close play far eve night, or at<distance>[_y<turn>][_<hour>]; hour = day, eve, night.
const RUNS := {          # seed, home, mirror, cards in this order (each at its straightest place)
	"a": [11, "The King's Meadow", 1, ["The Golden Oak", "Broken Bridge", "Fortress Rock", "Crystal Gorge", "Long Meadow"]],
	"b": [4, "Falls Home", 1, ["Crescent Lake", "The Old Wood", "Rock Steps", "The Balcony", "Stone Kings", "The Stair"]],
	"c": [7, "Twin Shores", 1, ["The Stair", "Hanging Valley", "Lake beyond the Pass", "Glacier Bowl", "Wide Basin"]],
	"d": [23, "Lake Home", -1, ["Two Rivers", "Twin Tables", "High Side Valley", "The Narrows", "The Golden Oak"]],
	"f": [100, "The King's Meadow", 1, ["The Stair", "Hanging Valley", "Rock Steps", "High Side Valley", "Lake beyond the Pass", "The Balcony"]],          # from 100 on: places by lot, these have fords in high water
	"g": [106, "Falls Home", 1, ["The Stair", "Hanging Valley", "Rock Steps", "High Side Valley", "Lake beyond the Pass", "The Balcony"]],
	"e": [31, "Castle Rock", 1, ["Broken Bridge", "The Golden Oak", "Long Meadow", "Fortress Rock"]],          # and runs a judge has chosen
	"m1": [6120, "Castle Rock", 1, ["The Narrows", "Crescent Lake", "Ford of the Islands", "Wide Basin", "Twin Tables", "Fortress Rock"]],
	"m2": [71, "The King's Meadow", -1, ["Wide Basin", "Crystal Gorge", "Crescent Lake", "Stone Kings", "The Golden Oak"]],
	"k1": [2203, "Falls Home", -1, ["The Balcony", "The Stair", "Hanging Valley", "Lake beyond the Pass", "Crystal Gorge", "The Golden Oak"]],
	"k2": [3307, "Twin Shores", 1, ["Wide Basin", "The Old Wood", "Fortress Rock", "Two Rivers", "The Golden Oak"]],
	"k3": [55, "Table Home", 1, ["The Stair", "High Side Valley", "Rock Steps", "Hanging Valley", "Lake beyond the Pass", "Broken Bridge"]],
	"k4": [4410, "Lake Home", -1, ["Two Rivers", "Fortress Rock", "Crystal Gorge", "Crescent Lake", "Stone Kings"]],
	"j1": [777, "Lake Home", 1, ["Broken Bridge", "Long Meadow", "The Golden Oak", "Fortress Rock", "Crystal Gorge", "Rock Steps"]],
	"j2": [52, "Table Home", -1, ["Fortress Rock", "The Golden Oak", "Crystal Gorge", "Broken Bridge", "Long Meadow", "Wide Basin"]],
	"j3": [913, "Castle Rock", -1, ["Crystal Gorge", "Long Meadow", "Broken Bridge", "Fortress Rock", "The Old Wood", "Crescent Lake"]],
	"j4": [246, "Falls Home", 1, ["The Golden Oak", "The Balcony", "The Stair", "Rock Steps", "High Side Valley", "Hanging Valley", "Lake beyond the Pass"]],
	"j5": [1501, "Twin Shores", -1, ["The Stair", "Lake beyond the Pass", "Broken Bridge", "Crystal Gorge", "Fortress Rock", "Twin Tables"]],
	"j6": [68, "The King's Meadow", -1, ["Broken Bridge", "The Golden Oak", "Crystal Gorge", "Fortress Rock", "Long Meadow"]]}
const SHORT := {"oak": "The Golden Oak", "bridge": "Broken Bridge", "fort": "Fortress Rock", "gorge": "Crystal Gorge", "meadow": "Long Meadow", "crescent": "Crescent Lake", "wood": "The Old Wood", "steps": "Rock Steps", "balcony": "The Balcony", "kings": "Stone Kings", "stair": "The Stair", "hanging": "Hanging Valley", "pass": "Lake beyond the Pass", "glacier": "Glacier Bowl", "basin": "Wide Basin", "rivers": "Two Rivers", "tables": "Twin Tables", "narrows": "The Narrows", "islands": "Ford of the Islands", "side": "High Side Valley", "home": "home"}
## What Daylight and the lamps ask of the game.
class Stage extends Node3D:
	enum {TITLE, BUILD}
	var sun := DirectionalLight3D.new(); var env := Environment.new(); var cam := Camera3D.new(); var w: World; var board: Board; var light := Daylight.new()
	var quiet := false; var state := BUILD; var tool := ""; var want := Vector3.ZERO; var want_zoom := 38.0; var want_yaw := 0.0; var glow_lights := []; var towers := {}; var works := {}
## The scenery as it is today, but every patch of high water by itself, and no mountains of the first level.
class Around extends Scenery:
	var pieces := []
	func mountains() -> void:
		for i in 7:
			var z := lerpf(ground.end.y - 20.0, ground.position.y - 30.0, i / 6.0)
			for s: float in [-1.0, 1.0]:
				var x := (ground.position.x - 34.0 if s < 0 else ground.end.x + 34.0) + 6.0 * sin(i * 2.1 + s); var mi := show_mesh(Models.mesh("landmarks", "mount_" + "abcd"[(i + int(s > 0)) % 4]), mat("mount"), Vector3(x, 1.0, z), i * 1.3 + s, Vector3(24, 17 + 4 * sin(i * 1.7), 24)); mi.set_instance_shader_parameter("line", 0.6)
	func lake() -> Array:
		for p in Wonders.waters(pieces): pond(p, b.y_of(p[0]), true, [], Vector2.ZERO, 0.98)
		return []
	func lanterns() -> void: pass
	func country() -> void: pass
var out := "../out"; var st: Stage; var g: Grow; var wonders: Node3D; var pieces := {}
func _initialize() -> void: go.call_deferred()
func frames(n: int) -> void: for i in n: await process_frame
func go() -> void:
	var list := PackedStringArray(); var run := "a"; var size := Vector2i(1280, 800)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="): list = a.substr(7).get_slice("|", 1).split(","); run = a.substr(7).get_slice("|", 0)
		if a.begins_with("--out="): out = a.substr(6)
		if a.begins_with("--size="): size = Vector2i(int(a.get_slice("=", 1).get_slice("x", 0)), int(a.get_slice("x", 1)))
	root.mode = Window.MODE_WINDOWED; root.size = size; RenderingServer.render_loop_enabled = false; Engine.max_fps = 30; root.msaa_3d = Viewport.MSAA_2X
	var r: Array = RUNS[run]; var t := Time.get_ticks_msec(); g = Grow.new(r[0], r[1], r[2]); st = Stage.new(); st.w = World.new(g.first.land); var all: Array[Grow.Piece] = [g.first]; pieces.home = g.first
	for c: String in r[3]:
		var best := []
		for i in range(g.gates.size() - 1, -1, -1): for p in g.places(c): if p[0] == i and best.is_empty(): best = p
		var lot := g.places(c) if r[0] > 99 else []; if lot: best = lot[absi(hash([r[0] - 100, c])) % lot.size()]
		if best.is_empty(): print("does not fit: ", c); continue
		var p := g.add(c, best[0], best[1], best[2]); Grow.join(st.w, p); all.append(p); pieces[c] = p
	for p in all: Wonders.claim(st.w, p)
	for p in all: if p.extra.get("pier"): print("river under the bridge: ", range(21).map(func(n): var q := Hex.centre(p.extra.pier[0]).lerp(Hex.centre(p.extra.pier[-1]), n / 20.0); return st.w.h[Hex.at(q.x, q.y)]))
	print("land ", st.w.h.size(), " hexagons, ", Time.get_ticks_msec() - t, " ms"); t = Time.get_ticks_msec()
	root.add_child(st); st.board = Board.new(); st.add_child(st.board)
	for i in g.mouths(): st.board.road.append(Grow.way(st.w, g.milestones(i)))
	st.board.setup(st.w); st.add_child(st.cam); st.cam.far = 260; st.cam.near = 1.0; st.cam.fov = 44; st.cam.current = true; st.add_child(st.light); st.light.setup(st); st.light.notch = Vector2(Daylight.STAND.x, -600); st.light.vista = 0.0; st.light.still = true
	print("board ", Time.get_ticks_msec() - t, " ms"); t = Time.get_ticks_msec(); var around := Around.new(); around.pieces = all; st.add_child(around); around.setup(st.board, st.light); print("scenery ", Time.get_ticks_msec() - t, " ms"); t = Time.get_ticks_msec()
	wonders = Wonders.new(); st.add_child(wonders); wonders.setup(st.board, st.light)
	for p in all: var t1 := Time.get_ticks_usec(); wonders.take(p); print("wonders of ", p.card, " ", (Time.get_ticks_usec() - t1) / 1000.0, " ms, heart ", wonders.heart(p), " crystals ", p.land.crystal.size(), " feats ", p.extra.keys().filter(func(k): return p.extra[k]))
	var castle := Models.make("towers", "castle"); st.add_child(castle); castle.position = st.w.pos(st.w.land.castle); castle.rotation.y = Hex.dir_yaw(Hex.dir_to(st.w.land.castle, st.w.land.door))
	for i in st.w.land.spawn.size(): var gate := Models.make("terrain", "portal"); st.add_child(gate); gate.position = st.w.pos(st.w.land.spawn[i]); gate.rotation.y = Hex.dir_yaw(st.w.land.spawn_dir[i])
	if list.has("towers"): towers(all)
	await frames(3)
	for s in list: if s != "towers": await one(s)
	print("CLEAN"); quit()
## A few towers beside each landmark, to judge sizes and room.
func towers(all: Array[Grow.Piece]) -> void:
	for p in all:
		var c: Vector2 = wonders.heart(p); var near: Array = p.land.h.keys().filter(func(v): return not st.w.blocked(v) and st.w.h[v] >= 0 and st.w.feat.get(v, "") == "" and not st.board.on_road(v)); near.sort_custom(func(a, b): return Hex.centre(a).distance_to(c) < Hex.centre(b).distance_to(c)); var taken := []
		if p.extra.has("ruin") and not p.extra.ruin.is_empty():          # on the rock of the fortress: as many towers of three hexagons as fit
			near.sort_custom(func(a, b): return Hex.centre(a).y > Hex.centre(b).y); var top: int = st.w.h[p.extra.ruin[0]]; var here := near.filter(func(v): return st.w.h[v] == top)
			for v in here: for t in 2:
				var f := Hex.foot(v, 3, t); if not st.w.misfits("cannon", f).is_empty(): continue
				st.w.build(f); var m := Models.make("towers", "cannon"); st.add_child(m); m.position = Vector3(Wonders.middle(f).x, st.w.pos(v).y, Wonders.middle(f).y)
			continue
		for v in near:
			if taken.size() > 3: break
			if taken.any(func(u): return Hex.dist(u, v) < 3): continue
			taken.append(v); st.w.build([v] as Array[Vector2i]); var m := Models.make("towers", ["archer", "frost", "spire"][taken.size() % 3]); st.add_child(m); m.position = st.w.pos(v)
	st.board.nature(); wonders.built(st.w)
func one(s: String) -> void:
	var name := s.get_slice("_", 0); var p: Grow.Piece = pieces.get(SHORT.get(name, name)); var c := Vector2.ZERO
	if p == null: print("no such land in this run: ", s); return
	c = wonders.heart(p)
	if s.contains("brook"):
		var fords: Array = p.extra.brook.filter(func(v): return st.board.on_road(v)); if fords.is_empty(): print("no road through high water in ", p.card); return
		c = Wonders.middle(fords)
	var far := 38.0; var yaw := 0.0
	if s.contains("close"): far = 13.0
	elif s.contains("far"): far = 62.0
	var rx := RegEx.create_from_string("at([0-9.]+)").search(s); if rx: far = float(rx.get_string(1))
	rx = RegEx.create_from_string("_y(-?[0-9]+)").search(s); if rx: yaw = deg_to_rad(float(rx.get_string(1)))
	st.light.day_part = 1.0 if s.contains("eve") else 0.0; st.light.set_night(1.0 if s.contains("night") else 0.0)
	var near := smoothstep(38.0, 12.0, far); var low := deg_to_rad(lerpf(36.0, 40.0, near)); if s.contains("low"): low = deg_to_rad(18.0)
	var y := 0.0; y = maxf(st.board.y_of(Hex.at(c.x, c.y)), 0.0); var at := Vector3(c.x, y + lerpf(0.0, 1.4, near), c.y) + Basis(Vector3.UP, yaw) * Vector3(0, 0, lerpf(-2.0, 0.0, near)); st.want = at; st.want_zoom = far; st.want_yaw = yaw
	st.cam.position = at + Basis(Vector3.UP, yaw) * Vector3(0, sin(low), cos(low)) * far; st.cam.look_at(at + Vector3(0, lerpf(1.5, 0.6, near), 0)); st.light.stand_discs(); st.light.lamps(1.0); st.env.ssao_enabled = far < 24.0
	await frames(4); RenderingServer.render_loop_enabled = true; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false
	root.get_texture().get_image().save_png("%s/w_%s.png" % [out, s]); print("SHOT %s, %d draws, %d triangles" % [s, RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
	if s.contains("cost"):          # what the landmarks alone cost in this picture
		var n := [RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)]; wonders.visible = false
		RenderingServer.render_loop_enabled = true; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; await RenderingServer.frame_post_draw; RenderingServer.render_loop_enabled = false; wonders.visible = true
		print("COST %s: %d draws, %d triangles, shadows included" % [s, n[0] - RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), n[1] - RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
