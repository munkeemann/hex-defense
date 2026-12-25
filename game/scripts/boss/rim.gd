extends RefCounted
## For the kings: by night every foe has a warm orange edge (foe.gdshader), which drowns dark steel, slate and shrouds. A king has an edge of his own color, and one knows him by it from far away.
static var _skins := {}
static func give(f: Foe, c: Color) -> void:
	for n: MeshInstance3D in f.model.find_children("*", "MeshInstance3D", true, false):
		for i in n.mesh.get_surface_count():
			var m := n.get_surface_override_material(i) as ShaderMaterial; if m == null or not m in Foe.skins.values(): continue
			var k := [m, c]; if not _skins.has(k): _skins[k] = m.duplicate(); _skins[k].set_shader_parameter("warm", c)
			n.set_surface_override_material(i, _skins[k])
