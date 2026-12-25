class_name Drill
## The Drill Ring (kind "summon"): its drum calls soldiers out of the arch, they walk up the road towards the enemies, stop whoever they meet and fight him until one of them falls.
## All its rules, and the little there is to see of them. A soldier's place is counted as an enemy's is: the hexagon of his road (a road of theirs, walked backwards) and how far through it; `x` is both in one number.
const LEASH := 5             ## hexagons of road they go from their tower at most,
const SHY := 4               ## and so many they stay away from the enemies' gate
const PACE := 1.5            ## units a second; a goblin has 1.45
const GAIT := 1.2            ## the ground speed their walk is made for
const CONTACT := 0.30        ## seconds from the order to the thrust that lands
const CROWD := 3             ## so many fight one enemy, twice as many a troll
const SHOVE := 0.6           ## steps the charge of a squad throws the first ordinary enemy back
const LOOKS := 0.25          ## seconds between two looks up the road while nobody comes
const FILE := 0.35           ## between two ranks of them, in hexagons
const RANK := 0.36           ## and so far behind the first the second is drawn in a fight, in units
const CALM := 2              ## a healer works while nobody is within so many hexagons
const BLUE := Color("2f62d0"); const STEEL := Color("c4ccd8"); const CLOTH := Color("eef1f6")
class Squad: var fresh := true          ## its charge has not met anybody yet
class Man extends Node3D:
	var t: Tower; var squad: Squad; var nr := 0
	var path: Array[Vector2i]; var x := 0.0; var stop := 0.0; var from := 0.0; var lane := 0.0
	var hp := 1.0; var full := 1.0
	var late := 0.0              ## seconds until he runs out of the arch
	var out := 0.0               ## 0 = in the arch, 1 = on the road
	var door := Vector3.ZERO
	var foe: Foe; var hit_t := 0.0; var swing := -1.0
	var at := Vector3.ZERO; var face := 0.0; var cell: Vector2i
	var home := PackedVector3Array()          ## the way back in the morning
	var model: Node3D; var ap: AnimationPlayer; var now := ""; var pace := 1.0
	func _ready() -> void: set_process(false)
	func play(n: String, k := 1.0) -> void:
		if not ap: return
		if k != pace: pace = k; ap.speed_scale = k
		if n != "hit" and now == n or not ap.has_animation(n): return
		now = n; ap.stop(n == "hit"); ap.play(n, 0.08)
	func look_to(y: float, dt: float) -> void:
		if not model or absf(angle_difference(face, y)) < 0.002: return
		face = lerp_angle(face, y, clampf(dt * 10.0, 0.0, 1.0)); model.rotation.y = face
	## Only what one sees: by the rules two of them may stand on one spot before the same enemy, the second rank is drawn a step behind the first.
	func step_aside(to: Vector3, dt: float) -> void: if model.position != to: model.position = model.position.move_toward(to, dt * 1.2)
	func fights() -> bool: return foe != null and is_instance_valid(foe) and not foe.dead
	func leave() -> void:
		if foe != null and is_instance_valid(foe) and foe.duel == self: foe.duel = null; foe.swing = -1.0
		foe = null; swing = -1.0
	## By day he marches home, faster than he came. Nothing of the rules is left of him then.
	func _process(dt: float) -> void:
		var go := dt * PACE * 1.7; step_aside(Vector3.ZERO, dt)
		while home and go > 0.0:
			var to := home[0] - position; var n := to.length()
			if n > 0.05: look_to(atan2(-to.x, -to.z), dt)
			if n > go: position += to * (go / n); go = 0.0
			else: position = home[0]; go -= n; home.remove_at(0)
		if home.is_empty(): queue_free()

# ------------------------------------------------------------------ where it may stand
## The road hexagon before its arch, or NOWHERE.
static func front(cells: Dictionary) -> Vector2i: return cells.keys()[0] if cells else Vector2i(-999, -999)
## The hexagon of road its soldiers run out to. The Drill Ring has only the one before its arch; a house that sees all round (arc above 30) sends them to the piece of road nearest to it.
static func before(g: Node3D, id: String, on: Array[Vector2i], cells: Dictionary) -> Vector2i:
	if Data.TOWERS[id].arc <= 30: return front(cells)
	var r := roads(g); var m := Hex.middle(on); var o := Vector2i(-999, -999); var far := INF
	var most := 0; if Data.TOWERS[id].get("joins", false): for v: Vector2i in cells: most = maxi(most, r.get(v, 0))          # "joins" in its row: not simply the nearest piece, but where the usual ways of most gates run together, or they would wait on a detour, or on the road of a gate that sleeps tonight
	for v: Vector2i in cells: if r.has(v) and r[v] >= most: var n := Hex.centre(v).distance_squared_to(m); if n < far - 0.001 or n < far + 0.001 and v < o: far = n; o = v
	return o
