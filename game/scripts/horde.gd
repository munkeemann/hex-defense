class_name Horde
## What the crowd carries besides its models: the cards behind Game.feet (feet.gdshader), six for each enemy, and who bears a torch.
static func mesh() -> ArrayMesh:
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for part in 6: for q: Vector2 in [Vector2(-1, -1), Vector2(-1, 1), Vector2(1, 1), Vector2(-1, -1), Vector2(1, 1), Vector2(1, -1)]: st.set_uv(Vector2(q.x * 0.5 + 0.5, 0.5 - q.y * 0.5 if part == 3 else q.y * 0.5 + 0.5)); st.set_uv2(Vector2(part, 0)); st.add_vertex(Vector3(q.x, q.y, 0))
	return st.commit()
const BEARERS := ["goblin", "orc", "wolf_rider", "ironclad", "troll", "skeleton"]          ## the others have their hands full, hide, swim or fly
const RED := ["troll", "juggernaut", "champion", "wolf_rider", "shade"]
static var luck := RandomNumberGenerator.new()          ## the dice of looks alone
static var _nr := 0           ## counted, not diced: looks may not change a match
static func torch(kind: String) -> float: _nr += 1; return float(_nr % 7 in [0, 3] and kind in BEARERS)
static func eyes(f: Foe) -> float: return 2.0 if f.casts or f.kind in ["skeleton", "lich"] else 1.0 if f.kind in RED or f.tag == "boss" else 0.0
## All are drawn larger than the rules say they are, the smallest most: from where one plays a goblin was a dozen dots tall. Only for the eye: reach, blows and the way go by d.size. Kings have the size they were made in (Foe.become).
const DRAWN := {"goblin": 1.70, "sneak": 1.68, "spiderling": 1.60, "newtling": 1.52, "skeleton": 1.52, "orc": 1.48, "ironclad": 1.40, "shaman": 1.44, "shade": 1.34, "wolf_rider": 1.32, "necromancer": 1.32, "harpy": 1.20, "brood_sac": 1.25,
	"troll": 1.20, "river_troll": 1.20, "juggernaut": 1.17, "wyvern": 1.10, "lich": 1.16, "orc_raft": 1.14, "champion": 1.13}
const SPREAD := 1.5          ## the two sides of the road lie so much further apart for the eye than for the rules, or the larger ones would melt into one lump
const OURS := 1.28           ## our own soldiers and workers,
const GATE := 1.22           ## and the enemies' gates: a troll still fits under the arch

# ------------------------------------------------------------------ each of the crowd in one piece
## A creature is made of a dozen stiff parts, each a mesh of its own, and an AnimationPlayer that moved every one of them: 130 enemies were 1,600 things to move, to sort and to draw.
## Here all parts of a kind are sewn into one mesh, once, when the first of them is made (behind the title: Warm). Where each part is in every thirtieth of a second of every clip is written into one picture, the sheet, and the paint looks it up (shaders/foe_pose.gdshaderinc).
## So he is one thing, and what he does costs nothing while he does it: only a change is told to him (Foe.shows). Kings keep their parts (Foe.apart): they wear things and change shape.
##     --parts: everybody of parts, as it was, to compare
class Sewn:
	var mesh: ArrayMesh
	var led: ArrayMesh       ## the same with a war banner on his back: the captain of a night (Horde.heads)
	var clips := {}          ## name: [its first dot, its frames (below nought: it ends and stays), frames a second, frames of one round of his walk in it]
	var stride := 0          ## dots a frame: three for each part
	var tall := 1.0
	var tris := []           ## how many triangles: near by, and the coarser ones from afar
	var turns := false       ## he has a head that can look round
	var bends := {}          ## where his trunk is in clips that take it elsewhere than his walk does: two for each frame, how far it has moved and (how far it leans aside, how far backwards, how far it has turned round). For eyes, torch and bar (Antics.bears)
