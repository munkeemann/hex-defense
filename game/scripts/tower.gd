class_name Tower
extends Node3D
var id: String
var d: Dictionary
var cell: Vector2i            ## its name in the books: the first of the hexagons it stands on
var foot: Array[Vector2i]     ## all of them (Hex.SHAPES)
var side := 0                 ## how far it is turned: 0..5 times 60 degrees, clockwise
var heat := 0.0               ## a beam: how long it has been on the same enemy
var held: Foe
var lvl := 1
var cool := 0.0
var murk := 1.0               ## the mist of the Lich King lies on it: so much of its pace is left (Kings)
var wind := -1.0              ## time left until the blow or shot leaves
var target: Foe
var cells := {}
var alone := false            ## it looked and nobody was in its reach. Until somebody enters it (Game.entered) it need not look again
var day := 0                  ## the day it was built (same-day refunds are full)
var spent := {}
var hands := 1                ## workers it has taken on the day it was built: Undo gives them all back
var wet := 0.0               ## and how much of it to those who swam (tools/bot.sh prints it as WET)
var dealt := 0.0
var bitten := 0.0            ## and how much of it as a share of their health (Blows.bite), tonight
var model: Node3D
var head: Node3D
var muzzle: Node3D
var mouths: Array[Node3D] = []          ## all parts named Muzzle, Muzzle2...: a bastion shoots from several
var heads: Array[Node3D] = []           ## and Head, Head2...: each of its crossbows turns to an enemy of its own
var aims := []                          ## whom each of them has before it
var men: Archers                        ## the archers one sees on it (kind "arrow"), null if its model has no place for them
var late := []                          ## arrows of this order that have not left yet: [seconds, which archer, damage]
var aps: Array = []
var turn := 0.0
var tall := 0.0               ## to the top of its model as it was made: flyers rise over it by that,
var top := 0.0                ## and as one sees it (drawn)
var body := 0.5               ## how far from its middle the mouse finds it,
var hollow := false           ## or, if its ground lies round a hexagon that is not its own, on each of its own hexagons: so what stands in there can be picked too
var ready_ := false
## crew (kind "arrow") = what each further archer adds, as a share of the first (many: how many there are).
## The kinds of weapons. wind = seconds from the order to the blow, unless its row in Data.TOWERS says so itself: the animation "fire" is made for it. needs = the numbers such a tower must have in its row beside damage and pause (tools/addtower.py asks for them).
const KINDS := {
	"arrow": {"wind": 0.1, "needs": []},
	"volley": {"wind": 0.12, "needs": ["many"]},
	"ball": {"wind": 0.35, "needs": ["splash"]},
	"pierce": {"wind": 0.1, "needs": []},
	"melee": {"wind": 0.45, "needs": ["sweep"]},
	"bolt": {"wind": 0.08, "needs": ["chain"]},
	"frost": {"wind": 0.12, "needs": ["slow"]},
	"blast": {"wind": 0.08, "needs": []},
	"beam": {"wind": 0.02, "needs": ["hotter"]},
	"quake": {"wind": 0.55, "needs": ["stagger"]},
	"axe": {"wind": 0.25, "needs": []},
	"spit": {"wind": 0.3, "needs": ["burn"]},
	"rocket": {"wind": 0.15, "needs": ["many", "splash"]},
	"vent": {"wind": 0.2, "needs": ["burn"]},
	"lava": {"wind": 0.4, "needs": ["many", "splash"]},
	"flame": {"wind": 0.05, "needs": ["burn"]},
	"pour": {"wind": 0.5, "needs": ["blaze"]},
	"summon": {"wind": 0.6, "needs": ["many", "hp", "again"]},
	"deed": {"wind": 0.4, "needs": []}}          ## no weapon: what it does stands in scripts/deed/<tower>.gd (Deed)
## By what it is found in Game.towers: its first hexagon. A tower with a floor for others ("base" in its row) keeps out of their way, it is found beyond the edge of the world.
const BELOW := Vector2i(0, 10000)
static func key_of(k: String, v: Vector2i) -> Vector2i: return v + BELOW if Data.TOWERS[k].has("base") else v
func key() -> Vector2i: return key_of(id, cell)
var deed: Deed                ## what it does that no other tower does; null for most
var lent := []                ## what the towers round it do for it, as rows like those of a pick (Deed.lend)
var picks := []               ## what was chosen at each step: "a" or "b" (Ups)
var knows := {}               ## the kinds of enemy it has an answer to: "air", "armor", "sight"
## Steps it has climbed without a choice (a run from before there were any): the player still picks, for nothing.
func owes() -> int: return 0 if d.has("seat") else maxi(0, mini(lvl - 1, 3) - picks.size())

