extends RefCounted
const Followers := preload("res://scripts/boss/followers.gd")
## THE DROWNED KING: he comes down the river, up to his chest and never under it, so whatever shoots reaches him, but the waves take most of it: only what is made for the water, and lightning, goes in deep; five times on his way down he blows his shell and two newtlings rise beside him. Ashore he calls nobody and drags himself along, so there everybody has long for him. In a valley whose water leads nowhere he comes by the road, as slow as ashore all the way, and brings his water along: three times on his way it rises round him and two climb out.
const EACH := 2
const RIVER := [0.12, 0.3, 0.48, 0.66, 0.84]          ## he calls at these shares of his way in the water,
const ROAD := [0.2, 0.4, 0.6]          ## or, if he comes by the road, at these of the road
const BLOWS := 1.4           ## so long he stands while he calls
const ASHORE := 0.7          ## times his speed on land
static func begin(_g: Node3D, f: Foe) -> void:
	f.gait = 0.62; f.court.river = f.d.climb == Swim.SWIM; f.court.calls = 0; f.d.dives = false; f.d.draft = 0.36
	if not f.court.river: land(f)
static func land(f: Foe) -> void: f.court.ashore = true; f.speed *= ASHORE
static func step(g: Node3D, f: Foe, dt: float) -> void:
	if f.court.river and not f.wet and not f.court.has("ashore"): land(f)
	if f.at_gate or f.frozen > 0.0 or f.held(): return
	if f.court.river and not f.wet: return
	var l: Array = RIVER if f.court.river else ROAD; if f.court.calls < l.size() and f.i >= (f.shore if f.court.river else f.path.size()) * l[f.court.calls]: calls(g, f)
static func calls(g: Node3D, f: Foe) -> void:
	f.court.calls += 1; f.frozen = BLOWS; f.reels = true; f.woes.free = maxf(f.woes.get("free", 0.0), BLOWS + Blows.FREE)
	for k in EACH: Followers.add(g, f, "newtling", f.i, clampf(f.s, 0.05, 0.95), 0.62 if k % 2 else -0.62, 0.7)
	if g.quiet: return
	f.now = ""; f.play("shake"); Swim.splash(g, f.position, 2.0, true); g.fx.ring(f.position, Color(0.35, 0.85, 1.0, 0.8), 2.4, 0.8); g.sfx.play("horn", -9, 0.6)
