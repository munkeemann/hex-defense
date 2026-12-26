class_name Run
extends RefCounted
## A run: the valley that grows. What land there is (Grow), who comes on which night, what the cards have promised, and how all of it is kept. Every number stands in Data.RUN (R; the long run changes some of them: Long); game.gd asks here wherever a run differs from the first valley.
const SAVE := "user://valley.run"
const VERSION := 1
static var level := ""           ## which of the levels that grow is played: "" the growing valley, Roads3.LEVEL the three roads. Each has a kept run of its own
static var coming := {}          ## what the next scene shall play: {"seed": 7} a new run, {"load": true} the kept one, {} the first valley. The title sets it and the scene starts anew
var g: Node3D
var R: Dictionary = Data.RUN          ## the numbers of this run
var numbers := ""                ## the set of numbers it was begun with (Long.SETS)
var long := false                ## fifty nights in five chapters (Long),
var hosts: Array = []            ## and the hosts of the enemy in the order they come
var grow: Grow
var pieces: Array[Grow.Piece] = []         ## the home valley and every piece added since
var seed_ := 1
var endless := false             ## the twelve nights are won and it goes on
var stops: Array = []            ## for every enemy gate (as in land.spawn): the cells its road runs through, from the gate past the old gates to the castle
var courses: Array = []          ## the same with the places where the road parts and joins again (courses_of)
var chain: Array = []            ## and the numbers those gates have in Grow
var past: Array = []             ## the moods of the nights that were
var worth := []                  ## [name, damage] of the best tower so far, also of one that was taken down
var second := false              ## the one second try of a run is used: somebody left in the middle of a night and came back
var haste := {}                  ## [enemy, gate, way] -> for each step of its road how much faster than its own pace it goes tonight
var _plans := {}
var commander := "marshal"       ## who leads it (Commanders); his skills are kept with the day (Game.save)
var bosses: Array = []           ## the long run: the four mini bosses of this seed and the great foe (Long.draw)
var boss := {"slain": 0, "left": [], "who": "", "nights": {}}          ## how many of them are slain; if the last one got through, what health each of him had left; who came in which night
var boss_came := 0               ## so many of him have come out of the gate tonight,
var boss_sent := 0               ## of so many;
var boss_fell := 0
var boss_paid := false           ## (his hoard comes once)
var boss_past: Array = []        ## and with so much health those who reached the castle
var decrees: Array = []          ## what was decreed (ids of Data.DECREES), in the order it was picked
var allies: Array = []           ## who has joined: [{"who", "branch", "day"}] (Alliance)
var calls: Array = []            ## the three who offer it this morning, until one of them is picked
var asked: Array = []            ## the three of this morning, until one of them is picked
var decided := -1                ## the day the last one was picked on: a later version of the game may deal other cards, and he is still not asked twice
var luck := {}                   ## what was dealt and asked for anew (Reroll), what was wagered and won (Wager): kept with the run, so that nobody loads himself another deal

# ------------------------------------------------------------------ the land
## how: {"seed": n} (with "home", "mirror" if wanted) or what keep() has written. Gives back the world; false land (another version of the rules) gives null.
func open(game: Node3D, how: Dictionary) -> World:
	g = game; commander = how.get("commander", "marshal") if Commanders.has(how.get("commander", "marshal")) else "marshal"; Grow.gifts = PackedStringArray(Data.GIFTS.keys()); var s: Dictionary = how.get("grow", how); seed_ = int(s.get("seed", 1)); endless = how.get("endless", false); second = how.get("second", false); past = how.get("past", []).duplicate(); worth = how.get("worth", []).duplicate(); decrees = how.get("decrees", []).filter(func(k): return Data.DECREES.has(k)); decided = how.get("decided", -1); luck = how.get("luck", {}).duplicate(true); allies = how.get("allies", []).filter(Alliance.known)
	long = how.get("kind", how.get("level", "")) == Long.LEVEL; numbers = Long.numbers_of(how) if long else ""; Long.use(numbers); if long: hosts = Long.deal(seed_); bosses = Long.draw(seed_); boss = how.get("boss", boss).duplicate(true); R = Long.rules().merged({"first": Long.firsts(hosts)}, true)
	grow = Grow.begin(s); grow.far = R.get("road", 0); grow.one = long; grow.sites = s.get("sites", not how.has("grow")); grow.lush = s.get("lush", long and not how.has("grow")); if s.get("goods", not how.has("grow")): grow.enrich()
	pieces = [grow.first]; var w := World.new(grow.first.land); w.loose = true
	for c: Array in s.get("log", []):
		var p := grow.add(c[0], int(c[1]), int(c[2]), int(c[3])); if p == null: return null
		pieces.append(p); Grow.join(w, p)
	grow.shown = PackedStringArray(s.get("shown", [])); if s.get("passed", []): grow.pass_over(PackedStringArray(s.passed))
	w.land.notch = Vector2(w.land.look.x, Hex.centre(w.land.castle).y - 900.0)          # sun and moon stand so far up the valley that they hardly move while one looks round
	if how.has("roads"): for k: Array in how.roads: var p: Array[Vector2i] = []; p.assign(how.roads[k]); w.laid[k] = p
	elif how.has("now"): as_bent(w, how.now)
	settle(w); minds = how.get("minds", {}); mind_of = how.get("mind_of", 0); return w
## A run that was kept before roads were fixed (25 December 2026): the player may have bent them. They are laid once on his land with all that stands there, and stay as they ran.
func as_bent(w: World, now: Dictionary) -> void:
	w.h.merge(now.h, true); for t: Array in now.get("towers", []): if Data.TOWERS.has(t[0]): for v: Vector2i in Hex.stand(Data.shape(t[0]), t[1], t[5]): w.occ[v] = t[1]
	for k: Array in now.get("works", []): w.occ[k[1]] = k[1]
	w._index(); settle(w); w.put_back(w.land.h)
## The player has chosen: the run knows the new piece, the world does not yet (Grow.join). null if it does not fit.
func add(card: String, mouth: int, turn: int, mirror: int) -> Grow.Piece:
	var three := grow.offers(); var p := grow.add(card, mouth, turn, mirror); if p: pieces.append(p); grow.shown = three; grow.passed.clear()
	return p
## The same, worked out on a thread (Grow.add_later): the run that has the piece takes the place of the old one.
func take(l: Grow.Later) -> Grow.Piece:
	if l.wait().piece: grow = l.grow; pieces.append(l.piece); grow.shown = laid; grow.passed.clear(); drop_spare()
	return l.piece
## To be called whenever the world has got new land: roads by their milestones, ground that stays free, and what the new land does for towers. No number of a gate outlives this.
func settle(w: World) -> void:
	_legs.clear(); _pairs.clear(); minds = {}; mind_of = 0; _heat = {}; for p in pieces: Sites.mark(w, p)
	w.wheat.clear(); for p in pieces: for v: Vector2i in Wonders.fields(w, p): w.wheat[v] = true
	w.brook.clear(); for p in pieces: for v: Vector2i in p.extra.get("brook", []): w.brook[v] = true
	stops = stops_of(w); courses = courses_of(w); chain.clear(); _plans.clear(); haste.clear(); _kings_of = 0; _walks.clear(); w.kept.clear(); w.loose = "boulders" in Grow.gifts
	for v in w.land.spawn:
		var own := []
		for m in grow.mouths(): if Grow.cell_of(grow.gates[m].cell) == v: var i := m; while i >= 0: own.append(i); i = grow.gates[i].was
		chain.append(own)
		for u in around(v, R.clear): w.kept[u] = "Too near their gate"
	lay_roads(w); _strayed = w.strayed
## Every road of this land is laid now, if it was not before, and nobody may touch it any more.
func lay_roads(w: World) -> void:
	var all := []; var live := []; w._ways.erase("drill")
	for i in courses.size(): for k: Array in KINDS: var p := walk(w, courses[i], k[0], k[1], k[2]); _walks[[i] + k] = p; all.append([p, k[0], k[1]]); if k[0] == 1 and not k[1]: live.append(p)
	w.fix(all); w.stones = {}; if three(): for l: Array in Roads3.stones(w, grow.old_roads(), live): for v: Vector2i in l: w.stones[v] = true
const KINDS := [[1, false, 0], [1, false, 1], [2, false, 0], [1, true, 0], [2, false, 1], [1, true, 1]]          ## all who walk: climb, floats, the other way at every fork
## For every enemy gate of a world that holds this land, the cells its road runs through. It reads only, so a thread may ask.
func stops_of(x: World) -> Array:
	var o := []; var of := {}; for m in grow.mouths(): of[Grow.cell_of(grow.gates[m].cell)] = m
	for v in x.land.spawn: o.append(grow.milestones(of[v]) if of.has(v) else ([v, x.land.gate] as Array[Vector2i]))
	return o
