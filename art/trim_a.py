"""What each choice adds to a tower (Ups.STEPS): the first six Humans.   python art/build.py trim_a.py [--only=archer,pikes] [--shots] [--check] [--turn=2] [--views=A1,B1,A1A2A3]
Output: game/assets/upgrades/<tower>.glb with the parts A1 B1 A2 B2 A3 B3, made in the place of the tower's own model (its .glb is brought in, built on, and left out again).
Names: "A1" stands still. "HA1" turns with the Head. "A1_Bolt" rides on the tower's part "Bolt" in all its movements (Tower.trim), so a golden bolt flies when the bolt flies.
Rules: A and B of one step never stand together, all else does; from step 2 on the tower wears its Lv2, from step 3 on its Lv3. --check looks for parts that cut through each other or through anything that moves, in all 8 combinations and all through the clips.
Pictures: art/shots/trim_<tower>_<view>.png, from the game's camera, by the processor alone."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
import humans1 as H1, engines_parts as EP, shapes
from humans1 import OAK, OAKD, OAKL, OAKM, STEEL, boulder
ARG = {a[2:].split("=", 1)[0]: a.split("=", 1)[1] if "=" in a else "" for a in sys.argv if a.startswith("--")}
SHAPE = dict(archer="dot", pikes="pair", mangonel="triangle", ballista="row", frost="chevron", knight="rhombus"); TOP = .13
SPAN = dict(archer=(3.5, .1, 1.45), pikes=(4.3, .1, .5), mangonel=(4.6, 0, .45), ballista=(6.0, 0, .45), frost=(5.4, .1, .9), knight=(5.8, 0, 1.75))          # how wide a picture, and what it looks at (y, z)
SWING = dict(archer=(-60, -30, 0, 30, 60), mangonel=(-60, -45, -30, -15, 0))          # where the Head may look, in degrees from how it was made
HOLLY = "f0c04a"; NP = math.pi; D = "deep"
pol = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
LETTERS = (0, 3, 1, 5, 2)          # the carved letters that look least like a sign of today
STEELS = lambda p, n: mul(STEEL, 1.18 if n.z > .3 else .92 if n.z > -.3 else .7)
def rod(a, b, r=.02, c=OAK, sides=6, kind="vc", r2=None): return tube([a, b], [r, r if r2 is None else r2], (lambda p, n: mul(c, 1.12 if n.z > .3 else .88)) if kind == "vc" else c, sides, kind)
def blade(P, t=.03, c=STEEL, kind="metal", ridge_=True):
    """A flat blade: outline [(x, z)] in the XZ plane, thick in the middle, sharp at the edge."""
    mb = MB(); n = len(P); m = V((sum(p[0] for p in P)/n, 0, sum(p[1] for p in P)/n))
    for s in (1, -1):
        for i in range(n): a, b = V((P[i][0], 0, P[i][1])), V((P[(i+1) % n][0], 0, P[(i+1) % n][1])); mb.face((a, b, m+V((0, s*t, 0))), mul(c, 1.2 if (b.z-a.z)*s > 0 else .86), (0, s, 0))
    return mb.obj(kind, "blade")
def face(o, p, z=UP, y=(0, 1, 0)):
    """Stands a part made along +Z with its flat side to +Y at a point, along z, its flat side toward y."""
    z = V(z).normalized(); y = V(y); y = (y-z*y.dot(z)).normalized(); x = y.cross(z); o.data.transform(Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4()); return o
def arrow(p, d, l=.5, c="royal", head=None, r=.015):
    """An arrow standing in something: only what shows. d = where its feathers (or its head) point."""
    d = V(d).normalized(); s = d.cross(UP); s = s.normalized() if s.length > .05 else V((1, 0, 0)); u = s.cross(d); q = V(p)+d*l; mb = MB(); o = [tube([p, q], [r, r], "d8b27a", 4)]
    if head: return o+[face(blade([(0, 0), (.040*head, .055*head), (0, .22*head), (-.040*head, .055*head)], .022*head), q-d*.02, d, u), face(blade([(0, 0), (.040*head, .055*head), (0, .22*head), (-.040*head, .055*head)], .022*head), q-d*.02, d, s)]
    for w in (s, -s*.5+u*.87, -s*.5-u*.87):
        F = [q-d*.17, q-d*.12+w*.055, q+d*.01+w*.055, q-d*.02]; mb.face(F, [mul(c, .9), c, mix(c, "snow", .35), c], w.cross(d)); mb.face([f-w.cross(d)*.003 for f in F], mul(c, .8), -w.cross(d))
    return o+[mb.obj()]
def keg(r, h, at, seed=1, band="iron"):
    """A small open barrel of oak staves, two hoops."""
    R = random.Random(seed); mb = MB(); N = 10; pr = [(.86, 0), (1.03, .35), (1.03, .65), (.92, 1)]
    for i in range(N):
        a, b = 2*NP*i/N, 2*NP*(i+1)/N; cc = tone(R.choice((OAKL, OAKM, OAKM)), .10, .5, R); q = lambda t, k: V((math.cos(t)*r*k[0], math.sin(t)*r*k[0], h*k[1]))
        for k, m in zip(pr, pr[1:]): mb.face((q(a, k), q(b, k), q(b, m), q(a, m)), [mul(cc, .8), mul(cc, .8), cc, cc], q((a+b)/2, (1, 0)))
        mb.face((q(a, (.92, 1)), q(b, (.92, 1)), q(b, (.76, 1)), q(a, (.76, 1))), mul(cc, 1.25), UP); mb.face((q(a, (.76, 1)), q(b, (.76, 1)), V((0, 0, h*.86))), "3a2516", UP)
    b = [mb.obj()]+[lathe([(r*k, h*z), (r*k, h*(z+.13))], color=lambda p, n: mul(band, 1.2), sides=N, bevel=0, kind="metal") for z, k in ((.13, 1.03), (.70, 1.045))]
    return [place(o, at) for o in b]
def kite(w=.32, h=.52, c="royal", star_=True):
    """A kite shield facing +Y, its middle at the origin: gold rim, blue field, a gold star. ~60 triangles."""
    O = [(0, .46), (.34, .42), (.5, .26), (.44, .02), (.24, -.30), (0, -.54), (-.24, -.30), (-.44, .02), (-.5, .26), (-.34, .42)]; mb, g = MB(), MB(); n = len(O); q = lambda p, k, y: V((p[0]*w*k, y-.55*(p[0]*w*k)**2, p[1]*h*k))
    for i in range(n):
        a, b = O[i], O[(i+1) % n]; up_ = .85+.35*(a[1]+b[1]+.6); g.face((q(a, 1, 0), q(b, 1, 0), q(b, .84, .024), q(a, .84, .024)), mul(mix("gold", "ffe9ae", .2), up_), (a[0]+b[0], 1.2, a[1]+b[1])); g.face((q(a, 1, -.022), q(b, 1, -.022), q(b, 1, 0), q(a, 1, 0)), "gold_dark", (a[0]+b[0], 0, a[1]+b[1]))
        mb.face((q(a, .84, .022), q(b, .84, .022), V((0, .055, .02))), mul(c, 1.18 if a[0]+b[0] < 0 else .92), (0, 1, 0))
    mb.face([q(p, 1, -.022) for p in O], OAKD, (0, -1, 0))
    return [mb.obj(), g.obj("metal")]+([place(star(w*.27, w*.09, .022, R2=w*.21), (0, .050, h*.08))] if star_ else [])
def put(L, at=(0, 0, 0), rot=(0, 0, 0), scale=1.0): return [place(o, at, rot, scale) for o in L]
def leaf_(l=.12, w=.05, c="gold"):
    """One gold laurel leaf along +Z, folded in the middle."""
    mb = MB(); a, b, t, m = V((0, 0, 0)), V((w/2, .012, l*.45)), V((0, .02, l)), V((-w/2, .012, l*.45)); mb.face((a, b, t), mul(c, 1.25), (0, 1, 0)); mb.face((a, t, m), mul(c, .92), (0, 1, 0)); mb.face((a, t, b), mul(c, .7), (0, -1, 0)); mb.face((a, m, t), mul(c, .7), (0, -1, 0)); return mb.obj("metal")
def laurel(R=.30, n=8, open_=30, l=.15):
    """A victor's wreath standing in the XZ plane, open at the top, a blue bow below."""
    b = []
    for s in (1, -1):
        A = [-90+s*(8+(172-open_)*i/n) for i in range(n+1)]; P = [V((R*math.cos(math.radians(a)), 0, R*math.sin(math.radians(a)))) for a in A]; b.append(tube(P, [.016]*n+[.006], "gold_dark", 4, "metal"))
        for i in range(1, n+1):
            t = (P[i]-P[i-1]).normalized(); o = P[i].normalized()
            for k in (.75, -.75): b.append(face(leaf_(l, l*.42), P[i]-t*.02, t+o*k, (0, 1, 0)))
    return b+[place(star(.075, .03, .03, 4, "royal", kind="vc"), (0, .02, -R))]
