extends Deed
## Great Portcullis: two gate towers, and between them an arch over two hexagons of open road (they are not part of its ground: people walk there). Once a night the gate falls: whoever stands below is struck, everybody else waits before it until it breaks or is drawn up again.
const CROWD := 5              ## so many close behind the first one are worth the gate, if they are also a good "share" of all who are still to come tonight, counted in health (or it would fall for the first goblins),
const GIANT := 400.0          ## or one with so much health (it grows with the nights)
const NEAR := 5               ## hexagons of road before the arch
const REST := 6.0             ## seconds before a second gate may fall: whoever has waited at the first gets through
const LIFT := 2.4             ## so high the gate hangs while it is open
var x: Wall                   ## the gate while it is down
var fell_ := 0                ## how often tonight
var rest := 0.0
var was := 0.0                ## its health a step ago
var pour := 0.0
var quarter := 4
var tw: Tween                  ## the gate on its way: a new way ends the old one, or both would pull at it
func arch() -> Array[Vector2i]: return Hex.at_steps(t.d.arch, t.foot[0], t.side)          # "arch" in its row
func road() -> Array: var r := Drill.roads(g); return arch().filter(func(v): return r.has(v))
func placed(new: bool) -> void:
	gate(true); if new and seen() and road().is_empty(): g.hud.nudge("No road under its arch")          # the same day it can be taken down for all that was paid
func dusk() -> void: x = null; fell_ = 0; pour = 0.0; rest = 0.0; gate(true)
func lends() -> Dictionary: return {"reach": {"wait": 1.0 - num("drums"), "text": "Drums: 40% faster"}} if x and num("drums") > 0.0 else {}
## Everybody on foot who comes to the arch: [enemy, hexagons of road before it].
func coming() -> Array:
	var on := arch(); var o := []
	for f: Foe in g.foes:
		if f.dead or f.air or f.wet: continue
		for k in range(f.i, mini(f.i + NEAR + 1, f.path.size())): if f.path[k] in on: o.append([f, k - f.i]); break
	return o
func step(dt: float) -> void:
	if x: holds(dt); return
	rest -= dt; if rest > 0.0 or fell_ >= int(num("falls")): return
	var on := {}; for v: Vector2i in arch(): on[v] = true
	var under_ := false; for f: Foe in g.near(on): if f.s >= 0.2 and f.s <= 0.6 and not f.air and not f.wet and not f.dead: under_ = true; break
	if not under_: return          # nobody just comes under it: asked first, for who is on his way costs more to find out
	var l := coming()
	var great: bool = l.any(func(q): return q[1] <= 1 and q[0].hp >= GIANT * g.tough()); var part: float = l.reduce(func(a, q): return a + q[0].hp, 0.0) / maxf(still(), 1.0)
	if part >= 0.6 or (great or l.size() >= CROWD) and part >= num("share") / num("falls"): drop(l)          # (0.6: hardly anybody else will come)
## The health of all on foot who have not passed the arch yet.
func still() -> float:
	var on := arch(); var n := 0.0; for q: Array in g.queue: var d: Dictionary = Data.FOES[q[1]]; if not "air" in d.get("traits", []): n += d.hp * g.tough() * (q[3] if q.size() > 3 else 1.0)
	for f: Foe in g.foes: if not f.dead and not f.air: for k in range(f.i, f.path.size()): if f.path[k] in on: n += f.hp; break
	return n
func drop(l: Array) -> void:
	fell_ += 1; quarter = 4; var iron: float = num("iron") * Drill.fierce(g) * (1.0 + (Data.LEVELS[t.lvl].dmg - 1.0) * 0.5); x = stand_wall(arch(), iron, num("most")); was = iron; play("fire")
	for q: Array in l: if q[1] == 0: strike(q[0])
	if num("drums") > 0.0: Deed.lend(g)
	if not seen(): return
	gate(false); var at := under(); g.fx.dust(at, 22, 0.42); g.fx.ring(at, Color(0.86, 0.80, 0.68, 0.9), 2.4, 0.5); g.fx.shake = maxf(g.fx.shake, 0.12); g.sfx.play("chain", -9, 0.8); g.sfx.play("maul", -8, 0.75); g.fx.label(at + Vector3(0, 3.2, 0), "Gate down!", Color("ffe9a8"), 44)
## However many they are, only so many have room before it: it stands at least so long (least).
func holds(dt: float) -> void:
	x.hp = maxf(x.hp, was - x.full * dt / maxf(num("least"), 1.0)); was = x.hp; pour -= dt
	if seen() and x.hp < x.full * (quarter - 1) / 4.0: quarter -= 1; if quarter > 0: g.fx.label(under() + Vector3(0, 2.6, 0), "Gate %d%%" % (quarter * 25), Color("d9c9a8"), 30); g.fx.chips(under() + Vector3(0, 1.0, 0), Color("6b6f78"), 12)
	if pour > 0.0: return
	pour = 0.5
	for q: Array in coming():
		Deed.mark(q[0], 1.0 + num("easy"), 0.7)          # a standing crowd cannot step out of the way
		if q[1] > 1: continue
		if num("sand") > 0.0: Deed.crack(q[0], num("sand"))
		if num("holes") > 0.0: strike(q[0], num("holes") * 0.5 * Data.LEVELS[t.lvl].dmg)
	if seen() and num("holes") + num("sand") > 0.0: g.fx.sparks(under() + Vector3(0, 1.8, 0), Color("ffb060") if num("sand") > 0.0 else Color("e0d8c8"), 8, 2.4, 0.18)
func broken(w_: Wall) -> void:
	if w_ != x: return
	var burst := x.hp <= 0.0; x = null; rest = REST; if num("drums") > 0.0: Deed.lend(g)
	if not seen(): return
	gate(true); g.sfx.play("crumble" if burst else "chain", -8, 0.9); g.fx.dust(under(), 14, 0.36); if burst: g.fx.chips(under() + Vector3(0, 1.0, 0), Color("6b6f78"), 22); g.fx.label(under() + Vector3(0, 2.6, 0), "Broken!", Color("ff9a7a"), 36)
func under() -> Vector3: var l := arch(); return (g.board.spot(l[0]) + g.board.spot(l[1])) / 2.0
## The gate of the model: up while it waits, down while it holds them.
func gate(up: bool) -> void:
	if not seen() or not t.model: return
	var n := t.model.find_child("Gate", true, false) as Node3D; if not n: return
	if not n.has_meta("low"): n.set_meta("low", n.position.y)
	var y: float = n.get_meta("low") + (LIFT if up else 0.0); if absf(n.position.y - y) < 0.01: return
	if tw: tw.kill()
	tw = n.create_tween(); tw.tween_property(n, "position:y", y, 1.4 if up else 0.28).set_ease(Tween.EASE_IN if not up else Tween.EASE_IN_OUT).set_trans(Tween.TRANS_QUAD)
func says() -> Array:
	if g.state != g.NIGHT: return [["Under it", "their road" if road() else "no road!"]]
	return [["Gate", "%d%%" % roundi(100.0 * x.hp / x.full) if x else "ready" if fell_ < int(num("falls")) else "used tonight"]]
