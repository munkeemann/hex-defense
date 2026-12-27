class_name Kings
## THE BOSSES OF THE LONG RUN. ALL: key -> what he is. The seed draws four mini bosses and one great foe (Long.draw).
## The great foe strikes every 3 s until he falls or the castle does: with hit 12 a whole castle holds out 24 s.
## name, kind = the row of Data.FOES he goes by (his way, speed, traits), size = how tall he is in the game, a champion is 2.2; part = his share of the health of his night, all of him together; hit = what he takes from the castle; hoard = what he leaves; many = so many at once; pace = times the speed of his kind; swims = he comes by a river if there is one, as this kind.
## trick = one of TRICKS below, or his own key: then say and good stand in his row and what he does in scripts/boss/<key>.gd.
## MODEL: assets/units/<key>.glb, in its true size, looking the way the others do, with walk, attack and what else he needs; FACE: assets/ui/foe_<key>.png. As long as they are missing his kind stands in, as tall as he is, with a small crown.
## A SCRIPT scripts/boss/<key>.gd (extends RefCounted) has any of these static functions, also beside one of the old tricks:
##   begin(g, f)            he has come out of the gate
##   step(g, f, dt)         every step of the night while he lives
##   felt(g, f, t, n) -> n  a blow of tower t (null: the castle, a skill) finds him with n: how much he feels
##   fell(g, f)             he is slain
##   over(g)                the night is over or begins anew, also when he got through: put back whatever was changed on towers and roads
## What he has to remember of tonight stands in f.court. No randf in the rules, only rng(g, f); no nodes when g.quiet. A night that is played again begins from the horn: nothing of it needs to be saved.
const ALL := {
	"troll_king": {"name": "The Troll King", "kind": "troll", "trick": "heal", "size": 3.6, "part": 0.15, "weak": "fire", "deep": 6.0, "rest": 0.8, "hit": 25, "hoard": {"stone": 160, "mana": 80}},
	"iron_king": {"name": "The Iron King", "kind": "juggernaut", "trick": "harden", "size": 4.2, "part": 0.09, "weak": "armor", "deep": 2.5, "rest": 0.5, "hit": 25, "hoard": {"stone": 200, "gold": 150}},
	"wyvern_queen": {"name": "The Wyvern Queen", "kind": "wyvern", "pace": 0.7, "trick": "drop", "size": 3.2, "part": 0.06, "weak": "air", "hit": 25, "hoard": {"wood": 150, "mana": 100, "gold": 100}},
	"barrow_king": {"name": "The Barrow King", "kind": "lich", "trick": "mist", "size": 3.9, "part": 0.14, "weak": "high", "deep": 2.0, "rest": 0.5, "hit": 25, "hoard": {"stone": 160, "mana": 120}},
	"shadow_king": {"name": "The Shadow King", "kind": "shade", "trick": "cloak", "say": "Hides others. Seen, he is slow", "pace": 1.1, "size": 3.1, "part": 0.05, "weak": "sight", "hit": 25, "hoard": {"gold": 300, "mana": 100}},
	"twin_ogres": {"name": "The Ogre Twins", "kind": "champion", "trick": "twin_ogres", "size": 2.9, "part": 0.11, "weak": "melee", "rest": 0.3, "many": 2, "hit": 15, "hoard": {"wood": 120, "gold": 100}, "say": "One falls: 8 s, or the other rages"},
	"siege_turtle": {"name": "The Siege Turtle", "kind": "juggernaut", "trick": "siege_turtle", "size": 2.8, "part": 0.10, "weak": "heavy", "hit": 30, "hoard": {"stone": 200, "wood": 120}, "say": "Shell shut at rest, orcs inside"},
	"drowned_king": {"name": "The Drowned King", "kind": "troll", "swims": "river_troll", "trick": "drowned_king", "size": 3.2, "part": 0.13, "weak": "water", "deep": 3.5, "rest": 0.3, "hit": 25, "hoard": {"mana": 200, "gold": 100}, "say": "Waves guard him, calls newtlings"},
	"rat_king": {"name": "The Rat King", "kind": "orc", "pace": 3.0, "trick": "rat_king", "size": 0.5, "part": 0.08, "weak": "many", "deep": 1.0, "many": 100, "crowd": 0.055, "hit": 25, "hoard": {"gold": 200, "wood": 120}, "say": "A hundred quick rats, two streams"},
	"hollow_king": {"name": "The Hollow King", "great": true, "kind": "lich", "trick": "crowns", "size": 4.6, "part": 0.17, "hit": 12, "hoard": {}, "good": "Each crown is weak as its king was"},
	"ash_wyrm": {"name": "The Ash Wyrm", "great": true, "kind": "wyvern", "trick": "ash_wyrm", "size": 4.8, "part": 0.15, "hit": 12, "hoard": {}, "say": "Flies, lands armored, then burns", "good": "Weak: air, then armor, then water"},
	"night_mother": {"name": "The Night Mother", "great": true, "kind": "juggernaut", "trick": "night_mother", "size": 4.6, "part": 0.17, "hit": 12, "hoard": {}, "say": "Webs towers, sends her brood", "good": "Weak: armor, then many, then fire"}}