static func around(v: Vector2i, r: int) -> Array: return Hex.near(v.x & 1, r).map(func(q): return v + q[1])
## The way from an enemy gate to the castle, put together from its pieces (legs). round_: 0 = the quickest, 1 = the other way wherever the road parts, or one of them for each fork in turn (sides). It only changes with new land.
func way(i: int, climb := 1, floats := false, round_: Variant = 0) -> Array[Vector2i]:
	if climb == Flight.FLY: return Flight.way(g.w, i)
	_look_again(); var key := [i, climb, floats, round_]; if not _walks.has(key): _walks[key] = Swim.way(g, i, round_) if climb == Swim.SWIM else walk(g.w, courses[i], climb, floats, round_)
	return _walks[key]
var _walks := {}
## A trail has given way (World.trail): what was put together from it is put together anew. The paved ones stay.
var _strayed := -1
func _look_again() -> void:
	if _strayed == g.w.strayed: return
	var l: Array = g.w.moved.keys().filter(func(t): return g.w.moved[t] > _strayed); var all: bool = g.w.afresh > _strayed; _strayed = g.w.strayed
	for d: Dictionary in [_walks, _legs]: for k: Array in d.keys(): if k[1] < Swim.SWIM and World.strays(k[1], k[2]) and (all or l.any(func(t): return t[2] == k[1] and t[3] == k[2] and _between(k[0]).has([t[0], t[1]]))): d.erase(k)
## From where to where the pieces of a gate's road can lead.
var _pairs := {}
func _between(gate: int) -> Dictionary:
	if _pairs.has(gate): return _pairs[gate]
	var o := {[courses[gate][0][0], courses[gate][-1][1]]: true}
	for s: Array in courses[gate]:
		var at: Vector2i = s[0]; o[[s[0], s[1]]] = true
		for q: Dictionary in s[2]: o[[at, q.from]] = true; o[[q.from, q.to]] = true; at = q.to
		o[[at, s[1]]] = true
	_pairs[gate] = o; return o
## While the world only supposes something (World.suppose) all this is worked out in copies.
var _aside := []
func aside(yes: bool) -> void:
	if yes: _look_again(); _aside = [_walks, _legs]; _walks = _walks.duplicate(); _legs = _legs.duplicate()
	else: _walks = _aside[0]; _legs = _aside[1]; _strayed = g.w.strayed; _aside = []

# ---- where the road parts and joins again (Grow.Piece.splits, art/HUMANS.md)
## For every enemy gate of a world that holds this land its stretches from stop to stop: [[from, to, [split, ...]], ...], the splits in the order they are walked. It reads only, so a thread may ask.
func courses_of(x: World) -> Array:
	var o := []; var of := {}; for m in grow.mouths(): of[Grow.cell_of(grow.gates[m].cell)] = m
	for v in x.land.spawn:
		if not of.has(v): o.append([[v, x.land.gate, []]]); continue
		var l := []; var m: int = of[v]
		while m >= 0: var was: int = grow.gates[m].was; l.append([Grow.cell_of(grow.gates[m].cell), Grow.cell_of(grow.gates[was].cell if was >= 0 else grow.door), splits_on(m, x)]); m = was
		o.append(l)
	return o
## The splits on the road from this mouth to the one before it. In a fork a split may lie on one of the two roads only: then the other passes by.
func splits_on(m: int, x: World) -> Array:
	var o := []; var road := Array(grow.gates[m].tail[0]).map(Grow.cell_of)
	for p in pieces:
		if not m in p.gates: continue
		for q: Dictionary in p.splits:
			var at := [99, 0]; var to := [99, 0]
			for i in road.size():
				var a := Hex.dist(road[i], q.from); if a < at[0]: at = [a, i]
				var b := Hex.dist(road[i], q.to); if b < to[0]: to = [b, i]
			if maxi(at[0], to[0]) > (2 if p.gates.size() > 1 else 9) or at[1] + 3 > to[1]: continue
			if maxi(at[0], to[0]) > 2:          # the land drew its road wider than they walk: they part where their own road comes nearest to that place
				if not q.has("near"): q.near = {"from": road[at[1]], "to": road[to[1]], "ways": q.ways}
				q = q.near
			if not q.has("cut"): q.cut = cuts(x, q)
			o.append([at[1], q])
	o.sort_custom(func(a, b): return a[0] < b[0]); return o.map(func(a): return a[1])
## Does the road of this gate part anywhere?
func parts(gate: int) -> bool: return gate < courses.size() and courses[gate].any(func(s): return s[2].size() > 0)

# ---- which way they take there (Data.FOES, tactic)
var _legs := {}              ## [gate, climb, floats] -> the pieces of that road (legs)
func pieces_of(gate: int, climb: int, floats: bool) -> Array:
	_look_again(); var key := [gate, climb, floats]; if not _legs.has(key): _legs[key] = legs(g.w, courses[gate], climb, floats)
	return _legs[key]
## The pieces with two ways, in the order they are walked: the forks at which one of this kind chooses. [] if a stretch is shut (then they all walk at once, walk()).
func forks(kind: String, gate: int) -> Array:
	var d: Dictionary = Data.FOES[kind]; if d.climb == Flight.FLY or not parts(gate): return []
	if d.climb == Swim.SWIM: return Swim.forks(g, gate)
	var l := pieces_of(gate, d.climb, d.get("float", false)); return [] if l.any(func(p): return p.is_empty()) else l.filter(func(p): return p.size() > 1)
static func tactic(kind: String, tag := "") -> String: return "shortest" if tag != "" else Data.FOES[kind].get("tactic", "shortest")
## What an enemy takes on the road of this gate, as way() is asked for it: one choice, or [0, 1] for a wanderer, who picks at each fork by himself (between them those two hold every hexagon he may come over). By day as it would be if the horn sounded now; from the horn on it stays (decide).
func sides(kind: String, gate: int, tag := "") -> Array:
	var key := [kind, gate, tag]; if mind_of == g.day + 1 and g.state in [g.DUSK, g.NIGHT] and minds.has(key): return minds[key]
	var l := forks(kind, gate); if l.is_empty(): return [0]
	var how := tactic(kind, tag); if how == "wanders": return [0, 1]
	return [short(l.map(func(p): return prefers(how, p, kind)))]
## 0 or 1: which of the two ways of a fork somebody with this tactic takes. As long: the quicker one; as dangerous: the shorter one.
func prefers(how: String, two: Array, kind: String) -> int:
	var near := int(two[1].size() < two[0].size())
	if how == "shortest": return near
	if how == "longest": return 1 - near
	var a := danger(two[0], kind); var b := danger(two[1], kind); if absf(a - b) < 0.01 * maxf(a, b) or a == b: return near
	return int(b < a) if how == "careful" else int(b > a)
## Choice number c of all this road offers one of this kind: one bit for each fork.
func pick(kind: String, gate: int, c: int) -> Variant: return short(range(forks(kind, gate).size()).map(func(k): return c >> k & 1))
## The same choice at every fork is written as one number, so that equal roads are one road.
static func short(o: Array) -> Variant: return 0 if not 1 in o else 1 if not 0 in o else o
## What all towers together would do to one of this kind who walks along here: their damage a second on every hexagon he crosses, for as long as he is on it.
func danger(road: Array, kind: String) -> float:
	var heat := fire_on(kind); var d: Dictionary = Data.FOES[kind]; var o := 0.0; for v: Vector2i in road: if heat.has(v): o += heat[v] / pace_on(v, d.get("float", false))
	return o * 1.732 / d.speed
var _heat := {}              ## [armored, stealthed] -> hexagon -> damage a second, for the towers as they stood
var _heat_of := []
var _sure := false           ## many questions at once: the towers were looked at just now (look_round)
func look_round() -> void:
	var now := [g.w.age, Tower.fog]; for t: Tower in g.towers.values(): now.append_array([t.id, t.cell, t.lvl, t.cells.size(), t.dps()])
	if now != _heat_of: _heat_of = now; _heat = {}
func fire_on(kind: String) -> Dictionary:
	if not _sure: look_round()
	var l := Data.traits(kind); var key := ["armor" in l, "stealth" in l]; if _heat.has(key): return _heat[key]
	var o := {}; var lit := {}; var cold := {}
	for t: Tower in g.towers.values(): if t.knows.has("sight"): lit.merge(t.cells)
	for t: Tower in g.towers.values():
		var n := t.dps() * (Data.ARMOR if key[0] and not t.knows.has("armor") else 1.0)
		if t.d.kind == "frost": for v in t.cells: cold[v] = minf(cold.get(v, 1.0), t.slow())
		for v in t.cells: if not key[1] or lit.has(v): o[v] = o.get(v, 0.0) + n
	for v in cold: if o.has(v): o[v] /= maxf(cold[v], 0.2)          # who freezes stands in it longer
	_heat[key] = o; return o
