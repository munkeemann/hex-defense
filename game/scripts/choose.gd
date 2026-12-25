class_name Choose
extends CanvasLayer
## The morning when the player adds land. The camera glides to the open mouth of the valley, three pieces of land float before it as real blocks (land_block.gd), each above its card.
## Point at a card: its shape appears on the spot where it would lie (land_ghost.gd). Click: it is chosen, and from then on the land shows this one and no other. The one gold button wants to be held for half a second, for there is no way back.
## Nothing here changes the game; it only says what was chosen.
##     var c := Choose.new(); add_child(c); c.setup(self, grow, ready_cards)          ready_cards = Choose.ready(grow.clone()), made on a thread during the night: then nothing waits here
##     and right after that, still in the night: early = Choose.early(self, grow, ready_cards); later c.setup(self, grow, ready_cards, early): the three blocks are then laid beforehand, one small bit a frame
##     c.chosen: the button was pressed; work the new land out now (Grow.add).   c.landed: the block lies on its place; lay the real land now.   c.closed: the camera is back, all is gone.
signal chosen(card: String, mouth: int, turn: int, mirror: int)
signal landed
signal closed
signal others
const ROLE := {"room": ["Open land", Color("a6dc8c")], "strong": ["Strong place", Color("9cc6ff")], "riches": ["Riches", Color("ffc876")], "wonder": ["Wonder", Color("d3b0ff")], "fork": ["Two roads", Color("ff9c86")], "bend": ["Bends north", Color("ffd98a")], "join": ["Joins 2 roads", Color("ffd23f")]}
static var CARD := Vector2(404, 214); const GAP := 20.0          ## on a small screen wider (setup): its words are larger there
const SUN := 1.0           ## how much of the day's light is spent while one chooses: the sun stands in the notch, as on the picture of the first level. It glides back afterwards
const RIPE := 0.45; const HOLD := 0.5          ## seconds until the gold button wakes after a click, and how long it wants to be held
const FIRST := 0.40; const NEXT := 0.107          ## how far the camera has come when the first block begins to put itself together, and how much later the next one (0.16 seconds)
const LEAN := 41.0; const AWAY := 56.0; const WIDE := 40.0          ## the camera of the choice: degrees down, how far, its lens
var g: Node3D
var hud: Hud
var grow
var cards: Array = []
var at: Array[int] = [0, 0, 0]          ## which of its places each card shows (index in card.at)
var mouths: Array = []                  ## open mouths that at least one card fits, west to east
var mouth := 0
var hot := -1                           ## the card under the mouse
var pick := -1                          ## the card that was clicked
var around := false                     ## looking round first
var busy := true                        ## gliding, or on the way out: no orders
var still := false
var root := Control.new()
var above := CanvasLayer.new(); var desk := Control.new()          ## the game's menu, for whoever wants to leave now, lies over all this
var faces: Array[Control] = []
var blocks: Array = [null, null, null]
var fresh: Array = [null, null, null]   ## a block that is still being laid; it takes the old one's place when it is whole
var met: Array = [false, false, false]  ## has this one put itself together already? Only the first block over a card does; one that was turned is simply there
var hang: Array = []                    ## where each block is now: [x, y on the screen, how wide, how far from the eye]
var ghost := LandGhost.new()
var eye := Camera3D.new()
var rig := {"at": Vector3.ZERO, "yaw": 0.0, "lean": LEAN, "far": AWAY}
var want := {}
var veil := MeshInstance3D.new()        ## a sheet of morning mist between the valley and the blocks: it sets them apart
var from: Transform3D                   ## where the game's camera stands: the glide starts and ends there
var from_fov := 40.0
var glide := 0.0
var t := 0.0
var add_b: Button; var look_b: Button; var turn_b: Button; var turn_a: Button; var flip_b: Button; var other_b: Button; var others_b: Button; var tools: Control; var head: Control; var bar: Control
var title: Label; var under: Label
var pad := false                        ## a gamepad gave the last order: the buttons then show its letters
var keys: Array = []                    ## [label, on the keyboard, on the pad]
var stepped := 0.0                      ## the stick goes from card to card: until the next step
var pins: Array[Control] = []; var gate_pins: Array[Control] = []; var site_pin: Control = null; var site_at := Vector3.ZERO
var drag := false; var swing := false; var shown := -2; var laid_ms: Array = []
var fly := -1; var fly_t := 0.0; var fly_from := Transform3D.IDENTITY
var _faces_small: Array[Control] = []
var ripe := 0.0; var held := 0.0; var down := false; var sure := false          ## the gold button: awake, how far it is filled, is it pressed, is it done
var fill_: Control; var nag := 0.0; var flash := 0.0
var larder: Larder                      ## blocks laid in the night
var env: Environment; var lamp := DirectionalLight3D.new(); var was_morning := false
var veiled := 1.0
var lifted := 0.0                       ## the land rises: the dusk below goes, the gold draws up to the sky and stays until the camera is home
var sun_was := 0.0
var rises := false                      ## true: the game lets the land rise by itself. The block then only sinks into the mist at its place, and the camera stays until the game calls done()
var tips: Array = [[], [], []]          ## [where on the card, what the sign there means]
var tip: PanelContainer; var tip_l: Label

## On a thread: three cards with every place they fit and the new road there. One Grow belongs to one thread, so hand over a clone.
static func ready(own) -> Array:
	LandBlock.warm(); var o: Array = own.prepare(true)
	for c in o:
		for d in c.at:
			if not d.has("roads"): d.roads = roads_of(own, d)
			var v := view(own.gates[d.mouth]); var s := LandGhost.hiding(d.piece, d.roads, eye_of(v)); d.hidden = s.gates * 8.0 + s.road * 6.0; d.facing = LandBlock.best_side(d.piece, v.yaw, deg_to_rad(LEAN))
	return o
## Lays the three blocks beforehand and draws them once where nobody looks. Costs a few milliseconds a frame for some seconds, so call it in the night. Free it yourself if the choice never comes.
static func early(game: Node3D, own, ready_cards: Array) -> Larder: var l := Larder.new(); game.add_child(l); l.start(game, own, ready_cards, first_places(own, ready_cards)); return l
## [the mouth, which place of each card]: what the choice shows first.
static func first_places(_own, l: Array) -> Array:
	if _own is Roads3: return _own.first_places(l)          # there one road is to come nearer to the other
	var best := -1; var low := INF
	for c in l: for d in c.at: if d.get("hidden", 0.0) + absf(d.turn) * 0.02 + (0.0 if c == l[0] else 0.5) < low: low = d.get("hidden", 0.0) + absf(d.turn) * 0.02 + (0.0 if c == l[0] else 0.5); best = d.mouth
	var m: int = l[0].at[0].mouth if best < 0 else best; return [m, l.map(func(c): return first_in(c, m, 0, c.at[0].mirror))]
static func first_in(c: Dictionary, m: int, turn_: int, mirror: int) -> int:
	var best := -1; var low := INF
	for k in c.at.size(): var d: Dictionary = c.at[k]; var far: float = absf(d.turn - turn_) + (0.0 if d.mirror == mirror else 9.0) + 4.0 * d.get("hidden", 0.0); if d.mouth == m and far < low: low = far; best = k
	return best
static func roads_of(own, d: Dictionary) -> Array:
	var k = own.clone(); var p = k.add(d.card, d.mouth, d.turn, d.mirror); return p.gates.map(func(i): return Array(k.gates[i].tail[0]).map(func(v): return Grow.cell_of(v)))
