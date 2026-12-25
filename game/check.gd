extends SceneTree
func _init() -> void:
	var bad := 0
	for at: String in ["res://scripts/", "res://scripts/deed/", "res://scripts/boss/"]:
		for f in DirAccess.get_files_at(at):
			if f.ends_with(".gd"):
				var s: GDScript = load(at + f)
				if s == null or not s.can_instantiate(): bad += 1; print("BROKEN ", f)
			elif f.ends_with(".json") and not JSON.parse_string(FileAccess.get_file_as_string(at + f)) is Dictionary: bad += 1; print("BROKEN ", f)
	print("scripts broken: ", bad); quit(1 if bad else 0)
