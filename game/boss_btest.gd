extends "res://longtest.gd"
## Four mini bosses (scripts/boss/): the Ogre Twins, the Siege Turtle, the Drowned King, the Shadow King. tools/boss_b.sh [part]: does each do what his label says, and can he be beaten?
## --part=twins | turtle | drowned | shadow | again | suits --who=<key> --night=9 --seed=2 | answers --who=<key> [--night=19]
func run() -> void:
	g = get_parent(); await get_tree().process_frame; Foe.bare = true; process_mode = Node.PROCESS_MODE_ALWAYS; g.marks.process_mode = Node.PROCESS_MODE_DISABLED; Run.alone = true
	match arg("part", "twins"):
		"twins": twins()
		"turtle": turtle()
		"drowned": drowned()
		"shadow": shadow()
		"again": again()
		"suits": suits(arg("who", "siege_turtle"), int(arg("night", "9")), int(arg("seed", "2")))
		"answers": answers(arg("who", "siege_turtle"), int(arg("night", "19")))
	print("BOSSB failures: ", bad); get_tree().quit(mini(bad, 1))
func at(sd: int, n: int, key: String) -> void: clear(); Kings.forced = key; open(sd, Long.LEVEL); grow_to(n); g.run._plans.clear(); g.day = n - 1
## Only he comes, as the night brings him.
func come(left := [], bare_land := true) -> Array:
	if bare_land: Kings.clear(g); clear()
	fight(); var n: int = g.day + 1; g.run.boss.left = left; g.run.boss.who = Kings.forced if left else ""; g.run._plans.clear(); g.total = 0; g.through = 0; g.slain = 0; g.landed = 0; seed(7)
	var q: Array = g.run.muster(n).filter(func(x): return x[5] == "boss"); g.queue = q.map(func(x): var y: Array = x.duplicate(); y[0] -= q[0][0]; return y) + [[INF, "orc", 0]]; g.night_t = 0.0; g.step(0.05); return q
func his() -> Array: return g.foes.filter(func(f): return f.tag == "boss")
func gates() -> int: return g.w.land.spawn.size()
## The first seed and night whose land has so many gates (and, if asked, a river or none).
func find(n: int, many: int, key: String, wet := -1) -> bool:
	for sd in range(1, 25):
		at(sd, n, key); if many and gates() != many: continue
		if wet < 0 or int(Swim.river(g.run, range(gates())) >= 0) == wet: return true
	return false
func secs_until(what: Callable, most := 900.0) -> float:
	var t := 0.0; while t < most and not what.call(): g.step(0.05); t += 0.05
	return t

func twins() -> void:
	for many: int in [1, 2, 3]:
		if not find({1: 9, 2: 19, 3: 39}[many], many, "twin_ogres"): ok(false, "a land with %d gates" % many); continue
		var q := come(); var all: float = g.run.plan(g.day + 1).groups.filter(func(x): return x.size() > 7).reduce(func(a, x): return a + x[5], 0.0); secs_until(func(): return his().size() == 2, 60.0); var l := his()
		ok(l.size() == 2 and (l[0].from != l[1].from) == (many > 1) and absf(l[0].full - l[1].full) < 1.0, "night %d, %d gates: two of them by gates %s, each with half of the health (%d)" % [g.day + 1, many, l.map(func(f): return f.from), l[0].full])
		var was: float = l[1].speed; var blow: float = l[1].d.blow; ok(not l[0].court.has("rage") and not l[1].court.has("rage") and absf(was - Data.FOES.champion.speed) < 0.01, "calm as long as both live")
		l[1].haste = PackedFloat32Array(); var x0: float = l[1].i + l[1].s; for i in 200: g.step(0.05)
		var calm: float = l[1].i + l[1].s - x0; l[0].hurt(1e9, g); var grief := secs_until(func(): return l[1].court.has("rage"), 20.0); var stood := secs_until(func(): return l[1].frozen <= 0.0, 9.0); x0 = l[1].i + l[1].s; for i in 200: g.step(0.05)
		var wild: float = l[1].i + l[1].s - x0; ok(wild > calm * 1.3 and grief > 7.9 and grief < 8.2 and absf(l[1].speed / was - 1.8) < 0.01 and l[1].d.blow > blow and stood > 1.0 and stood < 1.5, "one falls: %.0f s later the other roars for %.1f s and then walks %.1f times as fast (%.1f hexagons in 10 s, before %.1f)" % [grief, stood, wild / calm, wild, calm])
		secs_until(func(): return g.foes.is_empty()); ok(g.through == 1 and g.foes.is_empty(), "nobody hinders him: he reaches the castle once")
		g.run.boss_done(g.day + 1); come([0.5]); var o := his(); ok(o.size() == 1 and o[0].court.has("rage") and absf(o[0].hp / o[0].full - 0.5) < 0.01, "he comes again alone, with half his health, in his rage from the first step")
		come(); his()[0].hurt(1e9, g); var early := his().size(); secs_until(func(): return his().size() > 0, 60.0); ok(his().size() == 1 and his()[0].court.has("rage"), "one falls at the gate (%d other out): the other comes out raging" % early)
		Kings.clear(g); come(); secs_until(func(): return his().size() == 2, 60.0); ok(his().all(func(f): return not f.court.has("rage")), "the night again from the horn: both calm")
		l = his(); l[0].hurt(1e9, g); l[1].hurt(1e9, g); ok(g.foes.is_empty() and g.slain == 2, "both slain: nobody is left")

