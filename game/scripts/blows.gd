class_name Blows
## What the picks (Ups) and some rows (Data.TOWERS, burn) do beside the plain damage of a blow. Rules only; what one sees of it is in woes.gd.
## What an enemy bears stands in Foe.woes:  burn = {tower: [damage a second, ticks left, tower]}, mark = [so many times the damage, seconds], free = seconds until he can be staggered or frozen again, again = until he can be knocked back, push = steps he still flies back, sick = one of those that burn him is a sickness, first = {tower: true}, tar = it is not frost that slows him, shook = seconds until a quake can shake him again.
const TICK := 0.5             ## fire bites twice a second
const FREE := 2.0             ## whoever stood still walks so long before anybody can stop him again (Roar, Static, Heart of Winter; a quake can sooner)
const SHOOK := 0.4            ## a quake after so little, or after half of what the last one held him if that is more: no number of hammers holds anybody for ever
const KNOCK := 4.0            ## and so long before he is thrown back again
const TWIN := 0.16            ## the second blow of two follows so soon
const PICKED := ["burn", "sunder", "mark", "knock", "finish", "first", "blaze", "freeze", "slow", "stagger"]          ## a tower with none of them has nothing to do after its blow
const LASTS := {"free": 1, "again": 1, "shook": 1, "shown": 1, "low": 1, "shut": 1, "bound": 1, "wet": 1, "crab": 1, "burr": 1, "watched": 1, "blink": 1}          ## what is only counted down (Deed.reveal, pull_down, seal, hold; Tide.soak, change; the Burr Thistle, the Peacock)
## A SHARE OF HEALTH (bite, gnaw): the answer to whoever has very much of it. One rule for every tower:
## - It is a share of his FULL health, so so many blows fell anybody, on any night: 3% is 34 blows. (A share of what is left would grow smaller with every blow and never fell him.)
## - Armor, marks, levels and everything else that makes a blow harder do nothing to it. Only a shield stops it, with its blow.
## - Kings lose half as much. Nobody is immune.
## - All towers together: BITE_MOST at once, then no more than BITE_PACE a second. So a giant holds out some 17 seconds against any number of them, a king 34, and twenty such towers are no better than five.
## To a goblin 3% is one point of health: there it is the plain damage that counts.
const BITE_MOST := 0.15
const BITE_PACE := 0.05
const BITE_KING := 0.5
static var beat := 0.0
static var pools := {}        ## burning ground: hexagon -> {tower: [damage a second, ticks left, tower]}
static var waiting := []      ## second blows on their way: [tower, seconds]
static var rim := false       ## just now somebody is hit who stands at the edge of a splat: that does not move him
static var echo: Tower        ## the one who strikes a second time just now

## How much a blow is worth before armor.
static func worth(g: Node3D, t: Tower, f: Foe, n: float) -> float:
	if f.woes.has("mark"): n *= f.woes.mark[0] * Skills.number(g, "dun", 1.0)          # First Reminder
	if f.woes.has("wet"): n = Tide.wetter(g, t, n)
	if t == null: return n
	if t.law.has("vs"): for k: String in t.law.vs: if k in f.traits or k == f.kind or k == "big" and f.tag == "boss" or k == "slowed" and Grove.caught(f) or k == "watched" and f.woes.has("watched"): n *= t.law.vs[k]
	if t.law.has("first") and not f.woes.get("first", {}).has(t.get_instance_id()): n *= t.law.first
	if t.deed: n = t.deed.worth(f, n)
	n *= Deeds.fervor(g)          # Blood Oath, Dragon Hoard; "beside" and "many" are in the towers' laws
	return n
