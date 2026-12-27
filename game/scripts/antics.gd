class_name Antics
extends Node
## What makes the crowd alive: how they answer a blow, how they fall, how they come out of the gate, and the small things they do on the way. Looks only: where somebody is, how fast he goes and what he does to whom, the rules alone know (Foe.step), and nothing here throws their dice.
## Everything is told to his paint once, with the hour it begins, and runs by itself (shaders/foe_pose.gdshaderinc). When it is over he stands exactly where the rules have him, because there every term of it is nought. Whoever is out of the picture is told nothing.
##     --still: nobody does anything of it, to compare.   --only=blows,deaths,own,moods: only these
const MOST := 12              ## so many blows are answered in one frame at most
const BODIES := 24            ## so many of the fallen lie there at most: then the oldest begins to burn away at once
const MOODS_AT_ONCE := 4      ## small moments in the whole picture
## name of a clip: secs = how long, parts = {part: [turned so far from his rest (x: forward and up, y: to his left, z: aside), and shaken by so much, so many times a second]}, hop = [how high, how often a second], spin = turns round himself, now = it begins at once (an entrance), beats = the seconds at which something is to be seen (Antics.beat)
const MOODS := {
	"goblin": {"taunt": {"secs": 1.6, "parts": {"ArmL": [Vector3(2.75, 0.0, 0.35), Vector3(0.60, 0.0, 0.3), 4.0], "ArmR": [Vector3(1.9, 0.0, 0.5), Vector3(0.5, 0.0, 0.0), 4.0], "Head": [Vector3(0.40, 0.0, 0.0), Vector3(0.0, 0.45, 0.0), 2.2], "Body": [Vector3(0.22, 0.0, 0.0), Vector3(0.0, 0.35, 0.0), 1.9]}, "hop": [0.52, 2.5]},
		"dance": {"secs": 0.9, "parts": {"ArmL": [Vector3(0.4, 0.0, -1.3)], "ArmR": [Vector3(0.4, 0.0, 1.3)]}, "hop": [0.42, 2.2], "spin": 2.0}},
	"orc": {"taunt": {"secs": 1.7, "parts": {"ArmL": [Vector3(0.75, -0.6, 0.0)], "ArmR": [Vector3(1.6, 0.35, 0.0), Vector3(1.0, 0.0, 0.0), 2.4], "ForeR": [Vector3(0.7, 0.5, 0.0), Vector3(0.45, 0.0, 0.0), 2.4], "Head": [Vector3(0.38, 0.0, 0.0)], "Body": [Vector3(0.24, 0.0, 0.0), Vector3(0.20, 0.0, 0.0), 2.4]}, "hop": [0.24, 2.4], "beats": [0.32, 0.74, 1.15]}},
	"wolf_rider": {"taunt": {"secs": 1.3, "parts": {"WolfHead": [Vector3(1.05, 0.0, 0.0), Vector3(0.0, 0.12, 0.10), 5.0], "RiderArm": [Vector3(2.4, 0.0, 0.0), Vector3(0.5, 0.0, 0.0), 3.0], "Rider": [Vector3(0.22, 0.0, 0.0)], "Wolf": [Vector3(0.80, 0.0, 0.0)]}, "hop": [0.42, 0.8]}},
	"troll": {"enter": {"now": true, "secs": 1.25, "parts": {"Body": [Vector3(-0.72, 0.0, 0.0)], "Head": [Vector3(0.55, 0.0, 0.0)], "ArmL": [Vector3(0.75, 0.0, 0.0)], "ArmR": [Vector3(0.55, 0.0, 0.0)]}},
		"taunt": {"secs": 2.0, "parts": {"ArmL": [Vector3(1.5, -0.5, -0.5), Vector3(0.45, 0.0, 0.0), 2.4], "ArmR": [Vector3(1.9, 0.0, 0.6)], "Head": [Vector3(0.55, 0.0, 0.0), Vector3(0.0, 0.22, 0.0), 1.6], "Body": [Vector3(0.20, 0.0, 0.0)]}, "beats": [0.5, 0.95]}},
	"sneak": {"taunt": {"secs": 1.3, "parts": {"Head": [Vector3(0.0, 0.0, 0.0), Vector3(0.0, 1.0, 0.0), 0.8], "Body": [Vector3(-0.62, 0.0, 0.0), Vector3(0.0, 0.55, 0.0), 0.8], "ArmL": [Vector3(1.4, 0.0, 0.0)]}}},
	"ironclad": {"taunt": {"secs": 1.6, "parts": {"ArmL": [Vector3(0.55, -0.5, 0.0)], "ArmR": [Vector3(1.7, 0.35, 0.0), Vector3(1.0, 0.0, 0.0), 1.9], "ForeR": [Vector3(0.5, 0.4, 0.0), Vector3(0.35, 0.0, 0.0), 1.9], "Body": [Vector3(0.18, 0.0, 0.0), Vector3(0.18, 0.0, 0.0), 1.9]}, "hop": [0.18, 1.9], "beats": [0.40, 0.93]}},
	"juggernaut": {"enter": {"now": true, "secs": 1.4, "parts": {"Body": [Vector3(-0.45, 0.0, 0.0)], "Head": [Vector3(0.35, 0.0, 0.0)], "ArmL": [Vector3(0.6, 0.0, 0.0)], "ArmR": [Vector3(0.6, 0.0, 0.0)]}},
		"taunt": {"secs": 1.9, "parts": {"ArmL": [Vector3(1.2, 0.0, -0.75), Vector3(0.5, 0.0, 0.0), 1.3], "ArmR": [Vector3(1.2, 0.0, 0.75), Vector3(0.5, 0.0, 0.0), 1.3], "Head": [Vector3(0.35, 0.0, 0.0)]}, "beats": [0.6, 1.35]}},
	"shaman": {"taunt": {"secs": 1.8, "parts": {"ArmR": [Vector3(1.9, 0.0, 0.0), Vector3(0.30, 0.0, 0.30), 2.2], "ArmL": [Vector3(2.2, 0.0, -0.4), Vector3(0.30, 0.0, -0.3), 2.2], "Head": [Vector3(0.40, 0.0, 0.0), Vector3(0.0, 0.0, 0.25), 2.2]}, "hop": [0.22, 2.2], "beats": [0.7]}},
	"necromancer": {"enter": {"now": true, "secs": 1.6, "parts": {"ArmR": [Vector3(1.7, 0.0, 0.2)], "ArmL": [Vector3(0.6, 0.0, -0.9)], "Head": [Vector3(0.30, 0.0, 0.0)]}, "beats": [0.6]},
		"taunt": {"secs": 1.9, "parts": {"ArmR": [Vector3(1.8, 0.0, 0.2), Vector3(0.12, 0.0, 0.12), 1.4], "ArmL": [Vector3(0.7, 0.0, -1.0)], "Head": [Vector3(0.35, 0.0, 0.0)]}, "hop": [0.38, 0.53], "beats": [0.7]}},
	"champion": {"enter": {"now": true, "secs": 1.5, "parts": {"Body": [Vector3(-0.60, 0.0, 0.0)], "Head": [Vector3(0.50, 0.0, 0.0)], "ArmL": [Vector3(0.5, 0.0, 0.0)]}},
		"taunt": {"secs": 2.1, "parts": {"ArmR": [Vector3(2.5, 0.0, 0.3), Vector3(0.18, 0.0, 0.0), 2.0], "ArmL": [Vector3(0.2, 0.0, -0.9)], "Head": [Vector3(0.45, 0.0, 0.0), Vector3(0.0, 0.25, 0.0), 1.2], "Body": [Vector3(0.18, 0.0, 0.0)]}, "beats": [0.6]}},
	"skeleton": {"taunt": {"secs": 1.6, "parts": {"Head": [Vector3(0.25, 0.0, 0.70), Vector3(0.0, 0.0, 0.25), 6.0], "Body": [Vector3(0.20, 0.0, -0.22), Vector3(0.08, 0.0, 0.10), 7.0], "ArmL": [Vector3(1.4, 0.0, -0.8), Vector3(0.0, 0.0, 0.3), 6.0], "ArmR": [Vector3(1.4, 0.0, 0.8), Vector3(0.0, 0.0, 0.3), 6.0]}, "hop": [0.34, 1.9]}},
	"lich": {"taunt": {"secs": 2.2, "parts": {"ArmL": [Vector3(1.1, 0.0, -1.1)], "ArmR": [Vector3(1.1, 0.0, 1.1)], "Head": [Vector3(0.35, 0.0, 0.0)]}, "hop": [0.45, 0.45], "beats": [0.8]}},
	"shade": {"taunt": {"secs": 1.5, "parts": {"ArmL": [Vector3(1.2, 0.0, -1.2), Vector3(0.0, 0.0, 0.2), 3.0], "ArmR": [Vector3(1.2, 0.0, 1.2), Vector3(0.0, 0.0, 0.2), 3.0], "Head": [Vector3(0.30, 0.0, 0.0)]}, "hop": [0.45, 0.66]}},
	"harpy": {"taunt": {"secs": 1.2, "parts": {"Head": [Vector3(0.6, 0.0, 0.0), Vector3(0.0, 0.0, 0.3), 4.0], "LegL": [Vector3(0.9, 0.0, 0.0)], "LegR": [Vector3(0.9, 0.0, 0.0)], "Body": [Vector3(0.70, 0.0, 0.0)]}, "hop": [0.55, 0.84]}},
	"wyvern": {"taunt": {"secs": 1.7, "parts": {"Neck": [Vector3(0.55, 0.0, 0.0), Vector3(0.0, 0.2, 0.0), 1.4], "Head": [Vector3(0.25, 0.0, 0.0)], "Jaw": [Vector3(-0.75, 0.0, 0.0), Vector3(0.1, 0.0, 0.0), 9.0], "Tail": [Vector3(0.0, 0.0, 0.0), Vector3(0.0, 0.5, 0.0), 1.4]}, "beats": [0.5]}},
	"newtling": {"taunt": {"secs": 0.9, "parts": {"ArmL": [Vector3(0.5, 0.0, -1.4)], "ArmR": [Vector3(0.5, 0.0, 1.4)], "Head": [Vector3(0.45, 0.0, 0.0)]}, "hop": [0.42, 1.1], "spin": 1.0}},
	"river_troll": {"taunt": {"secs": 2.0, "parts": {"ArmL": [Vector3(2.3, 0.0, -0.5), Vector3(0.4, 0.0, 0.0), 2.2], "ArmR": [Vector3(1.9, 0.0, 0.5), Vector3(0.4, 0.0, 0.0), 2.2], "Head": [Vector3(0.5, 0.0, 0.0)]}, "beats": [0.7]}},
	"spiderling": {"taunt": {"secs": 0.9, "parts": {"Body": [Vector3(0.55, 0.0, 0.0), Vector3(0.0, 0.25, 0.0), 5.0]}, "hop": [0.34, 1.2]}}}
