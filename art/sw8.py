"""Three towers that belong to all peoples: caltrop_barrow, watch_post, swinging_log. Honest oak, rope, iron, fieldstone, cream cloth.
    python art/build.py sw8.py [--only=caltrop_barrow,watch_post,swinging_log,proj]
    python art/build.py trim_a.py --only=caltrop_barrow --check          the six upgrade parts (barrow_trim, post_trim, log_trim below)
    python art/build.py look.py --out=x "--put=caltrop_barrow@0,0+3^aba" --anim=fire --times=0,.3,.6,1
The barrow and the log look to a side that is not north. They are made looking to +Y and turned as a whole before the export (turn_all, keys with turn_keys), so no part has a turn at rest."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big
import units as U, craft, kit, spear as SP
from spear import rail, lit, hx, put, knob, beam, smooth, joints, TREE, HIP
OAK, OAKD, OAKL = "84572f", "5f3d23", "b9854f"; PALE = "dcb27a"; CREAM, SAND = "efe3c4", "cfa968"; IRON = "565b69"; STEEL = "c3cedc"; FIELD = "aaa49a"
R3 = lambda a, x: Matrix.Rotation(math.radians(a), 3, x)
ease = lambda x: (lambda u: u*u*(3-2*u))(max(0, min(1, x)))
iron = lambda p, n: mul(IRON, 1.7 if n.z > .55 else 1.15 if n.z > .1 else .75)
# ================================================================ no people's color
def plain(o, coat="b39a7c", trim="ddcba6"):
    """Blue becomes `coat`, gold `trim`: for the look-out stones of pave() and for a figure made by spear.body()."""
    a, b = col(coat), col(trim); la = o.data.color_attributes["Col"].data
    for l in la:
        r, g, u = l.color[:3]
        if u > r*1.6 and u > g*1.15: k = u/.578; l.color = (a[0]*k, a[1]*k, a[2]*k, 1)
        elif u < r*.12 and g > r*.42 and r > .3: k = r/.8; l.color = (*[min(1, x*k) for x in b], 1)
    return o
def ground(shape): return plain(pave(shape))
# ================================================================ looking to another side
def turn_all(deg, but=()):
    """The finished model, made toward +Y, turned round the middle of its ground. Nobody has a turn of his own yet."""
    W = R3(deg, "Z")
    for o in bpy.context.scene.objects:
        if o.name in but: continue
        if o.type == "MESH": o.data.transform(W.to_4x4())
        o.location = W @ o.location
def turn_keys(keys, deg):
    W = R3(deg, "Z"); out = {}
    for o, ch in keys.items():
        out[o] = dict(ch)
        if "loc" in ch: out[o]["loc"] = [(t, W @ V(v)) for t, v in ch["loc"]]
        if "rot" in ch:
            last = None; q = []
            for t, v in ch["rot"]:
                m = W @ Euler([math.radians(a) for a in v]).to_matrix() @ W.transposed(); last = m.to_euler("XYZ", last) if last else m.to_euler("XYZ"); q.append((t, [math.degrees(a) for a in last]))
            out[o]["rot"] = q
    return out
def frames(T, f): return [(k/FPS, f(k/FPS)) for k in range(round(T*FPS)+1)]
def tiny(*names):
    """What only shows in "fire" (flying spikes, waves of sound) is nothing at rest, so that cards and other still pictures do not have it either. After clip(), before shading."""
    old = kit.pose
    def pose_(name=None, t=0.0):
        old(name, t)
        if name is None:
            for o in bpy.context.scene.objects:
                if o.name.rstrip("0123456789") in names: o.scale = (.001,)*3
    kit.pose = pose_; pose_()
def part(L, name, at=(0, 0, 0), par=None):
    o = join([x for x in L if x], name); pivot(o, at); return parent(o, par) if par else o
# ================================================================ a figure (the joints of art/spear.py)
STAND = dict(yaw=0, go=0, lean=3, twist=0, side=0, hr=(.20, .05, .10), hl=(-.20, .05, .10), sp=(0, 1, 0), look=.9, step=(0, 0, 0))
def full(K):
    out = []; last = dict(STAND)
    for t, k in K: last = {**last, **k}; out.append((t, last))
    return out
def pose_at(K, t):
    p = {c: smooth([(q, k[c]) for q, k in K], t) for c in STAND}; return {c: (V(v) if len(v) > 1 else float(v[0])) for c, v in p.items()}
BIG = 1.22          # figures beside big things are a little larger than the boy of the spear thrower
def reach(p, at, l, r, k=1.0):
    """Puts his hands on two points of the world (k = how much)."""
    l, r = (V(at)+(V(q)-V(at))/BIG for q in (l, r)); B = R3(p["yaw"], "Z") @ R3(p["lean"], "X") @ R3(p["side"], "Y"); h = V(at)+p["step"]+UP*HIP
    for n, q in (("hl", l), ("hr", r)): p[n] = p[n].lerp(B.inverted() @ (V(q)-h), k)
    return p
def folk(coat="a9793f", trim=CREAM, hair="6a4326"):
    P = SP.body(hair); [bpy.data.objects.remove(o) for o in P.pop("Spear")]
    for L in P.values(): [plain(o, coat, trim) for o in L]
    return P
def raise_him(P, at, par, p, pre=""):
    J = joints(p, V(at)+p["step"]); O = {}
    for n, u in TREE.items():
        if n not in P: continue
        q, R = J[n]; L = SP.turned(P[n], q, R); q = V(at)+(q-V(at))*BIG; O[n] = join([place(o, V(at)*(1-BIG), scale=BIG) for o in L], pre+n if n != "Squire" else pre or n); pivot(O[n], q); parent(O[n], O[u] if u else par)
    return O
def moves(O, at, f, T):
    """Keys for every joint, one a frame; f(t) -> pose. f(0) is the pose he was made in."""
    J0 = joints(f(0), V(at)+f(0)["step"]); ks = {o: {"rot": [], "loc": []} for o in O.values()}; last = {}
    for i in range(round(T*FPS)+1):
        t = i/FPS; p = f(t); J = joints(p, V(at)+p["step"])
        for n, o in O.items():
            u = TREE[n]; D = J[n][1] @ J0[n][1].inverted()
            if u: Du = J[u][1] @ J0[u][1].inverted(); D = Du.inverted() @ D; off = Du.inverted() @ (J[n][0]-J[u][0])-(J0[n][0]-J0[u][0])
            else: off = J[n][0]-J0[n][0]
            e = D.to_euler("XYZ", last[n]) if n in last else D.to_euler("XYZ"); last[n] = e; ks[o]["rot"].append((t, [math.degrees(a) for a in e])); ks[o]["loc"].append((t, off*BIG))
    for ch in ks.values():
        if all(V(v).length < 1e-4 for _, v in ch["loc"]): del ch["loc"]
    return ks
def bare(P, n=7):
    """Only face and neck are left of his head; the hair that a hat takes the place of goes out of the scene, or it would lie on the ground."""
    [bpy.data.objects.remove(o) for o in P["Skull"][n:]]; return P["Skull"][:n]
def straw_hat(r=.19):
    """On the head of a figure (origin = his neck)."""
    return [lathe([(r, .150), (r*1.02, .160), (.115, .185), (.105, .235), (.060, .262), (0, .266)], (0, -.012, 0), lambda p, n: mul("e3bf6d", (1.12 if n.z > .4 else .88)*(1.0 if int(math.degrees(math.atan2(p.y, p.x))//36) % 2 else .92)), 10, bevel=0), lathe([(.116, .182), (.120, .186), (.114, .206), (.108, .208)], (0, -.012, 0), "7a4a28", 10, bevel=0)]
# ================================================================ things
def caltrop(r=.15, at=(0, 0, 0), turn=(0, 0, 0), c="8a91a1", w=.27, barb=False):
    """Four iron spikes from one knot: however it falls, one points up. 16 triangles (barbed 40)."""
    mb = MB(); M_ = Euler([math.radians(a) for a in turn]).to_matrix(); at = V(at)
    for d in ((0, 0, 1), (.943, 0, -.333), (-.471, .816, -.333), (-.471, -.816, -.333)):
        d = M_ @ V(d); s = d.cross(V((.3, .5, .8))).normalized(); u = d.cross(s); B = [at-d*r*.10+(s*math.cos(a)+u*math.sin(a))*r*w for a in (0, NP2, 2*NP2, 3*NP2)]
        for i in range(4):
            a, b = B[i], B[(i+1) % 4]; n = (a+b)/2-at; k = 1.25 if n.z > .3*r*w else .85; mb.face((a, b, at+d*r), [mul(c, .55*k), mul(c, .55*k), mul("e6edf6", k)], n)
        if barb:
            for q in (s, -s, u, -u): p0, p1 = at+d*r*.72+q*r*w*.30, at+d*r*.50+q*r*w*.55; e = d.cross(q)*r*.05; mb.face((p0, p1+q*r*.24-d*r*.10, p1+e), mul(STEEL, 1.1), e+UP*.1); mb.face((p0, p1+q*r*.24-d*r*.10, p1-e), mul(STEEL, .8), -e)
    return mb.obj("metal", "caltrop")
NP2 = math.pi/2
def heap(at, rx, ry, h, n, r=.15, seed=1, big=1.0):
    """Spikes on a dark mound."""
    R = random.Random(seed); at = V(at); b = [place(lathe([(1, 0), (.86, .55), (.5, .88), (0, 1)], color=lambda p, n: mul("4a4d59", 1.25 if n.z > .8 else .9), sides=8, bevel=0), at, scale=(rx, ry, h))]
    for i in range(n):
        q = ((i+.5)/n)**.5; a = i*2.39996+R.uniform(-.2, .2); z = h*(1-q**2.2)*.92+r*.30; b.append(caltrop(r*R.uniform(.9, 1.12), at+V((math.cos(a)*rx*q*.92, math.sin(a)*ry*q*.92, z)), (R.uniform(-55, 55), R.uniform(-55, 55), R.uniform(0, 360)), tone("969eaf", .13, .5, R)))
    return b
def wheel(r=.45, w=.085):
    """A cart wheel in the YZ plane, its middle at the origin."""
    N = 14; mb = MB(); P = lambda a, q, x: V((x, math.cos(a)*q, math.sin(a)*q)); r1 = r*.80
    for i in range(N):
        a, b = 2*math.pi*i/N, 2*math.pi*(i+1)/N; c = mul("a8754a", 1.08 if i % 2 else .92)
        mb.face((P(a, r, -w/2), P(b, r, -w/2), P(b, r, w/2), P(a, r, w/2)), mul("6d7080", 1.0), P((a+b)/2, 1, 0)); mb.face((P(a, r1, -w/2), P(b, r1, -w/2), P(b, r1, w/2), P(a, r1, w/2)), mul(c, .7), -P((a+b)/2, 1, 0))
        for s in (-1, 1): mb.face((P(a, r, s*w/2), P(b, r, s*w/2), P(b, r1, s*w/2), P(a, r1, s*w/2)), c, (s, 0, 0))
    b = [mb.obj()]+[rail(P(a, .04, 0), P(a, r1+.01, 0), .050, .055, OAKL, i, (1, 0, 0)) for i, a in enumerate(2*math.pi*k/8 for k in range(8))]
    for s in (-1, 1): b.append(aim(lathe([(.105, 0), (.10, .055), (.055, .075), (.040, .115), (0, .12)], color=iron, sides=8, bevel=0, kind="metal"), (0, 0, 0), (s, 0, 0)))
    return b
def cream(w, h, seed=1, **k):
    """A hanging cloth in cream with a sand hem: nobody's color."""
    return cloth(w, h, CREAM, "c79a55", seed=seed, emblem=False, **k)
