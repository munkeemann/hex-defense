class_name Sfx
extends Node
var pool: Array[AudioStreamPlayer] = []
var last := {}
var quiet := false
var day := AudioStreamPlayer.new()
var night := AudioStreamPlayer.new()
signal played(n: String, db: float, pitch: float)          ## the file that really sounds ("" = there was no room for it): for the check that lays a whole night over each other (soundcheck.gd)
func _ready() -> void:
	if OS.get_cmdline_user_args().is_empty(): recall()
	for b: String in steps: set_step(b, steps[b])
	for i in BLOWS + MOUTHS: var p := AudioStreamPlayer.new(); p.bus = "Sound"; add_child(p); pool.append(p); worth.append(0.0)
	for p: AudioStreamPlayer in [hum, tread]: p.bus = "Sound"; add_child(p); p.volume_db = -60.0
	set_process(false)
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
const BLOWS := 14          ## so many sounds of towers, blows and buttons at once,
const MOUTHS := 10         ## and so many enemies who say something beside them (Voices): neither takes the room of the other
const FIRST := ["horn", "boss", "victory", "defeat", "wave_clear", "hollow_enter", "hollow_crown", "wyrm_roar", "mother_hiss"]          ## when one of these sounds the enemies lower their voices
const HUSHED := 7.0        ## by so many dB
var worth := PackedFloat32Array()          ## for each player of the pool: 0 = a blow, -1 = one of FIRST, whom nobody pushes aside, else how much this enemy matters
var hush_till := 0
func play(n: String, db := -8.0, pitch := 1.0) -> void:
	if quiet: return
	var t := Time.get_ticks_msec()
	if t - last.get(n, -999) < 45: return
	if n == "horn" and t - last.get("victory", -9999) < 3600: return          # the fanfare stands alone, also when the night was a record
	if n == "victory": music(0.0)          # the sun comes up: the night's track goes, the day's comes under the fanfare
	last[n] = t; var busy := 0; var free := -1
	for i in pool.size():
		if not pool[i].playing: free = i if free < 0 else free
		elif worth[i] <= 0.0: busy += 1
	var first := n in FIRST; if first and (n != "boss" or t > hush_till + 2500): lower(t)          # a dozen drums for a dozen great ones: only the first of them makes the others lower their voices, or nobody would be heard coming
	if db < -6.0: db -= 1.1 * maxi(busy - 3, 0)          # many at once: each of them quieter, so that ten towers are not ten times as loud
	if free >= 0 and (busy < BLOWS or db >= -6.0): worth[free] = -1.0 if first else 0.0; play_on(pool[free], n, db, pitch); return
	if db < -6.0: played.emit("", db, pitch); return
	var least := -1; for i in pool.size(): if worth[i] >= 0.0 and (least < 0 or pool[i].volume_db < pool[least].volume_db): least = i
	if least < 0: played.emit("", db, pitch); return
	pool[least].stop(); worth[least] = -1.0 if first else 0.0; play_on(pool[least], n, db, pitch)          # all of them busy: the horn, a star or a boulder takes the place of the quietest, the small ones are left out
func lower(t: int) -> void:
	hush_till = t + 1300; for i in pool.size(): if worth[i] > 0.0 and pool[i].playing: pool[i].volume_db -= HUSHED
## An enemy says something, if there is room: at the most MOUTHS of them, and whoever matters more (w) takes the place of whoever matters least. false: nobody hears him.
func voice(n: String, db: float, pitch: float, w: float) -> bool:
	if quiet: return false
	var many := 0; var free := -1; var least := -1
	for i in pool.size():
		if not pool[i].playing: free = i if free < 0 else free
		elif worth[i] > 0.0:
			many += 1; if least < 0 or worth[i] < worth[least]: least = i
	if many >= MOUTHS or free < 0:
		if least < 0 or worth[least] >= w: return false
		pool[least].stop(); free = least
	worth[free] = maxf(w, 0.01); play_on(pool[free], n, db - 0.9 * maxi(many - 2, 0) - (HUSHED if Time.get_ticks_msec() < hush_till else 0.0), pitch); return true
