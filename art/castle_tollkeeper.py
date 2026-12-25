"""The rookery of the Toll Keeper, her castle in four ranks, and the counting house she keeps as an ally in four levels. Worn slate, tarnished silver, violet cloth, pale lantern light; everything leans, and everywhere somebody counts.
    python art/build.py castle_tollkeeper.py [--only=castle,seat] [--shots] [--draft]          -> game/assets/towers/castle_tollkeeper.glb, seat_tollkeeper.glb
    --shots: art/shots/ck_<castle|seat>_<rank>_<d|n>.png, all ranks in the same frame, by day and by night; --draft: rough contact shade, no file written
Every part hangs under a node R<from>_<to>: it is there while from <= rank <= to. The castle stands on the flower of seven hexagons, its towers on the middles of the outer ones, the gate on the one at +Y.
Rank 1: a toll house with one crooked tower, a low wall, the toll bar. 2: walls, a gate with an abacus, a second tower. 3: the keep of the counting hall, four towers. 4: a leaning crown of five towers round the great lantern, ravens over all of it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
import footing, shapes
from footing import TOP
STONE, STONED = "a3a8c0", "7d829e"; ROOF = ("54508a", "484679", "605c98", "413e6c", "5a4a90"); DARK = "2b2742"
OLD = ("55607a", "485270", "64708c", "4d5272", "5a5a7e"); CREST = ("a9b2c6", "bcc4d4", "98a2ba", "c9d0de")          # worn slate of the first two ranks, violet from the third on, silver over it for the Legends
OAK, OAKD, OAKL = "6a5248", "46373a", "9b7f68"; PLASTER = "cdc6d6"; SILVER, SILVERL, TARN = "bcc4d2", "e6ebf2", "828a9c"
VIOLET, VIOLETL, VIOLETD = "7443b4", "a47fd8", "4c2f7c"; INK, SHEEN, BEAK = "2a2937", "565a80", "9aa0b2"; FROST = "glow_frost"
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
B = {}          # (from, to) -> its pieces
FL, KEYS, NODES = [], {}, []
T = 6.4          # one round of "idle"
def add(g, *L):
    for o in L:
        if isinstance(o, (list, tuple)): add(g, *o)
        elif o: B.setdefault(g, []).append(o)
def attempt(f, *a, **k):
    """Builds one part; if it fails it says so and the rest goes on."""
    try: return f(*a, **k)
    except Exception as e:
        import traceback; print("NOTE FAILED", f.__name__, a[:1], repr(e), [(q.lineno, q.name) for q in traceback.extract_tb(e.__traceback__)][-4:], flush=True); BAD.append(f.__name__)
BAD = []
# ================================================================ cheap crafted pieces
def stick(mb, p, q, w=.06, h=None, c=OAK, up=UP, ends=True):
    """A squared beam, 12 triangles, light from above."""
    p, q = V(p), V(q); h = h or w; z = (q-p).normalized(); x = z.cross(V(up)); x = z.cross(V((0, 1, 0))) if x.length < .05 else x; x.normalize(); y = x.cross(z); K = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    a, b = ([e+x*w/2*i+y*h/2*j for i, j in K] for e in (p, q))
    for i in range(4): j = (i+1) % 4; n = (a[i]+a[j])/2-p; f = n.normalized().z; mb.face((a[i], a[j], b[j], b[i]), mul(c, 1.35 if f > .5 else .6 if f < -.5 else 1.0), n)
    if ends: mb.face(a, mul(c, 1.2), -z); mb.face(b, mul(c, 1.2), z)
def masonry(P0, P1, z0, z1, rows, bw=.24, seed=1, c=STONE, low=STONED, lift=.030, cap=True):
    """A wall of worn slate blocks round any convex outline (corners P0 at the foot, P1 at the top, counter-clockwise). Its blocks meet at the corners; 6 to 8 triangles each, no undersides."""
    R = random.Random(seed); N = len(P0); Q0, Q1 = footing.offset(P0, -lift), footing.offset(P1, -lift); mb = MB(); hs = [(1.15-.3*i/max(1, rows-1))*R.uniform(.86, 1.14) for i in range(rows)]; f = (z1-z0)/sum(hs); z = z0; jt = mul(mix(c, "8f8794", .3), .50)
    def pt(k, t, zz, l): u = (zz-z0)/(z1-z0); k2 = (k+1) % N; g = lambda A, B_: (V((*A[k], 0)).lerp(V((*B_[k], 0)), u)).lerp(V((*A[k2], 0)).lerp(V((*B_[k2], 0)), u), t); return g(P0, P1).lerp(g(Q0, Q1), l)+UP*zz
    Z = [z0+(z1-z0)*i/max(1, rows//2) for i in range(max(1, rows//2)+1)]          # the joints in bands, so that they follow a crooked tower and never cover its stones
    for k in range(N):
        for a, b in zip(Z, Z[1:]): mb.face((pt(k, 0, a, .1), pt(k, 1, a, .1), pt(k, 1, b, .1), pt(k, 0, b, .1)), jt, pt(k, .5, z0, 1)-pt(k, .5, z0, 0))
    if cap: mb.face([pt(k, 0, z1-.003, .5) for k in range(N)], mul(c, .75), UP)
    for i in range(rows):
        zb = z+hs[i]*f; e = i/max(1, rows-1)
        for k in range(N):
            w = (pt(k, 1, z, 0)-pt(k, 0, z, 0)).length; m = max(1, round(w/bw)); J = [0]+[(j+(.32 if (i+k) % 2 else .68))/m+R.uniform(-.10, .10)/m for j in range(m)]+[1]; J = [x for n, x in enumerate(J) if n in (0, len(J)-1) or .12/m < x < 1-.12/m]; o = pt(k, .5, z, 1)-pt(k, .5, z, 0)
            for a, b in zip(J, J[1:]):
                l = R.uniform(.75, 1.35) if a and b < 1 else 1.0; g = .010/w; a_, b_ = a+(g if a else 0), b-(g if b < 1 else 0); y0, y1 = z+.006, zb-.006; cc = stone_color(mix(low, c, min(1, .35+.8*e)), R); cc = mul(cc, R.uniform(.90, 1.10)); n = R.random(); d = .035 if n < .18 else 0
                A, B_, C_, D = pt(k, a_, y0, l), pt(k, b_, y0, l), pt(k, b_, y1-d, l), pt(k, a_, y1-(.03 if n > .86 else 0), l); mb.face((A, B_, C_, D), [mul(cc, .86), mul(cc, .86), mul(cc, 1.08), mul(cc, 1.08)], o)
                E_, F_ = pt(k, b_+(g*.5 if b < 1 else 0), y1+.004, .1), pt(k, a_-(g*.5 if a else 0), y1+.004, .1); mb.face((D, C_, E_, F_), mix(mul(cc, 1.2), "snow", .28), UP)
                if a: mb.face((A, D, F_, pt(k, a_-g*.5, y0, .1)), mul(cc, 1.02), pt(k, 0, z, 0)-pt(k, 1, z, 0))
                if b < 1: mb.face((B_, C_, E_, pt(k, b_+g*.5, y0, .1)), mul(cc, .68), pt(k, 1, z, 0)-pt(k, 0, z, 0))
        z = zb
    return mb.obj(name="masonry")
def many(R0, R1, z0, z1, rows, n=2, seed=1, sides=6, **k): q = lambda r: [(r*math.cos(2*math.pi*i/sides), r*math.sin(2*math.pi*i/sides)) for i in range(sides)]; return masonry(q(R0), q(R1), z0, z1, rows, 2*R0*math.sin(math.pi/sides)/n, seed, **k)
def four(w, d, z0, z1, rows, bw=.24, seed=1, lean=0.0, **k): q = lambda e: [(x*(w/2-e), y*(d/2-e)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return masonry(q(0), q(lean), z0, z1, rows, bw, seed, **k)
def banner(w=.32, h=.75, seed=1, coin=True):
    """Violet cloth with a silver hem, facing +Y, hung from the origin; ~70 triangles."""
    R = random.Random(seed); X = (-1, -.80, -.27, .27, .80, 1); Y = (.0, .4, 1, -.5, .5, 0); Z = (0, .35, .75, 1); f = .030; sg = R.choice((1, -1)); mb = MB()
    q = lambda i, j: V((X[i]*w/2, .035+f*Y[i]*sg*(.3+Z[j]), -Z[j]*(h*(1.0 if abs(X[i]) == 1 else 1.05 if abs(X[i]) > .5 else 1.17))))
    for j in range(3):
        for i in range(5): cc = SILVER if i in (0, 4) else VIOLET; t = (1.12, 1.18, .84, 1.12, .92)[i]*(1.04-.10*j); mb.face((q(i, j), q(i+1, j), q(i+1, j+1), q(i, j+1)), mul(cc, t), (0, 1, 0))
    for i in range(5): a, b = q(i, 3), q(i+1, 3); mb.face((a, b, b-UP*.045, a-UP*.045), mul(SILVER, 1.05), (0, 1, 0))
    stick(mb, (-w/2-.05, .035, .0), (w/2+.05, .035, 0), .035, c=TARN); L = [spare(mb.obj(name="banner"))]
    if coin:
        m2 = MB(); r = w*.29; m2.face([V((r*math.cos(math.pi/4*i), .088, r*math.sin(math.pi/4*i)-h*.5)) for i in range(8)], SILVERL, (0, 1, 0)); m2.face([V((x*r, .093, zz*r-h*.5)) for x, zz in ((-.5, .28), (-.1, .5), (.25, .38), (.72, -.05), (.18, .02), (-.05, -.5), (-.42, -.2))], VIOLETD, (0, 1, 0)); L.append(m2.obj(name="coin"))
    return L
def pane(w=.13, h=.28, glow="glow_window", frame=TARN, sill=True):
    """A lit pointed window with a silver frame and lead bars, facing +Y: ~36 triangles."""
    P, Q = arch(w, h, 2), arch(w+.055, h+.045, 2); g, m = MB(), MB(); g.face([V((x, .016, z)) for x, z in P], "gold", (0, 1, 0))
    for i in range(len(P)):
        j = (i+1) % len(P); a, b, e, f = V((P[i][0], .034, P[i][1])), V((P[j][0], .034, P[j][1])), V((Q[j][0], .030, Q[j][1]-.018)), V((Q[i][0], .030, Q[i][1]-.018)); m.face((a, b, e, f), mul(frame, 1.25 if a.z+b.z > h else 1.0), (0, 1, 0)); d = V((0, .06, 0)); sill and m.face((f, e, e-d, f-d), mul(frame, .8), (e+f)/2-V((0, 0, h/2)))
    for a, b in (((0, 0), (0, h*.9)), ((-w/2, h*.42), (w/2, h*.42))): a, b = V((a[0], .022, a[1])), V((b[0], .022, b[1])); s = (b-a).cross(V((0, 1, 0))).normalized()*.007; m.face((a-s, b-s, b+s, a+s), OAKD, (0, 1, 0))
    if sill: stick(m, (-w/2-.05, .035, -.03), (w/2+.05, .035, -.03), .07, .035, SILVER)
    return join([g.obj(glow), m.obj()], "pane")
def small_door(w=.25, h=.42):
    """Planks under a lit arch, in a frame of slate, facing +Y: ~40 triangles."""
    mb, g = MB(), MB(); y = .03; k = h*.62; n = 3
    for i in range(n): a, b = -w/2+w*i/n+.004, -w/2+w*(i+1)/n-.004; c = mul(OAK, (1.0, 1.22, .9)[i]); mb.face((V((a, y, 0)), V((b, y, 0)), V((b, y, k)), V((a, y, k))), [mul(c, .75), mul(c, .75), mul(c, 1.1), mul(c, 1.1)], (0, 1, 0))
    P = arch(w, h, 2); g.face([V((x, y-.01, max(z, k))) for x, z in P], "gold", (0, 1, 0)); Q = arch(w+.12, h+.07, 2); P, Q = P[1:]+P[:1], Q[1:]+Q[:1]
    for i in range(len(P)-1): a, b, e, f = (V((q[0], .055, q[1])) for q in (P[i], P[i+1], Q[i+1], Q[i])); d = V((0, .08, 0)); mb.face((a, b, e, f), mul(STONE, 1.12 if i % 2 else .98), (0, 1, 0)); mb.face((f, e, e-d, f-d), mul(STONE, .85), (e+f)/2-V((0, 0, h/3)))
    stick(mb, (-w/2, .035, k), (w/2, .035, k), .035, c=OAKL); stick(mb, (-w/2-.05, .09, .0), (w/2+.05, .09, 0), .14, .05, STONE); stick(mb, (w*.2, .045, k*.5), (w*.34, .045, k*.5), .03, c=SILVERL); return join([mb.obj(name="door"), g.obj("glow_window")], "door")
def loft(r, z, h, panes=(), two=False, pw=.15, seed=1, glow="glow_window", sill=True):
    """A timbered storey that stands out over the wall below: six sides, posts, braces, lit windows."""
    R = random.Random(seed); w, pl = MB(), MB(); C = lambda k, q, zz: hx(q, 60*k, zz); L = [lathe([(r*.70, z-.24), (r*.98, z-.01)], color=mul(OAKD, .8), sides=6, bevel=0)]
    for k in range(6):
        m = hx(1, 60*k+30); t = R.uniform(.92, 1.06); pl.face((C(k, r*.95, z), C(k+1, r*.95, z), C(k+1, r*.95, z+h), C(k, r*.95, z+h)), [mul(PLASTER, .80*t), mul(PLASTER, .80*t), mul(PLASTER, t), mul(PLASTER, t)], m)
        stick(w, C(k, r*.985, z-.03), C(k, r*.985, z+h+.02), .075, up=m); stick(w, C(k, r*.99, z+.01), C(k+1, r*.99, z+.01), .06, .08, OAKL, ends=False); stick(w, C(k, r*.98, z+h-.02), C(k+1, r*.98, z+h-.02), .05, .06, ends=False); stick(w, C(k, r*.66, z-.30), C(k, r*.97, z-.02), .06, .07, ends=False)
        if k in panes:
            for x in ((-.24, .24) if two else (0,)): o = pane(pw, h*.76, glow, sill=sill); place(o, (x*r, 0, 0)); L.append(at_ang(o, r*.95*.866, 60*k+30, z+h*.17))
            if two: a = C(k, r*.965, 0).lerp(C(k+1, r*.965, 0), .5); stick(w, a+UP*z, a+UP*(z+h), .05)
        else: a, b = (C(k, r*.965, z+.04), C(k+1, r*.965, z+h-.05)) if k % 2 else (C(k+1, r*.965, z+.04), C(k, r*.965, z+h-.05)); stick(w, a, b, .05, .02, up=m, ends=False)
    return L+[w.obj(name="timber"), pl.obj(name="plaster")]
def hat(R, z, h, rows=7, w=.15, seed=1, tip=.16, tang=0, top=0.0, curve=1.45, colors=ROOF, rw=.026, vane=True, sides=6, ridge_=SILVER, crest=2.0):
    """A crooked witch's hat of slates with silver ridges; its tip bends toward `tang`. ~450 triangles at R = .6."""
    Q = random.Random(seed); rad = lambda t: top+(R-top)*max(0, 1-t)**curve; d = hx(1, tang); bend = lambda t: d*tip*max(0, t)**2.0; mb = MB()
    def pt(k, u, t, l=0.0): a, b = hx(1, 360*k/sides), hx(1, 360*(k+1)/sides); return a.lerp(b, u)*(rad(t)+l)+bend(t)+UP*(z+h*t+l*.4)
    for i in range(rows):
        t0, t1 = i/rows, min(1, (i+1.28)/rows); m = max(1, round(2*rad(t0+.3/rows)*math.sin(math.pi/sides)/w))
        for k in range(sides):
            n = hx(1, 360*(k+.5)/sides, .5); J = [0]+[(j+(.5 if i % 2 else 1)+Q.uniform(-.13, .13))/m for j in range(m if i % 2 else m-1)]+[1]
            for a, b in zip(J, J[1:]):
                s = Q.uniform(-.22, .04)/rows if i else -.02/rows; e = Q.uniform(-.07, .07)/rows; l = Q.uniform(.026, .042); c = mul(Q.choice(CREST if t0+Q.uniform(-.06, .06) >= crest else colors), Q.uniform(.86, 1.16)); g = .012; A, D = pt(k, a+g, t0+s+e, l), pt(k, b-g, t0+s-e, l); E, F = pt(k, b-g, t1, .004), pt(k, a+g, t1, .004)
                mb.face((A, D, E, F), [mul(c, 1.28), mul(c, 1.28), mul(c, .80), mul(c, .80)], n); mb.face((pt(k, a+g, t0+s+e, -.004), pt(k, b-g, t0+s-e, -.004), D, A), mul(c, .5), n-UP)
    L = [spare(mb.obj(name="slates"))]; core = MB(); N = 5; Z_ = ((-.045, .055), (.03, .0), (.16, 0), (.36, 0), (.62, 0), (.95, 0)) if rows > 6 else ((-.045, .055), (.03, .0), (.30, 0), (.95, 0))
    for k in range(sides):
        for j in range(N): core.face((pt(k, 0, j/N, -.006), pt(k, 1, j/N, -.006), pt(k, 1, (j+1)/N, -.006), pt(k, 0, (j+1)/N, -.006)), DARK, hx(1, 360*(k+.5)/sides, .4))
        core.face((pt(k, 0, 0, -.006), pt(k, 1, 0, -.006), pt(k, 1, 0, 0)*0+hx(R*.55, 360*(k+1)/sides, z+.02), hx(R*.55, 360*k/sides, z+.02)), mul(DARK, .8), -UP)
        L.append(tube([pt(k, 0, t, .030)+UP*u for t, u in Z_], [rw*.5, rw*1.25, rw, rw*.95, rw*.85, rw*.7][:len(Z_)], lambda p, n: mul(ridge_, 1.2 if n.z > .3 else .8), 4, "metal"))
    L.append(core.obj(name="core"))
    if vane: e = pt(0, 0, 1)*0+bend(1)+UP*(z+h); L.append(lathe([(.045, -.06), (.055, -.01), (.022, .03), (.040, .075), (.016, .11), (0, .26)], e, SILVERL, 6, bevel=0, kind="metal"))
    return L