def tris_of(o): return (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(tris_of(c) for c in o.children)
def sway(o, T, n=8, k=1.0): return {"rot": [(T*i/n, (k*7*math.sin(2*math.pi*i/n), k*5*math.sin(2*math.pi*i/n), 0)) for i in range(n+1)]}
def flutter(keys, T, amp=1.1):
    """A pennant that flaps once, wide, while the tower works, and ends as it hung."""
    return {o: {"rot": [(T*k/15, (0, 0, (13, 22, 28)[j]*(1+amp*math.sin(math.pi*k/15))*math.sin(4*math.pi*k/15-1.2*j))) for k in range(16)]} for j, o in enumerate(keys)}
# ================================================================ 1 the caltrop barrow
AX = V((0, .866, .58)); TB = 60          # the axle; made toward +Y, turned to the north-west
FL = .62; HW, HL = .64, .70          # floor of the box, half its width and length: a long hexagon, its corners between the wheels
HB = [(HW, 0), (.44, HL), (-.44, HL), (-HW, 0), (-.44, -HL), (.44, -HL)]
def bx_(i, z, k=1.0):          # corner i of the box at a height: it opens upward
    f = 1+.16*(z-FL)/.42; x, y = HB[i % 6]; return V((x*f*k, AX.y+y*(1+(f-1)*.7)*k, z))
GRIP = V((.37, -1.17, .52)); MAN = V((0, -1.25, TOP))
def tip(t):          # how far the box is over, degrees
    if t < .16: return -2.5*ease(t/.16)
    if t < .62: return -2.5+40.5*((t-.16)/.46)**1.7
    if t < 1.15: return 38+3.0*math.sin((t-.62)*2*math.pi*3.4)*(1-(t-.62)/.53)
    if t < 1.72: return 38*(1-((t-1.15)/.57)**1.9)
    return 4.0*math.sin(min(1, (t-1.72)/.22)*math.pi)*(1 if t < 1.94 else 0)
def tipped(p, t): return AX+R3(-tip(t), "X") @ (V(p)-AX)
def caltrop_barrow():
    T, TI = 2.4, 3.0; foot = ground("caltrop_barrow"); b = []; tub = []
    # ---- what stays: axle, wheels, a stone before and behind each
    b += [beam((-.80, AX.y, AX.z), (.80, AX.y, AX.z), .10, .10, OAKD, cuts=1, seed=2)]
    for s in (-1, 1):
        b += put(wheel(), (s*.735, AX.y, AX.z))
        for q in (-1, 1): b.append(hewn(.16, .14, .13, (s*.735, AX.y+q*.27, TOP-.01), FIELD, (0, 0, 12*q), ch=.03, rough=.12, seed=3+q+s))
    # ---- the box: boards on edge between six posts, the front lower than the rest
    for i in range(6):
        n = 2 if i == 1 else 3
        for j in range(n): z = FL+.07+.142*j; tub.append(beam(bx_(i, z), bx_(i+1, z), .055, .134, ("a8754a", "b98553", "9a6a3c")[(i+j) % 3], cuts=0, rings=False, seed=10*i+j))
    for i in range(6): z1 = FL+(.33 if i in (1, 2) else .49); tub += [beam(bx_(i, FL-.06, 1.03), bx_(i, z1, 1.03), .10, None, OAK, bx_(i, 0)-V((0, AX.y, 0)), 0, False, i), strap(bx_(i, FL+.04, 1.03), bx_(i, z1, 1.03)-bx_(i, FL, 1.03), .10, None, .055, IRON, bx_(i, 0)-V((0, AX.y, 0)), False)]
    m = MB(); F = [bx_(i, FL) for i in range(6)]; m.face(F, "4a3220", UP); m.face([p-UP*.03 for p in F], "6b4527", -UP); tub.append(m.obj())
    for y in (-.42, .42): tub.append(rail((-.50, AX.y+y, FL-.05), (.50, AX.y+y, FL-.05), .09, .07, OAKD, 3))
    # ---- the handles: two long shafts under the box, a bar between them, two legs to stand on
    for s in (-1, 1):
        A, B = V((s*.30, 1.30, FL-.10)), V((s*.355, -1.02, GRIP.z)); tub += [beam(A, B, .092, .092, OAKL, cuts=2, seed=20+s), tube([B-V((0, -.05, 0)), V((s*GRIP.x, GRIP.y, GRIP.z)), V((s*.385, -1.50, GRIP.z+.035))], [.050, .042, .044], lit(PALE, 1.15, .9), 7), tube([V((s*.366, -1.08, GRIP.z)), V((s*.376, -1.27, GRIP.z+.010))], [.054, .054], "6b4226", 7), ball(.056, (s*.387, -1.51, GRIP.z+.036), OAK, detail=1)]
        q = A.lerp(B, .66); tub += [beam(q-UP*.02, V((q.x+s*.05, q.y-.05, TOP)), .075, None, OAKD, (0, 1, 0), 0, False, s), strap(A.lerp(B, .40), B-A, .092, None, .06, IRON, nails=False)]
    tub += [beam((-.36, -.40, FL-.115), (.36, -.40, FL-.115), .062, .07, OAK, cuts=1, seed=5)]
    # ---- a slim pole on the back corner of the box
    PO = bx_(4, FL+.45, 1.03); tub += [tube([PO, PO+UP*.95], [.026, .018], lit(OAKL, 1.1, .85), 6), ball(.034, PO+UP*.97, OAKD, detail=1), lash(PO+UP*.08, UP, .026, 3, .016, 6)]
    if "--count" in sys.argv: SP.count(b); SP.count(tub)
    base = strip_down(join(b, "Base"), -.8); Tub = part(tub, "Tub", AX, base); idle, fire = {}, {}
    pn, k_ = pennant(PO+UP*.80, .56, .25, 3, Tub, ang=285, c=CREAM, trim="c79a55", T=TI); idle.update(k_); fire.update(flutter(k_, T))
    L0 = V((0, AX.y, FL+.10)); Load = part(heap(L0, .55, .70, .24, 26, .215, 4), "Load", V((0, AX.y+.15, FL+.10)), Tub)
    # ---- the man who lifts the handles
    K = full([(0, dict(lean=-14, look=.8)), (.16, dict(lean=-27, step=(0, .03, -.05))), (.40, dict(lean=-10, step=(0, .10, .01))), (.62, dict(lean=-17, step=(0, .20, .05))), (.80, dict(lean=-6, step=(0, .20, 0))), (1.15, dict(lean=-4, step=(0, .18, 0))), (1.60, dict(lean=-12, step=(0, .04, 0))), (1.76, dict(lean=-27, step=(0, 0, -.04))), (2.05, dict(lean=-14, step=(0, 0, 0))), (T, dict(lean=-14))])
    def act(t): p = pose_at(K, t); return reach(p, MAN, tipped((-GRIP.x, GRIP.y, GRIP.z), t), tipped(GRIP, t))
    def wait(t): p = pose_at(K, 0); p["lean"] += 1.6*math.sin(2*math.pi*t/TI); p["look"] = .8; return reach(p, MAN, (-GRIP.x, GRIP.y, GRIP.z), GRIP)
    P = folk("8f6a3e", CREAM); P["Skull"] = bare(P)+straw_hat(); him = raise_him(P, MAN, base, act(0), "Man"); fire.update(moves(him, MAN, act, T)); idle.update(moves(him, MAN, wait, TI))
    fire[Tub] = {"rot": frames(T, lambda t: (-tip(t), 0, 0))}
    gone = lambda t: 1.0 if t < .46 else max(.001, 1-ease((t-.46)/.34)) if t < 1.80 else max(.001, 1.0*ease((t-1.80)/.34)+.10*math.sin(max(0, min(1, (t-1.98)/.34))*math.pi))
    fire[Load] = {"loc": frames(T, lambda t: V((0, .62*ease((t-.40)/.34)-(.62 if t > 1.0 else 0), .02)) if .40 < t < 1.0 else V((0, 0, 0))), "scale": frames(T, gone)}
    # ---- eight spikes that fly over the lip and come to lie on the road; at rest they are nothing
    R = random.Random(12); lip = tipped((0, AX.y+.78, FL+.24), .62)
    for i in range(8):
        x = (-.55, .50, .02, -.28, .32, .72, -.75, .10)[i]; t0 = .47+.035*i; far = (2.35, 2.55, 2.95, 2.75, 2.15, 2.90, 2.80, 2.45)[i]; Q0, Q1 = V((x*.55, lip.y-.05, lip.z+.12)), V((x*1.12, far, .09)); tf = .30+.03*(i % 3); sp = part([caltrop(.23, Q0, (0, 0, 47*i))], "Spill%d" % (i+1), Q0, base); s0 = R.choice((-1, 1))
        def fly(t, Q0=Q0, Q1=Q1, t0=t0, tf=tf): u = max(0, min(1, (t-t0)/tf)); w = max(0, min(1, (t-t0-tf)/.16)); return (Q1-Q0)*(u+.06*w)/1.06+UP*((.42*4*u*(1-u) if u < 1 else 0)+.09*4*w*(1-w))
        fire[sp] = {"loc": frames(T, lambda t: fly(t) if t < 2.05 else V((0, 0, 0))), "rot": frames(T, lambda t: (s0*360*min(1, max(0, (t-t0)/(tf+.16))), 0, 0) if t < 2.05 else (0, 0, 0)), "scale": frames(T, lambda t: .001 if t < t0 or t > 2.0 else min(1, (t-t0)/.05+.2) if t < 1.8 else max(.001, 1-(t-1.8)/.2))}
        idle[sp] = {"scale": [(0, .001), (TI, .001)]}
    empty("Muzzle", lip, base)
    # ---- level 2: an iron rim round the box, capped posts, studded tyres, a cream cloth over the back board
    L = []
    for i in range(6): z = FL+(.315 if i == 1 else .455); L.append(beam(bx_(i, z, 1.0), bx_(i+1, z, 1.0), .085, .05, "7d8494", cuts=0, rings=False, seed=i)); L[-1].data.materials[0] = mat("metal")
    for i in range(6): z1 = FL+(.33 if i in (1, 2) else .49); L += [place(lathe([(.082, 0), (.082, .035), (.050, .055), (.060, .10), (0, .16)], color=lambda p, n: mul("7d8494", 1.4 if n.z > .3 else .95), sides=6, bevel=0, kind="metal"), bx_(i, z1, 1.03))]
    for s in (-1, 1):
        for i in range(12): a = 2*math.pi*(i+.5)/12; L.append(aim(cone(.046, .06, (0, 0, 0), "8a91a1", 3, bevel=0, kind="metal"), AX+V((s*.735, math.cos(a)*.44, math.sin(a)*.44)), (0, math.cos(a), math.sin(a))))
    L.append(place(cream(.50, .26, 4, point=.07), (0, AX.y-HL*1.13-.03, FL+.40), (0, 0, 180)))
    lv2 = part(L, "Lv2", (0, 0, 0), Tub)
    # ---- level 3: long spikes stand out from the rim all round, as if the cart were a caltrop itself; a lantern on the bar
    L = []
    for i in range(6):
        for f in ((.25, .75) if i in (1, 4) else (.20, .5, .80)):
            z = FL+(.315 if i == 1 else .455); p = bx_(i, z).lerp(bx_(i+1, z), f); o_ = p-V((0, AX.y, 0)); a, c = bx_(i, z), bx_(i+1, z); n = V((c.y-a.y, a.x-c.x, 0)).normalized(); d = (n+UP*.55).normalized(); L.append(aim(lathe([(.050, -.03), (.050, .04), (0, .27)], color=lambda q, n_: mul("aeb7c6", 1.25 if n_.z > .2 else .8), sides=4, bevel=0, kind="metal"), p, d))
    q = V((bx_(5, 0).x*1.02, bx_(5, 0, 1.03).y, FL+.49)); L += [tube([q, q+UP*.42, q+V((.05, -.10, .52)), q+V((.06, -.20, .47))], [.026, .022, .018, .014], iron, 5, "metal"), place(lantern(1.35), q+V((.06, -.20, .465)))]
    lv3 = part(L, "Lv3", (0, 0, 0), lv2)
    turn_all(TB, (foot.name,)); clip("idle", TI, turn_keys(idle, TB), loop=True); clip("fire", T, turn_keys(fire, TB)); tiny("Spill"); shade_big(reach=.7, ao=.46)
    print("NOTE caltrop_barrow", tris(), "triangles; Foot", tris_of(foot), "Lv2+3", tris_of(lv2)); export("towers", "caltrop_barrow")
def proj_caltrop():
    join([caltrop(.24, (0, 0, 0), (20, 10, 0))], "Caltrop"); shade_scene(ao=.2, ground=False); export("towers", "proj_caltrop")
def proj_caltrops():
    """A scatter over one hexagon of road, origin on the ground in its middle."""
    R = random.Random(5); b = []
    for i in range(15):
        q = ((i+.6)/15)**.55*.74; a = i*2.39996; r = R.uniform(.16, .21); b.append(caltrop(r, (math.cos(a)*q, math.sin(a)*q, r*.33), (R.uniform(-8, 8), R.uniform(-8, 8), R.uniform(0, 360)), tone("969eaf", .13, .5, R)))
    join(b, "Caltrops"); shade_scene(ao=.4); export("towers", "proj_caltrops")
def barrow_trim(T_):
    m = {}; R = random.Random(8); rim = FL+.47
    # A1: the load heaped high, slatted boards above the sides to hold it
    b = []
    for i in (0, 2, 3, 5):
        b += [beam(bx_(i, rim+.12, 1.01), bx_(i+1, rim+.12, 1.01), .045, .085, OAKL, cuts=1, rings=False, seed=i), beam(bx_(i, rim+.02).lerp(bx_(i+1, rim+.02), .5), bx_(i, rim+.20).lerp(bx_(i+1, rim+.20), .5), .06, None, OAKD, cuts=0, rings=False, seed=i)]
    m["A1_Tub"] = b; m["A1_Load"] = heap((0, AX.y-.02, FL+.30), .50, .60, .36, 22, .215, 9)
    # B1: a big barbed one hangs from an iron arm on either side
    b = []
    for s in (-1, 1): p = V((s*.70, AX.y, FL+.42)); q = p+V((s*.16, 0, .42)); b += [tube([p, p+UP*.30, q, q+V((s*.08, 0, -.06))], [.036, .032, .028, .020], iron, 5, "metal"), caltrop(.36, q+V((s*.08, 0, -.22)), (180, 0, 30*s), "99a1b1", .17, True)]
    m["B1_Tub"] = b
    # A2: a bucket of tar on the left shaft, black runs over the front board
    TAR = lambda p, n: mul("17151b", 2.6 if n.z > .6 else 1.0); c = V((-.56, -.02, FL-.17)); b = [lathe([(.125, 0), (.165, .26), (.150, .262), (.145, .225), (0, .225)], c, lambda p, n: mul(OAKL, .9+.2*(int(math.degrees(math.atan2(p.y-c.y, p.x-c.x))//36) % 2)) if p.z < c.z+.22 or n.z < .5 else mul("17151b", 1.2), 10, bevel=0)]
    b += [lathe([(q, z), (q+.004, z+.035)], c, iron, 10, bevel=0, kind="metal") for q, z in ((.136, .04), (.160, .185))]+[lathe([(.146, .232), (.07, .24), (0, .242)], c, TAR, 10, bevel=0, kind="metal"), tube([c+V((-.16, 0, .25)), c+V((-.11, 0, .40)), c+V((.03, 0, .46)), c+V((.155, 0, .38)), c+V((.16, 0, .25))], [.014]*5, IRON, 5, "metal"), tube([c+V((.04, .02, .20)), c+V((-.05, -.06, .52))], [.020, .020], OAKL, 5)]
    for x, l, w in ((-.36, .20, .032), (-.20, .11, .026), (-.02, .24, .034), (.16, .14, .028), (.33, .21, .030)): y0, y1 = bx_(1, FL+.29).y, bx_(1, FL+.29).y+.045; b.append(tube([(x, y0-.05, FL+.30), (x, y1-.01, FL+.30), (x, y1, FL+.22), (x, y1-.01, FL+.29-l)], [w, w*1.05, w*.75, w*1.15], TAR, 5, "metal"))
    for a in (200, 260, 320): b.append(tube([c+hx(.13, a, .245), c+hx(.172, a, .235), c+hx(.160, a, .10)], [.024, .026, .022], TAR, 5, "metal"))
    m["A2_Tub"] = b
    # B2: a crate full of spikes beside the handles
    c = V((-.68, -.98, TOP)); b = [cbox((.36, .36, .22), c, "a8754a", (0, 0, 8), .012)]
    for z in (.03, .15): b += [strap(c+UP*(z+.03), UP, .365, None, .045, OAKD, R3(8, "Z") @ V((0, 1, 0)), False)]
    b += heap(c+UP*.21, .16, .16, .10, 9, .125, 3); m["B2"] = b
    # A3: one huge caltrop on top of all
    m["A3_Load"] = [caltrop(.78, (0, AX.y+.02, FL+.80), (0, 0, 90), "7d8494", .15)]+[aim(lathe([(.12, -.03), (.13, 0), (.10, .05)], color=iron, sides=8, bevel=0, kind="metal"), V((0, AX.y+.02, FL+.80))+V(d)*.10, d) for d in ((0, 0, 1),)]
    # B3: a slide with rails before the box
    b = []; A, B = V((0, bx_(1, FL+.27).y-.02, FL+.29)), V((0, 1.93, FL+.13)); d = (B-A).normalized(); n = V((0, -d.z, d.y))
    for i, x in enumerate((-.27, -.09, .09, .27)): b.append(beam(A+V((x, 0, 0)), B+V((x*1.12, 0, 0)), .17, .04, PALE if i % 2 else "cda069", n, 1, False, i))
    for s in (-1, 1): b += [beam(A+V((s*.375, 0, .06)), B+V((s*.42, .02, .06)), .05, .14, OAK, n, 1, False, 9+s), knob(B+V((s*.42, .0, .12)), .05, .06, OAKD)]
    b += [beam(B+V((-.42, -.07, -.045)), B+V((.42, -.07, -.045)), .06, .05, IRON, n, 0, False, 4)]; m["B3_Tub"] = b
    return {k: [place(o, (0, 0, 0), (0, 0, TB)) for o in L if o] for k, L in m.items()}
# ================================================================ 2 the watch post
WD = 1.86; WR, WT, WH = .43, .56, .40          # floor of the basket; its radius below, at the rim; its height
LOOK = V((0, .06, WD+.03)); TOPM = 3.42; FM = V((-.50, .30, 0))          # where he stands; top of the mast, which is lashed to the outside of the basket, on the far left, so that it never hides him
def wicker(r0, r1, z0, h, n=16, rows=4, c="e2b468"):
    """A round basket: rods woven over and under upright sticks."""
    mb = MB(); P = lambda i, j, d: V((math.cos(2*math.pi*i/n)*(r0+(r1-r0)*(j/rows)**.8+d), math.sin(2*math.pi*i/n)*(r0+(r1-r0)*(j/rows)**.8+d), z0+h*j/rows))
    for j in range(rows):
        for i in range(n):
            o = (i+j) % 2; d = .022 if o else -.006; cc = mul(c, (1.20 if o else .62)*(.9+.05*j)); m = P(i+.5, j, 0); m.z = 0; mb.face((P(i, j, d), P(i+1, j, d), P(i+1, j+1, d), P(i, j+1, d)), [mul(cc, .82), mul(cc, .82), mul(cc, 1.1), mul(cc, 1.1)], m)
            if o: mb.face((P(i, j+1, d), P(i+1, j+1, d), P(i+1, j+1, -.01), P(i, j+1, -.01)), mul(cc, 1.25), UP)
    for j in range(0, rows, 1):          # inside the same weave, darker below
        for i in range(n): m = P(i+.5, 0, 0); m.z = 0; o = (i+j) % 2; k = (1.12 if o else .60)*(.74+.26*j/(rows-1)); d = -.052 if o else -.022; mb.face((P(i, j, d), P(i+1, j, d), P(i+1, j+1, d), P(i, j+1, d)), [mul(c, k*.86)]*2+[mul(c, k*1.08)]*2, -m)
    return mb.obj(name="wicker")
def crescent(r, w, a=62, n=8, t=.016):
    """A wave of sound: a flat crescent in front of the origin, open to the back, thin at its ends."""
    mb = MB()
    for i in range(n):
        A, B = (math.radians(90-a+2*a*k/n) for k in (i, i+1)); p = lambda q, s, z: V((math.cos(q)*(r+s*w*max(.12, math.cos((q-math.pi/2)*1.35))), math.sin(q)*(r+s*w*max(.12, math.cos((q-math.pi/2)*1.35))), z))
        for z in (t, -t): mb.face((p(A, -.5, z), p(B, -.5, z), p(B, .5, z), p(A, .5, z)), "fff6dc", UP*z)
        mb.face((p(A, .5, -t), p(B, .5, -t), p(B, .5, t), p(A, .5, t)), "ffffff", V((math.cos(A), math.sin(A), 0))); mb.face((p(A, -.5, -t), p(B, -.5, -t), p(B, -.5, t), p(A, -.5, t)), "e8d8ac", -V((math.cos(A), math.sin(A), 0)))
    return mb.obj("glow_white", "wave")
def watch_post():
    T, TI = 1.6, 4.8; foot = ground("dot"); b = []
    # ---- six ropes from the pole to the six corners: the stays are the hexagon; the pole stands in a ring of fieldstones
    b += [round_wall(.330, .285, TOP-.02, .40, 2, 5, 5, .02, depth=.04, bevel=.02, c=FIELD, lo=True), lathe([(.28, .36), (.24, .40), (0, .41)], color="6f665c", sides=10, bevel=0)]
    for k in range(6):
        p = hx(.80, 60*k, TOP+.10); q = hx(.115, 60*k, 1.50); b += [tube([hx(.76, 60*k, TOP-.03), hx(.845, 60*k, TOP+.20)], [.034, .042], lit(OAK, 1.3, .9), 5), rope(p, q, .035, .020, 3)]
    b += [lash((0, 0, 1.50), UP, .108, 4, .030, 9)]
    # ---- the pole: a whole trunk; braces that carry the basket, its floor, the weave, a rim bound with rope
    b += [tube([(0, 0, TOP), (.012, 0, .9), (0, 0, WD)], [.135, .115, .100], lambda p, n: mul("a8754a", (1.12 if n.x < 0 else .86)*(1.05 if int(p.z*4) % 2 else .97)), 9), tube([FM+UP*(WD-.12), FM+UP*TOPM], [.046, .032], lit("a8754a", 1.15, .9), 7), ball(.052, FM+UP*(TOPM+.02), OAKD, detail=1), lash(FM*.97+UP*(WD+.28), UP, .055, 4, .024, 8), rail(FM*.55+UP*(WD-.09), FM*1.06+UP*(WD-.09), .07, .06, OAKD, 3)]
    for k in range(6): a = 60*k+30; b.append(beam(hx(.08, a, 1.42), hx(WR*.88, a, WD-.05), .062, None, OAKD, (0, 0, 1), 0, False, k))
    b += [torus(WR*.86, .040, (0, 0, WD-.045), OAK, seg=14, sides=4, kind="vc"), lathe([(WR-.01, WD-.02), (WR-.01, WD+.015), (0, WD+.02)], color=lambda p, n: mul("d9ae74", 1.0 if int(math.degrees(math.atan2(p.y, p.x))//30) % 2 else .86), sides=12, bevel=0), wicker(WR, WT, WD-.01, WH)]
    mb = MB(); N = 18
    for i in range(N):          # the rim, thick as an arm, two shades of rope
        A, B = 2*math.pi*i/N, 2*math.pi*(i+1)/N; ring_ = [(0, -.045), (.05, 0), (0, .05), (-.045, 0)]
        for k in range(4): (r0, z0), (r1, z1) = ring_[k], ring_[(k+1) % 4]; f = lambda a, r, z: V((math.cos(a)*(WT+r), math.sin(a)*(WT+r), WD+WH+z)); mb.face((f(A, r0, z0), f(B, r0, z0), f(B, r1, z1), f(A, r1, z1)), mul("8f5f36" if i % 2 else "7a4e2c", 1.2 if z0+z1 > 0 else .8), V((math.cos(A)*(r0+r1), math.sin(A)*(r0+r1), z0+z1)))
    b.append(mb.obj())
    # ---- the ladder, from the south side of the ground over the rim
    lad = lambda t, s: V((s*(.155-.025*t), -.83+.185*t, TOP-.02+(WD+WH+.24-TOP)*t))
    for s in (-1, 1): b.append(tube([lad(0, s), lad(.5, s), lad(1, s)], [.036, .033, .030], lit("d0a066", 1.15, .9), 6))
    for i in range(11): t = .06+.078*i; b.append(tube([lad(t, -1.2), lad(t, 1.2)], [.024, .024], lit(PALE, 1.15, .85), 4))
    if "--count" in sys.argv: SP.count(b)
    base = strip_down(join(b, "Base"), -.8); idle, fire = {}, {}
    pn, k_ = pennant(FM+UP*(TOPM-.17), .70, .30, 3, base, ang=165, c=CREAM, trim="c79a55", T=TI/2); idle.update({o: {"rot": ch["rot"][:-1]+[(t+TI/2, v) for t, v in ch["rot"]]} for o, ch in k_.items()}); fire.update(flutter(k_, T))
    # ---- the lookout: his hand over his eyes, his head goes slowly from side to side; then he leans out, points and shouts
    head = empty("Head", (0, 0, WD), base); P = folk("7a5236", CREAM, "6a4326"); P["Skull"] = bare(P)+[lathe([(.108, .085), (.120, .110), (.118, .165), (.085, .215), (.030, .250), (0, .262)], (0, -.014, 0), lambda p, n: mul("a4703c", (1.25 if n.z > .3 else .92)), 9, bevel=0), aim(cone(.040, .13, (0, 0, 0), "a4703c", 5, bevel=0), (0, -.075, .200), (0, -1, .25)), place(torus(.108, .022, color="8a5a34", seg=10, sides=4, kind="vc"), (0, -.010, .100))]
    P["Torso"].append(place(lathe([(.168, .035), (.176, .045), (.158, .15), (.118, .255), (.070, .305)], color=lambda p, n: mul("c79a55" if p.z < .06 else CREAM, 1.05 if math.degrees(math.atan2(p.y, p.x))//40 % 2 else .93), sides=10, bevel=0), scale=(1, .84, 1)))          # a cream cape: the one light spot in the basket
    P["ForeR"].append(tube([(0, 0, .175), (0, 0, .245)], [.019, .014], mix("skin", "f6cfa4", .35), 5))          # the finger that points
    SEE = dict(lean=-9, side=0, hr=(.075, .170, .400), hl=(-.20, .24, .12), look=1.0)
    K = full([(0, SEE), (.14, dict(lean=9, hr=(.17, .02, .33), hl=(-.18, .12, .22), step=(0, -.03, -.02))), (.35, dict(lean=-24, twist=20, hr=(.23, .300, .470), hl=(-.080, .185, .385), look=.75, step=(0, .15, .05))), (.55, dict(lean=-19, twist=17, hr=(.23, .300, .450), step=(0, .15, .01))), (.75, dict(lean=-24, twist=20, hr=(.23, .300, .475), step=(0, .15, .04))), (1.05, dict(lean=-20, twist=17, hr=(.23, .300, .455), step=(0, .13, 0))), (1.42, dict(SEE, twist=0, step=(0, 0, 0))), (T, dict(SEE))])
    act = lambda t: pose_at(K, t); wait = lambda t: {**pose_at(K, 0), "yaw": 32*math.sin(2*math.pi*t/TI), "lean": -9+1.5*math.sin(4*math.pi*t/TI)}
    him = raise_him(P, LOOK, head, act(0), "Man"); fire.update(moves(him, LOOK, act, T)); idle.update(moves(him, LOOK, wait, TI))
    mouth = V((0, .50, WD+.70)); empty("Muzzle", mouth, head)
    for i in range(3):          # three waves of sound run out over the rim, one after the other
        w = part([place(crescent(.55, .10), mouth-V((0, .40, 0)))], "Wave%d" % (i+1), mouth-V((0, .40, 0)), head); t0 = .30+.20*i; u = lambda t, t0=t0: (t-t0)/.62
        fire[w] = {"scale": frames(T, lambda t: .001 if not 0 < u(t) < 1 else (.45+1.35*u(t))*min(1, (1-u(t))*5)), "loc": frames(T, lambda t: V((0, .30*max(0, min(1, u(t))), 0)))}; idle[w] = {"scale": [(0, .001), (TI, .001)]}
    # ---- level 2: a lower ring of planks round the pole with a rail and a lantern, a long cream cloth under the basket
    L = []; z1 = .98; R1 = .47
    for k in range(6):
        a = 60*k; p, q = hx(R1, a), hx(R1, a+60); L += [beam(p+UP*z1, q+UP*z1, .10, .05, PALE if k % 2 else "cda069", cuts=0, rings=False, seed=k), beam(hx(.10, a, z1-.30), hx(R1*.92, a, z1-.03), .055, None, OAKD, cuts=0, rings=False, seed=k)]
        for r_ in (.20, .33): L.append(rail(hx(r_, a, z1), hx(r_, a+60, z1), .12, .04, "cda069" if k % 2 else PALE, k))
        L += [rail(hx(R1, a, z1), hx(R1, a, z1+.24), .05, .05, OAK, k, (1, 0, 0)), knob(hx(R1, a, z1+.24), .045, .05, OAKD)]
        if k != 4: L.append(rail(p+UP*(z1+.19), q+UP*(z1+.19), .035, .035, OAKL, k))
    for a in (210, 330): L.append(at_ang(cream(.36, .46, a, point=.10), WT*.80, a, WD+.10))
    h = hx(R1, 300, z1+.22); L += [tube([h, h+hx(.10, 300, .14), h+hx(.22, 300, .10)], [.020, .018, .014], iron, 5, "metal"), place(lantern(1.35), h+hx(.22, 300, .095))]
    lv2 = part(L, "Lv2", (0, 0, 0), base)
    # ---- level 3: round shields hang on the basket all round, a small shingled hat on the mast, over it a second pennon
    L = []
    for k in range(6): a = 60*k; L += [at_ang(o, WT+.035, a, WD+.24) for o in put([lathe([(.165, 0), (.170, .020), (.140, .030)], color="7d8494", sides=8, bevel=0, kind="metal"), lathe([(.140, .026), (.09, .045), (0, .050)], color=lambda p, n: mul(CREAM if math.atan2(p.y, p.x) % (math.pi) < math.pi/2 else "a8754a", 1.0), sides=8, bevel=0), lathe([(.045, .040), (.035, .075), (0, .085)], color=iron, sides=5, bevel=0, kind="metal")], rot=(-90, 0, 0))]
    for j, (r, z) in enumerate(((.21, TOPM-.01), (.15, TOPM+.10))): L.append(place(lathe([(r, z), (r*.98, z+.03), (r*.45, z+.17)], color=lambda p, n, j=j: mul(tone("9a6a3c", .10, .6, random.Random(int(math.degrees(math.atan2(p.y, p.x))//36)+17*j)), 1.25 if n.z > .3 else .7), sides=10, bevel=0, spin=.5*(j % 2)), FM))          # a little shingled cap keeps the mast dry
    L += [tube([FM+UP*(TOPM+.2), FM+UP*(TOPM+.86)], [.028, .020], OAKL, 5), ball(.042, FM+UP*(TOPM+.88), "7d8494", detail=1, kind="metal")]
    for a in (25, 292):          # lanterns on bent irons over the rim
        h = hx(WT, a, WD+WH); L += [tube([h, h+hx(.03, a, .26), h+hx(.12, a, .34), h+hx(.20, a, .28)], [.024, .020, .018, .013], iron, 5, "metal"), place(lantern(1.25), h+hx(.20, a, .275))]
    lv3 = part(L, "Lv3", (0, 0, 0), lv2); p2, k2 = pennant(FM+UP*(TOPM+.74), .52, .20, 3, lv3, "Pennon", ang=165, c=CREAM, trim="c79a55", T=TI/2, ph=1.0); idle.update({o: {"rot": ch["rot"][:-1]+[(t+TI/2, v) for t, v in ch["rot"]]} for o, ch in k2.items()})
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); tiny("Wave"); shade_big(reach=.7, ao=.46)
    print("NOTE watch_post", tris(), "triangles; Foot", tris_of(foot), "Lv2+3", tris_of(lv2), "he", tris_of(head)); export("towers", "watch_post")
def proj_shout():
    """One wave of sound: flies along +Y, may grow."""
    join([crescent(.45, .13, t=.02)], "Shout"); export("towers", "proj_shout")
def post_trim(T_):
    m = {}; rim = WD+WH
    # A1: a longer mast lashed to the first, a crosstree with a small lantern and a streamer
    x = .085; b = [tube([(x, 0, 2.62), (x, 0, 4.75)], [.045, .030], lit(PALE, 1.12, .88), 6), ball(.048, (x, 0, 4.77), OAKD, detail=1), lash((x*.5, 0, 2.70), UP, .090, 3, .024, 8), lash((x*.5, 0, 2.98), UP, .085, 3, .024, 8), beam((x-.30, 0, 4.42), (x+.30, 0, 4.42), .05, .05, OAK, cuts=0, rings=False, seed=2)]
    b += [tube([(x+s*.28, 0, 4.42), (x+s*.02, 0, 4.72)], [.010, .010], ROPE[0], 4) for s in (-1, 1)]+[place(lantern(1.1), (x+.26, 0, 4.40))]
    f = MB(); W = [V((x-.02-.14*i, .02*math.sin(i*1.5), 4.62-.018*i)) for i in range(6)]
    for i in range(5):
        for s in (1, -1): h0, h1 = .075*(1-i/5.5), .075*(1-(i+1)/5.5); f.face((W[i]+UP*h0, W[i+1]+UP*h1, W[i+1]-UP*h1, W[i]-UP*h0), mul(CREAM if i % 2 else "e0c389", 1.0 if s > 0 else .85), V((0, s, 0)))
    m["A1"] = put(b+[spare(f.obj())], FM)
    # B1: a great curved horn on the rim, south-west
    c = hx(WT, 222, rim+.05); u = hx(1, 222); s = V((-u.y, u.x, 0)); C = lambda p, n: mul("f0e2bd" if (p-c).length > .2 else "c79a5a", 1.15 if n.z > .3 else .9)
    P_ = [c-s*.30-u*.02+UP*.16, c-s*.16+u*.05+UP*.10, c+s*.02+u*.10+UP*.12, c+s*.18+u*.16+UP*.24, c+s*.27+u*.25+UP*.42]; b = [tube(P_, [.026, .046, .072, .105, .150], C, 8), aim(torus(.150, .020, color="7d8494", seg=10, sides=4), P_[-1], P_[-1]-P_[-2]), aim(lathe([(.125, .004), (0, .004)], color="3a2a1c", sides=9, bevel=0), P_[-1], P_[-1]-P_[-2]), aim(cyl(.060, .035, color=iron, sides=8, bevel=0, kind="metal"), P_[1], P_[2]-P_[1]), tube([c-UP*.06, c+u*.08+UP*.06], [.030, .026], IRON, 5, "metal")]
    m["B1"] = b
    # A2: a brass spyglass on a fork, south-east
    c = hx(WT, 318, rim+.03); u = (hx(1, 318)+UP*.10).normalized(); q = c+UP*.20; b = [tube([c-UP*.04, q-UP*.03], [.026, .024], IRON, 5, "metal")]+[tube([q-u*.30, q-u*.08], [.036, .036], "b07f22", 8, "metal"), tube([q-u*.08, q+u*.16], [.048, .048], "7a4a28", 8), tube([q+u*.16, q+u*.36], [.060, .066], "d9a441", 8, "metal")]+[tube([q+u*a, q+u*(a+.03)], [r, r], "f0c04a", 8, "metal") for a, r in ((-.31, .046), (-.09, .056), (.15, .070), (.34, .078))]+[aim(lathe([(.062, .003), (0, .010)], color="cfe6ee", sides=8, bevel=0, kind="metal"), q+u*.37, u)]
    m["A2"] = b
    # B2: a bronze bell on an arm under the basket, east
    p = hx(.09, 0, 1.70); q = V((.80, 0, 1.70)); b = [beam(p, q, .065, .075, OAK, cuts=0, rings=False, seed=4), beam(hx(.10, 0, 1.40), V((.50, 0, 1.67)), .05, None, OAKD, cuts=0, rings=False, seed=5)]; k = V((.68, 0, 1.64))
    b += [place(lathe([(0, 0), (.055, -.01), (.085, -.06), (.100, -.16), (.150, -.25), (.158, -.28), (.135, -.275), (.08, -.12), (0, -.08)], color=lambda p_, n: mul("c08a3a", 1.35 if n.z > .3 else .95 if p_.z > -.20 else 1.15), sides=10, bevel=0, kind="metal"), k), tube([k+UP*.05, k-UP*.02], [.022, .022], IRON, 5, "metal"), ball(.036, k-UP*.30, IRON, detail=1, kind="metal"), tube([k-UP*.30, k-UP*.62], [.010, .012], ROPE[0], 4)]
    m["B2"] = b
    # A3: an iron fire basket on an arm, west
    p = hx(WT-.02, 180, WD+.18); q = V((-.94, 0, rim+.10)); b = [tube([p, p+V((-.18, 0, -.02)), q-UP*.10, q], [.034, .032, .030, .030], iron, 5, "metal"), lathe([(.05, 0), (.13, .05), (.17, .16)], q, "3a3c46", 8, bevel=0, kind="metal"), torus(.172, .020, q+UP*.165, IRON, seg=9, sides=4), lathe([(.155, .13), (.08, .17), (0, .18)], q, "gold", 8, bevel=0, kind="glow_ember")]
    for i in range(6): a = 60*i; b.append(tube([q+hx(.165, a, .15), q+hx(.215, a, .30)], [.016, .008], IRON, 4, "metal"))
    for x_, y_, r, h, g in ((0, 0, .105, .46, "fire"), (.07, .04, .065, .30, "ember"), (-.07, -.03, .070, .33, "ember"), (.01, -.08, .055, .26, "fire"), (.0, .0, .06, .30, "window")): b.append(lathe([(r*.7, .12), (r, .12+h*.28), (r*.55, .12+h*.66), (0, .12+h)], q+V((x_, y_, 0)), "gold", 6, bevel=0, kind="glow_"+g))
    m["A3"] = b
    # B3: a big brown owl on a perch, west
    p = hx(WT-.02, 180, WD+.20); q = V((-.92, 0, rim+.02)); b = [beam(p, q-UP*.02, .055, None, OAKD, cuts=0, rings=False, seed=6), beam(q+V((0, -.17, 0)), q+V((0, .17, 0)), .055, .055, OAKL, cuts=0, rings=False, seed=7)]; o = []
    BR = lambda p_, n: mul("a87648" if p_.y > .02 else "7d5433", 1.2 if n.z > .4 else .92)
    o += [lathe([(.055, 0), (.125, .07), (.135, .17), (.105, .26), (.075, .29)], (0, 0, 0), BR, 9, bevel=0), ball(.118, (0, .015, .355), BR, (1.08, .92, .92), 1), tube([(0, -.07, .06), (0, -.13, -.13)], [.055, .035], "6b4527", 5)]
    for s in (-1, 1): o += [ball(.052, (s*.050, .100, .368), "f3e2bd", (1, .5, 1.1), 1), ball(.026, (s*.050, .126, .370), "2a1a10", (1, .6, 1), 1), aim(cone(.030, .085, (0, 0, 0), "6b4527", 4, bevel=0), (s*.070, .02, .435), (s*.35, 0, 1)), place(ball(.10, (0, 0, 0), "6b4527", (.42, .8, 1.35), 1), (s*.118, -.015, .165), (0, s*8, 0)), tube([(s*.05, .05, .02), (s*.05, .06, -.02)], [.022, .026], "d9a441", 4)]
    o += [aim(cone(.024, .06, (0, 0, 0), "d9a441", 4, bevel=0), (0, .125, .340), (0, .5, -1))]+[tube([(s*.05, .108, .10+.06*i), (s*.02, .112, .10+.06*i)], [.014, .006], "5f3d23", 3) for i in range(3) for s in (-1, 1)]
    m["B3"] = b+put(o, q+UP*.03, (0, 0, 150), 1.25); return m
# ================================================================ 3 the swinging log
LB = V((0, 0, 2.36)); LL, LR = 1.50, .335; LH = 1.62; RESTA = -24; TX = 2.03          # the beam it hangs from; ropes, the log's radius and half length; where it waits (degrees, behind); the trestles
WY = V((0, -.80, .43)); TL = 30-60          # axle of the winch; made toward +Y, turned to look 30 degrees east of north
def at_log(L): return [place(o, LB, (RESTA, 0, 0)) for o in L if o]          # made hanging straight down from the origin -> as it waits
def trunk(l, r0, r1, seed=3):
    """A tree trunk along X, its middle at the origin: strips of bark, light ends with rings, stubs where branches were."""
    R = random.Random(seed); N, M_ = 12, 6; mb = MB(); W = [[1+R.uniform(-.045, .045) for _ in range(N)] for _ in range(M_+1)]; T_ = [R.choice(("6e5a48", "857060", "5a4838", "7a6552")) for _ in range(N)]
    P = lambda j, i: V((-l+2*l*j/M_, math.cos(2*math.pi*i/N)*(r0+(r1-r0)*j/M_)*W[j][i % N], math.sin(2*math.pi*i/N)*(r0+(r1-r0)*j/M_)*W[j][i % N]))
    for j in range(M_):
        for i in range(N): a = 2*math.pi*(i+.5)/N; k = 1.0+.10*((i+j) % 2)+.16*math.sin(a); mb.face((P(j, i), P(j+1, i), P(j+1, (i+1) % N), P(j, (i+1) % N)), mul(T_[i], k), (0, math.cos(a), math.sin(a)))
    for j, s in ((0, -1), (M_, 1)):
        prev = [P(j, i) for i in range(N)]; C = V((s*l, 0, 0))
        for f, c in ((.86, "e8c78e"), (.62, "f2d9a6"), (.54, "c9985a"), (.30, "f2d9a6"), (.22, "c9985a"), (0, "e8c78e")):
            q = [C+(p-V((p.x, 0, 0)))*f+V((s*.010*(1-f), 0, 0)) for p in [P(j, i) for i in range(N)]] if f else None
            if q: [mb.face((prev[i], prev[(i+1) % N], q[(i+1) % N], q[i]), c, (s, 0, 0)) for i in range(N)]; prev = q
            else: mb.face(prev, c, (s, 0, 0))
    b = [mb.obj(name="trunk")]
    for x, a, r in ((-.85, 62, .075), (.30, 118, .085), (1.05, 48, .065), (.62, 200, .060)): d = V((0, math.cos(math.radians(a)), math.sin(math.radians(a)))); e = d+V((.25, 0, 0)); p = V((x, 0, 0))+d*(r0*.9); b += [tube([p, p+e*.13], [r*1.25, r], "6e5a48", 7), aim(cyl(r*.92, .008, color="f2d9a6", sides=7, bevel=0), p+e*.130, e)]
    return b
SWING = [(0, RESTA), (.24, -41), (.36, -22), (.50, 26), (.66, 57), (1.16, -31), (1.64, 21), (2.08, -13), (2.36, -7), (3.38, -26), (3.6, RESTA)]
def theta(t): return float(smooth(SWING, t)[0])
def swinging_log():
    T, TI = 3.6, 3.6; foot = ground("swinging_log"); b = []
    # ---- two trestles, one on each outer hexagon: two legs and a third one that leans outward, on fieldstones; between them the beam
    for s in (-1, 1):
        X = s*TX
        for q in (-1, 1):
            b += [beam((X, q*.66, TOP+.05), (X, -q*.075, LB.z+.27), .125, .135, "a8754a" if q > 0 else "9a6a3c", (1, 0, 0), 1, True, 3*s+q), hewn(.27, .26, .17, (X, q*.68, TOP-.02), FIELD, (0, 0, 20*q+9*s), ch=.04, rough=.10, seed=5+s+2*q)]
        b += [beam((s*2.46, 0, TOP+.05), (X+s*.02, 0, LB.z-.42), .115, None, "8a5f38", (0, 1, 0), 0, False, s), hewn(.26, .26, .17, (s*2.47, 0, TOP-.02), FIELD, (0, 0, 33), ch=.04, rough=.10, seed=11+s), beam((X, -.47, .92), (X, .47, .92), .085, .10, OAKD, cuts=0, rings=True, seed=s+8), lash((X, 0, LB.z+.13), (0, 0, 1), .115, 3, .036, 8, True)]
        b += [lash((s*1.18, 0, LB.z), (1, 0, 0), .105, 4, .034, 8, True)]
    b += [beam((-TX-.30, 0, LB.z), (TX+.30, 0, LB.z), .19, .19, "b07c4c", cuts=2, seed=7)]
    # ---- the winch behind: two posts, a drum with rope on it, a wheel of handles
    for s in (-1, 1): b += [beam((s*.33, WY.y, TOP-.02), (s*.33, WY.y, WY.z+.10), .10, .15, OAK, (0, 1, 0), 0, False, s), beam((s*.33, WY.y+.34, TOP), (s*.33, WY.y+.05, WY.z), .065, None, OAKD, (1, 0, 0), 0, False, s)]
    F = V((-TX, 0, LB.z+.28)); b += [tube([F-UP*.10, F+UP*.78], [.032, .022], lit(OAKL, 1.1, .85), 6), ball(.042, F+UP*.80, OAKD, detail=1)]
    if "--count" in sys.argv: SP.count(b)
    base = strip_down(join(b, "Base"), -.8); idle, fire = {}, {}; pn, k_ = pennant(F+UP*.62, .62, .27, 3, base, ang=20, c=CREAM, trim="c79a55", T=TI/2); two = lambda ch: ch["rot"][:-1]+[(t+TI/2, v) for t, v in ch["rot"]]; idle.update({o: {"rot": two(ch)} for o, ch in k_.items()}); fire.update({o: {"rot": two(ch)} for o, ch in k_.items()})
    w = [aim(cyl(.105, .52, color=lambda p, n: mul(ROPE[0] if int(p.z*22) % 2 else ROPE[1], 1.0), sides=10, bevel=0), WY-V((.26, 0, 0)), (1, 0, 0)), aim(cyl(.045, .94, color="6d7080", sides=6, bevel=0, kind="metal"), WY-V((.47, 0, 0)), (1, 0, 0))]
    for k in range(3): a = math.pi*k/3; d = V((0, math.cos(a), math.sin(a)))*.25; w += [rail(WY+V((.43, 0, 0))-d, WY+V((.43, 0, 0))+d, .05, .05, PALE, k, (1, 0, 0)), rail(WY-V((.43, 0, 0))-d, WY-V((.43, 0, 0))+d, .05, .05, PALE, k, (1, 0, 0))]
    win = part(w, "Winch", WY, base)
    # ---- the log in two slings of rope; at rest it hangs drawn back
    g = put(trunk(LH, LR+.015, LR-.035), (0, 0, -LL))
    for x in (-1.18, 1.18):
        for e in (-.045, .045): g.append(tube([(x+e, 0, 0)]+[(x+e*1.4, math.sin(math.radians(a))*(LR+.03), -LL-math.cos(math.radians(a))*(LR+.03)) for a in (112, 75, 30, -30, -75, -112)]+[(x+e, 0, 0)], .030, lambda p, n: mul(ROPE[0] if int(p.z*14+9) % 2 else ROPE[1], 1.08 if n.z > 0 or n.y < 0 else .9), 5))
    g += [aim(cyl(LR+.022, w_, (0, 0, 0), c_, sides=14, bevel=0), (x-w_/2, 0, -LL), (1, 0, 0)) for x, w_, c_ in ((0, .34, "eaddb9"), (-.62, .20, "eaddb9"), (.62, .20, "eaddb9"), (-.31, .12, "f3ead4"), (.31, .12, "f3ead4"))]          # painted rings, in the colour of whoever leads
    g += [torus(.055, .017, (0, -LR-.045, -LL), IRON, (0, 90, 0), 8, 4)]
    sw = part(at_log(g), "Swing", LB, base); eye_ = lambda a: LB+R3(a, "X") @ V((0, -LR-.09, -LL)); A = WY+V((0, -.085, .06)); E0 = eye_(RESTA)
    line = part([tube([A, A.lerp(E0, .5), E0], [.0085]*3, ROPE[0], 5)], "Line", A, base); D0 = E0-A
    ln = lambda a: eye_(a)-A; ang = lambda d: math.degrees(math.atan2(d.z, d.y))
    fire[sw] = {"rot": frames(T, lambda t: (theta(t)-RESTA, 0, 0))}; fire[line] = {"rot": frames(T, lambda t: (((ang(ln(theta(t)))-ang(D0)+180) % 360)-180, 0, 0)), "scale": frames(T, lambda t: ln(theta(t)).length/D0.length)}
    fire[win] = {"rot": frames(T, lambda t: (80*ease(t/.24)-720*ease((t-.24)/.9)+640*max(0, min(1, (t-2.2)/1.2)), 0, 0))}
    breath = lambda t: 1.3*math.sin(2*math.pi*t/TI); idle[sw] = {"rot": frames(TI, lambda t: (breath(t), 0, 0))}; idle[line] = {"rot": frames(TI, lambda t: (ang(ln(RESTA+breath(t)))-ang(D0), 0, 0)), "scale": frames(TI, lambda t: ln(RESTA+breath(t)).length/D0.length)}
    empty("Muzzle", LB+R3(40, "X") @ V((0, 0, -LL)), base)
    # ---- level 2: a wide cream cloth under the beam, iron on the heads of the trestles, a lantern
    L = [place(cream(1.25, .50, 3, point=.10, back=True, rod=False), (0, -.02, LB.z-.09), (0, 0, 180))]
    for s in (-1, 1):
        L += [strap((s*(TX-.24), 0, LB.z), (1, 0, 0), .19, None, .11, "7d8494", nails=False), strap((s*(TX+.20), 0, LB.z), (1, 0, 0), .19, None, .11, "7d8494", nails=False)]
        for q in (-1, 1): d = V((0, -q*.735, LB.z+.27-TOP-.05)).normalized(); L += [strap(V((s*TX, q*.66, TOP+.05))+d*z, d, .125, .135, .09, "7d8494", (1, 0, 0), False) for z in (.42,)]+[aim(lathe([(.095, -.05), (.095, .03), (.055, .06), (0, .15)], color=lambda p, n: mul("7d8494", 1.35 if n.z > .4 else .95), sides=6, bevel=0, kind="metal"), V((s*TX, -q*.075, LB.z+.27)), d)]
    h = V((TX+.27, 0, LB.z-.09)); L += [tube([h+UP*.04, h-UP*.05], [.014, .012], IRON, 5, "metal"), place(lantern(1.5), h-UP*.04)]
    lv2 = part(L, "Lv2", (0, 0, 0), base)
    # ---- level 3: a little shingled roof along the beam with crossed carved horns at its ends, a second pennon
    L = []; z0, z1, w_ = LB.z+.27, LB.z+.58, .37; mb = MB(); n = 32; R = random.Random(4); X0 = TX-.18
    for s in (-1, 1):          # thatch: bundles of straw in two layers, none as long or as light as the next
        for r_ in range(2):
            for i in range(n):
                x0, x1 = -X0+2*X0*i/n, -X0+2*X0*(i+1)/n; f0, f1 = (R.uniform(-.13, .05), .60) if r_ == 0 else (R.uniform(.36, .52), 1.0); up_ = .055+.045*r_+R.uniform(0, .030); q = lambda f: (s*w_*(1-f), z0+(z1-z0)*f); (y0, h0), (y1, h1) = q(f0), q(f1); c = tone(("cdac68", "b08a4c", "dcc286")[R.choice((0, 0, 1, 2))], .08, .8, R); nn = V((0, s*(z1-z0), w_)); e = R.uniform(-.02, .02)
                mb.face([(x0, y0, h0+up_), (x1, y0+s*e, h0+up_), (x1, y1, h1+up_*.6), (x0, y1, h1+up_*.6)], [mul(c, 1.12)]*2+[mul(c, .86)]*2, nn); mb.face([(x0, y0, h0+up_), (x1, y0+s*e, h0+up_), (x1, y0+s*e-s*.03, h0-.02), (x0, y0-s*.03, h0-.02)], [mul(c, .80)]*2+[mul(c, .45)]*2, (0, s, 0))
        mb.face([(-X0, s*w_*.98, z0), (X0, s*w_*.98, z0), (X0, 0, z1-.02), (-X0, 0, z1-.02)], "6b4d2a", (0, -s*.3, -1))
    mb.face([(X0, -w_, z0), (X0, w_, z0), (X0, 0, z1+.04)], "8a6630", (1, 0, 0)); mb.face([(-X0, -w_, z0), (-X0, w_, z0), (-X0, 0, z1+.04)], "8a6630", (-1, 0, 0))
    L += [lash((X0*k, 0, z1+.045), (1, 0, 0), .065, 3, .024, 7, True) for k in (-.5, 0, .5)]
    L += [mb.obj(), beam((-X0-.02, 0, z1+.045), (X0+.02, 0, z1+.045), .10, .08, OAKD, cuts=0, rings=True, seed=3)]+[beam((s*.95, 0, LB.z+.08), (s*.95, 0, z1-.02), .09, None, OAKD, (0, 1, 0), 0, False, s) for s in (-1, 1)]
    for s in (-1, 1):
        for q in (-1, 1): P_ = [(s*(X0+.03), -q*w_*1.08, z0-.03), (s*(X0+.03), 0, z1+.02), (s*(X0+.035), q*.20, z1+.21), (s*(X0+.04), q*.25, z1+.37), (s*(X0+.04), q*.17, z1+.45)]; L.append(tube(P_, [.048, .055, .050, .040, .014], lambda p, n: mul("c0905a", 1.2 if n.z > .3 else .88), 6))
    lv3 = part(L, "Lv3", (0, 0, 0), lv2); F2 = V((TX, 0, LB.z+.28)); po = part([tube([F2-UP*.10, F2+UP*.70], [.030, .020], lit(OAKL, 1.1, .85), 6), ball(.042, F2+UP*.72, "7d8494", detail=1, kind="metal")], "Pole3", (0, 0, 0), lv3); p2, k2 = pennant(F2+UP*.55, .52, .23, 3, lv3, "Pennon", ang=20, c=CREAM, trim="c79a55", T=TI/2, ph=1.2); idle.update({o: {"rot": two(ch)} for o, ch in k2.items()})
    turn_all(TL, (foot.name,)); clip("idle", TI, turn_keys(idle, TL), loop=True); clip("fire", T, turn_keys(fire, TL)); shade_big(reach=.7, ao=.46)
    print("NOTE swinging_log", tris(), "triangles; Foot", tris_of(foot), "Lv2+3", tris_of(lv2)); export("towers", "swinging_log")
def log_trim(T_):
    m = {}; C = V((0, 0, -LL)); rr = lambda x: LR+.015-.05*(x+LH)/(2*LH)
    # A1: broad iron hoops with studs round the log, a cap on either end
    b = []
    for x in (-1.50, -.62, .62, 1.50):
        b.append(aim(lathe([(rr(x)+.012, -.075), (rr(x)+.036, -.065), (rr(x)+.036, .065), (rr(x)+.012, .075)], color=lambda p, n: mul("7d8494", 1.35 if n.x < -.3 else 1.0), sides=12, bevel=0, kind="metal"), C+V((x, 0, 0)), (1, 0, 0)))
        for k in range(10): a = 36*k+18; d = V((0, math.cos(math.radians(a)), math.sin(math.radians(a)))); b.append(aim(cone(.034, .060, (0, 0, 0), "c3cedc", 4, bevel=0, kind="metal"), C+V((x, 0, 0))+d*(rr(x)+.030), d))
    m["A1_Swing"] = at_log(b)
    # B1: a second pair of slings, coils of rope on both trestles
    b = []
    for x in (-.82, .82): b += [tube([(x+e, 0, 0)]+[(x+e, math.sin(math.radians(a))*(LR+.035), -LL-math.cos(math.radians(a))*(LR+.035)) for a in (112, 60, 0, -60, -112)]+[(x+e, 0, 0)], .038, lambda p, n: mul("ecd9a6" if int(p.z*12+9) % 2 else "c2a065", 1.0), 5) for e in (-.055, .055)]
    m["B1_Swing"] = at_log(b); b = []
    for s in (-1, 1):
        for i in range(4): b.append(torus(.185-.012*(i % 2), .036, V((s*(TX-.02), -.50-.045*i, .98-.03*i)), ROPE[i % 2], (72, 0, 0), 11, 4, "vc"))
        b.append(tube([(s*TX, -.36, 1.16), (s*TX, -.62, 1.20)], [.030, .028], OAKD, 5))
    b += [lash((x, 0, LB.z), (1, 0, 0), .108, 3, .038, 8, True) for x in (-.82, .82)]; m["B1"] = b
    # A2: sharpened stakes along the front of the log
    b = []
    for i in range(8):
        x = (-1.42, -.98, -.60, -.20, .20, .60, .98, 1.42)[i]
        for a in ((12, 64) if i % 2 else (40,)): d = V((0, math.cos(math.radians(a)), math.sin(math.radians(a)))); p = C+V((x, 0, 0))+d*(LR-.06); b += [aim(lathe([(.062, 0), (.060, .24), (.052, .25), (0, .44)], color=lambda q, n: mul("f0d6a2" if q.z > .25 else "a8754a", 1.15 if n.y < 0 else .92), sides=5, bevel=0), p, d)]
    m["A2_Swing"] = at_log(b)
    # B2: great wheels with long handles on both ends of the drum, an iron ratchet
    b = []
    for s in (-1, 1):
        c = WY+V((s*.52, 0, 0)); b += [aim(torus(.215, .034, color=PALE, seg=14, sides=4, kind="vc"), c, (1, 0, 0)), aim(lathe([(.075, -.05), (.075, .05), (.03, .08), (0, .085)], color=iron, sides=8, bevel=0, kind="metal"), c, (s, 0, 0))]
        for k in range(4): a = math.pi*k/4+.2; d = V((0, math.cos(a), math.sin(a)))*.295; b.append(rail(c-d, c+d, .046, .046, OAKL if k % 2 else PALE, k, (1, 0, 0)))
    m["B2_Winch"] = b
    # A3: heavy stones roped on top of the log
    b = []
    for i, x in enumerate((-.62, 0, .62)):
        r = (.215, .245, .205)[i]; c = C+V((x, 0, LR+r*.72)); b += [ball(r, c, lambda p, n: mul(FIELD, 1.15 if n.z > .4 else .9), (1.12, 1, .88), 1, .12, i+3)]
        for a in (-35, 35): u = V((math.sin(math.radians(a)), 0, 0)); b.append(tube([C+V((x+u.x*.30, y*(LR+.035), .02)) if abs(y) == 1 else C+V((x+u.x*.18*(1-abs(y)), y*r*1.06, LR+r*(1.60 if y == 0 else 1.05))) for y in (-1, -.72, 0, .72, 1)], .021, ROPE[0], 4))
    m["A3_Swing"] = at_log(b)
    # B3: a ram's head carved from dark oak on the front of the log, its light horns curl round beside the eyes and stand out to both sides
    W = lambda p, n: mul("dcae74" if p.y > .50 else "a06a3a", 1.22 if n.z > .3 else .95 if n.z > -.3 else .70); b = [U.loft([(-.06, .19, .22), (.10, .225, .26), (.27, .205, .23), (.42, .150, .165, 0, -.04), (.58, .125, .130, 0, -.08), (.68, .110, .105, 0, -.10)], W, 8, axis="y")]
    for s in (-1, 1):
        P_ = []
        for k in range(12): a = math.radians(62+40*k); q = .285-.0125*k; P_.append(V((s*(.115+.026*k), .26+math.cos(a)*q, .06+math.sin(a)*q)))
        b += [tube(P_, [.105, .115, .112, .106, .100, .092, .084, .075, .065, .053, .040, .012], lambda p, n: mul("f3e6c4", 1.12 if n.z > .2 else .90), 7)]
        b += [aim(torus(r_, .015, color="b08d56", seg=7, sides=3), P_[k], P_[k+1]-P_[k-1]) for k, r_ in ((2, .108), (4, .096), (6, .080), (8, .061))]          # rings as a ram's horns have them
        b += [ball(.036, (s*.158, .43, .045), "1d120b", detail=1), ball(.024, (s*.060, .675, -.06), "4a2c18", detail=1), place(beam((s*.09, .34, .185), (s*.185, .44, .085), .05, None, "7a4a28", cuts=0, rings=False, seed=2), (0, 0, 0))]
    b.append(aim(lathe([(.235, -.03), (.25, 0), (.235, .035)], color=lambda p, n: mul("7d8494", 1.2 if n.z > .3 else .9), sides=8, bevel=0, kind="metal"), (0, .02, 0), (0, 1, 0)))
    m["B3_Swing"] = at_log(put(b, C+V((0, LR-.06, .10)), (6, 0, 0), 1.18))
    return {k: [place(o, (0, 0, 0), (0, 0, TL)) for o in L if o] for k, L in m.items()}
if __name__ == "__main__":
    ALL = dict(caltrop_barrow=[caltrop_barrow, proj_caltrop, proj_caltrops], watch_post=[watch_post, proj_shout], swinging_log=[swinging_log]); only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(ALL))
    for n in only:
        for f in ALL[n]: RND.seed(7); reset(); f()
