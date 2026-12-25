class_name Updater
extends Node
## A newer version, from inside the game: the title says so, one button gets it while the game runs, then the game ends and deck/start.sh starts it again as the new one. Only on a Deck where it was installed with deck/update.sh; everywhere else nothing of this exists.
## All the real work is done by update.sh, which also serves the update in Desktop Mode: asking GitHub, getting, checking, laying ready. It writes how far it is into a small file (note), this here reads it. Nobody is told anything about the player: two files are fetched, that is all.
signal changed                   ## there is something else to say
const HOUR := 3600000
static var me: Updater
var home := ""                   ## the folder of the installed game
var state := ""                  ## "" = nothing to say, asking, new, getting, unpacking, ready, leaving, failed
var percent := 0
var why := ""                    ## failed: net, damaged, room
var hud: Hud                      ## the title that shows it
var note := ""                   ## the file update.sh writes into; taken away, it stops
var pid := -1
var asked := -HOUR               ## when GitHub was asked last
var pressed := false             ## the button was pressed on this title: when all is ready it goes on by itself
var tick := 0.0

## The folder this game was installed into by update.sh, "" if it was not: the editor, a test, a picture, Windows.
static func installed() -> String:
	if OS.get_name() != "Linux" or OS.has_feature("editor") or not OS.get_cmdline_user_args().is_empty(): return ""
	var f := OS.get_executable_path().get_base_dir(); return f if FileAccess.file_exists(f.path_join("build.txt")) and FileAccess.file_exists(f.path_join("update.sh")) else ""
## The title is there: asks once, and again if the Deck has slept with the game open for more than an hour.
static func at_title(h: Hud) -> void:
	if not me:
		var f := installed(); if f == "": return
		me = Updater.new(); me.home = f; me.name = "Updater"; me.process_mode = Node.PROCESS_MODE_ALWAYS; h.get_tree().root.add_child.call_deferred(me)
		for old in DirAccess.get_files_at("user://"): if old.begins_with("update_") and old.ends_with(".txt"): DirAccess.remove_absolute("user://" + old)
	me.hud = h; if not me.changed.is_connected(h.tell_news): me.changed.connect(h.tell_news)
	me.pressed = me.pressed and me.state in ["getting", "unpacking"]
	if me.state in ["", "new", "failed"] and Time.get_ticks_msec() - me.asked > HOUR: me.asked = Time.get_ticks_msec(); me.state = "asking"; me.run("--news")
## What the title shows: [the words, the button], [] = nothing.
func words() -> Array:
	match state:
		"new": return ["New version", "Get it"]
		"getting": return ["New version: %d%%" % percent, "Stop"]
		"unpacking": return ["Almost there", ""]
		"ready": return ["New version ready", "Start it"]
		"leaving": return ["One moment", ""]
		"failed": return [{"net": "No connection", "damaged": "Broken download", "room": "Disk is full"}.get(why, "That failed"), "Try again"]
	return []
func press() -> void:
	match state:
		"new", "failed": state = "getting"; percent = 0; why = ""; pressed = true; run("--fetch")
		"getting": stop(); state = "new"; pressed = false
		"ready": leave()
	changed.emit()
func run(what: String) -> void:
	stop(); note = "user://update_%d.txt" % Time.get_ticks_usec(); pid = start(what, ProjectSettings.globalize_path(note))
	if pid <= 0: heard("", false)
## update.sh beside the game, gently and without the libraries Steam lends to games (the system's curl wants its own). -1 if it did not start.
func start(what: String, file: String) -> int: return OS.create_process("/usr/bin/env", ["-u", "LD_LIBRARY_PATH", "-u", "LD_PRELOAD", "HEX_DEFENSE_DIR=" + home, "nice", "-n", "10", "bash", home.path_join("update.sh"), what, file])
func stop() -> void:
	if note != "": DirAccess.remove_absolute(note)
	note = ""; pid = -1
func _exit_tree() -> void: stop(); if me == self: me = null
func _process(dt: float) -> void:
	tick += dt; if tick < 0.2 or note == "": return
	tick = 0.0; var on := OS.is_process_running(pid); var lines := FileAccess.get_file_as_string(note).split("\n", false)          # first whether it runs, then what it wrote: so its last word is never missed
	heard(lines[-1] if lines else "", on)
## Its newest word, and whether it still runs.
func heard(l: String, on: bool) -> void:
	var done := not on or l == "ready" or l.begins_with("failed"); if done: stop()
	if state == "asking":
		if not done: return
		state = l if l in ["new", "ready"] else ""
	elif l == "ready": state = "ready"
	elif done: state = "failed"; why = l.get_slice(" ", 1) if l.begins_with("failed ") else ""
	elif l == "unpacking": state = "unpacking"
	elif l.is_valid_int(): state = "getting"; percent = clampi(int(l), 0, 100)
	if state == "ready" and pressed: leave()
	changed.emit()
## The game ends, start.sh sees the sign, puts the new version in place and starts it. Only from the title: a valley is kept there already.
func leave() -> void:
	if not is_instance_valid(hud) or hud.g.state != hud.g.TITLE or hud.g.leaving: pressed = false; return
	var f := FileAccess.open(home.get_base_dir().path_join(".hex-defense-ready/again"), FileAccess.WRITE); if not f: state = "failed"; why = "room"; return
	f.close(); state = "leaving"; hud.g.leaving = true; end()          # leaving: no button of the title begins anything any more
func end() -> void:
	for i in 3: await get_tree().process_frame          # its last picture says "One moment"
	while Growth.reading(): await get_tree().process_frame          # pressed right after the start: Game.leave says why
	Run.hush(); get_tree().quit()
