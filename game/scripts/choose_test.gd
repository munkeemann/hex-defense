extends "res://scripts/game.gd"
## The land choice by itself, on land grown from a number. It is the real game with another beginning, so all of its light, ground and interface are the real ones.
##   godot --path game res://scenes/choose.tscn -- --play --seed=4 --adds=2        play it by hand
##   tools/choose.sh three,ghost,mouths,fork,mirror [WxH]                          pictures (out/hex_choose_*.png); --faces: the pictures on the small cards
##   tools/choose_smoke.sh                                                          real clicks and keys, no window
var own_land: Grow
var choice: Choose
var ready_cards: Array = []
var arg := {}
var task := -1

func _ready() -> void:
	Steady.begin()
	for a in OS.get_cmdline_user_args(): var p := a.trim_prefix("--").split("=", true, 1); arg[p[0]] = p[1] if p.size() > 1 else "1"
	if arg.has("shot"): RenderingServer.render_loop_enabled = false
	if arg.has("faces"): set_process(false); set_process_unhandled_input(false); RenderingServer.render_loop_enabled = false; add_child(load("res://scripts/land_faces.gd").new()); return
	seat(int(arg.get("seed", "4")), int(arg.get("adds", "0")), arg.get("with", ""))
	if arg.has("shot"): add_child(load("res://scripts/choose_shots.gd").new())
	elif arg.has("smoke"): add_child(load("res://scripts/choose_smoke.gd").new())
	else: open.call_deferred()
const GROWN := "res://scripts/grown.gd"        ## the drawing of grown land, if the game has it already: then the new land rises by itself
var drawn: GDScript = load(GROWN) if ResourceLoader.exists(GROWN) else null
## A run some days old: its home, and so many pieces that were added.
func seat(number: int, adds: int, with := "") -> void:
	own_land = (Roads3.new(number) if arg.has("three") else Grow.new(number)); if arg.get("goods", "") != "no": own_land.enrich()
	var pieces := []; var a := Time.get_ticks_msec()
	for i in adds:
		if own_land is Roads3: var r: Array = own_land.aim(arg.has("wait")); pieces.append(own_land.add(r[0], r[1], r[2], r[3])); continue          # --three: roads that are led together
		var c: String = with if with != "" and own_land.places(with, true).size() > 0 else own_land.offers()[0]; var q: Array = own_land.places(c)[0]; pieces.append(own_land.add(c, q[0], q[1], q[2])); if c == with: with = ""
	var more := {}; w = World.new(own_land.first.land); if drawn: drawn.note(more, own_land.first)
	for p in pieces:
		Grow.join(w, p); if drawn: drawn.note(more, p)
	print("LAND of seed %d with %d pieces: %d ms, %d mouths" % [number, adds, Time.get_ticks_msec() - a, own_land.mouths().size()])
	board = drawn.Ground.new() if drawn else Board.new(); add_child(board); board.setup(w); if drawn: board.road = lanes(w); scenery = drawn.new(); scenery.extra = more; w.land.notch = Vector2(Hex.centre(w.land.castle).x + 9.0, -900.0)
	marks = Marks.new(); add_child(marks); marks.setup(board)
	fx = Fx.new(); add_child(fx); sfx = Sfx.new(); sfx.quiet = arg.has("shot") or arg.has("smoke") or not arg.has("sound"); add_child(sfx)
	look = Vector3(w.land.look.x, 0, w.land.look.y); want = look; stage(); castle.rotation.y = Hex.dir_yaw(Hex.dir_to(w.land.castle, w.land.door)); fresh(); hud = Hud.new(); add_child(hud); hud.setup(self); hud.still = hud.still or arg.has("shot")
	for c in hud.root.get_children(): if c.name == "title": c.hide()
	state = BUILD; board.road = roads(); board.paving(); dawn_light(); hud.set_process(false)
## The paths the paving follows, by the world that is asked.
func lanes(x: World) -> Array:
	var l := []; for m in own_land.mouths(): l.append(Grow.way(x, own_land.milestones(m)))
	l.append([x.land.gate, x.land.door]); return l
func dawn_light() -> void: light.still = light.still or arg.has("shot"); light.vista = 0.0; light.morning = true; light.tilt = 0.0; light.day_part = float(arg.get("hour", "0.30")) / Daylight.EVE; light.day_want = light.day_part; set_night(0.0); aim_camera(1.0)
func open() -> void:
	if ready_cards.is_empty():
		var copy := own_land.clone(); var a := Time.get_ticks_msec(); task = WorkerThreadPool.add_task(func(): ready_cards = Choose.ready(copy))
		while not WorkerThreadPool.is_task_completed(task): await get_tree().process_frame
		WorkerThreadPool.wait_for_task_completion(task); print("CARDS ready after %d ms on a thread: %s, places %s" % [Time.get_ticks_msec() - a, ", ".join(ready_cards.map(func(c): return c.card)), ready_cards.map(func(c): return c.at.size())])
	if not arg.has("shot") or arg.has("larder") or arg.shot in ["speed", "cold"]: larder = Choose.early(self, own_land, ready_cards); while not larder.whole: await get_tree().process_frame
	if larder: print("EARLY: the three blocks in %d bits, longest %.1f ms, all %.0f ms" % [larder.ms.size(), larder.ms.max(), larder.ms.reduce(func(x, y): return x + y, 0.0)])
	begin()
var larder: Choose.Larder
var got: Grow.Piece
func begin() -> void:
	var a := Time.get_ticks_usec(); choice = Choose.new(); add_child(choice); choice.setup(self, own_land, ready_cards, larder); larder = null; print("OPEN: %.1f ms" % ((Time.get_ticks_usec() - a) / 1000.0))
	choice.chosen.connect(func(c, m, turn_, mir): var b := Time.get_ticks_usec(); got = own_land.add(c, m, turn_, mir); print("ADD: %.1f ms" % ((Time.get_ticks_usec() - b) / 1000.0)))
	choice.rises = drawn != null; choice.landed.connect(rise if drawn else lay_real)
## The same with grown.gd: the land rises out of the mist where the block has sunk into it; then the camera goes home.
func rise() -> void:
	var c := choice; scenery.risen.connect(func(_p): stand_gates(); c.done(), CONNECT_ONE_SHOT); scenery.add(got, lanes); ready_cards = []
func stand_gates() -> void:
	for x in gates: x.queue_free()
	for l in gate_lamps: glow_lights.erase(l); l.queue_free()
	gates.clear(); gate_lamps.clear(); stage_new()
## What the game has to do when the block has landed.
func lay_real() -> void:
	var a := Time.get_ticks_usec(); var old := w.land.spawn.find(got.closed); Grow.join(w, got); if old >= 0 and old < gates.size(): glow_lights.erase(gate_lamps[old]); gates[old].queue_free(); gates.remove_at(old); gate_lamps.remove_at(old)
	board.grow(); stage_new(); scenery.renew(); board.road = roads(); board.paving(); ready_cards = []; print("LAID: %.1f ms" % ((Time.get_ticks_usec() - a) / 1000.0))
