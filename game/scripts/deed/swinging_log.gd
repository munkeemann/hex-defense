extends Deed
## Swinging Log: one trunk on ropes. Its blow is that of any tower that strikes by hand (kind "melee"), everyone before it gets all of it; whoever is held by a soldier cannot step aside and gets a quarter more. Here is that, the way back, and what one sees.
const RETURN := 0.8           ## seconds until the log comes past them again
var again := -1.0
func dusk() -> void: again = -1.0
func dawn() -> void: again = -1.0
func worth(f: Foe, n: float) -> float: return n * (1.0 + num("pinned")) if is_instance_valid(f.duel) and f.duel.foe == f and f.duel.hp > 0.0 else n
## Thrown off his feet: he lies for a moment. (A stone of the Giant Slingshot jumps farther off him then.)
func struck(f: Foe, _n: float) -> void: if not f.dead: Blows.hold(f, num("down"), true)
func fired() -> void:
	if num("back") > 0.0: again = RETURN
	if seen(): hurry()
	slam(1.0)
func step(dt: float) -> void:
	if again < 0.0: return
	again -= dt; if again >= 0.0: return
	var l := all_in_reach(); for f: Foe in l: strike(f, t.dmg() * num("back"))
	if l: slam(0.6)
## A better one is ready again before its clip is over: then it is pulled back faster.
func hurry() -> void: for a: AnimationPlayer in t.aps: if a.has_animation("fire"): a.speed_scale = maxf(1.0, (a.get_animation("fire").length - t.d.wind) / maxf(t.wait() - t.d.wind, 0.1))
## Dust along the whole length of the log, a dull wooden thud, and they are thrown off their feet.
func slam(much: float) -> void:
	if not seen(): return
	for v: Vector2i in t.cells: g.fx.dust(g.board.over(v), 5, 0.30 * much)
	var away := t.front(); for f: Foe in all_in_reach(): g.fx.jolt(f, away, 0.42 * much, 0.7, 0.42); g.fx.chips(f.chest(), Color("a97b46"), 5)
	g.fx.shake = maxf(g.fx.shake, 0.06 * much); g.sfx.play("maul", -8 if much > 0.9 else -12, 1.15); g.sfx.play("whirl", -18, 0.6)
