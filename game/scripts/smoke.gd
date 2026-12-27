extends Node
## Plays the REAL game (screen, effects, workers walking) at high speed with real mouse clicks and keys: --smoke
var g: Node3D
static var replayed := false          ## the last step: "Again" has made the scene anew
static var bad := 0
func _ready() -> void: run.call_deferred()
func ok(c: bool, what: String) -> void:
	if not c: bad += 1
	print("ok   " if c else "FAIL ", what)
func wait(s: float) -> void: await get_tree().create_timer(s, true, false, true).timeout
func tap(k: Key) -> void: var e := InputEventKey.new(); e.keycode = k; e.pressed = true; Input.parse_input_event(e); await get_tree().process_frame; await get_tree().process_frame
## The hand goes to a hexagon. The view needs a moment to come to rest there (it leans until it sees over the hills): the mouse follows until it does.
var lay := Vector2.ZERO          ## where the mouse was last: a real one always says how far it came
func aim(v: Vector2i, at := Vector3.INF) -> void:
	if at == Vector3.INF: at = g.board.over(v)
	g.want = g.board.spot(v)
	for i in 6: g.aim_camera(1.0)
	var p := Vector2.INF
	for i in 10:
		var q: Vector2 = get_viewport().get_final_transform() * g.cam.unproject_position(at); if q.distance_to(p) < 0.4: return
		p = q; var e := InputEventMouseMotion.new(); e.position = p; e.global_position = p; e.relative = p - lay; lay = p; Input.parse_input_event(e); await get_tree().process_frame; await get_tree().process_frame
func click(v: Vector2i, b := MOUSE_BUTTON_LEFT, at := Vector3.INF) -> void:
	if at == Vector3.INF: at = g.board.over(v)
	await aim(v, at); var p: Vector2 = get_viewport().get_final_transform() * g.cam.unproject_position(at)
	for d in [true, false]: var e := InputEventMouseButton.new(); e.position = p; e.global_position = p; e.button_index = b; e.pressed = d; Input.parse_input_event(e); await get_tree().process_frame
func mouse(at: Vector2) -> void:
	var p: Vector2 = get_viewport().get_final_transform() * at
	for d in [true, false]: var e := InputEventMouseButton.new(); e.position = p; e.global_position = p; e.button_index = MOUSE_BUTTON_LEFT; e.pressed = d; Input.parse_input_event(e); await get_tree().process_frame
## The wheel held down, as a hand does it: it tilts and turns the view, two clicks bring back the usual one, and nothing else moves.
func wheel() -> void:
	var press_ := func(on: bool, twice := false): var e := InputEventMouseButton.new(); e.button_index = MOUSE_BUTTON_MIDDLE; e.pressed = on; e.double_click = twice; e.button_mask = MOUSE_BUTTON_MASK_MIDDLE if on else 0; e.position = Vector2(800, 400); Input.parse_input_event(e)
	var move := func(by: Vector2): var e := InputEventMouseMotion.new(); e.button_mask = MOUSE_BUTTON_MASK_MIDDLE; e.position = Vector2(800, 400); e.relative = by * get_viewport().get_final_transform().get_scale(); Input.parse_input_event(e)
	var steep := func() -> float: return rad_to_deg(asin(g.cam.global_basis.z.y))
	var middle_ := func() -> Vector3: var d: Vector3 = -g.cam.global_basis.z; return g.cam.position + d * (g.cam.position.y - 0.6) / -d.y
	g.want = g.home_view(); g.want_zoom = Daylight.PLAY; await wait(1.2); ok(absf(steep.call() - g.LEAN) < 3.0, "the usual view looks down at %.0f degrees" % steep.call())
	press_.call(true); await wait(0.05); ok(g.swinging and not g.dragging, "the wheel is held"); move.call(Vector2(0, 120)); await wait(1.2); ok(steep.call() > g.LEAN + 16.0, "mouse down: more from above, %.0f degrees" % steep.call())
	move.call(Vector2(0, -400)); await wait(1.2); ok(steep.call() < g.FLAT + 14.0 and steep.call() > 0.0, "mouse up: towards the horizon, %.0f degrees" % steep.call()); move.call(Vector2(0, 2000)); await wait(1.2); ok(steep.call() < 86.0 and steep.call() > 80.0, "never over the top: %.0f degrees" % steep.call())
	move.call(Vector2(0, -160)); await wait(1.2); var m: Vector3 = middle_.call(); for i in 10: move.call(Vector2(-40, 0)); await get_tree().process_frame
	await wait(1.2); ok(absf(rad_to_deg(g.yaw) - 88.0) < 1.0, "mouse to the left: a quarter turn, %.0f degrees" % rad_to_deg(g.yaw)); ok(m.distance_to(middle_.call()) < 4.0, "round the middle of the picture (it moved %.1f)" % m.distance_to(middle_.call()))
	press_.call(false); await wait(0.05); var l: float = g.want_lean; move.call(Vector2(50, 50)); await wait(0.1); ok(not g.swinging and g.want_lean == l, "let go, the view stays"); await tap(KEY_E); ok(absf(rad_to_deg(g.want_yaw) - 120.0) < 0.1, "E goes on to the next of the six directions"); await tap(KEY_Q); await tap(KEY_Q); ok(absf(g.want_yaw) < 0.01, "Q back")
	press_.call(true); press_.call(false); press_.call(true, true); press_.call(false); await wait(1.2); ok(absf(steep.call() - g.LEAN) < 3.0 and absf(g.yaw) < 0.01, "two clicks: the usual view again")
	g.want_lean = 67.0; g.keep_view("user://view_test.cfg"); g.want_lean = 30.0; g.swung = false; g.recall_view("user://view_test.cfg"); ok(g.want_lean == 67.0 and g.swung, "the chosen angle is there again in the next game"); DirAccess.remove_absolute(ProjectSettings.globalize_path("user://view_test.cfg")); g.want_lean = g.LEAN; g.lean = g.LEAN
	await tap(KEY_F11); ok(not Screen.full and Screen.says().ends_with("off"), "F11 leaves full screen"); g.keep_view("user://view_test2.cfg"); await tap(KEY_F11); g.recall_view("user://view_test2.cfg"); ok(not Screen.full, "and the next game knows it"); Screen.fill(true); DirAccess.remove_absolute(ProjectSettings.globalize_path("user://view_test2.cfg"))
	await wait(0.1); g.ways.finish(); g.ways._process(0.0); var land: MeshInstance3D = g.ways.sheet; ok(g.state == g.BUILD and land.visible and land.mesh.get_surface_count() == 1 and not g.marks.arrows.visible, "by day the land itself shows how they come"); Ways.arrows = true; await wait(0.1)
	var whole := true
	for i in mini(g.marks.routes.size(), 23):
		var on := {}; for c: Color in g.ways.own: if int(c.g + 0.5) & Ways.bit(i): on[c] = true
		whole = whole and on.size() >= (g.ways.whose[i].size() - 1) * 0.9
	ok(whole, "the signs lie on every way from its gate to its end")
	Ways.arrows = false; for same_age in [false, true]: exchanged(same_age)
	var on_road: Array = g.marks.routes; g.ways.begin(); g.ways.step = 1; g.ways.todo[0].call(); g.marks.routes = on_road.slice(0, 1); g.ways._process(0.0); g.ways.finish(); ok(g.ways.whose.size() == 1 + g.swim.lines.size() + g.flight.lines.size() and is_same(g.ways.whose[0], on_road[0][0]), "other routes in the middle of the laying: only the new ones lie there"); g.show_routes(); g.ways.finish(); g.ways._process(0.0); ok(g.ways.whose.size() == on_road.size() + g.swim.lines.size() + g.flight.lines.size() and land.visible, "and then all of them again"); Ways.arrows = true; await wait(0.1)
	ok(not land.visible and g.marks.arrows.visible and g.marks.arrows.multimesh.visible_instance_count > 0, "whoever wants arrows has them instead: %d" % g.marks.arrows.multimesh.visible_instance_count); Ways.arrows = false
	ok(not FileAccess.file_exists(g.VIEW) or FileAccess.get_modified_time(g.VIEW) < Time.get_unix_time_from_system() - 20, "a test does not touch the player's view")
