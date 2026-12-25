class_name Sites
## Neutral sites: old things that stand on new land like towers do and strike nobody. As long as a tower of the player touches one it works for him; when that tower goes, it is lost again.
## Where one stands is worked out with the land itself (Grow.add calls seat), from a stream of its own: no hexagon of the land and no card changes by it. Runs from before 24 Dec 2026 have none (Grow.sites).
## Models: art/sites.py -> assets/wonders/site_<kind>.glb, and site_flag_<commander>.glb in his colours beside whichever is held (site_flag.glb for whoever has none). Numbers and words: KINDS. Tests: tools/sites.sh.
## shape = its ground (Hex.SHAPES, never turned: its front looks at the player), level = how high it likes to stand, tall = what one has to see of it, from and until = the steps of growth it may come with, says = what it gives, at most four words.
## does = a row like those of the decrees, for all towers. gives = each dawn. sees = the stealthed so many hexagons round it. opens = a tower the commander does not have, the first of these.
## (opens: Legends of the other commander at their usual price, until towers of its own are drawn for a site. Whoever has one puts its name first in the list.)
const KINDS := {
	"garden": {"name": "Hermit's Garden", "shape": "triangle", "level": [0, 2], "tall": 0.8, "from": 1, "until": 4, "gives": {"gold": 25, "mana": 10}, "says": "+25 gold, +10 mana daily", "flag": [1.05, -0.95], "color": Color("a6dc8c")},
	"armory": {"name": "Old Armory", "shape": "chevron", "level": [0, 3], "tall": 1.0, "from": 1, "until": 99, "does": {"vs": {"armor": 1.4}}, "says": "armored take +40%", "flag": [2.05, -0.62], "color": Color("c9d2de")},
	"falcons": {"name": "Falconer's Cliff", "shape": "dot", "level": [2, 7], "tall": 1.6, "from": 1, "until": 99, "does": {"vs": {"air": 1.4}}, "says": "flyers take +40%", "flag": [0.62, -0.42], "color": Color("ffe0b0")},
	"watch": {"name": "Watch Ruin", "shape": "dot", "level": [1, 6], "tall": 1.6, "from": 2, "until": 99, "sees": 6, "says": "spots stealthed, 6 hexagons", "flag": [0.62, -0.42], "color": Color("9cc6ff")},
	"anvil": {"name": "Giant's Anvil", "shape": "pair", "level": [0, 5], "tall": 0.9, "from": 2, "until": 99, "opens": ["volcano", "colossus"], "says": "unlocks %s", "flag": [1.25, -0.12], "color": Color("ff9a5c")},
	"star": {"name": "Fallen Star", "shape": "triangle", "level": [0, 4], "tall": 0.7, "from": 2, "until": 99, "opens": ["dragon", "cathedral"], "says": "unlocks %s", "flag": [1.05, -0.95], "color": Color("ffe08a")}}
const OFTEN := 50              ## of a hundred cards so many bring one,
const LATE := 80               ## and more if the run still has none after its second piece

# ------------------------------------------------------------------ where they stand
## Called by Grow.add for each new piece. The kind hangs on the seed, the step and the card alone, so it is the same wherever the card is laid; the place is the best one that shape finds there.
static var told: Array = []              ## for pictures and tests: these kinds, one on every piece, in this order (--sites=garden,watch)
static func seat(g: Grow, p: Grow.Piece) -> void:
	var r := Grow.Dice.new([g.seed_, p.index, p.card.hash() & 0x7FFFFFFF, 57])
	if told:
		for k: String in told: if not k in g.sited: var on := _place(g, p, k, _road(g, p), r); if on: p.site = made(k, on); g.sited.append(k); return
		return
	if r.integers(100) >= (LATE if g.sited.is_empty() and p.index > 2 else OFTEN): return
	var may := KINDS.keys().filter(func(k): return not k in g.sited and p.index >= KINDS[k].from and p.index <= KINDS[k].until); var road := _road(g, p)
	while may:
		var k: String = may[r.integers(may.size())]; may.erase(k); var on := _place(g, p, k, road, r); if on.is_empty(): continue
		p.site = made(k, on); g.sited.append(k); return
## All that is ever known of one, its rim too: the thread that lets land rise reads it, so nothing is added later.
static func made(k: String, on: Array[Vector2i]) -> Dictionary: var s := {"kind": k, "cells": on}; rim(s); return s
## How far every hexagon near the new road lies from it (up to 4), and where nothing may stand: 0. Every gate from the first new one on belongs to this piece: in Three Roads also the ends of the side roads it led over.
static func _road(g: Grow, p: Grow.Piece) -> Dictionary:
	var o := {}; var open: Array[Vector2i] = []
	for m in range(p.gates[0] if p.gates else g.gates.size(), g.gates.size()): for t in g.gates[m].tail: for i in t: o[Grow.cell_of(i)] = 0
	for q: Dictionary in p.splits: for l: Array in q.ways: for v: Vector2i in l: o[v] = 0
	open.assign(o.keys())
	for v in open:          # it grows while it is read
		if o[v] < 4: for d in 6: var u := Hex.next(v, d); if not o.has(u): o[u] = o[v] + 1; open.append(u)
	return o
