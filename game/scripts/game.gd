extends Node3D
## The whole match: days (Build round), nights (Defend round), and everything the player can do.
const Tally := preload("res://scripts/tally.gd")
enum {TITLE, BUILD, DUSK, NIGHT, DAWN, OVER, LAND}          ## LAND: in the morning of a run, while new land is chosen and laid
var run: Run                 ## the valley that grows; null = the first valley with its three nights
var growth: Growth           ## and how its land is drawn, chosen and joined; null for the bots
var w: World
var board: Board
var marks: Marks
var swim: Swim               ## and the blue one of those who come by water
var ways: Ways               ## how the land itself shows them
var flight: Flight           ## the dotted way of those who fly
var fx: Fx
var sfx: Sfx
var hud: Hud
var pad: Gamepad               ## the hands on a gamepad; null for the bots
var life: Life                 ## smoke, birds, fireflies, and the castle under a blow; null for the bots
var state := TITLE:
	set(to): state = to; pace()          # whatever comes next has its own pace
var day := 0
var res := {}
var hp := Data.CASTLE_HP
var workers := 0
var towers := {}             ## cell -> Tower (big ones once, under their first hexagon; ask tower_at for any other)
var works := {}              ## cell -> {id, node, day, spent}
var foes: Array[Foe] = []
var men: Array = []          ## the soldiers of the Drill Rings who are out tonight (Drill.Man),
var homing: Array = []       ## and those who march home in the morning
var entered: Array[Vector2i] = []          ## the hexagons somebody has come into in this step: a tower that saw nobody only looks when it is one of its own
var queue: Array = []        ## [second, foe, gate] still to come
var night_t := 0.0
var total := 0
var slain := 0
var shots: Array = []
var castle_cd := 0.0
var walls: Array = []        ## gates and beams across their road (Deed.Wall),
var away: Array = []         ## whom a tower has taken off the road for a while: [enemy, seconds, that tower] (Deed.take_away),
var bled := 0.0              ## and what the castle has lost tonight, to enemies and to its own towers
var caught := {}             ## for the bots alone: which tower has felled how many of the stealthed tonight
var by: Tower                ## whose blow it is that falls just now (Deed.fell)
var speed := 1.0
var quiet := false           ## rules only, for the play-test
var crew: Array = []
var idlers: Array = []
var morning := {}            ## the day as it stood at dawn, for "try this day again"
var stats := {"gold": 0, "slain": 0}

const REACH := Color(0.10, 0.42, 1, 0.26)        ## blue light, thin in the middle of each hexagon (marks.gd): the bright rim tells the reach, the ground keeps its colours
const TOP := 20              ## the highest level anybody can build up to
var tool := ""               ## what is in the player's hand
var hover := Vector2i(-999, -999)
var side := 0                ## how far the tower in the hand is turned: 0..5 times 60 degrees, clockwise (R). It stays so for the next one
var rank := 1                ## of the castle: it opens the towers of that tier (Data.RANKS)
var at_was := Vector2.ZERO
var at_mouse := Vector2.ZERO ## the point of the ground under the mouse
var picked := Vector2i(-999, -999)
var ghost: Node3D
var ghost_at := Vector3.ZERO ## where it is going to stand: it glides there
var lifted := 0              ## how many hexagons of range the tower in the hand would owe to its height here
var turned := false          ## the player has found out that R turns a tower
var why := ""
var castle: Node3D
var commander := "marshal"       ## who leads (Commanders)
var deeds := Deeds.new()         ## and what they do at night
var skills: Array = []           ## what he has learned so far, in this order (Skills)
var marshal: Node3D
var podium: Node3D               ## the commanders on their rock, as long as the title is open (stand.gd)
var gates: Array = []
var springs := 0             ## how many crystal springs already glow
var sun := DirectionalLight3D.new()
var env := Environment.new()
var glow_lights: Array = []
var bars := MultiMeshInstance3D.new()
var feet := MultiMeshInstance3D.new()          ## the red glow under every foe
var night := 0.0
var light_tw: Tween
var light := Daylight.new()      ## sun, moon, sky and lamps
var scenery := Scenery.new()     ## falls, lake, bridge, kings, mountains, mist

var cam := Camera3D.new()
var look := Vector3.ZERO
var want := Vector3.ZERO
var yaw := 0.0
var want_yaw := 0.0
var zoom := Daylight.PLAY
var want_zoom := Daylight.PLAY
var lean := LEAN               ## how steeply the player looks down, in degrees: the player's own choice (hold the wheel and move the mouse), kept from one game to the next
var want_lean := LEAN
var swinging := false          ## the wheel is held: the mouse tilts and turns the view
var swung := false             ## the player has found that out
const LEAN := 52.0
const FLAT := 22.0             ## as flat as it goes
const STEEP := 84.0
const VIEW := "user://view.cfg"
var rest := Vector2.ZERO       ## how high the land lies where the camera looks, and how far it rises to see over what stands before it
var dragging := false
var framed := 0.0              ## 1 = the interface is on: the view opens a little, so that banner and cards leave the kings and the castle free
const REACH_IN := 11.0         ## the middle of the picture lies this far beyond the place the camera looks at (normal distance)
var mouse := Vector2.ZERO

func _ready() -> void:
	Steady.begin(); get_tree().auto_accept_quit = false          # leave() ends it
	var args: Array = Array(OS.get_cmdline_user_args())
	quiet = "--bot" in args; Tower.fog = 0; Tower.laws = []; Long.use(""); Sites.held = []; Commanders.lent = []
	if args.any(func(a): return a.begins_with("--shot")): RenderingServer.render_loop_enabled = false
	if args.is_empty(): recall_view()
	for a: String in args: if a.begins_with("--lean="): want_lean = clampf(float(a.trim_prefix("--lean=")), FLAT, STEEP); lean = want_lean          # for pictures
	w = open_land(args)
	if run and not went_on: run.commander = Commanders.picked          # a new valley goes to whom the title has chosen; a kept one stays with its own
	commander = run.commander if run else Commanders.picked; for a: String in args: if a.begins_with("--commander="): commander = a.get_slice("=", 1); if run: run.commander = commander
	Commanders.picked = commander          # and whoever led last stands on the title the next time
	Commanders.now = commander; House.lead(); Commanders.allies = run.allies if run else []
	uphold()
	look = home_view(); if run and run.three() and run.added() == 0: look.z += 6.0; w.land.stand.w = 46.0 * maxf(1.0, 1.78 / get_viewport().get_visible_rect().size.aspect()); zoom = w.land.stand.w; want_zoom = zoom          # three gates, only there: from further off, on the narrower screen of the Deck further still, and further south none of them lies behind the bar or the horn
	want = look; board = null; if run and not quiet: growth = Growth.new(); add_child(growth); growth.begin(self)          # a run draws its land with a board and a scenery of its own
	Foe.in_run = run != null; Foe.long = run != null and run.long; if not board: board = Board.new()
	add_child(board); board.setup(w); marks = Marks.new(); add_child(marks); marks.setup(board); flight = Flight.new(); add_child(flight); flight.setup(self); swim = Swim.new(); add_child(swim); swim.setup(self); ways = Ways.new(); add_child(ways); ways.setup(self)
	fx = Fx.new(); fx.quiet = quiet; add_child(fx); sfx = Sfx.new(); sfx.quiet = quiet or "--padcheck" in args or "--updatecheck" in args or "--smoke" in args or "--runsmoke" in args or "--watersave" in args or "--runcheck" in args or "--allycheck" in args or "--choicetest" in args or "--roads3check" in args or "--barcheck" in args or args.any(func(a): return a.begins_with("--shot")); add_child(sfx)
	stage(); Deck.open(self); if growth: growth.staged()
	if not quiet: life = Life.new(); add_child(life); life.setup(self)
	Diary.open(self)
	if run and not quiet and not went_on and run.added() == 0 and not run.three(): opening()
	fresh(); hud = Hud.new(); add_child(hud); hud.setup(self); if not quiet: pad = Gamepad.new(); add_child(pad); pad.setup(self)
	pace()          # whatever the scene before this one has left behind
	if run and not quiet: go_on.call_deferred()
	if not quiet and not "--cold" in args: var warm := Warm.new(); add_child(warm); warm.setup(self)
	if quiet: add_child(load("res://longtest.gd" if "--longtest" in args else "res://watertest.gd" if "--watertest" in args else "res://trailtest.gd" if "--trailtest" in args else "res://fixedtest.gd" if "--fixedtest" in args else "res://splittest.gd" if "--splittest" in args else "res://scripts/tacticcheck.gd" if "--tacticcheck" in args else "res://scripts/bot.gd").new())
	elif "--watersave" in args: add_child(load("res://watersavetest.gd").new())
	elif "--longsave" in args: add_child(load("res://longsavetest.gd").new())
	elif "--runsmoke" in args: add_child(load("res://scripts/runsmoke.gd").new())
	elif "--roads3check" in args: add_child(load("res://scripts/roads3check.gd").new())
	elif "--runcheck" in args: add_child(load("res://scripts/runcheck.gd").new())
	elif "--choicetest" in args: add_child(load("res://choicetest.gd").new())
	elif "--allycheck" in args: add_child(load("res://scripts/allycheck.gd").new())
	elif "--barcheck" in args: add_child(load("res://scripts/barcheck.gd").new())
	elif args.any(func(a): return a.begins_with("--towercheck")): add_child(load("res://scripts/towercheck.gd").new())
	elif "--drillcheck" in args: add_child(load("res://scripts/drillcheck.gd").new())
	elif args.any(func(a): return a.begins_with("--deed=")): add_child(load("res://scripts/deedcheck.gd").new())
	elif "--breakcheck" in args: add_child(load("res://scripts/breakcheck.gd").new())
	elif "--blowcheck" in args: add_child(load("res://scripts/blowcheck.gd").new())
	elif "--tallycheck" in args: add_child(load("res://scripts/tallycheck.gd").new())
	elif "--panelcheck" in args: add_child(load("res://scripts/panelcheck.gd").new())
	elif "--splittest" in args: add_child(load("res://splittest.gd").new())
	elif "--tacticcheck" in args: add_child(load("res://scripts/tacticcheck.gd").new())
	elif "--sitecheck" in args: add_child(load("res://scripts/sitecheck.gd").new())
	elif "--sitesmoke" in args: add_child(load("res://scripts/sitesmoke.gd").new())
	elif "--anticscheck" in args: add_child(load("res://scripts/anticscheck.gd").new())
	elif "--foecheck" in args: add_child(load("res://scripts/foecheck.gd").new())
	elif "--padcheck" in args: add_child(load("res://scripts/padcheck.gd").new())
	elif "--updatecheck" in args: add_child(load("res://scripts/updatecheck.gd").new())
	elif "--smoke" in args: add_child(load("res://scripts/smoke.gd").new())
	elif "--shot=start" in args: Growth.foresee(); load("res://scripts/startshow.gd").watch(self)
	elif args.any(func(a): return a.begins_with("--shot")): add_child(load("res://scripts/%s.gd" % ("runshow" if run else "anticshow" if args.any(func(a): return a.begins_with("--shot=antics")) else "batchshow" if args.any(func(a): return a.begins_with("--shot=batch")) else "hitshow" if args.any(func(a): return a.begins_with("--shot=hits")) else "sheetshow" if args.any(func(a): return a.begins_with("--shot=sheet")) else "hordeshow" if args.any(func(a): return a.begins_with("--shot=horde")) else "demo")).new())
	else: sfx.music(0.0); if not run: Growth.foresee()          # while the title is open the first land of a run is made ready
	var curtain := get_tree().root.get_node_or_null("Curtain") as Growth.Curtain; if curtain: curtain.lift()

func stage() -> void:
	add_child(cam); cam.far = 420 if run else 140; cam.near = 1.0; add_child(light); light.setup(self); aim_camera(1.0)
	if not quiet: add_child(scenery); scenery.setup(board, light); add_child(Blight.new(self))
	var hand := signf(Hex.centre(w.land.door).x - Hex.centre(w.land.castle).x)          # 1 = the castle looks to the right, -1 = to the left (mirrored homes)
	stand_up()
	stage_new()
	lamp(w.pos(w.land.castle) + Vector3(2.9 * hand, 1.7, 2.3), Color(1, 0.62, 0.28), 0.6, 4.0, null, 0.4); lamp(w.pos(w.land.castle) + Vector3(-0.6 * hand, 3.4, 1.8), Color(1, 0.7, 0.36), 0.35, 4.0, null, 0.35); lamp(w.pos(w.land.gate) + Vector3(0, 1.4, 0), Color(1, 0.62, 0.28), 1.0, 4.5)
	var bm := MultiMesh.new(); bm.transform_format = MultiMesh.TRANSFORM_3D; bm.use_custom_data = true; bm.use_colors = true; bm.mesh = QuadMesh.new(); bm.instance_count = 210; bm.visible_instance_count = 0
	bars.multimesh = bm; var m := ShaderMaterial.new(); m.shader = load("res://shaders/bar.gdshader"); m.render_priority = 5; bars.material_override = m; bars.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; bars.custom_aabb = AABB(Vector3(-900, -10, -900), Vector3(1800, 60, 1800)); add_child(bars)
	var fm := MultiMesh.new(); fm.transform_format = MultiMesh.TRANSFORM_3D; fm.use_custom_data = true; fm.mesh = Horde.mesh(); fm.instance_count = 220; fm.visible_instance_count = 0
	feet.multimesh = fm; var glow := ShaderMaterial.new(); glow.shader = load("res://shaders/feet.gdshader"); glow.render_priority = 1; feet.material_override = glow; feet.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; feet.custom_aabb = bars.custom_aabb; add_child(feet)
	set_night(0.0)
## His castle, and he himself on the hill beside it.
func stand_up() -> void:
	var hand := signf(Hex.centre(w.land.door).x - Hex.centre(w.land.castle).x)          # 1 = the castle looks to the right, -1 = to the left (mirrored homes)
	castle = Node3D.new(); var c := Castle.make(commander); c.scale = Castle.DRAWN; castle.add_child(c); Castle.dress(castle, rank)          # (in a node of its own: what a blow does to its size stays apart from how large it is drawn)
	add_child(castle); castle.position = w.pos(w.land.castle); castle.rotation.y = Hex.dir_yaw(Hex.dir_to(w.land.castle, w.land.door))
	var a := Models.anim(castle); if a and a.has_animation("idle"): a.play("idle")
	marshal = Commanders.figure(commander); add_child(marshal); marshal.position = w.pos(w.land.marshal); if commander == "admiral": var off: Vector3 = marshal.position - w.pos(w.land.castle); off.y = 0.0; marshal.position += off.normalized() * 0.85          # his ray is wide: a step further out, or a wing lies over the gate
	marshal.rotation.y = Hex.yaw(Vector2(0.7 * hand, 0.7)); marshal.scale = Vector3.ONE * 1.35; pose(marshal, "idle")
## Enemy gates and glowing springs that the land has and the screen has not yet.
func stage_new() -> void:
	for i in range(gates.size(), w.land.spawn.size()):
		var g := Models.make("terrain", "portal"); add_child(g); g.scale = Vector3.ONE * Horde.GATE; g.position = w.pos(w.land.spawn[i]); g.rotation.y = Hex.dir_yaw(w.land.spawn_dir[i]); gates.append(g)
		var ahead: Vector2 = Hex.DIRS[w.land.spawn_dir[i]]; gate_lamps.append(light.lamp(g.position + Vector3(ahead.x * 0.9, 1.1, ahead.y * 0.9), Color(1, 0.25, 0.08), 0.9, 2.4, g)); wake(i, awake(i))          # before its mouth, not on the rocks and water behind it
	for v in w.land.crystal.slice(springs): lamp(w.pos(v) + Vector3(0, 0.8, 0), Color(0.25, 0.55, 1), 2.0, 3.6)
	springs = w.land.crystal.size()
## The first day whose night a gate sends anybody. Until then it stands there cold and dark, and its road is already paved: nobody builds in its way without knowing.
func opens(i: int) -> int:
	for n in Data.WAVES.size(): if Data.WAVES[n].any(func(q): return q[4] == i): return n
	return 0
func awake(i: int) -> bool: return groups().any(func(q): return q[4] == i) if run else day >= opens(i)
var gate_lamps: Array[OmniLight3D] = []
static var cold_stone: StandardMaterial3D
func wake(i: int, on: bool) -> void:
	var g: Node3D = gates[i]; g.set_meta("awake", on); gate_lamps[i].set_meta("on", on)
	if not cold_stone: cold_stone = StandardMaterial3D.new(); cold_stone.albedo_color = Color("241a22"); cold_stone.roughness = 0.9
	for m: MeshInstance3D in g.find_children("*", "MeshInstance3D", true, false):
		for k in m.mesh.get_surface_count(): var own := m.mesh.surface_get_material(k) as StandardMaterial3D; if own and own.emission_enabled: m.set_surface_override_material(k, null if on else cold_stone)
	if on: pose(g, "idle")
	else: var p := Models.anim(g); if p: p.stop()
## A new piece of land joins the valley (between two days). Only the chunks it touches are built again.
func grow(piece: Land) -> Array:
	w.extend(piece); var laid := board.grow(); stage_new(); morning.h.merge(piece.h); if not quiet: scenery.renew()
	for t: Tower in towers.values(): t.aim_cells(w)
	board.road = roads(); board.paving(); show_routes(); return laid
func pose(n: Node3D, a: String) -> void:
	var p := Models.anim(n)
	if p and p.has_animation(a): p.play(a, 0.15)
func lamp(at: Vector3, c: Color, power: float, r: float, owner_: Node3D = null, eve := 0.0) -> void:
	var l := light.lamp(at, c, power, r, owner_); if eve > 0.0: l.set_meta("eve", eve)          # how much of it shines in the evening light already
## Whom does land hide from the eye? Asked again only when somebody has moved on or the camera has.
var veiled := {}             ## third of a hexagon (and whether somebody large) as one number -> hidden there?
var watched := 0
var veil_age := 0            ## how often the camera has moved on
var eye_was := Vector3.INF
func watch() -> void:
	if foes.is_empty(): return
	if still_eye.origin.distance_squared_to(eye_was) > 0.02: eye_was = still_eye.origin; veiled = {}; veil_age += 1
	var since := Time.get_ticks_usec(); var top := crest(); var n := foes.size(); var first := watched % n
	for j in n:          # it begins with those it did not come to in the last frame
		var f := foes[(first + j) % n]; if not f.seen: continue
		var k := (f.cell.x + 2048) << 16 | (f.cell.y + 2048) << 3 | int(f.s * 3.0) << 1 | int(f.size > 1.5)
		if f.veil == k and f.veil_age == veil_age: continue
		if not veiled.has(k):
			if Time.get_ticks_usec() - since > 300: watched = first + j; return          # the others next time
			veiled[k] = behind_land(f.at + Vector3(0, 0.15, 0), f.cell, top)
		f.veil = k; f.veil_age = veil_age; f.hide_behind(veiled[k])
func behind_land(p: Vector3, own: Vector2i, top := (TOP + 1) * Hex.LEVEL) -> bool:
	var back := still_eye.origin - p; var far := back.length(); back /= far; var at := 0.5
	while at < far:
		var q := p + back * at; at += 0.45
		if q.y > top: return false
		var v := Hex.at(q.x, q.z); if v == own: continue
		var y := board.y_of(v)
		if q.y < y - 0.05 and (not w.land.under.has(v) or q.y > y - 0.9): return true
	return false
## How high the highest land lies: above that nothing hides anybody.
func crest() -> float:
	if not board.lift.is_empty(): return (TOP + 1) * Hex.LEVEL          # it is still rising
	var k := [board.drawn, board.bh.size(), board.outer.size()]
	if k != crest_of: crest_of = k; crest_ = maxi(board.bh.values().max(), 0 if board.outer.is_empty() else board.outer.values().max()) * Hex.LEVEL
	return crest_
var crest_ := 0.0
var crest_of := []
## 0 = noon, 0.5 = sunset, 1 = full night
func set_night(n: float) -> void: night = n; light.set_night(n)

func fresh() -> void:
	skills = []; res = (rules().start if run else Data.START).duplicate(); res.merge({"silver": 0}); var more_: Dictionary = Commanders.ALL[commander].get("start", {}); for k: String in more_: res[k] += more_[k]
	hp = Data.CASTLE_HP; day = 0; rank = 1; if castle: Castle.dress(castle, 1)
	workers = hands(0); hired = 0; hired_on = -1; if run and run.three(): for k: String in Data.ROADS3.more: res[k] += Data.ROADS3.more[k]
	morning = save()
	if life: life.fresh()
func worker_total() -> int: return hands(day) + works.values().filter(func(x): return x.id == "farm" and x.day < day).size() + (hired_today if hired_on == day else 0) + Wager.hands(self)
## Gold buys one more pair of hands for the day: from the second day on, once a day, and dearer each time.
var hired := 0
var hired_on := -1
var hired_today := 0
func can_hire() -> bool: return state == BUILD and day > 0 and (hired_on != day or run != null and rules().hires)
## The trader at the castle (a run): gold for wood, stone or mana, without a worker. Every further deal of a day is dearer.
var deals := 0
var deals_on := -1
func can_trade() -> bool: return state == BUILD and run != null
func deal_price() -> int: return rules().trader.gold + rules().trader.more * (deals if deals_on == day else 0)
## What the trader asks for all that is missing of these costs, and only for that: {"gold": together, "for": the goods, one for each deal}. {} if nothing of his is missing, or if the gold does not reach for his deals and the order both.
func deals_for(c: Dictionary) -> Dictionary:
	var l := []; var sum := 0; if not can_trade() or c.keys().any(func(k): return k != "gold" and not rules().trader.gives.has(k) and res.get(k, 0) < c[k]): return {}          # silver he does not sell: then his deals would help nobody
	for k: String in rules().trader.gives: for i in ceili(maxf(0.0, c.get(k, 0) - res[k]) / rules().trader.gives[k]): sum += deal_price() + rules().trader.more * l.size(); l.append(k)
	return {"gold": sum, "for": l} if l and res.gold >= sum + c.get("gold", 0) else {}
