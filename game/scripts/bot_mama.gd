extends "res://scripts/bot_mind.gd"
## MAMA: the owner after a few evenings (tools/match.py). About a tower a day and one of them made better, farms first, something put by, the castle raised a day or two after one can. She reads tonight's faces and wants an answer to each, turns a tower in the hand until much of the road lights up, and takes different kinds.
## She does not reckon: no prices against harm, no thought for the day after tomorrow but the boss, whose panel she reads on the evening he comes and the one before.
var put_by := 0.0
var missing := {}          ## what she could not pay lately: that is built next
func pick(t: Tower) -> String:
	var need := tonight()
	for p: String in Ups.PICKS: for k: String in Choices.row(t, p).get("does", {}).get("can", []): if need.get(k, 0.0) > 0.08 and answers(k).size() < 2: return p          # it says "Breaks armor", and tonight wears armor
	var bold := func(p: String) -> float: var d: Dictionary = Choices.row(t, p).get("does", {}); return d.get("dmg", 1.0) / d.get("wait", 1.0) + 0.2 * d.get("many", 0) + 0.1 * d.get("range", 0)
	return "b" if bold.call("b") > bold.call("a") else "a"
func morning() -> void:
	owed(); if not ally_told(): choose_ally()
	settle_house(); choose_decree(); see(5); put_by = minf(50.0 + 12.0 * g.day, 300.0)
	if g.day == 0: place_one(mix())
	economy(); castle(); wager()
	for k: String in ["air", "sight", "armor", "water"]: answer(k)
	sky(); boss()
	var orders: int = 5 + g.day / 6
	while orders > 0 and g.workers > 0:
		orders -= 1; var few: bool = g.towers.size() < 2.5 + 0.75 * g.day; var l := payable_steps().filter(func(t): return keeps(g.up_cost(t)) and fights(t.id)); var did := false
		if few or l.is_empty(): did = place_one(mix())
		if not did and l: l.sort_custom(func(x, y): return x.dealt / (1.0 + x.lvl) > y.dealt / (1.0 + y.lvl)); did = better(l[0])          # the board of the night says who does the work
		if not did and g.res.gold > g.deal_price() + 250 and missing: did = buy(missing.keys()[0])
		if not did: break
	house(); learn()
func keeps(c: Dictionary) -> bool: return g.res.gold - c.get("gold", 0) >= put_by
## A farm a day until there are enough, then what has been missing; two works a day at most, and none on the last days.
func economy() -> void:
	if g.day >= g.nights() - 2: return
	var made := 0; var farms: int = mini(1 + g.day, 4) if not g.run.long else mini(1 + (g.day if g.day < 4 else 3 + g.day / 4), g.rules().farms[mini(Long.chapter(g.day + 1), 4)])
	var row := [["farm", farms], ["lumber_camp", 1 + g.day / 6 if g.day > 0 else 0], ["mine", 1 + g.day / 4 if g.day > 1 else 0], ["mana_well", 1 + g.day / 8 if g.day > 2 else 0]]
	for k: String in missing: var w: String = {"wood": "lumber_camp", "stone": "mine", "mana": "mana_well"}.get(k, ""); if w and g.res[k] < 80: row.push_front([w, works(w) + 1])
	for q: Array in row:
		if made >= 2 or g.workers < 2: break
		if q[0] != "farm" and g.res[{"lumber_camp": "wood", "mine": "stone", "mana_well": "mana"}[q[0]]] > 350: continue
		if works(q[0]) < q[1] and build(q[0], b.spot_for(q[0])): made += 1
	missing = {}
## The next rank a day or two after it can be had. Has she most of it together, she waits for the rest.
func castle() -> void:
	var c: Dictionary = g.rank_cost(); if c.is_empty() or g.workers < 1: return
	var due: int = maxi([0, 0, 2, 5, 8][g.rank + 1], g.rank_day() + 1); if g.day < due: return
	for k: String in ["stone", "wood", "mana"]: if g.res[k] < c.get(k, 0): missing[k] = 1; if g.res.gold > c.gold + g.deal_price() + 40: buy(k)
	if g.short_of(c) == "": g.raise_rank()
	elif g.res.gold > 0.6 * c.gold: put_by = maxf(put_by, minf(c.gold, g.res.gold * 0.7))
