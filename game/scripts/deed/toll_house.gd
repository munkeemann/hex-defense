extends Deed
## Toll House: before everybody as big as an orc the beam drops across the road; goblins walk under it. They stop, search their pockets, pay once each, and only then begin to strike the beam. Broken, it takes a while until the next one hangs; if nobody is left before it, it just goes up again.
const LEAST := 0.9            ## an orc has 0.95, a goblin 0.65, a skeleton 0.85
const STOP := 0.08            ## there they stand, a good step before the beam
const LOOK := 2               ## so many steps before it he is seen
var beam: Deed.Wall
var rest := 0.0               ## seconds until it can drop again
const TILL := 0.5
var till := [0, 0]            ## silver and gold that were paid just now,
var till_in := 0.0            ## seconds until they are counted,
var till_at := Vector3.ZERO   ## and where
var snapped := false          ## it lies broken before the house
var asked := {}               ## who has paid tonight
var small := 0                ## and how many of the others
func dusk() -> void: beam = null; rest = 0.0; snapped = false; till = [0, 0]; asked.clear(); small = 0
func stops_(f: Foe) -> bool: return not f.dead and not f.air and not f.wet and f.size >= LEAST
func comes(f: Foe) -> bool: return range(f.i, mini(f.i + LOOK, f.path.size())).any(func(k): return t.cells.has(f.path[k]))
func ready() -> bool:
	t.target = null; if beam or rest > 0.0: return false
	for f: Foe in g.foes: if stops_(f) and comes(f): t.target = f; break
	return t.target != null
func fires(_f: Foe) -> void:
	var l := road_before(); if l.is_empty() or beam: return
	beam = stand_wall(l, num("beam"), 25.0, true); beam.least = LEAST; beam.before = STOP; beam.past = 0.5; if not seen(): return          # before the beam, which lies over the middle; whoever is under it already goes on
	for v: Vector2i in l: g.fx.dust(g.w.pos(v), 7, 0.3)
	g.sfx.play("clank", -8, 0.55)
func step(dt: float) -> void:
	rest -= dt; var fee := num("small") > 0.0; if snapped and rest <= 0.0: mend()
	till_in -= dt; if till_in <= 0.0 and till[0] + till[1] > 0: ring_up()
	for f: Foe in g.near(t.cells):
		if f.dead or f.air or f.wet or asked.has(f.get_instance_id()): continue
		if f.size < LEAST:
			if fee and f.kind != "skeleton": asked[f.get_instance_id()] = true; small += 1
		elif beam and beam.cells.has(f.cell) and f.s >= STOP and f.s <= 0.5:
			asked[f.get_instance_id()] = true; Deed.hold(f, num("count")); var k: float = num("much") if f.size >= 1.5 else 1.0; var up := f.chest() + Vector3(0, f.size * 0.6, 0); if till[0] + till[1] == 0: till_in = TILL; till_at = up
			till[0] += roundi(num("pays") * k); till[1] += roundi(num("gold") * k)
			if seen(): toss(up, 3 if f.size >= 1.5 else 1); g.sfx.play("gold", -9, 1.15)
	if beam == null: return
	if not g.foes.any(func(f: Foe): return stops_(f) and comes(f)): g.walls.erase(beam); beam = null; rest = 1.0; up(); return          # nobody left to stop
	if seen(): for a: AnimationPlayer in t.aps: if a.current_animation == "fire" and a.is_playing() and a.current_animation_position > 1.2: a.pause()          # it lies in its fork as long as it has to
## A new beam hangs in its joint.
func mend() -> void: snapped = false; play("idle"); if seen(): g.sfx.play("clank", -16, 0.8)
func up() -> void: if seen(): for a: AnimationPlayer in t.aps: if a.assigned_animation == "fire": a.play()
func broken(x: Deed.Wall) -> void:
	beam = null; if x.hp > 0.0: rest = 1.0; up(); return
	rest = num("up"); snapped = true; var hurts := num("splinters")
	if hurts > 0.0: for f: Foe in g.foes.duplicate(): if not f.dead and not f.air and not f.wet and x.cells.keys().any(func(v): return Hex.dist(v, f.cell) <= 1): strike(f, hurts)
	if not seen(): return
	for v: Vector2i in x.cells: g.fx.chips(g.w.pos(v) + Vector3(0, 0.8, 0), Color("8a5a2c"), 16); if hurts > 0.0: g.fx.ring(g.w.pos(v), Color(1.0, 0.85, 0.6, 0.8), 2.4, 0.4)
	var snaps := t.aps.filter(func(a): return a.has_animation("broken")); if snaps.is_empty(): up()
	for a: AnimationPlayer in snaps: a.play("broken")
	g.sfx.play("crumble", -9, 1.3)
func dawn() -> void:
	if till[0] + till[1] > 0: ring_up()
	if snapped: mend()
## His coins fly into the house.
func toss(from: Vector3, n: int) -> void:
	var to := t.eye()
	for i in n:
		var c := Models.make("towers", "proj_toll_coin") if Toll.is_there("towers", "proj_toll_coin") else null
		if c == null: g.fx.streak([from, from.lerp(to, 0.5) + Vector3(0, 1.2, 0), to], Color(0.88, 0.9, 1.0, 0.9), 0.2, 0.4, 0.3); return
		g.add_child(c); c.position = from; var w := c.create_tween(); w.tween_interval(0.12 * i); w.tween_method(func(k: float): c.position = from.lerp(to, k) + Vector3(0, sin(k * PI) * (1.3 + 0.3 * i), 0); c.rotation = Vector3(k * 14.0, k * 5.0, 0), 0.0, 1.0, 0.55); w.tween_callback(func(): g.fx.sparks(to, Color("dfe3f4"), 5, 2.0, 0.16); c.queue_free())
## What a whole crowd has paid within a moment is one number each for silver and gold, or nobody could read them.
func ring_up() -> void: give("silver", till[0], till_at + Vector3(0, 0.3, 0)); give("gold", till[1], till_at + Vector3(0, 1.1, 0)); till = [0, 0]
func brings() -> Dictionary: return {"gold": small * roundi(num("small"))}
func says() -> Array: return [["Beam", "down" if beam else "broken" if rest > 1.0 else "up"]] if g.state == g.NIGHT else []
