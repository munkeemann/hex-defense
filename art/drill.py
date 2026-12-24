"""Barracks (the owner's "Drill Ring"), the Humans' tower that drums up men: one ring of cream stone round a yard of sand. A low curved hall closes it to the back, stands to both sides, a tunnel arch to the front (30 degrees); the drum tower holds one end of the hall.
    python art/build.py drill.py                                the tower
    python art/build.py drill.py --only=soldier [--film]        game/assets/towers/drill_soldier.glb
    python art/build.py trim_a.py --only=drill_ring --check     its six upgrade parts (drill_trim below)
    python art/build.py look.py --out=x "--put=drill_ring@0,0+3^aba" --span=7 --anim=fire --times=0,.2,.6,.9,1.3
It never turns (no Head). Parts that move: Drummer with ArmR and ArmL, Drum, Dummy, CurtainR and CurtainL. Muzzle = the ground in the mouth of the arch; the squad comes out at .60 s.
The ground: a row of three hexagons with two before it. The ring's middle C lies on the axis to the front, so hall, stands and arch fit the five hexagons as arcs; angles below are the usual ones (0 = east, 90 = north)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big
import craft, units as U, humans1 as H1
M = dict(c="f7f2e8", low="marble_shade"); OAK, OAKD, OAKL, STEEL = "84572f", "5f3d23", "b9854f", "bcc7d6"
C = V((.14, .242, 0)); FRONT = 60          # the middle of the yard; the way it looks
RS, RT, RH = .80, 1.50, 1.45               # the sand, the outside of the stands, the outside of the hall
W = V((-1.98, .30, 0)); PF = V((-1.07, .242, 0)); DK = .80          # the drum tower, the platform before it and how high it is
E = C+V((.5, -.866, 0))*1.38               # the round end of the hall
GATE = .82; GW, GH, GD, GO, GA = .90, 1.28, .42, .27, 1.02          # the arch: how far out; wide, high, deep; half its opening, the height of that
DUM = C+V((0, 0, TOP+.01)); DRUM = V((-.835, .242, DK)); MAN = V((-1.265, .242, DK))
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
IRON = lambda p, n: mul("3c3e48", 1.7 if n.z > .55 else 1.1 if n.z > .1 else .75)
def put(L, at=(0, 0, 0), rot=(0, 0, 0), k=1.0): return [place(o, at, rot, k) for o in L if o]
def cost(L, what):
    if "--cost" in sys.argv: print("NOTE   %5d %s" % (sum(len(p.vertices)-2 for o in L if o for p in o.data.polygons), what))
    return L
def unseen(o, by=()):
    """Drops the faces nobody can ever see from above (a stone's side in its joint, a tile under the next roof). by = what else stands in the way."""
    P, F = [], []
    for q in (o, *by): k = len(P); P += [q.matrix_world @ v.co for v in q.data.vertices]; F += [[k+i for i in p.vertices] for p in q.data.polygons]
    tree = BVHTree.FromPolygons(P, F); D = [hx(math.cos(math.radians(p)), y+p, math.sin(math.radians(p))) for p in (28, 45, 62, 85) for y in range(0, 360, 20)]; bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); dead = []; m = o.matrix_world.translation
    for f in bm.faces:
        if f.calc_area() > .05: continue          # the dark core behind the stones: it shows through the joints
        c = f.calc_center_median(); see = [d for d in D if d.dot(f.normal) > .02]; spots = [c+m+f.normal*.0015]+[c.lerp(v.co, .8)+m+f.normal*.0015 for v in f.verts]
        if not any(tree.ray_cast(p, d, 9)[0] is None for p in spots for d in see): dead.append(f)
    print("NOTE   %s: %d of %d faces are never seen" % (o.name, len(dead), len(bm.faces))); bmesh.ops.delete(bm, geom=dead, context="FACES"); bm.to_mesh(o.data); bm.free(); return o
def part(L, name, at, par=None):
    o = join([x for x in L if x], name); pivot(o, at); return parent(o, par) if par else o
# ================================================================ stone laid in arcs (all round the origin)
def arc_wall(r, a0, a1, z0, z1, rows, n, seed=1, out=True, top=None):
    """A wall along an arc; it looks outward, or to the middle (out=False)."""
    if not out: a0, a1 = a1, a0
    mb = MB(); P = lambda t, z: hx(r, a0+(a1-a0)*t, z); courses(mb, P, z0, z1, rows, n, False, rng(seed), M["c"], low=M["low"], depth=.03, lo=True); k = 2*n; s = 1 if out else -1
    for i in range(k): a, b = P(i/k, 0), P((i+1)/k, 0); q = lambda p: V((p.x, p.y, 0))*(1-s*.014/r); mb.face((q(a)+UP*z0, q(b)+UP*z0, q(b)+UP*z1, q(a)+UP*z1), joint(M["c"]), (a+b)*s)
    return mb.obj(name="arc_wall")
def arc_step(mb, r0, r1, a0, a1, z0, z1, n, R, ends=True, c="f7f2e8", back=False):
    """One step of the stands: long hewn stones along an arc, a light worn edge toward the middle."""
    J = [0]+[(i+R.uniform(-.10, .10))/n for i in range(1, n)]+[1]; w = .020
    for t0, t1 in zip(J, J[1:]):
        g = .006/r1*57.3; A = [a0+(a1-a0)*t0+g+(a1-a0)*(t1-t0)*k/2 for k in (0, 1, 2)]; A[2] -= 2*g; A[1] -= g; cc = stone_color(c, R); e = R.uniform(-.005, .005); zt = z1+e; hi = mix(mul(cc, 1.06), "snow", .5); r_ = r0+R.uniform(-.004, .006)
        for a, b in zip(A, A[1:]):
            m = hx(1, (a+b)/2); mb.face((hx(r_, a, z0), hx(r_, b, z0), hx(r_, b, zt-w), hx(r_, a, zt-w)), [mul(cc, .72), mul(cc, .72), mul(cc, .95), mul(cc, .95)], -m); mb.face((hx(r_, a, zt-w), hx(r_, b, zt-w), hx(r_+w, b, zt), hx(r_+w, a, zt)), hi, UP-m)
            mb.face((hx(r_+w, a, zt), hx(r_+w, b, zt), hx(r1, b, zt), hx(r1, a, zt)), [mul(cc, 1.04), mul(cc, 1.04), mul(cc, .93), mul(cc, .93)], UP)
            if back: mb.face((hx(r1, a, z0), hx(r1, b, z0), hx(r1, b, zt), hx(r1, a, zt)), mul(cc, .85), m)
        for a, s in ((A[0], -1), (A[2], 1)): mb.face((hx(r_, a, z0), hx(r1, a, z0), hx(r1, a, zt), hx(r_, a, zt)), mul(cc, .7), hx(1, a+90*s))
