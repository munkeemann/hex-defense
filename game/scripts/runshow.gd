extends "res://scripts/demo.gd"
## True pictures of a growing valley: tools/shot.sh run4_day1,run4_choice,run4_day3,run4_night3,run4_day7,run4_wide7,run4_end9 (run<seed>_<what><day>)      -> out/hex_run4_day1.png ...
##   day<n> | wide<n> (all the way out) | hero<n> (the picture's camera, in the evening) | gate<n> (at the first enemy gate) | piece<n> (the newest land) | split<n> (where a road parts) | meet<n> (with --three: where roads were led together), stump<n> (built on an old road beside the castle) | tower<n> (a tower picked, one that the land helps if there is one)
##   road<n> (somebody of tonight is pointed at, --kind=champion --zoom=44 --fork=0: his roads are lit), lane<n> (he walks there by night, --zoom=18)
##   tree<n> (the commander's skills: --gold=900 --learnt=ranks,drill) | eve<n> (the sun goes down) | moon<n> (the moon comes up) | night<n> | better<n> (a tower picked in the night) | fight<n> (close to the enemy, --after=40 seconds into the night) | trader<n> | decree<n> (n = 2, 6, 10), decreed<n> (the first one was just picked) | end<n> | won<n>        choice<n>, then chosen, rise40, rise90, rise150, after (the clock of the rising land in hundredths): new land in the morning of day n
##   the morning: dawn<n> (night n was held, twelve came through) | morrow<n> (day n after such a night) | calm<n> (nobody came through) | idle<n> (two workers, 200 gold: the tag at the horn), busy<n> (no worker: none) | asked<n> (an upgrade is refused for stone, the trader offers it), poor<n> (the gold is not there) | dig<n> (the hint about high ground) | last<n> (the last enemy of the night falls, --after=5 frames later)      --goods=stone,wood what is missing
##   brown<n>, grey<n>, snow<n>, earth<n> (over the largest table top, grey crag, snow or brown rock; --zoom=22 --hour=night --south=3 --bare=1)
##   trail<n> (three pictures: a trail of tonight, a tower in the hand over it, the tower built: --who=archer,ballista --zoom=30 --way=4: how much another way at least)
##   foes<n> (the new enemies, each at what he does: foeshow.gd)
##   the ally (from day 7 on): ally<n> (three offer it, --pick=1: that card chosen), place<n> (his house in the hand), bar<n> (his towers on the bar, --level=2: that tier), allied<n> (it stands), house<n> (its panel), lent<n> (his skills), --ally=thane: who, --level=3; level1 to level4 (his house at that level), seat1 to seat4 (the castle at that rank), climb1 to climb3 (it is just being raised, --at=0.5 seconds after)      --hour=night: seat, level and allied by night
##   those who come by water: newts<n>, raft<n>, deep<n> and ford<n> (the river troll below and above), ashore<n> (the raft has landed), sinks<n> (it goes down), plunge<n> and newtfall<n> (over a waterfall), stands<n> (the troll at a ford)
##   life.gd: birds<n> (the castle by day, --clock=12 seconds later) | glow<n> (the castle by night, fireflies) | hurt<n> (at 40 health, by night) | sore<n> (by day) | fall20, fall60, fall95 (the castle comes down, hundredths of a second after the last blow)
##   the commander's great skills (deeds.gd): angel<n> (she strikes), wyrm<n> (--at=2.8 seconds after he was called), shield<n> (the Sanctuary takes a blow), owl<n> and woods<n> (the Druid's owl dives, his woods strike)      --close=22: how near; --commander=thane for his
var bot: Node
func run() -> void:
	if DisplayServer.get_name() != "headless": get_window().mode = Window.MODE_WINDOWED
	RenderingServer.render_loop_enabled = false; Engine.max_fps = 30; g = get_parent(); g.mouse = Vector2(-9000, 500); await frames(4); var list: PackedStringArray
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="): list = a.substr(7).split(",")
		if a.begins_with("--out="): out = a.substr(6)
		if a.begins_with("--size="): var win := get_window(); win.mode = Window.MODE_WINDOWED; win.size = Vector2i(int(a.get_slice("=", 1).get_slice("x", 0)), int(a.get_slice("x", 1))); await frames(3)
	Ways.arrows = arg("arrows", "") != ""; Sites.told = Array(arg("sites", "").split(",", false)); bot = load("res://scripts/bot.gd").new(); bot.g = g; bot.rng.seed = 3; bot._sees.clear()
	for s in list:
		var what := s.get_slice("_", 1); var x := RegEx.create_from_string("[0-9]+").search(what); var k := what.rstrip("0123456789"); var n: int = int(x.get_string()) if x else 0
		if k in ["chosen", "rise", "after"]: await chosen(k, n); await snap(s); continue
		if k == "live": await live(n); continue
		if k == "start": g.hud.root.visible = true; g.want_zoom = maxf(g.opened, Daylight.PLAY); g.aim_camera(1.0); print("OPENED from ", g.want_zoom); if arg("tune", ""): g.hud.begin(); g.want_zoom = maxf(g.opened, Daylight.PLAY); await sleep(3.0); g.aim_camera(1.0); await snap(s)
		if k == "start": await starts(n); continue
		if k == "fall": await fall(n / 100.0); await snap(s); Engine.time_scale = 1.0; continue
		if k == "cost": var c: Node = load("res://scripts/cost.gd").new(); c.g = g; c.bot = bot; add_child(c); await c.cost(n); continue
		if k in ["step", "trace", "hand"]: var c: Node = load("res://scripts/stepcost.gd").new(); c.g = g; c.bot = bot; add_child(c); await c.call("measure_step" if k == "step" else k, n); continue
		deciding = k.begins_with("decree") or k == "ally"; calling = k == "ally"; await day({"seat": 2, "climb": 2, "level": 7}.get(k, n) if n else g.day + 1, k == "choice"); g.light.pass_day(0.0); g.set_night(0.0); g.light.turning = false; g.light.morning = false
		match k:
			"choice": await until(func(): return g.growth.choice != null); var c: Choose = g.growth.choice; await until(func(): return not c.busy and c.fresh == [null, null, null]); await sleep(0.8); await spared(c); await snap(s); continue
			"ways":          # how they come tonight, several pictures of one day: --sets=name/what/zoom/east/south/clock/kind/night;... what: signs or arrows; kind: that one is pointed at; night: 1 = in the dark
				g.regrow(); await sleep(1.0); g.show_routes(); if arg("bare", ""): g.hud.root.visible = false
				for l: String in arg("sets", "signs/signs/46;arrows/arrows/46").split(";"):
					var q := l.split("/"); var num := func(i: int, none: float) -> float: return float(q[i]) if q.size() > i and q[i] != "" else none
					Ways.arrows = q[1] == "arrows"; g.hud.show_roads(); g.set_night(num.call(7, 0.0)); g.fly_to(g.home_view() + Vector3(num.call(3, 0.0), 0, num.call(4, 0.0))); g.want_zoom = num.call(2, 46.0); g.hud.look_at(q[6] if q.size() > 6 else ""); await sleep(num.call(5, 1.5)); g.ways.finish(); await frames(2); await snap(s + "_" + q[0])
				continue
			"sought":          # on which of the next days do road, trail, river and wind lie close together? (nothing is drawn: godot --headless ... --shot=run7_sought4)
				while g.day < int(arg("till", "12")):
					g.day += 1; if g.run.grows(g.day): take()
					g.regrow(); var routes: Array = g.routes_on(g.day).filter(func(r): return r[1] < Swim.SWIM).map(func(r): return g.way.callv(r)); var kinds := [[], [], [], []]
					for p: Array in routes: for v in p: kinds[0 if g.board.on_road(v) else 1].append(Hex.centre(v))
					for q: Array in Swim.rivers(g, g.day): for i in int(q[1]): kinds[2].append(Hex.centre(q[0][i]))
					for p: Array in g.skies(g.day): for i in 60: kinds[3].append(Hex.centre(p[0]).lerp(Hex.centre(p[-1]), i / 59.0))
					var best := [INF, Vector2.ZERO]
					for a: Vector2 in kinds[1]: var far: float = kinds.map(func(l): return l.reduce(func(m, b): return minf(m, a.distance_to(b)), INF)).max(); best = [far, a] if far < best[0] else best
					var h: Vector3 = g.home_view(); print("DAY ", g.day + 1, " ", kinds.map(func(l): return l.size()), " all within ", snappedf(best[0], 0.1), " east ", snappedf(best[1].x - h.x, 0.1), " south ", snappedf(best[1].y - h.z, 0.1))
				continue
			"wide": g.want_zoom = g.farthest(); g.want = g.w.pos(g.w.path(g.w.land.spawn[0], g.w.land.gate)[g.way(0).size() / 2])
			"hero": g.workers = 0; g.want_zoom = g.w.land.stand.w; g.light.pass_day(1.0); g.hud.root.visible = false
			"first": var v: Vector3 = g.home_view(); g.want = Vector3(v.x, 0, v.z + 6.0); g.want_zoom = g.w.land.stand.w          # Three Roads: as the first day opens
			"home": g.fly_to(g.home_view() + Vector3(0, 0, float(arg("south", "0")))); g.want_zoom = float(arg("zoom", "38"))          # the first look at a valley, --zoom=46 --south=6
			"gate": g.next_gate()
			"meet":          # Three Roads: where the roads come together, --zoom=70, --bare=1 without the plates
				var l: Array = g.run.grow.old_roads(); if l: var at_: Vector2 = Hex.centre(l[-1][0]); g.fly_to(Vector3(at_.x, 0, at_.y + float(arg("south", "0")))); g.want_zoom = float(arg("zoom", "60")); g.hud.root.visible = arg("bare", "") == ""; g.marks.visible = arg("bare", "") == ""
			"stump":          # Three Roads: something built on an old road close to the castle, what is left of its stones? --zoom=24
				var on := {}; for i in g.w.land.spawn.size(): for v in g.way(i): on[v] = true
				for l: Array in g.still_roads(g.w):
					var free: Array = l.filter(func(v): return not on.has(v)); g.workers = 9; for q in Data.RES: g.res[q] = 900
					var ids: Array = ["archer"] + Data.WORKS.keys(); var found := false
					for j in range(4, 7):
						for id: String in ids: if free.size() > j and g.use(id, free[-j], 0): print("STUMP: ", id, " on ", free[-j], ", old roads now ", g.still_roads(g.w).map(func(p): return p.size())); g.fly_to(g.w.pos(free[-j])); g.want_zoom = float(arg("zoom", "24")); g.hud.root.visible = false; found = true; break
						if found: break
					if found: break
				g.hold(""); g.marks.visible = false; await sleep(2.0)
			"stack", "spread":          # the medals beside the marshal, late in a long run: in one stack, or spread out
				g.run.decrees = ["siege", "high"] + Data.DECREES.keys().filter(func(q): return not q in ["siege", "high"]).slice(0, int(arg("many", "5"))); g.uphold(); Hud.spread = k == "spread"; g.hud.seat_decrees(); g.fly_to(g.home_view()); g.want_zoom = 38.0
			"tipped":          # the help over a card with much in force: --card=mangonel
				g.run.decrees = ["siege", "high"]; g.skills = ["ranks", "drill", "banner", "dawnstar"]; g.uphold(); g.hud.seat_decrees(); g.hud.changed(); var id_: String = arg("card", "mangonel"); g.hud.bring(id_); g.res = {"gold": 900, "wood": 900, "stone": 900, "mana": 900}; await sleep(1.5); g.hud.unsay(); await g.hud.say(id_, g.hud.cards[id_].b); await sleep(0.5); print("help over ", id_, ": ", g.hud.tip.visible, " ", g.hud.tip.get_global_rect(), " ", g.hud.tip.modulate.a)
			"piece": var h: Vector2 = g.growth.wonders.heart(g.run.pieces[-1]); g.fly_to(Vector3(h.x, 0, h.y)); g.want_zoom = 24.0
			"trail": await gives_way(s); continue
			"tread": await load("res://scripts/gridshow.gd").measure(self, g); continue
			"hexes": await load("res://scripts/gridshow.gd").play(self, g, s); continue          # the hexagons under the hand and round it, --views=... (gridshow.gd)
			"site": await old_sites(s); continue
			"split":          # the valley grows until its road parts
				for i in 4:
					if range(g.w.land.spawn.size()).any(func(j): return g.run.parts(j)): break
					await day(g.day + 3, false); g.light.pass_day(0.0); g.set_night(0.0); g.light.turning = false; g.light.morning = false
				g.regrow(); await sleep(1.0); g.show_routes(); print("ROADS THAT PART, day ", g.day + 1, ": ", g.run.courses.map(func(c): return c.map(func(s): return s[2].size()))); for c in g.run.courses: for s_ in c: for q in s_[2]: var a: Vector2 = Hex.centre(q.from).lerp(Hex.centre(q.to), 0.5); g.fly_to(Vector3(a.x, 0, a.y)); g.want_zoom = 26.0
			"road", "lane":          # somebody of tonight is pointed at (--kind=champion) and his roads are lit where they part; lane: he himself on his way there by night
				var who_: String = arg("kind", "champion"); g.regrow(); await sleep(1.0); g.show_routes(); g.hud.foes_panel(); await sleep(0.3); print("TONIGHT, day ", g.day + 1, ": ", g.count(), ", mood ", g.run.plan(g.day + 1).mood, "; ", g.hud.faces.keys().map(func(q): return [q, g.tactic_of(q)]))
				var from_: Array = g.groups().filter(func(q): return q[1] == who_ and g.run.forks(who_, q[4])); var gate_: int = from_[0][4] if from_ else 0; var two: Array = g.run.forks(who_, gate_); if two.is_empty(): print("no fork"); continue
				var f_: Array = two[int(arg("fork", "0")) % two.size()]; var b_: Vector2 = Hex.middle(Array(f_[0] + f_[1], TYPE_VECTOR2I, "", null)); g.fly_to(Vector3(b_.x, 0, b_.y + float(arg("south", "0")))); g.want_zoom = float(arg("zoom", "44"))
				if k == "lane":
					g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.queue.clear(); g.queue.append([9999.0, "goblin", 0]); g.state = g.NIGHT; g.hud.big.visible = false; g.hud.big_sub.visible = false; var c_: Variant = g.sides(who_, gate_)[0]; g.spawn([0.0, who_, gate_, 1.0, "", "", c_]); var x_: Foe = g.foes[-1]; var way_: Array = f_[0 if c_ is int and c_ == 0 else 1 if c_ is int else c_[int(arg("fork", "0")) % two.size()]]
					x_.i = x_.path.find(way_[way_.size() / 3]); x_.cell = x_.path[x_.i]; x_.hp *= 20.0; x_.full = x_.hp; for q in 20 * int(arg("after", "4")): g.step(0.05)
					g.fly_to(x_.position); g.want_zoom = float(arg("zoom", "18"))
			"tower": var l: Array = g.towers.values().filter(func(t): return t.gifts); var t: Tower = l[0] if l else g.towers.values()[0]; g.fly_to(t.position); g.want_zoom = 18.0; g.pick(t.cell); print("GIFTS of it: ", t.gifts)
			"pick": await picking()
			"trader": g.res.gold = 900; g.hud.trader()
			"tree":          # --gold=900, --learnt=ranks,drill,vigil
				g.res = {"gold": int(arg("gold", "300")), "wood": 160, "stone": 150, "mana": 90}; g.skills = Array(arg("learnt", "").split(",", false)); g.uphold(); g.hud.changed(); SkillTree.open(g.hud)
			"dawn": await ended(n); g.hud.big.visible = true; g.hud.big_sub.visible = true
			"morrow", "calm": g.day -= 1; came(k == "morrow"); g.day += 1; g.hud.big.visible = false; g.hud.big_sub.visible = false; g.hud.day_begins(true); g.hud.big.visible = arg("cry", "") != ""; g.hud.big_sub.visible = g.hud.big.visible
			"idle", "busy": g.workers = int(arg("hands", "2")) if k == "idle" else 0; g.stand_idlers(); g.skills = Array(arg("learnt", "").split(",", false)); g.uphold(); g.res = {"gold": 200, "wood": 60, "stone": 60, "mana": 40}; g.hud.changed(); if arg("zoom", ""): g.fly_to(g.w.pos(g.w.land.gate)); g.want_zoom = float(arg("zoom", "20"))          # --hands=9 --zoom=12: the idle ones at the gate
			"asked", "poor": var t: Tower = g.towers.values()[0]; t.lvl = 1; g.fly_to(t.position); g.pick(t.cell); g.workers = 3; g.res = {"gold": 900 if k == "asked" else 300, "wood": 900, "stone": 900, "mana": 900}; for q in arg("goods", "stone").split(","): g.res[q] = 5
			"dig": g.workers = 3; g.pick(g.NOWHERE); g.stats.erase("dug"); g.hud.bare_t = 5.9
			"decree": g.hud.decree()
			"wager": g.hud.note_pin = true; var w_: Dictionary = Wager.now(g.run); if w_ and w_.on != (arg("taken", "") != ""): Wager.press(g)          # what the sign under the enemies opens into, --taken=1: she has said yes
			"wagered": g.run.luck.boon = {"day": g.day, "won": arg("lost", "") == "", "foe": "troll", "through": 2, "gain": {"towers": 0.8}}; g.run.luck.erase("wager"); g.hud.changed()          # the morning after
			"ally":
				await sleep(0.3); if not g.hud.modal(): g.hud.decree()
				if arg("pick", ""): var cards: Array = g.hud.window.get_meta("cards"); await sleep(0.7); cards[int(arg("pick", "0"))].pressed.emit()          # the three who offer an alliance; --pick=1: that card is chosen
			"place", "house", "lent", "bar", "allied", "level": allied(k, n)
			"climb": g.rank = clampi(n + 1, 2, 4); Castle.dress(g.castle, g.rank - 1); g.fly_to(g.castle.position); g.want_zoom = float(arg("zoom", "24")); await sleep(0.6); g.cheer(); await sleep(float(arg("at", "0.5"))); Engine.time_scale = 0.0; await snap(s); Engine.time_scale = 1.0; continue          # it is just being raised from rank n; the clock stands, or it is up before the picture is taken
			"seat": g.rank = clampi(n, 1, 4); Castle.dress(g.castle, g.rank); g.hud.changed(); g.fly_to(g.castle.position); g.want_zoom = float(arg("zoom", "26"))          # the castle at rank n
			"last":
				g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.queue.clear(); g.queue.append([9999.0, "goblin", 0]); g.state = g.NIGHT; var road: Array = g.way(0)
				g.fly_to(g.w.pos(road[road.size() - 9])); g.want_zoom = 30.0; g.hud.big.visible = false; g.hud.big_sub.visible = false
			"misty": g.light.fog = 1.0; g.light.set_night(0.0)          # as on the day before a foggy night
			"eve": g.workers = 0; g.light.pass_day(1.0)
			"moon": g.workers = 0; g.light.pass_day(1.0); g.set_night(0.62)
			"night": g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT; for q in 20 * 45: g.step(0.05)
			"better": g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT; for q in 20 * 25: g.step(0.05)
			"fight": g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT; for q in 20 * int(arg("after", "40")): g.step(0.05)
			"king":          # the land round a gate of the enemy by night, then the king of the night comes out of it: --at=0.25,0.8,3.0 (seconds after he does, a picture each) --zoom=30
				g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.queue.clear(); g.queue.append([9999.0, "goblin", 0]); g.state = g.NIGHT; g.hud.big.visible = false; g.hud.big_sub.visible = false; var nr: int = range(g.gates.size()).filter(func(i): return g.gates[i].get_meta("awake"))[-1]
				g.fly_to(g.gates[nr].position); g.want_zoom = float(arg("zoom", "30")); g.aim_camera(1.0); await sleep(1.0); g.aim_camera(1.0); await frames(2); await snap(s); g.spawn([0.0, arg("kind", "troll"), nr, 9.0, "The Troll King", "boss"]); var gone := 0.0
				for at_ in arg("at", "0.25,0.8,3.0").split(","):
					while gone < float(at_): await get_tree().process_frame; gone += get_process_delta_time()
					Engine.time_scale = 0.0; await snap(s + "_" + at_); Engine.time_scale = 1.0
				continue
			"heaven": await load("res://scripts/moonshow.gd").play(self, g, s); continue          # sun and moon in the sky and in the river, --views=... (moonshow.gd)
			"horizon": await load("res://scripts/moonshow.gd").horizon(self, g); continue
			"great": await load("res://scripts/greatshow.gd").play(self, g, s); continue          # the great foe of a long run, --boss=ash_wyrm --acts=... (greatshow.gd)
			"angel", "wyrm", "shield", "owl", "woods": sky(k)
			"foes": g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; load("res://scripts/foeshow.gd").stage(g, Array(arg("who", "").split(",", false)), arg("at", "0.55")); g.want_zoom = float(arg("zoom", "20"))          # the new enemies, --who=harpy,wyvern --zoom=30
			"pack":          # a whole night with the crowd boss from the horn on (--boss=rat_king), in true frames: he comes out, half are left, beaten; what a frame costs while they are there
				g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT; g.want_zoom = float(arg("zoom", "24")); var due := ["out", "half", "beaten", "after"]; var spent := []; var since := 0.0; var gold: int = g.res.gold
				while due and g.state == g.NIGHT and g.night_t < 400.0:
					var mine: Array = g.foes.filter(func(f): return f.court.get("key", "") == "rat_king"); if mine.is_empty() and due[0] == "out": g.step(0.05); continue
					var u := Time.get_ticks_usec(); var alive: int = g.foes.size(); g.step(1.0 / 60); spent.append([Time.get_ticks_usec() - u, alive - g.foes.size(), snappedf(g.night_t, 0.1)]); if mine: g.fly_to(mine[mine.size() / 2].position)
					await get_tree().process_frame; var ran: int = g.run.boss_fell; since += 1.0 / 60; g.hud.big.visible = false; g.hud.big_sub.visible = false
					if due[0] == "out" and g.run.boss_sent >= 90 or due[0] == "half" and ran >= 40 or due[0] == "beaten" and g.run.boss_paid or due[0] == "after" and since > 0.5: print("PACK %s at %.1f s: sent %d, fallen %d, through %d, castle %.1f, gold %d -> %d" % [due[0], g.night_t, g.run.boss_sent, ran, g.run.boss_past.size(), g.hp, gold, g.res.gold]); since = 0.0; g.hud.big.visible = due[0] != "out"; await snap(s + "_" + due.pop_front())
				spent.sort(); print("PACK a step: middle %.2f ms, one in a hundred over %.2f ms; ended at %.1f s, still due %s; the worst [us, fallen, when]: %s" % [spent[spent.size() / 2][0] / 1000.0, spent[spent.size() * 99 / 100][0] / 1000.0, g.night_t, due, spent.slice(-8)]); continue
			"court":          # the kings, several pictures of one morning: --reel=troll_king,troll,champion/day|iron_king/hard:frost (foeshow.gd, court)
				g.start_night(); g.light_tw.kill(); g.light.tilt = 0.0; var F_: GDScript = load("res://scripts/foeshow.gd"); var nr := 0
				for spec: String in arg("reel", "troll_king").split("|"):
					g.set_night(0.0 if "/day" in spec else 1.0); F_.court(g, spec); g.hud.big.visible = false; g.hud.big_sub.visible = false; await sleep(0.8)
					if "/row:" in spec:          # /row:fall:0.1,0.3,0.6 or /row:walk:0.0,0.3: pictures so many seconds later, he falls or walks on
						var row := spec.get_slice("/row:", 1).get_slice("/", 0); var gone := 0.0; Engine.time_scale = 1.0; if row.begins_with("fall"): for f_: Foe in g.foes.slice(0, 1) if not "/rats" in spec else g.foes.filter(func(x): return x.court.nr % 10 < int(row.get_slice(":", 2))): f_.hurt(1e12, g)
						for at_ in row.get_slice(":", 1).split(","):
							while gone < float(at_): await get_tree().process_frame; gone += get_process_delta_time()
							Engine.time_scale = 0.0; await snap("%s_%d_%s" % [s, nr, at_]); Engine.time_scale = 1.0
						nr += 1; continue
					if "/cost" in spec:          # what a crowd costs: the script of a step, moving the picture of all of them, and the graphics card with and without them
						var w_: Node3D = g.get_meta("rats").swarm; var vp := get_viewport().get_viewport_rid(); RenderingServer.viewport_set_measure_render_time(vp, true); var u := Time.get_ticks_usec(); for q in 200: w_._process(0.0)
						var a := (Time.get_ticks_usec() - u) / 200.0; u = Time.get_ticks_usec(); for q in 60: for f_: Foe in g.foes: f_.step(1.0 / 240, g)
						var b := (Time.get_ticks_usec() - u) / 60.0; u = Time.get_ticks_usec(); for q in 60: Kings.step(g, 1.0 / 240)
						var c := (Time.get_ticks_usec() - u) / 60.0; var gpu := []; Engine.time_scale = 0.0
						for on_ in [true, false, true, false]:
							w_.visible = on_; var sum := 0.0; for q in 90: await get_tree().process_frame; if q >= 30: sum += RenderingServer.viewport_get_measured_render_time_gpu(vp) / 60.0
							gpu.append([snappedf(sum, 0.001), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)])
						w_.visible = true; Engine.time_scale = 1.0; print("COST %d rats: picture %.0f us, their steps %.0f us, Kings.step %.0f us; card [ms, draws, triangles] with/without %s" % [g.foes.size(), a, b, c, gpu])
					if "/help" in spec: g.hud.foes_panel(); await sleep(0.4); g.hud.say("boss", g.hud.faces.boss.l.get_parent() if g.hud.faces.has("boss") else null); await sleep(0.3)
					await snap("%s_%d" % [s, nr]); nr += 1
				continue
			"newts", "raft", "deep", "ford", "ashore", "sinks", "plunge", "newtfall", "stands":          # those who come by water: --zoom=16
				g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; load("res://scripts/foeshow.gd").at_sea(g, [{"newts": "newtling", "newtfall": "newtling", "deep": "river_troll", "ford": "river_troll", "stands": "river_troll"}.get(k, "orc_raft")], {"ashore": "land", "sinks": "sink", "newtfall": "plunge"}.get(k, k), float(arg("at", "0.85" if k == "ashore" else "0.5"))); g.want_zoom = float(arg("zoom", "20"))
				if k in ["sinks", "plunge", "newtfall", "stands"]:          # --after=0.4,0.9,1.4: so many seconds after the blow, a picture each
					var secs := 0.0; for x_ in arg("after", "0.9").split(","):
						while secs < float(x_): await get_tree().process_frame; secs += get_process_delta_time()
						Engine.time_scale = 0.0; await snap(s if not "," in arg("after", "") else s + "_" + x_); Engine.time_scale = 1.0; print("  after ", snappedf(secs, 0.01))
					continue
			"arrival": var cu := Growth.Curtain.new(); get_tree().root.add_child(cu); cu.fall("A growing valley", "12 nights", func(): pass); await sleep(1.5); await snap(s); cu.free(); continue          # the painting behind which a run begins
			"birds": g.want_zoom = float(arg("zoom", "38"))
			"glow", "hurt": g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.queue.clear(); g.queue.append([9999.0, "goblin", 0]); g.state = g.NIGHT; g.fly_to(g.home_view()); g.want_zoom = float(arg("zoom", "38")); g.life.look_round(); if k == "hurt": g.hp = 40.0; g.life.struck()
			"sore": g.hp = 40.0; g.life.fresh()
			"brown", "grey", "snow", "earth": over(k); g.want_zoom = float(arg("zoom", "22")); g.marks.visible = false; g.hud.root.visible = arg("bare", "") == ""; if arg("hour", "") == "night": g.workers = 0; g.light.pass_day(1.0); g.set_night(1.0); g.light.tilt = 0.0
			"end", "won":
				if arg("best", ""): stand_all(Array(arg("best", "").split(","))); for t: Tower in g.towers.values(): t.dealt = 98765.0 if t.id in arg("best", "") else 0.0          # --best=a,b,c: these three have done most
				if k == "end": came(true)          # its card names who it was
				g.finish(k == "won"); g.set_night(0.0 if k == "won" else 1.0); await sleep(1.0)
		if k in ["seat", "level", "allied", "climb"] and arg("hour", "") == "night": var at_: Vector3 = g.want; var z_: float = g.want_zoom; g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.queue.clear(); g.queue.append([9999.0, "goblin", 0]); g.state = g.NIGHT; g.want = at_; g.want_zoom = z_; g.hud.big.visible = false; g.hud.big_sub.visible = false          # --hour=night: castle or house with their windows lit, before anybody comes
		if k in ["birds", "glow", "hurt", "sore"]: g.light.clock = float(arg("clock", "0")); g.light.drift(0.0)
		if k == "fight" and arg("woes", "") and g.towers: var by: Tower = g.towers.values()[0]; for i in g.foes.size(): var q: Foe = g.foes[i]; q.woes = [{"burn": {1: [0.0, 99, by]}}, {"mark": [1.2, 99.0]}, {}][i % 3]; q.seen = true; if i % 6 == 0: Blows.pools[q.cell] = {1: [0.0, 99, by]}          # --woes=1: every third burns, every third is marked
		if k == "better": g.hud.visible = true; g.res.gold = 400; g.res.wood = 200; g.res.stone = 200; var t: Tower = g.towers.values().filter(func(x): return x.lvl < 3)[0]; g.fly_to(t.position); g.want_zoom = 22.0; g.pick(t.cell); g.hud.changed(); await sleep(1.0)          # a tower picked in the night: the one thing one can do then
		if arg("row", ""): await sleep(0.8); var tl_ = g.hud.tally; if tl_.order: tl_.point(tl_.order[int(arg("row", ""))]); g.fly_to(g.towers[g.glance].position if g.towers.has(g.glance) else g.home_view()); g.want_zoom = 26.0; await sleep(1.0); rowed = true          # --row=0: that row of the board of damage is pointed at
		if not rowed and k == "fight" and g.foes: var f: Foe = g.foes[g.foes.size() / 2]; g.fly_to(f.position); g.want_zoom = 22.0
		if k == "fight" and arg("busy", "") and g.foes:          # --busy=1: there where most towers strike, as far away as one plays
			var most := -1; var spot_ := Vector3.ZERO; for f: Foe in g.foes: var near_: int = g.towers.values().filter(func(t): return t.cells.has(f.cell) and not f.hidden and not f.behind).size() * 4 + g.foes.filter(func(o): return o.at.distance_to(f.at) < 5.0).size(); if near_ > most: most = near_; spot_ = f.position
			var there := arg("spot%d" % n, arg("spot", "")); var most_ := 0          # --spot9=castle | towers (where most of them stand) | 12.5_-8 (always this place), in night 9
			if there == "castle": spot_ = g.castle.position + Vector3(0, 0, -5)
			elif there == "towers":
				for t: Tower in g.towers.values(): var many_: int = g.towers.values().filter(func(o): return absf(o.position.x - t.position.x) < 19.0 and absf(o.position.z - t.position.z) < 13.0).size(); if many_ > most_: most_ = many_; spot_ = t.position
			elif there == "crowd": spot_ = crowd()
			elif there == "captain": spot_ = await captain()
			elif there: spot_ = Vector3(float(there.get_slice("_", 0)), 0, float(there.get_slice("_", 1)))
			g.fly_to(spot_); print("SPOT %s %.1f_%.1f %d towers in all, %d together" % [s, spot_.x, spot_.z, g.towers.size(), most_])
			g.want_zoom = float(arg("zoom", "34"))
		g.aim_camera(1.0); await frames(6); await sleep(1.6); g.aim_camera(1.0); await frames(2)
		if k == "road" and g.hud.faces.has(arg("kind", "champion")): g.hud.look_at(arg("kind", "champion")); g.hud.say(arg("kind", "champion"), g.hud.faces[arg("kind", "champion")].arrows.get_parent()); await frames(12)
		if k in ["asked", "poor"]: g.upgrade(g.towers[g.picked]); await frames(2)
		if k == "pick" and arg("peek", ""): g.hud.pick_b[arg("peek", "")].mouse_entered.emit(); g.hud.pick_b[arg("peek", "")].add_theme_stylebox_override("normal", Choices.plate("hover")); await frames(2)
		if arg("lack", "") != "": g.towers.values().map(func(t): t.knows.clear()); g.hud.tell()          # --lack=1: no tower has any answer
		for tip_ in arg("tip", "").split(",", false):
			var f_: Dictionary = g.hud.faces; g.hud.say(tip_, f_[tip_].arrows.get_parent() if f_.has(tip_) else {"castle": g.hud.hp_medal, "banner": g.hud.banner, "horn": g.hud.horn, "trader": g.hud.trade_b, "hire": g.hud.hire_b, "worker": g.hud.worker_num.get_parent(), "gold": g.hud.nums.gold.get_parent(), "stone": g.hud.nums.stone.get_parent()}.get(tip_)); await frames(4); await snap(s + "_" + tip_); g.hud.unsay()
		if k == "last": g.spawn([0.0, arg("kind", "orc"), 0, 1.0, "", ""]); var f: Foe = g.foes[-1]; f.i = f.path.size() - 9; f.cell = f.path[f.i]; f.place(g); await frames(1); g.queue.clear(); f.hurt(99999.0, g); await frames(int(arg("after", "5")))
		if k in ["angel", "wyrm", "shield", "owl", "woods"]: await sky_now(k)
		if k == "decreed": g.hud.decree(); g.hud.decreed(g.run.asked.filter(func(q): return g.towers.values().any(func(t): return Tower.touches(Data.DECREES[q], t.id, g.w.h[t.cell])))[0]); await sleep(0.3)          # the rings round the towers it helps are gone after a second
		if k in ["fight", "day"] and arg("tune", ""): await tune(float(arg("tune", ""))); continue
		await snap(s); for j in int(arg("more", "0")): await sleep(0.5); await snap("%s_m%d" % [s, j])          # --more=10: so many more moments of the same place, half a second apart (a fault that shows itself only now and then)
		g.hud.root.visible = true
	bot.free(); get_tree().quit()
