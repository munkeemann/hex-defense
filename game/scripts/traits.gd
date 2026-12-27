class_name Traits
## Flying, stealthed, armored (Data.TRAITS): who may aim at whom, and what is left of a blow. A tower's answers: Tower.can (its row, its picks, its commander's skills). And those who help the others: they heal, they raise the fallen (Data.FOES).
## May this tower aim at him? Asked for everybody in reach at every shot, so the common case comes first.
static func may(t: Tower, f: Foe) -> bool: return f.plain or (not f.air or f.pulled or t.knows.has("air")) and (Swim.reaches(t, f) if f.wet else not f.hidden)
## May a blow of this tower touch him at all? A blow that strikes a whole place finds the hidden too, but nobody in the air.
static func meets(t: Tower, f: Foe) -> bool: return t == null and not f.under or t != null and (Swim.reaches(t, f) if f.wet else not f.air or f.pulled or t.knows.has("air"))
## What is left of a blow on his armor. t = null: the castle's bowmen (they do not break it) and the angel and the wyrm (whole = true).
static func through(t: Tower, f: Foe, n: float, whole := false) -> float: return n if whole or not f.armored or f.bare_for > 0.0 or t and t.knows.has("armor") else n * Data.ARMOR
## Does this tower, as it is built today, have the answer to that trait?
static func answers(id: String, trait_: String) -> bool: return Data.TOWERS.has(id) and (trait_ in Data.TOWERS[id].get("can", []) or trait_ in Tower.law_of(id).get("can", []))
## A blow on armor: one that glances off, a grey spark and a dull clank; one that goes through, bright steel. A ray strikes four times a second: not every time.
static func clang(g: Node3D, f: Foe, off: bool) -> void:
	var now := Time.get_ticks_msec(); if now - f.rang < 170: return
	f.rang = now
	if off: g.fx.sparks(f.breast(), Color(0.50, 0.55, 0.64), 4, 2.0, 0.14); g.sfx.play("hit_iron", -16, 0.85)
	else: g.fx.sparks(f.breast(), Color(1.0, 0.96, 0.80), 9, 4.6, 0.26); g.sfx.play("hit_iron", -12.5, 1.3)
const LAST := 4               ## so near the castle everybody sees everybody
## Once a step of the night, after they have walked.
static func step(g: Node3D, dt: float) -> void:
	look(g)
	var any := false; for f: Foe in g.foes: if f.casts: any = true; break
	if not any: g.fallen.clear(); return
	for x: Array in g.fallen.duplicate(): x[0] -= dt; if x[0] <= 0.0: g.fallen.erase(x)
	for f: Foe in g.foes.duplicate():
		if not f.casts or f.dead or f.frozen > 0.0 or f.at_gate: continue
		f.chant += dt; if f.d.has("heals"): heal(g, f, f.d.heals)
		if f.d.has("raises"): raise(g, f, f.d.raises)
## Whom of the stealthed somebody sees; a soldier who has bumped into one shows him to all. All hexagons that are seen are gathered once, then each of them only has to be looked up.
static func look(g: Node3D) -> void:
	var any := false; for f: Foe in g.foes: if f.sneaks: any = true; break
	if not any: return
	var seen := {}; for t: Tower in g.towers.values(): if t.knows.has("sight") and (t.deed == null or t.deed.sees()): seen.merge(t.cells)
	if Sites.held: seen.merge(Sites.eyes(g))
	var home: Vector2i = g.w.land.castle; var far: int = maxi(LAST, int(Skills.number(g, "vigil", 0)))
	for f: Foe in g.foes:
		if not f.sneaks: continue
		var h := not seen.has(f.cell) and Hex.dist(f.cell, home) > far and f.duel == null and not f.woes.has("shown"); if h == f.hidden: continue
		f.hidden = h
		if not h: g.entered.append(f.cell)          # towers that sleep because nobody they see came near look again
		if g.quiet or not f.model: continue
		f.cloak(h); if not h: g.fx.flash(f.breast(), Color(0.75, 0.88, 1.0), 1.7 * f.size, 0.22); g.fx.ring(f.position, Color(0.70, 0.84, 1.0, 0.8), 0.9 * f.size + 0.3, 0.4)
