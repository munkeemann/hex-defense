extends Node
## The update button of the title with a made-up update.sh: words, buttons, pad, stopping, what went wrong, the end of the game. tools/updatecheck.sh, no window, a few seconds. (What update.sh itself does: tools/update_rehearsal.sh.)
class Fake extends Updater:          # starts nothing and writes down what it would have started
	var began := []
	var ended := 0
	func start(what: String, _file: String) -> int: began.append(what); return 0x7ffffff0          # nobody's number
	func end() -> void: ended += 1
	func _process(_dt: float) -> void: pass          # the check says itself what the note says
var g: Node3D
var bad := 0
var f: Fake
func _ready() -> void: run.call_deferred()
func ok(yes: bool, what: String) -> void:
	if not yes: bad += 1
	print("ok   " if yes else "FAIL ", what)
func shown() -> String:
	var h: Hud = g.hud; if not is_instance_valid(h.news) or not h.news.is_visible_in_tree(): return ""
	return h.news_l.text + (" | " + h.news_b.text if h.news_b.is_visible_in_tree() else "")
func says(want: String, when: String) -> void: ok(shown() == want, "%s: %s" % [when, shown() if shown() != "" else "(nothing)"])
func frames(n := 3) -> void: for i in n: await get_tree().process_frame
func tap(b: JoyButton) -> void:
	for on in [true, false]: var e := InputEventJoypadButton.new(); e.button_index = b; e.pressed = on; Input.parse_input_event(e); await frames(3)
func run() -> void:
	g = get_parent(); get_window().size = Vector2i(1280, 800); await frames(4)
	ok(Updater.installed() == "" and Updater.me == null, "here, with words behind --, nobody asks GitHub"); says("", "and the title says nothing")
	var dir := ProjectSettings.globalize_path("user://updatecheck_%d" % OS.get_process_id()); DirAccess.make_dir_recursive_absolute(dir + "/.hex-defense-ready")
	f = Fake.new(); f.home = dir + "/HexDefense"; Updater.me = f; get_tree().root.add_child(f); g.hud.title(); await frames()
	ok(f.began == ["--news"], "the title asks once"); says("", "while it asks"); g.hud.title(); ok(f.began.size() == 1, "and not again when it comes back soon")
	f.heard("", false); says("", "no network, or all is up to date"); f.asked = -Updater.HOUR; g.hud.title(); f.heard("new", true); says("", "it has not finished yet"); f.heard("new", false); await frames(); says("New version | Get it", "a newer version")
	inside()
	await tap(JOY_BUTTON_Y); ok(f.began[-1] == "--fetch" and f.state == "getting", "Y gets it"); says("New version: 0% | Stop", "at once"); f.heard("42", true); says("New version: 42% | Stop", "on the way"); var note: String = f.note
	FileAccess.open(note, FileAccess.WRITE).close(); await tap(JOY_BUTTON_Y); ok(not FileAccess.file_exists(note), "Y stops it: its note is gone"); says("New version | Get it", "and it can be had again")
	await tap(JOY_BUTTON_DPAD_RIGHT); ok(g.pad.lit == g.hud.news_b, "the cross finds it too: %s" % g.pad.lit.text); await tap(JOY_BUTTON_A); ok(f.state == "getting", "A presses it")
	for q in [["failed net", "No connection"], ["failed damaged", "Broken download"], ["failed room", "Disk is full"], ["57", "That failed"]]: f.heard(q[0], false); says(q[1] + " | Try again", q[0] if q[0] != "57" else "it ended without a word"); inside(); f.press()
	g.hud.help(); f.heard("80", true); says("", "the help lies over it"); g.hud.resume(); says("New version: 80% | Stop", "and is closed"); g.lead("thane" if g.commander == "marshal" else "marshal"); await frames(); says("New version: 80% | Stop", "another commander leads"); g.lead("thane" if g.commander == "marshal" else "marshal"); await frames()
	f.heard("unpacking", true); says("Almost there", "unpacking"); var again: String = dir + "/.hex-defense-ready/again"
	g.hud.begin(); await frames(); f.heard("ready", false); ok(f.state == "ready" and f.ended == 0 and not FileAccess.file_exists(again), "he plays already: the game does not end under his hands"); ok(not is_instance_valid(g.hud.news) or not g.hud.news.is_visible_in_tree(), "and nothing is said there")
	g.state = g.TITLE; g.hud.title(); await frames(); says("New version ready | Start it", "back at the title"); await tap(JOY_BUTTON_Y); ok(f.ended == 1 and FileAccess.file_exists(again), "Y: the game ends, with the sign for start.sh"); says("One moment", "its last words")
	g.leaving = false; f.state = "new"; f.press(); f.heard("ready", false); ok(f.ended == 2, "who waits at the title is not asked twice: it goes on by itself")
	DirAccess.remove_absolute(again); for d in ["/.hex-defense-ready", ""]: DirAccess.remove_absolute(dir + d)
	print("UPDATECHECK failures: ", bad); get_tree().quit(mini(bad, 1))
## The line lies on the screen, on none of the title's own lines, and its words have room.
func inside() -> void:
	var h: Hud = g.hud; var r := h.news.get_global_rect(); var under: Array = h.window.find_children("*", "Button", true, false).filter(func(b): return b != h.news_b and b.get_global_rect().intersects(r)); var k := h.news_b.get_theme_stylebox("normal").get_minimum_size().x + h.wide_of(h.news_b.text, 20, h.serif)
	ok(Rect2(Vector2.ZERO, h.root.size).encloses(r) and under.is_empty() and r.size.x <= 405 and k <= h.news_b.size.x + 1, "it fits: %s, over nothing else, the button %d of %d" % [r, k, h.news_b.size.x])
