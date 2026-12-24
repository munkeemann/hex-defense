"""High rock, snow, table tops and ice: the pillars of the ridges.   python art/build.py high.py [--only=cliff3_a,crag_*] [--shots]
Pieces for one side lie along an edge: the edge at y = +APO, x from -.5 to .5, +Y is out of the hexagon, z = 0 the pillar's top (or the seam they hang from).
Every side draws back at its ends, the same way in every variant: two sides of one pillar meet in a bevelled corner, two pillars in a dark seam. One course a level, so any pieces stack."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from land import *
HIGH = {}
def high(name, **k):
    def g(f): HIGH[name] = (f, k); return f
    return g
CO, EDGE = -.044, .145                 # how far a corner draws back, and how wide its bevel is
GRAN = ("928a8c", "8a8387", "9b9292"); PALE, DARK = "f3e9e4", "25212e"
def at(x, o, z):          # a point of a side: x along the edge (at its ends the lines of neighbouring sides meet), o out of the wall
    lim = (APO+o)/R3
    return (max(-lim, min(lim, x)) if abs(x) < .5 else math.copysign(lim, x), APO+o, z)
def block(m, a, b, z0, z1, o, c, R, hew=.013, bv=.030, top=False):
    """One hewn granite block, a < b along the edge: a calm face of two planes, corners worn wide and pale, a lit chamfer above; its underside is never seen."""
    ca, cb = a <= -.499, b >= .499; g = .006; x0, x3 = a if ca else a+g, b if cb else b-g; x1, x2 = (a+EDGE if ca else x0+.024), (b-EDGE if cb else x3-.024)
    f = R.uniform(.35, .65); zl, zr = z0+(z1-z0)*f, z0+(z1-z0)*min(.75, max(.25, f+R.uniform(-.12, .12))); k = R.uniform(-hew, hew); ko = o-.036; V_ = lambda x, oo, z: m.v(*at(x, oo, z)); F = lambda ids, cs: m.f(ids[::-1], cs[::-1], smooth=False)
    L, Q = [[V_(x, CO+d if e else ko, z) for d, z in ((-.022, z1), (0, z1-bv), (0, z0))] for x, e in ((x0, ca), (x3, cb))]; A, B = [[V_(x, oo, z) for oo, z in ((ko, z1), (o, z1-bv), (o+k, zm), (o-.006, z0+.016))] for x, zm in ((x1, zl), (x2, zr))]
    up, lo = lite(c, .10), dim(c, .24); seam, hi = mix(c, DARK, .85), mix(c, PALE, .52 if top else .30)
    F((A[1], A[2], B[2], B[1]), [up, c, c, up]); F((A[2], A[3], B[3], B[2]), [c, lo, lo, c]); F((A[0], A[1], B[1], B[0]), [hi if top else seam, hi, hi, hi if top else seam])
    for S, I, corner, left in ((L, A, ca, True), (Q, B, cb, False)):
        e = mix(c, PALE, .34) if corner else mix(c, DARK, .25); e2 = mix(c, PALE, .20) if corner else e
        for ids, cs in (((S[0], S[1], I[1], I[0]), [hi if top else seam, mix(e, hi, .5), hi, hi if top else seam]), ((S[1], S[2], I[3], I[2], I[1]), [e, dim(e2, .10), lo, c, up])): F(ids if left else ids[::-1], cs if left else cs[::-1])
def ends(m, zt, zb, c0="6b6472", c1=DARK):
    """Behind each corner the wall turns inwards: the dark seam between two pillars."""
    for s in (-1, 1):
        p, q, r, t = [m.v(*at(.5*s, o, z)) for o, z in ((CO, zt), (CO, zb), (-.16, zb), (-.16, zt))]; k = [mix(c0, c1, .30), mix(c0, c1, .45), c1, c1]; m.f((t, r, q, p) if s > 0 else (p, q, r, t), k[::-1] if s > 0 else k, smooth=False)
SEAMS = ((0, -.64, -1.44, -2.1), (0, -.82, -1.40, -2.1))          # three courses of uneven height, in two rhythms: one pillar keeps one all the way round
def cliff(seed, courses, seams, top=False, low=0.0):
    """courses: for each course from the top down the places of its upright joints; nearly every block is as wide as the pillar's side."""
    R = rng(seed); m = M(); c0 = GRAN[seed % 3]
    for i, J in enumerate(courses):
        X = [-.5]+list(J)+[.5]
        for a, b in zip(X, X[1:]): block(m, a, b, seams[i+1], seams[i]-(low if i == 0 else 0), R.uniform(-.008, .012) if b-a > .9 else R.uniform(-.018, .012), mix(c0, R.choice(("bfb2b0", "6a6474", "ab9890")), R.uniform(.04, .20)), R, top=top and i == 0)
    ends(m, -low, seams[-1]); m.obj()