const TWICE := {"goblin": ["taunt", "taunt", "dance"]}          ## who has more than one
## How each kind comes out of the gate: [from how far aside, above and behind (his own heights), how far he leans, how often he turns over, seconds, which way of moving (foe_pose)]. Who has a clip "enter" ducks under its beam and stamps.
const ENTERS := {
	"goblin": [0.35, 0.75, 1.3, -0.25, -1.0, 0.62, 1], "newtling": [0.0, 0.9, 0.9, -0.35, 0.0, 0.55, 1], "spiderling": [0.6, 0.9, 0.6, 0.0, 0.0, 0.42, 1], "orc": [0.1, 0.16, 0.75, -0.42, 0.0, 0.46, 1], "ironclad": [0.0, 0.10, 0.55, -0.30, 0.0, 0.50, 1],
	"sneak": [0.7, 0.10, 0.8, -0.55, 0.0, 0.50, 1], "wolf_rider": [0.0, 0.95, 1.25, 0.34, 0.0, 0.62, 1], "skeleton": [0.0, 0.0, 0.0, 0.40, 0.0, 0.70, 1], "shaman": [0.0, 0.0, 0.7, -0.15, 0.0, 0.6, 1],
	"harpy": [0.9, 1.2, 1.5, 0.0, 0.0, 0.85, 3], "wyvern": [0.5, 0.9, 1.3, 0.0, 0.0, 1.1, 3], "shade": [0.0, 0.5, 1.2, 0.0, 0.0, 0.6, 3], "lich": [0.0, -0.55, 0.5, 0.0, 0.0, 1.0, 3]}