## Another land takes the place of this one while the signs are being laid, one without a single hexagon of theirs: what is under way is dropped, and it begins anew when the routes fit again.
func exchanged(same_age: bool) -> void:
	var w: Ways = g.ways; var had: World = g.w; var other := World.new(); other.h = {}; other.age = had.age + (0 if same_age else 7); w.begin(); var many := w.todo.size(); w.step = 1; w.todo[0].call()
	g.w = other; g.board.w = other; w._process(0.0); w.finish(); ok(many > 1 and w.todo.is_empty() and w.step == 0 and not w.sheet.visible, "another land in the middle of the laying%s: nothing is laid on it (%d of %d, %d left, seen: %s)" % [" with the same age" if same_age else "", w.step, many, w.todo.size(), w.sheet.visible])
	g.w = had; g.board.w = had; w._process(0.0); ok(w.todo.size() >= many and w.step > 0, "back on its own land it begins anew"); w.finish(); w._process(0.0); ok(w.lies == had and w.sheet.visible and w.at.size() > 100, "and all of it lies there")
## What a night allows: a picked tower is made better with gold alone, by a click on its card or its key, as soon as the gold is there. Nothing else can be done.
func by_night() -> void:
	var h: Hud = g.hud; var rank_: int = g.rank; var had: Dictionary = g.res.duplicate(); g.rank = 4; g.workers = 0; g.pick(g.NOWHERE); await tap(KEY_1); ok(g.tool == "", "1 takes nothing into the hand"); await wait(0.6); ok(not h.deck.visible, "the bar has slid away")
	if not g.towers.values().any(func(x): return x.lvl == 1): g.put_tower("archer", g.w.h.keys().filter(func(v): return g.w.why_here("archer", v) == "")[0], true)          # the bot has made all of his better already
	var t: Tower = g.towers.values().filter(func(x): return x.lvl == 1)[0]; var c: Dictionary = g.up_cost(t); for k in Data.RES: g.res[k] = 900
	g.res.gold = 0; h.changed(); g.pick(t.cell); await wait(0.2); ok(h.pick_b.a.disabled and h.pick_b.b.disabled, "no gold: both cards are grey"); g.res.gold = c.gold; var got: int = g.stats.gold; await wait(0.2); ok(not h.pick_b.b.disabled, "the gold has come in: they wake up")
	await mouse(h.pick_b.b.get_global_rect().get_center()); ok(t.lvl == 2 and t.picks == ["b"] and g.res.gold == g.stats.gold - got and g.workers == 0 and scaffolds() == 0, "a click makes it better, for %d gold and no worker (%s, level %d %s, %d gold, %d scaffolds)" % [c.gold, t.id, t.lvl, t.picks, g.res.gold, scaffolds()])
	g.res.gold = 900; await wait(0.6); await tap(KEY_1); ok(t.lvl == 3 and t.picks == ["b", "a"], "and so does its key")
	g.workers = 5; var many: int = g.towers.size(); var free: Vector2i = g.w.h.keys().filter(func(u): return g.w.why_here("archer", u) == "")[0]; ok(not g.use("archer", free) and not g.use("raise", free) and not g.raise_rank() and not g.can_hire() and not g.can_trade() and not SkillTree.can_open(h), "no building, digging, raising, hiring, trading, learning")
	await tap(KEY_DELETE); g.remove(t.cell); ok(g.towers.size() == many and h.down_b == null, "and nothing is taken down"); g.workers = 0; g.pick(g.NOWHERE); g.rank = rank_; g.res = had; h.changed()
func upright() -> bool: return g.castle.transform.is_equal_approx(g.life.stands) and g.castle.scale.is_equal_approx(Vector3.ONE) and g.castle.visible
## By night: ten blows in one frame do not bend the castle; under 50 health it smokes, mended it does not.
func walls() -> void:
	var had: float = g.hp; var gone: int = g.through; g.hp = 55.0; var l := []; for i in 10: g.spawn([0.0, "goblin", 0, 1.0, "", ""]); l.append(g.foes[-1])
	for f in l: g.foe_hits(f)
	var least := 1.0; var t0 := Time.get_ticks_msec(); while Time.get_ticks_msec() - t0 < 300: await get_tree().process_frame; least = minf(least, g.castle.scale.y)
	await wait(0.7); ok(least < 0.99 and least > 0.94 and upright(), "ten blows in one moment: the castle gives (%.3f), and a second later it stands as before: %s" % [least, g.castle.scale]); ok(g.hp < 50.0 and g.life.fire.visible and g.life.fire.get_instance_shader_parameter("on") == 1.0, "castle %d: it smokes" % g.hp)
	g.hp = 50.0; g.life.fresh(); await wait(0.8); ok(not g.life.fire.visible, "mended to 50 it does not"); g.hp = had; g.through = gone
	g.life.look_round(); var n: int = g.life.flies.multimesh.visible_instance_count; ok(n > 0 and n <= Deck.look("fireflies"), "%d fireflies over woods and banks" % n)
## By day: every farm, lumber camp and mine that stands smokes, up to ten of them, and one that is taken down does not.
func hearths() -> void:
	g.life.look_round(); var l: Array = g.works.keys().filter(func(v): return g.works[v].id in Life.ROOFS and g.works[v].node.visible); var n: int = g.life.smoke.multimesh.visible_instance_count; ok(n == mini(l.size(), Life.COLUMNS) * Life.PUFFS, "%d workplaces, %d puffs of smoke" % [l.size(), n])
	if l: g.remove(l[0]); g.life.look_round(); ok(g.life.smoke.multimesh.visible_instance_count == mini(l.size() - 1, Life.COLUMNS) * Life.PUFFS, "one is taken down, its smoke goes with it")
	var m: Dictionary = g.save(); var whole_: float = m.hp; m.hp = 30.0; g.restore(m); await wait(0.8); ok(g.life.fire.visible and upright(), "a day taken up again at 30 health: the castle smokes")
	m.hp = whole_; g.restore(m); await wait(0.8); ok(not g.life.fire.visible, "and whole again it does not")
