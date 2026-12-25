extends Deed
## Rain Drum: a roll on the drum, and the small cloud rains on everybody in reach. They are soaked (Tide): thrown farther, easier prey for lightning; and where rain falls on somebody nobody saw, one sees him. The ground stays as it is.
var rolls := 0
func dusk() -> void: rolls = 0
func ready() -> bool: t.target = t.nearest(g); return t.target != null
func fires(_f: Foe) -> void:
	rolls += 1; var loud: bool = num("thunder") > 0.0 and rolls % 3 == 0; var l := all_in_reach()
	for f: Foe in l:
		var first := not f.woes.has("rained"); f.woes.rained = true; Tide.soak(f, num("wet")); if num("slide") > 0.0: f.woes.slick = num("slide")
		if first and num("salty") > 0.0: Deed.crack(f, num("salty"))
		if num("cold") < 1.0: Deed.slow(f, num("cold"), num("wet"))
		if loud: Blows.hold(f, num("thunder"), true)
		strike(f)
	if not seen(): return
	g.sfx.play("drum", -12, 1.1); g.fx.ring(t.position + Vector3(0, 0.1, 0), Color(0.55, 0.85, 1.0, 0.7), 1.75 * (t.base_range() + 0.4), 0.6); if loud: g.sfx.play("boom", -13, 1.5)
	for f: Foe in l.slice(0, 14): var h := f.chest() + Vector3(0, 1.1, 0); for k in 3: g.fx.streak([h + Vector3(0.22 * (k - 1), 0.5, 0.1 * (k - 1)), h + Vector3(0.22 * (k - 1), -0.3, 0.1 * (k - 1)), h + Vector3(0.22 * (k - 1), -1.0, 0.1 * (k - 1))], Color(0.66, 0.90, 1.0, 0.8), 0.035, 0.12, 0.2)
