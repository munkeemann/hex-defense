class_name House
## Whose tower it is: the colours of the five commanders for everything that is built (built.gdshader). A tower that only one commander has wears his colours; what several or all of them build, those of whoever leads.
## cloth = roofs, flags, coats; stone, wood, gold: the colour and how much of it (a); moss on whatever looks up; lamp = the light at its feet by night; dusk = pushes his colours away from the moon's blue, or violet, teal and black iron end up beside the Marshal's (w: 1.6 = only what is blue, 2.6 = grey as well).
const LOOK := {
	"marshal": {"cloth": Color("2a63e6"), "stone": Color(0.96, 0.92, 0.85, 0.62), "wood": Color(0.72, 0.50, 0.30, 0.55), "gold": Color(0.96, 0.74, 0.26, 0.6), "lamp": Color("ffb45a")},
	"thane": {"cloth": Color("e0301e"), "stone": Color(0.45, 0.385, 0.375, 0.85), "wood": Color(0.52, 0.29, 0.19, 0.6), "gold": Color(0.97, 0.56, 0.25, 0.85), "lamp": Color("ff7a35"), "dusk": Vector4(1.4, 1.0, 0.58, 2.6)},
	"tollkeeper": {"cloth": Color("8a50ea"), "stone": Color(0.55, 0.51, 0.60, 0.75), "wood": Color(0.42, 0.33, 0.37, 0.75), "gold": Color(0.82, 0.82, 0.88, 0.85), "lamp": Color("ffa85e"), "dusk": Vector4(1.5, 0.84, 0.78, 1.4)},
	"admiral": {"cloth": Color("0fb4ae"), "stone": Color(0.97, 0.90, 0.82, 0.72), "wood": Color(0.76, 0.58, 0.43, 0.65), "gold": Color(0.93, 0.66, 0.28, 0.6), "lamp": Color("ffb868"), "dusk": Vector4(1.0, 1.20, 0.78, 1.6)},
	"druid": {"cloth": Color("f29a1c"), "stone": Color(0.80, 0.78, 0.66, 0.60), "wood": Color(0.66, 0.46, 0.32, 0.55), "gold": Color(0.97, 0.72, 0.24, 0.5), "moss": Color(0.36, 0.58, 0.20, 0.45), "leaf": Color(0.12, 0.50, 0.32, 0.75), "tip": Color(0.97, 0.62, 0.10, 0.80), "lamp": Color("ffc04a")},
	"work": {"cloth": Color("2a63e6"), "stone": Color(0.90, 0.82, 0.72, 0.45), "wood": Color(0.72, 0.47, 0.27, 0.45), "gold": Color(1.0, 0.80, 0.24, 0.6), "lamp": Color("ffb45a")}}          # farms and mines: nobody's soldiers
const NONE := Color(0.36, 0.55, 0.16, 0.0)
const OWN := 0.4              ## what is his alone was painted in his colours when it was made: it takes only so much more of them,
const PLAIN := ["hundredeyed_peacock"]          ## its green is feathers, not leaves: no amber on it
const DYED := ["spire"]       ## and its blue is its own (a whale, a peacock, ice), but not on these; the Admiral's creatures wear a wash of his teal
## Of the parts with these names the cloth ripples, and how much larger they are than they were made: from the playing height a flag of half a unit is four dots.
const FLAGS := ["Pennant", "Pennon", "Streamer", "Flag"]
const FLY := 1.5
static var _mats := {}
## Whose colours a model wears. "" = those of whoever leads.
static func of(id: String) -> String:
	for w: String in ["castle_", "seat_"]: if id.begins_with(w): return id.trim_prefix(w)
	if Data.WORKS.has(id): return "work"
	if id == "castle": return "marshal"
	if id in ["hound", "drill_soldier", "archer_man"]: return ""
	if id == "raven_duelist": return "tollkeeper"
	var who := Commanders.folk(id); return who[0] if who.size() == 1 else ""
static func flag(n: String) -> bool: return FLAGS.any(func(f): return n.begins_with(f)) and not n.contains("Pole")
## The material for a surface of this kind ("vc" or "metal") on such a building.
static func mat(kind: String, id: String, part := "") -> ShaderMaterial:
	var who := of(id); var how := "hang" if part.begins_with("Drape") and part != "Drape_thane" else "wave" if flag(part) else ""; var dyed := who in ["", "marshal"] or id in DYED; var key := [kind, who, how, dyed, id == "farm", id in PLAIN]
	if not _mats.has(key):
		var m := ShaderMaterial.new(); m.shader = load("res://shaders/built.gdshader"); m.set_shader_parameter("metal", float(kind == "metal")); if how: m.set_shader_parameter(how, 1.0)
		m.set_shader_parameter("flag", float(how == "wave" and who in ["", "druid"])); m.set_shader_parameter("field", float(who == "work")); m.set_shader_parameter("thatch", float(key[4])); _mats[key] = m; wear(m, who, dyed, key[5])
	return _mats[key]
static func wear(m: ShaderMaterial, who: String, dyed := true, plain := false) -> void:
	var now: String = Commanders.now if LOOK.has(Commanders.now) else "marshal"; var l: Dictionary = LOOK[who if who else now]; var k := OWN if who in ["thane", "tollkeeper", "admiral", "druid"] else 1.0
	m.set_shader_parameter("cloth", l.cloth if who != "work" else LOOK[now].cloth); m.set_shader_parameter("lamp", l.lamp); m.set_shader_parameter("dusk", (l if who != "work" else LOOK[now]).get("dusk", Vector4(1, 1, 1, 1.6)))
	for x: String in ["stone", "wood", "gold", "moss", "leaf", "tip"]: var c: Color = l.get(x, NONE); c.a *= k if x not in ["leaf", "tip"] else 1.0; m.set_shader_parameter(x, c if x != "tip" or not plain else NONE)
	m.set_shader_parameter("shared", float(who == "")); m.set_shader_parameter("dyed", 1.0 if dyed else 0.45 if who == "admiral" else 0.0)
## Another commander leads: what belongs to all puts on his colours.
static func lead() -> void: for k: Array in _mats: if k[1] in ["", "work"]: wear(_mats[k], k[1])
static func night(rim: float, tint: float) -> void: for k: Array in _mats: _mats[k].set_shader_parameter("rim_k", rim); _mats[k].set_shader_parameter("rim_t", tint)
## The picture of a tower on a card wears the same colours (card.gdshader).
static func card(m: ShaderMaterial, id: String) -> void:
	if Data.WORKS.has(id): wear(m, "work"); m.set_shader_parameter("housed", 1.0); m.set_shader_parameter("thatch", float(id == "farm")); return
	if not Data.TOWERS.has(id) or Data.TOWERS[id].has("seat"): return
	var who := of(id); wear(m, who, who in ["", "marshal"] or id in DYED, id in PLAIN); m.set_shader_parameter("housed", 1.0)
