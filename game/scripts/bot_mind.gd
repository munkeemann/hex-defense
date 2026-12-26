extends RefCounted
## THE THREE PLAYERS of the balance suite (--skill=baby, mama, papa): bot_baby.gd, bot_mama.gd, bot_papa.gd. Here is only what all three have: eyes, hands and a memory. What they make of it is three ways of thinking, not one with more or less noise.
## They look at nothing the game does not show by day: tonight's faces and numbers, the roads and the dotted lines in the sky, the boss two days ahead with his weakness, the host three nights ahead, a tower's card and the hexagons that light up under the hand.
## What a tower without plain numbers is worth (worth in the rows of deed/) stands for a player's reading of its card; only Papa reckons with it.
var b: Node          ## the bot who lends them his hands
var g: Node3D
var rng: RandomNumberGenerator
var far := {}        ## cell -> steps to the nearest road
var told := {"up_day": 0, "up_night": 0, "deals": 0, "hired": 0, "ups": {}}          ## for the report
const NONE := Vector2i(-999, -999)
func _init(bot: Node) -> void: b = bot; g = bot.g; rng = bot.rng
func morning() -> void: pass          ## a whole day
## The switches in the panels (what a tower may take from the castle tonight, whom it rides), last thing before the horn.
func switches() -> void: for t: Tower in Deed.all(g): t.deed.pick = t.deed.wise()
func night() -> void: pass            ## once a second while they come
func land() -> Array: return ["", 0, 0, 0]          ## [card, mouth, turn, mirror]
func land_again() -> void: pass
func says() -> Dictionary: return {}         ## what only he reckons, for the report
func pick(_t: Tower) -> String: return "a"

# ---- eyes
func see(near := 6) -> void:
	b._on = b.road(); b._any = b.roads_ever(); far = {}; var open: Array = b._any.keys(); for v in open: far[v] = 0
	for v: Vector2i in open:          # it grows while it is read
		if far[v] >= near: continue
		for d in 6: var u := Hex.next(v, d); if not far.has(u) and g.w.h.has(u): far[u] = far[v] + 1; open.append(u)
func size_of(id: String) -> Array: return Hex.stand(Data.shape(id), Vector2i(4, 4), 0)
## The hexagons that light up under the hand.
func lit(id: String, v: Vector2i, turn: int) -> Dictionary:
	var on := Hex.stand(Data.shape(id), v, turn); return Tower.cells_for(g.w, id, on, turn, Tower.reach_of(id)) if on.all(func(u): return g.w.h.has(u)) else {}
func job(id: String) -> String: return Data.TOWERS[id].get("job", "damage")
func fights(id: String) -> bool: return Data.TOWERS[id].range > 0 and not job(id) in ["support", "resources", "land"]
func gold(id: String) -> int: return Data.TOWERS[id].cost.get("gold", 0)
func open_to(id: String) -> bool: return Data.tier(id) <= g.rank_for(id)
func can_pay(id: String) -> bool: return open_to(id) and g.short_of(g.cost_of(id)) == ""
func have(id: String) -> int: return g.towers.values().filter(func(t): return t.id == id).size()
func works(id := "") -> int: return g.works.values().filter(func(x): return id == "" or x.id == id).size()
func menu() -> Array: return Array(Commanders.towers()).filter(func(id): return open_to(id))
## How much of tonight's health flies, wears armor, hides or swims: {"air": 0.3, ...}. The faces of the evening say it.
func tonight() -> Dictionary:
	var o := {"air": 0.0, "armor": 0.0, "sight": 0.0, "water": 0.0}; var all := 0.0
	for q: Array in g.groups():
		var hp: float = q[2] * Data.FOES[q[1]].hp * (q[5] if q.size() > 5 else 1.0); all += hp
		for x: String in Data.traits(q[1]): var k: String = Hud.ANSWER.get(x, x); if o.has(k): o[k] += hp
	for k: String in o: o[k] /= maxf(all, 1.0)
	return o
func answers(what: String) -> Array: return g.towers.values().filter(func(t): return t.knows.has(what) and not Alliance.is_seat(t.id))
## The hexagons over which somebody flies tonight, line by line.
func lines() -> Array: return b._kinds.filter(func(q): return q[0][0]).map(func(q): return q[1])

# ---- hands
func build(id: String, v: Vector2i, turn := 0) -> bool: return v != NONE and g.use(id, v, turn)
func better(t: Tower, by_night := false) -> bool:
	var l: int = t.lvl; g.upgrade(t, pick(t)); if t.lvl == l: return false
	told["up_night" if by_night else "up_day"] += 1; told.ups[t.id] = told.ups.get(t.id, 0) + 1; return true
func payable_steps() -> Array: return g.towers.values().filter(func(t): return not Alliance.is_seat(t.id) and t.lvl < g.best_level() and g.short_of(g.up_cost(t)) == "")
func buy(k: String) -> bool: var ok: bool = b.swap(k); told.deals += int(ok); return ok
func hire() -> bool: var n: int = g.workers; g.hire(); told.hired += int(g.workers > n); return g.workers > n
func owed() -> void: for t: Tower in g.towers.values(): while t.owes() > 0: g.pick_owed(t, pick(t))
## The house of an ally has to stand before the horn: the game puts it into the hand.
func settle_house() -> void:
	var who := Alliance.homeless(g); if who == "": return
	var at := Alliance.place_for(g, Alliance.seat(who), b.roads_ever()); if at.is_empty(): at = Alliance.place_for(g, Alliance.seat(who))
	if at: Alliance.place(g, Alliance.seat(who), at[0], at[1])
## The suite can say who joins and in which order (--allies=druid,thane,...); then nobody chooses. True if that was so.
func ally_told() -> bool:
	if not g.run or g.run.calls.is_empty(): return true
	var l := Array(b.arg("allies", "").split(",")); var n: int = g.run.allies.size(); if b.arg("ally", "") == "none": g.run.calls = []; return true
	if n >= l.size() or not Alliance.LOAN.has(l[n]) or l[n] == g.commander or g.run.allies.any(func(a): return a.who == l[n]): return false
	var i: int = g.run.calls.find_custom(func(x): return x.who == l[n]); if i < 0: g.run.calls = [{"who": l[n], "branch": Alliance.LOAN[l[n]].lend[0]}]; i = 0
	g.run.ally(i); return true
