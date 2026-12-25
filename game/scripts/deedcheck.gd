extends "res://scripts/blowcheck.gd"
## One tower with a file of its own (scripts/deed), without a window: tools/deed.sh <tid>. It is put beside the road with two archers near it, the same short night is played without it and with it, for each of its picks; then its switch, its save, its effects, and its own check scripts/deed/<tid>_check.gd (static func run(c: Node), c = this).
const WAVE := [["goblin", 6, 0.0], ["orc", 5, 3.0], ["wolf_rider", 2, 8.0], ["harpy", 4, 6.0], ["sneak", 3, 9.0], ["ironclad", 3, 11.0], ["shaman", 1, 14.0], ["troll", 1, 15.0], ["wyvern", 1, 16.0]]
var id := ""
var at := []
var bare := {}
func go() -> void:
	g = get_parent(); await frames(3); Commanders.drafts = true; Commanders._lists.clear(); g.hud.begin(); g.begin_day(false); await frames(5); g.set_process(false); loud(false); bare = g.w.h.duplicate()
	var ids := []; for a in OS.get_cmdline_user_args(): if a.begins_with("--deed="): ids = Array(a.get_slice("=", 1).split(","))
	if "all" in ids: ids = Rows.all().keys().filter(func(k): return not Alliance.is_seat(k))
	if "all" in OS.get_cmdline_user_args() or "rules" in ids or ids.size() > 30: print("\nRULES of the deeds"); rules(); ids.erase("rules")
	for x: String in ids:
		if not Data.TOWERS.has(x): ok(false, "there is no scripts/deed/%s.json" % x); continue
		id = x; await look()
	print("DEED failures: ", bad); get_tree().quit(mini(bad, 1))
func clear() -> void: super.clear(); g.w.base.clear()
func look() -> void:
	var d: Dictionary = Data.TOWERS[id]; clear(); at = ground(id, 0.62, true); print("\nDEED %s: %s, tier %d, %s, %d hexagons, reach %d, fan %d%s" % [id, d.name, d.tier, d.cost, Data.size(id), d.range, d.arc, "  (DRAFT: only seen with --drafts)" if d.get("draft", false) else ""])
	row_(d); tell()
	var without := night([], false); print("     without it: ", without.say); var plain := night([]); print("     with it:    ", plain.say)
	var twice := night([]); ok(twice.say == plain.say, "the same night twice ends the same" + ("" if twice.say == plain.say else ": " + twice.say))
	if Ups.STEPS.has(id): for p: Array in [["a"], ["b"], ["a", "a"], ["a", "b"], ["a", "a", "a"], ["a", "a", "b"], ["b", "b", "a"], ["b", "b", "b"]]: print("     %-4s %s" % ["".join(p), night(p).say])
	if d.has("base"): floors()
	switches(); saves(); await shows()
	var own := Rows.AT + id + "_check.gd"; if ResourceLoader.exists(own): await load(own).run(self)
