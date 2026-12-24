class_name Thane
## The Red Thane's own colours.
static var _red := {}
## Blue roofs, flags and banners of a building become the red of his house: the colours of its points are changed once, everything else stays.
static func redden(n: Node3D) -> void:
	for m: MeshInstance3D in n.find_children("*", "MeshInstance3D", true, false):
		if not _red.has(m.mesh):
			var out := ArrayMesh.new()
			for i in m.mesh.get_surface_count():
				var a := m.mesh.surface_get_arrays(i); var c: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] != null else PackedColorArray()
				for j in c.size(): var q := c[j]; if q.b > q.r * 1.5 and q.b > q.g * 1.25: c[j] = Color(q.b * 0.72, q.g * 0.26, q.r * 0.55, q.a)
				if c: a[Mesh.ARRAY_COLOR] = c
				out.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a); out.surface_set_material(i, m.mesh.surface_get_material(i))
			_red[m.mesh] = out
		m.mesh = _red[m.mesh]
