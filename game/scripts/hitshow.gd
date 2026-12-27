extends Node
## What the blows of the towers look like: tools/hits.sh hits_ballista,hits_cannon   one tower beside a road full of enemies, four moments of its attack in one picture (out/hex_hits_<tower>.png). "hits_all" = all of them.
## tools/hits.sh check   (no pictures): every tower strikes the same with and without effects, stones fall where the enemy will be, nothing is left lying about, and what a late night costs.
## Archer Tower with picks: hits_archer_a (two archers), hits_archer_aaa (four), hits_archer_aab (three, best bow); "_near" behind it = close by, "_far" = as the game shows it at first, "_day" = by day, "_back" = from the other side.
## Needs --fixed-fps 60, so that a picture that takes long to draw does not eat the moment after it.
var g: Node3D
var out := "/tmp"
var when := []          ## --when=0,0.05,0.1: moments of one's own instead of WHEN
var part := 1.0            ## --part=0.5 in a window of 640x400: the middle of what a screen of 1280x800 shows, dot for dot, for a quarter of the work
## Seconds after the blow has left the tower.
const WHEN := {"archer": [0.0, 0.10, 0.22, 0.32], "pikes": [-0.08, 0.02, 0.08, 0.16], "mangonel": [0.05, 0.45, -1.0, -2.0], "ballista": [0.0, 0.07, 0.16, 0.36], "frost": [0.05, 0.18, 0.32, 0.46], "knight": [-0.10, 0.04, 0.14, 0.28],
	"trebuchet": [0.10, 0.90, -1.0, -2.0], "spire": [0.0, 0.05, 0.12, 0.22], "cannon": [0.05, 0.16, 0.28, 0.46], "bastion": [0.0, 0.08, 0.16, 0.26], "cathedral": [0.15, 1.2, 2.8, 4.6], "colossus": [0.03, 0.14, 0.28, 0.42],
	"spear_thrower": [-0.09, 0.03, 0.12, 0.22], "little_trebuchet": [0.03, 0.30, 0.65, -1.0, -2.0, -3.0], "boiling_oil": [-0.05, 0.22, 0.48, 0.80], "drill_ring": [0.10, 1.2, 3.0, 5.0], "axes": [0.04, 0.14, 0.32, 0.50], "kettle": [0.12, 0.30, 0.48, 0.80], "hammer": [0.02, 0.09, 0.18, 0.36], "rockets": [0.18, 0.50, 0.86, 1.05], "magma": [0.10, 0.32, 0.56, 0.90], "volcano": [0.30, 0.90, 1.45, 1.95], "dragon": [0.30, 0.55, 0.80, 1.05], "throw": [0.05, 0.22, 0.42, 0.72]}          ## (throw = pikes that take wolf riders out of the saddle)
func _ready() -> void: go.call_deferred()
func frames(n: int) -> void: for i in n: await get_tree().process_frame
func go() -> void:
	g = get_parent(); Engine.max_fps = 0; var list := []
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="): list = Array(a.substr(7).split(","))
		if a.begins_with("--out="): out = a.substr(6)
		if a.begins_with("--when="): when = Array(a.substr(7).split(",")).map(func(x): return float(x))
		if a.begins_with("--part="): part = float(a.substr(7)); RenderingServer.frame_pre_draw.connect(func(): var c := get_viewport().get_camera_3d(); if c: RenderingServer.camera_set_perspective(c.get_camera_rid(), rad_to_deg(2.0 * atan(tan(deg_to_rad(c.fov) * 0.5) * part)), c.near, c.far))
	RenderingServer.render_loop_enabled = false; await frames(3); printerr("begun ", Time.get_ticks_msec()); g.hud.begin(); g.begin_day(false); g.hud.visible = false; g.marks.visible = false; await frames(20)
	if "hits_check" in list: await check(); get_tree().quit(); return
	if "hits_warm" in list:          # is really nothing to be seen of what is drawn once behind the title?
		g.want = g.home_view(); g.look = g.want; g.aim_camera(1.0); g.fx.rehearse(g.board.over(Hex.at(g.look.x, g.look.z)) + Vector3(0, 0.6, 0)); await frames(2); (await shot()).save_png(out + "/hex_hits_warm.png"); list.erase("hits_warm"); await frames(60)
	g.light.turning = false; g.set_night(1.0); g.light.pass_day(1.0)
	for s: String in (Data.TOWER_IDS.map(func(k): return "hits_" + k) if "hits_all" in list else list): await strip(s.trim_prefix("hits_"))
	get_tree().quit()
var road: Array[Vector2i] = []
## The best ground for this tower beside the middle of their road: much of the road in reach, and none of it built over. [cell, turn]
func ground(id: String, about := 0.62, lawful := false, more := 0) -> Array:          # lawful: only where a player may build it, too; more: a long tower may have to stand further away
	road = g.way(0); var mid: Vector2i = road[int(road.size() * about)]; var d: Dictionary = Data.TOWERS[id]; var best := []; var most := -1.0
	for q: Array in Hex.near(mid.x & 1, mini(d.range + 2 + more, 9)):
		var v: Vector2i = mid + q[1]; if not g.w.h.has(v): continue
		for c in 6:
			var on := Hex.stand(d.shape, v, c); if on.any(func(u): return u in road) or not g.w.misfits(id, on).is_empty(): continue
			var see := Tower.cells_for(g.w, id, on, c, d.range); var n := 0.0; for i in road.size(): if see.has(road[i]) and see[road[i]] == 0: n += 1.0
			n += 0.02 * Hex.front(d.shape, c).dot(Vector2(0.6, -0.4) if d.kind != "pour" else Vector2(2.0, 6.0)); if n > most: most = n; best = [v, c]          # rather away from the eye than towards it
	return best if most > 0.5 or more else ground(id, about, lawful, Data.size(id))