## The blow has fallen: n = what was left of it behind his armor, 0 if a shield stopped it. That one leaves no trace.
static func after(g: Node3D, t: Tower, f: Foe, n: float) -> void:
	if Deed.ears and Deed.ears.has(t) and not f.dead: for x: Deed in Deed.ears[t]: x.called(t, f)
	if t and t.deed and n > 0.0 and not t.deed.deep: t.deed.deep = true; t.deed.struck(f, n); t.deed.deep = false          # what it does there may strike again, but only once
	if f.dead: felled(g, t, f); return
	if t and n > 0.0: Grove.struck(g, f)
	if t == null or not t.busy or n <= 0.0: return
	var l := t.law; var raw: float = n / Traits.through(t, f, 1.0) / f.woes.get("mark", [1.0])[0]          # what the fire is reckoned from: armor and marks count at every bite, as they are then
	if t.bite() > 0.0: bite(g, t, f, t.bite()); if f.dead: return
	if t.gnaw()[0] > 0.0: gnaw(f, t, t.gnaw())
	if l.has("finish") and f.hp < f.full * l.finish * (l.get("kings", 0.0) if f.tag == "boss" else 1.0): t.dealt += f.hp; f.hurt(f.hp, g); g.fx.sparks(f.breast(), Color(1, 0.3, 0.2), 8, 3.4, 0.2); if f.dead: felled(g, t, f); return
	if l.has("first"): f.woes.get_or_add("first", {})[t.get_instance_id()] = true
	if l.has("sunder"): f.bare_for = maxf(f.bare_for, l.sunder)
	if l.has("mark") and l.mark[0] >= f.woes.get("mark", [1.0])[0]: f.woes.mark = [l.mark[0], l.mark[1]]
	if l.has("knock") and not rim: shove(f, l.knock)
	if t.d.kind == "quake": f.woes.free = t.stagger() + FREE
	elif t.stagger() > 0.0: hold(f, t.stagger(), true)
	if l.has("freeze") and (t.blows + 1) % int(l.freeze[0]) == 0: hold(f, l.freeze[1], false)
	if t.d.kind == "frost": f.woes.erase("tar")
	elif l.has("slow"):
		if f.slow <= 0.0: f.woes.tar = true
		f.take_cold(l.slow, maxf(t.slow_for(), 0.5))
	var b := t.burn(); if b[0] > 0.0: ignite(f, t, raw * b[0], b[1])
	if l.has("blaze") and t.d.kind != "pour": fire_on(t, f.cell, raw)          # (oil burns wherever it falls: ForgeShots)
## He loses this share of his full health (see BITE_MOST) to this tower; gives back how much health that was. A deed may call it by itself; whoever has "bite" in his row or picks does it with every blow.
static func bite(g: Node3D, t: Tower, f: Foe, share: float) -> float:
	if f.dead or f.shield > 0: return 0.0
	share = minf(share, BITE_MOST - f.woes.get("bitten", 0.0)); if share < 0.0001: return 0.0
	f.woes.bitten = f.woes.get("bitten", 0.0) + share; share *= BITE_KING if f.tag == "boss" else 1.0; var n: float = minf(f.full * share, maxf(f.hp, 0.0))
	if t: t.dealt += n; t.bitten += n; if f.wet: t.wet += n
	if t == null: g.unowned += n          # nobody's tower: the castle's row on the board of damage
	if not g.quiet: Woes.bites(g, f, share)
	var blink := f.flash_t; g.by = t; f.hurt(n, g); g.by = null; if not f.dead: f.flash_t = blink
	if f.dead: felled(g, t, f)
	return n
## It gnaws at him: this share of his full health each second, for so long. Of several on him the worst one bites, they do not add up.
static func gnaw(f: Foe, t: Tower, a: Array) -> void: f.woes.get_or_add("gnaw", {})[t.get_instance_id()] = [a[0], roundi(a[1] / TICK), t]
static func gnawed(g: Node3D, f: Foe, bites: int) -> void:
	var l: Dictionary = f.woes.gnaw; var worst: Array = []
	for k: int in l.keys(): var x: Array = l[k]; if is_instance_valid(x[2]) and x[1] > 0 and (worst.is_empty() or x[0] > worst[0]): worst = x
	if worst: bite(g, worst[2], f, worst[0] * TICK * mini(bites, worst[1]))
	for k: int in l.keys(): l[k][1] -= bites; if l[k][1] <= 0: l.erase(k)
	if l.is_empty(): f.woes.erase("gnaw")
