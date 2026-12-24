extends CanvasLayer
## The opening picture. While the program starts the engine shows the name of the game on dark blue (project.godot, boot_splash); the title would then jump in with a hard cut, in the very moment in which its first pictures are still slow.
## This lays the same picture in the same place over the first frames and lets it melt away as soon as the title runs smoothly. Any key, click or button and it goes at once, and that press goes no further: nobody starts a game he does not see yet. Tests and pictures never see it (they give the game words of their own); --opening shows it all the same.
const PICTURE := "res://assets/art/splash.png"
const GROUND := Color(0.07, 0.09, 0.17)          ## the same as boot_splash/bg_color
const STEP := 0.05                               ## a slow frame counts for no more than this: loading the title must not eat the melting
var all: Control
var pic: Sprite2D                                  ## no Control: those are set on whole points of the scaled interface, and the picture would jump by half a point
var calm := 0                                    ## frames in a row that were quick
var age := 0.0
var since := 0                                   ## when the first frame came
var going := 0.0                                 ## how long the melting takes; 0: it stands
var left := 1.0                                  ## how much of it is still there

func _enter_tree() -> void:
	if all: return
	var args: Array = Array(OS.get_cmdline_user_args()).filter(func(a): return a != "--deck")
	if DisplayServer.get_name() == "headless" or not (args.is_empty() or "--opening" in args) or not ResourceLoader.exists(PICTURE): queue_free(); return
	process_mode = Node.PROCESS_MODE_ALWAYS; layer = 120; all = Control.new(); all.set_anchors_preset(Control.PRESET_FULL_RECT); all.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(all)
	var g := ColorRect.new(); g.color = GROUND; g.set_anchors_preset(Control.PRESET_FULL_RECT); g.mouse_filter = Control.MOUSE_FILTER_IGNORE; all.add_child(g)
	pic = Sprite2D.new(); pic.texture = load(PICTURE); pic.centered = false; all.add_child(pic); place()
## Point for point where the engine has drawn it: in its own size, in the middle of the screen, however the interface is scaled.
func place() -> void:
	var k := get_viewport().get_final_transform().get_scale(); var t := pic.texture.get_size(); pic.scale = Vector2.ONE / k; pic.position = ((Vector2(get_window().size) - t) / 2.0).floor() / k
func _process(dt: float) -> void:
	if not all: return
	if since == 0: since = Time.get_ticks_msec(); get_parent().move_child.call_deferred(self, -1)          # last in the tree hears of a press first
	place(); age += minf(dt, STEP); calm = calm + 1 if dt < 0.04 else 0
	if going == 0.0:
		if age > 0.5 and calm >= 6 or age > 2.5 or Time.get_ticks_msec() - since > 5000: going = 0.7
		else: return
	left -= minf(dt, STEP) / going; all.modulate.a = smoothstep(0.0, 1.0, left)
	if left <= 0.0: queue_free()
func _input(e: InputEvent) -> void:
	if not all or left < 0.4 or not e.is_pressed() or e is InputEventJoypadMotion: return
	get_viewport().set_input_as_handled(); if age > 0.1 and not e.is_echo(): going = 0.25
