extends "res://scripts/blowcheck.gd"
## The board of damage (tally.gd): tools/tally.sh. "sums": does every point of health the enemies lose stand on it, for every tower there is? Else the board itself in the real game, with a real mouse, keys and pad buttons: order, day and night, folding, pointing, saving, room on the screen, cost.
const Tally := preload("res://scripts/tally.gd")
var seen_ := {}                  ## enemy -> health when last looked at
var lost_ := 0.0
func go() -> void:
	g = get_parent(); for a in OS.get_cmdline_user_args(): if a.begins_with("--size="): get_window().size = Vector2i(int(a.get_slice("=", 1).get_slice("x", 0)), int(a.get_slice("x", 1)))
	for a in OS.get_cmdline_user_args(): if a.begins_with("--fps="): Engine.max_fps = int(a.get_slice("=", 1))          # as slow as a busy computer
	await frames(3); if "sums" in OS.get_cmdline_user_args(): Commanders.drafts = true; Commanders._lists.clear()
	g.hud.begin(); if g.run and g.run.asked: g.run.asked = []
	g.begin_day(false); await frames(20); g.catch_up()
	if "sums" in OS.get_cmdline_user_args(): await sums()
	else: words(); await board_()
	print("TALLY failures: ", bad); get_tree().quit(mini(bad, 1))
# ------------------------------------------------------------------ the numbers
## What the enemies have lost since the last look, by their health alone.
func tell() -> void:
	for f: Foe in g.foes: if not seen_.has(f): seen_[f] = f.full
	for f: Variant in seen_.keys(): if is_instance_valid(f): var now := maxf(f.hp, 0.0); lost_ += maxf(0.0, seen_[f] - now); seen_[f] = now
func sums() -> void:
	g.set_process(false); loud(false); var bare: Dictionary = g.w.h.duplicate(); var never := []; var worst := 0.0; var who := ""; var nights := 0; var free_ := 0.0; var aided := {}; var biters := 0; var bites_ := 0.0
	var ids: Array = Data.TOWER_IDS.duplicate(); var part := 0; var of := 1; for a in OS.get_cmdline_user_args(): if a.begins_with("--part="): part = int(a.get_slice("=", 1).get_slice("/", 0)); of = int(a.get_slice("/", 1))
	for i in ids.size():
		if i % of != part: continue
		var id: String = ids[i]; var most := 0.0
		for picks: Array in [["a", "a", "a"], ["b", "b", "b"], ["share"]]:          # share: it takes a share of their health too, with every blow and as a sickness (Blows.bite)
			clear(); g.w.base.clear(); g.w.put_back(bare); await frames(1); var at := ground(id, 0.62, true); if at.is_empty(): never.append(id + " has no ground"); break
			var x := raise(id, at); learn(x, picks if Ups.STEPS.has(id) and picks.size() == 3 else []); var shares := picks.size() == 1; var by := []; for n in 2: var q := ground("archer", 0.55 + n * 0.1, true); if q and g.w.misfits("archer", Hex.stand("dot", q[0])).is_empty(): by.append(raise("archer", q))
			x.day = -1; hire(x); if id == "old_raven": x.deed.pick = x.deed.options().size() - 1          # its price is paid: else it sleeps
			Blows.clear(g); Drill.clear(g); g.forget_night(true); fight(); g.hp = 100.0; Deed.nightfall(g); g.hp = 99999.0; seed(7); road = g.way(0); crowd(x if not road.filter(func(v): return x.cells.has(v)).is_empty() else by[0], 14, 90.0)
			for k: String in ["harpy", "sneak", "ironclad", "wyvern"]: var l: Array = road.filter(func(v): return x.cells.has(v)); one(k, road.find(l[l.size() / 2]) if l else road.size() / 2, 0.3, 90.0)
			if shares: x.d = x.d.duplicate(); x.d.bite = 0.03; x.d.gnaw = [0.02, 3.0]; x.busy = true; g.foes[2].tag = "boss"; for f: Foe in g.foes.slice(4, 8): f.hp *= 20.0; f.full = f.hp
			g.foes[0].shield = 3; g.foes[1].rises = 0; one("orc", road.size() - 3, 0.5, 60.0); seen_ = {}; lost_ = 0.0; tell()          # the last one: for the castle's own bowmen
			for n in 20 * 14: g.step(0.05); tell()
			var on_board := 0.0; for r: Dictionary in Tally.live(g): on_board += r.n
			if x.bitten > 0.0: biters += 1; bites_ += x.bitten; if x.bitten > x.dealt + 0.01: ok(false, "%s: %.1f by shares is more than all it did, %.1f" % [id, x.bitten, x.dealt])
			var off := absf(on_board - lost_); nights += 1; most = maxf(most, x.dealt); free_ += g.unowned; if off > worst: worst = off; who = "%s %s: on the board %.2f, lost %.2f" % [id, "".join(picks), on_board, lost_]
			if off >= 1.0 + lost_ * 0.0005 or lost_ <= 0.0: ok(false, "%s %s: the enemies lost %.1f health, the board says %.1f (it %.1f, the castle %.1f)" % [id, "".join(picks), lost_, on_board, x.dealt, g.unowned])
		if most <= 0.0 and Tally.helps(id): aided[id] = Tally.Shelf.job(id)
		elif most <= 0.0: never.append(id)
	clear(); ok(worst < 5.0, "%d nights with every tower: the board and the enemies' health agree, the worst is %s" % [nights, who]); ok(free_ > 0.0, "the castle's own row had %d" % free_)
	ok(biters > 30, "%d towers took shares of their health, %d in all: in their own damage once, not twice" % [biters, bites_])
	print("     never struck, and says that it helps: ", aided); print("     never struck here, though damage is its work: ", never)
