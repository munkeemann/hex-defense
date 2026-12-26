extends "res://scripts/bot_mind.gd"
## PAPA: a tower defense veteran. Every morning he reckons line by line (each gate, each kind of walker, flyer, swimmer) whether what stands there is enough for tonight, and for the boss of the next two nights. What is thin is mended first; if all is safe the money goes where it pays back: works, the next rank, skills. He builds few towers and raises them high, where roads meet, on high ground, over each other's slows, and keeps something near the castle for whoever slips through.
## He reckons with what the panels show (health, numbers, roads, reach); what a tower without plain numbers does he has learnt by playing (worth in its row).
const LONGEST := 47.0          ## seconds a crowd takes to walk past (Bot.busy reckons with the same)
## A line held so many times over holds, by experience. The first days want more: few towers, and each strikes one of a horde at a time.
func enough() -> float: return lerpf(2.2, 0.8, minf(g.day / 6.0, 1.0))
const GOOD_OF := {"lumber_camp": "wood", "mine": "stone", "mana_well": "mana"}
var ids: Array = []            ## whom he thinks of today
var hold := 0.0                ## gold he does not touch today: for the castle
var plan := {}                 ## what the next things he wants will ask of each store
var flow := {}                 ## and what he uses up of them in a day
var thin := 9.0                ## the worst line of tonight: harm he can do there, as a share of its health
var line: Array = []           ## and which one that is

# ---- reckoning
func health() -> float:
	var n := 0.0; for q: Array in g.groups(): n += q[2] * Data.FOES[q[1]].hp * (q[5] if q.size() > 5 else 1.0)
	return n * g.tough()
## What a tower does a second to somebody of this line while a crowd walks it.
func harm(t: Tower, q: Array) -> float:
	if not fights(t.id) or b.cools(t.id) or q[0][0] and not t.knows.has("air"): return 0.0
	var n := 0; for v in t.cells: n += int(q[1].has(v))
	if n == 0: return 0.0
	var k: float = 1.0 if t.d.kind == "deed" and t.d.dmg <= 0.0 else t.dmg() / t.d.dmg * t.d.cd / t.wait() if t.d.dmg > 0.0 and t.d.cd > 0.0 else 1.0
	return (b.worth(t.id, n) * k + b.eats(t.id)) * (Data.ARMOR if q[0][1] and not t.knows.has("armor") else 1.0) * (0.35 if q[0][2] and not seen_there(q) else 1.0) * (0.4 if q[3].size() > 3 and not t.knows.has("water") else 1.0)
var _sees := {}
func seen_there(q: Array) -> bool: return q[1].keys().any(func(v): return _sees.has(v))
## Called by Bot.road(): tonight's lines and the boss who is still on his way. The thinner a line is held the more it counts, so the next tower goes there.
func weigh(kinds: Array) -> void:
	for n in range(g.day + 2, g.day + 4):
		var key: String = g.run.king_key(n) if g.run and g.run.long else ""; if key == "": continue
		var K: Dictionary = Kings.ALL[key]; var f: Dictionary = Data.FOES[K.kind]; var gate: int = maxi(g.run.boss_gate(n), 0); var l: Array = f.get("traits", []); var c := {}
		for v in g.way(gate, f.climb, f.get("float", false)): c[v] = 0.3
		kinds.append([["air" in l, "armor" in l, "stealth" in l], c, 0.3, {}, false]); break
	_sees = {}; for t: Tower in g.towers.values(): if t.knows.has("sight"): _sees.merge(t.cells)
	var all := health(); var sure := []; thin = 9.0; line = []
	for q: Array in kinds: sure.append(0.0)
	for t: Tower in g.towers.values():          # nobody strikes two at once: what a tower can do is shared out among all whom it reaches
		var each: Array = kinds.map(func(q): return harm(t, q)); var load_ := 0.0; for i in kinds.size(): if each[i] > 0.0: load_ += kinds[i][2]
		for i in kinds.size(): if each[i] > 0.0: sure[i] += each[i] * LONGEST / maxf(all * load_, 1.0)
	if b.has("tell"): for t: Tower in g.towers.values(): print("  T ", t.id, t.cell, " lvl ", t.lvl, " cells ", t.cells.size(), " each ", kinds.map(func(q): return "%d/%.1f" % [t.cells.keys().filter(func(v): return q[1].has(v)).size(), harm(t, q)]), " all ", all)
	if b.has("tell"): print("LINES day %d: " % (g.day + 1), ", ".join(range(kinds.size()).map(func(i): return "%s %d%% of all, %d hexagons, held %.2f" % ["".join(range(3).map(func(k): return "fas"[k] if kinds[i][0][k] else "")) + "w".repeat(int(kinds[i][3].size() > 0)), 100 * kinds[i][2], kinds[i][1].size(), sure[i]])))
	for i in kinds.size():
		if kinds[i][2] < 0.04: continue          # a handful: whoever stands there will do
		if sure[i] < thin: thin = sure[i]; line = kinds[i]
		var k := clampf(enough() / maxf(sure[i], 0.1), 0.6, 3.0); for v in kinds[i][1]: kinds[i][1][v] *= k