func inside(c: Control) -> bool: return g.hud.root.get_global_rect().grow(0.1).encloses(c.get_global_rect())          # (a hair for rounding)
func press(b: Button) -> void: b.pressed.emit(); await get_tree().process_frame
## Open ground beside the road that may be raised and lies in the picture.
func clear_ground() -> Vector2i:
	var l: Array = g.w.h.keys().filter(func(v): return not v in Valley.TRY.values() and Hex.dist(v, Valley.TRY.tower) in range(3, 7) and g.why_not("raise", v) == ""); l.sort_custom(func(a, b): return Hex.dist(a, Valley.TRY.tower) < Hex.dist(b, Valley.TRY.tower) or Hex.dist(a, Valley.TRY.tower) == Hex.dist(b, Valley.TRY.tower) and a < b); return l[0]
## Where the test puts a big tower ("big": four free, dry, level hexagons below the rock, off every road) and where just one of the four lies a level off ("uneven"): [column, row, turn].
## The land may name them in Valley.TRY; if it does not, the nearest ones to the castle that the mouse sees well are taken.
static func ground_for(w: World, what: String) -> Array:
	if Valley.TRY.has(what): return Valley.TRY[what]
	var best := []; var least := INF; var on := {}; var used: Array = Valley.TRY.values()
	for s in w.land.spawn: for k in [[1, false], [2, false], [1, true]]: for v in w.path(s, w.land.gate, k[0], k[1]): on[v] = true
	for v: Vector2i in w.h: for c in 6:
		var foot := Hex.stand("rhombus", v, c); var bad := w.misfits("knight", foot); var far := Hex.middle(foot).distance_to(Hex.centre(w.land.gate))
		if far >= least or far < 7.0 or (bad.is_empty() if what == "uneven" else not bad.is_empty()) or (what == "uneven" and not (bad.size() == 2 and bad.why.begins_with("Needs four") and bad.why.ends_with("the red one"))): continue
		if foot.any(func(u): return on.has(u) or used.has(u) or World.look(w.h[u]) >= 3 or [2, 3, 4].any(func(d): return w.h.get(Hex.next(u, d), 0) > w.h[u] + int(u != v))): continue          # nothing in front hides it from the mouse
		least = far; best = [v.x, v.y, c]
	return best
## The middle of the ground a tower would cover: there the hand holds it.
func middle_of(on: Array[Vector2i]) -> Vector3: var m := Hex.middle(on); return Vector3(m.x, g.board.over(on[0]).y, m.y)
func turn_to(n: int) -> void:
	while g.side != n: g.turn_tool()
func take(id: String) -> void: g.hold(""); g.hold(id); await get_tree().process_frame          # (which key lies on which card is the bar's own affair)
## A big tower: lies under the mouse, turns with R, says what is wrong, takes four hexagons, and is one tower whichever of them is clicked.
func big_towers() -> void:
	var t := {"big": ground_for(g.w, "big"), "uneven": ground_for(g.w, "uneven")}; var v := Vector2i(t.big[0], t.big[1]); var on := Hex.stand("rhombus", v, t.big[2]); var u := Vector2i(t.uneven[0], t.uneven[1]); var off := Hex.stand("rhombus", u, t.uneven[2]); g.workers = 9; g.rank = 4
	for k in Data.RES: g.res[k] = 900
	var peak: Vector2i = g.w.h.keys().reduce(func(p, q): return q if g.w.h[q] > g.w.h[p] or (g.w.h[q] == g.w.h[p] and Hex.centre(q).distance_to(Valley.LOOK) < Hex.centre(p).distance_to(Valley.LOOK)) else p); await aim(peak); ok(g.hover == peak, "the mouse finds the highest hexagon, level %d" % g.w.h[peak])
	await in_hand(v); await take("knight"); turn_to(t.uneven[2]); await aim(u, middle_of(off)); ok(g.hover == u and g.why.ends_with("the red one") and g.red.size() == 2, "uneven ground: %s [%s, wanted %s]" % [g.why, g.hover, t.uneven]); ok(painted() == 4 and g.marks.edge.mesh == null, "only its four hexagons are painted, the red one is the only red thing"); await click(u, MOUSE_BUTTON_LEFT, middle_of(off)); ok(g.workers == 9 and not g.w.occ.has(u), "and it does not go there")
	turn_to(t.big[2]); await aim(v, middle_of(on)); await wait(0.3); ok(g.hover == v and g.why == "" and g.ghost.visible and Vector2(g.ghost.position.x, g.ghost.position.z).distance_to(Hex.middle(on)) < 0.02, "its preview stands in the middle of its ground (%s)" % g.why); ok(g.marks.more.filter(func(m): return m.visible).size() == 3 and g.marks.hover.visible, "with four hexagons marked")
	g.res.gold = 10; g.refresh_marks(); ok(g.why.begins_with("You need") and g.red.is_empty() and painted() > 4, "without the money a good place still looks good: %s" % g.why); g.res.gold = 900; g.refresh_marks()
	await click(v, MOUSE_BUTTON_LEFT, middle_of(on)); ok(g.towers.has(v) and on.all(func(x): return g.w.occ.has(x) and g.tower_at(x) == g.towers[v]), "a click builds it on all four"); ok(g.workers == 8 and g.res.gold == 900 - Data.TOWERS.knight.cost.gold and g.towers[v].side == t.big[2], "for one worker and one price, turned as it was in the hand"); await wait(0.6); ok(g.hud.hint.text.begins_with("Building. ") or g.tool == "", "a new giant is good news on all its ground: %s [%s %s %s]" % [g.hud.hint.text, g.hover, g.marks.fresh, g.why])
	if g.tool != "": await tap(KEY_ESCAPE)
	await wait(3.0); ok(g.towers[v].visible, "the worker finished it"); await aim(v); ok(g.marks.hover.position.y > g.board.y_of(v) + 0.18, "its hexagons are marked on top of the paving")
	for k in [0.15, 0.5, 0.95]: g.pick(g.NOWHERE); var y: float = g.towers[v].tall * k; await click(v, MOUSE_BUTTON_LEFT, g.towers[v].position + Vector3(0, y, 0)); ok(g.picked == v, "a click on the statue picks it, %.1f above its feet" % y)
	var hit := blow(g.towers[v]); ok(hit[0] == hit[1] and hit[1] > 0, "one blow strikes all %d hexagons before it" % hit[1]); g.pick(g.NOWHERE); await click(on[2]); ok(g.picked == v and g.hud.info.visible, "clicking another of its hexagons opens its panel"); await tap(KEY_1); ok(g.towers[v].lvl == 2, "and 1 takes the first card of its next step"); await wait(2.5)
	await tap(KEY_ESCAPE); ok(on.all(func(x): return g.why_not("raise", x) != "" and g.why_not("lower", x) != ""), "its ground stays as it is"); var kept: Dictionary = g.save(); await click(on[1]); await tap(KEY_DELETE); ok(g.towers.has(v) and g.hud.down_b.text.begins_with("Really"), "an upgraded giant is only taken down when it is said twice"); await wait(0.5); await tap(KEY_DELETE); ok(not g.towers.has(v) and not on.any(func(x): return g.w.occ.has(x)), "Delete takes it down, all of it"); ok(g.workers == 9, "and both workers of that day are free again, the builder's and the upgrade's")
	g.restore(kept); await wait(0.3); ok(g.towers.has(v) and on.all(func(x): return g.tower_at(x) == g.towers[v]) and g.towers[v].lvl == 2 and g.towers[v].side == t.big[2], "a day that is started again puts it back as it stood, turned as it was")
	g.remove(v); g.workers = 3; kept = g.save(); ok(g.use("knight", v, t.big[2]) and scaffolds() == 1, "a scaffold goes up"); await wait(0.2); g.restore(kept); await wait(3.0); ok(scaffolds() == 0 and g.towers.is_empty() == kept.towers.is_empty() and not g.w.occ.has(v), "started again while they build: no scaffold stays behind"); g.workers = 3
	await dig_beside(v, t.big[2]); await ranks(); await twice()
