extends "res://watertest.gd"
## The long run (scripts/long.gd), by the rules alone: tools/long.sh.
## --part=plans: the nights of the twelve-night runs as one number each. It must stay what it was before there was a long run (WAS), unless somebody changes those nights on purpose.
func run() -> void:
	g = get_parent(); await get_tree().process_frame; Foe.bare = true; process_mode = Node.PROCESS_MODE_ALWAYS; g.marks.process_mode = Node.PROCESS_MODE_DISABLED
	match arg("part", "plans"):
		"plans": plans()
		"calendar": calendar()
		"rules": rules()
		"land": land()
		"kept": kept_nights()
		"sets": sets()
		"great": g.add_child(load("res://greattest.gd").new()); queue_free(); return          # the three great foes: tools/great.sh
	print("LONG failures: ", bad); get_tree().quit(mini(bad, 1))
const WAS := {"": 3007773680, "three": 4177602124}          ## of the release of 25 December, 5 pm (RUN.late), measured there too
func plans() -> void:
	for l: String in ["", "three"]:
		var all := []
		for sd in range(1, 41):
			open(sd, l)
			for n in range(1, 25): var p: Dictionary = g.run.plan(n); all.append([p, g.run.hit("orc", ""), g.run.hit("troll", "boss")]); g.run.past.append(p.mood); g.day = n
			g.day = 0
		print("PLANS %s %d" % [l if l else "valley", all.hash()])
		ok(all.hash() == WAS[l], "the nights of %s are what they were" % [l if l else "the valley"])

## --part=kept: the fifty nights of a run from before 26 December 2026, on lands with one to four gates, as one number: what it was in that version (aaf91c1), measured there with these very lines.
const WAS_KEPT := 2706586096
func kept_nights() -> void:
	var all := []; var gates := {}
	for sd in range(1, 13):
		var gr := Grow.new(sd); gr.enrich(); gr.sites = true
		for k in 6:
			var may: Array = Grow.CARDS.keys().filter(func(c): return Grow.CARDS[c].fork.is_empty() == (k >= sd % 4) and gr.places(c)); if may.is_empty(): continue
			var q: Array = gr.places(may[sd % may.size()])[0]; gr.add(may[sd % may.size()], q[0], q[1], q[2])
		g.day = 0; g.run = Run.new(); g.w = g.run.open(g, {"kind": Long.LEVEL, "grow": gr.save()}); g.board.w = g.w; gates[g.w.land.spawn.size()] = gates.get(g.w.land.spawn.size(), 0) + 1
		for n in range(1, 51): g.day = n - 1; var p: Dictionary = g.run.plan(n); all.append([p, g.run.hit("orc", ""), g.dawn_gift(), g.run.R.farms, g.run.muster(n)]); g.run.past.append(p.mood)
	print("KEPT ", all.hash(), " gates ", gates)
	if "--each" in OS.get_cmdline_user_args(): for i in all.size(): print("KEPT %d/%d %d %s" % [i / 50 + 1, i % 50 + 1, all[i].hash(), JSON.stringify(all[i][0]).left(300)])
	ok(all.hash() == WAS_KEPT, "a run from before keeps its nights, its gifts and its farms")
func seeds() -> Array: return range(int(arg("seed", "1")), int(arg("seed", "1")) + int(arg("runs", "1")))
## --part=calendar [--seed=n]: the fifty nights of one seed, one line each, on land taken at random.
func calendar() -> void:
	for sd: int in seeds():
		open(sd, Long.LEVEL); print("HOSTS ", " ".join(g.run.hosts), " BOSSES ", " ".join(g.run.bosses))
		for n in range(1, 51):
			grow_to(n); var p: Dictionary = g.run.plan(n); var of := {}; var hp := 0.0; var king := ""; var heads := 0
			for q in p.groups:
				of[q[1]] = of.get(q[1], 0) + q[2]; heads += q[2]; var one: float = Data.FOES[q[1]].hp * p.tough * (q[5] if q.size() > 5 else 1.0); hp += one * q[2]; if q.size() > 7 and q[7] == "boss": king = " | %s %d" % [q[6], one]
			print("%2d %-10s %-9s tough %.2f gates %d %3d foes %6d health: %s%s" % [n, p.mood, p.twist, p.tough, g.w.land.spawn.size(), heads, hp, " ".join(of.keys().map(func(k): return "%s %d" % [k, of[k]])), king])