func setup(k: String, v: Vector2i, w: World, corner := 0) -> void:
	id = k; d = Data.TOWERS[k]; cell = v; side = corner; foot = Hex.stand(d.shape, v, corner); body = Data.SIZES[foot.size()].body; deed = Deed.of(k, self, get_parent()); aim_cells(w)
	hollow = hollow_of(foot)
	var all := look(k, v, corner); add_child(all); model = all.get_child(0); head = model.find_child("Head", true, false); muzzle = model.find_child("Muzzle", true, false); mouths.assign(parts("Muzzle")); heads.assign(parts("Head"))
	if head: head_rest = rest_of(head, model)
	starts.assign((mouths if mouths else [muzzle] if muzzle else []).map(start_of)); body *= drawn(k).x
	aps = model.find_children("*", "AnimationPlayer", true, false); if d.kind == "arrow" and not Foe.bare and Archers.here(model): men = Archers.put(self)
	for a: AnimationPlayer in aps: a.animation_changed.connect(func(_was, n): if n == "idle": a.speed_scale = 1.0)          # hurried only while it loads
	show_level(); play("idle"); turn = Hex.yaw(front()); swivel(1.0); tall = height(self, model) if not d.has("seat") else Castle.tall(self, model, lvl); if men: tall = maxf(tall, men.top())
	swell(model, k); top = tall * drawn(k).y; if men: men.scale = model.scale          # last of all: what counts was measured before
static func rest_of(n: Node3D, up: Node3D) -> Transform3D:
	var o := n.transform; var q := n.get_parent() as Node3D; while q and q != up: o = q.transform * o; q = q.get_parent() as Node3D
	return o
## A hexagon beside it with four or more of its own round it: the yard of a bastion.
static func hollow_of(on: Array[Vector2i]) -> bool:
	for u in on:
		for i in 6:
			var v := Hex.next(u, i); if not v in on and range(6).filter(func(j): return Hex.next(v, j) in on).size() > 3: return true
	return false
## How much larger than it was made this one is drawn: across, up, across, round the middle of its ground (Foot keeps its size: it paves the hexagons). The one place that says so. Only for the eye: reach, start() and tall go by the size it was made in. What hangs on `model` grows by itself; what stands beside it takes its place times this.
## Every one grows by the same strip at its rim, OVER, however large it is: so the small ones, which nobody saw from where one plays, gain most, and the walls of two neighbours meet where they met. It grows more upwards than across (TALLER).
const OVER := 0.16
const TALLER := 1.09
const AS_MADE := ["stone_terrace", "great_turntable"]          ## others stand on their floors
static var _drawn := {}
static func drawn(k: String) -> Vector3:
	if Data.WORKS.has(k): return Data.WORK_DRAWN
	if k.begins_with("castle_"): return Castle.DRAWN
	if not _drawn.has(k):
		var on := Hex.stand(Data.shape(k), Vector2i.ZERO); var m := Hex.middle(on); var far := 0.0; for v in on: far = maxf(far, Hex.centre(v).distance_to(m))
		var a := minf(1.0 + OVER / (far + Hex.S3 * 0.5), 1.12); _drawn[k] = Vector3.ONE if k in AS_MADE else Vector3(1.0, 1.15, 1.0) if k == "great_portcullis" else Vector3(a, a * TALLER, a)          # the portcullis stands astride the road: it can only grow upwards
	return _drawn[k]
## Draws a model of a tower as large as that.
static func swell(m: Node3D, k: String) -> void:
	var s := drawn(k); m.scale = s; var f := m.find_child("Foot", true, false) as Node3D; if f and f.get_parent() == m: f.transform = Transform3D(Basis.from_scale(Vector3.ONE / s)) * f.transform
## How high a model rises above its foot.
static func height(n: Node3D, of: Node3D = n) -> float:
	var me := n.global_transform.affine_inverse(); var out := 0.0; var all := of.find_children("*", "MeshInstance3D", true, false); var dress := of.find_child("Rank", true, false)
	var flags := all.filter(func(m): return House.flag(m.name) and not House.flag(m.get_parent().name)); var big := flags.map(func(m): return m.scale); for m: Node3D in flags: m.scale = Vector3.ONE          # birds fly over it by this number: what is only for looks, larger flags and the lamp, does not count
	for m: MeshInstance3D in all: if not dress or not dress.is_ancestor_of(m): out = maxf(out, (me * m.global_transform * m.get_aabb()).end.y)
	for i in flags.size(): flags[i].scale = big[i]
	return out
## What stands there. Child 0 is the model: made for its shape at turn 0, looking north (-Z), its middle (Hex.middle of the hexagons) at the origin, with a part "Foot" that paves all its ground (art/HUMANS.md). A model that has no such part yet gets plain plates.
static func look(k: String, _v := Vector2i.ZERO, turn_ := 0) -> Node3D:
	var all := Node3D.new(); var m := Alliance.model(k) if Alliance.is_seat(k) else Models.make("towers", k); all.add_child(m); var shape: String = Data.shape(k); m.rotation.y = -turn_ * PI / 3.0
	if Data.size(k) > 1 and not m.find_child("Foot", true, false):
		var on := Hex.stand(shape, Vector2i.ZERO); var c := Hex.middle(on); var b := Node3D.new(); b.name = "Foot"; m.add_child(b)
		for u in on: var p := MeshInstance3D.new(); p.mesh = plate(); var q := Hex.centre(u) - c; p.position = Vector3(q.x, 0.06, q.y); b.add_child(p)
	return all
