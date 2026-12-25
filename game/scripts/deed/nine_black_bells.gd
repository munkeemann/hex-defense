extends Deed
## Nine Black Bells: all nine ring at once, and every flyer in reach falls stunned to the ground, for castle health. They wait until a ringing is worth its price: a flock, somebody large, or one who would get away.
const FLOCK := 3
const HUM := 1.0              ## Deep Gong: so often it is felt
var beat := 0.0
var beats := 0
var rung := 0                 ## tonight
var falls := []               ## on their way down: [flyer, seconds until he strikes the ground]
func dusk() -> void:
	if seen(): g.fx.kit.call_deferred(t, "sheet")          # made now, not at the first ringing
	beat = 0.0; beats = 0; rung = 0; falls.clear()
func price() -> int: return maxi(1, floori(num("fare") + 0.01))
## Only who is up there and can be held again: nobody pays to ring for the same ones twice.
func up() -> Array: return g.foes.filter(func(f: Foe) -> bool: return f.air and not f.dead and not f.at_gate and t.cells.has(f.cell) and not f.pulled)
func leaves(f: Foe) -> bool: var k: int = f.i + 2; return k >= f.path.size() - 1 or not t.cells.has(f.path[k])
func ready() -> bool:
	t.target = null; if not spares(price()): return false
	var l := up(); if l.size() >= FLOCK or l.any(func(f: Foe): return "big" in f.traits or f.tag == "boss" or leaves(f)): t.target = Deed.strongest(l)
	return t.target != null
func fires(_f: Foe) -> void:
	var l := up(); if l.is_empty() or not pay_health(price()): return
	rung += 1; for f: Foe in l:
		Deed.pull_down(f, num("stays")); Deed.hold(f, num("stun")); falls.append([f, 0.4]); if num("rims") > 0.0: Deed.mark(f, 1.0 + num("rims"), num("stun"))
	if not seen(): return
	var at := t.eye(); var far := 1.75 * (t.base_range() + 0.6); g.fx.flash(at, Color(0.80, 0.72, 1.0), 2.8, 0.35); g.fx.shake = maxf(g.fx.shake, 0.06)
	g.fx.wave(t, t.position, Color(0.78, 0.68, 1.0, 0.36), 15.0, far, 2.0, 0.12, 0.5); g.fx.ring(at, Color(0.80, 0.72, 1.0, 0.45), 2.6, 0.5)
	g.sfx.play("anvil", -7, 0.42); g.sfx.play("clank", -12, 0.5); g.sfx.play("rune", -14, 0.5)
func step(dt: float) -> void:
	for x: Array in falls.duplicate(): x[1] -= dt; if x[1] <= 0.0: falls.erase(x); if is_instance_valid(x[0]) and not x[0].dead: lands(x[0])
	if num("gong") <= 0.0: return
	beat -= dt; if beat > 0.0: return
	beat = HUM; beats += 1; var any := false
	for f: Foe in g.foes: if not f.dead and not f.air and t.cells.has(f.cell): any = true; Deed.slow(f, 1.0 - num("gong"), HUM + 0.2)
	if any and seen() and beats % 4 == 0: g.fx.wave(t, t.position, Color(0.95, 0.66, 0.30, 0.22), 7.0, 1.75 * (t.base_range() + 0.6), 1.6, 0.0, 0.5); g.sfx.play("anvil", -24, 0.3)
func lands(f: Foe) -> void:
	if seen(): g.fx.dust(f.position, 7, 0.26); g.fx.ring(f.position, Color(0.78, 0.70, 1.0, 0.7), 0.7 * f.size + 0.3, 0.35)
	if num("fall") > 0.0: strike(f, num("fall") * Data.LEVELS[t.lvl].dmg)
func says() -> Array: return [["Ringings tonight", "%d" % rung]] if g.state == g.NIGHT else []
