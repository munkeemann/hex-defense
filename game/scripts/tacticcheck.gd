extends "res://splittest.gd"
## Which road an enemy takes where it parts (Data.TACTICS): tools/tactics.sh. By the rules alone (--bot --tacticcheck), or the panel, the arrows and the gamepad in the real game (--run --tacticcheck --part=look). --part=forks: how early the roads of a run part.
const FAR_ := Vector2i(-999, -999)
func run() -> void:
	g = get_parent(); await get_tree().process_frame; Foe.bare = g.quiet; if g.quiet: g.marks.process_mode = Node.PROCESS_MODE_DISABLED          # one land after another, nobody has to draw them
	match arg("part", "rules"):
		"rules": rules()
		"forks": how_early()
		"budget": budget()
		"horn": await horn_()
		"look": await seen_()
	print("TACTICS ", arg("part", "rules"), " failures: ", bad); g.towers.clear(); get_tree().quit(mini(bad, 1))
func start(sd: int, level := "") -> void:
	for t: Tower in g.towers.values(): t.free()
	g.towers.clear(); g.works.clear(); g.foes.clear(); g.queue.clear(); Run.level = level; g.run = Run.new(); g.w = g.run.open(g, {"seed": sd, "level": level}); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD
func forked() -> Array: return range(g.w.land.spawn.size()).filter(func(i): return g.run.forks("orc", i).size() > 0)
## New land: a card whose road parts whenever one lies there (pick "parts"), else any of the three.
func more(r: RandomNumberGenerator, pick := "any") -> Array:
	var l: Array = Array(g.run.grow.offers()); var three := l.filter(func(k): return g.run.grow.places(k, true)).size(); var mine := l.filter(func(k): return doing(k) == "parts"); var c: String = mine[0] if mine and pick == "parts" else l[r.randi() % l.size()]; var at: Array = g.run.grow.places(c); var a: Array = at[r.randi() % at.size()]; g.take_land(c, a[0], a[1], a[2]); return [three, mine.size()]
func doing(k: String) -> String: return g.run.grow.card_of(k).does
## A valley whose road really parts, from this seed on.
func parted(from: int, least := 1) -> int:
	for sd in range(from, from + 80):
		var r := RandomNumberGenerator.new(); r.seed = sd; start(sd); for i in 3: g.day += 2; more(r, "parts")
		if g.run.forks("orc", 0).size() >= least or forked().any(func(i): return g.run.forks("orc", i).size() >= least): return sd
	return -1

# ------------------------------------------------------------------ the rules
var swam := 0; var chose := 0
## The champion, those who come by water and everybody else share one budget: whatever comes together, a night holds what it should.
func budget() -> void:
	var R: Dictionary = Data.RUN; var l := {"both": [], "champion": [], "water": [], "none": []}; var faces := 0
	for sd in range(1, 1 + int(arg("runs", "12"))):
		start(sd); var r := RandomNumberGenerator.new(); r.seed = sd
		for n in range(3, 13):
			g.day = n - 1; if g.run.grows(g.day): more(r)
			if n < 8 or n == 12: continue
			g.run._plans.clear(); var p: Dictionary = g.run.plan(n); var f := {}; var all := 0.0
			for q: Array in p.groups: f[q[7] if q.size() > 7 else q[1]] = true; all += 0.0 if q.size() > 7 else q[2] * Data.FOES[q[1]].hp * p.tough * (R.dear.get(q[1], 1.0) if p.twist != "pack" or q[1] != "wolf_rider" else 1.0)
			var wet: bool = f.keys().any(func(k): return Data.FOES.has(k) and Data.FOES[k].climb == Swim.SWIM); var big: bool = f.has("champion"); faces = maxi(faces, f.size())
			l["both" if wet and big else "champion" if big else "water" if wet else "none"].append(all / (g.run.purse(n) * g.run.more(g.w.land.spawn.size(), n) * Data.TWISTS.get(p.twist, {}).get("cost", 1.0)))
	var mean := {}; for k: String in l: l[k].sort(); mean[k] = l[k].reduce(func(a, b): return a + b, 0.0) / maxi(l[k].size(), 1); print("     %s: %d nights, %.2f of the budget (%.2f to %.2f)" % [k, l[k].size(), mean[k], l[k][0] if l[k] else 0.0, l[k][-1] if l[k] else 0.0])
	ok(l.both.size() >= 5 and l.values().all(func(a): return a.all(func(x): return x < 1.15)) and absf(mean.both - mean.champion) < 0.08, "the champion and those of the water in one night: it holds no more than any other"); ok(faces <= 6, "never more than six faces: %d" % faces)
