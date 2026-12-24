class_name Gamepad
extends CanvasLayer
## The whole game in two hands: a gamepad, above all that of the Steam Deck. What every button does stands in deck/controls.md.
## It has a pointer of its own that the right stick moves. The pointer is a mouse to the rest of the game: its events (device MINE) go through the same doors as real ones, so a card, a hexagon or a sign needs no second way in.
## Let go, the pointer settles on the button or in the middle of the ground under it; a short push goes one hexagon on. In windows and on the title it goes from button to button instead.
## The mouse (on the Deck: right trackpad and touch screen) takes over the moment it moves, and gives back the moment a button is pressed. On the Deck the signs on the screen stay with the pad's letters all the same (Gamepad.signs): there is no keyboard.
const MINE := 77
const DEAD := 0.18
const FAST := 1550.0             ## layout pixels a second with the stick all the way over
const HORN := 0.9; const DOWN := 0.7; const HOME := 0.4          ## seconds a button wants to be held: the horn, taking down, back to the castle
const BUTTONS := {JOY_BUTTON_A: "a", JOY_BUTTON_B: "b", JOY_BUTTON_X: "x", JOY_BUTTON_Y: "y", JOY_BUTTON_START: "menu", JOY_BUTTON_BACK: "view", JOY_BUTTON_LEFT_SHOULDER: "lb", JOY_BUTTON_RIGHT_SHOULDER: "rb", JOY_BUTTON_LEFT_STICK: "l3", JOY_BUTTON_RIGHT_STICK: "r3",
	JOY_BUTTON_DPAD_UP: "up", JOY_BUTTON_DPAD_DOWN: "down", JOY_BUTTON_DPAD_LEFT: "left", JOY_BUTTON_DPAD_RIGHT: "right", JOY_BUTTON_PADDLE1: "r4", JOY_BUTTON_PADDLE2: "l4", JOY_BUTTON_PADDLE3: "r5", JOY_BUTTON_PADDLE4: "l5"}
const GRIPS := {KEY_F6: "l4", KEY_F7: "l5", KEY_F8: "r4", KEY_F9: "r5"}          ## the four grips on the back, as Steam's layout (deck/) sends them
const WAYS := {"up": Vector2.UP, "down": Vector2.DOWN, "left": Vector2.LEFT, "right": Vector2.RIGHT}
static var on := false           ## the last order came from a pad. It outlives a new scene
static var shakes := true        ## the player's choice, in the pause menu
static var me: Gamepad
static var _deck := -1
var g: Node3D
var hud: Hud
var pos := Vector2.ZERO          ## the pointer, in the view's own pixels
var arrow := Pointer.new()
var held := {}                   ## button -> {device: true}: on a Deck one press can arrive twice
var axes := {}                   ## axis -> {device: value}
var device := 0                  ## the pad that shakes
var hold := {}                   ## the button that is being held: {b, t, need, do, over}
var again := 0.0                 ## until the held button or stick acts once more
var tilts := false               ## R3 is down: the right stick turns and tilts the view
var above := false               ## L4 is held: look down from above
var r3_at := -9999
var ground := Vector3.INF        ## the point of the land the pointer rests on; it stays there while the view still glides
var gesture := {}                ## one push of the right stick: where it began
var stepping := false            ## in a window the stick has gone one button on and is still pushed
var land_pos := Vector2.INF      ## where the pointer was before it went to the castle's orders
var lit: Button                  ## the button of the open window the pointer stands on
var lit_in: Control              ## and that window
var still_t := 0.0               ## so long the view has not moved
var eye_was := Transform3D.IDENTITY
var moved := 0.0; var moved_at := -9999; var jumped := -9999; var by_mouse := false
var before := Vector2.INF        ## where the pointer was when a window opened
var away := true                 ## the pointer waits outside the picture (land choice, a window); a new scene begins so, and hears of it in its first moment
var shook := -9999
var trail: Array = []            ## what it did, for padcheck.gd
var note := ""; var note_t := 0.0

static func deck() -> bool:
	if _deck < 0: _deck = int(load("res://scripts/deck.gd").here() if ResourceLoader.exists("res://scripts/deck.gd") else OS.get_environment("SteamDeck") == "1" or "--deck" in OS.get_cmdline_user_args())
	return _deck == 1
