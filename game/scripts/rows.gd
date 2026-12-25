class_name Rows
## Towers that live in files of their own: scripts/deed/<tid>.json has the row, the ground, the picks; scripts/deed/<tid>.gd, if there is one, what it does that no other tower does (Deed). Data.TOWERS, Hex.SHAPES and Ups.STEPS take them in when they are made, so nobody edits a shared table for a new tower.
const AT := "res://scripts/deed/"
const WHOLE := ["tier", "arc", "range", "near", "many", "chain", "door", "gold", "wood", "stone", "mana", "silver", "reach", "freeze", "twin"]          ## json knows no whole numbers: these are
static var _all := {}
static var _read := false
static func all() -> Dictionary:
	if _read: return _all
	_read = true; var l := []
	for f in DirAccess.get_files_at(AT): var n := f.trim_suffix(".remap").trim_suffix(".import"); if n.ends_with(".json") and not n in l: l.append(n)
	l.sort()
	for f: String in l:
		var id := f.trim_suffix(".json"); var x: Variant = JSON.parse_string(FileAccess.get_file_as_string(AT + f))
		if not x is Dictionary or not x.has("row") or not x.has("cells"): push_error("deed/%s cannot be read" % f); print("BROKEN deed/", f); continue
		_all[id] = made(id, x)
	return _all
## One file as the tables want it: {row, shape, cells (or null if it stands on a shape there is already), ups}.
static func made(id: String, x: Dictionary) -> Dictionary:
	var row: Dictionary = tidy(x.row); var cells := steps(x.cells); var front := int(x.get("front", 0)); var ground := {"cells": cells, "front": front}; if x.has("from"): ground["from"] = x["from"].map(func(i): return int(i))
	row.shape = "dot" if cells.size() == 1 and front == 0 else id
	for k: Array in [["dmg", 0.0], ["cd", 0.0], ["range", 0], ["arc", 360], ["kind", "deed"], ["cost", {"gold": 50}], ["tier", 1], ["name", id], ["text", ""], ["short", id.left(10)]]: if not row.has(k[0]): row[k[0]] = k[1]
	if x.get("draft", false): row.draft = true
	return {"row": row, "ground": ground if row.shape == id else {}, "ups": x.get("ups", []).map(func(s): return tidy(s))}
static func steps(l: Array) -> Array: return l.map(func(a): return Vector2i(int(a[0]), int(a[1])))
static func tidy(d: Dictionary) -> Dictionary:
	var o := {}
	for k: String in d:
		var v: Variant = d[k]
		if v is Dictionary: v = tidy(v)
		elif v is float and k in WHOLE and v == roundf(v): v = int(v)
		elif k in ["sees", "arch"] and v is Array: v = steps(v)
		o[k] = v
	return o
