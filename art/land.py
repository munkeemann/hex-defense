"""The land: hexagon tops, carved sides, shores, grass, plants, trees, road.   python art/build.py land.py [--only=turf_a,wall_clay_a]
Pieces laid along an edge have that edge at y = +APO, x from -.5 to .5; +Y is out of the hexagon. Colour alpha = 1 - how far the wind moves a corner."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terrain import *
LAND = {}
def piece(name, **k):
    """Registers a builder. k: ao, reach, soft (how far soft faces lean to the light)."""
    def g(f): LAND[name] = (f, k); return f
    return g
class P(M):
    """Mesh with a wind weight per corner; soft = shades as one bright mass."""
    def __init__(s, soft=False): super().__init__(soft); s.W = []
    def f(s, ids, c, kind="vc", smooth=True, sway=None): super().f(ids, c, kind, smooth); s.W.append(sway or [0]*len(ids))
    def obj(s, name="m"):
        o = super().obj(name); a = o.data.attributes.new("sw", "FLOAT", "CORNER"); a.data.foreach_set("value", [w for f in s.W for w in f]); return o
def finish_land(name, ao=.4, reach=.3, soft=.8, ground=False):
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]; join(obs, name) if len(obs) > 1 else None
    shade_all(ao=ao, reach=reach, ground=ground); soften(soft)
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and "sw" in o.data.attributes:
            w = [a.value for a in o.data.attributes["sw"].data]; la = o.data.color_attributes["Col"].data
            for i, q in enumerate(w): c = la[i].color; la[i].color = (c[0], c[1], c[2], 1-min(1, q))
            o.data.attributes.remove(o.data.attributes["sw"])
    export("terrain", name)
def lite(c, t): return mix(c, "ffffff", t)
def dim(c, t): return mix(c, "1a120e", t)
def win(t, e=.24): return min(1.0, max(0.0, (1-abs(t))/e))
# ------------------------------------------------------------------ stones, blobs, blades
STONES = ["e8dabc", "d8a662", "b8653f", "6f8096", "a5a29e", "efe8da", "c98f5a", "8c8a90", "c9b797"]
def stone(m, x, y, z, r, R, c, flat=.55, sq=None, big=False):
    """A round pebble lying on the ground: dark foot, one light dab on top."""
    n = 9 if big else 8 if r > .035 else 6; ph = R.random()*6; a0 = R.random()*3.14; sq = sq or R.uniform(.68, .95); pts = []
    for i in range(n): a = 2*math.pi*i/n+ph; q = r*R.uniform(.92, 1.08); u, v = math.cos(a)*q, math.sin(a)*q*sq; pts.append((u*math.cos(a0)-v*math.sin(a0), u*math.sin(a0)+v*math.cos(a0)))
    L = lambda k, h: [m.v(x+p[0]*k, y+p[1]*k, z+h) for p in pts]; h = r*flat
    b = L(1.0, h*.35); t = L(.62, h)
    if big: a = L(.93, -.01); m.strip(b, a, c, dim(c, .35))
    else: b = L(1.0, -.004)
    if r > .035: a, t = L(.88, h*.72), L(.52, h); m.strip(a, b, lite(c, .06), dim(c, .14)); m.strip(t, a, lite(c, .17), lite(c, .06))
    else: m.strip(t, b, lite(c, .10), dim(c, .12))
    m.f(t, lite(c, .24))
def blob(m, x, y, r, R, c, z=.004, n=8, h=.008, wild=.45, stretch=None):
    """A flat patch of moss or lichen with a ragged rim."""
    a0 = R.random()*6; s = stretch or R.uniform(.6, 1); P_ = []
    for i in range(n): a = 2*math.pi*i/n; q = r*R.uniform(1-wild, 1+wild*.4); u, v = math.cos(a)*q, math.sin(a)*q*s; P_.append((x+u*math.cos(a0)-v*math.sin(a0), y+u*math.sin(a0)+v*math.cos(a0)))
    e = [m.v(px, py, z-.004) for px, py in P_]; t = [m.v(x+(px-x)*.72, y+(py-y)*.72, z+h) for px, py in P_]; m.strip(t, e, c, dim(c, .22)); m.f(t, lite(c, .10))
def leaf(m, x, y, h, w, a, lean, c0, c1, c2, z=0, side=0.0, fine=False, k=1.0):
    """A broad tapered blade, folded along its rib, bending toward a; the tip is pale."""
    d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); o = Vector((x, y, z)); at = lambda t: o+(d+s*side*t)*(lean*h*t*t)+Vector((0, 0, h*(t-.22*lean*t*t*t)))
    rows = ((0, .55), (.55, 1.0)) if fine else ((0, .55), (.34, 1.0), (.70, .78)); cs = (c0, mix(c0, c1, .8)) if fine else (c0, mix(c0, c1, .55), mix(c1, c2, .45)); L = []
    for (t, q), c in zip(rows, cs): p = at(t); L.append((m.v(p+s*w*q), m.v(p+d*w*.35*q), m.v(p-s*w*q), c, k*h*3.2*t*t))
    for A, B in zip(L, L[1:]):
        m.f((B[0], A[0], A[1], B[1]), [B[3], A[3], A[3], B[3]], sway=[B[4], A[4], A[4], B[4]]); m.f((B[1], A[1], A[2], B[2]), [dim(B[3], .14), dim(A[3], .14), dim(A[3], .14), dim(B[3], .14)], sway=[B[4], A[4], A[4], B[4]])
    A = L[-1]; e = m.v(at(1)); q = k*h*3.2; m.f((e, A[0], A[1]), [c2, A[3], A[3]], sway=[q, A[4], A[4]]); m.f((e, A[1], A[2]), [mix(c2, A[3], .25), dim(A[3], .14), dim(A[3], .14)], sway=[q, A[4], A[4]])
GREENS = ("4f8a30", "7fb040", "d3e88e"); STRAW = ("8f7c38", "c9ab4e", "f3e2a0")
def clump(m, x, y, n, h, R, cs=GREENS, spread=.06, w=.023, fine=False):
    h *= 1.28
    ph = R.random()*6
    for i in range(n): a = ph+2*math.pi*(i+R.uniform(-.3, .3))/n; q = spread*R.uniform(.2, 1); leaf(m, x+math.cos(a)*q, y+math.sin(a)*q, h*R.uniform(.62, 1.08), w*R.uniform(.8, 1.15), a, R.uniform(.35, .85), *cs, fine=fine)
def petals(m, x, y, z, s, n, c, e, R, sway, cup=.2, inner=.42, dome=.32):
    ph = R.random()*6; tip = [m.v(x+math.cos(ph+math.pi*j/n)*s*(1 if j % 2 == 0 else inner), y+math.sin(ph+math.pi*j/n)*s*(1 if j % 2 == 0 else inner), z+(s*cup if j % 2 == 0 else 0)) for j in range(2*n)]; k = m.v(x, y, z)
    for j in range(2*n): i = (j+1) % (2*n); m.f((k, tip[j], tip[i]), [mix(c, e, .4), c, c], sway=[sway]*3)
    b = [m.v(x+math.cos(math.pi*2*j/5)*s*dome, y+math.sin(math.pi*2*j/5)*s*dome, z+s*.10) for j in range(5)]; t = m.v(x, y, z+s*.42)
    for j in range(5): m.f((t, b[j], b[(j+1) % 5]), [lite(e, .3), e, e], sway=[sway]*3)
FLOWER = dict(daisy=("fffaf0", "f5b62c", 7, .102, .12, .5), butter=("ffd23c", "d98f1c", 5, .088, .30, .80), blue=("6fa4f2", "fff0a8", 5, .084, .12, .80))
def bloom(m, gx, gy, kind, k, R, spread=.17):
    c, e, n, s, cup, inner = FLOWER[kind]; clump(m, gx, gy, 5, .11, R, spread=.09, fine=True)
    for i in range(k):
        a = 2*math.pi*(i+R.random()*.5)/k; q = spread*R.uniform(.35, 1); x, y, z = gx+q*math.cos(a), gy+q*math.sin(a), R.uniform(.14, .23); w = z*1.6
        f = [m.v(x+math.cos(u*2.094)*.008-math.cos(a)*.02, y+math.sin(u*2.094)*.008-math.sin(a)*.02, 0) for u in range(3)]; t = m.v(x, y, z)
        for u in range(3): m.f((t, f[u], f[(u+1) % 3]), ["86b548", "4f8a30", "4f8a30"], sway=[w, 0, 0])
        petals(m, x, y, z, s*R.uniform(.88, 1.1), n, c, e, R, w, cup, inner)
def shamrock(m, x, y, s, R, c="4c9a3c"):
    ph = R.random()*6; s *= 1.25
    for i in range(3):
        a = ph+rad(120*i); q = lambda u, v, h: m.v(x+(u*math.cos(a)-v*math.sin(a))*s, y+(u*math.sin(a)+v*math.cos(a))*s, h); r = q(.05, 0, .022); v = q(.72, 0, .024)
        for sg in (1, -1): p = [r, q(.45, -.42*sg, .034), q(.92, -.46*sg, .036), q(1.12, -.18*sg, .034), v]; m.f(p if sg > 0 else p[::-1], [dim(c, .2), c, lite(c, .16), lite(c, .10), dim(c, .10)] if sg > 0 else [dim(c, .10), lite(c, .10), lite(c, .16), c, dim(c, .2)])
def boulderm(x, y, r, seed, c="9a979c", moss="6f8c38", sink=.38, sq=(1.1, .9, .8), cover=.05, detail=3):
    """A round stone sunk into the ground, moss spilling over its top."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=r); off = Vector((seed*7.3, seed*3.1, seed))
    for v in bm.verts:
        v.co *= 1+.30*noise.noise(v.co*(1.1/r)+off); v.co = Vector((v.co.x*sq[0], v.co.y*sq[1], v.co.z*sq[2]))
    bmesh.ops.dissolve_limit(bm, angle_limit=.09, verts=bm.verts[:], edges=bm.edges[:]); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.z for v in f.verts) < -r*sink*.9], context="FACES"); bm.normal_update()
    ob = new_obj("boulder", bm, c); me = ob.data; la = me.color_attributes["Col"].data
    for l in me.loops:
        p, n = me.vertices[l.vertex_index].co, me.vertices[l.vertex_index].normal; g = n.z*.55+noise.noise(p*(1.5/r)+off)*.75-cover-.28; k = max(0, min(1, g*7+.5))
        base = mix(mix(c, "66646e", max(0, -n.z*.5+.25)), "cfcccc", max(0, n.z)*.5); la[l.index].color = (*mix(base, mix(moss, "a3b856", max(0, min(1, p.z/r-.3))), k), 1)
    return place(ob, (x, y, r*sink), (0, 0, seed*47))
def pebbles(m, spots, R, cols=STONES, z=0, flat=.55):
    for x, y, r in spots: stone(m, x, y, z, r, R, R.choice(cols), flat, big=r > .075)
def scatter(R, n, r0, r1, ok, taken=None, tries=60):
    out = taken if taken is not None else []
    for _ in range(n):
        for _ in range(tries):
            r = R.uniform(r0, r1); x, y = R.uniform(-1, 1), R.uniform(-.9, .9)
            if ok(x, y, r) and all((x-a)**2+(y-b)**2 > ((r+c)*.93)**2 for a, b, c in out): out.append((x, y, r)); break
    return out
