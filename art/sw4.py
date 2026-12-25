"""Three towers of the Ravenfolk: Roost Tree (three limbs, each over its own field, ravens in coats on them), Ledger House (a giant open ledger, a raven clerk walks on its page with a quill as tall as he), Grudge Urn (a fat cracked urn that counts).
    python art/build.py sw4.py [--only=roost_tree,ledger_house,grudge_urn,proj_raven,proj_debt]     the towers and what flies
    python art/build.py trim_a.py --only=roost_tree --check    the six upgrade parts (roost_trim, ledger_trim, urn_trim below)
    python art/build.py look.py --out=x "--put=roost_tree@0,0+3^aba" --anim=fire --times=0,.3,.7
A raven perched has his wings on his back; what he flies with is the part "Raven1Wings", as small as nothing while he sits: it beats by its height alone (scale z), one part for both wings.
Colours: slate, black feathers with a blue light on them, silvered dead wood, tarnished silver, violet cloth, pale lanterns."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import TOP, shade_big
from spear import lit, put, rail
import footing, kit, craft, shapes, engines_parts as EP
SLATE, SLATED, SLATEL = "70748a", "4a4d60", "a4a8bd"; FEATHER = "383a52"; SILVER = "b4b9c6"; VIOLET, VIOLETD, LILAC = "7350a6", "46306e", "c3b8e0"; BARK, BARKL, BARKD = "8d8699", "cfc9d6", "544d63"; WOOD, WOODD, WOODL = "6a5563", "47394a", "9b8290"; PAGE, PAGED = "eee4ca", "cdbf9c"; INK = "2c2940"; HORN = "b9b3b8"
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
R3 = lambda a, x: Matrix.Rotation(math.radians(a), 3, x)
plume = lambda p, n: mul(FEATHER, 2.0 if n.z > .6 else 1.35 if n.z > .1 else .85)
def rfoot(shape, hide=None, moss="66775a"):
    """The paving of the Humans in the ravens' slate; no blue stones, for these towers look all round."""
    old = dict(kit.PAL); kit.PAL.update(stone="7c8094", marble_shade="8f93a8", marble="a9adbf", stone_dark="5c5f72", moss=moss)
    try: return footing.pave(shape, hide=hide, front=False)
    finally: kit.PAL.clear(); kit.PAL.update(old)
def rag(at, l, h, par, ang, n=3, **k): return pennant(at, l, h, n, par, ang=ang, c=VIOLET, trim=LILAC, **k)          # the flag of the Ravenfolk: violet, a pale hem
def count(L):
    C = {}
    for o in L: k = o.name.split(".")[0]; C[k] = C.get(k, 0)+sum(len(p.vertices)-2 for p in o.data.polygons)
    print("NOTE", sorted(C.items(), key=lambda c: -c[1]))
DRY = "--dry" in sys.argv          # only whether it builds: no shading, nothing written
_kp = kit.pose
def _rest(name=None, t=0.0):
    """What is away while a tower rests (spread wings, the line of ink) is as small as nothing in the file too: cards and pictures show the file as it is."""
    _kp(name, t)
    if name is None: [setattr(o, "scale", (.001,)*3) for o in bpy.context.scene.objects if "away" in o]
kit.pose = _rest
def away(o): o["away"] = 1; return o
def sketch(name):
    """--dry: the faces in a few moments as the game's camera sees them, for a flat drawing without any rendering (out/sketch.py)."""
    import pickle; out = {}
    for lab, cl, t, lvl in [("L1", "idle", 0, 1), ("L2", "idle", 0, 2), ("L3", "idle", 0, 3)]+[("F%.2f" % t, "fire", t, 3) for t in (float(a) for a in next((a[8:] for a in sys.argv if a.startswith("--times=")), "").split(",") if a)]:
        kit.pose(cl, t); bpy.context.view_layer.update(); F = []
        for o in bpy.context.scene.objects:
            q, no = o, False
            while q: no |= q.name.split(".")[0] == "Lv2" and lvl < 2 or q.name.split(".")[0] == "Lv3" and lvl < 3; q = q.parent
            if o.type != "MESH" or no: continue
            mw = o.matrix_world; la = o.data.color_attributes["Col"].data
            for p in o.data.polygons: F.append(([tuple(mw @ o.data.vertices[i].co) for i in p.vertices], tuple(la[p.loop_start].color[:3]), o.data.materials[p.material_index].name if o.data.materials else "vc"))
        out[lab] = F
    parts = dict(roost_tree=roost_trim, ledger_house=ledger_trim, grudge_urn=urn_trim)[name]({}); kit.pose("idle", 0)
    for ab in "AB":
        F = list(out["L3"])
        for n, L in parts.items():
            for o in L if n[0] == ab else []:
                la = o.data.color_attributes["Col"].data if o.data.color_attributes else None; F += [([tuple(o.data.vertices[i].co) for i in p.vertices], tuple(la[p.loop_start].color[:3]), o.data.materials[p.material_index].name) for p in o.data.polygons]
        out["parts "+ab] = F
    pickle.dump(out, open(os.path.join(kit.ROOT, "out", name+".pkl"), "wb"))
def finish_(name, folder="towers", **k):
    """Shades without what is away (it would darken what stands under it) and writes the file."""
    if DRY: print("OK dry", name, tris()); sketch(name); return
    W = [o for o in bpy.context.scene.objects if "away" in o]; C = bpy.context.scene.collection
    for o in W: C.objects.unlink(o)
    shade_big(**{**dict(reach=.6, ao=.42), **k})
    for o in W:
        C.objects.link(o); o.data.set_sharp_from_angle(angle=math.radians(85 if o.name.startswith("Ash") else 38))
        if "spare" in o.data.attributes: o.data.attributes.remove(o.data.attributes["spare"])
    export(folder, name)