## Do the signs on the screen show the pad's letters?
static func signs() -> bool: return on or deck()
## The pad's letter in place of a key's. night: some mean something else then.
static func letter(k: String, night := false) -> String:
	return {"R": "X", "U": "Y", "Del": "X", "K": "X", "H": "X", "T": "X", "B": "X", "G": "L3", "Esc": "B", "Enter": "A", "L": "Y", "Q": "LB", "E": "RB", "X": "X", "F": "up", "V": "down", "Tab": "RB" if night else "sides", "1": "X" if night else "", "2": "Y" if night else "", "Space": "Y", "pick a": "left", "pick b": "right"}.get(k, "")
func setup(game: Node3D) -> void:
	g = game; hud = g.hud; me = self; layer = 100; process_mode = Node.PROCESS_MODE_ALWAYS; name = "Gamepad"; arrow.pad = self; arrow.set_anchors_preset(Control.PRESET_FULL_RECT); arrow.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(arrow)
	pos = hud.root.size * Vector2(0.5, 0.5); if deck() and not Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--shot") or a.begins_with("--smoke")): on = true
	show_arrow(); Input.joy_connection_changed.connect(gone)
func _exit_tree() -> void:
	if me == self: me = null
	if Input.joy_connection_changed.is_connected(gone): Input.joy_connection_changed.disconnect(gone)
func gone(dev: int, there: bool) -> void:
	if there: return
	for a in axes: axes[a].erase(dev)
	for b: String in held.keys(): if held[b].has(dev): button(b, dev, false)
## Steam's own menu lies over the game: whatever was held is let go.
func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and g: axes.clear(); hold = {}; for b: String in held.keys(): for dev in held[b].keys(): button(b, dev, false)

# ------------------------------------------------------------------ what arrives
func _input(e: InputEvent) -> void:
	if e is InputEventMouse:
		if e.device != MINE and (on or by_mouse): real_mouse(e)
	elif e is InputEventJoypadButton:
		get_viewport().set_input_as_handled(); if BUTTONS.has(e.button_index): device = e.device; button(BUTTONS[e.button_index], e.device, e.pressed)
	elif e is InputEventJoypadMotion:
		(axes.get_or_add(e.axis, {}) as Dictionary)[e.device] = e.axis_value
		if absf(e.axis_value) > 0.35: device = e.device; if not picking() and (not on or not by_mouse or hud.modal() or e.axis in [JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y]): wake()          # the left stick and the triggers only move the view: the trackpad keeps the pointer meanwhile
	elif e is InputEventKey and GRIPS.has(e.keycode): get_viewport().set_input_as_handled(); if not e.echo: button(GRIPS[e.keycode], 99, e.pressed)
	elif e is InputEventKey and e.pressed and not deck(): sleep()
func button(b: String, dev: int, down: bool) -> void:
	var l: Dictionary = held.get_or_add(b, {}); var was := not l.is_empty()
	if down: l[dev] = true
	else: l.erase(dev)
	if down and not was: wake(); press.call_deferred(b)          # deferred: what it sends as a mouse must not run inside this event
	elif not down and was and l.is_empty(): release.call_deferred(b)
## Whichever pad pushes furthest.
func axis(a: int) -> float:
	var o := 0.0; for v: float in axes.get(a, {}).values(): if absf(v) > absf(o): o = v
	return o
func stick(x: int, y: int) -> Vector2: var v := Vector2(axis(x), axis(y)); return v.normalized() * clampf((v.length() - DEAD) / (0.95 - DEAD), 0.0, 1.0)
func pull(a: int) -> float: return clampf((axis(a) - 0.08) / 0.85, 0.0, 1.0)
## The mouse while the pad was in use. A nudge of the table is no hand on the mouse; Steam hides an idle arrow by throwing it into a corner; a finger on the screen jumps and clicks.
func real_mouse(e: InputEventMouse) -> void:
	var t := Time.get_ticks_msec(); var way := get_viewport().get_final_transform().basis_xform(e.relative).length() if e is InputEventMouseMotion else 0.0          # in dots of the screen
	if way > (40.0 if deck() and t - slid_at > 250 else 160.0) and (not by_mouse or t - slid_at > 60): jumped = t          # out of rest a trackpad begins slowly; a finger is there at once
	if e is InputEventMouseMotion: slid_at = t
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and (e.device == -1 or t - jumped < (400 if not by_mouse else 150 if deck() else 0)) and playing() and e.pressed: get_viewport().set_input_as_handled(); lifted = true; to_mouse(); finger.call_deferred(e.position); return
	if e is InputEventMouseButton and e.button_index == MOUSE_BUTTON_LEFT and lifted and not e.pressed: get_viewport().set_input_as_handled(); lifted = false; return
	if by_mouse: return
	if e is InputEventMouseMotion:
		get_viewport().set_input_as_handled(); if jumped == t: return
		moved = way if t - moved_at > 300 else moved + way; moved_at = t; if moved < (3.0 if deck() else 14.0): return
		to_mouse(); if DisplayServer.get_name() != "headless": Input.warp_mouse(get_viewport().get_screen_transform() * pos)          # it goes on from where the pointer stood
	elif e.device == -1 or t - jumped < 400: to_mouse()          # a finger in a window
	elif e.button_index == MOUSE_BUTTON_LEFT: get_viewport().set_input_as_handled(); send.call_deferred(e.pressed)          # a click of the trackpad without a move: at the pointer
