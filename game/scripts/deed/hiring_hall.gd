extends Deed
## Hiring Hall: silver at dusk, and tonight its duelists fight on the road as the soldiers of a barracks do (Drill). Unpaid they sit on their benches and watch. What it needs is taken when the horn blows; if the stores have too little, nobody comes.
var hired := false
var rounds := 0               ## Last Round: how often tonight all of them may still get up at once
var were := 0
func fee() -> int: return maxi(1, roundi(num("fee")))
func options() -> Array: return ["Hire nobody tonight", "Hire for %d silver tonight" % fee()]
func placed(new: bool) -> void: if new: pick = 1          # who builds it wants them to fight
func wise() -> int: return int(g.res.get("silver", 0) >= fee())
func musters() -> bool: return hired
func dusk() -> void:
	hired = false; were = 0; rounds = roundi(num("rounds")); if pick < 1: return
	if g.res.get("silver", 0) < fee():
		if seen(): g.fx.label(t.position + Vector3(0, t.tall + 0.5, 0), "Too little silver", Color("ff9a7a"), 34)
		return
	g.res.silver -= fee(); hired = true; if not seen(): return
	play("fire"); g.fx.label(t.position + Vector3(0, t.tall + 0.5, 0), "-%d" % fee(), Color("dfe3f4"), 44, Models.icon("silver")); g.sfx.play("gold", -8, 0.9); g.hud.changed()
func step(_dt: float) -> void:
	if not hired or rounds <= 0: return
	var n := Drill.men_of(g, t); if n == 0 and were > 0: rounds -= 1; t.cool = 0.0; bell()
	were = n
func bell() -> void: if seen(): g.fx.ring(t.position, Color(0.85, 0.88, 1.0, 0.9), 1.6 * t.wide(), 0.6); g.fx.label(t.position + Vector3(0, t.tall + 0.5, 0), "Last round!", Color("dfe3f4"), 34); g.sfx.play("anvil", -9, 1.5)
func says() -> Array: return [["Tonight", "hired" if hired else "nobody hired"]] if g.state == g.NIGHT else []
