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
	"land": [5, 10, 15, 20, 25, 30, 35, 40, 45],          ## new land in the morning after these nights: every fifth (owner, 26 December 2026; before that fifteen pieces, every second morning at first). Never on the morning of an ally
	"decrees": [2, 5, 12, 15, 18, 24, 28, 34, 38, 44],          ## the days of a decree, never one with land or an ally
	"dawn_more": {"gold": 6},  ## each dawn brings so much more for every night that was held (up to DAWN_TO): two less than in twelve nights, for the home and the lands have more wheat here (Goods.want)
	"road": 230,               ## a gate further than so many steps from the castle takes no more land, as long as there is another
	"workers": [4, 4, 5, 5, 5, 6, 6, 6, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 10],
	"farms": [5, 5, 6, 6, 7],                     ## at most, chapter by chapter: or the tenth would still pay for itself with forty days to go, and nobody would build anything else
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
const ENDS := {10: 52000.0, 20: 169000.0, 30: 277000.0, 40: 381000.0, 50: 590000.0}
const PRESS := [0.80, 0.86, 0.94, 0.90, 1.0, 0.94, 1.06, 0.98, 1.10, 1.12]          ## a chapter begins easier than the last one ended: there is room to build what the new ally brings
const TOUGH_TEN := [1.0, 1.15, 1.35, 1.6, 1.9, 2.1, 2.4, 2.7, 3.0, 3.3]
const TOUGH_MORE := 0.25                      ## each night after the tenth
static var _rules := {}          ## by the name of the set

# ------------------------------------------------------------------ the sets of numbers
## A run is begun with one of these and keeps it to its end (Run.numbers, saved with it); a run from before 26 December 2026 names none: "" = the nights, the gold and the farms it was begun with (version aaf91c1; tools/long.sh kept). So nobody's run grows harder overnight, and a new set is one row here. What a row leaves out is as the constants below say.
## normal: what a new run gets. fair: tried, and not for everybody: a careful player who upgrades little falls in it.
## sums: bonuses of the same sort on one tower add up (+30% and +20% are half of its own damage) instead of being multiplied. steps: the damage of levels 5 to 8, which only this run has (Data.LEVELS). swing: seconds a beam needs to turn to its next enemy. banner: One Banner gives no more than this. says: what a skill then says of itself.
## ends, crowded, most, hasty and the others: the nights and the gold, each instead of the constant of that name (ENDS, CROWDED, AT_MOST, HASTY ...). old: twists on fewer nights, fewer gates at once, and a night with several gates is stronger. late: such of them as change once more from night 20 on (of). troop: whoever leaves a night to one tower meets somebody it cannot strike (KNOWN). wet, trolls: the share that comes by water, and how many river trolls at most (Swim).
const SETS := {
	"": {"old": true, "ends": {10: 52000.0, 20: 110000.0, 30: 187000.0, 40: 290000.0, 50: 410000.0}, "hardy": [0.5, 0.85, 1.0, 1.0, 1.0], "farms": [5, 7, 9, 11, 13], "dawn_more": {"gold": 8}, "dawn_to": 999, "pay": 1.0,
		"hasty": 1.0, "crowded": 1.0, "most": 999, "march": 1.0, "own": 1.0, "sky": 0.45, "flock": 0.0, "road": 1.0, "wings": 1.0},
	"normal": {"ends": {10: 52000.0, 20: 165000.0, 30: 325000.0, 40: 480000.0, 50: 800000.0}, "crowded": 1.4, "late": {"crowded": 1.6, "most": 145, "hasty": 0.4}, "troop": true, "hold": 150},
	"fair": {"sums": true, "steps": {5: 3.1, 6: 3.4, 7: 3.7, 8: 4.0}, "swing": 0.9, "banner": 0.2, "says": {"banner": "Every 4 towers: all +5% damage, 20% at most"},
		"ends": {10: 52000.0, 20: 165000.0, 30: 350000.0, 40: 512000.0, 50: 840000.0}, "crowded": 1.4, "troop": true}}
const NEW := "normal"            ## the one a new run begins with
static var now := {}
static func use(name: String) -> void: now = SETS.get(name, SETS[NEW]); Tower.sums = now.get("sums", false); Tower.steps = now.get("steps", {}); Tower.swing = now.get("swing", 0.0)
## With which set this run goes on: a kept one with its own (none = ""), a new one with the one it was asked for, else with NEW, or with that of a trial (--numbers=fair).
static func numbers_of(how: Dictionary) -> String:
	if how.has("grow") or how.has("numbers"): return how.get("numbers", "")
	for a in OS.get_cmdline_user_args(): if a.begins_with("--numbers="): return a.get_slice("=", 1)
	return NEW