## A finger on the land with something in the hand: the first touch shows how it would stand there, the second on the same place gives the order. Everything else a finger touches is a click.
func finger(p: Vector2) -> void:
	move_to(p, true); if over() == null and g.tool != "":
		var v: Vector2i = g.anchor_for(g.under_mouse()); if v != touched: touched = v; return
	send(true); send(false)
var slid_at := -9999             ## when the mouse moved last
var lifted := false              ## the finger is still down: its going up is no news
var touched := Vector2i(-999, -999)
func to_mouse() -> void:
	by_mouse = true; moved = 0.0; hold = {}; gesture = {}; ground = Vector3.INF; before = Vector2.INF; land_pos = Vector2.INF; if not deck(): on = false; hud.new_signs()
	show_arrow()
## The keyboard has the word again.
func sleep() -> void:
	if not on: return
	on = false; hold = {}; gesture = {}; ground = Vector3.INF; hud.new_signs(); show_arrow()
func wake() -> void:
	if by_mouse or not on: if g.mouse.x > -900.0 and g.mouse != Vector2.ZERO: pos = g.mouse.clamp(Vector2.ZERO, hud.root.size)          # from where the arrow stood
	if by_mouse and hud.modal(): for q: Button in stops(): if q.get_global_rect().has_point(g.mouse): lit = q; lit_in = hud.window          # what the trackpad pointed at stays lit: A presses that
	var was := on; on = true; by_mouse = false; moved = 0.0; if was: show_arrow(); return
	Diary.say("pad"); hud.new_signs(); show_arrow()
func show_arrow() -> void:
	if DisplayServer.get_name() == "headless": return
	var m := Input.MOUSE_MODE_HIDDEN if on and not by_mouse else Input.MOUSE_MODE_VISIBLE; if Input.mouse_mode != m: Input.mouse_mode = m

# ------------------------------------------------------------------ the pointer
## Straight into the view, in its own pixels (Input.parse_input_event would want those of the window).
func move_to(p: Vector2, really := false) -> void:
	if p.distance_squared_to(pos) < 0.0004 and not really: return
	var e := InputEventMouseMotion.new(); e.device = MINE; e.relative = p - pos; pos = p; e.position = p; e.global_position = p; get_viewport().push_input(e, true)
func send(down: bool) -> void:
	var e := InputEventMouseButton.new(); e.device = MINE; e.button_index = MOUSE_BUTTON_LEFT; e.button_mask = MOUSE_BUTTON_MASK_LEFT if down else 0; e.pressed = down; e.position = pos; e.global_position = pos; get_viewport().push_input(e, true)
func over() -> Control: return get_viewport().gui_get_hovered_control()
func picking() -> bool: return g.growth != null and is_instance_valid(g.growth.choice)          ## new land is being chosen: choose.gd reads the pad itself
func playing() -> bool: return g.state in [g.BUILD, g.NIGHT, g.DUSK, g.DAWN] and not hud.modal() and not picking()
func _process(dt: float) -> void:
	dt = minf(dt / maxf(Engine.time_scale, 0.001), 0.1); note_t -= dt; arrow.queue_redraw()
	if not on: return
	holding(dt)
	if hud.modal(): window(dt); return
	stepping = false; lit = null; lit_in = null; if not playing(): if not away: away = true; move_to(Vector2(-200, -200)); pos = hud.root.size / 2
	if not playing(): return
	if away and not by_mouse: away = false; ground = Vector3.INF; move_to(land_pos if land_pos != Vector2.INF else before if before != Vector2.INF else pos, true); land_pos = Vector2.INF; before = Vector2.INF
	view(dt); if by_mouse: return
	var s := stick(JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y)
	if tilts: if s != Vector2.ZERO: g.tilt_view(Vector2(-s.x * 430.0, s.y * 300.0) * dt); return
	if s != Vector2.ZERO: point(s, dt)
	elif gesture: let_go()
	else: settle(dt)
