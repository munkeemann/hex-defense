"""Archer Tower: a round white watchtower with an open top, and the men who stand on it. Tower and figure are two models: the game puts one to four men on the tower and turns each of them for himself.
    python art/build.py archer.py [--only=tower,man]              game/assets/towers/archer.glb and archer_man.glb
    python art/build.py trim_a.py --only=archer --check           its six upgrade parts (archer_trim below)
    python art/build.py archer.py --view=name "--put=aab:0,40,200 / b:0@.1 / ..." [--night] [--yaw=0,90] [--span=3] [--cell=420] [--cols=4]      pictures: picks : where each man looks, in degrees clockwise from the camera's far side @ moment of "fire"; one cell for each and for every --yaw
Tower: Foot, Base, Lantern, Pennant, Lv2, Lv3; empty nodes on the floor: Stand (one man, the middle), Ring2_1.. Ring3_1.. Ring4_1.. (that many men), Stand2 to Stand4 (= Ring4_2 to Ring4_4).
Figure, .98 tall, feet at 0, looks to +Y: Legs, Body, Face, BowArm, UpperR, ForeR, Arrow; Cloak or CloakRoyal (their hoods ride in them); one of Bow, BowB1, BowB2, BowB3 (their strings ride in them); Muzzle.
He stands sideways as archers do, the bow leans to his right: so it is a bow, not a line, for an eye right behind or before him. "fire": full draw, loose at .10 s, a new arrow from the quiver, half drawn again at .57 s = the pose of "idle"."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big
import units as U
ARGS = {a[2:].split("=", 1)[0]: a.split("=", 1)[1] if "=" in a else "" for a in sys.argv if a.startswith("--")}
M = dict(c="f7f2e8", low="marble_shade"); OAK, OAKD, OAKL = "84572f", "5f3d23", "b9854f"; LEATHER = "7d4526"; STEEL = "c6d0dd"
D = 1.20; RI, RO = .665, .80          # the floor; the parapet inside and outside
RINGS = {2: (.34, 0), 3: (.40, 90), 4: (.435, 45)}          # how many men -> how far from the middle, the angle of the first
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
def put(L, at=(0, 0, 0), rot=(0, 0, 0), k=1.0): return [place(o, at, rot, k) for o in L if o]
def part(L, name, at=(0, 0, 0)): o = join([x for x in L if x], name); return pivot(o, at)
def lit(c, a=1.18, b=.82): return lambda p, n: mul(c, a if n.z > .3 else 1.0 if n.z > -.3 else b)
# ================================================================ THE TOWER
def annulus(r0, r1, z, c, n=24):
    mb = MB(); p = lambda r, i: hx(r, 360*i/n, z)
    for i in range(n): mb.face((p(r0, i), p(r1, i), p(r1, i+1), p(r0, i+1)), mul(c, 1.03 if i % 3 else .95), UP)
    return mb.obj()
def lathe_open(P, c, n=24):
    """A band without lids."""
    mb = MB()
    for (r0, z0), (r1, z1) in zip(P, P[1:]):
        for i in range(n): a, b = 360*i/n, 360*(i+1)/n; mb.face((hx(r0, a, z0), hx(r0, b, z0), hx(r1, b, z1), hx(r1, a, z1)), c, hx(1, a))
    return mb.obj()
def tower():
    RND.seed(7); foot = pave("dot", hide=lambda x, y: math.hypot(x, y) < .66, front=False); b = []
    # ---- the shaft, a round step under it, the wall-walk on a ring of stone brackets
    b += [round_wall(.655, .575, TOP-.03, 1.0, 4, 9, 5, .03, holes=[(253, 287, .60)], lo=True, **M)]; sk = Skin(b)
    b += [at_ang(door(.24, .46, seed=3, fan=True), .665, 270, TOP)]+[against(window(.13, .27, seed=a), sk.at(a, .42), -.006) for a in (210, 330, 90)]
    b += [crack(sk, sk.at(a, z), d, l, .014, i) for i, (a, z, l, d) in enumerate(((236, .86, .3, (.15, 0, -1)), (62, .8, .34, (0, 0, -1)), (180, .74, .34, (.1, .2, -1))))]
    b += [ivy(sk, [(352, .12), (356, .4), (350, .68), (342, .86)], 20, .06, .055, 4)]
    for i in range(12): b.append(at_ang(cprism([(-.05, 0), (.05, 0), (.05, .17), (-.05, .17)], .20, (0, .05, 0), lambda p, n: mul("ddd6ca", 1.05 if n.z > -.3 else .7)), .60, 15+30*i, .92))
    b += [lathe([(.60, 1.0), (.70, 1.055), (RO, 1.085), (RO, 1.10)], color=lambda p, n: mul("d8d1c5", .85), sides=24, bevel=0)]
    # ---- the parapet: one course of long blocks, twelve teeth; the gaps look to the corners and sides of the hexagon
    top = D+.13; mb = MB(); q = RO-.02; courses(mb, lambda t, z: hx(q, 360*t, z), 1.085, top, 1, 12, True, random.Random(3), M["c"], bend=lambda z: q, lo=True, depth=.022, low=M["low"]); b += [mb.obj(), lathe_open([(q-.004, 1.085), (q-.004, top)], joint(M["c"])), annulus(RI, RO+.002, top, mix("marble", "snow", .4))]; mb = MB()
    for i in range(24): p, q = hx(RI, 15*i), hx(RI, 15*i+15); mb.face((p+UP*(D-.02), q+UP*(D-.02), q+UP*top, p+UP*top), mul("d5cec2", .92 if i % 3 else 1.03), -(p+q))
    b.append(mb.obj()); b += [at_ang(hewn(.235, .130, .150, (0, 0, 0), "f7f2e8", rough=.07, taper=.95, ch=.022, seed=i+3), (RI+RO)/2+.002, 15+30*i, top-.012) for i in range(12)]
    # ---- the oak floor
    b.append(lathe([(.68, D-.05), (0, D-.049)], color=mul(OAKD, .55), sides=18, bevel=0)); w = .134
    for i in range(10): y = (i-4.5)*w; l = 2*math.sqrt(max(.01, .705**2-(abs(y)+.02)**2)); b.append(place(plank(l, w-.008, .045, "d3a56c" if i % 2 else "c4955c", 0, 2, i+3), (0, y, D-.045)))
    b += [cbox((.17, .10, .03), (0, -.705, top+.005), "e6dfd2", ch=.008)]
    # ---- his arrows for the day: a keg on a bracket in the gap toward one corner. The lantern and the flag likewise stand off the wall, where no bow passes
    b += shelf(60)+quiver_keg(60)
    p = hx(.80, 0, 1.13); hk = hx(.93, 0, 1.17); b += [tube([p, hx(.87, 0, 1.22), hk], [.020, .018, .014], "iron", 5, "metal")]
    F = hx(.875, 120); b += [tube([F+UP*1.02, F+UP*2.20], [.024, .017], lit(OAKL), 6), ball(.036, F+UP*2.22, "gold", detail=1, kind="metal")]+[cbox((.09, .09, .05), hx(.845, 120, z), "iron", (0, 0, 120), ch=.01, kind="metal") for z in (1.10, 1.24)]
    base = strip_down(join(b, "Base"), -.85); ln = lantern(1.35); place(ln, hk); ln = part([ln], "Lantern", hk); parent(ln, base); T = 2.4
    idle = {ln: {"rot": [(T*k/8, (8*math.sin(2*math.pi*k/8), 6*math.sin(2*math.pi*k/8+1.1), 0)) for k in range(9)]}}; pn, k_ = pennant(F+UP*2.09, .42, .19, 3, base, ang=160); idle.update(k_)
    # ---- level 2: gold on the teeth, a band of gold and blue below the walk. Level 3: a crown of gold between them, a second flag
    L = [at_ang(place(cap_stone(.25, .145, .034, "gold"), (0, -.0725, 0)), (RI+RO)/2+.002, 15+30*i, top+.150) for i in range(12)]+[hoop(RO+.002, 1.115, .05, 24, 12, "gold", .022, seed=1), hoop(.588, .84, .055, 18, 0, "royal", .02, seed=2, kind="vc")]
    lv = part(L, "Lv2"); parent(lv, base)
    L = [at_ang(place(finial(0, .52), (0, 0, .018)), (RI+RO)/2, 15+30*i, top+.17) for i in range(0, 12, 2)]; F = hx(.875, 20, 0)
    L += [tube([F+UP*1.02, F+UP*2.05], [.024, .017], "gold", 6, "metal"), place(star(.10, .035, .03, R2=.07), F+UP*2.12), cbox((.09, .09, .05), hx(.845, 20, 1.10), "gold", (0, 0, 20), ch=.01, kind="metal")]
    l3 = part(L, "Lv3"); parent(l3, lv); p2, k_ = pennant(F+UP*1.93, .38, .17, 3, l3, "Pennon", ang=20, ph=1.5); idle.update(k_)
    # ---- where the men stand
    empty("Stand", (0, 0, D))
    for n, (r, a) in RINGS.items():
        for i in range(n):
            empty("Ring%d_%d" % (n, i+1), hx(r, a+360*i/n, D))
            if n == 4 and i: empty("Stand%d" % (i+1), hx(r, a+90*i, D))
    clip("idle", T, idle, loop=True); shade_big(reach=.7, ao=.46)
    n = lambda o: (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(n(c_) for c_ in o.children); print("NOTE archer", tris(), "triangles; Foot", n(foot), "Lv2+3", n(lv)); export("towers", "archer")
def shelf(a, w=.30, z=D+.02, c=OAK):
    """A board on two oak struts before a gap of the parapet, toward the angle a: within reach of a hand, out of the way of every bow."""
    return [at_ang(o, 0, a) for o in [cbox((w, .21, .035), (0, .885, z-.035), OAKL, ch=.008)]+[beam((s*w*.34, .60, z-.30), (s*w*.34, .955, z-.03), .05, None, c, (1, 0, 0), 0, False, s+a) for s in (-1, 1)]]
def shaft_(p, d, l, feather="royal", head=False, r=.0115):
    """An arrow in a rack or quiver: what shows of it is feathers, or a steel point."""
    p, d = V(p), V(d).normalized(); s = d.cross(V((.2, .9, .1))).normalized(); u = s.cross(d); q = p+d*l; o = [tube([p, q], [r, r], "e2bd86", 4)]
    if head: return o+[aim(lathe([(.012, 0), (.034, .05), (0, .17)], color=lambda p, n: mul(STEEL, 1.25 if n.x < 0 else .9), sides=4, bevel=0, kind="metal"), q-d*.02, d)]
    mb = MB()
    for k in range(3):
        w = s*math.cos(2.1*k)+u*math.sin(2.1*k); t = w.cross(d); F = [q-d*.125, q-d*.095+w*.042, q-d*.005+w*.042, q-d*.02]
        for g in (1, -1): mb.face([f+t*.002*g for f in F], [mul(feather, .85), feather, mix(feather, "snow", .3), feather], t*g)
    return o+[spare(mb.obj())]
def quiver_keg(a, r=.105, h=.22, z=D+.02, n=6, blue=False):
    c = hx(.885, a, z); q = [lathe([(r*.86, 0), (r*1.03, h*.5), (r*.94, h)], color=lambda p, n: mul(OAKL if int(math.degrees(math.atan2(p.y, p.x))//36) % 2 else "a06e3e", 1.0 if n.z < .5 else .4), sides=10, bevel=0)]+[lathe([(r*k, h*t), (r*k, h*(t+.14))], color="gold" if blue else "iron", sides=10, bevel=0, kind="metal") for t, k in ((.10, .99), (.74, 1.02))]; b = put(q, c)
    for i in range(n): d = hx(1, 360*i/n+20); b += shaft_(c+d*r*.45+UP*(h-.06), d*.16+UP, .27+.035*(i % 3), "royal" if (i % 2) != blue else "f6f2e8")
    return b
# ================================================================ THE MAN
SIZE = 1.08; YAW = -42; AX, AZ = .045, .755          # how far his chest is turned from his target; the line of the arrow
HALF, FULL, ARROW = .12, .04, .46; GRIP = V((AX, .41, AZ-.012)); CANT = 36
ch = lambda x, y, z: Matrix.Rotation(math.radians(YAW), 3, "Z") @ V((x, y, z))          # from the frame of his chest (he looks to +Y there, right hand +X) to the world
SL, SR, HIP, NECK = ch(-.135, .0, .69), ch(.135, 0, .69), V((0, 0, .42)), V((0, 0, .745)); L1, L2 = .195, .215
def turned(L): return [place(o, rot=(0, 0, YAW)) for o in L]
def ringed(mb, G, col_, closed=True):
    for j in range(len(G)-1):
        n = len(G[j])
        for i in range(n if closed else n-1): q = (i+1) % n; mb.face((G[j][i], G[j][q], G[j+1][q], G[j+1][i]), [col_(i, j), col_(q, j), col_(q, j+1), col_(i, j+1)])
def elbow(S, H, hint=(.55, -.55, .20)):
    d = H-S; l = min(d.length, L1+L2-.002); u = d.normalized(); a = (L1*L1-L2*L2+l*l)/(2*l); h = V(hint); h = (h-u*h.dot(u)).normalized(); return S+u*a+h*math.sqrt(max(0, L1*L1-a*a))
def legs():
    b = []
    for s, hip, f, t in ((-1, ch(-.066, 0, .42), V((-.035, .145, 0)), -20), (1, ch(.066, 0, .42), V((.035, -.145, 0)), -72)):
        k = hip.lerp(f+UP*.06, .5)+hx(.018, 90+t); an = f+UP*.07; b += [tube([hip, k, k.lerp(an, .35)], [.080, .066, .060], lit("e9e4d6", 1.05, .8), 5), tube([k.lerp(an, .15), an], [.074, .058], lit("6e4326"), 6), tube([k.lerp(an, .10), k.lerp(an, .30)], [.082, .079], lit("8d5a35"), 6)]
        b.append(place(U.bx((.098, .185, .085), (0, .030, 0), lit("5a341d"), bevel=.018, taper=(.85, .78)), f, (0, 0, t)))
    return b
def torso():
    """An ivory tunic with a blue hem, a broad belt, a strap across the chest: in the frame of his chest."""
    N = 10; F = lambda i, k: 1+.09*k*(1 if i % 2 else -1); H = [(.265, .182, 1), (.295, .176, .9), (.42, .128, .1), (.58, .152, 0), (.685, .140, 0), (.745, .06, 0)]; mb = MB()
    G = [[V((math.cos(2*math.pi*i/N)*r*F(i, k), math.sin(2*math.pi*i/N)*r*.80*F(i, k), z)) for i in range(N)] for z, r, k in H]; ringed(mb, G[1:], lambda i, j: mul("f3eee0", (1.08 if i % 2 else .84)*(.84+.05*j))); ringed(mb, G[:2], lambda i, j: mul("royal", 1.25 if i % 2 else .9)); b = [spare(mb.obj())]
    b += [place(lathe([(.134, .395), (.143, .405), (.137, .455), (.128, .465)], color=lit("6b3d22", 1.3), sides=N, bevel=0), scale=(1, .84, 1)), cbox((.06, .02, .055), (0, .118, .402), "gold", ch=.008, kind="metal"), U.bx((.075, .06, .085), (.125, .045, .33), lit(LEATHER), bevel=0)]
    b += [tube([(-.120, .085, .47), (-.03, .135, .57), (.07, .112, .67), (.105, .03, .725)], [.018]*4, lit(LEATHER), 5)]; return b
def quiver(fancy=False):
    """On his back, slanting to the right shoulder; the mouth full of white and blue feathers."""
    p, q = V((-.075, -.215, .385)), V((.105, -.200, .735)); d = (q-p).normalized(); b = [tube([p, q], [.048, .064], lit("9a4f2a", 1.25), 7)]+[tube([p.lerp(q, t), p.lerp(q, t+.07)], [r, r+.002], "gold_dark" if t > .5 else lit("5a341d"), 7, "metal" if t > .5 else "vc") for t, r in ((.02, .053), (.93, .068))]
    s = d.cross(V((0, 1, 0))).normalized(); u = s.cross(d)
    for i in range(5): a = 2*math.pi*i/5+.4; w = s*math.cos(a)+u*math.sin(a); b += shaft_(q-d*.05+w*.026, d+w*.20, .20+.03*(i % 2), "royal" if i in (1, 3) else "fbf8f0")
    return b
def face():
    c = V((0, .026, .848)); f = MB()
    for s in (-1, 1):
        e = lambda x, z, y=0: V((s*(.034+x), .1095+y-abs(.034+x)*.35, .844+z)); f.face([e(-.013, -.018), e(.014, -.016), e(.013, .012), e(-.012, .012)], "2a2030", (0, 1, 0)); f.face([e(-.019, .021, .004), e(.021, .025, -.004), e(.021, .037, -.004), e(-.017, .034, .004)], "6b3d1f", (0, 1, .1))
    b = [ball(.090, c, "skin", (.95, .97, 1.08), 2), U.bx((.026, .036, .040), c+V((0, .092, -.030)), mix("skin", "d9765a", .25), bevel=0, taper=.6), spare(f.obj())]
    b += [ball(.050, c+V((0, .046, -.072)), lit("a5673a", 1.2), (1.15, .9, .62), 1)]          # a short brown beard
    b += [tube([c+V((-.080, .030, .064)), c+V((-.03, .062, .086)), c+V((.04, .062, .084)), c+V((.080, .030, .060))], [.020, .026, .024, .018], lit("8a5128", 1.25), 5)]; return b
def hood(c, rim, metal=False, inner="16264f"):
    """A deep hood with a point that falls back; the face looks out of it. Lofted from the brim to the tip."""
    N = 9; S = [(.040, .110, .122, .866), (.045, .128, .142, .868), (.004, .134, .146, .866), (-.060, .122, .130, .858), (-.135, .076, .080, .826), (-.235, .005, .005, .745)]; mb = MB(); PH = math.pi/2          # a seam over the crown
    G = [[V((math.cos(2*math.pi*i/N+PH)*rx, y+(.022*math.sin(2*math.pi*i/N+PH) if j < 3 else 0), z+math.sin(2*math.pi*i/N+PH)*rz)) for i in range(N)] for j, (y, rx, rz, z) in enumerate(S)]
    ringed(mb, G[2:], lambda i, j: mul(c, ((1.32 if i % N == 0 else 1)*(.66+.42*max(0, min(1, (math.sin(2*math.pi*i/N+PH)+1)/2))))*(1.05-.03*j))); r = MB(); ringed(r, [[p+V((0, 0, 0)) for p in G[1]], [p.lerp(q, .55)*1 for p, q in zip(G[1], G[2])], G[2]], lambda i, j: mul(rim if j < 2 else c, 1.05)); ringed(r, G[:2], lambda i, j: mul(rim, 1.15))
    back = [V((p.x*.92, -.01, .855+(p.z-.855)*.92)) for p in G[0]]; ringed(mb, [back, G[0]], lambda i, j: inner); return [spare(mb.obj()), spare(r.obj())]
def cloak(royal=False):
    """Mantle over the shoulders and a short cape down his back, in the frame of his chest. royal: deeper blue, white fur, hems of gold."""
    c = "2a4fb4" if royal else "3b74d8"; hem = "gold" if royal else mul("royal", 1.55); N = 10; mb, g = MB(), MB(); e = lambda a, r, z: V((math.cos(a)*r, math.sin(a)*r*.84, z))
    for i in range(N):
        a0, a1 = 2*math.pi*i/N, 2*math.pi*(i+1)/N; am = (a0+a1)/2; cc = mul(c, 1.22 if i % 2 else .98); low = .585
        mb.face((e(a0, .186, low+.03), e(am, .192, low), e(a1, .186, low+.03), e(a1, .150, .700), e(a0, .150, .700)), [cc, mul(cc, .85), cc, cc, cc], e(am, 1, .6)); mb.face((e(a0, .150, .700), e(a1, .150, .700), e(a1, .075, .765), e(a0, .075, .765)), mul(cc, 1.12), e(am, 1, 1))
        for x, y in ((a0, am), (am, a1)): z = lambda t: low if t == am else low+.03; r = lambda t: .192 if t == am else .186; g.face((e(x, r(x)+.004, z(x)-.008), e(y, r(y)+.004, z(y)-.008), e(y, r(y)+.002, z(y)+.018), e(x, r(x)+.002, z(x)+.018)), hem, e(am, 1, .3))
    A = [math.radians(200+140*i/7) for i in range(8)]; R = [(.690, .130, 0), (.54, .184, .5), (.345, .232, 1), (.315, .240, 1.05)]; P = lambda q: [[e(a, r*q*(1+.075*k*(1 if i % 2 else -1)), z+(.018*k if i % 2 else 0)) for i, a in enumerate(A)] for z, r, k in R]
    out, inn = P(1), P(.955); ringed(mb, out[:3], lambda i, j: mul(c, (1.20 if i % 2 else .78)*(1.06-.05*j)), False); ringed(g, out[2:], lambda i, j: mul(hem, 1.1 if i % 2 else .85), False); ringed(mb, [r[::-1] for r in inn], lambda i, j: mul(c, .45), False)
    b = [spare(mb.obj()), spare(g.obj("metal" if royal else "vc"))]
    if royal: b += [torus(.098, .036, (0, 0, .752), "fbf8f0", seg=12, sides=5, kind="vc"), place(star(.050, .018, .016, 4, "gold", R2=.038), (0, .150, .675))]
    else: b += [torus(.092, .028, (0, 0, .752), mul("royal", 1.15), seg=11, sides=5, kind="vc"), ball(.020, (0, .135, .705), "gold", detail=1, kind="metal")]
    return b
def arrow():
    n = V((AX, HALF, AZ)); b = shaft_(n+V((0, ARROW-.10, 0)), (0, -1, 0), ARROW-.10, "f6f2e8", r=.0105); return b+[aim(lathe([(.012, 0), (.030, .035), (0, .125)], color=lambda p, n: mul(STEEL, 1.2 if n.x < 0 else .9), sides=4, bevel=0, kind="metal"), n+V((0, ARROW-.125, 0)), (0, 1, 0))]
# ---- the bows: z runs along the stave, y toward the enemy, the grip at the origin. Each returns (parts, the tip where its string is tied)
def stave(P, R, c, sides=6, kind="vc"): return [tube([V((0, y, s*u)) for y, u in P], R, c, sides, kind) for s in (1, -1)]
def curve(h, y, n=5, p=1.9): return [(-y*(i/n)**p, h*i/n) for i in range(n+1)]
def bow_plain():
    c = lambda p, n: mul("c08443" if n.y > 0 else "ecc381", 1.1 if n.x < 0 else .9); return stave(curve(.345, .16, 4), [.028, .030, .027, .021, .013], c)+[tube([(0, .002, -.055), (0, .002, .055)], [.036, .036], lit(LEATHER), 6)], .345
def bow_long():
    """Yew as tall as he is: red heart, pale back, blue binding, tips of white horn."""
    h = .545; c = lambda p, n: mul("f2dba0" if n.y > .1 else "c4562a", 1.12 if n.x < 0 else .92); C = curve(h, .16, 6, 2.0); b = stave(C, [.030, .031, .029, .026, .022, .016, .010], c)
    b += [tube([(0, .0, -.075), (0, .0, .075)], [.037, .037], lit("royal"), 6)]+[tube([V((0, y0, s*u0)), V((0, y1, s*u1))], [r, r], lit("royal"), 6) for s in (1, -1) for y0, u0, y1, u1, r in ((C[3][0]+.006, C[3][1]-.03, C[3][0]-.006, C[3][1]+.03, .031),)]
    return b+[aim(lathe([(.020, 0), (.019, .03), (0, .075)], color="fbf6e6", sides=5, bevel=0), V((0, C[-1][0]+.01, s*(h-.03))), V((0, -.35, s))) for s in (1, -1)], h
def bow_bodkin():
    """Black and angular, bent back at the ends, every end a steel point."""
    P = [(0, 0), (.035, .075), (.045, .17), (-.03, .275), (-.135, .345), (-.16, .39)]; c = lambda p, n: mul("33323f", 1.9 if n.x < -.4 or n.y > .8 else 1.0); b = stave(P, [.026, .030, .032, .029, .023, .020], c, 4)
    for s in (1, -1):
        b += [aim(lathe([(.026, 0), (.036, .035), (0, .185)], color=lambda p, n: mul(STEEL, 1.3 if n.x < 0 else .95), sides=4, bevel=0, kind="metal"), V((0, -.158, s*.375)), V((0, .75, s*.8))), tube([(0, .043, s*.150), (0, .040, s*.195)], [.040, .040], lit(STEEL), 4, "metal"), aim(lathe([(.030, 0), (0, .09)], color=lit(STEEL), sides=4, bevel=0, kind="metal"), V((0, .055, s*.172)), V((0, 1, s*.25)))]
    return b+[tube([(0, .004, -.06), (0, .004, .06)], [.034, .034], lit("8f2f2a"), 6)], .39
def bow_falcon():
    """Its limbs are the spread wings of a white falcon: a gold bone, feathers that fan out from it."""
    h = .43; C = curve(h, .16, 5, 1.8); b = stave(C, [.026, .027, .025, .021, .016, .011], lambda p, n: mul("gold", 1.15 if n.x < 0 else .9), 5, "metal"); mb = MB()
    for s in (1, -1):
        for k in range(6):
            t = .16+.80*k/5; i = min(4, int(t*5)); f = t*5-i; y, u = (C[i][q]+(C[i+1][q]-C[i][q])*f for q in (0, 1)); a = math.radians(24+13*k); d = V((0, math.cos(a), s*math.sin(a))); w = V((0, -s*math.sin(a)*s, s*math.cos(a)*1)); l = (.095, .122, .142, .152, .150, .140)[k]; o = V((0, y, s*u)); m = .027
            for g in (1, -1):
                x = V((g*.013, 0, 0)); mb.face((o-w*m*.7, o+d*l*.72-w*m, o+d*l, o+d*l*.6+x, o+x), [mul("eef2f8", .82), mul("dfe6f0", .95), "ffffff", "ffffff", "eef0f4"], (g, 0, 0)); mb.face((o+w*m*.7, o+d*l*.72+w*m, o+d*l, o+d*l*.6+x, o+x), [mul("d5dcea", .9), "d5dcea", "ffffff", "ffffff", "eef0f4"], (g, 0, 0))
    b += [spare(mb.obj()), tube([(0, .0, -.06), (0, .0, .06)], [.034, .034], lit("royal"), 6), place(star(.060, .022, .022, 4, "gold", R2=.045), (0, .045, 0), (0, 45, 0))]
    return b, h
BOWS = dict(Bow=bow_plain, BowB1=bow_long, BowB2=bow_bodkin, BowB3=bow_falcon); TIPY = -.16
def man():
    from trim_a import bake
    P = {}; P["Legs"] = (legs(), V((0, 0, .42))); P["Body"] = (turned(torso()+quiver()), HIP); P["Face"] = (face(), NECK)
    P["Hood"] = (hood("3b74d8", mul("royal", 1.9)), NECK); P["HoodRoyal"] = (hood("2a4fb4", "gold"), NECK); P["Cloak"] = (turned(cloak()), NECK); P["CloakRoyal"] = (turned(cloak(True)), NECK)
    H0 = V((AX, HALF, AZ)); E0 = elbow(SR, H0); el = SL.lerp(GRIP, .48)+V((-.022, 0, -.020)); w = el.lerp(GRIP, .22); IV = lit("f3eee0", 1.06, .8)
    P["BowArm"] = ([ball(.060, SL, "f3eee0", (1, 1, 1), 1), tube([SL, el, w], [.057, .050, .044], IV, 6), tube([w-(GRIP-w)*.05, w.lerp(GRIP, .85)], [.053, .040], lit(LEATHER, 1.3), 6), ball(.042, GRIP, "skin", (.95, 1.0, 1.1), 1)], SL)
    P["UpperR"] = ([ball(.060, SR, "f3eee0", (1, 1, 1), 1), tube([SR, E0], [.057, .050], IV, 6)], SR); w = E0.lerp(H0, .45); P["ForeR"] = ([ball(.050, E0, "f3eee0", (1, 1, 1), 1), tube([E0, w], [.050, .044], IV, 6), tube([w-(H0-w)*.05, E0.lerp(H0, .92)], [.050, .038], lit(LEATHER, 1.3), 6), ball(.040, H0, "skin", (1, 1, 1), 1)], E0)
    P["Arrow"] = (arrow(), H0); O = {n: join([o for o in L if o], n) for n, (L, _) in P.items()}; B, tips = {}, {}; G = Matrix.Translation(GRIP) @ Matrix.Rotation(math.radians(CANT), 4, "Y")
    for n, f in BOWS.items(): L, h = f(); o = join(L, n); o.data.transform(G); B[n] = o; tips[n] = h
    bpy.context.view_layer.update(); body = [O[n] for n in ("Legs", "Body", "Face", "BowArm", "UpperR", "ForeR")]          # every part is shaded by those who are always there; of cloaks and bows only one is
    for n, o in O.items(): bake(o, [q for q in body if q != o]+([O["Cloak"], O["Hood"]] if n in ("Legs", "Body", "Face", "UpperR", "BowArm") else [O["HoodRoyal" if "Royal" in n else "Hood"]] if n.startswith("Cloak") else []), ao=.18 if n == "Face" else .42, reach=.45)
    for o in B.values(): bake(o, [O["BowArm"]], ao=.30, reach=.35); o.data.transform(G.inverted())
    for n, (_, at) in P.items(): pivot(O[n], at)
    root = O["Body"]; [parent(O[n], root) for n in ("Face", "Cloak", "CloakRoyal", "BowArm", "UpperR", "ForeR", "Arrow")]; parent(O["Hood"], O["Cloak"]); parent(O["HoodRoyal"], O["CloakRoyal"])
    empty("Muzzle", V((AX, FULL+ARROW, AZ)), root); gr = empty("Grip", GRIP, O["BowArm"]); gr.rotation_euler = (0, math.radians(CANT), 0)
    # ---- the movements, frame by frame: where the string is held, where his right hand is, how his body gives
    Q = ch(.150, -.205, .875); hand = {0: H0, 1: V((AX, .085, AZ)), 2: V((AX, .048, AZ)), 3: V((AX, FULL, AZ)), 4: V((.075, -.055, .775)), 5: V((.095, -.115, .81)), 7: Q, 8: Q+UP*.015, 10: V((.115, .06, .885)), 12: V((AX, .272, AZ)), 13: V((AX, .262, AZ)), 17: H0}
    held = lambda i: i <= 3 or i >= 12; LAST = 17; T = LAST/30
    def key(K, i):
        ks = sorted(K); a = max(k for k in ks if k <= i); b = min(k for k in ks if k >= i); f = 0 if a == b else (i-a)/(b-a); f = f*f*(3-2*f) if b-a > 1 else f; x, y = K[a], K[b]; return x+(y-x)*f if not isinstance(x, tuple) else tuple(p+(q-p)*f for p, q in zip(x, y))
    kick = {0: (0., 0., 0.), 3: (1.5, 0., 0.), 4: (5., 0., 1.), 6: (-6., 0., 3.), 9: (-3., 0., 2.), 12: (0., 0., 0.), 17: (0., 0., 0.)}; sway = {0: (0., 0., 0.), 3: (3., 0., 2.), 4: (-2.5, 0., -2.), 7: (1., 0., -9.), 10: (0., 0., -4.), 13: (0., 0., 0.), 17: (0., 0., 0.)}
    rest = lambda sy: GRIP.y+TIPY*sy; fire = {O[n]: {} for n in ("Body", "BowArm", "UpperR", "ForeR", "Arrow", "Face", "Hood", "HoodRoyal", "Cloak", "CloakRoyal")}; ks = {}; prev = {}
    def turn(name, a, b):          # the angles that turn direction a into b, near those of the frame before
        e = a.rotation_difference(b).to_euler("XYZ", prev[name]) if name in prev else a.rotation_difference(b).to_euler("XYZ"); prev[name] = e; return tuple(math.degrees(x) for x in e)
    add = lambda o, ch_, t, v: ks.setdefault(o, {}).setdefault(ch_, []).append((t, v)); strings = {}
    bend = lambda y: (lambda p: (.70+.45*p, 1.045-.068*p))(max(0, min(1, (.298-y)/(.298-FULL)))); s0 = bend(HALF)          # how far the limbs give: along the arrow, along the stave (1 at half draw)
    bend_ = lambda y: tuple(a/b for a, b in zip(bend(y), s0)); inv = Matrix.Rotation(math.radians(-CANT), 3, "Y")
    for n, o in B.items():
        o.parent = gr
        for s, m in ((1, "Up"), (-1, "Dn")):
            tip = V((0, TIPY, s*tips[n])); to = inv @ (H0-GRIP); st = tube([tip, to], [.0090, .0090], "fffdf6", 3); st.name = st.data.name = n+m; pivot(st, tip); st.parent = o; strings[st] = (n, tip, to-tip)
    for i in range(LAST+1):
        t = i/30; h = key(hand, i); e = elbow(SR, h, (.55, -.55, .20) if held(i) else (.75, -.35, -.1) if 5 < i < 11 else (.6, -.5, .1)); add(O["UpperR"], "rot", t, turn("u", E0-SR, e-SR)); add(O["ForeR"], "rot", t, turn("f", H0-E0, h-e)); add(O["ForeR"], "loc", t, e-E0)
        add(O["Body"], "rot", t, key(sway, i)); k = key(kick, i); add(O["BowArm"], "rot", t, k); add(O["Arrow"], "loc", t, h-H0); add(O["Arrow"], "scale", t, 1.0 if i <= 3 or i >= 8 else .001); add(O["Arrow"], "rot", t, key({0: (0., 0., 0.), 7: (0., 0., 0.), 8: (-85., 0., 0.), 10: (-40., 0., 4.), 12: (0., 0., 0.), 17: (0., 0., 0.)}, i))
        y = h.y if held(i) else {4: .298, 5: .315, 6: .288, 7: .304}.get(i, .298); sy, su = bend_(y); A = Euler([math.radians(a) for a in k]).to_matrix(); nock = V((AX, y, AZ)) if held(i) else None
        for n, o in B.items(): add(o, "scale", t, (1, sy, su))
        for st, (n, tip, d0) in strings.items():
            if nock: q = inv @ (A.inverted() @ (nock-SL)+SL-GRIP); q = V((q.x, q.y/sy, q.z/su))
            else: q = V((0, (y-GRIP.y)/sy if i < 8 else TIPY, d_z(H0, inv)/su))
            d = q-tip; add(st, "rot", t, turn(st.name, d0, d)); add(st, "scale", t, d.length/d0.length)
        w = math.sin(math.pi*i/LAST); add(O["Face"], "rot", t, (-1.5*w, 0, 0)); [add(O[n], "rot", t, (-1.5*w, 0, 0)) for n in ("Hood", "HoodRoyal")]; c = {0: 0, 3: 2, 4: -7, 6: 5, 8: -5, 11: 3, 14: -1, 17: 0}; [add(O[n], "rot", t, tuple(ch(float(key({a: V((b, 0, 0)) for a, b in c.items()}, i).x), 0, 0))) for n in ("Cloak", "CloakRoyal")]
    TI = 4.8; N = 24; sn = lambda k, n=1, p=0.0: math.sin(2*math.pi*n*k/N+p)-math.sin(p); idle = {root: {"rot": [(TI*k/N, (.8*sn(k, 2), 0, 2.2*sn(k))) for k in range(N+1)], "loc": [(TI*k/N, V((0, 0, .004*sn(k, 2)))) for k in range(N+1)]}}
    look_ = [(0, 0), (.9, 0), (1.35, 30), (2.1, 32), (2.75, -30), (3.6, -28), (4.15, 0), (TI, 0)]
    for n in ("Face", "Hood", "HoodRoyal"): idle[O[n]] = {"rot": [(t, (0, 0, a)) for t, a in look_]}
    for n in ("Cloak", "CloakRoyal"): idle[O[n]] = {"rot": [(TI*k/N, tuple(ch(1.6*sn(k, 3), 1.2*sn(k, 2), 0))) for k in range(N+1)]}
    clip("idle", TI, idle, loop=True); clip("fire", T, ks); [linear(o) for o in ks]; big = empty("Man"); big.scale = (SIZE,)*3; O["Legs"].parent = big; root.parent = big
    n = lambda o: sum(len(p.vertices)-2 for p in o.data.polygons); own = sum(n(o) for q, o in O.items() if "Royal" not in q); print("NOTE archer_man", own, "triangles without a bow;", {q: n(o)+sum(n(c_) for c_ in o.children) for q, o in B.items()}, {q: n(o) for q, o in O.items()}); export("towers", "archer_man")
def d_z(H0, inv): return (inv @ (H0-GRIP)).z
def linear(o):
    """No easing between the frames: they are all given."""
    for tr in o.animation_data.nla_tracks:
        for s in tr.strips:
            for l in s.action.layers:
                for st in l.strips:
                    for b in st.channelbags:
                        for f in b.fcurves:
                            for k in f.keyframe_points: k.interpolation = "LINEAR"
# ================================================================ THE UPGRADES (built by trim_a.py, which calls this)
def archer_trim(T):
    """All of it stands off the wall, before the gaps toward the corners, or hangs on the outside: no bow passes there, nobody is hidden."""
    P = {}; R = random.Random(3)
    P["A1"] = shelf(240, .34)+quiver_keg(240, .125, .25, n=8, blue=True)          # a second, larger keg of arrows
    b = shelf(240, .40, D-.26)          # three spare longbows lean on the parapet
    for i, (x, k) in enumerate(((-.12, 9), (0, -4), (.12, -12))): L, h = bow_long(); b += [at_ang(o, 0, 240) for o in put(put(L, (0, 0, h*.90), (0, 0, 180), .90), (x, .955, D-.255), (12, k*.5, 0))]
    P["B1"] = b
    hk = hx(1.0, 300, D+.62); e = lambda r, z: hx(r, 300, D+z)          # a great gold lantern on a hooked arm
    P["A2"] = [tube([e(.82, -.10), e(.90, .02), e(.90, .50), e(.905, .66), e(.95, .72), e(1.0, .69), hk], [.030, .032, .028, .026, .024, .020, .016], "gold", 6, "metal"), place(lantern(2.3, frame="gold"), hk), ball(.038, e(.90, .02), "gold", detail=1, kind="metal")]+[at_ang(cbox((.12, .05, .16), color="gold", ch=.012, kind="metal"), .815, 300, D-.13)]
    b = shelf(300, .40); w = D+.02          # a rack of arrows with long steel points
    b += [at_ang(o, 0, 300) for s in (-1, 1) for o in (beam((s*.18, .885, w), (s*.18, .885, w+.30), .042, None, OAKD, (0, 1, 0), 0, False, s),)]+[at_ang(cbox((.42, .075, .035), color=OAK, ch=.008), .885, 300, w+z) for z in (.10, .25)]
    for i in range(6): b += [at_ang(o, 0, 300) for o in shaft_((-.125+.05*i, .885+(.018 if i % 2 else -.018), w), (0, 0, 1), .43+.05*(i % 2), head=True, r=.013)]
    P["B2"] = b
    b = []          # three royal banners down the outside, one for whoever looks from anywhere
    for a in (270, 30, 150): b += [at_ang(cloth(.38, .44, "royal", "gold", .13, .016, seed=a), RO+.012, a, D+.115), at_ang(place(crest(.40, .035, .07, 3), (0, 0, 0)), RO+.03, a, D+.11)]
    P["A3"] = b
    q = hx(.95, 180, D+.30); b = [tube([hx(.79, 180, D-.06), hx(.90, 180, D+.02), hx(.95, 180, D+.16), q], [.030, .030, .026, .024], "gold", 6, "metal"), tube([q+V((0, -.15, 0)), q+V((0, .15, 0))], [.026, .026], lit(OAK), 6)]+[ball(.034, q+V((0, s*.16, 0)), "gold", detail=1, kind="metal") for s in (-1, 1)]
    P["B3"] = b+put(falcon(), q+UP*.01, (0, 0, 50), .74); return P
def falcon():
    """A white falcon with raised wings, facing +Y, its feet at the origin."""
    from trim_a import blade, face as stand
    f = [tube([(0, -.17, .07), (0, -.08, .13), (0, .02, .22), (0, .07, .32), (0, .08, .38)], [.03, .075, .092, .066, .03], lambda p, n: mul("fbf8f0", 1.0 if n.z > -.2 else .8), 8), ball(.062, (0, .095, .395), "fdfbf5", detail=1), aim(lathe([(.026, 0), (.018, .035), (0, .075)], color="gold", sides=4, bevel=0, kind="metal"), (0, .145, .385), (0, 1, -.45))]
    f += [ball(.013, (s*.045, .135, .415), "black", detail=1) for s in (-1, 1)]+[stand(blade([(-.05, 0), (.05, 0), (.075, .24), (0, .27), (-.075, .24)], .02, "ece8dd", "vc"), V((0, -.13, .10)), (0, -1, -.35), (0, -.3, 1))]
    for s in (-1, 1):          # each wing one broad fan of five feathers, raised and laid back, so that it shows its face to whoever looks down on it
        F = lambda x, z, y=0: V((s*(.045+x*1.05), -.05-.62*z, .27+.72*z+y)); tips = [(.10, .46), (.24, .47), (.36, .41), (.43, .30), (.45, .17)]; root = [(0, .05), (.04, .10), (.09, .11), (.13, .08), (.15, .02), (.06, -.05)]; mb = MB()
        for k, (x, z) in enumerate(tips):
            (x0, z0), (x1, z1) = root[k], root[k+1]; u_ = V((x-.07, z-.04, 0)).normalized(); w_ = V((u_.y, -u_.x, 0)); g0, g1 = V((x, z, 0))-u_*.12-w_*.066, V((x, z, 0))-u_*.12+w_*.066; c = "ffffff" if k % 2 == 0 else "e3e6ec"
            for sg in (1, -1): mb.face([F(*p, -sg*.008) for p in ((x0, z0), (g0.x, g0.y), (x, z), (g1.x, g1.y), (x1, z1))], [c, c, "f7f3e6", c, c] if sg < 0 else mul(c, .9), V((0, -.72*sg, -.62*sg)))
        f.append(mb.obj())
    return f
# ================================================================ PICTURES: what is in the files, as the game puts it together
def view(name):
    reset(); [mat(k) for k in ["vc", "metal"]+["glow_"+g for g in GLOW]]; s = bpy.context.scene; S3 = 3**.5; cells = [c.strip() for c in ARGS["put"].split("/")]; yaws = [float(y) for y in ARGS.get("yaw", "0").split(",")]; span = float(ARGS.get("span", 3.0)); W = int(ARGS.get("cell", 420)); Hh = int(ARGS.get("high", W)); night = "night" in ARGS
    def load(f, sub="towers"):
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, sub, f+".glb")); new = [o for o in bpy.data.objects if o not in old]
        for o in new:
            if o.type == "MESH":
                if o.data.color_attributes: o.data.color_attributes[0].name = "Col"
                for i, m in enumerate(o.data.materials): o.data.materials[i] = mat(m.name.split(".")[0] if m else "vc")
        return new
    nm = lambda o: o.name.split(".")[0]
    def drop(L):
        for o in L: bpy.data.objects.remove(o)
    def under(o, names):
        while o:
            if nm(o) in names: return True
            o = o.parent
        return False
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.07, .10, .24, 1) if night else (.60, .74, .98, 1); b.inputs[1].default_value = .5 if night else .62
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = int(ARGS.get("n", 10)); s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.threads_mode = "FIXED"; s.render.threads = 4; s.render.resolution_x, s.render.resolution_y = W, Hh; s.view_settings.view_transform = "Standard"
    g = MB(); [g.face([V((1.5*q, -S3*(r+.5*q), 0))+hx(.975, 60*k, -.003) for k in range(6)], mix(mul("grass", .84+.05*((q*7+r*13) % 5)), "grass_light", .25), UP) for q in range(-4, 5) for r in range(-5, 6)]; g.face([(-12, -12, -.03), (12, -12, -.03), (12, 12, -.03), (-12, 12, -.03)], "4a6b33", UP); g.obj()
    c = bpy.data.cameras.new("c"); c.sensor_fit = "VERTICAL"; c.angle = math.radians(24); cam = bpy.data.objects.new("_c", c); s.collection.objects.link(cam); s.camera = cam; l = bpy.data.lights.new("l", "SUN"); l.energy = .9 if night else 3.1; l.color = (.6, .75, 1) if night else (1, .93, .80); l.angle = .02; sun = bpy.data.objects.new("_l", l); s.collection.objects.link(sun); num = 0
    if "alone" not in ARGS: tw = load("archer")
    else: tw = []
    tr = load("archer", "upgrades") if tw and os.path.exists(os.path.join(ASSETS, "upgrades", "archer.glb")) else []; stands = {nm(o): o.matrix_world.translation.copy() for o in tw if o.type == "EMPTY"}
    for cell in cells:
        cell, _, t = cell.partition("@"); picks, _, looks = cell.partition(":"); t = float(t) if t else None; looks = [float(x) for x in looks.split(",")]; n = len(looks); lvl = len(picks); have = [p.upper()+str(i+1) for i, p in enumerate(picks)]; bow = max([int(h[1]) for h in have if h[0] == "B"], default=0)
        for o in tw: o.hide_render = lvl < 2 and under(o, ("Lv2",)) or lvl < 3 and under(o, ("Lv3",))
        for o in tr: o.hide_render = nm(o) not in have
        men = []
        for i, a in enumerate(looks):
            m = load("archer_man"); men += m; e = empty("at"); men.append(e); e.location = V() if not tw else stands["Stand" if n == 1 else "Ring%d_%d" % (n, i+1)]; e.rotation_euler.z = -math.radians(a); royal = n > 1 and i == n-1 and "A3" in have or "royal" in ARGS; keep = "Bow" if not bow else "BowB%d" % bow
            for o in m:
                if o.parent is None: o.parent = e
                if o.type == "MESH": o.hide_render = under(o, [q for q in BOWS if q != keep]) or under(o, ("Cloak",) if royal else ("CloakRoyal",))
                if o.animation_data:
                    o.animation_data.action = None
                    for x in o.animation_data.nla_tracks: x.mute = x.name.split(".")[0] != ("idle" if t is None else "fire")
        s.frame_set(round((t or 0)*FPS)+1)
        for yaw in yaws:
            y, p = math.radians(yaw), math.radians(float(ARGS.get("pitch", 52))); sun.rotation_euler = (math.radians(40), 0, math.radians(-48)+(y if "follow" in ARGS else 0)); at = V((0, 0, float(ARGS.get("z", 1.15 if tw else .5)))); d = span*Hh/W/2/math.tan(math.radians(12)); cam.location = at+V((math.sin(y)*math.cos(p), -math.cos(y)*math.cos(p), math.sin(p)))*d; cam.rotation_euler = (at-cam.location).to_track_quat("-Z", "Y").to_euler()
            s.render.filepath = os.path.join(SHOTS, "%s_%02d.png" % (name, num)); bpy.ops.render.render(write_still=True); num += 1
        drop(men)
    print("OK", name, num, "pictures")
if __name__ == "__main__":
    if "view" in ARGS: view(ARGS["view"])
    else:
        for n in (ARGS["only"].split(",") if ARGS.get("only") else ("tower", "man")): RND.seed(7); reset(); dict(tower=tower, man=man)[n]()
