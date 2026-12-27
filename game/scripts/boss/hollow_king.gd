extends RefCounted
## The Hollow King. His five crowns are a rule of Kings (crowns, one for each fifth of his health); here is what they do to him: the crown he wears sits on his brow, a broken one falls beside him.
## Every crown has the weakness of the king it was taken from (WEAK). The third is not about his own health: he calls his court, goblins and orcs, and stands and waits; whoever of them falls takes a piece of him along, all together the whole crown. Towers that strike many are done with it soon.
const C := Color(0.45, 0.78, 1.0)
const OPENS := 2              ## with this crown his breastplate breaks open
const WEAK := ["armor", "high", "many", "sight", "fire"]
const COURT := {"goblins": 12, "goblin": 0.007, "orc": 0.0146, "secs": 26.0, "feels": 0.35}          ## with the eight orcs of this crown just a fifth of him
static func begin(_g: Node3D, f: Foe) -> void: Great.begin(f, 0.56, Color(0.46, 0.20, 0.78)); f.court.worn = -1
static func step(g: Node3D, f: Foe, dt: float) -> void:
	if f.court.t == 0.0: Great.enter(g, f, "The Hollow King!", C, "hollow_enter")
	f.court.t += dt; court(g, f, dt); if f.court.worn == f.court.crown: return
	var was: int = f.court.worn; f.court.worn = f.court.crown; if was >= 0: Great.act(f, "shake", Great.TURN)
	if f.court.crown == 2: call_court(g, f)
	if f.court.crown >= OPENS and not f.court.has("open"): f.court.open = true
	if g.quiet: return
	if was == 3: f.cloak(false)          # the crown that hid him is broken: he is iron again and no longer glass
	for i in range(maxi(was, 0), f.court.crown): Great.drop(g, f, "Crown%d" % (i + 1), Vector3(1.9 if i % 2 else -1.9, 0, 0.6 - i * 0.4))
	if f.court.has("open") and was < OPENS: Great.drop(g, f, "Plate", Vector3(0.4, 0, -2.4)); g.fx.light(f.breast(), C, 7.0, 11.0, 1.4); var l := f.get_node_or_null("Glow"); if l: l.light_energy = 2.6
	if was >= 0: g.sfx.play("hollow_crown", -1); g.fx.shake = maxf(g.fx.shake, 0.24); var b: Node = g.hud.root.get_node_or_null("GreatBar"); if b: b.blink = 1.0
	wear(f, f.court.crown + 1)
## The next crown sinks from the ring over his head to his brow. The crowns have no motion of their own, so nothing pulls it back.
static func wear(f: Foe, n: int) -> void:
	var k := Great.part(f, "Crown%d" % n); var brow := Great.part(f, "Brow"); if k == null or brow == null: return
	k.reparent(brow, true); var from := k.transform; var to := Transform3D(Basis().scaled(from.basis.get_scale() * 1.12), Vector3.ZERO)
	k.create_tween().tween_method(func(q: float): k.transform = from.interpolate_with(to, q), 0.0, 1.0, 0.9).set_delay(0.5).set_trans(Tween.TRANS_CUBIC)
static func call_court(g: Node3D, f: Foe) -> void:
	var l := []; for o: Foe in g.foes.slice(-10): if o.kind == "orc" and o.frozen > 0.5 and o.reels: l.append([o, COURT.orc, false])          # those whom his crown has just let down (Kings.drop)
	for k in COURT.goblins:
		var o := Great.one(g, f, "goblin"); o.i = clampi(f.i + 1 + k / 4, 0, maxi(o.path.size() - 3, 0)); o.s = 0.2 * (k % 4); o.cell = o.path[o.i]; o.lane = -0.36 + 0.24 * (k % 4); o.frozen = 0.5 + 0.12 * k; o.reels = true; o.place(g); l.append([o, COURT.goblin, false])
		if not g.quiet: g.fx.dust(o.position, 4, 0.25, Color("5a5266"))
	f.court.sent = l; f.court.hint = "Slay his court: it wounds him"; f.court.hold = COURT.secs
static func court(g: Node3D, f: Foe, dt: float) -> void:
	if not f.court.has("sent"): return
	f.court.hold -= dt; if not f.court.has("waits") and not f.at_gate and f.frozen <= 0.0: Great.wait(f, "idle", f.court.hold)
	if Great.sent(g, f, f.court.sent) and f.court.hold > 0.0: return
	f.court.erase("sent"); f.court.erase("hint"); Great.go(f)
static func want(_g: Node3D, f: Foe) -> String: return WEAK[f.court.crown]
static func weak(g: Node3D, f: Foe, t: Tower) -> bool: return Great.good(g, f, t, want(g, f))
static func felt(g: Node3D, f: Foe, t: Tower, n: float) -> float: return Great.feel(g, f, t, n * (COURT.feels if f.court.has("sent") else 1.0), want(g, f), 0.2 * (4 - f.court.crown))
static func fell(g: Node3D, f: Foe) -> void: Great.fall(g, f, "hollow_king", C, "hollow_enter", [[0.9, 0.22], [2.1, 0.4]])
static func over(g: Node3D) -> void: Great.loose(g)