func share(k: String) -> float:
	var all := 0.0; var fit := 0.0; for t: Tower in g.towers.values(): var n: float = b.in_it(t); all += n; if t.knows.has(k): fit += n
	return fit / maxf(all, 1.0)
## Tonight's faces: whoever flies, hides or wears armor wants a tower that can.
func answer(k: String) -> void:
	var need: float = tonight()[k]; if need < 0.08 or share(k) >= 0.7 * need or g.workers <= 0: return
	var l := menu().filter(func(id): return Traits.answers(id, k) and fights(id) or k == "sight" and Traits.answers(id, k)); place_one(cheap_first(l))
## The dotted lines over the land: one that no tower of hers reaches gets one, if she looks up (three mornings of four).
func sky() -> void:
	if rng.randf() > 0.75: return
	for line: Dictionary in lines():
		if g.workers <= 0 or g.towers.values().any(func(t): return t.knows.has("air") and t.cells.keys().any(func(v): return line.has(v))): continue
		place_one(cheap_first(menu().filter(func(id): return Traits.answers(id, "air") and fights(id))), line)
## The panel says what he is weak to; she builds one or two of that, no more.
func boss() -> void:
	var weak: String = b.weak_now(); if weak == "" or b.ready_for(weak) > 0.25 or g.workers <= 0: return
	var had := place_one(cheap_first(menu().filter(func(id): return Kings.is_so(weak, id) and fights(id))))
	var l := payable_steps().filter(func(t): return Kings.is_so(weak, t.id)); if not had and l: better(l[0])
func cheap_first(l: Array) -> Array: l.sort_custom(func(x, y): return gold(x) * (1 + have(x)) < gold(y) * (1 + have(y))); return l
## A bit of everything: the best tier that is open first, of that whatever she has least of; mostly weapons, now and then something that helps.
func mix() -> Array:
	var l := menu().filter(func(id): return fights(id) or g.day > 3 and have(id) == 0 and rng.randf() < 0.12); var at := {}; for id: String in l: at[id] = 1.6 * have(id) - 0.8 * Data.tier(id) + 1.5 * rng.randf()
	l.sort_custom(func(x, y): return at[x] < at[y]); return l
## The first of these she can pay, on the best of the places she tries.
func place_one(l: Array, on := {}) -> bool:
	if g.workers <= 0: return false
	for id: String in l.slice(0, 6):
		var c: Dictionary = g.cost_of(id)
		if not can_pay(id): for k: String in ["wood", "stone", "mana"]: if c.get(k, 0) > g.res[k]: missing[k] = missing.get(k, 0) + 1
		if not can_pay(id) or not keeps(c) and g.day > 0 and on.is_empty(): continue
		var at := try_places(id, on); if at and build(id, at[0], at[1]): return true
	return false
## She holds it over some forty places on the front that has least so far, turns it, and counts what lights up. A step of height is worth a little to her.
func try_places(id: String, on := {}) -> Array:
	var road: Dictionary = on if on else thin_front(); var near := {}; var r := mini(Tower.reach_of(id), 4)
	for v: Vector2i in road: for q: Array in Hex.near(v.x & 1, r): var u: Vector2i = v + q[1]; if not near.has(u) and g.w.h.has(u) and not g.w.occ.has(u): near[u] = true
	var l := near.keys(); if l.is_empty(): return []
	var top := []; var most := 0.0; var all: Dictionary = road if on else b._on
	for i in 45:
		var v: Vector2i = l[rng.randi() % l.size()]; if g.w.why_here(id, v) != "": continue
		for t in ([0] if size_of(id).size() == 1 and Data.TOWERS[id].arc >= 360 and not Data.TOWERS[id].has("sees") else range(6)):
			var n := 0.0; if Data.TOWERS[id].range > 0: for u: Vector2i in lit(id, v, t): if all.has(u): n += 1.0
			n = 1.0 if Data.TOWERS[id].range == 0 else n * (1.0 + 0.06 * maxi(g.w.h[v], 0)); if n > most and g.why_not(id, v, t) == "": most = n; top = [v, t]
	return top