def bird(k=1.5, seed=1, spread=0.0):
    """A raven of few faces, facing +Y, feet at the origin; spread = how far the wings are open. ~90 triangles."""
    f = lambda p, n: mix(INK, SHEEN, max(0, min(1, .1+.8*n.z))); L = [tube([(0, -.115, .075), (0, -.03, .10), (0, .045, .145), (0, .075, .185)], [.022, .062, .055, .034], f, 6), tube([(0, .045, .205), (0, .080, .215), (0, .115, .205)], [.028, .046, .024], f, 6), tube([(0, .105, .207), (0, .150, .200), (0, .195, .178)], [.024, .018, 0], BEAK, 4)]; mb = MB()
    for s in (1, -1):
        for u in (1, -1):
            if spread: a, b, c, d = V((s*.03, .045, .15)), V((s*.24, .075, .20)), V((s*.40, -.03, .17)), V((s*.04, -.09, .13)); mb.face([p+UP*.004*u for p in (a, b, c, V((s*.24, -.09, .165)), d)], mul(SHEEN if u > 0 else INK, 1.1), UP*u)
            else: o = V((s, 0, .35)); mb.face([V((s*x, y, zz))+o*.004*u for x, y, zz in ((.050, .050, .155), (.074, -.01, .125), (.060, -.165, .055), (.030, -.090, .130))], mul(VIOLETD if seed % 3 == 0 else SHEEN, .9 if u > 0 else .5), o*u)
        mb.face([V((s*(.046), .082, .226)), V((s*.044, .094, .217)), V((s*.047, .082, .210)), V((s*.050, .072, .217))], "ffffff", (s, .2, .1))
    for u in (1, -1): mb.face([V((x, y, zz+.004*u)) for x, y, zz in ((-.022, -.09, .085), (.022, -.09, .085), (.042, -.235, .045), (0, -.250, .042), (-.042, -.235, .045))], mul(INK, 1.5 if u > 0 else .8), UP*u)
    if not spread: [stick(mb, (s*.022, .0, .085), (s*.022, .012, 0), .010, c="6d7080") for s in (1, -1)]
    return [place(o, scale=k) for o in L+[mb.obj(name="feathers")]]