## Whatever a row must say, whoever wrote it.
## What every deed leans on (deed.gd), rule by rule: tools/deed.sh rules
func rules() -> void:
	stand("mangonel"); var x := Deed.new(); x.t = t; x.g = g; t.deed = x; var secs := func(s: float) -> void: for i in roundi(s * 20): Blows.step(g, 0.05); for f: Foe in g.foes: f.frozen -= 0.05; f.bare_for -= 0.05
	var f := foe("sneak", 400.0); f.hidden = true; Deed.reveal(f, 1.0); Traits.look(g); ok(not f.hidden and Traits.may(t, f), "reveal: seen by all"); secs.call(1.2); Traits.look(g); ok(f.woes.get("shown", 0.0) <= 0.0, "for a second")
	f = foe("harpy", 400.0); ok(not Traits.may(t, f), "a mangonel strikes no harpy"); Deed.pull_down(f, 2.0); ok(Traits.may(t, f) and hit(f) > 9.0, "pulled down it does"); secs.call(2.1); ok(not Traits.may(t, f), "2 s, then she is up again")
	f = foe("ironclad", 400.0); var n: float = f.hp; g.strike(f, 10.0, null); n -= f.hp; Deed.crack(f, 2.0); var m: float = f.hp; g.strike(f, 10.0, null); ok(near_(m - f.hp, 10.0) and n < 5.0, "cracked: %.1f of 10, then all of it" % n)
	f = foe("orc", 400.0); Deed.mark(f, 1.5, 2.0); Deed.mark(f, 1.2, 9.0); ok(near_(hit(f), 15.0), "marked: the stronger one holds"); Deed.slow(f, 0.6, 2.0); ok(near_(f.rate(), 0.6), "slowed to 60%")
	f = foe("orc", 400.0); f.frozen = 0.0; ok(Deed.hold(f, 2.0) and near_(f.frozen, 2.0) and f.woes.has("bound"), "held for 2 s"); secs.call(1.0); ok(not Deed.hold(f, 2.0), "nobody can hold him again meanwhile"); secs.call(1.3); ok(f.frozen <= 0.0 and not Deed.hold(f, 2.0), "nor for a while after it"); secs.call(2.5); ok(Deed.hold(f, 2.0) and f.frozen < 1.4, "the second time shorter: %.2f s" % f.frozen)
	f = foe("orc", 400.0); f.frozen = 0.0; f.tag = "boss"; Deed.hold(f, 2.0); ok(near_(f.frozen, 1.0), "kings half as long"); ok(not x.take_away(f, 3.0), "and nobody takes a king away")
	f = foe("orc", 400.0); f.hp *= 0.5; Deed.seal(f, 5.0); ok(f.woes.has("shut"), "sealed")
	f = foe("orc", 400.0); f.frozen = 0.0; ok(x.take_away(f, 1.0) and not f in g.foes and not f.visible and g.away.size() == 1, "taken away he is on no road"); for i in 22: Deed.night(g, 0.05)
	ok(f in g.foes and f.visible and g.away.is_empty() and not x.take_away(f, 1.0), "a second later he is back, and never goes twice")
	clear(); t = raise("mangonel", ground("mangonel")); x = Deed.new(); x.t = t; x.g = g; t.deed = x; fight(); g.hp = 100.0; var before: Array = x.road_before(); var at_: int = road.find(before[0]); f = one("orc", at_ - 1, 0.5, 100.0); f.frozen = 0.0; var bird := one("harpy", at_ - 1, 0.5, 100.0); bird.frozen = 0.0; t.cool = 999.0; var w_: Deed.Wall = x.stand_wall([before[0]], 25.0, 20.0)
	for i in 60: t.cool = 999.0; g.step(0.05)
	ok(f.cell == before[0] and w_.hp < 25.0 and bird.cell != before[0], "a gate stops who walks, not who flies; he strikes it: %d of 25 left" % w_.hp); for i in 160: t.cool = 999.0; g.step(0.05)
	ok(g.walls.is_empty() and road.find(f.cell) > at_, "it breaks and he goes on")
	g.hp = 100.0; g.bled = 0.0; ok(x.pay_health(5) and g.hp == 95.0 and g.bled == 5.0, "a tower takes 5 castle health"); g.hp = 13.0; ok(not x.pay_health(5) and g.hp == 13.0, "never below %d" % Deed.FLOOR)
	var a := raise("archer", ground("archer", 0.3)); a.lent = []; clear()
func row_(d: Dictionary) -> void:
	ok(d.name != id and Data.short(id).length() <= 10, "name \"%s\", on the card \"%s\"" % [d.name, Data.short(id)]); ok(d.text.length() <= 60, "its text is short: \"%s\" (%d letters)" % [d.text, d.text.length()])
	ok(Tower.KINDS.has(d.kind) and Tower.KINDS[d.kind].needs.all(func(k): return float(d[k][0] if d.get(k) is Array else d.get(k, 0.0)) > 0.0), "kind \"%s\" has the numbers it needs" % d.kind); ok(d.has("shared") == (id in Commanders.SHARED) and (id in Commanders.SHARED or id in Commanders.ALL.tollkeeper.towers), "it is on the list of somebody")
	var u: Array = Ups.STEPS.get(id, []); ok(u.size() == 3 and u.all(func(s): return s.has("a") and s.has("b")), "three times two picks")
	for i in u.size(): for p: String in u[i]: var r: Dictionary = u[i][p]; ok(r.text.length() <= 36 and not r.does.is_empty() and Nine.pic("sign_" + Choices.sign_of(r)) != null, "%s%d %s: \"%s\" does %s" % [p, i + 1, r.name, r.text, r.does])
