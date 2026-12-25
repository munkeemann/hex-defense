class_name Hex
## Flat-top hexagons, corner radius 1. A cell is Vector2i(column, row); odd columns sit half a hexagon lower.
const S3 := 1.7320508
const LEVEL := 0.7          ## height of one terrain level
const WATER := -0.28        ## the water surface
const DIRS := [Vector2(0, -1), Vector2(0.8660254, -0.5), Vector2(0.8660254, 0.5), Vector2(0, 1), Vector2(-0.8660254, 0.5), Vector2(-0.8660254, -0.5)]  ## to the six edges (x, z)

static func centre(v: Vector2i) -> Vector2: return Vector2(1.5 * v.x, S3 * (v.y + 0.5 * (v.x & 1)))
static func next(v: Vector2i, d: int) -> Vector2i:
	var o := v.x & 1
	match d:
		0: return v + Vector2i(0, -1)
		1: return v + Vector2i(1, -1 + o)
		2: return v + Vector2i(1, o)
		3: return v + Vector2i(0, 1)
		4: return v + Vector2i(-1, o)
	return v + Vector2i(-1, -1 + o)
static func dir_to(a: Vector2i, b: Vector2i) -> int:
	for d in 6:
		if next(a, d) == b: return d
	return -1
static func dist(a: Vector2i, b: Vector2i) -> int:
	var az := a.y - (a.x - (a.x & 1)) / 2
	var bz := b.y - (b.x - (b.x & 1)) / 2
	return maxi(maxi(absi(a.x - b.x), absi(az - bz)), absi((a.x + az) - (b.x + bz)))
static func at(x: float, z: float) -> Vector2i:
	var q := x / 1.5
	var r := (z - x * S3 / 3.0) / S3
	var s := -q - r
	var rq := roundf(q); var rr := roundf(r); var rs := roundf(s)
	var dq := absf(rq - q); var dr := absf(rr - r); var ds := absf(rs - s)
	if dq > dr and dq > ds: rq = -rr - rs
	elif dr > ds: rr = -rq - rs
	var c := int(rq)
	return Vector2i(c, int(rr) + (c - (c & 1)) / 2)
## The hexagons a building of this size stands on; the first is v. 1 = v alone, 3 = the three round corner c of v (0 = the right one, then clockwise), 7 = v and all six around it.
static func foot(v: Vector2i, size := 1, c := 0) -> Array[Vector2i]:
	var out: Array[Vector2i] = [v]
	if size == 3: out.append(next(v, (c + 1) % 6)); out.append(next(v, (c + 2) % 6))
	elif size == 7: for d in 6: out.append(next(v, d))
	return out
## Which corner (0..5) of v lies nearest to the point (x, z).
static func corner_near(v: Vector2i, p: Vector2) -> int: return posmod(roundi((p - centre(v)).angle() / (PI / 3.0)), 6)
static func corner(v: Vector2i, c: int) -> Vector2: return centre(v) + Vector2.from_angle(c * PI / 3.0)
## The middle of such a piece of ground: for three hexagons the corner they share.
static func middle(cells: Array[Vector2i]) -> Vector2:
	var m := Vector2.ZERO
	for v in cells: m += centre(v)
	return m / cells.size()
## Every hexagon within r steps, nearest first: [how far away, step to it, the line there once World has worked it out] for an even or odd column. That place is there from the start: a list that grows while a thread reads it could bring the game down.
static func near(odd: int, r: int) -> Array:
	var k := r * 2 + odd
	if not _near.has(k):
		var l := []; var o := Vector2i(odd, 0); var known := {}; for q: Array in _near.get(k - 2, []): known[q[1]] = q          # the same hexagon is the same entry in every list, with what World has written into it
		for x in range(-r, r + 1): for y in range(-r - 1, r + 2):
			var u := o + Vector2i(x, y); var d := dist(o, u)
			if d <= r: l.append(known.get(u - o, [d, u - o, null]))
		l.sort_custom(func(a, b): return a[0] < b[0])
		var more := _near.duplicate(); more[k] = l; _near = more; return l          # threads read this too: the old list is never changed under their eyes
	return _near[k]
static var _near := {}
static func _static_init() -> void:
	for r in 13: for odd in 2: near(odd, r)          # so hardly anything is ever added
	for id: String in Rows.all(): if Rows.all()[id].ground: SHAPES[id] = Rows.all()[id].ground          # towers with a file of their own