def nest(r=.20, seed=1, silver=True):
    """Twigs woven round a hollow; inside lies what glitters."""
    R = random.Random(seed); mb = MB(); L = [lathe([(r*.55, 0), (r*.95, r*.30), (r, r*.52), (r*.72, r*.50), (r*.45, r*.28), (0, r*.24)], color=lambda p, n: mul("6b5346", 1.15 if n.z > .3 else .75), sides=8, bevel=0)]
    for i in range(16): a = i*360/16+R.uniform(-9, 9); z = r*R.uniform(.12, .56); stick(mb, hx(r*R.uniform(.92, 1.06), a, z), hx(r*R.uniform(1.0, 1.32), a+R.uniform(48, 80), z+R.uniform(-.03, .07)), .017, c=R.choice(("8a6d58", "5a463c", "a58a70")))
    if silver: [L.append(ball(r*.20, hx(r*.24, 120*i+20, r*.38), ("dfe9f2", "c9bfe6", "eef2f8")[i], (1, 1, 1.25), 1)) for i in range(3)]
    return L+[mb.obj(name="twigs")]
def great_nest(r=.8, n=34, w=.045, seed=1, eggs=True):
    """A nest one sees from afar: a thick ring of dark branches with silver ones between them; its rim about .5 r high. ~550 triangles."""
    R = random.Random(seed); mb = MB(); L = [lathe([(r*.52, -.02), (r*.90, r*.16), (r*1.02, r*.36), (r*.90, r*.50), (r*.70, r*.42), (r*.52, r*.20), (0, r*.14)], color=lambda p, m: mul("4f3f3c", 1.25 if m.z > .3 else .7), sides=12, bevel=0)]
    for i in range(n):
        a = i*360/n+R.uniform(-6, 6); u = (i % 3)/2; z = r*(.10+.40*u)+R.uniform(-.03, .03); q = r*(.90+.16*u); mb_c = SILVER if i % 7 == 3 else R.choice(("7d6354", "5a463f", "98806c", "6b5148")); l = R.uniform(40, 62); stick(mb, hx(q*R.uniform(.96, 1.02), a, z), hx(q*R.uniform(1.0, 1.20), a+l, z+R.uniform(-.03, .11)), w*R.uniform(.8, 1.15), c=mb_c)
    if eggs: L += scatter(16, r*.56, seed, lambda q: r*.19, .055)+[ball(r*.26, hx(r*.34, 120*i+25, r*.38), ("dfe9f2", "c3b4ea", "eef2f8")[i], (1, 1, 1.3), 2) for i in range(3)]
    return L+[mb.obj(name="twigs")]
def lamp(s=1.6, n=6):
    """A hanging lantern of pale light, its ring at the origin."""
    k = lambda P, c, kind="metal": lathe([(r*s, z*s) for r, z in P], color=c, sides=n, bevel=0, kind=kind); return [k([(.060, -.090), (.046, -.074), (.014, -.040), (0, -.0)], TARN), k([(.042, -.262), (.060, -.246), (.058, -.228)], TARN), k([(.046, -.230), (.066, -.160), (.050, -.088)], "gold", FROST)]
def lamp_post(h=.95, ang=0, s=1.7, seed=1):
    """A crooked pole that holds a lantern out toward `ang`."""
    mb = MB(); a, b, c = V((0, 0, 0)), hx(-.05, ang, h*.6), hx(.02, ang, h); stick(mb, a, b, .075, c=OAKD); stick(mb, b, c, .065, c=OAKD); e = hx(.26, ang, h+.05); stick(mb, c-UP*.02, e, .05, c=OAKD); stick(mb, c.lerp(e, .55), b.lerp(c, .55), .035, c=OAKD); return [mb.obj(name="post")]+[place(o, e-UP*.03) for o in lamp(s)]
def disc(r, th=.03, c=SILVER, kind="metal", mark=True, sides=12):
    """A coin that stands, faces to +Y and -Y, a raven's beak pressed into it."""
    b = [aim(lathe([(r*.88, 0), (r, th*.3), (r, th*.7), (r*.88, th), (r*.74, th*.86)], color=lambda p, n: mul(c, .85 if abs(n.z) > .95 else 1.2), sides=sides, bevel=0, kind=kind), (0, -th/2, 0), (0, 1, 0))]; mb = MB()
    if mark: [mb.face([V((x*r, s*(th/2+.006), zz*r)) for x, zz in ((-.5, .28), (-.1, .5), (.25, .38), (.72, -.05), (.18, .02), (-.05, -.5), (-.42, -.2))], VIOLETD, (0, s, 0)) for s in (1, -1)]
    return b+[mb.obj(name="mark")]
def abacus(w=.9, h=.5, rods=3, beads=7, seed=1):
    """The great abacus: a dark frame, rods of silver, beads of silver and violet; faces +Y, its lower edge at z = 0."""
    R = random.Random(seed); mb, mt = MB(), MB(); y = .05; [stick(mb, (s*w/2, y, -.04), (s*w/2, y, h+.05), .075, .09, OAKL) for s in (1, -1)]; [stick(mb, (-w/2-.05, y, z), (w/2+.05, y, z), .09, .07, OAKL) for z in (0, h)]; L = []; mb.face([V((x*w/2, .0, z*h)) for x, z in ((-1, 0), (1, 0), (1, 1), (-1, 1))], DARK, (0, 1, 0)); r = min(.078, h/rods*.42)
    for i in range(rods):
        z = h*(i+.5)/rods; stick(mt, (-w/2, y, z), (w/2, y, z), .018, c=SILVERL); m = R.randint(2, beads-2)
        for j in range(beads): x = (-w/2+.075+j*r*1.12 if j < m else w/2-.075-(beads-1-j)*r*1.12); L.append(aim(lathe([(r*.35, -r*.52), (r, 0), (r*.35, r*.52)], color=(VIOLETL if (i+j) % 3 == 0 else SILVERL), sides=7, bevel=0, kind="vc"), (x, y, z), (1, 0, 0)))
    return L+[mb.obj(name="frame"), mt.obj("metal")]
def coffer(w=.42, d=.28, h=.30, seed=1, open_=True):
    """A strongbox with silver bands, heaped with silver when open. Its front is +Y."""
    R = random.Random(seed); mb, mt = MB(), MB(); k = h*.62; P = [(-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)]
    for i in range(4): a, b = P[i], P[(i+1) % 4]; n = V((a[0]+b[0], a[1]+b[1], 0)); mb.face((V((*a, 0)), V((*b, 0)), V((*b, k)), V((*a, k))), [mul(OAK, .8), mul(OAK, .8), mul(OAK, 1.15), mul(OAK, 1.15)], n)
    for x in (-w*.34, 0, w*.34): stick(mt, (x, d/2+.008, 0), (x, d/2+.008, k), .045, .016, SILVER, (0, 1, 0))
    q = [(-d/2, 0), (d/2, 0), (d/2*.86, h*.26), (0, h*.40), (-d/2*.86, h*.26)]; lid = [cprism(q, w+.02, color=lambda p, n: mul(OAK, 1.4 if n.z > .4 else .95))]+[cprism([(y*1.05, z*1.07) for y, z in q], .045, (0, x, 0), SILVER, kind="metal") for x in (-w*.34, w*.34)]
    lid = [place(o, rot=(0, 0, 90)) for o in lid]; L = [mb.obj(name="box"), mt.obj("metal")]
    if open_:
        L += [place(place(o, (0, d/2, 0)), (0, -d/2, k), (62, 0, 0)) for o in lid]; L.append(lathe([(1, 0), (.7, .42), (.3, .8), (0, 1)], color=lambda p, n: mul(SILVER, R.uniform(.75, 1.2)), sides=8, bevel=0)); place(L[-1], (0, 0, k-.03), (0, 0, 22), (w*.47, d*.46, .15)); L += scatter(8, w*.34, seed, z=lambda q: k+.10*(1-q))
    else: L += [place(o, (0, 0, k)) for o in lid]
    return L
def scatter(n, r, seed=1, z=lambda q: .004, s=.042):
    """Single coins, lying as they fell: 16 triangles each."""
    R = random.Random(seed); mb = MB()
    for _ in range(n):
        q, a = R.uniform(.1, 1), R.uniform(0, 360); m = hx(r*q, a, z(q)); M = Euler((R.uniform(-.42, .42), R.uniform(-.42, .42), R.uniform(0, 1))).to_matrix(); k = R.uniform(.95, 1.25); P = [m+M @ hx(s, 60*i, .015) for i in range(6)]; mb.face(P, mul(SILVER, k), UP)
        for i in range(6): p, e = P[i], P[(i+1) % 6]; mb.face((p, e, e-UP*.022, p-UP*.022), mul(SILVER, .55), (p+e)/2-m)
    return [mb.obj(name="coins")]
def heap(r=.3, h=.2, n=12, seed=1):
    R = random.Random(seed); return [lathe([(r, 0), (r*.74, h*.45), (r*.34, h*.86), (0, h)], color=lambda p, m: mul(SILVER, R.uniform(.62, 1.1)), sides=10, bevel=0)]+scatter(n, r*.95, seed, lambda q: h*(1-q)+.012)
