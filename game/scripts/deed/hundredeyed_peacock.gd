extends Deed
## Hundred-Eyed Peacock: each of its eyes watches one enemy for a while: flyers first, then those who hide, then whoever is nearest to the gate. Whoever is watched is seen by all, goes slowly and cannot stay in the air. Afterwards he is free for as long, whatever other peacocks there are.
const REST := 4.0
const BEAT := 1.1             ## what a look does lasts until the next one
func watched() -> Array: return all_in_reach(true).filter(func(f): return f.woes.has("watched"))
func fresh() -> Array: return all_in_reach(true).filter(func(f): return not f.woes.has("blink"))
func aims() -> Foe: var l := fresh(); return Grove.first_(l, Grove.first_(watched()))
func fires(_f: Foe) -> void:
	var on := watched(); var l := fresh(); l.sort_custom(func(a, b): var x := rank(a); var y := rank(b); return x < y or x == y and a.progress() < b.progress())
	for f: Foe in l.slice(0, maxi(0, t.many() - on.size())): f.woes.watched = num("watch") * 0.999; f.woes.blink = num("watch") + REST; on.append(f); if seen(): g.fx.ring(f.position, Color(0.35, 0.95, 0.8, 0.8), 0.8 * f.size + 0.3, 0.4)
	for f: Foe in on:
		var big := Tide.big(f); Deed.reveal(f, BEAT); Deed.pull_down(f, BEAT); Deed.slow(f, 0.8 if big else minf(0.6, 1.0 / f.speed), BEAT)
		strike(f, t.dmg() * (num("parting") if f.woes.watched <= 1.0 else 1.0)); if seen(): g.fx.sparks(f.chest(), Color("7ff0d0"), 4, 1.8, 0.16)
func rank(f: Foe) -> int: return 0 if f.air else 1 if f.sneaks else 2