## The towers worth a thought: what they do to those who come, for their price; whoever answers the boss; one or two that slow.
func think_of() -> void:
	b._on = b.road(); var weak: String = b.weak_now(); var at := {}; var cold := []
	for id: String in menu():
		if b.cools(id): cold.append(id); continue
		if not fights(id): continue
		var can: Array = b.can(id); var n := 0.0; for q: Array in b._kinds: n += 0.0 if q[0][0] and not "air" in can else q[2] * (Data.ARMOR if q[0][1] and not "armor" in can else 1.0) * (1.3 if q[0][2] and "sight" in can else 1.0)
		at[id] = (b.worth(id, 3.0) * b.share(id) * n + b.eats(id)) / b.sum(g.cost_of(id)) * (2.5 if weak != "" and Kings.is_so(weak, id) else 1.0) * (1.25 if have(id) else 1.0) * (1.0 + 0.12 * Data.tier(id))
	var l := at.keys(); l.sort_custom(func(x, y): return at[x] > at[y]); ids = l.slice(0, 13) + cold.slice(0, 1)
	for k: String in ["air", "sight", "armor", "water"]: if tonight()[k] > 0.05: for id: String in l: if Traits.answers(id, k):
			if not id in ids: ids.append(id)
			break
	plan = {"wood": 0.0, "stone": 0.0, "mana": 0.0}; for id: String in l.slice(0, 4): for k: String in plan: plan[k] += Data.TOWERS[id].cost.get(k, 0) * 0.5
	var top := l.slice(0, 6); var coins := 1.0; var goods := {"wood": 0.0, "stone": 0.0, "mana": 0.0}; for id: String in top: coins += gold(id); for k: String in goods: goods[k] += Data.TOWERS[id].cost.get(k, 0) * (1.6 if k == "stone" else 1.2)
	for k: String in goods: flow[k] = goods[k] / coins * maxf(income("gold"), 150.0) + g.rank_cost().get(k, 0) / maxf(due() - g.day, 3.0)          # so much of it a day goes with the gold he earns
	if g.day + 2 >= due(): for k: String in plan: plan[k] += g.rank_cost().get(k, 0)
func due() -> int: return 99 if g.rank_cost().is_empty() else maxi([0, 0, 1, 3, 6][g.rank + 1], g.rank_day())
## All places anew for today, and then what a veteran likes: slows that lie over it, high ground, and a second line as long as there is none.
func survey() -> void:
	b.look("good", ids); var cold := {}; var last := {}; for t: Tower in g.towers.values(): if t.d.kind == "frost" or t.law.has("slow") or t.d.get("job", "") == "control": cold.merge(t.cells)
	for i in g.w.land.spawn.size(): var r: Array = g.way(i); for v in r.slice(-14, -2): last[v] = true
	var second: bool = g.day > 1 and g.towers.values().filter(func(t): return fights(t.id) and t.cells.keys().any(func(v): return last.has(v))).size() < 1 + g.day / 6
	for id: String in ids:
		var l: Array = b._best.get(id, []).slice(0, 70); if l.is_empty() or Data.TOWERS[id].range == 0: continue
		for p in l:
			var c := 0; var e := 0; for v in p.hits: c += int(cold.has(v)); e += int(last.has(v))
			p.luck *= (1.0 + 0.3 * c / p.hits.size()) * (1.0 + 0.04 * maxi(g.w.h[p.cell], 0)) * (1.2 if second and e > 1 else 1.0)
		l.sort_custom(func(x, y): return x.worth * x.luck > y.worth * y.luck); b._best[id] = l