static func can(key: String) -> String: return ALL[key].get("say", "") if ALL[key].has("say") else TRICKS[ALL[key].trick].say
static func helps(key: String) -> String: return WEAK[ALL[key].weak] if ALL[key].has("weak") else ALL[key].good if ALL[key].has("good") else TRICKS[ALL[key].trick].good
## THE WEAKNESSES: every mini boss asks for another build. Whoever strikes him where he is weak does MORE of it, and one sees it in gold. A boss whose script has static func weak(g, f, t) -> bool reckons it himself in felt(); here that is only shown.
const WEAK := {
	"fire": "Weak: fire, spikes, lasting harm",
	"armor": "Weak: breaks armor, great weights",
	"air": "Weak: towers that strike flyers",
	"high": "Weak: from high ground, or from afar",
	"sight": "Weak: once a tower sees him",
	"melee": "Weak: blows from close by",
	"heavy": "Weak: single heavy blows",
	"water": "Weak: water towers, lightning",
	"many": "Weak: blows that strike many"}
const MORE := 1.75             ## where he is weak a blow does so much more: the row can say another number (deep), and how much of all others he feels (rest)
## Every commander has an answer to each of them on day 9 without an ally: these towers shared by all, and small ones of his own (tools/long.sh rules counts them). Here stand those whose row does not say it by itself.
const ALSO := {
	"fire": ["caltrop_barrow", "barrel_ramp", "burr_thistle", "wild_hives", "grudge_urn", "locked_mausoleum"],
	"armor": ["giant_slingshot", "falling_wall"],
	"many": ["caltrop_barrow", "barrel_ramp", "chain_carousel", "falling_wall", "burr_thistle", "wild_hives", "conch_horn", "quill_fan", "whirlpool_ring", "nine_black_bells"]}
const HOT := ["spit", "pour", "vent", "flame", "blast", "lava", "rocket"]
const WIDE := ["quake", "blast", "vent", "flame", "spit", "pour", "lava", "rocket", "pierce", "bolt", "volley"]
const HEAVY := 45.0            ## the blow of a tower as it is bought
const AFAR := 4                ## hexagons: his mist does not reach so far
static func weak_of(f: Foe) -> String: return ALL[f.court.key].get("weak", "")
## Is this tower what he is weak to? By its row and its picks, or by where it stands.
static func suits(g: Node3D, weak: String, t: Tower, f: Foe) -> bool:
	match weak:
		"fire": return is_so(weak, t.id) or t.law.has("burn") or t.law.has("gnaw")
		"armor", "air": return t.knows.has(weak) or is_so(weak, t.id)
		"high": return g.w.h.get(t.cell, 0) - maxi(g.w.h.get(f.cell, 0), 0) >= Tower.DROP or Hex.dist(t.cell, f.cell) >= AFAR
	return weak != "" and is_so(weak, t.id)
static func is_so(weak: String, id: String) -> bool:
	if id in ALSO.get(weak, []): return true
	var d: Dictionary = Data.TOWERS[id]; var hits: bool = d.get("dmg", 0.0) > 0.0
	match weak:
		"fire": return d.kind in HOT or d.has("burn") or d.has("blaze") or d.has("gnaw")
		"armor", "air", "sight": return Traits.answers(id, weak)
		"high": return d.range >= AFAR and hits
		"melee": return hits and (d.kind in ["melee", "quake", "summon"] or d.range == 1)
		"heavy": return d.dmg >= HEAVY and not d.kind in ["beam", "summon", "blast"]
		"many": return d.kind in WIDE or d.has("splash")
		"water": return d.kind == "bolt" or Traits.answers(id, weak)
	return false