func rules() -> void:
	var n := 0; var seeds := 0; var from := int(arg("seed", "1")); var many := 0
	while seeds < int(arg("runs", "5")):
		var sd := parted(from, 2 if seeds % 2 else 1); if sd < 0: break
		seeds += 1; from = sd + 1; for gate: int in forked(): n += 1; many = maxi(many, g.run.forks("orc", gate).size()); roads_of(sd, gate)
		same_night(sd)
	ok(seeds == int(arg("runs", "5")) and n >= seeds, "%d valleys, %d roads that part, up to %d times" % [seeds, n, many]); ok(chose > 0, "%d ways by water; those of %d enemies part once they are ashore" % [swam, chose]); none_()
## Every way somebody could walk from this gate: [choice, road].
func all_ways(kind: String, gate: int) -> Array:
	var k: int = g.run.forks(kind, gate).size(); var d: Dictionary = Data.FOES[kind]; return range(1 << k).map(func(b): var c: Variant = Run.short(range(k).map(func(i): return (b >> i) & 1)); return [c, g.way(gate, d.climb, d.get("float", false), c)])
## By another reckoning than the game's: every tower one by one, hexagon by hexagon, over the whole road.
func burnt(road: Array, kind: String) -> float:
	var d: Dictionary = Data.FOES[kind]; var l: Array = d.get("traits", []); var o := 0.0
	for i in road.size():
		var v: Vector2i = road[i]; var a := 0.0; var k := 1.0; if "stealth" in l and not g.towers.values().any(func(t): return t.knows.has("sight") and t.cells.has(v)): continue
		for t: Tower in g.towers.values(): if t.cells.has(v): a += t.dps() * (0.35 if "armor" in l and not t.knows.has("armor") else 1.0); if t.d.kind == "frost": k = minf(k, t.slow())
		o += a / k / g.run.pace_on(v, d.get("float", false))
	return o
