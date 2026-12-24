extends Node
## Plays the land choice with real clicks, keys and pad buttons, no window: tools/choose_smoke.sh. The land that comes must be what the cards said.
var g: Node3D
var c: Choose
var bad := 0
var worst := 0.0
func _ready() -> void: run.call_deferred()
func ok(yes: bool, what: String) -> void:
	if not yes: bad += 1
	print("ok   " if yes else "FAIL ", what)
func frames(n := 2) -> void: for i in n: await get_tree().process_frame
func key(k: Key, on: bool) -> void: var e := InputEventKey.new(); e.keycode = k; e.pressed = on; Input.parse_input_event(e); await frames(1)
func tap(k: Key) -> void: await key(k, true); await key(k, false); await frames(1)
func joy(b: JoyButton, on: bool) -> void: var e := InputEventJoypadButton.new(); e.button_index = b; e.pressed = on; Input.parse_input_event(e); await frames(1)
func pad(b: JoyButton) -> void: await joy(b, true); await joy(b, false); await frames(1)
func mouse(at: Vector2, on: bool) -> void: var p: Vector2 = get_viewport().get_final_transform() * at; var e := InputEventMouseButton.new(); e.position = p; e.global_position = p; e.button_index = MOUSE_BUTTON_LEFT; e.pressed = on; Input.parse_input_event(e); await frames(1)
func nap(s: float) -> void: await get_tree().create_timer(s, true, false, true).timeout
## Held as long as the gold button wants it.
func hold(how: Callable) -> void: await nap(0.6); await how.call(true); await nap(0.8); await how.call(false); await frames()
func move(at: Vector2) -> void: var p: Vector2 = get_viewport().get_final_transform() * at; var e := InputEventMouseMotion.new(); e.position = p; e.global_position = p; Input.parse_input_event(e); await frames(3)
func click(at: Vector2, b := MOUSE_BUTTON_LEFT) -> void:
	await move(at); var p: Vector2 = get_viewport().get_final_transform() * at
	for d in [true, false]: var e := InputEventMouseButton.new(); e.position = p; e.global_position = p; e.button_index = b; e.pressed = d; Input.parse_input_event(e); await frames(1)
	await frames()
func middle(q: Control) -> Vector2: return q.get_global_rect().get_center()
func until(what: Callable, most := 12.0) -> bool:
	var from := Time.get_ticks_msec()
	while Time.get_ticks_msec() - from < most * 1000.0:
		if what.call(): return true
		await frames(1)
	return false
func inside(q: Control) -> bool: return c.root.get_global_rect().grow(1).encloses(q.get_global_rect())
func words_fit() -> void:
	for i in 3: for l: Label in c.faces[i].find_children("*", "Label", true, false): if not c.faces[i].get_global_rect().grow(-10).encloses(l.get_global_rect()): ok(false, "the words fit on card %d: %s" % [i + 1, l.text])
	ok(range(3).all(func(i): return inside(c.faces[i])), "the three cards lie on the screen")
func begin() -> void:
	var a := Time.get_ticks_msec(); await g.open(); c = g.choice; ok(c.busy and c.eye.current, "the choice opens with the camera on its way"); ok(not g.hud.root.visible, "the day's interface is away")
	for q: Dictionary in c.cards: for d: Dictionary in q.at: for s: String in [d.gift if d.gift else d.why, d.danger]: if g.hud.light_.get_string_size(s, HORIZONTAL_ALIGNMENT_LEFT, -1, 15).x > Choose.CARD.x - 48 - 20: ok(false, "too long for a card: %s" % s)
	ok(Grow.CARDS.keys().all(func(k): return ResourceLoader.exists("res://assets/ui/land_%s.png" % Choose.slug(k))), "every kind of land has its picture")
	ok(await until(func(): return not c.busy and c.fresh == [null, null, null]), "camera there and three blocks laid after %d ms" % (Time.get_ticks_msec() - a)); await wait_still()
	ok(await until(func(): return c.blocks.all(func(b): return not b or b.clock > 9.0), 3.0), "each block has put itself together after %d ms" % (Time.get_ticks_msec() - a)); ok(c.met == [true, true, true] and c.blocks.all(whole), "and nothing of it is missing or out of its place")
	ok(c.faces.all(func(f): return f.find_children("*", "Label", true, false).size() > 8), "every card speaks before anybody points at it")
	var bits: Array = c.larder.ms if c.larder else c.laid_ms; print("     laid in the night: %d bits of work, longest %.1f ms, all %.0f ms; in the morning: %s" % [bits.size(), bits.max(), bits.reduce(func(x, y): return x + y, 0.0), c.laid_ms]); words_fit()
