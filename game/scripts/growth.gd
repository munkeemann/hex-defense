class_name Growth
extends Node
## A run in the real game: its land is drawn by Grown, the landmarks by Wonders, and in the morning Choose asks which piece comes next. This holds them together, so game.gd needs one line at each place.
##   night      the cards are worked out on a thread (Run.think), then their three blocks are laid, a little every frame
##   morning    Choose opens. chosen: the piece is worked out on a thread; landed: the land rises (Grown.add); closed: the day begins (Game.land_lies)
## Whoever plays by the rules alone (the bots) has none of this.
var g: Node3D
var run: Run
var grown: Grown
var lamps: Lanterns              ## along the stone road
var wonders: Wonders
var choice: Choose
var cards: Array = []            ## three cards for the next choice, ready to be shown
var early: Choose.Larder         ## their blocks, laid in the night
var waiting := false             ## it is morning and the cards are not ready yet
var next: Grow.Later             ## the piece the player has chosen, while a thread works it out
var piece: Grow.Piece
var down := false                ## its block has sunk into the mist

# ------------------------------------------------------------------ the land as it stands
## Before the board is set up: which board, which scenery.
func begin(game: Node3D) -> void:
	g = game; run = g.run; name = "Growth"; for p in run.pieces: Wonders.claim(g.w, p)
	if g.kept_run: g.w.put_back(g.kept_run.now.h)          # taken up again: drawn at once as the player has dug it
	g.board = Grown.Ground.new(); g.board.road = g.lanes(g.w); grown = Grown.new(); for p in run.pieces: Grown.note(grown.extra, p)
	g.scenery.free(); g.scenery = grown
## After it: Grown has laid the land with a world of its own and put it in the place of ours, so what a run forbids is said again.
func staged() -> void:
	warm(); run.settle(g.w); wonders = Wonders.new(); g.add_child(wonders); wonders.setup(g.board, g.light); wonders.take_all(run.pieces); for p in run.pieces: shine_on(p)
	grown.taken.connect(taken); grown.risen.connect(func(_p): if choice: home(); choice.done())
## Something was built, taken down, paved or dug: wheat and leaves make way.
func tidy() -> void:
	wonders.built(g.w)
	if not lamps: lamps = Lanterns.new(); g.add_child(lamps); lamps.setup(g)
	lamps.lay()

# ------------------------------------------------------------------ night and morning
func _process(dt: float) -> void:
	if run.later and cards.is_empty() and run.later.done():
		cards = run.cards(); if cards: run.think_spare()
		if cards.is_empty() and waiting: waiting = false; g.hud.announce("No new land", "Nothing fits here now", Color("ffe2a0")); g.begin_day(); return          # should no card ever find room, the day begins without one
		if cards and g.state != g.LAND: early = Choose.early(g, run.grow, cards)
	if waiting and cards and not g.hud.modal(): waiting = false; open()          # not over a menu: time stands still behind it
	if down and next.done(): down = false; landed()
	if g.state == g.NIGHT: splash(dt)
## New land is to be chosen now. The cards were made in the night; a run that is taken up in the morning needs some seconds for them.
func ask() -> void:
	if cards: await get_tree().process_frame; await get_tree().process_frame; open(); return          # the stores were filled in this frame
	waiting = true; run.think(); g.hud.announce("New land", "Scouts are out", Color("ffe2a0"))
func open() -> void:
	run.think_spare()
	Diary.offer(cards.map(func(c): return c.card)); choice = Choose.new(); choice.rises = true; g.add_child(choice); choice.setup(g, run.grow, cards, early); early = null; cards = []; piece = null
	choice.chosen.connect(func(card: String, mouth: int, turn: int, mirror: int): next = run.grow.add_later(card, mouth, turn, mirror)); choice.landed.connect(func(): down = true); choice.closed.connect(closed); choice.others.connect(others)
## He pays for three others: they lie ready (Reroll.can_land).
func others() -> void:
	if Reroll.can_land(run) and Reroll.land(run): var o := run.take_spare(); Diary.offer(o.map(func(c): return c.card)); choice.renew(o)
func landed() -> void:
	piece = run.take(next); next = null
	if not piece: choice.done(); return
	grown.add(piece, g.lanes); var h := wonders.heart(piece) if piece.also.is_empty() else eye_on(piece); var way: Vector3 = Vector3(h.x, 0, h.y) - choice.want.at; choice.want.at += Vector3(way.x, 0, way.z) * 0.5; choice.want.far += 8.0          # the eye follows the wave
func closed() -> void:
	choice = null
	if piece: g.land_lies(piece)
	else: g.begin_day()
