extends "res://scripts/bot_papa.gd"
## GOLDILOCKS (--skill=master): the player who hardly ever loses. Papa's way of reckoning, and what he lacks: her gold is never idle, she has every farm that pays, she raises few towers as high as they go on the best places, keeps a second line, covers every flight line with something to spare, and has the answer to the boss two days before he comes.
## She sees what a player sees, no more. Goods and luck are those of everybody else.
func enough() -> float: return lerpf(2.4, 1.1, minf(g.day / 6.0, 1.0))
func depth() -> float: return 1.0 if g.day < 3 else 1.7
func crowded() -> bool: return g.towers.size() >= 5 + g.day * 0.62
## Enough stand: from now on she raises them, and goes to the trader for what a step still lacks. Only what is left at the very end may be one more tower (loose).
func full() -> bool: return crowded() and not loose and g.towers.values().any(func(t): return fights(t.id) and not b.cools(t.id) and t.lvl < g.best_level())
var loose := false
## A mix answers more than ten of the same, and what a tower only seems to do she has learnt by playing: the horn drives them back but slays few.
const FEW := {"conch_horn": 1}
func menu() -> Array: return super().filter(func(id): return have(id) < FEW.get(id, 3 + g.day / 8) and (g.day > 1 or not FEW.has(id)))
var _seen := -1               ## towers on the day the places were looked at last
func think_again() -> void:          # the lines anew every time, all places only after something new stands
	g.rethought(); if g.towers.size() == _seen: b._ons = {}; b._on = b.road(); return
	_seen = g.towers.size(); survey()
func morning() -> void:
	_seen = -1; loose = false; owed(); if not ally_told(): choose_ally()
	settle_house(); choose_decree(); hold = 0.0; think_of(); survey(); wager()
	if g.day == 0: one()
	mend(enough(), 8); economy(); castle(); second_line(); mend(enough() + 0.8, 6)
	b.study("good", true); house()
	var next: Dictionary = g.rank_cost(); if g.day + 1 == due() and thin >= enough() * 0.8: hold = maxf(0.0, next.gold - income("gold") * 0.9)
	invest(); b.study("good", false); spend_rest()
## Until every worker and every coin has found its place; for what is short of wood, stone or mana she goes to the trader.
func invest() -> void:
	for i in 40:
		var n: int = g.towers.size()
		if not one() and not trade_for_it() and not trade_for_step(): return
		if g.towers.size() > n and i % 3 == 0 or i == 8: think_again()
## The best step of all lacks only goods: she buys them.
func trade_for_step() -> bool:
	var top: Tower = null; var most := 0.0
	for t: Tower in g.towers.values():
		if t.lvl >= g.best_level() or not fights(t.id) or b.cools(t.id) or Alliance.is_seat(t.id): continue
		var c: Dictionary = g.up_cost(t); var d: Dictionary = g.deals_for(c); if d.is_empty() or d.gold > c.gold * 0.6 or g.res.gold - hold < d.gold + c.gold: continue
		var s: float = t.dealt / (1.0 + c.gold); if s >= most: most = s; top = t
	if top == null or g.workers <= 0: return false
	for k: String in g.deals_for(g.up_cost(top))["for"]: buy(k)
	return better(top)
## More hands if gold is left and none is free.
func spend_rest() -> void:
	for i in 12:
		if g.workers <= 0 and (not g.can_hire() or g.res.gold - hold < Data.HIRE[0] + Data.HIRE[1] * g.hired + 300 or not hire()): return
		if one() or trade_for_step(): continue
		if loose: return
		loose = true; think_of(); survey()
## Something that reaches the last bend of every road, and something for the sky there, before the big nights begin.
func second_line() -> void:
	if g.day < 4 or thin < enough() * 0.6: return
	for i in g.w.land.spawn.size():
		var r: Array = g.way(i); var last := {}; for v in r.slice(-14, -2): last[v] = 1.0
		var stand: Array = g.towers.values().filter(func(t): return fights(t.id) and t.cells.keys().any(func(v): return last.has(v))); if stand.size() >= 1 + g.day / 8: continue
		var was: Array = line; line = [[g.day > 6 and not stand.any(func(t): return t.knows.has("air")), false, false], last, 0.2, {}, false]; close_line(); line = was; think_again(); return
## Every farm that is allowed, as soon as the night is held: with forty days to go each pays many times over.
func economy() -> void:
	var left: int = g.nights() - 1 - g.day; if left < 2: return
	var most := 4 if g.day < 8 else 5
	while g.run.long and most > 0 and g.workers > 1 and (thin >= enough() * 0.75 or g.day < 2 and g.towers.size() > 1) and not g.farms_full():
		var v: Vector2i = b.spot_for("farm"); if v == NONE: break
		var c: Dictionary = g.cost_of("farm"); if (c.gold + c.get("wood", 0) * 1.5) / g.brings("farm", v).gold > minf(left * 0.5, 14.0) or not build("farm", v): break
		most -= 1
	for k: String in ["lumber_camp", "mine", "mana_well"]:
		if g.workers < 2 or g.day < (1 if k == "lumber_camp" else 4) or thin < enough() * 0.75: continue
		var what: String = GOOD_OF[k]; if g.res[what] < plan.get(what, 0.0) + 60.0 and income(what) < flow.get(what, 0.0) * 1.4 and works(k) < 3 + g.day / 2: build(k, b.spot_for(k))
	super()
## By night every second, where they are now.
func night() -> void: beat += 2; super()
