"""Three towers of the land that belong to nobody: honest oak, rope, fieldstone, cream cloth, a little bronze.
    python art/build.py sw11.py --only=salvage_yard,great_storehouse,stone_terrace
    python art/build.py trim_a.py --only=salvage_yard --check     its six upgrade parts (TRIMS below)
    python art/build.py look.py --out=x "--put=salvage_yard@0,0+3^aba" --span=7 --anim=fire --times=0,.4,.6,.8,1.4
Salvage Yard: the fence runs along the edge of its four hexagons, the great heap of broken shields fills the two in the middle; a helper heaves the next one on.
Great Storehouse: a long barn, one gabled bay on each of its six hexagons, the three to the player open and full.
Stone Terrace: fieldstone walls along the edges of its hexagons in three steps, grass on top; Stand1 to Stand6 = where small towers stand."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big, rim, offset, clip_to
import kit, shapes, units as U, engines_parts as EP
OAK, OAKD, OAKL = "8f5f33", "62422a", "bd8a54"
SAND, OCHRE, CREAM, BRONZE = "eaddb9", "c98d3c", "f3ead4", "c08a45"
FIELD, IRONL = "b9b3a8", "6d7080"          # fieldstone, worn iron
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
sm = lambda a, b, t: (lambda x: x*x*(3-2*x))(max(0, min(1, (t-a)/(b-a))))
rx = lambda v, a: Matrix.Rotation(math.radians(a), 3, "X") @ V(v)
rz = lambda v, a: Matrix.Rotation(math.radians(a), 3, "Z") @ V(v)
lit = lambda c, a=1.2, b=.86: (lambda p, n: mul(c, a if n.z > .25 else b))
def put(L, at=(0, 0, 0), rot=(0, 0, 0), k=1.0): return [place(o, at, rot, k if isinstance(k, tuple) else (k,)*3) for o in L if o]
def part(L, name, at=(0, 0, 0), par=None):
    o = join([x for x in L if x], name); pivot(o, at); return parent(o, par) if par else o
def count(o): return (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(count(c) for c in o.children)
def flag(w, h, s=1): return cloth(w, h, SAND, OCHRE, .10, .018, False, False, 3+s)
def rod(a, b, r=.03, c=OAK, sides=6, r2=None): return tube([a, b], [r, r if r2 is None else r2], lit(c), sides)
def finish_(tid, foot, lv, muzzle, base, idle, fire, TI, T, **k):
    empty("Muzzle", muzzle, base); clip("idle", TI, idle, loop=True); clip("fire", T, fire); shade_big(**k)
    print("NOTE", tid, tris(), "triangles; Foot", count(foot), "Lv2+3", count(lv)); export("towers", tid)
# ================================================================ broken gear
FADED = (("9c3b30", "c9a36a"), ("5f7d3e", "d9c79a"), ("c98d3c", "7a3d2a"), ("6b5a78", "c9b98e"), ("8a5a34", "b98a52"), ("d8cba6", "8c4a35"), ("4f6d78", "cbb98c"))          # what many bands painted on their shields, sun-bleached
def wreck(r=.26, k=0, seed=1, kind="round", whole=False):
    """A shield lying flat, face up, its middle at the origin: painted in two halves, iron rim and boss, a bite out of its edge (whole=True: none)."""
    R = random.Random(seed); a, b = FADED[k % len(FADED)]; N = 9
    if kind == "round": P = [(math.cos(2*math.pi*i/N), math.sin(2*math.pi*i/N)) for i in range(N)]
    elif kind == "kite": P = [(.10, -1.25), (.62, -.35), (.74, .35), (.60, .92), (0, 1.05), (-.60, .92), (-.74, .35), (-.62, -.35), (-.10, -1.25)]
    else: P = [(.62, -1.0), (.72, 0), (.62, 1.0), (.2, 1.10), (-.2, 1.10), (-.62, 1.0), (-.72, 0), (-.62, -1.0), (0, -1.12)]
    if not whole: i = R.randrange(len(P)); x, y = P[i]; u, v = P[(i+1) % len(P)]; P[i:i+1] = [(x*.98, y*.98), (x*.42+u*.10, y*.42+v*.10), (x*.55+u*.38, y*.55+v*.38)]
    n = len(P); mb, mt = MB(), MB(); z = lambda f: r*.30*(1-f*f); Q = lambda f, h=0: [V((x*r*f, y*r*f, z(math.hypot(x, y)*f)+h)) for x, y in P]
    A, B, C, D = Q(1, -.035), Q(1, .010), Q(.84, .022), Q(.84, .004)
    for i in range(n):
        j = (i+1) % n; o = V((A[i].x+A[j].x, A[i].y+A[j].y, 0)); mt.face((A[i], A[j], B[j], B[i]), mul(IRONL, .8), o); mt.face((B[i], B[j], C[j], C[i]), mul(IRONL, 1.25), UP)
        m = (P[i][0]+P[j][0])/2; mb.face((D[i], D[j], V((0, 0, z(0)))), mul(a if (m > 0) != (k % 3 == 1 and P[i][1] > 0) else b, R.uniform(.92, 1.08)), UP)
    b_ = place(lathe([(r*.27, 0), (r*.22, r*.13), (0, r*.21)], color=IRONL, sides=6, bevel=0, kind="metal"), (0, 0, z(0)-.012)); back = MB(); back.face(A, OAKD, -UP); return join([mb.obj(), mt.obj("metal"), b_, back.obj()], "wreck")
def lay(o, at, n, spin=0.0): place(o, rot=(0, 0, spin)); return aim(o, at, n)
def blade_(l=.62, c=IRONL, broken=True):
    """A sword along +Z, its point down at the origin, the grip on top."""
    w = .042; mb = MB(); z0, z1 = 0, l*.68; e = [V((-w, 0, z0+(.05 if broken else .10))), V((w, 0, z0+(.13 if broken else .10))), V((w, 0, z1)), V((-w, 0, z1))]
    for s in (-1, 1): m0, m1 = V((0, s*.014, z0)), V((0, s*.018, z1)); mb.face((e[0], m0, m1, e[3]), mul(c, 1.35), (0, s, 0)); mb.face((m0, e[1], e[2], m1), mul(c, .95), (0, s, 0))
    return join([mb.obj("metal"), place(cbox((.20, .05, .04), color="8a7f74", ch=.01, kind="metal"), (0, 0, z1)), tube([(0, 0, z1+.03), (0, 0, l-.03)], [.022, .022], "5c3820", 5), ball(.034, (0, 0, l), "8a7f74", detail=1, kind="metal")], "sword")
def helm(r=.13, c=IRONL, horns=True, seed=1):
    """An empty helmet on z=0, dented, one horn gone."""
    b = [lathe([(r*1.02, 0), (r*1.10, r*.22), (r*.96, r*.70), (r*.58, r*1.10), (0, r*1.28)], color=lambda p, n: mul(c, 1.35 if n.z > .5 else .95), sides=7, bevel=0, kind="metal"), torus(r*1.10, r*.14, (0, 0, r*.18), "8a6a4a", seg=8, sides=3)]
    if horns: b.append(tube([(r*.9, 0, r*.5), (r*1.55, 0, r*.75), (r*1.75, 0, r*1.45)], [r*.30, r*.22, .004], "bone", 5))
    return join(b, "helm")
# ================================================================ the helper
def fellow(shirt=CREAM, hood=OCHRE):
    """A stocky helper, .82 tall, facing +Y. Returns (legs, body, arms), arms pointing forward and down; shoulders at SH."""
    legs = []
    for s in (-1, 1): legs += [tube([(s*.075, 0, .27), (s*.085, .01, .06)], [.066, .058], "6e5138", 6), U.bx((.10, .17, .08), (s*.085, .03, 0), "4a2f1d", bevel=.018, taper=(.85, .8))]
    body = [lathe([(.165, .20), (.158, .30), (.150, .42), (.125, .54), (.06, .60)], color=lambda p, n: mul(shirt, 1.0 if p.z > .30 else .86), sides=10, bevel=0), place(torus(.158, .020, color="6b4527", seg=10, sides=4, kind="vc"), (0, 0, .315)), place(cbox((.17, .02, .20), color="8a5a34", ch=.006), (0, .145, .24), (-6, 0, 0))]
    body += [ball(.090, (0, .015, .685), "skin", (.95, .95, 1.05), 1), lathe([(.150, .545), (.128, .600), (.118, .66), (.112, .72), (.075, .80), (0, .845)], (0, -.012, 0), lambda p, n: mul(hood, 1.15 if n.z > .4 else .9), 9, bevel=0), U.bx((.13, .02, .11), (0, .100, .635), "skin", bevel=.02), U.bx((.030, .035, .035), (0, .122, .675), mix("skin", "d9765a", .4), bevel=0)]
    arms = []
    for s in (-1, 1): a, e, h = V((s*.150, .0, .525)), V((s*.185, .10, .40)), V((s*.13, .24, .34)); arms += [ball(.060, a, shirt, detail=1), tube([a, e, e.lerp(h, .4)], [.056, .050, .046], lit(shirt, 1.05, .85), 6), tube([e.lerp(h, .35), h], [.040, .036], "skin", 5), ball(.048, h, "6b4527", detail=1)]
    return legs, body, arms
HIP, SH, HAND = V((0, 0, .27)), V((0, 0, .525)), V((0, .24, .34))
# ================================================================ Salvage Yard
HC, HA, HB, HH = V((-.02, .10, TOP-.02)), 1.13, .88, .98          # the great heap: its middle, half its length and width, its height; it lies 30 degrees turned, across the two middle hexagons
def heap_z(x, y, a=HA, b=HB, h=HH):
    p = rz((x, y, 0), -30); d = math.hypot(p.x/a, p.y/b); return h*max(0, 1-d**1.7)
def heap_n(x, y, **k): e = .05; return V((heap_z(x-e, y, **k)-heap_z(x+e, y, **k), heap_z(x, y-e, **k)-heap_z(x, y+e, **k), 2*e)).normalized()
GATE = V((.75, -2.02, TOP)); MAN = V((.75, -1.66, TOP)); SLED = V((.75, -1.12, TOP))
def salvage_yard():
    foot = neutral_foot("salvage_yard", False, lambda x, y: heap_z(x-HC.x, y-HC.y) > .25); R = random.Random(11); b = []; idle, fire = {}, {}; T, TI = 1.9, 3.0
    # ---- the fence: boards of all kinds along the edge of the four hexagons, low toward the player, a gap for the gate
    E = rim("salvage_yard"); O = [V((*p, TOP-.03)) for p in offset([e[0] for e in E], .20)]; n = len(O)
    for k in range(n):
        p, q = O[k], O[(k+1) % n]; d = (q-p).normalized(); o = d.cross(UP); L = (q-p).length; gate = E[k][1] == 3 and E[k][2] == 4; H = .30 if o.y < -.3 else .40 if o.y < .3 else .52; a = math.degrees(math.atan2(d.y, d.x)); m = max(2, round(L/.215))
        c = p-O[k-1]; h = H+.12+R.uniform(0, .05); b += [cyl(.066, h, p, lit(OAKD, 1.5, 1.0), .058, 6, bevel=0), cone(.075, .06, p+UP*h, OAKL, 6, bevel=0)]
        if gate: continue
        b.append(tube([p+UP*H*.62+o*.035, q+UP*H*.62+o*.035], .034, lit(OAKD, 1.5, 1.0), 4))
        for i in range(m):
            if R.random() < .06: continue
            w = L/m/2-.006; hh = H+R.uniform(-.05, .07); s = R.choice((-1, 1)); cc = mul(tone(R.choice((OAK, "a5733f", "9b8468", "7c5534")), .10, .8, R), 1.1); t = R.choice((0, .05)); pts = [(-w, 0), (w, 0), (w, hh-(t if s > 0 else 0)), (0, hh+t*.4), (-w, hh-(t if s < 0 else 0))]
            b.append(place(cprism(pts, .042, color=lambda p_, n_, cc=cc: mul(cc, 1.35 if n_.z > .3 else .98 if abs(n_.y) > .8 else .65)), p.lerp(q, (i+.5)/m), (R.uniform(-4, 4), R.uniform(-3, 3), a)))
        if (o.y < .4 and k % 2 or k == 6) and not (E[k][1] == 2 and E[k][2] == 4): r = R.uniform(.17, .21); w_ = wreck(r, k, k, R.choice(("round", "kite", "tall"))); lay(w_, p.lerp(q, .5+R.uniform(-.1, .1))+o*.065+UP*(H*.68), o+UP*.30, R.uniform(0, 360) if k % 3 else 0); b.append(w_)
    for s in (-1, 1): p = GATE+V((s*.40, .02, 0)); b.append(place(plank(.42, .30, .05, OAK, 1, 2, 5+s), p+V((s*.12, .20, .20)), (90, 0, 90+s*24)))          # the two leaves of the gate stand open
    b.append(place(lathe([(1.0, 0), (.93, .022), (0, .030)], color=lambda p, n: mul("a98a63", .94+.10*noise.noise(p*4)), sides=16, bevel=0), HC+V((.05, -.10, .015)), (0, 0, 30), (1.20, .98, 1)))          # trodden earth
    # ---- helmets and spears in the north corner, a lantern on a post
    c = V((-.42, 1.62, TOP))
    for x, y, z, s, r in ((-.16, 0, 0, 1, .16), (.17, .05, 0, 2, .15), (.0, .08, .17, 4, .16)): b.append(place(helm(r, ("7c808e", "8a7055", "5f6270", "9a8f80")[s-1], s % 2, s), c+V((x, y, z)), (0, 8*s-20, 95*s)))
    for i, x in enumerate((-.94, -.86, -.78)): b += [rod((x, 1.62, TOP), (x-.10+.07*i, 2.02, 1.02-.06*i), .020, "b98a54", 5), aim(cone(.045, .15, color=IRONL, sides=4, bevel=0, kind="metal"), (x-.10+.07*i, 2.02, 1.02-.06*i), (-.1, .42, .9))]
    p = V((1.36, .92, TOP)); b += [cyl(.05, 1.12, p, lit(OAKD, 1.5, 1.0), .042, 7, bevel=0), rod(p+UP*1.04, p+V((-.26, -.04, 1.08)), .026, OAK)]; hk = p+V((-.24, -.04, 1.06)); ln = place(lantern(1.15), hk)
    base = strip_down(join(b, "Base"), -.85); parent(part([ln], "Lantern", hk), base); idle[bpy.data.objects["Lantern"]] = {"rot": [(TI*k/8, (6*math.sin(2*math.pi*k/8), 5*math.sin(2*math.pi*k/8+1), 0)) for k in range(9)]}
    # ---- the great heap
    h = []; mb = MB(); N, M = 16, 5; P = lambda i, j: (lambda a, f: (lambda q: V((q.x, q.y, heap_z(q.x, q.y)*(1+.18*noise.noise(q*5+V((0, 0, 3)))))))(rz((HA*f*math.cos(a), HB*f*math.sin(a), 0), 30)))(2*math.pi*(i % N)/N, 1-j/M)
    for j in range(M):
        for i in range(N): mb.face((P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)), mul(R.choice(("6b5442", "5a4a40", "77706e", "7d5a3c")), R.uniform(.85, 1.15)), UP)
    h.append(mb.obj())
    for i, (r, a, s, kd, q) in enumerate(((.93, 268, .30, "round", 0), (.90, 312, .27, "tall", 1), (.86, 226, .28, "kite", 2), (.88, 188, .27, "round", 3), (.90, 352, .28, "round", 5), (.84, 30, .27, "kite", 6), (.88, 100, .27, "round", 4),
        (.60, 285, .31, "round", 3), (.56, 240, .30, "tall", 5), (.60, 330, .29, "kite", 0), (.58, 195, .29, "round", 1), (.56, 50, .28, "round", 2), (.30, 262, .33, "round", 2), (.30, 330, .28, "round", 4), (.26, 170, .28, "kite", 3))):
        p = rz((HA*r*math.cos(math.radians(a)), HB*r*math.sin(math.radians(a)), 0), 30); nn = heap_n(p.x, p.y)+UP*.35+V([R.uniform(-.22, .22) for _ in range(3)]); h.append(lay(wreck(s, q, i+20, kd), V((p.x, p.y, heap_z(p.x, p.y)+.045)), nn, R.uniform(0, 360)))
    h.append(lay(wreck(.34, 0, 3, "round"), (0, -.02, HH+.02), (.10, -.45, 1), 40))
    for x, y, lean, l in ((-.42, -.28, (-.35, -.25, 1), .66), (.52, .22, (.45, .05, 1), .72), (.16, .36, (.1, .35, 1), .62), (-.60, .10, (-.5, .1, 1), .6), (.34, -.50, (.30, -.45, 1), .56)): h.append(aim(blade_(l), (x, y, heap_z(x, y)-.12), lean))
    for x, y, r, c, a in ((.02, -.66, .15, "7c808e", 40), (-.72, -.52, .13, "8a7055", 200), (.80, -.02, .14, "5f6270", 300)): h.append(lay(helm(r, c, True), (x, y, heap_z(x, y)-.01), heap_n(x, y)+UP, a))
    for x, y, e in ((-.20, .30, (-.42, .62, 1.75)), (.40, .10, (.92, .44, 1.45))): h += [rod((x, y, .5), e, .020, "b98a54", 5), aim(cone(.05, .17, color=IRONL, sides=4, bevel=0, kind="metal"), e, V(e)-V((x, y, .5)))]
    heap = part(put(h, HC), "Heap", HC, base)
    # ---- the sled with the next shield, the helper behind it
    s_ = []
    for s in (-1, 1): s_.append(tube([(s*.20, -.26, .045), (s*.20, .22, .045), (s*.20, .34, .10), (s*.20, .37, .19)], [.030, .032, .028, .022], lit(OAKD, 1.4, .95), 5))
    s_ += [place(plank(.52, .12, .04, OAKL, 0, 1, 30+i), (0, -.20+.145*i, .075)) for i in range(4)]+[rope((-.20, .37, .17), (.20, .37, .17), .07, .013, 5)]; sled = part(put(s_, SLED), "Sled", SLED, base)
    LD = SLED+V((0, 0, .17)); load = part([lay(wreck(.27, 0, 77, "round"), LD, (0, -.25, 1), 20)], "Load", LD, base)
    legs, body, arms = fellow(); b = put(legs, MAN); lg = part(b, "Legs", MAN, base); hp, sh = MAN+HIP, MAN+SH; man = part(put(body, MAN), "Helper", hp, base); arm = part(put(arms, MAN), "Arms", sh, man)
    lean = lambda t: -44*sm(.02, .20, t)*(1-sm(.24, .46, t))+16*sm(.24, .46, t)*(1-sm(.48, .62, t))-26*sm(.48, .62, t)*(1-sm(.75, 1.10, t))
    lift = lambda t: -8*sm(.02, .20, t)+150*sm(.22, .46, t)-95*sm(.50, .64, t)-47*sm(.80, 1.2, t); hand = lambda t: hp+rx(SH-HIP+rx(HAND-SH, lift(t)), lean(t))
    ts = [i/30 for i in range(round(T*30)+1)]; TOPH = HC+V((.06, -.25, HH*.95)); ld, lr, ls = [], [], []; t0, t1 = .22, .58; off = LD-hand(t0); rel = hand(t1)+V((0, .10, .10)); OUT = GATE+V((0, -.12, .30))
    for t in ts:
        if t <= t0: q, a, k_ = LD, 0, 1
        elif t <= t1: u = sm(t0, t1, t); q, a, k_ = hand(t)+off.lerp(V((0, .10, .10)), u), 40*u, 1
        elif t <= .80: u = (t-t1)/(.80-t1); q, a, k_ = rel.lerp(TOPH, u)+UP*.75*4*u*(1-u), 40-400*u, 1
        elif t <= 1.0: q, a, k_ = TOPH-UP*.10*sm(.8, 1.0, t), -360, 1-.999*sm(.84, .98, t)
        elif t <= 1.27: q, a, k_ = OUT, -360, .001
        else: u = min(1, (t-1.27)/.30); q, a, k_ = OUT.lerp(LD, u)+UP*.62*4*u*(1-u), -360, min(1, .3+u*3)          # the next one comes over the gate
        ld.append((t, q-LD)); lr.append((t, (a, 0, 0))); ls.append((t, k_))
    fire[load] = {"loc": ld, "rot": lr, "scale": ls}; fire[man] = {"rot": [(t, (lean(t), 0, 0)) for t in ts]}; fire[arm] = {"rot": [(t, (lift(t), 0, 0)) for t in ts]}
    fire[heap] = {"scale": [(0, 1), (.80, 1), (.86, (1.07, 1.07, .86)), (.96, (.96, .96, 1.12)), (1.06, (1.02, 1.02, .96)), (1.17, 1), (T, 1)]}; fire[sled] = {"loc": [(0, (0, 0, 0)), (1.56, (0, 0, 0)), (1.61, (0, .05, -.015)), (1.72, (0, 0, 0)), (T, (0, 0, 0))]}
    si = lambda k, m=1, ph=0: math.sin(2*math.pi*m*k/12+ph); idle[man] = {"rot": [(TI*k/12, (1.5*si(k, 2)-1, 0, 9*si(k))) for k in range(13)]}; idle[arm] = {"rot": [(TI*k/12, (3*si(k, 2, 1), 0, 0)) for k in range(13)]}
    # ---- level 2: high gate posts with crossed swords and a whole shield each (nothing over the gate: the helper must be seen), a second heap in the north, iron on the posts
    L = []; g = GATE+V((0, -.02, 0))
    for s in (-1, 1): p = g+V((s*.47, 0, 0)); L += [beam(p-UP*.03, p+UP*1.02, .13, None, OAK, (0, 1, 0), 1, False, 4+s), place(cone(.115, .13, color=OAKL, sides=4, bevel=0, spin=.5), p+UP*1.02), strap(p+UP*.30, UP, .13, None, .06, "iron", (0, 1, 0)), lay(wreck(.21, 2, 5, "round", True), p+V((0, -.085, .74)), (0, -1, .30), 0)]+[place(blade_(.60, "8a8f9e", False), p+V((-t*.20, -.075, .52)), (0, t*42, 0)) for t in (-1, 1)]
    for i, (x, y, r, kd, q, z) in enumerate(((-1.08, 1.10, .27, "round", 5, .06), (-.80, .96, .24, "tall", 2, .07), (-1.24, 1.30, .23, "round", 1, .08), (-1.00, 1.24, .26, "kite", 0, .20), (-1.05, 1.08, .24, "round", 3, .30))): L.append(lay(wreck(r, q, i+60, kd), (x, y, TOP+z), (R.uniform(-.4, .4), -.5, 1), 70*i))
    lv = part(L, "Lv2", (0, 0, 0), base); L = []
    for s in (-1, 1): p = g+V((s*.47, 0, 1.08)); q = part([tube([p, p+UP*.58], [.022, .016], lit(OAKL), 5)], "Mast"+"LR"[s > 0], p, lv); pn, k_ = pennant(p+UP*.50, .40, .17, 3, lv, "PennantG"+"LR"[s > 0], c=SAND, trim=OCHRE, ang=15, ph=s); idle.update(k_)
    # ---- level 3: the arms of a giant behind the heap: an axe as high as a mast and a huge bronze-bossed shield; a bronze crest on the gate
    c = V((.10, .98, TOP)); L = [rod(c+V((-.10, .12, -.02)), c+V((.12, -.02, 2.02)), .062, OAKL, 8), aim(lathe([(.075, 0), (.085, .05), (0, .16)], color=BRONZE, sides=8, bevel=0, kind="metal"), c+V((.12, -.02, 2.0)), UP)]; ax = [(-.02, -.20), (.16, -.24), (.46, -.42), (.58, -.10), (.58, .14), (.46, .42), (.16, .22), (-.02, .20)]
    L += [place(cprism(ax, .07, color=lambda p, n: mul("8d93a3", 1.35 if n.z > .3 or abs(n.y) > .9 and p.x > .3 else 1.0), kind="metal"), c+V((.10, 0, 1.66)), (0, 4, -10)), place(cprism([(-x*.55, z*.62) for x, z in ax][::-1], .07, color="6d7080", kind="metal"), c+V((.10, 0, 1.66)), (0, 4, -10)), place(lash((0, 0, 0), UP, .066, 4, .035, 8), c+V((.10, .0, 1.66)))]
    L += [lay(wreck(.56, 5, 91, "tall"), c+V((-.62, -.12, .92)), (-.15, -.85, .55), 8), rod(c+V((-.62, .12, 0)), c+V((-.62, .0, .95)), .05, OAKD)]
    L += [place(lathe([(.125, 0), (.125, .05), (0, .19)], color=BRONZE, sides=4, bevel=0, kind="metal", spin=.5), g+V((s*.47, 0, 1.03))) for s in (-1, 1)]
    l3 = part(L, "Lv3", (0, 0, 0), lv)
    finish_("salvage_yard", foot, lv, HC+UP*(HH+.35), base, idle, fire, TI, T, reach=.7, ao=.46)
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
def coins(p, r, h, n=7, seed=1):
    """A heap of coins with a few that slid off."""
    R = random.Random(seed); return [place(lathe([(r, 0), (r*.62, h*.62), (0, h)], color=lambda q, m: mul("gold", 1.15 if m.z > .8 else .95), sides=8, bevel=0, kind="metal"), p)]+[lay(lathe([(.045, 0), (.045, .016)], color="gold", sides=6, bevel=0, kind="metal"), V(p)+hx(r*R.uniform(.35, 1.0), 360*i/n, h*R.uniform(.25, .6)), hx(.5, 360*i/n)+UP) for i in range(n)]
def ingots(p, c=BRONZE, n=3, a=0):
    return put([place(cbox((.20, .085, .07), (0, y, z), c, ch=.012, taper=.8, kind="metal")) for y, z in ((-.10, 0), (0, 0), (.10, 0), (-.05, .072), (.05, .072), (0, .144))[:n]], p, (0, 0, a))
def yard_trim(T):
    m = {}; c = V((-1.10, -.66, TOP)); b = []
    # A1: a long sled on iron runners in the south-west corner, loaded. B1: two bins there, coins and buckles sorted
    for s in (-1, 1): b += [tube([(-.46, s*.17, .05), (.36, s*.17, .05), (.50, s*.17, .13), (.53, s*.17, .27)], [.030, .032, .030, .026], "8a8f9e", 5, "metal")]+[rod((x, s*.17, .06), (x, s*.17, .15), .026, OAKD, 5) for x in (-.32, .22)]
    b += [place(plank(.92, .125, .045, OAKL, 1, 1, 40+i), (-.04, -.135+.135*i, .14)) for i in range(3)]+[rope((.52, -.17, .25), (.52, .17, .25), .06, .015, 5), lay(wreck(.22, 3, 41), (-.24, .02, .23), (.1, -.2, 1), 30), lay(wreck(.20, 1, 42), (.10, -.02, .24), (-.25, -.2, 1), 100)]; m["A1"] = put(b, c+V((.12, .02, 0)), (0, 0, 20), .88); b = []
    for x, g in ((-.23, 1), (.21, 0)):
        for sx, sy, w, d in ((0, -1, .40, .035), (0, 1, .40, .035), (-1, 0, .035, .32), (1, 0, .035, .32)): b.append(cbox((w, d, .27 if sy >= 0 else .20), (x+sx*.185, sy*.15, 0), tone(OAK, .1, .7), ch=.008))
        b += coins((x, 0, .14), .17, .17, 6) if g else [place(lathe([(.17, 0), (.12, .09), (0, .14)], color="5f6270", sides=8, bevel=0, kind="metal"), (x, 0, .14))]+[lay(torus(.05, .014, seg=6, sides=4, color=(BRONZE, "a9b4c2")[i % 2]), (x+hx(.10, 72*i).x, hx(.10, 72*i).y, .24), hx(.7, 72*i)+UP) for i in range(5)]
    m["B1"] = put(b, c+V((.10, -.01, 0)), (0, 0, 6), .94)
    # A2: a hoist in the east, a troll's helmet on its hook. B2: a grindstone in an oak frame
    c = V((1.14, .30, TOP)); p = c+V((.16, .20, 0)); q = p+V((-.10, -.44, 1.36)); b = [beam(p-UP*.03, p+UP*1.45, .12, None, OAK, (0, 1, 0), 1, False, 5), beam(p+V((.03, .16, 1.38)), p+V((-.12, -.56, 1.38)), .10, None, OAK, cuts=1, rings=False, seed=6), rod(p+UP*.98, p+V((-.07, -.34, 1.34)), .034, OAKD), place(lash((0, 0, 0), UP, .062, 3, .03, 7), p+UP*1.36), rod(q, q-UP*.36, .016, ROPE[0], 5), torus(.045, .014, q-UP*.38, "8a8f9e", (90, 0, 0), 7, 4)]
    b += [place(helm(.27, "8a6a4a", False), q-UP*.76)]+[tube([q+V((s*.24, 0, -.62)), q+V((s*.44, -.02, -.56)), q+V((s*.50, -.04, -.34))], [.075, .055, .006], "bone", 6) for s in (-1, 1)]+[place(cbox((.05, .05, .24), color="5f6270", ch=.01, kind="metal"), q+V((0, -.28, -.76))), place(torus(.285, .035, color="5f6270", seg=9, sides=4), q-UP*.70)]; m["A2"] = b
    b = [place(aim(lathe([(.10, -.075), (.31, -.075), (.325, -.05), (.325, .05), (.31, .075), (.10, .075)], color=lambda p, n: mul("b9b3a8", 1.12 if abs(n.x) < .3 else .92), sides=14, bevel=0), (0, 0, .44), (1, 0, 0))), rod((-.24, 0, .44), (.24, 0, .44), .036, "4a4d58"), tube([(.23, 0, .44), (.25, .10, .54), (.33, .10, .54)], .022, "4a4d58", 5, "metal"), cbox((.24, .52, .13), (0, 0, 0), tone(OAKD), ch=.02), place(cbox((.18, .46, .02), color="6fb1d8", ch=0), (0, 0, .125))]
    for s in (-1, 1): b += [beam((s*.17, t*.24, .0), (s*.17, t*.02, .46), .065, None, OAK, (1, 0, 0), 0, False, s+t) for t in (-1, 1)]
    m["B2"] = put(b, c+V((.06, -.02, 0)), (0, 0, 62), 1.12)
    # A3: a clay oven that glows by the gate, ingots beside it. B3: whole, clean shields and swords along the low fence
    c = V((1.24, -1.10, TOP)); b = [lathe([(.225, 0), (.245, .10), (.225, .26), (.15, .42), (.105, .50), (.115, .74), (.085, .76)], color=lambda p, n: mul("c08a5e", (1.18 if n.z > .3 else .95)*(.8 if p.z > .60 else 1)), sides=11, bevel=0), place(lathe([(.085, 0), (0, .01)], color="gold", sides=8, bevel=0, kind="glow_ember"), (0, 0, .755)), torus(.235, .022, (0, 0, .30), "6d7080", seg=11, sides=4)]
    b += [place(cprism(arch(.19, .20), .08, color="7a4a30"), (0, -.215, .03)), place(cprism(arch(.13, .15), .09, color="gold", kind="glow_fire"), (0, -.216, .045))]; m["A3"] = put(b, c, (0, 0, -28))+ingots(c+V((-.02, -.38, 0)), "e0a65a", 6, 20)
    b = [tube([(-1.24, -1.165, TOP+.27), (-.26, -1.165, TOP+.27)], .026, lit(OAKL), 5)]
    for i, x in enumerate((-1.08, -.75, -.42)): b.append(lay(wreck(.165, 5, 70, "round", True), (x, -1.20, TOP+.20), (0, -1, .42), 0))
    for x in (-.915, -.585): b.append(place(blade_(.46, "d4dbe6", False), (x, -1.20, TOP-.02), (14, 0, 0)))
    m["B3"] = b; return m
# ================================================================ Great Storehouse
# Built along X, one row of bays to -Y (toward the player), one to +Y, then turned by 30 degrees: that is how its two rows of hexagons lie.
YAW = -30; ROWS = {-1: (-1.299, .433, 2.165), 1: (-2.165, -.433, 1.299)}          # the middle of each bay; the hexagons' middles lie at y = -.75 and +.75
EAVE, PEAK, WB, FR = .82, 1.62, .74, 1.02          # height of eaves and ridge, half a bay's width, where its front wall stands
STRAW = ("c8a462", "bf9a58", "d0ae6e", "b99150")
def thatch(p0, p1, w, z0, z1, seed=1, cols=3, over=.10):
    """A thick straw roof with its ridge from p0 to p1 (x, y): two slopes in three courses, each with a shaggy lip, a roll of straw on the ridge held by rods."""
    R = random.Random(seed); mb = MB(); a, b = V((*p0, 0)), V((*p1, 0)); d = (b-a).normalized(); s = d.cross(UP); L = (b-a).length; W = w+over; th = .085; n = max(2, round(L/.37))
    for e in (-1, 1):
        for c in range(cols):
            f0, f1 = 1-c/cols, 1-(c+1)/cols-.03; pt = lambda u, f, h: a+d*u+s*(e*W*f)+UP*(z1-(z1-z0+.10)*f**.92+h)
            for i in range(n):          # bundles of straw, their lower ends cut ragged: no two reach equally far down
                q = 2; tint = R.uniform(.96, 1.04); k0 = mix(STRAW[0], STRAW[2], R.random())
                for m in range(q):
                    u0, u1 = L*(i+m/q)/n, L*(i+(m+1)/q)/n; r0, r1 = R.uniform(-.035, .035)-.02*(m % 2), R.uniform(-.035, .035); k = mul(k0, tint*R.uniform(.97, 1.03)); g = .004 if m == 0 else 0
                    A, B, C, D = pt(u0+g, max(0, f1), .012), pt(u1, max(0, f1), .012), pt(u1, f0+r1, .034), pt(u0+g, f0+r0, .034); mb.face((A, B, C, D), [mul(k, .84), mul(k, .84), mul(k, 1.12), mul(k, 1.12)], UP+s*e*.6); mb.face((D, C, C-UP*th*(1-.3*(m % 2)), D-UP*th), [mul(k, .78), mul(k, .78), mul(k, .52), mul(k, .52)], s*e)
        for u, o in ((0, -1), (L, 1)):          # the cut edge of the straw at both ends
            G = [a+d*u+s*(e*W*f)+UP*(z1-(z1-z0+.10)*f**.92+.02) for f in (1, .66, .33, 0)]; mb.face(G+[g-UP*.13 for g in G[::-1]], mul(STRAW[1], .86), d*o)
    r = tube([a-d*.03+UP*(z1+.02), a.lerp(b, .5)+UP*(z1+.045), b+d*.03+UP*(z1+.02)], [.080, .072, .080], lambda p, q: mul(STRAW[2], 1.12 if q.z > .3 else .82), 6); t = []
    for u in [L*(i+.5)/max(2, round(L/.55)) for i in range(max(2, round(L/.55)))]: q = a+d*u+UP*(z1+.03); t += [tube([q-s*.17-UP*.115, q+UP*.075, q+s*.17-UP*.115], .020, OAKD, 4)]
    return [mb.obj(), r]+t
def bay_wall(x, e, open_, seed):
    """The gable front of one bay, facing e*Y: fieldstone foot, oak boards, posts; open_: a wide mouth, else a double door."""
    R = random.Random(seed); y = e*FR; b = []; w = WB-.05; top = lambda u: EAVE+(PEAK-EAVE-.10)*(1-abs(u)/w); N = 7; hole = lambda u: (.90 if abs(u) < .52 else 0)
    for i in range(N):
        u0, u1 = -w+2*w*i/N, -w+2*w*(i+1)/N; um = (u0+u1)/2; z0 = max(TOP-.02, hole(um)+TOP-.17 if hole(um) else 0); c = mul(tone(R.choice((OAK, "a5733f", "9a7a55")), .08, .7, R), 1.05); g = .006
        b.append(cprism([(x+u0+g, z0), (x+u1-g, z0), (x+u1-g, top(u1)), (x+um, top(um)), (x+u0+g, top(u0))], .05, (0, y, 0), lambda p, n, c=c: mul(c, 1.0 if abs(n.y) > .7 else .6)))
    post = (lambda p, q, k, i: beam(p, q, k, None, OAKD, (0, 1, 0), 0, False, i)) if open_ else (lambda p, q, k, i: cbox((k, k, q[2]-p[2]), p, lit(OAKD, 1.3, 1.0), ch=0))          # the side away from the player gets the plain ones
    b += [post((x+s*w, y+e*.02, TOP-.02), (x+s*w, y+e*.02, EAVE-.05), .11, seed+s) for s in (-1, 1)]+[post((x+s*.50, y+e*.035, TOP), (x+s*.50, y+e*.035, .86), .085, seed+3+s) for s in (-1, 1)]
    b += [beam((x-.55, y+e*.045, .895), (x+.55, y+e*.045, .895), .10, .09, OAKD, cuts=1, rings=False, seed=seed)]
    if open_: b.append(cbox((1.0, .02, .84), (x, y-e*.30, TOP), "33231a", ch=0))
    else:
        b += [cbox((.24, .46, .035), (x+.26*i, y+e*.28, TOP+.012), lit(mul((OAKL, OAK, "9b8468")[i], .95), 1.12, .8), (e*5, 0, R.uniform(-3, 3)), ch=0) for i in (-1, 0, 1)]          # a ramp of boards to the door
        for s in (-1, 1): b.append(place(plank(.74, .46, .045, "a5733f", 0, 4, seed+s), (x+s*.24, y+e*.01, TOP+.38), (90, 90, 0) if e < 0 else (-90, 90, 0)))
        b += [rod((x-.46, y+e*.055, z), (x+.46, y+e*.055, z), .026, OAKD, 4) for z in (TOP+.18, TOP+.62)]
    return b
def sack(r=.15, h=.26, c="d9c092", seed=1):
    R = random.Random(seed); return [lathe([(r*.80, 0), (r*1.05, h*.22), (r*.98, h*.62), (r*.42, h*.90), (r*.30, h*.96), (r*.46, h*1.12)], color=lambda p, n: mul(c, 1.10 if n.z > .3 else .95), sides=7, bevel=0, spin=R.random()), torus(r*.34, r*.11, (0, 0, h*.93), ROPE[1], seg=5, sides=3, kind="vc")]
def log_(p, d, r=.075, l=.5, c="8a5f3b"): return aim(cyl(r, l, color=lambda q, n: mul("e9c78e", 1.05) if abs(n.z) > .8 else mul(c, 1.15), sides=7, bevel=0), V(p)-V(d)*l/2, d)
def goods(kind):
    """What lies in the mouth of an open bay and spills out over its forecourt, middle at the origin, front to -Y."""
    if kind == "Grain":
        b = [lathe([(.40, 0), (.31, .13), (.15, .30), (0, .37)], color=lambda p, n: mul("f0c04a", 1.0+.10*noise.noise(p*14)), sides=11, bevel=0)]
        for x, y, s, a in ((-.40, -.06, 1, 0), (.40, -.02, 2, 0), (.30, -.27, 3, 0)): b += put(sack(.15, .28, seed=s), (x, y, 0))
        return b+[tube([(.06, -.18, .20), (.20, -.36, .52)], [.020, .018], OAKL, 5), place(cbox((.15, .03, .17), color=OAKD, ch=.008), (.04, -.17, .10), (30, 0, 20))]
    if kind == "Wood": return [log_((x, 0, z), (0, 1, 0), .088, .62+.04*(i % 3)) for i, (x, z) in enumerate(((-.36, .085), (-.18, .085), (0, .085), (.18, .085), (.36, .085), (-.27, .235), (-.09, .235), (.09, .235), (.27, .235), (-.09, .385), (.09, .385)))]
    R = random.Random(8); return [hewn(.27, .25, .19, (x, y, z), c, (0, 0, a), .06, 1, .02, i+2) for i, (x, y, z, a, c) in enumerate(((-.30, .02, 0, 4, FIELD), (0, .04, 0, -3, "c9c1b4"), (.30, .02, 0, 5, "a9a39a"), (-.17, -.24, 0, 12, "c2b8a6"), (.14, -.25, 0, -8, FIELD), (-.15, .02, .19, -6, "c9c1b4"), (.15, .02, .19, 8, FIELD), (0, .0, .38, 14, "d2cabb")))]
W_ = lambda x, y, z=0.0: rz((x, y, z), YAW)          # a place in the barn's own measure -> in the model's
def great_storehouse():
    foot = neutral_foot("great_storehouse", False, lambda x, y: (lambda p: any(abs(p.x-u) < .80 and 0 <= p.y*e < FR-.05 for e in (-1, 1) for u in ROWS[e]))(rz((x, y, 0), -YAW))); b = []; idle, fire = {}, {}; T, TI = 1.8, 3.0; R = random.Random(4)
    # ---- the long house: a stone foot under the ends, boards, and a gabled bay on each hexagon
    for e in (-1, 1):
        for i, x in enumerate(ROWS[e]):
            b += bay_wall(x, e, e < 0, 10*i+e+3)+thatch((x, 0), (x, e*(FR+.17)), WB, EAVE, PEAK, 20*i+e+5)
            b += [cbox((.03, FR-.02, EAVE-TOP+.06), (x+s*(WB-.05), e*FR/2, TOP-.02), OAK, ch=0) for s in (-1, 1)]
            for s in (-1, 1): b.append(rod((x+s*.10, e*(FR+.10), PEAK+.16), (x-s*(WB*.30), e*(FR+.12), PEAK-.42), .030, OAKL, 5))          # crossed boards on the gable
            if e < 0: b += [hewn(.17, .15, .24, (x+s*(WB-.02), e*(FR+.02), TOP-.03), FIELD, rough=.08, seed=i+35+5*s) for s in (-1, 1)]
    b += thatch((-2.30, .0), (2.30, .0), .60, 1.20, 1.86, 77, 3, .06)          # no longer than both rows stand side by side: the ends step back as the hexagons do
    for s in (-1, 1): b.append(place(cprism([(-.58, 1.0), (.58, 1.0), (.58, 1.18), (0, 1.78), (-.58, 1.18)], .05, (0, 0, 0), lit("a5733f", 1.1, .98), (0, 0, 90)), (s*2.16, 0, 0)))
    for s, c in ((-1, -2.165), (1, 2.165)):          # where the rows step back the end of a bay stands free: boards close it, a post in the corner
        zt = lambda x, c=c: min(1.50, PEAK-.10-(PEAK-EAVE)*abs(x-c)/WB); X = [s*(2.0+.214*i) for i in range(5)]
        for i in range(4):
            u0, u1 = sorted((X[i], X[i+1])); cc = mul(tone((OAK, "a5733f", "9a7a55")[i % 3], .05, .7, R), 1.05); b.append(cprism([(u0+.005, TOP-.02), (u1-.005, TOP-.02), (u1-.005, zt(u1)), (u0+.005, zt(u0))], .05, (0, s*.01, 0), lambda p, n, cc=cc: mul(cc, 1.0 if abs(n.y) > .7 else .6)))
        b += [cbox((.11, .11, EAVE-.08), (s*2.855, s*.02, TOP-.02), lit(OAKD, 1.3, 1.0), ch=0), cbox((.92, .035, .07), (s*2.42, -s*-.045*-1, .62), OAKD, ch=0)]
    # ---- the hoist beam over the middle bay
    x = ROWS[-1][1]; b += [beam((x, -FR+.05, 1.30), (x, -FR-.46, 1.30), .10, .11, OAKD, cuts=0, rings=True, seed=6), torus(.05, .018, (x, -FR-.38, 1.22), "4a4d58", (90, 0, 90), 8, 4)]
    base = strip_down(join(put(b, rot=(0, 0, YAW)), "Base"), -.8)
    # ---- the goods, each a part of its own; the sack that goes up
    G = []
    for k, x in zip(("Grain", "Wood", "Stone"), ROWS[-1]): p = W_(x, -FR-.10, TOP); G.append(part(put(goods(k), p, (0, 0, YAW)), k, p, base))
    x = ROWS[-1][1]; hk = W_(x, -FR-.38, 1.20); sk_ = [tube([(0, 0, 0), (0, 0, -.18)], .014, ROPE[0], 4)]+put(sack(.13, .25, "e6d3a8", 9), (0, 0, -.44)); bag = part(put(sk_, hk, (0, 0, YAW)), "Sack", hk, base)
    ts = [i/30 for i in range(round(T*30)+1)]; fire[bag] = {"loc": [(t, (0, 0, -.30*sm(0, .15, t)*(1-sm(.20, .70, t))+.10*sm(.20, .70, t)*(1-sm(1.1, 1.6, t)))) for t in ts], "rot": [(t, (10*math.sin(t*9)*(1-t/T), 0, 0)) for t in ts]}
    for i, g in enumerate(G): d = .14*i; fire[g] = {"scale": [(0, 1), (.05+d, (1.04, 1.04, .90)), (.26+d, (1.14, 1.14, 1.62)), (.36+d, (.98, .98, 1.22)), (.48+d, (1.07, 1.07, 1.44)), (1.15, (1.05, 1.05, 1.34)), (T, 1)], "loc": [(0, (0, 0, 0)), (.12+d, (0, 0, 0)), (.24+d, (0, 0, .10)), (.36+d, (0, 0, 0)), (T, (0, 0, 0))]}
    idle[bag] = {"rot": [(TI*k/8, (4*math.sin(2*math.pi*k/8), 3*math.sin(2*math.pi*k/8+1), 0)) for k in range(9)]}
    # ---- level 2: a roof turret with a cream flag, awnings of cream cloth beside the mouths, lanterns
    L = []
    def turret(x, s=1.0, cap=OAKL, kind="vc"):
        q = [cbox((.40, .40, .16), (0, 0, 0), OAKD, ch=.02)]+[cbox((.07, .07, .34), (sx*.14, sy*.14, .14), OAK, ch=0) for sx in (-1, 1) for sy in (-1, 1)]+[cbox((.22, .22, .30), (0, 0, .14), "gold", ch=0, kind="glow_window")]
        q += [lathe([(.36, .44), (.34, .50), (.17, .68), (0, .92)], color=(lambda p, n: mul(STRAW[0], 1.1 if n.z > .3 else .7)) if kind == "vc" else (lambda p, n: mul(cap, 1.15 if n.z > .4 else .75)), sides=8, bevel=0, spin=.5, kind=kind)]; return put(q, (x, 0, 1.76), k=s)
    L += turret(ROWS[-1][1]); mast = W_(ROWS[-1][1], 0, 2.62)
    for x in (ROWS[-1][0], ROWS[-1][2]): L += [rod((x-.27, -FR-.20, 1.42), (x+.27, -FR-.20, 1.42), .024, OAKD, 5), place(hang(.42, .46), (x, -FR-.20, 1.42), (0, 0, 180))]
    for x in (ROWS[-1][0]+.55, ROWS[-1][2]-.55): L += [place(lantern(1.05), (x, -FR-.14, 1.00)), rod((x, -FR, 1.02), (x, -FR-.17, 1.02), .018, "4a4d58", 4)]
    lv = part(put(L, rot=(0, 0, YAW)), "Lv2", (0, 0, 0), base); m_ = part([tube([mast, mast+UP*.62], [.022, .016], lit(OAKL), 5)], "Mast", mast, lv); pn, k_ = pennant(mast+UP*.52, .52, .20, 3, lv, "Pennant", c=SAND, trim=OCHRE, ang=15); idle.update(k_)
    # ---- level 3: two more turrets with bronze caps, a bronze sheaf on each gable to the player
    L = turret(-1.75, .86, BRONZE, "metal")+turret(2.0, .86, BRONZE, "metal")
    for x in ROWS[-1]:
        p = V((x, -FR-.16, PEAK+.08))
        for a in (-32, 0, 32): d = V((math.sin(math.radians(a)), 0, math.cos(math.radians(a)))); L += [tube([p, p+d*.22], [.016, .014], BRONZE, 4, "metal"), aim(lathe([(.018, 0), (.060, .08), (0, .24)], color="e2a94e", sides=5, bevel=0, kind="metal"), p+d*.20, d)]
        L.append(place(torus(.045, .020, color=BRONZE, seg=7, sides=4), p+UP*.10))
    l3 = part(put(L, rot=(0, 0, YAW)), "Lv3", (0, 0, 0), lv)
    finish_("great_storehouse", foot, lv, W_(ROWS[-1][1], -.9, 1.95), base, idle, fire, TI, T, reach=.7, ao=.46)
def cat(c="d98a3c", c2="f3e2c4", sit=True):
    """A cat, facing +Y, .34 tall as it sits."""
    b = [ball(.105, (0, -.02, .10), c, (.85, 1.05, 1.0), 1), ball(.080, (0, .035, .185), c, (.85, .85, 1.15), 1), ball(.078, (0, .06, .295), c, (1.05, .92, .92), 1), ball(.038, (0, .125, .275), c2, detail=1), ball(.05, (0, .095, .15), c2, (.8, .7, 1.2), 1)]
    b += [cone(.036, .075, (s*.045, .05, .345), c, 4, bevel=0) for s in (-1, 1)]+[tube([(s*.04, .06, .13), (s*.04, .09, .01)], [.026, .024], c2, 5) for s in (-1, 1)]+[tube([(.05, -.10, .05), (.16, -.12, .05), (.21, -.04, .06), (.19, .05, .10)], [.030, .032, .028, .012], c, 5)]; return b
def store_trim(T):
    m = {}; Y = -FR; n1, n2 = -.40, 1.299; B = {}
    # A1: crates and a sack on oak pallets between the first two bays, pallets under the goods. B1: a stack of barrels there
    def pallet(x, y, w, d): return [cbox((w, .085, .030), (x, y+(i-1)*(d/2-.04), TOP+.055), OAKL, ch=0) for i in range(3)]+[cbox((.06, d, .055), (x+s*(w/2-.05), y, TOP), OAKD, ch=0) for s in (-1, 1)]
    def crate(x, y, z, w, a=0): return put([cbox((w, w*.8, w*.72), (0, 0, 0), "a5733f", ch=.012)]+[cbox((w+.02, .03, .045), (0, -w*.4, h), OAKL, ch=0) for h in (0, w*.72-.045)]+[cbox((.045, .03, w*.72), (s*w*.46, -w*.4, 0), OAKL, ch=0) for s in (-1, 1)], (x, y, z), (0, 0, a))
    b = pallet(n1, Y-.10, .56, .34)+crate(n1-.07, Y-.09, TOP+.085, .34, 5)+crate(n1-.05, Y-.08, TOP+.33, .27, -9)+put(sack(.115, .24, "e6d3a8", 3), (n1-.05, Y-.08, TOP+.525))+put(sack(.10, .21, "d9c092", 7), (n1+.19, Y-.15, TOP+.085))
    B["A1"] = b+pallet(ROWS[-1][2], Y-.42, .74, .22)+pallet(ROWS[-1][0], Y-.44, .66, .20)
    import trim_a; B["B1"] = [o for x, y, z in ((n1-.15, Y-.12, 0), (n1+.15, Y-.12, 0), (n1, Y-.10, .37)) for o in trim_a.keg(.145, .36, V((x, y, TOP+z)), 6)]
    # A2: the store cats: a ginger one on the ridge of the first bay, a grey one on the last. B2: a second hoist with a net full of corn sacks over the first bay
    B["A2"] = put(cat(), (ROWS[-1][0], Y+.02, PEAK+.09), (0, 0, 195), 1.25)+put(cat("7d7f88", "e8e6e0"), (ROWS[-1][2]-.02, Y+.22, PEAK+.09), (0, 0, 150), 1.2)
    x = ROWS[-1][0]; h = V((x, Y-.36, 1.24)); b = [beam((x, Y+.05, 1.30), (x, Y-.46, 1.30), .10, .11, OAKD, cuts=0, rings=True, seed=6), rod(h, h-UP*.10, .018, ROPE[0], 5)]+[ball(.20, h-UP*.36, "e3bf62", (1, .95, .95), 2, .06, 3)]
    for a in range(0, 180, 36): b.append(tube([h-UP*.10]+[h-UP*.36+rz((.212*math.cos(t), 0, .205*math.sin(t)), a) for t in (1.1, .5, -.1, -.7, -1.57)], .012, ROPE[0], 3)); b.append(tube([h-UP*.10]+[h-UP*.36+rz((-.212*math.cos(t), 0, .205*math.sin(t)), a) for t in (1.1, .5, -.1, -.7)], .012, ROPE[0], 3))
    B["B2"] = b+[torus(.213, .012, h-UP*z, ROPE[1], seg=10, sides=3, kind="vc") for z in (.36,)]
    # A3: the clerk's desk with the great book and a pair of scales. B3: hams, onions and herbs on poles before the mouths of two bays
    c = V((n2, Y-.13, TOP)); b = [cbox((.52, .28, .05), (0, 0, .36), OAKL, ch=.012), cbox((.42, .20, .36), (0, .01, 0), OAK, ch=.01)]
    for s in (-1, 1): b.append(place(cbox((.155, .19, .035), color="f3ead0", ch=.008), (-.09+s*.078, -.02, .425), (12, s*7, 0)))
    b += [place(cbox((.33, .21, .02), color="7a3d2a", ch=.005), (-.09, -.02, .408), (12, 0, 0)), rod((.17, 0, .41), (.17, 0, .70), .016, BRONZE, 5), rod((.05, -.02, .665), (.29, -.02, .705), .013, BRONZE, 5)]+[lathe([(.012, 0), (.055, .02), (.060, .03)], (x, -.02, z), BRONZE, 7, bevel=0, kind="metal") for x, z in ((.05, .53), (.29, .57))]+[rod((x, -.02, z), (x, -.02, z+.13), .006, BRONZE, 3) for x, z in ((.05, .54), (.29, .58))]
    B["A3"] = put(b, c, k=1.12); b = []
    for x in (ROWS[-1][0], ROWS[-1][2]):
        z = 1.0; y = Y-.24; b += [rod((x-.56, y, z), (x+.56, y, z), .024, OAKL, 5)]+[rod((x+s*.55, Y, z), (x+s*.55, y-.03, z), .024, OAKD, 5) for s in (-1, 1)]
        for i, u in enumerate((-.42, -.21, .0, .21, .42)):
            k = (i+(x > 0)) % 3; b.append(rod((x+u, y, z), (x+u, y, z-.09), .010, ROPE[0], 3))
            if k == 0: b += [lathe([(0, -.30), (.070, -.25), (.078, -.17), (.040, -.08), (.022, -.05)], (x+u, y, z-.02), lambda p, n: mul("b5583f", 1.1 if n.z > 0 else .92), 7, bevel=0), ball(.030, (x+u, y, z-.06), "f0e2c8", detail=1)]
            elif k == 1: b += [ball(.048, (x+u+o, y-.01, z-h_), "d99a3e", (1, 1, .9), 1) for o, h_ in ((-.03, .12), (.03, .16), (-.02, .21), (.02, .27))]
            else: b.append(lathe([(0, -.30), (.085, -.24), (.060, -.12), (.018, -.07)], (x+u, y, z), lambda p, n: mul("7f9a4e", 1.0+.2*noise.noise(p*30)), 6, bevel=0))
    B["B3"] = b
    for k, L in B.items(): m[k] = put(L, rot=(0, 0, YAW))
    return m
# ================================================================ Stone Terrace
LV = kit.LEVEL; STEPS = (1, 1, 1, 2, 2, 3)          # how many levels each of its hexagons rises, in the order of shapes.CELLS (game/scripts/deed/stone_terrace.gd has the same)
MOOR, EARTHY = ("7fa348", "8aad4e", "759a42"), "7a6248"
def sides():
    """Every wall of the terrace: (hexagon, side k, its level, the level before it, the corners from -> to with the outside on the right, what the walls beside it do at both ends)."""
    C = shapes.centres("stone_terrace"); at = lambda x, y: next((STEPS[i] for i, c in enumerate(C) if math.hypot(c[0]-x, c[1]-y) < .1), 0); out = []
    for i, c in enumerate(C):
        lv = [at(c[0]+hx(3**.5, 60*k+30).x, c[1]+hx(3**.5, 60*k+30).y) for k in range(6)]
        for k in range(6):
            if lv[k] < STEPS[i]: out.append((i, k, STEPS[i], lv[k], V((*c, 0))+hx(1, 60*k), V((*c, 0))+hx(1, 60*k+60), lv[k-1], lv[(k+1) % 6]))
    return out
def meet(x, L, e, a, b, w=.25): return x-e*.577*(a*max(0, 1-x/w)-b*max(0, 1-(L-x)/w))          # stones at a corner reach on (a, b = 1) or stop short (-1), so that both walls meet
def drywall(mb, p, q, z0, z1, off, a, b, R):
    """One face of dry fieldstone: big stones of all sizes that fit into each other, no courses."""
    d = (q-p).normalized(); o = d.cross(UP); L, H = (q-p).length, z1-z0; F = lambda x, y, h: p+d*meet(x, L, off(y)+h, a, b)+o*(off(y)+h)+UP*(z0+y); S = []; y = 0; hs = [R.uniform(.9, 1.2), R.uniform(.7, .95), R.uniform(.5, .7)] if R.random() < .35 else [1.1, R.uniform(.75, 1)]; hs = [h*H/sum(hs) for h in hs]
    for r, h in enumerate(hs):
        n = 2+(R.random() < .30); u = R.uniform(-.10, .10); S += [(L*((i+.5)/n)+u+R.uniform(-.07, .07), y+h/2+R.uniform(-.05, .05)) for i in range(n)]; y += h
    for i, s in enumerate(S):
        P = [(-.012, 0), (L+.012, 0), (L+.012, H), (-.012, H)]
        for j, t in enumerate(S):
            if i != j and P: P = clip_to(P, (t[0]-s[0], t[1]-s[1]), (t[0]**2+t[1]**2-s[0]**2-s[1]**2)/2)
        P = [m for m, n in zip(P, P[1:]+P[:1]) if math.dist(m, n) > .05]
        if len(P) < 3: continue
        c = mul(R.choice((FIELD, "c4bcab", "a8a39c", "b5a78f", "c9bfa9", "9fa09c")), R.uniform(.92, 1.08)); low = (z0+s[1])/LV; stone(mb, F, inset(P, .009), .050, mix(c, "7d9150", max(0, .34-.5*low)), .030, R, lo=True, tilt=.25)
    mb.face([F(0, 0, -.004), F(L, 0, -.004), F(L, H, -.004), F(0, H, -.004)], "6e6557", o)
def capstones(mb, p, q, z, a, b, R, skip=()):
    """The flat stones that end a wall, half over its edge."""
    d = (q-p).normalized(); o = d.cross(UP); L = (q-p).length; n = R.choice((2, 3, 3)); X = [0]+[L*(i+R.uniform(-.13, .13))/n for i in range(1, n)]+[L]; F = lambda x, y, h: p+d*meet(x, L, y, a, b)+o*y+UP*(z+h)
    for u, v in zip(X, X[1:]):
        if any((F((u+v)/2, 0, 0)-s).length < .30 for s in skip): continue
        w0, w1 = .105+R.uniform(-.012, .015), .085+R.uniform(-.02, .012); stone(mb, F, [(u+.008, -w1), (v-.008, -w1+R.uniform(-.01, .01)), (v-.008, w0), (u+.008, w0+R.uniform(-.012, .01))][::-1 if False else 1], .050, mul(R.choice(("d2c8b4", "c4bcab", "cbbfa6")), R.uniform(.95, 1.06)), .020, R, lo=True, tilt=.12, base=-.075)
TURFED = {(5, 3), (4, 4), (2, 5), (1, 1), (0, 2)}          # walls (hexagon, side) with no cap stones: there the meadow hangs over the edge
def spill(p, q, z, a, b, R):
    """The meadow rolls over the edge of a wall, with a ragged fringe."""
    d = (q-p).normalized(); o = d.cross(UP); L = (q-p).length; mb = MB(); N = 9; H = [R.uniform(.20, .34) if i % 2 else R.uniform(.05, .13) for i in range(N)]; X = [L*i/(N-1)+(R.uniform(-.03, .03) if 0 < i < N-1 else 0) for i in range(N)]
    P = lambda i, out, zz: p+d*meet(X[i], L, out, a, b)+o*out+UP*(z+zz); w = [R.uniform(-.015, .015) for _ in range(N)]; G = [[P(i, -.14, .0) for i in range(N)], [P(i, .015, .060+w[i]) for i in range(N)], [P(i, .118+w[i]*.6, .015) for i in range(N)], [P(i, .108 if i % 2 else .118, -H[i]) for i in range(N)]]
    for j, (A, B) in enumerate(zip(G, G[1:])):
        for i in range(N-1): mb.face((A[i], A[i+1], B[i+1], B[i]), [mul(MOOR[1 if v % 2 else 0], (1.0, 1.10, .98, .74)[j+u]) for v, u in ((i, 0), (i+1, 0), (i+1, 1), (i, 1))], (o*(0, .8, 1)[j]+UP*(1, .7, .1)[j]))
    return spare(mb.obj())
def hang(w, h, seed=0, c=SAND, trim=OCHRE):
    """A cream cloth that hangs down a wall, its top middle at the origin, facing +Y: a hem all round, a swallow's tail, soft folds."""
    mb = MB(); X = (-1, -.76, -.25, .25, .76, 1); Y = (.2, 1, -.6, .8, -.5, .1); Z_ = (0, .5, .88, 1); f = lambda i, j: V((X[i]*w/2, .020+.016*Y[i]*(.4+Z_[j]), -h*Z_[j]*(1-.16*(1-abs(X[i])) if j > 1 else 1)))
    for j in range(3):
        for i in range(5): t = i in (0, 4) or j == 2; mb.face((f(i, j), f(i+1, j), f(i+1, j+1), f(i, j+1)), [mul(trim if t else c, 1+.12*Y[a]) for a in (i, i+1, i+1, i)], (0, 1, 0))
    return join([spare(mb.obj()), rod((-w/2-.05, .012, .004), (w/2+.05, .012, .004), .020, OAKD, 5)], "hang")