def tile(mb, P, u0, u1, t0, t1, c, R, th=.018, lip=.02, chip=.12):
    """craft.tile for a building with three roofs: only what is seen from above, 8 triangles instead of 14."""
    g = (u1-u0)*.035; a, b = u0+g, u1-g; w = b-a; dt = t1-t0; k = R.uniform(.18, .28); lo = [(a, t0+dt*.28), (a+w*k, t0), (b-w*k, t0), (b, t0+dt*.28)]; q = lip*R.uniform(.75, 1.35); sw = R.uniform(-1, 1)*lip*.3; f = lambda u: sw*((u-a)/w-.5)*2; X = lambda u, t, l: (lambda p: p[0]+p[1]*l)(P(u, t))
    L = [X(u, t, q+th+f(u)) for u, t in lo]; D = [X(b, t1, th*.5), X(a, t1, th*.5)]; hi, dk = mix(mul(c, 1.16), "sky", .10), mul(c, .5); mb.face(L+D, [mul(c, 1.02), hi, hi, mul(c, 1.02), dk, dk], P((a+b)/2, (t0+t1)/2)[1])
    dn = X((a+b)/2, t0, 0)-X((a+b)/2, t1, 0); K = [X(u, t, 0) for u, t in lo[1:3]]; mb.face((K[0], K[1], L[2], L[1]), mix(mul(c, .8), "sky", .12), dn); mb.face((L[0], K[0], L[1]), mul(c, .5), dn); mb.face((K[1], L[3], L[2]), mul(c, .5), dn)
craft.tile = tile
def window(w=.12, h=.24, seed=1, frame=M["c"]):
    """A lit pointed window like craft.window, a fifth of its triangles: there are ten of them here."""
    g, m = MB(), MB(); R = random.Random(seed); k = "metal" if frame == "gold" else "vc"; I = arch(w, h, 2); t = .032; O = arch(w+2*t, h+t*1.5, 2); g.face([V((x, .014, z)) for x, z in I], "gold", (0, 1, 0))
    for i in range(1, len(I)):
        j = (i+1) % len(I); a, b, d, e = V((I[i][0], .034, I[i][1])), V((I[j][0], .034, I[j][1])), V((O[j][0], .034, O[j][1])), V((O[i][0], .034, O[i][1])); c = mix(tone(frame, .07, .5, R), "snow", .15 if k == "vc" else 0); m.face((a, b, d, e), mul(c, 1.08 if i < 4 else .92), (0, 1, 0)); o = (d+e)/2-V((0, .034, h/2)); m.face((e, d, d-V((0, .06, 0)), e-V((0, .06, 0))), mul(c, .85), o)
    for a, b in (((-w/2, h*.16), (w/2, h*.52)), ((w/2, h*.16), (-w/2, h*.52))): a, b = V((a[0], .018, a[1])), V((b[0], .018, b[1])); q = (b-a).cross(V((0, 1, 0))).normalized()*w*.05; m.face((a-q, b-q, b+q, a+q), "5b4a30", (0, 1, 0))
    c = mix("marble", "snow", .3); x = w/2+t*1.5; m.face([(-x, 0, .006), (x, 0, .006), (x, .062, 0), (-x, .062, 0)], mul(c, 1.05) if k == "vc" else GOLD, UP); m.face([(-x, .062, 0), (x, .062, 0), (x, .055, -.045), (-x, .055, -.045)], mul(c, .85) if k == "vc" else "gold_dark", (0, 1, 0)); return join([g.obj("glow_window"), m.obj(k)], "window")
def tooth(): return place(cbox((.20, .115, .17), color=lambda p, n: mix(mul(M["c"], 1.05), "snow", .5) if n.z > .3 else mul(M["c"], .92), ch=.022))
def stand(a0, a1, seed):
    """Three low steps, a parapet behind them, piers at both ends."""
    R = random.Random(seed); mb = MB(); L = a1-a0
    for i in range(3): arc_step(mb, RS+.215*i, RS+.215*i+.235, a0, a1, TOP-.02, TOP+.14*(i+1), max(2, round(L*(RS+.2*i)/57.3/.42)), R)
    arc_step(mb, RT-.09, RT+.035, a0, a1, TOP+.40, TOP+.56, round(L*RT/57.3/.36), R, back=True); return [mb.obj(name="stand"), arc_wall(RT, a0, a1, TOP-.03, TOP+.42, 2, round(L*RT/57.3/.30), seed)]
def arc_roof(r0, rm, r1, a0, a1, z, h, rows=4, w=.19, seed=3):
    """The hall's roof: single blue tiles on two slopes that follow the curve, a golden ridge."""
    Q = random.Random(seed); mb = MB(); out = []
    for ra, m in ((r1, 1), (r0, -1)):
        def f(u, t, ra=ra, m=m): a = a0+(a1-a0)*u; o = hx(1, a); return o*(ra+(rm-ra)*t)+UP*(z+h*t**.92), (o*m*h+UP*abs(ra-rm)).normalized()
        for i in range(rows):
            t0 = i/rows; r = ra+(rm-ra)*t0; n = max(3, round(math.radians(a1-a0)*r/w)); J = [0]+[(j+(.5 if i % 2 else 1)+Q.uniform(-.1, .1))/n for j in range(n if i % 2 else n-1)]+[1]
            for a, b in zip(J, J[1:]): tile(mb, f, a, b, t0-(.12/rows if i else 0), min(1, (i+1.3)/rows), tone(Q.choice(BLUES), .09, .4, Q), Q)
        k = 10
        for i in range(k): p = [f(u, t)[0]-UP*.006 for u, t in ((i/k, 0), ((i+1)/k, 0), ((i+1)/k, 1), (i/k, 1))]; mb.face(p, "173067", f((i+.5)/k, .5)[1]); e = UP*.055; mb.face((p[0]+UP*.004, p[1]+UP*.004, p[1]-e, p[0]-e), mul(OAK, 1.15), hx(m, a0+(a1-a0)*(i+.5)/k))          # the board along the eave
    out += [spare(mb.obj()), ridge([hx(rm, a0+(a1-a0)*i/8, z+h+.012) for i in range(9)], .052, "gold", 9, Q, end=False)]; return out
# ================================================================ the arch
def vault(half, h, n=8):
    """The opening's outline from the right foot over the top to the left one: straight jambs, a round head."""
    s = h-half; return [(half, 0)]+[(half*math.cos(math.pi*i/n), s+half*math.sin(math.pi*i/n)) for i in range(n+1)]+[(-half, 0)]
