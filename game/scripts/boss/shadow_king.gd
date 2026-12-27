extends RefCounted
## THE SHADOW KING: he has little health, but as long as nobody sees him he runs, faster than anybody else of the Horde, and nobody strikes him; his cloak hides those beside him, too ("cloak" in kings.gd). As soon as a tower with sight, or a soldier, has him he is slow and every blow bites deep. So a few eyes along the road are worth more than any number of bows. That everybody is seen before the castle walls does not slow him.
const HOLDS := 3.0           ## so many seconds he stays slow and weak after the last look at him
const SLOW := 0.4            ## of his pace
const DEEP := 2.5           ## times the harm
const EVERY := 10.0           ## unseen he must draw breath every so many seconds: then for
const BREATH := 1.0          ## seconds all see him. Whoever has no eyes at all has a hard night, not a hopeless one
static func begin(_g: Node3D, f: Foe) -> void: f.court.pace = f.speed; f.court.caught = 0.0
static func seen(g: Node3D, f: Foe) -> bool: return f.woes.has("shown") and f.court.get("breath", 0.0) <= 0.0 or f.duel != null and f.held() or g.towers.values().any(func(t): return t.knows.has("sight") and t.cells.has(f.cell) and (t.deed == null or t.deed.sees()))
static func weak(_g: Node3D, f: Foe, _t: Tower) -> bool: return f.court.get("caught", 0.0) > 0.0
static func felt(g: Node3D, f: Foe, t: Tower, n: float) -> float: return n * DEEP if weak(g, f, t) else n
static func step(g: Node3D, f: Foe, dt: float) -> void:
	if f.court.caught <= 0.0: f.court.air = f.court.get("air", 0.0) + dt; if f.court.air >= EVERY: f.court.air = 0.0; f.woes.shown = maxf(f.woes.get("shown", 0.0), BREATH); f.court.breath = BREATH
	f.court.breath = f.court.get("breath", 0.0) - dt
	var was: bool = f.court.caught > 0.0; f.court.caught = HOLDS if seen(g, f) else f.court.caught - dt; var now: bool = f.court.caught > 0.0
	if now != was: f.speed = f.court.pace * (SLOW if now else 1.0)
	if g.quiet: return
	if now and not was: g.fx.ring(f.position, Color(1.0, 0.85, 0.4, 0.9), 2.4, 0.6); g.fx.sparks(f.breast(), Color(1.0, 0.9, 0.55), 12, 4.0, 0.22)
	if not f.hidden: return
	f.court.dusk = f.court.get("dusk", 0.0) - dt; if f.court.dusk > 0.0: return          # a ring of dusk goes out from him, as wide as his cloak reaches: so one knows where he is
	f.court.dusk = 1.1; g.fx.ring(f.position + Vector3(0, 0.05, 0), Color(0.42, 0.36, 0.85, 0.6), Kings.TRICKS.cloak.near * 1.75, 1.3)
