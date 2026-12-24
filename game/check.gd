extends SceneTree
func _init() -> void:
	var bad := 0
	for f in DirAccess.get_files_at("res://scripts"):
		if f.ends_with(".gd"):
			var s: GDScript = load("res://scripts/" + f)
			if s == null or not s.can_instantiate(): bad += 1; print("BROKEN ", f)
	print("scripts broken: ", bad); quit(1 if bad else 0)