def plume(l=.7, w=.2, c=SILVER, kind="metal"):
    """One great feather of silver, standing up, broad side to +Y."""
    mb = MB(); K = [(0, .30), (.25, .85), (.60, 1.0), (.86, .62)]
    for u in (1, -1):
        for s in (1, -1):
            E = [V((s*w/2*b, 0, l*a)) for a, b in K]; M = [V((0, .028*u, l*a)) for a in (0, .25, .60, .86)]; t = V((0, 0, l))
            for i in range(3): f = (1.15 if s > 0 else .84)*(1 if i % 2 else .94); f0, f1 = (mix(c, INK, t_) for t_ in ((.55, .18, 0, 0) if kind == "vc" else (0,)*4)[i:i+2]); mb.face((M[i], E[i], E[i+1], M[i+1]), [mul(f0, f), mul(f0, f), mul(f1, f), mul(f1, f)], (s*.2, u, 0))
            mb.face((M[3], E[3], t), mul(c, 1.2 if s > 0 else .95), (s*.2, u, 0))
    return mb.obj(kind, "plume")
class Crook:
    """Where a tower stands and how it leans: `out` = how far it leans away from the middle per unit of height, `side` = how much it winds. Pieces are made upright at the origin, +X away from the middle."""
    def __init__(s, ang, r=3**.5, out=.06, more=.012, side=.05, turn=1.6, ph=0.0, at=None): s.a, s.o, s.u, s.v = ang, V(at) if at else hx(r, ang), hx(1, ang), hx(1, ang+90); s.k = (out, more, side, turn, ph)
    def warp(s, p): z = max(0, p.z-TOP); o, m, d, t, ph = s.k; return p+s.u*(o*z+m*z*z)+s.v*d*(math.sin(z*t+ph)-math.sin(ph))
    def pt(s, p): p = V(p); return s.warp(s.o+Matrix.Rotation(math.radians(s.a), 3, "Z") @ p)
    def put(s, *L):
        out = []
        for o in L:
            if isinstance(o, (list, tuple)): out += s.put(*o); continue
            if not o: continue
            M = Matrix.Rotation(math.radians(s.a), 3, "Z")
            for v in o.data.vertices: v.co = s.warp(s.o+M @ v.co)
            out.append(o)
        return out
    def rigid(s, L, p, yaw=0): q = s.pt(p); return [place(o, q, (0, 0, s.a+yaw)) for o in L]
def shaft(r0, r1, z0, z1, rows, seed, n=2): return many(r0, r1, z0, z1, rows, n, seed)
def perch(W, g, r, z, a, l=.34, seed=1, bird_=True, k=1.5):
    """A pole out of the wall with a crossbar and somebody on it. a = angle in the tower's own frame."""
    mb = MB(); p, q = hx(r*.8, a, z), hx(r+l, a, z+.05); stick(mb, p, q, .042, c=OAKL); t = hx(1, a+90)*.13; stick(mb, q-hx(.05, a)-t, q-hx(.05, a)+t, .034, c=OAKL); add(g, W.put(mb.obj(name="perch")))
    if bird_: add(g, W.rigid(bird(k, seed), q-hx(.05, a)+UP*.015, a-90+random.Random(seed).uniform(-50, 50)))
def slit(W, g, r, z, faces, glow="glow_window", w=.15, h=.35):
    for k in faces: add(g, W.put(at_ang(pane(w, h, glow), r*.866+.012, 60*k+30, z)))
def flag(g, at, ang=300, l=.56, h=.21, ph=0.0): FL.append((g, V(at), ang, l, h, ph))
def pole_flag(W, g, top, tip, tang, **k):
    """A flag on the tip of a hat."""
    e = W.pt(hx(tip, tang, top)); add(g, place(lathe([(.016, 0), (.014, .44), (.03, .46), (0, .52)], color=SILVER, sides=5, bevel=0, kind="metal"), e)); flag(g, e+UP*.33, **k)
def slate_ground(shape, violet=True, bare=False, c="8a8fac"):
    """footing.pave in worn slate; the stones that look out are violet with a silver arrow."""
    own = [getattr(footing, n) for n in ("moss", "moss_line", "crack", "tuft")]
    if bare: footing.moss = footing.moss_line = footing.crack = footing.tuft = lambda *a, **k: None          # the house has few triangles to spare
    o = footing.pave(shape, front=None if violet else False); footing.moss, footing.moss_line, footing.crack, footing.tuft = own; la = o.data.color_attributes["Col"].data
    for p in o.data.polygons:
        metal = o.data.materials[p.material_index].name.startswith("metal")
        for i in p.loop_indices: r, g, b = la[i].color[:3]; l = .35*r+.5*g+.15*b; q = mul(SILVER, 1) if metal else mul(VIOLET, .8+l*1.2) if b > 1.6*r else (r*.72, g*.80, b*.92) if g > 1.12*r else mul(c, .20+1.0*l); la[i].color = (*q[:3], 1)
    return o
# ================================================================ the castle
A1, A2, A3, A4, A5 = 270, 150, 330, 210, 30          # her towers in the order in which they come
def curtain(a, seed):
    """Slate wall between the outer hexagons at the angles a and a+60: low at first, a rampart from rank 2 on."""
    p, q = hx(3**.5, a), hx(3**.5, a+60); u = (q-p).normalized(); n = V((u.y, -u.x, 0)); p, q = p+u*(.42 if a != 90 else .92), q-u*(.42 if a != 30 else .92); L = (q-p).length; R = random.Random(seed); xy = lambda v: (v.x, v.y); m = max(2, round(L/.30))
    out = [xy(v) for v in (p+n*.13, q+n*.13, q-n*.13, p-n*.13)]; add((1, 4), masonry(out, out, TOP-.03, .46, 2, .30, seed)); add((2, 4), masonry(out, out, .45, .94, 2, .30, seed+9))
    for g, z, w in (((1, 1), .46, .34), ((2, 4), .92, .36)):          # coping of slate slabs
        N = max(2, round(L/.36)); mb = MB(); J = [i/N for i in range(N+1)]
        for i in range(N): a_, b_ = p.lerp(q, J[i]+.008), p.lerp(q, J[i+1]-.008); z_ = z+R.uniform(-.012, .012); stick(mb, a_+UP*(z_+.025), b_+UP*(z_+.025+R.uniform(-.015, .015)), w, .05, mul(STONE, R.uniform(.66, .84)))
        add(g, mb.obj(name="coping"))
    N = max(2, round(L/.40))          # teeth like upright tail feathers, no two alike
    for i in range(N):
        x = p.lerp(q, (i+.5)/N)+n*.09; w = .19; h = R.uniform(.24, .33); o = cprism([(-w/2, 0), (w/2, 0), (w*.54, h*.66), (w*.08, h), (-w*.5, h*.72)], .09, color=mul(STONE, R.uniform(.80, 1.02)), ch=.012); ang = math.degrees(math.atan2(u.y, u.x)); add((2, 4), place(o, x+UP*.955, (R.uniform(-4, 4), R.uniform(-7, 7), ang)))
def pier(ang, g=(1, 1)):
    """A corner of the wall that has no tower yet: a stout pier, a lantern on a crooked pole."""
    p = hx(3**.5, ang); h = .60 if g[1] == 1 else 1.08; add(g, place(many(.40, .34, TOP-.03, h, 3 if h < 1 else 4, 2, ang), p), place(lathe([(.41, h-.01), (.42, h+.05), (.12, h+.13), (0, h+.13)], color=mul(STONE, .72), sides=6, bevel=0), p), [place(o, p+UP*(h+.10)) for o in lamp_post(.80, ang, 1.9)])
def root(i):
    """Where two hexagons of her ground meet the wall goes on down as damp slate: the land beside the castle may lie lower, or the player digs. From rank 3 on her cloth hangs down it."""
    p = hx(2.0, 60*i); t = (0, 0, 60*i-22.5); o = many(.52, .43, -1.45, .03, 6, 1, 80+i, 8, c="747994", low="33374b"); bm = bmesh.new(); bm.from_mesh(o.data); d = hx(1, 22.5); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().dot(d) < -.12], context="FACES"); bm.to_mesh(o.data); bm.free()
    add((1, 4), place(o, p, t), place(lathe([(.42, .0), (.49, .02), (.49, TOP-.03), (.45, TOP-.012), (0, TOP-.012)], color=lambda q, n: mul("7e839f", 1.12 if n.z > .5 else .72), sides=8, bevel=0), p, t))
    add((3, 4), [place(at_ang(o, .49*math.cos(math.pi/8)+.035, 22.5, -.02), p, t) for o in banner(.27, .74, 90+i)])
def hats(g, W, *a, **k):
    """A hat for each kind of slates within the ranks g: worn, violet, with a silver crest."""
    for lo, hi, c, cr in ((1, 2, OLD, 2.0), (3, 3, ROOF, 2.0), (4, 4, ROOF, .50)):
        lo, hi = max(lo, g[0]), min(hi, g[1])
        if lo <= hi: add((lo, hi), W.put(hat(*a, colors=c, crest=cr, **k)))
def tower(ang, W, seed, r, zs, h=(1.35, 1.55, 1.75), tang=0, big=.24):
    """One crooked, slender tower. zs = {rank: height of its wall}: it comes with the first of these and grows at the others; loft, hat, perches and birds go up with it."""
    lh = .46; rr = lambda z: r*(1-.055*max(0, z-TOP)); R = random.Random(seed); fs = sorted(zs)
    for i, f in enumerate(fs):
        z = zs[f]; g = (f, fs[i+1]-1 if i+1 < len(fs) else 4); q = rr(z); z0 = zs[fs[i-1]] if i else TOP-.03; add((f, 4), W.put(shaft(rr(z0), q, z0-(.01 if i else 0), z, max(2, round((z-z0)/.26)), seed+i)))
        if i: slit(W, (f, 4), rr(z0), z0+(z-z0)*.22, (0, 2, 4), FROST if i == 2 else "glow_window")
        top = z+lh; H = h[i+3-len(fs)]; tip = .26+.08*i
        add(g, W.put(loft(q+.14, z, lh, (0, 1, 2, 3, 5) if i else (0, 2, 3, 4, 5), seed=seed+i, pw=.21))); hats(g, W, q+big+.03*i, top-.02, H, 7+i, .145, seed+i, tip, tang)
        perch(W, g, q+.10, z+.02, 40-70*i, .30, seed+i); perch(W, g, q+.10, z-.14, 190+60*i, .30, seed+i+5)
        if ang in (A1, A2) or f == 4: pole_flag(W, g, top+H+.10, tip, tang, ph=seed*.7+i)
        else: add(g, W.rigid(bird(1.6, seed), hx(tip, tang, top+H+.14), 90+R.uniform(-60, 60)))
        if f >= 3:
            for a in ((30, 210) if f == 4 else (-30,)): add(g, W.put([at_ang(o, q*.866+.05, a, z-.16) for o in banner(.27, .72, seed+i)]))
    slit(W, (fs[0], 4), r, .62, (0, 5) if zs[fs[0]] > 1.3 else (0,))