## World and board know the new land now, and it begins to rise.
func taken(p: Grow.Piece) -> void:
	g.learn_land(); gates(); await get_tree().process_frame; raise(p)
func raise(p: Grow.Piece) -> void:
	wonders.take(p); shine_on(p); if not grown.busy: return
	for c: Node3D in wonders.get_child(-1).get_children():
		if c.name == &"Site": grown.pop(c, middle(c))          # on a table it would come up through the walls
		else: grown.come(c, middle(c), 5.0)
static func middle(n: Node3D) -> Vector2:
	var mm := (n as MultiMeshInstance3D).multimesh if n is MultiMeshInstance3D else null; if not mm or mm.instance_count == 0: return Vector2(n.position.x, n.position.z)
	var sum := Vector3.ZERO; for i in mm.instance_count: sum += mm.get_instance_transform(i).origin / mm.instance_count
	return Vector2(sum.x, sum.z)
## The old gate sinks, new ones come up with the wave. What stays keeps its order (Grow.join takes one out and puts the new ones at the end).
func gates() -> void:
	var old := []
	for i in range(g.gates.size() - 1, -1, -1):
		if g.w.land.spawn.any(func(v): var c := Hex.centre(v); return Vector2(g.gates[i].position.x, g.gates[i].position.z).distance_to(c) < 0.1): continue
		old.append(g.gates[i]); g.gates.remove_at(i); g.glow_lights.erase(g.gate_lamps[i]); g.gate_lamps[i].queue_free(); g.gate_lamps.remove_at(i)
	var n: int = g.gates.size(); g.gate_seen = -1; g.stage_new(); grown.gates(old, g.gates.slice(n)); for i in n: g.wake(i, g.awake(i))
## The same at once, without a show (tests and pictures).
func lay(p: Grow.Piece) -> void: grown.add(p, g.lanes); grown.finish_now(); g.learn_land(); g.stand_gates(); raise(p)
## The camera of the game waits over the old gate, with the new land before it: there the view of the choice glides to.
func home() -> void: var c := eye_on(piece); g.fly_to(Vector3(c.x, 0, c.y)); g.aim_camera(1.0)
## Where the new land begins; where roads were joined: the place where they meet.
static func eye_on(p: Grow.Piece) -> Vector2: return Hex.centre(p.land.spawn[0]) + Vector2(0, 8) if p.also and p.land.spawn else Hex.centre(p.closed) - Vector2(0, 6)
## The game ends or starts anew: nothing may be left on a thread.
func _exit_tree() -> void:
	if next: next.wait()
	grown.rest(); run.rest()

# ------------------------------------------------------------------ what the wonders give: a small sign for each (the numbers: Data.GIFTS, the rules: run.gd)
const SAY := {"oak": "Near the Golden Oak: strikes faster", "frost": "Near the ice: double damage, +1 reach"}
## A tower that gains by the land wears it: golden leaves drift round it near the oak, flakes near the ice.
static func wear(t: Tower) -> void:
	for k in ["oak", "frost"]:
		var n := t.get_node_or_null("Gift_" + k)
		if n and not t.gifts.has(k): n.queue_free()
		elif not n and t.gifts.has(k):
			var p := CPUParticles3D.new(); p.name = "Gift_" + k; var q := QuadMesh.new(); q.size = Vector2(0.13, 0.09) if k == "oak" else Vector2(0.08, 0.08); q.material = leaf(k); p.mesh = q; p.amount = 9; p.lifetime = 3.2; p.preprocess = 3.0; p.emission_shape = CPUParticles3D.EMISSION_SHAPE_RING; p.emission_ring_axis = Vector3.UP; p.emission_ring_height = 0.5; p.emission_ring_radius = 0.55 * t.wide(); p.emission_ring_inner_radius = 0.40 * t.wide()
			p.direction = Vector3.UP; p.spread = 30.0; p.initial_velocity_min = 0.10; p.initial_velocity_max = 0.25; p.gravity = Vector3(0, -0.12 if k == "oak" else -0.05, 0); p.orbit_velocity_min = 0.0; p.angle_max = 360.0; p.angular_velocity_max = 90.0; p.tangential_accel_min = 0.25; p.tangential_accel_max = 0.4
			var c := Curve.new(); c.add_point(Vector2(0, 0)); c.add_point(Vector2(0.2, 1)); c.add_point(Vector2(0.8, 1)); c.add_point(Vector2(1, 0)); p.scale_amount_curve = c; p.position = Vector3(0, maxf(t.top * 0.6, 0.8), 0); p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; t.add_child(p)
