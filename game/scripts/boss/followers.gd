extends RefCounted
## Those whom a boss brings along: they walk on by his own way from where he is, and count as everybody else of the night does.
static func add(g: Node3D, f: Foe, kind: String, i: int, s: float, lane: float, wait: float) -> Foe:
	var o := Foe.new(); g.add_child(o); o.setup(kind, f.path, g.tough()); o.from = f.from; g.run.arm(o, [0.0, kind, f.from, 1.0, "", ""]); o.haste = f.haste
	o.i = clampi(i, 0, f.path.size() - 2); o.s = s; o.cell = f.path[o.i]; o.lane = lane
	if Data.FOES[kind].climb == Swim.SWIM and f.wet: o.shore = f.shore; o.wet = o.i < o.shore; o.plain = not o.wet; if o.wet and o.model and not g.quiet: Swim.wake(o)
	o.frozen = wait; o.reels = true; o.place(g); g.foes.append(o); g.total += 1; return o
