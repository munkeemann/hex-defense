class_name Voices
## What the enemies are heard by: each kind comes, mutters on its way, is hurt, strikes and dies in the voice of its family; a crowd is a tread in the distance; and what a missile meets decides how the blow sounds.
## Whoever moves an enemy says Voices.say(g, f, "taunt") in the same moment and need not ask whether there is room: here it is decided who is heard. A night has 130 of them and often runs at three times its pace, so all of it is counted in real time.
## The files are made by tools/make_sfx.py, the players belong to Sfx.voice(). Nothing in here touches the dice of the game: a night goes the same whether anybody listens or not.
const MOMENTS := ["enter", "taunt", "hurt", "strike", "die"]
## kind: [the family whose files it speaks with, how high]
const KIN := {
	"goblin": ["goblin", 1.0], "sneak": ["goblin", 1.13], "orc": ["orc", 1.0], "shaman": ["orc", 0.93], "wolf_rider": ["wolf", 1.0],
	"troll": ["troll", 1.0], "champion": ["troll", 0.86], "river_troll": ["troll", 0.95], "ironclad": ["iron", 1.05], "juggernaut": ["iron", 0.80],
	"skeleton": ["bones", 1.0], "necromancer": ["wraith", 1.06], "lich": ["wraith", 0.86], "shade": ["shade", 1.0],
	"harpy": ["harpy", 1.0], "wyvern": ["wyvern", 1.0], "newtling": ["newt", 1.0], "orc_raft": ["raft", 1.0], "spiderling": ["spider", 1.1], "brood_sac": ["sac", 1.0]}
## Where one of them has something of his own, or borrows.
const OWN := {
	"sneak": {"enter": "sneak_enter"}, "shaman": {"enter": "shaman_taunt", "taunt": "shaman_taunt"}, "river_troll": {"enter": "river_enter", "taunt": "river_taunt"},
	"skeleton": {"hurt": "bones_taunt"}, "shade": {"hurt": "shade_taunt", "strike": "wraith_strike"}, "orc_raft": {"strike": "raft_hurt"},
	"spiderling": {"enter": "spider_taunt", "hurt": "spider_strike"}, "brood_sac": {"enter": "sac_taunt", "hurt": "sac_taunt", "die": "spider_die"}}
## They are silent there, and are meant to be: a sac strikes nobody.
const SILENT := {"brood_sac": ["strike"]}
## Kings speak like their kind, only lower. These three do not look like it; and the great ones have a sound for their coming and their fall already (Great).
const KINGS := {"night_mother": ["spider", 0.55], "siege_turtle": ["iron", 0.72], "rat_king": ["spider", 1.35]}
const LOWER := 0.84
## how loud (dB, over files of one loudness for each size), how long the same family waits before it does the same again, and how long anybody does (ms)
const HOW := {"enter": [-8.5, 1500, 350], "taunt": [-16.5, 1300, 620], "hurt": [-16.0, 900, 350], "strike": [-14.0, 380, 170], "die": [-14.5, 130, 60]}
const FAR := 5.0             ## so many dB softer at the edge of the picture, and up to half as many again beyond it: a fight one does not look at is still heard
const AGAIN := 4000          ## one and the same does nothing twice so soon (ms),
const TWICE := 700           ## and strikes no more often than this: whoever draws his arm back may say so and the blow that lands, too
const WEAK := 0.35           ## he is hurt badly when this share of his health is left
## What stands on them under the skin: this decides the blow (struck).
const SKIN := {"skeleton": "bone", "lich": "bone", "orc_raft": "wood"}
static var luck := RandomNumberGenerator.new()
static var last := {}        ## "goblin_die", "die" -> when it was last heard (ms)
static var spoke := {}       ## who -> when he last did
static var met := {}         ## how many of each kind have come tonight
static var later: Array = [] ## [when, who, what]: the horn or a king has the word, they wait
static var at := 0.0         ## the second of the night it was when somebody last looked: earlier again, and it is another night
static var look_at := 0
static var chat_at := 0
static var many := 0.0       ## 0..1: how large the crowd near the middle of the picture is

## The file for it, "" for none; and how high.
static func name_of(f: Foe, what: String) -> String:
	if f.trick and f.court.has("key") and KINGS.has(f.court.key): return of(KINGS[f.court.key][0], what)
	return kind_name(f.kind, what)
static func kind_name(kind: String, what: String) -> String:
	if not KIN.has(kind) or what in SILENT.get(kind, []): return ""
	return OWN[kind][what] if OWN.has(kind) and OWN[kind].has(what) else of(KIN[kind][0], what)
static func of(family: String, what: String) -> String: return OWN.spiderling.get(what, "spider_" + what) if family == "spider" else family + "_" + what
static func pitch_of(f: Foe) -> float:
	if f.trick and f.court.has("key") and KINGS.has(f.court.key): return KINGS[f.court.key][1]
	return (KIN[f.kind][1] if KIN.has(f.kind) else 1.0) * (LOWER if f.tag == "boss" else 1.0) * (0.92 if f.grown > 1.1 and f.tag != "boss" else 1.0)
