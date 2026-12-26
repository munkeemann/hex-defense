class_name Commanders
## Who leads: his towers and his own tree of skills. A run keeps its commander (Run.commander); the skills are bought by day with what the stores hold and last until the run ends.
## tree: three branches of four, each skill needs the one before it. The last of a branch is its great one. from = the first day it can be bought.
## does, for towers (as in Data.DECREES: who, tier, high; dmg, wait, range, splash, slow, vs, can): Tower.laws. For the rest: Run.skill(name) gives the number.
const ALL := {
	"marshal": {"name": "The White Marshal", "short": "The Marshal", "say": "Order. Light. Stone.", "color": Color("9cc8ff"), "colors": ["white"], "unit": "marshal",
		"towers": ["archer", "pikes", "mangonel", "spear_thrower", "little_trebuchet", "ballista", "knight", "boiling_oil", "drill_ring", "trebuchet", "twin_turrets", "cannon", "bastion", "cathedral", "colossus"],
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
				{"id": "toll", "name": "Road Toll", "text": "+20 gold a dawn for each gate", "cost": {"gold": 120, "stone": 30, "mana": 20}, "does": {"toll": 20}},
				{"id": "sanctuary", "name": "Sanctuary", "text": "First 4 leaks a night: no harm", "cost": {"gold": 250, "stone": 60, "mana": 50}, "does": {"sanctuary": 4}},
				{"id": "peace", "name": "King's Peace", "text": "Enemies near the castle: 25% slower", "cost": {"gold": 450, "stone": 110, "mana": 100}, "does": {"peace": 0.75}}]}}},
	"thane": {"name": "The Red Thane", "short": "The Thane", "say": "Fire. Iron. Gold.", "color": Color("ff7a42"), "colors": ["red"], "unit": "thane", "start": {"wood": 30},          # his towers eat wood: without it he sat on his gold
		"towers": ["axes", "kettle", "mangonel", "hammer", "rockets", "ballista", "magma", "cannon", "trebuchet", "volcano", "dragon"],
		"tree": {
			"fire": {"name": "Fire", "skills": [
				{"id": "tinder", "name": "Tinder", "text": "Burning: +40% damage", "cost": {"gold": 80, "mana": 25}, "does": {"burn_dmg": 1.4}},
				{"id": "spread", "name": "Wildfire", "text": "Slain while burning: fire spreads", "cost": {"gold": 150, "mana": 45}, "does": {"spread": 1.6}},
				{"id": "blast", "name": "Big Bang", "text": "Splash towers: wider, +20% damage", "cost": {"gold": 240, "wood": 80, "mana": 30}, "does": {"who": ["mangonel", "rockets", "trebuchet", "volcano"], "splash": 0.4, "dmg": 1.2}},
				{"id": "wyrm", "name": "The Old Wyrm", "text": "A red dragon burns a road each night", "cost": {"gold": 460, "wood": 100, "mana": 120}, "does": {"wyrm": 1}}]},
			"forge": {"name": "Forge", "skills": [
				{"id": "anvil", "name": "Good Steel", "text": "All towers: +10% damage", "cost": {"gold": 110, "stone": 30}, "does": {"dmg": 1.1}},
				{"id": "forgeworks", "name": "Forgeworks", "text": "Upgrades: 25% less gold", "cost": {"gold": 130, "stone": 60}, "does": {"up_gold": 0.75}},
				{"id": "breakers", "name": "Armor Breakers", "text": "+50% damage to armored", "cost": {"gold": 250, "stone": 60, "mana": 40}, "does": {"vs": {"armor": 1.5}}},
				{"id": "overheat", "name": "Overheat", "text": "All towers: 20% faster", "cost": {"gold": 500, "stone": 120, "mana": 90}, "does": {"wait": 0.8}}]},
			"greed": {"name": "Greed", "skills": [
				{"id": "loot", "name": "Plunder", "text": "+1 gold for each enemy slain", "cost": {"gold": 90, "stone": 20}, "does": {"bounty": 1}},
				{"id": "scrap", "name": "Scrap", "text": "Take down: 90% back", "cost": {"gold": 100, "wood": 30}, "does": {"scrap": 0.9}},
				{"id": "oath", "name": "Blood Oath", "text": "Castle below half: towers +30% damage", "cost": {"gold": 230, "stone": 60, "wood": 60}, "does": {"oath": 1.3}},
				{"id": "hoard", "name": "Dragon Hoard", "text": "Every 100 gold kept: +2% damage, 30% at most", "cost": {"gold": 420, "stone": 120, "wood": 80}, "does": {"hoard": 0.02}}]}}},
	"tollkeeper": {"name": "The Toll Keeper", "short": "The Toll Keeper", "say": "Silver. Debts. Feathers.", "color": Color("a98cff"), "colors": ["black"], "unit": "tollkeeper", "silver": true, "start": {"silver": 20},
		"towers": ["grave_lantern", "burial_cart", "coffin_nailer", "ragged_scarecrow", "offering_bowl", "quill_fan", "roost_tree", "ledger_house", "grudge_urn", "black_ferry", "gargoyle_ledge", "locked_mausoleum", "hiring_hall", "toll_house", "nine_black_bells", "old_raven", "raven_parliament"],
		"tree": {          # a skill is named after its picture, skill_<id>.png
			"silver": {"name": "Silver", "skills": [
				{"id": "coin", "name": "Handling Fee", "text": "Every 10 slain: +1 silver", "cost": {"gold": 60, "wood": 20}, "does": {"fee": 1}},
				{"id": "purse", "name": "Interest", "text": "Dawn: +1 silver for every 10 kept", "cost": {"gold": 130, "stone": 30}, "does": {"interest": 1}},
				{"id": "scale", "name": "Grave Goods", "text": "Trolls and their size: +4 silver", "cost": {"gold": 220, "wood": 60, "silver": 10}, "does": {"grave": 4}},
				{"id": "chest", "name": "The Open Vault", "text": "Every 5 silver kept: +2% damage, 30% at most", "cost": {"gold": 420, "stone": 120, "silver": 25}, "does": {"vault": 0.02}}]},
			"debts": {"name": "Debts", "skills": [
				{"id": "book", "name": "First Reminder", "text": "Marked enemies: +25% damage", "cost": {"gold": 90, "stone": 20}, "does": {"dun": 1.25}},
				{"id": "seal", "name": "Small Print", "text": "Towers take 1 castle health less", "cost": {"gold": 130, "stone": 50}, "does": {"thrift": 1}},
				{"id": "hourglass", "name": "Arrears", "text": "Castle health lost tonight: +1% damage each, 25% at most", "cost": {"gold": 240, "stone": 80, "silver": 10}, "does": {"arrears": 0.01}},
				{"id": "chain", "name": "The Final Notice", "text": "Every 10 s the strongest takes +40% and pays 5 silver", "cost": {"gold": 460, "stone": 140, "silver": 25}, "does": {"notice": 1}}]},
			"feathers": {"name": "Feathers", "skills": [
				{"id": "lantern", "name": "Raven Scouts", "text": "Castle spots stealth within 7 hexagons", "cost": {"gold": 80, "mana": 25}, "does": {"vigil": 7}},
				{"id": "feather", "name": "Clipped Wings", "text": "Flyers: +40% damage", "cost": {"gold": 130, "mana": 40}, "does": {"vs": {"air": 1.4}}},
				{"id": "raven", "name": "A Murder of Ravens", "text": "Ravens pull flyers down: all towers hit them", "cost": {"gold": 240, "mana": 80, "silver": 10}, "does": {"ravens": 1}},
				{"id": "gargoyle", "name": "The Gate Gargoyle", "text": "A stone gargoyle guards the gate at night", "cost": {"gold": 450, "mana": 130, "silver": 25}, "does": {"gargoyle": 1}}]}}},
	"admiral": {"name": "The Tide Admiral", "short": "The Admiral", "say": "Salt. Patience. Whales.", "color": Color("35c4c0"), "colors": ["blue"], "unit": "admiral", "start": {"mana": 15, "stone": -15},          # he throws them back and holds them: they walk his road again (tide.gd)
		"towers": ["archer", "conch_horn", "harpoon_skiff", "mangonel", "ballista", "frost", "rain_drum", "eel_run", "spire", "whirlpool_ring", "gulper_serpent", "kraken_cradle", "sky_whale"],
		"tree": {
			"tide": {"name": "Tide", "skills": [
				{"id": "spray", "name": "Sea Spray", "text": "Thrown enemies are soaked for 4 s", "cost": {"gold": 80, "mana": 20}, "does": {"spray": 4.0}},
				{"id": "boots", "name": "Wet Boots", "text": "Soaked enemies: 20% slower", "cost": {"gold": 130, "mana": 40}, "does": {"boots": 0.8}},
				{"id": "undertow", "name": "Undertow", "text": "Soaked enemies: +20% damage", "cost": {"gold": 240, "mana": 80}, "does": {"undertow": 1.2}},
				{"id": "squall", "name": "The Great Squall", "text": "Once a night a storm blows the crowd back", "cost": {"gold": 450, "mana": 150}, "does": {"squall": 1}}]},
			"fleet": {"name": "Fleet", "skills": [
				{"id": "seas", "name": "Heavy Seas", "text": "Throws: half a hexagon farther", "cost": {"gold": 90, "mana": 25}, "does": {"seas": 0.5}},
				{"id": "headwind", "name": "Headwind", "text": "Flyers: 25% slower", "cost": {"gold": 130, "wood": 40, "mana": 20}, "does": {"headwind": 0.75}},
				{"id": "landing", "name": "Hard Landing", "text": "Each throw takes 5% health", "cost": {"gold": 250, "mana": 80}, "does": {"landing": 0.05}},
				{"id": "ride", "name": "The Admiral Rides", "text": "Under his ray: 30% slower, +20% damage", "cost": {"gold": 480, "wood": 90, "mana": 130}, "does": {"ride": 1}}]},
			"pearl": {"name": "Pearl", "skills": [
				{"id": "pearls", "name": "Pearl Divers", "text": "+15 mana a dawn", "cost": {"gold": 90, "stone": 20}, "does": {"pearls": 15}},
				{"id": "salt", "name": "Salt Water", "text": "Thrown or held: armor off 4 s", "cost": {"gold": 140, "mana": 45}, "does": {"salt": 4.0}},
				{"id": "shore", "name": "Shore Lights", "text": "Towers within 2 of water: +15% damage", "cost": {"gold": 230, "mana": 70}, "does": {"shore": 1.15}},
				{"id": "crab", "name": "Sea Change", "text": "Every 10 s the strongest becomes a crab", "cost": {"gold": 460, "mana": 160}, "does": {"crab": 1}}]}}},
	"druid": {"name": "The Green Druid", "short": "The Druid", "say": "Acorns. Owls. Tomorrow.", "color": Color("8fd06a"), "colors": ["green"], "unit": "druid", "start": {"wood": 30, "stone": -20},          # what he builds is wood, and everything of his grows with the dawns it stands (grove.gd)
		"towers": ["thorn_hedge", "burr_thistle", "bough_bow", "mangonel", "owl_hollow", "wild_hives", "elven_treewalk", "trebuchet", "vine_serpent", "hundredeyed_peacock"],
		"tree": {
			"roots": {"name": "Roots", "skills": [
				{"id": "ivy", "name": "Ankle Ivy", "text": "Every blow slows: 10% for 1 s", "cost": {"gold": 80, "wood": 30}, "does": {"ivy": 0.1}},
				{"id": "edge", "name": "Wood's Edge", "text": "Towers beside woods: +15% damage", "cost": {"gold": 130, "wood": 50}, "does": {"wooded": 1.15}},
				{"id": "overgrown", "name": "Tall Grass", "text": "All on foot: 10% slower", "cost": {"gold": 240, "wood": 80, "mana": 20}, "does": {"grass": 0.9}},
				{"id": "wakes", "name": "The Wood Wakes", "text": "Woods by the road strike at night", "cost": {"gold": 450, "wood": 140, "mana": 90}, "does": {"wakes": 1}}]},
			"claws": {"name": "Claws", "skills": [
				{"id": "prey", "name": "Easy Prey", "text": "Slowed enemies: +15% damage", "cost": {"gold": 90, "wood": 25}, "does": {"vs": {"slowed": 1.15}}},
				{"id": "eyes", "name": "Night Eyes", "text": "Owls, Hives, Peacock: +20% damage, spot stealth", "cost": {"gold": 130, "wood": 45}, "does": {"who": ["owl_hollow", "wild_hives", "hundredeyed_peacock"], "dmg": 1.2, "can": ["sight"]}},
				{"id": "herd", "name": "Thin the Herd", "text": "Fells below 12% health, kings 6%", "cost": {"gold": 240, "wood": 80, "mana": 30}, "does": {"finish": 0.12, "kings": 0.5}},
				{"id": "owl", "name": "The Brown Owl", "text": "An owl hunts who slips past the towers", "cost": {"gold": 460, "wood": 100, "mana": 120}, "does": {"owl": 1}}]},
			"growth": {"name": "Growth", "skills": [
				{"id": "rings", "name": "Tree Rings", "text": "Each dawn a tower stands: +3% damage, 24% at most", "cost": {"gold": 80, "wood": 35}, "does": {"grow": 0.03}},
				{"id": "windfall", "name": "Windfall", "text": "Each Lumber Camp: +6 wood a dawn", "cost": {"gold": 100, "wood": 20}, "does": {"windfall": 6}},
				{"id": "long_roots", "name": "Long Roots", "text": "Towers 5 dawns old: +1 reach", "cost": {"gold": 240, "wood": 90, "mana": 20}, "does": {"old": 5}},
				{"id": "summers", "name": "Hundred Summers", "text": "Towers grow twice as fast, without end", "cost": {"gold": 460, "wood": 160, "mana": 60}, "does": {"summers": 2.0}}]}}}}