## --part=rules: what has to hold in every long run.
func rules() -> void:
	var L: Dictionary = Long.RULES; var clash := []
	for n: int in L.land: if n + 1 in L.decrees or n in L.allies: clash.append(n)
	for n: int in L.allies: if n + 1 in L.decrees: clash.append(n)
	ok(clash.is_empty(), "no morning has two of land, ally and decree: %s" % [clash]); ok(Long.rules().budget.size() == 50 and Long.rules().tough.size() == 50, "numbers for fifty nights")
	var orders := {}; var faces := 0; var worst := 0; var same := []; var twists := {}; var ever := {}
	for sd: int in range(1, int(arg("runs", "8")) + 1):
		open(sd, Long.LEVEL); orders[" ".join(g.run.hosts)] = true; var met := {}; var kings := []; var nights := {}
		for n in range(1, 51):
			grow_to(n); var p: Dictionary = g.run.plan(n); var of := {}; var heads := 0; for q in p.groups: of[q[7] if q.size() > 7 else q[1]] = true; heads += q[2]; met[q[1]] = true
			faces = maxi(faces, of.size()); worst = maxi(worst, heads); if p.twist: twists[p.twist] = twists.get(p.twist, 0) + 1
			var his: bool = n in Long.BOSS_NIGHTS or n == 50
			if his != of.has("boss"): ok(false, "a boss in night %d of seed %d: %s" % [n, sd, of.has("boss")])
			if his: kings.append(g.run.king_key(n))
			elif n > 2: nights[p.mood] = nights.get(p.mood, 0) + 1
			if g.run.past.size() > 1 and n > 2 and p.mood != "boss" and p.mood == g.run.past[n - 2]: same.append([sd, n])
		if kings != g.run.bosses or kings.size() != 5 or not Kings.ALL[kings[4]].has("great") or range(4).any(func(i): return Kings.ALL[kings[i]].has("great") or kings.count(kings[i]) > 1): ok(false, "four different bosses and a great foe: %s" % [kings])
		for k in met: ever[k] = ever.get(k, 0) + 1
		var missing: Array = Data.RUN.first.keys().filter(func(k): return not met.has(k)); if missing: print("seed %d never met %s" % [sd, missing])
	ok(orders.size() > 3, "%d orders of hosts" % orders.size()); ok(faces <= 6, "at most six faces in the panel: %d" % faces); ok(worst <= 190, "never more than the crowd holds: %d" % worst); ok(same.is_empty(), "never the same night twice in a row: %s" % [same]); print("TWISTS ", twists)
	bosses(); ally_house(); one_gate(); sets(); known(); hurried()
## A level of an ally's house costs more in the long run (RULES.ranks), and what is asked before has to be what is taken after. With what the twelve nights would ask, or one short in any store, the button is off and nothing is paid.
func ally_house() -> void:
	var was: Array = Commanders.allies; var calm: bool = g.quiet; g.quiet = true; open(3, Long.LEVEL); g.rank = 4; g.workers = 9; g.run.allies = [{"who": "thane", "branch": Alliance.LOAN.thane.lend[0], "day": 0}]; Commanders.allies = g.run.allies
	var id := Alliance.seat("thane"); var at := Alliance.place_for(g, id); Alliance.place(g, id, at[0], at[1]); var t := Alliance.house(g, "thane"); ok(t != null, "an ally's house stands in the long run")
	for to: int in [3, 4]:
		t.lvl = to - 1; var c := Alliance.price(to, g.run.R.ranks); var few := Alliance.price(to); ok(c.gold > few.gold, "level %d costs %s here, %s in twelve nights" % [to, c, few]); var tries := [few]; for k: String in c: tries.append(c.merged({k: c[k] - 1}, true))
		for s: Dictionary in tries:
			g.res = {"gold": 0, "wood": 0, "stone": 0, "mana": 0, "silver": 0}.merged(s, true); for x in g.hud.info_box.get_children(): g.hud.info_box.remove_child(x); x.queue_free()
			Alliance.panel(g.hud, t); var b: Button = g.hud.info_box.find_child("Raise", true, false); var off: bool = b != null and b.disabled; var paid := Alliance.raise(g, t)
			if not off or paid or t.lvl != to - 1 or g.res.values().min() < 0: ok(false, "level %d with %s: button off %s, raised %s, left %s" % [to, s, off, paid, g.res]); t.lvl = to - 1
		g.res = {"gold": 0, "wood": 0, "stone": 0, "mana": 0, "silver": 0}.merged(c, true); ok(Alliance.why_not_raise(g, t) == "" and Alliance.raise(g, t) and t.lvl == to and g.res.values().max() == 0, "with exactly its price it goes up, and nothing is left: %s" % g.res)
	Commanders.allies = was; g.quiet = calm