static func goes(g: Node3D, id: String, on: Array[Vector2i], turn: int) -> Vector2i: return before(g, id, on, Tower.cells_for(g.w, id, on, turn, Data.TOWERS[id].range))
## Every hexagon somebody may ever walk on as the land lies now: who climbs, and the long way round too.
static func roads(g: Node3D) -> Dictionary:
	var kept: bool = g.w._if.is_empty(); if kept and g.w._ways.has("drill"): return g.w._ways.drill
	var o := {}; for i: int in g.w.land.spawn.size(): for k: Array in [[1, 0], [1, 1], [2, 0]]: for v: Vector2i in g.way(i, k[0], false, k[1]): o[v] = o.get(v, 0) + int(k == [1, 0])          # how many gates send their usual way over it, 0 = only a detour
	if kept: g.w._ways.drill = o
	return o
## Does their road come by its front? on: its ground.
static func fits(g: Node3D, id: String, on: Array[Vector2i], turn: int) -> bool:
	return roads(g).has(goes(g, id, on, turn))
## The same once it stands there: a tower on their road sends them another way.
static func still_fits(g: Node3D, id: String, on: Array[Vector2i], turn: int) -> bool:
	var r := roads(g); if not on.any(func(u): return r.has(u)): return true
	var v := front(Tower.cells_for(g.w, id, on, turn, 1)); var by := []; var others := []
	for i: int in g.w.land.spawn.size(): for k: Array in [[1, 0], [1, 1], [2, 0]]: var q := [i, k[0], false, k[1]]; (by if g.way.callv(q).has(v) else others).append(q)
	var was: Array = [g.w._if.duplicate(), g.w._if_dig]; g.w.suppose(on); var ok := (by + others).any(func(q): return g.way.callv(q).has(v)); g.w.suppose(was[0], was[1]); return ok          # one new road past its front is enough: those that come by now are asked first, and mostly the first of them still does
## The road its soldiers hold tonight, front first: for the alarm at the gate (Game.fire_tonight).
static func post(g: Node3D, t: Tower) -> Array:
	var v := before(g, t.id, t.foot, t.cells); var o := [v]
	for p: Array[Vector2i] in g.roads().slice(0, -1): var k: int = p.find(v); for i in range(furthest(g, p, k), k): if not p[i] in o: o.append(p[i])
	return o
## How far up this road they go from step k: not beyond the leash, not to the enemies' gate, and through a ford, but not into deep water after a lich.
static func furthest(g: Node3D, path: Array[Vector2i], k: int) -> int:
	var end: int = mini(k, maxi(k - LEASH, SHY)); for i in range(k, end - 1, -1): if g.w.level_on(path, i) <= -2: return mini(i + 1, k)
	return end
## How many hexagons of road they would hold from here, for the words under the hand.
static func holds(g: Node3D, id: String, on: Array[Vector2i], turn: int) -> int:
	var was: Array = [g.w._if.duplicate(), g.w._if_dig]; g.w.suppose(on); var v := goes(g, id, on, turn); var n := 0
	for i: int in g.w.land.spawn.size(): for q: Array in [[1, 0], [1, 1], [2, 0]]: var p: Array[Vector2i] = g.way(i, q[0], false, q[1]); var k := p.find(v); if k >= 0: n = maxi(n, k - furthest(g, p, k) + 1)
	g.w.suppose(was[0], was[1]); return n

# ------------------------------------------------------------------ the drum
static func men_of(g: Node3D, t: Tower) -> int:
	var n := 0; for m: Man in g.men: n += int(m.t == t)
	return n