func tell() -> void:
	print("     its card: ", ", ".join(Choices.first(id, Tower.law_of(id)).map(func(q): return "%s %s" % q)), "" if ResourceLoader.exists("res://assets/towers/%s.glb" % id) else "   (no model yet: a stand-in)")
func put(picks := []) -> Tower:
	g.put_tower(id, at[0], true, at[1]); t = g.towers[Tower.key_of(id, at[0])]; learn(t, picks); t.show_level(); if t.deed: t.deed.placed(true)
	Deed.lend(g); return t
## Two archers near it, the same ones with it and without it.
func archers_() -> void:
	var on := Hex.stand(Data.shape(id), at[0], at[1]); var n := 0
	for r in [1, 2, 3]: for q: Array in Hex.near(at[0].x & 1, 4):
		var v: Vector2i = at[0] + q[1]; if n >= 2 or v in on or not on.any(func(u): return Hex.dist(u, v) == r) or g.w.why_here("archer", v) != "": continue
		g.put_tower("archer", v, true, 0); n += 1
func night(picks := [], with := true, pays := true, hp := 1.0) -> Dictionary:
	clear(); g.w.put_back(bare); g.night_t = -1.0; g.state = g.BUILD; g.day = 0; g.hp = 100.0; g.rank = 4; g.workers = 9; for k in g.res: g.res[k] = 200
	if with: put(picks)
	archers_(); Deed.lend(g); if with and t.deed and t.deed.options().size() > 1: t.deed.pick = int(pays)
	var had: Dictionary = g.res.duplicate(); seed(7); g.start_night(); g.night_t = 0.0; g.queue.clear(); for q: Array in WAVE: for i in int(q[1]): g.queue.append([q[2] + i * 0.7, q[0], 0, hp])
	g.queue.sort_custom(func(a, b): return a[0] < b[0]); var paid: float = g.bled; var felt := {}; var secs := 0.0; var low := 100.0; var gained := {}
	while g.state == g.NIGHT and secs < 150.0:
		g.step(0.05); secs += 0.05; if g.state != g.NIGHT: break
		low = g.hp; for k in g.res: gained[k] = g.res[k] - had[k]
		for f: Foe in g.foes:
			for k: String in ["shown", "low", "mark", "bound", "shut", "tar"]: if f.woes.has(k): felt[k] = felt.get(k, 0.0) + 0.05
			if f.bare_for > 0.0: felt.cracked = felt.get("cracked", 0.0) + 0.05
	if secs >= 150.0: ok(false, "the night never ends")
	var morning := {}; if g.state == g.BUILD: for k in g.res: if g.res[k] - had[k] - gained.get(k, 0) != 0: morning[k] = g.res[k] - had[k] - gained.get(k, 0)
	var mine: float = t.dealt if with else 0.0; var others: float = g.towers.values().reduce(func(a, x): return a + x.dealt, 0.0) - mine; var some := {}; for k in gained: if gained[k]: some[k] = gained[k]
	var o := {"castle": low, "slain": g.slain, "mine": mine, "others": others, "felt": felt, "paid": paid, "gained": some, "morning": morning, "secs": secs}
	o.say = "castle 100 -> %d%s, %d slain in %d s, it dealt %d, two archers %d%s%s, by night %s, at dawn %s%s" % [low, " (it took %d)" % paid if paid > 0.0 else "", g.slain, secs, mine, others, ", " if felt else "", ", ".join(felt.keys().map(func(k): return "%s %d s" % [k, felt[k]])), some, morning, ", it remembers %s" % t.deed.memory if with and t.deed and t.deed.memory else ""]
	return o
