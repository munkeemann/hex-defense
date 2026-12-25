extends Deed
## Gulper Serpent: it swallows one of them, chews on nothing for a while and spits him out far back on his own road: near its beginning, trolls and their size only half the way. Each of them once (Second Stomach: twice); kings and those it has had already are only bitten.
const LANDS := 3              ## the step of his road where a small one comes down
const CRASH := 1.45           ## units round the place where he lands
func may(f: Foe) -> bool: return f.tag != "boss" and int(f.woes.get("gulps", 0)) < int(num("gulps"))
## The one nearest to the castle it can still swallow; else whoever is nearest.
func aims() -> Foe:
	var o: Foe = null; for f: Foe in all_in_reach(true): if may(f) and f.i > LANDS and (o == null or f.progress() < o.progress()): o = f
	return o if o else t.nearest(g)
func fires(f: Foe) -> void:
	if f == null: f = aims()
	if f == null: return
	if seen(): g.sfx.play("spit", -7, 0.6); g.fx.dust(f.position, 8, 0.3, Color("bfe6e6")); g.fx.shake = maxf(g.fx.shake, 0.03)
	var l := [f]; if t.many() > 1: var near := all_in_reach(true).filter(func(q): return q != f and may(q) and not Tide.big(q) and Hex.dist(q.cell, f.cell) <= 1); l.append_array([Deed.strongest(near)] if near else [])
	for q: Foe in l: swallow(q)
func swallow(f: Foe) -> void:
	strike(f); if f.dead or not may(f): return
	f.woes.erase("went"); if take_away(f, num("belly")): f.woes.gulps = int(f.woes.get("gulps", 0)) + 1
func back(f: Foe) -> void:
	var to: int = mini(f.i, LANDS) if not Tide.big(f) else f.i / 2; if int(f.woes.get("gulps", 1)) > 1: to = (f.i + to) / 2          # the second time only half as far
	to = maxi(to, f.first())          # who came by water and is ashore: to the bank, no further
	f.i = to; f.s = 0.5; f.cell = f.path[to]; f.at_gate = false; f.now = ""; f.swing = -1.0; f.hit_t = 0.0; f.woes.erase("push"); if f.wet: Swim.dives(g, f)
	f.place(g)
	if num("sour") > 0.0: Deed.crack(f, num("sour"))
	if num("crash") > 0.0: for q: Foe in g.foes.duplicate(): if q != f and not q.dead and not q.air and Tide.flat(q.at, f.at) <= CRASH: strike(q, t.dmg() * num("crash")); Blows.hold(q, 0.6, true)
	if seen(): g.sfx.play("lob", -10, 0.8); g.fx.streak([t.eye(), t.eye().lerp(f.chest(), 0.5) + Vector3(0, 3.0, 0), f.chest()], Color(0.7, 0.96, 0.92, 0.8), 0.14, 0.25, 0.35); g.fx.dust(f.position, 10, 0.34, Color("bfe6e6"))