## All twelve in the hand over free ground: R turns ground and reach, Shift+R turns them back; the tower lies under the mouse and never jumps to and fro while the mouse goes one way.
func in_hand(v: Vector2i) -> void:
	var at := middle_of(Hex.stand("rhombus", v)); g.side = 0
	for id: String in Commanders.towers():
		var shape: String = Data.shape(id); await take(id); if g.side != 0: g.side = 0
		await aim(v, at); var bad_ := []; var fits := 0
		for n in 6:
			var on := Hex.stand(shape, g.hover, g.side); if g.side != n or g.at_mouse.distance_to(Hex.middle(on)) > 1.75: bad_.append([n, g.side, g.hover, snappedf(g.at_mouse.distance_to(Hex.middle(on)), 0.01)])
			if g.red.is_empty():          # without a window nobody can read back what is painted where, but how much is painted and how much of the road it hits
				var sees := Tower.cells_for(g.w, id, on, g.side, Tower.reach_of(id)); var road: Dictionary = g.their_road(); var hit := sees.keys().filter(func(u): return road.has(u) and not on.has(u)).size(); var all := sees.duplicate()
				if on.size() > 1: for u in on: all[u] = 0          # (one hexagon alone has its ring, no colour)
				fits += 1; if g.hits != hit or painted() < all.size(): bad_.append("turn %d hits %d, says %d; %d painted of %d" % [n, hit, g.hits, painted(), all.size()])
			await tap(KEY_R)
		ok(bad_.is_empty() and g.side == 0, "%s in the hand: six times R, each time the ground lies under the mouse and the reach has turned (%d turns fit); then it stands as before %s" % [id, fits, bad_])
		await back(); ok(g.side == 5, "Shift+R turns it back"); await tap(KEY_R)
		var seen: Array[Vector2i] = []; var far := 0.0; var again := 0
		for i in 60:          # the mouse goes six steps over the land in a straight line
			g.at_mouse = Hex.centre(v) + Vector2(i * 0.1 - 3.0, i * 0.037 - 1.0); g.hover = g.anchor_for(Hex.at(g.at_mouse.x, g.at_mouse.y)); far = maxf(far, g.at_mouse.distance_to(Hex.middle(Hex.stand(shape, g.hover, g.side))))
			if seen.is_empty() or seen[-1] != g.hover: again += int(g.hover in seen); seen.append(g.hover)
		ok(far <= 1.75 and seen.size() <= 12 and again == 0, "%s: the middle of its ground is never further than %.2f from the mouse, %d places on the way, %d times back to one it had left" % [id, far, seen.size(), again]); g.hover = g.NOWHERE
	g.hold(""); g.side = 0; await tap(KEY_R); ok(g.side == 0, "with empty hands R turns nothing")
	await take("raise"); await tap(KEY_R); ok(g.side == 0 and g.tool == "raise", "nor with the spade"); g.hold("")
func back() -> void: var e := InputEventKey.new(); e.keycode = KEY_R; e.shift_pressed = true; e.pressed = true; Input.parse_input_event(e); await get_tree().process_frame; await get_tree().process_frame
## Land that is dug beside a large tower: nothing of its own ground moves, and what it sees follows the land.
func dig_beside(v: Vector2i, turn: int) -> void:
	var kept: Dictionary = g.save(); g.workers = 30; for k in Data.RES: g.res[k] = 5000
	var spot := ground_for_all("cannon"); ok(spot.size() == 3, "there is ground for a bear"); if spot.is_empty(): return
	g.use("cannon", Vector2i(spot[0], spot[1]), spot[2]); g.finish_orders(); var t: Tower = g.towers[Vector2i(spot[0], spot[1])]; var n := 0; var wrong := 0; var was := t.foot.map(func(u): return g.w.h[u])
	for u: Vector2i in g.w.h.keys().filter(func(u): return Hex.dist(u, t.cell) <= 3 and not u in t.foot):
		for id in ["raise", "raise", "lower"]:
			if g.why_not(id, u) != "": continue
			g.use(id, u); g.catch_up(); n += 1; if t.cells != Tower.cells_for(g.w, "cannon", t.foot, t.side, t.base_range()): wrong += 1
		g.workers = 30
	ok(n > 10 and wrong == 0 and was == t.foot.map(func(u): return g.w.h[u]), "%d digs beside it: it always knows what it sees, its own ground stays" % n); g.finish_orders(); g.restore(kept); await wait(0.4)
## The nearest free ground for any tower: [column, row, turn].
func ground_for_all(id: String) -> Array:
	var best := []; var least := INF
	for v: Vector2i in g.w.h: for c in 6:
		var far := Hex.middle(Hex.stand(Data.shape(id), v, c)).distance_to(Hex.centre(g.w.land.gate)); if far < least and g.why_not(id, v, c) == "": least = far; best = [v.x, v.y, c]
	return best
