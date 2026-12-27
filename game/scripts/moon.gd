class_name Moon
extends RefCounted
## THE MOON OF THE NIGHT. Its phase follows from the number of the night and from nothing else, so the same night has the same moon, also in a run that was kept.
## Full on the night of the great boss: in twelve nights (and Three Roads, and the first valley) it grows from the first night to the last. In fifty nights it comes round every ten: full when each king comes (Long.BOSS_NIGHTS) and in the last night.
## Only something to look at: no light, no rule and no word depends on it.
## "turn" everywhere: 0 = new, 0.25 = waxing half, 0.5 = full, 0.75 = waning half, 1 = new again.
const THIN := 0.36           ## never quite black: at new moon a sickle as thin as a hair is left (radians round the moon)
const LEANS := 0.42          ## the sickle leans a little, as it does over the horizon
static var told := -1.0      ## pictures and tests: this turn instead (--moon=0.25)

## The turn in this night (1 = the first) of a match with so many nights. kings: only in the long run, the nights that have a full moon before the last one.
static func turn(night: int, nights: int, kings: Array = []) -> float:
	var full: Array = kings + [nights]; var was: int = full[0] - Long.LONG if kings else 2 - nights          # the full moon before the first night: in twelve nights the first one is new
	var k := 0; while (_next(full, k)) < night: was = _next(full, k); k += 1
	return fposmod(0.5 + float(night - was) / maxf(_next(full, k) - was, 1.0), 1.0)
## The k-th full moon. A won valley goes on: then it keeps its pace (and in the long run its kings).
static func _next(full: Array, k: int) -> int: return full[k] if k < full.size() else full[-1] * (k - full.size() + 2) if full.size() == 1 else full[-1] + full[0] + Long.LONG * (k - full.size())
static func of(g: Node3D, night: int) -> float: return turn(night, g.nights(), Long.BOSS_NIGHTS if g.run and g.run.long else [])
## Tonight's; by day the one that will come. In the light of dawn it is still the old one: whoever draws it asks before the night (Shine).
static func tonight(g: Node3D) -> float: return told if told >= 0.0 else 0.5 if g.state == g.TITLE else of(g, g.day + 1)

## Where the sun stands that lights it, seen from the moon: x right, y up, z toward us. For moon.gdshaderinc. thin: small signs need a thicker sickle.
static func from(t: float, thin := THIN) -> Vector3:
	var a := lerpf(thin, PI, 1.0 - absf(1.0 - 2.0 * t)); var side := 1.0 if t <= 0.5 else -1.0          # growing it is lit on the right, shrinking on the left
	return Vector3(side * sin(a) * cos(LEANS), -sin(a) * sin(LEANS), -cos(a))
## How much of it is lit, 0..1.
static func lit(t: float) -> float: return (1.0 + from(t).z) / 2.0

## A SMALL SIGN: the sun by day, tonight's moon by night, sharp at every size. By day the moon that comes tonight may stand small at its foot.
##   var sky_sign := Moon.Sign.new(28)          add_child it where it belongs, then each time the day or the night begins:
##   sky_sign.tell(night, Moon.tonight(g))      night: true = the moon
class Sign extends ColorRect:
	var paint := ShaderMaterial.new()
	func _init(high := 28.0, both := true) -> void:
		custom_minimum_size = Vector2(high, high); size = custom_minimum_size; mouse_filter = Control.MOUSE_FILTER_IGNORE; paint.shader = load("res://shaders/moonsign.gdshader"); material = paint; paint.set_shader_parameter("both", float(both))
	func tell(night: bool, t: float) -> void: paint.set_shader_parameter("night", float(night)); paint.set_shader_parameter("moon_from", Moon.from(t, 0.72))