# ================================================================ the towers
def archer(T):
    P = {}
    # 1a: two tall yew bows on either side, feet on the ground beside the plinth, tips against the parapet
    b = []
    for s in (1, -1):
        for k, (y, h) in enumerate(((-.13, 1.25), (.11, 1.16))):
            A = [V((s*(.80+.17*math.sin(NP*t)-.05*math.sin(NP*t*2)*(1 if t > .5 else -1)*.4), y+.03*(t-.5), .01+(h+.10)*t)) for t in (0, .08, .22, .38, .5, .62, .78, .92, 1)]
            b += [tube(A, [.012, .022, .031, .036, .038, .036, .031, .022, .008], lambda p, n: mul("b5652c", 1.2) if n.x*s > .1 else mul("f0d9a4", 1.05 if n.z > -.3 else .85), 5), tube(A[3:6], [.044, .048, .044], "royal", 6), rod(A[1], A[7], .007, "snow", 3)]
            b += [tube([A[0], A[1]], [.016, .030], "gold", 5, "metal"), tube([A[7], A[8]], [.030, .012], "gold", 5, "metal")]
    P["A1"] = b
    # 1b: a barrel full of arrows on either side, a quiver on the post above it
    b = []; R = random.Random(3)
    for s in (1, -1):
        c = V((s*.825, 0, .10)); b += [place(lathe([(.168, -.02), (.160, .085), (.145, .10), (0, .10)], color=lambda p, n: mul("f3ede1", 1.05 if n.z > .3 else .85), sides=6, bevel=0), (c.x, 0, 0))]+keg(.140, .30, c, 5+s)          # on a stone of its own, for the plinth ends under it
        for i in range(6): a = 60*i+20; b += arrow(c+pol(.060, a, .22), pol(.20, a)+UP, .42+.06*R.random(), "royal" if i % 2 else "f4f0e4")
        q = V((s*.775, 0, .90)); d = V((s*.16, 0, 1)).normalized(); b += [tube([q, q+d*.27], [.050, .066], lambda p, n: mul("royal", 1.15 if n.y < -.2 else .85), 7), tube([q+d*.23, q+d*.28], [.072, .074], "gold", 7, "metal")]
        for i in range(3): b += arrow(q+d*.16+pol(.03, 120*i), d+pol(.12, 120*i), .25, "f4f0e4" if i else "royal")
    P["B1"] = b
    # 2a: a large lantern of gold on a hooked arm, high enough for the great bow to pass under it
    A = [V(p) for p in ((-.22, 0, 2.36), (-.42, 0, 2.56), (-.62, 0, 2.66), (-.78, 0, 2.62), (-.84, 0, 2.52), (-.80, 0, 2.45))]
    P["A2"] = [tube(A, [.030, .030, .028, .026, .024, .016], "gold", 6, "metal"), rod((-.24, 0, 2.28), (-.55, 0, 2.61), .018, "gold_dark", 5, "metal"), place(lantern(2.5, frame="gold"), (-.80, 0, 2.46)), place(cone(.12, .10, (0, 0, 0), "royal", 6, bevel=0), (-.80, 0, 2.33))]
    # 2b: a great steel bodkin head hung out as a sign
    A = [V(p) for p in ((-.22, 0, 2.36), (-.42, 0, 2.56), (-.62, 0, 2.63), (-.80, 0, 2.60))]; b = [tube(A, [.028, .028, .024, .018], "iron", 6, "metal"), rod((-.24, 0, 2.28), (-.55, 0, 2.60), .016, "iron", 5, "metal"), rod((-.76, 0, 2.62), (-.76, 0, 2.44), .010, "iron", 4, "metal")]
    H = [(0, -.74), (.165, -.40), (.060, -.32), (.055, -.12), (.035, 0), (-.035, 0), (-.055, -.12), (-.060, -.32), (-.165, -.40)]
    b += [place(blade(H, .07, "dfe7f1"), (-.76, 0, 2.47)), place(blade(H, .07, "dfe7f1"), (-.76, 0, 2.47), (0, 0, 90)), place(cyl(.068, .06, (0, 0, 0), "gold", sides=6, bevel=0, kind="metal"), (-.76, 0, 2.36))]
    P["B2"] = b
    # 3a: a white falcon on a gold perch that stands out from the upper roof
    q = pol(.62, 318, 2.86); b = [tube([pol(.20, 318, 2.50), pol(.42, 318, 2.60), pol(.60, 318, 2.70), q], [.026, .024, .022, .020], "gold", 5, "metal"), rod(q+V((-.13, 0, 0)), q+V((.13, 0, 0)), .022, OAKD, 5)]
    f = [tube([(0, -.17, .07), (0, -.08, .13), (0, .02, .22), (0, .07, .32), (0, .08, .38)], [.03, .075, .092, .066, .03], lambda p, n: mul("fbf8f0", 1.0 if n.z > -.2 else .8), 8), ball(.062, (0, .095, .395), "fdfbf5", detail=1), aim(lathe([(.026, 0), (.018, .035), (0, .075)], color="gold", sides=4, bevel=0, kind="metal"), (0, .145, .385), (0, 1, -.45))]
    f += [ball(.013, (s*.045, .135, .415), "black", detail=1) for s in (-1, 1)]+[face(blade([(-.05, 0), (.05, 0), (.075, .24), (0, .27), (-.075, .24)], .02, "ece8dd", "vc"), V((0, -.13, .10)), (0, -1, -.35), (0, -.3, 1))]
    for s in (-1, 1):          # each wing one broad fan of five feathers, raised and laid back, so that it shows its face to whoever looks down on it
        F = lambda x, z, y=0: V((s*(.045+x), -.05+.45*z+y, .27+.85*z)); tips = [(.10, .46), (.24, .47), (.36, .41), (.43, .30), (.45, .17)]; root = [(0, .05), (.04, .10), (.09, .11), (.13, .08), (.15, .02), (.06, -.05)]; mb = MB()
        for k, (x, z) in enumerate(tips):
            (x0, z0), (x1, z1) = root[k], root[k+1]; u_ = V((x-.07, z-.04, 0)).normalized(); w_ = V((u_.y, -u_.x, 0)); g0, g1 = V((x, z, 0))-u_*.12-w_*.066, V((x, z, 0))-u_*.12+w_*.066; c = "ffffff" if k % 2 == 0 else "e3e6ec"
            for sg in (1, -1): mb.face([F(*p, sg*.008) for p in ((x0, z0), (g0.x, g0.y), (x, z), (g1.x, g1.y), (x1, z1))], [c, c, "f7f3e6", c, c] if sg < 0 else mul(c, .9), V((0, .8*sg, -.5*sg)))
        f.append(mb.obj())
    P["A3"] = b+put(f, q, (0, 0, 0), .80)
    # 3b: the upper roof in gold, a long pennant of the king on each turret
    r = tiled_roof(.400, 2.650, .505, 6, 4, .20, 1.25, seed=8, colors=("f5a81e", "e29216", "ffbe3c"), ridges=False, band=False); b = [r]          # painted, and warmer than gold: true gold turns moss green in the light of the moon
    for c in r.data.color_attributes["Col"].data:          # the board under its tiles is blue in the kit
        if c.color[2] > c.color[0]: c.color = (*col("b06f12")[:3], 1)
    for k in range(6): b.append(tube([pol(.400*(1-t)**1.25+.022, 60*k, 2.655+.505*t) for t in (0, .3, .65, .95)], [.026, .024, .020, .014], "ffe08a", 4, "metal"))
    for a in (240, 300): p = pol(.64, a, 2.30); b += [rod(p, p+UP*.62, .017, "gold", 5, "metal"), place(cone(.035, .10, (0, 0, 0), "gold", 5, bevel=0, kind="metal"), p+UP*.60)]+streamer(p+UP*.56, .44, .17, 8)
    P["B3"] = b; return P
def streamer(at, l=.44, h=.17, ang=0, seed=1):
    """A swallow-tailed pennant that stands in the wind: blue with a gold hem."""
    at = V(at); d = pol(1, ang); n = V((-d.y, d.x, 0)); N = 5; mb = MB(); q = lambda i, k: at+d*l*i/N+n*.045*math.sin(i*1.5)*i/N*1.6+UP*(k*h*(1-.35*i/N)-h/2-.05*l*i/N)
    for i in range(N):
        for k0, k1, c in ((0, .18, "gold"), (.18, .82, "royal"), (.82, 1, "gold")):
            F = [q(i, k0), q(i+1, k0), q(i+1, k1), q(i, k1)]
            if i == N-1: e = q(N-1, .5)+d*l*.05; F[1] = F[1].lerp(e, 1-abs(k0-.5)*2); F[2] = F[2].lerp(e, 1-abs(k1-.5)*2)
            for sg in (1, -1): mb.face([p+n*.003*sg for p in F], mul(c, 1.15 if i % 2 else .92), n*sg)
    return [spare(mb.obj())]