const ORDER := ["marshal", "thane", "tollkeeper", "admiral", "druid"]
## Towers that belong to everybody, whoever leads.
const SHARED := ["caltrop_barrow", "watch_post", "swinging_log", "foragers_hut", "barrel_ramp", "long_parapet", "giant_slingshot", "salvage_yard", "hound_kennels", "war_drum", "great_storehouse", "chain_carousel", "mast_nets", "stone_terrace", "falling_wall", "great_turntable", "council_ring", "great_portcullis"]
static var now := "marshal"          ## who leads in this scene (Game._ready)
static var picked := "marshal"       ## whom the title has chosen for the next one
static var lent: Array = []          ## towers a neutral site opens for him as long as he holds it (Sites.look)
static var _lists := {}
static var allies: Array = []          ## who stands beside him in this scene: [{"who", "branch", "day"}] (Alliance; Run.allies)
static var drafts := "--drafts" in OS.get_cmdline_user_args()          ## towers whose row still says "draft" are there only for whoever works on them
## Everything he can build, tier by tier, in a tier his own before the shared ones, and what a neutral site lends him. As many as there are.
static func towers(who := now) -> Array:
	var key := [who, drafts, allies.map(func(a): return a.who) + lent if who == now else []]; if not _lists.has(key): _lists[key] = all_of(who).filter(func(id): return drafts or not Data.TOWERS[id].get("draft", false))
	return _lists[key]
