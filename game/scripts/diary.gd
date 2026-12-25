class_name Diary
extends Node
## What happened in a match, one line for each event, for whoever wants to know afterwards how it was played: user://matches/<date and time>.jsonl, read by tools/match.py. A run that is taken up again goes on in its own file.
## Only for the real player; tests and bots write one only if they ask for it (--diary), into a folder of their own. The rest of the game says one line at each place (Diary.say, order, no ...); without a diary that does nothing.
## Nothing here waits for the disk: lines are written by a thread.
static var me: Diary
const KEEP := 60                 ## so many matches stay
var g: Node3D
var file := ""                   ## its name without the folder; Run.keep() remembers it
var lines: PackedStringArray = []
var task := -1
var began := 0                   ## of this sitting, in ms
var since := 0                   ## the day or the night
var before := {}                 ## at the horn: castle, and what each tower had dealt until then
var passed := {}                 ## tonight: gate -> {enemy: how many got through}
var speeds := {}                 ## tonight: speed -> real seconds
var hand := {}                   ## today: what was taken in hand how often
var turns := 0                   ## R, today
var turned := 0                  ## and since the last order
var refused := 0
var idle := 0.0                  ## seconds in a menu
var thrown := 0                  ## tonight: riders thrown by pikes,
var hoard := false               ## and whether a king has left his hoard

static func wanted() -> bool: return OS.get_cmdline_user_args().is_empty() or "--diary" in OS.get_cmdline_user_args()
static func folder() -> String: return "user://" + Run.file().get_file().trim_suffix(".run").trim_suffix("_" + Run.level if Run.level else "").replace("valley", "matches")          # all levels in one folder
static func open(game: Node3D) -> void:
	me = null; if not wanted(): return
	me = Diary.new(); me.g = game; me.name = "Diary"; me.file = game.kept_run.get("diary", ""); me.process_mode = Node.PROCESS_MODE_ALWAYS; game.add_child(me)
static func book() -> String: return me.file if me else ""
## An event: what, and whatever else there is to say about it.
static func say(what: String, more := {}) -> void: if me and me.began: me.put(what, more)
func put(what: String, more := {}) -> void:
	var o := {"t": snappedf((Time.get_ticks_msec() - began) / 1000.0, 0.1), "clock": Time.get_time_string_from_system(), "day": g.day + 1, "what": what}; o.merge(more); lines.append(JSON.stringify(o)); if task < 0: write()
func write() -> void:
	if lines.is_empty(): return
	var l := lines; lines = []; var to := folder().path_join(file); task = WorkerThreadPool.add_task(_write.bind(to, l), false, "diary")
static func _write(to: String, l: PackedStringArray) -> void:
	var f: FileAccess = FileAccess.open(to, FileAccess.READ_WRITE) if FileAccess.file_exists(to) else null
	if f: f.seek_end()
	else:          # a new one: the oldest make room
		var at := ProjectSettings.globalize_path(to.get_base_dir()); DirAccess.make_dir_recursive_absolute(at); var old := Array(DirAccess.get_files_at(at)).filter(func(n): return n.ends_with(".jsonl")); old.sort()
		for n in old.slice(0, maxi(0, old.size() - KEEP + 1)): DirAccess.remove_absolute(at.path_join(n))
		f = FileAccess.open(to, FileAccess.WRITE); if not f: return
	for x in l: f.store_line(x)
func _process(_dt: float) -> void:
	if task >= 0 and WorkerThreadPool.is_task_completed(task): WorkerThreadPool.wait_for_task_completion(task); task = -1; write()
	if not began: return
	var t := Time.get_ticks_msec(); var dt := minf((t - _was) / 1000.0, 1.0); _was = t; pace.beat(Engine.time_scale >= 0.01, g.foes.size())
	if Engine.time_scale < 0.01: idle += dt
	elif g.state == g.NIGHT: var k := str(int(g.speed)); speeds[k] = speeds.get(k, 0.0) + dt