func takes_(kind: String, gate: int) -> Array: var d: Dictionary = Data.FOES[kind]; return g.way(gate, d.climb, d.get("float", false), g.sides(kind, gate)[0])
func close(a: float, b: float) -> bool: return absf(a - b) <= 0.03 * maxf(absf(a), absf(b)) + 0.001
func roads_of(sd: int, gate: int) -> void:
	var wrong := []; var free_ := []; var here := "valley %d, gate %d" % [sd, gate + 1]; var lens := []
	for kind: String in Data.FOES:
		if Data.FOES[kind].climb == Flight.FLY:
			if g.run.forks(kind, gate) or g.sides(kind, gate) != [0]: wrong.append([kind, "a flyer who chooses"])
		else:
			var all := all_ways(kind, gate); if kind == "orc": lens = all.map(func(a): return a[1].size() - 1)
			if Data.FOES[kind].climb == Swim.SWIM:          # by water to one landing place, whatever they choose; from there on a road like every other
				var sea := Swim.shore(g, gate); var there := {}; var walks: Array = [g.way(gate)] + (all_ways("orc", gate).map(func(a): return a[1]))
				for a: Array in all:
					there[a[1].slice(0, sea + 1)] = true; var dry: Array = a[1].slice(sea); swam += int(sea > 0); if sea > 0 and (a[1][-1] != g.w.land.gate or not walks.any(func(r): return r.find(dry[0]) >= 0 and r.slice(r.find(dry[0])) == dry)): wrong.append([kind, a[0], "from the bank not by a road"])
				var kept_ := {}; for a: Array in all: kept_[a[1]] = true
				if there.size() != 1 or kept_.size() != all.size(): wrong.append([kind, "%d landings, %d ways of %d" % [there.size(), kept_.size(), all.size()]])
				if sea > 0 and all.size() > 1: chose += 1
				all = all.map(func(a): return [a[0], a[1].slice(sea)])
			else: for a: Array in all:
				if not whole(a[1]) or a[1][0] != g.w.land.spawn[gate] or a[1][-1] != g.w.land.gate: wrong.append([kind, a[0], "no whole road"])
				if not World.strays(Data.FOES[kind].climb, Data.FOES[kind].get("float", false)): for v in a[1]: if not g.w.fixed.has(v): free_.append([kind, a[0], v])
			var short_: int = all.map(func(a): return a[1].size()).min(); var long_: int = all.map(func(a): return a[1].size()).max(); var how := Run.tactic(kind)
			if how == "shortest" and (takes_(kind, gate).size() - (Swim.shore(g, gate) if Data.FOES[kind].climb == Swim.SWIM else 0)) != short_ or how == "longest" and takes_(kind, gate).size() != long_: wrong.append([kind, how, takes_(kind, gate).size(), short_, long_])
			if how == "wanders" and all.size() > 1 and g.sides(kind, gate) != [0, 1]: wrong.append([kind, "does not wander"])
			if g.sides(kind, gate, "boss").size() != 1: wrong.append([kind, "a king who wanders"])
	ok(wrong.is_empty(), "%s, ways of %s steps: the shortest and the longest are taken by those who say so %s" % [here, lens, wrong.slice(0, 4)]); ok(free_.is_empty(), "%s: every paved way is fixed ground %s" % [here, free_.slice(0, 3)])
	# towers at one side of the last fork, then at the other: the careful go round them, the proud one comes to them
	var two: Array = g.run.forks("champion", gate)[-1]; var went := []
	for side in 2:
		for t: Vector2i in g.towers.keys(): g.remove(t)
		for id in ["archer", "ballista", "frost"]: beside(id, two[side].filter(func(v): return not v in two[1 - side]), two[1 - side])
		if g.towers.is_empty(): print("     %s: no room for a tower beside way %d" % [here, side]); continue
		var bad_ := []
		for kind: String in ["champion", "sneak", "shaman", "necromancer"]:
			var all := all_ways(kind, gate).map(func(a): return burnt(a[1], kind)); var mine := burnt(takes_(kind, gate), kind); var want: float = all.max() if kind == "champion" else all.min()
			if not close(mine, want): bad_.append([kind, mine, all])
		ok(bad_.is_empty(), "%s, %d towers beside way %d: the proud one walks into the most fire, the careful into the least %s" % [here, g.towers.size(), side, bad_.slice(0, 2)]); var c: Variant = g.sides("champion", gate)[0]; went.append(c if c is int else c[-1])
		if burnt(two[side], "champion") > burnt(two[1 - side], "champion") * 1.2: ok(went[-1] == side, "%s: he comes to the killing lane (way %d)" % [here, side])
	for t: Vector2i in g.towers.keys(): g.remove(t)
func beside(id: String, cells: Array, not_: Array) -> void:
	g.res = FREE.duplicate(); g.workers = 99; g.rank = 4; var best := FAR_; var most := 0; var turn := 0
	for v: Vector2i in g.w.h:
		if not cells.any(func(u): return Hex.dist(u, v) <= 3): continue
		for s in 6:
			if g.why_not(id, v, s) != "": continue
			var on := Hex.stand(Data.shape(id), v, s); var see: Dictionary = g.w.reach(on, Data.TOWERS[id].range, false, Hex.guns(Data.shape(id), on), Hex.front(Data.shape(id), s), Data.TOWERS[id].arc); var n := cells.filter(func(u): return see.has(u)).size() - not_.filter(func(u): return see.has(u)).size(); if n > most: most = n; best = v; turn = s
	if best != FAR_: g.use(id, best, turn)
