extends SceneTree
## tools/decktest.sh: the guard of the Deck (deck.gd) against chips that are quick, slow, held back by a frame limit or not to blame at all; and how the frames are counted for the match log (diary.gd). A few seconds, no window.
var bad := 0
func ok(c: bool, what: String) -> void: bad += int(not c); print("ok   " if c else "FAIL ", what)
## Lets a guard watch so many seconds. chip(t) = what it would need at full size, limit = the shortest frame there can be, other = ms the processor needs, hitch = ms that every twelfth frame waits longer, more and more of it. Gives back every change of the step: [second, step].
func watch(d: Deck, secs: float, chip: Callable, limit := 16.7, other := 5.0, hitch := 0.0) -> Array:
	var t := 0.0; var l := []; var was := Deck.step; var i := 0
	while t < secs:
		var s := Deck.inner(); var c: float = chip.call(t) * (0.15 + 0.85 * s * s); var ms := maxf(maxf(c + 1.0, other), limit); i += 1; if i % 12 == 0: ms += hitch * minf(t / 8.0, 1.0)
		d.judge(ms, c); t += ms / 1000.0
		if Deck.step != was: was = Deck.step; l.append([snappedf(t, 0.1), was])
	return l
func fresh() -> Deck: Deck.step = 0; return Deck.new()
func _init() -> void:
	ok(Deck.here() and Deck.light(), "--deck: this counts as a Deck"); var base := Deck.inner()
	for k: String in Deck.LOOK: ok(typeof(Deck.look(k)) == typeof(Deck.LOOK[k][1]) and Deck.look(k) == Deck.LOOK[k][1], "the Deck's own value for " + k)
	var d := fresh(); ok(watch(d, 300.0, func(_t): return 13.0).is_empty() and Deck.inner() == base, "a quick chip: nothing changes in five minutes"); d.free()
	d = fresh(); var l := watch(d, 60.0, func(_t): return 27.0); ok(l.size() in [1, 2, 3] and l[0][0] < 9.0 and l[-1][0] < 25.0, "a chip that needs 27 ms: smaller after some seconds, then calm %s" % [l]); d.free()
	d = fresh(); l = watch(d, 120.0, func(_t): return 90.0); ok(Deck.inner() >= 0.6 and l.all(func(x): return x[1] > 0), "a hopeless chip: %.2f is the smallest there is %s" % [Deck.inner(), l]); d.free()
	d = fresh(); l = watch(d, 300.0, func(_t): return 12.0, 33.3); ok(l.is_empty(), "the player holds the Deck at 30 pictures: the land stays sharp"); d.free()
	d = fresh(); l = watch(d, 300.0, func(_t): return 26.0 / (0.15 + 0.85 * Deck.inner() ** 2), 33.3); ok(l.size() <= 2 and Deck.step == 0, "the same, and the chip has gone to sleep over it: tried once, put back, left alone %s" % [l]); d.free()
	d = fresh(); watch(d, 40.0, func(_t): return 27.0); l = watch(d, 900.0, func(_t): return 14.5 / (0.15 + 0.85 * Deck.inner() ** 2)); ok(Deck.step == 0 and l.size() == 1, "after the night the chip goes slower to save power and is only just in time: the land becomes sharp again all the same %s" % [l]); d.free()
	d = fresh(); l = watch(d, 90.0, func(t): return lerpf(22.0, 40.0, clampf(t / 40.0, 0.0, 1.0))); ok(Deck.step == Deck.STEPS.size() - 1 and range(1, l.size()).all(func(i): return l[i][1] > l[i - 1][1]), "a fight that grows and grows: smaller and smaller, never larger in the middle of it %s" % [l]); d.free()
	d = fresh(); l = watch(d, 60.0, func(_t): return 21.0, 11.1, 5.0, 24.0); ok(l.size() in [1, 2] and Deck.step == l.size(), "a rough night, where many come and some frames stumble: still smaller, and it stays so %s" % [l]); d.free()
	d = fresh(); watch(d, 40.0, func(_t): return 26.0 / (0.15 + 0.85 * Deck.inner() ** 2), 33.3); l = watch(d, 120.0, func(_t): return 34.0); ok(Deck.step > 1, "a step that once did not help does not bar the way for ever: %s" % [l]); d.free()
	d = fresh(); l = watch(d, 300.0, func(_t): return 9.0, 16.7, 30.0); ok(l.is_empty(), "the processor is what is slow: no use in a smaller picture"); d.free()
	d = fresh(); l = watch(d, 900.0, func(t): return 27.0 if fmod(t, 180.0) > 90.0 else 13.0); var gaps := range(1, l.size()).map(func(i): return l[i][0] - l[i - 1][0]); ok(l.size() <= 10 and gaps.all(func(x): return x > 4.0), "five quiet days and five wild nights: the size changes %d times, never twice within 4 s %s" % [l.size(), l]); d.free()
	d = fresh(); watch(d, 40.0, func(_t): return 27.0); watch(d, 900.0, func(_t): return 8.0); ok(Deck.step == 0, "when all is quiet it comes back to full size"); d.free(); Deck.step = 0
	var p := Diary.Pace.new(); for i in 900: p.add(16.7, 3)
	for i in 100: p.add(40.0, 80)
	p.add(312.0, 80); var o := p.told(); ok(absf(o.fps - 60.0) < 1.5 and absf(o.fps_slow - 24.0) < 1.5 and o.longest_ms == 312 and o.frames == 1001 and p.foes == 80, "the frames of a night: %s" % o); p.clear(); ok(p.told().is_empty(), "nothing counted, nothing told")
	print("failures: ", bad); quit(1 if bad else 0)