## A block whose pieces all stand where they were laid: every shader is done with the wave, everything can be seen, nothing is stretched.
func whole(b: LandBlock) -> bool:
	return not b or b.parts.is_empty() and b.mats_.all(func(m): var q: Variant = m.get_shader_parameter("gather"); return q == null or q.w > 9.0) and b.ribbon.material_override.get_shader_parameter("drawn") in [null, 1.0] and b.find_children("*", "Node3D", true, false).all(func(n): return n == b.ribbon or n.visible and (n in b.gates_ or not n is GeometryInstance3D or n.transparency == 0.0 and n.scale.y > 0.3 and n.position.y > -9.0))
## What is chosen, seen and turned is one and the same card, and nothing is added by accident.
func accidents() -> void:
	var heard := []; var ear := func(a, _b, _t, _m): heard.append(a)
	c.chosen.connect(ear); var home := Vector2(800, 150)
	await move(home); await tap(KEY_ENTER); await tap(KEY_ENTER); await nap(0.3); ok(c.pick < 0 and heard.is_empty(), "Enter twice with nothing chosen: nothing is chosen, nothing is added"); await pad(JOY_BUTTON_A); await pad(JOY_BUTTON_A); await tap(KEY_SPACE); ok(c.pick < 0 and heard.is_empty(), "the same with the pad and with Space")
	var low: Vector2 = c.faces[1].position + Vector2(200, Choose.CARD.y - 32); await move(low)
	for i in 2: await mouse(low, true); await mouse(low, false); await nap(0.1)
	await nap(0.6); ok(c.pick == 1 and heard.is_empty() and c.fly < 0, "a double click on the lowest row of a card only chooses it"); ok(c.add_b.get_global_rect().has_point(low + Vector2(0, 20)) and c.add_b.visible, "though the gold button is there now")
	await mouse(low + Vector2(0, 20), true); await nap(0.2); await mouse(low, false); await nap(0.4); ok(heard.is_empty() and c.nag > 0.0 and c.tip.visible, "a short press on it adds nothing and says: %s" % c.tip_l.text)
	await tap(KEY_F11); ok(not Screen.full, "F11 works here too"); await tap(KEY_F11); ok(Screen.full, "and back")
	await tap(KEY_1); await tap(KEY_ENTER); await tap(KEY_ENTER); await nap(0.4); ok(c.pick == 0 and heard.is_empty(), "1, Enter, Enter in a hurry adds nothing")
	await move(middle(c.faces[2])); await nap(0.2); ok(c.front() == 0 and c.ghost.want[1] == c.now(0).piece, "with one chosen, another card under the mouse only lights up: the land still shows the chosen one"); var was: Array = c.at.duplicate(); await tap(KEY_E); await tap(KEY_X); ok(c.at[2] == was[2], "and turning and mirroring stay with it"); await move(home); await tap(KEY_ESCAPE); ok(c.pick < 0 and heard.is_empty(), "Esc lets it go"); c.chosen.disconnect(ear)
