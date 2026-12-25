extends Deed
## Kraken Cradle: three arms take hold of the three strongest who can be held just now. As long as an arm holds somebody it squeezes him once a second, and every tower hits him harder. The rules of holding are those of all towers (Deed.hold): each time shorter, then he walks.
var held := []                ## [enemy, seconds left, seconds to the next squeeze]: whom it squeezes, and will drop (Belly Flop)
func dusk() -> void: held.clear()
func holds(f: Foe) -> bool: return f.frozen <= 0.0 and f.woes.get("free", 0.0) <= 0.0 and f.woes.get("times", 0) < 5
func prey() -> Array:
	var l := all_in_reach(true).filter(holds); l.sort_custom(func(a, b): return a.hp > b.hp or a.hp == b.hp and a.progress() < b.progress()); return l.slice(0, t.many())
func aims() -> Foe: var l := prey(); return l[0] if l else null
func fires(_f: Foe) -> void:
	var l := prey(); if seen() and l: g.sfx.play("whirl", -10, 0.5)
	for f: Foe in l:
		var secs := num("heavy") if Tide.big(f) else num("holds"); strike(f); if f.dead: continue
		if Deed.hold(f, secs): Deed.mark(f, num("more"), f.frozen); held.append([f, f.frozen, 1.0])
		if seen(): Tide.Grip.put(g, f, minf(f.frozen, 4.0)); g.fx.dust(f.at, 6, 0.24); g.fx.sparks(f.chest(), Color("a9f0f0"), 7, 2.6, 0.2)
func step(dt: float) -> void:
	for x: Array in held.duplicate():
		x[1] -= dt; x[2] -= dt
		if x[1] > 0.0 and is_instance_valid(x[0]) and not x[0].dead:
			if x[2] <= 0.0: x[2] += 1.0; strike(x[0]); if seen(): g.fx.sparks(x[0].chest(), Color("a9f0f0"), 3, 1.8, 0.14)
			continue
		held.erase(x); if num("slam") <= 0.0 or not is_instance_valid(x[0]) or x[0].dead: continue
		var at: Vector3 = x[0].at; for q: Foe in g.foes.duplicate(): if not q.dead and not q.air and Tide.flat(q.at, at) <= 1.3: strike(q, t.dmg() * num("slam") * (1.0 if q == x[0] else 0.5))
		if seen(): g.fx.dust(at, 12, 0.36); g.fx.shake = maxf(g.fx.shake, 0.04); g.sfx.play("maul", -8, 0.7)
