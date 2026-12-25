"""The harbour fort of the Tide Admiral, his castle in four ranks, and the old flagship he lives in as an ally, in four levels. Pale coral stone, wreck timbers, turquoise shells, pearl, brass; water only where walls hold it.
    python art/build.py castle_admiral.py [--only=castle,seat] [--shots] [--draft]          -> game/assets/towers/castle_admiral.glb, seat_admiral.glb
    --shots: art/shots/ca_<castle|seat>_<rank>_<d|n>.png, all ranks in the same frame, by day and by night; --draft: rough contact shade
Every part hangs under a node R<from>_<to>: it is there while from <= rank <= to. The castle stands on the flower of seven hexagons, the gate on the one at +Y; the tide basin at 30 degrees, the lighthouse at 210.
Rank 1: a wrecked ship turned keel up is his hall, a fire on a stump of a tower, a rowing boat in the basin. 2: the hull stands on a stone storey, a true lighthouse, a gate of two whale ribs, a tower under a conch.
3: a round hall under a dome of glass before one great scallop, four towers. 4: a second dome over it with a pearl, the light at its highest, and a whale carved of blue stone that sleeps round all of it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import castle_tollkeeper as ct
from castle_tollkeeper import V, UP, MB, mul, mix, col, hx, add, attempt, stick, masonry, many, four, lathe, tube, ball, place, at_ang, aim, join, pivot, empty, pennant, clip, pose, shot, export, reset, RND, spare, strip_down, small_door, door, pane, footing, shapes, TOP, B, NODES, BAD, FL, bpy, bmesh, math, random, cbox, cprism, torus
CORAL, CORALD, PEARL, PEARLD = "f2d5c5", "c79c90", "faf1e4", "d9cdc4"          # his stone, and what shines on it
TQ, TQL, TQD, SEA, SEAD = "1fa7a4", "5fd6cb", "11737c", "1c4f7c", "143656"; SHELLS = ("1fa7a4", "2bb8b0", "17939a", "36c6b8", "1a9fa8")
BRASS, BRASSL, BRASSD = "e0a83e", "ffdc86", "9a6c26"; SHELL = "f2745c"; RED, REDL = "ea6a55", "ff9d84"          # brass; living coral
GLASS, GLASSL = "a8f0ee", "f2fffc"; WATER, WATERL = "2fb3c4", "b9f2ee"; OAK, OAKD, OAKL = "8a674e", "5d4436", "b8946f"
ct.STONE, ct.STONED = CORAL, CORALD; ct.OAK, ct.OAKD, ct.OAKL = OAK, OAKD, OAKL; ct.PLASTER = "efe2d2"; ct.SILVER, ct.SILVERL, ct.TARN = "ecdcb8", "fff3d2", BRASSD; ct.VIOLET, ct.VIOLETL, ct.VIOLETD = TQ, TQL, TQD; ct.DARK = "123a44"
T = 6.4
def wall(P0, P1, z0, z1, rows, bw=.26, seed=1, **k): return masonry(P0, P1, z0, z1, rows, bw, seed, c=k.pop("c", CORAL), low=k.pop("low", CORALD), **k)
def drum(R0, R1, z0, z1, rows, n=1, seed=1, sides=8, **k): return many(R0, R1, z0, z1, rows, n, seed, sides, c=k.pop("c", CORAL), low=k.pop("low", CORALD), **k)
# ================================================================ what the sea makes
def conch(R, z, h, sides=14, rows=15, whorls=3.6, seed=1, c=TQ, tip=.12, tang=0):
    """A roof grown like a sea snail: whorls that swell between two seams and climb to a point. ~420 triangles."""
    mb = MB(); d = hx(1, tang); Q = random.Random(seed)
    def pt(i, j):
        t = j/rows; a = 360*i/sides; u = (t*whorls-i/sides) % 1; env = R*(1-t)**.86; sw = .80+.27*math.sin(math.pi*u)**.7; return hx(max(.0, env*sw), a+seed*31, z+h*(t**1.08))+d*tip*t*t, u, t
    def cc(u, t): q = mix(PEARL, c, min(1, max(0, (u-.10)/.16))); q = mix(q, TQL, .55*max(0, u-.55)); return mul(mix(q, PEARL, max(0, t-.80)*3.5 if t < 1 else .8), .72+.42*math.sin(math.pi*u)**.6)
    for j in range(rows):
        for i in range(sides):
            q = [pt(i, j), pt(i+1, j), pt(i+1, j+1), pt(i, j+1)]
            # one seam for the last side: its fraction runs on from the one before it
            mb.face([p[0] for p in q], [cc(p[1], p[2]) for p in q], hx(1, 360*(i+.5)/sides+seed*31, .35))
    top = V((0, 0, z+h))+d*tip; return [spare(mb.obj(name="conch")), lathe([(R*1.02, z-.05), (R*1.05, z+.0), (R*.80, z+.03)], color=lambda p, n: mul(PEARL, 1.0 if n.z > -.2 else .7), sides=sides, bevel=0), lathe([(.045, -.09), (.050, -.02), (.020, .02), (.046, .07), (.018, .12), (0, .27)], top, BRASSL, 6, bevel=0, kind="metal")]
def fluted(P, n=12, deep=.12, c1=PEARL, c2=TQ, spin=0.0, at=(0, 0, 0)):
    """A dome with the ribs of a cockle: P = [(radius, z)], every second edge lies `deep` further in."""
    mb = MB(); N = 2*n
    for (r0, z0), (r1, z1) in zip(P, P[1:]):
        for i in range(N):
            f = lambda r, k: r*(1-deep if k % 2 else 1); a, b = 360*(i+spin)/N, 360*(i+1+spin)/N; q = [hx(f(r0, i), a, z0), hx(f(r0, i+1), b, z0), hx(f(r1, i+1), b, z1), hx(f(r1, i), a, z1)]; m = lambda k: mix(c1, c2, .92 if k % 2 else .06); s = 1.05 if i % 2 else .90; mb.face([p+V(at) for p in q], [mul(m(i), s), mul(m(i+1), s), mul(m(i+1), s*1.08), mul(m(i), s*1.08)], hx(1, (a+b)/2, .3))
    return spare(mb.obj(name="fluted"))
def scallop(r=.2, n=7, open_=200, rows=2, dish=.22, c1=PEARL, c2=TQ, th=.05, rim=None, seed=0):
    """A scallop that stands on its hinge at the origin, its hollow towards +Y: ribs like a fan, a wavy edge. 8*n*rows triangles and its rim."""
    mb = MB(); N = 2*n; K = [i/rows for i in range(rows+1)]
    def pt(i, k, back):
        a = math.radians(90+open_/2-open_*i/N); q = r*(.12+.88*k)*(1 if i % 2 else .915 if k == 1 else .97); e = 1-.16*abs(math.cos(a))**3; y = dish*r*k*k*1.1+(.055*r*k if i % 2 else 0); return V((q*math.cos(a)*e, y-(th if back else 0), q*math.sin(a)+.10*r))
    for i in range(N):
        for k0, k1 in zip(K, K[1:]):
            for back in (0, 1):
                q = [pt(i, k0, back), pt(i+1, k0, back), pt(i+1, k1, back), pt(i, k1, back)]; s = (1.08 if i % 2 else .84); g = lambda k, j: mul(mix(c1, c2, min(1, .10+.80*k*k*(1.0 if j % 2 == 0 else .62))), s*(1 if not back else .82)); mb.face(q, [g(k0, i), g(k0, i+1), g(k1, i+1), g(k1, i)], (0, -1 if back else 1, 0))
        a, b = pt(i, 1, 0), pt(i+1, 1, 0); mb.face((a, b, pt(i+1, 1, 1), pt(i, 1, 1)), mul(rim or c2, 1.15), (a+b)/2)
    L = [spare(mb.obj(name="scallop"))]
    if rim: L.append(tube([pt(i, 1, 0)+V((0, -th/2, 0)) for i in range(N+1)], [r*.018+.008]*(N+1), rim, 4, "metal"))
    return L+([lathe([(r*.13, 0), (r*.16, r*.06), (r*.10, r*.15)], (0, -th/2, 0), c1, 6, bevel=0)] if r > .25 else [])
def glass(R, z, h, n=10, rows=4, seed=1, base=True, lit=False):
    """A dome of glass in brass: every pane takes the sky a little differently. ~230 triangles."""
    Q = random.Random(seed); mb, mt, gl = MB(), MB(), MB(); P = lambda i, j: hx(R*math.cos(math.pi/2*j/rows)**.86, 360*i/n, z+h*math.sin(math.pi/2*j/rows))
    for j in range(rows):
        for i in range(n):
            a, b = 360*i/n, 360*(i+1)/n; u = Q.uniform(-.12, .16); f = lambda t: mul(mix(mix(TQL, GLASS, .45+.5*t), GLASSL, max(0, min(1, .20+t*.60+u))), 1.0); q = (P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)); mid = hx(1, (a+b)/2, .4+j*.4)
            if lit and j == 0: gl.face(q, "gold", mid)
            else: mb.face(q, [f(j/rows), f(j/rows), f((j+1)/rows), f((j+1)/rows)], mid)
        for i in range(n): o = hx(.016, 360*i/n); stick(mt, P(i, j)+o, P(i, j+1)+o, .040, .032, BRASS, up=hx(1, 360*i/n), ends=False)
        if j: [stick(mt, P(i, j), P(i+1, j), .024, .026, BRASSD, ends=False) for i in range(n)]
    L = [spare(mb.obj(name="glass")), mt.obj("metal", "ribs"), *([gl.obj("glow_window")] if lit else []), lathe([(.06, -.03), (.085, .02), (.05, .07), (.025, .10)], (0, 0, z+h), BRASS, 8, bevel=0, kind="metal")]
    if base: L.append(lathe([(R*1.0, z-.07), (R*1.07, z-.05), (R*1.07, z+.02), (R*.97, z+.05)], color=lambda p, m: mul(BRASS, 1.25 if m.z > .3 else .9), sides=n*2, bevel=0, kind="metal"))
    return L
def coral(h=.4, seed=1, c=RED, r=.035, n=4, sides=5):
    """A branch of living coral."""
    R = random.Random(seed); L = []; f = lambda p, m: mix(c, REDL, max(0, min(1, p.z/h*.8)))
    for i in range(n):
        a = 360*i/n+R.uniform(-25, 25); k = R.uniform(.7, 1.0); w = R.uniform(.22, .42)*h; p = [V((0, 0, 0)), hx(w*.35, a, h*k*.40), hx(w*.8, a+14, h*k*.72), hx(w*.85, a+22, h*k)]; L.append(tube(p, [r, r*.85, r*.72, r*.50], f, sides)); L.append(tube([p[1], p[1].lerp(p[2], .5)+hx(w*.42, a+75, h*.10), p[1]+hx(w*.75, a+80, h*.34)], [r*.7, r*.62, r*.42], f, sides))
    return L
def barnacles(P, R=None, s=.06):
    """[(point, outward)]"""
    R = R or random.Random(3); L = []
    for p, n in P: k = s*R.uniform(.7, 1.3); L.append(aim(lathe([(k, -.01), (k*.72, k*.65), (k*.34, k*.55)], color=lambda q, m: mul("e9dcc2", .45 if m.z > .8 or q.xy.length < k*.4 else 1.0), sides=6, bevel=0), p, n))
    return L
def cloth(w=.32, h=.74, seed=1):
    """Turquoise cloth with a pearl hem, on it a small scallop."""
    return ct.banner(w, h, seed, False)+[place(o, (0, .088, -h*.66)) for o in scallop(w*.36, 4, 170, 1, 0, PEARL, "bfeee6", .012)]
def flat_ray(k=.5, seed=1):
    """One of the small rays that follow him, on the wing, facing +Y. ~40 triangles."""
    mb = MB(); P = {"n": (0, .42, .02), "h": (.16, .40, 0), "w": (.95, -.18, .26), "b": (.22, -.36, 0), "t": (0, -.46, .02), "m": (0, .02, .14), "q": (.52, .02, .11)}; p = lambda n, s: V((P[n][0]*s*k, P[n][1]*k, P[n][2]*k)); c = {"n": TQ, "h": TQ, "w": GLASSL, "b": SEA, "t": SEA, "m": SEA, "q": TQL}
    for s in (1, -1):
        for F in (("m", "n", "h"), ("m", "h", "q"), ("h", "w", "q"), ("q", "w", "b"), ("m", "q", "b"), ("m", "b", "t")): mb.face([p(n, s) for n in F], [c[n] for n in F], UP)
        mb.face([p(n, s)-UP*.03*k for n in ("n", "h", "w", "b", "t")], PEARL, -UP); mb.face((p("h", s), p("h", s)+V((s*.05*k, .20*k, -.05*k)), p("n", s)), SEA, UP)
    return [mb.obj(name="ray"), tube([(0, -.44*k, .02*k), (0, -.85*k, .06*k), (.05*k, -1.30*k, .16*k)], [.035*k, .022*k, 0], SEA, 4)]
def rope(mb, a, b, sag=.10, n=5, w=.030, c="d9c08c"):
    a, b = V(a), V(b); at = lambda t: a.lerp(b, t)-UP*sag*4*t*(1-t); [stick(mb, at(i/n), at((i+1)/n), w, c=mul(c, .85+.3*(i % 2)), ends=False) for i in range(n)]
def hull(l, w, h, z, seed=1, rows=6, n=11, sheer=.16, patch=4, c=(OAK, "7a5b46", "9a765a", "6e5244"), keel=TQD, up=True):
    """A wreck keel up (the house of whoever has lost his ship): planks along its length, each its own grey, some mended with new wood; the keel is its ridge. Its bow is +X. Returns the pieces and a function (t along, u round) -> (point, outward)."""
    R = random.Random(seed); mb = MB(); wd = lambda t: (w/2)*max(.02, (1-abs(2*t-1)**(3.4 if t < .5 else 2.2)))**(.42 if t < .5 else .62); ht = lambda t: h*(1+sheer*(2*t-1)**2+(.10 if t > .85 else 0)*(t-.85)/.15)
    def pt(t, u, out=0.0):          # u: -1 gunwale on one side, 0 keel, 1 the other
        s = 1 if u >= 0 else -1; q = abs(u); a = math.pi/2*(1-q); y = wd(t)*math.cos(a)**.74*s; zz = ht(t)*math.sin(a)**.86; x = (t-.5)*l; nn = V((0, s*math.cos(a)*1.2, math.sin(a)+.15)).normalized(); return V((x, y, z+zz))+nn*out
    X = [i/n for i in range(n+1)]
    for s in (1, -1):
        for j in range(rows):
            u0, u1 = 1-j/rows, 1-(j+1.18)/rows; u1 = max(0, u1); J = [0]+sorted(R.sample(range(1, n), 2+j % 2))+[n]
            for a, b in zip(J, J[1:]):
                cc = mul(R.choice(c), R.uniform(.88, 1.14)); cc = mix(cc, "d8c3a0", .55) if R.random() < .16 else cc; e = R.uniform(.012, .030)
                for i in range(a, b): q = (pt(X[i], s*u0, e+.018), pt(X[i+1], s*u0, e+.018), pt(X[i+1], s*u1, e-.004), pt(X[i], s*u1, e-.004)); mb.face(q, [mul(cc, .78), mul(cc, .78), mul(cc, 1.12), mul(cc, 1.12)], pt(X[i], s*(u0+u1)/2, 1)-pt(X[i], s*(u0+u1)/2)); mb.face((q[0], q[1], pt(X[i+1], s*u0, -.01), pt(X[i], s*u0, -.01)), mul(cc, .45), -UP)
    for t in (0, 1): P = [pt(t, 1-2*k/8) for k in range(9)]; mb.face(P, mul(OAKD, .8), (1 if t else -1, 0, 0))
    k_ = [pt(x, 0, .02) for x in X]; [stick(mb, a, b, .085, .10, keel) for a, b in zip(k_, k_[1:])]; stick(mb, k_[-1]+V((-.05, 0, .02)), pt(1, .0, .02)+V((.22, 0, .12)), .08, .11, keel)
    for i in range(1, n, 3):          # ribs laid on it outside, as a house needs them
        for s in (1, -1): K = [pt(X[i], s*u, .045) for u in (1, .72, .44, .16, 0)]; [stick(mb, p, q, .055, .035, OAKD, up=(p+q)/2-V((p.x, 0, z)), ends=False) for p, q in zip(K, K[1:])]
    return [mb.obj(name="hull")], (lambda t, u: (pt(t, u), (pt(t, u, 1)-pt(t, u)).normalized()))
def lean(o, p, n, up=0.0): return place(o, V(p)+V(n)*up, (0, 0, math.degrees(math.atan2(n[1], n[0]))-90))
def water(r, z, sides=12, seed=1):
    """A still basin: a pale rim of light on the edge, deep in the middle."""
    R = random.Random(seed); mb = MB(); Q = [hx(r, 360*i/sides, z) for i in range(sides)]; I = [hx(r*.62, 360*(i+.5)/sides, z) for i in range(sides)]
    for i in range(sides): j = (i+1) % sides; mb.face((Q[i], Q[j], I[i]), [WATERL, WATERL, WATER], UP); mb.face((Q[j], I[j], I[i]), [WATERL, WATER, WATER], UP); mb.face((I[i], I[j], V((0, 0, z))), [WATER, WATER, mul(SEA, 1.25)], UP)
    for _ in range(3): a = R.uniform(0, 360); p = hx(r*R.uniform(.2, .55), a, z+.006); d = hx(.10, a+90); e = hx(.012, a); mb.face((p-d, p+e, p+d, p-e), GLASSL, UP)
    return spare(mb.obj(name="water"))
# ================================================================ the castle
LIGHT, T2, T3, T4, BAY, GATE = 210, 330, 150, 270, 30, 90
def ground(shape="flower", bare=False): return ct.slate_ground(shape, bare=bare, c="cfc0b2")
def curtain(a, seed):
    """Coral stone between the outer hexagons at a and a+60: a sea wall at first, from rank 2 on a rampart with small scallops for teeth."""
    p, q = hx(3**.5, a), hx(3**.5, a+60); u = (q-p).normalized(); n = V((u.y, -u.x, 0)); p, q = p+u*(.42 if a != 90 else .86), q-u*(.42 if a != 30 else .86); p, q = (p+u*.24, q) if a == 30 else (p, q-u*.24) if a == 330 else (p, q); L = (q-p).length; R = random.Random(seed); xy = lambda v: (v.x, v.y); m = max(2, round(L/.36))
    out = [xy(v) for v in (p+n*.14, q+n*.14, q-n*.14, p-n*.14)]; add((1, 4), wall(out, out, TOP-.03, .44, 2, .32, seed)); add((2, 4), wall(out, out, .43, .95, 2, .32, seed+9))
    for g, z, w, c in (((1, 1), .44, .36, OAKL), ((2, 4), .93, .38, PEARL)):          # driftwood on the low wall, pearl on the high one
        mb = MB()
        for i in range(m): stick(mb, p.lerp(q, i/m+.010)+UP*(z+.026), p.lerp(q, (i+1)/m-.010)+UP*(z+.026+R.uniform(-.014, .014)), w, .055, mul(c, R.uniform(.88, 1.04)))
        add(g, mb.obj(name="coping"))
    N = max(2, round(L/.42)); ang = math.degrees(math.atan2(u.y, u.x))
    for i in range(N): add((2, 4), [place(o, p.lerp(q, (i+.5)/N)+n*.05+UP*.945, (R.uniform(-5, 5), 0, ang+180)) for o in scallop(.215, 3, 190, 1, .10, PEARL, TQ if i % 2 else TQL, .055)])
    if a in (330, 270, 210): mb = MB(); add((1, 1), [cprism([(-.05, 0), (.05, 0), (.04, .62), (-.04, .62)], .09, p.lerp(q, t)+n*.20, OAKD, (0, 0, ang), .015) for t in (.2, .8)]); rope(mb, p.lerp(q, .2)+n*.20+UP*.58, p.lerp(q, .8)+n*.20+UP*.58, .14, 6, .04); add((1, 1), mb.obj(name="rope"))
    add((1, 4), barnacles([(p.lerp(q, t)+n*.165+UP*z, n) for t, z in ((.12, .24), (.18, .33), (.86, .22))], R, .055))
def root(i):
    """Where two hexagons of his ground meet the wall goes on down as stones the tide has stained; from rank 3 on his cloth hangs there."""
    p = hx(2.0, 60*i); t = (0, 0, 60*i-22.5); o = drum(.52, .43, -1.45, .03, 6, 1, 80+i, 8, c="cfae a4".replace(" ", ""), low="3f7d78"); bm = bmesh.new(); bm.from_mesh(o.data); d = hx(1, 22.5); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().dot(d) < -.12], context="FACES"); bm.to_mesh(o.data); bm.free()
    add((1, 4), place(o, p, t), place(lathe([(.42, .0), (.49, .02), (.49, TOP-.03), (.45, TOP-.012), (0, TOP-.012)], color=lambda q, n: mul("d3bfb2", 1.08 if n.z > .5 else .74), sides=8, bevel=0), p, t)); add((3, 4), [place(at_ang(o, .49*math.cos(math.pi/8)+.035, 22.5, -.02), p, t) for o in cloth(.27, .74, 90+i)])
def bollard(ang, g=(1, 1)):
    """A corner that has no tower yet: a stout pier with mooring posts and a lantern."""
    p = hx(3**.5, ang); h = .60 if g[1] == 1 else 1.08; mb = MB(); add(g, place(drum(.42, .36, TOP-.03, h, 2 if h < 1 else 4, 1, ang), p), place(lathe([(.42, h-.01), (.44, h+.05), (.10, h+.09), (0, h+.09)], color=lambda q, n: mul(OAKL, 1 if n.z > .5 else .7), sides=8, bevel=0), p))
    for k, (a, l) in enumerate(((ang+60, .30), (ang-60, .24), (ang+180, .50))): add(g, place(lathe([(.075, 0), (.070, l), (.085, l+.015), (.06, l+.05), (0, l+.05)], color=lambda q, n: mul(OAKD, 1.6 if n.z > .5 else 1), sides=6, bevel=0), p+hx(.20, a, h+.06)))
    e = p+hx(.20, ang+180, h+.56); f = p+hx(.10, ang, h+.70); stick(mb, e-UP*.04, f, .05, c=OAKD); add(g, mb.obj(), [place(o, f-UP*.01) for o in lamp(1.35)])
def lamp(s=1.4, n=6):
    k = lambda P, c, kind="metal": lathe([(r*s, z*s) for r, z in P], color=c, sides=n, bevel=0, kind=kind); return [k([(.062, -.090), (.048, -.070), (.014, -.040), (0, -.0)], BRASS), k([(.042, -.262), (.060, -.246), (.056, -.228)], BRASS), k([(.046, -.230), (.064, -.160), (.050, -.088)], "gold", "glow_window")]
def lighthouse():
    """At 210 degrees, behind for the player's eye: it grows at every rank and is always the highest thing here."""
    p = hx(3**.5, LIGHT); pt = lambda *L: [place(o, p) for q in L for o in (q if isinstance(q, list) else [q]) if o]; r = lambda z: .54-.066*z; W = lambda z, k=0: [at_ang(pane(.15, .34, frame=BRASS), r(z)*.93+.015, a+k, z) for a in (75, 345, 210)]
    add((1, 4), pt(drum(r(.1), r(1.5), TOP-.03, 1.5, 6, 1, 21), W(.62)))
    # 1: a deck of planks and an iron basket with a fire
    mb = MB(); [stick(mb, (x, -.52*math.cos(x*1.9), 1.56), (x, .52*math.cos(x*1.9), 1.56), .15, .06, mul(OAK, .85+.25*(k % 3)/2)) for k, x in enumerate((-.48, -.32, -.16, 0, .16, .32, .48))]; [stick(mb, hx(.40, 45*k, 1.25), hx(.54, 45*k, 1.54), .06, c=OAKD) for k in range(8)]; [stick(mb, hx(.17, 90*k, 1.58), hx(.26, 90*k, 2.02), .04, c="3a4450") for k in range(4)]; add((1, 1), pt(mb.obj(name="deck"), torus(.255, .026, (0, 0, 1.99), "3a4450", seg=10, sides=4), lathe([(.15, 1.62), (.22, 1.82), (.10, 1.90)], color=OAKD, sides=7, bevel=0), fire(.21, 1.82, .55, 3)))
    # 2 on: stone up to a gallery with a lantern of glass and brass; 3: with turquoise rings; 4: higher again
    def head(g, z, R, roof, hh, lens=True):
        add(g, pt(lathe([(r(z)*.85, z-.16), (R*1.22, z-.02), (R*1.28, z+.05), (R*.8, z+.06)], color=lambda q, n: mul(PEARL, 1 if n.z > -.3 else .72), sides=12, bevel=0), torus(R*1.22, .016, (0, 0, z+.24), BRASS, seg=12, sides=4), lathe([(R*.62, z+.05), (R*.66, z+.16), (R*.60, z+.17)], color=BRASSD, sides=8, bevel=0, kind="metal"), lathe([(R*.56, z+.16), (R*.60, z+.30), (R*.60, z+.17+hh-.08), (R*.54, z+.17+hh)], color="gold", sides=8, bevel=0, kind="glow_window")))
        mt = MB(); [stick(mt, hx(R*1.22, 30*k, z+.05), hx(R*1.22, 30*k, z+.24), .020, c=BRASS, ends=False) for k in range(12)]; [stick(mt, hx(R*.64, 45*k, z+.16), hx(R*.64, 45*k, z+.19+hh), .042, c=BRASS, up=hx(1, 45*k), ends=False) for k in range(8)]; add(g, pt(mt.obj("metal", "rail"))); add(g, pt(roof))
    add((2, 2), pt(drum(r(1.5), r(2.35), 1.49, 2.35, 3, 1, 22), W(1.72, 25))); head((2, 2), 2.36, .42, fluted([(.50, 2.92), (.44, 3.10), (.27, 3.28), (.05, 3.40)], 8, .10, TQL, TQ), .40); add((2, 2), pt(lathe([(.05, 0), (.06, .05), (.02, .10), (0, .30)], (0, 0, 3.38), BRASSL, 6, bevel=0, kind="metal")))
    for g, top, n in (((3, 3), 3.35, 4), ((4, 4), 4.30, 6)):
        zz = [1.5+(top-1.5)*k/n for k in range(n+1)]
        for k, (a, b) in enumerate(zip(zz, zz[1:])): add(g, pt(drum(r(a), r(b), a-.01, b, 2, 1, 23+k, c=TQ if k % 2 == 0 else PEARL, low=TQD if k % 2 == 0 else PEARLD)))
        add(g, pt(W(1.96 if g[0] == 3 else 2.10, 25)))
    head((3, 3), 3.36, .40, conch(.50, 3.97, .95, 12, 12, 3, 4, tip=.0), .44)
    head((4, 4), 4.31, .46, glass(.50, 4.98, .36, 8, 3, 4)+conch(.17, 5.36, .55, 9, 9, 2.6, 6, tip=0), .52)
    add((4, 4), [place(o, p+hx(.50, 60*k+20, 4.35), (0, 0, 60*k)) for k in range(6) for o in coral(.26, 40+k, r=.028, n=2, sides=4)])          # living coral has settled under the lantern
