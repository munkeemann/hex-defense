extends SceneTree
## tools/soundtest.sh: what the player can hear, without hearing it. The two volumes, the file they are kept in, a file for every sound the scripts ask for, the deaths, the notes, the quiet after the horn, the choice of the theme, the seams of its loops (a minute).
##   --fight=11 --into=<file>: a real night of day 11 at 3x, and every sound of it with its time, name, volume and pitch: tools/sounds.py --fight lays them over each other
var bad := 0
var heard := []
func ok(c: bool, what: String) -> void: bad += int(not c); print("ok   " if c else "FAIL ", what)
func wait(s: float) -> void: var t := Time.get_ticks_msec(); while Time.get_ticks_msec() - t < s * 1000.0: await process_frame          # by the clock: the first frames count for more than they take
func _init() -> void: run.call_deferred()
func run() -> void:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--fight="): await fight(int(a.get_slice("=", 1))); quit(); return
	var s := Sfx.new(); root.add_child(s); s.played.connect(func(n: String, db: float, pitch: float): heard.append([Time.get_ticks_msec(), n, db, pitch])); await process_frame
	volumes(s); files(); await deaths(s); await melodies(s); await hush(s); await themes(s); seams()
	print("SOUND failures: ", bad); quit(mini(bad, 1))
func bus(n: String) -> String: var i := AudioServer.get_bus_index(n); return "%s: bus %d, %s, %.0f dB, sends to %s" % [n, i, "muted" if AudioServer.is_bus_mute(i) else "open", AudioServer.get_bus_volume_db(i), AudioServer.get_bus_send(i)]
func volumes(s: Sfx) -> void:
	ok(Sfx.steps == {"Music": 3, "Sound": 4} and is_equal_approx(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Music")), -6.0) and is_equal_approx(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Sound")), 0.0), "as a new player finds it: %s, %s" % [s.says("Music"), s.says("Sound")])
	ok(s.pool.all(func(p): return p.bus == &"Sound") and s.hum.bus == &"Sound" and s.day.bus == &"Music" and s.night.bus == &"Music", "the tracks go over Music, everything else over Sound")
	s.set_step("Sound", 0); ok(AudioServer.is_bus_mute(AudioServer.get_bus_index("Sound")), "Sound 0. " + bus("Sound")); s.set_step("Music", 2); ok(is_equal_approx(AudioServer.get_bus_volume_db(AudioServer.get_bus_index("Music")), -12.0) and not AudioServer.is_bus_mute(AudioServer.get_bus_index("Music")), "Music 2. " + bus("Music"))
	var seen := []; for i in 6: s.louder("Sound"); seen.append(s.says("Sound"))
	ok(seen == ["Sound: 1", "Sound: 2", "Sound: 3", "Sound: 4", "Sound: off", "Sound: 1"], "the button goes round: %s" % [seen])
	var stamp := FileAccess.get_modified_time(Sfx.CFG) if FileAccess.file_exists(Sfx.CFG) else 0; s.keep(); s.louder("Music"); ok((FileAccess.get_modified_time(Sfx.CFG) if FileAccess.file_exists(Sfx.CFG) else 0) == stamp, "started with words behind -- it writes no sound.cfg")
	var mine := "user://sound_check_%d.cfg" % OS.get_process_id(); s.set_step("Music", 1); s.set_step("Sound", 2); s.keep(mine); s.set_step("Music", 4); s.set_step("Sound", 0); s.recall(mine); ok(Sfx.steps == {"Music": 1, "Sound": 2}, "kept and read again: %s" % [Sfx.steps])
	var c := ConfigFile.new(); c.set_value("sound", "music", 99); c.save(mine); s.recall(mine); ok(Sfx.steps == {"Music": 4, "Sound": 2}, "a file with nonsense does no harm: %s" % [Sfx.steps]); DirAccess.remove_absolute(mine)
	s.set_step("Music", 3); s.set_step("Sound", 4)
