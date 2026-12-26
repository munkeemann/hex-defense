extends Deed
## Burial Cart: whoever falls in its reach is loaded, tonight's load is paid at dawn: a silver and some gold for every few of them, more for a troll. It has room for so many silver a night and no more, so late crowds do not make it a mint.
var load_ := 0                ## how many lie on it tonight (some count twice)
var laid := 0
var extra := 0                ## for trolls and their size
func dusk() -> void: load_ = 0; laid = 0; extra = 0
func most() -> int: return roundi(num("most"))
func due() -> int: return mini(most(), load_ / maxi(1, roundi(num("per"))) + extra)
func fell(f: Foe, _by: Tower) -> void:
	if f.kind == "skeleton" or f.has_meta("carted") or due() >= most() and num("planks") <= 0.0: return          # he has been buried before, or lies on another cart; or this one is full
	f.set_meta("carted", true)
	var was := due(); laid += 1; load_ += 1 + int(laid <= roundi(num("twice"))) + int(num("boots") > 0.0 and f.size >= 0.9); if f.size >= 1.5: extra += roundi(num("big"))
	if not seen(): return
	g.fx.streak([f.chest(), f.chest().lerp(t.eye(), 0.5) + Vector3(0, 0.9, 0), t.eye()], Color(0.78, 0.66, 1.0, 0.8), 0.16, 0.3, 0.3)
	if due() > was: play("fire"); g.fx.sparks(t.eye(), Color("dfe3f4"), 8, 2.6, 0.2); g.sfx.play("gold", -17, 1.3)
## In the morning it rolls out for them and comes back with the coins (the clip "roll" walks on the spot, the node Cart goes along the poles).
func dawn() -> void:
	if not seen() or laid == 0 or not t.model: return
	var c := t.model.find_child("Cart", true, false) as Node3D; if c == null: return
	var home := c.position; var a := deg_to_rad(30.0 * t.d.get("front", 4)); play("roll"); var w := c.create_tween()
	w.tween_property(c, "position", home + Vector3(sin(a), 0.0, -cos(a)) * 1.3, 1.1).set_trans(Tween.TRANS_SINE); w.tween_interval(0.5); w.tween_property(c, "position", home, 1.2).set_trans(Tween.TRANS_SINE); w.tween_callback(func(): t.play("fire"))
func brings() -> Dictionary: return {"silver": due(), "gold": due() * roundi(num("coin")), "wood": int(laid * num("planks"))}
func says() -> Array: return [["Silver tonight", "%d of %d" % [due(), most()]], ["Gold tonight", "%d" % (due() * roundi(num("coin")))]] + ([["Loaded", "%d" % laid]] if laid else [])