## What it reaches; for a store or a wall, which reach nobody, the two rings around it.
func sight(w: World, id: String, on: Array[Vector2i], turn: int) -> Dictionary: var see := Tower.cells_for(w, id, on, turn, Data.TOWERS[id].range); return see if see else w.beside(on, 2, Hex.front(Data.TOWERS[id].shape, turn), 360)
## For the pictures: the most level piece of open land, and the tower on it so that its reach lies free and points away from the eye. The road is a line of hexagons right through that reach.
func meadow(id: String) -> Array:
	var d: Dictionary = Data.TOWERS[id]; var w: World = g.w; var best := []; var most := -1.0
	var plain := func(v, l): return w.h.get(v, -9) == l and not w.feat.has(v) and not w.occ.has(v)
	if heart.x < 0:
		var n0 := -1
		for v: Vector2i in w.h: if w.h[v] in [0, 1, 2]: var n := 0; for q: Array in Hex.near(v.x & 1, 5): n += int(plain.call(v + q[1], w.h[v])); if n > n0: n0 = n; heart = v
		printerr("the most level place: ", heart, ", ", n0, " of 91 hexagons")
	var turn := 0; for c in 6: if Hex.front(d.shape, c).dot(Vector2(0.55, -0.83)) > Hex.front(d.shape, turn).dot(Vector2(0.55, -0.83)): turn = c
	for q: Array in Hex.near(heart.x & 1, 6):
		var v: Vector2i = heart + q[1]; if not w.h.has(v) or w.h[v] != w.h[heart]: continue
		var on := Hex.stand(d.shape, v, turn); if not w.misfits(id, on).is_empty(): continue
		var n := 0.0; for u in sight(w, id, on, turn): n += float(plain.call(u, w.h[heart])) - 0.6 * float(absi(w.h[u] - w.h[heart]) > 1)
		if n > most: most = n; best = [v, turn]
	var on := Hex.stand(d.shape, best[0], turn); var see := sight(w, id, on, turn).keys(); w.build(on); var look_ := Hex.front(d.shape, turn); var mid := Hex.middle(on); var far := 0.0; for u in see: far = maxf(far, (Hex.centre(u) - mid).dot(look_))
	var row: bool = d.arc <= 30 and d.range > 1          # one straight line: they come along it
	var goal: float = far * (0.62 if d.range > 1 else 0.8); var a: Vector2i = see[0]; var b: Vector2i = see[0]; var side := Vector2(-look_.y, look_.x)
	var worth := func(u: Vector2i, s: float) -> float: var p := Hex.centre(u) - mid; return s * p.dot(side) - 1.5 * absf(p.dot(look_) - goal) - 9.0 * float(not plain.call(u, w.h[heart]))
	for u in see: if worth.call(u, -1.0) > worth.call(a, -1.0): a = u
	for u in see: if worth.call(u, 1.0) > worth.call(b, 1.0): b = u
	if row: see.sort_custom(func(u, v): return Hex.centre(u).distance_to(mid) > Hex.centre(v).distance_to(mid)); a = see[0]; b = see[-1]
	var way := func(u: Vector2i, v: Vector2i) -> Array: return w.path(u, v).duplicate() if w.h.has(u) and w.h.has(v) else []
	var out_ := (Hex.centre(a) - Hex.centre(b)).normalized() * 7.0; var a2 := Hex.at(Hex.centre(a).x + out_.x, Hex.centre(a).y + out_.y); if row: out_ = -side * 7.0
	var b2 := Hex.at(Hex.centre(b).x - out_.x, Hex.centre(b).y - out_.y); road.assign(way.call(a2, a) + way.call(a, b).slice(1) + way.call(b, b2).slice(1) if way.call(a2, a) else way.call(a, b) + way.call(b, b2).slice(1)); w.clear(on); printerr("  ", id, " at ", best, " sees ", see.size(), " hexagons, ", int(most), " of them level, the way: ", road.size()); return best
var heart := Vector2i(-9, -9)
func raise(id: String, at: Array, lvl := 1) -> Tower:
	g.put_tower(id, at[0], true, at[1]); var t: Tower = g.towers.get(at[0], g.towers.values()[-1]); t.lvl = lvl; t.show_level(); t.aim_cells(g.w); return t
func clear() -> void:
	Drill.clear(g); Deed.night_over(g)          # nobody comes back from a ferry into the next fight
	for f in g.foes: f.queue_free()
	for x in g.shots: x.node.queue_free()
	for v in g.towers.keys(): g.w.clear(g.towers[v].foot); g.towers[v].queue_free()
	g.foes.clear(); g.shots.clear(); g.towers.clear(); Blows.clear(g); g.castle_cd = 0.0; g.hp = 99999.0          # (a castle that falls in the middle would end the fight that is being measured)