def gabled(d, w, zs, z1, H, seed=5, jet=.09, rows=7, n=10, bw=.24, srows=3, over=.16, sag=.10, m_=(3, 4), end=True, sill=True, slates_=(OLD,), win=.21):
    """A crooked house, ridge along Y: worn stone up to zs, a timbered storey that stands out by `jet` up to z1, a sagging roof of slates H high. d = depth along X, w = length. Gives its pieces and, apart, the slates in each palette of slates_."""
    L = [four(d, w, TOP-.03, zs, srows, bw, seed)]; w2, d2 = w+2*jet, d+2*jet; z0 = zs; mb, pl, SL = MB(), MB(), [MB() for _ in slates_]; C = [V((x*d2/2, y*w2/2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; h = z1-z0; R = random.Random(seed)
    for i in range(4):
        a, b = C[i], C[(i+1) % 4]; o = (a+b)/2; pl.face((a*.97+UP*z0, b*.97+UP*z0, b*.97+UP*z1, a*.97+UP*z1), [mul(PLASTER, .8), mul(PLASTER, .8), PLASTER, PLASTER], o); stick(mb, a+UP*(z0-.05), a+UP*(z1-.09), .085); stick(mb, a+UP*z0, b+UP*z0, .08, .10, OAKL); stick(mb, a*.985+UP*(z1-.09), b*.985+UP*(z1-.09), .06, ends=False); m = m_[i % 2]
        for j in range(1, m): e = a.lerp(b, j/m)*.985; stick(mb, e+UP*z0, e+UP*(z1-.06), .05, ends=False)
        for j in range(m):
            if (i+j) % 2 == 0: L.append(place(pane(win, h*.74, sill=sill), a.lerp(b, (j+.5)/m)*.97+UP*(z0+h*.18), (0, 0, math.degrees(math.atan2(o.y, o.x))-90)))
            else: stick(mb, a.lerp(b, j/m)*.98+UP*z0, a.lerp(b, (j+1)/m)*.98+UP*(z1-.08), .04, .02, up=o, ends=False)
    E = d2/2+over; Y = w2/2+over; ridge0, ridge1 = V((0, -Y, z1+H+.05)), V((0, Y, z1+H-.10))
    for s in (1, -1):
        a, b = V((s*E, -Y, z1-.13)), V((s*E, Y, z1-.13)); n_ = V((s*H, 0, E)).normalized(); at = lambda u, t: (a.lerp(b, u)).lerp(ridge0.lerp(ridge1, u), t)-UP*sag*math.sin(math.pi*u)*t-V((s*.05, 0, 0))*math.sin(math.pi*t)
        for i in range(rows):
            J = [0]+[(j+(.5 if i % 2 else 1)+R.uniform(-.13, .13))/n for j in range(n if i % 2 else n-1)]+[1]
            for u, v in zip(J, J[1:]):
                q = R.uniform(-.2, .04)/rows if i else 0; ci, cf = R.randrange(5), R.uniform(.86, 1.16); o = n_*R.uniform(.026, .044); t1 = min(1, (i+1.28)/rows); A, B_, C_, D = at(u+.004, i/rows+q)+o, at(v-.004, i/rows+q)+o, at(v-.004, t1)+o*.1, at(u+.004, t1)+o*.1
                for S, c in zip(SL, slates_): c = mul(c[ci], cf); S.face((A, B_, C_, D), [mul(c, 1.28), mul(c, 1.28), mul(c, .8), mul(c, .8)], n_); S.face((A-o*1.2, B_-o*1.2, B_, A), mul(c, .5), (s, 0, -.5))
        for k in range(4):          # what lies under the slates sags with them, or it comes through
            for t0, t1 in ((0, .5), (.5, 1)): P = [at(u, t)-n_*.030 for u, t in ((k/4, t0), (k/4+.25, t0), (k/4+.25, t1), (k/4, t1))]; pl.face(P, DARK, n_)
        for u in (0, 1): stick(mb, at(u, -.04), at(u, 1.03), .05, .10, OAKL)
    m2 = MB(); f = lambda u: ridge0.lerp(ridge1, u)-UP*sag*math.sin(math.pi*u)+UP*.02
    for u in range(4): stick(m2, f(u/4), f((u+1)/4), .07, .05, SILVER)
    for s in (1, -1):
        if not end and s < 0: continue
        y = s*(w2/2-.02); pl.face((V((-d2*.48, y, z1-.09)), V((d2*.48, y, z1-.09)), V((0, y, z1+H-.07))), [mul(PLASTER, .85), mul(PLASTER, .85), PLASTER], (0, s, 0)); stick(mb, (0, y, z1), (0, y, z1+H-.1), .06); stick(mb, (-d2*.22, y, z1+H*.36), (d2*.22, y, z1+H*.36), .05); L.append(place(pane(win, .32, sill=sill), (0, y+s*.025, z1+.04), (0, 0, 0 if s > 0 else 180)))
    return L+[m2.obj("metal", "ridge"), mb.obj(name="timber"), pl.obj(name="plaster")], [spare(S.obj(name="slates")) for S in SL]
def dormer(w=.34, h=.30, l=.42, colors=ROOF, rows=3, sill=True):
    """A lit window with a roof of its own, standing out of a slope; faces +Y, its foot at z = 0."""
    mb, pl = MB(), MB(); t = h+w*.62; pl.face([V((x, 0, z)) for x, z in ((-w/2, -.1), (w/2, -.1), (w/2, h), (0, t), (-w/2, h))], PLASTER, (0, 1, 0))
    for s in (1, -1):
        pl.face((V((s*w/2, 0, -.1)), V((s*w/2, -l, -.1)), V((s*w/2, -l, h)), V((s*w/2, 0, h))), mul(PLASTER, .72), (s, 0, 0)); stick(mb, (s*w/2, .01, -.08), (s*w/2, .01, h), .05); n = V((s*.62, 0, .5)); v_ = .10 if sill else .05; a, b = V((s*(w/2+.09), v_, h-.07)), V((0, v_, t+.05)); d = V((0, -l-v_, 0)); stick(mb, a-UP*.02, b-UP*.02, .035, .06, OAKL)
        for i in range(rows):
            for j in range(rows): e, f = a.lerp(b, j/rows-.02), a.lerp(b, (j+1.2)/rows if j < rows-1 else 1); o = n*(.03+.008*((i+j) % 2)); u, v = d*((i+.03)/rows), d*((i+.97)/rows); mb.face((e+u+o, e+v+o, f+v+o*.4, f+u+o*.4), mul(colors[(i*2+j) % len(colors)], 1.0+.12*((i+j) % 3-1)), n)
    m2 = MB(); stick(m2, (0, v_+.02, t+.07), (0, -l, t+.07), .045, c=SILVER); return [spare(mb.obj(name="dormer")), pl.obj(name="plaster"), m2.obj("metal"), place(pane(w*(.52 if sill else .62), h*.98, sill=sill), (0, .005, .02))]
def toll_house():
    """Rank 1 and 2: stone below, timber above, a roof that sags, joined to the first tower by a covered way."""
    g = (1, 2); W = Crook(90, 0, .0, .0, .11, 1.5, .3); w, d = 1.36, 1.04; z1, H, d2 = 1.32, 1.04, d+.18; L, S = gabled(d, w, .84, z1, H, sag=.16); L += S; R = random.Random(5)          # its front (+X) looks to the gate after the turn
    L.append(place(door(.30, .50, OAK, 3, c_stone=STONE, fan=True), (d/2+.015, .12, TOP-.02), (0, 0, -90)))
    # a crooked chimney with a nest on it
    L.append(place(four(.27, .27, 1.5, 2.55, 6, .16, 4), (-.26, -.50, 0))); add(g, W.put(*L)); add(g, W.rigid(nest(.19, 3), (-.26, -.50, 2.53))); add(g, W.rigid(bird(1.6, 4), (-.26, -.50, 2.62), -60)); add(g, W.rigid(bird(1.5, 7), (0, .30, z1+H-.06), 200))
    for s in (1, -1): add((2, 2), W.put([place(o, (s*.52, -.20 if s > 0 else .16, 1.50), (0, 0, -90*s)) for o in dormer(.40, .32, .46, OLD)]))          # rank 2: somebody has moved in under the slates
    # the sign over the door: a coin on an iron arm
    m3 = MB(); stick(m3, (d2/2, -.32, 1.12), (d2/2+.34, -.32, 1.16), .035, c=OAKD); add(g, W.put(m3.obj())); add(g, W.put([place(o, (d2/2+.24, -.32, .98)) for o in disc(.13)]))
    # the covered way to the tower
    a, b = hx(.45, A1, .92), hx(1.45, A1, 1.02); u = (b-a).normalized(); s_ = V((-u.y, u.x, 0)); m4 = MB(); q = MB()
    for s in (1, -1):
        stick(m4, a+s_*.18*s, b+s_*.18*s, .07, .09, OAKL); stick(m4, a+s_*.18*s+UP*.38, b+s_*.18*s+UP*.36, .05); q.face((a+s_*.17*s, b+s_*.17*s, b+s_*.17*s+UP*.37, a+s_*.17*s+UP*.38), PLASTER, s_*s); e, f = a+s_*.30*s+UP*.36, b+s_*.30*s+UP*.34; k0, k1 = a+UP*.68, b+UP*.62
        for i in range(5): q.face((e.lerp(f, i/5+.01), e.lerp(f, (i+1)/5-.01), k0.lerp(k1, (i+1)/5-.01), k0.lerp(k1, i/5+.01)), mul(OLD[i], R.uniform(.9, 1.15)), s_*s+UP)
    add(g, m4.obj(), q.obj())
def bar():
    """The toll bar before the gate, there from the first day: a striped beam with a stone to balance it."""
    g = (1, 4); y = 2.17; mb = MB(); [stick(mb, (x, y, TOP-.02), (x+.02, y, .78 if x < 0 else .62), .13, c=OAKD) for x in (-.62, .62)]; z = .66; N = 9
    for i in range(N): a, b = V((-.98+1.78*i/N, y+.0, z-.02+.05*i/N)), V((-.98+1.78*(i+1)/N, y, z-.02+.05*(i+1)/N)); stick(mb, a, b, .10, .10, VIOLET if i % 2 else SILVERL)
    add(g, mb.obj(name="bar"), cbox((.26, .24, .30), (-.98, y, z-.20), STONED, ch=.03), place(lathe([(.07, -.09), (.07, .09)], color=SILVER, sides=8, bevel=0, kind="metal"), (-.62, y, z), (90, 0, 0)), *[place(o, (.42, y, z-.04)) for o in lamp(1.5)]); add(g, [place(o, (.16, y, z+.07), (0, 0, 25)) for o in bird(1.5, 3)])
def booth():
    """Rank 1: the keeper's hut beside the bar, no bigger than she is."""
    g = (1, 1); W = Crook(90, 0, 0, 0, .05, 2.6); L = [place(four(.46, .46, TOP-.03, .55, 2, .2, 9), (1.70, -.70, 0))]; mb = MB()
    for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): stick(mb, (1.70+x*.21, -.70+y*.21, .5), (1.70+x*.21, -.70+y*.21, 1.05), .055)
    L += [mb.obj(), lathe([(.27, .52), (.29, .58)], (1.70, -.70, 0), OAKL, 4, bevel=0, spin=.5)]+[place(o, (1.70, -.70, 0), (0, 0, 45)) for o in hat(.46, 1.02, .72, 5, .14, 6, .10, 200, sides=4, colors=OLD)]; add(g, W.put(*L)); add(g, W.rigid(bird(1.9, 2), (1.72, -.70, .56), -60))
def gatehouse():
    """Rank 2 on: two leaning piers, a beam across them, the abacus on it. Rank 4: silver wings over it."""
    for s in (-1, 1):
        W = Crook(90, 3**.5, -.02, 0, .0, 1.5); W.o = V((s*.68, 3**.5, 0)); W.u = V((s, 0, 0)); W.v = V((0, 1, 0)); W.k = (.05, .02, .03, 1.6, 0)
        add((2, 4), W.put(shaft(.33, .28, TOP-.03, 1.42, 5, 20+s, 1), lathe([(.30, 1.40), (.37, 1.46), (.37, 1.52), (.30, 1.54)], color=mul(STONE, .92), sides=6, bevel=0)))
        hats((2, 3), W, .46, 1.54, .80, 6, .14, 22+s, .10, 90*s); add((4, 4), W.put(shaft(.28, .25, 1.53, 2.02, 2, 26+s, 1), loft(.37, 2.02, .34, (0, 1, 2, 3, 5), pw=.13, seed=s+3), hat(.52, 2.34, 1.05, 7, .14, 24+s, .14, 90*s, crest=.50)))
        slit(W, (2, 4), .32, .72, (0, 1), FROST, .10, .24); add((3, 4), W.put([place(o, (.30, 0, 1.30), (0, 0, -90)) for o in banner(.28, .74, 3+s)]))
        add((2, 3), W.rigid(bird(1.6, 11+s), hx(.10, 90*s, 2.44), 30*s)); add((4, 4), W.rigid(bird(1.6, 12+s), hx(.14, 90*s, 3.50), -40*s))
    mb = MB(); y = 3**.5; stick(mb, (-.62, y, 1.16), (.62, y, 1.16), .30, .16, OAK); stick(mb, (-.62, y, 1.76), (.62, y, 1.74), .24, .10, OAKL)
    for s in (-1, 1): stick(mb, (s*.52, y, .74), (s*.18, y, 1.10), .09, c=OAK)
    add((2, 4), mb.obj(name="beam")); add((2, 4), [place(o, (0, y+.10, 1.24)) for o in abacus(.92, .46, 3, 7, 2)]); add((2, 4), [place(o, (0, y-.10, 1.24), (0, 0, 180)) for o in abacus(.92, .46, 3, 7, 5)]); add((2, 3), [place(o, (.14, y, 1.79), (0, 0, 20)) for o in bird(1.7, 5)], [place(o, (-.2, y, 1.79), (0, 0, -35)) for o in bird(1.5, 6)])
    for s in (-1, 1):          # the wings
        for i in range(6): a = 8+i*17; add((4, 4), place(plume(.98-.09*i, .24, SILVERL, "vc"), (s*(.07+.035*i), y+.02*i, 1.86-.01*i), (0, s*a, 0)))
    add((4, 4), [place(o, (0, y+.10, 1.98)) for o in disc(.24, .06, SILVERL)])
def keep():
    """Rank 3 on: the counting hall with its tall tower. As a Legend it carries the great lantern in a crown of silver feathers."""
    # its flat side, 30 in its own frame, looks to the gate, 330 to the player
    W = Crook(60, 0, .0, .0, -.13, 1.05, .3); g = (3, 4); b = [many(.97, .87, TOP-.03, 1.36, 5, 3, 31)]; b += loft(1.03, 1.36, .60, (0, 1, 2, 3, 4, 5), True, .19, 7); b += hat(1.26, 1.94, .80, 6, .17, 8, 0, 0, .44, 1.2, vane=False); b += [shaft(.50, .44, 2.60, 3.72, 4, 34)]; b += loft(.60, 3.74, .48, (0, 1, 2, 3, 4, 5), seed=9, pw=.21)
    b.append(at_ang(door(.34, .60, OAK, 5, c_stone=STONE, fan=True), .97*.866-.02, 30, TOP)); add(g, W.put(*b)); add(g, W.put([at_ang(place(pane(.23, .66), (x, 0, 0)), .95*.866+.012, 60*k+30, .46) for k in (1, 2, 4) for x in (-.21, .21)])); slit(W, g, .45, 2.90, (0, 2, 4), FROST, .17, .44); slit(W, g, .45, 2.90, (1, 3, 5), w=.15, h=.38)
    for k in range(6): add(g, W.put([at_ang(o, .93, 60*k+30, 2.10) for o in dormer()]))
    for k in (5, 3): add(g, W.put([at_ang(o, .925*.866+.02, 60*k+30, .50) for o in abacus(.78, .62, 3, 6, k)]))
    for i, (a, z, r) in enumerate(((30, 2.2, 1.0), (150, 2.32, .92), (265, 2.26, .96), (330, 3.70, .56), (90, 3.62, .56), (205, 3.70, .56))): perch(W, g, r-.12, z, a, .34, 40+i)
    add((3, 3), W.put(hat(.80, 4.20, 1.60, 9, .15, 41, .34, 200))); pole_flag(W, (3, 3), 5.90, .34, 200, l=.70, h=.27)
    # the great lantern
    Z = 4.22; L = [lathe([(.60, Z-.03), (.78, Z+.04), (.78, Z+.10), (.45, Z+.12)], color=lambda p, n: mul(SILVER, 1.1 if n.z > .3 else .8), sides=12, bevel=0, kind="metal"), lathe([(.40, Z+.20), (.52, Z+.46), (.52, Z+1.30), (.38, Z+1.52)], color="gold", sides=6, bevel=0, kind=FROST)]; mt = MB(); L += [place(o, (0, 0, Z+.08)) for o in great_nest(.92, 40, .055, 5, False)]
    for k in range(6):
        P = [hx(r_, 60*k, Z+z) for r_, z in ((.46, .20), (.555, .46), (.555, 1.30), (.42, 1.54))]; [stick(mt, a, c, .055, c=TARN, up=hx(1, 60*k)) for a, c in zip(P, P[1:])]; [stick(mt, hx(.545, 60*k, Z+z), hx(.545, 60*k+60, Z+z), .035, c=TARN) for z in (.46, 1.30)]; [stick(mt, hx(.532, 60*k+60*a, Z+.46+.84*b), hx(.532, 60*k+60*c, Z+.46+.84*d), .020, c=OAKD, up=hx(1, 60*k+30), ends=False) for a, b, c, d in ((0, 0, .5, 1), (.5, 1, 1, 0), (0, 1, .5, 0), (.5, 0, 1, 1))]
    L += [mt.obj("metal"), *hat(.76, Z+1.50, 1.20, 7, .16, 44, .20, 60, colors=CREST, ridge_=SILVERL)]
    for k in range(6): L.append(at_ang(place(plume(1.45, .40, SILVERL, "vc"), rot=(-30, 0, 0)), .86, 60*k, Z+.24)); L.append(at_ang(place(plume(.92, .30, "b9a8e0", "vc"), rot=(-50, 0, 0)), .92, 60*k+30, Z+.22))
    add((4, 4), W.put(*L)); add((4, 4), W.rigid(bird(2.0, 3), hx(.20, 60, Z+2.86), 40)); FL.append(("Star", W.pt((0, 0, Z+.92))))
CR = {A1: Crook(A1, out=.05, more=.030, side=.13, turn=1.45), A2: Crook(A2, out=.05, more=.040, side=-.12, turn=1.7), A3: Crook(A3, out=.05, more=.036, side=.12, turn=1.5, ph=.6), A4: Crook(A4, out=.05, more=.032, side=-.13, turn=1.5, ph=.8), A5: Crook(A5, out=.06, more=.045, side=-.10, turn=2.0)}
def castle():
    add((1, 4), attempt(slate_ground, "flower"))
    for i, a in enumerate((30, 90, 150, 210, 270, 330)): attempt(curtain, a, 60+i); attempt(root, i)
    attempt(tower, A1, CR[A1], 11, .50, {1: 1.75, 2: 2.55, 4: 3.45}, tang=180); attempt(tower, A2, CR[A2], 12, .47, {2: 1.70, 4: 2.80}, (1.2, 1.4, 1.65), 40)
    attempt(tower, A3, CR[A3], 13, .46, {3: 1.50, 4: 2.35}, (1.2, 1.35, 1.6), 0); attempt(tower, A4, CR[A4], 14, .48, {3: 2.45, 4: 3.30}, (1.2, 1.5, 1.7), 330)
    attempt(last_tower)
    for a, g in ((A2, (1, 1)), (A3, (1, 1)), (A4, (1, 1)), (A5, (1, 1)), (A3, (2, 2)), (A4, (2, 2)), (A5, (2, 3))): attempt(pier, a, g)
    for f in (toll_house, bar, booth, gatehouse, keep, dressing, garlands, coffers, birds): attempt(f)
def last_tower():
    """The fifth, for the Legends, on the player's side: no hat but a great open nest, silver in it, the oldest raven of all on its rim."""
    g = (4, 4); W = CR[A5]; z = 1.72; add(g, W.put(shaft(.45, .38, TOP-.03, z, 6, 15)), W.put(lathe([(.34, z-.26), (.60, z-.02), (.66, z+.04), (.30, z+.06)], color=lambda p, n: mul(OAKD, 1.3 if n.z > .3 else .9), sides=6, bevel=0)), W.put([place(o, (0, 0, z+.04)) for o in great_nest(.66, 30, .045, 3)]))
    mb = MB(); [stick(mb, hx(.40, 60*k, z-.48), hx(.63, 60*k, z+.0), .06, c=OAK) for k in range(6)]; add(g, W.put(mb.obj(name="struts"))); slit(W, g, .43, .72, (0, 5, 2)); add(g, W.put([at_ang(o, .41*.866+.05, a, z-.42) for a in (30, 210) for o in banner(.27, .66, a)]))
    add(g, W.rigid(bird(2.7, 3), (-.52, .22, z+.34), 200), W.rigid(bird(1.5, 5), (.30, -.62, z+.38), 60), W.rigid(bird(1.5, 7), (.55, .34, z+.38), -30))
def dressing():
    """Violet cloth on the walls from rank 3 on; ravens wherever there is still room for one."""
    for a in (30, 150, 210, 270, 330): m = hx(1.5, a+30); add((3, 4), [place(o, m+hx(.175, a+30, .93), (0, 0, a-60)) for o in banner(.34, .70, a)])
    R = random.Random(9)
    for i, (g, r, a, z) in enumerate((((2, 4), 1.55, 52, 1.0), ((2, 4), 1.55, 172, 1.0), ((3, 4), 1.55, 246, 1.0), ((3, 4), 1.55, 292, 1.0), ((4, 4), 1.58, 8, 1.0), ((4, 4), 1.55, 188, 1.0), ((4, 4), 1.60, 128, 1.0), ((1, 1), 1.56, 0, .52))): add(g, [place(o, hx(r, a, z), (0, 0, a-90+R.uniform(-70, 70))) for o in bird(1.5, i+60)])
    add((3, 4), [place(o, hx(1.5, 240, .97)) for o in nest(.20, 5)], [place(o, hx(1.5, 240, 1.05), (0, 0, 120)) for o in bird(1.6, 70)]); add((4, 4), [place(o, hx(1.5, 0, .97)) for o in nest(.20, 6)])
def garlands():
    """Legends: chains from tower to tower, pale lanterns and coins on them."""
    g = (4, 4); Z = {A1: 3.40, A2: 2.75, A3: 2.30, A4: 3.25, A5: 1.60}; mt = MB()
    for a, b in ((A5, A3), (A3, A1), (A1, A4), (A4, A2)):
        p, q = CR[a].pt((-.30, 0, Z[a])), CR[b].pt((-.30, 0, Z[b])); N = 8; at = lambda t: p.lerp(q, t)-UP*.42*4*t*(1-t)
        for i in range(N): stick(mt, at(i/N), at((i+1)/N), .030, c=TARN if i % 2 else SILVER)
        for t in (.25, .5, .75): add(g, [place(o, at(t)) for o in lamp(1.55)])
    add(g, mt.obj("metal", "chain"))
def coffers():
    """What the tolls come to: one chest, then more and more on both sides of the gate."""
    P = lambda L, x, y, a: [place(o, (x, y, TOP-.02), (0, 0, a)) for o in L]; add((1, 1), P(coffer(seed=1), -.92, 1.02, 20)); add((2, 4), P(coffer(.50, .30, .34, 2), 1.36, 1.46, -30), P(scatter(6, .24, 3), 1.70, 1.46, 0)); add((3, 4), P(coffer(.44, .28, .32, 3, False), -1.36, 1.48, 30), P(heap(.22, .16, 10, 4), 1.86, 1.34, 0))
    add((4, 4), P(heap(.26, .20, 14, 5), -1.80, 1.36, 0), P(coffer(.50, .32, .36, 7), 2.24, .72, -80), P(heap(.20, .15, 9, 6), 2.14, 1.06, 0), P(scatter(10, .34, 8), 2.05, 1.05, 0))
def birds():
    """Ravens on the wing from rank 3 on, more of them as Legends: three rings that turn once in an idle round."""
    for i, (g, r, z, n, ph) in enumerate((((3, 4), 1.75, 4.60, 3, 40), ((4, 4), 2.45, 5.0, 4, 0), ((4, 4), 1.25, 6.5, 3, 90))):
        L = []
        for j in range(n): a = ph+360*j/n; L += [place(place(o, rot=(0, -16 if i != 1 else 16, 0)), hx(r, a, .10*math.sin(j*2.1)), (0, 0, a if i != 1 else a+180)) for o in bird(1.15, j+i, 1.0)]
        NODES.append((g, "Flock%d" % (i+1), L, V((0, 0, z)), 1 if i != 1 else -1))
# ================================================================ the ally's counting house
def seat():
    """A crooked house, bent like an elbow round its yard: its perch tower stands in the bend. 1: one wing and a stump of a tower, she counts outside. 2: the second wing. 3: the tower grows, the abacus. 4: a small lantern of her own in silver feathers."""
    C = [V((x, y, 0)) for x, y in shapes.centres("seat_tollkeeper")]; e = C[0]; W = Crook(90, at=e, out=-.03, more=.0, side=.07, turn=1.9, ph=.3); WL = Crook(60, at=e+hx(1.36, 150), out=0, more=0, side=.03, turn=1.5); WR = Crook(120, at=e+hx(1.36, 30), out=0, more=0, side=-.03, turn=1.5)
    f = slate_ground("seat_tollkeeper", bare=True, c="979cb6"); f["foot"] = 1; add((0, 0), f)
    def wing(W_, g0, z1, H, sd): L, S = gabled(.80, 1.46, .52, z1, H, sd, .07, 5, 6, .36, 2, .12, .07, (2, 3), sill=False, slates_=(OLD, ROOF)); add((g0, 4), W_.put(*L)); add((g0, 2), W_.put(S[0])); add((3, 4), W_.put(S[1]))
    def left():
        g = (1, 4); wing(WL, 1, .90, .74, 7); add(g, WL.put(place(small_door(.24, .40), (.415, -.12, TOP-.02), (0, 0, -90)))); add(g, WL.rigid(bird(1.4, 4), (0, .22, 1.66), 150))
    def right(): g = (2, 4); wing(WR, 2, .86, .70, 9); add(g, WR.rigid(bird(1.4, 5), (0, -.25, 1.58), 200))
    def stump(): add((1, 4), W.put(shaft(.46, .42, TOP-.03, 1.22, 4, 3, 1)))
    def top1(): g = (1, 2); add(g, W.put(loft(.54, 1.22, .40, (0, 1, 5), seed=3, pw=.15, sill=False), hat(.66, 1.60, 1.10, 5, .18, 5, .22, 200, colors=OLD))); perch(W, g, .54, 1.22, 130, .28, 21, k=1.4)
    def top3():
        g = (3, 4); add(g, W.put(shaft(.42, .37, 1.21, 2.20, 3, 4, 1), loft(.52, 2.20, .42, (0, 2, 4), seed=4, pw=.17, sill=False))); slit(W, g, .42, 1.62, (2, 4), FROST, .11, .28); perch(W, g, .54, 2.22, 130, .28, 22, k=1.4)
        add(g, W.put([at_ang(o, .43*.866+.02, 30, 1.98) for o in banner(.24, .62, 3)], [at_ang(o, .43*.866+.02, 210, 1.98) for o in banner(.24, .62, 4)]))
    def hat3(): add((3, 3), W.put(hat(.66, 2.60, 1.25, 6, .18, 6, .26, 200)))
    def yard():
        add((1, 1), [place(o, C[1]+V((.05, .10, TOP)), (0, 0, 10)) for o in lamp_post(.95, 150, 1.8)]); mb = MB(); c = C[1]+V((-.35, -.28, 0)); [stick(mb, c+V((x, y, TOP)), c+V((x, y, .46)), .05, c=OAKD) for x in (-.24, .24) for y in (-.12, .12)]; stick(mb, c+V((-.32, 0, .47)), c+V((.32, 0, .47)), .34, .05, OAKL); add((1, 1), mb.obj(name="table"), [place(o, c+V((.14, 0, .495))) for o in heap(.11, .10, 4, 2)], [place(o, c+V((-.12, .02, .495)), (0, 0, 160)) for o in bird(1.5, 3)])
    def level2(): add((2, 4), [place(o, e+V((.0, .74, TOP-.02)), (0, 0, 8)) for o in coffer(.38, .25, .28, 2)])
    def level3():
        for s_, w_ in ((1, WL), (-1, WR)): add((3, 4), w_.put([place(o, (.50, -.42*s_, .94), (0, 0, -90)) for o in banner(.24, .44, 5)]))
        add((3, 4), [place(o, e+V((-.42, .60, TOP-.02)), (0, 0, 10)) for o in heap(.17, .13, 5, 6)])
        for s_, w_, z in ((1, WL, .90), (-1, WR, .86)):
            for x in (1, -1): add((3, 4), w_.put([place(o, (x*.41, .10*s_, z), (0, 0, -90*x)) for o in dormer(.30, .20, .24, rows=2, sill=False)]))
    def level4():
        Z = 2.62; g = (4, 4); R = random.Random(4); tw = MB(); L = [lathe([(.42, Z-.04), (.64, Z+.10), (.56, Z+.20), (.30, Z+.12), (0, Z+.12)], color=lambda p, n: mul("4f3f3c", 1.25 if n.z > .3 else .75), sides=8, bevel=0), tw, lathe([(.25, Z+.12), (.36, Z+.30), (.36, Z+.70), (.26, Z+.88)], color="gold", sides=6, bevel=0, kind=FROST)]; mt = MB()
        for k in range(19): a = k*360/19; z = Z+.03+.07*(k % 3); q = .56+.05*(k % 3); stick(tw, hx(q, a, z), hx(q*R.uniform(1.04, 1.16), a+R.uniform(44, 60), z+R.uniform(0, .07)), .045, c=SILVER if k % 6 == 2 else R.choice(("7d6354", "5a463f", "98806c")), ends=False)
        L[1] = tw.obj(name="twigs")
        for k in range(6): P = [hx(r, 60*k, Z+z) for r, z in ((.29, .10), (.385, .30), (.385, .70), (.28, .90))]; [stick(mt, a, c, .045, c=TARN, up=hx(1, 60*k)) for a, c in zip(P, P[1:])]
        L += [mt.obj("metal"), *hat(.56, Z+.88, .85, 5, .18, 7, .16, 200, colors=CREST, ridge_=SILVERL)]
        for k in range(6): L.append(at_ang(place(plume(.92 if k % 2 else .70, .28, SILVERL, "vc"), rot=(-30 if k % 2 else -44, 0, 0)), .56, 60*k, Z+.12))
        add(g, W.put(*L)); mt = MB()
        for s_, w_ in ((1, WL), (-1, WR)):          # chains with lanterns down to the ends of both roofs, a feather there
            p, q = W.pt((0, .40*s_, 2.44)), w_.pt((0, .86*s_, 1.80)); at = lambda t: p.lerp(q, t)-UP*.34*4*t*(1-t); [stick(mt, at(i/5), at((i+1)/5), .030, c=TARN, ends=False) for i in range(5)]; add(g, [place(o, at(t)) for t in (.50,) for o in lamp(1.7, 5)], place(plume(.46, .20), q-UP*.06, (0, 0, w_.a+90)))
        add(g, mt.obj("metal", "chain"))
    for f_ in (left, right, stump, top1, top3, hat3, yard, level2, level3, level4): attempt(f_)
    pole_flag(W, (1, 2), 2.80, .22, 200, l=.42, h=.17); pole_flag(W, (3, 3), 3.95, .26, 200, l=.46, h=.18, ph=1); pole_flag(W, (4, 4), 4.44, .16, 200, l=.46, h=.18, ph=2)
# ================================================================ nodes, shade, pictures
def shade(ranks, rays=22, reach=.8, ao=.50):
    """kit.shade_all, told which parts are there together: a part is shaded only by what stands beside it at every rank it is seen."""
    R = random.Random(1); dirs = []
    while len(dirs) < rays:
        d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))
        if .1 < d.length < 1: dirs.append(d.normalized())
    ms = [o for o in bpy.context.scene.objects if o.type == "MESH" and "g" in o]
    for g in sorted({tuple(o["g"]) for o in ms}):
        Vs, F = [], []
        for o in ms:
            if o["g"][0] <= g[0] and o["g"][1] >= g[1]: n = len(Vs); Vs += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[n+i for i in p.vertices] for p in o.data.polygons]
        n = len(Vs); Vs += [V(p) for p in ((-9, -9, -.001), (9, -9, -.001), (9, 9, -.001), (-9, 9, -.001))]; F.append([n, n+1, n+2, n+3]); tree = BVHTree.FromPolygons(Vs, F)
        for o in ms:
            if tuple(o["g"]) != g: continue
            me = o.data; me.set_sharp_from_angle(angle=math.radians(38)); la = me.color_attributes["Col"].data; mw = o.matrix_world; cache = {}; sp = me.attributes["spare"].data if "spare" in me.attributes else None; gl = [m.name.startswith("glow_") for m in me.materials]
            for p in me.polygons:
                if gl[p.material_index]: continue
                pn = p.normal; keep_ = .30 if sp and sp[p.index].value else 1.0
                for li in p.loop_indices:
                    vi = me.loops[li].vertex_index; k = (vi, round(pn.x, 1), round(pn.y, 1), round(pn.z, 1)); a = cache.get(k)
                    if a is None:
                        pos = (mw @ me.vertices[vi].co).lerp(mw @ p.center, .06)+pn*.008; hit = w = 0
                        for d in dirs:
                            q = d.dot(pn); dd = d if q > 0 else -d; q = abs(q); w += q; h = tree.ray_cast(pos, dd, reach)
                            if h[0] is not None: hit += q*(1-h[3]/reach)
                        a = cache[k] = 1-ao*min(1, 1.5*hit/w)
                    a = 1-(1-a)*keep_; c = la[li].color; la[li].color = (c[0]*(a+.03*(1-a)), c[1]*a, c[2]*(a+.14*(1-a)), 1)
            if sp: me.attributes.remove(me.attributes["spare"])
