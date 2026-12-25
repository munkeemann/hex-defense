"""Three towers that belong to nobody: honest oak, rope, fieldstone, cream cloth, a little bronze.
    python art/build.py sw10.py --only=giant_slingshot,round_stone,war_drum,hound_kennels,hound
    python art/build.py trim_a.py --only=giant_slingshot --check     its six upgrade parts (TRIMS below)
    python art/build.py look.py --out=x "--put=giant_slingshot@0,0+3^aba" --span=7 --anim=fire --times=0,.1,.17,.3,.9
Giant Slingshot: one forked branch lies on its four hexagons, the stem to the south, the prongs rise over the two in the north. It waits loaded.
Parts that stretch (BandL, BandR, Haul) are made one unit long along +Y and carry their turn and length as a rest pose (REST), in the .glb too."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big
import kit, units as U, engines_parts as EP
OAK, OAKD, OAKL, PEEL = "8f5f33", "62422a", "bd8a54", "a8733f"
SAND, OCHRE, CREAM, BRONZE = "eaddb9", "c98d3c", "f3ead4", "c08a45"
FIELD = "b9b3a8"          # fieldstone
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
sm = lambda a, b, t: (lambda x: x*x*(3-2*x))(max(0, min(1, (t-a)/(b-a))))
def put(L, at=(0, 0, 0), rot=(0, 0, 0), k=1.0): return [place(o, at, rot, k if isinstance(k, tuple) else (k,)*3) for o in L if o]
lit = lambda c, a=1.2, b=.86: (lambda p, n: mul(c, a if n.z > .25 else b))
def part(L, name, at=(0, 0, 0), par=None):
    o = join([x for x in L if x], name); pivot(o, at); return parent(o, par) if par else o
def count(o): return (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(count(c) for c in o.children)
def neutral_foot(shape, front=None, hide=None):
    """The paving, its blue stones made plain oak and its gold arrow cream: this tower is nobody's."""
    o = pave(shape, front=front, hide=hide); la = o.data.color_attributes["Col"].data
    for p in o.data.polygons:
        metal = o.data.materials[p.material_index].name.startswith("metal")
        for l in p.loop_indices:
            c = la[l].color
            if metal: la[l].color = (*col("f0dfae"), 1)
            elif c[2] > c[0]*1.8: la[l].color = (*mul(OAK, 1.15 if c[2] > .5 else .85), 1)
    for i, m in enumerate(o.data.materials):
        if m.name.startswith("metal"): o.data.materials[i] = mat("vc")
    return o
# ---------------------------------------------------------------- parts that stretch
REST = {}; _kitpose = kit.pose
def _pose(name=None, t=0.0):
    _kitpose(name, t)
    if name is None: rested()
kit.pose = _pose
def rested():
    for o, (r, s) in REST.items(): o.rotation_mode = "XYZ"; o.rotation_euler = r; o.scale = s
    bpy.context.view_layer.update()
def reach(p, q, last=None):
    """Turn and scale that lay a thing one unit long along +Y from p to q."""
    d = V(q)-V(p); r = V((0, 1, 0)).rotation_difference(d.normalized()); e = r.to_euler("XYZ", last) if last else r.to_euler("XYZ"); return e, (1, d.length, 1)
def stretch(L, name, p, q, par): o = join(L, name); o.location = p; parent(o, par); REST[o] = reach(p, q); return o
def stretch_keys(ts, p, qs):
    rot, sc, last = [], [], None
    for t, q in zip(ts, qs): last, s = reach(p, q, last); rot.append((t, [math.degrees(a) for a in last])); sc.append((t, s))
    return {"rot": rot, "scale": sc}
