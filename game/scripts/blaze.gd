class_name Blaze
extends MultiMeshInstance3D
## Everything a blow throws about, in one batch that is drawn with one call however much is going on (blaze.gdshader): each spark, puff, ring and scorched spot is told once where, how fast and how long, and nobody moves it after that. The oldest make room for the new ones.
## Fx holds the only one (Fx.blaze); what a blow looks like is put together here, so that every kind of attack has one clear picture. Dice of its own: nothing here may change a match.
enum { SPARK, PUFF, STAR, RING, SCORCH, RIME, CRACK, CHIP, ICE, WISP, COIN, POOL, TRAIL, BOLT, SHAFT, JET, SHADE, BILLOW, TONGUE, SWIRL }
const MANY := 2200
const WHITE := Color(1.0, 0.74, 0.30)          ## white-gold
const FIRE := Color(1.0, 0.42, 0.10)
const FROST := Color(0.42, 0.80, 1.0)
const HUES := {"white": WHITE, "red": Color(1.0, 0.36, 0.10), "blue": Color(0.20, 0.72, 1.0), "green": Color(0.50, 0.95, 0.28), "black": Color(0.62, 0.28, 1.0)}
var next := 0
var until := 0.0
var mute := false             ## the fast play-test draws nothing (Fx.quiet)
var now := 0.0
var paint: ShaderMaterial
var dice := RandomNumberGenerator.new()
var was := {}                 ## [what, where] -> when it was last there: blows that fall close together are one picture

func _init() -> void:
	paint = ShaderMaterial.new(); paint.shader = load("res://shaders/blaze.gdshader"); paint.render_priority = 2; material_override = paint; var q := MultiMesh.new(); q.transform_format = MultiMesh.TRANSFORM_3D; q.use_colors = true; q.use_custom_data = true; q.mesh = QuadMesh.new(); q.instance_count = MANY; multimesh = q; dice.seed = 4
	for i in MANY: q.set_instance_transform(i, Transform3D(Vector3.ZERO, Vector3(-9, 0.001, 0), Vector3.ZERO, Vector3.ZERO))
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; custom_aabb = AABB(Vector3(-900, -30, -900), Vector3(1800, 90, 1800)); visible = false; name = "Blaze"
func _process(dt: float) -> void:
	if not visible: return
	now += dt; paint.set_shader_parameter("now", now); thick = maxf(thick - dt / maxf(Engine.time_scale, 0.2) * CALMS, 0.0)
	if now > until: visible = false; was.clear(); thick = 0.0
## In the thick of a late night a hundred blows fall in a second. What makes each of them readable (the shot, its star, its crack) is always drawn; crumbs, sparks and dust are then fewer each: it costs less, and one still sees who stands in it.
const CALMS := 900.0          ## so many cards a second (of a clock, also at triple speed) are told in full
const ROOM := 160.0           ## and so many at once
var thick := 0.0
func few(n: int) -> int: return n if thick <= ROOM else maxi(ceili(n * ROOM / thick), 1)
## falls = how it falls, air = how the air holds it, long = see the shader, a and b: numbers of its own
func add(what: int, at: Vector3, v: Vector3, life: float, size: float, c: Color, falls := 0.0, air := 0.0, long := 0.0, a := 0.0, b := 0.0, late := 0.0) -> void:
	if mute: return
	var q := multimesh; q.set_instance_transform(next, Transform3D(v, Vector3(now + late, life, size), Vector3(falls, air, long), at)); q.set_instance_color(next, c); q.set_instance_custom_data(next, Color(what, dice.randf(), a, b)); next = (next + 1) % MANY; thick += 1.0; until = maxf(until, now + late + life); visible = true
