"""Three towers of the Ravenfolk: Grave Lantern, Burial Cart, Coffin Nailer, and the grumbling raven in a coat who works at each of them (raven() below).
    python art/build.py sw2.py --only=grave_lantern                     the tower (grave_lantern, burial_cart, coffin_nailer, proj)
    python art/build.py trim_a.py --only=grave_lantern --check           its six upgrade parts (TRIM below)
    python art/build.py look.py --out=x "--put=grave_lantern@0,0+3^aba" --anim=fire --times=0,.3,.5,.9
Black here = dark slate, black feathers, tarnished silver, a pale lantern and a little violet; every dark shape has a light edge, so that it reads by night and from afar.
Everything is built where it stands in the world, joints without a turn: "rot" keys are turns about the world's axes."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big
import units as U, engines_parts as EP
SLATE, SLATE_L, SLATE_D = "6c738a", "949bb3", "474c60"; FEATHER, FEATHER_L = "2c2d40", "565a7c"; COAT, COAT_L, COAT_D = "3b3b55", "5d4a8a", "2c2744"; LILAC = "a99bd0"; BEAK = "d9b066"; SILVER, SILVER_D = "c6ccd9", "868da0"; LEG = "9a8f94"
CROOK, CROOK_L, CROOK_D = "6a5355", "a08579", "4a393e"; PAPER = "efe6cf"; LINING = "a63a4c"
M = dict(c=SLATE_L, low=SLATE)
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
rot = lambda a, x: Matrix.Rotation(math.radians(a), 3, x)
def put(L, at=(0, 0, 0), rot=(0, 0, 0), k=1.0): return [place(o, at, rot, k if isinstance(k, tuple) else (k,)*3) for o in L if o]
def lit(c, a=1.35, b=.82): return lambda p, n: mul(c, a if n.z > .55 else 1.08 if n.z > 0 else b)
def ease(a, b, t): x = max(0, min(1, (t-a)/(b-a))); return x*x*(3-2*x)
def silver(p, n): return mul(SILVER, 1.25 if n.z > .5 else 1.0 if n.z > -.2 else .7)
def iron(p, n): return mul("565a6c", 1.6 if n.z > .55 else 1.1 if n.z > .1 else .75)
def slate_foot(o):
    """The paving of the Ravenfolk: the same stones as everywhere, but slate; what is gold and blue on them turns silver and violet."""
    la = o.data.color_attributes["Col"].data; dark, light, green = col("4d5266"), col("b4bacd"), col("6d8a3f")
    for l in la:
        r, g, b = l.color[:3]; v = .3*r+.55*g+.15*b
        if g > r*1.12 and g > b*1.5: l.color = (*[(x*.6+y*.4)*.8 for x, y in zip((r, g, b), green)], 1); continue          # moss stays
        if b > r*2.2: l.color = (*mul(COAT_L, .5+v*2.2), 1); continue
        if r > b*3: l.color = (*mul(SILVER, .55+v), 1); continue
        t = min(1, v/.72); l.color = (*[(x+(y-x)*t)*(.55+.55*t) for x, y in zip(dark, light)], 1)
    return o
def loft(R, colour, N=14, hem=0.0, close=True, rim=None):
    """Cloth through rings [(z, rx, ry, y of its middle)] from the hem up. hem = how ragged its lower edge is; rim = colour of a light border there. colour(i, j) -> colour."""
    mb = MB(); G = []
    for j, (z, rx, ry, y) in enumerate(R):
        G.append([V((math.cos(2*math.pi*(i+.5)/N)*rx, y+math.sin(2*math.pi*(i+.5)/N)*ry, z-(hem*(1 if i % 2 else -.55)*(1+.35*math.sin(i*2.3)) if j == 0 else 0))) for i in range(N)])
    if rim: G.insert(1, [a.lerp(b, .22) for a, b in zip(G[0], G[1])])
    for j in range(len(G)-1):
        for i in range(N):
            q = (i+1) % N; c = rim if rim and j == 0 else colour(i, j-(1 if rim else 0)); m = (G[j][i]+G[j][q])/2; o = m-V((0, R[0][3], m.z)); f = (1.16 if i % 2 else .88); mb.face((G[j][i], G[j][q], G[j+1][q], G[j+1][i]), [mul(c, f*.9), mul(c, f*.9), mul(c, f*1.08), mul(c, f*1.08)], o)
    if close: mb.face(G[-1], colour(0, len(R)-2), UP); mb.face([p for p in G[1 if rim else 0]], "1d1626", -UP)
    return spare(mb.obj())
def feather(p, d, l=.3, w=.05, n=UP, c=FEATHER, tip=None):
    """One stiff feather from p along d, folded along its quill, light on one side."""
    p, d, n = V(p), V(d).normalized(), V(n); s = d.cross(n).normalized(); n = s.cross(d); mb = MB(); P = [p, p+d*l*.45+n*.012, p+d*l]
    for g in (1, -1):
        for u, k in ((1, 1.0), (-1, .7)): a, b = p+d*l*.18+s*g*w*.75-n*.006, p+d*l*.72+s*g*w-n*.012; mb.face((P[0], a, b, P[2], P[1]), [mul(tip or c, k), mul(c, k*(1.7 if g > 0 else 1.0)), mul(tip or c, k*(1.9 if g > 0 else 1.2)), mul(tip or c, k), mul(c, k)], n*u)
    return mb.obj()
def bend(sh, ha, pole, l1, l2):
    d = ha-sh; l = min(d.length, (l1+l2)*.985); d = d.normalized(); a = (l1*l1-l2*l2+l*l)/(2*l); n = (pole-d*pole.dot(d)).normalized(); return sh+d*a+n*math.sqrt(max(0, l1*l1-a*a)), sh+d*l
def sleeve(sh, ha, pole, c=COAT, grip=None, k=1.0):
    """A wide coat sleeve from shoulder to hand, light cuff, three feathers for fingers curled round `grip` (a direction)."""
    sh, ha = V(sh), V(ha); el, h = bend(sh, ha, V(pole), .20*k, .20*k); w = el.lerp(h, .78); d = (h-el).normalized(); F = lit(c, 1.5, .85); g = V(grip).normalized() if grip else V((0, 0, 1)); s = d.cross(g).normalized()
    b = [tube([sh, el, w], [.075*k, .066*k, .082*k], F, 7), tube([w-d*.03*k, w+d*.012*k], [.093*k, .093*k], lit(LILAC, 1.1, .8), 7), ball(.046*k, h, lit(FEATHER, 1.9, 1.1), detail=1)]
    for i in (-1, 0, 1): q = h+g*i*.030*k; b.append(tube([q, q+d*.055*k+s*.012*k, q+d*.062*k+s*.062*k], [.022*k, .020*k, .005*k], lit(FEATHER_L, 1.4, .8), 5))
    return b
SHO = lambda s: V((s*.165, .015, .735))          # his shoulders, before he is turned and scaled
def raven(hood=True, hat=False, coat=COAT, cape=COAT_L, apron=None, hands=((.24, .20, .45), (-.24, .20, .45)), poles=((1, -.4, -.5), (-1, -.4, -.5)), grips=(None, None), legs=True, look=(0, 0), specs=False):
    """{part: its pieces}, {part: its joint}: a raven 1.16 tall, facing +Y, feet at the origin. Parts: Raven (coat, legs, tail), Skull, ArmR (+X), ArmL. look = how far his head is turned and nods."""
    P, J = {}, {"Raven": V((0, 0, .26)), "Skull": V((0, .02, .84)), "ArmR": SHO(1), "ArmL": SHO(-1)}; b = []
    vest = lambda i, j: (apron or mix(coat, LILAC, .30)) if i in (3,) else coat          # the panel down his front
    for s in (-1, 1):
        q = V((s*.105, .02, 0)); L = [tube([q+UP*.30, q+V((0, -.015, .16)), q+UP*.035], [.036, .026, .028], lit(LEG, 1.3, .85), 5)]
        for x, y in ((-.075, .135), (0, .165), (.08, .125), (.0, -.10)): L.append(tube([q+UP*.035, q+V((x*.6, y*.6, .038)), q+V((x, y, .008))], [.027, .022, .006], lit(LEG, 1.25, .85), 4))
        if legs is True: b += L
        else: P["LegR" if s > 0 else "LegL"] = L; J["LegR" if s > 0 else "LegL"] = q+UP*.32
    b += [loft([(.215, .285, .255, -.02), (.40, .262, .232, -.02), (.58, .235, .205, -.01), (.74, .175, .150, .01)], vest, 14, .050, rim=mix(coat, LILAC, .55))]
    b += [feather((x, -.20, .40), (x*1.5, -.62, -.46), .44-.06*abs(x)*6, .062, (0, -.3, 1)) for x in (-.10, .10, 0)]
    b += [loft([(.585, .300, .270, -.01), (.70, .245, .215, 0), (.80, .150, .130, .02), (.86, .090, .08, .03)], lambda i, j: cape, 14, .050, rim=LILAC)]
    b += [ball(.022, (0, .245-.012*k, .52-.12*k), silver, detail=1, kind="metal") for k in range(3)]
    if apron: b += [U.bx((.25, .022, .34), (0, .235, .23), lit(apron, 1.3, .95), (6, 0, 0), 0, (.8, 1))]
    P["Raven"] = b; h = []
    h += [ball(.165, (0, .085, .965), lit(FEATHER, 1.9, 1.0), (.95, 1.05, 1), 2 if not hood else 1)]
    h += [tube([(0, .16, .955), (0, .30, .955), (0, .415, .915), (0, .50, .835)], [.095, .078, .048, .004], lambda p, n: mul(BEAK, 1.22 if n.z > .45 else 1.0 if n.z > -.1 else .72), 6), tube([(0, .17, .885), (0, .30, .880), (0, .385, .862)], [.062, .046, .006], mul(BEAK, .62), 5)]
    for s in (-1, 1): h += [ball(.060, (s*.088, .222, 1.000), "fff6dc", detail=1), ball(.027, (s*.100, .272, 1.004), "17141f", detail=1), U.bx((.150, .060, .034), (s*.098, .222, 1.046), lit(FEATHER, 2.2, 1.2), (0, s*20, -s*14), 0)]
    if specs: h += [tube([V((s*.108, .245, 1.0))+V((s*.058*math.cos(a), .0, .058*math.sin(a))) for a in np.linspace(0, 2*math.pi, 8)], [.009]*8, SILVER, 4, "metal") for s in (-1, 1)]+[tube([(-.05, .25, 1.01), (.05, .25, 1.01)], [.008]*2, SILVER, 4, "metal")]
    if hood:          # the opening looks forward, the tip droops behind him
        mb = MB(); N = 12; R = [(.085, .232, .240, 1.000), (.050, .245, .255, 1.000), (-.05, .238, .240, .995), (-.150, .165, .170, .995), (-.255, .085, .085, .965)]; G = []
        for j, (y, rx, rz, z) in enumerate(R): G.append([V((math.cos(2*math.pi*(i+.5)/N)*rx, y+(.05*math.sin(2*math.pi*(i+.5)/N) if j < 2 else 0), z+math.sin(2*math.pi*(i+.5)/N)*rz)) for i in range(N)])
        for j in range(len(G)-1):
            for i in range(N): q = (i+1) % N; m = (G[j][i]+G[j][q])/2-V((0, R[j][0], R[j][3])); c = LILAC if j == 0 else cape; k = 1.32 if m.z > .12 else 1.0 if m.z > -.05 else .78; mb.face((G[j][i], G[j][q], G[j+1][q], G[j+1][i]), mul(c, k*(1.06 if i % 2 else .94)), m)
        tip = V((0, -.36, .885))
        for i in range(N): q = (i+1) % N; mb.face((G[-1][i], G[-1][q], tip), mul(cape, 1.2 if i < 6 else .8), (G[-1][i]+G[-1][q])/2-V((0, -.2, .96)))
        mb.face([p+V((0, -.05, 0)) for p in G[0]], "17141f", (0, 1, 0)); h.append(spare(mb.obj()))
    else: h += [feather((x, .0, 1.09), (x*2.2, -.8, .55-abs(x)), .20, .040, (0, .5, 1)) for x in (-.07, .07, 0)] if not hat else []
    if hat:          # an undertaker's tall hat, a little sat upon
        T = [(.198, 0, 0), (.204, .018, 0), (.142, .030, 0), (.132, .13, .012), (.142, .23, .040), (.158, .315, .078), (.150, .338, .084), (0, .342, .084)]; mb = MB(); N = 12; G = [[V((math.cos(2*math.pi*i/N)*r-dy*.5, .03+math.sin(2*math.pi*i/N)*r-dy, 1.105+z)) for i in range(N)] for r, z, dy in T]
        for j in range(len(G)-1):
            for i in range(N): q = (i+1) % N; m = (G[j][i]+G[j][q])/2-sum(G[j], V())/N; mb.face((G[j][i], G[j][q], G[j+1][q], G[j+1][i]), mul("34344a", (1.9 if j in (1, 6) else 1.25 if m.x < 0 else .95)), m+UP*(.2 if j in (1, 6) else 0)-(UP*.3 if j == 0 else V()))
        h.append(spare(mb.obj())); h += [place(hoop(.136, 0, .060, 12, 0, "iron", .008, kind="vc"), (0, .028, 1.137)), cbox((.075, .02, .068), (0, .176, 1.133), silver, ch=.008, kind="metal")]
        la = h[-2].data.color_attributes["Col"].data
        for l in la: l.color = (*mul(LILAC, .95), 1)
    turn_, nod = look; T_ = Matrix.Translation(J["Skull"]) @ (rot(turn_, "Z") @ rot(nod, "X")).to_4x4() @ Matrix.Translation(-J["Skull"])
    for o in h: o.data.transform(T_)
    P["Skull"] = h; P["ArmR"] = sleeve(J["ArmR"], hands[0], poles[0], coat, grips[0]) if hands[0] else []; P["ArmL"] = sleeve(J["ArmL"], hands[1], poles[1], coat, grips[1]) if hands[1] else []
    return P, J
def stand_him(P, J, at, yaw, k, par, pre=""):
    """Puts him in the world: turned, scaled, his joints as origins. -> {part: object}, {part: joint}"""
    O, Q = {}, {}; at = V(at); R = rot(yaw, "Z")
    for n in ["Raven"]+[n for n in P if n != "Raven"]:
        if not P[n]: continue
        o = join(put(P[n], at, (0, 0, yaw), k), pre+n); q = at+R @ (J[n]*k); pivot(o, q); parent(o, O["Raven"] if n != "Raven" else par); O[n] = o; Q[n] = q
    return O, Q
def act(o, T, rot=None, loc=None, scale=None, step=2):
    """Keys for one part, sampled: rot(t) -> degrees or a 3x3 matrix, loc(t) -> offset, scale(t)."""
    n = round(T*FPS); F = sorted(set(list(range(0, n+1, step))+[n])); ks = {}; last = None
    if rot:
        L = []
        for f in F:
            a = rot(f/FPS)
            if isinstance(a, Matrix): e = a.to_euler("XYZ", last) if last else a.to_euler("XYZ"); last = e; a = [math.degrees(x) for x in e]
            L.append((f/FPS, a))
        ks["rot"] = L
    if loc: ks["loc"] = [(f/FPS, V(loc(f/FPS))) for f in F]
    if scale: ks["scale"] = [(f/FPS, scale(f/FPS)) for f in F]
    return {o: ks}
def tiny(t, T): return .001+.003*math.sin(math.pi*t/T)          # as good as gone; the exporter drops a track that never changes, and then the thing would stand there in full size
def about(axis, a): return Matrix.Rotation(math.radians(a), 3, V(axis))
def reach(sh, h0, h1): return V(h0-sh).rotation_difference(V(h1-sh)).to_matrix()
def part(L, name, at, par=None): o = join([x for x in L if x], name); pivot(o, V(at)); return parent(o, par) if par else o
def count(o): return (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(count(c) for c in o.children)
def done(tid, T, TI, idle, fire, more=None, **k):
    clip("idle", TI, idle, loop=True); clip("fire", T, fire)
    for n, (t, ks) in (more or {}).items(): clip(n, t, ks, loop=True)
    shade_big(reach=.7, ao=.42); print("NOTE", tid, tris(), "triangles:", {o.name: count(o) for o in bpy.context.scene.objects if o.name in ("Foot", "Base", "Lv2", "Lv3", "Raven")}); export("towers", tid)
def candle(at, h=.09, r=.022): return [lathe([(r*1.5, 0), (r*1.2, .012), (r, .02), (r*.9, h), (0, h)], at, lambda p, n: mul(PAPER, 1.0), 6, bevel=0), EP.flame(V(at)+UP*h, UP, r*.8, .07, .1, "glow_frost", 4, 1)]
# ================================================================ Grave Lantern
def lantern4(w=.18, h=.56, lids=True):
    """The great lantern: four panes of pale light between silver bars, a pointed roof with an eave; its ring at the origin, it hangs down. -> (what is fixed, [four shutters with hinge and turn])."""
    z1 = -.17; z0 = z1-h; b = [torus(.055, .015, (0, 0, -.045), SILVER, (90, 0, 25), 10, 5), lathe([(w*1.40, z1-.012), (w*1.44, z1+.020), (w*.50, z1+.125), (.035, z1+.145), (0, z1+.15)], color=lambda p, n: mul(SILVER_D if n.z < .2 else SILVER, 1.3 if n.x < 0 else .95), sides=4, bevel=0, kind="metal", spin=.5)]
    b += [lathe([(w*1.15, z0-.055), (w*1.60, z0-.03), (w*1.60, z0), (w*1.2, z0+.012), (0, z0+.012)], color=silver, sides=4, bevel=0, kind="metal", spin=.5), lathe([(0, z0-.12), (.04, z0-.09), (.05, z0-.05)], color=silver, sides=6, bevel=0, kind="metal")]
    for x in (-1, 1):
        for y in (-1, 1): b.append(tube([(x*w, y*w, z0), (x*w, y*w, z1)], [.021, .021], silver, 4, "metal"))
    b.append(lathe([(.05, z0+.01), (.065, z0+.05), (.03, z0+.07), (0, z0+.07)], color=iron, sides=6, bevel=0, kind="metal")); S = []
    for i, n in enumerate(("ShutE", "ShutN", "ShutW", "ShutS")):
        if not lids: break
        a = 90*i; q = [cbox((.016, 2*w*.93, h*.19), (0, 0, -h*.19), lambda p, m: mul(SLATE_D, 1.9 if abs(m.x) > .5 else 2.6), ch=.006)]+[cbox((.022, 2*w*.93, .03), (0, 0, -h*.19), silver, ch=.006, kind="metal")]
        S.append((n, put(q, hx(w+.022, a, z1), (0, 0, a)), hx(w+.022, a, z1), hx(1, a+90)))
    return b, S
def grave_lantern():
    foot = slate_foot(pave("dot", hide=lambda x, y: math.hypot(x, y) < .66, front=False)); b = []; T, TI = 1.6, 2.8; Z = .33
    # ---- one great worn slab of slate, six-sided as the field
    q6 = lambda r, s=0: [tuple(hx(r, 60*k+s)[:2]) for k in range(6)]; b += [ring_wall(q6(.775), q6(.745), TOP-.02, Z-.055, 1, .36, 5, depth=.03, bevel=.02, **M)]
    mb = MB(); R = rng(9); P = q6(.765)
    for i in range(6): a, c_ = P[i], P[(i+1) % 6]; stone(mb, lambda x, y, d: V((x, y, Z-.055+d)), [(a[0]*.985, a[1]*.985), (c_[0]*.985, c_[1]*.985), (c_[0]*.36, c_[1]*.36), (a[0]*.36, a[1]*.36)], .055, stone_color(SLATE_L, R), .016, R, tilt=.10)
    stone(mb, lambda x, y, d: V((x, y, Z-.055+d)), q6(.262), .055, stone_color(SLATE_L, R), .014, R, tilt=.05); b.append(mb.obj()); sk = Skin(b)
    b += [crack(sk, sk.on(-.40, -.50), (1, .35, 0), .34, .016, 3, c="4a4d5e", light="d3d8e6"), moss(sk, sk.at(243, Z-.03), .26, .08, 4, 4), moss_line(sk, (.30, -.56, Z), (.62, -.10, Z), .045, 5)]
    base = strip_down(join(b, "Base"), -.8); idle, fire = {}, {}
    # ---- the pole: crooked, planted at his side, a hook to the right
    F = V((.27, .06, Z)); X = [F, F+V((.05, 0, .50)), F+V((-.05, .01, 1.02)), F+V((.04, .02, 1.56)), F+V((-.03, .02, 2.02)), F+V((.02, .02, 2.34))]; p = [tube(X, [.052, .055, .047, .046, .040, .022], lit(CROOK, 1.7, .9), 7)]
    H = [X[3]*.35+X[4]*.65, F+V((.13, .02, 2.10)), F+V((.28, .01, 2.22)), F+V((.42, .0, 2.14)), F+V((.46, .0, 2.02))]; p += [tube(H, [.040, .036, .032, .026, .012], lit(CROOK, 1.8, .9), 6)]
    p += [tube([X[2], X[2]+V((-.10, -.02, .10)), X[2]+V((-.13, -.02, .19))], [.034, .022, .008], lit(CROOK, 1.7, .9), 5), lash(X[4]+UP*.03, UP, .043, 3, .024, 8), tube([F-UP*.03, F+UP*.07], [.066, .062], silver, 7, "metal")]
    pole = part(p, "Pole", F, base); hk = F+V((.36, .0, 2.185)); fx, S = lantern4(); ln = part(put(fx, hk), "Lantern", hk, pole)
    lids = [(part(put(L, hk), n, hk+q, ln), ax) for n, L, q, ax in S]; fc = hk+UP*(-.17-.49); fl = part([EP.flame(fc-UP*.02, UP, .165, .50, .10, "glow_frost", 8, 3), EP.flame(fc-V((0, .11, .01)), UP, .080, .32, .1, "glow_white", 6, 4), EP.flame(fc+V((.05, -.02, 0)), hx(.3, -30, 1), .05, .20, .2, "glow_magic", 5, 6)], "Flame", fc, ln); mid = hk+UP*(-.45)
    r = MB()          # Rays: flat blades of pale light that stand out from the lantern on all sides
    for i in range(12):
        d = hx(1, 30*i+15, (.35, -.25, .8)[i % 3]).normalized(); s = d.cross(UP).normalized()*.045
        for e in (s, s.cross(d)): [r.face((mid+d*.30-e, mid+d*(.72 if i % 2 else .95), mid+d*.30+e), "gold", n) for n in (e.cross(d), d.cross(e))]
    rays = part([r.obj("glow_frost")], "Rays", mid, ln)
    # ---- he: hooded, displeased, the pole in his left hand, the other one in his side
    K, at, yaw = 1.26, V((-.20, -.08, Z)), -140; loc_ = lambda q: rot(-yaw, "Z") @ (V(q)-at)/K; grip = V((.292, .055, Z+.78)); P_, J_ = raven(hands=((.235, .10, .47), loc_(grip)), poles=((1.2, -.6, .1), (-1, -.5, -.8)), grips=(None, (0, 0, 1)), look=(-6, 13)); O, Q = stand_him(P_, J_, at, yaw, K, base)
    # ---- how it moves: he lifts the pole, bangs it down (.45), the lids fly open, the flame leaps; then they sink like tired eyelids
    up_ = lambda t: .17*ease(0, .30, t)*(1-ease(.36, .45, t)); tilt = lambda t: -4*ease(0, .30, t)*(1-ease(.36, .45, t)); open_ = lambda t: (112*ease(.44, .56, t)+10*math.sin((t-.56)*22)*math.exp(-(t-.56)*7)*(t > .56))*(1-ease(1.05, 1.55, t)); D = rot(yaw, "Z") @ V((1, 0, 0)); lp = lambda t: V((0, 0, up_(t)))
    fire.update(act(pole, T, lambda t: (0, tilt(t), 0), lp)); fire.update(act(O["ArmL"], T, lambda t: reach(Q["ArmL"], grip, F+lp(t)+rot(tilt(t), "Y") @ (grip-F)))); fire.update(act(O["Raven"], T, lambda t: about(D, 5*ease(0, .28, t)-13*ease(.34, .46, t)+8*ease(.6, 1.2, t)), lambda t: (0, 0, .03*ease(0, .3, t)*(1-ease(.36, .45, t))))); fire.update(act(O["Skull"], T, lambda t: about(D, 10*ease(.40, .52, t)*(1-ease(.9, 1.4, t)))))
    for o, ax in lids: fire.update(act(o, T, lambda t, ax=ax: about(ax, -open_(t)))); idle.update(act(o, TI, lambda t, ax=ax: about(ax, -5+5*math.cos(2*math.pi*t/TI*2)), step=6))
    sw = lambda t, n, a: (a*math.sin(2*math.pi*t/n), 1.5*a*math.sin(2*math.pi*t/n+1)-1.5*a*math.sin(1), 0); fire.update(act(ln, T, lambda t: (4*math.sin(t*9)*ease(.40, .5, t)*(1-ease(.7, 1.6, t)), 11*math.sin((t-.42)*8)*ease(.40, .5, t)*(1-ease(.8, 1.6, t)), 0))); idle.update(act(ln, TI, lambda t: sw(t, TI, 3), step=6))
    fire.update(act(fl, T, None, None, lambda t: (1+.45*ease(.44, .56, t)*(1-ease(.95, 1.4, t)), 1+.45*ease(.44, .56, t)*(1-ease(.95, 1.4, t)), 1+.42*ease(.44, .56, t)*(1-ease(.95, 1.4, t))+.08*math.sin(t*25)*(1-ease(1.4, 1.6, t))*ease(0, .1, t)))); idle.update(act(fl, TI, None, None, lambda t: (1, 1, 1+.10*math.sin(2*math.pi*t/TI*4)), step=4))
    ray = lambda t: max(.001, ease(.44, .54, t)*1.15-.15*ease(.54, .62, t)-1.0*ease(.80, 1.02, t)); fire.update(act(rays, T, lambda t: (0, 0, 40*t), None, ray)); idle.update(act(rays, TI, None, None, lambda t: tiny(t, TI), step=21))
    br = lambda t: math.sin(2*math.pi*t/TI); idle.update(act(O["Raven"], TI, None, None, lambda t: (1+.006*br(t), 1+.006*br(t), 1+.014*br(t)), step=6)); idle.update(act(O["Skull"], TI, lambda t: (0, 0, 14*ease(.5, .9, t)*(1-ease(1.7, 2.1, t))), step=3))
    empty("Muzzle", mid, base); fl0 = X[4]+V((-.01, 0, .13)); pn, k_ = pennant(fl0+V((-.03, .0, .03)), .44, .17, 3, pole, ang=170, c=COAT_L, trim=SILVER); idle.update(k_)
    # ---- level 2: a crooked iron fence round the back of the slab, a headstone with a feather on it, candles before him
    L = []; RF = .665
    for e in (0, 1, 2): L += fence(hx(RF, 60*e), hx(RF, 60*e+60), Z, .40, 4, e, first=e == 0)
    L += candle(hx(.60, 296, Z-.004), .15, .030)+candle(hx(.55, 311, Z-.004), .10, .030)+candle(hx(.60, 243, Z-.004), .12, .030)+headstone(V((-.33, .40, Z-.01)), .34, .46, 8)
    part(L, "Lv2", (0, 0, 0), base)
    # ---- level 3: a silver crow with spread wings on top of the pole, silver bands round it (Lv3 hangs on the Pole, for he lifts it)
    L = crow(X[-1]+UP*.16, 1.0, 200)+[tube([X[k]*(1-f)+X[k+1]*f-UP*.03, X[k]*(1-f)+X[k+1]*f+UP*.03], [.064, .064], silver, 8, "metal") for k, f in ((1, .5), (2, .55), (3, .2))]+[lathe([(.040, 0), (.052, .03), (.030, .06), (.050, .11), (0, .20)], X[-1]-UP*.03, silver, 7, bevel=0, kind="metal")]
    part(L, "Lv3", F, pole); done("grave_lantern", T, TI, idle, fire)
def fence(p, q, z, h, n, seed, first=False):
    """Old iron pickets between two corners, none quite upright: a taller post with a knob at each corner."""
    R = random.Random(seed+3); b = []; p, q = V((p.x, p.y, z)), V((q.x, q.y, z)); d = q-p
    post = lambda a: [tube([a-UP*.03, a+V((R.uniform(-.02, .02), R.uniform(-.02, .02), h*1.12))], [.030, .026], iron, 5, "metal"), ball(.040, a+UP*(h*1.15), silver, detail=1, kind="metal")]
    if first: b += post(p)
    b += post(q)
    for k in (.30, .78): b.append(tube([p+UP*h*k, q+UP*h*(k+R.uniform(-.03, .03))], [.015, .015], iron, 4, "metal"))
    for i in range(n): a = p+d*((i+.5)/n); t = V((R.uniform(-.03, .03), R.uniform(-.03, .03), h*R.uniform(.92, 1.06))); b += [tube([a, a+t, a+t+UP*.02, a+t*1.0+UP*.10], [.014, .014, .028, .002], iron, 4, "metal")]
    return b
def crow(at, k=1.0, yaw=0):
    """A small silver crow, wings half spread: beak along +Y before it is turned. About 90 triangles."""
    b = [ball(.075, (0, 0, .07), silver, (.8, 1.5, .85), 1, kind="metal"), ball(.048, (0, .10, .135), silver, detail=1, kind="metal"), tube([(0, .13, .135), (0, .215, .11)], [.024, .001], SILVER, 4, "metal"), tube([(0, -.08, .06), (0, -.24, .02)], [.035, .045], silver, 4, "metal")]; mb = MB()
    for s in (-1, 1):
        A = [V((s*.04, .05, .10)), V((s*.17, .07, .215)), V((s*.30, -.02, .245)), V((s*.24, -.09, .165)), V((s*.17, -.13, .125)), V((s*.05, -.10, .08))]
        for n in (1, -1): mb.face([a+V((0, 0, .004*n)) for a in A], mul(SILVER, 1.2 if n > 0 else .7), (s*-.4, 0, n))
    return put(b+[mb.obj("metal")], at, (0, 0, yaw), k)
def headstone(at, w, h, lean=6, feather_=True):
    O = [(-w/2, 0), (w/2, 0), (w/2, h*.66), (w*.40, h*.86), (w*.2, h*.97), (0, h), (-w*.2, h*.97), (-w*.40, h*.86), (-w/2, h*.66)]
    b = [cprism(O, .10, color=lambda p, n: mul(SLATE_L, 1.15 if n.z > .3 else 1.0 if n.y < -.5 else .8), ch=.012)]
    if feather_: b.append(feather((0, -.056, h*.26), (.15, 0, 1), h*.52, .045, (0, -1, 0), SILVER))
    return put(b, at, (lean, 0, 7))
def lantern_trim(T):
    m = {}; Z = .33; hk = T["Lantern"].matrix_world.translation.copy(); F = T["Pole"].matrix_world.translation.copy()
    # A1: a round silver mirror behind the lantern, on an arm of the pole; it sends the light farther
    c = hk+V((.0, .43, -.36)); f = MB(); N = 16; rg = lambda r, y: [c+V((math.cos(2*math.pi*i/N)*r, y, math.sin(2*math.pi*i/N)*r)) for i in range(N)]; A, B, C_ = rg(.335, -.02), rg(.285, .0), rg(.0, .045)
    for i in range(N): j = (i+1) % N; k = 1.25 if 3 < i < 11 else .95; f.face((B[i], B[j], c+V((0, .035, 0))), [mul("dfe9f6", 1.0*k), mul("dfe9f6", 1.0*k), mul("bfe6f7", .9)], (0, -1, 0))
    b = [f.obj("metal"), torus(.305, .030, c, SILVER, (90, 0, 0), N, 5), cyl(.30, .02, c+V((0, .055, 0)), SILVER_D, sides=N, rot=(90, 0, 0), bevel=0, kind="metal"), tube([c+V((-.05, .06, 0)), F+V((.03, .10, 1.72)), F+V((.01, .02, 1.70))], [.022, .022, .022], iron, 5, "metal")]
    b += [tube([c+hx(.32, a) @ V((1, 0, 0))*V((1, 0, 0))+UP*(.32*math.sin(math.radians(a))), c+V((.42*math.cos(math.radians(a)), 0, .42*math.sin(math.radians(a))))], [.030, .002], SILVER, 4, "metal") for a in (90, 45, 135, 0, 180, 225, 315)]; m["A1_Pole"] = b
    # B1: a dented oil can with a long spout at the edge of the slab
    c = V((.40, -.40, Z-.005)); b = [lathe([(.13, 0), (.14, .02), (.13, .14), (.075, .215), (.05, .23), (.055, .27), (0, .28)], color=lambda p, n: mul("8a6fb8", 1.4 if n.z > .4 else 1.05 if n.x < 0 else .85), sides=10, bevel=0), hoop(.133, .05, .03, 10, 0, "iron", .008), tube([(.10, 0, .06), (.20, 0, .15), (.255, 0, .30)], [.034, .024, .012], silver, 5, "metal"), tube([(-.05, 0, .235), (-.16, 0, .25), (-.19, 0, .15), (-.13, 0, .06)], [.015]*4, silver, 4, "metal"), lathe([(.075, .0), (.06, .004), (0, .006)], (.27, -.02, 0), lambda p, n: mul("bfe6f7", 1.1), 8, bevel=0)]; m["B1"] = put(b, c, (0, 0, -40))
    # A2: pale moths round the lantern
    b = []
    for i, (a, r, z, k) in enumerate(((285, .36, -.52, 1.15), (330, .44, -.16, .9), (255, .44, -.64, .85), (18, .46, -.44, 1.0), (300, .46, -.88, .8))): b += moth(hk+hx(r, a, z), k*1.05, a*2.1+30*i)
    m["A2_Lantern"] = b
    # B2: a long list nailed to the pole, its end curls over the slab
    x0 = F+V((.235, -.05, 1.30)); f = MB(); W = .115; prof = [(0, 0), (-.03, -.18), (-.045, -.40), (-.05, -.62), (-.075, -.80), (-.15, -.88), (-.21, -.83), (-.19, -.77)]; Pq = [x0+V((0, y, z)) for y, z in prof]
    for i, (a, d) in enumerate(zip(Pq, Pq[1:])):
        for s in (1, -1): n = V((0, -1, 0)); f.face([q+n*.003*s for q in (a-V((W, 0, 0)), a+V((W, 0, 0)), d+V((W, 0, 0)), d-V((W, 0, 0)))], mul(PAPER, 1.05 if s > 0 else .75), V((0, -(a.z-d.z), (a.y-d.y) or .0))*s)
    for i in range(7): z = -.10-.085*i; y = float(np.interp(-z, [-q[1] for q in prof[:5]], [q[0] for q in prof[:5]])); l = (.16, .12, .17, .10, .15, .13, .16)[i]; f.face([x0+V((x, y-.008, z+h)) for x, h in ((-.085, 0), (-.085+l, 0), (-.085+l, .022), (-.085, .022))], (COAT_D if i != 2 else "b3323f"), (0, -1, 0))
    m["B2_Pole"] = [spare(f.obj()), ball(.026, x0+V((0, -.012, -.03)), silver, detail=1, kind="metal"), tube([F+V((-.02, .0, 1.20)), F+V((.08, -.02, 1.31)), F+V((.37, -.03, 1.32))], [.030, .022, .014], lit(CROOK, 1.8, .9), 5)]
    # A3: a second, smaller lantern on an arm to the other side. The arm grows out of the pole over his hood
    q = F+V((-.42, -.03, 2.17)); b = [tube([F+V((-.02, .02, 1.93)), F+V((-.16, 0, 2.12)), F+V((-.32, -.02, 2.24)), F+V((-.45, -.03, 2.20)), F+V((-.49, -.03, 2.10))], [.036, .032, .028, .022, .010], lit(CROOK, 1.8, .9), 6)]+put([lantern(1.65, "frost", SILVER)], q); m["A3_Pole"] = b
    # B3: a stool with a teapot and a cup: he expects a quiet night
    c = V((-.35, -.47, Z-.005)); b = [lathe([(.15, .20), (.16, .215), (.155, .245), (0, .25)], color=lit(CROOK_L, 1.3, .9), sides=10, bevel=0)]+[tube([hx(.10, a, .21), hx(.15, a, 0)], [.024, .020], lit(CROOK, 1.5, .9), 5) for a in (30, 150, 270)]
    pot = [ball(.080, (0, 0, .075), lambda p, n: mul("f1eadb", 1.05 if n.z > 0 else .8), (1, 1, .85), 1), lathe([(.04, .135), (.02, .15), (.022, .17), (0, .18)], color=COAT_L, sides=6, bevel=0), tube([(.06, 0, .06), (.12, 0, .09), (.145, 0, .14)], [.022, .016, .011], "f1eadb", 5), tube([(-.06, 0, .11), (-.12, 0, .10), (-.12, 0, .05), (-.065, 0, .04)], [.011]*4, COAT_L, 4)]
    b += put(pot, (.02, .03, .25), (0, 0, 20))+put([lathe([(.028, 0), (.045, .05), (.036, .046), (0, .040)], color="f1eadb", sides=7, bevel=0)], (-.075, -.08, .25))+[tube([(-.075, -.08, .31), (-.055, -.08, .37), (-.09, -.08, .43), (-.07, -.08, .49)], [.012, .016, .012, .001], "dfe8f4", 4)]
    m["B3"] = put(b, c, (0, 0, 0), .9); return m
def moth(at, k, yaw):
    mb = MB()
    for s in (-1, 1):
        for A in ([(0, .02), (.07, .075), (.085, .02), (.0, -.01)], [(0, 0), (.06, -.005), (.045, -.06), (0, -.025)]):
            for n in (1, -1): mb.face([V((s*x, y, x*.55+.002*n)) for x, y in A], mul("dfeaf6", 1.1 if n > 0 else .85), (0, 0, n))
    return put([mb.obj("glow_white"), tube([(0, -.035, 0), (0, .035, 0)], [.012, .010], SILVER_D, 4)], at, (20, 0, yaw), k)
# ================================================================ Burial Cart
CART = -30          # everything below is made with the poles along +X and then turned: they point to its second hexagon
def slant(L, a=CART): return put(L, rot=(0, 0, a))
def wheel(r, w=.085, n=8):
    """A tall spoked wheel standing in the XZ plane, its hub at the origin: dark wood, a silver tyre."""
    N = 16; b = [torus(r-.055, .046, color=CROOK_L, rot=(90, 0, 0), seg=N, sides=4, kind="vc")]; mb = MB(); q = lambda i, k, y: V((k*math.cos(2*math.pi*i/N), y, k*math.sin(2*math.pi*i/N)))
    for i in range(N):
        mb.face((q(i, r, -w/2), q(i+1, r, -w/2), q(i+1, r, w/2), q(i, r, w/2)), mul(SILVER_D, 1.15 if i % 2 else .95), q(i+.5, 1, 0))
        for s in (-1, 1): mb.face((q(i, r, s*w/2), q(i+1, r, s*w/2), q(i+1, r-.045, s*w/2), q(i, r-.045, s*w/2)), mul(SILVER, 1.1 if i % 2 else .9), (0, s, 0))
    b.append(mb.obj("metal"))
    for i in range(n): a = 2*math.pi*(i+.5)/n; d = V((math.cos(a), 0, math.sin(a))); b.append(tube([d*.06, d*(r-.07)], [.034, .026], lit(CROOK_L, 1.25, .9), 4))
    for s in (-1, 1): b.append(aim(lathe([(.105, 0), (.095, .05), (.05, .075), (0, .08)], color=silver, sides=8, bevel=0, kind="metal"), (0, s*.02, 0), (0, s, 0)))
    return b
COFFIN = [(-.62, .165), (-.28, .275), (.62, .145), (.62, -.145), (-.28, -.275), (-.62, -.165)]          # head at -X, where he keeps it
def coffin_part(k0, k1, z0, z1, c, kind="vc", grow_=0.0):
    """A slab of coffin shape from z0 to z1, k0 and k1 = its size below and above."""
    mb = MB(); f = lambda k, z: [V((x*(1+(k-1)*.6), y*k, z)) for x, y in COFFIN]; A, B = f(k0, z0), f(k1, z1)
    for i in range(6): j = (i+1) % 6; n = V((-(COFFIN[j][1]-COFFIN[i][1]), COFFIN[j][0]-COFFIN[i][0], .2)); mb.face((A[i], A[j], B[j], B[i]), mul(c, 1.12 if n.x < 0 else .85), (A[i]+A[j])*.5-UP*z0)
    return mb, B
def coffin(c="8e5c48"):
    """The box, open, lined with violet, a heap of silver in it; and its lid. Foot at z = 0, .25 high. -> (box, lid)"""
    b = []; mb, B = coffin_part(.88, 1.0, 0, .21, c); I = [V((p.x*.90, p.y*.80, .21)) for p in B]; D_ = [V((p.x*.88, p.y*.76, .09)) for p in B]
    for i in range(6): j = (i+1) % 6; mb.face((B[i], B[j], I[j], I[i]), mul(c, 1.5), UP); mb.face((I[i], I[j], D_[j], D_[i]), COAT_L, -(I[i]+I[j])*.5+UP*.4)
    mb.face(D_, COAT, UP); b.append(mb.obj()); R = random.Random(4)
    for i in range(13): x = R.uniform(-.42, .42); y = R.uniform(-.13, .13)*(1.2 if x < 0 else .8); b.append(coin(V((x, y, .12+R.uniform(0, .07)*(1-abs(x)))), (R.uniform(-.5, .5), R.uniform(-.5, .5), 1), .062))
    l = []; mb, B = coffin_part(1.07, 1.07, 0, .045, c); mb2, B2 = coffin_part(1.0, .84, .045, .095, c); mb.face(B, mul(c, 1.35), UP); mb.face([V((p.x, p.y, 0)) for p in B], mul(c, .6), -UP); mb2.face(B2, mul(c, 1.28), UP); l += [mb.obj(), mb2.obj()]; g = MB()
    for i in range(6): p, q = B[i], B[(i+1) % 6]; o = V((q.y-p.y, p.x-q.x, 0)).normalized(); o = o if o.dot((p+q)*.5) > 0 else -o; g.face((p+o*.006+UP*.004, q+o*.006+UP*.004, q-o*.034+UP*.004, p-o*.034+UP*.004), SILVER, UP); g.face((p+o*.006+UP*.004, q+o*.006+UP*.004, q+o*.006-UP*.025, p+o*.006-UP*.025), SILVER_D, o)
    l += [g.obj("metal"), feather((-.40, 0, .104), (1, 0, 0), .72, .085, UP, SILVER)]+[place(o, (x, 0, .10)) for x in (.40,) for o in (ball(.022, (0, 0, 0), silver, detail=1, kind="metal"),)]
    return b, l
def coin(p, n=UP, r=.06, N=6): return aim(lathe([(r, 0), (r, .018), (0, .018)], color=lambda q, m: mul("e4e9f2", 1.15 if m.z > .5 else .8), sides=N, bevel=0, kind="metal"), p, n)
def burial_cart():
    foot = slate_foot(pave("burial_cart", front=False)); T, TI, TR = 2.0, 2.8, 1.0; idle, fire, roll = {}, {}, {}; w = lambda p: rot(CART, "Z") @ V(p); X, Y = w((1, 0, 0)), w((0, 1, 0)); R_ = .50; AX = V((-.80, 0, TOP+R_)); g = []
    # ---- what stays behind when it rolls out: two slate chocks
    for y in (-.66, .66): g += [hewn(.17, .20, .13, (-1.19, y, TOP-.01), SLATE_L, (0, 0, 8*y), .06, .8, .02, 5)]
    base = part(slant(g), "Base", (0, 0, 0))
    # ---- the box: flared boards between four posts, silver along the rim
    b = []; X0, X1, Z0, Z1 = -1.46, -.14, .62, .95; W0, W1 = .46, .56; WOOD, WOODL = "6b4c50", "8b6865"
    for s in (-1, 1):
        for k in range(2):
            z0, z1 = Z0+(Z1-Z0)*k/2, Z0+(Z1-Z0)*(k+1)/2-.008; y0, y1 = W0+(W1-W0)*k/2, W0+(W1-W0)*(k+1)/2; mb = MB(); c = tone(WOODL if k else WOOD, .06, .6, rng(k+s+4)); q = lambda x, y, z: V((x, s*y, z)); e = .04
            mb.face((q(X0, y0, z0), q(X1, y0, z0), q(X1, y1, z1), q(X0, y1, z1)), [mul(c, .85), mul(c, .85), mul(c, 1.1), mul(c, 1.1)], (0, s, 0)); mb.face((q(X0, y0-e, z0), q(X1, y0-e, z0), q(X1, y1-e, z1), q(X0, y1-e, z1)), mul(c, .6), (0, -s, .1)); mb.face((q(X0, y1, z1), q(X1, y1, z1), q(X1, y1-e, z1), q(X0, y1-e, z1)), mul(c, 1.4), UP)
            grain(mb, lambda x, y: q(X0+x, (y0+y1)/2+(y1-y0)*(y/(z1-z0))+.004, (z0+z1)/2+y), X1-X0, z1-z0, 2, c, rng(k*3+s)); b.append(mb.obj())
        b.append(rail_((X0-.02, s*(W1-.02), Z1+.005), (X1+.02, s*(W1-.02), Z1+.005), .075, .030, SILVER, "metal"))
    for x, s in ((X0, -1), (X1, 1)):
        c = tone(WOOD, .05, .5, rng(3+s)); mb = MB(); mb.face((V((x, -W0, Z0)), V((x, W0, Z0)), V((x+s*.02, W1, Z1)), V((x+s*.02, -W1, Z1))), [mul(c, .8), mul(c, .8), mul(c, 1.15), mul(c, 1.15)], (s, 0, 0)); mb.face((V((x-s*.04, -W0, Z0)), V((x-s*.04, W0, Z0)), V((x-s*.02, W1, Z1)), V((x-s*.02, -W1, Z1))), mul(c, .6), (-s, 0, 0)); b += [mb.obj(), rail_((x, -W1, Z1+.005), (x, W1, Z1+.005), .075, .030, SILVER, "metal")]
        for y in (-1, 1): b += [beam((x, y*(W0-.01), Z0-.07), (x+s*.02, y*(W1-.01), Z1+.10), .095, None, CROOK, (1, 0, 0), 0, False, x+y), lathe([(.050, 0), (.060, .025), (.035, .05), (.045, .08), (0, .125)], (x+s*.02, y*(W1-.01), Z1+.095), silver, 6, bevel=0, kind="metal")]
    mb = MB(); mb.face((V((X0, -W0, Z0)), V((X1, -W0, Z0)), V((X1, W0, Z0)), V((X0, W0, Z0))), mul(WOOD, .7), UP); mb.face((V((X0, -W0, Z0-.04)), V((X1, -W0, Z0-.04)), V((X1, W0, Z0-.04)), V((X0, W0, Z0-.04))), mul(WOOD, .4), -UP); b.append(mb.obj())
    b += [rail_((AX.x, -.70, AX.z), (AX.x, .70, AX.z), .085, .085, "iron", "metal"), beam((AX.x, -.44, AX.z+.02), (AX.x, .44, AX.z+.02), .13, .12, CROOK_D, cuts=0, rings=False)]
    # ---- the two long poles, a bar across their ends that he pushes
    for s in (-1, 1): b += [tube([(X0+.1, s*.38, Z0-.05), (X1, s*.39, Z0-.03), (.40, s*.39, .665), (1.0, s*.385, .655), (1.42, s*.37, .72)], [.046, .050, .045, .042, .040], lit(CROOK_L, 1.35, .8), 6), tube([(1.40, s*.371, .717), (1.50, s*.366, .738)], [.054, .054], silver, 6, "metal")]
    b += [tube([(1.30, -.40, .70), (1.30, .40, .70)], [.034, .034], lit(CROOK_L, 1.35, .85), 6)]+[lash((1.30, s*.374, .70), (1, 0, .1), .048, 2, .022, 7) for s in (-1, 1)]
    cof, lid = coffin(); CZ = Z0+.115; CX = -.80; b += put(cof, (CX, 0, CZ))+[cbox((.10, .80, .115), (CX+x, 0, Z0), CROOK_D, ch=.01) for x in (-.40, .36)]
    # ---- a crooked stick at the back corner, a violet pennant on it
    b += [tube([(X0-.05, .50, Z0), (X0-.09, .50, 1.30), (X0-.04, .50, 1.62), (X0-.08, .50, 1.95)], [.034, .032, .028, .016], lit(CROOK, 1.8, .9), 6)]
    cart = part(slant(b), "Cart", (0, 0, 0), base); hinge = V((CX, .285, CZ+.21)); ld = part(slant(put(lid, (CX, 0, CZ+.212))), "Lid", w(hinge), cart); wh = [part(slant(put(wheel(R_), (AX.x, s*.70, AX.z))), n, w((AX.x, s*.70, AX.z)), cart) for s, n in ((-1, "WheelR"), (1, "WheelL"))]
    pn, k_ = pennant(w((X0-.07, .50, 1.80)), .44, .17, 3, cart, ang=165, c=COAT_L, trim=SILVER); idle.update(k_); roll.update({o: {"rot": [(t*TR/2.4, a) for t, a in ch["rot"]]} for o, ch in k_.items()})
    # ---- three coins that jump out; at rest they lie in the coffin
    cs = [part(slant([coin(V((CX+x, y, CZ+.13)), UP, .095, 8)]), "Coin%d" % (i+1), w((CX+x, y, CZ+.13)), cart) for i, (x, y) in enumerate(((-.25, .0), (.02, -.04), (.25, .03)))]
    # ---- the undertaker between his poles
    K, HX = 1.02, .74; at = w((HX, 0, TOP)); yaw = CART-90; loc_ = lambda p: rot(90, "Z") @ (V(p)-V((HX, 0, TOP)))/K; h1, h2 = V((1.29, -.17, .735)), V((1.29, .17, .735)); P_, J_ = raven(hood=False, hat=True, cape=COAT_L, hands=(loc_(h1), loc_(h2)), poles=((1, -.6, -.6), (-1, -.6, -.6)), grips=((0, 0, 1), (0, 0, 1)), legs=False, look=(0, 11)); O, Q = stand_him(P_, J_, at, yaw, K, cart)
    # ---- fire: he throws himself into the bar, the cart jerks forward, the lid flies up (.70), silver jumps, the lid claps shut (1.25), he lets it roll back
    go = lambda t: .20*ease(.10, .55, t)*(1-ease(1.30, 1.95, t))-.03*math.sin(math.pi*ease(0, .12, t))*(t < .12); D = lambda a: about(Y, a); deg = lambda s: math.degrees(s/R_)
    fire.update(act(cart, T, None, lambda t: X*go(t)+UP*.030*math.exp(-max(0, t-.55)*9)*abs(math.sin(max(0, t-.55)*22))*(t > .55)))
    for o in wh: fire.update(act(o, T, lambda t: D(deg(go(t))))); roll.update(act(o, TR, lambda t: D(90*t/TR), step=1))
    lean = lambda t: 13*ease(0, .22, t)*(1-ease(.50, .72, t))-7*ease(.50, .72, t)*(1-ease(1.0, 1.3, t))
    for n, o in O.items():
        if n == "Raven": fire.update(act(o, T, lambda t: D(lean(t))))
        elif n == "Skull": fire.update(act(o, T, lambda t: (D(-.6*lean(t)) @ rot(-42*ease(.62, .80, t)*(1-ease(1.35, 1.65, t)), "Z"))))          # he looks round when it chinks
        elif n in ("ArmL", "ArmR"): fire.update(act(o, T, lambda t: D(-1.0*lean(t)))); roll.update(act(o, TR, lambda t: D(3*math.sin(4*math.pi*t/TR))))
        else: s = 1 if n == "LegL" else -1; fire.update(act(o, T, lambda t, s=s: D(s*26*math.sin(math.pi*2*min(1, max(0, (t-.05)/.5)))-s*18*math.sin(math.pi*2*min(1, max(0, (t-1.3)/.62)))-lean(t)))); roll.update(act(o, TR, lambda t, s=s: D(s*28*math.sin(2*math.pi*t/TR))))
    roll.update(act(O["Raven"], TR, lambda t: D(6+2*math.sin(4*math.pi*t/TR)), lambda t: (0, 0, .020*abs(math.sin(2*math.pi*t/TR))))); roll.update(act(ld, TR, lambda t: about(X, -3*max(0, math.sin(4*math.pi*t/TR)))))
    flip = lambda t: (74*ease(.58, .74, t)+7*math.sin((t-.74)*20)*math.exp(-(t-.74)*7)*(t > .74))*(1-ease(1.05, 1.24, t)**1.6)+(9*math.sin(math.pi*(t-1.24)/.14) if 1.24 < t < 1.38 else 0); fire.update(act(ld, T, lambda t: about(X, -flip(t)), step=1))
    for i, o in enumerate(cs):
        t0 = .62+.07*i; H = (.95, 1.15, .85)[i]; fl = .62; u = lambda t, t0=t0: max(0, min(1, (t-t0)/fl)); fire.update(act(o, T, lambda t, u=u, i=i: about(X if i % 2 else Y, 360*2*u(t)), lambda t, u=u, H=H, i=i: UP*H*4*u(t)*(1-u(t))+Y*(-.05)*math.sin(math.pi*u(t)), step=1))
    br = lambda t: math.sin(2*math.pi*t/TI); idle.update(act(O["Raven"], TI, lambda t: D(1.5-1.5*math.cos(2*math.pi*t/TI)), step=6)); idle.update(act(O["Skull"], TI, lambda t: (0, 0, 16*ease(.4, .8, t)*(1-ease(1.5, 1.9, t))), step=3)); idle.update(act(ld, TI, lambda t: about(X, -3.5*math.sin(math.pi*max(0, min(1, (t-2.0)/.35)))-2*math.sin(math.pi*max(0, min(1, (t-2.35)/.2)))), step=2))
    empty("Muzzle", w((CX, 0, CZ+.60)), base)
    # ---- level 2: a lantern on a hook at the front corner, silver bands round the box, a black cloth with a silver hem over the back
    L = []; q = V((X1+.02, -W1+.01, Z1+.10)); L += [tube([q, q+V((.02, -.02, .42)), q+V((.09, -.03, .56)), q+V((.19, -.04, .55)), q+V((.22, -.04, .47))], [.026, .022, .020, .016, .008], iron, 5, "metal")]+put([lantern(1.7, "frost", SILVER)], q+V((.215, -.04, .48)))
    for x in (-1.14, -.46):
        for s in (-1, 1): L.append(prism_([(x-.04, s*(W0+.008), Z0-.02), (x+.04, s*(W0+.008), Z0-.02), (x+.04, s*(W1+.012), Z1+.025), (x-.04, s*(W1+.012), Z1+.025)], SILVER, (0, s, .3)))
    L += put([cloth(.50, .34, COAT_L, SILVER, .10, seed=3, emblem=False, rod=False)], (X0-.035, .06, Z1-.0), (0, 0, 90))+[feather((X0-.10, .06, Z1-.27), (0, 0, 1), .21, .05, (-1, 0, 0), SILVER)]
    lv = part(slant(L), "Lv2", (0, 0, 0), cart)
    # ---- level 3: a hearse: a tall black plume on each of the four posts, an iron arch over the back with a silver crow on it. Nothing stands over the coffin, for its lid opens
    L = []; arc = [V((X0-.02, W1*.92*math.cos(a), Z1+.06+.60*math.sin(a)**.8)) for a in np.linspace(0, math.pi, 9)]; L += [tube(arc, [.036]*9, iron, 5, "metal"), tube([a+V((0, 0, .036)) for a in arc[1:-1]], [.016]*7, SILVER, 4, "metal")]+crow(arc[4]+UP*.03, 1.15, -90)
    for x, s in ((X0, -1), (X1, 1)): L += [o for y in (-1, 1) for o in plume((x+s*.02, y*(W1-.01), Z1+.17), 1.05, 45+20*y*s)]
    part(slant(L), "Lv3", (0, 0, 0), lv); done("burial_cart", T, TI, idle, fire, dict(roll=(TR, roll)))
def rail_(p, q, w=.05, h=.045, c=CROOK, kind="vc"):
    p, q = V(p), V(q); z = (q-p).normalized(); x = z.cross(UP if abs(z.z) < .95 else V((0, 1, 0))).normalized(); y = x.cross(z); mb = MB(); F = lambda e, i: e+x*(w/2*(1 if i in (0, 1) else -1))+y*(h/2*(1 if i in (1, 2) else -1))
    for i in range(4): j = (i+1) % 4; n = (F(p, i)+F(p, j))/2-p; mb.face((F(p, i), F(p, j), F(q, j), F(q, i)), mul(c, 1.3 if n.normalized().z > .5 else .7 if n.normalized().z < -.5 else 1.0 if n.x+n.y < 0 else .85), n)
    for e, s in ((p, -1), (q, 1)): mb.face([F(e, i) for i in range(4)], mul(c, 1.15), z*s)
    return mb.obj(kind)
def prism_(P, c, n): mb = MB(); mb.face([V(p) for p in P], c, n); return mb.obj("metal")
def plume(at, k=1.0, spin=0):
    """A black ostrich plume in a silver cup, .75 tall: four feathers round a taller fifth, straight up, only their tips nod, a silver edge on each so that it reads from afar."""
    at = V(at); b = [lathe([(.03*k, 0), (.062*k, .05*k), (.050*k, .075*k), (0, .06*k)], at, silver, 6, bevel=0, kind="metal")]; f = MB(); p = at+UP*.05*k
    for i in range(5):
        o = hx(1, 90*i+spin) if i < 4 else hx(1, spin+40); C = ((0, 0, .016), (.20, .025, .058), (.40, .085, .078), (.48, .165, .060), (.38, .265, 0)) if i < 4 else ((0, 0, .02), (.34, 0, .062), (.58, .015, .076), (.74, .080, .052), (.70, .185, 0)); s = o.cross(UP).normalized(); A = [p+(UP*u+o*v)*k for u, v, _ in C]
        for (a, c), (_, _, wa), (_, _, wc) in zip(zip(A, A[1:]), C, C[1:]):
            n = s.cross((c-a).normalized())
            for g in (1, -1):
                q = lambda e, w_, y: e+s*g*w_*y*k; z = 1.45 if g > 0 else 1.0
                f.face([a, q(a, wa, .78), q(c, wc, .78), c] if wc else [a, q(a, wa, .78), c], mul("40425f", z), n); f.face([q(a, wa, .78), q(a, wa, 1), q(c, wc, 1), q(c, wc, .78)] if wc else [q(a, wa, .78), q(a, wa, 1), c], mul(SILVER, 1.1 if g > 0 else .9), n)
                f.face([a, q(a, wa, 1), q(c, wc, 1), c] if wc else [a, q(a, wa, 1), c], mul("5c5f82", 1.1 if g > 0 else .75), -n)
    return b+[spare(f.obj())]
def cart_trim(T):
    m = {}; Z1 = .95; X0, X1, CX = -1.46, -.14, -.80; CZ = .735; W1 = .56
    # A1: two long shovels in rings at the back, their blades above his boxes
    b = []
    for y, z, l in ((.17, 1.30, -6), (-.15, 1.14, 5)): o = [tube([(0, 0, -.98), (0, 0, 0)], [.024, .024], lit(CROOK_L, 1.4, .9), 6), cprism([(-.11, -.02), (.11, -.02), (.125, .16), (.075, .29), (0, .34), (-.075, .29), (-.125, .16)], .022, color=silver, kind="metal"), tube([(0, 0, -.10), (0, 0, .06)], [.034, .026], silver, 6, "metal"), rail_((0, -.09, -.98), (0, .09, -.98), .04, .04, CROOK_L)]; b += put(o, (X0-.135, y, z), (l, 0, 90))
    b += [rail_((X0-.10, -.26, .90), (X0-.10, .28, .90), .13, .035, "iron", "metal")]; m["A1_Cart"] = slant(b)
    # B1: a tin box with a slot on the front rim, a coin halfway in
    b = [cbox((.27, .20, .19), (0, 0, 0), silver, ch=.014, kind="metal"), cbox((.29, .22, .035), (0, 0, .185), silver, ch=.010, kind="metal"), cbox((.13, .026, .006), (0, 0, .218), "17141f", ch=.001), place(cyl(.072, .018, (0, 0, -.009), "e4e9f2", sides=10, bevel=0, kind="metal"), (0, 0, .235), (90, 0, 0)), cbox((.29, .035, .10), (0, -.10, .03), COAT_L, ch=.006)]; m["B1_Cart"] = slant(put(b, (-.33, -.485, Z1+.02), (0, 0, 0)))
    # A2: two giant boots tied together by their laces, over the back corner
    b = []
    for x, y, dz, a in ((X0-.17, -.40, .0, 14), (X0-.02, -.68, -.05, 40)):
        o = [lathe([(.10, .10), (.095, .20), (.115, .34), (.125, .36), (.125, .40), (.10, .40), (0, .36)], (0, 0, 0), lit("7d5a3e", 1.5, .85), 8, bevel=0), ball(.115, (.10, 0, .08), lit("7d5a3e", 1.5, .85), (1.35, .92, .75), 1), cbox((.36, .20, .045), (.06, 0, -.015), "3a2a22", ch=.012), cbox((.08, .06, .02), (.17, -.02, .155), COAT_L, (0, 22, 0), .004)]; b += put(o, (x, y, .58+dz), (0, 0, 180+a), 1.0)+[tube([(x, y, .95+dz), ((x+X0)/2-.02, (y-W1)/2-.02, 1.06), (X0, -.54, 1.03)], [.016]*3, PAPER, 4)]
    m["A2_Cart"] = slant(b)
    # B2: used planks tied across the poles
    b = [place(plank(1.02-.05*(i % 3), .13, .045, ("a88468", "8f6d5b", "b8957a", "9a7664", "b08c70")[i], 1, 1, i), (-.015+.135*(i % 3)+(.06 if i > 2 else 0), .02*(i % 2), .70+.046*(i//3)), (0, 0, 90+(-1)**i*2)) for i in range(5)]+[tube([(-.10, y, .70), (-.09, y, .752), (.0, y, .803), (.24, y, .803), (.33, y, .752), (.34, y, .69)], [.015]*6, ROPE[0], 4) for y in (-.27, .27)]
    m["B2_Cart"] = slant(b)
    # A3: a small coffin tied on the lid of the large one; it rides up with it
    c1, l1 = coffin("6f5a86"); L = put(c1[:1]+put(l1, (0, 0, .212)), (CX-.02, 0, CZ+.31), (0, 0, 0), (.66, .72, .72)); [bpy.data.objects.remove(o) for o in c1[1:]]
    L += [tube([(CX+x, y0*w_, z) for y0, z in ((-1.02, CZ+.27), (-.72, CZ+.44), (-.60, CZ+.545), (.60, CZ+.545), (.72, CZ+.44), (1.02, CZ+.27))], [.016]*6, ROPE[0], 4) for x, w_ in ((-.24, .26), (.16, .215))]; m["A3_Lid"] = slant(L)
    # B3: two small ravens on the rim, weeping for money
    b = []
    for x, y, a in ((-1.18, -.44, 165), (-.62, .47, 10)): b += put(mourner(), (x, y, Z1+.015), (0, 0, a), 1.25)
    m["B3_Cart"] = slant(b); return m
def mourner():
    """A small raven in a violet veil, a handkerchief at its beak, .42 tall."""
    b = [lathe([(.115, 0), (.120, .05), (.095, .16), (.05, .23)], color=lit(FEATHER, 2.0, 1.1), sides=8, bevel=0), ball(.080, (0, .015, .285), lit(FEATHER, 2.0, 1.1), detail=1), tube([(0, .07, .28), (0, .15, .26), (0, .20, .22)], [.042, .028, .003], mul(BEAK, 1.1), 5), feather((0, -.08, .08), (0, -1, -.2), .20, .05)]
    b += [lathe([(.150, .15), (.115, .24), (.098, .33), (.05, .385), (0, .40)], (0, -.022, 0), lit(COAT_L, 1.4, .9), 8, bevel=0)]+[ball(.024, (s*.052, .080, .305), "fff6dc", detail=1) for s in (-1, 1)]
    return b+[tube([(-.09, .05, .17), (-.03, .15, .20)], [.032, .026], lit(FEATHER, 2.0, 1.1), 5), cbox((.10, .03, .11), (-.005, .185, .14), "f4f1ea", (12, 0, 14), .012)]
# ================================================================ Coffin Nailer
ROW = 60          # made with the front along +Y, then turned: it looks away from its second hexagon (north-west)
def turned(L): return put(L, rot=(0, 0, ROW))
IRONN = "a3adc4"
def big_nail(tip=2.80, y1=2.05, r=.118, c=IRONN):
    """A square hand-forged nail along +Y, the back of its head at the origin."""
    mb = MB(); S = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; G = [(.07, r*.80), (y1*.5, r*.72), (y1, r*.62)]; q = lambda i, y, k: V((S[i % 4][0]*k, y, S[i % 4][1]*k))
    for (a, u), (b, v) in zip(G, G[1:]):
        for i in range(4): n = q(i, 0, 1)+q(i+1, 0, 1); mb.face((q(i, a, u), q(i+1, a, u), q(i+1, b, v), q(i, b, v)), mul(c, 1.55 if n.z > .5 else .6 if n.z < -.5 else 1.15 if n.x < 0 else .9), n)
    for i in range(4): n = q(i, 0, 1)+q(i+1, 0, 1); mb.face((q(i, y1, G[-1][1]), q(i+1, y1, G[-1][1]), V((0, tip, 0))), [mul(c, 1.3), mul(c, 1.3), SILVER] if n.z > -.5 else mul(c, .6), n)
    H = [(-.012, .10), (.0, .15), (.035, .235), (.085, .225), (.105, .10)]; N = 8; g = [[V((math.cos(2*math.pi*(i+.5)/N)*k, y, math.sin(2*math.pi*(i+.5)/N)*k)) for i in range(N)] for y, k in H]
    for a, b in zip(g, g[1:]):
        for i in range(N): j = (i+1) % N; m = (a[i]+a[j]+b[i]+b[j])/4; n = V((m.x, 0, m.z)).normalized()+V((0, (b[0].y-a[0].y) and (abs(a[0].x)-abs(b[0].x))*9, 0)); mb.face((a[i], a[j], b[j], b[i]), mul(SILVER_D, 1.45 if m.z > .06 else .75 if m.z < -.06 else 1.0), n)
    mb.face(g[0], SILVER, (0, -1, 0)); return [mb.obj("metal")]
BED = [(.29, -2.12), (.43, -1.02), (.24, 2.30), (-.24, 2.30), (-.43, -1.02), (-.29, -2.12)]          # the coffin of a very tall customer, seen from above
PY, PZ, HL, CZN, A0 = -1.22, 2.08, 1.28, .80, -76          # the hammer's axle, its length, the height of the nail, how far it is drawn back
def coffin_nailer():
    foot = slate_foot(pave("coffin_nailer")); T, TI = 1.8, 2.8; idle, fire = {}, {}; w = lambda p: rot(ROW, "Z") @ V(p); X, Y = w((1, 0, 0)), w((0, 1, 0)); b = []; WD = "8e5c48"
    # ---- the bed: one very long coffin on slate blocks, silver along its lid
    for y, x in ((-1.72, .98), (-.02, 1.02), (1.72, .84)): b.append(hewn(x, .36, .17, (0, y, TOP-.02), SLATE_L, rough=.05, ch=.025, seed=int(y*10)+30))
    f = lambda k, z: [V((x*k, y*(1+(k-1)*.12), z)) for x, y in BED]; mb, g = MB(), MB(); A, B, C, D_, E = f(.86, .26), f(1.0, .47), f(1.09, .47), f(1.09, .53), f(.86, .57)
    for i in range(6):
        j = (i+1) % 6; n = V((A[j].y-A[i].y, A[i].x-A[j].x, 0)); n = n if n.dot(A[i]+A[j]) > 0 else -n; k = 1.1 if n.x < 0 else .82
        mb.face((A[i], A[j], B[j], B[i]), [mul(WD, k*.8), mul(WD, k*.8), mul(WD, k*1.1), mul(WD, k*1.1)], n); mb.face((B[i], B[j], C[j], C[i]), mul(WD, .5), -UP); g.face((C[i], C[j], D_[j], D_[i]), mul(SILVER_D, k*1.1), n); I = [D_[q]*.93+E[q]*.07 for q in (i, j)]; g.face((D_[i], D_[j], I[1], I[0]), SILVER, UP); mb.face((I[0], I[1], E[j], E[i]), mul(WD, 1.18), n*.2+UP)
    mb.face(E, mul(WD, 1.32), UP); mb.face(A, "1d1626", -UP); b += [mb.obj(), g.obj("metal")]
    # ---- the rail: two timbers on sleepers, iron at the ends
    for y in (-.62, .30, 1.20, 2.06): b.append(cbox((.50 if y < 2 else .44, .11, .06), (0, y, .555), CROOK_D, ch=.01))
    for s in (-1, 1): b += [beam((s*.165, -.76, .665), (s*.150, 2.26, .665), .085, .13, CROOK_L, cuts=2, rings=True, seed=s+3), strap((s*.150, 2.20, .665), (0, 1, 0), .085, .13, .07, SILVER_D, UP, False), strap((s*.163, -.68, .665), (0, 1, 0), .085, .13, .07, SILVER_D, UP, False)]
    b += [feather((0, -1.42, .578), (0, -1, 0), .56, .09, UP, SILVER)]
    # ---- the gallows of the hammer: two A-frames, an axle, a beam on top
    for s in (-1, 1):
        for q in (-1, 1): b += [beam((s*.66, PY+q*.60, TOP-.02), (s*.50, PY+q*.05, PZ+.12), .135, None, CROOK, (1, 0, 0), 0, False, s+q*2), cbox((.21, .21, .10), (s*.66, PY+q*.60, TOP-.02), iron, ch=.02, kind="metal")]
        b += [beam((s*.605, PY-.42, .92), (s*.605, PY+.42, .92), .085, .10, CROOK_L, cuts=0, rings=False, seed=s), cbox((.13, .24, .20), (s*.515, PY, PZ-.10), iron, ch=.03, kind="metal")]
    b += [beam((-.74, PY, PZ+.18), (.74, PY, PZ+.18), .13, .12, CROOK_L, cuts=1, rings=True, seed=8), tube([(-.62, PY, PZ), (.62, PY, PZ)], [.048, .048], silver, 8, "metal")]
    b += [cbox((.17, .22, .16), (-.70, -.86, TOP-.01), iron, ch=.03, kind="metal")]
    base = strip_down(part(turned(b), "Base", (0, 0, 0)), -.8)
    # ---- the hammer, drawn back
    pv = V((0, PY, PZ)); hd = [beam((0, 0, .20), (0, 0, -HL-.16), .12, .14, CROOK_L, (0, 1, 0), 2, True, 4), cbox((.40, .46, .42), (0, 0, -HL-.21), iron, ch=.05, kind="metal")]+[cbox((.50, .10, .52), (0, s*.235, -HL-.26), silver, ch=.035, kind="metal") for s in (-1, 1)]+[cbox((.20, .22, .05), (0, 0, -HL+.20), silver, ch=.015, kind="metal")]
    G = [(r*math.cos(2*math.pi*(i+q)/12), r*math.sin(2*math.pi*(i+q)/12)) for i in range(12) for q, r in ((0, .15), (.35, .225), (.55, .15))]; hd.append(place(cprism(G, .06, color=lambda p, n: mul(SILVER_D, 1.4 if abs(n.x) > .6 and n.x < 0 else .95), rot=(0, 0, 90), kind="metal"), (-.36, 0, 0)))
    ham = part(turned(put(put(hd, rot=(A0, 0, 0)), pv)), "Hammer", w(pv), base)
    # ---- the nail, and the flash when it is hit
    N0 = V((0, -.90, CZN)); nl = part(turned(put(big_nail(), N0)), "Nail", w(N0), base); r_ = MB()
    for i in range(8):
        a = 45*i+20; d = V((math.cos(math.radians(a)), -.15, math.sin(math.radians(a)))); s = d.cross(V((0, 1, 0))).normalized()*.05; l = .62 if i % 2 else .42
        for e in (s, V((0, .05, 0))): [r_.face((N0+d*.12-e, N0+d*l, N0+d*.12+e), "gold", q*(d.cross(e))) for q in (1, -1)]
    spark = part(turned([r_.obj("glow_white")]), "Spark", w(N0), base)
    # ---- the carpenter: spectacles, an apron, three nails in his beak, a hand on the lever
    LV = V((-.70, -.86, TOP+.12)); KN = LV+V((-.01, .16, .60)); lev = part(turned([tube([LV, LV+(KN-LV)*.95], [.030, .024], iron, 6, "metal"), ball(.055, KN, SILVER, detail=1, kind="metal")]), "Lever", w(LV), base)
    K, H0, ya = .98, V((-.73, -.20, TOP)), -172; loc_ = lambda p: rot(-ya, "Z") @ (V(p)-H0)/K; P_, J_ = raven(hood=False, cape=COAT_L, apron="8f6d5b", hands=(loc_(KN+V((0, .02, .03))), (-.27, .10, .50)), poles=((1, -.5, -.4), (-1, -.5, -.3)), grips=((0, 0, 1), None), look=(-8, 5), specs=True)
    P_["Skull"] += [tube([V((.02*i, .355, .885))+V((.075*i, .02, -.02)), V((.02*i, .355, .885))+V((.24*i+.05, .13, -.05+.03*i))], [.013, .010], SILVER, 4, "metal") for i in (-1, 0, 1)]
    O, Q = stand_him(P_, J_, w(H0), ROW+ya, K, base)
    # ---- fire: lever (.05), the hammer comes down and strikes (.37), the nail is gone, it bounces, is wound back in four clicks; the next nail comes up out of the bed
    def th(t):
        if t < .06: return A0-3*math.sin(math.pi*t/.12)
        if t < .37: return A0-3+(3-A0)*((t-.06)/.31)**2.1
        if t < .95: return (13*math.sin(math.pi*(t-.37)/.20) if t < .57 else -15*math.sin(math.pi*(t-.57)/.24)*(t < .81))
        c = sum(ease(.95+.17*i, 1.05+.17*i, t) for i in range(4))/4; return A0*c
    fire.update(act(ham, T, lambda t: about(X, th(t)-A0), step=1)); idle.update(act(ham, TI, lambda t: about(X, 1.2*math.sin(2*math.pi*t/TI)), step=6))
    gone = lambda t: .001 if .455 < t < 1.16 else 1; fire.update(act(nl, T, None, lambda t: Y*3.0*((t-.37)/.07 if .37 < t < .46 else 0)+UP*(-.27*(1-ease(1.16, 1.36, t))+.05*math.sin(math.pi*ease(1.32, 1.50, t)) if t > 1.0 else 0), gone, step=1))
    fire.update(act(spark, T, None, None, lambda t: max(.001, ease(.35, .40, t)*1.2*(1-ease(.42, .56, t))), step=1)); idle.update(act(spark, TI, None, None, lambda t: tiny(t, TI), step=21))
    pull = lambda t: 34*ease(0, .07, t)*(1-ease(1.45, 1.70, t)); fire.update(act(lev, T, lambda t: about(X, pull(t)))); KW = w(KN); LW = w(LV); fire.update(act(O["ArmR"], T, lambda t: reach(Q["ArmR"], KW, LW+about(X, pull(t)) @ (KW-LW))))
    SD = rot(ROW+ya, "Z") @ V((1, 0, 0)); duck = lambda t: ease(.26, .37, t)*(1-ease(.62, 1.0, t)); fire.update(act(O["Raven"], T, lambda t: about(SD, -7*ease(0, .08, t)*(1-ease(.2, .37, t))+8*duck(t)), None, lambda t: (1+.04*duck(t), 1+.04*duck(t), 1-.10*duck(t)))); fire.update(act(O["Skull"], T, lambda t: about(SD, -20*duck(t)) @ rot(48*ease(.75, 1.0, t)*(1-ease(1.35, 1.7, t)), "Z")))          # he ducks at the blow, then looks after it
    fire.update(act(O["ArmL"], T, lambda t: about(SD, 60*duck(t)))); br = lambda t: math.sin(2*math.pi*t/TI); idle.update(act(O["Raven"], TI, None, None, lambda t: (1+.006*br(t), 1+.006*br(t), 1+.014*br(t)), step=6)); idle.update(act(O["Skull"], TI, lambda t: (0, 0, 30*ease(.5, .9, t)*(1-ease(1.7, 2.1, t))), step=3))
    empty("Muzzle", w((0, 1.90, CZN)), base); pn, k_ = pennant(w((.72, PY, PZ+.42)), .46, .18, 3, base, ang=20, c=COAT_L, trim=SILVER); idle.update(k_); parent(part(turned([tube([(.72, PY, PZ+.2), (.72, PY, PZ+.56)], [.024, .018], silver, 6, "metal")]), "Staff", w((.72, PY, PZ+.2))), base)
    # ---- level 2: silver bands over the bed, a violet cloth on the near frame, a lantern on its beam, two spare nails on the far side
    L = []
    for y in (-.32, .75, 1.72):
        hw = float(np.interp(y, (-1.02, 2.30), (.43, .24)))
        for s in (-1, 1): L += [cbox((.05, .14, .32), (s*(hw*1.09-.005), y, .245), silver, ch=.012, kind="metal"), cbox((hw*1.09-.215, .14, .03), (s*(hw*1.09+.215)/2, y, .558), silver, ch=.008, kind="metal")]
    L += [tube([(-.655, PY-.30, 1.51), (-.655, PY+.30, 1.51)], [.022, .022], SILVER, 5, "metal"), place(cloth(.44, .52, COAT_L, SILVER, .10, seed=2, emblem=False, rod=False), (-.665, PY, 1.50), (4, 0, 90)), feather((-.73, PY, 1.06), (0, 0, 1), .32, .06, (-1, 0, 0), SILVER)]
    L += [tube([(-.72, PY, PZ+.16), (-.86, PY, PZ+.20), (-.93, PY, PZ+.10)], [.026, .022, .012], iron, 5, "metal")]+put([lantern(1.9, "frost", SILVER)], (-.925, PY, PZ+.10))
    for x, z, y in ((.52, .25, -.62), (.62, .20, -.35)): L += put(big_nail(1.55, 1.15, .085), (x, y, z), (0, 0, -3))
    lv = part(turned(L), "Lv2", (0, 0, 0), base)
    # ---- level 3: two black wings with silver quills spread from the frames, a silver crow on the beam
    L = [o for s in (-1, 1) for o in wing(s, V((s*.56, PY+.02, PZ+.06)))]+crow(V((0, PY, PZ+.24)), 1.35, 0); part(turned(L), "Lv3", (0, 0, 0), lv)
    done("coffin_nailer", T, TI, idle, fire)
def wing(s, at):
    """A black wing of single feathers with silver edges, spread to the side and lifted, its broad side to the sky and so to the player."""
    b = [ball(.105, at, silver, (.8, .9, 1), 1, kind="metal")]; W = ((0, .05), (.34, .105), (.78, .115), (1.0, .0))
    for i, (a, l, up_) in enumerate(((62, .70, .62), (38, .92, .55), (14, 1.0, .46), (-10, .92, .36), (-34, .72, .26))):
        d = V((s*math.cos(math.radians(a)), math.sin(math.radians(a)), up_)).normalized(); u = d.cross(UP).normalized()*s; n = u.cross(d); n = n if n.z > 0 else -n; mb = MB(); p = at+UP*(.03-.022*i)
        for (t0, w0), (t1, w1) in zip(W, W[1:]):
            q = lambda t, k: p+d*l*t+u*k-UP*.12*t*t+n*(.018-abs(k)*.2)
            for e in (1, -1): mb.face([q(t0, 0), q(t0, w0*.76*e), q(t1, w1*.76*e), q(t1, 0)], mul("4a4c6e", 1.45 if e > 0 else .95), n); mb.face([q(t0, w0*.76*e), q(t0, w0*e), q(t1, w1*e), q(t1, w1*.76*e)], mul(SILVER, 1.1 if e > 0 else .85), n)
        mb.face([p+d*l*t+u*w_*e-UP*.12*t*t-n*.006 for e, L_ in ((1, W), (-1, W[:0:-1])) for t, w_ in L_], mul("2c2d40", .9), -n); b.append(mb.obj())
    return b
def nailer_trim(T):
    m = {}; pv = V((0, PY, PZ)); swung = lambda L: turned(put(put(L, rot=(A0, 0, 0)), pv))
    # A1: iron weights on both sides of the hammer head
    L = []
    for s in (-1, 1): L += [aim(lathe([(.21, 0), (.235, .025), (.235, .10), (.20, .13), (0, .13)], color=iron, sides=10, bevel=0, kind="metal"), (s*.20, 0, -HL), (s, 0, 0)), aim(lathe([(.075, 0), (.06, .05), (0, .06)], color=silver, sides=6, bevel=0, kind="metal"), (s*.325, 0, -HL), (s, 0, 0))]
    L += [place(cbox((.30, .30, .12), (0, 0, 0), iron, ch=.03, kind="metal"), (0, 0, -HL-.36))]; m["A1_Hammer"] = swung(L)
    # B1: a grease pot with a brush, and grease that shines on both timbers
    L = put([lathe([(.13, 0), (.165, .06), (.155, .16), (.125, .20), (.145, .225), (.12, .23), (.10, .20)], color=lambda p, n: mul("7d5a86", 1.4 if n.z > .4 else 1.0), sides=10, bevel=0), lathe([(.115, .20), (0, .215)], color="f3dc8a", sides=10, bevel=0, kind="metal"), tube([(.02, 0, .19), (-.13, .05, .52)], [.022, .018], lit(CROOK_L), 5), tube([(.03, -.01, .17), (.0, 0, .26)], [.045, .035], "f3dc8a", 6)], (-.56, 1.62, TOP), k=1.15)
    for s in (-1, 1): L += [cbox((.070, .62, .016), (s*.160, y, .728), "f7e39a", ch=.006, kind="metal") for y in (-.05, .78, 1.62)]
    m["B1"] = turned(L)
    # A2: a longer nail, three silver rings
    N0 = V((0, -.90, CZN)); L = big_nail(3.34, 2.45, .128, "aab4ca")+[place(torus(.135-.010*i, .028, color=SILVER, seg=8, sides=4), (0, .55+.62*i, 0), (90, 0, 0)) for i in range(3)]; m["A2_Nail"] = turned(put(L, N0))
    # B2: a big crowbar leaning on the near frame
    P = [(-.98, -1.66, TOP), (-.94, -1.65, TOP+.07), (-.82, -1.58, .72), (-.68, -1.50, 1.30), (-.665, -1.49, 1.42), (-.70, -1.55, 1.52), (-.76, -1.63, 1.50)]; m["B2"] = turned([tube(P, [.034, .044, .046, .046, .046, .042, .018], lambda p, n: mul("747b92", 1.5 if n.z > .1 else .9), 6), tube([V(P[2]).lerp(V(P[3]), .05), V(P[2]).lerp(V(P[3]), .75)], [.058, .056], lit("8a5a3c", 1.4, .85), 6), tube([P[1], V(P[1]).lerp(V(P[2]), .16)], [.050, .050], SILVER, 6, "metal"), tube([P[4], P[5], P[6]], [.050, .047, .020], SILVER, 6, "metal")])
    # A3: an open crate full of nails on the front hexagon
    L = []; R = random.Random(3)
    for s in (-1, 1): L += [cbox((.50, .04, .24), (0, s*.17, 0), CROOK_L, ch=.008), cbox((.04, .34, .24), (s*.235, 0, 0), CROOK_L, ch=.008), cbox((.52, .05, .05), (0, s*.175, .10), "iron", ch=.006, kind="metal")]
    L.append(cbox((.44, .30, .12), (0, 0, .02), "2c2744", ch=.0)); 
    for i in range(11): p = V((R.uniform(-.17, .17), R.uniform(-.10, .10), .12)); d = V((R.uniform(-.35, .35), R.uniform(-.35, .35), 1)).normalized(); L += [tube([p, p+d*R.uniform(.20, .32)], [.018, .022], IRONN, 4, "metal")]; e = V(p+d*.27); L.append(aim(lathe([(.045, 0), (.045, .02), (0, .035)], color=silver, sides=5, bevel=0, kind="metal"), e, d))
    m["A3"] = turned(put(L, (.58, 1.68, TOP), (0, 0, 98)))
    # B3: a tall open coffin that stands ready on the front hexagon, lined with violet
    c, l = coffin("8e5c48"); [bpy.data.objects.remove(o) for o in l+c[1:]]; L = put(c[:1], k=(1.05, 1.05, 1.15)); L = put(L, rot=(0, 90, 0)); L = put(L, (0, 0, .655))          # it stands on its foot, open to +X
    L += [cbox((.36, .46, .05), (.10, 0, -.02), SLATE_L, ch=.015)]; m["B3"] = turned(put(L, (.60, 1.66, TOP+.02), (0, -7, 208))); return m
def proj_coffin_nail():
    """The nail in flight, along +Y like proj_spear, a pale streak behind it."""
    P = put(big_nail(1.10, .72, .10, "aab4ca"), (0, -.45, 0)); f = MB()
    for a in (0, 90, 180, 270): d = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); s = d.cross(V((0, 1, 0)))*.035; [f.face((d*.16-s+V((0, -.42, 0)), d*.16+s+V((0, -.42, 0)), d*.05+V((0, -1.05, 0))), "gold", d*q) for q in (1, -1)]
    join(P+[f.obj("glow_frost")], "Nail"); shade_scene(ao=.2, ground=False); export("towers", "proj_coffin_nail")
def proj_coffin_nail_stuck():
    """What stays in the enemy: the head of the nail on a short stump along +Y, three dark cracks round it."""
    P = big_nail(.30, .20, .10, "aab4ca"); f = MB(); c = V((0, .16, 0))
    for i in range(5): a = math.radians(72*i+14); d = V((math.cos(a), 0, math.sin(a))); s = d.cross(V((0, 1, 0)))*.028; k = d.lerp(s.normalized(), .35).normalized(); f.face((c+d*.05-s, c+d*.05+s, c+d*.20+s*.6), "17141f", (0, -1, 0)); f.face((c+d*.18-s*.6, c+d*.18+s*.8, c+d*.18+k*.17), "17141f", (0, -1, 0))
    join(P+[f.obj()], "Nail"); export("towers", "proj_coffin_nail_stuck")
TRIM = dict(grave_lantern=lantern_trim, burial_cart=cart_trim, coffin_nailer=nailer_trim)
ALL = dict(grave_lantern=grave_lantern, burial_cart=burial_cart, coffin_nailer=coffin_nailer, proj=lambda: (proj_coffin_nail(), reset(), proj_coffin_nail_stuck()))
if __name__ == "__main__":
    for n in next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(ALL)): RND.seed(7); reset(); ALL[n]()