func setup(game: Node3D, own, ready_cards: Array, early_: Larder = null) -> void:
	g = game; hud = g.hud; g.dragging = false; pad = Gamepad.signs(); CARD.x = 462.0 if Hud.small else 404.0; grow = own; cards = ready_cards; layer = 6; still = hud.still; ghost.still = still
	var all := {}; for c in cards: for d in c.at: all[d.mouth] = true
	mouths = all.keys(); mouths.sort_custom(func(a, b): return grow.gates[a].x < grow.gates[b].x); var first := first_places(own, cards); mouth = first[0]
	larder = early_; for i in 3: at[i] = first[1][i]
	ghost.knock.connect(func(x: float): if fly < 0: g.sfx.play("portal" if x >= 1.0 else "stick", -9 if x >= 1.0 else -19, 1.0 if x >= 1.0 else 1.0 + x * 0.7))
	g.add_child(ghost); g.add_child(eye); eye.near = 1.0; eye.far = 700.0; from = g.cam.global_transform; from_fov = g.cam.fov; eye.global_transform = from; eye.fov = from_fov; eye.make_current()
	var q := QuadMesh.new(); q.size = Vector2(80, 60); veil.mesh = q; var vm := ShaderMaterial.new(); vm.shader = load("res://shaders/veil.gdshader"); vm.render_priority = 10; veil.material_override = vm; veil.position.z = -32.0; veil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; eye.add_child(veil)
	env = g.env.duplicate(); eye.environment = env; lamp.light_cull_mask = LandBlock.LAYER; lamp.light_color = Color("ffdcb0"); lamp.light_energy = 1.0; lamp.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY; lamp.shadow_enabled = false; lamp.rotation = Vector3(deg_to_rad(-22), deg_to_rad(-38), 0); eye.add_child(lamp)          # the blocks have a lamp of their own: the sun stands behind them
	sun_was = g.light.day_want; was_morning = g.light.morning; g.light.morning = false; g.light.pass_day(SUN)
	g.set_process(false); g.set_process_unhandled_input(false); hud.root.visible = false; g.marks.visible = false
	root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS; add_child(root)
	above.layer = 7; add_child(above); desk.set_anchors_preset(Control.PRESET_FULL_RECT); desk.mouse_filter = Control.MOUSE_FILTER_IGNORE; desk.texture_filter = root.texture_filter; above.add_child(desk); hud.stage(desk)
	frame(); for i in 3: hang.append(rest(i)); begin_block(i)
	aim(); rig = want.duplicate() if still else back_rig(); glide = 1.0 if still else 0.0; busy = not still; signs(); fill(); show_card()
	if still: ripe = 1.0; for i in 3: finish(i)
func back_rig() -> Dictionary: return want.duplicate()
# ------------------------------------------------------------------ what is on offer here
func now(i: int) -> Dictionary: return cards[i].at[at[i]] if at[i] >= 0 else {}
func here(i: int) -> Array: return range(cards[i].at.size()).filter(func(k): return cards[i].at[k].mouth == mouth)
func first_at(i: int, m: int, turn_: int, mirror: int) -> int: var q := first_in(cards[i], m, turn_, mirror); return q if q >= 0 or not grow is Roads3 else maxi(at[i], 0)
func away(i: int) -> bool: return at[i] >= 0 and cards[i].at[at[i]].mouth != mouth          ## Three Roads: the card shows a place at another gate; picked, the picture goes there
func go_mouth(m: int) -> void:
	if m == mouth or busy or sure: return
	mouth = m; var old := at.duplicate()
	for i in 3: var d: Dictionary = cards[i].at[maxi(old[i], 0)]; if d.mouth != m or old[i] < 0: at[i] = first_at(i, m, grow.wish(m) if grow is Roads3 else d.turn, d.mirror)
	for i in 3: begin_block(i)
	if pick >= 0 and (at[pick] < 0 or away(pick)): pick = -1
	let_go(); click(); aim(); signs(); fill(); show_card()
func next_mouth(k := 1) -> void: if mouths.size() > 1: go_mouth(mouths[posmod(mouths.find(mouth) + k, mouths.size())])
## Turning goes through the places that fit, in order of their angle; it stops at neither end but begins again.
func turn(k: int) -> void:
	var i := front(); if i < 0 or at[i] < 0 or busy or sure or away(i): return
	var d := now(i); var l := here(i).filter(func(q): return cards[i].at[q].mirror == d.mirror); l.sort_custom(func(a, b): return cards[i].at[a].turn < cards[i].at[b].turn)
	if l.size() < 2: hud_no(); return
	at[i] = l[posmod(l.find(at[i]) + k, l.size())]; changed(i)
func flip() -> void:
	var i := front(); if i < 0 or at[i] < 0 or busy or sure or away(i): return
	var d := now(i); var l := here(i).filter(func(q): return cards[i].at[q].mirror != d.mirror); if l.is_empty(): hud_no(); return
	l.sort_custom(func(a, b): return absf(cards[i].at[a].turn - d.turn) < absf(cards[i].at[b].turn - d.turn)); at[i] = l[0]; changed(i)
func changed(i: int) -> void: let_go(); click(); begin_block(i); write(i); shown = -2; show_card()
func front() -> int: return pick if pick >= 0 else -1 if around else hot          ## the card the land shows now. Once one is chosen it is this one, wherever the mouse goes: what is seen is what is added
func click() -> void: g.sfx.play("click", -9)
func hud_no() -> void: g.sfx.play("click", -10, 0.6)
func ask_others() -> void:
	if not others_b or not others_b.visible or busy or sure: return
	if others_b.disabled: hud_no(); return
	others.emit()
## Three other lands take the place of these (Reroll), the camera stays.
func renew(l: Array) -> void:
	cards = l; pick = -1; hot = -1; let_go(); nag = 0.0; var all := {}; for c in cards: for d in c.at: all[d.mouth] = true
	mouths = all.keys(); mouths.sort_custom(func(a, b): return grow.gates[a].x < grow.gates[b].x); var first := first_places(grow, cards); mouth = first[0]; if is_instance_valid(larder): larder.queue_free()
	larder = null; for i in 3: at[i] = first[1][i]
	for i in 3:
		if fresh[i]: fresh[i].drop(); fresh[i] = null
		if blocks[i]: blocks[i].queue_free(); blocks[i] = null
		met[i] = false; begin_block(i); var f := face(hud, cards[i].card, 150.0); var old := _faces_small[i]; old.add_sibling(f); old.queue_free(); _faces_small[i] = f
	g.sfx.play("portal", -12); others_b.visible = false; aim(); shown = -2; signs(); fill(); show_card(); flash = 1.0
# ------------------------------------------------------------------ blocks
func begin_block(i: int) -> void:
	if fresh[i]: fresh[i].drop(); fresh[i] = null
	if at[i] < 0:
		if blocks[i]: blocks[i].queue_free(); blocks[i] = null
		return
	var b: LandBlock = larder.take(now(i)) if larder else null
	if not b: b = LandBlock.new(); b.still = still; b.visible = false; g.add_child(b); b.plan(now(i).piece, now(i).roads); b.facing = now(i).get("facing", 0.0)
	if b.jobs.is_empty() and b.task < 0 and not blocks[i]: blocks[i] = b
	else: fresh[i] = b
func finish(i: int) -> void:
	if not fresh[i]: return
	while not fresh[i].work(): OS.delay_usec(200)
	swap(i)
func swap(i: int) -> void:
	if blocks[i]: blocks[i].queue_free()
	blocks[i] = fresh[i]; fresh[i] = null; blocks[i].visible = false
## A block's place on the screen: above its card, forward when it is the one.
func rest(i: int) -> Array:
	var on := i == front(); var x := card_x(i) + CARD.x / 2; var y := card_y(i) - (106.0 if on else 96.0); return [x, y, 450.0 if on else 396.0 if front() < 0 else 372.0, 25.0 if on else 28.0, 0.0 if on else 1.0]
