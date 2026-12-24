extends RefCounted
## The Red Thane's pictures: words in the names of demo.gd's shots, MORE="--commander=thane" tools/shot.sh night2keghand,night2kegstand,night2kegblast,night2drumhand,night2drums,day2hill
static func pose(g: Node3D, s: String) -> void:
	var d: Node = g.get_children().filter(func(n): return n.has_method("snap")).front(); var road: Array = g.w.path(g.w.land.spawn[0], g.w.land.gate)
	var eye := func(at: Vector3, far: float) -> void: g.want = Vector3(at.x, 0, at.z); g.want_zoom = far; g.look = g.want; g.zoom = far; g.aim_camera(1.0)
	if s.contains("tip"): return
	if s.contains("hill"): eye.call(g.marshal.position, 11.0); g.hud.unsay(); return
	for k in g.power: g.power[k] = 0.0
	if s.contains("drum"):
		var l: Array = Thane.best(g); var v: Vector2i = l[0] if l else g.towers.keys()[0]
		if s.contains("tower"): v = g.towers.values().back().cell          # the drums set on a tower itself
		if s.contains("water"): var wet: Array = g.w.h.keys().filter(func(u): return g.w.h[u] < 0 and g.w.h.has(Hex.next(u, 0))); wet.sort_custom(func(a, b): return Hex.dist(a, v) < Hex.dist(b, v)); v = wet[0]
		eye.call(g.w.pos(v), 24.0)
		if s.contains("hand"): g.hold("frenzy"); g.hover = v; g.set_process(false); g.refresh_marks(); g.hud.tick(0.1); return
		g.cast("frenzy", v); await d.sleep(0.45); g.set_process(false); Engine.time_scale = 0.02; g.fx.shake = 0.0; g.hud.tick(0.1); return
	if not s.contains("keg"): return
	var on: Array = g.foes.filter(func(f): return not f.dead and not f.air and f.i + 3 < f.path.size()); on.sort_custom(func(a, b): return a.progress() < b.progress()); var v: Vector2i = on[on.size() / 2].path[on[on.size() / 2].i + 2] if on else road[8]; eye.call(g.w.pos(v), 20.0)
	if s.contains("hand"): g.hold("keg"); g.hover = v; g.set_process(false); g.refresh_marks(); g.hud.tick(0.1); return
	g.cast("keg", v); await d.sleep(0.42); if s.contains("stand"): g.set_process(false); Engine.time_scale = 0.02; g.hud.tick(0.1); return
	for k in 500:
		if g.kegs.is_empty() or g.kegs[v].age > 0.3 and g.foes.any(func(f): return not f.dead and not f.air and Hex.dist(f.cell, v) <= 1): break
		g.step(0.02)
	await d.frames(2); if g.kegs.has(v): Thane.blow_up(g, v)          # after a fresh frame: the long one before would swallow the fire
	await d.sleep(0.13 if s.contains("blast") else 1.4); g.set_process(false); Engine.time_scale = 0.02; g.fx.shake = 0.0; g.aim_camera(1.0); g.hud.tick(0.1)