static var _plate: Mesh
static func plate() -> Mesh:
	if not _plate: var y := CylinderMesh.new(); y.top_radius = 0.90; y.bottom_radius = 0.94; y.height = 0.12; y.radial_segments = 6; y.rings = 1; var s := StandardMaterial3D.new(); s.albedo_color = Color("d9d2c4"); y.material = s; _plate = y
	return _plate
## The way it looks, as a direction (x, z).
func front() -> Vector2: return Hex.front(d.shape, side)
func big() -> bool: return foot.size() > 1
## How much larger its rings, dust and flashes are than those of a small one.
func wide() -> float: return Data.SIZES[foot.size()].ring
func show_level() -> void:
	if d.has("seat"): Castle.dress(model, lvl); var s := model.scale; model.scale = Vector3.ONE; tall = Castle.tall(self, model, lvl); model.scale = s; top = tall * drawn(id).y; return
	var l := model.find_child("Lv2", true, false)
	if l: l.visible = lvl > 2
	var l3 := model.find_child("Lv3", true, false)
	if l3: l3.visible = lvl > 3
	elif lvl > 3 and head: head.scale = Vector3.ONE * 1.12          # no part of its own for level 3 yet: it stands a little taller
	var lee := model.find_child("Lee", true, false) as Node3D          # a roof over half the deck: it stands behind the men, wherever they look, or it would hide them from the player
	if lee: lee.rotation.y = PI if side in [2, 3, 4] else 0.0
	if d.get("shell", "") == "animal": for k: String in BEASTS: var q := model.find_child("Shot" + k.capitalize(), true, false) as Node3D; if q: q.visible = k == beast()
	trim(); Rank.dress(self); if men: men.fit()
## What a thrower of animals has in its sling: the parts ShotPig, ShotCow, ShotGoat of its model, and proj_pig and so on in the air.
const BEASTS := ["pig", "cow", "goat"]
func beast() -> String: return Ups.learnt(id, picks).reduce(func(a, r): return r.get("beast", a), "pig")
## The small thing each choice adds to it (assets/upgrades/<tower>.glb, parts A1 B1 A2 B2 A3 B3; HA1 and so on turn with the Head). Made in the place of the tower's own model, so it needs no moving.
var trimmed := {}             ## "A1" -> its nodes
func trim() -> void:
	if Foe.bare: return
	for i in picks.size():
		var k: String = picks[i].to_upper() + str(i + 1); if picks[i] == "" or trimmed.has(k): continue
		trimmed[k] = []; if not ResourceLoader.exists("res://assets/upgrades/%s.glb" % id): continue
		var old := model.find_child("Not" + k, true, false) as Node3D; if old: old.visible = false          # what this choice takes the place of: folded wings where wings are spread
		var all := Models.make("upgrades", id)
		for n: String in [k, "H" + k]:
			var q := all.find_child(n, true, false) as Node3D; if not q: continue
			q.get_parent().remove_child(q); q.owner = null; model.add_child(q); if n[0] == "H" and head: q.reparent(head, false); q.transform = head_rest.affine_inverse() * q.transform
			trimmed[k].append(q)
		trimmed[k].append_array(ride(all, k))
		all.free()
## "A1_Bolt" rides on the tower's own part "Bolt" in all its movements: the golden bolt flies when the bolt flies. Where that part rests is read from a tower nobody has touched, for this one may be in the middle of a blow.
func ride(all: Node3D, k: String) -> Array:
	var out := []; var still: Node3D
	for q: Node3D in all.find_children(k + "_*", "Node3D", true, false):
		var on := String(q.name).get_slice("_", 1); var host := model.find_child(on, true, false) as Node3D; if not host: continue
		if not still: still = Models.make("towers", id)
		q.get_parent().remove_child(q); q.owner = null; host.add_child(q); q.transform = rest_of(still.find_child(on, true, false), still).affine_inverse() * q.transform; out.append(q)
	if still: still.free()
	return out
var head_rest := Transform3D.IDENTITY          ## where the Head stands in the model before it has turned
func play(n: String) -> void:
	for a: AnimationPlayer in aps:
		if not a.has_animation(n): continue
		a.stop(); a.speed_scale = 1.0; a.play(n)
		if n != "idle" and a.has_animation("idle"): a.queue("idle")          # lanterns, flags and flames go on moving after a blow