func any(r: float) -> Vector3: return Vector3(dice.randf_range(-r, r), dice.randf_range(-r, r), dice.randf_range(-r, r))
func some(a: float, b: float) -> float: return dice.randf_range(a, b)
## A handful thrown out of one place: up = how much more upwards than aside.
func fling(what: int, at: Vector3, n: int, speed: float, up: float, life: float, size: float, c: Color, falls := 0.0, air := 1.0, long := 0.0, a := 0.0, box := 0.08) -> void:
	for i in few(n):
		var w := dice.randf() * TAU; var v := Vector3(cos(w), 0, sin(w)) * some(0.2, 1.0); v.y = up * some(0.3, 1.0)
		add(what, at + v * box, v * speed * some(0.55, 1.0), life * some(0.65, 1.0), size * some(0.6, 1.0), c, falls, air, long, a)
## The same thing in the same place a moment ago? Then it need not be drawn once more.
func again(what: String, at: Vector3, secs := 0.10, wide := 1.2) -> bool:
	var k := [what, roundi(at.x / wide), roundi(at.z / wide)]; if was.size() > 300: was.clear()
	if now - was.get(k, -9.0) < secs and visible: return true
	was[k] = now; return false

# ------------------------------------------------------------------ whose blow it is
static var _whose := {}
## The colour of the commander a tower belongs to; the towers of all of them strike in white-gold.
static func hue(id: String) -> Color:
	if _whose.is_empty(): for who: String in Commanders.ALL: var d: Dictionary = Commanders.ALL[who]; for t: String in d.get("towers", []): _whose[t] = HUES.get(d.colors[0], WHITE) if not _whose.has(t) else WHITE
	return _whose.get(id, WHITE)
static func of(t) -> Color: return hue(t.id) if is_instance_valid(t) else WHITE
## How much is made of a blow: 0.8 for the smallest tower, 1.9 for a colossus, and half as much again on level IV as on level I.
const GRADE := [1.0, 1.0, 1.14, 1.30, 1.52]
static func grade(t) -> float: return 1.0 if not is_instance_valid(t) else GRADE[mini(t.lvl, 4)]
static func weight(t) -> float: return 0.8 if not is_instance_valid(t) else clampf((0.66 + 0.14 * t.foot.size()) * grade(t), 0.8, 1.9)
## A flash of so many seconds: at double and triple speed it lasts a little longer in the time of the game, or nobody would see it.
static func brief(secs: float) -> float: return secs * sqrt(maxf(Engine.time_scale, 1.0))

# ------------------------------------------------------------------ the pictures
## A shot is on its way: a short bright tail behind it, one card that knows the whole arc.
func trail(from: Vector3, to: Vector3, high: float, secs: float, c: Color, wide := 0.16, tail := 0.10, behind := 0.0) -> void: add(TRAIL, from, to - from, secs + tail, wide * 2.0, c, high, tail, -behind, secs, secs + tail)
## The wake of something fast along a line of several points: one piece after the other lights up and goes out again.
func wake(pts: Array, c: Color, wide: float, secs: float, after: float) -> void:
	if pts.size() == 3:          # there and back over a middle: a round bow, or simply straight
		var a: Vector3 = pts[0]; var b: Vector3 = pts[2]; var bow: Vector3 = pts[1] - (a + b) * 0.5; pts = [a, b] if bow.length() < 0.15 else range(6).map(func(i): var u: float = i / 5.0; return a.lerp(b, u) + bow * 4.0 * u * (1.0 - u))
	elif pts.size() > 10: var all := pts; pts = range(10).map(func(i): return all[roundi(i * (all.size() - 1) / 9.0)])
	var long := 0.0; for i in pts.size() - 1: long += (pts[i] as Vector3).distance_to(pts[i + 1])
	var gone := 0.0; for i in pts.size() - 1: var a: Vector3 = pts[i]; var b: Vector3 = pts[i + 1]; var s := maxf(secs * a.distance_to(b) / maxf(long, 0.01), 0.004); add(TRAIL, a, b - a, s + after, wide * 1.6, c, 0.0, after, 1.0, s, s + after, gone); gone += s