func card_x(i: int) -> float: return root.size.x / 2 + (i - 1) * (CARD.x + GAP) - CARD.x / 2
func card_y(i: int) -> float: return root.size.y - 14.0 - CARD.y - (64.0 if i == pick else 0.0)
func hold_blocks(k: float, dt := 0.0) -> void:
	(veil.material_override as ShaderMaterial).set_shader_parameter("thick", smoothstep(0.3, 1.0, glide) * veiled); veiled = lerpf(veiled, float(not around and (fly < 0 or rises)), k); lifted = lerpf(lifted, float(fly >= 0), k * 0.5); (veil.material_override as ShaderMaterial).set_shader_parameter("lifted", lifted)
	var far := eye.unproject_position(rig.at + Basis(Vector3.UP, rig.yaw) * Vector3(0, 0, -40)).x / root.size.x; (veil.material_override as ShaderMaterial).set_shader_parameter("sun_x", far)
	for i in 3:
		var w := rest(i); for j in 5: hang[i][j] = lerpf(hang[i][j], w[j], k)
		var b: LandBlock = blocks[i]; if not b: continue
		if not met[i]:
			if not still and glide < FIRST + i * NEXT: continue
			met[i] = true; if not still: b.assemble(Basis(Vector3.UP, want.yaw - b.facing) * Vector3(1, 0, 0.45))          # from the left at the back to the right in front, one wave over all three
		b.tick(dt); if i == fly or around: continue
		var h: Array = hang[i]; var bob := 0.0 if still else sin(t * 0.9 + i * 2.1); var dot := Vector2(h[0], h[1] + bob * 3.0); var px: float = root.size.y / (2.0 * h[3] * tan(deg_to_rad(eye.fov / 2))); var size: float = minf(h[2] / (b.wide * 2.0), h[2] * 0.70 / b.tall) / px
		b.carry(eye.project_position(dot, h[3]), size, (0.0 if still else sin(t * 0.5 + i) * 0.05) + (1.0 - glide) * (1.0 - glide) * 1.6 + b.facing * h[4])          # the chosen one turns as it will lie
# ------------------------------------------------------------------ the land under the blocks
func show_card() -> void:
	var i := front(); var d := now(i) if i >= 0 and not away(i) else {}; var key := -1 if d.is_empty() else i * 1000 + at[i]
	add_b.visible = pick >= 0 and not around; tools_on(); say_title()
	if key == shown: return
	shown = key
	for q in gate_pins: q.queue_free()
	gate_pins.clear(); if site_pin: site_pin.queue_free(); site_pin = null
	if d.is_empty(): ghost.leave(); old_gate(true); return
	var m = grow.gates[mouth]; ghost.show_piece(d.piece, d.roads, Vector2(m.x, m.z), eye_of(view(m)), g.w.h); old_gate(false)
	for p in ghost.stops: gate_pins.append(pin("mini_front", "One gate for all" if d.fronts_added == -2 else "One gate for both" if d.fronts_added == -1 else "New enemy gate" if ghost.stops.size() == 1 else "Enemy gate", Hud.BAD if d.fronts_added >= 0 else Color("a6dc8c")))
	if d.piece.site: site_pin = pin("mini_site", Sites.cry(d.piece.site.kind), Sites.TINT); site_at = Sites.top(d.piece)
## The gate at the mouth moves to the end of the new land, so it steps aside while that is shown.
func old_gate(on: bool) -> void:
	for i in g.gates.size(): if is_instance_valid(g.gates[i]): g.gates[i].visible = on or g.w.land.spawn[i] != Grow.cell_of(grow.gates[mouth].cell)
static func eye_of(v: Dictionary) -> Vector3: return v.at + Basis(Vector3.UP, v.yaw) * Vector3(0, sin(deg_to_rad(v.lean)), cos(deg_to_rad(v.lean))) * v.far
# ------------------------------------------------------------------ the camera
func aim() -> void: want = whole() if around else view(grow.gates[mouth])
## Before an open mouth. It turns most of the way toward where the valley goes, so what comes lies above the mouth on the screen, never behind a block; and its middle is a third down the picture: the lower half belongs to blocks and cards.
static func view(m) -> Dictionary:
	var out := Vector2(sin(m.a), -cos(m.a)); var yaw := -clampf(wrapf(m.a, -PI, PI) * 0.72, -1.25, 1.25); var mid := Vector2(m.x, m.z) + out * 10.5; return {"at": Vector3(mid.x, 0, mid.y) + Basis(Vector3.UP, yaw) * Vector3(0, 0, 15.6), "yaw": yaw, "lean": LEAN, "far": AWAY}
const FRAME := [70.0, 150.0, 70.0, 214.0]          ## what the title and the bar below leave free when one looks around: left, top, right, bottom
## All the land and the shape of the new piece, measured: every hexagon lies inside that frame. Long lands are seen more from above.
func whole() -> Dictionary:
	var b: Rect2 = g.w.land.box; var lean := lerpf(50.0, 68.0, clampf((b.size.y / maxf(b.size.x, 1.0) - 0.9) / 1.3, 0.0, 1.0)); var a := deg_to_rad(lean); var f := Vector3(0, -sin(a), -cos(a)); var u := Vector3(0, cos(a), -sin(a)); var k := root.size.y / (2.0 * tan(deg_to_rad(WIDE / 2)))
	var L: float = (root.size.x / 2 - FRAME[0]) / k; var T: float = (root.size.y / 2 - FRAME[1]) / k; var R: float = (root.size.x / 2 - FRAME[2]) / k; var B: float = (root.size.y / 2 - FRAME[3]) / k; var top := -INF; var low := INF; var right := -INF; var left := INF
	var lands: Array = [g.w.h]; if front() >= 0 and at[front()] >= 0: lands.append(now(front()).piece.land.h)
	for h: Dictionary in lands: for v: Vector2i in h: var c := Hex.centre(v); var y := maxi(h[v], 0) * Hex.LEVEL; var fp := f.y * y + f.z * c.y; var up := u.y * y + u.z * c.y; top = maxf(top, up - T * fp); low = minf(low, up + B * fp); right = maxf(right, c.x - R * fp); left = minf(left, c.x + L * fp)
	var cf := minf((low - top) / (T + B), (left - right) / (L + R)); var cu := ((top + T * cf) + (low - B * cf)) / 2; var cr := ((right + R * cf) + (left - L * cf)) / 2; var at_ := Vector3(cr, 0, 0) + u * cu + f * cf          # the eye that sees all of it
	var far := maxf(at_.y / sin(a), 46.0); var p := at_ + f * (at_.y / sin(a)); return {"at": Vector3(p.x, 0, p.z), "yaw": 0.0, "lean": lean, "far": far}
func place_eye(k: float) -> void:
	for q in ["at", "lean", "far"]: rig[q] = lerp(rig[q], want[q], k)
	rig.yaw = lerp_angle(rig.yaw, want.yaw, k); var a := deg_to_rad(rig.lean); var p: Vector3 = rig.at + Basis(Vector3.UP, rig.yaw) * Vector3(0, sin(a), cos(a)) * rig.far; var goal := Transform3D(Basis.looking_at(rig.at - p), p)
	var s := glide * glide * (3.0 - 2.0 * glide); eye.global_transform = goal if s >= 1.0 else from.interpolate_with(goal, s); eye.fov = lerpf(from_fov, WIDE, s)
func _process(dt: float) -> void:
	dt = minf(dt / maxf(Engine.time_scale, 0.001), 0.1); t += dt; var out := fly >= 0
	if not out and glide < 1.0: glide = minf(glide + dt / 1.5, 1.0); if glide == 1.0: busy = false; show_card()
	if around: steer(dt)
	elif not busy and not sure and not hud.modal(): step_cards(dt)
	button(dt); paint(); if others_b: others_b.visible = not around and not out and not sure and Reroll.can_land(g.run); others_b.disabled = g.run.g.res.gold < Reroll.price(g.run)
	for i in ([pick, 0, 1, 2] if pick >= 0 else [0, 1, 2]):          # one piece of work a frame, the chosen block first
		if fresh[i]:
			var a := Time.get_ticks_usec(); var done: bool = fresh[i].work(); laid_ms.append((Time.get_ticks_usec() - a) / 1000.0); if done: swap(i)
			break
	place_eye(1.0 if still else 1.0 - exp(-dt * 5.0)); hold_blocks(1.0 if still else 1.0 - exp(-dt * 10.0), dt); lay_out(1.0 if still else 1.0 - exp(-dt * 14.0)); if out: land_it(dt)
## The gold button sleeps for a moment after every click on a card and then wants to be held: no double click and no second Enter adds land by accident.
func button(dt: float) -> void:
	ripe = minf(ripe + dt / RIPE, 1.0) if add_b.visible else 0.0; nag = maxf(nag - dt, 0.0); flash = maxf(flash - dt * 1.6, 0.0)
	if sure:
		held = 1.0
		if fresh[pick] == null: go()
	elif down and ripe >= 1.0 and not busy and not around and pick >= 0:
		held += dt / HOLD
		if held >= 1.0: add_it()
	else: held = maxf(held - dt * 4.0, 0.0)
	add_b.modulate.a = smoothstep(0.0, 1.0, ripe); fill_.visible = held > 0.0; fill_.size.x = (add_b.size.x - 26.0) * minf(held, 1.0)