func trade(k: String, asked := false) -> bool:          ## asked: it was offered at a refusal (hud.nudge)
	if not can_trade(): return false
	var c := {"gold": deal_price()}; var s := short_of(c)
	if s != "": sfx.play("click", -10, 0.6); return false
	pay(c); deals = 1 + (deals if deals_on == day else 0); deals_on = day; res[k] += rules().trader.gives[k]; Diary.say("trade", {"for": k, "gold": c.gold}.merged({"asked": true} if asked else {})); sfx.play("gold", -8); hud.changed(); return true
func hire() -> void:
	if not can_hire(): return
	var c := {"gold": Data.HIRE[0] + Data.HIRE[1] * hired}; var s := short_of(c)
	if s != "": sfx.play("click", -10, 0.6); hud.nudge(s); return
	pay(c); hired += 1; hired_today = 1 + (hired_today if hired_on == day else 0); hired_on = day; workers += 1; Diary.say("hire", {"gold": c.gold}); sfx.play("gold", -8); stand_idlers(); hud.changed()
func save() -> Dictionary:
	catch_up()
	return {"tally": tally.duplicate(true), "skills": skills.duplicate(), "stats": stats.duplicate(), "h": w.h.duplicate(), "res": res.duplicate(), "hp": hp, "day": day, "rank": rank, "workers": workers, "hired": hired, "hired_today": hired_today if hired_on == day else 0, "deals": deals if deals_on == day else 0, "towers": towers.values().map(func(t): return [t.id, t.cell, t.lvl, t.day, t.spent.duplicate(), t.side, t.hands, t.dealt, t.picks.duplicate(), t.deed.keep() if t.deed else {}]), "works": works.keys().map(func(v): return [works[v].id, v, works[v].day, works[v].spent.duplicate()])}
## May a tower from a file be built where it stood? Its ground may have another shape by now (data.gd), or it is no tower any more. What can happen to one that stands is no reason: a small one was raised with its ground until that is a crag, new land has its gate near (w.kept), and high fords were no water once (w.brook).
func still_stands(id: String, v: Vector2i, turned: int, sites: Array) -> bool:
	if not Data.TOWERS.has(id): return false
	var on := Hex.stand(Data.shape(id), v, turned); if on.any(func(u): return not w.h.has(u) or w.occ.has(u) or u in sites): return false
	if Data.TOWERS[id].has("base"): return not on.any(func(u): return w.base.has(u))          # it may have made steps of its ground itself
	var bad := w.misfits(id, on); bad.erase("why"); for u in bad: if not w.kept.has(u) and (on.size() > 1 or bad[u] != World.STEEP) and not (w.brook.has(u) and bad[u] == World.WET): return false
	return true
## Says that some were not built again: by day, with no window open, and only after what the day itself has to say (that this is his one second try, or who comes tonight) has been read.
func tell_back(n: int) -> void:
	await get_tree().create_timer(2.8).timeout; while state != BUILD or hud.modal(): await get_tree().create_timer(2.8).timeout
	hud.announce("Day %d" % (day + 1), "1 tower outdated. Refunded." if n == 1 else "%d towers outdated. Refunded." % n)
var returned := 0             ## how many of them there were when the land was last put back
func restore(m: Dictionary) -> void:
	sure = 0
	if run and run.long and state in [NIGHT, OVER]: Kings.clear(self)
	soon.clear(); if state != TITLE: Diary.say("again")          # the same day once more
	skills = m.get("skills", []).filter(func(k): return not Commanders.skill(commander, k).is_empty()); uphold(); Blows.clear(self); Drill.clear(self); queue.clear(); deeds.clear(self)
	forget_night(); tally = m.get("tally", []).duplicate(true); glance = NOWHERE
	for f in foes: f.queue_free()
	for t in towers.values(): t.queue_free()
	for k in works.values(): k.node.queue_free()
	for x in shots: x.node.queue_free()
	for c in crew:
		c.node.queue_free(); if is_instance_valid(c.site): c.site.queue_free()          # what they were building is taken away, scaffold and all
	foes.clear(); towers.clear(); works.clear(); shots.clear(); crew.clear(); queue.clear()
	w.put_back(m.h); board.bh = w.h.duplicate(); board.lift.clear(); res = m.res.duplicate(); res.merge({"silver": 0}); Deed.night_over(self); hp = m.hp; day = m.day; rank = m.get("rank", 1); if castle: Castle.dress(castle, rank)
	workers = m.workers; hired = m.hired; hired_today = m.get("hired_today", 0); hired_on = day if hired_today else -1; deals = m.get("deals", 0); deals_on = day
	stats = m.stats.duplicate()          # what the lost try had won and slain never happened
	if run and not stats.has("met"):          # a run from before the game counted them: all who came in its nights
		stats.met = []; for i: int in day: for k: String in count(i): if not k in stats.met: stats.met.append(k)
	returned = 0; var sites: Array = m.works.map(func(k): return k[1])          # those that cannot stand there any more are not built, and all that was paid for them is in the stores again
	Sites.mute = true
	for t in m.towers:
		if not still_stands(t[0], t[1], t[5], sites): returned += 1; workers += t[6] if t[3] == day else 0; for k in t[4]: res[k] += t[4][k]
		else:
			put_tower(t[0], t[1], true, t[5]); var x: Tower = towers[Tower.key_of(t[0], t[1])]; x.hands = t[6]; x.dealt = t[7]; x.lvl = t[2] if t.size() > 8 or t[2] < 2 else t[2] + 1; x.picks = t[8].duplicate() if t.size() > 8 else []; x.day = t[3]; x.spent = t[4].duplicate(); x.show_level()
			if x.deed: x.deed.recall(t[9] if t.size() > 9 else {}); x.deed.placed(false)
			x.aim_cells(w)
	for k in m.works:
		if not Data.WORKS.has(k[0]) or not w.h.has(k[1]) or w.occ.has(k[1]): returned += 1; workers += int(k[2] == day); for x in k[3]: res[x] += k[3][x]
		else: put_work(k[0], k[1], true); works[k[1]].day = k[2]; works[k[1]].spent = k[3].duplicate()
	for i in gates.size(): wake(i, awake(i))
	pace(); hold(""); pick(NOWHERE); if light_tw: light_tw.kill()
	create_tween().tween_method(set_night, night, 0.0, 1.0); begin_day(false)
	Blows.blessings(self); Deed.lend(self); Sites.look(self); Sites.mute = false
	if returned and not quiet: tell_back(returned)

# ------------------------------------------------------------------ what a run does differently (run.gd); without one everything is as in the first valley
## The land this scene plays on: a run if the title, or --run on the command line, says so.
var went_on := false          ## this scene goes on with a kept run
func open_land(args: Array) -> World:
	var how := Run.coming; Run.coming = {}
	for a: String in args: if a.begins_with("--shot=run"): how = {"seed": int(a.trim_prefix("--shot=run").get_slice("_", 0))}          # pictures (runshow.gd)
	if how.is_empty() and "--run" in args: how = {"seed": 1}; for a: String in args: if a.begins_with("--seed="): how.seed = int(a.get_slice("=", 1))
	if how: for a: String in args: if a.begins_with("--home="): how.home = a.get_slice("=", 1)          # for tests: a home by its name, also one of the old ones
	if how and "--three" in args: how.level = Roads3.LEVEL
	if how and "--fifty" in args: how.level = Long.LEVEL
	Run.level = how.get("level", "")
	if how.has("load"): how = Run.kept(); kept_run = how; went_on = not how.is_empty()
	if how.is_empty(): return World.new()
	if Run.foreseen(how): run = Run.seen.run; run.g = self; return Run.take_seen()
	run = Run.new(); var land_ := run.open(self, how); if land_: return land_
	run = null; kept_run = {}; return World.new()
var kept_run := {}           ## a run that is taken up again
## A run needs no second "begin": it was chosen on the title.
func go_on() -> void:
	var k := kept_run; kept_run = {}; var torn: bool = k.get("night", false); var again: bool = torn and run.second          # he left in the middle of a night: once in a run the day before it comes back, after that only the night itself
	if k: restore(k.now); morning = k.morning; state = TITLE
	if returned: again = false          # towers of his are gone: he gets the day to put others there
	run.second = run.second or torn; hud.begin(); if k and k.get("won", false): Deed.bring_later(self, k.now.get("owed", {})); go_beyond(); for x: Tower in Deed.all(self): x.deed.owed = {}
	if k and k.get("won", false): return
	if k and k.get("land", false): morning_land(); return
	run.keep(save(), false, again); if torn: hud.torn(again)
	run.bound = again; if again: start_night()
## Before the game is left: by day a run is kept as it stands. False only if there was something to keep and it could not be written.
func put_aside() -> bool: return not run or quiet or state != BUILD or run.keep(save())
## Not everybody says that he leaves: the power goes, Steam ends the game. So what was ordered by day is kept too: when the pause menu opens, when another window comes to the front, and else every KEEP seconds. Only if there is something new, and the whole day is compared, so no order has to say that it was given.
const KEEP := 20.0
var keep_in := KEEP
func keep_new() -> void:
	keep_in = KEEP; if not run or quiet or state != BUILD or leaving: return
	var now := save(); if now.hash() != run.wrote: run.keep(now)
## Out of the game, as soon as nothing is read from the disk any more. Quit in the first seconds after the start it stood still for ever.
func leave(code := 0) -> void:
	while Growth.reading(): await get_tree().process_frame
	get_tree().quit(code)
func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST: put_aside(); leave()
	elif what == NOTIFICATION_APPLICATION_FOCUS_OUT: keep_new()
	elif what == NOTIFICATION_EXIT_TREE and not leaving: Run.hush()
## The title: this one leads now, on his hill and in everything on the screen. The first valley lies there already, so nothing has to start anew.
func lead(id: String) -> void:
	if state != TITLE or leaving or run or id == commander or not Commanders.has(id): return          # leaving: the picture for the new valley comes down already, and that one is his who stood here when it was asked for
	commander = id; Commanders.picked = id; Commanders.now = id; House.lead(); Commanders.allies = []; keep_view()
	Growth.Painting.fetch("arrival")          # the other one has a picture of his own: read now, not when the curtain falls
	uphold(); morning = save(); marshal.queue_free(); castle.queue_free(); stand_up(); hud.visible = false; hud.queue_free(); hud = Hud.new(); add_child(hud); if pad: pad.hud = hud
	hud.setup(self); salute()
	if not quiet and not "--cold" in OS.get_cmdline_user_args():
		for n in get_children(): if n is Warm: n.queue_free()          # one at a time, or going to and fro between the two would make the title jerk
		var warm := Warm.new(); add_child(warm); warm.setup(self)
## To the title, or straight into a run: {"seed": n}, {"load": true}, {} = the first valley's title.
func anew(how := {}) -> void:
	if leaving: return
	put_aside(); Hud.Front.page = ""; Run.coming = how; leaving = true; pace()
	if quiet: get_tree().reload_current_scene(); return
	var c := Growth.Curtain.new(); get_tree().root.add_child(c); c.fall("" if how.is_empty() else "Back to your valley" if how.has("load") else "Three roads" if how.get("level", "") == Roads3.LEVEL else "Fifty nights" if how.has("level") else "A growing valley", "" if how.is_empty() else "Day %d" % (Run.kept_of(how.get("level", "")).get("now", {}).get("day", 0) + 1) if how.has("load") else "Five kings, four allies" if how.get("level", "") == Long.LEVEL else "Twelve nights", again)
## The scene once more, as soon as nothing is read from the disk any more (leave).
func again() -> void:
	while Growth.reading(): await get_tree().process_frame
	get_tree().reload_current_scene()
var leaving := false
## Won, and it goes on without end.
func go_beyond() -> void: run.endless = true; next_day(); collect(); morning_land()
func nights() -> int: return run.nights() if run else Data.WAVES.size()
## Who comes on a day (0 is the first): [second, enemy, how many, seconds between them, gate].
func groups(n := day, gates_ := 0) -> Array: return run.plan(n + 1, gates_).groups if run else Data.WAVES[mini(n, Data.WAVES.size() - 1)]
## How many of each, a boss and a troll with a purse apart: {"goblin": 45, "troll": 3, "boss": 1}. gates_: with so many gates (a card that is looked at).
func count(n := day, gates_ := 0) -> Dictionary:
	var o := {}; for q in groups(n, gates_): var k: String = q[7] if q.size() > 7 else q[1]; o[k] = o.get(k, 0) + q[2]
	return o
func tough() -> float: return run.tough(day + 1) if run else Data.TOUGH[mini(day, Data.TOUGH.size() - 1)]
## How hard the angel and the wyrm strike (Deeds): in a run it grows with the enemies, so that they stay worth their price.
func might() -> float: return 45.0 + 45.0 * tough() if run else 90.0
## round_: 1 = the other way, wherever the road parts (a run: Run.sides says who takes which)
func way(i: int, climb := 1, floats := false, round_: Variant = 0) -> Array[Vector2i]: return Flight.way(w, i) if climb == Flight.FLY else Swim.way(self, i, round_) if climb == Swim.SWIM else run.way(i, climb, floats, round_) if run else w.lay(w.land.spawn[i], w.land.gate, climb, floats)
## The same in words for the panel of an enemy, "" where no road parts.
func parts_say(kind: String) -> String:
	var how := tactic_of(kind); return "\n" + Data.TACTICS[how].say if how else ""
## How this face of tonight chooses its road (Data.TACTICS), "" if none of them comes to a fork. k: an enemy, "boss" or "purse".
func tactic_of(k: String) -> String:
	if run: for q in groups(): var tag: String = q[7] if q.size() > 7 else ""; if (tag if tag else q[1]) == k and run.forks(q[1], q[4]): return Run.tactic(q[1], tag)
	return ""
## Something was built, better or gone: do those who look at the towers think of another road now? Then the arrows and the faces show it.
var thought := []
func think_again() -> void:
	if rethought(): show_routes(); if hud and not quiet: hud.show_roads()
func rethought() -> bool:
	if state != BUILD: return false
	var now := []; for k in routes_on(day): if k[1] < Swim.SWIM and World.strays(k[1], k[2]): now.append(way.callv(k))          # and where their trail had to give way
	if not run or not range(w.land.spawn.size()).any(run.parts): var other := now != thought; thought = now; return other
	run.look_round(); run._sure = true; for q in groups(): if Run.tactic(q[1], q[7] if q.size() > 7 else "") in ["careful", "proud"]: now.append([q[1], q[4], sides(q[1], q[4], q[7] if q.size() > 7 else "")])
	run._sure = false; if now == thought: return false
	thought = now; return true
func sides(kind: String, gate: int, tag := "") -> Array: return run.sides(kind, gate, tag) if run else [0]
func hands(n: int) -> int: var l: Array = Data.ROADS3.workers if run and run.three() else rules().workers if run else Data.WORKERS; return l[mini(n, l.size() - 1)]
func best_level() -> int: return 3 if not run else rules().levels + (Long.chapter(day + 1) if run.long and day < 50 else 4 if run.long else 0)
func dawn_gift() -> Dictionary:
	if not run: var d: Dictionary = Data.DAWN.duplicate(); d.gold += toll(); return d
	var o: Dictionary = rules().dawn.duplicate(); for k in rules().dawn_more: o[k] = o.get(k, 0) + rules().dawn_more[k] * (mini(day, Long.now.get("dawn_to", Long.DAWN_TO)) if run.long else day)
	var more: Dictionary = run.gains(); for k in more: o[k] = o.get(k, 0) + more[k]
	o.gold += toll()
	return o
## What the roads bring at dawn, for every enemy gate there is.
func toll() -> int: return int(Skills.number(self, "toll", 0.0)) * (w.land.spawn.size() if run else range(w.land.spawn.size()).filter(awake).size())
## The numbers of a run: the long one has some of its own (Long).
func rules() -> Dictionary: return run.R if run else Data.RUN
func home_view() -> Vector3: return Vector3(w.land.look.x, 0, w.land.look.y)
## How far one may draw back: in a run until about half of the land fits.
func farthest() -> float: return clampf(46.0 + 0.34 * maxf(w.land.box.size.y - 50.0, w.land.box.size.x * 1.2 - 70.0), 60.0, 150.0) if run else w.land.stand.w + maxf(w.land.far - Valley.FAR, 0.0)
## The first look at a new valley: as near as the game is played, but the enemy's gate and the castle both lie in the picture. The first horn brings the eye nearer, unless the player has chosen himself.
var opened := 0.0
func opening() -> void:
	var t: float = light.tilt; light.tilt = 0.0; opened = Daylight.PLAY; look = want
	while opened < Daylight.FLY:
		zoom = opened; want_zoom = opened; framed = 100.0; aim_camera(0.99)          # (framed comes out as 1, as with the panels: they are not there yet)
		if gates.all(func(o): return cam.unproject_position(o.position + Vector3(0, 1.6, 0)).y > Hud.LINE + 28.0 and cam.unproject_position(castle.position).y < get_viewport().get_visible_rect().size.y * 0.84): break
		opened = minf(opened + 0.4, Daylight.FLY)
	zoom = opened; want_zoom = opened; light.tilt = t
func fly_to(p: Vector3) -> void: want = Vector3(p.x, 0, p.z); want_zoom = minf(want_zoom, Daylight.FLY)
## Those who walk together, the group nearest to the castle first: [its first one, how many, the hexagon of its last one, steps to the castle].
func bands() -> Array:
	var l := PackedVector2Array(); for i in foes.size(): if not foes[i].dead and not foes[i].hidden: l.append(Vector2(foes[i].progress(), i))
	l.sort(); var o := []
	for q in l:
		var f := foes[int(q.y)]; var new := true
		for b: Array in o: if Hex.dist(b[2], f.cell) <= 4: b[1] += 1; b[2] = f.cell; new = false; break
		if new: o.append([f, 1, f.cell, f.progress()])
	return o
var band_seen := -1
var band_at := -9999
## By night: to the group nearest to the castle, then to the next one. After some seconds it begins with the nearest again.
func next_band() -> void:
	var l := bands(); if l.is_empty(): next_gate(); return
	var t := Time.get_ticks_msec(); band_seen = 0 if t - band_at > 4000 else (band_seen + 1) % l.size(); band_at = t; var f: Foe = l[mini(band_seen, l.size() - 1)][0]; fly_to(f.position)
## From one enemy gate to the next, those that open tonight first. The first press of a day goes to where most of them came through last night.
var gate_seen := -1
var flown_on := -1           ## the day of the last press
func next_gate() -> void:
	var l := range(gates.size()); l.sort_custom(func(a, b): return int(awake(a)) * 100 - a > int(awake(b)) * 100 - b)
	if flown_on != day and leak_at != NOWHERE: var near := l.duplicate(); near.sort_custom(func(a, b): return Hex.dist(w.land.spawn[a], leak_at) < Hex.dist(w.land.spawn[b], leak_at)); gate_seen = l.find(near[0]) - 1
	flown_on = day; gate_seen = (gate_seen + 1) % l.size(); var c := Hex.centre(w.land.spawn[l[gate_seen]]); fly_to(Vector3(c.x, 0, c.y + 3.0))

# ---- new land in the morning (growth.gd shows it; the bots only get the rules)
## After the stores are filled: new land first, if this is a morning for it, then the day begins.
var idle_was: Array = []       ## who stood there for nothing before the new land came
func morning_land() -> void:
	if not run or not run.grows(day): begin_day(); return
	catch_up(); idle_was = for_nothing(); state = LAND; workers = worker_total(); morning = save()
	if not quiet: run.keep(morning, true); choose_land()          # the bots choose for themselves
func choose_land() -> void: hud.round_words(); growth.ask()
## Land without the choice screen, there at once: for the bots, for tests and pictures.
func take_land(card: String, mouth: int, turn: int, mirror: int) -> void:
	if Diary.me: Diary.offer(Array(run.grow.offers()))
	var p := run.add(card, mouth, turn, mirror); if p == null: begin_day(); return
	if growth: growth.lay(p)
	else: Grow.join(w, p); board.bh.merge(w.h)
	land_lies(p)
## The world has got new land (or has been swapped for one that has it): roads and towers learn of it.
func learn_land() -> void:
	run.settle(w); run.weather(); for t: Tower in towers.values(): run.bless(t); t.aim_cells(w)
	Sites.look(self)          # a tower at the edge of the old land may touch what has come
## The new land lies there, with its gates: the day begins.
func land_lies(p: Grow.Piece) -> void:
	Diary.land(p); learn_land(); if not quiet: var c := Growth.eye_on(p); fly_to(Vector3(c.x, 0, c.y))
	begin_day(); land_told(p)