func point(s: Vector2, dt: float) -> void:
	if gesture.is_empty(): gesture = {"at": pos, "v": g.hover, "s": s, "t": 0.0, "land": over() == null}; land_pos = Vector2.INF; hud.unsay()
	gesture.t += dt; if s.length() > gesture.s.length() * 0.9: gesture.s = s
	ground = Vector3.INF; var q := over(); var slow := 0.55 if q is Button else 1.0; var p := pos + s.normalized() * pow(s.length(), 1.8) * FAST * slow * dt; var edge := p.clamp(Vector2(4, 4), hud.root.size - Vector2(4, 4)); move_to(edge)
	if p != edge: var d := (p - edge) / maxf(dt * FAST, 0.001); g.want += Basis(Vector3.UP, g.yaw) * Vector3(d.x, 0, d.y) * dt * g.zoom * 0.6          # against the edge of the picture: the view goes along
## The stick is back: a short push that has not left its hexagon means the next one.
func let_go() -> void:
	var q := gesture; gesture = {}
	if q.t < 0.22 and q.land and over() == null and g.w.h.has(q.v) and g.hover == q.v:
		var from := rest_of(q.v); var a: Vector2 = g.cam.unproject_position(from); var best := -INF
		for n: Vector2 in Hex.DIRS:
			var p := lay(Vector2(from.x, from.z) + n * Hex.S3); var d: Vector2 = (g.cam.unproject_position(p) - a).normalized(); if d.dot(q.s) > best: best = d.dot(q.s); ground = p
func lay(p: Vector2) -> Vector3: return Vector3(p.x, maxf(g.board.y_of(Hex.at(p.x, p.y)), Hex.WATER), p.y)
## The middle of what is under the hand: of one hexagon, or of all the ground of the tower in it.
func rest_of(v: Vector2i) -> Vector3:
	var on_: Array[Vector2i] = [v]; if Data.TOWERS.has(g.tool): on_ = Hex.stand(Data.shape(g.tool), v, g.side)
	elif g.tool == "" and g.tower_at(v): on_ = g.tower_at(v).foot
	return lay(Hex.middle(on_))
func settle(dt: float) -> void:
	var eye: Transform3D = g.cam.global_transform; still_t = still_t + dt if eye.origin.distance_squared_to(eye_was.origin) < 0.00004 and eye.basis.z.distance_squared_to(eye_was.basis.z) < 0.000001 else 0.0; eye_was = eye
	var q := over(); var to := pos
	if q is Button: to = q.get_global_rect().get_center() if land_pos != Vector2.INF or q.size.x < 190.0 and q.size.y < 90.0 else pos
	elif q == null:
		if ground == Vector3.INF and still_t > 0.06 and g.w.h.has(g.hover): ground = rest_of(g.hover)
		if ground != Vector3.INF and not g.cam.is_position_behind(ground): to = g.cam.unproject_position(ground); if not Rect2(Vector2.ZERO, hud.root.size).has_point(to): ground = Vector3.INF; to = pos
	var p := pos.lerp(to, 1.0 - exp(-dt * 16.0)); move_to(to if p.distance_to(to) < 0.4 else p)
## Something new in the hand, another turn: its middle lies elsewhere.
func loosen() -> void: ground = Vector3.INF; touched = g.NOWHERE
func to_land() -> void:
	if land_pos != Vector2.INF: move_to(land_pos); land_pos = Vector2.INF
	elif over() != null: move_to(hud.root.size * Vector2(0.5, 0.45))
	loosen()