func says() -> Dictionary: return {"thin": snappedf(thin, 0.01), "hold": roundi(hold)}
func depth() -> float: return 1.35 if g.day > 2 else 1.0
func crowded() -> bool: return g.towers.size() >= 4 + g.day * 0.75
func full() -> bool: return crowded() and not payable_steps().is_empty()

# ---- a day
func morning() -> void:
	owed(); if not ally_told(): choose_ally()
	settle_house(); choose_decree(); hold = 0.0; think_of(); survey(); wager()
	if g.day == 0: one()
	mend(enough(), 6)              # tonight first
	economy()
	castle()
	mend(enough() + 0.6, 5)
	b.study("good", true); house()
	var tomorrow: Dictionary = g.rank_cost(); if g.day + 1 == due() and thin >= enough(): hold = maxf(0.0, tomorrow.gold - income("gold") * 0.9)
	invest(); b.study("good", false)
## The best single thing for its price: a tower on its place, or a step for one that stands.
func one() -> bool:
	if g.workers <= 0:
		if g.can_hire() and g.res.gold - hold >= Data.HIRE[0] + Data.HIRE[1] * g.hired + 170: hire()
		if g.workers <= 0: return false
	g.res.gold -= int(hold); var x: Variant = b.best("good", ids); g.res.gold += int(hold); if x == null: return false
	if x is Tower: return better(x)
	if not b.do(x): return false
	return true
## As long as a line is too thin, and as often as this.
func mend(to: float, times: int) -> void:
	for i in times:
		if thin >= to: return
		if not close_line() and not one() and not trade_for_it(): return
		think_again()
## The thinnest line itself: whatever does most to those who walk or fly there, for its price, a new tower or a step. Is only wood or stone or mana missing for it, the trader has that.
func close_line(again := false) -> bool:
	if line.is_empty(): return false
	var q := line; var out: Variant = null; var top := 0.0; var dear_ := {}; if g.workers <= 0 and g.can_hire() and g.res.gold >= Data.HIRE[0] + Data.HIRE[1] * g.hired + 80: hire()
	if g.workers <= 0: return false
	for t: Tower in payable_steps(): var s: float = harm(t, q) * (t.dmg(t.lvl + 1) / t.wait(t.lvl + 1) / maxf(t.dmg() / t.wait(), 0.01) - 1.0 if t.d.dmg > 0.0 else 0.35) * depth() / b.sum(g.up_cost(t)); if s > top: top = s; out = t
	for id: String in [] if out != null and crowded() else ids:          # rather a step than one more tower
		if q[0][0] and not Traits.answers(id, "air") or b.cools(id) or not b._all.has(id) or not open_to(id): continue
		var c: Dictionary = g.cost_of(id); var short_: String = g.short_of(c); var k: float = b.share(id) * (Data.ARMOR if q[0][1] and not Traits.answers(id, "armor") else 1.0) * (0.35 if q[0][2] and not Traits.answers(id, "sight") else 1.0) * (0.4 if q[3].size() > 3 and not Traits.answers(id, "water") else 1.0) / b.sum(c); if k * b.worth(id, 8.0) <= top: continue
		var tried := 0; for p in b._all[id]:
			if p.dig != NONE or g.w.occ.has(p.cell): continue
			var n := 0; for v in p.hits: n += int(q[1].has(v))
			if n == 0: continue
			var s: float = b.worth(id, n) * k * (1.0 + 0.04 * maxi(g.w.h[p.cell], 0)); if s <= top: continue
			tried += 1; if tried > 60: break
			if short_ == "": if g.why_not(id, p.cell, p.turn) == "": top = s; out = p
			elif s > dear_.get("s", 0.0): dear_ = {"s": s, "c": c}
	if dear_ and dear_.s > top * 1.6: var d: Dictionary = g.deals_for(dear_.c); if d: for x: String in d["for"]: buy(x)
	if dear_ and dear_.s > top * 1.6 and not again and g.short_of(dear_.c) == "": return close_line(true)
	return false if out == null else better(out) if out is Tower else b.do(out)
