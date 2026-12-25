"""Two towers of the Ravenfolk: Nine Black Bells and Raven Parliament. Crooked dark wood, worn slate, tarnished silver, pale blue flames, violet cloaks.
    python art/build.py sw7.py [--only=nine_black_bells,raven_parliament]              the towers
    python art/build.py trim_a.py --only=nine_black_bells,raven_parliament --check     their six upgrade parts (bells_trim and parliament_trim below)
    python art/build.py look.py --out=x "--put=nine_black_bells@0,0+3^aba" --anim=fire --times=0,.4,.8
Both are the same on all three sides: one side is made and turned by 120 degrees twice."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
import footing, shapes
from footing import TOP, shade_big, offset, clip_to
OAK, OAKD, OAKL = "6f5344", "4b3834", "9c7a5f"          # crooked dark wood
SLATE = ("626a86", "707896", "555c77", "7d86a2"); STONE = "8b8ea2"
SILVER, SILVERL, TARN = "b4bccb", "dde3ec", "7e8696"
BLACK, FEATH, BEAK = "272938", "3a3d52", "8d93a3"
CLOAK, CLOAKL = "523d78", "7a5fa8"
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
lit = lambda c, a=1.25, b=.85: (lambda p, n: mul(c, a if n.z > .3 else b if n.z < -.3 else 1.0))
rotz = lambda a: Matrix.Rotation(math.radians(a), 4, "Z")
def put(L, at=(0, 0, 0), rot=(0, 0, 0), k=1.0): return [place(o, at, rot, k) for o in L if o]
def thrice(make, angles):
    """The same pieces on each of the three sides: make(i) builds them on the side that looks north."""
    out = []
    for i, a in enumerate(angles):
        for o in make(i): o.data.transform(rotz(a)); out.append(o)
    return out
def node(name, mesh, par, at, a=0.0):
    """A moving part of a side turned by a: its mesh is made in the frame of the side that looks north, its joint lies at `at` there; it turns about that side's own axes."""
    if a not in SIDES: e = empty("Side%d" % (len(SIDES)+1)); e.rotation_euler.z = math.radians(a); e.parent = BASE[0]; SIDES[a] = e
    o = join(mesh, name) if mesh else empty(name)
    if mesh: o.data.transform(Matrix.Translation(-V(at)))
    q = par or SIDES[a]; o.parent = q; o.location = V(at)-V(q.get("at", (0, 0, 0)) if par else (0, 0, 0)); o["at"] = list(at); return o