static var hits := []          ## who has lost health since feel() looked last
static var only := PackedStringArray()    ## --only=
static var dumb := false                  ## --still
var g: Node3D
var dice := RandomNumberGenerator.new()          ## never those of the match
var bodies := []             ## the fallen: [who, since when, after how long he burns, after how long he strikes the ground (below nought: he has), his shadow is gone]
var moods := []              ## who has a small moment just now: [who, its clip, when each of its beats comes]
var lands := []              ## who comes down again when: [hour, who]
var next_mood := 1.0
var next_look := 0.0
var saw := []                ## what there was to look at in this frame: [where, how near one must be]
static func of(game: Node3D) -> Antics:
	if game.has_meta("antics"): return game.get_meta("antics")
	var n := Antics.new(); n.g = game; n.name = "Antics"; game.set_meta("antics", n); hits.clear(); game.add_child(n); return n
func _ready() -> void:
	dumb = "--still" in OS.get_cmdline_user_args(); for a in OS.get_cmdline_user_args(): if a.begins_with("--only="): only = a.substr(7).split(",")
static func on(what: String) -> bool: return not dumb and (only.is_empty() or what in only)
func _process(dt: float) -> void: tick(dt)
func tick(dt: float) -> void:
	Horde.clock += dt; if Horde.clock > 90.0 and g.foes.is_empty() and bodies.is_empty() and moods.is_empty() and g.state == g.BUILD: Horde.clock = 10.0          # small numbers stay exact
	Horde.tell(); quake = maxf(quake - dt * 0.35, 0.0); if bodies: burn_out()
	if lands: for x: Array in lands.duplicate(): if Horde.clock >= x[0]: lands.erase(x); if is_instance_valid(x[1]) and not x[1].dead and x[1].seen: puff(x[1].at, 3, x[1].size * x[1].drawn)
	if moods: mind()
	if Horde.chiefs: treads()
	if g.foes.is_empty(): saw.clear(); return
	next_look -= dt; if saw: glance()
	next_mood -= dt; if next_mood <= 0.0: next_mood = dice.randf_range(0.25, 0.8); fancy()

