extends Deed
## Coffin Nailer: one long nail at a time, along one straight line. It looks for armor first, goes right through it and leaves a crack: for some seconds every tower does him its whole damage.
const NAIL := "res://assets/towers/proj_coffin_nail.glb"
static var _nail := -1        ## is its model there? asked once
## Whole armor before cracked armor before none; among equals whoever is nearest to the castle.
func rank(f: Foe) -> int: return 0 if not f.armored else 1 if f.bare_for > 0.5 else 2
func aims() -> Foe:
	var o: Foe = null; for f: Foe in all_in_reach(true): if o == null or rank(f) > rank(o) or rank(f) == rank(o) and f.progress() < o.progress(): o = f
	return o
func fires(f: Foe) -> void:
	if f == null: f = aims()
	if f == null: return
	drive(f, t.dmg()); if seen(): g.fx.flash(t.eye(), Color(1.0, 0.9, 0.7), 1.0, 0.12); g.fx.sparks(t.eye(), Color(1.0, 0.85, 0.5), 7, 3.6, 0.2); g.fx.dust(t.eye(), 4, 0.2); g.sfx.play("clank", -8, 0.62); g.sfx.play("ballista", -16, 0.8)
	if num("deep") <= 0.0: return
	var way := far(f); var next: Foe = null          # Long Nail: through him into the next one behind
	for q: Foe in all_in_reach(true): if q != f and far(q) >= way - 0.2 and (next == null or far(q) < far(next)): next = q
	if next: drive(next, t.dmg())
func far(f: Foe) -> float: return Vector2(f.at.x - t.position.x, f.at.z - t.position.z).length()
func drive(f: Foe, n: float) -> void:
	g.loose("quarrel", t.eye(), f, n, t); if not seen(): return
	if _nail < 0: _nail = int(ResourceLoader.exists(NAIL))
	if _nail: var x: Node3D = g.shots[-1].node; for c in x.get_children(): c.queue_free()
	if _nail: g.shots[-1].node.add_child(Models.make("towers", "proj_coffin_nail"))
func struck(f: Foe, _n: float) -> void:
	if not f.armored or f.dead: return
	if seen() and f.bare_for <= 0.0: g.fx.label(f.chest() + Vector3(0, f.size * 0.8, 0), "Cracked", Color("e6ecf5"), 30)
	Deed.crack(f, num("crack")); if num("bar") > 0.0: Deed.mark(f, 1.0 + num("bar"), num("crack"))