def twist(r, n=8, sides=6):
    """A rope one unit long along +Y: light and dark turns."""
    o = tube([(0, i/n, 0) for i in range(n+1)], r, "marble", sides); la = o.data.color_attributes["Col"].data
    for i, p in enumerate(o.data.polygons):
        c = mul(ROPE[(i//sides+(i % sides)//2) % 2], 1.18 if p.normal.z > .2 else .95)
        for l in p.loop_indices: la[l].color = (*c, 1)
    return o
# ---------------------------------------------------------------- timber and cloth
def sawn(p, d, r, seed=1, sides=12, c="e3ba7c"):
    """The sawn face of a log: pale wood, two year rings, a dark crack, a rim of bark."""
    mb = MB(); R = random.Random(seed); P = lambda k, i, z: V((math.cos(2*math.pi*i/sides)*r*k, math.sin(2*math.pi*i/sides)*r*k, z)); L = [(1.0, 0, PEEL), (.90, .028, c), (.68, .030, mul(c, .80)), (.60, .030, c), (.36, .032, mul(c, .80)), (.29, .032, c)]
    for (k0, z0, _), (k1, z1, c1) in zip(L, L[1:]):
        for i in range(sides): mb.face((P(k0, i, z0), P(k0, i+1, z0), P(k1, i+1, z1), P(k1, i, z1)), mul(c1, 1.05 if i % 2 else .97), UP)
    mb.face([P(.29, i, .032) for i in range(sides)], mul(c, 1.05), UP); a = R.uniform(0, 6)
    for a in (a, a+2.4): e, s = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); mb.face([e*r*.12+UP*.036, e*r*.9+s*r*.055+UP*.034, e*r*.9-s*r*.055+UP*.034], "6b4527", UP)
    return aim(spare(mb.obj()), p, d)
def wood(c=PEEL, seed=1, f=(3.0, 1.2, 3.0), dark=.62):
    """Paint for a sculpted log: warm above, dark below, long streaks along Y."""
    return lambda p, n: mul(c, (1.0+.34*max(-.9, n.z) if n.z > -.2 else dark)*(1+.13*(1 if noise.noise(V((p.x*f[0]*2.4, p.y*f[1]*.8, p.z*f[2]*2.4+seed))) > .06 else -1)))
def ring_on(p, d, r, c="iron", h=.07, sides=12, riv=6, D=.022): return aim(hoop(r, -h/2, h, sides, riv, c, D), p, d)
def sleeve(P, r, c, k=1.0, sides=10): return tube(P, [q*k for q in r], c, sides)
def flag(w, h, s=1): return cloth(w, h, SAND, OCHRE, .10, .018, False, False, 3+s)
# ================================================================ the slingshot
BR = [V((0, -.20, .60)), V((.50, .14, .66)), V((1.02, .47, .86)), V((1.40, .75, 1.32)), V((1.58, .92, 2.02))]; BRR = [.33, .31, .275, .235, .20]          # the right prong and how thick it is
WN = V((0, -1.88, 1.30)); PCH = V((0, -.98, 1.30)); RS = .27          # the winch, the pouch as it waits, the stone
def on(t, s=1):
    """A point t (0..1) along a prong, its direction, its thickness."""
    x = t*(len(BR)-1); i = min(int(x), len(BR)-2); u = x-i; a, b, c, d = BR[max(0, i-1)], BR[i], BR[i+1], BR[min(len(BR)-1, i+2)]
    p = (b*2+(c-a)*u+(a*2-b*5+c*4-d)*u*u+(b*3-a-c*3+d)*u**3)*.5; e = (c-a+(a*2-b*5+c*4-d)*2*u+(b*3-a-c*3+d)*3*u*u).normalized(); r = BRR[i]*(1-u)+BRR[i+1]*u; f = V((s, 1, 1)); return V(p*f), V(e*f), r
TIE = lambda s: on(.90, s)[0]+V((-s*.10, -.12, 0))          # where a band is tied
EAR = lambda s: V((s*.25, .06, .05))          # where it holds the pouch
def boulder_(r, seed=1, c="c2b8a6"):
    """A round fieldstone, hewn in broad planes."""
    return EP.planes(ball(r, (0, 0, 0), c, (1, 1, .97), 2, .13, seed), lambda p, n: mul(c, 1.10 if n.z > .45 else .95 if n.z > -.1 else .72), 17)
def sling():
    REST.clear(); foot = neutral_foot("giant_slingshot"); b = []; idle, fire = {}, {}; T, TI = 1.7, 2.4
    # ---- the branch: one skin over stem and both prongs
    L = [tube([(0, -2.40, .60), (0, -1.8, .57), (0, -1.1, .57), (0, -.45, .60), (0, -.02, .63)], [.375, .355, .345, .37, .35], sides=12)]
    for s in (-1, 1): Q = [on(i/9, s) for i in range(10)]; L.append(tube([q[0] for q in Q], [q[2] for q in Q], sides=10))
    L += [ball(.17, (.31, -1.42, .66), detail=2), ball(.15, (-1.10, .30, .92), detail=2)]          # two knots, where twigs were cut
    b.append(fuse(L, .055, wood(), 980, 4)); b += [sawn((0, -2.40, .60), (0, -1, .03), .375, 2)]+[sawn(on(1, s)[0]-on(1, s)[1]*.01, on(1, s)[1], .200, 5+s, 10) for s in (-1, 1)]
    b += [sawn((.455, -1.44, .695), (1, -.1, .25), .095, 9, 8)]
    # ---- a twig that still has leaves
    tw = [V((-1.12, .27, 1.02)), V((-1.20, .10, 1.25)), V((-1.36, .02, 1.42))]; b.append(tube(tw, [.045, .032, .014], PEEL, 5)); lv = MB(); R = random.Random(4)
    for i in range(9): t = .25+.75*i/8; p = tw[0].lerp(tw[1], t*2) if t < .5 else tw[1].lerp(tw[2], t*2-1); a = 2.4*i; leaf(lv, p, (UP+hx(.5, i*80)).normalized(), hx(1, i*137, .25), .15, tone("6fa03c", .16, .8, R))
    b.append(spare(lv.obj()))
    # ---- what it lies on: fieldstones under each arm, wedges by the stem
    for s in (-1, 1):
        for x, y, w, d, h, a in ((1.12, .52, .50, .56, .44, 28), (1.62, .84, .52, .54, .50, 20), (1.52, 1.22, .34, .30, .24, 50), (1.95, .72, .30, .34, .22, 5)): b.append(hewn(w, d, h, (s*x, y, TOP-.03), FIELD, (0, 0, s*a), .10, .84, .045, int(x*50+s)))
        for x, y, w, d, h, a in ((.47, -.62, .30, .46, .34, 6), (.44, -1.25, .26, .34, .27, -8)): b.append(hewn(w, d, h, (s*x, y, TOP-.03), FIELD, (0, 0, s*a), .10, .80, .04, int(y*90+s)))
    # ---- ropes: over the stem to pegs, round the fork
    for y in (-1.02,):
        A = [V((x, y, z)) for x, z in ((-.74, .20), (-.40, .74), (-.24, .905), (0, .965), (.24, .905), (.40, .74), (.74, .20))]
        for o in (-.045, .045): b.append(tube([p+V((0, o, 0)) for p in A], .036, lit(ROPE[0], 1.12, .85), 5))
        for s in (-1, 1): b.append(tube([(s*.70, y, .06), (s*.82, y, .36)], [.055, .060], lit(OAKL, 1.2, .85), 6))
    for s in (-1, 1): p, d, r = on(.90, s); b += [aim(lash((0, 0, 0), UP, r+.005, 3, .075, 8), p, d)]; p, d, r = on(.30, s); b.append(aim(lash((0, 0, 0), UP, r+.03, 2, .060, 8), p, d))
    # ---- the winch: two trestles astride the stem
    for s in (-1, 1):
        x = s*.57
        for dy in (-.34, .34): b.append(beam((x+s*.05, WN.y+dy, TOP-.02), (x, WN.y+dy*.10, WN.z+.14), .105, None, OAK, (1, 0, 0), 1, False, int(dy*9+s)))
        b += [beam((x+s*.03, WN.y-.27, .52), (x+s*.03, WN.y+.27, .52), .07, None, OAKD, cuts=0, rings=False, seed=2), cbox((.15, .17, .17), (x, WN.y, WN.z-.085), lit("4a4d58", 1.5, .9), ch=.02, kind="metal")]
    base = strip_down(join(b, "Base"), -.85)
    # ---- the drum of the winch, a cross of handles on both ends
    w = [aim(cyl(.120, .92, sides=9, bevel=0, color=lambda p, n: mul(OAKL, 1.0 if abs(n.z) > .7 else .92)), WN-V((.46, 0, 0)), (1, 0, 0))]+[aim(lash((0, 0, 0), UP, .125, 5, .060, 9), WN, (1, 0, 0)), aim(cyl(.045, 1.40, color="iron", sides=6, bevel=0, kind="metal"), WN-V((.70, 0, 0)), (1, 0, 0))]
    for s in (-1, 1):
        for a in (20, 110): q = V((0, math.cos(math.radians(a)), math.sin(math.radians(a))))*.27; w.append(tube([WN+V((s*.68, 0, 0))-q, WN+V((s*.68, 0, 0))+q], .030, lit(OAKL, 1.15, .85), 5))
    winch = part(w, "Winch", WN, base)
    # ---- the pouch of leather, the stone in it, the bands, the rope to the winch
    LE = lambda p, n: mul("7a4a2b", 1.35 if n.z > .5 else 1.0 if n.z > -.2 else .7); cup = []; N = 12; mb = MB(); rows = [(.02, -1), (.62, -.80), (.92, -.42), (1.0, 0), (1.06, .16)]
    for (r0, z0), (r1, z1) in zip(rows, rows[1:]):
        for i in range(N):
            q = lambda i, r, z: V((math.cos(2*math.pi*i/N)*r*.33, math.sin(2*math.pi*i/N)*r*.33, z*.31+(.07*math.cos(2*math.pi*i/N)**2 if z > -.3 else 0))); F = (q(i, r0, z0), q(i+1, r0, z0), q(i+1, r1, z1), q(i, r1, z1)); o = (F[0]+F[2])*.5; edge_ = z1 > .1
            mb.face(F, mul("b5824a" if edge_ else "7d4d2d", 1.12 if i % 2 else .95), o); mb.face([f*.95 for f in F], mul("5a3822", .9), -o)
    cup = [spare(mb.obj())]+[tube([V((s*.30, .0, .02)), V((s*.34, .05, .06))], [.055, .05], lit(ROPE[1]), 6) for s in (-1, 1)]
    pouch = part(put(cup, PCH, (38, 0, 0)), "Pouch", PCH, base); stone_ = part(put([boulder_(RS, 3)], PCH+V((0, .03, .06))), "Stone", PCH+V((0, .03, .06)), pouch)
    bands = {s: stretch([twist(.050, 9)], "Band"+("R" if s > 0 else "L"), TIE(s), PCH+EAR(s), base) for s in (-1, 1)}; HK = WN+V((0, .0, .15)); BK = V((0, -.27, -.03)); haul = stretch([twist(.034, 6, 5)], "Haul", HK, PCH+BK, base)
    # ---- how it shoots
    def at(t):
        K = [(0, PCH), (.05, PCH+V((0, -.07, 0))), (.17, V((0, .95, 1.93))), (.23, V((0, 1.38, 1.98))), (.37, V((0, .52, 1.42))), (.52, V((0, .92, 1.30))), (.68, V((0, .68, 1.24))), (.84, V((0, .76, 1.24))), (1.10, V((0, .30, 1.22))), (1.50, PCH+V((0, -.02, 0))), (1.7, PCH)]
        for (a, p), (c, q) in zip(K, K[1:]):
            if t <= c: u = (t-a)/(c-a); return p.lerp(q, u if a in (.05, .17) else u*u*(3-2*u))
        return PCH
    ts = [i/30 for i in range(round(T*30)+1)]; ps = [at(t) for t in ts]; fire[pouch] = {"loc": [(t, p-PCH) for t, p in zip(ts, ps)], "rot": [(t, ((-46*sm(.17, .40, t)*(1-sm(.95, 1.45, t))), 0, 0)) for t in ts]}
    fire[stone_] = {"scale": [(0, 1), (.166, 1), (.20, .001), (1.03, .001), (1.10, 1.12), (1.17, 1), (T, 1)]}
    for s in (-1, 1): fire[bands[s]] = stretch_keys(ts, TIE(s), [p+EAR(s) for p in ps])
    fire[haul] = stretch_keys(ts, HK, [p+BK for p in ps]); fire[winch] = {"rot": [(t, (-1080*(sm(.03, .50, t)-sm(.84, 1.52, t)), 0, 0)) for t in ts]}
    ti = [TI*k/16 for k in range(17)]; pi_ = [PCH+V((0, -.022*math.sin(2*math.pi*k/16), .012*math.sin(4*math.pi*k/16))) for k in range(17)]; idle[pouch] = {"loc": [(t, p-PCH) for t, p in zip(ti, pi_)]}; idle[winch] = {"rot": [(t, (5*math.sin(2*math.pi*k/16), 0, 0)) for k, t in enumerate(ti)]}
    for s in (-1, 1): idle[bands[s]] = stretch_keys(ti, TIE(s), [p+EAR(s) for p in pi_])
    idle[haul] = stretch_keys(ti, HK, [p+BK for p in pi_]); empty("Muzzle", (0, .95, 1.95), base)
    # ---- level 2: iron on the branch, two sand banners that hang from the prongs
    L = [ring_on((0, y, .585), (0, 1, 0), r, "5d6270", .13, 12, 6, .04) for y, r in ((-2.14, .375), (-.70, .368))]
    for s in (-1, 1):
        for t, k in ((.44, .02), (.70, .02)): p, d, r = on(t, s); L.append(ring_on(p, d, r+k, "5d6270", .11, 10, 0, .035))
        p = on(.84, s)[0]+V((s*.34, -.24, -.10)); L += [tube([p+V((-.26, 0, 0)), p+V((.26, 0, 0))], .028, lit(OAKL), 5), place(flag(.44, .66, s), p, (0, 0, 180))]+[tube([p+V((x, 0, 0)), on(.90, s)[0]+V((s*.10, -.20, 0))], .016, ROPE[0], 4) for x in (-.20, .20)]
    l2 = part(L, "Lv2", (0, 0, 0), base)
    # ---- level 3: bronze heads on the prongs, long pennants above them, a bronze shoe on the stem
    L = []
    for s in (-1, 1):
        p, d, r = on(1, s); L += [aim(lathe([(.245, -.10), (.262, -.07), (.262, .07), (.225, .13), (.12, .20), (.06, .23), (.085, .28), (.055, .34), (0, .36)], color=lambda q, n: mul(BRONZE, 1.4 if n.z > .4 else 1.0 if n.z > -.2 else .7), sides=10, bevel=0, kind="metal"), p, d), tube([p+d*.30, p+d*.35+UP*.62], [.028, .020], lit(OAKL), 5)]
    L += [aim(hoop(.375, 0, .16, 12, 8, BRONZE, .05), (0, -2.40, .60), (0, 1, 0))]
    l3 = part(L, "Lv3", (0, 0, 0), l2)
    for s in (-1, 1): p, d, r = on(1, s); pn, k_ = pennant(p+d*.35+UP*.52, .62, .24, 3, l3, "Pennant"+("R" if s > 0 else "L"), c=SAND, trim=OCHRE, ang=20, ph=.8*s); idle.update(k_)
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); rested(); shade_big(reach=.8, ao=.46)
    print("NOTE giant_slingshot", tris(), "triangles; Foot", count(foot), "Lv2+3", count(l2)); export("towers", "giant_slingshot")
def round_stone():
    """What flies: the stone, a little larger than in the pouch, a chiselled ring round it so that one sees it roll."""
    b = [boulder_(.25, 3), place(torus(.243, .020, color="8f8576", seg=14, sides=4, kind="vc"), rot=(50, 20, 0))]; join(b, "Stone"); shade_scene(ao=.2, ground=False); export("towers", "proj_round_stone")
def sling_trim(T):
    m = {}; ST = PCH+V((0, .03, .06)); R = random.Random(3)
    pile = lambda x, y, r, c, sd: [place(boulder_(r, sd+i, c), (x+a*r, y+b_*r, TOP+r*.85+h*r)) for i, (a, b_, h) in enumerate(((-1.0, -.5, 0), (1.0, -.6, 0), (0, 1.1, 0), (0, 0, 1.45)))]
    m["A1"] = pile(.64, -.36, .135, "f1ead9", 11); m["A1_Stone"] = [place(torus(RS*.99, .035, color="f1ead9", seg=16, sides=5, kind="vc"), ST, (62, 18, 0))]
    iron = lambda c, r: [place(torus(r*1.02, r*.11, color="555966", seg=16, sides=4), c, e) for e in ((90, 0, 0), (90, 0, 90), (8, 0, 0))]+[aim(lathe([(r*.17, r*.98), (r*.14, r*1.16), (0, r*1.20)], color="7c8292", sides=6, bevel=0, kind="metal"), c, d) for d in ((0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))]
    m["B1_Stone"] = iron(ST, RS); m["B1"] = [o for x, y, z in ((-.64, -.30, .17), (-.55, -.66, .46)) for o in [place(boulder_(.17, 5, "a9a39a"), (x, y, TOP+z))]+iron(V((x, y, TOP+z)), .17)]
    b = []
    for s in (-1, 1):
        Q = [on(.50+.16*i/4, s) for i in range(5)]; b.append(tube([q[0] for q in Q], [q[2]+.040+(.012 if i % 2 else 0) for i, q in enumerate(Q)], lambda p, n: mul(CREAM, 1.02 if n.z > .1 else .82), 11)); p, d, r = on(.775, s); b.append(aim(lash((0, 0, 0), UP, r+.02, 4, .062, 10), p, d))
        for i in range(3): c = V((s*.62, .62+.02*i, TOP+.045+.07*i)); b.append(place(torus(.19-.012*i, .045, color=ROPE[i % 2], seg=14, sides=5, kind="vc"), c))
    m["A2"] = b
    b = []
    for s in (-1, 1):
        c = WN+V((s*.80, 0, 0)); b += [place(torus(.46, .045, color=OAKL, seg=18, sides=5, kind="vc"), c, (0, 90, 0)), place(torus(.46, .020, color="5a5e6a", seg=18, sides=4), c+V((s*.045, 0, 0)), (0, 90, 0)), aim(lathe([(.11, 0), (.11, .06), (.05, .10), (0, .10)], color="5a5e6a", sides=8, bevel=0, kind="metal"), c-V((s*.02, 0, 0)), (s, 0, 0)), aim(cyl(.045, .24, color="iron", sides=6, bevel=0, kind="metal"), c-V((s*.22, 0, 0)), (s, 0, 0))]
        for k in range(4): q = V((0, math.cos(k*math.pi/4), math.sin(k*math.pi/4))); b.append(tube([c-q*.45, c+q*.45], .030, lit(OAK, 1.2, .9), 5)); b += [tube([c+q*e*.44, c+q*e*.60], [.034, .040], lit(OAKL, 1.2, .9), 5) for e in (-1, 1)]
    m["B2_Winch"] = b
    b = []
    for s in (-1, 1):
        p, d, r = on(.965, s); h = lambda x, y, z: p+V((s*x, y, z)); b.append(tube([h(.10, 0, -.02), h(.30, -.02, .02), h(.48, -.05, .16), h(.52, -.08, .38), h(.42, -.10, .54)], [.105, .098, .080, .050, .008], lambda q, n: mix("efe3c4", "a57f4e", max(0, .6-abs(q.z-p.z)*1.6)), 7)); b.append(tube([h(.12, 0, -.015), h(.19, -.01, -.005)], [.125, .120], lit(ROPE[1]), 7))
        q = h(.30, -.04, -.06); b += [tube([q, q-UP*.22], .012, ROPE[0], 4), tube([q-UP*.20, q-UP*.28, q-UP*.52], [.035, .050, .080], lambda k, n: mul(OCHRE, 1.15 if n.x < 0 else .9), 7)]
    m["A3"] = b
    m["B3_Stone"] = [place(boulder_(.22, 8, "c9bfae"), ST+V((0, .16, .47)))]; m["B3_Pouch"] = [tube([PCH+V((s*.31, .02, .06)), PCH+V((s*.27, .10, .34)), PCH+V((s*.12, .20, .72))], [.026, .026, .022], ROPE[0], 5) for s in (-1, 1)]+[tube([PCH+V((s*.12, .20, .72)) for s in (-1, 1)], .024, ROPE[0], 5)]
    return m
# ================================================================ the war drum
Z0, ZS = .30, .97          # the drum's foot, its skin
PV, AL, UPR, HD = V((0, .693, 1.52)), .80, 14, .165          # the axle of the beaters, their length, how high they wait (degrees), the size of a head
DOWN = UPR+math.degrees(math.asin((PV.z-ZS-HD-.005)/AL))          # how far a beater turns until it touches the skin
UPC = 46; CDN = UPC+math.degrees(math.asin((PV.z-ZS-.20)/1.06))
SPLAY = .13          # how far a head stands outside its axle
def beater(x, l=AL, r=HD, up_=UPR, c="9a5429"):
    """One beater, waiting: an oak arm over the axle, a leather head bound with cord, a stone at the short end."""
    d = V((0, -math.cos(math.radians(up_)), math.sin(math.radians(up_)))); p = PV+V((x, 0, 0)); h = p+d*l+V((SPLAY*(x > 0)-SPLAY*(x < 0), 0, 0)); d = (h-p).normalized(); b = [tube([p-d*.17, p+d*.2, h], [.045, .040, .036], lit(OAKL, 1.2, .85), 7), aim(cyl(.075, .13, color=lit("5d6270", 1.5, .9), sides=8, bevel=0, kind="metal"), p-V((.065, 0, 0)), (1, 0, 0))]
    b += [aim(ball(r, (0, 0, 0), lambda q, n: mul(c, 1.22 if n.z > .4 else 1.0 if n.z > -.3 else .72), (1, 1, 1.12), 2), h, d)]+[aim(torus(r*k, .017, (0, 0, z), CREAM, seg=14, sides=4, kind="vc"), h, d) for z, k in ((-.085, .90), (.085, .90))]+[aim(cbox((.19, .17, .17), (0, 0, -.085), FIELD, ch=.03), p-d*.20, d)]
    return b
def drum():
    foot = neutral_foot("dot", False); b = []; idle, fire = {}, {}; T, TI = 1.4, 2.4
    # ---- the frame: six posts on the corners of the hexagon, sills, a cross under the drum
    P6 = [hx(.80, 60*k) for k in range(6)]
    for k in range(6):
        p, q = P6[k], P6[(k+1) % 6]; tall = k in (1, 2); b += [beam(p+UP*(TOP+.07), q+UP*(TOP+.07), .13, .15, OAKD, cuts=1, rings=False, seed=k), beam(p+UP*(TOP-.02), p+UP*(PV.z+.12 if tall else .83), .135, None, OAK, hx(1, 60*k), 1, False, k+3)]
        if not tall: b.append(place(cone(.10, .085, (0, 0, 0), OAKL, 4, bevel=0, spin=.5), p+UP*.825, (0, 0, 60*k)))
        else: b.append(place(cone(.10, .10, (0, 0, 0), OAKL, 4, bevel=0, spin=.5), p+UP*(PV.z+.115), (0, 0, 60*k)))
        b.append(strap(p+UP*.60, UP, .135, None, .06, "5d6270", hx(1, 60*k), False))
    for a in (30, 90, 150): b.append(beam(hx(-.68, a, .27), hx(.68, a, .27), .10, .09, OAK, cuts=0, rings=False, seed=a))
    b.append(tube([(-.50, PV.y, PV.z), (.50, PV.y, PV.z)], .042, lit("5d6270", 1.5, .9), 8, "metal")); b += [beam((-.52, PV.y+.02, PV.z-.30), (.52, PV.y+.02, PV.z-.30), .08, .09, OAKD, cuts=1, rings=True, seed=8)]
    base = strip_down(join(b, "Base"), -.8)
    # ---- the drum: oak staves, iron hoops, a cord that runs zigzag from hoop to hoop, a rolled rim
    mb = MB(); N = 18; R = random.Random(6); prof = [(.575, Z0), (.655, Z0+.16), (.685, Z0+.33), (.675, Z0+.50), (.645, ZS-.02)]; rad = lambda z: float(np.interp(z, [q[1] for q in prof], [q[0] for q in prof])); q = lambda i, r, z: hx(r, 360*i/N, z)
    for i in range(N):
        c = tone(R.choice(("a56a38", "8f5a2c", "b57c44")), .08, .6, R)
        for (r0, z0), (r1, z1) in zip(prof, prof[1:]): k0, k1 = (.62+.5*(z0-Z0)/(ZS-Z0)), (.62+.5*(z1-Z0)/(ZS-Z0)); mb.face((q(i+.02, r0, z0), q(i+.98, r0, z0), q(i+.98, r1, z1), q(i+.02, r1, z1)), [mul(c, k0), mul(c, k0), mul(c, k1), mul(c, k1)], q(i+.5, 1, 0))
    d = [mb.obj(), lathe([(.56, Z0+.01), (.60, ZS-.03)], color="4a2f1c", sides=N, bevel=0), hoop(.612, Z0+.05, .07, N, 0, "5d6270", .02), hoop(.672, ZS-.17, .05, N, 0, "5d6270", .02)]; M = 12
    for i in range(M): u, v = hx(rad(Z0+.11)+.028, 360*(i+.5)/M, Z0+.11), hx(rad(ZS-.10)+.030, 360*i/M, ZS-.10); w = hx(rad(ZS-.10)+.030, 360*(i+1)/M, ZS-.10); d += [tube([v, (v+u)/2+hx(.028, 360*(i+.25)/M), u], .016, "ecdcb2", 4), tube([u, (w+u)/2+hx(.028, 360*(i+.75)/M), w], .016, "ecdcb2", 4)]
    d += [place(torus(.655, .048, color="c9a878", seg=24, sides=6, kind="vc"), (0, 0, ZS-.025))]
    dr = part(d, "Drum", (0, 0, Z0), base); mb = MB(); L = [(0, .022), (.16, .020), (.36, .014), (.52, .006), (.655, -.004)]; C_ = ["e0c793", "ead6a8", "efdeb6", "f0e0bd", "dfc797"]
    for j in range(4):
        for i in range(24):
            a, e = L[j], L[j+1]; q = lambda i, r, z: hx(r, 15*i, ZS+z); k = 1+.018*((i*7+j*3) % 3-1); cc = [mul(C_[j], k), mul(C_[j+1], k)]
            if a[0] == 0: mb.face((q(0, 0, a[1]), q(i, *e), q(i+1, *e)), [cc[0], cc[1], cc[1]], UP)
            else: mb.face((q(i, *a), q(i+1, *a), q(i+1, *e), q(i, *e)), [cc[0], cc[0], cc[1], cc[1]], UP)
    skin = part([spare(mb.obj())], "Skin", (0, 0, ZS), dr); wave = part([place(torus(.60, .030, color=OCHRE, seg=24, sides=4, kind="vc"), scale=(1, 1, .7))], "Wave", (0, 0, 0)); wave.location = (0, 0, ZS+.035); parent(wave, base); REST[wave] = ((0, 0, 0), (.001,)*3)
    # ---- the beaters
    B = {n: part(beater(x), n, PV+V((x, 0, 0)), base) for x, n in ((-.21, "BeatL"), (.21, "BeatR"))}; B["BeatC"] = empty("BeatC", PV, base); empty("Muzzle", (0, 0, ZS+.05), base)
    for n, o in B.items():
        w = CDN if n == "BeatC" else DOWN; up_ = -26 if n == "BeatC" else -56; K = [(0, 0), (.1333, up_), (.20, up_*.25+w*.45), (.2333, w), (.2667, w), (.34, w-34), (.42, w-22), (.55, w-46), (1.05, -5), (1.25, 1), (T, 0)]; fire[o] = {"rot": [(t, (a, 0, 0)) for t, a in K]}
        ph = 0 if n == "BeatL" else 1.1 if n == "BeatR" else .5; idle[o] = {"rot": [(TI*k/12, (2.6*math.sin(2*math.pi*k/12+ph), 0, 0)) for k in range(13)]}
    fire[dr] = {"scale": [(0, 1), (.2, 1), (.2333, (1.035, 1.035, .93)), (.30, (.985, .985, 1.05)), (.37, (1.015, 1.015, .975)), (.45, (.995, .995, 1.015)), (.55, 1), (T, 1)]}
    fire[skin] = {"loc": [(0, (0, 0, 0)), (.2, (0, 0, 0)), (.2333, (0, 0, -.022)), (.2667, (0, 0, -.022)), (.30, (0, 0, .012)), (.36, (0, 0, -.008)), (.43, (0, 0, .004)), (.5, (0, 0, 0)), (T, (0, 0, 0))]}
    fire[wave] = {"scale": [(0, .001), (.2333, .001), (.2667, .18), (.30, .42), (.3667, .74), (.4333, .92), (.50, 1.0), (.5333, .001), (T, .001)]}; idle[wave] = {"scale": [(0, .001), (TI, .001)]}
    # ---- level 2: the rim in bronze with studs all round, sand cloths between the posts
    n_ = MB()
    for i in range(20): a = 18*i+9; nail(n_, hx(.700, a, ZS-.03), hx(1, a, .55), .034, BRONZE)
    L = [n_.obj("metal"), place(torus(.660, .054, color=BRONZE, seg=24, sides=6, kind="metal"), (0, 0, ZS-.022)), hoop(.690, Z0+.29, .085, N, 0, BRONZE, .022)]+[at_ang(flag(.50, .40, i), .742, a, ZS-.03) for i, a in enumerate((210, 330, 30, 150))]
    L += [place(o, P6[k]+UP*.80, (0, 0, 60*k)) for k in (0, 3, 4, 5) for o in (cbox((.17, .17, .05), (0, 0, 0), BRONZE, ch=.014, kind="metal"), cone(.115, .13, (0, 0, .05), BRONZE, 4, bevel=0, kind="metal", spin=.5))]; l2 = part(L, "Lv2", (0, 0, 0), dr)
    # ---- level 3: long banners on two tall poles, bronze suns on the yoke
    L = []
    for k in (0, 3): p = P6[k]*1.0; L += [tube([p+UP*.85, p+UP*2.18], [.036, .028], lit(OAKL, 1.15, .85), 6), lathe([(.030, 0), (.055, .03), (.03, .07), (.055, .12), (0, .22)], p+UP*2.16, BRONZE, 7, bevel=0, kind="metal")]
    for k in (1, 2): p = P6[k]+UP*(PV.z+.12); L += [place(o, p, (0, 0, 60*k)) for o in (cbox((.18, .18, .06), color=BRONZE, ch=.016, kind="metal"),)]+[place(lathe([(.05, 0), (.075, .05), (.05, .10), (.03, .12), (.055, .17), (0, .25)], color=BRONZE, sides=8, bevel=0, kind="metal"), p+UP*.05)]
    l3 = part(L, "Lv3", (0, 0, 0), l2)
    for k, s in ((0, 1), (3, -1)): pn, k_ = pennant(P6[k]+UP*1.98, .56 if s > 0 else .42, .26, 3, l3, "Pennant"+("R" if s > 0 else "L"), c=SAND, trim=OCHRE, ang=25, ph=.9*s); idle.update(k_)
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); rested(); wave.scale = (1, 1, 1); wave.location.z -= 9; bpy.context.view_layer.update(); shade_big(reach=.7, ao=.46); wave.location.z += 9; rested()
    print("NOTE war_drum", tris(), "triangles; Foot", count(foot), "Lv2+3", count(l2), "beaters fall", round(DOWN), round(CDN)); export("towers", "war_drum")
