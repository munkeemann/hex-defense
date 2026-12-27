extends RefCounted
const Followers := preload("res://scripts/boss/followers.gd")
## THE SIEGE TURTLE: a fort on its back with three orcs in it. With every sixth of its health it halts and draws in: as long as it stands still like that, also when somebody else has stopped it with ice or a stagger, little gets through the shell, except heavy blows. Then it walks on, at least as far as the next sixth, so it never stands for ever. While it walks the shell is open: small blows glance off less, but they do. Who keeps stopping it helps it. When it falls the three climb down and go on.
## While it fights a soldier or beats at a wall its head is out and the shell open.
const PARTS := 6             ## a halt after each sixth of its health: five at most
const REST := 3.0            ## seconds
const DEEP := 0.7            ## a heavy blow, shell open or shut: the armor does not count, and with Kings.MORE it is 1.2 times the harm
const GLANCE := 0.6          ## of all the small ones, which glance off while it walks,
const SHELL := 0.2           ## and of the same as long as it is shut
const CREW := 3
const BIG := 1.2             ## times the size its model was made in
const OPENS := 0.55          ## so long the doors take
static func begin(_g: Node3D, f: Foe) -> void: f.gait = 0.28 * BIG; f.grown *= BIG; f.model.scale *= BIG; f.court.halts = mini(PARTS - 1, int((1.0 - f.hp / f.full) * PARTS + 0.001))          # (whoever comes with last night's wounds has had those halts)
static func shut(f: Foe) -> bool: return f.frozen > 0.0
static func felt(g: Node3D, f: Foe, t: Tower, n: float) -> float:
	if t and Kings.is_so("heavy", t.id): return n * DEEP / Traits.through(t, f, 1.0)
	if not shut(f): return n * GLANCE
	if not g.quiet and f.court.get("rang", 0.0) <= 0.0: f.court.rang = 0.35; g.fx.sparks(f.breast(), Color(1.0, 0.9, 0.6), 5, 2.6, 0.16); g.sfx.play("clank", -14, 0.7)
	return n * SHELL
static func step(g: Node3D, f: Foe, dt: float) -> void:
	f.court.rang = f.court.get("rang", 0.0) - dt
	var due := mini(PARTS - 1, int((1.0 - f.hp / f.full) * PARTS))
	if due > f.court.halts and not f.at_gate and not f.held(): f.court.halts = due; f.frozen = maxf(f.frozen, REST); f.reels = true; f.woes.free = maxf(f.woes.get("free", 0.0), f.frozen + Blows.FREE); f.woes.shook = f.woes.free          # nobody stops it again before it has walked a little
	if g.quiet or not f.ap: return
	if shut(f):
		if not f.court.get("in", false): f.court["in"] = true; f.now = ""; f.play("shake"); g.fx.dust(f.position, 8, 0.35); g.sfx.play("clank", -8, 0.55)
		elif f.frozen < OPENS and not f.court.get("opens", false) and f.court.get("long", 0.0) > OPENS: f.court.opens = true; f.ap.play("open", 0.05)
		f.court["long"] = f.court.get("long", 0.0) + dt
	elif f.court.get("in", false): f.court["in"] = false; f.court.opens = false; f.court["long"] = 0.0
static func fell(g: Node3D, f: Foe) -> void:
	for n: Node3D in f.model.find_children("Crew*", "MeshInstance3D", true, false): n.visible = false
	for k in CREW:
		var o: Foe = Followers.add(g, f, "orc", f.i, clampf(f.s - 0.25 + 0.25 * k, 0.05, 0.95), [-0.27, 0.0, 0.27][k], 0.8 + 0.2 * k); if g.quiet: continue
		o.model.position.y = 1.5; o.create_tween().tween_property(o.model, "position:y", 0.0, 0.5).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD)