def tell(name, **parts):
    n = lambda o: (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(n(c) for c in o.children); print("NOTE", name, tris(), "triangles;", {k: n(o) for k, o in parts.items()})
# ================================================================ a raven, his claws at the origin, looking to +Y
def folded(s):
    """One wing laid along his flank: three long feathers over each other."""
    mb = MB(); A = V((s*.10, .13, .385))
    for i, (e, w) in enumerate(((V((s*.055, -.40, .155)), .080), (V((s*.10, -.30, .135)), .075), (V((s*.135, -.17, .135)), .065))):
        m = A.lerp(e, .45)+V((s*(.075-.006*i), 0, .015-.035*i)); d = (e-A).normalized(); u = V((s, 0, .35)).normalized().cross(d)*w; o = V((s*(.012-.004*i), 0, .008-.004*i)); c = mul(FEATHER, (1.5, 1.15, .95)[i])
        for a, b, k in ((m+u, A, 1.25), (A, m-u, .8), (m-u, e, .8), (e, m+u, 1.25)): mb.face((a+o, b+o, m+o+V((s*.022, 0, .010))), mul(c, k if u.z > 0 else 2.05-k), (s, 0, .4))
    return spare(mb.obj())
def wings_(k=1.0):
    """Both wings spread, their root at the origin, raised: made for scale z to beat them."""
    mb = MB(); T = [(.76, .13), (.735, -.005), (.67, -.10), (.575, -.17), (.455, -.215), (.32, -.235), (.18, -.225), (.04, -.17)]; W = V((.33, .15)); S = V((0, .075)); z = lambda x: .52*x-.18*x*x
    P = lambda s, q, u: V((s*q[0]*k, q[1]*k, z(q[0])*k+u))
    for s in (-1, 1):
        for u in (1, -1):
            e = .006*u; mb.face((P(s, S, e), P(s, (.16, .145), e), P(s, W, e), P(s, (.13, .0), e)), mul(FEATHER, 1.9 if u > 0 else .9), UP*u)
            for i, (a, b) in enumerate(zip(T, T[1:])):
                r = W if i < 4 else V((.13, 0)); m = V(((a[0]+b[0])/2, (a[1]+b[1])/2)).lerp(r, .16); q = mul(FEATHER, 1.35 if u > 0 else .75); d_ = mul(FEATHER, .95 if u > 0 else .6); mb.face((P(s, r, e), P(s, a, e), P(s, m, e)), [q, mul(FEATHER, 2.9), q], UP*u); mb.face((P(s, r, e), P(s, m, e), P(s, b, e)), [d_, d_, mul(FEATHER, 1.9)], UP*u)
            mb.face((P(s, W, e), P(s, T[4], e), P(s, (.13, 0), e)), mul(FEATHER, 1.3 if u > 0 else .8), UP*u); mb.face((P(s, S, e), P(s, (.13, 0), e), P(s, T[-1], e)), mul(FEATHER, 1.2 if u > 0 else .8), UP*u)
    return spare(mb.obj())
def skull(hat=None):
    """His head, the neck at the origin: a heavy beak of pale horn, a cross brow over a pale eye."""
    b = [ball(.098, (0, .02, .055), plume, (.92, 1.12, .95), 1), tube([(0, .095, .070), (0, .20, .068), (0, .315, .012)], [.056, .042, .004], lambda p, n: mul(HORN, 1.25 if n.z > .3 else .95 if n.z > -.3 else .6), 5)]
    mb = MB()
    for s in (-1, 1):
        c = V((s*.082, .070, .082)); mb.face([c+V((s*.012*q, y, z)) for q, y, z in ((1, .030, 0), (1.3, 0, .024), (1, -.026, .002), (1.3, 0, -.020))], "f4f1ff", (s, .3, .1)); mb.face([c+V((s*.018, y, z)) for y, z in ((.016, -.004), (.004, .012), (-.004, -.006))], "191724", (s, .3, .1))
        a = [c+V((s*.030, .050, .008)), c+V((s*.030, -.045, .040)), c+V((-s*.02, -.045, .052)), c+V((-s*.035, .045, .020))]; mb.face(a, mul(FEATHER, 2.3), UP); mb.face((a[0], a[1], c+V((s*.008, 0, .012))), mul(FEATHER, .7), (s, 0, -.2))
    b.append(spare(mb.obj()))
    for p, d, l in (((0, -.075, .10), (0, -1, .45), .10), ((.035, -.075, .075), (.3, -1, .1), .085), ((-.035, -.075, .07), (-.3, -1, .1), .085)): b.append(aim(cone(.034, l, (0, 0, 0), plume, 4, bevel=0), p, d))
    if hat == "top": b += put([lathe([(.115, 0), (.118, .012), (.068, .020), (.078, .13), (.072, .138), (0, .138)], (0, 0, 0), lit("3b3650", 1.7, .9), 7, bevel=0), lathe([(.076, .024), (.077, .052)], (0, 0, 0), LILAC, 7, bevel=0)], (.012, .0, .125), (-8, 14, 0))
    if hat == "cap": b += put([tube([(0, 0, 0), (0, -.02, .06), (.05, -.08, .10), (.10, -.12, .05)], [.098, .078, .042, .012], lit(VIOLET, 1.3, .85), 7), torus(.092, .020, (0, 0, .006), LILAC, seg=7, sides=3, kind="vc"), ball(.026, (.105, -.125, .038), LILAC, detail=1)], (0, .005, .105))
    if hat == "hood": b += [lathe([(.110, -.05), (.122, .02), (.112, .09), (.070, .145), (0, .175)], (0, -.030, .02), lit(VIOLETD, 1.7, 1.0), 8, bevel=0)]
    return b
def trunk_(coat=VIOLET, scarf=LILAC, legs=True):
    """Everything of him but the head: a frock coat over the feathers, wings on his back, tail, claws."""
    b = [tube([(0, -.23, .165), (0, -.11, .205), (0, .04, .275), (0, .125, .365), (0, .145, .43)], [.040, .110, .140, .105, .070], plume, 5)]
    b += [tube([(0, -.135, .170), (0, -.04, .222), (0, .06, .283), (0, .125, .350), (0, .143, .395)], [.150, .150, .156, .122, .092], lambda p, n: mul(coat, 1.35 if n.z > .4 else 1.05 if n.z > -.2 else .75), 7), torus(.082, .034, (0, .140, .408), scarf, (-18, 0, 0), 7, 3, "vc")]
    mb = MB()          # the two tails of the coat, a row of silver buttons
    for s in (-1, 1): q = [V((s*.02, -.10, .10)), V((s*.13, -.08, .13)), V((s*.115, -.27, .045)), V((s*.055, -.34, .030))]; mb.face(q, [mul(coat, 1.0), mul(coat, 1.1), mul(coat, 1.35), mul(coat, 1.35)], (s*.4, -.3, 1)); mb.face(q, mul(coat, .6), (0, 0, -1))
    for i in range(3): x = V((0, -.18-.0*i, .17)); f = V((.055*(i-1), -.44+.03*abs(i-1), .115)); w = V((.045, 0, 0)); mb.face((x-w*.5, x+w*.5, f+w*.8, f-V((0, .04, 0)), f-w*.8), mul(FEATHER, 1.8 if i == 1 else 1.3), UP); mb.face((x-w*.5, x+w*.5, f+w*.8, f-V((0, .04, 0)), f-w*.8), mul(FEATHER, .7), -UP)
    b.append(spare(mb.obj())); b += [folded(s) for s in (-1, 1)]
    if legs:
        for s in (-1, 1): b += [tube([(s*.058, .0, .19), (s*.062, -.012, .09), (s*.060, .004, .012)], [.022, .015, .016], "8d8a9c", 3)]+[tube([(s*.060, .0, .014), (s*.060+x, y, .008)], [.016, .008], "8d8a9c", 3) for x, y in ((-s*.01, .085), (s*.05, .06))]
    return b
def raven(name, at, h, par, coat=VIOLET, hat=None, scarf=LILAC, k=1.0, nod=True):
    """Stands a raven on a point, looking h degrees from east. -> {"": body, "Head": ..., "Wings": ...}; Raven > RavenHead, RavenWings."""
    at = V(at); r = h-90; O = {}; M_ = lambda L, p=(0, 0, 0): put(put(L, p, (0, 0, 0), k), at, (0, 0, r))
    body = M_(trunk_(coat, scarf)); hd = M_(put(skull(hat), (0, .150, .430)))
    if nod: O["Head"] = pivot(join(hd, name+"Head"), at+R3(r, "Z") @ V((0, .150, .430))*k)
    else: body += hd
    O[""] = pivot(join(body, name), at); parent(O[""], par); q = at+R3(r, "Z") @ V((0, .05, .36))*k; O["Wings"] = away(pivot(join(put([wings_(k)], q, (0, 0, r)), name+"Wings"), q))
    for n in ("Head", "Wings"):
        if n in O: parent(O[n], O[""])
    O["h"] = h; return O
def nods(O, T, seed, fire=False):
    """He sits: looks about in quick turns, as birds do; his spread wings are away."""
    R = random.Random(seed); K = {O["Wings"]: {"scale": [(0, .001), (T, .001)]}}; h = O["h"]-90
    if "Head" in O and not fire:
        q = [(0, (0, 0, 0))]; t = R.uniform(.2, .5)
        while t < T-.55: a = (R.uniform(-14, 8), R.uniform(-22, 22), R.uniform(-42, 42)); q += [(t, q[-1][1]), (t+.10, a)]; t += R.uniform(.45, .9)
        q += [(T-.25, q[-1][1]), (T-.12, (0, 0, 0)), (T, (0, 0, 0))]; K[O["Head"]] = {"rot": turns([(t, R3(h, "Z") @ R3(a[2], "Z") @ R3(a[1], "Y") @ R3(a[0], "X") @ R3(-h, "Z")) for t, a in q])}
    return K
def turns(K):
    """[(t, matrix)] -> keys in degrees that never jump."""
    out = []; last = None
    for t, m in K: e = m.to_euler("XYZ", last) if last else m.to_euler("XYZ"); last = e; out.append((t, tuple(math.degrees(a) for a in e)))
    return out
ease = lambda u: (lambda q: q*q*(3-2*q))(max(0, min(1, u)))
def round_(O, T, t0, D, R=.55, up=.55, side=1, start=0.0, beats=5):
    """He leaves his place at t0, beats once round over his field and is back after D seconds."""
    h = O["h"]; d, s = hx(1, h), hx(1, h-90*side); L, Q, W = [], [], []
    for f in range(round(T*FPS)+1):
        t = f/FPS; u = (t-t0)/D
        if u <= 0 or u >= 1: L.append((t, V((0, 0, 0)))); Q.append((t, R3(0 if u <= 0 else 360*side, "Z"))); W.append((t, .001)); continue
        a = 2*math.pi*ease(u*.9+.05*u) if False else 2*math.pi*u; go = ease(u/.10)*ease((1-u)/.10)
        L.append((t, d*R*(1-math.cos(a))+s*R*1.15*math.sin(a)+UP*up*(ease(u/.25)*ease((1-u)/.30)+.10*math.sin(a*2)*go)))
        yaw = side*(-90*go+360*u) if u < .5 else side*(360*u-90*go+0); pit = 16*math.cos(math.pi*u)*go; Q.append((t, R3(h-90+yaw, "Z") @ R3(-side*30*go, "Y") @ R3(pit, "X") @ R3(90-h, "Z")))
        b = math.cos(2*math.pi*beats*u); z = .28+.95*b if b > 0 else .28+.75*b; g = ease(u/.06)*ease((1-u)/.05); W.append((t, (max(g, .001), max(g, .001), max(g, .001)*z if abs(z) > .02 else .02)))
    return {O[""]: {"loc": L, "rot": turns(Q)}, O["Wings"]: {"scale": W}}
# ================================================================ the Roost Tree
LIMB = (90, -30, 210)          # where its three limbs point: north, south-east, south-west
def bark(p, n):
    s = .5+.5*math.sin(17*math.atan2(p.y+.3*p.z, p.x)+4*p.z); c = mix(BARKD, BARK, .35+.65*s)
    return mix(c, BARKL, .75) if n.z > .55 else mix(c, BARKL, .28) if n.z > .15 else c if n.z > -.35 else mul(c, .72)
def limb(a, i):
    """The points of a limb and of its fingers, in the world: q(out, aside, up)."""
    d, s = hx(1, a), hx(1, a+90); q = lambda r, x, z: d*r+s*x+UP*z; w = (1, -1, 1)[i]
    return q, [([q(.05, 0, .66), q(.34, .03*w, .93), (q(.72, -.09*w, 1.03)), q(1.12, .07*w, 1.00), q(1.50, -.05*w, 1.08), q(1.88, .06*w, 1.22), q(2.22, -.02*w, 1.30), q(2.42, .10*w, 1.50)], [.29, .235, .195, .170, .140, .105, .068, .012]),
        ([q(1.18, .05*w, 1.00), q(1.42, .33*w, 1.06), q(1.72, .50*w, 1.18), q(1.92, .74*w, 1.20), q(2.02, .80*w, 1.40)], [.11, .092, .070, .044, .010]), ([q(1.42, -.03*w, 1.06), q(1.60, -.33*w, 1.08), q(1.86, -.50*w, 1.22), q(1.90, -.76*w, 1.40)], [.105, .080, .056, .010]),
        ([q(1.72, .50*w, 1.18), q(1.98, .44*w, 1.30), q(2.16, .52*w, 1.52)], [.046, .034, .008]), ([q(.80, -.07*w, 1.04), q(.96, -.32*w, 1.20), q(1.02, -.40*w, 1.46), q(1.16, -.52*w, 1.60)], [.07, .056, .036, .008])]
def seat(a, i, r, x, z): return limb(a, i)[0](r, x*(1, -1, 1)[i], z)
WHO = [("Raven1", 0, (1.40, -.02, 1.17), -52, VIOLET, "top", LILAC, 1.30), ("Raven2", 1, (1.42, -.02, 1.17), 12, "4f6494", "cap", "e6e0f2", 1.30), ("Raven3", 2, (1.40, -.02, 1.17), -10, "8a4668", None, "e6e0f2", 1.30), ("Dusk1", 0, (.74, -.08, 1.20), 150, "5b5f78", None, LILAC, 1.08), ("Dusk2", 1, (.76, -.08, 1.20), 25, VIOLETD, "top", LILAC, 1.08), ("Dusk3", 2, (.76, -.08, 1.20), -35, "5b5f78", "hood", LILAC, 1.08)]
def roost_tree():
    foot = rfoot("propeller", lambda x, y: True, "a08f72")          # no flags: kerb and dark earth, for its roots are what lies on the three fields
    T, TI = 1.6, 3.2; parts = []; tw = []
    parts.append(tube([(0, 0, .02), (.06, -.02, .28), (-.05, .04, .60), (.05, .02, .92), (.02, -.05, 1.25), (-.10, .02, 1.55), (-.04, .06, 1.80)], [.56, .40, .335, .34, .24, .17, .125], sides=10))
    for i, a in enumerate(LIMB):
        q, L = limb(a, i); parts += [tube(p, r, sides=7) for p, r in L[:3]]; tw += [tube(p, r, bark, 5) for p, r in L[3:]]
        w = (1, -1, 1)[i]; parts.append(tube([q(.15, 0, .40), q(.60, .06*w, .24), q(1.10, -.07*w, .19), q(1.62, .05*w, .16), q(2.10, -.04*w, .12), q(2.36, .02*w, .06)], [.27, .21, .165, .125, .080, .02], sides=7))
        for x0, P_ in ((1, ((.70, .10, .20), (1.20, .32, .16), (1.62, .56, .12), (1.92, .66, .05))), (-1, ((.92, -.08, .19), (1.34, -.32, .15), (1.66, -.58, .11), (1.86, -.70, .05))), (1, ((1.55, .10, .15), (1.86, .28, .12), (2.12, .36, .05)))): parts.append(tube([q(o, x*w, z) for o, x, z in P_], [.13, .105, .070, .02][:len(P_)] if len(P_) > 3 else [.09, .065, .02], sides=6))
        tw.append(tube([q(1.12, .02*w, .99), q(1.13, .16*w, .97), q(1.12, .235*w, .92)], [.036, .028, .018], bark, 4))          # the hook of its lantern
        parts.append(tube([hx(.25, a+60, .30), hx(.50, a+58, .17), hx(.74, a+64, .08)], [.17, .12, .03], sides=6))
    for p, r in (([(-.06, .03, 1.44), hx(.34, 168, 1.76), hx(.58, 154, 2.14), hx(.68, 166, 2.62)], [.105, .078, .048, .010]), ([hx(.58, 154, 2.14), hx(.47, 128, 2.44), hx(.44, 112, 2.74)], [.044, .028, .008]), ([(.02, .0, 1.40), hx(.36, 14, 1.68), hx(.62, 30, 1.98), hx(.66, 16, 2.42)], [.105, .078, .048, .010]), ([hx(.62, 30, 1.98), hx(.82, 42, 2.16), hx(.98, 36, 2.46)], [.042, .027, .008])): tw.append(tube(p, r, bark, 5))          # its bare crown
    tree = fuse(parts, .042, bark, 1500, 3); sk = Skin([tree]); b = [tree]+tw
    # ---- a round lit hole on the side of the player, on the other two sides as well; a rim of worn bark
    for a, z, r in ((268, .60, .115), (30, .66, .10), (150, .62, .10)):
        p, n = sk.at(a, z); b += [against(place(cprism([(math.cos(2*math.pi*j/8)*r*.80, math.sin(2*math.pi*j/8)*r) for j in range(8)], .02, color="snow", kind="glow_frost")), (p, n), .004), against(place(torus(r, .034, color=BARKL, seg=9, sides=4, kind="vc"), rot=(90, 0, 0), scale=(.85, 1, 1)), (p, n), .012), *[against(rail(a_, b_, .024, .02, BARKD, 1), (p, n), .018) for a_, b_ in (((0, 0, -r), (0, 0, r)), ((-r*.8, 0, 0), (r*.8, 0, 0)))]]
    mb = MB()          # feathers they have lost, on the dark earth
    for a, r_, t in ((203, 1.55, 40), (226, 1.75, 130), (322, 1.35, 70), (341, 1.80, 10), (322, 2.05, 100), (99, 1.55, 60), (80, 1.95, 150), (196, 2.0, 80)): c = hx(r_, a, TOP-.02); d, w = hx(.13, t), hx(.032, t+90); mb.face((c-d, c+w, c+d+UP*.02), mul(FEATHER, 1.7), UP); mb.face((c-d, c+d+UP*.02, c-w), mul(FEATHER, 1.0), UP)
    b.append(spare(mb.obj()))
    if "--count" in sys.argv: count(b)
    base = strip_down(join(b, "Base"), -.85); idle, fire = {}, {}
    # ---- a lantern under the southern limbs, a violet rag on the broken top
    q = limb(LIMB[1], 1)[0]; hk = q(1.12, -.235, .91); ln = parent(pivot(place(lantern(2.3, "frost", SILVER), hk), hk), base); idle[ln] = {"rot": [(TI*k/8, (6*math.sin(2*math.pi*k/8), 4*math.sin(2*math.pi*k/8+1), 0)) for k in range(9)]}; fire[ln] = {"rot": [(T*k/8, (9*math.sin(4*math.pi*k/8)*(1-k/8), 0, 0)) for k in range(9)]}
    pole = V((-.04, .06, 1.72)); base2 = tube([pole, pole+UP*.62], [.030, .020], lit(WOODL, 1.2, .8), 5, name="Pole"); parent(base2, base); pn, k_ = rag(pole+UP*.50, .58, .24, base, 205, T=TI/2); idle.update({o: {"rot": v["rot"]+[(t+TI/2, r) for t, r in v["rot"][1:]]} for o, v in k_.items()})
    for j, o in enumerate(k_): A = (13, 22, 28)[j]; fire[o] = {"rot": [(T*k/15, (0, 0, A*(1+1.1*math.sin(math.pi*k/15))*math.sin(2*math.pi*k/15-1.2*j))) for k in range(16)]}
    # ---- three ravens, one a limb; three more that come at dusk
    muz = []
    for j, (n, i, at, turn_, coat, hat, sc, k) in enumerate(WHO):
        p = seat(LIMB[i], i, *at); O = raven(n, p, LIMB[i]+turn_, base, coat, hat, sc, k, j < 3); idle.update(nods(O, TI, j+3)); big = j < 3
        fire.update(round_(O, T, (.0, .07, .13, .10, .03, .17)[j], 1.42 if big else 1.32, .62 if big else .50, .62 if big else .95, 1 if j % 2 else -1, beats=5 if big else 6))
        if big: muz.append(empty("Muzzle%d" % (j+1), p+hx(.3, LIMB[i], .75), base))
    empty("Muzzle", (0, 0, 2.05), base)
    # ---- level 2: nests in the forks of all three limbs, bands of silver, two more lanterns
    L = []
    for i, a in enumerate(LIMB):
        w = (1, -1, 1)[i]; c = seat(a, i, 1.86, .47, 1.33); L += nest(c, .27, i+2); s = seat(a, i, .50, 0, .97); L.append(band(s, hx(1, a, .12), .245, .08))
    ln2 = []
    for i in (0, 2): q = limb(LIMB[i], i)[0]; hk = q(1.12, .235, .91); ln2.append(pivot(place(lantern(2.3, "frost", SILVER), hk), hk)); idle[ln2[-1]] = {"rot": [(TI*k/8, (5*math.sin(2*math.pi*k/8+i), 5*math.sin(2*math.pi*k/8), 0)) for k in range(9)]}; fire[ln2[-1]] = {"rot": [(T*k/8, (0, 9*math.sin(4*math.pi*k/8)*(1-k/8), 0)) for k in range(9)]}
    if "--count" in sys.argv: count(L)
    lv = join(L, "Lv2"); parent(lv, base); [parent(o, lv) for o in ln2]; ln2[0].name = "Lamp2"; ln2[1].name = "Lamp3"
    # ---- level 3: a small crooked house of slate right in the fork, pale light in its windows
    c = V((.02, -.02, 1.36)); L = cote(c); l3 = join(L, "Lv3"); parent(l3, lv)
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); tell("roost_tree", foot=foot, lv23=lv, raven=[o for o in base.children if o.name == "Raven1"][0]); finish_("roost_tree")
def band(p, d, r, l, n=9):
    """A band of tarnished silver round a limb, with a pale upper edge."""
    d = V(d).normalized(); return tube([p-d*l*.5, p-d*l*.49, p+d*l*.49, p+d*l*.5], [r*.9, r, r, r*.9], lambda c, m: mul(SILVER, 1.25 if m.z > .3 else .8), n, "metal")