func turtle() -> void:
	at(2, 19, "siege_turtle"); come(); var f: Foe = his()[0]; var S: GDScript = Kings.file("siege_turtle"); var t: float = 0.0
	var h := f.hp; f.hurt(100.0, g); ok(absf(h - f.hp - 60.0) < 0.1, "on the march a small blow of 100 is %d" % roundi(h - f.hp)); f.frozen = 1.0; h = f.hp; f.hurt(100.0, g); ok(absf(h - f.hp - 20.0) < 0.1, "shut it is %d" % roundi(h - f.hp))
	var got := []; for id in ["giant_slingshot", "archer"]: for stands in [0.0, 1.0]: f.frozen = stands; var tw := Tower.new(); g.add_child(tw); tw.setup(id, g.w.h.keys()[0], g.w); h = f.hp; g.by = tw; f.hurt(35.0, g); g.by = null; got.append(roundi(h - f.hp)); tw.free()
	ok(got[0] > 100 and got[0] == got[1] and got[2] < 25 and got[3] < 9, "100 before armor, open and shut: a heavy blow %d and %d, an arrow %d and %d" % got); f.frozen = 0.0
	# struck without end, it halts five times and no more
	come(); f = his()[0]; f.haste = PackedFloat32Array(); var stood := 0.0; var most := 0.0; var one := 0.0; var walked := 0.0; var saved := 0.0
	while not f.dead and t < 900.0:
		g.step(0.05); t += 0.05; if f.dead: break
		if f.frozen > 0.0: stood += 0.05; one += 0.05
		else: most = maxf(most, one); one = 0.0; walked += 0.05
		h = f.hp; f.hurt(f.full / 60.0 * 0.05, g); saved += f.full / 60.0 * 0.05 - (h - maxf(f.hp, 0.0))
	ok(f.dead and f.court.halts == S.PARTS - 1 and most < S.REST + 0.11 and stood < 5 * S.REST + 0.6, "struck without end for a minute's worth of its health: %d halts, %.1f s each at most, %.0f s in all beside %.0f s on the march" % [f.court.halts, most, stood, walked])
	var orcs: Array = g.foes.filter(func(x): return x.kind == "orc"); ok(orcs.size() == 3 and g.total == 3 and orcs.all(func(x): return absi(x.i - f.i) < 2), "it falls: three orcs climb down and go on: %s of %d" % [orcs.map(func(x): return x.i - f.i), g.total]); secs_until(func(): return g.foes.is_empty()); ok(g.through == 3, "and reach the castle if nobody stops them")
	# whoever stops it all the time
	come(); f = his()[0]; t = secs_until(func(): Blows.hold(f, 1.5, true); Blows.shake(f, 0.6); return f.dead or f.at_gate or f.i >= f.path.size() - 2); var held := t; come(); f = his()[0]; t = secs_until(func(): return f.at_gate or f.i >= f.path.size() - 2)
	ok(held < 900.0 and held > t, "staggered and shaken whenever that is possible it still arrives: %.0f s instead of %.0f" % [held, t])
	come([0.4]); f = his()[0]; for i in 40: g.step(0.05)
	ok(f.frozen <= 0.0 and f.court.halts == 3, "it comes again wounded: it does not halt for the old wounds")
	come(); f = his()[0]; f.hurt(f.full * 1.6, g); g.step(0.05); ok(f.frozen > 2.8 and f.court.halts == 5, "one great blow through many sixths: one halt")

