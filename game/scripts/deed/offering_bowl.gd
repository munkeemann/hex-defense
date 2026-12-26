extends Deed
## Offering Bowl: castle health at dusk, a bowl full of coins at dawn. Its switch says how much; what the night costs has nothing to do with it, only the Money Back contract asks for that.
var times := 0                ## tonight's offering: once or twice
var lost := 0.0               ## to enemies, tonight
var shown := false
func each() -> int: return maxi(1, int(num("toll")) - int(Skills.number(g, "thrift", 0.0)))
func most() -> int: return 2 if num("second") > 0.0 else 1
func toll() -> int: return each() * mini(pick, most())
func options() -> Array: return ["Pay nothing tonight", "Pay %d health tonight" % each()] + (["Pay %d health tonight" % (each() * 2)] if most() > 1 else [])
func wise() -> int: return 0 if g.res.get("silver", 0) > 70 else 2 if most() > 1 and g.hp - each() * 2 >= 75.0 else int(g.hp - each() >= 65.0)
func placed(new: bool) -> void: if new: pick = 1          # who builds it wants the coins
func dusk() -> void: times = mini(pick, most()); lost = 0.0; shown = false; sink(false)
func bled(n: float, f: Foe) -> void: if f: lost += n
func full() -> int: return roundi(num("silver"))
func clerk() -> int: return g.slain / 10 if num("clerk") > 0.0 else 0
func step(_dt: float) -> void:
	if shown: return
	shown = true; if not paid or not seen(): return
	play("fire"); g.fx.sparks(t.eye(), Color(1.0, 0.35, 0.4), 16, 3.0, 0.24); g.fx.flash(t.eye(), Color(0.85, 0.75, 1.0), 1.6, 0.4); g.sfx.play("rune", -10, 0.7); sink(true)
func dawn() -> void:
	if paid and num("back") > 0.0 and lost <= 0.0:
		var n := ceili(each() * times * num("back")); g.hp = minf(Data.CASTLE_HP, g.hp + n); if seen(): g.fx.label(g.castle.position + Vector3(0, 4.0, 0), "+%d" % n, Color("a8f0b0"), 44)
	if paid and seen(): sink(false); play("fire"); g.fx.sparks(t.eye(), Color("dfe3f4"), 22, 3.4, 0.24); g.sfx.play("gold", -10, 1.2)
func brings() -> Dictionary: return {"silver": (full() * times if paid else 0) + clerk(), "gold": roundi(num("gold")) * times if paid else 0}
func says() -> Array: return ([["Offered", "%d health for %d silver, %d gold" % [toll(), full() * mini(pick, most()), roundi(num("gold")) * mini(pick, most())]]] if pick > 0 and g.state == g.BUILD else []) + ([["The clerk", "%d silver" % clerk()]] if num("clerk") > 0.0 and g.state == g.NIGHT else [])
## By night the hoard lies low in the bowl, by morning it is back at the brim.
func sink(low: bool) -> void:
	if not seen() or not t.model: return
	var h := t.model.find_child("Hoard", true, false) as Node3D; if h == null: return
	if not h.has_meta("rest"): h.set_meta("rest", h.position.y)
	h.create_tween().tween_property(h, "position:y", h.get_meta("rest") - (0.16 if low else 0.0), 0.8).set_delay(1.7 if low else 0.0)