## Two presses right behind each other: a tower is built once, also when the pointer is off its middle; digging twice digs twice.
func twice() -> void:
	var kept: Dictionary = g.save(); var at: Vector2i = Valley.TRY.tower; g.hold(""); g.workers = 9; for k in Data.RES: g.res[k] = 5000
	var h0: int = g.w.h[at]; ok(g.towers.has(at), "a tower stands there")
	for q in [["raise", 1], ["lower", -1]]:
		g.hold(q[0]); await aim(at); var h1: int = g.w.h[at]; var since := Time.get_ticks_msec(); await click(at); await click(at); ok(g.w.h[at] == h1 + 2 * q[1], "%s twice under a tower, %d ms: %d -> %d" % [q[0], Time.get_ticks_msec() - since, h1, g.w.h[at]])
	ok(g.w.h[at] == h0, "and all is as before"); var built := 0; var more := 0; var spot := Vector2i(30, 13); g.hold("")
	for i in 12:
		g.restore(kept); await wait(0.1); g.workers = 9; for k in Data.RES: g.res[k] = 5000
		var n: int = g.towers.size(); g.hold("pikes"); g.side = 5; var p: Vector3 = g.board.over(spot) + Vector3(0.84, 0, 0).rotated(Vector3.UP, i * TAU / 12); await click(spot, MOUSE_BUTTON_LEFT, p); var one: int = g.towers.size() - n; await click(spot, MOUSE_BUTTON_LEFT, p); built += one; more += g.towers.size() - n - one; g.hold("")
	ok(built >= 8 and more == 0, "a Pike Wall pressed twice off its middle: built %d of 12 times, a second one %d times" % [built, more]); g.restore(kept); await wait(0.3)
## The castle's rank opens the towers of its tier: what it costs, when it refuses, that it is kept.
func ranks() -> void:
	var kept: Dictionary = g.save(); g.rank = 1; g.workers = 3; for k in Data.RES: g.res[k] = 5000
	var at := {}; for id: String in Commanders.towers(): at[id] = ground_for_all(id) if Data.tier(id) == 1 else at_rank(id)
	ok(Commanders.towers().all(func(id): return at[id].size() == 3), "the first valley has ground for every tower: %s" % at); var open := func() -> Array: return Commanders.towers().filter(func(id): return g.why_not(id, Vector2i(at[id][0], at[id][1]), at[id][2]) == "")
	var low: Array = Hud.tower_ids(1); ok(open.call().size() == low.size() and open.call().all(func(id): return id in low) and g.why_not("knight", Vector2i(at.knight[0], at.knight[1]), at.knight[2]) == "Raise the castle: Guard", "a small castle builds the towers of its tier, and says why not more")
	for r in [2, 3, 4]:
		var c: Dictionary = g.rank_cost(); for k in c: ok(c[k] == int(round(Data.RANKS[r][k] * (Data.RANKS_FIRST if g.run == null else 1.0) / 5.0)) * 5, "%s costs %d %s" % [Data.TIERS[r], c[k], k])
		var purse: Dictionary = g.res.duplicate(); g.res.gold = c.gold - 1; ok(not g.raise_rank() and g.rank == r - 1 and g.why_not_rank() == "You need 1 more gold.", "one gold short: %s" % g.why_not_rank()); g.res = purse.duplicate(); g.workers = 0; ok(not g.raise_rank() and g.why_not_rank() == "No workers left today", "nobody free: %s" % g.why_not_rank()); g.workers = 3
		var s: int = g.state; g.state = g.NIGHT; ok(g.why_not_rank() == "Only by day" and not g.raise_rank(), "not by night"); g.state = s
		if r == 3: g.set_process(false); g.later(g.hud.deal_jobs()); g.soon.pop_front().call(); await get_tree().process_frame; await get_tree().process_frame          # the first moment of a day: the old bar is gone, the new one not there yet
		ok(g.raise_rank() and g.rank == r and g.workers == 2 and c.keys().all(func(k): return g.res[k] == purse[k] - c[k]), "the castle is %s: the price is paid, one worker is busy" % Data.TIERS[r]); ok(open.call().size() == Commanders.towers().filter(func(id): return Data.tier(id) <= r).size(), "and %d towers are open at once" % open.call().size()); g.workers = 3
		if r == 3: g.set_process(true); ok(g.hud.tabs.size() == 4 and g.hud.tier == 3 and is_instance_valid(g.hud.tier_name), "raised while the bar was still being laid out: it shows the new towers")
	ok(g.rank_cost().is_empty() and not g.raise_rank() and g.why_not_rank() == "Highest rank already", "higher it does not go"); g.rank = 3; var m: Dictionary = g.save(); g.rank = 1; g.restore(m); await wait(0.2); ok(g.rank == 3, "the day that is tried again knows the rank"); g.restore(kept); await wait(0.3)
func at_rank(id: String) -> Array: var r: int = g.rank; g.rank = 4; var o := ground_for_all(id); g.rank = r; return o
## The two cards of the next step: whole, side by side, off the horn; the pointer on one shows what it brings, in the panel and on the land.
func choices(b: Button) -> void:
	await wait(0.1); var h: Hud = g.hud; var a: Button = h.pick_b.a; var t: Tower = g.towers[g.picked]; ok(inside(a) and inside(b) and a.size == b.size and a.global_position.y == b.global_position.y and a.get_global_rect().end.x < b.global_position.x and not h.info.get_global_rect().intersects(h.horn_pic.get_global_rect().grow_individual(0, -26, 0, 0)), "two cards side by side, and the panel keeps off the horn: %s" % h.info.get_global_rect())
	for q: Button in [a, b]: for l: Label in q.find_children("*", "Label", true, false): if not Rect2(Vector2.ZERO, q.size).encloses(Rect2(l.get_global_rect().position - q.global_position, l.size)): ok(false, "'%s' leaves its card" % l.text)
	var was: String = h.nexts.dmg.text; await aim_at(b); ok(h.nexts.range.text == str(t.base_range() + 1) and g.marks.gain.mesh != null and h.nexts.dmg.text == "%d" % t.as_if(g.w, 2, ["b"]).dmg and h.nexts.dmg.text != was, "the pointer on Longbow: one reach more, the new ground in green, %s an arrow instead of %s" % [h.nexts.dmg.text, was]); await aim_at(a); ok(h.nexts.many.text == "2" and h.nexts.range.text == "" and h.nexts.dmg.text == "%d" % t.as_if(g.w, 2, ["a"]).dmg, "on Second Archer: two of them, %s an arrow" % h.nexts.dmg.text); await aim_at(h.horn); ok(h.nexts.many.text == "" and h.nexts.range.text == "", "away from them: only what the level brings")
	ok(h.info_box.find_child("Seals", true, false).get_child_count() == g.best_level() - 1 and h.info_box.find_child("Knows", true, false) != null, "a seal for each step, and signs of what it has an answer to")
