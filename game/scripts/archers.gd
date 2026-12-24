class_name Archers
extends Node3D
## The archers on an Archer Tower: how many, where they stand, which bow they hold, whom they look at. Only what one sees; whom each shoots and when is in tower.gd (pair, late).
## assets/towers/archer_man.glb: "idle", "fire" (the arrow leaves 0.10 s after its start), Muzzle, one of Bow BowB1 BowB2 BowB3 (the highest b), Cloak and Hood or CloakRoyal and HoodRoyal. archer.glb: empty nodes Stand (one alone, the middle), Ring2_1 ... Ring4_4 (two and more).
## Without either of the two files nobody stands there, and the tower shoots as any other.
const BOWS := ["Bow", "BowB1", "BowB2", "BowB3"]
const ROUND := 0.36           ## so far from the middle they stand if the model has no places for them
const FAR := 48.0             ## from here on they look about only now and then
const SIZE := [1.35, 1.25, 1.12, 1.0]          ## one alone has the whole floor for himself: the fewer, the larger, so one sees them from where the game is played
const LEANS := deg_to_rad(45)          ## a bow held upright is a mere line for an eye above it: he leans it to that side on which it shows
class Man:
	var node: Node3D; var ap: AnimationPlayer; var tip: Node3D; var grip: Node3D
	var side := 1.0           ## his bow leans to his right (1) or left (-1)
	var step := 0             ## which step has brought him: 0 = the first, he was always there
	var out := 0.0            ## which way he looks when nobody comes
	var begins := -1.0        ## so long until he draws
	var busy := 0.0           ## so long he is still at it
	var still := 0.0          ## so long he goes on looking where his arrow went
	var owed := 0.0           ## time his idle motion has not been played for yet
var t: Tower
var men: Array[Man] = []
var clock := 0.0
var beat := 0                 ## not all towers move their idle ones in the same frame
var near := true
var seen := true
var eye := Vector3(0, 30, 20) ## where the camera was a moment ago
static func here(model: Node3D) -> bool: return model.find_child("Stand", true, false) != null and Models.scene("towers", "archer_man") != null
static func put(on: Tower) -> Archers:
	var o := Archers.new(); o.t = on; o.name = "Archers"; o.rotation.y = on.model.rotation.y; o.beat = absi(on.cell.x * 7 + on.cell.y * 3) % 12; o.clock = o.beat * 1.7; on.add_child(o); return o
## For the hand: a tower that is not built yet, with its one archer.
static func pose(all: Node3D) -> void:
	var m := all.get_child(0) as Node3D; if not here(m): return
	var man := Models.make("towers", "archer_man"); dress(man, 0, false); m.add_child(man); man.scale = Vector3.ONE * SIZE[0]; man.position = Tower.rest_of(m.find_child("Stand", true, false), m).origin
static func dress(n: Node3D, bow: int, royal: bool) -> void:
	for i in BOWS.size(): show_part(n, BOWS[i], i == bow)
	for part: String in ["Cloak", "Hood"]: var gold := n.find_child(part + "Royal", true, false) != null; show_part(n, part + "Royal", royal); show_part(n, part, not (royal and gold))
	if not n.find_child(BOWS[bow], true, false): show_part(n, "Bow", true)          # no such bow made yet
static func show_part(n: Node3D, part: String, on: bool) -> void: var q := n.find_child(part, true, false) as Node3D; if q: q.visible = on
## As many and with such bows as the picks say. Asked again whenever they may have changed.
func fit() -> void:
	var steps := [0]; var bow := 0
	for i in t.picks.size():
		if Ups.row(t.id, i, t.picks[i]).get("does", {}).get("many", 0) > 0: steps.append(i + 1)
		elif t.picks[i] == "b": bow = i + 1
	while men.size() > steps.size(): var gone: Man = men.pop_back(); gone.node.free()
	while men.size() < steps.size():
		var m := Man.new(); m.node = Models.make("towers", "archer_man"); add_child(m.node); m.ap = Models.anim(m.node); m.tip = m.node.find_child("Muzzle", true, false); m.grip = m.node.find_child("Grip", true, false); men.append(m)
		if m.ap: m.ap.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL; m.ap.play("idle"); m.ap.seek(fmod(men.size() * 0.83, m.ap.current_animation_length), true)
	var free := places(men.size()); var lamp: Variant = lantern()
	for i in men.size(): men[i].step = steps[i]; men[i].node.scale = Vector3.ONE * SIZE[mini(men.size(), 4) - 1]; dress(men[i].node, bow, steps[i] == 3)
	var order := men.duplicate(); if lamp != null: order.sort_custom(func(a, b): return int(a.step == 2) > int(b.step == 2) or (a.step == 2) == (b.step == 2) and a.step < b.step)          # the lookout first: he stands by the lantern
	for m: Man in order:
		var k := 0; if m.step == 2 and lamp != null: for i in free.size(): if free[i].distance_to(lamp) < free[k].distance_to(lamp): k = i
		m.node.position = free.pop_at(k); var on := m.node.position - middle(); m.out = Hex.yaw(Vector2(on.x, on.z)) if men.size() > 1 else 0.0; m.node.rotation.y = m.out