## A tower on whose floor others stand ("base" in its row).
func floors() -> void:
	clear(); g.w.put_back(bare); g.state = g.BUILD; g.day = 0; g.hp = 100.0; g.rank = 4; g.workers = 9; for k in g.res: g.res[k] = 900
	put(); var me := t; var u: Vector2i = t.foot[0]; ok(g.why_not("archer", u) == "" and g.why_not(id, at[0], at[1]) != "" and g.why_not("raise", u) != "", "others may be built on its floor, no second one of its kind, no digging: \"%s\"" % g.why_not("archer", u))
	g.use("archer", u); var a: Tower = g.towers.get(u); ok(a != null and a != me and g.floor_of(a.foot) == me and me.deed.aboard() == [a], "an archer stands on it and it knows him; he has %s" % [a.lent.map(func(r): return r.name)]); g.remove(me.key()); ok(g.towers.size() == 2, "it is not taken down from under him")
	ok(range(g.w.land.spawn.size()).all(func(i): return g.way(i).all(func(v): return not v in me.foot)), "nobody's road leads over it"); var h: Dictionary = g.w.h.duplicate(); g.restore(bytes_to_var(var_to_bytes(g.save()))); ok(g.towers.size() == 2 and g.w.h == h and g.returned == 0, "both are there again after a save, the ground as it was")
	g.remove(u); g.remove(at[0] + Tower.BELOW); ok(g.towers.is_empty() and g.w.h == bare and g.w.base.is_empty(), "first he, then it: the land is as it was before")
func switches() -> void:
	if not Data.TOWERS[id].has("own") and not t.deed: return
	clear(); g.state = g.BUILD; g.hp = 100.0; put(); if t.deed == null or t.deed.options().size() < 2: return
	var o: Array = t.deed.options(); var new: int = t.deed.pick; for x: String in o: g.flip(t)
	ok(t.deed.pick == new, "its switch: %s, a new one: %s" % [o, o[new]]); t.deed.pick = 0; g.flip(t); var due: int = t.deed.toll(); var paid := night(); ok(due == 0 or paid.paid == due, "it asks for %d and takes %d" % [due, paid.paid]); var free := night([], true, false); print("     not switched on: ", free.say)
	if due > 0: clear(); g.hp = Deed.FLOOR + due - 1; put(); t.deed.pick = 1; Deed.nightfall(g); ok(g.hp == Deed.FLOOR + due - 1 and not t.deed.paid, "it never takes the castle below %d" % Deed.FLOOR)
func saves() -> void:
	clear(); g.w.put_back(bare); g.state = g.BUILD; g.hp = 100.0; put(["a"] if Ups.STEPS.has(id) else []); if t.deed == null: return
	t.deed.memory.trial = 3; if t.deed.options().size() > 1: t.deed.pick = 1
	var was := t.deed.keep().duplicate(true); var m: Dictionary = bytes_to_var(var_to_bytes(g.save())); g.restore(m); t = g.towers.get(Tower.key_of(id, at[0])); ok(t != null and t.deed.keep() == was, "saved and brought back it is the same: %s" % [was])
## The same with everything one sees: only that nothing breaks. The panel and the words over its card, too.
func shows() -> void:
	night(["a", "a", "a"] if Ups.STEPS.has(id) else []); loud(true); clear(); g.state = g.BUILD; g.hp = 60.0; for k in g.res: g.res[k] = 900
	put(["b"] if Ups.STEPS.has(id) else []); archers_(); g.hud.changed(); g.pick(t.key()); await frames(2); var l: Array = g.hud.info_box.find_children("*", "Label", true, false).map(func(x): return x.text); ok(g.hud.info.visible, "its panel: %s" % " | ".join(l.filter(func(s): return s != "")))
	g.hud.say(id); await frames(1); print("     over its card: ", " | ".join(g.hud.tip_box.find_children("*", "Label", true, false).map(func(x): return x.text).filter(func(s): return s != ""))); g.hud.unsay(); g.pick(g.NOWHERE)
	if t.deed: if t.deed.options().size() > 1: t.deed.pick = 1
	if t.deed: Deed.nightfall(g)
	fight(); g.hp = 60.0; for i in 7: var f := one(["goblin", "orc", "harpy", "ironclad", "sneak", "troll", "wyvern"][i], maxi(1, (reach(t)[0] if reach(t) else road.size() / 2) - 2 + i % 3), 0.5, 1.0); f.frozen = 0.0
	for i in 160: g.step(0.05); if i % 8 == 0: await frames(1)
	Woes.of(g)._process(0.05); if t.deed: g.state = g.NIGHT; t.deed.dawn(); t.deed.brings()
	loud(false); clear(); print("     its effects ran without a mistake")
