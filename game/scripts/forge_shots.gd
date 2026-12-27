class_name ForgeShots
## The rules of the Thane's weapons (Forge.fires): whom an axe, a gush of oil, a rocket, the ground's fire, a bomb of lava or the dragon's breath strikes, and when. What one sees of it is in fx_forge.gd; the bots get the same damage in the same moment.
## They are shots of the match like all others (Game.Shot, in g.shots): so whatever clears the sky clears them too.
## How fast a blow runs outwards from its tower, in units a second (a hexagon is 1.73): the oil, the cracks in the ground, the breath.
const PACE := {"spit": 9.0, "vent": 8.5, "flame": 18.0}
## Seconds something flies: so many before all, and so many for every unit of the way.
const FLIGHT := {"axe": [0.0, 0.085], "rocket": [0.55, 0.045], "lava": [0.85, 0.07]}
## A second blow of the same tower in the same moment (twin) comes so much later, or one would see only one.
const POURS := 0.42          ## seconds until the oil is down
const GAP := {"pour": 0.45, "axe": 0.13, "spit": 0.40, "vent": 0.55, "rocket": 0.38, "lava": 0.55, "flame": 0.10}
const NEXT := {"rocket": 0.09, "lava": 0.14}          ## between two of the same volley
const BESIDE := 0.87          ## half a hexagon: so far from its middle line the breath still burns
static func fires(g: Node3D, t: Tower, f: Foe, n: float) -> void:
	var kind: String = t.d.kind; var late := 0.0; for x in g.shots: if x.tower == t and x.t <= 0.0 and x.nr == 0 and x.kind == kind: late += GAP[kind]
	match kind:
		"axe": flies_to(g, t, f, n, 0, late)
		"rocket", "lava":
			var l := flock(g, t) if kind == "rocket" else heaps(g, t, f); if l.is_empty(): l = [f]
			for i in l.size(): flies_to(g, t, l[i], n, i, late + i * NEXT[kind])
		"pour": var x: Variant = shot(g, t, f, n, t.eye(), late); x.dur = POURS; x.nr = int(Blows.echo == t); x.cells = t.cells; x.to = under(g, t)
		_: runs_out(g, t, f, n, late)
## The middle of what the oil falls on.
static func under(g: Node3D, t: Tower) -> Vector3:
	var o := Vector3.ZERO; for v: Vector2i in t.cells: o += g.w.pos(v)
	return o / t.cells.size() if t.cells else t.position
## Rockets: whoever flies first, then those nearest to the castle, each rocket another one.
static func flock(g: Node3D, t: Tower) -> Array:
	var l: Array = g.near(t.cells).filter(func(q): return not q.dead and Traits.may(t, q)); l.sort_custom(func(a, b): return a.air if a.air != b.air else a.progress() < b.progress()); return l.slice(0, t.many())
## Bombs: where they stand thickest, then where most of those stand whom the ones before do not reach. If somebody is at the doorstep, the first is for him.
static func heaps(g: Node3D, t: Tower, f: Foe) -> Array:
	var on := {}; var first := {}; var out := []
	for q: Foe in g.foes:
		if q.dead or not Traits.may(t, q): continue
		var v := q.cell; on[v] = on.get(v, 0) + 1
		if t.cells.has(v) and (not first.has(v) or q.progress() < first[v].progress()): first[v] = q
	var free := on.duplicate(); var wide := t.splash()
	while first and out.size() < t.many():
		var best := Vector2i.ZERO; var most := -1
		if out.is_empty() and first.has(f.cell) and f.progress() <= Tower.DOORSTEP: best = f.cell
		else: for v: Vector2i in first:
			var n := 0; for s: Vector2i in Tower.within(v.x & 1, wide): n += 1000 * free.get(v + s, 0) + on.get(v + s, 0)
			if n > most or n == most and first[v].progress() < first[best].progress(): most = n; best = v
		out.append(first[best]); first.erase(best); for s: Vector2i in Tower.within(best.x & 1, wide): free.erase(best + s)
	return out
static func shot(g: Node3D, t: Tower, f: Foe, n: float, from: Vector3, late: float) -> Variant:
	var x: Variant = g.Shot.new(); x.kind = t.d.kind; x.tower = t; x.foe = f; x.dmg = n; x.from = from; x.was = from; x.to = f.chest(); x.t = -late
	x.node = Node3D.new() if g.quiet else FxForge.of(g).take(x.kind); if g.quiet: g.add_child(x.node)
	x.node.position = from; g.shots.append(x); return x