## No land of the long run opens a second enemy gate: 20 valleys, nine pieces each, whatever is taken, and all three that lie there every time. One of them is a strong one and one a rich one. A run from before that has more gates keeps them and goes on.
func one_gate() -> void:
	var bad_ := []; var few := []; var poor := []; var n := 0
	for sd in range(1, 21):
		var gr := Grow.new(sd); gr.one = true; gr.lush = true; gr.enrich(); gr.sites = true; var r := RandomNumberGenerator.new(); r.seed = sd
		for k in 9:
			var off := Array(gr.offers()); if off.size() != 3 or Array(gr.clone().offers()) != off: few.append([sd, k, off])
			if not off.any(Goods.strong) or not off.any(Goods.rich): poor.append([sd, k, off])
			for c: String in off: n += 1; var q: Array = gr.places(c)[0]; if gr.preview(c, q[0], q[1], q[2]).gates.size() != 1: bad_.append([sd, k, c])
			if off: var c: String = off[r.randi() % off.size()]; var q: Array = gr.places(c)[0]; gr.add(c, q[0], q[1], q[2])
		if gr.mouths().size() != 1: bad_.append([sd, "in the end", gr.mouths().size()])
	ok(bad_.is_empty() and few.is_empty(), "one gate after nine pieces, three lands every time (%d looked at): %s %s" % [n, bad_, few]); ok(poor.is_empty(), "a strong and a rich one among them: %s" % [poor])
	var old := Grow.new(7); old.enrich(); old.sites = true
	for k in 6:
		if old.mouths().size() >= 3: break
		var forks: Array = Grow.CARDS.keys().filter(func(c): return not Grow.CARDS[c].fork.is_empty() and old.places(c, true)); if forks.is_empty(): break
		var q: Array = old.places(forks[0])[0]; old.add(forks[0], q[0], q[1], q[2])
	var kept := old.save(); kept.erase("one"); kept.erase("lush"); g.run = Run.new(); g.w = g.run.open(g, {"kind": Long.LEVEL, "grow": kept}); g.day = 24
	var ends := old.mouths().size(); ok(ends > 1 and g.w != null and g.w.land.spawn.size() == ends and not g.run.grow.lush, "a run that has %d gates already is taken up with them" % ends); if g.w == null: return
	var off := Array(g.run.grow.offers()); ok(off.size() == 3 and off.all(func(c): return Grow.CARDS[c].fork.is_empty()), "and gets no other: %s" % [off]); while g.run.past.size() < 24: g.run.past.append("horde")
	var p: Dictionary = g.run.plan(25); ok(p.groups.any(func(q): return q[4] > 0) and p.groups.all(func(q): return q[4] < ends) and g.run.muster(25).size() > 20, "its night comes by all of them")