## The horn: the same seed, the same night, also from a file; nobody thinks again once it has sounded.
func same_night(sd: int) -> void:
	g.day = 8; g.run.past.assign(["horde", "column", "waves", "hunt", "trickle", "boss", "column", "trolls"]); g.run._plans.clear(); var gate: int = forked()[0]; var two: Array = g.run.forks("champion", gate)[-1]; beside("archer", two[0], two[1]); beside("ballista", two[1], two[0])
	g.run.mind_of = 0; var one: Array = g.run.muster(9).duplicate(true); g.run.mind_of = 0; var again: Array = g.run.muster(9); ok(one == again, "valley %d, night 9 twice: the same %d enemies on the same roads" % [sd, one.size()])
	var kept: Dictionary = bytes_to_var(var_to_bytes({"seed": sd, "grow": g.run.grow.save(), "roads": g.w.laid, "past": g.run.past, "now": g.save(), "minds": g.run.minds, "mind_of": g.run.mind_of})); var went := {}; var twist: String = g.run.plan(9).twist
	for q in one: var k: String = q[1]; went.get_or_add(k, {})[q[6]] = went.get_or_add(k, {}).get(q[6], 0) + 1
	var odd := went.keys().filter(func(k): return Run.tactic(k) != "wanders" and went[k].size() > g.w.land.spawn.size()); ok(odd.is_empty(), "who has made up his mind goes with his kind: %s" % went)
	var strolls: Array = one.filter(func(q): return Run.tactic(q[1], q[5]) == "wanders" and g.run.forks(q[1], q[2])); var over: Array = strolls.filter(func(q): return (q[6] if q[6] is int else q[6][0]) == 1); ok(strolls.size() < 12 or over.size() > strolls.size() * 0.25 and over.size() < strolls.size() * 0.75, "wanderers go both ways: %d of %d the other one at the first fork" % [over.size(), strolls.size()])
	var mine: Array = one.filter(func(q): return q[1] == "champion"); ok(mine.size() in ([0] if g.run.shares(9, Data.MOODS[g.run.plan(9).mood]).size() < 1 else [0, 1]) and mine.all(func(q): return g.run.forks("champion", q[2]).size() > 0), "%d proud one comes, by a gate where he has the choice (%s, %s)" % [mine.size(), g.run.plan(9).mood, twist])
	# from the file, with other towers than those of the horn: what was written down holds
	var was: Run = g.run; var land: World = g.w; var had: Dictionary = g.towers; g.towers = {}; var r := Run.new(); g.w = r.open(g, kept); g.run = r; r.bound = true; r.decide(9); var loaded: Array = r.muster(9); var ways_ := func(l: Array) -> Array: var o := l.map(func(q): return str([q[1], q[2], q[6]])); o.sort(); return o          # (when they start hangs on where towers see them)
	ok(ways_.call(loaded) == ways_.call(one), "valley %d: read from the file, without its towers, everybody takes the road he took" % sd)
	r.decide(9); ok(r.mind_of == 9 and not r.bound, "the next horn thinks anew"); r = Run.new(); kept.erase("minds"); kept.erase("mind_of"); g.w = r.open(g, kept); g.run = r; g.towers = had; r.decide(9); ok(r.muster(9) == one, "a file from before, with the same towers: the same as well"); g.run = was; g.w = land
	# after the horn
	g.run.decide(9); g.state = g.NIGHT; var before := ["champion", "sneak", "necromancer"].map(func(k): return g.run.minds.get([k, gate, ""], g.sides(k, gate))); for t: Tower in g.towers.values(): t.lvl = 4; t.cells = {}
	ok(g.run.minds.keys().all(func(k): return g.sides(k[0], k[1], k[2]) == g.run.minds[k]) and before.size() == 3, "in the night %d minds stay as they are, whatever the towers do" % g.run.minds.size()); g.state = g.BUILD
