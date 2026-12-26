extends SceneTree
## tools/soundtest.sh: what the player can hear, without hearing it. The two volumes, the file they are kept in, a file for every sound the scripts ask for, the deaths, the notes, the quiet after the horn, the choice of the theme, the seams of its loops, the voices of the enemies and who of them is heard in a crowd (a minute and a half).
##   --fight=11 --into=<file>: a real night of day 11 at 3x, and every sound of it with its time, name, volume and pitch: tools/sounds.py --fight and tools/make_sfx.py --night lay them over each other
##   --cost=11 [--foes=130] [--deck]: what the sounds cost the scripts of such a night (--mute: the same without any)
##   --trace=11 [--mute] (start it with --fixed-fps 60): the night of day 11 line for line (stepcost.gd, trace), and everything sounds in it: it must go as the silent one does
var bad := 0
var heard := []
func ok(c: bool, what: String) -> void: bad += int(not c); print("ok   " if c else "FAIL ", what)
func wait(s: float) -> void: var t := Time.get_ticks_msec(); while Time.get_ticks_msec() - t < s * 1000.0: await process_frame          # by the clock: the first frames count for more than they take
func _init() -> void: run.call_deferred()
func run() -> void:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--fight="): await fight(int(a.get_slice("=", 1))); quit(); return
	for a in OS.get_cmdline_user_args(): if a.begins_with("--cost=") or a.begins_with("--trace="): await fight(int(a.get_slice("=", 1)), a.get_slice("=", 0)); quit(); return
	var s := Sfx.new(); root.add_child(s); s.played.connect(func(n: String, db: float, pitch: float): heard.append([Time.get_ticks_msec(), n, db, pitch])); await process_frame
	volumes(s); files(); await deaths(s); mouths(); await crowd(s); blows(s); await melodies(s); await hush(s); await themes(s); seams()
	print("SOUND failures: ", bad); quit(mini(bad, 1))
