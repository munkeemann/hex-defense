extends Deed
## Raven Parliament: by day you name what is to be forbidden, at dusk the gavel falls. All night long nobody in reach flies high, wears whole armor or hides, whichever it is: then every tower can strike him.
const KINDS := ["air", "armor", "stealth"]
const LITS := ["LitFly", "LitArmor", "LitHide"]          ## the candles over each wing of its model
const BEAT := 0.25
var beat := 0.0
var gavel := -1.0             ## seconds until it falls; -9 = it has fallen tonight
var banned := []              ## tonight: which of KINDS
var told := {}                ## who has heard of it: a sign on him once
var fines := 0                ## Heavy Fines: gold taken tonight
## Each pair holds the one that stood at its place alone: what was named stays named when the second motion comes.
func two() -> bool: return num("second") > 0.0
func options() -> Array: return ["Forbid flight and armor", "Forbid armor and hiding", "Forbid flight and hiding"] if two() else ["Forbid flight", "Forbid armor", "Forbid hiding"]
func named() -> Array: return [["air", "armor"], ["armor", "stealth"], ["air", "stealth"]][clampi(pick, 0, 2)] if two() else [KINDS[clampi(pick, 0, 2)]]
## What the scouts know of tonight: how much health each kind brings.
func wise() -> int:
	var o := {}; var n: Dictionary = g.count(g.day); for k: String in n: if Data.FOES.has(k): for x: String in Data.traits(k): o[x] = o.get(x, 0.0) + n[k] * Data.FOES[k].hp
	var l: Array = KINDS.map(func(x): return o.get(x, 0.0)); if two(): l = [l[0] + l[1], l[1] + l[2], l[0] + l[2]]
	return l.find(l.max())
func placed(_new: bool) -> void: dress()
func dusk() -> void: beat = 0.0; gavel = -1.0; told.clear(); fines = 0; banned = named()
func dawn() -> void: t.aim_cells(g.w); dress.call_deferred()
func sees() -> bool: return "stealth" in banned
func falls_under(f: Foe) -> bool: return banned.any(func(x: String) -> bool: return x in f.traits)
func step(dt: float) -> void:
	if gavel == -1.0: gavel = t.d.wind; dress(); play("fire")
	elif gavel > 0.0: gavel -= dt; if gavel <= 0.0: gavel = -9.0; speaks()
	if two() and banned.size() < 2: banned = named(); dress()          # Second Motion, picked in the middle of the night
	if not "stealth" in banned: t.knows.erase("sight")
	beat -= dt; if beat > 0.0: return
	beat = BEAT; var first := []
	for f: Foe in g.foes:
		if f.plain and not f.armored or f.dead or not t.cells.has(f.cell) or not falls_under(f): continue
		if "air" in banned: Deed.pull_down(f, 0.6)
		if "armor" in banned: Deed.crack(f, 0.6)
		if "stealth" in banned: Deed.reveal(f, 0.6)
		if num("slows") > 0.0: Deed.slow(f, 1.0 - num("slows"), 0.5)
		if num("mark") > 0.0: Deed.mark(f, 1.0 + num("mark"), 0.6)
		if not told.has(f.get_instance_id()): told[f.get_instance_id()] = true; first.append(f)
	if first and seen(): for f: Foe in first.slice(0, 4): g.fx.ring(f.position, Color(0.72, 0.62, 1.0, 0.85), 0.9 * f.size + 0.3, 0.4); g.fx.sparks(f.chest(), Color("b9a4ff"), 6, 2.4, 0.18)
	if first and seen(): g.sfx.play("rune", -16, 0.7)
## The ravens have quarrelled, the gavel falls.
func speaks() -> void:
	if not seen(): return
	var at := t.eye(); g.fx.flash(at, Color(0.78, 0.68, 1.0), 2.2, 0.3); g.fx.wave(t, t.position, Color(0.72, 0.62, 1.0, 0.28), 12.0, 1.75 * (t.base_range() + 1.0), 2.2, 0.15, 0.6); g.fx.label(t.position + Vector3(0, t.tall + 0.4, 0), "No %s tonight!" % " or ".join(words()), Color("d8c4ff"), 38); g.sfx.play("clank", -7, 0.5); g.sfx.play("volley", -15, 0.7)
func words() -> Array: return (banned if g.state == g.NIGHT else named()).map(func(x): return {"air": "flight", "armor": "armor", "stealth": "hiding"}[x])
func fell(f: Foe, _by: Tower) -> void: if num("fine") > 0.0 and falls_under(f): var n := int(num("fine")); fines += n; give("gold", n, f.chest() + Vector3(0, 0.7, 0))
func says() -> Array: dress(); return [["Forbidden", " and ".join(words())]] + ([["Fines tonight", "%d gold" % fines]] if g.state == g.NIGHT and num("fine") > 0.0 else [])
## Only the forbidden kinds have their candles lit, so one sees from far away what is chosen.
func dress() -> void:
	if not seen() or not t.model: return
	var l := banned if g.state == g.NIGHT else named(); for i in 3: var n := t.model.find_child(LITS[i], true, false) as Node3D; if n: n.visible = KINDS[i] in l
