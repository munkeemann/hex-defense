extends Deed
## Long Parapet: who rests his weapon in its gaps aims across a wider fan. That stands in its row ("lends"); here is what its stakes and lamps do to whoever comes close, and the words.
var beat := 0.0
func placed(new: bool) -> void: if new and seen(): g.sfx.play("stone", -13, 0.8)
func dusk() -> void: beat = 0.0; play("fire")
func near_wall(f: Foe, n: int) -> bool: return not f.dead and t.foot.any(func(v): return Hex.dist(v, f.cell) <= n)
func step(dt: float) -> void:
	if num("stakes") <= 0.0 and num("lamps") <= 0.0: return
	beat -= dt; if beat > 0.0: return
	beat = 0.25
	for f: Foe in g.foes:
		if num("stakes") > 0.0 and near_wall(f, 2): Deed.mark(f, 1.0 + num("stakes"), 0.5)
		if num("lamps") > 0.0 and f.sneaks and near_wall(f, 3): Deed.reveal(f, 0.6)
func lends() -> Dictionary:
	var row: Dictionary = t.d.lends.duplicate(true); var l := ["%d\u00b0 wider fan" % int(num("fan")), "+%d%% damage" % roundi((row.touch.dmg * t.law.get("lend", {}).get("touch", {}).get("dmg", 1.0) - 1.0) * 100.0)]
	if has("a1"): l.append("10% faster")
	if has("b1"): l.append("reach +1")
	row.touch.text = ", ".join(l); return row
func says() -> Array: var n := friends(true).size(); return [["Touching it", "1 tower" if n == 1 else "%d towers" % n]]
