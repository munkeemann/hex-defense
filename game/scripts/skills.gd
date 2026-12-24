class_name Skills
## The commander's tree (Commanders.ALL, tree). What is bought stands in Game.skills and is kept with the day (Game.save).
## "" if it can be bought now, else the reason in words.
static func why_not(g: Node3D, id: String) -> String:
	if id in g.skills: return "Learned"
	if g.state != g.BUILD: return "Only by day"
	var b := Commanders.before(g.commander, id); if b != "" and not b in g.skills: return "First: %s" % Commanders.skill(g.commander, b).name
	return g.short_of(Commanders.skill(g.commander, id).cost)
static func learn(g: Node3D, id: String) -> bool:
	if Commanders.skill(g.commander, id).is_empty() or why_not(g, id) != "": return false
	g.pay(Commanders.skill(g.commander, id).cost); g.skills.append(id); g.uphold(); Diary.say("skill", {"id": id}); g.hud.changed(); return true
## Those that can be bought at this moment.
static func can_learn(g: Node3D) -> Array: return Commanders.skills(g.commander).map(func(s): return s.id).filter(func(id): return why_not(g, id) == "")
const FOR_TOWERS := ["dmg", "wait", "range", "splash", "slow", "vs", "can"]
## Those that hold for towers, as rows for Tower.laws.
static func laws(g: Node3D) -> Array:
	var o := []
	for id: String in g.skills:
		var s := Commanders.skill(g.commander, id); if s.is_empty() or not FOR_TOWERS.any(func(k): return s.does.has(k)): continue
		var r: Dictionary = s.does.duplicate(true); r.name = s.name; r.text = s.text; r.skill = id; if not r.has("tier") and not r.has("who"): r.all = true
		o.append(r)
	return o
## The number of everything else, e.g. number(g, "mend", 0); without the skill: other.
static func number(g: Node3D, what: String, other: float) -> float:
	for id: String in g.skills: var d: Dictionary = Commanders.skill(g.commander, id).get("does", {}); if d.has(what): return d[what]
	return other