## Every neutral site from near by, first with nobody beside it, then held by an archer: site8 --sites=garden,armory,falcons,watch,anvil,star --zoom=15 --hour=night
func old_sites(s: String) -> void:
	if arg("hour", "") == "night": g.workers = 0; g.light.pass_day(1.0); g.set_night(1.0); g.light.tilt = 0.0
	for p: Grow.Piece in Sites.all(g):
		for t: Tower in g.towers.values(): if t.foot.any(func(u): return Sites.rim(p.site).has(u)): g.remove(t.cell)
		g.fly_to(g.w.pos(p.site.cells[0])); g.want_zoom = float(arg("zoom", "15")); g.marks.visible = arg("bare", "1") == "0"
		var by: Array = Sites.rim(p.site).keys().filter(func(v): return g.w.h.has(v) and g.w.why_here("archer", v) == "")
		if arg("bare", "1") == "0":          # --bare=0: with the signs of the game, the mouse on the site, then an archer in the hand beside it
			g.workers = 3; g.want.z += 2.0; g.aim_camera(1.0); await frames(4); g.set_process(false)
			for q in ["", "archer"]:
				g.hold(q); g.hover = p.site.cells[0] if q == "" else by[0]; g.refresh_marks()
				for i in 8: g.hud.tick(0.1)
				await sleep(0.4); await snap("%s_%s_%s" % [s, p.site.kind, "mouse" if q == "" else "hand"])
			g.hold(""); g.set_process(true); continue
		if arg("bare", "1") == "2":          # --bare=2: held, with the towers of the last rank in the bar and the words that tell of it
			g.rank = int(arg("rank", "4")); g.workers = 3; for q in Data.RES: g.res[q] = 900
			await sleep(1.5); g.hud.big.visible = true; g.hud.big_sub.visible = true; g.put_tower("archer", by[0], true, 0); g.hud.tier = g.rank; g.hud.deal(); g.hud.changed(); g.aim_camera(1.0); await sleep(0.9); await snap("%s_%s_won" % [s, p.site.kind]); g.remove(by[0]); await sleep(0.7); await snap("%s_%s_lost" % [s, p.site.kind]); await sleep(3.0); continue
		for held in [false, true]:
			if held and by: g.put_tower("archer", by[0], true, 0)
			g.hud.visible = arg("bare", "1") == "0"; g.aim_camera(1.0); await frames(6); await sleep(1.2); g.aim_camera(1.0); await frames(2); print("SITE ", p.site.kind, " held: ", Sites.held, "  says: ", Sites.title(g, p.site.cells[0]), " | ", Sites.about(g, p.site.cells[0])); await snap("%s_%s_%s" % [s, p.site.kind, "held" if held else "free"])
	g.hud.visible = true
