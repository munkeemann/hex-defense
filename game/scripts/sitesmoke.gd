extends "res://scripts/runsmoke.gd"
## Neutral sites in the real game, with real clicks and keys: new land brings one, a tower claims it, what it opens is built, undone, kept, loaded, tried again and left behind: --sitesmoke (tools/sites.sh play). The scene starts anew several times: `step` says how far we are.
static var kept_ := {}
func run() -> void:
	g = get_parent(); await get_tree().process_frame; await get_tree().process_frame; bad = bad_; bot = load("res://scripts/bot.gd").new(); bot.g = g; bot.rng.seed = 5; bot._sees.clear(); step += 1
	match step:
		1: Sites.told = ["anvil", "watch"]; Run.forget(); start(int(arg("seed", "4")))
		2: await claimed()
		3: await loaded()
		4: await elsewhere()
		5: ok(Sites.held.is_empty() and Commanders.lent.is_empty() and g.commander == "thane" and g.run.grow.sites, "a new valley of the Thane begins with nothing held"); await thane(); Run.forget(); print("SITE SMOKE failures: ", bad); get_tree().quit(mini(bad, 1))
	bad_ = bad; bot.free()
func sites_() -> Array: return Sites.all(g).map(func(p): return [p.site.kind, p.site.cells])
func flag(p: Grow.Piece) -> bool: return g.growth.wonders.get_node("Piece%d/Site/Flag" % p.index).visible
## Where an archer may stand beside it, those that the mouse sees well first.
func beside(p: Grow.Piece) -> Array: var l: Array = Sites.rim(p.site).keys().filter(func(v): return g.why_not("archer", v) == ""); l.sort_custom(func(a, b): return a.y > b.y); return l
func shut(p: Grow.Piece, what: String) -> void:
	ok(p.site.cells.all(func(v): return g.w.blocked(v) and g.w._shut[g.w._id[v]] == -1 and ["archer", "farm", "raise", "lower"].all(func(k): return g.why_not(k, v) != "")), "%s: nobody walks, builds or digs on the %s" % [what, p.site.kind])
	ok(range(g.gates.size()).all(func(i): return not g.way(i).any(func(v): return v in p.site.cells)), "%s: no road leads over it" % what)
	var n: Node3D = g.growth.wonders.get_node_or_null("Piece%d/Site" % p.index); ok(n != null and absf(n.position.y - g.board.y_of(p.site.cells[0])) < 0.02 and Vector2(n.position.x, n.position.z).distance_to(Hex.middle(p.site.cells)) < 0.02 and n.visible and n.scale.is_equal_approx(Vector3.ONE), "%s: it stands on its ground, in its full size" % what)
func land_comes(day_: int) -> Grow.Piece:
	g.day = day_; g.collect(); g.morning_land(); ok(await until(func(): return g.growth.choice != null, 40.0), "new land is asked for"); await chosen(); ok(g.run.pieces[-1].site != {}, "it brings a site: %s" % [g.run.pieces[-1].site.get("kind")]); return g.run.pieces[-1]
## The bar with one card more still lies between the portrait and the horn, whatever the site has opened.
func bar(what: String) -> void:
	g.hud.deal(); await wait(0.3); var free: float = g.hud.horn.get_global_rect().position.x - g.hud.portrait.get_global_rect().end.x; var w: float = g.hud.deck.get_global_rect().size.x; ok(w <= free, "%s: the bar is %.0f wide, there are %.0f for it, with %s" % [what, w, free, ids()])
func rich() -> void: g.workers = 12; for k in Data.RES: g.res[k] = 5000
func ids() -> Array: return Hud.tower_ids(4)
func claimed() -> void:
	await wait(0.4); var p := await land_comes(2); shut(p, "grown"); rich(); g.rank = 4; g.hud.deal(); g.hud.changed(); ok(not flag(p) and not "volcano" in ids(), "nobody holds it, the bar does not know the Volcano Forge")
	var v: Vector2i = beside(p)[0]; await tap(KEY_1); if g.tool != "archer": g.hold("archer")
	await click(v); await wait(0.2); ok(g.towers.has(v) and Sites.held == ["anvil"] and flag(p) and "volcano" in ids(), "a click builds an archer beside it, and it is held: %s" % [Sites.held])
	await tap(KEY_ESCAPE); g.hold(""); g.hud.tier = 4; g.hud.deal(); g.hud.changed(); await tap(KEY_8); ok(g.tool == "volcano", "its key takes it in the hand: '%s'" % g.tool)
	await bar("the Marshal")
	g.remove(v); await wait(0.1); ok(Sites.held.is_empty() and g.tool == "" and not flag(p) and not "volcano" in ids() and not g.hud.cards.has("volcano"), "undone the same moment: the flag, the card and what the hand held are gone ('%s')" % g.tool)
	ok(not g.use("volcano", v), "and nobody builds it without the site")
	g.use("archer", v); var at := spot("volcano", p); ok(at and g.use("volcano", at[0], at[1]), "held again: a Volcano Forge is built at %s" % [at]); var t: Tower = g.tower_at(at[0]); await wait(0.3)
	var purse: Dictionary = g.res.duplicate(); g.remove(v); ok(g.towers.has(v) and Sites.held == ["anvil"] and g.res == purse, "undoing the archer of today would leave the forge for nothing: first the forge"); t.day = -1
	g.remove(v); ok(Sites.held.is_empty() and g.towers.has(at[0]), "a forge of yesterday stays when the archer goes"); var l: int = t.lvl; g.upgrade(t, "a"); ok(t.lvl == l + 1, "and can still be made better")
	g.pick(at[0]); await wait(0.1); ok(g.hud.info_box.is_visible_in_tree(), "its panel opens"); g.pick(g.NOWHERE); kept_.volcano = at[0]
	bot._sees.clear(); bot.build("good"); if not Sites.held: rich(); g.use("archer", beside(p)[0])          # the bot has spent it all
	ok(Sites.held == ["anvil"], "claimed once more"); g.workers = maxi(g.workers, 1); kept_.now = picture(); kept_.sites = sites_(); kept_.held = Sites.held.duplicate(); g.anew({"load": true})