def fire(r, z, h, seed=1):
    R = random.Random(seed); return [lathe([(r*.7, z), (r, z+h*.22), (r*.55, z+h*.55), (0, z+h)], color="ffffff", sides=6, bevel=0, kind="glow_fire")]+[lathe([(r*.38, z+h*.1), (r*.46, z+h*.25), (0, z+h*R.uniform(.62, .85))], hx(r*.62, 120*k+20), "ffffff", 5, bevel=0, kind="glow_fire") for k in range(3)]
def shell_tower(ang, seed, r, zs, h, big=.20, whorls=3.6, c=TQ):
    """A slender tower under a conch. zs = {rank: height}: it comes with the first and grows at the others."""
    p = hx(3**.5, ang); pt = lambda *L: [place(o, p) for q in L for o in (q if isinstance(q, list) else [q]) if o]; rr = lambda z: r*(1.06-.055*z); fs = sorted(zs)
    for i, f in enumerate(fs):
        z = zs[f]; g = (f, fs[i+1]-1 if i+1 < len(fs) else 4); z0 = zs[fs[i-1]] if i else TOP-.03; add((f, 4), pt(drum(rr(z0), rr(z), z0-(.01 if i else 0), z, max(2, round((z-z0)/.28)), 1, seed+i)))
        if i: add((f, 4), pt(lathe([(rr(z0)*.9, z0-.05), (rr(z0)*1.10, z0-.03), (rr(z0)*1.10, z0+.05), (rr(z0)*.9, z0+.07)], color=lambda q, n: mul(TQ, 1.25 if n.z > .3 else .95), sides=8, bevel=0)))
        add((f, 4), pt([at_ang(pane(.14, .32, frame=BRASS), rr(z0+.3)*.93+.012, a, z0+(z-z0)*(.36 if i else .52)) for a in (ang, ang+90, ang-90)] if i else [at_ang(pane(.14, .32, frame=BRASS), rr(.9)*.93+.012, a, .78) for a in (ang+22, ang-68, ang+112)]))
        q = rr(z); w = q+big; add(g, pt(lathe([(q*.92, z-.20), (w*.98, z-.03), (w, z+.03), (q*.95, z+.04)], color=lambda c, n: mul(PEARL, 1 if n.z > -.4 else .74), sides=12, bevel=0), drum(q*.98, q*.95, z+.03, z+.36, 1, 1, seed+7+i, c=PEARL, low=PEARLD), [at_ang(pane(.17, .22, frame=BRASS, sill=False), q*.96*.93+.010, a, z+.08) for a in range(int(ang), int(ang)+360, 90)], conch(w*.98, z+.38, h[i], 14, 15, whorls, seed, c, tip=.10, tang=ang), [torus(w*1.0, .034, (0, 0, z+.40), BRASS, seg=14, sides=4)] if g[1] == 4 and f == 4 else []))
        if f == 4 or i == len(fs)-1 and ang == T2: ct.pole_flag(Upright(p), g, z+.38+h[i]+.10, .10, ang, ph=seed*.7+i)
        if f >= 3: add(g, pt([at_ang(o, q*.93+.07, a, z-.22) for a in (ang+22, ang-68) for o in cloth(.27, .72, seed+i)]))
