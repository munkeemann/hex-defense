class_name Wager
## The wager at dusk: on some evenings of a run a plaque lies above the horn. More of one kind of enemy tonight, something good tomorrow. Whoever does nothing has said no; whoever takes it may lay it down again until the horn sounds. The table: Data.WAGERS, the numbers: Data.WAGER.
## The rule is one anybody can see: at most so many OF THAT KIND may reach the castle tonight, whether they are the extra ones or not. Then all of the reward comes at dawn, else none of it.
## What was offered is written down in the morning (Run.luck.wager), so nobody loads himself another one: {night, id, foe, many, let, gate, on}. What was won holds for one day (Run.luck.boon): {day, won, foe, through, gain}.
static func rules(r: Run) -> Dictionary: var x: Variant = r.get("R"); return x if x is Dictionary else Data.RUN
static func king(r: Run, n: int) -> bool: return not r.call("king_of", n).is_empty() if r.has_method("king_of") else n % (int(Data.RUN.nights) / 2) == 0
## The how manieth offer lies there on the evening of night n, -1 if none does. From the third or fourth night on every second or third, never with a king; a night with a king puts it off to the next one.
static func turn(r: Run, n: int) -> int:
	var rng := RandomNumberGenerator.new(); rng.seed = hash([r.seed_, 83]); var k: int = Data.WAGER.from + rng.randi() % 2; var i := 0
	while k <= n:
		if king(r, k): k += 1; continue
		if k == n: return i
		k += 2 + rng.randi() % 2; i += 1
	return -1
## The morning: is there one for tonight? Once found it stays, whatever is built or taken down by day.
static func offer(r: Run) -> void:
	var n: int = r.g.day + 1; if r.g.run != r or r.luck.get("wager", {}).get("night", -1) == n: return          # (a run dealt only for a table has no land and no night)
	r.luck.erase("wager"); var i := turn(r, n); if i < 0: return
	var rng := RandomNumberGenerator.new(); rng.seed = hash([r.seed_, 84, i / Data.WAGERS.size()]); var l := Run.shuffled(Data.WAGERS.keys(), rng); var seen: Array = r.luck.get("wagered", [])
	for late in [false, true]: for j in l.size():          # first one that has not lain here lately
		var id: String = l[(i + j) % l.size()]; if not late and id in seen.slice(-6): continue
		var w := sized(r, n, id); if w: w.gate = rng.randi() % r.g.w.land.spawn.size(); r.luck.wager = w; seen = seen.duplicate(); seen.append(id); r.luck.wagered = seen.slice(-6); return
## How many of them that would be tonight, {} if it is not for tonight: nobody the run has not met, nobody whom no standing tower has an answer to, no seventh face, and never much more than its share of the night.
static func sized(r: Run, n: int, id: String) -> Dictionary:
	var row: Dictionary = Data.WAGERS[id]; var foe: String = row.foe; var p := r.plan(n); var c: Dictionary = r.g.count(n - 1)
	if not c.has(foe) and (c.size() >= 6 or not foe in r.g.stats.get("met", [])): return {}
	for t: String in Data.traits(foe): if Hud.ANSWER.has(t) and not r.g.towers.values().any(func(x): return x.knows.has(Hud.ANSWER[t])): return {}
	if Data.FOES[foe].climb == Flight.FLY and not reached(r.g): return {}          # an archer who never sees their line is no answer
	var dear: Dictionary = rules(r).dear; var sum := 0.0; for q: Array in p.groups: sum += Data.FOES[q[1]].hp * q[2] * dear.get(q[1], 1.0) * (q[5] if q.size() > 5 else 1.0)
	var one: float = Data.FOES[foe].hp * dear.get(foe, 1.0); var many := clampi(roundi(sum * row.share / one), 1, Data.WAGER.most); var part := many * one / sum
	if part < Data.WAGER.part[0] or part > Data.WAGER.part[1]: return {}
	return {"night": n, "id": id, "foe": foe, "many": many, "let": int((c.get(foe, 0) + many) * Data.WAGER.let), "gate": 0, "on": false}
## Every line in the sky by which they come has towers against the air at four of its hexagons at least.
const SEEN := 4
static func reached(g: Node3D) -> bool:
	var own: Array = g.towers.values().filter(func(t): return t.knows.has("air")); return range(g.w.land.spawn.size()).all(func(i): return g.way(i, Flight.FLY).filter(func(v): return own.any(func(t): return t.cells.has(v))).size() >= SEEN)