func press() -> void: if pick >= 0 and not busy and not around: down = true; nag = 0.0
func let_go() -> void:
	if down and held < 1.0 and not sure: nag = 2.2
	down = false
## The light of the picture: the game's own evening, clear air up to the land one looks at.
func paint() -> void:
	var k := smoothstep(0.0, 1.0, glide); env.tonemap_exposure = g.env.tonemap_exposure * lerpf(1.0, DIM_, k); env.adjustment_saturation = g.env.adjustment_saturation * lerpf(1.0, 1.10, k); env.adjustment_contrast = g.env.adjustment_contrast * lerpf(1.0, 1.05, k); env.glow_intensity = g.env.glow_intensity
	(g.light.haze.material_override as ShaderMaterial).set_shader_parameter("begin", 52.0 + maxf(rig.far - 38.0, 0.0) * k); lamp.light_energy = LAMP * k
	var i := 1; var hour: float = g.light.hour          # the mist takes the rose of the picture; what it was is read from the day's own table
	while i < Daylight.DUSK.size() - 1 and hour > Daylight.DUSK[i][0]: i += 1
	var was := Color(Daylight.DUSK[i - 1][7]).lerp(Color(Daylight.DUSK[i][7]), clampf(inverse_lerp(Daylight.DUSK[i - 1][0], Daylight.DUSK[i][0], hour), 0, 1)); RenderingServer.global_shader_parameter_set("mist_color", was.lerp(Color(MIST), k)); RenderingServer.global_shader_parameter_set("mist_light", lerpf(1.0, 0.86, k))
const MIST := "cf8478"
static var DIM_ := 0.80; static var LAMP := 0.66
func steer(dt: float) -> void:
	if hud.modal(): return
	var k := func(a, b): return float(Input.is_key_pressed(a) or Input.is_key_pressed(b))
	var m := Vector3(k.call(KEY_D, KEY_RIGHT) - k.call(KEY_A, KEY_LEFT) + stick(JOY_AXIS_LEFT_X), 0, k.call(KEY_S, KEY_DOWN) - k.call(KEY_W, KEY_UP) + stick(JOY_AXIS_LEFT_Y))
	push(m * dt * rig.far * 0.7); want.yaw -= stick(JOY_AXIS_RIGHT_X) * dt * 1.6; want.lean = clampf(want.lean + stick(JOY_AXIS_RIGHT_Y) * dt * 45.0, 22.0, 84.0); want.far = clampf(want.far * exp((stick(JOY_AXIS_TRIGGER_LEFT) - stick(JOY_AXIS_TRIGGER_RIGHT)) * dt * 1.25), 16.0, 420.0)
static func stick(a: JoyAxis) -> float: var x := Gamepad.me.axis(a) if Gamepad.me else Input.get_joy_axis(0, a); return x if absf(x) > 0.2 else 0.0
## Either stick pushed aside goes to the next card, held it goes on.
func step_cards(dt: float) -> void:
	var x := stick(JOY_AXIS_LEFT_X); if absf(x) < 0.5: x = stick(JOY_AXIS_RIGHT_X)
	if absf(x) < 0.5: stepped = 0.0; return
	stepped -= dt; if stepped > 0.0: return
	stepped = 0.45; hands(true); hot = -1; choose(posmod(pick + (1 if x > 0.0 else -1), 3) if pick >= 0 else 0 if x > 0.0 else 2)
func push(m: Vector3) -> void:
	var b: Rect2 = g.w.land.box; want.at += Basis(Vector3.UP, want.yaw) * m; want.at.x = clampf(want.at.x, b.position.x - 12, b.end.x + 12); want.at.z = clampf(want.at.z, b.position.y - 40, b.end.y + 30)
## The chosen block flies to its place and grows to its true size.
func land_it(dt: float) -> void:
	if fly_t >= 1.0: return
	fly_t = minf(fly_t + dt / (0.01 if still else 1.25), 1.0); var s := fly_t * fly_t * (3.0 - 2.0 * fly_t); var b: LandBlock = blocks[fly]; var size := lerpf(fly_from.basis.get_scale().x, 1.0, s); var a := fly_from * b.middle; var p := a.lerp(b.middle, s) + Vector3(0, sin(PI * s) * 4.0, 0)
	b.carry(p, size * (1.0 - smoothstep(0.7, 1.0, fly_t) if rises else 1.0), 0.0)
	if fly_t >= 1.0: g.sfx.play("build", -4); landed.emit(); if not rises: done()
## The game says: the new land lies there, take the camera back.
func done() -> void: leave()
func leave() -> void:
	g.light.pass_day(sun_was); ghost.leave(); from = g.cam.global_transform; from_fov = g.cam.fov; var tw := create_tween(); tw.set_ignore_time_scale(true); tw.tween_interval(0.02 if still else 0.35); tw.tween_callback(func(): if blocks[fly]: blocks[fly].queue_free(); blocks[fly] = null)
	tw.tween_property(self, "glide", 0.0, 0.02 if still else 1.3); tw.tween_callback(shut)
func shut() -> void:
	hud.stage(null); old_gate(true); g.light.morning = was_morning; g.light.set_night(g.light.n); g.cam.make_current(); hud.root.visible = true; g.marks.visible = true; g.set_process(true); g.set_process_unhandled_input(true)
	for q in fresh: if q: q.drop()
	for q in blocks + [ghost, eye, larder]: if is_instance_valid(q): q.queue_free()
	closed.emit(); queue_free()
## The button is full. If the block was just turned and is still being laid, it waits for it with the button lit.
func add_it() -> void:
	if pick < 0 or busy or around or at[pick] < 0 or sure: return
	sure = true; down = false; if still: finish(pick); go()
func go() -> void:
	sure = false; busy = true; fly = pick; fly_from = blocks[pick].transform; fly_t = 0.0; hot = -1; ghost.leave(); var d := now(pick); g.sfx.play("horn", -10); chosen.emit(d.card, d.mouth, d.turn, d.mirror)
	for i in 3: if i != fly and blocks[i]: var b: LandBlock = blocks[i]; blocks[i] = null; b.queue_free()
	var tw := create_tween(); tw.tween_property(root, "modulate:a", 0.0, 0.01 if still else 0.25)
# ------------------------------------------------------------------ orders
func choose(i: int) -> void:
	if busy or around or sure: return
	if at[i] < 0:          # it fits at another mouth: go there
		go_mouth(cards[i].at[0].mouth)
	elif away(i): go_mouth(now(i).mouth)
	if pick != i: click(); ripe = 1.0 if still else 0.0; down = false; held = 0.0; nag = 0.0
	pick = i; hot = i if hot >= 0 else -1; say_title(); fill(); show_card()
func hands(on: bool) -> void:
	if g.get("pad"): if on: g.pad.wake()
	on = on or Gamepad.deck(); if on == pad: return
	pad = on; for k in keys: k[0].text = k[2] if pad else k[1]; dress(k)
	say_title(); fill()
## With the pad in the hand its button is drawn over the plate of the key.
func dress(k: Array) -> void:
	var plate: Control = k[0].get_parent(); var s: Control = plate.get_node_or_null("Pad"); k[0].visible = not pad; plate.self_modulate.a = 0.0 if pad else 1.0
	if s: s.visible = pad
	elif pad: s = Gamepad.Sign.of(k[2].to_lower() if k[2] in ["Up", "Down"] else k[2], hud.bold); s.name = "Pad"; plate.add_child(s); s.set_anchors_preset(Control.PRESET_CENTER); s.offset_left = -s.custom_minimum_size.x / 2; s.offset_right = s.custom_minimum_size.x / 2; s.offset_top = -15; s.offset_bottom = 15
## Remembers the letter on a button; key_on() has just put it there.
func letter(b: Button, key: String, on_pad: String) -> void:
	for l: Label in b.find_children("*", "Label", true, false): if l.text == key: hud.key_signs = hud.key_signs.filter(func(q): return q[1] != l); keys.append([l, key, on_pad]); if pad: l.text = on_pad; dress(keys[-1])          # from here on it is ours