func land_told(p: Grow.Piece) -> void:
	if not hud or quiet: return
	if for_nothing().any(func(t): return not t in idle_was): soon.append(tell_idle.bind(idle_was)); return          # the new land leads their road past somebody: that comes before all praise
	if p.also.is_empty(): return
	var say := func() -> void: hud.announce("Three roads, one gate" if p.also.size() > 1 else "Two roads, one gate", Grow.card_of(p.card).gift[1], Hud.GOLD); hud.big_sub.add_theme_color_override("font_color", Hud.PALE)
	soon.append(say)          # after the words of the morning, or those would take its place
## No number of a gate outlives new land, so all of them are set up again.
func stand_gates() -> void:
	for n in gates: n.queue_free()
	for l in gate_lamps: glow_lights.erase(l); l.queue_free()
	gates.clear(); gate_lamps.clear(); gate_seen = -1; stage_new()
## The paths the paving follows, asked of any world that holds this land (Grown works on a copy, on a thread).
func lanes(x: World) -> Array:
	var o := []; for c in run.courses_of(x):
		var p := Run.walk(x, c); o.append(p); if c.any(func(s): return s[2]): var q := Run.walk(x, c, 1, false, 1); if q != p: o.append(q)
	o.append_array(still_roads(x, o)); o.append([x.land.gate, x.land.door]); return o

## Three Roads: the roads that were led over. Nobody comes that way any more, but their stones lie there, up to where somebody has built on them.
func still_roads(x: World, live := []) -> Array:
	if not run or not run.three(): return []
	if live.is_empty(): for c in run.courses_of(x): live.append(Run.walk(x, c))
	var o := []; var on := {}; for l in live: for v in l: on[v] = true
	for l: Array in Roads3.stones(x, run.grow.old_roads(), live):
		var part: Array[Vector2i] = []; for v: Vector2i in l:
			if x.occ.has(v): o.append_array(Roads3.lasting(part, on)); part = [] as Array[Vector2i]
			else: part.append(v)
		o.append_array(Roads3.lasting(part, on))          # (between a house and the road there may be three stones left: they go too)
	return o

# ------------------------------------------------------------------ days and nights
func begin_day(income := true) -> void:
	catch_up(); state = BUILD; sfx.music(0.0); if run: run.weather(); run.deal()
	if run and run.long and not quiet: var due := run.boss_soon(); if due: soon.append(Kings.rehearse.bind(self, run.king_key(due)))          # so that nothing has to be loaded in the night
	if life: life.fresh()
	Diary.day()
	for i in gates.size(): if awake(i) and not gates[i].get_meta("awake"): wake(i, true); fx.boom(gates[i].position, 2.0); fx.dust(gates[i].position, 16, 0.6, Color("5a4a4a"))
	if income:
		workers = worker_total(); morning = save(); if run: run.keep(morning)
	var rest: Array = [regrow, show_routes, stand_idlers]; if hud: rest += hud.day_jobs(income)
	if hud and run and not quiet and (run.owes_pick() or Alliance.homeless(self) != ""): rest.append(hud.ask_decree)
	if growth and hud: later(rest); return          # large land: a frame for each, or the morning would begin with a jerk
	for j in rest: j.call()
func collect() -> void: for q in gains(): give(q[0], q[1], q[2])
var hewers := 0              ## workers who were free at the horn: in a run they break stone until dawn (RUN.idle)
## What this morning brings: [what, how much, where its sign rises].
func gains() -> Array:
	var o := []; var lift := 0.0; var gift := dawn_gift(); for k in gift: o.append([k, gift[k], castle.position + Vector3(0, 3.4 + lift, 0)]); lift += 0.8
	if run: for p: Grow.Piece in run.with("mana"): o.append(["mana", Data.GIFTS.mana.mana, board.over(p.land.falls[0].foot if p.land.falls else p.closed) + Vector3(0, 1.2, 0)])          # from its falls
	if Sites.held: o.append_array(Sites.gains(self))
	if run: for p: Grow.Piece in run.with("market"): o.append(["gold", Data.GIFTS.market.gold[p.also.size() - 1], Market.pays(self, p)])          # where roads were joined
	if run and hewers: for k: String in rules().idle: o.append([k, rules().idle[k] * hewers, w.pos(w.land.gate) + Vector3(0, 1.6, 0)])
	for q: Array in Wager.goods(self): o.append([q[0], q[1], castle.position + Vector3(0, 3.4 + lift, 0)]); lift += 0.8          # a wager that was won
	for v: Vector2i in works:
		var at := board.spot(v) + Vector3(0, 1.5, 0); var more := brings(works[v].id, v)
		for k: String in more: o.append([k, more[k], at]); at.y += 0.7
	for t: Tower in Deed.all(self): var up := t.top + 0.4; var more: Dictionary = t.deed.owed if t.deed.owed else t.deed.brings(); for k: String in more: if more[k]: o.append([k, int(more[k]), t.position + Vector3(0, up, 0)]); up += 0.7
	var own: Dictionary = Toll.dawn(self).merged(Tide.dawn(self)).merged(Grove.dawn(self)); for k: String in own: if own[k]: o.append([k, own[k], castle.position + Vector3(0, 3.4 + lift, 0)]); lift += 0.8
	return o
## What a work brings each dawn on this hexagon.
func brings(id: String, v: Vector2i) -> Dictionary:
	var n := w.near(v, func(u): return w.feat.get(u, "") == "forest") if id == "lumber_camp" else w.faces(v) if id == "mine" else 1; var o := {}
	for k: String in Data.WORKS[id].gives: o[k] = Data.WORKS[id].gives[k] * n
	if id == "farm": o.gold += Data.WORKS.farm.wheat * w.golden(v)
	return o
## The new morning before its signs have risen: kept at once, so nobody fights a night twice that he has held.
func tomorrow() -> Dictionary:
	workers = worker_total(); var m := save(); for q in gains(): m.res[q[0]] += q[1]; if q[0] == "gold": m.stats.gold += q[1]
	return m
func give(k: String, n: int, at: Vector3) -> void:
	res[k] += n
	if k == "gold": stats.gold += n
	if hud: fx.label(at, "+%d" % n, {"gold": Color("ffd865"), "wood": Color("e0a868"), "stone": Color("d8dce6"), "mana": Color("7cc4ff"), "silver": Color("dfe3f4")}[k], 46, Models.icon(k)); hud.bump(k)
func routes_on(n: int) -> Array:
	## [gate, climb, floats, the long way round?] for every way the coming enemies can move: what way() is asked with
	var out := []; var asks: bool = run != null and not run._sure; if asks: run.look_round(); run._sure = true          # the towers are looked at once, not for every enemy and fork: that was most of what a look with the hand costs late
	for g in groups(n):
		var f: Dictionary = Data.FOES[g[1]]; if f.climb == Flight.FLY: continue          # not on the ground: skies()
		for b: Variant in sides(g[1], g[4], g[7] if g.size() > 7 else ""): var k := [g[4], f.climb, f.get("float", false), b]; if not k in out: out.append(k)
	if asks: run._sure = false
	return out
## The ways of those who fly that night, one from each of their gates.
func skies(n: int) -> Array:
	var out := []; for q in groups(n): if Data.FOES[q[1]].climb == Flight.FLY: var p := way(q[4], Flight.FLY); if not p in out: out.append(p)
	return out
func roads() -> Array:
	var out := []
	for i in w.land.spawn.size():
		out.append(way(i)); if run and run.parts(i): var p := way(i, 1, false, 1); if p != out[-1]: out.append(p)
	out.append_array(still_roads(w, out)); out.append([w.land.gate, w.land.door])
	return out
## The arrows on tonight's roads. They change with the day and the land, and a trail with what is built or dug on it (Marks sees by itself when they are the same).
func show_routes() -> void:
	if flight: flight.show_ways(skies(day) if state == BUILD else [])
	var rivers := Swim.rivers(self, day) if swim and state == BUILD else []; if swim: swim.show_ways(rivers)
	if state != BUILD: marks.routes = []; return
	var taken := []; var show := []
	var weight := func(x: Variant) -> int: return x * 2 if x is int else 1
	var list := routes_on(day); list.sort_custom(func(a, b): return a[1] * 3 + weight.call(a[3]) < b[1] * 3 + weight.call(b[3]))
	for k in list:
		if k[1] == Swim.SWIM: continue          # blue, on the water
		var p := way.callv(k) as Array[Vector2i]; var c := Color("5cffb0") if k[2] else (Color("b9f04e") if k[1] > 1 else Color("ff5a3c"))
		if p in taken: continue
		taken.append(p); show.append([p, Color(c, 0.95), [0.0, 0.26, -0.26][mini(taken.size() - 1, 2)]])
	for q: Array in rivers: if not show.any(func(x): return x[0].has(q[0][q[1]])): show.append([q[0].slice(q[1]), Color(Swim.HUE, 0.95), 0.0])          # where they go ashore and nobody else walks tonight
	for k in list: if k[1] == Swim.SWIM: var p := way.callv(k) as Array[Vector2i]; var ashore := p.slice(Swim.shore(self, k[0])); if not show.any(func(x): return x[0] == ashore): show.append([ashore, Color(Swim.HUE, 0.95), 0.0, "only if pointed at"])
	marks.show_routes(show)
## What the decrees and the commander's skills do for towers: after every change of them.
func uphold() -> void:
	Tower.laws = (run.decrees.map(func(k): return Data.DECREES[k]) if run else []) + Skills.laws(self) + Sites.laws(); Grove.reckon(self)
	for t: Tower in towers.values(): t.aim_cells(w)
	Deeds.stand(self); Foe.hush = Deeds.peace(self)
func start_night() -> void:
	if state != BUILD: return
	if run and run.owes_pick() and not quiet: hud.decree(); return          # first the ally and the decree of this morning
	if not quiet and not Alliance.housed(self): hud.nudge("Place the house first"); return
	catch_up(); hold(""); pick(NOWHERE); finish_orders(); state = DUSK; marks.routes = []; sfx.play("horn", -3); stand_idlers(); if workers <= 0: learn("horn")
	alarm.clear(); alarms = 0; calm = false; fire.clear(); waits.clear(); began_at = speed
	queue = []; held = false; night_t = -1.0; castle_cd = 0.0; slain = 0; through = 0; for t: Tower in towers.values(): t.alone = false
	forget_night(true)
	hewers = workers          # who is idle now breaks stone until dawn
	if run:
		run.decide(day + 1); run.keep(save(), false, true); queue = run.muster(day + 1); if run.grows(day + 1) and not quiet: run.think()
	else: for g in groups(): for i in g[2]: queue.append([g[0] + i * g[3], g[1], g[4]])
	queue.sort_custom(func(a, b): return a[0] < b[0]); total = queue.size(); if not quiet: Horde.choose(queue)
	Blows.clear(self); Drill.clear(self)
	Deeds.stand(self); Foe.hush = Deeds.peace(self); deeds.clear(self)
	fallen.clear(); risen = 0; landed = 0; Deed.nightfall(self)          # after the save: who comes back to this night pays anew
	Wager.horn(self); Diary.horn(); if quiet: state = NIGHT; return
	if run and queue: var p := way(queue[0][2]); fly_to(w.pos(p[mini(3, p.size() - 1)])); want_zoom = Daylight.PLAY if want_zoom == opened else minf(want_zoom, Daylight.HORN); opened = 0.0          # where the first of them will come out, and near enough to see who they are
	later(hud.night_jobs() + [func(): sfx.music(1.0), salute])
	light.turn(false); light_tw = create_tween(); var t := light_tw; t.tween_method(set_night, 0.0, 1.0, 2.6); t.tween_callback(night_falls)
func dawn() -> void:
	state = DAWN; pace(); Diary.night(true); if run and run.long: Kings.clear(self)
	count_night(); Deed.dawns(self); tally = Tally.count(self)
	Drill.go_home(self)
	for t: Tower in towers.values(): t.target = null; t.wind = -1
	if day >= nights() - 1 and not (run and run.endless): finish(true); return
	next_day(); Wager.settle(self)
	if quiet: collect(); morning_land(); return
	if run: morning = tomorrow(); run.keep(morning, run.grows(day))
	hud.dawn(); sfx.play("wave_clear" if ResourceLoader.exists("res://assets/audio/wave_clear.wav") else "chest", -5)
	var t := create_tween(); t.tween_interval(0.8); t.tween_callback(light.turn.bind(true)); t.tween_method(set_night, 1.0, 0.0, 2.4); t.tween_callback(func(): collect(); sfx.play("gold", -6); morning_land())
var held_with := 0.0         ## the castle at the end of the night, before it was mended
## The night as the morning tells it: who came through and by which gate, what that took from the castle, what every tower dealt. Counted here, because the match log is off in tests.
var leaks := {}              ## "gate/kind" -> how many
var leakers := {}            ## kind -> [its name, what one of them takes]
var leak_at := NOWHERE       ## the gate that cost the most, as a place: new land gives the gates other numbers
var night_lost := 0.0
var night_dealt := {}        ## a tower's instance id -> its damage of that night
var night_told := false      ## there was a night since the match began or was loaded
var unowned := 0.0           ## tonight: the health enemies lost to nobody's tower: the castle's bowmen, the commander's skills
var tally := []              ## the board of the last night (tally.gd): one row a tower, kept with the run
var glance := NOWHERE        ## the tower whose row on that board is pointed at: it is shown on the land as if it were picked
func forget_night(begins := false) -> void:
	leaks = {}; caught = {}; leakers = {}; leak_at = NOWHERE; night_lost = 0.0; night_dealt = {}; night_told = begins; unowned = 0.0
	if begins: for t: Tower in towers.values(): t.set_meta("horn", t.dealt); t.swung = 0.0
func count_leak(f: Foe) -> void:
	var k: String = f.tag if f.tag else f.kind; var at := "%d/%s" % [f.from, k]; leaks[at] = leaks.get(at, 0) + 1; night_lost += minf(hp, f.d.hit)
	Wager.leaked(self, f)
	if not leakers.has(k): var l := groups().filter(func(q): return q.size() > 7 and q[7] == k); leakers[k] = [l[0][6] if l else f.d.name, f.d.hit]
func count_night() -> void:
	for t: Tower in towers.values(): if t.has_meta("horn"): night_dealt[t.get_instance_id()] = t.dealt - t.get_meta("horn")
	var cost := {}; for k: String in leaks: var i := int(k.get_slice("/", 0)); cost[i] = cost.get(i, 0.0) + leaks[k] * leakers[k.get_slice("/", 1)][1]
	for i: int in cost: if cost[i] == cost.values().max(): leak_at = w.land.spawn[i]; break
	if not run: return
	var met: Array = stats.get("met", []).duplicate(); for k: String in count(): if not k in met: met.append(k)
	stats.met = met          # kept with the run
## Has this kind not come yet in this run? (No night was counted yet, on the first day or in a picture that begins later: when it may come for the first time.)
func is_new(k: String) -> bool: return day == range(Data.WAVES.size()).filter(func(i): return Data.WAVES[i].any(func(q): return q[1] == k))[0] if run == null and Data.traits(k).any(func(x): return Data.TRAITS.has(x)) and Data.WAVES[mini(day, Data.WAVES.size() - 1)].any(func(q): return q[1] == k) else run != null and Data.FOES.has(k) and (not k in stats.met if stats.has("met") else rules().first[k] == day + 1)
## The same under the heading "Tonight", where it has to say that it is over: "Last night -36: 18 Wolf Riders".
func last_says() -> String: var s := night_says(); return s.replace("Castle -", "Last night -") if s.begins_with("Castle") else "" if s == "" else "Last night: nobody through"
## "Castle -36: 18 Wolf Riders", those that cost the most first, at most three kinds. "" if there was no night yet.
func night_says() -> String:
	if not night_told: return ""
	if leaks.is_empty(): return "Nobody through"
	var n := {}; for k: String in leaks: var i := k.get_slice("/", 1); n[i] = n.get(i, 0) + leaks[k]
	var l := n.keys(); l.sort_custom(func(a, b): return n[a] * leakers[a][1] > n[b] * leakers[b][1])
	return "Castle -%d: %s" % [ceili(night_lost), ", ".join(l.slice(0, 3).map(func(k): return leakers[k][0] if not Data.FOES.has(k) else "%d %s" % [n[k], leakers[k][0] if n[k] == 1 else Data.many(k)]))]
func next_day() -> void:
	day += 1; if run and run.long: run.boss_done(day); run.learn()
	if run and run.long and day % Long.LONG == 0: run.second = false          # a new chapter, a new second try
	held_with = hp; hp = minf(Data.CASTLE_HP, hp + (rules().mend if run else 10.0) + (rules().get("king_mend", 0) if run and (run.boss.nights.has(day) and run.boss.left.is_empty() if run.long else not run.king_of(day).is_empty()) else 0) + Skills.number(self, "mend", 0.0)); if Grove.here(self): uphold()          # his towers are a dawn older
## In the long run a day can be tried again once in each chapter, after a lost night or out of the middle of one: an evening's work is not to end with one surprise. The same second try as for somebody who leaves in the night (go_on).
func may_again() -> bool: return run != null and run.long and not run.second and not quiet
func day_again() -> void: run.second = true; Records.fell = false; hud.try_again(); run.keep(save())
func finish(won: bool) -> void:
	sure = 0
	var again: bool = not won and may_again()          # he may try this day once more: then nothing is over yet, and the run stays on the disk as it was at the horn
	if run and not quiet and not again: Records.ended(run.seed_, day + int(won), won, run.endless)
	state = OVER; Drill.go_home(self); Deed.night_over(self); pace(); marks.routes = []; hold(""); if not won: Diary.night(false)
	Diary.over(won)
	if run and not quiet and not again: Run.forget(); if won: morning = save(); morning.owed = Deed.to_bring(self); run.keep(morning, false, false, true)          # a won valley can go on, also tomorrow
	if quiet: return
	if won: light.turn(true); create_tween().tween_method(set_night, 1.0, 0.0, 3.0)
	sfx.play("victory" if won else "defeat", -4); hud.over(won)
	if not won: life.fall()

func _process(dt: float) -> void:
	var real := dt / maxf(Engine.time_scale, 0.001)
	if quiet: return
	keep_in -= real; if soon: soon.pop_front().call()
	elif keep_in <= 0.0: keep_new()          # never in a frame that has something else to do
	fly(real); step(minf(dt, 0.1)); march(dt); draw_bars(); watch()
	if state != TITLE: point(); glide(real)
	hud.tick(real)
var said := {}                ## what the skills have answered so far (Skills.number),
var said_of := []             ## [which skills, who leads, who leads the scene, the allies] that was,
var sure := 0                ## and whether to look if that has changed: 0 = at every question, 1 = a step of the night has begun, 2 = and it has been looked up in it
func step(dt: float) -> void:
	if state != NIGHT and state != OVER: if shots: fly_shots(dt)          # what was still in the air when the last one fell comes down
	if state != NIGHT and state != OVER: return
	if state == NIGHT:
		night_t += dt; sure = 1
		while queue and queue[0][0] <= night_t:
			var i := next_out(); if i < 0: break
			spawn(queue.pop_at(i))
		if queue.is_empty() or queue[0][0] > night_t: held = false
	entered.clear()
	for f: Foe in foes.duplicate(): f.step(dt, self)
	if state == NIGHT:
		Traits.step(self, dt); if run and run.long: Kings.step(self, dt)
		Blows.step(self, dt); if not quiet: Voices.step(self)
		deeds.step(self, dt); Deed.night(self, dt)
		for t: Tower in towers.values(): t.step(dt, self)
		Drill.step(self, dt)
		guard(dt)
	fly_shots(dt); if not quiet: Antics.of(self).feel()
	sure = 0
	if state == NIGHT and speed > 1.0 and not quiet: watch_gate()
	if state == NIGHT and queue.is_empty() and foes.is_empty() and away.is_empty(): dawn()
var held := false          ## somebody waits inside the gate
## Who of those that are due comes out of the gate now, -1 for nobody. In a set with "hold" they wait inside while so many are on the land already, until one has fallen: cutpurses and the rats of the Rat King let all others go first, any other boss waits for nobody. What towers and raisers wake is not held.
func next_out() -> int:
	var hold: int = Long.now.get("hold", 0) if run and run.long else 0; if hold == 0: return 0
	if foes.size() < hold and not held: return 0          # nobody waits: they come as they always did
	held = true
	var rats: bool = Kings.crowd(run.king_key(day + 1)); var small := -1
	for i in queue.size():
		var q: Array = queue[i]; if q[0] > night_t: break
		if q[5] == "boss" and not rats: return i
		if foes.size() >= hold: continue
		if q[1] != "sneak" and q[5] != "boss": return i
		if small < 0: small = i
	return small
func spawn(q: Array) -> void:
	var f := Foe.new(); add_child(f); var d: Dictionary = Data.FOES[q[1]]; Foe.none = run != null and run.long and q[5] == "boss" and Kings.crowd(run.king_key(day + 1)); f.setup(q[1], way(q[2], d.climb, d.get("float", false), q[6] if q.size() > 6 else 0), tough()); f.from = q[2]; Foe.none = false
	if run: run.arm(f, q)
	if not quiet: Horde.heads(f, q)
	if d.climb == Swim.SWIM: Swim.enters(self, f)
	f.place(self); foes.append(f)
	if not quiet:
		fx.flash(f.position + Vector3(0, 0.8, 0), Color(1, 0.3, 0.1), 2.2, 0.3)
		if run and run.long and q[5] == "boss" and (run.boss_came == 1 or not Kings.crowd(f.court.key)) or q[1] in ["troll", "lich"] and not run_of_many(q[1]) or q[1] in ["wyvern", "juggernaut", "necromancer", "champion"] and not foes.any(func(x): return x != f and x.kind == q[1]): sfx.play("boss", -6); hud.shout("%s!" % (q[4] if run and q[4] != "" else Data.FOES[q[1]].name), Data.FOES[q[1]].color); fx.shake = 0.12
		if q.size() > 5 and q[5] == "boss" and (not run or not run.long or run.boss_came == 1): Omen.come(self, f)
		Antics.of(self).enters(f); var m := f.model; m.scale = Vector3.ONE * 0.2; create_tween().tween_property(m, "scale", Vector3.ONE * f.bulk * f.grown * f.drawn, 1.1 if f.leads else 0.3).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
