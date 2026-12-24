class_name Sfx
extends Node
var pool: Array[AudioStreamPlayer] = []
var last := {}
var quiet := false
var day := AudioStreamPlayer.new()
var night := AudioStreamPlayer.new()
signal played(n: String, db: float, pitch: float)          ## what really sounds ("" = there was no room for it): for the check that lays a whole night over each other (soundcheck.gd)
func _ready() -> void:
	if OS.get_cmdline_user_args().is_empty(): recall()
	for b: String in steps: set_step(b, steps[b])
	for i in 14: var p := AudioStreamPlayer.new(); p.bus = "Sound"; add_child(p); pool.append(p)
	hum.bus = "Sound"; add_child(hum); hum.volume_db = -60.0; set_process(false)
	for m: AudioStreamPlayer in [day, night, spare]: m.volume_db = -60; m.bus = "Music"; add_child(m)
	for dark in [false, true]: track(dark)
## The theme the player picks (the pause menu): its name, the day's track, the night's. The first is a new player's.
const THEMES := {"wheel": ["Mill Wheel", "music_wheel_day.ogg", "music_wheel_night.ogg"], "cloister": ["Cloister", "music_cloister_day.ogg", "music_cloister_night.ogg"], "old": ["Old", "music_crown.mp3", "music_grave.mp3"]}
static var theme := "wheel"
static var _tracks := {}                                    ## kept like the sounds: nightfall reads nothing from disk
static func track(dark: bool) -> AudioStream:
	var f: String = THEMES[theme][2 if dark else 1]; if not _tracks.has(f): _tracks[f] = load("res://assets/audio/" + f); _tracks[f].loop = true
	return _tracks[f]
func theme_says() -> String: return "Theme: %s" % THEMES[theme][0]
func next_theme() -> void: var all_ := THEMES.keys(); set_theme(all_[(all_.find(theme) + 1) % all_.size()]); keep()
var spare := AudioStreamPlayer.new()          ## the theme that was left fades out on this one, and is the next to be used
var leave: Tween
func set_theme(id: String) -> void:
	if id == theme or not THEMES.has(id): return
	theme = id; for dark in [false, true]: track(dark)
	if quiet or hushed or not (day.playing or night.playing): return          # nothing sounds, or the horn alone: rise() takes the new theme by itself
	var old := night if dark_ else day; var new := spare; var other := day if dark_ else night; spare = old; if dark_: night = new
	else: day = new
	if change: change.kill()
	if leave: leave.kill()
	new.stop(); rise(new); new.volume_db = LOUD - 20.0; leave = create_tween().set_ignore_time_scale(); leave.tween_property(old, "volume_db", -60.0, 0.8); leave.tween_callback(old.stop)
	change = create_tween().set_ignore_time_scale().set_parallel(); change.tween_property(new, "volume_db", LOUD, 0.8); change.tween_property(other, "volume_db", -60.0, 0.8); change.chain().tween_callback(other.stop)
## How loud the player wants it (the pause menu): two buses, so every volume in here stays what it is. Kept in a file of its own.
const CFG := "user://sound.cfg"
const STEPS := [-80.0, -18.0, -12.0, -6.0, 0.0]          ## in dB; the first is off
static var steps := {"Music": 3, "Sound": 4}
func set_step(b: String, k: int) -> void:
	steps[b] = clampi(k, 0, STEPS.size() - 1); var i := AudioServer.get_bus_index(b)
	if i < 0: i = AudioServer.bus_count; AudioServer.add_bus(); AudioServer.set_bus_name(i, b); AudioServer.set_bus_send(i, &"Master")
	AudioServer.set_bus_mute(i, steps[b] == 0); AudioServer.set_bus_volume_db(i, STEPS[steps[b]])
func louder(b: String) -> void: set_step(b, (steps[b] + 1) % STEPS.size()); keep()          ## one step on, after the loudest comes silence
func says(b: String) -> String: return "%s: %s" % [b, steps[b] if steps[b] else "off"]
func keep(file := CFG) -> void:
	if file == CFG and not OS.get_cmdline_user_args().is_empty(): return          # tests leave the player's file alone
	var c := ConfigFile.new(); for b: String in steps: c.set_value("sound", b.to_lower(), steps[b])
	c.set_value("sound", "theme", theme)
	c.save(file)
func recall(file := CFG) -> void:
	var c := ConfigFile.new(); if c.load(file) != OK: return
	for b: String in steps: steps[b] = clampi(int(c.get_value("sound", b.to_lower(), steps[b])), 0, STEPS.size() - 1)
	var t = c.get_value("sound", "theme", theme); if THEMES.has(t): theme = t
static var _sounds := {}                                    ## kept, so a sound is never read from disk in a fight
static func sound(n: String) -> AudioStream:
	if not _sounds.has(n): _sounds[n] = load("res://assets/audio/%s.wav" % n)
	return _sounds[n]