STAIRS = ((3, 0), (4, 0), (5, 1))          # the hexagon whose corner at 60 degrees each stair climbs to; they run between two hexagons, so that towers have room beside them
def stairhead(i): return V((*shapes.centres("stone_terrace")[i], 0))+hx(1, 60)
def turf(c, z, R):
    """The ground of one hexagon: meadow, and a ring of flat stones that shows where a small tower stands."""
    mb = MB(); G = lambda p: mix(mul(MOOR[0], 1.0+.10*noise.noise(p*2.3)), MOOR[1], .5+.5*noise.noise(p*1.1)); A = [V((*c, z-.006))+hx(1.0, 60*k) for k in range(6)]; B = [V((*c, z+.004))+hx(.60, 60*k) for k in range(6)]; m = V((*c, z+.004))
    for k in range(6): j = (k+1) % 6; mb.face((A[k], A[j], B[j], B[k]), [mul(G(p), .92 if i < 2 else 1.08) for i, p in enumerate((A[k], A[j], B[j], B[k]))], UP); mb.face((B[k], B[j], m), mul(G(m), 1.02), UP)
    t = R.uniform(0, 60); S = [hx(R.uniform(.02, .10), t+99)]+[hx(R.uniform(.44, .50), t+72*i+R.uniform(-9, 9)) for i in range(5)]
    for i, s in enumerate(S):
        P = [tuple(hx(.60, 60*k)[:2]) for k in range(6)]
        for j, u in enumerate(S):
            if i != j: P = clip_to(P, (u[0]-s[0], u[1]-s[1]), (u[0]**2+u[1]**2-s[0]**2-s[1]**2)/2)
        P = inset([a for a, b in zip(P, P[1:]+P[:1]) if math.dist(a, b) > .05], .022)
        if len(P) > 2: stone(mb, lambda x, y, h: V((c[0]+x, c[1]+y, z+h)), P, .016, mul(R.choice(("c9bfa9", "bdb4a2", "cfc6b2")), R.uniform(.94, 1.04)), .022, R, lo=True, tilt=.10, base=0)
    return mb.obj()
