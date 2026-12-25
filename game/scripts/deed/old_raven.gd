extends Deed
## The Old Raven: asleep in its nest nearly all night. If the castle has paid at dusk it wakes once, when the road is at its fullest, rakes whoever stands in its own line as it takes off, flies out along every road from the castle to the enemies' gate and comes home through the sky the flyers use. Whoever it passes gets its iron feathers, once each.
const PACE := 15.0            ## as fast as that,
const LONGEST_FLIGHT := 15.0  ## and faster if all roads together would take it longer than that
const WALKS := 2.6            ## so far to each side of the road its feathers fall (goblins cut corners),
const FLIES := 6.0            ## and so far it rakes the air round it
const STAY := 0.55            ## so much of his way an enemy is thought to last: for the forecast of the crowd
var flown := 0                ## flights of tonight
var flying := false
var wakes := []               ## for each flight: [the second the road should be fullest, how much its feathers could take from them then]
var last := 0.0               ## when the last of them comes out of the gate
var look_at_ := 0.0           ## it opens an eye four times a second, no more
var rain := []                ## feathers in the air: [enemy, seconds left, damage]
var pts := PackedVector2Array()          ## its way,
var back_home := PackedByteArray()          ## and which pieces of it lead home
var k := 0
var at := Vector2.ZERO
var pace := PACE
var full := 0.0               ## what a feather of this flight does: the second one of a night is weaker (Early Bird)
var since := 0.0
var had := {}                 ## who has had his feathers,
var twice := {}               ## and who has had those of the way home too (Loose Quills)
var pecked := false           ## Iron Beak: only one on each flight
var bird: Node3D
func placed(new: bool) -> void:
	if new: pick = 1          # nobody buys it to let it sleep
	rest_()
func dusk() -> void: rest_(); flown = 0; wakes = []; look_at_ = 0.0
func dawn() -> void: rest_()
func gone() -> void: rest_()
func price() -> int: return maxi(1, int(num("toll")) - int(Skills.number(g, "thrift", 0.0)))
func options() -> Array: return ["Let it sleep tonight", "It flies tonight: %d health" % price()]
func wise() -> int: return int(g.hp - price() >= 45.0)
func says() -> Array:
	if g.state == g.NIGHT: return [["Tonight", "in the air" if flying else "sleeps" if not paid else "waits for a crowd" if flown < int(num("flights")) else "has flown"]]
	return [["Last flight", "%d struck" % int(memory.last)]] if memory.get("last", 0) else []

# ------------------------------------------------------------------ when does it wake
func takes(hp: float) -> float: return minf(hp, t.dmg())
func crowd() -> float: return g.foes.reduce(func(a, f): return a + (0.0 if f.dead else takes(f.hp)), 0.0)
## It knows who is to come tonight, as the player does. So it reckons when most of them will be on the road together; with two flights each has its own half of the night.
func plan() -> void:
	var l := []; var long := {}; var all_ := 0.0; last = 0.0
	for q: Array in g.queue:
		var d: Dictionary = Data.FOES[q[1]]; var w := [q[1], q[2]]; if not long.has(w): long[w] = STAY * g.way(q[2], d.climb, d.get("float", false)).size() * 1.732 / d.speed
		var n := takes(d.hp * g.tough() * (float(q[3]) if q.size() > 3 else 1.0)); l.append([float(q[0]), n, long[w]]); all_ += n; last = maxf(last, q[0])
	var flights := maxi(1, int(num("flights"))); var gone_ := 0.0; var part := 0; wakes = range(flights).map(func(_i): return [last, 0.0])
	for x: Array in l:
		part = mini(int(gone_ / maxf(all_, 1.0) * flights), flights - 1); gone_ += x[1]; var now: float = x[0] + 1.5; var n := 0.0
		for y: Array in l: if y[0] <= now and y[0] + y[2] >= now: n += y[1]
		if n > wakes[part][1]: wakes[part] = [now, n]
