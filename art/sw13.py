"""The three great shared works of tier 4: oak, rope, fieldstone, cream cloth, a little bronze; nobody's.
    python art/build.py sw13.py --only=council_ring,great_turntable,great_portcullis
    python art/build.py trim_a.py --only=council_ring --check     its six upgrade parts (TRIMS below)
Council Ring: curved stone benches on six hexagons round an open middle (that one stays free, a small tower may stand there), one of each people sits there; Banner1 to Banner6 rise behind them.
Great Turntable: a round plank floor over seven hexagons, its top .35 over the ground. All that turns hangs on "Disc", the guide rollers stand still on the paving.
Great Portcullis: two gate towers on three hexagons each, an arch over the two of the road between them. "Gate" is modelled down; the rules lift it by 2.4, then it hangs in the hoist frame over the arch."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sw12 import *
import sw11, shapes, engines_parts as EP
from sw11 import OAK, OAKD, OAKL, SAND, OCHRE, CREAM, BRONZE, FIELD, IRONL, hx, lit, put, part, rod, finish_, neutral_foot, fellow
from footing import TOP, clip_to
S3 = 3**.5
def poly(P, z0, z1, c, side=.8):
    """A flat slab: outline [(x, y)] counter-clockwise, its top at z1."""
    mb = MB(); n = len(P); m = V((sum(p[0] for p in P)/n, sum(p[1] for p in P)/n, 0)); mb.face([(*p, z1) for p in P], mul(c, 1.10), UP)
    for i in range(n): a, b = P[i], P[(i+1) % n]; o = V((b[1]-a[1], a[0]-b[0], 0)); mb.face(((*a, z0), (*b, z0), (*b, z1), (*a, z1)), mul(c, side), o)
    return mb.obj()
def arc(r0, r1, a0, a1, z0, z1, c, n=4, kind="vc"):
    """A piece of a ring, like a curved step: top light, sides darker, both ends closed."""
    mb = MB(); A = [a0+(a1-a0)*i/n for i in range(n+1)]
    for a, b in zip(A, A[1:]):
        m = hx(1, (a+b)/2); mb.face((hx(r0, a, z1), hx(r1, a, z1), hx(r1, b, z1), hx(r0, b, z1)), mul(c, 1.12), UP); mb.face((hx(r1, a, z0), hx(r1, b, z0), hx(r1, b, z1), hx(r1, a, z1)), mul(c, .84), m); mb.face((hx(r0, a, z0), hx(r0, b, z0), hx(r0, b, z1), hx(r0, a, z1)), mul(c, .90), -m)
    for a, s in ((a0, -1), (a1, 1)): mb.face((hx(r0, a, z0), hx(r1, a, z0), hx(r1, a, z1), hx(r0, a, z1)), mul(c, .80), hx(1, a+90)*s)
    return mb.obj(kind)
# ================================================================ Council Ring
SEATS = ((90, 25), (30, 24), (150, 24), (330, 22), (210, 22))          # middle of each bench and half its length in degrees; the sixth, to the south, is two short ones with the way in between
STONES = ("c4bba8", "cfc7b6", "b9b0a0", "c9bfa9")
def bench(a0, a1, i, high=True):
    c = STONES[i % 4]; b = [arc(1.58, 1.98, a0+1.5, a1-1.5, TOP-.03, TOP+.24, mul(c, .92)), arc(1.53, 2.00, a0, a1, TOP+.24, TOP+.33, c)]
    if high: n = 3 if a1-a0 > 30 else 1; b += [arc(2.00, 2.16, a0+(a1-a0)*k/n+.4, a0+(a1-a0)*(k+1)/n-.4, TOP-.03, TOP+.70+.05*((k+i) % 2), mul(STONES[(i+k+1) % 4], .98), 2) for k in range(n)]
    return b
def elder(kind):
    """One of the council, sitting, facing +Y, the seat at z=0; origin = the hip. Returns (body, right arm with cup, shoulder)."""
    shirt, hood, s = dict(human=("3f66b8", "e8dcc0", 1.0), mage=("5d8fe0", "2c4fa0", 1.05), dwarf=("a8392c", "8a4a28", .88), bear=("8a5530", "8a5530", 1.22), raven=("4a3a66", "2b2438", 1.0), free=("7fa048", "5f7d3e", .98))[kind]
    b = [lathe([(.185, 0), (.185, .10), (.150, .30), (.085, .40)], color=lambda p, n: mul(shirt, 1.0 if p.z > .1 else .8), sides=9, bevel=0), cbox((.26, .24, .11), (0, .15, -.01), mul(shirt, .78), ch=.02)]+[cbox((.10, .10, .26), (x*.075, .24, -.24), "5a4030", ch=0) for x in (-1, 1)]
    if kind == "human": b += [ball(.105, (0, .01, .50), "skin", detail=1), lathe([(.118, .50), (.112, .58), (.06, .635), (0, .64)], (0, -.015, 0), "7a4a26", 8, bevel=0)]
    if kind == "mage": b += [ball(.100, (0, .02, .49), "skin", detail=1), lathe([(.20, .54), (.125, .56), (.075, .76), (0, .95)], (0, -.01, 0), lit(hood), 9, bevel=0), lathe([(.03, .16), (.085, .40), (.02, .46)], (0, .09, 0), "f3f0e8", 6, bevel=0)]
    if kind == "dwarf": b += [ball(.112, (0, .01, .48), "skin", detail=1), lathe([(.02, .10), (.13, .32), (.12, .46), (.02, .48)], (0, .075, 0), "c8642a", 7, bevel=0), lathe([(.135, .52), (.125, .60), (.05, .665), (0, .67)], color=IRONL, sides=8, bevel=0, kind="metal")]
    if kind == "bear": b += [ball(.135, (0, .01, .50), hood, detail=1), ball(.062, (0, .12, .47), "c79a6a", detail=1), ball(.022, (0, .175, .485), "2a1c14", detail=0)]+[ball(.045, (x*.10, -.01, .615), mul(hood, .8), detail=1) for x in (-1, 1)]+[lathe([(.190, .06), (.195, .12), (.180, .14)], color=OCHRE, sides=9, bevel=0)]
    if kind == "raven": b += [ball(.105, (0, .0, .50), "2b2638", detail=1), aim(cone(.045, .20, color="d9a441", sides=5, bevel=0), (0, .08, .49), (0, 1, -.22)), lathe([(.145, .555), (.09, .575), (.085, .72), (0, .725)], (0, -.01, 0), "4a3a66", 8, bevel=0)]
    if kind == "free": b += [ball(.100, (0, .01, .49), "skin", detail=1), lathe([(.135, .40), (.125, .52), (.10, .60), (0, .66)], (0, -.03, 0), lit(hood), 8, bevel=0)]
    S, H = V((.15, .02, .31)), V((.16, .28, .24)); skin = "8a5530" if kind == "bear" else "2b2638" if kind == "raven" else "skin"
    arm = [tube([S, V((.20, .15, .22)), H], [.052, .046, .040], lit(shirt, 1.05, .85), 6), ball(.045, H, skin, detail=1), place(lathe([(.030, 0), (.048, .10), (.038, .10), (0, .06)], color=BRONZE, sides=7, bevel=0, kind="metal"), H+V((0, .02, .01)))]
    b += [tube([V((-.15, .02, .31)), V((-.20, .13, .20)), V((-.10, .25, .12))], [.052, .046, .040], lit(shirt, 1.05, .85), 6), ball(.045, (-.10, .25, .12), skin, detail=1)]
    for o in b+arm: place(o, scale=s)
    return b, arm, S*s
PEOPLES = ("f4f0e4", "4f8ff0", "d9482f", "9a6236", "5a4a86", "7fb04a")          # humans, mages, dwarves, bears, ravens, free folk: the colors of council_ring.gd (seen on the card; in the game the rules dye them)
def council_ring():
    shapes.CELLS["council_half"] = [(0, 0), (1, 0), (-1, 1)]; b = []; idle, fire = {}, {}; T, TI = 1.8, 3.2          # (paving knows no holes: the ring is laid in two halves, the kerb between them is the threshold to east and west)
    hide = lambda x, y: False; f1 = neutral_foot("council_half", False, hide); my = shapes.centres("council_ring")[0][1]-shapes.centres("council_half")[0][1]; f2 = copy(f1, rot=(0, 0, 180)); place(f1, (0, my, 0)); place(f2, (0, -my, 0)); foot = join([f1, f2], "Foot")
    for i, (a, h) in enumerate(SEATS): b += bench(a-h, a+h, i)
    b += bench(270-26, 270-13, 5, False)+bench(270+13, 270+26, 6, False)          # low ones to the south, so that one sees into the ring
    for a, h in ((60, .52), (120, .58), (0, .50), (180, .50)): b.append(place(hewn(.24, .22, h, (0, 0, 0), STONES[int(a/60) % 4], (0, 0, 0), .07, .82, .02, int(a)+3), hx(2.08, a, TOP-.03), (0, 0, a)))          # standing stones between the benches
    base = strip_down(join(b, "Base"), -.8)
    for k, (kind, a) in enumerate((("mage", 104), ("human", 78), ("dwarf", 26), ("bear", 151), ("raven", 334), ("free", 207))):
        body, arm, S = elder(kind); at = hx(1.80, a, TOP+.33); m = Matrix.Rotation(math.radians(a+90), 4, "Z")          # they look to the middle
        for o in body+arm: o.data.transform(Matrix.Translation(at) @ m)
        B = part(body, "Elder%d" % (k+1), at, base); A = part(arm, "Cup%d" % (k+1), at+m.to_3x3() @ S, B); ax = m.to_3x3() @ V((1, 0, 0)); t0 = .10+.05*k; turn = lambda d: Matrix.Rotation(math.radians(d), 3, ax)
        fire[B] = {"loc": [(0, (0, 0, 0)), (t0, (0, 0, -.02)), (t0+.28, (0, 0, .20)), (1.15, (0, 0, .20)), (1.45, (0, 0, -.02)), (1.6, (0, 0, 0)), (T, (0, 0, 0))]}
        fire[A] = {"rot": list(zip([0, t0+.1, .62, .80, 1.15, 1.5, T], eulers([turn(d) for d in (0, -8, 84, 96, 88, 0, 0)])))}
        idle[B] = {"rot": list(zip([TI*j/8 for j in range(9)], eulers([Matrix.Rotation(math.radians(5*math.sin(2*math.pi*j/8+k*1.7)), 3, "Z") for j in range(9)])))}
    # ---- six banners behind the benches. The rules show as many as there are peoples, dye the Cloth and turn it to the player
    for i, a in enumerate((90, 30, 150, 330, 210, 270)):
        p = hx(2.36, a, TOP-.04); o = part([rod(p, p+UP*2.35, .036, OAKL, 6, .028), ball(.055, p+UP*2.38, BRONZE, detail=1, kind="metal"), rod(p+UP*2.20-V((.10, 0, 0)), p+UP*2.20+V((.74, 0, 0)), .022, OAKD, 5), lathe([(.13, 0), (.10, .10), (.045, .14)], p, FIELD, 7, bevel=0)], "Banner%d" % (i+1), p, base); mb = MB(); X = [.04+.62*j/5 for j in range(6)]; W = lambda j, z: p+V((X[j], -.03+.030*math.sin(j*2.1+i)*(1+z), 2.18-z*1.12))
        for j in range(5):
            tail = lambda q: 1.0-.16*abs(q-2.5)/2.5
            for z0, z1 in ((0, .5), (.5, 1)):
                P = (W(j, z0*tail(j)), W(j+1, z0*tail(j+1)), W(j+1, z1*tail(j+1)), W(j, z1*tail(j))); c = mul(PEOPLES[i], (.92, 1.0, .84, 1.0, .90)[j]); mb.face(P, c, (0, -1, 0)); mb.face([q+V((0, .006, 0)) for q in P], mul(c, .75), (0, 1, 0))
        c_ = spare(mb.obj()); c_.name = "Cloth%d" % (i+1); pivot(c_, p); parent(c_, o)
    pn, k_ = flag(hx(2.30, 120, 1.62), .46, .18, base, ang=10); idle.update(k_); join_pole = part([rod(hx(2.30, 120, TOP-.05), hx(2.30, 120, 1.72), .026, OAKL, 6, .02), ball(.042, hx(2.30, 120, 1.74), BRONZE, detail=1, kind="metal")], "Pole", hx(2.30, 120, TOP), base)
    # ---- level 2: bronze along the backs, fleeces on the seats. Level 3: a carved lintel on each pair of standing stones to the north, lanterns on them
    L = [arc(1.99, 2.17, a-h+2, a+h-2, TOP+.755, TOP+.79, BRONZE, 5) for a, h in SEATS]
    for a, c in ((90, CREAM), (40, SAND), (17, "a87850"), (162, SAND), (140, CREAM), (344, "a87850"), (222, CREAM), (197, SAND)): L.append(arc(1.50, 1.96, a-6, a+6, TOP+.30, TOP+.355, c, 2))
    lv = part(L, "Lv2", (0, 0, 0), base); L = []
    for a in (0, 60, 120, 180): p = hx(2.08, a); L += [place(cbox((.30, .28, .10), color=OAKL, ch=.02), p+UP*(TOP+.50), (0, 0, a)), rod(p+UP*(TOP+.5), p+UP*(TOP+.98), .035, OAK, 6), lathe([(.10, .98), (.12, 1.02), (.06, 1.14), (0, 1.18)], p+UP*TOP, BRONZE, 7, bevel=0, kind="metal"), lathe([(.060, .74), (.085, .86), (.060, .98)], p+UP*TOP, "gold", 7, bevel=0, kind="glow_window")]
    l3 = part(L, "Lv3", (0, 0, 0), lv); finish_("council_ring", foot, lv, V((0, 0, .9)), base, idle, fire, TI, T, reach=.7, ao=.46)
def council_trim(T):
    m = {}; b = []; R = random.Random(3)          # A1: a long curved table before the bench to the north (the middle of the ring stays free), a map on it
    b += [arc(.98, 1.32, 63, 117, TOP+.30, TOP+.36, OAKL, 6)]+[rod(hx(r, a, TOP-.03), hx(r, a, TOP+.31), .034, OAKD, 5) for r in (1.04, 1.26) for a in (66, 90, 114)]
    b += [arc(1.00, 1.30, 76, 104, TOP+.36, TOP+.372, "f0e2b8", 4), arc(1.05, 1.24, 80, 88, TOP+.372, TOP+.378, "8fae62", 2), arc(1.08, 1.27, 90, 95, TOP+.372, TOP+.378, "6aa6d8", 2)]+[lathe([(.03, 0), (.042, .08), (0, .05)], hx(1.2, a, TOP+.36), BRONZE, 6, bevel=0, kind="metal") for a in (70, 109)]
    m["A1"] = b; c = hx(1.42, 270, TOP-.02)
    m["B1"] = [lathe([(.17, 0), (.13, .14), (.20, .22), (.34, .30), (.34, .36), (.26, .33), (0, .28)], c, lit("b3aa9a"), 10, bevel=0)]+[EP.flame(c+V((.13*math.cos(k*2.1), .13*math.sin(k*2.1), .30)), (.2*math.cos(k), .2*math.sin(k), 1), .10, .34-.05*(k % 2), seed=k+1) for k in range(4)]+[rod(c+hx(.24, a, .33), c+hx(.05, a+180, .42), .035, "5a3a24", 5) for a in (20, 140, 260)]          # a fire bowl in the way in
    p = hx(1.80, 0, TOP-.02); b = [place(cprism([(-.26, 0), (.26, 0), (.26, 1.05), (.14, 1.25), (-.14, 1.25), (-.26, 1.05)], .16, color=lit("c9c0ae", 1.1, .92), ch=.015), p, (0, 0, 0)), place(cbox((.66, .30, .12), color="b0a797", ch=.02), p)]          # A2: a tablet with lines of writing and six seals, it faces the player
    b += [cbox((.32-.05*(k % 2), .012, .025), p+V((0, -.085, .98-.09*k)), "7d7466", ch=0) for k in range(5)]+[ball(.040, p+V((x*.13, -.092, z)), c_, (1, .4, 1), 1) for x, z, c_ in ((-1, .46, "c23a2e"), (0, .46, "3f66b8"), (1, .46, "7fa048"), (-1, .34, "e8dcc0"), (0, .34, "8a5530"), (1, .34, "4a3a66"))]
    m["A2"] = b; p = hx(1.80, 180, TOP-.02); q = lambda x, y, z: p+V((-y, x, z))          # B2: a carved chair in the gap to the west, it looks to the middle
    m["B2"] = [place(cbox((.44, .46, .07), color=OAKL, ch=.015), q(0, 0, .30)), place(cbox((.38, .40, .07), color="c8342a", ch=.025), q(0, .0, .37)), place(cbox((.07, .48, .72), color=OAK, ch=.02), q(0, .22, .30)), place(cbox((.03, .34, .46), color="c8342a", ch=.01), q(0, .175, .46))]+[rod(q(x*.20, y, 0), q(x*.20, y, .56 if y < 0 else .32), .034, OAKD, 5) for x in (-1, 1) for y in (-.18, .20)]+[rod(q(x*.21, -.20, .56), q(x*.21, .20, .56), .032, OAKL, 5) for x in (-1, 1)]+[ball(.055, q(x*.21, .22, 1.05), BRONZE, detail=1, kind="metal") for x in (-1, 1)]
    a, e = hx(2.08, 112, TOP+.86), hx(2.08, 70, TOP+.90); d = (e-a).normalized()          # A3: a troll's club across the backs of the bench to the north
    m["A3"] = [tube([a, a.lerp(e, .45), a.lerp(e, .75), e], [.050, .070, .135, .150], lambda p_, n: mul("7a5434", 1.15 if n.z > .3 else .85), 8), ball(.15, e, "7a5434", detail=1), strap(a.lerp(e, .64), d, .23, .23, .06, "iron", nails=False), strap(a.lerp(e, .90), d, .29, .29, .06, "iron", nails=False)]+[aim(cone(.030, .13, color="bone", sides=5, bevel=0), a.lerp(e, t)+(UP*math.cos(w)+d.cross(UP)*math.sin(w))*.11, UP*math.cos(w)+d.cross(UP)*math.sin(w)) for t, w in ((.76, .2), (.82, 1.6), (.84, -1.2), (.97, .5), (.98, -.6), (.96, 1.9))]
    p = hx(2.34, 60, TOP-.04); b = [rod(p, p+UP*3.0, .042, OAKL, 6, .026), ball(.055, p+UP*3.02, BRONZE, detail=1, kind="metal"), rod(p+UP*2.1-V((.3, 0, 0)), p+UP*2.1+V((.3, 0, 0)), .022, OAKD, 5)]          # B3: a mast with two signal flags
    for z, c0, c1 in ((2.55, "c8342a", CREAM), (2.05, CREAM, "3f66b8")):
        mb = MB()
        for j in range(4):
            x0, x1 = .03+.13*j, .03+.13*(j+1); y = lambda x: .03*math.sin(x*11)
            for k in (0, 1): P = [p+V((x0, y(x0), z+.17*k)), p+V((x1, y(x1), z+.17*k)), p+V((x1, y(x1), z+.17*(k+1))), p+V((x0, y(x0), z+.17*(k+1)))]; mb.face(P, c0 if (j//2+k) % 2 else c1, (0, -1, .2)); mb.face([v+V((0, .006, 0)) for v in P], mul(c0 if (j//2+k) % 2 else c1, .8), (0, 1, 0))
        b.append(spare(mb.obj()))
    m["B3"] = b; return m
# ================================================================ Great Turntable
DR, DZ = 2.30, .35          # how wide the disc is, how high its top lies
def great_turntable():
    foot = neutral_foot("great_turntable", False, lambda x, y: math.hypot(x, y) < DR-.25); idle, fire = {}, {}; T, TI = 1.2, 2.4; R = random.Random(5)
    b = [lathe([(.46, TOP-.06), (.46, .20), (0, .20)], color=OAKD, sides=10, bevel=0)]+[aim(cyl(.052, .26, color=lit(OAKL), sides=7, bevel=0), hx(2.02, a, .180), hx(1, a)) for a in range(15, 360, 30)]          # rollers under the rim
    b += [place(hewn(.40, .34, .22, (0, 0, 0), STONES[i % 4], rough=.06, seed=i+2), hx(2.46, 30+60*i, TOP-.06), (0, 0, 30+60*i+90)) for i in range(6)]
    base = strip_down(join(b, "Base"), -.8)
    for i in range(6):          # upright guide rollers on the paving, they hold the disc in its place
        p = hx(2.475, 30+60*i, TOP+.12); o = part([lathe([(.075, 0), (.092, .03), (.075, .06), (.075, .20), (.092, .23), (.05, .27), (0, .27)], p, lit(OAKL, 1.15, .9), 8, bevel=0), place(cbox((.03, .13, .02), color=OAKD, ch=0), p+UP*.268)], "Roller%d" % (i+1), p, base); fire[o] = {"rot": [(0, (0, 0, 0)), (.1, (0, 0, 14)), (.5, (0, 0, 170)), (1.0, (0, 0, 340)), (T, (0, 0, 360))]}
    # ---- the disc: planks side by side cut to a circle, a rim of curved timbers with an iron band, a pin in the middle; pale lines show the seven places
    N = 44; CIR = [(DR*.90*math.cos(2*math.pi*i/N), DR*.90*math.sin(2*math.pi*i/N)) for i in range(N)]; d = []; w = .268; k = int(DR*.9/w)+1
    for i in range(-k, k+1):
        P = clip_to(clip_to(CIR, (1, 0), (i+.5)*w-.007), (-1, 0), -(i-.5)*w-.007)
        if len(P) > 2: d.append(poly(P, DZ-.06, DZ-.004*R.randint(0, 1), mix(OAK, OAKL, R.uniform(.15, .85))))
    d.append(poly([(x*.99, y*.99) for x, y in CIR], DZ-.12, DZ-.02, "3a281a")); d += [arc(DR*.893, DR, 30*i+.5, 30*i+29.5, DZ-.13, DZ+.012, mix(OAKD, OAK, .25+.35*(i % 2)), 3) for i in range(12)]
    mb = MB(); IN = "e3c793"
    for x, y in shapes.centres("great_turntable"):
        for a in range(6):
            i_ = V((x, y, DZ+.016)); p, q = i_+hx(.80, 60*a), i_+hx(.80, 60*a+60)
            for k_ in range(10):          # in short pieces, so that it ends at the rim
                u, v = p.lerp(q, k_/10), p.lerp(q, (k_+1)/10)
                if max(u.xy.length, v.xy.length) < DR*.893: mb.face((u, v, i_+(v-i_)*.955, i_+(u-i_)*.955), IN, UP)
    # painted like the wheel of a fair: a ring of wedges in the colour of whoever leads and in cream, a star of eight points in the middle
    pt = lambda r, a, z=.010: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), DZ+z)); P_ = lambda c, i: mul(c, .93+.09*((i*7) % 3))
    for i in range(24):
        a = 15*i; c = SAND if i % 2 else CREAM
        for k in range(3): u, v = a+5*k, a+5*k+5; mb.face((pt(1.60, u), pt(2.02, u), pt(2.02, v), pt(1.60, v)), P_(c, i+k), UP)
    for i in range(8):
        a = 45*i+22.5; [mb.face((pt(0, 0, .012), pt(.30, a+22.5*s, .012), pt(1.20 if i % 2 else .86, a, .012)), mul(SAND, 1.0 if s > 0 else .72), UP) for s in (1, -1)]
    d += [spare(mb.obj()), hoop(DR, DZ-.10, .055, 40, 24, "iron", .014), lathe([(.13, DZ), (.13, DZ+.02), (.09, DZ+.035), (0, DZ+.04)], color=BRONZE, sides=10, bevel=0, kind="metal")]
    disc = part(d, "Disc", (0, 0, 0), base); p = hx(2.24, 120, DZ); pole = part([rod(p-UP*.05, p+UP*1.30, .030, OAKL, 6, .022), ball(.046, p+UP*1.32, BRONZE, detail=1, kind="metal"), place(cbox((.18, .18, .08), color=OAKD, ch=.015), p, (0, 0, 30))], "Pole", p, disc); pn, k_ = flag(p+UP*1.20, .52, .20, pole, ang=12); idle.update(k_)
    # ---- level 2: bollards with bronze caps in the notches between the places. Level 3: lanterns on them, a bronze star round the pin
    L = []
    for a in (0, 60, 180, 240, 300): p = hx(2.24, a, DZ-.02); L += [lathe([(.085, 0), (.075, .30), (.10, .33), (.10, .39)], p, lit(OAK, 1.2, .95), 8, bevel=0), lathe([(.105, .39), (.105, .43), (.05, .49), (0, .50)], p, BRONZE, 8, bevel=0, kind="metal"), torus(.088, .020, p+UP*.16, "d9b77a", seg=9, sides=4, kind="vc")]
    lv = part(L, "Lv2", (0, 0, 0), disc); L = [place(star(.42, .13, .02, 8, BRONZE, R2=.26), (0, 0, DZ+.012), (90, 0, 0))]
    for a in (0, 60, 180, 240, 300): p = hx(2.24, a, DZ+.46); L += [lathe([(.05, 0), (.075, .02), (.075, .04)], p, "iron", 7, bevel=0), lathe([(.045, .03), (.070, .12), (.045, .21)], p, "gold", 7, bevel=0, kind="glow_window"), lathe([(.085, .20), (.05, .28), (0, .31)], p, BRONZE, 7, bevel=0, kind="metal")]
    part(L, "Lv3", (0, 0, 0), lv); finish_("great_turntable", foot, lv, V((0, 0, .9)), base, idle, fire, TI, T, reach=.7, ao=.46)
def turntable_trim(T):
    m = {}; b = []; BR = "e0ae4a"
    for i in range(6): b.append(lathe([(.085, .015), (.104, .03), (.086, .065), (.086, .195), (.104, .23), (.055, .285), (0, .285)], hx(2.475, 30+60*i, TOP+.12), BR, 9, bevel=0, kind="metal"))          # A1: brass guide rollers, an oil can
    p = hx(2.10, 270+30, DZ)+V((-.10, .06, 0)); m["A1"] = b; m["A1_Disc"] = [lathe([(.10, 0), (.10, .10), (.03, .17), (.02, .20)], p, BR, 8, bevel=0, kind="metal"), tube([p+UP*.18, p+V((.08, -.02, .26)), p+V((.20, -.04, .27))], [.016, .012, .008], BR, 5, "metal")]
    tri = lambda a, r0, r1, z0, z1, c: poly([tuple(hx(r0, a))[:2], tuple(hx(r1, a-(r1-r0)*26))[:2], tuple(hx(r1+.02, a))[:2], tuple(hx(r1, a+(r1-r0)*26))[:2]], z0, z1, c)
    m["B1_Disc"] = [tri(60*i, 1.98, 2.42, DZ, DZ+.07, OAKL) for i in range(6)]+[tri(60*i, 2.08, 2.38, DZ+.07, DZ+.12, "d9b27a") for i in range(6)]          # B1: a second layer of planks in the notches
    m["A2_Disc"] = [hoop(DR+.012, DZ-.125, .125, 40, 0, "6b7180", .03)]+[aim(cone(.036, .036, color="aab0bf", sides=6, bevel=0, kind="metal"), hx(DR+.030, a, DZ-.06), hx(1, a)) for a in range(0, 360, 12)]          # A2: a studded iron band
    b = []
    for a0 in (0, 60, 180, 240, 300):          # B2: a brass rail in the notches, a spyglass on the one before the player
        P = [hx(2.36, a0+x, DZ) for x in (-11, 0, 11)]; b += [rod(p, p+UP*.42, .016, BR, 5) for p in P]+[tube([p+UP*.42 for p in P], [.020]*3, BR, 6, "metal"), tube([p+UP*.22 for p in P], [.013]*3, BR, 5, "metal")]
    p = hx(2.30, 300, DZ+.50); d = hx(1, 300, .12).normalized(); b += [rod(p-UP*.5, p, .022, OAKD, 5), aim(lathe([(.050, -.20), (.050, .02), (.040, .02), (.040, .20), (.052, .21), (.052, .26), (0, .26)], color=BR, sides=8, bevel=0, kind="metal"), p, d)]; m["B2_Disc"] = b
    m["A3_Disc"] = [o for i in range(6) for o in (place(hewn(.40, .26, .26, (0, 0, 0), "a9a294", rough=.05, seed=i+4), hx(2.50, 60*i, .06), (0, 0, 60*i+90)), rod(hx(2.30, 60*i, DZ+.03), hx(2.53, 60*i, DZ+.02), .028, "4d515e", 5), rod(hx(2.51, 60*i, DZ+.03), hx(2.51, 60*i, .28), .026, "4d515e", 5))]          # A3: stone weights on iron hooks at the rim
    p = hx(2.22, 90, DZ); b = [cbox((.10, .56, .035), p+V((0, .18, .20)), BR, ch=.008, kind="metal"), poly([(-.19, 2.62), (.19, 2.62), (0, 3.00)], DZ+.19, DZ+.245, "d23a2a"), lathe([(.10, 0), (.06, .06), (.06, .20), (.08, .24), (0, .26)], p, BR, 8, bevel=0, kind="metal")]; m["B3_Disc"] = b; return m          # B3: a pointer with a red arrow, to the front
# ================================================================ Great Portcullis
GYAW = -30.0; GA, GB = V((-3.464, -.5, 0)), V((3.464, .5, 0))          # built with the arch along X, the road along Y, then turned; the middles of the two towers
SPAN_, SPRING, RISE, THICK = 1.62, 1.30, 1.42, .84          # half the opening, where the arch begins, how much it rises; how deep the wall is
WTOP, TTOP = 3.22, 3.75
ell = lambda t, e=0.0: ((SPAN_+e)*math.cos(t), SPRING+(RISE+e)*math.sin(t))
def sanded(o):
    """All of it in the colour that becomes the leader's: every tile keeps its light, none its own tint."""
    f = col(SAND)
    for l in oaken(o).data.color_attributes["Col"].data:
        c = l.color; g = .26*c[0]+.62*c[1]+.12*c[2]
        if g > .12: l.color = (*mul(SAND, g/(.26*f[0]+.62*f[1]+.12*f[2])*.92), 1)
    return o
