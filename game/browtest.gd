extends SceneTree
## The round ground closes everywhere and stays right while one digs, builds and paves: tools/brow.sh
var bad := 0
func ok(c: bool, what: String) -> void:
	if not c: bad += 1
	print("ok   " if c else "FAIL ", what)
## A board that notes what each piece was told about its ground.
class Noted extends Board:
	var told := {}
	func piece(key: Array, mm: MultiMesh, i: int, l: Array, k: String) -> void:
		super(key, mm, i, l, k); var own: Vector2i = l[5] if l.size() > 5 else l[2]; told[[mm, i]] = [own, k, browed(own, k.get_slice("_", 0))]
	func wrong() -> Array:
		var o := []
		for q in told: var t: Array = told[q]; if q[0] and i_of(q[0], q[1]) == key_of(t[0]) and t[2] != browed(t[0], t[1].get_slice("_", 0)): o.append([t[1], t[0]])
		return o
	func i_of(mm: MultiMesh, i: int) -> int: var l: PackedInt32Array = who.get(mm, PackedInt32Array()); return l[i] if i < l.size() else -2
func _init() -> void: run.call_deferred()
func run() -> void:
	var steps := 0; var crease := 0.0; var seen := {}; var pairs := 0; var worst := 0.0; var apart := 0.0; var where := []; var steep := 0
	for sd in 3:
		var o := Grown.open(Grow.new(100 + sd)); var d := Grown.Draft.new(); d.w = o.world; d.bh = o.world.h.duplicate(); d.noise.seed = 4
		for v in d.w.land.tarn: d.wet[v] = d.w.land.tarn_level[v]
		d.road = [d.w.path(d.w.land.spawn[0], d.w.land.gate)]; d.trace(); d.outline()
		for v: Vector2i in d.bh:
			var a := d.brow(v); if a: seen[a & 262143] = true
			if d.pond(v) > -9 or High.sort(d, v) == 4: continue
			for k in 6:          # a step of one level without a road or a building: a bank without a seam
				var u := Hex.next(v, k); if not d.bh.has(u) or Brow.kind(a, k) != Brow.DOWN or a & Brow.BUILT or d.brow(u) & Brow.BUILT: continue
				var m := Hex.centre(v); var n := Hex.centre(u); steps += 1
				var p: Vector2 = m + Hex.DIRS[k] * Brow.IN; crease = maxf(crease, absf(Hex.LEVEL + Brow.dip(a, p - m, m) - Brow.dip(d.brow(u), p - n, n)))
			for k in 3:
				var u := Hex.next(v, k); if not d.bh.has(u) or d.level(u) != d.level(v) or d.pond(u) > -9 or High.sort(d, u) == 4: continue
				var b := d.brow(u); if a == 0 and b == 0: continue
				pairs += 1; var m := Hex.centre(v); var n := Hex.centre(u); var side := Vector2(-Hex.DIRS[k].y, Hex.DIRS[k].x)
				for i in 9:
					var p: Vector2 = m + Hex.DIRS[k] * Brow.IN + side * (i / 8.0 - 0.5); var pa := Brow.inside(a, p - m, m); var pb := Brow.inside(b, p - n, n)
					var gap := absf(Brow.dip(a, pa, m) - Brow.dip(b, pb, n)); if gap > worst: worst = gap; where = [v, u, i, a, b]
					apart = maxf(apart, (m + pa + Brow.push(a, p - m)).distance_to(n + pb + Brow.push(b, p - n)))
		for q in d.get_children(): q.free()
		d.free()
	ok(pairs > 500, "%d borders between even hexagons looked at, %d kinds of ground" % [pairs, seen.size()])
	ok(worst < 0.02, "both sides of a border are equally high (at most %.3f apart) %s" % [worst, where if worst >= 0.02 else ""])
	ok(steps > 200 and crease < 0.02, "low banks have no seam in their middle (%d steps, at most %.3f)" % [steps, crease])
	ok(apart < 0.03, "and end at the same place (at most %.3f apart)" % apart)
	var w := World.new(); var b := Noted.new(); root.add_child(b); b.setup(w); b.road = [w.path(w.land.spawn[0], w.land.gate)]; b.paving(); await process_frame; await process_frame
	ok(b.told.size() > 1000 and b.wrong().is_empty(), "every piece of the first valley knows its ground (%d pieces, wrong: %s)" % [b.told.size(), b.wrong().slice(0, 4).map(func(q): return q + [w.occ.has(q[1]), b.on_road(q[1]), w.feat.get(q[1], "-"), w.h.get(q[1])])])
	var r := RandomNumberGenerator.new(); r.seed = 5; var cells: Array = w.h.keys().filter(func(v): return w.h[v] >= 0 and w.h[v] < 9 and not b.on_road(v) and not w.feat.has(v))
	for i in 40:
		var v: Vector2i = cells[r.randi() % cells.size()]
		if i % 3 == 2: w.build([v]) if not w.occ.has(v) else w.occ.erase(v); b.nature()
		else: w.h[v] = clampi(w.h[v] + (1 if r.randf() < 0.5 else -1), 0, 9); b.shift(v, func(_x): pass)
		if i % 7 == 6: b.road = [w.path(w.land.spawn[0], w.land.gate)]; b.paving()
		await process_frame
	for i in 90: await process_frame
	var l := b.wrong(); ok(l.is_empty(), "and still after 40 orders to dig, build and pave (wrong: %d %s)" % [l.size(), l.slice(0, 4)])
	print("BROW failures: ", bad); quit(mini(bad, 1))