def drum_trim(T):
    m = {}
    # A1: a long horn along the front, its bell turned up and out
    P = [V(p) for p in ((-.66, -.66, .66), (-.40, -.83, .60), (0, -.90, .60), (.36, -.86, .68), (.62, -.70, .88), (.74, -.60, 1.14))]; r = [.035, .050, .068, .092, .125, .20]
    b = [tube(P, r, lambda p, n: mix(mul("efe3c4", 1.08 if n.z > .2 else .82), "a57f4e", max(0, min(.75, -.15-p.x*1.1))), 9), aim(lathe([(.20, 0), (.225, .02), (.20, .04), (.10, -.06), (0, -.10)], color=lambda p, n: mul("6b4a2c", .8) if p.z < 0 else mul(BRONZE, 1.2), sides=9, bevel=0), P[-1], P[-1]-P[-2])]
    for i, t in ((1, .5), (3, .1), (4, .1)): p = P[i].lerp(P[i+1], t); b.append(aim(lathe([(r[i]*1.35, -.03), (r[i]*1.35, .03)], color=BRONZE, sides=9, bevel=0, kind="metal"), p, P[i+1]-P[i]))
    b += [tube([V((x, -.86, .60)), V((x, -.74, .74))], .030, ROPE[0], 5) for x in (-.30, .22)]; m["A1"] = b
    # B1: two kettledrums on the front posts
    b = []
    for k in (4, 5):
        c = hx(.84, 60*k, .90); b += [place(lathe([(.05, 0), (.14, .05), (.20, .16), (.21, .25), (.195, .27)], color=lambda p, n: mul("a56a38", 1.1 if n.z > -.2 else .8), sides=12, bevel=0), c), place(torus(.20, .024, color="ecdcb2", seg=14, sides=4, kind="vc"), c+UP*.255), place(lathe([(.195, .265), (.10, .275), (0, .277)], color=lambda p, n: mul("f5e8c9", 1.0), sides=12, bevel=0), c)]
        for i in range(8): a = 45*i; b.append(tube([c+hx(.215, a, .25), c+hx(.155, a+22, .055)], .012, "ecdcb2", 4))
    m["B1"] = b
    # A2: an ochre sun on the skin
    f = MB(); z = lambda r: ZS+float(np.interp(r, (0, .16, .36, .52, .655), (.022, .020, .014, .006, -.004)))+.007; q = lambda r, a: hx(r, a, z(r))
    for i in range(20): f.face((q(0, 0), q(.21, 18*i), q(.21, 18*i+18)), mul("c4702c", 1.05 if i % 2 else .97), UP); f.face((q(.23, 18*i), q(.23, 18*i+18), q(.265, 18*i+18), q(.265, 18*i)), "8a3f22", UP)
    for i in range(10): a = 36*i; f.face((q(.285, a-12), q(.285, a+12), q(.40, a+4), q(.57, a), q(.40, a-4)), "c98d3c" if i % 2 else "b4562a", UP)
    m["A2_Skin"] = [spare(f.obj())]
    # B2: iron round both heads
    for x, n in ((-.21, "BeatL"), (.21, "BeatR")):
        d = V((0, -math.cos(math.radians(UPR)), math.sin(math.radians(UPR)))); h = PV+V((x, 0, 0))+d*AL+V((math.copysign(SPLAY, x), 0, 0)); d = (h-PV-V((x, 0, 0))).normalized(); b = [aim(lathe([(HD*.985, -.045), (HD*1.10, -.045), (HD*1.10, .045), (HD*.985, .045)], color=lit("6c7180", 1.4, .95), sides=14, bevel=0, kind="metal"), h, d)]; s = MB(); u = d.cross(V((1, 0, 0)))
        for i in range(8): a = math.pi*i/4; w = V((1, 0, 0))*math.cos(a)+u*math.sin(a); nail(s, h+w*HD*1.09, w, .034, "a9b0be")
        m["B2_"+n] = b+[s.obj("metal"), aim(lathe([(HD*.62, HD*.94), (HD*.45, HD*1.14), (0, HD*1.2)], color=lit("6c7180", 1.4, .95), sides=10, bevel=0, kind="metal"), h, d)]
    m["A3_BeatC"] = beater(0, 1.06, .20, UPC, "b4562a")
    # B3: a bronze gong in a frame of its own over the yoke
    y, z0 = PV.y+.05, PV.z+.03; b = [beam((s*.335, y+.02, z0-.30), (s*.335, y+.02, z0+.82), .065, None, OAK, (0, 1, 0), 0, False, s+3) for s in (-1, 1)]+[beam((-.43, y+.02, z0+.80), (.43, y+.02, z0+.80), .075, .08, OAKD, cuts=1, rings=True, seed=5)]
    c = V((0, y-.01, z0+.44)); b += [aim(lathe([(.245, -.02), (.255, .0), (.245, .025), (.215, .012), (.12, .018), (.10, .040), (0, .062)], color=lambda p, n: mul("d49a4c" if abs(p.z) < .021 else "e0b060", 1.15 if n.z > .5 else .85), sides=18, bevel=0, kind="metal"), c, (0, -1, .15))]+[tube([c+V((s*.15, 0, .20)), V((s*.17, y, z0+.77))], .014, ROPE[0], 4) for s in (-1, 1)]
    m["B3"] = b; return m