for i, (n, C, S) in enumerate((("a", ((), (), ()), 0), ("b", ((), (), ()), 1), ("c", ((), (.14,), ()), 0), ("d", ((-.17,), (), ()), 1))): high("cliff3_"+n, ao=.30, reach=.12)(lambda i=i, C=C, S=S: cliff(11+i*4, C, SEAMS[S]))
for i, n in enumerate("ab"): high("cliffcap_"+n, ao=.26, reach=.12)(lambda i=i: cliff(60+i*5, (((), (-.20,))[i],), (0, -LEVEL), True, .052))
# ------------------------------------------------------------------ tops: two or three broad cracks, a bright bevelled rim
def rimline(e=.075, r=.995):
    out = []
    for k in range(6):
        p = [Vector((math.cos(rad(60*j)), math.sin(rad(60*j))))*r for j in (k-1, k, k+1)]; c = p[1]; out += [c+(p[0]-c).normalized()*e, c+(p[2]-c).normalized()*e]
    return [[p, True] for p in out]
def near_edge(poly, t):
    best = (9, 0, 0)
    for i, (a, _) in enumerate(poly):
        b = poly[(i+1) % len(poly)][0]; d = b-a; f = max(.08, min(.92, (t-a).dot(d)/max(1e-9, d.dot(d)))); q = (a+d*f-t).length
        if q < best[0]: best = (q, i, f)
    return best
def split(polys, P_, Q_, R, wob=.06, bends=2):
    """Breaks the plate that holds both points along a crooked line between the places on its edge nearest to them."""
    P_, Q_ = Vector(P_), Vector(Q_); k = min(range(len(polys)), key=lambda i: near_edge(polys[i], P_)[0]+near_edge(polys[i], Q_)[0]); poly = polys.pop(k); n = len(poly)
    (_, i, f), (_, j, g) = near_edge(poly, P_), near_edge(poly, Q_)
    if i > j: i, f, j, g = j, g, i, f
    A = poly[i][0].lerp(poly[(i+1) % n][0], f); B = poly[j][0].lerp(poly[(j+1) % n][0], g); s = Vector((-(B-A).y, (B-A).x)).normalized(); path = [A.lerp(B, q/(bends+1))+s*(wob*R.uniform(.45, 1)*(1 if q % 2 else -1)) for q in range(1, bends+1)]
    polys.append([[A, poly[i][1]]]+[poly[q] for q in range(i+1, j+1)]+[[B, False]]+[[p, False] for p in path[::-1]])
    polys.append([[B, poly[j][1]]]+[poly[q % n] for q in range(j+1, i+n+1)]+[[A, False]]+[[p, False] for p in path])
def inset_(poly, wf):
    """Moves every edge inwards by wf(is it the rim)."""
    n = len(poly); out = []
    for i in range(n):
        p = poly[i][0]; d0, d1 = (p-poly[i-1][0]).normalized(), (poly[(i+1) % n][0]-p).normalized(); n0, n1 = Vector((-d0.y, d0.x)), Vector((-d1.y, d1.x)); u, v = wf(poly[i-1][1]), wf(poly[i][1]); det = n0.x*n1.y-n0.y*n1.x
        q = (n0+n1).normalized()*max(u, v) if abs(det) < .25 else Vector(((u*n1.y-v*n0.y)/det, (v*n0.x-u*n1.x)/det)); w = max(u, v)*1.9; out.append(p+(q if q.length <= w or w == 0 else q*(w/q.length)))
    return out