static var _leaf := {}
static func leaf(k: String) -> StandardMaterial3D:
	if not _leaf.has(k): var m := StandardMaterial3D.new(); m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED; m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES; m.billboard_keep_scale = true; m.albedo_color = Color(1.35, 0.86, 0.22) if k == "oak" else Color(0.75, 1.1, 1.4); _leaf[k] = m
	return _leaf[k]
## Between the kings the road lies in pale light by night: there they walk slower.
func shine_on(p: Grow.Piece) -> void:
	if not p in run.with("kings") or p.land.kings.size() < 2: return
	var c := (Hex.centre(p.land.kings[0][0]) + Hex.centre(p.land.kings[1][0])) / 2; g.lamp(Vector3(c.x, 3.0, c.y), Color(0.55, 0.70, 1.0), 4.5, 9.0)
## Whoever wades leaves rings on the water; before the kings a pale ring runs out from under the feet. So one sees who is slowed.
var _drip := 0.0
func splash(dt: float) -> void:
	_drip -= dt; if _drip > 0.0: return
	_drip = 0.13; var l: Array = g.foes.filter(func(f): return not f.dead and not f.air and not f.wet and run.pace_on(f.cell, f.d.get("float", false)) < 1.0); if l.is_empty(): return
	var f: Foe = l[randi() % l.size()]; var wet: bool = g.w.wades(f.cell); g.fx.ring(f.position + Vector3(0, 0.04, 0), Color(0.72, 0.90, 1.0, 0.55) if wet else Color(0.62, 0.74, 1.0, 0.50), 0.55 + 0.3 * f.d.size, 0.7)
## What the hand feels over a place that gives something: said after its name.
func about(v: Vector2i) -> String:
	var f: String = g.w.feat.get(v, "")
	if f == "portal": var i: int = g.w.land.spawn.find(v); return "Double gold from here" if i >= 0 and run.loot(i) > 1 else ""
	if f == "king" and run.with("kings"): return "Slows enemies"
	if f == "ice" and run.with("frost"): return "Frost towers nearby: stronger"
	if f == "oak": return "Towers nearby: faster"
	if f == "site": return Sites.about(g, v)
	if f == "tarn" and run.with("mana").any(func(p): return p.land.h.has(v)): return "+%d mana a dawn" % Data.GIFTS.mana.mana
	if f == "" and g.w.h.has(v) and g.w.wades(v): return "Slows enemies" if g.w.h[v] >= -1 else ""
	return ""

# ------------------------------------------------------------------ the curtain: a run begins behind a picture, not behind a black screen
## Read ahead while the title is open: models from the disk, and the first land of the run that may come.
static func foresee() -> void: Grown.prepare(); Run.foresee(); warm(); Painting.fetch("arrival")
## The shaders and models of the small blocks, once for the whole program: read in the night they made the horn stutter.
static var _warm := -1
static func warm() -> void:
	if _warm != -1: return
	if DisplayServer.get_name() == "headless": _warm = -2; LandBlock.warm(); return          # without a picture on this thread: two of them break the lists of that drawer (Grown.prepare)
	_warm = WorkerThreadPool.add_task(LandBlock.warm)
## Are they still being read? Then the game has to go on drawing: whoever only waits for such a thread waits for ever (Game.leave).
static func reading() -> bool: return _warm >= 0 and not WorkerThreadPool.is_task_completed(_warm)
static func hush() -> void: if _warm >= 0: WorkerThreadPool.wait_for_task_completion(_warm); _warm = -2
## The three large paintings (assets/art: victory, defeat, arrival) are read in the background before their moment comes, and let go after it: nothing stutters, and nobody carries them through a whole game.
class Painting:
	static var asked := {}
	## The one with the leader of today in it, if there is such a one (defeat_thane.jpg), else the Marshal's.
	static var foe := ""          ## the great foe who has just been slain (scripts/boss/great.gd): the victory over him is a painting of its own (victory_ash_wyrm.jpg)
	static func path(n: String) -> String:
		var over := "res://assets/art/victory_%s.jpg" % foe; if n == "victory" and foe and ResourceLoader.exists(over): return over
		var his := "res://assets/art/%s_%s.jpg" % [n, Commanders.now]; return his if ResourceLoader.exists(his) else "res://assets/art/%s.jpg" % n
	static func fetch(n: String) -> void: if not asked.has(path(n)) and DisplayServer.get_name() != "headless" and ResourceLoader.load_threaded_request(path(n)) == OK: asked[path(n)] = true
	static func take(n: String) -> Texture2D: return ResourceLoader.load_threaded_get(path(n)) if asked.erase(path(n)) else load(path(n))
	## The painting over the whole of its parent, whatever the shape of the screen: on a narrower one the sides fall away, on a wider one nearly all of the loss is at the bottom, never crowns, moon or the tip of the spear.
	static func hang(par: Control, n: String) -> TextureRect:
		var t := Sheet.new(); t.texture = take(n); foe = "" if n == "victory" else foe; t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED; t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; t.mouse_filter = Control.MOUSE_FILTER_IGNORE; t.set_anchors_preset(Control.PRESET_FULL_RECT); par.add_child(t); par.resized.connect(t.fit); t.fit(); return t
	class Sheet extends TextureRect:
		func fit() -> void: var s := get_parent_control().size; var over := maxf(0.0, s.x * 9.0 / 16.0 - s.y); offset_top = -over * 0.12; offset_bottom = over * 0.88
