"""The living castle of the Green Druid in four ranks, and the fallen oak they live in as an ally, in four levels. Nothing here was built, it grew: bark, moss, thatch, amber light.
    python art/build.py castle_druid.py [--only=castle,seat] [--shots] [--draft]          -> game/assets/towers/castle_druid.glb, seat_druid.glb
    --shots: art/shots/cd_<castle|seat>_<rank>_<d|n>.png, all ranks in the same frame, by day and by night; --draft: rough contact shade
Every part hangs under a node R<from>_<to>: it is there while from <= rank <= to. The castle stands on the flower of seven hexagons, the gate on the one at +Y; the hearth of the old stones at 30 degrees.
Rank 1: standing stones, a round hut under thatch, a young tree beside it. 2: the tree has grown through the hut, living walls, two tree houses on rope bridges.
3: the great hollow oak with lit windows and four tree houses. 4: a crown of the world: blossoms, boughs that hold a heart of amber as the staff does, owls on the wing, a stag over the gate."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import castle_tollkeeper as ct
from castle_tollkeeper import V, UP, MB, mul, mix, col, hx, add, attempt, stick, lathe, tube, ball, place, at_ang, aim, join, pivot, empty, pennant, clip, pose, shot, export, reset, RND, spare, strip_down, small_door, pane, footing, shapes, TOP, B, NODES, BAD, FL, bpy, bmesh, math, random, torus
import druid as dr
from druid import BK, BKL, BKD, MO, MOL, MOD, FALL, GREEN, OB, OBL, OBD, OC, OCL, BR, BRL, limb, spline, grain, OAK as OAKLEAF, MAPLE
STONE, STONEL, STONED = "c3c4ae", "eeeeda", "8e947c"; WOOD, WOODL, WOODD = "8a6848", "bf9a6c", "553d2b"; DAUB, DAUBD = "eadbb8", "c9b489"
STRAW = ("dcb35c", "c99a45", "e8c678", "b98a3c"); LEAFS = ("5d9a35", "6fae3c", "4c8630", "7dbb48", "589039"); DEEP = "2c5427"; PINK = ("f7bccd", "ffd9e3", "f09fb8", "fff0f3", "fbcbd8"); BLOOM = ("fff3f4", "ffd3de", "ffe6ea", "f7aebf"); ROSE = "f2c44e"; AMBER = "glow_window"
ct.STONE, ct.STONED = STONE, STONED; ct.OAK, ct.OAKD, ct.OAKL = WOOD, WOODD, WOODL; ct.PLASTER = DAUB; ct.SILVER, ct.SILVERL, ct.TARN = "b9c08f", "e6e4b0", WOODD; ct.VIOLET, ct.VIOLETL, ct.VIOLETD = "6f9a34", "a9c44c", "3f5f22"; ct.DARK = "2b2a1c"
T = 6.4
one = lambda L: [q for o in L for q in (one(o) if isinstance(o, (list, tuple)) else [o]) if q]
def put(L, *a): return [place(o, *a) for o in one(L)]
sstep = lambda x: (lambda u: u*u*(3-2*u))(max(0, min(1, x)))
# ================================================================ what grows
def trunk(P, rad, n=11, sides=22, lobes=6, amp=.15, twist=.8, flare=.55, seed=1, moss=.5, foot=.24):
    """A living stem through the points P: ridges and grooves that wind up it, a spreading foot, moss where rain runs. rad = radii along it. Returns its mesh and at(t, angle) -> (point, outward)."""
    Q = [V(p) for p in spline(P, n)]; R = random.Random(seed); mb = MB(); ph = R.uniform(0, 6); rr = dr.radii(rad, n); jit = [[R.uniform(-1, 1) for _ in range(sides)] for _ in range(n+1)]
    def lob(a, t): return .72*math.cos(lobes*a+twist*t*6.28+ph+.5*math.sin(2*a+ph))+.28*math.cos((2*lobes+1)*a-twist*3*t+ph)
    def pt(i, a, out=0.0):
        t = i/n; k = min(n, max(0, int(t*n+.5))); l = lob(a, t); r = rr[k]*(1+amp*(1-.45*t)*l+flare*max(0, 1-t/foot)**2*(.45+.55*max(0, l)))+out; return Q[k]+V((math.cos(a)*r, math.sin(a)*r, 0))
    def cc(i, j):
        a = 2*math.pi*j/sides; l = lob(a, i/n); c = mix(mix(BKD, BK, sstep(.62+.75*l)), BKL, sstep(l*1.1-.25)*.75); c = mul(c, 1+.10*jit[i][j % sides]); m = moss*sstep(1.0-i/n*1.5+.35*jit[i][j % sides]+.3*math.sin(a+ph)); return mix(c, mix(MO, MOL, .5+.5*jit[i][j % sides]), max(0, min(.85, m*(.35+.65*sstep(l+.4)))))
    A = [2*math.pi*j/sides for j in range(sides)]
    for i in range(n):
        for j in range(sides): k = (j+1) % sides; m = (A[j]+math.pi/sides); mb.face((pt(i, A[j]), pt(i, A[k]), pt(i+1, A[k]), pt(i+1, A[j])), [cc(i, j), cc(i, k), cc(i+1, k), cc(i+1, j)], (math.cos(m), math.sin(m), .1))
    mb.face([pt(n, a) for a in A], mul(BKL, .9), UP)
    def at(t, deg, out=0.0): a = math.radians(deg); f = t*n; i = min(n-1, int(f)); return pt(i, a).lerp(pt(i+1, a), f-i)+hx(out, deg), hx(1, deg)
    return mb.obj(name="trunk"), at
def branch(P, R, n=7, sides=7, k=0.0, tip=False): return limb(P, R, n, sides, k, tip)
def cloud(c, r, n=70, seed=1, L=.27, cols=LEAFS, bloom=0, floor=-.35, pink=False):
    """A mass of leaves: a dark heart, over it single leaves like shingles, dark below and golden where the sun is; blossoms strewn on it. 2 triangles a leaf."""
    deep, gold = ("a4506c", "fffaf2") if pink else (DEEP, "d3e06a"); cols = PINK if pink else cols; R = random.Random(seed); c = V(c); r = V(r) if hasattr(r, "__len__") else V((r, r, r*.72)); mb = MB(); core = ball(1.0, (0, 0, 0), lambda p, m: mix(deep, "c9728c" if pink else "3f7230", max(0, m.z)), tuple(r*.93), 1); place(core, c); ph = R.uniform(0, 6)
    for i in range(n):
        z = 1-(1-floor)*(i+.5)/n; a = i*2.39996+ph; q = math.sqrt(max(0, 1-z*z)); d = V((q*math.cos(a), q*math.sin(a), z)); k = 1+.10*math.sin(3*a+ph)*q+R.uniform(-.03, .05); p = c+V((d.x*r.x, d.y*r.y, d.z*r.z))*k; m = V((d.x/r.x, d.y/r.y, d.z/r.z)).normalized()
        down = (V((0, 0, -1))+m*m.z); down = V((math.cos(a), math.sin(a), -.2)) if down.length < .3 else down.normalized(); down = (down+m*.38+V((R.uniform(-.35, .35), R.uniform(-.35, .35), 0))).normalized(); s = down.cross(m).normalized(); l = L*R.uniform(.82, 1.2); w = l*.44; u = p-down*l*.35
        g = mix(mix(deep, R.choice(cols), min(1, .55+.6*(z+.35))), gold, max(0, z-.15)*.42*R.uniform(.6, 1.2)); e = m*l*.07; a_, b_, t_ = u+down*l*.45-s*w+e, u+down*l*.45+s*w+e, p+down*l*.65
        mb.face((u, a_, t_), [mul(g, .84), mul(g, 1.0), mul(g, 1.22)], m); mb.face((u, t_, b_), [mul(g, .70), mul(g, 1.10), mul(g, .86)], m)
    out = [spare(core), spare(mb.obj(name="leaves"))]
    if bloom:
        P = []
        for i in range(bloom): z = R.uniform(-.05, .98); a = R.uniform(0, 6.283); q = math.sqrt(1-z*z); d = V((q*math.cos(a), q*math.sin(a), z)); P.append((c+V((d.x*r.x, d.y*r.y, d.z*r.z))*1.10, V((d.x/r.x, d.y/r.y, d.z/r.z)).normalized()))
        out.append(blossoms(P, seed))
    return out
def blossoms(P, seed=1, s=.085):
    """[(point, outward)] -> open flowers of five petals"""
    R = random.Random(seed+5); mb = MB()
    for p, m in P:
        p, m = V(p), V(m).normalized(); x = m.cross(UP); x = V((1, 0, 0)) if x.length < .1 else x.normalized(); y = m.cross(x); k = s*R.uniform(.8, 1.3); c = R.choice(BLOOM); f = R.uniform(0, 1.2); o = lambda a, q, h=0: p+(x*math.cos(a)+y*math.sin(a))*k*q+m*k*h
        for i in range(5): a = f+i*1.2566; mb.face((p, o(a-.52, .72, .30), o(a, 1.08, .34), o(a+.52, .72, .30)), [mix(c, "e4708f", .45), c, mul(c, 1.05), c], m)
        mb.face([o(f+j*2.094, .22, .16) for j in range(3)], ROSE, m)
    return spare(mb.obj(name="blossoms"))
def thatch(R, z, h, tiers=5, n=20, seed=1, tip=.10, tang=0, curve=1.30, mossy=.14, cols=STRAW, knot=True, green=False):
    """A pointed roof of straw in thick layers, moss on it; or of great leaves (green)."""
    Q = random.Random(seed); mb = MB(); rad = lambda t: max(.03, R*(1-t)**curve); d = hx(1, tang); C = lambda a, t, o=0.0, dz=0.0: hx(rad(t)+o, a, z+h*t+dz)+d*tip*t*t
    core = lathe([(R*.93, z-.03), (rad(.35)*.96, z+h*.35), (rad(.7)*.95, z+h*.7), (.02, z+h*.98)], color="6e5128" if not green else DEEP, sides=n, bevel=0)
    for v in core.data.vertices: t = max(0, (v.co.z-z)/h); v.co += d*tip*t*t
    for j in range(tiers):
        t0, t1 = j/tiers, min(1, (j+1.35)/tiers); m = max(7, round(n*(1-.62*t0)))
        for i in range(m):
            a0, a1 = 360*(i+.5*(j % 2))/m, 360*(i+1+.5*(j % 2))/m; am = (a0+a1)/2+Q.uniform(-4, 4); c = Q.choice(cols); w = Q.random() < mossy and not green; c = mix(c, Q.choice((MO, MOL)), .75) if w else mul(c, Q.uniform(.9, 1.1)); o = .046+Q.uniform(0, .03); D = -h/tiers*(.16+Q.uniform(0, .22)); E = -h/tiers*Q.uniform(-.02, .10); g = (a1-a0)*.03
            K = [C(a0+g, t0, o, E), C(am, t0, o+.022, D-(.10*h/tiers if green else 0)), C(a1-g, t0, o, E), C(a1-g, t1, .004), C(a0+g, t1, .004)]; mb.face(K, [mul(c, 1.10), mul(c, 1.30), mul(c, 1.10), mul(c, .52), mul(c, .52)], hx(1, am, .7)); lip = [C(a0+g, t0, -.01, E-.012), C(am, t0, -.01, D-.012), C(a1-g, t0, -.01, E-.012)]; mb.face((K[0], K[1], lip[1], lip[0]), mul(c, .52), hx(1, a0, -.5)); mb.face((K[1], K[2], lip[2], lip[1]), mul(c, .52), hx(1, a1, -.5))
    L = [core, spare(mb.obj(name="thatch"))]; e = V((0, 0, z+h))+d*tip
    if knot: L += [lathe([(.075, -.13), (.085, -.06), (.055, -.02), (.075, .03), (.03, .10), (0, .20)], e, lambda p, m: mul(STRAW[0] if not green else MOL, 1.1 if m.z > 0 else .8), 7, bevel=0), torus(.074, .014, e+UP*-.03, WOODD, seg=7, sides=4, kind="vc")]
    return L
def menhir(h=.8, w=.26, seed=1, sign=False, cap=True):
    """A standing stone, older than the road: leaning, chipped, moss on its head; `sign`: a spiral that glows."""
    R = random.Random(seed); n = 7; mb = MB(); S = [[R.uniform(.80, 1.14) for _ in range(n)] for _ in range(5)]; Z = (0, .22, .55, .84, 1.0); W = (1.0, 1.04, .94, .80, .42); lx, ly = R.uniform(-.07, .07), R.uniform(-.06, .06)
    pt = lambda i, j: V((w*W[i]*S[i][j % n]*math.cos(6.283*j/n)+lx*Z[i]*h, w*.66*W[i]*S[i][j % n]*math.sin(6.283*j/n)+ly*Z[i]*h, Z[i]*h+(R.uniform(0, 0))+(.05*h*math.cos(6.283*j/n+seed) if i == 4 else 0))); t = R.uniform(-.06, .06); base = mix(mul(STONE, .86), ("c9c2a4", "8f9a8c", "a9a99b")[seed % 3], .5)
    for i in range(4):
        for j in range(n): c = mul(base, R.uniform(.84, 1.14)); lo, hi = (mul(c, .84+.20*Z[i]), mul(c, .92+.24*Z[i+1])); lo = mix(lo, MOD, .40*(1-Z[i])**2) ; mb.face((pt(i, j), pt(i, j+1), pt(i+1, j+1), pt(i+1, j)), [lo, lo, hi, hi], hx(1, 360*(j+.5)/n))
    mb.face([pt(4, j) for j in range(n)], MO if cap else mul(base, 1.25), UP); L = [mb.obj(name="menhir")]
    if cap: L += [place(dr.moss((0, 0, 0), w*.55, (0, 0, 1), seed), (lx*h, ly*h, h*.985)), place(dr.moss((0, 0, 0), w*.34, (0, 1, .5), seed+1), (w*.3+lx*h*.8, w*.42, h*.80))]
    if sign: P = [(w*(.09+.40*k/13)*math.cos(k*.95+seed)*.9+lx*h*.55, w*.735, h*.56+w*(.09+.40*k/13)*math.sin(k*.95+seed)) for k in range(14)]; L.append(tube(P, [.016]*13+[.004], "ffffff", 4, AMBER) if sign == 2 else tube(P, [.014]*13+[.004], STONEL, 4))
    return L
def lamp(s=1.5):
    """A lantern of bent twigs, a piece of amber in it; its ring at the origin."""
    k = lambda P, c, kind="vc", n=6: lathe([(r*s, z*s) for r, z in P], color=c, sides=n, bevel=0, kind=kind); mb = MB(); [stick(mb, hx(.062*s, 90*i, -.085*s), hx(.050*s, 90*i, -.25*s), .012*s, c=WOODD, ends=False) for i in range(4)]
    return [k([(.082, -.095), (.060, -.066), (.016, -.036), (0, 0)], MO), k([(.030, -.27), (.062, -.252), (.050, -.238)], WOODD), k([(.030, -.236), (.050, -.170), (.026, -.090)], "ffffff", AMBER, 5), mb.obj()]
def hang(p, l=.2, s=1.5): mb = MB(); stick(mb, V(p), V(p)-UP*l, .016, c="c9b27a", ends=False); return [mb.obj()]+put(lamp(s), V(p)-UP*l)
def window_(w=.16, h=.32, sill=True): return pane(w, h, AMBER, WOODL, sill)
def owlet(k=1.0, seed=1):
    """An owl one can tell from far away, sitting, facing +Y: ~150 triangles."""
    c = lambda p, n: mix(mix(OB, OBL, .4*max(0, n.z)), OC, max(0, min(1, (n.y-.35)*2))); L = [dr.loft([(.0, .050, .046), (.09, .096, .088), (.19, .100, .088), (.26, .080, .070), (.30, .092, (.078, .082)), (.37, .100, (.076, .086)), (.43, .074, (.054, .062)), (.455, .03, .028)], c, 9)]
    for s in (1, -1): L += [place(lathe([(.044, 0), (.034, .012), (0, .014)], (0, 0, 0), OCL, 8, bevel=0), (s*.044, .070, .345), (-86, 0, -16*s)), place(lathe([(.027, 0), (0, .010)], (0, 0, 0), "ffffff", 7, bevel=0, kind=AMBER), (s*.043, .086, .347), (-86, 0, -16*s)), dr.spike((s*.060, .0, .42), (s*.094, -.015, .54), .026, OBD, 4)]; mb = MB(); dr.feather(mb, (s*.098, -.01, .235), (-s*.10, -.28, -1), (s, 0, .2), .25, .11, OBD, OB, .014); L.append(mb.obj())
    return put(L+[dr.spike((0, .078, .335), (0, .112, .290), .018, "2b2a30", 4)], (0, 0, 0), (0, 0, 0), k)
def flyer(k=1.0, seed=1):
    """An owl on the wing, facing +Y, wings a little raised: ~190 triangles."""
    c = lambda p, n: mix(OB, OBL, max(0, n.z)*.6); L = [dr.loft([(-.24, .030, .024), (-.12, .105, .085), (.05, .130, .105), (.16, .112, .095), (.24, .118, .100), (.33, .070, .060)], c, 9, axis="y")]; mb = MB()          # stout, or from above one sees only wings
    for s in (1, -1):
        for i in range(8):          # flight feathers, broad and barred, from the body out to the hand
            u = i/7; a = math.radians(-92+82*u**1.5); p = V((s*(.05+.43*u), .10+.05*math.sin(u*2.6), .030+.13*u)); d = V((s*math.cos(a), math.sin(a), .12*u)); q = V((-d.y, d.x, 0)).normalized(); l = .38+.07*math.sin(u*3.1); w = .062; l *= .86; c = ("a5764a", "8d6240")[i % 2]; z = UP*(.010*(i % 2))
            for t0, t1, cc in ((0, .45, c), (.45, .72, OC), (.72, 1, c)): W = lambda t: w*(.75+.5*t)*(1 if t < .9 else .45); A = [p+d*l*t0-q*W(t0)+z, p+d*l*t0+q*W(t0)+z, p+d*l*t1+q*W(t1)+z, p+d*l*t1-q*W(t1)+z]; mb.face(A, cc, UP); mb.face([v-UP*.012 for v in A], mix(OC, cc, .4), (0, 0, -1))
        L += [tube([(s*.05, .09, .03), (s*.26, .145, .095), (s*.52, .105, .175)], [.040, .030, .0], OB, 5), place(lathe([(.024, 0), (0, .009)], (0, 0, 0), "ffffff", 6, bevel=0, kind=AMBER), (s*.050, .318, .040), (-80, 0, -20*s)), dr.spike((s*.065, .24, .08), (s*.10, .20, .20), .030, OBD, 4)]
    for x in (-1, 0, 1): A = [V((x*.02-.03, -.10, .01)), V((x*.02+.03, -.10, .01)), V((x*.10+.055, -.36+.03*abs(x), 0)), V((x*.10-.055, -.36+.03*abs(x), 0))]; mb.face(A, "a5764a" if x else "8d6240", UP); mb.face([v-UP*.01 for v in A], OC, (0, 0, -1))
    return put(L+[mb.obj()], (0, 0, 0), (0, 0, 0), k)
def deck(r, z, seed=1, rail=True, gap=(), n=9):
    """A round floor of planks on brackets, a railing of branches."""
    R = random.Random(seed); mb = MB(); w = 2*r/n
    for i in range(n): x = -r+w*(i+.5); y = math.sqrt(max(.0, r*r-(abs(x)+w*.3)**2 if abs(x)+w*.3 < r else (r*.30)**2)); stick(mb, (x, -y, z), (x, y, z), w-.012, .055, mul(R.choice((WOOD, WOODL, "a07c55")), R.uniform(.88, 1.10)))
    for k in range(6): stick(mb, hx(r*.40, 60*k+15, z-.34), hx(r*.90, 60*k+15, z-.03), .055, c=WOODD, ends=False)
    if rail:
        m = 14; ok = [not any(abs((360*k/m-g+180) % 360-180) < 24 for g in gap) for k in range(m)]
        for k in range(m):
            if ok[k]: stick(mb, hx(r*.97, 360*k/m, z), hx(r*.99, 360*k/m, z+.21), .030, c=WOODD, ends=False)
            if ok[k] and ok[(k+1) % m]: stick(mb, hx(r*.99, 360*k/m, z+.20), hx(r*.99, 360*(k+1)/m, z+.20), .034, c=WOODL, ends=False)
    return [mb.obj(name="deck")]
def hut(r, z, h, wins=(), doors=(), seed=1, sides=11, ww=.16, wh=.0):
    """A round wall of daub between crooked posts, a woven foot, lit windows."""
    R = random.Random(seed); L = [lathe([(r*.97, z), (r, z+h*.5), (r*.97, z+h)], color=lambda p, n: mix(DAUBD, DAUB, max(0, min(1, (p.z-z)/h*1.4))), sides=sides, bevel=0)]; mb = MB()
    for k in range(sides): a = 360*k/sides; stick(mb, hx(r*1.0, a, z), hx(r*1.0, a+R.uniform(-3, 3), z+h), .055, c=mul(WOODD, R.uniform(1.0, 1.4)), up=hx(1, a), ends=False)
    for j in range(3):          # wattle
        for k in range(sides): a, b = 360*k/sides, 360*(k+1)/sides; o = .028 if (j+k) % 2 else .012; stick(mb, hx(r+o, a, z+.04+.055*j), hx(r+o, b, z+.04+.055*j), .045, .050, R.choice((WOOD, WOODL, "a07c55")), ends=False)
    L.append(mb.obj(name="posts")); c_ = math.cos(math.pi/sides); H = wh or h*.62
    for a in wins: L.append(at_ang(window_(ww, H), r*c_+.035, a, z+h*.26))
    for a in doors: L.append(at_ang(small_door(.24, min(.44, h*.86)), r*c_+.045, a, z))
    return L
def hump(p, r, n, seed, **k): return cloud(p, (r, r, r*.66), n, seed, **k)
# ================================================================ the castle
T1, T2, T3, T4, RING, GATE = 330, 150, 270, 210, 30, 90
S3 = 3**.5
def ground(shape="flower", bare=False): return ct.slate_ground(shape, bare=bare, c="ccccb0")
def curtain(a, seed):
    """Between the outer hexagons at a and a+60. First a low wall of field stones with moss on it, from rank 2 a living wall: young trunks set close, willow woven through them, a hedge for a crest."""
    p, q = hx(S3, a), hx(S3, a+60); u = (q-p).normalized(); n = V((u.y, -u.x, 0)); p, q = p+u*(.40 if a != 90 else .86), q-u*(.40 if a != 30 else .86); L = (q-p).length; R = random.Random(seed); xy = lambda v: (v.x, v.y); ang = math.degrees(math.atan2(u.y, u.x))
    out = [xy(v) for v in (p+n*.14, q+n*.14, q-n*.14, p-n*.14)]; add((1, 4), ct.masonry(out, out, TOP-.03, .40, 2, .26, seed, c=STONE, low=STONED)); mb = MB(); m = max(2, round(L/.34))
    for i in range(m): stick(mb, p.lerp(q, i/m+.012)+UP*(.425+R.uniform(-.02, .02)), p.lerp(q, (i+1)/m-.012)+UP*(.425+R.uniform(-.02, .02)), .33, .06, mix(mul(STONE, R.uniform(.9, 1.15)), MO, R.choice((0, .3, .8))))
    add((1, 1), mb.obj(name="coping"), [dr.moss(p.lerp(q, (i+.5)/3)+UP*.45, .09, (0, 0, 1), seed+i, (1.3, 1, .45)) for i in range(3)])
    N = max(4, round(L/.165)); L2 = []
    for i in range(N):
        x = p.lerp(q, (i+.5)/N)+n*R.uniform(-.02, .02); h = R.uniform(.86, 1.02); L2.append(limb([x+UP*.36, x+n*.03*(-1)**i+UP*.66, x+u*R.uniform(-.05, .05)+UP*h], [.075, .060, .050], 3, 5, i))
    mb = MB()
    for j in range(3):          # willow goes in and out
        z = .50+.15*j; c = (WOODL, "a2a85c", WOOD)[j]
        for i in range(N): f = lambda k: p.lerp(q, min(1, max(0, k/N)))+n*(.085 if (k+j) % 2 else -.075)+UP*(z+.02*math.sin(k*1.7+j)); stick(mb, f(i), f(i+1), .042, .048, mul(c, R.uniform(.88, 1.1)), up=n, ends=False)
    add((2, 4), L2, mb.obj(name="willow")); M = max(2, round(L/.34))
    for i in range(M): add((2, 4), [spare(o) for o in put(cloud((0, 0, 0), (.225, .20, .165), 26, seed*7+i, .17, floor=-.15), p.lerp(q, (i+.5)/M)+UP*(1.02+R.uniform(-.02, .03)))])
    add((4, 4), blossoms([(p.lerp(q, R.uniform(.05, .95))+n*R.uniform(.05, .16)+UP*(1.13+R.uniform(-.03, .06)), (n*.5+UP).normalized()) for _ in range(5)], seed, .075))
def root(i):
    """Where two hexagons of the ground meet, roots go down over the edge and hold on; from rank 3 thicker ones, and ivy."""
    p = hx(2.0, 60*i); R = random.Random(80+i); add((1, 4), place(lathe([(.45, -.30), (.49, -.05), (.49, TOP-.03), (.44, TOP-.012), (0, TOP-.012)], color=lambda q, n: mul(STONE, 1.05) if n.z > .5 else mul(STONED, .85), sides=8, bevel=0), p, (0, 0, 60*i-22.5)))
    def go(da, r, l, k): a = 60*i+da; b = p+hx(.30, a); return limb([b+UP*.13, p+hx(.50, a, .06), p+hx(.52, a+k*8, -l*.45), p+hx(.44, a+k*16, -l*.8), p+hx(.30, a+k*20, -l)], [r*.55, r*.92, r*.70, r*.42, r*.06], 8, 7, i+da)
    add((1, 4), [go(da, r, l, k) for da, r, l, k in ((-52, .13, 1.30, -1), (-14, .16, 1.45, 1), (26, .14, 1.40, -1), (60, .12, 1.20, 1))]); add((3, 4), [go(da, r, l, k) for da, r, l, k in ((6, .20, 1.45, -1), (-34, .12, 1.0, 1), (44, .12, 1.05, 1))])
    mb = MB(); [dr.leaf(mb, p+hx(.62, 60*i+R.uniform(-60, 60), R.uniform(-.85, .02)), (R.uniform(-.4, .4), R.uniform(-.4, .4), -1), hx(1, 60*i, .3), .17, R.choice(LEAFS), dr.IVY, back=0) for _ in range(9)]; add((3, 4), spare(mb.obj(name="ivy")))
def corner(ang, g):
    """A corner that carries no house yet: a standing stone and a sapling on a mound, with a lantern."""
    p = hx(S3, ang); h = .0; L = [place(o, hx(.10, ang), (0, 0, ang-90)) for o in one(menhir(.95, .25, ang, 1))]; q = hx(.26, ang+150); L += [limb([q, q+hx(.05, ang, .35), q+hx(-.02, ang+40, .72)], [.045, .036, .020], 5, 5, 1), cloud(q+UP*.86, (.25, .25, .21), 34, ang, .17), dr.moss(hx(.10, ang+60), .15, (0, 0, 1), ang), dr.mushroom(tuple(hx(.27, ang-80)), .11, .075), dr.mushroom(tuple(hx(.34, ang-60)), .08, .052)]
    base = TOP-.02 if g[1] == 1 else TOP-.02; add(g, put(L, p+UP*base))
    if g[1] > 1: add(g, put(cloud((0, 0, 0), (.30, .30, .22), 30, ang+3, .18, floor=0), p+hx(.12, ang+200, .22)))
def treehouse(ang, seed, zs, lean=.10):
    """A tree at a corner of the wall that carries a round house in its fork. zs = {rank: height of its floor}: it comes with the first and grows at the others."""
    p = hx(S3, ang); W = lambda L: put(L, p); fs = sorted(zs); R = random.Random(seed)
    for i, f in enumerate(fs):
        g = (f, fs[i+1]-1 if i+1 < len(fs) else 4); z = zs[f]; big = 1+.16*i; o = hx(lean, ang); r = .27*big; t, at = trunk([(0, 0, TOP-.03), tuple(o*.5+UP*z*.5), tuple(o+UP*(z-.02))], [r, r*.80, r*.92], 7, 14, 5, .16, .6, .7, seed+i, .55, .35); add(g, W([t]))
        # boughs that hold the floor, and one that goes on behind the house
        add(g, W([branch([tuple(o*.8+UP*(z-.50)), tuple(o+hx(.30, a, z-.26)), tuple(o+hx(.52*big, a+10, z-.02))], [.085, .070, .045], 4, 6, a) for a in range(20, 380, 90)]))
        D = .56*big; add(g, W(put(deck(D, z, seed+i, gap=(ang+180,), n=8), o))); hr = .37*big; hh = .42+.06*i; H = put(hut(hr, z+.03, hh, [ang+a for a in (35, -55, 95)], [ang+180], seed+i, 9, .15*big), o); add(g, W(H))
        add(g, W(put(thatch(.60*big, z+hh-.02, .86*big, 5, 18, seed+i, .10+.05*i, ang+40), o))); top = z+hh+.86*big
        b = ang+(150 if i % 2 else -120); q = o+hx(.46*big, b); e = o+hx(.62*big, b, z+.95*big); add(g, W([branch([tuple(o*.8+UP*(z-.36)), tuple(q+UP*(z+.05)), tuple(o+hx(.66*big, b+8, z+.55)), tuple(e)], [.10, .085, .065, .03], 6, 6, 3)]+cloud(tuple(e+UP*.10), (.42*big, .40*big, .30*big), 52, seed+i, .22, bloom=10 if f == 4 else 0)))
        if f == 4: add(g, W([blossoms([(o+hx(.545*big, a, z+hh+.015+.02*math.sin(a)), (hx(1, a)*.7+UP).normalized()) for a in range(0, 360, 24)], seed, .075)]))
        add(g, W(hang(o+hx(D*.98, ang+60, z-.02), .14, 1.5)+hang(o+hx(D*.98, ang-75, z-.02), .20, 1.5)))
        if f >= 3 or i: ct.flag(g, p+o+hx(.10+.05*i, ang+40, top+.34), ang=300, l=.50, h=.19, ph=seed*.7+i); add(g, place(lathe([(.018, 0), (.013, .46), (.03, .49), (0, .55)], color=WOODL, sides=5, bevel=0), p+o+hx(.10+.05*i, ang+40, top+.02)))
def bridge(a, r0, z0, r1, z1, g, seed=1, sag=.20, w=.24):
    """Planks on two ropes from the great tree to a house in the wall."""
    p, q = hx(r0, a, z0), hx(r1, a, z1); s = hx(1, a+90); at = lambda t: p.lerp(q, t)-UP*sag*4*t*(1-t); n = max(5, round((q-p).length/.105)); mb = MB(); R = random.Random(seed)
    for i in range(n): c = at((i+.5)/n); stick(mb, c-s*w/2, c+s*w/2, .075, .028, mul(R.choice((WOOD, WOODL)), R.uniform(.85, 1.12)))
    for k in (1, -1):
        for i in range(6): stick(mb, at(i/6)+s*w/2*k+UP*(.20-.0), at((i+1)/6)+s*w/2*k+UP*.20, .024, c="d9c08c", ends=False)
        for i in range(1, 6): stick(mb, at(i/6)+s*w/2*k, at(i/6)+s*w/2*k+UP*.20, .016, c="b89c66", ends=False)
    add(g, mb.obj(name="bridge"))
def gate():
    """Two old stones and a third on top; then two trees that lean together; at last a stag of oak looks down from them, amber between the antlers."""
    y = S3; add((1, 1), [put(menhir(1.18, .27, 3+s, 1, False), (s*.60, y, TOP-.03), (0, 0, 12*s)) for s in (1, -1)], dr.bx((1.86, .44, .25), (0, y, 1.10), mul(STONE, .98), (0, 2, 1), .05), dr.bx((.74, .47, .20), (.52, y, 1.13), mul(STONE, .86), (0, 2, 3), .05), [dr.moss((x, y, 1.42), .15, (0, 0, 1), int(x*9)+20, (1.4, .9, .45)) for x in (-.55, .05, .60)], hang((0, y+.02, 1.10), .05, 1.9))
    for s in (1, -1):
        c = V((s*.76, y, 0)); t, at = trunk([(s*.80, y, TOP-.03), (s*.78, y, .70), (s*.60, y, 1.32), (s*.30, y, 1.66)], [.25, .185, .150, .100], 9, 13, 5, .16, .8, .75, 30+s, .6, .3); add((2, 4), t); add((2, 4), branch([(s*.36, y, 1.62), (0, y+.02*s, 1.80), (-s*.30, y-.02, 1.84)], [.10, .070, .02], 5, 6, s))
        add((2, 4), branch([(s*.66, y, 1.22), (s*.92, y+.04, 1.62), (s*1.06, y, 1.98)], [.095, .070, .03], 5, 6, s+2)); add((2, 3), cloud((s*1.06, y, 2.05), (.31, .30, .22), 36, 40+s, .19)); add((4, 4), cloud((s*1.12, y, 2.05), (.34, .34, .25), 40, 40+s, .20, pink=True)); add((2, 4), hang((s*.33, y+.10, 1.62), .10, 1.6)); add((3, 4), [at_ang(o, .24, 90, .98, (s*.80, y)) for o in ct.banner(.26, .60, 5+s, False)])
        add((2, 4), put(menhir(.62, .20, 13+s, 1), (s*1.16, y+.18, TOP-.03)))
    add((2, 3), cloud((0, y-.05, 1.90), (.36, .24, .15), 34, 44, .18)); add((3, 3), put(antlers(.62, 3), (0, y+.10, 2.02))); add((4, 4), stag((0, y+.02, 1.98)))
def antlers(k=1.0, tines=4, c1="cdb48a", c2="f3e6c6"):
    f = lambda p, n: mix(c1, c2, max(0, min(1, .3+n.z*.5+p.z*.5))); L = []
    for s in (1, -1):
        M = [(s*.07, 0, 0), (s*.30, -.10, .20), (s*.55, -.10, .52), (s*.58, -.02, .92), (s*.42, .06, 1.24)]; L.append(tube(spline(M, 9), dr.radii([.062, .056, .048, .036, .004], 9), f, 6))
        for a, b, c in (((.24, -.08, .14), (.20, .16, .30), (.18, .26, .48)), ((.50, -.10, .42), (.70, .0, .56), (.84, .06, .80)), ((.58, -.05, .72), (.78, -.04, .92), (.84, -.02, 1.16)), ((.55, .0, 1.02), (.62, .08, 1.22), (.60, .12, 1.42)))[:tines]: L.append(tube([(s*x, y, z) for x, y, z in (a, b, c)], [.040, .030, .004], f, 5))
    return put(L, (0, 0, 0), (0, 0, 0), k)
def stag(at):
    """Carved from the wood of the gate itself: a long quiet face, leaves for a mane, a crown of antlers with a heart of amber between them."""
    c = lambda p, n: mix(mix("7d5636", "b98a58", max(0, min(1, .45+.45*n.z+.25*n.y))), WOODD, .30 if math.sin(p.z*38+p.x*9) > .72 else 0); L = [dr.loft([(-.10, .20, .19), (.10, .19, .19), (.30, .175, (.175, .16)), (.45, .13, (.12, .12)), (.53, .06, .05)], c, 10), dr.loft([(.05, .165, (.11, .15), 0, .27), (.22, .125, (.09, .13), 0, .23), (.38, .095, (.07, .10), 0, .17), (.50, .098, (.070, .085), 0, .125), (.56, .070, (.045, .055), 0, .115)], c, 10, axis="y")]
    L += [dr.loft([(.545, .050, (.034, .030), 0, .145), (.580, .040, (.026, .022), 0, .140)], "2e2119", 8, axis="y"), tube([(0, .10, .385), (0, .30, .315), (0, .47, .20)], [.02, .030, .012], "e6cf9c", 5)]
    for s in (1, -1):
        L += [ball(.036, (s*.130, .165, .315), "ffffff", (.7, 1, .8), 1, kind=AMBER), tube([(s*.075, .20, .355), (s*.135, .15, .372), (s*.170, .06, .345)], [.012, .026, .010], WOODL, 5), dr.stack([(0, -.05), (.12, -.07), (.30, .02), (.13, .08), (0, .05)], [(1, -.018), (1, .012), (.6, .004)], ["8f6440", "8f6440", "e8cfa4", "d9b98c"], loc=(s*.15, .02, .36), rot=(0, 10 if s < 0 else -10, 0)) if s > 0 else dr.mir(dr.stack([(0, -.05), (.12, -.07), (.30, .02), (.13, .08), (0, .05)], [(1, -.018), (1, .012), (.6, .004)], ["8f6440", "8f6440", "e8cfa4", "d9b98c"], loc=(.15, .02, .36), rot=(0, -10, 0)))]
    mb = MB(); R = random.Random(3)
    for j in range(3):
        for i in range(9): a = math.radians(-10+200*(i+.5*(j % 2))/9); dr.leaf(mb, (.21*math.cos(a), .16*math.sin(a)-.02, .13-.09*j), (math.cos(a)*.9, math.sin(a)*.8, -1), (math.cos(a), math.sin(a), .6), .22, R.choice(LEAFS+GREEN[:2]), OAKLEAF, back=0)
    L += [spare(mb.obj()), *put(antlers(1.02, 4), (0, .03, .42)), heart(.105, .42, (0, .0, .50)), blossoms([((s*x, y, z), (0, .6, 1)) for s in (1, -1) for x, y, z in ((.10, .16, .47), (.17, .10, .46), (.03, .15, .50))], 3, .06)]; return put(L, at)
def heart(r, h, at, seed=2):
    """Amber that gives light, facets of two kinds."""
    o = dr.crystal(r, h, at, (0, 0, 1), 6, .36, seed, "ffffff", "ffffff"); o.data.materials.clear(); [o.data.materials.append(dr.mat(k)) for k in (AMBER, "glow_fire")]
    for p in o.data.polygons: p.material_index = (p.index//3+p.index % 3) % 2
    return o
def stones():
    """The hearth of the old stones at 30 degrees, nearest to the player: a round place with a fire of amber. It was here before everything else and stays."""
    p = hx(S3, RING); L = [lathe([(.74, TOP-.02), (.70, TOP+.05), (0, TOP+.05)], (0, 0, 0), lambda q, n: mix(STONE, MO, .35) if n.z > .5 else col(STONED), 12, bevel=0)]
    for k, h in enumerate((.72, .92, .60, .84, .66, .98, .70)): a = 30+k*360/7+12; L += put(menhir(h, .150, 50+k, 1), hx(.60, a, TOP), (0, 0, a+90))
    for k in range(7): L.append(dr.bx((.13, .11, .10), tuple(hx(.21, 51*k, TOP+.045)), mul(STONE, .8+.05*(k % 4)), (0, 0, 51*k), .02))
    add((1, 4), put(L, p)); add((1, 1), put([lathe([(.15, .0), (.13, .10), (0, .30)], (0, 0, TOP+.05), "ffffff", 6, bevel=0, kind="glow_fire"), lathe([(.07, .0), (.08, .14), (0, .42)], (.02, .02, TOP+.05), "ffffff", 5, bevel=0, kind=AMBER)], p))
    f = lambda hs: [dr.crystal(r, h, (x, y, TOP+.04), (x*1.6, y*1.6, 1), 6, .34, i, "d9781c", "ffc860") if i % 3 == 2 else heart(r, h, (x, y, TOP+.04), i) for i, (x, y, r, h) in enumerate(hs)]
    add((2, 3), put(f(((0, 0, .085, .52), (.09, .05, .06, .32), (-.09, .03, .055, .28))), p)); add((4, 4), put(f(((0, 0, .12, .84), (.13, .06, .08, .50), (-.12, .07, .075, .42), (.02, -.14, .08, .46), (.16, -.08, .05, .28))), p))
    mb = MB(); R = random.Random(6)
    for i in range(16): a = R.uniform(0, 360); q = R.uniform(.60, .80); dr.leaf(mb, p+hx(q, a, TOP+.03), hx(1, a+R.uniform(-60, 60), .7), UP, .16, R.choice(LEAFS), OAKLEAF, back=0)
    add((1, 4), spare(mb.obj(name="herbs")))
def young():
    """Rank 1: the round hut under its thatch and the young tree beside it; rank 2: the tree has grown through the roof."""
    c = V((-.22, .10, 0)); add((1, 1), put(hut(.70, TOP, .60, (150, 210, 270, 330, 30), (90,), 5, 12, .19)+thatch(1.04, TOP+.50, 1.26, 7, 30, 5, .16, 200), c), put([hang((x, .98, .74), .08, 1.5) for x in (-.26, .26)], c))
    t, at = trunk([(.66, -.46, TOP-.03), (.72, -.52, .9), (.62, -.42, 1.8), (.70, -.46, 2.35)], [.19, .13, .11, .07], 9, 12, 5, .16, .8, .9, 3, .5, .25); add((1, 1), t, branch([(.66, -.46, 1.45), (.95, -.40, 1.85), (1.02, -.34, 2.15)], [.06, .05, .02], 5, 6, 1), branch([(.66, -.46, 1.65), (.40, -.66, 2.0), (.26, -.70, 2.3)], [.06, .05, .02], 5, 6, 2))
    add((1, 1), cloud((.68, -.46, 2.62), (.50, .50, .40), 80, 11, .22), cloud((1.06, -.32, 2.24), (.34, .34, .26), 44, 12, .20), cloud((.26, -.74, 2.36), (.36, .34, .27), 46, 13, .20)); ct.flag((1, 1), (-.37, .05, 2.22), ang=300, l=.50, h=.19); add((1, 1), place(lathe([(.018, 0), (.013, .42), (.03, .45), (0, .50)], color=WOODL, sides=5, bevel=0), (-.37, .05, 1.88)))
    # 2
    g = (2, 2); add(g, hut(.92, TOP, .70, (150, 195, 240, 300, 345, 30), (90,), 6, 13, .20)); t, at = trunk([(0, 0, .4), (.06, 0, 1.5), (-.05, .02, 2.6), (.02, 0, 3.85)], [.46, .36, .30, .18], 10, 18, 6, .16, .8, .3, 4, .45, .3); add(g, t, put(thatch(1.30, TOP+.60, 1.15, 6, 34, 6, .0, 0, .95, knot=False), (0, 0, 0)))
    add(g, deck(.80, 1.92, 4, gap=(T1, T2), n=11)); boughs(g, (0, 0, 2.45), ((25, .96, 3.42, .38), (115, .94, 3.50, .37), (205, .98, 3.40, .40), (295, .94, 3.52, .37)), .13, 5); add(g, cloud((0, 0, 3.92), (.60, .60, .44), 90, 21, .23))
    for a in (60, 200, 280): add(g, hang(hx(.78, a, 1.90), .16, 1.6))
    bridge(T1, .78, 1.92, 1.30, 1.62, (2, 2), 1, .08); bridge(T2, .78, 1.92, 1.30, 1.72, (2, 2), 2, .08)
def boughs(g, at, spec, r, seed, bloom=0, k=58, L=.23, pink=False):
    """Boughs out of one place, a mass of leaves on each: (angle, reach, height, size)."""
    c = V(at)
    for i, (a, q, z, s) in enumerate(spec): e = hx(q, a, z); m = c.lerp(e, .5)+UP*(-.10); add(g, branch([tuple(c), tuple(m), tuple(e)], [r, r*.72, r*.35], 6, 7, seed+i)); add(g, cloud(tuple(e+UP*.10), (s, s, s*.66), round(k*(s/.46)**1.3), seed*10+i, L, bloom=bloom, pink=pink))
def great():
    """Rank 3 and 4: the hollow oak. Its door looks at the gate, windows climb round it with the stair."""
    g = (3, 4); Z = 3.25; t, at = trunk([(0, 0, TOP-.04), (.05, 0, 1.0), (-.06, .03, 2.1), (.02, 0, Z)], [.92, .74, .64, .56], 14, 30, 7, .13, .7, .50, 7, .55, .26); add(g, t)
    for a, l in ((20, .55), (58, .42), (128, .45), (165, .60), (228, .62), (262, .55), (300, .60), (340, .5)): p = hx(.80, a, .42); add(g, limb([tuple(p), tuple(hx(1.02, a+4, .22)), tuple(hx(1.02+l*.6, a+10, TOP+.03)), tuple(hx(1.0+l, a+16, TOP-.05))], [.15, .13, .08, .02], 6, 7, a))
    def open_(o, h, tt, lift=.0): p, n = at(tt, h, lift); q = place(o, (0, 0, 0), (0, 0, h-90)); return place(q, p)
    d = [place(o, (0, 0, 0), (0, 0, 0), 1.45) for o in (small_door(.27, .46),)]; p, n = at(.08, 90, .02); add(g, place(d[0], (p.x, p.y, TOP)), [branch([(s*.02, p.y+.06, .98), (s*.24, p.y+.07, .84), (s*.30, p.y+.08, .45), (s*.36, p.y+.12, TOP)], [.05, .06, .065, .08], 6, 6, s) for s in (1, -1)])
    W = [(60, .17, .17, .34), (118, .20, .17, .34), (150, .30, .19, .40), (30, .28, .19, .38), (185, .18, .19, .38), (215, .32, .20, .42), (250, .20, .20, .40), (275, .33, .22, .46), (310, .21, .20, .40), (338, .36, .20, .42), (92, .39, .26, .54), (355, .18, .17, .34), (20, .72, .22, .46), (70, .78, .20, .42), (115, .70, .22, .46), (165, .76, .22, .46), (210, .70, .22, .46), (255, .77, .22, .46), (300, .71, .24, .50), (340, .78, .20, .42)]
    for a, tt, w, h in W:
        p, n = at(tt, a, .035); p2, _ = at(tt+h/Z*.8, a, .035); o = pane(w, h, AMBER, WOODL); tilt = math.degrees(math.atan2((p2-p).dot(n), h*.8)); add(g, place(place(o, (0, 0, 0), (-tilt, 0, 0)), p, (0, 0, a-90))); q, _ = at(min(1, tt+(h+.05)/Z), a, .07); mb = MB(); s = hx(1, a+90); [mb.face((q-s*w*.95-UP*.10, q+UP*.10, q+hx(.13, a)+UP*.03, q-s*w*.95+hx(.10, a)-UP*.14), [MO, MOL, MOL, MO], UP), mb.face((q+s*w*.95-UP*.10, q+UP*.10, q+hx(.13, a)+UP*.03, q+s*w*.95+hx(.10, a)-UP*.14), [MOD, MO, MO, MOD], UP)]; add(g, spare(mb.obj(name="brow")))
    mb = MB(); R = random.Random(4)          # a stair winds up
    for i in range(20): a = 112+i*13.5; tt = .05+i*.030; p, n = at(tt, a); stick(mb, p-n*.05, p+n*.25, .16, .045, mul(R.choice((WOOD, WOODL)), R.uniform(.9, 1.1))); 
    add(g, mb.obj(name="stair")); mb = MB()
    for k in range(40): a = R.uniform(0, 360); p, n = at(R.uniform(.03, .95), a, .02); dr.leaf(mb, p, (R.uniform(-.5, .5), R.uniform(-.5, .5), R.choice((-1, 1))), n+UP*.3, .17, R.choice(LEAFS), dr.IVY, back=0)
    add(g, spare(mb.obj(name="ivy"))); add(g, [dr.mushroom(tuple(at(tt, a, -.02)[0]), .16, .15, (hx(1, a, .25)), "d98338") for a, tt in ((235, .12), (243, .17), (228, .19), (20, .15), (28, .20))])
    add(g, put(deck(1.0, 1.98, 9, gap=(T1, T2, T3, T4), n=13))); [add(g, hang(hx(.98, a, 1.96), l, 1.7)) for a, l in ((60, .16), (0, .24), (240, .16), (300, .24), (120, .2))]
    for a, z in ((T1, 1.62), (T2, 1.72), (T3, 1.86), (T4, 1.86)): bridge(a, .98, 1.98, 1.30, z, (3, 3), a, .06)
    for a, z in ((T1, 1.95), (T2, 2.10), (T3, 2.15), (T4, 2.35)): bridge(a, .98, 1.98, 1.24, z, (4, 4), a, .05)
    # 3: a broad green crown
    h = (3, 3); boughs(h, (0, 0, 3.12), ((15, 1.22, 3.92, .46), (75, 1.10, 4.10, .43), (135, 1.22, 3.92, .46), (195, 1.24, 4.05, .47), (255, 1.10, 3.86, .42), (310, 1.22, 4.02, .46)), .20, 6); t2, _ = trunk([(.02, 0, Z-.05), (-.03, 0, 3.8), (.02, 0, 4.3)], [.52, .34, .22], 5, 16, 6, .14, .6, 0, 9, .2); add(h, t2, cloud((0, 0, 4.66), (.74, .74, .52), 115, 31, .25)); add(h, put(owlet(1.05), (0, 0, 5.14), (0, 0, 30)))
def crown():
    """Rank 4: twice as high; blossoms, a loft of the owls among them, and on top nine boughs that hold the amber heart of the world like a hand."""
    g = (4, 4); Z = 3.22; t, at = trunk([(.02, 0, Z-.06), (.08, .02, 3.8), (-.06, 0, 4.4), (.0, 0, 5.02)], [.56, .45, .41, .40], 9, 22, 7, .15, .9, .15, 9, .25, .3); add(g, t)
    boughs(g, (0, 0, 3.12), ((12, 1.46, 3.84, .48), (128, 1.46, 3.84, .48), (248, 1.36, 3.80, .46)), .23, 7, 0, pink=True); boughs(g, (0, 0, 3.12), ((70, 1.36, 4.02, .42), (188, 1.46, 4.04, .46), (308, 1.42, 4.00, .45)), .20, 9, 12); boughs(g, (0, 0, 4.15), ((40, .98, 4.70, .42), (112, .94, 4.80, .40), (184, 1.0, 4.70, .42), (256, .94, 4.80, .40), (328, .98, 4.70, .42)), .17, 8, 0, pink=True)
    for a, tt in ((60, .28), (100, .52), (150, .30), (215, .50), (275, .26), (330, .52), (20, .56)): p, n = at(tt, a, .03); add(g, place(window_(.19, .38), p, (0, 0, a-90)))
    # the owls' loft: a small house on a bough toward the player and one toward the gate
    for a, z, s in ((60, 4.02, 1), (240, 4.12, 2)): q = hx(.86, a); add(g, branch([(0, 0, z-.45), tuple(hx(.5, a, z-.22)), tuple(hx(.9, a, z-.05))], [.14, .11, .08], 5, 6, s), put(deck(.36, z, s, False, n=6)+hut(.25, z+.03, .30, (a, a+90, a-90), (), s, 8, .13)+thatch(.42, z+.31, .60, 4, 14, s, .08, a), q), put(owlet(.78, s), q+hx(.30, a+35, z+.03), (0, 0, a-90)))
    N = 8
    for k in range(N):
        a = 360*k/N+10; q = lambda r, z, o=0: tuple(hx(r, a+o, z)); hi = .18 if k % 2 else 0; add(g, branch([q(.20, 4.85), q(.52, 5.06, 8), q(.72, 5.42, 18), q(.59, 5.86+hi*.5, 30), q(.70, 6.20+hi, 40)], [.15, .12, .095, .065, .02], 9, 7, k, True))
        if k % 2: add(g, cloud(q(.62, 5.05, 22), (.27, .27, .20), 26, 60+k, .19, pink=True))
        add(g, blossoms([(V(q(r_, z_, o)), hx(1, a, .8)) for r_, z_, o in ((.735, 5.42, 18), (.70, 5.62, 24), (.64, 5.82, 30))]+[(V(q(.70, 6.22+hi, 40)), V((0, 0, 1)))], k, .085))
    add(g, heart(.30, 1.36, (0, 0, 5.02), 3), *[heart(.13, .68, tuple(hx(.27, 120*k+30, 5.06)), 4+k) for k in range(3)]); add(g, [hang(hx(1.42, a, 3.62), .22, 1.9) for a in (12, 70, 128, 248, 308)])
def around():
    """Small life of the yard, and who flies round the crown."""
    R = random.Random(9); mb = MB()
    for i in range(46): a = R.uniform(0, 360); r = R.uniform(1.02, 1.35) if i % 2 else R.uniform(2.1, 2.45); dr.leaf(mb, hx(r, a, TOP+.01), hx(1, R.uniform(0, 360), .55), UP, R.uniform(.12, .17), R.choice(LEAFS+FALL[:2]), OAKLEAF if i % 3 else MAPLE, back=0)
    add((1, 4), spare(mb.obj(name="herbs"))); add((1, 4), [dr.mushroom(tuple(hx(r, a, TOP-.02)), h, q) for r, a, h, q in ((1.28, 104, .15, .10), (1.36, 99, .11, .07), (1.22, 72, .14, .09), (1.42, 262, .15, .10), (1.36, 268, .10, .07))])
    for g, i, r, z, w, k in (((3, 3), 1, 1.75, 4.6, 1, 1.15), ((4, 4), 2, 1.95, 4.65, 1, 1.2), ((4, 4), 3, 1.70, 5.55, -1, 1.05)):
        for j in range(1 if g[0] == 3 else 2): L = put(flyer(k, i), (0, 0, 0), (0, -16*w, 0)); L = put(L, hx(r, 180*j, .12*j), (0, 0, 180*j if w > 0 else 180*j+180)); NODES.append((g, "Owls%d%s" % (i, "ab"[j]), L, V((0, 0, z)), w))
def castle():
    add((1, 4), attempt(ground))
    for i, a in enumerate((30, 90, 150, 210, 270, 330)): attempt(curtain, a, 60+i); attempt(root, i)
    attempt(stones); attempt(gate); attempt(young)
    attempt(treehouse, T1, 12, {2: 1.60, 4: 1.95}); attempt(treehouse, T2, 13, {2: 1.70, 4: 2.10}); attempt(treehouse, T3, 14, {3: 1.84, 4: 2.15}); attempt(treehouse, T4, 15, {3: 1.84, 4: 2.35})
    for a, g in ((T1, (1, 1)), (T2, (1, 1)), (T3, (1, 1)), (T4, (1, 1)), (T3, (2, 2)), (T4, (2, 2))): attempt(corner, a, g)
    for f in (great, crown, around): attempt(f)
# ================================================================ the ally's fallen oak
def dormer(w=.30, h=.32, seed=1):
    """A lit window under a small gable of thatch, facing +Y; its sill at the origin, 0.4 deep."""
    R = random.Random(seed); mb = MB(); d = .42; P = [(-w/2, -.10), (w/2, -.10), (w/2, h*.70), (0, h*1.12), (-w/2, h*.70)]; mb.face([(x, 0, z) for x, z in P], [DAUBD, DAUBD, DAUB, DAUB, DAUB], (0, 1, 0))
    for s in (1, -1):
        mb.face(((s*w/2, 0, -.10), (s*w/2, -d, -.10), (s*w/2, -d, h*.70), (s*w/2, 0, h*.70)), DAUBD, (s, 0, 0)); stick(mb, (s*w/2, .01, -.10), (s*w/2, .01, h*.72), .045, c=WOODD, ends=False)
        for k in range(4):
            y0, y1 = .10-(d+.12)*k/4, .10-(d+.12)*(k+1)/4-.03; c = R.choice(STRAW) if R.random() > .3 else MO; e = R.uniform(-.03, .03); a, b = V((0, y0, h*1.24)), V((s*(w/2+.10+e*.5), y0, h*.52+e)); q = V((0, y1-y0, -.012)); mb.face((a, b, b+q, a+q), [mul(c, .85), mul(c, 1.25), mul(c, 1.15), mul(c, .8)], (s, 0, 1)); u = V((-s*.02, 0, -.045)); mb.face((b, b+q, b+q+u, b+u), mul(c, .55), (s, 0, -.3))
            if k == 0: mb.face((a, b, b+u, a-UP*.05), mul(c, .7), (0, 1, 0))
    stick(mb, (0, .12, h*1.24), (0, -d, h*1.22), .06, .05, WOODL); return [mb.obj(name="dormer"), place(pane(w*.60, h*.80, AMBER, WOODL, False), (0, .012, .0))]
def fallen(l=4.55, r=.66, z=.70, n=15, sides=22):
    """The hollow trunk along Y, the broken end with the door to the north, thicker at the root end. Returns pieces and at(t, angle) with t from the door to the roots, angle 90 = top."""
    R = random.Random(8); mb = MB(); rad = lambda t: r*(.98+.16*sstep((t-.55)/.45)+.05*sstep((.12-t)/.12)); lob = lambda a, t: .62*math.cos(7*a+t*2.6+.6*math.sin(t*9))+.38*math.cos(11*a-t*1.4); jag = [R.uniform(-.02, .20) for _ in range(sides)]
    def pt(i, j, out=0.0, inner=1.0): t = i/n; a = 2*math.pi*j/sides; rr = (rad(t)*(1+.075*lob(a, t))+out)*inner; y = l*(.5-t)+(jag[int(j) % sides] if i == 0 else 0); return V((rr*math.cos(a)+.05*math.sin(t*5), y, z+rr*math.sin(a)*(.98)))
    J = [[R.uniform(-1, 1) for _ in range(sides)] for _ in range(n+1)]
    def cc(i, j): a = 2*math.pi*j/sides; t = i/n; l_ = lob(a, t); c = mul(mix(mix(BKD, BK, sstep(.62+.8*l_)), BKL, sstep(l_*1.2-.2)*.8), 1.05+.12*J[i][j % sides]); m = math.sin(a)*1.1-.74+.42*math.sin(t*17+2*math.cos(a*2))+.25*J[i][j % sides]; return mix(c, mix(MOD, MOL, .5+.5*J[i][j % sides]), max(0, min(.9, 2.2*m)))
    for i in range(n):
        for j in range(sides): k = j+1; a = 2*math.pi*(j+.5)/sides; q = R.uniform(.84, 1.16); mb.face((pt(i, j), pt(i, k), pt(i+1, k), pt(i+1, j)), [mul(x, q) for x in (cc(i, j), cc(i, k % sides), cc(i+1, k % sides), cc(i+1, j))], (math.cos(a), 0, math.sin(a)))
    for j in range(sides):          # the broken edge: pale wood, and a little of the hollow
        a = 2*math.pi*(j+.5)/sides; mb.face((pt(0, j), pt(0, j+1), pt(0, j+1, 0, .80)-V((0, .10, 0)), pt(0, j, 0, .80)-V((0, .10, 0))), ["ecd2a0", "ecd2a0", WOODL, WOODL], (0, 1, 0)); mb.face((pt(0, j, 0, .80)-V((0, .10, 0)), pt(0, j+1, 0, .80)-V((0, .10, 0)), pt(0, j+1, 0, .74)-V((0, .30, 0)), pt(0, j, 0, .74)-V((0, .30, 0))), WOOD, (-math.cos(a), 0, -math.sin(a)))
    y1 = l/2-.24; mb.face([(.54*math.cos(2*math.pi*j/12), y1, z+.54*math.sin(2*math.pi*j/12)) for j in range(12)], DAUB, (0, 1, 0)); mb.face([pt(n, j) for j in range(sides)], BKD, (0, -1, 0))
    def at(t, deg, out=0.0): j = deg/360*sides; f = t*n; i = min(n-1, int(f)); return pt(i, j, out).lerp(pt(i+1, j, out), f-i), V((math.cos(math.radians(deg)), 0, math.sin(math.radians(deg))))
    return [mb.obj(name="fallen")], at, y1
def seat():
    """1: a door in the broken end, two gabled windows, moss. 2: a chimney of clay, a porch of roots, a third window, young shoots. 3: a tree house on its back, steps, an owl. 4: the oak blooms again: a new tree out of the old one, amber in its fork, a stag's antlers over the door."""
    f = ground("seat_druid", True); f["foot"] = 1; add((0, 0), f); H = {}
    def gable(g, t, s, seed): p, n = H["at"](t, 90-s*48); add(g, put(dormer(.34, .36, seed), (p.x+s*.10, p.y, p.z-.06), (0, 0, -90*s)))
    def log():
        L, at, y1 = fallen(); H["at"] = at; add((1, 4), L); add((1, 4), place(small_door(.36, .66), (0, y1+.01, .24)), place(window_(.14, .26, False), (.33, y1+.01, .66)), place(window_(.14, .26, False), (-.33, y1+.01, .66)))
        for a, k, l in ((100, 0, .62), (62, 1, .55), (140, 2, .55), (20, 3, .60), (165, 4, .62), (-18, 5, .46), (200, 6, .46)):          # the roots stand up at the south end like a fan
            u = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); c = V((0, -2.18, .72)); add((1, 4), limb([c+u*.38, c+u*.74+V((0, -.12, 0)), c+u*(.74+l*.55)+V((.06*math.sin(k*2), -.10, 0)), c+u*(.78+l)+V((.12*math.sin(k*3), .10, .04))], [.19, .15, .09, .015], 5, 6, k))
        add((1, 4), ball(.52, (0, -2.20, .72), lambda p, n: mul("7a573c", .8+.35*max(0, n.z)), (1, .42, 1), 1, .25, 3)); gable((1, 4), .30, 1, 1); gable((1, 4), .62, -1, 2)
        for s in (1, -1): add((1, 4), dr.bx((.16, .42, .30), (s*.52, .9, TOP-.03), mul(STONE, .95), (0, -s*18, 8*s), .03), dr.bx((.18, .40, .32), (s*.55, -.75, TOP-.03), mul(STONE, .85), (0, -s*18, -6*s), .03))
        mb = MB(); R = random.Random(2)
        for i in range(56): p, n = at(R.uniform(.06, .95), R.uniform(38, 142), -.01); a_ = R.uniform(0, 6.283); d = V((math.cos(a_), math.sin(a_), 0)); w = d.cross(n).normalized()*.035; c = R.choice(LEAFS+(MOL, MO)); tip = p+d*.05+n*R.uniform(.09, .14); mb.face((p-w, p+w, tip), [mul(c, .7), mul(c, .7), mul(c, 1.3)], n+UP)
        add((1, 4), spare(mb.obj(name="herbs"))); add((1, 4), limb([(.50, -1.30, .95), (.86, -1.34, 1.18), (.94, -1.30, 1.44)], [.14, .10, .07], 4, 7, 3), hang((.92, -1.30, 1.40), .06, 1.5))
    def two():
        g = (2, 4); add(g, put([lathe([(.16, 0), (.12, .34), (.15, .40), (.13, .46), (.07, .46)], (0, 0, 0), "b9673f", 8, bevel=0), lathe([(.18, .50), (.02, .62), (0, .62)], (0, 0, .05), MO, 7, bevel=0)], (-.16, -1.55, 1.40)))
        add((2, 2), limb([(.12, -.62, 1.28), (.20, -.66, 1.65), (.14, -.60, 1.98)], [.06, .045, .02], 5, 6, 1), cloud((.14, -.60, 2.10), (.36, .36, .27), 40, 5, .20), cloud((-.14, .80, 1.50), (.22, .22, .17), 22, 6, .17))
        add(g, [limb([(s*.92, 2.30, TOP-.02), (s*.84, 2.36, .70), (s*.55, 2.42, 1.32), (0, 2.46, 1.52)], [.12, .095, .07, .05], 6, 6, s) for s in (1, -1)], cloud((0, 2.40, 1.56), (.42, .26, .15), 34, 9, .18), hang((.0, 2.48, 1.46), .05, 1.7)); gable(g, .60, 1, 3)
        mb = MB(); [stick(mb, (-.92, y, TOP), (-.92, y, .42), .05, c=WOODD) for y in (.40, .80)]; stick(mb, (-.92, .30, .42), (-.92, .90, .42), .20, .04, WOODL); add(g, mb.obj(name="bench"))
    def three():
        g = (3, 4); add(g, put(deck(.58, 0, 5, True, (90,), 8), (0, .30, 1.56)), put(hut(.38, 1.59, .42, (180, 0, 270), (90,), 6, 8, .16), (0, .27, 0)), put(thatch(.62, 1.99, .86, 4, 15, 7, .12, 40), (0, .27, 0)))
        mb = MB(); [stick(mb, V((-.13, 1.42-.13*k, 1.10+.10*k)), V((.13, 1.42-.13*k, 1.10+.10*k)), .09, .035, WOODL) for k in range(5)]; add(g, mb.obj(name="steps")); add(g, hang((.52, .55, 1.54), .10, 1.4)); add((3, 3), limb([(.05, -.95, 1.2), (.14, -1.0, 1.8), (.02, -.98, 2.2)], [.09, .065, .03], 5, 6, 1), cloud((.02, -.98, 2.38), (.46, .46, .34), 50, 5, .21), cloud((.36, -1.18, 1.92), (.28, .28, .20), 24, 6, .18)); add(g, put(owlet(.80), (.18, -1.95, 1.50), (0, 0, 10)))
        ct.flag(g, (.10, .33, 3.14), ang=300, l=.46, h=.18); add(g, place(lathe([(.016, 0), (.012, .42), (0, .50)], color=WOODL, sides=5, bevel=0), (.10, .33, 2.82)))
    def four():
        g = (4, 4); t, at = trunk([(.02, -1.05, 1.10), (.10, -1.08, 1.85), (-.04, -1.02, 2.50)], [.32, .22, .20], 5, 9, 5, .16, .8, .6, 5, .5, .4); add(g, t)
        for a, q, z, s, k in ((20, .70, 3.02, .42, 1), (150, .70, 3.12, .42, 2), (265, .66, 2.96, .44, 3)): e = hx(q, a, z)+V((0, -1.04, 0)); add(g, branch([(0, -1.03, 2.38), tuple(V((0, -1.04, 2.7)).lerp(e, .55)-UP*.05), tuple(e)], [.12, .09, .04], 4, 6, k), cloud(tuple(e+UP*.06), (s, s, s*.68), 30, 70+k, .27, pink=True))
        for k in range(4): a = 90*k+45; add(g, limb([hx(.10, a, 2.45)+V((0, -1.03, 0)), hx(.30, a+10, 2.82)+V((0, -1.03, 0)), hx(.22, a+24, 3.42)+V((0, -1.03, 0))], [.085, .055, .012], 4, 5, k))
        add(g, heart(.14, .78, (0, -1.03, 2.54), 3)); add(g, put(antlers(.62, 3), (0, 2.42, 1.58))); add(g, blossoms([(H["at"](t_, a_, .05)[0]+UP*.04, V((0, 0, 1))) for t_, a_ in ((.24, 118), (.45, 60), (.82, 70), (.86, 115), (.14, 74), (.48, 122))], 4, .10)); NODES.append((g, "Owls1", put(put(flyer(1.0, 1), (0, 0, 0), (0, -16, 0)), hx(1.05, 0, 0)), V((0, -.7, 3.35)), 1))
    for f_ in (log, two, three, four): attempt(f_)