SIDES, BASE = {}, [None]
# ================================================================ wood, slate, silver
def timber(p, q, w=.2, h=None, c=OAK, up=UP, seed=1, bow=.0, cuts=3):
    """A squared, hand-hewn beam: a little crooked, its edges knocked off here and there. 8 sides' worth of light on 4."""
    R = random.Random(seed); h = h or w; p, q = V(p), V(q); z = (q-p).normalized(); up = V(up); x = z.cross(up if abs(z.dot(up)) < .98 else V((0, 1, 0))).normalized(); y = x.cross(z); y = y if y.dot(up) >= 0 else -y; mb = MB(); G = []
    for i in range(cuts+1):
        t = i/cuts; m = p.lerp(q, t)+y*bow*math.sin(math.pi*t)+x*R.uniform(-.05, .05)*w*(0 < i < cuts); k = R.uniform(.93, 1.06); G.append([m+x*w/2*sx*k+y*h/2*sy*k for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for a, b in zip(G, G[1:]):
        for i in range(4): j = (i+1) % 4; n = (a[i]+a[j])/2-sum(a, V())/4; f = n.normalized().z; cc = mul(c, (1.45 if f > .5 else .62 if f < -.5 else 1.0)*R.uniform(.93, 1.07)); mb.face((a[i], a[j], b[j], b[i]), cc, n)
    for g, s in ((G[0], -1), (G[-1], 1)): mb.face(g, OAKL, z*s); mb.face([(v-sum(g, V())/4)*.55+sum(g, V())/4+z*s*.004 for v in g], mul(OAKL, .72), z*s)
    return mb.obj(name="timber")
def trunk(P, R, c=OAK, sides=8, seed=1):
    """A crooked trunk through points, bark in broad strips of light and dark."""
    r = random.Random(seed); k = [r.uniform(.82, 1.12) for _ in range(sides)]; P = [V(p) for p in P]
    return tube(P, R, lambda p, n: mul(c, k[int((math.degrees(math.atan2(n.y, n.x)) % 360)/360*sides) % sides]*(1.35 if n.z > .5 else 1)*(1.12 if n.x-n.y*0 < 0 else .95)), sides)
def slates(mb, a, b, up, rows=2, n=8, R=RND, c=SLATE, lip=.028, slip=.12, over=1.22, up2=None):
    """Worn slates on a slope: eave from a to b, `up` = from the eave to the ridge (up2 at the end b, where the ridge sags). 4 triangles each."""
    a, b, up = V(a), V(b), V(up); d = b-a; e = V(up2)-up if up2 else V(); at = lambda u, t: a+d*u+(up+e*u)*t; out = (d.cross(up)).normalized(); out = out if out.z > 0 else -out
    for i in range(rows):
        J = [0]+[(j+(.5 if i % 2 else 0)+R.uniform(-.13, .13))/n for j in range(1-(i % 2), n)]+[1]; J = [x for x in J if 0 <= x <= 1]
        for u, v in zip(J, J[1:]):
            s = R.uniform(-.25, .12)/rows if R.random() < slip+.3 else 0; t0, t1 = max(-.06, i/rows+s*.6), min(1, (i+over)/rows); g = .004/max(d.length, .01); w = R.uniform(-.10, .10)/rows; cc = mul(R.choice(c), R.uniform(.88, 1.14)); l = out*lip*R.uniform(.8, 1.35)
            A, B = at(u+g, t0+w)+l, at(v-g, t0-w)+l; C, D = at(v-g, t1)+out*.004, at(u+g, t1)+out*.004
            mb.face((A, B, C, D), [mul(cc, 1.2), mul(cc, 1.2), mul(cc, .92), mul(cc, .92)], out); mb.face((A-l*1.2, B-l*1.2, B, A), mul(cc, .55), -up)
def collar(p, d, r, h=.07, c=SILVER, sides=8): return aim(lathe([(r*.98, -h/2), (r+.022, -h/2+.01), (r+.022, h/2-.01), (r*.98, h/2)], color=lit(c, 1.25, .8), sides=sides, bevel=0, kind="metal"), p, d)
def chain(p, q, n=5, r=.030, c=TARN):
    """Flat links, turned in turn: 8 triangles each."""
    p, q = V(p), V(q); d = (q-p)/n; mb = MB(); z = d.normalized(); x = z.cross(V((0, 1, 0)) if abs(z.y) < .9 else V((1, 0, 0))).normalized(); y = z.cross(x)
    for i in range(n):
        m = p+d*(i+.5); s, o = (x, y) if i % 2 else (y, x); K = [m-d*.68, m+s*r, m+d*.68, m-s*r]
        for u in (1, -1): mb.face([k+o*.010*u for k in K], mul(c, 1.25 if i % 2 else .85), o*u)
        for e in (0, 1, 2, 3): pass
    return mb.obj("metal", "chain")
def lamp(s=1.0): return lantern(s, "frost", TARN)
def feather(mb, p, d, l, w, n, c, t=.012):
    """One long feather from p along d, flat side to n: a dark quill side and a lighter one, both faces."""
    p, d, n = V(p), V(d).normalized(), V(n).normalized(); s = d.cross(n).normalized(); K = [(0, .4), (.55, 1.0), (1, .22)]
    for u in (1, -1):
        o = n*t*u; L = [p+d*l*a+s*w/2*b for a, b in K]; M = [p+d*l*a-s*w/2*b for a, b in K]
        mb.face([x+o*.2 for x in L]+[p+d*l+o*.2, p+d*l*.5+o, p+o], mul(c, 1.25), n*u); mb.face([x+o*.2 for x in M]+[p+d*l+o*.2, p+d*l*.5+o, p+o], mul(c, .85), n*u)
def wing(at, side, L=.8, a0=80, a1=5, n=6, w=.17, c=SILVER, kind="metal", back=(0, -1, 0), arm=.32, dark=None):
    """A raised wing in the XZ plane: an arm from the shoulder up and out, feathers that fan from it. side = -1 left, 1 right."""
    mb = MB(); at = V(at); e = at+V((side*arm*.45, 0, arm*.9)); 
    for i in range(n):
        t = i/(n-1); a = math.radians(a0+(a1-a0)*t); p = e.lerp(at, t*.8)+V(back)*.012*i; feather(mb, p, (side*math.cos(a), 0, math.sin(a)), L*(1-.45*t**1.5), w*(1-.2*t), back, mul(c, 1.1-.07*(i % 3)) if not dark or i % 2 else dark)
    return [mb.obj(kind, "wing"), tube([at, at.lerp(e, .5)+V((side*.05, 0, 0)), e+V((0, 0, .03))], [w*.42, w*.40, w*.22], lit(mul(c, .92)), 5, kind)]
# ================================================================ ravens
def raven(h=.62, seed=1, cloak=CLOAK, hood=True, wings=True, lean=8, mouth=0.0, open_=0.0, trim=CLOAKL):
    """A small hooded raven who sits or stands, facing +Y, its feet at the origin: ragged cloak, black head, a long grey beak, one pale eye on each side. ~200 triangles."""
    R = random.Random(seed); mb = MB(); N = 8; k = h/.62; prof = [(.02, .205), (.26, .168), (.38, .115), (.43, .070)]; G = []
    for j, (z, r) in enumerate(prof): G.append([V((math.cos(2*math.pi*(i+.5)/N)*r*1.05, math.sin(2*math.pi*(i+.5)/N)*r*.92+z*math.tan(math.radians(lean)), z-(R.uniform(0, .07) if j == 0 else 0)+(.03 if j == 0 and i % 2 else 0)))*k for i in range(N)])
    for j in range(len(G)-1):
        for i in range(N): q = (i+1) % N; cc = mul(cloak, (1.25 if i % 2 else .92)*(.95, 1, 1.3)[j]); cc = mul(trim, 1.0 if i % 2 else .85) if j == 1 else cc; mb.face((G[j][i], G[j][q], G[j+1][q], G[j+1][i]), cc, (G[j][i]+G[j][q])*.5-V((0, 0, G[j][i].z)))
    L = [spare(mb.obj(name="cloak"))]; c = V((0, .43*math.tan(math.radians(lean))+.03, .50))*k
    L.append(ball(.115*k, c, lambda p, n: mul(FEATH, 1.35 if n.z > .3 else .9), (.92, 1.05, .95), 1))
    for s, dz, cc, m in ((1, 0, BEAK, 0), (-1, -.030, mul(BEAK, .75), mouth)):          # upper beak, lower beak
        q = MB(); a = c+V((0, .075, -.005+dz))*k; t = c+V((0, .335-(.05 if s < 0 else 0), -.075-m*.12+(0 if s > 0 else .012)))*k; r = .052*k
        K = [a+V((r, 0, 0)), a+V((0, .01, r*1.15 if s > 0 else r*.2)), a-V((r, 0, 0)), a-V((0, 0, r*.5))]; mid = a.lerp(t, .55)+V((0, 0, .035*k if s > 0 else -.005))
        for i in range(4): j = (i+1) % 4; o = (K[i]+K[j])/2-a; b0, b1 = K[i].lerp(mid, .55)+(K[i]-a)*.35, K[j].lerp(mid, .55)+(K[j]-a)*.35; f = 1.3 if o.z > .01 else .8; q.face((K[i], K[j], b1, b0), mul(cc, f), o); q.face((b0, b1, t), mul(cc, f*.9), o)
        L.append(q.obj(name="beak"))
    for s in (-1, 1): e = c+V((s*.088, .058, .030))*k; q = MB(); Q = [e+V((-s*.004, .025*math.cos(a), .025*math.sin(a)))*k for a in (0, math.pi/2, math.pi, math.pi*1.5)]; [q.face((Q[i], Q[(i+1) % 4], e+V((s*.014, 0, 0))*k), "f4f7ff", (Q[i]+Q[(i+1) % 4])/2-e+V((s*.03, 0, 0))) for i in range(4)]; L.append(q.obj("glow_white", "eye"))
    if hood:          # a pointed hood that falls back, open round the face
        q = MB(); M = 8; ring_ = lambda r, y, z, ry: [c+V((math.cos(math.pi*(-.12+1.24*i/M))*r, y, z+math.sin(math.pi*(-.12+1.24*i/M))*ry))*k for i in range(M+1)]; A, B = ring_(.128, .035, -.02, .150), ring_(.140, -.055, -.03, .155); T = c+V((0, -.20, .10))*k
        for i in range(M): o = (A[i]+A[i+1])/2-c; q.face((A[i], A[i+1], B[i+1], B[i]), mul(trim, 1.15 if o.z > 0 else .8), o); q.face((B[i], B[i+1], T), mul(cloak, 1.35 if i in (3, 4) else 1.0), o-V((0, .1, 0)))
        L.append(q.obj(name="hood"))
    else:
        q = MB()
        for i in range(4): feather(q, c+V((0, -.02-.03*i, .09-.02*i))*k, (R.uniform(-.2, .2), -.8, .75-.3*i), .13*k, .05*k, (1, 0, .1), FEATH)
        L.append(q.obj(name="crest"))
    if wings:          # folded, or half open when it shouts
        q = MB()
        for s in (-1, 1):
            for i in range(3 if open_ else 2): a = 82-open_*95-i*14*(1+open_); d = V((s*math.cos(math.radians(a)), -.25, -math.sin(math.radians(a)))); feather(q, V((s*.125, .03-.045*i, .36))*k, d, (.34-.03*i+.1*open_)*k, .145*k, (s*.9, .2+open_, .4*open_), mul(FEATH, 1.0+.15*i))
        L.append(q.obj(name="wings"))
    q = MB()
    for i in range(2): feather(q, V((-.035+.07*i, -.10, .12))*k, (-.12+.24*i, -1, -.45), .22*k, .11*k, (0, -.4, 1), FEATH)          # tail
    L.append(q.obj(name="tail")); return L
def sleeve(a, b, r=.055, c=CLOAKL):
    """An arm: a wide sleeve and a grey claw."""
    a, b = V(a), V(b); return [tube([a, a.lerp(b, .5), a.lerp(b, .86)], [r, r*1.05, r*1.35], lit(c, 1.2, .8), 6), ball(r*.72, b, BEAK, detail=1)]
# ================================================================ ground
def rim_(shape):
    """footing.rim, for shapes with a hole too: the outer outline alone."""
    C = shapes.centres(shape); key = lambda p: (round((p[0]-C[0][0])*2), round((p[1]-C[0][1])/.8660254)); has = {key(c) for c in C}; go = {}; pol = footing.pol
    for i, c in enumerate(C):
        for k in range(6):
            n = pol(3**.5, 60*k+30)
            if key((c[0]+n[0], c[1]+n[1])) not in has: p, q = ((c[0]+pol(1, 60*k+a)[0], c[1]+pol(1, 60*k+a)[1]) for a in (0, 60)); go[key(p)] = (p, i, k, key(q))
    s = min(go); at = s; out = []
    while not out or at != s: p, i, k, at = go[at]; out.append((p, i, k))
    return out
def ground(shape, hide=None, hole=None, seed=None):
    """footing.pave in the Ravenfolk's cool, dark stone, without blue arrows; hole = middle of a hexagon left out, with a kerb of its own."""
    footing.rim = rim_; cut = footing.clip_to; ap = .8660254; k0, k1 = ap+footing.EDGE, ap+footing.EDGE+footing.KERB
    def clip_(P, n, k):          # the sides that look into the hole are open sides too: their flags end at its kerb
        m = [sum(q[i] for q in P)/len(P) for i in (0, 1)] if P else (9, 9); far = hole and math.dist((m[0]+n[0]*2*ap, m[1]+n[1]*2*ap), hole) < .4 and abs(math.hypot(*n)-1) < 1e-4 and abs(k+ap-hole[0]*n[0]-hole[1]*n[1]) < .03
        return cut(P, n, hole[0]*n[0]+hole[1]*n[1]-k1-.004 if far else k)
    footing.clip_to = clip_; o = footing.pave(shape, seed, hide, False); footing.clip_to = cut
    if hole:
        R = rng(77); c = V((*hole, 0))
        cr = lambda d, a: (c.x+d/ap*math.cos(math.radians(a)), c.y+d/ap*math.sin(math.radians(a))); mb = MB(); kerb = mix("marble_shade", "marble", .45); gap = mix(joint(mix("stone", "marble_shade", .55)), "moss", .45)
        for k in range(6):
            a, b = V((*cr(k0+.02, 60*k), 0)), V((*cr(k0+.02, 60*k+60), 0)); e, f = V((*cr(k1+.02, 60*k), 0)), V((*cr(k1+.02, 60*k+60), 0)); up = UP*(TOP-.045); n = hx(1, 60*k+30); mb.face((a+up, b+up, f+up, e+up), gap, UP); mb.face((a, b, b+up, a+up), mul(gap, .7), -n)
            for s, t in ((.02, .49), (.51, .98)) if k % 2 else ((.02, .98),):
                P = [V((*cr(k0, 60*k), 0)).lerp(V((*cr(k0, 60*k+60), 0)), x) for x in (s, t)]; Q = [V((*cr(k1, 60*k), 0)).lerp(V((*cr(k1, 60*k+60), 0)), x) for x in (s, t)]
                stone(mb, lambda x, y, d: V((x, y, max(0, TOP-.024+d))), [(p.x, p.y) for p in (Q[0], Q[1], P[1], P[0])], .03, stone_color(kerb, R), .02, R, tilt=.18, base=-TOP)
        o = join([o, mb.obj()], "Foot")
    la = o.data.color_attributes["Col"].data
    for l in la:          # the same stones by a colder light: what is green stays green
        r, g, b, _ = l.color
        if g > r*1.04 and g > b*1.3: continue
        v = .3*r+.5*g+.2*b; t = (v*.60, v*.62, v*.80); l.color = (*[x*.38+y*.62 for x, y in zip((r*.8, g*.8, b*.8), t)], 1)
    return o
# ================================================================ Nine Black Bells
SA = (90, 210, 330)          # how far each side is turned from the one that looks north
Y0 = 1.5; ZB = 2.62; HALF = 2.598          # the beam's line, its height, half its length between the posts
BELLS = ((-1.36, .535, .98), (.0, .49, .90), (1.32, .445, .82)); ROPE_X = -.665; ZP = ZB-.10          # along the side: place, radius, height of its three bells; where the ravens' ropes hang
def bell(r, h, z=0.0, silver=False):
    """A black bell, its mouth at z, open below: ~170 triangles."""
    N = 12; P = [(1.0, 0), (.985, .075), (.80, .20), (.665, .46), (.605, .72), (.48, .86), (.17, .95)]; C = [SILVER if silver else mix(BLACK, SILVER, .55), "34374a", "2c2f42", "383c51", mix(BLACK, SILVER, .42), "565b74"]; mb, sv = MB(), MB(); pt = lambda i, a, b: V((r*a*math.cos(2*math.pi*(i+.5)/N), r*a*math.sin(2*math.pi*(i+.5)/N), z+h*b))
    for j in range(len(P)-1):
        m = sv if j == 0 else mb
        for i in range(N): c0, c1 = mul(C[j], .92), mul(C[j], 1.16); m.face((pt(i, *P[j]), pt(i+1, *P[j]), pt(i+1, *P[j+1]), pt(i, *P[j+1])), [c0, c0, c1, c1], pt(i, 1, 0)+pt(i+1, 1, 0)-V((0, 0, 2*z)))
    mb.face([pt(i, *P[-1]) for i in range(N)], "6a7088", UP)
    for i in range(N): a, b = (1.0, 0), (.86, .02); sv.face((pt(i, *a), pt(i+1, *a), pt(i+1, *b), pt(i, *b)), mul(SILVER, .8), -UP); mb.face((pt(i, *b), pt(i+1, *b), pt(i+1, .52, .72), pt(i, .52, .72)), ["3a3550", "3a3550", "14131d", "14131d"], -hx(1, 360*(i+1)/N)-UP*.2)
    mb.face([pt(i, .52, .72) for i in range(N)], "14131d", -UP)
    return [mb.obj(name="bell"), sv.obj("metal", "lip")]
def clapper(r, h, z, k=1.0, c=TARN): return [tube([(0, 0, z+h*.7), (0, 0, z+h*.02)], [.022, .022], c, 4, "metal"), ball(.085*k*r/.49, (0, 0, z+.0), c, (1, 1, 1.15), 1, kind="metal")]
def bells():
    PO = [hx(3.0, a) for a in (0, 120, 240)]; foot = ground("nine_black_bells", lambda x, y: any(math.dist((x, y), q[:2]) < .57 for q in PO), (0, 0)); b = []
    # ---- three crooked trunks on blocks of slate stone, their roots over the edge
    def post(i):          # made at the origin of the hexagon, its hole-side at -X
        L = [lathe([(.60, TOP-.02), (.60, TOP+.13), (.55, TOP+.18), (0, TOP+.18)], color=lambda p, n: mul(STONE, 1.05 if n.z > .5 else .72+.1*((int(math.degrees(math.atan2(n.y, n.x))+360)//60) % 2)), sides=6, bevel=.02, spin=0)]; z = TOP+.16
        L += [trunk([(.02, .02, z-.05), (.0, 0, z+.12), (.05, -.04, 1.15), (-.03, .05, 2.05), (.0, 0, ZB), (.04, .03, 3.18)], [.34, .245, .205, .205, .215, .165], OAK, 8, i)]
        L += [tube([(math.cos(a)*.16, math.sin(a)*.16, z+.26), (math.cos(a)*.36, math.sin(a)*.36, z+.10), (math.cos(a)*.56, math.sin(a)*.56, z-.06)], [.09, .085, .03], lit(OAK, 1.3), 5) for a in (.7, 2.6, 4.2, 5.5)]
        L += [cone(.165, .16, (.04, .03, 3.17), lit(OAKL, 1.15), 8, bevel=0), collar((.0, .0, ZB-.24), UP, .215, .08), collar((.0, .0, ZB+.24), UP, .205, .08)]; return L
    for i, p in enumerate(PO):
        for o in post(i): o.data.transform(Matrix.Translation(p) @ rotz(120*i)); b.append(o)
    # ---- the beams run past the posts like the logs of a cabin; braces
    def side(i):
        L = [timber((-HALF-.52, Y0, ZB), (HALF+.52, Y0, ZB), .22, .25, OAK, seed=i+3, bow=.05, cuts=5)]
        for s in (-1, 1): L += [timber((s*(HALF-.12), Y0, ZB-.80), (s*(HALF-.62), Y0, ZB-.08), .13, None, OAKD, (0, 1, 0), s+i+9, cuts=1)]
        for x, r, h in BELLS: L += [collar((x+s*.15, Y0, ZB), (1, 0, 0), .150, .06, TARN, 4) for s in ()]
        L += [aim(place(torus(.115, .024, color=OAKL, seg=8, sides=4, kind="vc"), (0, 0, 0)), (ROPE_X, Y0-.15, ZB-.02), (1, 0, 0)), timber((ROPE_X, Y0, ZB-.02), (ROPE_X, Y0-.22, ZB-.02), .05, None, OAKD, seed=2, cuts=1)]; return L
    b += thrice(side, SA)
    pole = PO[1]+V((.0, .20, 0)); b += [tube([pole+UP*2.7, pole+UP*3.45, pole+V((.03, 0, 4.12))], [.036, .030, .022], lit(OAKL), 5), ball(.045, pole+V((.03, 0, 4.14)), SILVER, detail=1, kind="metal")]
    base = join(b, "Base"); strip_down(base, -.85); BASE[0] = base; idle, fire = {}, {}
    pn, k_ = pennant(pole+V((.03, 0, 3.97)), .62, .27, 3, base, c=CLOAKL, trim=SILVER, ang=200); idle.update(k_)
    for j, o in enumerate(k_): A = (13, 22, 28)[j]; fire[o] = {"rot": [(TF*k/20, (0, 0, A*(1+.9*math.sin(math.pi*k/20))*math.sin(4*math.pi*k/20-1.2*j))) for k in range(21)]}
    # ---- the nine bells, each on its own short yoke
    n = 0
    for i, a in enumerate(SA):
        for x, r, h in BELLS:
            n += 1; z = ZP-.16-h*.95; L = put(bell(r, h, z), (x, Y0, 0))+put(clapper(r, h, z), (x, Y0, 0))
            L += [cbox((.30, .17, .13), (x, Y0, ZP-.185), lit(OAKD, 1.3), ch=0)]+[place(cbox((.05, .30, .30), (0, 0, 0), lit(TARN, 1.3), ch=.0, kind="metal"), (x+s*.10, Y0, ZP-.10)) for s in (-1, 1)]
            o = node("Bell%d" % n, L, None, (x, Y0, ZP), a); d = .012*((n*5) % 4); q = (n*37 % 9)/9
            K = [(0, 0), (.15+d, -13), (.36+d, 44), (.42+d, 45), (.84+d, -35), (1.25+d, 26), (1.62+d, -16), (1.95+d, 8), (2.2, -3), (TF, 0)]; fire[o] = {"rot": [(t, (v, 0, 0)) for t, v in ease(K)]}; idle[o] = {"rot": [(TI*k/8, (2.2*(math.sin(2*math.pi*(k/8+q))-math.sin(2*math.pi*q)), 0, 0)) for k in range(9)]}
    # ---- a raven at a rope on each side
    PULL = [(0, 0), (.10, -.06), (.24, .30), (.34, .30), (.70, -.05), (1.02, .20), (1.40, -.03), (1.75, .10), (2.1, 0), (TF, 0)]
    for i, a in enumerate(SA):
        at = V((ROPE_X, 1.02, TOP)); hand = V((ROPE_X, 1.30, .86)); me = node("Ringer%d" % (i+1), put(raven(.80, i+3, wings=False, lean=6), at), None, at, a); sh = at+V((0, .10, .50))
        arms = node("Arms%d" % (i+1), [x for s in (-1, 1) for x in sleeve(sh+V((s*.13, 0, 0)), hand+V((s*.02, 0, .05*s)), .060)], me, sh, a)
        top = V((ROPE_X, Y0-.15, ZB-.06)); L = tube([top, top.lerp(hand, .5), hand, hand+V((.02, .04, -.42)), hand+V((.10, .06, -.70))], [.021]*5, ROPE[0], 5); L = [L, lathe([(.0, -.05), (.045, -.02), (.045, .06), (0, .08)], hand+V((.0, .01, -.12)), CLOAKL, 5, bevel=0)]
        rp = node("Rope%d" % (i+1), L, None, top, a); fall = ease(PULL)
        fire[me] = {"loc": [(t, (0, 0, -.07*max(0, v)/.3)) for t, v in fall], "rot": [(t, (13*v/.3, 0, 0)) for t, v in fall]}; fire[arms] = {"rot": [(t, (-34*v/.3, 0, 0)) for t, v in fall]}; fire[rp] = {"scale": [(t, (1, 1, 1+v*.55)) for t, v in fall]}
        idle[me] = {"rot": [(TI*k/8, (1.5*math.sin(2*math.pi*k/8+i), 0, 0)) for k in range(9)]}
    # ---- the sound: pale rings that climb out of the open middle
    for i in range(3):
        mb = MB(); N = 24
        for k in range(N):
            for u in (1, -1): p, q = hx(1, 360*k/N), hx(1, 360*(k+1)/N); mb.face((p*(1+.004*u), q*(1+.004*u), q*(1+.004*u)+UP*.10, p*(1+.004*u)+UP*.10), "ice", (p+q)*u)
        w = mb.obj("glow_frost", "Wave%d" % (i+1)); w.data.transform(Matrix.Diagonal((.001, .001, .001, 1))); w.location = (0, 0, 1.2); w.parent = base; t = .40+.20*i; G = lambda *v: tuple(1000*x for x in v); fire[w] = {"scale": [(0, 1), (t-.03, 1), (t, G(.35, .35, 1)), (t+.35, G(1.0, 1.0, 1.2)), (t+.75, G(1.75, 1.75, .5)), (t+.95, G(2.05, 2.05, .02)), (t+1.0, 1), (TF, 1)], "loc": [(0, (0, 0, 0)), (t, (0, 0, 0)), (t+.95, (0, 0, 3.3)), (t+1.04, (0, 0, 0)), (TF, (0, 0, 0))]}          # made a thousand times too small: a ghost of the tower, a card, and "idle" show nothing of them
    empty("Muzzle", (0, 0, 2.6), base)
    # ---- level 2: a slate cap on the beams, a pale lantern on every corner
    def cap(i):
        mb = MB(); R = random.Random(i+5); z = ZB+.13; w = .235; X = HALF-.17; h = .17
        for s in (1, -1): slates(mb, (-X, Y0+s*w, z), (X, Y0+s*w, z), (0, -s*w, h), 2, 11, R); mb.face([(-X, Y0+s*w, z-.02), (X, Y0+s*w, z-.02), (X, Y0, z-.02), (-X, Y0, z-.02)], mul(OAKD, .5), -UP)
        for s in (1, -1): mb.face([(s*X, Y0-w, z-.02), (s*X, Y0+w, z-.02), (s*X, Y0, z+h)], OAKD, (s, 0, 0))
        r = [mb.obj(), timber((-X-.02, Y0, z+h+.02), (X+.02, Y0, z+h+.02), .09, .07, TARN, seed=i, cuts=3)]; return r
    L = [spare(o) if o.name.startswith("mb") else o for o in thrice(cap, SA)]
    for p, k in zip(PO, range(3)): L += [collar(p+UP*.95+V((.04, -.03, 0)) @ Matrix.Rotation(0, 3, "Z"), UP, .222, .12, SILVER)]
    lv = join(L, "Lv2"); lv.parent = base
    for i, a in enumerate(SA):          # it hangs from the beam's end, outside the post
        at = V((HALF+.44, Y0, ZB-.12)); o = node("Lamp%d" % (i+1), put([lamp(1.9)], at-UP*.10)+[tube([at+UP*.02, at-UP*.12], [.014, .014], TARN, 4, "metal")], None, at, a); s = SIDES[a]; o.parent = None; g = empty("LampArm%d" % (i+1)); g.rotation_euler.z = math.radians(a); g.parent = lv; o.parent = g
        idle[o] = {"rot": [(TI*k/8, (7*math.sin(2*math.pi*k/8+i), 4*math.cos(2*math.pi*k/8+i)-4*math.cos(i), 0)) for k in range(9)]}; fire[o] = {"rot": [(TF*k/16, (14*math.sin(4*math.pi*k/16)*(1-k/16), 0, 0)) for k in range(17)]}
    # ---- level 3: a silver raven with raised wings on every post
    l3 = empty("Lv3"); l3.parent = lv
    for i, p in enumerate(PO):
        L = [ball(.17, (0, .02, .20), lit(SILVER, 1.2, .75), (.85, 1.15, 1.1), 1, kind="metal"), ball(.105, (0, .16, .42), lit(SILVER, 1.25, .8), detail=1, kind="metal"), tube([(0, .08, .28), (0, .15, .40)], [.11, .085], SILVER, 6, "metal"), aim(cone(.055, .22, (0, 0, 0), SILVERL, 5, bevel=0, kind="metal"), (0, .23, .42), (0, 1, -.28)), lathe([(.19, 0), (.21, .04), (.12, .09)], (0, 0, -.02), SILVERL, 8, bevel=0, kind="metal")]
        for s in (-1, 1): L += wing((s*.10, .0, .26), s, .78, 84, 2, 6, .19, "b4bdce", "vc", dark="7f89a0")+[ball(.022, (s*.085, .20, .45), "ice", detail=1, kind="glow_frost")]
        tl = MB(); [feather(tl, (.05*(j-1), -.10, .16), (.25*(j-1), -1, -.25), .34, .12, (0, .2, 1), SILVER) for j in range(3)]; L.append(tl.obj("metal"))
        o = join(put(L, (0, 0, 0), (0, 0, 0), 1.12), "Raven%d" % (i+1)); o.data.transform(rotz(120*i-90)); o.location = p+V((.04, .03, 0)) @ Matrix.Rotation(math.radians(-120*i), 3, "Z")+UP*3.24; o.parent = l3
        fire[o] = {"rot": [(t, tuple(V((0, 0, 0))) if v == 0 else (0, 0, v)) for t, v in ((0, 0), (.36, 0), (.42, 5), (.50, -5), (.58, 4), (.66, -3), (.76, 0), (TF, 0))]}
    clip("idle", TI, idle, loop=True); clip("fire", TF, fire); shade_big(reach=.7, ao=.46); count_("nine_black_bells", foot, lv); export("towers", "nine_black_bells")
TF, TI = 2.4, 2.4
def ease(K, step=1/15):
    """Keys on every second frame of a curve that eases in and out of its turning points."""
    out = []; T = K[-1][0]; n = round(T/step)
    for f in range(n+1):
        t = f*step; i = max(j for j in range(len(K)-1) if K[j][0] <= t+1e-9); (a, x), (b, y) = K[i], K[i+1]; u = min(1, (t-a)/(b-a)); out.append((t, x+(y-x)*(u*u*(3-2*u))))
    return out
def count_(name, foot, lv):
    n = lambda o: (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(n(c_) for c_ in o.children); print("NOTE", name, tris(), "triangles; Foot", n(foot), "Lv2+3", n(lv), "| most:", ", ".join("%s %d" % (o.name, n(o)) for o in sorted((o for o in bpy.context.scene.objects if o.type == "MESH"), key=lambda o: -sum(len(p.vertices)-2 for p in o.data.polygons))[:4]))
def bells_trim(T):
    m = {}; W = lambda L, a: [o.data.transform(rotz(a)) or o for o in L if o]; n = 0; sw = hx(3, 240); ea = V((3, 0, 0))
    for a in SA:
        for x, r, h in BELLS:
            n += 1; z = ZP-.16-h*.95; at = (x, Y0, 0)
            m["A1_Bell%d" % n] = W(put([tube([(0, 0, z+.10), (0, 0, z-.10)], [.036, .036], SILVER, 5, "metal"), ball(.165*r/.49, (0, 0, z-.17), lit(SILVERL, 1.2, .7), (1, 1, 1.1), 1, kind="metal"), collar((0, 0, z-.17), UP, .160*r/.49, .05, TARN), lathe([(r*.775, z+h*.235), (r*.835, z+h*.245), (r*.735, z+h*.40), (r*.68, z+h*.41)], color=lambda p, q: mul("a8743c", 1.35 if q.z > .3 else 1.0), sides=12, spin=.5, bevel=0)]+[ball(.040, hx(r*.785, 60*k+15, z+h*.32), "c99a58", detail=1) for k in range(6)], at), a)
            m["B2_Bell%d" % n] = W(put([lathe([(r*.97, z-.035), (r*1.075, z-.02), (r*1.065, z+.10), (r*.93, z+.15)], color=lambda p, q: mul(SILVERL, 1.25 if q.z > .2 else .95), sides=12, spin=.5, bevel=0, kind="metal")], at), a)
            if x == 0:          # the wheel stands beside the bell and turns round the beam
                c = V((.43, Y0, ZP)); L = [place(torus(.52, .030, color=OAKL, seg=16, sides=4, kind="vc"), c, (0, 90, 0)), place(torus(.52, .036, color=TARN, seg=16, sides=3), c+V((.022, 0, 0)), (0, 90, 0))]
                for k in range(8): d = V((0, math.cos(math.pi*k/4+.39), math.sin(math.pi*k/4+.39))); L.append(tube([c+d*.17, c+d*.51], [.024, .021], lit(OAKL), 4))
                m["B1_Bell%d" % n] = W(L+[collar(c, (1, 0, 0), .185, .10, SILVER)], a)
    # a bronze gong on an iron arm, on the side the player sees
    c = sw+hx(.66, 306, 1.18); q = sw+hx(.16, 306, 2.02); e = sw+hx(.72, 306, 2.02); y = hx(1, 306); s = hx(1, 36); L = [tube([q, e, e+hx(.08, 306, -.09)], [.034, .030, .014], "iron", 5, "metal"), tube([sw+hx(.18, 306, 1.62), e-hx(.12, 306)], [.024, .024], "iron", 5, "metal")]
    L += [aim(lathe([(.44, -.045), (.47, .0), (.44, .035), (.36, .020), (.17, .030), (.13, .085), (0, .095)], color=lambda p, n_: mul("d08a3a", 1.25 if .3 < math.hypot(p.x, p.y) < .42 else .92 if math.hypot(p.x, p.y) > .2 else 1.45), sides=16, bevel=0), c, y)]+[chain(c+s*k*.27+UP*.33, e+s*k*.03-UP*.02, 4, .034) for k in (-1, 1)]
    m["A2"] = L
    # an iron-bound box full of silver at the eastern post
    c = ea+hx(.58, 268, TOP+.01); L = [cbox((.52, .36, .30), c, lit(OAKL, 1.2), (0, 0, 8), .02)]+[strap(c+hx(k*.17, 8, .15), UP, .07, .385, .31, "iron", rot_(8), False) for k in (-1, 1)]+[place(cbox((.52, .05, .30), (0, 0, 0), lit(OAK, 1.3), ch=.015), c+hx(.21, 98, .27), (-24, 0, 8))]
    R = random.Random(4); L += [place(lathe([(.070, 0), (.070, .022), (.0, .024)], color=lit(SILVERL, 1.2, .75), sides=7, bevel=0, kind="metal"), c+V((R.uniform(-.19, .19), R.uniform(-.11, .11), .30+.045*(i % 3))), (R.uniform(-28, 28), R.uniform(-28, 28), 0)) for i in range(12)]+[place(lathe([(.070, 0), (.070, .022), (.0, .024)], color=lit(SILVERL, 1.2, .75), sides=7, bevel=0, kind="metal"), c+V(p)) for p in ((-.20, -.27, 0), (.06, -.25, 0), (.14, -.30, .012))]
    m["A3"] = L; L = []
    for a in SA:          # black iron weights on chains from the other end of every beam
        p = V((-HALF-.42, Y0, ZB-.11)); L += W([chain(p, p-UP*.62, 5, .040, TARN), aim(torus(.055, .018, color="iron", seg=8, sides=4), p-UP*.65, (1, 0, 0)), lathe([(.17, -.40), (.205, -.36), (.165, -.10), (.09, -.04), (0, -.03)], p-UP*.66, lambda q, n_: mul(BLACK, 2.0 if n_.z > .3 else 1.25), 8, bevel=0, kind="metal"), lathe([(.196, -.30), (.206, -.29), (.196, -.22), (.186, -.21)], p-UP*.66, SILVER, 8, bevel=0, kind="metal")], a)
    m["B3"] = L; return m
rot_ = lambda a: Matrix.Rotation(math.radians(a), 3, "Z") @ V((0, 1, 0))
# ================================================================ Raven Parliament
SP = (0, 240, 120); KIND = ("Fly", "Armor", "Hide")          # the wing that looks north, the south-eastern one, the south-western one
ROOFS = (SLATE, ("6f6480", "7d7190", "5f5570", "8a7f9c"), ("5a6d74", "677c82", "4d5f67", "748a8e")); HOODS = ((CLOAK, CLOAKL), ("6d3d5a", "985a7e"), ("2f585e", "4d8387"))
RIDGE, EAVE, W2 = 1.86, 1.04, .49; BALC = 2.04          # height of a wing's ridge and eaves, half its width; the speaker's floor
sag = lambda y: RIDGE-.085*math.sin(math.pi*min(1, max(0, (y-.7)/3.3)))
def wall(mb, a, b, z0, z1, n, R, c=OAK, top=None):
    """Upright boards from a to b, each a little taller or shorter: 2 triangles each. top(t) = height there (a gable)."""
    a, b = V(a), V(b); d = b-a; o = d.cross(UP); T = top or (lambda t: z1)
    for i in range(n):
        u, v = i/n, (i+1)/n; cc = mul(c, R.uniform(.78, 1.18)); g = .10/n; m = [a+d*(u+g)+UP*T(u+g)]+([a+d*.5+UP*T(.5)] if u+g < .5 < v-g and top else []); P = [a+d*(v-g), a+d*(v-g)+UP*T(v-g)]; mb.face([a+d*(u+g)+UP*z0, P[0]+UP*z0, P[1]]+m[::-1], [mul(cc, .75)]*2+[mul(cc, 1.1)]*(1+len(m)), o)
    mb.face([a-o*.008/d.length+UP*z0, b-o*.008/d.length+UP*z0, b-o*.008/d.length+UP*T(1), a+d*.5-o*.008/d.length+UP*T(.5), a-o*.008/d.length+UP*T(0)], mul(OAKD, .45), o)
def pane(mb, fr, at, n, w=.16, h=.34, lift=.012):
    """A narrow pointed window of pale light in a frame of tarnished wood."""
    at, n = V(at), V(n).normalized(); s = UP.cross(n); K = [(-w/2, 0), (w/2, 0), (w/2, h*.66), (0, h), (-w/2, h*.66)]; F = [(-w/2-.035, -.035), (w/2+.035, -.035), (w/2+.035, h*.70), (0, h+.055), (-w/2-.035, h*.70)]; q = lambda P, l: [at+s*x+UP*z+n*l for x, z in P]
    mb.face(q(K, lift*2.4), "ice", n); a, b, c = q(F, 0), q(F, lift*3), q(K, lift*3)
    for i in range(5): j = (i+1) % 5; fr.face((b[i], b[j], c[j], c[i]), mul(OAKL, 1.15), n); fr.face((a[i], a[j], b[j], b[i]), mul(OAKD, 1.0 if i != 0 else 1.6), (b[i]+b[j])/2-at-UP*h*.4)
    fr.face([at+s*x+UP*z+n*lift*3.4 for x, z in ((-.010, 0), (.010, 0), (.010, h*.97), (-.010, h*.97))], OAKD, n)
def under(x, y):
    """Is this point of the ground under the house?"""
    if math.hypot(x, y) < .74: return True
    for a in SP:
        q = V((x, y, 0)) @ Matrix.Rotation(math.radians(a), 3, "Z")
        if q.y > 0 and (abs(q.x) < .53 or abs(q.x) < .82 and min(abs(q.y-1.732), abs(q.y-3.464)) < .32): return True
    return False
def parliament():
    foot = ground("raven_parliament", hide=under)
    # ---- a wing: board walls on a course of stone, a bay with a gable of its own on either side of each hexagon, so that the house has the outline of its ground
    def wing_(i):
        R = random.Random(i+20); mb, fr, gl, tl = MB(), MB(), MB(), MB(); Y1 = 4.02; L = []; col_ = ROOFS[i]
        for s in (-1, 1):
            a, b = V((s*W2, .55, 0)), V((s*W2, Y1, 0)); a, b = (a, b) if s < 0 else (b, a); a, b = (b, a); wall(mb, a, b, TOP+.16, EAVE+.06, 13, R); L.append(cbox((.10, Y1-.55, .20), (s*(W2+.0), (Y1+.55)/2, TOP-.02), lit(STONE, 1.2, .8), ch=.02))
        gab = lambda t: EAVE+(RIDGE-EAVE)*(1-abs(2*t-1))-.03; wall(mb, (W2, Y1, 0), (-W2, Y1, 0), TOP, 0, 7, R, OAK, gab)
        L.append(cbox((W2*2+.08, .10, .20), (0, Y1, TOP-.02), lit(STONE, 1.2, .8), ch=.02))
        E = W2+.17; ez = EAVE-(RIDGE-EAVE)*.17/W2; Y = (.45, 2.35, Y1+.16)
        for s in (1, -1):
            for y0, y1, n in ((Y[0], Y[1], 7), (Y[1], Y[2], 7)): slates(tl, (s*E, y0, ez), (s*E, y1, ez), (-s*E, 0, sag(y0)-ez), 3, n, R, col_, up2=(-s*E, 0, sag(y1)-ez))
            tl.face([(s*E, Y[0], ez-.03), (s*E, Y[2], ez-.03), (0, Y[2], RIDGE-.05), (0, Y[0], RIDGE-.05)], mul(OAKD, .5), (s, 0, -1))
            L.append(timber((s*(E+.03), Y1+.17, ez-.05), (-s*.10, Y1+.17, RIDGE+.20), .06, .12, OAKL if s > 0 else OAK, (0, 0, 1), i+s+4, cuts=1))          # bargeboards that cross above the gable
        for y0, y1 in zip((Y[0], 1.6, 2.9), (1.6, 2.9, Y[2])): L.append(timber((0, y0, sag(y0)+.025), (0, y1, sag(y1)+.025), .10, .08, OAKD, seed=R.random(), cuts=1))
        for yc in (1.732, 3.464):          # the bays
            for s in (-1, 1):
                X, w, ze, zr = .80, .30, .90, 1.44; g2 = lambda t: ze+(zr-ze)*(1-abs(2*t-1))-.02; o = V((s, 0, 0)); p, q = (V((s*X, yc-s*w, 0)), V((s*X, yc+s*w, 0))); wall(mb, p, q, TOP, 0, 5, R, OAK, g2)
                for u in (p, q): v = V((s*W2, u.y, 0)); mb.face((u+UP*TOP, v+UP*TOP, v+UP*(ze+.04), u+UP*(ze+.04)), mul(OAK, .8), (0, u.y-yc, 0))
                pane(gl, fr, (s*X, yc, TOP+.33), o, .20, .52); xi = s*.18
                for k in (1, -1): e = w+.09; z_ = ze-(zr-ze)*.09/w; slates(tl, (s*(X+.09), yc+k*e, z_), (xi, yc+k*e, z_), (0, -k*e, zr-z_), 2, 3, R, col_); tl.face([(s*(X+.09), yc+k*e, z_-.03), (xi, yc+k*e, z_-.03), (xi, yc, zr-.03), (s*(X+.09), yc, zr-.03)], mul(OAKD, .5), (0, k, -1))
                L.append(timber((s*(X+.12), yc, zr+.015), (s*.2, yc, zr+.015), .07, .06, OAKD, seed=yc+s, cuts=1))
        # its door, lit from within
        pane(gl, fr, (0, Y1, TOP+.05), (0, 1, 0), .30, .78); L += [spare(tl.obj(name="slates")), mb.obj(), fr.obj(), gl.obj("glow_frost", "panes")]
        L.append(tube([(0, Y1+.05, RIDGE-.05), (.01, Y1+.05, 2.30), (0, Y1+.05, 2.52)], [.040, .034, .028], lit(OAKL), 5)); return L
    b = thrice(wing_, SP)
    # ---- the hall in the middle: six walls of slate stone, the speaker's round floor on top
    L = [lathe([(.78, TOP-.02), (.74, BALC-.10)], color="6c6f86", sides=6, bevel=0)]
    for a in (30, 150, 270): p, q = hx(.79, a-30), hx(.79, a+30); L.append(flat_wall(p[:2], q[:2], TOP-.02, BALC-.12, 5, 2, a, .035, False, c=STONE, low="6c6f86", depth=.028, lo=True))
    L += [lathe([(.74, BALC-.22), (.98, BALC-.07), (1.0, BALC-.05), (1.0, BALC), (0, BALC+.002)], color=lambda p, n: mul(OAKL, [1.0, .86, 1.1][int(p.x*7+40) % 3]) if n.z > .6 else mul(OAKD, 1.1), sides=16, bevel=0)]
    fl = MB(); R = random.Random(3)
    for i in range(9): x0, x1 = -.97+.2156*i+.006, -.97+.2156*(i+1)-.006; hh = lambda x: math.sqrt(max(0, .965**2-x*x)); fl.face([(x0, -hh(x0), BALC+.012), (x1, -hh(x1), BALC+.012), (x1, hh(x1), BALC+.012), (x0, hh(x0), BALC+.012)], mul(OAKL, R.uniform(.82, 1.15)), UP)
    L.append(fl.obj())
    for k in range(12): L.append(timber(hx(.92, 30*k+15, BALC-.02), hx(.93, 30*k+15, BALC+.27), .055, None, OAK, (0, 1, 0), k, cuts=1))
    L.append(torus(.925, .038, (0, 0, BALC+.29), SILVER, seg=24, sides=4))
    gl, fr = MB(), MB()
    for a in (30, 150): pane(gl, fr, hx(.70, a, TOP+.55), hx(1, a), .24, .80)
    L += [gl.obj("glow_frost"), fr.obj()]
    # the pulpit he strikes, its front to the south
    L += [timber((0, -.52, BALC), (0, -.50, BALC+.36), .17, .15, OAKD, (0, 1, 0), 4, cuts=1), place(cbox((.86, .34, .06), (0, 0, 0), lit(OAKL, 1.2), ch=.015), (-.10, -.52, BALC+.36)), place(lathe([(.10, 0), (.10, .05), (.08, .07), (0, .07)], color=lit(OAK, 1.35), sides=8, bevel=0), (-.36, -.62, BALC+.42)), place(cbox((.20, .22, .02), (0, 0, 0), "efe6cf", ch=0), (.06, -.50, BALC+.42), (0, 0, 8))]
    b += L; base = strip_down(join(b, "Base"), -.85); BASE[0] = base; idle, fire = {}, {}
    # ---- the signs: a feather, a shield, a mask, all with their face to the player; a pale ring of light round the one they forbid
    zs = 2.86
    for i, (a, k) in enumerate(zip(SP, KIND)):
        p = rotz(a) @ V((0, 4.07, 0)); s = [torus(.49, .024, color=TARN, rot=(90, 0, 0), seg=20, sides=3)]+[place(lathe([(.0, 0), (.062, .05), (0, .05)], color=SILVERL, sides=5, bevel=0, kind="metal"), (.50*math.cos(math.radians(t)), 0, .50*math.sin(math.radians(t)))) for t in (-25, 12, 50, 90, 130, 168, 205)]
        if k == "Fly":
            mb = MB(); feather(mb, (-.13, 0, -.30), (.36, 0, 1), .72, .27, (0, -1, 0), "cfd6e2", .026); s += [mb.obj(), tube([(-.17, 0, -.42), (-.13, 0, -.30), (.02, 0, .10), (.13, 0, .40)], [.016, .020, .016, .006], TARN, 4, "metal")]
            mb = MB(); [mb.face([V(q)+V((0, u*.031, 0)) for q in ((.085, 0, -.02), (.16, 0, .015), (.05, 0, .045))], mul(BLACK, 1.3), (0, u, 0)) for u in (1, -1)]; s.append(mb.obj())
        elif k == "Armor":
            O = [(-.5, .46), (0, .56), (.5, .46), (.48, .02), (.32, -.32), (0, -.60), (-.32, -.32), (-.48, .02)][::-1]
            for u in (1, -1): mb = MB(); q = lambda f, y: [V((x*.56*f, u*y, z*.56*f)) for x, z in O]; A, B, C = q(1, 0), q(1, .035), q(.80, .055); [(mb.face((A[j], A[j-1], B[j-1], B[j]), TARN, A[j]+A[j-1]), mb.face((B[j], B[j-1], C[j-1], C[j]), mul("cfd6e2", 1.15 if B[j].z+B[j-1].z > 0 else .85), (0, u, 0)), mb.face((C[j], C[j-1], (0, u*.10, 0)), mul("8f9ab8", 1.15 if (C[j].x+C[j-1].x)*u < 0 else .75), (0, u, 0))) for j in range(8)]; s.append(mb.obj())
        else:
            O = [(-.36, .10), (-.20, .155), (0, .10), (.20, .155), (.36, .10), (.33, -.06), (.20, -.155), (.07, -.09), (0, -.02), (-.07, -.09), (-.20, -.155), (-.33, -.06)][::-1]; mb, ey = MB(), MB()
            for u in (1, -1):
                y = lambda x, d: V((0, u*d-abs(x)*.12, 0)); F = [V((x, 0, z))*1.05+y(x, .030) for x, z in O]; c = V((0, u*.030, .055))
                for j in range(12): mb.face((F[j], F[j-1], c), mul("cfd6e2", 1.1 if F[j].z+F[j-1].z > .05 else .85), (0, u, 0))
                for e in (-1, 1): ey.face([V((e*.17+x, 0, .02+z+e*x*.25))+y(e*.17+x, .042) for x, z in ((-.085, 0), (0, -.045), (.085, 0), (0, .050))], mul(BLACK, .7), (0, u, 0))
            s += [mb.obj(), ey.obj()]+[tube([(e*.36, -.02, .05), (e*.42, .03, -.12), (e*.38, .02, -.30)], [.016, .022, .005], HOODS[2][1], 4) for e in (-1, 1)]
        o = join(put(s, (0, 0, zs)), "Sign"+k); pivot(o, p+UP*(zs-.34)) if 0 else None; o.data.transform(Matrix.Translation(-V((0, 0, zs-.34)))); o.location = p+UP*(zs-.34); o.parent = base; ph = i*2.1
        idle[o] = {"rot": [(TI*q/8, (0, 0, 7*(math.sin(2*math.pi*q/8+ph)-math.sin(ph)))) for q in range(9)]}; fire[o] = {"rot": [(t, (0, 0, v)) for t, v in ease([(0, 0), (.2, 16), (.5, -16), (.8, 14), (1.05, -8), (1.35, 10), (1.8, -4), (TF, 0)])]}
        r = join([aim(lathe([(0, -.03), (.054, .055), (0, .26)], color="ice", sides=5, bevel=0, kind="glow_frost"), V((.50*math.cos(math.radians(t)), 0, .50*math.sin(math.radians(t))+.05)), UP) for t in (-25, 12, 50, 90, 130, 168, 205)], "Lit"+k); r.location = p+UP*zs; r.parent = base; fire[r] = {"scale": [(0, 1), (.15, .001), (1.10, .001), (1.24, 1.25), (1.42, 1), (TF, 1)]}; idle[r] = {"scale": [(0, 1), (TI/2, 1.04), (TI, 1)]}
    # ---- those who quarrel: two on every ridge, a third comes with level 2
    seats = {}; n = 0
    for lv_, ys in ((1, (1.50, 3.05)), (2, (2.28,))):
        for y in ys:
            for i, a in enumerate(SP):
                n += 1; sd = i*3+int(y*10); q = random.Random(sd); loud = (i+int(y*2)) % 3 == 0; at = V((0, y, sag(y)+.055)); t = 180+q.uniform(-32, 32) if y != 1.5 else 180+(-1)**i*20; H = put(raven(.66 if y != 1.5 else .72, sd, HOODS[i][0], not loud, True, 10, 1.0 if loud else .2, .55 if loud else 0, HOODS[i][1]), (0, 0, 0), (0, 0, t)); o = node("Seat%d" % n, put(H, at), None, at, a); seats[n] = (o, lv_); w = q.uniform(0, 1); u = .16*i+.28*(n % 2)
                K = [(0, 0), (.08+u, 0), (.20+u, 1), (.32+u, 0), (.44+u, .8), (.55+u, 0), (1.10, 0), (1.18, -1), (1.36, .25), (1.6, 0), (TF, 0)]; G = ease(K); fire[o] = {"loc": [(t_, (0, 0, .28*max(0, v)+.05*min(0, v))) for t_, v in G], "rot": [(t_, (16*v if v > 0 else -12*v, 0, 22*v*(-1)**n)) for t_, v in G]}
                idle[o] = {"rot": [(TI*z/8, (0, 0, 9*(math.sin(2*math.pi*(z/8+w))-math.sin(2*math.pi*w)))) for z in range(9)]}
    # ---- the speaker, facing south behind his pulpit, a gavel in his hand
    at = V((0, -.10, BALC+.012)); sp = join(put(put(raven(.98, 5, CLOAK, True, True, 4, .1), (0, 0, 0), (0, 0, 180)), at), "Speaker"); pivot(sp, at); sp.parent = base
    sh = at+V((-.20, -.05, .60)); hd = V((-.40, -.30, BALC+.66)); L = sleeve(sh, hd, .075, CLOAKL); g = V((-.10, -.12, 1)).normalized(); L += [tube([hd-g*.10, hd+g*.42], [.028, .024], lit(OAKL), 5), aim(lathe([(.075, -.15), (.092, -.13), (.092, -.07), (.076, -.05), (.076, .05), (.092, .07), (.092, .13), (.075, .15)], color=lambda p, n_: mul(SILVER, 1.1) if abs(p.z) > .06 else mul(OAK, 1.2), sides=8, bevel=0), hd+g*.42, V((.55, -1, 0)))]
    arm = join(L, "ArmGavel"); arm.data.transform(Matrix.Translation(-sh)); arm.parent = sp; arm.location = sh-at
    K = ease([(0, 0), (.35, 0), (.80, -1), (.97, -1), (1.10, 1), (1.18, .7), (1.26, 1), (1.6, .6), (2.1, 0), (TF, 0)]); fire[arm] = {"rot": [(t, (34*v if v < 0 else 70*v, 0, 0)) for t, v in K]}; fire[sp] = {"rot": [(t, (7*v if v < 0 else 9*v, 0, 0)) for t, v in K]}; idle[sp] = {"rot": [(TI*k/8, (0, 0, 5*math.sin(2*math.pi*k/8))) for k in range(9)]}
    sl = sleeve(at+V((.20, -.05, .60)), (.24, -.42, BALC+.45), .075); o = join(sl, "ArmLeft"); o.data.transform(Matrix.Translation(-at)); o.parent = sp
    # ---- the decree on the front: it rolls up, and falls open when the gavel falls
    o = join(scroll(.56, 1.18, "efe4c8", CLOAKL), "Decree"); o.location = (-.10, -1.03, BALC-.02); o.parent = base; fire[o] = {"scale": [(0, 1), (.10, 1), (.38, (1, 1, .14)), (1.10, (1, 1, .14)), (1.24, (1, 1, 1.10)), (1.34, (1, 1, .96)), (1.46, 1), (TF, 1)]}; idle[o] = {"rot": [(TI*k/8, (2.0*math.sin(2*math.pi*k/8), 0, 0)) for k in range(9)]}
    p = rotz(0) @ V((-.62, .62, 0)); q0 = V((p.x, p.y, BALC)); extra = tube([q0, q0+UP*1.35], [.034, .024], lit(OAKL), 5); extra.parent = base; extra.name = "Pole"; pn, k_ = pennant(q0+UP*1.25, .60, .26, 3, base, c=CLOAKL, trim=SILVER, ang=160); idle.update(k_)
    for j, o in enumerate(k_): A = (13, 22, 28)[j]; fire[o] = {"rot": [(TF*k/20, (0, 0, A*math.sin(4*math.pi*k/20-1.2*j))) for k in range(21)]}
    empty("Muzzle", (.10, -.52, BALC+.50), base)
    # ---- level 2: a crooked chimney and a banner for every wing, and a witch-hat spire over each of its two outer bays
    def more(i):
        R = random.Random(i); y = 2.60; L = [timber((.30, y, 1.25), (.34, y+.02, 2.22), .26, .24, STONE, (0, 1, 0), i, cuts=2), cbox((.36, .34, .08), (.34, y+.02, 2.20), lit("6c6f86", 1.3), ch=.02), lathe([(.09, 0), (.075, .20), (.10, .22), (.10, .26), (.05, .26)], (.34, y+.02, 2.27), TARN, 7, bevel=0, kind="metal")]
        for s in (-1, 1):
            q = R.uniform(0, 1); P = V((s*.60, 3.464, 1.20)); G = [(.33, 0, 0), (.21, .24, .01), (.115, .56, .05), (.0, .98, .17)]; mb = MB(); N = 8; ring_ = [[P+V((r*math.cos(2*math.pi*(k+q)/N)+s*o, r*math.sin(2*math.pi*(k+q)/N), z)) for k in range(N)] for r, z, o in G]
            for a, b in zip(ring_, ring_[1:]):
                for k in range(N): cc = mul(R.choice(ROOFS[i]), R.uniform(.9, 1.2)); mb.face((a[k], a[(k+1) % N], b[(k+1) % N], b[k]), [mul(cc, 1.15)]*2+[mul(cc, .9)]*2, (a[k]+a[(k+1) % N])/2-P*1.0-V((0, 0, a[k].z-P.z-.05)))
            mb.face([p-UP*.02 for p in ring_[0]], mul(OAKD, .6), -UP); L += [spare(mb.obj()), ball(.045, P+V((s*.17, 0, 1.0)), SILVER, detail=1, kind="metal")]
        L += [timber((-.26, 4.16, EAVE+.10), (.26, 4.16, EAVE+.10), .035, None, SILVER, seed=i, cuts=1)]; L += [place(cloth(.38, .62, HOODS[i][1], SILVER, .12, .014, False, False, i+3), (0, 4.17, EAVE+.09))]; return L
    lv = join(thrice(more, SP), "Lv2"); lv.parent = base
    for k, (o, l) in seats.items():
        if l == 2: g = empty("Bench%d" % k); g.rotation_euler.z = o.parent.rotation_euler.z; g.parent = lv; o.parent = g
    # ---- level 3: two great wings of dark iron and silver rise behind the speaker, a carved raven between them
    L = [timber((0, .72, BALC), (0, .70, BALC+1.02), .20, .16, OAKD, (0, 1, 0), 2, cuts=1)]
    for s in (-1, 1): L += wing((s*.08, .66, BALC+.55), s, 1.28, 80, -2, 8, .27, SILVERL, "vc", (0, -1, 0), .42, "474c66")+[ball(.03, (s*.07, .52, BALC+1.18), "ice", detail=1, kind="glow_frost")]
    L += [ball(.17, (0, .64, BALC+1.13), lit("474c66", 1.4, .8), (1, 1.1, .95), 2), aim(cone(.085, .40, (0, 0, 0), lit("aeb6c6", 1.2, .7), 5, bevel=0), (0, .54, BALC+1.13), (0, -1, -.35))]
    l3 = join(L, "Lv3"); l3.parent = lv
    clip("idle", TI, idle, loop=True); clip("fire", TF, fire); shade_big(reach=.7, ao=.46); count_("raven_parliament", foot, lv); export("towers", "raven_parliament")
def scroll(w, h, c, seal, lines=4):
    """A parchment that hangs from its rod at the origin, facing -Y: ink in broad strokes, a wax seal, its end still rolled."""
    mb = MB(); N = 6; Y = [-.015*math.sin(math.pi*i/N)-.02*(i/N) for i in range(N+1)]; P = lambda x, i: V((x*w/2*(1-.04*math.sin(i*2.1)), Y[i], -h*i/N)); c = col(c)
    for i in range(N):
        for u in (1, -1): mb.face([p+V((0, -.006*u, 0)) for p in (P(-1, i), P(1, i), P(1, i+1), P(-1, i+1))], [mul(c, (1.02-.04*i)*(1 if u > 0 else .7))]*4, (0, -u, 0))
    R = random.Random(int(w*100))
    for j in range(lines): z = -h*(.16+.115*j); a, b = -w*.36, w*R.uniform(.12, .36); y = -.045; mb.face([(a, y, z), (b, y, z-.01), (b, y, z-.055), (a, y, z-.05)], "4a4560", (0, -1, 0))
    return [mb.obj(name="scroll"), tube([(-w/2-.07, 0, 0), (w/2+.07, 0, 0)], [.035, .035], lit(OAKL), 6), tube([(-w/2-.03, -.03, -h), (w/2+.03, -.03, -h)], [.055, .055], mul(c, .92), 7), aim(lathe([(.105, 0), (.110, .02), (.08, .035), (.07, .025), (0, .028)], color=lit(seal, 1.2, .9), sides=9, bevel=0), (w*.20, -.05, -h*.72), (0, -1, .05))]+[aim(cbox((.055, .012, .22), (0, 0, 0), seal, ch=0), (w*.20+x, -.045, -h*.74), (x*2, 0, -1)) for x in (-.04, .04)]
def parliament_trim(T):
    m = {}; W = lambda make: thrice(make, SP)
    def lamp_(i): p = V((.56, 4.02, 0)); return [tube([p+UP*TOP, p+V((.02, 0, 1.2)), p+V((-.01, .0, 2.02))], [.050, .040, .034], lit(OAK, 1.3), 6), collar(p+UP*.9, UP, .043, .07), lathe([(.13, 0), (.10, .03), (.11, .07)], p+UP*2.0, SILVER, 8, bevel=0, kind="metal"), lathe([(.085, 0), (.115, .12), (.075, .25)], p+UP*2.07, "ice", 8, bevel=0, kind="glow_frost"), lathe([(.24, -.05), (.235, -.02), (.10, .15), (.05, .19), (0, .32)], p+UP*2.33, lit(SILVER, 1.1, .7), 8, bevel=0)]
    m["A1"] = W(lamp_)
    def horn(i): p = V((-.36, 2.60, 1.50)); d = V((-1, .05, .30)).normalized(); return [aim(lathe([(.030, -.28), (.045, .0), (.075, .28), (.14, .46), (.25, .56), (.235, .56), (.10, .42), (0, .30)], color=lambda q, n: mul("d9a441", 1.25 if n.z > .2 else .85), sides=10, bevel=0, kind="metal"), p, d), collar(p, d, .046, .06, SILVER), timber((-.30, 2.60, 1.25), p, .06, None, OAKD, (0, 1, 0), 3, cuts=1), timber((-.62, 2.60, 1.10), p+d*.18-UP*.05, .05, None, OAKD, (0, 1, 0), 3, cuts=1)]
    m["B1"] = W(horn)
    o = scroll(.44, 1.42, "d8cfe6", "a8324a", 5); m["A2_Decree"] = put(o, (.38, -1.00, BALC-.02), (0, 0, 10))
    c = V((.56, -.16, BALC+.014)); R = random.Random(4); coin = lambda p, r=(0, 0, 0): place(lathe([(.060, 0), (.060, .020), (0, .022)], color=lit(SILVERL, 1.2, .75), sides=7, bevel=0, kind="metal"), p, r); L = [cbox((.40, .30, .24), c, lit(OAKL, 1.2), (0, 0, 24), .02), place(cbox((.40, .05, .26), (0, 0, 0), lit(OAK, 1.3), ch=.015), c+hx(.17, 114, .22), (-24, 0, 24))]+[strap(c+hx(k*.13, 24, .12), UP, .06, .32, .25, "iron", rot_(24), False) for k in (-1, 1)]+[coin(c+V((R.uniform(-.14, .14), R.uniform(-.09, .09), .24+.04*(i % 3))), (R.uniform(-28, 28), R.uniform(-28, 28), 0)) for i in range(11)]+[coin(c+V(p)) for p in ((-.10, -.26, 0), (.04, -.30, 0), (-.02, -.24, .02))]
    m["B2"] = L; c = V((-.64, .14, BALC+.014)); m["A3"] = [lathe([(.21, 0), (.22, .03), (.22, .11), (.16, .15), (.07, .17)], c, lit(SILVER, 1.25, .8), 12, bevel=0, kind="metal"), lathe([(.06, .16), (.05, .26), (.095, .36), (.11, .46), (.075, .55), (0, .58)], c, lit(OAK, 1.35), 9, bevel=0), lathe([(.225, .045), (.232, .05), (.232, .085), (.225, .09)], c, BLACK, 12, bevel=0), collar(c+UP*.25, UP, .050, .05, SILVERL)]
    def loud(i): y = 3.60; return put(raven(.70, i+40, HOODS[i][0], False, True, 14, 1.4, .8, HOODS[i][1]), (0, y, sag(y)+.055), (0, 0, 180+(-1)**i*24))
    m["B3"] = W(loud); return m
MAKE = dict(nine_black_bells=bells, raven_parliament=parliament)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(MAKE))
    for n in only: RND.seed(7); reset(); SIDES.clear(); MAKE[n]()