static var sewn := {}
static var sheet: Image
static var poses: ImageTexture
static var row := 0           ## the next empty row of the sheet
static var clock := 10.0      ## match time for all that moves by itself; it begins anew when nobody is there (Antics.tick): so small numbers stay exact
static var paint: ShaderMaterial
static var end: ShaderMaterial
const SHEET := 1024          ## dots in a row, as in the paint
const ROWS := 256
const BEAT := 30.0           ## frames a second
const COARSE := 0.6          ## he takes the coarser shapes this much earlier: a whole body changes them all at once and so holds on to the fine one longer than its parts did
const GLOW := ["", "glow_eye", "glow_eye_red", "glow_lich", "glow_frost", "glow_magic", "glow_fire", "glow_ember"]
const HEADS := ["Head", "WolfHead"]
static func whole(kind: String) -> Sewn:
	if sewn.has(kind): return sewn[kind]
	sewn[kind] = null; if "--parts" in OS.get_cmdline_user_args(): return null
	var s := Models.scene("units", kind); if s == null: return null
	paints(); var t: Node3D = s.instantiate(); var ap := Models.anim(t); if ap and ap.has_animation("walk"): sewn[kind] = sew(kind, t, ap)
	t.free(); return sewn[kind]
static func paints() -> void:
	if paint: return
	sheet = Image.create_empty(SHEET, ROWS, false, Image.FORMAT_RGBAH); poses = ImageTexture.create_from_image(sheet); paint = ShaderMaterial.new(); paint.shader = load("res://shaders/foe_whole.gdshader"); end = ShaderMaterial.new(); end.shader = load("res://shaders/foe_end.gdshader"); Foe.paints()
	for m: ShaderMaterial in [paint, end, Foe.ghost, Foe.unseen]: m.set_shader_parameter("poses", poses)
	tell()
static var _lit := -1.0
## The hour, and how strongly eyes and magic shine now (Models.set_night).
static func tell() -> void:
	if not paint: return
	for m: ShaderMaterial in [paint, end, Foe.ghost, Foe.unseen]: m.set_shader_parameter("clock", clock)
	var now: float = (Models.mat("glow_lich") as StandardMaterial3D).emission_energy_multiplier; if now == _lit: return
	_lit = now; var l := PackedVector4Array(); for k: String in GLOW: var m: StandardMaterial3D = Models.mat(k) if k else null; var c := m.albedo_color.srgb_to_linear() if m else Color.BLACK; l.append(Vector4(c.r, c.g, c.b, m.emission_energy_multiplier if m else 0.0))
	paint.set_shader_parameter("glows", l)

## Everything one needs of the parts to write down how they stand.
class Rig:
	var at := {}             ## name of a part: its number
	var up := PackedInt32Array()          ## what it hangs on
	var own := PackedInt32Array()         ## which of them one sees
	var rest: Array[Transform3D] = []
	var rq: Array[Quaternion] = []
	var rs := PackedVector3Array()
	var p := PackedVector3Array()
	var q: Array[Quaternion] = []
	var s := PackedVector3Array()
	var all: Array[Transform3D] = []
	var dots := PackedFloat32Array()
	var frames := 0
	var trunk := 0
	var trunks: Array[Transform3D] = []
	func add(n: Node, on: int) -> void:
		for c in n.get_children():
			if not c is Node3D: continue
			var i := up.size(); at[str(c.name)] = i; up.append(on); rest.append(c.transform); rq.append(c.transform.basis.get_rotation_quaternion()); rs.append(c.transform.basis.get_scale()); if c is MeshInstance3D: own.append(i)
			add(c, i)
	func still() -> void: p.clear(); for x in rest: p.append(x.origin)
	func begin() -> void: still(); q = rq.duplicate(); s = rs.duplicate(); all.resize(up.size())
	func pose(a: Animation, l: Array, t: float) -> void:
		begin()
		for x: Array in l:
			match x[0]:
				Animation.TYPE_POSITION_3D: p[x[1]] = a.position_track_interpolate(x[2], t)
				Animation.TYPE_ROTATION_3D: q[x[1]] = a.rotation_track_interpolate(x[2], t).normalized()
				Animation.TYPE_SCALE_3D: s[x[1]] = a.scale_track_interpolate(x[2], t)
	func stand(lead: Transform3D) -> void:
		for i in up.size():
			var b := Basis(q[i]); if s[i] != Vector3.ONE: b = b * Basis.from_scale(s[i])
			all[i] = (lead if up[i] < 0 else all[up[i]]) * Transform3D(b, p[i])
	func put(lead := Transform3D.IDENTITY) -> void:
		stand(lead); frames += 1; trunks.append(all[trunk])
		for i in own: var m := all[i]; var b := m.basis; var o := m.origin; dots.append_array(PackedFloat32Array([b.x.x, b.y.x, b.z.x, o.x, b.x.y, b.y.y, b.z.y, o.y, b.x.z, b.y.z, b.z.z, o.z]))
