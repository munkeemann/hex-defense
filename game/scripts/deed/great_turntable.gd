extends Deed
## Great Turntable: a disc that turns by itself, and every tower on it turns with it. Each keeps the aim it has, one row for a Ballista, a fan for a Cannon; only the way it looks changes. (Not an arc of 360 degrees: a bolt would strike everybody all round at once.)
## By the rules the disc stands in one of six ways, as a tower that is turned by hand. A tower keeps its hexagons in the books (foot, cell); its reach is reckoned from where it stands on the turned disc. In the morning all of them look again as they were built.
const PACE := 1.4             ## radians a second: a sixth of a circle in three quarters of a second
const LOOKS := 0.4            ## seconds between two looks round
const BETTER := 1.3           ## it turns only for so many times as much, or it would never come to rest
const STEP := PI / 3.0
var face := 0.0               ## how far it is turned, clockwise
var goal := 0                 ## and where it turns to, in sixths
var at := 0                   ## the sixth the rules reckon with
var look_in := 0.0
var said := 0.0               ## seconds until the rollers may be heard again
var home := {}                ## tower -> the way it was built
var views := {}               ## tower -> [what it reaches in each of the six ways, the one it has now]
var tw: Tween
const WORDS := {"wait": "20% faster", "range": "+1 reach", "can": "", "first": "first hit +100%"}
func lends_to(_x: Tower, _how: String, row: Dictionary) -> Dictionary:
	var l := [row.text]; for k: String in WORDS: if row.has(k): l.append(", ".join(row.can.map(func(c): return {"armor": "breaks armor", "sight": "sees the hidden"}.get(c, c))) if k == "can" else WORDS[k])
	row.dmg = row.get("dmg", 1.0) * (1.0 + num("harder")); l.insert(1, "+%d%% damage" % roundi((row.dmg - 1.0) * 100)); row.text = ", ".join(l); return row
func says() -> Array: return [["Towers on it", str(aboard().size())]] + ([["Turns", "no: soldiers live on it"]] if soldiers() else [])
## Soldiers come out of a door that must stay at the road.
func soldiers() -> bool: return aboard().any(func(x: Tower) -> bool: return x.d.kind == "summon")
func dusk() -> void:
	if tw: tw.kill()
	look_in = 0.0; said = 0.0; at = 0; goal = 0; home.clear(); views.clear(); pose(0.0); if soldiers(): return
	for x: Tower in aboard(): home[x] = x.side
func dawn() -> void:
	for x: Variant in home: if is_instance_valid(x): x.side = home[x]; x.aim_cells(g.w)
	home.clear(); views.clear(); at = 0; goal = 0; if tw: tw.kill()
	if not seen(): pose(0.0); return
	tw = t.create_tween(); tw.tween_method(pose, wrapf(face, -PI, PI), 0.0, 1.2).set_trans(Tween.TRANS_SINE)
## The hexagons a tower covers when the disc is turned by so many sixths.
func turned(x: Tower, k: int) -> Array[Vector2i]:
	var c := Hex.axial(t.foot[0]); var o: Array[Vector2i] = []; for v in x.foot: o.append(Hex.unaxial(c + Hex.spin(Hex.axial(v) - c, k)))
	return o
## What each of them reaches: reckoned anew when somebody has changed it (an upgrade in the night, a drum that begins).
func reckon(x: Tower) -> void:
	x.side = home[x]; x.aim_cells(g.w); var l := range(6).map(func(k: int) -> Dictionary: return Tower.cells_for(g.w, x.id, turned(x, k), (home[x] + k) % 6, x.base_range(), x.law)); views[x] = [l, l[at]]; set_view(x)
func set_view(x: Tower) -> void: views[x][1] = views[x][0][at]; x.cells = views[x][1]; x.side = (home[x] + at) % 6; x.alone = false
func step(dt: float) -> void:
	said -= dt; for x: Variant in home.keys(): if not is_instance_valid(x): home.erase(x); views.erase(x)
	if home.is_empty(): return
	for x: Tower in home: if not views.has(x) or not is_same(x.cells, views[x][1]): reckon(x)
	look_in -= dt; if look_in <= 0.0: look_in = LOOKS; look_round()
	var to := goal * STEP; if absf(angle_difference(face, to)) < 0.001: return
	pose(rotate_toward(face, to, dt * PACE)); var k := posmod(roundi(face / STEP), 6); if k == at: return
	at = k; for x: Tower in home: set_view(x)
## How much there is to do for all of them together if it looks that way.
func score(k: int) -> float:
	var n := 0.0
	for x: Tower in home: var m := 0; for f: Foe in g.foes: if m < 3 and views[x][0][k].has(f.cell) and not f.dead and Traits.may(x, f): m += 1; n += 1.0 if m == 1 else 0.4
	return n
func look_round() -> void:
	var now := score(goal); var best := goal; var most := now
	for k in 6: var n := score(k); if n > most + 0.01: most = n; best = k
	if most <= 0.0: best = ahead()          # nobody in anyone's reach yet: it turns towards the first who comes
	elif best != goal and most < now * BETTER: return
	if best == goal: return
	goal = best; if seen() and said <= 0.0: said = 3.0; t.play("fire"); g.sfx.play("stone", -20, 0.7); g.fx.dust(t.position + Vector3(0, 0.1, 0), 6, 0.2)
## The sixth in which most of them look at the nearest enemy.
func ahead() -> int:
	var f: Foe = null; var far := 240.0; for q: Foe in g.foes: if not q.dead and not q.hidden: var n := Vector2(q.at.x - t.position.x, q.at.z - t.position.z).length_squared(); if n < far: far = n; f = q
	if f == null: return goal
	var way := Vector2(f.at.x - t.position.x, f.at.z - t.position.z).normalized(); var best := goal; var most := -INF
	for k in 6:
		var n := 0.0; for x: Tower in home: n += Hex.front(x.d.shape, home[x] + k).dot(way)
		if n > most + 0.01: most = n; best = k
	return best
## The disc and all that stands on it, turned so far. The shots leave from there, so this is done without anybody looking, too. A head that already looks at somebody goes on looking at him.
func pose(a: float) -> void:
	face = a; var d := t.model.find_child("Disc", true, false) as Node3D if t.model else null; if d: d.rotation.y = -a
	for x: Tower in aboard():
		if not x.model or x.d.kind == "summon": continue
		var off := Vector3(x.position.x - t.position.x, 0.0, x.position.z - t.position.z); var was := x.model.rotation.y; var y: float = -home.get(x, x.side) * STEP - a; var p := off.rotated(Vector3.UP, -a) - off
		x.model.position = p; x.model.rotation.y = y; if x.men: x.men.position = p; x.men.rotation.y = y
		if not x.d.kind in ["bolt", "frost"]: for h: Node3D in (x.heads if x.heads.size() > 1 else [x.head] if x.head else []): h.rotation.y -= y - was