## Over the middle of the largest place whose tops are of one kind and height.
func over(k: String) -> void:
	var kind: int = {"brown": 3, "grey": 1, "snow": 2, "earth": 0}[k]; var best := -1.0; var at := Vector2i.ZERO; var here := {}; for v: Vector2i in g.w.h: if High.sort(g.board, v) == kind and (k != "earth" or World.look(g.w.h[v]) == 3): here[v] = true
	for v: Vector2i in here:
		var n := 0.0; for x in range(-4, 5): for y in range(-4, 5): var u := v + Vector2i(x, y); if absi(x + y) < 5 and here.has(u): n += 1.0 if g.w.h[u] == g.w.h[v] else 0.4
		if n > best: best = n; at = v
	g.fly_to(g.w.pos(at)); g.want.z += float(arg("south", "0")) + g.w.h[at] * Hex.LEVEL * 0.0; print("OVER ", k, " ", at, " level ", g.w.h[at], ", so many of ", here.size(), ": ", best)
## A night with a crowd on the last stretch of the road, for the pictures of the great skills.
func sky(k: String) -> void:
	var want: String = {"angel": "angel", "wyrm": "wyrm", "shield": "sanctuary", "owl": "owl", "woods": "wakes"}[k]; if not want in g.skills: g.skills.append(want)
	g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.queue.clear(); g.queue.append([9999.0, "goblin", 0]); g.state = g.NIGHT; g.deeds.flown = true; g.hud.big.visible = false; g.hud.big_sub.visible = false
	var road: Array = g.way(0); var left := 12 if k == "wyrm" else 2; for i in 16 if k == "wyrm" else 7: g.spawn([0.0, "orc" if i % 3 else "goblin" if k == "wyrm" else "troll", 0, 1.0, "", ""]); var f: Foe = g.foes[-1]; f.i = road.size() - 1 - left - i * 11 / 16; f.cell = f.path[f.i]; f.hp *= 9.0; f.full = f.hp; f.place(g); f.model.scale = Vector3.ONE
	g.queue = g.queue.filter(func(q): return q[0] > 999.0); g.towers.values().map(func(t): t.cool = 999.0); g.fly_to(g.w.pos(road[road.size() - 17]) if k == "wyrm" else g.castle.position); g.want_zoom = float(arg("close", "34" if k == "wyrm" else "26"))
