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
	return SAVE if OS.get_cmdline_user_args().is_empty() else ""
## begun, won, best = the most nights held; last = [[seed, nights held, won], ...], the newest at the end; open = that one is still being played; before = the best that was when it began.
## Whoever has no such file yet but a kept run begins with the nights of that run.
static func read() -> Dictionary:
	var o := {"begun": 0, "won": 0, "best": 0, "before": 0, "last": [], "open": false}; if file() == "": return o
	var c := ConfigFile.new(); var at_ := file(); if not FileAccess.file_exists(at_): at_ += ".tmp"          # it could not be put in its place (Run.in_place)
	if c.load(at_) == OK: for k: String in o: o[k] = c.get_value("runs", k, o[k])
	elif not FileAccess.file_exists(at_):
		var k := Run.kept(); if k.is_empty(): return o
		var w: bool = k.get("won", false); var n: int = k.now.day + int(w); w = w or k.get("endless", false); o = {"begun": 1, "won": int(w), "best": n, "before": 0, "last": [[k.grow.seed, n, w]], "open": not w}
	return o
static func write(o: Dictionary) -> void:
	var c := ConfigFile.new(); for k: String in o: c.set_value("runs", k, o[k])
	if c.save(file() + ".tmp") == OK: Run.in_place(file())
## The run with this seed has held so many nights by now. It is told every morning and whenever the run is kept, and writes only what is new. on: the run was won before and goes on without end.
static func held(seed_: int, nights: int, on := false) -> void:
	if file() == "": return
	var o := read(); var same: bool = o.last.size() > 0 and o.last[-1][0] == seed_ and o.last[-1][1] <= nights and (o.open or on)
	if same and o.last[-1][1] == nights and FileAccess.file_exists(file()): return
	if not same: o.begun += 1; o.before = o.best; o.last.append([seed_, 0, false]); o.last = o.last.slice(-LAST); o.open = true
	o.last[-1][1] = nights; o.best = maxi(o.best, nights); write(o)
## It is over: won, lost or given up.
static func ended(seed_: int, nights: int, won: bool, on := false) -> void:
	fell = false; if file() == "": return
	held(seed_, nights, on); var o := read(); if o.last.is_empty(): return          # nothing can be written there
	if won and not o.last[-1][2]: o.last[-1][2] = true; o.won += 1
	fell = o.best > o.before; o.before = o.best; o.open = false; write(o)
## For the title: "Best 9 nights", "Won 2   Best 14 nights", and nothing as long as no night was held.
static func words() -> String:
	var o := read(); return "" if o.best <= 0 else ("Won %d   " % o.won if o.won > 0 else "") + "Best " + nights(o.best)
static func best() -> int: return read().best
static func nights(n: int) -> String: return "1 night" if n == 1 else "%d nights" % n