## What it would be worth at another level too: l = 0 means as it is.
## What a level makes of its damage. The sets of the long run have steps of their own for the highest ones (Long.SETS).
static func force(l: int) -> float: return steps.get(l, Data.LEVELS[l].dmg)
static var steps := {}
static var sums := false      ## bonuses of the same sort add up (Long.SETS): then law keeps them apart, "up" = all that makes it stronger or quicker together, "less" = what makes it weaker, and what stands beside it is added here
static var swing := 0.0       ## seconds until a beam has turned to its next enemy (Game.tower_fires)
var swung := 0.0              ## tonight it is there at this second
var beat := 1.0               ## a blow of the drum's: so many times as strong
func dmg(l := 0) -> float:
	if sums: return d.dmg * force(l if l else lvl) * (law.get("up", {}).get("dmg", 0.0) + aid + (Data.GIFTS.frost.dmg - 1.0 if gifts.has("frost") else 0.0)) * law.get("less", {}).get("dmg", 1.0) * beat * share_of()
	return d.dmg * force(l if l else lvl) * (Data.GIFTS.frost.dmg if gifts.has("frost") else 1.0) * law.get("dmg", 1.0) * aid * share_of()
## Several archers on one tower: each one more adds so much of what the first did (crew), so every arrow is a little weaker. 1 for all other towers.
func share_of() -> float: return (1.0 + (many() - 1) * d.crew) / many() if d.has("crew") else 1.0
## Roughly what it does to one enemy who stands in its reach, a second: for those who look at the towers before they choose a road (Run.danger). A deed says what it is worth against a crowd, a third of that meets one.
func dps() -> float: return d.get("worth", 0.0) / 3.0 * force(lvl) * aid if d.kind == "deed" else dmg() / maxf(wait(), 0.05) * (many() if d.has("crew") or d.kind == "summon" else 1)
var aid := 1.0                ## what its neighbours and the banner add (Deeds.stand)
func base_range(l := 0) -> int: return 0 if d.range == 0 else d.range + law.get("reach", 0) if d.kind in CLOSE else maxi(1, d.range + Data.LEVELS[l if l else lvl].range + (Data.GIFTS.frost.range if gifts.has("frost") else 0) + law.get("range", 0) - dimmed(d))
static var fog := 0          ## a run: in thick fog all but the knight reach so much less (Run.weather)
static func dimmed(t: Dictionary) -> int: return 0 if t.has("sees") else fog          ## a painted range stays as it was painted
## How far a new one reaches tonight.
const CLOSE := ["melee", "quake", "pour", "summon"]          ## they strike only what is right before them: no fog, no better range
static func reach_of(k: String) -> int: return 0 if Data.TOWERS[k].range == 0 else Data.TOWERS[k].range + law_of(k).get("reach", 0) if Data.TOWERS[k].kind in CLOSE else maxi(1, Data.TOWERS[k].range + law_of(k).get("range", 0) - dimmed(Data.TOWERS[k]))
func wait(l := 0) -> float:
	if sums: return d.cd * Data.LEVELS[l if l else lvl].cd / (law.get("up", {}).get("wait", 0.0) + 1.0 / blessed + (1.0 / Data.GIFTS.oak.cd - 1.0 if gifts.has("oak") else 0.0)) / law.get("less", {}).get("wait", 1.0)
	return d.cd * Data.LEVELS[l if l else lvl].cd * (Data.GIFTS.oak.cd if gifts.has("oak") else 1.0) * law.get("wait", 1.0) * blessed
var blessed := 1.0            ## a tower beside it makes it quicker (bless, Blows.blessings)
var blows := 0                ## tonight,
var felled := 0               ## and whom it has slain, for those who count them (twin, freeze, mend)
var busy := false             ## its blows do more than wound (Blows.after)
## Fire: [share of the blow each second, seconds], its own and that of its picks together.
func burn() -> Array: var a: Array = d.get("burn", [0.0, 0.0]); var b: Array = law.get("burn", [0.0, 0.0]); return [a[0] + b[0], a[1] + b[1]]
## Burning ground: the same, its own and that of its picks together.
func blaze() -> Array: var a: Array = d.get("blaze", [0.0, 0.0]); var b: Array = law.get("blaze", [0.0, 0.0]); return [a[0] + b[0], a[1] + b[1]]
## What its numbers would be at another level and with other picks.
func as_if(w: World, l: int, p: Array) -> Dictionary:
	var was := [law, lvl]; law = law_of(id, w.h.get(cell, 0), p); for r: Dictionary in lent: add(law, r)
	roots()
	lvl = l; var o := {"dmg": dmg(), "wait": wait(), "range": base_range(), "many": many(), "hp": health(), "again": again(), "law": law, "cells": cells_for(w, id, foot, side, base_range(), law)}; law = was[0]; lvl = was[1]; return o