func bus(n: String) -> String: var i := AudioServer.get_bus_index(n); return "%s: bus %d, %s, %.0f dB, sends to %s" % [n, i, "muted" if AudioServer.is_bus_mute(i) else "open", AudioServer.get_bus_volume_db(i), AudioServer.get_bus_send(i)]
func volumes(s: Sfx) -> void:
	ok(Sfx.steps == {"Music": 3, "Sound": 4} and is_equal_approx(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Music")), -6.0) and is_equal_approx(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Sound")), 0.0), "as a new player finds it: %s, %s" % [s.says("Music"), s.says("Sound")])
	ok(s.pool.all(func(p): return p.bus == &"Sound") and s.hum.bus == &"Sound" and s.tread.bus == &"Sound" and s.day.bus == &"Music" and s.night.bus == &"Music", "the tracks go over Music, everything else over Sound")
	s.set_step("Sound", 0); ok(AudioServer.is_bus_mute(AudioServer.get_bus_index("Sound")), "Sound 0. " + bus("Sound")); s.set_step("Music", 2); ok(is_equal_approx(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Music")), -12.0) and not AudioServer.is_bus_mute(AudioServer.get_bus_index("Music")), "Music 2. " + bus("Music"))
	var seen := []; for i in 6: s.louder("Sound"); seen.append(s.says("Sound"))
	ok(seen == ["Sound: 1", "Sound: 2", "Sound: 3", "Sound: 4", "Sound: off", "Sound: 1"], "the button goes round: %s" % [seen])
	var stamp := FileAccess.get_modified_time(Sfx.CFG) if FileAccess.file_exists(Sfx.CFG) else 0; s.keep(); s.louder("Music"); ok((FileAccess.get_modified_time(Sfx.CFG) if FileAccess.file_exists(Sfx.CFG) else 0) == stamp, "started with words behind -- it writes no sound.cfg")
	var mine := "user://sound_check_%d.cfg" % OS.get_process_id(); s.set_step("Music", 1); s.set_step("Sound", 2); s.keep(mine); s.set_step("Music", 4); s.set_step("Sound", 0); s.recall(mine); ok(Sfx.steps == {"Music": 1, "Sound": 2}, "kept and read again: %s" % [Sfx.steps])
	var c := ConfigFile.new(); c.set_value("sound", "music", 99); c.save(mine); s.recall(mine); ok(Sfx.steps == {"Music": 4, "Sound": 2}, "a file with nonsense does no harm: %s" % [Sfx.steps]); DirAccess.remove_absolute(mine)
	s.set_step("Music", 3); s.set_step("Sound", 4)
## Every name that a script plays has a file that is imported, and nothing lies there that nobody plays.
func files() -> void:
	var names := {"ray": "sfx.gd", "march": "sfx.gd"}; for kind: String in Voices.KIN: for what: String in Voices.MOMENTS: names[Voices.kind_name(kind, what)] = "voices.gd"
	for who: String in Voices.KINGS: for what: String in Voices.MOMENTS: names[Voices.of(Voices.KINGS[who][0], what)] = "voices.gd"
	for m: String in ["flesh", "iron", "bone", "wood", "water"]: names["hit_" + m] = "voices.gd"
	names.erase(""); var call_ := RegEx.create_from_string("(?:sfx\\.play|\\btear(?:\\.bind)?)\\(([^\\n]*?), -?[0-9.]"); var word := RegEx.create_from_string("\"([a-z_0-9]+)\"")
	for f in DirAccess.get_files_at("res://scripts"): if f.ends_with(".gd"): for m in call_.search_all(FileAccess.get_file_as_string("res://scripts/" + f)): for w in word.search_all(m.get_string(1).get_slice(")", 0) if m.get_string(1).begins_with("\"") else m.get_string(1)): names[w.get_string(1)] = f
	for n: String in Sfx.MANY: names.erase(n); for k in Sfx.MANY[n]: names[n + str(k + 1)] = "sfx.gd"
	var without := names.keys().filter(func(n): return not ResourceLoader.exists("res://assets/audio/%s.wav" % n) or not Sfx.sound(n) is AudioStreamWAV); ok(names.size() > 25 and without.is_empty(), "%d sounds are asked for, without a file: %s" % [names.size(), without])
	var there := Array(DirAccess.get_files_at("res://assets/audio")).filter(func(f): return f.ends_with(".wav")).map(func(f): return f.get_basename()); print("     nobody plays: ", there.filter(func(n): return not names.has(n)))
	ok(Sfx.MANY.keys().all(func(n): return not "%s%d" % [n, Sfx.MANY[n] + 1] in there), "and none has one more than the game knows of")
	ok(there.all(func(n): return FileAccess.file_exists("res://assets/audio/%s.wav.import" % n)), "every file is imported"); var end := FileAccess.get_file_as_string("res://scripts/game.gd"); ok("play(\"victory\" if won" in end and not "\"chest\" if won" in end, "a won valley has a fanfare of its own")
func deaths(s: Sfx) -> void:
	heard.clear(); var l := []; for i in 24: s.play("die", -13.0); l.append(s.was.die); s.play("die", -13.0); await wait(0.06)
	ok(heard.size() == 24 and heard.all(func(x): return x[1].begins_with("die")), "24 deaths and 24 more in the same moment: %d are heard" % heard.size()); ok(range(1, l.size()).all(func(i): return l[i] != l[i - 1]) and [1, 2, 3].all(func(k): return k in l), "never the same twice running: %s" % [l])
	heard.clear(); for p in s.pool: p.stream = s.sound("defeat"); p.play()
	s.pool[5].volume_db = -30.0; s.play("die", -13.0); ok(heard.size() == 1 and heard[0][1] == "", "no room for it: it is left out"); s.play("boom", -3.0); ok(heard.size() == 2 and heard[1][1] == "boom" and s.pool[5].stream == Sfx.sound("boom") and s.pool[5].playing, "the great ones take the place of the quietest"); for p in s.pool: p.stop()
## Every kind has a voice for each moment, or is meant to be silent then.
func mouths() -> void:
	var mute := []; for kind: String in Data.FOES: for what: String in Voices.MOMENTS: if Voices.kind_name(kind, what) == "" and not what in Voices.SILENT.get(kind, []): mute.append(kind + " " + what)
	ok(mute.is_empty(), "%d kinds, %d moments: silent without meaning to be: %s; and meant to be: %s" % [Data.FOES.size(), Voices.MOMENTS.size(), mute, Voices.SILENT])
	var own := {}; for kind: String in Data.FOES: own.get_or_add(Voices.kind_name(kind, "die"), []).append(kind)
	ok(own.size() >= 11, "%d different deaths: %s" % [own.size(), own])
## What Voices asks of the game, and nothing else of it.
class Field extends Node3D:
	var quiet := false; var sfx: Sfx; var night_t := 1.0; var look := Vector3.ZERO; var zoom := 38.0; var foes: Array = []
	func add(kind: String, at: Vector3) -> Foe:
		var f := Foe.new(); f.kind = kind; f.d = Data.FOES[kind]; f.size = f.d.size; f.at = at; f.bear(f.d.get("traits", [])); f.hidden = false; f.casts = f.d.has("heals") or f.d.has("raises"); f.full = 100.0; f.hp = 100.0; foes.append(f); return f
	func away_with(l: Array) -> void: for f: Foe in l: foes.erase(f); f.free()
func lasts(n: String, pitch: float) -> float: return Sfx.sound(n).get_length() * 1000.0 / pitch
func is_voice(n: String) -> bool: return n != "" and Voices.KIN.values().any(func(k): return n.begins_with(k[0] + "_")) or ["sneak_", "shaman_", "river_"].any(func(k): return n.begins_with(k))
## A hundred and thirty of them at three times the pace: more falls, wounds and mutters than there is room for, forty shots a second, the horn, the alarm and a king into the middle of it.
func crowd(s: Sfx) -> void:
	for p in s.pool: p.stop()
	await wait(0.3)          # the 24 fanfares in one moment, from deaths(), must have left the mixer: its peak is measured here
	var g := Field.new(); g.sfx = s; root.add_child(g); var dice := RandomNumberGenerator.new(); dice.seed = 4; var kinds := Data.FOES.keys(); Voices.night(); s.last.clear(); heard.clear()
	for i in 130: g.add(kinds[i % kinds.size()] if i % 3 == 0 else ["goblin", "orc", "goblin", "wolf_rider"][i % 4], Vector3(dice.randf_range(-22, 22), 0, dice.randf_range(-16, 16)))
	var t0 := Time.get_ticks_msec(); var most := 0; var all_ := 0; var loud := -99.0; var owed := {"die": 0.0, "hurt": 0.0, "strike": 0.0, "taunt": 0.0, "shot": 0.0}; var often := {"die": 14.0, "hurt": 12.0, "strike": 5.0, "taunt": 30.0, "shot": 40.0}; var was := t0; var asked := {}; var kept := true; var calls := [[2000, "horn", -3.0, 1.0], [5000, "horn", -6.0, 1.5], [8000, "boss", -6.0, 1.0], [10500, "horn", -6.0, 1.5]]; var ours := []; var chat := []
	while Time.get_ticks_msec() - t0 < 12000:
		await process_frame; var now := Time.get_ticks_msec(); var dt := (now - was) / 1000.0; was = now; g.night_t += dt * 3.0; Voices.step(g)
		for what: String in owed:
			owed[what] += often[what] * dt
			while owed[what] >= 1.0:
				owed[what] -= 1.0; var f: Foe = g.foes[dice.randi() % g.foes.size()]
				if what == "shot": s.play(["arrow", "siege_bolt", "crash_earth", "frost_wave", "quarrels"][dice.randi() % 5], [-14.0, -9.5, -11.0, -19.0, -13.0][dice.randi() % 5]); Voices.struck(g, f, -18.5)
				else: asked[what] = asked.get(what, 0) + 1; Voices.say(g, f, what)
		if Voices.last.has("taunt") and not Voices.last.taunt in chat: chat.append(Voices.last.taunt)          # not by the names of the files: a skeleton who is hurt borrows the rattle he mutters with
		if calls and now - t0 >= calls[0][0]:
			var c: Array = calls.pop_front(); s.play(c[1], c[2], c[3]); var p: Array = s.pool.filter(func(q): return q.playing and q.stream == Sfx.sound(c[1])); if p.is_empty(): kept = false
			else: ours.append([p[0], now + lasts(c[1], c[3]) * 0.9, c[1]])
		for o: Array in ours.duplicate():
			if now >= o[1]: ours.erase(o)
			elif not o[0].playing or o[0].stream != Sfx.sound(o[2]): kept = false; ours.erase(o)
		most = maxi(most, range(s.pool.size()).filter(func(i): return s.worth[i] > 0.0 and s.pool[i].playing).size()); all_ = maxi(all_, s.pool.filter(func(p): return p.playing).size()); loud = maxf(loud, peak("Sound"))
	var said := heard.filter(func(x): return is_voice(x[1])); var many := {}; for x in said: var w: String = x[1].get_slice("_", 1).rstrip("0123456789"); many[w] = many.get(w, 0) + 1
	var gap := range(1, chat.size()).map(func(i): return chat[i] - chat[i - 1])
	ok(most <= Sfx.MOUTHS and most > 3 and all_ <= Sfx.MOUTHS + Sfx.BLOWS + 1, "130 enemies at 3x, twelve seconds: at the most %d voices at once, %d sounds in all; asked for %s, heard %s" % [most, all_, asked, many])
	ok(not gap.is_empty() and gap.min() >= 600, "%d of them mutter, at least %s ms between two" % [chat.size(), gap.min() if gap else "-"]); ok(kept and heard.filter(func(x): return x[1] in ["horn", "boss"]).size() == 4, "the horn, the alarm twice and a king in the middle of it: all four begin and sound to their end")
	ok(loud < 0.0, "what the mixer gives out at its loudest: %.1f dB" % loud); ok(s.tread.playing and s.tread.volume_db > -30.0, "their tread: %.0f dB" % s.tread.volume_db)
	var near: Array = said.map(func(x): return x[2]); ok(near.max() <= -5.0, "none of them louder than %.1f dB, the horn has -3" % near.max())
	# who matters more takes the place of who matters less, never the other way
	for p in s.pool: p.stop()
	Voices.night(); s.hush_till = 0; var small := []; for i in 40: small.append(g.add(["goblin", "spiderling", "skeleton", "harpy", "newtling", "sneak", "orc"][i % 7], Vector3(15, 0, 8)))
	for i in 40: Voices.last.clear(); Voices.say(g, small[i], "die")
	var full := range(s.pool.size()).filter(func(i): return s.worth[i] > 0.0 and s.pool[i].playing).size(); heard.clear(); Voices.last.clear(); var troll := g.add("troll", Vector3.ZERO); Voices.say(g, troll, "die"); ok(full == Sfx.MOUTHS and heard.any(func(x): return x[1].begins_with("troll_die")), "%d small ones speak, a troll falls in the middle of the picture: he is heard" % full)
	for i in s.pool.size(): if s.worth[i] > 0.0: s.worth[i] = 9.0
	heard.clear(); Voices.last.clear(); Voices.say(g, small[0], "hurt"); ok(heard.is_empty(), "and a goblin does not push him aside")
	for p in s.pool: p.stop()
	Voices.night(); heard.clear(); var out := g.add("goblin", Vector3(70, 0, 0)); Voices.say(g, out, "taunt"); ok(heard.is_empty(), "who mutters far outside the picture is not heard"); var here_ := g.add("goblin", Vector3.ZERO); var edge := g.add("goblin", Vector3(23, 0, 0)); var l := []
	for f: Foe in [here_, edge]:
		var sum := 0.0
		for i in 12: Voices.last.clear(); Voices.spoke.clear(); heard.clear(); s.pool.map(func(p): p.stop()); Voices.say(g, f, "die"); sum += heard[-1][2] / 12.0 if heard else -99.0
		l.append(sum)
	ok(l[0] - l[1] > 3.0, "the same death in the middle %.1f dB, at the edge of the picture %.1f" % l)
	# hidden, and the first of a kind
	Voices.night(); heard.clear(); here_.hidden = true; for what in ["taunt", "hurt", "strike"]: Voices.say(g, here_, what)
	ok(heard.is_empty(), "nobody hears where a hidden one is"); here_.hidden = false; for i in 13: Voices.last.clear(); Voices.say(g, here_, "enter")
	ok(heard.size() == 2, "thirteen goblins come: the first and the thirteenth are heard (%d)" % heard.size()); Voices.night(); s.hush_till = 0; heard.clear(); s.play("horn", -3.0); Voices.say(g, troll, "enter"); var at_once := heard.size(); await wait(1.0); Voices.step(g); var still_ := heard.size(); await wait(0.6); Voices.step(g); ok(at_once == 1 and still_ == 1 and heard.any(func(x): return x[1].begins_with("troll_enter")), "a troll who comes with the horn waits until it has spoken")
	for p in s.pool: p.stop()
	Voices.step(g); g.away_with(g.foes.duplicate()); await wait(4.0); ok(not s.tread.playing, "they are gone: the tread fades out"); g.queue_free(); Voices.night(); s.last.clear(); heard.clear()
## What is struck decides how it sounds.
func blows(s: Sfx) -> void:
	var g := Field.new(); g.sfx = s; root.add_child(g); var got := {}
	for kind: String in Data.FOES: var f := g.add(kind, Vector3.ZERO); f.wet = "water" in f.traits; got.get_or_add(Voices.stuff(f), []).append(kind)
	ok(["flesh", "iron", "bone", "wood", "water"].all(func(m): return got.has(m)), "what a shot strikes: %s" % got); var iron: Foe = g.foes.filter(func(f): return f.kind == "ironclad")[0]; iron.bare_for = 2.0; ok(Voices.stuff(iron) == "flesh", "an ironclad whose plates are off is flesh"); g.away_with(g.foes.duplicate()); g.queue_free(); s.last.clear(); heard.clear()
func melodies(s: Sfx) -> void:
	heard.clear(); for q in [1.0, 1.5, 1.2]: s.play("horn", -3.0, q); await wait(0.06)
	ok(range(3).all(func(i): return is_equal_approx(heard[i][3], [1.0, 1.4983, 1.1225][i])), "the horn keeps to the notes of the music: %s" % [heard.map(func(x): return snappedf(x[3], 0.001))])
	heard.clear(); s.play("victory", -4.0); await wait(0.1); s.play("horn", -8.0, 1.2); ok(heard.map(func(x): return x[1]) == ["victory"], "no horn into the fanfare"); for p in s.pool: p.stop()
	s.last.clear()
## The day fades, the horn is alone, the night begins. The same whether time runs three times as fast or nearly stands.
func peak(b: String) -> float: return AudioServer.get_bus_peak_volume_left_db(AudioServer.get_bus_index(b), 0)          # what the mixer really gives out
func hush(s: Sfx) -> void:
	s.music(0.0); await wait(5.0); var before := peak("Music"); s.play("horn", -3.0); s.music(1.0); await wait(1.4); var alone := [peak("Music"), peak("Sound")]; await wait(3.5); ok(before > -50.0 and alone[0] < -65.0 and alone[1] > -25.0 and peak("Music") > -50.0, "what the mixer gives out: the day's track %.0f dB; 1.4 s after the horn the music %.0f, the horn %.0f; then the night's track %.0f" % [before, alone[0], alone[1], peak("Music")])
	s.set_step("Sound", 0); s.play("defeat", -4.0); await wait(0.6); var off := peak("Sound"); s.set_step("Sound", 4); await wait(0.3); ok(off < -65.0 and peak("Sound") > -40.0, "Sound off: %.0f dB comes out, at 4 again %.0f" % [off, peak("Sound")]); for p in s.pool: p.stop()
	for speed: float in [1.0, 3.0, 0.35]:
		Engine.time_scale = speed; s.music(0.0); await wait(2.8); ok(s.day.playing and absf(s.day.volume_db - Sfx.LOUD) < 0.1 and not s.night.playing, "time at %s: by day the day's track %.0f dB, the other waits" % [speed, s.day.volume_db])
		s.music(1.0); await wait(1.15); var low := s.day.volume_db; await wait(1.15); var still_ := not s.night.playing; await wait(0.6); var up := s.night.playing; await wait(1.5); ok(low < -55.0 and still_ and up and absf(s.night.volume_db - Sfx.LOUD) < 0.1 and not s.day.playing, "     the horn: after 1.15 s the day is at %.0f dB, at 2.3 s silence: %s, at 2.9 s the night plays: %s, then %.0f dB" % [low, still_, up, s.night.volume_db])
	Engine.time_scale = 1.0; s.music(0.0); await wait(0.3); s.music(1.0); await wait(1.3); ok(s.day.volume_db < -55.0 and s.night.volume_db < -55.0, "a horn in the first moment of the day: the last night still fading %.0f dB, the day %.0f dB" % [s.night.volume_db, s.day.volume_db]); await wait(3.2); ok(s.night.playing and absf(s.night.volume_db - Sfx.LOUD) < 0.1 and not s.day.playing, "     then the night's track %.0f dB" % s.night.volume_db)
	s.music(0.0); s.music(1.0); s.music(0.0); await wait(2.8); ok(s.day.playing and absf(s.day.volume_db - Sfx.LOUD) < 0.1 and not s.night.playing, "to and fro in one moment: the last word counts"); Engine.time_scale = 1.0
## The choice of the theme: its name, its file, and that one theme and only one sounds after every switch, also in the middle of another change and while the menu holds the time.
func sounding(s: Sfx) -> Array: return [s.day, s.night, s.spare].filter(func(p): return p.playing and not p.stream_paused).map(func(p): return p.stream.resource_path.get_file())
func one(s: Sfx, dark: int, what: String) -> void: var p := s.night if dark else s.day; ok(sounding(s) == [Sfx.THEMES[Sfx.theme][1 + dark]] and absf(p.volume_db - Sfx.LOUD) < 0.1 and peak("Music") > -50.0, "%s: %s at %.0f dB, out come %.0f" % [what, sounding(s), p.volume_db, peak("Music")])
func themes(s: Sfx) -> void:
	ok(Sfx.theme == "wheel" and s.theme_says() == "Theme: Mill Wheel", "a new player hears: %s" % s.theme_says()); var seen := []; for i in 3: s.next_theme(); seen.append(s.theme_says())
	ok(seen == ["Theme: Cloister", "Theme: Old", "Theme: Mill Wheel"], "the button goes round: %s" % [seen]); var mine := "user://theme_check_%d.cfg" % OS.get_process_id(); s.set_theme("cloister"); s.keep(mine); s.set_theme("wheel"); s.recall(mine); ok(Sfx.theme == "cloister", "kept and read again: %s" % Sfx.theme)
	for x in ["warcamp", 7, null, ["wheel"]]:
		var c := ConfigFile.new(); c.set_value("sound", "music", 3); if x != null: c.set_value("sound", "theme", x)
		c.save(mine); s.recall(mine); ok(Sfx.theme == "cloister", "a file that says %s changes nothing: %s" % [x, Sfx.theme])
	DirAccess.remove_absolute(mine); s.set_theme("wheel"); s.music(0.0); await wait(2.8); one(s, 0, "by day")
	s.set_theme("cloister"); await wait(0.4); var both := sounding(s).size(); await wait(0.7); ok(both == 2, "they change over"); one(s, 0, "switched by day")
	s.music(1.0); await wait(4.6); one(s, 1, "its own night"); s.set_theme("wheel"); await wait(1.1); one(s, 1, "switched by night"); s.music(0.0); await wait(2.8); one(s, 0, "and its own day")
	Engine.time_scale = 0.001; s.set_theme("cloister"); await wait(1.1); one(s, 0, "switched while the menu holds the time"); Engine.time_scale = 1.0
	for dark in 2:
		s.music(dark); await wait(4.6); for i in 11: s.next_theme(); await wait(0.03 * (i % 4))
		await wait(1.1); one(s, dark, "eleven presses, by %s" % ["day", "night"][dark])
	s.set_theme("wheel"); s.music(0.0); await wait(0.5); s.set_theme("cloister"); await wait(1.1); one(s, 0, "switched while the sun comes up"); s.set_theme("wheel"); s.music(1.0); await wait(1.2); ok(sounding(s).size() < 2 and s.day.volume_db < -55.0 and not s.spare.playing, "switched, and the horn in the same moment: silence after it, too"); await wait(3.4); one(s, 1, "     then")
	s.music(0.0); await wait(2.8); s.music(1.0); await wait(1.4); s.set_theme("cloister"); var still_ := peak("Music"); await wait(0.6); still_ = maxf(still_, peak("Music")); ok(still_ < -50.0 and not s.night.playing, "switched in the silence after the horn: it stays silent, %.0f dB" % still_); await wait(2.6); one(s, 1, "     then the new one")
	s.set_theme("wheel"); await wait(0.2); s.play("victory", -4.0); await wait(2.8); one(s, 0, "switched, and the fanfare in the same moment"); for p in s.pool: p.stop()
	s.day.stop(); s.night.stop(); s.set_theme("cloister"); ok(sounding(s).is_empty(), "where no music plays a switch starts none"); s.set_theme("wheel")
## What the engine itself plays where a loop begins again: no gap, no step that the music does not make anywhere else, and nothing twice: the second round stands exactly one length after the first (a file plays on a little behind its end, loop_offset skips as much).
func seams() -> void:
	for id in ["wheel", "cloister"]: for f: String in Sfx.THEMES[id].slice(1):
		var st: AudioStream = load("res://assets/audio/" + f); var p := st.instantiate_playback(); var rate := AudioServer.get_mix_rate(); var n := int(rate * 0.5); p.start(st.get_length() - 0.5); var x := p.mix_audio(1.0, n * 2); var q := st.instantiate_playback(); q.start(0.0); var y := q.mix_audio(1.0, n); var steps_ := range(1, x.size()).map(func(i): return (x[i] - x[i - 1]).length()); var at := range(n - 600, n + 600).map(func(i): return steps_[i])
		var level := func(a: int, b: int) -> float: return linear_to_db(sqrt(range(a, b).reduce(func(z, i): return z + x[i].length_squared(), 0.0) / (b - a)))
		var off := func(d: int) -> float: return range(5000, 6000).reduce(func(z, i): return z + (x[n + d + i] - y[i]).length_squared(), 0.0)
		var late: int = range(-60, 61).reduce(func(a, d): return d if off.call(d) < off.call(a) else a, 0); ok(absi(late) < 4 and off.call(late) < 0.01, "%s: the second round begins %d samples beside its place" % [f, late])
		ok(p.get_loop_count() == 1 and at.max() < 0.5 * maxf(steps_.max(), 0.3) and minf(level.call(n - 1500, n), level.call(n, n + 1500)) > -34.0, "%s, %.2f s: round it goes, the largest step there %.3f (the second around it %.3f), %.0f dB before, %.0f after" % [f, st.get_length(), at.max(), steps_.max(), level.call(n - 1500, n), level.call(n, n + 1500)])
## A night as it is played, with everything that is heard.
func fight(n: int, what := "") -> void:
	change_scene_to_file("res://scenes/main.tscn"); while not current_scene or not current_scene.is_node_ready(): await process_frame
	var w := Night.new(); w.g = current_scene; current_scene.add_child(w)
	match what:
		"--cost": await w.price(n)
		"--trace": await w.same(n)
		_: await w.night(n)
class Night extends "res://scripts/stepcost.gd":
	func night(n: int) -> void:
		await sleep(4.0); var files_ := Array(DirAccess.get_files_at("res://assets/audio")).filter(func(f): return f.ends_with(".wav")); var cold := files_.filter(func(f): return not Sfx._sounds.has(f.get_basename())); print("ok   " if cold.is_empty() else "FAIL ", "FIGHT warm: %d of %d sounds are loaded behind the title %s" % [files_.size() - cold.size(), files_.size(), cold])
		bot = load("res://scripts/bot.gd").new(); bot.g = g; bot.rng.seed = 3; bot._sees.clear(); var s: Sfx = g.sfx; s.quiet = false; Engine.max_fps = 60
		if arg("towers", ""): await arm(n, int(arg("towers", ""))); g.quiet = false
		else: await day(n, false)
		g.res = {"gold": 0, "wood": 0, "stone": 0, "mana": 0}; await sleep(3.0); g.speed = float(arg("speed", "3")); var l := []; var t0 := Time.get_ticks_msec(); s.played.connect(func(k, db, pitch): l.append([Time.get_ticks_msec() - t0, k, snappedf(db, 0.01), snappedf(pitch, 0.001), snappedf(s.hum.volume_db, 0.1) if s.hum.playing else -99.0]))
		g.start_night(); var most := 0; var frames_ := 0; var mouths_ := 0; var crowd_ := []
		while g.state in [g.DUSK, g.NIGHT] and Time.get_ticks_msec() - t0 < int(arg("secs", "80")) * 1000:
			await get_tree().process_frame; frames_ += 1; most = maxi(most, g.foes.size()); g.hp = maxf(g.hp, 60.0); mouths_ = maxi(mouths_, range(s.pool.size()).filter(func(i): return s.worth[i] > 0.0 and s.pool[i].playing).size())
			if frames_ % 180 == 40 and not "--home" in OS.get_cmdline_user_args(): var b: Array = g.bands(); b.sort_custom(func(x, y): return x[1] > y[1]); if b: g.fly_to(b[0][0].position)          # whoever plays looks at the largest group of them
			if frames_ % 12 == 0: crowd_.append([Time.get_ticks_msec() - t0, g.foes.size(), snappedf(s.tread.volume_db, 0.1) if s.tread.playing else -99.0])
		await sleep(2.5); var secs := (Time.get_ticks_msec() - t0) / 1000.0; var many: Dictionary = l.reduce(func(a, x): a[x[1]] = a.get(x[1], 0) + 1; return a, {}); bot.free()
		print("FIGHT day %d at %sx: %.0f s, %d frames, %d towers of %s, at most %d enemies at once; no room for %d of %d sounds; %d voices at once" % [n, g.speed, secs, frames_, g.towers.size(), g.towers.values().map(func(t): return t.id).reduce(func(o, id): o[id] = o.get(id, 0) + 1; return o, {}), most, many.get("", 0), l.size(), mouths_])
		print("      ", many); var f := FileAccess.open(arg("into", "user://sound_fight.json"), FileAccess.WRITE); f.store_string(JSON.stringify({"day": n, "speed": g.speed, "secs": secs, "foes": most, "crowd": crowd_, "voices": mouths_, "sounds": l})); f.close()
	func same(n: int) -> void: await sleep(4.0); bot = load("res://scripts/bot.gd").new(); bot.g = g; bot.rng.seed = 3; bot._sees.clear(); g.sfx.quiet = "--mute" in OS.get_cmdline_user_args(); var got := [0]; g.sfx.played.connect(func(_k, _db, _p): got[0] += 1); await trace(n); print("TRACE with %d sounds" % got[0]); bot.free()
	## The step of a frame with 130 enemies and 24 towers at work, silent and with every sound, and what single calls take.
	func price(n: int) -> void:
		await sleep(4.0); bot = load("res://scripts/bot.gd").new(); bot.g = g; bot.rng.seed = 3; bot._sees.clear(); var s: Sfx = g.sfx; var got := []; s.played.connect(func(k, _db, _p): got.append(k)); s.quiet = "--mute" in OS.get_cmdline_user_args(); await measure_step(n)
		print("COST %s: %d sounds began, %d voices among them" % ["silent" if s.quiet else "with sound", got.size(), got.filter(func(k): return "_taunt" in k or "_die" in k or "_hurt" in k or "_strike" in k or "_enter" in k).size()]); if s.quiet: bot.free(); return
		var N := 400; var l: Array = g.foes.duplicate(); var t := Time.get_ticks_usec(); for i in N: Voices.look_at = Time.get_ticks_msec() + 9999; Voices.step(g)
		var idle_ := (Time.get_ticks_usec() - t) / float(N); t = Time.get_ticks_usec(); for i in N: Voices.look_at = 0; Voices.chat_at = 0; Voices.step(g)
		var look_ := (Time.get_ticks_usec() - t) / float(N); t = Time.get_ticks_usec(); for i in N: Voices.say(g, l[i % l.size()], "die")
		var say_ := (Time.get_ticks_usec() - t) / float(N); t = Time.get_ticks_usec(); for i in N: Voices.last.clear(); Voices.say(g, l[i % l.size()], "die")
		var heard_ := (Time.get_ticks_usec() - t) / float(N); print("COST of one call, us: a frame in which nobody looks %.1f, one look at all %d of them (four a second) %.1f, a death nobody hears %.1f, one that is heard %.1f" % [idle_, l.size(), look_, say_, heard_]); bot.free()
