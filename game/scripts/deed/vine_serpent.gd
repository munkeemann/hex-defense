extends Deed
## Vine Serpent: its head goes under the grass and comes up round the biggest on foot who can be held just now. It squeezes twice a second, and his armor breaks for everybody. The rules of holding are those of all towers (Deed.hold): each time shorter, then he walks.
var held := []                ## [enemy, seconds left, seconds to the next squeeze, the share of the damage]
func dusk() -> void: held.clear()
func holds(f: Foe) -> bool: return not f.air and f.frozen <= 0.0 and f.woes.get("free", 0.0) <= 0.0 and f.woes.get("times", 0) < 5
func prey() -> Array:
	var l := all_in_reach(true).filter(holds); l.sort_custom(func(a, b): return a.hp > b.hp or a.hp == b.hp and a.progress() < b.progress()); return l.slice(0, t.many())
func aims() -> Foe: var l := prey(); return l[0] if l else null
func fires(_f: Foe) -> void:
	var l := prey(); if seen() and l: g.sfx.play("whirl", -9, 0.55)
	for i in l.size():
		var f: Foe = l[i]; if not Deed.hold(f, num("holds")): continue
		Deed.crack(f, f.frozen + num("cracks")); held.append([f, f.frozen, 0.5, 1.0 if i == 0 else 0.5])
		if seen(): Grove.Coil.put(g, f, f.frozen); g.fx.dust(f.at, 9, 0.28, Color("7d5f42")); g.fx.chips(f.at, Color("6f9a45"), 7)
func step(dt: float) -> void:
	for x: Array in held.duplicate():
		x[1] -= dt; x[2] -= dt; if not is_instance_valid(x[0]) or x[0].dead: held.erase(x); t.cool = minf(t.cool, 3.0); continue          # he fell in its coils: it is free sooner
		if x[2] <= 0.0: x[2] += 0.5; strike(x[0], t.dmg() * x[3]); if seen(): g.fx.chips(x[0].chest(), Color("7fae4a"), 3); g.sfx.play("poke", -18, 0.7)
		if x[1] <= 0.0: held.erase(x)
