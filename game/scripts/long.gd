class_name Long
extends RefCounted
## THE LONG RUN: fifty nights in five chapters of ten. Every chapter belongs to one host of the enemy with kinds, nights and twists of its own. On its ninth night a boss comes, whom the seed has drawn; on the morning after he is slain an ally joins. The great foe is night fifty.
## Only what differs from the run of twelve nights stands here (Data.RUN); run.gd asks. The Horde comes first, the seed deals three of the four middle hosts, and in the last chapter all of them come, also the one that stayed away.
const LEVEL := "long"          ## in every save, in what the title asks for, and in the names of its files
const LONG := 10               ## nights of a chapter
const NIGHTS := 50
const RULES := {
	"nights": NIGHTS,
	"allies": [9, 19, 29, 39],          ## at the earliest: only when the boss of that night is slain (Run.ally_due)
	"land": [2, 4, 6, 8, 12, 15, 18, 22, 25, 28, 32, 35, 38, 42, 45],          ## new land in the morning after these nights: fewer pieces as the days get richer. Never on the morning of an ally
	"decrees": [2, 6, 11, 14, 18, 24, 28, 34, 38, 44],          ## the days of a decree, never one with land or an ally
	"fronts": [4, 7, 10],      ## with so many pieces laid (nights 12, 22, 32) all three cards are forks, as long as there are not two, three, four gates yet: each chapter fights on a front of its own
	"road": 230,               ## a gate further than so many steps from the castle takes no more land, as long as there is another
	"workers": [4, 4, 5, 5, 5, 6, 6, 6, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 10],
	"farms": [5, 7, 9, 11, 13],                   ## at most, chapter by chapter: or the tenth would still pay for itself with forty days to go, and nobody would build anything else
	"levels_from": [0, 10, 20, 30, 40],           ## level 5 from day 11 on, 6 from day 21, 7, 8: gold and stone have a use to the last day
	"rank_from": {4: 20},      ## Legends come late: from day 21 on
	"ranks": [{}, {}, {"gold": 100, "wood": 30, "stone": 40}, {"gold": 320, "wood": 70, "stone": 130, "mana": 35}, {"gold": 1300, "wood": 200, "stone": 380, "mana": 130}],
	"goods": [0.0, 0.0, 0.5, 1.0, 1.5, 0.0, 0.0, 0.0, 0.0],          ## from level 5 on a step costs gold and mortar, no wood and no mana: wood is short to the last day and is for new towers
	"mortar": [0, 0, 5, 10, 20, 10, 15, 20, 25],          ## stone for every hexagon it stands on: else stone piles up by the thousand
	"king_mend": 25,           ## of the castle, on the morning after a king
	"bow": 0.5,
	"twists": 7,
	"endless": 1.05,
	"window": [28.0, 52.0], "full": 12,          ## seconds between the first and the last at the castle: at its longest from this night on
	"longest": 125.0,          ## a little shorter than in twelve nights: there are fifty of them
	"dash": 9.0,               ## where nobody sees them they run faster: the roads get twice as long
	"champions": {8: 1, 11: 2, 26: 3, 41: 4},
	"fade": {"goblin": 0.03}}
