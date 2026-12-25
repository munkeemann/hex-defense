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
	bosses()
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
