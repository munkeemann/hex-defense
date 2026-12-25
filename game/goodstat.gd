extends SceneTree
## What the lands bring: tools/goods.sh stat [--seeds=40 --from=1 --goods=no: as before 25 December 2026]
##   for the home and for each land: golden hexagons, places for a farm on wheat, on bare floor, springs, forest, rock faces, places for mines (two faces) and camps (two trees), room for big towers
##   and whole runs of five lands for one who chooses for goods, one who takes any, one who only looks at defense
var arg := {}
func _init() -> void:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--"): arg[a.trim_prefix("--").get_slice("=", 0)] = a.get_slice("=", 1)
	Grow.gifts = PackedStringArray(Data.GIFTS.keys()); var by := {}; var runs := {}; var trade := [0, 0, 0, 0]; var few := {"wheat": [0, 0], "crystal": [0, 0]}
	for s in range(int(arg.get("from", "1")), int(arg.get("from", "1")) + int(arg.get("seeds", "40"))):
		for how in ["seeks", "any", "defends"]:
			var g := Grow.new(s); if arg.get("goods", "") != "no": g.enrich()
			g.sites = true; var w := World.new(g.first.land); w.loose = true; var r := RandomNumberGenerator.new(); r.seed = s * 77; var sum := count(g, g.first, w); if how == "any": note(by, "HOME", sum)
			var had := [sum.springs]; var gold := [sum.on_wheat]; var bare := [sum.on_floor]; var wealth := [sum.wheat]
			for k in 5:
				var off := Array(g.offers()); var l := off.map(func(c): var q: Array = g.places(c)[0]; return [g.describe(c, q[0], q[1], q[2]), q])
				if how == "any":
					trade[0] += 1; trade[1] += int(off.any(Goods.strong) and off.any(Goods.rich)); trade[2] += int(l.any(func(x): return x[0].crystal > 1)); trade[3] += int(l.any(func(x): return x[0].get("wheat", 0) >= Goods.PATCH))
					var want := Goods.short(g); if want: few[want][0] += 1; few[want][1] += int(l.any(func(x): return x[0].get(want, 0) >= (Goods.PATCH if want == "wheat" else 2)))
				var c: Array = l[r.randi() % l.size()]
				if how != "any": var top := -INF; for x in l: var v: float = (x[0].get("wheat", 0) / 7.0 + x[0].crystal * 1.0) if how == "seeks" else float(Goods.strong(x[0].card)) + r.randf() * 0.5 - 0.1 * (x[0].get("wheat", 0) / 7.0 + x[0].crystal); if v > top: top = v; c = x
				var p := g.add(c[0].card, c[1][0], c[1][1], c[1][2]); Grow.join(w, p); var n := count(g, p, w); n.room3 = c[0].room3; n.room7 = c[0].room7; n.stone3 = c[0].stone; if how == "any": note(by, p.card, n)
				for q in ["springs", "wheat", "on_wheat", "on_floor"]: sum[q] += n[q]
				had.append(sum.springs); gold.append(sum.on_wheat); bare.append(sum.on_floor); wealth.append(sum.wheat)
			note(runs, how, {"springs": sum.springs, "wheat": sum.wheat, "on_wheat": sum.on_wheat, "on_floor": sum.on_floor, "no_spring": range(6).filter(func(d): return had[d] < d + 1).size() / 6.0, "ever": float(range(6).any(func(d): return had[d] < d + 1)), "no_farm": range(6).filter(func(d): return gold[d] < d / 2 + 1).size() / 6.0, "s_day1": had[0], "s_day5": had[2], "s_day11": had[5], "w_day5": wealth[2], "w_day11": wealth[5]})
	print("LAND                   n  wheat farms(wheat) farms(floor) springs forest mines camps  3hex 7hex"); var keys := by.keys(); keys.sort()
	for k in keys: var q: Dictionary = by[k]; print("%-22s %2d %5.1f %8.1f %11.1f %9.1f %6.1f %5.1f %5.1f %5.1f %4.1f" % [k, q.n, m(q, "wheat"), m(q, "on_wheat"), m(q, "on_floor"), m(q, "springs"), m(q, "forest"), m(q, "mines"), m(q, "camps"), m(q, "room3"), m(q, "room7")])
	print("\nA RUN OF FIVE LANDS (wants a well more with every land, and a farm on wheat with every second one)")
	for k in runs: var q: Dictionary = runs[k]; print("%-8s springs %.1f (day 1: %.1f, day 5: %.1f), golden hexagons %.1f (day 5: %.1f), farms on wheat %.1f, on bare floor %.0f | mornings without a free spring %d%%, runs in which that ever happened %d%%, mornings without a field for the next farm %d%%" % [k, m(q, "springs"), m(q, "s_day1"), m(q, "s_day5"), m(q, "wheat"), m(q, "w_day5"), m(q, "on_wheat"), m(q, "on_floor"), 100 * m(q, "no_spring"), 100 * m(q, "ever"), 100 * m(q, "no_farm")])
	print("\nchoices %d: a strong and a rich land in %d, two springs or more in one of them %d, a whole field in one of them %d; short of wheat %d times and offered %d times, short of springs %d, offered %d" % (trade + few.wheat + few.crystal)); quit()
func m(q: Dictionary, k: String) -> float: return q.get(k, 0.0) / maxf(q.n, 1)
func note(to: Dictionary, k: String, n: Dictionary) -> void: var q: Dictionary = to.get_or_add(k, {"n": 0}); q.n += 1; for x in n: q[x] = q.get(x, 0.0) + float(n[x])
## Places side by side, by the rules of the game; the road and the hexagons beside it count as taken.
func count(g: Grow, p: Grow.Piece, w: World) -> Dictionary:
	var road := Sites._road(g, p); var gold := {}; for v in p.extra.field: gold[v] = true
	var good := func(v: Vector2i) -> bool: return road.get(v, 9) > 0 and w.feat.get(v, "") == "" and w.h[v] >= 0 and not w.steep(v) and not v in p.site.get("cells", [])
	var some := func(worth: Callable, least: int, apart: int) -> int:
		var l := []; for v in p.land.h: if good.call(v): var n: int = worth.call(v); if n >= least: l.append([n, v])
		l.sort_custom(func(a, b): return a[0] > b[0]); var on := []; for q in l: if on.all(func(u): return Hex.dist(u, q[1]) >= apart): on.append(q[1])
		return on.size()
	return {"wheat": gold.size(), "springs": p.land.crystal.size(), "forest": p.land.forest.size(), "on_wheat": some.call(func(v): return range(6).filter(func(d): return gold.has(Hex.next(v, d))).size() if gold.has(v) else 0, 4, 2), "on_floor": some.call(func(v): return int(w.h[v] == 0), 1, 2),
		"mines": some.call(func(v): return w.faces(v), 2, 2), "camps": some.call(func(v): return w.near(v, func(u): return w.feat.get(u, "") == "forest"), 2, 2)}
