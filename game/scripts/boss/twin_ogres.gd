extends RefCounted
## THE OGRE TWINS: each has half of the health. When one falls the other has GRIEF seconds to live: whoever fells him in that time has them both. After it he roars, comes on nearly twice as fast and little hurts him any more. So harm for both, on two roads as much on the one as on the other, beats whatever only takes the first one. By two gates if there are two (Run.plan), else one close behind the other.
const GRIEF := 8.0           ## seconds
const PACE := 1.8            ## times his speed in his rage: 0.9 a second, an orc has 0.95
const HIDE := 0.25            ## of every blow he still feels then
const BLOW := 1.5            ## and his own at a soldier
const GAP := 1.6             ## by one road they go together, the second so many seconds behind the first: close enough for one blow to strike both
const ROAR := 1.2            ## so long he stands and roars before he comes
static func begin(g: Node3D, f: Foe) -> void:
	f.gait = 0.66; if f.court.nr == 0 and g.has_meta("twin_fell"): g.remove_meta("twin_fell")
	if f.court.nr % 2 == 1 and ResourceLoader.exists("res://assets/units/twin_ogres_b.glb"): f.become("twin_ogres_b", f.size); f.gait = 0.66
	paint(f, false); var o := brother(g, f); if o != null and o.from == f.from: f.frozen = GAP; f.reels = true; o.court.erase("waits"); o.lane = -0.3; f.lane = 0.3
	if o == null and g.queue.any(func(q): return q.size() > 5 and q[5] == "boss" and q[2] == f.from): f.court.waits = true          # he waits at the gate for his brother
	if g.has_meta("twin_fell") or f.court.nr == 0 and g.run.boss.left.size() == 1 and g.run.boss.get("who", "") == f.court.key: rage(g, f)          # his brother fell before he was out of the gate, or last night
static func brother(g: Node3D, f: Foe) -> Foe:
	for o: Foe in g.foes: if o != f and not o.dead and o.court.get("key", "") == f.court.key: return o
	return null
static func felt(_g: Node3D, f: Foe, _t: Tower, n: float) -> float: return n * HIDE if f.court.has("rage") else n
static func step(g: Node3D, f: Foe, dt: float) -> void:
	if f.court.has("waits"): f.frozen = 0.1; f.reels = true; if not g.queue.any(func(q): return q.size() > 5 and q[5] == "boss"): f.court.erase("waits")
	if not f.court.has("grief"): return
	f.court.grief -= dt; if f.court.grief <= 0.0: rage(g, f)
static func fell(g: Node3D, f: Foe) -> void:
	for o: Foe in g.foes:
		if o == f or o.dead or o.court.get("key", "") != f.court.key: continue
		if not o.court.has("rage"): o.court.grief = GRIEF; if not g.quiet: g.hud.shout("Fell his brother, quick!", Color("ffd865"))
		return
	g.set_meta("twin_fell", true)
static func over(g: Node3D) -> void: if g.has_meta("twin_fell"): g.remove_meta("twin_fell")
static func rage(g: Node3D, f: Foe) -> void:
	if f.court.has("rage"): return
	f.court.erase("grief"); f.court.rage = true; f.speed *= PACE; f.d.blow *= BLOW; f.frozen = maxf(f.frozen, ROAR); f.reels = true; f.swing = -1.0; paint(f, true); if g.quiet: return
	f.now = ""; f.play("shake"); g.hud.shout("His brother rages!", Color("ff7a52")); g.sfx.play("boss", -6, 0.85); g.fx.ring(f.position, Color(1.0, 0.45, 0.2, 0.9), 2.6, 0.7); g.fx.shake = maxf(g.fx.shake, 0.10)
## The war paint that glows and the red eyes are meshes of their own in his model.
static func paint(f: Foe, on: bool) -> void: for n: Node3D in f.model.find_children("Rage*", "MeshInstance3D", true, false): n.visible = on