## In the long run trolls and liches come by the dozen: only the first of each kind is called out.
func run_of_many(k: String) -> bool: return run != null and run.long and foes.filter(func(x): return x.kind == k).size() > 1
func foe_hits(f: Foe) -> void:
	if state != NIGHT: return
	var stays: bool = run != null and run.long and f.tag == "boss" and day == Long.NIGHTS - 1          # the great foe does not leave: he strikes until he falls or the castle does
	if deeds.shields(self, f):
		if stays: f.hit_t = 3.0
		else: slips(f, false)
		return
	count_leak(f)
	var was := hp; hp = maxf(0, hp - f.d.hit); Diary.through(f); Deed.bleeds(self, was - hp, f)
	if not quiet: sfx.play("leak", -9); Voices.say(self, f, "strike"); fx.shake = maxf(fx.shake, minf(0.03 + f.d.hit * 0.012, 0.35)); fx.chips(f.position + Vector3(0, 0.7, -0.3), Color("efeae0"), 5); hud.hurt(); if pad: pad.shake(0.35, 0.75, 0.22)
	if life: life.struck()
	if hp <= 0: finish(false)
	elif stays: f.hit_t = 3.0
	else: slips(f)
var through := 0             ## how many have struck the castle tonight and are gone
## Whoever reaches the gate strikes once and is gone, without leaving gold: so a leak costs what it is worth and not the whole castle.
func slips(f: Foe, harm := true) -> void:
	f.dead = true; foes.erase(f); through += 1; if f.tag == "boss" and run and run.long: run.boss_past.append(clampf(f.hp / f.full, Kings.LEAST, 1.0))
	if quiet: f.queue_free(); return
	if harm and f.d.hit >= 1.0: fx.label(f.position + Vector3(0, f.d.size + 0.9, 0), "-%d" % f.d.hit, Color("ff7a62"), 44 if f.d.hit < 10 else 64)
	fx.dust(f.position, 12, 0.3 * f.d.size + 0.15, Color("4a3f55")); f.leave()
var fallen := []             ## who fell where, for the necromancers (Traits.fell)
var landed := 0              ## how many orcs came ashore from rafts tonight
var risen := 0               ## how many have stood up again as skeletons tonight
const LITTER := 5              ## so many of a crowd count as one kill
func foe_dies(f: Foe) -> void:
	var rat := f.trick != "" and Kings.crowd(f.court.key); var loot := int(Skills.number(self, "bounty", 0.0)); if loot and f.d.gold and not rat: f.d = f.d.duplicate(); f.d.gold += loot
	if not rat or run.boss_fell % LITTER == 0: Deeds.leap(self, f); Deed.fallen(self, f, by); Toll.fell(self, f); Tide.fell(self, f)          # ninety tiny ones are not ninety kills for whoever lives on kills
	Traits.fell(self, f)
	if quiet and f.sneaks: var c_: String = by.id if by else "castle"; caught[c_] = caught.get(c_, 0) + 1
	foes.erase(f); slain += 1; stats.slain += 1; res.gold += f.d.gold; stats.gold += f.d.gold
	if f.trick: Kings.fell(self, f)
	if f.tag == "boss" and state == NIGHT and (not rat or run.boss_fell >= ceili(run.boss_sent * Kings.FELLED) and not run.boss_paid):
		if rat: run.boss_paid = true
		win_hoard(f)          # not when an arrow that was still in the air fells him after the castle
	if quiet: f.queue_free(); return
	f.fall(); if f.d.gold > 0: fx.coin(f.position + Vector3(0, f.d.size * 0.5 + 0.2, 0) + cam.global_basis.x * 1.1, f.d.gold, f.d.size > 1.5, zoom > 28)
	fx.blaze.death(f.position, f.d.size, f.d.gold, Color(0.45, 1.0, 0.62) if f.casts or f.kind in ["skeleton", "lich"] else Color(0.72, 0.62, 1.0)); Voices.say(self, f, "die"); hud.bump("gold")
	if f.d.size > 1.5: fx.boom(f.position, 1.8); sfx.play("crumble", -6 if f.tag == "boss" else -17)          # under his own fall, not over it
	if state == NIGHT and queue.is_empty() and foes.is_empty(): fx.ring(f.position, Color(1, 0.82, 0.35), 2.5, 0.7); fx.flash(f.position + Vector3(0, f.d.size * 0.6, 0), Color(1, 0.94, 0.72), 3.0, 0.3)          # the last one of the night
## A king has fallen on the way: what he carried goes into the stores. Who reaches the castle takes it along.
func win_hoard(f: Foe) -> void:
	var h := Data.hoard(f.d.name); var up: float = maxf(f.d.size + 0.9, zoom * 0.1); Diary.won_hoard()
	for k: String in h: give(k, h[k], f.position + Vector3(0, up, 0)); up += maxf(1.7, zoom * 0.075)          # one above the other, also from afar: the words keep their size on the screen
	if quiet: return
	var gold := Color(1, 0.8, 0.35); var words := "%s slain!" % f.d.name; fx.shake = maxf(fx.shake, 0.12); fx.ring(f.position, Color(1, 0.85, 0.4), 3.4, 0.8); fx.burst(f.breast(), fx.quad, fx.additive(gold), 30, 4.2, 1.3, 0.28, 1.0, 1.0, 60.0, 1.2)
	if foes.is_empty() and queue.is_empty(): fx.label(f.position - cam.global_basis.y * maxf(2.2, zoom * 0.12), words, Color("ffd865"), 36)          # he was the last one: the banner is the morning's, so they stand small at his feet, where it does not cover them
	else: hud.shout(words, Color("ffd865"))
var yard := {}               ## the hexagons the castle's own bowmen reach,
var yard_of := NOWHERE       ## and where the castle stood when they were counted
func guard(dt: float) -> void:
	castle_cd -= dt
	if castle_cd > 0: return
	var best: Foe = null; var least := INF; var home := w.land.castle
	if yard_of != home: yard_of = home; yard = {}; for q: Array in Hex.near(home.x & 1, 4): yard[home + q[1]] = true
	for f: Foe in foes:
		if yard.has(f.cell) and not f.hidden and f.progress() < least: least = f.progress(); best = f
	if best: castle_cd = maxf(castle_cd, -dt) + 0.8; loose("arrow", castle.position + Vector3(0.9, 2.0, 0.6), best, bow(), null)
func bow() -> float: return 7.0 * (1.0 + rules().bow * day if run else 1.0) * Skills.number(self, "bow", 1.0)

# ------------------------------------------------------------------ shots
## Seconds a shot flies: so many before all, and so many for every unit of the way (a hexagon is 1.73). arc = how high it goes, as a share of that way.
const FLIGHT := {"arrow": [0.0, 0.0667, 0.10], "quarrel": [0.0, 0.040, 0.035], "spear": [0.0, 0.045, 0.03], "burr": [0.0, 0.062, 0.14], "stone": [0.42, 0.055, 0.34], "boulder": [0.80, 0.068, 0.46], "pig": [0.62, 0.062, 0.56], "cow": [0.70, 0.066, 0.56], "goat": [0.58, 0.060, 0.56]}
class Shot:
	var node: Node3D; var kind: String; var from: Vector3; var dmg: float; var tower: Tower
	# what flies to a place: an arrow or a quarrel goes after its foe, a stone falls where it was thrown
	var foe: Foe; var straight := false; var to: Vector3; var t := 0.0; var dur: float; var arc: float; var way: float
	var wide: float; var axis: Vector3; var turns: float
	# a blow that runs outwards (rush)
	var runs := false; var gone := 0.0; var far: float; var cells: Dictionary; var hit := {}; var stagger: float; var line := []
	# the Thane's weapons (ForgeShots): the how manieth of its volley (a spear: how many it has gone through), whether it has left yet, where it was a moment ago
	var nr := 0; var begun := false; var was: Vector3; var off: Vector3
func loose(kind: String, from: Vector3, f: Foe, dmg: float, t: Tower) -> void:
	var n: Node3D = Node3D.new() if quiet or kind in Fx.DRAWN else fx.shell(kind); add_child(n); n.position = from; var way_: float = (t.start() if t else from).distance_to(f.chest())          # (never from the hand that moves: Tower.start)
	var x := Shot.new(); x.node = n; x.kind = kind; x.from = from; x.foe = f; x.to = f.chest(); x.dur = FLIGHT[kind][0] + way_ * FLIGHT[kind][1]; x.arc = FLIGHT[kind][2]; x.dmg = dmg; x.tower = t; x.straight = kind in ["arrow", "quarrel", "spear", "burr"]
	if not x.straight:
		x.wide = t.splash(); x.to = will_be(f, x.dur); x.axis = Vector3(randf_range(-1, 1), randf_range(-0.4, 0.4), randf_range(-1, 1)).normalized(); x.turns = 4.0 if kind == "boulder" else 10.0
		if kind in Tower.BEASTS: var way := way_dir(from, x.to); x.axis = Vector3(way.z, 0.0, -way.x); x.turns = (LEAVES + PI) / x.dur; var big := n.scale; n.basis = Basis.looking_at(way) * Basis(Vector3.RIGHT, LEAVES) * Basis.from_scale(big)          # head over heels, once round and on to its back
	shots.append(x)
## It leaves: launch, flight and shadow are told to the effects at once (Fx.leaves).
func trail_of(x: Shot) -> void:
	var to := will_be(x.foe, x.dur) + x.foe.aside + Vector3(0, x.foe.size * x.foe.drawn * 0.55, 0) if x.straight and is_instance_valid(x.foe) and not x.foe.dead else x.to          # an arrow goes after him: it knows beforehand where they will meet
	fx.leaves(x, to, x.from.distance_to(to) * x.arc)
static func way_dir(a: Vector3, b: Vector3) -> Vector3: var q := Vector3(b.x - a.x, 0.0, b.z - a.z); return q.normalized() if q.length() > 0.01 else Vector3.FORWARD
const LEAVES := 5.44          ## how an animal lies in the sling as that opens (little_trebuchet.glb, "fire" at 0.34 s): so far it has tipped back
## A dead pig or a cow, or two goats at once: those fly side by side and land a little apart, the second a moment later.
const APART := 1.5
func throw_beasts(t: Tower, f: Foe, n: float) -> void:
	var from := t.eye(); var many := t.many(); fx.dust(from, 4, 0.2 * t.wide(), Color("b9ab92")); sfx.play("whirl", -10, 0.62); sfx.play("lob", -9, 0.88)
	for i in many:
		loose(t.beast(), from, f, n, t); if many < 2: continue
		var x: Shot = shots[-1]; var way := way_dir(from, x.to); var by := Vector3(-way.z, 0.0, way.x) * APART * (i - (many - 1) * 0.5); x.to += by; x.dur += 0.13 * i; x.turns = (LEAVES + PI) / x.dur
		var v := Hex.at(x.to.x, x.to.z); if board.known(v): x.to.y = board.over(v).y
## Where somebody will be in so many seconds if nothing stops him: round every bend of his road, on his own side of it, and slower where he is slower.
func will_be(f: Foe, secs: float) -> Vector3:
	var i := f.i; var s := f.s; secs -= maxf(f.frozen, 0.0)
	if f.duel != null and f.held(): secs = 0.0          # a soldier holds him: there he stays
	while secs > 0.0 and not f.at_gate and not f.air:
		var last := i >= f.path.size() - 1; var pace: float = f.d.speed / 1.732 * (f.haste[mini(i, f.haste.size() - 1)] if f.haste else 1.0) * (1.0 if f.slow <= 0.0 else f.chill if f.bulk == 1.0 else (1.0 + f.chill) / 2) * Foe.hush.get(f.path[i], 1.0) * (1.0 if f.wet else Foe.grass); var end := f.stop if last else 1.0
		if s + pace * secs < end: s += pace * secs; break
		secs -= maxf(end - s, 0.0) / pace
		if end < 1.0: s = maxf(s, end); break
		s = 0.0; i += 1
	if f.air: var on := f.path.size() - 1; var far := minf(i + s + secs * f.speed * f.rate() / 1.732, on + f.stop); i = mini(int(far), on); return Flight.at(self, f.path, i, far - i, f.lane) + Vector3(0, f.high, 0)
	var q := w.along(f.path, i, s); return q[0] + Vector3(-q[1].y, 0, q[1].x) * f.lane
## How fast a blow runs outwards from its tower, in units a second: the long bolt, the bear's fire, the shaking of the ground.
const PACE := {"pierce": 46.0, "spear": 22.0, "blast": Fx.FIRE, "quake": 12.0}
## Such a blow strikes everybody in the tower's reach once, in the moment it comes by.
func rush(t: Tower, n: float) -> void:
	var kind: String = t.d.kind; var from := t.eye(); var look_ := t.front(); if kind == "quake": from = Vector3(from.x, t.position.y, from.z) if t.muzzle else t.position + Vector3(look_.x, 0.0, look_.y) * 2.4          # where his blow comes down: right before him
	var start := t.start() if t.muzzle else from          # from is only for the eye
	var far := 0.0; for v: Vector2i in t.cells: far = maxf(far, Hex.centre(v).distance_to(Vector2(start.x, start.z)))
	var x := Shot.new(); x.runs = true; x.node = fx.shell(kind) if kind == "pierce" and not quiet else Node3D.new(); x.kind = kind; x.from = start; x.far = far + 0.95; x.cells = t.cells; x.dmg = n; x.tower = t; x.stagger = t.stagger(); add_child(x.node); x.node.position = from; shots.append(x)
	if quiet: return
	if kind == "pierce": var line := bolt_way(t, from); fx.blaze.muzzle(from, line[1] - from, Blaze.of(t), Blaze.weight(t), true); fx.streak(line, Color(Blaze.of(t), 0.55), 0.17 * Blaze.grade(t), along_line(line, INF)[1] / PACE.pierce, 0.20)          # broad in the tower's colour, and white within
	match kind:
		"pierce": x.line = bolt_way(t, from); fly_bolt(x, 0.01); fx.streak(x.line, Color(1.0, 0.93, 0.74, 0.8), 0.13, along_line(x.line, INF)[1] / PACE.pierce); fx.flash(from, Color(1, 0.95, 0.8), 1.1, 0.12); fx.dust(from, 4, 0.2); sfx.play("siege_bolt", -9.5)
		"blast": fx.fire(t, from, far + 0.6); fx.shake = maxf(fx.shake, 0.06); sfx.play("bear_fire", -7)
		"quake" when t.d.get("anvil", false): FxForge.of(self).anvil(t, from, PACE.quake, far + 0.6)
		"quake": fx.quake(t, from, PACE.quake, far + 0.6); sfx.play("quake", -5)
## A spear goes at one enemy; with Straight Through it flies on along that line to the end of the reach and strikes all who walk within LINE of it, each with a smaller share of the blow than the one before (Ups, through).
const LINE := 0.7
func throw_spear(t: Tower, f: Foe, n: float) -> void:
	var from := t.mouth(1) if Blows.echo == t else t.eye()          # the second throw of two is the second squire's, from his own hand
	sfx.play("spear_throw", -17, 1.1); if not t.law.has("through"): loose("spear", from, f, n, t); return
	var start := t.start(int(Blows.echo == t)); var a := Vector2(start.x, start.z); var to := f.chest(); var way := Vector2(to.x, to.z) - a; var far := way.length() + 1.0; way = way.normalized()
	while far < 40.0 and t.cells.has(Hex.at(a.x + way.x * (far + 0.2), a.y + way.y * (far + 0.2))): far += 0.2          # on to where his reach ends on this line, never up the cliff beside it
	var x := Shot.new(); x.runs = true; x.node = Node3D.new() if quiet else fx.shell("spear"); x.kind = "spear"; x.from = start; x.foe = f; x.to = to; x.far = far; x.cells = t.cells; x.dmg = n; x.tower = t; add_child(x.node); x.node.position = from; shots.append(x)
	if not quiet: x.line = spear_way(from, to, far); fly_bolt(x, 0.01); fx.streak(x.line, Color(1.0, 0.95, 0.82, 0.35), 0.07, far / PACE.spear)
## From the squire's hand to that chest, then on over the ground, its point down in the earth at the end.
func spear_way(from: Vector3, to: Vector3, far: float) -> Array:
	var a := Vector2(from.x, from.z); var way := Vector2(to.x, to.z) - a; var gone := way.length(); way = way.normalized(); var pts := [from, to]
	var over_ := func(d: float) -> float: var p := a + way * d; var v := Hex.at(p.x, p.y); return board.over(v).y if board.known(v) else to.y - 0.5
	gone += 0.9; while gone < far - 0.5: var p := a + way * gone; pts.append(Vector3(p.x, over_.call(gone) + 0.5, p.y)); gone += 0.9
	var q := a + way * far; pts.append(Vector3(q.x, over_.call(far) + 0.06, q.y)); return pts
## What one sees where a spear strikes: splinters and a little dust, and he staggers back.
func speared(f: Foe, away: Vector2) -> void:
	fx.blaze.prick(f.breast(), Vector3(away.x, 0, away.y), Blaze.WHITE, 1.2); fx.chips(f.breast(), Color("b98a52"), 6); fx.jolt(f, away, 0.12, 0.5, 0.3); Voices.struck(self, f, -13, 0.85)
## The line a bolt flies: out of the crossbow, down to the height of a chest and along the row; its end lies in the ground, or in the wall that stops it.
func bolt_way(t: Tower, from: Vector3) -> Array:
	var a := Vector2(from.x, from.z); var row: Array = t.cells.keys().filter(func(v): return Hex.centre(v).distance_to(a) > 0.8); row.sort_custom(func(u, v): return Hex.centre(u).distance_to(a) < Hex.centre(v).distance_to(a)); if row.is_empty(): row = [t.foot[0]]
	if t.d.has("sees"): var b := Hex.centre(row[-1]); row = row.filter(func(v): return Geometry2D.get_closest_point_to_segment(Hex.centre(v), a, b).distance_to(Hex.centre(v)) < 0.9)          # painted hexagons need not lie in a row: it flies to the furthest
	var pts := [from]; for v: Vector2i in row: pts.append(board.over(v) + Vector3(0, 0.55, 0))
	for k in 3: for i in range(1, pts.size() - 1): pts[i].y = maxf((pts[i - 1].y + pts[i].y * 2.0 + pts[i + 1].y) * 0.25, board.over(row[i - 1]).y + 0.35)
	var end: Vector2i = row[-1]; var look_ := t.front(); var ahead_ := Hex.at(Hex.centre(end).x + look_.x * 1.73, Hex.centre(end).y + look_.y * 1.73); var on := Vector3(look_.x, 0, look_.y)
	if board.known(ahead_) and board.y_of(ahead_) > board.y_of(end) + 0.4: pts[-1] = board.over(end) + on * 0.80 + Vector3(0, 0.45, 0)
	else: pts[-1].y = lerpf(pts[-1].y, board.over(end).y, 0.35); pts.append(board.over(end) + on * 0.75 + Vector3(0, 0.06, 0))
	return pts
## The point so far along a line, and how long all of it is.
func along_line(pts: Array, far: float) -> Array:
	var gone := 0.0
	for i in pts.size() - 1:
		var n: float = pts[i].distance_to(pts[i + 1])
		if gone + n >= far: return [pts[i].lerp(pts[i + 1], (far - gone) / maxf(n, 0.001)), far]
		gone += n
	return [pts[-1], gone]
func fly_bolt(x: Shot, far: float) -> void: face_way(x.node, along_line(x.line, far)[0], along_line(x.line, far + 0.3)[0])
func face_way(n: Node3D, p: Vector3, to: Vector3) -> void:
	if p.distance_to(to) < 0.01: n.position = p; return
	var size := n.scale; n.look_at_from_position(p, to, Vector3.UP if absf((to - p).normalized().y) < 0.99 else Vector3.RIGHT); n.scale = size
