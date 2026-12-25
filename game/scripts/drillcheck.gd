extends "res://scripts/blowcheck.gd"
## The Drill Ring and its soldiers (Drill), rule by rule, without a window: tools/drill.sh
const ID := "drill_ring"
func go() -> void:
	g = get_parent(); await frames(3); g.hud.begin(); g.begin_day(false); await frames(5); g.set_process(false); loud(false)
	places(); new_land(); out_and_up(); holds(); falls(); picks_(); odd_ones(); mornings(); await same_blows(); await cost()
	print("DRILL failures: ", bad); get_tree().quit(mini(bad, 1))
## New land that leads their road past the ring says so in the morning, as an order does; who stood idle before is not told of again.
func new_land() -> void:
	clear(); var at := ground(ID, 0.62, true); g.state = g.BUILD; g.rank = 4; g.workers = 9; for k in g.res: g.res[k] = 9999
	loud(true); g.use(ID, at[0], at[1]); g.catch_up(); var t_: Tower = g.towers[at[0]]; var p := Grow.Piece.new(); var side: int = t_.side; g.idle_was = g.for_nothing(); var calm: int = g.idle_was.size()
	t_.side = (side + 3) % 6; t_.aim_cells(g.w); g.hud.big_sub.text = ""; g.land_told(p); g.catch_up(); var told: String = g.hud.big_sub.text; g.idle_was = g.for_nothing(); g.hud.big_sub.text = ""; g.land_told(p); g.catch_up(); var again: String = g.hud.big_sub.text
	ok(calm == 0 and "no road at its front" in told and not "no road at its front" in again, "new land takes its road: '%s', and only once" % told); t_.side = side; loud(false); clear()
func pass_(secs: float, each := Callable()) -> void:
	for i in roundi(secs * 20): g.step(0.05); if each.is_valid(): each.call()
func at_road() -> int: return road.find(Drill.front(t.cells))
## One who walks towards the tower, so many hexagons before its front. hp: so many times his own health.
func comer(kind: String, before: int, hp := 100.0) -> Foe: var f := one(kind, maxi(0, at_road() - before), 0.5, hp); f.frozen = 0.0; f.lane = 0.0; f.haste = PackedFloat32Array(); return f
func camp(picks := []) -> void: stand(ID, picks); Drill.clear(g)
func places() -> void:
	for v: Vector2i in [Vector2i(16, 16), Vector2i(17, 16)]: for k in 6:
		var on := Hex.stand("ring", v, k); var want := Hex.unaxial(Hex.axial(v) + Hex.spin(Vector2i(1, -2), k)); var c := Tower.cells_for(Glyph.flat(), ID, Hex.stand("ring", Vector2i(v.x & 1, 0), k), k, 1)
		if c.size() != 1 or Drill.front(c) != Hex.unaxial(Hex.axial(Vector2i(v.x & 1, 0)) + Hex.spin(Vector2i(1, -2), k)) or on.has(want): ok(false, "turn %d: its front is one hexagon, the one before the arch: %s" % [k, c.keys()])
	clear(); var at := ground(ID, 0.62, true); g.state = g.BUILD; g.rank = 4; g.workers = 9; for k in g.res: g.res[k] = 9999
	var good := range(6).filter(func(k): return g.why_not(ID, at[0], k) == ""); ok(at[1] in good, "it may stand with its front on their road"); var other := range(6).filter(func(k): return g.why_not(ID, at[0], k) == Game_WHY)
	ok(not other.is_empty() and not other.has(at[1]), "not with its front elsewhere: '%s'" % Game_WHY); if other: g.why = g.why_not(ID, at[0], other[0]); ok(g.turns_help(ID, [at[0]]) and g.red.size() == 5, "then R helps, and all its ground is red"); g.why = ""
	ok(g.use(ID, at[0], at[1]) and g.towers[at[0]].cells.size() == 1, "it is built"); g.w.clear(g.towers[at[0]].foot); clear()
	# another tower on the hexagon before its arch sends them round: that has to be said, once, and its window says it as long as it lasts
	road = g.way(0); var spot := []; for r in road.slice(4, -6):
		if spot or g.why_not("archer", r) != "": continue
		for q: Array in Hex.near(r.x & 1, 3): for k in 6:
			var on := Hex.stand("ring", r + q[1], k); if spot or on.has(r) or not on.all(func(u): return g.w.h.has(u)): continue
			if Drill.front(Tower.cells_for(g.w, ID, on, k, 1)) == r and g.why_not(ID, r + q[1], k) == "": spot = [r + q[1], k, r]
	ok(not spot.is_empty(), "a place where they can be sent round"); if spot.is_empty(): return
	loud(true); g.use(ID, spot[0], spot[1]); g.catch_up(); g.hud.big_sub.text = ""; g.pick(spot[0]); var calm_ := window(); g.use("archer", spot[2]); g.catch_up(); var told: String = g.hud.big_sub.text; g.pick(spot[0]); var now_ := window(); g.hud.big_sub.text = ""; g.remove(spot[2]); g.catch_up(); g.pick(spot[0])
	ok(told == Data.TOWERS[ID].name + ": no road at its front" and "No road at its front" in now_ and not "No road at its front" in calm_ + window() and g.hud.big_sub.text == "", "their road goes elsewhere: '%s', and in its window; with the road back nobody speaks of it" % told); g.pick(g.NOWHERE); loud(false); clear()
