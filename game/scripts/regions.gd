class_name Regions
## Each piece of land has a face of its own: an accent colour for its flowers and leafy trees, a breath of it in the grass, and one or two kinds of small things at the feet of its cliffs.
## Looks only: no rule reads this, and whatever is built, paved or dug takes its place (Board.nature_in lays only free hexagons). Models: art/charm.py.
## card -> [accent (number in plant.gdshader), breath in the grass, leafy trees of 100 woods, things]
const HOME := [4, Color(1.00, 1.00, 1.00), 8, ["hedge", "fallen"]]
const LOOK := {
	"Long Meadow": [0, Color(1.05, 1.03, 0.92), 14, ["hedge"]], "Crescent Lake": [1, Color(0.90, 1.00, 1.08), 8, ["hedge", "log"]], "Twin Tables": [2, Color(1.09, 1.00, 0.86), 16, ["fallen", "relic"]],
	"The Narrows": [3, Color(0.94, 0.98, 1.02), 4, ["thorn", "fallen"]], "The Balcony": [4, Color(1.04, 1.02, 0.94), 20, ["hedge", "relic"]], "Ford of the Islands": [5, Color(0.92, 1.02, 1.04), 10, ["log"]],
	"The Stair": [6, Color(1.02, 1.00, 0.98), 8, ["relic"]], "The Old Wood": [7, Color(0.84, 0.95, 0.86), 14, ["log"]], "Crystal Gorge": [3, Color(0.90, 0.97, 1.10), 6, ["fallen", "thorn"]],
	"Rock Steps": [2, Color(1.05, 0.99, 0.90), 8, ["fallen"]], "Broken Bridge": [5, Color(0.96, 1.00, 1.00), 8, ["relic", "hedge"]], "Hanging Valley": [4, Color(0.97, 1.03, 0.94), 26, ["hedge"]],
	"Glacier Bowl": [1, Color(0.88, 0.98, 1.10), 4, ["fallen"]], "The Golden Oak": [8, Color(1.10, 1.04, 0.82), 44, ["log", "hedge"]], "Stone Kings": [6, Color(1.00, 0.99, 0.96), 6, ["relic", "fallen"]],
	"Lake beyond the Pass": [5, Color(0.90, 0.99, 1.06), 10, ["log", "hedge"]], "The Serpent": [7, Color(0.93, 1.03, 0.88), 12, ["thorn", "log"]], "The Horseshoe": [4, Color(1.06, 1.02, 0.92), 18, ["hedge"]],
	"Island Rock": [1, Color(0.95, 1.01, 1.04), 8, ["fallen", "relic"]], "High Road, Low Road": [6, Color(1.05, 1.01, 0.90), 10, ["fallen", "hedge"]], "Raven Gate": [3, Color(0.86, 0.90, 0.98), 4, ["thorn", "relic"]],
	"Two Rivers": [5, Color(0.96, 1.03, 0.98), 12, ["hedge", "log"]], "Fortress Rock": [2, Color(1.03, 0.98, 0.90), 10, ["relic"]], "Wide Basin": [8, Color(1.07, 1.03, 0.88), 14, ["hedge"]], "High Side Valley": [1, Color(0.94, 1.00, 1.04), 8, ["fallen", "log"]],
	"Twin Shores": [5, Color(0.95, 1.02, 1.03), 12, ["log", "hedge"]],
	"The Long Bend": [4, Color(1.03, 1.03, 0.94), 16, ["hedge"]], "Hook Rock": [2, Color(1.06, 0.99, 0.88), 8, ["fallen"]], "Willow Bend": [7, Color(0.88, 0.98, 0.90), 18, ["log", "hedge"]], "Blue Bend": [1, Color(0.90, 0.98, 1.10), 6, ["fallen"]],
	"Meeting Waters": [5, Color(0.96, 1.03, 1.00), 14, ["hedge"]], "Old Crossroads": [6, Color(1.05, 1.00, 0.90), 8, ["relic", "hedge"]], "Three Kings' Meet": [8, Color(1.08, 1.03, 0.88), 20, ["relic", "hedge"]]}
## Tells the world which card its new hexagons came with (Wonders.claim). Kept beside the coat, never in a save.
static func claim(w: World, p: Grow.Piece) -> void:
	if not LOOK.has(p.card): return
	var all: Dictionary = w.get_meta("lands", {}); for v: Vector2i in p.land.h: all[v] = p.card
	w.set_meta("lands", all)
static func of(w: World, v: Vector2i) -> Array: return LOOK.get(w.get_meta("lands").get(v, ""), HOME) if w.has_meta("lands") else HOME
## Leaves are never blue or violet: gold, rust or a pale blossom, whichever goes with the accent. Never as bright as flowers: a tree must not look like a thing to pick.
static func leaves(w: World, v: Vector2i) -> int: return [8, 9, 7, 9, 9, 7, 7, 7, 8][of(w, v)[0]]
## The breath of colour in the grass; over a border it changes in a few steps.
static func breath(w: World, v: Vector2i) -> Color:
	if not w.has_meta("lands"): return Color.WHITE
	var c: Color = of(w, v)[1] * 0.28
	for d in 6: c += of(w, Hex.next(v, d))[1] * 0.06; c += of(w, Hex.next(Hex.next(Hex.next(v, d), d), d))[1] * 0.06
	c.a = 1.0; return c