def nest(c, r, seed=1, eggs=2):
    """Twigs in a ring, all this way and that, and two pale eggs."""
    R = random.Random(seed); b = [lathe([(r*.45, -.09), (r*.92, .0), (r*1.0, .07), (r*.72, .075), (r*.55, .0), (0, -.02)], c, lambda p, n: mul("8b6f52", 1.25 if n.z > .4 else .8), 8, bevel=0)]
    for i in range(7): a = 51*i+R.uniform(-12, 12); p = c+hx(r*.93, a, R.uniform(.0, .07)); d = hx(1, a+90+R.uniform(-25, 25), R.uniform(-.25, .35)); b.append(tube([p-d*r*.55, p+d*r*.55], [.018, .010], ("b0916c", "6e5744", "cbb08a")[i % 3], 3))
    return b+[ball(.055, c+hx(.07*(1 if eggs > 1 else 0), 180*i+30, .055), "dfe6f2", (.85, .85, 1.1), 1) for i in range(eggs)]
def slates(a, b, c, d, rows=3, n=4, seed=1, col_=SLATE):
    """A small roof side of single slates: a, b = eave from left to right, d, c = ridge."""
    R = random.Random(seed); mb = MB(); a, b, c, d = map(V, (a, b, c, d)); m = (b-a).cross(d-a).normalized(); m = m if m.z > 0 else -m
    for j in range(rows):
        k = n; off = .5*(j % 2)
        for i in range(-1, k+1):
            u0, u1 = max(0, (i+off)/k), min(1, (i+1+off)/k)
            if u1-u0 < .08: continue
            t0, t1 = j/rows-.05, min(1, (j+1.15)/rows); P = lambda u, t: (a.lerp(b, u)).lerp(d.lerp(c, u), t); q = tone(col_, .16, .6, R); g = .015; lo = R.uniform(-.02, .02)
            p = [P(u0+g, t0+lo), P(u1-g, t0+lo*.3), P(u1-g, t1), P(u0+g, t1)]; h = [.034, .034, .006, .006]; p = [x+m*y for x, y in zip(p, h)]; mb.face(p, [mul(q, 1.35), mul(q, 1.35), mul(q, .95), mul(q, .95)], m); mb.face((p[0], p[1], p[1]-m*.03, p[0]-m*.03), mul(q, 1.6), (a-d))
    mb.face((a, b, c, d), mul(col_, .5), m); return spare(mb.obj())
def cote(c):
    """A raven's house: slate roof, plank walls, round lit doors, leaning a little."""
    w, d, h, e = .30, .27, .34, .11; b = [cbox((2*w, 2*d, h), (0, 0, 0), lambda p, n: mul(WOOD, 1.0 if abs(n.x) > .5 else 1.15), ch=.02), cbox((2*w+.18, 2*d+.18, .06), (0, 0, -.05), lit(WOODL, 1.25, .85), ch=.015)]; z = h-.02; H = .40; X = w+.12; Y = d+e
    for s in (-1, 1): b.append(slates((-s*X, -s*Y, z-.10), (s*X, -s*Y, z-.10), (s*X*.92, 0, z+H), (-s*X*.92, 0, z+H), 3, 4, s+3, "6a6f8c"))
    for s in (-1, 1): b.append(place(cprism([(-d, 0), (d, 0), (0, H*.80)], .03, color=lit(WOODL, 1.0, .9)), (s*w, 0, z-.02), (0, 0, 90)))
    b.append(tube([(-X-.03, 0, z+H+.015), (0, 0, z+H+.02), (X+.03, 0, z+H+.015)], [.035, .035, .035], lit(SILVER, 1.2, .8), 5, "metal")); b += [ball(.045, (s*(X+.03), 0, z+H+.03), SILVER, detail=1, kind="metal") for s in (-1, 1)]
    for a, r in ((0, w), (180, w)): x = at_ang(cprism([(math.cos(math.pi*j/4)*.085, math.sin(math.pi*j/4)*.085) for j in range(8)], .02, color="snow", kind="glow_frost"), r+.012, a, .17); y = at_ang(place(torus(.088, .022, color=SILVER, seg=8, sides=4, kind="vc"), rot=(90, 0, 0)), r+.014, a, .17); b += [x, y, at_ang(tube([(0, 0, 0), (0, .16, .01)], [.020, .016], WOODL, 4), r, a, .045)]
    return put(b, c, (5, 4, 78))
def on_him(L, w):
    """Puts what a raven wears where he sits (w = his row in WHO)."""
    n, i, at, turn_, coat, hat, sc, k = w; return put(put(L, k=k), seat(LIMB[i], i, *at), (0, 0, LIMB[i]+turn_-90))
def spoon(p, d, l=.26, fork=False):
    """A silver spoon that sticks out of something, its bowl up."""
    d = V(d).normalized(); p = V(p); b = [tube([p, p+d*l], [.014, .011], lit(SILVER, 1.3, .9), 4, "metal")]; b.append(ball(.045, p+d*(l+.03), lit("dfe3ee", 1.2, .9), (1, .45, 1.35), 1, kind="metal")) if not fork else b.extend(tube([p+d*l, p+d*l+hx(.03*x, 40)+UP*.02, p+d*(l+.10)+hx(.03*x, 40)], [.010, .009, .006], lit(SILVER, 1.3, .9), 3, "metal") for x in (-1, 0, 1)); return b
def boot(c="8a4a2c", k=1.0):
    """An old boot, sole down, the opening at the origin."""
    return put([tube([(0, 0, 0), (0, 0, -.10), (0, .01, -.20)], [.070, .062, .066], lambda p, n: mul(c, 1.25 if n.z > .2 or n.x < -.4 else .9), 7), tube([(0, -.05, -.225), (0, .06, -.225), (0, .15, -.24), (0, .19, -.245)], [.062, .066, .058, .02], lambda p, n: mul(c, 1.35 if n.z > .3 else .85), 6), cbox((.12, .27, .03), (0, .06, -.30), "3a2a2c", ch=0), tube([(0, 0, -.035), (0, 0, .012)], [.080, .080], lit(mul(c, 1.35), 1.2, .9), 7)], (0, 0, .0), (0, 0, 0), k)
def roost_trim(T):
    import trim_a as A; m = {}
    # A1: every beak wears a cap of silver
    for w in WHO:
        cap = put([tube([(0, .150, .070), (0, .165, .070), (0, .225, .062), (0, .345, .004)], [.056, .057, .046, .004], lambda p, n: mul("dfe4f0", 1.25 if n.z > .3 else .9), 6, "metal")], (0, .150, .430)); m["A1_"+w[0]+("Head" if w[0][0] == "R" else "")] = on_him(cap, w)
    # B1: a bough to the south, two more ravens on its perch, shoulder to shoulder
    y = -.80; b = [tube([(0, -.20, .62), (.02, -.48, .80), (-.01, y, .90)], [.14, .100, .070], bark, 7), tube([(-.50, y+.02, .93), (0, y, .96), (.50, y-.02, .94)], [.044, .052, .040], bark, 6)]
    for s, coat, hat in ((-1, "b9a6e4", "cap"), (1, "b8607e", "top")): b += put(trunk_(coat, "f0e6c0")+put(skull(hat), (0, .150, .430)), (s*.27, y-.01, .985), (0, 0, 180+s*24), 1.12)
    m["B1"] = b
    # A2: a nest in the fork, full of other people's silver
    c = hx(.70, 152, 1.02); b = [tube([hx(.20, 152, .75), hx(.45, 150, .88), hx(.72, 152, .93)], [.11, .09, .05], bark, 6)]+nest(c, .30, 9, 0); R = random.Random(4)
    for i in range(7): b += spoon(c+hx(.08+.05*(i % 3), 51*i, .0), hx(.45+.25*(i % 2), 51*i+10)+UP, .22+.05*(i % 3), i in (2, 5))
    b += [lathe([(.05, 0), (.02, .03), (.02, .08), (.075, .12), (.085, .22), (.07, .22), (.05, .14)], c+V((.02, -.05, .02)), lit(SILVER, 1.3, .9), 8, (18, -14, 0), 0, "metal")]+[lathe([(.045, 0), (.045, .014), (0, .016)], c+hx(.14, 80*i+30, .075), lit("eef0f8", 1.1, .9), 7, (10, 14*i-20, 0), 0, "metal") for i in range(4)]; m["A2"] = b
    # B2: a lookout tub on the pole, in it one who holds a spyglass to his eye
    c = V((-.04, .06, 2.30)); b = A.keg(.20, .26, c, 5, "b4b9c6")+put(skull("cap"), c+V((0, 0, .20)), (0, 0, 205), 1.05); d = V((.42, -.90, .10)).normalized(); p = c+V((.03, -.14, .34)); b += [tube([p, p+d*.16], [.034, .038], lit("9a7a3c", 1.4, .9), 7, "metal"), tube([p+d*.13, p+d*.30], [.046, .050], lit("b08a44", 1.4, .9), 7, "metal"), tube([p+d*.28, p+d*.33], [.058, .060], lit(SILVER, 1.3, .9), 7, "metal")]; m["B2"] = b
    # A3: silver shears as long as an arm hang on the south-western limb
    h = seat(LIMB[2], 2, 1.02, .22, 1.02); d = hx(1, 300); s = hx(1, 210); n_ = (d+UP*.35).normalized(); u_ = s.cross(n_)*-1; u_ = u_ if u_.z > 0 else -u_; b = [tube([h-d*.14+UP*.02, h+UP*.07, h+d*.12-UP*.02, h+d*.20-UP*.10], [.024, .026, .024, .022], lit(ROPE[0], 1.2, .8), 5)]; c = h+d*.26-UP*.38
    for x in (-1, 1):
        f = lambda u, z, o=0: c+s*u*x*1.25+u_*z*1.25+n_*(.018*x+o); b.append(tube([f(-.035, .0), f(.03, .10), f(.09, .18)], [.032, .030, .028], lit("c4cad8", 1.25, .85), 5)); mb = MB(); P = [f(-.06, .05), f(.05, .06), f(.06, -.14), f(-.12, -.46), f(-.09, -.12)]; mm = sum(P, V())/5
        for k in (1, -1):
            for i in range(5): mb.face((P[i], P[(i+1) % 5], mm+n_*.028*k), mul("ccd3e2", (1.2, 1.0, .8, 1.3, 1.25)[i]), n_*k)
        b.append(mb.obj()); o = torus(.105, .032, color="8a62c4", seg=10, sides=5, kind="vc"); o.data.transform(Matrix((s, n_*-1, u_)).transposed().to_4x4() @ Matrix.Rotation(math.radians(90), 4, "X")); place(o, f(.15, .28)); b.append(o)
    b.append(ball(.042, c+n_*.05, "f0c860", detail=1)); m["A3"] = b
    # B3: three pairs of stolen boots, hung up by their laces
    b = []
    for i, r_, x, c_, t in ((1, .70, .24, "b45a2e", 10), (1, 2.12, .10, "7a8a4a", 60), (2, .96, .23, "c89040", -20), (2, 2.12, .12, "a04a3a", 0)):
        a = LIMB[i]; w = (1, -1, 1)[i]; q = limb(a, i)[0]; h = q(r_, x*w, 1.10 if r_ < 1.5 else 1.30)
        for s in (-1, 1): e = h+hx(.10*s, a)+hx(.05, a+90)*(1 if x*w > 0 else -1)-UP*(.24+.05*s); b += [tube([h+UP*.02, h-UP*.04+hx(.05*s, a), e], [.010, .010, .009], "e8dcc0", 3)]+put(boot(c_, 1.15), e, (0, 0, t+40*s))
        b.append(torus(.13, .014, h+UP*-.03+hx(.12, a+90)*(-1 if x*w > 0 else 1), "e8dcc0", (90, 0, a+90), 8, 3, "vc"))
    m["B3"] = b; return m