## The captain and the bosses tread heavily: dust springs up under each foot as it comes down.
var trod := {}
func treads() -> void:
	for x: Variant in Horde.chiefs.duplicate():
		if not is_instance_valid(x) or x.dead: Horde.chiefs.erase(x); trod.clear(); continue
		var f: Foe = x; if f.whole == null or not f.seen or f.air or f.wet or f.hidden or f.now != "walk" or f.shown != "walk" or f.frozen > 0.0: continue
		var k := int(f.frame() * 2.0 / f.clip[3]); if trod.get(f, k) == k: trod[f] = k; continue
		trod[f] = k; var h := f.size * f.drawn; var fwd := Vector3(-sin(f.face), 0.0, -cos(f.face)); var foot := f.at + f.aside + fwd * 0.16 * h + Vector3(-fwd.z, 0.0, fwd.x) * (0.13 * h if k % 2 else -0.13 * h) + Vector3(0, 0.08, 0)
		g.fx.blaze.fling(Blaze.PUFF, foot, 4, 0.55 * h, 0.35, 0.75, 0.16 * h, Color("cfc0a2", 0.62), -0.15, 2.4); g.fx.blaze.add(Blaze.RING, foot, Vector3.ZERO, 0.38, 0.62 * h, Color(0.86, 0.76, 0.58, 0.30))

## The ground shakes under a great one who falls or stamps. Not Fx.shake: that throws three of the dice of the match in every frame, and the next one out of the gate would walk elsewhere.
var quake := 0.0
func trembles() -> Vector3: return Vector3(dice.randf_range(-1, 1), dice.randf_range(-1, 1), dice.randf_range(-1, 1)) * quake if quake > 0.0 else Vector3.ZERO
## Dust that runs out where somebody comes down.
func puff(at: Vector3, n: int, size: float) -> void: g.fx.blaze.fling(Blaze.PUFF, at + Vector3(0, 0.10, 0), n, 1.3 * size + 0.3, 0.45, 0.65, 0.24 * size + 0.14, Color("cfc0a2", 0.75), -0.2, 2.6)

# ------------------------------------------------------------------ blows
## After each step of the rules: who was struck in it, from where and how hard. Fx.jolt says the first two for all blows one can see (it still moves the kings itself), Foe.hurt the rest: a tower's fire that only burns on shakes nobody.
func feel() -> void:
	var n := 0; var jolts: Dictionary = g.fx.jolts
	if jolts: for id: int in jolts.keys():
		var j: Array = jolts[id]; if not is_instance_valid(j[0]): continue
		var f := instance_from_id(id) as Foe; if f == null or f.whole == null or f.board_: continue          # (the shield before his chest is a thing of its own: he must move as a whole)
		jolts.erase(id); if j[1] > 0.0: f.model.rotation = Vector3(0.0, f.face, 0.0); if not f.trail: f.model.position.y = f.aside.y
		if f.dead or not f.seen or n >= MOST: continue
		n += 1; blow(f, Vector2(-j[5], j[4]), j[3], f.struck)
	if hits.is_empty(): return
	for x: Variant in hits:
		if not is_instance_valid(x): continue
		var f: Foe = x
		if f.struck > 0.12 and not f.dead and f.seen and n < MOST: n += 1; blow(f, Vector2(f.at.x - f.struck_by.x, f.at.z - f.struck_by.z).normalized().rotated(f.face) * 0.3, 0.0, f.struck)
		if f.struck > 0.0 and next_look <= 0.0 and saw.size() < 2 and f.seen: saw.append([f.struck_by, 5.5])
		f.struck = 0.0
	hits.clear()