## He burns: rate = damage a second before armor. The same tower renews its fire, that of another burns beside it.
static func ignite(f: Foe, t: Tower, rate_: float, secs: float) -> void:
	if t.law.has("sick"): f.woes.sick = true          # one of his fires is none (Woes looks closer then)
	f.woes.get_or_add("burn", {})[t.get_instance_id()] = [rate_, roundi(secs / TICK), t]
## The ground of this hexagon burns after a blow of n.
static func fire_on(t: Tower, v: Vector2i, n: float) -> void:
	if t and t.blaze()[0] > 0.0: var b := t.blaze(); pools.get_or_add(v, {})[t.get_instance_id()] = [n * b[0], roundi(b[1] / TICK), t]
## He stands still for a moment, shaken or frozen: only if he has walked long enough since the last time.
static func hold(f: Foe, secs: float, shaken: bool) -> bool:
	if f.frozen > 0.0 or f.woes.get("free", 0.0) > 0.0: return false
	f.frozen = secs; f.reels = shaken; f.woes.free = secs + FREE; return true
## A quake shakes him: it asks nobody whether he has stood still just now, only whether another quake has let him go yet.
static func shake(f: Foe, secs: float) -> void:
	if secs <= 0.0 or f.woes.has("shook"): return
	f.reels = f.reels or f.frozen <= 0.0; f.frozen = maxf(f.frozen, secs); f.woes.shook = secs + maxf(SHOOK, secs * 0.5)
static func shove(f: Foe, steps: float) -> void:
	if f.woes.get("again", 0.0) > 0.0: return
	f.woes.again = KNOCK; f.woes.push = steps; f.at_gate = false; f.now = ""; f.swing = -1.0; f.hit_t = 0.0
## Back along his own road: to its beginning, no further.
static func fly_back(g: Node3D, f: Foe, dt: float) -> void:
	var n: float = minf(f.woes.push, dt * 6.0); f.woes.push -= n; f.s -= n
	if f.s < 0.0:
		if f.i <= f.first(): f.s = 0.0; f.woes.push = 0.0
		else: f.s += 1.0; f.i -= 1; f.cell = f.path[f.i]; if f.wet: Swim.dives(g, f)
	if f.woes.push <= 0.0: f.woes.erase("push")
## Whoever falls, by whatever hand (t = null: the castle's bowmen, the angel or the wyrm).
static func felled(g: Node3D, t: Tower, f: Foe) -> void:
	# fire that leaps from the fallen (the skill Wildfire) belongs here
	if t == null: return
	var gold: int = t.law.get("gold", 0)
	if gold: g.res.gold += gold; g.stats.gold += gold; if not g.quiet: g.fx.coin(f.position + Vector3(0, f.d.size * 0.5 + 0.2, 0) + g.cam.global_basis.x * 1.1, gold, false, g.zoom > 28); g.fx.sparks(f.breast(), Color(1, 0.82, 0.35), 6, 2.6, 0.18)
	if t.law.has("mend") and g.state == g.NIGHT:          # a castle that has fallen stays down
		t.felled += 1; if t.felled % int(t.law.mend[0]): return
		g.hp = minf(Data.CASTLE_HP, g.hp + t.law.mend[1]); if g.quiet: return
		var c: Vector3 = g.castle.position; g.hud.changed(); g.fx.light(c + Vector3(0, 2.2, 1.0), Color(1, 0.92, 0.7), 2.5, 5.0, 0.9); g.fx.flash(t.position + Vector3(0, t.top * 0.8, 0), Color(1, 0.94, 0.72), 1.4, 0.5)
## One bite of the fire. A shield keeps it out, armor weakens it. n: with what the commander's Tinder adds.
static func sear(g: Node3D, t: Variant, f: Foe, n: float) -> void:
	if f.dead or f.shield > 0 or not is_instance_valid(t): return
	n = Traits.through(t, f, n) * f.woes.get("mark", [1.0])[0]; t.dealt += minf(n, maxf(f.hp, 0)); var blink := f.flash_t; g.by = t; f.hurt(n, g); g.by = null          # he does not blink white at every bite
	if f.dead: felled(g, t, f)
	else: f.flash_t = blink