def proj_raven():
    """A raven in flight, beak first (Godot -Z)."""
    e = empty("Raven"); b = put(trunk_(VIOLET, LILAC, False), (0, 0, -.30), (0, 0, 0)); b += put(skull(None), (0, .19, .08), (0, 0, 0), 1); o = join(b, "Body"); place(o, (0, 0, 0), (-14, 0, 0), 1.25); w = join([wings_(1.3)], "Wings"); pivot(w, (0, 0, .06)); parent(w, o)
    clip("fly", .4, {w: {"scale": [(k/30, (1, 1, .28+.9*math.cos(2*math.pi*k/12))) for k in range(13)]}, o: {"loc": [(k/30, (0, 0, -.05*math.cos(2*math.pi*k/12))) for k in range(13)]}}, loop=True); bpy.data.objects.remove(e); shade_scene(ao=.2, ground=False); export("towers", "proj_raven")
# ================================================================ the Ledger House
SH = .42; DW, DH, DZ = 1.48, 1.40, .50; BW, BH = 1.38, 1.28          # the lean of the book (its two pages lie half a field apart), desk and book: half width, half height
lean = lambda x, y, z=0.0: V((x, y-SH*x, z))
H_ = ((0, .62), (.05, .71), (.13, .80), (.26, .845), (.50, .835), (.76, .79), (1, .73))          # how a page swells from the gutter to its edge
def swell(u):
    for (a, x), (b, y) in zip(H_, H_[1:]):
        if u <= b+1e-6: return x+(y-x)*max(0, (u-a)/(b-a))
    return H_[-1][1]
def on_page(s, a, v, l=.010):
    """A point on a page: s = -1 left, 1 right, a = 0..1 from left to right as one reads, v = -1..1 from foot to head."""
    u = a if s > 0 else 1-a; return lean(s*(.03+1.25*u), v*1.19, swell(u)+l)
def stroke(mb, s, L, w=.030, c=INK, l=.013):
    """A stroke of ink through points (a, v) of a page."""
    Q = []
    for (a, v), (b, z) in zip(L, L[1:]): n = max(1, round(abs(b-a)/(.055 if (a+b)/2*s > .55 or 0 < (a+b)/2*s < .3 or s < 0 and (a+b)/2 > .55 else .13))); Q += [(a+(b-a)*i/n, v+(z-v)*i/n) for i in range(n)]
    Q.append(L[-1]); P = [on_page(s, a, v, l) for a, v in Q]
    for i in range(len(P)-1):
        d = (P[i+1]-P[i]).normalized(); t = d.cross(UP).normalized()*w/2; e = d*w*.25; mb.face((P[i]-t-e, P[i+1]-t+e, P[i+1]+t+e, P[i]+t-e), c, UP)
def slab(P, z0, z1, c, bevel=.02, kind="vc"):
    """A flat plate with the outline P [(x, y)], counter-clockwise."""
    bm = bmesh.new(); a = [bm.verts.new((x, y, z0)) for x, y in P]; b = [bm.verts.new((x, y, z1)) for x, y in P]; n = len(P); bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
    return new_obj("slab", bm, c, kind, bevel, 1)
flat = lambda L: [(p.x, p.y) for p in (lean(*q) for q in L)]
def book(c="5a3f8c"):
    """The open ledger: covers, two swelling blocks of pages with their cut edges."""
    b = [slab(flat([(-BW, -BH), (BW, -BH), (BW, BH), (-BW, BH)]), DZ, DZ+.06, lit(c, 1.5, 1.0), .02)]; mb = MB(); z0 = DZ+.055
    for s in (-1, 1):
        U = [h[0] for h in H_]; e = lambda u, v, k: (lambda p: V((p.x, p.y, z0+(p.z-z0)*k)))(on_page(s, u if s > 0 else 1-u, v, 0))
        for a, b_ in zip(U, U[1:]):
            m = (a+b_)/2; q = mix(PAGE, PAGED, .85*(1-min(1, m/.22))+(.25 if m > .85 else 0)); mb.face((e(a, -1, 1), e(b_, -1, 1), e(b_, 1, 1), e(a, 1, 1)), [mix(PAGE, "a89a80", .6) if a == 0 else q, q, q, mix(PAGE, "a89a80", .6) if a == 0 else q], UP)
            for v in (-1, 1):
                for k in range(4): mb.face((e(a, v, k/4), e(b_, v, k/4), e(b_, v, (k+1)/4), e(a, v, (k+1)/4)), ("b3a486", "e6dabd", "bfb092", "f0e6cc")[k], (0, v, 0))
        for k in range(4): mb.face((e(1, -1, k/4), e(1, 1, k/4), e(1, 1, (k+1)/4), e(1, -1, (k+1)/4)), ("b3a486", "e6dabd", "bfb092", "f0e6cc")[k], (s, 0, 0))
    return b+[spare(mb.obj())]
def writing():
    """What stands in it: on the left the portrait of a debtor and a list with struck-out names, on the right the page he is at."""
    R = random.Random(11); mb = MB(); RED = "b8433e"
    def line(s, v, a0, a1, c=INK, w=.045):
        a = a0
        while a < a1-.03: l = min(R.uniform(.07, .20), a1-a); stroke(mb, s, [(a, v+R.uniform(-.008, .008)), (a+l, v+R.uniform(-.008, .008))], w*R.uniform(.75, 1.1), c); a += l+.045
    C = lambda r, a, x=.5, y=.52, q=1.0: (x+r*q*math.cos(math.radians(a))*.80, y+r*math.sin(math.radians(a)))          # a troll with small eyes, tusks and large ears: he has not paid
    def W(P, c, l=.005):
        """A flat wash on the left page, cut where the page bends, or it would sink into it."""
        for x0, x1 in ((0, .24), (.24, .5), (.5, .74), (.74, 1)):
            Q = P
            for x, s in ((x0, 1), (x1, -1)): Q = [r for i, p in enumerate(Q) for q in [Q[i-1]] for r in ([(x, q[1]+(p[1]-q[1])*(x-q[0])/(p[0]-q[0]))] if (p[0]-x)*(q[0]-x) < 0 else [])+([p] if (p[0]-x)*s >= 0 else [])]
            if len(Q) > 2 and max(q[0] for q in Q)-min(q[0] for q in Q) > .004: mb.face([on_page(-1, a, v, l) for a, v in Q], c, UP)
    H = [C(.21, a, q=1.15) for a in range(0, 360, 30)]; SK = "a9bd7c"          # washed in with thin green: so his face reads from far away
    for P in (H[i:i+2] if i < 11 else [H[11], H[0]] for i in range(12)): W([(.5, .52)]+P, SK)
    for P in ([C(.21, 28, q=1.1), (.83, .62), C(.20, -6, q=1.1)], [C(.21, 152, q=1.1), (.17, .62), C(.20, 186, q=1.1)]): W(P, mul(SK, .82), .008)
    W([(.42, .31), (.58, .31), (.80, .15), (.20, .15)], mul("7a6a8e", 1.25), .004)
    for x in (.40, .60): W([(x-.030, .405), (x+.030, .405), (x, .50)], "fffaf0", .011)
    for L, w in (([(.14, .12), (.14, .92), (.86, .92), (.86, .12), (.14, .12)], .030), ([C(.21, a, q=1.15) for a in range(-60, 241, 30)], .050), ([C(.21, 28, q=1.1), (.83, .62), C(.20, -6, q=1.1)], .045), ([C(.21, 152, q=1.1), (.17, .62), C(.20, 186, q=1.1)], .045), ([(.36, .66), (.46, .59)], .045), ([(.64, .66), (.54, .59)], .045), ([(.38, .40), (.50, .43), (.62, .40)], .045), ([(.20, .15), (.29, .22), (.40, .25), (.42, .31)], .05), ([(.80, .15), (.71, .22), (.60, .25), (.58, .31)], .05)): stroke(mb, -1, L, w)
    for a in (.41, .59): stroke(mb, -1, [(a-.022, .56), (a+.022, .56)], .055, RED)
    for i in range(6):
        v = -.06-.145*i; line(-1, v, .12, .60+.05*(i % 2)); line(-1, v, .70, .83)
        if i in (0, 1, 3): stroke(mb, -1, [(.09, v-.02), (.85, v+.022)], .028, RED, .020)
    q = [(.14, .62), (.34, .62), (.34, .90), (.14, .90)]; mb.face([on_page(1, a, v, .010) for a, v in q], VIOLET, UP); stroke(mb, 1, [(.18, .68), (.24, .86), (.30, .68)], .040, PAGE, .016); stroke(mb, 1, [(.20, .74), (.28, .74)], .035, PAGE, .016)
    for i in range(7): v = .84-.135*i; line(1, v, .42 if i < 2 else .14, .88 if i % 3 else .74)
    return spare(mb.obj())
INKV = -.42; IN0, IN1 = .20, .82          # the line he writes
def feather(l=1.25):
    """A quill, its nib at the origin, along +Z, flat side to +Y: pale vane, silver nib."""
    b = [tube([(0, 0, .04), (0, 0, l*.40), (0, 0, l*.99)], [.022, .026, .008], "e9e2f6", 5), tube([(0, 0, 0), (0, 0, .11), (0, 0, .15)], [.002, .030, .026], lit(SILVER, 1.3, .9), 5)]; mb = MB(); O = [(.30, .01), (.38, .10), (.52, .155), (.66, .165), (.80, .145), (.92, .095), (1.02, 0)]
    for s in (-1, 1):
        for u in (1, -1):
            f = lambda t, x: V((s*x, .006*u+.10*x*x-.09*max(0, t-.5)**2, t*l))
            for i, ((a, x), (c, y)) in enumerate(zip(O, O[1:])): q = "f2edfb" if s > 0 else "d2c6ec"; mb.face((f(a, 0), f(a+.035, x), f(c, y*(.93 if i % 2 else 1)), f(c, 0)), [mul(q, .82), q, q, mul(q, .82)], (0, u, 0))
    return b+[spare(mb.obj())]
CK = 1.42          # the clerk's size
def clerk():
    """{part: pieces}, claws at the origin, facing -Y: he looks at the player over a silver pince-nez."""
    c = "8a4668"; f = lambda p, n: mul(c, 1.4 if n.z > .3 else 1.1 if n.x < 0 else .82); b = [lathe([(.150, .13), (.165, .15), (.150, .26), (.128, .38), (.105, .47), (.060, .52)], (0, 0, 0), f, 9, bevel=0), torus(.076, .036, (0, -.005, .515), "f3eefc", (8, 0, 0), 8, 4, "vc")]; mb = MB()
    P = [V((x*.052, -.150+.032*((z-.15)/.32), z)) for x, z in ((-1.1, .15), (1.1, .15), (.8, .46), (-.8, .46))]; mb.face([p-V((0, .012, 0)) for p in P], mul(VIOLET, 1.1), (0, -1, 0)); [mb.face([V((x, -.166+.10*(z-.15), z+q)) for x, q in ((-.014, 0), (.014, 0), (.014, .026), (-.014, .026))], "f0f3fb", (0, -1, 0)) for z in (.20, .27, .34)]
    for s in (-1, 1): q = [V((s*.02, .13, .30)), V((s*.125, .09, .28)), V((s*.13, .24, .045)), V((s*.05, .28, .03))]; mb.face(q, mul(c, 1.25), (0, 1, .5)); mb.face(q, mul(c, .6), (0, -1, -.5))
    b += [spare(mb.obj())]+[tube([(s*.065, .01, .17), (s*.07, .02, .08), (s*.068, 0, .012)], [.028, .017, .018], "8d8a9c", 4) for s in (-1, 1)]+[tube([(s*.068, 0, .014), (s*.068+x, y, .008)], [.018, .008], "8d8a9c", 3) for s in (-1, 1) for x, y in ((0, -.10), (s*.06, -.07))]
    b += [tube([(-.115, 0, .43), (-.20, .02, .33), (-.13, .085, .27)], [.055, .050, .042], f, 6), tube([(-.14, .075, .275), (-.09, .12, .27)], [.038, .012], plume, 5)]          # one wing behind his back
    h = put(skull("top"), (0, 0, 0), (0, 0, 180)); h += [place(torus(.036, .010, color="f0f3fb", seg=7, sides=3, kind="vc"), (s*.088, -.065, .070), (0, 90, 0)) for s in (-1, 1)]+[tube([(.085, -.10, .078), (0, -.125, .095), (-.085, -.10, .078)], [.008, .008, .008], "f0f3fb", 3)]
    return b, h
