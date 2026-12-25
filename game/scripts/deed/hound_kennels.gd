extends Deed
## Hound Kennels: its soldiers are hounds (kind "summon", Drill). They run faster than men, further up the road after whoever hides there, and whomever they bark at all towers see. A soldier who holds one makes it easy for them.
const RUN := 1.35             ## so much faster than a soldier
var beat := 0.0
var told := {}                ## whom they have barked at tonight
func dusk() -> void: beat = 0.0; told.clear()
func pack() -> Array: return g.men.filter(func(m: Drill.Man) -> bool: return m.t == t and m.hp > 0.0 and m.out >= 1.0)
func worth(f: Foe, n: float) -> float: return n * (1.0 + num("pack")) if g.men.any(func(m: Drill.Man) -> bool: return m.t != t and m.foe == f) else n
func step(dt: float) -> void:
	if not t.law.has("march"): t.law.march = RUN
	if seen(): dress()
	beat -= dt; if beat > 0.0: return
	beat = 0.25; var howl := num("howl"); var ears := int(num("bark")); var scent := int(num("scent")); var after := num("after")          # asked once, not for every enemy
	for m: Drill.Man in pack():
		var way := -1
		for f: Foe in g.foes:
			if f.dead or f.air or f.wet: continue
			var far := Hex.dist(f.cell, m.cell)
			if howl > 0.0 and far <= 1: Deed.slow(f, 1.0 - howl, 0.6)
			if not f.sneaks: continue
			if far <= ears: Deed.reveal(f, after); bark(m, f)
			var k := m.path.find(f.cell); if k >= 0 and k < int(m.x) and k >= int(m.x) - scent: way = maxi(way, k)          # the nearest of those ahead
		if way >= 0: follow(m, way)
## Up the road after the scent: not to their gate, not through deep water, and never further than the scent beyond where a soldier would stop.
func follow(m: Drill.Man, k: int) -> void:
	var end := maxi(maxi(k, Drill.SHY), int(m.from) - Drill.LEASH - int(num("scent")))
	for i in range(int(m.x), end - 1, -1): if g.w.level_on(m.path, i) <= -2: end = i + 1; break
	m.stop = minf(m.stop, end + 0.5)
func bark(m: Drill.Man, f: Foe) -> void:
	if told.has(f.get_instance_id()): return
	told[f.get_instance_id()] = true; if not seen(): return
	g.fx.label(m.at + Vector3(0, 1.0, 0), "Woof!", Color("ffe9a8"), 32); g.fx.ring(m.at, Color(1.0, 0.86, 0.45, 0.8), 1.1, 0.4); g.sfx.play("roar", -16, 2.2)
	if m.foe == null and m.ap and m.ap.has_animation("bark") and m.now in ["idle", "walk"]: m.ap.play("bark", 0.08); m.ap.queue(m.now)          # m.now stays: else Drill begins his run anew in the next step and nobody sees him bark
## While they are out their places in the yard are empty; their legs go as fast as the ground passes (the gallop is made for 2 units a second).
var dogs := []
var whose_dogs := 0
func dress() -> void:
	var out := {}; for m: Drill.Man in g.men: if m.t == t: out[m.nr] = true; if m.ap and m.now == "walk": m.ap.speed_scale = 1.0
	if not t.model: return
	if whose_dogs != t.model.get_instance_id(): whose_dogs = t.model.get_instance_id(); dogs = ["A", "B", "C"].map(func(c): return t.model.find_child("Hound" + c, true, false))          # looked for once in each model, not in every frame
	for i in 3: if is_instance_valid(dogs[i]) and dogs[i].visible == out.has(i): dogs[i].visible = not out.has(i)
func dawn() -> void: if seen() and t.model: for c in "ABC": var n := t.model.find_child("Hound" + c, true, false) as Node3D; if n: n.visible = true
