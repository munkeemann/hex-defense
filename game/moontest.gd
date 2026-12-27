extends SceneTree
## The moon follows the nights (scripts/moon.gd): its phases come in their true order, it is full when the great boss comes, never quite black, and a kept run finds the same moon again. No window: tools/moon.sh
var bad := 0
var g: Node3D
func ok(what: bool, say: String) -> void: print("ok   " if what else "FAIL ", say); bad += int(not what)
func _initialize() -> void: run()
func run() -> void:
	await process_frame; var long: Script = load("res://scripts/long.gd"); var kings: Array = long.BOSS_NIGHTS
	months(12, []); months(3, []); months(long.NIGHTS, kings)
	ok(kings.all(func(n): return is_equal_approx(Moon.lit(Moon.turn(n, long.NIGHTS, kings)), 1.0)) and Moon.lit(Moon.turn(long.NIGHTS, long.NIGHTS, kings)) == 1.0, "fifty nights: full when the kings come (%s) and in the last night" % [kings])
	ok(range(1, 41).filter(func(n): return Moon.lit(Moon.turn(n, long.NIGHTS, kings)) > 0.995) == kings, "and in no other night before them"); ok(Moon.lit(Moon.turn(59, long.NIGHTS, kings)) == 1.0 and Moon.lit(Moon.turn(69, long.NIGHTS, kings)) == 1.0, "a won valley without end: full with its kings again, nights 59 and 69"); ok(Moon.lit(Moon.turn(24, 12)) == 1.0 and Moon.lit(Moon.turn(18, 12)) < 0.1, "after twelve nights it wanes and comes back in night 24")
	if "--sums" in OS.get_cmdline_user_args(): end(); return
	for q: Array in [["", 8], ["roads3", 5], [long.LEVEL, 15]]: await kept(q[0], q[1])
	end()
func end() -> void: print("MOON failures: ", bad); quit(mini(bad, 1))
## One match: every night the moon goes on in the same direction, by about the same step.
func months(nights: int, kings: Array) -> void:
	var l := range(1, nights + 1).map(func(n): return Moon.turn(n, nights, kings)); print("     %d nights: %s" % [nights, " ".join(l.map(func(t): return ("%d%s" % [roundi(Moon.lit(t) * 100), "+" if t < 0.5 else "-" if t > 0.5 else "="])))])
	var steps := range(1, nights).map(func(i): return fposmod(l[i] - l[i - 1], 1.0)); ok(steps.all(func(s): return s > 0.04 and s < 0.26), "%d nights: every night the moon is a step further, %.3f to %.3f of its round" % [nights, steps.min(), steps.max()])
	ok(Moon.lit(l[-1]) == 1.0, "%d nights: full in the last one" % nights); ok(l.all(func(t): return Moon.lit(t) > 0.03), "%d nights: a sickle at least, never quite black" % nights)
	ok(range(1, nights).all(func(i): return Moon.lit(l[i]) > Moon.lit(l[i - 1]) if l[i] <= 0.5 and l[i - 1] < l[i] else Moon.lit(l[i]) < Moon.lit(l[i - 1]) or l[i] < 0.5), "%d nights: growing until it is full, then shrinking" % nights)
	ok(l.all(func(t): return signf(Moon.from(t).x) == (1.0 if t <= 0.5 else -1.0) or t == 0.5), "%d nights: growing it is lit on the right, shrinking on the left" % nights)
func scene(how: Dictionary) -> void:
	var was: Node = g; g.anew(how); while not is_instance_valid(current_scene) or current_scene == was: await process_frame
	g = current_scene; for i in 40: await process_frame
func kept(level: String, day: int) -> void:
	if not g: change_scene_to_file("res://scenes/main.tscn"); await process_frame; await process_frame; g = current_scene; for i in 20: await process_frame
	ok(Moon.tonight(g) == 0.5 or g.state != g.TITLE, "the title keeps its full moon"); await scene({"seed": 2, "level": level}); g.quiet = true
	while g.day < day - 1:
		if g.run.past.size() <= g.day: g.run.past.append(g.run.plan(g.day + 1).mood)
		g.day += 1; g.run.deal()
	g.quiet = false; g.set_night(0.0); await process_frame; await process_frame; var s: Shine = g.light.get_node("Shine"); var t := Moon.tonight(g); var name: String = level if level else "twelve nights"
	ok(s.turn == t and t == Moon.of(g, day), "%s, day %d: the moon of tonight is known by day (%d%% lit)" % [name, day, roundi(Moon.lit(t) * 100)]); g.run.keep(g.save())
	g.set_night(1.0); g.day += 1; await process_frame; await process_frame; ok(s.turn == t, "%s: while the morning comes it is still the moon of the night" % name); g.set_night(0.2); await process_frame; await process_frame; ok(s.turn == Moon.of(g, day + 1), "%s: and by day the next one" % name); g.day -= 1
	await scene({"load": true, "level": level}); await process_frame; ok(g.day == day - 1 and Moon.tonight(g) == t and g.light.get_node("Shine").turn == t, "%s: the kept run has the same moon in the same night" % name); Run.forget(); await scene({})
