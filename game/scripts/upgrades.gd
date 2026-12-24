class_name Ups
## The choices of every tower: at each of its three steps (level 2, 3, 4) the player picks one of two, a or b. A pick holds as long as the tower stands.
## name, text = what the button says (brief labels, no sentences). does = what it changes (Tower.learn adds it to what the decrees do). look = what is added to the model: assets/upgrades/<tower>.glb has a part for each, named A1 B1 A2 B2 A3 B3; one that turns with the weapon is called HA1 and so on.
## does, numbers that are added: range, splash, many, chain, hotter, stagger, arc (degrees), near, sweep, slow_for. That multiply: dmg, wait (the pause). slow = the pace that is left, the smaller one holds.
## Of soldiers (Drill), multiplied: hp = their health, again = the wait for the next squad, march = their pace. horn = seconds the first enemy a squad meets staggers. mends = the share of his health a soldier regains each second while no enemy is near.
## can = kinds of enemy it now has an answer to: "air" strikes flyers, "armor" breaks armor, "sight" sees the stealthed. vs = {trait or enemy: so many times the damage}.
## burn = [share of the blow each second, seconds]. sunder = seconds without armor. mark = [so much more damage from everyone, seconds]. knock = steps thrown back, at most once in 4 s for each. gold = more gold for whom it fells. mend = castle health for so many felled: [felled, health]. twin = every so many blows a second one at once. finish = fells whoever has less than this share left (no kings). bless = [towers within so many hexagons, so many times their pause]. first = the first blow on each enemy counts so many times. blaze = the ground burns: [share of the blow each second, seconds]. through = a spear goes on through all who walk on its line, each of them gets this share of what the one before got.
const STEPS := {
	"archer": [
		{"a": {"name": "Second Archer", "text": "+1 archer", "does": {"many": 1}, "look": "a second quiver stand"}, "b": {"name": "Longbow", "text": "+1 reach, +25% damage", "does": {"range": 1, "dmg": 1.25}, "look": "tall yew bows leaning on the parapet"}},
		{"a": {"name": "Lookout", "text": "+1 archer, sees stealthed", "does": {"many": 1, "can": ["sight"]}, "look": "a gold lantern on an arm at the parapet"}, "b": {"name": "Bodkin Bow", "text": "Breaks armor, +20% damage", "does": {"can": ["armor"], "dmg": 1.2}, "look": "a rack of steel-tipped arrows"}},
		{"a": {"name": "Royal Archer", "text": "+1 archer", "does": {"many": 1}, "look": "a gold-trimmed blue banner"}, "b": {"name": "Falcon Bow", "text": "+10% damage, flyers: double", "does": {"vs": {"air": 2.0}, "dmg": 1.1}, "look": "a white falcon on a perch"}}],
	"pikes": [
		{"a": {"name": "Long Pikes", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "longer pikes with steel leaf heads"}, "b": {"name": "Shield Line", "text": "Knocks back 1", "does": {"knock": 1.0}, "look": "a line of blue kite shields along the step"}},
		{"a": {"name": "Hooked Blades", "text": "Breaks armor", "does": {"can": ["armor"]}, "look": "crossed bill hooks standing among the pikes"}, "b": {"name": "Pavilion", "text": "Towers beside it: 10% faster", "does": {"bless": [1, 0.9]}, "look": "a small striped field pavilion behind the step"}},
		{"a": {"name": "Royal Guard", "text": "25% faster, +25% damage", "does": {"wait": 0.75, "dmg": 1.25}, "look": "gold plumes on the helmets, a crown on a pole"}, "b": {"name": "Field Chapel", "text": "20 felled: castle +1", "does": {"mend": [20, 1.0], "dmg": 1.15}, "look": "a tiny white chapel with a lit candle"}}],
	"spear_thrower": [
		{"a": {"name": "Heavy Spears", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "thick iron-bound spears in a barrel"}, "b": {"name": "Long Throw", "text": "+1 reach, +15% damage", "does": {"range": 1, "dmg": 1.15}, "look": "a carved throwing stick on the rail"}},
		{"a": {"name": "Barbed Heads", "text": "Breaks armor", "does": {"can": ["armor"]}, "look": "a grindstone with barbed spear heads"}, "b": {"name": "Straight Through", "text": "Hits all in line, each less", "does": {"through": 0.3}, "look": "a long slim spear on two hooks under the deck"}},
		{"a": {"name": "Second Squire", "text": "Every 2nd time: two spears", "does": {"twin": 2}, "look": "a second squire with a spear at the ready beside the first"}, "b": {"name": "Wide Deck", "text": "Fan of 90°, 25% faster", "does": {"arc": 60, "wait": 0.75}, "look": "small side decks with rails"}}],
	"boiling_oil": [
		{"a": {"name": "Great Cauldron", "text": "Also 1 hex on each side", "does": {"arc": 120}, "look": "a bigger cauldron with two side spouts"}, "b": {"name": "Tipping Winch", "text": "40% faster", "does": {"wait": 0.6}, "look": "a geared oak winch beside the pot"}},
		{"a": {"name": "Sticky Oil", "text": "Slows by 40% for 3 s", "does": {"slow": 0.6, "slow_for": 3.0}, "look": "tar barrels, black drips over the lip"}, "b": {"name": "Mage Fire", "text": "Blue fire. Breaks armor", "does": {"can": ["armor"], "blue": true}, "look": "blue flames in the pot, a rune stone"}},
		{"a": {"name": "Long Burn", "text": "Fire: hotter, twice as long", "does": {"blaze": [0.07, 4.0], "dmg": 1.15}, "look": "firewood and jars of oil"}, "b": {"name": "Second Pot", "text": "Every 2nd time: two pots", "does": {"twin": 2}, "look": "a smaller cauldron ready on a hook"}}],
	"drill_ring": [
		{"a": {"name": "Fifth Man", "text": "5 soldiers", "does": {"many": 1}, "look": "a fifth shield and spear on the weapon rack"}, "b": {"name": "Quick Drums", "text": "Next squad 30% sooner", "does": {"again": 0.7}, "look": "a second, bigger gold drum"}},
		{"a": {"name": "Shield Wall", "text": "Soldiers: +50% health", "does": {"hp": 1.5}, "look": "a row of big blue tower shields on the stands"}, "b": {"name": "Long Spears", "text": "+40% damage, breaks armor", "does": {"dmg": 1.4, "can": ["armor"]}, "look": "a rack of long spears"}},
		{"a": {"name": "War Horn", "text": "Faster, first foe staggers", "does": {"march": 1.5, "horn": 1.0}, "look": "a great horn on the arch"}, "b": {"name": "Field Healer", "text": "Soldiers mend between fights", "does": {"mends": 0.08}, "look": "a small white tent with a blue cloth in the yard"}}],
	"mangonel": [
		{"a": {"name": "Heavy Stones", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "a pile of dressed round stones"}, "b": {"name": "Scatter Shot", "text": "Wider splash", "does": {"splash": 0.5}, "look": "a wicker basket of small stones, small stones in the bowl of the arm"}},
		{"a": {"name": "Pitch Pots", "text": "Burns 3 s", "does": {"burn": [0.15, 3.0]}, "look": "glowing clay pitch pots"}, "b": {"name": "Swivel Base", "text": "Fan of 120°", "does": {"arc": 60}, "look": "a gilded toothed ring round the frame"}},
		{"a": {"name": "Twin Sling", "text": "Every 2nd shot: two stones", "does": {"twin": 2}, "look": "a second, smaller sling on its own post"}, "b": {"name": "Shatter Stones", "text": "Armor off 4 s, +25% damage", "does": {"sunder": 4.0, "dmg": 1.25}, "look": "steel-banded stones with spikes"}}],
	"ballista": [
		{"a": {"name": "Steel Limbs", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "leaves of polished steel over the bow limbs"}, "b": {"name": "Winch Crew", "text": "20% faster", "does": {"wait": 0.8}, "look": "a geared oak wheel lying beside the slide"}},
		{"a": {"name": "Sky Mount", "text": "Strikes flyers", "does": {"can": ["air"]}, "look": "a raised iron fork and sighting ring"}, "b": {"name": "Barbed Bolts", "text": "Slows 1.5 s", "does": {"slow": 0.75, "slow_for": 1.5}, "look": "barbed bolts in a rack"}},
		{"a": {"name": "Giant Slayer", "text": "Trolls, kings: double damage", "does": {"vs": {"big": 2.0}}, "look": "a troll's skull with gold-ringed tusks behind the slide"}, "b": {"name": "Lance of Dawn", "text": "First hit counts double", "does": {"first": 2.0}, "look": "a golden glowing bolt on the rail"}}],
	"frost": [
		{"a": {"name": "Deep Cold", "text": "Slows by 45%", "does": {"slow": 0.55}, "look": "tall dark blue ice shards round both wings"}, "b": {"name": "Wide Cold", "text": "+1 reach", "does": {"range": 1}, "look": "a sheet of blue ice with glowing runes over the paving"}},
		{"a": {"name": "Brittle Ice", "text": "+15% damage from all, 2 s", "does": {"mark": [1.15, 2.0]}, "look": "cracked splinters of ice floating round the crystal"}, "b": {"name": "Lingering Frost", "text": "Cold holds 3 s longer", "does": {"slow_for": 3.0}, "look": "icicles hanging from a silver hoop"}},
		{"a": {"name": "Heart of Winter", "text": "Freezes 0.5 s, every 4th pulse", "does": {"freeze": [4, 0.5]}, "look": "a silver crown on the crystal, a white star burning in it"}, "b": {"name": "Ice Lances", "text": "5 times the damage", "does": {"dmg": 5.0}, "look": "sharp ice lances pointing outwards from the crystal's top"}}],
	"knight": [
		{"a": {"name": "Broad Sweep", "text": "Full damage to all", "does": {"sweep": 0.3}, "look": "broad gold edges on the blade, a gold laurel at his feet"}, "b": {"name": "Heavy Blade", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "gilded shoulder plates"}},
		{"a": {"name": "Holy Light", "text": "Sees stealthed", "does": {"can": ["sight"]}, "look": "a halo of light behind the helm"}, "b": {"name": "Shield Bash", "text": "Knocks back 1", "does": {"knock": 1.0}, "look": "a gold sun on the shield and another on the back of the cloak"}},
		{"a": {"name": "Winged Knight", "text": "Strikes flyers, 15% faster", "does": {"can": ["air"], "wait": 0.85}, "look": "long white feathers of light between the marble ones"}, "b": {"name": "Executioner", "text": "Fells below 15% health", "does": {"finish": 0.15}, "look": "a red cloak with red clasps"}}],
	"trebuchet": [
		{"a": {"name": "Great Boulders", "text": "Wider splash", "does": {"splash": 0.6}, "look": "huge rough boulders on a sled"}, "b": {"name": "Counterweight", "text": "20% faster", "does": {"wait": 0.8}, "look": "a second tier of iron weights on the box"}},
		{"a": {"name": "Short Arm", "text": "Blind spot halved", "does": {"near": -2}, "look": "blue and gold fork posts that hold the arm close with ropes"}, "b": {"name": "Star Charts", "text": "+2 reach", "does": {"range": 2}, "look": "a great brass astrolabe round a blue globe"}},
		{"a": {"name": "Sunfire Shot", "text": "The ground burns 4 s", "does": {"blaze": [0.12, 4.0]}, "look": "molten golden boulders in the sling and on the hoist"}, "b": {"name": "Wall Breaker", "text": "Staggers 0.8 s, +20% damage", "does": {"stagger": 0.8, "dmg": 1.2}, "look": "iron bands and spikes round the boulders"}}],
	"spire": [
		{"a": {"name": "Forked Lightning", "text": "Leaps to 3 more", "does": {"chain": 3}, "look": "three large blue crystals circling the spire"}, "b": {"name": "Focus", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "a large gold lens ring round the point"}},
		{"a": {"name": "Storm Call", "text": "Flyers: double damage", "does": {"vs": {"air": 2.0}}, "look": "a copper storm vane under a small storm cloud"}, "b": {"name": "Melting Bolt", "text": "Breaks armor", "does": {"can": ["armor"]}, "look": "two forked silver rods"}},
		{"a": {"name": "Archmage", "text": "25% faster", "does": {"wait": 0.75}, "look": "gilded balconies with open star books"}, "b": {"name": "Static", "text": "Staggers 0.4 s", "does": {"stagger": 0.4, "dmg": 1.1}, "look": "a crackling coil of lightning down the roof"}}],
	"cannon": [
		{"a": {"name": "Wide Maw", "text": "Fan of 180°", "does": {"arc": 60}, "look": "a flared, ribbed bronze bell round the maw"}, "b": {"name": "Double Charge", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "stacked powder kegs with red bands"}},
		{"a": {"name": "Dragon Breath", "text": "Burns 4 s", "does": {"burn": [0.15, 4.0]}, "look": "small flames licking from bronze vents on the barrel"}, "b": {"name": "Iron Shot", "text": "Breaks armor", "does": {"can": ["armor"]}, "look": "iron balls ringed on both tower tops"}},
		{"a": {"name": "Roar", "text": "Staggers 0.6 s", "does": {"stagger": 0.6}, "look": "great gilded tusks on the bear"}, "b": {"name": "Long Barrel", "text": "+2 reach", "does": {"range": 2}, "look": "an extra banded bronze barrel length"}}],
	"bastion": [
		{"a": {"name": "Fifth Crossbow", "text": "One more target", "does": {"many": 1}, "look": "a small fifth crossbow over the gate"}, "b": {"name": "Steel Quarrels", "text": "+25% damage", "does": {"dmg": 1.25}, "look": "heavy steel quarrels on all four crossbows"}},
		{"a": {"name": "Beacon", "text": "Sees stealthed", "does": {"can": ["sight"]}, "look": "two burning gold beacon bowls over the yard"}, "b": {"name": "Armory", "text": "Breaks armor", "does": {"can": ["armor"]}, "look": "sheaves of heavy steel spears over the yard"}},
		{"a": {"name": "Kingsguard", "text": "25% faster", "does": {"wait": 0.75}, "look": "long blue royal banners down the walls"}, "b": {"name": "Crown Law", "text": "Towers within 2: 12% faster", "does": {"bless": [2, 0.88]}, "look": "a golden set of scales above the crown"}}],
	"cathedral": [
		{"a": {"name": "Noon Glass", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "a ring of golden glass round the sun wheel"}, "b": {"name": "Open Doors", "text": "Fan of 120°", "does": {"arc": 60}, "look": "opened gilded doors with light on the steps"}},
		{"a": {"name": "Judgment", "text": "+20% damage from all, 1 s", "does": {"mark": [1.2, 1.0]}, "look": "a floating sword of light over the nave"}, "b": {"name": "Choir", "text": "Towers within 2: 10% faster", "does": {"bless": [2, 0.9]}, "look": "two golden bells in white arches on the roof"}},
		{"a": {"name": "White Fire", "text": "Twice as hot", "does": {"hotter": 5.0}, "look": "white flames in golden bowls on the roof ends"}, "b": {"name": "Mercy", "text": "10 felled: castle +1", "does": {"mend": [10, 1.0]}, "look": "a small white angel statue on the gable"}}],
	"colossus": [
		{"a": {"name": "Long Stride", "text": "Quake reaches 1 further", "does": {"reach": 1}, "look": "cracked paving with glowing gold veins round his feet"}, "b": {"name": "War Hammer", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "gold bands on the hammer, a second hammer on his back"}},
		{"a": {"name": "Aftershock", "text": "Every 3rd blow: twice", "does": {"twin": 3}, "look": "floating rubble round him and his hammer"}, "b": {"name": "Stone Gaze", "text": "Sees stealthed", "does": {"can": ["sight"]}, "look": "blazing blue eyes, a blue seeing stone over the crown"}},
		{"a": {"name": "Crushing Weight", "text": "Staggers 0.6 s longer", "does": {"stagger": 0.6}, "look": "heavy marble pauldrons with golden lions"}, "b": {"name": "King Eternal", "text": "Kings, trolls: +75% damage", "does": {"vs": {"big": 1.75}}, "look": "a sun of golden rays round the crown"}}],
	"axes": [
		{"a": {"name": "Bigger Axes", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "a chopping block with a huge axe"}, "b": {"name": "Ale Barrel", "text": "20% faster", "does": {"wait": 0.8}, "look": "a tapped ale keg with mugs"}},
		{"a": {"name": "Chained Axes", "text": "Strikes flyers", "does": {"can": ["air"]}, "look": "a coil of chain with a hooked axe"}, "b": {"name": "Red-Hot Edges", "text": "Burns 3 s", "does": {"burn": [0.2, 3.0]}, "look": "axes glowing in a small brazier"}},
		{"a": {"name": "Berserkers", "text": "Every 2nd throw: two axes", "does": {"twin": 2}, "look": "a red war banner with crossed axes"}, "b": {"name": "Headsman", "text": "Fells below 15% health", "does": {"finish": 0.15}, "look": "a horned iron helm on a post"}}],
	"kettle": [
		{"a": {"name": "Hotter Coals", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "a heaped glowing coal bed"}, "b": {"name": "Wide Spout", "text": "Fan of 180°", "does": {"arc": 60}, "look": "two extra iron spouts"}},
		{"a": {"name": "Sticky Tar", "text": "Slows by 25%", "does": {"slow": 0.75, "slow_for": 1.5}, "look": "tar pots with black drips"}, "b": {"name": "Acid Brew", "text": "Armor off 4 s", "does": {"sunder": 4.0}, "look": "green-gold bubbling side pot"}},
		{"a": {"name": "Everburning", "text": "Burns twice as long", "does": {"burn": [0.0, 3.0], "dmg": 1.15}, "look": "a dragon-head spout with flame"}, "b": {"name": "Fire Pools", "text": "The ground burns 3 s", "does": {"blaze": [0.2, 3.0]}, "look": "a trough of burning oil along the wall"}}],
	"hammer": [
		{"a": {"name": "Heavier Head", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "iron plates bolted onto the hammer"}, "b": {"name": "Bellows", "text": "20% faster", "does": {"wait": 0.8}, "look": "large leather bellows at the back"}},
		{"a": {"name": "Sparks", "text": "Burns 3 s", "does": {"burn": [0.15, 3.0]}, "look": "a glowing ingot on the anvil"}, "b": {"name": "Anvil Ring", "text": "Staggers 0.4 s longer", "does": {"stagger": 0.4}, "look": "a great bronze ring on the anvil"}},
		{"a": {"name": "Rune of Ruin", "text": "Armor off 4 s, +20% damage", "does": {"sunder": 4.0, "dmg": 1.2}, "look": "red glowing runes on the hammer"}, "b": {"name": "Coin Press", "text": "+2 gold for each felled", "does": {"gold": 2}, "look": "a coin die with spilling gold coins"}}],
	"rockets": [
		{"a": {"name": "More Tubes", "text": "2 more rockets", "does": {"many": 2}, "look": "two more bamboo-and-iron tubes"}, "b": {"name": "Big Stars", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "one fat red rocket with a carved head"}},
		{"a": {"name": "Flares", "text": "Sees stealthed", "does": {"can": ["sight"]}, "look": "a tall white flare on a pole"}, "b": {"name": "Shrapnel", "text": "Breaks armor", "does": {"can": ["armor"]}, "look": "iron-studded rocket tips"}},
		{"a": {"name": "Grand Finale", "text": "Every 3rd volley: two", "does": {"twin": 3}, "look": "a wheel of small fireworks"}, "b": {"name": "Long Fuses", "text": "+2 reach", "does": {"range": 2}, "look": "tall launch rails with coiled fuses"}}],
	"magma": [
		{"a": {"name": "Deep Vent", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "a wider glowing crack with basalt spikes"}, "b": {"name": "Wide Vent", "text": "+1 reach", "does": {"range": 1}, "look": "lava channels running over the paving"}},
		{"a": {"name": "Obsidian", "text": "Breaks armor", "does": {"can": ["armor"]}, "look": "black glass shards"}, "b": {"name": "Thick Lava", "text": "Slows by 30%", "does": {"slow": 0.7, "slow_for": 1.0}, "look": "crusted slow lava lobes"}},
		{"a": {"name": "Eruption", "text": "Every 4th blow: twice", "does": {"twin": 4, "dmg": 1.15}, "look": "a tall lava fountain"}, "b": {"name": "Ember Crown", "text": "Towers within 2: 10% faster", "does": {"bless": [2, 0.9]}, "look": "floating embers over an iron crown"}}],
	"volcano": [
		{"a": {"name": "Fire Bombs", "text": "Wider splash", "does": {"splash": 0.6}, "look": "round glowing lava bombs on the rim"}, "b": {"name": "Stoked", "text": "20% faster", "does": {"wait": 0.8}, "look": "chains and a great bellows"}},
		{"a": {"name": "Ash Cloud", "text": "Slows by 30%", "does": {"slow": 0.7, "slow_for": 2.0}, "look": "a dark ash plume"}, "b": {"name": "Skyfire", "text": "Strikes flyers", "does": {"can": ["air"]}, "look": "upward fire vents with bronze lips"}},
		{"a": {"name": "Lava Fields", "text": "The ground burns 5 s", "does": {"blaze": [0.15, 5.0]}, "look": "lava falls down the front"}, "b": {"name": "Mountain's Heart", "text": "+40% damage", "does": {"dmg": 1.4}, "look": "a huge red gem in the forge mouth"}}],
	"dragon": [
		{"a": {"name": "White Heat", "text": "+30% damage", "does": {"dmg": 1.3}, "look": "white-hot throat and vents"}, "b": {"name": "Long Neck", "text": "+2 reach", "does": {"range": 2}, "look": "an extra bronze neck ring and crest"}},
		{"a": {"name": "Wings", "text": "Flyers: double damage", "does": {"vs": {"air": 2.0}}, "look": "unfolded bronze wings"}, "b": {"name": "Molten Claws", "text": "Armor off 3 s", "does": {"sunder": 3.0}, "look": "glowing claws gripping the base"}},
		{"a": {"name": "Wildfire", "text": "Burns 4 s longer", "does": {"burn": [0.25, 4.0]}, "look": "flames along the spine"}, "b": {"name": "Hoard", "text": "+4 gold for each felled", "does": {"gold": 4}, "look": "a heap of gold at the feet"}}]}
const PICKS := ["a", "b"]
static func row(id: String, step: int, pick: String) -> Dictionary: return STEPS[id][step][pick] if STEPS.has(id) and step < STEPS[id].size() and pick in PICKS else {}
## Everything a tower with these picks ("a", "b" or "" for one not made yet) has learnt, one row for each.
static func learnt(id: String, picks: Array) -> Array:
	var o := []
	for i in picks.size(): var r := row(id, i, picks[i]); if r: o.append(r.does)
	return o