## All ways and heights below are in the units of his model: whoever is drawn larger (Horde.DRAWN) is thrown further and higher by as much.
static func large(f: Foe) -> float: return f.bulk * f.grown * f.drawn
## The answer to one blow. away = which way it drives him, as he stands; its length how far he leans; high = how far it throws him up; share = the part of his health it took.
func blow(f: Foe, away: Vector2, high: float, share: float) -> void:
	f.struck = 0.0; if not on("blows") or f.whole == null: return
	var k := maxf(f.size, 0.8); var p := clampf(1.1 * high * k + 0.5 * away.length() * k + 1.3 * share, 0.12, 1.4); var now := Horde.clock
	if now < f.reel_end - 0.10 and p < f.reel_p * 1.5: return          # he is still staggering from the last one
	var w := f.size * (1.4 if f.armored and f.bare_for <= 0.0 else 1.0); var d := away.normalized() if away.length_squared() > 0.0001 else Vector2(0, 1); var back: float; var lift := 0.0; var lean: float; var turns := 0.0; var secs: float
	if f.frozen > 0.0 and not f.reels: back = 0.03; lean = 0.10; secs = 0.22          # in ice he only shakes
	elif w < 0.9: back = 0.13 + 0.36 * p; lift = 0.10 + 0.50 * p; lean = 0.45; secs = 0.44 + 0.22 * p; turns = float(p > 0.62)
	elif w < 1.5: back = 0.12 + 0.36 * p; lift = 0.02 + 0.20 * p * p; lean = 0.24 + 0.42 * p; secs = 0.42 + 0.24 * p
	else: back = 0.05 + 0.05 * p; lean = 0.06 + 0.09 * p; secs = 0.30
	if f.air: lift *= -0.5; turns = 0.0; lean *= 0.8          # up there he sags instead
	f.reel_p = p; f.reel_end = now + secs
	f.driven(Vector4(d.x * back, lift, d.y * back, now), Vector4(lean, turns, 1.0 / secs, 0.0))
	if lift > 0.25 and lands.size() < 20: lands.append([now + secs * 0.6, f])
	if p > 0.6: Voices.say(g, f, "hurt")

## Where the body of somebody living is in the picture that comes next (Foe.borne), for whoever else asks. false: just where the rules have him.
static var moved := Vector3.ZERO          ## so far his feet, in the world,
static var aside := Vector3.ZERO          ## and so far his middle, over the ground
static var over := 0.0                    ## 8 * which way (of 256) + how far he is turned over that way
static var turned := 0.0                  ## how far he has turned round himself
static var squeezed := 1.0                ## he lands and gives way
static func bears(f: Foe, soon: float) -> bool: var is_ := f.borne(soon); moved = f.feet_by; aside = f.mid_by; over = f.tips; turned = f.turns_by; squeezed = f.squeezed; return is_