func ready() -> bool:
	t.target = null; if not paid or flying or flown >= int(num("flights")) or g.night_t < look_at_: return false
	look_at_ = g.night_t + 0.25; if wakes.is_empty(): plan()
	var n := crowd(); if n <= 0.0: return false
	if g.queue.is_empty() and g.night_t > last + 2.0: return true          # nobody else is to come: now or never
	var w: Array = wakes[flown]; if n >= w[1] * 1.15 or g.night_t >= w[0] and n >= w[1] * 0.5: return true
	var harm := 0.0; for f: Foe in g.foes: if not f.dead and f.progress() < 6.0: harm += f.d.hit
	return harm >= 14.0 and n >= w[1] * 0.3          # the castle is in danger

# ------------------------------------------------------------------ the flight
func fires(_f: Foe) -> void:
	flown += 1; flying = true; full = t.dmg() * (1.0 if flown < 2 else num("second")); since = 0.0; had.clear(); twice.clear(); rain.clear(); route(); var from := Vector2(t.position.x, t.position.z); at = from; pecked = num("beak") <= 0.0
	for f: Foe in all_in_reach(): rain.append([f, 0.15 + from.distance_to(Vector2(f.at.x, f.at.z)) / 16.0, full])          # and again when it passes him: twice in its own line
	if seen(): lift_off()
## Over its own line to the castle's gate; out along every road somebody is on, the fullest first; home by the other way where the road parts, else as the crow flies.
func route() -> void:
	pts.clear(); back_home.clear(); k = 0; var nest := Vector2(t.position.x, t.position.z); go([nest, nest + t.front() * 1.732 * (t.base_range() + 0.5)], false); var gates := {}
	for f: Foe in g.foes: if not f.dead: gates[f.from] = gates.get(f.from, 0.0) + takes(f.hp)
	var l := gates.keys(); l.sort_custom(func(a, b): return gates[a] > gates[b] or gates[a] == gates[b] and a < b)
	for i: int in l:
		var out_ := soft(g.way(i)); var home_: Array = out_; var other := false; if g.run and g.run.parts(i): home_ = soft(g.way(i, 1, false, 1)); other = home_ != out_
		var o := out_.duplicate(); o.reverse(); go(o, false); if other or num("again") > 0.0: go(home_, true); continue
		var a: Vector2 = out_[0]; var b := Hex.centre(g.w.land.castle); go([a, Geometry2D.get_closest_point_to_segment(nest, a, b) if i == l[-1] else b], true)
	go([nest], true); var far := 0.0; for i in pts.size() - 1: far += pts[i].distance_to(pts[i + 1])
	pace = maxf(PACE, far / LONGEST_FLIGHT)
func go(l: Array, home_: bool) -> void: for p: Vector2 in l: pts.append(p); back_home.append(int(home_))
## The middles of these hexagons, without their corners.
static func soft(p: Array) -> Array:
	var l := p.map(Hex.centre); for n in 2: l = range(l.size()).map(func(i): return (l[maxi(i - 1, 0)] + l[i] + l[mini(i + 1, l.size() - 1)]) / 3.0)
	return l
func step(dt: float) -> void:
	for x: Array in rain.duplicate():
		x[1] -= dt; if x[1] > 0.0: continue
		rain.erase(x); var v: Variant = x[0]; if is_instance_valid(v) and not v.dead and v in g.foes: lands(v, x[2])
	if not flying: return
	since += dt; if since < 0.35: return          # it beats its wings twice first
	var way_ := pace * dt; var steps := ceili(way_ / 1.2)
	for i in steps:
		fly(way_ / steps); over(); if k >= pts.size() - 1: break
	if seen(): show_(dt)
	if k >= pts.size() - 1: land()
func fly(n: float) -> void:
	while n > 0.0 and k < pts.size() - 1:
		var d := at.distance_to(pts[k + 1]); if d > n: at = at.move_toward(pts[k + 1], n); return
		n -= d; at = pts[k + 1]; k += 1
