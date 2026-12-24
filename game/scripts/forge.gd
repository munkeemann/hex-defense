class_name Forge
## The weapons of the Thane's towers (kinds axe, spit, rocket, vent, lava, flame). The rules; what one sees is in fx_forge.gd.
static func fires(g: Node3D, t: Tower, f: Foe, n: float) -> void:
	ForgeShots.fires(g, t, f, n)