def groups(what): return {tuple(map(int, o.name[1:].split("_"))): o for o in bpy.context.scene.objects if o.type == "EMPTY" and o.name[0] == "R"}
def build(what, foot=False):
    """All pieces into nodes: R<a>_<b> with one mesh each, flags, flock and star on their own joints; the clip "idle"."""
    par = {}; keys = {}
    foot = B.pop((0, 0), None)
    for g in sorted(set(B)|{x[0] for x in FL if x[0] != "Star"}|{x[0] for x in NODES}): par[g] = empty("R%d_%d" % g)
    for g, L in sorted(B.items()):
        for o in L:
            if "spare" not in o.data.attributes: o.data.attributes.new("spare", "INT", "FACE")
        o = strip_down(join(L, "%s%d_%d" % ("Castle" if what == "castle" else "House", *g)), -.96); o["g"] = g; o.parent = par[g]
    if foot: o = foot[0]; o.name = o.data.name = "Foot"; o["g"] = (1, 4); o.parent = par[(1, 4)]
    n = 0
    for x in FL:
        if x[0] == "Star":          # coins that wander round the light, a sixth of a turn in each round of the clip
            L = [place(q, hx(.80, 60*k+30), (0, 0, 60*k-60)) for k in range(6) for q in disc(.13, .03, SILVERL, sides=9)]; o = join(L, "Star"); pivot(o, (0, 0, 0)); o.location = x[1]; o.parent = par[(4, 4)]; o["g"] = (4, 4); keys[o] = {"rot": [(T*k/24, (0, 0, 60*k/24)) for k in range(25)], "loc": [(T*k/8, (0, 0, .03*math.sin(math.pi*k/4))) for k in range(9)]}; continue
        g, at, ang, l, h, ph = x; n += 1; T1 = 1.6; f, k = pennant(at, l, h, 3, par[g], "Flag%d" % n, T1, VIOLET, SILVER, ang, .8, ph)
        for o, c in k.items(): o["g"] = g; keys[o] = {"rot": [(i*T1+t, v) for i in range(round(T/T1)) for t, v in c["rot"][:-1]]+[(T, c["rot"][-1][1])]}
    for g, name, L, at, way in NODES: o = join(L, name); o.location = at; o.parent = par[g]; o["g"] = g; keys[o] = {"rot": [(T*k/32, (0, 0, way*360*k/32)) for k in range(33)], "loc": [(T*k/8, (0, 0, .10*math.sin(math.pi*k/4))) for k in range(9)]}
    bpy.context.view_layer.update(); ms = [o for o in bpy.context.scene.objects if o.type == "MESH" and "g" in o]
    for r in range(1, 5): print("NOTE", what, r, sum(tri_(o) for o in ms if o["g"][0] <= r <= o["g"][1]), "triangles")
    print("NOTE", what, "in the file", sum(tri_(o) for o in ms)); shade(4, 6 if "--draft" in sys.argv else 22); clip("idle", T, keys, loop=True)