# ------------------------------------------------------------------ the view
func view(dt: float) -> void:
	var m := stick(JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y); if m != Vector2.ZERO: ground = Vector3.INF; m *= m.length(); g.want += Basis(Vector3.UP, g.yaw) * Vector3(m.x, 0, m.y * 1.15) * dt * g.zoom * 0.85
	var z := pull(JOY_AXIS_TRIGGER_LEFT) - pull(JOY_AXIS_TRIGGER_RIGHT); if z != 0.0: g.want_zoom = clampf(g.want_zoom * exp(z * dt * 1.25), 10.0, g.farthest())

# ------------------------------------------------------------------ the buttons
func press(b: String) -> void:
	trail.append(b); hold = {}; again = 0.35
	if hud.modal(): in_window(b); return
	if picking():
		if b == "menu": hud.menu() 
		elif b == "view": hud.help()
		return
	match b:
		"menu": hud.menu(); return
		"view": hud.help(); return
		"l3": start(b, HOME, func(): g.fly_to(g.home_view())); return
		"l4": above = true; return
		"l5": g.fly_to(g.home_view()); return
		"r5": seek(); return
		"r3": var t := Time.get_ticks_msec(); var twice := t - r3_at < 380; r3_at = t; if playing(): tilts = true; g.swing(true, twice); if twice: tilts = false
		"a":
			if playing() and over() == hud.horn: start(b, HORN, func(): g.start_night(), hud.horn)          # pointed at or not: nobody ends the day with one press
			elif playing() and not refused(): send(true)
		"b": back()
	if g.state == g.NIGHT or g.state == g.DUSK and b in ["lb", "rb"]: by_night(b)          # the speed of the night can be chosen while it falls, as with the key
	elif g.state == g.BUILD: by_day(b)
func by_night(b: String) -> void:
	match b:
		"x": take(Commanders.powers()[0])
		"y": take(Commanders.powers()[1])
		"rb": hud.cycle_speed()
		"lb": hud.cycle_speed(-1)
	if b in ["x", "y"] and Data.POWERS.has(g.tool): aim()
## The pointer goes where the power in the hand does most, if that place can be seen. If there is none it stays.
func aim() -> void:
	var from := pos; var box := Rect2(Vector2.ZERO, hud.root.size).grow(-8.0)
	for v: Vector2i in best_for(g.tool):
		var to := rest_of(v); if g.cam.is_position_behind(to): continue
		var p: Vector2 = g.cam.unproject_position(to); if not box.has_point(p): continue
		move_to(p); if over() == null and g.under_mouse() == v: ground = to; return          # a card may lie over it, or a ridge before it
	move_to(from)
## Hexagons of the road, the best first. Starfall: where most of them stand, on it and around it. The Wall of Light and the keg: two steps before the one who is nearest to the castle.
func best_for(id: String) -> Array:
	var l: Array = g.foes.filter(func(f): return not f.dead and not f.hidden and not (f.air and id != "star")); l.sort_custom(func(a, b): return a.progress() < b.progress())          # it does not give away whom nobody sees, and nothing on the road stops a flyer
	if id == "frenzy": return Thane.best(g)
	if id in ["barrier", "keg"]: return l.filter(func(f): return f.i + 2 < f.path.size()).map(func(f): return f.path[f.i + 2]).filter(func(v): return g.why_not_power(id, v) == "" and not g.walls.has(v))
	var road: Dictionary = g.roads_tonight(); var n := {}; for f: Foe in l: for d in 7: var v := f.cell if d == 6 else Hex.next(f.cell, d); if road.has(v) or f.air and g.w.h.has(v): n[v] = n.get(v, 0) + 1
	var out := n.keys(); var at := {}; for i in out.size(): at[out[i]] = i          # as many in two places: those nearer to the castle, who came first
	out.sort_custom(func(a, b): return n[a] > n[b] if n[a] != n[b] else at[a] < at[b]); return out
func by_day(b: String) -> void:
	var some: bool = Data.TOWERS.has(g.tool)
	match b:
		"lb": cycle(-1)
		"rb": cycle(1)
		"up": take("raise")
		"down": take("lower")
		"left", "right" when Choices.open(g, g.towers.get(g.picked)): hud.pick_now("a" if b == "left" else "b")          # the two cards lie side by side, as the two sides of the cross
		"left": tier(-1)
		"right": tier(1)
		"r4": if some: g.turn_tool(1); loosen()
		"x":
			if hud.offered(): hud.trader(hud.offer["for"][0]); return          # the refusal has just named him: his window, at the row of what is missing
			if some: g.turn_tool(1); loosen()
			elif g.tool != "": pass
			elif g.towers.has(g.picked) or g.works.has(g.picked): start(b, DOWN, func(): hud.ask_t = 1.0; hud.take_down(), hud.down_b)
			else: orders()
		"y":
			if g.towers.has(g.picked): hud.ask_pick()
			else: start(b, HORN, func(): g.start_night(), hud.horn)
