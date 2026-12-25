extends Deed
## Mast Nets: whoever flies over its ground, or close beside it, hangs in the net. He beats his wings and stays up there, so only towers that reach the air can use it. Every flyer once.
var had := {}                 ## whom it has caught tonight
var hung := {}                ## who hangs in it now: enemy -> [seconds left, how high he flew]
var rest := 0.0               ## so soon the net does not swing again
const SAG := 1.2              ## so far he sinks into the meshes
func dusk() -> void: had.clear(); hung.clear(); bite.clear(); rest = 0.0
## He is in it. One who will still come over the masts themselves is left to fly there: there the net is.
func crosses(f: Foe) -> bool:
	if f.cell in t.foot: return true
	if not t.cells.has(f.cell): return false
	for i in range(f.i + 1, mini(f.i + 4, f.path.size())): if f.path[i] in t.foot: return false
	return true
func step(dt: float) -> void:
	rest -= dt; for f: Variant in hung.keys(): hangs(f, dt)
	for f: Foe in g.foes:
		if not f.air or f.dead or f.at_gate or had.has(f.get_instance_id()) or not crosses(f): continue
		if not Deed.hold(f, num("hang")): continue
		had[f.get_instance_id()] = true; hung[f] = [f.frozen, f.high]; Deed.mark(f, 1.0 + num("easy"), f.frozen)
		if not seen(): continue
		g.fx.chips(f.chest(), Color("c9b48a"), 7); g.fx.ring(f.position, Color(0.93, 0.84, 0.62, 0.8), 0.9 * f.size + 0.3, 0.35); g.sfx.play("whirl", -15, 0.8)
		if rest <= 0.0: rest = 1.0; t.play("fire"); g.fx.label(f.position + Vector3(0, f.size + 0.5, 0), "Caught!", Color("ffe9a8"), 32)
func hangs(f: Variant, dt: float) -> void:
	if not is_instance_valid(f) or f.dead: hung.erase(f); bite.erase(f); return
	var x: Array = hung[f]; x[0] -= dt; var free: bool = x[0] <= 0.0 or f.frozen <= 0.0
	f.high = move_toward(f.high, x[1] if free else maxf(x[1] - SAG, 0.6), dt * 3.0)
	if not free:
		if num("hooks") > 0.0: hook(f, num("hooks") * Data.LEVELS[t.lvl].dmg * dt, dt)
	elif x.size() == 2:          # the moment he tears free
		x.append(true); sting(f); if f.dead: return
		if num("heavy") > 0.0: Deed.slow(f, 1.0 - num("heavy"), 6.0)
		if seen(): g.fx.chips(f.chest(), Color("c9b48a"), 5)
	elif f.high >= x[1]: hung.erase(f)
## The hooks bite twice a second, however long a step is, and once more for the rest when he tears free.
var bite := {}                ## enemy -> [seconds since the last bite, what they owe him]
func hook(f: Foe, n: float, dt: float) -> void:
	var b: Array = bite.get_or_add(f, [0.0, 0.0]); b[0] += dt; b[1] += n; if b[0] >= 0.499: sting(f)
func sting(f: Foe) -> void:
	if not bite.has(f): return
	var n: float = bite[f][1]; bite.erase(f); if n > 0.0: strike(f, n)
## How many of the gates send their flyers through the net.
func lines() -> int: return range(g.w.land.spawn.size()).filter(func(i: int) -> bool: return Flight.way(g.w, i).any(func(v: Vector2i) -> bool: return v in t.foot or t.cells.has(v))).size()
func placed(new: bool) -> void: if new and seen() and lines() == 0: g.hud.nudge("No flight line crosses it")          # the same day it can be taken down for all that was paid
func says() -> Array: return [["Caught tonight", str(had.size())]] if g.state == g.NIGHT else [["Flight lines", "%d of %d" % [lines(), g.w.land.spawn.size()]]]