MEN = [(-1.14, 13), (-.40, 0), (.40, 0), (1.14, -13)]
def pikes(T):
    P = {}; A = 30; dk = TOP+.055; y0 = -.21; tn = lambda L: put(L, (0, 0, 0), (0, 0, A)); who = {"L": MEN[:1], "C": MEN[1:3], "R": MEN[3:]}
    # 1a: every pike grows by half an arm: a new length of ash, a broad steel leaf, a tuft of blue. It rides on the pikes, so the thrust carries it
    for nm, w in who.items():
        L = []
        for x, a in w:
            f = [rod((0, .98, 0), (0, 1.40, 0), .038, OAKL, 6), tube([(0, 1.34, 0), (0, 1.44, 0)], [.050, .046], "gold", 6, "metal"), tube([(0, 1.16, 0), (0, 1.24, 0), (0, 1.32, 0)], [.085, .060, .03], lambda p, n: mul("royal", 1.2 if n.z > .3 else .9), 6), face(blade([(-.03, 0), (-.145, .19), (0, .56), (.145, .19), (.03, 0)], .040, "d3dce8"), V((0, 1.40, 0)), (0, 1, 0), (0, 0, 1))]
            L += put(put(put(f, rot=(-5, 0, 0)), (.085, 0, .515)), (x, y0, dk), (0, 0, a))
        P["A1_Pikes"+nm] = tn(L)
    # 1b: a line of kite shields along the back of the step, two larger ones before the wall
    L = []
    for i in range(8): L += put(kite(.35, .43, star_=False), (-1.26+.36*i, -.525, .325), (24, 0, 180))
    for x in (-1.10, -.385, .385, 1.10): L += put(kite(.34, .44, star_=False), (x, .55, .335), (14, 0, 0))
    P["B1"] = tn(L)
    # 2a: two pairs of crossed bill hooks behind the wall
    L = []
    for x in (-.77, .77):
        for s in (-1, 1):
            p, d = V((x-s*.16, .16+.03*s, .16)), V((s*.32, 0, 1.50)); u = d.normalized(); q = p+d; L += [tube([p, q], [.028, .026], lambda p, n: mul(OAKL, 1.1 if n.y < 0 else .85), 5), tube([q-u*.10, q-u*.02], [.042, .042], "gold", 6, "metal")]
            H = [(-.035, 0), (-.05, .14), (-.17, .10), (-.075, .21), (-.03, .24), (0, .50), (.055, .27), (.15, .33), (.24, .25), (.255, .13), (.19, .20), (.10, .18), (.05, .10), (.035, 0)]; mb = MB(); C = [V((s*a, 0, b)) for a, b in H]
            for y in (.018, -.018):
                for i0, i1, i2 in ((0, 1, 13), (1, 12, 13), (1, 3, 12), (1, 2, 3), (3, 4, 12), (4, 6, 12), (4, 5, 6), (6, 11, 12), (6, 7, 11), (7, 10, 11), (7, 8, 10), (8, 9, 10)): mb.face([C[i]+V((0, y, 0)) for i in (i0, i1, i2)], mul("cdd6e2", 1.15 if i1 in (5, 8, 7) else .9), (0, y, 0))
            for i in range(14): a, b = C[i], C[(i+1) % 14]; e = V((0, .018, 0)); mb.face((a-e, a+e, b+e, b-e), "f2f6fb", V((b.z-a.z, 0, a.x-b.x))*s)
            L.append(face(mb.obj("metal"), q-u*.03, u, (0, 1, 0)))
    P["A2"] = tn(L)
    # 2b: the striped pavilion of the field behind the step, low enough for the butts of the pikes
    c = V((.775, -.765, TOP)); mb = MB(); N = 12; E = lambda a, k, z: c+V((math.cos(math.radians(a))*.265*k, math.sin(math.radians(a))*.165*k, z))
    for i in range(N):
        a, b = 30*i+15, 30*(i+1)+15; cc = "2f62c8" if i % 2 else "f6f0e2"; o = pol(1, a+15); front = i in (8,)
        mb.face((E(a, .92, 0), E(b, .92, 0), E(b, 1, .24), E(a, 1, .24)), "3a2a20" if front else [mul(cc, .85)]*2+[mul(cc, 1.05)]*2, o); mb.face((E(a, 1.12, .23), E(b, 1.12, .23), E(b, .42, .44), E(a, .42, .44)), [mul(cc, .95)]*2+[mul(cc, 1.1)]*2, o+UP); mb.face((E(a, .42, .44), E(b, .42, .44), c+UP*.68), cc, o+UP*.4)
        w = E(a, 1.12, .23).lerp(E(b, 1.12, .23), .5)-UP*.075; mb.face((E(a, 1.12, .23), E(b, 1.12, .23), w), "gold", o)
    L = [spare(mb.obj()), place(finial(0, .55), c+UP*.665)]; P["B2"] = tn(L)
    # 3a: gold plumes on the helmets, the king's crown on a pole behind his guard
    for nm, w in who.items():
        L = []
        for x, a in w: L += put([place(place(EP.feather(l, .17, .07, HOLLY, "fff0b8"), rot=(0, 0, 90)), (.02*w_, -.03, .76), (t, 0, 0)) if w_ == 0 else place(place(place(EP.feather(l, .17, .07, HOLLY, "fff0b8"), rot=(0, 0, 90*w_)), rot=(0, 30*w_, 0)), (.03*w_, -.03, .75), (t, 0, 0)) for w_, l, t in (((0, .33, 16), (1, .28, 18), (-1, .28, 18)) if nm == "C" else ((0, .40, -4), (1, .33, -2), (-1, .33, -2)))], (x, y0, dk), (0, 0, a))          # a fan of three, upright, its broad face to whoever looks from behind; those beside the banner wear theirs shorter and leaning back
        L = tn([place(o, scale=1) for o in L])
        for o in L: o.data.materials.clear(); o.data.materials.append(mat("vc"))
        P["A3_Men"+nm] = L
    c = V((-1.07, -.72, TOP)); L = [place(cone(.12, .16, (0, 0, 0), "marble", 6, bevel=0), c), rod(c, c+UP*1.02, .032, OAKD, 6), tube([c+UP*.93, c+UP*1.03], [.055, .080], "gold", 8, "metal"), place(ball(.14, (0, 0, 0), "royal", (1, 1, .8), 1), c+UP*1.12)]+crown(.165, c+UP*1.02, .23)
    P["A3"] = tn(L)
    # 3b: a tiny white chapel with a candle burning in its open door, low enough for the butts of the pikes
    c = V((-1.02, -.77, TOP)); L = [hewn(.40, .28, .05, c="f3ede1", ch=.012, seed=2), cbox((.32, .035, .25), (0, .085, .05), "f7f2e8", ch=.006)]+[cbox((.06, .19, .25), (x, -.01, .05), "f7f2e8", ch=.008) for x in (-.13, .13)]
    mb = MB(); z0, z1 = .27, .52          # its blue roof with a gold ridge
    for s in (-1, 1): F = [V((s*.215, -.15, z0)), V((s*.215, .13, z0)), V((0, .13, z1)), V((0, -.15, z1))]; mb.face(F, [mul("royal", .95)]*2+[mul("royal", 1.2)]*2, (s, 0, 1)); mb.face([p-UP*.03 for p in F], mul("royal", .5), (-s, 0, -1)); mb.face((F[0], F[3], F[3]-UP*.05, F[0]-UP*.035), "gold", (0, -1, 0))
    mb.face((V((-.16, -.10, .285)), V((.16, -.10, .285)), V((0, -.10, .47))), "f7f2e8", (0, -1, 0)); L += [mb.obj(), rod((0, -.17, z1+.005), (0, .15, z1+.005), .020, "gold", 5, "metal")]
    L += [cyl(.038, .10, (0, -.05, .05), "fff6dc", sides=7, bevel=0), EP.flame(V((0, -.05, .16)), (0, 0, 1), .038, .13, .1, "glow_eye", 5, 2)]; P["B3"] = tn(put(L, c)); return P
def crown(r, at, h=.2, n=6, c="gold"):
    """A king's crown: a band, n leaf points with pearls. ~110 triangles."""
    mb = MB(); N = n*2; at = V(at); q = lambda i, k, z: at+V((math.cos(NP*i/n)*r*k, math.sin(NP*i/n)*r*k, z))
    for i in range(N):
        a, b = i, i+1; ha, hb = (h if a % 2 == 0 else h*.45), (h if b % 2 == 0 else h*.45); o = q(i+.5, 1, 0)-at; mb.face((q(a, 1, 0), q(b, 1, 0), q(b, 1+.35*hb, hb), q(a, 1+.35*ha, ha)), [mul(c, .8), mul(c, .8), mul(c, 1.25), mul(c, 1.25)], o); mb.face((q(a, .93, 0), q(b, .93, 0), q(b, .93+.35*hb, hb), q(a, .93+.35*ha, ha)), mul(c, .7), -o)
    return [mb.obj("metal")]+[place(torus(r*1.02, r*.09, color=c, seg=12, sides=4), at+UP*.02)]+[ball(r*.13, q(2*i, 1+.35*h, h+r*.08), "fff6dc", detail=1) for i in range(n)]
def round_stone(r, at, seed=1, c="efe7d8", band=None):
    """A stone dressed round, with a chiselled groove about it."""
    o = ball(r, (0, 0, 0), lambda p, n: mul(c, 1.10 if n.z > .4 else .95 if n.z > -.2 else .75), detail=2, rough=.03, seed=seed); R = random.Random(seed); rot = (R.uniform(20, 60), R.uniform(-30, 30), R.uniform(0, 180)); return [place(o, at), place(torus(r*.975, r*.07, color=band or "8f8576", seg=14, sides=4, kind="vc"), at, rot)]