func release(b: String) -> void:
	if hold and hold.b == b:
		var was := hold; hold = {}
		match b:
			"l3": seek()
			"y": say("Hold Y: sound the horn")
			"a": say("Hold A: sound the horn")
			"x": say("Hold X: take down")
	match b:
		"a": if not hud.modal() and not picking(): send(false)
		"r3": tilts = false; g.swing(false); loosen()
		"l4": above = false
func start(b: String, need: float, what: Callable, over_: Control = null) -> void: hold = {"b": b, "t": 0.0, "need": need, "do": what, "over": over_}; if over_ == hud.horn: hud.horn_pops()
func holding(dt: float) -> void:
	if hold:
		hold.t += dt; if hold.t >= hold.need: var f: Callable = hold.do; hold = {}; trail.append("held"); f.call()
	elif down("x") and g.state == g.BUILD and Data.TOWERS.has(g.tool) and not hud.modal(): again -= dt; if again <= 0.0: again = 0.24; g.turn_tool(1); loosen()
func down(b: String) -> bool: return not (held.get(b, {}) as Dictionary).is_empty()
func say(t: String) -> void: note = t; note_t = 2.4
func seek() -> void:
	loosen(); if g.state == g.NIGHT: g.next_band() 
	else: g.next_gate()
func take(id: String) -> void: if hud.cards.has(id): to_land(); hud.take(id); loosen()
func back() -> void:
	if g.tool != "": g.hold("")
	elif land_pos != Vector2.INF: hud.unsay(); to_land()
	elif g.picked != g.NOWHERE: g.pick(g.NOWHERE)
## A on an order that cannot be given: why not. (A button that is asleep hears no click.)
func refused() -> bool:
	var q := over() as Button; if q == null or not q.disabled: return false
	if q == hud.rank_b: g.raise_rank()
	elif q == hud.hire_b: g.hire()
	elif q in hud.pick_b.values(): g.upgrade(g.towers[g.picked], q.get_meta("pick"))
	else: g.sfx.play("click", -10, 0.6)
	return true
## LB and RB: every tower of the open tiers and every workplace, one after the other. Those nobody can pay for today are left out.
func cycle(by: int) -> void:
	g.catch_up(); var l: Array = []; for t in range(1, g.rank + 1): l.append_array(Hud.tower_ids(t))
	l.append_array(Data.WORK_IDS); var i := l.find(g.tool); if i < 0: i = l.find(last) - by if last in l else (-1 if by > 0 else 0)
	for k in l.size():
		i = posmod(i + by, l.size()); var id: String = l[i]; if hud.refusal(id) != "" or not hud.cards.has(id): continue
		if id == g.tool: return
		last = id; if Data.TOWERS.has(id): hud.show_tier(Data.tier(id))
		to_land(); hud.take(id); loosen(); return
	if g.workers > 0: hud.wants = g.cost_of("farm")
	hud.nudge(hud.refusal(l[0] if g.workers <= 0 else "farm")); g.sfx.play("click", -10, 0.6)
var last := ""                   ## what LB and RB had in the hand last
func tier(by: int) -> void:
	var had: bool = Data.TOWERS.has(g.tool); hud.next_tier(by); if not had: return
	var l := Hud.tower_ids(hud.tier).filter(func(id): return hud.refusal(id) == ""); if l: last = l[0]; to_land(); hud.take(l[0]); loosen()
	else: g.hold("")
## X with empty hands: the orders of the castle, one after the other. A gives them.
func orders() -> void:
	var l := [hud.rank_b, hud.hire_b, hud.trade_b, hud.tree_b].filter(func(q): return q.visible); if l.is_empty(): return
	var i := l.find(over()); if land_pos == Vector2.INF: land_pos = pos
	move_to((l[(i + 1) % l.size()] as Control).get_global_rect().get_center()); g.sfx.play("click", -14, 1.2)