## A crowd on that part of the road the tower reaches, a few before and behind it.
func crowd(t: Tower, n: int, hp := 30.0) -> void:
	var in_ := []; for i in range(1, maxi(road.size() - 2, 2)): if t.cells.has(road[i]): in_.append(i)
	if t.d.kind == "summon" and in_: var post_: int = maxi(road.find(Drill.before(g, t.id, t.foot, t.cells)), in_[0]); in_ = range(maxi(1, post_ - 6), maxi(2, post_ - 3))          # whom its soldiers walk towards, wherever on the road they stand
	if in_.is_empty(): return          # nobody comes by here
	for k in n:
		var kind: String = ["goblin", "orc", "goblin", "orc", "goblin", "wolf_rider"][k % 6] if k != 3 else "troll"; var f := Foe.new(); g.add_child(f); f.setup(kind, road, hp); f.i = clampi(in_[(k * 7) % in_.size()] - (1 if k % 4 == 1 else 0), 0, road.size() - 2); f.s = fmod(k * 0.37, 1.0); f.cell = road[f.i]; f.place(g); g.foes.append(f)
## Whoever fights for silver is paid first (Hiring Hall).
func hire(t: Tower) -> void: if t.deed and t.d.kind == "summon": g.res.silver = 99; t.deed.pick = 1; t.deed.dusk()
func fight() -> void: g.queue = [[INF, "orc", 0]]; g.night_t = 0.0; g.state = g.NIGHT
func shot() -> Image:
	if DisplayServer.get_name() == "headless": await frames(2); return Image.create(8, 8, false, Image.FORMAT_RGB8)          # a dry run: nothing is ever drawn
	RenderingServer.render_loop_enabled = true; for i in 2: await RenderingServer.frame_post_draw
	RenderingServer.render_loop_enabled = false; return get_viewport().get_texture().get_image()
## hits_row@spear_thrower: the tower alone by day on open ground, no enemies: at each level and with each part (parts), turned all six ways at the last level with one set of parts and the other (turns).
func row(id: String) -> void:
	clear(); await frames(2); if heart.x < 0: meadow(id)
	var open_ := func(v: Vector2i) -> int: return Hex.near(v.x & 1, 3).filter(func(q): return g.w.h.get(v + q[1], 9) <= g.w.h[v] and not g.w.feat.has(v + q[1])).size()          # nothing high round it
	var at := Vector2i.ZERO; var most := -1.0; for v: Vector2i in g.w.h: if g.w.h[v] in [0, 1, 2] and Hex.dist(v, heart) < 9 and g.w.misfits(id, Hex.stand(Data.shape(id), v)).is_empty(): var n: float = open_.call(v); if n > most: most = n; at = v
	for what in ["parts", "turns"]:
		var how := [[0, 1, []], [0, 3, []], [0, 4, []], [0, 2, ["a"]], [0, 2, ["b"]], [0, 3, ["", "a"]], [0, 3, ["", "b"]], [0, 4, ["", "", "a"]], [0, 4, ["", "", "b"]]] if what == "parts" else range(12).map(func(i): return [i % 6, 4, ["a", "a", "a"] if i < 6 else ["b", "b", "b"]]); var wide_ := 3 if what == "parts" else 6; var all: Image
		for i in how.size():
			clear(); await frames(2); var t := raise(id, [at, how[i][0]], how[i][1]); t.picks = how[i][2]; t.show_level(); g.set_night(0.0); g.light.pass_day(0.3); g.set_process(true)
			g.want = t.position + Vector3(0, 0, -1.1); g.look = g.want; g.want_yaw = 0.0; g.yaw = 0.0; g.want_zoom = 6.4; g.zoom = 6.4; g.aim_camera(1.0); await frames(12); var p := await shot(); var a := Vector2i(int(p.get_height() * 0.9), p.get_height())
			if not all: all = Image.create(a.x * wide_, a.y * ceili(how.size() / float(wide_)), false, p.get_format())
			all.blit_rect(p, Rect2i(Vector2i((p.get_width() - a.x) / 2, 0), a), Vector2i(i % wide_ * a.x, i / wide_ * a.y))
		all.save_png("%s/hex_hits_row_%s.png" % [out, what])