func drowned() -> void:
	for wet: int in [1, 0]:
		if not find(19 if wet else 9, 0, "drowned_king", wet): ok(false, "a land with%s a river" % ("" if wet else "out")); continue
		come(); var f: Foe = his()[0]; ok(f.wet == (wet == 1) and f.kind == ("river_troll" if wet else "troll"), "he comes by the %s" % ("river" if wet else "road")); f.haste = PackedFloat32Array(); var calls := []; var had := {}; var bad_ := []; var hid := 0; var t := 0.0; var wets := 0.0; var pace_w := []; var pace_d := []
		while not f.dead and not f.at_gate and t < 900.0:
			var x: float = f.i + f.s; g.step(0.05); t += 0.05; hid += int(f.hidden or f.under); if f.frozen <= 0.0 and f.i > 1: (pace_w if f.wet else pace_d).append(f.i + f.s - x)
			if f.wet: wets += 0.05
			for o: Foe in g.foes:
				if o == f: continue
				if not had.has(o):
					had[o] = true; if not t in calls: calls.append(t)
					if absi(o.i - f.i) > 1 or o.kind != "newtling": bad_.append("not beside him")
				if o.wet and Swim.deep(g.w, o.cell) == 0 or not o.wet and o.shore > o.i: bad_.append("dry in the water at %d" % o.i)
		ok(had.size() == calls.size() * 2 and calls.size() >= (3 if wet else 3) and calls.size() <= (5 if wet else 3) and bad_.is_empty(), "night %d: he calls %d times, %d newtlings: %s s after the horn %s" % [g.day + 1, calls.size(), had.size(), calls.map(func(x): return roundi(x)), bad_.slice(0, 2)])
		ok(hid == 0, "one sees him all the time"); if wet: ok(calls.all(func(x): return x <= wets), "he calls only in the water (%.0f s of %.0f)" % [wets, t]); pace_w.sort(); pace_d.sort(); var part: float = pace_d[pace_d.size() / 2] / pace_w[pace_w.size() / 2]; ok(absf(part - 0.7) < 0.03, "ashore he has %d%% of his speed" % roundi(100 * part))
		else: ok(absf(pace_d.max() * 1.732 / 0.05 - 0.49) < 0.12, "by the road he walks %.2f a second, a troll 0.7" % (pace_d.max() * 1.732 / 0.05))
		secs_until(func(): return g.foes.is_empty()); ok(g.foes.is_empty() and g.through == had.size() + 1, "nobody hinders them: %d reach the castle" % g.through)
		if wet:          # who can strike him in the river
			come(); f = his()[0]; for i in 60: g.step(0.05)
			var yes := []; var no := []; for id in ["archer", "ballista", "mangonel", "giant_slingshot", "pikes", "hammer"]: var tw := Tower.new(); g.add_child(tw); tw.setup(id, g.w.h.keys()[0], g.w); (yes if Traits.may(tw, f) else no).append(id); tw.free()
			ok("archer" in yes and "ballista" in yes and "pikes" in no, "in the river these strike him: %s, these do not: %s" % [yes, no])

func shadow() -> void:
	at(3, 19, "shadow_king"); come(); var f: Foe = his()[0]; for i in 60: g.step(0.05)
	var put_ := func(d: int) -> Foe: var o := Foe.new(); g.add_child(o); o.setup("orc", f.path, 1.0); o.from = f.from; o.i = maxi(f.i - d, 0); o.cell = f.path[o.i]; o.frozen = 1e9; o.place(g); g.foes.append(o); return o
	f.frozen = 1e9; var by: Foe = put_.call(1); var far: Foe = put_.call(4); g.step(0.05); ok(f.hidden and by.hidden and not far.hidden, "who walks beside him is hidden, %d hexagons away nobody" % Hex.dist(far.cell, f.cell))
	var t := Tower.new(); g.add_child(t); t.setup("archer", g.w.h.keys()[0], g.w); ok(not Traits.may(t, by) and Traits.may(t, far), "towers do not see them"); t.free()
	f.woes.shown = 5.0; g.step(0.05); ok(not f.hidden and not by.hidden, "somebody sees him: all of them are seen"); f.woes.erase("shown"); g.step(0.05); ok(by.hidden, "lost again: hidden again"); f.hurt(1e9, g); g.step(0.05); ok(not by.hidden and by.plain, "he falls: nobody is hidden any more")