func sky_now(k: String) -> void:
	if k == "owl": var gr: Grove = g.deeds.grove; Grove.stage(g, g.deeds); await sleep(2.6); gr.owl_in = 0.0; gr.hunt(g, 0.0); await sleep(float(arg("at", "0.2"))); g.want = gr.bird.global_position; g.look = g.want; g.want_zoom = float(arg("close", "12")); g.zoom = g.want_zoom; g.aim_camera(1.0); return          # the Brown Owl dives (--at=2: she circles again)
	if k == "woods":          # The Wood Wakes: somebody stands beside the first of them, and it lashes at him
		var gr: Grove = g.deeds.grove; gr.clear(g); Grove.stage(g, g.deeds); await sleep(1.6); if gr.trees.is_empty(): print("no wood beside a road here"); return
		var x: Array = gr.trees[0]; var f: Foe = g.foes[0]; for i in f.path.size(): if Hex.dist(f.path[i], x[0]) <= 2: f.i = i; f.cell = f.path[i]; f.place(g); break
		g.fly_to(g.w.pos(x[0])); gr.lash(g, x); await sleep(float(arg("at", "0.4"))); return
	if k == "angel": await sleep(1.4); g.deeds.angel_in = 0.0; g.deeds.watch_over(g, 0.0); await sleep(float(arg("at", "0.16"))); return
	if k == "shield": var f: Foe = g.foes[0]; g.foe_hits(f); await sleep(float(arg("at", "0.2"))); return
	g.deeds.call_wyrm(g, g.deeds.thickest(g)); var n: Node3D = g.get_children().filter(func(q): return q is Heavens.Wyrm)[0]; await until(func(): return n.t >= float(arg("at", "2.8")))
