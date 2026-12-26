class_name Omen
extends MeshInstance3D
## The king of the night comes: three red bolts strike the gate, the ground breaks open round it, and two war banners stand up beside it and stay while he marches off. Made once and used again; the camera is left alone.
const TALL := 5.2
const RED := Color(1.0, 0.07, 0.03)
const STAYS := 14.0
static var here: Omen
var paint := ShaderMaterial.new()
var moves: Tween
static func come(g: Node3D, f: Foe) -> void:
	if not is_instance_valid(here): here = Omen.new(); g.add_child(here)
	here.rise(g, f)
func _init() -> void:
	name = "Omen"; paint.shader = load("res://shaders/standard.gdshader"); paint.set_shader_parameter("tall", TALL + 0.5); material_override = paint; cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; custom_aabb = AABB(Vector3(-5, -7, -5), Vector3(10, 14, 10)); visible = false
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in [-1.0, 1.0]:
		var foot := Vector3(s * 2.1, 0, 0); st.set_color(Color.BLACK); Blight.tube(st, foot, foot + Vector3(0, TALL, 0), 0.10, 0.07, 0, 0); Blight.tube(st, foot + Vector3(-0.85, TALL - 0.35, 0), foot + Vector3(0.85, TALL - 0.35, 0), 0.06, 0.06, 0, 0); Blight.tube(st, foot + Vector3(0, TALL, 0), foot + Vector3(0, TALL + 0.55, 0), 0.15, 0.0, 0, 0)
		st.set_color(Color.RED); st.set_normal(Vector3(0, 0, 1))
		for y in 8: for q: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]: var v := (y + q.y) / 8.0; st.set_uv(Vector2(q.x, v)); st.add_vertex(foot + Vector3((q.x - 0.5) * 1.45, TALL - 0.40 - v * 3.1, 0.10))
	mesh = st.commit()
func rise(g: Node3D, f: Foe) -> void:
	var gate: Node3D = g.gates[mini(f.from, g.gates.size() - 1)]; var fx: Fx = g.fx; var b := fx.blaze; var at := f.position; var up := Vector3(0, 0.09, 0); if f.wet: at = gate.position
	position = gate.position; rotation.y = gate.rotation.y; visible = true; paint.set_shader_parameter("up", 0.0); if moves: moves.kill()
	moves = create_tween(); moves.tween_interval(0.45); moves.tween_method(func(x: float): paint.set_shader_parameter("up", x), 0.0, 1.0, 0.75).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT); moves.tween_interval(STAYS); moves.tween_method(func(x: float): paint.set_shader_parameter("up", x), 1.0, 0.0, 1.4).set_ease(Tween.EASE_IN); moves.tween_callback(hide)
	for i in 3: var late := i * 0.22; var p := at + Vector3([0.0, -1.7, 1.5][i], 0, [0.0, 0.9, -0.7][i]); b.add(Blaze.BOLT, p + Vector3([1.2, -2.0, 2.2][i], 15.0, -2.0), Vector3([-1.2, 2.0, -2.2][i], -15.0, 2.0), 0.42, 2.6, RED, 0, 0, 0, 0, 0, late); b.add(Blaze.STAR, p + Vector3(0, 0.4, 0), Vector3.ZERO, 0.4, 3.6, RED, 0, 0, 0, 0, 0, late); b.add(Blaze.RING, p + up, Vector3.ZERO, 0.7, 5.0, RED, 0, 0, 0, 0, 0, late)
	b.add(Blaze.CRACK, at + up, Vector3.ZERO, 9.0, 9.0, RED, 0, 0, 0, 1.6); b.add(Blaze.POOL, at + up, Vector3.ZERO, 3.0, 11.0, Color(0.75, 0.05, 0.03, 0.8)); b.add(Blaze.RING, at + up, Vector3.ZERO, 1.5, 15.0, RED, 0, 0, 0, 0, 0, 0.5)
	for i in 18: var a := i * TAU / 18; b.add(Blaze.PUFF, at + Vector3(cos(a), 0.4, sin(a)) * 0.9, Vector3(cos(a) * 5.0, 0.8, sin(a) * 5.0), 1.6, 1.4, Color(0.07, 0.04, 0.08, 0.8), -0.3, 2.2, 0, 1.1)
	for i in 40: b.add(Blaze.SPARK, at + Vector3(b.some(-2.6, 2.6), 0.1, b.some(-2.6, 2.6)), Vector3(b.some(-0.4, 0.4), b.some(1.6, 4.2), b.some(-0.4, 0.4)), b.some(1.2, 2.4), 0.22, RED.lerp(Blaze.FIRE, b.some(0.0, 1.0)), -0.4, 0.6, 0.12, 0, 0, b.some(0.0, 2.2))
	fx.light(at + Vector3(0, 2.2, 0), RED, 5.0, 9.0, 2.2); fx.shake = maxf(fx.shake, 0.2)