# ================================================================ a hound
COAT, SADDLE, WHITE, EARC = "b5702f", "5a3820", "f4ead2", "7a4520"
LEGF, LEGR = ((.092, .225, .440), (.098, .235, .215), (.098, .222, 0)), ((.088, -.270, .455), (.096, -.375, .225), (.096, -.325, 0))          # hip, knee, paw of the right legs
NECK, RUMP = V((0, .335, .600)), V((0, -.365, .515))
def coat(c, sad, w):
    """Paint of a hound: a dark saddle on the back, white below and on the chest."""
    return lambda p, n: mul(w, 1.0 if n.z > -.5 else .82) if n.z < -.45 or p.y > .315 and n.z < .35 else mul(sad, 1.25 if n.z > .8 else 1.0) if n.z > .12 and -.27 < p.y < .20 else mul(c, 1.15 if n.z > .4 else .95)
def hound_parts(c=COAT, sad=SADDLE, w=WHITE, ear=EARC):
    """{part: its pieces}, standing, facing +Y, .80 to the crown: deep chest, long nose, hanging ears, a tail that points up. Chunkier than life, for one sees it from far above."""
    P = {"Body": [U.loft([(-.385, .040, (.05, .06), 0, .490), (-.33, .105, (.095, .11), 0, .470), (-.20, .118, (.105, .105), 0, .470), (-.04, .118, (.110, .110), 0, .465), (.10, .142, (.130, .150), 0, .465), (.22, .136, (.130, .145), 0, .480), (.31, .100, (.105, .125), 0, .540), (.375, .082, .085, 0, .615)], coat(c, sad, w), 10, axis="y")]}
    face = lambda p, n: mul(w, 1.02 if n.z > 0 else .85) if p.y > .165 or abs(p.x) < .024 and n.z > .3 or n.z < -.5 else mul(c, 1.15 if n.z > .4 else .95)
    h = [U.loft([(-.085, .070, (.07, .08), 0, .015), (-.02, .108, (.105, .100), 0, .040), (.075, .108, (.100, .095), 0, .045), (.135, .075, (.068, .075), 0, .020), (.20, .060, (.050, .062), 0, .004), (.30, .054, (.042, .056), 0, -.004), (.335, .030, (.026, .034), 0, -.004)], face, 10, axis="y"), U.bx((.058, .040, .044), (0, .330, .004), "1d1719", bevel=.010)]
    for s in (-1, 1): h += [ball(.024, (s*.062, .116, .082), "1d1719", detail=0), ball(.007, (s*.066, .134, .092), "ffffff", detail=0), U.loft([(0, .020, .040), (-.05, .026, .062), (-.13, .024, .066), (-.20, .014, .040), (-.215, .005, .012)], lambda p, n: mul(ear, 1.2 if n.z > .2 else .95), 7, loc=(s*.104, .022, .110), rot=(6, s*-20, 0))]
    P["Head"] = put(h, NECK); P["Tail"] = [U.tube([RUMP, RUMP+V((0, -.085, .06)), RUMP+V((0, -.125, .17)), RUMP+V((0, -.085, .285)), RUMP+V((0, -.02, .34))], [.040, .042, .036, .026, 0], lambda p, n: mul(w if p.z > RUMP.z+.20 else c, 1.1), 6)]
    a, k, f = (V(q) for q in LEGF); P["ThighFR"] = [U.tube([a+V((-.012, .005, .09)), a, k], [.070, .066, .044], lambda p, n: mul(c, 1.05), 6)]; P["ShinFR"] = [U.tube([k+UP*.012, f+UP*.055], [.045, .036], w, 6), U.bx((.082, .125, .062), (f.x, f.y+.030, 0), w, bevel=.014, taper=(.8, .7))]
    a, k, f = (V(q) for q in LEGR); P["ThighRR"] = [U.tube([a+V((-.010, .035, .075)), a+V((.006, .02, -.05)), k], [.082, .080, .044], lambda p, n: mul(c, 1.05), 6)]; P["ShinRR"] = [U.tube([k+V((0, .010, .012)), f+V((0, .010, .055))], [.044, .034], lambda p, n: mul(w if p.z < .12 else c, 1.0), 6), U.bx((.080, .125, .062), (f.x, f.y+.030, 0), w, bevel=.014, taper=(.8, .7))]
    for q in ("Thigh", "Shin"):
        for e in "FR": P[q+e+"L"] = [U.mir(o) for o in P[q+e+"R"]]
    return P
