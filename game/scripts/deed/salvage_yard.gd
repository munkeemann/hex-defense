extends Deed
## Salvage Yard: whoever falls in its reach leaves his gear, wood and stone in turn. It lies on the heap until morning. Skeletons carry nothing, and of two yards only one gets it.
var haul := {}                ## of this night
var finds := 0.0
var swing := 0.0              ## the helper is still pulling (only for the eye)
func dusk() -> void: haul = {}; finds = 0.0; swing = 0.0; dress()
func placed(_new: bool) -> void: dress()
func step(dt: float) -> void: if swing > 0.0: swing -= dt; if swing <= 0.0: dress()          # the clip has moved the heap
func fell(f: Foe, _by: Tower) -> void:
	if f.d.get("gold", 0) <= 0 or f.woes.has("gear") or finds >= num("holds"): return
	f.woes.gear = true; var great := f.size >= 1.5 or f.tag == "boss"; var n := minf(num("great") if great else 1.0, num("holds") - finds); var k := "wood" if finds_of("stone") >= finds_of("wood") else "stone"
	finds += n; if great: n *= num("hoist")          # the hoist lifts more out of him, the heap grows no faster
	haul[k] = haul.get(k, 0.0) + n * num("find"); if num("coins") > 0.0: haul.gold = haul.get("gold", 0.0) + n * num("coins")
	if not seen(): return
	g.fx.streak([f.chest(), (f.chest() + t.eye()) * 0.5 + Vector3(0, 1.2, 0), t.eye()], Color(1.0, 0.86, 0.5, 1.0), 0.26, 0.35, 0.4); g.fx.label(t.eye() + Vector3(0, 0.3, 0), "+4" if great else "+1", Color("d8dce6"), 40 if great else 28); g.fx.chips(t.eye(), Color("a9b0bd"), 6 if n < 2.0 else 16); g.sfx.play("clank", -17 if n < 2.0 else -11, 1.2 if n < 2.0 else 0.8); dress()
	if swing <= 0.0: swing = 1.9; play("fire")
	if finds >= num("holds"): g.fx.label(t.position + Vector3(0, t.tall + 0.4, 0), "Heap is full", Color("ffd865"), 34)
func finds_of(k: String) -> float: return haul.get(k, 0.0)
func brings() -> Dictionary:
	var o := {}; for k in haul: if roundi(haul[k]) > 0: o[k] = roundi(haul[k])
	return o
func lends() -> Dictionary:
	var l := []; if has("b2"): l.append("+10% damage")
	if has("b3"): l.append("12% faster")
	return {"touch": {"text": ", ".join(l)}} if l else {}
func says() -> Array:
	var o := brings(); return [["Tonight" if g.state == g.NIGHT else "Last night", ", ".join(o.keys().map(func(k): return "%d %s" % [o[k], k]))]] if o else []
## The heap grows with what is on it.
func dress() -> void:
	if not seen() or not t.model: return
	var n := t.model.find_child("Heap", true, false) as Node3D; if n: n.scale.y = lerpf(0.7, 1.15, clampf(finds / num("holds"), 0.0, 1.0))