def gate():
    """The tunnel arch, its opening along Y, its middle at the origin: great voussoirs with a gold key stone on both faces, a cornice, teeth."""
    b = []; R = random.Random(12); hw, hd = GW/2, GD/2; I = vault(GO, GA-TOP); mb = MB(); c = M["c"]; s0 = GA-TOP-GO
    out = [(hw, 0), (hw, GH-TOP), (-hw, GH-TOP), (-hw, 0)]; b.append(cprism([(x*.985, z) for x, z in out]+[p for p in I[::-1]], GD-.03, color=lambda p, n: joint(c) if abs(n.y) > .5 else mul(joint(c), .55) if abs(p.x) < GO+.01 and p.z < GA-TOP+.01 else joint(c)))
    for s in (1, -1):
        F = lambda x, y, q, s=s: V((-x*s, s*(hd-.012+q), y)); t = .135; O = vault(GO+t, GA-TOP+t)
        for i in range(1, 9):          # the stones round the head
            key = i in (4, 5); k = [I[i], O[i], O[i+1], I[i+1]]
            if i == 5: continue
            if i == 4: k = [I[4], (O[4][0]*1.0, O[4][1]+.05), (O[6][0], O[6][1]+.05), I[6]]
            stone(mb, F, k if (k[1][0]-k[0][0])*(k[2][1]-k[0][1])-(k[1][1]-k[0][1])*(k[2][0]-k[0][0]) > 0 else k[::-1], .045+(.02 if key else 0), mix(stone_color(c, R), "snow", .15), .010, R, False, .1, -.02)
        for x0 in (GO, -hw):          # the jambs
            z = 0
            for j, h in enumerate((.26, .22, s0-.48)): stone(mb, F, [(x0+p[0], z+p[1]) for p in chipped(hw-GO, h, .3, R)], .035, stone_color(c, R), .012, R); z += h
        for x in (1, -1):          # what is left beside the head
            O_ = vault(GO+t+.012, GA-TOP+t+.012); q = [(x*p[0], p[1]) for p in O_[1:5] if p[0] <= hw]; e = [(x*hw, s0+.02)]+[(x*(hw-.005), GH-TOP-.01), (x*.02, GH-TOP-.01)]+[(x*.02, O_[5][1]+.05)]+q[::-1]; ar = sum(a[0]*d[1]-d[0]*a[1] for a, d in zip(e, e[1:]+e[:1])); stone(mb, F, e if ar > 0 else e[::-1], .022, stone_color(c, R), .010, R)
    for s in (1, -1): block_rows(mb, s, hw, hd, GH-TOP, R)
    b.append(mb.obj()); b.append(cbox((GW+.10, GD+.10, .075), (0, 0, GH-TOP-.01), mix(c, "snow", .3), ch=.02))
    for y in (hd-.02, -hd+.02):
        for x in (-.36, 0, .36): b.append(place(tooth(), (x, y, GH-TOP+.055)))
    for s in (1, -1): b.append(place(star(.085, .032, .022, 4, "gold", R2=.065), (0, s*(hd+.055), GA-TOP+.085)))
    return put(b, (0, 0, TOP-.01))
def block_rows(mb, s, hw, hd, h, R):
    z = 0
    for i, k in enumerate((.27, .25, .25, .23)): zb = z+k*h; [block(mb, V((s*(hw-.012), -s*hd+s*GD*a, z)), V((s*(hw-.012), -s*hd+s*GD*b, z)), V((s*(hw-.012), -s*hd+s*GD*b, zb)), V((s*(hw-.012), -s*hd+s*GD*a, zb)), .03, stone_color(M["c"], R), .3, .012, .006, R, True) for a, b in (((0, .6), (.6, 1)) if i % 2 else ((0, .4), (.4, 1)))]; z = zb
at_gate = lambda L: put(put(L, (0, GATE, 0)), C, (0, 0, FRONT-90))
def curtain(s):
    """Half of the curtain, white and blue stripes in deep folds; it hangs from the head of the arch at y .06."""
    mb = MB(); n = 6; I = vault(GO-.005, GA-TOP-.01); s0 = GA-TOP-GO; X = [s*(GO-.005)*(1-i/n) for i in range(n+1)]; top = lambda x: s0+math.sqrt(max(0, (GO-.005)**2-x*x))-.02; Y = lambda i, k: .06+(.030 if i % 2 else -.030)*k
    for i in range(n):
        cc = "royal" if i % 2 == 0 else "f6f3ec"; x0, x1 = X[i], X[i+1]
        for (a, k0), (b, k1) in zip(((1, .3), (.45, .8)), ((.45, .8), (0, 1.1))):
            z = lambda x, q: .035+(top(x)-.035)*q-(.0 if q else 0); p = [V((x0, Y(i, k0), z(x0, a))), V((x1, Y(i+1, k0), z(x1, a))), V((x1, Y(i+1, k1), z(x1, b))), V((x0, Y(i, k1), z(x0, b)))]
            for sg in (1, -1): mb.face([q+V((0, .004*sg, 0)) for q in p], [mul(cc, .92 if i % 2 else 1.05), mul(cc, 1.05 if i % 2 else .85), mul(cc, 1.18 if i % 2 else .95), mul(cc, 1.0 if i % 2 else 1.2)], (0, sg, 0))
    for sg in (1, -1):          # a gold hem
        for i in range(n): mb.face([V((X[i], Y(i, 1.1)+.007*sg, .03)), V((X[i+1], Y(i+1, 1.1)+.007*sg, .03)), V((X[i+1], Y(i+1, 1.1)+.007*sg, .075)), V((X[i], Y(i, 1.1)+.007*sg, .075))], mul("gold", 1.1 if i % 2 else .85), (0, sg, 0))
    return spare(mb.obj())
# ================================================================ drum, drummer, dummy, shields
def drum(r=.27, h=.36, n=16):
    """A big gold kettledrum on a crossed oak stand, its white skin up, royal blue band and cords. Stands on z=0."""
    z = .10; g = lambda p, n: mul(mix(GOLD, "ffe08a", .18), 1.25 if n.z > .4 else .72+.75*max(0, min(1, (p.z-z)/h))); b = [lathe([(r*.30, z), (r*.66, z+h*.13), (r*.92, z+h*.42), (r, z+h*.80), (r, z+h*.96)], color=g, sides=n, bevel=0, kind="metal")]
    b += [lathe([(r*1.02, z+h*.76), (r*1.07, z+h*.78), (r*1.07, z+h*.90), (r*1.02, z+h*.92)], color=lambda p, n: mul("royal", 1.2), sides=n, bevel=0), lathe([(r*1.09, z+h*.90), (r*1.11, z+h*.93), (r*1.09, z+h*1.03), (r*.98, z+h*1.04)], color=lambda p, n: mul(GOLD, 1.5 if n.z > .4 else 1.05), sides=n, bevel=0, kind="metal"), lathe([(r*.98, z+h*1.03), (r*.94, z+h*1.06), (r*.50, z+h*1.07), (0, z+h*1.07)], color=lambda p, n: col("fbf6ea" if p.x**2+p.y**2 > (r*.5)**2 else "e6dcc4"), sides=n, bevel=0)]
    for s in (1, -1): b += [beam((-r*.95, s*r*.55, 0), (r*.95, s*r*.55, z+h*.32), .05, None, OAKD, cuts=0, rings=False, seed=s), beam((r*.95, s*r*.55, 0), (-r*.95, s*r*.55, z+h*.32), .05, None, OAK, cuts=0, rings=False, seed=s+3)]
    return b