def plates(seed, breaks, tones, light, dark, gap=.004, bev=.014, rimw=.056, rimz=.040, tip=.006, foot=.100, back=.030, rimc=.30):
    R = rng(seed); m = M(); polys = [rimline()]
    for b in breaks: split(polys, b[0], b[1], R, bends=b[2] if len(b) > 2 else 2)
    for k, poly in enumerate(polys):
        n = len(poly); c = mix(tones[k % len(tones)], "ffffff" if R.random() < .5 else "000000", R.uniform(0, .05)); gx, gy = R.uniform(-tip, tip), R.uniform(-tip, tip); rim = [poly[i][1] or poly[i-1][1] for i in range(n)]
        T, A, F_ = inset_(poly, lambda r: rimw if r else gap+bev), inset_(poly, lambda r: 0 if r else gap), inset_(poly, lambda r: back if r else gap); q = sum(T, Vector((0, 0)))/n
        t = [m.v(p.x, p.y, -.004+gx*p.x+gy*p.y-(tip*.6 if not rim[i] else 0)) for i, p in enumerate(T)]; a = [m.v(p.x, p.y, -rimz if rim[i] else -.030) for i, p in enumerate(A)]; w = [m.v(p.x, p.y, -foot if rim[i] else -.085) for i, p in enumerate(F_)]
        cs = [mix(c, light, R.uniform(0, .10)) if rim[i] else dim(c, .07) for i in range(n)]; ctr = m.v(q.x, q.y, .002+gx*q.x+gy*q.y)
        for i in range(n): m.f((ctr, t[i], t[(i+1) % n]), [c, cs[i], cs[(i+1) % n]])
        for i in range(n):
            j = (i+1) % n; e = poly[i][1]; up, dn = (mix(c, light, rimc), mix(c, light, rimc*.72)) if e else (mix(c, dark, .10), mix(c, dark, .60)); m.f((t[i], a[i], a[j], t[j]), [up, dn, dn, up], smooth=False)
            if e: m.f((a[i], w[i], w[j], a[j]), [mix(c, dark, .25), mix(c, dark, .7), mix(c, dark, .7), mix(c, dark, .25)], smooth=False)
    m.f(lay(m, hexring(.93, 1), -.034), mix(tones[0], dark, .66)); return m, R
CRACKS = ([((-.85, .35), (.80, -.42)), ((.05, .0), (.30, .85), 1), ((.30, -.1), (.10, -.86), 1)], [((-.45, .80), (-.30, -.86)), ((-.35, .05), (.95, .20), 1)], [((-.70, -.62), (.62, .72), 2), ((-.1, .0), (-.80, .45), 1), ((.2, .2), (.72, -.52), 1)])
TOPC = ("8f878e", "878089", "989095")
for i, n in enumerate("def"):
    def f(i=i):
        m, R = plates(70+i*3, CRACKS[i], TOPC, "f6ece6", DARK)
        for x, y, r in scatter(R, 1, .024, .040, lambda x, y, r: inhex(x, y, .13) and not inhex(x, y, .30)): stone(m, x, y, 0, r, R, R.choice(("bfb6ba", "958e98")), .6)
        m.obj()
    high("crag_"+n, ao=.22, reach=.12)(f)
# ------------------------------------------------------------------ table tops: golden brown slabs on grey pillars, and what the rain washed down under their rim
MOORC = ("a5824a", "9d7b48", "ab8a52"); MOORD = "4a3018"
MCR = ([((-.88, .20), (.40, -.84))], [((-.55, .75), (.86, -.05), 3)], [((.60, .75), (.05, -.86), 2)])
for i, n in enumerate("abc"):
    def f(i=i): m, R = plates(90+i*3, MCR[i], MOORC, "f0d49a", MOORD, gap=.003, bev=.012, rimw=.036, rimz=.026, tip=.004, rimc=.30); m.obj()
    high("moor_"+n, ao=.20, reach=.12)(f)
def moorlip(seed):
    """The slab's thick broken edge, and dark tongues of weather down the grey face."""
    R = rng(seed); m = M(); j = R.uniform(-.2, .2); V_ = lambda x, o, z: m.v(*at(x, o, z))
    for a, b in ((-.5, j), (j, .5)):
        c = mix(R.choice(MOORC), "6d4426", R.uniform(.12, .30)); o = R.uniform(.022, .040); zb = -R.uniform(.125, .165); X = [a if a < -.49 else a+.005, a+(.09 if a < -.49 else .022), b-(.09 if b > .49 else .022), b if b > .49 else b-.005]
        O = [-.028 if a < -.49 else o-.024, o, o, -.028 if b > .49 else o-.024]; rows = [[V_(x, q-.030, -.018) for x, q in zip(X, O)], [V_(x, q, -.048) for x, q in zip(X, O)], [V_(x, q-.004, (zb if 0 < k < 3 else -.135)) for k, (x, q) in enumerate(zip(X, O))], [V_(x, -.06, (zb if 0 < k < 3 else -.135)-.012) for k, x in enumerate(X)]]
        for r, (p, q) in enumerate(zip(rows, rows[1:])):
            for k in range(3): cu, cd = ((mix(c, "f3cf90", .5), mix(c, "f3cf90", .34)), (c, mix(c, "4e2f1c", .30)), (mix(c, MOORD, .7), col(MOORD)))[r]; m.f((p[k+1], q[k+1], q[k], p[k]), [cu, cd, cd, cu], smooth=False)
    x = -.44
    while x < .42:
        w = R.uniform(.035, .085); L = R.choice((.16, .26, .40, .52))*R.uniform(.8, 1.2); s = R.uniform(-.012, .012); g = "877f8a"; d = mix(R.choice(("5a4a4c", "64524e", "55464a")), g, .30)
        p = [V_(x, .034, -.135), V_(x+.008+s, .034, -.13-L*.6), V_(x+w/2+s, .033, -.13-L), V_(x+w-.008+s, .034, -.13-L*.66), V_(x+w, .034, -.135)]; m.f(p[::-1], [d, mix(d, g, .55), g, mix(d, g, .45), d], smooth=False); x += w+R.uniform(.012, .10)
    m.obj()