func strip(id: String) -> void:          # (hits_little_trebuchet@2a the cow, @2b two goats, @3ba goats and sick)
	if id.begins_with("deed@"): await load("res://scripts/deedshow.gd").strip(self, Array(id.split("@")).slice(1)); return          # a tower with a file of its own
	if id.begins_with("trio@"): await load("res://scripts/trioshow.gd").strip(self, Array(id.split("@")).slice(1)); return
	if id.begins_with("row@"): await row(id.get_slice("@", 1)); return
	var scene := id; var how := id.get_slice("@", 1) if "@" in id else ""; id = id.get_slice("@", 0); id = {"throw": "pikes", "mage": "boiling_oil"}.get(id, id)          # mage: the blue fire of its picks
	var words := Array(id.split("_")) if id.begins_with("archer") else []; if words: id = "archer"
	clear(); await frames(2); seed(5); var at := ground(id) if id in ["trebuchet", "bastion", "boiling_oil", "drill_ring"] else meadow(id);          # those two reach so far that no meadow is large enough: they stand beside the real road
	if at.is_empty(): print("no ground for ", id); return
	var t := raise(id, at)
	if scene == "mage": t.lvl = 3; t.picks = ["a", "b"]; t.show_level(); t.aim_cells(g.w)
	if how: t.lvl = int(how[0]); t.picks = Array(how.substr(1).replace("n", "").replace("f", "").replace("c", "").replace("h", "").split("", false)); t.show_level(); t.aim_cells(g.w)          # spear_thrower@4baa: its level and picks; n behind it: from near by, f: as the game shows it at first, c: close to those who are hit
	for x: String in words.slice(1): if x not in ["near", "far", "day", "back"]: t.lvl = x.length() + 1; t.picks = Array(x.split("")); t.show_level(); t.aim_cells(g.w)
	if words: var by := 0.0 if "day" in words else 1.0; g.set_night(by); g.light.pass_day(by)
	crowd(t, 16, 400.0 if id == "cathedral" else 30.0); if id == "cathedral": for f in g.foes: f.frozen = 99.0; f.reels = true          # they stand still, so one sees the ray grow hot
	if scene == "throw":
		for f in g.foes: f.queue_free()
		g.foes.clear(); var l := reach(t); for i in 5: one("wolf_rider", clampi(l[0] - 2 + i, 0, road.size() - 2), 0.4 + 0.1 * (i % 3), 9.0).lane = [-0.2, 0.15, 0.0, 0.2, -0.1][i]
	var mid := Vector3.ZERO; for f in g.foes: mid += f.position / g.foes.size()
	mid = mid.lerp(t.position, 1.0 if "near" in words else 0.8 if t.d.kind == "summon" else 0.42 if t.d.range < 7 else 0.5); g.want = Vector3(mid.x, 0, mid.z); g.want_zoom = clampf(8.0 + t.d.range * 1.25, 9.5 if t.d.kind != "pour" else 7.5, 22.0); g.want_yaw = 0.0; if "near" in words: g.want_zoom = 6.0
	if "far" in words: g.want_zoom = Daylight.PLAY
	if "back" in words: g.want_yaw = PI          # from the other side: they aim to the left
	g.look = g.want; g.zoom = g.want_zoom; g.yaw = g.want_yaw; g.aim_camera(1.0); g.set_process(true); await frames(30); fight()
	if how.ends_with("n"): g.want = t.position; g.want_zoom = 6.0; g.look = g.want; g.zoom = 6.0; g.aim_camera(1.0)
	if how.ends_with("f") or id == "little_trebuchet" and not how.ends_with("n"): g.want_zoom = Daylight.PLAY if how.ends_with("f") else 19.0; g.zoom = g.want_zoom; g.aim_camera(1.0)          # (its animals fly high)
	if how.ends_with("h"):          # h: where it strikes, as far away as the game is played
		var hub := t.target.position if is_instance_valid(t.target) else t.position; for f in g.foes: if t.cells.has(f.cell): hub = f.position
		g.want = hub; g.look = hub; g.want_zoom = Daylight.PLAY; g.zoom = g.want_zoom; g.aim_camera(1.0)
	if how.ends_with("c"):
		var hub := Vector3.ZERO; for f in g.foes: hub += f.position / g.foes.size()
		g.want = hub; g.look = hub; g.want_zoom = 8.5; g.zoom = 8.5; g.aim_camera(1.0)
	if t.law.has("twin"): t.blows = int(t.law.twin) - 1          # the double blow is the one to see
	var moments: Array = when if when else WHEN.get(scene, WHEN[id] if WHEN.has(id) else WHEN[WHEN.keys().filter(func(k): return Data.TOWERS.has(k) and Data.TOWERS[k].kind == t.d.kind)[0]] if not WHEN.has(scene) else [])          # a new tower: when its elder with the same weapon is looked at
	printerr("posed ", id, " ", Time.get_ticks_msec()); var pics: Array[Image] = []; var since := -9.0; var was := -1.0; var k := 0; var took := Time.get_ticks_msec(); var last := 0
	for i in 30000:          # (a fast card draws thousands of empty frames a second)
		await frames(1)
		if since < -5.0:
			if t.wind >= 0.0: since = -t.wind
			elif was >= 0.0: since = 0.0
			was = t.wind
		else: since += get_process_delta_time()          # (a fast graphics card draws more than 60)
		if since < -5.0: continue
		var when: float = moments[k]; var down: bool = last > 0 and g.shots.is_empty(); last = g.shots.size()          # -1 = the moment it lands, -2 = a little later, -3 = half a second later
		if when <= -2.0: await frames(8 if when == -2.0 else 30)
		elif when == -1.0 and not down or since < when: continue
		pics.append(await shot()); printerr("  drawn %.2f s after the blow: " % since, g.shots.map(func(x): return [x.kind, snappedf(x.gone if x.runs else x.t, 0.01), x.node.global_position.snapped(Vector3.ONE * 0.1), Vector2i(get_viewport().get_camera_3d().unproject_position(x.node.global_position)), x.node.is_visible_in_tree(), x.node.find_children("*", "MeshInstance3D", true, false).size()])); since += 2.0 / 60; k += 1; if k >= moments.size(): break
	if pics.size() < 4: print("only ", pics.size(), " moments of ", id, " ", [t.cells.size(), t.target, t.alone, t.cool, t.wind, t.blows, g.foes.size(), g.state, t.dealt]); if pics.is_empty(): return
	var a := pics[0].get_width(); var b := pics[0].get_height(); var all := Image.create(a * 2 + 6, (b + 6) * ceili(pics.size() / 2.0) - 6, false, pics[0].get_format()); all.fill(Color.WHITE)
	for i in pics.size(): all.blit_rect(pics[i], Rect2i(0, 0, a, b), Vector2i((i % 2) * (a + 6), (i / 2) * (b + 6)))
	all.save_png("%s/hex_hits_%s.png" % [out, scene.replace("@", "_")]); printerr("SHOT ", scene, " at ", at, " ", Time.get_ticks_msec() - took, " ms")

