"""Three shared towers of no people in particular: honest oak, rope, stone and cream cloth. Foragers' Hut, Barrel Ramp, Long Parapet.
    python art/build.py sw9.py [--only=foragers_hut,barrel_ramp,proj_barrel,long_parapet]     the towers and what flies
    python art/build.py trim_a.py --only=foragers_hut                                         their upgrade parts (TRIMS below)
    python art/build.py look.py --out=x "--put=barrel_ramp@0,0+3^aba" --anim=fire --times=0,.2,.4,.5,.9
Everything is made facing +Y at the origin and then turned and set down (put), what moves too: spin() gives the turning of a part that was set down askew."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big
import units as U
OAK, OAKD, OAKL = "8f5e35", "664226", "c08c55"; STRAW = ("d9ae5c", "cc9c4a", "e4bf74", "c2914a"); CREAM, HEM = "f1e6cd", "c9a064"; WICK = "c8965a"; DARK = "3a2516"
STONE = dict(c="b3aca2", low="8a837a"); IRON = lambda p, n: mul("4c4f5a", 1.7 if n.z > .55 else 1.1 if n.z > .1 else .75)
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
ease = lambda a, b, t: (lambda x: x*x*(3-2*x))(max(0.0, min(1.0, (t-a)/(b-a))))
def put(L, at=(0, 0, 0), rot=(0, 0, 0), k=1.0): return [place(o, at, rot, k) for o in L if o]
def joint_(L, name, at, par=None):
    o = join([x for x in L if x], name); pivot(o, at); return parent(o, par) if par else o
def spin(h, A):
    """Turning by the angles A round the side-to-side axis of something that was set down turned by h degrees round Z: degrees for clip(), without jumps."""
    out, e = [], Euler((0, 0, 0)); Z, W = Matrix.Rotation(math.radians(h), 3, "Z"), Matrix.Rotation(math.radians(-h), 3, "Z")
    for a in A: e = (Z @ Matrix.Rotation(math.radians(a), 3, "X") @ W).to_euler("XYZ", e); out.append(tuple(math.degrees(x) for x in e))
    return out
n_of = lambda o: (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(n_of(c) for c in o.children)
def note(name, foot, lv, muz): print("NOTE", name, tris(), "triangles; Foot", n_of(foot), "Lv2+3", n_of(lv), "Muzzle (Blender)", tuple(round(x, 3) for x in muz))
flag = lambda at, l, h, par, name="Pennant", ang=0, ph=0.0: pennant(at, l, h, 3, par, name, c=CREAM, trim=HEM, ang=ang, ph=ph)
lit = lambda c, a=1.2, b=.86: (lambda p, n: mul(c, a if n.z > .25 else b))
def pole(a, b, r=.026, c=OAKL, r2=None): return tube([a, b], [r, r*.8 if r2 is None else r2], lit(c), 6)
# ================================================================ straw and wicker
def thatch(R0, z, h, tiers=3, n=16, top=.05, seed=1, at=(0, 0), curve=1.15, skip=None):
    """A round roof of straw: ragged skirts, one over the other, light at the tips."""
    R = random.Random(seed); mb = MB(); rad = lambda t: top+(R0-top)*max(0, 1-t)**curve; C = V((*at, 0))
    for i in range(tiers):
        ta, tb = i/tiers, min(1, (i+1.35)/tiers); m = max(8, round(n*(.42+.58*rad(ta)/R0)))
        for j in range(m):
            a0, a1 = 360*(j+.5*(i % 2)+R.uniform(-.06, .06)-.09)/m, 360*(j+1+.5*(i % 2)+R.uniform(-.06, .06)+.09)/m; c = tone(R.choice(STRAW), .07, .5, R); d = R.uniform(-.018, .028); q = .035+R.uniform(0, .014); r, s = rad(ta)+q, rad(tb); za, zb = z+h*ta-d, z+h*tb
            A, B, D, E, M = C+hx(r, a0, za), C+hx(r, a1, za+R.uniform(-.01, .01)), C+hx(s, a1, zb), C+hx(s, a0, zb), C+hx(r+.012, (a0+a1)/2, za-.028); o = hx(1, (a0+a1)/2, .6); hi, lo = mul(c, 1.16), mul(c, .70)
            mb.face((A, M, B, D, E), [hi, hi, hi, lo, lo], o); k = [C+hx(r-.075, a, za-.012) for a in (a0, a1)]; mb.face((A, M, B, k[1], k[0]), mul(c, .42), -UP)
            for g in (.3, .68): p, w = (A.lerp(B, g), E.lerp(D, g)); s_ = (B-A)*.022; mb.face((p-s_+o*.004, p+s_+o*.004, p.lerp(w, .62)+o*.004), mul(c, .62), o)          # a few dark stalks
    return spare(mb.obj(name="thatch"))
def wicker(prof, n, rows, c=WICK, bulge=.010, seed=1):
    """A woven wall: withies over and under in turn. prof = [(radius, z), ...]"""
    R = random.Random(seed); mb = MB(); z0, z1 = prof[0][1], prof[-1][1]; rr = lambda z: float(np.interp(z, [p[1] for p in prof], [p[0] for p in prof]))
    for j in range(rows):
        a, b = z0+(z1-z0)*j/rows, z0+(z1-z0)*(j+1)/rows
        for i in range(n):
            t0, t1 = 360*i/n, 360*(i+1)/n; over = (i+j) % 2; cc = tone(mul(c, 1.14 if over else .74), .07, .6, R); e = bulge if over else 0; tm = (t0+t1)/2
            if bulge: M0, M1 = hx(rr(a)+e, tm, a), hx(rr(b)+e, tm, b); mb.face((hx(rr(a), t0, a), M0, M1, hx(rr(b), t0, b)), [mul(cc, .8), mul(cc, .86), mul(cc, 1.12), cc], hx(1, tm)); mb.face((M0, hx(rr(a), t1, a), hx(rr(b), t1, b), M1), [mul(cc, .86), mul(cc, .8), cc, mul(cc, 1.12)], hx(1, tm))
            else: mb.face((hx(rr(a), t0, a), hx(rr(a), t1, a), hx(rr(b), t1, b), hx(rr(b), t0, b)), [mul(cc, .84), mul(cc, .84), mul(cc, 1.08), mul(cc, 1.08)], hx(1, tm))
    return mb.obj(name="wicker")
def basket(r=.18, h=.23, n=12, rows=4, ears=True, fill=DARK, seed=1, spread=.70):
    """A round basket on z=0, a rope-thick rim, two ears."""
    b = [wicker([(r*spread, 0), (r*(spread+.22), h*.45), (r, h)], n, rows, bulge=0, seed=seed), torus(r, r*.12, (0, 0, h), "dcb27a", seg=n, sides=5, kind="vc"), lathe([(r*.93, h*.80), (0, h*.82)], color=fill, sides=n, bevel=0)]
    if ears: b += [tube([(s*r*.98, -r*.34, h), (s*r*1.12, -r*.22, h+r*.42), (s*r*1.12, r*.22, h+r*.42), (s*r*.98, r*.34, h)], [r*.10]*4, "b07c44", 5) for s in (-1, 1)]
    return b
def logs(r, h, seed=1):
    """Split logs standing in a basket of radius r whose rim is at z=0."""
    R = random.Random(seed); b = []
    for i in range(6): a = 60*i+R.uniform(-12, 12); p = hx(r*(.52 if i else .05), a, -h*.4); d = (hx(.30, a)+UP).normalized() if i else UP; q = r*R.uniform(.30, .36); b.append(aim(cyl(q, h*R.uniform(1.15, 1.6), color=lambda p_, n_: mix("ecc78c", "wood_light", .15) if n_.z > .7 else mul("8a5a35", 1.15 if n_.y < 0 else .85), sides=7, bevel=0, spin=R.random()), p, d))
    return b
def rocks(r, h, seed=1):
    R = random.Random(seed); return [ball(r*q, hx(r*d, a, z*h), lambda p, n: mul("a9a7ad", 1.22 if n.z > .45 else .92 if n.z > -.1 else .7), (1, .9, .85), 1, .30, seed+i, rot=(0, 0, 50*i)) for i, (a, d, z, q) in enumerate(((20, .46, .10, .52), (140, .48, .08, .50), (262, .46, .10, .52), (80, .10, .50, .48)))]
def sheaf(r, h, seed=1, n=12):
    """Wheat standing in a basket: stalks that lean outward, each with a fat ear."""
    R = random.Random(seed); b = []; mb = MB()
    for i in range(n):
        a = 360*i/(n-3)+R.uniform(-10, 10) if i < n-3 else 120*i; o = .80 if i < n-3 else .22; p, q = hx(r*o*.6, a, -h*.3), hx(r*(o+.38), a, h*R.uniform(.95, 1.25)*(1 if o > .5 else 1.22)); d = (q-p).normalized(); s = d.cross(hx(1, a+20)).normalized(); u = s.cross(d); w = r*.17
        for v in (s, u): mb.face((p-v*w*.3, p+v*w*.3, q+v*w*.3, q-v*w*.3), "d9a93e", hx(1, a)); mb.face((p+v*w*.3, p-v*w*.3, q-v*w*.3, q+v*w*.3), "c8952f", -hx(1, a))
        b.append(aim(lathe([(0, 0), (w*1.25, w*1.4), (w*1.0, w*3.4), (0, w*5.6)], color=lambda p_, n_: mul("f0c04c", 1.12 if n_.z > .0 else .84), sides=5, bevel=0, spin=R.random()), q-d*w, d))
    return b+[mb.obj()]
# ================================================================ a person of no people in particular
def folk(vest="8a5a38", shirt=CREAM, legs="6d5844", hat="straw", hair="7b4a25", basket_=False):
    """.64 tall, facing +Y, feet at the origin. Returns (legs, what bends at the hip z=.22). The arms are not on: sleeve()."""
    g = []
    for s in (-1, 1): g += [tube([(s*.055, 0, .24), (s*.060, 0, .05)], [.055, .044], legs, 6), U.bx((.085, .145, .065), (s*.062, .022, 0), "4a2f1d", bevel=.016, taper=(.85, .8))]
    t = [lathe([(.098, .19), (.112, .21), (.118, .27), (.108, .37), (.070, .425), (0, .43)], color=lambda p, n: mul(vest, 1.2 if n.z > .4 else .95+.5*(p.z-.3)), sides=10, bevel=0), lathe([(.120, .255), (.124, .265), (.124, .285), (.118, .295)], color="4a2f1d", sides=10, bevel=0)]
    t += [place(torus(.066, .024, color=shirt, seg=9, sides=4, kind="vc"), (0, .005, .428)), ball(.080, (0, .010, .50), "skin", (.95, .95, 1.05), 1), U.bx((.024, .028, .028), (0, .080, .482), mix("skin", "d9765a", .4), bevel=0), ball(.078, (0, -.012, .515), hair, (1.04, 1.0, .95), 1)]
    if hat == "straw": t += [lathe([(.165, .535), (.172, .543), (.088, .562), (.082, .610), (.050, .640), (0, .645)], color=lambda p, n: mul("e4bf74", 1.12 if n.z > .3 else .82), sides=12, bevel=0), lathe([(.090, .560), (.086, .580)], color="a5543a", sides=12, bevel=0)]
    if hat == "cap": t += [lathe([(.088, .530), (.096, .545), (.090, .590), (.045, .625), (0, .630)], color=lambda p, n: mul(vest, 1.35 if n.z > .4 else 1.0), sides=9, bevel=0)]
    return g, t
def sleeve(sh, el, ha, c=CREAM, r=1.0):
    sh, el, ha = V(sh), V(el), V(ha); return [ball(.044*r, sh, c, (1, 1, 1), 1), tube([sh, el, el.lerp(ha, .75)], [.042*r, .038*r, .034*r], lambda p, n: mul(c, 1.05 if n.z > .3 else .86), 6), ball(.036*r, ha, "skin", (1, 1.1, 1), 1)]
def apples(P, r=.036, c="c8442f"): return [ball(r, p, lambda q, n: mul(c, 1.25 if n.z > .4 else .9), (1, 1, .92), 1) for p in P]
# ================================================================ 1  Foragers' Hut: a hut that is a basket itself, baskets at the corners of the hexagon
HUT = V((0, .10, 0)); ZE, RE = .53, .53          # where it stands, height and radius of the eave
SPOT = dict(Wood=180, Wheat=240, Stone=300); MAN = (hx(.70, 2, TOP), 149.0)          # the corners with the three baskets; the forager on the right corner looks at the one with the stones
def forager_house():
    b = [place(wicker([(.385, 0), (.415, .16), (.385, .44)], 18, 6, bulge=.014, seed=3), HUT+UP*TOP), place(lathe([(.45, 0), (.45, .045), (.40, .06)], color=lambda p, n: mul("b5b0aa", 1.1 if n.z > .3 else .85), sides=18, bevel=0), HUT+UP*(TOP-.02))]
    b += [tube([HUT+hx(.405, a, TOP), HUT+hx(.435, a, TOP+.16), HUT+hx(.415, a, ZE+.02)], [.032, .030, .028], lit(OAKD, 1.3, .95), 6) for a in range(0, 360, 60) if a != 270]
    b += [thatch(RE, ZE, .72, 4, 18, .045, 5, HUT[:2]), lathe([(.40, ZE-.02), (.08, ZE+.5)], (HUT.x, HUT.y, 0), DARK, 12, bevel=0)]
    top = HUT+UP*(ZE+.70); b += [place(torus(.062, .022, color=ROPE[0], seg=10, sides=5, kind="vc"), top), place(lathe([(.055, 0), (.050, .05), (.105, .15), (.05, .165), (0, .13)], color=lambda p, n: mul(STRAW[2], 1.1 if n.z > 0 else .75), sides=8, bevel=0), top)]
    # the door to the south, where the player looks: a frame of oak, warm light, a cream curtain drawn to one side
    d = [cprism([(-.115, 0), (.115, 0), (.115, .26), (.06, .335), (-.06, .335), (-.115, .26)], .02, (0, .01, 0), "gold", kind="glow_window")]
    for s in (-1, 1): d += [beam((s*.130, .012, -.01), (s*.130, .012, .27), .055, None, OAK, (0, 1, 0), 1, False, s), beam((s*.135, .012, .25), (s*.045, .012, .36), .05, None, OAK, (0, 1, 0), 0, False, s+3)]
    d += [beam((-.10, .012, .355), (.10, .012, .355), .06, None, OAK, (0, 1, 0), 0, False, 5), place(cloth(.13, .27, CREAM, HEM, .0, .012, False, False, 2), (-.055, .012, .32)), hewn(.30, .12, .05, (0, .07, -.02), "stone", ch=.015, seed=2)]
    b += [at_ang(o, .405, 270, TOP, HUT[:2]) for o in d]
    for a in (212, 328): b += [at_ang(o, .425, a, TOP+.23, HUT[:2]) for o in (place(lathe([(.062, 0), (0, .004)], color="gold", sides=8, bevel=0, kind="glow_window"), rot=(-90, 0, 0)), place(torus(.066, .018, color=OAKL, seg=9, sides=4, kind="vc"), rot=(90, 0, 0)))]
    return b
def foragers_hut():
    foot = pave("dot", hide=lambda x, y: math.hypot(x, y-HUT.y) < .37, front=False); idle, fire = {}, {}; T, TI = 1.8, 2.4; b = forager_house()
    for i, (k, a) in enumerate(SPOT.items()): b += put(basket(.185, .235, seed=i+1), hx(.70, a, TOP), (0, 0, a+90))
    man, h = MAN; g, t = folk(); b += put(g, man, (0, 0, h)); base = strip_down(join(b, "Base"), -.8)
    # ---- what the land brings, a node for each: the game shows what the hexagons beside it hold
    for k, f in (("Wood", logs(.165, .16, 2)), ("Wheat", sheaf(.17, .22, 3)), ("Stone", rocks(.18, .12, 4))):
        p = hx(.70, SPOT[k], TOP+.225); o = joint_(put(f, p), k, p, base); fire[o] = {"scale": [(0, 1), (.80, 1), (.90, (.85, .85, 1.45)), (1.02, (1.10, 1.10, .85)), (1.16, (.97, .97, 1.08)), (1.30, 1)]}
    # ---- the forager, a tall basket on his back; he bows, and all he has found falls out over his head
    hip = man+UP*.22; sl = sleeve((.118, .01, .385), (.165, .05, .27), (.085, .105, .315))+sleeve((-.118, .01, .385), (-.165, .05, .27), (-.085, .105, .315)); K = put(basket(.115, .27, 10, 5, False, "7a4a22", 7, .78), (0, -.185, .235))
    K += [tube([(s*.075, .02, .435), (s*.085, .098, .37), (s*.095, .085, .27), (s*.09, -.09, .26)], [.013]*4, "7a4f30", 4) for s in (-1, 1)]; full = apples([(.045, -.17, .50), (-.045, -.20, .505), (0, -.235, .495), (.0, -.135, .505), (.01, -.185, .54)], .042)
    m = joint_(put(t+sl+K, man, (0, 0, h)), "Forager", hip, base); found = joint_(put(full, man, (0, 0, h)), "Found", man+Matrix.Rotation(math.radians(h), 3, "Z") @ V((0, -.185, .46)), m)
    tt = [i/30 for i in range(0, 55, 2)]; bow = lambda t: 7*ease(0, .22, t)-104*ease(.22, .66, t)+4*math.sin(max(0, min(1, (t-.66)/.4))*math.pi*4)+97*ease(1.10, 1.55, t); fire[m] = {"rot": list(zip(tt, spin(h, [bow(t) for t in tt]))), "loc": [(0, (0, 0, 0)), (.12, (0, 0, .0)), (.22, (0, 0, .02)), (.60, (0, 0, -.015)), (1.10, (0, 0, -.015)), (1.55, (0, 0, 0))]}
    fire[found] = {"scale": [(0, 1), (.56, 1), (.72, .02), (1.55, .02), (1.72, 1.12), (1.8, 1)]}; idle[m] = {"rot": list(zip([TI*k/12 for k in range(13)], spin(h, [2.2*math.sin(2*math.pi*k/12) for k in range(13)])))}
    aimed = hx(.70, SPOT["Stone"], TOP+.33); src = man+Matrix.Rotation(math.radians(h), 3, "Z") @ V((0, .40, .30))
    for i in range(4):          # small in the basket until they fall
        q = hx(.70, SPOT["Stone"], TOP+.09)+hx(.05, 90*i); go = src+V((.05*math.cos(2.2*i), .05*math.sin(2.2*i), .0))-q; o = joint_(apples([q], .042, ("c8442f", "d9763a", "c8442f", "8f5a9c")[i]), "Drop%d" % (i+1), q, base); t0 = .56+.05*i; e = aimed+hx(.07, 90*i)-q-go
        fire[o] = {"scale": [(0, 1), (t0-.16, 1), (t0-.12, .001), (t0-.04, .001), (t0+.03, 1), (t0+.26, 1), (t0+.33, .001), (T-.1, .001), (T, 1)], "loc": [(0, (0, 0, 0)), (t0-.12, (0, 0, 0)), (t0-.04, go), (t0, go)]+[(t0+.30*k/5, go+V((e.x*k/5, e.y*k/5, .10*math.sin(math.pi*k/5)+e.z*(k/5)**2))) for k in range(1, 6)]+[(t0+.34, go+e), (T-.1, (0, 0, 0))]}
    pn, k_ = flag(HUT+V((.012, 0, ZE+1.12)), .34, .15, base, ang=200); idle.update(k_); base = join([base, pole(HUT+UP*(ZE+.70), HUT+UP*(ZE+1.22), .018)], "Base")
    # ---- level 2: a cream awning over the door on two poles, a lantern, strings of onions and maize under the eave. Level 3: a second crown of straw, a window in it, pumpkins at the feet
    L = []; F = [HUT+V((x, -.36, ZE+.17)) for x in (-.25, .25)]+[V((x*1.1, -.70, TOP+.40)) for x in (.25, -.25)]; mb = MB(); N = 6
    for i in range(N): q = lambda u, v: F[0].lerp(F[1], u).lerp(F[3].lerp(F[2], u), v)-UP*.05*math.sin(math.pi*v)*(1 if v < 1 else 0); c = CREAM if i % 2 else HEM; [mb.face((q(i/N, v), q((i+1)/N, v), q((i+1)/N, v+.5), q(i/N, v+.5)), [mul(c, .9), mul(c, .9), c, c], UP) for v in (0, .5)]; a, e = q(i/N, 1), q((i+1)/N, 1); mb.face((a, e, e.lerp(a, .15)-UP*.07, e.lerp(a, .85)-UP*.07), mul(c, .92), (0, -1, .2)); mb.face((a, e, e.lerp(a, .15)-UP*.07, e.lerp(a, .85)-UP*.07), mul(c, .6), (0, 1, 0))
    L += [spare(mb.obj()), beam(F[3]-V((.03, 0, .015)), F[2]+V((.03, 0, -.015)), .035, None, OAK, cuts=0, rings=False)]+[pole((s*.155, -.745, TOP-.02), (s*.235, -.70, TOP+.42), .024) for s in (-1, 1)]
    lv = joint_(L, "Lv2", (0, 0, 0), base); hk = V((0, -.725, TOP+.375)); ln = joint_(put([lantern(1.0)], hk), "Lantern", hk, lv); idle[ln] = {"rot": [(TI*k/8, (7*math.sin(2*math.pi*k/8), 6*math.sin(2*math.pi*k/8+1), 0)) for k in range(9)]}
    Q = [thatch(.30, ZE+.50, .40, 2, 12, .05, 9, HUT[:2])]+[place(o, HUT+V((0, -.335, ZE+.33)), (0, 0, 180)) for o in (cprism([(-.085, 0), (.085, 0), (.085, .10), (0, .18), (-.085, .10)], .18, (0, -.07, 0), OAK), cprism([(-.05, .03), (.05, .03), (.05, .10), (0, .14), (-.05, .10)], .012, (0, .025, 0), "gold", kind="glow_window"))]
    for x, y, r in ((-.075, -.70, .075), (.07, -.71, .062)): Q += [lathe([(r*.3, 0), (r*.9, r*.25), (r, r*.7), (r*.7, r*1.3), (r*.15, r*1.35)], (x, y, TOP-.005), lambda p, n: mul("e08a2c", 1.18 if n.z > .5 else .84 if abs(math.sin(4*math.atan2(n.y, n.x))) < .5 else 1.02), 10, bevel=0), tube([(x, y, TOP+r*1.25), (x+.012, y, TOP+r*1.7)], [r*.17, r*.12], "6d8a3f", 4)]
    l3 = joint_(Q, "Lv3", (0, 0, 0), lv); muz = V((0, -.62, .75)); empty("Muzzle", muz, base)
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); shade_big(reach=.6, ao=.46); note("foragers_hut", foot, lv, muz); export("towers", "foragers_hut")
def forager_trim(T):
    """Step 1 stands on the corner at 120 degrees, step 2 on that at 60, both rise over the eave; step 3 on the roof and between two baskets."""
    m = {}; P, Q = hx(.72, 120, TOP), hx(.72, 60, TOP); R = random.Random(4)
    m["A1"] = put(basket(.20, .30, 12, 5, True, seed=8), P)+put(basket(.17, .28, 11, 5, True, seed=9, spread=.80), P+UP*.27)+put(basket(.14, .24, 10, 4, True, seed=10, spread=.80), P+UP*.51)+put(apples([(.05, .03, .23), (-.05, .04, .23), (0, -.055, .235), (0, .01, .28)], .055), P+UP*.51)
    b = [cbox((.44, .27, .04), (0, 0, .24), OAKL, ch=.01)]+[pole((x, y, 0), (x, y, .25 if y < 0 else .66), .022, OAK, .022) for x in (-.19, .19) for y in (-.10, .10)]; mb = MB()
    for i in range(6):
        c = CREAM if i % 2 else HEM; x0, x1 = -.24+.08*i, -.16+.08*i; mb.face((V((x0, -.13, .57)), V((x1, -.13, .57)), V((x1, .14, .69)), V((x0, .14, .69))), c, UP); mb.face((V((x0, -.13, .57)), V((x1, -.13, .57)), V((x1-.015, -.135, .51)), V((x0+.015, -.135, .51))), mul(c, .9), (0, -1, 0))
    b.append(spare(mb.obj()))
    for x, c in ((-.13, "c0392f"), (0, "5b4a9c"), (.13, "d9772f")): b += [cbox((.115, .17, .055), (x, -.03, .28), OAK, ch=.008)]+[ball(.030, (x+.028*(-1 if i % 2 else 1), -.075+.045*(i//2)+.01*(i % 2), .345), lambda p, n, c=c: mul(c, 1.3 if n.z > .4 else .9), detail=1) for i in range(5)]
    m["B1"] = put(b, P+V((-.03, .0, 0)), (0, 0, -14))
    b = [beam((0, 0, -.02), (0, 0, 1.06), .075, None, OAK, (0, 1, 0), 1, False, 3), place(cone(.07, .09, color=OAKL, sides=4, bevel=0, spin=.5), (0, 0, 1.05))]
    for z, a, c in ((.86, 12, "wood_light"), (.62, 200, CREAM)): b.append(place(cprism([(-.07, 0), (.24, 0), (.33, .075), (.24, .15), (-.07, .15)], .04, color=lambda p, n, c=c: mul(c, 1.05 if abs(n.y) > .5 else .8), ch=.008), (0, -.05 if a < 90 else -.055, z), (0, 0, 0 if a < 90 else 0), (1 if a < 90 else -1, 1, 1)))
    b += [lash((0, 0, .56), UP, .042, 2, .02, 8, True)]+[hewn(.13, .11, .09, hx(.09, a), "stone", (0, 0, a), .08, seed=a) for a in (30, 150, 270)]; m["A2"] = put(b, Q, (0, 0, -8))
    b = [cprism([(-.26, .30), (-.16, .10), (.12, .10), (.20, .30)], .26, color=lambda p, n: mul(OAKL, 1.15 if n.z > .4 else .9 if abs(n.y) > .5 else .8), ch=.012), aim(cyl(.10, .05, color=lambda p, n: mul(OAK, 1.2 if abs(n.y) < .5 else .9), sides=12, bevel=0), (-.27, -.025, .10), (0, 1, 0)), aim(cyl(.035, .08, color="iron", sides=6, bevel=0, kind="metal"), (-.27, -.04, .10), (0, 1, 0))]
    for y in (-.11, .11): b += [tube([(-.30, y*.4, .10), (-.12, y, .16), (.20, y*1.1, .24), (.40, y*1.15, .30)], [.020]*4, lit(OAK), 5), pole((.12, y, .16), (.14, y*1.1, 0), .020, OAK)]
    b += [place(o, (-.04, 0, .30)) for o in rocks(.15, .10, 6)[:2]]+[aim(cyl(.052, .26, color=lambda p, n: col("ecc78c") if abs(n.y) > .7 else mul("8a5a35", 1.2 if n.z > 0 else .9), sides=7, bevel=0), (x, -.13, z), (0, 1, 0)) for x, z in ((.06, .33), (.15, .345), (.105, .425))]+put(sheaf(.09, .20, 5, 9), (-.10, .02, .38)); m["B2"] = put(b, Q+V((.02, .0, 0)), (0, 0, 118), 1.08)
    y = HUT.y+.17; z = 1.33; b = [pole((s*.47, y-.02, ZE-.02), (s*.47, y, z+.06), .028, OAK) for s in (-1, 1)]+[rope((-.47, y, z), (.47, y, z), .035, .012, 7)]+[pole((s*.47, y, z-.30), (s*.20, y-.02, z-.62), .018, OAK) for s in (-1, 1)]
    for i, x in enumerate((-.42, -.27, .27, .42)): c = ("6f9a45", "d9682f", "c8442f", "8fae4e")[i]; b += [aim(lathe([(.018, 0), (.066, .11), (.082, .22), (.03, .33), (0, .335)], color=lambda p, n, c=c: mul(c, 1.2 if n.y < -.2 else .85), sides=7, bevel=0), (x, y-.03, z-.02), (0, -.12, -1)), ball(.022, (x, y, z-.03), ROPE[1], detail=1)]
    m["A3"] = b; c = hx(.755, 210, TOP); b = [pole(hx(.150, a, 0), hx(-.02, a, .50), .018, OAK) for a in (90, 210, 330)]+[lash((0, 0, .47), UP, .03, 2, .018, 7), tube([(0, 0, .47), (0, 0, .33)], [.007, .007], "iron", 4, "metal")]
    b += [lathe([(0, .13), (.07, .14), (.105, .20), (.100, .26), (.085, .29), (.100, .305), (.075, .300)], color=IRON, sides=10, bevel=0, kind="metal"), lathe([(.080, .285), (0, .292)], color="c98a4a", sides=9, bevel=0)]+[lathe([(r, 0), (r*.7, h*.5), (0, h)], hx(d, a, .02), "gold", 5, bevel=0, kind=k) for r, h, d, a, k in ((.045, .13, 0, 0, "glow_fire"), (.03, .09, .05, 60, "glow_ember"), (.03, .09, .05, 200, "glow_window"))]
    b += [aim(cyl(.022, .16, color="6b4527", sides=5, bevel=0), hx(.09, a, .018), hx(-1, a, .1)) for a in (20, 140, 260)]; m["B3"] = put(b, c); return m
# ================================================================ 2  Barrel Ramp: two hexagons long, the stack on the high one, the lip on the low one
HR = 60; ZR = Matrix.Rotation(math.radians(HR), 3, "Z"); gv = lambda v: ZR @ V(v); gg = lambda L: put(L, (0, 0, 0), (0, 0, HR))          # made along +Y, turned to look north-west: from (1,0) to (0,0)
RB, LB = .27, .64; TAN = .38; YL, ZL = 1.12, .36; TH = math.atan(TAN); SL = V((0, math.cos(TH), -math.sin(TH))); NR = V((0, math.sin(TH), math.cos(TH)))          # a barrel's radius and length; the slope, where it ends and how high
surf = lambda y: ZL+TAN*(YL-y) if y < YL else ZL-.035*(y-YL)/.42
seat = lambda y: V((0, y, surf(y)))+(NR if y < YL else UP)*RB          # the middle of a barrel that lies at y
PITCH_ = RB*2+.012; Y0 = -.10
def cask(r=RB, l=LB, c=("b5814c", "a8743f", "c08c55"), seed=1, n=10, bands=True):
    """A closed barrel lying along X, its middle at the origin. ~260 triangles."""
    R = random.Random(seed); mb, mt = MB(), MB(); P = [(.80, -.5), (.935, -.30), (1, 0), (.935, .30), (.80, .5)]; q = lambda i, k, d=0.0: V((k[1]*l, (r*k[0]+d)*math.cos(2*math.pi*i/n), (r*k[0]+d)*math.sin(2*math.pi*i/n)))
    for i in range(n):
        cc = tone(R.choice(c), .10, .6, R); o = q(i+.5, (1, 0))
        for a, b in zip(P, P[1:]): cc = tone("eaddb9", .05, .1, R) if abs(a[1])+abs(b[1]) < .4 else cc; mb.face((q(i, a), q(i+1, a), q(i+1, b), q(i, b)), [mul(cc, .82 if abs(k[1]) > .4 else 1.05) for k in (a, a, b, b)], o)
        for s in (-1, 1):
            e = (.80, .5*s); I = (.66, .5*s); D_ = (.66, .455*s); mb.face((q(i, e), q(i+1, e), q(i+1, I), q(i, I)), mul(cc, 1.25), (s, 0, 0)); mb.face((q(i, I), q(i+1, I), q(i+1, D_), q(i, D_)), mul(cc, .5), -o)
        for a, b, ka, kb in ((-.44, -.35, .845, .905), (-.22, -.13, .96, .985), (.13, .22, .985, .96), (.35, .44, .905, .845)) if bands else (): mt.face((q(i, (ka, a), .010), q(i+1, (ka, a), .010), q(i+1, (kb, b), .010), q(i, (kb, b), .010)), mul("5a5d69", 1.15 if i % 2 else .95), o)
    for s in (-1, 1): mb.face([q(i, (.66, .455*s)) for i in range(n)], mul(c[0], .78), (s, 0, 0)); mb.face([V((s*l*.456, y, z)) for y, z in ((-r*.05, -r*.6), (r*.05, -r*.6), (r*.05, r*.6), (-r*.05, r*.6))], mul(c[0], .45), (s, 0, 0))
    return [mb.obj()]+([mt.obj("metal")] if bands else [])
def deck(x0, x1, n, P, c=("c08c55", "b27d48", "a8743f"), seed=1, th=.05):
    """Long boards that follow the line P = [(y, z), ...]: each its own shade, a dark seam between two."""
    R = random.Random(seed); mb = MB(); w = (x1-x0)/n
    for i in range(n):
        a, b = x0+w*i+.006, x0+w*(i+1)-.006; cc = tone(R.choice(c), .08, .6, R); d = R.uniform(-.006, .006)
        for (y0, z0), (y1, z1) in zip(P, P[1:]):
            m = 1 if y1-y0 < .6 else 2
            for k in range(m): u, v = k/m, (k+1)/m; A, B = (y0+(y1-y0)*u, z0+(z1-z0)*u+d), (y0+(y1-y0)*v, z0+(z1-z0)*v+d); mb.face((V((a, *A)), V((b, *A)), V((b, *B)), V((a, *B))), [mul(cc, 1.05), mul(cc, .94), mul(cc, .94), mul(cc, 1.05)], UP)
            for g in (.3, .72): x = a+(b-a)*g; q = R.uniform(.05, .3); f = lambda t, e: V((x+e, y0+(y1-y0)*t, z0+(z1-z0)*t+d+.003)); mb.face((f(q, 0), f(q+.3, -.007), f(min(.97, q+.6), 0), f(q+.3, .007)), mul(cc, .55), UP)
        for (y, z), o in ((P[0], -1), (P[-1], 1)): mb.face((V((a, y, z+d)), V((b, y, z+d)), V((b, y, z+d-th)), V((a, y, z+d-th))), mix(cc, "wood_light", .7), (0, o, 0))
    for (y0, z0), (y1, z1) in zip(P, P[1:]):
        mb.face((V((x0, y0, z0-.012)), V((x1, y0, z0-.012)), V((x1, y1, z1-.012)), V((x0, y1, z1-.012))), DARK, UP); mb.face((V((x0, y0, z0-th)), V((x1, y0, z0-th)), V((x1, y1, z1-th)), V((x0, y1, z1-th))), mul(OAKD, .7), -UP)
        for s, x in ((-1, x0), (1, x1)): mb.face((V((x, y0, z0)), V((x, y1, z1)), V((x, y1, z1-th)), V((x, y0, z0-th))), OAKD, (s, 0, 0))
    return mb.obj(name="deck")
def barrel_ramp():
    inv = ZR.transposed(); foot = pave("barrel_ramp", hide=lambda x, y: (lambda p: abs(p.x) < .66 and -.10 < p.y < 1.46)(inv @ V((x, y, 0))), front=False); idle, fire = {}, {}; T, TI, TR = 1.7, 2.4, .50; b = []; YB = -1.50; W = .385
    # ---- the slope: boards, two rails, an iron lip, two painted arrows that say where it goes
    b += [deck(-W, W, 5, [(YB, surf(YB)), (YL, ZL), (1.55, surf(1.55))], seed=3), cbox((2*W+.02, .09, .055), (0, 1.55, surf(1.55)-.045), IRON, ch=.012, kind="metal")]
    for s in (-1, 1):
        x = s*(W+.055); b += [beam((x, YB-.04, surf(YB-.04)+.03), (x, YL, ZL+.03), .11, .20, OAK, cuts=1, rings=False, seed=s+3), beam((x, YL-.03, ZL+.02), (x, 1.56, surf(1.55)+.015), .11, .17, OAK, cuts=0, rings=False, seed=s+8), strap((x, YL-.02, ZL+.03), SL, .11, .20, .06)]
    mb = MB()
    for y in (.52, .86):
        q = lambda x, y_: V((x, y_, surf(y_)+.009))
        for s in (-1, 1): mb.face((q(0, y+.20), q(s*.25, y-.02), q(s*.25, y-.13), q(0, y+.09)), CREAM, UP)
    b.append(mb.obj())
    # ---- the high end: legs that spread to the corners of the hexagon, crossed braces, feet of stone, a board that ends the row
    for s in (-1, 1):
        for y, X, Y, w in ((-1.36, .56, -1.47, .12), (-.87, .80, -.87, .14), (-.30, .60, -.24, .12)):
            top = V((s*(W+.06), y, surf(y)-.05)); ft = V((s*X, Y, TOP+.06)); b += [beam(ft, top, w, None, OAK, (0, 1, 0), 0, False, int(9*y)+s), hewn(.27, .27, .13, (s*X, Y, TOP-.02), "b3aca2", (0, 0, 20*y), .07, seed=int(20*Y)+s, ch=.025)]
        b += [beam((s*.545, -1.45, .34), (s*.50, -.36, .86), .07, None, OAKD, (1, 0, 0), 0, False, s), beam((s*.525, -1.42, .95), (s*.585, -.30, .32), .07, None, OAKD, (1, 0, 0), 0, False, s+4)]
    for y in (-1.40, -.32): b.append(beam((-.56, y, surf(y)-.36), (.56, y, surf(y)-.36), .09, None, OAKD, cuts=0, rings=False, seed=int(y*7)))
    b += [place(plank(2*W+.10, .30, .05, OAKL, 1, 2, 5), (0, YB+.015, surf(YB)+.12), (90, 0, 0)), beam((-W-.12, YB, surf(YB)+.29), (W+.12, YB, surf(YB)+.29), .08, None, OAKD, cuts=0, rings=False, seed=6)]
    # ---- the low end: a wedge of boards shored up with stones out to the corners of its hexagon
    b.append(place(cprism([(-.09, TOP-.02), (1.50, TOP-.02), (1.50, surf(1.5)-.05), (YL, ZL-.05), (-.09, surf(-.09)-.05)], 2*W+.04, color=lambda p, n: mul(OAKD, .9)), rot=(0, 0, 90)))
    for s in (-1, 1):
        for i, (x, y, w, d, h) in enumerate(((.60, .28, .30, .30, .34), (.70, .60, .40, .32, .30), (.62, .60, .22, .24, .44), (.715, .93, .44, .32, .26), (.60, .95, .20, .24, .33), (.66, 1.24, .34, .28, .19), (.575, 1.46, .20, .18, .13))): b.append(hewn(w, d, h, (s*x, y, TOP-.02), "b9b2a8" if i % 2 else "a69f95", (0, 0, s*(-14 if y > 1.1 else 12 if y < .5 else 3)), .07, .9, .03, seed=i+10*s))
    # ---- the posts of the gate
    YG = Y0+RB+.13; ZG = surf(YG)+.60
    for s in (-1, 1): b += [beam((s*(W+.13), YG, TOP), (s*(W+.13), YG, ZG+.10), .11, None, OAK, (0, 1, 0), 0, False, s+12), aim(cyl(.05, .07, color=IRON, sides=8, bevel=0, kind="metal"), (s*(W+.175), YG, ZG), (s, 0, 0))]
    b.append(pole((W+.13, YB, surf(YB)+.2), (W+.13, YB, surf(YB)+1.35), .024)); base = strip_down(join(gg(b), "Base"), -.8); pn, k_ = flag(gv((W+.13, YB, surf(YB)+1.24)), .44, .17, base, ang=-20); idle.update(k_)
    gate = [beam((-W-.02, 0, -.555), (W+.02, 0, -.555), .085, None, OAKL, cuts=0, rings=False, seed=4), strap((0, 0, -.555), (1, 0, 0), .085, .085, .10)]+[beam((s*(W-.02), 0, -.60), (s*(W-.02), 0, .04), .06, None, OAKD, (0, 1, 0), 0, False, s) for s in (-1, 1)]+[aim(cyl(.03, 2*W+.2, color=IRON, sides=6, bevel=0, kind="metal"), (-W-.1, 0, 0), (1, 0, 0))]
    PG = V((0, YG, ZG)); g = joint_(gg(put(gate, PG)), "Gate", gv(PG), base); tt = [i/30 for i in range(0, 52)]
    up_ = lambda t: 112*ease(.04, .15, t)-112*ease(.62, .80, t)+7*math.sin(max(0, min(1, (t-.80)/.25))*math.pi*3)*(1-ease(.80, 1.05, t)); fire[g] = {"rot": list(zip(tt, spin(HR, [up_(t) for t in tt])))}
    # ---- the barrels: three in a row, two on top. The first one leaves, the ones above and behind fill its place
    c0 = [seat(Y0)-SL*PITCH_*i for i in range(3)]; hi_ = [(c0[i]+c0[i+1])/2+NR*PITCH_*.866 for i in range(2)]; at = dict(Shot=c0[0], Roll1=c0[1], Roll2=c0[2], Roll3=hi_[0], Top=hi_[1], New=V((0, .20, .345))); B = {k: joint_(gg(put(cask(seed=i+1), v)), k, gv(v), base) for i, (k, v) in enumerate(at.items())}
    ye = 1.50; tr = lambda t: max(0, min(1, (t-.09)/(TR-.09)))**1.7; way = lambda t: seat(Y0+(ye-Y0)*tr(t)); dist = lambda t: (ye-Y0)/math.cos(TH)*tr(t)/RB; deg = lambda q: -math.degrees(q); f_ = [i/30 for i in range(0, 16)]
    fire[B["Shot"]] = {"loc": [(t, gv(way(t)-c0[0])) for t in f_]+[(.57, gv(way(TR)+V((0, .12, -.05))-c0[0])), (.80, (0, 0, 0))], "rot": list(zip(f_, spin(HR, [deg(dist(t)) for t in f_])))+[(.80, (0, 0, 0))], "scale": [(0, 1), (TR, 1), (TR+.034, .001), (T-.034, .001), (T, 1)]}
    def shift(k, a, c, t0, t1, roll, hop=0.0):
        """From its own place a to c between t0 and t1, a small knock at the end; back at the last picture, when the one behind has become the one before."""
        L = [t0+(t1-t0)*i/6 for i in range(7)]; e = lambda u: u**1.6; d = c-a
        fire[B[k]] = {"loc": [(0, (0, 0, 0))]+[(t, gv(d*e(i/6)+NR*hop*math.sin(math.pi*i/6))) for i, t in enumerate(L)]+[(t1+.07, gv(d-SL*.035)), (t1+.15, gv(d)), (T-.034, gv(d)), (T, (0, 0, 0))], "rot": [(0, (0, 0, 0))]+list(zip(L, spin(HR, [roll*i/6 for i in range(7)])))+[(T-.034, spin(HR, [roll])[0]), (T, (0, 0, 0))]}
    shift("Roll1", c0[1], c0[0], .72, .96, -115); shift("Roll3", hi_[0], c0[1], .80, 1.06, -60, .02); shift("Top", hi_[1], hi_[0], .88, 1.16, -110, .03)
    w0 = hi_[1]-at["New"]; fire[B["New"]] = {"scale": [(0, 1), (1.0, 1), (1.07, .001), (1.18, .001), (1.24, 1), (T, 1)], "loc": [(0, (0, 0, 0)), (1.07, (0, 0, 0)), (1.17, gv(w0+UP*.55)), (1.24, gv(w0+UP*.55)), (1.36, gv(w0+UP*.14)), (1.42, gv(w0)), (1.48, gv(w0+UP*.05)), (1.54, gv(w0)), (T-.034, gv(w0)), (T, (0, 0, 0))]}
    # ---- level 2: a hoist behind the stack, a barrel on its hook; two barrels wait upright below. Level 3: a gateway over the slope with a cream banner and lanterns
    L = []; HZ = 2.62; hp = V((0, -.98, HZ))
    for s in (-1, 1): L += [beam((s*.70, YB+.02, TOP), (s*.10, YB+.02, HZ+.02), .10, None, OAK, (0, 1, 0), 0, False, s+20), lash((s*.115, YB+.02, HZ-.02), (-s*.23, 0, 1), .055, 2, .022, 8)]+[place(o, (s*.78, -.55, TOP)) for o in put(cask(.17, .40, seed=30+s, n=8, bands=True), (0, 0, .20), (0, 90, 0))]
    L += [beam((-.30, YB+.02, 1.86), (.30, YB+.02, 1.86), .08, None, OAKD, cuts=0, rings=False), beam((0, YB-.12, HZ-.10), (0, -.84, HZ+.16), .10, .12, OAK, cuts=1, seed=22), beam((0, YB+.04, HZ-.52), (0, -1.12, HZ+.02), .07, None, OAKD, cuts=0, rings=False)]
    L += [aim(cyl(.085, .05, color=lambda p, n: mul(OAKL, 1.2 if abs(n.x) > .5 else .7), sides=10, bevel=0), hp+V((-.025, .04, .02)), (1, 0, 0)), tube([hp+V((0, .04, .10)), hp+V((0, -.05, .04)), (0, YB+.02, HZ-.75), (0, YB-.02, surf(YB)+.32)], [.014]*4, ROPE[0], 4)]
    lv = joint_(gg(L), "Lv2", (0, 0, 0), base); hk = hp+V((0, .125, .0)); h_ = [tube([hk, hk-UP*.16], [.013, .013], ROPE[0], 4), torus(.05, .014, hk-UP*.20, "5a5d69", (90, 0, 90), 7, 3)]; hook = joint_(gg(h_), "Hook", gv(hk), lv); idle[hook] = {"rot": [(TI*k/8, (6*math.sin(2*math.pi*k/8), 5*math.sin(2*math.pi*k/8+1), 0)) for k in range(9)]}
    Q = []; PZ = 1.78
    for s in (-1, 1): Q += [beam((s*(W+.13), YG, ZG+.05), (s*(W+.13), YG, PZ), .11, None, OAK, (0, 1, 0), 0, False, s+31), beam((s*(W+.13), YG, PZ-.24), (s*.24, YG, PZ-.03), .07, None, OAKD, (0, 1, 0), 0, False, s+33), strap((s*(W+.13), YG, ZG+.12), UP, .11, .11, .05)]
    Q += [beam((-.72, YG, PZ), (.72, YG, PZ), .13, .13, OAK, cuts=1, seed=35), beam((-.60, YG, PZ+.13), (.60, YG, PZ+.13), .10, .09, OAKD, cuts=0, rings=False, seed=36)]
    for a in (0, 180): Q.append(place(drape(.46, .22, 7, .06), (0, YG+(.07 if a == 0 else -.07), PZ+.03), (0, 0, a)))
    l3 = joint_(gg(Q), "Lv3", (0, 0, 0), lv)
    for i, s in enumerate((-1, 1)): p = gv((s*.66, YG, PZ-.06)); ln = joint_(put([lantern(1.25)], p), "Lantern%d" % (i+1), p, l3); idle[ln] = {"rot": [(TI*k/8, (7*math.sin(2*math.pi*k/8+i), 6*math.sin(2*math.pi*k/8+1), 0)) for k in range(9)]}
    muz = gv(way(TR)); empty("Muzzle", muz, base)
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); shade_big(reach=.6, ao=.46); note("barrel_ramp", foot, lv, muz); export("towers", "barrel_ramp")
def proj_barrel(): b = join(cask(.30, .70), "Barrel"); shade_scene(ground=False, ao=.3); export("towers", "proj_barrel")
# ================================================================ 3  Long Parapet: four hexagons in a row, the wall goes in and out with their corners
HP = -30; ZP = Matrix.Rotation(math.radians(HP), 3, "Z"); pv = lambda v: ZP @ V(v); pp = lambda L: put(L, (0, 0, 0), (0, 0, HP))          # made along X, its front +Y turned 30 degrees to the east of north
XC = [3**.5*(i-1.5) for i in range(4)]; YA, YV, DW = .60, .10, .135; ZD, ZS, ZT = .32, .46, .84          # middle of the wall at the corners in front and between two hexagons, half its thickness; heights of the deck, the sills, the top
KN = [V((XC[0]-.866, YV, 0))]+[V((XC[i//2]+.866*(i % 2), YV if i % 2 else YA, 0)) for i in range(8)]          # the bends of the wall: 8 stretches of 1.0, a gap in the middle of each
def wall_at(k, t, d):
    """A point on stretch k (0 to 7) at t (0 to 1), d before (+) or behind (-) the middle of the wall; corners mitred."""
    a, b = KN[k], KN[k+1]; e = (b-a).normalized(); n = V((-e.y, e.x, 0)); p = a.lerp(b, t); end = (k == 0 and t <= 0) or (k == 7 and t >= 1); return p+UP.cross(e)*0+(V((0, d/.866, 0)) if t in (0, 1) and not end else V((0, d/.866, 0)) if end else n*d)
def slab(P, z0, z1, c, ch=.022, R=RND, rough=.008):
    """A stone with the plan P (counter-clockwise), worn edges, light on top. 30 to 44 triangles."""
    bm = bmesh.new(); c = stone_color(c, R); j = lambda p: V((p.x+R.uniform(-rough, rough), p.y+R.uniform(-rough, rough), 0)); Q = [j(p) for p in P]; a = [bm.verts.new(p+UP*z0) for p in Q]; e = [bm.verts.new(p+UP*(z1+R.uniform(-rough, rough))) for p in Q]; n = len(P)
    bm.faces.new(a[::-1]); bm.faces.new(e)
    for i in range(n): bm.faces.new((a[i], a[(i+1) % n], e[(i+1) % n], e[i]))
    return new_obj("slab", bm, lambda p, n: mix(mul(c, 1.05), "snow", .38) if .25 < n.z < .93 else mul(c, 1.10) if n.z >= .25 else mul(c, .72) if n.z < -.2 else mul(c, .94), "vc", ch, 1)
def rest_():
    """What a weapon is laid on: an oak fork that turns on an iron pin, a long handle to the back. Its pin stands at the origin."""
    b = [cone(.075, .05, color=IRON, sides=7, bevel=0, kind="metal"), tube([(0, 0, .02), (0, 0, .12)], [.034, .030], OAKD, 5), tube([(0, .05, .115), (0, -.46, .20)], [.032, .024], lit(OAKL, 1.2, .9), 5), tube([(0, -.32, .176), (0, -.48, .203)], [.037, .034], CREAM, 5)]
    return b+[tube([(0, .03, .115), (s*.080, .03, .155), (s*.100, .03, .265)], [.032, .030, .020], lit(OAKL, 1.2, .9), 5) for s in (-1, 1)]
def drape(w, h, n=5, point=.09):
    """A small hanging cloth facing +Y, its top at the origin: folds, a hem, a pointed foot. 30 triangles."""
    mb = MB(); X = [w*(i/n-.5) for i in range(n+1)]; p = lambda i, f: V((X[i], (.012+.030*f)*(1 if i % 2 else .1), -f*(h+point*(1-abs(X[i])*2/w))))
    for i in range(n):
        for a, b, c in ((0, .80, CREAM), (.80, 1, HEM)): k = 1.03 if i % 2 else .84; mb.face((p(i, a), p(i+1, a), p(i+1, b), p(i, b)), mul(c, k), (0, 1, 0))
    return spare(mb.obj(name="drape"))
def saddle(w, d, seed=1):
    """A cloth thrown over the top of the wall (its top at the origin, the wall runs along X), a hem on both sides. ~36 triangles."""
    mb = MB(); P = [(-d-.012, -.24), (-d-.010, -.17), (-d-.004, .012), (d+.004, .012), (d+.010, -.24), (d+.012, -.31)]; X = [-w/2, -w/6, w/6, w/2]
    for i in range(3):
        for j, ((y0, z0), (y1, z1)) in enumerate(zip(P, P[1:])): e = .014*(1 if i == 1 else 0); s = -1 if j < 2 else 1; out = UP if j == 2 else V((0, s, .2)); o = V((0, s*e, 0)) if j != 2 else V((0, 0, 0)); mb.face((V((X[i], y0, z0))+o, V((X[i+1], y0, z0))+o, V((X[i+1], y1, z1))+o, V((X[i], y1, z1))+o), mul(HEM if j in (0, 4) else CREAM, .92 if i == 1 else 1.02), out)
    return spare(mb.obj(name="saddle"))
def long_parapet():
    R = random.Random(9); inv = ZP.transposed()
    def under(x, y): p = inv @ V((x, y, 0)); return -.40 < p.y < min(.75, YA+.1-.577*min(abs(p.x-c) for c in XC)+.12)
    foot = pave("long_parapet", hide=under, front=False); idle, fire = {}, {}; T, TI = 2.0, 2.4; b = []; ST = STONE["c"]; LOW = STONE["low"]
    # ---- the wall: a course of big blocks, the sills, the teeth beside the gaps, their caps
    G0, G1 = .335, .665
    for k in range(8):
        q = lambda t0, t1, d: [wall_at(k, t0, -d), wall_at(k, t1, -d), wall_at(k, t1, d), wall_at(k, t0, d)]
        for t0, t1 in ((0, .36), (.36, .64), (.64, 1)) if k % 2 else ((0, .5), (.5, 1)): b.append(slab(q(t0, t1, DW+.02), TOP-.03, ZS-.01, mix(ST, LOW, R.uniform(.2, .8)), 0, R))
        b.append(slab(q(G0-.03, G1+.03, DW+.045), ZS-.015, ZS+.045, mix(ST, "marble", .22), 0, R))
        for t0, t1 in ((0, G0), (G1, 1)): b += [slab(q(t0, t1, DW), ZS, ZT-.09, ST, 0, R), slab([p for p in q(t0-(.0 if t0 == 0 else .025), t1+(.0 if t1 == 1 else .025), DW+.035)], ZT-.095, ZT, mix(ST, "marble", .22), .022, R)]
    # ---- round shields hang on the teeth outside, as on the side of a longship, turn about in his colour and cream; the caps of the teeth are painted
    for k in range(8):
        n_ = UP.cross((KN[k+1]-KN[k]).normalized()); c = "eaddb9" if k % 2 else "f3ead4"; d = "f3ead4" if k % 2 else "eaddb9"
        for s in (1, -1): b += [aim(lathe([(0, .0), (.200, .0), (.200, .022), (.165, .034)], color="b8863a", sides=12, bevel=0), wall_at(k, 0, 0)+n_*(s*(DW+.02))+UP*(ZS+.17), n_*s), aim(lathe([(.172, .030), (.105, .052)], color=lambda p, q, c=c, d=d: col(c if int(math.degrees(math.atan2(p.y, p.x))//60) % 2 else d), sides=12, bevel=0), wall_at(k, 0, 0)+n_*(s*(DW+.02))+UP*(ZS+.17), n_*s), aim(lathe([(.105, .050), (.085, .085), (.0, .115)], color=c, sides=9, bevel=0), wall_at(k, 0, 0)+n_*(s*(DW+.02))+UP*(ZS+.17), n_*s)]
        for t0, t1 in ((.02, G0-.03), (G1+.03, .98)): b.append(slab([wall_at(k, t0, -DW), wall_at(k, t1, -DW), wall_at(k, t1, DW), wall_at(k, t0, DW)], ZT-.01, ZT+.022, c, 0, R))
    # ---- the deck of oak behind it, a stone step up to it in every hexagon
    for r_, y in enumerate((-.40, -.235, -.07)):
        X = [-3.30]+[XC[i]+(.45 if r_ % 2 else -.30)+R.uniform(-.1, .1) for i in range(4)]+[3.30]; X = [x for x in X if -3.31 < x < 2.9 or x == 3.30]
        for x0, x1 in zip(X, X[1:]): b.append(place(plank(x1-x0-.012, .155, .05, R.choice((OAKL, "b07c44", "a8743f")), 1, 2, R.randrange(999)), ((x0+x1)/2, y, ZD-.05)))
    for c in XC: b += [place(plank(2*h, .155, .05, R.choice((OAKL, "b07c44")), 0, 1, R.randrange(999)), (c, y, ZD-.05)) for y, h in ((.095, .60), (.26, .32))]
    b += [beam((-3.30, -.475, ZD-.11), (0, -.475, ZD-.11), .07, .12, OAKD, cuts=1, rings=False, seed=2), beam((0, -.475, ZD-.11), (3.30, -.475, ZD-.11), .07, .12, OAKD, cuts=1, rings=False, seed=3)]
    for i, c in enumerate(XC): b += [hewn(.66, .25, .105, (c, -.625, TOP-.015), "b3aca2", (0, 0, R.uniform(-2, 2)), .05, seed=i, ch=.022)]
    for i in range(5): b.append(hewn(.17, .15, ZD-TOP-.04, (-3.20+1.6*i, -.44, TOP-.02), LOW, rough=.05, ch=0, seed=i+20))
    mid = [((KN[k]+KN[k+1])/2, UP.cross((KN[k+1]-KN[k]).normalized())) for k in range(8)]          # the middle of each gap and where it looks
    b.append(pole((-3.14, -.30, ZD), (-3.14, -.30, 1.86), .028)); base = strip_down(join(pp(b), "Base"), -.8); pn, k_ = flag(pv((-3.14, -.30, 1.74)), .46, .18, base, ang=160); idle.update(k_)
    # ---- the rests: a wave runs along the wall, each swings to one side, to the other and home
    for k, (m, n) in enumerate(mid):
        p = m+UP*(ZS+.04); h = math.degrees(math.atan2(n.y, n.x))-90; o = joint_(pp(put(rest_(), p, (0, 0, h))), "Rest%d" % (k+1), pv(p), base); t0 = .06*k; w = lambda t: 42*ease(0, .30, t)-84*ease(.42, .98, t)+42*ease(1.10, 1.42, t)
        fire[o] = {"rot": [(0, (0, 0, 0))]+[(t0+i/15, (0, 0, w(i/15))) for i in range(1, 23) if t0+i/15 < T-.02]+[(T, (0, 0, 0))]}; idle[o] = {"rot": [(TI*i/8, (0, 0, 5*math.sin(2*math.pi*i/8+k*.8)*(1 if 0 else 1)-5*math.sin(k*.8))) for i in range(9)]}
    # ---- level 2: shutters of oak, pushed up over the gaps like visors, cream cloths laid over the teeth. Level 3: a tall post with a banner and a pointed cap at each corner, two pennons
    L = []
    for k, (m, n) in enumerate(mid):
        h = math.degrees(math.atan2(n.y, n.x))-90; HB = V((0, .075, ZT+.030)); g = [tube([(-.275, *HB[1:]), (.275, *HB[1:])], [.026, .026], lit(OAKD, 1.3, .9), 5)]          # a bar that lies on the teeth
        g += [place(o, HB, (24, 0, 0)) for o in [cbox((.455+.02*(i % 2), .102, .036), (0, .060+.107*i, 0), lambda p, q, c=c: mul(c, 1.12 if q.z > .5 else .72), ch=0) for i, c in enumerate((OAKL, "a8743f", "c79a62"))]+[cbox((.036, .325, .02), (s*.15, .165, .034), IRON, ch=0, kind="metal") for s in (-1, 1)]]          # the shutter, pushed up to the outside
        g += [tube([(s*.165, DW+.025, ZS+.03), (s*.165, .335, ZT+.125)], [.017, .017], OAKD, 4) for s in (-1, 1)]; L += put(g, m, (0, 0, h))          # and its two props on the sill
        t = .165 if k % 2 == 0 else .835
        if k: L.append(place(saddle(.20, DW+.045, k), wall_at(k, t, 0)+UP*ZT, (0, 0, h)))
    lv = joint_(pp(L), "Lv2", (0, 0, 0), base); Q = []
    for i, c in enumerate(XC):
        p = V((c, YA+.0, ZT-.02)); Q += [beam(p, p+UP*.86, .13, None, OAK, (0, 1, 0), 0, False, i), place(cone(.13, .17, color=lambda p_, n_: mul(OAKL, 1.1 if n_.x+n_.y < 0 else .8), sides=4, bevel=0, spin=.5), p+UP*.85), strap(p+UP*.12, UP, .13, .13, .07, nails=False), strap(p+UP*.76, UP, .13, .13, .05, nails=False)]
        Q += [place(drape(.30, .50), p+V((0, s*.080, .74)), (0, 0, 0 if s > 0 else 180)) for s in (-1, 1)]+[tube([p+V((-.19, 0, .75)), p+V((.19, 0, .75))], [.022, .022], OAKD, 5)]
    l3 = joint_(pp(Q), "Lv3", (0, 0, 0), lv)
    for i in (1, 3): p2, k_ = flag(pv((XC[i], YA, ZT+1.17)), .38, .15, l3, "Pennon%d" % i, ang=160, ph=i*1.3); idle.update(k_)
    join([l3]+pp([pole((XC[i], YA, ZT+.94), (XC[i], YA, ZT+1.26), .018) for i in (1, 3)]), "Lv3"); muz = pv((0, .1, 1.15)); empty("Muzzle", muz, base)
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); shade_big(reach=.5, ao=.46); note("long_parapet", foot, lv, muz); export("towers", "long_parapet")
TOWERS = dict(foragers_hut=foragers_hut, barrel_ramp=barrel_ramp, proj_barrel=proj_barrel, long_parapet=long_parapet)
def ramp_trim(T):
    """Step 1 on the barrels or at the lip, step 2 on the stones of the side one sees first, step 3 on the other side."""
    m = {}; c0 = [seat(Y0)-SL*PITCH_*i for i in range(3)]; hi_ = [(c0[i]+c0[i+1])/2+NR*PITCH_*.866 for i in range(2)]; ST = lambda p, n: mul("aab0bf", 1.15 if n.z > .3 else .85)
    for k, v in dict(Shot=c0[0], Roll1=c0[1], Roll2=c0[2], Roll3=hi_[0], Top=hi_[1], New=V((0, .20, .345))).items():
        b = [aim(lathe([(RB*.955+.016, .185), (RB*.82+.018, .335), (RB*.60, .335), (RB*.56, .322), (0, .322)], color=lambda p, n: mul("7c8494", 1.22 if abs(n.x) < .2 and p.z > .33 else .82 if p.z > .30 and math.hypot(p.x, p.y) < RB*.57 else 1.0), sides=10, bevel=0), (0, 0, 0), (s, 0, 0)) for s in (-1, 1)]+[aim(lathe([(RB+.006, -.045), (RB+.024, -.035), (RB+.024, .035), (RB+.006, .045)], color=ST, sides=10, bevel=0, kind="metal"), (0, 0, 0), (1, 0, 0))]
        m["A1_"+k] = gg(put(b, v))
    P = [(1.56, surf(1.55)+.004), (1.78, .325), (2.02, .375)]; b = [deck(-.36, .36, 5, P, seed=8), cbox((.76, .07, .05), (0, 2.03, .335), IRON, (6, 0, 0), ch=.01, kind="metal")]
    for s in (-1, 1): b += [tube([(s*.40, 1.42, surf(1.42)+.03), (s*.40, 1.78, .335), (s*.40, 2.05, .40)], [.055, .050, .040], lit(OAKD, 1.3, .95), 6), beam((s*.30, 1.60, TOP+.02), (s*.30, 1.93, .32), .06, None, OAKD, (1, 0, 0), 0, False, s)]
    m["B1"] = gg(b)
    TAR = lambda p, n: mul("17151b", 2.8 if n.z > .6 else 1.1); X = -.74; b = []
    for y, z, r, h, sd in ((.62, .425, .145, .20, 1), (.96, .385, .115, .16, 2)):
        b += [wicker([(r*.80, 0), (r, h)], 10, 1, OAKL, 0, sd), lathe([(r*.99, h*.35), (r*1.0, h*.52)], color="5a5d69", sides=10, bevel=0, kind="metal")][:1]+[lathe([(r*.86+.012, h*.30), (r*.90+.014, h*.48)], color="5a5d69", sides=10, bevel=0, kind="metal"), lathe([(r*.96, h*.86), (r*.5, h*.95), (0, h*.96)], color=TAR, sides=10, bevel=0, kind="metal"), tube([hx(r*.9, 200, h*.86), hx(r*1.12, 200, h*.95), hx(r*1.10, 200, h*.45), hx(r*1.02, 200, h*.12)], [.030, .032, .024, .030], TAR, 5, "metal")]
        k = 5 if sd == 1 else 4; [place(o, (X, y, z)) for o in b[-k+1:]]
    import oil
    b += [pole((X-.02, .30, TOP+.2), (X-.10, .26, 1.02), .026, OAK), tube([(X-.093, .264, .96), (X-.105, .257, 1.06)], [.045, .060], IRON, 7, "metal")]+put(oil.flames(.085, .26, 5), (X-.107, .256, 1.06)); m["A2"] = gg(b)
    b = [cbox((.40, .46, .035), (0, 0, 0), OAKD, ch=.006)]+[cbox((.045, .48, .10), (s*.19, 0, .03+.115*k), tone(OAKL, .1), ch=.008) for s in (-1, 1) for k in (0, 1)]+[cbox((.40, .045, .10), (0, s*.22, .03+.115*k), tone(OAKL, .1), ch=.008) for s in (-1, 1) for k in (0, 1)]
    b += [ball(.098, (x, y, z), lambda p, n: mul("b9b6bb", 1.2 if n.z > .4 else .85), (1, 1, .95), 1, .10, i) for i, (x, y, z) in enumerate(((-.085, -.12, .20), (.085, -.10, .21), (-.08, .10, .21), (.09, .11, .20), (.0, .0, .33)))]; m["B2"] = gg(put(b, (-.76, .78, .425), (0, 0, 4)))
    X = .665; b = []; z = lambda y: .74-.42*(y-.50); q = V((0, 1, -.42)).normalized(); w = V((0, .42, 1)).normalized()
    for s in (-1, 1): b += [beam((X+s*.115, .46, z(.46)), (X+s*.115, 1.36, z(1.36)), .05, .08, OAKL, cuts=0, rings=False, seed=s)]+[pole((X+s*.115, y, TOP), (X+s*.115, y, z(y)), .030, OAKD) for y in (.56, 1.24)]
    b += [beam((X-.15, 1.34, z(1.34)+.09), (X+.15, 1.34, z(1.34)+.09), .055, None, OAKD, cuts=0, rings=False)]
    for i in range(2): y = 1.11-.36*i; b += put(cask(.165, .36, seed=40+i, n=9), V((X, y, z(y)))+w*.200)
    m["A3"] = gg(b)
    b = [place(o, (.72, .62, .425)) for o in (wicker([(.12, 0), (.15, .20)], 10, 1, OAKL, 0, 3), lathe([(.142, .07), (.150, .11)], color="5a5d69", sides=10, bevel=0, kind="metal"), lathe([(.145, .175), (.08, .215), (0, .225)], color=lambda p, n: mul("f0d98a", 1.1 if n.z > .8 else .95), sides=10, bevel=0))]+[pole((.74, .60, .60), (.86, .48, 1.00), .018, OAKL), tube([(.725, .615, .55), (.745, .595, .66)], [.050, .035], "e9dcbf", 6)]
    g = MB()
    for i in range(5):
        x = -.308+.154*i; y0 = YL-.62+.07*(i % 3); g.face([V((x+e, y, surf(y)+.012)) for e, y in ((-.045, y0), (.045, y0+.03), (.050, 1.42-.05*(i % 2)), (-.040, 1.46))], "f4dc9a", UP)
    b.append(g.obj("metal")); m["B3"] = gg(b); return m
def parapet_trim(T):
    import trim_a as TA
    m = {}; mid = [((KN[k]+KN[k+1])/2, UP.cross((KN[k+1]-KN[k]).normalized())) for k in range(8)]; yaw = lambda n: math.degrees(math.atan2(n.y, n.x))-90; VX = (-3**.5, 0, 3**.5); A, B = [], []
    for k, (p, n) in enumerate(mid):
        z = ZS+.045; A += put([aim(lathe([(.03, 0), (.072, .012), (.066, .15), (.072, .288), (.03, .30)], color=lambda q, o: mul(CREAM, 1.04 if o.z > .2 else .84), sides=8, bevel=0), (-.15, .115, z+.062), (1, 0, 0))]+[torus(.070, .013, (x, .115, z+.062), ROPE[1], (0, 90, 0), 8, 3, "vc") for x in (-.085, .085)], p, (0, 0, yaw(n)))
        B += put([place(plank(.60, .20, .045, ("c79a62", "b98a54")[k % 2], 1, 1, k), (0, -.265, ZD+.105))]+[cbox((.07, .16, .11), (s*.21, -.265, ZD), OAKD, ch=0) for s in (-1, 1)], p, (0, 0, yaw(n)))
        g = [torus(.150, .016, (0, 0, .018), "5a5d69", seg=12, sides=3)]+[cbox((.026, .05, .03), hx(.150, 60*i, .012), "8b909e", (0, 0, 60*i-90), ch=0, kind="metal") for i in range(6)]
        for s in (-1, 1): g += [tube([(0, .05, .12), (s*.115, .06, .20), (s*.150, .06, .40), (s*.125, .06, .47)], [.044, .042, .034, .022], lit("a8743f", 1.25, .85), 5), aim(cyl(.045, .05, color="5a5d69", sides=6, bevel=0, kind="metal"), (s*.140, .06, .315), (s*.12, 0, 1))]
        m["A3_Rest%d" % (k+1)] = pp(put(g, p+UP*(ZS+.04), (0, 0, yaw(n))))
    m["A1"], m["B1"] = pp(A), pp(B); b = []
    for i, x in enumerate((-2.35, -.62, 1.12, 2.85)):
        q = V((x, -.345, ZD)); b += TA.keg(.105, .23, q, i+1)
        for j in range(5): a = 72*j+20*i; b += TA.arrow(q+hx(.045, a, .10), hx(.16, a)+UP, .36, (HEM, CREAM)[j % 2], None, .012)
    m["A2"] = pp(b); b = []
    for x, y in [(x, .43) for x in VX]+[(-3.20, .44), (3.20, .44)]:
        n = 7; b += [place(lathe([(.045, 0)]+[(.045, .16*i+e) for i in range(1, n) for e in (0, .001)]+[(.045, .16*n), (0, .16*n+.12)], color=lambda p, o: mul((CREAM if int((p.z+.0005)/.16) % 2 else OAKD) if p.z < .16*n else OAKL, 1.0), sides=6, bevel=0), (x, y, TOP-.02)), hewn(.17, .17, .09, (x, y, TOP-.02), "stone", rough=.08, ch=.015, seed=int(x*9)+99)]
    m["B2"] = pp(b); b = []
    for x in VX+(3.36,):
        q = V((x, YV, ZT-.02)); b += [tube([q, q+UP*.40, q+V((0, -.05, .50)), q+V((0, -.17, .52)), q+V((0, -.22, .47))], [.024, .022, .020, .018, .014], IRON, 6, "metal"), lathe([(.06, 0), (.045, .05), (.024, .06)], q-UP*.005, IRON, 7, bevel=0, kind="metal")]+put([lantern(1.35)], q+V((0, -.22, .475)))
    m["B3"] = pp(b); return m
TRIMS = dict(foragers_hut=forager_trim, barrel_ramp=ramp_trim, long_parapet=parapet_trim)
if __name__ == "__main__":
    A = {a[2:].split("=", 1)[0]: a.split("=", 1)[1] if "=" in a else "" for a in sys.argv if a.startswith("--")}
    for k in A["only"].split(",") if A.get("only") else list(TOWERS): RND.seed(7); reset(); TOWERS[k]()