## A night that let some of them through, without its fight: a king if it had one, riders, orcs, goblins.
func came(some: bool) -> void:
	g.stats.erase("met"); var met := []; for i in g.day: for q in g.count(i): if not q in met: met.append(q)
	if met: g.stats.met = met
	g.forget_night(true); g.hp = Data.CASTLE_HP; g.slain = 127; g.through = 0; for t: Tower in g.towers.values(): if not g.Tally.helps(t.id): t.dealt += 240.0 * t.lvl * t.lvl * (1.0 + absi(t.cell.x * 7 + t.cell.y) % 9)
	if some: for q in ([["troll", "boss", 1]] if g.count().has("boss") else []) + [["wolf_rider", "", 6], ["orc", "", 4], ["goblin", "", 2]]:
		for i in q[2]: var f := Foe.new(); g.add_child(f); f.setup(q[0], g.way(0), 1.0); f.from = g.gates.size() - 1; f.tag = q[1]; f.d = f.d.duplicate(); f.d.hit = float(g.run.hit(q[0], q[1])); g.count_leak(f); g.hp -= f.d.hit; g.through += 1; f.queue_free()
	g.count_night(); Deed.dawns(g); g.tally = g.Tally.count(g); g.held_with = g.hp
func ended(n: int) -> void:
	g.start_night(); g.catch_up(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.queue.clear(); came(arg("calm", "") == ""); g.state = g.DAWN; g.day += 1; g.hud.dawn(); print("NIGHT ", n, ": ", g.night_says())
## What a player would feel, in real time: the evening of day n, its night (six times as fast), the morning, the choice, the rising land. The longest frames of each part in ms.      tools/shot.sh run4_live2
func live(n: int) -> void:
	await day(n, false); g.skills.append_array(Array(arg("learnt", "").split(",", false))); g.uphold()
	await frames(3); RenderingServer.render_loop_enabled = true; Engine.max_fps = 0; DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED); await sleep(2.0); var took := {}; var last := [Time.get_ticks_usec()]; var part := ["day"]; var picked := [false]
	var built := [[]]; var since := ["", 0]; var why := []; var made := {}; var pipes := func() -> Array: return range(6, 11).map(func(k): return RenderingServer.get_rendering_info(k))
	var beat := func() -> void:
		var t := Time.get_ticks_usec(); var ms: float = (t - last[0]) / 1000.0; took.get_or_add(part[0], []).append(ms); last[0] = t; if since[0] != part[0]: since[0] = part[0]; since[1] = t
		var now: Array = pipes.call(); if ms > 20.0: why.append("   %s +%.2f s: %.0f ms, script %.1f, draw %.1f, card %.1f, pipelines %s, jobs left %d, foes %d" % [part[0], (t - since[1]) / 1e6, ms, Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0, RenderingServer.viewport_get_measured_render_time_cpu(get_viewport().get_viewport_rid()) + RenderingServer.get_frame_setup_time_cpu(), RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid()), range(5).map(func(k): return now[k] - (built[0][k] if built[0] else now[k])), g.soon.size(), g.foes.size()])
		if built[0]: var h: Array = made.get_or_add(part[0], [0, 0, 0, 0, 0]); for k in 5: h[k] += now[k] - built[0][k]
		built[0] = now; last[0] = Time.get_ticks_usec()
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true)
	get_tree().process_frame.connect(beat); await sleep(2.0); part[0] = "dusk"; g.start_night(); await until(func(): return g.state == g.NIGHT); part[0] = "night"; Engine.time_scale = 6.0; await until(func(): return g.state != g.NIGHT, 60.0); part[0] = "dawn"; Engine.time_scale = 1.0
	await until(func(): return g.growth.choice != null or g.state == g.BUILD); part[0] = "choice opens"; var c: Choose = g.growth.choice
	if c: await until(func(): return not c.busy); part[0] = "choosing"; await sleep(1.0); c.choose(1); await sleep(0.8); c.turn(1); await sleep(1.2); c.add_it(); part[0] = "land is worked out"; await until(func(): return g.scenery.stage_ >= 3); part[0] = "land rises"; await until(func(): return not g.scenery.busy); part[0] = "back home"; await until(func(): return g.growth.choice == null)
	part[0] = "day after"; await sleep(2.0); get_tree().process_frame.disconnect(beat)
	for k in took: var l: Array = took[k]; var sum: float = l.reduce(func(a, b): return a + b, 0.0); var bad_ := l.filter(func(x): return x > 20.0); l.sort(); l.reverse(); print("LIVE %-20s %5d frames, %.1f ms each, over 20 ms: %d, pipelines (canvas, mesh, surface, draw, special) %s, longest %s" % [k, l.size(), sum / l.size(), bad_.size(), made.get(k, []), l.slice(0, 6).map(func(x): return snappedf(x, 0.1))])
	for x in why: print(x)
	RenderingServer.render_loop_enabled = false