## THE HEALTH OF ALL ENEMIES OF A NIGHT TOGETHER (one gate). The first ten one by one, close to those of twelve nights but for the king; then the nights that end a chapter, and between them it rises evenly, times PRESS.
## The later chapters are to be harder by who comes and by what the night does, not by thicker enemies: so this rises slowly.
const FIRST_TEN := [1300, 2400, 4000, 9000, 16000, 19000, 28000, 34000, 33000, 43000]
const ENDS := {10: 52000.0, 20: 110000.0, 30: 187000.0, 40: 290000.0, 50: 410000.0}
const PRESS := [0.80, 0.86, 0.94, 0.90, 1.0, 0.94, 1.06, 0.98, 1.10, 1.12]          ## a chapter begins easier than the last one ended: there is room to build what the new ally brings
const TOUGH_TEN := [1.0, 1.15, 1.35, 1.6, 1.9, 2.1, 2.4, 2.7, 3.0, 3.3]
const TOUGH_MORE := 0.25                      ## each night after the tenth
static var _rules := {}
static func rules() -> Dictionary:
	if _rules: return _rules
	var o: Dictionary = Data.RUN.merged(RULES, true); var b := []; var t := []
	for n in range(1, NIGHTS + 1):
		if n <= LONG: b.append(FIRST_TEN[n - 1]); t.append(TOUGH_TEN[n - 1]); continue
		var from: int = (n - 1) / LONG * LONG; b.append(roundi(lerpf(ENDS[from], ENDS[from + LONG], (n - from) / float(LONG)) * PRESS[n - from - 1])); t.append(TOUGH_TEN[-1] + TOUGH_MORE * (n - LONG))
	o.budget = b; o.tough = t; _rules = o; return o

# ------------------------------------------------------------------ the hosts
## say = its name; idea = what the player needs, in a few words; brings = on which night of its chapter a kind comes for the first time; moods = its nights: its own (MOODS) and some of Data.MOODS; twists = of Data.TWISTS and TWISTS.
const HOSTS := {
	"horde": {"say": "The Horde", "idea": "Crowds, first flyers", "brings": {}, "moods": ["horde", "column", "waves", "trickle", "hunt", "trolls", "harpies"], "twists": ["pack", "purse", "haste"]},
	"iron": {"say": "The Iron March", "idea": "Break their armor", "brings": {"ironclad": 1, "shaman": 2, "juggernaut": 4}, "moods": ["march", "vanguard", "drums", "rams", "ironclads", "bulwark"], "twists": ["shields", "healers", "giants", "purse", "haste"]},
	"wings": {"say": "The Wings", "idea": "Strike them in the air", "brings": {"wyvern": 2}, "also": ["harpy"], "moods": ["flock", "talons", "raid", "wyverns", "harpies", "skyfall"], "twists": ["haste", "swarm", "fog", "purse", "pack"]},
	"graves": {"say": "The Graves", "idea": "Fell the raisers first", "brings": {"necromancer": 1, "lich": 3}, "moods": ["risen", "procession", "wake", "graves", "dead", "pyre"], "twists": ["rise", "fog", "swarm", "champions", "purse"]},
	"hidden": {"say": "The Hidden", "idea": "See them early", "brings": {"sneak": 1, "shade": 3}, "moods": ["cutpurses", "ambush", "nightride", "thieves", "whisper", "decoy"], "twists": ["fog", "haste", "pack", "swarm", "purse"]},
	"all": {"say": "All Hosts", "idea": "Be ready for everything", "brings": {}, "moods": ["siege", "eclipse", "legion", "doom", "flood", "crossfire"], "twists": ["shields", "rise", "champions", "giants", "healers", "haste", "fog"]}}
