extends Deed
## Stone Terrace: its ground becomes three steps, each a level higher than the one before; towers stand on all of them. The steps are real ground: whoever stands higher sees further and over the row before him. The model has the same steps, so it is sunk to where the ground was.
const STEPS := [1, 1, 1, 2, 2, 3]          ## for its hexagons in the order of the json, as its model has them (Stand1 to Stand6)
const SKIN := 0.03            ## its stones lie so much above the land they cover
var beat := 0.0
func placed(new: bool) -> void:
	if new:
		lift(rise(1)); play("fire"); if seen(): g.sfx.play("quake", -14, 1.25)
	settle()
## The model's foot stands on the old ground, whatever has been dug since.
func settle() -> void: t.position.y = (g.w.h[t.foot[0]] - STEPS[0]) * Hex.LEVEL + SKIN
func gone() -> void: lift(rise(-1))
func rise(way: int) -> Dictionary:
	var o := {}; for i in t.foot.size(): o[t.foot[i]] = STEPS[i] * way
	return o
## On which step he stands: 0 low, 1 middle, 2 top; one who covers two steps can not be.
func step_of(x: Tower) -> int: return STEPS[maxi(0, t.foot.find(x.foot[0]))] - 1
func lends() -> Dictionary: return {"on": {"text": ""}}
func lends_to(x: Tower, _how: String, row: Dictionary) -> Dictionary:
	var n := step_of(x); var more := num(["low", "middle", "top"][n]); var l := ["%d higher" % (n + 1), "+%d%% damage" % roundi(more * 100)]; row.dmg = row.get("dmg", 1.0) * (1.0 + more)
	if n == 0 and num("far") > 0.0: row.range = row.get("range", 0) + int(num("far")); l.append("+%d reach" % int(num("far")))
	if row.has("wait"): l.append("15% faster")
	row.text = ", ".join(l); return row
## The lift saves work: at dusk a part of what was paid today for the towers on it comes back.
func dusk() -> void:
	beat = 0.0; if num("back") <= 0.0: return
	for x: Tower in aboard():
		var n := int(x.spent.get("gold", 0) * num("back")); if x.day != g.day or n <= 0: continue
		x.spent.gold -= n; give("gold", n, x.position + Vector3(0, x.tall + 0.4, 0))
func step(dt: float) -> void:
	if num("wet") <= 0.0: return
	beat -= dt; if beat > 0.0: return
	beat = 0.5; var foot_ := beside()
	for f: Foe in g.foes: if not f.dead and not f.air and not f.wet and f.cell in foot_: Deed.slow(f, 1.0 - num("wet"), 1.0)
func brings() -> Dictionary: return {"gold": int(num("gold"))} if num("gold") > 0.0 else {}
func says() -> Array: return [["Towers on it", "%d of %d" % [aboard().size(), t.foot.size()]]]