def mangonel(T):
    P = {}; low = V((0, 0, TOP))
    # 1a: heavy stones dressed round, in a pyramid on the free corner
    b = [beam((.60, -1.585, TOP+.03), (1.23, -1.42, TOP+.03), .07, .06, OAK, cuts=1, rings=False), beam((.84, -1.02, TOP+.03), (1.20, -1.36, TOP+.03), .07, .06, OAK, cuts=1, rings=False), beam((.62, -1.52, TOP+.03), (.80, -1.10, TOP+.03), .07, .06, OAK, cuts=1, rings=False)]
    for i, (x, y, z) in enumerate(((.745, -1.445, .24), (1.125, -1.345, .24), (.95, -1.115, .24), (.94, -1.30, .54))): b += round_stone(.20, V((x, y, TOP+z)), i)
    P["A1"] = put(b, (.52, -.05, .0195), (0, 0, -20), .85)          # clear of the man, who walks as far as the frame turns
    # 1b: a wide wicker basket heaped with small stones, and small ones in the bowl of the arm instead of the big one's bare top
    c = V((.87, -1.34, TOP)); R = random.Random(5); mb = MB(); N = 14; pr = [(.22, 0), (.27, .09), (.31, .18), (.335, .27)]
    for i in range(N):
        a, e = 2*NP*i/N, 2*NP*(i+1)/N; q = lambda t, k: V((math.cos(t)*k[0], math.sin(t)*k[0], k[1]))
        for j, (k, m) in enumerate(zip(pr, pr[1:])): mb.face((q(a, k), q(e, k), q(e, m), q(a, m)), mul("c79a55" if (i+j) % 2 else "9c7138", 1.0), q((a+e)/2, (1, 0)))
    b = [mb.obj(), torus(.335, .030, (0, 0, .28), "c79a55", seg=14, sides=4, kind="vc"), lathe([(.32, .24), (0, .30)], color="5b4a3a", sides=10, bevel=0)]
    for i in range(12): r_ = 0 if i == 0 else .12 if i < 5 else .23; a = 90*i if i < 5 else 51.4*i; b.append(place(ball(R.uniform(.075, .10), (0, 0, 0), mix("b9b2ab", "8b8580", R.random()), detail=1, rough=.2, seed=i), pol(r_, a, .40-.09*(r_/.25))))
    P["B1"] = put(b, c, scale=.93); s = T["Stone"]; m = sum((s.matrix_world @ v.co for v in s.data.vertices), V())/len(s.data.vertices)
    P["B1_Stone"] = [place(ball(.075, (0, 0, 0), mix("b9b2ab", "8b8580", R.random()), detail=1, rough=.2, seed=i+30), m+V((math.cos(1.05*i)*.135, math.sin(1.05*i)*.135, .10 if i % 2 else .07))) for i in range(6)]
    # 2a: clay pots of burning pitch
    b = []
    for i, (x, y, k) in enumerate(((1.14, -.52, 1.0), (1.24, -.85, .88), (1.00, -.76, .80))):
        q = V((x, y, TOP)); b += [place(lathe([(.075, 0), (.135, .07), (.150, .15), (.105, .25), (.085, .27), (.110, .31), (.090, .31), (.075, .27)], color=lambda p, n: mul("b4552d", 1.15 if n.z > .3 else .95 if p.z > .1 else .7), sides=10, bevel=0), q, scale=k), place(lathe([(.151, .13), (.151, .17)], color="4a2a1c", sides=10, bevel=0), q, scale=k*1.01), place(lathe([(.080, .275), (0, .30)], color="gold", sides=8, bevel=0, kind="glow_ember"), q, scale=k), EP.flame(q+UP*.30*k, (0, 0, 1), .070*k, .30*k, .25, "glow_fire", 6, i+2), EP.flame(q+UP*.30*k+V((.02, -.03, 0)), (.1, -.1, 1), .038*k, .19*k, .2, "glow_eye", 5, i+7)]
    P["A2"] = b
    # 2b: a gilded ring with teeth on the paving, on which the frame turns; the man at the winch walks round outside it
    mb = MB(); N = 40; pr = [(.905, 0), (.905, .05), (.885, .066), (.825, .066), (.805, .05)]; q = lambda i, k: V((math.cos(2*NP*i/N)*k[0], math.sin(2*NP*i/N)*k[0], TOP+k[1]))
    for i in range(N):
        for k, m in zip(pr, pr[1:]): d = V((m[1]-k[1], 0, k[0]-m[0])).normalized(); o = q(i+.5, (d.x, 0))-UP*TOP+UP*d.z; mb.face((q(i, k), q(i+1, k), q(i+1, m), q(i, m)), mul(HOLLY, 1.15 if d.z > .9 else .85), o)
        if i % 2 == 0: T0 = [q(i+u, (w, .066)) for u, w in ((.1, .895), (1.0, .895), (1.0, .845), (.1, .845))]; T1 = [p_+UP*.016 for p_ in T0]; m_ = sum(T0, V())/4; mb.face(T1, "ffe49a", UP); [mb.face((T0[j], T0[(j+1) % 4], T1[(j+1) % 4], T1[j]), mul(HOLLY, .8), (T0[j]+T0[(j+1) % 4])/2-m_) for j in range(4)]
    b = [mb.obj("metal")]
    P["B2"] = b
    # 3a: a second sling on its own post, a stone in its bucket, looking the same way
    c = V((-1.02, .66, TOP)); d = pol(1, 60); s = V((-d.y, d.x, 0)); t = c+UP*.98; u = (d*.55+UP*.62).normalized(); e0, e1 = t-u*.62, t+u*.44
    b = [beam(c+s*.17*k-d*.12*j, t-UP*.02+s*.05*k, .06, .06, OAKD, d, 0, False, 2+k) for k in (-1, 1) for j in (0,)]+[beam(c-d*.20, t-UP*.10, .05, .05, OAKD, s, 0, False, 5), rod(t-s*.11, t+s*.11, .038, "gold", 6, "metal")]
    b += [tube([e0, t, e1], [.034, .048, .040], lambda p, n: mul("d9b27c", 1.12 if n.z > .3 else .84), 6), tube([t-u*.20, t-u*.34], [.052, .048], "royal", 6), place(cbox((.17, .17, .15), (0, 0, -.13), "8d8b91", ch=.02), e1), place(cbox((.18, .18, .035), (0, 0, -.07), "gold", ch=.008, kind="metal"), e1)]
    q = e0-d*.03-UP*.04; b += [place(lathe([(0, -.09), (.09, -.07), (.150, .0), (.165, .06), (.145, .06), (0, .0)], color=lambda p, n: mul(OAKL, 1.1 if n.z > 0 else .75), sides=10, bevel=0), q), place(torus(.158, .016, color="iron", seg=10, sides=4), q+UP*.055), place(ball(.120, (0, 0, 0), "b3ada9", detail=1, rough=.1, seed=4), q+UP*.10)]
    P["A3"] = b
    # 3b: stones bound in steel, with spikes
    b = []
    for i, (x, y, r) in enumerate(((-1.24, .67, .175), (-.88, .70, .155))):
        q = V((x, y, TOP+r*1.12)); D_ = [V(v).normalized() for v in ((0, 0, 1), (1, 0, .25), (-.5, .87, .25), (-.5, -.87, .25), (.6, .75, .95), (.6, -.75, .95), (-.95, 0, .95))]; b += [place(ball(r, (0, 0, 0), lambda p, n: mul("6f7079", 1.15 if n.z > .4 else .9), detail=2, rough=.03, seed=i), q)]
        b += [place(torus(r*1.0, r*.12, color="cfd8e4", seg=12, sides=4), q, e) for e in ((0, 0, 0), (90, 0, 0), (90, 0, 90))]+[aim(lathe([(r*.24, 0), (0, r*.62)], color="dfe6ef", sides=5, bevel=0, kind="metal"), q+v*r*.92, v) for v in D_]
    P["B3"] = b; return P