func think_again() -> void: g.rethought(); survey()          # the lines are weighed anew by it
func invest() -> void:
	for i in 24:
		if not one() and not trade_for_it(): return
		if i % 2 or i < 4: think_again()
## Gold lies about and one store stops everything: he buys that, as long as a tower can still be paid.
func trade_for_it() -> bool:
	if g.res.gold - hold < g.deal_price() + 170: return false
	var top := ""; var most := 0.0; for k: String in plan: var n: float = plan[k] - g.res[k]; if n > most: most = n; top = k
	return top != "" and buy(top)
func income(k: String) -> float:
	var n := 0.0; for q: Array in g.gains(): if q[0] == k: n += q[1]
	return n
## Works as long as they pay back in time; a store that will be short for what he plans gets its work before it is empty.
func economy() -> void:
	var left: int = g.nights() - 1 - g.day; if left < 2: return
	var most := 4 if g.day < 6 else 3; var patience := minf(left * 0.55, 9.0 if g.run and g.run.long else 5.0)
	for k: String in ["lumber_camp", "mine", "mana_well"]:
		if most <= 0 or g.workers < 2: return
		var what: String = GOOD_OF[k]; if g.day == 0 and k != "lumber_camp": continue
		for i in 2: if g.workers > 1 and flow.get(what, 0.0) > income(what) + g.res[what] / 4.0 and works(k) < 3 + g.day / 4 and build(k, b.spot_for(k)): most -= 1
	while most > 0 and g.workers > 1 and (thin >= enough() or g.day < 2):
		var v: Vector2i = b.spot_for("farm"); if v == NONE: return
		var c: Dictionary = g.cost_of("farm"); if (c.gold + c.get("wood", 0) * 1.5) / g.brings("farm", v).gold > patience or not build("farm", v): return
		most -= 1
func castle() -> void:
	var c: Dictionary = g.rank_cost(); if g.day < due() or g.workers < 1 or thin < (enough() if g.day < due() + 2 else 0.5): return
	for i in 5: for k: String in ["wood", "stone", "mana"]: if g.res[k] < c.get(k, 0) and g.res.gold > c.gold + g.deal_price(): buy(k)
	if g.short_of(c) == "" and g.raise_rank(): think_of(); survey()
	elif g.short_of(c) != "": hold = minf(c.gold, maxf(0.0, g.res.gold - 80.0)) if thin >= enough() else 0.0
## His picks: an answer that is missing, what the boss is weak to, and slows and marks where other towers strike the same road.
func pick(t: Tower) -> String:
	var need := tonight(); need.stealth = need.sight; var weak: String = b.weak_now(); var at := {}
	for p: String in Ups.PICKS:
		var d: Dictionary = Choices.row(t, p).get("does", {}); at[p] = -1.0 if d.is_empty() and p == "b" else Choices.good(g, t, p, need); if d.is_empty(): continue
		if ["slow", "mark", "sunder", "freeze", "colder"].any(func(k): return d.has(k)): at[p] += 0.06 * minf(6.0, g.towers.values().filter(func(o): return o != t and fights(o.id) and o.cells.keys().any(func(v): return t.cells.has(v))).size())
		if weak != "" and (weak in d.get("can", []) or weak == "fire" and (d.has("burn") or d.has("gnaw"))): at[p] += 0.6
	return "b" if at.b > at.a else "a"
