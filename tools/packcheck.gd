extends SceneTree
## Opens everything in a finished pack, as the game would one day: a script, picture or shader that was left out by mistake shows here and not on the Deck in the second week. Used by tools/build_deck.py:
## godot --headless --main-pack hex_defense.pck --script tools/packcheck.gd -- --x
const KINDS := ["gd", "tscn", "scn", "tres", "res", "gdshader", "gdshaderinc", "png", "jpg", "webp", "svg", "wav", "ogg", "mp3", "glb", "ttf", "otf"]
func _initialize() -> void:
	var todo := ["res://"]; var n := 0; var bad := 0
	while todo:
		var at: String = todo.pop_back()
		for d in DirAccess.get_directories_at(at): if not d.begins_with("."): todo.append(at.path_join(d))
		for f in DirAccess.get_files_at(at):
			if f.ends_with(".gdc"): continue          # (its .gd.remap stands beside it)
			var path := at.path_join(f.trim_suffix(".remap").trim_suffix(".import")); if path.get_extension() not in KINDS: continue
			n += 1; if not ResourceLoader.exists(path) or load(path) == null: bad += 1; print("BROKEN ", path)
	if n < 100: print("BROKEN: only %d files in the pack" % n)
	print("PACK %d files opened, %d broken" % [n, bad]); quit()