## The land that is promised: its water, its words, and the look over all of it.
func truths() -> void:
	for i in 3:
		if c.at[i] < 0: continue
		await until(func(): return c.fresh[i] == null); var d := c.now(i); var k = g.own_land.clone(); var p = k.add(d.card, d.mouth, d.turn, d.mirror); var real := {}; for n in p.cells: if k._watery(n): real[Grow.cell_of(n)] = true
		var here: Dictionary = c.blocks[i].soaked_cells(); ok(here.size() == real.size() and here.has_all(real.keys()), "%s: %d hexagons with water on the block, the same as in the land that comes" % [d.card, real.size()])
	var free := Rect2(0, 130, c.root.size.x, c.root.size.y - 130 - 200)
	for i in 3:
		if c.at[i] < 0: continue
		c.choose(i); await frames(); c.look_round(true); await nap(2.0); var spots: Array = [g.w.pos(g.w.land.castle)] + c.mouths.map(func(m): return g.w.pos(Grow.cell_of(g.own_land.gates[m].cell))) + c.ghost.stops; var out := spots.filter(func(q): return c.eye.is_position_behind(q) or not free.has_point(c.eye.unproject_position(q)))
		ok(out.is_empty(), "looking around with %s: castle, %d mouths and %d new gates are in sight, from %d away" % [c.cards[i].card, c.mouths.size(), c.ghost.stops.size(), c.rig.far]); ok(c.pins.all(func(q): return q.get_meta("tip").visible or not q.visible), "every sign points at its own gate"); c.look_round(false); await nap(0.2)
	c.pick = -1; c.fill(); c.show_card()
## Every other mouth can be clicked where its sign is, however the blocks hang.
func signs() -> void:
	for n in c.mouths.size():
		await move(Vector2(800, 150)); await nap(1.2)
		for q in c.pins.filter(func(x): return x.has_meta("bow")):
			var m: int = q.get_meta("mouth"); var r: Rect2 = q.get_meta("panel").get_global_rect(); var from := c.mouth; var clear := range(3).all(func(i): var h: Array = c.rest(i); return not Rect2(h[0] - h[2] / 2, h[1] - h[2] * 0.36, h[2], h[2] * 0.72).intersects(r)); ok(clear and inside(q.get_meta("panel")), "the sign of gate %d hangs clear of the blocks at %s" % [m, r.get_center().round()])
			for y in [0.25, 0.75]: await click(r.position + r.size * Vector2(0.5, y)); ok(c.mouth == m and c.pick < 0, "a click on it goes there"); c.go_mouth(from); await nap(1.2)
			break
		c.next_mouth()
func wait_still() -> void: await get_tree().create_timer(0.6, true, false, true).timeout
func finish(d: Dictionary, by: Callable) -> void:
	var o: Grow = g.own_land; var cells: int = g.w.h.size(); var heard := []; c.chosen.connect(func(a, b, t, m): heard.append([a, b, t, m])); c.closed.connect(func(): heard.append("closed")); await by.call()
	ok(heard == [[d.card, d.mouth, d.turn, d.mirror]], "the button adds exactly that: %s" % [heard]); ok(await until(func(): return heard.size() == 2), "the block lands, the camera goes home"); await frames(3)
	ok(not is_instance_valid(c) and g.cam.current and g.hud.root.visible and g.marks.visible and g.gates.all(func(x): return x.visible), "everything is as it was before"); ok(g.w.h.size() == cells + d.hexagons, "%d new hexagons, as promised" % d.hexagons)
	ok(o.mouths().size() == d.fronts and g.gates.size() == d.fronts and g.w.land.spawn.size() == d.fronts, "%d enemy gates, as promised" % d.fronts); ok(g.got.gates.map(func(i): return o.steps(i)) == Array(d.steps_after), "the road is as long as the card said: %s" % [d.steps_after])
	ok(g.w.land.spawn.all(func(s): return g.w.path(s, g.w.land.gate).size() > 2), "every gate has a road to the castle"); ok(g.is_processing() and get_tree().get_nodes_in_group("x").is_empty() and g.find_children("*", "SubViewport", true, false).size() == g.get_meta("views"), "nothing of the choice is left over")
