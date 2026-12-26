extends Deed
## Gargoyle Ledge: a stone gargoyle drops on a troll or whoever has his size and holds him down for a moment; that costs nothing. Or it leaps onto a flyer and rides him to the ground. The crash hurts, he lies pinned for a moment and then flies low, and every tower can strike him. The castle pays for each ride. They wait for the place where the most other towers can strike him, and leap at the last moment if there is none.
const FLIES := 0.3            ## so long the gargoyle is in the air
const EVERY := 2.0            ## so often they look again which hexagons the other towers reach
var rides := []               ## on their way: [flyer, seconds until the gargoyle lands on him]
var falls := []               ## on their way down: [flyer, seconds until he strikes the ground]
var ridden := 0               ## tonight
var beat := 0.0
var cover := {}               ## hexagon -> how many towers of others strike there
static func large(f: Foe) -> bool: return "big" in f.traits or f.tag == "boss"
## A small one costs one health less: with the Collection Box nothing.
func price(f: Foe) -> int: return 0 if not f.air else maxi(0, int(num("fare")) - int(not large(f)))
func options() -> Array: return ["Ride only large flyers", "Ride every flyer"]
func wise() -> int: return int(g.hp >= 60.0)
func dusk() -> void: rides.clear(); falls.clear(); ridden = 0; beat = 0.0
func gone() -> void: rides.clear(); falls.clear()
func look_round() -> void:
	cover.clear(); for x: Tower in g.towers.values(): if x != t and x.d.get("dmg", 0.0) > 0.0: for v: Vector2i in x.cells: if t.cells.has(v): cover[v] = cover.get(v, 0) + 1
func step(dt: float) -> void:
	beat -= dt; if beat <= 0.0: beat = EVERY; look_round()
	for x: Array in rides.duplicate(): x[1] -= dt; if x[1] <= 0.0: rides.erase(x); if is_instance_valid(x[0]) and not x[0].dead: land(x[0])
	for x: Array in falls.duplicate(): x[1] -= dt; if x[1] <= 0.0: falls.erase(x); if is_instance_valid(x[0]) and not x[0].dead: crash(x[0])
## Is it time? Not if he comes to a clearly better place later on his way through their reach.
func now_(f: Foe) -> bool:
	var best := 0; for k in range(f.i + 1, mini(f.i + 12, f.path.size())): if t.cells.has(f.path[k]): best = maxi(best, cover.get(f.path[k], 0))
	return cover.get(f.cell, 0) >= 0.7 * best
## Whom they may ride, the large ones first, among equals whoever is nearest to the castle.
func prey() -> Array:
	var l: Array = g.near(t.cells).filter(func(f: Foe) -> bool: return not f.dead and not f.at_gate and not f.wet and not f.hidden and (f.air and not f.pulled and pick > 0 or large(f) and not f.pulled and not f.woes.has("bound")) and spares(price(f)) and not rides.any(func(x): return x[0] == f) and now_(f))
	l.sort_custom(func(a, b): return a.full > b.full or a.full == b.full and a.progress() < b.progress()); return l
func ready() -> bool: var l := prey(); t.target = l[0] if l else null; return t.target != null
func fires(_f: Foe) -> void:
	for f: Foe in prey().slice(0, t.many()):
		if price(f) > 0 and not pay_health(price(f)): return
		rides.append([f, FLIES]); ridden += 1; if seen(): var r := Rider.new(); r.g = g; r.f = f; r.from = t.eye() if rides.size() < 2 else second(); g.add_child(r)
	if seen(): g.fx.chips(t.eye(), Color("8f8ca6"), 6); g.sfx.play("stone", -12, 0.8)
func second() -> Vector3: var n := t.model.find_child("Muzzle2", true, false) as Node3D if t.model else null; return n.global_position if n else t.eye()
func land(f: Foe) -> void:
	Deed.hold(f, num("pins") if f.air else num("sits")); Deed.pull_down(f, num("stays")); falls.append([f, 0.35])
	if seen(): g.fx.flash(f.chest(), Color(0.80, 0.76, 1.0), 1.1 * f.size + 0.4, 0.18); g.sfx.play("maul", -11, 0.8)
func crash(f: Foe) -> void:
	if seen(): g.fx.dust(f.position, 12, 0.36); g.fx.ring(f.position, Color(0.76, 0.70, 0.92, 0.8), 0.8 * f.size + 0.5, 0.4); g.fx.shake = maxf(g.fx.shake, 0.05 if large(f) else 0.02); g.sfx.play("quake", -13, 1.25)
	strike(f); if num("crash") <= 0.0: return          # Hard Landing: and everybody beside him
	if seen(): g.fx.ring(f.position, Color(1.0, 0.86, 0.62, 0.7), 2.6, 0.35)
	for q: Foe in g.foes.duplicate(): if q != f and not q.dead and Hex.dist(q.cell, f.cell) <= 1: strike(q, num("crash") * Tower.force(t.lvl))
func says() -> Array: return [["Rides tonight", "%d" % ridden]] if g.state == g.NIGHT else []

## The gargoyle on the back of the flyer: he leaps, clings to him until both are down, then he is dust and sits on his ledge again.
class Rider extends Node3D:
	const SITS := 1.5
	var g: Node3D; var f: Foe; var from: Vector3; var age := 0.0
	func _ready() -> void: var m := Models.make("towers", "proj_gargoyle"); add_child(m);  global_position = from
	func _process(dt: float) -> void:
		age += dt * maxf(g.speed, 1.0); if not is_instance_valid(f) or f.dead or age > FLIES + SITS: g.fx.chips(global_position, Color("8f8ca6"), 9); g.fx.dust(global_position, 4, 0.2, Color("a7a3b8")); queue_free(); return
		var to := f.position + Vector3(0, f.size * 0.95, 0); var k := minf(age / FLIES, 1.0); var a := to - from
		global_position = from.lerp(to, k) + Vector3(0, sin(k * PI) * 0.7, 0); rotation.y = Hex.yaw(Vector2(a.x, a.z)) if k < 1.0 else f.face
