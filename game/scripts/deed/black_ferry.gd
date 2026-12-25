extends Deed
## Black Ferry: beckons the strongest walker in its reach aboard and vanishes with him. Later he stands where he was taken, half drowned: a share of the health he had left is gone, armor or not, and he drags himself on. Everybody rides only once in his life, kings and flyers never.
const FOG := Color("8d84a8")
const WORTH := 0.4            ## it does not cast off for small fry while somebody much stronger is about to come into its reach: he must have this share of that one's health
var beat := 0.0
var rides := []               ## seconds until each of its passengers is back: the boat is seen to return a little earlier
func dusk() -> void: beat = 0.0; rides.clear()
func rider(f: Foe) -> bool: return not f.dead and not f.air and not f.wet and f.tag != "boss" and not f.woes.has("went") and not f.at_gate
func queue() -> Array: var l := all_in_reach().filter(rider); l.sort_custom(func(a, b): return a.hp > b.hp or a.hp == b.hp and a.progress() < b.progress()); return l
func ready() -> bool:
	t.target = null; var l := queue(); if l.is_empty(): return false
	for f: Foe in g.foes: if f.hp * WORTH > l[0].hp and rider(f) and comes(f): return false
	t.target = l[0]; return true
## Will he be in its reach before it could be back from another ride?
func comes(f: Foe) -> bool:
	for j in range(f.i + 1, mini(f.i + 1 + ceili(f.speed * t.wait() / 1.732), f.path.size())): if t.cells.has(f.path[j]): return true
	return false
func fires(_f: Foe) -> void:
	for f: Foe in queue().slice(0, int(num("seats"))):
		var at := f.position; if not take_away(f, num("away")): continue
		rides.append(num("away")); if num("fare") > 0.0: give("gold", int(num("fare")), at + Vector3(0, 1.2, 0))
		if seen(): mist(at, f.size); g.fx.streak([at + Vector3(0, 0.5, 0), at.lerp(t.position, 0.5) + Vector3(0, 0.8, 0), t.position + Vector3(0, 0.6, 0)], Color(0.68, 0.58, 0.95, 0.8), 0.16, 0.35, 0.4); g.fx.label(at + Vector3(0, 1.4, 0), "All aboard", Color("cbbcff"), 32); g.sfx.play("whirl", -12, 0.55)
	if seen(): mist(t.position + Vector3(0, 0.3, 0), 2.2)
func back(f: Foe) -> void:
	strike_through(f, f.hp * minf(num("soaks"), 0.9)); if f.dead: return
	Deed.slow(f, num("tired"), num("tired_for")); if num("leaks") > 0.0: Deed.mark(f, 1.0 + num("leaks"), 6.0)
	if seen(): mist(f.position, f.size); g.fx.sparks(f.chest(), Color("7cc4ff"), 14, 3.4, 0.22); g.fx.ring(f.position, Color(0.5, 0.65, 0.95, 0.8), 1.1 * f.size, 0.5); g.sfx.play("spit", -10, 0.6)
## Water finds its way through every armor.
func strike_through(f: Foe, n: float) -> void: g.strike(f, n, t, true)
func step(dt: float) -> void:
	for i in range(rides.size() - 1, -1, -1):
		var was: float = rides[i]; rides[i] -= dt; if was > 0.8 and rides[i] <= 0.8 and t.wind < 0.0: play("back")
		if rides[i] <= 0.0: rides.remove_at(i)
	if num("fog") <= 0.0: return
	beat -= dt; if beat > 0.0: return
	beat = 0.25; for f: Foe in all_in_reach(): Deed.slow(f, 1.0 - num("fog"), 0.5)
	if seen() and (int(g.night_t * 4.0) % 6) == 0: g.fx.dust(t.position + Vector3(0, 0.2, 0), 4, 0.6, FOG)
func mist(at: Vector3, size: float) -> void: g.fx.dust(at + Vector3(0, 0.2, 0), 14, 0.42 + 0.14 * size, FOG); g.fx.dust(at + Vector3(0, 0.7, 0), 7, 0.34 + 0.1 * size, Color("bdb4d8"))
func says() -> Array: return [["On board", "%d" % rides.size()]] if rides else []