def ledger_house():
    foot = rfoot("ledger_house", lambda x, y: abs(x) < 1.35 and abs(y+SH*x) < 1.24); T, TI = 1.8, 3.2; idle, fire = {}, {}
    # ---- the desk: a leaning plate on four claws, drawers to the south and to the north
    P = [(-DW, -DH+.10), (-DW+.10, -DH), (DW-.12, -DH), (DW, -DH+.25), (DW, DH-.10), (DW-.10, DH), (-DW+.12, DH), (-DW, DH-.25)]; top = lambda p, n: mul(WOOD, 1.55 if n.z > .3 else 1.15); b = [slab(flat(P), DZ-.085, DZ, top, .028), slab(flat([(x*.90, y*.88) for x, y in P]), .20, DZ-.06, lit(WOODD, 1.2, 1.15), 0)]
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p = lean(x*1.32, y*1.20); o = V((x, y*.8, 0)).normalized(); b.append(tube([p+UP*(DZ-.07), p+o*.05+UP*.36, p-o*.01+UP*.23, p+o*.02+UP*.155], [.105, .125, .070, .080], lit(WOODL, 1.15, .8), 7))
        for a in (-42, 0, 42): d = R3(a, "Z") @ o; b.append(tube([p+UP*.175, p+d*.13+UP*.195, p+d*.24+UP*.135], [.056, .046, .010], lit(SILVER, 1.15, .75), 5))
    for s in (-1, 1):
        for i, x in enumerate((-.86, 0, .86)):
            y = s*(DH*.88+.006); c = lean(x, y); ang = math.degrees(math.atan(-SH)); f = put([cbox((.70, .035, .19), (0, 0, 0), lit(WOODL, 1.2, .85), ch=.012), torus(.045, .013, (0, s*.035, .085), SILVER, (90, 0, 0), 8, 4, "vc"), *([cbox((.13, .10, .012), (.12*s, s*.05, .185), PAGE, (s*-24, 0, 8), 0)] if i == 1 else [])]); b += put(f, (c.x, c.y, .222), (0, 0, ang))
    b += book(); b.append(writing())
    # ---- the great inkwell at the south-western corner
    c = V((-1.13, -1.09, TOP-.01)); b += [lathe([(.17, 0), (.215, .05), (.225, .22), (.15, .34), (.105, .38), (.105, .44), (.145, .47), (.145, .50), (.10, .50), (.095, .46), (0, .46)], c, lambda p, n: col("2a2348") if n.z > .9 and p.xy.length < .09 else mul("66709a", 1.6 if n.z > .3 else 1.15 if n.x < 0 else .8), 12, bevel=0), place(torus(.222, .020, color=SILVER, seg=12, sides=4, kind="vc"), c+UP*.23)]
    # ---- a crooked pole at the north-eastern corner
    pl = V((1.22, 1.07, TOP-.02)); b.append(tube([pl, pl+V((.03, .02, .55)), pl+V((-.02, .02, 1.10)), pl+V((.02, .0, 1.62)), pl+V((-.05, -.02, 1.86))], [.062, .050, .046, .038, .016], bark, 6)); b += [lathe([(.13, 0), (.12, .06), (.06, .10)], pl, lit(SLATEL, 1.1, .8), 7, bevel=0)]
    if "--count" in sys.argv: count(b)
    base = strip_down(join(b, "Base"), -.8); pn, k_ = rag(pl+V((0, .01, 1.42)), .56, .24, base, 28, T=TI/2); idle.update({o: {"rot": v["rot"]+[(t+TI/2, r) for t, r in v["rot"][1:]]} for o, v in k_.items()})
    for j, o in enumerate(k_): A = (13, 22, 28)[j]; fire[o] = {"rot": [(T*k/15, (0, 0, A*(1+.7*math.sin(math.pi*k/15))*math.sin(2*math.pi*k/15-1.2*j))) for k in range(16)]}
    # ---- the line of light he writes: it grows out of its beginning
    mb, mu = MB(), MB(); a = IN0; R = random.Random(3)
    while a < IN1-.02: l = min(R.uniform(.09, .20), IN1-a); q = [(a, INKV+R.uniform(-.012, .012)), (a+l, INKV+R.uniform(-.012, .012))]; stroke(mb, 1, q, .055, "snow", .020); stroke(mu, 1, [(q[0][0]-.012, q[0][1]), (q[1][0]+.012, q[1][1])], .120, "6a35c0", .014); a += l+.045
    p0, p1 = on_page(1, IN0, INKV), on_page(1, IN1, INKV); ink = join([mu.obj(), mb.obj("glow_frost")], "Ink"); away(pivot(ink, p0)); parent(ink, base); run = p1-p0
    # ---- the clerk on the page, behind his line
    at = on_page(1, IN0+.10, INKV+.42, 0)-UP*.005; B, Hd = clerk(); G = lambda L, p=(0, 0, 0): put(put(L, p, (0, 0, 0), CK), at); me = join(G(B), "Clerk"); pivot(me, at); parent(me, base); nk = at+V((0, -.01, .545))*CK; head = pivot(join(put(put(put(Hd, k=CK), rot=(14, 0, 0)), nk, (0, 0, -34)), "ClerkHead"), nk); parent(head, me)
    sh = at+V((.115, -.02, .42))*CK; hand = at+V((.155, -.235, .33))*CK; tip = on_page(1, IN0, INKV, .012); d = (hand-tip).normalized(); el = (sh+hand)/2+V((.11, .06, -.04)); q = [aim(o, tip, d) for o in feather(1.42)]
    q += [tube([sh, el, hand+(el-hand)*.25], [.078, .068, .056], lambda p, n: mul("8a4668", 1.4 if n.z > .3 else 1.0), 6), tube([hand+(el-hand)*.32, hand+(el-hand)*.14], [.062, .062], "f3eefc", 6), ball(.055, hand, plume, detail=1)]; quill = pivot(join(q, "Quill"), sh); parent(quill, me)
    # ---- how he writes: along the line, hopping; at .70 he puts the full stop, and the bill flies off
    T0, T1, REL = .10, .62, .70; KM, KQ, KI, KH = [], [], [], []
    for f in range(round(T*FPS)+1):
        t = f/FPS; u = ease((t-T0)/(T1-T0))*.35+.65*max(0, min(1, (t-T0)/(T1-T0))); back = ease((t-1.10)/.62); g = u*(1-back); hop = abs(math.sin(math.pi*4*min(1, max(0, (t-T0)/(T1-T0)))))*.05+abs(math.sin(math.pi*4*min(1, max(0, (t-1.10)/.62))))*.05
        dot = math.sin(math.pi*max(0, min(1, (t-.62)/.20))); lift = math.sin(math.pi*max(0, min(1, t/.16)))*.6; up_ = ease((t-1.02)/.12)*(1-ease((t-1.64)/.14)); wr = math.sin(2*math.pi*9*t)*(1 if T0 < t < T1 else 0)
        KM.append((t, run*g*.985+UP*(hop+.10*dot-(run.z*g*0)))); KQ.append((t, (4*wr-16*lift-22*up_-(20*math.sin(math.pi*max(0, min(1, (t-.60)/.10))) if t < .70 else 0), 5*wr, 6*wr))); KH.append((t, (-10*dot+8*up_*0, 0, 14*(1 if T0 < t < T1 else 0)*math.sin(math.pi*(t-T0)/(T1-T0))-26*up_)))
        KI.append((t, max(.001, u if t < 1.25 else 1-ease((t-1.25)/.22))))
    fire.update({me: {"loc": KM}, quill: {"rot": KQ}, head: {"rot": KH}, ink: {"scale": KI}}); idle.update({ink: {"scale": [(0, .001), (TI, .001)]}, me: {"scale": [(TI*k/8, (1, 1, 1+.012*math.sin(2*math.pi*k/4))) for k in range(9)]}, quill: {"rot": [(TI*k/16, (2.5*math.sin(2*math.pi*k/8), 1.5*math.sin(2*math.pi*k/4), 0)) for k in range(17)]}, head: {"rot": [(0, (0, 0, 0)), (.7, (0, 0, 0)), (.85, (-12, 0, 24)), (1.5, (-12, 0, 24)), (1.62, (-8, 8, -26)), (2.3, (-8, 8, -26)), (2.45, (0, 0, 0)), (TI, (0, 0, 0))]}})
    empty("Muzzle", p1+UP*.35, base)
    # ---- level 2: silver corners and clasps, a violet ribbon, a lantern on an arm over the book
    L = []
    for x in (-1, 1):
        for y in (-1, 1):
            w = .30; f = lambda a, c_, z: lean(x*(BW+.02-a), y*(BH+.02-c_), z); mb = MB(); z = DZ+.075
            mb.face((f(0, 0, z), f(w, 0, z), f(w*.45, w*.45, z), f(0, w, z)), [mul(SILVER, 1.35), SILVER, mul(SILVER, 1.1), SILVER], UP); mb.face((f(0, 0, z), f(w, 0, z), f(w, 0, DZ-.005), f(0, 0, DZ-.005)), mul(SILVER, .95), (0, y, 0)); mb.face((f(0, 0, z), f(0, w, z), f(0, w, DZ-.005), f(0, 0, DZ-.005)), mul(SILVER, .8), (x, 0, 0)); L.append(mb.obj()); L.append(ball(.040, f(.075, .075, z+.005), "f0f3fb", detail=1))
    for y in (-.45, .45): L += [slab(flat([(BW-.02, y-.09), (BW+.13, y-.09), (BW+.13, y+.09), (BW-.02, y+.09)]), DZ+.005, DZ+.055, lit(SILVER, 1.3, .9), .012)]
    mb = MB(); X = [lean(0, .55, .665), lean(.015, -.4, .665), lean(0, -BH+.06, .660), lean(-.02, -BH-.06, .600), lean(-.02, -DH-.045, .50), lean(.01, -DH-.055, .30), lean(-.02, -DH-.075, .185)]
    for i, (p, q) in enumerate(zip(X, X[1:])): w = V((.058, 0, 0)); [mb.face((p-w, p+w, q+w, q-w), mul("9a6fd8", 1.0+.12*(i % 2)), n) for n in ((0, -.7, .7), (0, .7, -.7))]
    L.append(spare(mb.obj())); hk = pl+V((-.62, -.50, 1.60)); L += [tube([pl+V((0, .01, 1.36)), pl+V((-.18, -.12, 1.62)), pl+V((-.42, -.28, 1.74)), hk+UP*.03], [.034, .034, .028, .020], bark, 5), band(pl+V((-.01, .01, 1.36)), UP, .056, .09, 7)]
    ln = pivot(place(lantern(2.5, "frost", SILVER), hk), hk); idle[ln] = {"rot": [(TI*k/8, (5*math.sin(2*math.pi*k/8), 5*math.sin(2*math.pi*k/8+1.2)-4.66, 0)) for k in range(9)]}; idle[ln]["rot"] = [(t, (a, b_-idle[ln]["rot"][0][1][1]*0, c_)) for t, (a, b_, c_) in idle[ln]["rot"]]; fire[ln] = {"rot": [(T*k/8, (8*math.sin(4*math.pi*k/8)*(1-k/8), 0, 0)) for k in range(9)]}
    if "--count" in sys.argv: count(L)
    lv = join(L, "Lv2"); parent(lv, base); parent(ln, lv)
    # ---- level 3: at the head of the book the ledgers that are already full, a candle on them; a silver raven weighs the left page down
    c = V((-.60, 1.87, TOP-.01)); L = []; z = 0
    for i, (w, d, h, c_, a) in enumerate(((.80, .46, .22, "46306e", -4), (.72, .44, .19, "8a4668", 7), (.74, .42, .21, "4a5f8e", -9), (.60, .40, .17, "6a4a96", 5))): L += shut(w, d, h, c_, c+UP*z, a); z += h
    L += candle(c+V((.12, 0, z)), .26)+candle(c+V((-.10, .05, z)), .17); L += put([lathe([(.13, 0), (.14, .03), (.11, .06)], color=lit(SILVER, 1.35, .9), sides=9, bevel=0)]+silver(trunk_("c9cfde", "e8ecf6", False)+skull(None), (0, 0, -.06), .74), on_page(-1, .17, -.80, 0), (0, -4, 150))
    if "--count" in sys.argv: count(L)
    l3 = join(L, "Lv3"); parent(l3, lv); clip("idle", TI, idle, loop=True); clip("fire", T, fire); tell("ledger_house", foot=foot, lv23=lv, clerk=me); finish_("ledger_house")