def ballista(T):
    P = {}; Z = .92; by = 1.56; zc = Z+.10; zl = zc-.10
    # 1a: three leaves of polished steel laid over the limbs, clamped with gold; they ride on the limbs
    K = [V(p) for p in ((.17, by+.18, 0), (.30, by+.205, 0), (.52, by+.17, 0), (.78, by+.0, 0), (.955, by-.235, 0), (1.03, by-.40, 0))]; HT = (.128, .128, .120, .100, .078, .066)
    for s, nm in ((1, "R"), (-1, "L")):
        b = []; mb = MB()
        for j, (m, h, cc) in enumerate(((6, .215, "9db0c8"), (5, .165, "bccadb"), (4, .115, "dde6f0"))):
            Q = [V((s*p.x, p.y, zl+z+.030*j)) for p, z in zip(K[:m], HT)]; n = len(Q); L_ = []
            for i in range(n): t = (Q[min(i+1, n-1)]-Q[max(i-1, 0)]).normalized(); w = t.cross(UP).normalized()*h*(1-.09*i)/2; L_.append((Q[i]-w, Q[i]+w))
            for (a0, a1), (c0, c1) in zip(L_, L_[1:]):
                mb.face((a0, a1, c1, c0), mul(cc, 1.15), UP); e = UP*(.030 if j else .10); o = (a1-a0).normalized(); mb.face((a0, c0, c0-e, a0-e), mul(cc, .8), -o); mb.face((a1, c1, c1-e, a1-e), mul(cc, .9), o)
            (a0, a1), t = L_[-1], (Q[-1]-Q[-2]).normalized(); p = (a0+a1)/2+t*h*.35; mb.face((a0, a1, p), mul(cc, 1.25), UP); e = UP*.03; mb.face((a0, p, p-e, a0-e), mul(cc, .8), t); mb.face((a1, p, p-e, a1-e), mul(cc, .9), t)
        b.append(mb.obj("metal"))
        for i, w in ((2, .27), (4, .20)): a = V((s*K[i].x, K[i].y, zl+HT[i]-.055)); t = K[min(i+1, 5)]-K[i-1]; b.append(strap(a, V((s*t.x, t.y, 0)), w, .235 if i == 2 else .19, .055, "gold", UP, False))
        P["A1_Limb"+nm] = b
    # 1b: a great geared wheel of oak lying beside the slide, with bars to push
    c = V((.52, -.36, 0)); mb = MB(); N = 14; z0, z1 = .56, .66
    for i in range(N):
        a = 360/N*i; w = 360/N; G = [(a, .27), (a+w*.12, .335), (a+w*.42, .335), (a+w*.54, .27), (a+w, .27)]; cc = tone(OAKL, .08, .4)
        for (p, r), (q, r2) in zip(G, G[1:]): mb.face((pol(r, p, z0), pol(r2, q, z0), pol(r2, q, z1), pol(r, p, z1)), mul(cc, .75), pol(1, (p+q)/2)+pol(.6, p if r2 > r else q if r > r2 else a)*(-1 if r2 > r else 1 if r > r2 else 0)*0)
        mb.face([pol(r, p, z1) for p, r in G]+[pol(.17, a+w, z1), pol(.17, a, z1)], mul(cc, 1.1), UP); mb.face((pol(.17, a, z0), pol(.17, a+w, z0), pol(.17, a+w, z1), pol(.17, a, z1)), mul(cc, .6), -pol(1, a+w/2))
    b = [mb.obj(), place(torus(.225, .014, color="gold", seg=14, sides=4), (0, 0, z1+.004)), place(lathe([(.055, TOP), (.055, z1+.05), (.035, z1+.09), (0, z1+.09)], color=OAKD, sides=8, bevel=0)), tube([(0, 0, z1+.045), (0, 0, z1+.075)], [.062, .062], "gold", 8, "metal"), place(lathe([(.15, TOP), (.12, TOP+.05)], color=OAKD, sides=8, bevel=0))]
    b += [beam(pol(.19, a, z0+.05), pol(-.19, a, z0+.05), .045, .06, OAKD, cuts=0, rings=False) for a in (20, 80, 140)]+[rod(pol(.24, a, z1-.01), pol(.24, a, z1+.19), .020, OAKM, 5) for a in (60, 240)]
    P["B1"] = put(b, c)
    # 2a: an iron fork that lifts a sighting ring over the slide, tipped back towards the sky
    b = []; q = V((0, -.02, 1.62)); tl = 24
    for s in (-1, 1): b += [tube([(s*.155, .02, .82), (s*.175, .02, 1.10), (s*.30, .0, 1.32), (s*.335, -.02, 1.60)], [.034, .032, .030, .022], lambda p, n: mul("iron", 1.5 if n.z > .2 else 1.0), 6, "metal"), place(cbox((.06, .11, .13), (s*.155, .02, .78), "gold", ch=.012, kind="metal")), place(ball(.042, (s*.335, -.02, 1.62), "gold", detail=1, kind="metal"))]
    R_ = [torus(.285, .026, color="gold", seg=20, sides=5), torus(.13, .015, color="gold", seg=12, sides=4)]+[tube([pol(.13, a), pol(.285, a)], [.013, .013], "iron", 4, "metal") for a in (0, 90, 180, 270)]+[gem(.035, .07, (0, 0, 0), 5, "glow_magic")]
    P["A2"] = b+put(put(R_, rot=(90-tl, 0, 0)), q)
    # 2b: barbed bolts standing in a rack
    c = V((-.55, -.34, TOP)); b = [place(cbox((.46, .24, .10), color=OAKD, ch=.015)), beam((-.23, 0, 0), (-.23, .0, .50), .05, None, OAK, (0, 1, 0), 0, False), beam((.23, 0, 0), (.23, .0, .50), .05, None, OAK, (0, 1, 0), 0, False), beam((-.25, -.045, .46), (.25, -.045, .46), .035, .05, OAKL, cuts=0, rings=False), beam((-.25, .045, .46), (.25, .045, .46), .035, .05, OAKL, cuts=0, rings=False)]
    for i in range(4):
        x = (i-1.5)*.115; h = .86+.07*(i % 2); p = V((x*.9, 0, .08)); q = V((x*1.35, 0, h)); d = (q-p).normalized(); b += [tube([p, q], [.021, .021], "d8b27a", 5), tube([q-d*.10, q-d*.04], [.032, .032], "royal", 5)]; mb = MB()
        for y in (0, 90): o = blade([(0, .02), (-.085, -.10), (-.05, .07), (-.075, .06), (0, .30), (.075, .06), (.05, .07), (.085, -.10)], .022, "d3dce8"); b.append(face(place(o, rot=(0, 0, y)), q, d))
    P["B2"] = put(b, c, (0, 0, 8))
    # 3a: the skull of a troll with its two great tusks at the end of the slide
    c = V((0, -2.36, TOP)); b = [beam((0, .04, 0), (0, .04, .36), .11, None, OAKD, (0, 1, 0), 0, False)]
    bone = lambda p, n: mul("e9dfc4", 1.08 if n.z > .3 else .92 if n.z > -.3 else .68)
    b += [tube([(0, .16, .50), (0, .08, .56), (0, -.04, .55), (0, -.13, .47), (0, -.17, .40)], [.09, .155, .165, .125, .07], bone, 8), place(cbox((.23, .12, .09), color=bone, ch=.02), (0, -.12, .31))]
    b += [place(ball(.056, (0, 0, 0), "2a1c14", (1, .7, 1), 1), (s*.078, -.120, .555)) for s in (-1, 1)]+[place(ball(.024, (0, 0, 0), "2a1c14", (.8, .7, 1.4), 1), (s*.024, -.200, .445)) for s in (-1, 1)]
    for s in (-1, 1): b += [tube([(s*.10, -.12, .36), (s*.20, -.18, .34), (s*.29, -.19, .42), (s*.33, -.15, .56), (s*.30, -.10, .70), (s*.24, -.07, .80)], [.050, .056, .052, .042, .026, 0], lambda p, n: mul(mix("c9a86a", "fbf4e0", min(1, max(0, (p.z-.36)/.18))), 1.05 if n.z > -.2 else .85), 7), tube([(s*.17, -.17, .335), (s*.215, -.185, .345)], [.066, .066], "gold", 7, "metal")]
    P["A3"] = put(b, c)
    # 3b: the bolt itself is a lance of golden light; it flies when the bolt flies
    o = T["Bolt"]; Y = [(o.matrix_world @ v.co) for v in o.data.vertices]; y0, y1 = min(p.y for p in Y), max(p.y for p in Y); z = zc+.030
    b = [tube([(0, y0+.10, z), (0, y0+.5, z), (0, y1-.40, z)], [.046, .056, .052], "gold", 6, "glow_eye")]+[tube([(0, y, z), (0, y+.07, z)], [.078, .078], "gold", 7, "metal") for y in (y0+.52, y0+.95, y1-.42)]
    H = [(0, 0), (.13, .02), (.075, .12), (0, .50), (-.075, .12), (-.13, .02)]; b += [face(place(blade(H, .04, "ffd45a", "glow_eye"), rot=(0, 0, r)), V((0, y1-.36, z)), (0, 1, 0), UP) for r in (0, 90)]
    b += [face(blade([(0, 0), (.10, -.06), (.13, -.20), (.0, -.10), (-.13, -.20), (-.10, -.06)], .02, HOLLY), V((0, y1-.30, z+.045)), (0, 1, 0), UP)]
    P["B3_Bolt"] = b; return P
