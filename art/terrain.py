"""Shared modelling helpers, crystals, their icons. The land itself (hexagons, shores, plants, road) is art/land.py; farm, lumber camp, mine, mana well, scaffold and red gate are art/works.py.
python art/build.py terrain.py [--only=crystals]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
R3 = math.sqrt(3); APO = R3/2
TERRAIN = {}
def asset(f): TERRAIN[f.__name__] = f; return f
def rng(s): return random.Random(s)
def rad(a): return math.radians(a)
ONE = "--shots" in sys.argv   # small assets are normally judged together: --only=lineup
def peek(*a, **k):
    if ONE: shot(*a, **k)
# ------------------------------------------------------------------ helpers
def soften(lean=.8):
    """Faces marked soft get normals that lean upward: wheat and grass shade as one bright mass."""
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or "soft" not in o.data.attributes: continue
        me = o.data; f = [a.value for a in me.attributes["soft"].data]; up = Vector((0, 0, 1)); N = [Vector(c.vector) for c in me.corner_normals]
        for p in me.polygons:
            if f[p.index]:
                for l in p.loop_indices: N[l] = N[l].lerp(up, lean).normalized()
        me.normals_split_custom_set(N); me.attributes.remove(me.attributes["soft"])
class M:
    """Hand-built mesh: vertices, faces, a colour per face or per corner, a material kind per face."""
    def __init__(s, soft=False): s.soft = soft; s.V = []; s.F = []; s.C = []; s.K = []; s.S = []
    def v(s, x, y=None, z=None): s.V.append(tuple(x) if y is None else (x, y, z)); return len(s.V)-1
    def f(s, ids, c, kind="vc", smooth=True):
        s.F.append(tuple(ids)); s.C.append([col(k) for k in c] if isinstance(c, list) else [col(c)]*len(ids)); s.K.append(kind); s.S.append(smooth)
    def strip(s, a, b, ca, cb=None, kind="vc", smooth=True, closed=True):
        """Quads between an upper ring a and a lower ring b (both counterclockwise from above) facing outward. ca/cb: colour or f(i)."""
        n = len(a); cb = cb or ca; fa = ca if callable(ca) else (lambda i: ca); fb = cb if callable(cb) else (lambda i: cb)
        for i in range(n if closed else n-1):
            j = (i+1) % n; s.f((a[i], b[i], b[j], a[j]), [fa(i), fb(i), fb(j), fa(j)], kind, smooth)
    def fan(s, c, a, cc, ca, kind="vc", smooth=True):
        n = len(a); fa = ca if callable(ca) else (lambda i: ca)
        for i in range(n): j = (i+1) % n; s.f((c, a[i], a[j]), [cc, fa(i), fa(j)], kind, smooth)
    def obj(s, name="m"):
        me = bpy.data.meshes.new(name); me.from_pydata(s.V, [], s.F); la = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        ks = list(dict.fromkeys(s.K)); [me.materials.append(mat(k)) for k in ks]
        for p, c, k, sm in zip(me.polygons, s.C, s.K, s.S):
            p.material_index = ks.index(k); p.use_smooth = sm
            for li, cc in zip(p.loop_indices, c): la.data[li].color = (*cc, 1)
        me.color_attributes.active_color_index = 0; me.color_attributes.render_color_index = 0
        if s.soft: a = me.attributes.new("soft", "INT", "FACE"); a.data.foreach_set("value", [1]*len(me.polygons))
        me.update()
        o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def bx(size, loc=(0,0,0), color="wood", rot=(0,0,0), bevel=.012, taper=1.0, kind="vc", seg=1):
    """kit.box with a cheap one-step bevel."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        t = taper if v.co.z > 0 else 1; v.co = Vector((v.co.x*size[0]*t, v.co.y*size[1]*t, (v.co.z+.5)*size[2]))
    return place(new_obj("bx", bm, color, kind, bevel, seg), loc, rot)
def beam(a, b, t=.05, t2=None, color="wood", bevel=.008, kind="vc", roll=0):
    """Timber from a to b."""
    a, b = Vector(a), Vector(b); d = b-a; o = bx((t, t2 or t, d.length), color=color, bevel=bevel, kind=kind)
    o.data.transform(Matrix.Translation(a) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Rotation(rad(roll), 4, "Z")); return o