func play_on(p: AudioStreamPlayer, n: String, db: float, pitch: float) -> void: var f := one_of(n); p.stream = sound(f); p.volume_db = db; p.pitch_scale = in_key(pitch) if n in TUNED else pitch * luck.randf_range(0.94, 1.06); p.play(); played.emit(f, db, p.pitch_scale)
var luck := RandomNumberGenerator.new()          ## dice of its own: what one hears throws none of the game's
## These have several files, die1 to die3: never the same one twice running.
const MANY := {"die": 3, "goblin_enter": 2, "goblin_taunt": 3, "goblin_hurt": 2, "goblin_die": 3, "orc_enter": 2, "orc_taunt": 3, "orc_hurt": 2, "orc_strike": 2, "orc_die": 3, "shaman_taunt": 2, "wolf_taunt": 3, "wolf_die": 2, "troll_taunt": 2, "troll_hurt": 2, "troll_die": 2, "iron_taunt": 2, "iron_die": 2, "bones_taunt": 2, "bones_die": 3, "wraith_taunt": 2, "wraith_die": 2, "shade_taunt": 2, "shade_die": 2, "harpy_taunt": 3, "harpy_die": 3, "wyvern_taunt": 2, "newt_taunt": 2, "newt_die": 3, "raft_taunt": 2, "spider_taunt": 2, "spider_die": 2, "hit_flesh": 3, "hit_iron": 3, "hit_bone": 2, "hit_earth": 2, "hit_water": 2, "crash_earth": 2, "arrow": 3, "quarrels": 2, "siege_bolt": 2, "sling_arm": 2, "frost_wave": 2, "axe_throw": 2, "lightning": 2, "stone_sword": 2}
var was := {}
func one_of(n: String) -> String:
	if not MANY.has(n): return n
	var k := luck.randi_range(1, MANY[n] - 1) if was.has(n) else luck.randi_range(1, MANY[n]); if k >= was.get(n, 99): k += 1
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
	humming = maxf(humming, n); if not hum.playing: round_(hum, "ray", -46.0)
## The tread of a crowd in the distance, the same way: Voices.step says how many there are (0..1).
var tread := AudioStreamPlayer.new()
var trod := 0.0
func crowd(n: float) -> void:
	if quiet or n <= 0.0: return
	trod = maxf(trod, n); if not tread.playing: round_(tread, "march", -50.0)
func round_(p: AudioStreamPlayer, n: String, db: float) -> void:
	var s := sound(n) as AudioStreamWAV; if not s: return
	s.loop_mode = AudioStreamWAV.LOOP_FORWARD; s.loop_begin = 0; s.loop_end = int(s.get_length() * s.mix_rate); p.stream = s; p.volume_db = db; p.play(); set_process(true)
func _process(dt: float) -> void:
	var still := Engine.time_scale < 0.01; hum.stream_paused = still; tread.stream_paused = still          # the menu is open: both are silent with the rest of the world
	if still: return
	if hum.playing:
		hum.volume_db = lerpf(hum.volume_db, lerpf(-29.0, -17.0, humming) if humming > 0.0 else -64.0, 1.0 - exp(-dt * 6.0)); hum.pitch_scale = lerpf(hum.pitch_scale, 0.94 + 0.12 * humming, 1.0 - exp(-dt * 3.0)); humming = 0.0
		if hum.volume_db < -58.0: hum.stop()
	if tread.playing:
		tread.volume_db = lerpf(tread.volume_db, lerpf(-36.0, FULL, sqrt(trod)) - (HUSHED if Time.get_ticks_msec() < hush_till else 0.0) if trod > 0.0 else -64.0, 1.0 - exp(-dt / maxf(Engine.time_scale, 0.1) * 1.6)); trod = 0.0          # in real time, however fast the night runs
		if tread.volume_db < -58.0: tread.stop()
	if not hum.playing and not tread.playing: set_process(false)
const FULL := -17.0          ## how loud the tread of the largest crowd is: under the music, and one misses it when it stops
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
