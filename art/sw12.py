"""Three machines of the land that belong to nobody: honest oak, rope, fieldstone, cream cloth, a little bronze.
    python art/build.py sw12.py --only=chain_carousel,mast_nets,falling_wall
    python art/build.py trim_a.py --only=chain_carousel --check     its six upgrade parts (TRIMS below)
    python art/build.py look.py --out=x "--put=chain_carousel@0,0+3^aba" --span=7 --anim=fire --times=0,.1,.15,.8,1.3
Chain Carousel: an X of oak sills on the ground, over it a turning hub with four arms, a stone ball on a chain at the end of each. Spin = all that turns (the scripts turn it, no clip does), Chain1 to Chain4 = the balls, which "fire" flings outwards.
Mast Nets: two ship masts on a long low deck over four hexagons, a net between them. Net bulges (its belly is stretched), MastL and MastR lean. Made along X, turned to its front at the end, as the next one is.
Falling Wall: a face of fieldstone in an oak frame, four hexagons long, hinged at its foot; behind its middle the winch. Parts that move: Wall, Winch, Rope (on the joint Hold)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big
import shapes
OAK, OAKD, OAKL = "8f5f33", "62422a", "bd8a54"
CREAM, SAND, OCHRE, BRONZE = "f3ead4", "eaddb9", "c98d3c", "c08a45"
FIELD, IRONL = "b9b3a8", "6d7080"          # fieldstone, worn iron
IRON = lambda p, n: mul("4a4d58", 1.75 if n.z > .55 else 1.15 if n.z > .1 else .8)
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
sm = lambda a, b, t: (lambda x: x*x*(3-2*x))(max(0, min(1, (t-a)/(b-a))))
lit = lambda c, a=1.2, b=.86: (lambda p, n: mul(c, a if n.z > .25 else b))
def put(L, at=(0, 0, 0), rot=(0, 0, 0), k=1.0): return [place(o, at, rot, k if isinstance(k, tuple) else (k,)*3) for o in L if o]
def part(L, name, at=(0, 0, 0), par=None):
    o = join([x for x in L if x], name); pivot(o, at); return parent(o, par) if par else o
def count(o): return (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(count(c) for c in o.children)
def rod(a, b, r=.03, c=OAK, sides=6, r2=None, kind="vc"): return tube([a, b], [r, r if r2 is None else r2], lit(c) if kind == "vc" else c, sides, kind)
def flag(at, l, h, par, name="Pennant", ang=0, ph=0.0): return pennant(at, l, h, 3, par, name, c=SAND, trim=OCHRE, ang=ang, ph=ph)
def eulers(turns):
    """A row of turns (matrices) as degrees for clip(), without jumps."""
    out, e = [], Euler((0, 0, 0))
    for m in turns: e = m.to_euler("XYZ", e); out.append(tuple(math.degrees(x) for x in e))
    return out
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
def finish_(tid, foot, lv, muzzle, base, idle, fire, TI, T, yaw=0, at=(0, 0, 0), **k):
    """yaw, at: a machine made looking north, its middle at the origin, is turned to the front of its ground and set down on it."""
    empty("Muzzle", muzzle, base); clip("idle", TI, idle, loop=True); clip("fire", T, fire); base.rotation_euler.z = math.radians(yaw); base.location = base.location+V(at); bpy.context.view_layer.update(); shade_big(**k)
    print("NOTE", tid, tris(), "triangles; Foot", count(foot), "Lv2+3", count(lv)); export("towers", tid)
def link(p, q, w=.05, r=.017, flat=0.0, c=IRONL):
    """One long link of a chain between two points, turned round its own length by `flat` degrees. 48 triangles"""
    p, q = V(p), V(q); l = (q-p).length/2+r; P = [(w*math.cos(a), l*math.sin(a)*(1 if abs(math.sin(a)) > .9 else 1.0)) for a in (math.pi/6+math.pi/3*i for i in range(6))]; mb = MB(); n = len(P); G = []
    for i, (x, z) in enumerate(P):
        d = V((x/w, 0, z/l)).normalized(); G.append([V((x, 0, z))+d*r*1.1, V((x, r, z)), V((x, 0, z))-d*r*1.1, V((x, -r, z))])
    for i in range(n):
        for j in range(4): mb.face((G[i][j], G[(i+1) % n][j], G[(i+1) % n][(j+1) % 4], G[i][(j+1) % 4]), mul(c, (1.5, 1.1, .7, .9)[j]), (G[i][j]+G[i][(j+1) % 4]+G[(i+1) % n][j]+G[(i+1) % n][(j+1) % 4])/4-(V((P[i][0], 0, P[i][1]))+V((P[(i+1) % n][0], 0, P[(i+1) % n][1])))/2)
    o = mb.obj("metal", "link"); place(o, rot=(0, 0, flat)); return aim(o, (p+q)/2, q-p)
def chain(p, q, n, w=.05, r=.017, c=IRONL):
    p, q = V(p), V(q); return [link(p.lerp(q, (i+.04)/n), p.lerp(q, (i+.96)/n), w, r, 90*(i % 2), c) for i in range(n)]
# ================================================================ the chain carousel
ARMS = (90, 30, 270, 210)          # where its four outer hexagons lie
AZ, AR = 1.20, 1.66          # the arms: how high, how long
RINGR = 1.75; RB = .39; CH = .20          # the ring on which a chain hangs, a ball's radius, the chain's length
def boulder_(r, seed=1, c="8f8474"):
    """A hewn stone ball in an iron cross-band, its middle at the origin."""
    R_ = random.Random(seed); b = [vary(lathe([(r*math.cos(t)*R_.uniform(.97, 1.02), r*math.sin(t)) if abs(t) < 1.5 else (0, r*math.sin(t)) for t in (-math.pi/2, -1.0, -.5, 0, .5, 1.0, math.pi/2)], color=lambda p, n: mul(c, .82+.42*max(0, n.z)+.12*(p.z/r)), sides=11, bevel=0), .06, seed)]
    for h in (0, 90):
        mb = MB(); N = 12; w = .055; R = r+.024
        for i in range(N):
            a, e = 2*math.pi*i/N, 2*math.pi*(i+1)/N; P = lambda t, x, q=R: V((q*math.cos(t), x, q*math.sin(t))); m = P((a+e)/2, 0); mb.face((P(a, -w), P(e, -w), P(e, w), P(a, w)), mul("3f424d", 1.0+.8*max(0, m.z/R)), m)
            for s in (-1, 1): mb.face((P(a, s*w), P(e, s*w), P(e, s*w, r-.02), P(a, s*w, r-.02)), mul("3f424d", .6), (0, s, 0))
            if i % 2 == 0 and h == 0: nail(mb, P((a+e)/2, 0, R*math.cos(math.pi/N)), m.normalized(), .030, "d3a24e")
        b.append(place(mb.obj("metal"), rot=(0, 0, h+20)))
    return b
def swing(a, th, lag):
    """The turn that flings something hanging at the arm of angle a outwards by th degrees, lag degrees behind the way it goes (clockwise from above)."""
    d = hx(1, a); t = V((d.y, -d.x, 0)); q = d*math.cos(math.radians(lag))-t*math.sin(math.radians(lag)); return Matrix.Rotation(math.radians(th), 3, (-UP).cross(q))
def chain_carousel():
    foot = neutral_foot("chain_carousel", front=False, hide=lambda x, y: math.hypot(x, y) < .5); b = []; idle, fire = {}, {}; T, TI = 1.6, 2.4; Z = TOP-.01
    # ---- what stands: a drum of fieldstone, an X of oak sills over the four hexagons, raking struts
    b.append(poly_wall(.60, .56, Z, .60, 2, 1, sides=8, spin=.5, seed=5, c=FIELD, depth=.04, bevel=.02))
    b += [lathe([(.44, .58), (.44, .70), (.38, .74), (.38, .84), (0, .84)], color=lambda p, n: mul(OAKD, 1.3 if n.z > .5 else .95), sides=10, bevel=0), hoop(.44, .60, .07, 12, 0, "iron", .012)]
    for i, a in enumerate(ARMS):
        d, s = hx(1, a), hx(1, a+90); b += [beam(d*.52+UP*(Z+.10), d*1.38+UP*(Z+.10), .26, .22, OAK, cuts=1, seed=i+3), strap(d*1.30+UP*(Z+.10), d, .26, .22, .09, "iron", nails=False)]
        b.append(beam(d*1.12+UP*(Z+.17), d*.40+UP*.74, .15, .15, OAKD, cuts=0, rings=False, seed=i+8))
    base = strip_down(join(b, "Base"), -.8)
    # ---- what turns
    A = V((0, 0, .84)); h = [lathe([(.40, .85), (.40, .93), (.34, .96), (.33, 1.42), (.37, 1.45), (.37, 1.53), (.30, 1.56), (0, 1.56)], color=lambda p, n: mul(OAKL, 1.12) if n.z > .7 else mul(SAND if int((math.degrees(math.atan2(n.y, n.x))+360)//36) % 2 else CREAM, 1.0 if n.z > .3 else .92+.1*(p.x > 0)), sides=10, bevel=0, spin=.5)]
    h += [hoop(.335, .99, .06, 10, 0, "iron", .02, spin=.5), hoop(.345, 1.36, .07, 10, 0, "iron", .02, spin=.5), hoop(.37, 1.455, .07, 10, 10, "iron", .014, spin=.5)]
    for i, a in enumerate(ARMS):
        d, s = hx(1, a), hx(1, a+90); h += [beam(d*.26+UP*AZ, d*AR+UP*AZ, .20, .23, OAKL, cuts=1, rings=False, seed=i+13), strap(d*(AR-.07)+UP*AZ, d, .20, .23, .13, "iron"), strap(d*.45+UP*AZ, d, .20, .23, .10, "iron", nails=False)]
        h.append(place(torus(.060, .022, color=IRONL, rot=(90, 0, 0), seg=8, sides=4), hx(RINGR-.045, a, AZ), (0, 0, a)))
    spin = part(h, "Spin", A, base); lvl = []
    for i, a in enumerate(ARMS):
        p = hx(RINGR, a, AZ-.05); c = chain(p, p-UP*CH, 2, .062, .024)+put(boulder_(RB, i+1), p-UP*(CH+RB-.02), (0, 0, a))+[place(torus(.055, .022, color=IRONL, rot=(90, 0, 0), seg=8, sides=4), p-UP*(CH-.02), (0, 0, a+90))]; o = part(c, "Chain%d" % (i+1), p, spin)
        ks = [(0, 32, 26), (.05, 50, 24), (.13, 66, 18), (.17, 58, 30), (.25, 65, 18), (.5, 62, 20), (.9, 62, 20), (1.05, 44, 12), (1.2, 16, 4), (1.32, -9, 0), (1.46, 5, 0), (T, 0, 0)]; fire[o] = {"rot": list(zip([k[0] for k in ks], eulers([swing(a, k[1], k[2]) for k in ks])))}
        idle[o] = {"rot": list(zip([TI*k/8 for k in range(9)], eulers([swing(a, 2.2*math.sin(2*math.pi*k/8+i*1.3), 60) for k in range(9)])))}
    fire[spin] = {"loc": [(0, (0, 0, 0)), (.10, (0, 0, .035)), (.15, (0, 0, -.02)), (.25, (0, 0, 0)), (T, (0, 0, 0))]}
    # ---- the pole in the middle stands still, so its flag blows with the wind
    pole = part([rod((0, 0, 1.4), (0, 0, 2.62), .028, OAKL, 6, .02), ball(.05, (0, 0, 2.64), BRONZE, detail=1, kind="metal")], "Pole", (0, 0, 1.4), base); pn, k_ = flag((0, 0, 2.50), .55, .21, pole, ang=15); idle.update(k_)
    # ---- level 2: a king post with iron stays to the arms, bronze shoes on them, a bronze rim. Level 3: a striped cloth roof over the hub, as a carousel has one
    L = [lathe([(.13, 1.54), (.11, 1.94), (.16, 1.97), (.16, 2.05), (0, 2.10)], color=lambda p, n: mul(OAKL if p.z < 1.95 else BRONZE, 1.15 if n.z > .3 else .95), sides=8, bevel=0), hoop(.385, 1.46, .07, 12, 0, BRONZE, .02), place(torus(.66, .040, color=BRONZE, seg=20, sides=5), (0, 0, AZ+.155))]
    for i, a in enumerate(ARMS):
        d = hx(1, a); L += [rod(d*.12+UP*1.98, d*1.36+UP*(AZ+.12), .021, "5a5d69", 5, kind="metal"), strap(d*1.36+UP*AZ, d, .21, .24, .12, BRONZE), place(cone(.05, .09, color=BRONZE, sides=6, bevel=0, kind="metal"), d*1.36+UP*(AZ+.12))]
    lv = part(L, "Lv2", A, spin); mb = MB(); N = 16; R0, R1 = .10, .86; ZT, ZB = 2.19, 1.79
    for i in range(N):
        a, e = 360*i/N, 360*(i+1)/N; c = CREAM if i % 2 == 0 else OCHRE; m = hx(1, (a+e)/2); P = [hx(R0, a, ZT), hx(R0, e, ZT), hx(.52, e, 1.93), hx(.52, a, 1.93), hx(R1, a, ZB), hx(R1, e, ZB)]
        mb.face((P[0], P[1], P[2], P[3]), [mul(c, 1.08)]*2+[c]*2, m+UP); mb.face((P[3], P[2], P[5], P[4]), [c, c, mul(c, .94), mul(c, .94)], m+UP); mb.face((P[4], P[5], P[5]-UP*.08, hx(R1+.01, (a+e)/2, ZB-.17), P[4]-UP*.08), mul(c, .92), m); mb.face((P[4], P[5], P[2]-UP*.02, P[3]-UP*.02), mul(c, .5), -UP)
    l3 = part([spare(mb.obj()), lathe([(.13, ZT-.03), (.15, ZT+.03), (.06, ZT+.08), (.05, ZT+.16), (0, ZT+.18)], color=BRONZE, sides=8, bevel=0, kind="metal")], "Lv3", A, lv)
    finish_("chain_carousel", foot, lv, V((0, 0, .86)), base, idle, fire, TI, T, reach=.7, ao=.46)
# ================================================================ the mast nets
NYAW, MX, MH = -30.0, 2.60, 3.62          # turned to the front of the row; where the masts stand, how high they are
NX, NZ0, NZ1, NB = MX-.12, .92, 3.05, .12          # the net: half its width, its foot, its head, its belly at rest (the clip stretches it)
def belly(x, z): return -NB*(1-(x/NX)**2)*math.sin(math.pi*max(0, min(1, (z-NZ0)/(NZ1-NZ0))))
def sag(x): return .10*(1-(x/NX)**2)          # the head rope hangs through a little
def knot(i, j, n=18, m=7): x = NX*(2*i/n-1); z = NZ0+(NZ1-NZ0-sag(x))*j/m; return V((x, belly(x, z), z))
def turned(L, yaw, at=(0, 0, 0)):
    """Parts made looking north, set down the way the finished machine stands."""
    m = Matrix.Translation(at) @ Matrix.Rotation(math.radians(yaw), 4, "Z")
    for o in L: o.data.transform(m)
    return L
def cord(mb, p, q, r, c):
    """A thin rope of three sides, light above."""
    d = (q-p).normalized(); s = d.cross(V((0, 1, 0))); s = s.normalized() if s.length > .05 else V((1, 0, 0)); u = d.cross(s); O = [s*(r*math.cos(a))+u*(r*math.sin(a)) for a in (.5, 2.6, 4.7)]
    for i in range(3): n = O[i]+O[(i+1) % 3]; mb.face((p+O[i], p+O[(i+1) % 3], q+O[(i+1) % 3], q+O[i]), mul(c, 1.10 if n.z > 0 else .80), n)
def tape(mb, p, q, r, c):
    """A rope of the net: flat in its plane, seen from both sides."""
    d = (q-p).normalized(); s = V((-d.z, 0, d.x))*r
    for y in (-1, 1): e = V((0, y*.003, 0)); mb.face((p-s+e, p+s+e, q+s+e, q-s+e), mul(c, 1.06 if y < 0 else .86), (0, y, 0))
def ladder(x, s, top=2.86, n=6):
    """Shrouds with ratlines: from the end of a cross timber up to the mast."""
    mb = MB(); f = lambda t, k: V((x+k*(.23-.18*t), s*(.80-.72*t), TOP+.16+(top-TOP-.16)*t))
    for k in (-1, 0, 1): cord(mb, f(0, k), f(1, k), .019, ROPE[1])
    for i in range(n): t = (i+.7)/(n+1); cord(mb, f(t, -1.15), f(t, 1.15), .015, ROPE[0])
    return mb.obj()
def mast_nets():
    foot = neutral_foot("mast_nets"); b = []; idle, fire = {}, {}; T, TI = 1.4, 2.4; Z = TOP-.01; D = Z+.17
    # ---- the deck: a long narrow keel of planks over all four hexagons, pointed at both ends, a cross timber in each hexagon
    for i, x in enumerate((-2.6, -.866, .866, 2.6)):
        b += [beam((x, -.84, Z+.06), (x, .84, Z+.06), .26, .15, OAKD, cuts=1, seed=i+2)]+[strap((x, s*.70, Z+.06), (0, 1, 0), .26, .15, .07, "iron", nails=False) for s in (-1, 1)]
    hw = lambda x: .40*min(1, max(0, (3.36-abs(x))/.62))**.6; R = random.Random(4); mb = MB(); rows = 5
    for j in range(rows):
        f0, f1 = 2*j/rows-1, 2*(j+1)/rows-1; X = [-3.36]
        while X[-1] < 3.3: X.append(min(3.36, X[-1]+R.uniform(.9, 1.5)))
        for a, c_ in zip(X, X[1:]):
            c = tone(R.choice((OAKL, "b07c48", "c79558")), .07, .6, R); S = [a+(c_-a)*k/4 for k in range(5)]
            for u, v in zip(S, S[1:]): u_, v_ = u+(.014 if u == a else 0), v-(.014 if v == c_ else 0); mb.face([V((u_, hw(u)*f0+.012, D)), V((v_, hw(v)*f0+.012, D)), V((v_, hw(v)*f1-.012, D)), V((u_, hw(u)*f1-.012, D))], c, UP)
    S = [-3.36, -3.28, -3.12, -2.9, -2.6, 2.6, 2.9, 3.12, 3.28, 3.36]
    for s in (-1, 1):          # the raised strake round it, dark under it
        for u, v in zip(S, S[1:]):
            P = lambda x, o, z: V((x, s*(hw(x)+o), z)); o = V((0, s, 0)); mb.face((P(u, .06, Z), P(v, .06, Z), P(v, .075, D+.07), P(u, .075, D+.07)), [mul(OAK, .8)]*2+[mul(OAK, 1.05)]*2, o); mb.face((P(u, .075, D+.07), P(v, .075, D+.07), P(v, -.005, D+.07), P(u, -.005, D+.07)), mul(OAK, 1.45), UP); mb.face((P(u, -.005, D+.07), P(v, -.005, D+.07), P(v, -.005, D), P(u, -.005, D)), mul(OAK, .7), -o)
    mb.face([V((x, s*hw(x), D-.012)) for s, L in ((-1, S), (1, S[::-1])) for x in L], mul(OAKD, .7), UP); b.append(mb.obj())
    for s in (-1, 1): b += [beam((s*3.30, 0, Z), (s*3.46, 0, D+.42), .13, .16, OAK, (1, 0, 0), 1, True, 5+s)]          # stem posts, fore and aft the same
    base = strip_down(join(b, "Base"), -.8); ms = []
    # ---- the masts, each with its shrouds; the shrouds end at the height of its foot, so it can lean
    for s in (-1, 1):
        x = s*MX; m = [lathe([(.150, D-.02), (.150, D+.40), (.125, D+.44), (.112, 2.0), (.092, 3.05), (.070, MH), (0, MH)], (x, 0, 0), lambda p, n: mul("b98a55", 1.12 if n.x < -.2 else .9), 9, bevel=0), hoop(.150, D+.05, .07, 9, 0, "iron", .014), hoop(.147, D+.34, .06, 9, 0, "iron", .014)]
        place(m[1], (x, 0, 0)); place(m[2], (x, 0, 0)); m += [lash((x, 0, z), UP, r, 2, .044, 8) for z, r in ((1.02, .125), (3.00, .098))]
        m += [cbox((.46, .13, .07), (x, 0, 2.80), OAKD, ch=.015), cbox((.13, .56, .07), (x, 0, 2.865), OAKD, ch=.015)]+[ladder(x, k) for k in (-1, 1)]+[ball(.085, (x, 0, MH+.03), OAKL, (1, 1, .8), 1)]
        ms.append(part(m, "MastL" if s < 0 else "MastR", (x, 0, D), base))
    # ---- the net
    mb = MB(); n, m = 18, 7; cc = "f0e2ba"
    for j in range(m+1):
        for i in range(n+1):
            if (i+j) % 2: continue
            p = knot(i, j)
            for k in (-1, 1):
                if j < m and 0 <= i+k <= n: tape(mb, p, knot(i+k, j+1), .021, cc)
            if 0 < i < n and 0 < j < m: Q = [p+V(q)*.046 for q in ((1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1))]; [mb.face([q+V((0, y*.004, 0)) for q in Q], mul("d9b677", 1.05 if y < 0 else .85), (0, y, 0)) for y in (-1, 1)]
    net = part([mb.obj()], "Net", (0, 0, (NZ0+NZ1)/2), base); mb = MB()
    for j, c in ((0, "d8b878"), (m, "d8b878")):
        for i in range(0, n, 2): cord(mb, knot(i, j), knot(i+2, j), .034, c)
    for i in (0, n):
        for j in range(m): cord(mb, knot(i, j), knot(i, j+1), .028, "d8b878")
    rim = part([mb.obj()], "Rim", (0, 0, (NZ0+NZ1)/2), base)
    # ---- flags on both mast tops
    for s, o in zip((-1, 1), ms): pn, k_ = flag((s*MX, 0, MH-.12), .62, .24, o, "Pennant" if s < 0 else "PennantR", ang=20, ph=s); idle.update(k_)
    # a flyer strikes it at .30: it bulges far out, the masts are drawn towards each other, all springs back
    ys = [(0, 1), (.10, 1.2), (.30, 6.4), (.40, 5.2), (.54, -2.6), (.72, 3.6), (.90, -.8), (1.08, 1.9), (1.24, .7), (T, 1)]; thin = lambda t, y: 1-.0085*abs(y) if t not in (0, T) else 1; fire[net] = {"scale": [(t, (thin(t, y), y, 1)) for t, y in ys]}; fire[rim] = {"scale": [(t, (thin(t, y), 1, 1)) for t, y in ys]}
    for s, o in zip((-1, 1), ms): fire[o] = {"rot": [(t, (0, -s*a, 0)) for t, a in ((0, 0), (.10, .4), (.30, 5.2), (.40, 4.2), (.54, -1.8), (.72, 2.2), (.90, -.9), (1.08, .7), (T, 0))]}; idle[o] = {"rot": [(TI*k/8, (.5*math.sin(2*math.pi*k/8+s), 0, 0)) for k in range(9)]}
    idle[net] = {"scale": [(TI*k/12, (1, 1+.9*math.sin(2*math.pi*k/12), 1)) for k in range(13)]}
    # ---- level 2: yards with furled sails and bronze bands. Level 3: carved bronze-crested stems at both ends, bronze tops, streamers. Both hang on joints of their own that lean as the masts do
    lv = empty("Lv2", (0, 0, 0), base); l3 = empty("Lv3", (0, 0, 0), lv)
    for s in (-1, 1):
        x = s*MX; z = 3.24; w = [tube([(x, -1.04, z), (x, 0, z), (x, 1.04, z)], [.040, .058, .040], lit(OAKD), 6)]; P = [(x, .92*k/4, z+.10+.02*(k % 2)) for k in range(-4, 5)]; w.append(tube(P, [.06, .115, .100, .140, .105, .140, .100, .115, .06], lambda p, n: mul(SAND, 1.05 if n.z > .3 else .74), 7))
        for k in (-.69, -.23, .23, .69): w.append(place(torus(.112, .026, color=OCHRE, rot=(90, 0, 0), seg=7, sides=3, kind="vc"), (x, k, z+.095)))
        w += [place(hoop(r, h, .08, 9, 0, BRONZE, .016), (x, 0, 0)) for h, r in ((D+.50, .126), (1.55, .118), (2.45, .106))]; o = part(w, "YardL" if s < 0 else "YardR", (x, 0, D), lv); fire[o] = fire[ms[s > 0]]; idle[o] = idle[ms[s > 0]]
        w = [lathe([(.075, MH-.04), (.13, MH+.02), (.13, MH+.09), (.05, MH+.14), (.08, MH+.20), (.05, MH+.28), (0, MH+.38)], (x, 0, 0), BRONZE, 8, bevel=0, kind="metal")]+[place(hoop(r, h, .08, 9, 0, BRONZE, .016), (x, 0, 0)) for h, r in ((1.15+.14, .124), (2.0, .112))]; o = part(w, "TopL" if s < 0 else "TopR", (x, 0, D), l3); fire[o] = fire[ms[s > 0]]; idle[o] = idle[ms[s > 0]]
        C = [V((s*(3.38+.10*math.sin(t*3.1)), 0, D+.30+.62*t)) for t in (0, .25, .5, .75, 1)]+[V((s*(3.37-.17+.17*math.cos(a)), 0, D+.95+.17*math.sin(a))) for a in (.5, 1.2, 2.0, 2.9, 3.8, 4.6)]; part([tube(C, [.095, .090, .084, .078, .070, .064, .058, .052, .046, .038, .025], BRONZE, 7, "metal"), ball(.07, C[-1], BRONZE, detail=1, kind="metal")], "StemL" if s < 0 else "StemR", (s*3.3, 0, D), l3)
    finish_("mast_nets", foot, lv, V((0, 0, (NZ0+NZ1)/2)), base, idle, fire, TI, T, NYAW, reach=.6, ao=.42)
# ================================================================ the falling wall
WYAW, WAT = 150.0, V((-.15, -.2598, 0))          # turned to the front of the row; the middle of the row (the winch hexagon pulls the middle of the ground back)
WX, HY, HZ, WT = 3.24, .36, TOP+.04, 2.78          # half its width; the hinge; the top of the wall without its battlements
STILES = (-3.13, -1.732, 0, 1.732, 3.13); TEETH = tuple(-2.95+5.9*k/7 for k in range(8))
AXLE, DR = V((0, -1.50, 1.04)), .24; RING = V((0, -.10, 2.44))          # the drum of the winch; where the rope holds the wall
rx = lambda v, a: Matrix.Rotation(math.radians(a), 3, "X") @ V(v)
def wheel(x, r=.62, seed=1):
    """A great winch wheel on the axle at x: spokes, a rim, handles all round."""
    c = AXLE+V((x, 0, 0)); b = [place(torus(r, .052, color=OAKL, rot=(0, 90, 0), seg=16, sides=5, kind="vc"), c), aim(lathe([(.13, 0), (.13, .16), (.07, .20), (0, .20)], color="iron", sides=8, bevel=0, kind="metal"), c-V((math.copysign(.08, x), 0, 0)), (x, 0, 0))]
    for i in range(4): d = V((0, math.cos(math.pi*i/4), math.sin(math.pi*i/4))); b.append(tube([c-d*(r+.22), c-d*r*.97, c+d*r*.97, c+d*(r+.22)], [.034, .030, .030, .034], lit(OAK), 5))
    return b
def falling_wall():
    foot = neutral_foot("falling_wall", front=False); b = []; idle, fire = {}, {}; T, TI, HIT, LIES, UP_ = 7.0, 2.4, .7, 1.7, 6.75; Z = TOP-.01
    # ---- what stays: a threshold with hinges, behind the wall one raking shore in each hexagon against which it rests, the frame of the winch
    b += [beam((-WX-.04, HY+.06, Z+.05), (WX+.04, HY+.06, Z+.05), .22, .12, OAKD, cuts=1, seed=2)]
    for i, x in enumerate((-2.60, -.866, .866, 2.60)):
        b += [beam((x, -.86, Z+.07), (x, .28, Z+.07), .22, .16, OAKD, cuts=0, seed=i), beam((x, -.74, Z+.10), (x, -.15, 1.52), .17, .17, OAK, cuts=1, seed=i+4), beam((x, -.24, Z+.12), (x, -.24, 1.20), .13, .13, OAKD, cuts=0, rings=False, seed=i+8), cbox((.34, .10, .24), (x, -.13, 1.40), IRON, ch=.015, kind="metal")]
        b.append(aim(lathe([(.075, 0), (.075, .30), (0, .30)], color=IRON, sides=8, bevel=0, kind="metal"), (x-.15, HY+.06, HZ-.02), (1, 0, 0)))
    for s in (-1, 1):
        b += [beam((s*.42, -2.22, Z+.07), (s*.42, -.94, Z+.07), .18, .16, OAKD, cuts=1, seed=s+3), beam((s*.42, -2.05, Z+.12), (s*.42, AXLE.y+.05, AXLE.z+.05), .13, .13, OAK, cuts=1, rings=False, seed=s+5), beam((s*.42, -.98, Z+.12), (s*.42, AXLE.y-.05, AXLE.z+.05), .13, .13, OAK, cuts=1, rings=False, seed=s+7), cbox((.17, .22, .22), (s*.42, AXLE.y, AXLE.z-.10), IRON, ch=.02, kind="metal")]
    b += [beam((-.52, -2.13, Z+.17), (.52, -2.13, Z+.17), .13, .12, OAKD, cuts=0, rings=False, seed=4), rod((0, -2.13, Z+.2), (0, -2.13, 2.36), .034, OAKL, 6, .024), ball(.05, (0, -2.13, 2.38), OAKL, detail=1)]
    base = strip_down(join(b, "Base"), -.8); pn, k_ = flag((0, -2.13, 2.24), .58, .22, base, ang=200); idle.update(k_)
    # ---- the winch: a drum full of rope, a great wheel with handles
    w = [aim(lathe([(.30, 0), (.30, .05), (DR, .05), (DR, .61), (.30, .61), (.30, .66), (0, .66)], color=lambda p, n: mul(OAKL, 1.1 if abs(n.z) > .7 else .85), sides=10, bevel=0), AXLE-V((.33, 0, 0)), (1, 0, 0)), rod(AXLE-V((.70, 0, 0)), AXLE+V((.82, 0, 0)), .055, IRONL, 7, kind="metal")]
    w += [place(torus(DR+.014, .046, color=ROPE[i % 2], rot=(0, 90, 0), seg=9, sides=3, kind="vc"), AXLE+V((-.21+.085*i, 0, 0))) for i in range(6)]+wheel(.70); win = part(w, "Winch", AXLE, base)
    # ---- the wall: a face of fieldstone in a frame of oak, planks and braces on its back, stone teeth on top
    A = V((0, HY, HZ)); g = []; mb = MB(); R = random.Random(9)
    for i, (x0, x1) in enumerate(zip(STILES, STILES[1:])): g.append(flat_wall((x1-.09, .235), (x0+.09, .235), HZ+.22, WT-.22, 4, 2, seed=i+21, c=FIELD, depth=.075, bevel=.025, chip=.4, uneven=.2, lo=True))
    n = 26
    for i in range(n):
        x0, x1 = -WX+2*WX*i/n, -WX+2*WX*(i+1)/n; c = tone(R.choice((OAKL, "b07c48", "a87443")), .09, .6, R); y = .03+R.uniform(-.008, .008); mb.face([V((x0+.012, y, HZ+.02)), V((x1-.012, y, HZ+.02)), V((x1-.012, y, WT-.02)), V((x0+.012, y, WT-.02))], [mul(c, .85)]*2+[mul(c, 1.05)]*2, (0, -1, 0))
    mb.face([V((x, .045, z)) for x, z in ((-WX, HZ), (WX, HZ), (WX, WT), (-WX, WT))], mul(OAKD, .55), (0, -1, 0)); g.append(mb.obj())
    for z in (HZ+.11, WT-.10): g += [beam((-WX, .17, z), (WX, .17, z), .22 if z < 1 else .20, .36, OAK, (0, 1, 0), 1, True, 3)]
    for i, x in enumerate(STILES): g.append(beam((x, .165, HZ+.20), (x, .165, WT-.18), .20, .32, OAK, (0, 1, 0), 0, False, i))
    for i, (x0, x1) in enumerate(zip(STILES, STILES[1:])): p, q = (x0+.12, x1-.12) if i % 2 == 0 else (x1-.12, x0+.12); g.append(beam((p, .015, HZ+.26), (q, .015, WT-.26), .13, .06, OAKD, (0, 1, 0), 0, False, i+5))
    g += [place(cbox((.42, .27, .40), (0, 0, 0), (lambda c: lambda p, n: mul(c, 1.18 if n.z > .7 else .98 if n.z > -.3 else .7))(tone(FIELD, .10, .6, R)), ch=.045), (x, .165, WT-.01)) for x in TEETH]
    for s in (-1, 1): g += [place(torus(.10, .028, color=IRONL, rot=(0, 90, 0), seg=9, sides=4), RING+V((s*.16, .03, 0))), cbox((.16, .05, .22), (s*.16, -.015, RING.z-.11), IRON, ch=.012, kind="metal")]
    # a barrier: stripes in the colour of whoever leads and cream along its crest, before, above and behind, so that everybody sees what will come down
    mb = MB(); n = 22; w_ = 2*WX/n; cl = lambda x: max(-WX+.01, min(WX-.01, x))
    for i in range(-1, n):
        x0, c = -WX+w_*i, mul(SAND if i % 2 else CREAM, .95+.07*(i % 3)); q = [cl(x0), cl(x0+w_), cl(x0+2*w_), cl(x0+w_)]
        mb.face([V((q[0], .356, WT-.235)), V((q[1], .356, WT-.235)), V((q[2], .356, WT+.005)), V((q[3], .356, WT+.005))], mul(c, .92), (0, 1, 0)); mb.face([V((q[1], -.022, WT-.235)), V((q[0], -.022, WT-.235)), V((q[3], -.022, WT+.005)), V((q[2], -.022, WT+.005))], mul(c, .85), (0, -1, 0)); mb.face([V((q[3], .356, WT+.006)), V((q[2], .356, WT+.006)), V((q[2], -.022, WT+.006)), V((q[3], -.022, WT+.006))], c, UP)
    g.append(mb.obj()); g += [place(cbox((.45, .30, .07), (0, 0, 0), SAND if i % 2 else CREAM, ch=.02), (x, .165, WT+.355)) for i, x in enumerate(TEETH)]
    wall = part(g, "Wall", A, base); wall_ = strip_down(wall, -.95)
    # ---- the ropes from the drum to its back. They hang on a joint turned the way they run, so that they can grow longer
    P0 = AXLE+V((0, .10, DR-.02)); v0 = RING-P0; L0 = v0.length; phi = lambda v: math.degrees(math.atan2(v.z, v.y)); hold = empty("Hold", P0, base); hold.rotation_euler.x = math.radians(phi(v0)); mb = MB()
    for s in (-1, 1):
        N = 16; sd = 4; G = [[V((s*.16+(.030+.010*(i % 2))*math.cos(2*math.pi*(k+.5*(i % 2))/sd), L0*i/N, (.030+.010*(i % 2))*math.sin(2*math.pi*(k+.5*(i % 2))/sd))) for k in range(sd)] for i in range(N+1)]
        for i in range(0, N):
            for k in range(sd): q = (G[i][k], G[i][(k+1) % sd], G[i+1][(k+1) % sd], G[i+1][k]); mb.face(q, mul(ROPE[(i+k) % 2], 1.0), sum(q, V())/4-V((s*.16, L0*(i+.5)/N, 0)))
    rope_ = mb.obj(name="Rope"); rope_.parent = hold
    # ---- it creaks, tips, lies on the road, comes up again tooth by tooth of the ratchet
    def lean(t):
        if t < .14: return -1.6*math.sin(math.pi*t/.28)
        if t < HIT: return -1.6*(1-(t-.14)/(HIT-.14))+90*((t-.14)/(HIT-.14))**2.5
        if t < LIES: return 90-2.6*abs(math.sin((t-HIT)/.16*math.pi))*math.exp(-(t-HIT)*7)
        if t < UP_: u = (t-LIES)/(UP_-LIES)*11; k = int(u); f = min(1, (u-k)/.72); return 90*(1-min(1, (k+f*f*(3-2*f))/11))
        return 1.0*math.sin(math.pi*(t-UP_)/(T-UP_))*-1
    ts = [i/30 for i in range(0, 24)]+[.8+i/10 for i in range(0, 62)]+[T]; ts = sorted({round(t*30)/30 for t in ts+[HIT, LIES, UP_]}); kw, kr, ks, kd = [], [], [], []
    for t in ts:
        a = 0 if t in (0, ts[-1]) else lean(t); v = A+rx(RING-A, -a)-P0; kw.append((t, (-a, 0, 0))); kr.append((t, (phi(v)-phi(v0), 0, 0))); ks.append((t, (1, v.length/L0, 1))); kd.append((t, (-math.degrees((v.length-L0)/DR), 0, 0)))
    fire[wall] = {"rot": kw}; fire[rope_] = {"rot": kr, "scale": ks}; fire[win] = {"rot": kd}; idle[win] = {"rot": [(TI*k/8, (1.2*math.sin(2*math.pi*k/8), 0, 0)) for k in range(9)]}
    # ---- level 2: bronze on the teeth and the corners of the frame, two cream banners. Level 3: a stern stone face with a bronze brow in the middle, flags on the corners
    L = [place(cbox((.47, .32, .08), (0, 0, 0), BRONZE, ch=.02, kind="metal"), (x, .165, WT+.37)) for x in TEETH]+[place(cone(.12, .13, (0, 0, 0), BRONZE, 4, bevel=0, kind="metal", spin=.5), (x, .165, WT+.44)) for x in TEETH]
    for x in STILES: L += [strap((x, .165, z), UP, .22, .34, .10, BRONZE, (0, 1, 0)) for z in (HZ+.42, WT-.42)]
    for x in (-2.43, 2.43): L += [place(cloth(.62, 1.25, SAND, OCHRE, .16, .02, False, False, 5), (x, .345, WT-.12)), aim(cyl(.026, .80, color=BRONZE, sides=6, bevel=0, kind="metal"), (x-.40, .385, WT-.11), (1, 0, 0))]
    lv = part(L, "Lv2", A, wall); y = .36; st = lambda s, at, rot=(0, 0, 0), c=FIELD, k=1.0: place(cbox(s, (0, 0, -s[2]/2), lambda p, n: mul(c, k*(1.2 if n.z > .5 else 1.0 if n.z > -.4 else .7)), ch=min(s)*.22), at, rot)
    # the face is large and plain: a heavy bronze brow, two small angry eyes, a block of a nose, a mouth with four teeth
    L = [st((.40, .26, .74), (0, y+.10, 1.42), c="ddd6c8"), st((1.44, .08, .40), (0, y+.01, .78), c="2b2622")]+[st((.28, .12, .30), (x, y+.05, .80), c="efe7d5") for x in (-.51, -.17, .17, .51)]
    for s in (-1, 1): L += [st((1.02, .28, .28), (s*.60, y+.10, 2.08), (0, s*-15, 0), BRONZE, 1.05), st((.62, .06, .34), (s*.62, y+.01, 1.70), (0, s*-8, 0), "2b2622"), st((.20, .06, .20), (s*.48, y+.04, 1.68), c="ffcf6a"), st((.34, .18, .46), (s*.96, y+.05, 1.20), (0, s*10, 0), "cbc4b7")]
    for s in (-1, 1): L += [rod((s*(WX-.03), .165, WT), (s*(WX-.03), .165, WT+1.02), .030, OAKL, 6, .022), ball(.05, (s*(WX-.03), .165, WT+1.04), BRONZE, detail=1, kind="metal")]
    l3 = part(L, "Lv3", A, lv)
    for s in (-1, 1): pn, k_ = flag((s*(WX-.03), .165, WT+.92), .52, .20, l3, "Pennon"+"LR"[s > 0], ang=170, ph=s); idle.update(k_)
    finish_("falling_wall", foot, lv, A+V((0, WT-HZ, .06)), base, idle, fire, TI, T, WYAW, WAT, reach=.7, ao=.46)
# ================================================================ the upgrades (built by trim_a.py, which calls this)
def spikes(c, r, n, h=.15, w=.055, col_="a9afbc", skip=lambda d: False):
    """Iron spikes all over a ball."""
    b = []
    for i in range(n):
        z = 1-2*(i+.5)/n; a = 2.39996*i; d = V((math.sqrt(1-z*z)*math.cos(a), math.sqrt(1-z*z)*math.sin(a), z))
        if not skip(d): b.append(aim(cone(w, h, (0, 0, 0), lambda p, n_: mul(col_, 1.35 if n_.z > .2 else .9), 5, bevel=0, kind="metal"), V(c)+d*(r-.02), d))
    return b
def carousel_trim(T):
    m = {}; Q = [(i+1, a, hx(RINGR, a, AZ-.05)) for i, a in enumerate(ARMS)]; C = lambda p: p-UP*(CH+RB-.02)
    for i, a, p in Q:          # A1 spikes on the balls, A2 two small flails beside each
        m["A1_Chain%d" % i] = spikes(C(p), RB+.015, 17, .20, .070, skip=lambda d: d.z > .80); s = hx(1, a+90); b = []
        for k in (-1, 1):
            u = p+s*k*.05; v = p+s*k*.60+hx(.06, a)-UP*.34; b += chain(u, v+(u-v).normalized()*.11, 3, .036, .015)+[ball(.125, v, IRON, detail=1, kind="metal")]+spikes(v, .125, 6, .11, .045)
        m["A2_Chain%d" % i] = b
    b = []
    for i, a, p in Q:          # B1: a second ring under each arm, coils of spare chain round its end, a loop of it hanging at its side
        d, s = hx(1, a), hx(1, a+90)
        for r in (1.03, 1.13, 1.23): b.append(aim(torus(.172, .040, color=IRONL, seg=8, sides=3), d*r+UP*AZ, d))
        G = [d*(1.02+.58*t)+s*.17+UP*(AZ-.02-.30*4*t*(1-t)) for t in (0, .2, .4, .6, .8, 1)]; b += [link(u, v, .055, .021, 90*(k % 2)) for k, (u, v) in enumerate(zip(G, G[1:]))]; b.append(place(torus(.085, .026, color=IRONL, rot=(90, 0, 0), seg=9, sides=4), d*1.62+s*.13+UP*(AZ-.02), (0, 0, a+90)))
    m["B1_Spin"] = b
    # B2: a great cog wheel round the hub, on the ground between two arms a pot of grease with a brush
    N = 16; G = []
    for i in range(N):
        t = 2*math.pi*i/N; e = math.pi/N
        for f, r in ((-.95, .60), (-.45, .60), (-.35, .72), (.35, .72)): G.append((r*math.cos(t+e*f), r*math.sin(t+e*f)))
    m["B2_Spin"] = [place(cprism(G, .09, color=lambda p, n: mul("d3a05c", 1.15 if abs(n.y) > .6 else .8)), (0, 0, .955), (90, 0, 0)), place(torus(.52, .025, color=BRONZE, seg=16, sides=4), (0, 0, 1.0))]
    c = hx(1.02, 330, TOP); GR = lambda p, n: mul("e3b93c", 1.25 if n.z > .4 else .9)
    m["B2"] = put([lathe([(.17, 0), (.21, .10), (.19, .27), (.22, .30), (.22, .34), (.17, .34)], color=IRON, sides=10, bevel=0, kind="metal"), lathe([(.19, .33), (.12, .39), (0, .42)], color=GR, sides=9, bevel=0), tube([(.16, .05, .37), (.235, .08, .34), (.235, .08, .20), (.23, .08, .12)], [.03, .034, .026, .032], GR, 5), rod((.03, 0, .36), (-.16, -.08, .78), .022, OAKL, 5), lathe([(.17, .0), (.13, .015), (0, .018)], (.24, .12, 0), GR, 8, bevel=0)], c)
    b, w = [], []
    for i, a, p in Q:
        d, s = hx(1, a), hx(1, a+90)
        # A3: a wind sail of cream cloth on each arm, set to its side, bellied by the wind
        mb = MB(); X = [0, .25, .5, .75, 1]; Zs = [0, .33, .66, 1]; P = lambda u, v: d*(.96+.48*X[u])+s*(-.13-.17*math.sin(math.pi*X[u])*math.sin(math.pi*(.15+.7*Zs[v])))+UP*(AZ+.16+.62*Zs[v])
        for u in range(4):
            for v in range(3): q = (P(u, v), P(u+1, v), P(u+1, v+1), P(u, v+1)); c = OCHRE if v == 1 else CREAM; mb.face(q, [mul(c, 1.05), mul(c, 1.05), c, c], -s); mb.face([x+s*.006 for x in q], mul(c, .82), s)
        b.append(spare(mb.obj())); b += [rod(d*r+s*-.125+UP*(AZ-.05), d*r+s*-.125+UP*(AZ+.86), .026, OAK, 5) for r in (.95, 1.45)]+[rod(d*.90+s*-.125+UP*z, d*1.50+s*-.125+UP*z, .022, OAK, 5) for z in (AZ+.15, AZ+.79)]
        # B3: a great iron weight on each arm, thick rope on both sides of it
        w += [place(cbox((.27, .44, .42), (0, 0, -.21), IRON, ch=.05, kind="metal"), d*1.02+UP*AZ, (0, 0, a)), place(torus(.075, .024, color=IRONL, rot=(90, 0, 0), seg=9, sides=4), d*1.02+UP*(AZ+.26), (0, 0, a+90)), lash(d*.80+UP*AZ, d, .125, 3, .046, 8, True), lash(d*1.24+UP*AZ, d, .125, 3, .046, 8, True)]
    m["A3_Spin"] = b; m["B3_Spin"] = w; return m
def nets_trim(T):
    m = {}; W = lambda L: turned(L, NYAW); D = TOP+.16
    # A1: at each end a boom that holds a wing of net away from the mast
    for s, k in ((-1, "L"), (1, "R")):
        x = s*MX; e = V((s*3.86, 0, 1.92)); a, b_ = V((x+s*.10, 0, 1.24)), V((x+s*.07, 0, 2.92)); mb = MB(); n = 5; P = lambda i, j: a.lerp(b_, j/n).lerp(e, i/n) if i < n else e
        for i in range(n):
            for j in range(n+1):
                if j < n: cord(mb, P(i, j), P(i+1, j+(0 if i == n-1 else 1)) if i < n-1 else e, .0165, "f0e2ba"); cord(mb, P(i, j+1), P(i+1, j) if i < n-1 else e, .0165, "f0e2ba")
        for u, v in ((a, e), (b_, e)): cord(mb, u, v, .030, "d8b878")
        m["A1_Mast"+k] = W([mb.obj(), rod((x+s*.08, 0, 1.10), e+V((s*.10, 0, .03)), .050, OAK, 6, .036), ball(.07, e+V((s*.12, 0, .04)), OAKL, detail=1), lash((x, 0, 1.18), UP, .124, 3, .036, 8)])
    # B1: a pot of tar over a small fire at the foot of a mast, its steam, a black dip on the ropes
    c = V((-1.72, 0, D)); TAR = lambda p, n: mul("17151b", 2.8 if n.z > .6 else 1.0); b = [lathe([(.16, .16), (.25, .24), (.27, .36), (.22, .48), (.26, .51), (.26, .55), (.21, .55)], color=IRON, sides=11, bevel=0, kind="metal"), lathe([(.22, .53), (.10, .56), (0, .57)], color=TAR, sides=9, bevel=0, kind="metal"), tube([(.20, .08, .55), (.275, .11, .52), (.285, .12, .40), (.28, .12, .30)], [.035, .038, .028, .036], TAR, 5, "metal")]
    b += [rod(hx(.27, a, 0), hx(.20, a, .30), .024, IRONL, 5, kind="metal") for a in (90, 210, 330)]+[aim(cyl(.045, .34, color=lambda p, n: mul("6d4c33", 1.2), sides=6, bevel=0), hx(.17, a, .05), hx(-1, a, .15)) for a in (20, 140, 260)]+[lathe([(.13, .04), (.07, .12), (0, .20)], color="gold", sides=7, bevel=0, kind="glow_fire")]
    b += [ball(r, (x, y, z), "d9d5cf", (1, 1, .85), 1, .2, i) for i, (r, x, y, z) in enumerate(((.10, .02, 0, .72), (.13, .06, .03, .92), (.09, .14, .02, 1.12), (.055, .20, .05, 1.28)))]; b.append(rod((.05, 0, .52), (.24, -.17, .98), .020, OAKL, 5)); m["B1"] = W(put(b, c))
    # A2: lead weights along the foot rope. B2: barbed hooks in the meshes
    b = []
    for i in range(1, 18, 2): p = knot(i, 0) if i % 2 == 0 else knot(i-1, 0).lerp(knot(i+1, 0), .5); b += [rod(p, p-UP*.10, .014, ROPE[1], 4), place(lathe([(.045, -.36), (.105, -.34), (.095, -.20), (.045, -.10), (0, -.08)], color=lambda q, n: mul("8a92a3", 1.35 if n.z > .3 else .92), sides=7, bevel=0, kind="metal"), p)]
    m["A2"] = W(b); mb = MB()
    for j in range(1, 7):
        for i in range(1, 18):
            if (i+j) % 2 or (i//2+j) % 2 or j == 6: continue
            p = knot(i, j); O = [(1.45*u, 1.45*v) for u, v in [(-.018, .02), (.018, .02), (.020, -.12), (.055, -.155), (.085, -.12), (.080, -.03), (.115, -.05), (.128, -.13), (.075, -.205), (.02, -.195), (-.018, -.14)]]
            for y in (-.022, .022): F = [p+V((u, y, v)) for u, v in O]; [mb.face((F[a], F[b_], F[c_], F[d]), mul("7d8596", 1.1 if y < 0 else .8), (0, y, 0)) for a, b_, c_, d in ((0, 1, 2, 10), (10, 2, 3, 9), (9, 3, 4, 8), (8, 4, 5, 7))]; mb.face((F[5], F[6], F[7]), mul("7d8596", 1.2), (0, y, 0))
    m["B2_Net"] = W([mb.obj("metal")])
    # A3: a line of small bright flags from mast top to mast top. B3: a lookout barrel on the right mast, a spyglass over its rim
    F = lambda t: V((MX*(2*t-1), 0, MH-.16-.30*4*t*(1-t))); mb = MB(); N = 13
    for i in range(12): cord(mb, F(i/12), F((i+1)/12), .018, ROPE[0])
    for i in range(N):
        t = (i+.5)/N; p = F(t); w = .125; c = ("d8483a", CREAM, "e9b13a", "5f9e58")[i % 4]
        for y in (-1, 1): mb.face((p+V((-w, y*.004, 0)), p+V((w, y*.004, 0)), p+V((0, y*.004+.05, -.34))), mul(c, 1.08 if y < 0 else .92), (0, y, 0))
    m["A3"] = W([spare(mb.obj())]); z = 3.36; x = MX
    b = [lathe([(.10, z-.06), (.24, z), (.29, z+.16), (.29, z+.32), (.27, z+.40), (.225, z+.40), (.235, z+.12), (0, z+.10)], (x, 0, 0), lambda p, n: mul(OAKL if int((math.atan2(p.y, p.x-x)+math.pi)*10/math.pi) % 2 else "a8743f", 1.15 if n.z > .3 else .95), 14, bevel=0)]+[place(hoop(r, h, .05, 14, 0, "iron", .012), (x, 0, 0)) for r, h in ((.262, z+.04), (.288, z+.27))]
    b += [tube([(x-.12, -.20, z+.46), (x-.30, -.36, z+.52)], [.030, .036], BRONZE, 7, "metal"), tube([(x-.30, -.36, z+.52), (x-.42, -.47, z+.555)], [.044, .044], BRONZE, 7, "metal"), rod((x-.16, -.20, z+.36), (x-.22, -.29, z+.49), .018, OAKD, 4)]
    m["B3_MastR"] = W(b); return m
def wall_trim(T):
    m = {}; W = lambda L: turned(L, WYAW, WAT); y = .36; R = random.Random(3); gaps = [(a+b)/2 for a, b in zip(TEETH, TEETH[1:])]
    # A1: big square stones between the teeth, roped down
    b = []
    for i, x in enumerate(gaps): b += [hewn(.36, .40, .44, (x, .165, WT-.01), "d8d0bf", (0, 0, R.uniform(-7, 7)), .05, .94, .045, i+3)]+([strap((x, .165, WT+.21), (1, 0, 0), .42, .47, .05, ROPE[1], UP, False)] if i % 2 == 0 else [])
    m["A1_Wall"] = W(b)
    # B1: one more row: a hoarding of pointed planks before the teeth, on posts
    b = []; n = 22
    for i in range(n): w = 2*WX/n; c = tone(R.choice((OAKL, "b07c48", "c79558")), .09, .6, R); h = .92+R.uniform(-.03, .03); b.append(cprism([(-w/2+.008, 0), (w/2-.008, 0), (w/2-.008, h-.13), (0, h), (-w/2+.008, h-.13)], .07, (-WX+w*(i+.5), y+.045, WT-.02), (lambda c: lambda p, q: mul(c, 1.35 if q.z > .3 else 1.0 if abs(q.y) > .8 else .7))(c)))
    b += [beam((-WX, y-.02, WT+z), (WX, y-.02, WT+z), .07, .09, OAKD, (0, 1, 0), 0, False, 4) for z in (.56,)]+[strap((x, y+.045, WT+.30), UP, .32, .09, .08, "iron", (0, 1, 0)) for x in (-2.95, -1.0, 1.0, 2.95)]; m["B1_Wall"] = W(b)
    # A2: iron bands over the wall and rows of studs on its face
    b = []; stud = lambda x, z, r=.085: aim(cone(r, .12, (0, 0, 0), lambda p, n: mul("8a909e", 1.4 if n.y < 0 else .95), 4, bevel=0, kind="metal", spin=.5), (x, y-.02, z), (0, 1, 0))
    for x in (gaps[1], gaps[5]): b += [cbox((.17, .045, 1.05), (x, y, WT-1.12), IRON, ch=.012, kind="metal"), cbox((.17, .40, .045), (x, .165, WT-.005), IRON, ch=.012, kind="metal"), cbox((.17, .045, .62), (x, -.045, WT-.62), IRON, ch=.012, kind="metal")]
    for x in STILES[:2]+STILES[3:]: b += [stud(x, z) for z in (.75, 1.10, 1.45, 1.80, 2.15)]
    for i in range(12): b += [stud(-2.95+5.9*i/11, z) for z in (HZ+.12, WT-.10)]
    m["A2_Wall"] = W(b)
    m["B2_Winch"] = W(wheel(-.70)+[place(torus(DR+.05, .034, color=ROPE[0], rot=(0, 90, 0), seg=10, sides=4, kind="vc"), AXLE+V((-.54, 0, 0)))])          # B2: a second wheel on the other side
    # A3: baskets of broken stone on the face, heaps of it by the shores
    def rubble(p, n, r, seed): Q = random.Random(seed); return [ball(Q.uniform(.6, 1)*r, V(p)+V((Q.uniform(-1, 1)*r*1.5, Q.uniform(-.6, .6)*r, Q.uniform(0, 1)*r)), tone(FIELD, .14, .7, Q), (1, 1, .8), 1, .45, seed*7+i) for i in range(n)]
    b = []
    for i, x in enumerate((-1.62, 1.62, -2.90, 2.90)):
        z = 1.60 if i < 2 else 1.10; b += [place(lathe([(.17, -.17), (.24, .14), (.27, .17), (.22, .17), (.18, .06), (0, .06)], color=lambda p, n: mul("c79a55" if int(p.z*24) % 2 else "9c7238", 1.1), sides=9, bevel=0), (x, y+.22, z), (0, 0, 0), (1.15, .82, 1.15))]+rubble((x, y+.22, z+.19), 4, .13, i+2)+[tube([(x+s*.22, y+.20, z+.18), (x+s*.08, y+.05, z+.62), (x, y+.02, z+.66)], .020, ROPE[0], 4) for s in (-1, 1)]
    m["A3_Wall"] = W(b); m["A3"] = W([o for i, x in enumerate((-1.73, 1.73)) for o in rubble((x, -.50, TOP+.06), 7, .19, i+11)])
    # B3: two great iron weights on the top corners
    b = []
    for s in (-1, 1): x = s*(WX+.24); b += [lathe([(.20, WT-.78), (.27, WT-.72), (.235, WT-.30), (.15, WT-.22), (.09, WT-.16), (0, WT-.16)], (x, .165, 0), IRON, 8, bevel=0, kind="metal"), place(torus(.10, .030, color=IRONL, rot=(90, 0, 0), seg=9, sides=4), (x, .165, WT-.08)), beam((s*(WX-.42), .165, WT+.06), (s*(WX+.40), .165, WT+.06), .16, .13, OAKD, cuts=0, seed=s+2), strap((x, .165, WT+.06), (1, 0, 0), .16, .13, .10, "iron", UP, False)]
    m["B3_Wall"] = W(b); return m
TRIMS = dict(chain_carousel=carousel_trim, mast_nets=nets_trim, falling_wall=wall_trim)
ALL = dict(chain_carousel=chain_carousel, mast_nets=mast_nets, falling_wall=falling_wall)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(ALL))
    for n_ in only: RND.seed(7); reset(); ALL[n_]()