## 0 in the middle of the picture, 1 at its edge (who comes out of a gate is heard from further away than the rest: one wants to know it wherever one looks). The further away one looks from, the wider that is.
static func away(g: Node3D, f: Foe) -> float: return Vector2(f.at.x - g.look.x, (f.at.z - g.look.z) * 1.25).length() / maxf(g.zoom * 0.62, 6.0)
## He says it, if there is room for him.
static func say(g: Node3D, f: Foe, what: String) -> void:
	if g.quiet or g.sfx.quiet or f == null: return
	if g.night_t < at - 1.0: night()
	var n := name_of(f, what); if n == "": return
	var t := Time.get_ticks_msec(); var crowd: bool = f.trick != "" and f.court.has("key") and Kings.crowd(f.court.key); var great: bool = f.trick != "" and f.court.has("key") and Kings.ALL.get(f.court.key, {}).get("great", false)
	if great and what in ["enter", "die"]: return
	if f.hidden and not what in ["enter", "die"]: return          # nobody sees him: his voice must not tell where he is
	var nr := 0; if what == "enter": nr = met.get(f.kind, 0); met[f.kind] = nr + 1
	if crowd and what in ["enter", "hurt"]: return
	if what == "enter" and nr > 0 and nr % 12 and f.tag != "boss": return          # the first of a kind is heard, then one of a dozen
	if what == "enter" and g.sfx.hush_till > t and later.size() < 5: later.append([g.sfx.hush_till, f, what]); return          # after the horn, after the drum of a great one: not into it
	speak(g, f, what, n, t, nr)
static func speak(g: Node3D, f: Foe, what: String, n: String, t: int, nr: int) -> void:
	var how: Array = HOW[what]; var id := f.get_instance_id(); var far := away(g, f)
	if what in ["taunt", "strike"] and t - spoke.get(id, -99999) < (AGAIN if what == "taunt" else TWICE): return
	var big: bool = f.size >= 1.5; var worth: float = (0.8 + f.size + (0.5 if f.casts else 0.0) + (1.5 if f.tag == "boss" else 0.0) + (1.6 if what == "enter" and nr == 0 else 0.0)) * {"enter": 1.2, "taunt": 0.55, "hurt": 1.0, "strike": 0.95, "die": 1.3}[what] * clampf(1.15 - 0.5 * far, 0.25, 1.0)
	if what == "taunt" and far > 1.0 or what == "hurt" and far > 1.25 and not big: return
	var free: bool = t - last.get(n, -99999) >= how[1] and t - last.get(what, -99999) >= (how[2] if not big or what == "taunt" else how[2] / 2)
	var db: float = how[0] - FAR * clampf(far, 0.0, 0.5 if what == "enter" else 1.5) + clampf((Daylight.PLAY - g.zoom) * 0.12, -4.0, 3.0) - (2.0 if what == "enter" and nr > 0 else 0.0) + luck.randf_range(-1.2, 0.6)
	if free and g.sfx.voice(n, db, pitch_of(f) * luck.randf_range(0.95, 1.05), worth): last[n] = t; last[what] = t; spoke[id] = t; return
	if what == "die": falls(g, f, db)
## Too many at once: then one hears only that something fell.
static func falls(g: Node3D, f: Foe, db: float) -> void:
	match KIN.get(f.kind, [""])[0]:
		"iron": g.sfx.play("hit_iron", db - 9.0, 0.7)
		"bones": g.sfx.play("hit_bone", db - 9.0, 0.8)
		"wraith", "shade", "raft": pass
		_: g.sfx.play("die", db - 5.0, 1.25 - f.d.size * 0.3)

## What a missile strikes: hide, iron, bones, wood, or the water he swims in. Armor that still holds has rung already (Traits.clang).
static func stuff(f: Foe) -> String: return "iron" if f.armored and f.bare_for <= 0.0 else SKIN.get(f.kind, "water" if f.wet else "flesh")
static func struck(g: Node3D, f: Foe, db: float, pitch := 1.0) -> void:
	if g.quiet or g.sfx.quiet: return
	var m := stuff(f); if m != "iron": g.sfx.play("hit_" + m, db - 1.0, pitch)

## A few times a second, from Game.step: how large the crowd is that one looks at, and who of them mutters next.
static func step(g: Node3D) -> void:
	if g.sfx.quiet or Engine.time_scale < 0.01: return          # (the menu is open)
	if many > 0.0: g.sfx.crowd(many)
	var t := Time.get_ticks_msec(); if t < look_at: return
	look_at = t + 250; if g.night_t < at - 1.0: night()
	at = g.night_t
	while later and t >= later[0][0]:
		var x: Array = later.pop_front(); if is_instance_valid(x[1]) and not x[1].dead: speak(g, x[1], x[2], name_of(x[1], x[2]), t, 0)
	var near := 0.0; var best: Foe = null; var most := 0.0; var chat := t >= chat_at; var l: Array = g.foes; var x0: float = g.look.x; var z0: float = g.look.z; var wide := maxf(g.zoom * 0.62, 6.0)
	for f: Foe in l:
		if not f.seen or f.hidden: continue
		var p := f.at; var k := 1.0 - (absf(p.x - x0) + absf(p.z - z0)) * 0.75 / wide; if k <= 0.0: continue
		near += k * (0.6 + 0.5 * f.size) if not f.air else 0.0
		if chat and f.frozen <= 0.0 and not f.at_gate: var w := k * (0.6 + 0.4 * f.size + (0.4 if f.casts else 0.0)) * luck.randf_range(0.3, 1.0); if w > most: most = w; best = f
	many = move_toward(many, smoothstep(5.0, 55.0, near), 0.08)
	if best: chat_at = t + int(luck.randf_range(650.0, 1500.0) * lerpf(2.2, 1.0, many)); say(g, best, "taunt")
static func night() -> void: last.clear(); spoke.clear(); met.clear(); later.clear(); at = 0.0; many = 0.0; look_at = 0; chat_at = Time.get_ticks_msec() + 1500