def hound():
    """The unit that runs out of the kennels: game/assets/towers/hound.glb, clips walk (a gallop), idle, hit (a bite, contact at .30), bark, die."""
    P = hound_parts(); S = .95; K = U.K; w = 2*math.pi; piv = {"Body": (0, 0, .47), "Head": NECK, "Tail": RUMP}; par = {"Body": None, "Head": "Body", "Tail": "Body"}; J = {"F": LEGF, "R": LEGR}
    for e in "FR":
        for s, l in ((1, "R"), (-1, "L")): a, k, f = ((s*q[0], q[1], q[2]) for q in J[e]); piv["Thigh"+e+l], piv["Shin"+e+l] = a, k; par["Thigh"+e+l], par["Shin"+e+l] = "Body", "Thigh"+e+l
    r = U.Rig(S, {n: (join(P[n], n), par[n], piv[n]) for n in ("Body", "Head", "Tail", "ThighFR", "ShinFR", "ThighFL", "ShinFL", "ThighRR", "ShinRR", "ThighRL", "ShinRL")}, knee={"FR": -1, "FL": -1, "RR": 1, "RL": 1}, legs=("FR", "FL", "RR", "RL"))
    for k in ("FR", "FL", "RR", "RL"): f = J[k[0]][2]; r.piv["ank"+k] = V((f[0]*(1 if k[1] == "R" else -1), f[1], f[2]))
    TW, D, s_ = .50, 1.05, .40; ph = {"RL": .0, "RR": .10, "FL": .46, "FR": .56}
    def paw(q, front):
        q %= 1; h = D*s_/2; o = .02 if front else .03
        if q < s_: return (0, h-2*h*q/s_+o, 0, 0)
        v = (q-s_)/(1-s_); return (0, -h+2*h*(sm(0, 1, v)*.75+v*.25)+o, (.16 if front else .12)*math.sin(math.pi*v**.85), 0)
    def walk(t): p = (t/TW) % 1; c = lambda d: math.cos(w*(p-d)); return {"Body": {"loc": (0, .02*c(.3), .012+.045*c(.93)), "rot": (10*c(.06), 0, 0)}, "Head": {"rot": (-2-12*c(.13), 0, 0)}, "Tail": {"rot": (-34+14*c(.3), 0, 0)}, "feet": {k: paw(p-v, k[0] == "F") for k, v in ph.items()}}
    st = {"FR": (0, .03, 0, 0), "FL": (0, -.02, 0, 0), "RR": (0, -.02, 0, 0), "RL": (0, .03, 0, 0)}
    def idle(t): n, q = math.sin(w*t/2.4), math.sin(w*t*4/2.4); return {"Body": {"loc": (0, 0, -.012+.004*n), "rot": (.6*n, 0, 0)}, "Head": {"rot": (-6+5*math.sin(w*t/1.2), 0, 14*n)}, "Tail": {"rot": (0, 26*q, 0)}, "feet": dict(st)}
    def hit(t):
        f = lambda k, *x: K(t, (0, st[k]), *x, (.7, st[k])); g = lambda y: ((.15, (0, .02, 0, 0)), (.24, (0, .13, .12, 0)), (.30, (0, y, 0, 0), "i"), (.44, (0, y, 0, 0)), (.58, (0, y*.4, .05, 0)))
        return {"Body": {"loc": K(t, (0, (0, 0, 0)), (.15, (0, -.09, -.07)), (.24, (0, .06, .07), "o"), (.30, (0, .17, .0), "i"), (.44, (0, .15, -.02)), (.7, (0, 0, 0))), "rot": K(t, (0, (0, 0, 0)), (.15, (7, 0, 0)), (.24, (14, 0, 0), "o"), (.30, (-9, 0, 0), "i"), (.44, (-8, 0, 0)), (.7, (0, 0, 0)))}, "Head": {"rot": K(t, (0, (-6, 0, 0)), (.15, (6, 0, 8)), (.24, (20, 0, 5)), (.30, (-26, 0, -6), "i"), (.36, (-18, 0, 16)), (.43, (-22, 0, -14)), (.7, (-6, 0, 0)))}, "Tail": {"rot": (-10, 0, 0)}, "feet": {"FR": f("FR", *g(.25)), "FL": f("FL", *g(.19)), "RR": st["RR"], "RL": st["RL"]}}
    def bark(t):          # two barks, the forefeet leave the ground
        b = max(math.sin(math.pi*max(0, min(1, (t-.10)/.20))), math.sin(math.pi*max(0, min(1, (t-.42)/.20)))); return {"Body": {"loc": (0, -.02*b, .035*b), "rot": (11*b, 0, 0)}, "Head": {"rot": (-6+30*b, 0, 0)}, "Tail": {"rot": (8*b, 18*math.sin(w*t*4), 0)}, "feet": {"FR": (0, .03, .055*b, 0), "FL": (0, -.02, .055*b, 0), "RR": st["RR"], "RL": st["RL"]}}
    def die(t):          # it sits back, rolls over on its side and lies still
        k = lambda a, *x: {"rot": K(t, (0, a), *x)}
        return {"Body": {"loc": K(t, (0, (0, 0, 0)), (.12, (0, -.06, .03), "o"), (.45, (-.08, -.08, -.28), "i"), (.55, (-.09, -.08, -.26), "o"), (.8, (-.09, -.08, -.30))), "rot": K(t, (0, (0, 0, 0)), (.12, (12, 0, 0), "o"), (.45, (0, -84, 0), "i"), (.55, (0, -78, 0), "o"), (.65, (0, -87, 0), "i"), (.8, (0, -87, 0)))}, "Head": k((-6, 0, 0), (.12, (24, 0, 0), "o"), (.5, (-10, 0, -12)), (.8, (-14, 0, -12))), "Tail": k((0, 0, 0), (.5, (-60, 0, 0)), (.8, (-70, 0, 0))),
            **{"ThighF"+e: k((0, 0, 0), (.3, (24, 0, 0)), (.55, (a, 0, 0)), (.8, (a*.9, 0, 0))) for e, a in (("R", 34), ("L", 14))}, **{"ShinF"+e: k((0, 0, 0), (.4, (-50, 0, 0)), (.8, (-34, 0, 0))) for e in "RL"}, **{"ThighR"+e: k((0, 0, 0), (.4, (-16, 0, 0)), (.8, (a, 0, 0))) for e, a in (("R", 12), ("L", -8))}, **{"ShinR"+e: k((0, 0, 0), (.4, (20, 0, 0)), (.8, (18, 0, 0))) for e in "RL"}, "settle": (["Body", "Head"], {})}
    r.bake("walk", TW, walk); r.bake("idle", 2.4, idle); r.bake("hit", .7, hit); r.bake("bark", .8, bark); r.bake("die", .8, die); print("NOTE hound", tris(), "triangles, walk speed %.2f" % (D*S/TW))
    bpy.context.view_layer.update(); shade_all(ao=.5, reach=.45, angle=44, ground=True); export("towers", "hound")
    if "--film" in sys.argv: cells = [(c, T*i/6, yaw, pit, 1) for c, T in (("walk", TW), ("idle", 2.4), ("hit", .7), ("bark", .8), ("die", .8)) for yaw, pit in ((60, 40),) for i in range(7)]; U.sheet_render("hound_film", cells, 7, .95, 1.35, 150)
