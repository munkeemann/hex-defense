class_name Deed
extends RefCounted
## What one tower does that no weapon in Data.TOWERS does. A tower whose row says kind "deed", or that has a script scripts/deed/<tid>.gd (extends Deed), gets one of these: t = the tower, g = the game. Every hook here does nothing or the plain thing; a script overrides only what it needs. The guide with an example: night/swarm/DEED.md.
## RULES. Nothing here may roll dice (no randf, no Time): a day is played again from its save and must run the same. What has to outlive the night stands in `memory` (numbers, words, lists: it is saved, undone and brought back with the tower). What belongs to one night only is a plain var and is cleared in dusk().
var t: Tower
var g: Node3D
var memory := {}              ## saved with the tower
var pick := 0                 ## which of its options() is chosen (the switch in the panel); saved too

# ------------------------------------------------------------------ the hooks
## It stands. new = just ordered by the player (or a bot), not brought back from a save.
func placed(_new: bool) -> void: pass
## It is about to be taken down, by day.
func gone() -> void: pass
## "" if it may be taken down, else the reason in five words.
func stays() -> String: return ""
## The horn has blown, the switch is as the player left it. Here it clears what it counted last night. Its toll() is paid right after; paid says whether.
func dusk() -> void: pass
var deep := false             ## (it is in the middle of struck)
var paid := false             ## tonight: its toll was asked and paid
## The night is held, the castle has not been mended yet and nothing has come in. Change `memory` here if the night has left something behind.
func dawn() -> void: pass
## What it brings in the morning, {"gold": 12, "silver": 5}. It is asked twice (once for the save): only reckon, change nothing.
func brings() -> Dictionary: return {}
var owed := {}                ## the same out of the file of a won run that goes on: what this night has counted is gone by then
## Does it uncover whoever hides in its reach tonight ("can": "sight" in its row)? One that is not paid, or forbids something else, does not.
func sees() -> bool: return true
## Every step of the night (1/20 to 1/60 of a second).
func step(_dt: float) -> void: pass
## kind "deed": may it act now? Asked whenever its pause (cd) is over. The plain answer: somebody it may aim at is in reach. cd 0 = never asked.
func ready() -> bool: t.target = t.choose(g); return t.target != null
## kind "deed": the moment its animation "fire" comes to the blow. f = whom it aimed at (null if he is gone). strike(f) hurts one, all_in_reach() lists them.
func fires(_f: Foe) -> void: pass
## Whom it aims at. Whoever is nearest to the castle, if nothing else is said (Tower.nearest).
func aims() -> Foe: return t.nearest(g)
## Every tower that shoots by itself (any kind): one shot or blow has left.
func fired() -> void: pass
## How much a blow of its own is worth on this enemy, before armor.
func worth(_f: Foe, n: float) -> float: return n
## A blow of its own has landed and left n behind the armor. He may be dead.
func struck(_f: Foe, _n: float) -> void: pass
## Somebody has fallen within its reach (t.cells). by = the tower that felled him, null = the castle, a skill.
func fell(_f: Foe, _by: Tower) -> void: pass
## A tower it listens to ("ear" in its own numbers: hexagons round its ground) has struck somebody who is still alive.
func called(_by: Tower, _f: Foe) -> void: pass
## The castle has lost n health: to an enemy (f), or paid to a tower (f = null).
func bled(_n: float, _f: Foe) -> void: pass
## A wall of its own (stand_wall) is broken or its time is up.
func broken(_x: Wall) -> void: pass
## Somebody whom it took away (take_away) is back on the road.
func back(_f: Foe) -> void: pass
## kind "summon": do its soldiers come out tonight?
func musters() -> bool: return true
## What the towers round it get, as rows like those of a pick (Tower.add): {"touch": {"arc": 60, "text": "Wider fan"}, "reach": {"dmg": 1.1, "text": "+10% damage"}}. touch = they stand side by side, reach = within its range, on = they stand on its floor ("base" in its row). Mostly it stands in the json ("lends"). Two towers of the same name do not add up. If the answer changes in the night, call Deed.lend(g).
func lends() -> Dictionary: return t.d.get("lends", {})
## The same row for this one of them: another one if it is not the same for all (a step of a terrace), {} for nothing. Change the row and give it back.
func lends_to(_x: Tower, _how: String, row: Dictionary) -> Dictionary: return row
## How much castle health it takes at dusk. 0 = none. The plain way: "toll" in its row's "own" numbers, only if its switch says so.
func toll() -> int: return maxi(1, int(num("toll")) - int(Skills.number(g, "thrift", 0.0))) if num("toll") > 0.0 and (options().is_empty() or pick > 0) else 0
## The switch in its panel, by day: the words for each state. A tower with a toll has one by itself; pick 0 is "no".
func options() -> Array: return ["Pay nothing tonight", "Pay %d health tonight" % maxi(1, int(num("toll")) - int(Skills.number(g, "thrift", 0.0)))] if num("toll") > 0.0 and not t.d.get("always", false) else []
## Which of its options() a good player takes tonight (the bots). The plain way for a toll: pay while the castle has plenty left.
func wise() -> int: return int(num("toll") > 0.0 and g.hp - num("toll") >= 65.0) if options().size() > 1 else 0
## More lines for its panel: [["Grudge", "34 of 60"]]. The numbers named by "show" in the json are there already.
func says() -> Array: return []
## For the save. Override neither: put things into `memory`.
func keep() -> Dictionary: return memory.merged({"_pick": pick}).duplicate(true)
func recall(m: Dictionary) -> void: memory = m.duplicate(true); pick = int(memory.get("_pick", 0)); memory.erase("_pick")