## The arrow or the quarrel itself. Nobody makes a model for it and nobody moves it: it knows its way like its trail.
func shaft(from: Vector3, to: Vector3, high: float, secs: float, c: Color, k: float, heavy: bool) -> void: add(SHAFT, from, to - from, secs, (0.15 if heavy else 0.12) * k * 2.0, c, high, 0.0, (0.78 if heavy else 0.72) * k, secs, float(heavy))
## One that found nobody, or went through him: it stands in the ground and quivers. Never more than so many at a time.
const STAND := 26
var stands := PackedFloat32Array()
func stand(at: Vector3, way: Vector3, c: Color, k: float, heavy: bool) -> void:
	while stands and stands[0] < now: stands.remove_at(0)
	if stands.size() >= STAND or again("stand", at, 0.5, 0.45): return
	var secs := 3.2 if heavy else 2.4; stands.append(now + secs); add(SHAFT, at - Vector3(0, 0.12, 0), way, secs, (0.11 if heavy else 0.10) * k * 2.0, c, 0.0, 0.0, (0.58 if heavy else 0.52) * k, 0.0, float(heavy)); fling(CHIP, at, 2, 1.1, 1.8, 0.4, 0.11 * k, Color("6b5240"), 9.0, 0.2)
## It leaves the hand or the mouth: a jet the way it flies. The heavy ones push smoke out behind them.
func muzzle(at: Vector3, way: Vector3, c: Color, k: float, heavy: bool) -> void:
	way = way.normalized(); add(JET, at, way * (1.25 if heavy else 0.70) * k, brief(0.15 if heavy else 0.11), (0.20 if heavy else 0.14) * k * 2.0, Color(c, 0.85) if heavy else Color(c, 0.75))
	if not heavy or again("muzzle", at, 0.05, 0.5): return
	add(STAR, at, Vector3.ZERO, brief(0.12), 1.05 * k, c)
	for i in few(2): add(PUFF, at, (way * some(0.4, 1.6) + any(0.5)) * k, some(0.45, 0.70), some(0.30, 0.45) * k, Color(0.86, 0.78, 0.64, 0.38), -0.5, 2.2)
	for i in few(3): add(SPARK, at, (way * some(3.0, 6.0) + any(1.4)), some(0.16, 0.30), 0.15 * k, c, 5.0, 1.5, 0.16)
## An engine throws: it jumps on its ground, dust runs out from under it, and crumbs fly after the stone.
func heave(at: Vector3, foot: Vector3, way: Vector3, r: float, c: Color, k: float) -> void:
	if again("heave", foot, 0.08): return
	var m := few(8); for i in m: var w := i * TAU / m + some(-0.5, 0.5); var o := Vector3(cos(w), 0, sin(w)); add(PUFF, foot + o * r * 0.7 + Vector3(0, 0.15, 0), o * some(0.6, 2.2) * r + Vector3(0, some(0.3, 0.8), 0), some(0.5, 0.9), some(0.35, 0.80) * k, Color(0.78, 0.70, 0.56, 0.60), -0.3, 2.6)
	way = way.normalized(); add(JET, at, (way + Vector3(0, 0.5, 0)).normalized() * 1.2 * k, brief(0.16), 0.24 * k * 2.0, Color(c.lerp(Color("ffe6b8"), 0.4), 0.55)); fling(CHIP, at, 4, 2.2, 1.6, 0.6, 0.13 * k, Color("8f8a86"), 10.0, 0.2)
## What a heavy stone loses on its way: dust that hangs in the air where it has been, and crumbs. All of it is told at once when it leaves, each puff its own moment.
func shed(from: Vector3, to: Vector3, high: float, secs: float, size: float, c: Color, hot := false) -> void:
	var n := clampi(int((from.distance_to(to) + high) / (size * 0.75)), 4, 16); n = maxi(few(n), 4); for i in n:
		var u := (i + some(0.2, 0.8)) / n; var p := from.lerp(to, u) + Vector3(0, sin(u * PI) * high, 0)
		if hot: add(BILLOW, p + any(0.06), Vector3(0, 0.4, 0) + any(0.15), some(0.45, 0.70), size * some(0.8, 1.2), Color(c, 0.9), -0.4, 1.0, 0.0, 0.85, 0.0, u * secs)
		else: add(PUFF, p + any(0.06), Vector3(0, 0.12, 0) + any(0.12), some(0.55, 0.85), size * some(0.75, 1.15), c, 0.15, 1.0, 0.0, 0.0, 0.0, u * secs)
		if i % 3 == 1: add(SPARK if hot else CHIP, p, any(0.6), 0.5, 0.13, c if hot else Color("8f8a86"), 9.0, 0.2, 0.10, 0.0, 0.0, u * secs)