def hull(points, color, bevel=.02, name="hull", seg=1, kind="vc", smooth=False):
    bm = bmesh.new(); [bm.verts.new(p) for p in points]; r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=list({g for g in r["geom_interior"]+r["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=.12, verts=bm.verts[:], edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm, color, kind, bevel, seg, smooth)
def rockcol(base="rock", light="rock_light", dark="rock_dark", top=None):
    def f(c, n):
        k = mix(base, light, max(0, n.z)*.9) if n.z > 0 else mix(base, dark, -n.z)
        if n.z > .72 and top: k = mix(k, top, .8)
        return mix(k, dark, .28*max(0, -n.x*.6-n.y*.3))
    return f
def boulder(r, loc, seed, squash=(1,1,1), cols=None, n=15, bevel=.05, rot=0):
    """A cut, faceted stone sitting on its base (loc = where it meets the ground)."""
    R = rng(seed); pts = []
    for i in range(n):
        z = 1-2*(i+.5)/n; a = i*2.399963+R.uniform(-.35, .35); q = math.sqrt(1-z*z); k = R.uniform(.82, 1.1)
        pts.append(Vector((q*math.cos(a)*k*squash[0], q*math.sin(a)*k*squash[1], max(-.35, z*k)*squash[2]))*r)
    return place(hull(pts, cols or rockcol(), bevel*r), loc, (0, 0, rot))
def crag(r, h, loc, seed, sq=(1, 1), cols=None, n=7, top=.62, bevel=.022, rot=0, ymax=None):
    """An upright slab of cliff: broad shoulders, a chipped sloping top."""
    R = rng(seed); pts = []; tilt = R.uniform(0, 6.28)
    for k, (q, z) in enumerate(((1.0, 0), (.95, .62), (top, 1.0))):
        for i in range(n):
            a = 2*math.pi*(i+R.uniform(-.22, .22)+.5*(k % 2))/n; rr = r*q*R.uniform(.90, 1.08); x, y = rr*math.cos(a)*sq[0], rr*math.sin(a)*sq[1]; zz = h*z*(1+(.16*math.cos(a-tilt) if k == 2 else R.uniform(-.12, .10) if k else 0))
            w = Vector((x, y, zz)); w = Matrix.Rotation(rad(rot), 3, "Z") @ w; w += Vector(loc)
            if ymax is not None: w.y = min(w.y, ymax)
            pts.append(w)
    return vary(hull(pts, cols or rockcol(), bevel), .13, seed)
def masonry(prof, rows, n, cols, seed=0, gap=.012, depth=.018, mortar="stone_dark", z0=0, z1=1, a0=0, a1=360, spinrow=True):
    """Round stone courses. prof(z)->radius. Each block is a raised, chamfered panel over a mortar cylinder."""
    m = M(); R = rng(seed); H = (z1-z0)/rows; span = rad(a1-a0)
    for k in range(rows):
        za, zb = z0+k*H, z0+(k+1)*H; off = (.5 if k % 2 and spinrow else 0)+R.uniform(-.08, .08)
        for i in range(n):
            b0 = rad(a0)+span*(i+off)/n; b1 = rad(a0)+span*(i+1+off)/n; c = mix(R.choice(cols), "black", R.uniform(0, .06)); lit = mix(c, "ffffff", .13); dk = mix(c, mortar, .55); r0, r1 = prof(za), prof(zb); d = R.uniform(0, .008)
            g = gap/((r0+r1)/2)/2; P = lambda a, z, r: m.v(r*math.cos(a), r*math.sin(a), z)
            o = [P(b0+g, za+gap/2, r0-depth), P(b1-g, za+gap/2, r0-depth), P(b1-g, zb-gap/2, r1-depth), P(b0+g, zb-gap/2, r1-depth)]; e = gap*1.1; g2 = g+e/r0
            q = [P(b0+g2, za+gap/2+e, r0+d), P(b1-g2, za+gap/2+e, r0+d), P(b1-g2, zb-gap/2-e, r1+d), P(b0+g2, zb-gap/2-e, r1+d)]
            m.f(q, c)
            for s in range(4): t = (s+1) % 4; m.f((o[s], o[t], q[t], q[s]), lit if s == 2 else dk if s == 0 else mix(c, mortar, .25))
    zs = [z0+(z1-z0)*i/3 for i in range(4)]; ns = max(10, n)
    for i in range(3): m.strip([m.v((prof(zs[i+1])-depth*.7)*math.cos(2*math.pi*k/ns), (prof(zs[i+1])-depth*.7)*math.sin(2*math.pi*k/ns), zs[i+1]) for k in range(ns)], [m.v((prof(zs[i])-depth*.7)*math.cos(2*math.pi*k/ns), (prof(zs[i])-depth*.7)*math.sin(2*math.pi*k/ns), zs[i]) for k in range(ns)], mortar)
    return m.obj("masonry")
def band(r, z0, z1, color="gold", kind="metal", n=24, thick=.012, spin=0):
    """An open hoop around Z (kit.lathe would close it into a disc)."""
    m = M(); P = lambda q, z: [m.v(q*math.cos(2*math.pi*(i+spin)/n), q*math.sin(2*math.pi*(i+spin)/n), z) for i in range(n)]; a, b, c, d = P(r-thick, z1), P(r, z1-.003), P(r, z0+.003), P(r-thick, z0); m.strip(a, b, mix(color, "ffffff", .25), color, kind); m.strip(b, c, color, None, kind); m.strip(c, d, color, mix(color, "black", .3), kind); return m.obj("band")
def linear(fn):
    """Runs a clip() call and makes its motion even: no easing at the keys, so loops turn without a hitch."""
    fn()
    for act in bpy.data.actions:
        for la in act.layers:
            for st in la.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation = "LINEAR"
# ------------------------------------------------------------------ tiles
RC = .985
def hexring(R, n, jitter=0, seed=0):
    r = rng(seed); out = []
    for k in range(6):
        a = Vector((math.cos(rad(60*k)), math.sin(rad(60*k)))); b = Vector((math.cos(rad(60*k+60)), math.sin(rad(60*k+60))))
        for i in range(n): p = a.lerp(b, i/n+(r.uniform(-.06, .06) if i and jitter else 0))*(R-r.uniform(0, jitter)); out.append((p.x, p.y))
    return out
def lay(m, ring, z): return [m.v(x, y, z(i) if callable(z) else z) for i, (x, y) in enumerate(ring)]
SOIL = ["775135", "684630", "72503a"]
def soil_body(m, top_z, seed, r=.974, first=None):
    """Three wavering strata down to -0.7; the last ring is always the same, so blocks stack."""
    R = rng(seed); hs = [top_z, -.25, -.49, -.7]; prev = [(x, y, top_z) for x, y in hexring(r, 3)]
    for k in range(3):
        last = k == 2; q = r if last else r-(.013 if k == 0 else .003); nxt = [(x, y, hs[k+1]+(0 if last else R.uniform(-.045, .045))) for x, y in hexring(q, 3)]; c = first if (first and k == 0) else SOIL[k]
        m.strip([m.v(v) for v in prev], [m.v(v) for v in nxt], mix(c, "b08254", .16), mix(c, "3a2618", .10), smooth=False); prev = nxt
def pebble(m, x, y, z, r, seed, c, flat=.35, normal=None, up=None):
    """A tiny flat stone lying on the ground (normal=None) or stuck in a wall."""
    R = rng(seed); n = 5; nrm = Vector(normal or (0, 0, 1)); u = Vector(up or (1, 0, 0)); w = nrm.cross(u); o = Vector((x, y, z)); A = []; B = []
    for i in range(n):
        a = 2*math.pi*i/n+R.uniform(-.2, .2); k = r*R.uniform(.8, 1.15); A.append(m.v(o+(u*math.cos(a)*1.25+w*math.sin(a)*.8)*k)); B.append(m.v(o+(u*math.cos(a)*1.25+w*math.sin(a)*.8)*k*.6+nrm*r*flat))
    m.f(B, mix(c, "ffffff", .12)); m.strip(B, A, c, mix(c, "black", .15))
def top_tile(top, rim, lip, lipdark, drop, seed, body, bevel=.022, n=3, jitter=0.0, middle=None):
    """The walking hexagon: flat top, bright bevel, an uneven lip hanging over the body."""
    R = rng(seed); m = M(); inner = lay(m, hexring(RC-bevel*1.15, n), 0); edge = lay(m, hexring(RC, n), -bevel); c = m.v(0, 0, 0)
    m.fan(c, inner, middle or top, top); m.strip(inner, edge, rim, mix(rim, lip, .5))
    dz = [-(drop[0]+(drop[1]-drop[0])*R.random()) for _ in inner]; hang = lay(m, hexring(RC-.004, n), lambda i: dz[i]); m.strip(edge, hang, lip, lipdark)
    back = lay(m, hexring(.966, n), lambda i: dz[i]+.012); m.strip(hang, back, mix(lipdark, "black", .35)); body(m); return m.obj("Tile")
def grass_tile(top, seed):
    d = lambda k, t=.5: mix(top, k, t)
    return top_tile(top, mix(top, "f0f6a0", .24), mix(top, "3f6b26", .34), mix(top, "2f5220", .62), (.075, .20), seed, lambda m: soil_body(m, -.06, seed, first="95623a"), middle=mix(top, "f4f7a0", .05))
def rock_ring(R, seed, jitter): return hexring(R, 3, jitter, seed)
RINGS = dict(grey=[.970, .928, .958, .972, .944, .926, .968, .950, .930, .974, .925, .952, .966, .934, .960, .971, .930, .946])
def rock_body(m, z0, seed, pal, wob=.016):
    """Upright cracked facets with ledges; ends in the same ring at top and bottom so blocks stack."""
    R = rng(seed); rr = RINGS["grey"]; base = hexring(1, 3); ring = lambda k: [(x*(q+k(i)), y*(q+k(i))) for i, ((x, y), q) in enumerate(zip(base, rr))]
    cs = [mix(mix(pal[0], pal[1 if i % 3 == 0 else 2], .55 if i % 3 != 1 else 0), "black", R.uniform(0, .05)) for i in range(18)]; H = -.7-z0; w = [z0+H*R.uniform(.25, .75) for _ in base]; ko = [R.uniform(-.018, .002) for _ in base]
    A, B, C = lay(m, ring(lambda i: 0), z0), lay(m, ring(lambda i: ko[i]), lambda i: w[i]), lay(m, ring(lambda i: 0), -.7)
    for i in range(18):   # colour runs through each facet, so stacked blocks read as one sheer face
        j = (i+1) % 18; c = cs[i]; k = mix(c, "ffffff", .05); m.f((A[i], B[i], B[j], A[j]), [c, k, k, c], smooth=False); m.f((B[i], C[i], C[j], B[j]), [mix(c, "black", .05), c, c, mix(c, "black", .05)], smooth=False)
GREY = ["8b8a92", "9a99a0", "77767f"]; BROWN = ["86694f", "96775a", "735942"]
def tile_out(name): shade_all(ao=.35, reach=.35, ground=False); peek(name, (0,0,-.3), 4.6, 205, 42, (420,420), ground=False); export("terrain", name)
# ------------------------------------------------------------------ road
def clip_poly(poly, p, n):
    """Keeps the side of the line through p with dot(q-p, n) <= 0."""
    out = []
    for i, a in enumerate(poly):
        b = poly[(i+1) % len(poly)]; da = (a-p).dot(n); db = (b-p).dot(n)
        if da <= 0: out.append(a)
        if (da < 0 < db) or (db < 0 < da): out.append(a+(b-a)*(da/(da-db)))
    return out
def cells(sites, bound, gap):
    out = []
    for i, s in enumerate(sites):
        poly = [Vector(p) for p in bound]
        for j, t in enumerate(sites):
            if i != j and poly: d = (t-s).normalized(); poly = clip_poly(poly, (s+t)/2-d*gap/2, d)
        out.append(poly)
    return out
ROADC = ["cfbc9c", "c6b291", "d8c7a9", "bfab8b", "cab99e"]; MORTAR = "94805f"
def flagstone(m, poly, z0, z1, c, open_y=None):
    """One worn stone with a sloped rim. Wide corners are rounded, except on the line y=open_y where it meets the next tile."""
    on = lambda p: open_y is not None and abs(p.y-open_y) < 1e-4; q = []
    for i, p in enumerate(poly):
        a, b = poly[i-1], poly[(i+1) % len(poly)]; sharp = (a-p).normalized().dot((b-p).normalized()) > -.45
        if on(p) or not sharp or min((a-p).length, (b-p).length) < .06: q.append(p)
        else: q += [p.lerp(a, .034/(a-p).length), p.lerp(b, .034/(b-p).length)]
    if len(q) < 3: return
    ctr = sum(q, Vector((0, 0)))/len(q); size = sum((p-ctr).length for p in q)/len(q); n = len(q)
    A = [m.v(p.x, p.y, z0) for p in q]; T = [m.v(ctr.x+(p.x-ctr.x)*(1-.017/size), p.y if on(p) else ctr.y+(p.y-ctr.y)*(1-.017/size), z1) for p in q]; m.f(T, c)
    for i in range(n):
        j = (i+1) % n
        if not (on(q[i]) and on(q[j])): m.f((T[i], A[i], A[j], T[j]), [mix(c, "fff6e0", .25), mix(c, MORTAR, .5), mix(c, MORTAR, .5), mix(c, "fff6e0", .25)])
W = .35
def slab(size, loc, top, side, ch=.012, taper=1.0):
    """A cut stone whose upper edges only are chamfered (18 triangles)."""
    m = M(); w, d, h = size[0]/2, size[1]/2, size[2]; Q = lambda k, e, z: [m.v(loc[0]+x*(w*k-e), loc[1]+y*(d*k-e), loc[2]+z) for x, y in ((1,1),(-1,1),(-1,-1),(1,-1))]
    a, b, c = Q(taper, ch, h), Q(taper, 0, h-ch), Q(1, 0, 0); m.f(a, top); m.strip(a, b, mix(top, "ffffff", .25), top); m.strip(b, c, side, mix(side, "5b4a34", .25)); return m.obj("slab")
# ------------------------------------------------------------------ nature
def pine(m, x, y, h, r, seed, tint=0.0, tiers=4, n=8):
    """Trunk and drooping skirts of boughs with lighter tips."""
    R = rng(seed); lean = Vector((R.uniform(-.05, .05), R.uniform(-.05, .05))); at = lambda q, z: (x+q[0]+lean.x*z/h, y+q[1]+lean.y*z/h, z)
    t0 = [m.v(at((math.cos(2*math.pi*i/5)*r*.20, math.sin(2*math.pi*i/5)*r*.20), 0)) for i in range(5)]; t1 = [m.v(at((math.cos(2*math.pi*i/5)*r*.12, math.sin(2*math.pi*i/5)*r*.12), h*.26)) for i in range(5)]; m.strip(t1, t0, "5b3d28", "6d4c33")
    dark = mix("28502c", "355c2a", tint); mid = mix("3d7440", "508038", tint); tip = mix("6fa250", "90b250", tint)
    for k in range(tiers):
        t = k/(tiers-1); zb = h*(.18+.53*t); rr = r*(1-.66*t); top = h*(.18+.53*t)+h*(.36-.02*t) if k < tiers-1 else h; ph = R.random()
        rim = []; mr = []; tipf = []
        for i in range(2*n):
            a = 2*math.pi*(i/(2*n)+ph)+R.uniform(-.05, .05); out = i % 2 == 0; q = rr*(R.uniform(.96, 1.13) if out else R.uniform(.70, .78)); z = zb-(R.uniform(.02, .055)*h*.6 if out else -.035*h)
            rim.append(m.v(at((math.cos(a)*q, math.sin(a)*q), z))); tipf.append(out); q2 = rr*(.50 if out else .44); mr.append(m.v(at((math.cos(a)*q2, math.sin(a)*q2), zb+(top-zb)*(.36 if out else .31))))
        ap = m.v(at((0, 0), top)); u = m.v(at((0, 0), zb+h*.05)); g = .10*t; tp = mix(tip, "c9dd7e", g*.8)
        m.fan(ap, mr, mix(dark, mid, .5) if k < tiers-1 else tp, mix(mid, tip, .12)); m.strip(mr, rim, mix(mid, tip, .12), lambda i: tp if tipf[i] else mix(mid, dark, .45))
        for i in range(2*n): j = (i+1) % (2*n); m.f((u, rim[j], rim[i]), mix(dark, "black", .35))
def forest(name, trees):
    m = M()
    for i, (x, y, h, r, t) in enumerate(trees): pine(m, x, y, h, r, hash((len(name), name[-1]))%1 + i*7+ord(name[-1]), t, 4 if h > 1.25 else 3)
    m.obj("Trees"); shade_all(ao=.5, reach=.6); peek(name, (0,0,.7), 6.2, 205, 40, (460,460)); export("terrain", name)
ROCKC = rockcol("979599", "c4c1c0", "6b6870")
def blade(m, x, y, h, w, a, lean, c0, c1, z=0):
    """A bent three-sided blade."""
    d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); o = Vector((x, y, z)); k = o+d*lean*h*.35+Vector((0, 0, h*.6)); e = o+d*lean*h+Vector((0, 0, h))
    A = [m.v(o+s*w), m.v(o-s*w*1), m.v(o+d*w*1.3)]; A = [A[2], A[0], A[1]]; B = [m.v(k+d*w*.9), m.v(k+s*w*.75), m.v(k-s*w*.75)]; t = m.v(e); cm = mix(c0, c1, .55); m.strip(B, A, cm, c0); m.fan(t, B, c1, cm)
def tuft(m, x, y, n, h, seed, c0, c1, spread=.06):
    R = rng(seed)
    for i in range(n): a = 2*math.pi*(i+R.uniform(-.3, .3))/n; blade(m, x+math.cos(a)*spread*R.random(), y+math.sin(a)*spread*R.random(), h*1.3*R.uniform(.65, 1.1), .024, a, R.uniform(.35, .75), c0, c1)
def clover(m, x, y, s, c):
    for i in range(3):
        a = rad(120*i+20); p = [(0,0,.02), (.6,-.45,.05), (1.1,-.3,.045), (1.1,.3,.045), (.6,.45,.05)]; m.f([m.v(x+(q[0]*math.cos(a)-q[1]*math.sin(a))*s, y+(q[0]*math.sin(a)+q[1]*math.cos(a))*s, q[2]) for q in p], [mix(c, "2f5a20", .4)]+[c]*4)
def crystal(m, base, tip, r, seed, glow=(1, 3), kind="glow_mana"):
    """Six-sided crystal: some facets glow, the others are cut ice, so the shape still reads."""
    R = rng(seed); b, t = Vector(base), Vector(tip); d = (t-b).normalized(); u = d.cross(Vector((.3, 1, .1))).normalized(); w = d.cross(u); L = (t-b).length; ph = R.random()*6
    ring_ = lambda s, z, wob=0: [m.v(b+d*(z+(R.uniform(-wob, wob)))+(u*math.cos(ph+math.pi*i/3)+w*math.sin(ph+math.pi*i/3))*r*s) for i in range(6)]
    lo, hi, tp = ring_(.72, 0), ring_(1.0, L*.68, L*.05), m.v(t+u*r*.12); ca = ["7fd0ff", "2f7fe0", "bdeeff", "3f97ee", "5cb8ff", "2a6fd2"]
    for i in range(6):
        j = (i+1) % 6; k = kind if i in glow else "vc"; m.f((hi[i], lo[i], lo[j], hi[j]), [ca[i], mix(ca[i], "1d4fa8", .45), mix(ca[i], "1d4fa8", .45), ca[i]], k, False); m.f((tp, hi[i], hi[j]), mix(ca[i], "ffffff", .45), kind if (i+1) in glow and i not in glow else "vc", False)
def crystal_cluster(m, x, y, z, s, seed, spread=1):
    for i, (dx, dy, l, r) in enumerate(((0,0,1.0,.15), (.34,.10,.66,.105), (-.30,.16,.72,.11), (.08,-.36,.58,.10), (-.16,-.24,.46,.085), (.16,.36,.50,.09), (-.42,-.12,.36,.07), (.44,-.20,.34,.07))):
        a = (x+dx*.55*s*spread, y+dy*.55*s*spread, z); crystal(m, a, (x+dx*1.15*s*spread, y+dy*1.15*s*spread, z+l*s), r*s, seed+i, ((1, 3), (0, 4), (2, 5), (1, 4))[i % 4])
@asset
def crystals():
    c = rockcol("85868f", "aeb2bc", "5c5e6b"); R = rng(2); o = []
    for i in range(9):
        a = 2*math.pi*i/9+R.uniform(-.08, .08); r = R.uniform(.19, .25); o.append(crag(r, r*R.uniform(.9, 1.5), (.60*math.cos(a), .60*math.sin(a), 0), 30+i, (.95, 1.15), c, 5, .6, .016, math.degrees(a)))
    m = M(); pool = [m.v(.55*math.cos(math.pi*i/6), .55*math.sin(math.pi*i/6), .07) for i in range(12)]; m.fan(m.v(0, 0, .07), pool, "8fdcff", "2a6fd2"); crystal_cluster(m, 0, 0, .02, 1.05, 40)
    join(o+[m.obj("c")], "Crystals"); shade_all(ao=.4); peek("crystals", (0,0,.35), 5, 205, 40, (460,460)); export("terrain", "crystals")
# ------------------------------------------------------------------ building parts
def log(a, b, r, seed=0, bark="6f4c31", sides=10):
    """A felled trunk with pale ringed ends."""
    m = M(); a, b = Vector(a), Vector(b); d = (b-a).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((0, 1, 0))).normalized(); w = d.cross(u); R = rng(seed); q = [R.uniform(.94, 1.05) for _ in range(sides)]
    rg = lambda o, s: [m.v(o+(u*math.cos(2*math.pi*i/sides)+w*math.sin(2*math.pi*i/sides))*r*s*q[i]) for i in range(sides)]
    cs = [mix(bark, "3f2a1c" if i % 2 else "96704a", R.uniform(.05, .32)) for i in range(sides)]; A, B = rg(a, 1), rg(b, 1)
    for i in range(sides): j = (i+1) % sides; m.f((B[i], A[i], A[j], B[j]), cs[i])
    for o, n, first in ((b, d, B), (a, -d, A)):
        prev = first
        for s, z, c in ((.86, .006, "8b6542"), (.80, .004, "e0b77c"), (.52, .004, "d3a567"), (.46, .004, "b98a50"), (.18, .004, "dcb277")):
            r2 = rg(o+n*z, s); m.strip(r2, prev, c) if n is d or n == d else m.strip(prev, r2, c); prev = r2
        m.f(prev if n == d else prev[::-1], "b07f48")
    return m.obj("log")
def thatch(L, Wd, H, loc=(0,0,0), rotz=0, seed=0, layers=3, n=12, thick=.055, base="cfa65a", over=.0):
    """Gable roof with the ridge along X: thick overlapping layers of straw with cut, uneven lower edges."""
    m = M(); R = rng(seed); dk, lt = mix(base, "7d5a2a", .55), mix(base, "f7e2a0", .35)
    for s in (1, -1):
        slope = Vector((0, s*Wd/2, -H)); nrm = Vector((0, s*H, Wd/2)).normalized(); top = Vector((0, 0, H))
        for k in range(layers):
            t0 = max(0, k/layers-.06); t1 = (k+1)/layers+.02; Lk = L*(1+.015*k); up = []; lo = []; und = []; cc = []
            for i in range(n+1):
                x = -Lk/2+Lk*i/n; j = R.uniform(-.018, .018) if 0 < i < n else 0; sag = .02*math.cos(math.pi*i/n*2)
                up.append(m.v(top+slope*t0+nrm*(.012+sag*.5)+Vector((x, 0, 0)))); lo.append(m.v(top+slope*(t1+j)+nrm*(thick+sag*.5)+Vector((x, 0, 0)))); und.append(m.v(top+slope*(t1+j-.03)+nrm*(-.02)+Vector((x, 0, 0)))); cc.append(mix(base, R.choice([dk, lt]), R.uniform(.05, .30)))
            for i in range(n):
                a = (up[i], lo[i], lo[i+1], up[i+1]); b = (lo[i], und[i], und[i+1], lo[i+1]); ca = [mix(cc[i], dk, .55), mix(cc[i], lt, .5), mix(cc[i], lt, .5), mix(cc[i], dk, .55)]; cb = [mix(cc[i], lt, .3), dk, dk, mix(cc[i], lt, .3)]
                m.f(a if s < 0 else a[::-1], ca if s < 0 else ca[::-1]); m.f(b if s < 0 else b[::-1], cb if s < 0 else cb[::-1])
            for e, flip in ((0, s > 0), (n, s < 0)):   # verge
                q = m.v(top+slope*t0+nrm*-.05+Vector((-Lk/2 if e == 0 else Lk/2, 0, 0))); f = (up[e], q, und[e], lo[e]); m.f(f[::-1] if not flip else f, mix(base, dk, .35))
    o = m.obj("thatch"); parts = [o]; nr = 9
    for i in range(nr): x = -L*.51+L*1.02*(i+.5)/nr; cc_ = mix(base, R.choice([lt, dk]), R.uniform(.1, .3)); parts.append(slab((L*1.02/nr-.004, .14, .060), (x, 0, H+.008+.012*math.cos(2*math.pi*(i+.5)/nr)), cc_, mix(cc_, dk, .3), .024))
    parts += [beam((-L*.52, s*.055, H+.055), (L*.52, s*.055, H+.055), .018, color="8a6034", bevel=0) for s in (1, -1)]
    return place(join(parts, "thatch"), loc, (0, 0, rotz))
def cone_thatch(r, h, loc, tiers=3, n=12, base="cfa65a", seed=0):
    m = M(); R = rng(seed); dk, lt = mix(base, "7d5a2a", .55), mix(base, "f7e2a0", .35)
    for k in range(tiers):
        t0, t1 = max(0, k/tiers-.05), (k+1)/tiers; f = lambda t: r*(t**1.15); g = lambda t: h*(1-t); cs = [mix(base, R.choice([dk, lt]), R.uniform(.05, .28)) for _ in range(n)]; N = n
        P = lambda q, z, i: m.v(q*math.cos(2*math.pi*i/N), q*math.sin(2*math.pi*i/N), z); js = [R.uniform(-.018, .018) for _ in range(N)]
        lo = [P(f(t1)+.035, g(t1)+.02+js[i], i) for i in range(N)]; un = [P(f(t1)-.03, g(t1)-.035+js[i], i) for i in range(N)]
        if k == 0: ap = m.v(0, 0, h+.05); [m.f((ap, lo[i], lo[(i+1) % N]), [mix(cs[i], dk, .3), mix(cs[i], lt, .5), mix(cs[i], lt, .5)]) for i in range(N)]
        else: up = [P(f(t0)+.004, g(t0), i) for i in range(N)]; [m.f((up[i], lo[i], lo[(i+1) % N], up[(i+1) % N]), [mix(cs[i], dk, .55), mix(cs[i], lt, .5), mix(cs[i], lt, .5), mix(cs[i], dk, .55)]) for i in range(N)]
        m.strip(lo, un, lambda i: mix(cs[i], lt, .3), dk)
        if k == tiers-1: m.f(un[::-1], dk)
    return place(m.obj("cone"), loc)
def window(w, h, loc, rotz=0, frame="6b4527", arch=False):
    """Glowing pane with a chunky frame, facing +Y before turning."""
    o = [bx((w, .02, h), (0, .004, 0), "ffc862", kind="glow_window", bevel=0), bx((w+.05, .045, .032), (0, .01, -.030), frame, bevel=0), bx((w+.04, .04, .028), (0, .01, h), frame, bevel=0), bx((.026, .036, h), (-w/2-.008, .01, 0), frame, bevel=0), bx((.026, .036, h), (w/2+.008, .01, 0), frame, bevel=0), bx((.014, .03, h), (0, .01, 0), frame, bevel=0), bx((w, .03, .014), (0, .01, h*.5), frame, bevel=0)]
    return place(join(o, "win"), loc, (0, 0, rotz))
def hexplate(r, z, color, edge=None):
    m = M(); a = lay(m, hexring(r, 1), z); b = lay(m, hexring(r+.02, 1), 0); m.f(a, color); m.strip(a, b, edge or color); return m.obj("plate")
def icon(name, target=(0,0,.8), dist=6.0, yaw=205, pitch=25):
    """kit.icon, then moves the camera until the subject fills 92% of the frame."""
    t = Vector(target); y, p = rad(yaw), rad(pitch); right = Vector((math.cos(y), math.sin(y), 0)); up = Vector((-math.sin(y)*math.sin(p), math.cos(y)*math.sin(p), math.cos(p)))
    for _ in range(3):
        path = kit.icon(name, tuple(t), dist, yaw, pitch); im = bpy.data.images.load(path); w, h = im.size; px = list(im.pixels)[3::4]; bpy.data.images.remove(im)
        on = [i for i, a in enumerate(px) if a > .1]; xs = [i % w for i in on]; ys = [i//w for i in on]; x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys); f = max(x1-x0, y1-y0)/w; unit = dist*36/60/w
        if .89 < f < .95 and abs(x0+x1-w) < 8 and abs(y0+y1-h) < 8 and x0 > 0 and y0 > 0: break
        t += right*((x0+x1-w)/2*unit)+up*((y0+y1-h)/2*unit); dist *= f/.92 if min(x0, y0) > 0 and max(x1, y1) < w-1 else 1.25
# ------------------------------------------------------------------ buildings
def finish(name, target, dist, icon_kw=None, yaws=(205, 35), pitch=40):
    shade_all(); soften()
    if "--noshot" not in sys.argv:
        shot(name, target, dist, yaws[0], pitch, (620,620)); shot(name+"_b", target, dist, yaws[1], pitch+8, (620,620))
    if icon_kw: icon("icon_"+name, **icon_kw)
    export("terrain", name)
def wheat_clump(m, x, y, R, h=.30, k=4):
    """A sheaf of plump stalks: narrow foot, fat golden ear, pale tip."""
    for i in range(k):
        a = 2*math.pi*(i+R.uniform(-.3, .3))/k; q = R.uniform(.018, .042); cx, cy = x+q*math.cos(a)*1.2, y+q*math.sin(a); H = h*R.uniform(.85, 1.18); r = R.uniform(.030, .037); lx, ly = math.cos(a)*.035+R.uniform(.0, .03), math.sin(a)*.035
        e = mix("edb42c", "ffcb45", R.random()); lo = mix("b57c26", "c98f2e", R.random()); ph = R.random()*2
        mid = [m.v(cx+lx*.6+math.cos(ph+u*2.094)*r, cy+ly*.6+math.sin(ph+u*2.094)*r, H*.58) for u in range(3)]; m.fan(m.v(cx+lx, cy+ly, H), mid, "ffe695", e); f = m.v(cx, cy, 0)
        for u in range(3): m.f((f, mid[(u+1) % 3], mid[u]), [lo, mix(e, lo, .25), mix(e, lo, .25)])
# ------------------------------------------------------------------ icons
def coin(r=.36, h=.085):
    m = M(); n = 18; P = lambda q, z: [m.v(r*q*math.cos(2*math.pi*i/n), r*q*math.sin(2*math.pi*i/n), z) for i in range(n)]
    a = [P(.93, 0), P(1, .018), P(1, h-.018), P(.93, h), P(.80, h), P(.76, h-.014)]; cs = ["9c6a18", "c98f28", "e8b53c", "ffe08a", "f7cf5f", "d39a2c"]
    for x, y, c0, c1 in zip(a, a[1:], cs, cs[1:]): m.strip(y, x, c1, c0)
    m.f(a[-1], "efbe45"); m.f(a[0][::-1], "9c6a18"); s = [m.v(r*q*math.cos(rad(90*i+45*(j)))*1, r*q*math.sin(rad(90*i+45*j)), h-.012+z) for i in range(4) for j, q, z in ((0, .56, .006), (1, .22, .010))]; c = m.v(0, 0, h+.018); m.fan(c, s, "fff0b0", "ffd45f"); return m.obj("coin")
def icon_gold():
    R = rng(2)
    for (x, y, n) in ((-.36,-.18,5), (.36,-.14,7), (.02,.36,3)):
        for i in range(n): place(copy(COIN(), (0,0,0)), (x+R.uniform(-.02,.02), y+R.uniform(-.02,.02), .092*i), (0, 0, R.uniform(0, 90)))
    shade_all(ground=False); icon("icon_gold", (0,.03,.27), 4.15, 195, 34)
def COIN(): o = coin(); o.name = "tmp"; return o
def icon_wood():
    for i, (x, z) in enumerate(((-.23,.21), (.23,.21), (0,.60))): log((x, -.62+.05*i, z), (x, .62-.06*i, z), .215, i+3, sides=12)
    for y in (-.28, .28): 
        pts = [(math.cos(rad(a))*r*1.0+cx, y, cz_+math.sin(rad(a))*r) for cx, cz_, r, angs in ((.23,.21,.235,range(-90,31,20)), (0,.60,.235,range(30,151,20)), (-.23,.21,.235,range(150,271,20))) for a in angs]; tube(pts+[pts[0]], .032, "e2c78c", 6)
    shade_all(ground=False); icon("icon_wood", (0,0,.40), 3.9, 218, 24)
def icon_stone():
    lit = lambda c, n: mix("a3a8b8", "e4e7ef", max(0, n.z)) if n.z > -.2 else col("6f7383")
    for x, y, z, w, d, h, r in ((-.29,-.02,0,.54,.56,.36,3), (.29,.02,0,.54,.52,.36,-4), (.02,-.02,.365,.56,.52,.36,14)):
        e = .075; ps = [bx((w, d, h), (0,0,0), lambda c, n: mix("7f8597", "b4b9c8", max(0, n.z)), bevel=.03)]+[bx((w-e*2+a, d-e*2+b, h-e*2+c), (0, 0, e-c/2), lit, bevel=.018) for a, b, c in ((0, 0, e*2+.03), (e*2+.03, 0, 0), (0, e*2+.03, 0))]
        place(join(ps, "block"), (x, y, z), (0, 0, r))
    shade_all(ground=False, ao=.4); icon("icon_stone", (0,0,.33), 3.5, 212, 26)
def icon_mana():
    m = M(); n = 6; ca = ["6cc4ff", "2f7fe0", "c4efff", "3f97ee", "8fdcff", "2a6fd2"]; P = lambda q, z: [m.v(q*math.cos(math.pi*i/3+.3), q*math.sin(math.pi*i/3+.3), z) for i in range(n)]; t, a, b, bt = m.v(0,0,1.2), P(.36, .78), P(.36, .46), m.v(0,0,0)
    for i in range(n): j = (i+1) % n; m.f((t, a[i], a[j]), mix(ca[i], "ffffff", .45), smooth=False); m.f((a[i], b[i], b[j], a[j]), ca[i], smooth=False); m.f((bt, b[j], b[i]), mix(ca[i], "12408f", .35), smooth=False)
    m.obj("gem"); icon("icon_mana", (0,0,.60), 3.3, 200, 14)
def arrow(up, colour, z, k=1.0):
    pts = [(-.17, 0), (.17, 0), (.17, .42), (.42, .42), (0, .92), (-.42, .42), (-.17, .42)]; pts = [(x*k, y*k) for x, y in pts]; o = prism(pts, .26*k, color=colour, bevel=.045, kind="vc")
    if not up: place(o, (0, 0, .92*k), (180, 0, 0))
    return place(o, (0, 0, z), (0, 0, 20))
def hexprism(z0, z1, r=.72):
    m = M(); hr = lambda q, n=3: [(x*r, y*r) for x, y in hexring(q, n)]; R = rng(3); inner, edge = lay(m, hr(.95), z1), lay(m, hr(1), z1-.04); m.f(inner, "9ac04f"); m.strip(inner, edge, "c6dd7c"); dz = [z1-R.uniform(.13, .24) for _ in inner]; h = lay(m, hr(1), lambda i: dz[i]); m.strip(edge, h, "7ba843", "4f7f2f"); bk = lay(m, hr(.95), lambda i: dz[i]+.02); m.strip(h, bk, "35551f"); zs = [z1-.1, z0+(z1-.1-z0)*.5, z0]
    for k in range(2): m.strip(lay(m, hr(.955), zs[k]), lay(m, hr(.945 if k == 0 else .93), zs[k+1]), ["95623a", "6b4830"][k], ["85552f", "553722"][k])
    m.f(lay(m, hr(.93), z0)[::-1], "4a3020"); return m.obj("hexp")
def icon_raise(): hexprism(0, .62); arrow(True, lambda c, n: mix("f2b22e", "ffe48a", max(0, n.z)), .70, .92); shade_all(ground=False, reach=.5); icon("icon_raise", (0,0,.76), 4.9, 200, 24)
def icon_lower(): hexprism(0, .42); arrow(False, lambda c, n: mix("3f97ee", "bfe6ff", max(0, n.z)), .56, .92); shade_all(ground=False, reach=.5); icon("icon_lower", (0,0,.68), 4.7, 200, 24)
for f in (icon_gold, icon_wood, icon_stone, icon_mana, icon_raise, icon_lower): TERRAIN[f.__name__] = f
# ------------------------------------------------------------------ pictures of the exported files
def lineup(names, name, cols=6, gap=2.5, pitch=42, yaw=205, night=False, ground=True, res=None):
    global LIB; LIB = {}
    for i, n in enumerate(names): x, y = -(i % cols)*gap, (i//cols)*gap*1.05; fetch(n); put(n, x, y, 0); ground and not n.startswith("turf_") and put("turf_a", x, y, 0)
    rows = -(-len(names)//cols); w = min(cols, len(names)); bpy.context.scene.world = bpy.data.worlds.new("w"); shot(name, (-(w-1)*gap/2, (rows-1)*gap/2, .35), 3.6*w*gap/2.5+4, yaw if yaw != 205 else 180, pitch, res or (1920, int(1920*(rows*.72+.35)/w)), ground=False, night=night)
LIB = {}
def fetch(n):
    if n in LIB: return LIB[n]
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, "terrain", n+".glb")); new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == "MESH":
            for s in o.material_slots: s.material = mat(s.material.name.split(".")[0])
            o.data.color_attributes[0].name = "Col"
    LIB[n] = [(o.data, o.matrix_world.copy()) for o in new if o.type == "MESH"]
    for o in new: bpy.data.objects.remove(o)
    return LIB[n]
def put(n, x, y, z=0, rot=0):
    for me, mw in fetch(n): o = bpy.data.objects.new(n, me); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(rot), 4, "Z") @ mw; bpy.context.scene.collection.objects.link(o)
def lineup_buildings(): lineup(["farm", "lumber_camp", "mine", "mana_well", "scaffold", "portal"], "lineup_buildings", 3)
def lineup_back(): lineup(["farm", "lumber_camp", "mine", "mana_well", "scaffold", "portal"], "lineup_back", 3, yaw=40)
PICS = dict(lineup_buildings=lineup_buildings, lineup_back=lineup_back)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(TERRAIN))
    for n in only: reset(); {**TERRAIN, **PICS}[n]()