## A blow that runs outwards goes on for this moment and strikes whom it has come to.
func run_on(x: Shot, dt: float) -> void:
	x.gone += PACE[x.kind] * dt; var at := Vector2(x.from.x, x.from.z); var cells := x.cells; var hit := x.hit; var far := x.gone
	for f: Foe in near(cells, x.foe if is_instance_valid(x.foe) else null):
		if hit.has(f.get_instance_id()): continue
		var q := f.at; var away := Vector2(q.x, q.z) - at; if away.length() > far or not Traits.meets(x.tower, f): continue          # (whom it has not come to yet is asked nothing more)
		if x.kind == "spear" and f != x.foe: var way := (Vector2(x.to.x, x.to.z) - at).normalized(); if away.dot(way) < 0.0 or absf(away.cross(way)) > LINE: continue
		hit[f.get_instance_id()] = true; if not quiet: fx.blaze.matter = Blaze.made_of(f)
		match x.kind:
			"pierce": fx.blaze.prick(f.breast(), Vector3(away.x, 0, away.y), Blaze.WHITE, 1.7); fx.chips(f.breast(), Color("d9cdb0"), 4); fx.jolt(f, away, 0.16, 0.55, 0.34); Voices.struck(self, f, -13, 0.82)
			"spear": speared(f, away)
			"blast": fx.burst(f.breast(), fx.sphere, Models.mat("glow_fire"), 4, 1.5, 0.55, 0.26, 1.0, 1.8, 50.0, 0.2); fx.jolt(f, away, 0.05, 0.38, 0.3)
			"quake": Blows.shake(f, x.stagger); fx.jolt(f, away, 0.62, 0.42, 0.46); if not x.tower.d.get("anvil", false): fx.dust(f.position, 3, 0.24)
		if not quiet and x.kind == "quake" and x.tower.d.get("anvil", false): FxForge.of(self).struck(x, f, away)
		if x.kind == "spear" and f != x.foe: x.nr += 1; strike(f, x.dmg * pow(x.tower.law.get("through", 0.0), x.nr), x.tower); continue
		strike(f, x.dmg, x.tower)
	if x.line: fly_bolt(x, x.gone)
	if x.gone < x.far: return
	shots.erase(x)
	if not x.line: x.node.queue_free(); return
	fly_bolt(x, along_line(x.line, INF)[1] - 0.25); fx.stick(x.node); var end: Vector3 = x.line[-1]; fx.dust(end, 7, 0.26); fx.chips(end, Color("6b5240"), 5); sfx.play("hit_earth", -16)
## Everybody who stands on one of these hexagons, in the order of foes (dead ones who still lie in it too: whoever asks leaves them out), and also = he, wherever he is. Eighty towers ask this all the time: so who stands where is written down once, until somebody has moved.
var _on := {}                 ## hexagon -> their places in foes
var _where: Array[Vector2i] = []          ## and for each place in foes the hexagon it is written down under
var _then := -1
var _many := -1
func near(cells: Dictionary, also: Foe = null) -> Array:
	if _then != Foe.moved or _many != foes.size(): note()
	var l := PackedInt32Array(); var on := _on
	var few: Dictionary = cells if cells.size() < on.size() else on; var other: Dictionary = on if cells.size() < on.size() else cells
	for v: Vector2i in few: if other.has(v): l.append_array(on[v])
	if also != null and not cells.has(also.cell): var k := foes.find(also); if k >= 0: l.append(k)
	if l.size() > 1: l.sort()
	var o := []; o.resize(l.size()); var n := 0
	for i in l: o[n] = foes[i]; n += 1
	return o
## Written down anew. In most steps some few have come to another hexagon and nobody has come or gone: then only they are moved.
func note() -> void:
	var l: Array = Foe.movers; var same := _many == foes.size() and l.size() == Foe.moved - _then
	if same: for x: Variant in l:
		var i: int = x.place_nr if is_instance_valid(x) else -1; if i < 0 or i >= _many or foes[i] != x: same = false; break
		var v: Vector2i = x.cell; var was := _where[i]; if v == was: continue
		var o: PackedInt32Array = _on[was]; o.remove_at(o.find(i)); if o.is_empty(): _on.erase(was)
		else: _on[was] = o
		put_down(v, i)
		_where[i] = v
	l.clear(); _then = Foe.moved; _many = foes.size(); if same: return
	_on.clear(); _where.resize(_many); var i := 0
	for f: Foe in foes:
		var v := f.cell; f.place_nr = i; _where[i] = v; put_down(v, i); i += 1
func put_down(v: Vector2i, i: int) -> void:
	if _on.has(v): var o: PackedInt32Array = _on[v]; o.append(i); _on[v] = o
	else: _on[v] = PackedInt32Array([i])
func fly_shots(dt: float) -> void:
	if shots: for x: Shot in shots.duplicate():
		if ForgeShots.GAP.has(x.kind): ForgeShots.fly(self, x, dt); continue
		if x.runs: run_on(x, dt); continue
		if x.t == 0.0 and not quiet: trail_of(x)
		x.t += dt; var k := minf(x.t / x.dur, 1.0); var straight := x.straight
		if straight and is_instance_valid(x.foe) and not x.foe.dead: x.to = x.foe.breast()          # (how long it takes was settled when it left)
		if not quiet and (not straight or x.node.get_child_count()):          # (an arrow is drawn by the effects, they know its whole way)
			var p: Vector3 = x.from.lerp(x.to, k) + Vector3(0, sin(k * PI) * x.from.distance_to(x.to) * x.arc, 0)
			if not straight:
				if x.kind in Tower.BEASTS and is_instance_valid(x.tower) and (x.tower.law.has("sick") or x.tower.law.has("ripe")) and int(x.t * 9.0) != int((x.t - dt) * 9.0): fx.whiff(p)
				x.node.position = p; x.node.rotate(x.axis, x.turns * dt)
			elif p.distance_to(x.node.position) > 0.01: face_way(x.node, p, p + (p - x.node.position))
		if k < 1.0: continue
		shots.erase(x)
		if straight:
			if not quiet: fx.lands(x)
			x.node.queue_free(); if not is_instance_valid(x.foe) or x.foe.dead: continue
			if x.kind == "arrow": if not quiet: fx.blaze.prick(x.to, x.to - x.from, Blaze.of(x.tower), 0.85 * Blaze.weight(x.tower)); Voices.struck(self, x.foe, -18.5, 1.08)
			elif x.kind == "burr": fx.chips(x.to, Color("7d9a4e"), 3); sfx.play("stick", -20, 1.5)
			elif x.kind == "spear": speared(x.foe, Vector2(x.to.x - x.from.x, x.to.z - x.from.z))
			else: fx.blaze.prick(x.to, x.to - x.from, Blaze.of(x.tower), 1.15 * Blaze.weight(x.tower)); fx.chips(x.to, Color("d9cdb0"), 4); fx.jolt(x.foe, Vector2(x.to.x - x.from.x, x.to.z - x.from.z), 0.10, 0.5, 0.3); Voices.struck(self, x.foe, -15, 0.92)
			strike(x.foe, x.dmg, x.tower)
		else:
			var heavy: bool = x.kind == "boulder"; var beast: bool = x.kind in Tower.BEASTS; fx.force = Blaze.grade(x.tower)
			if beast: splat(x)
			else: fx.crash(x.to, x.wide, heavy, w.h.get(Hex.at(x.to.x, x.to.z), 0) < 0, Blaze.of(x.tower), Blaze.of(x.tower) == Blaze.HUES.red); sfx.play("crash_water" if w.h.get(Hex.at(x.to.x, x.to.z), 0) < 0 else "boulder" if heavy else "crash_earth", -5 if heavy else -11, 0.8 if heavy and w.h.get(Hex.at(x.to.x, x.to.z), 0) < 0 else 1.0)
			if heavy: fx.rest(x.node)
			elif not beast: x.node.queue_free()
			for f: Foe in foes.duplicate():
				var away := Vector2(f.at.x - x.to.x, f.at.z - x.to.z); var r := away.length()
				if r < x.wide and Traits.meets(x.tower, f): Blows.rim = r >= x.wide * 0.52; fx.jolt(f, away, (0.55 if heavy else 0.24) * (1.2 - r / x.wide), 0.5, 0.42 if heavy else 0.3); strike(f, x.dmg * (1.0 if r < x.wide * 0.52 else 0.65), x.tower)
			Blows.rim = false; Blows.fire_on(x.tower, Hex.at(x.to.x, x.to.z), x.dmg)
## A dead animal comes down: mud, a green cloud, a dull thud and something wet. It lies there for a moment, its legs in the air.
func splat(x: Shot) -> void:
	if quiet: x.node.queue_free(); return
	var wet: bool = w.h.get(Hex.at(x.to.x, x.to.z), 0) < 0; var law: Dictionary = x.tower.law if is_instance_valid(x.tower) else {}; var big := x.kind == "cow"
	fx.splat(x.to, x.wide, big, law.has("sick") or law.has("ripe"), wet); sfx.play("maul", -9 if big else -11, 0.62 if big else 0.76); sfx.play("spit", -10, 0.7 if law.has("ripe") else 0.85)
	if wet: x.node.queue_free()
	else: fx.flop(x.node, x.to)
## whole: a blow of the angel or the wyrm, no armor stops it.
func strike(f: Foe, n: float, t: Tower, whole := false) -> void:
	if f.dead or not Traits.meets(t, f) or away and away.any(func(x): return x[0] == f): return          # (what was still in the air when a ferry took him finds nobody)
	n = Blows.worth(self, t, f, n); if f.wet: n = Swim.eased(t, n)
	var full := n; n = Traits.through(t, f, n, whole)
	if f.armored and not quiet: Traits.clang(self, f, n < full)
	var stopped := f.shield > 0          # by his shield: such a blow leaves neither fire nor marks
	if t == null and not stopped: unowned += minf(n, maxf(f.hp, 0))
	if t and f.shield == 0: t.dealt += minf(n, maxf(f.hp, 0)); if f.wet: t.wet += minf(n, maxf(f.hp, 0))
	by = t; var had := f.hp; f.hurt(n, self); by = null
	if not quiet and had > f.full * Voices.WEAK and f.hp <= f.full * Voices.WEAK and not f.dead: Voices.say(self, f, "hurt")
	Blows.after(self, t, f, 0.0 if stopped else n)
## He flies out of his saddle, away from the tower that stabbed him, and the ground shows it.
func throw_down(f: Foe, secs: float, t: Tower) -> void:
	f.unseat(secs); Diary.threw(); if quiet: return
	fx.flash(f.breast(), Color(1, 0.95, 0.8), 1.5, 0.16); fx.dust(f.position, 10, 0.34); fx.jolt(f, Vector2(f.at.x - t.position.x, f.at.z - t.position.z), 0.20, 0.42, 0.5); fx.shake = maxf(fx.shake, 0.03)
	var lands := f.create_tween(); lands.tween_interval(0.44); lands.tween_callback(func(): if not f.dead: fx.dust(f.position + Vector3(sin(f.face), 0.0, cos(f.face)), 7, 0.26); sfx.play("hit", -13, 0.6))          # behind his mount
const LEAP := 2.8            ## so far lightning leaps from one to the next; farther to and from whoever is soaked
## One blow or shot, by the kind of the tower (Data.TOWERS).
func tower_fires(t: Tower) -> void:
	if t.d.kind == "summon": Drill.call_out(self, t); return
	if t.d.kind == "deed": t.deed.fires(t.target if is_instance_valid(t.target) and not t.target.dead else null); Blows.fired(t); return
	var was := t.target if is_instance_valid(t.target) and not t.target.dead else null; var n := t.dmg()
	var f := was if was and t.cells.has(was.cell) else t.choose(self)          # if he has fallen or stepped out of reach while the tower drew back, the blow is for the next one
	if not f and t.d.kind != "melee": f = was          # a shot that is ready flies after him all the same, and what runs over the ground runs: only a blade does not come down on empty ground
	if not f: t.heat = 0.0; t.held = null; return
	fx.force = Blaze.grade(t)
	match t.d.kind:
		"arrow" when t.d.get("shell", "") == "spear": throw_spear(t, f, n)
		"arrow": t.target = f; t.shoot(self, n)
		"volley":          # each crossbow takes the one before it
			t.share(self); sfx.play("quarrels", -13)
			for i in t.aims.size(): if t.aims[i]: loose("quarrel", t.mouth(i), t.aims[i], n, t); fx.flash(t.mouth(i), Color(1, 0.93, 0.75), 0.42, 0.08)
		"ball" when t.d.get("shell", "") == "animal": throw_beasts(t, f, n)
		"ball": var heavy: bool = t.d.get("shell", "boulder" if t.d.splash > 2.0 else "stone") == "boulder"; loose("boulder" if heavy else "stone", t.eye(), f, n, t); fx.dust(t.eye(), 5, 0.2 * t.wide(), Color("b9ab92")); sfx.play("great_sling" if heavy else "sling_arm", -8)
		"pierce", "blast", "quake": rush(t, n)
		"beam" when Tower.swing > 0.0 and t.held != f: t.held = f; t.heat = 0.0; t.swung = night_t + Tower.swing
		"beam" when night_t < t.swung: return
		"beam": t.heat = t.heat + t.wait() if t.held == f else 0.0; t.held = f; fx.ray(t); strike(f, n * minf(1.0 + t.heat, t.hotter()), t)
		"melee":
			var at := f.cell; var p := board.over(at)
			var throws: Dictionary = t.d.get("throws", {}); var thrown := near(t.cells).filter(func(q): return throws.has(q.kind) and q.sits()) if throws else []
			if t.d.get("thrust", false): fx.thrust(t); sfx.play("poke", -9 if thrown else -12)          # many small stabs, not a giant's blow
			elif t.d.get("brush", false): sfx.play("whirl", -20, 1.5)          # a hedge: twigs, no giant's blow
			else: fx.wave(t, p, Color(Blaze.of(t), 0.5), 11.0, 4.6, 0.9, 0.1, 0.28); fx.blaze.smash(p, 1.0 * t.wide(), Blaze.of(t)); fx.shake = maxf(fx.shake, 0.07); sfx.play("stone_sword", -7)
			for q in near(t.cells):
				if not Traits.meets(t, q): continue
				var away := Vector2(q.position.x - t.position.x, q.position.z - t.position.z); if t.d.get("brush", false): fx.chips(q.position + q.aside + Vector3(0, 0.3, 0), Color("6f9a45"), 2); fx.jolt(q, away, 0.0, 0.16, 0.2)
				elif t.d.get("thrust", false): fx.sparks(q.breast(), Color(0.95, 0.96, 1.0), 4, 2.2, 0.15); fx.jolt(q, away, 0.03, 0.3, 0.22)
				else: fx.jolt(q, away, 0.30 if q.cell == at else 0.12, 0.6, 0.36)
				strike(q, n * (1.0 if q.cell == at else t.sweep()), t)
			for q: Foe in thrown: if not q.dead: throw_down(q, throws[q.kind], t)
		"bolt":
			var pts := [t.eye(), f.breast()]; var hit := [f]
			while hit.size() < t.chain():
				var best: Foe = null; var least := INF; var last: Vector3 = hit[-1].at; var far := LEAP * (Tide.WET.leap if hit[-1].woes.has("wet") else 1.0)
				for q: Foe in foes:
					var away := q.at.distance_to(last); if away < least and away < (far if not q.woes.has("wet") else LEAP * Tide.WET.leap) and not q in hit and Traits.may(t, q): least = away; best = q
				if not best: break
				hit.append(best); pts.append(best.breast())
			fx.bolt(pts); sfx.play("lightning", -11)
			for i in hit.size(): strike(hit[i], n * pow(0.75, i), t)
		"frost":
			fx.wave(t, t.position, Color(0.42, 0.76, 1, 0.55), 9.5, 2.6 + t.base_range() * 1.6, 1.3, 0.10, 0.4); fx.blaze.freeze(t.position, 0.45 + 0.35 * t.wide(), 0); sfx.play("frost_wave", -19)
			for q: Foe in near(t.cells):
				if not Traits.meets(t, q): continue
				if q.slow <= 0.0 and not quiet: fx.blaze.freeze(q.position + q.aside, 0.34 + 0.22 * q.size)          # whom the frost takes hold of; after that his crust shows it
				q.take_cold(t.slow(), t.slow_for()); strike(q, n, t)
		"axe", "spit", "rocket", "vent", "lava", "flame", "pour": Forge.fires(self, t, f, n)
	Blows.fired(t)

# ------------------------------------------------------------------ building
func cost_of(id: String, v := Vector2i(-999, -999)) -> Dictionary:
	var c: Dictionary = (Data.TOWERS.get(id, Data.WORKS.get(id, Data.TOOLS.get(id, {})))).cost.duplicate()
	if footing(id, v): c.stone = c.get("stone", 0) + footing(id, v)
	if dearer(id): c.gold += dearer(id) * (works.values().filter(func(x): return x.id == id).size() + towers.values().filter(func(t): return t.id == id).size())
	if run and Data.TOWERS.has(id) and c.has("gold") and not Data.TOWERS[id].has("seat"): c.gold = Wager.off(c.gold, self, "towers")
	return c
## Gold more for every one that already stands. In the long run that goes for the strong towers too: one kind alone is not to do the work of all.
static var again_: float = more_again()          ## --again=0: a bot plays without it
static func more_again() -> float:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--again="): return float(a.substr(8))
	return Data.AGAIN
func dearer(id: String) -> int:
	if not run: return 0
	if Data.TOWERS.has(id) and not Alliance.is_seat(id) and Data.tier(id) >= 3 and run.long: return int(ceil(Data.TOWERS[id].cost.get("gold", 0) * again_ / 5.0)) * 5
	return rules().dearer.get(id, 0)
## Extra stone for footings on bare rock.
func footing(id: String, v: Vector2i) -> int: return 0 if Alliance.is_seat(id) else Data.SIZES[Data.size(id)].footing if Data.TOWERS.has(id) and w.h.has(v) and w.footing(v) else 0
func up_cost(t: Tower) -> Dictionary:
	if t.d.has("seat"): return Alliance.price(t.lvl + 1, rules().get("ranks", Data.RANKS))
	var to := mini(t.lvl + 1, rules().goods.size() - 1 if run else 4); var goods: float = rules().goods[to] if run else 0.0; var out := {}
	for k in t.d.cost: var n := int(round(t.d.cost[k] * (Data.LEVELS[to].cost if k == "gold" else goods) / 5.0)) * 5; if n: out[k] = n
	if run and rules().mortar[to]: out.stone = out.get("stone", 0) + rules().mortar[to] * t.foot.size()
	out.gold = int(out.get("gold", 0) * Skills.number(self, "up_gold", 1.0) / 5.0) * 5
	if run and out.has("stone"): out.stone = int(out.stone * run.up_stone() / 5.0) * 5; if out.stone == 0: out.erase("stone")
	return out
func short_of(c: Dictionary) -> String:
	var l := []
	for k in c:
		if res.get(k, 0) < c[k]: l.append("%d more %s" % [c[k] - res.get(k, 0), k])
	return "" if l.is_empty() else "You need " + " and ".join(l) + "."
func pay(c: Dictionary, sign_ := -1) -> void:
	for k in c: res[k] += c[k] * sign_
## The tower that stands on this hexagon, whichever of its hexagons that is.
func tower_at(v: Vector2i) -> Tower: return towers.get(w.occ.get(v, NOWHERE))
const NOWHERE := Vector2i(-999, -999)
## "" when it is allowed, otherwise the reason in plain words. turned: how far a tower is turned.
## Ground comes before money: `red` holds the hexagons that are in the way and stays empty when only gold or workers are missing, so a player who saves up can look for a place.
## Oil that has nowhere to fall from here, or soldiers whose arch opens on no road, but would if the tower were turned.
func turns_help(id: String, on: Array) -> bool:
	if not Data.TOWERS.has(id) or not why.begins_with("Front must"): return false
	if Data.TOWERS[id].kind == "summon": return range(6).any(func(k): var o := Hex.stand(Data.shape(id), on[0], k); return w.misfits(id, o).is_empty() and Drill.fits(self, id, o, k))
	return range(6).any(func(k): var l := Hex.stand(Data.shape(id), on[0], k); return l.all(func(u): return w.h.has(u)) and not Tower.cells_for(w, id, l, k, 1).is_empty())          # all its ground, turned with it
const DRILL_WHY := "Front must be on their road"
func why_not(id: String, v: Vector2i, turned := 0) -> String:
	if Alliance.is_seat(id): return Alliance.why_not(self, id, v, turned)
	red = {}; var on := Hex.stand(Data.shape(id), v, turned); var dig_ := 1 if id == "raise" else -1 if id == "lower" else 0
	if dig_:
		var y := why_not_dig(id, v)
		if y != "": red[v] = true; return y
	else:
		var bad := w.misfits(id, on)
		if bad: red = bad; return bad.why
		if Data.TOWERS.has(id) and Data.TOWERS[id].has("base"):          # it lifts its ground: an old road that nobody walks may be built over, but not raised
			for u in on: if w.stones.has(u): red[u] = true
			if red: return World.ROAD
		if Data.TOWERS.has(id) and Data.TOWERS[id].kind == "pour" and Tower.cells_for(w, id, on, turned, 1).is_empty():          # oil needs somewhere to fall
			for u in on: red[u] = true
			var f := Hex.front(Data.TOWERS[id].shape, turned); var ahead := Hex.centre(v) + f * 1.7; var u := Hex.at(ahead.x, ahead.y)
			if Data.TOWERS[id].has("sees"): return "Front must be %d lower and dry" % Tower.DROP          # painted: its yellow hexagons count, not the one ahead
			return "Front must be dry land" if w.h.has(u) and w.wades(u) else "Front must be %d lower" % Tower.DROP
		if Data.TOWERS.has(id) and Data.TOWERS[id].kind == "summon" and not Drill.fits(self, id, on, turned):
			for u in on: red[u] = true
			return DRILL_WHY
	if Data.tier(id) > rank_for(id): return Alliance.shut_says(id, Data.tier(id)) if Alliance.lender(id) != "" else "Raise the castle: %s" % Data.TIERS[Data.tier(id)]
	if id == "farm" and farms_full(): return "Farms are full until day %d" % (Long.LONG * (Long.chapter(day + 1) + 1) + 1) if day < Long.LONG * 4 else "No more farms"
	return "No workers left today" if workers <= 0 else short_of(cost_of(id, v))