# ------------------------------------------------------------------ whom it strikes decides what one sees
enum { FLESH, IRON, BONE, WET }
var matter := FLESH          ## of whoever the next prick is for (Fx.meets)
static func made_of(f: Foe) -> int: return IRON if f.armored and f.bare_for <= 0.0 or f.shield > 0 else WET if f.wet else BONE if f.kind in ["skeleton", "lich", "necromancer"] else FLESH
const STEEL := Color(0.80, 0.90, 1.0)
## An arrow, a quarrel, a spear strikes: through flesh it drives dust and scraps of leather out behind him, from iron sparks spray back to where it came from, bone splinters, water spurts.
func prick(at: Vector3, away: Vector3, c: Color, k := 1.0) -> void:
	var what := matter; matter = FLESH; if again("prick", at, 0.06, 0.7): return
	away = away.normalized() if away.length() > 0.01 else Vector3.UP; var out := Vector3(away.x, 0.0, away.z)
	match what:
		IRON:
			add(STAR, at, Vector3.ZERO, brief(0.14), 1.25 * k, STEEL); add(JET, at, (Vector3(0, 0.8, 0) - out).normalized() * 0.95 * k, brief(0.13), 0.42 * k * 2.0, STEEL)
			for i in few(6): add(SPARK, at, (Vector3(0, 0.55, 0) - out * 0.8 + any(0.8)) * some(3.0, 6.5), some(0.22, 0.42), 0.16 * k, Color(1.0, 0.84, 0.50), 9.0, 0.8, 0.20)
		BONE:
			add(STAR, at, Vector3.ZERO, brief(0.14), 0.9 * k, c); add(PUFF, at, out * 0.8, 0.5, 0.5 * k, Color(0.86, 0.84, 0.76, 0.7), 0.0, 2.0)
			for i in few(5): add(CHIP, at, (out * 0.9 + any(0.7) + Vector3(0, 0.7, 0)) * some(1.4, 2.8), some(0.45, 0.7), some(0.11, 0.18) * k, Color("e6dfca"), 9.0, 0.2)
		WET:
			add(STAR, at, Vector3.ZERO, brief(0.12), 0.8 * k, c); add(RING, at - Vector3(0, 0.25, 0), Vector3.ZERO, 0.5, 1.2 * k, Color(0.75, 0.92, 1.0, 0.7)); fling(PUFF, at, 5, 1.1, 2.6, 0.5, 0.22 * k, Color(0.84, 0.94, 1.0, 0.85), 9.0, 0.4)
		_:
			add(STAR, at, Vector3.ZERO, brief(0.15), 1.25 * k, c); add(JET, at, (out + Vector3(0, 0.12, 0)) * 0.80 * k, brief(0.13), 0.13 * k * 2.0, c)
			for i in few(2): add(PUFF, at, (out * some(1.2, 2.4) + any(0.4)) * k, some(0.35, 0.5), some(0.26, 0.40) * k, Color(0.62, 0.40, 0.30, 0.60), 1.0, 3.0)
			for i in few(3): add(CHIP, at, (out * 1.1 + any(0.6) + Vector3(0, 0.6, 0)) * some(1.5, 2.8), some(0.35, 0.55), some(0.13, 0.20) * k, Color("8a4030"), 9.0, 0.2)
			for i in few(2): add(SPARK, at, (away * 0.7 + any(0.8) + Vector3(0, 0.5, 0)) * some(2.5, 4.5) * k, some(0.18, 0.32), 0.15 * k, c, 7.0, 1.0, 0.16)
