extends Deed
## War Drum: with every beat each tower in reach strikes once more, all in the same moment. Quick or slow, everybody gives as much as in so many seconds of his own fire: a crowd of small towers makes one great blow. Their own order of blows is not touched. A tower whose weapon is a deed (a barrel, a falling wall) has its next blow brought nearer by as many seconds instead: what it does cannot be made smaller.
var band: Array[Tower] = []   ## who hears it,
var span := -1                ## from so far away
var look := 0.0
var beats := 0
var again := -1.0             ## Third Beater: seconds until the second blow
var heard := {}               ## tower -> when it struck with this drum: two drums do not beat for the same one at once
var joined := 0               ## how many struck last time
func dusk() -> void: span = -1; look = 0.0; beats = 0; again = -1.0; heard.clear(); joined = 0
func those() -> Array[Tower]:
	if span != t.base_range(): span = t.base_range(); band.assign(friends().filter(joins))
	return band
static func joins(x: Tower) -> bool: return x.d.kind != "summon" and x.d.dmg > 0.0 and x.d.cd > 0.0
func ready() -> bool:
	t.target = null; if look > 0.0: return false
	look = 0.2; return those().any(func(x: Tower): return x.nearest(g) != null)
func step(dt: float) -> void: look -= dt; if again > 0.0: again -= dt; if again <= 0.0: beat()
func fires(_f: Foe) -> void:
	beats += 1; beat(); if num("third") > 0.0 and beats % 3 == 0: again = 0.45
	var gong := num("gong") > 0.0 and beats % 4 == 0
	for f: Foe in all_in_reach():
		if num("slows") > 0.0: Deed.slow(f, 0.7, num("slows"))
		if gong: Deed.hold(f, 2.0)
	if gong and seen(): g.fx.ring(t.position, Color(1.0, 0.8, 0.35, 0.9), 1.75 * (t.base_range() + 0.6), 0.7); g.sfx.play("anvil", -9, 0.6)
func beat() -> void:
	joined = 0; var others := Deed.all(g).filter(func(x: Tower): return x != t and x.id == t.id)
	for x: Tower in those():
		if others.any(func(o: Tower): return g.night_t - o.deed.heard.get(x, -99.0) < t.wait() * 0.5): continue
		var f := x.nearest(g) if x.d.kind == "deed" else x.choose(g); if f == null: continue
		if x.d.kind == "deed": heard[x] = g.night_t; x.cool -= num("secs"); joined += int(x.cool <= 0.0); continue
		var had := x.target; var strong := x.aid; var echo := Blows.echo; heard[x] = g.night_t; joined += 1
		x.target = f; if Tower.sums: x.beat = num("secs") / maxf(x.wait(), 0.05)
		else: x.aid = strong * num("secs") / maxf(x.wait(), 0.05)
		Blows.echo = x; g.tower_fires(x); x.aid = strong; x.beat = 1.0; Blows.echo = echo          # echo: a blow of the drum's, not one of those the tower counts itself
		if x.wind >= 0.0 and is_instance_valid(had): x.target = had
		elif x.wind < 0.0: x.play("fire")
		g.fx.flash(x.eye(), Color(1.0, 0.78, 0.4), 0.9, 0.2)
	if not seen(): return
	g.fx.ring(t.position, Color(1.0, 0.72, 0.35, 0.75), 1.75 * (t.base_range() + 0.6), 0.45); g.fx.dust(t.position, 6, 0.26); g.sfx.play("drum", -6, 0.75)
	if joined > 1: g.fx.label(t.position + Vector3(0, t.top + 0.4, 0), "%d at once" % joined, Color("ffd08a"), 32)
func says() -> Array: var n := friends().filter(joins).size(); return [["In reach", "1 tower" if n == 1 else "%d towers" % n]]
