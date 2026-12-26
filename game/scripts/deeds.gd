class_name Deeds
extends RefCounted
## What the commander's skills do beyond a tower's own numbers (Commanders.ALL, does): neighbours, banner, hoard and oath; the King's Peace, the Sanctuary, the Angel of Dawn and the Old Wyrm. One for each game (Game.deeds). The rules are here, what one sees is in heavens.gd.
var spared := 0               ## leaks that did no harm tonight (sanctuary)
var angel_in := 0.0           ## seconds until the angel strikes again
var angel: Node3D             ## Heavens.Angel, null for the bots
var burn_in := 0.0            ## the ground behind the wyrm burns in short beats
var flown := false            ## the wyrm comes once a night
var flight := {}              ## while he is here: {cells: the hexagons he burns, t: seconds since he was called, hit: whom his breath has struck}
var embers := {}              ## hexagon -> seconds it still burns
var peak := 0.0               ## the thickest crowd of tonight so far,
var all := 0.0                ## and the whole night, both in health
var look_in := 0.0
var toll := Toll.new()        ## the Toll Keeper's
var tide := Tide.new()        ## the Tide Admiral's
var grove := Grove.new()      ## the Green Druid's
const NEAR_CASTLE := 5        ## hexagons: the King's Peace
const ANGEL := {"every": 2.5, "reach": 6, "dmg": 2.25}          ## dmg here and below: so many times Game.might, so they grow with the nights
const BEAT := 0.5
const WYRM := {"road": 12, "comes": 1.7, "pace": 4.5, "dmg": 3.0, "ground": 0.2, "burns": 4.0, "thick": 0.2}          ## hexagons of road, seconds until he is there, hexagons a second, his breath, what burning ground does in a second and how long, and the share of the night that is a crowd

# ------------------------------------------------------------------ towers
## Neighbours and the banner: the same all night, so they are counted when something is built, taken down or learnt (Tower.aid).
static func stand(g: Node3D) -> void:
	Sites.look(g)
	var beside := Skills.number(g, "beside", 1.0); var many := 1.0 + minf(Skills.number(g, "many", 0.0) * floori(g.towers.values().filter(func(t): return not t.d.has("seat")).size() / 4.0), Long.now.get("banner", INF))
	var shore := Skills.number(g, "shore", 1.0)
	for t: Tower in g.towers.values():
		if Tower.sums: t.aid = many + (beside - 1.0 if beside != 1.0 and in_rank(g, t) else 0.0) + (shore - 1.0 if shore != 1.0 and Tide.ashore(g, t) else 0.0) + Grove.aid(g, t) - 1.0; continue
		t.aid = many * (beside if beside != 1.0 and in_rank(g, t) else 1.0) * (shore if shore != 1.0 and Tide.ashore(g, t) else 1.0) * Grove.aid(g, t)
static func in_rank(g: Node3D, t: Tower) -> bool:
	for v: Vector2i in t.foot: for d in 6: var o: Tower = g.tower_at(Hex.next(v, d)); if o and o != t and not o.d.has("seat"): return true
	return false
## Oath and hoard change in the middle of a night: asked at each blow (Blows.worth).
static func fervor(g: Node3D) -> float:
	if g.skills.is_empty(): return 1.0
	var k := Toll.fervor(g) if Toll.here(g) else 1.0; if g.hp < Data.CASTLE_HP / 2.0: k *= Skills.number(g, "oath", 1.0)
	return k * (1.0 + minf(0.3, Skills.number(g, "hoard", 0.0) * floori(g.res.gold / 100.0)))
## Burning (Blows): so much harder it burns,
static func hot(g: Node3D) -> float: return Skills.number(g, "burn_dmg", 1.0)
## and whom the fire of somebody who has just fallen leaps to: everybody so near him.
static func leaps(g: Node3D, f: Foe) -> Array:
	var far := Skills.number(g, "spread", 0.0); if far <= 0.0: return []
	return g.foes.filter(func(q: Foe) -> bool: return q != f and not q.dead and Vector2(q.at.x - f.at.x, q.at.z - f.at.z).length() <= far)
## Whoever falls burning hands his fire on. (get: the fire itself, Foe.woes, comes with the towers' picks.)
static func leap(g: Node3D, f: Foe) -> void:
	var w: Variant = f.get("woes"); if not w is Dictionary or not w.has("burn"): return
	for q: Foe in leaps(g, f): (q.get("woes").get_or_add("burn", {}) as Dictionary).merge(w.burn.duplicate(true))
## The hexagons round the castle where nobody hurries (Foe.hush).
static func peace(g: Node3D) -> Dictionary:
	var k := Skills.number(g, "peace", 1.0); var o := {}; if k == 1.0: return o
	var home: Vector2i = g.w.land.castle; for q: Array in Hex.near(home.x & 1, NEAR_CASTLE): o[home + q[1]] = k
	return o

# ------------------------------------------------------------------ the night
func clear(g: Node3D) -> void:
	spared = 0; angel_in = 1.0; burn_in = 0.0; flown = false; flight = {}; embers.clear(); peak = 0.0; look_in = 0.0; all = 0.0; toll.clear(g); tide.clear(g); grove.clear(g)
	for q: Array in g.queue: all += Data.FOES[q[1]].hp * g.tough() * (q[3] if q.size() > 3 else 1.0)
	if not g.quiet: Heavens.stage(g, self); Toll.stage(g, self); Tide.stage(g, self); Grove.stage(g, self); Heavens.leave(g)
