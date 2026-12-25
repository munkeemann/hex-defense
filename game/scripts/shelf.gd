extends RefCounted
## What stands on the bar (hud.gd), and in which order: a tier may hold any number of towers. The commander's own come first, then those everybody has, never both on one page; the first five keep the keys they always had.
## And what a tower is for, in one small sign: Mark.
const KEYS := "123890"           ## of the open page: 4 to 7 belong to the works, whatever page is open
const PAGE := 5                  ## towers on a page; six if that is all there is left and their prices are short
const CELL := 56.0               ## the cell that turns the pages. It is only there if some tier needs it
const JOBS := {
	"damage": {"name": "Damage", "color": Color("ffb09a")},
	"slows": {"name": "Slows", "color": Color("9fe0ff")},
	"resources": {"name": "Resources", "color": Color("ffd169")},
	"support": {"name": "Support", "color": Color("a5e88c")},
	"soldiers": {"name": "Soldiers", "color": Color("dfe6f8")},
	"land": {"name": "Land", "color": Color("d9b488")}}
const TRAIT := {"air": "air", "armor": "armor", "sight": "stealth", "water": "water"}          ## what a row calls it (can) -> Data.TRAITS

## The towers of the design of 24 December: their job, and the one trait they are there for. A row may say it itself ("job", "can").
const PLAN := {"caltrop_barrow": ["damage"], "watch_post": ["support", "sight"], "swinging_log": ["damage"], "foragers_hut": ["resources"], "barrel_ramp": ["damage"], "long_parapet": ["support"], "giant_slingshot": ["damage"], "salvage_yard": ["resources"], "hound_kennels": ["soldiers", "sight"], "war_drum": ["support"], "great_storehouse": ["resources"], "chain_carousel": ["damage"],
	"mast_nets": ["slows", "air"], "stone_terrace": ["land"], "falling_wall": ["damage"], "great_turntable": ["support"], "council_ring": ["support"], "great_portcullis": ["slows"], "grave_lantern": ["support", "sight"], "burial_cart": ["resources"], "coffin_nailer": ["damage", "armor"], "ragged_scarecrow": ["slows", "air"], "offering_bowl": ["resources"], "quill_fan": ["damage", "air"],
	"roost_tree": ["damage", "air"], "ledger_house": ["support"], "grudge_urn": ["damage"], "black_ferry": ["slows"], "gargoyle_ledge": ["slows", "air"], "locked_mausoleum": ["slows"], "hiring_hall": ["soldiers"], "toll_house": ["resources"], "nine_black_bells": ["slows", "air"], "old_raven": ["damage", "air"], "raven_parliament": ["support"]}
static func plan(id: String) -> Array: return PLAN.get(id, [""])
## Is it one of those every commander has? Its row says so, or it is not on his own list. What a neutral site opens for him counts as his own while he holds it, the last of them: so it lies on the page he looks at, and no key moves.
static func shared(id: String) -> bool: return Alliance.lender(id) == "" and (Data.TOWERS[id].get("shared", false) or not id in Commanders.ALL[Commanders.now].towers and not id in Commanders.lent)
static func ids(t: int) -> Array:
	var l := Commanders.towers().filter(func(id): return Data.tier(id) == t); var own := l.filter(func(id): return not shared(id)); return own.filter(func(id): return Alliance.lender(id) == "" and not id in Commanders.lent) + own.filter(func(id): return Alliance.lender(id) != "") + own.filter(func(id): return Alliance.lender(id) == "" and id in Commanders.lent) + l.filter(shared)          # his own, then what an ally lends, then what a neutral site opens
## The pages of a tier: [{"ids", "shared", "name"}]. fits = have six of them room beside each other?
static func pages(t: int, fits: Callable) -> Array:
	var out := []; var all := ids(t)
	for s in [false, true]:
		var l := all.filter(func(id): return shared(id) == s); var n := 0
		while not l.is_empty():
			var k := l.size() if l.size() <= PAGE or l.size() == PAGE + 1 and fits.call(l) else PAGE; n += 1
			out.append({"ids": l.slice(0, k), "shared": s, "name": ("Shared" if s else "Own") + (" %d" % n if n > 1 else "")}); l = l.slice(k)
	return out if out else [{"ids": [], "shared": false, "name": "Own"}]
## What it is there for: a job, or the one trait it is the answer to. Whoever answers several is first of all what he is otherwise.
static func job(id: String) -> String:
	var d: Dictionary = Data.TOWERS[id]; var j: String = str(d.get("job", plan(id)[0])).to_lower(); j = {"control": "slows"}.get(j, j)
	return j if JOBS.has(j) else "soldiers" if d.kind == "summon" else "slows" if d.kind == "frost" else "support" if d.get("dmg", 0.0) <= 0.0 else "damage"
static func sign_of(id: String) -> String:
	var j := job(id); var can: Array = plan(id).slice(1) if plan(id).size() > 1 else Data.TOWERS[id].get("can", []); return can[0] if can.size() == 1 and TRAIT.has(can[0]) and not j in ["soldiers", "resources"] else j