high("moorlip_a", ao=.15, reach=.06)(lambda: moorlip(120))
# ------------------------------------------------------------------ snow: one smooth blanket over all cells of a height, a thick round lip where it ends
SZ = .10; SN, SS = "f7f9fd", "bccbe6"
def blanket(z, c):
    """A hexagon of soft ground, always laid without a turn: the ground shader lifts its corners (High.swell) and shades it by its place in the world."""
    m = P(True); r1 = lay(m, hexring(1.004, 2), z); r2 = lay(m, hexring(.56, 1), z); ctr = m.v(0, 0, z)
    for k in range(6): a, b, d = r1[2*k], r1[2*k+1], r1[(2*k+2) % 12]; p, q = r2[k], r2[(k+1) % 6]; m.f((p, a, b), c); m.f((p, b, q), c); m.f((q, b, d), c); m.f((ctr, p, q), c)
    m.obj()
high("snowflat_a", ao=0, soft=1.0)(lambda: blanket(SZ, SN))
def snowlip(seed):
    """The rounded edge of a thick blanket; it hangs over in one slow wave, with a family of pale icicles or two."""
    R = rng(seed); m = M(); N = 8; T = [2*k/N-1 for k in range(N+1)]; ph = R.uniform(0, 6); q = [win(t, .5) for t in T]
    hang = [.175+w*(.055*math.sin(t*2.7+ph)+.045) for t, w in zip(T, q)]; fat = [(1-.16*(1-w)**2)*(1+w*.07*math.sin(t*2.3+ph)) for t, w in zip(T, q)]
    prof = [(0, SZ, SN), (.075, SZ-.010, "fbfcff"), (.130, SZ-.060, "f7f9fe"), (.150, -.040, "eef2fb"), (.128, None, "d9e2f3"), (.020, None, "a9bcdf")]; rows = []
    for k, (o, z, c) in enumerate(prof): rows.append([m.v(*at(t*.5, o*f if o > 0 else o, z if z is not None else -h-(0, .012)[k-4])) for t, f, h in zip(T, fat, hang)])
    for k, (a, b) in enumerate(zip(rows, rows[1:])): m.strip(a[::-1], b[::-1], prof[k][2], prof[k+1][2], closed=False)
    for x0 in ((-.24, .22) if seed % 2 else (.06,)):          # the longest in the middle
        for j in range(3):
            x = x0+(j-1)*R.uniform(.05, .075); k = min(N, max(0, int(round((x+.5)*N)))); L = R.uniform(.13, .24)*(1.3 if j == 1 else .7); r = .020+L*.06; z = -hang[k]+.012; o = .085*fat[k]; p = [m.v(x+math.cos(a)*r, APO+o+math.sin(a)*r, z) for a in (.5, 2.6, 4.7)]; b = m.v(x, APO+o-.004, z-L)
            for u in range(3): m.f((p[(u+1) % 3], p[u], b), ["e6eef9", "e6eef9", "cfdcf0"])
    m.obj()