# ------------------------------------------------------------------ deaths
const HOT := ["flame", "lava", "vent", "pour", "blast"]
const BANG := ["ball", "rocket", "lava", "blast", "quake"]
## He has fallen (Foe.fall): how, by what felled him and by what he is made of. His node stays where he died; only his paint throws him about.
func fell(f: Foe) -> void:
	var t: Tower = g.by; var kind: String = t.d.kind if t and is_instance_valid(t) else ""; var now := Horde.clock; var w := f.size; var b := f.body; var s := large(f)
	Voices.say(g, f, "die"); f.now = ""; f.pace = 1.0; var had := f.frame(); saw.append([f.at, 3.2])
	var j: Array = g.fx.jolts.get(f.get_instance_id(), []); var d := Vector2(-j[5], j[4]) if j else Vector2.ZERO; g.fx.jolts.erase(f.get_instance_id())
	if d.length_squared() < 0.0001: d = Vector2(f.at.x - t.position.x, f.at.z - t.position.z).rotated(f.face) if t and is_instance_valid(t) else Vector2(0, 1)
	d = d.normalized(); var hard := clampf(0.35 + f.struck + (1.1 * j[3] if j else 0.0), 0.35, 1.3)
	var iced: bool = f.frozen > 0.0 and not f.reels or kind == "frost" or f.slow > 0.0 and not f.woes.has("tar") and dice.randf() < 0.5; var hot: bool = kind in HOT or f.woes.has("burn"); var bang: bool = kind in BANG
	var how := 0; var burn := 0.42; var ground := 0.0; var back := Vector3.ZERO; var reel := Vector4.ZERO; var when := 0.0
	if not on("deaths"): how = 0
	elif f.d.has("crew"): how = 5; burn = 99.0 if f.wet else 1.2
	elif f.kind == "skeleton": how = 1; burn = 0.95
	elif iced and not f.wet and w < 1.5: how = 3; burn = 0.80
	elif f.armored and w < 1.5: how = 2; burn = 0.85
	elif hot and not f.air and not f.wet: how = 4; burn = 0.55 if w < 1.5 else 1.05
	if how in [1, 3, 5]:          # they come apart as they stood: nobody lies down first
		f.pace = 0.0; f.runs(had); back = Vector3(d.x, 0.0, d.y) * hard * 1.6
	else:
		var k := 1.0
		if on("deaths"):
			if f.air and not f.wet:          # round and round, down to where he strikes the ground
				back = Vector3(0.38 * (1.0 if dice.randf() < 0.5 else -1.0), 0.0, 0.0); reel = Vector4(1.15, 1.5 if w < 1.5 else 1.0, 1.0 / (0.70 if w < 1.5 else 0.95), 4.0); when = now; burn = 0.95 if w < 1.5 else 1.35; ground = 0.68 if w < 1.5 else 0.93
			elif w < 1.5 and not f.wet:
				var far := (1.1 + 1.0 * hard if w < 0.9 else 0.55 + 0.6 * hard) if bang else (0.35 + 0.45 * hard if w < 0.9 else 0.18 + 0.25 * hard); var up := (0.75 + 0.6 * hard if w < 0.9 else 0.35 + 0.25 * hard) if bang else (0.30 if w < 0.9 else 0.10); far = room(f, d.rotated(-f.face), far * s) / s
				back = Vector3(d.x * far, up, d.y * far); var secs := 0.34 + 0.24 * up; reel = Vector4(0.0, (2.0 if hard > 0.9 else 1.0) if bang and w < 0.9 else 0.0, 1.0 / secs, 2.0); when = now; burn = maxf(burn, secs + 0.22); ground = secs; k = 1.35
			elif not f.wet: k = 0.68; burn = maxf(burn, 1.30); ground = 0.86          # the great ones fall slowly, and the ground feels it
		f.shows("death" if f.knows("death") else "walk"); f.pace = k; f.runs(0.0)
	b.set_instance_shader_parameter(&"blow", Vector4(back.x, back.y, back.z, when)); b.set_instance_shader_parameter(&"reel", reel); b.set_instance_shader_parameter(&"last", Vector4(now, how, hard, burn))
	if f.wet:          # the water takes him
		if how == 5: b.set_surface_override_material(0, Horde.end)
		Swim.sinks(g, f); return
	b.set_surface_override_material(0, Horde.end); if f.air: down(f, ground if ground > 0.0 else 0.42)
	match how:
		1: g.fx.blaze.fling(Blaze.PUFF, f.at + Vector3(0, 0.3, 0), 3, 0.8, 1.0, 0.6, 0.30, Color("c9c2a8", 0.7), 0.5, 2.0)
		2: g.fx.blaze.fling(Blaze.SPARK, f.breast(), 6, 2.6, 1.6, 0.45, 0.16, Color(1.0, 0.86, 0.55), 8.0, 0.6, 0.10)
		3: g.fx.blaze.add(Blaze.STAR, f.breast(), Vector3.ZERO, 0.18, 1.5 * w * f.drawn, Color(0.65, 0.92, 1.0)); g.fx.blaze.fling(Blaze.SPARK, f.breast(), 7, 2.4, 1.8, 0.6, 0.15, Color(0.75, 0.94, 1.0), 8.0, 0.5, 0.06)
		4: g.fx.blaze.fling(Blaze.SPARK, f.at + Vector3(0, 0.3 * w, 0), 5, 0.7, 2.2, 1.1, 0.13, Color(1.0, 0.55, 0.18), -0.6, 0.8); g.fx.blaze.add(Blaze.SCORCH, f.at + Vector3(0, 0.06, 0), Vector3.ZERO, 2.4, 1.3 * w * f.drawn, Color(1.0, 0.42, 0.12), 0, 0, 0, 0, 0, burn * 0.5)
	bodies.append([f, now, burn, ground, false]); lie += 1; if lie > BODIES: hurry()
