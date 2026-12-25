class_name Screen
## Full screen or a window: F11 or the pause menu, kept with the view (Game.keep_view). The game starts full (project.godot); the Deck is always full and is not asked.
static var full := true
static var shakes := true        ## may a hard blow shake the picture (the settings)
static func asks() -> bool: return OS.get_name() != "Linux"
static func says() -> String: return "Full screen: on" if full else "Full screen: off"
static func fill(on: bool) -> void:
	if on == full: return
	full = on; if DisplayServer.get_name() == "headless": return
	DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN if on else DisplayServer.WINDOW_MODE_MAXIMIZED)