## What they have made up their minds to: [enemy, gate, "boss" or "purse"] -> sides(). Written down at the horn and kept with the run, so a night that begins again is the same.
var minds := {}
var mind_of := 0             ## the night it was for
var bound := false           ## that night is fought again from the file: nobody thinks anew
func decide(n: int) -> void:
	if bound and mind_of == n: bound = false; return
	bound = false; mind_of = 0; look_round(); _sure = true; var o := {}; for q: Array in plan(n).groups: var key := [q[1], q[4], q[7] if q.size() > 7 else ""]; if not o.has(key): o[key] = sides(key[0], key[1], key[2])
	_sure = false; minds = o; mind_of = n
## The pieces such a course is made of, in the order they are walked: [[way], [quickest way, long way round], [way], ...]. Two ways lie in a piece where the road parts and both can be walked: whoever has ideas of his own chooses there, fork by fork (choice in walk()). A piece that nobody can walk is [].
static func legs(w: World, course: Array, climb := 1, floats := false) -> Array:
	var o := []
	for s: Array in course:
		var l := []; var at: Vector2i = s[0]
		for q: Dictionary in s[2]:
			var p := w.lay(at, q.from, climb, floats); var by := w.lay(q.from, q.to, climb, floats); if p.is_empty() or by.is_empty(): l = []; at = s[0]; break          # shut: there they walk with the others
			var far := other_way(w, q) if climb == 1 and not floats else other_side(w, q, by); l.append([p]); l.append([by, far] if far else [by]); at = q.to
		var last := w.lay(at, s[1], climb, floats); if last.is_empty() and l: l = []; last = w.lay(s[0], s[1], climb, floats)
		o.append_array(l); o.append([last] if last else [])
	return o
const NOBODY: Array[Vector2i] = []
## Along such a course. choice: 0 = the quickest at every fork, 1 = the long way round at every fork, or a list with one of them for each fork in turn. A stretch that is shut: the whole way at once.
static func walk(w: World, course: Array, climb := 1, floats := false, choice: Variant = 0) -> Array[Vector2i]:
	var o: Array[Vector2i] = [course[0][0]]; var fork := 0
	for l: Array in legs(w, course, climb, floats):
		if l.is_empty(): return w.lay(course[0][0], course[-1][1], climb, floats)
		var k := 0; if l.size() > 1: k = choice if choice is int else choice[fork]; fork += 1
		o.append_array((l[k] as Array[Vector2i]).slice(1))
	o = straight(w, o)
	return walk(w, course, 1, false, choice) if World.strays(climb, floats) and range(1, o.size() - 1).any(func(i): return w.shut(o[i])) else o          # (an old stop beside the road that somebody has built on: then they stay on the paved one)
## Nobody walks into a dead end and out again: where a road comes back to a hexagon, what lies between falls away. (An old gate that somebody walled in, in a run from before roads were fixed: the stretches meet there, and everybody went in, turned round and passed the towers twice.) Over a bridge and under it are two places.
static func straight(w: World, road: Array[Vector2i]) -> Array[Vector2i]:
	var at_ := {}; for v in road: at_[v] = true
	if at_.size() == road.size(): return road          # nearly always
	at_.clear(); var o: Array[Vector2i] = []
	for v in road:
		if at_.has(v) and not w.land.under.has(v): while o[-1] != v: at_.erase(o.pop_back())
		else: at_[v] = true; o.append(v)
	return o
## The other way where the road parts: the quickest one if the way the quick ones take were shut. [] if it has none.
static func other_way(w: World, q: Dictionary) -> Array[Vector2i]:
	var by := -1; for v in w.lay(q.from, q.to): for i in 2: if q.cut[i].has(v): by = i if by in [-1, i] else 2
	if by < 0 or by > 1: return NOBODY
	var p := w.lay_past(q.from, q.to, q.cut[by], by); return p if p.any(func(v): return q.cut[1 - by].has(v)) else NOBODY
## The same for one who climbs or floats: the paved way on the side that his own does not take.
static func other_side(w: World, q: Dictionary, by: Array[Vector2i]) -> Array[Vector2i]:
	var over := func(p: Array, i: int) -> bool: return p.any(func(v): return q.cut[i].has(v))
	for p: Array[Vector2i] in [other_way(w, q), w.lay(q.from, q.to)]: if p: for i in 2: if over.call(p, i) and not over.call(by, i): return p
	return NOBODY
## All hexagons across each of the two ways, at its middle: whoever may not walk there has to take the other one. Worked out once, from the land as it was made.
static func cuts(x: World, q: Dictionary) -> Array:
	var o := [{}, {}]; var span := 0
	for l: Array in q.ways: var n := 0; var at: Vector2i = q.from; for v: Vector2i in l + [q.to]: n += Hex.dist(at, v); at = v; span = maxi(span, n)
	var away := _steps_from(x, [q.from], q, span + 8); var left := _steps_from(x, [q.to], q, span + 8); var near := [_steps_from(x, q.ways[0], q, span + 8), _steps_from(x, q.ways[1], q, span + 8)]
	for i in 2:
		var m: Vector2i = q.ways[i][q.ways[i].size() / 2]; if not away.has(m) or not left.has(m): push_warning("a road parts at %s, but nobody can walk over %s" % [q.from, m]); return [{}, {}]
		var mid: int = away[m] - left[m]          # how far along: one step changes it by two at most, so nobody jumps over a band of three
		for v in away: if left.has(v) and absi(away[v] - left[v] - mid) <= 1 and (near[0].get(v, 999) <= near[1].get(v, 999)) == (i == 0): o[i][v] = true
	return o
static func _steps_from(x: World, from: Array, q: Dictionary, span: int) -> Dictionary:
	var o := {}; var open := from.duplicate(); var h := x.land.h; for v in from: o[v] = 0
	for v: Vector2i in open:          # it grows while it is read
		for d in 6:
			var u := Hex.next(v, d); if o.has(u) or not h.has(u) or h[u] < -1 or absi(h[u] - h[v]) > 1 or x.feat.get(u, "") in World.WALLS or Hex.dist(u, q.from) + Hex.dist(u, q.to) > span: continue
			o[u] = o[v] + 1; open.append(u)
	return o
## New land this morning? n = nights that were held.
func grows(n: int) -> bool: return n in R.land if R.has("land") else n > 0 and n % int(R.grow_every) == (Data.ROADS3.grow_on if three() else 0)
## The level with three roads? Then the first piece comes a night earlier, and a night is as hard as with one gate, however many there are.
func three() -> bool: return grow is Roads3
func more(fronts: int, n: int) -> float: return at(Data.ROADS3.share, mini(n, 12)) if three() else 1.0 if long and not Long.now.has("old") else 1.0 + R.front * (fronts - 1)          # (the long run has one gate; an older one that has more shares the same enemies out among them)
## The front of each gate, in the order of the world's gates (Grow.front_of).
func fronts_() -> Array:
	var of := {}; for m in grow.mouths(): of[Grow.cell_of(grow.gates[m].cell)] = grow.front_of(m)
	return g.w.land.spawn.map(func(v): return of.get(v, 0))
func added() -> int: return pieces.size() - 1