static func sew(kind: String, t: Node3D, ap: AnimationPlayer) -> Sewn:
	var o := Sewn.new(); var r := Rig.new(); r.add(t, -1); r.begin(); r.stand(Transform3D.IDENTITY); o.stride = r.own.size() * 3; var nodes := {}; name_all(t, nodes, r.at); var box := AABB(); var names := r.at.keys()
	for i in r.own: var b: AABB = r.all[i] * (nodes[i] as MeshInstance3D).mesh.get_aabb(); box = b if box.size == Vector3.ZERO else box.merge(b)
	o.tall = clampf(box.end.y, 0.3, 15.9); o.turns = HEADS.any(func(k): return r.at.has(k)); var weapon: String = "ForeR" if r.at.has("ForeR") else "ArmR" if r.at.has("ArmR") else "RiderArm"
	# all points, each in the place it has in its own part. For the coarser shapes from afar (lods) the parts are laid out side by side: else one would be sewn to the next
	var vs := PackedVector3Array(); var ns := PackedVector3Array(); var cs := PackedColorArray(); var uv := PackedVector2Array(); var uv2 := PackedVector2Array(); var ix := PackedInt32Array(); var apart := PackedVector3Array()
	for k in r.own.size():
		var mi: MeshInstance3D = nodes[r.own[k]]; var bits := (2 if str(mi.name) in HEADS else 0) | (4 if str(mi.name) == weapon else 0); var off := Vector3(k * 40.0, 0, 0)
		for i in mi.mesh.get_surface_count():
			var a := mi.mesh.surface_get_arrays(i); if a.is_empty() or a[Mesh.ARRAY_VERTEX] == null: continue
			var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var first := vs.size(); var m := mi.mesh.surface_get_material(i); var glow := 0; for g in range(1, GLOW.size()): if Models.mat(GLOW[g]) == m: glow = g
			var c: PackedColorArray = a[Mesh.ARRAY_COLOR] if a[Mesh.ARRAY_COLOR] != null else PackedColorArray(); if c.size() != v.size(): c.resize(v.size()); c.fill(Color.WHITE)
			var u := PackedVector2Array(); u.resize(v.size()); u.fill(Vector2(bits + int(m == Models.mat("unit_metal")), glow)); uv.append_array(u); u.fill(Vector2(k, o.stride + o.tall / 16.0)); uv2.append_array(u)
			vs.append_array(v); ns.append_array(a[Mesh.ARRAY_NORMAL]); cs.append_array(c); apart.append_array(Transform3D(Basis.IDENTITY, off) * v)
			if a[Mesh.ARRAY_INDEX] != null: for q: int in a[Mesh.ARRAY_INDEX]: ix.append(q + first)
			else: for q in v.size(): ix.append(q + first)
	var l := []; l.resize(Mesh.ARRAY_MAX); l[Mesh.ARRAY_VERTEX] = vs; l[Mesh.ARRAY_NORMAL] = ns; l[Mesh.ARRAY_COLOR] = cs; l[Mesh.ARRAY_TEX_UV] = uv; l[Mesh.ARRAY_TEX_UV2] = uv2; l[Mesh.ARRAY_INDEX] = ix
	var far := l.duplicate(); far[Mesh.ARRAY_VERTEX] = apart; far[Mesh.ARRAY_TEX_UV] = null; far[Mesh.ARRAY_TEX_UV2] = null; var im := ImporterMesh.new(); im.add_surface(Mesh.PRIMITIVE_TRIANGLES, far); im.generate_lods(25.0, 60.0, []); var lods := {}
	for k in im.get_surface_lod_count(0): lods[im.get_surface_lod_size(0, k)] = im.get_surface_lod_indices(0, k)
	hull(l, lods); var back := -1
	for k: String in ["Rider", "Body"]: if r.at.has(k) and r.own.has(r.at[k]): back = r.own.find(r.at[k])
	if back >= 0: o.led = bear(l, lods, back, r.all[r.own[back]], (nodes[r.own[back]] as MeshInstance3D).mesh.get_aabb(), o)
	o.tris = [ix.size() / 3] + lods.values().map(func(x): return x.size() / 3); o.mesh = ArrayMesh.new(); o.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, l, [], lods); o.mesh.surface_set_material(0, paint)
	var wide := maxf(maxf(absf(box.position.x), box.end.x), maxf(absf(box.position.z), box.end.z)) + 0.35 * o.tall + 0.3; o.mesh.custom_aabb = AABB(Vector3(-wide, box.position.y - 0.3 * o.tall, -wide), Vector3(wide * 2.0, box.size.y + 1.0 * o.tall, wide * 2.0)); if o.led: o.led.custom_aabb = o.mesh.custom_aabb.grow(0.3 * o.tall)          # he may jump out of it a little: better than a shadow map full of those who are not there
	# and how the parts stand
	for k: String in ["Rider", "Body"]: if r.at.has(k): r.trunk = r.at[k]
	for k: String in ap.get_animation_list(): if k != "idle": o.clips[k] = clip(r, tracks(r, ap, k), ap.get_animation(k), k, o.tall)
	var walk := ap.get_animation("walk"); var moods: Dictionary = Antics.MOODS.get(kind, {}); for k: String in moods: if names.any(func(n): return moods[k].parts.has(n)): o.clips[k] = mood(r, tracks(r, ap, "walk"), walk, moods[k])
	var rows := ceili(r.dots.size() / 4.0 / SHEET); if row + rows > ROWS: push_error("the sheet of poses is full: " + kind); return null
	r.dots.resize(rows * SHEET * 4); var img := Image.create_from_data(SHEET, rows, false, Image.FORMAT_RGBAF, r.dots.to_byte_array()); img.convert(Image.FORMAT_RGBAH); sheet.blit_rect(img, Rect2i(0, 0, SHEET, rows), Vector2i(0, row)); poses.update(sheet)
	for k: String in o.clips: if not k in ["walk", "death"]: var way := bent(r.trunks, o.clips[k], o.clips.walk if moods.has(k) else o.clips[k]); if way: o.bends[k] = way
	for x: Array in o.clips.values(): x[0] = row * SHEET + x[0] * o.stride
	row += rows; return o