## Away from the site, where it strikes at most of their road.
func spot(id: String, p: Grow.Piece) -> Array:
	var best := []; var most := 0; var road := {}; for i in g.gates.size(): for v in g.way(i): road[v] = true
	for v: Vector2i in g.w.h:
		if Hex.dist(v, p.site.cells[0]) < 6 or not range(1, 6).any(func(d): return road.has(v + Vector2i(0, d)) or road.has(v - Vector2i(0, d)) or road.has(v + Vector2i(d, 0))): continue
		for c in 6: if g.why_not(id, v, c) == "": var n: int = Tower.cells_for(g.w, id, Hex.stand(Data.shape(id), v, c), c, Data.TOWERS[id].range).keys().filter(func(u): return road.has(u)).size(); if n > most: most = n; best = [v, c]
	return best
func loaded() -> void:
	await wait(0.4); var now := picture(); for k in kept_.now: ok(now[k] == kept_.now[k], "taken up again: the same %s" % k)
	ok(sites_() == kept_.sites and Sites.held == kept_.held and "volcano" in ids(), "the same site, still held: %s" % [Sites.held]); var p: Grow.Piece = g.run.pieces[1]; shut(p, "taken up again"); ok(flag(p) and g.towers.has(kept_.volcano), "its flag flies, the forge stands")
	# a night that is lost: the morning comes back, and with it what was held then
	g.hp = 100.0; rich(); g.morning = g.save(); for t: Tower in g.towers.values(): if t.foot.any(func(u): return Sites.rim(p.site).has(u)): g.remove(t.cell)
	ok(Sites.held.is_empty() and not flag(p), "given up by day"); await tap(KEY_SPACE); await wait(0.3); ok(g.state in [g.DUSK, g.NIGHT], "the horn"); g.restore(g.morning); await wait(0.3); ok(g.state == g.BUILD and Sites.held == ["anvil"] and flag(p) and "volcano" in ids(), "the day tried again: held as in that morning")
	var bare: Dictionary = g.save(); bare.towers = []; g.restore(bare); await wait(0.1); ok(Sites.held.is_empty() and not flag(p) and not "volcano" in ids(), "a morning without towers: nothing is held"); shut(p, "put back"); g.restore(g.morning); await wait(0.1)
	# a whole night at speed, with both sites held
	var q := await land_comes(4); shut(q, "grown twice"); shut(p, "grown twice"); ok(Sites.held == ["anvil"], "new land takes nothing away"); rich(); g.use("archer", beside(q)[0]); ok(Sites.held.size() == 2 and flag(q), "both are held: %s" % [Sites.held]); bot._sees.clear(); bot.build("good"); g.hp = 100.0; await night("a night with both"); g.hp = maxf(g.hp, 50.0)
	if g.state == g.LAND: await chosen()
	ok(Sites.held.size() == 2 and flag(p) and flag(q), "in the morning both are still held"); g.anew()
func elsewhere() -> void:
	await wait(0.4); ok(g.run == null and Sites.held.is_empty() and Commanders.lent.is_empty() and Sites.all(g).is_empty(), "the first valley knows no sites"); if g.hud.modal(): g.hud.close()
	Sites.told = ["star"]; Commanders.picked = "thane"; Run.forget(); bad_ = bad; g.anew({"seed": 7, "commander": "thane"})
func thane() -> void:
	await wait(0.4); var p := await land_comes(2); rich(); g.rank = 4; shut(p, "the Thane"); var first: String = Hud.tower_ids(1).filter(func(id): return Data.size(id) == 1)[0]; var l: Array = Sites.rim(p.site).keys().filter(func(v): return g.why_not(first, v) == "")
	ok(l and g.use(first, l[0]) and Sites.held == ["star"], "his %s claims the star" % first); await bar("the Thane"); var id: String = Commanders.lent[0] if Commanders.lent else ""; ok(id == "colossus" or id == "cathedral", "it opens the %s" % id); var at := spot(id, p); ok(at and g.use(id, at[0], at[1]), "and he builds it"); for i in 2: g.upgrade(g.tower_at(at[0]), "a")
	g.hp = 100.0; await night("a night of the Thane with a borrowed tower"); ok(g.tower_at(at[0]) != null and g.tower_at(at[0]).dealt > 0.0, "it struck for %d" % g.tower_at(at[0]).dealt)
