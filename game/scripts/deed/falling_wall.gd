extends Deed
## Falling Wall: four hexagons of wall tip over on the road and crush everybody under them. It takes long to winch it up again, so it waits: for a crowd, for somebody big, or until the first of them is about to walk out from under it. Whoever stands still, at a gate, before a soldier, in ice, gets a quarter more.
const CROWD := 4              ## so many are worth it
const WAITS := 3.0            ## and longer than that it waits for nobody
var under := 0.0              ## seconds since the first of them stepped under it
var rubble := 0.0             ## seconds the stones still lie on the road,
var beat := 0.0
var on := {}                  ## and where
func dusk() -> void: under = 0.0; rubble = 0.0; on = {}
func dawn() -> void: rubble = 0.0; on = {}
func ready() -> bool:
	t.target = null; var l := all_in_reach(); if l.is_empty(): under = 0.0; return false
	if not l.any(func(f: Foe) -> bool: return Traits.may(t, f)): return false          # somebody must see at least one of them
	if l.size() >= CROWD or under >= WAITS or l.any(func(f: Foe) -> bool: return f.hp > t.dmg() * 0.8 or leaves(f)): t.target = Deed.strongest(l)
	return t.target != null
func leaves(f: Foe) -> bool: return not t.cells.has(f.path[mini(f.i + 1, f.path.size() - 1)])
func stands(f: Foe) -> bool: return f.frozen > 0.0 or is_instance_valid(f.duel) and f.duel.hp > 0.0 or Deed.stops(g, f) != null
func worth(f: Foe, n: float) -> float: return n * (1.0 + num("pinned")) if stands(f) else n
func fires(_f: Foe) -> void:
	under = 0.0; var l := all_in_reach()
	for f: Foe in l: strike(f); if not f.dead and num("lie") > 0.0: Deed.hold(f, num("lie"))
	if num("rubble") > 0.0: rubble = num("rubble"); on = t.cells.duplicate(); beat = 0.0
	if not seen(): return
	hurry(); var away := t.front()          # its upper edge comes down farther out than its reach: there the dust flies, not through the planks
	for f: Foe in l: g.fx.jolt(f, away, 0.2, 0.9, 0.5)
	for i in 4: var q := Hex.centre(t.foot[i]) + away * 3.5; var p := Vector3(q.x, g.board.over(Hex.at(q.x, q.y)).y, q.y); g.fx.dust(p, 9, 0.5, Color("c3b08e")); g.fx.chips(p, Color("8f8a86"), 5)
	g.fx.shake = maxf(g.fx.shake, 0.16); g.sfx.play("boulder", -4, 0.75); g.sfx.play("quake", -9, 0.9); g.sfx.play("crumble", -10, 0.8)
## A better one is ready again before its clip is over: then it is pulled back faster.
func hurry() -> void: for a: AnimationPlayer in t.aps: if a.has_animation("fire"): a.speed_scale = maxf(1.0, (a.get_animation("fire").length - t.d.wind) / maxf(t.wait() - t.d.wind, 0.1))
func step(dt: float) -> void:
	if t.cool <= 0.0 and t.wind < 0.0 and all_in_reach(): under += dt
	if rubble <= 0.0: return
	rubble -= dt; beat -= dt; if rubble <= 0.0: on = {}; return
	if beat > 0.0: return
	beat = 0.25; for f: Foe in g.foes: if not f.dead and on.has(f.cell) and Traits.meets(t, f): Deed.slow(f, 0.65, 0.5)
	if seen() and rubble > 0.5: var l: Array = on.keys(); g.fx.chips(g.board.over(l[int(rubble * 4.0) * 5 % l.size()]), Color("8f8a86"), 2)
func says() -> Array: return [["Falls on", "%d or more" % CROWD]]