# ================================================================ the kennels
YD = V((-.3, -.5196, 0)); WAY = 240          # the middle of the yard, the way it looks
HUT = {150: YD+hx(3**.5+.03, 150), 90: YD+hx(3**.5+.03, 90), 30: YD+hx(3**.5+.03, 30), -30: YD+hx(3**.5+.03, -30)}; HW, HD_, HZ, HR = .56, .47, .58, 1.20          # half as wide, half as deep, eave, ridge
KS = .95; SPOT = dict(A=(YD+V((-.36, -.12, TOP+.02)), 212), B=(YD+V((.35, -.28, TOP+.02)), 292), C=(YD+V((.16, .62, TOP+.02)), 192))
def thatch(seed=1):
    """Two slopes of straw in three thick courses with ragged hems, a rolled ridge bound with cord. The ridge runs along Y."""
    mb = MB(); R = random.Random(seed); N = 7; Y0, Y1 = -HD_-.10, HD_+.17; X, Zt, Ze = HW+.15, HR+.02, HZ-.10
    for s in (-1, 1):
        f = lambda t, y, l: V((s*X*t, y, Zt+(Ze-Zt)*t+l)); nn = V((s*(Zt-Ze), 0, X)).normalized()
        for j in (2, 1, 0):
            t0, t1 = j/3-.02, (j+1)/3+.03; hem = [t1+R.uniform(-.045, .045) for _ in range(N+1)]; ys = [Y0+(Y1-Y0)*i/N for i in range(N+1)]
            for i in range(N):
                a, b = ys[i], ys[i+1]; m = (a+b)/2+R.uniform(-.02, .02); hm = t1+R.uniform(.03, .09); c = tone(R.choice(("c9a35c", "b98f4c", "d2b06c")), .07, .6, R); lo, hi = .020, .085; q = lambda t, y, l: f(t, y, 0)+nn*l
                mb.face((q(max(0, t0), a, lo), q(max(0, t0), b, lo), q(hem[i+1], b, hi), q(hm, m, hi), q(hem[i], a, hi)), [mul(c, .84), mul(c, .84), mul(c, 1.12), mul(c, 1.16), mul(c, 1.12)], nn)
                mb.face((q(hem[i], a, hi), q(hm, m, hi), q(hm, m, 0), q(hem[i], a, 0)), mul(c, .56), V((s, 0, -.6))); mb.face((q(hm, m, hi), q(hem[i+1], b, hi), q(hem[i+1], b, 0), q(hm, m, 0)), mul(c, .62), V((s, 0, -.6)))
            for y, o in ((Y0, -1), (Y1, 1)): mb.face((f(max(0, t0), y, 0)+nn*.02, f(hem[0 if o < 0 else N], y, 0)+nn*.085, f(hem[0 if o < 0 else N], y, 0), f(max(0, t0), y, 0)-nn*.02), "a8803e", (0, o, 0))
        mb.face((f(0, Y1-.05, -.01), f(1, Y1-.05, -.01), f(1, Y0+.05, -.01), f(0, Y0+.05, -.01)), "6e4f28", -nn)
    b = [spare(mb.obj()), tube([(0, Y0-.03, Zt+.045), (0, 0, Zt+.060), (0, Y1+.04, Zt+.045)], [.085, .095, .085], lambda p, n: mul("b98c48", 1.2 if n.z > .4 else .85), 7)]
    return b+[aim(lathe([(.108, -.022), (.108, .022)], color=ROPE[1], sides=7, bevel=0), (0, y, Zt+.052), (0, 1, 0)) for y in (Y0+.12, Y1-.12)]
def bone(l=.30, r=.032, c="f6efdc", k=0):
    """A bone along X, its middle at the origin."""
    return [tube([(-l/2, 0, 0), (0, 0, 0), (l/2, 0, 0)], [r, r*.82, r], lit(c, 1.05, .85), 6)]+[ball(r*1.55, (s*l/2, 0, u*r*1.1), lit(c, 1.05, .85), detail=k) for s in (-1, 1) for u in (-1, 1)]
def hutch(seed=1):
    """One dog house, its round door to +Y: fieldstone sill, upright oak boards, a straw roof, a bone over the door."""
    R = random.Random(seed); b = []; mb = MB(); z0 = TOP+.10
    for s in (-1, 1): b += [cbox((.15, 2*HD_+.06, .14), (s*(HW-.03), 0, TOP-.03), FIELD, ch=.03)]
    b += [cbox((2*HW+.02, .15, .14), (0, -HD_+.03, TOP-.03), FIELD, ch=.03)]
    def boards(P, n, w, top, out):          # a wall of n boards: P(u) along it, top(u) its height there
        for i in range(n):
            u0, u1 = i/n, (i+1)/n; c = tone(R.choice((OAK, "7d5230", "9c6a3b")), .08, .6, R); g = .008/w; d = out*R.uniform(0, .012); a, e = P(u0+g)+d, P(u1-g)+d; mb.face((a+UP*z0, e+UP*z0, e+UP*top(u1-g), a+UP*top(u0+g)), [mul(c, .74), mul(c, .74), mul(c, 1.06), mul(c, 1.06)], out)
        mb.face([P(0)-out*.012+UP*z0, P(1)-out*.012+UP*z0]+[P(u)-out*.012+UP*top(u) for u in (1, .5, 0)], "3a2517", out)
    slope = lambda u: HZ+(HR-HZ-.04)*(1-abs(2*u-1)); W, D = HW-.03, HD_-.02
    for s in (-1, 1): boards(lambda u, s=s: V((s*W, -D+2*D*u, 0)), 4, 2*D, lambda u: HZ, V((s, 0, 0)))
    boards(lambda u: V((-W+2*W*u, -D, 0)), 5, 2*W, slope, V((0, -1, 0))); boards(lambda u: V((-W+2*W*u, D, 0)), 6, 2*W, slope, V((0, 1, 0)))
    A = [(-.225, 0), (.225, 0), (.225, .30)]+[(.225*math.cos(math.radians(a)), .30+.225*math.sin(math.radians(a))) for a in (30, 60, 90, 120, 150)]+[(-.225, .30)]; mb.face([V((x, D+.018, TOP+.02+z)) for x, z in A], ["e0b45e", "e0b45e"]+["2a1910"]*(len(A)-2), (0, 1, 0))          # dark inside, straw on the sill
    b.append(mb.obj()); arch_ = [V((x*1.13, D+.03, TOP+.02+(z if z == 0 else z*1.06))) for x, z in A[1:]+A[:1]]
    for p, q in zip(arch_, arch_[1:]): b.append(U.tube([p-(q-p)*.04, q+(q-p)*.04], [.040, .040], lit(OAKL, 1.2, .88), 5))
    for s in (-1, 1): b += [beam((s*(W+.01), D, TOP), (s*(W+.01), D, HZ+.02), .085, None, OAKD, (0, 1, 0), 0, False, seed), beam((s*(W+.13), D+.10, HZ-.12), (-s*.05, D+.10, HR+.14), .07, .055, OAKL, (0, 1, 0), 0, False, seed+1)]          # gable boards that cross over the ridge
    b += put(bone(.38, .042), (0, D+.12, HZ+.30)); return b+thatch(seed)