RIVER = [["a8431f", "8f3d22", "b9713a", "8f8a84"], ["4f6076", "6f7c8e", "8b8883", "455360"], ["cbb58f", "b4925f", "a8957a", "8b8883"], ["96502f", "62707c", "bb8240", "d8ccb4"]]
def drift(m, R, n, spot, ok, s, r0=.026, r1=.068):
    """River gravel: small round stones lying close together in families of one colour."""
    fam = [(R.uniform(0, 1), R.uniform(0, 1), R.choice(RIVER)) for _ in range(4)]
    for _ in range(n):
        a, b, cols = R.choice(fam)
        for _ in range(14):
            r = r0+(r1-r0)*R.random()**2; x, y, z = spot(a+R.gauss(0, .15), b+R.gauss(0, .24))
            if ok(x, y, r) and all((x-p)**2+(y-q)**2 > ((r+c)*.86)**2 for p, q, c in s): s.append((x, y, r)); stone(m, x, y, z, r, R, R.choice(cols), .5); break
def inhex(x, y, m=0): return max(abs(y), abs(x*APO+y*.5), abs(x*APO-y*.5)) < APO-m
# ------------------------------------------------------------------ tops
BASE = "97b950"
def turf(seed):
    """Flat turf: calm lighter middle, deeper band, a thin bright rim. The game tints it for each height."""
    R = rng(seed); m = M(); n = 3; k = []
    for q, z, c, j in ((.42, 0, mix(BASE, "e2e07a", .17), .05), (.72, 0, mix(BASE, "a8c455", .3), .03), (.90, 0, mix(BASE, "4f8433", .20), .02), (.948, 0, mix(BASE, "4f8433", .10), 0), (.962, 0, mix(BASE, "f2f6a8", .34), 0), (.992, -.020, mix(BASE, "d8e58a", .18), 0)):
        k.append((lay(m, [(x*(1+R.uniform(-j, j)), y*(1+R.uniform(-j, j))) for x, y in hexring(q, n)], z), c))
    m.fan(m.v(0, 0, 0), k[0][0], mix(BASE, "ecec8a", .26), k[0][1])
    for (a, ca), (b, cb) in zip(k, k[1:]): m.strip(a, b, ca, cb)
    fam = [R.random() for _ in range(5)]
    for i in range(44):   # short combed blades in families along the rim; the middle stays calm
        u = (R.choice(fam)+R.gauss(0, .045)) % 1; e = u*6; j = int(e); a, b = (Vector((math.cos(rad(60*q)), math.sin(rad(60*q)))) for q in (j, j+1)); f_ = R.uniform(0, 1)**.6; p = a.lerp(b, e-j)*(.62+.28*f_); g = (b-a).normalized(); out = Vector((g.y, -g.x)); d = (g*(1 if fam[0] > .5 else -1)+out*R.uniform(-.2, .7)).normalized(); s = Vector((-d.y, d.x)); L = R.uniform(.09, .17); w = R.uniform(.012, .020); c = mix(BASE, "dcea8c" if R.random() < .55 else "3f7a2c", R.uniform(.30, .55))
        if not inhex(p.x+d.x*L, p.y+d.y*L, .05): continue
        A, B, C, D = m.v(p.x, p.y, .002), m.v(p.x+d.x*L*.4-s.x*w, p.y+d.y*L*.4-s.y*w, .010), m.v(p.x+d.x*L, p.y+d.y*L, .020), m.v(p.x+d.x*L*.4+s.x*w, p.y+d.y*L*.4+s.y*w, .010); m.f((A, B, C, D), [mix(c, BASE, .5), c, lite(c, .12), c])
    m.obj()
for i, n in enumerate("abc"): piece("turf_"+n, ao=0)(lambda i=i: turf(i+1))
def outline(seed, chips, deep=.035):
    """The hexagon rim with a few chips knocked out; corners and long straight runs stay."""
    R = rng(seed); out = []; hit = set(R.sample(range(24), chips))
    for i, (x, y) in enumerate(hexring(.99, 4)):
        p = Vector((x, y)); out.append(p*(1-R.uniform(.4, 1)*deep) if i in hit and i % 4 else p)
    return out
def slabs(m, seed, sites, tones, light, dark, floor, chips=5, gap=(.004, .022), bev=.016, wob=.035, tone=.05):
    """A flat top broken into a few big flush plates by long, wandering cracks."""
    R = rng(seed); polys = cells([Vector(s) for s in sites], outline(seed, chips), 0); key = lambda p: (round(p.x, 3), round(p.y, 3)); count = {}; wide = {}
    ek = lambda a, b: tuple(sorted((key(a), key(b))))
    for q in polys:
        for i, a in enumerate(q): e = ek(a, q[(i+1) % len(q)]); count[e] = count.get(e, 0)+1
    def g(p): k = key(p); wide.setdefault(k, R.uniform(*gap)); return wide[k]
    def walk(a, b):
        """points from a up to b, the same bends whichever side asks"""
        e = ek(a, b); inner = count[e] == 2
        if not inner: return [(a, False)]
        fwd = e[0] == key(a); p, q = (a, b) if fwd else (b, a); r = rng(hash(e)); n = max(1, int((q-p).length/.13)); s = (q-p).normalized(); s = Vector((-s.y, s.x)); L = [(p.lerp(q, i/n)+s*(r.uniform(-wob, wob) if 0 < i < n else 0), g(p)*(1-i/n)+g(q)*i/n) for i in range(n+1)]
        L = L if fwd else L[::-1]; return [(v, True, w) for v, w in L[:-1]]
    for q in polys:
        if len(q) < 3: continue
        o = []
        for i, a in enumerate(q): o += walk(a, q[(i+1) % len(q)])
        N = len(o); c = mix(R.choice(tones), "ffffff" if R.random() < .5 else "000000", R.uniform(0, tone)); T = []; A = []; Wl = []; dz = -R.uniform(0, .006)
        worn = [R.uniform(.026, .085) for _ in range(N)]
        for i in range(N):
            p = o[i][0]; e0, e1 = o[i-1], o[i]; d0, d1 = (p-o[i-1][0]).normalized(), (o[(i+1) % N][0]-p).normalized(); n0, n1 = Vector((-d0.y, d0.x)), Vector((-d1.y, d1.x))
            w0 = o[i][2] if e0[1] and len(o[i]) > 2 else (g(p) if e0[1] else 0); w1 = (o[i][2] if len(o[i]) > 2 else g(p)) if e1[1] else 0
            def off(u, v):
                det = n0.x*n1.y-n0.y*n1.x
                if abs(det) < .2: return (n0+n1).normalized()*max(u, v) if (n0+n1).length > .2 else n0*u
                q = Vector(((u*n1.y-v*n0.y)/det, (v*n0.x-u*n1.x)/det)); return q if q.length < 3*max(u, v)+.001 else q*((3*max(u, v)+.001)/q.length)
            s = off(w0, w1); s2 = off(w0+(bev if e0[1] else worn[i]), w1+(bev if e1[1] else worn[i]))
            A.append(p+s); T.append(p+s2)
        t = [m.v(p.x, p.y, dz) for p in T]; a = [m.v(p.x, p.y, dz-bev*.9) for p in A]; w = [m.v(p.x, p.y, -.07) for p in A]
        m.f(t, [mix(c, light, R.uniform(.0, .22)) for _ in t])
        rim = [not (o[i][1] and o[i-1][1]) for i in range(N)]; m.strip(t, a, lambda i: mix(c, light, .38 if rim[i] else .25), lambda i: mix(c, light, .60 if rim[i] else .5))
        for i in range(N): j = (i+1) % N; k = 0 if not o[i][1] else .5; e = dark if o[i][1] else mix(c, dark, .08); m.f((a[i], w[i], w[j], a[j]), [mix(c, dark, k), e, e, mix(c, dark, k)], smooth=False)
    r0, r1, r2 = lay(m, hexring(.90, 1), -.055), lay(m, hexring(.93, 1), -.030), lay(m, hexring(.99, 1), -.034); m.f(r0, floor); m.strip(r0, r1, floor, mix(tones[2], dark, .45)); m.strip(r1, r2, mix(tones[2], dark, .45), mix(tones[2], light, .2))
BROWN_T = ["8a5f40", "916646", "82593b"]; GREY_T = ["9d9aa6", "a7a4af", "94919e"]
RSITES = ([(-.45, .30), (.42, .38), (.05, -.45)], [(-.30, -.42), (.52, -.12), (-.18, .45)], [(-.55, -.10), (.10, .52), (.40, -.38), (-.05, -.62)])
for i, n in enumerate("abc"):
    def f(i=i):
        m = M(); slabs(m, 40+i, RSITES[i], BROWN_T, "c79a6e", "3a2318", "2e1b12", 0, gap=(.002, .011)); R = rng(i+3)
        for x, y, r in scatter(R, 5, .022, .05, lambda x, y, r: inhex(x, y, .10) and not inhex(x, y, .28)): stone(m, x, y, 0, r, R, R.choice(["b98a5e", "8c6242", "c79c70"]), .6)
        if i == 2:
            for _ in range(4): blob(m, .52+R.uniform(-.1, .1), .42+R.uniform(-.1, .08), R.uniform(.05, .1), R, "6f8234")
        m.obj()
    piece("rock_"+n, ao=.25, reach=.12)(f)
CSITES = ([(-.48, .34), (.30, .48), (.46, -.26), (-.28, -.44), (.02, .04)], [(-.52, -.12), (.02, .50), (.50, .10), (.02, -.48)], [(-.42, .46), (.44, .34), (-.36, -.36), (.36, -.50)])
for i, n in enumerate("abc"):
    def f(i=i):
        m = M(); slabs(m, 60+i, CSITES[i], GREY_T, "d2d0da", "2b2935", "24222c", 7, gap=(.003, .015), bev=.02, wob=.04); R = rng(i+9)
        for _ in range(6):   # moss and lichen gather near the rim, in families
            a = R.random()*6.28; cx, cy = math.cos(a)*.72, math.sin(a)*.64; c = R.choice(["67762f", "5b6d2b", "747e35"]); tx, ty = -math.sin(a), math.cos(a)
            for k in range(R.randint(4, 7)):
                u, r = R.gauss(0, .15), R.uniform(.04, .10)*(1 if k else 1.3); x, y = cx+tx*u+R.gauss(0, .035), cy+ty*u+R.gauss(0, .035)
                if inhex(x, y, .04+r*.5): blob(m, x, y, r, R, mix(c, "9a9c50", R.uniform(0, .3)), z=.003+k*.0012, n=9, h=.0035, wild=.6)
        for _ in range(3): x, y = R.uniform(-.5, .5), R.uniform(-.5, .5); blob(m, x, y, R.uniform(.018, .03), R, "c4c2cc", n=5, h=.002)
        m.obj()
    piece("crag_"+n, ao=.25, reach=.12)(f)