## Something heavy comes down on the ground: the ground cracks, dust runs out low, stones and earth fly, sparks if it is hot. r = how far it strikes.
func thump(at: Vector3, r: float, c: Color, heavy: bool, hot := false, k := 1.0) -> void:
	if again("thump", at, 0.09): return
	var earth := Color("6b5240"); var pale := Color("bd9a68"); var up := Vector3(0, 0.12, 0)
	add(CRACK, at + up * 0.5, Vector3.ZERO, 3.2 if heavy else 1.8, r * (2.0 if heavy else 1.5), c, 0, 0, 0, 1.0 if hot else 0.45); add(STAR, at + Vector3(0, 0.35, 0), Vector3.ZERO, 0.20 if heavy else 0.15, r * (2.4 if heavy else 1.7) * k, c)
	if hot: fireball(at + Vector3(0, 0.3, 0), r * 0.7 * k, c, 6); licks(at, r * 0.6, 3 if heavy else 2, c)
	add(RING, at + up * 0.7, Vector3.ZERO, 0.50 if heavy else 0.36, r * 2.5, Color(c.lerp(Color("ffe6b8"), 0.55), 0.85)); add(POOL, at + up, Vector3.ZERO, 0.45 if heavy else 0.3, r * 4.4, Color(c, 0.8 if heavy else 0.5))
	var m := few(16 if heavy else 9); for i in m: var w := i * TAU / m + some(-0.2, 0.2); add(PUFF, at + Vector3(cos(w), 0.4, sin(w)) * r * 0.22, Vector3(cos(w), 0, sin(w)) * r * some(1.3, 3.2) + Vector3(0, some(0.4, 1.7), 0), some(0.60, 0.95) * (1.15 if heavy else 0.9), r * some(0.42, 0.86) * sqrt(k), Color(pale, 0.68), -0.4, 3.0, 0.0, 0.55 if hot else 0.0)
	if heavy: fling(PUFF, at + Vector3(0, 0.3, 0), 7, 1.0, 3.0, 1.1, r * 0.80, Color("8f704c", 0.56), -0.3, 1.6, 0.0, 0.8 if hot else 0.0)
	fling(CHIP, at + up, int((14 if heavy else 7) * k), 2.6 if heavy else 2.0, 2.7, 0.9 if heavy else 0.65, (0.34 if heavy else 0.22) * k, Color("8f8a86"), 12.0, 0.1); fling(CHIP, at + up, 9 if heavy else 5, 2.0, 2.2, 0.75, 0.24 if heavy else 0.18, earth, 12.0, 0.1); fling(SPARK, at + up, 12 if heavy else 5, 4.2, 1.2, 0.55, 0.22 if heavy else 0.16, c, 6.0, 1.0, 0.16)
## Water takes it: a crown of spray.
func plop(at: Vector3, r: float, heavy: bool) -> void:
	add(RING, at + Vector3(0, 0.08, 0), Vector3.ZERO, 0.8, r * 2.6, Color(0.75, 0.92, 1.0, 0.8)); add(RING, at + Vector3(0, 0.08, 0), Vector3.ZERO, 0.9, r * 1.7, Color(0.75, 0.92, 1.0, 0.6), 0, 0, 0, 0, 0, 0.16)
	fling(PUFF, at, 14 if heavy else 8, 1.1 + r * 0.4, 4.6, 0.75, 0.42 + 0.12 * r, Color(0.84, 0.94, 1.0, 0.85), 9.0, 0.4); fling(SPARK, at, 9 if heavy else 5, 1.6 + r * 0.4, 3.4, 0.7, 0.16, Color(0.6, 0.85, 1.0), 9.0, 0.4, 0.10)