func words() -> void:
	ok([0.0, 834.4, 1249.0, 12449.0, 99999.0, 124000.0, 1249999.0].map(Tally.short) == ["0", "834", "1.2k", "12.4k", "99.9k", "124k", "1.2M"], "short numbers: %s" % [[0.0, 834.4, 1249.0, 12449.0, 99999.0, 124000.0, 1249999.0].map(Tally.short)])
	var r := func(a: float, b: float, c: float) -> Array: return [{"at": 1, "n": a}, {"at": 2, "n": b}, {"at": 3, "n": c}]
	ok(Tally.rank(r.call(10.0, 30.0, 0.0), [], true) == [2, 1], "best first, who has hit nobody has no place yet"); ok(Tally.rank(r.call(102.0, 100.0, 5.0), [2, 1, 3], true) == [2, 1, 3], "two that are level stay where they are"); ok(Tally.rank(r.call(106.0, 100.0, 5.0), [2, 1, 3], true) == [1, 2, 3], "a twentieth more goes past"); ok(Tally.rank(r.call(102.0, 100.0, 5.0), [2, 1, 3], false) == [1, 2, 3], "in the morning it is exact")
# ------------------------------------------------------------------ the board
func wait(s: float) -> void: await get_tree().create_timer(s, true, false, true).timeout
func key(k: Key) -> void:
	for on in [true, false]: var e := InputEventKey.new(); e.keycode = k; e.physical_keycode = k; e.pressed = on; Input.parse_input_event(e); await frames(2)
func mouse(p: Vector2, press := false) -> void:
	var s: Transform2D = get_viewport().get_final_transform(); var e := InputEventMouseMotion.new(); e.position = s * p; e.global_position = e.position; Input.parse_input_event(e); await frames(3)
	if press: for on in [true, false]: var b := InputEventMouseButton.new(); b.button_index = MOUSE_BUTTON_LEFT; b.pressed = on; b.position = s * p; b.global_position = b.position; Input.parse_input_event(b); await frames(2)
func joy(k: JoyButton) -> void: for on in [true, false]: var e := InputEventJoypadButton.new(); e.button_index = k; e.pressed = on; Input.parse_input_event(e); await frames(3)
func many(n: int) -> void:
	var ids: Array = Commanders.towers().filter(func(id): return not Data.TOWERS[id].has("base") and not Data.TOWERS[id].has("seat")); var i := 0; road = g.way(0)
	while g.towers.size() < n and i < n * 6:
		var id: String = ids[i * 5 % ids.size()]; i += 1; var d := 0.25 + fmod(i * 0.137, 0.65); var at := place_(id, d); if at: raise(id, at, 1 + i % 4).day = -1
	g.uphold(); Deed.lend(g)