# ------------------------------------------------------------------ who comes
static var hard_ := 1.0          ## for trials of the bots (--hard=1.5): all enemies together so many times as healthy
func at(list: Array, n: int) -> float: return list[mini(n, list.size()) - 1] * pow(R.endless, maxi(0, n - list.size()))
## What a night may spend on its enemies, and so many times as many of them may come (RUN.late): nights 1 to 3 as they always were. Not in the long run: its nights have numbers of their own.
func late(n: int) -> float: return 1.0 if long else 1.0 + R.late * clampf((n - 3) / 9.0, 0.0, 1.0)
func purse(n: int) -> float: return at(R.budget, n) * late(n)
func nights() -> int: return R.nights
func tough(n: int) -> float: return plan(n).tough
## Everything about a night (1 is the first): {mood, say, twist, twist_say, groups: [[second at the castle, enemy, how many, seconds between them, gate, more health if it is a boss, name, "boss" or "purse"], ...], tough, window}. Made from the seed, the night and the land as it is now; the same until the land changes.
## gates: how it would be with so many gates (for a card that is looked at); 0 = as the land is.
func plan(n: int, gates := 0) -> Dictionary:
	var fronts: int = gates if gates else g.w.land.spawn.size(); var key_ := n * 100 + fronts; if _plans.has(key_): return _plans[key_]
	var r := RandomNumberGenerator.new(); r.seed = hash([seed_, n, 77]); var money: float = purse(n) * hard_ * more(fronts, n); var hard: float = at(R.tough, n)
	var name := ""; var m: Dictionary; var king := king_of(n)
	var twist := twist_of(n) if king.is_empty() else ""; var T: Dictionary = Long.twist_row(twist); if T.has("tough"): hard *= T.tough
	if king: name = "boss"; m = king
	elif n <= 2: name = openers()[n - 1]; m = Data.MOODS[name]
	else:
		var bag := []; var wide := []
		var all_: Dictionary = Long.moods(hosts, R.first, n) if long else Data.MOODS
		for k: String in all_:
			var q: Dictionary = all_[k]; if q.from > n or k in past.slice(maxi(0, n - 3), n - 1) or T.has("need") and not q.share.has(T.need) or T.has("never") and q.share.get(T.never, 0.0) > 0.3: continue
			for i in (2 if n > q.from and n - q.from < 3 and q.from > 1 else 1): (wide if q.has("fronts") else bag).append(k)          # what is new comes soon, but not in every run on its first night
		if bag.is_empty(): bag = [all_.keys().filter(func(k): return all_[k].from <= n and not k in past.slice(maxi(0, n - 2), n - 1) and not all_[k].has("fronts"))[0]]          # (a twist that fits none of the nights that are left)
		name = bag[r.randi() % bag.size()]; var at_all := r.randf() * (bag.size() + wide.size()) < wide.size()          # drawn with one gate too: one more changes how many come, not what else the night is like
		if at_all and fronts > 1 and name != "horde": name = wide[0]          # (a horde is more than a storm)
		m = all_[name]
	var wet: Array = Swim.tonight(self, n, range(fronts)) if king.is_empty() else []; var share := few_new(n, shares(n, m)).duplicate(); var out := {"mood": name, "say": m.say, "twist": twist, "twist_say": T.get("say", ""), "groups": [], "tough": hard, "window": lerpf(R.window[0], R.window[1], clampf((n - 1.0) / (R.get("full", R.nights) - 1.0), 0, 1)) * r.randf_range(0.9, 1.1) * (Long.slowly(n, Long.of("hasty", Long.HASTY, n)) if long else 1.0)}
	if long: money *= Long.heavy(n, share)
	var b: Array = m.get("boss", []).duplicate(); var river := -1; if m.has("swims"): river = Swim.river(self, range(fronts)); if river >= 0: b[0] = m.swims
	if long and b and boss.left and king_key(n) == boss.who: b[1] = boss.left.size(); money *= Long.THINNER          # only those who got through come again
	var his: float = Data.FOES[b[0]].hp * hard * b[1] * b[2] if b else 0.0; if b and m.has("part"): his = money * m.part * b[1] / m.get("many", 1) * (Long.now.get("hardy", Long.HARDY)[mini(Long.chapter(n), 4)] if long else 1.0)
	money -= his; var crowd: int = b[1] if long and b and m.has("crowd_gap") else 0
	var proud := 0; if share.erase("champion"): var l_: Dictionary = R.get("champions", Data.CHAMPIONS); for k: int in l_: if n >= k: proud = l_[k]
	proud += T.get("champions", 0)
	money *= T.get("cost", 1.0); var pack := 0; if twist == "pack": pack = clampi(roundi(money * T.share / (Data.FOES.wolf_rider.hp * hard)), 6, 16); money *= 1.0 - T.share
	var sum := 0.0; var n_all := 0.0; var many := {}; var most := minf(m.get("crowd", R.most) * (Long.slowly(n, Long.of("crowded", Long.CROWDED, n)) if long else 1.0) * T.get("crowd", 1.0) * r.randf_range(0.88, 1.12) * more(fronts, n) * late(n), Long.most(n, R.all) if long else R.all) - pack
	var by_water: float = money * Long.now.get("wet", Swim.SHARE) if wet else 0.0; money -= by_water          # those who come by water come instead of others, not on top
	var with := troop(n) if king.is_empty() else ""; if with and (share.has(with) or with in wet or share.size() + int(proud > 0) + int(not wet.is_empty()) + int(twist in ["pack", "purse"]) >= 6): with = ""          # (six faces are what the panel holds)
	var by_troop: float = money * Long.TROOP[0] if with else 0.0; money -= by_troop; if with: most -= 12.0
	var part := {}; for k: String in share: part[k] = share[k] * maxf(1.0 - R.fade.get(k, 0.0) * maxi(0, n - 4), 0.3) * (R.shy if n > 1 and R.first[k] == n else 1.0); sum += part[k]
	for k: String in part: many[k] = maxf(money, 0.0) * part[k] / sum / (Data.FOES[k].hp * hard * R.dear.get(k, 1.0)); n_all += many[k]
	if proud: var heads: float = proud * Data.FOES.champion.hp * hard * R.dear.champion * n_all / maxf(money, 1.0); most += heads; for k in many: many[k] *= maxf(1.0 - heads / maxf(minf(n_all, most), 1.0), 0.2)          # he stands for so many of the others, and grows tougher with them
	if crowd: most = clampf(most, 20.0, (Long.most(n, R.all) if long else R.all) - crowd)          # a boss of many bodies: his court is smaller, or there would be no room for them
	if n_all > most: out.tough = hard * n_all / most; for k in many: many[k] *= most / n_all          # not more of them, but tougher ones
	# in waves with pauses between them, each through one gate or through all
	var knock: int = maxi(m.knock, 1) + int(r.randf() < 0.35); var rest: float = m.get("rest", 1.0); var order := range(fronts); for i in range(fronts - 1, 0, -1): var j := r.randi() % (i + 1); var t: int = order[i]; order[i] = order[j]; order[j] = t
	if proud: many.champion = proud
	var left := {}; for k in many: left[k] = maxi(roundi(many[k]), 1)
	var own: Dictionary = Long.roads(hosts, many.keys(), fronts_()) if long and fronts > 1 and fronts == g.w.land.spawn.size() and not m.get("all", false) else {}
	for i in knock:
		var from: float = out.window * i / knock * rest if rest <= 1.0 else out.window * pow(float(i) / maxi(knock - 1, 1), 1.0) * 0.8; var long: float = out.window / knock * (0.92 if rest <= 1.0 else 0.55); var to: Array = order if m.get("all", false) and fronts > 1 else [order[i % fronts]]
		if not m.get("all", false) and fronts > 1: to = range(Long.gates_at_once(n, fronts) if self.long else 2 if fronts > 2 else 1).map(func(j): return order[(i + j) % fronts])
		var late := 0.0
		for k: String in many:
			var c := roundi(float(left[k]) / (knock - i)); left[k] -= c
			if k == "champion": var forked := order.filter(parts); if forked: to = [forked[0]]          # he comes where he has a choice
			if own.has(k) and k != "champion": to = own[k]; var by: int = i % to.size(); if to.size() > 2: to = [to[by], to[(by + 1) % to.size()]]
			for q in to.size():
				var c2 := c / to.size() + int(q < c % to.size()); if c2 <= 0: continue
				var gap := maxf(clampf(GAP[k] * float(m.gap), 0.32, maxf(long / c2, 0.32)), Long.apart(n, k, to.size()) if self.long else 0.0); out.groups.append([from + late + q * 1.5, k, c2, gap, to[q]])
			late += long * 0.22
	var his_gate: int = fronts_().find(Long.chapter(n) % fronts) if long and b and fronts > 1 and fronts == g.w.land.spawn.size() else -1          # a king comes by the front of his host
	if river >= 0: his_gate = river
	if crowd: var two := mini(1 if Long.now.has("old") else 2, g.w.land.spawn.size()); for i in two: out.groups.append([out.window * 0.7, b[0], crowd / two, m.crowd_gap * two, (maxi(his_gate, 0) + i) % g.w.land.spawn.size(), his / crowd / (Data.FOES[b[0]].hp * out.tough), m.name, "boss"])          # in two streams by two gates, if there are two: one tower alone does not stop them all
	for i in b[1] if b and not crowd else 0: out.groups.append([out.window * ((0.75 if long else 0.55) + (0.03 if m.has("many") else 0.2) * i), b[0], 1, 1.0, (his_gate + i) % fronts if his_gate >= 0 else order[i % fronts], his / b[1] / (Data.FOES[b[0]].hp * out.tough) if m.has("part") else b[2], m.name, "boss"])
	if pack: for q in out.groups: q[0] += 7.0
	if wet: var c := clampi(roundi(by_water / (Data.FOES[wet[0]].hp * R.dear[wet[0]] * out.tough)), Swim.MOST[wet[0]][0], Long.now.get("trolls", 6) if wet[0] == "river_troll" else Swim.MOST[wet[0]][1]); out.groups.append([out.window * 0.30, wet[0], c, GAP[wet[0]], wet[1]])
	if pack: out.groups.append([0.0, "wolf_rider", pack, 0.34, order[0]])
	if with: var c := clampi(roundi(by_troop / (Data.FOES[with].hp * R.dear.get(with, 1.0) * out.tough)), Long.TROOP[1], Long.TROOP[2]); for i in 2: out.groups.append([out.window * (0.25 + 0.4 * i), with, c / 2 + (c % 2) * i, maxf(0.4, Long.apart(n, with, 1)), order[0]])          # in two parts, beside the others
	if twist == "purse": out.groups.append([out.window * 1.02 + 3.0, "troll", 1, 1.0, order[0], 1.0, T.name, "purse"])
	if luck.has("wager") and fronts == g.w.land.spawn.size(): Wager.join(self, n, out)
	out.groups.sort_custom(func(x, y): return x[0] < y[0]); _plans[key_] = out; return out