# ================================================================ nodes, clip, pictures (as castle_tollkeeper.py)
def build(what):
    par = {}; keys = {}; foot = B.pop((0, 0), None)
    for g in sorted(set(B)|{x[0] for x in FL}|{x[0] for x in NODES}): par[g] = empty("R%d_%d" % g)
    for g, L in sorted(B.items()):
        for o in L:
            if "spare" not in o.data.attributes: o.data.attributes.new("spare", "INT", "FACE")
        o = strip_down(join(L, "%s%d_%d" % ("Castle" if what == "castle" else "House", *g)), -.96); o["g"] = g; o.parent = par[g]
    if foot: o = foot[0]; o.name = o.data.name = "Foot"; o["g"] = (1, 4); o.parent = par[(1, 4)]
    n = 0
    for g, at, ang, l, h, ph in FL:
        n += 1; T1_ = 1.6; f, k = pennant(at, l, h, 3, par[g], "Flag%d" % n, T1_, "6f9a34", "f3dc7a", ang, .8, ph)
        for o, c in k.items(): o["g"] = g; keys[o] = {"rot": [(i*T1_+t, v) for i in range(round(T/T1_)) for t, v in c["rot"][:-1]]+[(T, c["rot"][-1][1])]}
    for g, name, L, at, way in NODES: o = join(L, name); o.location = at; o.parent = par[g]; o["g"] = g; keys[o] = {"rot": [(T*k/32, (0, 0, way*360*k/32)) for k in range(33)], "loc": [(T*k/8, (0, 0, .12*math.sin(math.pi*k/4))) for k in range(9)]}
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH" and "g" not in o and not o.parent]: bpy.data.objects.remove(o)          # the unmirrored ear
    bpy.context.view_layer.update(); ms = [o for o in bpy.context.scene.objects if o.type == "MESH" and "g" in o]
    for r in range(1, 5): print("NOTE", what, r, sum(ct.tri_(o) for o in ms if o["g"][0] <= r <= o["g"][1]), "triangles")
    print("NOTE", what, "in the file", sum(ct.tri_(o) for o in ms), {("R%d_%d" % g): sum(ct.tri_(o) for o in ms if tuple(o["g"]) == g) for g in par}); ct.shade(4, 6 if "--draft" in sys.argv else 22); clip("idle", T, keys, loop=True)