## The sets of numbers (Long.SETS): a run is begun with one and keeps it, one from before has none, and with none everything is as it always was.
func sets() -> void:
	ok(Long.SETS.has(Long.NEW) and Long.NEW != "" and not ["sums", "steps", "swing", "banner"].any(func(k): return Long.SETS[Long.NEW].has(k) or Long.SETS[""].has(k)), "new runs begin with a set that has a name, and it leaves the towers alone"); var twelve := hash(plan_of(5, "", 9))
	open(5, Long.LEVEL); ok(g.run.numbers == Long.NEW, "a new run takes \"%s\"" % Long.NEW); for n in range(1, 26): grow_to(n)
	var fresh: int = hash(g.run.plan(25)); var kept: Dictionary = {"kind": Long.LEVEL, "grow": g.run.grow.save(), "luck": g.run.luck.duplicate(true), "past": g.run.past.duplicate(), "boss": g.run.boss.duplicate(true)}
	var again := func(more: Dictionary) -> int:
		g.run = Run.new(); g.w = g.run.open(g, kept.merged(more).duplicate(true)); g.day = 24; g.run.past = kept.past.duplicate(); return hash(g.run.plan(25))
	ok(again.call({"numbers": Long.NEW}) == fresh, "it goes on with it"); var bare: int = again.call({"numbers": ""}); ok(bare != fresh and again.call({}) == bare and g.run.numbers == "" and not Tower.sums and Tower.force(6) == Data.LEVELS[6].dmg, "a run that names no set has the nights from before"); ok(again.call({"numbers": "fair"}) != bare and g.run.numbers == "fair" and Tower.sums and Tower.force(6) == 3.4 and Tower.force(4) == Data.LEVELS[4].dmg, "one that names a set goes on with it")
	var id: String = Data.TOWERS.keys().filter(func(k): return Data.TOWERS[k].kind == "arrow" and not Data.TOWERS[k].has("seat"))[0]; var laws := Tower.laws
	Tower.laws = [{"all": true, "dmg": 1.3, "wait": 0.8}, {"all": true, "dmg": 1.2, "wait": 0.8}, {"all": true, "dmg": 0.5}]; var l := Tower.law_of(id); ok(is_equal_approx(l.dmg, 0.75) and is_equal_approx(l.wait, 1.0 / 1.5), "+30%% and +20%% are half as much again, a loss counts whole: %.3f, pause %.3f" % [l.dmg, l.wait])
	Long.use(""); l = Tower.law_of(id); ok(is_equal_approx(l.dmg, 0.78) and is_equal_approx(l.wait, 0.64), "and without a set they are multiplied: %.3f, %.3f" % [l.dmg, l.wait]); Tower.laws = laws
	var lead: Array = [g.commander, g.skills, Commanders.now]; g.commander = "marshal"; Commanders.now = "marshal"; g.skills = ["banner"]
	for v: Vector2i in g.w.h.keys(): if g.towers.size() < 24 and g.w.why_here(id, v) == "": g.put_tower(id, v, true, 0)
	var one: Tower = g.towers.values()[0]; var n: int = g.towers.size(); Deeds.stand(g); ok(n == 24 and is_equal_approx(one.aid, 1.3), "One Banner with %d towers: x%.2f" % [n, one.aid]); ok(Commanders.words(Commanders.skill("marshal", "banner")) == Commanders.skill("marshal", "banner").text, "and says so")
	Long.use("fair"); Deeds.stand(g); ok(is_equal_approx(one.aid, 1.2) and "20% at most" in Commanders.words(Commanders.skill("marshal", "banner")), "with the limit x%.2f, and its card says that: %s" % [one.aid, Commanders.words(Commanders.skill("marshal", "banner"))])
	one.gifts = {"oak": true}; one.law = {}; one.aid = 1.0; one.blessed = 0.8; ok(is_equal_approx(one.wait(), one.d.cd / (1.0 / 0.8 + 1.0 / Data.GIFTS.oak.cd - 1.0)), "an oak and a neighbour that makes it quicker add up too")
	g.commander = lead[0]; g.skills = lead[1]; Commanders.now = lead[2]; for t: Tower in g.towers.values(): g.w.clear(t.foot); t.free()
	g.towers.clear(); ok(hash(plan_of(5, "", 9)) == twelve and not Tower.sums and not Long.now.has("troop"), "twelve nights after it know nothing of all that")
func plan_of(sd: int, l: String, n: int) -> Dictionary:
	open(sd, l); g.day = n - 1; while g.run.past.size() < n - 1: g.run.past.append(g.run.plan(g.run.past.size() + 1).mood)
	return g.run.plan(n)