## Who of a mood comes on night n: nobody before his time, and never more than two whom this run has not met; of more the ones with the smallest share wait for another night.
func few_new(n: int, share: Dictionary) -> Dictionary:
	var met := {}
	for j in range(1, n):
		var name: String = past[j - 1] if j <= past.size() and past[j - 1] and (past[j - 1] == "boss" or Long.mood(past[j - 1])) else ""
		if name == "":          # nobody knows any more, or not yet
			for k: String in R.first: if R.first[k] <= j: met[k] = true
		else: met.merge(_kept(j, shares(j, king_of(j) if name == "boss" else Long.mood(name)), met))
	return _kept(n, share, met)
## The shares of a mood or a boss, and which one of several comes along ("one").
func shares(n: int, m: Dictionary) -> Dictionary:
	var o: Dictionary = m.share.duplicate(); if long and not m.has("boss"): o = Long.scouts(hosts, n, o).duplicate(); o.merge(Long.twist_row(twist_of(n)).get("adds", {}))
	if not m.has("boss") and n >= Data.CHAMPIONS.keys()[0] and o.size() + int(twist_of(n) in ["pack", "purse"]) < 6: o.champion = 0.01          # (six faces are what the panel holds)
	if not m.has("one"): return o
	var l: Array = m.one.keys(); var k: String = l[hash([seed_, n, 31]) % l.size()]; o[k] = m.one[k]; return o
## On a night when the seed sends somebody by water he is one of the new ones and one of the six faces, whether this land has a river or not: so every later night knows for sure who has come before.
func _kept(n: int, share: Dictionary, met: Dictionary) -> Dictionary:
	var wet := Swim.due(self, n) != ""; var most := int(R.news) - int(wet); var o := {}; for k: String in share: if R.first[k] <= n: o[k] = share[k]
	var fresh := o.keys().filter(func(k): return not met.has(k)); var had := {}; for k: String in met: for t: String in Data.traits(k): had[t] = true
	if most < R.news: for k: String in fresh: if Data.traits(k).any(func(t): return not had.has(t)): share = share.merged({k: share[k] + 100.0}, true)          # only one may come beside those of the water: rather the one who flies, hides or wears armor, if nobody did yet
	fresh.sort_custom(func(a, b): return share[a] > share[b] if share[a] != share[b] else a < b); for k in fresh.slice(most): o.erase(k)
	if wet: var proud: bool = o.erase("champion"); o = Swim.room(o, 5 - int(proud) - int(twist_of(n) in ["pack", "purse"])); if proud: o.champion = 0.01
	return o
## The long run: which boss comes in night n, "" for none. Tonight: whoever is due and not slain yet; later nights: as if all goes well.
func king_key(n: int) -> String:
	if Kings.forced and n == g.day + 1: return Kings.forced
	if n == Long.NIGHTS: return bosses[4]
	if n > Long.NIGHTS: return Kings.ALL.keys()[absi(hash([seed_, 87, n])) % Kings.ALL.size()] if n % Long.LONG == 9 else ""
	if n <= g.day or boss.nights.has(n) and n != g.day + 1: return boss.nights.get(n, "" if n > past.size() or past[n - 1] != "boss" else Kings.forced if Kings.forced else bosses[0])          # (a night a test has not fought)
	var due := Long.BOSS_NIGHTS.filter(func(x): return x <= n).size(); if n == g.day + 1: return bosses[boss.slain] if due > boss.slain else ""
	return bosses[due - 1] if n in Long.BOSS_NIGHTS else ""
## Nights nobody has fought (tests and pictures that begin on a later day) count as won.
func skipped() -> void:
	if long and g and not Kings.forced: for i in 4: var n: int = Long.BOSS_NIGHTS[i]; if n <= g.day and boss.slain <= i and not boss.nights.keys().any(func(k): return k >= n and k <= g.day): boss.slain = i + 1; boss.nights[n] = bosses[i]
## The night of the boss who comes tonight or in one of the next two nights, 0 for none.
func boss_soon() -> int:
	for n in range(g.day + 1, g.day + 4): if king_key(n): return n
	return 0
func boss_gate(n: int) -> int:
	for q in foretell(n - g.day)[-1].groups: if q.size() > 7 and q[7] == "boss": return q[4]
	return -1
## The night is held: is he slain, or does he come again?
func boss_done(n: int) -> void:
	var key: String = boss.nights.get(n, ""); if key == "" or n >= Long.NIGHTS: return
	boss.left = [] if Kings.slain(key, boss_sent, boss_past.size()) else boss_past.duplicate(); boss.who = key if boss.left else ""; if boss.left.is_empty() and key == bosses[mini(boss.slain, 3)]: boss.slain = mini(boss.slain + 1, 4)
	_plans.clear()
## The night is held in the long run: if one tower did more than Long.KNOWN of it, a troop it has no answer to comes in the night after the next one. Written down with the run, so the forecast shows it from this morning on.
func learn() -> void:
	var top: Tower; var most := 0.0; var all := 0.0
	for t: Tower in g.towers.values(): var n: float = t.dealt - t.get_meta("horn", t.dealt); all += n; if n > most: most = n; top = t
	if not Long.now.has("troop") or not top or most < all * Long.KNOWN: return
	var sent: Dictionary = luck.get("sent", {}); if sent and sent.keys().max() > g.day - 1: return          # at most one in three nights
	var l := Long.TROOPS.keys().filter(func(x): return not top.knows.has(x) and Long.TROOPS[x] in g.stats.get("met", []) and answers(x)); if l: sent[g.day + 2] = Long.TROOPS[l[g.day % l.size()]]; luck.sent = sent; _plans.clear()
## Can the player do something about this trait: does a tower stand that answers it, or may he build one?
func answers(trait_: String) -> bool: return g.towers.values().any(func(t): return t.knows.has(trait_)) or Commanders.towers().any(func(id): return Traits.answers(id, trait_) and Data.tier(id) <= g.rank_for(id))
## Whose troop comes along in night n, "" for nobody. Never two in one night: the one against a single tower goes first, that of a beaten host is left out then.
func troop(n: int) -> String:
	if not long or n <= Long.LONG or not Long.now.has("troop"): return ""
	var k: String = luck.get("sent", {}).get(n, Long.guest(hosts, n)); return k if k and R.first[k] <= n else ""
## The king of night n as a row of Data.BOSSES or Long.row, {} for every other night.
func king_of(n: int) -> Dictionary:
	if long: var key: String = king_key(n); return Long.row(key, Long.host(hosts, n)) if key else {}
	var half := int(R.nights) / 2; return {} if n % half else Data.BOSSES[half if n % (half * 2) else half * 2]
func next_king(n: int) -> int:
	while king_of(n).is_empty(): n += 1
	return n
## The moods of the first two nights: any two of the four that need nothing new.
func openers() -> Array:
	var l := Data.MOODS.keys().filter(func(k): return Data.MOODS[k].from == 1); var r := RandomNumberGenerator.new(); r.seed = hash([seed_, 5]); return shuffled(l, r)
## What a late night has of its own (Data.TWISTS), or "".
func twist_of(n: int) -> String:
	if long: return Long.twist(hosts, seed_, n)
	var from: int = R.twists; if n < from: return ""
	var half: int = int(R.nights) / 2; var r := RandomNumberGenerator.new(); var l := Data.TWISTS.keys(); var i := n - from - ((n - 1) / half - (from - 1) / half); r.seed = hash([seed_, 9, i / l.size()]); return shuffled(l, r)[i % l.size()]
static func shuffled(l: Array, r: RandomNumberGenerator) -> Array:
	for i in range(l.size() - 1, 0, -1): var j := r.randi() % (i + 1); var t: Variant = l[i]; l[i] = l[j]; l[j] = t
	return l