# ------------------------------------------------------------------ windows: from button to button
func stops() -> Array: return hud.window.find_children("*", "Button", true, false).filter(func(q): return q.is_visible_in_tree() and not q.disabled) if hud.modal() else []
func window(dt: float) -> void:
	tilts = false; var l := stops(); if by_mouse or l.is_empty(): return
	if lit_in != hud.window: lit_in = hud.window; lit = null; again = 0.35
	if not away: before = pos
	if not is_instance_valid(lit) or not lit in l: lit = hud.first_b if is_instance_valid(hud.first_b) and hud.first_b in l else hud.main_b if is_instance_valid(hud.main_b) and hud.main_b in l else l[0]
	var s := stick(JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y); if s.length() < 0.5: s = stick(JOY_AXIS_RIGHT_X, JOY_AXIS_RIGHT_Y)
	for d: String in WAYS: if down(d): s = WAYS[d]
	gesture = {}; if s.length() < 0.5: stepping = false
	else: again -= dt; if again <= 0.0 or not stepping: again = 0.15 if stepping else 0.34; stepping = true; step(s)
	away = true; move_to(lit.get_global_rect().get_center())
func step(s: Vector2) -> void:
	s = Vector2(signf(s.x), 0.0) if absf(s.x) > absf(s.y) else Vector2(0.0, signf(s.y))          # a thumb never pushes quite straight
	var here := lit.get_global_rect(); var best: Button = null; var least := INF
	for q: Button in stops():
		if q == lit: continue
		var there := q.get_global_rect(); var d := there.get_center() - here.get_center(); var along := d.dot(s); if along < 6.0: continue
		var aside := absf(d.dot(s.orthogonal())); var ahead := aside < (here.size + there.size).dot(s.orthogonal().abs()) * 0.5          # it lies straight ahead, however wide the two are: then it comes first
		var far := along + aside * (0.01 if ahead else 2.2); if far < least: least = far; best = q
	if best: lit = best; g.sfx.play("click", -18, 1.3)
func in_window(b: String) -> void:
	match b:
		"a":
			if by_mouse or not is_instance_valid(lit): window(0.0)
			if is_instance_valid(lit) and lit in stops(): lit.pressed.emit()
		"b", "menu": if g.state != g.OVER and (g.state != g.TITLE or hud.helping): hud.resume()
		"view": if hud.helping: hud.resume() 
		else: hud.help()

# ------------------------------------------------------------------ in the hands
## Short and rare: a tower stands, the castle is struck.
func shake(weak: float, strong: float, secs: float) -> void:
	var t := Time.get_ticks_msec(); if not on or not shakes or t - shook < 450: return
	shook = t; trail.append("shake"); Input.start_joy_vibration(device, weak, strong, secs)

# ------------------------------------------------------------------ what one sees
## The pointer, the golden frame round the button of a window, and how far a held button is.
class Pointer extends Control:
	var pad: Gamepad
	func _draw() -> void:
		if not Gamepad.on or not pad.hud: return
		if pad.hold and pad.hold.t > 0.08:
			var k: float = clampf(pad.hold.t / pad.hold.need, 0.0, 1.0); var c: Control = pad.hold.over
			if is_instance_valid(c) and c.is_visible_in_tree():
				var r := c.get_global_rect().grow_individual(-9, -7, -9, -9); draw_rect(Rect2(r.position, Vector2(r.size.x * k, r.size.y)), Color(1.0, 0.86, 0.45, 0.45)); draw_line(r.position + Vector2(r.size.x * k, 0), r.position + Vector2(r.size.x * k, r.size.y), Color(1, 0.98, 0.85), 4.0)
			elif pad.playing(): draw_arc(pad.pos + Vector2(8, 10), 27.0, -PI / 2, -PI / 2 + TAU * k, 40, Color("ffd169"), 5.0, true)
		if pad.by_mouse: return
		if pad.hud.modal():
			if is_instance_valid(pad.lit): var r := pad.lit.get_global_rect().grow(5.0 + 1.5 * sin(Time.get_ticks_msec() * 0.006)); var s := StyleBoxFlat.new(); s.draw_center = false; s.set_border_width_all(4); s.border_color = Color("ffe08a"); s.set_corner_radius_all(12); s.shadow_color = Color(1, 0.8, 0.3, 0.35); s.shadow_size = 9; draw_style_box(s, r)
			return
		if not pad.playing() or pad.tilts or pad.g.state in [pad.g.DUSK, pad.g.DAWN]: return
		var tip := PackedVector2Array(); for q in [Vector2(0, 0), Vector2(0, 30), Vector2(7.5, 23), Vector2(12.5, 34), Vector2(18, 31.5), Vector2(13, 21), Vector2(22, 20.5)]: tip.append(pad.pos + q)
		var rim := tip.duplicate(); rim.append(tip[0]); var low := PackedVector2Array(); for q in rim: low.append(q + Vector2(1, 3))
		draw_polyline(low, Color(0.02, 0.03, 0.09, 0.5), 7.0, true); draw_polyline(rim, Color("241405"), 6.0, true); draw_polygon(tip, PackedColorArray([Color("fff3cf"), Color("ffd169"), Color("ffd169"), Color("ffc24d"), Color("ffc24d"), Color("ffe19a"), Color("fff0c0")]))