## One tower that does the whole night alone is known from then on, in a set with "troop".
func known() -> void:
	open(3, Long.LEVEL); for n in range(1, 26): grow_to(n)
	g.run.luck.erase("sent"); var id := "mangonel"; var at: Array = g.w.h.keys().filter(func(v): return g.w.why_here(id, v) == ""); var l: Array = []
	for k: String in [id, "archer", "archer"]: var v: Vector2i = at.filter(func(u): return l.all(func(t): return Hex.dist(t.cell, u) > 4))[0]; g.put_tower(k, v, true, 0); l.append(g.towers[Tower.key_of(k, v)])
	for t: Tower in l: t.set_meta("horn", t.dealt); t.dealt += 40.0
	g.stats.met = ["goblin", "orc"]; g.rank = 3
	g.run.learn(); ok(not g.run.luck.has("sent"), "where nobody does more than half of a night nobody is known"); var was: Dictionary = g.run.plan(26).duplicate(true); var next := hash(g.run.plan(25))
	l[0].dealt += 1000.0; g.run.learn(); ok(not g.run.luck.has("sent"), "a kind he has never met is not sent"); g.stats.met = ["goblin", "orc", "harpy", "shade", "ironclad"]; g.run.learn(); var k: String = g.run.troop(26); ok(k in ["harpy", "shade"] and not l[0].knows.has("air") and not l[0].knows.has("sight"), "a mangonel did it all: two nights later somebody comes whom it cannot strike (%s)" % k)
	var n := 0; for q in g.run.plan(26).groups: if q[1] == k: n += q[2]
	ok(hash(g.run.plan(25)) == next and (n >= Long.TROOP[1] or was.groups.any(func(q): return q[1] == k)), "%d of them, the forecast says so, and the next night stays what it was" % n); ok(bytes_to_var(var_to_bytes(g.run.luck)).sent[26] == k, "it is kept with the run")
	g.day += 1; g.run.learn(); g.day += 1; g.run.learn(); ok(g.run.luck.sent.keys() == [26], "no second one within three nights: %s" % [g.run.luck.sent.keys()]); g.day += 1; g.run.learn(); ok(g.run.luck.sent.keys() == [26, 29], "after that there may be one again: %s" % [g.run.luck.sent.keys()])
	var both := range(21, 41).filter(func(n): return Long.guest(g.run.hosts, n) != ""); var n_: int = both[0]; var other: String = Long.TROOPS.values().filter(func(x): return x != Long.guest(g.run.hosts, n_) and g.run.R.first[x] <= n_)[0]; g.run.luck.sent = {n_: other}; g.run._plans.clear()
	ok(g.run.troop(n_) == other and g.run.troop(both[1]) == Long.guest(g.run.hosts, both[1]), "never two troops in one night: the one against the tower goes first, the beaten host sends his the next time (%d nights may have one)" % both.size())
	for t: Tower in l: g.w.clear(t.foot); t.free()
	g.towers.clear()
## The hosts march from the second chapter on, kings, champions and the troll with the purse keep their own pace, and all still come when the plan says. One archer beside the road: looked at is a hexagon he sees (where nobody sees them they have always run).
func hurried() -> void:
	ok(Long.march(10) == 1.0 and is_equal_approx(Long.march(25), Long.MARCH) and Long.march(50) == Long.march(25), "they march from night 11 on, and from night 25 no faster")
	open(3, Long.LEVEL); for n in range(1, 30): grow_to(n)
	var road: Array = g.way(0); var v: Vector2i = g.w.h.keys().filter(func(u): return g.w.why_here("archer", u) == "" and road.slice(2, 9).any(func(x): return Hex.dist(x, u) <= 2))[0]; g.put_tower("archer", v, true, 0); var cells: Dictionary = g.towers.values()[0].cells
	var at: Array = range(1, 14).filter(func(i): return cells.has(road[i])); ok(not at.is_empty(), "an archer sees the road near the gate"); if at.is_empty(): g.towers.clear(); return
	var calm := 0
	for n: int in [27, 30]:
		g.day = n - 1; var q_: Array = g.run.muster(n); var i: int = at[0]; var marched := 0; var wrong := []; var quick: float = Data.TWISTS.haste.pace if g.run.plan(n).twist == "haste" else 1.0
		for q in q_:
			var d: Dictionary = Data.FOES[q[1]]; if d.climb == Flight.FLY or d.climb == Swim.SWIM or g.way(q[2], d.climb, d.get("float", false), q[6]).slice(0, i + 4) != road.slice(0, i + 4): continue          # (who climbs takes a road of his own)
			var h: PackedFloat32Array = g.run.haste[g.run.his(q[1], q[2], q[6], q[5])]; var by: float = h[i] / g.run.pace_on(road[i], d.get("float", false)) / quick
			if Long.calm(q[1], q[5]):
				calm += 1
				if by > Data.RUN.pace * 1.001: wrong.append([q[1], by])
			else:
				marched += 1
				if by < Long.MARCH * 0.999: wrong.append([q[1], by])
		ok(marched > 20 and wrong.is_empty(), "night %d: %d march, kings and champions keep their pace %s" % [n, marched, wrong])
		ok(q_.all(func(q): return q[0] >= -0.01), "and nobody starts before the horn")
	ok(calm > 0, "%d kings and champions were among them" % calm); g.towers.clear()