func place_(id: String, about: float) -> Array:
	var mid: Vector2i = road[int(road.size() * about)]
	for q: Array in Hex.near(mid.x & 1, 6): for c in 6: var v: Vector2i = mid + q[1]; if g.w.h.has(v) and g.w.misfits(id, Hex.stand(Data.shape(id), v, c)).is_empty(): return [v, c]
	return []
func rect(k: Variant) -> Rect2: return tl().rows[k].b.get_global_rect()
func tl() -> Tally: return g.hud.tally
## Everything else on the screen that must stay free.
func hits() -> Array:
	var h: Hud = g.hud; var o := []; var b := tl().back.get_global_rect(); var l: Array = [h.banner, h.tonight, h.note_b, h.says, h.info, h.portrait, h.speed_b, h.horn, h.hp_bar, h.hp_medal, h.hire_b, h.trade_b, h.tree_b, h.rank_b, h.purse]
	if h.deck.visible and not g.state == g.NIGHT: for id in h.cards: if h.cards[id].on: l.append(h.cards[id].b)
	if h.seals and h.seals.visible: l.append_array(h.seals.get_children())
	for c: Control in l: if c and c.is_visible_in_tree() and c.get_global_rect().size.x > 1.0 and b.intersects(c.get_global_rect().grow(-1.0)): o.append("%s %s" % [c.name, c.get_global_rect()])
	for s in h.scouts.signs: if b.has_point(s[0]): o.append("a sign at %s" % s[0])
	if not h.root.get_rect().encloses(b): o.append("the edge: %s in %s" % [b, h.root.size])
	return o
## Words that run into each other or out of the board.
func crowded() -> Array:
	var o := []; for x in tl().rows.values(): if not x.gone: if x.name_.get_minimum_size().y <= 0 or x.name_.position.x + x.name_.size.x > x.num.position.x + 1.0: o.append(x.name_.text)
	return o