## The road of the gate on which the least gold stands guard.
func thin_front() -> Dictionary:
	var top := {}; var least := INF
	for i in g.w.land.spawn.size():
		var r := {}; for v in g.way(i): r[v] = true
		var n: float = g.towers.values().reduce(func(a, t): return a + (b.in_it(t) if t.cells.keys().any(func(v): return r.has(v)) else 0.0), 0.0); if n < least: least = n; top = r
	return top
func choose_ally() -> void:
	var n: Array = g.run.calls.map(func(x): return Alliance.answers(g, x.who, g.run.foretell(1)).size() + 0.5 * rng.randf()); g.run.ally(n.find(n.max()))
func choose_decree() -> void:
	if g.run.asked.is_empty(): return
	var n: Array = g.run.asked.map(func(k): return g.towers.values().filter(func(t): return Tower.touches(Data.DECREES[k], t.id, g.w.h[t.cell])).size() + (1.5 if Data.DECREES[k].has("gains") else 0.0)); g.run.enact(g.run.asked[n.find(n.max())])
## Only on a morning after a clean night with a whole castle.
func wager() -> void:
	var w := Wager.now(g.run); if w.is_empty() or w.on: return
	b.chosen.offered = b.chosen.get("offered", 0) + 1; if g.hp >= 85.0 and g.night_lost <= 0.0: b.chosen.taken = b.chosen.get("taken", 0) + 1; Wager.press(g)
func house() -> void:
	for a: Dictionary in Commanders.allies: var h := Alliance.house(g, a.who); if h and h.lvl < g.rank and Alliance.why_not_raise(g, h) == "" and keeps(Alliance.price(h.lvl + 1, g.rules().get("ranks", Data.RANKS))): Alliance.raise(g, h)
## A skill when there is gold over, the cheapest that lies open.
func learn() -> void:
	if g.day < 2: return
	var l := Skills.can_learn(g).filter(func(id): return g.res.gold - Commanders.skill(g.commander, id).cost.gold >= put_by); if l.is_empty(): return
	l.sort_custom(func(x, y): return Commanders.skill(g.commander, x).cost.gold < Commanders.skill(g.commander, y).cost.gold); Skills.learn(g, l[0])
## Every few seconds a look: whoever strikes most tonight gets the gold of the fallen, but not what the castle needs in the morning.
func night() -> void:
	if rng.randf() > 0.12: return
	var c: Dictionary = g.rank_cost(); var keep: float = c.gold * 0.6 if c and g.day + 1 >= maxi([0, 0, 2, 5, 8][g.rank + 1], g.rank_day() + 1) else 40.0
	var l := payable_steps().filter(func(t): return fights(t.id) and g.res.gold - g.up_cost(t).gold >= keep); if l.is_empty(): return
	l.sort_custom(func(x, y): return x.dealt - x.get_meta("horn", 0.0) > y.dealt - y.get_meta("horn", 0.0)); better(l[0], true)
## New land: what she is short of, rather no second gate, and she likes some better than others.
func land() -> Array:
	var gr: Grow = g.run.grow; var off := Array(gr.offers()); if off.is_empty(): return ["", 0, 0, 0]
	if gr is Roads3 and rng.randf() < 0.7: return gr.aim(rng.randf() < 0.4)
	var top := []; var most := -INF
	for c: String in off: var at: Array = gr.places(c)[0]; var d := gr.describe(c, at[0], at[1], at[2]); var s: float = b.in_need(d) - 1.0 * d.fronts_added + (1.5 if d.role in ["join", "bend"] else 0.0) + 0.05 * d.room3 + rng.randf(); if s > most: most = s; top = [c] + at
	return top
