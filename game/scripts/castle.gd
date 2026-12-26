class_name Castle
## The seat of each commander, and the house of an ally: both grow. A model that grows has its parts under nodes named R<from>_<to>: such a part stands while from <= rank <= to (night/CASTLES: R1_4 always, R1_1 only at first, R3_4 from the third on). A model without such parts looks the same at every rank.
const DRAWN := Vector3(1.06, 1.15, 1.06)          ## the commander's own is drawn so much larger than it was made (Tower.drawn: the same strip at its rim)
const RISE := 0.55            ## seconds a new part takes to come up,
const APART := 0.09           ## and so long after the one before it: all of them stand within about a second
static func is_there(n: String) -> bool: return ResourceLoader.exists("res://assets/towers/%s.glb" % n)
static func make(who: String) -> Node3D:
	if who == "tollkeeper": return Toll.castle()
	if who == "admiral": return Tide.castle()
	if who == "druid": return Grove.castle()
	if is_there("castle_" + who): return Models.make("towers", "castle_" + who)
	var o := Models.make("towers", "castle"); if who == "thane": Thane.redden(o)
	return o
## What stands there for a house whose model is not made yet: the commander's castle in small, a little larger with each level.
static func small(who: String) -> Node3D:
	var all := Node3D.new(); var c := make(who); c.name = "StandIn"; all.add_child(c); dress(all, 1); return all
static func parts(n: Node) -> Array: return n.find_children("R?_?*", "Node3D", true, false).filter(func(q): return String(q.name)[1].is_valid_int() and String(q.name)[3].is_valid_int())
static func stands(q: Node, rank: int) -> bool: var s := String(q.name); return int(s[1]) <= rank and rank <= int(s[3])
## As it looks at this rank, at once.
static func dress(n: Node3D, rank: int) -> void:
	if n.has_meta("rising"):
		var t: Tween = n.get_meta("rising"); n.remove_meta("rising"); if t and t.is_valid(): t.kill()
	for q: Node3D in parts(n): q.visible = stands(q, rank); if q.has_meta("own"): q.transform = q.get_meta("own")
	var s := n.get_node_or_null("StandIn") as Node3D; if s: s.scale = Vector3.ONE * (0.38 + 0.045 * rank)
## From one rank to the next: what goes sinks into its dust, what is new rises out of it, one part after the other. It is only a picture, nothing waits for it.
static func rise(n: Node3D, from: int, to: int) -> void:
	dress(n, from); var t := n.create_tween().set_parallel(); n.set_meta("rising", t); var i := 0
	for q: Node3D in parts(n):
		if stands(q, from) == stands(q, to): continue
		if not q.has_meta("own"): q.set_meta("own", q.transform)
		var own: Transform3D = q.get_meta("own")
		if stands(q, from): t.tween_property(q, "scale", own.basis.get_scale() * Vector3(1.0, 0.02, 1.0), 0.28).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); t.tween_property(q, "visible", false, 0.0).set_delay(0.28); continue
		q.scale = own.basis.get_scale() * Vector3(0.9, 0.02, 0.9); var wait := 0.12 + APART * mini(i, 4); i += 1; t.tween_property(q, "visible", true, 0.0).set_delay(wait)
		t.tween_property(q, "scale", own.basis.get_scale(), RISE).set_delay(wait).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	var s := n.get_node_or_null("StandIn") as Node3D; if s: t.tween_property(s, "scale", Vector3.ONE * (0.38 + 0.045 * to), 0.6).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.chain().tween_callback(dress.bind(n, to))
## How high it rises above the foot of n at this rank: only what stands counts, or one would click on the air over a small house.
static func tall(n: Node3D, of: Node3D, rank: int) -> float:
	var me := n.global_transform.affine_inverse(); var out := 0.0; var gone := parts(of).filter(func(q): return not stands(q, rank))
	for m: MeshInstance3D in of.find_children("*", "MeshInstance3D", true, false): if not gone.any(func(q): return q.is_ancestor_of(m) or q == m): out = maxf(out, (me * m.global_transform * m.get_aabb()).end.y)
	return out
## Its small picture at this rank, or the nearest there is to it.
static func pic(who: String, rank: int) -> String:
	for s: String in ["chip_castle_%s_%d" % [who, rank], "chip_castle_" + who]: if Nine.pic(s): return s
	return "chip_castle"
