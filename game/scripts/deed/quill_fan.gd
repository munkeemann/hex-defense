extends Deed
## Quill Fan: snaps open and strikes everybody in its fan at once. Every snap costs it some of its own quills, and with them goes its damage, down to a third; by the next dusk all have grown back.
var left := 1.0               ## the share of its quills that is still there
const ORDER := [5, 1, 9, 3, 7, 2, 8, 4, 6]          ## in this order the ribs go bald
static var quills := {}       ## is there a model of a flying quill
func placed(_new: bool) -> void: left = 1.0; dress()
func dusk() -> void: left = 1.0; dress()
func dawn() -> void: left = 1.0; dress()
func step(dt: float) -> void:
	if num("grows") > 0.0 and left < 1.0: left = minf(1.0, left + num("grows") * dt); dress()
func worth(_f: Foe, n: float) -> float: return n * left
func fires(_f: Foe) -> void:
	var l := all_in_reach(); if l.is_empty(): return
	if seen(): spray(l)
	for f: Foe in l: strike(f)
	left = maxf(num("least"), left - num("sheds")); dress()
func says() -> Array: return [["Quills left", "%d%%" % roundi(left * 100.0)]] if left < 0.995 else []
func count() -> int: return clampi(ceili(left * 9.0 - 0.01), 3, 9)
## What one sees: a violet flick for everybody it hits, and the quills themselves; the rest go into the empty fan.
func spray(l: Array) -> void:
	var from := t.eye(); var look := t.front(); var far := 1.75 * (t.base_range() + 0.4); var a0 := Vector2(look.x, look.y).angle(); g.sfx.play("volley", -13, 1.45); g.fx.sparks(from, Color("8a6bd0"), 6, 3.0, 0.16)
	for i in count():
		var to: Vector3; var f: Foe = l[i] if i < l.size() else null
		if f: to = f.chest(); g.fx.sparks(to, Color("b48cff"), 5, 2.6, 0.18)
		else: var a := a0 + deg_to_rad(t.arc()) * 0.42 * (i / 4.0 - 1.0); to = from + Vector3(cos(a) * far, -1.2, sin(a) * far)
		g.fx.streak([from, from.lerp(to, 0.5) + Vector3(0, 0.12, 0), to], Color(0.62, 0.48, 0.92, 0.75), 0.05, 0.13, 0.12); fling(from, to, 0.16)
func fling(from: Vector3, to: Vector3, secs: float) -> void:
	if quills.is_empty(): quills.there = ResourceLoader.exists("res://assets/towers/proj_quill.glb")
	if not quills.there or from.distance_to(to) < 0.3: return
	var n: Node3D = Models.make("towers", "proj_quill"); g.add_child(n); n.look_at_from_position(from, to); var w := n.create_tween(); w.tween_property(n, "position", to, secs); w.tween_callback(n.queue_free)
## A quill gone leaves its bare rib.
var shown := -1
func dress() -> void:
	if not seen() or not t.model or shown == count(): return
	shown = count(); for i in 9: var n := t.model.find_child("Quill%d" % ORDER[i], true, false) as Node3D; if n: n.visible = i >= 9 - shown