func board_() -> void:
	ok(not Tally.open, "a new player has it folded to one line"); Tally.open = true          # everything below is about the open one
	var h: Hud = g.hud; var t0 := tl(); print("     %s on %s, laid out on %s%s" % [g.commander, get_window().size, h.root.size, ", small" if Hud.small else ""]); await wait(0.3); ok(not t0.visible and g.tally.is_empty(), "the first day has no board")
	clear(); await frames(2); many(30); if g.run: g.run.decrees = ["siege", "high", "steel"].filter(func(k): return Data.DECREES.has(k)); g.uphold()
	var seat := ""; if g.run: var who: String = "thane" if g.commander != "thane" else "marshal"; g.run.allies = [{"who": who, "branch": Alliance.LOAN[who].lend[0], "day": 6}]; Commanders.allies = g.run.allies; seat = "seat_" + who; var at := Alliance.place_for(g, seat); if at: raise(seat, at, 3)
	ok(g.towers.size() >= 28, "%d towers stand, %s" % [g.towers.size(), "the house of the ally too" if seat else "no ally here"]); g.rank = 4; g.hud.changed(); h.seat_decrees(); g.hp = 100.0; g.start_night(); await until_(func(): return g.state == g.NIGHT, 12.0); g.hp = 99999.0
	await frames(3); await wait(0.7); ok(g.state == g.NIGHT and t0.visible and t0.when_l.text == "tonight", "the horn: the board comes"); ok(t0.order.is_empty() and t0.more_l.text == "No hits yet", "from zero: %s" % t0.more_l.text)
	g.queue = []; for i in 90: g.queue.append([0.3 * i, ["goblin", "orc", "wolf_rider", "troll", "harpy", "ironclad"][i % 6], i % g.w.land.spawn.size(), 1.5, "", "", 0])
	g.queue.append([9999.0, "orc", 0, 1.0, "", "", 0]); g.total = 90; road = g.way(0); g.set_process(false); var real := []
	for i in 20 * 30:
		g.step(0.05); for n in 3: var c0 := Time.get_ticks_usec(); t0.tick(1.0 / 60); real.append(Time.get_ticks_usec() - c0)
	var mean: float = real.reduce(func(a, b): return a + b, 0.0) / real.size(); real.sort(); ok(mean < 100.0, "that night of thirty seconds as it is played, every row new: %.1f us a frame, the dearest %s us" % [mean, real.slice(-5)])
	g.set_process(true); await wait(0.9); g.set_process(false); var lead := live_(); ok(t0.rows.size() >= 6 and t0.order[0] == lead[0].at or lead[0].n <= lead[1].n * 1.05, "a night of thirty seconds: %s" % [t0.order.slice(0, 6).map(func(k): return "%s %s" % [t0.rows[k].name_.text, t0.rows[k].num.text])])
	ok(hits().is_empty(), "nothing lies under it by night: %s" % [hits()]); ok(crowded().is_empty(), "every name ends before its number: %s" % [crowded()]); print("     ", t0.more_l.text, " ", t0.more_n.text, " | ", t0.help_l.text, " | ", t0.chips.size(), " helpers, ", t0.back.size)
	# it only tells: what it costs
	var cost := []; for i in 600: var c := Time.get_ticks_usec(); t0.tick(1.0 / 60); cost.append(Time.get_ticks_usec() - c)
	var sum: float = cost.reduce(func(a, b): return a + b, 0.0) / cost.size(); cost.sort(); ok(sum < 100.0, "%d towers: %.1f us a frame, the dearest %d us" % [g.towers.size(), sum, cost[-1]])
	cost = []; for i in 600: g.towers.values()[i * 7 % g.towers.size()].dealt += 500.0 * (1 + i % 5); var c := Time.get_ticks_usec(); t0.tick(1.0 / 60); cost.append(Time.get_ticks_usec() - c)
	sum = cost.reduce(func(a, b): return a + b, 0.0) / cost.size(); cost.sort(); ok(sum < 300.0, "and a storm no night has, each frame another of 31 towers far ahead, all rows made and moved within ten seconds: %.1f us a frame, the dearest %s us" % [sum, cost.slice(-6)]); g.set_process(true); await wait(1.0)
	# the hand: a row, a click, the key
	g.hp = 99999.0; var k: Vector2i = t0.order.filter(func(q): return q != g.NOWHERE and not g.towers[q].cells.is_empty())[1]; var t_: Tower = g.towers[k]; await mouse(rect(k).get_center()); ok(g.glance == k and g.marks.edge.mesh != null and g.marks.fills.multimesh.instance_count == 0 and g.marks.on.size() >= 1 and t_.foot.all(func(v): return v in g.marks.on), "pointed at: %s is ringed and a line runs round its %d hexagons" % [t_.d.name, t_.cells.size()])
	ok(g.picked == g.NOWHERE and t0.rows[k].num.text.ends_with("%"), "nothing is picked by that, and the row says its share: %s" % t0.rows[k].num.text); var order: Array = t0.order.duplicate(); for x: Tower in g.towers.values(): x.dealt += 900.0 * (1 + x.cell.x % 4)
	await wait(0.6); ok(t0.order.filter(func(q): return q in order).slice(0, 6) == order.slice(0, 6), "under the hand no row runs away"); await mouse(rect(k).get_center(), true); await wait(0.4); ok(g.picked == k and Vector2(g.want.x - t_.position.x, g.want.z - t_.position.z).length() < 0.6, "a click: the camera goes there and it is picked"); ok(hits().is_empty(), "its panel leaves the board free: %s" % [hits()])
	await mouse(h.root.size * Vector2(0.5, 0.45)); ok(g.glance == g.NOWHERE, "the hand is gone, the light too"); g.pick(g.NOWHERE); await key(KEY_N); ok(not Tally.open and t0.back.size.y < 40.0 and t0.rows.values().all(func(x): return not x.b.visible), "N folds it"); g.keep_view("user://tally_test.cfg"); Tally.open = true; g.recall_view("user://tally_test.cfg"); ok(not Tally.open, "the next game knows it"); DirAccess.remove_absolute(ProjectSettings.globalize_path("user://tally_test.cfg"))
	await mouse(t0.head.get_global_rect().get_center(), true); ok(Tally.open and t0.rows.values().any(func(x): return x.b.visible), "a click on its head unfolds it"); await mouse(h.root.size * Vector2(0.5, 0.45))
	await joy(JOY_BUTTON_X); ok(not Tally.open and Gamepad.on, "X on the pad folds it"); await joy(JOY_BUTTON_DPAD_DOWN); await wait(0.5); await joy(JOY_BUTTON_DPAD_DOWN); await wait(0.6); ok(Tally.open and (g.glance != g.NOWHERE or t0.rows.has(g.NOWHERE)), "down opens it and goes from row to row: %s" % [g.glance]); var on_: Vector2i = g.glance; await joy(JOY_BUTTON_A); await wait(0.3); ok(on_ == g.NOWHERE or g.picked == on_, "A picks the tower"); await joy(JOY_BUTTON_B); await wait(0.4); ok(not t0.has(g.pad.over()) and g.glance == g.NOWHERE, "B leaves it"); g.pad.sleep(); g.pick(g.NOWHERE)
	# the morning
	g.set_process(false); var night_ := live_(); var shown_: Array = night_.map(func(r): return [r.at, roundi(r.n)]); g.queue.clear(); for f in g.foes: f.queue_free()
	g.foes.clear(); g.away.clear(); g.hp = 90.0; g.set_process(true); await until_(func(): return g.state in [g.BUILD, g.LAND], 15.0); if g.state == g.LAND: print("     (new land is to be chosen first)")
	await until_(func(): return t0.visible and t0.out == 0.0 and not t0.moving, 8.0); ok(g.state == g.BUILD and t0.visible and t0.when_l.text == "last night" and g.tally.map(func(r): return [r.at, r.n]) == shown_, "by day it says last night, the same numbers, in exact order: %s" % [g.tally.slice(0, 3).map(func(r): return [r.id, r.n])])
	ok(g.night_dealt.size() > 0 and g.tally.all(func(r): return r.id == "" or roundi(g.night_dealt[g.towers[r.at].get_instance_id()]) == r.n), "each number is the one its own panel and the match log say"); await settled()
	for n in [3, 8, 13]:
		Hud.spread = false; g.run.decrees = Data.DECREES.keys().slice(0, n); h.seat_decrees(); await frames(3); var all: Array = h.medals(); var seen := func() -> int: return all.filter(func(c): return c.is_visible_in_tree()).size()
		ok(all.size() == n + 1 and seen.call() == 3 and h.heap.get_node("Count").get_child(0).text == str(n + 1) and hits().is_empty(), "by day, %d decrees and an ally: one stack that says %d: %s" % [n, n + 1, hits()])
		await mouse(h.heap.get_global_rect().get_center()); await wait(0.1); ok(h.tip.visible and h.tip_for == "heap" and h.root.get_rect().encloses(h.tip.get_global_rect()), "under the hand it names them all")
		await mouse(h.heap.get_global_rect().get_center(), true); await wait(0.8); var boxes: Array = (all + [h.heap]).map(func(c): return c.get_global_rect().grow(-6.0)); boxes[-1] = Rect2(h.heap.global_position + Vector2(6, 16), Vector2(52, 48)); var over := range(boxes.size()).filter(func(i): return range(i).any(func(j): return boxes[i].intersects(boxes[j])))
		ok(Hud.spread and seen.call() == n + 1 and over.is_empty() and boxes.all(func(q): return h.root.get_rect().encloses(q)) and hits().is_empty(), "a click spreads them out, none on another: %s %s" % [over, hits()]); ok(not h.portrait.is_visible_in_tree() or all.all(func(c): return not c.get_global_rect().grow(-6.0).intersects(h.portrait.get_global_rect())), "nor on the marshal: %s, medals at %s, the stack at %s" % [h.portrait.get_global_rect(), all.map(func(c): return c.get_global_rect().position), h.heap.global_position])
		await mouse(all[-1].get_global_rect().get_center()); ok(h.tip_for == "decree_" + g.run.decrees[-1], "each says what it is: %s, at %s, under the hand %s" % [h.tip_for, all[-1].get_global_rect(), get_viewport().gui_get_hovered_control()])
		await mouse(Rect2(h.heap.global_position + Vector2(0, 10), Vector2(64, 60)).get_center(), true); await wait(0.5); ok(not Hud.spread and seen.call() == 3, "a click on the arrow stacks them again")
	Hud.spread = true; g.keep_view("user://tally_test.cfg"); Hud.spread = false; g.recall_view("user://tally_test.cfg"); ok(Hud.spread, "the next game knows it"); DirAccess.remove_absolute("user://tally_test.cfg"); Hud.spread = false; await mouse(h.root.size * Vector2(0.5, 0.45))
	var r0: Dictionary = g.tally.filter(func(r): return r.id != "")[0]; g.pick(r0.at); await frames(3); ok(hits().is_empty(), "with a panel open, by day: %s" % [hits()]); g.pick(g.NOWHERE); g.run.decrees = []; await wait(0.6); ok(t0.help_l.text.contains(" gold") and t0.help_l.get_minimum_size().x < t0.back.size.x - 16.0, "the helpers' line: %s" % t0.help_l.text); print("     brought: ", g.tally.filter(func(r): return r.got).map(func(r): return [r.id, r.got]))
	await folds(); if not Tally.open: await key(KEY_N)
	# kept, and an old file
	var here := func() -> bool: return t0.visible and t0.out == 0.0
	var m: Dictionary = bytes_to_var(var_to_bytes(g.save())); g.tally = []; g.restore(m); await settled(); await until_(here, 5.0); ok(g.tally.map(func(r): return [r.at, r.n]) == shown_ and t0.rows.has(r0.at) and t0.visible, "kept with the run and there again"); m.erase("tally"); g.restore(m); await settled(); await until_(func(): return not t0.visible, 5.0); ok(g.tally.is_empty() and not t0.visible and g.state == g.BUILD, "a file from before opens, without a board")
	g.tally = [r0.duplicate(true)]; await until_(here, 5.0); g.remove(r0.at); await until_(func(): return t0.rows.has(r0.at) and t0.rows[r0.at].pic.modulate != Color.WHITE, 5.0); ok(t0.rows.has(r0.at) and t0.rows[r0.at].pic.modulate != Color.WHITE, "a tower taken down by day keeps its row, faint"); await mouse(rect(r0.at).get_center(), true); ok(g.picked == g.NOWHERE, "and a click on it does nothing")