func step(g: Node3D, dt: float) -> void:
	if Tide.here(g): tide.step(g, dt)
	if g.skills.is_empty(): return
	if Toll.here(g): toll.step(g, dt)
	if Grove.here(g): grove.step(g, dt)
	if Skills.number(g, "angel", 0.0) > 0.0: watch_over(g, dt)
	if Skills.number(g, "wyrm", 0.0) > 0.0: hunt(g, dt)
	burn_in -= dt; if burn_in > 0.0: return
	burn_in += BEAT; smoulder(g)          # what a step ran over counts for the next
## The first of a night find a shield of light before the gate. True: this one did no harm.
func shields(g: Node3D, f: Foe) -> bool:
	if spared >= int(Skills.number(g, "sanctuary", 0.0)): return false
	spared += 1; if not g.quiet: Heavens.shield(g, f)
	return true

# ------------------------------------------------------------------ the Angel of Dawn
func angel_dmg(g: Node3D) -> float: return ANGEL.dmg * g.might()
## Whom she strikes: whoever flies and is closest to the castle, and the strongest of all.
func angel_picks(g: Node3D) -> Array:
	var home: Vector2i = g.w.land.castle; var high: Foe = null; var strong: Foe = null
	for f: Foe in g.foes:
		if f.dead or f.hidden or Hex.dist(f.cell, home) > ANGEL.reach: continue
		if f.air and (high == null or f.progress() < high.progress()): high = f
		if strong == null or f.hp > strong.hp: strong = f
	return [high, strong].filter(func(f): return f != null) if high != strong else [high] if high else []
func watch_over(g: Node3D, dt: float) -> void:
	angel_in -= dt; if angel_in > 0.0: return
	var l := angel_picks(g); if l.is_empty(): return
	angel_in = maxf(angel_in, -dt) + ANGEL.every; if is_instance_valid(angel): angel.smite(l)
	for f: Foe in l: g.strike(f, angel_dmg(g), null, true)

# ------------------------------------------------------------------ the Old Wyrm
## The thickest stretch of any road: [its health, the road, its first hexagon].
func thickest(g: Node3D) -> Array:
	var on := {}; var ways := {}; var best := [0.0, [], 0]
	for f: Foe in g.foes: if not f.dead: on[f.cell] = on.get(f.cell, 0.0) + f.hp; var p: Array = g.way(f.from) if f.air or f.wet else f.path; ways[p.hash()] = p          # whoever flies counts where he is, but the wyrm burns a road, not their line through the air
	for p: Array in ways.values():
		var sum := 0.0
		for i in p.size():
			sum += on.get(p[i], 0.0); if i >= WYRM.road: sum -= on.get(p[i - WYRM.road], 0.0)
			if sum > best[0] + 0.01: best = [sum, p, maxi(0, i - WYRM.road + 1)]
	return best
## He waits for the crowd: as soon as the thickest one begins to melt or comes near the gate, he is called. When nobody else is to come he takes what is there.
func hunt(g: Node3D, dt: float) -> void:
	if flight: breathe(g, dt); return
	look_in -= dt; if flown or look_in > 0.0: return
	look_in = BEAT; var b := thickest(g); peak = maxf(peak, b[0]); if b[0] <= 0.0: return
	var first := INF; for f: Foe in g.foes: if not f.dead: first = minf(first, f.progress())
	var melts: bool = b[0] < peak * 0.93 or first < 7.0
	if b[0] >= all * WYRM.thick and melts or g.queue.is_empty() and melts: call_wyrm(g, b)
func call_wyrm(g: Node3D, b: Array) -> void:
	# he flies towards them, out from the castle: they walk on while he comes, so his fire begins two hexagons behind the first of them
	var p: Array = b[1]; var i: int = clampi(b[2] + 2, 0, maxi(0, p.size() - WYRM.road)); var cells := p.slice(i, i + WYRM.road); cells.reverse(); flown = true
	flight = {"cells": cells, "t": 0.0, "hit": {}}; if not g.quiet: Heavens.wyrm(g, cells)
func breathe(g: Node3D, dt: float) -> void:
	var was: int = floori((flight.t - WYRM.comes) * WYRM.pace); flight.t += dt; var now: int = floori((flight.t - WYRM.comes) * WYRM.pace); var cells: Array = flight.cells
	for i in range(maxi(0, was + 1), mini(now + 1, cells.size())):
		embers[cells[i]] = WYRM.burns
		for f: Foe in g.foes.duplicate():
			if f.dead or flight.hit.has(f) or Hex.dist(f.cell, cells[i]) > 1: continue
			flight.hit[f] = true; g.strike(f, WYRM.dmg * g.might(), null, true)
	if now >= cells.size(): flight = {}
func smoulder(g: Node3D) -> void:
	if embers.is_empty(): return
	for v: Vector2i in embers.keys(): embers[v] -= BEAT; if embers[v] <= 0.0: embers.erase(v)
	for f: Foe in g.foes.duplicate(): if embers.has(f.cell) and not f.dead and not f.air and not f.wet: g.strike(f, WYRM.ground * g.might() * BEAT, null, true)