def silver(L, at=(0, 0, 0), k=1.0):
    """The same thing cast in silver."""
    for o in put(L, at, (0, 0, 0), k):
        la = o.data.color_attributes["Col"].data
        for p in o.data.polygons:
            c = mul("b9c0d0", 1.35 if p.normal.z > .4 else 1.05 if p.normal.x < .1 else .75)
            for l in p.loop_indices: la[l].color = (*c, 1)
    return L
def shut(w, d, h, c, at, a=0):
    """A closed ledger lying flat: cover, pages, a silver band round its back."""
    f = lit(c, 1.45, 1.0); return put([cbox((w, d, .035), (0, 0, 0), f, ch=0), cbox((w, d, .035), (0, 0, h-.035), f, ch=0), cbox((w-.05, d-.06, h-.06), (0, -.0, .03), lambda p, n: col(PAGE if n.z > .5 else "d9ccae"), ch=0), cbox((w, .04, h), (0, d/2-.01, 0), f, ch=0), cbox((.07, d+.012, h+.012), (-w*.30, 0, -.005), lit(SILVER, 1.3, .9), ch=0), cbox((.07, d+.012, h+.012), (w*.30, 0, -.005), lit(SILVER, 1.3, .9), ch=0)], at, (0, 0, a))
def candle(at, h):
    """A pale candle with a cold flame."""
    at = V(at); return [lathe([(.060, 0), (.052, .03), (.046, h), (.052, h+.01), (0, h-.01)], at, lit("e9e4f2", 1.1, .85), 7, bevel=0), EP.flame(at+UP*(h+.015), UP, .036, .15, .15, "glow_frost", 5, 3)]
def ledger_trim(T):
    m = {}; f_ = lit(SILVER, 1.3, .9)
    # A1: a fat glass pot of red ink at the foot of the desk, red drops on the page above it
    c = V((.95, -1.965, TOP-.01)); r_ = lambda p, n: mul("cc3a34", 1.45 if n.z > .3 else 1.1 if n.x < 0 else .8); mb = MB()
    for a, v, r in ((.52, -.66, .045), (.66, -.80, .065), (.80, -.62, .038), (.86, -.86, .050)): o = on_page(1, a, v, .016); mb.face([o+hx(r, 60*i) for i in range(6)], "cc3a34", UP)
    m["A1"] = [lathe([(.13, 0), (.185, .05), (.195, .20), (.13, .30), (.09, .33), (.09, .37), (.125, .40), (.125, .43), (.085, .43), (.08, .40), (0, .40)], c, r_, 11, bevel=0), torus(.188, .020, c+UP*.21, SILVER, (0, 0, 0), 11, 4, "vc"), torus(.115, .018, c+UP*.415, SILVER, (0, 0, 0), 9, 4, "vc")]+[aim(o, c+V((.02, .02, .36)), (.35, .10, 1)) for o in feather(.80)]+[spare(mb.obj())]
    # B1: the list goes on: over the foot of the page, down the desk, along the floor
    mb = MB(); w = .27; x = .74; X = [on_page(1, .57, -.62, .024), on_page(1, .57, -.99, .026), lean(x, -BH-.05, .70), lean(x, -DH-.05, .53), lean(x, -DH-.10, .34), lean(x+.02, -DH-.16, .185), lean(x+.03, -DH-.23, TOP+.030), lean(x+.03, -DH-.31, TOP+.030)]
    for i, (p, q) in enumerate(zip(X, X[1:])):
        e = V((w, -SH*w, 0)); 
        for s in (1, -1): mb.face((p-e, p+e, q+e, q-e), [mul("f6eed8", .95 if i % 2 else 1.0)]*4 if s > 0 else "b8aa8c", (0, -.6*s, .7*s))
        n = (q-p).cross(e).normalized(); n = n if n.z-n.y > 0 else -n
        for t in ((.25, .70) if (q-p).length > .15 else (.5,)): o = p.lerp(q, t)+n*.008; h = (q-p).normalized()*.018; l = .70 if (i+int(t*4)) % 3 else .45; mb.face((o-e*.75-h, o+e*(l-.05)-h, o+e*(l-.05)+h, o-e*.75+h), INK, n)
    e = V((w, -SH*w, 0)); q = X[-1]+UP*.045; m["B1"] = [spare(mb.obj()), tube([q-e*1.02, q+e*1.02], [.075, .075], lambda p, n: mul("efe4c8", 1.1 if n.z > .2 else .8), 8), tube([q-e*1.16, q+e*1.16], [.030, .030], lit(WOODL, 1.2, .9), 5)]
    # A2: a silver sandglass, tall as the desk
    c = V((.26, -1.77, TOP-.01)); b = [lathe([(.20, z), (.215, z+.02), (.215, z+.055), (.19, z+.075)], c, f_, 9, bevel=0) for z in (0, .74)]+[tube([c+hx(.165, a, .05), c+hx(.165, a, .77)], [.021, .021], f_, 5) for a in (30, 150, 270)]
    b += [lathe([(.03, .07), (.125, .09), (.135, .22), (.09, .33), (.022, .41), (.022, .43), (.09, .51), (.135, .62), (.125, .73), (.03, .75)], c, lambda p, n: mul("c9e4f4", 1.15 if n.x < 0 else .95) if p.z > .62 or .25 < p.z < .46 else mul("9a6fd8", 1.25 if n.x < 0 else .95), 9, bevel=0)]; m["A2"] = b
    # B2: silver in piles at the foot of the desk, some of it on the page
    R = random.Random(6); b = []
    for x, y, n in ((.20, -1.80, 7), (.34, -1.98, 4), (.02, -1.57, 5), (.41, -1.76, 9)):
        for i in range(n): b.append(lathe([(.098, 0), (.104, .012), (.098, .040), (.060, .046), (0, .040)] if i == n-1 else [(.100, 0), (.104, .012), (.096, .042)], (x+R.uniform(-.014, .014), y+R.uniform(-.014, .014), TOP-.01+.045*i), lit(("dfe4f0", "c2c9d8")[i % 2], 1.2, .9), 8, bevel=0))
    for a, v, n in ((.80, -.62, 3), (.62, -.84, 2), (.88, -.84, 5)):
        for i in range(n): b.append(lathe([(.090, 0), (.094, .012), (.090, .042), (0, .040)], on_page(-1, a, v, .0)+UP*.045*i, lit(("dfe4f0", "c2c9d8")[i % 2], 1.2, .9), 8, bevel=0))
    m["B2"] = b
    # A3: the last will, rolled up, a violet ribbon round it and a seal as large as a plate
    p, q = on_page(-1, .10, -.22, .11), on_page(-1, .92, -.22, .11); d = q-p; g = lambda c_, n: mul("f2e6c6", 1.15 if n.z > .3 else .82); b = [tube([p, p+d*.02, p+d*.98, q], [.085, .11, .11, .085], g, 10), tube([p-d*.02, p+d*.001], [.05, .05], "b8a67e", 7), tube([q-d*.001, q+d*.02], [.05, .05], "b8a67e", 7), tube([p+d*.44, p+d*.56], [.118, .118], lit("9a6fd8", 1.2, .85), 10)]
    c = p+d*.50+V((0, -.105, .045)); s = lathe([(.150, 0), (.165, .02), (.150, .045), (.105, .050), (.095, .036), (0, .040)], (0, 0, 0), lit("7a3fc0", 1.45, .85), 11, bevel=0); b += [aim(s, c, (0, -.75, .66))]+[aim(place(o, (0, 0, .045)), c, (0, -.75, .66)) for o in [cbox((.030, .12, .02), color="c9a8f4", ch=0), cbox((.12, .030, .02), color="c9a8f4", ch=0)]]
    for x in (-1, 1): b.append(tube([c, c+V((x*.07, -.10, -.10)), c+V((x*.13, -.18, -.13))], [.030, .028, .020], "9a6fd8", 4))
    m["A3"] = b
    # B3: a silver reading glass on a bent arm; under it the small print is large
    c = on_page(-1, .46, -.52, .30); n = V((0, -.42, 1)).normalized(); r = .33; g = MB(); s, u = V((1, 0, 0)), n.cross(V((1, 0, 0))); P = [c+(s*math.cos(2*math.pi*i/14)+u*math.sin(2*math.pi*i/14))*r for i in range(14)]
    for i in range(14): g.face((P[i], P[(i+1) % 14], c+n*.03), ["d6ebf7", "d6ebf7", "f4fbff"], n)
    for v, L in ((.14, ((-.20, -.02), (.05, .20))), (-.01, ((-.26, -.12), (-.05, .24))), (-.16, ((-.18, .06), (.12, .20)))):
        for a, e in L: g.face([c+s*x+u*(v+y)+n*(.034-.03*(abs(x)/r)) for x, y in ((a, -.035), (e, -.035), (e, .035), (a, .035))], INK, n)
    o = torus(r+.01, .042, color=SILVER, seg=14, sides=5, kind="vc"); aim(o, c, n); base_ = on_page(-1, .05, -.62, .0); b = [spare(g.obj()), o, tube([base_+UP*.02, base_+V((-.04, .02, .24)), base_+V((.06, .06, .34)), c-s*(r+.02)], [.040, .036, .034, .040], f_, 6), lathe([(.15, 0), (.155, .02), (.10, .05), (.04, .08)], base_, f_, 9, bevel=0), tube([c+(s*.8+u*-.6)*(r+.02), c+(s*.8+u*-.6)*(r+.40)], [.045, .055], lit(VIOLET, 1.35, .85), 7), ball(.066, c+(s*.8+u*-.6)*(r+.43), SILVER, detail=1)]; m["B3"] = b; return m
def proj_debt():
    """A letter with a violet seal that flies to the debtor, its front to -Z in Godot; two loose corners beat like wings."""
    mb = MB(); W, L_, z = .20, .27, lambda x: .05*math.cos(x/.20*1.4)
    for u in (1, -1):
        for x0, x1 in ((-W, 0), (0, W)): mb.face([V((x, y, z(x)+.004*u)) for x, y in ((x0, -L_), (x1, -L_), (x1, L_), (x0, L_))], "f6eed8" if u > 0 else "cdbf9c", UP*u)
        for i in range(4): y = .17-.10*i; [mb.face([V((x, y+h, z(x)+.010*u)) for x, h in ((a, -.016), (e, -.016), (e, .016), (a, .016))], INK, UP*u) for a, e in ((-.14, -.01), (.02, .13 if i % 2 else .08))]
    b = [spare(mb.obj()), lathe([(.075, 0), (.085, .012), (.070, .028), (0, .030)], (0, -.20, .045), lit("7a3fc0", 1.5, .9), 9, bevel=0)]; f = MB()
    for s in (-1, 1): [f.face([V((s*x, y, .05+.004*u)) for x, y in ((.01, -.24), (.07, -.25), (.10, -.46), (.05, -.42))], "9a6fd8", UP*u) for u in (1, -1)]
    join(b+[spare(f.obj())], "Debt"); shade_scene(ao=.15, ground=False); export("towers", "proj_debt")
# ================================================================ the Grudge Urn
US = ((.44, .0), (.50, .05), (.47, .10), (.40, .15), (.60, .32), (.755, .56), (.80, .78), (.755, .98), (.62, 1.15), (.44, 1.27), (.365, 1.33), (.355, 1.41), (.43, 1.46), (.43, 1.51), (.37, 1.52))          # its outline: foot, belly, shoulder, mouth
def belly(z):
    """How far the urn reaches out at height z."""
    for (a, x), (b, y) in zip(US, US[1:]):
        if x <= z <= y: return a+(b-a)*(z-x)/(y-x)
    return US[-1][0]
UZ = TOP+.10          # what it stands on
def urn_at(a, z, l=0.0):
    r = belly(z); e = .02; n = hx(1, a)*(1)+UP*-(belly(z+e)-belly(z-e))/(2*e); n.normalize(); return hx(r, a, UZ+z)+n*l, n