## May a tower of one hexagon stand here?
static func _good(g: Grow, v: Vector2i) -> bool: var i := Grow.id_of(v); return g.own[i] >= 0 and g.lev[i] >= 0 and not Grow.SOLID[g.kind[i]] and g.kind[i] != Grow.BROOK and not (g.goods and g.kind[i] == Grow.FIELD) and not g._skin(i) in [4, 5]
## Two steps from the road (so a tower stands between the two and strikes at both), free ground all round, in sight, not at a gate. Of all such places the one that suits it best.
static func _place(g: Grow, p: Grow.Piece, k: String, road: Dictionary, r: Grow.Dice) -> Array[Vector2i]:
	var d: Dictionary = KINDS[k]; var best: Array[Vector2i] = []; var most := -INF; var gates: Array = p.gates.map(func(m): return Grow.cell_of(g.gates[m].cell)) + [p.closed] + p.also
	for i in p.cells:
		var v := Grow.cell_of(i); var l := g.lev[i]; var luck := r.uniform(0.0, 1.2)
		if l < 0 or road.get(v, 9) < 2 or road.get(v, 9) > 4 or not _good(g, v): continue
		var on := Hex.stand(d.shape, v); if not on.all(func(u): return _good(g, u) and g.own[Grow.id_of(u)] == p.index and g.lev[Grow.id_of(u)] == l and road.get(u, 9) > 1): continue
		if gates.any(func(q): return on.any(func(u): return Hex.dist(q, u) < 5)): continue
		var free := 0; var near := 9; var level := 0; var seen_ := {}
		for u in on:
			for e in 6:
				var x := Hex.next(u, e); if x in on or seen_.has(x): continue
				seen_[x] = true; if not _good(g, x) or road.get(x, 9) == 0: continue
				free += 1; near = mini(near, road.get(x, 9)); level += int(g.lev[Grow.id_of(x)] == l)
		if free < 3 or near > 2: continue          # whoever claims it can strike at the road from there
		if not _seen(g, on[-1], d.tall): continue
		var off := maxi(0, maxi(d.level[0] - l, l - d.level[1])); var s := luck + minf(level, 6) * 0.25 + minf(free, 8) * 0.12 - off * 0.7 - (near - 1) * 0.5
		if k in ["falcons", "watch"]: s += 0.35 * mini(l, d.level[1])          # they want to look far
		if s > most: most = s; best = on
	return best
## Does the player see it, looking north from the usual height? (Wonders.seen asks the same of a world.)
static func _seen(g: Grow, v: Vector2i, up: float) -> bool:
	var y := World.foot(g.lev[Grow.id_of(v)])
	for k in range(1, 14):
		var l := g.sight[Grow.id_of(v + Vector2i(0, k))]; if l > -90 and World.foot(l) > y + up + (k * Hex.S3 - Hex.S3 * 0.5) * 0.7265: return false
	return true
## The world learns that nobody builds or walks there. Asked again whenever land is added: it does nothing twice.
static func mark(w: World, p: Grow.Piece) -> void:
	if p.site.is_empty() or w.feat.get(p.site.cells[0], "") == "site": return
	for v: Vector2i in p.site.cells: w.feat[v] = "site"; if w._id.has(v): w._shut[w._id[v]] = -1
	w._stale()

# ------------------------------------------------------------------ whose they are
static var held: Array = []              ## the kinds that work for the player just now
static var mute := false                 ## a day is being put back: nothing is told
static func all(g: Node3D) -> Array: return g.run.pieces.filter(func(p): return not p.site.is_empty()) if g.run else []
static func at(g: Node3D, v: Vector2i) -> Dictionary:
	for p: Grow.Piece in all(g): if v in p.site.cells: return p.site
	return {}
static func rim(site: Dictionary) -> Dictionary:
	if site.has("rim"): return site.rim
	var o := {}; for v: Vector2i in site.cells: for d in 6: var u := Hex.next(v, d); if not u in site.cells: o[u] = true
	site.rim = o; return o
static func touched(g: Node3D, site: Dictionary) -> bool: return rim(site).keys().any(func(v): var t: Tower = g.tower_at(v); return t != null and not t.d.has("seat"))          # (the house of an ally claims nothing)
## Would this tower touch a site that nobody holds?
static func free_at(g: Node3D, id: String, v: Vector2i, turned: int) -> bool:
	for p in all(g): if not p.site.kind in held: var r := rim(p.site); if Hex.dist(v, p.site.cells[0]) < 7 and Hex.stand(Data.shape(id), v, turned).any(func(u): return r.has(u)): return true
	return false
