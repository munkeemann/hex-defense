extends Deed
## Great Storehouse: what lies in the stores when the horn blows grows by a share until morning. What is spent in the night does not grow. A second storehouse takes what the first has no room for.
const BAY := {"gold": "Grain", "wood": "Wood", "stone": "Stone"}
var kept := {}                ## what it took in at dusk
var gain := {}                ## reckoned once, at dawn
var struck_ := false          ## an enemy has reached the castle tonight
func goods() -> Array: return ["gold", "wood", "stone"] + (["mana"] if num("mana") > 0.0 else [])
## What is there for this one, behind what the storehouses before it hold.
func share_of_store() -> Dictionary:
	var full := 0; for x: Tower in Deed.all(g):
		if x == t: break
		if x.id == t.id: full += int(x.deed.num("holds"))
	var o := {}; for k: String in goods(): o[k] = clampi(g.res.get(k, 0) - full, 0, int(num("holds")))
	return o
func reckon(from: Dictionary, calm: bool) -> Dictionary:
	var o := {}; for k: String in from: o[k] = maxi(roundi(from[k] * num("share") * (num("calm") if calm else 1.0)), 0 if k == "mana" else int(num("least")))
	if num("hoist") > 0.0: for v: Vector2i in beside(): if g.works.has(v): var k: String = Data.WORKS[g.works[v].id].gives.keys()[0]; o[k] = o.get(k, 0) + int(num("hoist"))
	return o
func placed(_new: bool) -> void: dress(g.res)
func dusk() -> void: kept = share_of_store(); gain = {}; struck_ = false; dress(kept)
func bled(_n: float, f: Foe) -> void: if f != null: struck_ = true
func dawn() -> void:
	var now := share_of_store(); for k: String in now: now[k] = mini(now[k], kept.get(k, 0))
	gain = reckon(now, not struck_ and num("calm") > 1.0); if not seen() or gain.is_empty(): return
	var w := t.create_tween(); w.tween_interval(2.6); w.tween_callback(t.play.bind("fire")); w.tween_interval(0.7); w.tween_callback(func(): g.fx.ring(t.position, Color(1.0, 0.84, 0.45, 0.7), 1.4 * t.wide(), 0.6); g.fx.sparks(t.eye(), Color(1.0, 0.84, 0.45), 16, 2.6, 0.2); g.sfx.play("chest", -13, 1.1)); w.tween_interval(1.4); w.tween_callback(func(): dress(g.res))          # the clip has moved the goods
func brings() -> Dictionary: return gain
func says() -> Array:
	var o := reckon(share_of_store() if g.state == g.BUILD else kept, false); var l := []; for k in o: if o[k] > 0: l.append("%d %s" % [o[k], k])
	if l.is_empty(): return [["By morning", "nothing in store"]]
	return range(0, l.size(), 2).map(func(i): return ["" if i else "By morning", ", ".join(l.slice(i, i + 2))])          # two on a line: the panel stays as narrow as the others
## The goods in its bays stand as high as the stores are full.
func dress(l: Dictionary) -> void:
	if not seen() or not t.model: return
	for k: String in BAY: var n := t.model.find_child(BAY[k], true, false) as Node3D; if n: n.scale.y = lerpf(0.5, 1.2, clampf(l.get(k, 0) / num("holds"), 0.0, 1.0))