## Round the whole body lies a second skin with its inside out (UV.x + 8): what of it looks out behind him is his light edge by night (foe_whole.gdshader). Every place of a part is in it only once, with one direction, or the skin would tear at each hard edge. It is part of the same mesh and costs no draw.
static func hull(l: Array, lods: Dictionary) -> void:
	var vs: PackedVector3Array = l[Mesh.ARRAY_VERTEX]; var ns: PackedVector3Array = l[Mesh.ARRAY_NORMAL]; var cs: PackedColorArray = l[Mesh.ARRAY_COLOR]; var uv: PackedVector2Array = l[Mesh.ARRAY_TEX_UV]; var uv2: PackedVector2Array = l[Mesh.ARRAY_TEX_UV2]; var ix: PackedInt32Array = l[Mesh.ARRAY_INDEX]
	var had := {}; var to := PackedInt32Array(); to.resize(vs.size()); var many := vs.size(); var out_ := PackedVector3Array()
	for i in many:
		var key := Vector4i(roundi(vs[i].x * 500.0), roundi(vs[i].y * 500.0), roundi(vs[i].z * 500.0), int(uv2[i].x + 0.5))
		if not had.has(key): had[key] = vs.size(); vs.append(vs[i]); out_.append(Vector3.ZERO); cs.append(cs[i]); var bits := int(uv[i].x + 0.5); uv.append(Vector2(bits + 8, uv[i].y if bits & CLOTH else 0.0)); uv2.append(uv2[i])
		to[i] = had[key]
	for t in range(0, ix.size(), 3):          # each face pulls with its size: a finely cut corner has no more say than a plain one
		var a := vs[ix[t]]; var n := (vs[ix[t + 2]] - a).cross(vs[ix[t + 1]] - a); for q in 3: out_[to[ix[t + q]] - many] += n
	for i in out_.size(): ns.append(out_[i].normalized() if out_[i].length_squared() > 1e-14 else Vector3.UP)
	var inside := func(x: PackedInt32Array) -> PackedInt32Array:
		var o := x.duplicate(); for t in range(0, x.size(), 3): o.append(to[x[t]]); o.append(to[x[t + 2]]); o.append(to[x[t + 1]])
		return o
	l[Mesh.ARRAY_VERTEX] = vs; l[Mesh.ARRAY_NORMAL] = ns; l[Mesh.ARRAY_COLOR] = cs; l[Mesh.ARRAY_TEX_UV] = uv; l[Mesh.ARRAY_TEX_UV2] = uv2; l[Mesh.ARRAY_INDEX] = inside.call(ix); for k in lods: lods[k] = inside.call(lods[k])