# ------------------------------------------------------------------ the check
var bad := 0
func ok(c: bool, what: String) -> void: bad += int(not c); print("ok   " if c else "FAIL ", what)
## Somebody on this road, so far along, who has so much more health.
func one(kind: String, i: int, s := 0.5, hp := 1.0) -> Foe:
	var f := Foe.new(); g.add_child(f); f.setup(kind, road, hp); f.i = i; f.s = s; f.cell = road[i]; f.lane = 0.0; f.place(g); g.foes.append(f); return f
func reach(t: Tower) -> Array: return range(1, road.size() - 1).filter(func(i): return t.cells.has(road[i]))
## Towers and enemies answer one another: whom a tower takes, who is thrown, who is held up.
func answers() -> void:
	g.quiet = true; g.fx.quiet = true; g.set_process(false)
	# a knight whose man rides out of his reach while he draws back
	for id in ["knight", "pikes"]:
		clear(); var t := raise(id, ground(id)); fight(); var in_ := reach(t); var last: int = in_[-1]; while not t.cells.has(road[last - 1]): in_.pop_back(); last = in_[-1]
		var a := one("wolf_rider", last, 0.85, 50.0); var b := one("orc", last - 1, 0.1, 50.0); t.d = t.d.duplicate(); t.d.erase("throws"); var full := t.dmg()
		while t.dealt == 0.0 and g.night_t < 4.0: g.step(1.0 / 60)
		ok(not t.cells.has(a.cell) and absf(b.full - b.hp - full) < 0.01, "%s: his man rode on, the orc behind him takes the whole blow: %.1f of %.1f" % [id, b.full - b.hp, full])
	# whoever is made better in the middle of the night goes on striking, and no worker is asked for
	for id: String in Data.TOWER_IDS:
		clear(); var t := raise(id, ground(id)); fight(); hire(t); var in_ := reach(t); if in_.is_empty(): in_ = [road.size() / 2]          # (a store reaches nobody)
		var mid_: int = in_[in_.size() / 2]; if t.d.kind == "summon": mid_ = maxi(1, road.find(Drill.before(g, t.id, t.foot, t.cells)) - 3)          # they come towards its soldiers
		for i in 4: one("troll", mid_, 0.2 * i, 50.0)
		for i in 60: g.step(0.05)
		var had: float = t.dealt; g.rank = 4; g.workers = 0; for k in Data.RES: g.res[k] = 5000
		g.upgrade(t, "b"); for i in 200:
			if i % 60 == 0: one("troll", mid_, 0.1, 50.0)          # one is always there to be struck
			g.step(0.05)
		ok(t.lvl == 2 and t.picks.size() == 1 and g.workers == 0 and g.res.gold < 5000 and (t.dealt > had or t.d.dmg <= 0.0 or t.d.kind == "deed"), "%s, better in the middle of the night: %d damage before, %d after" % [id, had, t.dealt - had])
	# ice after an earthquake is ice again
	clear(); fight(); var q := one("orc", road.size() / 3, 0.2, 50.0); q.reels = true; q.frozen = 0.6; g.step(0.05); var shaken := q._tint; for i in 20: g.step(0.05)
	q.frozen = 1.0; g.step(0.05); ok(shaken == 0 and q._tint == 2, "who has been shaken off his feet wears a crust of ice when he is frozen later")
	# a stone is for the thickest of them, a ray for the strongest
	clear(); var m := raise("mangonel", ground("mangonel")); fight(); var in_m := reach(m); one("goblin", in_m[-1]); for i in 3: one("orc", in_m[0], 0.3 + 0.1 * i)
	ok(m.choose(g).cell == road[in_m[0]], "the mangonel lets one goblin run and takes the three orcs behind him"); var near := one("goblin", road.size() - 3); m.cells[near.cell] = 0; ok(m.choose(g) == near, "but whoever stands before the gate comes first")
	clear(); var tr := raise("trebuchet", ground("trebuchet")); fight(); var in_t := reach(tr); var mid: int = in_t[in_t.size() / 2]; one("goblin", in_t[-1]); one("goblin", in_t[-1]); for i in 3: one("orc", mid - 1 + i)
	ok(tr.choose(g).cell == road[mid], "a boulder counts the neighbours too: the middle one of three in a row, not the pair ahead of them")
	clear(); var c := raise("cathedral", ground("cathedral")); fight(); var in_c := reach(c); var small := one("goblin", in_c[-1]); var big := one("troll", in_c[0]); ok(c.choose(g) == big, "the ray takes the strongest"); c.held = small; ok(c.choose(g) == small, "and stays on whom it burns")
	# pikes against wolf riders
	var got := []; var twice := 0; var flew := 0; var ice := 0
	for with in [true, false]:
		clear(); var p := raise("pikes", ground("pikes")); var best := []; var most := 0
		for x in [0.45, 0.5, 0.55, 0.6, 0.62, 0.65, 0.7, 0.75]:
			var o := ground("mangonel", x); if o.is_empty() or Hex.stand("triangle", o[0], o[1]).any(func(v): return v in p.foot): continue
			var see := Tower.cells_for(g.w, "mangonel", Hex.stand("triangle", o[0], o[1]), o[1], 5); var n := p.cells.keys().filter(func(v): return road.has(v) and see.has(v)).size(); if n > most: most = n; best = o
		if best: raise("mangonel", best)
		if not with: p.d = p.d.duplicate(); p.d.erase("throws")
		fight(); g.slain = 0; var since := {}; var from: int = reach(p)[0] - 6; var out_ := 0; var when := 0.0; seed(4)
		for i in 60 * 30:
			if out_ < 20 and i % 20 == 0: one("wolf_rider", maxi(from, 0), 0.1); out_ += 1
			var before := {}; for f: Foe in g.foes: before[f] = f.seat
			g.step(1.0 / 60); when += 1.0 / 60
			for f: Foe in before: if is_instance_valid(f) and f.seat > before[f]: flew += 1; twice += int(when - since.get(f, -9.0) < 3.0); since[f] = when; ice += int(f.frozen < 0.8 or not f.reels)
		got.append(g.slain)
	ok(got[0] >= got[1] + 4 and got[0] >= got[1] * 1.4, "20 wolf riders past one Pike Wall and one Mangonel: %d fall, without throwing them %d" % got); ok(flew > 5 and twice == 0 and ice == 0, "%d were thrown, nobody twice within three seconds, nobody in ice" % flew)
	# thrown while he draws back at the gate: he begins his blow anew
	clear(); fight(); var late := one("wolf_rider", road.size() - 1, 0.9, 50.0); for i in 8: g.step(0.03)
	var drew := late.swing > 0.0 and late.now == "attack"; late.unseat(0.9); var full_: float = g.hp; var how := ""; var after := 0.0; while g.hp == full_ and after < 4.0: g.step(0.03); after += 0.03; how = late.now
	ok(drew and how == "attack" and after > 1.2, "a rider thrown in the middle of his blow at the gate climbs up and strikes anew, %.1f s later, and one sees it (%s)" % [after, how])
	clear(); g.state = g.BUILD; g.quiet = false; g.fx.quiet = false; await frames(2)