## Once a step for every such tower, in the place of taking aim.
static func drum(g: Node3D, t: Tower, dt: float) -> void:
	t.cool -= dt; if t.deed and not t.deed.musters(): return          # nobody has paid them
	if t.wind >= 0.0:
		t.wind -= dt; if t.wind < 0.0: g.tower_fires(t)
	elif t.cool <= 0.0 and men_of(g, t) < t.many():
		if comes(g, t).is_empty(): t.cool = LOOKS; return
		t.cool = t.again(); t.wind = t.d.get("wind", Tower.KINDS.summon.wind); t.play("fire")
		if not g.quiet: g.sfx.play("drum", -14, 1.8);          # two light strokes, the second higher: as loud to the ear as deep ones, but out of the way of the music's own drum (74 Hz), which they would trip up (sounds.py --masks drum)
		if not g.quiet: g.fx.ring(t.position, Color(1.0, 0.86, 0.45, 0.7), 1.0 * t.wide(), 0.5)
## Who walks towards its front and is closest to it: [enemy, how far along his road the front lies].
static func comes(g: Node3D, t: Tower) -> Array:
	var v := before(g, t.id, t.foot, t.cells); var best := []; var least := 1 << 30
	for f: Foe in g.foes:
		if f.air or f.dead: continue
		var k := f.path.find(v, f.i); if k >= 0 and k - f.i < least: least = k - f.i; best = [f, k]
	return best
## The missing ones run out, one after the other.
static func call_out(g: Node3D, t: Tower) -> void:
	var c := comes(g, t); if c.is_empty(): t.cool = LOOKS; return          # he fell while the drum still beat: they are ready for the next one
	var taken := {}; for m: Man in g.men: if m.t == t: taken[m.nr] = true
	var squad := Squad.new(); var n := 0; var path: Array[Vector2i] = c[0].path; var k: int = c[1]; var end := furthest(g, path, k)
	var a: Vector2i = t.foot[t.d.get("door", 0)]; var b := before(g, t.id, t.foot, t.cells); var q := Hex.centre(a).lerp(Hex.centre(b), 0.42); var door := Vector3(q.x, g.w.pos(a).y, q.y)
	for nr in t.many():
		if taken.has(nr): continue
		var m := Man.new(); m.t = t; m.squad = squad; m.nr = nr; m.path = path; m.from = k + 0.5; m.x = m.from; m.stop = minf(m.from, end + 0.5 + FILE * (nr / 2)); m.lane = 0.24 if nr % 2 else -0.24; m.cell = path[k]; m.full = t.health(); m.hp = m.full; m.late = 0.2 * n; m.door = door; n += 1
		g.add_child(m); g.men.append(m); m.position = door; m.at = door
		if Foe.bare: continue
		m.model = figure(t.d.get("man", "drill_soldier")); m.add_child(m.model); m.ap = Models.anim(m.model); m.visible = false; m.face = Hex.yaw(Hex.centre(b) - Hex.centre(a)); m.model.rotation.y = m.face
	if n and not g.quiet: g.sfx.play("drum", -14, 2.2); g.fx.dust(door, 9, 0.30)

# ------------------------------------------------------------------ on the road
static func step(g: Node3D, dt: float) -> void:
	if g.men.is_empty(): return
	var by := {}          # who stands on which hexagon: so each of them only looks round himself
	for f: Foe in g.foes: if not f.air and not f.dead: (by.get_or_add(f.cell, []) as Array).append(f)
	for m: Man in g.men.duplicate():
		if not is_instance_valid(m.t): m.leave(); g.men.erase(m); m.queue_free()          # its tower is gone
		elif m.hp > 0.0: act(g, m, dt, by)
static func act(g: Node3D, m: Man, dt: float, by: Dictionary) -> void:
	if m.late > 0.0: m.late -= dt; return
	var go: float = PACE * m.t.law.get("march", 1.0) * dt
	if m.out < 1.0:
		m.visible = true; var on: Vector3 = spot(g, m)[0]; m.out = minf(1.0, m.out + go / maxf(m.door.distance_to(on), 0.1)); put(m, m.door.lerp(on, m.out)); if m.ap: m.look_to(atan2(m.door.x - on.x, m.door.z - on.z), dt); m.play("walk", go / dt / GAIT)
		return
	if m.foe != null and not (m.fights() and near(m, m.foe, 0.6)): m.leave()
	if m.foe == null: meet(g, m, by)
	if m.foe != null: fight(g, m, dt); return
	if m.model: m.step_aside(Vector3.ZERO, dt)
	if m.t.law.has("mends") and m.hp < m.full and calm(m, by): m.hp = minf(m.full, m.hp + m.full * m.t.law.mends * dt)
	if m.x > m.stop: m.x = maxf(m.stop, m.x - go / 1.732); m.cell = m.path[int(m.x)]; m.play("walk", go / dt / GAIT)
	else: m.play("idle")
	var p := spot(g, m); put(m, p[0]); if m.model: m.look_to(Hex.yaw(-p[1]), dt)