func over() -> void:
	var home_ := back_home[mini(k + 1, back_home.size() - 1)] == 1 and num("again") > 0.0
	for f: Foe in g.foes:
		if f.dead or had.has(f) and (not home_ or twice.has(f)): continue
		var far := FLIES if f.air else WALKS; if absf(f.at.x - at.x) > far or absf(f.at.z - at.y) > far or Vector2(f.at.x, f.at.z).distance_to(at) > far: continue
		if had.has(f): twice[f] = true; rain.append([f, 0.3, full * num("again")])
		else: had[f] = true; rain.append([f, 0.3, full])
		if seen(): throw(f)
	if pecked: return
	var f := Deed.strongest(g.foes.filter(func(x): return not x.dead)); if f and Vector2(f.at.x, f.at.z).distance_to(at) < (FLIES if f.air else WALKS): peck(f)
func lands(f: Foe, n: float) -> void:
	if num("beak") > 0.0: Deed.crack(f, 4.0)
	strike(f, n); if num("shadow") > 0.0 and not f.dead: Deed.slow(f, 1.0 - num("shadow"), 5.0)
	if seen(): g.fx.chips(f.chest(), Color("c4cbdc"), 5); g.fx.sparks(f.chest(), Color("cdb8ff"), 4, 3.0, 0.16)
## Iron Beak: it stoops on the strongest; and every feather breaks armor.
func peck(f: Foe) -> void:
	pecked = true; Deed.crack(f, 5.0); strike(f, full * num("beak"))
	if seen(): g.fx.flash(f.chest(), Color(0.9, 0.85, 1.0), 2.4, 0.2); g.fx.sparks(f.chest(), Color("e6e0ff"), 16, 5.0, 0.26); g.fx.label(f.chest() + Vector3(0, 0.9, 0), "Pecked!", Color("dccbff"), 40); g.sfx.play("clank", -6, 0.7); g.fx.shake = maxf(g.fx.shake, 0.08)
func land() -> void:
	flying = false; memory.last = had.size(); if not seen(): return
	if is_instance_valid(bird): bird.queue_free()
	shows(true); clip("land"); g.fx.dust(t.position, 14, 0.5); g.sfx.play("clank", -12, 0.6); g.fx.label(t.position + Vector3(0, t.tall + 0.6, 0), "%d struck" % had.size(), Color("dccbff"), 40)
func rest_() -> void:
	flying = false; rain.clear(); if is_instance_valid(bird): bird.queue_free()
	shows(true)

# ------------------------------------------------------------------ what one sees
static var there := {}
static func model(n: String) -> Node3D:
	if not there.has(n): there[n] = ResourceLoader.exists("res://assets/towers/proj_%s.glb" % n)
	return Models.make("towers", "proj_" + n) if there[n] else null
func shows(yes: bool) -> void: if t.model and seen(): var n := t.model.find_child("Bird", true, false) as Node3D; if n: n.visible = yes
## Its long flight has two movements of its own: "leave" and "land". Until a model has them "fire" does.
func clip(n: String, from := 0.0) -> void:
	for a: AnimationPlayer in t.aps: if a.has_animation(n): a.stop(); a.play(n); a.seek(from, true); if a.has_animation("idle"): a.queue("idle")
var look := Vector2(0, -1)
var high := 0.0
var tilt := 0.0
var dropped := 0.0            ## the way since the last loose feather
var shadow: MeshInstance3D
var wake := []
func lift_off() -> void:
	clip("leave", t.d.get("wind", 0.0)); g.sfx.play("roar", -7, 1.55); g.sfx.play("whirl", -8, 0.5); g.fx.dust(t.position, 20, 0.6); g.fx.shake = maxf(g.fx.shake, 0.08); g.fx.label(t.position + Vector3(0, t.tall + 0.7, 0), "It wakes!", Color("dccbff"), 44)
	if is_instance_valid(bird): bird.queue_free()
	bird = model("old_raven"); if bird:
		for a: AnimationPlayer in bird.find_children("*", "AnimationPlayer", true, false): if a.has_animation("idle"): a.play("idle")
	else:          # no model yet: a dark kite
		bird = Node3D.new(); for q: Array in [[Vector3(3.6, 0.9, 0.14), Vector3(0, 0, 0.1)], [Vector3(0.8, 2.6, 0.4), Vector3.ZERO]]: var m := MeshInstance3D.new(); var z := PrismMesh.new(); z.size = q[0]; m.mesh = z; m.rotation.x = -PI / 2.0; m.position = q[1]; m.material_override = g.fx.matte(Color("2b2540")); bird.add_child(m)
	bird.top_level = true; bird.visible = false; t.add_child(bird); high = t.eye().y; look = t.front(); dropped = 0.0; wake = []; shadow = g.fx.shade(bird, t.position)