## By day already: how far towers reach tonight. Asked every morning and whenever the land has changed; true if it is another weather than before.
func weather() -> bool:
	var f: int = Data.TWISTS.fog.range if plan(g.day + 1).twist == "fog" else 0; if f == Tower.fog and (f > 0) == (g.light.fog > 0.0): return false
	g.light.fog = float(f > 0); if not g.quiet and g.light.is_inside_tree(): g.light.set_night(g.light.n)        # and one sees it
	Tower.fog = f; for t: Tower in g.towers.values(): t.aim_cells(g.w)
	return true
## Under which name his pace of tonight is kept (haste): that of his kind on this way, and in the long run one of their own for those who are not hurried.
func his(kind: String, gate: int, way_: Variant, tag := "") -> Array: return [kind, gate, way_, "calm"] if long and Long.calm(kind, tag) else [kind, gate, way_]
## One of tonight's enemies as he comes out of the gate. q: [second, enemy, gate, more health, name, "boss" or "purse", way], as muster() has made it.
func arm(f: Foe, q: Array) -> void:
	var T: Dictionary = Data.TWISTS; var twist: String = plan(g.day + 1).twist; f.haste = haste.get(his(q[1], q[2], q[6] if q.size() > 6 else 0, q[5]), PackedFloat32Array()); f.crown(q[3], q[4], loot(q[2])); f.d = f.d.duplicate(); f.d.hit = float(hit(q[1], q[5])); f.tag = q[5]
	if long and f.d.gold > 0: f.d.gold = maxi(1, roundi(f.d.gold * Long.pay(g.day + 1)))
	if q[5] == "purse": f.d.gold = T.purse.gold; f.d.name = q[4]
	if q[1] == "orc" and twist == "shields": f.carry(T.shields.hits)
	if q[1] == "orc" and twist == "rise": f.rises = 1
	if long: Kings.arm(g, f, q, king_key(g.day + 1)); if q[5] == "": f.grow_by(Long.twist_row(twist).get("size", 1.0))
## What the one blow of an enemy takes from the castle tonight.
func hit(kind: String, tag := "") -> int:
	if long and tag == "boss" and king_key(g.day + 1): return roundi(king_of(g.day + 1).hit * Long.BLOW[mini(Long.chapter(g.day + 1), 4)] * (Long.AGAIN if boss.left and king_key(g.day + 1) == boss.who and not Kings.crowd(boss.who) else 1.0))
	return king_of(next_king(g.day + 1) if long or king_of(g.day + 1) else int(R.nights) / 2).hit if tag == "boss" else R.hit[kind]
## What so many more gates mean, in words for a card: "" if none.
static func more_words(added_: int, fronts: int) -> String:
	if added_ <= 0: return ""
	var k: float = (1.0 + Data.RUN.front * (fronts - 1)) / (1.0 + Data.RUN.front * (fronts - added_ - 1)); return "%s enemies every night" % ("+50%" if k > 1.45 else "+33%" if k > 1.27 else "+25%")
const GAP := {"goblin": 0.75, "orc": 1.25, "wolf_rider": 0.85, "troll": 3.5, "lich": 5.0, "harpy": 0.8, "wyvern": 3.0, "sneak": 0.8, "shade": 1.1, "ironclad": 1.4, "juggernaut": 4.5, "shaman": 4.0, "necromancer": 8.0, "champion": 9.0, "skeleton": 1.0, "newtling": 0.55, "orc_raft": 7.0, "river_troll": 5.0}
## The night begins: when each of them has to start so that they reach the castle as planned, however long their roads are. Gives back the queue of the game: [second, enemy, gate, more health, name, "boss" or "purse", way]. way = what way() is asked with, for each of them (sides).
func muster(n: int) -> Array:
	if long: boss_came = 0; boss_fell = 0; boss_paid = false; boss_past = []; var key_ := king_key(n); boss.nights.erase(n); if key_: boss.nights[n] = key_
	var p := plan(n); past.resize(n - 1); past.append(p.mood); boss_sent = p.groups.reduce(func(a, q): return a + (q[2] if q.size() > 7 and q[7] == "boss" else 0), 0); haste.clear(); var fast_: float = Data.TWISTS.haste.pace if p.twist == "haste" else 1.0; var seen := watched(); var cold := {}; for t: Tower in g.towers.values(): if t.d.kind == "frost": for v: Vector2i in t.cells: cold[v] = minf(cold.get(v, 1.0), t.slow())
	var may: float = R.longest - 12.0 - p.window; var time := {}; var lead := 0.0; var by := []; var picks := []; var luck := RandomNumberGenerator.new(); luck.seed = hash([seed_, n, 61]); if mind_of != n: decide(n)
	for q: Array in p.groups:          # the way of each one: all of a kind the same, a wanderer his own at every fork
		var l: Array = minds[[q[1], q[4], q[7] if q.size() > 7 else ""]]; if l.size() > 1: var many := forks(q[1], q[4]).size(); l = range(q[2]).map(func(_i): return short(range(many).map(func(_k): return luck.randi() & 1)))
		picks.append(l); var few := []; for b: Variant in l: if not b in few: few.append(b)
		if Data.FOES[q[1]].has("crew"): for c in 1 << forks(q[1], q[4]).size(): var b: Variant = pick(q[1], q[4], c); if not b in few: few.append(b)          # each who gets off takes a road of his own
		by.append(few)
	var paces := [{}, {}]; var known := {}          # what one road is like, once for all kinds who walk on it: [is a tower ahead, how fast one is there, how much longer in the frost]
	for n_ in p.groups.size(): for b: Variant in by[n_]:
		var q: Array = p.groups[n_]; var key := his(q[1], q[4], b, q[7] if q.size() > 7 else ""); if time.has(key): continue
		var quick: float = fast_ * (Long.march(n) if long and key.size() == 3 else 1.0)          # (a key of four: his own pace)
		var d: Dictionary = Data.FOES[q[1]]; var road := way(q[4], d.climb, d.get("float", false), b); var h := PackedFloat32Array(); h.resize(road.size()); var fast: float = 1.732 / d.speed; var hid := 0.0; var open_ := 0.0; var on := PackedByteArray(); on.resize(road.size()); var flies: bool = d.climb == Flight.FLY; var eyes: Dictionary = watched(true) if flies else seen; var ice: Dictionary = {} if flies else cold
		var swims: bool = d.climb == Swim.SWIM; var floats: bool = d.get("float", false); var its := [q[4], d.climb, floats, b, q[1] if swims else ""]
		if not known.has(its):
			var see := PackedByteArray(); see.resize(road.size()); var base := PackedFloat32Array(); base.resize(road.size()); var frost := PackedFloat32Array(); frost.resize(road.size()); var last := -9
			for i in range(road.size() - 1, -1, -1):          # from the castle back: last = the nearest hexagon on from here that a tower sees
				if eyes.has(road[i]): last = i
				if not flies and not swims: var pc: Variant = paces[int(floats)].get(road[i]); if pc == null: pc = pace_on(road[i], floats); paces[int(floats)][road[i]] = pc
				see[i] = int(last >= 0 and last <= i + 2 or i > 0 and eyes.has(road[i - 1])); base[i] = 1.0 if flies else Swim.pace(g, q[1], q[4], i, road[i]) if swims else paces[int(floats)][road[i]]; frost[i] = 1.0 / ice[road[i]] if ice.has(road[i]) else 1.0
			known[its] = [see, base, frost]
		on = known[its][0]; var base_: PackedFloat32Array = known[its][1]; var frost_: PackedFloat32Array = known[its][2]
		for i in road.size():
			h[i] = base_[i] * quick; if on[i]: open_ += fast / h[i] * frost_[i]
			else: hid += fast / h[i]
		var run_ := clampf(hid / clampf(may - open_, 1.0, R.unseen), 1.0, maxf(R.dash / d.speed / quick, 1.0))          # where nobody sees them they run
		var own := clampf(open_ / maxf(may - hid / run_, 1.0), 1.0, clampf(R.top / d.speed / quick, 1.0, R.pace))          # near the towers only the slow ones step out, and nobody faster than R.top
		for i in road.size(): h[i] *= own if on[i] else run_
		haste[key] = h; time[key] = open_ / own + hid / run_ + (Swim.STAND * Swim.stands(g, q[4]).size() if d.get("dives", false) else 0.0)
	var most := []; for i in by.size(): var q: Array = p.groups[i]; most.append(by[i].map(func(b): return time[his(q[1], q[4], b, q[7] if q.size() > 7 else "")]).max())          # the longer way of each group
	for i in most.size(): lead = maxf(lead, most[i] - p.groups[i][0])
	var tight := clampf((R.longest - 12.0 - lead) / p.window, R.tight, 1.0); lead = 0.0          # still too long: then the waves come closer together
	for i in most.size(): lead = maxf(lead, most[i] - p.groups[i][0] * tight)
	var out := []
	for n_ in p.groups.size(): for i in p.groups[n_][2]:
		var q: Array = p.groups[n_]; var b: Variant = picks[n_][i % picks[n_].size()]
		out.append([lead + (q[0] + i * q[3]) * tight - time[his(q[1], q[4], b, q[7] if q.size() > 7 else "")], q[1], q[4], q[5] if q.size() > 5 else 1.0, q[6] if q.size() > 6 else "", q[7] if q.size() > 7 else "", b])
	out.sort_custom(func(a, b): return a[0] < b[0]); return out