## The whole night with each of them, twice from the horn with the same towers, the second time after one that was left in the middle: the same to the last blow, whoever he brings along included, and it ends.
func again() -> void:
	for key: String in ["twin_ogres", "siege_turtle", "drowned_king", "shadow_king"]:
		var runs := []; var many := 0; var ended := true; var gold := []
		for r in 3:
			Kings.clear(g); seed(11); at(4, 9, key); g.res = FREE.duplicate(); g.rank = 4; g.state = g.BUILD; g.workers = 99; stand("archer", g.way(0), 8); stand("hammer", g.way(0), 4); for t: Tower in g.towers.values(): t.lvl = 3; t.picks = ["a", "a"]; t.aim_cells(g.w); many = g.towers.size(); Blows.beat = 0.0
			g.run._plans.clear(); g.run.mind_of = 0; g.run.boss.left = []; seed(11); g.queue = g.run.muster(9); g.total = g.queue.size(); g.night_t = 0.0; g.slain = 0; g.through = 0; g.landed = 0; g.risen = 0; g.state = g.NIGHT; g.hp = 99999.0; g.castle_cd = 0.0; g.res.gold = 0; var log_ := []; var t := 0.0; var most: float = 60.0 if r == 1 else 900.0
			while g.state == g.NIGHT and t < most and (g.foes or g.queue): g.step(0.05); t += 0.05; if int(t * 20) % 40 == 0: log_.append([g.foes.size(), snappedf(g.foes.reduce(func(a, f): return a + f.hp, 0.0), 0.1), g.slain, g.through])
			if r != 1: runs.append(log_.hash()); gold.append([g.slain, g.through, g.total, roundi(t)]); ended = ended and g.foes.is_empty() and g.queue.is_empty()
		ok(runs[0] == runs[1], "%s, a whole night twice from the horn, the second time after one that was left at the 60th second: the same %s" % [Kings.ALL[key].name, gold]); ok(ended and gold[0][0] + gold[0][1] == gold[0][2], "it ends, and everybody who came is slain or through"); ok(g.towers.size() == many and g.towers.values().all(func(x): return x.murk == 1.0) and not g.has_meta("twin_fell"), "nothing is left of it on the towers")

## Twenty towers of level 4 of one kind (what stands there by night 19) along his way: how much of him is left at the castle? The same towers against the same health without his trick stand beside it.
const TRY := ["archer", "axes", "ballista", "mangonel", "hammer", "chain_carousel", "giant_slingshot", "swinging_log", "hound_kennels", "watch_post+chain_carousel", "watch_post+swinging_log", "watch_post+axes", "watch_post+ballista", "frost+hammer", "caltrop_barrow+chain_carousel"]          ## a+b: a quarter of the first, the rest of the second
func answers(key: String, n: int) -> void:
	var good := {}; var tried := 0; var broken := []
	for sd in range(int(arg("seed", "1")), int(arg("seed", "1")) + int(arg("runs", "2"))):
		at(sd, n, key)
		for id: String in arg("only", ",".join(TRY)).split(","):
			var left := []
			for plain in [false, true]:
				Kings.clear(g); clear(); g.state = g.BUILD; g.workers = 99; var ways: Array = []; for q: Array in g.run.plan(n).groups: if q.size() > 7: ways.append(g.way(q[4], Data.FOES[q[1]].climb))
				g.res = FREE.duplicate(); g.rank = 4; var many := 0
				var kinds_: PackedStringArray = id.split("+"); for part in kinds_.size(): for w_: Array in ways: many += stand(kinds_[part], w_, maxi(1, roundi(float(arg("many", "20")) * (1.0 if kinds_.size() == 1 else 0.25 if part == 0 else 0.75) / ways.size())))
				for t: Tower in g.towers.values(): t.lvl = int(arg("level", "4")); t.picks = ["a", "a", "a"]; t.aim_cells(g.w)
				come([], false); if plain: for f: Foe in his(): f.trick = ""; f.court.clear()
				var had: int = g.towers.size(); var full: float = 0.0; var hp := {}; var t := 0.0
				while t < 700.0 and (his() or g.queue.size() > 1):
					g.step(0.05); t += 0.05; for f: Foe in his(): if plain and f.trick: f.trick = ""; f.court.clear()
					for f: Foe in his(): hp[f] = [f.hp, f.full]
				for f in hp: full += clampf(hp[f][0] / hp[f][1], 0, 1) if g.through else 0.0
				if g.slain and not g.through or g.run.boss_past.is_empty(): full = 0.0
				else: full = g.run.boss_past.reduce(func(a, x): return a + x, 0.0) / hp.size()
				left.append(roundi(100 * full)); if g.towers.size() != had or g.towers.values().any(func(x): return x.murk != 1.0): broken.append(id)
				if plain: print("     seed %d night %d %-30s x%d: %3d%% of him left at the castle, without his trick %3d%%" % [sd, n, id, many, left[0], left[1]])
			tried += 1; if left[0] == 0: good[id] = good.get(id, 0) + 1
	print("     felled by: ", good); ok(good.size() >= 2 and good.keys().any(func(id): return Array(id.split("+")).all(func(k): return Data.TOWERS[k].get("shared", false))), "%s, night %d: %d of these defences fell him, one of shared towers alone among them" % [Kings.ALL[key].name, n, good.size()]); ok(broken.is_empty(), "every tower stands and works as before %s" % [broken])