const MIDDLE := ["iron", "wings", "graves", "hidden"]
## Nights only the long run has, as rows of Data.MOODS.
const MOODS := {
	"march": {"say": "One long iron column", "crowd": 85, "share": {"ironclad": 0.4, "orc": 0.45, "shaman": 0.05}, "knock": 1, "gap": 0.9},
	"vanguard": {"say": "Iron in front, riders behind", "crowd": 85, "share": {"ironclad": 0.45, "wolf_rider": 0.4, "orc": 0.15}, "knock": 3, "gap": 0.8},
	"drums": {"say": "Shamans in every rank", "crowd": 80, "share": {"shaman": 0.12, "orc": 0.5, "ironclad": 0.3, "goblin": 0.08}, "knock": 3, "gap": 0.85},
	"rams": {"say": "Juggernauts", "crowd": 45, "share": {"juggernaut": 0.45, "ironclad": 0.25, "orc": 0.3}, "knock": 2, "gap": 1.0},
	"bulwark": {"say": "Iron at every gate", "crowd": 90, "share": {"ironclad": 0.4, "orc": 0.3, "goblin": 0.2, "juggernaut": 0.1}, "knock": 4, "gap": 0.8, "all": true},
	"flock": {"say": "One great flock", "crowd": 120, "share": {"harpy": 0.65, "goblin": 0.35}, "knock": 2, "gap": 0.6},
	"talons": {"say": "Wyverns lead, riders follow", "crowd": 65, "share": {"wyvern": 0.45, "wolf_rider": 0.4, "harpy": 0.15}, "knock": 3, "gap": 0.9},
	"raid": {"say": "Air and road at once", "crowd": 100, "share": {"harpy": 0.4, "orc": 0.45, "wyvern": 0.15}, "knock": 2, "gap": 0.8, "all": true},
	"skyfall": {"say": "Wyverns, wave after wave", "late": 5, "crowd": 45, "share": {"wyvern": 0.7, "troll": 0.15, "orc": 0.15}, "knock": 5, "gap": 1.0},
	"risen": {"say": "What falls stands up", "crowd": 110, "share": {"necromancer": 0.18, "goblin": 0.5, "orc": 0.32}, "knock": 4, "gap": 0.85},
	"procession": {"say": "Liches, slow and many", "crowd": 40, "share": {"lich": 0.6, "necromancer": 0.12, "orc": 0.28}, "knock": 2, "gap": 1.1},
	"wake": {"say": "Trolls for the dead", "crowd": 50, "share": {"troll": 0.45, "lich": 0.2, "necromancer": 0.1, "goblin": 0.25}, "knock": 3, "gap": 1.0},
	"pyre": {"say": "Raisers at every gate", "crowd": 90, "share": {"necromancer": 0.2, "wolf_rider": 0.35, "orc": 0.45}, "knock": 3, "gap": 0.8, "all": true},
	"cutpurses": {"say": "Sneaks, a crowd of them", "crowd": 120, "share": {"sneak": 0.65, "goblin": 0.35}, "knock": 3, "gap": 0.7},
	"ambush": {"say": "Nobody to be seen", "crowd": 75, "share": {"shade": 0.5, "sneak": 0.5}, "knock": 4, "gap": 0.9},
	"nightride": {"say": "Riders and shades: fast", "crowd": 85, "share": {"wolf_rider": 0.5, "shade": 0.35, "sneak": 0.15}, "knock": 4, "gap": 0.8},
	"whisper": {"say": "A few at a time, unseen", "crowd": 90, "share": {"sneak": 0.4, "shade": 0.25, "orc": 0.35}, "knock": 6, "gap": 1.2},
	"decoy": {"say": "Trolls in front, thieves behind", "crowd": 70, "share": {"troll": 0.45, "sneak": 0.35, "shade": 0.2}, "knock": 3, "gap": 0.9},
	"siege": {"say": "The big ones, all together", "crowd": 45, "share": {"juggernaut": 0.3, "troll": 0.3, "wyvern": 0.2, "lich": 0.2}, "knock": 3, "gap": 1.0},
	"eclipse": {"say": "Shades below, wings above", "crowd": 100, "share": {"shade": 0.35, "harpy": 0.3, "sneak": 0.2, "wyvern": 0.15}, "knock": 4, "gap": 0.8},
	"legion": {"say": "Every rank of evil", "crowd": 95, "share": {"ironclad": 0.3, "orc": 0.25, "shaman": 0.07, "necromancer": 0.1, "wyvern": 0.28}, "knock": 3, "gap": 0.8, "all": true},
	"doom": {"say": "Liches behind iron", "crowd": 55, "share": {"lich": 0.35, "juggernaut": 0.25, "ironclad": 0.4}, "knock": 3, "gap": 0.9},
	"flood": {"say": "More than you can count", "crowd": 150, "share": {"goblin": 0.35, "harpy": 0.25, "wolf_rider": 0.25, "sneak": 0.15}, "knock": 3, "gap": 0.6, "all": true},
	"crossfire": {"say": "Thieves, riders, wings", "crowd": 100, "share": {"wolf_rider": 0.3, "harpy": 0.3, "shade": 0.2, "ironclad": 0.2}, "knock": 5, "gap": 0.9}}
