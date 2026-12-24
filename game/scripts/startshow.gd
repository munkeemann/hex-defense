extends Node
## From the title into a run, back to the title and on again, in real time: every frame longer than 25 ms, and pictures of what one sees meanwhile.      tools/shot.sh start   -> out/hex_start_0.png ...
static var me: Node
var g: Node3D; var out := "../out"; var n := 0; var last := 0; var from := 0; var say := ""
static func watch(game: Node3D) -> void:
	RenderingServer.render_loop_enabled = true; if me: me.g = game; return
	me = load("res://scripts/startshow.gd").new(); me.g = game; game.get_tree().root.add_child.call_deferred(me); me.begin.call_deferred()
func sleep(s: float) -> void: await get_tree().create_timer(s).timeout
func _process(_dt: float) -> void:
	var t := Time.get_ticks_usec(); if last and t - last > 25000: print("LONG %4d ms at %.2f s, %s" % [(t - last) / 1000, (t - from) / 1e6, say])
	last = t
func part(s: String) -> void: say = s; from = Time.get_ticks_usec(); print("PART ", s)
func snap() -> void: await RenderingServer.frame_post_draw; get_viewport().get_texture().get_image().save_png("%s/hex_start_%d.png" % [out, n]); print("SHOT start_%d, %.2f s after: %s" % [n, (Time.get_ticks_usec() - from) / 1e6, say]); n += 1; last = 0
func begin() -> void:
	for a in OS.get_cmdline_user_args(): if a.begins_with("--out="): out = a.substr(6)
	Run.forget(); RenderingServer.render_loop_enabled = true; part("title"); await sleep(5.0); await snap(); var upto := 4
	for a in OS.get_cmdline_user_args(): if a.begins_with("--parts="): upto = int(a.substr(8))
	if upto < 1: get_tree().quit(); return
	part("a new valley"); g.anew({"seed": Run.next_seed()}); await sleep(0.38); await snap(); for i in 4: await sleep(0.45); await snap()
	await sleep(1.5); if upto < 2: get_tree().quit(); return
	part("back to the title"); g.anew(); await sleep(6.0); await snap()
	if upto < 3: get_tree().quit(); return
	part("on in the kept valley"); g.anew({"load": true}); await sleep(3.0); await snap(); print("RUN: day %d, state %d" % [g.day, g.state])
	if upto < 4: get_tree().quit(); return
	part("a valley nobody has made ready"); g.anew({"seed": 77}); await sleep(3.0); await snap(); Run.forget(); get_tree().quit()
