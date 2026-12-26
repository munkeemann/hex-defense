extends Deed
## Grave Lantern: as long as it burns, every tower sees who hides in its light. Its oil is castle health, paid at dusk, but only if somebody hides tonight; without it the lantern stays dark all night and sees nobody.
var beat := 0.0
var free := false             ## nobody hides tonight, or Tea Break: it burns for nothing
var begun := false
var told := {}                ## whom it has uncovered tonight
var flame: Node3D
var lamp: OmniLight3D          ## the pale light it throws on the ground by night
## Does anybody hide tonight, as far as the scouts know?
func quiet_night() -> bool: return not g.count(g.day).keys().any(func(k): return Data.FOES.has(k) and "stealth" in Data.traits(k))
func at_ease() -> bool: return num("tea") > 0.0 or quiet_night()
func toll() -> int: return 0 if at_ease() else super()
func options() -> Array: return ["Dark tonight", "Burns for free tonight" if at_ease() else "Burn %d health tonight" % maxi(1, int(num("toll")) - int(Skills.number(g, "thrift", 0.0)))]
func wise() -> int: return int(at_ease() or super() > 0)
func says() -> Array: dress(); return []          # the switch redraws the panel: the flame goes on and off with it
func placed(new: bool) -> void:
	if new: pick = 1          # who builds it wants light
	dress()
func dusk() -> void: beat = 0.0; told.clear(); begun = false; free = pick > 0 and at_ease()
func dawn() -> void: t.aim_cells(g.w); dress.call_deferred()          # by day its card says again what it can
func lit() -> bool: return paid or free
func sees() -> bool: return lit()
func in_light() -> Array: return g.near(t.cells).filter(func(f: Foe) -> bool: return not f.dead)
func step(dt: float) -> void:
	if not begun: begun = true; dress(); if lit() and seen(): t.play("fire"); g.fx.flash(t.eye(), Color("8fe6ff"), 2.6, 0.5); g.fx.wave(t, t.position, Color(0.56, 0.9, 1.0, 0.42), 9.0, 1.75 * (t.base_range() + 1.0), 2.4, 0.25, 0.7); g.sfx.play("rune", -12, 0.7)
	if not lit(): t.knows.erase("sight"); return
	beat -= dt; if beat > 0.0: return
	beat = 0.25
	for f: Foe in in_light():
		Deed.reveal(f, num("after")); if num("slows") > 0.0: Deed.slow(f, 1.0 - num("slows"), 0.5)
		if num("mark") > 0.0: Deed.mark(f, 1.0 + num("mark"), 0.6)
## He lifts the pole whenever somebody new has crept into the light.
func ready() -> bool:
	t.target = null; if lit(): for f: Foe in in_light(): if f.sneaks and not told.has(f.get_instance_id()): t.target = f; break
	return t.target != null
func fires(f: Foe) -> void:
	if f == null: return
	var first := told.is_empty(); told[f.get_instance_id()] = true; if not seen(): return
	g.fx.flash(t.eye(), Color("8fe6ff"), 1.8, 0.3); g.fx.ring(f.position, Color(0.56, 0.9, 1.0), 1.2, 0.5); if first: g.fx.label(t.position + Vector3(0, t.top + 0.4, 0), "Found you", Color("b8f0ff"), 32)          # he says it once a night
	g.sfx.play("rune", -13, 0.95)
## Its flame burns by day if it will burn tonight.
func dress() -> void:
	if not seen() or not t.model: return
	if not is_instance_valid(flame): flame = t.model.find_child("Flame", true, false) as Node3D
	var on: bool = pick > 0 if g.state == g.BUILD else lit(); if flame: flame.visible = on
	if not is_instance_valid(lamp): lamp = OmniLight3D.new(); lamp.light_color = Color("8fe6ff"); lamp.light_energy = 2.6; lamp.omni_range = 5.5; lamp.omni_attenuation = 1.2; lamp.light_specular = 0.2; lamp.light_cull_mask = 0xFFFFF & ~2; t.add_child(lamp); lamp.position = Vector3(0, 1.9, 0)
	lamp.visible = on and g.state != g.BUILD
