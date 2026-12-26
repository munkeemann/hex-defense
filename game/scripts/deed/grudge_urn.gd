extends Deed
## Grudge Urn: the ash of everybody who falls in its reach lands in the urn, and every point of health the castle loses, to enemies or to its own towers. It stays there over the days. Full, it waits until enough stand round it and bursts over all of them.
const ENOUGH := 3             ## so many in reach, or one who has more health than the burst takes
var echo := -1.0              ## Last Word: seconds until the second burst
func placed(new: bool) -> void:
	if new: memory.grudge = num("full")          # nobody buys an urn without old grudges in it
	dress()
func dusk() -> void: echo = -1.0
func bled(n: float, _f: Foe) -> void: add(n)
func fell(f: Foe, _by: Tower) -> void: if f.kind != "skeleton" and t.cells.has(f.cell): add(2.0 if f.size >= 1.5 else 1.0)          # who was ash before leaves none
func add(n: float) -> void: memory.grudge = minf(memory.get("grudge", 0.0) + n, num("full") * 2.0); dress()
func full() -> bool: return memory.get("grudge", 0.0) >= num("full") - 0.01
func ready() -> bool:
	t.target = null; if not full(): return false
	var l := all_in_reach(); if l.size() >= ENOUGH or l.any(func(f: Foe): return f.hp > t.dmg()): t.target = Deed.strongest(l)
	return t.target != null
func fires(_f: Foe) -> void:
	memory.grudge = maxf(0.0, memory.get("grudge", 0.0) - num("full") * (1.0 - num("keeps"))); burst()
	if num("twice") > 0.0 and g.hp < Data.CASTLE_HP / 2.0: echo = 1.2
	dress()
func step(dt: float) -> void: if echo > 0.0: echo -= dt; if echo <= 0.0: burst()
func burst() -> void:
	for f: Foe in all_in_reach(): strike(f); if num("slows") > 0.0: Deed.slow(f, 0.6, num("slows"))
	if not seen(): return
	var at := t.eye(); g.fx.flash(at, Color(0.72, 0.5, 1.0), 2.4, 0.3); g.fx.sparks(at, Color("2a2333"), 40, 6.0, 0.34); g.fx.ring(t.position, Color(0.45, 0.32, 0.62, 0.9), 1.75 * (t.base_range() + 0.6), 0.55); g.fx.shake = maxf(g.fx.shake, 0.05); g.sfx.play("boom", -8, 0.75)
func says() -> Array: return [["Grudge", "full" if full() else "%d of %d" % [floori(memory.get("grudge", 0.0)), roundi(num("full"))]]]
## One glowing crack more for every quarter.
func dress() -> void:
	if not seen() or not t.model: return
	for i in 4: var n := t.model.find_child("Full%d" % (i + 1), true, false) as Node3D; if n: n.visible = memory.get("grudge", 0.0) >= num("full") * (i + 1) / 4.0 - 0.01