const GREEN := Color(0.32, 1.0, 0.50)
## The shaman: everybody round him who bleeds gets a share of his health back.
static func heal(g: Node3D, f: Foe, d: Dictionary) -> void:
	if f.chant < d.every: return
	var l: Array = g.foes.filter(func(o): return o != f and not o.dead and o.hp < o.full and not o.woes.has("shut") and Hex.dist(o.cell, f.cell) <= d.near); if l.is_empty(): return          # he waits until there is somebody
	f.chant = 0.0; for o: Foe in l: o.hp = minf(o.full, o.hp + o.full * d.share)
	if g.quiet or f.hidden: return
	Voices.say(g, f, "taunt")
	g.fx.ring(f.position, Color(GREEN, 0.75), 0.9 + d.near * 1.3, 0.55); l.sort_custom(func(a, b): return a.at.distance_squared_to(f.at) < b.at.distance_squared_to(f.at))
	for o: Foe in l.slice(0, 5): thread(g, f, o.breast()); if not o.hidden: g.fx.sparks(o.breast(), GREEN, 4, 1.4, 0.16)
## A thin green line from him who does it to him for whom it is done: whoever sees it knows whom to strike first.
static func thread(g: Node3D, f: Foe, to: Vector3) -> void:
	var a := f.breast() + Vector3(0, f.size * f.drawn * 0.5, 0); g.fx.streak([a, a.lerp(to, 0.5) + Vector3(0, 0.35 + a.distance_to(to) * 0.08, 0), to], Color(GREEN, 0.85), 0.05, 0.16, 0.38)
## Who fell on the ground lies there for a while: [seconds, hexagon, his road, how far on it, his side of it, his gate, his pace on it].
const LIES := 9.0
static func fell(g: Node3D, f: Foe) -> void:
	if f.woes.has("shut") or f.air or f.wet or f.kind == "skeleton" or f.d.has("raises") or g.w.h.get(f.cell, -9) < -1 or f.at_gate or f.tag == "boss" or not g.foes.any(func(o): return o.casts and o != f): return
	if f.d.get("float", false) and range(f.i, f.path.size()).any(func(k): return g.w.level_on(f.path, k) < -1): return          # he floated: his bones would have to walk through deep water
	g.fallen.append([LIES, f.cell, f.path, f.i, f.s, f.lane, f.from, f.haste])
## The necromancer: the last who fell near him stands up where he fell, as a skeleton, and walks on.
static func raise(g: Node3D, f: Foe, d: Dictionary) -> void:
	if f.chant < d.every or f.raised >= d.most or g.state != g.NIGHT: return
	for k in range(g.fallen.size() - 1, -1, -1):
		var x: Array = g.fallen[k]; if Hex.dist(x[1], f.cell) > d.near: continue
		g.fallen.remove_at(k); f.chant = 0.0; f.raised += 1; stand_up(g, d.what, x, f); return
static func stand_up(g: Node3D, kind: String, x: Array, by: Foe) -> void:
	var f := Foe.new(); g.add_child(f); f.setup(kind, x[2], g.tough()); f.from = x[6]; if g.run: g.run.arm(f, [0.0, kind, x[6], 1.0, "", ""])
	f.haste = x[7]; f.i = x[3]; f.s = x[4]; f.lane = x[5]; f.cell = x[1]; f.frozen = 0.7; f.reels = true; f.place(g); g.foes.append(f); g.total += 1; g.risen += 1
	if g.quiet: return
	Voices.say(g, by, "taunt"); Voices.say(g, f, "enter"); thread(g, by, f.position + Vector3(0, 0.3, 0)); g.fx.ring(f.position, GREEN, 1.0, 0.5); g.fx.dust(f.position, 6, 0.22, Color("6c6a58")); f.model.position.y = -f.size; f.create_tween().tween_property(f.model, "position:y", 0.0, 0.6).set_ease(Tween.EASE_OUT)