var _was := 0
## How smoothly it ran: every real frame of a day or a night, counted by its length. Menus do not count, for there the world stands still.
var pace := Pace.new()
var by_day := {}                 ## what the day before this night was like
class Pace:
	const FINE := 4              ## so many boxes for each ms
	var boxes := PackedInt32Array(); var n := 0; var longest := 0.0; var foes := 0; var low := 1.0; var card := 0.0; var draw := 0.0; var was := 0
	func _init() -> void: clear()
	func clear() -> void: boxes.resize(200 * FINE + 1); boxes.fill(0); n = 0; longest = 0.0; foes = 0; low = 1.0; card = 0.0; draw = 0.0; was = 0
	func beat(counts: bool, foes_: int) -> void:
		var t := Time.get_ticks_usec(); var ms := (t - was) / 1000.0; var first := was == 0; was = t if counts else 0
		if first or not counts: return
		add(ms, foes_); var vp := (Engine.get_main_loop() as SceneTree).root.get_viewport_rid(); card += RenderingServer.viewport_get_measured_render_time_gpu(vp); draw += RenderingServer.viewport_get_measured_render_time_cpu(vp) + RenderingServer.get_frame_setup_time_cpu()
	func add(ms: float, foes_: int) -> void: n += 1; boxes[mini(int(ms * FINE), boxes.size() - 1)] += 1; longest = maxf(longest, ms); foes = maxi(foes, foes_); low = minf(low, Deck.inner())
	## Frames a second: in the middle, and over the slowest tenth of all frames.
	func told() -> Dictionary:
		if n == 0: return {}
		var seen := 0; var mid := 0.0; var sum := 0.0; var most := maxi(n / 10, 1); var left := most
		for i in boxes.size(): seen += boxes[i]; if seen * 2 >= n: mid = (i + 0.5) / FINE; break
		for i in range(boxes.size() - 1, -1, -1): var k := mini(boxes[i], left); sum += k * (i + 0.5) / FINE; left -= k; if left <= 0: break
		return {"fps": snappedf(1000.0 / mid, 0.1), "fps_slow": snappedf(1000.0 * most / sum, 0.1), "longest_ms": roundi(longest), "frames": n}
func _exit_tree() -> void:
	if began and g.state == g.NIGHT and pace.n > 60: put("ran", ran())          # left in the middle of a night: perhaps because it ran badly
	if began and g.state != g.OVER: put("left", {"state": ["title", "day", "dusk", "night", "dawn", "over", "land"][g.state]})
	if task >= 0: WorkerThreadPool.wait_for_task_completion(task)
	if lines: _write(folder().path_join(file), lines)
	if me == self: me = null

# ------------------------------------------------------------------ the days
static func at(v: Vector2i) -> Array: return [v.x, v.y]
func stand() -> Dictionary: return {"castle": snappedf(g.hp, 0.1), "rank": g.rank, "workers": g.workers, "stores": g.res.duplicate(), "towers": g.towers.size(), "works": g.works.size()}
## A day begins, also the first one, and the one a kept run is taken up with.
static func day() -> void: if me: me._day()
func _day() -> void:
	var t := Time.get_ticks_msec()
	if not began:
		began = t; _was = t; var back := file != "" and FileAccess.file_exists(folder().path_join(file)); if not back: file = fresh_name()
		RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(), true); put("back" if back else "start", {"commander": g.commander, "date": Time.get_date_string_from_system(), "version": version(), "level": "three roads" if g.run and g.run.three() else "a growing valley" if g.run else "the first valley", "seed": g.run.seed_ if g.run else 0, "home": g.run.grow.home if g.run else "", "nights": g.nights()})
	pace.clear(); since = t; hand = {}; turns = 0; turned = 0; refused = 0; idle = 0.0; put("day", stand())
func fresh_name() -> String:
	var n := Time.get_datetime_string_from_system().replace("T", "_").replace(":", "-"); var o := n; var i := 1
	while FileAccess.file_exists(folder().path_join(o + ".jsonl")): i += 1; o = "%s_%d" % [n, i]
	return o + ".jsonl"
## Something was ordered: a tower, a work building, or land raised or lowered.
static func order(id: String, v: Vector2i, turn: int, price: Dictionary) -> void:
	if not me or not me.began: return
	var o := {"id": id, "at": at(v), "height": me.g.w.h[v]}; var what := "dig" if Data.TOOLS.has(id) else "build"
	if Data.TOWERS.has(id): o.merge({"turn": turn, "hexagons": Data.size(id), "road": me.g.hits if me.g.hits >= 0 else me.roads_in(v), "steps_to_castle": Hex.dist(v, me.g.w.land.castle), "turned": me.turned})
	if price: o.price = price
	me.turned = 0; me.put(what, o)
## For the bots and tests, who never see how much of the road a tower in the hand would reach.
func roads_in(v: Vector2i) -> int: var road: Dictionary = g.their_road(); return g.towers[v].cells.keys().filter(func(u): return road.has(u)).size() if g.towers.has(v) else 0
## The player was told no: this is where a game gets tiresome.
static func no(why: String) -> void:
	if not me or not me.began or why == "": return
	me.refused += 1; me.put("no", {"why": why, "hand": me.g.tool, "at": at(me.g.hover) if me.g.w.h.has(me.g.hover) else [], "turn": me.g.side})