## Who is drawn, and what becomes of one who got through.
func bosses() -> void:
	var small := {}; var great := {}; for sd in 400: var l := Long.draw(sd); great[l[4]] = great.get(l[4], 0) + 1; for i in 4: small[l[i]] = small.get(l[i], 0) + 1
	ok(small.size() == 9 and great.size() == 3 and small.values().min() > 110 and great.values().min() > 95, "400 seeds draw all: %s %s" % [small, great])
	var weak := Kings.ALL.values().filter(func(k): return not k.has("great")).map(func(k): return k.weak); ok(weak.all(func(w): return weak.count(w) == 1), "each mini boss has a weakness of his own")
	# whoever leads, without an ally, with the castle of day 9: two towers at least against each, one of them for all, one of them small
	var led: String = Commanders.now; var beside: Array = Commanders.allies; Commanders.allies = []
	for who: String in Commanders.ALL:
		Commanders.now = who
		for w: String in Kings.WEAK:
			var l := Kings.answers(2, w); var both: Array = l.filter(func(id): return id in Commanders.SHARED); print("ANSWERS %s | %s | %s" % [who, w, ", ".join(l.map(func(id): return "%s%s %d %dg" % ["*" if id in Commanders.SHARED else "", Data.TOWERS[id].name, Data.tier(id), Data.TOWERS[id].cost.gold]))])
			if l.size() < 2 or both.is_empty() or Data.TOWERS[l[0]].cost.gold > 130: ok(false, "%s against %s: %s" % [who, w, l])
	Commanders.now = led; Commanders.allies = beside
	ok(range(50).all(func(sd): return Long.draw(sd) == Long.draw(sd)), "the same seed, the same bosses")
	for key: String in Kings.ALL: if Kings.can(key) == "" or Kings.helps(key) == "" or not Data.FOES.has(Kings.ALL[key].kind) or Kings.can(key).length() > 36 or not Kings.ALL[key].has("great") and not Kings.WEAK.has(Kings.ALL[key].get("weak", "")) or Kings.helps(key).length() > 42: ok(false, "the row of %s" % key)
	open(3, Long.LEVEL); grow_to(9); var r: Run = g.run; var one: String = r.bosses[0]; var many: int = Kings.ALL[one].get("many", 1); g.day = 8; ok(r.king_key(9) == one and r.king_key(19) == r.bosses[1] and r.king_key(10) == "" and not r.ally_due(), "night 9: %s" % one)
	r.muster(9); for f: Array in g.run.plan(9).groups.filter(func(q): return q.size() > 7): g.spawn([0.0, f[1], f[4], f[5], f[6], "boss", 0])
	var f_tough: float = r.plan(9).tough; var share_: float = r.plan(9).groups.filter(func(x): return x.size() > 7)[0][5]
	var his: Array = g.foes.duplicate(); g.state = g.NIGHT; g.hp = 1e6; for i in his.size() - 1: his[i].hurt(1e9, g)
	var last: Foe = his[-1]; last.hp = last.full * 0.1; g.foe_hits(last); g.next_day(); ok(his.size() == many and g.day == 9 and r.king_key(10) == one and not r.ally_due() and r.boss.left == [Kings.LEAST], "he got through with a tenth of his health: he comes again in night 10, nobody joins, %s" % [r.boss])
	var kept := var_to_bytes(r.boss); r.boss = bytes_to_var(kept); r.muster(10); var q: Array = r.plan(10).groups.filter(func(x): return x.size() > 7); g.foes.clear(); for f: Array in q: g.spawn([0.0, f[1], f[4], f[5], f[6], "boss", 0])
	ok(his.all(func(f): return f.d.name == Kings.ALL[one].name and absf(f.full - Data.FOES[f.kind].hp * f_tough * share_) < 1.0), "his health is what the plan says: %d" % his[0].full)
	last = g.foes[-1]; ok(q.size() == 1 and absf(last.hp / last.full - Kings.LEAST) < 0.001 and r.plan(10).mood == "boss" and r.plan(10).twist == "", "alone, with a third of his health"); g.state = g.NIGHT; last.hurt(1e9, g); g.next_day()
	ok(r.king_key(11) == "" and r.king_key(19) == r.bosses[1] and r.boss.slain == 1 and (r.ally_due() or r.grows(g.day)), "slain: an ally may join now, and night 19 has the next one: %s" % [r.boss]); g.state = g.BUILD
	# the great foe at the gate, nobody there to strike him
	r.boss = {"slain": 4, "left": [], "who": "", "nights": {}}; g.foes.clear(); g.queue.clear(); g.day = 49; r.past.resize(49); for i in 49: r.past[i] = "horde"
	r.muster(50); var big: Array = r.plan(50).groups.filter(func(x): return x.size() > 7)[0]; g.spawn([0.0, big[1], big[4], big[5], big[6], "boss", 0]); var f_: Foe = g.foes[-1]; f_.i = f_.path.size() - 1; f_.cell = f_.path[-1]; g.hp = Data.CASTLE_HP; g.state = g.NIGHT; g.queue.append([9999.0, "goblin", 0, 1.0, "", ""]); var t := 0.0; var since := -1.0
	while t < 60.0 and g.hp > 12.0 and g.foes.has(f_): g.step(0.05); t += 0.05; if since < 0.0 and g.hp < Data.CASTLE_HP: since = t
	ok(g.foes.has(f_) and t - since + 3.0 >= 20.0 and g.hp <= 12.0, "%s at the gate: a whole castle holds out %.0f s, and he does not leave" % [f_.d.name, t - since + 3.0]); g.foes.clear(); g.queue.clear(); g.state = g.BUILD
