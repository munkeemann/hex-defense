extends Deed
## Foragers' Hut: every morning it brings what the land round it holds: wood from forest, stone from rock, gold from open meadow and farms. Of these it takes the kind that gives most. A hexagon feeds one hut only, the one that stood there first.
const KINDS := ["wood", "stone", "gold"]
const BASKET := {"wood": "Wood", "stone": "Stone", "gold": "Wheat"}
func placed(_new: bool) -> void: dress()
func lends() -> Dictionary:          # asked anew whenever something is built round it: a meadow that is built on feeds nobody
	dress(); return {"touch": {"text": "10% faster"}} if has("b3") else {}
func kind_of(v: Vector2i) -> String:
	if g.w.feat.get(v, "") == "forest": return "wood"
	if g.works.has(v): return "gold" if g.works[v].id == "farm" else ""
	if g.w.is_face(v, t.cell): return "stone"
	return "" if g.w.blocked(v) or g.w.h[v] < 0 or v == g.w.land.gate or Drill.roads(g).has(v) else "gold"
## How many hexagons of each kind feed it.
func land() -> Dictionary:
	var gone_ := {}; for x: Tower in Deed.all(g):
		if x == t: break
		if x.id == t.id: for v in x.deed.beside(): gone_[v] = true
	var o := {"wood": 0, "stone": 0, "gold": 0}; for v: Vector2i in beside(): var k := "" if gone_.has(v) else kind_of(v); if k: o[k] += 1
	return o
## What it brings keeps dry in a Great Storehouse beside it: nothing spoils.
const STORED := 1.5
func stored() -> bool: return friends(true).any(func(x: Tower): return x.id == "great_storehouse")
## An ordinary morning.
func harvest() -> Dictionary:
	var l := land(); var o := {}; var all := KINDS.filter(func(k): return l[k] > 0)
	all.sort_custom(func(a, b): var x: float = l[a] * num(a); var y: float = l[b] * num(b); return x > y or x == y and KINDS.find(a) < KINDS.find(b))
	for k: String in all.slice(0, int(num("kinds"))): o[k] = roundi((l[k] * num(k) + (num("more") if o.is_empty() else 0.0)) * num("yield") * (STORED if stored() else 1.0))
	if num("berries") > 0.0: o.gold = o.get("gold", 0) + int(num("berries"))
	return o
func double(morning: int) -> bool: return num("loft") > 0.0 and morning % 2 == 0
func dawn() -> void:
	memory.mornings = int(memory.get("mornings", 0)) + 1; if not seen(): return
	dress(); var w := t.create_tween(); w.tween_interval(2.4); w.tween_callback(t.play.bind("fire")); w.tween_interval(0.8); w.tween_callback(func(): g.fx.chips(t.position + Vector3(0, 0.6, 0.6), Color("d9b36a"), 8); g.sfx.play("chop", -18, 1.3))
func brings() -> Dictionary:
	var o := harvest(); if double(int(memory.get("mornings", 0))): for k in o: o[k] *= 2
	return o
func says() -> Array:
	dress(); var o := harvest(); var l := []; for k in o: l.append("%d %s" % [o[k], k])
	return [["Each morning", ", ".join(l) if l else "nothing here"]] + ([["Storehouse", "+50%"]] if stored() else []) + ([["Tomorrow", "double" if double(int(memory.get("mornings", 0)) + 1) else "as always"]] if num("loft") > 0.0 else [])
## Only the baskets of what it brings are full.
func dress() -> void:
	if not seen() or not t.model: return
	var o := harvest(); for k: String in BASKET: var n := t.model.find_child(BASKET[k], true, false) as Node3D; if n: n.visible = o.has(k)