def pictures(what, target, dist, yaws, res=(620, 700), shape="flower"):
    land = footing.hexes(shape)
    if what == "castle": land = join([land]+[lathe([(.975, -1.5), (.975, -.45)], (x, y, 0), "7b5a47", 6, bevel=0) for x, y in shapes.centres(shape)], "_land")
    for y in yaws:
        for r in range(1, 5):
            ct.show(r)
            for n in (False, True):
                if n and ("--day" in sys.argv or y != yaws[0]): continue
                for m in bpy.data.materials:
                    if m.name.startswith("glow_"): next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = (4.0 if "window" in m.name else 2.0) if n else 1.0
                pose("idle", .5); shot("cd_%s_%d_%s%s" % (what, r, "n" if n else "d", "" if y == yaws[0] else "_%d" % y), target, dist*(.62 if "--close" in sys.argv else 1), y, 50, res, night=n, ground=False)
    pose(None); bpy.data.objects.remove(land); ct.show_all()
def make(what, parts, target, dist, shape):
    reset(); RND.seed(7); B.clear(); FL.clear(); NODES.clear(); BAD.clear(); parts()
    for g in B: B[g] = one(B[g])
    build(what); export("towers", what+"_druid")
    if BAD: print("NOTE", what, "lacks", BAD)
    if "--art" in sys.argv: [(ct.show(r_), shot("cd_%s_art%d" % (what, r_), (target[0], target[1], 3.1 if r_ == 4 else 2.4), dist*.80, y_, 24, (1100, 1300), ground=False)) for r_, y_ in ((2, 160), (4, 160))]          # large, for the painter of the title pictures
    if "--shots" in sys.argv: pictures(what, target, dist, (120, 180, 0) if "--more" in sys.argv else (120, 180), shape=shape)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), ["castle", "seat"])
    if "castle" in only: make("castle", castle, (0, 0, 2.2), 18.6, "flower")
    if "seat" in only: attempt(make, "seat", seat, (0, .1, 1.6), 12.5, "seat_druid")
