extends Deed
## Burr Thistle: every burr that hits stays on him and slows a little more; five at most, whoever threw them. It fills one after the other and gives a fresh burr only before they fall off. Five burrs leave 60% of his pace, so it never holds anybody.
static func on(f: Foe) -> int: return f.woes.get("burrs", 0) if f.woes.has("burr") else 0
func full() -> int: return int(num("most"))
func aims() -> Foe:
	var best: Foe = null; var any: Foe = null
	for f: Foe in all_in_reach(true):
		if any == null or f.progress() < any.progress(): any = f
		if (on(f) < full() or f.woes.burr < 1.0) and (best == null or f.progress() < best.progress()): best = f
	return best if best else any
func fires(f: Foe) -> void:
	if f == null or on(f) >= full() and f.woes.burr >= 1.0: f = aims()
	if f: g.loose("burr", t.eye(), f, t.dmg(), t); g.sfx.play("poke", -20, 1.4)
func struck(f: Foe, _n: float) -> void: if not f.dead: stick(f, 1)
func stick(f: Foe, n: int) -> void: f.woes.burrs = mini(full(), on(f) + n); f.woes.burr = num("sticks"); Deed.slow(f, 1.0 - num("each") * f.woes.burrs, num("sticks"))
func fell(f: Foe, _by: Tower) -> void:
	if num("burst") <= 0.0 or on(f) < 3: return
	for q: Foe in g.foes: if q != f and not q.dead and Hex.dist(q.cell, f.cell) <= 1 and Traits.meets(t, q): stick(q, int(num("burst")))
	if seen(): g.fx.chips(f.chest(), Color("9a6fc0"), 9)