## Whoever lends what the next host asks for and nobody here can do.
const HOST_NEEDS := {"iron": ["armor"], "wings": ["air"], "hidden": ["sight"], "graves": [], "horde": [], "all": ["air", "armor", "sight"]}
func choose_ally() -> void:
	var need: Array = HOST_NEEDS[Long.host(g.run.hosts, mini(g.day + 3, 50))] if g.run.long else ["air", "armor", "sight"].filter(func(k): return answers(k).size() < 2); var top := 0; var most := -1.0
	for i in g.run.calls.size():
		var who: String = g.run.calls[i].who; var n := 0.0
		for id: String in Alliance.loan(who): n += 0.004 * b.worth(id, 3.0) * float(fights(id)); for k: String in need: n += float(Traits.answers(id, k)) * (1.0 if answers(k).size() < 3 else 0.4)
		if n > most: most = n; top = i
	g.run.ally(top)
## What a decree is worth: so much stronger the gold that stands in the towers it speaks of; what it brings, until the end.
func choose_decree() -> void:
	if g.run.asked.is_empty(): return
	b.decrees_again("good"); var top: String = g.run.asked[0]; var most := -INF
	for k: String in g.run.asked:
		var d: Dictionary = Data.DECREES[k]; var more: float = d.get("dmg", 1.0) / d.get("wait", 1.0) - 1.0 + 0.3 * d.get("range", 0) + 0.4 * d.get("splash", 0.0) + (0.25 if d.has("can") or d.has("vs") else 0.0) + (0.1 if ["slow", "colder", "stagger", "many", "bite", "gnaw", "burn"].any(func(x): return d.has(x)) else 0.0); var n := 0.0
		for t: Tower in g.towers.values(): if Tower.touches(d, t.id, g.w.h[t.cell]): n += b.in_it(t) * more * 1.5
		for x: String in d.get("gains", {}): n += d.gains[x] * (1.0 if x == "gold" else 1.5) * 0.6 * mini(g.nights() - g.day, 20) * (works(d.who[0]) if d.has("who") else 1)
		if d.has("up_stone"): n += 12.0 * mini(g.nights() - g.day, 15)
		if n > most: most = n; top = k
	g.run.enact(top)
## Only if he wins it: every line held twice over, nobody of that kind through last night.
func wager() -> void:
	var w := Wager.now(g.run); if w.is_empty() or w.on: return
	b.chosen.offered = b.chosen.get("offered", 0) + 1; if thin < enough() * 1.6 or g.hp < 60.0 or Wager.through(g, w.foe) > 0 or g.night_lost > 4.0: return
	b.chosen.taken = b.chosen.get("taken", 0) + 1; Wager.press(g)
func house() -> void: if thin >= enough(): b.house("good")
## At night, every three seconds: the gold goes where they are now or will be in a moment, and never into the castle's next rank.
var beat := 0
func night() -> void:
	beat += 1; if beat % 3: return
	var l := payable_steps().filter(func(t): return fights(t.id)); if l.is_empty(): return
	var next: Dictionary = g.rank_cost(); var keep: float = next.gold if next and g.day + 1 >= due() else 0.0; var on := {}
	for f: Foe in g.foes: if not f.dead: for i in range(f.i, mini(f.i + 9, f.path.size())): var v: Vector2i = f.path[i]; var a: Array = on.get_or_add(v, [0.0, 0.0]); a[int(f.air)] += f.hp
	var top: Tower = null; var most := 0.0
	for t: Tower in l:
		var c: Dictionary = g.up_cost(t); if g.res.gold - c.gold < keep: continue
		var n := 0.0; for v in t.cells: if on.has(v): n += on[v][0] + (on[v][1] if t.knows.has("air") else 0.0)
		var s: float = n * (t.dmg(t.lvl + 1) / t.wait(t.lvl + 1) - t.dmg() / t.wait() if t.d.dmg > 0.0 else 8.0) / b.sum(c); if s > most: most = s; top = t
	if top: better(top, true)
func land() -> Array: return b.land_for("good")
func land_again() -> void: b.land_again("good")