def skin_of(o, keep, lift, fn, tris=500, kind="vc"):
    """A second skin over a piece of the tower: the loose pieces of a mesh for which keep(lowest, highest corner) holds, lifted off by `lift`, painted fn(p, n), thinned out."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); seen, gone = set(), []
    for v in list(bm.verts):
        if v in seen: continue
        st, L = [v], []; seen.add(v)
        while st:
            u = st.pop(); L.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w not in seen: seen.add(w); st.append(w)
        lo, hi = (V([f(u.co[i] for u in L) for i in range(3)]) for f in (min, max))
        if not keep(lo, hi): gone += L
    bmesh.ops.delete(bm, geom=gone, context="VERTS"); bm.normal_update(); me = bpy.data.meshes.new("skin"); bm.to_mesh(me); bm.free(); q = bpy.data.objects.new("skin", me); bpy.context.scene.collection.objects.link(q)
    n = sum(len(p.vertices)-2 for p in me.polygons)
    if n > tris: m = q.modifiers.new("d", "DECIMATE"); m.ratio = tris/n; apply_mods(q)
    N_ = [v.normal.copy() for v in q.data.vertices]
    for v, k in zip(q.data.vertices, N_): v.co += k*lift
    q.data.update(); print("NOTE skin", n, "->", sum(len(p.vertices)-2 for p in q.data.polygons)); return paint(q, fn, kind)
def frost(T):
    P = {}; mid = V((0, .43, 0)); DARK = ("0a2468", "1c4fb4", "3f86e0")
    def shard(at, r, h, d, seed):
        """One dark spear of ice, its tip the only bright thing on it."""
        R = random.Random(seed); d = V(d).normalized(); u = d.cross(V((.3, 1, .1))).normalized(); w = u.cross(d); mb = MB(); q = lambda t, j, k: V(at)+d*h*t+(u*math.cos(2*NP*(j+.1*seed)/5)+w*math.sin(2*NP*(j+.1*seed)/5))*r*k; tl = R.uniform(.60, .72)
        for j in range(5):
            cc = ("1a47a8", "0d2c78", "2458c4", "123a94", "1c4cb0")[j]; n = q(0, j+.5, 1)-q(0, j+.5, 0); mb.face((q(0, j, .8), q(0, j+1, .8), q(tl, j+1, 1), q(tl, j, 1)), [DARK[0]]*2+[cc]*2, n); mb.face((q(tl, j, 1), q(tl, j+1, 1), q(1, 0, 0)), [cc, cc, DARK[2]], n+d*r)
        return mb.obj()
    # 1a: tall spears of dark blue ice that stand round the wings like a hedge
    b = []; SPOT = ((2.14, -.40, .12, 1.12, (.32, .06)), (1.90, .13, .115, 1.06, (.24, .22)), (1.42, .30, .115, 1.12, (.0, .26)), (1.98, -.80, .115, .92, (.30, -.10)), (1.55, -.98, .11, .92, (.05, -.20)), (1.10, -.92, .10, .80, (-.12, -.20)))
    for s in (1, -1):
        for i, (x, y, r, h, d) in enumerate(SPOT): b.append(shard(V((s*x, y, TOP-.03)), r, h, (s*d[0], d[1], 1), i+(s > 0)*9)); b.append(shard(V((s*(x+(.0 if i < 3 else .17)), y+(-.18 if i < 3 else .03), TOP-.03)), r*.62, h*.55, (s*(d[0]+.12), d[1], 1), i+20))
    P["A1"] = b
    # 1b: a sheet of blue ice with a ragged white edge that creeps over the paving round each wing, runes of frost burning in it
    g, m = MB(), MB(); k = 0; R = random.Random(4)
    for s in (1, -1):
        C = [(.92, -.62), (1.10, -.84), (1.40, -.93), (1.74, -.93), (2.00, -.72), (2.15, -.34), (2.05, .02), (1.86, .28), (1.50, .36), (1.22, .30)]; Q = [V((s*x, y, TOP+.030)) for x, y in C]; M_ = V((s*1.55, -.29, TOP+.030)); W = []
        for q0, q1 in zip(Q, Q[1:]): W += [q0.lerp(q1, t) for t in (0, .34, .67)]
        W.append(Q[-1]); n = len(W); E_ = []
        for i, q in enumerate(W): o = (q-M_).normalized(); w = 0 if i in (0, n-1) else 1; E_.append([q-o*.17*w, q+o*.105*w, q+o*(.14+R.uniform(0, .045))*w-UP*.022*w])
        for a, e in zip(E_, E_[1:]):
            c = tone("2f6fc0", .10, .3, R); m.face((a[0], e[0], e[1], a[1]), [mix(c, "9fd4f6", .55)]*2+[c]*2, UP); m.face((a[1], e[1], e[2], a[2]), ["bfe6fb", "bfe6fb", "ffffff", "ffffff"], UP)
        for q in [Q[i].lerp(Q[i+1], .5) for i in range(1, 8)]: u = (M_-q).normalized(); r_ = u.cross(UP); EP.rune(g, lambda x, y, o=0, q=q, u=u, r_=r_: q-u*.02+r_*x+u*y+UP*(.007+o), LETTERS[k % len(LETTERS)], .19, .026); k += 1
    P["B1"] = [m.obj(), g.obj("glow_frost")]
    # 2a: long splinters of ice, each cracked across and held together by nothing, that float round the great crystal over the gold ring
    b = []
    for i in range(6):
        a = 60*i; R = random.Random(i+3); k = 1.05 if i % 2 else .90; O = [(0, -.50), (.17, -.20), (.21, .12), (.03, .62), (-.15, .22), (-.20, -.14)]; X = (.02+R.uniform(-.03, .03), .02)
        for h, L in enumerate(([O[0], O[1], X, O[5]], [O[1], O[2], X], [O[2], O[3], O[4], X], [O[4], O[5], X])):
            m = V((sum(p[0] for p in L)/len(L), 0, sum(p[1] for p in L)/len(L))); W = [m*1.05+(V((x, 0, z))-m)*.94 for x, z in L]; n = len(W); mb = MB(); cc = ("4fb0f0", "2b83dc", "8fdcff", "3a97e6")[h]
            for sg in (1, -1):
                t = m*1.05+V((0, .085*sg, 0))
                for j in range(n): p, q = W[j], W[(j+1) % n]; mb.face((p, q, t), [mix(cc, "ffffff", .30)]*2+[mul(cc, 1.1 if j % 2 else .9)], V((0, sg, 0))+((p+q)/2-m)*.6)
            o = mb.obj(); place(o, scale=k); b.append(face(o, mid+pol(1.25, a, 2.46+.12*(i % 2)), pol(1, a+90)+UP*.32, pol(.35, a)+UP*.9))
    P["A2"] = b
    # 2b: a hoop of silver from which long icicles hang
    from statues_parts import icicles
    c = mid+UP*2.58; R_ = 1.08; b = [place(torus(R_, .042, color="c3cfdf", seg=30, sides=5), c)]
    for i in range(16): a = 22.5*i+4; o = pol(1, a); b.append(icicles((c+o*R_-UP*.03, o), ((.58, .30, .46, .36)[i % 4]*(.6 if abs(math.sin(math.radians(a))) < .75 else 1),), .05, i, 4))
    b += [at_ang(place(cbox((.09, .10, .12), (0, 0, -.06), "f0c04a", ch=.015, kind="metal")), R_, 60*i+30, 2.58, (0, .43)) for i in range(6)]
    P["B2"] = b
    # 3a: a silver crown on the crystal, a white star burning in it
    c = mid+UP*2.74; b = crown(.40, c, .34, 6, "dbe5f1")+[place(ball(.20, (0, 0, 0), detail=1, kind="glow_frost"), c+UP*.44)]
    for i in range(8): a = 45*i; d = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); b.append(face(blade([(-.055, .10), (.055, .10), (0, .46 if i % 2 == 0 else .34)], .03, "ffffff", "vc"), c+UP*.44, d+V((0, 0, 0)), (0, -1, .6)))
    P["A3_Ice2"] = b
    # 3b: long lances of ice that point outwards from the top
    b = []
    for i in range(7):
        a = 360/7*i+12; d = (pol(1, a)+UP*.95).normalized(); at = mid+pol(.18, a, 2.26); L = 1.12; u = d.cross(UP).normalized(); w = u.cross(d); r = lambda t, j, k: at+d*L*t+(u*math.cos(math.pi/2*j)+w*math.sin(math.pi/2*j))*k; mb = MB()
        for j in range(4):
            cc = ("2b83dc", "8fdcff", "c9f3ff", "4fb0f0")[j]; n = r(0, j+.5, 1)-r(0, j+.5, 0); mb.face((r(0, j, .06), r(0, j+1, .06), r(.62, j+1, .110), r(.62, j, .110)), [mix(cc, "1a56b4", .5)]*2+[cc]*2, n); mb.face((r(.62, j, .110), r(.62, j+1, .110), r(1, 0, 0)), mix(cc, "ffffff", .55), n)
        b.append(mb.obj())
    P["B3_Ice2"] = b; return P
def knight(T):
    P = {}; k = 1.5; K_ = lambda p: V(p)*k+UP*.03; hand, ax, ed = V((.69, .14, 1.93)), V((.20, -.12, 1)).normalized(), V((1, .35, 0)); ed = (ed-ax*ed.dot(ax)).normalized(); nn = ax.cross(ed)
    # 1a: a broad golden edge down both sides of the blade, golden laurels at his feet
    mb = MB(); N = 6
    for sg in (-1, 1):
        at = lambda t, w, o=0: K_(hand+ax*t+ed*sg*w+nn*o)
        for i in range(N):
            t0, t1 = .22+(1.12-.22)*i/N, .22+(1.12-.22)*(i+1)/N; wd = lambda t: .185-.045*(t-.22)
            for q in (-1, 1): mb.face((at(t0, wd(t0)-.105, .034*q), at(t1, wd(t1)-.105, .034*q), at(t1, wd(t1), 0), at(t0, wd(t0), 0)), mul(HOLLY, 1.15 if q > 0 else .9), nn*q+ed*sg*.3)
        for q in (-1, 1): mb.face((at(1.12, .0395, .034*q), at(1.12, .1445, 0), at(1.50, 0, 0), at(1.33, 0, .034*q)), mul(HOLLY, 1.2 if q > 0 else .95), nn*q+ed*sg*.3)
    P["A1_Sword"] = [mb.obj("metal")]; b = []
    for y, r in ((-1.20, 180), (1.20, 0)): b += put(laurel(.33, 7, 26, .24), (0, y*.985, .43), (64, 0, r))
    P["A1"] = b
    # 1b: gilded plates on both shoulders
    gold = lambda p, n: mul(HOLLY, 1.15 if n.z > .5 else .95 if n.z > -.1 else .7); sh = skin_of(T["Torso"], lambda lo, hi: (hi.x < -.28 or lo.x > .28) and hi.z > 2.45 and hi.y-lo.y > .5 and hi.x-lo.x > .3, .030, gold, 560, "metal"); vs = [v.co for v in sh.data.vertices]; b = [sh]
    for s in (-1, 1):
        S = [v for v in vs if v.x*s > 0]; c = sum(S, V())/len(S); hi = max(v.z for v in S); b.append(place(star(.15, .05, .05, 8, "ffe08a"), V((c.x+s*.05, c.y, hi+.02)), (90, 0, 0)))
    P["B1_Torso"] = b
    # 2a: a halo of light behind the helm
    c = V((0, -.16, 3.42)); b = [torus(.62, .035, seg=28, sides=4, kind="glow_eye"), torus(.53, .016, seg=24, sides=3, color=HOLLY)]
    for i in range(16): b.append(place(face(blade([(-.045, .67), (.045, .67), (0, .74 if 9 < i < 15 else .95 if i % 2 == 0 else .82)], .018, "ffe9a0", "glow_eye"), V((0, 0, 0)), pol(1, 22.5*i), UP)))
    P["A2_Torso"] = put(b, c, (76, 0, 0))
    # 2b: a great sun on the shield; its rays stand out over the rim, so it is seen from behind too
    m = Matrix.Translation(K_((-.50, .40, 1.17))) @ Euler([math.radians(a) for a in (-9, 4, 27)]).to_matrix().to_4x4(); im = m.inverted(); o = T["ShieldArm"]; X = [im @ (o.matrix_world @ v.co) for v in o.data.vertices]; L = [X[e.vertices[0]].lerp(X[e.vertices[1]], t/8) for e in o.data.edges for t in range(9)]; L = [p for p in L if -.24 < p.y < .12]; b = []
    for i in range(16):
        a = 22.5*i; d = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); r = max([p.dot(d) for p in L if abs(p.x*d.z-p.z*d.x) < .03 and p.dot(d) > .1] or [.5]); l = .07 if d.x > .3 else .36 if i % 2 == 0 else .22; b.append(face(blade([(-.10, r-.08), (.10, r-.08), (0, r+l)], .036, HOLLY), V((0, -.13, 0)), d, (0, 1, 0)))
    b += [lathe([(.30, 0), (.27, .05), (.15, .10), (0, .12)], color=lambda p, n: mul(HOLLY, 1.1 if n.z > .7 else .9), sides=16, bevel=0, kind="metal")]; b[-1] = place(b[-1], (0, .06, .04), (-90, 0, 0)); b.append(place(star(.30, .10, .04, 8, "ffe9a0", R2=.24), (0, .17, .04)))
    for o in b: o.data.transform(m)
    P["B2_ShieldArm"] = b
    # the same sun sewn on the back of the cloak, for the player looks at his back: every corner of it laid on the folds
    v, f = world(T["Cape"]); tree = BVHTree.FromPolygons(v, f); z0, z1 = min(p.z for p in v), max(p.z for p in v); cx = (min(p.x for p in v)+max(p.x for p in v))/2; mb = MB()
    def sewn(r, a, o=.058):
        x, z = cx+r*math.cos(math.radians(a)), z0+(z1-z0)*.40+r*math.sin(math.radians(a)); h = tree.ray_cast(V((x, -4, z)), V((0, 1, 0)), 9)[0]; return V((x, h.y-o, z)) if h else None
    Y_ = [(h.z, h.y) for h in (sewn(r_, a_, .02) for r_ in (0, .12, .23) for a_ in range(0, 360, 15)) if h]; mz = sum(z for z, y in Y_)/len(Y_); my = sum(y for z, y in Y_)/len(Y_); sl = sum((z-mz)*(y-my) for z, y in Y_)/sum((z-mz)**2 for z, y in Y_); off = min(y-my-sl*(z-mz) for z, y in Y_)
    def boss(r, a, o):          # its middle is a stiff round plate that lies on the highest folds
        x, z = cx+r*math.cos(math.radians(a)), z0+(z1-z0)*.40+r*math.sin(math.radians(a)); return V((x, my+sl*(z-mz)+off-o, z))
    def cloth_(q, c):
        if all(q): mb.face(q, c, V((0, -1, .3)))
    for i in range(16):
        a, b_ = 22.5*i, 22.5*(i+1); m_ = (a+b_)/2; L = .56 if i % 2 == 0 else .43; cloth_([boss(0, a, .075), boss(.13, a, .06), boss(.13, b_, .06)], "ffe08a"); cloth_([boss(.13, a, .06), boss(.23, a, .02), boss(.23, b_, .02), boss(.13, b_, .06)], HOLLY); cloth_([boss(.23, a, .02), boss(.23, a, -.05), boss(.23, b_, -.05), boss(.23, b_, .02)], mul(HOLLY, .7))
        cloth_([sewn(.255, m_-9), sewn(.255, m_+9), sewn((.255+L)/2, m_+3.4), sewn((.255+L)/2, m_-3.4)], mul(HOLLY, 1.1)); cloth_([sewn((.255+L)/2, m_-3.4), sewn((.255+L)/2, m_+3.4), sewn(L, m_)], mul(HOLLY, 1.1))
    P["B2_Cape"] = [spare(mb.obj())]
    # 3a: long white feathers between the marble ones, a quill of light in each
    for s, nm in ((1, "WingR"), (-1, "WingL")):
        o = T[nm]; J = [K_((s*x, y, z)) for x, y, z in ((.05, -.36, 1.62), (.21, -.45, 1.74), (.37, -.53, 1.92), (.49, -.58, 2.13), (.55, -.59, 2.37), (.575, -.55, 2.60))]; b = []
        for i, (j, l) in enumerate(((4.9, 1.50), (4.1, 1.55), (3.3, 1.50), (2.5, 1.35), (1.7, 1.10))):
            q = (i+.5)/5; a = J[int(j)].lerp(J[min(5, int(j)+1)], j-int(j)); w = V((s*(.24+.64*q**.6), -.04-.60*q, 1-.80*q)).normalized(); f = [blade([(-.05, .10), (.06, .10), (.15, l*.50), (.15, l*.74), (.07, l*.92), (0, l), (-.09, l*.88), (-.15, l*.68), (-.12, l*.42)], .030, "ffffff", "vc")]; m = MB()
            for sg in (1, -1): m.face([V((x, sg*y, z)) for x, y, z in ((-.016, .024, l*.30), (.016, .024, l*.30), (.022, .042, l*.58), (0, .010, l*.95), (-.022, .042, l*.58))], "ice", V((0, sg, 0)))
            b += [face(o, a-V((0, .07, 0)), w, V((0, 1, .6))) for o in f+[spare(m.obj("glow_frost"))]]
        P["A3_"+nm] = b
    # 3b: the red cloak of the executioner, its clasps red stones
    cp = T["Cape"]; bm = bmesh.new(); bm.from_mesh(cp.data); bm.transform(cp.matrix_world); bm.faces.index_update(); la = cp.data.color_attributes["Col"].data; mb = MB(); NV = {}; bm.normal_update()
    for f in bm.faces:
        for v in f.verts: k_ = tuple(round(x, 3) for x in v.co); NV[k_] = NV.get(k_, V((0, 0, 0)))+f.normal
    for f in bm.faces:          # his own cloak once more, a finger's breadth further out: what was blue is red, the hem stays gold
        cs = [tuple(la[i].color)[:3] for i in cp.data.polygons[f.index].loop_indices]; blue = lambda c: c[2] > c[0]*1.3; mb.face([v.co+NV[tuple(round(x, 3) for x in v.co)].normalized()*.013 for v in f.verts], [tuple(x*min(1.5, c[2]/col("royal")[2]) for x in col("b01e22")) if blue(c) else c for c in cs], f.normal)
    bm.free(); P["B3_Cape"] = [spare(mb.obj())]; P["B3_Torso"] = [place(lathe([(.125, 0), (.125, .03), (.09, .07), (0, .10)], color="d0161c", sides=10, bevel=0), K_((s*.27, -.29, 1.71)), (90, 0, 0)) for s in (-1, 1)]; return P
# ================================================================ bringing a tower in, shade, checks, pictures
def bring(name):
    """The tower's .glb at the first moment of its blow (its rest), with the kit's materials. Returns its parts by name."""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, "towers", name+".glb")); new = [o for o in bpy.data.objects if o not in old]
    for o in new:
        if o.type == "MESH":
            if o.data.color_attributes: o.data.color_attributes[0].name = "Col"
            for i, m in enumerate(o.data.materials): o.data.materials[i] = mat(m.name.split(".")[0] if m else "vc")
        if o.animation_data: o.animation_data.action = None
    moment(new, "fire", 0); return {o.name.split(".")[0]: o for o in new}
def moment(objs, clip_, f):
    for o in objs:
        if o.animation_data:
            for tr in o.animation_data.nla_tracks: tr.mute = tr.name.split(".")[0] != clip_
    bpy.context.scene.frame_set(f); bpy.context.view_layer.update()
def up(o, names):
    while o:
        if o.name.split(".")[0] in names: return True
        o = o.parent
    return False
def world(o): m = o.matrix_world; return [m @ v.co for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons]
def bake(o, others, ao=.5, rays=28, reach=.7, keep=.72):
    """Contact shade as kit.shade_all has it, from the tower and the part itself, on the part alone."""
    Vx, F = [], []
    for q in others+[o]: v, f = world(q); n = len(Vx); Vx += v; F += [[n+i for i in p] for p in f]
    n = len(Vx); Vx += [V(p) for p in ((-9, -9, 0), (9, -9, 0), (9, 9, 0), (-9, 9, 0))]; F.append([n, n+1, n+2, n+3]); tree = BVHTree.FromPolygons(Vx, F); R = random.Random(1); dirs = []; me = o.data; me.set_sharp_from_angle(angle=math.radians(38)); la = me.color_attributes["Col"].data; sp = me.attributes.get("spare"); sp = [a.value for a in sp.data] if sp else None
    while len(dirs) < rays:
        d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))
        if .1 < d.length < 1: dirs.append(d.normalized())
    for p in me.polygons:
        if me.materials[p.material_index].name.startswith("glow"): continue
        for li in p.loop_indices:
            pos = me.vertices[me.loops[li].vertex_index].co.lerp(p.center, .06)+p.normal*.008; hit = w = 0
            for d in dirs:
                e = d if d.dot(p.normal) > 0 else -d; q = e.dot(p.normal); w += q; h = tree.ray_cast(pos, e, reach)
                if h[0] is not None: hit += q*(1-h[3]/reach)
            a = 1-ao*min(1, 1.5*hit/max(w, 1e-6)); a = a+(1-a)*keep if sp and sp[p.index] else a; c = la[li].color; la[li].color = (c[0]*(a+.05*(1-a)), c[1]*a, c[2]*(a+.10*(1-a)), 1)
    if sp: me.attributes.remove(me.attributes["spare"])
def seen(T, parts, lvl, picks):
    """Which parts of the tower and of the trims stand there at this level with these picks."""
    for n, o in T.items(): o.hide_render = (lvl < 2 and up(o, ("Lv2",))) or (lvl < 3 and up(o, ("Lv3",)))
    for n, o in parts.items(): o.hide_render = not any(key(n) == p for p in picks)
key = lambda n: n.lstrip("H").split("_")[0]
def snap(name, tower, turn=0, zoom=1.0):
    sp, ay, az = SPAN[tower]; s = bpy.context.scene; yaw = math.radians(60*turn); w = s.world or bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.60, .74, .98, 1); b.inputs[1].default_value = .62
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = int(ARG.get("n", 8)); s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.threads_mode = "FIXED"; s.render.threads = 4; W, H = (int(x) for x in ARG.get("size", "520x460").split("x")); s.render.resolution_x, s.render.resolution_y = W, H; s.view_settings.view_transform = "Standard"
    l = bpy.data.lights.new("l", "SUN"); l.energy = 3.1; l.color = (1, .93, .80); l.angle = .02; o = bpy.data.objects.new("_l", l); o.rotation_euler = (math.radians(40), 0, math.radians(-48)+yaw); s.collection.objects.link(o); made = [o]
    c = bpy.data.cameras.new("c"); c.sensor_fit = "VERTICAL"; c.angle = math.radians(24); o = bpy.data.objects.new("_c", c); s.collection.objects.link(o); made.append(o); s.camera = o; p = math.radians(float(ARG.get("pitch", 52))); at = V((0, ay if turn == 0 else 0, az)); dist = sp*zoom*H/W/2/math.tan(math.radians(12)); o.location = at+V((math.sin(yaw)*math.cos(p), -math.cos(yaw)*math.cos(p), math.sin(p)))*dist; o.rotation_euler = (at-o.location).to_track_quat("-Z", "Y").to_euler()
    s.render.filepath = os.path.join(SHOTS, name+".png"); bpy.ops.render.render(write_still=True); [bpy.data.objects.remove(o) for o in made]
def ground(shape):
    mb = MB(); C = shapes.centres(shape); own = {(round(c[0], 2), round(c[1], 2)) for c in C}
    for i in range(-5, 6):
        for j in range(-6, 7): c = V((C[0][0]+1.5*i, C[0][1]+3**.5*(j+.5*(i % 2)), 0)); mb.face([c+pol(.975, 60*q, -.004) for q in range(6)], mix(mul("grass", .92+.04*((i*7+j*3) % 4)), "grass_light", .25), UP)
    mb.face([(-12, -12, -.03), (12, -12, -.03), (12, 12, -.03), (-12, 12, -.03)], "4a6b33", UP); return mb.obj(name="_ground")
def check(name, T, parts):
    """Every pair of parts of different steps, and every part against all that moves (but the part it rides on), all through both clips and wherever the Head may look."""
    objs = list(T.values()); mesh = {n: o for n, o in T.items() if o.type == "MESH" and n != "Foot"}; bad = {}; lo = {}
    def still(o):
        while o:
            if o.animation_data and o.animation_data.nla_tracks or o.name.split(".")[0] == "Head" and name in SWING: return False
            o = o.parent
        return True
    fixed = {n for n, o in mesh.items() if still(o)}; swings = SWING.get(name, (0,))
    for clip_, F in (("fire", range(0, 54, 2)), ("idle", range(0, 73, 12))):
        for f in F:
            moment(objs, clip_, f); tr = {n: BVHTree.FromPolygons(*world(o)) for n, o in {**mesh, **parts}.items()}
            for a in (swings if clip_ == "fire" else swings[:1]):
                m = Matrix.Rotation(math.radians(a), 4, "Z"); turned = lambda n, o: name in SWING and up(o, ("Head",)); tt = dict(tr)
                if a:
                    for n, o in {**mesh, **parts}.items():
                        if turned(n, o): v, q = world(o); tt[n] = BVHTree.FromPolygons([m @ x for x in v], q)
                for n, o in parts.items():
                    st = int(key(n)[1])
                    for q, p in {**mesh, **parts}.items():
                        if q == n or (q in parts and (int(key(q)[1]) >= st)) or q == n.partition("_")[2] or (q in mesh and ((st < 2 and up(p, ("Lv3",)) and False))): continue
                        if q in fixed and still(o) and (clip_, f, a) != ("fire", 0, swings[0]) : continue
                        c = len(tt[n].overlap(tt[q]))
                        if c > bad.get((n, q), (0,))[0]: bad[(n, q)] = (c, clip_, f, a)
    moment(objs, "fire", 0); print("NOTE cuts", name, *["\nNOTE   %s x %s: %d at %s %d head %d%s" % (n, q, *v, " (stands on it)" if q in fixed else "") for (n, q), v in sorted(bad.items())])
ALL = dict(archer=archer, pikes=pikes, mangonel=mangonel, ballista=ballista, frost=frost, knight=knight)
if __name__ == "__main__":
    for name in (ARG["only"].split(",") if ARG.get("only") else list(ALL)):
        RND.seed(7); reset(); [mat(k) for k in ["vc", "metal"]+["glow_"+g for g in GLOW]]; T = bring(name); made = ALL[name](T); parts = {}
        for n, L in made.items(): o = join([x for x in L if x], n); strip_down(o, -.93 if n.startswith("A2") and name == "archer" else -.85); parts[n] = o
        for n, o in parts.items(): st = int(key(n)[1]); seen(T, {}, st, ()); bake(o, [t for t in T.values() if t.type == "MESH" and not t.hide_render])
        count = {}
        for n, o in parts.items(): count[key(n)] = count.get(key(n), 0)+sum(len(p.vertices)-2 for p in o.data.polygons)
        print("NOTE", name, "triangles", dict(sorted(count.items())), flush=True)
        for n, o in parts.items():
            host = n.partition("_")[2] or ("Head" if n[0] == "H" else "")
            if host: w = o.matrix_world.copy(); o.parent = T[host]; o.matrix_parent_inverse = T[host].matrix_world.inverted()
        bpy.context.view_layer.update()
        if "check" in ARG: check(name, T, parts)
        if "shots" in ARG:
            moment(T.values(), "idle", 0); g = ground(SHAPE[name]); f0 = -30*shapes.FRONT.get(SHAPE[name], 0) if name in SWING else 0; turn_ = int(ARG.get("turn") or 0)
            if f0: h = bpy.data.objects.new("swing", None); bpy.context.scene.collection.objects.link(h); T["Head"].parent = h; h.rotation_euler.z = math.radians(f0)
            for v in (ARG["views"].split(",") if ARG.get("views") else ["A1", "A2", "A3", "A1A2A3", "B1", "B2", "B3", "B1B2B3"]):
                picks = [v[i:i+2] for i in range(0, len(v), 2)]; seen(T, parts, max(int(p[1]) for p in picks), picks)
                if "fire" in ARG: moment(T.values(), "fire", int(ARG["fire"]))
                snap("trim_%s_%s%s" % (name, v, "_t%d" % turn_ if turn_ else ""), name, turn_, float(ARG.get("zoom", 1)))
            print("OK pictures", name, flush=True); bpy.data.objects.remove(g)
        moment(T.values(), "fire", 0)
        for o in parts.values(): o.parent = None; o.matrix_parent_inverse.identity(); o.hide_render = False
        for o in T.values(): bpy.data.objects.remove(o)
        for o in list(bpy.context.scene.objects):
            if o.name.split(".")[0] not in parts: bpy.data.objects.remove(o)
        export("upgrades", name)