## How far round it a stone strikes, and the pace the frost leaves them.
func splash() -> float: return d.splash + law.get("splash", 0.0)
func slow(l := law) -> float: var s: float = l.get("slow", d.get("slow", 1.0)); return maxf(s - l.colder, COLDEST) if l.has("colder") else s
const COLDEST := 0.4          ## however many make the frost colder, so much of their pace it leaves them
## A share of the enemy's full health on top of every blow (Blows.bite): 0.03 = 3 of 100. gnaw = the same as a sickness or a debt: [share each second, seconds], its own and that of its picks together.
func bite(l := law) -> float: return bite_of(d, l)
static func bite_of(row: Dictionary, l := {}) -> float: return row.get("bite", 0.0) + l.get("bite", 0.0)
func gnaw(l := law) -> Array: return gnaw_of(d, l)
static func gnaw_of(row: Dictionary, l := {}) -> Array: var a: Array = row.get("gnaw", [0.0, 0.0]); var b: Array = l.get("gnaw", [0.0, 0.0]); return [a[0] + b[0], a[1] + b[1]]
func arc() -> int: return fan_of(d, law)
## How wide it sees, for whoever draws it. A painted range is no fan: it always has a front (359: an arrow), and never is one straight row.
static func fan_of(t: Dictionary, more := {}) -> int: return 359 if t.has("sees") else mini(360, t.arc + more.get("arc", 0))
func near() -> int: return maxi(0, d.get("near", 0) + law.get("near", 0))
func many() -> int: return d.get("many", 1) + law.get("many", 0)
func chain() -> int: return d.get("chain", 1) + law.get("chain", 0)
## Of soldiers (Drill): each one's health, and the seconds until the fallen are replaced. A better tower has stouter men and a quicker drum.
func health() -> float: return d.get("hp", 0.0) * force(lvl) * law.get("hp", 1.0)
func again() -> float: return d.get("again", 0.0) * law.get("again", 1.0) * wait() / maxf(d.cd, 0.01)
func hotter() -> float: return d.get("hotter", 1.0) + law.get("hotter", 0.0)
func sweep() -> float: return minf(1.0, d.get("sweep", 1.0) + law.get("sweep", 0.0))
func stagger() -> float: return d.get("stagger", 0.0) + law.get("stagger", 0.0)
func slow_for() -> float: return d.get("slow_for", 0.0 if d.kind != "frost" else 1.6) + law.get("slow_for", 0.0)
## The decrees that hold in this run, as rows of Data.DECREES (Run.uphold). Like the fog they are asked by every tower, and by the one that is still in the hand.
static var laws: Array = []
static var today := 0          ## and what they grow to: the day it is, and how many dawns make a tower old (Long Roots; 0 = nobody has learnt it). An old one reaches one farther (Grove.reckon)
static var old := 0
func roots() -> void: if old > 0 and today - day >= old and not d.has("seat"): add(law, {"range": 1, "reach": 1})
var law := {}                 ## what they do for this one: dmg, wait, range, splash, slow
static func touches(row: Dictionary, k: String, height := 0) -> bool: return k in row.get("who", []) or (Data.TOWERS.has(k) and not Data.TOWERS[k].has("seat") and (height >= row.get("high", 99) or row.has("all") or row.has("tier") and Data.tier(k) <= row.tier))
static func law_of(k: String, height := 0, chosen := []) -> Dictionary:
	var o := {}
	for row: Dictionary in laws: if touches(row, k, height): add(o, row)
	for row: Dictionary in Ups.learnt(k, chosen): add(o, row)
	return o
const TIMES := ["dmg", "wait", "hp", "again"]
const PLUS := ["bite", "range", "splash", "many", "chain", "hotter", "stagger", "arc", "near", "sweep", "slow_for", "colder", "reach", "gold"]
const ELSE := ["name", "text", "icon", "who", "tier", "high", "all", "skill", "from", "until", "gains", "up_stone", "whose", "how", "lend_text", "up", "less"]
static func add(o: Dictionary, row: Dictionary) -> void:
	for x: String in row:
		if x in ELSE: continue
		if sums and x in ["dmg", "wait"]:          # "wait" is a pause: what makes it shorter counts as so much more pace
			var k: float = row[x] if x == "dmg" else 1.0 / row[x]; var up: Dictionary = o.get_or_add("up", {}); var less: Dictionary = o.get_or_add("less", {})
			if k > 1.0: up[x] = up.get(x, 0.0) + k - 1.0
			else: less[x] = less.get(x, 1.0) * k
			k = (1.0 + up.get(x, 0.0)) * less.get(x, 1.0); o[x] = k if x == "dmg" else 1.0 / k
		elif x in TIMES: o[x] = o.get(x, 1.0) * row[x]
		elif x in PLUS: o[x] = o.get(x, 0) + row[x]
		elif x in ["own", "times"]:          # the numbers of a deed (Deed.num)
			var m: Dictionary = o.get(x, {}).duplicate(); for q: String in row[x]: m[q] = m.get(q, 0.0) + row[x][q] if x == "own" else m.get(q, 1.0) * row[x][q]
			o[x] = m
		elif x == "lend":
			var m: Dictionary = o.get("lend", {}).duplicate(true); for q: String in row.lend: m[q] = m.get(q, {}); add(m[q], row.lend[q])          # what it lends the towers beside it or in reach grows (Deed.lends)
			o.lend = m
		elif x == "slow": o.slow = minf(o.get("slow", 1.0), row.slow)
		elif x == "can": o.can = o.get("can", []) + row.can
		elif x == "vs":
			var m: Dictionary = o.get("vs", {}).duplicate(); for q: String in row.vs: m[q] = m.get(q, 1.0) * row.vs[q]
			o.vs = m
		elif x in ["burn", "gnaw"] and o.has(x): o[x] = [o[x][0] + row[x][0], o[x][1] + row[x][1]]
		else: o[x] = row[x]          # burn, sunder, mark, knock, twin, finish, bless, first, blaze, mend, freeze
