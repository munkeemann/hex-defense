extends "res://scripts/bot_mind.gd"
## BABY: his first match. A few favorites, bought as soon as there is money, set down by the road near the castle as they lie in the hand. He gives a handful of orders and sounds the horn; stores and workers lie about.
## He learns one thing only: if somebody got through last night whom nothing of his can strike, he now and then takes what the panel names against him.
var loves := []
func switches() -> void: pass          ## he has not found them yet: every tower does what it does when it is new
func pick(_t: Tower) -> String: return "a" if rng.randf() < 0.6 else "b"          # the left card is nearer
## Whom he likes: two or three cheap ones of the first page, and one more whenever the castle opens a new one.
var liked := 0
func fall_in_love() -> void:
	if loves.is_empty(): var l := menu().filter(func(id): return Data.tier(id) == 1 and fights(id) and job(id) != "control" and gold(id) <= 120); for i in mini(3, l.size()): var x: String = l[rng.randi() % l.size()]; if not x in loves: loves.append(x)
	if g.rank > maxi(liked, 1): var l := menu().filter(func(id): return Data.tier(id) == g.rank and fights(id)); if l: loves.append(l[rng.randi() % l.size()])
	liked = g.rank
func morning() -> void:
	owed(); if not ally_told(): g.run.ally(0)
	settle_house(); if g.run and g.run.asked: g.run.enact(g.run.asked[rng.randi() % 3])
	var w := Wager.now(g.run); if w and not w.on: b.chosen.offered = b.chosen.get("offered", 0) + 1; if rng.randf() < 0.35: b.chosen.taken = b.chosen.get("taken", 0) + 1; Wager.press(g)
	see(3); fall_in_love(); var orders: int = 4 + rng.randi() % 4 + g.day / 10 + mini(g.res.gold / 160, 9)          # much gold burns in his pocket
	var farms: int = 1 + int(g.day >= 3) + g.day / 9; if works("farm") < farms and rng.randf() < 0.8 and build("farm", work_place("farm")): orders -= 1
	if g.day >= 2 and not g.rank_cost().is_empty() and rng.randf() < 0.6 and pay_up() and g.raise_rank(): orders -= 1; fall_in_love()          # there is a button, it glows, he presses it
	if g.res.gold > 400 and rng.randf() < 0.35: var l := Skills.can_learn(g); if l: Skills.learn(g, l[rng.randi() % l.size()])
	if rng.randf() < 0.25: for a: Dictionary in Commanders.allies: var h := Alliance.house(g, a.who); if h and Alliance.why_not_raise(g, h) == "": Alliance.raise(g, h); break
	var scared := last_harm()
	while orders > 0 and g.workers > 0:
		orders -= 1; var id := wish(scared); scared = ""
		if rng.randf() < minf(0.15 + g.res.gold / 1200.0, 0.6) or id == "": var l := payable_steps(); if l: better(l[rng.randi() % l.size()]); continue
		if id == "": break
		if not can_pay(id):          # "You need 15 more wood": then he builds what the panel shows for it, or he forgets it
			for q in [["wood", "lumber_camp"], ["stone", "mine"], ["mana", "mana_well"]]: if g.cost_of(id).get(q[0], 0) > g.res[q[0]] and works(q[1]) < 2 + g.day / 4 and rng.randf() < 0.85: build(q[1], work_place(q[1])); break
			if g.res.gold > 110 and rng.randf() < 0.7: for q in ["wood", "stone", "mana"]: if g.cost_of(id).get(q, 0) > g.res[q]: buy(q)          # with so much gold he finds the trader
			var l := menu().filter(func(x): return can_pay(x) and fights(x)); id = l[rng.randi() % l.size()] if l else ""          # and takes something else, now
		if id == "" or not can_pay(id) or g.workers <= 0: continue
		var at := by_the_road(id); if at: build(id, at[0], at[1])
## The castle glows, but stone is missing: he builds a mine, and with much gold he buys it.
func pay_up() -> bool:
	var c: Dictionary = g.rank_cost(); if c.get("stone", 0) > g.res.stone and works("mine") < 1 + g.day / 4: build("mine", work_place("mine"))
	if g.res.gold > c.gold + 200: for q in ["wood", "stone", "mana"]: if c.get(q, 0) > g.res[q]: buy(q)
	return true
func last_harm() -> String:
	if g.leaks.is_empty() or rng.randf() > 0.4: return ""
	for k: String in g.leaks: for x: String in Data.traits(k.get_slice("/", 1)) if Data.FOES.has(k.get_slice("/", 1)) else []: var a: String = Hud.ANSWER.get(x, ""); if a and answers(a).is_empty(): return a
	return ""
## What he reaches for: a favorite, dear or not; one time in five whatever catches his eye among what he can pay.
func wish(against: String) -> String:
	if against: var l := menu().filter(func(id): return Traits.answers(id, against) and can_pay(id)); if l: return l[rng.randi() % l.size()]
	if rng.randf() < 0.2 or loves.is_empty(): var l := menu().filter(can_pay); return l[rng.randi() % l.size()] if l else ""
	var pay := loves.filter(can_pay); if pay: return pay[rng.randi() % pay.size()]
	return loves[rng.randi() % loves.size()]
## Beside the road, from the castle outwards: he holds it over a few places, as it lies in the hand, and takes the one where most of the road lights up. He does not turn it and does not look at heights or at the sky.
const TRIES := 30
func by_the_road(id: String) -> Array:
	var home: Vector2i = g.w.land.castle; var l := far.keys().filter(func(v): return far[v] >= 1 and far[v] <= 2 and not g.w.occ.has(v)); var at := {}; for v in l: at[v] = Hex.dist(v, home) + 5.0 * rng.randf() + far[v]
	l.sort_custom(func(x, y): return at[x] < at[y])
	var top := []; var most := 0; var tried := 0
	for v: Vector2i in l.slice(0, 90):
		if g.why_not(id, v, 0) != "": continue
		if Data.TOWERS[id].range == 0: return [v, 0]
		var n: int = lit(id, v, 0).keys().filter(func(u): return b._any.has(u)).size(); if n > most: most = n; top = [v, 0]
		tried += 1; if tried >= TRIES: break
	return top
## Anywhere near the castle where it is allowed: he does not count the wheat.
func work_place(id: String) -> Vector2i:
	var home: Vector2i = g.w.land.castle; var l: Array = g.w.h.keys(); if id in ["mana_well"]: l = g.w.land.crystal.duplicate()
	var at := {}; for v in l: at[v] = Hex.dist(v, home) + 4.0 * rng.randf()
	l.sort_custom(func(x, y): return at[x] < at[y])
	for v: Vector2i in l: if g.why_not(id, v) == "": return v
	return NONE
## Mostly he watches.
func night() -> void: if rng.randf() < 0.015: var l := payable_steps(); if l: better(l[rng.randi() % l.size()], true)
func land() -> Array: var gr: Grow = g.run.grow; var off := gr.offers(); return [off[0]] + gr.places(off[0])[0] if off else ["", 0, 0, 0]