const Game_WHY := "Front must be on their road"
func out_and_up() -> void:
	camp(); pass_(3.0); ok(g.men.is_empty(), "nobody comes: nobody is called out"); var k := at_road(); var f := comer("orc", 14, 1e6); f.speed = 0.0
	pass_(0.2); f.dead = true; g.foes.erase(f); f.queue_free(); pass_(1.0); f = comer("orc", 14, 1e6); f.speed = 0.0; pass_(1.2); ok(g.men.size() == 4, "whoever falls under the drum costs them no squad: the next one meets them at once"); Drill.clear(g)
	pass_(0.5); ok(g.men.is_empty(), "first the drum"); pass_(0.2); ok(g.men.size() == 4, "then %d soldiers" % g.men.size()); pass_(1.6); ok(g.men.all(func(m): return m.out >= 1.0), "all of them on the road")
	var was: Array = g.men.map(func(m): return m.x); pass_(1.0); ok(range(4).all(func(i): return g.men[i].x < was[i]), "up the road, towards the enemies"); pass_(12.0); var far: float = g.men.map(func(m): return m.x).min()
	ok(far >= k - Drill.LEASH and far < k - Drill.LEASH + 1.0, "%.1f hexagons from the arch they stop" % (k + 0.5 - far)); ok(g.men.all(func(m): return m.x == m.stop) and g.men.size() == 4, "and wait there, four of them, no more"); ok(Drill.holds(g, ID, t.foot, t.side) == Drill.post(g, t).size() and Drill.post(g, t).size() == Drill.LEASH + 1, "as many hexagons as the hint says")
	var spots := {}; for m in g.men: spots[Vector2i(m.at.x * 8, m.at.z * 8)] = true
	ok(spots.size() == 4, "not one inside the other")