func aim_at(c: Control) -> void: var e := InputEventMouseMotion.new(); e.position = get_viewport().get_final_transform() * c.get_global_rect().get_center(); e.global_position = e.position; Input.parse_input_event(e); await wait(0.1)
## What the two testers of 22 December found, so that it stays mended.
func books() -> void:
	var kept: Dictionary = g.save(); g.hold(""); g.pick(g.NOWHERE); g.workers = 5; g.res.gold = 900; g.res.wood = 900; g.hud.changed(); var free_: Array = g.w.h.keys().filter(func(v): return g.why_not("archer", v) == "" and g.w.skin(v) == 0); free_.sort_custom(func(a, b): return Hex.dist(a, Valley.TRY.tower) < Hex.dist(b, Valley.TRY.tower)); var v: Vector2i = free_[0]
	if g.hud.has_method("show_tier"): g.hud.show_tier(1)          # the test of the ranks left the bar at the Legends
	await wait(0.5); var card: Vector2 = g.hud.cards.archer.b.get_global_rect().end - Vector2(40, 30); var since := Time.get_ticks_msec(); await mouse(card); await mouse(card)
	if Time.get_ticks_msec() - since < 330: ok(g.tool == "archer", "a double click on a card takes the building once")
	else: print("     (too slow just now for a double click: %d ms)" % (Time.get_ticks_msec() - since)); g.hold(""); g.hold("archer")
	await wait(0.4); await mouse(card); ok(g.tool == "", "a later click puts it back"); await tap(KEY_1); await tap(KEY_1); ok(g.tool == "", "and so does the same key pressed twice")
	await tap(KEY_L); ok(g.hud.modal() and g.hud.window.get_meta("cards", {}).size() == Commanders.towers().size(), "L shows all %d towers on one sheet" % Commanders.towers().size()); await tap(KEY_ESCAPE); ok(not g.hud.modal() and g.tool == "", "Escape closes it"); await tap(KEY_Z); ok(g.hud.tier == 1 and g.hud.page == (1 if g.hud.pages(1).size() > 1 else 0), "Z turns the page, if there is another"); g.hud.show_tier(1)
	g.use("archer", v, 0); g.use("archer", free_[8], 0); await tap(KEY_DELETE); ok(g.crew.size() == 2, "Delete with nothing chosen leaves the workers alone"); g.remove(v); ok(g.crew.size() == 1 and not g.towers.has(v) and g.workers == 4, "taking one down does not hurry the other"); g.remove(free_[8]); ok(g.workers == 5, "every worker is back")
	g.use("archer", v, 0); g.finish_orders(); g.pick(v); await tap(KEY_U); ok(g.towers[v].lvl == 1 and g.towers[v].picks == [], "U alone picks nothing"); await tap(KEY_2); await wait(0.45); await tap(KEY_1); ok(g.towers[v].picks == ["b", "a"] and g.tool == "", "2 and 1 take the second card, then the first: %s" % [g.towers[v].picks]); g.finish_orders(); g.hud.nudge_t = 0.0; await tap(KEY_U); ok(g.hud.hint.text == "Fully upgraded", "U on a finished tower answers: %s" % g.hud.hint.text)
	g.towers[v].dealt = 7.0; g.stats.gold = 50; var before: Dictionary = g.save(); g.towers[v].dealt = 99.0; g.stats.gold += 70; g.stats.slain += 9; g.restore(before); ok(g.stats.gold == 50 and g.towers[v].dealt == 7.0 and g.towers[v].hands == 3, "a day that is tried again forgets what the lost try had won")
	g.workers = 4; g.use("farm", Valley.TRY.farm, 0); g.finish_orders(); g.works[Valley.TRY.farm].day = g.day - 1; g.workers = g.worker_total(); g.remove(Valley.TRY.farm); ok(g.workers == g.worker_total(), "an old farm takes its own worker along: %d of %d" % [g.workers, g.worker_total()])
	var by_table: Array = g.w.h.keys().filter(func(u): return g.w.why_here("mine", u) == "" and g.w.near(u, g.w.footing) == 0); ok(by_table.size() > 0 and by_table.all(func(u): return g.w.faces(u) > 0), "a mine also stands beside a table mountain (%d places)" % by_table.size())
	g.restore(kept); await wait(0.3)
func painted() -> int: return g.marks.fills.multimesh.instance_count
func scaffolds() -> int: return g.get_children().filter(func(n): return n.scene_file_path.ends_with("scaffold.glb")).size()
## One enemy on each hexagon beside the knight, one blow: [how many it struck, how many there were].
func blow(t: Tower) -> Array:
	var all := []
	for u: Vector2i in t.cells: var f := Foe.new(); g.add_child(f); var p: Array[Vector2i] = [u]; f.setup("troll", p); f.place(g); g.foes.append(f); all.append(f)
	t.target = all[0]; g.tower_fires(t); var n := all.filter(func(f): return f.hp < f.full).size(); t.target = null; t.dealt = 0.0
	for f in all: g.foes.erase(f); f.queue_free()
	return [n, all.size()]
## The slow and certain answers the quick ones of the game are held against: along the line of sight in tiny steps.
func first_ground(m: Vector2) -> Vector2i:
	var o: Vector3 = g.cam.project_ray_origin(m); var d: Vector3 = g.cam.project_ray_normal(m); var start := o + d * maxf(((g.TOP + 1) * Hex.LEVEL - o.y) / d.y, 0)
	for i in 24000:
		var p := start + d * (i * 0.005)
		var v := Hex.at(p.x, p.z)
		if p.y <= maxf(g.board.y_of(v), Hex.WATER): return v
	return g.NOWHERE
func covered(p: Vector3, own: Vector2i) -> bool:
	var back: Vector3 = (g.cam.position - p).normalized()
	for i in range(1, 400):
		var q := p + back * i * 0.1; var v := Hex.at(q.x, q.z)
		if q.y > (g.TOP + 1) * Hex.LEVEL: return false
		if v != own and q.y < g.board.y_of(v) and (not g.w.land.under.has(v) or q.y > g.board.y_of(v) - 0.8): return true
	return false
## The mouse all over the picture, and on every building of the showpiece valley from its foot to its top.
func mouse_everywhere() -> void:
	g.hold(""); g.pick(g.NOWHERE); var size: Vector2 = g.get_viewport().get_visible_rect().size; var n := 0; var wrong := 0
	for look in [[Valley.LOOK, 38.0], [Hex.centre(g.w.land.castle), 20.0]]:
		g.want = Vector3(look[0].x, 0, look[0].y); g.want_zoom = look[1]; g.aim_camera(1.0); g.aim_camera(1.0)
		for y in 18: for x in 32:
			var m := size * Vector2((x + 0.37) / 32, (y + 0.41) / 18)
			if g.cam.project_ray_normal(m).y > -0.05: continue
			var a: Vector2i = g.ground_at(g.cam.project_ray_origin(m), g.cam.project_ray_normal(m)); var b := first_ground(m); n += 1; wrong += int(a != b)
			if a != b: print("     at %s: %s, truly %s, levels %s %s" % [m.round(), a, b, g.board.level(a), g.board.level(b)])
	ok(n > 700 and wrong <= n * 0.003, "the mouse finds the hexagon under it: %d wrong of %d" % [wrong, n])
	var kept: Dictionary = g.save(); var was: int = g.day; g.day = 2; g.rank = 4; g.workers = 60; for k in Data.RES: g.res[k] = 9000
	for v in g.towers.keys() + g.works.keys(): g.remove(v)
	var put := []; for s in Valley.SHOW: if s[0] != "raise" and g.use(s[0], Vector2i(s[1], s[2]), s[4] if s.size() > 4 else 0): put.append([s[0], Vector2i(s[1], s[2])])
	g.finish_orders(); await wait(1.0); var hits := 0; var missed := []; g.want_zoom = 30.0
	for s in put:
		var t: Node3D = g.towers[s[1]] if g.towers.has(s[1]) else g.works[s[1]].node; var tall: float = g.towers[s[1]].tall if g.towers.has(s[1]) else g.works[s[1]].tall
		g.want = t.position; g.aim_camera(1.0); g.aim_camera(1.0)
		for y in [0.1, 0.5, 0.9, 1.3]:
			if y > tall: continue
			g.mouse = g.cam.unproject_position(t.position + Vector3(0, y, 0)); var got: Vector2i = g.under_mouse(); var other: Node3D = g.towers[got] if g.towers.has(got) else g.works[got].node if g.works.has(got) else null
			if got == s[1]: hits += 1
			elif not (other and other.position.distance_to(g.cam.position) < t.position.distance_to(g.cam.position) - 0.5) and not covered(t.position + Vector3(0, y, 0), s[1]): missed.append("%s %s %.1f gives %s" % [s[0], s[1], y, got])          # a building or higher ground in front of it may take the click
	ok(put.size() > 12 and missed.is_empty(), "every building is found where it is clicked: %d of %d buildings, %d clicks %s" % [put.size(), Valley.SHOW.size(), hits, missed]); g.day = was; g.restore(kept); await wait(0.3)
