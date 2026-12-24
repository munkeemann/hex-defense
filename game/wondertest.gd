extends SceneTree
## Proves that the landmarks change no road, leave room for towers and can be seen, and says what they cost: tools/wondertest.sh
var bad := 0
func ok(c: bool, what: String) -> void:
	if not c: bad += 1
	print("ok   " if c else "BAD  ", what)
func pack(l: Array, i := 0, used := {}) -> int:          # how many of these places fit side by side
	if i >= l.size(): return 0
	var best := pack(l, i + 1, used)
	if best < 4 and not l[i].any(func(u): return used.has(u)):
		var m := used.duplicate(); for u in l[i]: m[u] = true
		best = maxi(best, 1 + pack(l, i + 1, m))
	return best
## Rules only, many runs: every fortress carries towers, every gorge shows its crystals, every bridge has two piers.
func many() -> void:
	var homes := Grow.HOMES.keys(); var rocks := []; var loose_ := []; var gorge := []; var piers := []; var three := 0; var after := 0
	for s in 72:
		var card: String = ["Fortress Rock", "Crystal Gorge", "Broken Bridge"][s % 3]; var g := Grow.new(9100 + s, homes[s % 6], 1 if s / 3 % 2 else -1); var w := World.new(g.first.land)
		for c in (["Long Meadow", card] if s % 2 else [card]):
			var l := g.places(c); if l.is_empty(): continue
			var q: Array = l[(s * 7) % l.size()]; var p := g.add(c, q[0], q[1], q[2]); Grow.join(w, p); Wonders.claim(w, p)
			if c == "Fortress Rock":
				var r: Array = p.extra.ruin; three += int(r.size() == 3 and r.all(func(v): return w.h[v] == w.h[r[0]] and Hex.dist(v, r[0]) < 2)); var top: Array = p.land.h.keys().filter(func(v): return w.h[v] == w.h[r[0]] and Hex.dist(v, r[0]) < 7)
				var spots := []; for v in top: for t in 2: var f := Hex.foot(v, 3, t); if w.misfits("cannon", f).is_empty(): spots.append(f)
				rocks.append(pack(spots)); loose_.append(top.filter(func(v): return w.misfits("archer", [v] as Array[Vector2i]).is_empty()).size())
			elif c == "Crystal Gorge": gorge.append([p.land.crystal.filter(func(v): return Wonders.seen(w, v)).size(), p.land.crystal.size()])
			elif c == "Broken Bridge": piers.append(p.extra.pier.size())
	print("towers of three hexagons side by side on Fortress Rock ", rocks, ", free hexagons ", loose_); ok(three == rocks.size(), "the great tower has its three level hexagons, %d of %d" % [three, rocks.size()]); ok(rocks.min() >= 2, "every rock carries at least two of them (least %d)" % rocks.min())
	print("crystals the player sees, of all ", gorge); ok(gorge.all(func(a): return a[0] * 2 >= a[1]), "at least half the crystals of every gorge are seen"); ok(piers.all(func(n): return n == 2), "every bridge has two piers %s" % [piers])