class Upright:
    def __init__(s, p): s.p = p
    def pt(s, q): return s.p+V(q)
def bay():
    """The tide basin at 30 degrees, nearest to the player: a round quay full of water that stays. A boat at first, then a fountain of scallops."""
    p = hx(3**.5, BAY); pt = lambda *L: [place(o, p) for q in L for o in (q if isinstance(q, list) else [q]) if o]
    def ring_(g, z, h, sd): add(g, pt(drum(.74, .70, z, h, 2, 1, sd, 12)))
    ring_((1, 4), TOP-.03, .50, 31); ring_((2, 4), .49, .95, 32)
    for g, z, c in (((1, 1), .50, OAKL), ((2, 4), .95, PEARL)): add(g, pt(lathe([(.72, z-.02), (.78, z), (.78, z+.06), (.60, z+.06), (.58, z-.06)], color=lambda q, n: mul(c, 1 if n.z > .3 else .74), sides=12, bevel=0), water(.605, z+.018, 12, 4)))
    def boat():
        L, at = hull(.74, .34, .20, 0, 7, 3, 5, patch=0, c=("c9553f", "e8d9bd", "b9483a"), keel=OAKD); L = [place(o, rot=(180, 0, 0)) for o in L]; mb = MB(); [stick(mb, (x, -.13, -.02), (x, .13, -.02), .07, .025, OAKL) for x in (-.14, .10)]; stick(mb, (-.22, -.24, .06), (.16, .16, .0), .022, c=OAKL); return L+[mb.obj()]
    NODES.append(((1, 1), "Boat", boat(), p+V((0, 0, .62)), 0)); 
    mb = MB(); [stick(mb, p+hx(.80, a, TOP), p+hx(.80, a, .92), .10, c=OAKD) for a in (0, 62)]; rope(mb, p+hx(.80, 62, .84), p+V((.10, .24, .62)), .08, 4); add((1, 1), mb.obj(name="posts"))
    # 2: a shell that gives water; 3: two of them, one over the other; 4: a pearl in an open shell on top
    z = .95; jet = lambda r0, z0, r1, z1, n, off=0: [tube([hx(r0, a, z0), hx((r0+r1)/2, a, z0+.05), hx(r1*.95, a, (z0+z1)/2), hx(r1, a, z1)], [.018, .024, .026, .034], lambda q, m: mix(WATERL, GLASSL, max(0, m.z)), 4) for a in range(off, 360+off, 360//n)]
    add((2, 4), pt(lathe([(.16, z-.05), (.09, z+.10), (.08, z+.34)], color=PEARL, sides=8, bevel=0), fluted([(.08, z+.32), (.26, z+.40), (.36, z+.50)], 9, .10), water(.32, z+.485, 9, 6), jet(.35, z+.50, .46, z+.0, 6)))
    add((3, 4), pt(lathe([(.07, z+.46), (.05, z+.72)], color=PEARL, sides=8, bevel=0), fluted([(.05, z+.70), (.15, z+.76), (.21, z+.84)], 7, .10), jet(.20, z+.84, .27, z+.49, 5, 20))); add((2, 2), pt(ball(.075, (0, 0, z+.56), PEARL, detail=2))); add((3, 3), pt(ball(.085, (0, 0, z+.90), PEARL, detail=2)))
    add((4, 4), pt([place(o, (0, -.10, z+.82), (-18, 0, 0)) for o in place_all(scallop(.40, 7, 200, 2, .30, rim=BRASSL), (0, 0, 0), (0, 0, 0))], ball(.13, (0, .03, z+1.0), "ffffff", detail=2, kind="glow_frost"), [place(o, hx(.50, a, z+.02)) for a in (100, 200, 320) for o in coral(.34, a, r=.030, n=2, sides=4)]))
def place_all(L, *a): return [place(o, *a) for o in L]
def wheel(r, n=8):
    m = MB(); [stick(m, (0, 0, 0), (r*1.32*math.cos(2*math.pi*k/n), 0, r*1.32*math.sin(2*math.pi*k/n)), .034 if n == 8 else .026, c=BRASS) for k in range(n)]; return [m.obj("metal"), torus(r, .034 if n == 8 else .022, (0, 0, 0), OAKL, (90, 0, 0), 12 if n == 8 else 9, 5 if n == 8 else 4, "vc"), aim(lathe([(.05, -.04), (.05, .04), (.03, .07)], color=BRASSL, sides=7, bevel=0, kind="metal"), (0, 0, 0), (0, 1, 0))]
def gate():
    """Two posts of wreck wood with a ship's wheel at first; from rank 2 on the ribs of a whale, on piers of coral stone."""
    y = 3**.5; mb = MB(); [stick(mb, (s*.60, y, TOP-.03), (s*.56, y, 1.30), .17, c=OAKD) for s in (1, -1)]; stick(mb, (-.80, y, 1.22), (.80, y, 1.28), .15, .15, OAK); [stick(mb, (s*.58, y, .86), (s*.26, y, 1.20), .08, c=OAK) for s in (1, -1)]; add((1, 1), mb.obj(name="posts"))
    add((1, 1), place_all(wheel(.24), (0, y+.12, 1.42))); add((1, 1), [place(o, (s*.68, y+.02, 1.20)) for s in (1, -1) for o in lamp(1.5)])
    for s in (1, -1):
        c = V((s*.74, y, 0)); add((2, 4), place(drum(.33, .29, TOP-.03, 1.02, 4, 1, 40+s, 8), c), place(lathe([(.30, 1.0), (.36, 1.05), (.36, 1.12), (.20, 1.15)], color=lambda q, n: mul(PEARL, 1 if n.z > -.3 else .75), sides=8, bevel=0), c))
        K = [(.74, .98), (.86, 1.34), (.83, 1.72), (.62, 2.06), (.32, 2.27), (.06, 2.33)]; add((2, 4), tube([(s*x, y, z) for x, z in K], [.115, .120, .105, .088, .066, .040], lambda q, n: mix("efe6d2", "cdbd9f", max(0, -n.z)*.7), 8)); add((2, 4), [place(torus(.128, .022, (0, 0, 0), BRASS, seg=8, sides=4), (s*.86, y, 1.36), (0, s*2, 0))])
        add((3, 4), [place(o, c+V((0, .325, .98))) for o in cloth(.28, .72, 5+s)], [place(o, c+V((s*.12, .10, 1.10))) for o in coral(.42, 50+s, r=.035, n=3)])
        add((4, 4), [place(o, (s*.50, y, 2.12), (0, s*38, 0)) for o in scallop(.32, 5, 180, 1, .12, th=.05)])
    mb = MB(); stick(mb, (-.10, y, 2.32), (.10, y, 2.32), .10, .12, BRASS); add((2, 4), mb.obj("metal")); add((2, 3), [place(o, (0, y, 2.26)) for o in lamp(2.2)]); mb = MB()
    add((3, 3), [place(o, (0, y, 2.34)) for o in scallop(.36, 7, 190, 1, .16, rim=BRASSL)]); add((4, 4), [place(o, (0, y-.05, 2.32)) for o in scallop(.62, 9, 200, 2, .24, rim=BRASSL)], ball(.15, (0, y+.10, 2.56), "ffffff", detail=2, kind="glow_frost"), [place(o, (0, y, 2.26)) for o in lamp(2.2)])
def wreck():
    """Rank 1 and 2: the ship that brought him, keel up. Its long side looks at the player, its bow over the gate path."""
    turn = 128; zs = {1: .42, 2: 1.12}
    for r, z in zs.items():
        g = (r, r); L, at = hull(2.25, 1.36, 1.10, z, 5, 7, 12); 
        for t, u in ((.30, -.70), (.50, -.70), (.70, -.70), (.36, .70), (.62, .70)): p, n = at(t, u); L.append(lean(dormer(.24, .30), p-UP*.10, V((0, n.y, 0)).normalized(), .06))
        w = 1.10; box = [(-.86, -w/2), (.80, -w/2), (1.0, -.20), (1.0, .20), (.80, w/2), (-.86, w/2)]; L.append(wall(box, box, TOP-.03, z+.06, 1 if r == 1 else 4, .30, 8+r))
        # smoke has found a way out through a brass pipe
        p, n = at(.24, .16); L += [tube([p-UP*.1, p+UP*.32, p+V((-.06, 0, .46)), p+V((-.18, 0, .48))], [.075, .072, .072, .080], lambda q, m: mul(BRASS, .8+.5*max(0, m.z)), 8, "metal")]
        p, n = at(.5, 0); L.append(place(lathe([(.035, 0), (.028, 1.0), (.04, 1.02), (0, 1.10)], color=OAKD, sides=6, bevel=0), (.18, 0, p.z-.05)))
        L += barnacles([at(t, u) for t, u in ((.14, -.45), (.17, -.55), (.19, -.38), (.80, -.42), (.84, -.52), (.55, -.32), (.58, -.38), (.44, .4), (.88, .3))], random.Random(6), .07)
        if r == 2:
            for x in (-.55, 0, .52): L += [place(o, (x, -w/2-.03, .46), (0, 0, 180)) for o in [pane(.19, .40, frame=BRASS)]]+[place(pane(.19, .40, frame=BRASS), (x, w/2+.03, .46))]
            L += [place(o, (x, -w/2-.05, .88), (0, 0, 180)) for x in (-.28, .27) for o in cloth(.26, .52, 3)]
        else: L += [place(small_door(.30, .46), (-.10, -w/2-.04, TOP), (0, 0, 180))]
        if r == 2: L += [place(small_door(.32, .52), (1.02, 0, TOP), (0, 0, -90))]
        add(g, [place(o, (-.06, -.10, 0), (0, 0, turn)) for o in L]); q = V((-.06, -.10, 0))+hx(.18, turn, z+1.10+.98); ct.flag(g, q, l=.62, h=.24)
    # a stack of planks and an anchor by the path
    mb = MB(); [stick(mb, V((.62, .92, TOP+.04+.07*k))+V((-.02*k, 0, 0)), V((1.16, .62, TOP+.04+.07*k)), .12, .055, mul(OAKL, .8+.12*k)) for k in range(3)]; add((1, 1), mb.obj(name="planks")); add((1, 4), [place(o, (-1.12, 1.30, TOP+.02), (12, 0, 28)) for o in anchor(.72)])
def anchor(h=.7):
    c = "46566a"; return [tube([(0, 0, .06), (0, 0, h*.86)], [.045, .036], c, 6, "metal"), torus(.075, .022, (0, 0, h*.95), c, (90, 0, 0), 8, 4), tube([(-h*.42, 0, h*.30), (-h*.30, 0, h*.10), (0, 0, .02), (h*.30, 0, h*.10), (h*.42, 0, h*.30)], [.012, .045, .058, .045, .012], c, 6, "metal"), place(tube([(-h*.26, 0, 0), (h*.26, 0, 0)], [.028, .028], OAKL, 6), (0, 0, h*.74), (0, 0, 80))]
def dormer(w=.24, h=.30):
    """A lit round-headed window that stands out of the planks under a small scallop; faces +Y."""
    mb = MB(); d = .30; P = [(-w/2-.03, -.04), (w/2+.03, -.04), (w/2+.03, h*.72), (0, h+.05), (-w/2-.03, h*.72)]
    for a, b in zip(P, P[1:]+P[:1]): m = (a[0]+b[0], 0, a[1]+b[1]-h); mb.face((V((a[0], 0, a[1])), V((b[0], 0, b[1])), V((b[0], -d, b[1])), V((a[0], -d, a[1]))), mul(OAKL, 1.1 if m[2] > 0 else .7), m)
    mb.face([V((x, 0, z)) for x, z in P], OAKD, (0, 1, 0)); return join([mb.obj(), place(pane(w*.80, h*.92, frame=BRASS, sill=False), (0, -.005, 0))]+place_all(scallop(w*.86, 4, 175, 1, .10, th=.05), (0, .05, h*.66), (-12, 0, 0)), "dormer")
def palace():
    """Rank 3 on: the round hall under glass, one great scallop behind it that faces the gate and the player."""
    g = (3, 4); add(g, drum(.86, .80, TOP-.03, 1.42, 5, 1, 61, 12)); add(g, lathe([(.80, 1.36), (.93, 1.42), (.93, 1.50), (.80, 1.52)], color=lambda q, n: mul(PEARL, 1 if n.z > -.3 else .74), sides=12, bevel=0))
    for k in range(12):
        a = 30*k+15
        if a in (75, 105): continue
        add(g, at_ang(pane(.20, .62, frame=BRASS), .815, a, .56))
    add(g, at_ang(door(.36, .66, OAK, 5, c_stone=CORAL, fan=True), .84, 90, TOP)); add(g, [at_ang(place(o, rot=(0, 0, 0)), .90, 30*k, 1.50) for k in range(12) for o in scallop(.20, 3, 185, 1, .08, PEARL, TQ, .05)])
    # the great shell
    S = lambda r, z, back: [place(o, hx(back, 240, z), (6, 0, 240-90+180)) for o in scallop(r, 11, 200, 4, .22, PEARL, SHELL, .09, BRASSL)]
    add((3, 3), S(1.52, 1.50, .50), glass(.78, 1.54, .80, 12, 4, 5, lit=True)); add((3, 3), lathe([(.05, 0), (.06, .05), (.02, .10), (0, .34)], (0, 0, 2.42), BRASSL, 6, bevel=0, kind="metal")); ct.flag((3, 3), (0, 0, 2.60), l=.62, h=.24)
    # rank 4: a terrace all round for the whale, over it a second storey with a higher dome, on top his pearl in an open shell
    h4 = (4, 4); add(h4, drum(1.17, 1.12, TOP-.03, 1.30, 4, 1, 63, 16), lathe([(1.10, 1.24), (1.21, 1.30), (1.21, 1.38), (.60, 1.40)], color=lambda q, n: mul(PEARL if q.xy.length > 1.05 else TQL, 1 if n.z > -.3 else .74), sides=16, bevel=0)); add(h4, [at_ang(pane(.19, .56, frame=BRASS), 1.135, 22.5*k+11.25, .52) for k in range(16) if k not in (3, 4)], at_ang(door(.40, .74, OAK, 5, c_stone=CORAL, fan=True), 1.13, 90, TOP)); add(h4, [at_ang(o, 1.15, 22.5*k, 1.20) for k in (1, 2, 5, 6) for o in cloth(.20, .52, k)])
    add(h4, S(1.95, 1.98, .62)); add(h4, drum(.62, .58, 1.38, 2.56, 4, 1, 62, 12, c=PEARL, low=CORAL), lathe([(.58, 2.50), (.74, 2.56), (.74, 2.64), (.58, 2.66)], color=lambda q, n: mul(BRASS, 1.2 if n.z > .3 else .85), sides=12, bevel=0, kind="metal")); add(h4, [at_ang(pane(.18, .42, frame=BRASS), .595, 30*k+15, 2.0) for k in range(12)]); add(h4, glass(.66, 2.67, .92, 12, 4, 6, lit=True))
    NODES.append((h4, "Star", [place(o, (0, -.04, 0)) for o in scallop(.40, 7, 210, 2, .34, rim=BRASSL)]+[place(o, (0, .04, 0), (0, 0, 180)) for o in scallop(.40, 7, 210, 2, .34, rim=BRASSL)]+[ball(.23, (0, 0, .36), "ffffff", detail=2, kind="glow_frost")], V((0, 0, 3.74)), 1))
    add(h4, [place(o, hx(.80, 240+w*58, 1.36)) for w in (1, -1) for o in coral(1.0, 70+w, r=.060, n=3)])
def whale():
    """Rank 4: carved of blue stone, asleep, curled round the terrace of the palace under the great dome: his head on the player's side, over the gate his long back, his flukes up beside the lighthouse."""
    N = 34; A0, A1 = 6, 196; mb = MB(); sides = 14
    def at(t):          # the middle of his back line: t = 0 the snout, 1 the root of the flukes
        a = A0+(A1-A0)*t; r = .97+.02*math.sin(t*9)+.16*max(0, (t-.75)/.25); z = 1.69-.16*t+max(0, (t-.70)/.30)**2*1.25; return hx(r, a, z)
    wid = lambda t: .30*(min(1, (t+.012)/.10)**.42)*(1-.80*max(0, (t-.34)/.66)**1.15); hei = lambda t: wid(t)*1.12
    def ring_(t):
        p = at(t); d = (at(min(1, t+.01))-at(max(0, t-.01))).normalized(); s = d.cross(UP).normalized(); u = s.cross(d); return [p+s*wid(t)*math.cos(2*math.pi*k/sides)+u*hei(t)*math.sin(2*math.pi*k/sides) for k in range(sides)], p
    R = [ring_((i/N)**1.0) for i in range(N+1)]
    def c(k, i):
        s = math.sin(2*math.pi*k/sides); t = i/N; base = mix("2f76a6", "62b4d4", max(0, s)*.85); groove = mix("eef6f1", "8fc0c8", k % 2); return groove if s < .30 and t < .50 else mix(base, "8fc4cc", .55) if s < -.3 else base
    for i in range(N):
        for k in range(sides): j = (k+1) % sides; q = (R[i][0][k], R[i][0][j], R[i+1][0][j], R[i+1][0][k]); mb.face(q, [c(k, i), c(j, i), c(j, i+1), c(k, i+1)], sum(q, V())/4-(R[i][1]+R[i+1][1])/2)
    mb.face(R[0][0], c(4, 0), at(0)-at(.02)); L = [mb.obj(name="whale")]
    # flukes, a fin, the closed eye, the long mouth
    p = at(1); d = (at(1)-at(.98)).normalized(); s = d.cross(UP).normalized(); mb = MB(); u = s.cross(d)
    for w in (1, -1):
        P = [p-d*.06, p+s*w*.34+d*.16, p+s*w*.72+d*.42+u*.10, p+s*w*.44+d*.42, p+s*w*.10+d*.30]
        for z_, cc in ((.035, "4a9cc0"), (-.035, "8fc4cc")): mb.face([q+u*z_ for q in P], cc, u*z_)
        for a, b in zip(P, P[1:]): mb.face((a+u*.035, b+u*.035, b-u*.035, a-u*.035), SEA, (a+b)/2-p-d*.2)
    for t, o_ in ((.27, 1),):
        q = at(t); e = (q-V((0, 0, q.z))).normalized(); f = at(t+.12)-at(t); P = [q+e*.28, q+e*.60+f*.35-UP*.16, q+e*.62+f*.95-UP*.24, q+e*.36+f*.75-UP*.08]
        for z_, cc in ((.03, "4a9cc0"), (-.03, "dfeeec")): mb.face([x+UP*z_ for x in P], cc, UP*z_)
        for a, b in zip(P, P[1:]+P[:1]): mb.face((a+UP*.03, b+UP*.03, b-UP*.03, a-UP*.03), SEA, (a+b)/2-sum(P, V())/4)
    L.append(mb.obj(name="fins"))
    def on(t, a, out=.012): q, m = ring_(t); d_ = (at(min(1, t+.01))-at(max(0, t-.01))).normalized(); s_ = d_.cross(UP).normalized(); u_ = s_.cross(d_); a = math.radians(a); return m+s_*(wid(t)+out)*math.cos(a)+u_*(hei(t)+out)*math.sin(a)
    for a0, w in ((18, 1), (162, -1)):
        L.append(tube([on(t, a0-w*x) for t, x in ((.004, -14), (.03, -4), (.07, 2), (.11, 2), (.135, -8))], [.014, .020, .020, .018, .010], SEAD, 5)); L.append(tube([on(t, a0+w*x) for t, x in ((.120, 24), (.135, 17), (.150, 16), (.165, 22))], [.010, .018, .018, .010], SEAD, 5)); L.append(tube([on(t, a0+w*x) for t, x in ((.112, 34), (.135, 30), (.165, 32))], [.012, .022, .012], "4f94b4", 5))
    L += barnacles([(on(t, a), on(t, a, 1)-on(t, a)) for t, a in ((.02, 80), (.045, 100), (.05, 66), (.08, 120), (.24, 60), (.26, 78), (.42, 100), (.44, 84), (.62, 70))], random.Random(5), .06); add((4, 4), L)
def dressing():
    for a in (150, 210, 270, 330): m = hx(1.5, a+30); add((3, 4), [place(o, m+hx(.185, a+30, .93), (0, 0, a-60)) for o in cloth(.34, .70, a)])
    for g, r, a, z, h in (((2, 4), 2.18, 0, TOP, .40), ((3, 4), 2.18, 180, TOP, .46), ((3, 4), 2.16, 240, TOP, .42), ((4, 4), 2.18, 300, TOP, .56), ((4, 4), 2.1, 128, TOP, .50)): add(g, [place(o, hx(r, a, z-.02)) for o in coral(h, int(a)+3, r=.040, n=3)])
    add((2, 2), [place(o, (1.02, .66, TOP), (0, 0, 40)) for o in chest()]); add((3, 4), [place(o, (.98, 1.52, TOP), (0, 0, -30)) for o in chest()])
def chest():
    """Pearls, not coins."""
    mb = MB(); mb2 = MB(); w, d, h = .40, .26, .20; P = [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]; [mb.face((V((*a, 0)), V((*b, 0)), V((*b, h)), V((*a, h))), OAK, V((a[0]+b[0], a[1]+b[1], 0))) for a, b in zip(P, P[1:]+P[:1])]; mb.face([V((*a, h-.02)) for a in P], PEARLD, UP); [stick(mb2, (x, d/2+.008, 0), (x, d/2+.008, h), .04, .014, BRASS, (0, 1, 0)) for x in (-.13, .13)]; R = random.Random(2)
    return [mb.obj(), mb2.obj("metal"), *[ball(R.uniform(.035, .055), (R.uniform(-.14, .14), R.uniform(-.08, .08), h+R.uniform(-.01, .03)), PEARL, detail=1) for _ in range(9)], *place_all(scallop(.26, 6, 190, 1, .14, th=.04), (0, -d/2, h), (24, 0, 0))]
def followers():
    """Small rays that circle over his house: two at the third rank, two more rings for the Legends."""
    for i, (g, r, z, n, ph, k) in enumerate((((3, 4), 1.95, 4.1, 2, 40, .42), ((4, 4), 2.5, 3.5, 3, 0, .36), ((4, 4), 1.2, 5.3, 2, 90, .36))):
        L = []; w = 1 if i != 1 else -1
        for j in range(n): a = ph+360*j/n; L += [place(place(o, rot=(0, -14*w, 0)), hx(r, a, .10*math.sin(j*2.1)), (0, 0, a if w > 0 else a+180)) for o in flat_ray(k, j)]
        NODES.append((g, "Rays%d" % (i+1), L, V((0, 0, z)), w))
def castle():
    add((1, 4), attempt(ground))
    for i, a in enumerate((30, 90, 150, 210, 270, 330)): attempt(curtain, a, 60+i); attempt(root, i)
    attempt(lighthouse); attempt(bay); attempt(gate); attempt(wreck)
    attempt(shell_tower, T2, 12, .44, {2: 1.50, 4: 2.15}, (1.25, 1.5)); attempt(shell_tower, T3, 13, .43, {3: 1.75, 4: 2.45}, (1.3, 1.5), .20, 4.2, "1b6f8f"); attempt(shell_tower, T4, 14, .45, {3: 2.05, 4: 2.95}, (1.35, 1.6))
    for a, g in ((T2, (1, 1)), (T3, (1, 1)), (T4, (1, 1)), (T3, (2, 2)), (T4, (2, 2))): attempt(bollard, a, g)
    for f in (palace, whale, dressing, followers): attempt(f)
# ================================================================ the ally's old flagship
def ship(l=2.95, w=1.24, z=.24, d=.86, rows=5, n=11):
    """A stout hull upright, bow to +Y. Returns pieces, side(t, u) -> (point, outward) with t from stern to bow and u from keel to rail (s = which side), half(t), rail(t)."""
    R = random.Random(8); mb = MB(); half = lambda t: w/2*(.74+.26*min(1, t/.35) if t < .35 else max(.02, 1-((t-.35)/.65)**2.6)); rail = lambda t: z+d+.30*max(0, (t-.55)/.45)**2+.16*max(0, (.3-t)/.3); keel = lambda t: z+.34*max(0, (t-.70)/.30)**2
    def pt(t, u, s=1, out=0.0): a = math.pi/2*u; e = V((s*math.sin(a), 0, -math.cos(a)*.8)).normalized(); return V((s*half(t)*math.sin(a)**.72, (t-.5)*l+(.10*l*u if t > .6 else 0)*max(0, (t-.6)/.4), keel(t)+(rail(t)-keel(t))*(1-math.cos(a)**1.25)))+e*out
    for s in (1, -1):
        for j in range(rows):
            u0, u1 = j/rows, (j+1.12)/rows; u1 = min(1, u1); band = j == rows-1; J = [0, R.choice((4, 5)), R.choice((7, 8)), n]
            for a, b in zip(J, J[1:]):
                c = mul(R.choice((OAK, "7a5b46", "9a765a", "6e5244")), R.uniform(.9, 1.12)); c = mix(c, "d8c3a0", .5) if R.random() < .2 else c; c = mul(TQ, R.uniform(.9, 1.05)) if band else c; e = R.uniform(.010, .026)
                for i in range(a, b): q = (pt(i/n, u0, s, e-.012), pt((i+1)/n, u0, s, e-.012), pt((i+1)/n, u1, s, e+.012), pt(i/n, u1, s, e+.012)); mb.face(q, [mul(c, .74), mul(c, .74), mul(c, 1.10), mul(c, 1.10)], pt(i/n, (u0+u1)/2, s, 1)-pt(i/n, (u0+u1)/2, s))
        for i in range(n): stick(mb, pt(i/n, 1, s)+UP*.02, pt((i+1)/n, 1, s)+UP*.02, .075, .06, OAKL, ends=i in (0, n-1))
    for i in range(n): a, b = i/n, (i+1)/n; h = lambda t: rail(t)-.14; y = lambda t: pt(t, .9).y; mb.face([V((-half(a)*.97, y(a), h(a))), V((half(a)*.97, y(a), h(a))), V((half(b)*.97, y(b), h(b))), V((-half(b)*.97, y(b), h(b)))], mul(OAKL, .95 if i % 2 else .82), UP)
    T_ = [pt(0, u/4, s, 0) for s, U in ((-1, (4, 3, 2, 1, 0)), (1, (1, 2, 3, 4))) for u in U]; mb.face(T_, mul(OAK, .9), (0, -1, 0)); K = [pt(i/n, 0) for i in range(n+1)]+[pt(1, .5), pt(1, 1)+UP*.16]; [stick(mb, a, b, .085, .085, OAKD, ends=False) for a, b in zip(K, K[1:])]
    return [mb.obj(name="hull")], (lambda t, u, s=1: (pt(t, u, s), (pt(t, u, s, 1)-pt(t, u, s)).normalized())), half, rail
def sail(w, h, belly=.16, furled=False):
    """Turquoise cloth between two yards, facing +Y; hangs from the origin. Furled: a roll on the yard."""
    mb = MB(); stick(mb, (-w/2-.08, 0, 0), (w/2+.08, 0, 0), .05, c=OAKD)
    if furled: return [mb.obj(), tube([(-w/2, .02, -.05), (-w*.25, .03, -.07), (0, .02, -.05), (w*.25, .03, -.07), (w/2, .02, -.05)], [.03, .065, .05, .065, .03], TQ, 6), *[place(torus(.062, .012, (0, 0, 0), BRASS, (0, 90, 0), 6, 3), (x, .02, -.055)) for x in (-w*.12, w*.12)]]
    n, m = 5, 3; P = lambda i, j: V((w*(i/n-.5)*(1+.14*j/m), belly*math.sin(math.pi*min(1, j/m*.85+.05))*(1-.55*abs(2*i/n-1)**2), -h*j/m+.05*math.cos(math.pi*(i/n-.5))*(j/m)))
    for i in range(n):
        for j in range(m): c = PEARL if i in (0, n-1) else TQ if i % 2 else TQL; q = [P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)]; mb.face(q, mul(c, 1.06-.07*j), (0, 1, 0)); mb.face([v-V((0, .014, 0)) for v in q], mul(c, .85), (0, -1, 0))
    return [mb.obj(name="sail"), *[place(o, (0, belly*.86+.05, -h*.80)) for o in scallop(h*.40, 6, 180, 1, .03, PEARL, "ffd9cb", .012)]]
def seat():
    """The first ship he ever commanded, hauled ashore, bow to the north. 1: the bare hull in its cradle, a patched awning, a lantern. 2: a mast with the sail rolled up, a cabin at the stern. 3: the sail is set, the cabin has a conch for a roof, living coral. 4: a dome of glass over the great cabin, a scallop at the stern, a brass ray under the bow and one on the wing."""
    f = ground("seat_admiral", True); f["foot"] = 1; add((0, 0), f); H = {}
    def hull_():
        L, at, half, rail = ship(); H.update(at=at, half=half, rail=rail); add((1, 4), L); mb = MB()
        for y in (-.82, .05, .80):          # the cradle
            for s in (1, -1): stick(mb, (s*.80, y, TOP), (s*.44, y, .74), .09, c=OAKD)
            stick(mb, (-.84, y, TOP+.05), (.84, y, TOP+.05), .11, .09, OAKL)
        add((1, 4), mb.obj(name="cradle")); add((1, 4), barnacles([at(t, u, s) for t, u, s in ((.30, .42, 1), (.34, .50, 1), (.37, .40, 1), (.72, .45, 1), (.76, .38, 1), (.25, .45, -1), (.62, .42, -1), (.66, .50, -1))], random.Random(4), .065))
        for s in (1, -1):
            for t in (.22, .40, .58): q, m = at(t, .74, s); add((1, 4), place(torus(.088, .020, (0, 0, 0), BRASS, (90, 0, 0), 8, 4), q+m*.035, (0, 0, -90*s))); add((1, 4), lean(place(lathe([(.080, 0), (0, .008)], color="gold", sides=8, bevel=0, kind="glow_window"), rot=(-90, 0, 0)), q, V((m.x, 0, 0)).normalized(), .035))
        mb = MB(); a, b = V((.62, -.32, 1.02)), V((1.12, -.16, TOP)); [stick(mb, a+V((0, y, 0)), b+V((0, y, 0)), .05, c=OAKD) for y in (-.13, .13)]; [stick(mb, a.lerp(b, k/5)+V((0, -.13, .02)), a.lerp(b, k/5)+V((0, .13, .02)), .06, .03, OAKL) for k in range(1, 5)]; add((1, 4), mb.obj(name="ladder"))
        mb = MB(); stick(mb, (0, 1.52, 1.34), (0, 1.92, 1.62), .075, c=OAKD); add((1, 4), mb.obj(name="bowsprit")); add((1, 4), [place(o, (0, 1.86, 1.55)) for o in lamp(1.4)])
        add((1, 4), [place(o, (.70, .86, TOP), (14, 0, -70)) for o in anchor(.56)])
    def one():
        mb = MB(); [stick(mb, (s*.40, y, 1.0), (s*.40, y, 1.62 if y < 0 else 1.50), .05, c=OAKD) for s in (1, -1) for y in (-1.18, -.36)]; c = (TQ, PEARL, TQ, PEARLD, TQ)
        for i in range(5):
            x0, x1 = -.48+.96*i/5, -.48+.96*(i+1)/5; f_ = lambda x, y: V((x, y, (1.86 if y < -.7 else 1.74)-.55*abs(x)**1.4)); q = [f_(x0, -1.26), f_(x1, -1.26), f_(x1, -.28), f_(x0, -.28)]; mb.face(q, c[i], UP); mb.face([v-UP*.02 for v in q], mul(c[i], .7), -UP)
        add((1, 1), mb.obj(name="awning"), place(lathe([(.09, .9), (.075, 1.72), (.10, 1.78), (.03, 1.86)], color=OAKD, sides=7, bevel=0), (0, .22, 0)))          # and the stump of a mast
    def mast():
        add((2, 4), place(lathe([(.075, .9), (.050, 2.9), (.035, 3.35), (0, 3.40)], color=OAKD, sides=7, bevel=0), (0, .22, 0))); add((2, 2), [place(o, (0, .29, 2.45)) for o in sail(1.05, .8, furled=True)]); add((3, 4), [place(o, (0, .30, 2.96)) for o in sail(1.10, 1.10)]); mt = MB(); [stick(mt, (0, .22, 3.05), (s*.56, y, 1.16), .022, c="d9c08c", ends=False) for s in (1, -1) for y in (-.12, .50)]; add((2, 4), mt.obj(name="ropes"))
        ct.flag((2, 4), (0, .22, 3.24), l=.50, h=.20)
    def cabin():
        y0, y1 = -1.40, -.42; P = lambda k: [(-.40*k, y0), (.40*k, y0), (.50*k, y1), (-.50*k, y1)]; add((2, 4), wall(P(1), P(1), .98, 1.62, 2, .34, 5, c="efe2d2", low=OAKL)); add((2, 4), [place(pane(.17, .32, frame=BRASS), (x, y1+.02, 1.16)) for x in (-.26, .26)], place(small_door(.22, .40), (0, y1+.02, 1.06)), [place(pane(.20, .34, frame=BRASS), (x, y0-.02, 1.14), (0, 0, 180)) for x in (-.20, .20)])
        add((2, 4), [place(pane(.18, .32, frame=BRASS), (s*.455, -.92, 1.16), (0, 0, -90*s-s*(-6))) for s in (1, -1)])
        mb = MB(); q = [V((x, y, 1.64)) for x, y in P(1.16)]; [stick(mb, a, b, .11, .08, TQ) for a, b in zip(q, q[1:]+q[:1])]; mb.face([v+UP*.02 for v in q], OAKL, UP); add((2, 4), mb.obj(name="eaves"))
        add((2, 2), place(fluted([(.60, 1.66), (.52, 1.82), (.32, 1.96), (.05, 2.02)], 9, .10, TQL, TQ), (0, -.92, 0))); add((3, 3), [place(o, (0, -.92, 0)) for o in conch(.58, 1.70, 1.05, 14, 15, 3.2, 3, tip=.10, tang=-90)])
        add((2, 4), [place(o, (0, -1.62, 1.72)) for o in lamp(1.6)])
    def grown():
        add((3, 4), [place(o, (x, y, TOP)) for x, y, h in ((-.66, -1.22, .46), (.70, .46, .36), (-.72, .60, .40)) for o in coral(h, int(h*100), r=.040, n=3, sides=4)]); add((3, 4), [place(o, (s*.60, -.14, 1.02), (0, 0, -90*s)) for s in (1, -1) for o in cloth(.26, .46, 3)])
        add((4, 4), [place(o, (0, -.92, 0)) for o in glass(.50, 1.98, .66, 10, 3, 4, lit=True)], place(drum(.50, .48, 1.66, 1.95, 1, 1, 9, 10, c=PEARL, low=PEARLD), (0, -.92, 0)), place(ball(.13, (0, 0, 2.80), "ffffff", detail=2, kind="glow_frost"), (0, -.92, 0)))
        add((4, 4), [place(o, (0, -1.44, 1.50), (6, 0, 0)) for o in scallop(1.05, 9, 196, 3, .16, PEARL, SHELL, .07, BRASSL)])
        for o in flat_ray(.46, 3): o.data.transform(__import__("mathutils").Matrix.Rotation(math.radians(24), 4, "X")); add((4, 4), place(o, (0, 1.52, 1.66)))
        NODES.append(((4, 4), "Rays1", [place(place(o, rot=(0, -14, 0)), hx(1.0, 40, 0), (0, 0, 40)) for o in flat_ray(.40, 1)], V((0, 0, 3.0)), 1))
    def deck():          # what a captain keeps about him: a wheel, a coil of rope, a chest of pearls
        mb = MB(); stick(mb, (0, -.22, .98), (0, -.22, 1.24), .07, c=OAKD); add((2, 4), mb.obj(), [place(o, (0, -.17, 1.34)) for o in wheel(.13, 6)]); add((1, 4), torus(.11, .030, (.22, .62, 1.0), "d9c08c", seg=9, sides=4), torus(.085, .028, (.22, .62, 1.045), "c9ae78", seg=8, sides=4)); add((3, 4), [place(o, (-.22, .66, .96), (0, 0, -20)) for o in chest()])
    for f_ in (hull_, one, mast, cabin, deck, grown): attempt(f_)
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
        n += 1; T1 = 1.6; f, k = pennant(at, l, h, 3, par[g], "Flag%d" % n, T1, TQ, PEARL, ang, .8, ph)
        for o, c in k.items(): o["g"] = g; keys[o] = {"rot": [(i*T1+t, v) for i in range(round(T/T1)) for t, v in c["rot"][:-1]]+[(T, c["rot"][-1][1])]}
    for g, name, L, at, way in NODES:          # way 0: what lies on water and only rocks
        o = join(L, name); o.location = at; o.parent = par[g]; o["g"] = g; keys[o] = {"rot": [(T*k/32, (0, 0, way*360*k/32) if way else (3*math.sin(math.pi*k/8), 2.5*math.sin(math.pi*k/8+1), 6*math.sin(math.pi*k/16)+25)) for k in range(33)], "loc": [(T*k/8, (0, 0, (.10 if way else .012)*math.sin(math.pi*k/4))) for k in range(9)]}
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
                pose("idle", .5); shot("ca_%s_%d_%s%s" % (what, r, "n" if n else "d", "" if y == yaws[0] else "_%d" % y), target, dist, y, 50, res, night=n, ground=False)
    pose(None); bpy.data.objects.remove(land); ct.show_all()
def make(what, parts, target, dist, shape):
    reset(); RND.seed(7); B.clear(); FL.clear(); NODES.clear(); BAD.clear(); parts(); build(what); export("towers", what+"_admiral")
    if BAD: print("NOTE", what, "lacks", BAD)
    if "--shots" in sys.argv: pictures(what, target, dist, (120, 180, 300) if "--more" in sys.argv else (120, 180), shape=shape)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), ["castle", "seat"])
    if "castle" in only: make("castle", castle, (0, 0, 2.2), 18.6, "flower")
    if "seat" in only: attempt(make, "seat", seat, (0, .1, 1.6), 12.5, "seat_admiral")
