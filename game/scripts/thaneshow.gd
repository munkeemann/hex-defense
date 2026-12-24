extends RefCounted
## The Red Thane's pictures: words in the names of demo.gd's shots, MORE="--commander=thane" tools/shot.sh day2hill
static func pose(g: Node3D, s: String) -> void:
	if s.contains("hill"): var at: Vector3 = g.marshal.position; g.want = Vector3(at.x, 0, at.z); g.want_zoom = 11.0; g.look = g.want; g.zoom = 11.0; g.aim_camera(1.0); g.hud.unsay()