## Which towers of those he may build with this rank or the next are an answer by what they are, the cheapest first.
static func answers(rank: int, weak: String) -> Array:
	var l: Array = Array(Commanders.towers()).filter(func(id): return Data.tier(id) <= rank + 1 and not Data.TOWERS[id].has("seat") and is_so(weak, id))
	l.sort_custom(func(a, b): return Data.tier(a) < Data.tier(b) or Data.tier(a) == Data.tier(b) and Data.TOWERS[a].cost.gold < Data.TOWERS[b].cost.gold); return l
## A crowd is one boss of many bodies (crowd = seconds between two of them; hit and hoard are for all together): slain when four fifths of those who came have fallen.
const FELLED := 0.8
static func crowd(key: String) -> bool: return key != "" and ALL[key].has("crowd")
static func slain(key: String, sent: int, past: int) -> bool: return past == 0 or crowd(key) and past <= sent * (1.0 - FELLED) + 0.001
## --boss=siege_turtle: he comes every night of a long run, for whoever builds him and for pictures.
static var forced: String = asked_for()
static func asked_for() -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--boss=") and ALL.has(a.substr(7)): return a.substr(7)
	return ""
static var _files := {}
static func file(key: String) -> GDScript:
	if not _files.has(key): var p := "res://scripts/boss/%s.gd" % key; _files[key] = load(p) if ResourceLoader.exists(p) else null; if _files[key]: _files[key].set_meta("has", _files[key].get_script_method_list().map(func(m): return m.name))
	return _files[key]
static func knows(key: String, what: String) -> bool: return key != "" and file(key) != null and what in file(key).get_meta("has")
## His own dice: the same in every try of this night.
static func rng(g: Node3D, f: Foe) -> RandomNumberGenerator:
	if not f.court.has("dice"): f.court.dice = RandomNumberGenerator.new(); f.court.dice.seed = hash([g.run.seed_, g.day, f.court.nr, 89])
	return f.court.dice
static func face(key: String) -> String: return "foe_" + key if ResourceLoader.exists("res://assets/ui/foe_%s.png" % key) else "foe_" + ALL[key].kind
## Each has one trick, said by day, and each trick has an answer in how or what one builds. Nothing here takes a tower away or harms one for good.
## heal = he heals when nobody has hit him for a while. harden = the kind of tower that has hurt him most does little more. drop = he carries orcs through the air and lets them down on the road. mist = low towers near him are half as fast. cloak = as long as nobody sees him, nobody sees those round him.
## crowns = the Hollow King wears all of them, one after the other.
const TRICKS := {
	"heal": {"say": "Heals, but not while he burns", "good": "Good: fire", "wait": 2.0, "share": 0.012},
	"harden": {"say": "Hardens against what hurts him most", "good": "Good: many kinds of towers", "after": 0.12, "left": 0.35},
	"drop": {"say": "Drops orcs behind your front", "good": "Good: a second line near the castle", "at": 0.5, "many": 8},
	"mist": {"say": "His mist slows low towers", "good": "Good: high ground, or long reach", "near": 3, "pace": 0.5},
	"cloak": {"say": "Hides all who walk near him", "good": "Good: see stealthed early", "near": 2},
	"crowns": {"say": "Wears the crowns of all kings", "good": "Good: everything you have"}}
const CROWNS := ["harden", "mist", "drop", "cloak", "heal"]          ## one for each fifth of his health
const LEAST := 1.0 / 3.0             ## whoever got through comes back with at least so much of his health
const GOLD := Color(1.0, 0.8, 0.35)

## One who comes out of the gate: if he is the king he gets his crown.
## On the days before he comes, in a frame of its own: his script, body and colours are loaded and drawn once, very small. Else the frame in which he steps out of the gate took 30 ms.
static var _seen := {}
static func rehearse(g: Node3D, key: String) -> void:
	if key == "" or _seen.has(key): return
	_seen[key] = true; if knows(key, "rehearse"): file(key).call("rehearse", g); return
	if not ResourceLoader.exists("res://assets/units/%s.glb" % key): return
	var m := Models.make("units", key); g.add_child(m); Foe.dress(m); m.global_position = g.look; m.scale = Vector3.ONE * 0.002; g.get_tree().create_timer(0.6).timeout.connect(m.queue_free)