## Yaw that turns a model's front (Godot -Z) toward a direction (x, z).
static func yaw(d: Vector2) -> float: return atan2(-d.x, -d.y)
static func dir_yaw(d: int) -> float: return yaw(DIRS[d])

# ------------------------------------------------------------------ footprints that can be turned
## What towers stand on (art/HUMANS.md has pictures). Steps [q, r] from the first hexagon, as the tower stands at turn 0, looking up the map: q = columns to the right, r = down the column, so (0,-1) is north, (1,-1) north-east, (1,0) south-east, (0,1) south, (-1,1) south-west, (-1,0) north-west.
## front = where it looks at turn 0, in steps of 30 degrees clockwise from north. from = which of its hexagons it shoots from (none: all of them).
static var SHAPES := {
	"dot": {"cells": [Vector2i(0, 0)], "front": 0},
	"pair": {"cells": [Vector2i(0, 0), Vector2i(1, -1)], "front": -1},
	"triangle": {"cells": [Vector2i(0, 0), Vector2i(-1, 1), Vector2i(0, 1)], "front": 1},
	"row": {"cells": [Vector2i(0, 0), Vector2i(0, 1), Vector2i(0, 2)], "front": 0, "from": [0]},
	"chevron": {"cells": [Vector2i(0, 0), Vector2i(1, 0), Vector2i(-1, 1)], "front": 0},
	"rhombus": {"cells": [Vector2i(0, 0), Vector2i(1, 0), Vector2i(-1, 1), Vector2i(0, 1)], "front": 0},
	"hook": {"cells": [Vector2i(0, 0), Vector2i(0, 1), Vector2i(0, 2), Vector2i(1, 2)], "front": 0, "from": [1]},
	"propeller": {"cells": [Vector2i(0, 0), Vector2i(0, -1), Vector2i(1, 0), Vector2i(-1, 1)], "front": 0, "from": [0]},
	"zigzag": {"cells": [Vector2i(0, 0), Vector2i(-1, 1), Vector2i(1, 0), Vector2i(2, -1)], "front": 0},
	"crescent": {"cells": [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(-1, 2), Vector2i(-1, 1)], "front": 0},
	"ring": {"cells": [Vector2i(0, 0), Vector2i(1, 0), Vector2i(0, -1), Vector2i(1, -1), Vector2i(-1, 0)], "front": 1},
	"cross": {"cells": [Vector2i(0, 0), Vector2i(0, 1), Vector2i(0, 2), Vector2i(0, 3), Vector2i(1, 1), Vector2i(-1, 2)], "front": 0, "from": [0]},
	"flower": {"cells": [Vector2i(0, 0), Vector2i(0, -1), Vector2i(1, -1), Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 1), Vector2i(-1, 0)], "front": 0},
	"little_trebuchet": {"cells": [Vector2i(0, 0), Vector2i(0, 1), Vector2i(-1, 1), Vector2i(-1, 2)], "front": 1}}
static func axial(v: Vector2i) -> Vector2i: return Vector2i(v.x, v.y - (v.x - (v.x & 1)) / 2)
static func unaxial(a: Vector2i) -> Vector2i: return Vector2i(a.x, a.y + (a.x - (a.x & 1)) / 2)
## A step turned clockwise by so many times 60 degrees.
static func spin(a: Vector2i, turn: int) -> Vector2i:
	for i in posmod(turn, 6): a = Vector2i(-a.y, a.x + a.y)
	return a
## The hexagons a tower of this shape covers; the first is always v.
static func stand(shape: String, v: Vector2i, turn := 0) -> Array[Vector2i]: return at_steps(SHAPES[shape].cells, v, turn)
## The hexagons that lie at these steps [q, r] from v, all turned round v: a footprint, or a range that was painted by hand (Data.TOWERS, sees). Turned as steps, so it is the same picture in even and odd columns.
static func at_steps(steps: Array, v: Vector2i, turn := 0) -> Array[Vector2i]:
	var out: Array[Vector2i] = []; var o := axial(v)
	for a: Vector2i in steps: out.append(unaxial(o + spin(a, turn)))
	return out
## Where it looks then: a direction (x, z).
static func front(shape: String, turn := 0) -> Vector2: return Vector2(0, -1).rotated((turn * 2 + int(SHAPES[shape].front)) * PI / 6.0)
## The hexagons of that ground it shoots from.
static func guns(shape: String, on: Array[Vector2i]) -> Array[Vector2i]:
	if not SHAPES[shape].has("from"): return on
	var out: Array[Vector2i] = []
	for i: int in SHAPES[shape].from: out.append(on[i])
	return out