def snow(seed):
    """One thick soft pillow: higher in the middle than at the rim, a rounded lip that hangs over unevenly, a few long wind ridges."""
    R = rng(seed); m = P(); n = 6; N = 6*n; dirx = R.uniform(.3, .7); soft = lambda i, k: .55*math.sin(i*2*math.pi/N*2+seed*1.7+k)+.45*math.sin(i*2*math.pi/N*5+seed*3.1+k*2)
    def H(x, y):
        k = min(1, max(0, (APO-max(abs(y), abs(x*APO+y*.5), abs(x*APO-y*.5)))/.30)); u = y*math.cos(dirx)+x*math.sin(dirx); v = -y*math.sin(dirx)+x*math.cos(dirx)
        s = math.sin(12.5*u+1.5*math.sin(2.3*v+seed)+seed)*min(1, max(0, .5+.9*math.sin(1.7*v+u*2.1+seed*2))); k = k*k*(3-2*k); return k*(.044+.013*s)+.010, s*k
    def pts_(q):          # corners knocked round, more so toward the rim
        out = []
        for i, (x, y) in enumerate(hexring(q, n)): c = min(i % n, n-i % n); f = 1-(.026 if c == 0 else .006 if c == 1 else 0)*max(0, (q-.6)/.4); out.append((x*f, y*f))
        return out
    rings = []
    for q in (.12, .24, .36, .48, .60, .72, .83, .92):
        pts = pts_(q); hs = [H(x, y) for x, y in pts]; rings.append(([m.v(x, y, h) for (x, y), (h, s) in zip(pts, hs)], [mix("ffffff", "a9c0e6", max(0, -s)*.85) for h, s in hs]))
    c = m.v(0, 0, H(0, 0)[0]); m.fan(c, rings[0][0], "fbfdff", lambda i: rings[0][1][i])
    for (a, ca), (b, cb) in zip(rings, rings[1:]): m.strip(a, b, lambda i: ca[i], lambda i: cb[i])
    P2 = lambda q, z: [m.v(x*(1+.026*soft(i, q)), y*(1+.026*soft(i, q)), z(i) if callable(z) else z) for i, (x, y) in enumerate(pts_(q))]
    drop = [-.17-.065*(1+soft(i, 1.3))-R.uniform(0, .02) for i in range(N)]; e, o, o2, d = P2(1.03, .000), P2(1.085, -.046), P2(1.10, -.105), P2(1.075, lambda i: drop[i]); u = lay(m, hexring(.99, n), lambda i: drop[i]+.012)
    m.strip(rings[-1][0], e, lambda i: rings[-1][1][i], "ffffff"); m.strip(e, o, "ffffff", "f8fbff"); m.strip(o, o2, "f8fbff", "e4edfa"); m.strip(o2, d, "e4edfa", "b4c9ea"); m.strip(d, u, "a3bbe0", "8ea9d2")
    ring_ = [(m.V[i][0]*.985, m.V[i][1]*.985) for i in d]
    for i in range(N):
        if R.random() < .62:
            j = (i+1) % N; t = R.uniform(.2, .8); p = Vector(ring_[i]).lerp(Vector(ring_[j]), t); L = R.choice([.12, .20, .30, .44])*R.uniform(.85, 1.15); r = .018+L*.075; z = (drop[i]+drop[j])/2+.03; a = [m.v(p.x+math.cos(k*1.571)*r, p.y+math.sin(k*1.571)*r, z) for k in range(4)]; b = m.v(p.x, p.y, z-L)
            for k in range(4): m.f((a[(k+1) % 4], a[k], b), ["cfeafc", "cfeafc", "8fd0f4"])
    m.obj()
for i, n in enumerate("ab"): piece("snow_"+n, ao=.2, reach=.2)(lambda i=i: snow(i+2))
SAND = "d9b679"
def sandtop(seed):
    """A bank of river sand: wind ripples in one long bend, the same bright rim as the turf."""
    R = rng(seed); m = M(); k = []
    S_ = "e2b664"
    for q, z, c, j in ((.42, .010, lite(S_, .10), .05), (.74, .004, S_, .03), (.90, 0, mix(S_, "b98f55", .22), .02), (.948, 0, mix(S_, "b98f55", .30), 0), (.962, 0, lite(S_, .38), 0), (.992, -.020, mix(S_, "f3dfae", .4), 0)): k.append((lay(m, [(x*(1+R.uniform(-j, j)), y*(1+R.uniform(-j, j))) for x, y in hexring(q, 3)], z), c))
    m.fan(m.v(0, 0, .012), k[0][0], lite(S_, .16), k[0][1])
    for (a, ca), (b, cb) in zip(k, k[1:]): m.strip(a, b, ca, cb)
    turn_ = R.uniform(.2, .6); at = lambda u, v: (u*math.cos(turn_)-v*math.sin(turn_), u*math.sin(turn_)+v*math.cos(turn_))
    for r in range(4):
        v0 = -.52+.34*r+R.uniform(-.05, .05); a, b = R.uniform(-.75, -.2), R.uniform(.15, .75); K = 9; pts = [(a+(b-a)*i/K, v0+.050*math.sin(2.6*(a+(b-a)*i/K)+1.0)+.012*math.sin(9*i/K+r)) for i in range(K+1)]; rows = [[], [], []]
        for i, (u, v) in enumerate(pts):
            w = math.sin(math.pi*i/K)**.7
            for q, (dv, h) in enumerate(((.050*w, .003), (0, .010+.010*w), (-.040*w, .003))): x, y = at(u, v+dv); f = max(abs(y), abs(x*APO+y*.5), abs(x*APO-y*.5)); g = min(1, .74/max(f, 1e-6)); rows[q].append(m.v(x*g, y*g, h))
        m.strip(rows[0], rows[1], S_, lite(S_, .22), closed=False); m.strip(rows[1], rows[2], lite(S_, .22), mix(S_, "a97f49", .32), closed=False)
    m.obj()
for i, n in enumerate("ab"): piece("sand_"+n, ao=0)(lambda i=i: sandtop(i+61))
def bed(seed, deep=False):
    R = rng(seed); m = P(); c = "6c7462" if deep else "7f7b68"; a = lay(m, [(x*R.uniform(.9, 1.1), y*R.uniform(.9, 1.1)) for x, y in hexring(.5, 2)], 0); b = lay(m, hexring(1.0, 2), 0); cs = [mix(c, "98907a" if not deep else "8d9178", R.uniform(0, .35)) for _ in a]; m.fan(m.v(0, 0, 0), a, c, lambda i: cs[i]); m.strip(a, b, lambda i: cs[i], c)
    m.W = [[1]*len(w) for w in m.W]          # here the tile shader paints the closed bed of gravel
    ok = lambda x, y, r: inhex(x, y, r*.8); s = []
    if deep: scatter(R, 3, .10, .17, ok, s); scatter(R, 5, .04, .08, ok, s); pebbles(m, s, R, ["5f6c74", "7b8288", "6a6f66", "8b8f8a"])
    else: scatter(R, 3, .10, .15, ok, s); scatter(R, 6, .055, .085, ok, s); pebbles(m, s, R)
    m.obj()
for i, n in enumerate("abc"): piece("bed_"+n, ao=.25, reach=.12)(lambda i=i: bed(i+20))
for i, n in enumerate("ab"): piece("deep_"+n, ao=.25, reach=.12)(lambda i=i: bed(i+30, True))
# ------------------------------------------------------------------ sides: one face of one level, laid along an edge
WR = APO*.984
def face(m, t, o, z): A = WR+o; return m.v(t*A/R3, A, z)
def wall(m, seed, Z, off, cols, dark="24140e", wave=.030, out=.040, cracks=(0, 1), chip=None, rough=.0, flat=False, inset=.040, through=None, mid=0.0, edge=.24, glow="ffffff"):
    """Courses of stone from 0 down to -LEVEL. At the corners every variant is alike, so faces meet and levels stack. through: a crack that runs down all courses."""
    R = rng(seed); K = len(Z)-1; wv = [[R.uniform(-wave, wave) for _ in range(5)] for _ in Z]; wv[0] = wv[-1] = [0]*5
    def zat(r, t): u = (t+1)*2; i = min(3, int(u)); f = u-i; return Z[r]+win(t)*(wv[r][i]*(1-f)+wv[r][i+1]*f)
    prev = 0
    for r in range(K):
        cr = [through+R.uniform(-.10, .10)] if through is not None else []; cr += [c for c in [R.uniform(-.6, .6) for _ in range(R.randint(*cracks))] if all(abs(c-q) > .4 for q in cr)]; cr.sort(); cw = R.uniform(.022, .042); T = [(t, 0) for t in ((1, .8, -.8, -1) if mid else (1, .76, .5, 0, -.5, -.76, -1)) if abs(t) > .7 or all(abs(t-c) > .001 for c in cr)]+[(c+d, k) for c in cr for d, k in ((cw, 0), (0, 1), (-cw, 0))]
        for t in ((.55, .28, .02, -.26, -.54) if mid else ()): T += [(t+R.uniform(-.10, .10), 0)] if all(abs(t-c) > .20 for c in cr) else []
        T.sort(reverse=True); blocks = [R.uniform(-out*.6, out) for _ in range(len(cr)+1)]; tone = [R.uniform(-.09, .09) for _ in blocks]; n = 5 if mid else 4; rows = [[] for _ in range(n)]; cc = [[] for _ in range(n)]; c0 = cols[r]
        for t, crack in T:
            b = sum(1 for c in cr if t < c); w = win(t, .2); o = off[r]+(chip[r] if chip and abs(t) == 1 else 0)+w*(blocks[b]+R.uniform(-rough, rough))-(.06 if crack else 0); zt, zb = zat(r, t), zat(r+1, t); back = min(o, prev)-inset-.022
            c = mix(c0, "ffe2b8" if tone[b] > 0 else "1a0f0a", abs(tone[b])*w); cd = mix(c, dark, .75) if crack else c
            L = [(back, zt-.001, mix(cd, dark, .35) if r else mix(c, glow, edge)), (o, zt-.016, mix(cd, glow, .0 if crack else edge)), (o-.004, zb+.026, dim(cd, .10)), (o-inset*.9, zb-.005, mix(cd, dark, .80))]
            tm = t
            if mid: f_ = R.uniform(-.10, .10)*w; L = [(a_, b_, lite(k_, f_) if f_ > 0 else dim(k_, -f_)) for a_, b_, k_ in L]; L.insert(2, (o+w*R.uniform(-mid, mid*.4), (zt*.5+zb*.5)+w*R.uniform(-.16, .16), lite(cd, .05) if R.random() < .5 else dim(cd, .10))); tm = t+w*(.09*math.sin(seed*3+r) if crack else R.uniform(-.05, .05))
            for k, (oo, zz, kk) in enumerate(L): rows[k].append(face(m, tm if mid and k == 2 else t, oo, zz)); cc[k].append(kk)
        for k in range(n-1):
            a, b, ca, cb = rows[k], rows[k+1], cc[k], cc[k+1]; m.strip(a, b, lambda i: ca[i], lambda i: cb[i], closed=False, smooth=not flat)
        prev = off[r]
def bands(m, seed, Z, off, cols, wave=.05, cleft=None, dark="2a160e", glow="ffc98c", edge=.22, slip=.03, top=True, gape=(1, 1)):
    """Layered earth as ONE carved sheet: bands of uneven thickness that swell and thin along the face, a soft lit upper edge and a shadowed underside.
    Corners and the levels' seams are alike in every variant, so faces meet and stack; a cleft stands at one place, so it runs on through every level."""
    R = rng(seed); K = len(Z)-1; T = [1, .80, .55, .28, 0, -.28, -.55, -.80, -1]; ph = [(R.uniform(0, 6.3), R.uniform(1.6, 4.6), wave*R.uniform(.35, 1.25), R.uniform(-.014, .014)) for _ in Z]; bend = [R.uniform(-.012, .012) for _ in range(40)]
    if cleft is not None: w = .060; T = [t for t in T if abs(t-cleft) > .12 or abs(t) == 1]+[cleft+w, cleft+w*.35, cleft-w*.35, cleft-w]
    T.sort(reverse=True); inner = lambda t: cleft is not None and abs(t-cleft) < .03
    def zat(r, t):
        if r == 0 and top: return Z[r]
        if r in (0, K): return Z[r]+win(t, .4)*(.016+.016*math.sin(1.1+t*4.3))   # the same bend at every level's seam
        return Z[r]+win(t, .4)*(ph[r][2]*math.sin(ph[r][0]+t*ph[r][1])+bend[(r*9+int(round((t+1)*4))) % 40]+(slip*(1 if t < cleft else -1)*win(t-cleft, .9) if cleft is not None else 0))
    drift = [0]+[R.choice((-1, 1))*R.uniform(.035, .085) for _ in range(K-1)]+[0]
    side = lambda t: 0 if cleft is None or t > cleft else 1
    push = [[R.uniform(-.010, .016) for _ in range(2)] for _ in range(K)]; tone = [[R.uniform(-.07, .07) for _ in range(2)] for _ in range(K)]; rows = []
    for r in range(K):
        L = [[], [], [], []]; nxt = off[min(r+1, K-1)]
        for t in T:
            q = win(t, .3); o = off[r]+q*(push[r][side(t)]+R.uniform(-.012, .010)); zt, zb = zat(r, t), zat(r+1, t); c = mix(cols[r], "ffd9a8" if tone[r][side(t)] > 0 else "1a0f0a", abs(tone[r][side(t)])*q); t2 = t
            near = cleft is not None and abs(t-cleft) < .07 and abs(t) < 1
            back = min(o, nxt if r < K-1 else o)-.014
            for k, (oo, zz, kk) in enumerate(((o, zt-(.010 if r else 0), mix(c, glow, edge)), (o+.004, zt-.030, c), (o+.002, zb+.030, dim(c, .16)), (back if r < K-1 else o-.004, zb+.004 if r < K-1 else zb-.004, mix(c, dark, .55 if r < K-1 else .42)))): 
                if near:   # the cleft wanders, and narrows as it goes down
                    f = (r+(0, .08, .92, 1)[k])/K; g = gape[0]*(1-f)+gape[1]*f; u = (0, .08, .92, 1)[k]; t2 = cleft+drift[r]*(1-u)+drift[r+1]*u+(t-cleft)*max(g, .05)
                    if inner(t): oo -= .11*min(1, g*1.3); kk = mix(kk, dark, .80*min(1, g*2.2))
                L[k].append((face(m, t2, oo, zz), kk))
        rows += L
    if not top: rows.insert(0, [(face(m, t, off[0]-.10, Z[0]+.06), mix(cols[0], dark, .7)) for t in T])          # a shelf that reaches back and up behind the course above, so no slit opens
    rows.append([(face(m, t, off[K-1]-(.11*min(1, gape[1]*1.3) if inner(t) else .016), Z[K]-.004), mix(cols[-1], dark, .5)) for t in T]); rows.append([(face(m, t, off[K-1]-.050, Z[K]-.11), mix(cols[-1], dark, .7)) for t in T])   # and down behind the course below
    for x, y in zip(rows, rows[1:]): m.strip([q[0] for q in x], [q[0] for q in y], lambda i: x[i][1], lambda i: y[i][1], closed=False, smooth=False)