## Where he is on the road, and which way they come along it.
static func spot(g: Node3D, m: Man) -> Array:
	var i := int(m.x); var a: Array = g.w.along(m.path, i, m.x - i); var d: Vector2 = a[1]; a[0] += Vector3(-d.y, 0.0, d.x) * m.lane; return a
static func put(m: Man, p: Vector3) -> void: m.at = p; m.position = p
## Close enough to strike? A stealthed one is only met by whoever bumps into him. On a bridge nobody fights those below it.
static func near(m: Man, f: Foe, more := 0.0) -> bool:
	var far := (0.55 if f.hidden else 0.55 + f.size * 0.35) + more; var d := f.at - m.at; return absf(d.y) < 0.9 and d.x * d.x + d.z * d.z < far * far
static func room(f: Foe) -> int: return CROWD * (2 if f.size >= 1.5 else 1)
## The nearest whom nobody holds yet; else he helps the others.
static func meet(g: Node3D, m: Man, by: Dictionary) -> void:
	var i := int(m.x); var best: Foe = null; var least := INF
	for j in range(maxi(0, i - 1), mini(m.path.size(), i + 2)):
		for f: Foe in by.get(m.path[j], []):
			if f.dead or f.at_gate or not near(m, f): continue
			var d := f.at.distance_squared_to(m.at)
			if f.duel != null and f.held(): d += 100.0; if g.men.filter(func(o: Man) -> bool: return o.foe == f).size() >= room(f): continue
			if d < least: least = d; best = f
	if not best: return
	m.foe = best; m.hit_t = 0.1; m.swing = -1.0
	if best.duel == null: best.duel = m; best.hit_t = maxf(best.hit_t, 0.35); best.swing = -1.0
	if not m.squad.fresh or best.tag == "boss": return
	m.squad.fresh = false; if m.t.law.has("horn"): Blows.hold(best, m.t.law.horn, true)
	if best.size < 1.5: Blows.shove(best, SHOVE)
	if not g.quiet: g.fx.dust(best.position, 6, 0.24); g.fx.ring(best.position, Color(0.75, 0.88, 1.0, 0.8), 0.8, 0.3); if m.t.law.has("horn"): g.sfx.play("horn", -13, 1.5)
static func fight(g: Node3D, m: Man, dt: float) -> void:
	var f := m.foe; if f.duel == null: f.duel = m
	if m.model: m.look_to(atan2(m.at.x - f.at.x, m.at.z - f.at.z), dt); m.step_aside(Vector3(m.at.x - f.at.x, 0.0, m.at.z - f.at.z).normalized() * RANK * (m.nr / 2), dt)
	m.hit_t -= dt
	if m.hit_t <= 0.0: m.hit_t += m.t.wait(); m.swing = CONTACT; m.play("hit", maxf(1.0, 0.7 / m.t.wait()))
	if m.swing < 0.0: return
	m.swing -= dt; if m.swing >= 0.0: return
	if not g.quiet: g.fx.sparks(f.chest(), Color(0.95, 0.96, 1.0), 4, 2.2, 0.15); g.sfx.play("poke", -15)
	g.strike(f, m.t.dmg(), m.t)
static func calm(m: Man, by: Dictionary) -> bool:
	var i := int(m.x); for j in range(maxi(0, i - CALM), mini(m.path.size(), i + CALM + 1)): if by.has(m.path[j]): return false
	return true
## An enemy's blow at the man he stands before (Foe.step). A troll strikes everybody round him, the others half as hard; a king harder still.
static func struck(g: Node3D, f: Foe) -> void:
	var m := f.duel as Man; if m == null: return
	var n: float = f.d.get("blow", 10.0) * fierce(g) * (1.5 if f.tag == "boss" else 1.0)
	if f.size >= 1.5: for o: Man in g.men.duplicate(): if o != m and o.foe == f: hurt(g, o, n * 0.5)
	hurt(g, m, n)