## What the captain bears: the banner (art/captain.py), sewn to his trunk, so that it leans, leaps and falls with him and is still one thing to draw. Its cloth hangs in the wind: UV.x + 16, and UV.y = half of how freely.
const CLOTH := 16
static var banner := []          ## its two parts, each with its light edge: [all arrays, whose nought is where the pole sits in his belt]
static func bear(l: Array, lods: Dictionary, part: int, at: Transform3D, box: AABB, o: Sewn) -> ArrayMesh:
	if banner.is_empty():
		var s := Models.scene("units", "captain_banner"); if s == null: return null
		var t := s.instantiate()
		for n: MeshInstance3D in t.find_children("*", "MeshInstance3D", true, false): for i in n.mesh.get_surface_count():
			var a := n.mesh.surface_get_arrays(i); var v: PackedVector3Array = a[Mesh.ARRAY_VERTEX]; var u := PackedVector2Array(); var u2 := PackedVector2Array(); u2.resize(v.size()); var flies := n.name == "Cloth"; var steel := float(n.mesh.surface_get_material(i) == Models.mat("unit_metal"))
			for p in v: u.append(Vector2(CLOTH, clampf((1.12 - p.y) / 0.60, 0.0, 1.0) * 0.45) if flies else Vector2(steel, 0.0))
			var q := []; q.resize(Mesh.ARRAY_MAX); q[Mesh.ARRAY_VERTEX] = v; q[Mesh.ARRAY_NORMAL] = a[Mesh.ARRAY_NORMAL]; q[Mesh.ARRAY_COLOR] = a[Mesh.ARRAY_COLOR]; q[Mesh.ARRAY_TEX_UV] = u; q[Mesh.ARRAY_TEX_UV2] = u2; q[Mesh.ARRAY_INDEX] = a[Mesh.ARRAY_INDEX]; hull(q, {}); banner.append(q)
		t.free()
	var b := at * box; var k := b.end.y if part >= 0 else o.tall; k = clampf(k, 0.55 * o.tall, o.tall); var to := at.affine_inverse() * Transform3D(Basis.from_scale(Vector3.ONE * k * 0.82), Vector3(0.0, lerpf(b.position.y, b.end.y, 0.35), b.end.z - 0.04 * k)); var m := l.duplicate(); var many := lods.duplicate()
	for q: Array in banner:
		var first: int = m[Mesh.ARRAY_VERTEX].size(); var u2 := PackedVector2Array(); u2.resize(q[Mesh.ARRAY_VERTEX].size()); u2.fill(Vector2(part, o.stride + o.tall / 16.0)); var ix := PackedInt32Array(); for i: int in q[Mesh.ARRAY_INDEX]: ix.append(i + first)
		m[Mesh.ARRAY_VERTEX] = m[Mesh.ARRAY_VERTEX] + to * (q[Mesh.ARRAY_VERTEX] as PackedVector3Array); m[Mesh.ARRAY_NORMAL] = m[Mesh.ARRAY_NORMAL] + Transform3D(at.basis.orthonormalized().inverse(), Vector3.ZERO) * (q[Mesh.ARRAY_NORMAL] as PackedVector3Array); m[Mesh.ARRAY_COLOR] = m[Mesh.ARRAY_COLOR] + q[Mesh.ARRAY_COLOR]; m[Mesh.ARRAY_TEX_UV] = m[Mesh.ARRAY_TEX_UV] + q[Mesh.ARRAY_TEX_UV]; m[Mesh.ARRAY_TEX_UV2] = m[Mesh.ARRAY_TEX_UV2] + u2; m[Mesh.ARRAY_INDEX] = m[Mesh.ARRAY_INDEX] + ix; for j in many: many[j] = many[j] + ix
	var a := ArrayMesh.new(); a.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, m, [], many); a.surface_set_material(0, paint); return a