RUST, ORANGE, TAN, AMBER, UMBER, CAP = "93492a", "b2642f", "84502f", "bd7a3e", "663923", "8a5d3f"
CLAY = dict(cap=([0, -.23, -.47, -.7], [.006, -.006, .006], [CAP, UMBER, ORANGE]),
            clay=([0, -.30, -.43, -.7], [-.004, .010, -.006], [TAN, AMBER, UMBER]),
            loam=([0, -.21, -.50, -.7], [.004, -.006, .006], [RUST, "6e3e26", ORANGE]))
def root(m, t, L, R, w=.017):
    """A root feeling its way down the bank."""
    A = WR+.012; x = t*.5; pts = [Vector((x, A-.02, -.10)), Vector((x+R.uniform(-.02, .02), A+.016, -.10-L*.35)), Vector((x+R.uniform(-.06, .06), A+.012, -.10-L*.7)), Vector((x+R.uniform(-.10, .10), A-.006, -.10-L))]
    o = [tube(pts, [w, w*.8, w*.55, .002], "8a6743", 4)]
    for k in (1, 2): d = R.choice((-1, 1))*R.uniform(.05, .10); o.append(tube([pts[k], pts[k]+Vector((d*.6, .006, -L*.16)), pts[k]+Vector((d, -.010, -L*.34))], [w*.6, w*.4, .002], "8a6743", 3))
    return [fade(q, "5f4430") for q in o]
for i, n in enumerate("abc"):
    def f(i=i):
        m = M(); R = rng(i+70); bands(m, i+71, [-.055, -.27, -.47, -.7], [-.006, .002, -.006], ["96572f", "744528", "5f3a24"], wave=.045, edge=.14); A = WR
        for _ in range((1, 4, 2)[i]): p = Vector((R.uniform(-.38, .38), A-.012, R.choice((-.30, -.48, -.62)))); pebble(m, p.x, p.y, p.z, R.uniform(.022, .042), i, R.choice(["a89070", "8f8880", "b7a284"]), .6, (0, 1, 0), (-1, 0, 0))
        m.obj()
        if i: [root(m, t, L, R) for t, L in (((-.5, .42), (.36, .30)) if i == 1 else ((.55, .50),))]
    piece("bank_"+n, ao=.22, reach=.12)(f)
for s in CLAY:
    for i, n in enumerate("abc"):   # c: the face with the cleft
        def f(s=s, i=i):
            m = M(); Z, off, cols = CLAY[s]; bands(m, ord(s[0])*3+i*17, Z, off, cols, cleft=.20 if i == 2 else None, top=s == "cap", gape=dict(cap=(1.7, .95), clay=(.95, .60), loam=(.60, 0))[s]); m.obj()
        piece("wall_%s_%s" % (s, n), ao=.22, reach=.10)(f)
def cushion(m, x, s0, r, th, R, flat=1.0, warm=0.0):
    """One round lobe of moss. s runs over the rim: minus = on top, plus = down the face; it follows the bend."""
    n = 11; ph = R.random()*6; w = [1+.13*math.sin(2*2*math.pi*i/n+ph)+.09*math.sin(3*2*math.pi*i/n+ph*2) for i in range(n)]; c = mix("5d6b36", "7b7a45", R.uniform(0, .5)+warm)
    def at(u, s, h):
        b = min(1, max(-1, s/.045)); a = rad(45+45*b); y, z = APO-.010+min(s, 0), -max(s, 0); return m.v(x+u, y+math.sin(a)*(h+.012), z+math.cos(a)*(h+.006))
    L = []
    for q, h in ((1, -.030), (.93, .30*th), (.62, .82*th), (.25, th)): L.append([at(math.cos(2*math.pi*i/n)*r*q*w[i], s0+math.sin(2*math.pi*i/n)*r*q*w[i]*flat, h) for i in range(n)])
    tone = lambda q: lambda i: mix(mix(c, "a2a660", .45*q), "56652a", max(0, math.sin(2*math.pi*i/n))*.55*(1-q*.6))
    for (a, ca), (b, cb) in zip(((L[0], tone(-.4)), (L[1], tone(.1)), (L[2], tone(.6))), ((L[1], tone(.1)), (L[2], tone(.6)), (L[3], tone(1)))): m.strip(b, a, cb, ca)
    m.f(L[3], mix(c, "a2a660", .50))
MOSS = dict(a=((-.24, .02, .115, .040), (-.08, .07, .145, .050), (.10, .00, .120, .042), (.24, .05, .090, .034), (-.12, .20, .080, .034), (.33, -.03, .055, .024)),
            b=((.20, .05, .130, .048), (.05, -.01, .100, .038), (-.09, .03, .080, .032), (.24, .19, .070, .030), (-.24, .00, .060, .026)),
            c=((-.05, .30, .110, .036), (.09, .315, .080, .032), (-.17, .315, .070, .028), (.02, .38, .050, .022)), d=((.14, .46, .100, .034), (.00, .475, .075, .030), (.25, .48, .055, .024), (-.26, .20, .070, .026)))
for n in MOSS:       # a, b: grown over a rim; c, d: small patches on ledges in the middle of a wall
    def f(n=n):
        m = P(); R = rng(ord(n)); [cushion(m, x, s0, r, th, R, .92 if n in "ab" else .55, .12 if n in "cd" else 0) for x, s0, r, th in MOSS[n]]; m.W = [[1]*len(w) for w in m.W]; m.obj()          # alpha 0: the tile shader leaves it olive
    piece("moss_"+n, ao=.25, reach=.08)(f)
for i, n in enumerate("ab"):
    def f(i=i):
        """Old roots that come out of the cliff's foot and feel their way down."""
        R = rng(i+31); o = []
        for x0, z0, k in (((-.12, -.24, 3), (.26, -.40, 2)) if i == 0 else ((.16, -.30, 4),)):
            for j in range(k):
                x1 = x0+(j-(k-1)/2)*R.uniform(.075, .11); A = WR+.010; o.append(tube([Vector((x0+(j-(k-1)/2)*.022, A-.03, z0+.02)), Vector((x0*.6+x1*.4, A+.020, z0-.06)), Vector((x1, A+.024, z0-(.66+z0)*.55)), Vector((x1+R.uniform(-.03, .03), A+.012, -.655+R.uniform(0, .06)))], [.032, .030, .022, .006], R.choice(["97704a", "8a6340", "a67e55"]), 5))
        for q in o: fade(q, "5a3d28")
    piece("roots_"+n, ao=.3, reach=.10)(f)
