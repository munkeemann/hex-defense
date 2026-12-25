class_name Records
extends RefCounted
## What outlives a run: how many were begun and won, the most nights that were ever held, and the last ten. Title and end card show the best of it (hud.gd); what was lost is never counted on the screen.
## run.gd tells it of every morning, game.gd and hud.gd of the end.
const SAVE := "user://records.cfg"
const LAST := 10
static var fell := false         ## the run that has just ended held more nights than any before it: for the end card

## Tests and tools start the game with words behind it: they read and write nothing here, unless they name a file of their own (--records=user://records_mine.cfg).
static func file() -> String:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--records="): return a.trim_prefix("--records=")
	return (SAVE if Run.level == "" else SAVE.replace("records", "records_" + Run.level)) if OS.get_cmdline_user_args().is_empty() else ""
## begun, won, best = the most nights held; last = [[seed, nights held, won], ...], the newest at the end; open = that one is still being played; before = the best that was when it began.
## Whoever has no such file yet but a kept run begins with the nights of that run.
static func read() -> Dictionary:
	var o := {"begun": 0, "won": 0, "best": 0, "before": 0, "last": [], "open": false}; if file() == "": return o
	var c := _whole(file() + ".tmp"); if c: Run.in_place(file())          # it is newer than the file: something held on to that when it was written
	else: c = _whole(file())
	if c: for k: String in o: o[k] = c.get_value("runs", k, o[k])
	else:
		var k := Run.kept(); if k.is_empty(): return o
		var w: bool = k.get("won", false); var n: int = k.now.day + int(w); w = w or k.get("endless", false); o = {"begun": 1, "won": int(w), "best": n, "before": 0, "last": [[k.grow.seed, n, w]], "open": not w}
	return o
## What such a file holds, null if it is not there or was cut short: "open" is the last word written into it.
static func _whole(at_: String) -> ConfigFile:
	if not FileAccess.file_exists(at_): return null
	Run.free_to_read(at_); var c := ConfigFile.new(); return c if c.load(at_) == OK and c.has_section_key("runs", "open") else null
## Written beside the old file, read back, and only then put in its place (as Run.keep does it): a full disk never costs what was there.
static func write(o: Dictionary) -> bool:
	var c := ConfigFile.new(); for k: String in o: c.set_value("runs", k, o[k])
	var t := file() + ".tmp"; if c.save(t) == OK and _whole(t): Run.in_place(file()); return true
	DirAccess.remove_absolute(ProjectSettings.globalize_path(t)); return false
## The run with this seed has held so many nights by now. It is told every morning and whenever the run is kept, and writes only what is new. on: the run was won before and goes on without end.
static func held(seed_: int, nights: int, on := false) -> void:
	if file() == "": return
	var o := read(); if _count(o, seed_, nights, on) or not FileAccess.file_exists(file()): write(o)
## The same in o alone; false if it stood there already.
static func _count(o: Dictionary, seed_: int, nights: int, on: bool) -> bool:
	var same: bool = o.last.size() > 0 and o.last[-1][0] == seed_ and o.last[-1][1] <= nights and (o.open or on); if same and o.last[-1][1] == nights: return false
	if not same: o.begun += 1; o.before = o.best; o.last.append([seed_, 0, false]); o.last = o.last.slice(-LAST); o.open = true
	o.last[-1][1] = nights; o.best = maxi(o.best, nights); return true
## It is over: won, lost or given up.
static func ended(seed_: int, nights: int, won: bool, on := false) -> void:
	fell = false; if file() == "": return
	var o := read(); _count(o, seed_, nights, on)          # the nights and the win in one: if only a part of it were written, nobody would ever say again that he has won
	if won and not o.last[-1][2]: o.last[-1][2] = true; o.won += 1
	var more: bool = o.best > o.before; o.before = o.best; o.open = false; fell = write(o) and more
## For the title: "Best 9 nights", "Won 2   Best 14 nights", and nothing as long as no night was held.
static func words() -> String:
	var o := read(); return "" if o.best <= 0 else ("Won %d   " % o.won if o.won > 0 else "") + "Best " + nights(o.best)
static func best_of(l: String) -> int: var was := Run.level; Run.level = l; var n := best(); Run.level = was; return n
static func best() -> int: return read().best
static func nights(n: int) -> String: return "1 night" if n == 1 else "%d nights" % n