static func turn() -> void: if me: me.turns += 1; me.turned += 1
static func take(id: String) -> void: if me and id != "": me.hand[id] = me.hand.get(id, 0) + 1
static func offer(cards: Array) -> void: say("cards", {"cards": cards})
static func land(p: Grow.Piece) -> void: if me: say("land", {"card": p.card, "at": at(p.closed), "gates": me.g.w.land.spawn.size(), "splits": p.splits.size(), "hexagons": p.cells.size()})
## So long did the day take. The horn has sounded: who comes, by which gate and which way.
static func horn() -> void: if me and me.began: me._horn()
func _horn() -> void:
	var t := Time.get_ticks_msec(); var come := {}; for q: Array in g.queue: var k := "gate %d%s" % [q[2] + 1, " mixed" if q.size() > 6 and q[6] is Array else " round" if q.size() > 6 and q[6] else ""]; come.get_or_add(k, {})[q[1]] = come.get_or_add(k, {}).get(q[1], 0) + 1
	var o := {"seconds": snappedf((t - since) / 1000.0, 0.1), "in_menus": snappedf(idle, 0.1), "turned": turns, "refused": refused, "in_hand": hand.duplicate(), "who": g.count(), "ways": come}; o.merge(stand()); if g.run: var p: Dictionary = g.run.plan(g.day + 1); o.merge({"mood": p.mood, "twist": p.twist, "tough": p.tough})
	thrown = 0; hoard = false
	if g.hud.tagged(): o.tag = true          # a worker and the means for a tower were left, and the horn said so
	put("horn", o); by_day = pace.told(); pace.clear(); since = t; idle = 0.0; passed = {}; speeds = {}; before = {"castle": g.hp, "dealt": {}}; for v in g.towers: before.dealt[v] = g.towers[v].dealt
static func threw() -> void: if me: me.thrown += 1
static func won_hoard() -> void: if me: me.hoard = true
static func through(f: Foe) -> void: if me and not f.has_meta("told"): f.set_meta("told", true); var k: Dictionary = me.passed.get_or_add("gate %d" % (f.from + 1), {}); var n := f.tag if f.tag else f.kind; k[n] = k.get(n, 0) + 1
## The night is over, held or not. To be called before the castle is mended.
static func night(held: bool) -> void: if me and me.began and me.before: me._night(held)
func _night(held: bool) -> void:
	var l := []; for v in g.towers: var t: Tower = g.towers[v]; l.append({"id": t.id, "at": at(v), "level": t.lvl, "damage": roundi(t.dealt - before.dealt.get(v, 0.0))})
	l.sort_custom(func(a, b): return a.damage > b.damage); var secs := {}; for k in speeds: secs[k] = snappedf(speeds[k], 0.1)
	put("night", {"held": held, "castle_before": snappedf(before.castle, 0.1), "castle_after": snappedf(g.hp, 0.1), "slain": g.slain, "of": g.total, "through": passed.duplicate(true), "seconds": snappedf(g.night_t, 0.1), "real_seconds": snappedf((Time.get_ticks_msec() - since) / 1000.0, 0.1), "speeds": secs, "damage": l, "stores": g.res.duplicate(), "alarms": g.alarms, "speed": int(g.began_at), "thrown": thrown, "hoard": hoard}); before = {}; put("ran", ran()); pace.clear()
## One line at the end of each night, or where one was left: how it ran on this machine.
func ran() -> Dictionary:
	var o := pace.told(); var size := DisplayServer.window_get_size(); var k := maxi(pace.n, 1)
	o.merge({"foes": pace.foes, "inner": snappedf(Deck.inner(), 0.01), "inner_least": snappedf(pace.low, 0.01), "card_ms": snappedf(pace.card / k, 0.1), "draw_ms": snappedf(pace.draw / k, 0.1), "chip": RenderingServer.get_video_adapter_name(), "deck": Deck.here(), "light": Deck.light(), "size": [size.x, size.y], "memory_mb": Deck.memory(), "video_mb": int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)) / 1048576, "by_day": by_day}); return o
static func over(won: bool) -> void: if me: say("over", {"won": won, "nights": me.g.day + int(won), "slain": me.g.stats.slain, "gold": me.g.stats.gold, "castle": snappedf(me.g.hp, 0.1)})
## Which state of the game this is: the first letters of the last commit; in a packed game its version.txt; "" where there is neither.
static func version() -> String:
	var at_ := ProjectSettings.globalize_path("res://").path_join("../.git").simplify_path(); if FileAccess.file_exists(at_): at_ = FileAccess.get_file_as_string(at_).trim_prefix("gitdir:").strip_edges()          # a copy beside the main folder
	var head := read(at_.path_join("HEAD")); if head == "": return read(OS.get_executable_path().get_base_dir().path_join("version.txt")).get_slice("\n", 0).strip_edges()          # on the Deck: what tools/build_deck.py wrote beside the program
	if not head.begins_with("ref:"): return head.left(7)
	var ref := head.trim_prefix("ref:").strip_edges(); var up := at_.path_join(read(at_.path_join("commondir"))).simplify_path() if FileAccess.file_exists(at_.path_join("commondir")) else at_; var id := read(up.path_join(ref))
	if id == "": for l in read(up.path_join("packed-refs")).split("\n"): if l.ends_with(" " + ref): id = l
	return ("%s %s" % [id.left(7), ref.get_file()]).strip_edges()
static func read(path: String) -> String: return FileAccess.get_file_as_string(path).strip_edges() if FileAccess.file_exists(path) else ""
## A decree was picked, one of three.
static func decree(id: String, three: Array) -> void: say("decree", {"id": id, "offered": three.duplicate()})