class Curtain extends CanvasLayer:
	var all := Control.new(); var view: TextureRect; var move: Tween; var clock := 0
	func _init() -> void: layer = 90; name = "Curtain"
	## It keeps its own time: the land behind it takes one long frame of a second and more to stand there, and that frame may not swallow the fading.
	func _process(_dt: float) -> void: var now := Time.get_ticks_usec(); var d := minf((now - clock) / 1e6, 0.04); clock = now; if move and move.is_valid(): move.custom_step(d)
	func own() -> Tween:
		if move: move.kill()
		move = create_tween(); move.pause(); clock = Time.get_ticks_usec(); return move
	## On the way into a valley the Marshal's column rides in, and a line below says what comes; back to the title the last picture sinks into golden mist. Then done is called.
	func fall(words: String, below: String, done: Callable) -> void:
		all.set_anchors_preset(Control.PRESET_FULL_RECT); add_child(all)
		if words != "": view = Painting.hang(all, "arrival"); mist([0.30, 0.78, 1.0], [Color("1a1230", 0), Color("1a1230", 0.66), Color("140d26", 0.86)], Vector2(0.42, 0.55), Vector2(0.72, 1.0))          # the words stand on the dark ground at the lower right, beside the column
		else:
			var im: Image = get_viewport().get_texture().get_image() if DisplayServer.get_name() != "headless" else null
			if im: var t := TextureRect.new(); im.resize(im.get_width() / 8, im.get_height() / 8, Image.INTERPOLATE_BILINEAR); im.resize(24, 14, Image.INTERPOLATE_LANCZOS); im.resize(192, 108, Image.INTERPOLATE_CUBIC); t.texture = ImageTexture.create_from_image(im); t.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t.set_anchors_preset(Control.PRESET_FULL_RECT); t.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR; all.add_child(t)
			mist([0.0, 0.5, 1.0], [Color("4a3f68", 0.80), Color("d3968a", 0.72), Color("40365a", 0.84)])
		var f := FontVariation.new(); f.base_font = load("res://assets/fonts/Alegreya.ttf"); f.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): 800}
		for k in [[words, 54, Color("fff1d0"), -76.0], [below, 24, Color("ffe0c4"), -44.0]]: var l := Label.new(); l.text = k[0]; l.add_theme_font_override("font", f); l.add_theme_font_size_override("font_size", k[1]); l.add_theme_color_override("font_color", k[2]); l.add_theme_color_override("font_shadow_color", Color(0.08, 0.04, 0.12, 0.8)); l.add_theme_constant_override("shadow_offset_y", 2); l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; l.vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM; l.set_anchors_preset(Control.PRESET_FULL_RECT); l.anchor_left = 0.55; l.anchor_right = 0.97; l.offset_bottom = k[3]; all.add_child(l)
		for c: Control in [all] + all.get_children(): c.mouse_filter = Control.MOUSE_FILTER_IGNORE
		all.modulate.a = 0.0; var tw := own(); tw.tween_property(all, "modulate:a", 1.0, 0.5 if view else 0.35); tw.tween_interval(0.05); tw.tween_callback(done)
	func mist(at: Array, colours: Array, from := Vector2(0.5, 0), to := Vector2(0.5, 1)) -> void:
		var m := TextureRect.new(); var gt := GradientTexture2D.new(); gt.fill_from = from; gt.fill_to = to; var gr := Gradient.new(); gr.offsets = at; gr.colors = colours; gt.gradient = gr; m.texture = gt; m.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; m.set_anchors_preset(Control.PRESET_FULL_RECT); all.add_child(m)
	## The new land lies there: the picture lifts, and one rides on through it, between the two kings.
	func lift() -> void:
		var tw := own(); tw.tween_interval(0.35 if view else 0.15); tw.tween_property(all, "modulate:a", 0.0, 1.1).set_ease(Tween.EASE_IN)
		if view: view.pivot_offset = view.size * Vector2(0.5, 0.38); tw.parallel().tween_property(view, "scale", Vector2.ONE * 1.14, 1.1).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
		tw.tween_callback(queue_free)