def oaken(o):
    """The blue lining of the kit's roofs in dark oak."""
    for l in o.data.color_attributes["Col"].data:
        if l.color[2] > l.color[0]*1.3: l.color = (*mul(OAKD, .8), 1)
    return o
def gate_tower(at, legs, seed):
    b = [place(poly_wall(1.24, 1.10, TOP-.04, TTOP, 7, 2, sides=8, spin=.5, seed=seed, c=FIELD, depth=.04, bevel=.02), at), place(poly_wall(1.30, 1.27, TOP-.04, TOP+.42, 1, 2, sides=8, spin=.5, seed=seed+1, c="a59d90", depth=.05, bevel=.02), at)]
    b += [place(lathe([(.98, TTOP+.012), (0, TTOP+.012)], color="5a4028", sides=8, bevel=0, spin=.5), at), place(poly_wall(1.16, 1.18, TTOP-.05, TTOP+.10, 1, 2, sides=8, spin=.5, seed=seed+2, c="cbc3b2", depth=.03, bevel=.02), at)]
    for i in range(8): a = 45*i; b.append(place(cbox((.44, .22, .30), color=lit(STONES[i % 4], 1.12, .92), ch=.02), at+hx(1.06, a, TTOP+.07), (0, 0, a+90)))
    for i in range(5): b.append(place(cbox((1.90-.42*abs(i-2)**1.4*.5, .335, .025), color=mix(OAK, OAKL, (.2, .6, .35, .8, .1)[i]), ch=0), at+V((0, .355*(i-2), TTOP+.10))))
    for a in legs:          # a buttress over each of its three hexagons: the tower stands on all of them
        for r, w, z0, h, c in ((1.36, .74, TOP-.04, .80, "aaa295"), (1.25, .62, TOP+.76, .72, "b9b1a2"), (1.15, .50, TOP+1.48, .50, "c6beae")): b.append(place(cbox((w, .60, h), color=lit(c, 1.18, .92), ch=.035, taper=.94), at+hx(r, a, z0), (0, 0, a+90)))
    return b