## Twists only the long run has, as rows of Data.TWISTS. crowd = so many times as many (whoever there is less of has more health each); adds = these come along; champions = so many more of them.
const TWISTS := {
	"swarm": {"say": "Many more, but weaker", "crowd": 1.5, "tough": 0.6},
	"giants": {"say": "Fewer, but huge", "crowd": 0.5, "size": 1.22, "cost": 0.95},
	"healers": {"say": "A shaman in every group", "adds": {"shaman": 0.08}, "cost": 0.9},
	"champions": {"say": "Three more ogre champions", "champions": 3}}

# ------------------------------------------------------------------ the bosses
## Four mini bosses and at the end one of three great foes, dealt by the seed (Kings.ALL). They do not belong to a host: who walks with a boss is the court of the host whose chapter it is, as a row of Data.BOSSES.
const BOSS_NIGHTS := [9, 19, 29, 39]          ## the first night each of them comes; one who got through comes again the next night, until he is slain (Run.king_key)
const HARDY := [0.5, 0.85, 1.0, 1.0, 1.0]          ## a boss has so much of his part, by chapter: the first one is to be slain by a fair player on his first or second night
const BLOW := [0.7, 0.85, 1.0, 1.0, 1.0]          ## and strikes the castle with so much of his blow;
const AGAIN := 0.6             ## who comes again, with so much of that: one boss is not to end a run by coming three times
const THINNER := 0.85          ## and his second court is smaller: the night after was not made for a boss
const COURTS := {
	"horde": {"share": {"troll": 0.15, "orc": 0.5, "goblin": 0.35, "harpy": 0.07}, "knock": 3, "gap": 0.8, "all": true},
	"iron": {"share": {"ironclad": 0.4, "orc": 0.3, "juggernaut": 0.2, "shaman": 0.06}, "knock": 3, "gap": 0.85, "all": true},
	"wings": {"share": {"harpy": 0.25, "wyvern": 0.2, "orc": 0.35, "wolf_rider": 0.2}, "knock": 3, "gap": 0.9, "all": true},
	"graves": {"share": {"lich": 0.2, "necromancer": 0.12, "troll": 0.15, "orc": 0.35, "goblin": 0.18}, "knock": 4, "gap": 0.75, "all": true},
	"hidden": {"share": {"sneak": 0.3, "shade": 0.25, "orc": 0.3, "wolf_rider": 0.15}, "knock": 4, "gap": 0.8, "all": true},
	"all": {"share": {"ironclad": 0.2, "wyvern": 0.2, "shade": 0.15, "juggernaut": 0.15, "orc": 0.3}, "knock": 4, "gap": 0.8, "all": true}}
## [four of the nine, one of the three]: the same seed, the same bosses in the same order. A stream of its own: nothing else of the run changes when another one is added.
static func draw(seed_: int) -> Array:
	var r := RandomNumberGenerator.new(); r.seed = hash([seed_, 83]); var o: Array = Run.shuffled(Kings.ALL.keys().filter(func(k): return not Kings.ALL[k].get("great", false)), r)
	if "rat_king" in o.slice(0, 4) and "twin_ogres" in o.slice(0, 4): o.erase("twin_ogres" if o.find("twin_ogres") > o.find("rat_king") else "rat_king")          # both ask for blows that strike many: never in one run
	o = o.slice(0, 4)
	return o + [Run.shuffled(Kings.ALL.keys().filter(func(k): return Kings.ALL[k].get("great", false)), r)[0]]