func play(n: String, db := -8.0, pitch := 1.0) -> void:
	if quiet: return
	var t := Time.get_ticks_msec()
	if t - last.get(n, -999) < 45: return
	if n == "horn" and t - last.get("victory", -9999) < 3600: return          # the fanfare stands alone, also when the night was a record
	if n == "victory": music(0.0)          # the sun comes up: the night's track goes, the day's comes under the fanfare
	last[n] = t; var busy := 0; for p in pool: busy += int(p.playing)
	if db < -6.0: db -= 1.1 * maxi(busy - 3, 0)          # many at once: each of them quieter, so that ten towers are not ten times as loud
	for p in pool:
		if not p.playing: play_on(p, n, db, pitch); return
	if db < -6.0: played.emit("", db, pitch); return
	var least := pool[0]; for p in pool: if p.volume_db < least.volume_db: least = p
	least.stop(); play_on(least, n, db, pitch)          # all of them busy: the horn, a star or a boulder takes the place of the quietest, the small ones are left out
func play_on(p: AudioStreamPlayer, n: String, db: float, pitch: float) -> void: p.stream = sound(one_of(n)); p.volume_db = db; p.pitch_scale = in_key(pitch) if n in TUNED else pitch * randf_range(0.94, 1.06); p.play(); played.emit(n, db, p.pitch_scale)
const MANY := {"die": 3}                                    ## these have several files, die1 to die3: never the same one twice running
var was := {}
func one_of(n: String) -> String:
	if not MANY.has(n): return n
	var k := randi_range(1, MANY[n] - 1) if was.has(n) else randi_range(1, MANY[n]); if k >= was.get(n, 99): k += 1
	was[n] = k; return n + str(k)
## All tracks stand on D. What is a melody keeps to their notes (D E G A), else a horn lies half a tone beside the music.
const TUNED := ["horn", "wave_clear", "victory", "raise"]
const SCALE := [0.75, 1.0, 1.1225, 1.3348, 1.4983, 2.0]
func in_key(pitch: float) -> float: return SCALE.reduce(func(a, b): return b if absf(b - pitch) < absf(a - pitch) else a)
## The hum of the Cathedral's ray, one for all of them: whoever burns says every frame how strong (0..1); silence fades it out.
var hum := AudioStreamPlayer.new()
var humming := 0.0
func ray(n: float) -> void:
	if quiet or n <= 0.0: return
	humming = maxf(humming, n); if is_processing(): return
	var s := sound("ray") as AudioStreamWAV; if not s: return
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_begin = 0; s.loop_end = int(s.get_length() * s.mix_rate); hum.stream = s; hum.volume_db = -46.0; hum.play(); set_process(true)
func _process(dt: float) -> void:
	hum.stream_paused = Engine.time_scale < 0.01          # the menu is open: the ray is silent with the rest of the world
	if hum.stream_paused: return
	hum.volume_db = lerpf(hum.volume_db, lerpf(-29.0, -17.0, humming) if humming > 0.0 else -64.0, 1.0 - exp(-dt * 6.0)); hum.pitch_scale = lerpf(hum.pitch_scale, 0.94 + 0.12 * humming, 1.0 - exp(-dt * 3.0)); humming = 0.0
	if hum.volume_db < -58.0: hum.stop(); set_process(false)
## 0 = the day's track, 1 = the night's. In real time, however fast the night runs.
const LOUD := -11.0          ## with the bus at Music 3, as every player begins, -17: what it always was
const HUSH := 2.6            ## at the horn the day falls silent, and only so long after it the night begins: the horn sounds alone
var change: Tween
var dark_ := false           ## which of the two is wanted
var hushed := false          ## between the horn and the night's first note
func music(n: float) -> void:
	if quiet: return
	var to := night if n > 0.5 else day; var from := day if n > 0.5 else night; if change: change.kill()
	change = create_tween().set_ignore_time_scale().set_parallel(); var hush := n > 0.5 and from.playing and not from.stream_paused; dark_ = n > 0.5; hushed = hush
	if hush:
		if to.playing: change.tween_property(to, "volume_db", -60.0, 1.0)          # the horn comes in the first moments of a day: the last night is still fading, and would hang there under it
		change.tween_property(from, "volume_db", -60.0, 1.0); change.chain().tween_interval(HUSH - 1.0); change.chain().tween_callback(rise.bind(to)); change.tween_property(to, "volume_db", LOUD, 1.5).from(LOUD - 20.0)
	else: rise(to); change.tween_property(to, "volume_db", LOUD, 2.5); change.tween_property(from, "volume_db", -60.0, 2.5)
	change.chain().tween_callback(func(): if from.playing: from.stream_paused = true)          # nobody hears it any more: it waits there and goes on the next time
func rise(p: AudioStreamPlayer) -> void:
	hushed = false; var s := track(p == night); if p.stream != s: p.stream = s
	p.stream_paused = false; if not p.playing: p.play()