for i, n in enumerate("ab"): high("snowlip_"+n, ao=0)(lambda i=i: snowlip(140+i))
# ------------------------------------------------------------------ the glacier: one tilted bowl of pale ice; its facets are cut by the ground shader, over all hexagons alike
ICEC = ("d3ebee", "c8e4ea", "dcf0f2")
high("ice_a", ao=0, soft=1.0)(lambda: blanket(.05, ICEC[0]))
def icewall(seed):
    """The glacier's broken front, three levels high: a few tall smooth facets under a round lip."""
    R = rng(seed); m = M(); X = (-.5, -.16, .20, .5); O = (-.010, .050, .018, -.010); rows = [[m.v(*at(x, o+d, z)) for x, o in zip(X, O)] for d, z in ((-.10, .050), (.0, .012), (.02, -.10))]
    rows += [[m.v(*at(x, o+(0 if abs(x) == .5 else R.uniform(-.02, .05)), z*(1 if abs(x) == .5 else R.uniform(.8, 1.2)))) for x, o in zip(X, O)] for z in (-.95,)]+[[m.v(*at(x, o, -2.1)) for x, o in zip(X, O)]]
    cs = ("e8f4f6", "f0f8fa", "dfecf0", "cddfe7", "b6cbd8")
    for r, (a, b) in enumerate(zip(rows, rows[1:])):
        for k in range(3): t = (0, .10, .04)[k]; m.f((a[k+1], b[k+1], b[k], a[k]), [mix(cs[r], "8fb4c6", t), mix(cs[r+1], "8fb4c6", t), mix(cs[r+1], "8fb4c6", t+.05), mix(cs[r], "8fb4c6", t)], smooth=False)
    ends(m, 0, -2.1, "b4d2de", "7fa8bc"); m.obj()
high("icewall_a", ao=0)(lambda: icewall(170))
# ------------------------------------------------------------------ the brown foot of grey walls, and what fell from them
def rust(seed):
    """Three thick beds of brown stone, each with a lit upper edge."""
    R = rng(seed); m = M(); X = (-.5, -.18, .16, .5); cols = ("7a452c", "5b3021", "84502f"); Z = [[z+(0 if abs(x) == .5 else R.uniform(-.035, .035)) for x in X] for z in (.0, -.23, -.46)]+[[-.72]*4]; last = [m.v(*at(x, -.10, .035)) for x in X]; back = 1
    for i, (c, o) in enumerate(zip(cols, (.068, .042, .076))):
        E = [o+(0 if abs(x) == .5 else R.uniform(-.010, .012)) for x in X]; a, b, d = [[m.v(*at(x, e+q, z+w)) for x, e, z in zip(X, E, ZZ)] for q, w, ZZ in ((min(-.024, back-o), .006, Z[i]), (0, -.034, Z[i]), (-.006, .004, Z[i+1]))]; back = o-.024; hi = mix(c, "ffc98c", .30)
        if i == 0: m.strip(last[::-1], a[::-1], "5d4032", hi, closed=False, smooth=False)
        m.strip(a[::-1], b[::-1], mix(hi, c, .2), hi, closed=False, smooth=False); m.strip(b[::-1], d[::-1], c, mix(c, "1f110c", .55), closed=False, smooth=False)
    m.obj()
high("rust_a", ao=.22, reach=.10)(lambda: rust(200))
for i, n in enumerate("cd"):
    def f(i=i):
        """Blocks that broke out of the wall and lie at its foot."""
        R = rng(210+i); o = []
        for x, d, s, t in (((-.22, .17, .27, 14), (.16, .13, .21, -24), (.02, .36, .13, 40)) if i == 0 else ((.20, .19, .30, -12), (-.18, .12, .19, 28), (-.34, .30, .11, 5))):
            c = mix(GRAN[R.randint(0, 2)], "ffffff", R.uniform(0, .08)); s *= 1.15; w = [Vector((sx*s*.62*R.uniform(.72, 1.1)*(1 if z == 0 else R.uniform(.62, .95)), sy*s*.52*R.uniform(.72, 1.1)*(1 if z == 0 else R.uniform(.62, .95)), z*s*R.uniform(.55, 1.0))) for z in (0, 1) for sx in (-1, 1) for sy in (-1, 1)]+[Vector((R.uniform(-.2, .2)*s, R.uniform(-.2, .2)*s, s*R.uniform(.85, 1.05)))]
            o.append(place(hull(w, lambda c_, n_, c=c: mix(c, PALE, max(0, n_.z)*.40) if n_.z > .2 else dim(c, .08*(1-n_.z)), s*.07), (x, APO-d-s*.1, -.03), (0, 0, t)))
        m = M(); [stone(m, R.uniform(-.4, .4), APO-R.uniform(.28, .48), 0, R.uniform(.03, .055), R, R.choice(GRAN), .7) for _ in range(3)]; m.obj(); return o
    high("scree_"+n, ao=.45, reach=.2, ground=True)(f)
# ------------------------------------------------------------------
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), ["*"]); only = [k for k in HIGH if any(k == o or (o.endswith("*") and k.startswith(o[:-1])) for o in only)]
    for n in only: reset(); f, k = HIGH[n]; f(); finish_land(n, **k)