## A fork says what it costs: "A third more enemies every night: 73 tonight, not 56."
func price() -> String:
	var i := front(); var d := now(i) if i >= 0 and at[i] >= 0 else {}; if d.is_empty() or d.fronts_added <= 0 or not g.get("run"): return ""
	var sum := func(c: Dictionary) -> int: return c.values().reduce(func(a, b): return a + b, 0)
	return "%s: %d tonight, not %d" % [Run.more_words(d.fronts_added, d.fronts), sum.call(g.count(g.day, d.fronts)), sum.call(g.count())]
func say_title() -> void: title.text = "Look around" if around else "Choose new land"; under.text = ("Left stick: move   Right stick: turn, tilt   LT RT: zoom" if pad else "Drag: move   Wheel: zoom   Held wheel: tilt, turn") if around else price() if price() != "" else "Join the roads. Permanent." if pick < 0 and grow is Roads3 and grow.mouths().size() > 1 else "Pick one. Permanent." if pick < 0 else "Hold %s to add" % ("A" if pad else "Enter")
func look_round(on: bool) -> void:
	if busy or sure or on == around: return
	around = on; hot = -1; click(); aim(); for b in blocks: if b and on: b.visible = false
	say_title(); fill(); shown = -2; show_card(); signs()
func _input(e: InputEvent) -> void:
	if hud.modal(): return          # the menu lies over it
	if fly >= 0 and rises and g.scenery.busy and e.is_pressed() and not e.is_echo() and (e is InputEventKey or e is InputEventMouseButton or e is InputEventJoypadButton): g.scenery.skip()          # whoever does not want to watch the land rise
	if e is InputEventMouseMotion and swing: want.lean = clampf(want.lean + e.relative.y * 0.16, 22.0, 84.0); want.yaw -= deg_to_rad(e.relative.x * 0.22); get_viewport().set_input_as_handled(); return
	if e is InputEventMouseMotion and drag: push(Vector3(-e.relative.x, 0, -e.relative.y * 1.3) * rig.far * 0.00085); get_viewport().set_input_as_handled(); return
	if e is InputEventMouseButton:
		hands(false); var b: int = e.button_index
		if b in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN]:
			if e.pressed: if around: want.far = clampf(want.far * (0.9 if b == MOUSE_BUTTON_WHEEL_UP else 1.1), 16.0, 420.0)
			else: turn(1 if b == MOUSE_BUTTON_WHEEL_DOWN else -1)
			get_viewport().set_input_as_handled()
		elif b == MOUSE_BUTTON_MIDDLE: swing = e.pressed and around; get_viewport().set_input_as_handled()
		elif b == MOUSE_BUTTON_RIGHT or (around and b == MOUSE_BUTTON_LEFT and not get_viewport().gui_get_hovered_control() is Button): drag = e.pressed and around; get_viewport().set_input_as_handled()
		return
	var k := 0
	if (e is InputEventKey and e.keycode in [KEY_ENTER, KEY_KP_ENTER, KEY_SPACE] or e is InputEventJoypadButton and e.button_index == JOY_BUTTON_A) and not e.pressed: let_go(); return
	if e is InputEventKey and not Gamepad.GRIPS.has(e.keycode) or e is InputEventJoypadButton: hands(e is InputEventJoypadButton)
	if e is InputEventKey and e.pressed and not e.echo: k = e.keycode
	elif e is InputEventJoypadButton and e.pressed: k = {JOY_BUTTON_A: KEY_ENTER, JOY_BUTTON_B: KEY_ESCAPE, JOY_BUTTON_X: KEY_X, JOY_BUTTON_Y: KEY_L, JOY_BUTTON_LEFT_SHOULDER: KEY_Q, JOY_BUTTON_RIGHT_SHOULDER: KEY_E, JOY_BUTTON_DPAD_LEFT: KEY_LEFT, JOY_BUTTON_DPAD_RIGHT: KEY_RIGHT, JOY_BUTTON_DPAD_UP: KEY_TAB, JOY_BUTTON_DPAD_DOWN: KEY_N}.get(e.button_index, 0)
	else: return
	if k == KEY_F11: Screen.fill(not Screen.full); g.keep_view()
	if k in [0, KEY_F11, KEY_F4, KEY_ALT]: return
	get_viewport().set_input_as_handled(); if busy or sure: return
	if around:
		match k:
			KEY_ENTER, KEY_KP_ENTER, KEY_SPACE, KEY_ESCAPE, KEY_L: look_round(false)
			KEY_Q: want.yaw -= PI / 3
			KEY_E: want.yaw += PI / 3
		return
	match k:
		KEY_1, KEY_2, KEY_3: choose(k - KEY_1)
		KEY_LEFT, KEY_A: hot = -1; choose(posmod(pick - 1, 3) if pick >= 0 else 0)
		KEY_RIGHT, KEY_D: hot = -1; choose((pick + 1) % 3)
		KEY_ENTER, KEY_KP_ENTER, KEY_SPACE: if pick >= 0: press() 
		else: flash = 1.0; hud_no()          # nothing is chosen yet: the three cards light up, and that is all
		KEY_Q: turn(-1)
		KEY_R: turn(-1 if e is InputEventKey and e.shift_pressed else 1)          # like a tower in the hand
		KEY_E: turn(1)
		KEY_X: flip()
		KEY_TAB: next_mouth(-1 if e is InputEventKey and e.shift_pressed else 1)
		KEY_L: look_round(true)
		KEY_N: ask_others()
		KEY_ESCAPE: if pick >= 0: pick = -1; let_go(); nag = 0.0; click(); say_title(); fill(); show_card() 
		else: hud.menu()
# ------------------------------------------------------------------ the words and signs
func frame() -> void:
	head = hud.space(root, 700, 96); hud.fix(head, Control.PRESET_CENTER_TOP, Vector2(0, 10)); var np := hud.panel(head, Nine.make("nameplate", [56, 5, 56, 8])); np.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_MINSIZE); np.grow_horizontal = Control.GROW_DIRECTION_BOTH; var hc := hud.col(np, -2)
	title = hud.centred(hud.text(hc, "", 34, Hud.GOLD, hud.serif)); under = hud.centred(hud.text(hc, "", 18, Hud.PALE, hud.light_)); say_title()
	for i in 3: faces.append(card(i))
	add_b = hud.button(root, "Add this land", 26); add_b.custom_minimum_size = Vector2(300, 60); add_b.button_down.connect(press); add_b.button_up.connect(let_go); hud.key_on(add_b, "Enter", true); letter(add_b, "Enter", "A"); for s in ["normal", "hover", "pressed", "disabled"]: add_b.get_theme_stylebox(s).content_margin_left = 92; add_b.get_theme_stylebox(s).content_margin_right = 26
	fill_ = Panel.new(); var glowing := StyleBoxFlat.new(); glowing.bg_color = Color(1.0, 0.72, 0.22, 0.40); glowing.set_corner_radius_all(9); glowing.border_width_right = 4; glowing.border_color = Color(1, 0.97, 0.82, 1.0); fill_.add_theme_stylebox_override("panel", glowing); var add_mat := CanvasItemMaterial.new(); add_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD; fill_.material = add_mat; fill_.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_b.add_child(fill_); fill_.position = Vector2(13, 10); fill_.size = Vector2(0, 38)
	look_b = hud.button(root, "Look around first", 20, "slim"); hud.key_on(look_b, "L"); letter(look_b, "L", "Y"); room_for(look_b, 48); look_b.pressed.connect(func(): look_round(true))
	if g.get("run"): others_b = Reroll.button(hud, root, ask_others); hud.key_on(others_b, "N"); letter(others_b, "N", "Down"); others_b.visible = false
	tools = hud.col(root, 6); turn_a = small("Turn", "Q", func(): turn(-1), "mini_turn", true); turn_b = small("Turn", "E", func(): turn(1), "mini_turn"); flip_b = small("Mirror", "X", flip, "mini_mirror"); other_b = small("Other gate", "Tab", next_mouth, "")
	tip = hud.panel(root, Nine.make("hint", [16, 6, 16, 8])); tip.mouse_filter = Control.MOUSE_FILTER_IGNORE; tip.z_index = 5; tip_l = hud.text(tip, "", 18, Hud.PALE, hud.light_); tip.visible = false
	bar = hud.panel(root, Nine.make("panel", [26, 16, 26, 18])); var r := hud.row(bar, 18)
	for i in 3: var f := face(hud, cards[i].card, 150.0); r.add_child(f); _faces_small.append(f)
	var back := hud.button(r, "Back to the choice", 24); back.custom_minimum_size.x = 290; hud.key_on(back, "Esc", true); letter(back, "Esc", "B"); back.size_flags_vertical = Control.SIZE_SHRINK_CENTER; back.pressed.connect(func(): look_round(false)); bar.visible = false
