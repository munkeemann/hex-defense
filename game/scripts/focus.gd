class_name Focus
## Where the eye shall rest: a tiny picture of the land from above, r = how near the road or the castle is (1 = on it, 0 = seven hexagons away), g = the same for towers and workplaces, over two hexagons.
## Air and ground read it (focus.gdshaderinc): there the land is clear and warm, away from it calmer and cooler. Drawn anew only when the road or a building changes (Lanterns.lay); only looks.
const FAR := 7
static var _tex: ImageTexture
static var _key := 0
static var _near := {}           ## cell -> how near the road is, kept until the road changes
static var _who := 0             ## whose land this is
static func leave(who: Node) -> void: if who.get_instance_id() == _who: _key = 0; RenderingServer.global_shader_parameter_set("focus_area", Vector4.ZERO)
static func lay(b: Board, w: World, who: Node) -> void:
	var area: Rect2 = b.land.area; if area.size.x < 4.0: return
	var key := hash(b.road); _who = who.get_instance_id()
	if key != _key:
		_key = key; _near = {w.land.castle: 1.0}; for p: Array in b.road: for v: Vector2i in p: _near[v] = 1.0
		var rim: Array = _near.keys()
		for i in range(1, FAR):
			var on := []; var k := 1.0 - float(i) / FAR
			for v: Vector2i in rim: for d in 6: var u := Hex.next(v, d); if not _near.has(u): _near[u] = k; on.append(u)
			rim = on
	var dot := Vector2(1.5, Hex.S3 * 0.5); var wide := int(ceil(area.size.x / dot.x)); var tall := int(ceil(area.size.y / dot.y)); var dots := PackedByteArray(); dots.resize(wide * tall * 2)
	var put := func(v: Vector2i, i: int, k: float) -> void:          # a hexagon is one dot wide and two tall
		var x := roundi((1.5 * v.x - area.position.x) / dot.x); var y := roundi((Hex.S3 * (v.y + 0.5 * (v.x & 1)) - area.position.y) / dot.y); if x < 0 or x >= wide: return
		for q in 2: if y + q >= 0 and y + q < tall: var at := ((y + q) * wide + x) * 2 + i; dots[at] = maxi(dots[at], int(k * 255.0))
	for v: Vector2i in _near: put.call(v, 0, _near[v])
	for v: Vector2i in w.occ: put.call(v, 1, 1.0); for d in 6: put.call(Hex.next(v, d), 1, 0.5)
	_tex = ImageTexture.create_from_image(Image.create_from_data(wide, tall, false, Image.FORMAT_RG8, dots)); RenderingServer.global_shader_parameter_set("focus_map", _tex)
	RenderingServer.global_shader_parameter_set("focus_area", Vector4(area.position.x - dot.x * 0.5, area.position.y - dot.y, 1.0 / (wide * dot.x), 1.0 / (tall * dot.y)))