def tower_hound(n, par, c=COAT, sad=SADDLE, w=WHITE, ear=EARC, solid=True):
    """A hound of the yard on joints of its own: Hound<n> (its place, turned) > Body<n> > Head<n> Tail<n> Fore<n> Hind<n>. solid=False: only the joints."""
    at, a = SPOT[n]; root = empty("Hound"+n); P = hound_parts(c, sad, w, ear) if solid else None; O = {}; Q = {"Body": (0, 0, .47), "Head": NECK, "Tail": RUMP, "Fore": (0, LEGF[0][1], LEGF[0][2]), "Hind": (0, LEGR[0][1], LEGR[0][2])}
    if solid: P["Fore"] = [o for q in ("ThighFR", "ShinFR", "ThighFL", "ShinFL") for o in P[q]]; P["Hind"] = [o for q in ("ThighRR", "ShinRR", "ThighRL", "ShinRL") for o in P[q]]
    for k, q in Q.items(): O[k] = part(P[k], k+n, q) if solid else empty(k+n, q)
    parent(O["Body"], root); [parent(O[k], O["Body"]) for k in ("Head", "Tail", "Fore", "Hind")]; root.location = at; root.parent = par; root.location = at-par.location; REST[root] = ((0, 0, math.radians(a-90)), (KS,)*3); O["Hound"] = root; return O
def hound_moves(n, O, idle, fire, T, TI, dt):
    """In the yard one sniffs, one wags and looks about. At the call: heads up, two barks, two bounds out of the open side; from 1.7 s they trot home."""
    at, a0 = SPOT[n]; a0 -= 90; w = 2*math.pi; OUT = YD+hx(1.75, WAY+dict(A=-13, B=13, C=0)[n], TOP+.02); mid = at.lerp(OUT, .5); go = math.degrees(math.atan2((OUT-at).y, (OUT-at).x))-90; go = a0+((go-a0+180) % 360-180); ks = {k: {"rot": []} for k in O}; ks["Hound"].update(loc=[], scale=[]); ts = [i/30 for i in range(round(T*30)+1)]
    for t in ts:
        q = t-dt; b = max(math.sin(math.pi*max(0, min(1, (q-.04)/.15))), math.sin(math.pi*max(0, min(1, (q-.22)/.14)))) if t < .5 else 0; x = max(0, min(1, (q-.34)/.34)); y = max(0, min(1, (t-1.62-dt)/.42)); hop = abs(math.sin(math.pi*2*x)) if 0 < x < 1 else abs(math.sin(math.pi*3*y))*.55 if 0 < y < 1 else 0; g = math.cos(math.pi*4*x) if 0 < x < 1 else math.cos(math.pi*6*y)*.6 if 0 < y < 1 else 0
        if t < 1.4: p = at.lerp(OUT, x**1.3); yaw = a0+(go-a0)*sm(.26, .42, q); k = KS*(1-sm(.86, 1, x)) if x < 1 else .001
        else: p = OUT.lerp(at, sm(0, 1, y)); yaw = go+180+(a0-go-180+(360 if a0-go-180 < -180 else 0))*sm(.55, 1, y); k = KS*sm(0, .2, y) if y > 0 else .001
        if y >= 1: yaw = a0
        ks["Hound"]["loc"].append((t, p-at+UP*(.16*hop+.03*b))); ks["Hound"]["rot"].append((t, (0, 0, yaw))); ks["Hound"]["scale"].append((t, max(.001, k)))
        ks["Body"]["rot"].append((t, (12*b+13*g, 0, 0))); ks["Head"]["rot"].append((t, (26*b-10*g, 0, 0))); ks["Fore"]["rot"].append((t, (-46*g-(8*b), 0, 0))); ks["Hind"]["rot"].append((t, (44*g-9*b, 0, 0))); ks["Tail"]["rot"].append((t, (-26*abs(g), 20*math.sin(w*t*3) if y >= 1 or t < .3 else 0, 0)))
    ks["Hound"]["rot"][-1] = (T, (0, 0, a0)); [ks[k]["rot"].__setitem__(-1, (T, (0, 0, 0))) for k in O if k != "Hound"]; [ks[k]["rot"].__setitem__(0, (0, (0, 0, 0))) for k in O if k != "Hound"]
    for k in O: fire[O[k]] = ks[k]
    M = 24; si = lambda i, f=1, p=0: math.sin(w*f*i/M+p); idle[O["Hound"]] = {"rot": [(0, (0, 0, a0)), (TI, (0, 0, a0))]}
    if n == "A": idle[O["Head"]] = {"rot": [(TI*i/M, (-38+7*si(i, 4), 0, 16*si(i))) for i in range(M+1)]}; idle[O["Tail"]] = {"rot": [(TI*i/M, (0, 15*si(i, 3), 0)) for i in range(M+1)]}; idle[O["Body"]] = {"rot": [(TI*i/M, (-4+.8*si(i, 2), 0, 2*si(i))) for i in range(M+1)]}
    else: idle[O["Head"]] = {"rot": [(TI*i/M, (4+3*si(i, 5 if n == "B" else 1), 0, 20*si(i, 1, .7))) for i in range(M+1)]}; idle[O["Tail"]] = {"rot": [(TI*i/M, (0, 30*si(i, 5), 0)) for i in range(M+1)]}
def kennels():
    foot = neutral_foot("hound_kennels", False, lambda x, y: any(abs((V((x, y, 0))-p).dot(hx(1, a))) < HD_ and abs((V((x, y, 0))-p).dot(hx(1, a+90))) < HW for a, p in HUT.items()) or math.hypot(x-YD.x, y-YD.y) < .6); b = []; idle, fire = {}, {}; T, TI = 2.2, 2.4
    for i, (a, p) in enumerate(HUT.items()): b += put(hutch(11+i), p, (0, 0, a+90))
    # ---- the yard: trodden straw, thick where they sleep
    mb = MB(); R = random.Random(8); N = 18; rim_ = [(.72+.05*math.sin(5*i+.6)+R.uniform(-.03, .03)) for i in range(N)]; q = lambda i, k, z: YD+hx(rim_[i % N]*k, 360*i/N, z)
    for i in range(N): c = tone("dcb66c", .06, .5, R); mb.face((q(i, .55, TOP+.030), q(i+1, .55, TOP+.030), q(i+1, 1, TOP+.012), q(i, 1, TOP+.012)), [mul(c, 1.03), mul(c, 1.03), mul(c, .86), mul(c, .86)], UP); mb.face((YD+UP*(TOP+.032), q(i, .55, TOP+.030), q(i+1, .55, TOP+.030)), mul("e4c27c", R.uniform(.96, 1.04)), UP)
    for i in range(34):          # loose stalks
        r, a, t = R.uniform(.25, .74), R.uniform(0, 360), R.uniform(0, 180); c = YD+hx(r, a, TOP+.040); d, e = hx(R.uniform(.05, .10), t), hx(.010, t+90); mb.face((c-d-e, c+d-e, c+d+e, c-d+e), mul("f2d590" if i % 3 else "b98d42", 1.0), UP)
    b.append(spare(mb.obj()))
    # ---- fences of woven boughs close the ring between the hutches
    for a in (120, 60, 0):
        c = YD+hx(1.86, a, TOP); t = hx(1, a+90)
        for i in range(4): u = -.30+.20*i; b.append(tube([c+t*u-UP*.03, c+t*u+UP*(.50+.05*(i % 2))], [.042, .036], lit(OAK, 1.35, .9), 5))
        for j in range(3): b.append(tube([c+t*(-.38+.19*i)+hx(.040*(1 if (i+j) % 2 else -1), a, .10+.135*j) for i in range(5)], .036, lit(("b98a52", "a5743f")[j % 2], 1.2, .8), 5))
    # ---- posts with a lantern where the yard opens
    ln = []
    for a, r in ((187, 1.02), (293, 1.02)): p = YD+hx(r, a, TOP); d = hx(1, WAY); b += [beam(p-UP*.02, p+UP*.92, .10, None, OAK, (0, 1, 0), 1, False, a), place(cone(.085, .08, (0, 0, 0), OAKL, 4, bevel=0, spin=.5), p+UP*.91), tube([p+UP*.80, p+d*.10+UP*.90, p+d*.22+UP*.86], [.018, .017, .013], "5d6270", 5, "metal")]; ln.append(p+d*.22+UP*.855)
    base = strip_down(join(b, "Base"), -.8)
    for i, p in enumerate(ln): o = lantern(1.15); place(o, p); part([o], "Lantern"+"AB"[i], p, base); k = bpy.data.objects["Lantern"+"AB"[i]]; idle[k] = {"rot": [(TI*j/8, (7*math.sin(2*math.pi*j/8+i), 5*math.sin(2*math.pi*j/8), 0)) for j in range(9)]}
    A, B = tower_hound("A", base), tower_hound("B", base, "8f5a30", "3c2a20", WHITE, "4a2f1e"); C_ = tower_hound("C", base, solid=False)
    for n, O, dt in (("A", A, 0), ("B", B, .06), ("C", C_, .16)): hound_moves(n, O, idle, fire, T, TI, dt)
    empty("Muzzle", YD+hx(1.1, WAY, TOP), base)
    # ---- level 2: sand cloths over the doors on two staves, a trough. Level 3: bronze on the ridges, two flagpoles
    L = []
    for i, (a, p) in enumerate(HUT.items()):
        w_ = MB(); y0, y1, z1, z2 = HD_+.02, HD_+.42, HZ+.13, HZ-.03; cc = (SAND, OCHRE)
        for k in range(5):
            x0, x1 = -.36+.144*k, -.36+.144*(k+1); c = cc[k % 2]; w_.face(((x0, y0, z1), (x1, y0, z1), (x1, (y0+y1)/2, z1-.105), (x0, (y0+y1)/2, z1-.105)), mul(c, 1.03), UP); w_.face(((x0, (y0+y1)/2, z1-.105), (x1, (y0+y1)/2, z1-.105), (x1, y1, z2), (x0, y1, z2)), mul(c, .97), UP)
            xm = (x0+x1)/2; w_.face(((x0, y1, z2), (x1, y1, z2), (x1, y1+.01, z2-.06), (xm, y1+.012, z2-.11), (x0, y1+.01, z2-.06)), mul(c, .88), (0, 1, .2)); w_.face(((x0, y0, z1-.01), (x1, y0, z1-.01), (x1, y1, z2-.01), (x0, y1, z2-.01)), mul(c, .6), -UP)
        L += put([spare(w_.obj())]+[tube([(s*.36, y1, TOP-.02), (s*.36, y1, z2+.05)], .024, lit(OAKL), 5) for s in (-1, 1)], p, (0, 0, a+90))
    l2 = part(L, "Lv2", (0, 0, 0), base); L = []
    for i, (a, p) in enumerate(HUT.items()):
        m = [place(o, (0, y, HR+.07)) for y in (HD_+.19, -HD_-.12) for o in (aim(lathe([(.105, -.05), (.118, -.03), (.118, .03), (.09, .06), (0, .08)], color=lambda q, n: mul(BRONZE, 1.35 if n.z > .3 else .95), sides=8, bevel=0, kind="metal"), (0, 0, 0), (0, 1 if y > 0 else -1, 0)),)]
        if a in (150, -30, 90, 30): m += [place(lathe([(.10, 0), (.115, .02), (.05, .06), (.03, .10), (.05, .14), (0, .22)], color=BRONZE, sides=8, bevel=0, kind="metal"), (0, .04, HR+.12))]
        L += put(m, p, (0, 0, a+90))
    fl = [YD+hx(1.86, a)-hx(.0, a) for a in (120, 0)]; L += [tube([p+UP*TOP, p+UP*2.15], [.042, .028], lit(OAKL, 1.2, .85), 6) for p in fl]+[place(ball(.050, (0, 0, 2.18), BRONZE, detail=1, kind="metal"), p) for p in fl]
    l3 = part(L, "Lv3", (0, 0, 0), l2)
    for i, p in enumerate(fl): pn, k_ = pennant(p+UP*1.96, .66, .30, 3, l3, "Pennant"+"LR"[i], c=SAND, trim=OCHRE, ang=20, ph=.8*i); idle.update(k_)
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); rested(); shade_big(reach=.7, ao=.44)
    print("NOTE hound_kennels", tris(), "triangles; Foot", count(foot), "Lv2+3", count(l2), "Muzzle", tuple(round(x, 2) for x in YD+hx(1.1, WAY, TOP))); export("towers", "hound_kennels")