## The run is lost, and time stands still so long after it. The first of these pictures begins it.
func fall(at: float) -> void:
	if g.state != g.OVER: await day(6, false); g.start_night(); g.light_tw.kill(); g.set_night(1.0); g.light.tilt = 0.0; g.state = g.NIGHT; g.queue.clear(); g.queue.append([9999.0, "goblin", 0]); await sleep(2.6); g.hud.still = false; gone = 0.0; g.finish(false)
	while gone < at: await get_tree().process_frame; gone += get_process_delta_time(); g.light.drift(get_process_delta_time())
	Engine.time_scale = 0.0001
var gone := 0.0
func until(f: Callable, secs := 25.0) -> void:
	var t := Time.get_ticks_msec(); while not f.call() and Time.get_ticks_msec() - t < secs * 1000: await get_tree().process_frame
## --spare=1: with the button for three others, 2: it was pressed.
func spared(c: Choose) -> void:
	if arg("spare", "") == "": return
	await until(func(): return Reroll.can_land(g.run), 40.0); await sleep(0.3); if arg("spare", "") == "1": return
	c.ask_others(); await until(func(): return c.fresh == [null, null, null]); await sleep(2.0)
## A card is chosen, its land rises.
func chosen(k: String, n: int) -> void:
	var c: Choose = g.growth.choice; var up: Grown = g.scenery
	if c and c.pick < 0: c.choose(int(arg("card", "1"))); await sleep(1.6); await until(func(): return c.fresh == [null, null, null])
	if k == "chosen": return
	if c and c.fly < 0: c.add_it()
	if k == "after": await until(func(): return g.growth.choice == null); await sleep(float(arg("wait", "0.8"))); return
	await until(func(): return up.stage_ == 3 and up.clock >= n / 100.0); print("RISE at %.2f" % up.clock)