static func arm(g: Node3D, f: Foe, q: Array, key: String) -> void:
	if q[5] != "boss" or key == "": return
	var K: Dictionary = ALL[key]; var nr: int = g.run.boss_came; g.run.boss_came += 1; f.trick = K.trick; f.court = {"key": key, "nr": nr, "calm": 0.0, "by": {}, "hard": "", "crown": 0, "dropped": 0}; f.speed *= K.get("pace", 1.0); if crowd(key): f.d.hit = float(g.run.hit(f.kind, "boss")) / K.many; f.d.gold = 1; f.size = K.size; f.d.size = K.size; if knows(key, "begin"): file(key).call("begin", g, f)
	if crowd(key): return
	if nr < g.run.boss.left.size() and g.run.king_key(g.day + 1) == g.run.boss.get("who", ""): f.hp *= g.run.boss.left[nr]          # he was here last night and brings his wounds along
	var own: bool = ResourceLoader.exists("res://assets/units/%s.glb" % key); f.become(key if own else "", K.size)
	if not f.bare and not own: wear(f)
	if knows(key, "begin"): file(key).call("begin", g, f)
## For the help over his face: what he can and what is good against it, "" for the kings of twelve nights.
static func says(g: Node3D) -> String: var k: String = g.run.king_key(g.day + 1) if g.run and g.run.long else ""; return "\n%s\n%s" % [can(k), helps(k)] if k else ""
## A small crown over his head, built here: every model has its head somewhere else.
static func wear(f: Foe) -> void:
	var n := MeshInstance3D.new(); n.name = "Crown"; var m := CylinderMesh.new(); m.top_radius = 0.26; m.bottom_radius = 0.21; m.height = 0.16; m.radial_segments = 12; m.cap_top = false; m.cap_bottom = false; n.mesh = m
	var gold := StandardMaterial3D.new(); gold.albedo_color = Color("ffcf55"); gold.metallic = 0.7; gold.roughness = 0.3; gold.emission_enabled = true; gold.emission = Color("a86a10"); gold.emission_energy_multiplier = 0.6; gold.cull_mode = BaseMaterial3D.CULL_DISABLED; n.material_override = gold
	for i in 6: var t := MeshInstance3D.new(); var p := CylinderMesh.new(); p.top_radius = 0.0; p.bottom_radius = 0.06; p.height = 0.15; p.radial_segments = 5; t.mesh = p; t.material_override = gold; var a := i * TAU / 6.0; t.position = Vector3(cos(a) * 0.25, 0.14, sin(a) * 0.25); n.add_child(t)
	f.model.add_child(n); var b := AABB(); for x: MeshInstance3D in f.model.find_children("*", "MeshInstance3D", true, false): if x != n and x.get_parent() != n: b = b.merge(f.model.global_transform.affine_inverse() * x.global_transform * x.get_aabb())
	n.position = Vector3(0, b.end.y + 0.12, 0); n.scale = Vector3.ONE * clampf(f.size * 0.55, 0.9, 1.5)
## Which trick he has just now.
static func now(f: Foe) -> String: return f.trick if f.trick != "crowns" else CROWNS[mini(int((1.0 - f.hp / f.full) * CROWNS.size()), CROWNS.size() - 1)]
## A blow has found him (Foe.hurt): how much of it he feels. The kind of tower that has done most so far finds him hard, as soon as that is AFTER of his health; change over and he forgets.
static func felt(f: Foe, t: Tower, n: float, g: Node3D) -> float:
	f.court.calm = 0.0; var whole := n; if knows(f.court.key, "felt"): n = file(f.court.key).call("felt", g, f, t, n)
	if t == null: return n
	var own := knows(f.court.key, "weak"); var good: bool = file(f.court.key).call("weak", g, f, t) if own else suits(g, weak_of(f), t, f); var K: Dictionary = ALL[f.court.key]
	if not good and not own: n *= K.get("rest", 1.0)
	if good:
		f.court.sore = SORE; if not own: n *= K.get("deep", MORE) / (Data.ARMOR if weak_of(f) == "armor" and f.armored and not t.knows.has("armor") and f.bare_for <= 0.0 else 1.0)
		if not g.quiet: gild(g, f, n)
	if now(f) == "harden": n = hardened(f, t, n, g)
	t.dealt += minf(n, maxf(f.hp, 0.0)) - minf(whole, maxf(f.hp, 0.0)); return n          # the board of damage counts what he really felt