# ------------------------------------------------------------------ the captain
## One great figure a night, so that a crowd is not just a crowd: the strongest who walks leads the others, drawn much larger, with the banner on his back, and the ground feels his steps (Antics.treads). Looks only: health, pace, reach, blows and his place among the others are those of his kind.
const LEAD := 2.45           ## so tall he is drawn, and in any case so much larger than others of his kind,
const OVER := 1.22
const BOSS := 2.95           ## and a boss who has no model of his own size
static var first: Array       ## who leads tonight: his line of Game.queue
static var chiefs := []       ## he and the bosses, as long as they are on the land
## Before the first of them comes out (Game.start_night). A boss, if there is one; else the first of the strongest kind on foot, for one who flies or swims bears no banner, and one nobody sees leads nobody.
static func choose(queue: Array) -> void:
	first = []; chiefs.clear(); var best := 0.0
	for q: Array in queue:
		var d: Dictionary = Data.FOES[q[1]]; var on: bool = d.climb < 90 and not "stealth" in d.get("traits", []); var k: float = d.hp + (1e5 if on else 0.0) + (1e6 if on and q.size() > 5 and q[5] == "boss" else 0.0)
		if k > best: best = k; first = q
static func heads(f: Foe, q: Array) -> void:
	if f.whole == null or not (is_same(q, first) or f.tag == "boss"): return
	var k := f.whole.tall * f.bulk * f.grown; var to := maxf((BOSS if f.tag == "boss" else LEAD) / k, f.drawn * OVER); if f.air or f.wet: to = minf(to, f.drawn * 1.45)
	chiefs.append(f); f.kin = f.drawn; f.gait *= to / f.drawn; f.drawn = to; f.leads = is_same(q, first); f.model.scale = Vector3.ONE * f.bulk * f.grown * to; if f.shade: f.shade.scale *= 1.3
	if f.whole.led and not f.air and not f.wet: f.body.mesh = f.whole.led; f.torch = 0.0