static func flies_to(g: Node3D, t: Tower, f: Foe, n: float, nr: int, late: float) -> void:
	var x: Variant = shot(g, t, f, n, t.mouth(nr) if t.mouths.size() > 1 else t.eye(), late); var kind: String = x.kind; x.nr = nr
	x.dur = FLIGHT[kind][0] + t.start(nr).distance_to(x.to) * FLIGHT[kind][1]; if kind != "axe": x.wide = t.splash()
	if kind == "lava": x.to = g.will_be(f, late + x.dur)          # a bomb falls where he is by then; the other two go after him
static func runs_out(g: Node3D, t: Tower, f: Foe, n: float, late: float) -> void:
	var x: Variant = shot(g, t, f, n, t.position if t.d.kind == "vent" else t.start(), late); x.runs = true; x.cells = t.cells; var far := 0.0
	for v: Vector2i in t.cells: far = maxf(far, Hex.centre(v).distance_to(Vector2(x.from.x, x.from.z)))
	x.far = far + 0.95; if t.d.kind == "flame": t.held = f
## One moment more of such a shot (Game.fly_shots).
static func fly(g: Node3D, x: Variant, dt: float) -> void:
	x.t += dt; if x.t <= 0.0: return
	var fx: FxForge = null if g.quiet else FxForge.of(g)
	if not x.begun and (g.foes.is_empty() or not is_instance_valid(x.tower)):          # the last one fell while it waited for its turn, or its tower is gone since: it stays where it is
		g.shots.erase(x); if fx: fx.back(x.node, x.kind)
		else: x.node.queue_free()
		return
	if not x.begun: x.begun = true; if fx: fx.begins(x)
	if x.runs: run_on(g, x, fx); return
	var k := minf(x.t / x.dur, 1.0); var lives: bool = is_instance_valid(x.foe) and not x.foe.dead
	if lives and not x.kind in ["lava", "pour"]: x.to = x.foe.chest(); if fx: x.off = x.foe.breast() - x.to          # it flies at the body one sees, whom it meets is reckoned from his place
	if fx: fx.carries(x, k, dt)
	if k < 1.0: return
	g.shots.erase(x); if fx: fx.lands(x, lives)
	else: x.node.queue_free()
	if x.kind == "pour":          # everyone who stands there, and the ground burns on
		for f: Foe in g.near(x.cells):
			if f.air or not Traits.meets(x.tower, f): continue
			if fx: fx.struck(x, f, Vector2(f.at.x - x.from.x, f.at.z - x.from.z))
			g.strike(f, x.dmg, x.tower)
		for v: Vector2i in x.cells: Blows.fire_on(x.tower, v, x.dmg)
		return
	if x.kind == "axe":
		if lives: g.strike(x.foe, x.dmg, x.tower)
		return
	for f: Foe in g.foes.duplicate():
		var o: Vector3 = f.chest() - x.to if x.kind == "rocket" else f.at - x.to; var r := Vector2(o.x, o.z).length()
		if r >= x.wide or x.kind == "rocket" and absf(o.y) > 1.2 or not Traits.meets(x.tower, f): continue          # a rocket bursts in the air: whoever walks far below a flyer feels nothing
		if fx: fx.struck(x, f, Vector2(o.x, o.z))
		g.strike(f, x.dmg * (1.0 if x.kind == "rocket" or r < x.wide * 0.52 else 0.65), x.tower)
	if x.kind == "lava" and is_instance_valid(x.tower): Blows.fire_on(x.tower, Hex.at(x.to.x, x.to.z), x.dmg)          # Lava Fields: the ground burns where it falls, whoever is there
static func run_on(g: Node3D, x: Variant, fx: FxForge) -> void:
	x.gone = x.t * PACE[x.kind]; var at := Vector2(x.from.x, x.from.z); var way := Vector2.ZERO; var line: bool = x.kind == "flame"
	if line: if is_instance_valid(x.foe) and not x.foe.dead: x.to = x.foe.chest()
	if line: way = (Vector2(x.to.x, x.to.z) - at).normalized()
	var hit: Dictionary = x.hit; var far: float = x.gone
	for f: Foe in g.near(x.cells):
		if hit.has(f.get_instance_id()): continue
		var q := f.at; var away := Vector2(q.x, q.z) - at; if away.length() > far: continue
		if line and (away.dot(way) < 0.0 or absf(away.cross(way)) > BESIDE): continue
		hit[f.get_instance_id()] = true; if fx and Traits.meets(x.tower, f): fx.struck(x, f, away)
		g.strike(f, x.dmg, x.tower)
	if x.gone < x.far: return
	g.shots.erase(x); if fx: fx.back(x.node, x.kind)
	else: x.node.queue_free()
