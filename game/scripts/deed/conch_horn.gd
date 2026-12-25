extends Deed
## Conch Horn: one long note, and the few of them nearest to the castle tumble back along their road (Tide.throw_back). Whoever has been thrown just now is left alone until he can be thrown again; who stands firm only hears it.
func firm(f: Foe) -> bool: return f.woes.get("throws", 0) >= Tide.SHARE.size()
func prey() -> Array:
	var l := all_in_reach(true).filter(func(f): return Tide.loose(f) or firm(f)); l.sort_custom(func(a, b): return firm(b) and not firm(a) or firm(a) == firm(b) and a.progress() < b.progress()); return l.slice(0, t.many())
func aims() -> Foe: var l := prey(); return l[0] if l else null
func fires(_f: Foe) -> void:
	for f: Foe in prey(): strike(f); if not f.dead: Tide.throw_back(g, f, num("push"))
	if not seen(): return
	var at := t.eye(); var look := t.front(); g.sfx.play("horn", -13, 1.35); g.fx.wave(t, at, Color(0.62, 0.94, 0.96, 0.42), 9.0, 2.0 + t.base_range() * 1.6, 1.1, 0.12, 0.3)
	for i in 3: g.fx.ring(at + Vector3(look.x, 0.05, look.y) * (0.5 + i * 0.9), Color(0.75, 0.97, 1.0, 0.8), 0.45 + i * 0.35, 0.35 + i * 0.08)