func holds() -> void:
	camp(); var k := at_road(); var f := comer("orc", 7, 1e6); pass_(9.0); ok(f.held() and f.i < k, "an orc is stopped %d hexagons before the arch" % (k - f.i)); var x := f.i + f.s; pass_(2.0); ok(f.i + f.s == x and lost(f) > 0.0, "he stands and is struck: %.0f" % lost(f)); ok(is_equal_approx(t.dealt, lost(f)), "it counts for the tower: %.0f" % t.dealt)
	ok(g.men.filter(func(m): return m.foe == f).size() == Drill.CROWD, "three at one orc, the fourth stays free")
	camp(); var l := []; for i in 12: l.append(comer("goblin", 6, 1e6)); l[-1].s = 0.04 * i
	var held := 0; for i in 240: g.step(0.05); held = maxi(held, l.filter(func(q): return q.duel != null and q.held()).size())
	ok(held == 4, "twelve goblins: each soldier holds one, %d in all" % held); ok(l.any(func(q): return q.i > k), "the others run by")
	camp(); f = comer("orc", 6, 1e6); var back := false; var most := 0.0; for i in 200: g.step(0.05); most = maxf(most, f.i + f.s); back = back or f.i + f.s < most - 0.4
	ok(back, "the charge shoves the first one back"); camp(); f = comer("troll", 6, 1e6); back = false; most = 0.0; for i in 200: g.step(0.05); most = maxf(most, f.i + f.s); back = back or f.i + f.s < most - 0.1
	ok(not back, "not a troll"); camp(); f = comer("orc", 6, 1e6); f.tag = "boss"; back = false; most = 0.0; for i in 200: g.step(0.05); most = maxf(most, f.i + f.s); back = back or f.i + f.s < most - 0.1
	ok(not back, "nor a king")
	camp(); f = comer("wolf_rider", 7, 1e6); pass_(9.0); var to: Vector3 = g.will_be(f, 1.75); var off := Vector2(to.x - f.at.x, to.z - f.at.z).length(); ok(f.held() and off < 0.1, "whoever is held stays there: a stone is thrown at him, not %.1f beyond him" % off)
func falls() -> void:
	camp(); var slain := 0; var gone := 0; var seen := {}
	for i in 60 * 20:
		if i % 240 == 0: for k in 9: comer("orc", 5 + k % 3, 1.3)
		var n: int = g.foes.size(); g.step(0.05); slain += maxi(0, n - g.foes.size()); for m in g.men: seen[m.get_instance_id()] = true
	gone = seen.size() - g.men.size(); ok(gone > 0, "in a minute of orcs %d orcs fall and %d soldiers" % [slain, gone]); ok(slain > gone * 2, "each takes a few of them along first")
	camp(); var f := comer("juggernaut", 7, 1e9); var fell := -1.0; var back := -1.0; var night_ := 0.0
	for i in 40 * 20:
		g.step(0.05); night_ += 0.05; var n := Drill.men_of(g, t); if fell < 0.0 and n == 3 and t.cool > 7.0: fell = night_
		elif fell > 0.0 and back < 0.0 and night_ - fell > 7.0 and t.wind > 0.0: back = night_
	ok(fell > 0.0 and near_(back - fell, 9.0, 0.2), "the drum calls the next ones %.1f s after the first has fallen" % (back - fell)); f.hp = 0.0
