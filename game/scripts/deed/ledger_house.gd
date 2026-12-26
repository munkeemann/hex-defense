extends Deed
## Ledger House: the clerk writes down the strongest in reach. As long as that one lives, wherever he goes, the interest eats a share of his health (Blows.gnaw), and all towers hurt him a little more; his death pays silver. Then the pause runs, and the next name is written.
const LATE := 0.40            ## Late Fees grow to so much at most
const BEAT := 0.25
var book := []                ## [enemy, seconds in debt, does his death pay, at the gate, his hexagon]
var beat := 0.0
var near := []                ## the towers side by side with it, tonight
func dusk() -> void: book.clear(); beat = 0.0; near = friends(true)
func owes(f: Foe) -> bool: return book.any(func(x): return is_instance_valid(x[0]) and x[0] == f)
func new_name(f: Foe) -> bool: return not f.dead and not f.hidden and not f.has_meta("debt")          # nobody stands in two books
func ready() -> bool:
	t.target = null; if book.reduce(func(a, x): return a + int(x[2]), 0) >= t.many(): return false          # an heir takes nobody's place
	t.target = Deed.strongest(g.near(t.cells).filter(func(f: Foe) -> bool: return new_name(f))); return t.target != null          # also who flies: a name is all he needs
func fires(f: Foe) -> void:
	if f and new_name(f): write(f, true)
	else: t.cool = minf(t.cool, 0.5)
func write(f: Foe, pays: bool) -> void:
	book.append([f, 0.0, pays, false, f.cell]); f.set_meta("debt", true); press(book[-1]); if not seen(): return
	post(f, t.eye()); g.fx.label(f.chest() + Vector3(0, f.size * 0.6 + 0.4, 0), "In debt" if pays else "Inherits", Color("d8c4ff"), 34); g.sfx.play("rune", -12, 0.8)
## The bill flies to him and then hangs over his head as long as he owes: so one sees whom to strike.
func post(f: Foe, from: Vector3) -> void:
	if not Toll.is_there("towers", "proj_debt"): g.fx.streak([from, from.lerp(f.chest(), 0.5) + Vector3(0, 1.4, 0), f.chest()], Color(0.72, 0.52, 1.0, 0.9), 0.2, 0.35, 0.3); return
	var n := Models.make("towers", "proj_debt"); n.name = "Debt"; f.add_child(n); n.global_position = from; var w := n.create_tween(); var over := Vector3(0, f.size * 1.18 + 1.05, 0)
	w.tween_method(func(k: float): n.global_position = from.lerp(f.global_position + over, k) + Vector3(0, sin(k * PI) * 1.2, 0); n.rotation.y = k * TAU, 0.0, 1.0, 0.5)
	w.tween_callback(func(): n.position = over; n.scale = Vector3.ONE * 1.25; g.fx.sparks(n.global_position, Color(0.72, 0.52, 1.0), 6, 2.0, 0.16)); w.tween_property(n, "rotation:y", 40.0 * TAU, 160.0).as_relative()
func paid_off(f: Foe) -> void: var n := f.get_node_or_null("Debt"); if n: n.queue_free()
func press(x: Array) -> void:
	Blows.gnaw(x[0], t, t.gnaw()); Deed.mark(x[0], 1.0 + num("more") + minf(LATE, num("late") * x[1]), BEAT * 2.5); if num("slows") > 0.0: Deed.slow(x[0], 0.75, 0.6); Deed.crack(x[0], 0.6)
func step(dt: float) -> void:
	beat -= dt; var due := beat <= 0.0; if due: beat = BEAT
	for x: Array in book.duplicate():
		x[1] += dt; var here := is_instance_valid(x[0])
		if here and not x[0].dead:
			x[3] = x[0].at_gate; x[4] = x[0].cell; point(x[0]); if due: press(x)
			continue
		book.erase(x); if here: paid_off(x[0])
		if x[0].hp <= 0.0 if here else not x[3]: settle(x)
## The towers side by side with it read along: whoever of them draws back takes a debtor in his reach before all others. So the Trebuchet's rare stone falls on him.
func point(f: Foe) -> void:
	for y: Tower in near: if is_instance_valid(y) and y.wind >= 0.0 and y.target != f and y.cells.has(f.cell) and Traits.may(y, f) and not owes_(y.target): y.target = f
func owes_(f: Variant) -> bool: return is_instance_valid(f) and owes(f)
## He is dead, not at the castle: that pays, and Heirs Pay finds the nearest one. An heir's debt brings no silver and takes nobody's place in the book.
func settle(x: Array) -> void:
	var at: Vector3 = (g.w.pos(x[4]) if g.w.h.has(x[4]) else Vector3(Hex.centre(x[4]).x, 0.0, Hex.centre(x[4]).y)) + Vector3(0, 1.4, 0); if x[2]: give("silver", roundi(num("pays")), at); if seen(): g.sfx.play("gold", -11, 1.25)
	if num("heirs") <= 0.0: return
	var o: Foe = null; for f: Foe in g.foes: if new_name(f) and Hex.dist(f.cell, x[4]) <= 3 and (o == null or Hex.dist(f.cell, x[4]) < Hex.dist(o.cell, x[4])): o = f
	if o: write(o, false)
func says() -> Array: return [["In the book", ", ".join(book.filter(func(x): return is_instance_valid(x[0])).map(func(x): return x[0].d.name)) if book else "nobody"]] if g.state == g.NIGHT else []
