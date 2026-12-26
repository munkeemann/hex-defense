class_name Rank
## What one sees of a tower's level from afar, as its house does it (art/rank.py: a swallowtail, an iron plate, a torn cloth, a sail, a crook of leaves): from level 2 one standard on its own ground, taller with each step; at 4 its crown throws a pool of light, and the broad ones raise a second. Creatures never have more than one.
## A tower without a window or a fire of its own has a lamp from the start. Where they stand: stands.gd, made by art/stands.py. It is only a picture: no rule asks for it.
const LOW := 0.3
const TALL := [0.0, 0.0, 0.85, 1.05, 1.25]          ## how large the standards are at each level; 5 to 8, which only the fifty nights have, stand as tall as 4
const ALIVE := ["eel_run", "gulper_serpent", "kraken_cradle", "sky_whale", "vine_serpent", "old_raven", "thorn_hedge", "elven_treewalk"]
static func dress(t: Tower) -> void:
	if Foe.bare or "--oldlook" in OS.get_cmdline_user_args() or not Stands.AT.has(t.id) or not ResourceLoader.exists("res://assets/towers/rank.glb"): return
	var old := t.model.get_node_or_null("Rank"); if old: t.model.remove_child(old); old.queue_free()
	var at: Dictionary = Stands.AT[t.id]; var n: int = 0 if t.lvl < 2 else 2 if t.lvl > 3 and t.foot.size() > 4 and t.id not in ALIVE else 1; if n == 0 and at.lit: return
	var all := Node3D.new(); all.name = "Rank"; t.model.add_child(all); var own := House.of(t.id); var who: String = own if own else Commanders.now
	var own_ := Vector3.ONE / Tower.drawn(t.id)          # what stands on the paving keeps its place there, however large the house beside it is drawn; what stands on a wall goes up with it
	if not at.lit: var l := part("Lamp"); all.add_child(l); l.position = at.lamp * (own_ if at.lamp.y < LOW else Vector3.ONE); l.rotation.y = atan2(-at.lamp.z, at.lamp.x)
	for i in n:
		var s := Node3D.new(); all.add_child(s); s.position = at.poles[i] * (own_ if at.poles[i].y < LOW else Vector3.ONE); s.scale = Vector3.ONE * TALL[mini(t.lvl, TALL.size() - 1)] * (0.8 if t.foot.size() == 1 else 1.0); s.rotation.y = -t.model.rotation.y          # the cloth always hangs toward the player, however the tower is turned
		for k: String in ["Pole_", "Drape_", "Fin_"]: s.add_child(part(k + who))
		if t.lvl > 3 and ResourceLoader.exists("res://scripts/glow.gd") and t.is_inside_tree(): load("res://scripts/glow.gd").spot(t.global_transform * t.model.transform * (s.position + Vector3(0, 1.4, 0.2)), House.LOOK[who].lamp, 3.4, 0.8, s)
static var _all: Node3D
static func part(n: String) -> Node3D:
	if not _all: _all = Models.make("towers", "rank")
	var o := _all.find_child(n, true, false).duplicate() as Node3D
	if n == "Lamp" or n.begins_with("Fin_"): for g: GeometryInstance3D in [o] + o.find_children("*", "GeometryInstance3D", true, false): g.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF          # too small for a shadow
	return o
