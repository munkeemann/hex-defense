class_name Skills
## The commander's tree (Commanders.ALL, tree). What is bought stands in Game.skills and is kept with the day (Game.save).
## "" if it can be bought now, else the reason in words.
static func why_not(g: Node3D, id: String) -> String:
	if id in g.skills: return "Learned"
	if g.state != g.BUILD: return "Only by day"
	var b := Commanders.before(g.commander, id); if b != "" and not b in g.skills: return "First: %s" % Commanders.skill(g.commander, b).name
	var h := Alliance.why_not_skill(g, id); if h != "": return h
	return g.short_of(cost(g, id))
## What it costs today: less after some wagers (Wager).
static func cost(g: Node3D, id: String) -> Dictionary:
	var c: Dictionary = Commanders.skill(g.commander, id).cost.duplicate(); if g.run: for k: String in c: c[k] = Wager.off(c[k], g, "skills")
	return c
static func learn(g: Node3D, id: String) -> bool:
	if Commanders.skill(g.commander, id).is_empty() or why_not(g, id) != "": return false
	g.pay(cost(g, id)); g.skills.append(id); g.uphold(); Diary.say("skill", {"id": id}); g.hud.changed(); return true
## Those that can be bought at this moment.
static func can_learn(g: Node3D) -> Array: return Commanders.open_skills(g.commander).map(func(s): return s.id).filter(func(id): return why_not(g, id) == "")
const TOWER_GOLD := 100          ## what a small tower costs, or two
static func to_spare(g: Node3D) -> bool: return can_learn(g).any(func(id): return g.workers <= 0 or g.res.gold >= cost(g, id).gold + TOWER_GOLD)
const FOR_TOWERS := ["dmg", "wait", "range", "splash", "slow", "vs", "can", "finish"]
## Those that hold for towers, as rows for Tower.laws.
static func laws(g: Node3D) -> Array:
	var o := []
	for id: String in g.skills:
		var s := Commanders.skill(g.commander, id); if s.is_empty() or not FOR_TOWERS.any(func(k): return s.does.has(k)): continue
		var r: Dictionary = s.does.duplicate(true); r.name = s.name; r.text = s.text; r.skill = id; if not r.has("tier") and not r.has("who"): r.all = true
		o.append(r)
	return o
const FARTHEST := ["vigil"]          ## he and his ally may both have one of these: the better one counts
## The number of everything else, e.g. number(g, "mend", 0); without the skill: other.
static var _said := {}        ## what the skills of now have said already: asked at every blow, and in every step by whoever does something of his own
static var _of := []          ## [the skills, who leads, who leads the scene, the allies]
static func number(g: Node3D, what: String, other: float) -> float:
	if _of.is_empty() or _of[0] != g.skills or _of[1] != g.commander or _of[2] != Commanders.now or _of[3] != Commanders.allies: _of = [g.skills.duplicate(), g.commander, Commanders.now, Commanders.allies.duplicate(true)]; _said.clear()
	var n: float = _said.get(what, INF); if n == INF: n = look_up(g, what); _said[what] = n
	return other if is_nan(n) else n
static func look_up(g: Node3D, what: String) -> float:
	var o := NAN
	for id: String in g.skills:
		var d: Dictionary = Commanders.skill(g.commander, id).get("does", {}); if not d.has(what): continue
		if not what in FARTHEST: return d[what]
		o = d[what] if is_nan(o) else maxf(o, d[what])
	return o