# ------------------------------------------------------------------ each in a file of his own
## The rules let a crowd walk in one narrow track (Foe.lane); drawn like that they melt into a lump. So each of them is drawn in a file of his own, over the whole width of the road. Twice on every hexagon he looks round: as long as nobody will be in his way he keeps his place, else he takes the nearest that is free, beside it or on level ground a step before or behind, and goes over to it on the way (Foe.place). The rules know nothing of it: they ask Foe.at, and the shots one sees fly to Foe.breast.
const OUT := 0.70            ## so far from the middle on open ground,
const RIM := 0.40            ## and where a wall, a drop or a building stands beside the road: the rim between two hexagons is only one long
const OFF := 0.48            ## so far at most from where the rules have him: towers, blows and stones reach him there, too
const BODY := 0.6            ## how wide a body is, of his height
const GAP := 0.42            ## so much of the two widths should lie between two of them
const TRIES := 6
const FORE := 0.40           ## the step he may be drawn before or behind his place, where the ground is level
const NEAR := 0.06           ## so little in his way is no reason for it,
const WORTH := 0.75          ## and nobody moves unless it gets so much better: in a jam they would only push to and fro
static var none := []
static var stands := {}      ## hexagon: who is on it
static func leave(f: Foe) -> void: if stands.has(f.stood): var l: Array = stands[f.stood]; l.erase(f); if l.is_empty(): stands.erase(f.stood)
static func open(w: World, h: int, c: Vector2i) -> bool: return w.h.get(c, -99) == h and not w.occ.has(c)
static func file(f: Foe, w: World) -> void:
	var p := f.path; var i := f.i; var v := p[i]; var n := p.size() - 1; var wide := f.size * f.drawn * BODY
	if f.stood != v: f.broad = GAP * wide; leave(f); f.stood = v; (stands.get_or_add(v, []) as Array).append(f); f.room.x = -1.0
	if not f.seen: return          # far outside the picture nobody needs a file: he has time to find one before he comes into it
	if f.room.x < 0.0:          # how much room there is here, only once
		f.room = Vector2(RIM, RIM); var y := f.road.y; f.level = i < n - 1 and y[i] == y[i + 1] and y[i] == y[i + 2] and (i == 0 or y[i] == y[i - 1])
		if i < n:
			var d := Hex.dir_to(v, p[i + 1]); var h: int = w.h.get(v, -99)
			if d >= 0 and w.h.get(p[i + 1], -99) == h: f.room = Vector2(OUT if open(w, h, Hex.next(v, (d + 5) % 6)) else RIM, OUT if open(w, h, Hex.next(v, (d + 1) % 6)) else RIM)
	var fits := maxf(1.0 - 0.5 * wide, 0.30); var low := maxf(-minf(f.room.x, fits), f.lane - OFF); var high := minf(minf(f.room.y, fits), f.lane + OFF)
	# who will be beside him on the next stretch, four numbers each: how far before him he is now, and then, how far apart they should be, his file
	var l := PackedFloat32Array(); var mine := f.speed * f.quick; var secs := 1.5 / maxf(mine, 0.1); var fore := FORE if f.level else 0.0; var at_s := f.s
	var own := f.broad + fore          # (all of this is asked of every neighbour of everybody: each word counts)
	for k in range(maxi(-1, -i), mini(2, n - i + 1)):
		var here: Array = stands.get(p[i + k], none); var on := k - at_s
		for o: Foe in here:
			var a := (on + o.s) * 1.732 + o.fored; var need := own + o.broad; if a > need + 1.5 or o == f or o.dead: continue          # nobody runs into him so soon
			var b := a + (o.pace * o.gait - mine) * secs          # (that is how fast he goes just now, whatever holds him up)
			if a * b <= 0.0 or minf(absf(a), absf(b)) < need: l.append(a); l.append(b); l.append(need - fore); l.append(o.filed)
	var at := clampf(f.filed, low, high); var step := f.fored if f.level else 0.0; f.filed = at; f.fored = step; var many := l.size(); if many == 0: return
	if many > 32: f.half = true          # in a jam of more than eight a second look finds nothing better
	var best := 1e9; var luck := fposmod(f.phase * 7.3, 1.0); var free := (high - low) / TRIES; var to := at; var ahead := step
	for t in (4 if fore > 0.0 else 1):
		var y := step if t == 0 else 0.0 if t == 1 else fore if t == 2 else -fore; if t > 0 and y == step: continue
		for k in range(-1, TRIES):
			var x := at if k < 0 else low + free * (k + luck); var bad := 0.10 * absf(x - at) + 0.08 * absf(y); var j := 0
			while j < many and bad < best:
				var a := l[j] - y; var b := l[j + 1] - y; var m := 0.0 if a * b <= 0.0 else minf(absf(a), absf(b)); var d := x - l[j + 3]; var need := l[j + 2]; d = m * m + d * d; if d < need * need: var e := 1.0 - sqrt(d) / need; bad += e * e
				j += 4
			if t == 0 and k < 0:
				if bad <= 0.0: return
				best = bad * WORTH
			elif bad < best: best = bad; to = x; ahead = y
		if best < NEAR * WORTH: break
	f.filed = to; f.fored = ahead
## A clip as his trunk feels it, seen from the plain walk (or from how he began). Nothing, if it hardly moves.
static func bent(l: Array[Transform3D], c: Array, plain: Array) -> PackedVector3Array:
	var o := PackedVector3Array(); var most := 0.0; var round_: int = plain[1] if plain[1] > 0 else 1
	for i in absi(c[1]):
		var d := l[c[0] + i] * l[plain[0] + i % round_].affine_inverse(); var b := d.basis.orthonormalized(); var top := b.y; var lean := acos(clampf(top.y, -1.0, 1.0)); var front := (Basis(Vector3(top.z, 0, -top.x).normalized(), -lean) * b if lean > 0.001 else b) * Vector3.FORWARD; var turned := atan2(-front.x, -front.z)
		var way := Vector2(top.x, top.z).normalized() * lean
		if o: var last := Vector2(o[-1].x, o[-1].y); var other := way * (1.0 - TAU / lean) if lean > 0.001 else way; if other.distance_to(last) < way.distance_to(last): way = other          # somebody who turns right over goes on turning
		if o: turned = o[-1].z + angle_difference(o[-1].z, turned)
		o.append(d.origin); o.append(Vector3(way.x, way.y, turned)); most = maxf(most, maxf(d.origin.length(), maxf(lean, absf(turned))))
	return o if most > 0.03 else PackedVector3Array()