static func rules() -> Dictionary:
	var ends: Dictionary = now.get("ends", ENDS); if _rules.has(now): return _rules[now]
	var o: Dictionary = Data.RUN.merged(RULES, true); var b := []; var t := []
	for n in range(1, NIGHTS + 1):
		if n <= LONG: b.append(FIRST_TEN[n - 1]); t.append(TOUGH_TEN[n - 1]); continue
		b.append(purse(ends, n)); t.append(TOUGH_TEN[-1] + TOUGH_MORE * (n - LONG))
	for k: String in ["farms", "dawn_more", "all"]: if now.has(k): o[k] = now[k]
	o.budget = b; o.tough = t; _rules[now] = o; return o
## What a night after the tenth has for its host.
static func purse(ends: Dictionary, n: int) -> int: var from: int = (mini(n, NIGHTS) - 1) / LONG * LONG; return roundi(lerpf(ends[from], ends[from + LONG], (mini(n, NIGHTS) - from) / float(LONG)) * PRESS[mini(n, NIGHTS) - from - 1])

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
const HARDY := [0.5, 1.05, 1.25, 1.3, 1.25]          ## a boss has so much of his part, by chapter: the first one is to be slain by a fair player on his first or second night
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
	o += [Run.shuffled(Kings.ALL.keys().filter(func(k): return Kings.ALL[k].get("great", false)), r)[0]]
	var want: Array = told("bosses")
	for i in mini(want.size(), 5):
		if not Kings.ALL.has(want[i]) or Kings.ALL[want[i]].get("great", false) != (i == 4): continue
		var j := o.find(want[i]); if j >= 0: o[j] = o[i]          # he would have come on another night: the two change places
		o[i] = want[i]
	return o
## Words for tests and for the balance suite: --bosses=rat_king,,troll_king,,ash_wyrm (an empty place: as the seed has it; the fifth is the great foe) and --hosts=iron,wings (chapters two and three, the others follow as the seed has them).
static var words := {}
static func told(what: String) -> Array:
	if not words.has(what): words[what] = []; for a in OS.get_cmdline_user_args(): if a.begins_with("--%s=" % what): words[what] = Array(a.get_slice("=", 1).split(","))
	return words[what]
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
static func deal(seed_: int) -> Array:
	var r := RandomNumberGenerator.new(); r.seed = hash([seed_, 71]); var o := Run.shuffled(MIDDLE.duplicate(), r); var want: Array = told("hosts").filter(func(k): return k in MIDDLE)
	return ["horde"] + want + o.filter(func(k): return not k in want)
## The host a kind belongs to, 0 = the Horde: its place in the order of this run. (In a run from before 26 December 2026 that has more than one gate each host comes by a front of its own: Grow.front_of.)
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
## What a slain enemy leaves of his gold: the later hosts are many and tough, and would bury the castle in it. All of it until night ten, from night 18 on PAY: between those two nights the gold ran away from the enemies, and whoever stood on day 13 was never in danger again.
const PAY := 0.22
const DAWN_TO := 10              ## and the gift of the dawn grows only so many nights
static func pay(n: int) -> float: return lerpf(1.0, now.get("pay", PAY), clampf((n - LONG) / 8.0, 0.0, 1.0))
## By how many gates a wave comes at once, of so many there are.
static func gates_at_once(n: int, fronts: int) -> int: return (2 if fronts > 2 else 1) if n <= LONG or now.has("old") else mini(fronts, 2 if n <= 3 * LONG else 3)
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
const OWN := 1.8                ## and from the fourth night on so much more of the host's own kinds come
const SKY_MOST := 0.35          ## no more of a night than this flies: they pass by everything that guards the road, and in five runs of a fair player they did three fifths of all damage to the castle
## From the second chapter on the night presses by its order rather than by thicker enemies: its waves come closer together (HASTY), a few more of them (CROWDED, never more than R.all), and whoever flies comes spread out: a flock is a stream one can shoot at, not one blow (FLOCK = seconds from one to the next over all gates, twice that for a wyvern).
const HASTY := 0.45
const CROWDED := 1.1
const AT_MOST := 132             ## later nights: with those whom the raisers wake it stays near 150 on the land
const FLOCK := 0.6
## The hosts march: from night 25 on everybody is so much quicker than in the first chapter, a little more every night from the eleventh on. So they are under fire for a shorter time, and nobody has to be thicker.
const MARCH := 1.3
static func march(n: int) -> float: return lerpf(1.0, now.get("march", MARCH), clampf((n - LONG) / 15.0, 0.0, 1.0))
## Kings, champions and the troll with the purse are not hurried by it.
static func calm(kind: String, tag: String) -> bool: return tag != "" or kind == "champion"
## One tower did more than so much of a night: word of it gets round, and the night after the next one a troop comes along that it has no answer to. That is two days to build beside it (only in a set with "troop"). On other nights a host that was beaten sends a troop with the next ones.
const KNOWN := 0.5
const TROOPS := {"armor": "ironclad", "air": "harpy", "sight": "shade"}          ## what the tower cannot do: who comes
const SENT := {"iron": "ironclad", "wings": "harpy", "graves": "necromancer", "hidden": "shade"}
const TROOP := [0.2, 6, 24]      ## his share of the health of the night, so many at least and at most
static func guest(hosts: Array, n: int) -> String:
	var c := chapter(n); return SENT.get(hosts[1 + n % (c - 1)], "") if c >= 2 and c < 4 and (n - 1) % LONG >= SCOUTS.size() else ""