def great_portcullis():
    shapes.CELLS["pc_a"] = [(0, 0), (-1, 0), (-1, 1)]; shapes.CELLS["pc_b"] = [(3, 0), (4, 0), (4, -1)]; C = shapes.centres("great_portcullis"); F = []; idle, fire = {}, {}; T, TI = 1.0, 2.4
    for n_, c in (("pc_a", C[:3]), ("pc_b", C[3:])): F.append(place(neutral_foot(n_, False, lambda x, y: math.hypot(x, y) < 1.0), (sum(p[0] for p in c)/3, sum(p[1] for p in c)/3, 0)))
    foot = join(F, "Foot"); b = gate_tower(GA, (30, 150, 270), 3)+gate_tower(GB, (210, 330, 90), 8); R = random.Random(9)
    # ---- the arch: a dark core with the opening cut out, dressed stones on both faces, a ring of wedge stones round the opening
    t_ = [math.pi*i/14 for i in range(15)]; core = [(-2.55, 0), (-SPAN_, 0)]+[(-ell(t)[0], ell(t)[1]) for t in t_]+[(SPAN_, 0), (2.55, 0), (2.55, WTOP-.10), (-2.55, WTOP-.10)]; b.append(cprism(core, THICK-.10, color=lit("8d8578", 1.1, .95)))
    for i in range(13):
        a0, a1 = math.pi*(i+.03)/13, math.pi*(i+.97)/13; k = i == 6; e = .44 if k else .33; P = [ell(a0, -.02), ell(a0, e), ell(a1, e), ell(a1, -.02)]; b.append(cprism([(-x, z) for x, z in P], THICK+(.20 if k else .08), color=lit("ddd4c0" if k else STONES[i % 4], 1.14, .96), ch=.018))
    for s in (-1, 1):
        for r in range(8):
            z0 = .05+.39*r; x = -2.52+(.20 if r % 2 else 0)
            if z0+.2 < SPRING:          # the piers: whole stones up to the edge of the opening
                j = 2.02+.12*(r % 2)
                for e in (-1, 1): b += [cbox((q-p_-.022, .075, .355), (e*(p_+q)/2, s*(THICK/2-.035), z0), lit(mul(STONES[R.randrange(4)], R.uniform(.90, 1.04)), 1.15, .97), ch=.014) for p_, q in ((SPAN_+.01, j), (j, 2.52))]
                continue
            while x < 2.45:
                w = R.uniform(.42, .62); x1 = min(x+w, 2.52); m_, zt = (x+x1)/2, min(z0+.375, WTOP-.09); near_ = min(abs(x), abs(x1)) if x*x1 > 0 else 0; edge = SPRING+(RISE+.33)*math.sqrt(max(0, 1-(near_/(SPAN_+.33))**2))
                if z0 > edge-.05 and zt-z0 > .15 and abs(m_) < 2.45: b.append(cbox((x1-x-.022, .075, zt-z0-.020), (m_, s*(THICK/2-.035), z0), lit(mul(STONES[R.randrange(4)], R.uniform(.90, 1.04)), 1.15, .97), ch=.014))
                x = x1
        b.append(cbox((4.2, .16, .11), (0, s*(THICK/2+.02), WTOP-.11), lit("cfc7b6", 1.15, .92), ch=.02))
        b += [cbox((.34, .17, .28), (x, s*(THICK/2+.01), WTOP), lit(STONES[(i+s) % 4], 1.12, .92), ch=.02) for i, x in enumerate((-1.86, -1.24, -.62, .62, 1.24, 1.86))]
    b.append(cbox((4.0, THICK-.2, .02), (0, 0, WTOP-.09), "5a4028", ch=0))
    # ---- the hoist: two posts and a head beam over the slot, a chain at each end
    for s in (-1, 1): b += [beam((s*1.72, 0, WTOP-.3), (s*1.72, 0, 4.86), .19, .19, OAK, cuts=1, seed=s+4), beam((s*1.72, 0, 4.25), (s*1.22, 0, 4.72), .10, .10, OAKD, cuts=0, rings=False), strap((s*1.72, 0, 4.60), UP, .19, .19, .08, "iron", nails=False), place(torus(.13, .035, color=IRONL, rot=(90, 0, 0), seg=12, sides=5), (s*.95, 0, 4.62))]
    b += [beam((-2.02, 0, 4.86), (2.02, 0, 4.86), .22, .20, OAKL, cuts=1, seed=11)]+put(chain(V((-.95, .11, 4.60)), V((-.95, .11, 2.55)), 9, .055, .020))+put(chain(V((.95, .11, 4.60)), V((.95, .11, 2.55)), 9, .055, .020))
    for a, at in ((315, GA), (270, GB)): b += [place(cbox((.50, .06, .84), color=OAK, ch=.01), at+hx(1.235, a, TOP+.02), (0, 0, a+90)), place(cbox((.70, .05, .98), color="d2c9b6", ch=.02), at+hx(1.215, a, TOP), (0, 0, a+90))]+[place(cbox((.52, .08, .06), color="iron", ch=0, kind="metal"), at+hx(1.24, a, TOP+z), (0, 0, a+90)) for z in (.18, .58)]
    for at, A_ in ((GA, (225, 315)), (GB, (225, 315))): b += [place(cbox((.13, .05, .42), color="gold", ch=0, kind="glow_window"), at+hx(1.142, a, 2.35), (0, 0, a+90)) for a in A_]+[place(cbox((.23, .04, .54), color="7d7568", ch=.01), at+hx(1.13, a, 2.29), (0, 0, a+90)) for a in A_]
    for s in (1, -1): b.append(place(cloth(1.30, 1.02, SAND, OCHRE, .20, .03, True, True, 6+s), (0, s*.16, 4.74), (0, 0, 0 if s > 0 else 180)))          # his great banner under the beam, for both sides of the gate
    base = strip_down(join(turned(b, GYAW), "Base"), -.8)
    # ---- the gate, down: flat iron bars, a stud where they cross, points below
    g = [cbox((.085, .07, 2.02), (-1.5+.375*i, 0, .16), lit("5d6270", 1.3, .95), ch=.012, kind="metal") for i in range(9)]+[cbox((3.14, .09, .10), (0, 0, z), lit("6d7282", 1.3, .95), ch=.012, kind="metal") for z in (.42, .98, 1.54, 2.10)]+[aim(cone(.060, .17, color="8a90a0", sides=4, bevel=0, kind="metal"), (-1.5+.375*i, 0, .17), -UP) for i in range(9)]
    g += [aim(cone(.045, .035, color="9aa0b0", sides=5, bevel=0, kind="metal"), (-1.5+.75*i, s*.045, z+.05), (0, s, 0)) for i in range(5) for z in (.42, .98, 1.54) for s in (-1, 1)]
    gate = part(turned(g, GYAW), "Gate", (0, 0, 0), base); pw = lambda x, y, z: Matrix.Rotation(math.radians(GYAW), 3, "Z") @ V((x, y, z))
    p = pw(*GB[:2], TTOP-.05); pole = part([rod(p, p+UP*1.35, .034, OAKL, 6, .024), ball(.052, p+UP*1.37, BRONZE, detail=1, kind="metal")], "Pole", p, base); pn, k_ = flag(p+UP*1.23, .60, .23, pole, ang=12); idle.update(k_)
    crank = part([aim(lathe([(.17, -.05), (.17, .05), (.05, .07), (0, .07)], color=OAKL, sides=10, bevel=0), pw(0, -.02, 5.06), pw(0, 1, 0)), aim(torus(.17, .028, color=IRONL, seg=12, sides=4), pw(0, -.05, 5.06), pw(0, 1, 0))], "Wheel", pw(0, 0, 5.06), base); ax = pw(0, 1, 0); fire[crank] = {"rot": list(zip([0, .12, .45, .60, T], eulers([Matrix.Rotation(math.radians(d), 3, ax) for d in (0, 60, 330, 360, 360)])))}
    # ---- level 2: cream cloths with an ochre hem on both towers, bronze bands. Level 3: roofs of oak shingles on posts
    L = []
    for at, A in ((GA, (270, 337.5)), (GB, (202.5, 270))):
        for a in A: L.append(place(cloth(.52, 1.05, SAND, OCHRE, .14, .022, False, True, int(a)), at+hx(1.20, a, 3.42), (0, 0, a-90)))
        L += [place(hoop(1.165, 3.44, .10, 8, 8, BRONZE, .03, spin=.5), at)]
    lv = part(turned(L, GYAW), "Lv2", (0, 0, 0), base); L = []
    for i, at in enumerate((GA, GB)):
        L += [rod(at+hx(.90, a, TTOP-.05), at+hx(.90, a, TTOP+.72), .050, OAK, 6) for a in (0, 90, 180, 270)]+[place(sanded(tiled_roof(1.36, TTOP+.66, 1.05, 8, 4, .34, 1.25, seed=i+2, colors=(SAND, mul(SAND, .90), mul(SAND, .97), mul(SAND, .82)), ridges=False, band=False, th=.03)), at), place(lathe([(.09, 0), (.12, .06), (.05, .14), (.06, .20), (0, .30)], color=BRONZE, sides=8, bevel=0, kind="metal"), at+UP*(TTOP+1.66))]
    part(turned(L, GYAW), "Lv3", (0, 0, 0), lv); finish_("great_portcullis", foot, lv, pw(0, 0, 3.4), base, idle, fire, TI, T, reach=.8, ao=.46)