## --spot=crowd: where most enemies and at least five towers are in one picture; the night goes on until thirty of them are.
func crowd() -> Vector3:
	var best := -1.0; var at := Vector3.ZERO; var said := ""
	for round_ in 40:
		for f: Foe in g.foes:
			if f.hidden or f.dead: continue
			for off in [Vector3.ZERO, Vector3(0, 0, 5), Vector3(0, 0, -5), Vector3(8, 0, 0), Vector3(-8, 0, 0)]:
				var c: Vector3 = f.position + off; var in_ := func(p: Vector3) -> bool: return absf(p.x - c.x) < 15.0 and p.z - c.z > -10.0 and p.z - c.z < 7.0
				var many: int = g.foes.filter(func(o): return not o.hidden and not o.dead and in_.call(o.position)).size(); var towers: int = g.towers.values().filter(func(t): return in_.call(t.position)).size()
				var good := minf(many, 45) / 30.0 + minf(towers, 8) / 5.0 + 3.0 * float(many >= 30 and towers >= 5); if good > best: best = good; at = c; said = "%d enemies, %d towers, second %d" % [many, towers, round_]
		if best > 4.9: break
		for q in 20: g.step(0.05)
	print("CROWD ", said); return at
## --spot=captain: the night goes on until its captain has gone --walked=8 hexagons, and says how tall he is.
func captain() -> Vector3:
	for q in 9000:
		var l: Array = Horde.chiefs.filter(func(f): return is_instance_valid(f) and not f.dead and (f.leads or arg("spot", "") == "boss"))
		if l and l[0].i >= int(arg("walked", "8")): print("CAPTAIN %s, %.2f high, %.2f to the top of his banner, health %d of %d, second %.1f" % [l[0].kind, l[0].size * l[0].drawn, l[0].body.mesh.get_aabb().end.y * l[0].model.scale.y if l[0].body and l[0].body.mesh else 0.0, l[0].hp, l[0].full, q * 0.05]); return l[0].position
		g.step(0.05)
		if q % 40 == 0: await get_tree().process_frame
	print("CAPTAIN never came"); return crowd()
## --tune=400: stays so many seconds and takes orders from <out>/live.txt, for tuning light: a line each "name place zoom": place = castle | crowd | here | x_z | old0, old1, ... (a ruin or a stone circle) | fall0, fall1, ...; "nohud" behind it: without the panels. Changed shaders are read anew before (from <out>/haze.gdshader and so on where these lie: the pack in Linux cannot change). Ends with "quit".
func tune(secs: float) -> void:
	var till := Time.get_ticks_msec() + int(secs * 1000.0); var file := out + "/live.txt"; print("LIVE")
	while Time.get_ticks_msec() < till:
		await sleep(0.2); if not FileAccess.file_exists(file): continue
		await sleep(0.1); var said := FileAccess.get_file_as_string(file).strip_edges(); DirAccess.remove_absolute(file); if said == "quit": break
		for n in ["haze", "tile", "plant", "built", "foe", "foe_whole", "feet", "water", "torchfire", "far"]: var sh: Shader = load("res://shaders/%s.gdshader" % n); var own := "%s/%s.gdshader" % [out, n]; var code := FileAccess.get_file_as_string(own if FileAccess.file_exists(own) else "res://shaders/%s.gdshader" % n); if code != sh.code: sh.code = code
		for l in said.split("\n"):
			var w := l.strip_edges().split(" "); if w.size() < 3: continue
			if w[1] != "here":
				g.set_process(true); var to: Vector3 = crowd() if w[1] == "crowd" else g.castle.position + Vector3(0, 0, -5) if w[1] == "castle" else old_place(w[1]) if w[1].begins_with("old") or w[1].begins_with("fall") else Vector3(float(w[1].get_slice("_", 0)), 0, float(w[1].get_slice("_", 1))); print("PLACE %.1f_%.1f" % [to.x, to.z])
				Engine.time_scale = 0.0001; g.fly_to(to); g.want_zoom = float(w[2]); g.aim_camera(1.0); await frames(40); g.aim_camera(1.0); await frames(2); g.set_process(false)          # the fight stands still while the eye moves: the same moment from every place
				print("SEEN from %s: %d enemies, %d towers" % [w[2], g.foes.filter(func(f): return not f.hidden and not f.dead and seen(f.position)).size(), g.towers.values().filter(func(t): return seen(t.position)).size()])
			g.hud.scouts.wait_ = 0.0; g.set_process(true); Engine.time_scale = 0.0001; await frames(12); g.set_process(false); Engine.time_scale = 1.0
			g.hud.hint_bg.visible = false; g.hud.visible = not "nohud" in w; await frames(4); await snap(w[0]); g.hud.visible = true
		FileAccess.open(out + "/live_done.txt", FileAccess.WRITE).store_string("done")
## start<n>: without a picture, what of the castle, the enemy's gates and the road lies in the picture as the first day opens, on two screens and from several distances.
func starts(_n: int) -> void:
	g.light.turning = false; g.light.tilt = 0.0; g.hud.big.visible = false; var home: Vector3 = g.want; var own: float = g.want_zoom
	for size: Vector2i in [Vector2i(1600, 900), Vector2i(1280, 800)]:
		get_window().size = size; await frames(3)
		for z: float in [own, Daylight.PLAY, 28.0, 32.0]:
			g.want = home; g.want_zoom = z; g.light.tilt = 0.0; g.aim_camera(1.0); g.aim_camera(1.0); var vp := get_viewport().get_visible_rect().size; var at := func(p: Vector3) -> String: var q: Vector2 = g.cam.unproject_position(p); return "%.2f %.2f%s" % [q.x / vp.x, q.y / vp.y, "" if q.x > 0 and q.y > 58.0 and q.x < vp.x and q.y < vp.y else " OUT"]
			var way_: Array = g.way(0); print("START run %d %dx%d from %.1f: castle %s, its top %s, gates %s, the road %d of %d" % [g.run.grow.seed_, size.x, size.y, z, at.call(g.castle.position), at.call(g.castle.position + Vector3(0, 4.5, 0)), g.gates.map(func(o): return at.call(o.position + Vector3(0, 1.5, 0))), way_.filter(func(v): return seen(g.w.pos(v))).size(), way_.size()])
func old_place(w: String) -> Vector3:
	var all_ := []
	for k in g.scenery.torrents: if k.x > 2000: all_.append_array(g.scenery.torrents[k][0])
	if w.begins_with("fall"): var f_: Dictionary = all_[int(w.trim_prefix("fall")) % all_.size()] if all_ else {"foot": g.w.land.castle}; print("FALL ", f_, " of ", all_.size()); return Vector3(Hex.centre(f_.foot).x, 0, Hex.centre(f_.foot).y - 2.0)
	var l: Array = g.board.old.keys().filter(func(v): return g.board.old[v].any(func(q): return q[0].begins_with("tomb") or q[0].begins_with("relic") or q[0].begins_with("fort_keep"))); l.sort_custom(func(a, b): return Hex.dist(a, g.w.land.castle) < Hex.dist(b, g.w.land.castle)); if l.is_empty(): return g.castle.position
	var v: Vector2i = l[int(w.trim_prefix("old")) % l.size()]; print("OLD ", v, " level ", g.board.level(v), " ", g.board.old[v], " of ", l.size()); return Vector3(Hex.centre(v).x, 0, Hex.centre(v).y - g.board.level(v) * Hex.LEVEL * 0.78)