def drum_arm(s):
    """An arm with a mallet, man facing +Y, shoulder at the origin."""
    h = V((s*-.02, .235, -.045)); q = h+V((s*-.055, .17, -.02)); return H1.limb((0, 0, 0), (s*.075, .085, -.14), h)+[tube([h-(q-h)*.35, q], [.014, .013], OAKL, 5), ball(.047, q, "f6f1e4", detail=1)]
SHO = lambda s: V((s*.155, 0, .555))
def dummy():
    """The oak dummy: a post, a barrel chest with iron hoops, a round shield on one arm, a wooden sword in the other, an old iron cap. Its foot at the origin, .86 high."""
    b = [lathe([(.10, .13), (.135, .20), (.150, .38), (.125, .52), (.07, .56)], color=lambda p, n: tone(mul(OAKL if n.z < .6 else "e2b67c", 1.0), .10, .7), sides=9, bevel=0), tube([(0, 0, 0), (0, 0, .16)], [.045, .045], OAKD, 6)]
    b += [lathe([(r+.004, z), (r+.012, z+.01), (r+.012, z+.04), (r+.002, z+.05)], color=IRON, sides=9, bevel=0, kind="metal") for z, r in ((.22, .140), (.42, .143))]+[beam((-.25, 0, .46), (.255, 0, .46), .06, None, OAK, cuts=0, rings=True, seed=2)]
    b += [ball(.092, (0, 0, .645), "cf9c62", (1, 1, 1.1), 1), lathe([(.090, .635), (.098, .645), (.096, .685), (.086, .695)], color=lambda p, n: mul("royal", 1.2), sides=9, bevel=0)]
    b += put(round_shield(.14, 10), (-.21, .07, .45), (0, 0, 20)); b += [tube([(.24, 0, .46), (.235, .07, .52), (.20, .17, .74)], [.02, .024, .010], "d9ab70", 5), beam((.165, .07, .53), (.305, .07, .53), .03, None, OAKD, cuts=0, rings=False)]
    return b
def round_shield(r=.16, n=12, rim="iron"):
    """The round shield of the Barracks, facing +Y: a dark iron rim, blue and white quarters, a gold boss. Its middle at the origin."""
    mb, g = MB(), MB(); q = lambda k, i, y: V((r*k*math.cos(2*math.pi*(i+.5)/n), y, r*k*math.sin(2*math.pi*(i+.5)/n)))
    for i in range(n):
        o = q(1, i, 0)+q(1, i+1, 0); up_ = .9+.25*(o.z/r); cc = "royal" if int(4*(i+.5+.5)/n) % 2 == 0 else "f6f3ec"; g.face((q(1, i, -.02), q(1, i+1, -.02), q(1.02, i+1, .012), q(1.02, i, .012)), mul(rim, .9), o); g.face((q(1.02, i, .012), q(1.02, i+1, .012), q(.86, i+1, .030), q(.86, i, .030)), mul(rim, 1.7*up_), (0, 1, 0))
        mb.face((q(.87, i, .028), q(.87, i+1, .028), q(.28, i+1, .052), q(.28, i, .052)), mul(cc, 1.1*up_), (0, 1, 0)); g.face((q(.30, i, .050), q(.30, i+1, .050), V((0, .095, 0))), mul(GOLD, 1.2*up_), o+V((0, .1, 0)))
    mb.face([q(1, i, -.02) for i in range(n)], OAKD, (0, -1, 0)); return [mb.obj(), g.obj("metal")]
def spear(h=1.0, r=.016, s=1.0):
    """A spear standing on z=0."""
    b = [tube([(0, 0, 0), (0, 0, h-.16*s)], [r, r*.9], lambda p, n: mul("c9975c", 1.1 if n.x < 0 else .85), 5)]; mb = MB(); t = V((0, 0, h)); f = V((0, 0, h-.20*s))
    for x in (1, -1):
        for y in (1, -1): w, m = V((x*.045*s, 0, h-.13*s)), V((0, y*.018*s, h-.12*s)); mb.face((f, w, m), mul(STEEL, .85), (x, y, -.3)); mb.face((w, t, m), mul(STEEL, 1.3 if x*y > 0 else .95), (x, y, .3))
    return b+[mb.obj("metal")]
RACK = V((1.2, -1.955, TOP)); SLOT = lambda i: -.40+.20*i          # five places, the last one free
def rack_():
    b = []
    for x in (-.52, .52): b += [beam((x, .05, -.02), (x, .05, .62), .065, None, OAK, (0, 1, 0), 1, False, x), beam((x, -.12, 0), (x, .14, 0), .055, None, OAKD, cuts=0, rings=False), place(cone(.05, .06, (0, 0, 0), OAKL, 4, bevel=0, spin=.5), (x, .05, .62))]
    return b+[beam((-.56, .03, z), (.56, .03, z), .045, .05, OAKD, cuts=1, rings=False, seed=z) for z in (.20, .54)]+[o for i in range(4) for o in armed(i)]
def armed(i, rim="iron"): x = SLOT(i); return put(round_shield(.115, 10, rim), (x, -.055, .36), (24, 0, 180))+put(spear(.98+.03*(i % 2)), (x+.10, .075, 0), (3, 0, 0))
def flag(w=.26, h=.46, c="royal"):
    """A cloth of blue on a pole that stands on z=0, to be seen from both sides (facing +Y and -Y); its foot is cut in a swallow's tail."""
    b = [tube([(0, 0, 0), (0, 0, 1.02)], [.020, .016], OAKL, 5), tube([(-w*.58, .022, .96), (w*.58, .022, .96)], [.013, .013], "gold", 4, "metal"), place(lathe([(.012, 0), (.036, .035), (0, .12)], color="gold", sides=5, bevel=0, kind="metal"), (0, 0, 1.01))]; mb = MB(); X = (-.5, -.17, .17, .5); Y = (0, .030, .008, .036)
    for j in range(3):
        for i in range(3):
            z = lambda i, j: .95-h*j/3-(.075 if j == 3 and i in (0, 3) else 0)+(.02 if j == 3 and i in (1, 2) else 0); p = [V((X[a]*w, .026+Y[a]*(.4+.3*e), z(a, e))) for a, e in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))]
            for s in (1, -1): mb.face([q+V((0, .003*s, 0)) for q in p], mul(c, (1.22 if i == 1 else .98)*(1.05-.06*j)), (0, s, 0))
    for s in (1, -1):
        for i in range(3): a, e = X[i]*w, X[i+1]*w; zz = [.95-h-(.075 if k in (0, 3) else -.02) for k in (i, i+1)]; mb.face([V((a, .026+Y[i]*1.3+.007*s, zz[0])), V((e, .026+Y[i+1]*1.3+.007*s, zz[1])), V((e, .026+Y[i+1]*1.3+.007*s, zz[1]+.045)), V((a, .026+Y[i]*1.3+.007*s, zz[0]+.045))], mul("gold", 1.1), (0, s, 0))
        b.append(place(star(.075, .024, .014, 4, "gold", R2=.055), (0, .045+.022*s, .76)))
    return b+[spare(mb.obj())]