def gate_trim(T):
    m = {}; tn = lambda L: turned([o for o in L if o], GYAW); X = [-1.5+.375*i for i in range(9)]
    m["A1_Gate"] = tn([aim(cone(.085, .40, color="c9cedb", sides=4, bevel=0, kind="metal"), (x, 0, .40), -UP) for x in X]+[aim(cone(.055, .26, color="c9cedb", sides=4, bevel=0, kind="metal"), (x, s*.05, .50), (0, s, -.1)) for x in X[::2] for s in (-1, 1)])          # A1: long points below, more of them to both sides
    m["B1_Gate"] = tn([cbox((.10, .09, 2.0), (x+.1875, .075, .20), lit("7b6a52", 1.3, .95), ch=.012, kind="metal") for x in X[:-1]]+[cbox((3.2, .11, .13), (0, .075, z), lit(BRONZE, 1.2, .95), ch=.012, kind="metal") for z in (.68, 1.26, 1.82)])          # B1: a second row of bars
    b = []
    for x in (-1.0, 0, 1.0): b += [cbox((.30, .06, .16), (x, -THICK/2-.06, 2.86), "1d1712", ch=0), beam((x, -THICK/2+.1, WTOP+.02), (x, -THICK/2-.42, WTOP+.02), .09, .09, OAKD, cuts=0, rings=False), rod((x, -THICK/2-.36, WTOP), (x, -THICK/2-.36, WTOP-.24), .016, "4d515e", 4), place(lathe([(.05, 0), (.16, .07), (.18, .20), (.15, .28), (.17, .31), (.13, .31), (0, .26)], color="4a4e5a", sides=9, bevel=0, kind="metal"), (x, -THICK/2-.36, WTOP-.55)), place(lathe([(.135, 0), (0, .02)], color="d8d2c0", sides=8, bevel=0), (x, -THICK/2-.36, WTOP-.265))]
    m["A2"] = tn(b); b = []          # A2: pots on brackets before dark slits. B2: two copper kettles of glowing sand
    for x in (-.31, .31): c = V((x*1.0, -.10, WTOP+.02)); b += [rod(c+hx(.2, a, 0), c+hx(.16, a, .20), .022, "4d515e", 4) for a in (45, 135, 225, 315)]+[place(lathe([(.06, .12), (.23, .20), (.27, .36), (.24, .44), (.27, .47), (.20, .47)], color="c8743a", sides=10, bevel=0, kind="metal"), c), place(lathe([(.225, .43), (.12, .50), (0, .53)], color="gold", sides=9, bevel=0, kind="glow_fire"), c)]
    m["B2"] = tn(b); c = V((2.42, -.98, TOP-.02)); b = []          # A3: a great winch beside the arch, before the player
    for s in (-1, 1): b += [beam(c+V((s*.40, -.22, 0)), c+V((s*.40, 0, .66)), .10, .10, OAK, cuts=0), beam(c+V((s*.40, .22, 0)), c+V((s*.40, 0, .66)), .10, .10, OAK, cuts=0)]+[rod(c+V((s*.50, 0, .60))+V((0, .30*math.cos(k), .30*math.sin(k))), c+V((s*.50, 0, .60))-V((0, .30*math.cos(k), .30*math.sin(k))), .024, OAKL, 5) for k in (.3, 1.35, 2.4)]
    b += [aim(cyl(.15, .72, color=lit(OAKL), sides=10, bevel=0), c+V((-.36, 0, .60)), (1, 0, 0))]+[aim(torus(.172, .034, color="b7bccb", seg=11, sides=4), c+V((-.24+.10*k, 0, .60)), (1, 0, 0)) for k in range(6)]+put(chain(c+V((0, .15, .66)), V((2.10, -.46, WTOP-.12)), 13, .055, .020)); m["A3"] = tn(b); b = []
    for x in (-1.24, 1.24): c = V((x, -.06, WTOP-.02)); b += [place(lathe([(.24, 0), (.28, .10), (.28, .30), (.24, .40)], color=lambda p, n: mul("c8342a", 1.1 if n.z > -.2 else .8), sides=11, bevel=0), c), place(lathe([(.25, .40), (.20, .425), (0, .43)], color=CREAM, sides=11, bevel=0), c), place(hoop(.255, .37, .045, 11, 0, BRONZE, .02), c), place(hoop(.255, -.0, .045, 11, 0, BRONZE, .02), c)]+[rod(c+V((-.12, s*.05, .46)), c+V((.22, s*.09, .50)), .018, OAKL, 4) for s in (-1, 1)]
    m["B3"] = tn(b); return m          # B3: a pair of red drums on the wall
TRIMS = dict(council_ring=council_trim, great_turntable=turntable_trim, great_portcullis=gate_trim)
ALL = dict(council_ring=council_ring, great_turntable=great_turntable, great_portcullis=great_portcullis)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(ALL))
    for n_ in only: RND.seed(7); reset(); ALL[n_]()