def stone_terrace():
    R = random.Random(5); C = shapes.centres("stone_terrace"); W = sides(); idle, fire = {}, {}; T, TI = 1.6, 3.0; heads = [stairhead(i) for i, _ in STAIRS]
    # ---- foot: the plan of it on the ground, a row of large stones half in the earth; base: boulders and grass where the walls meet the land
    mb = MB(); E = rim("stone_terrace"); O = [V((*p, 0)) for p in offset([e[0] for e in E], -.02)]; n = len(O)
    for x, y in C: mb.face([V((x, y, .012))+hx(.99, 60*k) for k in range(6)], EARTHY, UP)
    for k in range(n):
        p, q = O[k], O[(k+1) % n]; X = [0, R.uniform(.4, .6), 1]
        for u, v in zip(X, X[1:]): a, b = p.lerp(q, u+.02), p.lerp(q, v-.02); block(mb, a, b, b+UP*R.uniform(.10, .16), a+UP*R.uniform(.10, .16), .085, mix(mul(R.choice((FIELD, "a8a39c", "b5a78f")), .92), "7d9150", .22), 0, .03, .004, R, lo=True)
    foot = mb.obj(name="Foot"); b = []; notch = [k for k in range(n) if (E[k][2]-E[k-1][2]) % 6 == 5]
    for k in notch: p = O[k].lerp(V((*E[k][0], 0)), -1.5); b += [hewn(.20, .17, .17, p+V((R.uniform(-.03, .03), R.uniform(-.03, .03), -.03)), "b5a78f", (0, 0, R.uniform(0, 90)), .14, .8, .03, k), tuft(p+V((.10, -.05, 0)), .15, 4, .05, "grass", k)]
    b += [tuft(O[k].lerp(O[(k+1) % n], .5)*1.02, .13, 4, .06, "grass", k+40) for k in range(1, n, 6)]; base = part(b, "Base", (0, 0, 0))
    # ---- the three steps: walls, cap stones, meadow, and the stair that climbs to the next
    Z = lambda s: s*LV; top = []
    for s in (1, 2, 3):
        mb = MB(); L = []
        for i, k, lv, low, p, q, na, nb in W:
            if lv != s: continue
            for j in range(low, lv): sg = [1 if m <= j else -1 for m in (na, nb)]; o0 = .062-.022*j; drywall(mb, p, q, Z(j)-(.02 if j == low and low else 0), Z(j+1), lambda y, o0=o0: o0-.022*y/LV, *sg, R)
            sg = [1 if m < lv else -1 for m in (na, nb)]
            if (i, k) in TURFED: L.append(spill(p, q, Z(lv), *sg, R))
            else: capstones(mb, p, q, Z(lv), *sg, R, heads)
        for i, c in enumerate(C):
            if STEPS[i] != s: continue
            L.append(turf(c, Z(s), R))
        for (i, _), h in zip(STAIRS, heads):          # a stair belongs to the step it climbs to
            if STEPS[i] != s: continue
            d = hx(1, 60); a = 60
            for m in range(4): zt = Z(s)-.14*(m+1); L.append(cbox((.15, .29+.014*m, zt-Z(s-1)+.03), h+d*(.02+.125*m)+UP*(Z(s-1)-.03), lit(mul(("cbbfa6", "bdb4a2")[m % 2], 1.0), 1.12, .80), (0, 0, a), ch=0))
            L.append(place(cbox((.30, .29, .05), (0, 0, 0), lit("d2c8b4", 1.08, .8), ch=0), h-d*.10+UP*(Z(s)-.012), (0, 0, a)))
        for i, k, lv, low, p, q, na, nb in W:          # grass and small flowers lean over the edge here and there
            if lv == s and (i+k*2+s) % 4 == 0 and (i, k) not in TURFED: u = R.uniform(.25, .75); L.append(tuft(p.lerp(q, u)+(q-p).normalized().cross(UP)*.03+UP*(Z(s)+.03), .14, 5, .07, "grass", i*7+k))
            elif lv == s and (i+k+s) % 5 == 0: L.append(flowers(p.lerp(q, .5)-(q-p).normalized().cross(UP)*.10+UP*Z(s), 4, .08, .06, CREAM, i+k))
        L.insert(0, mb.obj()); top.append(part(L, "Step%d" % s, (0, 0, 0), base))
    for i, c in enumerate(C): empty("Stand%d" % (i+1), V((*c, Z(STEPS[i]))), top[STEPS[i]-1])
    for s, o in enumerate(top):          # it heaves up out of the ground, one step after the other; idle holds it in its place
        t0, h = (.04, .30, .56)[s], Z(s+1)+.12; ts = [i/30 for i in range(int(T*30)+1)]; f = lambda t: -h if t <= t0 else -h*(1-sm(t0, t0+.30, t))+.13*math.exp(-9*max(0, t-t0-.24))*math.sin(max(0, t-t0-.24)*19)*(t > t0+.24)
        fire[o] = {"loc": [(t, (.012*math.sin(t*61+s)*(t0 < t < t0+.4), .012*math.sin(t*47)*(t0 < t < t0+.4), f(t) if t < T-.01 else 0)) for t in ts]}; idle[o] = {"loc": [(TI*k/4, (0, 0, -.0015*(k % 2))) for k in range(5)]}
    # ---- level 2: cream cloths down the walls, oak posts with a rope round the top step, a lantern at the head of every stair
    L = []
    def onwall(i, k, z, h=.0): c = V((*C[i], 0)); return c+hx(.866+.115+h, 60*k+30)+UP*z
    for i, k, w, l in ((5, 4, .46, .95), (4, 5, .42, .72), (2, 4, .38, .46), (0, 1, .38, .46), (2, 1, .38, .46), (3, 2, .42, .72)): L.append(place(hang(w, l), onwall(i, k, Z(STEPS[i])-.02), (0, 0, 60*k-60)))
    P = [V((*C[5], 0))+hx(.90, a, Z(3)) for a in (120, 180, 240, 300, 360)]
    for p in P[1:4]: L += [cyl(.040, .34, p, lit(OAK), .034, 6, bevel=0), cone(.048, .05, p+UP*.34, OAKL, 6, bevel=0)]
    for p, q in zip(P[1:3], P[2:4]): L.append(rope(p+UP*.27, q+UP*.27, .07, .017, 5))
    for h, (i, _) in zip(heads, STAIRS): p = h-hx(.13, 60)+hx(.21, 150)+UP*Z(STEPS[i]); L += [cyl(.032, .46, p, lit(OAKD, 1.5, 1.0), .028, 6, bevel=0), rod(p+UP*.42, p+UP*.42+hx(.13, 60), .018, OAK, 4), place(lantern(.95), p+hx(.12, 60)+UP*.41)]
    lv = part(L, "Lv2", (0, 0, 0), base); p = V((*C[5], 0))+hx(.90, 300, Z(3)+.30); mast = part([rod(p, p+UP*.86, .024, OAKL, 6, .016)], "Mast", p, lv); pn, k_ = pennant(p+UP*.74, .56, .22, 3, lv, "Pennant", c=SAND, trim=OCHRE, ang=15); idle.update(k_)
    # ---- level 3: stone pillars with bronze fire bowls at the three tips, a bronze sign on the tall walls
    L = []
    for i, a, z in ((0, 120, 1), (2, 0, 1), (5, 240, 3)):
        p = V((*C[i], 0))+hx(.93, a, Z(z)); L += [hewn(.21, .21, .40, p-UP*.02, "d2c8b4", (0, 0, a), .03, .86, .025, i+3), place(torus(.105, .022, color=BRONZE, seg=8, sides=4), p+UP*.33), lathe([(.05, .36), (.09, .40), (.165, .50), (.175, .55), (.13, .54)], p, BRONZE, 9, bevel=0, kind="metal"), lathe([(.125, .53), (.075, .64), (0, .84)], p, "gold", 6, bevel=0, kind="glow_fire")]
    for i, k, z in ((5, 5, Z(3)-.40), (5, 3, Z(3)-.62), (3, 3, Z(2)-.36), (1, 1, .33)):
        n_ = hx(1, 60*k+30); x_ = hx(.14 if k != 3 or i == 3 else 0, 60*k+120); L += [aim(lathe([(.17, 0), (.17, .030), (.13, .045), (.125, .028), (0, .030)], color=BRONZE, sides=6, bevel=0, kind="metal"), onwall(i, k, z, .012)+x_, n_), aim(lathe([(.075, 0), (0, .06)], color="f0c060", sides=6, bevel=0, kind="metal"), onwall(i, k, z, .030)+x_, n_)]
    l3 = part(L, "Lv3", (0, 0, 0), lv)
    finish_("stone_terrace", foot, lv, V((*C[5], Z(3)+.9)), base, idle, fire, TI, T, reach=.6, ao=.46)