static func name_of(k: String) -> String: return Data.TRAITS[TRAIT[k]].name if TRAIT.has(k) else JOBS[k].name
static func color_of(k: String) -> Color: return Data.TRAITS[TRAIT[k]].color if TRAIT.has(k) else JOBS[k].color
## Does this sign belong to this tower? Its job, and every trait it answers, with what the skills add.
static func is_for(id: String, k: String) -> bool: return (Traits.answers(id, k) or k in plan(id)) if TRAIT.has(k) else job(id) == k

## The small sign itself: a round plate of navy enamel in a gold wire, on it a sword, a snowflake, a coin, a banner, a soldier, steps of land; or the wing, the shield, the eye that stand beside the enemies.
class Mark extends Control:
	var what := ""; var ink := Color.WHITE; var pic: Texture2D; var bare := false          ## bare = without the plate, in running words
	var off := false:
		set(v): if v != off: off = v; queue_redraw()
	static func of(k: String, px := 24.0, bare_ := false) -> Mark:
		var o := Mark.new(); o.what = k; o.bare = bare_; o.ink = load("res://scripts/shelf.gd").color_of(k); o.pic = Nine.pic("mini_gold" if k == "resources" else "mini_" + k); o.custom_minimum_size = Vector2(px, px); o.size = o.custom_minimum_size; o.mouse_filter = Control.MOUSE_FILTER_IGNORE; o.size_flags_vertical = Control.SIZE_SHRINK_CENTER; o.name = "Mark_" + k; return o
	func _draw() -> void:
		var c := size / 2; var r := minf(size.x, size.y) / 2; var dark := Color("0b1230"); var paint := Color("9aa2b8") if off else ink
		if not bare:
			draw_circle(c + Vector2(0, 1.5), r, Color(0.02, 0.03, 0.10, 0.55), true, -1.0, true); draw_circle(c, r, Color("2c3040") if off else Color("4a3208"), true, -1.0, true)
			draw_circle(c, r - 0.8, Color("8f94a6") if off else Color("eab63f"), true, -1.0, true); draw_circle(c, r - 2.3, Color("2e3449") if off else dark, true, -1.0, true)
		var k := r * (0.94 if bare else 0.66)
		if pic: var s := Vector2(pic.get_size()); s *= 2.0 * k * 1.08 / maxf(s.x, s.y); draw_texture_rect(pic, Rect2(c - s / 2, s), false, Color(0.62, 0.65, 0.74) if off else Color.WHITE); return
		var at := func(x: float, y: float) -> Vector2: return c + Vector2(x, y) * k
		match what:
			"damage":          # a sword, point up to the right
				draw_line(at.call(-0.42, 0.42), at.call(0.62, -0.62), paint, k * 0.34, true); draw_colored_polygon(PackedVector2Array([at.call(0.95, -0.95), at.call(0.74, -0.50), at.call(0.50, -0.74)]), paint)
				draw_line(at.call(-0.72, -0.02), at.call(0.02, 0.72), paint, k * 0.26, true); draw_line(at.call(-0.42, 0.42), at.call(-0.84, 0.84), paint, k * 0.26, true)
			"slows":
				for i in 3:
					var d := Vector2.from_angle(PI / 2 + i * PI / 3) * k; draw_line(c - d, c + d, paint, k * 0.20, true)
					for s: float in [-1.0, 1.0]: for q: float in [-0.7, 0.7]: draw_line(c + d * s * 0.52, c + (d * s).rotated(q * 0.62) * 0.92, paint, k * 0.15, true)
			"support":          # a banner on its pole
				draw_line(at.call(-0.58, -0.95), at.call(-0.58, 0.95), paint, k * 0.22, true); draw_colored_polygon(PackedVector2Array([at.call(-0.46, -0.88), at.call(0.88, -0.66), at.call(0.48, -0.28), at.call(0.88, 0.14), at.call(-0.46, 0.26)]), paint)
			"soldiers":          # a man and his spear
				draw_circle(at.call(-0.22, -0.52), k * 0.34, paint, true, -1.0, true); draw_colored_polygon(PackedVector2Array([at.call(-0.86, 0.90), at.call(-0.80, 0.16), at.call(-0.52, -0.08), at.call(0.08, -0.08), at.call(0.36, 0.16), at.call(0.42, 0.90)]), paint)
				draw_line(at.call(0.76, -0.55), at.call(0.76, 0.95), paint, k * 0.18, true); draw_colored_polygon(PackedVector2Array([at.call(0.76, -1.0), at.call(0.98, -0.50), at.call(0.54, -0.50)]), paint)
			"land": draw_colored_polygon(PackedVector2Array([at.call(-0.95, 0.75), at.call(-0.95, 0.25), at.call(-0.32, 0.25), at.call(-0.32, -0.25), at.call(0.32, -0.25), at.call(0.32, -0.75), at.call(0.95, -0.75), at.call(0.95, 0.75)]), paint)
			"resources": draw_circle(c, k * 0.85, paint, true, -1.0, true); draw_circle(c, k * 0.5, dark, false, k * 0.2, true)
