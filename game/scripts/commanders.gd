class_name Commanders
## Who leads: his towers and his own tree of skills. A run keeps its commander (Run.commander); the skills are bought by day with what the stores hold and last until the run ends.
## tree: three branches of four, each skill needs the one before it. The last of a branch is its great one. from = the first day it can be bought.
## does, for towers (as in Data.DECREES: who, tier, high; dmg, wait, range, splash, slow, vs, can): Tower.laws. For the rest: Run.skill(name) gives the number.
const ALL := {
	"marshal": {"name": "The White-Blue Marshal", "short": "The Marshal", "say": "Order. Light. Stone.", "color": Color("9cc8ff"), "colors": ["white", "blue"], "unit": "marshal",
		"towers": ["archer", "pikes", "mangonel", "spear_thrower", "little_trebuchet", "ballista", "frost", "knight", "boiling_oil", "drill_ring", "trebuchet", "spire", "cannon", "bastion", "cathedral", "colossus"],
		"tree": {
			"order": {"name": "Order", "skills": [
				{"id": "ranks", "name": "Close Ranks", "text": "Towers side by side: +12% damage", "cost": {"gold": 90, "wood": 20}, "does": {"beside": 1.12}},
				{"id": "drill", "name": "Drill", "text": "Militia towers: +25% damage", "cost": {"gold": 140, "wood": 40}, "does": {"tier": 1, "dmg": 1.25}},
				{"id": "banner", "name": "One Banner", "text": "Every 4 towers: all +5% damage", "cost": {"gold": 260, "wood": 60, "stone": 40}, "does": {"many": 0.05}},
				{"id": "legion", "name": "The Legion", "text": "Militia and Guard: 25% faster", "cost": {"gold": 480, "wood": 90, "stone": 90}, "does": {"tier": 2, "wait": 0.75}}]},
			"light": {"name": "Light", "skills": [
				{"id": "vigil", "name": "Vigil", "text": "Castle spots stealth within 6 hexagons", "cost": {"gold": 80, "mana": 25}, "does": {"vigil": 6}},
				{"id": "wall", "name": "Blessed Arrows", "text": "Castle archers: 3x damage", "cost": {"gold": 130, "mana": 45}, "does": {"bow": 3.0}},
				{"id": "dawnstar", "name": "Dawnstar", "text": "+50% damage to flyers, stealthed", "cost": {"gold": 240, "mana": 80}, "does": {"vs": {"air": 1.5, "stealth": 1.5}}},
				{"id": "angel", "name": "Angel of Dawn", "text": "An angel fights at night", "cost": {"gold": 450, "mana": 150}, "does": {"angel": 1}}]},
			"realm": {"name": "Realm", "skills": [
				{"id": "menders", "name": "Menders", "text": "Castle: +4 health a dawn", "cost": {"gold": 80, "stone": 30}, "does": {"mend": 4}},
				{"id": "toll", "name": "Road Toll", "text": "+20 gold a dawn for each gate", "cost": {"gold": 120, "stone": 50}, "does": {"toll": 20}},
				{"id": "sanctuary", "name": "Sanctuary", "text": "First 4 leaks a night: no harm", "cost": {"gold": 250, "stone": 110}, "does": {"sanctuary": 4}},
				{"id": "peace", "name": "King's Peace", "text": "Enemies near the castle: 25% slower", "cost": {"gold": 450, "stone": 180, "mana": 40}, "does": {"peace": 0.75}}]}}},
	"thane": {"name": "The Red Thane", "short": "The Thane", "say": "Fire. Iron. Gold.", "color": Color("ff7a42"), "colors": ["red"], "unit": "thane",
		"towers": ["axes", "kettle", "mangonel", "hammer", "rockets", "ballista", "magma", "cannon", "trebuchet", "volcano", "dragon"],
		"tree": {
			"fire": {"name": "Fire", "skills": [
				{"id": "tinder", "name": "Tinder", "text": "Burning: +40% damage", "cost": {"gold": 80, "wood": 35}, "does": {"burn_dmg": 1.4}},
				{"id": "spread", "name": "Wildfire", "text": "Slain while burning: fire spreads", "cost": {"gold": 150, "wood": 60}, "does": {"spread": 1.6}},
				{"id": "blast", "name": "Big Bang", "text": "Splash towers: wider, +20% damage", "cost": {"gold": 240, "wood": 80, "mana": 30}, "does": {"who": ["mangonel", "rockets", "trebuchet", "volcano"], "splash": 0.4, "dmg": 1.2}},
				{"id": "wyrm", "name": "The Old Wyrm", "text": "A red dragon burns a road each night", "cost": {"gold": 460, "wood": 100, "mana": 120}, "does": {"wyrm": 1}}]},
			"forge": {"name": "Forge", "skills": [
				{"id": "anvil", "name": "Good Steel", "text": "All towers: +10% damage", "cost": {"gold": 110, "stone": 30}, "does": {"dmg": 1.1}},
				{"id": "forgeworks", "name": "Forgeworks", "text": "Upgrades: 25% less gold", "cost": {"gold": 130, "stone": 60}, "does": {"up_gold": 0.75}},
				{"id": "breakers", "name": "Armor Breakers", "text": "+50% damage to armored", "cost": {"gold": 250, "stone": 100}, "does": {"vs": {"armor": 1.5}}},
				{"id": "overheat", "name": "Overheat", "text": "All towers: 20% faster", "cost": {"gold": 500, "stone": 180, "mana": 40}, "does": {"wait": 0.8}}]},
			"greed": {"name": "Greed", "skills": [
				{"id": "loot", "name": "Plunder", "text": "+1 gold for each enemy slain", "cost": {"gold": 90, "stone": 20}, "does": {"bounty": 1}},
				{"id": "scrap", "name": "Scrap", "text": "Take down: 90% back", "cost": {"gold": 100, "wood": 30}, "does": {"scrap": 0.9}},
				{"id": "oath", "name": "Blood Oath", "text": "Castle below half: towers +30% damage", "cost": {"gold": 230, "stone": 60, "wood": 60}, "does": {"oath": 1.3}},
				{"id": "hoard", "name": "Dragon Hoard", "text": "Every 100 gold kept: +2% damage, 30% at most", "cost": {"gold": 420, "stone": 120, "wood": 80}, "does": {"hoard": 0.02}}]}}}}
const ORDER := ["marshal", "thane"]
static var now := "marshal"          ## who leads in this scene (Game._ready)
static var picked := "marshal"       ## whom the title has chosen for the next one
static var lent: Array = []          ## towers a neutral site opens for him as long as he holds it (Sites.look)
static func towers() -> Array: return Data.TOWER_IDS.filter(func(id): return id in ALL[now].towers or id in lent)
static func has(id: String) -> bool: return ALL.has(id)
static func skills(id: String) -> Array:
	var o := []; for b: String in ALL[id].tree: o.append_array(ALL[id].tree[b].skills)
	return o
static var rows := {}          ## commander -> {skill: its row}: asked for at every blow (Deeds.fervor)
static func skill(id: String, what: String) -> Dictionary:
	if not rows.has(id): rows[id] = {}; for s: Dictionary in skills(id): rows[id][s.id] = s
	return rows[id].get(what, {})
## The skill that has to be there first, "" for the first of a branch.
static func before(id: String, what: String) -> String:
	for b: Dictionary in ALL[id].tree.values(): for i in b.skills.size(): if b.skills[i].id == what: return b.skills[i - 1].id if i else ""
	return ""