func run() -> void:
	g = get_parent(); await frames(5); g.set_meta("views", g.find_children("*", "SubViewport", true, false).size()); await begin(); var home := Vector2(800, 150)
	if g.arg.smoke == "c": await accidents(); await signs(); print("BAD %d" % bad); get_tree().quit(1 if bad else 0); return
	if g.arg.smoke == "d": await truths(); print("BAD %d" % bad); get_tree().quit(1 if bad else 0); return
	if g.arg.smoke == "b": await many(); print("BAD %d" % bad); get_tree().quit(1 if bad else 0); return
	await move(home); ok(c.front() < 0 and not c.ghost.visible and not c.add_b.visible, "at first nothing is chosen"); await move(middle(c.faces[0])); ok(c.hot == 0 and c.ghost.visible and not c.add_b.visible, "pointing at a card shows its shape on the land")
	await move(home); await wait_still(); ok(c.front() < 0 and not c.ghost.visible, "and away again"); await move(Vector2(c.hang[2][0], c.hang[2][1])); ok(c.hot == 2, "pointing at the block itself does the same")
	await click(middle(c.faces[1])); ok(c.pick == 1, "a click chooses"); await wait_still(); ok(c.add_b.visible and inside(c.add_b), "the gold button appears"); await move(home); ok(c.front() == 1 and c.ghost.visible, "the chosen one stays when the mouse leaves"); await move(middle(c.faces[0])); ok(c.front() == 1 and c.pick == 1 and c.hot == 0, "and it stays when the mouse rests on another"); await move(home); words_fit()
	if not c.still:          # the new land puts itself together: the gate and its sign come last, and whoever hurries from card to card gets the last one whole
		await until(func(): return c.ghost.how >= 1.0 and c.ghost.task < 0, 6.0)
		for how in ["another card", "the same one turned", "turned once more"]:
			if how == "another card": c.choose(0)
			else: c.turn(1)
			var most := 0.0; var a := Time.get_ticks_msec(); await frames(1)
			while c.ghost.how < 1.0 and Time.get_ticks_msec() - a < 6000: most = maxf(most, c.gate_pins[0].modulate.a if c.ghost.how < 0.85 else 0.0); await frames(1)
			await frames(2); ok(c.ghost.how >= 1.0 and most == 0.0 and c.ghost.visible and c.gate_pins[0].modulate.a > 0.9, "%s: the land puts itself together in %.1f s, the sign of its gate comes last and does not blink before (%.2f)" % [how, (Time.get_ticks_msec() - a) / 1000.0, most])
		var low := 1.0; for i in 6: c.turn(1); await nap(0.35); low = minf(low, c.ghost.how)
		ok(low > 0.7, "turned in a hurry one still sees the land each time (%.2f)" % low); await until(func(): return c.ghost.how >= 1.0 and c.ghost.task < 0, 6.0)
		low = 1.0; for on in [true, false]: c.look_round(on); for i in 8: await frames(1); low = minf(low, c.ghost.how)
		ok(low >= 1.0 and c.gate_pins[0].modulate.a > 0.9, "looking round takes nothing apart (%.2f)" % low); await wait_still()
		for i in [2, 1, 0, 2, 1]: c.choose(i); await nap(0.12)
		ok(await until(func(): return c.ghost.how >= 1.0 and c.ghost.task < 0 and c.ghost.next_.is_empty(), 6.0) and c.ghost.want[1] == c.now(1).piece and c.ghost.body.mesh == LandGhost._cache[LandGhost.key_of(c.now(1).piece)][0], "from card to card in a hurry: the last one stands whole"); await wait_still()
	await move(c.faces[1].position + Vector2(50, 150)); ok(c.tip.visible and "steps" in c.tip_l.text, "the small signs say what they mean: %s" % c.tip_l.text); await move(home)
	await tap(KEY_1); ok(c.pick == 0, "1 chooses the first card"); var l := c.here(0); var d := c.now(0); var seen := {}
	for i in l.size(): seen[[c.now(0).turn, c.now(0).mirror]] = true; await tap(KEY_E)
	var one := seen.size(); ok(one > 1 and seen.keys().all(func(k): return k[1] == d.mirror), "E turns it through %d places" % one); ok(await until(func(): return c.fresh[0] == null), "the block follows"); ok(c.blocks[0].w.h.size() == c.now(0).hexagons, "and shows the same land as the shape")
	await tap(KEY_Q); var t: int = c.now(0).turn; await click(home, MOUSE_BUTTON_WHEEL_DOWN); ok(c.now(0).turn != t, "the wheel turns too"); await click(home, MOUSE_BUTTON_WHEEL_UP); ok(c.now(0).turn == t, "and back")
	if not c.flip_b.disabled: var mir: int = c.now(0).mirror; await tap(KEY_X); ok(c.now(0).mirror == -mir, "X mirrors"); await click(middle(c.flip_b)); ok(c.now(0).mirror == mir, "so does its button")
	await tap(KEY_LEFT); ok(c.pick == 2, "the left key goes round to the third card"); await tap(KEY_RIGHT); ok(c.pick == 0, "the right key back to the first"); await click(middle(c.look_b)); ok(c.around and not c.add_b.visible, "look around first"); await wait_still()
	ok(c.bar.visible and inside(c.bar) and c.blocks.all(func(b): return not b.visible), "blocks and cards step aside"); var lean_: float = c.want.lean; for held in [true, false]:
		var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_MIDDLE; e.pressed = held; e.position = Vector2(60, 60); Input.parse_input_event(e); await get_tree().process_frame; var f := InputEventMouseMotion.new(); f.relative = Vector2(0, -60) * get_viewport().get_final_transform().get_scale(); f.position = Vector2(60, 60); Input.parse_input_event(f); await get_tree().process_frame
	ok(absf(c.want.lean - lean_ + 9.6) < 0.2, "the held wheel tilts here too, and only while it is held"); await tap(KEY_ENTER); ok(not c.around and c.pick == 0 and is_instance_valid(c) and c.fly < 0, "Enter goes back to the choice and adds nothing")
	await tap(KEY_ESCAPE); ok(c.pick < 0 and not c.around, "Esc lets the card go"); await tap(KEY_ESCAPE); ok(g.hud.modal() and not c.around and is_instance_valid(c) and not c.sure, "Esc again opens the menu, it never skips the choice"); await tap(KEY_ESCAPE); ok(not g.hud.modal() and not c.around, "and closes it"); await tap(KEY_L); ok(c.around, "L looks around"); await tap(KEY_L); ok(not c.around, "and back")
	await pad(JOY_BUTTON_DPAD_RIGHT); ok(c.pick == 0, "the pad chooses"); ok(c.keys.any(func(k): return k[0].text == "LB"), "and the buttons show its letters"); await pad(JOY_BUTTON_DPAD_RIGHT); await pad(JOY_BUTTON_RIGHT_SHOULDER); await pad(JOY_BUTTON_Y); ok(c.pick == 1 and c.around, "the pad looks around"); await pad(JOY_BUTTON_B); ok(not c.around, "and comes back"); await wait_still(); await move(middle(c.add_b)); await finish(c.now(1), func(): await hold(func(on): await mouse(middle(c.add_b) if is_instance_valid(c) else Vector2.ZERO, on)))
	print("BAD %d" % bad); get_tree().quit(1 if bad else 0)
