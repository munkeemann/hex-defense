extends RefCounted
## For the pictures (runshow.gd, foes<n>, --fifty): one of the bosses on the road before the towers, a common troll before him and a champion behind him, for the size.
##   --who=siege_turtle [--at=0.7 of the road] [--zoom=16] [--hour=day] [--do=rage | shut | call | blow | fall] [--secs=0.5 after it] [--river=1: he comes by the water] [--alone=1]
static func arg(n: String, d: String) -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--%s=" % n): return a.get_slice("=", 1)
	return d
static func put(g: Node3D, kind: String, gate: int, x: float, boss := "") -> Foe:
	var f := Foe.new(); g.add_child(f); f.setup(kind, g.way(gate, Data.FOES[kind].climb), 30.0); f.from = gate; if boss: g.run.arm(f, [0.0, kind, gate, 1.5, Kings.ALL[boss].name, "boss"])
	f.haste = PackedFloat32Array(); f.i = clampi(int(x), 0, f.path.size() - 2); f.s = fposmod(x, 1.0); f.cell = f.path[f.i]; f.lane = 0.0; if Data.FOES[kind].climb == Swim.SWIM: Swim.enters(g, f); f.sink = -Swim.depth(f)
	f.place(g); g.foes.append(f); return f
static func stage(g: Node3D, key: String, at: float) -> void:
	g.foes.map(func(f): f.queue_free()); g.foes.clear(); g.queue.clear(); g.queue.append([9999.0, "goblin", 0]); g.state = g.NIGHT; Kings.forced = key; g.run._plans.clear(); g.run.boss_came = 0; for t: Tower in g.towers.values(): t.cool = 99.0
	if arg("hour", "") == "day": g.set_night(0.0)
	var K: Dictionary = Kings.ALL[key]; var gate := 0; var kind: String = K.kind; if K.has("swims") and arg("river", "") and Swim.river(g.run, range(g.w.land.spawn.size())) >= 0: gate = Swim.river(g.run, range(g.w.land.spawn.size())); kind = K.swims
	var mid: float = (Swim.shore(g, gate) if kind != K.kind else g.way(gate, Data.FOES[kind].climb).size()) * at; var l: Array = []
	for i in K.get("many", 1): l.append(put(g, kind, gate, mid - 1.5 * i, key))
	if kind == K.kind and arg("alone", "") == "" and not "air" in Data.traits(kind): put(g, "troll", gate, mid + 1.6); put(g, "champion", gate, mid - 1.5 * l.size() - 0.2)
	for i in 24: g.step(0.05); for f: Foe in l: f.woes.shown = 9.0 if arg("seen", "1") == "1" else 0.0; if arg("seen", "1") == "0": f.woes.erase("shown")
	var f: Foe = l[-1]
	match arg("do", ""):
		"rage", "fall": l[0].hurt(1e9, g)
		"shut": f.hurt(f.full * 0.2, g)
		"call": if key == "drowned_king": f.court.calls = 0; Kings.file(key).calls(g, f)
		"blow": f.now = ""; f.play("attack")
	g.fly_to(f.position); print("ON STAGE: ", key, " size ", f.size, " kind ", f.kind, " at ", f.i, " of ", f.path.size())
	if arg("do", ""): for i in int(float(arg("secs", "0.5")) * 20): g.step(0.05)