## After something was built or taken down (Deeds.stand).
static func look(g: Node3D) -> void:
	var now := all(g).filter(func(p): return touched(g, p.site)).map(func(p): return p.site.kind); if now == held: return
	var won := now.filter(func(k): return not k in held); var lost := held.filter(func(k): return not k in now); held = now
	var was := Commanders.lent; Commanders.lent = held.map(opens).filter(func(id): return id != ""); g.uphold()
	if g.quiet: return
	fly(g); if Commanders.lent != was: deal.call_deferred(g)
	if not mute: tell(g, won, lost)
static func deal(g: Node3D) -> void:
	if g.tool in Data.TOWERS and not g.tool in Commanders.towers(): g.hold("")
	if g.hud and g.state == g.BUILD: g.hud.deal(); g.hud.changed()
## Whoever undoes a claim of today for its full price does not keep what only that claim let him build today: the name of that tower, "" if there is none (Game.remove).
static func bound(g: Node3D, t: Tower) -> String:
	if t.day != g.day: return ""
	for p in all(g):
		var id: String = opens(p.site.kind) if p.site.kind in held else ""; if id == "": continue
		var r := rim(p.site); if not t.foot.any(func(v): return r.has(v)) or r.keys().any(func(v): var x: Tower = g.tower_at(v); return x != null and x != t): continue
		for x: Tower in g.towers.values(): if x.id == id and x != t and x.day == g.day: return x.d.name
	return ""
## The tower a site opens for whoever leads: the first of its list that is not his anyway.
static func opens(k: String) -> String:
	var l: Array = KINDS[k].get("opens", []).filter(func(id): return Data.TOWERS.has(id) and not id in Commanders.ALL[Commanders.now].towers); l.sort_custom(func(a, b): return Alliance.lender(a) == "" and Alliance.lender(b) != "")          # rather one that no ally lends him either
	return l[0] if l else ""

# ------------------------------------------------------------------ what they give
## For all towers, as rows beside the decrees and skills (Game.uphold).
static func laws() -> Array:
	var o := []; for k: String in held: if KINDS[k].has("does"): o.append(KINDS[k].does.merged({"name": KINDS[k].name, "text": "All towers: " + KINDS[k].says, "all": true}))
	return o
## At dawn, with its sign over the site itself (Game.gains).
static func gains(g: Node3D) -> Array:
	var o := []
	for p in all(g): if p.site.kind in held: var y := 1.4; for x: String in KINDS[p.site.kind].get("gives", {}): o.append([x, KINDS[p.site.kind].gives[x], g.board.spot(p.site.cells[0]) + Vector3(0, y, 0)]); y += 0.085 * g.want_zoom          # the numbers have one size however far away the eye is: they must not lie on each other
	return o
## Where a ruin sees the stealthed (Traits.look).
static func eyes(g: Node3D) -> Dictionary:
	var o := {}
	for p in all(g): var r: int = KINDS[p.site.kind].get("sees", 0); if r and p.site.kind in held: for v: Vector2i in p.site.cells: for q: Array in Hex.near(v.x & 1, r): o[v + q[1]] = true
	return o

# ------------------------------------------------------------------ in words
static func says(k: String) -> String: var s: String = KINDS[k].says; return s % Data.TOWERS[opens(k)].name if "%s" in s and opens(k) else s.replace(" %s", " a tower")
static func cry(k: String) -> String: return says(k)[0].to_upper() + says(k).substr(1)
## For the hand that rests on it: after its name.
static func about(g: Node3D, v: Vector2i) -> String: var s := at(g, v); return "" if s.is_empty() else line(s.kind)
static func line(k: String) -> String: return "Held: " + says(k) if k in held else "Tower beside: " + says(k).trim_suffix(" daily")          # six words at most
static func title(g: Node3D, v: Vector2i) -> String: var s := at(g, v); return KINDS[s.kind].name if s else "Old stones"
## What a tower that is still in the hand would claim here.
static func hint(g: Node3D, id: String, v: Vector2i, turned: int) -> String:
	if not Data.TOWERS.has(id) or Alliance.is_seat(id): return ""
	var on := Hex.stand(Data.shape(id), v, turned)
	for p in all(g): if not p.site.kind in held and on.any(func(u): return rim(p.site).has(u)): return "\nClaims it: %s" % says(p.site.kind)
	return ""