## The night of this boss as a row of Data.BOSSES: part = his share of its health (all of them together), how = what he can, good = what helps.
static func row(key: String, court: String) -> Dictionary:
	var K: Dictionary = Kings.ALL[key]; var o: Dictionary = COURTS[court].merged(K); o.key = key; if K.has("crowd"): o.crowd_gap = K.crowd; o.erase("crowd")
	o.how = Kings.can(key); o.say = K.name; o.boss = [K.kind, K.get("many", 1), 1.0]
	if "air" in Data.traits(K.kind) and court == "wings": o.share = COURTS.horde.share          # he and his whole court in the air would ask for nothing but archers
	return o
static func king(name_: String) -> Dictionary:
	for k: Dictionary in Kings.ALL.values(): if k.name == name_: return k
	return {}

# ------------------------------------------------------------------ the seed deals
static func chapter(n: int) -> int: return (n - 1) / LONG          ## of night n: 0 is the first
## The hosts of this run in the order they come, the missing one last.
static func deal(seed_: int) -> Array: var r := RandomNumberGenerator.new(); r.seed = hash([seed_, 71]); return ["horde"] + Run.shuffled(MIDDLE.duplicate(), r)
## The host a kind belongs to, 0 = the Horde: its place in the order of this run. Each host comes by a front of its own (Grow.front_of), as long as there are enough of them.
static func host_of(hosts: Array, k: String) -> int:
	for i in range(1, hosts.size()): if HOSTS[hosts[i]].brings.has(k) or HOSTS[hosts[i]].get("also", []).has(k): return i
	return 0
## By which of these gates (their fronts) each of these kinds comes: a host by its own, the Horde by all where no host of tonight walks. {} = no difference.
static func roads(hosts: Array, kinds: Array, fronts: Array) -> Dictionary:
	if fronts.size() < 2: return {}
	var o := {}; var taken := []
	for k: String in kinds: var h := host_of(hosts, k); if h > 0: var i := fronts.find(h % fronts.size()); if i >= 0: o[k] = [i]; taken.append(i)
	var free := range(fronts.size()).filter(func(i): return not i in taken); if free.is_empty() or taken.is_empty(): return o
	for k: String in kinds: if not o.has(k): o[k] = free
	return o
static func host(hosts: Array, n: int) -> String: var c := chapter(n); return hosts[c] if c < 4 else "all"
## The first night of each kind in this run (instead of Data.RUN.first).
static func firsts(hosts: Array) -> Dictionary:
	var o := {}; for k: String in Data.RUN.first: o[k] = 99
	for k: String in ["goblin", "orc", "wolf_rider", "harpy", "troll", "champion", "newtling", "orc_raft", "river_troll"]: o[k] = Data.RUN.first[k]
	for i in hosts.size(): for k: String in HOSTS[hosts[i]].brings: o[k] = mini(o[k], i * LONG + (HOSTS[hosts[i]].brings[k] if i < 4 else 1))          # whoever stayed away comes with all others in the end, at once
	return o
## The nights this chapter is made of: name -> row, "from" as in Data.MOODS. A night that needs somebody who is not there yet waits for him.
static func moods(hosts: Array, first: Dictionary, n: int) -> Dictionary:
	var o := {}; var c := chapter(n); var l: Array = HOSTS[host(hosts, n)].moods.duplicate(); if c >= 4: l += HOSTS[hosts[4]].moods.slice(0, 3)
	for k: String in l:
		var q: Dictionary = (MOODS.get(k, {}) if MOODS.has(k) else Data.MOODS[k]).duplicate(); var top := ""; for x: String in q.share: if top == "" or q.share[x] > q.share[top]: top = x
		q.from = maxi(q.get("from", 1) if c == 0 else 1, first[top] if first[top] < 99 else 1); if q.has("late"): q.from = maxi(q.from, c * LONG + q.late)
		o[k] = q
	return o
