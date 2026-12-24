"""The paved ground towers stand on.
    from footing import pave, TOP, shade_big, cpu          foot = pave("chevron")   -> the part "Foot" of a tower, at the place where art/shapes.py puts its hexagons (origin = middle of the ground, north = +Y)
Its top lies at TOP = .13 (kerb and flags alike, worn by a hair more or less): whatever stands on it begins there or a little lower. Its rim stays RIM = .11 inside the hexagons' edges. Blue stones with a gold arrow in the kerb
look to the front. Buildings hide flags: pave("chevron", hide=lambda x, y: math.hypot(x, y-.58) < .7) leaves out flags that lie wholly under one.
    python art/build.py footing.py                 pictures of all twelve from the game's camera: art/shots/pave.png
    python art/build.py footing.py --only=base_3   the older one, game/assets/towers/base_3.glb
base_3 covers three hexagons round one corner. The corner is the origin; one hexagon lies toward -X, the others at 60 degrees to +X (Hex.foot corner 0). Its rim stays .15 inside the
hexagons' edges, so their borders can still be read. TOP is where the tower's own plinth stands (Data.SIZES[3].base): that plinth, turned 30 degrees and 1.45 times as large, just covers the three notches."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
import kit, shapes
TOP = .13; RIM = .15; KERB = .21; CUT = .985
def offset(P, d):
    """Moves every side of a polygon (counter-clockwise) inward by d."""
    out = []; n = len(P)
    for i in range(n):
        a, b, c = P[i-1], P[i], P[(i+1) % n]; e, f = (b[0]-a[0], b[1]-a[1]), (c[0]-b[0], c[1]-b[1]); le, lf = math.hypot(*e), math.hypot(*f)
        x, y = -e[1]/le-f[1]/lf, e[0]/le+f[0]/lf; k = 2*d/(x*x+y*y); out.append((b[0]+x*k, b[1]+y*k))
    return out
def clover(d):
    """Outline of the three hexagons, d inside their edges; the three notches are cut straight where the plinth covers them."""
    P = []
    for t in (-60, 60, 180):
        c = pol(1, t); P += [("n", t-60)]+[(c[0]+pol(1, t+a)[0], c[1]+pol(1, t+a)[1]) for a in (-60, 0, 60)]
    Q = offset([pol(1, p[1]) if p[0] == "n" else p for p in P], d); out = []; cut = CUT-(d-RIM)
    for i, p in enumerate(P):
        if p[0] != "n": out.append(Q[i]); continue
        r = math.hypot(*Q[i]); w = (cut-r)*math.tan(math.radians(60))
        if w <= .01: out.append(Q[i]); continue
        u = pol(1, p[1]); s = (-u[1], u[0]); out += [(u[0]*cut-s[0]*w, u[1]*cut-s[1]*w), (u[0]*cut+s[0]*w, u[1]*cut+s[1]*w)]
    return out
def pol(r, a): a = math.radians(a); return (r*math.cos(a), r*math.sin(a))
def clip_to(P, n, k):
    """The part of a convex polygon where p.n <= k."""
    out = []
    for a, b in zip(P, P[1:]+P[:1]):
        x, y = a[0]*n[0]+a[1]*n[1]-k, b[0]*n[0]+b[1]*n[1]-k
        if x <= 0: out.append(a)
        if x*y < 0: t = x/(x-y); out.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t))
    return out
def base_3():
    reset(); R = rng(11); mb = MB(); c = mix("stone", "marble_shade", .55); kerb = mix("marble_shade", "marble", .45); gap = mix(joint(c), "moss", .45); O = clover(RIM); n = len(O)
    # the bed: earth and moss that show in the joints
    I = offset(O, .02); mb.face([(*p, TOP-.045) for p in I], gap, UP)
    for a, b in zip(I, I[1:]+I[:1]): mb.face(((*a, 0), (*b, 0), (*b, TOP-.05), (*a, TOP-.05)), mul(gap, .7), V((b[1]-a[1], a[0]-b[0], 0)))
    # kerb: long worn blocks that wrap the corners, one sunk, one split
    K = clover(RIM+KERB); K = K if len(K) == n else [near2(p, K) for p in O]
    pt = lambda L, t: V((*L[int(t) % n], 0)).lerp(V((*L[(int(t)+1) % n], 0)), t % 1); J = []
    for k in range(n):
        l = math.dist(O[k], O[(k+1) % n]); J += [k+.5+R.uniform(-.05, .05)] if l < .7 else [k+.31+R.uniform(-.05, .05), k+.72+R.uniform(-.05, .05)]
    sunk, joints = 9, []
    for i, (a, b) in enumerate(zip(J, J[1:]+[J[0]+n])):
        g = .012; T = [a+g]+[k for k in range(int(a)+1, int(b)+1)]+[b-g]; P = [pt(O, t) for t in T]; Q = [pt(K, t) for t in T]
        if R.random() < .4: P[0] = P[0].lerp(Q[0], R.uniform(.12, .3)); P[0:1] = [P[0], P[0].lerp(P[1], .22)+(pt(O, T[0])-P[0])*.8]          # a knocked-off end
        low = i == sunk; F = lambda x, y, d: V((x, y, max(0, TOP-(.06 if low else .024)+d+(.03*(x+1.2) if low else 0)))); cc = stone_color(kerb, R)
        stone(mb, F, [(p.x, p.y) for p in P]+[(p.x, p.y) for p in Q[::-1]], .03, cc, .02, R, tilt=.18, base=-TOP); joints.append((pt(O, a), pt(K, a)))
    # flags: few and large, calm; none where the plinth hides them
    for t in (-60, 60, 180):
        H = [(pol(1, t)[0]+pol(1, t+60*k)[0], pol(1, t)[1]+pol(1, t+60*k)[1]) for k in range(6)]
        for k in range(6):
            m = t+60*k+30; nn = pol(1, m); d = pol(1, t)[0]*nn[0]+pol(1, t)[1]*nn[1]+.866; H = clip_to(H, nn, d-(RIM+KERB+.005 if k not in (2, 3) else .004))
        S = [pol(r, a+t+R.uniform(-3, 3)) for r, a in ((1.38, 0), (1.12, -31), (1.10, 29), (.98, -2), (1.58, -13), (1.55, 15), (.7, -20), (.7, 20))]
        for i, p in enumerate(S):
            P = H
            for j, q in enumerate(S):
                if i != j and P: nn = (q[0]-p[0], q[1]-p[1]); P = clip_to(P, nn, (q[0]**2+q[1]**2-p[0]**2-p[1]**2)/2)
            if len(P) < 3: continue
            P = [a for a, b in zip(P, P[1:]+P[:1]) if math.dist(a, b) > .03]
            if len(P) < 3 or max(math.hypot(*q) for q in P) < .98: continue
            P = inset(P, .011); F = lambda x, y, d: V((x, y, TOP-.045+d)); stone(mb, F, P, .022, mul(stone_color(c, R), R.uniform(.95, 1.04)), .015, R, tilt=.12, base=-.002)
    o = mb.obj(name="paving"); sk = Skin([o]); b = [o]
    for i in (1, 6, 12, 15, 20): p, q = joints[i % len(joints)]; b.append(moss_line(sk, p*.995+UP*TOP, q+UP*TOP, .05, i))
    for a, w in ((197, .34), (52, .28), (-74, .3)): b.append(moss(sk, sk.at(a, TOP-.03), w, .07, a, 5))
    b.append(crack(sk, sk.on(*pol(1.42, 66)), (math.cos(1.9), math.sin(1.9), 0), .3, .013, 3)); b.append(crack(sk, sk.on(*pol(1.5, 176)), (math.cos(-.6), math.sin(-.6), 0), .26, .013, 5))
    for a, r, h in ((168, 1.80, .15), (174, 1.82, .11), (31, 1.36, .15), (-88, 1.40, .13), (-34, 1.34, .11)): p = pol(r, a); b.append(tuft((*p, 0), h, 6, .04, "grass", int(a+200)))
    join(b, "Foot"); shade_scene(reach=.5, ao=.45)
    if "--noshots" not in sys.argv:
        for suf, yaw, pitch, d in (("", 0, 50, 7.5), ("_top", 0, 89, 7.5), ("_side", 40, 22, 6)): shot("base_3"+suf, (0, 0, .05), d, yaw, pitch, (640, 640), ground=False)
    export("towers", "base_3")
def near2(p, K): return min(K, key=lambda q: math.dist(p, q))
# ---------------------------------------------------------------- any shape of art/shapes.py
EDGE = .11
def rim(shape):
    """The outline of all hexagons of a shape, counter-clockwise: [(corner, hexagon, side), ...], side k runs from corner 60k to 60(k+1) and looks to 60k+30 degrees."""
    C = shapes.centres(shape); key = lambda p: (round((p[0]-C[0][0])*2), round((p[1]-C[0][1])/.8660254)); has = {key(c) for c in C}; go = {}
    for i, c in enumerate(C):
        for k in range(6):
            n = pol(3**.5, 60*k+30)
            if key((c[0]+n[0], c[1]+n[1])) not in has: p, q = ((c[0]+pol(1, 60*k+a)[0], c[1]+pol(1, 60*k+a)[1]) for a in (0, 60)); go[key(p)] = (p, i, k, key(q))
    s = min(go); at = s; out = []
    while not out or at != s: p, i, k, at = go[at]; out.append((p, i, k))
    assert len(out) == len(go), "a hole in the middle of "+shape; return out
def looks_out(shape):
    """The sides from which the tower looks to its front: sides of the outline that face it (30 degrees at most beside it) with none of its own hexagons before them."""
    C = shapes.centres(shape); f = shapes.front(shape); out = []
    for j, (p, i, k) in enumerate(rim(shape)):
        n = pol(1, 60*k+30)
        if n[0]*f[0]+n[1]*f[1] > .8 and not any(abs((c[0]-C[i][0]-n[0]*t)) < .1 and abs(c[1]-C[i][1]-n[1]*t) < .1 for c in C for t in (3**.5, 2*3**.5, 3*3**.5)): out.append(j)
    return out
def pave(shape, seed=None, hide=None, front=None):
    """The part "Foot" for a shape: worn kerb round all its hexagons, large flags in each (straight joints between the hexagons, so that each can be counted), moss, blue stones with a gold arrow where it looks out. Top at TOP.
    front=False leaves the blue stones out (the propeller has none: it looks all round). 500 to 2,500 triangles."""
    R = rng(seed or 40+sum(map(ord, shape))); mb = MB(); C = shapes.centres(shape); E = rim(shape); n = len(E); c = mix("stone", "marble_shade", .55); kerb = mix("marble_shade", "marble", .45); gap = mix(joint(c), "moss", .45)
    P = [e[0] for e in E]; O = offset(P, EDGE); K = offset(P, EDGE+KERB); I = offset(P, EDGE+.02); open_ = {(i, k) for _, i, k in E}; look_ = looks_out(shape) if (front if front is not None else shape != "propeller") else []
    def room(i, out, own):
        """Hexagon i, cut back by `out` on its open sides and by `own` where it meets a sister."""
        H = [(C[i][0]+pol(1, 60*k)[0], C[i][1]+pol(1, 60*k)[1]) for k in range(6)]
        for k in range(6): m = pol(1, 60*k+30); H = clip_to(H, m, C[i][0]*m[0]+C[i][1]*m[1]+.8660254-(out if (i, k) in open_ else own))
        return H
    # the bed: earth and moss that show in the joints
    for i in range(len(C)): mb.face([(*p, TOP-.045) for p in room(i, EDGE+.02, 0)], gap, UP)
    for a, b in zip(I, I[1:]+I[:1]): mb.face(((*a, 0), (*b, 0), (*b, TOP-.05), (*a, TOP-.05)), mul(gap, .7), V((b[1]-a[1], a[0]-b[0], 0)))
    # kerb: long worn blocks that wrap the corners, a few with a knocked-off end, one sunk
    pt = lambda L, t: V((*L[int(t) % n], 0)).lerp(V((*L[(int(t)+1) % n], 0)), t % 1); J = []
    for k in range(n): J += [k+.17, k+.83] if k in look_ else [k+.5+R.uniform(-.08, .08)] if n > 12 and k % 2 else [k+.30+R.uniform(-.05, .05), k+.71+R.uniform(-.05, .05)]
    sunk = R.randrange(len(J)); joints = []; gold = MB()
    for i, (a, b) in enumerate(zip(J, J[1:]+[J[0]+n])):
        g = .012; T = [a+g]+[k for k in range(int(a)+1, int(b)+1)]+[b-g]; A = [pt(O, t) for t in T]; B = [pt(K, t) for t in T]; k = int(a); blue = k in look_ and int(b) == k; joints.append((pt(O, a), pt(K, a)))
        if R.random() < .3 and not blue: A[0] = A[0].lerp(B[0], R.uniform(.12, .3)); A[0:1] = [A[0], A[0].lerp(A[1], .22)+(pt(O, T[0])-A[0])*.8]
        low = i == sunk and not blue; F = lambda x, y, d: V((x, y, max(0, TOP-(.045 if low else .024)+d))); Q = [(p.x, p.y) for p in A]+[(p.x, p.y) for p in B[::-1]]
        stone(mb, F, Q, .03, stone_color(kerb, R), .02, R, tilt=0 if blue else .18, base=-TOP)
        if not blue: continue
        # the stone that looks out: a blue field let into it, a thin gold line along its outer edge, a gold arrowhead across it
        u = (A[1]-A[0]).normalized(); o = V((u.y, -u.x, 0)); m = (A[0]+A[1]+B[0]+B[1])/4; l = (A[1]-A[0]).length/2-.035; w = KERB/2-.022; z = UP*(TOP+.021); q = lambda x, y, h=0: m+u*x+o*y+z+UP*h
        mb.face((q(-l, -w), q(l, -w), q(l, w), q(-l, w)), [mul("royal", .82), mul("royal", .82), mul("royal", 1.12), mul("royal", 1.12)], UP)
        for y0, y1 in ((w-.014, w+.012), (-w-.010, -w+.010)): gold.face((q(-l, y0, .004), q(l, y0, .004), q(l, y1, .004), q(-l, y1, .004)), GOLD, UP)
        for s in (-1, 1): gold.face((q(0, w+.005, .007), q(s*.17, -w+.035, .007), q(s*.17, -w-.035, .007), q(0, w-.075, .007)), "f0b93a", UP)
    # flags: few and large, calm
    for i, h in enumerate(C):
        H = room(i, EDGE+KERB+.004, .006); t = R.uniform(0, 60); S = [(h[0]+pol(r, a+t+R.uniform(-9, 9))[0], h[1]+pol(r, a+t+R.uniform(-9, 9))[1]) for r, a in ((R.uniform(.04, .14), 0), (.60, 10), (.56, 84), (.62, 150), (.56, 222), (.60, 296))]
        for a, p in enumerate(S):
            G = H
            for b, q in enumerate(S):
                if a != b and G: nn = (q[0]-p[0], q[1]-p[1]); G = clip_to(G, nn, (q[0]**2+q[1]**2-p[0]**2-p[1]**2)/2)
            G = [x for x, y in zip(G, G[1:]+G[:1]) if math.dist(x, y) > .03]
            if len(G) < 3 or hide and all(hide(*x) for x in G): continue
            stone(mb, lambda x, y, d: V((x, y, TOP-.030+d)), inset(G, .011), .022, mul(stone_color(c, R), R.uniform(.95, 1.04)), .015, R, tilt=.12, base=-.017)
    o = mb.obj(name="paving"); sk = Skin([o]); b = [o, gold.obj("metal")]; free = lambda p: not (hide and hide(p[0], p[1]))
    for p, q in R.sample(joints, min(len(joints), 2+len(C)//2)): b.append(moss_line(sk, p*.995+UP*TOP, q+UP*TOP, .05, R.random()))
    for i in R.sample(range(n), min(3, 1+len(C)//3)):          # a cushion of moss that hangs over the kerb
        m = pt(O, i+R.uniform(.35, .65)); u = pol(1, 60*E[i][2]+30); h_ = sk.t.ray_cast(m+V((*u, 0))*.5+UP*(TOP-.03), -V((*u, 0)))[0]
        if h_ and i not in look_: b.append(moss(sk, (h_, V((*u, 0))), .30, .07, R.random(), 5))
    X = [c_ for c_ in C if free(c_)]
    for c_ in R.sample(X, min(len(X), 1+len(C)//4)): a = R.uniform(0, 360); b.append(crack(sk, sk.on(c_[0]+pol(.3, a)[0], c_[1]+pol(.3, a)[1]), (*pol(1, a+R.uniform(100, 200)), 0), .28, .013, R.random()))
    for i in [i for i in range(n) if (E[i][2]-E[i-1][2]) % 6 == 5][:3]: p = V((*O[i], 0)).lerp(V((*P[i], 0)), .30); b.append(tuft(p, .12, 6, .035, "grass", R.random()))          # grass in the notches between two hexagons
    return join(b, "Foot")
def shade_big(**k):
    """shade_scene for models wider than the ground kit.py puts under them."""
    bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in ((-9, -9, -.001), (9, -9, -.001), (9, 9, -.001), (-9, 9, -.001))]); g = new_obj("_ground", bm, "grass"); shade_scene(ground=False, **k); bpy.data.objects.remove(g)
def cpu(samples=20, threads=3):
    """Pictures from the processor alone (Cycles), for when the graphics card is taken: call it once, then shot(), look() and pic() as always."""
    def studio(res, transparent, night=False):
        made = old(res, transparent, night); s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.threads_mode = "FIXED"; s.render.threads = threads; return made
    if kit._studio.__name__ != "studio": old = kit._studio; kit._studio = studio
def hexes(shape, at=(0, 0), z=0.0, c="grass"):
    """The land under a shape, for pictures: hexagons with a bright rim, as the game's."""
    out = []
    for x, y in shapes.centres(shape): out += [lathe([(.985, -.5), (.985, -.03), (.955, 0)], (x+at[0], y+at[1], z), lambda p, n: mul(c, .62) if n.z < .3 else mul(c, 1.25) if n.z < .95 else col(c), 6, bevel=0)]
    return join(out, "_land")
def sheet():
    """art/shots/pave.png: all twelve as the game's camera sees them, and art/shots/pave_near.png."""
    reset(); names = list(shapes.CELLS); foot = {}
    for i, k in enumerate(names): o = pave(k); foot[k] = o; place(o, ((i % 4-1.5)*7.4, (1-i//4)*8.2, 0)); hexes(k, ((i % 4-1.5)*7.4, (1-i//4)*8.2)); print("NOTE", k, sum(len(p.vertices)-2 for p in o.data.polygons), "triangles")
    cpu(12); bpy.context.view_layer.update(); shade_scene(reach=.5, ao=.45, ground=False)
    shot("pave", (0, 0, 0), 62, 0, 52, (1500, 1050), ground=False); shot("pave_near", (-7.4, -8.2, 0), 17, 0, 52, (1200, 600), ground=False); print("OK pave")
if __name__ == "__main__":
    if any(a.startswith("--only=base_3") for a in sys.argv): base_3()
    else: sheet()