## Every name that a script plays has a file that is imported, and nothing lies there that nobody plays.
func files() -> void:
	var names := {"ray": "sfx.gd"}; var call_ := RegEx.create_from_string("(?:sfx\\.play|\\btear(?:\\.bind)?)\\(([^\\n]*?), -?[0-9.]"); var word := RegEx.create_from_string("\"([a-z_0-9]+)\"")
	for f in DirAccess.get_files_at("res://scripts"): if f.ends_with(".gd"): for m in call_.search_all(FileAccess.get_file_as_string("res://scripts/" + f)): for w in word.search_all(m.get_string(1).get_slice(")", 0) if m.get_string(1).begins_with("\"") else m.get_string(1)): names[w.get_string(1)] = f
	for n: String in Sfx.MANY: names.erase(n); for k in Sfx.MANY[n]: names[n + str(k + 1)] = "sfx.gd"
	var without := names.keys().filter(func(n): return not ResourceLoader.exists("res://assets/audio/%s.wav" % n) or not Sfx.sound(n) is AudioStreamWAV); ok(names.size() > 25 and without.is_empty(), "%d sounds are asked for, without a file: %s" % [names.size(), without])
	var there := Array(DirAccess.get_files_at("res://assets/audio")).filter(func(f): return f.ends_with(".wav")).map(func(f): return f.get_basename()); print("     nobody plays: ", there.filter(func(n): return not names.has(n)))
	ok(there.all(func(n): return FileAccess.file_exists("res://assets/audio/%s.wav.import" % n)), "every file is imported"); var end := FileAccess.get_file_as_string("res://scripts/game.gd"); ok("play(\"victory\" if won" in end and not "\"chest\" if won" in end, "a won valley has a fanfare of its own")
func deaths(s: Sfx) -> void:
	heard.clear(); var l := []; for i in 24: s.play("die", -13.0); l.append(s.was.die); s.play("die", -13.0); await wait(0.06)
	ok(heard.size() == 24 and heard.all(func(x): return x[1] == "die"), "24 deaths and 24 more in the same moment: %d are heard" % heard.size()); ok(range(1, l.size()).all(func(i): return l[i] != l[i - 1]) and [1, 2, 3].all(func(k): return k in l), "never the same twice running: %s" % [l])
	heard.clear(); for p in s.pool: p.stream = s.sound("defeat"); p.play()
	s.pool[5].volume_db = -30.0; s.play("die", -13.0); ok(heard.size() == 1 and heard[0][1] == "", "no room for it: it is left out"); s.play("boom", -3.0); ok(heard.size() == 2 and heard[1][1] == "boom" and s.pool[5].stream == Sfx.sound("boom") and s.pool[5].playing, "the great ones take the place of the quietest"); for p in s.pool: p.stop()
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
func fight(n: int) -> void:
	change_scene_to_file("res://scenes/main.tscn"); while not current_scene or not current_scene.is_node_ready(): await process_frame
	var w := Night.new(); w.g = current_scene; current_scene.add_child(w); await w.night(n)
class Night extends "res://scripts/stepcost.gd":
	func night(n: int) -> void:
		await sleep(4.0); var files_ := Array(DirAccess.get_files_at("res://assets/audio")).filter(func(f): return f.ends_with(".wav")); var cold := files_.filter(func(f): return not Sfx._sounds.has(f.get_basename())); print("ok   " if cold.is_empty() else "FAIL ", "FIGHT warm: %d of %d sounds are loaded behind the title %s" % [files_.size() - cold.size(), files_.size(), cold])
		bot = load("res://scripts/bot.gd").new(); bot.g = g; bot.rng.seed = 3; bot._sees.clear(); var s: Sfx = g.sfx; s.quiet = false; Engine.max_fps = 60
		if arg("towers", ""): await arm(n, int(arg("towers", ""))); g.quiet = false
		else: await day(n, false)
		g.res = {"gold": 0, "wood": 0, "stone": 0, "mana": 0}; await sleep(3.0); g.speed = float(arg("speed", "3")); var l := []; var t0 := Time.get_ticks_msec(); s.played.connect(func(k, db, pitch): l.append([Time.get_ticks_msec() - t0, k, snappedf(db, 0.01), snappedf(pitch, 0.001), snappedf(s.hum.volume_db, 0.1) if s.is_processing() else -99.0]))
		g.start_night(); var most := 0; var frames_ := 0
		while g.state in [g.DUSK, g.NIGHT] and Time.get_ticks_msec() - t0 < int(arg("secs", "80")) * 1000:
			await get_tree().process_frame; frames_ += 1; most = maxi(most, g.foes.size()); g.hp = maxf(g.hp, 60.0)
		await sleep(2.5); var secs := (Time.get_ticks_msec() - t0) / 1000.0; var many: Dictionary = l.reduce(func(a, x): a[x[1]] = a.get(x[1], 0) + 1; return a, {}); bot.free()
		print("FIGHT day %d at %sx: %.0f s, %d frames, %d towers of %s, at most %d enemies at once; no room for %d of %d sounds" % [n, g.speed, secs, frames_, g.towers.size(), g.towers.values().map(func(t): return t.id).reduce(func(o, id): o[id] = o.get(id, 0) + 1; return o, {}), most, many.get("", 0), l.size()])
		print("      ", many); var f := FileAccess.open(arg("into", "user://sound_fight.json"), FileAccess.WRITE); f.store_string(JSON.stringify({"day": n, "speed": g.speed, "secs": secs, "foes": most, "sounds": l})); f.close()
