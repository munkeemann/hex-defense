extends Deed
## Ragged Scarecrow: no flyer can stand the sight of it. A few at a time dive down to tear at it and stay low, where every tower can strike them. When one lets go, the next one comes, or the same again.
var held := []                ## whom it holds low: [enemy, seconds]
func dusk() -> void: held.clear()
func gone() -> void: held.clear()
func step(dt: float) -> void:
	if held.is_empty(): return
	for x: Array in held.duplicate():
		x[1] -= dt; if x[1] <= 0.0 or not is_instance_valid(x[0]) or x[0].dead: held.erase(x); continue
		if num("slows") > 0.0: Deed.slow(x[0], 1.0 - num("slows"), 0.3)
## Who is up in the air within its reach: the strongest first.
func high_up() -> Array: var l: Array = g.foes.filter(func(f: Foe) -> bool: return f.air and not f.dead and t.cells.has(f.cell) and not f.woes.has("low")); l.sort_custom(func(a, b): return a.hp > b.hp or a.hp == b.hp and a.progress() < b.progress()); return l
func ready() -> bool:
	t.target = null; if held.size() >= t.many(): return false
	for f: Foe in g.foes: if f.air and not f.dead and t.cells.has(f.cell) and not f.woes.has("low"): t.target = high_up()[0]; return true          # asked in every frame of the night: most of the time nobody flies
	return false
func fires(_f: Foe) -> void:
	for f: Foe in high_up().slice(0, t.many() - held.size()):
		var secs := num("stays"); Deed.pull_down(f, secs); held.append([f, secs])
		if num("mark") > 0.0: Deed.mark(f, 1.0 + num("mark"), secs)
		if seen(): g.fx.streak([f.chest(), f.chest().lerp(t.eye(), 0.5) - Vector3(0, 0.4, 0), t.eye()], Color(0.72, 0.5, 1.0, 0.7), 0.06, 0.18, 0.3); g.fx.ring(Vector3(f.position.x, t.position.y, f.position.z), Color(0.72, 0.5, 1.0, 0.8), 0.9 * f.size + 0.2, 0.45)
		if num("nails") > 0.0: strike(f, num("nails") * Data.LEVELS[t.lvl].dmg)
	if seen(): g.fx.chips(t.eye(), Color("2a2333"), 7); g.sfx.play("whirl", -11, 1.5)
func says() -> Array: return [["Flyers held now", "%d" % held.size()]] if g.state == g.NIGHT else []