const SORE := 4.0              ## so many seconds he feels such a blow: the Troll King does not heal
## A golden flash, and in gold what it did, not oftener than one can read.
static func gild(g: Node3D, f: Foe, n: float) -> void:
	f.court.gilt = f.court.get("gilt", 0.0) + n; var t := Time.get_ticks_msec(); if t - f.court.get("told", 0) < 450 or crowd(f.court.key): return
	g.fx.sparks(f.breast(), GOLD, 9, 4.2, 0.24); g.fx.label(f.position + Vector3(0, f.size + 0.5, 0), "%d" % f.court.gilt, GOLD, 34)
	f.court.told = t; f.court.gilt = 0.0
static func hardened(f: Foe, t: Tower, n: float, g: Node3D) -> float:
	var by: Dictionary = f.court.by; by[t.id] = by.get(t.id, 0.0) + n; var top: String = t.id; for k: String in by: if by[k] > by[top]: top = k
	if by[top] < f.full * TRICKS.harden.after: return n
	if f.court.hard != top:
		f.court.hard = top; if not g.quiet: g.hud.shout("Hardened: %s" % Data.TOWERS[top].name, Color("c9d2de")); g.fx.sparks(f.breast(), Color("c9d2de"), 14, 4.0, 0.24); g.sfx.play("clank", -8, 0.7)
	return n * TRICKS.harden.left if t.id == top else n
## Once a step of the night, after everybody has walked and it is known who is seen (Traits.look).
static func step(g: Node3D, dt: float) -> void:
	var k: Foe = null; for f: Foe in g.foes: if f.trick != "" and not f.dead: k = f; break
	if k != null and knows(k.court.key, "step"): for f: Foe in g.foes.duplicate(): if f.trick != "" and not f.dead: file(f.court.key).call("step", g, f, dt)          # there may be two of him
	if k == null:
		if g.has_meta("mist") or g.has_meta("cloak"): clear(g)
		return
	var what := now(k); if k.trick == "crowns": break_crowns(g, k)
	if what != "mist" and g.has_meta("mist"): lift(g)
	if what != "cloak" and g.has_meta("cloak"): show(g)
	match what:
		"heal": heal(g, k, dt)
		"mist": mist(g, k)
		"drop": drop(g, k)
		"cloak": cloak(g, k)
static func clear(g: Node3D) -> void:
	lift(g); show(g); var key: String = g.run.boss.nights.get(g.day + 1, "") if g.run and g.run.long else ""; if knows(key, "over"): file(key).call("over", g)
## He is slain.
static func fell(g: Node3D, f: Foe) -> void:
	g.run.boss_fell += 1
	if knows(f.court.get("key", ""), "fell"): file(f.court.key).call("fell", g, f)
static func heal(g: Node3D, f: Foe, dt: float) -> void:
	var T: Dictionary = TRICKS.heal; f.court.calm += dt; f.court.sore = f.court.get("sore", 0.0) - dt; if (f.court.calm < T.wait if f.trick == "crowns" else f.court.sore > 0.0) or f.hp >= f.full or f.at_gate: return
	var top: float = f.full * (1.0 if f.trick != "crowns" else 1.0 - f.court.crown / float(CROWNS.size())); f.hp = minf(maxf(top, f.hp), f.hp + f.full * T.share * dt)          # a broken crown stays broken
	if not g.quiet and fmod(f.court.calm, 0.5) < dt: g.fx.sparks(f.breast(), Traits.GREEN, 5, 1.6, 0.18)
static func mist(g: Node3D, f: Foe) -> void:
	var T: Dictionary = TRICKS.mist; var low := maxi(g.w.h.get(f.cell, 0), 0); g.set_meta("mist", true)
	for t: Tower in g.towers.values():
		var was := t.murk; t.murk = T.pace if g.w.h.get(t.cell, 0) - low < Tower.DROP and t.foot.any(func(v): return Hex.dist(v, f.cell) <= T.near) else 1.0
		if t.murk < was and not g.quiet: g.fx.ring(t.position, Color(0.55, 0.75, 1.0, 0.6), 1.2 * t.wide(), 0.7)
	if not g.quiet: f.court.puff = f.court.get("puff", 0.0) - 1.0 / 60.0; if f.court.puff <= 0.0: f.court.puff = 1.0; g.fx.ring(f.position, Color(0.55, 0.75, 1.0, 0.55), T.near * 1.75, 1.2)