func picks_() -> void:
	camp(); var bare := [t.health(), t.dmg(), t.again(), t.many()]; camp(["a"]); comer("orc", 14, 1e6).speed = 0.0; pass_(2.0); ok(g.men.size() == bare[3] + 1, "Fifth Man: %d soldiers" % g.men.size())
	learn(t, ["b"]); var b := t.again(); learn(t, ["a"]); ok(near_(b / t.again(), 0.7), "Quick Drums: %.1f s instead of %.1f" % [b, t.again()])
	learn(t, ["a", "b"]); b = t.health(); var weak := t.dmg(); learn(t, ["a", "a"]); ok(near_(t.health() / b, 1.5) and near_(weak / t.dmg(), 1.4), "Shield Wall: health %.0f instead of %.0f; Long Spears: %.0f damage instead of %.0f" % [t.health(), b, weak, t.dmg()])
	learn(t, ["a", "b"]); var f := foe("ironclad", 1e6); ok(near_(hit(f), 10.0), "they break armor"); learn(t, ["a", "a"]); f = foe("ironclad", 1e6); ok(near_(hit(f), 3.5), "the others do not")
	var ways := []; for p in [["a", "a", "a"], ["a", "a", "b"]]: camp(p); comer("orc", 14, 1e6).speed = 0.0; pass_(2.6); ways.append(g.men[0].from - g.men[0].x)
	ok(ways[0] > ways[1] * 1.3, "War Horn: %.1f hexagons in the time the others walk %.1f" % ways)
	camp(["a", "a", "a"]); f = comer("troll", 7, 1e6); var top := 0.0; for i in 240: g.step(0.05); top = maxf(top, f.frozen)
	ok(top > 0.8, "and the first they meet staggers for %.1f s" % top)
	var mended := []; for p in ["a", "b"]: camp(["a", "a", p]); comer("orc", 14, 1e6).speed = 0.0; pass_(10.0); g.men[0].hp = 10.0; pass_(3.0); mended.append(g.men[0].hp - 10.0)
	ok(mended[0] == 0.0 and near_(mended[1], g.men[0].full * 0.24, 2.0), "Field Healer: %.0f health in 3 s, without him %.0f" % [mended[1], mended[0]]); comer("orc", 14, 1e6); g.foes[-1].i = int(g.men[0].x) - 2; g.foes[-1].speed = 0.0; g.foes[-1].cell = road[g.foes[-1].i]; g.foes[-1].place(g); var was: float = g.men[0].hp; pass_(1.0); ok(g.men[0].hp <= was, "not while an enemy is near")
func odd_ones() -> void:
	camp(); var k := at_road(); var h := up("harpy", road[k - 3]); var o := comer("orc", 13, 1e6); o.speed = 0.0; pass_(10.0); ok(h.duel == null and lost(h) == 0.0, "who flies is never met"); h.dead = true
	camp(); var s := comer("sneak", 8, 1e6); s.lane = 0.0; pass_(0.1); ok(s.hidden, "a sneak comes unseen"); var bumped := false; for i in 200: g.step(0.05); bumped = bumped or s.duel != null and not s.hidden
	ok(bumped, "whoever bumps into him shows him to all"); camp(); var a := comer("ironclad", 6, 1e6); pass_(8.0); var n := lost(a) / (49.0 * Data.ARMOR) * 49.0 / t.dmg(); ok(n > 0.5 and near_(n, roundf(n), 0.02), "armor leaves a third of their blows: %.0f" % lost(a))
	camp(); a = comer("orc", 6, 1e6); a.shield = 2; pass_(9.0); ok(a.shield == 0 and lost(a) > 0.0, "a shield stops as many as it does of others"); var m: Drill.Man = g.men[0]; Drill.clear(g, t); pass_(0.5); ok(g.men.is_empty() and a.duel == null, "taken down: its soldiers are gone, the orc walks on"); m = null
	for step_ in [1.0 / 60, 1.0 / 15, 0.1]:          # at one, two and three times the speed, and as the bots play
		camp(); a = comer("wolf_rider", 6, 1e6); for i in roundi(8.0 / step_): g.step(step_)
		ok(a.i < k and a.held(), "steps of %.3f s: a wolf rider does not slip through" % step_)
	camp(); for i in 3: comer("lich", 7, 1e9)
	var stuck := 0; pass_(40.0); for q in g.foes: stuck += int(q.i > k)
	ok(stuck > 0, "three liches break through")
func up(kind: String, v: Vector2i, hp := 100.0) -> Foe:
	var f := Foe.new(); g.add_child(f); var way: Array[Vector2i] = [v, v]; f.setup(kind, way, hp); f.lane = 0.0; f.frozen = 1e9; f.reels = true; f.place(g); g.foes.append(f); return f
