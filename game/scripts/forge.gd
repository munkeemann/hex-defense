class_name Forge
## The weapons of the Thane's towers (kinds axe, spit, rocket, vent, lava, flame) and his two powers (keg, frenzy). The rules; what one sees is in fx_forge.gd.
static func fires(g: Node3D, t: Tower, f: Foe, n: float) -> void:
	ForgeShots.fires(g, t, f, n)
static func why_not(g: Node3D, id: String, v: Vector2i) -> String: return Thane.why_not(g, id, v)
static func cast(g: Node3D, id: String, v: Vector2i) -> void: Thane.cast(g, id, v)
static func step(g: Node3D, dt: float) -> void: Thane.step(g, dt)
static func clear(g: Node3D) -> void: Thane.clear(g)