## Every hexagon a tower or the castle's own bowmen can hit.
func watched(air := false) -> Dictionary:
	var o := {}; for t: Tower in g.towers.values(): if not air or t.knows.has("air"): o.merge(t.cells)
	for v in around(g.w.land.castle, 5): o[v] = true
	return o

# ------------------------------------------------------------------ what the cards promised
func with(rule: String) -> Array: return pieces.filter(func(p: Grow.Piece) -> bool: var c := Grow.card_of(p.card); return c != null and c.gift.size() > 0 and c.gift[0] == rule)
## How fast one walks on a hexagon, 1 = as always: slower in water and between the stone kings.
func pace_on(v: Vector2i, floats: bool) -> float:
	var k := 1.0; if not floats and g.w.wades(v): k *= Data.GIFTS.wade.pace
	if between(v): k *= Data.GIFTS.kings.pace
	return k
## Does a stone king of the cards stand near? They come with new land only, so all hexagons round them are written down once for each piece: at the horn every step of every road asks.
var _kings := {}
var _kings_of := 0
func between(v: Vector2i) -> bool:
	if _kings_of != pieces.size(): _kings_of = pieces.size(); _kings = {}; for p: Grow.Piece in with("kings"): for q: Array in p.land.kings: for u: Vector2i in around(q[0], Data.GIFTS.kings.near): _kings[u] = true
	return _kings.has(v)
## A tower that has just been placed, or stands near new land.
func bless(t: Tower) -> void:
	t.gifts = gifts_at(t.id, t.cell)
	if t.gifts.has("frost"): t.aim_cells(g.w)
	if not g.quiet: Growth.wear(t)
## What the land would do for a tower on this place.
func gifts_at(id: String, v: Vector2i) -> Dictionary:
	var o := {}; var near := func(list: Array, r: int) -> bool: return list.any(func(u): return Hex.dist(u, v) <= r)
	if Alliance.is_seat(id): return o          # they are for towers
	if Data.TOWERS.has(id) and with("oak").any(func(p): return near.call(p.extra.oak, Data.GIFTS.oak.near)): o.oak = true
	if Data.TOWERS.get(id, {}).get("kind", "") == "frost" and with("frost").any(func(p): return near.call(p.land.ice, Data.GIFTS.frost.near)): o.frost = true
	return o
## Those who come by the second road of a fork pay double.
func loot(gate: int) -> int:
	for p: Grow.Piece in with("loot"): if p.gates.size() > 1 and p.gates[1] in chain[gate]: return Data.GIFTS.loot.gold
	return 1

## The three cards of the next morning, worked out on a thread while the night is fought.
var later: Grow.Later
func think() -> void: if not later: later = Grow.Later.new(); var l := later; l.grow = grow.clone(); l.begin(func() -> void: l.cards.assign(Choose.ready(l.grow)))
var laid: PackedStringArray = []          ## the cards that were made for the coming choice: the land remembers them once one of them is taken
func cards() -> Array[Dictionary]: think(); var o := later.wait().cards; later = null; laid = PackedStringArray(o.map(func(c): return c.card)); return o
## Three others for whoever asks for them (Reroll): worked out as soon as the first three are, one after the other, so that the night has only one of these threads at a time.
var spare: Grow.Later
var gone_: Array = []            ## spares nobody wants any more, until their thread is through
func think_spare() -> void:
	if spare or Reroll.done(self) and g.state != g.NIGHT: return          # thought out by night they are for tomorrow: what he asked for today does not count
	spare = Grow.Later.new(); var l := spare; l.grow = grow.clone(); l.begin(func() -> void: l.grow.pass_over(l.grow.offers()); if l.grow.offers().size() == 3: l.cards.assign(Choose.ready(l.grow)))
func spare_ready() -> bool: return spare != null and spare.done() and spare.wait().cards.size() == 3
func take_spare() -> Array[Dictionary]: var o := spare.wait().cards; spare = null; laid = PackedStringArray(o.map(func(c): return c.card)); return o
func drop_spare() -> void:
	gone_ = gone_.filter(func(l): return not l.done() or l.wait() == null); if spare: gone_.append(spare); spare = null
func rest() -> void:
	drop_spare(); for l: Grow.Later in gone_: l.wait()
	if later: later.wait(); later = null          # before the game ends: no thread may be left behind

# ------------------------------------------------------------------ keeping it
## Tests and tools start the game with words behind it and write to a file of their own: they never touch the player's run.
static func file() -> String:
	var who := ""; for a in OS.get_cmdline_user_args(): who = a.substr(7) if a.begins_with("--keep=") else who if who else "bot" if a == "--bot" else "shot" if a.begins_with("--shot") else ""
	var at_ := SAVE if level == "" else SAVE.replace("valley", "valley_" + level); return at_ if OS.get_cmdline_user_args().is_empty() else at_.replace("valley", "valley_" + (who if who else "test"))          # each kind of tool its own, for several may run at once

## The run that was put aside, or {}. One from an older land cannot go on: its file is laid aside under another name, never written over, and the title says so once (older = its day).
static var older := 0
static func kept() -> Dictionary:
	var d := _read(file() + ".tmp")          # whole, and still beside the file: the game went down, or a virus scanner held on to it, before it could take its place. It is newer than the file
	if d: in_place(file())
	else: d = _read(file())
	if d.is_empty(): return {}
	if d.get("grow", {}).get("rules", Grow.RULES) != Grow.RULES:
		older = int(d.get("now", {}).get("day", 0)) + 1; var a := ProjectSettings.globalize_path(file()); DirAccess.rename_absolute(a, a.replace(".run", "_rules%d.run" % d.grow.rules)); return {}
	return d if d.get("version") == VERSION and d.get("grow", {}).get("rules") == Grow.RULES and d.has("morning") else {}
## The kept run of one of the levels, whichever is played now.
static func kept_of(l: String) -> Dictionary: var was := level; level = l; var d := kept(); level = was; return d
## What such a file holds, {} if it is not there or was cut short.
static func _read(at_: String) -> Dictionary:
	if not FileAccess.file_exists(at_): return {}
	var f := FileAccess.open(at_, FileAccess.READ); var d: Variant = f.get_var() if f and f.get_length() > 8 else null; return d if d is Dictionary else {}
## What was written beside a file (.tmp) takes its place. A virus scanner likes to read what has just been written, and as long as it does nobody may move it: then it is tried again, a tenth of a second at most. If it does not come free it stays beside the file, and whoever reads next finds it there.
static func in_place(at_: String) -> void:
	var a := ProjectSettings.globalize_path(at_)
	for i in 25:
		if DirAccess.rename_absolute(a + ".tmp", a) == OK: return          # it takes the place of the old one, on Windows too
		OS.delay_msec(4)
## now: the day as it stands (game.save()). Kept every morning (as soon as the last enemy has fallen), at the horn and when the game is left by day. land: new land is still to be chosen. night: the horn has sounded; whoever leaves then has one second try in a run, with a day before it, and after that the night begins again at once (game.go_on).
## won: the twelve nights are held and the player has not said yet whether it goes on.
## False if it could not be written (a full disk): the hud says so, and whoever wants to leave is asked (Hud.safe).
func keep(now: Dictionary, land := false, night := false, won := false) -> bool:
	if g.quiet: return true
	wrote = now.hash()
	if not won: Records.held(seed_, now.day, endless)
	# written beside the old file, read back, and only then put in its place: there is a whole run on the disk at every moment
	if FileAccess.file_exists(file() + ".tmp"): kept()          # the last one never got there: first that, or for a moment there would be none
	var f := FileAccess.open(file() + ".tmp", FileAccess.WRITE); if f: f.store_var({"version": VERSION, "kind": Long.LEVEL if long else "", "numbers": numbers, "grow": grow.save(), "roads": g.w.laid, "endless": endless, "past": past, "worth": worth, "morning": g.morning, "now": now, "land": land, "night": night, "second": second, "won": won, "decrees": decrees, "decided": decided, "commander": commander, "allies": allies, "boss": boss, "luck": luck, "diary": Diary.book(), "minds": minds if night else {}, "mind_of": mind_of if night else 0}); f.close()
	free_to_read(file() + ".tmp")
	if not f or _read(file() + ".tmp").is_empty():          # the disk is full: the run that was kept before stays
		if f: DirAccess.remove_absolute(ProjectSettings.globalize_path(file() + ".tmp"))          # (not opened: then what lies there is an older one, and whole)
		tell_lost(true); return false
	in_place(file()); older = 0; tell_lost(false); return true          # what the title said about an old one is over