## The morning is over when its last job is done and the pick that comes last of all has opened its window. The jobs are done one a frame: a computer that is busy with other things needs long for them, so nothing here counts the seconds. Nothing is picked.
func settled() -> void:
	var h: Hud = g.hud; ok(await until_(func(): return g.soon.is_empty() and (h.modal() or not h.asks), 60.0), "the morning is laid out to its end")
	g.run.asked = []; g.run.calls = []; h.asks = false; if h.modal(): h.close()
	g.hold(""); await frames(3)
## What is folded away by day, once open and once closed with the mouse, the key and the pad: the board and the sign under the enemies with the wager behind it. Then the run is taken up again.
func folds() -> void:
	var h: Hud = g.hud; var t0 := tl(); var mid := h.root.size * Vector2(0.5, 0.45)
	if Tally.open: await key(KEY_N)
	for how in ["N", "mouse", "pad"]: for open_ in [true, false]:
		if how == "N": await key(KEY_N)
		elif how == "mouse": await mouse(t0.head.get_global_rect().get_center(), true)
		else: ok(await go_to(t0.head), "X goes round to the board"); await joy(JOY_BUTTON_A)
		await wait(0.3); ok(Tally.open == open_ and (t0.back.size.y > 40.0) == open_ and h.root.get_rect().encloses(t0.back.get_global_rect()), "by day %s %s the board" % [how, "opens" if open_ else "folds"])
	g.pad.sleep(); await mouse(mid); await wait(0.5); g.run.luck.erase("wager"); h.foes_panel(); h.changed(); await wait(0.2)
	ok(h.note_b.visible and not h.says.visible and not h.note_key.is_visible_in_tree(), "one sign under the enemies, folded: %s" % h.note_l.text); await key(KEY_O); await wait(0.6); ok(h.says.visible and h.root.get_rect().encloses(h.says.get_global_rect()), "O opens it, and it stays"); await key(KEY_O); await wait(0.3); ok(not h.says.visible, "O closes it")
	await mouse(h.note_b.get_global_rect().get_center()); await wait(0.2); ok(h.says.visible, "so does the hand on it"); await mouse(mid); await wait(0.6); ok(not h.says.visible, "gone with it"); await mouse(h.note_b.get_global_rect().get_center(), true); await mouse(mid); await wait(0.6); ok(h.says.visible, "a click: it stays"); await mouse(h.note_b.get_global_rect().get_center(), true); await wait(0.5); ok(not h.says.visible, "the next one closes it, though the hand is still there"); await mouse(mid)
	var id: String = Data.WAGERS.keys()[0]; g.run.luck.wager = {"night": g.day + 1, "id": id, "foe": Data.WAGERS[id].foe, "many": 5, "let": 1, "gate": 0, "on": false}; h.foes_panel(); h.changed(); await wait(0.6)
	ok(h.note_l.text == Wager.TITLE and h.note_key.is_visible_in_tree() and h.note_face.is_visible_in_tree(), "a wager: its face, its name and its key are on the sign"); await key(KEY_O); await wait(0.3); ok(h.says.visible and h.wager_b.is_visible_in_tree() and not Wager.now(g.run).on, "O shows it, nothing is taken yet"); await key(KEY_O); await wait(0.3); ok(Wager.now(g.run).on and h.says.visible, "O again takes it"); await key(KEY_O); await wait(0.3); ok(not Wager.now(g.run).on, "and lays it down"); await key(KEY_ESCAPE); await wait(0.3); ok(not h.says.visible and not h.modal(), "Esc closes the sign, not more")
	ok(await go_to(h.note_b), "X goes round to the sign"); await wait(0.3); ok(h.says.visible, "there it is open"); await joy(JOY_BUTTON_X); await wait(0.2); ok(g.pad.over() == h.wager_b and h.says.visible, "X again: on its button"); await joy(JOY_BUTTON_A); await wait(0.3); ok(Wager.now(g.run).on, "A takes the wager"); g.pad.sleep(); await mouse(mid); await wait(0.6)
	h.note_pin = false; await wait(0.4); for open_ in [false, true]:
		if Tally.open != open_: await key(KEY_N)
		g.restore(bytes_to_var(var_to_bytes(g.save()))); await until_(func(): return g.state == g.BUILD, 5.0); await settled(); await until_(func(): return t0.visible and t0.out == 0.0, 5.0)
		ok(Tally.open == open_ and (t0.back.size.y > 40.0) == open_ and not h.says.visible, "the run is taken up again: the board is %s as it was, the sign folded: %s" % ["open" if open_ else "folded", [Tally.open, t0.visible, t0.back.size, g.tally.size(), h.says.visible, h.note_pin, h.modal()]])
	g.run.luck.erase("wager"); h.foes_panel(); h.changed(); await frames(3)
func go_to(b: Control) -> bool:
	for i in 9: if g.pad.over() != b: await joy(JOY_BUTTON_X); await wait(0.15)
	return g.pad.over() == b
func live_() -> Array: var l := Tally.live(g); l.sort_custom(func(a, b): return a.n > b.n); return l
func until_(f: Callable, secs: float) -> bool:
	var t := Time.get_ticks_msec(); while not f.call(): if Time.get_ticks_msec() - t > secs * 1000: return false
	else: await get_tree().process_frame
	return true