var gifts := {}               ## what the land around does for it in a run: "oak", "frost" (run.gd)
func aim_cells(w: World) -> void:
	law = law_of(id, w.h.get(cell, 0), picks); for r: Dictionary in lent: add(law, r)
	roots()
	knows = {}; for k: String in d.get("can", []) + law.get("can", []): knows[k] = true
	busy = d.has("burn") or bite() > 0.0 or gnaw()[0] > 0.0 or d.has("blaze") or d.kind in ["frost", "quake"] or Blows.PICKED.any(func(k): return law.has(k))
	alone = false; cells = cells_for(w, id, foot, side, base_range(), law)
## Why it stands there for nothing, "" if it does not: the land or their road has changed since it was built, and it cannot turn.
func idle_says(g: Node3D) -> String:
	if d.kind == "summon" and not Drill.fits(g, id, foot, side): return "No road at its front"
	return "Nothing below it" if d.kind == "pour" and cells.is_empty() else ""
## What it can hit from this ground, turned like this: hexagon -> how many hexagons of that it owes to its height (World.reach).
static func cells_for(w: World, k: String, on: Array[Vector2i], turn_: int, r: int, more := {}) -> Dictionary:
	var t: Dictionary = Data.TOWERS[k]; if t.has("sees"): return painted(w, k, on, turn_, r - int(t.range))
	if t.range == 0: return {}          # it reaches nobody: a store, a wall
	var look_: Vector2 = Hex.front(t.shape, turn_)
	if t.kind == "pour": return w.below(on, r, look_, mini(360, t.arc + more.get("arc", 0)), 0 if w.plain else DROP)
	return w.beside(on, r, look_, mini(360, t.arc + more.get("arc", 0))) if t.kind in CLOSE else w.reach(on, r, t.kind in LOBS or t.has("over") or more.has("over"), Hex.guns(t.shape, on), look_, mini(360, t.arc + more.get("arc", 0)), maxi(0, t.get("near", 0) + more.get("near", 0)))
## A range painted by hand (sees in its row: steps from its first hexagon at turn 0): exactly these hexagons, turned with it. Its weapon still wants to see them (reach), unless it lobs or strikes by hand; oil still only runs down.
## more: hexagons of range that a level, a pick or a decree adds: each widens it by the ring of its neighbours. Less range (fog) and picks for the fan or the blind spot change nothing: there is neither.
static func painted(w: World, k: String, on: Array[Vector2i], turn_: int, more := 0, only := {}) -> Dictionary:
	var t: Dictionary = Data.TOWERS[k]; var cells := Hex.at_steps(t.sees, on[0], turn_)
	for i in more:
		var ring := {}; for v in cells: ring[v] = true
		for v in cells: for d_ in 6: ring[Hex.next(v, d_)] = true
		cells.assign(ring.keys())
	var out := {}
	if w.plain: for v in cells: if not v in on: out[v] = 0
	if w.plain: return out          # the little pictures show all of it
	out = w.painted(on, cells, t.kind in LOBS or t.kind in CLOSE, Hex.guns(t.shape, on), only)
	if t.kind == "pour": for v: Vector2i in out.keys(): if w.wades(v) or w.h[on[0]] - w.h[v] < DROP: out.erase(v)          # never into water
	return out
const DROP := 2          ## levels: whoever pours oil stands at least so much higher than those he pours it on
const LOBS := ["ball", "lava"]          ## over hills
func eye() -> Vector3:
	if muzzle: return muzzle.global_position
	return position + Vector3(0, 1.5, 0)
## The same for the rules: where its shots leave as the model stands at rest, its head turned to where it aims. The pose of its clip goes on with the frames and not with the steps of the game, so nothing that counts may ask eye() or mouth(): a night must deal the same whether anybody looks or not.
var starts := []
func start_of(m: Node3D) -> Array:
	var h: Node3D = null; for q in heads: if q.is_ancestor_of(m): h = q
	return [pose_in(h if h else m, self), pose_in(m, h) if h else Transform3D(), h != null and heads.size() == 1]
static func pose_in(n: Node3D, top: Node3D) -> Transform3D:
	var o := Transform3D(); while n != top: o = n.transform * o; n = n.get_parent() as Node3D
	return o
