extends SceneTree
## Every tower's ground and reach on flat land, for tools/shapes.py: godot --headless --path game --script res://shapes.gd -- --x
func _init() -> void:
	var out := {}
	for id: String in Data.TOWER_IDS:
		var d: Dictionary = Data.TOWERS[id]; var w := World.new(); w.h.clear(); w.land.under.clear(); w.occ.clear(); w.feat.clear()
		for x in range(-14, 15): for y in range(-14, 15): w.h[Vector2i(x, y)] = 0
		out[id] = []
		for t in 6:
			var on := Hex.stand(d.shape, Vector2i(0, 0), t); var r := Tower.cells_for(w, id, on, t, d.range); var m := Hex.middle(on); var f := Hex.front(d.shape, t)
			out[id].append({"on": on.map(func(v): return [v.x, v.y]), "sees": r.keys().map(func(v): return [v.x, v.y]), "mid": [m.x, m.y], "front": [f.x, f.y]})
			for u in on: if on.filter(func(q): return Hex.dist(q, u) == 1).is_empty() and on.size() > 1: print("LOOSE ", id, t)
	var file := FileAccess.open("res://../out/shapes.json", FileAccess.WRITE); file.store_string(JSON.stringify({"towers": out, "data": Data.TOWERS})); file.close(); print("SHAPES written"); quit()