func farms_full() -> bool: return run != null and run.long and works.values().filter(func(x): return x.id == "farm").size() >= rules().farms[mini(Long.chapter(day + 1), 4)]
## Up to which tier this one may be built: the rank of the castle, or for what an ally lends the level of his house (the better of the two if a neutral site opens it as well).
func rank_for(id: String) -> int: return maxi(rank if Alliance.lender(id) == "" or id in Commanders.lent else 0, Alliance.level_for(self, id))
## What the next rank of the castle costs, {} if there is none.
func rank_cost() -> Dictionary:
	if rank >= Data.RANKS.size() - 1: return {}
	var c: Dictionary = (rules().get("ranks", Data.RANKS)[rank + 1] if run else Data.RANKS[rank + 1]).duplicate(); if not run: for k in c: c[k] = int(round(c[k] * Data.RANKS_FIRST / 5.0)) * 5
	return c
## The first day (0 is the first) the next rank of the castle can be had: in the long run the Legends come late.
func rank_day(to := rank + 1) -> int: return rules().get("rank_from", {}).get(to, 0) if run else 0
func why_not_rank() -> String: return "Highest rank already" if rank >= Data.RANKS.size() - 1 else "From day %d on" % (rank_day() + 1) if day < rank_day() else "Only by day" if state != BUILD else "No workers left today" if workers <= 0 else short_of(rank_cost())
## The castle rises by one rank: from now on the towers of that tier can be built. True if it was done.
func raise_rank() -> bool:
	var s := why_not_rank()
	if s.begins_with("You need"): hud.wants = rank_cost()
	if s != "": sfx.play("click", -10, 0.6); hud.nudge(s); return false
	Diary.say("rank", {"to": rank + 1, "price": rank_cost()}); pay(rank_cost()); workers -= 1; rank += 1; stand_idlers(); Blows.blessings(self); refresh_marks(); hud.changed()
	if not quiet: cheer()
	return true
## The castle has been raised: it swells and settles, gold rises from it, its new towers come forward on the bar.
func cheer() -> void:
	var p := castle.position; var gold := fx.additive(Color(1, 0.8, 0.35)); sfx.play("raise", -4); sfx.play("chest", -6); fx.shake = maxf(fx.shake, 0.08); puff(Hex.foot(w.land.castle, 7), 10, 0.4); fx.ring(p, Color(1, 0.85, 0.4), 4.2, 0.9); fx.light(p + Vector3(0, 3.0, 1.0), Color(1, 0.8, 0.4), 9, 11, 1.4)
	for i in 3: get_tree().create_timer(0.16 * i, false).timeout.connect(func(): fx.burst(p + Vector3(0, 1.2 + i * 1.3, 0), fx.quad, gold, 30, 4.2, 1.3, 0.28, 1.0, 1.0, 60, 1.6 - i * 0.4); fx.ring(p + Vector3(0, 0.3, 0), Color(1, 0.9, 0.6), 3.0 + i * 1.4, 0.8))
	Castle.rise(castle, rank - 1, rank); for i in 6: get_tree().create_timer(0.1 + 0.12 * i, false).timeout.connect(func(): var a := i * PI / 3.0; fx.dust(p + Vector3(cos(a) * 1.7, 0.1, sin(a) * 1.7), 7, 0.36))          # the parts of its new rank come up out of the dust of the masons
	get_tree().create_timer(0.85, false).timeout.connect(func(): sfx.play("build", -7, 0.8))
	castle.scale = Vector3(1.05, 0.82, 1.05) if Castle.parts(castle).is_empty() else Vector3(1.02, 0.95, 1.02); create_tween().tween_property(castle, "scale", Vector3.ONE, 0.9).set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT); hud.risen()
var red := {}                ## the hexagons that last answer was about
## The paved road and water are part of the land: nobody digs there (on a trail one may, World.trail), and no digging beside them opens a way (they walk what is laid, World.lay) or lets water out.
func why_not_dig(id: String, v: Vector2i) -> String:
	if w.wet(v) or w.brook.has(v): return World.WATER
	if w.fixed.has(v): return w.fixed[v]
	if w.stones.has(v): return World.ROAD if board.on_road(v) else World.OLD
	var s := w.taken(v); var t := tower_at(v)
	if s != "": return s
	if works.has(v) or w.base.has(v): return "Already built on"
	if t and t.big(): return "Big tower: its ground is fixed"
	if w.feat.has(v): return "Clear ground only"
	if id == "raise" and w.h[v] >= TOP: return "Highest already"
	if w.near(v, func(u): return w.feat.get(u, "") == "bridge") and World.look(w.h[v]) >= 3: return "Carries the bridge"
	if id == "lower":
		if w.h[v] <= 0: return "Lowest already"
		if w.near(v, func(u): return w.land.tarn_level.get(u, -9) >= w.h[v]): return "Holds the mountain lake"
		if w.near(v, func(u): return w.brook.has(u) and w.wades(u) and w.h[u] >= w.h[v]): return "Holds the river"
	return ""
func use(id: String, v: Vector2i, turned := 0) -> bool:
	if Alliance.is_seat(id): return Alliance.place(self, id, v, turned)
	why = why_not(id, v, turned)
	if state != BUILD: return false
	if why.begins_with("You need"): hud.wants = cost_of(id, v)
	if why != "": sfx.play("click", -10, 0.6); hud.nudge(why); return false
	var was := for_nothing()
	var c := cost_of(id, v); pay(c); workers -= 1
	if id == "raise" or id == "lower": dig(v, 1 if id == "raise" else -1)
	elif Data.TOWERS.has(id): put_tower(id, v, false, turned); towers[Tower.key_of(id, v)].spent = c
	else: put_work(id, v); works[v].spent = c
	Diary.order(id, v, turned, c); later([hud.changed, func(): if id in ["raise", "lower"]: for t: Tower in towers.values(): if Hex.dist(t.cell, v) < 15: t.aim_cells(w),          # only land that moves can open or close a view
		greens.bind(Hex.stand(Data.shape(id), v, turned)), stand_idlers, tell_idle.bind(was)]); return true
## The towers that stand there for nothing now (Tower.idle_says). Who has just become one of them by an order is told of once, or the player finds out in the middle of the night.
func for_nothing() -> Array: return [] if quiet else towers.values().filter(func(t): return t.idle_says(self) != "")
func tell_idle(was: Array) -> void: for t: Tower in for_nothing(): if not t in was: hud.shout("%s: %s" % [t.d.name, t.idle_says(self).to_lower()], Color("ffd37a")); return
## What follows from an order is done in the next few frames, one thing in each: no click may cost a frame the hand can feel.
var soon: Array[Callable] = []
func later(jobs: Array) -> void:
	catch_up(); soon.assign(jobs)
	if quiet: catch_up()
func catch_up() -> void: while soon: soon.pop_front().call()
## Grass and stones make way for what was built on these hexagons, and come back when it is gone. The roads stay where they are; only an old one that nobody walks any more loses its stones there.
func greens(on: Array[Vector2i]) -> void:
	if Foe.bare: return
	if w.stones and on.any(func(u): return w.stones.has(u)): board.road = roads(); board.paving()
	board.nature(); if growth: growth.tidy()
## All of it: the day begins, or the land has changed. The board finds out by itself which hexagons look different.
func regrow() -> void:
	if not Foe.bare: board.road = roads(); board.paving(); board.nature(); if growth: growth.tidy()          # (the bots look at nothing)
func dig(v: Vector2i, n: int) -> void:
	w.set_level(v, w.h[v] + n)
	order([v], func():
		sfx.play("dig", -6); sfx.play("crumble", -14); fx.dust(board.over(v), 14, 0.42, Color("b9a07a"))
		board.shift(v, func(end: bool):
			if towers.has(v): towers[v].position = middle(towers[v].foot)          # a tower that was ordered while the land still moved: over the middle of all its ground
			if growth: growth.wonders.ride(v)
			if end: soon.append(refresh_marks)
			if quiet: catch_up()))
func put_tower(id: String, v: Vector2i, now := false, turned := 0) -> void:
	var t := Tower.new(); add_child(t); t.setup(id, v, w, turned); if t.d.has("base"): w.floor_(t.foot, t.key())
	else: w.build(t.foot)
	if run: run.bless(t)
	t.day = day; t.position = middle(t.foot); if not t.d.has("base"): t.position.y += raised(t.foot[0])
	towers[t.key()] = t
	if t.deed and not now: t.deed.placed(true)
	if t.d.has("seat"): Alliance.stand(self, t)
	Blows.blessings(self); if not now: Deed.lend(self)
	if not now: raise_up(t.foot, t); if pad: pad.shake(0.35, 0.12, 0.09)
	Deeds.stand(self)
func put_work(id: String, v: Vector2i, now := false) -> void:
	w.build([v]); var n := Models.make("terrain", id); add_child(n); n.position = board.spot(v); n.scale = Data.WORK_DRAWN; n.rotation.y = Hex.dir_yaw([3, 2, 4][board.turn(v) % 3]) if id != "mine" else mine_yaw(v); pose(n, "idle")
	works[v] = {"id": id, "node": n, "day": day, "spent": {}, "tall": Tower.height(n) * n.scale.y}
	if not now: raise_up([v], n)
## How high the floor of a tower for others lies over the ground here ("base" in its row), 0 where there is none.
func raised(v: Vector2i) -> float: return towers[w.base[v]].d.base if w.base.has(v) and towers.has(w.base[v]) else 0.0
## The tower on whose floor these hexagons lie, all of them; null if there is none.
func floor_of(on: Array[Vector2i]) -> Tower: return towers.get(w.base[on[0]]) if on.all(func(u): return w.base.get(u) == w.base.get(on[0], NOWHERE)) and w.base.has(on[0]) else null
## Where something stands that covers these hexagons: in their middle.
func middle(on: Array[Vector2i]) -> Vector3: var m := Hex.middle(on); return Vector3(m.x, board.y_of(on[0]), m.y)
func mine_yaw(v: Vector2i) -> float:
	for rock in [true, false]:          # mouth toward the player and open ground, back to the rock if there is any: a mine that shows its back is a heap of stones
		for d in [3, 2, 4]:
			var back := Hex.next(v, (d + 3) % 6); var front := Hex.next(v, d)
			if w.h.get(front, 99) <= w.h[v] and (not rock or w.is_face(back, v)): return Hex.dir_yaw(d)
	return PI
func raise_up(on: Array[Vector2i], n: Node3D) -> void:
	if quiet: return
	var z: Dictionary = Data.SIZES[on.size()]; var k: float = z.ring
	var own := n.scale; n.visible = false; var s := Models.make("terrain", "scaffold"); add_child(s); s.position = n.position; s.scale = Vector3(k, 0.05, k); create_tween().tween_property(s, "scale", Vector3(k, z.scale, k), 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT); sfx.play("scaffold", -10)
	order(on, func():
		s.queue_free()
		if not is_instance_valid(n): return
		n.visible = true; n.scale = own * Vector3(0.7, 0.15, 0.7); create_tween().tween_property(n, "scale", own, 0.5).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
		puff(on, 14, 0.42); fx.ring(n.position, Color(1, 0.85, 0.5), 1.5 * k); sfx.play("build", -6), s)
## Dust from all the ground a building covers.
func puff(on: Array[Vector2i], n: int, size: float) -> void:
	for v in on: fx.dust(board.spot(v), n if on.size() == 1 else n * 2 / 3, size)
## A step that was climbed before there were choices: the pick is free.
func pick_owed(t: Tower, pick_: String) -> void:
	if t.owes() == 0 or not may_better(): return
	t.picks.append(pick_); t.aim_cells(w); t.show_level(); Diary.say("pick", {"id": t.id, "at": Diary.at(t.cell), "pick": pick_, "step": t.picks.size()}); Blows.blessings(self); Deed.lend(self); reckon_anew(t); refresh_marks(); hud.changed()
## By day and in the night itself, but not while dusk or dawn passes.
func may_better() -> bool: return state == BUILD or state == NIGHT
## In the middle of a night: what the towers do has changed, so the gate alarm reckons anew, and this one looks round again.
func reckon_anew(t: Tower) -> void:
	if state == NIGHT: t.alone = false; waits.clear(); for f: Foe in foes: if f.has_meta("waits"): f.remove_meta("waits")
## pick_ = which of the two of this step (Ups). By day it takes a worker; by night only what it costs, for the hands of the day are asleep: that is all one can do in a night.
func upgrade(t: Tower, pick_ := "a") -> void:
	if t.d.has("seat"): Alliance.raise(self, t); return
	if t.owes(): pick_owed(t, pick_); return
	var c := up_cost(t); var night_ := state == NIGHT; var s := "Wait a moment" if not may_better() else ("Level %d from day %d on" % [t.lvl + 1, rules().levels_from[t.lvl - 3] + 1] if run and run.long and t.lvl < 8 else "Fully upgraded") if t.lvl >= best_level() else "No workers left today" if workers <= 0 and not night_ else short_of(c)
	if s.begins_with("You need"): hud.wants = c
	if s != "": sfx.play("click", -10, 0.6); hud.nudge(s); return
	pay(c); if night_: stats.nightly = true; learn("nightly")
	else: workers -= 1; t.hands += int(t.day == day)
	t.lvl += 1; t.picks.append(pick_); t.aim_cells(w); Diary.say("better", {"pick": pick_, "id": t.id, "at": Diary.at(t.cell), "to": t.lvl, "price": c}.merged({"night": snappedf(night_t, 0.1)} if night_ else {}))
	for k in c: t.spent[k] = t.spent.get(k, 0) + c[k]
	stand_idlers(); Blows.blessings(self); Deed.lend(self); reckon_anew(t); refresh_marks(); hud.changed()
	if quiet: return
	var done := func(): t.show_level(); fx.ring(t.position, Color(1, 0.85, 0.4), 1.8 * t.wide(), 0.7); fx.burst(t.position + Vector3(0, t.wide(), 0), fx.quad, fx.additive(Color(1, 0.8, 0.35)), int(22 * t.wide()), 3.0 * t.wide(), 0.9, 0.24, 1.0, 1.0, 60, 0.6 * t.wide()); puff(t.foot, 8, 0.34); sfx.play("raise", -6)
	if night_: done.call()
	else: order(t.foot, done)
## The switch of a tower that has one (Deed.options): to its next state, by day.
func flip(t: Tower) -> void:
	if state != BUILD or not t or not t.deed or t.deed.options().is_empty(): return
	t.deed.pick = (t.deed.pick + 1) % t.deed.options().size(); Diary.say("switch", {"id": t.id, "at": Diary.at(t.cell), "to": t.deed.pick}); Deed.lend(self); sfx.play("click", -9); refresh_marks(); hud.changed()
func remove(v: Vector2i) -> void:
	if state != BUILD: return
	v = w.occ.get(v, w.base.get(v, v)); if not towers.has(v) and not works.has(v): return
	if towers.has(v) and towers[v].d.has("base") and towers[v].foot.any(func(u): return w.occ.has(u)): hud.nudge("First what stands on it"); return
	if towers.has(v) and towers[v].d.has("seat"): Alliance.move(self, towers[v]); return          # it is never taken down, only moved
	if towers.has(v) and towers[v].deed: var s: String = towers[v].deed.stays(); if s != "": hud.nudge(s); return
	if towers.has(v): var s: String = Sites.bound(self, towers[v]); if s != "": hud.nudge("First undo the %s" % s); return
	if towers.has(v): Drill.clear(self, towers[v]); if towers[v].deed: towers[v].deed.gone()
	var was := for_nothing()
	var spent: Dictionary; var made: int; var hands := 1; var on := towers[v].foot as Array[Vector2i] if towers.has(v) else Hex.foot(v); finish_orders(on); Diary.say("down", {"id": towers[v].id if towers.has(v) else works[v].id, "at": Diary.at(on[0]), "same_day": (towers[v].day if towers.has(v) else works[v].day) == day})
	if run and towers.has(v) and towers[v].dealt > (run.worth[1] if run.worth else 0.0): run.worth = [towers[v].d.name, towers[v].dealt]
	if towers.has(v): spent = towers[v].spent; made = towers[v].day; hands = towers[v].hands; towers[v].queue_free(); towers.erase(v)
	else:
		spent = works[v].spent; made = works[v].day; works[v].node.queue_free()
		if works[v].id == "farm" and made < day: workers = maxi(0, workers - 1)          # the farm's own worker leaves with it
		works.erase(v)
	for k in spent: res[k] += spent[k] if made == day else int(spent[k] * Skills.number(self, "scrap", 0.6))
	if made == day: workers += hands
	Blows.blessings(self); Deed.lend(self)
	for u in on: if w.base.get(u, NOWHERE) == v: w.base.erase(u)
	w.clear(on); Deeds.stand(self); sfx.play("sell", -6); puff(on, 14, 0.4); pick(NOWHERE); later([hud.changed, greens.bind(on), stand_idlers, tell_idle.bind(was)])

# ------------------------------------------------------------------ workers you can see
## site: the scaffold that stands there until they are done.
func order(on: Array[Vector2i], done: Callable, site: Node3D = null) -> void:
	if quiet: done.call(); return
	var v := on[0]          # to the near side of the site
	for u in on: if Hex.dist(u, w.land.gate) < Hex.dist(v, w.land.gate): v = u
	var p := w.path(w.land.gate, v, 1, false, true)          # up the stairs like everyone; only where no way leads do they climb
	if p.is_empty(): p = w.path(w.land.gate, v, 2, false, true)
	if p.is_empty() or p.size() > 70: p = w.path(w.land.gate, v, 24, true, true)
	var n := Models.make("units", "worker"); n.scale = Vector3.ONE * Horde.OURS; add_child(n); pose(n, "walk"); n.position = w.pos(w.land.gate)
	var from := maxf(0.5, p.size() - 34.0)          # nobody waits for a man who walks the whole valley: he comes from where the last ones were at work
	crew.append({"node": n, "on": on, "path": p, "from": from, "k": from, "phase": 0, "t": 0.0, "done": done, "site": site, "speed": clampf((p.size() - from) / 1.5, 2.4, 12.0)})
func march(dt: float) -> void:
	for c in crew.duplicate():
		var last: float = c.path.size() - 0.75
		if c.phase == 1:
			c.t -= dt
			if c.t <= 0: c.phase = 2; pose(c.node, "walk"); var d: Callable = c.done; c.done = Callable(); d.call()
			continue
		c.k += dt * c.speed * (1.0 if c.phase == 0 else -1.0)
		if c.phase == 0 and c.k >= last: c.k = last; c.phase = 1; c.t = 0.75; pose(c.node, "work"); sfx.play("build", -16, 1.4)
		if c.phase == 2 and c.k <= c.from: c.node.queue_free(); crew.erase(c); continue
		var i := clampi(int(c.k), 0, c.path.size() - 1); var q := w.along(c.path, i, c.k - i); c.node.position = q[0] + Vector3(0, Tread.lift(board, c.path, i, c.k - i), 0); c.node.rotation.y = Hex.yaw(q[1] * (1.0 if c.phase == 0 else -1.0))
## All of them at the horn; or only what is being done on this ground.
func finish_orders(on: Array[Vector2i] = []) -> void:
	for c in crew.duplicate():
		if on and not c.on.any(func(v): return v in on): continue
		if c.phase < 2: c.done.call()
		c.node.queue_free(); crew.erase(c)
func stand_idlers() -> void:
	if quiet: return
	if state == BUILD: light.pass_day(float(worker_total() - workers) / maxf(worker_total() - 1.0, 1.0))      # the last order is given in the light of the picture
	var n := workers if state == BUILD else 0
	while idlers.size() > n: idlers.pop_back().queue_free()
	while idlers.size() < n:
		var i := idlers.size(); var k := Models.make("units", "worker"); k.scale = Vector3.ONE * Horde.OURS; add_child(k); var a := deg_to_rad(20 + i * (45.0 if run else 42.0) + (22.0 if run and i > 7 else 0.0)); var r := 0.62 if not run else 0.76 if i < 8 else 0.50; var c := Hex.centre(w.land.gate); k.position = Vector3(c.x + cos(a) * r, w.ground(w.land.gate), c.y + sin(a) * r * 0.85); k.rotation.y = Hex.yaw(Vector2(cos(a), sin(a)) * (-1.0 if run else 1.0)); pose(k, "work" if run else "idle"); idlers.append(k)
		if run: Models.anim(k).seek(fmod(i * 0.37, 1.0))          # in a run they break stone while they wait (RUN.idle), each in his own time
	if run and n and not rubble: rubble = quarry(); add_child(rubble)
	if rubble: rubble.visible = n > 0; rubble.position = w.pos(w.land.gate)
var rubble: Node3D
## The blocks the idle ones hammer at.
func quarry() -> Node3D:
	var o := Node3D.new()
	for q in [[0.0, 0.0, 0.62], [0.26, 0.10, 0.36], [-0.22, 0.16, 0.42], [0.04, -0.25, 0.34]]: var m := Models.make("towers", "proj_boulder"); o.add_child(m); m.position = Vector3(q[0], q[2] * 0.22, q[1]); m.scale *= q[2]; m.rotation = Vector3(q[0] * 5.0, q[1] * 9.0, 0.4)
	return o

# ------------------------------------------------------------------ the clock
## How fast time runs now. This is the only place that knows it: a window that stops the world, the state, an alarm at the gate, and else what the player has chosen (speed).
func pace_now() -> float:
	if state in [TITLE, OVER]: return 1.0
	if hud and hud.stops(): return 0.0001          # also while the curtain falls (it keeps its own time): whoever leaves from the menu leaves a world that stands still
	if state != NIGHT or leaving: return 1.0
	return 1.0 if alarm else speed