## One of too many: the oldest who does not burn yet burns now.
var lie := 0                 ## so many of them do not burn yet
func hurry() -> void:
	for x: Array in bodies: if is_instance_valid(x[0]) and Horde.clock - x[1] < x[2] and Horde.clock > x[1]: lie -= 1; x[2] = Horde.clock - x[1]; var v: Vector4 = x[0].body.get_instance_shader_parameter(&"last"); v.w = x[2]; x[0].body.set_instance_shader_parameter(&"last", v); return
	while bodies.size() > BODIES * 2: var x: Array = bodies.pop_front(); if is_instance_valid(x[0]): x[0].queue_free()          # a hundred at one blow
func burn_out() -> void:
	lie = 0; for x: Array in bodies: lie += int(Horde.clock - x[1] < x[2])
	while lie > BODIES and Horde.clock > bodies[-1][1]: hurry()
	for i in range(bodies.size() - 1, -1, -1):
		var x: Array = bodies[i]; if not is_instance_valid(x[0]): bodies.remove_at(i); continue
		var f: Foe = x[0]; var t: float = Horde.clock - x[1]
		if x[3] > 0.0 and t >= x[3]:
			x[3] = -1.0; if f.seen: puff(f.at if not f.air else Vector3(f.at.x, f.low_at + 0.05, f.at.z), 4 if f.size < 1.5 else 10, f.size * f.drawn)
			if f.seen and f.size >= 1.5: quake = maxf(quake, 0.045 * f.size); g.fx.ring(Vector3(f.at.x, f.low_at if f.air else f.at.y, f.at.z), Color(0.80, 0.70, 0.52, 0.55), 1.1 * f.size * f.drawn, 0.5)
		if not x[4] and t > x[2]: x[4] = true; f.body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if t > x[2] + 0.60: bodies.remove_at(i); f.queue_free()
## How far he can be thrown that way (in the world) and still lie on ground as high as his own.
func room(f: Foe, d: Vector2, far: float) -> float:
	for k: float in [1.0, 0.6, 0.35]: if absf(g.w.h.get(Hex.at(f.at.x + d.x * far * k, f.at.z + d.y * far * k), -99) * Hex.LEVEL - g.w.h.get(f.cell, 0) * Hex.LEVEL) < 0.05: return far * k
	return far * 0.12
func down(f: Foe, secs: float) -> void:
	var t := f.create_tween().set_parallel(); t.tween_property(f, "position:y", f.low_at + 0.05, secs).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); if f.shade: t.tween_property(f.shade, "position:y", 0.05, secs).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); t.tween_property(f.shade, "scale", f.shade.scale * 0.6, secs); t.chain().tween_callback(func(): f.shade.visible = false)

# ------------------------------------------------------------------ out of the gate, and on the way
func enters(f: Foe) -> void:
	Voices.say(g, f, "enter"); if f.whole == null or not on("moods") or f.under: return
	var now := Horde.clock
	if f.knows("enter"):          # under the beam of the gate, then he straightens up and stamps
		mood(f, "enter", 0.0); lands.append([now + 0.95, f]); if f.size >= 1.5: moods[-1][2] = [now + 0.95]
		return
	var e: Array = ENTERS.get(f.kind, []); if e.is_empty() or f.wet and f.kind != "newtling": return
	var h := f.whole.tall; var side := 1.0 if dice.randf() < 0.5 else -1.0; var k := dice.randf_range(0.8, 1.15); var turns: float = e[4] * (2.0 if dice.randf() < 0.3 else 1.0)
	f.driven(Vector4(e[0] * side * h * dice.randf(), e[1] * h * k, e[2] * h * k, now), Vector4(e[3], turns, 1.0 / (e[5] * (1.0 + 0.25 * float(turns < -1.5))), e[6])); f.reel_end = now + e[5]; f.reel_p = 0.7
	if e[1] > 0.5 and e[6] == 1: lands.append([now + e[5] * 0.8, f])
## He begins one of his clips that are made of his walk.
func mood(f: Foe, n: String, first: float) -> void:
	var m: Dictionary = MOODS[f.kind][n]; f.shows(n, first, false); var l := []; var lead: float = 0.0 if m.has("now") else (f.clip[3] - first) / maxf(f.fps, 1.0); for b: float in m.get("beats", []): l.append(Horde.clock + lead + b * f.clip[2] / maxf(f.fps, 1.0))
	moods.append([f, n, l])