static func step(g: Node3D, dt: float) -> void:
	for x: Array in waiting.duplicate():
		x[1] -= dt; if x[1] > 0.0: continue
		waiting.erase(x); if is_instance_valid(x[0]): echo = x[0]; g.tower_fires(x[0]); echo = null
	beat += dt; var bites := int((beat + 0.001) / TICK); beat -= bites * TICK
	var ended := []; var hot := Deeds.hot(g) if bites else 1.0          # (Tinder: asked once, not for everybody who burns)
	for f: Foe in (g.foes.duplicate() if bites else g.foes):
		var w := f.woes; if bites and pools and not f.wet and (not f.air or f.pulled) and pools.has(f.cell): for p: Array in pools[f.cell].values(): sear(g, p[2], f, p[0] * TICK * mini(bites, p[1]) * hot)
		if f.frozen > 0.0 and w.get("free", 0.0) < FREE: w.free = FREE          # whatever holds him, a star or a fall from the saddle too
		if w.is_empty(): continue
		var more := w.size()          # how many of them are not simply counted down
		for k: String in w: if LASTS.has(k): more -= 1; var left: float = w[k] - dt; w[k] = left; if left <= 0.0: ended.append(k)          # what he has, not what he could have: with 120 of them each question counts
		if ended: for k in ended: w.erase(k); if k == "low": f.pulled = false
		if ended: ended.clear()
		if more == 0: continue
		if w.has("mark"): w.mark[1] -= dt; if w.mark[1] <= 0.0: w.erase("mark")
		if w.has("bitten"): w.bitten -= BITE_PACE * dt; if w.bitten <= 0.0: w.erase("bitten")
		if w.has("push"): fly_back(g, f, dt)
		if w.has("tar") and f.slow <= 0.0: w.erase("tar")
		if not bites: continue
		if w.has("burn"):
			for k: int in w.burn.keys(): var b: Array = w.burn[k]; sear(g, b[2], f, b[0] * TICK * mini(bites, b[1]) * hot); b[1] -= bites; if b[1] <= 0: w.burn.erase(k)
			if w.burn.is_empty(): w.erase("burn"); w.erase("sick")
		if w.has("gnaw") and not f.dead: gnawed(g, f, bites)
	if bites: for v: Vector2i in pools.keys():
		for k: int in pools[v].keys(): pools[v][k][1] -= bites; if pools[v][k][1] <= 0: pools[v].erase(k)
		if pools[v].is_empty(): pools.erase(v)
	if not g.quiet: Woes.of(g)
## A tower has struck: every so many times it does so twice.
static func fired(t: Tower) -> void:
	if echo == t: return
	if t.deed: t.deed.fired()
	t.blows += 1; if t.law.has("twin") and t.blows % int(t.law.twin) == 0: waiting.append([t, TWIN])
static func clear(g: Node3D) -> void:
	beat = 0.0; pools.clear(); waiting.clear(); echo = null; for t: Tower in g.towers.values(): t.blows = 0; t.felled = 0; t.bitten = 0.0; t.late.clear()
	blessings(g); if not g.quiet: Woes.of(g)
## Which towers beside it are quicker for this one: those with a hexagon no further than n from one of its own.
static func helped(g: Node3D, s: Tower, n: int) -> Array: return g.towers.values().filter(func(t): return t != s and not t.d.has("seat") and t.foot.any(func(u): return s.foot.any(func(v): return Hex.dist(u, v) <= n)))
## Counted when something is built, chosen or gone. Of several only the strongest helps.
static func blessings(g: Node3D) -> void:
	for t: Tower in g.towers.values(): t.blessed = 1.0
	for s: Tower in g.towers.values(): if s.law.has("bless"): for t: Tower in helped(g, s, s.law.bless[0]): t.blessed = minf(t.blessed, s.law.bless[1])