## Their arms grow stronger from night to night, half as fast as their health.
static func fierce(g: Node3D) -> float: var l: Array = Data.RUN.tough if g.run else Data.TOUGH; return 1.0 + (l[clampi(g.day, 0, l.size() - 1)] - 1.0) * 0.5
static func hurt(g: Node3D, m: Man, n: float) -> void:
	m.hp -= n; if not g.quiet: g.fx.sparks(m.at + Vector3(0, 0.5, 0), Color(1.0, 0.85, 0.5), 4, 2.0, 0.14); g.sfx.play("clank", -18, 0.9)
	if m.hp > 0.0: return
	if men_of(g, m.t) >= m.t.many(): m.t.cool = maxf(m.t.cool, m.t.again())          # the count begins with the first who falls
	m.leave(); g.men.erase(m); if g.quiet or not m.model: m.queue_free(); return
	g.fx.dust(m.position, 5, 0.22); g.sfx.play("die", -17, 1.35); m.play("die"); var w := m.create_tween()
	if m.now != "die": w.tween_property(m.model, "rotation:x", PI / 2, 0.4).set_ease(Tween.EASE_IN)          # the plain figure just falls over
	w.tween_interval(1.6); w.tween_property(m, "position:y", m.position.y - 0.7, 0.7).set_ease(Tween.EASE_IN); w.tween_callback(m.queue_free)

# ------------------------------------------------------------------ the end of a night
## The enemies are gone, or the castle: whoever still lives marches back into the arch.
static func go_home(g: Node3D) -> void:
	for m: Man in g.men:
		m.leave(); if g.quiet or not m.model or m.late > 0.0: m.queue_free(); continue
		if m.out >= 1.0: while m.x < m.from: m.x = minf(m.from, m.x + 0.25); m.home.append(spot(g, m)[0])
		m.home.append(m.door); m.play("walk", 1.7 * PACE / GAIT); g.homing.append(m); m.set_process(true)
	g.men.clear()
## Nobody is left, whatever they were doing: a new night, another day, or (t) that tower is taken down.
static func clear(g: Node3D, t: Tower = null) -> void:
	for l: Array in [g.men, g.homing]:
		for m: Variant in l.duplicate():
			if not is_instance_valid(m): l.erase(m)
			elif t == null or m.t == t: m.leave(); l.erase(m); m.queue_free()
	if t == null: for q: Tower in g.towers.values(): if q.d.kind == "summon": q.cool = 0.0; q.wind = -1.0

# ------------------------------------------------------------------ the figure
static var _plain: Array = []
## Its model (assets/towers/drill_soldier.glb); until that is there a plain one: blue coat, helmet, round shield, spear.
static func figure(who := "drill_soldier") -> Node3D:          # "man" in the row of the house: assets/towers/<man>.glb, clips idle, walk, hit
	if Toll.is_there("towers", who): return Models.make("towers", who)
	if Toll.is_there("towers", "drill_soldier"): return Models.make("towers", "drill_soldier")
	if _plain.is_empty():
		var body := CylinderMesh.new(); body.top_radius = 0.12; body.bottom_radius = 0.19; body.height = 0.55; body.radial_segments = 8; body.rings = 1
		var head := SphereMesh.new(); head.radius = 0.13; head.height = 0.27; head.radial_segments = 8; head.rings = 4
		var shield := CylinderMesh.new(); shield.top_radius = 0.18; shield.bottom_radius = 0.18; shield.height = 0.05; shield.radial_segments = 10; shield.rings = 1
		var spear := CylinderMesh.new(); spear.top_radius = 0.018; spear.bottom_radius = 0.022; spear.height = 0.85; spear.radial_segments = 5; spear.rings = 1
		for q: Array in [[body, BLUE, Vector3(0, 0.30, 0), 0.0], [head, STEEL, Vector3(0, 0.70, 0), 0.0], [shield, CLOTH, Vector3(-0.15, 0.40, -0.17), PI / 2], [spear, Color("8a5a2c"), Vector3(0.19, 0.50, -0.20), -1.1]]:
			var s := StandardMaterial3D.new(); s.albedo_color = q[1]; s.roughness = 0.7; q[0].material = s; _plain.append([q[0], Transform3D(Basis(Vector3.RIGHT, q[3]), q[2])])
	var n := Node3D.new(); for q: Array in _plain: var p := MeshInstance3D.new(); p.mesh = q[0]; p.transform = q[1]; n.add_child(p)
	return n