## Land without a fork: nothing changes and nothing is said.
## What the horn costs in the real game: a late night, many towers, roads that part three times.
func horn_() -> void:
	await wait(0.6); g.hud.begin(); g.state = g.BUILD; var luck := RandomNumberGenerator.new(); luck.seed = g.run.seed_; await wait(0.3); var most := func() -> int: return range(g.w.land.spawn.size()).map(func(i): return g.run.forks("orc", i).size()).max()
	for i in 7:
		if most.call() >= 3: break
		g.state = g.LAND; more(luck, "parts"); await wait(1.2)
	g.state = g.BUILD; g.day = 10; g.run._plans.clear(); var road := {}; for i in g.w.land.spawn.size(): for b in 2: for v: Vector2i in g.way(i, 1, false, b): road[v] = true
	var ids := ["archer", "ballista", "frost", "spire", "archer", "cannon", "knight"]; for v: Vector2i in g.w.h.keys():
		if g.towers.size() >= int(arg("towers", "50")): break
		var id: String = ids[g.towers.size() % ids.size()]; if Hex.near(v.x & 1, 3).any(func(q): return road.has(v + q[1])) and g.w.why_here(id, v) == "": g.put_tower(id, v, true, 0)
	await wait(1.0); g.hud.changed(); await wait(1.0); var worst := {}
	for turn in 5:
		var t := []; var at := func(n: String, f: Callable) -> void: var a := Time.get_ticks_usec(); f.call(); t.append([n, Time.get_ticks_usec() - a])
		g.state = g.BUILD; g.run.mind_of = 0; g.run.minds = {}; if turn < 3: g.run._heat_of = []; g.run._legs.clear()          # twice with what it knew by day
		at.call("decide", func(): g.run.decide(g.day + 1)); var kept: Array = [null]; at.call("save", func(): kept[0] = g.save()); at.call("keep", func(): g.run.keep(kept[0], false, true)); at.call("muster", func(): g.run.muster(g.day + 1)); print("     ", "cold " if turn < 3 else "warm ", t)
		for q in t: worst[q[0]] = maxi(worst.get(q[0], 0), q[1])
	print("     the night has the number ", hash(str(g.run.muster(g.day + 1).map(func(q): return ["%.2f" % q[0]] + q.slice(1)))), ": it stays the same when only the reckoning gets faster")
	g.run.mind_of = 0; g.run.minds = {}; var a := Time.get_ticks_usec(); g.start_night(); var all := Time.get_ticks_usec() - a
	print("     night %d, %d towers, %d forks, %d gates: the whole horn %d us" % [g.day + 1, g.towers.size(), most.call(), g.w.land.spawn.size(), all])
	ok(g.towers.size() >= 50 and most.call() >= 3, "a late night"); ok(worst.decide + worst.muster < 16000, "to choose the roads and to muster them takes %d us at worst (about 4000 on a quiet computer)" % (worst.decide + worst.muster))
func none_() -> void:
	for sd in range(1, 60):
		start(sd); if forked(): continue
		g.day = 8; g.run.past.assign(["horde", "column", "waves", "hunt", "trickle", "boss", "column", "trolls"]); var q: Array = g.run.muster(9); var named: Array = Data.FOES.keys().filter(func(k): return g.tactic_of(k) != "" or g.parts_say(k) != "" or g.sides(k, 0) != [0])
		ok(named.is_empty() and q.all(func(x): return x[6] is int and x[6] == 0), "valley %d has no fork: %d enemies on one road, and nobody speaks of it %s" % [sd, q.size(), named]); break
	g.run = null; ok(g.tactic_of("orc") == "" and g.sides("orc", 0) == [0], "the first valley has none either")