# ------------------------------------------------------------------ what a script may use
## One of its own numbers ("own" in the json), with what the picks do to it: "own": {"burst": 40} adds, "times": {"burst": 1.5} multiplies. "rise": {"burst": 20} in its row = so much more at every level.
func num(k: String, law := {}) -> float: return number(t, k, law if law else t.law)
static func number(t_: Tower, k: String, law: Dictionary) -> float: return (float(t_.d.get("own", {}).get(k, 0.0)) + float(t_.d.get("rise", {}).get(k, 0.0)) * (t_.lvl - 1) + float(law.get("own", {}).get(k, 0.0))) * float(law.get("times", {}).get(k, 1.0))
## Has the player picked this one? "a1", "b3".
func has(p: String) -> bool: var i := int(p.right(1)) - 1; return i < t.picks.size() and t.picks[i] == p.left(1)
## A blow of its own: armor, marks, commander, all as for any tower. n: else its damage.
func strike(f: Foe, n := -1.0) -> void: g.strike(f, t.dmg() if n < 0.0 else n, t)
## Everybody in reach whom a blow of this tower can touch; seen = only whom it may aim at.
func all_in_reach(seen := false) -> Array: return g.near(t.cells).filter(func(f: Foe) -> bool: return not f.dead and (Traits.may(t, f) if seen else Traits.meets(t, f)))
## The one of these with the most health left; the first among equals.
static func strongest(l: Array) -> Foe:
	var o: Foe = null; for f: Foe in l: if o == null or f.hp > o.hp: o = f
	return o
## All towers in reach (touch = only those side by side with it), itself not among them.
func friends(touch := false) -> Array: return Blows.helped(g, t, 1 if touch else t.base_range())
## All towers that stand on its floor (its row says "base": how high the floor lies over the ground).
func aboard() -> Array: return g.towers.values().filter(func(x: Tower) -> bool: return x != t and g.floor_of(x.foot) == t)
## Its ground rises or sinks by so many levels: {hexagon: 1}. Only from placed(true) and gone(); the heights are saved with the land.
func lift(by: Dictionary) -> void:
	for v: Vector2i in by: if by[v]: lift_one(v, by[v])
	for x: Tower in g.towers.values(): if Hex.dist(x.cell, t.cell) < 15: x.aim_cells(g.w)
func lift_one(v: Vector2i, n: int) -> void:
	g.w.set_level(v, g.w.h[v] + n)
	if seen(): g.board.shift(v, func(_end): pass)
	else: g.board.bh[v] = g.w.h[v]
## Hexagons right beside its ground.
func beside() -> Array:
	var o := []; for v: Vector2i in t.foot: for i in 6: var u := Hex.next(v, i); if not u in t.foot and not u in o and g.w.h.has(u): o.append(u)
	return o