# ================================================================ the tower
def drill_ring():
    inside = lambda x, y: math.hypot(x-C.x, y-C.y) < 1.36 or math.hypot(x-W.x, y-W.y) < .50 or math.hypot(x-E.x, y-E.y) < .52
    foot = pave("ring", hide=inside); b, g = [], []; idle, fire = {}, {}; TI, T = 2.4, 2.2
    # ---- the yard: raked sand, a chalk ring round the dummy, a tongue of sand through the arch
    s = MB(); N = 28; K = ((0, .30, 1.06), (.30, .335, .93), (.335, .52, 1.0), (.52, .555, 1.28), (.555, .70, .97), (.70, RS+.03, .88))
    for r0, r1, k in K:
        for i in range(N): a, e = 360*i/N, 360*(i+1)/N; q = [hx(r1, a), hx(r1, e)]+([hx(r0, e), hx(r0, a)] if r0 else [V()]); s.face([p+UP*(TOP+.012) for p in q], mul("dcbf86" if k < 1.2 else "f3ead2", k*(1+.02*((i*7) % 3-1)) if k < 1.2 else 1), UP)
    t = hx(1, FRONT); u = V((-t.y, t.x, 0)); s.face([t*a+u*d+UP*(TOP+.014) for a, d in ((.66, -.26), (1.05, -.26), (1.05, .26), (.66, .26))], [mul("ecd096", .97), mul("ecd096", .9), mul("ecd096", .9), mul("ecd096", .97)], UP); g.append(s.obj())
    # ---- stands left and right of the arch
    g += cost(stand(-37, 31, 3)+stand(89, 156, 8), "stands")
    # ---- the hall: lit windows and a door to the back, one curved roof
    g += [arc_wall(RH, 196, 288, TOP-.03, .58, 2, 7, 5), arc_wall(.92, 200, 318, TOP, .58, 2, 5, 6, out=False)]
    g += [at_ang(door(.27, .42, seed=3, fan=True), RH+.012, 240, TOP)]+[at_ang(window(.12, .24, seed=a), RH+.022, a, .26) for a in (207, 222, 258, 273)]
    g += cost(arc_roof(.84, 1.19, 1.555, 194, 296, .565, .37), "hall roof"); b += put(cost(g, "ring"), C)
    # ---- the hall's round end on the right hexagon
    A = [round_wall(.55, .54, TOP-.03, .60, 2, 9, 4, skip=lambda p: (p+E-C).length < 1.30, lo=True, **M)]+[at_ang(window(.12, .24, seed=a), .575, a, .27) for a in (262, 338)]+[tiled_roof(.66, .59, .58, 0, 4, .19, 1.2, seed=5, ridges=False, band=False), place(finial(0, .55), (0, 0, 1.17))]; b += put(cost(A, "round end"), E)
    # ---- the drum tower on the left one, and the platform the drummer stands on
    A = [round_wall(.53, .485, TOP-.03, 1.40, 5, 7, 9, flare=.03, lo=True, **M), hoop(.49, 1.31, .05, 16, 0, "iron")]+[at_ang(window(.13, .28, seed=a), r_, a, z) for a, z, r_ in ((285, .74, .53), (205, .74, .53), (60, .86, .525))]+[tiled_roof(.59, 1.42, .84, 0, 5, .19, 1.2, seed=7, ridges=False), place(finial(0, .95), (0, 0, 2.24))]; b += put(cost(A, "tower"), W)
    A = [round_wall(.44, .42, TOP, .70, 2, 7, 6, lo=True, skip=lambda p: p.x < -.25, **M), ring_stones(.42, .67, .115, 13, .075, "f7f2e8", 3), lathe([(.45, .74), (.45, DK)], color="8f6238", sides=16, bevel=0)]
    m = MB()
    for i in range(6): x0, x1 = -.45+.15*i, -.45+.15*(i+1); h = lambda x: math.sqrt(max(.0, .445**2-min(.44, abs(x))**2)); cc = tone(OAKL, .12, .7); m.face([V((x0+.004, -h(x0), DK+.003)), V((x1-.004, -h(x1), DK+.003)), V((x1-.004, h(x1), DK+.003)), V((x0+.004, h(x0), DK+.003))], [cc, mul(cc, 1.1), mul(cc, 1.1), cc], UP)
    b += put(cost(A+[m.obj()], "platform"), PF)
    # ---- the arch, the rack of arms
    b += at_gate(cost(gate(), "gate")); b += put(cost(rack_(), "rack"), RACK)
    base = unseen(strip_down(join(b, "Base"), -.8))
    for s_, n in ((1, "CurtainR"), (-1, "CurtainL")):
        j = C+hx(1, FRONT)*(GATE+.06)+V((-hx(1, FRONT).y, hx(1, FRONT).x, 0))*-s_*GO; o = part(at_gate(put([curtain(s_)], (0, 0, TOP-.01))), n, j, base)
        fire[o] = {"rot": [(q, (0, 0, s_*v)) for q, v in ((0, 0), (.40, -6), (.56, 78), (.70, 104), (.84, 86), (1.0, 100), (1.16, 90), (1.32, 98), (1.50, 92), (1.74, 26), (1.88, -12), (2.02, 5), (2.2, 0))], "scale": [(q, (v, v, 1)) for q, v in ((0, 1), (.42, 1), (.62, .66), (1.5, .68), (1.78, .95), (1.9, 1), (2.2, 1))]}
        idle[o] = {"rot": [(TI*k/12, (0, 0, s_*(3+3.5*math.sin(2*math.pi*k/12+s_)))) for k in range(13)]}
    empty("Muzzle", C+hx(1.0, FRONT, TOP), base)
    d = part(put(dummy(), DUM, (0, 0, 160)), "Dummy", DUM, base); fire[d] = {"rot": [(q, (r_, 0, v)) for q, v, r_ in ((0, 0, 0), (.64, 0, 0), (.72, -30, 4), (.84, -105, 5), (.98, -190, 4), (1.14, -268, 3), (1.32, -325, 2), (1.52, -358, 1), (1.70, -367, 0), (1.90, -360, 0), (2.2, -360, 0))]}
    # ---- drum and drummer: single beats, then both sticks at .60 when the curtain opens; the sticks stop on the skin however far he leans
    dr = part(put(drum(), DRUM), "Drum", DRUM, base); H = H1.man(4); mn = part(put(H, MAN, (0, 0, -90)), "Drummer", MAN+UP*.20, base); arms = {}
    for s_, n in ((1, "ArmR"), (-1, "ArmL")): p = MAN+V((0, -s_*.155, .555)); arms[s_] = part(put(drum_arm(s_), p, (0, 0, -90)), n, p, mn)
    HIT = {1: (.12, .36, .60, .96, 1.32), -1: (.24, .48, .60, 1.14, 1.50)}
    for s_, L in HIT.items():
        ks = [(0, -16)]; last = 0
        for h in L: ks += [(max(last+.034, h-.10), -92 if h == .60 else -70), (h, -15 if h == .60 else -11), (h+.034, -26)]; last = h+.034
        ks += [(1.75, -30), (2.2, -16)]; fire[arms[s_]] = {"rot": [(q, (0, v, 0)) for q, v in ks]}; idle[arms[s_]] = {"rot": [(TI*k/12, (0, -16+5*math.sin(2*math.pi*k/12+(0 if s_ > 0 else 1.2)), 0)) for k in range(13)]}
    allh = sorted(set(HIT[1]+HIT[-1])); q = [(0, 1)]
    for h in allh: q += [(h, 1.0), (h+.034, .93 if h != .60 else .86), (h+.10, 1.0)]
    fire[dr] = {"scale": [(a, (2-v, 2-v, v)) for a, v in q]+[(2.2, 1)]}
    fire[mn] = {"rot": [(0, (0, 0, 0)), (.12, (3, 4, 0)), (.24, (-3, 4, 0)), (.36, (3, 5, 0)), (.50, (0, -9, 0)), (.60, (0, 9, 0)), (.76, (0, 3, 0)), (.96, (3, 5, 0)), (1.14, (-3, 5, 0)), (1.32, (3, 5, 0)), (1.50, (-3, 5, 0)), (1.8, (0, 0, 0)), (2.2, (0, 0, 0))]}
    idle[mn] = {"rot": [(TI*k/12, (0, 1.5*math.sin(2*math.pi*k/12), 2*math.sin(2*math.pi*k/12+1))) for k in range(13)]}
    # ---- level 2: banners of blue cloth on poles round the stands. Level 3: a golden crown on the arch, a second drum tower on the hall
    L = [o for a in (94, 122, 150, -31, -3, 25) for o in put(put(flag(), (0, RT-.03, TOP+.52)), C, (0, 0, a-90))]; lv = unseen(part(L, "Lv2", (0, 0, 0), base), [base])
    q = [cbox((GW+.15, GD+.15, .07), (0, 0, GH+.045), lambda p, n: mix(M["c"], "snow", .2) if n.z > .9 else mul(GOLD, 1.1 if n.z > .1 else .85), ch=.016)]
    for a, w_, d_ in ((0, GW+.13, GD/2+.065), (180, GW+.13, GD/2+.065), (90, GD+.13, GW/2+.065), (270, GD+.13, GW/2+.065)): q.append(place(place(crest(w_, .07, .21, 5 if a % 180 == 0 else 3, d=.035), (0, d_, GH+.10)), rot=(0, 0, a)))
    q = at_gate(q); Z = 1.42
    A = [round_wall(.36, .34, .74, Z, 3, 6, 11, lo=True, **M), hoop(.342, Z-.10, .06, 14, 0, "gold"), tiled_roof(.47, Z, .62, 0, 3, .19, 1.2, seed=9, ridges=False), place(finial(0, .85), (0, 0, Z+.61))]+[at_ang(window(.11, .24, a, "gold"), .365, a, 1.0) for a in (245, 330, 60)]; q += put(A, E)
    l3 = unseen(part(q, "Lv3", (0, 0, 0), lv), [base]); pn, k_ = pennant(W+UP*2.52, .46, .17, 3, base, ang=20); idle.update(k_)
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); shade_big(reach=.7, ao=.46)
    n = lambda o: (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(n(c_) for c_ in o.children)
    print("NOTE drill_ring", tris(), "triangles; Foot", n(foot), "Lv2", n(lv)-n(l3), "Lv3", n(l3), "Muzzle (Blender)", tuple(round(x, 3) for x in C+hx(1.0, FRONT, TOP))); export("towers", "drill_ring")
# ================================================================ the upgrades (built by trim_a.py, which calls this)
def drill_trim(T):
    m = {}; Z3 = TOP+.42          # the top step of the stands
    m["A1"] = put(armed(4, "gold"), RACK)
    # B1: a second drum, half as large again, on the left stand
    p = C+hx(1.13, 137); b = [cbox((.50, .56, .20), color="f7f2e8", ch=.025)]+put(drum(.355, .46, 18), (0, 0, .19)); m["B1"] = put(b, p+UP*(TOP+.10), (0, 0, 47))
    # A2: tall blue shields along the top step, their faces to the yard
    b = []
    for a in (90.5, 101.5, 112.5, -31, -20, -9, 2, 13, 24): b += put(put(tower_shield(), (0, 1.335, Z3), (-7, 0, 0)), C, (0, 0, a-90))
    m["A2"] = b
    # B2: long spears in a rack before the drum tower
    b = [beam((x, .02, -.02), (x, .10, .86), .06, None, OAK, (0, 1, 0), 1, False, x) for x in (-.36, .36)]+[beam((-.42, y, z), (.42, y, z), .05, .055, OAKD, cuts=1, rings=False, seed=z) for y, z in ((.0, .24), (.06, .76))]
    for i in range(6): b += put(spear(1.62+.05*(i % 2), .020, 1.75), (-.28+.112*i, -.045, 0), (-4, 0, 0))+[place(cone(.034, .09, (0, 0, 0), "royal", 5, bevel=0), (-.28+.112*i, .045, 1.20))]
    m["B2"] = put(b, V((-1.80, -.375, TOP)))
    # A3: a great horn on the arch, its mouth to the front. B3: a small white tent in the yard
    P = [(0, .52, .30), (0, .34, .20), (0, .12, .14), (0, -.12, .17), (0, -.32, .30), (0, -.42, .48)]; r = [.175, .125, .098, .075, .050, .030]; IV = lambda p, n: mul("f0e4c8", 1.12 if n.z > .3 else .95 if n.z > -.3 else .7)
    b = [tube(P, r, IV, 10), tube([V(P[0])-V((0, .05, .03)), V(P[0])+V((0, .015, .010))], [.180, .205], "gold", 10, "metal"), tube([V(P[0])+V((0, .012, .008)), V(P[0])+V((0, .017, .011))], [.172, .165], "3a2517", 10)]
    for i, j, f in ((1, 2, .5), (3, 4, .25)): c = V(P[i]).lerp(V(P[j]), f); d = (V(P[j])-V(P[i])).normalized(); k = r[i]+(r[j]-r[i])*f; b.append(tube([c-d*.035, c+d*.035], [k+.016, k+.014], "gold", 10, "metal"))
    b += [tube([V(P[5])-V((0, -.02, .03)), V(P[5])+V((0, -.025, .06))], [.034, .042], "gold", 7, "metal")]
    for y, z in ((.20, .06), (-.18, .10)): b += [beam((s*.17, y, -.02), (s*.05, y, z+.06), .055, None, OAKD, (0, 1, 0), 0, False) for s in (-1, 1)]
    b += [place(o, (.0, .02, .12)) for o in [U.sheet(lambda u, v: (.075*math.sin((u-.5)*3)-.0, (u-.5)*.26, -.02-.30*v), 1, 1, .012, "royal")]][:0]; m["A3"] = at_gate(put(b, (0, 0, GH+.065)))
    m["B3"] = put(tent(), C+hx(.575, 160, TOP+.012), (0, 0, 52)); return m
def tower_shield(w=.23, h=.47):
    """A tall blue shield standing on z=0, facing -Y (to the yard)."""
    O = [(-.5, 0), (.5, 0), (.5, .84), (.28, .95), (0, 1), (-.28, .95), (-.5, .84)]; O = [(x*w, (z-.5)*h) for x, z in O]; b = [U.stack(O, [(1, -.012), (1, .010), (.88, .020), (.86, .012), (.10, .034)], [OAKD, "gold", "gold", "royal", "royal", mul("royal", 1.2)], bend=1.8), place(star(.085, .028, .018, 4, "gold", R2=.060), (0, .036, .02))]
    return put(b, (0, 0, h/2), (0, 0, 180))
def tent(w=.37, l=.38, h=.44):
    """A small white tent, its ridge along Y, open to -Y, a blue cloth over it."""
    mb = MB(); y0, y1 = -l/2, l/2; e = .035; Q = lambda s, t, y: V((s*(w/2*(1-t)+.02*math.sin(math.pi*t)*-1), y, h*t))
    for s in (1, -1):
        for a, d, c in ((y0, y0+l*.36, "faf7f0"), (y0+l*.36, y0+l*.64, "royal"), (y0+l*.64, y1, "faf7f0")):
            for t0, t1 in ((0, .5), (.5, 1)):
                p = [Q(s, t0, a), Q(s, t0, d), Q(s, t1, d), Q(s, t1, a)]; n = V((s*h, 0, w/2)); mb.face(p, [mul(c, .90), mul(c, .90), mul(c, 1.08), mul(c, 1.08)] if t0 else [mul(c, .84), mul(c, .84), mul(c, .92), mul(c, .92)], n); mb.face([q-n*.03 for q in p], mul(c, .6), -n)
    mb.face([Q(1, 0, y1-.01), Q(1, .5, y1-.01), Q(1, 1, y1-.01), Q(-1, .5, y1-.01), Q(-1, 0, y1-.01)], mul("faf7f0", .85), (0, 1, 0)); mb.face([Q(1, 0, y0+.05), Q(1, 1, y0+.05), Q(-1, 0, y0+.05)], "4a3a30", (0, -1, 0))
    for s in (1, -1): mb.face([Q(s, 0, y0+.005), Q(s, 1, y0+.005), V((s*w*.17, y0-.03, 0))], mul("faf7f0", 1.0), (0, -1, 0))          # the flaps, drawn aside
    b = [mb.obj()]+[tube([(0, y, 0), (0, y, h+.07)], [.014, .012], OAKL, 5) for y in (y0-.012, y1+.004)]+[ball(.024, (0, y0-.012, h+.08), "gold", detail=1, kind="metal")]
    f = MB()
    for s in (1, -1): f.face([V((0, y1+.004+s*.003, h+.07)), V((0, y1+.004+s*.003, h-.02)), V((.16, y1+.004+s*.003, h+.02))], "royal", (0, s, 0))
    return b
# ================================================================ the soldier
def soldier():
    """He comes running out of the arch: closed helmet with a blue comb, blue coat over white, round shield, short spear. As tall as the orc, faces +Y. Few parts and one material each: twenty of them may run at once."""
    reset(); S = .95; B, WH = "royal", "f4f1ea"; ST = lambda p, n: mul(STEEL, 1.22 if n.z > .4 else 1.0 if n.z > -.2 else .7)
    body = [U.loft([(.27, .150, .125), (.36, .130, .108), (.45, .118, .096), (.56, .150, .120), (.66, .160, .118), (.715, .10, .085)], None, 8, pal=[WH, B, B, B, B], sq=2.2), U.loft([(.262, .158, .133), (.292, .154, .129)], "gold", 8, sq=2.2), U.loft([(.425, .128, .106), (.470, .130, .108)], "leather_dark", 8), U.bx((.05, .02, .045), (0, .108, .425), "gold", bevel=0)]
    body += [U.bx((.15, .018, .17), (0, .113, .50), WH, (-6, 0, 0), 0, (1.15, 1)), place(star(.058, .02, .012, 4, "gold", kind="vc", R2=.045), (0, .132, .60), (-6, 0, 0)), U.bx((.20, .020, .30), (0, -.118, .36), B, (7, 0, 0), 0, (.9, 1))]          # a white field with a gold star before, a blue mantle behind
    head = [U.loft([(.695, .086, .086), (.735, .096, .100), (.83, .100, .106), (.895, .078, .082), (.935, .02, .022)], ST, 8, "metal"), U.bx((.15, .02, .020), (0, .098, .815), "16171d", bevel=0, kind="metal"), U.bx((.022, .018, .15), (0, .104, .725), GOLD, bevel=0, kind="metal"), U.loft([(.857, .100, .104), (.880, .094, .098)], GOLD, 8, "metal")]
    comb = [(.075, .90), (.07, .965), (.0, 1.02), (-.09, 1.00), (-.15, .90), (-.155, .77), (-.115, .80), (-.10, .885), (0, .93)]; head.append(place(cprism([(y, z) for y, z in comb], .034, color=lambda p, n: mul(B, 1.5 if n.z > .3 else 1.15), kind="metal"), rot=(0, 0, 90)))
    armR = [U.dome(.082, .085, STEEL, 7, "gold", th=.018, kind="vc"), tube([(0, 0, 0), (.035, -.055, -.115), (.02, .085, -.185)], [.055, .050, .040], B, 6), ball(.046, (.02, .095, -.187), "leather", detail=0)]; armR = U.grp(armR, (.180, 0, .665))
    sp = put(spear(.98, .017, 1.25), (0, 0, -.40)); armR += [place(place(o, rot=(-68, 0, 0)), (.200, .095, .478)) for o in sp]
    for o in armR:
        for i in range(len(o.data.materials)): o.data.materials[i] = mat("vc")
    armL = [U.dome(.082, .085, STEEL, 7, "gold", th=.018, kind="metal"), tube([(0, 0, 0), (-.045, .02, -.10), (.01, .13, -.13)], [.055, .050, .042], B, 6, "metal")]; armL = U.grp(armL, (-.180, 0, .665))+put(round_shield(.215, 12), (-.150, .185, .545), (4, 0, 14))
    for o in armL:
        for i in range(len(o.data.materials)): o.data.materials[i] = mat("metal")
    th = lambda s: [tube([(s*.072, 0, .39), (s*.076, .008, .215)], [.072, .056], "e8e3d8", 6)]; sh = lambda s: [tube([(s*.076, .008, .235), (s*.076, -.002, .07)], [.056, .046], lambda p, n: mul("8f9aa8", 1.15 if n.z > .1 or n.y > .3 else .8), 6), U.bx((.092, .18, .075), (s*.078, .030, 0), "4a3322", bevel=0, taper=(.8, .72), shift=(0, -.02))]
    r = U.Rig(S, {"Body": (join(body, "Body"), None, (0, 0, .42)), "Head": (join(head, "Head"), "Body", (0, 0, .71)), "ArmR": (join(armR, "ArmR"), "Body", (.180, 0, .665)), "ArmL": (join(armL, "ArmL"), "Body", (-.180, 0, .665)),
        "ThighR": (join(th(1), "ThighR"), "Body", (.072, 0, .385)), "ShinR": (join(sh(1), "ShinR"), "ThighR", (.076, .008, .22)), "ThighL": (join(th(-1), "ThighL"), "Body", (-.072, 0, .385)), "ShinL": (join(sh(-1), "ShinL"), "ThighL", (-.076, .008, .22))})
    r.piv["ankR"], r.piv["ankL"] = V((.076, 0, .055)), V((-.076, 0, .055)); K, w = U.K, 2*math.pi; TW, D, s = .60, .56, .52
    def foot_(q): x, y, z, _ = U.step(q, s, D, .085); return (x, y, max(0, z), 0)
    def walk(t):
        p = t/TW; c, n = math.cos(w*p), math.sin(w*p)
        return {"Body": {"loc": (.012*n, 0, -.040-.016*math.cos(2*w*(p-.06))), "rot": (-9, 2.5*n, -6*c)}, "Head": {"rot": (6, 0, 5*c)}, "ArmR": {"rot": (6-11*c, 0, 0)}, "ArmL": {"rot": (6+5*c, 0, -4)}, "feet": {"R": foot_(p), "L": foot_(p+.5)}}
    def idle(t):
        n, q = math.sin(w*t/2.4), math.sin(w*t/2.4-.8); return {"Body": {"loc": (0, 0, -.022+.005*n), "rot": (-2+.8*n, 0, -8)}, "Head": {"rot": (1, 0, 8+6*q)}, "ArmR": {"rot": (30+1.5*q, 0, 0)}, "ArmL": {"rot": (-4+2*q, 0, 0)}, "feet": {"R": (.025, -.08, 0, 0), "L": (-.025, .07, 0, 0)}}
    def hit(t):          # he draws back behind his shield, steps in and thrusts: contact at .30
        return {"Body": {"loc": K(t, (0, (0, 0, -.022)), (.17, (0, -.07, -.05)), (.30, (0, .17, -.075), "i"), (.40, (0, .17, -.07)), (.7, (0, 0, -.022))), "rot": K(t, (0, (-2, 0, -8)), (.17, (4, 0, -34)), (.30, (-17, 0, 26), "i"), (.40, (-16, 0, 24)), (.7, (-2, 0, -8)))}, "Head": {"rot": K(t, (0, (1, 0, 8)), (.17, (-3, 0, 30)), (.30, (13, 0, -22), "i"), (.7, (1, 0, 8)))},
            "ArmR": {"rot": K(t, (0, (30, 0, 0)), (.17, (-8, 0, 30)), (.30, (13, 0, -24), "i"), (.40, (13, 0, -22)), (.7, (30, 0, 0))), "loc": K(t, (0, (0, 0, 0)), (.17, (0, -.08, .02)), (.30, (0, .14, .02), "i"), (.40, (0, .13, .02)), (.7, (0, 0, 0)))}, "ArmL": {"rot": K(t, (0, (-4, 0, 0)), (.17, (8, 0, 10)), (.30, (-10, 0, 40), "i"), (.7, (-4, 0, 0)))},
            "feet": {"R": (.025, -.08, 0, 0), "L": K(t, (0, (-.025, .07, 0, 0)), (.18, (-.025, .10, .06, 0)), (.29, (-.025, .25, 0, 0), "i"), (.46, (-.025, .25, 0, 0)), (.58, (-.025, .14, .03, 0)), (.7, (-.025, .07, 0, 0)))}}
    def die(t):          # a blow on the shield throws him on his back, and he stays there
        return {"Body": {"loc": K(t, (0, (0, 0, -.022)), (.14, (0, -.06, -.01), "o"), (.50, (0, -.24, -.275), "i"), (.60, (0, -.26, -.24), "o"), (.70, (0, -.26, -.285), "i"), (.8, (0, -.26, -.285))), "rot": K(t, (0, (-2, 0, -8)), (.14, (16, 0, -14), "o"), (.50, (86, 0, -18), "i"), (.60, (80, 0, -18), "o"), (.70, (88, 0, -18), "i"), (.8, (88, 0, -18)))}, "Head": {"rot": K(t, (0, (1, 0, 8)), (.14, (-22, 0, 10), "o"), (.50, (-4, 0, 16)), (.70, (-2, 0, 30)), (.8, (-2, 0, 30)))},
            "ArmR": {"rot": K(t, (0, (30, 0, 0)), (.2, (70, 0, -20), "o"), (.52, (34, 20, -70), "i"), (.8, (30, 20, -74)))}, "ArmL": {"rot": K(t, (0, (-4, 0, 0)), (.14, (40, 0, 20), "o"), (.52, (6, 0, 34), "i"), (.8, (2, 0, 34)))},
            "settle": (["Body", "Head"], {"ArmR": [], "ArmL": []}), "feet": {"R": K(t, (0, (.025, -.08, 0, 0)), (.30, (.03, .10, .10, 0)), (.55, (.05, .10, .02, 0), "i"), (.8, (.05, .12, 0, 0))), "L": K(t, (0, (-.025, .07, 0, 0)), (.26, (-.03, .16, .06, 0)), (.55, (-.09, .02, .06, 0), "i"), (.8, (-.10, .02, .0, 0)))}}
    r.bake("walk", TW, walk); r.bake("idle", 2.4, idle); r.bake("hit", .7, hit); r.bake("die", .8, die); print("NOTE soldier", tris(), "triangles, walk speed %.2f" % (D*S/TW))
    bpy.context.view_layer.update(); shade_all(ao=.5, reach=.45, angle=44, ground=True); export("towers", "drill_soldier")
    if "--film" in sys.argv: U.sheet_render("soldier_film", [(c, T_*i/n, y, p, 1) for c, T_, n in (("walk", TW, 8), ("hit", .7, 7), ("die", .8, 7), ("idle", 2.4, 8)) for y, p in ((90, 4), (30, 40)) for i in range(8)], 8, 1.0, 1.35, 200)
if __name__ == "__main__":
    RND.seed(7)
    if any(a == "--only=soldier" for a in sys.argv): soldier()
    else: reset(); drill_ring()