func _initialize() -> void:
	many()
	if "--many" in OS.get_cmdline_user_args(): print("tests failed: ", bad); quit(mini(bad, 1)); return
	var firm := 0; var stood := 0; var kept := []
	var homes := ["The King's Meadow", "Falls Home", "Twin Shores", "Lake Home", "Castle Rock"]; var cards := ["The Golden Oak", "Broken Bridge", "Fortress Rock", "Rock Steps", "Wide Basin", "Hanging Valley", "Long Meadow", "The Stair", "Crystal Gorge", "Lake beyond the Pass", "The Old Wood", "Two Rivers", "The Narrows", "Twin Tables", "Ford of the Islands"]
	var moved := 0; var roads := 0; var room := []; var bridge := []; var isle := []; var worst := {}; var wrong := 0; var posts := 0; var forks := 0; var stumps := 0; var slabs := 0; var brooks := 0
	for s in 6:
		var g := Grow.new(300 + s, homes[s % homes.size()], 1 if s % 2 else -1); var w := World.new(g.first.land); var ps: Array[Grow.Piece] = [g.first]; var pool := cards.duplicate(); var rng := RandomNumberGenerator.new(); rng.seed = s
		for n in 7:
			var c: String = pool.pop_at(rng.randi() % pool.size()); var l := g.places(c); if l.is_empty(): continue
			var q: Array = l[rng.randi() % l.size()]; var p := g.add(c, q[0], q[1], q[2]); Grow.join(w, p); ps.append(p)
		var before := []; for i in g.mouths(): before.append(Grow.way(w, g.milestones(i)))
		for p in ps: Wonders.claim(w, p)
		var after := []; for i in g.mouths(): after.append(Grow.way(w, g.milestones(i)))
		for i in before.size(): roads += 1; moved += int(before[i] != after[i] or after[i].is_empty())
		var b := Board.new(); root.add_child(b); b.road.assign(after); b.setup(w); var o := Wonders.new(); root.add_child(o); o.setup(b)
		for p in ps:
			var t := Time.get_ticks_usec(); o.take(p); var ms := (Time.get_ticks_usec() - t) / 1000.0; worst[p.card] = maxf(worst.get(p.card, 0.0), ms)
			var free := func(near: Vector2i, r: int) -> int: return p.land.h.keys().filter(func(v): return Hex.dist(v, near) <= r and w.h[v] == w.h[near] and not w.blocked(v) and w.feat.get(v, "") == "" and not b.on_road(v)).size()
			if p.extra.get("ruin"): room.append(free.call(p.extra.ruin[0], 6))
			if p.extra.get("oak"): isle.append(free.call(p.extra.oak[0], 3))
			if p.extra.get("pier"): bridge.append(p.extra.pier.size()); stumps += int(o.get_node("Piece%d" % p.index).get_children().any(func(m): return m is MultiMeshInstance3D and m.multimesh.mesh == o._skins.get(["pier_c", b.tile_mat])))
			if p.card in ["Two Rivers", "Wide Basin", "High Side Valley"] and p.land.h.keys().any(func(v): return b.ways.get(v, []).size() > 2): forks += 1; posts += int(o.get_node("Piece%d" % p.index).get_children().any(func(m): return m is MultiMeshInstance3D and m.multimesh.instance_count == 1))
			for v in p.extra.get("brook", []): brooks += int(b.on_road(v))
			for m in o.get_node("Piece%d" % p.index).get_children():          # standing stones and signposts: on dry firm ground, each of them
				var n: String = "" if not m is MultiMeshInstance3D else "menhir" if m.multimesh.mesh in ["menhir_a", "menhir_b", "ward"].map(func(k): return o._skins.get([k, o.warm_mat("stone")])) else "post" if m.multimesh.mesh == o._skins.get(["waypost", Models.mat("vc")]) else ""
				if n == "": continue
				for v: Vector2i in o.stands: for q in o.stands[v]: if q[0] == m.multimesh: stood += 1; firm += int(o.firm(p, v) and not b.on_road(v))
		var some: Vector2i = o.stands.keys()[0] if o.stands else Vector2i.ZERO          # what grows makes way for a building and comes back
		if o.stands:
			w.occ[some] = 1; o.built(w); wrong += int(not o.hidden.has(some)); w.occ.erase(some); o.built(w); wrong += int(o.hidden.has(some) != b.on_road(some))
		var some_mesh: WeakRef = weakref(o._skins.values()[0]) if o._skins else null; o.free(); b.free(); kept.append(int(some_mesh != null and some_mesh.get_ref() != null))
	ok(moved == 0, "%d roads, moved by landmarks: %d" % [roads, moved]); print("free hexagons on Fortress Rock ", room, ", on the oak's isle ", isle, ", piers per bridge ", bridge, " with a stump in the river ", stumps); print("signposts ", posts, " of ", forks, " forks; roads through high water ", brooks, " hexagons")
	ok(wrong == 0, "things make way for buildings"); ok(firm == stood, "standing stones and signposts on firm dry ground: %d of %d" % [firm, stood]); ok(kept.max() == 0, "the models of a run go when the run goes"); print("ms to lay a piece: ", worst); print("tests failed: ", bad); quit(int(bad > 0))