## Goods in the middle of the night (at dawn: brings).
func give(k: String, n: int, at := Vector3.INF) -> void: if n > 0: g.give(k, n, t.position + Vector3(0, t.top + 0.4, 0) if at == Vector3.INF else at)
## Castle health for a deed in the night (each ringing, each flight). False: the castle has too little left (FLOOR), nothing was taken, do not do it.
func pay_health(n: int) -> bool: return pay(g, t, asks(n))
## What a deed of this price really takes: one less with Small Print, but never nothing.
func asks(n: int) -> int: return maxi(1, n - int(Skills.number(g, "thrift", 0.0))) if n > 0 else 0
## Can the castle spare it? What costs nothing can be done at any time.
func spares(n: int) -> bool: return n <= 0 or g.hp - asks(n) >= FLOOR
## Does anybody look? Effects (g.fx, g.sfx) say nothing by themselves for the bots; ask this before you build nodes of your own.
func seen() -> bool: return not g.quiet
func play(n: String) -> void: if seen(): t.play(n)

# ---- what may befall an enemy. All of it ends by itself, and one sees a sign over his head while it lasts (Woes).
## A stealthed one is seen by everybody.
static func reveal(f: Foe, secs: float) -> void: if f.sneaks: f.woes.shown = maxf(f.woes.get("shown", 0.0), secs)
## A flyer sinks low: every tower can strike him. He flies on.
static func pull_down(f: Foe, secs: float) -> void: if f.air: f.woes.low = maxf(f.woes.get("low", 0.0), secs); f.pulled = true
## His armor is broken for a while.
static func crack(f: Foe, secs: float) -> void: if f.armored: f.bare_for = maxf(f.bare_for, secs)
## He takes so many times the damage from everybody. The stronger mark holds.
static func mark(f: Foe, times: float, secs: float) -> void: if times >= f.woes.get("mark", [1.0])[0]: f.woes.mark = [times, secs]
## So much of his pace is left (0.6 = 40% slower), without frost on him. Kings feel half.
static func slow(f: Foe, left: float, secs: float) -> void:
	if f.slow <= 0.0: f.woes.tar = true
	f.take_cold(left, secs)
## He stands still. Never for ever: afterwards nobody can hold him for longer than he was held, and each further time in his life is a third shorter; kings half as long. False: he cannot be held now.
const LONGEST := 6.0
static func hold(f: Foe, secs: float) -> bool:
	var n: int = f.woes.get("times", 0); secs = minf(secs, LONGEST) * pow(0.67, n) * (0.5 if f.tag == "boss" else 1.0)
	if secs < 0.15 or not Blows.hold(f, secs, true): return false
	f.woes.free = secs + maxf(Blows.FREE, secs * 1.25); f.woes.times = n + 1; f.woes.bound = secs; return true
## No healing reaches him, and if he falls he stays down.
static func seal(f: Foe, secs: float) -> void: f.woes.shut = maxf(f.woes.get("shut", 0.0), secs)
## He is gone from the road and comes back at the same place so many seconds later (back). Kings do not go. The night waits for him.
func take_away(f: Foe, secs: float) -> bool:
	if f.dead or f.tag == "boss" or f.woes.has("went"): return false
	f.woes.went = true; g.foes.erase(f); Foe.moved += 1; for m: Drill.Man in g.men: if m.foe == f: m.leave()          # all who fought him, not only the one who held him
	for x: Tower in g.towers.values(): if x.target == f: x.target = null
	for x: Tower in g.towers.values(): if x.held == f: x.held = null; x.heat = 0.0          # a ray does not follow him aboard
	f.visible = false; g.away.append([f, secs, t.get_instance_id()]); return true

## A gate or beam across the road: whoever walks into one of its hexagons stops and strikes it until it breaks or its time is up. big = it only stops trolls and all their size.
class Wall:
	var by: Deed; var cells := {}; var hp := 1.0; var full := 1.0; var secs := 10.0; var big := false; var least := 1.5; var before := 0.35; var past := 9.0; var met := {}          # least: whoever is smaller walks under it, if it is big. before, past: he stops so far on his way over its hexagon (0.5 is the middle), and who is further than past goes on
