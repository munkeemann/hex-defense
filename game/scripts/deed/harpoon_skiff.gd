extends Deed
## Harpoon Skiff: the hunter spears one straight ahead of the bow, and the drum reels him in: back along his road, never towards the castle, to the place that lies nearest to the bow. It is one of his four throws. Trolls are too heavy without the winch, kings always.
func heavy(f: Foe) -> bool: return f.tag == "boss" or Tide.big(f) and num("winch") <= 0.0
func fires(f: Foe) -> void:
	if f == null: f = aims()
	if f == null: return
	var from := t.eye(); if seen(): fling(from, f)
	strike(f); if f.dead or heavy(f): return
	Tide.throw_back(g, f, back_to(f))
## So many hexagons back to the place on his road that is nearest to the bow: one at least, "reel" at most.
func back_to(f: Foe) -> float:
	var best := 1; var near := 99; for k in range(1, int(num("reel")) + 1): if f.i - k >= 0: var n := Hex.dist(f.path[f.i - k], t.foot[0]); if n < near: near = n; best = k
	return float(best)
func fling(from: Vector3, f: Foe) -> void:
	var to := f.chest(); g.sfx.play("ballista", -12, 1.2); g.fx.streak([from, from.lerp(to, 0.5) + Vector3(0, 0.08, 0), to], Color(0.93, 0.88, 0.72, 0.95), 0.055, 0.10, 0.45); g.fx.sparks(to, Color("bff4f6"), 7, 3.4, 0.2)
	if not Toll.is_there("towers", "proj_harpoon"): return
	var n: Node3D = Models.make("towers", "proj_harpoon"); g.add_child(n); n.look_at_from_position(from, to); var w := n.create_tween(); w.tween_property(n, "position", to, 0.10); w.tween_interval(0.25); w.tween_callback(n.queue_free)