func seen(p: Vector3) -> bool: return not g.cam.is_position_behind(p) and Rect2(Vector2.ZERO, get_viewport().get_visible_rect().size).has_point(g.cam.unproject_position(p))
func arg(k: String, none: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--" + k + "="): return a.get_slice("=", 1)
	return none
## The morning of a day (1 is the first), everything before it played by the good bot without a fight.
func day(n: int, choosing: bool) -> void:
	if g.hud.modal(): g.hud.close()
	if g.growth.choice: await chosen("after", 0)
	if g.state != g.LAND: g.state = g.BUILD
	g.foes.map(func(f): f.queue_free()); g.foes.clear(); g.queue.clear(); g.pick(g.NOWHERE)
	if g.state == g.LAND: take()
	for k in Data.RES: g.res[k] += 150 * mini(n, 12)
	while g.day < n - 1:
		if arg("played", "") != "": g.run.past.resize(g.day); g.run.past.append(g.run.plan(g.day + 1).mood)          # --played=1: the nights remember each other, as in a real run
		g.quiet = true; bot.build("good"); g.day += 1; g.run.deal(); g.collect(); g.quiet = false
		if g.run.grows(g.day):
			if choosing and g.day == n - 1: break
			take()
	if choosing:
		while not g.run.grows(g.day): g.day += 1
		g.state = g.LAND; g.choose_land(); return
	g.run.deal(); if deciding: g.run.asked = []
	if calling: g.run.calls = []
	g.quiet = true; bot.build("good"); if arg("build", ""): stand_all(Array(arg("build", "").split(",")))
	g.quiet = false; g.begin_day(); g.hud.big.visible = false; g.hud.big_sub.visible = false; g.fly_to(g.home_view())
	for t: Tower in g.towers.values(): if t.d.has("seat") and not Alliance.figure(t): Alliance.stand(g, t)          # the bot put it there in silence
var calling := false           ## nor does he pick an ally
## --build=grave_lantern,burial_cart:aba,...: these towers too, each at its best place left, with these picks (else ab)
func stand_all(l: Array) -> void:
	var was: Array = [g.rank, g.workers, g.res.duplicate()]
	for s: String in l:
		g.rank = 4; g.workers = 60; for r in Data.RES + ["silver"]: g.res[r] = 9000
		var id := s.get_slice(":", 0); bot._sees.clear(); bot.look("plain", [id]); var x: Array = bot._best[id].filter(func(p): return p.dig == bot.NONE and g.why_not(id, p.cell, p.turn) == ""); if x.is_empty() or not g.use(id, x[0].cell, x[0].turn): print("no place for ", id); continue
		var t: Tower = g.towers[Tower.key_of(id, x[0].cell)]; t.day = -1; t.picks = Array((s.get_slice(":", 1) if ":" in s else "ab").split("")); t.lvl = 1 + t.picks.size(); t.aim_cells(g.w); if t.deed: t.deed.pick = t.deed.options().size() - 1
	g.finish_orders(); g.rank = was[0]; g.workers = was[1]; g.res = was[2]; for t: Tower in g.towers.values(): t.show_level()
## A trail gives way (World.trail): where a tower on it changes the way of somebody of tonight the most, not too far round.
func gives_way(s: String) -> void:
	g.finish_orders(); g.hold(""); g.workers = 9; g.rank = 4; for r in Data.RES: g.res[r] = 9000
	var trails := func() -> Array: return g.routes_on(g.day).filter(func(k): return k[1] < Swim.SWIM and World.strays(k[1], k[2])).map(func(k): return g.way.callv(k))
	var was: Array = trails.call(); var most := 0; var best := []; var on := {}; for p in was: for v in p: if not g.w.fixed.has(v): on[v] = true
	for v: Vector2i in on: for id: String in arg("who", "archer,ballista,mangonel").split(","): for t in 6:
		if g.why_not(id, v, t) != "": continue
		if not g.suppose(id, Hex.stand(Data.shape(id), v, t)): continue
		var now: Array = trails.call(); g.as_it_is(); var n := 0; for i in was.size(): n = maxi(n, now[i].filter(func(u): return not u in was[i]).size())
		if n > most: most = n; best = [id, v, t]
	print("TRAIL ", s, ": ", g.count(), " ", on.size(), " hexagons of trails off the road; ", best, " moves ", most); if best.is_empty(): return
	var c := Hex.middle(Hex.stand(Data.shape(best[0]), best[1], best[2])); g.fly_to(Vector3(c.x, 0, c.y + float(arg("south", "0")))); g.want_zoom = float(arg("zoom", "30")); g.hud.big.visible = false; g.hud.big_sub.visible = false; await sleep(1.0); await snap(s + "_1")
	g.side = best[2]; g.hold(best[0]); g.set_process(false); g.hover = best[1]; g.refresh_marks(); g.glide(1.0); g.hud.tick(0.1); await frames(6); await snap(s + "_2"); g.set_process(true)
	g.use(best[0], best[1], best[2]); g.hold(""); g.finish_orders(); g.refresh_marks(); await sleep(1.5); await snap(s + "_3")
var rowed := false
var deciding := false          ## the decree of that morning stays open for its picture
func take() -> void: var c: Array = bot.land_for("good"); bot._sees.clear(); g.take_land(c[0], c[1], c[2], c[3])
## The ally (--ally=thane) and his house (--level=3): place = it is to be put down, allied = it stands, house = its panel, lent = his skills.
func allied(k: String, n: int) -> void:
	var who: String = g.run.allies[0].who if g.run.allies else ""; if who == "": print("nobody has joined"); return
	g.rank = 3; Castle.dress(g.castle, 3); g.set_process(true); g.hold(""); g.res = {"gold": 640, "wood": 180, "stone": 210, "mana": 120, "silver": 14}; g.workers = 4; var id := Alliance.seat(who); var t := Alliance.house(g, who); var road: Dictionary = bot.roads_ever()
	if k == "place":
		var at := Alliance.place_for(g, id, road); if t: at = [t.cell, t.side]; g.towers.erase(t.key()); g.w.clear(t.foot); t.queue_free()
		g.side = at[1]; g.hold(id); g.hover = at[0]; g.set_process(false); g.fly_to(Vector3(Hex.centre(at[0]).x, 0, Hex.centre(at[0]).y)); g.want_zoom = 26.0; g.refresh_marks(); g.hud.tick(0.1); return
	if not t: print("no house"); return
	t.lvl = clampi(n if k == "level" else int(arg("level", "2")), 1, 4); t.show_level(); if not Alliance.figure(t): Alliance.stand(g, t)
	g.fly_to(t.position); g.want_zoom = float(arg("zoom", "20")); g.hud.changed()
	if k == "house": g.pick(t.cell); g.hud.changed()
	if k == "lent": SkillTree.open(g.hud, true)
	if k == "bar": g.pick(g.NOWHERE); g.hud.deal(); g.catch_up(); g.hud.show_tier(t.lvl, 1); g.hud.changed()
## A tower and the two cards of its next step: --who=cannon --steps=ab (what was picked before) --peek=a (the pointer on a card) --owe=1 (it has climbed without picking) --poor=1 --decrees=siege,high (what holds)
func picking() -> void:
	var id := arg("who", "cannon"); g.rank = 4; g.workers = 40; for r in Data.RES + ["silver"]: g.res[r] = 9000
	if not g.towers.values().any(func(t): return t.id == id): bot.look("plain", [id]); var x: Variant = bot.best("plain", [id]); if x: bot.do(x)
	g.finish_orders(); g.catch_up(); var l: Array = g.towers.values().filter(func(t): return t.id == id); if l.is_empty(): print("no place for ", id); return
	var t: Tower = l[0]; t.picks = Array(arg("steps", "").split("")).filter(func(c): return c != ""); t.lvl = 1 + t.picks.size(); if arg("owe", ""): t.lvl += int(arg("owe", ""))
	t.show_level(); t.aim_cells(g.w); Blows.blessings(g); t.dealt = 12400.0; g.night_dealt[t.get_instance_id()] = 3120.0; g.workers = 7; g.res = {"gold": 1240, "wood": 260, "stone": 310, "mana": 95, "silver": 24}; if arg("poor", ""): g.res.stone = 5; g.res.gold = 300
	if arg("decrees", ""): g.run.decrees = Array(arg("decrees", "").split(",")); g.uphold()
	g.fly_to(t.position); g.want_zoom = 20.0; await frames(4); g.pick(t.cell); g.hud.changed(); await frames(3); print("PANEL of %s: %s, top %s, tonight's words end at %s, horn %s, screen %s" % [id, g.hud.info.get_global_rect(), g.hud.info_top, g.hud.says.get_global_rect().end.y, g.hud.horn.get_global_rect(), g.hud.root.size])