func start(i := 0) -> Vector3:
	if starts.is_empty(): return position + Vector3(0, 1.5, 0)
	var s: Array = starts[i % starts.size()]; var a: Transform3D = s[0]; if s[2]: a.basis = Basis(Vector3.UP, turn).scaled(a.basis.get_scale())
	return position + (a * s[1]).origin
## Where the shot number i leaves when several go at once. Without parts for it: from the hexagons beside the first one.
func mouth(i: int) -> Vector3:
	if men and i < men.men.size(): return men.tip(i)
	if mouths.size() > 1: return mouths[i % mouths.size()].global_position
	if not big(): return eye()
	var c := Hex.centre(foot[1 + i % (foot.size() - 1)]) + front() * 0.45; return Vector3(c.x, position.y + 1.4, c.y)
## The parts Name, Name2, Name3... of the model.
func parts(n: String) -> Array: return range(8).map(func(i): return model.find_child(n + ("" if i == 0 else str(i + 1)), true, false)).filter(func(p): return p != null)
## Several at once: every crossbow keeps the enemy it has; a free one takes whom the others have left, the one nearest to it.
func share(g: Node) -> void:
	var l: Array = g.near(cells).filter(func(q): return not q.dead and Traits.may(self, q)); l.sort_custom(func(a, b): return a.progress() < b.progress()); l = l.slice(0, many())
	var next := []; next.resize(many()); var free := []
	for i in many():
		if i < aims.size() and is_instance_valid(aims[i]) and aims[i] in l: next[i] = aims[i]; l.erase(aims[i])
		else: free.append(i)
	for q: Foe in l: var i: int = free.reduce(func(a, b): return a if start(a).distance_squared_to(q.position) <= start(b).distance_squared_to(q.position) else b); free.erase(i); next[i] = q
	aims = next
## Archers: each takes one of his own; those left over help with these, the one closest to the castle first.
func pair(g: Node) -> void:
	if many() == 1: aims = [target if target else choose(g)]; return
	share(g); var on := aims.filter(func(q): return q != null); on.sort_custom(func(a, b): return a.progress() < b.progress()); var k := 0
	for i in aims.size(): if aims[i] == null and on: aims[i] = on[k % on.size()]; k += 1
## Whom archer i has before him just now.
func whom(i: int) -> Foe:
	var f: Variant = aims[i] if i < aims.size() else null
	return f if is_instance_valid(f) and not f.dead and cells.has(f.cell) else null
const GAP := 0.09             ## one arrow leaves so long after the other: one sees them all
func gap() -> float: return minf(GAP, wait() * 0.2)
## All of them shoot, one after the other.
func shoot(g: Node, n: float) -> void:
	pair(g); loose(g, 0, n); for i in range(1, many()): late.append([i * gap(), i, n])
## The arrow of archer i leaves. If his enemy has fallen meanwhile he takes the next one; it flies after whoever has just stepped out of reach.
func loose(g: Node, i: int, n: float) -> void:
	var f: Foe = whom(i); if not f: f = choose(g)
	if not f and i < aims.size() and is_instance_valid(aims[i]) and not aims[i].dead: f = aims[i]
	if not f: return
	if i < aims.size(): aims[i] = f
	g.loose("arrow", mouth(i), f, n, self); g.shots[-1].dur = g.FLIGHT.arrow[1] * (position + Vector3(0, 1.8, 0)).distance_to(f.chest()); if not g.quiet: g.sfx.play("arrow", -14 - 2 * mini(i, 2))          # as long on its way wherever the hand is that lets it go: a match must not hang on what one sees
## Whoever in its reach is closest to the castle. Two look further: a stone goes where they stand thickest, as long as nobody in reach is at the doorstep, and a ray takes the one with the most health left and stays on him: that is what makes it hot.
func choose(g: Node) -> Foe: return deed.aims() if deed else nearest(g)
func nearest(g: Node) -> Foe:
	if d.kind in ["beam", "flame"] and is_instance_valid(held) and not held.dead and cells.has(held.cell) and Traits.may(self, held): return held
	var best: Foe = null; var least := INF
	var here: Array = g.near(cells)
	for f: Foe in here:
		var left := f.path.size() - f.i - f.s; if left < least and not f.dead and (f.plain or Traits.may(self, f)): least = left; best = f          # (whoever is behind the first is asked nothing more)
	if best and d.kind == "ball" and least > DOORSTEP: return thickest(g, splash())
	if best and d.kind == "beam": for f: Foe in here: if f.hp > best.hp and not f.dead and Traits.may(self, f): best = f
	return best