# ------------------------------------------------------------------ how early do roads part?
func how_early() -> void:
	var n := int(arg("runs", "40"))
	for level: String in ([Roads3.LEVEL] if "--three" in OS.get_cmdline_user_args() else [""]):
		var days := [1, 3, 5, 7] if level == "" else [1, 2, 4, 6, 8]
		for pick: String in arg("pick", "parts,any").split(","):
			var have := {}; var lay_ := {}; var three := true; for d: int in days: have[d] = 0; lay_[d] = 0
			for sd in range(1, n + 1):
				var r := RandomNumberGenerator.new(); r.seed = sd * 7; start(sd, level); var met := false
				for d: int in days:
					if d > 1: var o := more(r, pick); three = three and o[0] == 3; met = met or o[1] > 0
					lay_[d] += int(met); have[d] += int(forked().size() > 0)
			ok(three, "%s, who takes %s: three cards that fit, always" % ["Three Roads" if level else "the growing valley", "a parting road whenever there is one" if pick == "parts" else "any card"])
			print("     of %d seeds a road parts by day %s; a card for it was offered by then in %s" % [n, ", ".join(days.map(func(d): return "%d: %d" % [d, have[d]])), ", ".join(days.map(func(d): return "%d" % lay_[d]))])
			if level == "" and pick == "parts": ok(have[3] >= n * 0.6 and have[5] >= n * 0.9, "who wants a fork has one by day 5 in nine of ten valleys")

# ------------------------------------------------------------------ what the player sees
func point_at(p: Vector2) -> void:
	var e := InputEventMouseMotion.new(); e.position = get_viewport().get_final_transform() * p; e.global_position = e.position; e.relative = e.position - lay; lay = e.position; Input.parse_input_event(e); await wait(0.12)
func hue_now() -> Array:
	var m: Marks = g.marks; if not Ways.arrows: Ways.arrows = true; m._process(0.0)          # (the arrows are a setting, off at first)
	var o := {}; for i in m.arrows.multimesh.visible_instance_count: o[Color(m.nums[i * 20 + 12], m.nums[i * 20 + 13], m.nums[i * 20 + 14]).to_html(false)] = true
	return o.keys()
