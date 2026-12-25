"""What the green towers of the Druid share (art/sw17.py, art/sw18.py): old bark with furrows and moss, clumps of leaves, a forest floor, elves, owls.
Bark is grey-brown to red-brown with light ridges, leaves come in five greens, moss lies on whatever looks up. Nothing stands on a plate: roots, moss and fallen leaves run out into the meadow."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea import *
BARK, BARKL, BARKD = "7a5638", "b58a5c", "3f2a1b"; MOSS, MOSSL, MOSSD = "6f8f34", "a9c04e", "465f26"; LEAVES = ("3f7a35", "569a3d", "2f6233", "79b04a", "4a8a45"); FALL = ("d98a2b", "c4562a", "e3b23c", "8f5a2c"); EARTH, EARTHL = "5c4630", "7c6242"
HOOD, HOODL, HOODD = "4a6b34", "6f9147", "2f4724"; AMBER = "f2a52e"; ELF = "eac29a"; PALE = "e2cf9e"; P2 = 2*math.pi
polar = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
def bark(P, R, sides=14, n=18, seed=1, moss=.55, c=(BARKD, BARK, BARKL), deep=.13, twist=1.2, ends=(True, True), wood="cfa66e", flare=None):
    """A limb of an old tree along a line: furrows run along it and wander, their ridges light and their depths dark; moss lies on what looks up. ends: cut wood with rings at that end."""
    L = line(P, n) if n else [V(p) for p in P]; n = len(L)-1; mb = MB(); G = []; r_ = random.Random(seed); ph = [r_.uniform(-.35, .35) for _ in range(sides)]; s0 = None
    for i, p in enumerate(L):
        d = (L[min(i+1, n)]-L[max(i-1, 0)]).normalized(); s = d.cross(UP) if s0 is None else s0-d*s0.dot(d)
        if s.length < .05: s = d.cross(V((0, 1, 0)))
        s.normalize(); s0 = s; w = s.cross(d); r = max(.004, ease(R, i/n)); row = []
        for k in range(sides):
            a = P2*(k+.5)/sides+twist*i/n*.5; rib = 1 if k % 2 else -1; w_ = noise.noise(V((k*.9, i*.35, seed*3.3))); f = 1+deep*(rib*.55+w_*.9); o = s*math.cos(a)+w*math.sin(a); q = p+o*r*f; h = (rib*.5+.5)*.65+.35*(w_+.5)
            h += .22*noise.noise(V((k*1.7, i*1.3, seed*5.1))); col_ = mix(c[0], c[1], max(0, min(1, h*1.6))) if h < .55 else mix(c[1], c[2], min(1, (h-.55)*1.8)); m = o.z*.8+noise.noise(V((q.x*3.1, q.y*3.1, seed+q.z*2)))*1.5+rib*.10-(1-moss)*1.25
            if m > 0: mt = max(0, min(1, .5+1.3*noise.noise(V((q.x*7, q.y*7, q.z*7+seed))))); col_ = mix(col_, mix(MOSSD, mix(MOSS, MOSSL, mt), min(1, .15+m*2.2)), min(1, m*7)); q = q+o*min(.05, m*.10)*(.6+.8*mt)
            row.append((q, tone(col_, .07, .4, r_)))
        G.append(row)
    for i in range(n):
        for k in range(sides): j = (k+1) % sides; A = (G[i][k], G[i][j], G[i+1][j], G[i+1][k]); mb.face([x[0] for x in A], [x[1] for x in A], sum((x[0] for x in A), V())/4-(L[i]+L[i+1])/2)
    for e, i, f in ((ends[0], 0, 1), (ends[1], n, n-1)):
        if not e: continue
        u = (L[i]-L[f]).normalized(); old = [x[0] for x in G[i]]
        for t, cc in ((.80, mul(wood, .72)), (.55, wood), (.28, mul(wood, .82)), (0, mul(wood, 1.1))): new = [L[i]+(q[0]-L[i])*t+u*.01 for q in G[i]]; [mb.face((old[k], old[(k+1) % sides], new[(k+1) % sides], new[k]), cc, u) for k in range(sides)]; old = new
    return mb.obj("vc", "bark")
def clump(p, r, seed=1, n=46, c=LEAVES, size=.17, flat=.85, down=-.25, core=True, tilt=.55):
    """A round clump of leaves: a dark heart, and leaves like shingles on it, lighter above."""
    R = random.Random(seed); p = V(p); mb = MB()
    for i in range(n):
        z = 1-(1-down)*(i+.5)/n; a = i*2.39996+seed; k = math.sqrt(max(0, 1-z*z)); o = V((math.cos(a)*k, math.sin(a)*k, z)); q = p+V((o.x*r, o.y*r, o.z*r*flat))*R.uniform(.90, 1.06); g = V((o.x, o.y, 0)); g = g.normalized() if g.length > .1 else V((math.cos(a), math.sin(a), 0)); d = (g*(1-tilt*.4)-UP*tilt*(1-o.z*.7)+V((R.uniform(-.35, .35), R.uniform(-.35, .35), 0))).normalized()
        nn = (o+UP*.35).normalized(); d = (d-nn*d.dot(nn)).normalized(); cc = R.choice(c); cc = mul(cc, .70+.50*max(0, (o.z+.4)/1.4)); leaf(mb, q, nn, d, size*R.uniform(.8, 1.25), tone(cc, .06, .5, R))
    return [mb.obj("vc", "leaves")]+([ball(r*.93, p, lambda q, m: mix("1f3f24", "356b30", max(0, m.z)), (1, 1, flat), 2, .12, seed)] if core else [])
def fallen(spots, seed=1, c=FALL+("6f8f34",), size=.11, h=lambda x, y: .03):
    """Leaves that lie about."""
    R = random.Random(seed); mb = MB()
    for x, y in spots: a = R.uniform(0, P2); leaf(mb, V((x, y, h(x, y))), V((R.uniform(-.25, .25), R.uniform(-.25, .25), 1)).normalized(), V((math.cos(a), math.sin(a), 0)), size*R.uniform(.75, 1.3), tone(R.choice(c), .08, .6, R))
    return mb.obj("vc", "fallen")
def spots(shape, n, keep=.16, seed=1, near=None):
    """n places on the ground of a shape; near(x, y) > .5: only there."""
    f = far(shape); C = shapes.centres(shape); R = random.Random(seed); out = []; k = 0
    while len(out) < n and k < 9000: k += 1; c = R.choice(C); x, y = c[0]+R.uniform(-1, 1), c[1]+R.uniform(-.87, .87); (f((x, y)) > keep and (near is None or near(x, y) > .5)) and out.append((x, y))
    return out
def floor(shape, on=None, h=.10, seed=3, leaves=34, tufts=9, ferns=3, stones=5, blooms=0, near=None, flat=None):
    """The floor of the wood under it: moss and dark earth that run out into the meadow, fallen leaves, grass, ferns, a few stones."""
    top = lambda x, y: h*.75*(1 if on is None else on(x, y)); L = [bed(shape, h, on, .17, (EARTH, MOSS, MOSSL), seed, rough=.07, edge=.40), fallen(spots(shape, leaves, .12, seed, near), seed, h=lambda x, y: top(x, y)+.025)]
    for i, (x, y) in enumerate(spots(shape, tufts, .14, seed+20, near)): L.append(tuft((x, y, top(x, y)*.6), .20, 7, .05, seed=seed+i))
    for i, (x, y) in enumerate(spots(shape, ferns, .24, seed+40, near)): L.append(fern((x, y, top(x, y)*.6), .24, 6, .14, seed=seed+i))
    for i, (x, y) in enumerate(spots(shape, stones, .16, seed+60, near)): L.append(pebble((x, y, top(x, y)*.5), .07+.02*(i % 3), "8d8f86", seed=seed+i))
    for i, (x, y) in enumerate(spots(shape, blooms, .2, seed+80, near)): L.append(flowers((x, y, top(x, y)*.6), 4, .11, .08, ("fff2d8", "f2a0bd", "f0d050")[i % 3], seed+i))
    return L
def shroom(p, r=.09, h=.12, c="d8562f", spots_=True):
    p = V(p); L = [lathe([(r*.34, 0), (r*.26, h*.7), (0, h*.75)], p, "f0e2c4", 7, bevel=0), lathe([(r*.9, h*.62), (r, h*.72), (r*.72, h*1.08), (r*.3, h*1.28), (0, h*1.32)], p, lambda q, n: mul(c, 1.15 if n.z > .5 else .85) if n.z > -.2 else col("e8d2a8"), 9, bevel=0)]
    return L+([ball(r*.13, p+V((math.cos(a)*r*.6, math.sin(a)*r*.6, h*1.13)), "fff6e4", (1, 1, .6), 1) for a in (.4, 2.4, 4.5)] if spots_ else [])
def shelf(p, d, r=.13, c="d79a58"):
    """A bracket mushroom on a trunk, looking to d."""
    d = V(d).normalized(); s = d.cross(UP); mb = MB(); p = V(p); A = [p+(d*math.cos(a)+s*math.sin(a))*r for a in (-1.45, -.9, -.3, .3, .9, 1.45)]
    for a, b in zip(A, A[1:]): m = p+UP*r*.38; mb.face((a, b, m), [mul("f3dcae", 1.0)]*2+[mul(c, .8)], UP); mb.face((a, b, p-UP*r*.14), mul(c, .6), -UP)
    return mb.obj()
def lamp_(p, s=1.0, drop=.16):
    """A small amber lantern on a cord: a glowing drop in a cage of twigs."""
    p = V(p); return [tube([p, p-UP*drop], [.010*s, .010*s], BARKD, 4), ball(.062*s, p-UP*(drop+.075*s), "ffb84a", (1, 1, 1.25), 1, kind="glow_window")]+[tube([p-UP*drop+polar(.02*s, a), p-UP*(drop+.075*s)+polar(.082*s, a), p-UP*(drop+.17*s)], [.012*s]*3, BARK, 4) for a in (0, 120, 240)]+[cone(.085*s, .06*s, p-UP*(drop+.015*s), BARKD, 6, bevel=0)]
def bow(h=.95, c=PALE):
    """A long elven bow, its grip at the origin, its belly to +Y, and a string."""
    P = [(0, -.13*h, -.5*h), (0, .00, -.36*h), (0, .045*h, -.15*h), (0, .02, 0), (0, .045*h, .15*h), (0, .00, .36*h), (0, -.13*h, .5*h)]
    return [tube([V(p) for p in P], [.012, .021, .028, .030, .028, .021, .012], lambda p, n: mul(c, 1.12 if n.y > 0 else .85), 5), tube([V(P[0]), V(P[-1])], [.0065]*2, "fbf6e6", 3), tube([V((0, .02, -.06)), V((0, .02, .06))], [.038]*2, "7a4f30", 6)]
def arrow_(l=.55): return [tube([V((0, -l*.5, 0)), V((0, l*.5, 0))], [.012]*2, "e9d8ae", 4), aim(cone(.030, .09, (0, 0, 0), "d6dde2", 4, bevel=0), (0, l*.5, 0), (0, 1, 0))]+[cbox((.006, .11, .06), (0, -l*.42, 0), "78a83e", (0, a, 0), ch=0) for a in (0, 90)]
def elf(n, at, yaw, par, k=1.0, kneel=True, seed=1, hood=HOOD, gold=False, arrow=True):
    """An elf archer who looks to yaw (0 = +Y), kneeling behind his cover. Nodes: Head<n> (he as a whole: the game turns it), Body<n>, Draw<n> (the arm that draws), Muzzle<n>. n = "" or "2"...  Gives back their parts for fire."""
    at = V(at); Q = lambda L: put(L, at, (0, 0, 0), k); W = lambda p: at+V(p)*k; R = random.Random(seed); hc = lambda u, a: mul(mix(HOODD, hood, .5+.5*a), 1+.10*math.sin(u*40)); hip = .30 if kneel else .52
    H = empty("Head"+n, at, par); legs = []
    if kneel: legs = [tube([(-.09, -.02, .28), (-.11, .20, .30), (-.11, .22, .04)], [.075, .062, .050], lit("5b4631"), 6), tube([(.10, -.02, .27), (.11, .10, .08), (.11, -.20, .06)], [.078, .062, .045], lit("5b4631"), 6), ball(.062, (-.11, .27, .045), "3f2d1f", (.8, 1.5, .7), 1), ball(.055, (.11, -.25, .05), "3f2d1f", (.8, 1.2, .8), 1)]
    else: legs = [tube([(s*.075, 0, .52), (s*.09, .02+s*.05, .28), (s*.09, s*.07, .05)], [.078, .062, .048], lit("5b4631"), 6) for s in (-1, 1)]+[ball(.060, (s*.09, .04+s*.07, .04), "3f2d1f", (.8, 1.5, .65), 1) for s in (-1, 1)]
    t = hip+.34; cloak = MB(); N = 9          # the cloak: seven broad folds that end in leaf tips
    for i in range(N-1):
        a, b = (math.radians(200+140*(i+j)/(N-1)-0) for j in (0, 1)); p = lambda a, r, z, i: V((math.cos(a)*r*(1+.10*(i % 2)), math.sin(a)*r*(1+.10*(i % 2)), z)); hi, lo = mul(hood, 1.18 if i % 2 else .92), mul(HOODD, 1.1 if i % 2 else .85)
        A = (p(a, .115, t+.02, i), p(b, .115, t+.02, i+1), p(b, .185, hip+.12, i+1), p(a, .185, hip+.12, i)); cloak.face(A, [hi, hi, hood, hood], (math.cos((a+b)/2), math.sin((a+b)/2), .3)); z0 = .10 if kneel else .20; e1, e2 = p(b, .27, z0+.06, i+1), p(a, .27, z0+.06, i); m = (e1+e2)/2-UP*.10; cloak.face((A[3], A[2], e1, m, e2), [hood, hood, lo, mul(HOODL, .9), lo], (math.cos((a+b)/2), math.sin((a+b)/2), .1))
        cloak.face((A[3], A[2], e1, m, e2), mul(HOODD, .7), (-math.cos((a+b)/2), -math.sin((a+b)/2), 0))
    skull = [ball(.098, (0, .015, t+.135), lambda p, m: mul(ELF, 1.06 if m.z > 0 else .90), (.88, .92, 1.10), 2), ball(.022, (0, .112, t+.12), mul(ELF, 1.12), (.7, .9, 1.1), 1)]+[ball(.0165, (s*.040, .096, t+.148), "26361f", (1, .6, 1.2), 1) for s in (1, -1)]+[cbox((.045, .012, .011), (s*.042, .100, t+.180), "a87a3a", (0, s*-10, 0), ch=0) for s in (1, -1)]
    for s in (1, -1): skull.append(prism([(0, -.022), (.115, .045), (0, .036)], .016, (s*.075, .01, t+.13), mul(ELF, .95), (0, 0 if s > 0 else 180, 0), 0))
    hb = MB(); ring_ = lambda y, r, z, up: [V((math.cos(a)*r, y+math.sin(a)*.02*0, z+math.sin(a)*r*up)) for a in (P2*i/9 for i in range(9))]
    S = [ring_(.085, .108, t+.140, 1.12), ring_(.02, .128, t+.150, 1.14), ring_(-.07, .112, t+.150, 1.08), ring_(-.14, .062, t+.135, 1.0)]
    for a, b, c0, c1 in ((S[0], S[1], HOODL, hood), (S[1], S[2], hood, hood), (S[2], S[3], hood, HOODD)): [hb.face((a[i], a[(i+1) % 9], b[(i+1) % 9], b[i]), [c0, c0, c1, c1], (a[i]+b[i])/2-V((0, 0, t+.145))) for i in range(9) if not (i in (6, 7) and a is S[0])]
    hb.face(S[3], HOODD, (0, -1, 0)); hoods = [hb.obj("vc", "hood"), tube([V((0, -.13, t+.14)), V((.02, -.20, t+.06)), V((0, -.21, t-.03))], [.055, .034, .010], lit(hood), 6)]+[tube([V((s*.075, .075, t+.20)), V((s*.092, .080, t+.10)), V((s*.070, .080, t-.01))], [.020, .024, .010], lit("d9a14a" if seed % 2 else "a8582c"), 5) for s in (1, -1)]
    if gold: lf = MB(); leaf(lf, V((0, .095, t+.265)), V((0, .5, .8)).normalized(), V((0, -.5, .5)), .13, GOLD); hoods.append(lf.obj("metal"))
    mantle = [worm([(0, 0, hip-.04), (0, .005, hip+.12), (0, 0, hip+.26), (0, 0, t+.03)], [.105, .100, .118, .062], lambda u, a: mix("8a6a3e", "6b4f2e", u), 9, 6), torus(.106, .016, (0, 0, hip+.08), "5a3a20", seg=10, sides=4, kind="vc")]; lm = MB()
    for i in range(9): a = P2*(i+.5)/9; leaf(lm, V((math.cos(a)*.10, math.sin(a)*.10, t+.02)), (V((math.cos(a), math.sin(a), .8))).normalized(), V((math.cos(a), math.sin(a), -.9)), .135, R.choice(LEAVES[:2]+(HOODL,)))
    quiver = [tube([V((.06, -.15, t-.24)), V((.13, -.14, t+.08))], [.045, .055], lit("7a4f30"), 7)]+[tube([V((.13+.02*i, -.14-.01*i, t+.06)), V((.15+.03*i, -.14-.02*i, t+.19))], [.008, .022], ("a8c95c", "f2ead0")[i % 2], 4) for i in (-1, 0, 1)]
    body_ = pivot(join(Q(legs+[cloak.obj("vc")]+skull+hoods+mantle+[lm.obj()]+quiver), "Body"+n), W((0, 0, .05))); parent(body_, H); sh = {1: V((.115, .01, t-.02)), -1: V((-.115, .01, t-.02))}; g = V((-.055, .36, t+.03))
    armL = [tube([sh[-1], (sh[-1]+g)/2+V((-.03, 0, -.03)), g], [.044, .036, .028], lit(hood, 1.2, .85), 6), ball(.036, g, ELF, detail=1)]+put(bow(), g, (0, 0, 0), .92)
    body2 = join([body_]+Q(armL), "Body"+n); d = V((.045, .10, t+.045)); draw = Q([tube([sh[1], V((.20, -.06, t-.01)), d], [.046, .038, .028], lit(hood, 1.2, .85), 6), ball(.035, d, ELF, detail=1)]+(put(arrow_(.52), d+V((-.035, .19, -.012)), (0, 0, 6), 1.0) if arrow else []))
    draw = pivot(join(draw, "Draw"+n), W(sh[1])); parent(draw, body2); empty("Muzzle"+n, W((-.03, .50, t+.05)), H); H.rotation_euler = (0, 0, math.radians(yaw)); return H, body2, draw, k
def elf_keys(E, T, at=.15, wait=0.0, k=1.0):
    """One draws and lets go: keys for fire."""
    H, b, d, _ = E; w = wait; return {d: {"loc": soft([(0, (0, 0, 0)), (w+.10, (0, -.15*k, .01)), (w+at, (.01, -.17*k, .01)), (w+at+.07, (.05*k, -.24*k, .03)), (w+at+.25, (.05*k, -.05*k, -.02)), (T, (0, 0, 0))], T)}, b: {"rot": soft([(0, (0, 0, 0)), (w+at, (3.5, 0, -4)), (w+at+.08, (-4, 0, 3)), (T, (0, 0, 0))], T), "loc": soft([(0, (0, 0, 0)), (w+at, (0, 0, .03)), (w+at+.10, (0, -.02, 0)), (T, (0, 0, 0))], T)}}
def elf_idle(E, T, ph=0.0): H, b, d, _ = E; return {b: {"rot": [(T*i/8, (1.2*math.sin(P2*i/8+ph), 0, 5*math.sin(P2*i/8+ph*1.7))) for i in range(9)], "loc": [(T*i/8, (0, 0, .008+.008*math.sin(P2*i/4+ph))) for i in range(9)]}}
def owl_(n, at, yaw, par, k=1.0, c=("6b4426", "9a6a3c", "e9d2a6"), eye="f7b52e"):
    """An owl that sits: barred feathers in rows, a pale face disk, amber eyes. Nodes Owl<n>, OwlSkull<n>."""
    at = V(at); R = random.Random(len(n)+4)
    def coat_(u, a, i, k_): return (mix(c[2], c[0], .75 if (i+k_) % 3 == 0 else .12), False) if a < -.10 else (mul(mix(c[0], c[1], (0, .8, .25, 1, .45)[(i*3+k_*2) % 5]), 1.0), False)
    P = [(0, -.02, .02), (0, .0, .14), (0, -.005, .32), (0, -.01, .46)]; r = [(0, .10), (.25, .185), (.6, .185), (1, .10)]; B = [worm(P, r, lambda u, a: mul(c[0], .8), 12, 9, up=(0, -1, 0)), scales(P[::-1], r[::-1] if not hasattr(r[0], "__len__") else [(1-u, v) for u, v in r][::-1], coat_, 14, 9, lift=.10, up=(0, -1, 0))]
    for s in (1, -1):
        for j in range(5): q = V((s*(.165-.012*j), .02-.035*j, .37-.035*j)); f = MB(); leaf(f, q, V((s, -.25, .25)).normalized(), V((s*-.12, -.38, -.92)), .24-.012*j, mul(mix(c[0], c[1], .2*j), .95)); B.append(f.obj())
    for j in (-1, 0, 1): f = MB(); leaf(f, V((j*.05, -.13, .10)), V((0, -1, .35)).normalized(), V((j*.1, -.45, -.8)), .22, mul(c[0], .9)); B.append(f.obj())
    B += [tube([V((s*.065+x, .12, .035)), V((s*.065+x*1.6, .18, .0))], [.018, .008], "d9a23c", 4) for s in (1, -1) for x in (-.025, .025)]; b = pivot(join(put(B, at, (0, 0, yaw), k), "Owl"+n), at); parent(b, par); hd = V((0, .0, .50))
    S = [ball(.150, (0, 0, .56), lambda p, m: mul(mix(c[0], c[1], .5+.5*noise.noise(p*14)), 1.05 if m.z > .2 else .9), (1.12, 1.0, .92), 2)]
    for s in (1, -1): S += [aim(lathe([(.095, 0), (.088, .022), (.045, .030)], color=lambda p, m: mul(c[2], 1.0), sides=11, bevel=0), (s*.070, .118, .565), (s*.28, 1, .05)), aim(torus(.093, .012, (0, 0, 0), mul(c[0], .55), seg=11, sides=4, kind="vc"), (s*.073, .128, .565), (s*.28, 1, .05)), ball(.043, (s*.078, .150, .570), eye, (1, .55, 1), 2, kind="glow_eye"), ball(.022, (s*.083, .176, .570), "14100c", (1, .5, 1), 1), prism([(-.05, 0), (.045, -.01), (.05, .15)], .035, (s*.095, .02, .655), mul(c[0], .85), (14, 0, 0) if s > 0 else (14, 0, 180), 0), cbox((.10, .03, .028), (s*.065, .150, .632), mul(c[0], .7), (0, s*-22, s*-8), ch=0)]
    S += [aim(cone(.026, .075, (0, 0, 0), "2c2a2e", 5, bevel=0), (0, .165, .545), (0, .45, -1))]; h = pivot(join(put(S, at, (0, 0, yaw), k), "OwlSkull"+n), at+hd*k); parent(h, b); return b, h
