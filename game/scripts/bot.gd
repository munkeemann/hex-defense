extends Node
## Plays by the rules alone, no pictures. Four ways:
## --bot --skill=none|random|fair|good [--seed=n --runs=n]       the first valley, three days
## --bot --replay=<match.jsonl>     a match that was played, night by night, under today's numbers;     --share=0.5 with the first two: so much of the gold into works
## --bot --run --skill=fair|good [--seed=n --runs=n]             whole runs in growing valleys (tools/runtest.sh bots). --fifty: the long run. --hard=1.5: all enemies so many times as healthy; --land=random takes any card at any place, --cards=fork a fork whenever one is offered, --cards=nofork never; --long prints every night, --days=4 stops there; skill only-<tower>: a good player who builds nothing else; --own: none of the shared towers, --without=quill_fan,war_drum: none of these
## --bot --table --towers=archer,pikes --nights=3,8 [--seed=n --runs=n --level=1]       what a tower is worth for its money: so much gold for this tower alone, on its best places, in one night of a grown valley with a castle that cannot fall; --level=3 --picks=ab: with these picks (tools/table.sh prints all twelve side by side)
## --skill=baby,mama,papa: the three players of the balance suite (bot_mind.gd)
## --skill=only-knight [--purse=700] without --run: the same question in the first valley, three nights
var g: Node3D
var rng := RandomNumberGenerator.new()
## Baby, Mama and Papa: three ways of thinking of their own (bot_mind.gd). null for all the others.
const Papa := preload("res://scripts/bot_papa.gd")
const MINDS := {"baby": preload("res://scripts/bot_baby.gd"), "mama": preload("res://scripts/bot_mama.gd"), "papa": Papa, "master": preload("res://scripts/bot_master.gd")}
var mind: RefCounted = null
func _ready() -> void: run.call_deferred()
static func arg(n: String, d: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--%s=" % n): return a.get_slice("=", 1)
	return d
static func has(n: String) -> bool: return "--" + n in OS.get_cmdline_user_args()
## Nobody looks: an interface that says nothing (and costs nothing).
class Mute extends Hud:
	func setup(_g: Node3D) -> void: pass
	func changed() -> void: pass
	func nudge(_t: String, _id := "") -> void: pass
	func bump(_k: String) -> void: pass
	func shout(_t: String, _c: Color) -> void: pass
	func announce(_a: String, _b := "", _c := PALE) -> void: pass
	func round_words() -> void: pass
	func hurt() -> void: pass
	func over(_won: bool) -> void: pass
	func day_jobs(_news: bool) -> Array: return []
	func night_jobs() -> Array: return []
	func _input(_e: InputEvent) -> void: pass
func run() -> void:
	g = get_parent(); await get_tree().process_frame; Foe.bare = true; Foe.where_on = true; Run.hard_ = float(arg("hard", "1")); g.hud.queue_free(); g.hud = Mute.new(); g.add_child(g.hud)
	if arg("replay", ""): replay()
	elif has("table"): table()
	elif has("fits"): fits()
	elif has("decks"): decks()
	elif has("run"): valleys()
	else: first_valley()
	g.board.land._some.clear(); get_tree().quit()          # (the map of the waters was never drawn: nothing to mend on it)

# ------------------------------------------------------------------ what a place is worth
## Every tower on every place where it fits, at every turn, with the hexagons of road it would really hit: worked out once for each land (and weather) and kept in _all; how good that is tonight (_best) once a day. dig = the one hexagon that has to be raised or lowered first, "" if none.
class Place:
	var id: String
	var cell: Vector2i
	var turn: int
	var hits: Array[Vector2i]          ## hexagons of the road in its reach
	var worth := 0.0                   ## damage a second it does there to all who are in reach together, by the bot's own reckoning
	var dig := Vector2i(-999, -999)
	var up := 0                        ## 1 = that hexagon has to rise, -1 = to sink
	var luck := 1.0                    ## how a fair player sees it
var _all := {}               ## [tower, how far it reaches] -> its places
var _land := 0               ## the land and roads they were worked out for
var _best := {}              ## tower -> its places, the best first
var _day := -1
var _sees := {}              ## (the tests clear this one)
static var _steps := {}      ## shape -> [even column, odd column] -> for each turn the steps to its hexagons
static func steps(shape: String) -> Array:
	if not _steps.has(shape):
		var two := []
		for odd in 2:
			var o := Vector2i(odd, 0); var six := []
			for t in 6: six.append(Hex.stand(shape, o, t).map(func(v): return v - o))
			two.append(six)
		_steps[shape] = two
	return _steps[shape]
const FEET := 1.732          ## one hexagon of road
## Who walks where tonight: cell -> which share of all their health comes over it. The same apart for each trait in _kinds: [air, armor, stealth, cell -> share], and in _sky what is only flown over.
var _kinds := []
var _sky := {}
func road() -> Dictionary:
	var on := {}; var by := {}; var all := 0.0; _kinds = []; _sky = {}; _ons = {}; var parts := {}
	for q: Array in g.groups():
		var f: Dictionary = Data.FOES[q[1]]; var n: float = q[2] * f.hp * (q[5] if q.size() > 5 else 1.0) / f.speed; var both: Array = g.sides(q[1], q[4], q[7] if q.size() > 7 else "") if g.has_method("sides") else []; all += n; var l: Array = f.get("traits", []); var sort := ["air" in l, "armor" in l, "stealth" in l]
		for b in (both if both else [0]): var k := [sort, q[4], f.climb, f.get("float", false), b, f.get("dives", false)]; parts[k] = parts.get(k, 0.0) + n / maxi(both.size(), 1)
		if both.is_empty(): var k := [q[4], f.climb, f.get("float", false)]; by[k] = by.get(k, 0.0) + n
		else: for b in both: var k := [q[4], f.climb, f.get("float", false), b]; by[k] = by.get(k, 0.0) + n / both.size()          # where the road parts they share themselves out
	for k in by: if k[1] != Flight.FLY: for v in g.way.callv(k): on[v] = on.get(v, 0.0) + by[k] / all
	for k in parts:
		var c := {}; for v in g.way.callv(k.slice(1, 5)): c[v] = c.get(v, 0.0) + parts[k] / all; if k[0][0]: _sky[v] = true
		var wet := {}; if k[2] == Swim.SWIM: var p: Array = g.way.callv(k.slice(1, 5)); for i in Swim.shore(g, k[1]): wet[p[i]] = Swim.deep(g.w, p[i])          # and which of these lie in the water
		if k[5]: for i in Swim.stands(g, k[1]): var v: Vector2i = g.way.callv(k.slice(1, 5))[i]; c[v] += parts[k] / all * Swim.STAND * Data.FOES.river_troll.speed / 1.732          # there he stands for a while
		_kinds.append([k[0], c, parts[k] / all, wet, k[5]])
	if mind is Papa: mind.weigh(_kinds)
	return on
## The same as a tower sees it that has these answers: whom it cannot reach is not there, armor leaves it a third, and the stealthed count only where another tower sees them. A good player looks at what is missing: an answer that few of his towers have yet is worth more to him.
var _ons := {}
var _more := {}               ## how much more an answer is worth that few of his towers have
var wise := true
func on_for(can: Array) -> Dictionary:
	var has_ := ["air" in can, "armor" in can, "sight" in can, "water" in can, "dry" in can, "bursts" in can]; if _ons.has(has_): return _ons[has_]
	var o := {}; var lit := {}; var all := 0.0; var have := [0.0, 0.0, 0.0]
	for t: Tower in g.towers.values():
		var n: float = 1.0 * t.dmg() / t.wait() * crowd(t.id, 3.0) * (t.many() if t.d.has("crew") else 1); all += n; for i in 3: if t.knows.has(["air", "armor", "sight"][i]): have[i] += n
		if t.knows.has("sight"): lit.merge(t.cells)
	var share := [0.0, 0.0, 0.0]; for q: Array in _kinds: for i in 3: if q[0][i]: share[i] += q[2]
	var more := [1.0, 1.0, 1.0]; if wise: for i in 3: if share[i] > 0.0: more[i] = 1.0 + 1.6 * clampf(1.0 - have[i] / maxf(all * share[i] * 1.3, 0.001), 0.0, 1.0)
	_more = {"air": more[0], "armor": more[1], "stealth": more[2]}
	for q: Array in _kinds:
		var k := 1.0; var blind: bool = q[0][2] and not has_[2]
		if q[0][0]: if not has_[0]: continue
		else: k *= more[0]
		if q[0][1]: k *= more[1] if has_[1] else Data.ARMOR
		if q[0][2] and has_[2]: k *= more[2]
		for v in q[1]:
			var u := k * 0.2 if blind and not lit.has(v) else k
			if q[3].has(v): u *= Swim.GOOD if has_[3] else 0.0 if has_[4] or q[4] and q[3][v] == 2 else Swim.BURST if has_[5] else 1.0          # the rule of the water (Swim.reaches, Swim.eased)
			o[v] = o.get(v, 0.0) + q[1][v] * u
	_ons[has_] = o; return o
static func can(id: String) -> Array: return ["air", "armor", "sight", "water"].filter(func(k): return Traits.answers(id, k)) + ([] if Swim.reaches_from(id) else ["dry"]) + (["bursts"] if Data.TOWERS[id].has("splash") else [])
## How many enemies one blow is worth, by how many hexagons of road (n) are in reach. A single shot finds its one enemy whenever somebody is there; a fan or a row strikes all who are in it.
const DENSE := 1.4           ## enemies on one hexagon of road while they come
static func crowd(id: String, n: float) -> float:
	var d: Dictionary = Data.TOWERS[id]; var many := maxf(DENSE * n, 1.0)
	match d.kind:
		"volley", "rocket", "lava": return minf(d.many * (1.0 + 0.5 * d.get("splash", 0.0) * d.get("splash", 0.0)), many)
		"ball": return minf(1.0 + 0.5 * d.splash * d.splash, many)
		"bolt": return minf(2.5, many)
		"beam": return 0.55 * d.hotter
		"melee": return 1.0 + d.sweep * (many - 1.0)
		"pierce", "blast", "quake", "frost", "spit", "vent": return many
		"pour": return many * (1.0 + 0.7 * d.blaze[0] * d.blaze[1])          # and the ground burns on for whoever comes next
		"summon": return d.many * 1.7          # they go to meet them and hold them, on a stretch six times as long as the one hexagon that is counted
		"flame": return minf(4.0, many)          # as many stand on his line of fire, the burning after it counted too (measured beside the others: tools/table.py worth)
	return 1.0
## How much of the night somebody is in reach: they come in waves, and each takes his time to walk through.
static func busy(n: float) -> float: return (28.0 * minf(1.0, n * 0.5) + 1.9 * n) / 47.0
## A tower with a deed says itself what it is worth: "worth" in its row, so much damage a second on a road that is always full (measure it: tools/deed.sh <tid> worth). "for" = only as much as there are enemies of this kind tonight.
static func deed_worth(id: String, n: float) -> float: return maxf(Data.TOWERS[id].get("worth", 0.0), 0.01) * busy(n)          # never nothing: the table wants its best places, too
## Strikes little or nobody itself: the table weighs what the others do with it beside them and without.
static func aids(id: String) -> bool: return cools(id) or Data.TOWERS[id].get("job", "") in ["support", "control", "land", "slows"]
static func worth(id: String, n: float) -> float:
	if Data.TOWERS[id].kind == "deed" or Data.TOWERS[id].has("worth"): return deed_worth(id, n) if n > 0.0 else 0.0
	return Data.TOWERS[id].dmg / Data.TOWERS[id].cd * crowd(id, n) * busy(n) if n > 0.0 else 0.0
func ground(id: String) -> Dictionary:          # where it may stand, and how high that is
	var o := {}
	for v: Vector2i in g.w.h: if g.w.why_here(id, v) == "": o[v] = g.w.h[v]
	return o
var _on := {}                ## road() of today
var _any := {}               ## every hexagon somebody may ever walk on as the land lies now
func roads_ever() -> Dictionary:
	var o := {}
	for i in g.w.land.spawn.size(): for k in [[1, false], [2, false], [1, true]]: for b in ([0, 1] if g.has_method("sides") and k == [1, false] else [0]): for v in (g.way(i, k[0], k[1], b) if b else g.way(i, k[0], k[1])): o[v] = true
	return o
var _blocks := has("block")    ## --block: he builds on the trails of those who climb or float wherever he can, towers and works (a trial: how much can that spoil them?)
var _trail := {}
var _ever := {}              ## and what is flown over tonight
var _far := {}               ## cell -> steps to the nearest road
## Looks at the land anew if it, the roads or the weather have changed, and puts the places of each tower in order for tonight.
func look(sk: String, ids: Array) -> void:
	wise = sk != "fair"; _on = road(); _any = roads_ever(); for v in _on: _any[v] = true
	_ever = _any.duplicate(); _ever.merge(_sky); var ways := _ever.keys(); ways.sort(); var k := hash([ways, g.w.h.size(), Tower.fog, Tower.laws, g.run != null and g.run.seed_])
	if k != _land:
		_land = k; _all.clear(); _far.clear(); var open: Array = _ever.keys(); for v in open: _far[v] = 0
		for v: Vector2i in open: for d in 6: var u := Hex.next(v, d); if not _far.has(u) and g.w.h.has(u): _far[u] = _far[v] + 1; open.append(u)          # it grows while it is read
	_trail = {}; if _blocks: for v in _any: if not g.w.fixed.has(v): _trail[v] = true
	_best.clear(); _day = g.day; var cover := covered() if ids.any(cools) else {}; var big := {}; var small := {}
	for id: String in ids:
		if not _all.has(id):
			var climbs: bool = Data.TOWERS[id].get("steep", false)          # who fits on crags has more ground than the others
			if climbs and small.is_empty(): small = ground(id)
			elif not climbs and big.is_empty(): big = ground(id)
			_all[id] = places(id, small if climbs else big, sk != "fair")
		var l: Array[Place] = []; var mine := on_for(can(id))
		for p: Place in _all[id]:
			if g.w.occ.has(p.cell): continue
			if Data.TOWERS[id].range == 0: p.luck = 1.0; p.worth = Data.TOWERS[id].get("worth", 0.0); l.append(p); continue          # a store, a wall: any place
			var n := 0.0
			if cools(id): for u in p.hits: n += cover.get(u, 0.0)
			else: for u in p.hits: n += mine.get(u, 0.0)
			p.luck = rng.randf_range(0.5, 1.0) if sk == "fair" else 1.0; p.worth = n if cools(id) else (worth(id, n) * share(id) + eats(id)) * by_law(id, g.w.h[p.cell]); if n > 0.0: l.append(p)
			if _blocks and steps(Data.shape(id))[p.cell.x & 1][p.turn].any(func(s): return _trail.has(p.cell + s)): p.luck *= 3.0
			if sk != "fair" and Sites.free_at(g, id, p.cell, p.turn): p.luck *= 1.4          # he takes a site along if the place is nearly as good
		l.sort_custom(func(a, b): return a.worth * a.luck > b.worth * b.luck); _best[id] = l.slice(0, 250)
## Every place of a tower from which it hits their road. digs: also those where one hexagon lies a step too high or too low.
func places(id: String, free: Dictionary, digs: bool) -> Array[Place]:
	var out: Array[Place] = []; var d: Dictionary = Data.TOWERS[id]; var st := steps(d.shape); var r := Tower.reach_of(id); var close: bool = d.kind in Tower.CLOSE; var lob: bool = d.kind in Tower.LOBS; var near: int = d.get("near", 0); var turns := [0, 1] if d.shape == "propeller" and not d.has("sees") else range(6); var size := Data.size(id); digs = digs and size > 2; var h: Dictionary = g.w.h
	for v: Vector2i in free:
		if _far.get(v, 99) > r + 5: continue
		var l: int = free[v]; var six: Array = st[v.x & 1]
		for t: int in turns:
			var off := NONE; var ok := true
			for s: Vector2i in six[t]:
				var x: int = free.get(v + s, -99)
				if x == l: continue
				if digs and absi(x - l) == 1 and off == NONE: off = v + s
				else: ok = false; break
			if not ok: continue
			var on: Array[Vector2i] = []; for s: Vector2i in six[t]: on.append(v + s)
			var was: int = h[off] if off != NONE else 0; if off != NONE: h[off] = l          # as it would lie
			var see: Dictionary = Tower.painted(g.w, id, on, t, r - int(d.range), _ever) if d.has("sees") else g.w.below(on, r, Hex.front(d.shape, t), d.arc, Tower.DROP) if d.kind == "pour" else g.w.beside(on, r, Hex.front(d.shape, t), d.arc) if close else g.w.reach(on, r, lob, Hex.guns(d.shape, on), Hex.front(d.shape, t), d.arc, near, _ever)
			if off != NONE: h[off] = was
			var p := Place.new(); for u in see: if _ever.has(u): p.hits.append(u)
			if p.hits.is_empty() and d.range > 0: continue
			p.id = id; p.cell = v; p.turn = t; p.dig = off; p.up = signi(l - was) if off != NONE else 0; out.append(p)
	return out
const NONE := Vector2i(-999, -999)
## What the towers do on each hexagon of road to everyone who walks there: frost holds him there half as long again.
func covered() -> Dictionary:
	var o := {}; var cold := {}
	for t: Tower in g.towers.values():
		if cools(t.id): cold.merge(t.cells); continue
		var mine := on_for(t.knows.keys() + can(t.id).filter(func(k): return k in ["dry", "bursts"])); var n := 0.0; for u in t.cells: n += mine.get(u, 0.0)
		if n > 0.0: var each: float = worth(t.id, n) * (1.0 if t.d.kind == "deed" else t.dmg() / t.d.dmg * t.d.cd / t.wait()) / maxf(n, 3.0) * FROST; for u in t.cells: if _on.has(u): o[u] = o.get(u, 0.0) + each * _on[u]
	for u in cold: o.erase(u)
	return o
## Somebody against whom only a few are any use ("for": "stealth" in the row) is worth as much as they are tonight. 1 for every other tower.
func share(id: String) -> float:
	var k: String = Data.TOWERS[id].get("for", ""); if k == "": return 1.0
	var some := 0.0; var all_ := 0.0; var l: Dictionary = g.count(g.day)
	for x: String in l: if Data.FOES.has(x): var hp_: float = l[x] * Data.FOES[x].hp; all_ += hp_; if k in Data.traits(x): some += hp_
	return some / maxf(all_, 1.0) * _more.get(k, 1.0)
## What a tower that takes a share of health (Blows.bite) is worth more on a night with great ones: so much of the health of the middle one of them a second, as long as somebody of that size is there.
var _eats := {}
func eats(id: String) -> float:
	var law := Tower.law_of(id); var d: Dictionary = Data.TOWERS[id]; var a: float = Tower.bite_of(d, law) / maxf(d.cd, 0.5) + Tower.gnaw_of(d, law)[0]; if a <= 0.0 or d.cd > 0.0 and id == "old_raven": return 0.0
	if _eats.get("day", -1) != g.day:
		var l: Dictionary = g.count(g.day); var n := 0.0; var hp_ := 0.0
		for x: String in l: if Data.FOES.has(x) and "big" in Data.traits(x): n += l[x]; hp_ += l[x] * Data.FOES[x].hp * g.tough()
		_eats = {"day": g.day, "worth": hp_ / maxf(n, 1.0) * minf(1.0, n * 0.12)}
	return a * _eats.worth
const FROST := 0.4
## It is worth what it does for the others.
static func cools(id: String) -> bool: return Data.TOWERS[id].kind == "frost"
static func sum(c: Dictionary) -> float:
	var n := 0.0; for k in c: n += c[k] * (4.0 if k == "silver" else 1.0)          # a silver is worth more than a coin of gold
	return n
## THE WEAKNESS of the mini boss of the next two nights, as the panel says it by day ("" else, --blind: never). Until a third of his castle answers it (a fair one: a quarter) he likes such a tower and such a step so much better.
func weak_now() -> String:
	if g.run == null or not g.run.long or has("blind"): return ""
	for n in range(g.day + 1, mini(g.day + 3, 50) + 1): var k: String = g.run.king_key(n); if k != "": return Kings.ALL[k].get("weak", "")
	return ""
func ready_for(weak: String) -> float:
	var all := 0.0; var fit := 0.0
	for t: Tower in g.towers.values(): var n := in_it(t); all += n; if Kings.is_so(weak, t.id): fit += n
	return fit / maxf(all, 1.0)
func tonight_weak() -> String: var k: String = g.run.king_key(g.run.past.size()) if g.run.long else ""; return Kings.ALL[k].get("weak", "") if k else ""
func sum_gold() -> float: return g.towers.values().reduce(func(a, t): return a + in_it(t), 0.0)
## The gold that lies in a tower.
func in_it(t: Tower) -> float: return Data.TOWERS[t.id].cost.get("gold", 0) * range(2, t.lvl + 1).reduce(func(a, i): return a + Data.LEVELS[i].cost, 1.0)
## The best use of the workers that are left: a place (Place) or a tower to make better (Tower), null if nothing can be paid. What it brings is weighed against its price, and every worker against the gold that lies about: who is rich builds big.
func best(sk: String, ids: Array) -> Variant:
	var weak := weak_now(); var likes := 1.0; if weak != "" and ready_for(weak) < (0.25 if sk == "fair" else 0.34): likes = 2.0 if sk == "fair" else 3.0
	var fair := sk == "fair"; var deep: float = mind.depth() if mind is Papa else 1.0; var hand: float = clampf(g.res.gold / maxf(g.workers, 1.0), 0.0, 900.0) * (0.35 if fair else 0.6); var top := 0.0; var out: Variant = null
	for t: Tower in g.towers.values():
		if t.lvl >= g.best_level() or not g.short_of(g.up_cost(t)) == "" or cools(t.id) or t.d.get("job", "") == "resources" or t.d.get("job", "") == "support" and t.lvl > 1: continue
		var mine := on_for(t.knows.keys()); var n := 0.0; for u in t.cells: n += mine.get(u, 0.0)
		if t.d.kind == "deed" and (t.d.dmg <= 0.0 or t.d.cd <= 0.0):          # a step makes a deed that strikes nobody about a third better
			var s_: float = worth(t.id, n) * share(t.id) * 0.35 * (likes if likes > 1.0 and Kings.is_so(weak, t.id) else 1.0) / (sum(g.up_cost(t)) + hand); if s_ > top: top = s_; out = t
			continue
		var now := t.dmg() / t.wait(); var then := t.dmg(t.lvl + 1) / t.wait(t.lvl + 1); var s: float = worth(t.id, n) * (then - now) / (t.d.dmg / t.d.cd) * (1.1 if t.lvl == 1 else 1.0) * deep * (rng.randf_range(0.4, 0.9) if fair else 1.0) * (likes if likes > 1.0 and Kings.is_so(weak, t.id) else 1.0) / (sum(g.up_cost(t)) + hand)
		if s > top: top = s; out = t
	for id: String in [] if full() else ids:
		if Data.tier(id) > g.rank_for(id) or not _best.has(id) or g.short_of(g.cost_of(id)) != "": continue
		var price := sum(g.cost_of(id)) + hand; var tried := 0; var have: int = g.towers.values().filter(func(t): return t.id == id).size()
		if have >= 2 and Data.TOWERS[id].get("job", "") in ["support", "resources"]: continue          # a third lantern or bowl brings him nothing
		for p: Place in _best[id]:
			var s: float = p.worth * p.luck / (price if p.dig == NONE else price + hand) * (1.0 if ids.size() == 1 else 1.0 - 0.04 * have) * (likes if likes > 1.0 and Kings.is_so(weak, id) else 1.0)
			if s <= top: break
			if p.dig != NONE and (g.workers < 2 or g.why_not("raise" if p.up > 0 else "lower", p.dig) != ""): continue
			if p.dig == NONE and g.w.occ.has(p.cell) or steps(Data.shape(id))[p.cell.x & 1][p.turn].any(func(q): return g.w.occ.has(p.cell + q)): continue
			tried += 1; if tried > 12: break
			if p.dig == NONE and g.why_not(id, p.cell, p.turn) != "": continue
			top = s; out = p; break
	return out
func do(x: Variant) -> bool:
	if x is Tower: var l: int = x.lvl; g.upgrade(x, pick_for(x)); return x.lvl > l
	if x.dig != NONE and not g.use("raise" if x.up > 0 else "lower", x.dig): return false
	return g.use(x.id, x.cell, x.turn)
## Which of the two of its next step: the good one thinks (Choices.wise), the fair one takes either, always the same in the same valley.
var kind := "good"
func pick_for(t: Tower) -> String:
	var told := arg("picks", ""); if t.picks.size() < told.length(): return told[t.picks.size()]          # --picks=aab: these and no others, to weigh one against the other (tools/table.py worth)
	if has("noshare"): for k: String in Ups.PICKS: if takes_share(Choices.row(t, k).get("does", {})): return Ups.PICKS.filter(func(x): return x != k)[0]
	if mind: return mind.pick(t)
	return Choices.wise(g, t) if kind != "fair" else Ups.PICKS[absi(hash([rng.seed, t.id, t.cell, t.picks.size()])) % 2]
## --like=owner: how the match of 24 December was played (tools/match.py), with the eyes of whichever bot it is: few towers made better and better, farms first and no mine before day 9, the trader for all that is missing, and no skill before day 9 (--study=soon: as soon as one can be paid).
var like := arg("like", "") == "owner"
const LIKE := {"farm": [0, 3, 4, 5, 8, 8, 8, 8, 8, 8, 8, 8], "mana_well": [1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2], "lumber_camp": [0, 0, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2], "mine": [0, 0, 0, 0, 0, 0, 0, 0, 4, 4, 4, 4], "towers": [2, 2, 2, 3, 3, 4, 6, 7, 7, 8, 9, 10]}
func full() -> bool: return mind.full() if mind is Papa else like and g.towers.size() >= LIKE.towers[mini(g.day, 11)]
## For the tests: the best place now for one of these towers, as [tower, cell, turn], [] if there is none.
func offer(sk: String, ids: Array) -> Array:
	look("fair" if sk == "fair" else "plain", ids); for id in ids: _best[id] = _best[id].filter(func(p): return p.dig == NONE)
	var x: Variant = best(sk, ids); return [x.id, x.cell, x.turn] if x is Place else []

# ------------------------------------------------------------------ a day
var wants := {}
## Works first, the castle's rank when it is time, then for every worker left whatever is worth most for its price: a new tower on its best place and turn, a better one, or ground dug level for a much better place.
func build(sk: String) -> void:
	if mind: kind = "good"; mind.morning(); mind.switches(); return
	kind = "fair" if sk == "fair" else "good"; for t: Tower in g.towers.values(): while t.owes(): g.pick_owed(t, pick_for(t))
	ally_pick(sk); decree_pick(sk); wager_pick(sk); var wise := sk != "fair"; var ids := [sk.trim_prefix("only-")] if sk.begins_with("only-") else Commanders.towers().filter(func(id): return not id in arg("without", "").split(",") and not (has("noshare") and takes_share(Data.TOWERS[id])) and not (id in Commanders.SHARED and has("own"))); if g.run and g.run.long and g.day > 12 and not sk.begins_with("only-"): ids = few(ids, 10 if sk == "fair" else 16)
	look(sk, ids.filter(func(id): return Data.tier(id) <= g.rank + 1)); var day: int = g.day
	if wise and day == 0: var x: Variant = best(sk, ids); if x: do(x)          # who holds the first night first
	works(sk); rise(sk, ids); house(sk); g.rethought()
	study(sk, true); skyward(sk, ids)
	if wise and g.rank > 1 and ids.any(cools) and g.towers.size() > 3: look(sk, ids.filter(func(id): return Data.tier(id) <= g.rank))          # what stands already decides where frost helps
	for i in 40:
		if g.workers <= 0:
			if g.can_hire() and g.res.gold >= Data.HIRE[0] + Data.HIRE[1] * g.hired + 150 and (wise or rng.randf() < 0.5): g.hire(); continue
			break
		if not wise and rng.randf() < 0.12: g.workers -= 1; continue          # one more pair of hands he did not think of
		var x: Variant = best(sk, ids)
		if x == null and g.run and g.run.long and g.res.gold > g.deal_price() + (380 if wise else 600) and swap(["wood", "stone", "mana"].reduce(func(a, b): return b if g.res[b] < g.res[a] else a)): continue          # nothing can be paid, yet gold lies about: in the long run anybody goes to the trader then
		if x == null or not do(x): break
		if g.rethought(): look(sk, ids.filter(func(id): return Data.tier(id) <= g.rank))          # some of tonight take another road now, because of what he has built: he sees it as the player does
	study(sk, false); for t: Tower in Deed.all(g): t.deed.pick = t.deed.wise()
	Deed.lend(g)
## Late in the long run there are fifty towers to choose from and five thousand hexagons: he thinks of some of them each day, never of all (and a run takes minutes, not an hour).
func few(ids: Array, n: int) -> Array:
	var r := RandomNumberGenerator.new(); r.seed = hash([g.run.seed_, g.day, 3]); var l: Array = Run.shuffled(ids.filter(func(id): return Data.tier(id) <= g.rank_for(id)), r); return l.slice(0, n)
## The dotted lines in the sky show him by day where they will fly tonight. A line on which no tower that strikes flyers reaches at least four hexagons gets one, where it reaches most of it for its gold. Three of four times a fair player sees that too. --sky=no: he only counts health, as before 25 December 2026 (afternoon).
const BARE := 4
func bare() -> Array:
	return _kinds.filter(func(q): return q[0][0] and q[1].keys().filter(func(v): return g.towers.values().any(func(t): return t.knows.has("air") and not aids(t.id) and t.cells.has(v))).size() < BARE)
func skyward(sk: String, ids: Array) -> void:
	if arg("sky", "") == "no" or full() or sk.begins_with("only-") or sk == "fair" and rng.randf() > 0.75: return
	for q: Array in bare():
		if g.workers <= 0 or not q in bare(): continue          # the tower of the line before may reach this one too
		var out: Place = null; var top := 0.0
		for id: String in ids:
			if not Traits.answers(id, "air") or not _all.has(id) or aids(id) or Data.tier(id) > g.rank_for(id) or g.short_of(g.cost_of(id)) != "": continue
			for p: Place in _all[id]:
				if p.dig != NONE: continue
				var n := p.hits.filter(func(v): return q[1].has(v)).size(); var s: float = worth(id, n) / sum(g.cost_of(id)); if n >= BARE and s > top and g.why_not(id, p.cell, p.turn) == "": top = s; out = p
		if out: do(out)
## When the castle is raised: as soon as it can be paid with a tower of the new tier beside it, not before the nights that ask for it. A fair player comes to it later.
func rise(sk: String, ids: Array) -> void:
	var c: Dictionary = g.rank_cost(); var wise := sk != "fair"; if c.is_empty() or g.workers < 2 or not g.run and g.day == 0 and not wise: return
	if ids.size() == 1 and Data.tier(ids[0]) <= g.rank: return
	var due: int = ([0, 0, 1, 3, 6] if wise else [0, 0, 2, 4, 7])[g.rank + 1] if g.run else g.rank - 1; due = maxi(due, g.rank_day()); if g.day < due: return
	for i in 4: for k in ["wood", "stone", "mana"]: if g.res[k] < c.get(k, 0) and g.res.gold > c.gold + g.deal_price() + 60 and g.can_trade(): swap(k)          # gold for what is missing
	if g.short_of(c) == "" and (g.res.gold - c.gold > 90 or g.day > due + 1) and (wise or rng.randf() < 0.7): g.raise_rank()
## A deal with the trader, counted for the report.
var swaps := {}
func swap(k: String) -> bool:
	var ok: bool = g.trade(k); if ok: swaps[k] = swaps.get(k, 0) + 1
	return ok
## The commander's skills, in the order in which he buys them. first: before the towers of the day, and then only one that is worth clearly more than its gold; afterwards with what is left, so that the next rank of the castle can still be paid. A fair player looks into the window now and then and takes the cheapest.
const STUDY := {"marshal": ["ranks", "drill", "menders", "toll", "vigil", "banner", "wall", "sanctuary", "dawnstar", "legion", "angel", "peace"], "thane": ["anvil", "loot", "forgeworks", "breakers", "scrap", "tinder", "oath", "spread", "overheat", "hoard", "blast", "wyrm"], "tollkeeper": ["coin", "purse", "book", "lantern", "feather", "seal", "scale", "hourglass", "chest", "raven", "gargoyle", "chain"], "admiral": ["seas", "pearls", "spray", "salt", "boots", "headwind", "shore", "landing", "undertow", "ride", "squall", "crab"], "druid": ["rings", "ivy", "prey", "windfall", "edge", "eyes", "herd", "overgrown", "long_roots", "owl", "wakes", "summers"]}
func study(sk: String, first: bool) -> void:
	if arg("gift", "") and g.skills.is_empty(): g.skills = Array(arg("gift", "").split(",")); g.uphold()          # --gift=angel: what one skill alone is worth
	if like and arg("study", "") != "soon" and g.day < 8: return
	if arg("study", "") == "no" or first and g.towers.size() < 4 or sk == "fair" and (first or rng.randf() > 0.4): return
	var next: Dictionary = g.rank_cost(); var keep := 0.0 if sk == "fair" else 60.0 if first else minf(next.get("gold", 0), 40.0 * g.day)
	for turn in 1 if sk == "fair" else 3:
		var own: Array = STUDY[g.commander]; for a: Dictionary in Commanders.allies: own = own.slice(0, 6) + Alliance.skills(a).map(func(s): return s.id) + own.slice(6)          # what an ally lends, in the middle of his own
		var l: Array = own.filter(func(id): return id in Skills.can_learn(g) and g.res.gold - Commanders.skill(g.commander, id).cost.gold >= keep)
		if first: l = l.filter(func(id): return stronger(id) > 1.4 * Commanders.skill(g.commander, id).cost.gold)
		if l.is_empty(): return
		if sk == "fair": l.sort_custom(func(a, b): return Commanders.skill(g.commander, a).cost.gold < Commanders.skill(g.commander, b).cost.gold)
		Skills.learn(g, l[0])
## What a skill is worth in gold: so much stronger the towers that stand, or what it brings in until the last night (half of it, for it comes late).
func stronger(id: String) -> float:
	var d: Dictionary = Commanders.skill(g.commander, id).does; var o := 0.0; var more: float = d.get("dmg", 1.0) / d.get("wait", 1.0) - 1.0 + (d.get("beside", 1.0) - 1.0) * 0.7 + d.get("many", 0.0) * floorf(g.towers.size() / 4.0) + (0.15 if d.has("vs") else 0.0)
	for t: Tower in g.towers.values(): if Data.tier(t.id) <= d.get("tier", 9) and (not d.has("who") or t.id in d.who): o += more * Data.TOWERS[t.id].cost.get("gold", 0) * (1.0 + 0.7 * (t.lvl - 1))
	var left: int = g.nights() - g.day; var gates: int = g.w.land.spawn.size()
	if d.has("bounty"): o += 40.0 * left
	if d.has("toll"): o += 0.5 * d.toll * gates * left
	if d.has("up_gold"): o += 25.0 * left
	if d.has("angel") or d.has("wyrm"): o += 120.0 * g.day          # they strike harder and harder with the nights
	if d.has("bow"): o += 25.0 * g.day
	if d.has("fee"): o += 25.0 * left
	if d.has("interest"): o += 8.0 * left
	if d.has("vault"): o += minf(0.3, d.vault * floorf(g.res.get("silver", 0) / 5.0)) * g.towers.values().reduce(func(a, t): return a + Data.TOWERS[t.id].cost.gold * (1.0 + 0.7 * (t.lvl - 1)), 0.0)
	if d.has("notice") or d.has("gargoyle"): o += 80.0 * g.day
	if d.has("sanctuary"): o += 60.0 * g.day
	if d.has("pearls"): o += 30.0 * left
	for k: String in ["spray", "boots", "undertow", "seas", "headwind", "landing", "salt"]: if d.has(k): o += 45.0 * g.day
	if d.has("shore"): o += 0.15 * g.towers.values().filter(func(t): return Tide.ashore(g, t)).reduce(func(a, t): return a + Data.TOWERS[t.id].cost.get("gold", 0) * (1.0 + 0.7 * (t.lvl - 1)), 0.0)
	if d.has("squall") or d.has("ride") or d.has("crab"): o += 100.0 * g.day
	if d.has("grow") or d.has("summers"): o += (0.02 if d.has("grow") else 0.05) * left * all_gold()
	if d.has("wooded"): o += 0.15 * all_gold(g.towers.values().filter(func(t): return Grove.wooded(g, t)))
	if d.has("windfall"): o += 18.0 * left * g.works.values().filter(func(x): return x.id == "lumber_camp").size()
	if d.has("ivy") or d.has("grass"): o += 45.0 * g.day
	if d.has("old") or d.has("finish"): o += 0.10 * all_gold()
	if d.has("owl") or d.has("wakes"): o += 100.0 * g.day
	return o
## What the towers have cost, those of a higher level more.
func all_gold(l: Array = g.towers.values()) -> float: return l.reduce(func(a, t): return a + Data.TOWERS[t.id].cost.get("gold", 0) * (1.0 + 0.7 * (t.lvl - 1)), 0.0)
## --ally=thane: always him if he is offered, --ally=none: never anybody. Else a good player takes whoever answers most of what comes, a fair one any.
func ally_pick(sk: String) -> void:
	if not g.run: return
	if g.run.calls:
		var l: Array = g.run.calls; var want := arg("ally", ""); if want == "none": g.run.calls = []; return
		var i := l.find_custom(func(x): return x.who == want)
		if i < 0 and sk != "fair": var n := l.map(func(x): return Alliance.answers(g, x.who, g.run.foretell(3)).size()); i = n.find(n.max())
		if i < 0: var r := RandomNumberGenerator.new(); r.seed = hash([g.run.seed_, g.day, 6]); i = r.randi() % l.size()
		g.run.ally(i)
	var who := Alliance.homeless(g); if who == "": return
	var road := roads_ever(); var at := Alliance.place_for(g, Alliance.seat(who), road); if at.is_empty(): at = Alliance.place_for(g, Alliance.seat(who))
	if at: Alliance.place(g, Alliance.seat(who), at[0], at[1])
## He raises the house up to the castle's rank, once there is enough left for a tower.
func house(sk: String) -> void:
	for a: Dictionary in Commanders.allies:
		var t := Alliance.house(g, a.who); if not t or t.lvl >= g.rank or g.workers < 2: continue
		var c := Alliance.price(t.lvl + 1, g.rules().get("ranks", Data.RANKS)); for i in 3: for k in ["wood", "stone", "mana"]: if g.res[k] < c.get(k, 0) and g.res.gold > c.gold + g.deal_price() + 60 and g.can_trade(): g.trade(k)
		if g.res.gold - c.gold > 60 and (sk != "fair" or rng.randf() < 0.6): Alliance.raise(g, t) if Alliance.why_not_raise(g, t) == "" else false
## The decree of the morning: a good player takes the one that touches most of the towers he has standing, the Tithe (the Toll Keeper her Grave Tax) if none does; a fair one takes any, the same for the same seed.
func decree_pick(sk: String) -> void:
	if not g.run or g.run.asked.is_empty(): return
	decrees_again(sk); var l: Array = g.run.asked; if sk == "fair": var r := RandomNumberGenerator.new(); r.seed = hash([g.run.seed_, g.day, 5]); g.run.enact(l[r.randi() % l.size()]); return
	var n := func(k: String) -> int: return g.towers.values().filter(func(t): return Tower.touches(Data.DECREES[k], t.id, g.w.h[t.cell])).size()
	var top: String = l.reduce(func(a, b): return b if n.call(b) > n.call(a) else a); g.run.enact(top if n.call(top) > 0 else "dues" if "dues" in l else "tithe" if "tithe" in l else top)
## The wager of the evening. --wager=wise (as without it): he takes it while the castle is whole and hardly anybody came through last night, and none of that kind. always, never.
func wager_pick(_sk: String) -> void:
	if not g.run: return
	var w := Wager.now(g.run); if w.is_empty() or w.on: return
	var how := arg("wager", "wise"); chosen.offered = chosen.get("offered", 0) + 1; if how == "never" or how == "wise" and (g.hp < 60.0 or g.night_lost > 8.0 or Wager.through(g, w.foe) > 0): return
	chosen.taken = chosen.get("taken", 0) + 1; Wager.press(g)
## Three others. --reroll=wise (as without it): for the decrees if none of them helps a tower that stands, for the land if nothing on it is what he needs, and only if a tower can still be paid after it. never.
func to_spare() -> bool: return arg("reroll", "wise") != "never" and g.res.gold >= Reroll.price(g.run) + 100
func decrees_again(_sk: String) -> void:
	if not to_spare() or not Reroll.can(g.run) or g.run.asked.any(func(k): return g.towers.values().any(func(t): return Tower.touches(Data.DECREES[k], t.id, g.w.h[t.cell]))): return
	if Reroll.decrees(g.run): chosen.decrees = chosen.get("decrees", 0) + 1
func land_again(sk: String) -> void:
	if mind and sk != "good": mind.land_again(); return
	if not to_spare() or Reroll.done(g.run): return
	var gr: Grow = g.run.grow; var need := Goods.short(gr); var off := gr.offers()
	if off.size() < 3 or gr is Roads3 and gr.mouths().size() < 2 or Array(off).any(func(k): return Grow.card_of(k).role == "join" if gr is Roads3 else need == "" or Goods.gives(k, need) >= (Goods.PATCH if need == "wheat" else 2)): return
	var probe := gr.clone(); probe.pass_over(off); if probe.offers().size() == 3 and Reroll.land(g.run): chosen.land = chosen.get("land", 0) + 1
var chosen := {}                  ## what he did with wagers and rerolls in this run
## What the decrees make of a tower's worth on ground of that height.
static func by_law(id: String, height: int) -> float: var o := Tower.law_of(id, height); return o.get("dmg", 1.0) / o.get("wait", 1.0) * (1.0 + 0.4 * o.get("splash", 0.0))
func works(sk: String) -> void:
	if arg("share", ""): work_share(float(arg("share", "0"))); return
	var wise := sk != "fair"; var day: int = g.day; var have := {}; for x in g.works.values(): have[x.id] = have.get(x.id, 0) + 1
	var want := {"farm": mini(1 + day, 4) if wise else mini(1 + day / 2, 4), "mana_well": mini(1 + day / 4, 2) if day > 0 else 0, "lumber_camp": mini(1 + day / 3, 2), "mine": mini((2 + day) / 3, 3)}; var made := 0
	if g.run and g.run.long: want = {"farm": mini(1 + (day if wise else day / 2), g.rules().farms[mini(Long.chapter(day + 1), 4)]), "mana_well": mini(1 + day / 5, 6) if day > 0 else 0, "lumber_camp": mini(1 + day / 4, 5), "mine": mini((2 + day) / 3, 3 + day / 7)}
	if g.run and g.run.long: for q in [["wood", "lumber_camp"], ["mana", "mana_well"], ["stone", "mine"]]: if g.res[q[0]] > 700: want.erase(q[1])          # nobody digs for more of what lies about
	if not g.run: want = {"farm": 1 + day} if day < 2 else {}
	if like: for k in want: want[k] = LIKE[k][mini(day, 11)]
	var lack := ""          # gold lies about and one thing is missing for everything: anybody sees that and builds against it
	if g.run and g.res.gold > 420 and day > 1 and not like:
		var least := 110.0
		for q in [["wood", "lumber_camp"], ["mana", "mana_well"], ["stone", "mine"]]: if g.res[q[0]] < least and have.get(q[1], 0) < (9 if g.run.long else 5): least = g.res[q[0]]; lack = q[1]
		if lack: want[lack] = have.get(lack, 0) + 1
	var row := ["farm", "mine", "lumber_camp", "mana_well"]; if lack: row.erase(lack); row.push_front(lack)
	if day < (g.nights() - 1): for id in row:
		if made >= (4 if like else 2 if wise else 1) or g.workers < 2: break
		if have.get(id, 0) >= want.get(id, 0) or (not wise and id != lack and rng.randf() < 0.3): continue
		var v := spot_for(id); if v.x > -900 and g.use(id, v): made += 1
	if Commanders.ALL[g.commander].get("silver", false) and g.run: purses(wise)
	for i in 6:          # the trader: too much gold and one thing short of what the next tower needs
		var few := ""; var least := 90.0; for k in ["wood", "stone", "mana"]: if g.res[k] < least: least = g.res[k]; few = k
		if not g.run or few == "" or g.res.gold < g.deal_price() + (300 if like else 380 if wise else 700) or (not wise and not like and rng.randf() < 0.4) or not swap(few): break
## Silver has no works, only towers that bring it: the Toll Keeper's bowl on the second day and a cart on the third and the sixth, or she can never pay for her great houses. A fair player finds the cart, later, and not the bowl.
const PURSES := {"offering_bowl": [1], "burial_cart": [2, 5]}
func purses(wise_: bool) -> void:
	if g.day >= g.nights() - 3 or g.towers.size() < 2 or g.res.get("silver", 0) > 40: return          # enough lies about
	for id: String in PURSES:
		var due: int = PURSES[id].filter(func(n): return g.day >= n + (0 if wise_ else 2)).size(); if not wise_ and id == "offering_bowl" or g.towers.values().filter(func(t): return t.id == id).size() >= due or not _best.has(id) or g.workers < 1 or g.short_of(g.cost_of(id)) != "": continue
		var l: Array = _best[id].filter(func(q): return q.dig == NONE); if id == "offering_bowl": l.sort_custom(func(a, b): return _far.get(a.cell, 99) > _far.get(b.cell, 99))          # it needs no road: not where a tower would like to stand
		for q: Place in l.slice(0, 40): if g.why_not(id, q.cell, q.turn) == "" and do(q): break
## --share=0.5: a player with one plan, so much of each morning's gold goes into works and the rest into towers; 0 = nothing but towers. The last day it all goes into towers.
var paid_works := 0
func work_share(k: float) -> void:
	if g.day >= g.nights() - 1: return
	var may: float = g.res.gold * k; var row := ["farm", "mine", "lumber_camp"] + (["mana_well"] if g.run else []); var miss := 0
	for i in 12:
		if g.workers < 2 or miss >= row.size(): break
		var id: String = row[i % row.size()]; var c: int = g.cost_of(id).gold; var v := spot_for(id)
		if c > may or v.x < -900 or not g.use(id, v): miss += 1; continue
		may -= c; paid_works += c; miss = 0
func spot_for(id: String) -> Vector2i:
	var top := NONE; var bs := -INF; var need: String = {"lumber_camp": "forest"}.get(id, "")
	for v: Vector2i in g.w.h:
		if g.w.fixed.has(v) or g.w.occ.has(v) or g.w.h[v] < 0: continue
		var s := -0.02 * Hex.dist(v, g.w.land.castle) + 9.0 * float(_trail.has(v))
		if id == "mine": s += g.w.faces(v)
		elif id == "farm": s += 0.5 * g.w.golden(v)
		elif need != "": s += g.w.near(v, func(u): return g.w.feat.get(u, "") == need)
		if s > bs and g.why_not(id, v) == "": bs = s; top = v
	return top
## The three days of the first valley, also for the click tests.
static func days(g_: Node3D, sk: String, rng_: RandomNumberGenerator) -> void:
	if sk == "none": return
	if sk == "random":
		var cells: Array = g_.w.h.keys(); var ids := Data.TOWER_IDS + Data.WORK_IDS; for i in 200: if g_.workers > 0: g_.use(ids[rng_.randi() % ids.size()], cells[rng_.randi() % cells.size()], rng_.randi() % 6)
		return
	var b: Node = load("res://scripts/bot.gd").new(); b.g = g_; b.rng = rng_; b.build(sk); b.free()
## While the enemies come: what they leave behind goes into better towers, once a second. A good player keeps back what the next rank of the castle takes when that is due in the morning; a fair one looks only now and then.
func by_night(sk: String) -> void:
	if mind: mind.night(); return
	if sk == "fair" and rng.randf() > 0.05: return
	var next: Dictionary = g.rank_cost(); var due: bool = sk != "fair" and g.run != null and not next.is_empty() and g.day + 1 >= maxi([0, 0, 1, 3, 6][g.rank + 1], g.rank_day()); var x: Variant = best(sk, [])
	if x is Tower and (not due or g.res.gold - g.up_cost(x).gold >= next.gold): g.upgrade(x, pick_for(x))
## One night to its end. Gives back how many seconds it took.
const STEP := 1.0 / 15
## Those who leave the paved road (climb or float), over a whole run: [how many came, how many got through, steps of their ways, steps of the paved road from there, hexagons beside the pavement].
var _off := {}
func tally() -> void:
	for q: Array in g.queue:
		var d: Dictionary = Data.FOES[q[1]]; if d.climb != 2 and not d.get("float", false): continue
		var c: Array = _off.get_or_add(q[1], [0, 0, 0, 0, 0]); var p: Array = g.way(q[2], d.climb, d.get("float", false), q[6] if q.size() > 6 else 0); var on := {}; for b in 2: for v in g.way(q[2], 1, false, b): on[v] = true
		c[0] += 1; c[2] += p.size(); c[3] += g.way(q[2]).size(); c[4] += p.filter(func(v): return not on.has(v)).size()
## later: upgrades of a match that was really played, each at its second of the night (replay).
var over_ := 0.0          ## seconds of the night with more than 150 of them
var crowd_ := 0          ## the most who were on the land at once
var oil := 0.0          ## what his own towers took from the castle at dusk (a lantern, a bowl): no enemy did that
func fight(sk: String, later := []) -> float:
	var was_: float = g.hp; g.start_night(); oil = was_ - g.hp; crowd_ = 0; over_ = 0.0; if g.run: tally()
	var t := 0.0; var k := 0; var great := {}; fell = []
	while g.state == g.NIGHT and t < 500:
		g.step(STEP); t += STEP; k += 1; crowd_ = maxi(crowd_, g.foes.size()); over_ += STEP if g.foes.size() > 150 else 0.0
		for f: Foe in g.foes: if f.tag == "boss" or "big" in f.d.get("traits", []):          # from his first wound on: how long do the great ones hold out?
			if f.hp < f.full and not great.has(f): great[f] = [t, f.kind, f.tag == "boss", 0.0]
			if great.has(f): great[f][3] = t
		for f: Variant in great.keys(): if not is_instance_valid(f) or f.dead or not f in g.foes: fell.append([great[f][1], great[f][2], great[f][3] - great[f][0]]); great.erase(f)
		if Foe.where_on and k % 5 == 0: watch()
		if k % 15 == 0 and not sk in ["none", "random", ""] and not has("rest"): by_night(sk)
		while later and g.night_t >= later[0].night: better(later.pop_front())
	return t
## Three times a second: how many walk, and how many of them stand where no tower that fights could reach them. By night [walking, out of reach].
var walk := [0, 0]
func watch() -> void:
	if walk[0] == 0: _held = {}; for t: Tower in g.towers.values(): if t.d.dmg > 0.0: for v in t.cells: _held[v] = _held.get(v, 0) | (2 if t.knows.has("air") else 1)
	for f: Foe in g.foes: if not f.at_gate: walk[0] += 1; walk[1] += int(_held.get(f.cell, 0) == 0 or f.air and _held.get(f.cell, 0) < 2)
var _held := {}
## How the harm of a night lies: the share of the best tower, the towers that did nothing, the share of the best twelve hexagons of one road that follow each other, the share of the roads no tower reaches, and the share of the time the enemies walk there.
func lie_of_harm() -> Dictionary:
	var by: Array = g.towers.values().filter(func(t): return t.d.dmg > 0.0).map(func(t): return t.dealt - t.get_meta("horn", 0.0)); var all: float = by.reduce(func(a, x): return a + x, 0.0); var hit: float = Foe.where.values().reduce(func(a, x): return a + x, 0.0); var best12 := 0.0; var bare := {}; var on := {}; var deep := []          # deep: so many hexagons from their gate half of the harm is done, and nine tenths
	for i in g.w.land.spawn.size():
		var way: Array = g.way(i); for v in way: on[v] = true; if _held.get(v, 0) == 0: bare[v] = true
		var near: Array = way.map(func(v): return 0.0); var where := {}; for j in way.size(): where[way[j]] = j
		for v: Vector2i in Foe.where:          # who flies or climbs beside the road counts for the hexagon of the road that is next to him
			if where.has(v): near[where[v]] += Foe.where[v]; continue
			for q: Array in Hex.near(v.x & 1, 2): if where.has(v + q[1]): near[where[v + q[1]]] += Foe.where[v]; break
		if i == 0: var all_: float = near.reduce(func(a, x): return a + x, 0.0); var sum := 0.0; for j in way.size(): sum += near[j]; if deep.size() < 2 and sum >= all_ * [0.5, 0.9][deep.size()]: deep.append(j); if deep.size() < 2 and sum >= all_ * [0.5, 0.9][deep.size()]: deep.append(j)
		for j in maxi(1, way.size() - 11): best12 = maxf(best12, near.slice(j, j + 12).reduce(func(a, x): return a + x, 0.0))
	return {"best": roundi(100.0 * by.max() / maxf(all, 1.0)) if by else 0, "still": by.filter(func(x): return x <= 0.0).size(), "guns": by.size(), "zone": roundi(100.0 * best12 / maxf(hit, 1.0)), "bare": roundi(100.0 * bare.size() / maxf(on.size(), 1.0)), "free": roundi(100.0 * walk[1] / maxf(walk[0], 1.0)), "road_all": on.size(), "deep": deep, "five": by.filter(func(x): return x >= 0.05 * all and x > 0.0).size()}
var fell := []          ## of this night: [kind, is he the king, seconds from the first wound to his end (or the castle)]
func great_ones() -> String:
	var l: Array = fell.filter(func(x): return not x[1]).map(func(x): return x[2]); l.sort(); var kings: Array = fell.filter(func(x): return x[1]).map(func(x): return "king %.0f s" % x[2]); if g.run.long and g.run.boss_past: kings.append("(left with %s)" % " ".join(g.run.boss_past.map(func(k): return "%d%%" % (100 * k))))
	return " ".join(kings + (["%d great %.0f s" % [l.size(), l[l.size() / 2]]] if l else []))
## Does it take a share of health, by itself or by one of its picks? --noshare: never such a one.
static func takes_share(d: Dictionary) -> bool: return d.has("bite") or d.has("gnaw")
func held() -> String:
	var o := {}; for x: Tower in g.towers.values(): var k: String = x.id + ("" if x.lvl == 1 else str(x.lvl)); o[k] = o.get(k, 0) + 1
	return " ".join(o.keys().map(func(k): return "%s×%d" % [k, o[k]]))
## Tonight's leaks, all gates together: {"troll": 2, "boss": 1}.
func came_through() -> Dictionary:
	var o := {}; for k: String in g.leaks: var i := k.get_slice("/", 1); o[i] = o.get(i, 0) + g.leaks[k]
	return o
func by_tower() -> String:
	var by := {}; for x: Tower in g.towers.values(): by[x.id] = by.get(x.id, 0.0) + x.dealt
	var all: float = maxf(sum(by), 1.0); var l := by.keys(); l.sort_custom(func(a, b): return by[a] > by[b]); return " ".join(l.map(func(x): return "%s %d%%" % [x, 100 * by[x] / all]))

# ------------------------------------------------------------------ the first valley
func first_valley() -> void:
	for sk in arg("skill", "none,random,fair,good").split(","):
		for sd in range(int(arg("seed", "1")), int(arg("seed", "1")) + int(arg("runs", "1"))):
			rng.seed = sd; seed(sd); clear(); g.w = World.new(); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD; g.morning = g.save(); _land = 0; var log_ := []; var only: bool = sk.begins_with("only-"); var paid := 0.0
			for n in 3:
				if only: g.hp = 9999.0; if n == 0: g.rank = 4; paid = spend(sk.trim_prefix("only-"), float(arg("purse", "700")))
				if not only: days(g, sk, rng)
				var before: float = g.hp; var t := fight("" if only else sk)
				log_.append("night %d: castle %d->%d in %ds, slain %d/%d, rank %d [%s] left %s" % [n + 1, before, g.hp if g.state == g.OVER else g.held_with, t, g.slain, g.total, g.rank, held(), g.res])
				if g.hp <= 0: log_.append("    still standing: %s" % ", ".join(g.foes.filter(func(f): return not f.dead).map(func(f): return "%s %d%%" % [f.kind, 100 * f.hp / f.full])))
				if g.state != g.BUILD: break
			if only: var all := dealt(); print("WORTH %s: %d towers for %d, %d damage in three nights, %d for every 100 paid" % [sk, g.towers.size(), paid, all, all * 100 / maxf(paid, 1)])
			print("RESULT %s seed %d: %s, %s" % [sk, sd, "WON" if g.hp > 0 and g.state == g.OVER else "LOST", by_tower()]); for l in log_: print("   ", l)
## --replay=<match.jsonl>[,<match.jsonl>]: the towers and works of a match that was really played, on the same days, under today's numbers (first valley only). What they cost today is paid; what cannot be paid is told. Upgrades by night come at their second; the powers that old matches still cast are passed over. --then=fair: the days after the last one that was played are built by that bot (else nothing new is built); --but=farm,farm: these works as well, on the first day.
func better(q: Dictionary) -> bool:
	var t: Tower = g.towers.get(Vector2i(int(q.at[0]), int(q.at[1]))); if t == null: return true
	var was: int = t.lvl; g.upgrade(t, q.get("pick", "a")); return t.lvl > was
func replay() -> void:
	for path in arg("replay", "").split(","):
		var tries := [[]]; var f := FileAccess.open(path, FileAccess.READ); if f == null: print("REPLAY cannot read ", path); continue
		while not f.eof_reached():
			var line := f.get_line(); if line.strip_edges() == "": continue
			var l: Variant = JSON.parse_string(line); if not l is Dictionary: print("REPLAY cannot read a line of ", path); continue
			if l.what == "again": tries.append(tries[-1].filter(func(q): return q.day < l.day)); continue
			if l.what in ["build", "better", "rank", "horn", "dig", "down", "hire", "switch"]: tries[-1].append(l)
		for k in tries.size():
			seed(1); clear(); g.w = World.new(); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD; g.morning = g.save(); var log_ := []; var days_ := 0; for q in tries[k]: days_ = maxi(days_, int(q.day))
			for n in 3:
				var no := []; var later := []
				for q: Dictionary in tries[k].filter(func(x): return int(x.day) == n + 1):
					if q.has("night"): later.append(q); continue
					var v := Vector2i(int(q.at[0]), int(q.at[1])) if q.get("at", []) else NONE
					if q.what in ["build", "dig"] and not g.use(q.id, v, int(q.get("turn", 0))): no.append(q.id)
					if q.what == "better" and not better(q): no.append("better " + q.id)
					if q.what == "rank" and not g.raise_rank(): no.append("rank")
					if q.what == "switch": var t_: Tower = g.towers.get(v); if t_ and t_.deed: t_.deed.pick = int(q.to); Deed.lend(g)
					if q.what == "hire": var hands_: int = g.workers; g.hire(); if g.workers == hands_: no.append("hire")
					if q.what == "down" and not g.w.occ.has(v): no.append("down")
					elif q.what == "down": g.remove(v)
				if n == 0: for id in arg("but", "").split(",", false): var at := spot_for(id); if not g.use(id, at): no.append(id)
				if n >= days_ and arg("then", ""): rng.seed = int(arg("dice", "5")); days(g, arg("then", ""), rng)
				var before: float = g.hp; var left: Dictionary = g.res.duplicate(); var t := fight("", later)
				log_.append("night %d%s: castle %d->%d in %ds, slain %d/%d [%s] unspent %s%s" % [n + 1, "" if n < days_ else " (day by the bot)" if arg("then", "") else " (nothing new built)", before, g.hp if g.state == g.OVER else g.held_with, t, g.slain, g.total, held(), "/".join(left.values()), " COULD NOT: %s" % ", ".join(no) if no else ""])
				if g.state != g.BUILD: break
			print("REPLAY %s try %d: %s" % [path.get_file().trim_suffix(".jsonl"), k + 1, "WON" if g.hp > 0 and g.state == g.OVER else "LOST"]); for l in log_: print("   ", l)
## How much of tonight's damage fell on the best eight hexagons of road together, in percent: does one place do everything?
func zone() -> int:
	var l: Array = Foe.where.values(); l.sort(); var all: float = l.reduce(func(a, b): return a + b, 0.0); return int(100.0 * l.slice(-8).reduce(func(a, b): return a + b, 0.0) / maxf(all, 1.0))
func dealt() -> float: return g.towers.values().reduce(func(a, t): return a + t.dealt, 0.0)
## So much money for one tower alone, the best places first (each a little further from the last). Gives back what was paid.
func spend(id: String, purse: float, level := 1) -> float:
	var paid := 0.0; look("plain", [id])
	for i in 60:
		g.workers = 99; g.res.silver = 9999; for k in Data.RES: g.res[k] = 99999
		var x: Variant = null; for p: Place in _best[id]: if p.dig == NONE and g.why_not(id, p.cell, p.turn) == "": x = p; break
		var price := sum(g.cost_of(id)); if x == null or paid + price * 0.5 > purse: break
		g.use(id, x.cell, x.turn); paid += price; var t: Tower = g.towers[x.cell]; while t.lvl < level: paid += sum(g.up_cost(t)); g.workers = 99; g.upgrade(t, pick_for(t))
	return paid
func clear() -> void:
	for x in g.towers.values(): x.free()
	for x in g.foes: x.free()
	for x in g.shots: x.node.free()
	for x in g.works.values(): x.node.free()
	g.towers.clear(); g.works.clear(); g.foes.clear(); g.shots.clear(); g.queue.clear(); g.stats = {"gold": 0, "slain": 0}

# ------------------------------------------------------------------ does a large tower find a place?
## --fits [--seed=n --runs=n --mornings=5,8 --towers=cannon,spire]: valleys that a fair player builds in, taking the cards as they come. On those mornings: where would each large tower stand and hit so many hexagons of road (USEFUL)? as the land lies, and with one hexagon raised or lowered. places = first hexagon and turn; spots = without the turns; one = how many of these spots take it at one single turn; best = places that hit at least two thirds of what the best one hits. --kept=<file.run>: in a run somebody has played instead, as it stands.
const USEFUL := {"knight": 3, "drill_ring": 1}          ## hexagons of road within reach; else one more than its range, five at most
func fits() -> void:
	var ids := Array(arg("towers", "knight,trebuchet,spire,cannon,bastion,cathedral,colossus").split(",")); var on: Array = Array(arg("mornings", "5,8").split(",")).map(func(x): return int(x))
	for sd in range(int(arg("seed", "1")), int(arg("seed", "1")) + int(arg("runs", "1"))):
		rng.seed = sd * 7919; seed(sd); clear(); var old: Dictionary = Run._read(arg("kept", "")) if arg("kept", "") else {}
		if old: g.run = Run.new(); g.w = g.run.open(g, old); g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.restore(old.now); g.state = g.BUILD; g.run.uphold(); on = [g.day + 1]
		else: open_run(sd)
		while g.day < on.max():
			if g.state == g.LAND: var c := land_for("fair"); g.take_land(c[0], c[1], c[2], c[3])
			if g.day + 1 in on:
				_land = 0; look("good", ids); var says := []
				for id: String in ids:
					var good: Array = _all[id].filter(func(p): return p.hits.size() >= USEFUL.get(id, mini(Data.TOWERS[id].range + 1, 5)) and steps(Data.shape(id))[p.cell.x & 1][p.turn].all(func(q): return not g.w.occ.has(p.cell + q)))
					var flat: Array = good.filter(func(p): return p.dig == NONE); var dug: Array = good.filter(func(p): return p.dig != NONE and g.why_not_dig("raise" if p.up > 0 else "lower", p.dig) == "")
					var by := {}; for p: Place in flat: var m := (Hex.middle(Hex.stand(Data.shape(id), p.cell, p.turn)) * 1.2).round(); by[m] = by.get(m, 0) + 1
					var most: int = flat.reduce(func(a, p): return maxi(a, p.hits.size()), 0); says.append("%s %d/%d/%d/%d/%d" % [id, flat.size(), by.size(), by.values().count(1), dug.size(), flat.filter(func(p): return p.hits.size() * 3 >= most * 2).size()])
				print("FITS seed %d day %d hexagons %d towers %d works %d: %s" % [sd, g.day + 1, g.w.h.size(), g.towers.size(), g.works.size(), " ".join(says)])
			if g.day + 1 >= on.max(): break
			build("fair"); g.hp = 9999.0; fight("fair")
# ------------------------------------------------------------------ what each tower is worth
## In valleys grown as far as that night, one tower at a time. frost is judged by what it does for others: the same battery with it and without.
func table() -> void:
	var level := int(arg("level", "1")); var ids := Array(arg("towers", ",".join(Data.TOWER_IDS.filter(func(x): return not Data.TOWERS[x].get("draft", false)))).split(","))
	for sd in range(int(arg("seed", "1")), int(arg("seed", "1")) + int(arg("runs", "1"))):
		rng.seed = sd; seed(sd); clear(); open_run(sd)
		for night: int in Array(arg("nights", "3,8").split(",")).map(func(x): return int(x)):
			while g.run.added() < (night - 1) / 2: var c := land_for("good"); g.state = g.LAND; g.take_land(c[0], c[1], c[2], c[3])
			var bare: Dictionary = g.w.h.duplicate(); var purse := float(arg("purse", "0")); if purse == 0.0: purse = 500.0 + 150.0 * night
			for id: String in ids:
				var paid := 0.0; var got := 0.0; var note := ""
				for with in ([0, 1] if aids(id) else [1]):
					clear(); g.w.put_back(bare); g.day = night - 1; g.rank = 4; g.state = g.BUILD; g.hp = 99999.0; g.run.settle(g.w); g.run.past.resize(g.day); g.run.past.fill(""); g.run.skipped()
					var all_: float = g.run.plan(night).groups.reduce(func(a, q): return a + q[2] * Data.FOES[q[1]].hp, 0.0) * g.run.plan(night).tough; g.run.plan(night).tough *= purse * 150.0 / all_          # as many as always, but so healthy that nobody runs out of enemies
					var other := 0.0; if aids(id): for k in ["ballista", "mangonel", "archer"]: other += spend(k, purse * 0.35)
					var n0: int = g.towers.size(); if with: paid = spend(id, minf(purse, 1000.0) if aids(id) else purse, level); Deed.lend(g)
					var n: int = g.towers.size() - n0; var n_road := 0.0; for t: Tower in g.towers.values().slice(n0): for u in t.cells: n_road += _on.get(u, 0.0)
					seed(sd * 100 + night); var t := fight(""); var all := dealt(); got += all if with else -all; note = "%d on %d hexagons, %.1f of road each, night of %d s" % [n, n * Data.size(id), n_road / maxf(n, 1), t]
				print("WORTH %s night %d seed %d: %d paid, %d damage of %d, %d for every 100 | %s" % [id, night, sd, paid, got, purse * 150.0, got * 100 / maxf(paid, 1), note])
func open_run(sd: int) -> void:
	g.run = Run.new(); g.w = g.run.open(g, {"seed": sd, "level": Roads3.LEVEL if has("three") else Long.LEVEL if has("fifty") else "", "home": arg("home", ""), "sites": arg("sites", "") != "no", "goods": arg("goods", "") != "no"}); Commanders.allies = g.run.allies; g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD; _land = 0; g.run.uphold(); Sites.look(g)          # --sites=no: a valley without the old sites
	g.run.commander = g.commander          # else it deals the Marshal's decrees to everybody: in the game the title says who leads

# ------------------------------------------------------------------ runs
func valleys() -> void:
	var from := int(arg("seed", "1"))
	for sk in arg("skill", "fair,good").split(","):
		var ends := []; var won := 0
		for sd in range(from, from + int(arg("runs", "1"))):
			var since := Time.get_ticks_msec(); rng.seed = sd * 7919 + hash(sk) % 1000; seed(sd); clear(); mind = MINDS[sk].new(self) if MINDS.has(sk) else null; if arg("from", ""): back(arg("from", ""))
			else: open_run(sd)
			sheet = []; var log_ := []; var land := []; var slow := 0.0; var ranks := []; var left := []; var cost := [0, 0, 0]; swaps = {}; chosen = {}; var lazy := []
			while true:
				var t0 := Time.get_ticks_usec(); if g.state == g.LAND: land_again(sk); var c := land_for(sk); land.append(c[0]); g.take_land(c[0], c[1], c[2], c[3])
				if g.day in Array(arg("keepdays", "").split(",", false)).map(func(x): return int(x)): put_away("%s_%d.state" % [arg("keepto", ""), g.day])
				var t1 := Time.get_ticks_usec(); var had: Dictionary = g.res.duplicate(); var was: int = g.rank; if not has("rest"): build(sk)
				while was < g.rank: was += 1; ranks.append(g.day + 1)
				var kept: Dictionary = g.res.duplicate(); left.append(kept.gold); lazy.append(g.workers); var before: float = g.hp; var row := at_horn(); var tw: String = g.run.plan(g.day + 1).twist; var came: Dictionary = g.count(); var t2 := Time.get_ticks_usec(); Foe.where = {}; walk = [0, 0]; var t := fight(sk); var zone_ := zone(); var t3 := Time.get_ticks_usec(); after(row, before); cost[0] += t1 - t0; cost[1] += t2 - t1; cost[2] += t3 - t2
				for at_: String in g.leaks: var k_ := at_.get_slice("/", 1); if _off.has(k_): _off[k_][1] += g.leaks[at_]
				slow = maxf(slow, t); var kinds := {}; for x in g.works.values(): kinds[x.id.left(4)] = kinds.get(x.id.left(4), 0) + 1
				log_.append("%2d %-13s %3d foes, tough %.2f, %3d s, castle %3d -> %3d, slain %d, gates %d, rank %d, had %s, left %s, [%s] %s" % [g.run.past.size(), g.run.past[-1] + ("+" + tw if tw else ""), g.total, g.run.tough(g.run.past.size()), t, before, g.hp if g.state == g.OVER else g.held_with, g.slain, g.w.land.spawn.size(), g.rank, "/".join(had.values()), "/".join(kept.values()), held(), str(kinds) + " idle %d gold %d fit %d%%" % [lazy[-1], sum_gold(), 100 * ready_for(tonight_weak())] + " zone %d%% %s through %s" % [zone_, great_ones(), JSON.stringify(came_through())] + (" %d at once, %d s over 150" % [crowd_, over_] if has("fifty") else "")])
				if has("fifty"): print("     ", log_[-1], " ms %d/%d" % [(t2 - t1) / 1000, (t3 - t2) / 1000])          # so long a run tells as it goes
				log_.append("THRU " + JSON.stringify({"n": g.run.past.size(), "came": came, "thru": came_through(), "caught": g.caught}))          # who got as far as the castle (tools/thru.py)
				var b_ := Wager.boon(g.run) if g.state != g.OVER else {}; if b_: chosen.won = chosen.get("won", 0) + int(b_.won); log_.append("   wager on %s: %s" % [b_.foe, Wager.news(g)])
				if g.hp <= 0: log_.append("   still standing: %s" % ", ".join(g.foes.map(func(f): return "%s%s %d%%" % [f.kind, " (boss)" if f.bulk > 1.0 else "", 100 * f.hp / f.full])))
				if not g.state in [g.BUILD, g.LAND] or g.day >= int(arg("days", "99")): break
			var good: bool = g.hp > 0 and g.state == g.OVER; won += int(good); var n: int = g.run.past.size() - int(not good); ends.append(n)
			var wet_ := {}; for x: Tower in g.towers.values(): var c: Array = wet_.get_or_add(x.id, [0, 0, 0]); c[0] += int(x.wet); c[1] += int(x.dealt); c[2] += Data.TOWERS[x.id].cost.get("gold", 0)
			print("CHOICE %s seed %d %s" % [sk, sd, JSON.stringify(chosen)]); print("WET ", sd, " ", JSON.stringify(wet_)); print("SWAM ", sd, " [ashore, slain in the water] ", JSON.stringify(Swim.told)); Swim.told = {}; print("OFF ", sd, " ", JSON.stringify(_off)); _off = {}
			print("RUN %s seed %d: %s %d nights, castle %d, longest night %d s, ranks on day %s, gold left %d a day, %d towers %d works, damage %s, skills %s, sites %d of %d, deals %s, idle %s, %s (%d ms: land %d, building %d, nights %d)" % [sk, sd, "WON" if good else "FELL after", n, g.hp, slow, "/".join(ranks), left.reduce(func(a, b): return a + b, 0) / left.size(), g.towers.size(), g.works.size(), by_tower(), " ".join(g.skills) if g.skills else "none", Sites.held.size(), Sites.all(g).size(), "/".join(["wood", "stone", "mana"].map(func(k): return str(swaps.get(k, 0)))), "/".join(lazy), ", ".join(land + g.run.decrees), Time.get_ticks_msec() - since, cost[0] / 1000, cost[1] / 1000, cost[2] / 1000])
			if has("suite"): print("SUITE ", JSON.stringify(result(sk, sd, good, n, land, since)))
			if has("long") and not has("fifty"): for l in log_: print("     ", l)
		ends.sort(); print("SUM %s: %d runs, %d won, nights held %s" % [sk, ends.size(), won, " ".join(ends.map(func(x): return str(x)))])
# ---- for the balance suite (tools/suite.py): --suite prints one line with everything about the run, --keepdays=6,16 --keepto=<path> puts the run aside on the morning after so many nights, --from=<file> goes on from there (other hosts, bosses and allies may be asked for then), --days=20 ends it after so many nights
var sheet := []
## The day as it stands when the horn sounds: what he has, and how he plays.
func at_horn() -> Dictionary:
	var l: Array = g.towers.values().filter(func(t): return not Alliance.is_seat(t.id)); var kinds := {}; var high := 0.0; var road_ := 0.0; var gold_ := 0.0; var lvls := 0; if _kinds.is_empty() or mind == null: road()
	for t: Tower in l: kinds[t.id] = true; high += g.w.h[t.cell]; road_ += t.cells.keys().filter(func(v): return _on.has(v)).size(); gold_ += in_it(t); lvls += t.lvl
	var sky := _kinds.filter(func(q): return q[0][0]); var met := sky.filter(func(q): return l.any(func(t): return t.knows.has("air") and t.cells.keys().any(func(v): return q[1].has(v)))).size(); var works_ := {}; for x in g.works.values(): works_[x.id] = works_.get(x.id, 0) + 1
	var n := maxf(l.size(), 1.0); var king: String = g.run.king_key(g.day + 1) if g.run and g.run.long else ""; var weak: String = Kings.ALL[king].get("weak", "") if king else ""; return {"n": g.day + 1, "hp": roundi(g.hp), "left": g.res.values(), "idle": g.workers, "rank": g.rank, "towers": l.size(), "kinds": kinds.size(), "lvl": snappedf(lvls / n, 0.01), "high": snappedf(high / n, 0.01), "road": snappedf(road_ / n, 0.1), "sky": [met, sky.size()], "gold": roundi(gold_), "works": works_, "gates": g.w.land.spawn.size(), "king": king, "earned": g.stats.gold, "farms_gold": g.works.keys().filter(func(v): return g.works[v].id == "farm").reduce(func(a, v): return a + g.brings("farm", v).gold, 0), "fit": roundi(100 * ready_for(weak)) if weak else -1, "ups": mind.told.up_night if mind else -1}.merged(mind.says() if mind else {})
func after(row: Dictionary, before: float) -> void:
	row.merge(lie_of_harm()); row.earned = g.stats.gold - row.earned; row.killed = g.slain; var end: float = g.hp if g.state == g.OVER else g.held_with; row.lost = roundi(g.night_lost); row.paid = roundi(before - end) - row.lost; row.at_once = crowd_; row.over = snappedf(over_, 0.1)          # lost: by those who came through; paid: what his own towers took from the castle
	row.mood = g.run.past[-1]; row.thru = came_through(); row.came = g.count(row.n - 1); if mind: row.ups = mind.told.up_night - row.ups
	if row.king: row.stood = g.run.boss_past.map(func(k): return snappedf(k, 0.01)); row.secs = fell.filter(func(x): return x[1]).map(func(x): return roundi(x[2]))
	sheet.append(row)
func result(sk: String, sd: int, good: bool, n: int, land: Array, since: int) -> Dictionary:
	var by := {}; for t: Tower in g.towers.values(): if not Alliance.is_seat(t.id): var c: Array = by.get_or_add(t.id, [0, 0, 0, 0]); c[0] += 1; c[1] += roundi(in_it(t)); c[2] += roundi(t.dealt); c[3] += t.lvl
	return {"bot": sk, "seed": sd, "who": g.commander, "long": g.run.long, "won": good, "nights": n, "ended": g.state == g.OVER, "hp": roundi(g.hp), "hosts": g.run.hosts, "bosses": g.run.bosses, "allies": g.run.allies.map(func(a): return [a.who, a.day]), "slain": g.run.boss.slain, "skills": g.skills, "decrees": g.run.decrees, "land": land, "towers": by, "told": mind.told if mind else {}, "wagers": chosen, "still": count_by(g.foes.map(func(f): return "boss" if f.tag == "boss" else f.kind)) if g.hp <= 0 else {}, "ms": Time.get_ticks_msec() - since, "sheet": sheet}
static func count_by(l: Array) -> Dictionary:
	var o := {}; for k: String in l: o[k] = o.get(k, 0) + 1
	return o
## The same words Run.keep writes, but wherever the suite wants them, and small.
func put_away(path: String) -> void:
	var r: Run = g.run; var f := FileAccess.open_compressed(path, FileAccess.WRITE, FileAccess.COMPRESSION_ZSTD); if f == null: print("SCRIPT ERROR: cannot write ", path); return
	f.store_var({"version": Run.VERSION, "kind": Long.LEVEL if r.long else "", "numbers": r.numbers, "grow": r.grow.save(), "roads": g.w.laid, "endless": false, "past": r.past, "worth": r.worth, "now": g.save(), "decrees": r.decrees, "decided": r.decided, "commander": r.commander, "allies": r.allies, "boss": r.boss, "luck": r.luck, "second": false, "loves": mind.get("loves") if mind else null}); f.close()
func back(path: String) -> void:
	var f := FileAccess.open_compressed(path, FileAccess.READ, FileAccess.COMPRESSION_ZSTD); if f == null: f = FileAccess.open(path, FileAccess.READ)          # one of his own (night_of), or a player's as the game keeps it
	var old: Dictionary = f.get_var(); f.close(); print("BACK day %d, %d lands, %d towers, numbers \"%s\"" % [old.now.day, old.grow.log.size(), old.now.towers.size(), old.get("numbers", "")]); if arg("numbers", ""): old.numbers = arg("numbers", "")          # --numbers=normal: how would it go on with another set?
	g.commander = old.commander; Commanders.now = old.commander; g.run = Run.new(); g.w = g.run.open(g, old); Commanders.allies = g.run.allies; g.board.w = g.w; g.board.bh = g.w.h.duplicate(); g.fresh(); g.state = g.BUILD; _land = 0; g.restore(old.now); g.run.uphold(); Sites.look(g); if old.get("loves"): mind.loves = old.loves; mind.liked = g.rank

## What the springs and the wheat of a land are worth to him today: much if he has none left to build on, little if some lie idle. With a sore castle the strong lands count for more.
func in_need(d: Dictionary) -> float:
	var springs: int = g.w.land.crystal.filter(func(v): return not g.w.occ.has(v)).size(); var field: bool = g.w.wheat.keys().any(func(v): return g.w.golden(v) > 3 and g.why_not("farm", v) == "")
	return (0.3 if springs else 1.8 if g.res.mana < 60 else 1.2) * minf(d.crystal, 3) + (0.4 if field or g.day > 8 else 1.6) * minf(d.get("wheat", 0) / 7.0, 2.0) + (1.5 if g.hp < 60 and Goods.strong(d.card) else 0.0)
## Which card, and where: [card, mouth, turn, mirror]. A fair player likes the look of one and puts it at the first place, or asks every other time what he is short of; a good one counts what it brings.
func land_for(sk: String) -> Array:
	if has("rest"): return ["", 0, 0, 0]          # --rest: a kept run goes on as it stands, nothing is built and no land taken (tools: the same nights in two versions)
	if mind and sk != "good": return mind.land()
	var gr: Grow = g.run.grow; var off := Array(gr.offers())
	if off.is_empty(): return ["", 0, 0, 0]          # nothing fits: the day begins without new land
	if arg("land", "") == "apart": off = off.filter(func(c): return Grow.card_of(c).role != "join")          # --land=apart: never leads two roads into one. What is that worth?
	if gr is Roads3 and arg("land", "") == "" and (sk != "fair" or rng.randf() < 0.5): return gr.aim(rng.randf() < 0.4)          # three roads: a good player wants them in one, a fair one every other time
	if arg("land", "") == "random": var c: String = off[rng.randi() % off.size()]; var l := gr.places(c); return [c] + l[rng.randi() % l.size()]
	if sk == "fair" and arg("cards", "") == "" and rng.randf() < 0.5: var c: String = off[rng.randi() % off.size()]; return [c] + gr.places(c)[0]
	var top := []; var most := -INF; var want := arg("cards", "")
	if want: var pool := off.filter(func(c): return Grow.card_of(c).fork.is_empty() == (want == "nofork")); if pool: off = pool
	for c: String in off:
		var at: Array = gr.places(c)[0]; var d := gr.describe(c, at[0], at[1], at[2]); var s: float = (-1.2 if want == "" else 0.0) * d.fronts_added + (6.0 if d.role == "join" else 2.5 if d.role == "bend" else 0.0) + 0.15 * minf(d.room3, 12) + 0.05 * minf(d.wood, 12) + in_need(d) + 0.1 * minf(d.stone, 9) + (1.0 if d.role == "strong" else 1.5 if d.rule in ["kings", "oak", "frost"] else 0.0)
		if s > most: most = s; top = [c] + at
	return top

# ------------------------------------------------------------------ does everybody get his own decrees?
## --decks: a run for each commander, opened the way the bots open it. Whatever is laid before him speaks of a tower or work he can have, asked here without Run.suits.
func decks() -> void:
	var bad := 0
	for who: String in Commanders.ORDER:
		clear(); g.commander = who; Commanders.now = who; var wrong := {}; var three := true; open_run(5); var can: Array = Commanders.towers() + Data.WORK_IDS
		for sd in 40:
			g.run.seed_ = sd
			for day: int in Data.DECREE_DAYS:
				var l: Array = g.run.dealt(day - 1); three = three and l.size() == 3
				for k: String in l: var d: Dictionary = Data.DECREES[k]; if d.has("who") and not d.who.any(func(id): return id in can) or d.has("whose") and not who in d.whose: wrong[k] = true
		var well: bool = g.run.commander == who and three and wrong.is_empty(); bad += int(not well); print("%s %s: forty runs, only decrees he can use: %s" % ["ok  " if well else "FAIL", who, wrong.keys()])
	for who: String in Commanders.ORDER: for friend: String in Commanders.ORDER: if friend != who:          # with an ally: his towers have their decrees too, and nothing else comes in
		clear(); g.commander = who; Commanders.now = who; open_run(5); var can: Array = Commanders.towers() + Data.WORK_IDS; var lent: Array = Alliance.lends(friend); var wrong := {}; var his := {}; var three := true; var same := true
		for sd in 40:
			g.run.seed_ = sd; var a := {"who": friend, "branch": Alliance.LOAN[friend].lend[0], "day": Data.RUN.allies[0]}
			for day: int in Data.DECREE_DAYS:
				g.run.allies = []; var plain: Array = g.run.dealt(day - 1); g.run.allies = [a]; var l: Array = g.run.dealt(day - 1); three = three and l.size() == 3; if day <= a.day: same = same and l == plain
				for k: String in l:
					var d: Dictionary = Data.DECREES[k]; if d.has("whose") and not who in d.whose or d.has("who") and not d.who.any(func(id): return id in can or id in lent and day > a.day): wrong[k] = true
					if d.has("who") and not d.who.any(func(id): return id in can): his[k] = true
		g.run.allies = []; Commanders.allies = []
		var well: bool = three and same and wrong.is_empty() and not his.is_empty(); bad += int(not well); print("%s %s with %s: always three, none before he came, nothing of no use %s; only for lent towers: %s" % ["ok  " if well else "FAIL", who, friend, wrong.keys(), his.keys()])
	print("DECKS failures: %d" % bad)