def urn_line(mb, L, w, c, l=.008, taper=True):
    """A line [(angle, height)] laid on the urn, thin at its ends. c = colour or two."""
    Q = []
    for (a, z), (b, y) in zip(L, L[1:]): n = max(1, round(max(abs(b-a)/12, abs(y-z)/.10))); Q += [(a+(b-a)*i/n, z+(y-z)*i/n) for i in range(n)]
    Q.append(L[-1]); P = [urn_at(a, z, l) for a, z in Q]; m = len(P)-1; E = []
    for i, (p, n) in enumerate(P): d = (P[min(m, i+1)][0]-P[max(0, i-1)][0]).normalized(); t = d.cross(n).normalized()*w/2*(max(.12, math.sin(math.pi*(i+.35)/(m+.7)))**.6 if taper else 1); E.append((p-t, p+t))
    for i in range(m): mb.face((E[i][0], E[i+1][0], E[i+1][1], E[i][1]), c, P[i][1])
def crack_(a, z, l, seed, up=1, w=.050):
    """One crack that wanders up from (a, z), with two side arms: [(lines, width)]."""
    R = random.Random(seed); L = [(a, z)]; n = 5
    for i in range(n): L.append((L[-1][0]+R.choice((-1, 1))*R.uniform(5, 13), L[-1][1]+up*l/n*R.uniform(.8, 1.2)))
    out = [(L, w)]
    for i in (2, 3): s = 1 if i == 2 else -1; q = L[i]; out.append(([q, (q[0]+s*R.uniform(9, 13), q[1]+l*.10), (q[0]+s*R.uniform(16, 24), q[1]+l*R.uniform(.12, .26))], w*.62))
    return out
CLAY = lambda p, n: mul(mix("4b506c", "574a72", .5+.5*math.sin(3*math.atan2(p.y, p.x))*.6), (1.75 if n.z > .62 else 1.35 if n.z > .25 else 1.05 if n.z > -.1 else .75))
def lid():
    """A heavy stone lid under a pale cloth, tied down with rope: the knot on top. Its underside at the origin."""
    f = lambda p, n: mul("8258bd", 1.35 if n.z > .8 else 1.15 if n.z > .5 else .95 if n.z > .1 else .7); b = [lathe([(.36, -.05), (.44, -.03), (.465, .03), (.44, .10), (.32, .17), (.14, .205), (0, .21)], color=f, sides=14, bevel=0)]; mb = MB(); N = 14
    for i in range(N):          # the cloth hangs down over the rim in points, a pale hem along them
        a0, a1 = 360*i/N, 360*(i+1)/N; am = (a0+a1)/2+3; dz = -.15-.07*(i*5 % 3)/2
        for u in (1, -1):
            A, B, C = hx(.475+.004*u, a0, .03), hx(.475+.004*u, a1, .03), hx(.525+.004*u, am, dz); mb.face((A, B, C), mul("8258bd", 1.1 if i % 2 else .85) if u > 0 else mul(VIOLET, .5), hx(u, am)); o = hx(.006*u, am)
            for P_ in (A, B): mb.face((P_+o, C+o, C+UP*.055+o, P_.lerp(hx(.475, am, .03), .22)+o), LILAC, hx(u, am))
    b.append(spare(mb.obj())); rp = lit(ROPE[0], 1.25, .8); b += [torus(.480, .030, (0, 0, .005), ROPE[0], seg=14, sides=5, kind="vc")]
    for a in (20, 110, 200, 290): b.append(tube([hx(.49, a, .0), hx(.45, a, .115), hx(.32, a, .19), hx(.13, a, .225), hx(.02, a, .245)], [.028]*5, rp, 5))
    b += [ball(.075, (0, 0, .265), rp, (1.15, 1, .8), 1)]
    for s in (-1, 1): b += [place(torus(.085, .024, color=ROPE[0], seg=9, sides=4, kind="vc"), (s*.105, 0, .300), (62, 0, s*18)), tube([(s*.03, -.02, .27), (s*.10, -.12, .28), (s*.16, -.21, .20)], [.026, .024, .020], rp, 5)]
    return b
def label(p, a, w=.17, h=.25, n=3):
    """A paper label on a string, with notes on it: what he said, and when."""
    o = [cbox((w, .012, h), (0, 0, -h), lambda q, m: mul("f3ead0", 1.0 if abs(m.y) > .5 else .8), ch=0), tube([(0, 0, .10), (0, .005, -.01)], [.008, .008], ROPE[0], 3)]; mb = MB()
    for i in range(n): z = -.07-.06*i; x = w*(.32 if i % 2 else .18); mb.face([V((q, .0075, z+y)) for q, y in ((-w*.34, -.011), (x, -.011), (x, .011), (-w*.34, .011))], "b8433e" if i == 1 else INK, (0, 1, 0))
    return [place(q, p, (0, 0, a-90)) for q in o+[spare(mb.obj())]]
def urn_foot():
    """What it stands on: a low step of slate that is the hexagon itself, three stout silver claws."""
    b = [lathe([(.735, TOP-.03), (.735, TOP+.055), (.70, TOP+.09), (0, TOP+.09)], color=lambda p, n: mul(SLATE, 1.45 if n.z > .7 else 1.3 if n.z > .2 else .95), sides=6, bevel=.0)]
    for a in (90, 210, 330): d = hx(1, a); b.append(tube([hx(.36, a, UZ+.12), hx(.56, a, UZ+.17), hx(.66, a, UZ+.06), hx(.72, a, UZ+.01)], [.07, .085, .065, .025], lit(SILVER, 1.25, .75), 6))
    return b
def puff(r, seed, notes=0):
    """A fat puff of ash: lumps grown into each other, dark below, violet grey above; in some of them flies one of his notes."""
    R = random.Random(seed); b = [ball(r*.80, (0, 0, 0), detail=2)]+[ball(r*R.uniform(.46, .62), hx(r*.62, 120*i+R.uniform(0, 50)+60*(i > 2), r*(.05+.42*(i % 2))), detail=1) for i in range(4)]; o = join(b, "puff"); la = o.data.color_attributes["Col"].data; me = o.data
    for l in me.loops: z = me.vertices[l.vertex_index].co.z/r; la[l.index].color = (*mix(mix("26222f", "4d4764", max(0, min(1, z+.75))), "9a92bb", max(0, min(1, (z-.15)/.85))), 1)
    return join([o]+[q for i in range(notes) for q in put(label((0, 0, 0), 0, .20, .26, 2), hx(r*1.02, 200+140*i, r*.35), (R.uniform(-30, 30), R.uniform(-40, 40), 200+140*i))], "puff")
def grudge_urn():
    foot = rfoot("dot", lambda x, y: math.hypot(x, y) < .70); T, TI = 1.8, 3.2; idle, fire = {}, {}; stand_ = parent(join(urn_foot(), "Base"), None) if False else join(urn_foot(), "Base"); at = V((0, 0, UZ))
    # ---- the urn itself (it swells): slate clay, two ears, silver rivets that hold it together, tallies scratched all round
    b = [lathe([(r, z) for r, z in US]+[(.32, 1.48), (.30, 1.34), (0, 1.30)], color=lambda p, n: col("17131f") if p.xy.length < .345 and p.z > 1.29 and (n.z > .5 or n.xy.dot(p.xy) < 0) else CLAY(p, n), sides=18, bevel=0)]; b[0].data.transform(Matrix.Translation(at)); b[0].data.set_sharp_from_angle(angle=math.radians(50))
    for s in (0, 180): q = lambda r, z: hx(r, s, UZ+z); b.append(tube([q(.58, 1.12), q(.80, 1.24), q(.94, 1.13), q(.95, .96), q(.78, .85)], [.055, .062, .060, .055, .045], lit("5f6488", 1.6, .85), 7))
    mb = MB(); R = random.Random(5); LT, DK = "d8dcec", "20203a"
    for i in range(6):          # five strokes a grudge, all the way round, two rows
        for q, z in ((0, .90), (3, 1.075)):
            a0 = 60*i+24+q
            for j in range(4): x = a0+(5.6 if z < 1 else 6.6)*j; urn_line(mb, [(x+R.uniform(-.8, .8), z-.06), (x+R.uniform(-.8, .8), z+.06)], .024, LT, .006, False)
            if (i, q) not in ((1, 3), (4, 0), (5, 3)): urn_line(mb, [(a0-4, z-.05+.03*(i % 2)), (a0+22, z+.05-.03*(i % 2))], .024, LT, .009, False)
    G = [MB() for _ in range(4)]; CUT = (.34, .60, .80, .985, 1.24)
    for i in range(6):          # six cracks from foot to neck: a dark rim on the urn, the light in them in four parts, one for each quarter
        a = 60*i+(4, -3, 2, -4, 3, -2)[i]; L = [(a+R.uniform(-3, 3), CUT[0]+.04*(i % 3))]
        for j in range(4):
            z0, z1 = L[-1][1], CUT[j+1]-(.07*(i % 2) if j == 3 else 0); seg = [L[-1]]+[(a+(1 if (j*2+k+i) % 2 else -1)*R.uniform(3.5, 7.5), z0+(z1-z0)*(k+1)/2) for k in range(2)]; L = seg; w = (.060, .066, .058, .046)[j]
            arm = [seg[1], (seg[1][0]+(9 if (j+i) % 2 else -9), seg[1][1]+.055), (seg[1][0]+(14 if (j+i) % 2 else -14), seg[1][1]+(.035 if j != 2 else .09))]
            for l, v in ((seg, w), (arm, w*.6)): urn_line(mb, l, v*2.0, DK, .004, v < w); urn_line(G[j], l, v, "snow", .011, v < w)
    full = [g.obj("glow_frost", "Full%d" % (i+1)) for i, g in enumerate(G)]
    b.append(spare(mb.obj()))
    for i, z in ((4, .70), (5, .94), (0, .66), (1, .92), (2, .72), (3, 1.0), (4, 1.12)):          # silver clamps across the cracks: somebody has mended it, and not kindly
        a = 60*i; p, n = urn_at(a, z, .012); s = n.cross(UP).normalized(); v = n.cross(s); m_ = Matrix((s, v, n)).transposed().to_4x4(); o = cbox((.20, .055, .024), color=lit(SILVER, 1.3, .85), ch=0); o.data.transform(Matrix.Translation(p) @ m_); b.append(o); b += [ball(.026, p+s*.07*q+n*.022, "eef1fa", detail=1) for q in (-1, 1)]
    if "--count" in sys.argv: count(b)
    urn = pivot(join(b, "Urn"), at); parent(urn, stand_); [parent(pivot(o, at), urn) for o in full]
    # ---- the lid, a label hangs from its rope; the rag on a crooked stick beside
    zt = UZ+1.51; ld = pivot(join(put(lid()+label((0, 0, 0), 270, n=3) if False else lid(), (0, 0, zt)), "Lid"), (0, 0, zt)); parent(ld, urn); p, n = urn_at(302, 1.18, .12); tg = join(label(p, 300, .20, .29), "Label"); pivot(tg, p+UP*.10); parent(tg, ld)
    st = V((-.58, .50, TOP)); b = [tube([st, st+V((-.02, .03, .8)), st+V((.03, .0, 1.6)), st+V((-.02, .02, 2.05))], [.040, .034, .028, .014], bark, 5)]; pole = join(b, "Pole"); parent(pole, stand_); pn, k_ = rag(st+V((0, .02, 1.94)), .48, .22, stand_, 200, T=TI/2); idle.update({o: {"rot": v["rot"]+[(t+TI/2, r) for t, r in v["rot"][1:]]} for o, v in k_.items()})
    for j, o in enumerate(k_): A = (13, 22, 28)[j]; fire[o] = {"rot": [(T*k/15, (0, 0, A*(1+1.4*math.sin(math.pi*k/15))*math.sin(2*math.pi*k/15-1.2*j))) for k in range(16)]}
    # ---- what comes out: black ash in fat puffs, gone while it rests; the great cloud is the game's
    REL = .40; R = random.Random(2)
    for i in range(7):
        a = 360*i/6 if i < 6 else 0; r0 = .17 if i < 6 else 0; c = hx(r0, a, UZ+1.42); o = place(puff(.27 if i < 6 else .36, i+1, (1, 0, 1, 0, 0, 1, 0)[i]), c); o.name = o.data.name = "Ash%d" % (i+1); away(pivot(o, c)); parent(o, stand_); idle[o] = {"scale": [(0, .001), (TI, .001)]}; S, L = [], []
        for f in range(round(T*FPS)+1):
            t = f/FPS; u = max(0, min(1, (t-REL+.03)/(.80+.05*(i % 3)))); g = 1-(1-u)**3; S.append((t, .001 if u <= 0 or u >= 1 else max(.001, (.35+1.05*g)*(1-ease((u-.55)/.45))))); L.append((t, hx((.95 if i < 6 else 0)*g, a, (.62 if i < 6 else 1.15)*g+(.25*math.sin(math.pi*u) if i < 6 else 0))))
        fire[o] = {"scale": S, "loc": L, "rot": [(0, (0, 0, 0)), (REL-.03, (0, 0, 0)), (REL+.85, (0, 0, 150*(1 if i % 2 else -1))), (T, (0, 0, 150*(1 if i % 2 else -1)))]}
    # ---- the blow: it holds its breath, trembles, and then it says everything at once
    KU, KR, KL, KLR, KT = [], [], [], [], []
    for f in range(round(T*FPS)+1):
        t = f/FPS; sw = ease(t/.34) if t < REL else max(0, 1-(t-REL)/.10); sq = math.exp(-(t-REL)*5)*math.cos((t-REL)*22) if t >= REL else 0; e = .10*sw-.13*sq*(t >= REL); shake = sw*(t < REL)*math.sin(2*math.pi*11*t)
        KU.append((t, (1+.09*sw+.05*sq, 1+.09*sw+.05*sq, 1-.05*sw+(-.10*sq if t >= REL else 0)))); KR.append((t, (1.6*shake, 2.2*shake, 0)))
        u = (t-REL)/.80; h = 1.35*(1-(2*max(0, min(1, u))-1)**2) if 0 < u < 1 else 0; w = (t-REL-.80); rat = math.exp(-w*7)*abs(math.sin(w*16)) if w > 0 else 0; h += .10*rat if w > 0 else .05*sw*abs(math.sin(2*math.pi*7*t))*(t < REL)
        KL.append((t, (.05*math.sin(math.pi*max(0, min(1, u))), 0, h))); sp = ease(u) if 0 < u < 1 else (0 if u <= 0 else 1); KLR.append((t, (26*math.sin(2*math.pi*sp)+7*rat, 14*math.sin(math.pi*sp)+6*rat, 0))); KT.append((t, (0, 10*math.sin(9*t)*math.exp(-abs(t-.9)*2)*(0 if t < .05 or t > 1.75 else 1), 0)))
    KU[0] = KU[-1] = (KU[0][0], (1, 1, 1)); KU[-1] = (T, (1, 1, 1)); KL[-1] = (T, (0, 0, 0)); KLR[-1] = (T, (0, 0, 0)); fire.update({urn: {"scale": KU, "rot": KR}, ld: {"loc": KL, "rot": KLR}, tg: {"rot": KT}})
    idle.update({urn: {"scale": [(TI*k/16, (1+.008*math.sin(2*math.pi*k/8), 1+.008*math.sin(2*math.pi*k/8), 1-.006*math.sin(2*math.pi*k/8))) for k in range(17)]}, ld: {"loc": [(0, (0, 0, 0)), (1.9, (0, 0, 0)), (1.97, (0, 0, .035)), (2.05, (0, 0, 0)), (2.12, (0, 0, .025)), (2.2, (0, 0, 0)), (TI, (0, 0, 0))], "rot": [(0, (0, 0, 0)), (1.9, (0, 0, 0)), (1.97, (2.5, 2, 0)), (2.05, (0, 0, 0)), (2.12, (-2, 1, 0)), (2.2, (0, 0, 0)), (TI, (0, 0, 0))]}, tg: {"rot": [(TI*k/8, (0, 5*math.sin(2*math.pi*k/8), 0)) for k in range(9)]}}); empty("Muzzle", (0, 0, UZ+1.55), stand_)
    # ---- level 2: two bands of silver round the belly, a kerb of small pale candles; level 3: a wreath of black feathers round its neck, a silver chain with labels
    L = []
    for z, h in ((.785, .075), (1.25, .05)):
        mb = MB(); f = lambda i, q, o: hx(belly(z+q)+o, 20*i, UZ+z+q)
        for i in range(18):
            for (q, o), (q1, o1), k in (((-h/2, 0), (-h/2, .024), .7), ((-h/2, .024), (h/2, .024), 1.1), ((h/2, .024), (h/2, -.01), 1.45)): mb.face((f(i, q, o), f(i+1, q, o), f(i+1, q1, o1), f(i, q1, o1)), mul(SILVER, k*(1.1 if 180 < 20*i < 330 else .95)), hx(1, 20*i+10, 0)+UP*(q1+q)*9)
        L.append(mb.obj()); L += [ball(.036, hx(belly(z)+.030, a, UZ+z), "f0f3fb", detail=1) for a in range(15, 375, 45 if z < 1 else 90)]
    c_ = [hx(.80, a, TOP-.01) for a in (240, 300, 0, 60, 120)]
    for i, p in enumerate(c_): L += candle(p, (.24, .15, .20, .15, .17)[i])
    if "--count" in sys.argv: count(L)
    lv = join(L, "Lv2"); parent(lv, stand_); L = []; mb = MB()
    for i in range(20):
        a = 18*i; p = hx(.40, a, UZ+1.36); d = (hx(1, a+(7 if i % 2 else -5))+UP*(-.62 if i % 2 else -.42)).normalized(); s = d.cross(UP).normalized()*.085; l = .36 if i % 2 else .30; u = s.cross(d).normalized(); u = u if u.z > 0 else -u; m = p+d*l*.55+u*.05; e = p+d*l
        mb.face((p-s*.5, m-s, e, m), mul(FEATHER, 1.2), u); mb.face((p-s*.5, m, e, m+s, p+s*.5), [mul(FEATHER, 1.5), mul(FEATHER, 1.6), mul(FEATHER, 3.0), mul(FEATHER, 2.2), mul(FEATHER, 1.5)], u)
    L += [spare(mb.obj()), torus(.41, .042, (0, 0, UZ+1.38), SILVER, seg=16, sides=5, kind="vc")]
    for i in range(5): a = 72*i+18; p, n = urn_at(a, 1.06, .12); L += [q for q in label(p+UP*.12, a, .15, .22, 2)] if i != 4 else []
    if "--count" in sys.argv: count(L)
    l3 = join(L, "Lv3"); parent(l3, lv); clip("idle", TI, idle, loop=True); clip("fire", T, fire); tell("grudge_urn", foot=foot, lv23=lv, lid=ld, ash=[o for o in stand_.children if o.name == "Ash1"][0]); finish_("grudge_urn", ao=.38)