static func name_all(n: Node, out: Dictionary, at: Dictionary) -> void: for c in n.get_children(): if c is Node3D: out[at[str(c.name)]] = c; name_all(c, out, at)
static func tracks(r: Rig, ap: AnimationPlayer, k: String) -> Array:
	var a := ap.get_animation(k); var l := []; for i in a.get_track_count(): var p := a.track_get_path(i); var n := str(p.get_name(p.get_name_count() - 1)); if r.at.has(n) and a.track_get_type(i) in [Animation.TYPE_POSITION_3D, Animation.TYPE_ROTATION_3D, Animation.TYPE_SCALE_3D]: l.append([a.track_get_type(i), r.at[n], i])
	return l
## One clip of the model. A walk goes round; a blow gets more body: he draws back, throws himself forward with it and rocks back (it lands after 0.4 seconds, as the rules have it: Foe.step).
static func clip(r: Rig, l: Array, a: Animation, k: String, tall: float) -> Array:
	var first := r.frames; var n := maxi(roundi(a.length * BEAT), 1)
	if k == "walk": for i in n: r.pose(a, l, a.length * i / n); r.put()
	else:
		var arms := []; if k == "attack": for q: String in r.at: if q.begins_with("Arm") or q.begins_with("Fore") or q == "RiderArm": arms.append(r.at[q])
		n += 1
		for i in n:
			var t := minf(i / BEAT, a.length); r.pose(a, l, t); if k != "attack": r.put(); continue
			for j: int in arms: r.q[j] = r.rq[j].slerp(r.q[j], 1.22)
			var back := smoothstep(0.0, 0.24, t) * (1.0 - smoothstep(0.26, 0.40, t)); var on := smoothstep(0.26, 0.40, t) * (1.0 - smoothstep(0.52, 0.80, t)); r.put(Transform3D(Basis(Vector3.RIGHT, 0.15 * back - 0.26 * on), Vector3(0, 0.05 * tall * sin(PI * clampf((t - 0.24) / 0.18, 0, 1)), (0.11 * back - 0.24 * on) * tall)))
	return [first, n if k == "walk" else -n, n / a.length if k == "walk" else BEAT, n]
## A small moment on the way, made of his walk: whole rounds of it, the legs go on, and some parts do something else for a while. It begins and ends with the plain walk, so nobody sees the seam. (An entrance begins at once.)
static func mood(r: Rig, l: Array, a: Animation, m: Dictionary) -> Array:
	var first := r.frames; var n := maxi(roundi(a.length * BEAT), 1); var lead: float = 0.0 if m.has("now") else a.length; var rounds := ceili((lead + m.secs) / a.length) + 1; var rate := n / a.length; var hop: Array = m.get("hop", [0.0, 1.0])
	for i in n * rounds:
		var t := i / rate - lead; r.pose(a, l, a.length * (i % n) / n); var on := 0.0 if t < 0.0 else (1.0 if m.has("now") else smoothstep(0.0, 0.20, t)) * (1.0 - smoothstep(m.secs - 0.28, m.secs, t))
		if on > 0.0:
			for k: String in m.parts:
				if not r.at.has(k): continue
				var j: int = r.at[k]; var x: Array = m.parts[k]; var e: Vector3 = x[0] + (x[1] * sin(TAU * x[2] * t) if x.size() > 1 else Vector3.ZERO); r.q[j] = r.q[j].slerp((Quaternion.from_euler(e) * r.rq[j]).normalized(), on)
		r.put(Transform3D(Basis(Vector3.UP, TAU * m.get("spin", 0.0) * smoothstep(0.0, m.secs, t)), Vector3(0, hop[0] * absf(sin(PI * hop[1] * t)) * on, 0)))
	return [first, n * rounds, rate, n]