func stand_wall(cells: Array, hp: float, secs: float, big := false) -> Wall:
	var x := Wall.new(); x.by = self; for v in cells: x.cells[v] = true
	x.hp = hp; x.full = hp; x.secs = minf(secs, 25.0); x.big = big; g.walls.append(x); return x
## The hexagons of road right before it (in reach, on a road they may walk), nearest first.
func road_before() -> Array:
	var r := Drill.roads(g); var m := Hex.middle(t.foot); var l := t.cells.keys().filter(func(v): return r.has(v)); l.sort_custom(func(a, b): var x := Hex.centre(a).distance_squared_to(m); var y := Hex.centre(b).distance_squared_to(m); return x < y - 0.001 or absf(x - y) <= 0.001 and a < b); return l

# ------------------------------------------------------------------ how the game calls them
const FLOOR := 10.0           ## towers never take the castle below this
static func of(id: String, t_: Tower, game: Node) -> Deed:
	var path := Rows.AT + id + ".gd"; var own := ResourceLoader.exists(path); if not own and Data.TOWERS[id].kind != "deed" and not Data.TOWERS[id].has("lends") and not Data.TOWERS[id].has("own"): return null
	var o: Deed = load(path).new() if own else Deed.new(); o.t = t_; o.g = game; return o
static func all(game: Node3D) -> Array: return game.towers.values().filter(func(x): return x.deed != null)
## Castle health for a tower, by day or night.
static func pay(game: Node3D, who: Tower, n: int) -> bool:
	if n <= 0: return true
	if game.hp - n < FLOOR: if not game.quiet: game.fx.label(who.position + Vector3(0, who.top + 0.5, 0), "Castle too weak", Color("ff9a7a"), 34)
	if game.hp - n < FLOOR: return false
	game.hp -= n; Diary.say("paid", {"id": who.id, "at": Diary.at(who.cell), "health": n}); bleeds(game, n, null)
	if not game.quiet: game.fx.label(game.castle.position + Vector3(0, 3.2, 0), "-%d" % n, Color("c79bff"), 44); game.fx.ring(who.position, Color(0.72, 0.5, 1.0, 0.8), 1.4 * who.wide(), 0.6); game.hud.changed()
	return true
static func bleeds(game: Node3D, n: float, f: Foe) -> void: game.bled += n; if n > 0.0: for x: Tower in all(game): x.deed.bled(n, f)
static func nightfall(game: Node3D) -> void:
	game.walls.clear(); game.away.clear(); game.bled = 0.0; var l := all(game)
	for x: Tower in l: x.deed.paid = false; x.deed.owed = {}; x.deed.dusk()
	for x: Tower in l: var n: int = x.deed.toll(); if n > 0: x.deed.paid = pay(game, x, n)
	lend(game)
static func night(game: Node3D, dt: float) -> void:
	for x: Array in game.away.duplicate():
		x[1] -= dt; if x[1] > 0.0: continue
		game.away.erase(x); var f: Foe = x[0]; f.visible = true; game.foes.append(f); Foe.moved += 1; f.told = Vector2i(-999, -999); var by: Variant = instance_from_id(x[2]); if by is Tower: by.deed.back(f)
	for x: Wall in game.walls.duplicate(): x.secs -= dt; if x.secs <= 0.0: down(game, x)
	for x: Tower in game.towers.values(): if x.deed: x.deed.step(dt)
static func down(game: Node3D, x: Wall) -> void: game.walls.erase(x); if is_instance_valid(x.by.t): x.by.broken(x)
static func fallen(game: Node3D, f: Foe, by: Tower) -> void: for x: Tower in all(game): if x.cells.has(f.cell) or by and x.deed.num("fetch") > 0.0 and by in x.deed.friends(true): x.deed.fell(f, by)          # "fetch" in its own numbers: also whom the towers beside it fell, wherever that is
## What the towers bring after the last night of a run that is won, kept beside its save, and given to them again when it goes on another day.
static func to_bring(game: Node3D) -> Dictionary:
	var o := {}; for x: Tower in all(game): o[x.key()] = x.deed.brings()
	return o