## A number of the set, or usual if it names none; what stands under "late" comes in by and by from night 20 to 30.
static func of(key: String, usual: float, n: int) -> float: var k: float = now.get(key, usual); return lerpf(k, now.get("late", {}).get(key, k), clampf((n - 2 * LONG) / 10.0, 0.0, 1.0))
static func slowly(n: int, k: float) -> float: return lerpf(1.0, k, clampf((n - LONG) / 10.0, 0.0, 1.0))
static func most(n: int, all: int) -> int: return roundi(lerpf(all, minf(all, of("most", AT_MOST, n)), clampf((n - LONG) / 10.0, 0.0, 1.0)))
static func apart(n: int, kind: String, gates: int) -> float: return now.get("flock", FLOCK) * gates * (2.0 if kind == "wyvern" else 1.0) if n > LONG and "air" in Data.traits(kind) else 0.0
## Whoever walks passes every tower of the road, whoever flies passes few: on nights without wings the host is so many times as strong, and less so the more of them fly.
const ROAD := 1.35
const WINGS := 0.7
static func heavy(n: int, share: Dictionary) -> float:
	var up := 0.0; var all := 0.001; for x: String in share: all += share[x]; if "air" in Data.traits(x): up += share[x]
	return slowly(n, lerpf(now.get("road", ROAD), now.get("wings", WINGS), clampf(up / all / SKY_MOST, 0.0, 1.0)))
static func scouts(hosts: Array, n: int, share: Dictionary) -> Dictionary: return grounded(begun(hosts, n, share)) if chapter(n) > 0 else share
static func grounded(share: Dictionary) -> Dictionary:
	var up := 0.0; var all := 0.0; for x: String in share: all += share[x]; if "air" in Data.traits(x): up += share[x]
	var sky: float = now.get("sky", SKY_MOST); if up <= all * sky: return share
	var o := share.duplicate(); var less := all * sky / up; for x: String in share: if "air" in Data.traits(x): o[x] = share[x] * less
	o["orc"] = o.get("orc", 0.0) + up * (1.0 - less); return o
static func begun(hosts: Array, n: int, share: Dictionary) -> Dictionary:
	var c := chapter(n); var k := (n - 1) % LONG; if c == 0 or c >= 4: return share
	if k < SCOUTS.size(): return _scouts(hosts, c, k, share)
	var more := share.duplicate(); for x: String in share: if host_of(hosts, x) == c: more[x] *= now.get("own", OWN)
	return more
static func _scouts(hosts: Array, c: int, k: int, share: Dictionary) -> Dictionary:
	var o := {}; var gone := 0.0
	for x: String in share: var a: float = share[x] * (SCOUTS[k] if host_of(hosts, x) == c else 1.0); o[x] = a; gone += share[x] - a
	o["orc"] = o.get("orc", 0.0) + gone * 0.6; if o.size() < 5 or o.has("wolf_rider"): o["wolf_rider"] = o.get("wolf_rider", 0.0) + gone * 0.4
	return o
static func mood(k: String) -> Dictionary: return MOODS.get(k, Data.MOODS.get(k, {}))
## On which nights of a chapter something is special: the third, the fifth and then every one but the king's.
const TWISTED := [3, 5, 7, 8, 10]
const TWISTED_LATE := [2, 3, 4, 5, 6, 7, 8, 10]          ## from the second chapter on: every one but the first and the king's
static func twist(hosts: Array, seed_: int, n: int) -> String:
	var c := chapter(n); var k := n - c * LONG; var on: Array = TWISTED if c == 0 or now.has("old") else TWISTED_LATE; if not k in on or c == 0 and k < RULES.twists: return ""
	var r := RandomNumberGenerator.new(); r.seed = hash([seed_, 9, c]); var l := Run.shuffled(HOSTS[host(hosts, n)].twists.duplicate(), r); return l[on.find(k) % l.size()]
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