def tri_(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def show(r):
    def off(o, h): o.hide_render = h; [off(c, h) for c in o.children]
    for g, e in groups("").items(): off(e, not g[0] <= r <= g[1])
def pictures(what, target, dist, yaws=(120, 180), res=(620, 700), shape="flower"):
    land = footing.hexes(shape)
    if what == "castle": land = join([land]+[lathe([(.975, -1.5), (.975, -.45)], (x, y, 0), "7b5a47", 6, bevel=0) for x, y in shapes.centres(shape)], "_land")          # a cliff, to see what goes down it
    for y in yaws:
        for r in range(1, 5):
            show(r)
            for n in (False, True):
                if n and ("--day" in sys.argv or y != yaws[0]): continue
                for m in bpy.data.materials:
                    if m.name.startswith("glow_"): next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = (4.0 if "window" in m.name else 2.0) if n else 1.0
                pose("idle", .5); shot("ck_%s_%d_%s%s" % (what, r, "n" if n else "d", "" if y == yaws[0] else "_%d" % y), target, dist, y, 50, res, night=n, ground=False)
    pose(None); bpy.data.objects.remove(land); show_all()
def show_all():
    for o in bpy.context.scene.objects: o.hide_render = False
def make(what, parts, target, dist, shape):
    """Builds, writes and photographs one of the two."""
    reset(); RND.seed(7); B.clear(); FL.clear(); NODES.clear(); BAD.clear(); parts(); build(what); export("towers", what+"_tollkeeper")          # even with a part missing: the rest is worth having
    if BAD: print("NOTE", what, "lacks", BAD)
    if "--shots" in sys.argv: pictures(what, target, dist, (120, 180, 300) if "--more" in sys.argv else (120, 180), shape=shape)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), ["castle", "seat"])
    if "castle" in only: make("castle", castle, (0, 0, 2.2), 18.6, "flower")
    if "seat" in only: attempt(make, "seat", seat, (0, .1, 1.6), 12.5, "seat_tollkeeper")