GRANITE = ("a29d9f", "999498", "aaa5a6")
def hewn(m, seed, col0, top, crack=None, tall=None):
    """One course of granite, hewn: a few flat upright planes with clear steps between them, pale chips on their edges, knocked-off corners.
    top: the course under the rim gets a bright edge. A lower one reaches up behind the course above it, and every course hangs a little over the one below: no slit, no level line."""
    R = rng(seed); K = 3+seed % 2; w = [R.uniform(.75, 1.35) for _ in range(K)]; q = sum(w); T = [1]
    for x in w: T.append(T[-1]-2*x/q)
    T[-1] = -1; off = [R.uniform(-.034, -.004) if (i+seed) % 2 else R.uniform(.018, .046) for i in range(K)]; CH = -.012; c1 = .026; hang = lambda t: .015+(.03+.085*abs(math.sin(t*3.1+seed*1.3)))*win(t, .25); dk = "24232c"
    S = []          # per plane: rows of (offset, height) at its left and right side
    for i in range(K):
        a, b = T[i], T[i+1]; o = off[i]; zm = -R.uniform(.20, .52); bulge = R.uniform(-.045, .026); ol, or_ = (CH if i == 0 else o), (CH if i == K-1 else o); tilt = R.uniform(-.08, .08)
        S.append(([(ol-.030, 0), (ol, -.030), (ol+(0 if i == 0 else bulge), zm+tilt), (ol, -.7-hang(a))], [(or_-.030, 0), (or_, -.030), (or_+(0 if i == K-1 else bulge), zm-tilt), (or_, -.7-hang(b))]))
    def on(i, t, z, up=.004):          # a point on plane i
        a, b = T[i], T[i+1]; f = (a-t)/(a-b); l = [(x[0]*(1-f)+y[0]*f, x[1]*(1-f)+y[1]*f) for x, y in zip(*S[i])]
        for (o0, z0), (o1, z1) in zip(l[1:], l[2:]):
            if z >= z1: g = (z0-z)/max(1e-6, z0-z1); return face(m, t, o0+(o1-o0)*max(0, g)+up, z)
        return face(m, t, l[-1][0]+up, z)
    for i in range(K):
        a, b = T[i], T[i+1]; l, r = S[i]; c = mix(col0, "ffffff" if R.random() < .5 else "4a4754", R.uniform(0, .10)); hi_l, hi_r = i > 0 and off[i] > off[i-1], i < K-1 and off[i] > off[i+1]; al, br = a-(c1 if hi_l else 0), b+(c1 if hi_r else 0)
        rows = [(face(m, al, *x), face(m, br, *y)) for x, y in zip(l, r)]; k0, k1, k2 = lite(c, .05), dim(c, .03), dim(c, .15)
        m.f((rows[0][0], rows[1][0], rows[1][1], rows[0][1]), mix(c, "f6f2ee", .55 if top else .06), smooth=False); up = l[2][0] > l[1][0]
        m.f((rows[1][0], rows[2][0], rows[2][1], rows[1][1]), [k1, k0, k0, k1] if not up else [k0, k1, k1, k0], smooth=False); m.f((rows[2][0], rows[3][0], rows[3][1], rows[2][1]), [k1, k2, k2, k1], smooth=False)
        foot = (face(m, al, l[3][0]-.06, l[3][1]-.01), face(m, br, r[3][0]-.06, r[3][1]-.01)); m.f((rows[3][0], foot[0], foot[1], rows[3][1]), mix(c, dk, .75), smooth=False)
        if not top: back = (face(m, a, l[0][0]-.06, .12), face(m, b, r[0][0]-.06, .12)); m.f((back[0], rows[0][0], rows[0][1], back[1]), dim(c, .22), smooth=False)
        for hi, t0, t1, side, j, nb in ((hi_l, al, a, l, i-1, 1), (hi_r, br, b, r, i+1, 0)):          # the prouder plane ends in a pale chipped edge, then steps back
            if not hi: continue
            other = S[j][nb]; e = [face(m, t1, x[0]-.014, x[1]) for x in side]; f_ = [face(m, t0, *x) for x in side]; g_ = [face(m, t1, min(x[0]-.014, y[0]), x[1]) for x, y in zip(side, other)]
            for u in range(3):
                pale = mix(c, "f4f0ec", .34 if u == 0 or R.random() < .6 else .12); quad = lambda p, q2: (p[u], p[u+1], q2[u+1], q2[u])
                if t1 > t0: m.f(quad(e, f_), pale, smooth=False); m.f(quad(g_, e), dim(c, .16), smooth=False)
                else: m.f(quad(f_, e), pale, smooth=False); m.f(quad(e, g_), dim(c, .16), smooth=False)
        if R.random() < .55 and not (top and i in (0, K-1)):          # a knocked-off corner: a pale facet lying on the plane
            t0 = al if R.random() < .5 else br; sg = -1 if t0 == al else 1; z0 = -.028; d1, d2 = R.uniform(.08, .16), R.uniform(.05, .12)
            if abs(al-br) > d1*1.4: p = [on(i, t0, z0, .003), on(i, t0, z0-d2, .003), on(i, t0+sg*d1, z0, .003)]; m.f(p if sg < 0 else p[::-1], mix(c, "f4f0ec", .34), smooth=False)
    if crack:          # one short crack that forks, with a lit lower lip
        i = max(range(1, K-1), key=lambda j: T[j]-T[j+1]); m0 = (T[i]+T[i+1])/2; z0 = -.030; W = (T[i]-T[i+1])*.5
        for pts, wd in ((((0, z0), (.16, z0-.10), (-.06, z0-.20), (.05, z0-.30)), .030), (((-.06, z0-.20), (-.34, z0-.29), (-.40, z0-.36)), .020), (((.05, z0-.30), (.30, z0-.37), (.34, z0-.46)), .018)):
            for (u0, za), (u1, zb) in zip(pts, pts[1:]):
                n_ = len(pts)-1; j = pts.index((u0, za)); wa, wb = wd*(1-j/n_), wd*(1-(j+1)/n_)+.002; q0, q1 = m0+u0*W*2*crack, m0+u1*W*2*crack; inn = lambda t: max(T[i+1]+.02, min(T[i]-.02, t))
                m.f((on(i, inn(q0+wa), za), on(i, inn(q1+wb), zb), on(i, inn(q1-wb), zb), on(i, inn(q0-wa), za)), dk, smooth=False); m.f((on(i, inn(q0-wa), za), on(i, inn(q1-wb), zb), on(i, inn(q1-wb-.020), zb), on(i, inn(q0-wa-.020), za)), mix(col0, "f4f0ec", .45), smooth=False)
    if tall is not None:          # one block that stands up across the seam and breaks its line
        i = tall; t0, t1 = T[i], T[i+1]; o = max(S[i][0][1][0], S[i][1][1][0])+.030; zt = R.uniform(.17, .25); c = mix(col0, "4a4754", .05); d = .028; X = lambda t, z, f: face(m, t, f, z); zl, zr = zt-R.uniform(.01, .06), zt; zb = -.7-hang((t0+t1)/2)
        A = [X(t0-d, zl-.03, o), X(t0-d, zb, o), X(t1+d, zb, o), X(t1+d+.10, zr-.02, o), X(t1+d, zr-.11, o)]; m.f([A[0], A[1], A[2], A[4], A[3]], [lite(c, .05), dim(c, .14), dim(c, .14), c, lite(c, .05)], smooth=False)
        B = [X(t0, zl-.03, o-.016), X(t0, zb, o-.016), X(t1, zb, o-.016), X(t1, zr-.11, o-.016), X(t1+.10, zr, o-.030), X(t0-.02, zl, o-.030)]; C = [X(t0, zl-.03, -.09), X(t0, zb, -.09), X(t1, zb, -.09), X(t1, zr-.11, -.09), X(t1+.10, zr+.01, -.09), X(t0-.02, zl+.01, -.09)]; pale = mix(c, "f4f0ec", .26)
        m.f((B[0], B[1], A[1], A[0]), pale, smooth=False); m.f((A[4], A[2], B[2], B[3]), pale, smooth=False); m.f((A[3], A[4], B[3], B[4]), mix(c, "f4f0ec", .34), smooth=False); m.f((B[5], A[0], A[3], B[4]), mix(c, "f4f0ec", .38), smooth=False); m.f((B[5], B[0], A[0]), pale, smooth=False)
        m.f((C[0], C[1], B[1], B[0]), dim(c, .2), smooth=False); m.f((B[3], B[2], C[2], C[3]), dim(c, .2), smooth=False); m.f((B[4], B[3], C[3], C[4]), dim(c, .1), smooth=False); m.f((C[5], B[5], B[4], C[4]), lite(c, .10), smooth=False); m.f((C[5], C[0], B[0], B[5]), dim(c, .1), smooth=False)
for i, n in enumerate("abc"):
    piece("wall_stone_"+n, ao=.2, reach=.14)(lambda i=i: (lambda m: (hewn(m, i+93, GRANITE[i], True, (None, 1, -1)[i]), m.obj()))(M()))
    piece("wall_hewn_"+n, ao=.2, reach=.14)(lambda i=i: (lambda m: (hewn(m, i+107, GRANITE[(i+1) % 3], False, (None, None, 1)[i], (None, 1, None)[i]), m.obj()))(M()))
for i, n in enumerate("abcs"):
    def f(i=i, n=n):
        """The turf's thick lip hanging over the bank, notched. Tinted like the turf."""
        R = rng(i+50); m = M(); N = 15; g = ((mix(BASE, "d8e58a", .18), mix(BASE, "5f9238", .25), mix(BASE, "33601f", .66), mix(BASE, "24481a", .8)) if n != "s" else (mix(SAND, "f3dfae", .4), mix(SAND, "b98f55", .2), mix(SAND, "94683a", .75), mix(SAND, "6d4a2a", .9))); T = [1-2*k/N for k in range(N+1)]; dz = []
        for k, t in enumerate(T): w = win(t, .14); dz.append(-.115-w*(.055*math.sin(k*1.9+i*2)*.5+R.uniform(-.018, .060)))
        P3 = lambda o, z: [m.v(t*(APO*.992+o)/R3, APO*.992+o, z(k) if callable(z) else z) for k, t in enumerate(T)]
        a, b, c, d = P3(0, -.020), P3(.012, -.060), P3(.004, lambda k: dz[k]), P3(-.035, lambda k: dz[k]-.012); m.strip(a, b, g[0], g[1], closed=False); m.strip(b, c, g[1], g[2], closed=False); m.strip(c, d, g[3], "2a2414", closed=False); m.obj()
    piece("lip_"+n, ao=0)(f)
# ------------------------------------------------------------------ strips along an edge, inside the lower hexagon: shore, river bank
def strip_in(m, left, right, prof, cols, seed, wob=.0, n=9):
    """prof: (distance from the edge, height). left/right: 'i' = the shore turns the corner, 'o' = it ends at a point of land."""
    R = rng(seed); jit = [0]+[R.uniform(-1, 1) for _ in range(n-1)]+[0]; jit = [jit[0]]+[(jit[k-1]+2*jit[k]+jit[k+1])/4 for k in range(1, n)]+[jit[n]]; L = []
    dl = Vector((.5, -APO))*(1/APO) if left == "i" else Vector((-.5, -APO))*1.04; dr = Vector((-.5, -APO))*(1/APO) if right == "i" else Vector((.5, -APO))*1.04
    def pt(s, d): u = (1-s)**2 if s < .5 else 0; v = s**2 if s >= .5 else 0; ul = max(0, 1-2.6*s); ur = max(0, 1-2.6*(1-s)); D = Vector((0, -1))*(1-ul-ur)+dl*ul+dr*ur; return Vector((-.5+s, APO))+D*d
    for d, z in prof: L.append([m.v(*(lambda p: (p.x, p.y, z))(pt(k/n, d*(1+wob*jit[k])))) for k in range(n+1)])
    for (a, ca), (b, cb) in zip(zip(L, cols), zip(L[1:], cols[1:])): m.strip(a, b, ca, cb, closed=False)
    return pt
SHORE = [(-.02, -.13), (.09, -.155), (.19, -.225), (.27, -.31), (.44, -.50), (.66, -.72), (.80, -1.43)]
def shore_z(d):
    for (a, za), (b, zb) in zip(SHORE, SHORE[1:]):
        if a <= d <= b: return za+(zb-za)*(d-a)/(b-a)
    return -.72
def shore(left, right, seed):
    R = rng(seed); m = P(); pt = strip_in(m, left, right, SHORE, ["cfa565", "e6c386", "dbb070", "a67f4e", "8a7a5e", "7d7763", "6c6e5e"], seed, .55); s = []; m.W = [[1]*len(w) for w in m.W]
    ks = [R.uniform(.12, .88) for _ in range(2)]   # stones lie in families, big ones first
    if "i" in left+right and seed % 7 != ord(left) % 7 or left+right == "ii": u = .20 if left == "i" else .80; p = pt(u, .17); r = R.uniform(.10, .135); boulderm(p.x, p.y, r, seed % 40+1, "8f8d94", cover=.18, detail=2); bpy.context.scene.objects[-1].data.transform(Matrix.Translation((0, 0, -.20))); s.append((p.x, p.y, r)); ks[0] = u
    for k, (n, r0, r1) in enumerate(((2, .085, .125), (6, .046, .072), (8, .022, .038))):
        for _ in range(n):
            for _ in range(40):
                u = min(.97, max(.03, R.choice(ks)+R.gauss(0, .13))); r = R.uniform(r0, r1); d = R.uniform(.05, .40) if k < 2 else R.uniform(.03, .5); p = pt(u, d)
                if all((p.x-a)**2+(p.y-b)**2 > ((r+c)*.9)**2 for a, b, c in s): s.append((p.x, p.y, r)); stone(m, p.x, p.y, shore_z(d)-.004, r, R, R.choice(STONES), .62, big=r > .07); break
    def spot(u, v): u = min(.98, max(.02, u)); d = min(.64, max(.24, .26+.38*v)); p = pt(u, d); return p.x, p.y, shore_z(d)-.004
    drift(m, R, 14, spot, lambda x, y, r: True, s, .034, .070)
    m.obj()
def bankslope(left, right, seed):
    R = rng(seed); m = P(); pt = strip_in(m, left, right, [(-.01, .70), (.10, .66), (.30, .36), (.52, -.01)], ["84775a", "8a7c5e", "7c755c", "6c7462"], seed, .25, 7); m.W = [[1]*len(w) for w in m.W]
    for _ in range(4): u, d, r = R.uniform(.05, .95), R.uniform(.05, .45), R.uniform(.035, .085); p = pt(u, d); stone(m, p.x, p.y, .70-max(0, d-.06)*1.55, r, R, R.choice(["9a9484", "b8a888", "7d858a", "a87a58"]), .6)
    m.obj()
for a in "io":
    for b in "io":
        for i, n in enumerate("ab"): piece("shore_%s%s_%s" % (a, b, n), ao=.3, reach=.12)(lambda a=a, b=b, i=i: shore(a, b, 100+i*7+ord(a)+3*ord(b)))
        piece("slope_%s%s" % (a, b), ao=.2, reach=.12)(lambda a=a, b=b: bankslope(a, b, 130+ord(a)+3*ord(b)))