func pace() -> void: Engine.time_scale = pace_now()
## Night has fallen. It runs as fast as the one before it, and the button says so.
func night_falls() -> void: state = NIGHT; began_at = speed; hud.changed(); if speed > 1.0: hud.pop(hud.speed_b, 1.08)
var began_at := 1.0          ## the speed this night began with (Diary)

## The gate alarm. Who plays fast does not see a leak before it is over: when enough of them are about to get through, whatever the towers still do, the night runs at 1x until they are dead or gone.
const SOON := 5.0            ## seconds to the gate: time enough to look, and most who fall on the way have fallen (16 runs of the bots: 3 of 4 alarms cost the castle 5 or more, 35 of 36 such nights were warned of, 7 of 151 others)
const DEAR := 5.0            ## what they would take from the castle together
const OFTEN := 2             ## alarms in one night at most
var alarm := []              ## the enemies it is about; empty = no alarm
var alarms := 0              ## so many tonight
var calm := false            ## the player has waved it away: none for the rest of this night
var fire := []               ## what the towers do tonight on each hexagon, in damage a second: [to one at a time, to each who is there], and where frost holds them
var waits := {}              ## the same along a road: what still waits for somebody from there to its end
func watch_gate() -> void:
	if alarm: alarm = alarm.filter(func(f): return is_instance_valid(f) and not f.dead); if alarm.is_empty(): pace(); hud.alarm_over(); return
	if calm or alarm.is_empty() and alarms >= OFTEN: return
	if Engine.get_process_frames() % 4: return          # to look at all of them some fifteen times a second is enough
	var l := leaking()
	if alarm: alarm.append_array(l.filter(func(f): return not f in alarm))          # one long leak is one alarm
	elif dear(l): alarm = l; alarms += 1; pace(); sfx.play("horn", -6, 1.5); hud.at_the_gate()          # (what is quieter than -6 drowns in a fight: Sfx.play)
## Would they cost the castle something? Few points do not count, unless they are its last.
func dear(l: Array) -> bool: return not l.is_empty() and l.reduce(func(a, f): return a + f.d.hit, 0.0) >= minf(DEAR, hp)
## One press of the speed button ends it.
func wave_away() -> void: calm = true; alarm.clear(); pace()
## Those near the gate whom nothing will stop: neither what strikes everybody on the rest of their road, nor what is left of the arrows that go to one at a time, the first of them first. Reckoned in favour of the towers: no alarm for those who fall on the doorstep every night.
func leaking() -> Array:
	var near := []
	for f: Foe in foes:
		var i := f.i; if f.path.size() - i > 19 or f.dead or f.hidden: continue          # nobody is faster than RUN.dash: whoever is further away needs longer than SOON
		var q := what_waits(f); var k := clampf(f.s, 0.0, 1.0); var secs := lerpf(q[0][i], q[0][i + 1], k) + maxf(f.frozen, 0.0); if secs > SOON: continue
		near.append([secs, f, lerpf(q[1][i], q[1][i + 1], k), f.hp - lerpf(q[2][i], q[2][i + 1], k)])
	if near.is_empty(): return near
	near.sort_custom(func(a, b): return a[0] < b[0]); var used := 0.0; var out := []
	for q in near:
		if q[3] <= 0.0: continue
		if q[3] <= q[2] - used: used += q[3]
		else: out.append(q[1])
	return out
## From each hexagon of his road to the gate: [seconds, damage to one at a time, damage to everybody].
func what_waits(f: Foe) -> Array:
	if f.has_meta("waits"): return f.get_meta("waits")
	var key := hash([f.speed, f.path, f.haste, f.air, f.armored, f.wet])
	if not waits.has(key):
		var at := "%s%s" % [f.air, f.armored]; if not waits.has(at): waits[at] = fire_tonight(f.air, f.armored)          # one reckoning for each sort: not everybody strikes a flyer, not everything breaks armor
		fire = waits[at]
		var n := f.path.size(); var o := [PackedFloat32Array(), PackedFloat32Array(), PackedFloat32Array()]; for a: PackedFloat32Array in o: a.resize(n + 1)
		for i in range(n - 1, -1, -1):
			var v := f.path[i]; var secs: float = 1.732 / f.speed / (f.haste[mini(i, f.haste.size() - 1)] if f.haste else 1.0) / fire[2].get(v, 1.0)
			secs /= Foe.hush.get(v, 1.0) * (1.0 if f.air or f.wet else Foe.grass)
			if fire[3].has(v) and fire[3][v].has(f.kind): secs *= Foe.SEAT / (Foe.SEAT - fire[3][v][f.kind])          # out of the saddle again and again
			o[0][i] = o[0][i + 1] + secs; o[1][i] = o[1][i + 1] + secs * fire[0].get(v, 0.0); o[2][i] = o[2][i + 1] + secs * fire[1].get(v, 0.0)
		waits[key] = o
	f.set_meta("waits", waits[key]); return waits[key]
func fire_tonight(air := false, armored := false) -> Array:
	var aloft := deeds.angel_dmg(self) / Deeds.ANGEL.every if Skills.number(self, "angel", 0.0) > 0.0 else 0.0
	var thrown := {}          # where pikes hold somebody up, whom, and for how long
	var one := {}; var each := {}; var cold := {}; for v in yard: one[v] = bow() / 0.8          # the castle's own bowmen (guard)
	if armored: for v in one: one[v] *= Data.ARMOR
	for t: Tower in towers.values():
		if air and not t.knows.has("air"): continue
		var a := t.dmg() / maxf(t.wait(), 0.05); var b := 0.0
		if armored and not t.knows.has("armor"): a *= Data.ARMOR
		match t.d.kind:
			"volley", "rocket", "lava": a *= t.many()
			"summon": a *= t.many() * 0.6          # not all of them always have somebody before them
			"deed": a *= t.d.get("alarm", 0.0)          # what it does to whoever walks by, as a share of its damage and pause
			"bolt": a *= 3.66 * (1.0 - pow(0.75, t.chain()))          # each leap does a quarter less, and not always is there somebody to leap to
			"beam": a *= t.hotter() * 0.6
			"ball": a *= t.many(); b = a * 0.5; a -= b
			"arrow" when t.law.has("through"): b = a * t.law.through; a -= b
			"arrow": a *= t.many()          # each archer has an enemy of his own
			"melee": b = a * t.sweep(); a -= b
			"pierce", "blast", "quake", "frost", "spit", "vent", "flame", "pour": b = a; a = 0.0
		if t.d.kind == "pour": b *= 1.0 + t.blaze()[0] * minf(t.wait(), t.blaze()[1])          # and the ground burns on
		for v in (Drill.post(self, t) if t.d.kind == "summon" else t.cells.keys()): one[v] = one.get(v, 0.0) + a; each[v] = each.get(v, 0.0) + b
		if t.d.kind == "frost": for v in t.cells: cold[v] = minf(cold.get(v, 1.0), t.slow())
		if t.d.has("throws"): for v in t.cells: thrown[v] = t.d.throws
	if aloft: for q: Array in Hex.near(w.land.castle.x & 1, Deeds.ANGEL.reach): var v: Vector2i = w.land.castle + q[1]; one[v] = one.get(v, 0.0) + aloft
	return [one, each, cold, thrown]

## The commander raises his arm: at the horn, and when he is chosen on the title.
func salute() -> void:
	if quiet: return
	for t: Tower in towers.values(): if t.d.has("seat"): Alliance.greet(t)
	var marshal: Node3D = podium.men.get(commander, self.marshal) if is_instance_valid(podium) else self.marshal; pose(marshal, "cast"); fx.flash(marshal.position + Vector3(0, 1.6, 0), Color(0.5, 0.75, 1) if commander == "marshal" else Commanders.ALL[commander].color, 2.0, 0.6)
	var p := Models.anim(marshal)
	if p: p.clear_queue(); if p.has_animation("idle"): p.queue("idle")

# ------------------------------------------------------------------ hand, mouse, camera
func hold(id: String) -> void:
	tool = "" if id == tool else id; Diary.take(tool)
	if ghost: ghost.queue_free(); ghost = null
	if tool != "": pick(Vector2i(-999, -999), false)
	if Data.TOWERS.has(tool): ghost = Tower.look(tool, Vector2i.ZERO, side); Archers.pose(ghost); Tower.swell(ghost.get_child(0), tool); if Alliance.is_seat(tool): Castle.dress(ghost.get_child(0), maxi(1, Alliance.level(self, Data.TOWERS[tool].seat)))          # moved, it looks as it stands
	elif Data.WORKS.has(tool): ghost = Models.make("terrain", tool); ghost.scale = Data.WORK_DRAWN
	if ghost: add_child(ghost); ghost.visible = false
	if ghost: for more in ghost.find_children("Lv?*", "", true, false): more.visible = false          # what one sees is what one gets: level 1
	hover = Vector2i(-999, -999); why = ""; if pad: pad.loosen()
	pace()
	refresh_marks()
	if hud: hud.changed()
func pick(v: Vector2i, redraw := true) -> void:
	picked = v
	if redraw: refresh_marks(); if hud: hud.changed()
func under_mouse() -> Vector2i:
	var o := cam.project_ray_origin(mouse); var d := cam.project_ray_normal(mouse); var v := ground_at(o, d)
	if tool != "": return v          # something in the hand goes on the ground
	var t := statue_at(o, d, INF if v == NOWHERE else (at_mouse.distance_to(Vector2(o.x, o.z)) / Vector2(d.x, d.z).length()))
	return t if t != NOWHERE else v
## The building whose body the line of sight meets before anything else: an upright cylinder each, as wide as Data.SIZES says ("body") and as tall as its model. A giant is picked by its helmet as well as by its feet.
func statue_at(o: Vector3, d: Vector3, least: float) -> Vector2i:
	var out := NOWHERE; var way := Vector2(d.x, d.z); var a := way.length_squared()
	if a < 0.0001 or d.y > -0.02: return out
	var from := Vector2(o.x, o.z)
	for v: Vector2i in towers:
		var t: Tower = towers[v]; if not t.visible: continue
		var at := t.position; var low := (at.y - o.y) / d.y; var high := (at.y + t.top - o.y) / d.y; var s := INF
		if t.hollow:          # what stands in the yard of a bastion can be picked too
			for u in t.foot: s = minf(s, meets(from - Hex.centre(u), way, a, 0.87, low, high))
		else: s = meets(from - Vector2(at.x, at.z), way, a, t.body, low, high)
		if s < least: least = s; out = v
	for v: Vector2i in works:
		var x: Dictionary = works[v]; var n: Node3D = x.node; if not n.visible: continue
		var at := n.position; var s := meets(from - Vector2(at.x, at.z), way, a, 0.62 * Data.WORK_DRAWN.x, (at.y - o.y) / d.y, (at.y + float(x.tall) - o.y) / d.y); if s < least: least = s; out = v
	return out
## How far along a line of sight (f = from the middle of the cylinder to the eye, way: its direction from above, a = its length squared) lies the point where it enters an upright cylinder; low, high: where it comes to the height of its foot and of its top. INF = it goes by.
static func meets(f: Vector2, way: Vector2, a: float, r: float, low: float, high: float) -> float:
	var b := f.dot(way); var k := b * b - a * (f.length_squared() - r * r); if k < 0.0: return INF
	k = sqrt(k); var s := maxf((-b - k) / a, high)          # through its side, or from above through its top
	return s if s <= (-b + k) / a and s <= low else INF
func ground_at(o: Vector3, d: Vector3) -> Vector2i:
	if d.y > -0.02: return NOWHERE          # up to the sky
	var way := Vector2(d.x, d.z); var p := o + d * maxf((crest() + 0.05 - o.y) / d.y, 0)
	for i in 90:          # from hexagon to hexagon along the line of sight, from above the highest land there can be
		var v := Hex.at(p.x, p.z); var y := maxf(board.y_of(v), Hex.WATER); var here := Vector2(p.x, p.z) - Hex.centre(v); var out := INF
		for n: Vector2 in Hex.DIRS: if way.dot(n) > 0.0001: out = minf(out, (Hex.S3 * 0.5 - here.dot(n)) / way.dot(n))
		var down := maxf((y - p.y) / d.y, 0.0)
		if down <= out: p += d * down; at_mouse = Vector2(p.x, p.z); return v
		p += d * (maxf(out, 0.0) + 0.001)
	return NOWHERE
var asked_ := []             ## where the mouse and the camera were when it was last looked up what lies under them,
var asked_n := 0             ## how many frames ago,
var found_ := NOWHERE        ## and what it was
func point() -> void:
	var v := NOWHERE
	if get_viewport().gui_get_hovered_control() == null and not dragging:
		var asked := [mouse, still_eye, tool]
		if asked == asked_ and asked_n < 12: asked_n += 1; v = found_          # neither hand nor eye has moved: some five times a second is enough for what is being built there
		else: v = under_mouse(); asked_ = asked; asked_n = 0; found_ = v
	if v == hover and at_mouse == at_was: return
	at_was = at_mouse; v = anchor_for(v)
	if v != hover: hover = v; if not ring_alone(): refresh_marks()
## The first hexagon of the tower in the hand, so that the middle of its ground lies under the mouse. Where it fits pulls a little, the more the larger it is; and it stays where it is until another place is clearly nearer (stay), so a slow hand never makes it jump to and fro.
func anchor_for(v: Vector2i, stay := true) -> Vector2i:
	if not Data.TOWERS.has(tool) or v == NOWHERE or Data.size(tool) == 1: return v
	var shape: String = Data.shape(tool); var off := Hex.middle(Hex.stand(shape, Vector2i.ZERO, side)); var u0 := Hex.at(at_mouse.x - off.x, at_mouse.y - off.y); var pull := 0.25 + 0.05 * Data.size(tool); var near := []
	for d in range(-1, 6):
		var u := u0 if d < 0 else Hex.next(u0, d); near.append([at_mouse.distance_to(Hex.centre(u) + off) + (0.0 if w.h.has(u) else 0.9) - (STAY if stay and u == hover else 0.0), u])
	near.sort_custom(func(a, b): return a[0] < b[0]); var best: Vector2i = near[0][1]; var least: float = near[0][0]
	for q in near:
		if q[0] - pull >= least: break
		if w.misfits(tool, Hex.stand(shape, q[1], side)).is_empty(): return q[1]          # they come nearest first: the first that fits is the best of those
	return best
const STAY := 0.16
## A tower of three hexagons and more that does not lie right under the hand: how often R has to be pressed until it does, there where the hand is; 0 = it is no question of turning. Where a cannon fits at all, it mostly fits at one turn of six (tools/bot.sh --fits). One that then hits their road goes before one that does not.
func turns_to_fit() -> int:
	if tool == "" or not Data.TOWERS.has(tool) or Data.size(tool) < 3: return 0
	var key := [tool, side, hover, w.age, w.occ.size()]; if key == fit_for: return fit_in          # once for each hexagon the hand comes to, not in every frame
	fit_for = key; fit_in = 0; var was := side; var l := []
	for k in range(1, 6):
		side = posmod(was + k, 6); var on := Hex.stand(Data.shape(tool), anchor_for(hover, false), side)
		if on.all(func(u): return w.h.has(u)) and w.misfits(tool, on).is_empty(): l.append([k, on])
	side = was; if l.is_empty(): return 0
	fit_in = l[0][0]; if l.size() > 1: var road := their_road(); for q in l: if Tower.cells_for(w, tool, q[1], posmod(was + q[0], 6), reach_here(tool, q[1][0])).keys().any(func(c): return road.has(c)): fit_in = q[0]; break
	return fit_in
var fit_for := []
var fit_in := 0
## R: the tower in the hand turns by 60 degrees, clockwise or back.
func turn_tool(by := 1) -> void:
	if not Data.TOWERS.has(tool): return
	side = posmod(side + by, 6); Diary.turn(); at_was = Vector2.INF; if not quiet: sfx.play("click", -14, 1.25); if not turned: turned = true; keep_view()
	if not quiet and get_viewport().gui_get_hovered_control() == null: hover = anchor_for(under_mouse(), false)          # over the bar only its little pictures turn
	refresh_marks()
## The preview glides to its place and turns softly (about an eighth of a second); what it would reach is painted there at once.
func glide(dt: float) -> void:
	if not ghost or not ghost.visible: return
	var k := 1.0 if swift else 1.0 - exp(-dt * 28.0); ghost.position = ghost.position.lerp(ghost_at, k)
	if Data.TOWERS.has(tool): var m := ghost.get_child(0) as Node3D; m.rotation.y = lerp_angle(m.rotation.y, -side * PI / 3.0, k)
const REACH_UP := Color(1.0, 0.60, 0.04, 0.78)          ## what a tower reaches only because it stands high
## From here until as_it_is() everybody walks as he would if this stood or were dug here already. false: that changes no way, and there is nothing to take back.
func suppose(id: String, on: Array[Vector2i]) -> bool:
	if run: run.aside(true)
	if w.suppose(on, 1 if id == "raise" else -1 if id == "lower" else 0): return true
	if run: run.aside(false)
	return false
func as_it_is() -> void:
	w.back(); if run: run.aside(false)
func refresh_marks() -> void:
	if quiet: return
	if glance != NOWHERE and towers.has(glance):          # its row on the board of damage is pointed at: for as long as that lasts it is as if it were picked, with nothing in the hand
		var was := [picked, tool, hover, glance]; if ghost: ghost.visible = false
		picked = glance; tool = ""; hover = towers[glance].cell; glance = NOWHERE; refresh_marks(); picked = was[0]; tool = was[1]; hover = was[2]; glance = was[3]; lit = []; return
	hits = -1; lifted = 0; var as_if := false; var shown := ghost != null and ghost.visible; marks.aim(); var v := hover; var paint := {}; var line := Color(0, 0, 0, 0); var rings := {}; why = ""          # rings: the hexagons under the hand
	if ghost: ghost.visible = false
	if state == TITLE or state == OVER: show_routes(); marks.points({}); marks.paint({}, line); return
	if tool == "" :
		if towers.has(picked):
			for c in towers[picked].cells: paint[c] = REACH if towers[picked].cells[c] == 0 else REACH_UP
			var t: Tower = towers[picked]; line = Color(0.65, 0.88, 1, 0.95); marks.aim(t.foot, {}, {}, t.front(), t.arc())          # what it hits and what it owes to its height one has to know while it is in the hand; here the line round its reach is enough
		elif tower_at(v):
			for c in tower_at(v).cells: paint[c] = Color(REACH, 0.18)
			line = Color(0.6, 0.85, 1, 0.7)
		for u in (tower_at(v).foot if tower_at(v) else [v]): if w.h.has(u): rings[u] = Color(1, 1, 1, 0.75)
	elif w.h.has(v) or Hex.stand(Data.shape(tool), v, side).any(func(u): return w.h.has(u)):
		# red: only the hexagons that are in the way. If just gold or workers are missing the ground stays good and the words alone are red.
		why = why_not(tool, v, side); var on := Hex.stand(Data.shape(tool), v, side); var bad := red; var fits := bad.is_empty(); as_if = fits and state == BUILD and suppose(tool, on); hits = -1; var good := Color(0.6, 1, 0.6, 1); var no := Color(1, 0.35, 0.28, 1); var done := marks.is_fresh(v)          # done: it was ordered a moment ago, that is no refusal
		if ghost:
			var ghost_was := ghost.position; ghost.visible = not on.any(func(u): return not w.h.has(u) or w.occ.has(u) or not w.feat.get(u, "") in ["", "crystal"]); ghost.position = board.over(v)
			if on.size() > 1 and ghost.visible: stand_ghost(on)
			ghost_at = ghost.position; ghost.rotation.y = 0.0 if Data.TOWERS.has(tool) else PI
			if swift: glide(1.0)
			elif shown and ghost.visible: ghost.position = ghost_was
		if Data.TOWERS.has(tool) and fits:
			var sees := Tower.cells_for(w, tool, on, side, reach_here(tool, v)); var d: Dictionary = Data.TOWERS[tool]; var road := their_road(); hits = 0; for c in sees: lifted = maxi(lifted, sees[c])
			for c in sees: paint[c] = ROAD if road.has(c) else REACH if sees[c] == 0 else REACH_UP; hits += int(road.has(c))
			line = Color(0.65, 0.88, 1, 0.95) if hits else Color(1.0, 0.88, 0.50, 0.9); if hits == 0: good = Color(1.0, 0.86, 0.36, 1)
			var blind := Glyph.blind_of(w, tool, on, side, reach_here(tool, v), {}, sees); marks.aim(on, sees, blind, Hex.front(d.shape, side), Tower.fan_of(d), road)
		elif turns_help(tool, on): marks.aim(on, {}, {}, Hex.front(Data.TOWERS[tool].shape, side), Tower.fan_of(Data.TOWERS[tool]), {})          # one sees where its front is
		if on.size() > 1:          # all its ground: green-blue where it fits, red where it does not
			if hits != 0: good = Color(0.35, 1, 0.86, 1)
			for u in on: if w.h.has(u) and not done: rings[u] = no if bad.has(u) else good; paint[u] = Color(0.96, 0.0, 0.14, 0.82) if bad.has(u) else Color(good, 0.42)
		elif not done: rings[v] = good if fits else no; if not fits: paint[v] = Color(0.96, 0.0, 0.14, 0.7)
		if done: for u in (tower_at(v).foot if tower_at(v) else [v]): rings[u] = Color(1.0, 0.84, 0.40, 1)
	show_routes(); if as_if: as_it_is()          # the arrows show how they would walk if it stood there
	marks.points(rings); marks.pale(hits == 0); marks.paint(paint, line, tool == "")
	lit = lit_by()