## A host begins a chapter with its scouts: on the first nights only so much of its share comes, the Horde fills up. Nobody is to fall in one night to something he had no day to build against.
const SCOUTS := [0.35, 0.55, 0.8]
const SKY_MOST := 0.45          ## no more of a night than this flies: they pass by everything that guards the road, and in five runs of a fair player they did three fifths of all damage to the castle
static func scouts(hosts: Array, n: int, share: Dictionary) -> Dictionary: return grounded(begun(hosts, n, share)) if chapter(n) > 0 else share
static func grounded(share: Dictionary) -> Dictionary:
	var up := 0.0; var all := 0.0; for x: String in share: all += share[x]; if "air" in Data.traits(x): up += share[x]
	if up <= all * SKY_MOST: return share
	var o := share.duplicate(); var less := all * SKY_MOST / up; for x: String in share: if "air" in Data.traits(x): o[x] = share[x] * less
	o["orc"] = o.get("orc", 0.0) + up * (1.0 - less); return o
static func begun(hosts: Array, n: int, share: Dictionary) -> Dictionary:
	var c := chapter(n); var k := (n - 1) % LONG; if c == 0 or c >= 4 or k >= SCOUTS.size(): return share
	var o := {}; var gone := 0.0
	for x: String in share: var a: float = share[x] * (SCOUTS[k] if host_of(hosts, x) == c else 1.0); o[x] = a; gone += share[x] - a
	o["orc"] = o.get("orc", 0.0) + gone * 0.6; if o.size() < 5 or o.has("wolf_rider"): o["wolf_rider"] = o.get("wolf_rider", 0.0) + gone * 0.4
	return o
static func mood(k: String) -> Dictionary: return MOODS.get(k, Data.MOODS.get(k, {}))
## On which nights of a chapter something is special: the third, the fifth and then every one but the king's.
const TWISTED := [3, 5, 7, 8, 10]
static func twist(hosts: Array, seed_: int, n: int) -> String:
	var c := chapter(n); var k := n - c * LONG; if not k in TWISTED or c == 0 and k < RULES.twists: return ""
	var r := RandomNumberGenerator.new(); r.seed = hash([seed_, 9, c]); var l := Run.shuffled(HOSTS[host(hosts, n)].twists.duplicate(), r); return l[TWISTED.find(k) % l.size()]
static func twist_row(k: String) -> Dictionary: return Data.TWISTS.get(k, TWISTS.get(k, {}))

## What the banner tells: which chapter, what it wants, when there is new land, and which king waits.
static func still(run: Run, day: int, night: bool) -> String:
	var n := day + 1; var h: Dictionary = HOSTS[host(run.hosts, n)]; var k := run.next_king(n); var l: Array = RULES.land.filter(func(x): return x >= n)
	var soon := "\nNext: %s. %s" % [HOSTS[host(run.hosts, n + 3)].say, HOSTS[host(run.hosts, n + 3)].idea] if chapter(n + 3) != chapter(n) and n + 3 <= NIGHTS else ""
	return "Chapter %d: %s\n%s\n%s" % [chapter(n) + 1, h.say, ("%s tonight\n%s" % [run.king_of(k).name, run.king_of(k).how] if k == n else "%s: night %d\n%s" % [run.king_of(k).name, k, run.king_of(k).how] if k - n < 3 else "%s: night %d" % ["The great foe" if k == NIGHTS else "A boss", k]), ("New land after night %d" % l[0] if l else "No more new land") if not night else "%d more nights" % (NIGHTS - n) if n < NIGHTS else "Last night"] + soon
## The first morning of a chapter: [its number and name, what it wants], [] on all others.
static func opening(run: Run, day: int) -> Array:
	if day % LONG or day >= NIGHTS or run.endless: return []
	var h: Dictionary = HOSTS[host(run.hosts, day + 1)]; return ["Chapter %d: %s" % [chapter(day + 1) + 1, h.say], h.idea]