static func bring_later(game: Node3D, o: Dictionary) -> void: for v: Vector2i in o: if game.towers.has(v) and game.towers[v].deed: game.towers[v].deed.owed = o[v]
static func dawns(game: Node3D) -> void: night_over(game); for x: Tower in all(game): x.deed.dawn()
static func night_over(game: Node3D) -> void:
	for x: Wall in game.walls.duplicate(): down(game, x)
	for x: Array in game.away: if is_instance_valid(x[0]): x[0].queue_free()
	game.away.clear()
## The wall he has run into, if there is one.
static func stops(game: Node, f: Foe) -> Wall:
	if f.air or f.wet: return null
	for x: Wall in game.walls: if x.cells.has(f.cell) and f.s >= x.before and f.s <= x.past and (not x.big or f.size >= x.least): return x
	return null
static func batter(game: Node3D, f: Foe, x: Wall) -> void:
	x.hp -= f.d.get("blow", 10.0) * Drill.fierce(game) * (1.5 if f.tag == "boss" else 1.0); if not game.quiet: game.fx.chips(f.breast(), Color("b9ab92"), 4); game.sfx.play("clank", -16, 0.8); Voices.say(game, f, "strike")
	if x.hp <= 0.0 and x in game.walls: down(game, x)
## Who lends what to whom: counted when something is built, picked, taken down, and at dusk. First the touching ones, then those in reach, for a tower on a terrace sees further itself. Of two givers of one name the better one counts.
static var ears := {}          ## tower -> the deeds that listen to it
static func lend(game: Node3D) -> void:
	ears = {}; if not game.w: return
	for x: Tower in all(game): if x.deed.num("ear") > 0.0: for y: Tower in Blows.helped(game, x, int(x.deed.num("ear"))): if y.id != x.id: ears.get_or_add(y, []).append(x.deed)
	var had := {}; for x: Tower in game.towers.values(): if x.lent: had[x] = true; x.lent = []; x.aim_cells(game.w)
	var l := all(game); if l.is_empty(): return
	var order := range(l.size()); order.sort_custom(func(a, b): return l[a].lvl > l[b].lvl or l[a].lvl == l[b].lvl and a < b); l = order.map(func(i): return l[i])
	for how: String in ["on", "touch", "reach"]:
		var new := {}
		for x: Tower in l:
			var row: Dictionary = x.deed.lends().get(how, {}).duplicate(true); var more: Dictionary = x.law.get("lend", {}).get(how, {}); if more: Tower.add(row, more); row.text = more.get("text", row.get("text", "helps"))
			if row.is_empty(): continue
			row.name = x.d.name; row.from = x.id
			for y: Tower in x.deed.aboard() if how == "on" else x.deed.friends(how == "touch"):
				if y.lent.any(func(r): return r.from == x.id and r.how == how): continue
				var mine: Dictionary = x.deed.lends_to(y, how, row.duplicate(true)); if mine: mine.how = how; y.lent.append(mine); new[y] = true
		for y: Tower in new: y.aim_cells(game.w)
## What all switches together take from the castle tonight.
static func tolls(game: Node3D) -> int: return all(game).reduce(func(a, x): return a + x.deed.toll(), 0)
## Does anything here deal in grave silver? Only then the bar shows it.
static func silver(game: Node3D) -> bool: return Toll.here(game) or game.res.get("silver", 0) > 0 or game.towers.values().any(func(x): return x.d.get("silver", false))
## The lines and the switch in its panel.
static func panel(h: Hud, par: Node, x: Tower) -> void:
	for q: Array in x.deed.says(): h.stat(par, q[0], str(q[1]))
static func switch_(h: Hud, par: Node, x: Tower) -> void:
	var o: Array = x.deed.options(); if o.is_empty() or h.g.state != h.g.BUILD: return
	var b := h.button(par, o[clampi(x.deed.pick, 0, o.size() - 1)], 18, "slim"); b.name = "Switch"; if not h.is_pad: h.key_on(b, "P")
	if x.deed.pick: b.modulate = Color(1.0, 0.92, 0.78)
	b.pressed.connect(func(): h.g.flip(x))