func middle() -> Vector3: return Tower.rest_of(t.model.find_child("Stand", true, false), t.model).origin
func places(n: int) -> Array:
	var o := []; if n == 1: return [middle()]
	for i in n: var q := t.model.find_child("Ring%d_%d" % [n, i + 1], true, false) as Node3D; o.append(Tower.rest_of(q, t.model).origin if q else middle() + Vector3(0, 0, -ROUND).rotated(Vector3.UP, i * TAU / n))
	return o
## Where the lantern of the second step hangs, null if there is none.
func lantern() -> Variant:
	for q: Node3D in t.trimmed.get("A2", []):
		var l := q.find_children("*", "MeshInstance3D", true, false); if q is MeshInstance3D: l = [q]
		if l: return Tower.rest_of(l[0], t.model) * (l[0] as MeshInstance3D).get_aabb().get_center()
	return null
func tip(i: int) -> Vector3: return men[i].tip.global_position if men[i].tip else men[i].node.global_position + Vector3(0, 0.6, 0)
func top() -> float: return men[0].node.position.y + men[0].node.scale.y if men else 0.0
## Which way his bow leans, for an eye there. A little slack in between, or it would go to and fro.
func lean(m: Man, k: float) -> void:
	if not m.grip: return
	var v := m.node.global_basis.inverse() * (eye - m.node.global_position); var a := atan2(v.x, v.y); if a > 0.2: m.side = -1.0
	elif a < 0.0: m.side = 1.0
	m.grip.rotation.z = lerpf(m.grip.rotation.z, -m.side * LEANS, k)
## The order to shoot: one after the other.
func draw(gap: float) -> void: for i in men.size(): men[i].begins = i * gap
func _process(dt: float) -> void:
	clock += dt; beat += 1
	if beat % 12 == 0: var cam := get_viewport().get_camera_3d(); if cam: eye = cam.global_position; seen = cam.is_position_in_frustum(global_position + Vector3(0, 1.5, 0)); near = cam.global_position.distance_to(global_position) < FAR
	for i in men.size():
		var m := men[i]; var f: Foe = t.whom(i); var y := m.node.rotation.y
		m.still = 1.0 if f else m.still - dt
		if f: var p := m.node.global_position; m.node.rotation.y = lerp_angle(y, Hex.yaw(Vector2(f.position.x - p.x, f.position.z - p.z)) - rotation.y, clampf(dt * 14.0, 0.0, 1.0))
		elif m.still <= 0.0 and beat % 2 == i % 2 and seen and near: m.node.rotation.y = lerp_angle(y, m.out + sin(clock * 0.45 + i * 2.1) * 0.75, clampf(dt * 5.0, 0.0, 1.0))
		if seen and near: lean(m, clampf(dt * 9.0, 0.0, 1.0))
		if not m.ap: continue
		if m.begins >= 0.0:
			m.begins -= dt
			if m.begins < 0.0: m.ap.stop(); m.ap.play("fire"); m.ap.queue("idle"); m.busy = m.ap.get_animation("fire").length + 0.05 if m.ap.has_animation("fire") else 0.0; m.owed = -m.begins - dt; m.begins = -1.0
		m.owed += dt
		if m.busy > 0.0:
			m.busy -= dt; if seen and (near or beat % 2 == i % 2): m.ap.advance(maxf(m.owed, 0.0)); m.owed = 0.0          # out of the picture nobody moves an arm
		elif seen and (beat + i) % (4 if near else 12) == 0: m.ap.advance(m.owed); m.owed = 0.0