static func room_for(b: Button, left: float) -> void: for s in ["normal", "hover", "pressed", "disabled"]: b.get_theme_stylebox(s).content_margin_left = left; b.get_theme_stylebox(s).content_margin_right = 20
func small(t_: String, key: String, what: Callable, sign_: String, back := false) -> Button:
	var b := hud.button(tools, t_, 20, "slim"); hud.key_on(b, key); letter(b, key, {"Q": "LB", "E": "RB", "X": "X", "Tab": "Up"}[key]); room_for(b, 48 if key.length() == 1 else 78); b.pressed.connect(what)
	if sign_ != "": b.get_theme_stylebox("normal"); for s in ["normal", "hover", "pressed", "disabled"]: b.get_theme_stylebox(s).content_margin_right = 46
	if sign_ != "": var p := hud.pic(b, sign_, 22); p.set_anchors_preset(Control.PRESET_CENTER_RIGHT); p.offset_left = -40; p.offset_right = -18; p.offset_top = -12; p.offset_bottom = 10; p.flip_h = back
	return b
func tools_on() -> void:
	var i := front(); var some := i >= 0 and at[i] >= 0 and not around; var d := now(i) if some else {}
	var same := here(i).filter(func(q): return cards[i].at[q].mirror == d.mirror).size() if some else 0; turn_a.disabled = same < 2; turn_b.disabled = same < 2; flip_b.disabled = not some or here(i).size() == same
	tools.visible = not around; for b: Button in [turn_a, turn_b, flip_b]: b.modulate.a = 0.45 if b.disabled else 1.0
	other_b.visible = mouths.size() > 1
## The face of a kind of land: a picture taken of the real land, its purpose and its name. Also for lists elsewhere: hud.add_child(Choose.face(hud, "Twin Tables")).
static func face(h: Hud, name_: String, wide := 132.0) -> Control:
	var c := h.space(h.root, wide, wide * 0.70 + 26); c.get_parent().remove_child(c)
	var t_ := TextureRect.new(); t_.texture = Nine.pic("land_" + slug(name_)); t_.expand_mode = TextureRect.EXPAND_IGNORE_SIZE; t_.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED; t_.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.add_child(t_); t_.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); t_.offset_bottom = -26
	var k := h.sprite(c, "tag_" + Grow.card_of(name_).role, Vector2(0, -2)); k.size = Vector2(44, 40); var l := h.centred(h.text(c, name_, 18, Hud.PALE, h.serif)); l.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE); l.offset_top = -26; l.clip_text = false; return c
static func slug(n: String) -> String: return n.to_lower().replace("'", "").replace(",", "").replace(" ", "_")
func card(i: int) -> Control:
	var c := Control.new(); c.custom_minimum_size = CARD; c.size = CARD; root.add_child(c); var glow := NinePatchRect.new(); c.add_child(glow); glow.name = "glow"; glow.texture = Nine.pic("glow"); for s in 4: glow.set_patch_margin(s, 156)
	glow.position = Vector2(-34, -34); glow.size = CARD + Vector2(68, 68); glow.modulate.a = 0.0; glow.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var p := hud.panel(c, Nine.make("panel", [0, 0, 0, 0])); p.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; var b := Button.new(); b.flat = true; b.focus_mode = Control.FOCUS_NONE; for s in ["normal", "hover", "pressed", "disabled", "focus"]: b.add_theme_stylebox_override(s, StyleBoxEmpty.new())
	b.name = "hit"; c.add_child(b); b.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); b.offset_top = -200; b.offset_bottom = 0; b.pressed.connect(func(): hot = i; choose(i)); b.mouse_entered.connect(func(): point(i, true)); b.mouse_exited.connect(func(): point(i, false))
	var in_ := Control.new(); in_.name = "in"; in_.mouse_filter = Control.MOUSE_FILTER_IGNORE; c.add_child(in_); in_.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); return c
func point(i: int, on: bool) -> void:
	if busy or around: return
	if on: hot = i
	elif hot == i: hot = -1
	else: return
	fill(); show_card()
func fill() -> void: for i in 3: write(i)
## Everything a card says. All of it comes from grow.describe().
func write(i: int) -> void:
	var c: Control = faces[i].get_node("in"); for q in c.get_children(): c.remove_child(q); q.queue_free()
	var k: Dictionary = cards[i]; var d := now(i); var role: Array = ROLE[k.role]; var on := i == front()
	var tg := hud.sprite(c, "tag_" + k.role, Vector2(14, 12)); tg.size = Vector2(66, 60); var n := hud.text(c, k.card, 28, Hud.GOLD if i == pick else Hud.PALE, hud.serif); n.position = Vector2(86, 11); var r := hud.text(c, "Joins 3 roads" if d.get("fronts_added", 0) == -2 else role[0], 18, role[1]); r.position = Vector2(87, 43)
	var ky := hud.sprite(c, "key_on" if on else "key", Vector2(CARD.x - 52, 16), 0.92); ky.visible = not pad; var kl := hud.centred(hud.text(ky, str(i + 1), 18, Hud.INK if on else Hud.PALE)); kl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); kl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; kl.offset_top = 3
	if d.is_empty(): var no := hud.para(c, "Fits only at another gate", 20, Hud.DIM); no.position = Vector2(26, 86); no.size = Vector2(CARD.x - 52, 90); return
	var far_: bool = away(i) and d.fronts_added != 0; if far_: var o_ := hud.text(c, "Other gate", 16, Hud.DIM, hud.light_); o_.position = Vector2(CARD.x - 26 - hud.wide_of("Other gate", 16, hud.light_), 47)
	for q: Array in [[d.gift if d.gift else d.why, "pip_now", 74, Hud.PALE], [d.danger, "mini_danger", 100, Color("ffb3a2")]]:
		var s := hud.pic(c, q[1], 22); s.position = Vector2(20, q[2] + 1); s.size = Vector2(22, 22); var size := 19; while size > 15 and hud.wide_of(q[0], size, hud.light_) > CARD.x - 66: size -= 1
		var l := hud.text(c, q[0], size, q[3], hud.light_); l.position = Vector2(48, q[2] - 1 + (19 - size) / 2)
	var ln := hud.strip(c, [[0.0, Color(Hud.GOLD, 0.0)], [0.12, Color(Hud.GOLD, 0.55)], [0.88, Color(Hud.GOLD, 0.55)], [1.0, Color(Hud.GOLD, 0)]], 1); ln.position = Vector2(20, 130); ln.size = Vector2(CARD.x - 40, 1.5)
	var was: int = d.fronts - d.fronts_added; var len_ := " and ".join(d.steps_after.map(func(q): return str(q)))
	var a := hud.row(c, 6); a.position = Vector2(20, 135); a.size.y = 30; var r1 := hud.row(a, 6); hud.coin(r1, "road", 26)
	hud.text(r1, ", ".join(d.joined.map(func(q): return str(q))) if d.has("joined") else "%d" % d.steps_before, 20, Hud.DIM); arrow(r1); hud.text(r1, len_, 20, Hud.PALE); if d.steps_after.size() == 1: hud.text(r1, "steps", 18, Hud.DIM, hud.light_)
	hud.space(a, 6, 1); var r2 := hud.row(a, 6); hud.coin(r2, "front", 26)
	if d.fronts_added > 0: hud.text(r2, str(was), 20, Hud.DIM); arrow(r2); hud.text(r2, "%d gates" % d.fronts, 18, Color("ff9c86"))
	elif d.fronts_added < 0: hud.text(r2, str(was), 20, Hud.DIM); arrow(r2); hud.text(r2, "%d %s" % [d.fronts, "gate" if d.fronts == 1 else "gates"], 18, Color("a6dc8c"))
	elif away(i): hud.text(r2, "Other gate", 18, Hud.PALE, hud.light_)          # not beside its kind: there the name of an old site stands
	else: hud.text(r2, "%d %s, as now" % [d.fronts, "gate" if d.fronts == 1 else "gates"], 18, Hud.PALE, hud.light_)
	var st: Dictionary = {} if far_ else d.piece.site; var sr := Sites.sign(hud, c, st.kind, r.position.x + r.get_combined_minimum_size().x + 12.0, CARD.x - (22.0 if pad else 58.0), 44.0) if st else null
	tips[i] = [[r1, "Road to the castle: %d steps now, %s after" % [d.steps_before, len_]], [r2, "Enemy gates: %d now, %d after" % [was, d.fronts]]]; if sr: tips[i].append([sr, "Tower beside it: " + Sites.says(st.kind)])
	var z := hud.row(c, 13); z.position = Vector2(20, 166); z.size.y = 34; var few := Goods.short(grow) if grow.goods else ""          # the four goods always stand in the same places, none is a faint 0: so three cards are compared at a glance. What this run has little of so far stands in gold
	for q: Array in [["wheat", d.wheat, "Wheat: farms beside it earn more"], ["mana", d.crystal, "Crystal: mana wells"], ["stone", d.stone, "Rock faces at the 3 best mine sites"], ["wood", d.wood, "Forest: lumber camps"], ["size_3", d.room3, "Level sites by the road: 3 hexagons (Mangonel)"], ["size_7", d.room7, "Level sites by the road: 7 hexagons (Colossus)"]]:
		if q[0] == "size_3": var cut := hud.space(z, 1, 26); cut.size_flags_vertical = Control.SIZE_SHRINK_CENTER; var bar := ColorRect.new(); bar.color = Color(Hud.GOLD, 0.4); bar.size = Vector2(1.5, 26); cut.add_child(bar)
		var h := hud.row(z, 5); var ic := hud.pic(h, q[0], 26) if q[0].begins_with("size") else hud.coin(h, q[0], 28); var need: bool = few != "" and few == {"wheat": "wheat", "mana": "crystal"}.get(q[0], "-")
		if q[1] == 0: ic.modulate.a = 0.35
		hud.text(h, str(q[1]), 22, Hud.GOLD if need else Hud.PALE if q[1] > 0 else Hud.DIM); tips[i].append([h, q[2]])
	var room: float = (CARD.x - 40.0) / maxf(z.get_combined_minimum_size().x, 1.0); if room < 1.0: z.scale = Vector2(room, room); z.position.y += 16.0 * (1.0 - room)          # large numbers: a little smaller, so that nothing leaves the card