## One button of the pad as it is printed on the machine: A B X Y in their colours, LB, L3, a cross with the side that counts.
class Sign extends Control:
	const FACE := {"A": Color("8fe07a"), "B": Color("ff8a78"), "X": Color("7cc4ff"), "Y": Color("ffd75e")}
	var what := ""; var font: Font
	static func of(w: String, f: Font) -> Sign: var s := Sign.new(); s.what = w; s.font = f; s.mouse_filter = Control.MOUSE_FILTER_IGNORE; s.custom_minimum_size = Vector2(30 if FACE.has(w) or w in ["up", "down", "left", "right", "sides", "cross", "ends"] else 42, 30); s.size = s.custom_minimum_size; s.size_flags_vertical = Control.SIZE_SHRINK_CENTER; return s
	func _draw() -> void:
		var c := size / 2; var dark := Color("121a30"); var rim := Color("c9d2ea")
		if FACE.has(what): draw_circle(c, 15.0, Color(0.02, 0.03, 0.09, 0.9), true, -1.0, true); draw_circle(c, 13.6, dark, true, -1.0, true); draw_arc(c, 13.6, 0, TAU, 40, FACE[what], 2.2, true); word(what, c, 21, FACE[what]); return
		if what in ["up", "down", "left", "right", "sides", "cross", "ends"]:
			var arms := {"up": Vector2.UP, "down": Vector2.DOWN, "left": Vector2.LEFT, "right": Vector2.RIGHT}
			for grow_ in [2.5, 0.0]: for d in arms.values(): draw_rect(Rect2(c + d * 8.5 - Vector2(5, 5), Vector2(10, 10)).grow(grow_), Color(0.02, 0.03, 0.09, 0.9) if grow_ > 0 else Color("4a5674")); draw_rect(Rect2(c - Vector2(5, 5), Vector2(10, 10)), Color("4a5674"))
			for k: String in arms: if what == k or what == "cross" or what == "sides" and k in ["left", "right"] or what == "ends" and k in ["up", "down"]: var d: Vector2 = arms[k]; var n := d.orthogonal(); draw_rect(Rect2(c + d * 8.5 - Vector2(5, 5), Vector2(10, 10)), Color("ffd169")); draw_colored_polygon(PackedVector2Array([c + d * 12.5, c + d * 6 + n * 4, c + d * 6 - n * 4]), dark)
			return
		var b := StyleBoxFlat.new(); b.bg_color = dark; b.border_color = rim; b.set_border_width_all(2); b.set_corner_radius_all(14 if what in ["L3", "R3"] else 7); b.shadow_color = Color(0.02, 0.03, 0.09, 0.7); b.shadow_size = 2; draw_style_box(b, Rect2(Vector2(1, c.y - 13), Vector2(size.x - 2, 26)))
		if what == "menu": for y in [-5, 0, 5]: draw_line(c + Vector2(-8, y), c + Vector2(8, y), rim, 2.4)
		elif what == "view": draw_rect(Rect2(c + Vector2(-9, -7), Vector2(11, 9)), rim, false, 2.0); draw_rect(Rect2(c + Vector2(-2, -2), Vector2(11, 9)), rim)
		else: word(what, c, 18, Color("f2f5ff"))
	func word(t: String, c: Vector2, px: int, ink: Color) -> void: draw_string(font, c + Vector2(-30, font.get_ascent(px) * 0.5 - font.get_descent(px) * 0.5 - 0.5), t, HORIZONTAL_ALIGNMENT_CENTER, 60, px, ink)
