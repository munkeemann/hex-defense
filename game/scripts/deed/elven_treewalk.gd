extends Deed
## Elven Treewalk: every elf takes an enemy of her own, those nearest to the gate first. Who finds none lets the bow rest, or helps with half an arrow (Shared Prey).
func fires(_f: Foe) -> void:
	var l := all_in_reach(true); l.sort_custom(func(a, b): return a.progress() < b.progress()); if l.is_empty(): return
	for i in t.many() if num("help") > 0.0 else mini(t.many(), l.size()): Grove.arrow(self, i, l[i % l.size()], t.dmg() * (1.0 if i < l.size() else num("help")))
