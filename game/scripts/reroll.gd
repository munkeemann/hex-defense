class_name Reroll
## The floor under a choice of three, and the one time a morning one may ask for three others (Data.REROLL). Everything follows from the seed, the day and what the run has written down (Run.luck): who loads, or plays the day again, finds the same three, before and after.
##   luck.seen = the decrees shown so far   luck.lay = [day, the three that lie there]   luck.rolled = the day of the last reroll   luck.rolls = how many there were in this run (each is dearer)
## The land has a floor of its own (Grow._deal: one strong, one rich) and remembers what was passed over itself (Grow.passed). Allies are never dealt anew: there are not three others.
static func price(r: Run) -> int: return Data.REROLL.gold + Data.REROLL.more * int(r.luck.get("rolls", 0))
static func done(r: Run) -> bool: return r.luck.get("rolled", -1) == r.g.day

# ------------------------------------------------------------------ the decrees
## Is it of use on this morning: does it speak of something that stands, or that he may build today? What speaks of no building always is; High Ground wants somebody up there or ground to dig (that is always there).
static func fits(r: Run, k: String) -> bool:
	var d: Dictionary = Data.DECREES[k]; if not d.has("who"): return true
	return d.who.any(func(id): return Data.WORKS.has(id) or r.g.towers.values().any(func(t): return t.id == id) or id in Commanders.towers(r.commander) and Data.TOWERS.has(id) and Data.tier(id) <= r.g.rank_for(id))
## All that may lie there on the morning after n nights.
static func pool(r: Run, n: int) -> Array:
	return Data.DECREES.keys().filter(func(k): return not k in r.decrees and n + 1 >= Data.DECREES[k].get("from", 0) and n + 1 <= Data.DECREES[k].get("until", 99) and (Run.suits(k, r.commander) or r.allies.any(func(a): return a.day <= n and Data.DECREES[k].get("who", []).any(func(t): return t in Alliance.lends(a.who)))))
static func mixed(r: Run, n: int, salt: int) -> Array: var rng := RandomNumberGenerator.new(); rng.seed = hash([r.seed_, salt, n]); return Run.shuffled(pool(r, n), rng)
## If none of the three is of use, the last one makes room for one that is.
static func floored(r: Run, n: int, three: Array, never := []) -> Array:
	if three.is_empty() or three.any(func(k): return fits(r, k)): return three
	var l := fresh(r, mixed(r, n, 37).filter(func(k): return fits(r, k) and not k in three and not k in never)); if l: three = three.duplicate(); three[-1] = l[0]
	return three
## Those he has not been shown yet come first: what the floor or a reroll brought forward does not come a second time while there are others (luck.seen).
static func fresh(r: Run, l: Array) -> Array: var seen: Array = r.luck.get("seen", []); return l.filter(func(k): return not k in seen) + l.filter(func(k): return k in seen)
static func show(r: Run, l: Array) -> void:
	var seen: Array = r.luck.get("seen", []).duplicate(); for k in l: if not k in seen: seen.append(k)
	r.luck.seen = seen; r.luck.lay = [r.g.day, l.duplicate()]
## The three of this morning. Once dealt they are written down, or whoever builds a tower and loads would find others.
static func morning(r: Run) -> Array:
	var lay: Array = r.luck.get("lay", []); if lay and lay[0] == r.g.day and lay[1].all(func(k): return Data.DECREES.has(k) and not k in r.decrees): return lay[1].duplicate()
	var o := r.dealt(r.g.day, r.decrees); var seen: Array = r.luck.get("seen", []); var l := mixed(r, r.g.day, 43).filter(func(k): return not k in seen and not k in o)
	for i in o.size(): if o[i] in seen and l: o[i] = l.pop_front()
	o = floored(r, r.g.day, o); if o: show(r, o)
	return o
## Three others, [] if there are not so many.
static func others(r: Run) -> Array:
	var l := fresh(r, mixed(r, r.g.day, 41).filter(func(k): return not k in r.asked)); return floored(r, r.g.day, l.slice(0, 3), r.asked) if l.size() >= 3 else []
static func can(r: Run) -> bool: return r.asked.size() == 3 and not done(r) and others(r).size() == 3
static func decrees(r: Run) -> bool:
	if not can(r) or r.g.res.gold < price(r): return false
	var o := others(r); Diary.say("reroll", {"what": "decree", "gold": price(r), "passed": r.asked.duplicate(), "now": o}); pay(r); r.asked = o; show(r, o); return true

# ------------------------------------------------------------------ the land
## May he ask for other land? Known as soon as the three others are worked out (Run.spare): then nobody pays for what does not exist, and nobody waits.
static func can_land(r: Run) -> bool: return not done(r) and r.spare_ready()
static func land(r: Run) -> bool:
	if done(r) or r.g.res.gold < price(r): return false
	var was: PackedStringArray = r.laid if r.laid else r.grow.offers(); Diary.say("reroll", {"what": "land", "gold": price(r), "passed": Array(was)}); pay(r); r.grow.pass_over(was); r.g.morning = r.g.save(); r.keep(r.g.morning, true); return true          # written down at once: who leaves now finds the others

## The gold is gone for good: this day played again begins without it, too.
static func pay(r: Run) -> void:
	var n := price(r); r.g.pay({"gold": n}); if r.g.morning.has("res") and r.g.morning.get("day", -1) == r.g.day and r.g.state != r.g.LAND: r.g.morning.res.gold = maxi(r.g.morning.res.gold - n, 0)
	r.luck.rolls = int(r.luck.get("rolls", 0)) + 1; r.luck.rolled = r.g.day

# ------------------------------------------------------------------ the button: at the decrees in the window, at the land beside the cards (Choose)
static func button(h: Hud, par: Node, what: Callable) -> Button:
	var r: Run = h.g.run; var b := h.button(par, "", 20, "slim"); var q := h.row(b, 7); q.name = "Row"; h.text(q, "Three others", 20, h.PALE, h.serif); var l := h.price(q, "gold", price(r), 20, 24); l.name = "Price"
	b.custom_minimum_size.x = q.get_combined_minimum_size().x + 76; q.position = Vector2(52, 7); b.disabled = r.g.res.gold < price(r); h.afford(l, not b.disabled); var since := Time.get_ticks_msec()
	b.pressed.connect(func(): if Time.get_ticks_msec() - since > 600: what.call()); return b          # the window opens while he plays: an N that was meant for the board of damage must not cost him gold