# ------------------------------------------------------------------ grass along a dropping edge, scree at the foot of a cliff
def fringe(seed, cs, h=(.20, .38), w=.036, tufts=3):
    """Separate tufts of broad blades standing up behind the rim: dark foot, pale tip, all bent one way by the wind."""
    R = rng(seed); m = P(True); sway = R.choice((-1, 1)); at = [-.62, -.02, .56] if tufts == 3 else [-.44, .30]
    for k, t0 in enumerate(at):
        t0 += R.uniform(-.12, .12); y0 = APO-R.uniform(.13, .22); big = R.uniform(.72, 1.0) if k != seed % len(at) else 1.12; n = R.randint(7, 9)
        for i in range(n):
            u = (i-(n-1)/2)/(n-1); mid = 1-abs(u)*1.1; x = t0*.5+u*.17*big+R.uniform(-.012, .012); y = y0+R.uniform(-.055, .055); hh = (h[0]+(h[1]-h[0])*mid*R.uniform(.75, 1))*big
            a = rad(90)-sway*rad(R.uniform(10, 35))-u*.9; leaf(m, x, y, hh, w*R.uniform(.85, 1.2), a, R.uniform(.40, .80), *cs)
    m.obj()
for i, n in enumerate("abc"): piece("fringe_"+n, ao=.45, reach=.2, soft=.72)(lambda i=i: fringe(i+200, ("3d7628", "7fb040", "dcee9a")))
for i, n in enumerate("ab"): piece("fringe_straw_"+n, ao=.4, reach=.2, soft=.72)(lambda i=i: fringe(i+210, STRAW, (.17, .32), .024, 2))
for i, n in enumerate("ab"):
    def f(i=i):
        R = rng(i+220); m = M(); s = []; o = []
        for k, (nn, r0, r1, d0, d1) in enumerate(((2, .11, .16, .09, .15), (3, .065, .095, .08, .28), (5, .034, .052, .16, .42))):
            for _ in range(nn):
                for _ in range(40):
                    x, d, r = R.uniform(-.44, .44), R.uniform(d0, d1), R.uniform(r0, r1)
                    if all((x-a)**2+(d-b)**2 > ((r+c)*.85)**2 for a, b, c in s): s.append((x, d, r)); break
                else: continue
                c = R.choice(["8f8a90", "7f7a80", "94806e", "866a54"]); o.append(boulder(r, (x, APO-d, -.01), R.randint(1, 99), (1.1, .95, .85), rockcol(c, lite(c, .3), dim(c, .3)), 9, .10)) if k == 0 else stone(m, x, APO-d, 0, r, R, c, .7, big=k == 1)
        m.obj()
    piece("scree_"+n, ao=.45, reach=.2, ground=True)(f)
for i, n in enumerate("ab"):
    for kind, inner_, crest, out in (("turf", mix(BASE, "44602a", .55), mix(BASE, "5a7a34", .45), mix(BASE, "6f9a40", .40)), ("rock", "7d756f", "968d86", "a39a92")):
        def f(i=i, inner_=inner_, crest=crest, out=out):
            """A low uneven bead of moss or grit that closes the seam at the foot of a wall. Tinted like the ground it lies on."""
            R = rng(i+240); m = M(); N = 9; T = [2*k/N-1 for k in range(N+1)]; w = [R.uniform(.4, 1) for _ in T]; L = lambda y, z: [m.v(t*y(k)/R3, y(k), z(k)) for k, t in enumerate(T)]
            a, b, c = L(lambda k: APO+.070, lambda k: .030+.012*w[k]), L(lambda k: APO-.004-.018*w[k], lambda k: .012+.022*w[k]), L(lambda k: APO-.045-.055*w[k], lambda k: -.004); m.strip(a, b, inner_, crest, closed=False); m.strip(b, c, crest, out, closed=False); m.obj()
        piece("foot_%s_%s" % (kind, n), ao=0)(f)
# ------------------------------------------------------------------ plants: detail keeps off the middle
def feature(name, soft=.8, **k):
    def g(f):
        def h(): m = P(True); R = rng(sum(map(ord, name))); f(m, R); m.obj()
        LAND[name] = (h, dict(ao=.38, reach=.2, soft=soft, ground=True, **k)); return f
    return g
def grit(R, spots, cols=("a5a29e", "8c8a90", "b9ab95")):
    q = M(); [stone(q, x, y, 0, r, R, R.choice(cols), .6, big=r > .06) for x, y, r in spots]; q.obj()
@feature("green_a")
def _(m, R): bloom(m, -.50, .30, "daisy", 5, R); clump(m, .52, -.18, 6, .16, R); shamrock(m, .28, .56, .075, R); clump(m, -.12, -.62, 5, .11, R, fine=True)
@feature("green_b")
def _(m, R): bloom(m, .48, .28, "butter", 4, R); [shamrock(m, -.50+x, -.26+y, s, R, c) for x, y, s, c in ((0, 0, .085, "4c9a3c"), (.13, .07, .065, "5da544"), (.03, -.14, .07, "448c38"), (-.11, .08, .055, "5da544"))]; clump(m, -.20, .60, 6, .14, R)
@feature("green_c")
def _(m, R): bloom(m, -.42, -.42, "blue", 5, R); clump(m, .50, .30, 7, .17, R); clump(m, .40, .42, 5, .12, R, fine=True); grit(R, ((.18, -.60, .045), (.27, -.55, .026)))
@feature("green_d")
def _(m, R): boulderm(.46, .34, .19, 3); boulderm(.66, .06, .085, 5, detail=2); clump(m, .22, .46, 6, .16, R); clump(m, .60, .20, 5, .12, R, fine=True); bloom(m, -.52, -.24, "daisy", 3, R, .10); grit(R, ((.30, .16, .03), (.44, .60, .036)))
@feature("green_e")
def _(m, R): [clump(m, x, y, k, h, R) for x, y, k, h in ((-.54, .22, 7, .17), (.34, -.52, 6, .15), (.44, .48, 5, .12))]
@feature("green_f")
def _(m, R): [clump(m, x, y, k, h, R, fine=True) for x, y, k, h in ((.56, .16, 6, .13), (-.40, -.48, 5, .12))]; bloom(m, .20, .58, "blue", 3, R, .09)
@feature("green_g")
def _(m, R): boulderm(-.50, .30, .15, 8, sq=(1.25, .85, .62), cover=.12); grit(R, ((-.26, .44, .05), (-.62, .04, .034), (-.20, .54, .028))); [shamrock(m, .44+x, -.36+y, s, R) for x, y, s in ((0, 0, .08), (.10, .11, .06))]; clump(m, -.66, .16, 5, .13, R, fine=True)
@feature("straw_a")
def _(m, R): [clump(m, x, y, k, h, R, STRAW, .06, .019) for x, y, k, h in ((-.50, .30, 9, .21), (-.34, .44, 6, .15), (-.62, .12, 6, .14), (.50, -.30, 8, .19), (.62, -.12, 5, .13), (.10, -.62, 6, .14))]; grit(R, ((.42, .42, .075), (.58, .34, .04)), ("a59a86", "9a9184"))
@feature("straw_b")
def _(m, R): [clump(m, x, y, k, h, R, STRAW, .06, .019) for x, y, k, h in ((.46, .36, 9, .20), (.32, .50, 6, .14), (.62, .18, 5, .13), (-.54, -.18, 8, .18), (-.30, .58, 6, .14))]; boulderm(-.26, -.54, .11, 11, c="a39a8e", cover=.3, sq=(1.35, .9, .5), detail=2)
@feature("straw_c")
def _(m, R): [clump(m, x, y, k, h, R, STRAW, .06, .019, fine=True) for x, y, k, h in ((.56, .06, 7, .16), (-.36, -.50, 8, .17), (-.20, -.62, 5, .12), (-.10, .62, 5, .13))]
for n_, a_ in (("straw_a", 40), ("straw_b", -70), ("straw_c", 160)):          # half sunk stones round the patch of bare earth (board.gd BARE)
    def h_(f=LAND[n_][0], a_=a_):
        f(); R = rng(a_+500); cx, cy = .24*math.cos(rad(a_)), .24*math.sin(rad(a_)); grit(R, [(cx+q*math.cos(rad(b)), cy+q*math.sin(rad(b)), r) for q, b, r in ((.25, a_+75, .060), (.29, a_+100, .032), (.10, a_-110, .034), (.27, a_-70, .046), (.20, a_+190, .026))], ("a59a86", "8f8678", "b3a488"))
    LAND[n_] = (h_, LAND[n_][1])
@feature("dune_a")
def _(m, R): [clump(m, x, y, k, h, R, ("6f7a34", "a9b257", "e6e29a"), .05, .017) for x, y, k, h in ((-.40, .34, 7, .17), (.46, -.30, 6, .14), (.36, .46, 5, .10))]; grit(R, ((-.12, -.52, .050), (.00, -.58, .028), (.60, .10, .036)), ("a59a8c", "8c8a90", "c9a272"))
@feature("dune_b")
def _(m, R): [clump(m, x, y, k, h, R, ("6f7a34", "a9b257", "e6e29a"), .05, .017) for x, y, k, h in ((.42, .32, 7, .16), (-.52, -.14, 5, .12))]; grit(R, ((-.30, .48, .055), (-.18, .54, .030), (.20, -.50, .034)), ("a59a8c", "8c8a90", "c9a272"))
@feature("dry_a")
def _(m, R): clump(m, .50, .34, 6, .15, R, ("76752f", "a9a24a", "dcd68c"), .05, .020); clump(m, -.52, -.26, 5, .11, R, ("76752f", "a9a24a", "dcd68c"), .05, .019, True); grit(R, ((-.44, .44, .055), (-.32, .50, .03), (.24, -.60, .04)), ("b08a64", "8a6547", "a0907c"))
def reed(m, gx, gy, k, h, cat, R, o):
    for i in range(k): a = 2*math.pi*(i+R.uniform(-.3, .3))/k; q = R.uniform(.02, .10); leaf(m, gx+q*math.cos(a), gy+q*math.sin(a), h*R.uniform(.62, 1.0), .019, a, R.uniform(.12, .38), "3f6e35", "7fa83f", "cfdf8a", k=.45)
    for i in range(cat):
        a = R.random()*3.14+i*2.5; q = R.uniform(.01, .07); x, y, z = gx+q*math.cos(a), gy+q*math.sin(a), h*R.uniform(.84, 1.06); dx, dy = math.cos(a)*.06, math.sin(a)*.06
        o += [tube([(x, y, 0), (x+dx*.6, y+dy*.6, z*.8)], [.010, .008], "8aa552", 3), tube([(x+dx*.6, y+dy*.6, z*.77), (x+dx*.65, y+dy*.65, z*.80), (x+dx*.9, y+dy*.9, z*.99), (x+dx, y+dy, z+.12)], [.010, .034, .031, .003], "7a4a28", 6)]
for i, n in enumerate("ab"):
    def f(i=i):
        """Stands by the shore edge, feet on the shallow bed."""
        m = P(True); R = rng(i+240); o = []; reed(m, -.20+.34*i, .50, 10, .98, 3, R, o); reed(m, .12-.30*i, .42, 6, .78, 1+i, R, o); m.obj()
    piece("reeds_"+n, ao=.4, reach=.4, soft=.6)(f)