def collar(sp=True):
    """Lies round the neck of a hound, in the hound's own frame."""
    c, d = V((0, .325, .570)), V((0, .62, .78)).normalized(); b = [aim(lathe([(.120, -.040), (.136, -.030), (.136, .030), (.116, .040)], color=lit("8a3f22", 1.25, .9), sides=10, bevel=0), c, d)]; u = d.cross(V((1, 0, 0)))
    for i in range(7): a = math.pi*2*i/7+.22; w = V((1, 0, 0))*math.cos(a)+u*math.sin(a); b.append(aim(cone(.036, .110, (0, 0, 0), "d3dae6", 5, bevel=0, kind="metal"), c+w*.128, w))
    return b
def kennel_trim(T):
    m = {}; frame_ = lambda L, n: [(o.data.transform(T[n].matrix_world @ Matrix.Translation(-V({"Body": (0, 0, .47), "Head": NECK, "Tail": RUMP, "Fore": (0, LEGF[0][1], LEGF[0][2]), "Hind": (0, LEGR[0][1], LEGR[0][2])}[n[:4]]))), o)[1] for o in L]
    # A1: a third hound, pale as cream, in front of the north hutch
    P = hound_parts("e6cfa2", "c79a5e", "fbf5e6", "a9713c"); P["Fore"] = [o for q in ("ThighFR", "ShinFR", "ThighFL", "ShinFL") for o in P[q]]; P["Hind"] = [o for q in ("ThighRR", "ShinRR", "ThighRL", "ShinRL") for o in P[q]]
    for k in ("Body", "Head", "Tail", "Fore", "Hind"): m["A1_"+k+"C"] = frame_(P[k], k+"C")
    # B1: three heaped bowls, a sack, a great bone
    b = []
    for i, (x, y) in enumerate(((-.62, .34), (.62, .30), (.70, .02))):
        c = YD+V((x, y, TOP+.02)); b += [place(lathe([(.10, 0), (.165, .10), (.150, .11), (.13, .07), (0, .07)], color=lambda p, n: mul("8f8a80", 1.2 if n.z > .3 else .9), sides=10, bevel=0), c)]+[place(ball(.052, (.055*math.cos(k*2.1), .055*math.sin(k*2.1), .10+.03*(k == 3)), tone("a4502c", .12, .6, random.Random(k+i)), (1, 1, .8), 1), c) for k in range(4)]
    c = YD+V((-.70, .02, TOP)); b += [place(ball(.17, (0, 0, .15), lit("d8c08c", 1.1, .85), (1, .85, 1.05), 2, .10, 4), c), place(cone(.075, .10, (0, 0, .30), "d8c08c", 7, bevel=0), c), place(torus(.055, .020, (0, 0, .315), ROPE[1], seg=8, sides=4, kind="vc"), c)]+put(bone(.36, .044, k=1), YD+V((.02, -.62, TOP+.07)), (78, 0, 24)); m["B1"] = b
    # A2: collars with iron spikes, and a post with spare ones at the opening
    m["A2_BodyA"] = frame_(collar(), "BodyA"); m["A2_BodyB"] = frame_(collar(), "BodyB")
    p = YD+hx(1.02, 187, TOP); b = []
    for i in range(3): z = p+hx(.09, 270, .60-.19*i); b.append(aim(torus(.095, .024, color="8a4a26", seg=12, sides=4, kind="vc"), z, hx(1, 270, .25))); b += [aim(cone(.022, .07, (0, 0, 0), "c3cad6", 4, bevel=0, kind="metal"), z+V((math.cos(a)*.11, 0, math.sin(a)*.11)), V((math.cos(a), 0, math.sin(a)))) for a in (0, 1.05, 2.1, 3.14, 4.19, 5.24)]
    m["A2"] = b
    # B2: a line from hutch to hutch, old boots and rags of the enemy on it, to learn the scent from
    p, q = HUT[150]+hx(HD_+.30, -30, HR+.12), HUT[90]+hx(HD_+.30, 270, HR+.12); b = [tube([p.lerp(q, t)-UP*.24*t*(1-t) for t in (0, .25, .5, .75, 1)], .020, "f0dfae", 5)]; d = (q-p).normalized(); an = math.degrees(math.atan2(d.y, d.x))
    for t, k in ((.14, 0), (.32, 0), (.52, 1), (.72, 0), (.90, 0)):
        h = p.lerp(q, t)-UP*.24*t*(1-t)
        if k == 0: b += put([tube([(0, 0, 0), (0, 0, -.07)], .010, ROPE[1], 4), tube([(0, 0, -.06), (0, 0, -.24)], [.058, .050], lit("9a6236", 1.3, .9), 7), U.bx((.085, .17, .075), (0, .045, -.30), "9a6236", bevel=.016, taper=(.85, .8)), lathe([(.064, -.10), (.064, -.055)], color="d9bd84", sides=7, bevel=0)], h, (0, 0, an-75), 1.55)
        else: b += put([cloth(.24, .34, ("b8452f", "7d8a3f")[k-1], ("b8452f", "7d8a3f")[k-1], -.06, .02, False, False, 5+k, True)], h, (0, 0, an+180))
    m["B2"] = b
    # A3: a carved hound howls on the ridge of the north hutch
    b = [tube([(0, -.16, 0), (0, -.13, .13), (0, .02, .30), (0, .08, .44)], [.10, .115, .095, .070], lit("d9a564", 1.2, .72), 8), tube([(0, .05, .42), (0, .10, .53), (0, .17, .66), (0, .22, .76)], [.085, .082, .050, .030], lit("d9a564", 1.2, .72), 8), tube([(0, -.24, .02), (0, -.33, .10), (0, -.36, .24)], [.035, .032, .010], lit("c08a4c"), 5)]
    for s in (-1, 1): b += [tube([(s*.06, .10, .28), (s*.075, .13, 0)], [.045, .036], lit("c08a4c", 1.2, .85), 5), ball(.085, (s*.085, -.10, .07), lit("c08a4c", 1.2, .85), (.7, 1.2, 1), 1), tube([(s*.070, .04, .52), (s*.105, -.04, .47), (s*.105, -.10, .38)], [.034, .046, .014], "7a4a26", 5)]
    b.append(cbox((.26, .50, .06), (0, -.03, -.05), OAKD, ch=.015)); m["A3"] = put(b, HUT[90]+V((.02, .02, HR+.17)), (0, 0, -78), 1.42)
    # B3: a tall lamp on a crook by the east fence, a pot of ochre with a brush under it
    c = YD+hx(1.30, 0, TOP); b = [beam(c-UP*.02, c+UP*1.75, .085, None, OAKD, (0, 1, 0), 1, False, 4), tube([c+UP*1.70, c+V((-.05, -.02, 1.92)), c+V((-.22, -.06, 1.98)), c+V((-.36, -.10, 1.88))], [.036, .034, .028, .020], lit(OAKL, 1.2, .85), 6), place(lantern(2.1), c+V((-.36, -.10, 1.87)))]
    k = c+V((-.24, -.20, 0)); b += [place(lathe([(.085, 0), (.125, .07), (.115, .17), (.130, .19), (.105, .19), (.10, .15), (0, .15)], color=lambda p, n: mul("d8862a", 1.25) if n.z > .8 and p.z < .17 else mul("a89f90", 1.1 if n.z > .3 else .9), sides=10, bevel=0), k), tube([k+V((.02, 0, .14)), k+V((.10, .04, .42))], [.018, .016], lit(OAKL), 5)]+[place(lathe([(r, 0), (r*.8, .012), (0, .014)], color="d8862a", sides=8, bevel=0), k+V((x, y, .012))) for x, y, r in ((-.17, -.05, .055), (-.10, -.19, .035))]
    m["B3"] = b; return m
TRIMS = dict(giant_slingshot=sling_trim, war_drum=drum_trim, hound_kennels=kennel_trim)
ALL = dict(giant_slingshot=sling, round_stone=round_stone, war_drum=drum, hound=hound, hound_kennels=kennels)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(ALL))
    for n in only: RND.seed(7); reset(); REST.clear(); ALL[n]()