static func lift(g: Node3D) -> void: if g.has_meta("mist"): g.remove_meta("mist"); for t: Tower in g.towers.values(): t.murk = 1.0
## Half way he lets them down on the road that runs nearest below him, and they walk on from there.
static func drop(g: Node3D, f: Foe) -> void:
	if f.court.dropped or f.i < f.path.size() * TRICKS.drop.at and f.trick != "crowns": return
	f.court.dropped = 1; var road: Array[Vector2i] = g.way(f.from); var at := 0; var least := 9999; for i in range(road.size() / 4, maxi(road.size() - 9, road.size() / 4 + 1)): var d := Hex.dist(road[i], f.cell); if d < least: least = d; at = i
	var pace: PackedFloat32Array = PackedFloat32Array(); for k: Array in g.run.haste: if k.size() == 3 and k[0] == "orc" and k[1] == f.from and k[2] is int and k[2] == 0: pace = g.run.haste[k]
	for i in TRICKS.drop.many:
		var o := Foe.new(); g.add_child(o); o.setup("orc", road, g.tough()); o.from = f.from; g.run.arm(o, [0.0, "orc", f.from, 1.0, "", ""]); o.haste = pace if pace.size() == road.size() else PackedFloat32Array(); o.i = mini(at + i / 2, road.size() - 2); o.s = 0.2 + 0.3 * (i % 2); o.cell = road[o.i]; o.lane = 0.24 if i % 2 else -0.24; o.frozen = 0.8; o.reels = true; o.place(g); g.foes.append(o); g.total += 1
		if g.quiet: continue
		var y: float = maxf(f.position.y - o.position.y, 0.5); o.model.position.y = y; o.create_tween().tween_property(o.model, "position:y", 0.0, 0.7).set_ease(Tween.EASE_IN).set_trans(Tween.TRANS_QUAD); g.fx.dust(o.position, 5, 0.25, Color("b9ab92"))
	if not g.quiet: g.hud.shout("Orcs behind your front!", Color("ff9a52")); g.sfx.play("boss", -9, 1.2); g.fx.shake = maxf(g.fx.shake, 0.08)
static func cloak(g: Node3D, f: Foe) -> void:
	g.set_meta("cloak", true)
	for o: Foe in g.foes:
		if o == f or o.sneaks or o.wet or o.dead: continue
		var on: bool = f.hidden and Hex.dist(o.cell, f.cell) <= TRICKS.cloak.near and o.duel == null; if on == o.lent: continue
		o.lent = on; o.hidden = on; o.plain = not o.air and not on; if not on: g.entered.append(o.cell)
		if not g.quiet and o.model: o.cloak(on)
static func show(g: Node3D) -> void:
	if not g.has_meta("cloak"): return
	g.remove_meta("cloak"); for o: Foe in g.foes: if o.lent: o.lent = false; o.hidden = false; o.plain = not o.air; g.entered.append(o.cell); if not g.quiet and o.model: o.cloak(false)
## The Hollow King: when a fifth of him is gone one crown breaks, he stands still for a moment, and the next one begins.
static func break_crowns(g: Node3D, f: Foe) -> void:
	var n := mini(int((1.0 - f.hp / f.full) * CROWNS.size()), CROWNS.size() - 1); if n <= f.court.crown: return
	f.court.crown = n; f.court.by = {}; f.court.hard = ""; f.court.dropped = 0; f.court.calm = 0.0; f.frozen = maxf(f.frozen, 1.6); f.reels = true; var bears: bool = CROWNS[n] == "cloak"
	f.sneaks = bears; f.hidden = false; f.plain = not f.air and not bears; if g.quiet: return
	g.hud.shout("A crown breaks. " + TRICKS[CROWNS[n]].say, GOLD); g.fx.burst(f.breast(), g.fx.quad, g.fx.additive(GOLD), 34, 4.6, 1.2, 0.28, 1.0, 1.0, 60.0, 1.2); g.fx.ring(f.position, Color(1, 0.85, 0.4), 3.2, 0.8); g.fx.shake = maxf(g.fx.shake, 0.14); g.sfx.play("crumble", -5)