## High over the road, sinking to its nest at the end; it leans into the bends.
func show_(dt: float) -> void:
	if not is_instance_valid(bird): return
	if not bird.visible: bird.visible = true; shows(false)
	var to := pts[mini(k + 2, pts.size() - 1)] - at; if to.length() < 0.5: to = look
	var was := look; look = look.slerp(to.normalized(), 1.0 - exp(-dt * 13.0)) if look.dot(to.normalized()) > -0.95 else look.rotated(dt * 18.0); tilt = lerpf(tilt, clampf(was.angle_to(look) / maxf(dt, 0.001) * 0.09, -0.8, 0.8), 1.0 - exp(-dt * 9.0))
	var under := ground_(at); var near_ := at.distance_to(pts[-1]); high = lerpf(high, t.eye().y if k >= pts.size() - 2 and near_ < 9.0 else maxf(under, maxf(ground_(at + look * 3.0), ground_(at + look * 6.0))) + 3.6, 1.0 - exp(-dt * 3.2)); high = maxf(high, under + 1.0)
	var p := Vector3(at.x, high, at.y); bird.global_transform = Transform3D(Basis(Vector3.UP, Hex.yaw(look)) * Basis(Vector3.BACK, -tilt), p); shadow.global_transform = Transform3D(Basis(Vector3.RIGHT, -PI / 2).scaled(Vector3.ONE * (3.4 if num("shadow") > 0.0 else 2.4)), Vector3(at.x, under + 0.12, at.y))
	var tips := [-1.0, 1.0].map(func(q): return p + bird.global_basis.x * 2.4 * q + Vector3(0, 0.2, 0))
	if wake.is_empty() or p.distance_to((wake[-1][0] + wake[-1][1]) / 2.0) > 1.6: wake.append(tips); if wake.size() > 4: wake.pop_front()
	if wake.size() == 4 and wake[-1] == tips: for i in 2: g.fx.streak(wake.map(func(q): return q[i]), Color(0.70, 0.56, 1.0, 0.5), 0.15, 0.03, 0.7)          # two violet ribbons behind its wings, or the dark bird is lost over the dark land
	dropped += pace * dt; if dropped < 2.4 or k >= pts.size() - 2: return
	dropped = 0.0; var side := Vector2(-look.y, look.x) * sin(k * 2.4) * 1.2; var q := at + side + look * 1.5; loose(p, Vector3(q.x, ground_(q) + 0.12, q.y), true); g.sfx.play("volley", -15, 0.8)
func ground_(p: Vector2) -> float: return Flight.ground(g, Hex.at(p.x, p.y))
func throw(f: Foe) -> void: if is_instance_valid(bird): loose(bird.global_position if bird.visible else t.eye(), f.chest(), false)
## One iron feather comes down. sticks: it stays in the road for a moment.
func loose(from: Vector3, to: Vector3, sticks: bool) -> void:
	g.fx.streak([from, from.lerp(to, 0.5), to], Color(0.80, 0.76, 0.96, 0.7), 0.07, 0.24, 0.16); var n := model("iron_feather"); if n == null or from.distance_to(to) < 0.4: if n: n.free()
	if n == null or not is_instance_valid(n): return
	n.top_level = true; t.add_child(n); n.look_at_from_position(from, to, Vector3.RIGHT if absf((to - from).normalized().y) > 0.98 else Vector3.UP); var w := n.create_tween(); w.tween_property(n, "position", to, 0.26); w.tween_callback(func(): if sticks: g.fx.stick(n) else: n.queue_free())