def urn_trim(T):
    m = {}; f_ = lit(SILVER, 1.3, .85)
    # A1: a heap of black ash at the south-eastern foot, live embers in it, a small shovel
    c = hx(.66, 331, TOP-.02); R = random.Random(3); b = [lathe([(.26, 0), (.235, .07), (.16, .17), (.07, .24), (0, .26)], c, lambda p, n: mul("3b3750", 1.7 if n.z > .6 else 1.0), 9, bevel=0)]; b[0].data.transform(Matrix.Translation(c) @ Matrix.Diagonal((1, .85, 1, 1)) @ Matrix.Translation(-c))
    for i in range(7): a = 51*i; b.append(ball(.036, c+hx(.14+.05*(i % 2), a, .135-.045*(i % 2)), "snow", detail=1, kind="glow_frost"))
    d = V((.35, -.10, 1)).normalized(); b += [tube([c+V((.02, -.05, .12)), c+V((.02, -.05, .12))+d*.42], [.020, .018], lit(WOODL, 1.25, .85), 5), tube([c+V((.02, -.05, .12))+d*.41, c+V((.02, -.05, .12))+d*.46], [.030, .030], f_, 5)]; m["A1"] = b
    # B1: a small raven sits on the ear of the urn and whispers behind his wing: did it hear what they said about it?
    q = hx(.88, 180, UZ+1.235); k = .98; h = 12; b = put(put(trunk_("b8607e", "f3eefc")+put(put(skull("cap"), rot=(6, 0, 0)), (0, .150, .430)), k=k), q, (0, 0, h-90))
    mb = MB(); W_ = lambda x, y, z: q+R3(h-90, "Z") @ V((x, y, z))*k; w0 = W_(-.13, .06, .37); side = R3(h-90, "Z") @ V((-1, 0, .35))
    for i in range(4): e = W_(-.175+.01*i, .43-.06*i, .57-.095*i); m1, m2 = w0.lerp(e, .62)+UP*.055, w0.lerp(e, .5)-UP*.045; [mb.face((w0-UP*.03*i, m1, e, m2), [mul(FEATHER, v*u_) for v in (1.5, 2.4, 2.8, 1.5)], side*u) for u, u_ in ((1, 1), (-1, .6))]
    b.append(spare(mb.obj())); m["B1_Urn"] = b
    # A2: silver bellows on the east side, their nozzle in the urn's foot
    c = hx(.73, 184, TOP-.03); d = hx(1, 278); s = hx(1, 188); b = []
    for z, k in ((.05, 1.0), (.27, 1.0)):
        O = [(-.24, -.05), (-.10, -.16), (.10, -.12), (.20, -.035), (.20, .035), (.10, .12), (-.10, .16), (-.24, .05)]; g = slab([((c+d*x+s*y).x, (c+d*x+s*y).y) for x, y in O], c.z+z+(.0 if z < .1 else 0), c.z+z+.045, lit("9b8290" if z < .1 else "a58a98", 1.3, .85), .01); b.append(g)
    mb = MB(); O = [(-.21, -.04), (-.10, -.14), (.10, -.10), (.18, -.03), (.18, .03), (.10, .10), (-.10, .14), (-.21, .04)]
    for j in range(4):
        k0, k1 = (1, .82, 1, .82, 1)[j:j+2]
        for i in range(8): p, q = O[i], O[(i+1) % 8]; z0, z1 = c.z+.09+.046*j, c.z+.09+.046*(j+1); f = lambda o, k, z: V(((c+d*o[0]*k+s*o[1]*k).x, (c+d*o[0]*k+s*o[1]*k).y, z)); mb.face((f(p, k0, z0), f(q, k0, z0), f(q, k1, z1), f(p, k1, z1)), mul(VIOLET, 1.35 if j % 2 else .95), d*(p[0]+q[0])+s*(p[1]+q[1]))
    b += [spare(mb.obj()), tube([c+d*.17+UP*.17, c+d*.28+UP*.17-s*.02, c+d*.30+UP*.17-s*.14, c+d*.24+UP*.17-s*.27], [.050, .036, .030, .026], f_, 7), tube([c-d*.20+UP*.30, c-d*.36+UP*.34], [.030, .036], lit(WOODL, 1.3, .9), 6), tube([c-d*.20+UP*.07, c-d*.38+UP*.05], [.030, .036], lit(WOODL, 1.3, .9), 6)]; m["A2"] = b
    # B2: three silver spouts on its shoulder, open like flowers
    b = []
    for a in (270, 30, 150):
        p, n = urn_at(a, 1.06); d = (n+UP*.55).normalized(); o = lathe([(.12, -.05), (.105, .05), (.075, .17), (.090, .27), (.165, .36), (.175, .385), (.145, .385), (.07, .29), (0, .25)], color=lambda q, m_: col("17131f") if q.z > .24 and q.xy.length < .146 and m_.z > 0 and q.z < .384 else mul(SILVER, 1.4 if m_.z > .4 else 1.1 if m_.x < 0 else .85), sides=9, bevel=0); b += [aim(o, p, d), aim(torus(.125, .024, color="f0f3fb", seg=10, sides=4, kind="vc"), p+d*.015, d)]
    m["B2_Urn"] = b
    # A3: two small sealed jars with labels: older grudges, kept apart
    b = []
    for a, k, c in ((254, .74, "8a6fb8"), (286, .60, "a05a78")):
        p = hx(.71, a, TOP-.01); b += put([lathe([(.10, 0), (.12, .03), (.185, .13), (.19, .22), (.12, .32), (.10, .35), (.13, .38), (.13, .40), (0, .40)], color=lit(c, 1.5, .9), sides=10, bevel=0), lathe([(.145, .375), (.150, .40), (.10, .46), (0, .48)], color=lit("e8dff6", 1.1, .8), sides=9, bevel=0), torus(.135, .018, (0, 0, .375), ROPE[0], seg=9, sides=4, kind="vc")]+label((0, -.215, .30), 270, .13, .17, 2), p, (0, 0, a-270), k)
    m["A3"] = b
    # B3: a silver bell on the lid, in the loop of the rope; it has the last word
    b = [tube([(-.17, 0, .22), (-.16, 0, .50), (0, 0, .62), (.16, 0, .50), (.17, 0, .22)], [.034, .034, .034, .034, .034], bark, 6), lathe([(.150, .30), (.158, .315), (.115, .38), (.095, .48), (.055, .53), (0, .54)], color=lit("dfe4f0", 1.25, .8), sides=11, bevel=0), ball(.036, (0, 0, .285), "33304a", detail=1), torus(.15, .016, (0, 0, .322), VIOLET, seg=11, sides=4, kind="vc"), tube([(0, 0, .53), (0, 0, .61)], [.018, .018], f_, 4)]
    m["B3_Lid"] = put(b, (0, 0, UZ+1.51), (0, 0, 25)); return m
BUILD = dict(roost_tree=roost_tree, proj_raven=proj_raven, ledger_house=ledger_house, proj_debt=proj_debt, grudge_urn=grudge_urn)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(BUILD))
    for n in only: RND.seed(7); reset(); BUILD[n]()