func run() -> void:
	if replayed: g = get_parent(); await wait(0.6); ok(g.state == g.BUILD and g.day == 0 and g.towers.is_empty() and not g.hud.modal(), "Again: the First Valley from its first day, without the title"); print("SMOKE failures: ", bad); get_tree().quit(1 if bad else 0); return
	g = get_parent(); await wait(0.3); if not Run.kept().is_empty(): Run.forget(); get_tree().reload_current_scene(); return          # left over from another test: the title would offer to go on
	ok(g.state == g.TITLE and g.hud.modal(), "title card is up"); await tap(KEY_ENTER); ok(g.state == g.BUILD, "Enter begins day 1")
	await wait(0.3); await tap(KEY_1); ok(g.tool == "archer", "1 takes the archer in hand"); await aim(Valley.TRY.tower); ok(g.ghost and g.ghost.visible, "a preview stands on the hexagon"); await click(Valley.TRY.tower); ok(g.towers.has(Valley.TRY.tower), "a click builds it"); ok(g.workers == 3 and g.res.gold == Data.START.gold - Data.TOWERS.archer.cost.gold and g.res.wood == Data.START.wood - Data.TOWERS.archer.cost.wood, "one worker, 60 gold, 15 wood spent"); ok(g.hud.hint.text.begins_with("Building. "), "a new tower is good news, not 'Already built on'")
	var word: String = g.hud.hint.text; await click(Valley.TRY.tower); ok(g.hud.hint.text == word and g.workers == 3, "a second press right behind says and does nothing")
	if g.tool != "": await click(Valley.TRY.tower, MOUSE_BUTTON_RIGHT)
	ok(g.tool == "", "right-click puts it away"); await wait(2.5); ok(g.towers[Valley.TRY.tower].visible, "the worker finished it")
	await click(Valley.TRY.tower); ok(g.picked == Valley.TRY.tower and g.hud.info.visible, "clicking a tower opens its panel"); await wait(0.1); ok(inside(g.hud.info), "the panel is on the screen"); g.res.gold = 400; g.hud.changed()
	var up: Button = g.hud.pick_b.b; await choices(up)
	await wait(0.1); var there := up.get_global_rect().get_center(); await mouse(there); await mouse(there); await wait(0.1); ok(g.towers.has(Valley.TRY.tower) and g.towers[Valley.TRY.tower].lvl == 2, "a double click on a card upgrades once, and the tower still stands"); await wait(0.5)
	await tap(KEY_DELETE); ok(g.towers.has(Valley.TRY.tower) and g.hud.down_b.text.begins_with("Really"), "taking down an upgraded tower asks first"); await wait(0.5); g.hud.say(Data.FOES.keys()[0], g.hud.faces.values()[0].arrows.get_parent()); await wait(0.1); ok(not g.hud.tip.get_global_rect().intersects(g.hud.info.get_global_rect()), "the help keeps off the tower panel"); g.hud.unsay()
	await tap(KEY_ESCAPE); ok(g.picked.x < 0, "Escape closes the panel")
	await wheel()
	var before: Array = g.way(0).duplicate(); var was_h: Dictionary = g.w.h.duplicate(); await tap(KEY_F); ok(g.tool == "raise", "F takes the spade"); await click(before[before.size() / 2]); ok(g.w.h == was_h and g.hud.hint.text.contains("fixed"), "a road is not dug, and it says so: %s" % g.hud.hint.text); await click(Valley.TRY.ford); ok(g.w.h == was_h and g.hud.hint.text == World.WATER, "nor a ford: %s" % g.hud.hint.text); var knoll: Vector2i = clear_ground(); await click(knoll); ok(g.w.h[knoll] == was_h[knoll] + 1, "other ground is"); var began := Time.get_ticks_msec(); while Time.get_ticks_msec() < began + 4000 and not (g.board.bh[knoll] == g.w.h[knoll] and g.board.lift.is_empty()): await get_tree().process_frame
	ok(g.board.bh[knoll] == g.w.h[knoll] and g.board.lift.is_empty(), "the ground moved, %.1f seconds after the order" % ((Time.get_ticks_msec() - began) / 1000.0)); ok(g.way(0) == before, "their road is the same")
	g.hold(""); g.workers = 3; await take("farm"); await click(Valley.TRY.farm); ok(g.works.has(Valley.TRY.farm), "a farm is built"); await wait(2.2); await click(Valley.TRY.farm); var n: int = g.workers; g.hold(""); g.pick(Valley.TRY.farm); await tap(KEY_DELETE); ok(not g.works.has(Valley.TRY.farm) and g.workers == n + 1, "Delete undoes it and frees the worker")
	var gold: int = g.res.gold; g.res.gold = 0; g.hud.changed(); g.hud.take("mangonel"); await get_tree().process_frame; ok(g.tool == "" and g.hud.hint.text.begins_with("You need"), "a card that cannot be paid says why"); g.res.gold = gold; g.hud.changed(); await tap(KEY_1); await aim(Valley.TRY.ghost); await wait(0.1)
	var ring: Vector2 = g.cam.unproject_position(g.board.over(g.hover)); ok(inside(g.hud.hint_bg) and g.hud.hint_bg.visible and not g.hud.hint_bg.get_global_rect().has_point(ring) and ring.distance_to(ring.clamp(g.hud.hint_bg.position, g.hud.hint_bg.position + g.hud.hint_bg.size)) < 260, "the hint stands beside the hexagon it is about"); g.hold("")
	await big_towers(); await books()
	await mouse_everywhere()
	var says: Array = g.way(1).map(func(v): return g.why_not("archer", v)).filter(func(t): return t == "Enemy road: keep clear")
	ok(says.size() > 2, "the road that sleeps is kept clear too, on %d hexagons" % says.size()); ok(not g.awake(1) and g.awake(0), "its gate sleeps on day 1")
	ok(not g.can_hire(), "nobody to hire on day 1"); g.day = 1; g.res.gold = 100; var hands: int = g.workers; g.hud.changed(); await wait(0.1); ok(g.hud.hire_b.is_visible_in_tree() and inside(g.hud.hire_b) and not g.hud.hire_b.disabled, "a button offers it: %s %s" % [g.hud.hire_b.text, g.hud.hire_b.get_global_rect()]); await tap(KEY_H); ok(g.workers == hands + 1 and g.res.gold == 20 and not g.can_hire(), "H hires one more hand on day 2, once"); g.day = 0; g.workers = hands; g.hired = 0; g.hired_on = -1; g.res.gold = 400; g.hud.changed()
	for id in g.hud.cards: g.hud.say(id); await get_tree().process_frame
	for id in Data.FOES: g.hud.say(id); await get_tree().process_frame
	for c in [g.hud.banner, g.hud.tonight, g.hud.deck, g.hud.portrait, g.hud.horn]: ok(inside(c), "on the screen: %s" % c.name)
	g.hud.unsay(); g.pick(Vector2i(-99, -99)); await tap(KEY_ESCAPE); ok(g.hud.modal(), "Escape pauses"); await tap(KEY_SPACE); ok(not g.hud.modal() and g.state == g.BUILD, "Space only presses Keep playing")
	await tap(KEY_ESCAPE); await tap(KEY_TAB); await tap(KEY_1); ok(g.hud.modal() and g.tool == "" and Engine.time_scale < 0.01, "a paused valley hears no other key"); await tap(KEY_ESCAPE); ok(not g.hud.modal() and Engine.time_scale == 1.0, "Escape again: time runs on"); Engine.time_scale = 1.0
	var met := 0; var hidden := 0; var lost := 0
	for i in 3:
		g.day = i if g.day != i else g.day; g.workers = 9
		for k in Data.RES: g.res[k] += 900
		load("res://scripts/bot.gd").days(g, "good", RandomNumberGenerator.new()); await wait(1.0); var d: int = g.day; await tap(KEY_SPACE); ok(g.state == g.DUSK, "Space sounds the horn, night %d" % (d + 1)); await wait(2.9); ok(g.state == g.NIGHT, "night has fallen")
		await by_night(); ok(g.speed == [1.0, 2.0, 3.0][i], "the night runs as fast as the last one: %d" % g.speed); await tap(KEY_TAB); ok(g.speed == [2.0, 3.0, 1.0][i], "Tab: the next speed, %d" % g.speed)
		var one: Tower = g.towers.values()[0]; one.dealt = 0.0; g.hold(""); g.pick(one.cell); ok(g.hud.dealt_num != null, "by night the panel counts the damage"); one.dealt += 1234.0; await wait(0.1); ok(g.hud.dealt_num.text.to_int() >= 1234, "and goes on counting: %s" % g.hud.dealt_num.text); g.pick(g.NOWHERE)
		Engine.time_scale = 8.0; var t := 0.0
		g.want = Vector3(Valley.LOOK.x, 0, Valley.LOOK.y); g.want_zoom = 38.0
		while g.state == g.NIGHT and t < 40:
			await wait(0.25); t += 0.25; Engine.time_scale = 8.0 if g.state == g.NIGHT else 1.0
			for f in g.foes: if not f.dead: met += 1; var c := covered(f.position + Vector3(0, f.d.size * 0.7, 0), f.cell); hidden += int(c); lost += int(c and not f.behind)
		ok(g.state in [g.DAWN, g.OVER, g.BUILD], "night %d ends (castle %d, %d slain)" % [d + 1, g.hp, g.slain])
		if g.state == g.OVER: break
		await wait(4.2); ok(g.state == g.BUILD and g.day == d + 1 and g.tool == "", "day %d begins with empty hands" % (d + 2))
	ok(met > 50 and lost < met * 0.05, "enemies behind land shine through it: %d%% stood behind land, %d%% of all were lost to the eye" % [100 * hidden / maxi(met, 1), 100 * lost / maxi(met, 1)])
	g.click(g.towers.keys()[0]); ok(g.picked.x < 0 and not g.hud.info.visible, "no tower panel beside the end card"); await wait(2.2); ok(g.state == g.OVER and g.hud.modal() and not g.hud.info.visible, "the end card is up"); g.restore(g.morning); await wait(0.3); ok(g.state == g.BUILD, "a day can be tried again")
	await hearths()
	var piece := Land.new(); var at: Vector2i = g.board.outer.keys().reduce(func(a, v): return v if Hex.centre(v).x < Hex.centre(a).x else a) + Vector2i(4, 0); var size: int = g.w.h.size()
	for v in g.board.outer: if Hex.dist(v, at) <= 3: piece.h[v] = maxi(0, g.board.level(v))
	var t0 := Time.get_ticks_msec(); var laid: Array = g.grow(piece); print("     %d new hexagons, %d of %d chunks laid again in %d ms" % [piece.h.size(), laid.size(), g.board.chunks.size(), Time.get_ticks_msec() - t0])
	ok(piece.h.size() > 5 and g.w.h.size() == size + piece.h.size() and laid.size() < g.board.chunks.size() / 2, "a new piece of land joins the valley"); await wait(0.3); await tap(KEY_1); g.workers = 1; g.res.gold = 200; g.res.stone = 99; var spot: Vector2i = piece.h.keys().filter(func(v): return g.why_not("archer", v) == "" and [2, 3, 4].all(func(d): return g.board.level(Hex.next(v, d)) <= g.board.level(v) and g.board.level(Hex.next(Hex.next(v, d), 3)) <= g.board.level(v) + 1)).front()          # one the mouse can see; await click(spot); ok(g.towers.has(spot), "and towers can stand on it"); g.hold("")
	g.hp = 1; g.hud.close(); g.start_night(); await wait(5); g.pick(g.towers.keys()[0]); g.foe_hits(g.foes[0]); await wait(2.2); ok(g.state == g.OVER, "the castle can fall"); ok(not g.hud.info.visible and not g.hud.tip.visible, "nothing stands beside the end card")
	ok(g.castle.position.y < g.life.stands.origin.y - 1.1 and g.life.fallen, "it has sunk"); ok(g.life.cloud.visible, "into its own dust"); await press(g.hud.main_b); await wait(1.0); ok(g.state == g.BUILD and upright() and g.hp >= 50.0 and not g.life.fire.visible and not g.life.cloud.visible, "and the same day once more shows it upright and without smoke")
	g.hud.close(); g.state = g.NIGHT; g.finish(true); await wait(2.2); var again: Array = g.hud.front.box.find_children("*", "Button", true, false).filter(func(b): return b.text == "Again"); ok(g.state == g.OVER and again.size() == 1 and g.hud.front.fits(), "the won valley offers itself again"); replayed = true
	if again: again[0].pressed.emit()
	else: print("SMOKE failures: ", bad); get_tree().quit(1)