# ------------------------------------------------------------------ woods
def fir(m, x, y, h, r, seed, tint=0.0, tiers=5, n=7, far=False):
    """Trunk on gripping roots, tiers of thick drooping boughs with light tips."""
    R = rng(seed); lx, ly = R.uniform(-.05, .05), R.uniform(-.05, .05); at = lambda q, z: (x+q[0]+lx*z/h, y+q[1]+ly*z/h, z); sw = lambda z: .5*(z/h)**2*min(1, h/1.6)
    ring_ = lambda q, z, k=6: [m.v(at((math.cos(2*math.pi*i/k)*q, math.sin(2*math.pi*i/k)*q), z)) for i in range(k)]
    if not far:
        a, b, c = ring_(r*.24, -.01), ring_(r*.15, h*.07), ring_(r*.10, h*.34); m.strip(b, a, "7a5236", "5b3d28"); m.strip(c, b, "4d3322", "7a5236")
        for i in range(4):
            t = 1.57*i+R.uniform(-.4, .4); L = r*R.uniform(.42, .62); u = Vector((math.cos(t), math.sin(t))); s = Vector((-u.y, u.x))*r*.075; p0, p1 = u*r*.12, u*L; q = [m.v(at(p0+s, 0)), m.v(at(p0-s, 0)), m.v(at(p0, h*.055)), m.v(at(p1, -.005))]; m.f((q[2], q[0], q[3])[::-1], ["8a6040", "5b3d28", "6d4a30"]); m.f((q[2], q[3], q[1])[::-1], ["8a6040", "6d4a30", "5b3d28"])
    dark = mix("23502f", "2f5c2c", tint); mid = mix("38763c", "4c8338", tint); tip = mix("79ad52", "9cbb54", tint)
    for k in range(tiers):
        t = k/(tiers-1); zb = h*(.17+.60*t); rr = r*(1-.70*t)*(1.04 if k else .96); zt = min(h, zb+h*(.30-.07*t)); ph = R.random()*6; nn = n if t < .75 else max(4, n-2); zt = h if k == tiers-1 else zt
        for i in range(nn):
            a = ph+2*math.pi*(i+R.uniform(-.12, .12))/nn; q = rr*R.uniform(.90, 1.14); d = Vector((math.cos(a), math.sin(a))); s = Vector((-d.y, d.x)); hw = q*math.tan(math.pi/nn)*.80; dz = R.uniform(-.02, .02)*h
            zz = zb+dz; A = m.v(at(d*q*.02, zt)); L_, R_ = m.v(at(d*q*.62+s*hw, zz+(zt-zb)*.22)), m.v(at(d*q*.62-s*hw, zz+(zt-zb)*.22)); C = m.v(at(d*q*.60, zz+(zt-zb)*.46)); Tp = m.v(at(d*q, zz-h*.028)); tc = mix(tip, "d3e68a", .16+.3*t) if i % 2 else tip; w0, w1 = sw(zt), sw(zb)+.12*r
            m.f((A, C, L_), [dark, mix(mid, tip, .25), mid], sway=[w0, w1, w1]); m.f((A, R_, C), [dark, dim(mid, .12), mix(mid, tip, .10)], sway=[w0, w1, w1]); m.f((L_, C, Tp), [mid, mix(mid, tip, .35), tc], sway=[w1, w1, w1*1.3]); m.f((C, R_, Tp), [mix(mid, tip, .15), dim(mid, .12), dim(tc, .12)], sway=[w1, w1, w1*1.3])
            if not far: m.f((L_, Tp, R_), [dim(dark, .5), dim(dark, .2), dim(dark, .5)], sway=[w1, w1*1.3, w1])
        core_ = [m.v(at((math.cos(2*math.pi*i/5+ph)*rr*.50, math.sin(2*math.pi*i/5+ph)*rr*.50), zb+(zt-zb)*.12)) for i in range(5)]; ap = m.v(at((0, 0), zt-.02*h)); m.fan(ap, core_, dim(dark, .3), dim(dark, .45))
def wood(name, trees, far=False):
    def f():
        m = P()
        for i, (x, y, h, r, t) in enumerate(trees): fir(m, x, y, h, r, i*7+sum(map(ord, name)), t, (3 if far else 5 if h > 1.3 else 4), 5 if far else 7, far)
        m.obj()
    LAND[name] = (f, dict(ao=.5, reach=.55, ground=True))
wood("wood_a", [(-.42,.28,1.80,.45,0), (.34,.42,1.35,.37,.35), (.42,-.30,2.0,.47,.1), (-.28,-.46,1.45,.40,.5)])
wood("wood_b", [(-.06,.0,2.10,.48,.05), (-.60,.22,1.3,.34,.4), (.52,.34,1.55,.38,.2), (.48,-.42,1.2,.34,.6), (-.36,-.54,1.6,.39,.15)])
wood("wood_c", [(-.34,-.22,1.95,.50,.2), (.42,-.16,1.5,.42,0), (.02,.48,1.25,.38,.5)])
wood("wood_far", [(-.34,-.22,1.9,.50,.2), (.42,-.20,1.5,.43,0), (.05,.46,1.3,.40,.5)], True)
def fern(m, x, y, s, R, n=7):
    for i in range(n):
        a = 2*math.pi*(i+R.uniform(-.2, .2))/n; d = Vector((math.cos(a), math.sin(a), 0)); w = Vector((-d.y, d.x, 0)); L = s*R.uniform(.8, 1.1); at = lambda t: Vector((x, y, 0))+d*L*t+Vector((0, 0, L*(.95*t-.80*t*t)*1.1)); k = 6
        for j in range(k):
            t0, t1, t2 = j/k, (j+.55)/k, (j+1)/k; q = L*.36*math.sin(math.pi*(.18+.80*(j+.5)/k)); r0, r1 = m.v(at(t0)), m.v(at(t2)); c = mix("3f8436", "a5cf5e", t1)
            for sg in (1, -1): b = m.v(at(t1)+w*q*sg+d*q*.3-Vector((0, 0, .012))); m.f((r0, b, r1)[::-sg] if sg > 0 else (r0, b, r1), [dim(c, .2), lite(c, .12), c] if sg < 0 else [c, lite(c, .12), dim(c, .2)], sway=[t0*.12, t1*.16, t2*.12])
def shroom(m, x, y, s, R, c="b5402c"):
    n = 7; L = lambda q, z: [m.v(x+math.cos(2*math.pi*i/n)*q*s, y+math.sin(2*math.pi*i/n)*q*s, z*s) for i in range(n)]; a, b, t, u, d = L(.22, 0), L(.18, .8), L(1.0, .72), L(.66, 1.18), L(.30, 1.36); m.strip(b, a, "f1e4c8", "c9b794"); m.strip(t, b, "d9c4a0", "8a6f55"); m.strip(u, t, c, dim(c, .25)); m.strip(d, u, lite(c, .16), c); m.f(d, lite(c, .22))
@feature("floor_a", .5)
def _(m, R): fern(m, .06, .12, .24, R); fern(m, -.62, -.16, .19, R, 6); shroom(m, .12, -.20, .075, R); shroom(m, .20, -.27, .05, R); shroom(m, .06, -.29, .042, R); boulderm(-.05, .62, .13, 4, cover=-.25, sq=(1.2, 1, .55), detail=2); clump(m, .70, .06, 6, .15, R)
@feature("floor_b", .5)
def _(m, R): fern(m, .10, -.50, .23, R); fern(m, -.32, .58, .18, R, 6); shroom(m, -.62, -.12, .07, R, "a5623a"); shroom(m, -.55, -.20, .05, R, "a5623a"); boulderm(.70, -.02, .12, 6, cover=-.1, detail=2); clump(m, -.70, .04, 6, .14, R); grit(R, ((.22, .20, .04), (.30, .26, .028)))
# ------------------------------------------------------------------ rocks that stand on a hexagon
RC2 = rockcol("979599", "cbc8c8", "68656e")
@piece("rocks_a", ao=.5, reach=.6, ground=True)
def _():
    c = RC2; [crag(.40, .74, (-.16,-.10,-.03), 3, (1.05,.85), c, 6, .62), crag(.27, .44, (.34,.10,-.03), 5, (1,1), c, 5, .66), crag(.22, .28, (-.44,.30,-.03), 6, (1.1,.9), c, 5, .66)]; boulderm(.12, .50, .11, 7, detail=2); m = P(True); R = rng(4); clump(m, .58, -.22, 6, .16, R); clump(m, -.62, .02, 5, .13, R, fine=True); m.obj(); grit(R, ((.44, -.40, .06), (.56, -.42, .035), (-.12, .62, .045), (.60, .36, .04), (-.50, -.46, .05)))
@piece("rocks_b", ao=.5, reach=.6, ground=True)
def _():
    c = RC2; [crag(.30, .92, (-.22,.14,-.03), 13, (.95,1), c, 5, .60), crag(.35, .48, (.22,-.02,-.03), 12, (1.1,.9), c, 6, .68), crag(.19, .24, (-.20,-.36,-.03), 17, (1.3,.9), c, 5, .64)]; boulderm(.42, .46, .10, 9, detail=2); m = P(True); R = rng(6); clump(m, -.56, .30, 6, .15, R); clump(m, .36, -.44, 5, .13, R, fine=True); m.obj(); grit(R, ((.06, -.56, .055), (.18, -.60, .034), (.62, .20, .045), (-.62, -.06, .04)))
# ------------------------------------------------------------------ road
RW = .355; COB = ["cbb692", "bba582", "d5c19f", "b0997a", "c4ab84", "bfae93"]; DIRT = "8a6f4c"
def fixed(R=None):
    """Seam row and the two rows behind it: the same in every piece, so any two pieces join. (x, distance from the edge)"""
    seam = [(0, 0), (.232, .022), (-.232, -.022)]; r1 = [(-.285, .150), (-.095, .172), (.110, .160), (.295, .176)]; r2 = [(-.225, .320), (.010, .335), (.240, .325)]; return seam, r1+r2
