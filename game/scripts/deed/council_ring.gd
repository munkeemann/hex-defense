extends Deed
## Council Ring: every people of the alliance that has a tower in its reach raises a banner over the benches, and for every banner all towers in reach hit harder. Which people it is follows from who stands on the tower.
const PEOPLES := {
	"humans": ["Humans", "f4f0e4", ["archer", "pikes", "spear_thrower", "ballista", "mangonel", "trebuchet", "knight", "boiling_oil", "drill_ring", "bastion", "colossus"]],
	"mages": ["Mages", "4f8ff0", ["frost", "spire", "cathedral"]],
	"dwarves": ["Dwarves", "d9482f", ["axes", "kettle", "hammer", "rockets", "magma", "volcano", "dragon"]],
	"bears": ["Bears", "9a6236", ["cannon"]],
	"merfolk": ["Merfolk", "35c4c0", ["conch_horn", "harpoon_skiff", "rain_drum", "eel_run", "whirlpool_ring", "gulper_serpent", "kraken_cradle", "sky_whale"]],
	"wilds": ["Wild Folk", "8fd06a", ["thorn_hedge", "burr_thistle", "bough_bow", "owl_hollow", "wild_hives", "elven_treewalk", "vine_serpent", "hundredeyed_peacock"]],
	"ravens": ["Ravens", "3a3150", []],          # all of the Toll Keeper's own
	"free": ["Free Folk", "7fb04a", []]}          # all the shared ones
var raised := []              ## the banners one sees
var dressed := false          ## its own banners all stand in the model: those of nobody have to go first
static func people_of(id: String) -> String:
	for k: String in PEOPLES: if id in PEOPLES[k][2]: return k
	return "free" if Data.TOWERS[id].get("shared", false) else "ravens" if id in Commanders.ALL.tollkeeper.towers else "humans"
## Who has a tower in reach, in the order of the list.
func peoples() -> Array:
	var on := {}; for x: Tower in friends(): on[people_of(x.id)] = true
	return PEOPLES.keys().filter(func(k): return on.has(k))
func banners() -> int: var n := peoples().size(); return n + int(num("guests")) if n else 0
func bonus() -> float: return banners() * num("share")
func placed(_new: bool) -> void: raised = []; dressed = false; raise.call_deferred()
func lends() -> Dictionary:          # asked anew whenever something is built round it
	raise.call_deferred(); var n := bonus(); if n <= 0.0: return {}
	var l := ["+%d%% damage" % roundi(n * 100.0)]; if has("b1"): l.append("8% faster")
	if has("a3"): l.append("+30% on trolls, kings")
	if has("b3"): l.append("reach +1")
	return {"reach": {"dmg": 1.0 + n, "text": ", ".join(l)}}
func says() -> Array: var l := peoples().map(func(k): return PEOPLES[k][0]); return [["Banners", str(banners())], ["Towers in reach", "+%d%%" % roundi(bonus() * 100.0)]] + two(l, "At the table")
## Two names on a line, or the panel would grow as wide as half the picture.
static func two(l: Array, what: String) -> Array: return range(0, l.size(), 2).map(func(i): return ["" if i else what, ", ".join(l.slice(i, i + 2))])
## One banner rises over the benches for each people, in its color. The model may have its own (Banner1 to Banner6); else they are made here.
func raise() -> void:
	if not is_instance_valid(t) or not t.is_inside_tree() or not seen() or not t.model: return
	var l := peoples(); if banners() > l.size(): l.append("guest")
	if l == raised and dressed: return
	dressed = true
	var more := l.size() > raised.size(); raised = l; if more: play("fire")
	for i in 6:
		var n := t.model.find_child("Banner%d" % (i + 1), true, false) as Node3D; if n == null: n = flag(i)
		var on := i < l.size(); if on: for m: MeshInstance3D in n.find_children("Cloth*", "MeshInstance3D", true, false): m.material_override = dye(l[i])
		n.rotation.y = -t.model.rotation.y          # however the ring is turned, the cloth hangs towards the player
		if on and not n.visible: n.visible = true; n.scale = Vector3(1, 0.05, 1); var w := t.create_tween(); w.tween_property(n, "scale", Vector3.ONE, 0.6).set_delay(0.12 * i).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		elif not on: n.visible = false
	if more: g.sfx.play("raise", -16)
static func dye(k: String) -> StandardMaterial3D: var m := StandardMaterial3D.new(); m.albedo_color = Color(PEOPLES[k][1] if PEOPLES.has(k) else "ffd865"); m.cull_mode = BaseMaterial3D.CULL_DISABLED; m.roughness = 0.9; return m
func flag(i: int) -> Node3D:
	var n := Node3D.new(); n.name = "Banner%d" % (i + 1); n.visible = false; t.model.add_child(n); var on := Hex.stand(t.d.shape, Vector2i.ZERO); var q := Hex.centre(on[i]) - Hex.middle(on); var p := q * 1.22; n.position = Vector3(p.x, 0.05, p.y)
	var pole := MeshInstance3D.new(); var c := CylinderMesh.new(); c.top_radius = 0.04; c.bottom_radius = 0.05; c.height = 2.4; c.radial_segments = 6; c.rings = 1; var wood := StandardMaterial3D.new(); wood.albedo_color = Color("6b4a2c"); c.material = wood; pole.mesh = c; pole.position.y = 1.2; n.add_child(pole)
	var cloth := MeshInstance3D.new(); cloth.name = "Cloth"; var b := BoxMesh.new(); b.size = Vector3(0.78, 1.15, 0.05); cloth.mesh = b; cloth.position = Vector3(0.42, 1.86, 0.0); n.add_child(cloth); return n
