extends Deed
## Watch Post: strikes nobody. Whoever hides and comes into its reach is seen by every tower, as long as he is there and a little longer. That it sees at all is "can": ["sight"] in its row; here is what comes after.
var beat := 0.0
var told := {}                ## whom he has pointed at tonight
var far: Foe                  ## whom the owl has found, outside its reach
func dusk() -> void: beat = 0.0; told.clear(); far = null
func hiding() -> Array: return all_in_reach().filter(func(f: Foe): return f.sneaks)
func step(dt: float) -> void:
	beat -= dt; if beat > 0.0: return
	beat = 0.25
	for f: Foe in hiding(): Deed.reveal(f, num("after")); if num("mark") > 0.0: Deed.mark(f, 1.0 + num("mark"), maxf(num("after"), 0.6))
	if num("owl") <= 0.0: return
	if far == null or not is_instance_valid(far) or far.dead or t.cells.has(far.cell):          # the next one: whoever hides and is nearest to the castle
		far = null; for f: Foe in g.foes: if f.sneaks and not f.dead and not t.cells.has(f.cell) and (far == null or f.progress() < far.progress()): far = f
	if far: Deed.reveal(far, 0.6); if num("mark") > 0.0: Deed.mark(far, 1.0 + num("mark"), 0.6)
## He leans out and shouts only when somebody new has crept into his reach.
func ready() -> bool:
	t.target = null; for f: Foe in hiding(): if not told.has(f.get_instance_id()): t.target = f; break
	return t.target != null
func fires(f: Foe) -> void:
	if f == null: return
	told[f.get_instance_id()] = true; if not seen(): return
	g.fx.ring(f.position, Color(1.0, 0.9, 0.55), 1.2, 0.5); g.fx.label(t.position + Vector3(0, t.tall + 0.4, 0), "There!", Color("ffe9a8"), 34); g.sfx.play("rune", -12, 1.4)