## The whirlpool pulls: foam runs round and inwards, and out of everyone it drags along spray flies.
func whirl(middle: Vector3, r: float, l: Array, k: float) -> void:
	var foam := Color(0.62, 0.95, 1.0); add(SWIRL, middle, Vector3.ZERO, 0.95, r * 2.0, Color(foam, 0.85)); add(RING, middle, Vector3.ZERO, 0.5, r * 1.2, Color(foam, 0.7), 0, 0, 0, 0, 0, 0.35)
	for f: Foe in l.slice(0, 12):
		var a := f.position + Vector3(0, 0.25, 0); var to := a.lerp(middle, 0.34); var side := (to - a).cross(Vector3.UP) * 0.45; wake([a, (a + to) * 0.5 + side + Vector3(0, 0.15, 0), to], Color(foam, 0.85), 0.11 * k, 0.24, 0.30); fling(PUFF, a, 3, 0.8, 2.2, 0.55, 0.30 * k, Color(0.84, 0.94, 1.0, 0.80), 8.0, 0.5)
## Fire has struck: a flash, tongues, embers that rise, and a scorched spot that glows and fades.
func burst(at: Vector3, r: float, c := FIRE, spot := true) -> void:
	if again("burst", at, 0.09): return
	add(STAR, at + Vector3(0, 0.4, 0), Vector3.ZERO, 0.24, r * 2.6, c.lerp(Color(1, 0.8, 0.4), 0.35)); add(POOL, at + Vector3(0, 0.14, 0), Vector3.ZERO, 0.8, r * 5.0, Color(c, 0.9)); if spot: add(SCORCH, at + Vector3(0, 0.07, 0), Vector3.ZERO, 3.0, r * 2.1, c)
	add(RING, at + Vector3(0, 0.10, 0), Vector3.ZERO, 0.4, r * 2.5, Color(c, 0.8)); fireball(at + Vector3(0, 0.25, 0), r, c); if spot: licks(at, r * 0.55, 3, c)
	fling(SPARK, at + Vector3(0, 0.2, 0), 14, 2.2 + r, 1.8, 1.0, 0.18, c, 1.5, 1.2, 0.12)
## A ball of fire that rolls out and up and goes to soot.
func fireball(at: Vector3, r: float, c := FIRE, n := 8) -> void:
	n = maxi(few(n), 3); for i in n: var w := i * TAU / n + some(-0.4, 0.4); var o := Vector3(cos(w), some(0.5, 1.3), sin(w)); add(BILLOW, at + o * r * 0.15, o * r * some(1.0, 1.9), some(0.50, 0.80), r * some(0.90, 1.40), Color(c, 0.95), -0.9, 2.4, 0.0, some(0.85, 1.1))
	add(BILLOW, at, Vector3(0, r * 0.7, 0), 0.62, r * 1.7, Color(c, 0.95), -0.8, 1.5, 0.0, 1.2)
## The ground burns for a moment: n tongues within r.
func licks(at: Vector3, r: float, n: int, c := FIRE, size := 0.62, late := 0.0) -> void:
	for i in few(n): var w := dice.randf() * TAU; add(TONGUE, at + Vector3(cos(w), 0, sin(w)) * r * some(0.2, 1.0) + Vector3(0, 0.03, 0), Vector3.ZERO, some(0.7, 1.25), size * some(0.75, 1.25), c, 0, 0, 0, 0, 0, late + some(0.0, 0.15))
## The cold takes hold: spikes of ice shoot up, rime lies round them.
func freeze(at: Vector3, r := 0.6, spikes := 5) -> void:
	if again("ice", at, 0.35, 1.0): return
	add(RIME, at + Vector3(0, 0.07, 0), Vector3.ZERO, 1.4, r * 2.5, FROST); add(STAR, at + Vector3(0, 0.4, 0), Vector3.ZERO, 0.18, r * 2.4, Color(0.55, 0.88, 1.0))
	for i in spikes: var w := i * TAU / spikes + some(-0.3, 0.3); var o := Vector3(cos(w), 0, sin(w)); add(ICE, at + o * r * some(0.45, 0.85), o * some(0.10, 0.28) + Vector3(0, some(0.40, 0.85) * (0.6 + r * 0.7), 0), some(0.65, 0.95), some(0.20, 0.32), Color(0.50, 0.84, 1.0), 0, 0, 0, 0, 0, i * 0.012)
	fling(SPARK, at + Vector3(0, 0.3, 0), 5, 1.8, 1.5, 0.55, 0.15, Color(0.7, 0.92, 1.0), 3.0, 1.5, 0.06)