static func all_of(who: String) -> Array:
	var o := Data.TOWER_IDS.filter(func(id): return id in ALL[who].towers or id in SHARED or who == now and (Alliance.lender(id) != "" or id in lent)); var at := func(id: String) -> int: return Data.tier(id) * 1000 + (500 if id in SHARED else 0) + Data.TOWER_IDS.find(id)
	o.sort_custom(func(a, b): return at.call(a) < at.call(b)); return o
## Who can be chosen on the title: whoever has two finished towers of his own in every tier. --drafts shows all.
static func led() -> Array: return ORDER.filter(func(c): return drafts or [1, 2, 3, 4].all(func(n): return towers(c).filter(func(id): return Data.tier(id) == n and id in ALL[c].towers).size() >= 2))
## His figure on the hill. Until hers is made the Marshal stands in, in her colours.
static func figure(id: String) -> Node3D:
	if Toll.is_there("units", ALL[id].unit): return Models.make("units", ALL[id].unit)
	var o := Models.make("units", "marshal"); if id == "admiral": Tide.dye(o, true)
	elif id == "druid": Grove.dye(o, true)
	else: Toll.darken(o, true)
	return o
static func has(id: String) -> bool: return ALL.has(id)
## Whose people build it: the commanders who have it on their own list, [] for the shared ones.
static func folk(id: String) -> Array: return ORDER.filter(func(c): return id in ALL[c].towers)
static func skills(id: String) -> Array:
	var o := []; for b: String in ALL[id].tree: o.append_array(ALL[id].tree[b].skills)
	return o
## What a skill says of itself: in some sets of the long run it has a limit (Long.SETS, says).
static func words(s: Dictionary) -> String: return Long.now.get("says", {}).get(s.id, s.text)
static var rows := {}          ## commander -> {skill: its row}: asked for at every blow (Deeds.fervor)
static func skill(id: String, what: String) -> Dictionary:
	if not rows.has(id): rows[id] = {}; for s: Dictionary in skills(id): rows[id][s.id] = s
	if rows[id].has(what) or id != now: return rows[id].get(what, {})
	for a: Dictionary in allies: for s: Dictionary in Alliance.skills(a): if s.id == what: return s          # lent by an ally
	return {}
## All he can learn: his own twelve, and the branches his allies lend.
static func open_skills(id: String) -> Array:
	var o := skills(id); if id == now: for a: Dictionary in allies: o.append_array(Alliance.skills(a))
	return o
## The skill that has to be there first, "" for the first of a branch.
static func before(id: String, what: String) -> String:
	for b: Dictionary in ALL[id].tree.values() + (allies.map(func(a): return ALL[a.who].tree[a.branch]) if id == now else []): for i in b.skills.size(): if b.skills[i].id == what: return b.skills[i - 1].id if i else ""
	return ""