static func tell(g: Node3D, won: Array, lost: Array) -> void:
	Diary.say("site", {"won": won, "lost": lost})
	for p in all(g):
		var k: String = p.site.kind; var c := Hex.middle(p.site.cells); var at_ := Vector3(c.x, g.board.y_of(p.site.cells[0]), c.y)
		if k in won:
			g.fx.ring(at_ + Vector3(0, 0.1, 0), Color(KINDS[k].color, 0.9), 1.3 + 0.5 * p.site.cells.size(), 0.9); g.fx.burst(at_ + Vector3(0, 0.8, 0), g.fx.quad, g.fx.additive(KINDS[k].color), 18, 2.4, 1.0, 0.2, 1.0, 1.0, 60, 0.5); g.sfx.play("chest", -9)
			var id := opens(k); if id == "": word(g, at_, k, cry(k), TINT); continue
			hush(); if g.hud: g.hud.announce(KINDS[k].name, cry(k), TINT); if g.rank < Data.TOWERS[id].tier: g.hud.below("First raise the castle: %s" % Data.TIERS[Data.TOWERS[id].tier], TINT)          # a new tower is great news, all else a word over the site
		if k in lost: word(g, at_, k, "%s lost" % KINDS[k].name, Color("ffb9a0"))
## A few words that rise from a site, above whoever has just claimed it, and stay long enough to be read. Never two at once: they would lie on each other.
static var told_last: Array = []
static func hush() -> void:
	for q in told_last: if is_instance_valid(q): q.queue_free()
	told_last = []
static func word(g: Node3D, at_: Vector3, k: String, t: String, c: Color) -> void:
	if g.fx.quiet: return
	hush()
	var l: Label3D = g.fx.number(at_ + Vector3(0, KINDS[k].tall + 0.5 + 0.045 * g.want_zoom, 0), t, c, 24, 9); told_last = [l]; var w := l.create_tween().set_parallel(); w.tween_property(l, "global_position:y", l.global_position.y + 0.8, 2.6).set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_CUBIC)
	for m: String in ["modulate:a", "outline_modulate:a"]: w.tween_property(l, m, 0.0, 0.5).set_delay(2.1)
	w.chain().tween_callback(l.queue_free)

const TINT := Color("ffe2a0")
## On a land card, at the right end of its second line, as wide as there is room.
static func sign(hud: Hud, c: Control, k: String, from: float, to: float, y: float) -> Control:
	var size := 18; while size > 14 and hud.wide_of(KINDS[k].name, size, hud.light_) > to - from - 28.0: size -= 1
	var r := hud.row(c, 5); hud.coin(r, "site", 22); hud.text(r, KINDS[k].name, size, TINT, hud.light_); r.size = Vector2.ZERO; r.position = Vector2(to - r.get_combined_minimum_size().x, y); return r
static func top(p: Grow.Piece) -> Vector3: var c := Hex.middle(p.site.cells); return Vector3(c.x, p.land.h[p.site.cells[0]] * Hex.LEVEL + 1.0, c.y)

# ------------------------------------------------------------------ what one sees
## The landmarks of a piece are laid (Wonders.take): in the valley, and on the small blocks of the choice.
static func stage(o: Node3D, home: Node3D, p: Grow.Piece) -> void:
	if p.site.is_empty(): return
	var d: Dictionary = KINDS[p.site.kind]; var c := Hex.middle(p.site.cells); var y: float = o.at(p.site.cells[0]).y; var n := Node3D.new(); n.name = "Site"; n.position = Vector3(c.x, y, c.y); home.add_child(n)
	var his := "site_flag_" + Commanders.now; if not ResourceLoader.exists("res://assets/wonders/%s.glb" % his): his = "site_flag"
	for m: String in ["site_" + p.site.kind, his]:
		var q := Models.make("wonders", m) if ResourceLoader.exists("res://assets/wonders/%s.glb" % m) else Node3D.new(); n.add_child(q); q.name = "Body" if m != his else "Flag"
	var f: Node3D = n.get_node("Flag"); f.position = Vector3(d.flag[0], 0, -d.flag[1]); f.visible = p.site.kind in held and o.light != null; var a := Models.anim(f); if a and a.has_animation("idle"): a.play("idle")
	a = Models.anim(n.get_node("Body")); if a and a.has_animation("idle"): a.play("idle")
	if o.light and o.light.has_method("lamp"): var l: Node = o.light.lamp(Vector3(c.x, y + 1.0, c.y + 0.7), d.color, 1.1, 3.6); l.set_meta("eve", 0.8)
## A flag stands beside whatever is held.
static func fly(g: Node3D) -> void:
	if not g.growth or not g.growth.wonders: return
	for p in all(g):
		var f: Node3D = g.growth.wonders.get_node_or_null("Piece%d/Site/Flag" % p.index); var on: bool = p.site.kind in held; if not f or f.visible == on: continue
		f.visible = on; if on and not mute: f.scale = Vector3(1, 0.05, 1); f.create_tween().tween_property(f, "scale", Vector3.ONE, 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