## --part=land --runs=n: how large the land becomes in fifty days: hexagons, gates, steps of road, and what taking it costs.
func land() -> void:
	for sd: int in seeds():
		open(sd, Long.LEVEL); var says := []; var most := 0.0
		for n in range(1, 51):
			var t0 := Time.get_ticks_usec(); grow_to(n); var t := (Time.get_ticks_usec() - t0) / 1000.0; if g.run.grows(n - 1): most = maxf(most, t)
			if n in [1, 11, 21, 31, 41, 50]:
				var gr: Grow = g.run.grow; var r: Array = Array(gr.mouths()).map(func(i): return gr.steps(i)); var lo := Vector2.INF; var hi := -Vector2.INF; for v in g.w.h: var x: Vector2 = Hex.centre(v); lo = lo.min(x); hi = hi.max(x)
				says.append("d%d %d gates, %d hex %s wide, roads %s" % [n, r.size(), g.w.h.size(), (hi - lo).round(), r])
		var t1 := Time.get_ticks_usec(); var kept: Dictionary = g.run.grow.save(); var bytes := var_to_bytes(kept).size(); Grow.from(kept.merged({"level": Long.LEVEL})); print("LAND seed %d pieces %d, most %d ms a morning, %d ms to open again, %d bytes: %s" % [sd, g.run.grow.log.size(), most, (Time.get_ticks_usec() - t1) / 1000, bytes, "; ".join(says)])
## As in the game: what was fought is known before the next land comes (else that land would plan the coming night without it).
func grow_to(day_: int) -> void:
	for n in range(g.day + 1, day_ + 1): while g.run.past.size() < n - 1: g.run.past.append(g.run.plan(g.run.past.size() + 1).mood)
	super(day_); g.run.skipped()