static func now(r: Run) -> Dictionary:          # the first valley has no run
	if not r: return {}
	var w: Dictionary = r.luck.get("wager", {}); return w if w.get("night", -1) == r.g.day + 1 and Data.WAGERS.has(w.get("id", "")) and Data.FOES.has(w.foe) else {}
## They come with the others: in two bands, one after the first third of the night and one after the second.
static func join(r: Run, n: int, out: Dictionary) -> void:
	var w: Dictionary = r.luck.get("wager", {}); if not w.get("on", false) or w.night != n or not Data.FOES.has(w.foe): return
	var gate: int = mini(w.gate, r.g.w.land.spawn.size() - 1); var a := ceili(w.many / 2.0); var gap := minf(Run.GAP.get(w.foe, 1.0), out.window * 0.25 / a)
	out.groups.append([out.window * 0.35, w.foe, a, gap, gate]); if w.many > a: out.groups.append([out.window * 0.65, w.foe, w.many - a, gap, gate])
## Taken, or laid down again: the faces of tonight and the roads show it at once.
static func press(g: Node3D) -> void:
	var w := now(g.run); if g.state != g.BUILD or w.is_empty(): return
	w.on = not w.on; g.run._plans.clear(); g.run.minds = {}; g.run.mind_of = 0; g.thought = []; g.sfx.play("horn" if w.on else "click", -14 if w.on else -10, 1.3 if w.on else 0.7)
	if g.quiet: return
	g.put_aside(); g.hud.foes_panel(); g.show_routes(); g.hud.changed(); if w.on: g.hud.pop(g.hud.faces[w.foe].l, 1.5)
## How many of that kind have struck the castle tonight.
static func through(g: Node3D, foe: String) -> int:
	var n := 0; for k: String in g.leaks: if k.get_slice("/", 1) == foe: n += g.leaks[k]
	return n
## One too many has just come through: said once, in the night.
static func leaked(g: Node3D, f: Foe) -> void:
	var w := now(g.run); if g.quiet or not w.get("on", false) or f.kind != w.foe or f.tag != "" or through(g, w.foe) != w.let + 1: return
	g.hud.shout("Wager lost", Hud.BAD)
## The night is held (Game.dawn, after next_day): what was wagered is settled.
static func settle(g: Node3D) -> void:
	if not g.run: return
	var w: Dictionary = g.run.luck.get("wager", {}); g.run.luck.erase("boon"); if w.get("night", -1) != g.day or not w.get("on", false) or not Data.WAGERS.has(w.id): return
	var n := through(g, w.foe); g.run.luck.boon = {"day": g.day, "won": n <= w.let, "foe": w.foe, "through": n, "gain": gain(w.id, w.night)}; Diary.say("wagered", {"id": w.id, "won": n <= w.let, "through": n, "let": w.let})
static func boon(r: Run) -> Dictionary:
	if not r: return {}
	var b: Dictionary = r.luck.get("boon", {}); return b if b.get("day", -1) == r.g.day else {}
static func won(r: Run) -> Dictionary: var b := boon(r); return b.gain if b.get("won", false) else {}
## What it brings: goods grow with the nights, as the enemies do.
static func gain(id: String, n: int) -> Dictionary:
	var o: Dictionary = Data.WAGERS[id].gain.duplicate(); for k: String in o: if Data.WAGER.goods.has(k): var q: Array = Data.WAGER.goods[k]; o[k] = int(round((q[0] + q[1] * n) * o[k] / 5.0)) * 5
	return o
static func hands(g: Node3D) -> int: return won(g.run).get("worker", 0)
static func goods(g: Node3D) -> Array: var b := won(g.run); return b.keys().filter(func(k): return Data.WAGER.goods.has(k)).map(func(k): return [k, b[k]])
static func off(n: int, g: Node3D, what: String) -> int: var k: float = won(g.run).get(what, 1.0); return n if k == 1.0 else int(round(n * k / 5.0)) * 5
## "+1 worker", "+70 stone", "Towers 20% cheaper".
static func words(o: Dictionary) -> String:
	return ", ".join(o.keys().map(func(k): return {"towers": "Towers %d%% cheaper", "skills": "Skills %d%% cheaper"}[k] % roundi(100 - 100 * o[k]) if k in ["towers", "skills"] else "+%d %s" % [o[k], ("worker" if o[k] == 1 else "workers") if k == "worker" else k]))