func size_now() -> float: var m: Marks = g.marks; return Vector3(m.nums[0], m.nums[4], m.nums[8]).length()
func seen_() -> void:
	get_window().size = Vector2i(1280, 800); await wait(0.6); var h: Hud = g.hud; h.begin(); g.state = g.BUILD; var luck := RandomNumberGenerator.new(); luck.seed = 1; await wait(0.3)
	for i in 5:
		if g.run.forks("orc", 0).size() > 0: break
		g.state = g.LAND; more(luck, "parts"); await wait(1.0)
	ok(g.run.forks("orc", 0).size() > 0, "a valley whose road parts, seed %d" % g.run.seed_); var kinds := {}
	for name_: String in ["trolls", "ironclads", "thieves", "graves"]:
		g.day = 9; g.run.past.assign(["horde", "column", "waves", "hunt", "trickle", "boss", "column", "wyverns", "hunt"]); g.run._plans.clear(); g.run.past.resize(9); var sd: int = g.run.seed_
		for k in 200: g.run.seed_ = k; g.run._plans.clear(); if g.run.plan(10).mood == name_ and g.run.plan(10).twist != "fog": break
		g.show_routes(); h.foes_panel(); await wait(0.25); var worst := 0.0
		for i in 40:          # the morning's jobs deal the panel once more, on a busy machine late: only then point at a face
			var first_: Control = h.faces.values()[0].arrows; await wait(0.8); if is_instance_valid(first_): break
		for k: String in h.faces:
			var how: String = g.tactic_of(k); var face: Control = h.faces[k].arrows.get_parent(); var sign: Control = null; for c in face.get_children(): if c is TacticSign: sign = c
			if (sign != null) != (how != "") or sign and sign.how != how: ok(false, "%s: %s has the sign %s" % [name_, k, sign.how if sign else "none"]); continue
			if how == "" or kinds.has(how): continue
			kinds[how] = k; await point_at(face.get_global_rect().get_center()); var c := hue_now(); var paths: Array = h.paths_of(k); var words: String = " ".join(h.tip_box.find_children("*", "Label", true, false).map(func(l): return l.text)); await wait(0.5); words = " ".join(h.tip_box.find_children("*", "Label", true, false).map(func(l): return l.text))
			ok(c.size() == 1 and Color(c[0]).is_equal_approx(Color(Data.TACTICS[how].color.to_html(false))) and paths.size() == (2 if how == "wanders" else 1) * h.g.groups().filter(func(q): return q[1] == k).map(func(q): return q[4]).reduce(func(a, q): return a if q in a else a + [q], []).size(), "%s (%s): his road alone in one colour, %d ways" % [k, how, paths.size()]); ok(words.contains(Data.TACTICS[how].say), "and his tip says: %s" % Data.TACTICS[how].say)
			var big := size_now(); await point_at(Vector2(640, 420)); await wait(0.1); ok(g.marks.tint == null and g.marks.only.is_empty() and hue_now().size() >= 1, "the hand has gone, all roads are back"); if how == "wanders": ok(big < size_now() * 0.8, "for a wanderer thinner: %.2f of %.2f" % [big, size_now()])
		var r: Rect2 = h.tonight.get_global_rect(); ok(r.position.x >= h.banner.get_global_rect().end.x - 40.0 and r.end.x <= 1281.0 * h.root.size.x / 1280.0, "%s: %d faces from %.0f to %.0f of %.0f" % [name_, h.faces.size(), r.position.x, r.end.x, h.root.size.x]); g.run.seed_ = sd
	ok(kinds.size() == 5, "all five were seen: %s" % kinds)
	# building turns a mind while one looks
	g.day = 9; g.run._plans.clear(); g.hold(""); var gate: int = 0; var two: Array = g.run.forks("champion", gate)[-1]; var went := []
	for side in 2:
		for t: Vector2i in g.towers.keys(): g.remove(t)
		beside("archer", two[side], two[1 - side]); beside("ballista", two[side], two[1 - side]); g.hud.changed(); await wait(0.2); went.append(g.sides("champion", gate)); ok(h.faces.has("champion") == false or h.paths_of("champion").all(func(p): return g.marks.routes.any(func(x): return x[0] == p)), "towers beside way %d: the arrows on the land are those he will follow" % side)
	ok(went[0] != went[1], "the proud one follows the towers: %s" % [went])
	# with the pad
	var pad: Gamepad = g.pad; var k_: String = kinds.values()[0]; k_ = h.faces.keys().filter(func(k): return g.tactic_of(k) != "")[0]; var t0 := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t0 < 7000 and g.marks.tint == null:
		var to: Vector2 = h.faces[k_].arrows.get_parent().get_global_rect().get_center(); var d: Vector2 = to - pad.pos; var s := d.normalized() * clampf(d.length() / 300.0, 0.42, 1.0); push_(JOY_AXIS_RIGHT_X, s.x); push_(JOY_AXIS_RIGHT_Y, s.y); await get_tree().process_frame
	push_(JOY_AXIS_RIGHT_X, 0.0); push_(JOY_AXIS_RIGHT_Y, 0.0); await wait(0.5); ok(g.marks.tint != null, "the right stick reaches the face too: %s" % k_); Run.forget()
func push_(a: JoyAxis, v: float) -> void: var e := InputEventJoypadMotion.new(); e.axis = a; e.axis_value = v; Input.parse_input_event(e)