## THE RIGHT BUILD PAYS: for the same gold. Each build buys towers of level --level beside his way (a+b: a quarter of the gold for the first; "even:" = as much by the one road as by the other, "uneven:" = three quarters by the first and a quarter by the second, both only where the other twin does not walk: where the roads have become one a tower reaches both and nothing is uneven); the purse grows by a quarter at a time until he falls. fits needs clearly less than wrong, and with the purse that is enough for fits much of him comes through against wrong.
const SUITS := {
	"troll_king": [["kettle", "axes"], ["barrel_ramp", "swinging_log"], ["caltrop_barrow", "spear_thrower"]],
	"iron_king": [["axes+mangonel", "spear_thrower+pikes"], ["axes", "pikes"], ["giant_slingshot", "barrel_ramp"], ["mangonel", "little_trebuchet"]],
	"wyvern_queen": [["axes", "spear_thrower"], ["archer", "mangonel"], ["archer", "swinging_log"]],
	"barrow_king": [["high:axes", "low:axes"], ["giant_slingshot", "swinging_log"]],
	"rat_king": [["caltrop_barrow", "giant_slingshot"], ["little_trebuchet", "spear_thrower"], ["kettle", "axes"]],
	"shadow_king": [["watch_post+axes", "axes"], ["hound_kennels", "chain_carousel"]],
	"twin_ogres": [["even:hammer", "uneven:hammer"], ["hammer", "mangonel"], ["hound_kennels", "axes"]],
	"siege_turtle": [["spear_thrower", "axes"], ["giant_slingshot", "chain_carousel"]],
	"drowned_king": [["giant_slingshot", "axes"], ["chain_carousel", "spear_thrower"], ["harpoon_skiff", "axes"]]}
const PURSE := 300.0
func price(id: String, level: int) -> float:
	var c: Dictionary = Data.TOWERS[id].cost; var k := 1.0; for i in range(2, level + 1): k += Data.LEVELS[i].cost
	return c.get("gold", 0) * k + c.get("wood", 0) + c.get("stone", 0) + c.get("mana", 0)
## [how much of all his health is left at the castle, in hundredths, what was spent]
func match_(build: String, purse: float, level: int) -> Array:
	Kings.clear(g); clear(); g.state = g.BUILD; g.workers = 999; g.res = FREE.duplicate(); g.rank = 4; g.run._plans.clear(); g.run.boss.left = []; var ways: Array = []; for q: Array in g.run.plan(g.day + 1).groups: if q.size() > 7: ways.append(g.way(q[4], Data.FOES[q[1]].climb))
	var how := build.get_slice(":", 0) if ":" in build else ""; if how: build = build.get_slice(":", 1)
	stands = how if how in ["high", "low"] else ""; var share := []; share.resize(ways.size()); share.fill(1.0 / ways.size())
	if how in ["even", "uneven"]:
		var a: Array = ways[0]; var b: Array = ways[1]; ways = [a.filter(func(u): return not b.any(func(v): return Hex.dist(u, v) <= 3)), b.filter(func(u): return not a.any(func(v): return Hex.dist(u, v) <= 3))]; share = [0.5, 0.5] if how == "even" else [0.75, 0.25]
	var ids := build.split("+"); var spent := 0.0
	for i in ids.size(): for w in ways.size(): spent += stand(ids[i], ways[w], maxi(int(i == 0 and ids.size() > 1), int(purse * (1.0 if ids.size() == 1 else 0.25 if i == 0 else 0.75) * share[w] / price(ids[i], level)))) * price(ids[i], level)
	for t: Tower in g.towers.values(): t.lvl = level; t.picks = ["a", "a", "a"].slice(0, level - 1); t.aim_cells(g.w)
	come([], false); var many: int = Kings.ALL[Kings.forced].get("many", 1); var left := 0.0; var t := 0.0; var hp := {}
	while t < 900.0 and (his() or g.queue.size() > 1):
		for f: Foe in his(): hp[f.court.nr] = f.hp / f.full
		g.step(0.05); t += 0.05
		for nr: int in hp.keys(): if not his().any(func(f): return f.court.nr == nr): hp.erase(nr); if g.through > had_: left += last_[nr]
		had_ = g.through; last_ = hp.duplicate()
	if his(): print("     STILL THERE after %d s: %s" % [t, his().map(func(f): return "%d%% at %s, speed %.2f, frozen %.1f" % [100 * f.hp / f.full, f.cell, f.speed, f.frozen])]); left += his().reduce(func(b, f): return b + f.hp / f.full, 0.0)
	had_ = 0; last_ = {}; var of := 100.0 * left / many; if "--tell" in OS.get_cmdline_user_args(): print("     %s %d gold, %d towers, %.0f s, left %d%%, by %s" % [build, spent, g.towers.size(), t, of, g.towers.values().map(func(x): return "%s h%d %d" % [x.id, g.w.h[x.cell], x.dealt])])
	return [0 if Kings.crowd(Kings.forced) and of <= 20.0 else roundi(of), roundi(spent)]
