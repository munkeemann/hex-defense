"""The neutral sites of the growing land: python art/build.py sites.py [--only=garden,flag] [--shots]   -> game/assets/wonders/site_<name>.glb (placed by game/scripts/sites.gd)
One clear object each, and its ground is the shape of the object itself. Origin: the middle of its hexagons on the ground. The game looks at them from -Y, 40 to 52 degrees down.
garden   a hermit's walled garden, round as its three hexagons: beds in rings, a thatched hut, two bee skeps
armory   a great shield before two swords, a long rack of spears and axes on either side: three hexagons in a wide angle
falcons  a slim cliff with a ladder, a deck and a falcon on its perch (idle: it opens its wings)
watch    a broken watchtower with a blue fire that still burns
anvil    a giant's anvil, a glowing bar and the hammer: two hexagons
star     a fallen star in its crater: three hexagons
flag     the sign of whoever holds a site, one in the colours of each commander: flag_marshal, flag_thane
python art/sites.py --sign   draws the small flag for the land cards (game/assets/ui/mini_site.png), without Blender"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def sign_():
    from PIL import Image, ImageDraw, ImageFilter
    K = 8; W, H = 84, 100; im = Image.new("RGBA", (W*K, H*K)); d = ImageDraw.Draw(im); P = lambda q: [(x*K, y*K) for x, y in q]
    d.polygon(P([(27, 13), (74, 22), (62, 34), (76, 47), (27, 55)]), "#f2b63c"); d.polygon(P([(27, 13), (74, 22), (69.5, 26), (27, 18)]), "#ffe9a6"); d.polygon(P([(27, 27), (56, 31), (52, 35), (55, 39), (27, 42)]), "#fff4d6")
    d.rounded_rectangle(P([(20, 8), (28, 88)]), 3*K, "#a8703c"); d.rectangle(P([(20.5, 12), (23, 86)]), "#d39a58"); d.ellipse(P([(17, 2), (31, 16)]), "#ffd76a"); d.ellipse(P([(20, 4), (26, 10)]), "#fff3c4")
    d.polygon(P([(6, 90), (12, 77), (30, 73), (43, 79), (48, 90), (42, 95), (11, 95)]), "#b9ae9c"); d.polygon(P([(12, 77), (30, 73), (43, 79), (30, 83), (15, 83)]), "#efe6d2")
    a = im.getchannel("A"); rim = a.filter(ImageFilter.GaussianBlur(1.0*K)).point(lambda v: min(255, v*5)); out = Image.new("RGBA", im.size, (26, 18, 30, 0)); out.putalpha(rim); out.alpha_composite(im)
    out.resize((W, H), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "game", "assets", "ui", "mini_site.png"))
if __name__ == "__main__" and "--sign" in sys.argv: sign_(); sys.exit()
from craft import *
SITE = {}
def site(name, **k):
    def g(f): SITE[name] = (f, k); return f
    return g
SAND = "dccbaf"; GREY = "a29ea2"; STEEL = "c3cedb"
def ca(a, r=1.0, z=0.0): return V((math.cos(math.radians(a))*r, math.sin(math.radians(a))*r, z))
def crag(rings, n=11, seed=1, c=GREY, wild=.16, at=(0, 0)):
    """A natural rock: rings of (radius, height), every face its own grey, pale where it looks up. The last ring is its flat top."""
    R = random.Random(seed); mb = MB(); q = [R.uniform(1-wild, 1+wild) for _ in range(n)]; G = []
    for k, (r, z) in enumerate(rings):
        o = V((R.uniform(-.05, .05), R.uniform(-.05, .05), 0)) if 0 < k < len(rings)-1 else V(); q = [x*.6+.4*R.uniform(1-wild, 1+wild) for x in q]; G.append([V((*at, 0))+o+ca(360*(i+R.uniform(-.16, .16))/n, r*q[i], z+(R.uniform(-.06, .06) if 0 < k < len(rings)-1 else 0)) for i in range(n)])
    for a, b in zip(G, G[1:]):
        for i in range(n):
            j = (i+1) % n; m = (a[i]+a[j]+b[i]+b[j])/4-V((*at, 0)); f = V((m.x, m.y, .0)).normalized(); w = (b[i]-a[i]).cross(a[j]-a[i]).normalized(); up = abs(w.z); cc = tone(mix(c, "e4dccf", min(.75, up*.9)), .07, .8, R)
            for t in ((a[i], a[j], b[j]), (a[i], b[j], b[i])): mb.face(t, mul(cc, R.uniform(.94, 1.06)), f+UP*.3)
    mb.face(G[-1], mix(c, "eee5d6", .55), UP); return mb.obj(name="crag")
def blob(at, r, c, seed, squash=.7): return fade(ball(r, at, tone(c, .08, 1, random.Random(seed)), (1, 1, squash), 1, .25, seed), mul(c, .62), mul(c, 1.25))
# ------------------------------------------------------------------ garden
def lobe(a, k=1.0): return (1.34-.23*math.cos(math.radians(3*a)))*k          # three soft corners, where its hexagons are; it draws in where the neighbours come close
@site("garden", ao=.45)
def _():
    R = random.Random(3); GAP = (286, 314)          # the gate, toward the player
    mb = MB(); N = 72; P = lambda a, k, z: ca(a, lobe(a, k), z)          # earth and paths inside
    for i in range(N): a, b = 360*i/N, 360*(i+1)/N; mb.face((P(a, .97, .03), P(b, .97, .03), V((0, 0, .03))), ["d8c096", "d8c096", "e3cfa8"], UP)
    mb.obj(name="path")
    for row, (z, h, k0, n) in enumerate(((0, .17, 1.0, 30), (.16, .13, 1.0, 27))):          # a wall of field stones, two high
        for i in range(n):
            a = 360*(i+.5*row+R.uniform(-.1, .1))/n % 360
            if GAP[0]-3 < a < GAP[1]+3: continue
            r = lobe(a, .99); t = math.degrees(math.atan2(*(lambda d: (d.y, d.x))(P(a+2, 1, 0)-P(a-2, 1, 0)))); w = 2*math.pi*r/n*.99; hewn(w, .2+R.uniform(-.02, .03), h+R.uniform(-.015, .05), tuple(ca(a, r, z)), R.choice((SAND, "cdbda4", "d6c9b6", "bfb2a2")), (0, 0, t+R.uniform(-5, 5)), .10, .93, .025, 100*row+i)
    for a in GAP: hewn(.2, .2, .46, tuple(ca(a, lobe(a, .99))), SAND, (0, 0, a), .06, .9, .03, int(a)); ball(.085, tuple(ca(a, lobe(a, .99), .52)), "c9b99c", (1, 1, .9), 1)
    KIND = (("7fae48", "f4f0ff", 1), ("5f9440", "c98be0", 1), ("a9c65a", "ffd75e", 1), ("4f8f3c", "f08a9c", 1))
    for ring_, (r, w, n) in enumerate(((.98, .20, 4), (.60, .19, 3))):          # beds in rings, each its own herb
        for s in range(n):
            a0 = 306+360*s/n+(11 if ring_ == 0 else 22); a1 = a0+360/n-(22 if ring_ == 0 else 44)
            if ring_ == 0 and s == 1: continue          # there stands the hut
            if ring_ == 0 and s == 2: a0 += 26; a1 -= 0          # and there the bees
            g, fl, _x = KIND[(s+2*ring_) % 4]; m = 9 if ring_ == 0 else 5; b = MB(); q = lambda a: lobe(a, .76) if ring_ == 0 else r*.86
            for i in range(m):
                x, y = a0+(a1-a0)*i/m, a0+(a1-a0)*(i+1)/m; A, B = (ca(x, q(x)-w*.6, .10), ca(x, q(x)+w*.6, .10)), (ca(y, q(y)-w*.6, .10), ca(y, q(y)+w*.6, .10)); b.face((A[0], A[1], B[1], B[0]), "7a5236", UP)
                for u, v_, d in ((A[1], B[1], 1), (A[0], B[0], -1)): b.face((u-UP*.08, v_-UP*.08, v_, u), "9a6a3c", ca((x+y)/2)*d)
            b.obj(name="bed")
            for i in range(m*2):
                a = a0+(a1-a0)*(i//2+.5)/m; rr = q(a)+(-.062 if i % 2 else .062); p = ca(a, rr, .13); blob(tuple(p), .082+R.uniform(-.012, .014), g, i+40*s, .85)
                if (i+i//2) % 2 == 0: flowers(tuple(p+UP*.05), 3, .05, .05, fl, i)
    c = ca(66, .92); cs = []          # the hut: a round cell under a deep thatch, its door to the garden
    cs.append(round_wall(.34, .31, 0, .40, 4, 8, 5, c=SAND, lo=True)); cs.append(lathe([(.50, .32), (.47, .36), (.33, .60), (.15, .84), (0, .97)], color=lambda p, n: mul("dcb468", 1.0+.18*math.sin(math.atan2(p.y, p.x)*13)+(p.z-.6)*.35), sides=20, bevel=0)); cs += [place(torus(.16, .028, seg=12, sides=5, kind="vc", color="9c7a45"), (0, 0, .83)), at_ang(door(.17, .27, seed=3, step=False), .325, 262, 0)]
    for o in cs: place(o, tuple(c))
    for a, s in ((172, 1.0), (192, .9)):          # bee skeps on a bench
        p = ca(a, 1.17); place(lathe([(.125, 0), (.135, .06), (.12, .13), (.08, .19), (0, .225)], color=lambda p, n: mul("e2b45c", .82 if int(p.z*38) % 2 else 1.1), sides=12, bevel=0), tuple(p+UP*.12), (0, 0, a), s); place(ball(.026, (0, -.125, .05), "4a3020", detail=1), tuple(p+UP*.12), (0, 0, a+90))
    place(plank(.62, .26, .05, seed=2), tuple(ca(182, 1.15, .07)), (0, 0, 92))
    lathe([(.17, 0), (.18, .05), (.15, .16), (.17, .20), (.13, .20), (.12, .16)], (0, 0, .03), "d8ccb8", 10, bevel=0); lathe([(0, .175), (.125, .175)], (0, 0, .03), "6fb9dd", 10, bevel=0)          # a stone bowl of water in the middle
# ------------------------------------------------------------------ armory
def blade(l, w, c=STEEL):
    """A sword along +Z, its point up; its hilt is at the origin."""
    mb = MB(); T = V((0, 0, l)); s = l*.86
    for y in (1, -1):
        for x in (1, -1): r = V((0, y*w*.24, 0)); e = V((x*w/2, 0, 0)); mb.face((e, r, r+UP*s, e*.8+UP*s), mul(c, 1.28 if x*y > 0 else .92), V((x, y*2, 0))); mb.face((e*.8+UP*s, r+UP*s, T), mul(c, 1.35 if x*y > 0 else 1.0), V((x, y*2, 0)))
    return join([mb.obj("metal"), cbox((w*2.5, w*.5, w*.42), (0, 0, -w*.2), "gold", ch=.02, kind="metal"), tube([(0, 0, -w*.2), (0, 0, -w*1.7)], w*.19, "7a4328", 6), ball(w*.32, (0, 0, -w*1.9), "gold", detail=1, kind="metal")], "blade")
def polearm(kind, l, c="9a6a3c"):
    o = [tube([(0, 0, 0), (0, 0, l)], .027, c, 6)]; mb = MB(); q = STEEL
    if kind == "spear":
        for y in (1, -1):
            for x in (1, -1): mb.face((V((0, 0, l-.04)), V((x*.075, 0, l+.07)), V((0, y*.022, l+.10))), mul(q, 1.25 if x*y > 0 else .9), V((x, y*2, 0))); mb.face((V((x*.075, 0, l+.07)), V((0, 0, l+.34)), V((0, y*.022, l+.10))), mul(q, 1.35 if x*y > 0 else 1.0), V((x, y*2, 0)))
    else:
        for x in ((1, -1) if kind == "double" else (1,)): o.append(cprism([(x*.02, l-.24), (x*.24, l-.34), (x*.29, l-.17), (x*.24, l), (x*.02, l-.10)], .05, color=mul(q, 1.1), ch=.012, kind="metal"))
        o.append(tube([(0, 0, l-.02), (0, 0, l+.12)], [.034, .0], "gold", 6, "metal"))
    o.append(mb.obj("metal")); return join([x for x in o if x], "polearm")
@site("armory", ao=.45)
def _():
    R = random.Random(8); ends = [V((0, .62, 0)), V((1.95, -.42, 0)), V((-1.95, -.42, 0))]
    for s, e in ((1, ends[1]), (-1, ends[2])):          # on either side a low wall that has lost its top, and the rack before it
        a = V((s*.50, .56, 0)); b = V((s*2.02, -.30, 0)); d = (b-a).normalized(); n = V((-d.y, d.x, 0)); n = n if n.y > 0 else -n; L = (b-a).length; t = math.degrees(math.atan2(d.y, d.x))
        for row, (k, h) in enumerate(((5, .26), (4, .24), (2, .22))):
            for i in range(k): f = (i+.5+(.25 if row % 2 else 0))/5; hewn(L/5*.98, .24, h+R.uniform(-.02, .03), tuple(a+d*L*f+n*.16+UP*(.25*row)), R.choice((SAND, "cfc0a8", "c4b6a4")), (0, 0, t+R.uniform(-3, 3)), .07, .97, .03, 31*row+i+(s+1)*50)
        foot = -n*.20
        for f in (.06, .97): p = a+d*L*f+foot; beam(tuple(p), tuple(p+UP*.72), .10, seed=int(f*9), cuts=0, rings=False)
        for z in (.30, .62): beam(tuple(a+d*L*.01+foot+UP*z), tuple(a+d*L*1.0+foot+UP*z), .075, seed=int(z*10), cuts=0, rings=False)
        for i, k in enumerate(("spear", "axe", "spear", "double", "spear")): f = .15+.175*i; o = polearm(k, 1.0+.10*((i*2) % 3)); place(o, (0, 0, 0), (0, 0, t)); o.data.transform(Matrix.Rotation(math.radians(R.uniform(-3, 3)), 4, n) @ Matrix.Rotation(math.radians(-15)*(1 if d.cross(UP).dot(n) < 0 else -1), 4, d)); place(o, tuple(a+d*L*f-n*.38))
    hewn(.98, .52, .26, (0, .44, 0), SAND, (0, 0, 0), .04, .96, .04, 5); hewn(.80, .40, .20, (0, .47, .25), "cfc0a8", (0, 0, 0), .04, .96, .04, 6)          # in the middle the shield on its block, two swords behind it
    for s in (-1, 1): place(blade(1.55, .19), (s*.52, .62, .42), (12, s*-33, 0))
    sh = [lathe([(.60, 0), (.62, .03), (.60, .07), (.53, .085)], color="gold", sides=24, bevel=0, kind="metal"), lathe([(.54, .05), (.42, .115), (.22, .155), (0, .17)], color=lambda p, n: col("7c4a2c" if int((math.degrees(math.atan2(p.y, p.x))+360) // 90) % 2 else "f1e8d6"), sides=24, bevel=0), lathe([(.17, .13), (.15, .20), (.08, .25), (0, .27)], color="gold", sides=12, bevel=0, kind="metal")]
    sh += [ball(.030, tuple(ca(30*i+15, .575, .07)), STEEL, detail=1, kind="metal") for i in range(12)]; o = join(sh, "shield"); place(o, (0, .14, .60), (48, 0, 0))
# ------------------------------------------------------------------ falcons
@site("falcons", ao=.5)
def _():
    crag([(.80, -.02), (.76, .22), (.60, .55), (.56, 1.0), (.47, 1.45), (.50, 1.78), (.44, 1.98)], 10, 4); crag([(.34, -.02), (.33, .30), (.22, .55), (.13, .62)], 7, 9, at=(-.52, -.40)); crag([(.27, -.02), (.25, .22), (.12, .36)], 6, 12, at=(.50, -.46))
    for i, x in enumerate((-.42, -.21, 0, .21, .42)): place(plank(1.0-.12*abs(i-2), .20, .055, seed=i, nails=0), (x, -.02, 1.97), (0, 0, 90))          # the deck
    for x in (-.40, .40): beam((x, -.40, 1.99), (x*.75, -.44, 1.50), .07, seed=3, cuts=0, rings=False)
    for x in (-.13, .13): beam((x, -.92, 0), (x, -.52, 2.18), .055, c="wood", seed=5, cuts=0, rings=False)          # the ladder
    for i in range(8): z = .20+.235*i; y = -.92+.40*z/2.18; tube([(-.16, y, z), (.16, y, z)], .022, "wood_light", 5)
    beam((.02, .12, 1.98), (.02, .12, 2.62), .085, seed=1); beam((-.34, .12, 2.62), (.38, .12, 2.62), .075, seed=2); lash((.02, .12, 2.60), (0, 0, 1), .06, 2, square=True); lash((-.22, .12, 2.62), (1, 0, 0), .05, 3); lash((.26, .12, 2.62), (1, 0, 0), .05, 3)
    for i in range(16): a = 22.5*i; p = V((-.30, .28, 2.03)); tube([p+ca(a, .13, .02), p+ca(a+70, .17, .07+.02*(i % 3))], .016, ("8a6a42", "a98452", "6f5232")[i % 3], 4)          # a nest with two eggs
    for x in (-.33, -.26): ball(.040, (x, .28, 2.08), "f2e8d2", (1, 1, 1.2), 1)
    f = V((.02, .12, 2.66)); B = "a4602f"; b = [ball(.135, tuple(f+V((0, .02, .15))), lambda p, n: col("f3e2c0" if n.y < -.35 and n.z < .75 else B), (.85, 1.0, 1.35), 2, rot=(-18, 0, 0)), ball(.092, tuple(f+V((0, -.05, .37))), lambda p, n: col("f3e2c0") if n.y < -.55 and n.z < .3 else mul(B, .85), detail=2), cone(.035, .10, tuple(f+V((0, -.13, .365))), "gold", 5, rot=(112, 0, 0), bevel=0)]          # the falcon looks at the player
    b += [ball(.018, tuple(f+V((s*.052, -.115, .40))), "1c1412", detail=1) for s in (-1, 1)]+[tube([f+V((s*.05, 0, .06)), f+V((s*.05, -.02, -.02))], .020, "gold", 5) for s in (-1, 1)]; mb = MB()
    for s in (-1, 0, 1): mb.face([f+V(p) for p in ((s*.05-.03, .13, .10), (s*.05+.03, .13, .10), (s*.11+.035, .40, -.06), (s*.11-.035, .40, -.06))], [mul(B, .8), mul(B, .8), "f3e2c0", "f3e2c0"], UP)
    b.append(mb.obj()); body = join(b, "Falcon"); pivot(body, f); keys = {}
    for s, n in ((-1, "WingL"), (1, "WingR")):          # long pointed wings, a pale bar along each
        mb = MB(); h = f+V((s*.08, .02, .25)); X = [(0, -.05, .15), (.16, -.09, .20), (.34, -.06, .19), (.55, .08, .10), (.68, .22, .03)]
        for u in (1, -1):
            for (x0, y0, w0), (x1, y1, w1) in zip(X, X[1:]): q = lambda x, y: h+V((s*x, y, .05*math.sin(x*3)+u*.006)); mb.face((q(x0, y0), q(x1, y1), q(x1, y1+w1*.45), q(x0, y0+w0*.45)), mul(B, 1.15 if u > 0 else .9), UP*u); mb.face((q(x0, y0+w0*.45), q(x1, y1+w1*.45), q(x1, y1+w1), q(x0, y0+w0)), ["e9cf9c", "e9cf9c", "5f3820", "5f3820"], UP*u)
        o = mb.obj(name=n); pivot(o, h); parent(o, body); k = lambda a, z: (0, -s*a, s*z); keys[o] = {"rot": [(0, k(-16, -62)), (1.9, k(-16, -62)), (2.3, k(38, 0)), (2.55, k(-20, 0)), (2.8, k(36, 0)), (3.05, k(-18, 0)), (3.3, k(30, 0)), (3.8, k(-16, -62)), (6.0, k(-16, -62))]}
    keys[body] = {"rot": [(0, (0, 0, -16)), (.9, (0, 0, -16)), (1.2, (0, 0, 14)), (3.9, (0, 0, 14)), (4.2, (0, 0, -16)), (6.0, (0, 0, -16))]}; return ("idle", 6.0, keys)
# ------------------------------------------------------------------ watch
@site("watch", ao=.5)
def _():
    W = dict(c="9aa08a", low="747a66"); w = round_wall(.60, .50, 0, 1.45, 7, 9, 2, .05, holes=[(255, 285, .55)], **W); R = random.Random(4)
    for i in range(12):          # it broke off slantwise: high behind, gone toward the player
        a = 30*i+8; up = max(0, math.sin(math.radians(a)))*3.4+max(0, math.cos(math.radians(a-150)))*.9
        for k in range(int(round(up))): hewn(.255, .19, .20+R.uniform(-.02, .03), tuple(ca(a+(12 if k % 2 else 0), .475-.012*k, 1.44+.20*k)), W["c"], (0, 0, a+90+R.uniform(-4, 4)), .07, .95, .03, 20*i+k)
    lathe([(0, 1.452), (.40, 1.452)], color="6b4527", sides=16, bevel=0)
    for i in range(5): place(plank(.80-.13*abs(i-2)**1.4, .165, .03, seed=i, nails=0), (-.34+.17*i, 0, 1.45), (0, 0, 90))
    sk = Skin([w]); at_ang(door(.26, .42, seed=2), .575, 270, 0); ivy(sk, [(318, .05), (324, .4), (312, .8), (318, 1.25)], 60, .075, seed=3); ivy(sk, [(222, .05), (228, .35), (238, .7), (246, 1.05), (252, 1.35)], 60, .075, seed=9); crack(sk, sk.at(232, 1.35), l=.55, w=.03, seed=2); against(window(.09, .24, glow="window"), sk.at(212, .78))
    at = V((0, -.05, 1.48))          # the fire in its iron basket
    for a in (30, 150, 270): beam(tuple(at+ca(a, .17)), tuple(at+ca(a, .05, .26)), .035, None, "iron", cuts=0, rings=False)
    place(lathe([(.10, 0), (.19, .05), (.23, .16), (.20, .16), (.16, .08), (0, .06)], color="iron", sides=10, bevel=0, kind="metal"), tuple(at+UP*.24)); keys = {}; base = empty("Fire", tuple(at+UP*.34))
    for i, (x, y, r, h) in enumerate(((0, 0, .125, .46), (-.09, .02, .08, .30), (.09, -.02, .08, .27), (.01, -.10, .07, .22))):
        o = pivot(lathe([(r*.55, 0), (r, h*.24), (r*.55, h*.62), (0, h)], (at.x+x, at.y+y, at.z+.33), "ice", 6, bevel=0, kind="glow_mana" if i else "glow_frost"), at+V((x, y, .33))); o.name = "Flame%d" % i; parent(o, base); keys[o] = {"scale": [(t*.2, (1+.10*math.sin(t*2.1+i), 1+.10*math.cos(t*1.7+i), 1+.22*math.sin(2*math.pi*t/10*(2+i % 2)+i*1.7))) for t in range(10)]+[(2.0, (1+.10*math.sin(i), 1+.10*math.cos(i), 1+.22*math.sin(i*1.7)))]}
    for i, (a, r, s) in enumerate(((236, .80, .24), (300, .78, .20), (316, .86, .13), (222, .70, .15))): hewn(s*1.3, s, s*.8, tuple(ca(a, r)), W["c"], (8*i-9, 6, 40*i), .12, .9, .03, i+70)          # what fell down
    return ("idle", 2.0, keys)
# ------------------------------------------------------------------ anvil
@site("anvil", ao=.5)
def _():
    T = 30; IR = "5a6070"; o = []; k = lambda p, n: mix(IR, "c8d2e0", .55) if n.z > .75 else mul(IR, 1.25) if n.z > .3 else mul(IR, .72) if n.z < -.3 else col(IR)
    o += [hewn(1.0, .92, .22, (-.62, 0, 0), SAND, (0, 0, 2), .04, .95, .05, 1), hewn(.98, .90, .20, (.42, .01, 0), "cfc0a8", (0, 0, -2), .04, .95, .05, 2)]          # two flat stones under it
    o += [cbox((1.35, .74, .17), (-.08, 0, .20), k, ch=.04, taper=.93, kind="metal"), cbox((.98, .52, .16), (-.08, 0, .36), k, ch=.03, taper=.74, kind="metal"), cbox((.66, .37, .22), (-.08, 0, .51), k, ch=.02, taper=1.04, kind="metal"), cbox((.76, .42, .13), (-.08, 0, .70), k, ch=.02, taper=1.42, kind="metal"), cbox((1.42, .62, .27), (-.18, 0, .82), k, ch=.035, kind="metal")]
    o.append(tube([(.50, 0, .93), (.72, 0, .955), (.98, 0, .985), (1.22, 0, 1.03), (1.42, 0, 1.10)], [.235, .215, .16, .09, .0], mul(IR, 1.2), 10, "metal")); o.append(cbox((.10, .10, .012), (-.74, .16, 1.086), "17181d", ch=0)); o += [cbox((1.44, .025, .05), (-.18, s*.315, .93), "gold", ch=.008, kind="metal") for s in (-1, 1)]          # its horn, the square hole, a gold line
    o.append(place(cbox((.92, .15, .11), (0, 0, 0), "ff8a2a", ch=.02, kind="glow_ember"), (-.10, -.04, 1.09), (0, 0, 14))); o.append(place(cbox((.36, .152, .112), (0, 0, 0), "gold", ch=.02, kind="glow_eye"), (-.10-.27*math.cos(math.radians(14)), -.04-.27*math.sin(math.radians(14)), 1.092), (0, 0, 14)))          # a bar that has never grown cold
    h = [tube([(0, 0, 0), (0, 0, 1.18)], [.058, .050], "8a5a34", 8), cbox((.74, .36, .36), (0, 0, 1.02), lambda p, n: mix("8f98a8", "e6edf6", .5) if n.z > .5 else mul("8f98a8", .8) if n.z < -.3 else col("8f98a8"), ch=.05, kind="metal")]+[cbox((.08, .39, .39), (s*.27, 0, 1.005), "gold", ch=.03, kind="metal") for s in (-1, 1)]+[lash((0, 0, z), (0, 0, 1), .060, 4, .024) for z in (.12, .30)]
    o.append(place(join(h, "hammer"), (-.62, -.33, 1.37), (160, 0, 6)))          # the hammer leans on it, its head on the ground, so that the anvil stays whole to the eye
    for x in o: place(x, (0, 0, 0), (0, 0, T))
# ------------------------------------------------------------------ star
@site("star", ao=.45)
def _():
    R = random.Random(6); mb = MB(); n = 26; J = [R.uniform(.93, 1.07) for _ in range(n)]; Z = ((.0, .015, "4a3a38"), (.42, .02, "57443d"), (.70, .06, "6d5546"), (.90, .17, "8d7058"), (1.02, .20, "b2946c"), (1.17, -.02, "9d8c5a")); P = lambda k, i: ca(360*i/n, Z[k][0]*(J[i % n] if k > 1 else 1), Z[k][1]*(1+(J[i % n]-1)*4 if k in (3, 4) else 1))          # thrown-up earth round a dark hollow
    for k in range(len(Z)-1):
        for i in range(n): mb.face((P(k+1, i), P(k+1, i+1), P(k, i+1), P(k, i)), [Z[k+1][2], Z[k+1][2], Z[k][2], Z[k][2]], UP)
    mb.obj(name="crater")
    for i in range(11): a = 360*i/11+R.uniform(-9, 9); s = R.uniform(.17, .29); o = hewn(s*1.25, s*.85, s*.7, (0, 0, -.03), R.choice((GREY, "8d8b91", "b0a294")), (0, -26+R.uniform(-8, 8), 0), .13, .8, .03, i); place(o, tuple(ca(a, .99, .10)), (0, 0, a))          # slabs that it pushed out
    mb = MB()
    for i in range(7):          # cracks still aglow
        a = 360*i/7+R.uniform(-12, 12); p = ca(a, .30, .034); d = ca(a); s = V((-d.y, d.x, 0)); q = p+d*.24+s*R.uniform(-.05, .05); e = p+d*R.uniform(.42, .5)+s*R.uniform(-.1, .1)+UP*.045; mb.face((p-s*.036, p+s*.036, q+s*.022+UP*.01, q-s*.022+UP*.01), "gold", UP); mb.face((q-s*.022+UP*.01, q+s*.022+UP*.01, e), "gold", UP)
    mb.obj("glow_eye"); S = MB(); N = 10; r0, r1, d = .88, .37, .27; Q = [V((math.sin(math.pi*i/5)*(r1 if i % 2 else r0), 0, math.cos(math.pi*i/5)*(r1 if i % 2 else r0))) for i in range(N)]          # the star itself, one point deep in the ground
    for y in (1, -1):
        for i in range(N): a, b = Q[i], Q[(i+1) % N]; S.face((a, b, V((0, y*d, 0))), [mix("ffd768", "fff6d8", .55), mix("ffd768", "fff6d8", .35), "fff3c4"] if (i % 2 == 0) == (y > 0) else ["f2b23a", "e79a2c", "ffcf62"], (a+b)/2+V((0, y, 0)))
    st = join([spare(S.obj())], "star"); g = MB()
    for y in (1, -1):
        for i in range(0, N, 2): u = Q[i].normalized(); s = V((u.z, 0, -u.x))*.020; c = V((0, y*(d+.008), 0)); t = Q[i]*.80+V((0, y*(d*.2+.012), 0)); g.face((c-s, c+s, t), "gold", V((0, y, 0)))
    gl = g.obj("glow_eye"); [place(o, (0, .06, .60), (-34, 13, -9)) for o in (st, gl)]
# ------------------------------------------------------------------ flag
FLAGS = {"flag": ("eba72a", "fff1cc"), "flag_marshal": ("2f62d8", "ffd873"), "flag_thane": ("c8281e", "ffcf62"), "flag_tollkeeper": ("3a2c58", "d9d2ea"), "flag_admiral": ("17808a", "f2e6c8"), "flag_druid": ("5f8f2f", "f3e3b0")}          # his own colours, as the pennants of his towers; the first for whoever has none yet
def flag(c, trim):
    hewn(.28, .26, .14, (0, 0, -.02), SAND, seed=3); p = join([tube([(0, 0, 0), (0, 0, 2.28)], [.050, .036], "8a5a34", 7), gem(.080, .22, (0, 0, 2.39), kind="metal", color="gold"), torus(.050, .017, (0, 0, 2.25), seg=10, sides=5)], "Pole")
    a, keys = pennant((.03, 0, 1.94), 1.12, .58, 4, p, c=c, trim=trim, T=2.4); return ("idle", 2.4, keys)
for n_, q_ in FLAGS.items(): site(n_, ao=.3)(lambda q=q_: flag(*q))
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(SITE)); VIEW = {"garden": ((0, 0, .2), 5.6), "armory": ((0, .1, .5), 7.2), "falcons": ((0, 0, 1.45), 6.6), "watch": ((0, 0, 1.1), 5.8), "anvil": ((0, 0, .5), 5.2), "star": ((0, 0, .4), 5.4), **{n: ((.2, 0, 1.1), 5.0) for n in FLAGS}}
    for n in only:
        reset(); RND.seed(7); f, kw = SITE[n]; k = f()
        shade_scene(reach=.8, ao=kw.get("ao", .5))
        if k: clip(k[0], k[1], k[2], loop=True)
        else: join([o for o in bpy.context.scene.objects if o.type == "MESH"], "Site")
        if "--shots" in sys.argv: pose("idle", 2.3) if k else None; t, d = VIEW[n]; shot("site_"+n, t, d, 0, 48, (640, 560), ground=False); pose(None)
        export("wonders", "site_"+n)
