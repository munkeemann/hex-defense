extends SceneTree
func _init() -> void:
	for id: String in Commanders.SHARED:
		var d: Dictionary = Data.TOWERS[id]; print("S ", id, " | ", d.get("name"), " | ", d.get("text", "").replace("\n", " "), " | ", d.keys())
	for who: String in Commanders.ALL:
		var l: Array = Commanders.ALL[who].towers; print("C ", who, ": ", ", ".join(l.map(func(id): var d: Dictionary = Data.TOWERS[id]; return "%s %d %s %s r%s %dg %s%s" % [id, d.tier, d.kind, d.get("dmg", 0), d.get("range", 0), d.cost.get("gold", 0), d.get("can", []), " FIRE" if Kings.is_so("fire", d) else ""])))
	quit()