var lost := false                ## the last try to keep it failed: what was done since then is not on the disk
func tell_lost(is_: bool) -> void:
	if is_: wrote = 0          # it is tried again although nothing new was ordered
	if is_ != lost: lost = is_; if g.hud: g.hud.kept_or_not()
var wrote := 0                   ## the day it last wrote, as a number: is there anything new to keep? (Game.keep_new)
## A virus scanner may hold on to what has just been written: a tenth of a second at most, then it is taken as it is.
static func free_to_read(at_: String) -> void:
	for i in 25:
		if not FileAccess.file_exists(at_) or FileAccess.open(at_, FileAccess.READ): return
		OS.delay_msec(4)
## While the title is open: a new valley, and the one that was put aside, are grown on a thread, so that both begin at once.
static var seen := {}            ## what foresee() has made and foreseen() has found: {run, world}
static var _ahead := []          ## [how, {run, world}, task]
static func foresee() -> void:
	if _ahead: return
	for how: Dictionary in [{"seed": new_seed("")}, kept()]:
		if how.is_empty(): continue
		var o := {}; _ahead.append([how, o, WorkerThreadPool.add_task(func() -> void: o.run = Run.new(); o.world = o.run.open(null, how))])
## The number of the valley that is ready, for the button on the title.
static func anew() -> Dictionary: return {"seed": next_seed()} if level == "" else {"seed": new_seed(level), "level": level}          ## the same level once more
static func next_seed() -> int: return _ahead[0][0].seed if _ahead else new_seed("")
## A new valley begins on other land than the last three did (Records knows their seeds).
static func new_seed(l: String) -> int:
	var was := level; level = l; var kind := func(s: int) -> String: return Roads3.kind_of(s) if l == Roads3.LEVEL else Grow.kind_of(s)
	var late: Array = Records.read().last.slice(-3).map(func(r): return kind.call(int(r[0]))); level = was; var o := randi() % 1000000 + 1
	while kind.call(o) in late: o = randi() % 1000000 + 1
	return o
static func foreseen(how: Dictionary) -> bool:
	seen = {}
	for a: Array in _ahead:
		WorkerThreadPool.wait_for_task_completion(a[2])
		if a[1].world and (how.get("grow") == a[0].get("grow") if how.has("grow") else how == a[0]): seen = a[1]
	_ahead.clear(); return not seen.is_empty()
static func hush() -> void:          # the game ends: no thread and no land may be left behind
	for a: Array in _ahead: WorkerThreadPool.wait_for_task_completion(a[2])
	_ahead.clear(); seen = {}; Growth.hush()
static func take_seen() -> World: var x: World = seen.world; seen = {}; return x
static func forget() -> void: for x: String in [file(), file() + ".tmp"]: if FileAccess.file_exists(x): DirAccess.remove_absolute(ProjectSettings.globalize_path(x))

# ------------------------------------------------------------------ the decrees (Data.DECREES)
## Is this decree of any use to whoever leads: it speaks of no building at all, of a work, or of a tower he can build. A tower on nobody's own list belongs to everybody.
static func suits(k: String, who: String) -> bool:
	if Data.DECREES[k].has("whose"): return who in Data.DECREES[k].whose          # it brings something only he can use
	return not Data.DECREES[k].has("who") or Data.DECREES[k].who.any(func(id): return Data.WORKS.has(id) or id in Commanders.ALL[who].towers or Data.TOWERS.has(id) and not Commanders.ALL.values().any(func(c): return id in c.towers))
## The three that lie there on the morning after n nights, [] on any other. Dealt from the seed and the commander alone: a run that is taken up again finds the same three, and none comes twice.
## had = what he has decreed already: it is not laid before him again (another version of the game may have dealt otherwise), the next ones move up. Whoever has too few cards of his own sees some again that he has passed over: there are always three.
func dealt(n: int, had := []) -> Array:
	var days: Array = R.get("decrees", Data.DECREE_DAYS); if not n + 1 in days: return []
	var r := RandomNumberGenerator.new(); r.seed = hash([seed_, 31]); var all := shuffled(Data.DECREES.keys().filter(suits.bind(commander)), r); var pool := all.duplicate(); var o := []
	for day: int in days:
		for a: Dictionary in allies:          # what an ally lends has its decrees too, from the first deal after he came: what lay there before stays as it was
			var his := Data.DECREES.keys().filter(func(k): return a.day < day and not k in all and Data.DECREES[k].get("who", []).any(func(t): return t in Alliance.lends(a.who)))
			if his: r.seed = hash([seed_, 31, day]); all += his; pool = shuffled(pool + his, r)
		if day == n + 1: for k in had: pool.erase(k)
		o = pool.filter(func(k): return day >= Data.DECREES[k].get("from", 0) and day <= Data.DECREES[k].get("until", 99)); var now := o.filter(func(k): return not Data.DECREES[k].has("from")); o = o.slice(0, 3)
		if now and not o.any(func(k): return k in now): o[2] = now[0]          # one of them always speaks of something that may stand already
		for k in o: pool.erase(k)
		if day == n + 1: break
	for late in [false, true]: for k in all: if o.size() < 3 and not k in o and not k in had and n + 1 >= Data.DECREES[k].get("from", 0) and (late or n + 1 <= Data.DECREES[k].get("until", 99)): o.append(k)
	return o
## The day begins: is there something to decree?
func deal() -> void: skipped(); calls = Alliance.offer(seed_, Commanders.ALL[commander].colors, allies) if ally_due() else []; asked = [] if decided == g.day else Reroll.morning(self); Wager.offer(self)
## Has an ally not been picked who was due by now? (A run from before there were any is asked on its next morning.)
static var alone := "--ally=none" in OS.get_cmdline_user_args()          ## for tests that are about something else, and bots that go without
func ally_due() -> bool: return not alone and boss.slain > allies.size() and not grows(g.day) if long else not alone and R.allies.filter(func(n): return g.day >= n).size() > allies.size()
func owes_pick() -> bool: return not (asked.is_empty() and calls.is_empty())
## The player has picked an ally: he is there from now on, and brings the first skill of his branch.
func ally(i: int) -> void:
	var a: Dictionary = calls[i].duplicate(); a.day = g.day; Diary.say("ally", {"who": a.who, "branch": a.branch, "offered": calls.map(func(c): return c.who)}); calls = []; allies.append(a); Commanders.allies = allies; var gift: String = Alliance.skills(a)[0].id
	for m: Dictionary in [{"skills": g.skills, "res": g.res}, g.morning]:          # this day played again begins with them, too
		if m.has("skills") and not gift in m.skills: m.skills.append(gift)
		if a.who == "tollkeeper" and m.has("res"): m.res.silver = m.res.get("silver", 0) + Alliance.SILVER
	g.uphold()
## The plans of the next nights, as they will come if nothing changes: looked at, not lived.
func foretell(n: int) -> Array:
	var was := past.duplicate(); var kept_ := _plans.duplicate(); var o := []
	for i in n: var k: int = g.day + 1 + i; var p := plan(k); o.append(p); if past.size() < k: past.append(p.mood)
	past = was; _plans = kept_; return o
## The player has picked: from now on it holds.
func enact(id: String) -> void:
	if not id in asked: return
	Diary.decree(id, asked); decrees.append(id); asked = []; decided = g.day; uphold()
## Every tower learns what holds. On the main thread only: open() may run beside the game (foresee), so it does not do this itself.
func uphold() -> void:
	g.uphold()
## What the decrees bring at dawn.
func gains() -> Dictionary:
	var o := {}
	for row: Dictionary in Tower.laws.filter(func(r): return r.has("gains")):
		var n: int = g.works.values().filter(func(x): return x.id in row.who).size() if row.has("who") else 1
		for k: String in row.get("gains", {}): if n: o[k] = o.get(k, 0) + row.gains[k] * n
	return o
## So much of its stone does it still cost to make a tower better.
func up_stone() -> float: return Tower.laws.reduce(func(a, row): return a * row.get("up_stone", 1.0), 1.0)