## Steps the match itself, with or without effects; the frames between let tweens and particles run.
## log_: if given, every blow of t is written there as [step, damage].
func play(secs: float, mute: bool, dt := 1.0 / 60, t: Tower = null, log_ := []) -> void:
	g.quiet = mute; g.fx.quiet = mute; g.set_process(false); var n := 0
	while secs > 0.0:
		var had := t.dealt if t else 0.0; g.step(dt); secs -= dt; n += 1; if not mute: await frames(1)
		if t and t.dealt != had: log_.append([n, snappedf(t.dealt - had, 0.1)])
	g.quiet = false; g.fx.quiet = false
func rest_() -> Array: return g.fx.get_children().filter(func(n): return not n in g.fx.pool) + FxForge.of(g).get_children().filter(func(n): return n.visible)
## The Thane's weapons (ForgeShots): each of them does what its picture says.
func thanes() -> void:
	g.quiet = true; g.fx.quiet = true; g.set_process(false)
	for id: String in ["axes", "rockets", "volcano"]:          # it lands when the thing arrives, not when the tower lets go
		clear(); var t := raise(id, ground(id)); fight(); var i: int = reach(t)[reach(t).size() / 2]; var f := one("orc", i, 0.5, 400.0); f.frozen = 99.0; f.speed = 0.0; g.tower_fires(t); var x: Variant = g.shots[0]; var secs := 0.0
		while f.hp == f.full and secs < 5.0: g.fly_shots(1.0 / 60); secs += 1.0 / 60
		ok(g.shots.is_empty() and absf(secs - x.dur) < 0.04 and absf(f.full - f.hp - t.dmg()) < 0.01, "%s: one enemy, one %s, %.2f s in the air, then %d damage" % [id, x.kind, secs, roundi(f.full - f.hp)])
	clear(); var r := raise("rockets", ground("rockets")); fight(); var in_r := reach(r); for i in 5: one("goblin", in_r[i % in_r.size()], 0.1 + 0.2 * i, 50.0)
	var fly := one("orc", in_r[0], 0.0, 50.0); fly.bear(["air"]); g.tower_fires(r); var who: Array = g.shots.map(func(x): return x.foe); ok(who.size() == 3 and who[0] == fly and who[1] != who[2] and who[1].progress() <= who[2].progress(), "three rockets, three enemies: the flyer first, then who is nearest to the castle")
	clear(); r = raise("rockets", ground("rockets")); fight(); fly = one("orc", in_r[0], 0.5, 50.0); fly.bear(["air"]); g.tower_fires(r); ok(g.shots.size() == 1, "one enemy: one rocket"); r.d = r.d.duplicate(); r.law = {"many": 2}; for i in 6: one("goblin", in_r[0], 0.1 * i, 50.0)
	g.shots.clear(); g.tower_fires(r); ok(g.shots.size() == 5, "with two more tubes: %d" % g.shots.size())
	clear(); var v := raise("volcano", ground("volcano")); fight(); var in_v := reach(v); for i in [0, 0, 0, 0, 6, 6, 6, 12, 12]: if in_v[0] + i < road.size() - 6: one("orc", in_v[0] + i, 0.3, 50.0)
	one("orc", in_v[0] + 1, 0.3, 50.0); var l := ForgeShots.heaps(g, v, g.foes[0]).map(func(f): return f.i - in_v[0]); ok(l.size() == 3 and l[0] <= 1 and l[1] == 6 and l[2] == 12, "three bombs: the thickest place, then the next two, never twice the same: %s" % [l])
	clear(); v = raise("volcano", ground("volcano")); fight(); one("orc", in_v[0], 0.3, 50.0); one("orc", in_v[0], 0.5, 50.0); ok(ForgeShots.heaps(g, v, g.foes[0]).size() == 1, "all on one hexagon: one bomb")
	# the breath: a line and no fan
	clear(); var d := raise("dragon", ground("dragon")); fight(); for i in road.size(): if d.cells.has(road[i]): for s in [0.2, 0.7]: one("orc", i, s, 400.0).frozen = 99.0
	var f0 := d.choose(g); g.tower_fires(d); for i in 60: g.fly_shots(1.0 / 60)
	var eye := Vector2(d.eye().x, d.eye().z); var way := (Vector2(f0.at.x, f0.at.z) - eye).normalized(); var right := 0; var burnt := 0
	for f: Foe in g.foes: var o := Vector2(f.at.x, f.at.z) - eye; var on: bool = d.cells.has(f.cell) and (f == f0 or o.dot(way) > 0.0 and absf(o.cross(way)) <= ForgeShots.BESIDE); right += int(on == (f.hp < f.full)); burnt += int(f.hp < f.full)
	ok(right == g.foes.size() and burnt > 0, "the dragon burns %d of %d: all within half a hexagon of his line, nobody else" % [burnt, g.foes.size()]); var other: Foe = g.foes.back() if g.foes.back() != f0 else g.foes[0]; other.i = f0.i + 1 if f0.i + 1 < road.size() else f0.i; ok(d.choose(g) == f0, "and he stays on whom he burns")
	# the axe stays in him for a moment and goes with him
	g.quiet = false; g.fx.quiet = false; clear(); var a := raise("axes", ground("axes")); fight(); var man := one("orc", reach(a)[0], 0.2, 400.0); var fxf := FxForge.of(g); g.tower_fires(a); var held := 0; var off := 0.0
	for i in 90:
		g.step(1.0 / 60); await frames(1); if fxf.stuck and fxf.stuck[-1][1] == man: held += 1; off = maxf(off, fxf.stuck[-1][0].position.distance_to(man.breast())); if not fxf.stuck[-1][0].visible: held = -999
		a.cool = 9.0
	ok(held >= 40 and off < 0.45 and fxf.stuck.is_empty(), "the axe stays in him for %d frames, never more than %.2f from his chest, then it is gone" % [held, off])
	# what still waits for its turn when the last one falls never leaves, also if its tower is pulled down in the morning
	for loud in [false, true]:
		for id: String in ["axes", "rockets", "volcano", "kettle", "dragon"]:
			g.quiet = not loud; g.fx.quiet = not loud; clear(); var t := raise(id, ground(id)); fight(); for i in reach(t).slice(0, 4): one("orc", i, 0.5, 400.0)
			g.tower_fires(t); g.tower_fires(t); g.fly_shots(0.01); var waits: int = g.shots.filter(func(x): return not x.begun).size(); for f: Foe in g.foes: f.dead = true; f.queue_free()
			g.foes.clear(); g.state = g.BUILD; g.w.clear(t.foot); g.towers.erase(t.cell); t.free(); for i in 300: g.fly_shots(1.0 / 60)
			ok(waits > 0 and g.shots.is_empty(), "%s: the night ends and the tower goes, %d still waited%s" % [id, waits, " (with effects)" if loud else ""])
	g.quiet = true; g.fx.quiet = true
	# a second blow in the same moment is a blow of its own
	for id: String in ["axes", "kettle", "rockets", "magma", "volcano", "dragon", "hammer"]:
		var got := []
		for many in [1, 2]:
			clear(); var t := raise(id, ground(id)); fight(); for i in reach(t).slice(0, 4): one("orc", i, 0.5, 900.0).frozen = 99.0
			for k in many: g.tower_fires(t)
			for i in 300: g.fly_shots(1.0 / 60)
			got.append(t.dealt)
		ok(got[0] > 0.0 and is_equal_approx(got[1], got[0] * 2.0) and g.shots.is_empty(), "%s twice at once: %d, then %d" % [id, got[0], got[1]])
	clear(); g.state = g.BUILD; g.quiet = false; g.fx.quiet = false; await frames(2)