func arrow(par: Control) -> void: var av := hud.space(par, 13, 14); av.size_flags_vertical = Control.SIZE_SHRINK_CENTER; var ar := hud.pic(av, "chevron", 13); ar.size = Vector2(13, 13); ar.pivot_offset = Vector2(6.5, 6.5); ar.rotation = -PI / 2
## A sign over a place of the land: a gate to come, or an open mouth to choose.
func pin(sign_: String, words: String, tint: Color, press_ := Callable(), key := "") -> Control:
	var c := Control.new(); root.add_child(c); if not press_.is_valid(): root.move_child(c, 0)          # a sign one can click lies over the cards and their blocks
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE; var p := hud.panel(c, Nine.make("hint", [14, 4, 16, 6])); p.mouse_filter = Control.MOUSE_FILTER_IGNORE; var r := hud.row(p, 7); hud.coin(r, sign_.trim_prefix("mini_"), 26); hud.text(r, words, 18, tint)
	if key != "": var ks := hud.sprite(r, "key2", Vector2.ZERO, 0.8); ks.custom_minimum_size = ks.size; ks.size_flags_vertical = Control.SIZE_SHRINK_CENTER; var kl := hud.centred(hud.text(ks, "Up" if pad else key, 15)); kl.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT); kl.vertical_alignment = VERTICAL_ALIGNMENT_CENTER; kl.offset_top = 2; keys.append([kl, key, "Up"]); if pad: dress(keys[-1])
	if key != "": var bow := hud.space(r, 20, 20); bow.size_flags_vertical = Control.SIZE_SHRINK_CENTER; var bp := hud.pic(bow, "chevron", 20); bp.size = Vector2(20, 20); bp.pivot_offset = Vector2(10, 10); c.set_meta("bow", bp)
	p.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM, Control.PRESET_MODE_MINSIZE); p.grow_horizontal = Control.GROW_DIRECTION_BOTH; p.grow_vertical = Control.GROW_DIRECTION_BEGIN
	var tip := hud.sprite(c, "pointer", Vector2(-13, -6), 0.62); tip.z_index = -1; c.set_meta("panel", p); c.set_meta("tip", tip)
	if press_.is_valid(): p.mouse_filter = Control.MOUSE_FILTER_STOP; p.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND; p.gui_input.connect(func(e): if e is InputEventMouseButton and e.pressed and e.button_index == MOUSE_BUTTON_LEFT: press_.call())
	return c
func signs() -> void:
	for q in pins: q.queue_free()
	pins.clear(); keys = keys.filter(func(k): return is_instance_valid(k[0]) and not k[0].is_queued_for_deletion() and not pins_own(k[0]))
	if mouths.size() < 2 and not around: return
	for m in mouths: var on: bool = m == mouth; var c := pin("mini_front", "Land joins here" if on else "Other gate", Hud.GOLD if on else Hud.PALE, Callable() if on or around else go_mouth.bind(m), "" if on or around else "Tab"); c.set_meta("mouth", m); pins.append(c)
	root.move_child(tip, -1)
static func pins_own(l: Node) -> bool:          # a letter on a sign that is on its way out
	while l: if l.is_queued_for_deletion(): return true
	else: l = l.get_parent()
	return false
## Over its place. If that lies outside the picture the sign stays at its edge, and points at nothing.
func put(c: Control, p: Vector3, up := 8.0) -> void:
	var s := spot(p); var half: float = c.get_meta("panel").size.x / 2 + 12; var to := Vector2(clampf(s.x, half, root.size.x - half), clampf(s.y - up, 160.0, root.size.y - (210.0 if around else 420.0))); (c.get_meta("tip") as Control).visible = to.distance_to(s - Vector2(0, up)) < 3.0; c.position = to
func spot(p: Vector3) -> Vector2: return eye.unproject_position(p) if not eye.is_position_behind(p) else Vector2(-999.0 if (p - eye.global_position).dot(eye.global_basis.x) < 0.0 else root.size.x + 999.0, root.size.y)
## Another open mouth: over it if one can see it there, else at the edge of the picture, clear of the blocks, with an arrow toward it. n = how many signs wait at that edge already.
func dock(c: Control, p: Vector3, n: Array) -> void:
	var s := spot(p); var size: Vector2 = c.get_meta("panel").size; var half := size.x / 2 + 12; var me := Rect2(s.x - half, s.y - size.y - 8, half * 2, size.y + 24); var free := Rect2(12, 150, root.size.x - 24, root.size.y - 14 - CARD.y - 150).encloses(me)
	for i in 3: var h := rest(i); free = free and not Rect2(h[0] - h[2] / 2, h[1] - h[2] * 0.38, h[2], h[2] * 0.76).intersects(me)
	for r in [head.get_global_rect(), tools.get_global_rect(), look_b.get_global_rect()] + ([others_b.get_global_rect()] if others_b and others_b.visible else []): free = free and not r.grow(6).intersects(me)
	var bow: Control = c.get_meta("bow"); bow.get_parent().visible = not free; (c.get_meta("tip") as Control).visible = free
	if free: c.position = s - Vector2(0, 8); return
	var right := int(s.x > root.size.x / 2); c.position = Vector2(root.size.x - half - 6 if right else half + 6, 300.0 + n[right] * 54.0); n[right] += 1; bow.rotation = (s - c.position).angle() - PI / 2