const DOORSTEP := 4.5         ## four steps of road before the gate: from there on a stone is for whoever is first
## The enemy in reach with the most others round him: on his hexagon and on those whose middle lies within the splash. Among equals the one closest to the castle.
func thickest(g: Node, splash: float) -> Foe:
	var on := {}; var first := {}          # hexagon -> how many stand there, and the one of them who is closest to the castle
	var here: Array = g.near(cells); if here.is_empty(): return null
	var wide := {}; for f: Foe in here: if not wide.has(f.cell): for s: Vector2i in within(f.cell.x & 1, splash): wide[f.cell + s] = true
	for f: Foe in g.near(wide):
		if f.dead or not Traits.may(self, f): continue
		var v := f.cell; on[v] = on.get(v, 0) + 1
		if cells.has(v) and (not first.has(v) or f.progress() < first[v].progress()): first[v] = f
	var best: Foe = null; var most := 0
	for v: Vector2i in first:
		var n := 0; for s: Vector2i in within(v.x & 1, splash): n += on.get(v + s, 0)
		var f: Foe = first[v]; if n > most or n == most and f.progress() < best.progress(): most = n; best = f
	return best
static var _within := {}
## The steps from a hexagon in an even or odd column to all whose middle is no further away than r.
static func within(odd: int, r: float) -> Array:
	var k := [odd, r]
	if not _within.has(k): var o := Vector2i(odd, 0); _within[k] = Hex.near(odd, ceili(r / 1.5)).map(func(q): return q[1]).filter(func(s): return Hex.centre(o + s).distance_to(Hex.centre(o)) <= r)
	return _within[k]
## The next blow is a double one, and the model has a movement for two (the second squire throws as well).
func both() -> bool: return law.has("twin") and (blows + 1) % int(law.twin) == 0 and aps.any(func(a): return a.has_animation("fire2"))
var rest := INF               ## its head looks there already
func swivel(k: float) -> void:
	if heads.size() > 1:
		for i in heads.size():
			var y := Hex.yaw(front()); if i < aims.size() and is_instance_valid(aims[i]) and not aims[i].dead: var p := heads[i].global_position; y = Hex.yaw(Vector2(aims[i].position.x - p.x, aims[i].position.z - p.z))
			heads[i].rotation.y = lerp_angle(heads[i].rotation.y, y - model.rotation.y, k)
	elif head and turn != rest and not d.kind in ["bolt", "frost"]:
		var was := head.rotation.y; head.rotation.y = lerp_angle(was, turn - model.rotation.y, k); if head.rotation.y == was: rest = turn

## A tower without a weapon of its own (kind "deed"): it waits its pause, asks its deed whether there is something to do, draws back and does it.
var ask := 0.0                ## a deed that found nobody looks again only after this: to look round costs more than all else it does, and nobody walks far in that time
func work(dt: float, g: Node) -> void:
	if target and (not is_instance_valid(target) or target.dead): target = null
	if wind >= 0.0: wind -= dt; if wind < 0.0: g.tower_fires(self)
	if d.cd <= 0.0: return
	cool -= dt; ask -= dt; if cool > 0.0 or wind >= 0.0 or ask > 0.0: return
	if not deed.ready(): ask = 0.04; return
	cool = maxf(cool, -dt) + wait(); wind = d.get("wind", KINDS.deed.wind); play("fire2" if both() else "fire")
	if target: var a := target.at - position; turn = Hex.yaw(Vector2(a.x, a.z))
	swivel(1.0)
func step(dt: float, g: Node) -> void:
	if murk < 1.0 and d.kind != "summon": dt *= murk
	if d.kind == "summon": Drill.drum(g, self, dt); return
	if d.kind == "deed": work(dt, g); return
	cool -= dt; if late: for x: Array in late.duplicate(): x[0] -= dt; if x[0] <= 0.0: late.erase(x); loose(g, x[1], x[2])
	if target and (target.dead or not cells.has(target.cell) or not Traits.may(self, target)): target = null if wind < 0 else target
	if wind >= 0:
		wind -= dt
		if wind < 0:
			g.tower_fires(self)
			if d.get("shell", "") == "animal": for a in aps: if a.current_animation == "fire": a.speed_scale = maxf(1.0, (a.current_animation_length - KINDS.ball.wind) / maxf(wait() - KINDS.ball.wind - 0.1, 0.1))          # a quicker one loads quicker, and is ready for its next throw
			for a in aps: if a.has_animation("fire2"): a.speed_scale = maxf(1.0, (a.get_animation("fire2").length - d.wind) / maxf(wait() - d.wind, 0.1))          # with less time between two throws the squires hurry back to the rack
	elif cool <= 0:
		if alone: for v: Vector2i in g.entered: if cells.has(v): alone = false; break
		if not alone: target = choose(g); alone = target == null
		if target: cool = maxf(cool, -dt) + wait(); wind = d.get("wind", KINDS[d.kind].wind); play("fire2" if both() else "fire"); if d.kind == "volley": share(g)
		if target and d.kind == "arrow": pair(g); if men: men.draw(gap())
	if target and is_instance_valid(target):
		var a := target.at - position; turn = Hex.yaw(Vector2(a.x, a.z))
	swivel(clampf(dt * 14.0, 0, 1))