## Lightning from one to the next; each leap strikes a star out of whom it meets.
func lightning(pts: Array, c := Color(0.20, 0.56, 1.0), k := 1.0) -> void:
	for i in pts.size() - 1:
		var a: Vector3 = pts[i]; var b: Vector3 = pts[i + 1]; add(BOLT, a, b - a, 0.34, 1.15 * k * pow(0.86, i), c, 0, 0, 0, 0, 0, i * 0.02); add(STAR, b, Vector3.ZERO, 0.24, 2.1 * k * pow(0.88, i), c, 0, 0, 0, 0, 0, i * 0.02); fling(SPARK, b, 6, 3.4, 0.9, 0.35, 0.17, c, 5.0, 1.0, 0.16)
		add(POOL, b - Vector3(0, 0.35, 0), Vector3.ZERO, 0.35, 3.4 * k, Color(c, 0.8))
	add(STAR, pts[0], Vector3.ZERO, 0.24, 1.7 * k, c)
## Steel or a fist comes down out of a tower: a wide bright cut, dust, bits of ground.
func smash(at: Vector3, r: float, c: Color) -> void:
	r *= sqrt((get_parent() as Fx).spend()); if again("smash", at, 0.09): return
	add(CRACK, at + Vector3(0, 0.07, 0), Vector3.ZERO, 1.8, r * 1.9, c, 0, 0, 0, 0.8); add(STAR, at + Vector3(0, 0.35, 0), Vector3.ZERO, 0.2, r * 2.6, c); add(RING, at + Vector3(0, 0.1, 0), Vector3.ZERO, 0.38, r * 2.5, c); add(POOL, at + Vector3(0, 0.14, 0), Vector3.ZERO, 0.35, r * 4.2, Color(c, 0.7))
	var m := few(9); for i in m: var w := i * TAU / m + some(-0.2, 0.2); add(PUFF, at + Vector3(cos(w) * r * 0.4, 0.15, sin(w) * r * 0.4), Vector3(cos(w) * r * 2.4, 0.4, sin(w) * r * 2.4), some(0.5, 0.75), r * some(0.34, 0.5), Color("d9bd90", 0.7), -0.4, 3.0)
	fling(CHIP, at, 9, 2.2, 2.4, 0.7, 0.24, Color("a98f6c"), 12.0, 0.1)
## Somebody has fallen: a puff where he lies, his ghost goes up, and gold if he had any.
func death(at: Vector3, size: float, gold: int, ghost: Color) -> void:
	fling(PUFF, at + Vector3(0, 0.1, 0), 4 if size < 1.5 else 11, 1.3 * size + 0.3, 0.7, 0.7, 0.46 * size + 0.20, Color("7a7088", 0.75), -0.4, 2.6)
	if not again("wisp", at, 0.12, 0.8): add(WISP, at + Vector3(0, size * 0.5, 0), Vector3(some(-0.15, 0.15), 1.5, some(-0.15, 0.15)), 1.0, 0.75 * size + 0.25, ghost, 0.0, 0.5, 0, 0, 0, 0.18)
	if gold > 0 and not again("coin", at, 0.05, 0.8): for i in clampi(1 + gold / 8, 1, 6): add(COIN, at + Vector3(0, size * 0.6, 0), Vector3(some(-1.1, 1.1), some(3.2, 4.6), some(-1.1, 1.1)), some(0.65, 0.85), 0.26, Color.WHITE, 9.5, 0.2)
## Behind the title: one of each, very small, so that the first blow of the night stops nothing.
func rehearse(p: Vector3) -> void: for w in SWIRL + 1: add(w, p, Vector3(0.01, 0.01, 0), 0.5, 0.01, Color(1, 1, 1, 0.01))