var stands := ""          ## high: only so many levels above his way, low: only below that
var had_ := 0
var last_ := {}
func suits(key: String, n: int, sd: int) -> void:
	at(sd, n, key); var level := int(arg("level", "3")); print("     %s, seed %d, night %d, %d gates, his health %d" % [Kings.ALL[key].name, sd, n, gates(), roundi(g.run.plan(n).groups.filter(func(q): return q.size() > 7).reduce(func(a, q): return a + q[5] * Data.FOES[q[1]].hp, 0.0) * g.run.tough(n))])
	for pair: Array in SUITS[key]:
		if pair[0].begins_with("even:") and gates() < 2: continue
		if pair[1].begins_with("one:") and gates() < 2: continue
		var need := [0.0, 0.0]; var at_ := -1; var wrong := 0
		for k in 2:
			var purse := PURSE
			while purse < 40000.0:
				var o := match_(pair[k], purse, level); if o[0] == 0: need[k] = purse; break
				if o[1] < purse * 0.6 and purse > 3000.0: need[k] = INF; break          # no room for more of them
				purse *= 1.25
			if need[k] == 0.0: need[k] = INF
			if k == 0 and need[0] < INF: wrong = match_(pair[1], need[0], level)[0]
		if pair[0].begins_with("even:") and need[0] == INF: print("     NOT PROVEN HERE: no room for enough of %s where the roads run apart" % pair[0]); continue
		ok(need[0] < INF and need[1] >= need[0] * 1.5 and wrong >= 25, "%s fells him for %s gold; %s needs %s, and for the %s lets %d%% of his health through" % [pair[0], "%d" % need[0] if need[0] < INF else "no", pair[1], "%d" % need[1] if need[1] < INF else "more than there is room for", "%d" % need[0] if need[0] < INF else "same", wrong])

## So many towers of one kind beside this way, from a third of it on, wherever they reach at least two hexagons of it: how many found room?
func stand(id: String, w_: Array, want: int) -> int:
	var near := {}; for u: Vector2i in w_.slice(w_.size() / 3): for q: Array in Hex.near(u.x & 1, 3): near[u + q[1]] = true
	var l: Array = near.keys().filter(func(v): return g.w.h.has(v) and g.w.why_here(id, v) == "" and (stands == "" or (stands == "high") == (g.w.h[v] - w_.filter(func(u): return Hex.dist(u, v) <= 2).reduce(func(a, u): return maxi(a, g.w.h[u]), -9) >= Tower.DROP))); l.sort(); var here := 0
	for j in l.size():
		if here >= want: break
		var v: Vector2i = l[(j * 7919 + 13) % l.size()]; var best := -1; var most := 1
		for turned in 6:
			if g.why_not(id, v, turned) != "": continue
			var tw := Tower.new(); g.add_child(tw); tw.setup(id, v, g.w, turned); var c: int = w_.filter(func(u): return tw.cells.has(u)).size(); if c > most: most = c; best = turned
			tw.free()
		if best >= 0: g.put_tower(id, v, true, best); here += 1
	return here
