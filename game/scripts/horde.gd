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
	hull(l, lods)
	o.tris = [ix.size() / 3] + lods.values().map(func(x): return x.size() / 3); o.mesh = ArrayMesh.new(); o.mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, l, [], lods); o.mesh.surface_set_material(0, paint)
	var wide := maxf(maxf(absf(box.position.x), box.end.x), maxf(absf(box.position.z), box.end.z)) + 0.35 * o.tall + 0.3; o.mesh.custom_aabb = AABB(Vector3(-wide, box.position.y - 0.3 * o.tall, -wide), Vector3(wide * 2.0, box.size.y + 1.0 * o.tall, wide * 2.0))          # he may jump out of it a little: better than a shadow map full of those who are not there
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
		if not had.has(key): had[key] = vs.size(); vs.append(vs[i]); out_.append(Vector3.ZERO); cs.append(cs[i]); uv.append(Vector2(int(uv[i].x + 0.5) + 8, 0)); uv2.append(uv2[i])
		to[i] = had[key]
	for t in range(0, ix.size(), 3):          # each face pulls with its size: a finely cut corner has no more say than a plain one
		var a := vs[ix[t]]; var n := (vs[ix[t + 2]] - a).cross(vs[ix[t + 1]] - a); for q in 3: out_[to[ix[t + q]] - many] += n
	for i in out_.size(): ns.append(out_[i].normalized() if out_[i].length_squared() > 1e-14 else Vector3.UP)
	var inside := func(x: PackedInt32Array) -> PackedInt32Array:
		var o := x.duplicate(); for t in range(0, x.size(), 3): o.append(to[x[t]]); o.append(to[x[t + 2]]); o.append(to[x[t + 1]])
		return o
	l[Mesh.ARRAY_VERTEX] = vs; l[Mesh.ARRAY_NORMAL] = ns; l[Mesh.ARRAY_COLOR] = cs; l[Mesh.ARRAY_TEX_UV] = uv; l[Mesh.ARRAY_TEX_UV2] = uv2; l[Mesh.ARRAY_INDEX] = inside.call(ix); for k in lods: lods[k] = inside.call(lods[k])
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
