extends Deed
## Bough Bow: all its elves shoot at the same enemy, a flyer before anybody else.
func aims() -> Foe: return Grove.first_(all_in_reach(true).filter(func(f): return f.air), Grove.first_(all_in_reach(true)))
func fires(f: Foe) -> void:
	if f == null: f = aims()
	if f: for i in t.many(): Grove.arrow(self, i, f, t.dmg())