## What a small sign means, above it while the mouse rests there.
func hints() -> void:
	var say := ""; var at_: Vector2
	if hot >= 0 and not busy and not around:
		var m := hud.at_hand()
		for q in tips[hot]: if is_instance_valid(q[0]): var r: Rect2 = q[0].get_global_rect().grow(5); if r.has_point(m): say = q[1]; at_ = r.position + Vector2(r.size.x / 2, 0)
	if nag > 0.0 and add_b.visible: say = "Keep holding"; at_ = add_b.position + Vector2(add_b.size.x / 2, 0)
	tip.visible = say != ""; if say == "": return
	if tip_l.text != say: tip_l.text = say; tip.size = Vector2.ZERO
	var s := tip.get_combined_minimum_size(); tip.position = Vector2(clampf(at_.x - s.x / 2, 10, root.size.x - s.x - 10), at_.y - s.y - 4)
func lay_out(k: float) -> void:
	hints()
	var on := glide * float(fly < 0); for i in 3:
		var c := faces[i]; var y := card_y(i) + (1.0 - smoothstep(0.35 + i * 0.12, 0.72 + i * 0.12, glide)) * 330.0 + float(around) * 340.0; c.position = Vector2(card_x(i), lerpf(c.position.y, y, k) if c.position.y > 0 else y); var gl: Control = c.get_node("glow"); gl.modulate.a = maxf(lerpf(gl.modulate.a, 1.0 if i == pick else 0.5 if i == hot else 0.0, k), 0.9 * smoothstep(0.0, 0.5, flash)); c.modulate = Color.WHITE if front() < 0 or i == front() or i == pick else Color(0.80, 0.83, 0.92)
	head.modulate.a = on; tools.modulate.a = on; look_b.modulate.a = on; look_b.visible = not around; bar.visible = around; if pick >= 0: add_b.size = add_b.custom_minimum_size; add_b.position = Vector2(card_x(pick) + (CARD.x - add_b.size.x) / 2, root.size.y - 68)
	look_b.position = Vector2(20, 18); if others_b: others_b.position = Vector2(20, 24 + look_b.size.y); others_b.modulate.a = on
	tools.size = Vector2.ZERO; tools.position = Vector2(root.size.x - tools.get_combined_minimum_size().x - 20, 18); if around: bar.size = Vector2.ZERO; bar.position = Vector2((root.size.x - bar.get_combined_minimum_size().x) / 2, root.size.y - bar.get_combined_minimum_size().y - 14)
	var edge := [0, 0]
	for c in pins:
		var m: int = c.get_meta("mouth"); var p: Vector3 = g.w.pos(Grow.cell_of(grow.gates[m].cell)) + Vector3(0, 2.6, 0); c.visible = glide >= 1.0 and fly < 0 and not (m == mouth and front() >= 0)
		if c.has_meta("bow"): dock(c, p, edge)
		else: put(c, p)
	for i in gate_pins.size(): put(gate_pins[i], ghost.stops[i] + Vector3(0, 3.4, 0)); gate_pins[i].visible = glide >= 1.0 and fly < 0; gate_pins[i].modulate.a = smoothstep(0.88, 0.97, ghost.how)
	if site_pin:          # it gives way to the signs of the gates and to the block
		put(site_pin, site_at); site_pin.visible = glide >= 1.0 and fly < 0; site_pin.modulate.a = smoothstep(0.80, 0.92, ghost.how); var mine: Vector2 = site_pin.get_meta("panel").size
		if front() >= 0: var h := rest(front()); var up: float = h[1] - h[2] * 0.36; if site_pin.position.y > up and absf(site_pin.position.x - h[0]) < (h[2] + mine.x) / 2: site_pin.position.y = up; (site_pin.get_meta("tip") as Control).hide()          # never behind the block
		for q in gate_pins: if absf(q.position.y - site_pin.position.y) < 46.0 and absf(q.position.x - site_pin.position.x) < (mine.x + q.get_meta("panel").size.x) / 2 + 8: site_pin.position.y = q.position.y + (46.0 if site_pin.position.y > q.position.y or q.position.y < 230.0 else -46.0)
	if gate_pins.size() == 2:          # two signs never cover each other
		var a := gate_pins[0]; var b := gate_pins[1]; var gap: float = (a.get_meta("panel").size.x + b.get_meta("panel").size.x) / 2 + 8 - absf(a.position.x - b.position.x)
		if gap > 0.0 and absf(a.position.y - b.position.y) < 44.0: var left := signf(a.position.x - b.position.x); a.position.x += gap / 2 * left; b.position.x -= gap / 2 * left

## Blocks laid in the night, some bits a frame, far below the world. Each is drawn once in a picture of a few dots nobody sees, together with the shape and the mist: in the morning the graphics card knows them all.
class Larder extends Node3D:
	const DEEP := Vector3(0, -900, 0)
	var blocks: Array[LandBlock] = []; var of: Array = []          ## the block and the place of the card it belongs to
	var sub := SubViewport.new(); var cam := Camera3D.new(); var ghost := LandGhost.new(); var g: Node3D; var gate
	var i := 0; var seen := 0; var ms: Array = []; var whole := false; var laid := 0.0
	const REST := 8.0          ## seconds between the last bit and the first look: so long the graphics card's driver may translate in the background whatever is new about them. Drawn at once, all of it stood in one frame: 7 s on the Steam Deck
	func start(game: Node3D, own, cards: Array, first: Array) -> void:
		g = game; gate = own.gates[first[0]]; sub.size = Vector2i(96, 64); sub.render_target_update_mode = SubViewport.UPDATE_DISABLED; var v := g.get_viewport(); sub.msaa_3d = v.msaa_3d; sub.screen_space_aa = v.screen_space_aa; sub.positional_shadow_atlas_size = 0; add_child(sub); sub.add_child(cam); cam.fov = 40.0; cam.far = 200.0; cam.environment = g.env; cam.position = DEEP + Vector3(0, 40, 46); cam.look_at_from_position(cam.position, DEEP)
		for k in 3: if first[1][k] >= 0: var d: Dictionary = cards[k].at[first[1][k]]; var b := LandBlock.new(); b.visible = false; add_child(b); b.plan(d.piece, d.roads); b.facing = d.get("facing", 0.0); blocks.append(b); of.append(d)
		ghost.show_piece.call_deferred(of[0].piece, of[0].roads, Vector2(gate.x, gate.z), Choose.eye_of(Choose.view(gate)), g.w.h)          # as the choice will ask for it: the shape is kept
		add_child(ghost); ghost.position = DEEP + Vector3(0, -6, 0) - Vector3(Hex.centre(of[0].piece.land.spawn[0]).x, 0, Hex.centre(of[0].piece.land.spawn[0]).y)
	func _process(dt: float) -> void:
		if whole: return
		if i < blocks.size() and is_instance_valid(blocks[i]):
			var a := Time.get_ticks_usec(); var done: bool = blocks[i].work(); ms.append((Time.get_ticks_usec() - a) / 1000.0)
			if done: i += 1
		elif i < blocks.size(): i += 1
		elif seen == 0 and laid < REST: laid += minf(dt / maxf(Engine.time_scale, 0.001), 0.1)
		elif seen == 0: show_all(true)
		elif seen < 12: seen += 1
		else: show_all(false); whole = true; sub.queue_free(); ghost.queue_free()
	func show_all(on: bool) -> void:
		seen += 1; sub.render_target_update_mode = SubViewport.UPDATE_ALWAYS if on else SubViewport.UPDATE_DISABLED
		for k in blocks.size(): if is_instance_valid(blocks[k]): blocks[k].carry(DEEP + Vector3(k * 14.0 - 14.0, 0, 0), 0.4 if on else 0.0)
	## The block for this place, or null. Whoever takes it, owns it.
	func take(d: Dictionary) -> LandBlock:
		var k := -1; for q in of.size(): if is_same(of[q], d): k = q
		if k < 0 or not is_instance_valid(blocks[k]) or blocks[k].is_queued_for_deletion(): return null
		var b := blocks[k]; of[k] = null; if not whole: for q in blocks: if is_instance_valid(q): q.visible = false
		whole = true; for q in [sub, ghost]: if is_instance_valid(q): q.queue_free()
		return b
