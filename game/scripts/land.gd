class_name Land
extends RefCounted
## The land of a run as data, so it can grow while it is played: heights and what stands where. Cells may lie anywhere; nothing here or elsewhere assumes a rectangle.
## The first land comes from valley.gd (Land.from(Valley)); any later piece is a script of the same shape. Every list is optional, AT is the cell of ROWS' first number, NONE a hole.
const NONE := -99
var h := {}                        ## cell -> level, -2..16
var box := Rect2()                 ## the middles of all cells lie in it (x, z)
var castle := Vector2i.ZERO
var door := Vector2i.ZERO
var gate := Vector2i.ZERO
var marshal := Vector2i.ZERO
var spawn: Array[Vector2i] = []
var spawn_dir: Array[int] = []     ## the way each enemy gate looks (direction 0..5)
var forest: Array[Vector2i] = []
var crystal: Array[Vector2i] = []
var rocks: Array[Vector2i] = []
var moor: Array[Vector2i] = []     ## flat table tops: every tower may stand there, however high
var bridge: Array[Vector2i] = []   ## the natural bridge; h holds the height one walks on,
var under := {}                    ## and this the level of the ground or water below it
var ice: Array[Vector2i] = []
var tarn: Array[Vector2i] = []     ## the high lake and the pools below its falls
var tarn_level := {}               ## its cells -> the level of the surface
var lawn: Array[Vector2i] = []     ## turf, however high it lies
var high_road: Array[Vector2i] = []        ## where walkers like to go if two ways are equally short
var grove: Array[Vector2i] = []    ## the only trees beyond the map
var beyond := {}                   ## cell -> level of land nobody plays on, only seen; the misty edge follows it where it is given
var falls: Array = []              ## [{top, foot, wide}], the big one first
var kings: Array = []              ## [[cell, direction, size]], each covers seven cells
var notch := Vector2(33, -4)       ## the gap at the end of the valley (x, z): sun and moon stand in it,
var vista := 0                     ## and there the land beyond is drawn so many rows deep, down to the horizon
var look := Vector2.ZERO           ## the camera: where it starts, how far away, how far it may go,
var normal := 27.5
var far := 60.0
var stand := Vector4.ZERO          ## and where it lifts its head to the horizon (x, height, z, distance)
const LISTS := ["spawn", "spawn_dir", "forest", "crystal", "rocks", "moor", "bridge", "ice", "lawn", "falls", "kings", "high_road", "grove"]

static func from(script: GDScript) -> Land:
	var c := script.get_script_constant_map(); var l := Land.new(); var at: Vector2i = c.get("AT", Vector2i.ZERO)
	for r in c.ROWS.size():
		for i in c.ROWS[r].size():
			if c.ROWS[r][i] != NONE: l.h[at + Vector2i(i, r)] = c.ROWS[r][i]
	for k: String in LISTS:
		(l.get(k) as Array).assign(c.get(k.to_upper(), []))
	l.under = c.get("UNDER", {}).duplicate()
	for v in l.bridge: if not l.under.has(v): l.under[v] = -2
	for t: Dictionary in [c.get("TARN", {}), c.get("POOL", {})]: for v in t.get("cells", []): l.tarn.append(v); l.tarn_level[v] = t.get("level", l.h[v])
	var out: Array = c.get("BEYOND", []); var from := at - Vector2i(c.get("BEYOND_SIDE", 0), c.get("BEYOND_BACK", 0))
	for r in out.size(): for i in out[r].size(): if out[r][i] != NONE and not l.h.has(from + Vector2i(i, r)): l.beyond[from + Vector2i(i, r)] = out[r][i]
	for k: String in ["castle", "door", "gate", "marshal", "look", "normal", "far", "stand", "notch", "vista"]: if c.has(k.to_upper()): l.set(k, c[k.to_upper()])
	l.measure(); return l
## Adds a piece of land and gives back its new cells. Where both have ground, what was there stays. A new enemy gate gets the next number.
func extend(other: Land) -> Array[Vector2i]:
	var fresh: Array[Vector2i] = []
	for v: Vector2i in other.h: if not h.has(v): h[v] = other.h[v]; fresh.append(v)
	var on := {}; for v in fresh: on[v] = true
	for i in other.spawn.size(): if on.has(other.spawn[i]): spawn.append(other.spawn[i]); spawn_dir.append(other.spawn_dir[i])
	for k: String in ["forest", "crystal", "rocks", "moor", "bridge", "ice", "tarn", "lawn", "high_road"]: (get(k) as Array).append_array(other.get(k).filter(func(v): return on.has(v)))
	for v in other.under: if on.has(v): under[v] = other.under[v]
	for v in other.tarn_level: if on.has(v): tarn_level[v] = other.tarn_level[v]
	beyond.merge(other.beyond, true); for v in fresh: beyond.erase(v)
	falls.append_array(other.falls); grove.append_array(other.grove); kings.append_array(other.kings); far = maxf(far, other.far); measure()
	return fresh
func measure() -> void:
	var a := Vector2(INF, INF); var b := -a
	for v: Vector2i in h: var c := Hex.centre(v); a = a.min(c); b = b.max(c)
	box = Rect2(a, b - a)