## The hand moves on while a tower is picked: as long as all this is as it was when its reach was painted, that lies there already and only the ring goes along. A volcano has three hundred hexagons.
var lit := []
func lit_by() -> Array:
	var t: Tower = towers.get(picked) if tool == "" and not state in [TITLE, OVER] and board.lift.is_empty() else null
	return [t.get_instance_id(), t.cells, t.law, w.age, day, state, board.drawn, board.heaps.size(), marks.far(), marks.dusk()] if t else []
func ring_alone() -> bool:
	if lit.is_empty() or lit != lit_by(): return false
	why = ""; var rings := {}; for u in (tower_at(hover).foot if tower_at(hover) else [hover]): if w.h.has(u): rings[u] = Color(1, 1, 1, 0.75)
	marks.points(rings); return true
const ROAD := Color(0.10, 0.50, 1, 0.98)          ## their road where the tower in the hand would hit it
## How far a tower would reach from this hexagon: near the ice the frost reaches further (Run.gifts_at, Tower.base_range).
func reach_here(id: String, v: Vector2i) -> int: return Tower.reach_of(id) + (Data.GIFTS.frost.range if run and run.gifts_at(id, v).has("frost") else 0)
var hits := -1               ## how many hexagons of their road the tower in the hand would reach from here, -1 = it is not about that
## Every hexagon they will walk tonight, and the road of a gate that still sleeps. With a tower in the hand or picked that strikes flyers also what they cross.
func their_road() -> Dictionary:
	var swims: bool = tower_at(picked) == null or Swim.reaches_from(tower_at(picked).id) if tool == "" else Data.TOWERS.has(tool) and Swim.reaches_from(tool)          # their way in the water, for a tower that strikes them there
	var t := tower_at(picked) if tool == "" else null; var out := {}; if t.knows.has("air") if t else Traits.answers(tool, "air"): for p in skies(day): for v in p: out[v] = true
	for k in routes_on(day) + range(gates.size() * 2).filter(func(i): return not awake(i / 2)).map(func(i): return [i / 2, 1, false, i % 2]): if k[1] != Swim.SWIM or swims: for v in way.callv(k): out[v] = true
	return out
## A big preview over ground that is not level yet stands on its highest hexagon.
func stand_ghost(on: Array[Vector2i]) -> void:
	ghost.position = middle(on); var b := ghost.find_child("Foot", true, false) as Node3D
	for u in on: ghost.position.y = maxf(ghost.position.y, board.over(u).y)
	if b: b.visible = red.is_empty()          # refused: no paving over the red hexagon, it has to be seen
var just := []               ## what was built last and with the pointer on which hexagon; where it stands (a large one moves to where it fits), and when
var just_v := NOWHERE
var just_at := 0
func click(v: Vector2i) -> void:
	if state == OVER: return          # the end card is on its way
	if tool == "":
		var hit := w.occ.has(v); if hit: sfx.play("click", -10)
		pick(w.occ[v] if hit else w.base.get(v, NOWHERE)); return
	var under := v; var digs := tool in ["raise", "lower"]; v = anchor_for(v)
	if not digs and just == [tool, under] and w.occ.has(just_v) and Time.get_ticks_msec() - just_at < 800: return          # a second press right behind the first: it stands already, and no second one beside it is meant. Digging twice is
	if use(tool, v, side):
		just = [] if digs else [tool, under]; just_v = v; just_at = Time.get_ticks_msec()
		if Alliance.is_seat(tool) or workers <= 0 or (not tool in ["raise", "lower"] and short_of(cost_of(tool)) != ""): hold("")
		else: refresh_marks()
func _input(e: InputEvent) -> void:
	if e is InputEventMouse: mouse = e.position
func _unhandled_input(e: InputEvent) -> void:
	if e is InputEventMouseButton:
		if e.button_index == MOUSE_BUTTON_LEFT and e.pressed and state != TITLE: click(under_mouse())
		elif e.button_index == MOUSE_BUTTON_RIGHT and e.pressed:
			dragging = true; set_meta("moved", 0.0)
		elif e.button_index == MOUSE_BUTTON_RIGHT:
			dragging = false
			if get_meta("moved", 0.0) < 6: if tool != "": hold(tool) 
			else: pick(NOWHERE)
		elif e.button_index == MOUSE_BUTTON_MIDDLE: swing(e.pressed, e.double_click)
		elif e.button_index == MOUSE_BUTTON_WHEEL_UP: want_zoom = maxf(10, want_zoom * 0.9)
		elif e.button_index == MOUSE_BUTTON_WHEEL_DOWN: want_zoom = minf(farthest(), want_zoom * 1.1)
	elif e is InputEventMouseMotion and swinging: tilt_view(e.relative)
	elif e is InputEventMouseMotion and dragging:
		set_meta("moved", get_meta("moved", 0.0) + e.relative.length()); want += Basis(Vector3.UP, yaw) * Vector3(-e.relative.x, 0, -e.relative.y * 1.3) * zoom * 0.00075
	elif e is InputEventKey and e.pressed and not e.echo:
		var k: int = e.keycode
		if k == KEY_F11: Screen.fill(not Screen.full); keep_view(); hud.front.refresh(); return          # on the title too
		if state == TITLE:
			if k == KEY_U and is_instance_valid(hud.news_b) and hud.news_b.is_visible_in_tree(): hud.news_b.pressed.emit()
			elif hud.front.on(): hud.front.key(k)
			elif k in [KEY_ESCAPE, KEY_ENTER, KEY_SPACE]: hud.resume()          # the list of keys
			return
		match k:
			KEY_ESCAPE: if tool != "": hold(tool) 
			elif towers.has(picked) or works.has(picked): pick(NOWHERE)
			elif hud.note_pin: hud.shut_note()
			else: hud.menu()
			KEY_SPACE: if state == BUILD: start_night()
			elif state == NIGHT: hud.cycle_speed()
			KEY_TAB: if state == BUILD: hud.next_tier(-1 if e.shift_pressed else 1)
			else: hud.cycle_speed()
			KEY_K: raise_rank()
			KEY_Z: if state == BUILD: hud.next_page(-1 if e.shift_pressed else 1)
			KEY_Q: turn_view((ceilf(want_yaw / (PI / 3) - 0.02) - 1.0) * PI / 3 - want_yaw)          # to the next of the six directions, wherever the mouse has turned it
			KEY_E: turn_view((floorf(want_yaw / (PI / 3) + 0.02) + 1.0) * PI / 3 - want_yaw)
			KEY_X, KEY_HOME: fly_to(home_view())
			KEY_G: next_band() if state == NIGHT else next_gate()
			KEY_T: hud.trader()
			KEY_B: SkillTree.open(hud)
			KEY_N: hud.tally.fold()
			KEY_L: hud.TowerList.open(hud)
			KEY_U: hud.ask_pick()
			KEY_P: flip(towers.get(picked))
			KEY_DELETE: remove(picked)
			_:
				if k == KEY_R and state == BUILD and tool == "" and towers.has(picked): hud.nudge("Built towers cannot turn")
				elif k == KEY_R: turn_tool(-1 if e.shift_pressed else 1)
				elif state == BUILD and k == KEY_F: hold("raise")
				elif state == BUILD and k == KEY_V: hold("lower")
				elif k == KEY_H: hire()
				elif k == KEY_O: hud.ask_note()
## Turns round what lies in the middle of the picture, so that the valley stays in it.
func turn_view(a: float) -> void:
	var near := smoothstep(Daylight.FLY, 12.0, want_zoom); var out_ := smoothstep(Daylight.FLY, w.land.stand.w, want_zoom)
	var arm := Basis(Vector3.UP, want_yaw) * Vector3(0, 0, lerpf(lerpf(lerpf(REACH_IN, 3.0, steepness(want_lean)), 0.5, near), 8.0, out_)); want_yaw += a          # from the middle of the picture to where the camera looks
	want += (arm.rotated(Vector3.UP, a) - arm) / lerpf(1.0, 1.0 if run else 0.6, out_); want.y = 0.0
## The wheel goes down: from now on the mouse tilts and turns the view. Two quick clicks bring back the usual one.
func swing(on: bool, twice := false) -> void:
	swinging = on and state != TITLE
	if not on: keep_view(); return
	if twice: want_lean = LEAN; turn_view(-wrapf(want_yaw, -PI, PI)); swung = true; return
	var up := rad_to_deg(rest.y); lean = minf(lean + up, STEEP); want_lean = lean; rest.y = 0.0          # where a mountain had lifted the view, the hand takes over from there
## The land follows the hand: down looks more from above, up more towards the horizon, left and right turn round the middle of the picture.
func tilt_view(by: Vector2) -> void:
	var to := clampf(want_lean + by.y * 0.16, FLAT, STEEP)
	if to > want_lean or rest.y < 0.03: want_lean = to          # it does not go into a mountain
	turn_view(deg_to_rad(-by.x * 0.22)); swung = true
func learn(k: String) -> void: if hud and not quiet: hud.learn(k)
## 0 = as flat as the painted picture, 1 = from here one sees behind the tables.
func steepness(a: float) -> float: return clampf((a - 34.0) / 13.0, 0.0, 1.0)
func keep_view(file := VIEW) -> void:
	if file == VIEW and not OS.get_cmdline_user_args().is_empty(): return          # tests and pictures leave the player's view alone
	var c := ConfigFile.new(); c.set_value("view", "lean", want_lean); c.set_value("view", "swung", swung); c.set_value("view", "turned", turned); c.set_value("view", "shakes", Gamepad.shakes); c.set_value("view", "speed", speed); c.set_value("view", "commander", Commanders.picked); c.set_value("view", "full", Screen.full); c.set_value("view", "quakes", Screen.shakes); c.set_value("view", "board", Tally.open); c.set_value("view", "learned", Hud.learned); c.set_value("view", "medals", Hud.spread); c.set_value("view", "arrows", Ways.arrows); c.save(file)
static var led := false
func recall_view(file := VIEW) -> void:
	var first := not led; led = true          # also if there is no file yet: the one that lead() writes would else be read at the next start of a scene, over the head of whoever leads a kept run
	var c := ConfigFile.new(); if c.load(file) != OK: return
	if first: var who := str(c.get_value("view", "commander", "marshal")); if Commanders.has(who): Commanders.picked = who          # once: later the last run may have had another
	if Screen.asks(): Screen.fill(bool(c.get_value("view", "full", true)))
	want_lean = clampf(float(c.get_value("view", "lean", LEAN)), FLAT, STEEP); lean = want_lean; swung = bool(c.get_value("view", "swung", false)); turned = bool(c.get_value("view", "turned", false)); Gamepad.shakes = bool(c.get_value("view", "shakes", true)); Screen.shakes = bool(c.get_value("view", "quakes", true)); Tally.open = bool(c.get_value("view", "board", false)); Hud.learned = c.get_value("view", "learned", {}); Hud.spread = bool(c.get_value("view", "medals", false)); Ways.arrows = bool(c.get_value("view", "arrows", false)); speed = clampf(roundf(float(c.get_value("view", "speed", 1.0))), 1.0, 3.0)
func fly(dt: float) -> void:
	if swinging and not Input.is_mouse_button_pressed(MOUSE_BUTTON_MIDDLE) and not (pad and pad.tilts): swing(false)
	if dragging and not Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT): dragging = false          # let go where the game could not hear it: over a window, or while land was chosen
	var up := float(not hud.modal() and state in [BUILD, NIGHT] and (Input.is_key_pressed(KEY_C) or pad != null and pad.above)); tip = up if swift else move_toward(tip, up, dt * 2.2)
	if state == TITLE: want_yaw = sin(light.clock * 0.09) * 0.22
	elif not hud.modal():
		var m := Vector3(float(Input.is_key_pressed(KEY_D) or Input.is_key_pressed(KEY_RIGHT)) - float(Input.is_key_pressed(KEY_A) or Input.is_key_pressed(KEY_LEFT)), 0, float(Input.is_key_pressed(KEY_S) or Input.is_key_pressed(KEY_DOWN)) - float(Input.is_key_pressed(KEY_W) or Input.is_key_pressed(KEY_UP)))
		want += Basis(Vector3.UP, yaw) * m * dt * zoom * 0.6
	var box := w.land.box; want.x = clampf(want.x, box.position.x + 1.0, box.end.x - 0.5); want.z = clampf(want.z, box.position.y + 1.0, box.end.y - 0.4); aim_camera(1.0 - exp(-dt * 9.0)); fx.shake = maxf(0, fx.shake - dt * 0.6)
## How steeply it looks down is the player's choice (lean), the same from near and far. Title, nightfall and dawn look out as the painted picture does (light.tilt).
## It rises by itself when a table or a ridge stands between it and what it looks at.
var still_eye := Transform3D.IDENTITY          ## where the camera is, without the shaking of a blow: that hides nobody and moves no mouse
func aim_camera(k: float) -> void:
	if k == 1.0: light.settle()
	look = look.lerp(want, k); zoom = lerpf(zoom, want_zoom, k); yaw = lerpf(yaw, want_yaw, k); lean = lerpf(lean, want_lean, k)
	var s := w.land.stand; var stand := Vector3(s.x, s.y, s.z); var t: float = light.tilt; var out_ := smoothstep(Daylight.FLY, s.w, zoom); var near := smoothstep(Daylight.FLY, 12.0, zoom); var over := clampf((zoom - s.w) / 30.0, 0, 1);
	env.ssao_intensity = 1.8 * smoothstep(0.34, 0.60, near); env.ssao_enabled = env.ssao_intensity > 0.02 and Deck.look("ssao") > 0          # soft contact shade only where one is close enough to see it: from afar it costs a millisecond and shows nothing
	framed = lerpf(framed, float(hud != null and hud.visible and state != TITLE), k)
	cam.fov = lerpf(Daylight.WIDE + 6.0 * framed * (1.0 - near), 60.0 - Daylight.WIDE * 0.7, over)
	var low := lerpf(lerpf(34.0, 41.0, near), Daylight.LOW, out_); var lift := lerpf(lerpf(9.4, 0.8, near), Daylight.UP, out_)
	var here := look + Basis(Vector3.UP, yaw) * Vector3(0, 0, 7.5) * (1.0 - near); here.y = 0.0; var under := land_under(here); rest.x = lerpf(rest.x, under, k)
	var home := home_view(); if run: stand += look - home          # a long valley: the wide view goes along with the player, it does not fly home
	var at := (here + Vector3(0, lerpf(1.2, rest.x + 0.3, maxf(near, 0.35)), 0)).lerp(stand if run else stand + (look - home) * Vector3(0.6, 0, 0.6), out_)
	var p := deg_to_rad(lean); var turned := yaw; var above := maxf(smoothstep(0.0, 1.0, tip), steepness(lean + rad_to_deg(rest.y))) * (1.0 - near) * (1.0 - t)
	var far := zoom * (1.0 + 0.16 * above * (1.0 - out_))          # looking down more steeply it steps back, so the edges of the valley stay in the picture
	at += Basis(Vector3.UP, yaw) * Vector3(0, 0, lerpf(-10.5, 0.0, out_)) * above          # from above: the head tips forward, castle and gates both stay in the picture
	rest.y = lerpf(rest.y, maxf(clear_view(at, p, turned, far), smoothstep(0.0, 1.0, tip) * (deg_to_rad(ALOFT) - p)), k); p += rest.y; lift *= (1.0 - smoothstep(0.0, 0.35, p - deg_to_rad(low))) * (1.0 - over)
	if t > 0.0: p = lerpf(p, deg_to_rad(Daylight.LOW), t); at = at.lerp(stand, t); far = lerpf(zoom, s.w, t); lift = lerpf(lift, Daylight.UP, t); turned = lerp_angle(yaw, yaw * 0.25 if state == TITLE else 0.0, t)      # the head lifts to the notch: title, nightfall, dawn
	cam.position = at + Basis(Vector3.UP, turned) * Vector3(0, sin(p), cos(p)) * far; cam.look_at(at + Vector3(0, lift, 0))
	if is_instance_valid(podium): podium.aim(cam)
	still_eye = cam.transform
	if fx and fx.shake > 0 and Screen.shakes: cam.position += Vector3(randf_range(-1, 1), randf_range(-1, 1), randf_range(-1, 1)) * fx.shake
	if has_meta("antics") and Screen.shakes: cam.position += Antics.of(self).trembles()
## The height of the land around a place, evened out.
func land_under(at: Vector3) -> float:
	var v := Hex.at(at.x, at.z); var sum := 0.0
	for d in range(-1, 6): sum += maxf(board.y_of(v if d < 0 else Hex.next(v, d)), 0.0)
	return sum / 7.0
## How much steeper (radians) the camera must look so that nothing tall stands before the place it looks at, nor before the lower part of the picture.
func clear_view(at: Vector3, p: float, turned: float, far: float) -> float:
	if board.lift.is_empty() and cleared and cleared[4] == board.drawn and at.distance_squared_to(cleared[0]) < 1e-4 and absf(p - cleared[1]) < 5e-4 and absf(turned - cleared[2]) < 5e-4 and absf(far - cleared[3]) < 5e-3: return cleared[5]          # the camera stands still: half a millisecond saved
	cleared = [at, p, turned, far, board.drawn, 0.0]; cleared[5] = cleared_(at, p, turned, far); return cleared[5]
var cleared := []            ## where it was asked last, and what came out
func cleared_(at: Vector3, p: float, turned: float, far: float) -> float:
	var need := p; var back := Basis(Vector3.UP, turned) * Vector3(0, 0, 1); var side := Basis(Vector3.UP, turned) * Vector3(1, 0, 0)
	for i in range(2, 15):
		var d := far * i / 14.0 * 0.95
		for q in [-1.6, 0.0, 1.6]:
			var o: Vector3 = at + back * d + side * float(q); var y := maxf(board.y_of(Hex.at(o.x, o.z)), 0.0) + 1.0 - at.y
			if y > 0.0: need = maxf(need, minf(atan2(y, d), asin(clampf(y / far * 1.05, 0.0, 0.9)) if i == 14 else 9.0))
	return maxf(minf(need, deg_to_rad(66.0)) - p, 0.0)
const ALOFT := 76.0          ## degrees: the view while C is held
var tip := 0.0
var swift := Array(OS.get_cmdline_user_args()).any(func(a): return a.begins_with("--shot=") and not a.contains("hitch") and not a.contains("glide") or a == "--smoke")          ## pictures and tests do not wait for the camera
## The numbers of all bars and of all glowing feet, handed over in one piece: for each of them three rows of its transform, then [colour,] custom data. What never changes is written once.
const BAR := 20
const FOOT := 16
var bar_nums := PackedFloat32Array()
var foot_nums := PackedFloat32Array()
var bar_man := PackedFloat32Array([0.55, 0, 0, 0, 0, 0.11, 0, 0, 0, 0, 1, 0, 0.30, 0.86, 0.42, 1, 0, 0, 0, 0])          ## the bar of one of ours: green, always the same size
const TINTS := Foe.LOOKS          ## (the bar of the Rat King)
## What all of them have in common: whenever one of these numbers is another one, everybody writes all of his own anew (Foe.said_for).
var bar_mode := []
var bar_told := 0
func draw_bars() -> void:
	var far := smoothstep(14.0, 44.0, zoom); var mode := [lerpf(0.95, 1.10, far), lerpf(0.95, 1.45, far), smoothstep(0.55, 0.9, night) * lerpf(0.55, 1.0, far), 0.17 * clampf(zoom / 36.0, 0.8, 1.5), zoom < 24.0]          # how wide the rings of the small and of the large ones are, how much night, the dot over an unhurt head, whether one is so close that he needs none
	if foes.is_empty() and men.is_empty() and feet.multimesh.visible_instance_count == 0 and bars.multimesh.visible_instance_count == 0: return
	if mode != bar_mode: bar_mode = mode; bar_told += 1; Foe.mode = mode
	var b := PackedFloat32Array(); var g := PackedFloat32Array(); var eye := cam.transform.affine_inverse(); var soon := Horde.clock + get_process_delta_time(); var up := tan(deg_to_rad(cam.fov) * 0.5); var out := up * maxf(get_viewport().get_visible_rect().size.aspect(), 1.0); var told := bar_told
	var most := 210 * BAR; var tight := foes.size() + men.size() > 209; var all_ := feet.multimesh.instance_count * FOOT
	for f: Foe in foes:
		if tight and (b.size() >= most or g.size() >= all_): f.seen = true; continue          # more than there are bars for: he still moves
		f.numbers(eye, out, up, soon, told, g, b)
	for m: Drill.Man in men:          # ours: always a bar, for one wants to know how long they will hold
		if m.late > 0.0 or b.size() >= most: continue
		var r := bar_man; var at := m.at; r[3] = at.x; r[7] = at.y + 0.08 + 1.08 * Horde.OURS; r[11] = at.z; r[16] = clampf(m.hp / m.full, 0.0, 1.0); b.append_array(r)
	var n := b.size() / BAR; var p := g.size() / FOOT; b.resize(bars.multimesh.instance_count * BAR); g.resize(all_); bar_nums = b; foot_nums = g
	if n: bars.multimesh.buffer = b
	if p: feet.multimesh.buffer = g
	bars.multimesh.visible_instance_count = n; feet.multimesh.visible_instance_count = p