static func name_of(foe: String, n: int) -> String: return Data.FOES[foe].name if n == 1 else Data.many(foe)
## The line under the night that was held.
static func news(g: Node3D) -> String: var b := boon(g.run); return "" if b.is_empty() else "Wager won: " + words(b.gain) if b.won else "Wager lost"
static func horn(g: Node3D) -> void: var w := now(g.run); if w: Diary.say("wager", {"id": w.id, "foe": w.foe, "many": w.many, "let": w.let, "taken": w.on})

# ------------------------------------------------------------------ the plaque above the horn
static func plaque(h: Hud) -> void:
	var g := h.g; var w := now(g.run) if g.run else {}; var b := boon(g.run) if g.run else {}; var on: bool = g.state == g.BUILD and h.horn.visible and not h.info.visible and not (w.is_empty() and b.is_empty())
	if not on:
		if is_instance_valid(h.wager): h.wager.visible = false
		return
	var key := [w.duplicate(), b, g.day, h.small]; if not is_instance_valid(h.wager) or h.wager.get_meta("key") != key: draw(h, w, b); h.wager.set_meta("key", key)
	h.wager.visible = true
## It makes room for the panel of a tower and comes back after it.
static func tick(h: Hud) -> void:
	var on: bool = h.g.state == h.g.BUILD and not h.info.visible; if is_instance_valid(h.wager) and h.wager.visible != on: h.wager.visible = false; if on: plaque(h)
static func draw(h: Hud, w: Dictionary, b: Dictionary) -> void:
	var new: bool = not is_instance_valid(h.wager); if not new: h.root.remove_child(h.wager); h.wager.queue_free()
	var s := StyleBoxFlat.new(); s.bg_color = Color(h.NAVY, 0.88); s.set_corner_radius_all(9); s.corner_detail = 1; s.border_color = Color(h.GOLD, 0.95 if w.get("on", false) else 0.45); s.set_border_width_all(2 if w.get("on", false) else 1); s.content_margin_left = 14; s.content_margin_right = 14; s.content_margin_top = 6; s.content_margin_bottom = 10
	var p := h.panel(h.root, s); h.wager = p; h.wager_b = null; h.root.move_child(p, h.horn.get_index()); p.mouse_filter = Control.MOUSE_FILTER_STOP; var c := h.col(p, 2)
	if b and w.is_empty():
		h.text(c, "Wager won" if b.won else "Wager lost", 22, h.GOLD if b.won else h.BAD, h.serif); h.text(c, words(b.gain) + (" today" if not goods(h.g) else "") if b.won else "%d %s through" % [b.through, name_of(b.foe, b.through)], 18, h.PALE, h.light_)
	else:
		h.text(c, "A wager", 22, h.GOLD, h.serif); var f := h.sprite(h.space(p, 0, 0), "foe_" + w.foe, Vector2.ZERO, 0.78); h.framed.append(f); var big := f.size; f.set_anchors_preset(Control.PRESET_TOP_RIGHT); f.offset_left = 4 - big.x; f.offset_right = 4; f.offset_top = -50; f.offset_bottom = big.y - 50          # his face looks over the rim
		h.text(c, "+%d %s tonight" % [w.many, name_of(w.foe, w.many)], 19, Color("ffb3a2")); h.text(c, "At most %d through:" % w.let if w.let else "None through:" , 17, h.DIM, h.light_)
		h.text(c, words(gain(w.id, w.night)) + " tomorrow", 19, Color("a6dc8c")); h.space(c, 0, 3)
		var a := h.button(c, "Taken" if w.on else "Take it", 20, "slim"); h.wager_b = a; a.custom_minimum_size.x = 196; h.key_on(a, "O"); h.key_signs[-1][2] = "wager"; h.dress_sign(h.key_signs[-1]); a.add_theme_color_override("font_color", h.GOLD if w.on else h.PALE); a.add_theme_color_override("font_hover_color", h.GOLD if w.on else h.PALE); a.pressed.connect(press.bind(h.g))
	h.fix(p, Control.PRESET_BOTTOM_RIGHT, Vector2(-12, -168)); h.fix.call_deferred(p, Control.PRESET_BOTTOM_RIGHT, Vector2(-12, -168)); if new and not h.still: h.appear(p, Vector2(40, 0), 0.3)
