"""Twin Turrets, the white tower that listens: two archers on two round turrets, a bent covered walk between them.
    python art/build.py sw16.py [--see=1,3,f.15]          python art/build.py trim_a.py --only=twin_turrets --check"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea import *
import humans1 as H1, archer as AR
C5 = [V((x, y, 0)) for x, y in shapes.centres("twin_turrets")]; TA, BEND, TC = C5[0], C5[2], C5[4]; IV, IVD = "f3ecdc", "d8cdb8"; SLT = ("6f86ad", "5f769f", "8398bd"); DECK = 1.28
FACE = math.degrees(math.atan2(.866, -.5))          # the men are made looking north; the game turns them
def way2(a, b): d = (b-a).normalized(); return (a+b)/2, math.degrees(math.atan2(d.y, d.x)), (b-a).length
def bowman(nm, at, par, seed):
    """An archer in a white hood; the bow in his left hand, drawn toward +Y."""
    k = 1.35; at = V(at); body = put(H1.man(seed, coat="royal"), at, (0, 0, 0), k); hood_ = put([ball(.105, (0, -.012, .700), lambda p, n: mul("cloth_white", 1.08 if n.z > 0 else .85), (1, 1.02, 1.0), 2), aim(cone(.075, .16, (0, 0, 0), "cloth_white", 7, bevel=0), (0, -.06, .74), (0, -1, .15)), ball(.070, (0, .050, .680), "skin", (.95, .75, 1.0), 1), lathe([(.165, 0), (.09, .13), (.07, .15)], (0, 0, .50), lambda p, n: mul("cloth_white", .95 if n.z > 0 else .8), 10, bevel=0), torus(.163, .012, (0, 0, .503), "gold", seg=10, sides=4)]+[aim(lathe([(.045, 0), (.052, .28), (.04, .28)], color="leather", sides=6, bevel=0), (.06, -.13, .30), (.3, -.15, 1))]+[tube([(.10+.02*i, -.15, .55), (.12+.025*i, -.16, .68)], [.008, .014], "cloth_white", 4) for i in range(3)], at, (0, 0, 0), k); W = lambda p: at+V(p)*k
    o = pivot(join(body+hood_, nm), at); parent(o, par); s, h = V((-.13, .02, .545)), V((-.10, .40, .56)); b, tip = AR.bow_long(); b = put(b, h, (0, 0, 0), .92); tip *= .92; y0 = -.16*.92
    L = pivot(join(put(H1.limb(s, (-.15, .20, .52), h)+b+[tube([h+V((0, y0, tip)), h+V((0, y0-.02, 0)), h+V((0, y0, -tip))], [.006]*3, "fffaf0", 4)], at, (0, 0, 0), k), nm+"Bow"), W(s)); parent(L, o)
    s2, h2 = V((.13, .0, .545)), V((-.06, .20, .56)); R = pivot(join(put(H1.limb(s2, (.17, .16, .50), h2)+[tube([h2, h2+V((-.03, .42, 0))], [.010, .010], "e4c288", 5), aim(cone(.024, .07, (0, 0, 0), "f4f6fa", 4, bevel=0, kind="metal"), h2+V((-.03, .42, 0)), (-.05, 1, 0))], at, (0, 0, 0), k), nm+"Arm"), W(s2)); parent(R, o); return o, L, R, W(h+V((0, .12, 0)))
def turret(p, seed, n=9):
    b = [round_wall(.80, .70, 0, DECK, 4, 7, seed, .06, c=IV, low="marble_shade", lo=True), lathe([(.70, DECK-.06), (.84, DECK), (.84, DECK+.07), (0, DECK+.07)], color=lambda q, n: mul(IVD, 1.12 if n.z > .4 else .8), sides=20, bevel=0), hoop(.845, DECK+.035, .045, 20, 0, "gold", .015)]
    b += [at_ang(merlon(.24, .13, .24 if i % 2 else .14, IV, seed+i), .75, 360*i/n, DECK+.06) for i in range(n)]
    return put(b, p)
def arcade(a, b, seed):
    m, yaw, l = way2(a, b); l -= 1.12; w = .92; L = [ring_wall([(-l/2, -w/2), (l/2, -w/2), (l/2, w/2), (-l/2, w/2)], None, 0, .80, 3, .60, seed, IV, "marble_shade", lo=True)]; n = 4
    for s in (1, -1):
        for i in range(n):          # dark low arches with a light rim
            x = l*(i+.5)/n-l/2; mb = MB(); A = arch(.30, .50, 4); mb.face([V((x+u, s*(w/2+.034), z+.03)) for u, z in A], "3b4258", (0, s, 0)); L.append(mb.obj()); P = [V((x+u, s*(w/2+.04), z+.03)) for u, z in A]; L.append(tube(sorted(P, key=lambda q: q.x) if False else P+[P[0]], [.026]*(len(P)+1), IVD, 4))
    L += gable_list(w, l+.20, .80, .46, seed); return put(L, m, (0, 0, yaw))
def gable_list(w, l, z, h, seed): r = gable_roof(w, l, z, h, 3, .40, .09, seed, SLT, "gold", gable="plaster", fin=False); return r if isinstance(r, list) else [r]
def twin_turrets():
    S = "twin_turrets"; F = []
    for a, b in ((TA, BEND), (BEND, TC)): m, yaw, l = way2(a, b); F += put([cbox((l, 1.24, .08), (0, 0, 0), mix("stone", "marble_shade", .5), ch=.03)], m, (0, 0, yaw))
    F += [lathe([(.90, 0), (.90, .06), (.86, .09), (0, .09)], p, mix("stone", "marble_shade", .55), 18, bevel=0) for p in (TA, BEND, TC)]; foot = join(F, "Foot")
    B = turret(TA, 1)+turret(TC, 21)+arcade(TA, BEND, 5)+arcade(BEND, TC, 9)+put([round_wall(.66, .62, 0, 1.0, 3, 6, 13, .04, c=IV, low="marble_shade", lo=True)]+(lambda r: r if isinstance(r, list) else [r])(tiled_roof(.80, 1.0, .72, 0, 3, .36, seed=6, colors=SLT)), BEND)
    for p, d in ((TA, FACE), (TC, FACE)): B += put(put([cbox((.30, .03, .52), (0, 0, 0), "royal", ch=.01), cbox((.34, .035, .05), (0, 0, .50), "gold", ch=.008, kind="metal"), star(.09, .035, .03, 4, "gold")], (0, .0, 0)) if False else [cbox((.30, .035, .46), (0, 0, .55), "royal", ch=.01), cbox((.36, .05, .05), (0, 0, 1.0), "gold", ch=.008, kind="metal"), cbox((.30, .04, .05), (0, 0, .53), "gold", ch=.008, kind="metal")], p+rot(d-90, "Z") @ V((0, .80, 0)), (0, 0, d-90))
    base = join(B, "Base"); h1, l1, r1, m1 = bowman("Head", TA+UP*(DECK+.07), base, 1); h2, l2, r2, m2 = bowman("Head2", TC+UP*(DECK+.07), base, 2); empty("Muzzle", m1, h1); empty("Muzzle2", m2, h2)
    pn, kp = pennant(BEND+UP*2.16, .50, .19, 3, base, T=3.0, c="cloth_white", trim="gold", ang=20); pole = join([tube([BEND+UP*1.6, BEND+UP*2.30], [.024, .016], "wood_light", 5), ball(.036, BEND+UP*2.31, "gold", detail=1, kind="metal")], "Pole"); parent(pole, base); empty("Muzzle3", BEND+rot(FACE-90, "Z") @ V((0, .55, 1.62)), base)
    L = []
    for a, b in ((TA, BEND), (BEND, TC)):
        m, yaw, l = way2(a, b)
        for s in (1, -1):
            for x in (-.58, 0, .58): L += put([lathe([(.15, 0), (.13, .03), (0, .06)], color="royal", sides=12, bevel=0), torus(.15, .022, (0, 0, .01), "gold", seg=12, sides=4), ball(.04, (0, 0, .05), "gold", detail=1, kind="metal")], m+rot(yaw, "Z") @ V((x, s*.50, .64)), (-90*s, 0, yaw))
    lv2 = join(L, "Lv2"); parent(lv2, base); L = []
    for i, p in enumerate((TA, TC)):          # no roof: from above it would hide the men. Gold on the battlements, a tall white banner behind each of them
        for k in range(9): a = 40*k; L.append(at_ang(aim(cone(.10, .13, (0, 0, 0), "gold", 4, bevel=0, kind="metal", spin=.5), (0, 0, 0), UP), .75, a, DECK+(.30 if k % 2 else .20)) if False else place(cone(.095, .13, (0, 0, 0), "gold", 4, bevel=0, kind="metal", spin=.5), p+polar_(.75, a, DECK+(.30 if k % 2 else .20)), (0, 0, 0)))
        q = p+polar_(.60, FACE+180, DECK+.06); mb = MB(); s_ = rot(FACE, "Z") @ V((0, 1, 0)); o_ = rot(FACE, "Z") @ V((1, 0, 0)); L += [tube([q, q+UP*1.75], [.032, .022], "wood_light", 6), ball(.06, q+UP*1.79, "gold", detail=1, kind="metal"), tube([q+UP*1.62-s_*.30, q+UP*1.62+s_*.30], [.02, .02], "gold", 5, "metal")]
        for o in (1, -1):
            f = lambda u, z: q+UP*z+s_*u+o_*(.03+.006*o); mb.face([f(-.26, 1.60), f(.26, 1.60), f(.26, 1.00), f(0, .82), f(-.26, 1.00)], ["cloth_white"]*5, o_*o); mb.face([f(-.26, 1.00), f(-.26, 1.06), f(0, .88), f(0, .82)], "gold", o_*o); mb.face([f(.26, 1.00), f(.26, 1.06), f(0, .88), f(0, .82)], "gold", o_*o)
        L += [mb.obj(), aim(star(.13, .05, .05, 4, "royal", kind="vc"), q+UP*1.28+o_*.04, o_) if False else ball(.10, q+UP*1.28+o_*.035, "royal", (.4, 1, 1), 1)]
    lv3 = join(L, "Lv3"); parent(lv3, base); T, TI = .66, 3.0
    fire = {}; idle = dict(kp)
    for i, (h, l, r) in enumerate(((h1, l1, r1), (h2, l2, r2))): fire[r] = {"loc": soft([(0, (0, 0, 0)), (.10, (.03, -.12, 0)), (.14, (.04, -.14, 0)), (.17, (.07, -.22, .02)), (.34, (.05, -.24, .10)), (.50, (0, -.02, 0)), (T, (0, 0, 0))], T, 1)}; fire[l] = {"rot": soft([(0, (0, 0, 0)), (.14, (-3, 0, 0)), (.18, (9, 0, 0)), (.34, (0, 0, 0)), (T, (0, 0, 0))], T, 1)}; idle[l] = {"rot": soft([(0, (0, 0, 0)), (.9+.5*i, (-6, 0, 0)), (2.0, (0, 0, 0)), (TI, (0, 0, 0))], TI, 3)}
    fire.update({o: {"rot": [(T*k/8, v) for k, (_, v) in enumerate(kp[o]["rot"])]} for o in kp}); built(S, idle, fire, T, TI)
polar_ = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
def sheaf(p, head, c="cloth_white", n=6, l=.50): return [tube([V(p)+polar_(.045, 60*i), V(p)+polar_(.09, 60*i, l)], [.011, .011], "e4c288", 4) for i in range(n)]+[(aim(cone(.030, .10, (0, 0, 0), "9fb0c4", 4, bevel=0, kind="metal"), V(p)+polar_(.09, 60*i, l), UP) if head else tube([V(p)+polar_(.08, 60*i, l-.12), V(p)+polar_(.09, 60*i, l+.02)], [.030, .024], c, 4)) for i in range(n)]
def twin_turrets_trim(T):
    m = {}; z = DECK+.07; back = rot(FACE-90, "Z"); m["A1"] = []
    for p in (TA, TC):
        for a in (120, 240): q = p+polar_(.86, FACE+a, DECK-.32); m["A1"] += [lathe([(.10, 0), (.13, .10), (.13, .40), (.11, .42)], q, lambda x, n: mul("cloth_white", 1.05 if n.z > .3 else .88), 9, bevel=0), torus(.132, .018, q+UP*.36, "gold", seg=9, sides=4)]+sheaf(q+UP*.22, False, "royal", 6, .40)
    q = BEND+UP*1.50+polar_(.34, 200); m["B1"] = [tube([q-UP*.12, q+UP*1.25], [.030, .020], "wood_light", 6)]
    for i, c in enumerate(("cloth_white", "gold", "cloth_white")):
        f = MB(); a = q+UP*(1.16-.30*i)
        for o in (1, -1): f.face([a+V((x, .006*o, y)) for x, y in ((0, 0), (-.40, -.06), (-.30, -.12), (-.40, -.19), (0, -.24))], [c, mul(c, .92), mul(c, .85), mul(c, .92), c], (0, o, 0))
        m["B1"].append(f.obj())
    m["A2"] = []
    for p in (TA, TC):
        q = p+polar_(1.0, FACE, .02) if False else p+polar_(.92, FACE+62, .10); b, h = AR.bow_long(); m["A2"] += put(put(b, (0, 0, 0), (0, 0, 0), 1.35), q+UP*.72, (0, 0, FACE+62-90))
    m["B2"] = []
    for a, b in ((TA, BEND), (BEND, TC)):
        d, yaw, l = way2(a, b)
        for s in (1, -1): q = d+rot(yaw, "Z") @ V((.28*s, s*.60, .06)); m["B2"] += sheaf(q, True, n=6, l=.62)+[torus(.085, .020, q+UP*.30, "iron", seg=9, sides=4)]
    old = set(bpy.data.objects); par = empty("_p"); bowman("Third", BEND+UP*1.72, par, 3); bpy.context.view_layer.update(); L = [o for o in bpy.data.objects if o not in old and o.type == "MESH"]
    for o in L: w = o.matrix_world.copy(); o.parent = None; o.data.transform(Matrix.Translation(BEND) @ Matrix.Rotation(math.radians(FACE-90), 4, "Z") @ Matrix.Translation(-BEND) @ w); o.matrix_world = Matrix.Identity(4)
    bpy.data.objects.remove(par); q = BEND+UP*1.72; m["A3"] = L+[lathe([(.42, 0), (.42, .06), (0, .06)], BEND+UP*1.66, "wood_light", 10, bevel=0)]+[rail(q+polar_(.36, 45+90*k), q+polar_(.36, 45+90*k, 1.12), .045, .045, "wood_light", k) for k in range(4)]+[lathe([(.52, 0), (.30, .16), (0, .46)], q+UP*1.10, lambda x, n: mul("gold", 1.1 if n.z > .5 else .95), 10, bevel=0, kind="metal")]
    m["B3"] = []
    for p in (TA, TC):
        P = [p+polar_(.92, FACE+a, DECK-.06-.22*abs(math.sin(math.radians(a*3)))) for a in range(150, 331, 12)]; m["B3"] += [tube(P, [.055]*len(P), ROPE[1], 6)]+[ball(.075, x-UP*.12, "stone", detail=1) for x in P[::3]]
    return m
TRIMS = dict(twin_turrets=twin_turrets_trim)
if __name__ == "__main__": run(globals(), ["twin_turrets"])
