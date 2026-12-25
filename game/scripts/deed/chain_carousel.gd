extends Deed
## Chain Carousel: four stone balls on chains go round and round as long as somebody is near. Every pause (cd) one ball comes past: whoever walks right beside its ground gets every one, whoever is a hexagon farther out only every second.
const WARM := 12              ## so many blows in a row until Wild Spin is at its fastest
var nr := 0                   ## balls that have come past tonight,
var run := 0                  ## and in a row, without a rest
var idle := 9.0               ## seconds since the last
var pace := 0.0               ## how fast it turns now, for the eye
var angle := 0.0
var spin: Node3D
func dusk() -> void: nr = 0; run = 0; idle = 9.0
## The night is over: it runs out on the next half turn, its arms over their hexagons.
func dawn() -> void:
	if seen() and is_instance_valid(spin): var w := t.create_tween(); w.tween_property(spin, "rotation:y", -(angle + PI - fposmod(angle, PI)), 1.6).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	angle = 0.0; pace = 0.0; run = 0
func close(f: Foe) -> bool: return t.foot.any(func(v): return Hex.dist(v, f.cell) <= 1)
func ready() -> bool:
	t.target = t.nearest(g); if t.target and run > 0 and seen(): stay_out.call_deferred()
	return t.target != null
func fires(_f: Foe) -> void:
	nr += 1; run += 1; idle = 0.0; var some := false
	for f: Foe in all_in_reach():
		var near := close(f); if not near and nr % 2: continue
		strike(f); some = true; if not seen(): continue
		var away := Vector2(f.at.x - t.position.x, f.at.z - t.position.z).normalized(); g.fx.jolt(f, Vector2(-away.y, away.x) + away * 0.5, 0.22 if near else 0.12, 0.55, 0.3); g.fx.chips(f.chest(), Color("b9ab92"), 4); g.fx.sparks(f.chest(), Color(1, 0.95, 0.8), 3, 2.6, 0.15)
	if num("wild") > 0.0: t.cool -= t.wait() * (1.0 - 1.0 / (1.0 + num("wild") * minf(1.0, float(run) / WARM)))
	if seen(): g.sfx.play("whirl", -17, 0.75); if some: g.sfx.play("hit", -11, 0.7); g.sfx.play("clank", -20, 0.7)
func step(dt: float) -> void:
	idle += dt; if idle > 2.0 + t.wait(): run = 0
	if seen(): turn_(dt)
## The part Spin of its model goes round, a quarter turn for each ball. With nobody near it runs out and comes to rest on a half turn, its arms over their hexagons again. Behind each ball a bright arc.
const ARMS := [30.0, 90.0, 210.0, 270.0]          ## where they lie at rest, clockwise from north
const FLIES := 2.2            ## how far from the hub
func turn_(dt: float) -> void:
	var on := idle < t.wait() + 0.6; pace = move_toward(pace, TAU / 4.0 / maxf(t.wait(), 0.1) if on else 0.0, dt * 3.0)
	if not on: pace = 0.0 if fposmod(angle, PI) < 0.001 else maxf(pace, 0.7)
	if pace <= 0.0: return
	if not is_instance_valid(spin): spin = t.model.find_child("Spin", true, false) as Node3D if t.model else null
	var was := int(angle / (PI / 2.0)); var left := PI - fposmod(angle, PI); var more := pace * dt
	if not on and pace < 1.0 and more >= left: more = 0.0; angle = 0.0; pace = 0.0          # there it stays
	angle += more; if spin: spin.rotation.y = -angle
	if pace <= 1.0 or int(angle / (PI / 2.0)) == was: return
	var y := t.eye().y if t.muzzle else t.position.y + 0.9
	for a: float in ARMS:
		var pts := []; for i in 9: var d := Vector2(0, -FLIES).rotated(deg_to_rad(a) + t.side * PI / 3.0 + angle - 0.9 + i * 0.11); pts.append(Vector3(t.position.x + d.x, y, t.position.z + d.y))
		g.fx.streak(pts, Color(1.0, 0.95, 0.82, 0.7), 0.34, 0.14, 0.3)
## Its clip swings the balls out from where they hang. While they are flying it must not begin with them hanging again.
func stay_out() -> void: for a: AnimationPlayer in t.aps: if a.current_animation == "fire" and a.current_animation_position < 0.15: a.seek(0.15, true)
func says() -> Array: return [["Far out", "every 2nd"]]
