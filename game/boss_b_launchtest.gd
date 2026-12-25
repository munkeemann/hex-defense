extends SceneTree
## Starts the game by the rules alone and puts boss_btest.gd in the place of its test: tools/boss_b.sh. So nothing in the game itself has to know of it.
func _initialize() -> void: go.call_deferred()
func go() -> void:
	var g: Node = load(ProjectSettings.get_setting("application/run/main_scene")).instantiate(); root.add_child(g); current_scene = g
	for n: Node in g.get_children(): if n.get_script() and n.get_script().resource_path.ends_with("longtest.gd"): n.set_script(null); n.queue_free()
	g.add_child(load("res://boss_btest.gd").new())