func mornings() -> void:
	loud(true); camp(["a"]); var f := comer("orc", 9, 1e6); pass_(9.0); var n: int = g.men.size(); ok(n == 5 and f.held(), "five are out"); Drill.go_home(g); ok(g.men.is_empty() and g.homing.size() == n and f.duel == null, "at dawn they turn round")
	for i in 300: for m in g.homing: if is_instance_valid(m) and not m.is_queued_for_deletion(): m._process(0.05)
	ok(g.homing.all(func(m): return not is_instance_valid(m) or m.is_queued_for_deletion()), "and are all gone 15 s later"); Drill.clear(g); ok(g.homing.is_empty(), "nobody is remembered")
	camp(); comer("orc", 9, 1e6); pass_(9.0); Drill.go_home(g); Drill.clear(g, t); ok(g.homing.is_empty(), "nor when the tower is taken down while they walk"); loud(false)
	camp(); comer("orc", 9, 1e6); pass_(5.0); g.queue.clear(); for q in g.foes: q.queue_free()
	g.foes.clear(); var d: int = g.day; g.w.build(t.foot) if not g.w.occ.has(t.cell) else null; g.step(0.05); ok(g.state != g.NIGHT and g.day == d + 1 and g.men.is_empty(), "the last enemy falls: the night ends and nobody is out"); g.state = g.BUILD
	var b := StreamPeerBuffer.new(); b.put_var(g.save()); b.seek(0); g.restore(b.get_var()); ok(g.men.is_empty() and g.towers.values().any(func(x): return x.id == ID), "the kept morning has the tower and no soldiers"); g.day = d
## The same night with and without effects, for the plain tower and both rows of picks.
func same_blows() -> void:
	for p: Array in [[], ["a", "a", "a"], ["b", "b", "b"]]:
		var got := []
		for mute: bool in [true, false, true]:
			loud(not mute); camp(p); seed(7); for i in 14: var f := comer(["goblin", "orc", "wolf_rider", "orc", "ironclad"][i % 5], 5 + i % 7, 260.0); f.lane = -0.25 + 0.04 * i
			for i in 30 * 20: g.step(0.05)
			got.append([t.dealt, g.men.map(func(m): return snappedf(m.x, 0.0001)), g.foes.size()]); await frames(1)
		ok(got[0] == got[1] and got[1] == got[2] and got[0][0] > 0.0, "%s: %.2f damage with effects, %.2f without, the same men in the same places" % [p, got[1][0], got[0][0]])
	loud(true); camp(); comer("orc", 9); pass_(3.0); clear(); Drill.clear(g); await frames(260); var left: Array = rest_(); ok(left.is_empty() and g.men.is_empty() and g.homing.is_empty(), "nothing is left over: %s" % [left.map(func(q): return q.get_class())])
## Four of them with twenty soldiers and a full road: what that costs a frame.
func cost() -> void:
	for with in [false, true]:
		clear(); await frames(2); var n := 0; seed(4); road = g.way(0)
		for f in [0.35, 0.5, 0.65, 0.8]: var at := ground(ID, f); if at and range(5).all(func(i): return not g.w.occ.has(Hex.stand("ring", at[0], at[1])[i])): t = raise(ID, at); learn(t, ["a"]); n += 1
		fight(); Drill.clear(g); for i in 100: var f := one(["goblin", "orc"][i % 2], 2 + (i * 7) % (road.size() - 6), 0.5, 1e6); f.frozen = 0.0
		if not with: for x: Tower in g.towers.values(): x.cool = 1e9
		var all := []; var own := []
		for i in 400: await frames(1); var c := Time.get_ticks_usec(); g.step(1.0 / 60); all.append(Time.get_ticks_usec() - c); c = Time.get_ticks_usec(); g.draw_bars(); own.append(Time.get_ticks_usec() - c)
		all.sort(); own.sort(); print("     %d Drill Rings, %d soldiers, %d enemies: a step takes %d us in the middle, 19 of 20 under %d, the bars %d" % [n, g.men.size(), g.foes.size(), all[200], all[380], own[200]]); if with: ok(g.men.size() >= 10 and all[200] - spent < 1500, "they cost %d us a frame" % (all[200] - spent))
		spent = all[200]
	clear(); Drill.clear(g)
var spent := 0
