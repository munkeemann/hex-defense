"""The White-Blue elven marshal's towers, castle, barrier and shots.  python art/build.py towers.py --only=archer,castle
Every tower: Base (static), Head (the game turns it; never animated itself), Muzzle under Head, Lv2 (hidden at level 1)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *          # kit.py plus the crafted detail; the helpers below belong to the towers not rebuilt with it yet
import engines_parts as EP          # the bear, wheels, crystals, runes
MORTAR = mix("marble_shade", "stone_dark", .45)
# ---------------------------------------------------------------- helpers
def band(R, z, h=.035, sides=14, r2=None, d=.02, spin=0.0):
    """A flat gold hoop round something of radius R: front and sloped top only."""
    mb = MB(); P = perim(sides, 1, 0, True); up = V((0,0,1))
    for i in range(sides):
        p, q = P[i], P[(i+1) % sides]; m = p+q
        mb.face((p*(R+d)+up*z, q*(R+d)+up*z, q*(R+d)+up*(z+h), p*(R+d)+up*(z+h)), "gold", m); mb.face((p*(R+d)+up*(z+h), q*(R+d)+up*(z+h), q*(R-.02)+up*(z+h+d), p*(R-.02)+up*(z+h+d)), "gold", m+up*2)
    return mb.obj("metal", "band")
def perim(sides, per, odd, rnd=False):
    """Points round a polygon of corner radius 1, counter-clockwise; every other course is shifted by half a block."""
    if rnd: return [V((math.cos(2*math.pi*(i+.5*odd)/sides), math.sin(2*math.pi*(i+.5*odd)/sides), 0)) for i in range(sides)]
    ts = [0]+[(k+.5)/per for k in range(per)] if odd else [k/per for k in range(per)]; P = []
    for i in range(sides):
        a, b = (V((math.cos(2*math.pi*j/sides), math.sin(2*math.pi*j/sides), 0)) for j in (i, i+1)); P += [a.lerp(b, t) for t in ts]
    return P
def plate(mb, A, B, C, D, depth, g, c, full=True):
    """A raised block with sloped edges on the quad ABCD (counter-clockwise from outside)."""
    n = (B-A).cross(D-A).normalized()*depth; u, v, w, x = (B-A).normalized()*g, (D-A).normalized()*g, (C-D).normalized()*g, (C-B).normalized()*g
    a, b, e, d = A+u+v+n, B-u+x+n, C-w-x+n, D+w-v+n; mb.face((a, b, e, d), c)
    for p, q, r, s in ((A,B,b,a), (B,C,e,b), (C,D,d,e), (D,A,a,d))[0 if full else 1:]: mb.face((p, q, r, s), c)
def masonry(sides, per, rows, z0, z1, r0, r1, rnd=False, color="marble", depth=.018, gap=.02, var=.05, low=None, full=True):
    """A tapering stone wall in courses, on a solid core. Radius r0 at z0 to r1 at z1."""
    mb = MB(); H = (z1-z0)/rows
    for i in range(rows):
        P = perim(sides, per, i % 2, rnd); za, zb = z0+i*H, z0+(i+1)*H; ra, rb = r0+(r1-r0)*i/rows, r0+(r1-r0)*(i+1)/rows
        for k in range(len(P)):
            p, q = P[k], P[(k+1) % len(P)]; up = V((0,0,1)); c = shade(color, var)
            if RND.random() < .14: c = mix(c, "stone", .45)
            if low: c = mix(low, c, min(1, .35+.65*i/max(1, rows*.5)))
            plate(mb, p*ra+up*za, q*ra+up*za, q*rb+up*zb, p*rb+up*zb, depth, gap, c, full)
    core = lathe([(r0-.004, z0), (r1-.004, z1)], color=MORTAR, sides=sides, bevel=0)
    return join([core, mb.obj()], "masonry")
def wall(p0, p1, z0, z1, rows, per, color="marble", depth=.018, gap=.02, var=.05, full=True):
    """Courses on a flat wall; outside is on the right when walking p0 -> p1."""
    mb = MB(); p0, p1 = V((*p0, 0)), V((*p1, 0)); H = (z1-z0)/rows; up = V((0,0,1))
    for i in range(rows):
        ts = [0]+[(k+.5)/per for k in range(per)]+[1] if i % 2 else [k/per for k in range(per+1)]
        for a, b in zip(ts, ts[1:]):
            A, B = p0.lerp(p1, a), p0.lerp(p1, b); c = shade(color, var)
            if RND.random() < .14: c = mix(c, "stone", .45)
            plate(mb, A+up*(z0+i*H), B+up*(z0+i*H), B+up*(z0+i*H+H), A+up*(z0+i*H+H), depth, gap, c, full)
    return mb.obj()
def roof(R, z, h, sides=12, per=1, rows=6, rnd=True, curve=1.3, lip=.022, top=0.0, color="royal", ribs=False, band=True, spin=0.0, thick=True):
    """A flared roof in rows of pointed tiles; R corner radius at the eave. Gold band under the eave, optional gold ribs on the corners."""
    rad = lambda t: top+(R-top)*(1-t)**curve; mb = MB(); up = V((0,0,1))
    for i in range(rows):
        t0, t1 = i/rows, (i+1)/rows; P = perim(sides, per, i % 2, rnd); ra, rb = rad(t0)+lip, rad(t1)+lip*.35; za, zb = z+h*t0-(.25*h/rows if i else .0), z+h*t1
        for k in range(len(P)):
            p, q = P[k], P[(k+1) % len(P)]; c = shade(color, .10); r = RND.random()
            if r < .16: c = mix(c, "sky", .22)
            elif r < .32: c = mix(c, "royal_dark", .5)
            m = (p+q)*.5; w = (q-p).length*ra; dz = min(.035, w*.22)
            A, M, B = p*ra+up*za, m*(ra+.004)+up*(za-dz), q*ra+up*za; C, D = q*rb+up*zb, p*rb+up*zb; th = up*-.018; o = m+up*.3
            hi, lo_ = tuple(x*1.1 for x in c), tuple(x*.62 for x in c); mb.face((A, M, B, C, D), [c, hi, c, lo_, lo_], o); d = mix(c, "royal_dark", .6); 
            if thick: mb.face((A+th, M+th, M, A), d, m); mb.face((M+th, B+th, B, M), d, m)
    N = 4 if thick else 3; prof = [(rad(k/N)-.004 if k < N or top else 0, z+h*k/N) for k in range(N+1)]; parts = [spare(mb.obj()), lathe([(R*.8, z-.03), (R, z-.03)]+prof, color="royal_dark", sides=sides, bevel=0)]
    if band: parts.append(lathe([(R*.86, z-.075), (R-.02, z-.075), (R-.005, z-.02), (R-.03, z-.02)], color="gold", sides=sides, bevel=0, kind="metal"))
    if ribs:
        for k in range(sides):
            a = 2*math.pi*k/sides; pts = [V((math.cos(a)*(rad(t)+lip*1.1), math.sin(a)*(rad(t)+lip*1.1), z+h*t)) for t in (-.0, .12, .28, .5, .75, .97)]
            parts.append(tube(pts, [.026, .022, .02, .018, .016, .014], "gold", sides=5 if thick else 4, kind="metal"))
    o = join(parts, "roof")
    return place(o, rot=(0,0,spin)) if spin else o
class Wins:
    """Collects lit windows: pane (glow) + frame, on a surface at distance d from (cx,cy) whose normal points to `ang` degrees."""
    def __init__(s): s.p, s.f, s.m = MB(), MB(), MB()
    def add(s, w, h, d, z, ang, at=(0,0), frame="gold", fw=.022, side=0.0, tilt=0.0, bar=False):
        a = math.radians(ang); n = V((math.cos(a), math.sin(a), 0)); t = V((-n.y, n.x, 0))*-1; o = V((*at, z))+n*d+t*side; up = V((0,0,1))
        n_ = 1 if w < .1 else 2; P = arch(w, h, n_); Q = arch(w+2*fw, h+2.4*fw, n_); W = lambda x, zz, y: o+t*x+up*zz+n*(y-tilt*zz); fm = s.m if frame.startswith("gold") else s.f
        q = [W(x, zz-fw, .032) for x, zz in Q]; b = [W(x, zz-fw, -.02) for x, zz in Q]; c = V((0,0,0))
        fm.face(q, frame, n)
        for i in range(len(q)): j = (i+1) % len(q); fm.face((q[i], q[j], b[j], b[i]), frame, (q[i]+q[j])/2-(o+up*h/2+n*.03))
        s.p.face([W(x, zz, .038) for x, zz in P], "gold", n)
        if bar:
            for x0, x1, y0, y1 in ((-.008, .008, 0, h*.97), (-w/2, w/2, h*.46, h*.46+.016)): fm.face([W(x0, y0, .043), W(x1, y0, .043), W(x1, y1, .043), W(x0, y1, .043)], frame, n)
    def objs(s): return [m.obj(k) for m, k in ((s.p, "glow_window"), (s.f, "vc"), (s.m, "metal")) if m.f]
def banner(w, h, d=.02, color="royal", trim="gold", emblem=True):
    """Hanging swallow-tail banner facing +Y, top centre at the origin."""
    o = [cprism([(-w/2-.018, 0), (w/2+.018, 0), (w/2+.018, -h*.86), (0, -h-.03), (-w/2-.018, -h*.86)][::-1], d, color=trim), cprism([(-w/2+.012, -.012), (w/2-.012, -.012), (w/2-.012, -h*.82), (0, -h+.012), (-w/2+.012, -h*.82)][::-1], d+.014, color=color),
         place(cbox((w+.09, .035, .035), color="gold", ch=.01, kind="metal"), (0, 0, -.012))]
    if emblem: o.append(place(star(w*.40, w*.15, d*.5+.03, color="gold"), (0, 0, -h*.42)))
    return join(o, "banner")
def merlon_lo(w, d, h):
    """18 triangles: block with a sloped cap."""
    mb = MB(); q = lambda x, y, z: [V((-x, -y, z)), V((x, -y, z)), V((x, y, z)), V((-x, y, z))]; L = [q(w/2, d/2, 0), q(w/2, d/2, h), q(w/2+.012, d/2+.012, h+.004), q(w/2*.6, d/2*.45, h*1.32)]
    for a, b, c in ((L[0], L[1], "marble"), (L[2], L[3], mix("marble", "snow", .7))):
        for i in range(4): j = (i+1) % 4; mb.face((a[i], a[j], b[j], b[i]), c, (a[i]+a[j])*V((1,1,0)).x if 0 else V(((a[i]+a[j]).x*(1/w), (a[i]+a[j]).y*(1/d), .1)))
    mb.face(L[3], mix("marble", "snow", .9), (0,0,1)); return mb.obj()
def slab(sides, prof, color="marble", bevel=.018, **k): return lathe(prof, color=color, sides=sides, bevel=bevel, **k)
# ================================================================ ARCHER
def arrow_parts(l=.9, k=1.0):
    """An elven arrow along +Y from y=0: pale shaft, wound nock, steel leaf head with bright edges, three cut feathers. k thickens it."""
    P = [tube([(0, 0, 0), (0, l-.12, 0)], [.017*k, .017*k], "wood_light", 6), tube([(0, l-.2, 0), (0, l-.1, 0)], [.026*k, .022*k], "gold", 6, "metal"), tube([(0, .19*k**.5, 0), (0, .21*k**.5, 0)], [.024*k, .024*k], "gold", 6, "metal")]; mb = MB(); b, t = V((0, l-.14, 0)), V((0, l+.12, 0))
    for s in (1, -1):
        for u in (1, -1): w = V((s*.062*k, l-.075, 0)); r = V((0, l-.05, u*.022*k)); mb.face((b, w, r), mul("steel", .8), (s, -1, u)); mb.face((w, t, r), mul("steel", 1.45 if u > 0 else 1.0), (s, .3, u))
    P.append(mb.obj("metal")); f = MB()
    for i in range(3):
        a = math.radians(90+120*i); n = V((math.cos(a), 0, math.sin(a))); t = n.cross(V((0, 1, 0))); c = "royal" if i else "sky"; q = [n*.012*k+V((0, .2, 0)), n*.07*k+V((0, .15, 0)), n*.082*k+V((0, .09, 0)), n*.055*k+V((0, .075, 0)), n*.075*k+V((0, .055, 0)), n*.078*k+V((0, -.01, 0)), n*.012*k+V((0, .02, 0))]
        for s in (1, -1): f.face([p+t*s*.003 for p in q], [mul(c, .8), c, mul(c, 1.2), mul(c, .6), mul(c, 1.2), mul(c, 1.1), mul(c, .7)], t*s)
    return P+[spare(f.obj())]
def elf(at=(0, -.25, 1.16), s=1.4):
    """The archer at the great bow: ivory cloak with real folds, deep green hood and sleeves, long fair hair, pointed ears, quiver."""
    e = []; mb = MB(); N = 14; CL, GR = "efe5cb", "2f7a3e"; H = [(.0, .128, 1), (.07, .112, .9), (.17, .083, .55), (.25, .072, .2), (.295, .05, 0), (.315, .02, 0)]; F = lambda i, k: 1+.16*k*(1 if i % 2 else -1)
    G = [[V((math.cos(2*math.pi*i/N)*r*F(i, k), math.sin(2*math.pi*i/N)*r*.86*F(i, k), z)) for i in range(N)] for z, r, k in H]
    for j in range(len(G)-1):
        for i in range(N): i2 = (i+1) % N; q = lambda a, b: mul(CL, (1.12 if a % 2 else .74)*(.85+.06*b)); mb.face((G[j][i], G[j][i2], G[j+1][i2], G[j+1][i]), [q(i, j), q(i2, j), q(i2, j+1), q(i, j+1)])
    for i in range(N):                                  # the mantle over the shoulders, cut in points
        a0, a1 = 2*math.pi*i/N, 2*math.pi*(i+1)/N; am = (a0+a1)/2; q = lambda a, r, z: V((math.cos(a)*r, math.sin(a)*r*.88, z)); cc = mul(GR, 1.15 if i % 2 else .85)
        mb.face((q(a0, .112, .2), q(am, .12, .165), q(a1, .112, .2), q(a1, .075, .275), q(a0, .075, .275)), [cc, mul(cc, 1.4), cc, mul(cc, .9), mul(cc, .9)], q(am, 1, 1)); mb.face((q(a0, .075, .275), q(a1, .075, .275), q(a1, .045, .315), q(a0, .045, .315)), mul(cc, 1.1), q(am, 1, 1))
    e += [spare(mb.obj()), lathe([(.13, .0), (.14, .008), (.13, .024)], color=GR, sides=N, bevel=0)]
    e += [ball(.062, (0, .012, .368), "skin", (.95, .95, 1.08)), ball(.07, (0, -.008, .388), lambda p, n: mul("wheat", 1.2 if n.z > .3 else .95), (1, 1, .92)), tube([(0, -.03, .41), (0, -.066, .34), (0, -.082, .25), (0, -.084, .17)], [.052, .05, .034, 0], lambda p, n: mul("wheat", 1.15 if n.z > 0 else .88), 7), torus(.069, .007, (0, -.002, .402), rot=(10,0,0), seg=12, sides=4)]
    e += [aim(lathe([(.026, 0), (.03, .02), (.03, .15), (.034, .16), (.026, .165)], color="leather", sides=7, bevel=0), (.05, -.1, .14), (.35, -.12, 1))]+[tube([(.105+.012*k, -.125, .3), (.125+.016*k, -.13, .37)], [.006, .012], "snow" if k != 1 else "sky", 4) for k in (-1, 0, 1)]
    f = MB()
    for t in (-1, 1): f.face([V((t*.024+x*.009, .069, .372+z*.012)) for x, z in ((-1, 0), (0, -1), (1, 0), (0, 1))], "2b4a6b", (0, 1, 0)); f.face([V((t*.024+x*.013, .070, .39+z*.004+x*t*.002)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "wheat_dark", (0, 1, 0)); f.face((V((t*.010, .068, .350)), V((0, .066, .372)), V((0, .083, .354))), mul("skin", 1.05), (t, .5, .2))
    e.append(spare(f.obj()))
    for t in (-1, 1): e += [tube([(t*.045, .008, .375), (t*.09, -.012, .405), (t*.118, -.03, .432)], [.02, .014, 0], "skin", 5), tube([(t*.07, 0, .275), (t*.118, .08, .225), (t*.075, .15, .235)], [.036, .034, .026], GR, 7), tube([(t*.105, .1, .228), (t*.06, .175, .24)], [.03, .024], "leather", 7), ball(.024, (t*.045, .195, .243), "skin", detail=1)]
    for o in e: place(o, at, scale=s)
    return e
def archer():
    R = random.Random(11); hx = lambda r, a, z=0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z)); q6 = math.cos(math.pi/6); M = dict(c="f7f2e8", low="marble_shade"); WD = "84572f"
    # Layout of both levels: door 270, windows 210 330 (90), buttresses on the corners, ivy round the right window, lantern on the deck edge between door and window
    # ---- the round marble shaft on its wide pale plinth
    shaft = round_wall(.49, .415, .17, .96, 5, 9, 5, .025, holes=[(253, 287, .60)], **M); foot = plinth(seed=4, moss=(222, 318)); b = [shaft, foot]; sk = Skin(b)
    b += [at_ang(door(.225, .45, seed=3, fan=True), .492, 270, .18), ring_stones(.405, .93, .055, 13, .055, seed=2), hoop(.425, .872, .05, 15, 15, "iron", seed=3)]
    for a in (210, 330, 90, 150, 30): b.append(against(window(.12, .26, seed=a), sk.at(a, .40), -.006))
    for a, z, l, d in ((234, .84, .3, (.15, 0, -1)), (60, .8, .36, (0, 0, -1)), (180, .78, .36, (.1, .2, -1))): b.append(crack(sk, sk.at(a, z), d, l, .014, R.random()))
    b += [ivy(sk, [(350, .17), (353, .42), (348, .68), (334, .8), (318, .86)], 46, .055, .055, 4), fern(hx(.585, 344, .18), .12, 6, .09, seed=5), moss(sk, sk.at(188, .34), .17, .06, 2)]
    # ---- the carved timber deck on six curled brackets (the hub closes the middle: the stand rocks when the bow fires)
    b.append(lathe([(.2, 1.1), (.2, 1.15), (.0, 1.151)], color="7a4f2c", sides=6, bevel=0))
    for k in range(6):
        a = 60*k; b.append(at_ang(corbel(.27, .25, .09, "wood", False, k), .435, a, 1.055))
        p, q = hx(.70, a, 1.095), hx(.70, a+60, 1.095); b += [beam(p, q, .085, .075, WD, cuts=2, rings=False, seed=k)]
        for j, d in enumerate((.18, .325, .47)): w = .148; L = 2*(d+w/2)*math.tan(math.pi/6)-.02; b.append(at_ang(plank(L, w-.008, .03, "wood_light" if (j+k) % 3 else "b07d4a", 1 if j else 0, 3 if j else 2, k*5+j), d+.012, a+30, 1.125))
        # breastwork: upright boards with cut tips, a rail lashed to the posts
        for j in range(5):
            x = (j-2)*.112; h = .17+R.uniform(-.012, .03); c = tone(R.choice(("wood", "aa7846", "wood_light")), .1, .8, R); m = MB(); t = R.uniform(-.012, .012); P = [(-.05, 0), (.05, 0), (.05, h-.035), (t, h), (-.05, h-.035)]
            m.face([V((-x_, .016, z)) for x_, z in P], [mul(c, .7), mul(c, .7), c, mul(c, 1.2), c], (0, 1, 0)); m.face([V((-x_, -.012, z)) for x_, z in P], mul(c, .85), (0, -1, 0))
            for u in range(1, 5): A, B = P[u], P[(u+1) % 5]; m.face([V((-A[0], .016, A[1])), V((-B[0], .016, B[1])), V((-B[0], -.012, B[1])), V((-A[0], -.012, A[1]))], mul(c, 1.45 if u in (2, 3) else .7), (-(A[0]+B[0])/2, 0, .12 if u in (2, 3) else 0))
            grain(m, lambda a_, b_: V((-b_, .0185, a_)), h*.8, .09, 1, c, R); b.append(at_ang(place(m.obj(), (x, 0, 0)), .70*q6-.03, a+30, 1.13))
        rl = beam(hx(.675, a, 1.262), hx(.675, a+60, 1.262), .056, .04, "cf9f68", cuts=1, rings=False, seed=k+9); b.append(rl)
        b += [beam(hx(.695, a, 1.03), hx(.695, a, 1.33), .1, None, WD, hx(1, a), 0, False, k), strap(hx(.695, a, 1.095), UP, .1, None, .075, "iron", hx(1, a)), place(place(cap_stone(.125, .125, .05, "wood_light", "vc"), (0, -.0625, .02)), hx(.695, a, 1.325), (0, 0, a)), place(cone(.055, .06, (0, 0, 0), "wood_light", 4, bevel=0, spin=.5), hx(.695, a, 1.365), (0, 0, a))]
        # roof posts under the ridges: from the camera side the view between them stays open
        b += [beam(hx(.40, a, 1.14), hx(.40, a, 2.12), .058, None, WD, hx(1, a), 1, False, k+20), strap(hx(.40, a, 1.2), UP, .058, None, .04, "iron", hx(1, a), False), lash(hx(.40, a, 1.92), UP, .034, 3, .016, 8, True)]
    # ---- the great blue roof, small and high so the archer shows; a golden arrow for a spire
    b.append(tiled_roof(.47, 2.09, .54, 6, 6, .15, 1.3, seed=6, rw=.042, chip=.14, slip=.07))
    b += [lathe([(.06, 2.56), (.04, 2.61), (.02, 2.64), (.018, 2.78)], color="gold", sides=6, bevel=0, kind="metal"), ball(.036, (0, 0, 2.67), "gold", (1, 1, .8), 1, kind="metal"), aim(lathe([(.02, 0), (.065, .035), (0, .18)], color="gold", sides=4, bevel=0, kind="metal"), (0, 0, 2.76), UP)]
    if "--count" in sys.argv: print("NOTE", sorted(((sum(len(p.vertices)-2 for p in o.data.polygons), o.name) for o in b), reverse=True)[:14])
    base = strip_down(join(b, "Base"), -.8)
    # ---- the turning head: ONE great ivory bow on a dark wooden stand, the elf at the grip
    head = empty("Head", (0, 0, 1.16)); zc = 1.47; dk = "5a3a22"
    st = [lathe([(.13, 1.15), (.13, 1.18), (.07, 1.21), (.05, 1.3), (.05, zc-.06), (.085, zc-.045)], color=dk, sides=8, bevel=0), lathe([(.05, 1.3), (.07, 1.31), (.07, 1.345), (.05, 1.355)], color="gold", sides=8, bevel=0, kind="metal")]
    st += [beam((0, -.14, zc-.02), (0, .66, zc-.02), .085, .07, dk, cuts=1, rings=False, seed=2), strap((0, .1, zc-.02), (0, 1, 0), .085, .07, .04, "iron"), strap((0, .47, zc-.02), (0, 1, 0), .085, .07, .04, "iron")]
    st += [place(hewn(.17, .13, .16, c="gold", rough=.03, ch=.03, seed=1, kind="metal"), (0, .66, zc-.08))]
    bow = join(st+elf(), "Bow"); parent(bow, head); muz = empty("Muzzle", (0, .85, zc), head); parts = {}; g0 = V((0, .66, zc))
    K = [V(p) for p in ((0, .66, 0), (.2, .735, 0), (.45, .71, .0), (.68, .55, .0), (.84, .32, .0), (.93, .15, .0), (1.02, .14, .0), (1.05, .25, .0))]
    def curve(t):          # one smooth line through the points
        t = max(0, min(len(K)-1.0001, t)); i = int(t); f = t-i; a, b_, c, d = K[max(0, i-1)], K[i], K[i+1], K[min(len(K)-1, i+2)]; return (b_*2+(c-a)*f+(a*2-b_*5+c*4-d)*f*f+(b_*3-a-c*3+d)*f*f*f)*.5
    rad = lambda t: np.interp(t, (0, .8, 2, 3.5, 4.6, 5.4, 6.4, 7), (.07, .088, .084, .066, .05, .044, .032, .012))
    for s, nm in ((1, "LimbR"), (-1, "LimbL")):
        at = lambda t: (lambda p: V((s*p.x, p.y, zc)))(curve(t)); run = lambda a, b_, n, f, cc, kind="vc", sd=8: tube([at(a+(b_-a)*i/n) for i in range(n+1)], [rad(a+(b_-a)*i/n)*f(i/n) for i in range(n+1)], cc, sd, kind); iv = lambda p, n: mul("f3ead6", 1.06 if n.z > .3 else .92 if n.z > -.3 else .72)
        g = [run(.15, 5.5, 15, lambda f: 1, iv), run(5.3, 7, 6, lambda f: 1.22-.1*f, "gold", "metal", 6), run(1.7, 2.75, 4, lambda f: 1.12+.07*math.sin(math.pi*f), lambda p, n: mul("royal", 1.15 if n.z > .3 else .8))]
        l = join(g, nm); pivot(l, g0); parent(l, bow); tip = at(5.5); nock = V((0, -.03, zc)); g = join([tube([tip, nock], [.011, .011], "snow", 4)], "String"+nm[-1]); pivot(g, tip); parent(g, l)
        # released: limbs spring forward by 14 deg, the string straightens
        dl = 14*s; rt = Matrix.Rotation(math.radians(dl), 3, "Z") @ (tip-g0)+g0; L = (nock-tip).length; want = V((0, rt.y+.0, zc))-rt
        ang = math.degrees(math.atan2(want.y, want.x)-math.atan2((nock-tip).y, (nock-tip).x)); ang = (ang+180) % 360-180-dl
        parts[l] = {"rot": [(0, (0,0,0)), (.05, (0,0,dl)), (.1, (0,0,dl*.7)), (.2, (0,0,dl*.85)), (.4, (0,0,0))]}
        parts[g] = {"rot": [(0, (0,0,0)), (.05, (0,0,ang)), (.1, (0,0,ang*.8)), (.2, (0,0,ang*.85)), (.4, (0,0,0))], "scale": [(0, 1), (.05, want.length/L), (.2, want.length/L), (.4, 1)]}
    ar = arrow_parts(.98); [place(o, (0, -.02, zc+.055)) for o in ar]; ar = join(ar, "Arrow"); pivot(ar, (0, .3, zc+.04)); parent(ar, bow)
    parts[ar] = {"loc": [(0, (0,0,0)), (.03, (0,.25,0)), (.04, (0,0,0)), (.4, (0,0,0))], "scale": [(0, 1), (.03, 1), (.04, .001), (.26, .001), (.38, 1), (.4, 1)]}
    parts[bow] = {"rot": [(0, (0,0,0)), (.05, (5,0,0)), (.16, (-2,0,0)), (.3, (0,0,0)), (.4, (0,0,0))], "loc": [(0, (0,0,0)), (.05, (0,-.07,.01)), (.2, (0,.01,0)), (.4, (0,0,0))]}
    # ---- level 2: marble buttresses with gold caps, banners from the rail, a gold crown on the eave and a tall lit storey with its own roof
    L = []
    for k in range(6):
        a = 60*k; S = [hewn(.17, .22, .22, (0, .125, .10), "f3ede1", ch=.015, rough=.05, seed=k), hewn(.155, .19, .2, (0, .11, .315), "f7f2e8", ch=.014, rough=.05, seed=k+9), hewn(.14, .15, .16, (0, .085, .51), "f7f2e8", ch=.013, rough=.05, seed=k+20), hewn(.165, .19, .05, (0, .1, .665), "gold", ch=.014, rough=.02, seed=k, kind="metal"), place(cone(.075, .11, (0, 0, 0), "gold", 4, bevel=0, kind="metal", spin=.5), (0, .1, .71))]
        L.append(at_ang(join(S, "bt"), .47, a, 0))
        if k != 4: L.append(at_ang(cloth(.3, .44 if k in (0, 1, 2) else .26, seed=k+3, point=.09), .70*q6+.045, a+30, 1.27 if k in (3, 5) else 1.2))
        L.append(at_ang(crest(.47, .05, .1, 3), .47*q6+.012, a+30, 2.07))
        L.append(at_ang(window(.13, .27, "gold", seed=k), .262*q6+.012, a+30, 2.33))
    L += [ring_wall([hx(.262, 60*k)[:2] for k in range(6)], None, 2.2, 2.66, 3, .16, 7, depth=.018, bevel=.009, c="f7f2e8", lo=True), hoop(.27, 2.28, .035, 6, 0, d=.022), tiled_roof(.345, 2.65, .48, 6, 5, .135, 1.3, seed=8, rw=.042)]
    L += [lathe([(.045, 3.07), (.034, 3.12), (.018, 3.14), (.016, 3.3)], color="gold", sides=6, bevel=0, kind="metal"), ball(.04, (0, 0, 3.16), "gold", (1, 1, .8), 1, kind="metal"), place(star(.12, .042, .045, R2=.08), (0, 0, 3.34))]
    lv = join(L, "Lv2"); parent(lv, base); pn, idle = pennant((.02, 0, 3.23), .38, .13, 3, lv, ang=20)
    # ---- one small living thing at level 1: a lantern swinging from an iron arm on the deck edge
    hk = hx(.70, 290, 1.03); ln = lantern(1.1); place(ln, hk); pivot(ln, hk); parent(ln, base); T = 2.4; idle[ln] = {"rot": [(T*k/8, (9*math.sin(2*math.pi*k/8), 6*math.sin(2*math.pi*k/8+1.1), 0)) for k in range(9)]}
    clip("idle", T, idle, loop=True); clip("fire", .4, parts)
    finish("archer", [("", 25, 42, None, 0), ("_game", 0, 50, None, 0), ("_f1", 25, 42, "fire", .06), ("_side", 110, 30, None, 0), ("_top", 205, 55, None, 0)], yaw=24, pitch=24, turn=-140)
# ================================================================ KNIGHT
def knight():
    """A giant marble knight on his pedestal, sword raised, that steps out of stillness to strike. Level 2: a crown and great gold-tipped wings raised in a V."""
    from statues_parts import MAR, COOL, SHD, DEEP, SwordArm, cape, carved, cprism2, fissure, fist, gaps, greatsword, helm, limb, loft, oval, packed, pauldron, pedestal, plume, sabaton, shell, shield, sweep, turn, wing, yoke
    Y, zf = V((0, 1, 0)), .42; foot = pedestal(3); sk = Skin([foot]); pol = lambda r, a, z=0: (r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z)
    b = [foot, crack(sk, sk.on(-.16, .36), (.7, -.5, 0), .30, .014, 3, False), crack(sk, sk.on(.40, -.06), (-.3, -1, 0), .2, .012, 5, False), crack(sk, sk.at(283, .345), (.25, 0, -1), .15, .014, 6, False)]
    b += packed(241, .665, 2, 10, (3, .060), 2, 2)+packed(207, .690, 5, 11, (2, .050), 1, 2)+packed(338, .668, 7, 12, (2, .055), 2, 2)+[fern(pol(.67, 233, .01), .12, 5, .085, seed=5)]+[moss(sk, sk.at(a, z), w, h, i, 3, t=.030) for i, (a, z, w, h) in enumerate(((217, .165, .24, .075), (339, .160, .20, .070), (326, .285, .11, .045)))]
    for k in range(6): b.append(at_ang(star(.066, .023, .020, color="c9973f"), .566, 60*k+30, .262))
    base = strip_down(join(b, "Base"), -.8); head = empty("Head", (0, 0, zf))
    # ---- legs: a wide stance, left foot forward; lapped plates over a dark under-suit, a pleated blue tabard
    h = []
    for s, fy, yaw in ((1, -.12, -24), (-1, .15, 16)):
        an, kn, hp = V((s*.255, fy-.03, zf+.10)), V((s*.245, fy*.65+.07, .83)), V((s*.13, 0, 1.17)); fr = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Y
        h += sabaton((s*.255, fy, zf), yaw, 1.06)+[limb(an-UP*.02, kn, fr, ((.02, .088, .098), (.10, .102, .114), (.22, .104, .118), (.55, .128, .146, -.012), (.86, .108, .118), (.93, .122, .134)), N=12, ridge=.13, seed=3, lip=0), limb(kn-UP*.05, hp, fr, ((0, .092, .10), (.35, .135, .145), (1.0, .150, .165)), SHD, 10, ch=0)]
        h += [limb(kn+UP*.03, hp, fr, ((.02, .116, .126), (.07, .136, .148), (.62, .158, .166), (.66, .150, .158)), COOL, 12, ridge=.10, seed=4, lip=0)]
        h += [loft([oval(kn+fr*y+UP*.012, fr, UP, r, r*1.12, 10) for y, r in ((-.02, .128), (.085, .130), (.125, .100), (.160, .045))], MAR, .012, seed=6), turn(cprism2([(-.085, -.02), (.085, -.02), (.12, .06), (.0, .145), (-.12, .06)], .035, COOL), kn+fr*.105+UP*.055, UP-fr*.28, fr)]
    h += [limb((0, 0, 1.04), (0, 0, 1.24), Y, ((0, .235, .205), (1, .225, .185)), DEEP, 12, ch=0)]
    for i, (z, w, d) in enumerate(((1.035, .294, .247), (1.155, .262, .220))): h.append(limb((0, 0, z), (0, 0, z+.14), Y, ((0, w, d), (.20, w+.006, d+.006), (1, w-.045, d-.045)), (MAR, COOL)[i], 18, .05, .5, .012, seed=i, lip=0))
    for s in (-1, 1):
        h.append(turn(cprism2([(-.085, 0), (.085, 0), (.115, -.20), (.0, -.285), (-.115, -.20)], .042, COOL, ch=.013, seed=8, lip=(4, 3, 2)), (s*.185, .185, 1.080), (s*-.10, -.22, 1), (s*.55, 1, 0))); h.append(turn(cprism2([(-.095, 0), (.095, 0), (.115, -.19), (-.115, -.19)], .042, ch=.013, seed=9, lip=(3, 2)), (s*.262, -.03, 1.080), (s*-.26, 0, 1), (s, 0, 0)))
    h += [place(cloth(.205, .46, rod=False, seed=4, point=.10, back=True), (0, .225, 1.07), (-6, 0, 0)), sweep(oval((0, 0, 1.262), UP, Y, .232, .192, 18, .05, .5), [(-.01, -.024), (.014, -.020), (.014, .018), (-.012, .024)], "e2a62c"), place(star(.075, .028, .03), (0, .215, 1.262))]
    parent(gaps(join(h, "Legs")), head)
    # ---- torso: a keeled breastplate over a lower plate, gorget, helm with a face, shoulder plates; the cloak hangs from a collar with two clasps
    hip, sh = V((0, 0, 1.20)), V((.375, .0, 1.62)); chest = [oval((0, dy, z), UP, Y, rx, ry, 18, .10, .6) for z, rx, ry, dy in ((1.31, .226, .184, 0), (1.44, .292, .232, .008), (1.56, .335, .262, .012), (1.65, .325, .245, .004), (1.72, .235, .185, 0), (1.755, .150, .135, 0))]; T = [loft(chest, MAR, .014, seed=1, lip=0)]
    T += [limb((0, 0, 1.24), (0, 0, 1.42), Y, ((0, .226, .186), (.12, .238, .198), (.90, .286, .234), (1, .280, .226)), COOL, 18, .16, .6, .012, seed=2, lip=0), limb((0, 0, 1.70), (0, 0, 1.83), Y, ((0, .212, .192), (.18, .220, .201), (.8, .165, .165), (1, .158, .158)), COOL, 18, .14, .3, .012, seed=3, lip=0), limb((0, 0, 1.78), (0, 0, 1.88), Y, ((0, .150, .152), (1, .140, .145)), DEEP, 12, ch=0)]
    T += [place(star(.115, .036, .03, R2=.085), (0, .292, 1.555), (4, 0, 0))]; hd_ = helm()+plume()+[loft([oval((0, .02, z), UP, Y, r, r*1.15, 12) for z, r in ((2.235, .062), (2.268, .072), (2.305, .050))], "e2a62c", .008, kind="metal")]
    for o in hd_: o.data.transform(Matrix.Translation((0, 0, 1.80)) @ Matrix.Rotation(math.radians(9), 4, "X") @ Matrix.Translation((0, 0, -1.80)))      # chin up: the camera looks down on him
    T += hd_
    for s in (-1, 1): T += [place(o, (s*.375, .0, 1.635)) for o in pauldron(s, 34 if s < 0 else 12, 3 if s < 0 else 7)]+[turn(cprism2([(-.115, 0), (.115, 0), (.095, .085), (0, .125), (-.095, .085)], .035, COOL, ch=.011, seed=5), (s*.225, .02, 1.735), (s*-.10, 0, 1), (s, 0, 0))]
    torso = join(T, "Torso"); sk = Skin([torso]); X = [fissure(sk, [(.26, .2, 1.665), (.165, .25, 1.56), (.205, .25, 1.46), (.115, .22, 1.345)], .015, 3), fissure(sk, [(.33, -.15, 1.80), (.41, -.03, 1.82), (.40, .07, 1.80), (.50, .15, 1.74)], .015, 5, n=(.30, 0, 1))]; cp, edge = cape([torso])
    torso = gaps(join([torso]+X+yoke(lambda u: edge(u, 0)), "Torso")); pivot(torso, hip); parent(torso, head)
    cp = join([cp], "Cape"); pivot(cp, (0, -.24, 1.70)); parent(cp, torso)
    # ---- the shield arm
    sp, el, hd = V((-.375, 0, 1.62)), V((-.50, .06, 1.33)), V((-.40, .30, 1.24)); A = [limb(sp, el, Y, ((0, .095, .10), (.6, .092, .095), (1, .080, .085)), SHD, 12, ch=0), limb(el, hd, UP, ((-.12, .085, .085), (.10, .102, .105), (.7, .088, .09), (.86, .10, .10)), MAR, seed=2, lip=-1), ball(.095, el, COOL, detail=2)]+fist(hd, (-.75, -.1, .6), (.3, 1, 0))
    A.append(place(shield(), (-.50, .40, 1.17), (-9, 4, 27))); al = gaps(join(A, "ShieldArm")); pivot(al, sp); parent(al, torso)
    # ---- the sword arm: shoulder, elbow and wrist all move
    hand, el, ax, ed = V((.69, .14, 1.93)), V((.665, -.04, 1.585)), V((.20, -.12, 1)).normalized(), V((1, .35, 0)); kn = V((-.25, 1, 0))
    up_ = gaps(join([limb(sh, el, UP, ((0, .10, .10), (.45, .108, .108), (1, .088, .088)), SHD, 12, ch=0), limb(sh.lerp(el, .42), el, UP, ((0, .108, .112), (.12, .122, .126), (.72, .108, .112), (.80, .100, .104)), COOL, seed=1, lip=-1)], "Arm")); pivot(up_, sh); parent(up_, torso); w = el.lerp(hand, .80); out = V((1, -.6, 0))
    fo = [ball(.105, el, SHD, (1, 1, 1), 2), loft([oval(el+out.normalized()*y, out, UP, r, r*1.15, 12) for y, r in ((.05, .098), (.10, .090), (.135, .035))], COOL, .010, seed=4), limb(el, w, out, ((.04, .086, .086), (.20, .112, .112), (.74, .096, .098), (.92, .126, .130), (1.04, .134, .138), (1.05, .11, .114)), MAR, ridge=.06, seed=2, lip=-1), sweep(oval(el.lerp(w, .97), w-el, out, .130, .134, 16, .06, .4), [(-.004, -.012), (.008, -.010), (.008, .010), (-.004, .012)], "e2a62c", up=(w-el).normalized())]+fist(hand, ax, kn, 1.06, COOL)
    fo = gaps(join(fo, "Fore")); pivot(fo, el); parent(fo, up_); BL = 1.40; sw = turn(greatsword(BL), hand, ax, ax.cross(ed)*-1); pivot(sw, hand); parent(sw, fo); parent(empty("Muzzle", (0, 1.73, .1)), head)
    # ---- the blow: wind up over the shoulder, down on the hexagon in front (tip on its ground at .43 s, as the game counts), then a sweep to the left
    rig = SwordArm(hip, sh, el, hand, ax, ed); P = lambda rot, loc, hand, blade, edge, pole: dict(rot=rot, loc=loc, hand=hand, blade=blade, edge=edge, pole=pole); tip = lambda at, d: tuple(V(at)-V(d).normalized()*BL)
    rest = P((0,0,0), (0,0,0), hand, ax, ed, el-(sh+hand)/2); dh, dt = (-.05, .60, -.80), (-.86, .30, -.40); hh, ht = tip((0, 1.74, .06), dh), tip((-1.22, 1.12, .20), dt)
    K = [(0, "lin", rest), (.2333, "io", P((9,0,-30), (.02,-.05,0), (.62,-.24,2.06), (.10,-.80,.62), (.2,.6,.8), (1,-.3,-.5))), (.3, "lin", P((11,0,-33), (.02,-.06,0), (.60,-.27,2.08), (.12,-.86,.50), (.2,.6,.8), (1,-.3,-.5))), (.3667, "in", P((-12,0,-8), (0,.03,-.01), (.50,.40,1.95), (.30,.35,.88), (0,.95,-.3), (1,-.2,-.3))), (.40, "lin", P((-23,0,3), (0,.07,-.03), (.38,.80,1.64), (.20,.95,.12), (-.08,.1,-.95), (1,-.2,-.15))), (.4333, "lin", P((-33,0,12), (0,.11,-.05), hh, dh, (-.15,-.8,-.6), (1,-.2,0))), (.5, "lin", P((-34,0,13), (0,.11,-.055), hh, dh, (-.15,-.8,-.6), (1,-.2,0))),
        (.6333, "io", P((-24,0,40), (0,.09,-.05), ht, dt, (.3,.95,-.05), (1,.2,.3))), (.7333, "out", P((-22,0,43), (0,.08,-.05), tuple(V(ht)+V((-.04,-.03,.02))), (-.92,.22,-.34), (.3,.95,-.05), (1,.2,.3))), (.8667, "io", P((-6,0,14), (0,.02,-.01), (.42,.62,1.55), (-.25,.62,.75), (.6,.6,.2), (1,-.3,-.4))), (1.0, "io", rest)]
    (tr, tl, aa, fa, sa), H = rig.play(K, 1.0); f = 13; print("NOTE knight hand at the blow", [round(x, 2) for x in H[f]], "wanted", [round(x, 2) for x in hh], "sweep", [round(x, 2) for x in H[19]], [round(x, 2) for x in ht])
    # ---- level 2: wings on a gold boss between the shoulder blades, and a crown; they turn with the torso
    L = [sweep(oval((0, 0, 2.115), UP, Y, .192, .218, 20, .06, .3), [(-.03, -.030), (.012, -.030), (.022, .030), (-.03, .034)], "e7b13a")]
    for k in range(9): a = 90+40*k; L.append(at_ang(place(cprism2([(-.042, 0), (.042, 0), (.030, .045), (0, .20 if k == 0 else .135), (-.030, .045)], .024, "e7b13a", .007, kind="metal"), rot=(-13, 0, 0)), .208+.018*abs(math.sin(math.radians(a))), a, 2.13)); L.append(at_ang(gem(.026, .06, sides=4), .212+.022*abs(math.sin(math.radians(a))), a, 2.115)) if k % 3 == 0 else None
    for o in L: o.data.transform(Matrix.Translation((0, 0, 1.80)) @ Matrix.Rotation(math.radians(9), 4, "X") @ Matrix.Translation((0, 0, -1.80)))
    yb = edge(0, .12).y-.012; L += [aim(lathe([(.125, 0), (.130, .03), (.105, .055), (.080, .058), (.074, .046), (0, .050)], color="e7b13a", sides=16, bevel=0, kind="metal"), (0, yb, 1.60), (0, -1, .25)), place(star(.085, .030, .03, color="f3ece0", kind="vc"), (0, yb-.060, 1.61), (14, 0, 0))]
    lv = join(L, "Lv2"); parent(lv, torso); W = {}
    for s in (1, -1): o = wing(s); pivot(o, (s*.05, -.37, 1.60)); parent(o, lv); W[o] = s
    shell(base, torso, al, up_, fo, sw, lv, *W, bpy.data.objects["Legs"])
    # ---- idle: only the cloak stirs (and the wings at level 2); the stone stands still
    T = 4.0; n = 8; idle = {cp: {"rot": [(T*k/n, (-1.6+2.2*math.sin(2*math.pi*k/n), 0, 2.0*math.sin(2*math.pi*k/n+1.2))) for k in range(n+1)]}}
    for o, s in W.items(): idle[o] = {"rot": [(T*k/n, (0, s*3.0*math.sin(2*math.pi*k/n), s*2.5*math.sin(2*math.pi*k/n+.7))) for k in range(n+1)]}
    clip("idle", T, idle, loop=True); c0, w0 = idle[cp]["rot"][0][1], {o: idle[o]["rot"][0][1] for o in W}
    fire = {torso: {"rot": tr, "loc": tl}, up_: {"rot": aa}, fo: {"rot": fa}, sw: {"rot": sa}, al: {"rot": [(0, (0,0,0)), (.27, (8,0,16)), (.4333, (-6,0,-14)), (.6333, (-4,0,-24)), (.7667, (-2,0,-18)), (1.0, (0,0,0))]}, cp: {"rot": [(0, c0), (.27, (-7,0,4)), (.3667, (-10,0,2)), (.4333, (-8,0,-4)), (.5333, (-8,0,2)), (.6333, (-9,0,6)), (.7667, (-7,0,-3)), (.8667, (-9,0,-4)), (1.0, c0)]}}
    for o, s in W.items(): fire[o] = {"rot": [(0, w0[o]), (.27, (-4, s*-9, s*-6)), (.4333, (6, s*16, s*8)), (.6333, (4, s*10, s*4)), (1.0, w0[o])]}      # they rise with the sword and beat down with the blow
    clip("fire", 1.0, fire)
    finish("knight", [("", 205, 34, None, 0), ("_game", 60, 50, None, 0), ("_f1", 215, 40, "fire", .27), ("_f2", 250, 35, "fire", .4667), ("_f3", 215, 40, "fire", .6333)], yaw=200, pitch=16)
    if "--noshots" not in sys.argv: sw.rotation_mode = "XYZ"; sw.rotation_euler.y = math.radians(40); hide(["Lv2"]); pic("knight", 200, 18)      # the icon: blade held out wide, so he fills the square
# ================================================================ CANNON
def cannon():
    """A roaring bronze bear is the mouth of a dwarven cannon: oak staves, iron hoops, blue carriage, spoked wheels, on a turning platform."""
    base = strip_down(join([EP.foot(6, (8, 63, 121, 186, 233, 307), (205, 32), (318, 198), ((282, .72, 12, .16),)), lathe([(.60, .178), (.585, .19)], color=joint("f7f2e8"), sides=20, bevel=0)], "Base"), -.8); head = empty("Head", (0, 0, .18)); zc = .84
    # ---- the carriage: turns with the bear, recoils less than the barrel
    c = [EP.turntable()]
    for s in (-1, 1):
        k = EP.cheek(3+s); w = EP.wheel(seed=5+s)
        if s < 0: place(k, rot=(0, 0, 0), scale=(-1, 1, 1)); place(w, scale=(-1, 1, 1))
        c += [place(k, (s*.335, -.04, 0)), place(w, (s*.475, -.17, .545))]
    c += [lathe([(.045, -.45), (.045, .45)], (0, -.17, .545), "iron", 8, (0, 90, 0), 0, "metal"), beam((-.3, .20, .28), (.3, .20, .28), .10, .10, EP.OAKD, cuts=1, rings=False, seed=1), beam((-.3, -.62, .29), (.3, -.62, .29), .10, .12, EP.OAKD, cuts=1, rings=False, seed=2)]
    car = join(c, "Carriage"); parent(car, head)
    # ---- barrel of staves with riveted hoops, the blue collar behind the mane, the gold star on the breech
    B = [EP.staves(.335, .29, .26, .74, 12, 4), hoop(.312, .52, .065, 16, 10, "687084", d=.026, seed=4), hoop(.298, .645, .05, 16, 10, "687084", d=.026, seed=5)]
    B = [EP.lay_y(o, zc-.02) for o in B]+EP.collar(zc-.02)+EP.breech(zc-.02)
    B += [lathe([(.05, 0), (.045, .03), (.03, .035), (.028, .05)], (0, -.60, zc+.285), "iron", 8, bevel=0, kind="metal"), ball(.1, (0, -.60, zc+.262), EP.SOOT, (1.1, 1.3, .28), 1), tube([(0, -.60, zc+.30), (.01, -.605, zc+.37), (.0, -.645, zc+.43), (-.03, -.685, zc+.45)], [.018, .016, .015, .014], lambda p, n: col(ROPE[int(p.z*60) % 2]), 6)]
    # ---- the head, thrown back; the jaw hangs open under it
    U, UG = EP.bear_top(); J = EP.bear_jaw(); hinge = V((0, .02, .62)); rx = lambda deg, at: Matrix.Translation(at) @ Matrix.Rotation(math.radians(deg), 4, "X") @ Matrix.Translation(-V(at))
    for o in U+UG: o.data.transform(rx(17, hinge))
    for o in J: o.data.transform(rx(-9, hinge))
    fuse_at = V((-.03, -.69, zc+.45)); F = [EP.flame((0, .10, .70), (0, .7, .5), .19, .50, .10, "glow_ember", 7, 1), EP.flame((0, .16, .70), (0, .8, .5), .145, .40, .12, "glow_fire", 6, 2), EP.flame((-.10, .16, .68), (-.18, .8, .42), .085, .32, .2, "glow_fire", 6, 3), EP.flame((.10, .16, .68), (.2, .8, .42), .085, .34, .2, "glow_fire", 6, 4), EP.flame((0, .22, .71), (0, .8, .46), .085, .27, .1, "glow_eye", 6, 5)]; W = [EP.flame(fuse_at, (-.1, -.2, 1), .062, .22, .2, "glow_fire", 6, 6), EP.flame(fuse_at+V((0, -.01, .01)), (-.1, -.2, 1), .036, .12, .2, "glow_eye", 5, 7)]
    # ---- level 2: a gold brow plate and a tall blue crest, a half sun of blades on the collar, gilded wheels and hoops
    L = EP.helm(hinge, rx, zc); K = EP.gilding()
    tilt = rx(15, V((0, -.1, .62))); gun = join(B+U+UG, "Gun"); jaw = join(J, "Jaw"); fire = join(F, "Fire"); wick = join(W, "Wick"); lvg = join(L, "Lv2Helm"); lvc = join(K, "Lv2Wheels")
    for o in (gun, jaw, fire, wick, lvg): o.data.transform(tilt)
    at = V((0, -.1, .55)); lv = empty("Lv2", (0, 0, .18), head); pivot(gun, at); parent(gun, head); pivot(lvg, at); parent(lvg, lv); parent(lvc, lv); h = tilt @ hinge
    pivot(jaw, h); parent(jaw, gun); pivot(fire, tilt @ V((0, .08, .68))); parent(fire, gun); pivot(wick, tilt @ fuse_at); parent(wick, gun); parent(empty("Muzzle", tilt @ V((0, .74, .73))), gun)
    kick = {"loc": [(0, (0,0,0)), (.05, (0,-.2,.05)), (.12, (0,-.17,.02)), (.4, (0,.03,0)), (.55, (0,0,0)), (.7, (0,0,0))], "rot": [(0, (0,0,0)), (.05, (11,0,0)), (.18, (4,0,0)), (.4, (-2,0,0)), (.55, (0,0,0)), (.7, (0,0,0))]}; back = {"loc": [(0, (0,0,0)), (.07, (0,-.06,0)), (.4, (0,.01,0)), (.7, (0,0,0))]}
    T = 3.0; clip("idle", T, {jaw: {"rot": [(0, (0,0,0)), (.8, (5,0,0)), (1.5, (-3,0,0)), (2.3, (2,0,0)), (T, (0,0,0))]}, fire: {"scale": [(T*k/12, (1+.07*math.sin(k*2.1), 1+.10*math.sin(k*1.57+.6), 1+.09*math.sin(k*2.62))) if 0 < k < 12 else (T*k/12, (1, 1.05, 1)) for k in range(13)]}, wick: {"scale": [(T*k/12, (1, 1, 1+.28*math.sin(math.pi*k/2))) for k in range(13)], "rot": [(T*k/12, (10*math.sin(math.pi*k/3), 9*math.cos(math.pi*k/3), 0)) for k in range(13)]}}, loop=True)
    clip("fire", .7, {gun: kick, lvg: kick, car: back, lvc: back, jaw: {"rot": [(0, (0,0,0)), (.05, (-13,0,0)), (.2, (-6,0,0)), (.3, (25,0,0)), (.38, (21,0,0)), (.52, (-4,0,0)), (.7, (0,0,0))]}, fire: {"scale": [(0, 1), (.05, (1.3,1.7,1.4)), (.14, (1.1,1.2,1.1)), (.28, .5), (.45, .6), (.7, (1, 1.05, 1))]}})
    EP.gild(); finish("cannon", [("", 0, 50, None, 0), ("_f34", 60, 24, None, 0), ("_front", 300, 35, None, 0), ("_f1", 60, 24, "fire", .06), ("_f2", 60, 24, "fire", .3), ("_back", 180, 45, None, 0)], yaw=26, pitch=38, turn=-120)
    if "--noshots" not in sys.argv: hide(["Lv2"]); head.rotation_euler.z = math.radians(-120); EP.key(1.5); pic("cannon", 26, 38, .97); head.rotation_euler.z = 0; EP.polish(os.path.join(ASSETS, "icons", "icon_cannon.png"), 1.12, 1.14, ((lambda r, g, b: (r > .95) & (g > .55) & (b < .5), "ff8a2a", 9, 1.3),))
# ================================================================ SPIRE
def spire():
    """One slim white needle under a steep blue cap; a cut star stone floats in a golden star crown above it. Runes and stones glow."""
    M = dict(c="f7f2e8", low="marble_shade"); zc = 3.06; hx = lambda r, a, z=0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z)); q6 = math.cos(math.pi/6)
    # Layout of both levels: door 270, windows 210 330 90, piers of level 2 on the corners, banners on the faces above the openings, ivy at 350
    rz = lambda z: .335-.13*(z-.17)/1.11          # two walls with a gap: no stone reaches the blue rune band
    b = [round_wall(.335, rz(.765), .17, .765, 4, 6, 12, .10, holes=[(248, 292, .60)], **M), round_wall(rz(.885), .205, .885, 1.28, 3, 6, 15, **M), lathe([(rz(.75)-.004, .75), (rz(.90)-.004, .90)], color=joint("f7f2e8"), sides=12, bevel=0), EP.foot(9, (14, 66, 118, 173, 231, 311), (197, 34), (312, 222), ((207, .72, 100, .16),))]; sk = Skin(b)
    b += [at_ang(door(.2, .43, seed=4, fan=True), .372, 270, .18), EP.rune_band(.296, .757, .135, 9, .281, "gold", 2)]
    for a in (210, 330, 90): b.append(against(window(.115, .27, seed=a), sk.at(a, .40), -.006))
    for a, z in ((270, .96), (150, .96), (30, .96)): b.append(against(window(.07, .19, seed=a+1, bars=False, sill=False, t=.022), sk.at(a, z), -.006))
    for a, z, l, d in ((236, .70, .24, (.1, 0, -1)), (128, 1.15, .3, (0, 0, -1)), (20, .68, .28, (.1, .1, -1))): b.append(crack(sk, sk.at(a, z), d, l, .013, a))
    b += [ivy(sk, [(352, .215), (356, .42), (348, .62), (336, .70)], 34, .05, .05, 4), fern(hx(.47, 346, .18), .11, 6, .09, seed=5)]
    # ---- the lamp room: two carved cornices, six tall lit windows between marble posts
    b += [ring_stones(.20, 1.225, .06, 10, .075, seed=3), ring_stones(.22, 1.285, .075, 12, .145, seed=4), hoop(.362, 1.29, .03, 24, 0, "gold", d=.012, seed=5), lathe([(.25, 1.355), (.25, 1.80)], color=joint("f7f2e8"), sides=6, bevel=0)]
    for k in range(6):
        b.append(at_ang(window(.15, .34, "gold", bars=True, sill=False, seed=k), .25*q6+.006, 60*k+30, 1.385)); b.append(at_ang(hewn(.075, .075, .42, (0, 0, 0), "f7f2e8", ch=.012, rough=.05, seed=k+3), .265, 60*k, 1.355)); b.append(at_ang(hewn(.10, .10, .035, (0, 0, 0), "f3ede1", ch=.01, rough=.03, seed=k+13), .267, 60*k, 1.735))
    # ---- the cap: steep, flared, every tile its own; the star crown on its tip
    b += [tiled_roof(.425, 1.765, .985, 6, 9, .13, 1.6, top=.045, seed=14, rw=.036, chip=.14, slip=.07)]+EP.star_crown(zc)
    base = strip_down(join(b, "Base"), -.8); head = empty("Head", (0, 0, zc))
    cr = EP.cut_crystal(.195, .50, .32, 6, 3); cr.name = "Crystal"; pivot(cr, (0, 0, 0)); cr.location = (0, 0, zc); parent(cr, head)
    r1 = EP.star_ring(.40, .30, 8, .05, .03); r1.name = "Ring1"; r1.location = (0, 0, zc+.02); parent(r1, head); S = []
    for k in range(3): a = math.radians(120*k+20); o = EP.cut_crystal(.05, .15, .10, 6, 5); place(o, (.50*math.cos(a), .50*math.sin(a), -.36), (0, 0, 120*k)); S.append(o)
    r2 = join(S, "Ring2"); r2.location = (0, 0, zc); parent(r2, head); parent(empty("Muzzle", (0, 0, zc)), head)
    # ---- level 2: leaping buttresses with gold caps, banners, a gold crown on the eave, an outer halo with stones and three great floating crystals in gold rings
    L = [at_ang(EP.flying(k, 20+k*7), 0, 60*k, 0) for k in range(6)]
    for k in range(6): L.append(at_ang(crest(.43, .045, .12, 3), .425*q6+.012, 60*k+30, 1.745)); L.append(at_ang(cloth(.19, .27, seed=k+3, point=.08), .355, 60*k+30, 1.32)) if k != 4 else None
    lv = join(L, "Lv2"); parent(lv, base); G = []
    for k in range(3): a = 120*k+90; o = join([EP.cut_crystal(.105, .32, .21, 6, 11), torus(.135, .015, (0, 0, 0), "gold", (14, 0, 0), 14, 5)], "g"); place(o, hx(.66, a), (0, 0, 120*k)); G.append(o)
    big = join(G, "Lv2Stones"); big.location = (0, 0, 1.55); parent(big, lv); r3 = join(EP.halo(), "Lv2Ring"); r3.location = (0, 0, zc+.02); parent(r3, lv)
    # one round of the idle clip turns each ring by one step of its own symmetry, so it loops without a jump and stays slow
    T = 4.0; w8 = [k/8 for k in range(9)]; sway = lambda step, dg=14, ph=0.0: [(T*k, (dg*math.cos(2*math.pi*k+ph), dg*math.sin(2*math.pi*k+ph), step*k)) for k in w8]; bob = lambda h, ph=0: [(T*k, (0, 0, h*math.sin(2*math.pi*k+ph))) for k in w8]
    clip("idle", T, {cr: {"rot": sway(120, 0), "loc": bob(.045)}, r1: {"rot": sway(-90)}, r2: {"rot": sway(120, 0), "loc": bob(.05, 1)}, big: {"rot": sway(-120, 0), "loc": bob(.06, 2)}, r3: {"rot": sway(90)}}, loop=True)
    clip("fire", .5, {cr: {"rot": [(0, (0,0,0)), (.5, (0,0,360))], "scale": [(0, 1), (.07, (1.6,1.6,1.75)), (.2, (.86,.86,.9)), (.34, 1.06), (.5, 1)]}, r1: {"rot": [(0, (14,0,0)), (.12, (56,0,160)), (.3, (0,0,300)), (.5, (14,0,360))], "scale": [(0, 1), (.09, 1.4), (.5, 1)]}, r2: {"rot": [(0, (0,0,0)), (.12, (0,0,-140)), (.3, (0,0,-290)), (.5, (0,0,-360))], "scale": [(0, 1), (.09, 1.25), (.5, 1)]}, big: {"rot": [(0, (0,0,0)), (.3, (0,0,-90)), (.5, (0,0,-120))], "loc": [(0, (0,0,0)), (.1, (0,0,.10)), (.5, (0,0,.055))], "scale": [(0, 1), (.1, (1.12,1.12,1.25)), (.5, 1)]}, r3: {"rot": [(0, (14,0,0)), (.12, (-20,0,-140)), (.3, (22,0,-300)), (.5, (14,0,-360))], "scale": [(0, 1), (.09, 1.22), (.5, 1)]}})
    for o in (cr, r1, r2, big, r3):      # steady turning, no slowing at the keys
        for tr in o.animation_data.nla_tracks:
            if tr.name == "idle": linear(tr.strips[0].action, "rotation_euler")
    EP.gild(); finish("spire", [("", 0, 50, "idle", 0), ("_low", 25, 22, "idle", 1), ("_f1", 0, 50, "fire", .08), ("_side", 110, 35, None, 0), ("_back", 180, 45, None, 0)], yaw=24, pitch=20)
    if "--noshots" not in sys.argv:          # a needle is too thin for a square icon: the icon shows its glowing top alone
        reset(); RND.seed(7); join(EP.spire_bust(), "Bust"); shade_scene(ao=.35, ground=False); EP.key(); pic("spire", 24, 22, .97); EP.polish(os.path.join(ASSETS, "icons", "icon_spire.png"), 1.10, 1.18, ((lambda r, g, b: (b > .9) & (g > .7) & (r < .75), "3fa9ff", 13, 2.2), (lambda r, g, b: (r > .95) & (g > .8) & (b < .7), "ffb84d", 7, .8)))
def linear(act, path):
    fcs = []
    try: fcs = list(act.fcurves)
    except Exception: pass
    if not fcs:
        for la in act.layers:
            for st in la.strips:
                for bag in st.channelbags: fcs += list(bag.fcurves)
    for f in fcs:
        if f.data_path == path:
            for k in f.keyframe_points: k.interpolation = "LINEAR"
# ================================================================ FROST
def frost():
    """A heart of winter bound in a marble basin: one great cut crystal in a burst of smaller ones, lit from within at the root, rime creeping down the steps. Level 2: a spire of ice twice as high in gold claws, a gold ring round it."""
    from statues_parts import cprism2, cut, drift, icicles, old_course, rime, splinter, sweep, NP, HALO, CORE
    hx = lambda r, a, z=0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z)); lean = lambda an, l: V((math.cos(math.radians(an))*l, math.sin(math.radians(an))*l, 1)); CO = dict(c="d9d6d8", low="9fa2b4")
    foot = [old_course(seed=8, c="d9d6d8", lost=(9,), sunk={8: (.020, .012, .10), 10: (.026, .010, -.10), 1: (.024, .012, .07), 5: (.016, .010, -.06)}), plinth(((.70, .11),), seed=8, z=.06, c="d9d6d8", cracks=((235, .64, 40, .10),)), place(hewn(.12, .09, .07, c="d9d6d8", seed=3, rough=.12), (.05, -.665, -.012), (5, -7, 15))]
    wall = round_wall(.585, .565, .16, .36, 1, 9, 4, 0, depth=.045, bevel=.02, chip=.5, **CO); top = ring_stones(.52, .340, .075, 11, .115, "ebe6e2", 5); b = foot+[wall, top]; sk = Skin(b)
    b.append(sweep([hx(.612, 15*k, .418) for k in range(24)], [(.024, -.024), (.028, .004), (.014, .024), (-.020, .024), (-.028, -.006)], "e7ae35"))          # the gold rim of the basin
    b += [drift(.575, .10, .40, 3), crack(sk, sk.at(292, .33), (-.4, 0, -1), .15, .012, 2, False)]; sk = Skin(b)
    for a, hs in ((276, (.12, .25, .15)), (244, (.19, .10)), (306, (.17, .26, .12)), (2, (.13, .21)), (40, (.22, .11, .07)), (96, (.10, .24, .15)), (146, (.13, .20)), (186, (.23, .11))):          # snow lapping over the rim, icicles under it
        b += [icicles((hx(.652, a, .375), hx(1, a)), hs, .072, a), moss(sk, sk.at(a, .418), .105*len(hs)+.05, .085, a, 3, "eef5fd", "ffffff", "b9d3ee", .022)]
    b += [rime(216, 46, .57, 3)(sk), rime(330, 54, .57, 7)(sk)]; g = (MB(), MB())          # the cold spills over the steps on two sides, small crystals stand in it
    for an, r, h, l in ((206, .70, .17, .5), (221, .725, .11, .8), (229, .66, .20, .3), (318, .715, .12, .7), (328, .67, .22, .35), (341, .72, .15, .6)): b.append(cut(h*.24, h, hx(r, an, .0 if r > .69 else .10), lean(an, l), 5, .42, round(an), e=.010, tone_=1.05))
    base = strip_down(join(b, "Base"), -.8); head = empty("Head", (0, 0, .2))
    # ---- the ice: root light first, then the crystals round it
    C = [cut(.31, 1.48, (0, 0, .34), (.05, .07, 1), 6, .34, 3, e=.030, glow=g, light={0: (.74, .95), 1: (.66, .74), 2: (.70, .88), 3: (.74, .95), 4: (.66, .78), 5: (.72, .90)}, split=(0, 3), star_=.42)]
    for k, (an, r, h, l, sd) in enumerate(((262, .170, .86, .42, 6), (318, .180, 1.08, .34, 6), (12, .160, .84, .52, 6), (62, .180, 1.10, .36, 6), (128, .170, .92, .46, 6), (196, .190, 1.14, .34, 6))):
        A = [math.degrees(2*NP*(i+.5)/6+11+k) for i in range(6)]; face_ = sorted(range(6), key=lambda i: math.cos(math.radians(A[i]-an)))[-3:]; C.append(cut(r, h, hx(.27, an, .34), lean(an, l), sd, .36, 11+k, e=.021, glow=g, light={i: (.58, .84 if q == 2 else .58) for q, i in enumerate(face_)}))
    for k, (an, r, h, l) in enumerate(((290, .085, .44, .85), (345, .095, .48, .95), (38, .08, .42, .8), (96, .095, .48, .8), (160, .085, .44, .95), (228, .095, .50, .8))): C.append(cut(r, h, hx(.40, an, .37), lean(an, l), 5, .42, 31+k, e=.009, tone_=1.06))
    for m, lift, R_ in ((0, .008, (.10, .30, .50)), (1, .016, (.10, .24, .39))):          # a pool of light between the roots, on the snow
        rg = [[hx(r*(1 if q < 2 else (1.08, .80, .98, .74)[k % 4]), 20*k) for k in range(18)] for q, r in enumerate(R_)]; rg = [[p+UP*(sk.on(p.x, p.y)[0].z+lift) for p in r] for r in rg]
        for a, b_ in zip(rg, rg[1:]):
            for k in range(18): g[m].face((a[k], a[(k+1) % 18], b_[(k+1) % 18], b_[k]), "ice", UP)
    ice = join(C+[g[0].obj(HALO), g[1].obj(CORE)], "Ice"); pivot(ice, (0, 0, .34)); parent(ice, head)
    S = []
    for k in range(5): a = 72*k+20; p = tuple(hx(.70, a, 1.02+.13*math.sin(k*2.4))); r = .056+.012*(k % 2); S.append(place(lathe([(0, -.13), (r, 0), (0, .19)], color="ice", sides=5, bevel=0, kind=CORE), p, (10, 8, 0)) if k % 2 else splinter(r, .20, .14, p, k))
    sh = join(S, "Shards"); pivot(sh, (0, 0, 1.0)); parent(sh, head); parent(empty("Muzzle", (0, 0, 1.2)), head)
    # ---- level 2: gold claws on marble piers, a spire of ice, a turning gold ring
    L = []
    for k in range(6):
        a = 60*k; q = [hx(.66, a, .30), hx(.69, a, .50), hx(.655, a, .70), hx(.56, a, .86), hx(.47, a, .93)]; L += [at_ang(hewn(.155, .20, .20, (0, 0, .16), "ebe6e2", ch=.016, rough=.04, seed=k), .665, a, 0), at_ang(hewn(.17, .215, .05, (0, 0, .35), "e2a62c", ch=.014, rough=.02, seed=k, kind="metal"), .665, a, 0), tube(q, [.052, .056, .050, .036, .0], "e2a62c", 6, "metal"), at_ang(place(star(.07, .03, .03), (0, .055, .50)), .69, a, 0)]
    lv = join(L, "Lv2"); parent(lv, base); g = (MB(), MB()); D = [cut(.38, 2.28, (0, 0, .34), (.05, .07, 1), 6, .30, 3, e=.036, glow=g, light={0: (.72, .84), 1: (.64, .66), 2: (.66, .78), 3: (.72, .86), 4: (.62, .68), 5: (.68, .80)}, split=(0, 3), star_=.42)]
    for k, an in enumerate((290, 350, 40, 98, 160, 226)): A = [math.degrees(2*NP*(i+.5)/6+51+k) for i in range(6)]; D.append(cut(.155, 1.42-.16*(k % 2), hx(.32, an, .34), lean(an, .30), 6, .34, 51+k, e=.020, glow=g, light={max(range(6), key=lambda i: math.cos(math.radians(A[i]-an))): (.42, .80)}))
    i2 = join(D+[g[0].obj(HALO), g[1].obj(CORE)], "Ice2"); pivot(i2, (0, 0, .34)); parent(i2, lv)
    zr = 1.78; c = V((.05*1.44, .07*1.44, zr)); H = [torus(.56, .032, color="f4c04a", seg=24, sides=6), torus(.56, .012, (0, 0, .036), "ffe08a", seg=24, sides=4)]
    for k in range(6): a = 60*k; H += [at_ang(cprism2([(-.055, 0), (.055, 0), (.03, .07), (0, .24), (-.03, .07)], .034, "e7b13a", .008, kind="metal"), .56, a, .01), at_ang(gem(.042, .13, sides=4, kind=CORE), .575, a+30, 0)]
    ha = place(join(H, "Halo"), tuple(c), (6, -4, 0)); pivot(ha, tuple(c)); parent(ha, lv)
    T = 8.0; bob = lambda u: [(T*k/8, (0, 0, u*math.sin(2*math.pi*k/8))) for k in range(9)]; clip("idle", T, {sh: {"rot": [(0, (0,0,0)), (T/2, (0,0,180)), (T, (0,0,360))], "loc": bob(.06)}, ha: {"rot": [(0, (0,0,0)), (T/2, (0,0,-180)), (T, (0,0,-360))], "loc": bob(-.05)}}, loop=True)
    puls = {"scale": [(0, 1), (.08, (.94,.94,.90)), (.18, (1.11,1.11,1.12)), (.36, (.98,.98,.98)), (.6, 1)]}
    clip("fire", .6, {ice: puls, i2: {"scale": [(0, 1), (.08, (.95,.95,.92)), (.18, (1.09,1.09,1.09)), (.36, (.985,.985,.985)), (.6, 1)]}, sh: {"scale": [(0, 1), (.08, (.72,.72,1)), (.2, (1.5,1.5,1.15)), (.6, 1)], "rot": [(0, (0,0,0)), (.6, (0,0,360))]}, ha: {"scale": [(0, 1), (.08, .84), (.2, 1.32), (.6, 1)], "rot": [(0, (0,0,0)), (.6, (0,0,-120))]}})
    for o in (sh, ha):
        for tr in o.animation_data.nla_tracks:
            if tr.name == "idle": linear(tr.strips[0].action, "rotation_euler")
    finish("frost", [("", 25, 38, None, 0), ("_game", 0, 50, None, 0), ("_f1", 25, 38, "fire", .18), ("_low", 60, 14, None, 0)], yaw=25, pitch=22)
    if "--noshots" in sys.argv: return
    # the icon is its own small build: one great crystal and four beside it, white tips, burning roots, a warm basin with a broad gold rim
    reset(); g = (MB(), MB()); CO = dict(c="f0e2d0", low="c9a98c"); b = [slab(6, [(.86, 0), (.86, .08), (.80, .12)], "e6d6c4", .02), round_wall(.70, .68, .10, .34, 1, 8, 4, 0, depth=.06, bevel=.03, chip=0, **CO), ring_stones(.60, .33, .09, 9, .15, "f6ecde", 5), sweep([hx(.72, 15*k, .43) for k in range(24)], [(.05, -.05), (.06, .01), (.03, .05), (-.05, .05), (-.06, -.01)], "ffc233"), drift(.66, .10, .40, 3)]
    b.append(cut(.40, 1.78, (0, 0, .34), (.02, -.02, 1), 6, .36, 3, e=.050, glow=g, light={i: (.50, .80) for i in range(6)}, tone_=1.08))
    for k, (an, r, h, l) in enumerate(((190, .23, 1.10, .50), (-8, .23, 1.18, .50), (240, .19, .74, .62), (302, .20, .80, .60))): b.append(cut(r, h, hx(.36, an+25, .36), lean(an+25, l), 6, .40, 11+k, e=.038, glow=g, light={i: (.50, .72) for i in range(6)}, tone_=1.10))
    for m, z, R_ in ((0, .52, .56), (1, .55, .44)): g[m].face([hx(R_*(1, .8, .95, .75)[k % 4], 22.5*k, z) for k in range(16)], "ice", UP)
    b += [g[0].obj(HALO), g[1].obj(CORE)]; shade_scene(ao=.25); la = bpy.data.objects.new("_key", bpy.data.lights.new("_key", "SUN")); la.data.energy = 1.6; la.data.color = (1, .95, .86); la.rotation_euler = (math.radians(50), 0, math.radians(-10)); bpy.context.scene.collection.objects.link(la); pic("frost", 25, 24, .97)
# ================================================================ PROJECTILES
def proj_arrow():
    P = [place(o, (0, -.24, 0)) for o in arrow_parts(.42, 1.12)]; join(P, "Arrow"); shade_scene(ao=.3, ground=False); look("proj_arrow", [("", 230, 40, None, 0)], (300,300)); export("towers", "proj_arrow")
def proj_ball():
    """A shot from the bear: a lump of burning rock, fire wrapped round its front and torn back into a long tail."""
    P = [EP.magma(.165), ball(.140, color="gold", detail=2, kind="glow_fire"), EP.shroud(.172)]; place(P[0], scale=(1, 1.14, .96)); place(P[1], scale=(1, 1.12, .96)); place(P[2], scale=(1, 1.14, .96))
    P += [EP.flame((0, -.05, 0), (0, -1, 0), .165, .62, .05, "glow_ember", 8, 1), EP.flame((0, -.10, .03), (0, -1, .06), .115, .46, .03, "glow_fire", 7, 2), EP.flame((0, -.13, .05), (0, -1, .05), .066, .30, .02, "glow_eye", 6, 3)]
    for x, z, l, r_, k in ((.12, .05, .36, .055, "glow_fire"), (-.12, .04, .42, .058, "glow_ember"), (.06, -.10, .34, .05, "glow_ember"), (-.05, .13, .36, .052, "glow_fire")): P.append(EP.flame((x, -.07, z), (x*1.1, -1, z*1.1), r_, l, .14, k, 5, int(x*100)+9))
    o = join(P, "Ball"); place(o, scale=1.08); shade_scene(ao=.25, ground=False); look("proj_ball", [("", 230, 40, None, 0), ("_side", 90, 30, None, 0), ("_front", 200, 20, None, 0)], (300,300)); export("towers", "proj_ball")
def proj_star():
    """The Starfall ability: a gold and blue star with a burning heart; three ribbons of light and a few sparks trail above it as it drops."""
    P = []
    for t in ((0, 0, 0), (0, 0, 90), (90, 0, 45)): P += [place(o, rot=t) for o in EP.lit_star(.50, 1.7)]
    P.append(ball(.13, color="ice", detail=1, kind="glow_frost"))
    for k in range(3): a = math.radians(120*k+30); d = V((math.cos(a), math.sin(a), 0)); P.append(EP.flame(d*.16+UP*.10, d*.10+UP, .065, .95+.14*k, .10, "glow_magic", 6, 3+k))
    P.append(EP.flame((0, 0, .15), UP, .10, .75, .03, "glow_frost", 6, 2))
    for k in range(4): a = math.radians(90*k+15); P.append(gem(.035, .12, (.27*math.cos(a), .27*math.sin(a), .38+.14*k), 4, "glow_frost"))
    join(P, "Star"); shade_scene(ao=.3, ground=False); look("proj_star", [("", 200, 20, None, 0)], (300,300)); export("towers", "proj_star")
# ================================================================ BARRIER
def barrier():
    """Five blades of light rise from a curved kerb of marble with a band of runes; the marshal's star burns in the middle one."""
    C = V((0, -.56, 0)); hx = lambda r, a, z=0: C+V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z)); b = []; RR = .97; A0, A1 = 34, 146; g, bl = MB(), MB()
    for i in range(9): a = A0+(A1-A0)*(i+.5)/9; b.append(place(hewn(.205, .30, .13, c="f3ede1", ch=.018, rough=.05, seed=i+1), hx(RR, a, 0), (0, 0, a-90)))
    for i in range(8): a = A0+(A1-A0)*(i+.5)/8; b.append(place(hewn(.225, .215, .055, c="f7f2e8", ch=.014, rough=.04, seed=i+31), hx(RR, a, .245), (0, 0, a-90)))
    N = 16
    for i in range(N):          # the rune band between the two courses, on both faces
        a, q = A0+(A1-A0)*i/N, A0+(A1-A0)*(i+1)/N
        for d, s in ((.095, 1), (-.095, -1)): bl.face((hx(RR+d, a, .12), hx(RR+d, q, .12), hx(RR+d, q, .25), hx(RR+d, a, .25)), [mul("royal", .7), mul("royal", .7), mul("royal", 1.1), mul("royal", 1.1)], (hx(1, (a+q)/2)-C)*s)
        if i % 2 == 0:
            for d, s in ((.099, 1), (-.099, -1)): m = (a+q)/2; EP.rune(g, lambda x, y, o=0, m=m+(A1-A0)/N/2, d=d, s=s: hx(RR+d+o*s, m-s*math.degrees(x/RR), .185+y), i//2, .085, .017)
    b += [bl.obj(), g.obj("glow_magic")]; L = []
    for i, h in enumerate((.86, 1.06, 1.30, 1.06, .86)):
        a = A0+7+(A1-A0-14)*(i+.5)/5; L += [place(o, hx(RR, a, .29), (0, 0, a-90)) for o in EP.light_pane(.335, h, .60, i+1)]
        if i < 4:               # gold clasps hold the blades at their feet
            m = A0+7+(A1-A0-14)*(i+1)/5; b.append(place(EP.clasp(), hx(RR, m, .285), (0, 0, m-90)))
    for a, sd in ((A0+1.5, 3), (A1-1.5, 4)):      # end posts
        p = hx(RR, a); b += [place(hewn(.20, .23, .36, c="f7f2e8", ch=.018, rough=.04, seed=sd), p+UP*.12, (0, 0, a-90)), place(hewn(.17, .20, .28, c="f3ede1", ch=.016, rough=.04, seed=sd+2), p+UP*.47, (0, 0, a-90)), place(hewn(.215, .24, .05, c="gold", ch=.014, rough=.02, seed=sd, kind="metal"), p+UP*.745, (0, 0, a-90)), place(cone(.115, .11, (0, 0, 0), "gold", 4, bevel=0, kind="metal", spin=.5), p+UP*.79, (0, 0, a-90))]
        o = EP.cut_crystal(.055, .18, .10, 6, 5); b.append(place(o, p+UP*1.02))
    b += [place(o, hx(RR+y, 90, .92)) for y in (.062, -.062) for o in EP.lit_star(.37)]
    join(b+L, "Barrier"); EP.gild(); shade_scene(ao=.45); look("barrier", [("", 205, 32, None, 0), ("_game", 30, 50, None, 0)]); pic("barrier", 200, 16); export("towers", "barrier")
def icon_star():
    P = [star(1.0, .24, .2, 4, "eeb02c", "ffe08a", "vc", R2=.80), place(star(.60, .2, .19, 4, "c98a1e", "f2bd45", "vc"), rot=(0, 45, 0)), star(.70, .19, .28, 4, "royal", "sky", "vc", R2=.56), place(star(.36, .12, .27, 4, "royal_dark", "royal", "vc"), rot=(0, 45, 0)), star(.40, .11, .35, 4, "ice", kind="glow_magic", R2=.32), star(.2, .07, .39, 4, "snow", kind="glow_frost")]
    join(P, "Star"); pic("star", 180, 0, .96)
# ================================================================ CASTLE
def castle():
    from castle_parts import build          # its walls, gate, keep and roofs live in art/castle_parts.py
    build()
ALL = dict(archer=archer, knight=knight, cannon=cannon, spire=spire, frost=frost, proj_arrow=proj_arrow, proj_ball=proj_ball, proj_star=proj_star, barrier=barrier, star=icon_star, castle=castle)
only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(ALL))
for n in only: RND.seed(7); reset(); ALL[n]()