def terrace_trim(T):
    for o in T.values():
        for tr in (o.animation_data.nla_tracks if o.animation_data else ()): tr.mute = True
    for n in ("Step1", "Step2", "Step3"): T[n].location = (0, 0, 0)          # its fire begins sunk in the ground; the parts are made for the finished terrace
    bpy.context.view_layer.update(); m = {}; C = [V((*c, 0)) for c in shapes.centres("stone_terrace")]; Z = lambda s: s*LV; face = lambda i, k, z, h=.115: C[i]+hx(.866+h, 60*k+30)+UP*z; R = random.Random(21)
    # A1: a rope lift in the notch between the top and the middle step, its basket hangs before the wall
    p = C[5]+hx(.93, 0, Z(3)); a = -60; d = hx(1, a); t = p-UP*.30; e = p+d*.42+UP*.86; b = [beam(p-UP*.10, p+UP*.98, .10, None, OAK, (0, 1, 0), 1, False, 5), beam(p-d*.14+UP*.86, e+d*.06, .085, None, OAK, cuts=1, rings=False, seed=6), rod(p+UP*.42, p+d*.30+UP*.82, .030, OAKD, 5)]
    b += [aim(lathe([(.085, -.03), (.085, -.018), (.055, 0), (.085, .018), (.085, .03)], color=OAKL, sides=9, bevel=0), e-UP*.10, d.cross(UP)), rod(e+d*.075-UP*.10, e+d*.075-UP*1.15, .015, ROPE[0], 4)]; q = e+d*.075-UP*1.52
    b += [lathe([(0, 0), (.13, 0), (.175, .20), (.150, .20), (.13, .15), (0, .16)], q, lambda p_, n: mul("b98a52", 1.12 if n.z > .4 else .94+.12*(int(p_.z*22) % 2)), 9, bevel=0), torus(.170, .020, q+UP*.20, OAKL, seg=9, sides=4, kind="vc")]+[rod(q+hx(.16, x, .20), q+UP*.38, .010, ROPE[0], 3) for x in (0, 120, 240)]+[hewn(.13, .11, .10, q+V((-.03, .02, .15)), "d2c8b4", (0, 0, 20), ch=0, seed=3), hewn(.10, .10, .08, q+V((.07, -.04, .15)), FIELD, (0, 0, 60), ch=0, seed=4)]
    b += [torus(.075, .022, p+V((0, 0, .30))+hx(.05, 180), ROPE[1], (90, 0, 90), 8, 4, kind="vc")]; m["A1"] = b
    # B1: a knee-high fieldstone wall on the open edge of the low step
    mb = MB()
    for i, k, lv, low, p, q, na, nb in sides():
        if lv != 1 or low: continue
        d = (q-p).normalized(); o = d.cross(UP); L = 1.0; sg = [1 if m_ < 1 else -1 for m_ in (na, nb)]
        for face_, w in ((1, .062), (-1, .062)):
            X = [0]+[L*(j+R.uniform(-.16, .16))/3 for j in (1, 2)]+[L]; F = (lambda x, y, h, w=w: p+d*meet(x, L, w+h, *sg)+o*(w+h)+UP*(Z(1)+.03+y)) if face_ == 1 else (lambda x, y, h, w=w: p+d*meet(L-x, L, -w-h, *sg)-o*(w+h)+UP*(Z(1)+.03+y))
            for u, v in zip(X, X[1:]): stone(mb, F, [(u+.006, 0), (v-.006, 0), (v-.006, .19), (u+.006, .19)], .030, mul(R.choice((FIELD, "c4bcab", "b5a78f")), R.uniform(.94, 1.06)), .024, R, lo=True)
        X = [0]+[L*(j+R.uniform(-.14, .14))/3 for j in (1, 2)]+[L]; F = lambda x, y, h: p+d*meet(x, L, y, *sg)+o*y+UP*(Z(1)+.20+h)
        for u, v in zip(X, X[1:]): h_ = R.uniform(.05, .085); stone(mb, F, [(u+.006, -.10), (v-.006, -.10), (v-.006, .10), (u+.006, .10)], h_, mul(R.choice(("d8cdb6", "cbbfa6", "d2c8b4")), R.uniform(.97, 1.05)), .024, R, lo=True, tilt=.2, base=-.01)
    m["B1"] = [mb.obj()]
    # A2: racks of spears and bundles of arrows on the rim of the middle and the low step. B2: vines with red berries down the walls
    b = []
    for i, k in ((4, 5), (3, 2), (0, 1), (2, 1)):
        c = C[i]+hx(.866-.02, 60*k+30, Z(STEPS[i])+.04); d = hx(1, 60*k+120); o = hx(1, 60*k+30)
        b += [rod(c+d*s*.34, c+d*s*.34+UP*.50, .030, OAK, 5) for s in (-1, 1)]+[rod(c-d*.40+UP*z, c+d*.40+UP*z, .024, OAKD, 5) for z in (.16, .42)]
        for j in range(4): x = c+d*(-.25+.13*j)+o*.045; t = x+UP*.80+d*.02*(j-1.5); b += [rod(x, t, .015, "b98a54", 4), aim(cone(.036, .15, color="8a8f9e", sides=4, bevel=0, kind="metal"), t, UP)]
        x = c+d*.29+o*.05; b += [lathe([(.060, 0), (.072, .26), (.050, .26)], x+UP*.02, "8a5a34", 7, bevel=0)]+[rod(x+hx(.022, 120*j, .2), x+hx(.045, 120*j, .42), .008, OAKL, 3) for j in range(3)]+[ball(.028, x+hx(.047, 120*j, .42), CREAM, (1, 1, 1.4), 1) for j in range(3)]
    m["A2"] = b; mb = MB(); b = []
    for i, k, n_ in ((5, 3, 2), (5, 4, 1), (4, 4, 2), (3, 3, 2), (2, 5, 1), (0, 0, 1), (1, 2, 1), (2, 2, 1)):
        o = hx(1, 60*k+30); d = hx(1, 60*k+120); top = Z(STEPS[i]); W = [w_ for w_ in sides() if w_[0] == i and w_[1] == k]
        if not W: continue
        h = (top-Z(W[0][3]))*.86
        for v in range(n_):
            x0 = (-.24, .22)[v] if n_ == 2 else (.30 if (i, k) == (5, 4) else 0.0); l = h*R.uniform(.72, 1.0); N = max(4, round(l/.20)); S = [face(i, k, top+.05-l*t/N, .125+.012*math.sin(t*2))+d*(x0+.06*math.sin(t*1.3+i)) for t in range(N+1)]; b.append(tube([face(i, k, top+.06, -.08)+d*x0]+S, [.020-.012*t/(N+1) for t in range(N+2)], "6b4a30", 4))
            for t in range(int(N*3.5)): u = R.random()**.8*(N-.01); f = int(u); q = S[f].lerp(S[f+1], u-f)+d*R.uniform(-.13, .13)*(1.15-u/N*.7)+o*R.uniform(.015, .04); leaf(mb, q, (o+V((R.uniform(-.3, .3), R.uniform(-.3, .3), .35))).normalized(), -UP+d*R.uniform(-.8, .8), R.uniform(.11, .155), R.choice(("5f8f3a", "4f7f38", "74a045")))
            for t in range(1, N+1, 2): q = S[t]+d*R.uniform(-.10, .10)+o*.055; b += [lathe([(0, -.036), (.040, 0), (0, .036)], q+V(z), lit("cf3a2e", 1.15, .92), 5, bevel=0) for z in ((0, 0, 0), (.05*d.x, .05*d.y, -.05))]
    m["B2"] = b+[spare(mb.obj())]
    # A3: three tall cream flags on the outer corners of the top step. B3: stone spouts, water runs down the walls
    b = []
    for a, h in ((180, 1.45), (240, 1.75), (300, 1.45)):
        p = C[5]+hx(.99, a, Z(3)+.02); b += [rod(p-UP*.10, p+UP*h, .030, OAKL, 6, .022), ball(.050, p+UP*(h+.03), BRONZE, detail=1, kind="metal"), hewn(.17, .17, .12, p-UP*.02, "cbbfa6", (0, 0, a), .05, .9, 0, a)]; q = p+UP*(h-.06); f = MB(); u = V((1, 0, 0)); X = (0, .17, .34, .50); W = lambda j, z: q+u*X[j]+V((0, .035*math.sin(j*1.9+a), 0))+UP*z
        for j in range(3):
            for z0, z1, c in ((-.04, 0, OCHRE), (-.60, -.04, SAND), (-.66, -.60, OCHRE)): cut = lambda x, z: z+(.10*abs(x-1.5)-.05 if z < -.5 else 0); f.face((W(j, cut(j, z0)), W(j+1, cut(j+1, z0)), W(j+1, z1 if z1 > -.5 else cut(j+1, z1)), W(j, z1 if z1 > -.5 else cut(j, z1))), mul(c, (1.06, .92, 1.04)[j]), (0, -1, .1)); f.face((W(j, cut(j, z0)), W(j+1, cut(j+1, z0)), W(j+1, z1 if z1 > -.5 else cut(j+1, z1)), W(j, z1 if z1 > -.5 else cut(j, z1)))[::-1], mul(c, .85), (0, 1, .1))
        b += [spare(f.obj()), rod(q-UP*.0, q+u*.50, .014, OAKD, 4)]
    m["A3"] = b; b = []; mb = MB()
    for i, k, x0 in ((5, 5, -.22), (4, 4, 0), (3, 3, -.24), (2, 5, 0), (0, 1, .32), (1, 1, -.25)):
        o = hx(1, 60*k+30); d = hx(1, 60*k+120); top = Z(STEPS[i])-.13; c = face(i, k, top, .05)+d*x0; low = Z([w_ for w_ in sides() if w_[0] == i and w_[1] == k][0][3]); Q = lambda x, y, z: c+o*x+d*y+UP*z
        for y0, y1, z1 in ((-.095, -.05, .10), (.05, .095, .10), (-.05, .05, .025)): b.append(cbox((.24, y1-y0, z1+.05), Q(.11, (y0+y1)/2, -.05), lit("d2c8b4", 1.10, .82), (0, 0, 60*k+30), ch=0))
        fall = [(.04, .045), (.235, .045), (.275, .0), (.285, -.18), (.285, -(top-low)*.6), (.28, low-top+.02)]; w = [.045, .045, .050, .055, .070, .095]
        for j in range(5):
            (x, z), (x1, z1) = fall[j], fall[j+1]; n_ = UP if j == 0 else o+UP*.2
            for s0, s1, cc in ((-1, -.3, "7cc4ea"), (-.3, .35, "d8f1fc"), (.35, 1, "8fd0f0")): mb.face((Q(x, s0*w[j], z), Q(x, s1*w[j], z), Q(x1, s1*w[j+1], z1), Q(x1, s0*w[j+1], z1)), mul(cc, 1.0-.03*j), n_)
        b += [place(lathe([(.19, 0), (.16, .02), (0, .025)], color=lambda p_, n: col("eaf7fd" if p_.z > .015 else "8fd0f0"), sides=8, bevel=0), Q(.27, 0, low-top+.012))]+[ball(.035, Q(.27+.09*math.cos(t), .11*math.sin(t), low-top+.05), "f2fbff", detail=1) for t in (0, 1.6, 3.0, 4.6)]
    m["B3"] = b+[spare(mb.obj())]; return m
TRIMS = dict(salvage_yard=yard_trim, great_storehouse=store_trim, stone_terrace=terrace_trim)
ALL = dict(salvage_yard=salvage_yard, great_storehouse=great_storehouse, stone_terrace=stone_terrace)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(ALL))
    for n_ in only: RND.seed(7); reset(); ALL[n_]()
