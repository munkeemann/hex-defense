"""Four green towers of the Druid: Wild Hives, Elven Treewalk, Vine Serpent, Hundred-Eyed Peacock; and the coil of vines that holds an enemy.
    python art/build.py sw18.py [--only=wild_hives] [--see=1,3,f.2]          python art/build.py trim_a.py --only=wild_hives --check"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sw17 import *
# ================================================================ 5 the Wild Hives
WB = [(-2.05, 2.05, .34), (-1.5, 1.73, .36), (-.55, 1.22, .42), (.02, .80, .46), (.03, 0, .40), (0, -.80, .46), (.60, -1.24, .40), (1.5, -1.73, .34), (2.02, -2.02, .30)]
H1, H2 = V((.02, .84, 2.18)), V((.02, -.84, 2.18))
def hive(p, k=1.0, face=0):
    """A hive woven of straw rope, hung from its top at p; its mouth looks to face (0 = +Y)."""
    p = V(p); L = []; R_ = [.10, .22, .33, .42, .48, .50, .49, .44, .36, .25]; mb = MB(); N = 16
    for j, r in enumerate(R_):
        z = -.10-.118*j
        for i in range(N):          # every coil a round rope, stitched aslant
            a, b = P2*i/N, P2*(i+1)/N; c = ("e6b04a", "d2953a", "f0c86a")[(i+j*2) % 3]; P = lambda a, q, h: V((math.cos(a)*q, math.sin(a)*q, z+h)); o = V((math.cos((a+b)/2), math.sin((a+b)/2), 0)); da = .10
            mb.face((P(a, r, .062), P(b, r, .062), P(b+da*.5, r+.045, 0), P(a+da*.5, r+.045, 0)), [mul(c, .72), mul(c, .72), mul(c, 1.12), mul(c, 1.02)], o+UP*.5); mb.face((P(a+da*.5, r+.045, 0), P(b+da*.5, r+.045, 0), P(b, r-.005, -.062), P(a, r-.005, -.062)), [mul(c, 1.0), mul(c, 1.0), mul(c, .5), mul(c, .5)], o-UP*.5)
    mb.face([V((math.cos(P2*i/N)*.25, math.sin(P2*i/N)*.25, -1.22)) for i in range(N)], "7a5020", -UP); L.append(mb.obj()); L.append(lathe([(0, -1.20), (.24, -1.19)]+[(r*.985, -.10-.118*j) for j, r in list(enumerate(R_))[::-1]]+[(0, -.06)], (0, 0, 0), lambda p, n: mul('b07a2c', .85), N, bevel=0)); L.append(tube([(0, 0, .10), (0, 0, -.12)], [.05, .11], lit("b07a30"), 8)); L.append(torus(.10, .030, (0, 0, .02), "7a4f28", seg=10, sides=4, kind="vc"))
    L += [aim(cyl(.150, .05, (0, 0, -.02), "2a170c", sides=12, bevel=0), (0, .47, -.84), (0, 1, 0)), aim(torus(.160, .038, (0, 0, 0), "f3cf7c", seg=13, sides=5, kind="vc"), (0, .505, -.84), (0, 1, 0)), prism([(-.17, 0), (.17, 0), (.12, .17), (-.12, .17)], .035, (0, .46, -1.03), lit("9a6a3a"), (-78, 0, 0), 0)]
    for x, z in ((-.24, -.42), (-.155, -.42), (-.197, -.345), (-.28, -.345), (-.112, -.345), (-.24, -.27)): L.append(aim(cyl(.043, .05, (0, 0, -.02), "ffcf4a", sides=6, bevel=0, kind="glow_window"), (x, .37+.14*(-z)*1.1+.03, z-.10), (x*.8, 1, .25)))          # a piece of comb that shows
    return put(L, p, (0, 0, face), k)
def bee(p, yaw=0, k=1.0):
    L = [ball(.050, (0, .045, 0), "3a2410", (.9, .8, .9), 1), ball(.062, (0, -.02, 0), "f7bf32", (.9, 1.0, .9), 1), ball(.055, (0, -.075, 0), "33200e", (.85, .7, .85), 1), ball(.040, (0, -.115, 0), "f7bf32", (.8, .9, .8), 1)]; mb = MB()
    for s in (1, -1): mb.face((V((s*.02, .01, .045)), V((s*.10, .03, .09)), V((s*.11, -.03, .09)), V((s*.03, -.03, .05))), "c9d8ea", UP); mb.face((V((s*.02, .01, .045)), V((s*.10, .03, .09)), V((s*.11, -.03, .09)), V((s*.03, -.03, .05))), "dfe8f4", -UP)
    return put(L+[mb.obj()], p, (0, 0, yaw), k)
def wild_hives():
    S = "wild_hives"; foot = join(floor(S, near_line(WB, .5, .85), .10, 9, 36, 9, 3, 5, 5), "Foot"); R = random.Random(2)
    B = [bark(WB, [(0, .20), (.12, .27), (.35, .33), (.6, .34), (.85, .25), (1, .17)], 18, 46, 5, .48, deep=.16)]; base = join(B, "Base"); X = []
    for i in range(9): a = P2*i/9; X.append(cone(.045, .24, V(WB[0])+V((-.02, .02, 0))+V((math.cos(a)*.11*.5, math.cos(a)*.11*.86, math.sin(a)*.13)), "e2c08a", 4, bevel=0)); aim(X[-1], X[-1].location, (-.86, .5, .1*(i % 3)))          # the broken end is pale splinters
    for h in (H1, H2):          # two boughs, forked, that hold the hive between them
        for s in (1, -1): X.append(bark([V((h.x+s*.12, h.y, .60)), V((h.x+s*.66, h.y-.10, 1.05)), V((h.x+s*.74, h.y-.10, 1.70)), V((h.x+s*.42, h.y-.04, 2.22)), h+V((s*.05, 0, .16))], [.15, .13, .105, .085, .055], 9, 18, int(h.y*3+s)+9, .45, ends=(False, False))); q = V((h.x+s*.66, h.y-.10, 1.98)); e = q+V((s*.22, -.05, .30)); X.append(bark([q, e], [.055, .02], 6, 4, 3, .3, ends=(False, False))); X += clump(e, .19, int(s+h.y*2)+50, 26, size=.15)
        X += clump(h+V((0, -.06, .30)), .21, int(h.y*5)+70, 28, size=.15)
    for i, (x, y, z) in enumerate(((1.72, -1.42, .48), (1.45, -2.18, .46), (2.02, -1.92, .52), (-1.2, 1.95, .50), (-1.55, 1.30, .48), (.62, -.20, .40), (.42, .10, .30))): q = min((V(p) for p in WB), key=lambda p: (p-V((x, y, z))).length); X.append(bark([q, V((x, y, z+.05))], [.075, .022], 6, 5, i, .4, ends=(False, False))); X += clump(V((x, y, z+.08)), .21, i+3, 26, size=.15, core=i < 4)
    X += shroom((-.72, 1.40, .72), .08, .10)+[shelf(V((-.10, -.10, .42)), (-1, 0, 0)), shelf(V((-.06, .16, .34)), (-1, .1, 0), .10)]; tw = join(X, "Boughs"); parent(tw, base); hv = []
    for n, h in (("", H1), ("2", H2)): o = pivot(join(hive(h), "Hive"+n), h); parent(o, base); empty("Muzzle"+n, h+V((0, .62, -.84)), base); hv.append(o)
    bs = []
    for k in (0, 1): L = []; h = (H1, H2)[k]; [L.extend(bee(h+V((math.cos(a)*(.68+.10*(i % 2)), math.sin(a)*(.68+.10*(i % 2)), -.95+.17*((i*3) % 5))), math.degrees(a), 1.15)) for i, a in enumerate(P2*j/6+k for j in range(6))]; o = pivot(join(L, "Bees"+("2" if k else "")), h); parent(o, base); bs.append(o)
    kp = flag((-1.72, 1.98, .50), base, 4.0, 150, .75); L = []
    for i, u in enumerate((.10, .22, .36, .50, .64, .78, .90)): q = line(WB, 40)[int(u*40)]; L += [flowers(q+V((.10*(-1)**i, .05, .20)), 5, .13, .13, ("fff2d8", "f0d050", "f2a0bd")[i % 3], i), fern(q+V((-.14*(-1)**i, -.05, .16)), .20, 6, .12, seed=i)]
    for h in (H1, H2): L += [torus(.285, .040, h-UP*.20, "c0472c", seg=16, sides=5, kind="vc"), torus(.455, .030, h-UP*1.06, "c0472c", seg=18, sides=5, kind="vc")]
    l2 = join(L, "Lv2"); parent(l2, base); L = []
    for h in (H1, H2):
        L += clump(h+V((0, -.08, .42)), .30, int(h.y*9)+4, 36, ("f0ca58", "e3b23c", "c2df6a", "a4d056"), .17)+[torus(.12, .034, h+UP*.05, "gold", seg=12, sides=5)]
        for s in (1, -1): L += lamp_(h+V((s*.70, -.08, -.32)), 1.2, .16)
    l3 = join(L, "Lv3"); parent(l3, base); F = .7; w = lambda ph, A: [(4*i/8, (A*math.sin(P2*i/8+ph), A*.7*math.cos(P2*i/8+ph), 0)) for i in range(9)]
    turn = lambda T, n: [(T*i/12, (0, 0, n*360*i/12)) for i in range(13)]
    idle = {**kp, hv[0]: {"rot": w(0, 2.2)}, hv[1]: {"rot": w(2.2, 2.2)}, bs[0]: {"rot": turn(4.0, 1), "loc": [(4*i/8, (0, 0, .05*math.sin(P2*i/4))) for i in range(9)]}, bs[1]: {"rot": turn(4.0, -1), "loc": [(4*i/8, (0, 0, .05*math.cos(P2*i/4)-.05)) for i in range(9)]}}
    fire = {hv[k]: {"rot": soft([(0, (0, 0, 0)), (.10, (-9, 0, 5*(1-2*k))), (.22, (10, 0, -4*(1-2*k))), (.36, (-5, 0, 2)), (.52, (2, 0, 0)), (F, (0, 0, 0))], F), "scale": soft([(0, 1), (.10, (1.06, 1.06, .95)), (.22, (.97, .97, 1.04)), (F, 1)], F)} for k in (0, 1)}
    fire.update({b: {"rot": turn(F, 1-2*k), "scale": soft([(0, 1), (.15, (1.25, 1.25, 1.05)), (F, 1)], F)} for k, b in enumerate(bs)}); built(S, idle, fire, F, 4.0)
def wild_hives_trim(T):
    m = {}
    for n, h in (("A1_Hive", H1), ("A1_Hive2", H2)):
        L = []; at = lambda a, z, r: h+V((math.cos(a)*r, math.sin(a)*r, z))
        for z, r, s in ((-.34, .43, 0), (-.62, .545, 1)):
            mb = MB(); N = 22
            for i in range(N): a, b = P2*i/N, P2*(i+1)/N; za, zb = (z+(.055 if (i+j) % 2 else -.055) for j in (0, 1)); mb.face((at(a, za+.045, r), at(b, zb+.045, r), at(b, zb-.045, r+.01), at(a, za-.045, r+.01)), ["d2452a", "d2452a", "8f2416", "8f2416"], V((math.cos((a+b)/2), math.sin((a+b)/2), 0)))
            L.append(mb.obj())
        m[n] = L
    m["B1"] = []
    for i, u in enumerate((.06, .15, .27, .40, .47, .56, .68, .80, .93)): q = line(WB, 40)[int(u*40)]+V((.13*(-1)**i, .10*(-1)**(i//2), .22)); m["B1"] += [x for j in range(3) for x in rose(q+polar(.11, 120*j+i*40, .06+.05*j), polar(.5, 120*j, 1), .105, ("5a86e8", "7fa6f6", "4468cc")[(i+j) % 3])]+[tuft(q-UP*.06, .15, 6, .05, seed=i)]
    q = V((.55, -1.22, .60)); h = q+V((.42, .42, 1.02)); m["A2"] = [bark([q, q+V((.34, .20, .55)), q+V((.40, .36, 1.02)), h+UP*.05], [.085, .070, .055, .03], 7, 12, 4, .4, ends=(False, False))]+clump(h+UP*.10, .16, 9, 20, size=.13)+hive(h, .60)
    m["B2"] = []; q = V((.62, .42, .08))
    for k, (h, a, l) in enumerate(((H1, 80, .34), (H1, 110, .22), (H1, 20, .40), (H2, 78, .28), (H2, 112, .38), (H2, 160, .24))): p = h+polar(.31, a, -1.18); m["B2"].append(lathe([(0, 0), (.055, .05), (.045, .12), (.022, .20), (.030, l+.03), (0, l+.05)], p-UP*l, "f6a51e", 7, kind="glow_window", bevel=0))
    m["B2"] += [lathe([(.10, 0), (.20, .05), (.25, .16), (.21, .16), (.17, .09), (0, .07)], q, lit("9a6a3a"), 12, bevel=0), cyl(.205, .02, q+UP*.115, "ffb52e", sides=12, bevel=0, kind="glow_window"), tube([q+V((.10, -.10, .12)), q+V((.24, -.26, .42))], [.018, .024], "d2a870", 5)]
    q = V((-1.12, 1.52, .98)); Q = [ball(.17, (0, .14, .02), lambda p, n: mul("4a2c14", 1.2 if n.z > .3 else .9), detail=2), worm([(0, .04, 0), (0, -.14, .02), (0, -.40, -.03), (0, -.62, -.12)], [.11, .19, .16, .03], lambda u, a: col("f7bf32") if int(u*7) % 2 == 0 else col("3a2110"), 10, 14), torus(.11, .025, (0, .14, .17), "gold", seg=10, sides=4)]+[aim(cone(.030, .12, (0, 0, 0), "gold", 4, bevel=0, kind="metal"), polar(.105, 72*i+90)+V((0, .14, .18)), polar(.25, 72*i+90, 1)) for i in range(5)]
    for s in (1, -1):
        mb = MB(); W = (V((s*.06, .0, .16)), V((s*.34, .10, .34)), V((s*.48, -.08, .36)), V((s*.34, -.30, .28)), V((s*.08, -.10, .16))); [mb.face(W, ["cfe0f4", "f4f8ff", "ffffff", "e6eefa", "cfe0f4"], UP*o) for o in (1, -1)]; Q += [mb.obj(), ball(.050, (s*.085, .25, .07), "17100a", detail=1), tube([(s*.05, .27, .12), (s*.10, .40, .22), (s*.13, .44, .16)], [.014, .011, .018], "33200e", 4)]+[tube([(s*.10, y, -.08), (s*.24, y+.03, -.10), (s*.26, y+.04, -.25)], [.020, .016, .008], "33200e", 4) for y in (.08, -.06, -.18)]
    m["A3"] = put(Q, q, (0, 0, -15), 1.15)
    q = V((1.92, -1.30, .05)); m["B3"] = [bark([q-UP*.1, q+V((.05, .03, .5)), q+V((-.03, .02, 1.05))], [.065, .055, .045], 7, 9, 6, .25, ends=(False, True))]; P = [prism([(-.34, -.13), (.26, -.13), (.42, 0), (.26, .13), (-.34, .13)], .055, (0, .05, .82), lit("c59a5e"), (0, 0, 0), 0)]+[ball(.055, (-.10+.07*i, .085, .82), ("f7bf32", "33200e")[i % 2], (1, .35, 1.1-.15*i), 1) for i in range(3)]
    for z in (.07, -.07): mb = MB(); [mb.face((V((-.08, .092, .86)), V((.02, .092, .97)), V((.09, .092, .94)), V((.0, .092, .86))), "ffffff", V((0, o, 0))) for o in (1, -1)]; P.append(mb.obj())
    m["B3"] += put(P, q, (0, 8, 25), 1.05); return m
# ================================================================ 6 the Elven Treewalk
WD = V((.8660, -.5, 0)); WN = V((.5, .8660, 0))
deck = lambda s, o=0.0, up=0.0: WD*s+WN*o+UP*(1.36-.26*(1-(s/2.6)**2)+up)          # a point on the bridge: s along it -2.6 .. 2.6, o to its front
BLOSSOM = ("ffe2b0", "ffb347", "f58f2a", "ffcf7a")
def elven_treewalk():
    S = "elven_treewalk"; ends = [WD*3.36, WD*-3.36]; roots = []; R = random.Random(12)
    for e, k in ((ends[0], 0), (ends[1], 180)):
        for i, (a, l) in enumerate(((-30, .55), (25, .80), (75, .84), (150, .95), (205, .95), (280, .84), (330, .80))): a += k; roots.append(bark([e+polar(.24, a, .42), e+polar(.46, a+5, .17), e+polar(l, a-6, -.04)], [.16, .10, .025], 7, 8, i, .7, ends=(False, False)))
    foot = join(floor(S, lambda x, y: .8 if abs(V((x, y, 0)).dot(WN)) < .75 else .5, .09, 12, 40, 9, 4, 5, 4)+roots, "Foot"); X = []; TT = []
    for e, s in ((ends[0], 1), (ends[1], -1)):
        X.append(bark([e-UP*.05, e+V((.03*s, .02, .6)), e+V((-.02*s, 0, 1.4)), e+V((.05*s, .04, 2.15))], [(0, .46), (.2, .36), (.6, .31), (1, .24)], 16, 24, 6+s, .46, deep=.17, ends=(False, False)))
        for i, (a, l, z) in enumerate(((70, .55, 2.45), (190, .50, 2.40), (300, .55, 2.42))): X.append(bark([e+UP*(1.75+.1*i), e+polar(l*.6, a, z-.25), e+polar(l, a, z)], [.14, .10, .04], 8, 9, i+s, .4, ends=(False, False))); X += clump(e+polar(l*.92, a, z+.10), .36, 10*i+s, 36, BLOSSOM if i == 1 else LEAVES, .23)
        X += clump(e+UP*2.62, .40, 77+s, 44, ("ffcf7a", "ffb347", "79b04a", "ffe2b0"), .23); q = 90 if s > 0 else 270; X += [shelf(e+polar(.36, a_+q, z), polar(1, a_+q), .13) for a_, z in ((-20, .60), (-8, .82))]
        N = 12; o = WD*(s*2.72); mb = MB()          # a round landing about the trunk
        for i in range(N): a, b = P2*i/N, P2*(i+1)/N; f = lambda a, r, z: e+V((math.cos(a)*r, math.sin(a)*r, z)); c = ("c2935c", "8f6238", "d0a46c", "a87846")[i % 4]; mb.face((f(a, .30, 1.36), f(a, .66, 1.36), f(b, .66, 1.36), f(b, .30, 1.36)), [mul(c, .8), mul(c, 1.1), c, mul(c, .75)], UP); mb.face((f(a, .66, 1.36), f(b, .66, 1.36), f(b, .64, 1.28), f(a, .64, 1.28)), mul(c, .55), f((a+b)/2, 1, 0)-e); mb.face((f(a, .66, 1.28), f(b, .66, 1.28), f(b, .3, 1.28), f(a, .3, 1.28)), mul(c, .4), -UP)
        X.append(mb.obj()); X += [tube([e+polar(.30, a, .95), e+polar(.60, a, 1.29)], [.045, .035], lit(BARK), 5) for a in (45, 135, 225, 315)]
    base = join(X, "Base"); P = []; n = 25
    for i in range(n):          # planks, each a little askew
        s = -2.62+5.24*i/(n-1); w = .50+R.uniform(-.05, .05); t = .085; c = R.choice(("b98a56", "a87846", "c99b64", "9a6c40")); q = lambda a, o, u: deck(s+a, o, u); j = R.uniform(-.03, .03); U = (q(-t+j, -w, 0), q(t+j, -w, 0), q(t-j, w, 0), q(-t-j, w, 0)); D = [x-UP*.05 for x in U]; mb = MB(); mb.face(U, [mul(c, 1.1), mul(c, .92), mul(c, 1.05), mul(c, .9)], UP); mb.face(D, mul(c, .45), -UP); [mb.face((U[k], U[(k+1) % 4], D[(k+1) % 4], D[k]), mul(c, .62), (U[k]+U[(k+1) % 4])/2-(U[0]+U[2])/2) for k in range(4)]; P.append(mb.obj())
    rope = lambda L, r=.026: tube(L, [r]*len(L), lambda p, n: mul("d8b980", 1.12 if n.z > 0 else .78), 5)
    for o in (.47, -.47):
        P.append(rope([deck(-2.62+5.24*i/16, o, -.03) for i in range(17)], .034)); P.append(rope([deck(-2.62+5.24*i/16, o*1.04, .40-.05*math.sin(math.pi*((i/4) % 1))) for i in range(17)]))
        P += [tube([deck(s, o, -.06), deck(s, o*1.05, .47)], [.030, .022], lit(BARKL), 5) for s in (-2.62, -1.31, 0, 1.31, 2.62)]+[rope([deck(s, o, 0), deck(s, o*1.04, .37)], .014) for s in (-2.18, -1.75, -.87, -.44, .44, .87, 1.75, 2.18)]
        for i, s in enumerate((-2.2, -1.5, -.8, .8, 1.5, 2.2)): f = MB(); [leaf(f, deck(s+R.uniform(-.2, .2), o*1.08, .36-R.uniform(0, .16)), (WN*o+UP*.3).normalized(), V((R.uniform(-.4, .4), R.uniform(-.4, .4), -1)), .13, R.choice(LEAVES)) for _ in range(6)]; P.append(f.obj())
    sp = pivot(join(P, "Span"), (0, 0, 1.3)); parent(sp, base); X = []
    for s, o in ((-1.45, .72), (-1.45, -.72), (1.45, .72), (1.45, -.72), (0, .78), (0, -.78)): g = WD*s+WN*o; X += [rope([deck(s*.92, .47*(1 if o > 0 else -1), -.03), g.lerp(deck(s, 0, 0), .35)+WN*o*.05, g+UP*.16], .022), tube([g+WN*o*.10-UP*.05, g+UP*.24], [.055, .035], lit(BARK), 6), torus(.05, .022, g+UP*.15, "d8b980", seg=8, sides=4, kind="vc")]
    mo = join(X, "Moorings"); parent(mo, base); E = []
    for i, s in enumerate((0, 1.14, -1.14, 2.20, -2.20)): E.append(elf("" if i == 0 else str(i+1), deck(s, .10, 0), -30, sp, .84, False, i+1, (HOOD, "5c7030", "3f6f4a", "6b7f3a", "456a52")[i]))
    kp = flag(ends[1]+V((.10, .14, 2.2)), base, 4.0, 150, .95); L = []
    for i in range(13): s = -2.4+4.8*i/12; f = MB(); [leaf(f, deck(s+.07*j, .53, .42-.05*abs(j)), (WN+UP*.4).normalized(), WD*j*.6-UP, .15, ("f0ca58", "e3b23c", "ffe08a")[(i+j) % 3], kind="metal") if False else leaf(f, deck(s+.07*j, .53, .42-.05*abs(j)), (WN+UP*.4).normalized(), WD*j*.6-UP, .15, ("f0ca58", "e3b23c", "ffe08a")[(i+j) % 3]) for j in (-1, 0, 1)]; L.append(f.obj())
    for e, s in ((ends[0], 1), (ends[1], -1)): L += [torus(.375-.02*i, .030, e+UP*(.92+.10*i), "gold", seg=16, sides=5) for i in (0, 1)]+clump(e+polar(.44, 120+90*s, 2.30), .25, 5+s, 34, ("f0ca58", "e3b23c", "c2df6a"), .16)
    l2 = join(L, "Lv2"); parent(l2, base); L = []
    for e, s in ((ends[0], 1), (ends[1], -1)):
        for i in range(11): a = i*137.5; q = math.sqrt((i+.5)/11); L += rose(e+polar(.72*q, a, 2.99-.42*q*q), polar(q, a, 1.1), .12, ("fff0f4", "ffffff", "ffdce6")[i % 3])
        L += lamp_(e+polar(.60, 30 if s > 0 else 210, 2.28), 1.4, .20)+lamp_(e+polar(.58, 270 if s > 0 else 90, 2.24), 1.4, .18)
    for s in (-1.7, -.57, .57, 1.7): L += lamp_(deck(s, .50, .42), 1.05, .05)
    l3 = join(L, "Lv3"); parent(l3, base); F = .7; idle = {**kp, sp: {"rot": [(4*i/8, tuple(WD*(1.2*math.sin(P2*i/8)))) for i in range(9)], "loc": [(4*i/8, (0, 0, .012*math.sin(P2*i/4))) for i in range(9)]}}; fire = {sp: {"loc": soft([(0, (0, 0, 0)), (.20, (0, 0, -.03)), (.34, (0, 0, .02)), (F, (0, 0, 0))], F)}}
    for i, e in enumerate(E): idle.update(elf_idle(e, 4.0, i*1.3)); fire.update(elf_keys(e, F, .15, .035*i))
    built(S, idle, fire, F, 4.0, reach=.6)
def elven_treewalk_trim(T):
    m = {}; ends = [WD*3.36, WD*-3.36]; m["A1_Span"] = [x for s in (-1.70, -.60, .55, 1.68, 2.45) for x in quiver_(deck(s, -.53, .10), 1.0, lean=(0, 0, 30))+[tube([deck(s, -.53, .40), deck(s, -.49, .42)], [.03, .03], "d8b980", 4)]]; m["B1"] = []
    for e, s in ((ends[0], 1), (ends[1], -1)): q = e+WN*.40+UP*1.40; m["B1"] += [tube([q-WD*.34+UP*z, q+WD*.34+UP*z], [.030]*2, lit(BARKL), 5) for z in (.12, .62)]+[x for j in (-1, 0, 1) for x in put(bow(1.05), q+WD*(.22*j)+WN*.06+UP*.42, (0, 0, -30), 1.0)]
    m["A2_Span"] = []
    for s in (-1.8, -.62, .62, 1.8): q = deck(s, .30, -.42); m["A2_Span"] += [tube([deck(s, .30, -.05), q+UP*.14], [.012]*2, "d8b980", 4), ball(.145, q, "bcd8ff", detail=2, kind="glow_magic" if "glow_magic" in bpy.data.materials else "glow_window"), torus(.150, .018, q, "metal" if False else "aab8cc", seg=14, sides=4), cone(.09, .08, q+UP*.12, "8a9ab8", 8, bevel=0, kind="metal")]+[torus(.150, .013, q, "aab8cc", (90, 0, a), seg=14, sides=4) for a in (0, 90)]
    q = ends[1]+polar(.72, 20, .10); H = [tube([(0, 0, 0), (-.05, 0, .45), (-.10, 0, .92), (.02, 0, 1.08), (.16, 0, 1.00), (.30, 0, 1.08), (.40, 0, 1.00)], [.050, .042, .038, .036, .034, .036, .020], "c2cede", 7, "metal"), tube([(0, 0, 0), (.20, 0, .36), (.36, 0, .72), (.40, 0, 1.00)], [.060, .055, .045, .034], "aebbd0", 7, "metal")]+[tube([(.03+.055*i, 0, .09+.105*i), (-.055+.065*i, 0, 1.00-.02*abs(i-2))], [.006]*2, "f6f9ff", 3) for i in range(6)]+[ball(.05, (-.10, 0, .95), "gold", kind="metal", detail=1)]; m["B2"] = put(H, q, (-10, 0, -20), 1.0)
    s_ = set(bpy.data.objects); par = empty("_p"); m["A3"] = []
    for i, (s, o) in enumerate(((1.0, 1), (-1.0, 1))): q = WD*s*3.36+WN*.62*o+UP*1.62; m["A3"] += [cyl(.30, .06, q-UP*.06, lit("b98a56"), sides=12, bevel=0), torus(.30, .024, q-UP*.03, "d8b980", seg=14, sides=4, kind="vc"), tube([q-UP*.06, q-WN*.34-UP*.42], [.055, .07], lit(BARK), 6)]; elf(str(6+i), q, -30, par, .84, True, 6+i, "3f7f6a", True)
    bpy.context.view_layer.update(); L = [o for o in bpy.data.objects if o not in s_ and o.type == "MESH" and o not in m["A3"]]
    for o in L: w = o.matrix_world.copy(); o.parent = None; o.data.transform(w); o.matrix_world = Matrix.Identity(4)
    m["A3"] += L; q = ends[0]+WN*.30+UP*.86; K = [worm([(0, 0, .0), (0, .16, .06), (0, .34, -.02), (0, .52, -.12)], [.15, .17, .125, .080], lambda u, a: mix("ffffff", "d8d2c4", .5-.5*a), 10, 9), ball(.045, (0, .60, -.13), "4a3a34", (1.2, .8, .9), 1), cyl(.24, .06, (0, -.06, 0), lit(BARKL), sides=12, bevel=0)]; aim(K[-1], (0, -.04, .02), (0, 1, 0))
    for s in (1, -1): K += [ball(.026, (s*.135, .26, .07), "1c2430", detail=1), prism([(0, -.04), (.20, .0), (0, .05)], .03, (s*.12, .10, .14), "efe8da", (0, -20*s if s > 0 else 20, 0 if s > 0 else 180), 0)]+[tube(P, r, "gold", 6, "metal") for P, r in (([(s*.07, .10, .18), (s*.20, .06, .42), (s*.42, .08, .62), (s*.46, .16, .88)], [.034, .030, .024, .004]), ([(s*.20, .06, .42), (s*.18, .18, .62), (s*.22, .24, .74)], [.024, .020, .004]), ([(s*.33, .07, .55), (s*.56, .12, .66), (s*.64, .18, .82)], [.022, .018, .004]))]
    m["B3"] = put(K, q, (0, 0, -30), 1.05); return m
# ================================================================ 7 the Vine Serpent
SP = [(-3.98, 3.42, .62), (-3.72, 2.95, .28), (-3.05, 2.55, .34), (-2.38, 2.10, .52), (-2.18, 1.30, .66), (-2.12, .50, .46), (-1.50, -.22, .40), (-.75, -.42, .58), (0, .04, .74), (.75, .38, .58), (1.55, .10, .42), (2.18, -.46, .50), (2.28, -1.30, .72), (2.30, -2.05, .62), (2.72, -2.52, .62), (3.12, -2.70, .86)]
SR = [(0, .03), (.05, .16), (.16, .34), (.35, .45), (.62, .48), (.82, .44), (.93, .36), (1, .34)]
HD = V((3.12, -2.70, .86)); HY = -120          # the end of the neck, and where the head looks: along the last bend
def plait(P, R, n=88, many=5, turns=7.0, seed=1, c=(("6d7f35", "93a548"), ("5c4a2a", "8a6f40"), ("4f7a34", "79a848"), ("7a6236", "a88a52"), ("5f8a3a", "8fbd55")), sides=6, thick=.52):
    """A body plaited of vines that wind round each other."""
    L = line(P, n); F = []; s0 = None; out = []
    for i, p in enumerate(L): d = (L[min(i+1, n)]-L[max(i-1, 0)]).normalized(); s = (d.cross(UP) if s0 is None else s0-d*s0.dot(d)).normalized(); s0 = s; F.append((p, s, s.cross(d), float(smooth(R, i/n)[0])))
    for k in range(many):
        Q = []; r = []
        for i, (p, s, w, q) in enumerate(F): a = P2*(k/many+turns*i/n); Q.append(p+(s*math.cos(a)*1.12+w*math.sin(a)*.92)*q*.62); r.append(max(.004, q*thick*(1+.08*math.sin(i*1.7+k))))
        out.append(tube(Q, r, lambda p, m, c=c[k]: tone(mix(mul(c[0], .72), c[1], max(0, min(1, .5+.55*m.z+.5*noise.noise(p*4)))), .05, .4), sides))
    return out, F
def coat(F, n, R, size=.24, c=LEAVES, lo=.06, hi=.97, back=1.0):
    """Heart-shaped leaves on its back, one over the other like scales, their tips to the tail."""
    mb = MB(); N = len(F)-1
    for i in range(n):
        u = lo+(hi-lo)*i/n; j = min(N-1, int(u*N)); p, s, w, q = F[j]; d = (F[max(0, j-2)][0]-F[min(N, j+2)][0]).normalized(); a = math.radians(90+(-58, 0, 58, -30, 30)[i % 5]*back); w = -w if w.z < 0 else w; o = (s*math.cos(a)+w*math.sin(a)).normalized(); z = size*(.55+.9*q); leaf(mb, p+o*q*1.13, (o+d*-.25).normalized(), d+o*.10, z*R.uniform(.9, 1.15), tone(mul(R.choice(c), .85+.25*o.z), .06, .5, R))
    return mb.obj()
def vine_serpent():
    S = "vine_serpent"; foot = join(floor(S, lambda x, y: max(.42, near_line(SP, .7, .6)(x, y)), .10, 15, 44, 16, 6, 9, 5), "Foot"); R = random.Random(3); B, F = plait(SP, SR); B.append(coat(F, 150, R))
    for i in range(14): p, s, w, q = F[6+6*i]; o = (s*(1 if i % 2 else -1)+UP*.5).normalized(); P = [p+o*q*.95, p+o*(q+.16)+UP*.06, p+o*(q+.22)+UP*.22, p+o*(q+.12)+UP*.27]; B.append(tube(P, [.030, .022, .014, .004], lit("8fbd55"), 4))
    for i in range(9): p, s, w, q = F[5+9*i]; B += rose(p+UP*(q*1.02)+s*(.14*(-1)**i), UP+s*(.4*(-1)**i), .19+.02*(i % 3), ("ffb347", "ffd9a0", "f58f2a")[i % 3])          # it is in flower, in amber
    base = join(B, "Base"); hd = put(serpent_head(), (0, 0, 0), (0, 0, HY-0), 1.0); nk = join(put(hd, HD, (0, 0, 0), 1.0), "Neck"); pivot(nk, HD); parent(nk, base); jaw = pivot(join(put(put(serpent_jaw(), (0, 0, 0), (0, 0, HY), 1.0), HD, (0, 0, 0), 1.0), "Jaw"), HD+rot(HY, "Z") @ V((0, .12, -.06))); parent(jaw, nk); f_ = rot(HY, "Z") @ V((0, 1, 0)); empty("Muzzle", HD+f_*1.0+UP*.05, nk)
    kp = flag((-3.30, 2.02, .05), base, 4.0, 160, .95); L = []
    for i in range(9): p, s, w, q = F[9+9*i]; L += rose(p+UP*(q*1.05)+s*(.10*(-1)**i), UP+s*(.3*(-1)**i), .17, ("fff2d8", "ffe08a", "ffd0b0")[i % 3])+[flowers(p+UP*q*.9-s*(.2*(-1)**i), 3, .10, .10, "fff2d8", i)]
    l2 = join(L, "Lv2"); parent(l2, base); L = []
    for i in range(7): p, s, w, q = F[14+10*i]; d = (F[15+10*i][0]-F[13+10*i][0]).normalized(); C = [p+(s*math.cos(a)*1.10+(-w if w.z < 0 else w)*math.sin(a)*1.02)*(q*1.20) for a in (P2*j/14 for j in range(15))]; L.append(tube(C, [.040]*15, "gold", 5, "metal")); L.append(ball(.085, p+UP*(q*1.24), "ffb84a", (1, 1, .8), 1, kind="glow_window"))
    l3 = join(L+[coat(F, 46, random.Random(8), .26, ("f0ca58", "e3b23c", "c2df6a"), .10, .95, .55)], "Lv3"); parent(l3, base); T = .8
    ax = lambda x, z=0: tuple(rot(HY, "Z") @ V((x, 0, z))); go = lambda a, h: tuple(f_*a+UP*h); idle = {**kp, nk: {"rot": [(4*i/8, tuple(V(ax(3*math.sin(P2*i/8), 7*math.sin(P2*i/8+1))) )) for i in range(9)], "loc": [(4*i/8, (0, 0, .03*math.sin(P2*i/8))) for i in range(9)]}, jaw: {"rot": [(4*i/8, ax(-4-4*math.sin(P2*i/4))) for i in range(9)]}, base: {"scale": [(4*i/8, (1, 1, 1+.018*math.sin(P2*i/8))) for i in range(9)]}}
    fire = {nk: {"rot": soft([(0, (0, 0, 0)), (.18, ax(24)), (.30, ax(-14)), (.42, ax(-6)), (T, (0, 0, 0))], T), "loc": soft([(0, (0, 0, 0)), (.18, go(-.22, .20)), (.30, go(.30, -.10)), (.42, go(.18, 0)), (T, (0, 0, 0))], T)}, jaw: {"rot": soft([(0, (0, 0, 0)), (.20, ax(-38)), (.30, ax(-30)), (.36, ax(0)), (T, (0, 0, 0))], T)}, base: {"scale": soft([(0, 1), (.18, (1, 1, 1.05)), (.32, (1, 1, .96)), (T, 1)], T)}}
    built(S, idle, fire, T, 4.0, reach=.6)
def serpent_head():
    """A wedge of old root with bark for skin, amber eyes under heavy brows, a beard of moss. It looks to +Y."""
    H = [bark([(0, -.22, -.02), (0, .06, .04), (0, .34, .07), (0, .66, .02), (0, .96, -.05)], [.36, .42, .40, .27, .13], 14, 14, 21, .40, deep=.15, ends=(False, False)), ball(.13, (0, .97, -.05), lambda p, n: mul(BARKL, 1.05 if n.z > 0 else .75), (1.1, .8, .75), 1)]
    for s in (1, -1):
        H += [ball(.105, (s*.285, .46, .205), "ffb02a", (.75, 1, .95), 2, kind="glow_eye"), prism([(-.016, -.075), (.016, -.075), (.016, .075), (-.016, .075)], .03, (s*.358, .50, .215), "1c120a", (0, 0, s*-64), 0), bark([(s*.10, .70, .22), (s*.27, .52, .33), (s*.40, .30, .33), (s*.50, .04, .42)], [.045, .080, .070, .015], 7, 9, 3+s, .3, ends=(False, False)), bark([(s*.16, .10, .38), (s*.26, -.18, .62), (s*.22, -.40, .74), (s*.30, -.55, .92)], [.065, .050, .036, .008], 6, 9, 8+s, .2, ends=(False, False)), ball(.022, (s*.06, 1.05, .0), "23150c", detail=1)]
        f = MB(); [leaf(f, V((s*.40, -.02-.10*i, .10+.10*i)), V((s*.7, -.2, .7)).normalized(), V((s*.8, -.8, -.1)), .30-.03*i, LEAVES[i % 4]) for i in range(4)]; H.append(f.obj())
        H += [cone(.032, .13, (s*.13, .86, -.10), "f6ead0", 4, bevel=0)]; aim(H[-1], H[-1].location, (0, .1, -1))
    f = MB(); R = random.Random(4); [leaf(f, V((R.uniform(-.24, .24), .02+.10*(i//4)*.8-.2, .40+R.uniform(-.03, .03))), V((0, .2, 1)).normalized(), V((R.uniform(-.4, .4), -1, .1)), .22, R.choice(LEAVES)) for i in range(16)]; H.append(f.obj()); return H
def serpent_jaw():
    J = [bark([(0, .05, -.20), (0, .40, -.22), (0, .72, -.18), (0, .90, -.13)], [.26, .25, .17, .07], 11, 10, 31, .2, deep=.12, ends=(False, False)), prism([(-.10, 0), (.10, 0), (.05, .55), (-.05, .55)], .04, (0, .26, -.02), "b8506a", (-88, 0, 0), 0)]; mb = MB(); R = random.Random(6)
    for i in range(34): a = R.uniform(-1, 1); y = R.uniform(.10, .78); p = V((a*.20*(1.15-y*.7), y, -.40+.10*abs(a)+y*.14)); l = R.uniform(.22, .44)*(1.1-.5*abs(a)); s = V((.022, 0, 0)); c = R.choice((MOSS, MOSSL, MOSSD, "8fae3e")); [mb.face((p-s, p+s, p+V((R.uniform(-.05, .05), -.05, -l))), [mul(c, .8), mul(c, .8), mul(c, 1.25)], V((0, o, 0))) for o in (1, -1)]
    return J+[mb.obj()]+[cone(.026, .10, (s*.10, .80, -.12), "f6ead0", 4, bevel=0) for s in (1, -1)]
def vine_coil():
    """Three turns of vine round an enemy who is held: about 1 wide, .9 high."""
    reset(); B = []; R = random.Random(2)
    for k in range(3):
        P = [V((math.cos(a)*.44*(1-.05*k), math.sin(a)*.44*(1-.05*k), .10+.30*k+.26*i/20+.03*math.sin(a*2))) for i, a in enumerate(P2*(j/20)*1.02+k*2.1 for j in range(21))]; B.append(tube(P, [.03]+[.095]*19+[.02], lambda p, n, k=k: tone(mix(mul(("5c4a2a", "4f7a34", "6d7f35")[k], .75), ("8a6f40", "8fbd55", "a5b552")[k], max(0, min(1, .5+.6*n.z+.4*noise.noise(p*6)))), .05, .4), 7))
        f = MB(); [leaf(f, P[j]+(V((P[j].x, P[j].y, 0)).normalized()+UP*.6)*.085, V((P[j].x, P[j].y, .35)).normalized(), (P[j+1]-P[j])*(-1)-UP*.05, .19, tone(R.choice(LEAVES), .06, .5, R)) for j in range(1, 19, 2)]; B.append(f.obj()); B += [thorn(P[j], V((P[j].x, P[j].y, .25)), .17, .026) for j in (4, 9, 14)]
    B += [tube([(math.cos(a)*.62, math.sin(a)*.62, -.05), (math.cos(a)*.52, math.sin(a)*.52, .10), (math.cos(a+.4)*.44, math.sin(a+.4)*.44, .22)], [.075, .065, .05], lit("6d5a34"), 6) for a in (0, 2.1, 4.2)]; join(B, "Coil"); shade_scene(ao=.3, reach=.25, ground=False); export("units", "vine_coil")
def vine_serpent_trim(T):
    m = {}; R = random.Random(5); _, F = plait(SP, SR); [bpy.data.objects.remove(o) for o in _]; up = lambda w: -w if w.z < 0 else w; p, s, w, q = F[52]; d = (F[54][0]-F[50][0]).normalized(); B, G = plait([p-d*.75-s*.50+UP*(-.42), p-d*.55-s*.28+UP*.30, p+UP*(q+.36), p+d*.55+s*.28+UP*.30, p+d*.75+s*.50+UP*(-.42)], [(0, .10), (.2, .24), (.5, .27), (.8, .24), (1, .10)], 26, 4, 3.0); m["A1"] = B+[coat(G, 34, R, .22, ("79b04a", "a4d056", "569a3d"), .15, .85)]
    f_ = rot(HY, "Z") @ V((0, 1, 0)); g_ = V((-f_.y, f_.x, 0)); q0 = HD+f_*.62; q0.z = 0; m["B1"] = []
    for i in range(9): a = math.radians(-80+20*i); m["B1"] += [ball(.17+.03*(i % 3), q0+(f_*math.cos(a)*.55+g_*math.sin(a)*.85)*.85+UP*.03, lambda p, n: mul(EARTHL if n.z > .3 else EARTH, 1.15 if n.z > .6 else .9), (1.1, 1.1, .75), 2, .25, i), pebble(q0+(f_*math.cos(a)*.62+g_*math.sin(a)*.95)*.85+UP*.02, .07, "8d8f86", i)]
    m["A2"] = []
    for i in range(6): p, s, w, q = F[20+11*i]; w = up(w); d = (F[21+11*i][0]-F[19+11*i][0]).normalized(); A = [p+(s*math.cos(a)*1.14+w*math.sin(a)*1.04)*(q*1.18)+d*o for o in (-.17, .17) for a in (math.radians(20+28*j+(5 if o > 0 else -5)) for j in range(6))]; mb = MB(); [mb.face((A[j], A[j+1], A[j+7], A[j+6]), [mul("7c828c", .75+.5*((j+i) % 2))]*2+[mul("9aa2ae", .8+.4*((j+i) % 2))]*2, (A[j]+A[j+7])/2-p) for j in range(5) if (i+j) % 6 != 2]; m["A2"] += [mb.obj("metal")]+[ball(.030, (A[j]+A[j+6])/2+((A[j]+A[j+6])/2-p).normalized()*.01, "c9a25a", detail=1, kind="metal") for j in (0, 2, 4, 5)]
    m["B2"] = [thorn(F[12+4*i][0]+(up(F[12+4*i][2])+F[12+4*i][1]*(.55*(-1)**i)).normalized()*F[12+4*i][3]*.95, up(F[12+4*i][2])+F[12+4*i][1]*(.55*(-1)**i), .36, .060, "ffb43a", .1) for i in range(18)]
    Q = []          # the wide mouth: a ruff of big leaves and red petals round the snout
    for i in range(13): a = math.radians(-20+220*i/12); o = V((math.cos(a), 0, math.sin(a))); f = MB(); leaf(f, V((0, .56, .04))+V((o.x*.34, 0, o.z*.32)), (V((0, 1, 0))*.7+o*.3).normalized(), o+V((0, .55, 0)), .46, ("c8463a", "7fbb48", "e07050")[i % 3]); leaf(f, V((0, .50, .04))+V((o.x*.34, 0, o.z*.32)), (V((0, 1, 0))*.6+o*.5).normalized(), o+V((0, .25, 0)), .52, LEAVES[i % 5]); Q.append(f.obj())
    m["A3_Neck"] = put(put(Q, (0, 0, 0), (0, 0, HY), 1.0), HD, (0, 0, 0), 1.0); t = V(SP[1]); m["B3"] = []
    for s in (1, -1): d = V((-.35, .55, 0)); g = V((.84, .54, 0))*s; P = [t+UP*.10, t+d*.35+g*.18+UP*.45, t+d*.55+g*.42+UP*.95, t+d*.35+g*.55+UP*1.30, t+d*.10+g*.38+UP*1.32, t+d*.18+g*.26+UP*1.12]; m["B3"] += [tube(P, [.12, .10, .080, .055, .036, .010], lit("93b85a"), 7)]; f = MB(); [leaf(f, P[j].lerp(P[j+1], .5), (g+UP*.5).normalized(), d+UP*.3*(-1)**j, .24, LEAVES[j]) for j in range(4)]; m["B3"].append(f.obj())
    return m
# ================================================================ 8 the Hundred-Eyed Peacock
PH = V((0, .12, 1.10)); SAP = ("16347f", "2458c4", "3f8fe0", "2aa7a8")
def fp(a, r, up=0.0): a = math.radians(a); x, y = math.sin(a)*r, -math.cos(a)*r; return PH+V((x, y, up-r*.225+.035*x*x))          # a point on the fan at rest: a degrees from straight back, r from the rump
def eye_(a, r, k, up, c=("e9c04a", "7fb03a", "b0702c", "2fb0b8", "2342a8"), out=1.0):
    """The eye at the end of a feather, ring in ring."""
    mb = MB(); N = 12; f, g = V((math.sin(math.radians(a)), -math.cos(math.radians(a)), -.2)).normalized(), V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); o = fp(a, r, up); n = g.cross(f); n = -n if n.z < 0 else n
    for j, c_ in enumerate(c): q = k*(1-.19*j); P = [o+f*(math.cos(P2*i/N)*q*1.25*out-.10*k*j)+g*math.sin(P2*i/N)*q+n*.012*j for i in range(N)]; [mb.face((P[i], P[(i+1) % N], o-f*.10*k*j+n*.012*j), [mul(c_, 1.15 if i % 2 else .92), mul(c_, 1.0), mul(c_, 1.0)], n) for i in range(N)]
    return mb.obj()
def plume(a, L, w, up, R, c=(("2f7a3a", "4fa045"), ("26684a", "3f9a6a"), ("6a7a2e", "9a9a3c"))):
    """One broad feather of the fan: barbs aslant from a pale rib, frayed at its rim."""
    K = 9; r0 = .25; mb = MB(); g = V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); W = [w*(.22+.78*math.sin(min(1, (k/K)**.8*1.18)*math.pi*.5)**1.3) for k in range(K)]+[w*.62]; q = lambda k, s, e=0.0: fp(a, r0+(L-r0)*(k+e)/K, up+.018*(1-abs(s)))+g*s*W[min(K, k)]*.5
    for k in range(K):
        for s in (1, -1): cc = c[(k*2+(s > 0)) % 3]; j = R.uniform(.86, 1.12); A = (q(k, 0), q(k, s, .25+R.uniform(-.05, .10)), q(k+1, s, .22), q(k+1, 0)); mb.face(A, [mul(cc[0], .8*j), mul(cc[1], 1.05*j), mul(cc[1], 1.15*j), mul(cc[0], .9*j)], UP); mb.face([x-UP*.012 for x in A], mul("8a6a36", .7*j), -UP)
    tip = fp(a, L+w*.30, up); mb.face((q(K, 0), q(K, 1, .22), tip, q(K, -1, .22)), [mul("3f9a5a", .9), "9a9a3c", "c2b04a", "9a9a3c"], UP); return [mb.obj(), tube([fp(a, r0, up+.03), fp(a, L*.8, up+.03)], [.026, .010], "f0e4b8", 4)]
ROWS = ([(-62+15.5*i, 2.20+.92*max(0, 1-(abs(-62+15.5*i)/62)**2.2), .80, 0) for i in range(9)], [(-58+19.3*i, 2.02+.42*max(0, 1-(abs(-58+19.3*i)/58)**2), .74, .10) for i in range(7)], [(-50+20*i, 1.42, .66, .20) for i in range(6)])
def hundredeyed_peacock():
    S = "hundredeyed_peacock"; path = [(0, 4.4, 0), (0, .5, 0), (0, -2.9, 0)]; foot = join(floor(S, lambda x, y: .60+.35*max(0, 1-abs(y-.8)/1.5), .10, 17, 40, 15, 6, 8, 12), "Foot"); R = random.Random(9)
    BP_ = [(0, -.30, 1.05), (0, .10, 1.08), (0, .70, 1.05), (0, 1.25, 1.12), (0, 1.72, 1.30)]; BR_ = [(0, .30), (.22, .62), (.5, .75), (.78, .62), (1, .36)]; hue = lambda k: SAP[k % 4]
    B = [worm(BP_, BR_, lambda u, a: mix("1f5a50", "18408a", u), 14, 12, .92), scales(BP_[::-1], [(1-u, r) for u, r in BR_][::-1], lambda u, a, i, k: (mul(mix(hue(i*3+k), ("2f8f5a", "7a9a3a", "3fae7a")[(i+k) % 3], max(0, u*1.5-.35)), 1.0), False), 18, 13, .92, lift=.09)]
    for s in (1, -1):          # folded wings, legs
        f = MB(); [leaf(f, V((s*(.70-.03*j), 1.18-.17*j, 1.28-.035*j-.12*r)), V((s, -.1, .45)).normalized(), V((s*.05, -1, -.18)), .56-.03*j, ("b9793c", "e0b070", "8a5428", "d29a58")[(j+r*2) % 4]) for r in range(3) for j in range(6-r)]; B.append(f.obj()); B += [tube([(s*.28, .78, .55), (s*.30, .70, .30), (s*.30, .84, .07)], [.10, .048, .042], lit("b08a5a"), 6)]+[tube([(s*.30, .84, .08), (s*.30+x, .84+y, .07)], [.034, .012], lit("b08a5a"), 5) for x, y in ((0, .26), (.15, .20), (-.15, .20), (0, -.16))]
    base = join(B, "Base"); NP = [(0, 1.42, 1.18), (0, 2.02, 1.22), (0, 2.48, 1.62), (0, 2.72, 2.20), (0, 3.18, 2.62), (0, 3.74, 2.58), (0, 4.02, 2.46)]; NR = [(0, .42), (.2, .36), (.5, .27), (.8, .22), (1, .20)]
    C = [worm(NP, NR, "142c70", 12, 16), scales(NP[::-1], [(1-u, r) for u, r in NR][::-1], lambda u, a, i, k: (mul(hue(i*2+k*3), 1.12), False), 14, 20, lift=.09), ball(.27, (0, 4.10, 2.46), lambda p, n: mul(mix("2458c4", "3f8fe0", .5+.5*noise.noise(p*9)), 1.05 if n.z > 0 else .8), (.88, 1.1, .92), 2), aim(lathe([(.105, 0), (.085, .12), (.045, .26), (0, .36)], color=lambda p, n: mul("d9b25a", 1.1 if n.y > 0 else .8), sides=8, bevel=0), (0, 4.34, 2.42), (0, 1, -.22))]
    for s in (1, -1): C += [ball(.115, (s*.165, 4.20, 2.50), "f6f2e6", (.5, 1.25, .8), 1), ball(.058, (s*.215, 4.22, 2.51), "ffb02a", (.6, 1, 1), 2, kind="glow_eye"), ball(.030, (s*.245, 4.225, 2.51), "120e0a", (.5, 1, 1), 1), tube([(s*.17, 4.10, 2.60), (s*.215, 4.24, 2.60), (s*.15, 4.36, 2.55)], [.012, .026, .008], "142c70", 4)]
    for i in range(5): a = (i-2)*13; P = [V((0, 4.02, 2.68)), V((math.sin(math.radians(a))*.22, 3.94, 2.92)), V((math.sin(math.radians(a))*.50, 3.84-.03*abs(i-2), 3.12+.05*(2-abs(i-2))))]; C += [tube(P, [.014, .010, .008], "2aa7a8", 4), ball(.070, P[-1], "2458c4", (1, .5, 1.25), 1), ball(.038, P[-1]+V((0, -.03, 0)), "ffd45a", (1, .7, 1.2), 1, kind="glow_window")]
    nk = pivot(join(C, "Neck"), (0, 1.55, 1.2)); parent(nk, base); X = []; E1, E2 = [], []; n = 0
    for r, row in enumerate(ROWS):
        for a, L, w, up in row: X += plume(a, L, w, up+.012*(n % 2), R); X.append(eye_(a, L*.90, w*.40, up+.055)); (E1 if n % 2 else E2).append(eye_(a, L*.90-.05, w*.155, up+.125, ("bfe9ff", "101a4a"))); n += 1
    for i in range(16): a = -70+9.3*i; f = MB(); leaf(f, fp(a, .10, .30), UP, V((math.sin(math.radians(a)), -math.cos(math.radians(a)), -.12)), .74+.10*(i % 2), ("3fae7a", "7a9a3a", "2aa7a8", "c2b04a")[i % 4]); X.append(f.obj())          # short scaly feathers cover their roots
    fan = pivot(join(X, "Fan"), PH); parent(fan, base); e1 = pivot(join(E1, "Eyes"), PH); e2 = pivot(join(E2, "Eyes2"), PH); parent(e1, fan); parent(e2, fan); empty("Muzzle", (0, 4.75, 2.45), nk); kp = flag((-.62, 4.05, .05), base, 4.0, 160, 1.0); L = []
    for i, (x, y) in enumerate(((.55, 4.45), (-.55, 3.65), (.62, 2.75), (-.62, 2.20), (2.05, .35), (-2.05, .35), (2.25, -2.10), (-2.25, -2.10))): q = V((x, y, .05)); h = q+V((.12*(-1)**i, 0, .52)); L += [tube([q, q+V((.02, 0, .34)), h, h+V((.08*(-1)**i, .02, -.06))], [.024, .020, .016, .012], lit("6fa04a"), 5), ball(.075, h+V((.09*(-1)**i, .02, -.17)), "ffd06a", (1, 1, 1.25), 1, kind="glow_window")]; f = MB(); [leaf(f, h+V((.09*(-1)**i, .02, -.08)), V((math.cos(a_), math.sin(a_), .3)).normalized(), V((math.cos(a_)*.6, math.sin(a_)*.6, -1)), .21, ("ffb8d0", "f6e0ff")[i % 2]) for a_ in (P2*j/5 for j in range(5))]; L.append(f.obj())
    L += [aim(torus(.435, .055, (0, 0, 0), "gold", seg=18, sides=6), (0, 1.62, 1.20), (0, 1, .12))]+[ball(.075, (math.cos(a)*.45, 1.68, 1.20+math.sin(a)*.45), "3fd0a8", detail=1, kind="metal") for a in (P2*j/8 for j in range(8))]; l2 = join(L, "Lv2"); parent(l2, base); L = []
    for a, L_, w, up in ROWS[0]+ROWS[1]: P = [fp(a, L_*.90, up+.07)+V((math.cos(math.radians(a))*math.sin(t)*w*.42+math.sin(math.radians(a))*math.cos(t)*w*.52, math.sin(math.radians(a))*math.sin(t)*w*.42-math.cos(math.radians(a))*math.cos(t)*w*.52, -.2*math.cos(t)*w*.4)) for t in (P2*j/12 for j in range(13))]; L.append(tube(P, [.026]*13, "gold", 4, "metal"))
    for a in range(-60, 61, 20): P = [fp(a, .55, .36), fp(a, .95, .62), fp(a, 1.18, .95)]; L += [tube(P, [.026, .018, .012], "gold", 4, "metal"), ball(.085, P[-1], "ffd45a", (1, 1, 1.3), 1, kind="glow_window")]
    l3 = join(L, "Lv3"); parent(l3, fan); T = 1.0
    idle = {**kp, nk: {"rot": [(4*i/8, (2.5*math.sin(P2*i/8), 0, 6*math.sin(P2*i/8+.8))) for i in range(9)]}, fan: {"rot": [(4*i/8, (-2.5+2.5*math.cos(P2*i/8), 0, 0)) for i in range(9)]}}
    fire = {fan: {"rot": soft([(0, (0, 0, 0)), (.10, (4, 0, 0)), (.32, (-35, 0, 0)), (.40, (-32, 0, 0)), (.62, (-33, 0, 0)), (T, (0, 0, 0))], T)}, nk: {"rot": soft([(0, (0, 0, 0)), (.30, (11, 0, 0)), (.60, (8, 0, 0)), (T, (0, 0, 0))], T)}}
    for k, e in enumerate((e1, e2)): fire[e] = {"loc": soft([(0, (0, 0, 0)), (.30, (0, 0, 0)), (.38+.05*k, (0, 0, .07)), (.62, (0, 0, .05)), (T, (0, 0, 0))], T)}
    built(S, idle, fire, T, 4.0, reach=.6)
def hundredeyed_peacock_trim(T):
    m = {}; m["A1_Fan"] = [x for a in (-49, -17, 17, 49) for x in (eye_(a, 2.62 if abs(a) > 30 else 2.95, .40, .26, ("ffd45a", "7a3fae", "e0b030", "a45ad8", "2a1458")), ball(.07, fp(a, 2.62 if abs(a) > 30 else 2.95, .36), "ffd8ff", detail=1, kind="glow_window"))]
    m["B1_Fan"] = [tube([fp(a, 1.28, .30)+V((math.cos(t)*.24, math.sin(t)*.28, 0)), fp(a, 1.28, .42)+V((math.cos(t)*.36, math.sin(t)*.42, 0)), fp(a, 1.28, .58)+V((math.cos(t)*.40, math.sin(t)*.47, 0))], [.022, .016, .003], "gold", 4, "metal") for a, *_ in ROWS[2] for t in (P2*j/9 for j in range(9))]
    m["A2_Fan"] = [eye_(0, 1.95, .46, .34, ("3a0a10", "ff5a3a", "c01818", "ffb03a", "160406"), 1.1), torus(.50, .045, fp(0, 1.95, .36), "8f1a1a", (13, 0, 0), seg=18, sides=5, kind="vc"), ball(.09, fp(0, 1.95, .44), "ff4a2a", (.7, 1.4, .8), 1, kind="glow_fire")]
    m["B2_Fan"] = [x for i in range(8) for a in (-57.7+16.5*i,) for x in (tube([fp(a, .9, .16), fp(a, 2.1, .20), fp(a, 2.98-.004*a*a*.12, .30)], [.034, .028, .003], "dfe8f2", 4, "metal"),)]
    m["A3_Neck"] = []
    for i in range(9): a = (i-4)*17; P = [V((0, 3.95, 2.68)), V((math.sin(math.radians(a))*.30, 3.78, 3.02)), V((math.sin(math.radians(a))*.72, 3.50, 3.30+.10*math.cos(math.radians(a*1.4)))), V((math.sin(math.radians(a))*.86, 3.24, 3.26))]; f = MB(); [leaf(f, P[j].lerp(P[j+1], t), V((0, .55, .8)).normalized(), (P[j+1]-P[j])+V((s*.12, 0, 0)), .20, ("ffffff", "fff0c0")[(i+j) % 2]) for j in (0, 1, 2) for t in (.2, .7) for s in (1, -1)]; m["A3_Neck"] += [tube(P, [.022, .018, .014, .004], "gold", 4, "metal"), f.obj()]
    m["B3_Fan"] = []
    for i in range(17): a = -72+9*i; f = MB(); L = 1.95+.62*max(0, 1-(abs(a)/72)**2); [leaf(f, fp(a+o, L+e, -.06), UP, V((math.sin(math.radians(a+o*2)), -math.cos(math.radians(a+o*2)), -.15)), .62, c) for o, e, c in ((0, .28, "ffffff"), (-3, .12, "e6ecf4"), (3, .12, "f4ead8"))]; m["B3_Fan"].append(f.obj())
    return m
TRIMS = dict(wild_hives=wild_hives_trim, elven_treewalk=elven_treewalk_trim, vine_serpent=vine_serpent_trim, hundredeyed_peacock=hundredeyed_peacock_trim)
if __name__ == "__main__": run(globals(), ["wild_hives", "elven_treewalk", "vine_serpent", "vine_coil", "hundredeyed_peacock"])