func check() -> void:
	await answers()
	await thanes()
	for id: String in Data.TOWER_IDS:
		var got := []; var at := ground(id); var blows_ := [[], []]
		for mute in [false, true]:
			clear(); await frames(1); var t := raise(id, at); hire(t); seed(11); crowd(t, 24, 200.0); fight(); await play(9.0, mute, 1.0 / 60, t, blows_[int(mute)]); got.append(t.dealt)
		var apart := range(maxi(blows_[0].size(), blows_[1].size())).filter(func(i): return i >= blows_[0].size() or i >= blows_[1].size() or blows_[0][i] != blows_[1][i])          # a night deals the same whether anybody looks or not: every blow, in the same step
		ok((got[0] > 0.0 or Data.TOWERS[id].kind == "deed") and apart.is_empty(), "%s: %d damage in nine seconds with effects, %d without; %d blows%s" % [id, got[0], got[1], blows_[0].size(), "" if apart.is_empty() else ", from the %dth on apart: %s / %s" % [apart[0] + 1, blows_[0].slice(apart[0], apart[0] + 3), blows_[1].slice(apart[0], apart[0] + 3)]])
	clear(); g.state = g.BUILD; await frames(260); var left: Array = rest_(); ok(left.is_empty() and g.fx.live.is_empty(), "nothing is left of all these blows: %s" % [left.map(func(n): return n.get_class())])
	# do the stones fall where the enemy is by then?
	for id in ["mangonel", "little_trebuchet", "trebuchet"]:
		clear(); var t := raise(id, ground(id)); fight(); g.set_process(false); var miss := []; var gone := []; var off := 0.0; var top := 0.0; seed(3)
		for r in 40:
			crowd(t, 6, 500.0); var f: Foe = g.foes[r % g.foes.size()]; g.loose({"trebuchet": "boulder", "mangonel": "stone"}.get(id, "cow"), t.eye(), f, 1.0, t); var x: Variant = g.shots[-1]; gone.append(x.dur)
			var seen: Vector3 = x.from; while x in g.shots: seen = x.node.position; top = maxf(top, seen.y - x.from.y); g.step(1.0 / 60)
			off = maxf(off, seen.distance_to(x.to))          # the stone one sees, not only the one that is reckoned with
			miss.append(Vector2(f.position.x - x.to.x, f.position.z - x.to.z).length()); for q in g.foes: q.queue_free()
			g.foes.clear(); g.shots.clear(); t.target = null; t.wind = -1.0; await frames(1)
		miss.sort(); ok(miss[36] < t.d.splash * 0.52, "%s: %.1f s in the air, lands %.2f from its man on average, 9 of 10 under %.2f (full damage within %.2f)" % [id, gone.max(), miss.reduce(func(a, b): return a + b) / miss.size(), miss[36], t.d.splash * 0.52]); ok(off < 0.8 and top > 1.0, "%s: the stone one sees flies there too: %.1f high, one step before the end never more than %.2f away" % [id, top, off])
	# a late night: every tower there is, 150 enemies, three times as fast
	clear(); await frames(5); var n := 0; for f in [0.35, 0.5, 0.65, 0.8]: for id: String in Data.TOWER_IDS: if n < 20 and id != "archer": var at := ground(id, f); if at: raise(id, at, 2); n += 1
	var cost := {true: [], false: []}; g.set_process(false); var most := 0; var nodes := 0; var many := 0; g.hp = INF
	for turn in 8:          # by turns, each time with the same fresh crowd; the whole frame counts, so tweens and particles are in it
		var mute := turn % 2 == 0; for f in g.foes: f.queue_free()
		g.foes.clear(); seed(8 + turn / 2); for t: Tower in g.towers.values(): crowd(t, 150 / g.towers.size() + 1, 900.0)
		fight(); g.quiet = mute; g.fx.quiet = mute; many = g.foes.size(); await frames(3)
		for k in 100: var c := Time.get_ticks_usec(); g.step(1.0 / 20); most = maxi(most, g.fx.live.size()); nodes = maxi(nodes, g.fx.get_child_count()); await frames(1); cost[mute].append(Time.get_ticks_usec() - c)
	g.quiet = false; g.fx.quiet = false; g.hp = 100.0; for k in cost: cost[k].sort()
	var a: Array = cost[true]; var b: Array = cost[false]; print("     %d towers, %d enemies, 3x speed: half of all frames under %d us without effects and %d us with them, 19 of 20 under %d and %d; at most %d bursts and %d effect nodes at once" % [n, many, a[200], b[200], a[380], b[380], most, nodes])
	ok(b[200] < a[200] * 1.35, "effects cost less than a third of everything else"); clear(); g.state = g.BUILD; await frames(300); ok(rest_().is_empty() and g.fx.live.is_empty() and g.fx.jolts.is_empty(), "and nothing is left but %d bursts for the next night: %s" % [g.fx.pool.size(), rest_()]); print("%d failures" % bad)