## Two open mouths, and a second choice right after the first.
func many() -> void:
	ok(c.mouths.size() > 1, "%d open mouths" % c.mouths.size()); var m := c.mouth; await move(Vector2(800, 150)); await tap(KEY_TAB); ok(c.mouth != m, "Tab goes to the other mouth"); await wait_still(); await wait_still(); await tap(KEY_TAB); ok(c.mouth == m, "and back"); await wait_still(); await wait_still()
	var other: Control = c.pins.filter(func(p): return p.get_meta("mouth") != m)[0]; ok(other.visible, "the other mouth has a sign"); await click(middle(other.get_meta("panel"))); ok(c.mouth != m, "a click on it goes there"); await wait_still()
	var none := range(3).filter(func(i): return c.at[i] < 0)
	if none: await click(middle(c.faces[none[0]])); ok(c.at[none[0]] >= 0 and c.pick == none[0], "a card that does not fit here leads to the mouth where it fits")
	else: await tap(KEY_2)
	var i := c.pick; ok(await until(func(): return c.fresh[i] == null), "its block is laid"); await finish(c.now(i), func(): await hold(func(on): await key(KEY_ENTER, on))); await begin(); await tap(KEY_3); await tap(KEY_E); await finish(c.now(2), func(): await hold(func(on: bool) -> void:
		if on: for b in c.blocks: b.assemble(Vector3.RIGHT)          # added while all three still put themselves together
		await joy(JOY_BUTTON_A, on)))