## Somebody in the picture who only walks: now and then he does something else for a moment.
func fancy() -> void:
	if not on("moods") or moods.size() >= MOODS_AT_ONCE: return
	for i in 6:
		var f: Foe = g.foes[dice.randi() % g.foes.size()]; if f.whole == null or not f.seen or f.now != "walk" or f.shown != "walk" or f.frozen > 0.0 or f.slow > 0.0 or f.dead or f.hidden or f.behind or f.at_gate or Horde.clock < f.reel_end + 0.3 or moods.any(func(x): return is_same(x[0], f)): continue
		if f.size < 0.9 and not f.air and not f.wet and dice.randf() < 0.4:          # a small one hurries after the others: two quick hops, in looks only
			f.driven(Vector4(0.0, 0.46, -0.24, Horde.clock), Vector4(0.3, 0.0, 1.0 / 0.5, 0.0)); f.reel_end = Horde.clock + 0.5; f.reel_p = 0.2; lands.append([Horde.clock + 0.3, f]); return
		var l: Array = TWICE.get(f.kind, ["taunt"]); var n: String = l[dice.randi() % l.size()]; if not f.knows(n): continue
		mood(f, n, f.frame()); Voices.say(g, f, "taunt"); return
## Those who have such a moment: what is to be seen of it, and back to the plain walk in the last round, in step.
func mind() -> void:
	for x: Array in moods.duplicate():
		if not is_instance_valid(x[0]) or x[0].dead or x[0].shown != x[1]: moods.erase(x); continue          # struck down, or he strikes himself
		var f: Foe = x[0]; while x[2] and Horde.clock >= x[2][0]: x[2].pop_front(); if f.seen: beat(f)
		if f.frame() >= f.clip[1] - f.clip[3] * 0.6: var n: int = f.clip[3]; f.shows("walk", fmod(f.frame(), n), false); moods.erase(x)
func beat(f: Foe) -> void:
	var b: Blaze = g.fx.blaze; var fwd := Vector3(-sin(f.face), 0.0, -cos(f.face)); var h := f.size * f.drawn
	match f.kind:
		"orc", "ironclad": b.fling(Blaze.SPARK, f.at + fwd * 0.34 * h + Vector3(0, 0.62 * h, 0), 4, 1.8, 1.2, 0.30, 0.13, Color(1.0, 0.82, 0.45), 6.0, 0.8, 0.10)
		"troll", "juggernaut", "champion": b.add(Blaze.RING, f.at + Vector3(0, 0.10, 0), Vector3.ZERO, 0.45, 2.0 * h, Color(0.86, 0.76, 0.58, 0.6)); b.fling(Blaze.PUFF, f.at + Vector3(0, 0.15, 0), 5, 1.5 * h, 0.4, 0.7, 0.30 * h, Color("b9ab92", 0.7), -0.2, 2.6); quake = maxf(quake, 0.02)
		"shaman", "necromancer", "lich": var p := f.at + fwd * 0.25 * h + Vector3(0, 1.25 * h, 0); b.add(Blaze.STAR, p, Vector3.ZERO, 0.35, 1.5 * h, Traits.GREEN); b.fling(Blaze.WISP, p, 3, 0.6, 1.6, 0.9, 0.34, Traits.GREEN, 0.0, 0.8); g.fx.light(p, Traits.GREEN, 3.0, 3.2, 0.5)
		"wyvern": b.fling(Blaze.PUFF, f.at + fwd * 1.1 * h + Vector3(0, 0.6 * h, 0), 4, 1.0, 0.6, 0.6, 0.35, Color(1.0, 0.55, 0.2, 0.8), -0.8, 1.5, 0.0, 1.2)
		"river_troll": if f.wet: b.plop(Vector3(f.at.x, Hex.WATER + 0.08 if f.at.y < 0.3 else f.at.y, f.at.z), 0.8, false)
## Something has happened: a few of those near it turn their heads.
func glance() -> void:
	next_look = 0.14; if not on("own"): saw.clear(); return
	var n := 0; for i in 14:
		var f: Foe = g.foes[dice.randi() % g.foes.size()]; if f.whole == null or not f.whole.turns or not f.seen or f.dead or Horde.clock - f.fades.w < 2.2: continue
		for x: Array in saw: if f.at.distance_squared_to(x[0]) < x[1] * x[1] and f.at.distance_squared_to(x[0]) > 0.05: look_at(f, x[0]); n += 1; break
		if n >= 4: break
	saw.clear()
static func look_at(f: Foe, p: Vector3) -> void: f.fades.z = clampf(angle_difference(f.face, atan2(f.at.x - p.x, f.at.z - p.z)), -1.15, 1.15); f.fades.w = Horde.clock; f.body.set_instance_shader_parameter(&"fade", f.fades)