def ribbon(m, L, warp, seed, ends=2, kerb=False, moss=3):
    """Rounded cobbles along a path of length L. warp(x, s) -> position. ends=1 leaves the far end open for the hub."""
    R = rng(seed); seam, near = fixed(); sites = list(seam)+list(near); s0, s1 = .33, (L-.33 if ends == 2 else L); K = max(1, round((s1-s0)/.165)); K += (K % 2) if ends == 2 else 0
    for k in range(1, K if ends == 2 else K+1): s = s0+(s1-s0)*k/K; row = [(x+R.uniform(-.050, .050), s+R.uniform(-.045, .045)) for x in ((-.285, -.095, .10, .285) if k % 2 else (-.225, .0, .23))]; j = R.randrange(len(row)-1); sites += row if R.random() > .62 else row[:j]+[((row[j][0]+row[j+1][0])/2, (row[j][1]+row[j+1][1])/2)]+row[j+2:]          # now and then one big stone instead of two
    if ends == 2: sites += [(-x, L-s) for x, s in list(seam)+list(near)]
    ghosts = [(-x, -s) for x, s in near]+([(x, L+s) for x, s in near] if ends == 2 else []); full = [Vector(p) for p in sites+ghosts]; bound = [Vector(p) for p in ((-RW, 0), (RW, 0), (RW, L), (-RW, L))]
    edgew = lambda s: min(1, max(0, min(s, L-s if ends == 2 else 9)-.12)/.2); wig = lambda x, s: x*(1+edgew(s)*(.055*math.sin(s*9+seed)+.035*math.sin(s*17+seed*2))); joints = []
    for i, p in enumerate(cells(full, bound, .011)[:len(sites)]):
        if len(p) < 3: continue
        isseam = i < 3 or (ends == 2 and len(sites)-10 <= i < len(sites)-7); onl = lambda q: abs(q.y) < 1e-4 or (ends == 2 and abs(q.y-L) < 1e-4); q = []
        for k, v in enumerate(p):
            a, b = p[k-1], p[(k+1) % len(p)]
            if onl(v): q.append(v); continue
            ka, kb = min(.45, .024/max(.01, (a-v).length)), min(.45, .024/max(.01, (b-v).length)); q += [v.lerp(a, ka), v.lerp(b, kb)] if (a-v).length > .03 and (b-v).length > .03 else [v]
        ctr = sum(q, Vector((0, 0)))/len(q); size = max(.03, sum((v-ctr).length for v in q)/len(q)); rr = rng(int(abs(ctr.x)*1e4)*7+int(min(ctr.y, L-ctr.y if ends == 2 else 9)*1e3)) if isseam else R; h = .040 if isseam else R.uniform(.034, .050); c = "c6b08c" if isseam else R.choice(COB); joints += [v for v in p if abs(v.x) > .1 and .2 < v.y < L-.2]
        def ringat(ins, z): k = 1-ins/size; return [m.v(*warp(wig(ctr.x+(v.x-ctr.x)*k, v.y), v.y if onl(v) else ctr.y+(v.y-ctr.y)*k), z) for v in q[::-1]]
        a, b, t = ringat(0, .010), ringat(.006, h-.012), ringat(.018, h); n = len(q); m.f(t[::1], lite(c, .05)); s_ = [onl(v) for v in q[::-1]]
        for k in range(n):
            j = (k+1) % n
            if s_[k] and s_[j]: continue
            m.f((t[k], b[k], b[j], t[j]), [lite(c, .14), c, c, lite(c, .14)]); m.f((b[k], a[k], a[j], b[j]), [c, mix(c, DIRT, .75), mix(c, DIRT, .75), c])
    N = 12; Ls = [k*L/N for k in range(N+1)]; W0 = lambda s, sg: sg*(RW+.022+edgew(s)*.022*math.sin(s*13+seed+sg)); A = [m.v(*warp(wig(W0(s, -1), s)-.012, s), -.002) for s in Ls]; B = [m.v(*warp(wig(W0(s, -1), s)+.012, s), .013) for s in Ls]; C = [m.v(*warp(wig(W0(s, 1), s)-.012, s), .013) for s in Ls]; D = [m.v(*warp(wig(W0(s, 1), s)+.012, s), -.002) for s in Ls]
    for a, b in ((A, B), (B, C), (C, D)): m.strip(b, a, DIRT, DIRT, closed=False)
    g = P(True)
    for _ in range(moss):   # moss and tiny flowers in the joints
        if not joints: break
        v = R.choice(joints); x, y = warp(wig(v.x, v.y), v.y); blob(m, x, y, R.uniform(.026, .046), R, "8ea04a", z=.036, n=7, h=.010)
        if R.random() < .6: petals(g, x, y, .055, .024, 5, *R.choice((("fffaf0", "f5b62c"), ("8fb8f5", "fff0a8"))), R, 0)
    for sg in (-1, 1):
        for k in range(max(2, round(L*3.4)) if moss else 0): s = .20+(L-.40)*(k+R.uniform(.15, .85))/max(2, round(L*3.4)); x, y = warp(sg*(RW+.065), s); clump(g, x, y, 5, R.uniform(.10, .17), R, ("3d7628", "7fb040", "d3e88e"), fine=True, spread=.045, w=.020)          # grass leans in from both sides
    m.obj(); g.obj() if g.V else None
    if kerb:
        s = .30
        while s < L-.34:
            l = R.uniform(.13, .22)
            if R.random() < .72:
                p0, p1 = Vector(warp(RW+.055, s)), Vector(warp(RW+.055, s+l)); d = p1-p0; h = R.uniform(.06, .085); q = slab((d.length-.018, .088, h), (0, 0, 0), R.choice(("d9cbae", "cdbd9d")), "a8956f", .016, .94); place(q, ((p0.x+p1.x)/2, (p0.y+p1.y)/2, -.005), (R.uniform(-4, 4), R.uniform(-3, 3), math.degrees(math.atan2(d.y, d.x))+R.uniform(-3, 3)))
            s += l
def straight(x, s): return (x, APO-s)
_B = [Vector((0, APO)), Vector((0, 0)), Vector((APO*math.sin(rad(120)), APO*math.cos(rad(120))))]
def _bez(u): return _B[0]*(1-u)**2+_B[1]*2*u*(1-u)+_B[2]*u*u
_T = [0]; [_T.append(_T[-1]+(_bez((k+1)/200)-_bez(k/200)).length) for k in range(200)]; BL = _T[-1]
def bend(x, s):
    k = max(0, min(199, next((i for i in range(200) if _T[i+1] >= s), 199))); u = (k+(s-_T[k])/(_T[k+1]-_T[k]))/200; p = _bez(u); d = ((_B[1]-_B[0])*(1-u)+(_B[2]-_B[1])*u).normalized(); return (p.x-d.y*x, p.y+d.x*x)
RD = dict(ao=.35, reach=.10)
for i, n in enumerate("abc"): piece("road_i_"+n, **RD)(lambda i=i: ribbon(M(), 2*APO, straight, 300+i, kerb=i == 1))
for i, n in enumerate("ab"): piece("road_v_"+n, **RD)(lambda i=i: ribbon(M(), BL, bend, 320+i, kerb=i == 1))
piece("road_arm", **RD)(lambda: ribbon(M(), .62, straight, 340, 1, moss=2))
@piece("road_hub", **RD)
def _():
    m = M(); R = rng(12); N = 14; bound = [Vector((.375*R.uniform(.96, 1.04)*math.cos(2*math.pi*i/N), .375*R.uniform(.96, 1.04)*math.sin(2*math.pi*i/N))) for i in range(N)]
    sites = [Vector((.02, -.01))]+[Vector((.165*math.cos(a), .165*math.sin(a))) for a in (rad(60*i+R.uniform(-9, 9)) for i in range(6))]+[Vector((.315*math.cos(a), .315*math.sin(a))) for a in (rad(40*i+R.uniform(-6, 6)+8) for i in range(9))]
    for p in cells(sites, bound, .011):
        if len(p) < 3: continue
        q = []
        for k, v in enumerate(p): a, b = p[k-1], p[(k+1) % len(p)]; q += [v.lerp(a, min(.45, .024/max(.01, (a-v).length))), v.lerp(b, min(.45, .024/max(.01, (b-v).length)))]
        ctr = sum(q, Vector((0, 0)))/len(q); size = sum((v-ctr).length for v in q)/len(q); h = R.uniform(.050, .060); c = R.choice(COB); L = lambda ins, z: [m.v(ctr.x+(v.x-ctr.x)*(1-ins/size), ctr.y+(v.y-ctr.y)*(1-ins/size), z) for v in q]; a, b, t = L(0, .03), L(.006, h-.012), L(.018, h); m.f(t, lite(c, .05)); m.strip(t, b, lite(c, .14), c); m.strip(b, a, c, mix(c, DIRT, .75))
    lo = [m.v(p.x*1.05, p.y*1.05, 0) for p in bound]; hi = [m.v(p.x*1.01, p.y*1.01, .034) for p in bound]; m.strip(hi, lo, DIRT); m.f(hi, DIRT); m.obj()
@piece("stairs", ao=.42, reach=.4, ground=True)
def _():
    """Broad worn treads, each stone a little out of line, corners knocked off, moss in the cracks."""
    R = rng(4); n = 5; d = (APO-.2)/n; hs = LEVEL/n; m = M()
    for k in range(n):
        top = hs*(k+1); y0 = .2+d*k; cuts = [-.30, R.uniform(-.15, -.05), .30] if k % 2 else [-.30, R.uniform(.05, .14), .30]
        for a, b in zip(cuts, cuts[1:]):
            t = R.choice(["d3bf9a", "c8b38e", "dbc9a5"]); w = b-a-.010; dd = d+.034; cx, cy = (a+b)/2, y0+d/2-.016; c1, c2 = R.uniform(.012, .045), R.uniform(.010, .035); q = [(w/2, dd/2), (-w/2, dd/2), (-w/2, -dd/2+c1), (-w/2+c1, -dd/2), (w/2-c2, -dd/2), (w/2, -dd/2+c2)]; g = R.uniform(-1.6, 1.6)
            q = [(cx+x*math.cos(rad(g))-y*math.sin(rad(g)), cy+x*math.sin(rad(g))+y*math.cos(rad(g))) for x, y in q]; z = top+R.uniform(-.004, .003); L = lambda i, zz: [m.v(cx+(x-cx)*(1-i/w*2), cy+(y-cy)*(1-i/dd*2), zz) for x, y in q]; A, B, C = L(.014, z), L(0, z-.014), L(.004, z-.060); m.f(A, t); m.strip(A, B, lite(t, .2), lite(t, .3)); m.strip(B, C, mix(t, "a08a68", .45), mix(t, "6d5a40", .6))
        bx((.59, .02, hs-.05), (0, y0+.02, top-hs), "8a7456", bevel=0)
        if R.random() < .7: blob(m, R.choice((-1, 1))*R.uniform(.20, .27), y0+d*.75, R.uniform(.03, .05), R, "8ea04a", z=top+.003, n=7)
    for s in (-1, 1):
        x = s*.345; place(prism([(.10, 0), (APO, 0), (APO, LEVEL), (APO-.05, LEVEL), (.10, .05)], .078, (0,0,0), "a08a6c", bevel=0), (x, 0, 0), (0, 0, 90))
        for i in range(4): t0, t1 = i/4, (i+1)/4; f = lambda t: ((.14+(APO-.20)*t), .10+(LEVEL-.055)*t); (ya, za), (yb, zb) = f(t0), f(t1); beam((x+R.uniform(-.005, .005), ya+.005, za+R.uniform(-.006, .008)), (x+R.uniform(-.005, .005), yb-.005, zb+R.uniform(-.006, .008)), .118, .078, R.choice(["cdb893", "c0ab86", "d6c3a0"]), .012)
        slab((.15, .15, .25), (x, .12, 0), "d8c5a2", "b8a481", .024, .88); slab((.135, .08, .085), (x, APO-.038, LEVEL-.02), "d8c5a2", "b8a481", .016); blob(m, x-.02*s, .11, .05, R, "8ea04a", z=.252, n=8)
    m.obj(); g = P(True); [clump(g, s*.44, y, 5, h, R, spread=.04) for s, y, h in ((-1, .20, .14), (1, .34, .12))]; g.obj()
@piece("ford_stones", ao=.35, reach=.3, ground=True)
def _():
    """Worn round-topped slabs, dark and wet at the water line."""
    m = M(); R = rng(6)
    for x, y, rx, ry, dz in ((-.07,-.70,.27,.125,0), (.07,-.35,.235,.140,.008), (-.06,0,.29,.135,-.004), (.08,.345,.24,.140,.006), (.05,.70,.27,.125,0)):
        n = 11; ph = R.random(); tl = R.uniform(-.25, .25); S = [(math.cos(2*math.pi*(i+ph)/n), math.sin(2*math.pi*(i+ph)/n), R.uniform(.90, 1.08)) for i in range(n)]
        def L(k, z): return [m.v(x+(math.copysign(abs(c)**.8, c)*rx*q*k)*math.cos(tl)-(math.copysign(abs(s)**.8, s)*ry*q*k)*math.sin(tl), y+(math.copysign(abs(c)**.8, c)*rx*q*k)*math.sin(tl)+(math.copysign(abs(s)**.8, s)*ry*q*k)*math.cos(tl), z) for c, s, q in S]
        c = R.choice(["ddd0b4", "d2c4a6", "e5dac0"]); t, a, b, d, w, e = L(.55, .468+dz), L(.86, .462+dz), L(.98, .445+dz), L(1.04, .415), L(1.07, .36), L(1.22, 0); m.f(t, lite(c, .10)); m.strip(t, a, lite(c, .10), c); m.strip(a, b, c, lite(c, .28)); m.strip(b, d, lite(c, .1), "a08f70"); m.strip(d, w, "8a7a5e", "6f6350"); m.strip(w, e, "6f6350", "5b5444")
    m.obj()
# ------------------------------------------------------------------
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(LAND)); only = [n for o in only for n in (LAND if o == "all" else [k for k in LAND if k == o or (o.endswith("*") and k.startswith(o[:-1]))])]
    for n in only: reset(); f, k = LAND[n]; f(); finish_land(n, **k)
