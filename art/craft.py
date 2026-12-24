"""The crafted detail every building shares: chipped stone, carved timber, single roof tiles, hammered metal, folded cloth, moss and ferns.
    import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from craft import *          (brings kit.py too)
Picture of everything here:  python art/build.py craft.py  -> art/shots/craft.png
How it works: a helper returns ONE object. Hanging and wall-mounted things face +Y with their back at y=0: turn them onto a wall with at_ang(o, radius, angle, z) or against(o, sk.at(angle, z)).
Cracks, moss and ivy are laid on what you already built:  sk = Skin([wall]); b.append(crack(sk, sk.at(200, .6), (0,0,-1), .3))
RULES FOR EVERY BUILDING (from the review of the archer)
 1 One hero shape, one continuous line, one colour of its own. Squint at a 115 px crop: it must be the first thing you name.
 2 Foot: plinth() and nothing else. No loose flowers, pebbles, grass or earth on it: it also has to look right on snow and bare earth. Growth is ONE accent (ivy with one fern at its root) and at most two thin moss lines.
 3 Gold budget: level 1 = roof ridges, eave line, one accent on the hero shape. Collars, hoops, straps, lanterns are iron, post caps wood. Level 2 earns the crown, banners, gold caps.
 4 Layout for BOTH levels at once: buttresses on corners (0, 60 ... 300), door at 270, front windows at 210 and 330, banners and ivy on faces or above openings. Nothing of level 2 may cover an opening of level 1.
 5 Night: at least two lit openings visible from yaw -30, 0 and 30 at distance 27.5, at both levels: door(fan=True) at 270, windows about .12 x .26 with the sill at .38 to .42, clear of the deck above.
 6 The game camera stands on the model's BACK (-Y, angle 270) about 50 degrees up; an eave hides everything under it by 1.2 x its overhang. Only `Head` turns.
Paint tricks used everywhere: upper edges lighter, lower edges darker, each stone/plank/tile its own near shade. Never noise. Order: build -> join -> clip -> finish()."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
V = Vector; UP = V((0, 0, 1)); GOLD = "e2a62c"; RND = random.Random(7)
MORTAR = mix("marble_shade", "stone_dark", .55); BLUES = ("2a5cc2", "2350b0", "3168d0", "2744a4"); ROPE = ("cfae72", "9c7a45")
rng = lambda seed: RND if seed is None else random.Random(seed)
# ================================================================ base: mesh builder and colour
class MB:
    """Mesh builder: faces with a colour each, or a list of colours per corner; `out` turns a face the right way round. mb = MB(); mb.face([p,q,r], "gold", UP); mb.obj("metal")"""
    def __init__(s): s.v, s.k, s.f, s.c = [], {}, [], []
    def i(s, p):
        k = tuple(round(a*4000) for a in p)
        if k not in s.k: s.k[k] = len(s.v); s.v.append(tuple(p))
        return s.k[k]
    def face(s, pts, c, out=None):
        pts = [V(p) for p in pts]
        if out is not None:
            n = V((0,0,0))
            for a, b in zip(pts, pts[1:]+pts[:1]): n += a.cross(b)
            if n.dot(V(out)) < 0:
                pts = pts[::-1]
                if isinstance(c, list): c = c[::-1]
        ix, cs = [], []
        for n, p in enumerate(pts):
            q = s.i(p)
            if q not in ix: ix.append(q); cs.append(col(c[n] if isinstance(c, list) else c))
        if len(ix) > 2: s.f.append(ix); s.c.append(cs)
    def obj(s, kind="vc", name="mb"):
        if not s.f: return None
        me = bpy.data.meshes.new(name); me.from_pydata(s.v, [], s.f); a = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); me.color_attributes.active_color = a
        for p, c in zip(me.polygons, s.c):
            p.use_smooth = True
            for l, q in zip(p.loop_indices, c): a.data[l].color = (*q[:3], 1)
        me.materials.append(mat(kind)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def shade(c, a=.06): c = col(c); f = 1+RND.uniform(-a, a); return tuple(x*f for x in c)
def mul(c, f): return tuple(min(1, x*f) for x in col(c))
def tone(c, v=.06, warm=1.0, R=RND):
    """A near neighbour of a colour: a little lighter or darker, warmer or cooler. tone("marble")"""
    c = col(c); f = 1+R.uniform(-v, v); w = R.uniform(-1, 1)*warm; return (c[0]*f*(1+.05*w), c[1]*f*(1+.012*w), c[2]*f*(1-.08*w))
def aim(o, at, d):
    """Turns something modelled along +Z so it points along d from `at`."""
    o.data.transform(Matrix.Translation(at) @ UP.rotation_difference(V(d).normalized()).to_matrix().to_4x4()); return o
def along(o, p0, d, up=UP):
    """Like aim, but the model's +Y ends up as near to `up` as it can (beams, planks on edge)."""
    z = V(d).normalized(); up = V(up); up = V((0, 1, 0)) if abs(up.dot(z)) > .98 else up; x = up.cross(z).normalized(); y = z.cross(x)
    m = Matrix((x, y, z)).transposed().to_4x4(); o.data.transform(Matrix.Translation(p0) @ m); return o
def at_ang(o, r, ang, z=0.0, at=(0,0)):
    """Turns something that faces +Y so it faces `ang` degrees at distance r. at_ang(door(), .5, 270)"""
    a = math.radians(ang); return place(o, (at[0]+r*math.cos(a), at[1]+r*math.sin(a), z), (0, 0, ang-90))
def against(o, at, lift=0.0):
    """Puts something that faces +Y on a wall point from Skin.at. against(window(), sk.at(210, .5))"""
    p, n = at; return place(o, p+n*lift, (0, 0, math.degrees(math.atan2(n.y, n.x))-90))
def inset(P, d):
    """Shrinks a 2D polygon (counter-clockwise) by d on every side."""
    out = []; n = len(P); C = (sum(p[0] for p in P)/n, sum(p[1] for p in P)/n)
    for i in range(n):
        a, b, c = P[i-1], P[i], P[(i+1) % n]; e, f = (b[0]-a[0], b[1]-a[1]), (c[0]-b[0], c[1]-b[1]); le, lf = math.hypot(*e) or 1, math.hypot(*f) or 1
        x, y = -e[1]/le-f[1]/lf, e[0]/le+f[0]/lf; q = x*x+y*y or 1; k = min(2*d/q, 1.6*d); m = math.hypot(C[0]-b[0], C[1]-b[1]); s = min(k, .8*m/math.sqrt(q)); out.append((b[0]+x*s, b[1]+y*s))
    return out
def nail(mb, p, n, r=.012, c="iron"):
    """A forged nail head or rivet, 4 triangles, into a metal MB."""
    n = V(n).normalized(); s = n.cross(UP); s = V((1, 0, 0)) if s.length < .1 else s.normalized(); u = s.cross(n); Q = [p+s*r, p+u*r, p-s*r, p-u*r]
    for i in range(4): mb.face((Q[i], Q[(i+1) % 4], p+n*r*.75), mul(c, 1.25 if (Q[i]+Q[(i+1) % 4]-p*2).dot(u) > 0 else .8), n+(Q[i]+Q[(i+1) % 4])*.5-p)
def spare(o):
    """Marks faces that carry their own shading (roof tiles, moss, leaves): the baked contact shade stays light on them."""
    if o: a = o.data.attributes.new("spare", "INT", "FACE"); a.data.foreach_set("value", [1]*len(o.data.polygons))
    return o
def strip_down(o, z=-.75):
    """Drops faces that look at the ground: the camera never sees them."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < z], context="FACES"); bm.to_mesh(o.data); bm.free(); return o
# ================================================================ plain shapes with one flat chamfer
def cbox(size, loc=(0,0,0), color="marble", rot=(0,0,0), ch=.02, taper=1.0, kind="vc"):
    """Box with one flat chamfer (44 triangles). cbox((.3, .1, .1), (0, 0, .2), "gold", kind="metal")"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: t = taper if v.co.z > 0 else 1; v.co = V((v.co.x*size[0]*t, v.co.y*size[1]*t, (v.co.z+.5)*size[2]))
    return place(new_obj("cbox", bm, color, kind, ch, seg=1), loc, rot)
def cprism(outline, depth, loc=(0,0,0), color="marble", rot=(0,0,0), ch=0.0, kind="vc"):
    """2D outline [(x, z)] pushed out along Y. cprism(arch(.2, .4), .1)"""
    bm = bmesh.new(); a = [bm.verts.new((x, -depth/2, z)) for x, z in outline]; b = [bm.verts.new((x, depth/2, z)) for x, z in outline]; n = len(a)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i+1) % n], a[(i+1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return place(new_obj("cprism", bm, color, kind, ch, seg=1), loc, rot)
def torus(R, r, loc=(0,0,0), color="gold", rot=(0,0,0), seg=20, sides=6, kind="metal"):
    """A ring lying flat. torus(.2, .02)"""
    mb = MB(); P = [[V(((R+r*math.cos(b))*math.cos(a), (R+r*math.cos(b))*math.sin(a), r*math.sin(b))) for b in (2*math.pi*j/sides for j in range(sides))] for a in (2*math.pi*i/seg for i in range(seg))]
    for i in range(seg):
        for j in range(sides):
            q = (P[i][j], P[(i+1) % seg][j], P[(i+1) % seg][(j+1) % sides], P[i][(j+1) % sides]); a = 2*math.pi*(i+.5)/seg
            mb.face(q, color, sum(q, V())/4-V((R*math.cos(a), R*math.sin(a), 0)))
    return place(mb.obj(kind, "torus"), loc, rot)
def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; return o
def paint(o, fn, kind="vc"):
    me = o.data
    for a in list(me.color_attributes): me.color_attributes.remove(a)
    a = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); me.color_attributes.active_color = a; me.materials.clear(); me.materials.append(mat(kind))
    for p in me.polygons:
        p.use_smooth = True; p.material_index = 0; c = col(fn(p.center, p.normal))
        for l in p.loop_indices: a.data[l].color = (*c[:3], 1)
    return o
def fuse(objs, voxel, fn, target=1500, smooth=3, cut=None):
    """Melts overlapping shapes into one sculpted skin, then simplifies it to broad planes."""
    o = join(objs, "fuse"); m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel; apply_mods(o)
    if cut:
        m = o.modifiers.new("b", "BOOLEAN"); m.operation = "DIFFERENCE"; m.object = cut; apply_mods(o); bpy.data.objects.remove(cut)
        m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = voxel; apply_mods(o)
    m = o.modifiers.new("s", "SMOOTH"); m.factor = .5; m.iterations = smooth; apply_mods(o)
    n = sum(len(p.vertices)-2 for p in o.data.polygons); m = o.modifiers.new("d", "DECIMATE"); m.ratio = min(1, target/n); apply_mods(o); return paint(o, fn)
def crystal(r, h, loc=(0,0,0), d=(0,0,1), sides=6, tip=.36, seed=0, lo="ice_deep", hi="ice", bulge=1.12, kind="vc", foot=.8):
    """A faceted crystal growing from loc along d."""
    R = random.Random(seed); mb = MB(); ph = R.uniform(0, 1); rr = [R.uniform(.88, 1.12) for _ in range(sides)]; T = V((R.uniform(-.25, .25)*r, R.uniform(-.25, .25)*r, h))
    ring_ = lambda k, z, j=0: [V((r*k*rr[i]*math.cos(2*math.pi*(i+ph)/sides), r*k*rr[i]*math.sin(2*math.pi*(i+ph)/sides), z+j*R.uniform(-.09, .09)*h)) for i in range(sides)]
    a, b = ring_(foot, 0), ring_(bulge, h*(1-tip), 1)
    for i in range(sides):
        j = (i+1) % sides; f = R.uniform(.15, .75); m0, m1 = a[i].lerp(b[i], .5), a[j].lerp(b[j], .5); c0, c1, c2 = mix(lo, hi, f*.45), mix(lo, hi, f*.6+.4), mix(hi, "snow", .15+f*.8)
        mb.face((a[i], a[j], m1, m0), c0); mb.face((m0, m1, b[j], b[i]), c1); mb.face((b[i], b[j], T), c2)
    return aim(mb.obj(kind, "crystal"), loc, d)
def gem(r, h, loc=(0,0,0), sides=6, kind="glow_magic", color="ice", up=.55):
    """A cut glowing gem, loc is its middle. gem(.05, .16)"""
    return place(lathe([(0, -h*(1-up)), (r, 0), (0, h*up)], color=color, sides=sides, bevel=0, kind=kind), loc)
def hewn(w=.2, d=.2, h=.2, loc=(0,0,0), c="marble", rot=(0,0,0), rough=.05, taper=1.0, ch=.02, seed=None, kind="vc"):
    """A single rough-cut stone standing on loc: uneven corners, light top edges, 44 triangles. Pile them for buttresses, plinths, pillars. hewn(.2, .3, .25)"""
    R = rng(seed); c = stone_color(c, R) if kind == "vc" else tone(c, .06, .5, R); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); m = min(w, d, h)
    for v in bm.verts: k = taper if v.co.z > 0 else 1; v.co = V((v.co.x*w*k, v.co.y*d*k, (v.co.z+.5)*h))+V([R.uniform(-rough, rough)*m for _ in range(3)])
    return place(new_obj("hewn", bm, lambda p, n: mix(mul(c, 1.05), "snow", .38) if .25 < n.z < .93 and kind == "vc" else mul(c, 1.12) if n.z >= .25 else mul(c, .72) if n.z < -.2 else mul(c, .95), kind, ch, 1), loc, rot)
# ================================================================ stone
def stone(mb, F, poly, depth, c, bevel=.014, R=RND, lo=False, tilt=.3, base=-.004, cuts=()):
    """One chipped stone from a 2D outline. F(x, y, d) puts it in the world, d out of the wall; +y counts as up for the light edge. About 5 triangles a corner, 3 when lo. cuts = x values where the face bends (round walls, corner stones)."""
    G = [sum(p[0] > q for q in cuts) for p in poly]
    if cuts:                # a point on the outline wherever a bend crosses it, marked with both strips it belongs to
        P, G = [], []; m = len(poly)
        for i in range(m):
            a, b = poly[i], poly[(i+1) % m]; P.append(a); G.append((sum(a[0] > q for q in cuts),)*2); X = [(k, q) for k, q in enumerate(cuts) if (a[0]-q)*(b[0]-q) < 0]
            for k, q in (X if b[0] > a[0] else X[::-1]): f = (q-a[0])/(b[0]-a[0]); P.append((q, a[1]+(b[1]-a[1])*f)); G.append((k, k+1))
        poly = P
    n = len(poly); I = inset(poly, bevel); ys = [p[1] for p in poly]; y0, y1 = min(ys), max(ys); cx, cy = sum(p[0] for p in I)/n, sum(p[1] for p in I)/n; w = max(1e-4, y1-y0)
    dd = depth*R.uniform(.75, 1.25); tx, ty = R.uniform(-tilt, tilt)*depth, R.uniform(-tilt, tilt)*depth; D = lambda p: dd+tx*(p[0]-cx)/w+ty*(p[1]-cy)/w; edge = .5*depth
    C = F(cx+R.uniform(-.15, .15)*w, cy+R.uniform(-.1, .2)*w, dd*1.12); hi = mix(mul(c, 1.06), "snow", .35)
    for i in range(n):
        a, b, p, q = poly[i], poly[(i+1) % n], I[i], I[(i+1) % n]; e = (b[0]-a[0], b[1]-a[1]); l = math.hypot(*e) or 1; lit = (-e[0]*.94-e[1]*-.3)/l*1.0; bc = mix(c, hi, min(1, lit*1.2)) if lit > 0 else mul(c, 1+.26*lit)
        if lo: mb.face((F(*a, base), F(*b, base), F(*q, D(q)), F(*p, D(p))), [mul(bc, .8), mul(bc, .8), bc, bc])
        else: mb.face((F(*a, base), F(*b, base), F(*b, edge), F(*a, edge)), mul(c, .72 if lit <= 0 else .95)); mb.face((F(*a, edge), F(*b, edge), F(*q, D(q)), F(*p, D(p))), bc)
        g = lambda p: mul(c, .93+.11*(p[1]-y0)/w)
        if not cuts: mb.face((F(*p, D(p)), F(*q, D(q)), C), [g(p), g(q), mul(c, 1.03)])
    for k in range(len(cuts)+1 if cuts else 0):
        Q = [p for p, t in zip(I, G) if k in t]; thin = 0 < k < len(cuts) and cuts[k]-cuts[k-1] < .02
        if len(Q) > 2: mb.face([F(*p, D(p)) for p in Q], [mix(mul(c, 1.08), "snow", .4) if thin else mul(c, .95+.09*(p[1]-y0)/w) for p in Q])
def chipped(w, h, chip=.5, R=RND, gap=.007):
    """Outline of a hewn block w by h with a few knocked-off corners."""
    s = min(w, h); K = [(gap, gap), (w-gap, gap), (w-gap, h-gap), (gap, h-gap)]; P = []
    for i in range(4):
        x, y = K[i]; a, b = K[i-1], K[(i+1) % 4]; r = R.random()
        if r < chip:
            m = R.uniform(.10, .19) if r > chip*.25 else R.uniform(.2, .34); k = R.uniform(.6, 1.5); u, v = m*s, m*s*k
            ea, eb = V((a[0]-x, a[1]-y)).normalized(), V((b[0]-x, b[1]-y)).normalized(); P += [(x+ea.x*u, y+ea.y*u), (x+eb.x*v, y+eb.y*v)]
        else: P.append((x+R.uniform(-.02, .02)*s, y+R.uniform(-.02, .02)*s))
    return P
def block(mb, A, B, C, D, depth=.03, c="marble", chip=.5, bevel=.014, gap=.007, R=RND, lo=False):
    """A chipped stone on the quad ABCD (counter-clockwise from outside, A lower left)."""
    n = (B-A).cross(D-A).normalized(); w = ((B-A).length+(C-D).length)/2; h = ((D-A).length+(C-B).length)/2
    F = lambda x, y, d: (A.lerp(B, x/w)).lerp(D.lerp(C, x/w), y/h)+n*d
    stone(mb, F, chipped(w, h, chip, R, gap), depth, c, bevel, R, lo)
def joint(c): return mul(mix(c, "stone", .35), .80)          # one step darker than the stone, never black
def stone_color(c, R, k=1.0, low=None):
    """The next stone's colour: mostly the wall's own, some greyer, some warmer."""
    r = R.random(); c = tone(c, .045, .8, R); c = mix(c, "stone", .26) if r < .12 else mix(c, "e2cda6", .30) if r < .24 else mix(c, "c3cde0", .28) if r < .34 else c
    return mix(low, c, min(1, k)) if low else c
def courses(mb, P, z0, z1, rows, n, closed=True, R=RND, c="marble", low=None, uneven=.12, skip=None, bend=None, holes=(), depth=.03, chip=.3, bevel=.014, gap=.006, lo=False, **k):
    """Rows of blocks on any wall: P(t, z) -> point, t 0..1 walking with the outside on the right. Lower rows are taller. bend(z) = radius makes the blocks follow a round wall. holes=[(t0, t1, top)] leaves room for a door, blocks end neatly at its sides."""
    hs = [(1.15-.3*i/max(1, rows-1))*R.uniform(1-uneven, 1+uneven) for i in range(rows)]; s = sum(hs); z = z0; j_ = .10
    for i in range(rows):
        zb = z+hs[i]*(z1-z0)/s; m = max(1, n+(R.choice((0, 0, 1, -1)) if closed and n > 8 else 0)); off = .5*(i % 2)+R.uniform(-.06, .06); H = [h for h in holes if z+(zb-z)*.35 < h[2]]
        if closed and H: a0, a1 = H[0][1], H[0][0]+1; m = max(2, round(m*(a1-a0))); q = .5 if i % 2 else 1; N = m if q == 1 else m+1; ts = [a0]+[a0+(a1-a0)*(j+q+R.uniform(-j_, j_))/m for j in range(N-1)]+[a1]
        elif closed: ts = [(j+off+R.uniform(-j_, j_))/m for j in range(m)]; ts.append(ts[0]+1)
        else: ts = [0]+[(j+(.5 if i % 2 else 1)+R.uniform(-.14, .14))/n for j in range(n if i % 2 else n-1)]+[1]
        for a, b in zip(ts, ts[1:]):
            if skip and skip(P((a+b)/2, (z+zb)/2)): continue
            cc = stone_color(c, R, .5+.8*i/max(1, rows-1) if low else 1, low)
            if bend:
                w = 2*math.pi*bend((z+zb)/2)*(b-a); m_ = max(1, math.ceil(2*math.pi*(b-a)/.3)); F = lambda x, y, d, a=a, b=b, w=w, z=z: (lambda t: P(t, z+y)+V((math.cos(2*math.pi*t), math.sin(2*math.pi*t), 0))*d)(a+(b-a)*x/w)
                stone(mb, F, chipped(w, zb-z, chip, R, gap), depth, cc, bevel, R, lo, .15, cuts=[w*(q+1)/m_ for q in range(m_-1)], **k)
            else: block(mb, P(a, z), P(b, z), P(b, zb), P(a, zb), depth, cc, chip, bevel, gap, R, lo)
        z = zb
def round_wall(r0, r1, z0, z1, rows=5, n=9, seed=None, flare=0.0, core=None, c="marble", holes=(), **k):
    """A round tower wall of big blocks that follow the curve. round_wall(.5, .42, .17, .95, 5, 9, c="f7f2e8", low="marble_shade", flare=.03)  8 to 10 blocks a course look best; flare widens the foot; holes=[(from, to, top)] in degrees leaves room for a door. ~45 triangles a block, lo=True ~30."""
    rad = lambda z: r0+(r1-r0)*(z-z0)/(z1-z0)+flare*max(0, 1-(z-z0)/(z1-z0)*2.2)**2; mb = MB()
    P = lambda t, z: V((rad(z)*math.cos(2*math.pi*t), rad(z)*math.sin(2*math.pi*t), z)); courses(mb, P, z0, z1, rows, n, True, rng(seed), c, bend=rad, holes=[(a/360, b/360, t) for a, b, t in holes], **k)
    zs = [z0+(z1-z0)*i/3 for i in range(4)]; return join([lathe([(rad(z)-.004, z) for z in zs], color=core or joint(c), sides=2*n, bevel=0), mb.obj()], "round_wall")
def flat_wall(p0, p1, z0, z1, rows=4, n=4, seed=None, lean=0.0, core=True, c="marble", **k):
    """A single straight wall face from (x,y) p0 to p1, outside on the RIGHT when walking. flat_wall((-.5,-.4), (.5,-.4), 0, .8, 4, 5)  lean tips the top inward. For walls that meet at corners use poly_wall, rect_wall or ring_wall."""
    a, b = V((*p0, 0)), V((*p1, 0)); nrm = (b-a).normalized().cross(UP); mb = MB(); P = lambda t, z: a.lerp(b, t)+UP*z-nrm*lean*(z-z0)/(z1-z0)
    courses(mb, P, z0, z1, rows, n, False, rng(seed), c, **k)
    if core: mb.face([P(0, z0)-nrm*.01, P(1, z0)-nrm*.01, P(1, z1)-nrm*.01, P(0, z1)-nrm*.01], joint(c), nrm)
    return mb.obj(name="flat_wall")
def ring_wall(P0, P1, z0, z1, rows=4, bw=.22, seed=None, c="marble", low=None, depth=.03, chip=.3, bevel=.014, gap=.006, uneven=.12, cap=True, lo=False):
    """A closed wall round any convex outline, with real corner stones that wrap both faces, long side left and right in turn. P0 = corners at the foot, P1 at the top [(x, y)], counter-clockwise; bw = block width. ring_wall([(-.4,-.3),(.4,-.3),(.4,.3),(-.4,.3)], None, 0, .6, 4, .2)"""
    R = rng(seed); P1 = P1 or P0; N = len(P0); mb = MB(); Z = lambda k, z: V((*P0[k % N], 0)).lerp(V((*P1[k % N], 0)), (z-z0)/(z1-z0))+UP*z; D = [(V((*P0[(k+1) % N], 0))-V((*P0[k], 0))).normalized() for k in range(N)]; O = [d.cross(UP) for d in D]
    hs = [(1.15-.3*i/max(1, rows-1))*R.uniform(1-uneven, 1+uneven) for i in range(rows)]; s = sum(hs); z = z0
    for i in range(rows):
        zb = z+hs[i]*(z1-z0)/s; tint = lambda: stone_color(c, R, .5+.8*i/max(1, rows-1) if low else 1, low); leg = {}
        for k in range(N):
            Ls = [(Z(j+1, z)-Z(j, z)).length for j in (k-1, k)]; big = (i+k) % 2; ll, lr = (min(Ls[0]*.42, bw*(.95 if big else .5))*R.uniform(.92, 1.08), min(Ls[1]*.42, bw*(.5 if big else .95))*R.uniform(.92, 1.08)); leg[k] = (ll, lr); T = math.tan(math.acos(max(-1, min(1, D[k-1].dot(D[k]))))/2)*.55
            def F(x, y, d, k=k, ll=ll, lr=lr, T=T, z=z): x -= ll; q = d*T; return Z(k, z+y)+(D[k]*(x-q*(1-x/lr))+O[k]*d if x >= 0 else D[k-1]*(x+q*(1+x/ll))+O[k-1]*d)
            stone(mb, F, chipped(ll+lr, zb-z, chip*.8, R, gap), depth*1.12, tint(), bevel, R, lo, .1, cuts=[ll-.004, ll+.004])
        for k in range(N):
            a0, a1, b0, b1 = Z(k, z)+D[k]*leg[k][1], Z(k+1, z)-D[k]*leg[(k+1) % N][0], Z(k, zb)+D[k]*leg[k][1], Z(k+1, zb)-D[k]*leg[(k+1) % N][0]; w = (a1-a0).length
            if w < bw*.12: continue
            m = max(1, round(w/bw)); J = [0]+[(j+R.uniform(-.1, .1))/m for j in range(1, m)]+[1]
            for a, b in zip(J, J[1:]): block(mb, a0.lerp(a1, a), a0.lerp(a1, b), b0.lerp(b1, b), b0.lerp(b1, a), depth, tint(), chip, bevel, gap, R, lo)
        z = zb
    I = lambda k, z: (lambda p: V((p.x, p.y, 0))*(1-.010/max(.05, V((p.x, p.y, 0)).length))+UP*p.z)(Z(k, z))
    for k in range(N): mb.face((I(k, z0), I(k+1, z0), I(k+1, z1), I(k, z1)), joint(c), O[k])
    if cap: mb.face([I(k, z1-.004) for k in range(N)], mul(joint(c), 1.1), UP)
    return mb.obj(name="ring_wall")
def rect_wall(w, d, z0, z1, rows=4, bw=.2, seed=None, lean=0.0, at=(0,0), **k):
    """The four walls of a house or hall with crafted corners, centred. rect_wall(.8, .6, 0, .5, 4, .2, seed=1)"""
    q = lambda e: [(at[0]+x*(w/2-e), at[1]+y*(d/2-e)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return ring_wall(q(0), q(lean), z0, z1, rows, bw, seed, **k)
def poly_wall(R0, R1, z0, z1, rows=4, n=3, sides=6, spin=0.0, seed=None, **k):
    """A many-sided tower wall with corner stones (corner radius R0 at the foot, R1 at the top), about n blocks a side. poly_wall(.6, .55, 0, .8, 4, 3, c="f7f2e8")"""
    q = lambda r: [(r*math.cos(2*math.pi*(i+spin)/sides), r*math.sin(2*math.pi*(i+spin)/sides)) for i in range(sides)]; return ring_wall(q(R0), q(R1), z0, z1, rows, 2*R0*math.sin(math.pi/sides)/n, seed, **k)
def ring_stones(r, z, h=.06, n=14, depth=.05, c="marble", seed=None, sides=0, chip=.35):
    """A cornice or kerb: one course of stones standing out from radius r, with a top you can see. ring_stones(.44, .93, .07, 14)"""
    R = rng(seed); mb = MB(); ts = [2*math.pi*(i+R.uniform(-.16, .16))/n for i in range(n)]; ts.append(ts[0]+2*math.pi); ro = r+depth
    k = lambda a: math.cos(math.pi/sides)/math.cos((a % (2*math.pi/sides))-math.pi/sides) if sides else 1
    for a, b in zip(ts, ts[1:]):
        cc = stone_color(c, R); g = .007/ro; a += g; b -= g; e = R.uniform(-.008, .008); P = lambda t, q, zz: V((math.cos(t)*q*k(t), math.sin(t)*q*k(t), zz)); w = .014; o = ro+e; tp = z+h+e*.5
        A, B, C, D = P(a, o, z), P(b, o, z), P(b, o, tp-w), P(a, o, tp-w); j = 2.2*w/o if R.random() < chip else .5*w/o; E, F = P(b-(j if e > 0 else .3*w), o-w, tp), P(a+(j if e <= 0 else .3*w), o-w, tp); G, H = P(b, r-.03, tp), P(a, r-.03, tp); hi = mix(mul(cc, 1.05), "snow", .4)
        m = P((a+b)/2, 1, 0); mb.face((A, B, C, D), [mul(cc, .82), mul(cc, .82), cc, cc], m); mb.face((D, C, E, F), hi, m+UP); mb.face((F, E, G, H), [mul(cc, 1.03), mul(cc, 1.03), mul(cc, .9), mul(cc, .9)], UP)
        t = V((-m.y, m.x, 0)); mb.face((A, D, F, H, P(a, r-.03, z)), mul(cc, .7), -t); mb.face((B, C, E, G, P(b, r-.03, z)), mul(cc, .7), t); mb.face((A, B, P(b, r-.03, z), P(a, r-.03, z)), mul(cc, .62), -UP)
    return mb.obj(name="ring_stones")
def plinth(steps=((.80, .10), (.66, .08)), seed=4, c="f7f2e8", sides=6, spin=0.0, z=0.0, cracks=((232, .765, 60, .12),), moss=(), chip=.22):
    """The foot EVERY tower stands on: wide low steps of big pale hewn blocks, calm flat tops, light worn edges, a few knocked-off corners, one crack. steps = (corner radius, height), lowest first; the top is at the sum of the heights (.18). plinth()  sides=24 for a round one. cracks = (angle, corner radius, heading, length), kept on one flat top. moss = angles: a thin line of moss grows in the joint nearest to each (two at most; none on a snow or ice tower). ~600 triangles."""
    R = rng(seed); mb = MB(); q = lambda k: V((math.cos(2*math.pi*(k+spin)/sides), math.sin(2*math.pi*(k+spin)/sides), 0)); out = []; z0 = z; jc = joint(c); joints = []
    for i, (r, h) in enumerate(steps):
        last = i == len(steps)-1; rin = (r*.62 if last else steps[i+1][0]-.05)/r; zt = z0+h; S = 2*r*math.sin(math.pi/sides); g = .006/S; J = []      # joints as side number + part of a side; never at a corner
        for k in range(sides if sides < 9 else 0): J += [k+.30+R.uniform(-.05, .05), k+.70+R.uniform(-.05, .05)] if i % 2 == 0 else [k+.5+R.uniform(-.09, .09)]
        if sides > 8: J = [sides*(j+.5*(i % 2)+R.uniform(-.08, .08))/(12-3*(i % 2)) for j in range(12-3*(i % 2))]
        pt = lambda t: q(int(t//1)).lerp(q(int(t//1)+1), t % 1)*r; nr = lambda t: (q(int(t//1))+q(int(t//1)+1)).normalized()
        for t in J: p = pt(t); joints.append((math.degrees(math.atan2(p.y, p.x)) % 360, p*(1-.03/r)+UP*zt, p*(rin+.06/r if last else rin+.05/r)+UP*zt))
        for a, b in zip(J, J[1:]+[J[0]+sides]):
            cw = min(.2, R.uniform(.014, .035)/S) if sides < 9 else 0; T = [a+g]+[t for k in range(int(a)+1, int(b)+1) for t in ((k-cw, k+cw) if cw else (k,))]+[b-g]; cc = stone_color(c, R); e = R.uniform(-.004, .004); w = .017; hi = mix(mul(cc, 1.06), "snow", .5); knock = R.random(); L, M, I, N = [], [], [], []
            for j, t in enumerate(T):
                p, n = pt(t), nr(t); d = .001 if j not in (0, len(T)-1) or R.random() > .5 else -.002; k = 2.6 if (knock < chip and j == 0) or (knock > 1-chip and j == len(T)-1) else 1
                L.append(p+n*d+UP*z0); M.append(p+n*d+UP*(zt+e-w*k)); f = 1-w*k/r; I.append(V((p.x*f, p.y*f, zt+e))); N.append(V((p.x*rin, p.y*rin, zt+e)))
            for j in range(len(T)-1):
                n = nr((T[j]+T[j+1])/2); sd = mul(cc, .97 if cw and j % 2 == 0 or not cw else 1.06); mb.face((L[j], L[j+1], M[j+1], M[j]), [mul(sd, .84), mul(sd, .84), sd, sd], n); mb.face((M[j], M[j+1], I[j+1], I[j]), hi, n+UP); mb.face((I[j], I[j+1], N[j+1], N[j]), [mul(cc, 1.04), mul(cc, 1.04), mul(cc, .96), mul(cc, .96)], UP)
            for j, sg in ((0, -1), (-1, 1)): t = UP.cross(nr(T[j]))*sg; mb.face((L[j], M[j], I[j], N[j], N[j]-UP*h), mul(jc, .9), t)
        out.append(lathe([(r-.012, z0), (r-.012, zt-.012)], color=jc, sides=sides, bevel=0, spin=spin))
        if last: mb.face([q(k)*(r*rin-.008)+UP*(zt+.001) for k in range(sides)], mul(c, .97), UP)
        z0 = zt
    o = join(out+[mb.obj()], "plinth"); sk = Skin([o]); X = []
    for a, r, hd, l in cracks: a, hd = math.radians(a), math.radians(hd); X.append(crack(sk, sk.on(math.cos(a)*r*hex_r(a, 1), math.sin(a)*r*hex_r(a, 1)), (math.cos(hd), math.sin(hd), 0), l, .012, R.random()))
    for a in moss: _, p0, p1 = min(joints, key=lambda j: abs((j[0]-a+180) % 360-180)); X.append(moss_line(sk, p0, p1, .03, R.random()))
    return join([o]+X, "plinth")
def hex_r(a, R):
    """Distance to the edge of a hexagon with corner radius R (corners on +-X) at angle a in radians."""
    return R*math.cos(math.pi/6)/math.cos((a % (math.pi/3))-math.pi/6)
def merlon(w=.16, d=.1, h=.16, c="marble", seed=None):
    """A battlement tooth: chipped block with a worn cap stone, faces +Y, base at the origin. at_ang(merlon(), .5, 270, 1.0)"""
    R = rng(seed); mb = MB(); cc = stone_color(c, R)
    for a in range(4):
        wd, dp = (w, d) if a % 2 == 0 else (d, w); m = Matrix.Rotation(math.radians(90*a), 3, "Z"); F = lambda x, y, q: m @ V((wd/2-x, dp/2+q-.012, y)); stone(mb, F, [(p[0], p[1]) for p in chipped(wd, h, .4, R, .004)], .012, cc, .012, R, True)
    F = lambda x, y, q: V((x-w/2-.014, y-d/2-.014, h-.004+q)); stone(mb, F, chipped(w+.028, d+.028, .5, R, 0), .05, mix(cc, "snow", .4), .022, R); return mb.obj(name="merlon")
# ================================================================ what grows and breaks on a surface
class Skin:
    """Something to lay cracks, moss and ivy on. sk = Skin([wall, foot]); sk.at(210, .5) = (point, outward) on a wall by angle and height; sk.on(.3, .6) = the same looking straight down."""
    def __init__(s, objs):
        P, F = [], []
        for o in objs: n = len(P); P += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[n+i for i in p.vertices] for p in o.data.polygons]
        s.t = BVHTree.FromPolygons(P, F)
    def at(s, ang, z, c=(0,0)):
        a = math.radians(ang); n = V((math.cos(a), math.sin(a), 0)); o = V((*c, z)); h = s.t.ray_cast(o+n*3, -n)[0]; return (h or o+n*.3, n)
    def on(s, x, y): h = s.t.ray_cast(V((x, y, 9)), -UP)[0]; return (h or V((x, y, 0)), UP)
    def lay(s, p, n, lift=.004): h = s.t.ray_cast(p+n*.12, -n)[0]; return (h if h and (h-p).length < .14 else p)+n*lift
def crack(sk, at, d=(0,0,-1), l=.3, w=.016, seed=None, branch=True, c="77727c", light="fffaf0"):
    """A long crack with a light lower edge. crack(sk, sk.at(215, .75), (0,0,-1), .35)  ~45 triangles."""
    R = rng(seed); p, n = at; d = V(d).normalized(); s = n.cross(d); k = max(3, round(l/.05)); mb = MB(); L = []; x = 0
    for i in range(k+1): L.append((p+d*(l*i/k)+s*x, w*(.35+.65*math.sin(math.pi*min(1, .25+.75*i/k))) if i < k else 0)); x += R.choice((-1, 1))*R.uniform(.35, 1)*l/k*.6
    for (a, wa), (b, wb) in zip(L, L[1:]):
        for o0, o1, cc, lf in ((-.5, .5, c, .005), (.5, 1.0, light, .0045)): mb.face([sk.lay(a+s*wa*o0, n, lf), sk.lay(a+s*wa*o1, n, lf), sk.lay(b+s*wb*o1, n, lf), sk.lay(b+s*wb*o0, n, lf)], cc, n)
    if branch: a, wa = L[k//2]; e = a+(d*.6+s*R.choice((-1, 1))).normalized()*l*.3; mb.face([sk.lay(a-d*wa*.4, n, .005), sk.lay(a+d*wa*.4, n, .005), sk.lay(e, n, .005)], c, n)
    return spare(mb.obj(name="crack"))
def moss(sk, at, w=.2, h=.07, seed=None, drips=4, c="6d8a3f", light="93b04f", dark="48602f", t=.010):
    """A thin ragged skin of moss hanging from a joint or ledge: at = a point ON the joint, w wide, h = its longest drip. moss(sk, sk.at(240, .33), .2, .07)  Snow: c="snow_shade", light="snow", dark="b4c6de". ~90 triangles. Sparingly: two or three on a building."""
    R = rng(seed); p, n = at; s = n.cross(UP); s = V((1, 0, 0)) if s.length < .2 else s.normalized(); u = s.cross(n); N = drips*3; mb = MB(); ph = R.uniform(0, 1); K = [R.uniform(.45, 1) for _ in range(drips+2)]
    X = [w*(i/N-.5)*(1+R.uniform(-.02, .02)) for i in range(N+1)]; env = [math.sin(math.pi*min(1, max(0, .03+.94*i/N)))**.85 for i in range(N+1)]; drop = [h*env[i]*(.32+.68*K[int((i+1)//3)]*(.5+.5*math.cos(2*math.pi*(i+ph*.6)/3))) for i in range(N+1)]
    U = [(.010, -.004), (.004, t*.8), (-.38, t), (-.82, t*.8), (-1.0, -.003)]; top = [R.uniform(-.004, .006) for _ in X]; G = [[None]*(N+1) for _ in U]; pos = lambda i, j: p+s*X[i]+u*((U[j][0]+top[i]) if j < 2 else U[j][0]*drop[i]); dep = [[max(-.03, min(.11, (sk.lay(pos(i, j), n, 0)-pos(i, j)).dot(n))) for i in range(N+1)] for j in range(len(U))]
    for j in range(len(U)):
        for i in range(N+1): d = max(dep[b][a] for a in range(max(0, i-1), min(N, i+1)+1) for b in range(max(0, j-1), min(len(U)-1, j+1)+1)) if 0 < i < N else dep[j][i]; G[j][i] = pos(i, j)+n*(d+(U[j][1] if 0 < i < N else -.003))
    cs = [light, mix(light, c, .35), c, mul(c, .74), dark]; f = [R.uniform(.92, 1.08) for _ in X]
    for j in range(len(U)-1):
        for i in range(N): mb.face((G[j][i], G[j+1][i], G[j+1][i+1], G[j][i+1]), [mul(cs[j], f[i]), mul(cs[j+1], f[i]), mul(cs[j+1], f[i+1]), mul(cs[j], f[i+1])], n)
    return spare(mb.obj(name="moss"))
def moss_line(sk, p0, p1, w=.03, seed=None, n=UP, c="6d8a3f", light="93b04f", dark="48602f"):
    """A thin line of moss filling a joint on a flat top (or on a wall: n = outward). moss_line(sk, (.5, -.4, .18), (.62, -.3, .18))  ~40 triangles."""
    R = rng(seed); a, b, n = V(p0), V(p1), V(n); d = (b-a).normalized(); s = n.cross(d); k = max(3, round((b-a).length/.035)); mb = MB(); L = []
    for i in range(k+1): q = a.lerp(b, i/k)+s*R.uniform(-.2, .2)*w; W = w*.5*(math.sin(math.pi*(.08+.84*i/k))**.7)*R.uniform(.7, 1.3); m = sk.lay(q, n, 0); m = max((sk.lay(q+s*W*e, n, 0) for e in (-1, 0, 1)), key=lambda v: v.dot(n)); m = q+n*(m-q).dot(n); L.append((m-s*W-n*.004, m+n*.008, m+s*W-n*.004))
    for x, y in zip(L, L[1:]): mb.face((x[0], y[0], y[1], x[1]), [dark, dark, light, light], n); mb.face((x[1], y[1], y[2], x[2]), [light, light, c, c], n)
    return spare(mb.obj(name="moss_line"))
def leaf(mb, p, n, d, s, c):
    """One pointed leaf (4 triangles) lying on normal n, tip along d."""
    d = V(d).normalized(); x = n.cross(d).normalized(); t = p+d*s+n*s*.12; b = p-d*s*.12; m = p+d*s*.35+n*s*.16; l, r = p+x*s*.52+d*s*.1, p-x*s*.52+d*s*.1; hi, lo = mul(c, 1.25), mul(c, .8)
    for q, cc in (((b, m, l), lo), ((l, m, t), c), ((b, r, m), c), ((r, t, m), hi)): mb.face(q, cc, n)
def ivy(sk, path, leaves=30, size=.045, spread=.06, seed=None, c="leaf", at=(0,0), flowers=0):
    """Ivy climbing one side: path = [(angle, z), ...] from the foot up. ivy(sk, [(225,.05), (232,.4), (222,.8)], 30)  ~190 triangles."""
    R = rng(seed); S = []; mb = MB(); N = max(4, len(path)*3)
    for i in range(N+1): t = i/N*(len(path)-1); k = min(int(t), len(path)-2); f = t-k; a, z = (path[k][j]+(path[k+1][j]-path[k][j])*f for j in (0, 1)); S.append(sk.at(a+R.uniform(-3, 3), z, at))
    for i in range(leaves):
        t = (i+R.random())/leaves*N; k = min(int(t), N-1); p = S[k][0].lerp(S[k+1][0], t-k); n = S[k][1]; s = n.cross(UP); w = spread*(1.15-.7*i/leaves); q = p+s*R.uniform(-w, w)+UP*R.uniform(-.02, .02)
        leaf(mb, sk.lay(q, n, .012+.018*R.random()), (n+V((R.uniform(-.3, .3), R.uniform(-.3, .3), R.uniform(0, .5)))).normalized(), -UP*R.uniform(.5, 1)+s*R.uniform(-.8, .8), size*R.uniform(.75, 1.25)*(1.1-.35*i/leaves), tone(R.choice((c, c, "leaf_dark", "6aa83f")), .1, .5, R))
    for i in range(flowers): p, n = S[R.randrange(1, N)]; s = n.cross(UP); bloom_into(mb, sk.lay(p+s*R.uniform(-spread, spread), n, .035), n, .022, "f4f0ff", R)
    return join([tube([p+n*.006 for p, n in S], [.013-.009*i/N for i in range(N+1)], "bark", 4), spare(mb.obj())], "ivy")
def bloom_into(mb, p, n, r, c, R=RND):
    s = n.cross(V((.3, .2, 1))).normalized(); u = s.cross(n); a0 = R.random()*6
    for i in range(5): a = a0+2*math.pi*i/5; d, t = s*math.cos(a)+u*math.sin(a), u*math.cos(a)-s*math.sin(a); mb.face((p, p+d*r*.7+t*r*.45, p+d*r*1.15+n*r*.25, p+d*r*.7-t*r*.45), [mul(c, .75), c, mul(c, 1.1), c], n)
    nail_ = [p+(s*math.cos(a)+u*math.sin(a))*r*.32+n*r*.16 for a in (0, 2.1, 4.2)]; mb.face(nail_, "gold", n)
def flowers(at, n=4, h=.07, spread=.06, c="8fb4f2", seed=None):
    """A few little blossoms on stems. flowers((.6, -.3, 0), 4, c="f2a0bd")  ~15 triangles each."""
    R = rng(seed); mb = MB(); at = V(at)
    for i in range(n):
        p = at+V((R.uniform(-1, 1), R.uniform(-1, 1), 0))*spread; q = p+UP*h*R.uniform(.7, 1.2)+V((R.uniform(-.01, .01), R.uniform(-.01, .01), 0))
        for k in range(3): a = 2.1*k; b = 2.1*(k+1); e = .005; mb.face((p+V((math.cos(a)*e, math.sin(a)*e, 0)), p+V((math.cos(b)*e, math.sin(b)*e, 0)), q), "grass_dark", V((math.cos(a+1), math.sin(a+1), 0)))
        bloom_into(mb, q, V((R.uniform(-.3, .3), R.uniform(-.3, .3), 1)).normalized(), .026*R.uniform(.85, 1.15), c, R)
    return spare(mb.obj(name="flowers"))
def tuft(at, h=.13, n=6, spread=.035, c="grass", seed=None, lean=.5):
    """A tuft of chunky grass blades, darker at the root. tuft((.7, .1, 0), .13)  36 triangles.  Gold grass: c="hill"."""
    R = rng(seed); mb = MB(); at = V(at)
    for i in range(n):
        a = 2*math.pi*(i+R.random()*.7)/n; o = V((math.cos(a), math.sin(a), 0)); p = at+o*spread*R.uniform(.2, 1); s = V((-o.y, o.x, 0))*h*.13; H = h*R.uniform(.65, 1.15); m = p+UP*H*.55+o*H*lean*.22; t = p+UP*H*R.uniform(.85, 1)+o*H*lean*R.uniform(.6, 1.1)
        cc = tone(R.choice((c, c, "grass_light" if c == "grass" else c)), .08, .4, R); lo, hi = mul(cc, .6), mul(cc, 1.2)
        for q, sg in ((o*.0012, 1), (o*-.0012, -1)): mb.face((p-s+q, p+s+q, m+s*.8+q, m-s*.8+q), [lo, lo, cc, cc], o*sg-UP*sg*.4); mb.face((m-s*.8+q, m+s*.8+q, t+q), [cc, cc, hi], o*sg-UP*sg*.4)
    return spare(mb.obj(name="tuft"))
def fern(at, r=.16, n=6, h=.1, c="leaf", seed=None, n_dir=None):
    """A small fern: arching notched fronds with a light mid rib. fern((.66, -.2, .1), .15)   from a wall joint: fern(p, .1, 5, n_dir=n)  ~220 triangles. One on a building."""
    R = rng(seed); mb = MB(); at = V(at); W = (.16, .27, .30, .25, .17, .08)
    for i in range(n):
        a = 2*math.pi*(i+R.uniform(-.25, .25))/n; o = V((math.cos(a), math.sin(a), 0))
        if n_dir is not None: s_ = V(n_dir).cross(UP); f = (i+.5)/n*2-1; o = (V(n_dir)*(1-abs(f)*.6)+s_*f).normalized()
        L = r*R.uniform(.8, 1.15); s = V((-o.y, o.x, 0)); K = 6; e = R.uniform(.92, 1.08); M = [at+o*L*(k/K)+UP*h*e*math.sin(math.pi*.76*(k/K)**.8) for k in range(K+1)]; cc = tone(c, .12, .5, R)
        for k in range(K):
            w = L*W[k]; w1 = L*(W[k+1] if k < K-1 else 0); d = M[k+1]-M[k]
            for sg in (1, -1): A, B = M[k]+s*sg*w*.42-UP*w*.1, M[k+1]+s*sg*w1*.42-UP*w1*.1; t = M[k]+d*.95+s*sg*w-UP*w*.32; mb.face((M[k], A, t, B, M[k+1]), [mul(cc, .62), mul(cc, .95), mul(cc, 1.35), mul(cc, 1.05), mul(cc, .7)], UP+o*.3)
            b = L*.018*(1-k/K*.7); mb.face((M[k]-s*b+UP*.003, M[k]+s*b+UP*.003, M[k+1]+s*b*.8+UP*.003, M[k+1]-s*b*.8+UP*.003), mix(mul(cc, 1.3), "grass_light", .5), UP+o*.3)
    return spare(mb.obj(name="fern"))
def pebble(at, r=.04, c=None, seed=None):
    """A smooth pebble with a light dab on top. pebble((.7, .2, 0), .05)  ~26 triangles."""
    R = rng(seed); c = tone(c or R.choice(("stone", "stone_dark", "rock_light", "c9b79a", "a8867a")), .06, .8, R); N = 6; mb = MB(); at = V(at); sq = R.uniform(.7, .95); a0 = R.random()*6; h = r*R.uniform(.55, .8); J = [R.uniform(.85, 1.15) for _ in range(N)]
    G = [[at+V((math.cos(a0+i*math.pi/3)*r*k*J[i], math.sin(a0+i*math.pi/3)*r*k*sq*J[i], z)) for i in range(N)] for k, z in ((.92, -.01), (1, h*.4), (.55, h*.92))]
    for i in range(N): j = (i+1) % N; mb.face((G[0][i], G[0][j], G[1][j], G[1][i]), mul(c, .72)); mb.face((G[1][i], G[1][j], G[2][j], G[2][i]), [mul(c, .9), mul(c, .9), mul(c, 1.1), mul(c, 1.1)])
    mb.face(G[2], mix(c, "snow", .4)); return mb.obj(name="pebble")
# ================================================================ timber
def grain(mb, F, l, w, n=3, c="wood", R=RND):
    """Carved grooves along a wooden face: F(x along 0..l, y across -w/2..w/2) -> point just proud of it. A dark cut with a light lip, 4 triangles each."""
    for i in range(n):
        y = (-.5+(i+R.uniform(.3, .7))/n)*w*.86; a = l*R.uniform(.03, .4); b = min(l*.97, a+l*R.uniform(.3, .6)); m = (a+b)/2+R.uniform(-.1, .1)*l; t = w*R.uniform(.035, .06)
        mb.face([F(a, y), F(m, y-t), F(b, y+R.uniform(-.03, .03)*w), F(m, y+t)], mul(c, .5)); mb.face([F(a, y), F(m, y-t*2.1), F(b, y), F(m, y-t)], mul(c, 1.35))
def plank(l=.6, w=.12, d=.035, c="wood", nails=1, cuts=3, seed=None, metal="iron"):
    """A carved board lying along X, centred, bottom at z=0, worn edges, end grain, nails near each end. plank(.6, .12)  ~40 triangles. Upright: place(o, rot=(90,0,0)) or along()."""
    R = rng(seed); c = tone(c, .11, .8, R); mb, mt = MB(), MB(); h = min(.012, d*.3); S = [(-w/2, 0), (-w/2, d-h), (-w/2+h, d), (w/2-h, d), (w/2, d-h), (w/2, 0)]; e = [[s*l/2+R.uniform(-.012, .012) for _ in range(2)] for s in (-1, 1)]
    X = lambda s, y: e[s][0]+(e[s][1]-e[s][0])*(y/w+.5); P = [[V((X(s, y), y, z)) for y, z in S] for s in (0, 1)]; hi = mul(c, 1.22)
    for i, cc in enumerate((mul(c, .72), hi, None, mul(c, 1.1), mul(c, .72))): mb.face((P[0][i], P[0][i+1], P[1][i+1], P[1][i]), cc or [mul(c, 1.04), mul(c, .96), mul(c, 1.04), mul(c, .96)], [V((0, -1, 0)), V((0, -1, 1)), UP, V((0, 1, 1)), V((0, 1, 0))][i])
    for s, x in ((0, -1), (1, 1)): mb.face(P[s], mix(c, "wood_light", .7), (x, 0, 0)); y = d*.5; q = V((x*.0015, 0, 0)); mb.face([V((X(s, -w*.38), -w*.38, y))+q, V((X(s, 0), 0, y+d*.14))+q, V((X(s, w*.38), w*.38, y))+q, V((X(s, 0), 0, y-d*.02))+q], mul(c, .6), (x, 0, 0))
    grain(mb, lambda x, y: V((x-l/2, y, d+.0025)), l, w-2*h, cuts, c, R)
    for i in range(nails):
        for s in (-1, 1): nail(mt, V((s*(l/2-.03), (0 if nails == 1 else (i-.5)*w*.5), d)), UP, .011, metal)
    return join([mb.obj(), mt.obj("metal")], "plank")
def beam(p0, p1, w=.07, h=None, c="wood_dark", up=UP, cuts=2, rings=True, seed=None):
    """A squared timber from p0 to p1 with worn corners, grooves and end rings. beam((0,0,0), (0,0,.8), .08)  ~90 triangles; rings=False and cuts=0 for 32."""
    R = rng(seed); p0, p1 = V(p0), V(p1); L = (p1-p0).length; h = h or w; c = tone(c, .08, .8, R); mb = MB(); k = .24*min(w, h); a, b = w/2, h/2; S = [(a, -b+k), (a, b-k), (a-k, b), (-a+k, b), (-a, b-k), (-a, -b+k), (-a+k, -b), (a-k, -b)]
    zs = [0, L*R.uniform(.4, .6), L]; G = [[V((x*(1+R.uniform(-.04, .04)), y*(1+R.uniform(-.04, .04)), z)) for x, y in S] for z in zs]
    for u, v in zip(G, G[1:]):
        for i in range(8): j = (i+1) % 8; mb.face((u[i], u[j], v[j], v[i]), mul(c, 1.28 if i % 2 else (1.05 if i == 2 else .95 if i != 6 else .7)))
    for z, T, s in ((0, G[0], -1), (L, G[-1], 1)):
        lt = mix(c, "wood_light", .75); C = V((0, 0, z)); n = V((0, 0, s))
        if rings:
            prev = T
            for f, cc in ((.8, mul(c, 1.0)), (.62, lt), (.48, mul(lt, .62)), (.0, mul(lt, 1.08))):
                if f == 0: mb.face(prev, cc, n)
                else: q = [C+(p-C)*f for p in T]; [mb.face((prev[i], prev[(i+1) % 8], q[(i+1) % 8], q[i]), cc, n) for i in range(8)]; prev = q
        else: mb.face(T, lt, n)
    for (nx, ny), wd, of in (((1, 0), h, a), ((-1, 0), h, a), ((0, 1), w, b), ((0, -1), w, b)):
        if cuts: grain(mb, lambda x, y: V((nx*(of+.003)-ny*y, ny*(of+.003)+nx*y, x)), L, (wd-2*k), cuts, c, R)
    return along(mb.obj(name="beam"), p0, p1-p0, up)
def strap(p, d, w=.07, h=None, l=.035, c="iron", up=UP, nails=True):
    """An iron (or gold) strap round a beam of size w by h, with a nail on each face. strap((0,0,.4), (0,0,1), .08)  ~32 triangles."""
    h = h or w; mb = MB(); a, b = w/2+.007, h/2+.007; S = [(a, -b), (a, b), (-a, b), (-a, -b)]; q = .006; I = lambda v: V((v.x-math.copysign(.016, v.x), v.y-math.copysign(.016, v.y), 0))
    for i in range(4):
        u, v = V((*S[i], 0)), V((*S[(i+1) % 4], 0)); n = (u+v).normalized(); mb.face((u, v, v+UP*l, u+UP*l), [mul(c, .85), mul(c, .85), mul(c, 1.1), mul(c, 1.1)], n); mb.face((u+UP*l, v+UP*l, I(v)+UP*(l+q), I(u)+UP*(l+q)), mul(c, 1.6), n+UP)
        mb.face((u, v, I(v)-UP*q, I(u)-UP*q), mul(c, .6), n-UP)
        if nails: nail(mb, (u+v)/2+UP*l/2, n, .011, mul(c, 1.35))
    d = V(d).normalized(); return along(mb.obj("metal", "strap"), V(p)-d*l/2, d, up)
def lash(p, d, r=.045, turns=3, w=.018, sides=9, square=False):
    """Rope wound round a post of radius r (square=True for a squared beam of that half width). lash((0,0,.5), (0,0,1), .05)  ~110 triangles."""
    mb = MB(); N = turns*2+1; k = lambda i: 1/max(abs(math.cos(2*math.pi*i/sides)), abs(math.sin(2*math.pi*i/sides)))**.75 if square else 1
    G = [[V((math.cos(2*math.pi*(i+.25*j)/sides)*(r*k(i)+(w*.75 if j % 2 else w*.12)), math.sin(2*math.pi*(i+.25*j)/sides)*(r*k(i)+(w*.75 if j % 2 else w*.12)), (j-N/2+.5)*w*.62)) for i in range(sides)] for j in range(N)]
    for j in range(N-1):
        for i in range(sides): a, b = ROPE if (i+j) % 2 else (mul(ROPE[0], .82), mul(ROPE[1], .85)); mb.face((G[j][i], G[j][(i+1) % sides], G[j+1][(i+1) % sides], G[j+1][i]), [b, b, a, a] if j % 2 == 0 else [a, a, b, b])
    return aim(spare(mb.obj(name="lash")), V(p), d)
def rope(p0, p1, sag=.08, r=.013, seg=9):
    """A sagging twisted rope between two points. rope((0,0,1), (.6,0,1), .1)  ~90 triangles."""
    p0, p1 = V(p0), V(p1); L = [p0.lerp(p1, i/seg)-UP*sag*4*(i/seg)*(1-i/seg) for i in range(seg+1)]; o = tube(L, r, "marble", 5); la = o.data.color_attributes["Col"].data
    for n, p in enumerate(o.data.polygons):
        for l in p.loop_indices: la[l].color = (*col(ROPE[(n//5+n % 5) % 2]), 1)
    return o
def corbel(l=.28, h=.26, w=.085, c="wood", gold=True, seed=None):
    """A carved, curled bracket that carries a deck: faces +Y, top at z=0, back at y=0. at_ang(corbel(), .42, 30, 1.05)  ~70 triangles."""
    R = rng(seed); c = tone(c, .06, .6, R); P = [(0, -h), (l*.16, -h*.98), (l*.3, -h*.72), (l*.5, -h*.5), (l*.78, -h*.42), (l*.96, -h*.34), (l, -h*.16), (l*.97, 0), (0, 0)]; mb = MB(); n = len(P); k = .16*w
    I = inset(P, .02); I[0] = (0, I[0][1]); I[-1] = (0, I[-1][1])
    for s in (1, -1):
        A = [V((s*(w/2-k), y, z)) for y, z in P]; B = [V((s*w/2, y, z)) for y, z in I]; C = [V((s*(w/2-k*1.2), y, z)) for y, z in inset(I, .016)]; o = V((s, 0, 0))
        for i in range(n-1): mb.face((A[i], A[i+1], B[i+1], B[i]), mul(c, 1.3) if i > 3 else mul(c, .9), o)
        for i in range(n-1): mb.face((B[i], B[i+1], C[i+1], C[i]), mul(c, .6), o)
        mb.face(C, mul(c, .95), o)
    for i in range(n-1): a, b = P[i], P[i+1]; m = V((0, b[1]-a[1], -(b[0]-a[0]))); mb.face([V((-w/2+k, *a)), V((w/2-k, *a)), V((w/2-k, *b)), V((-w/2+k, *b))], mul(c, .8 if i < 5 else 1.1), m if i != 7 else UP)
    out = [mb.obj()]
    if gold: out.append(place(cap_stone(w*1.12, .035, h*.36, "gold", "metal"), (0, l-.012, -h*.38)))
    return join(out, "corbel")
def cap_stone(w, d, h, c="gold", kind="metal"):
    """A small bevelled cap or plate, 14-20 triangles."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = V((v.co.x*w, (v.co.y+.5)*d, (v.co.z+.5)*h))
    return new_obj("cap", bm, lambda p, n: mix(mul(c, 1.12), "ffe08a", .3) if .3 < n.z < .95 else mul(c, 1.05) if n.z > .9 else mul(c, .74+.1*n.z), kind, min(w, d, h)*.25, 1)
# ================================================================ roofs
def tile(mb, P, u0, u1, t0, t1, c, R, th=.018, lip=.02, chip=.12):
    """One roof tile on the surface P(u, t) -> (point, outward): rounded or chipped lower edge, its own lift, light worn edge. 14 triangles."""
    g = (u1-u0)*.035; a, b = u0+g, u1-g; w = b-a; dt = t1-t0; r = R.random(); k = R.uniform(.16, .26); lo = [(a, t0+dt*.26), (a+w*k, t0+R.uniform(0, .05)*dt), (b-w*k, t0+R.uniform(0, .05)*dt), (b, t0+dt*.26)]
    if r < chip: lo[1] = (a+w*R.uniform(.35, .5), t0+dt*.05); lo[0] = (a, t0+dt*R.uniform(.38, .5))
    elif r < chip*2: lo[2] = (b-w*R.uniform(.35, .5), t0+dt*.05); lo[3] = (b, t0+dt*R.uniform(.38, .5))
    q = lip*R.uniform(.75, 1.35); sw = R.uniform(-1, 1)*lip*.3; X = lambda u, t, l: (lambda p: p[0]+p[1]*l)(P(u, t)); f = lambda u: sw*((u-a)/w-.5)*2
    L = [X(u, t, q+th+f(u)) for u, t in lo]; K = [X(u, t, q*.4+f(u)) for u, t in lo]; C, D = X(b, t1, th*.5), X(a, t1, th*.5); n = P((a+b)/2, (t0+t1)/2)[1]; dn = X((a+b)/2, t0, 0)-X((a+b)/2, t1, 0)
    hi, dk = mix(mul(c, 1.16), "sky", .10), mul(c, .5); mb.face(L+[C, D], [mul(c, 1.02), hi, hi, mul(c, 1.02), dk, dk], n)
    for i in range(3): mb.face((K[i], K[i+1], L[i+1], L[i]), mul(c, .5) if i != 1 else mix(mul(c, .8), "sky", .12), dn+n*.1)
    s = L[3]-L[0]; mb.face((K[0], L[0], D), mul(c, .5), -s); mb.face((K[3], L[3], C), mul(c, .5), s)
def ridge(pts, w=.05, c="gold", n=5, R=RND, kind="metal", end=True):
    """Worn ridge caps, piece over piece, along a line of points from the eave to the top; ends in a curled stop. ridge([p0, p1, p2], .05)  ~10 triangles a piece."""
    pts = [V(p) for p in pts]; ln = [0]
    for a, b in zip(pts, pts[1:]): ln.append(ln[-1]+(b-a).length)
    def at(s):
        for i in range(len(pts)-1):
            if s <= ln[i+1] or i == len(pts)-2: return pts[i].lerp(pts[i+1], (s-ln[i])/(ln[i+1]-ln[i]))
    mb = MB(); T = ln[-1]
    for i in range(n):
        a, b = at(T*max(0, i/n)), at(T*min(1, (i+1.12)/n)); d = (b-a).normalized(); s = d.cross(UP).normalized(); u = s.cross(d); W = w*(1-.4*i/n)*R.uniform(.92, 1.08); cc = tone(c, .09, .6, R); lf = .012
        Q = lambda p, k, l: [p-s*W*k-u*.012, p-s*W*.5*k+u*(W*.5+l), p+s*W*.5*k+u*(W*.5+l), p+s*W*k-u*.012]; A, B = Q(a, 1.1, lf), Q(b, .9, 0)
        for j, (cl, nn) in enumerate(((mul(cc, .72), -s), (mix(mul(cc, 1.1), "ffe08a", .3), u), (mul(cc, .82), s))): mb.face((A[j], A[j+1], B[j+1], B[j]), cl, nn+u*.3)
        mb.face(A, mul(cc, .62), -d)
    out = [mb.obj(kind)]
    if end: a = at(0); d = (at(T*.08)-a).normalized(); out.append(tube([a+d*w*.6, a-d*w*.5, a-d*w*1.1+UP*w*.6, a-d*w*.7+UP*w*1.15], [w*.62, w*.6, w*.42, w*.2], c, 5, kind))
    return join(out, "ridge")
def tiled_roof(R, z, h, sides=6, rows=6, w=.2, curve=1.35, top=0.0, seed=None, colors=BLUES, ridges=True, band=True, chip=.12, slip=.06, at=(0,0), rw=.042, th=.016):
    """A flared roof of single tiles, tiles keep their size so higher rows have fewer. sides=6 hexagon roof with gold ridges; sides=0 round cone. tiled_roof(.6, 1.8, .7, 6, 7, .19)  w = tile width. ~2300 triangles at 150 tiles."""
    Q = rng(seed); rad = lambda t: top+(R-top)*max(0, 1-t)**curve; mb = MB(); N = sides or 1
    def P(k):
        def f(u, t):
            r = rad(t); e = .01; r2 = rad(min(1, t+e)); r1 = rad(max(0, t-e)); sl = (r1-r2)/(h*(min(1, t+e)-max(0, t-e)))
            if sides: a, b = (V((math.cos(2*math.pi*j/sides), math.sin(2*math.pi*j/sides), 0)) for j in (k, k+1)); p = a.lerp(b, u); n = (a+b).normalized(); m = p*r; sl *= math.cos(math.pi/sides)
            else: a = 2*math.pi*u; n = V((math.cos(a), math.sin(a), 0)); m = n*r
            return m+UP*(z+h*t), (n+UP*sl).normalized()
        return f
    for i in range(rows):
        t0, t1 = i/rows, min(1, (i+1.3)/rows); r = rad(t0); length = 2*r*math.sin(math.pi/sides) if sides else 2*math.pi*r; m = max(1 if sides else 5, round(length/w))
        for k in range(N):
            f = P(k); o = Q.random()*.3 if not sides else 0; J = [0]+[(j+(.5 if i % 2 else 1))/m for j in range(m if i % 2 else m-1)]+[1] if sides else [(j+o+.5*(i % 2))/m for j in range(m+1)]
            if sides: J = [0]+[u+Q.uniform(-.1, .1)/m for u in J[1:-1]]+[1]
            else: J = [u+Q.uniform(-.1, .1)/m for u in J[:-1]]; J.append(J[0]+1)
            for a, b in zip(J, J[1:]): s = -Q.uniform(.12, .3)/rows if Q.random() < slip and i else 0; tile(mb, f, a, b, t0-(.12/rows if i else 0)+s, t1+s, tone(Q.choice(colors), .09, .4, Q), Q, th=th, chip=chip)
    S = sides or 14; out = [spare(mb.obj()), lathe([(R*.8, z-.035), (R*.985, z-.03)]+[(max(.0, rad(k/5)-.004), z+h*k/5) for k in range(5 if top == 0 else 6)]+([(0, z+h)] if top == 0 else []), color="173067", sides=S, bevel=0)]
    if band: out.append(place(hoop(R*.965, 0, .045, S, 0, d=.018), (0, 0, z-.052)))
    if ridges and sides:
        for k in range(sides): a = 2*math.pi*k/sides; out.append(ridge([V((math.cos(a)*(rad(t)+.02), math.sin(a)*(rad(t)+.02), z+h*t+.004)) for t in (0, .12, .26, .45, .7, .98)], rw, n=5, R=Q))
    o = join(out, "tiled_roof"); return place(o, (*at, 0)) if at != (0,0) else o
def gable_roof(w, l, z, h, rows=5, tw=.16, over=.075, seed=None, colors=BLUES, c_end="gold", chip=.12, slip=.06, gable="plaster", timber="wood_dark", fin=True):
    """A house roof of single tiles, ridge along X, on walls w (along Y) by l (along X) whose top is at z. Both ends closed: gable = "plaster", "planks" or None; carved boards in c_end along the slopes, small finials. gable_roof(.6, .9, .5, .4)  Shingles: colors=("thatch","c79c50","dbb46c"), c_end="wood"."""
    Q = rng(seed); mb = MB(); W = w/2+over; sl = h/(w/2); H = sl*W; top = z+.012+sl*(w/2+.045); z0 = top-H; dz = top-z-h; out = []; E = l/2+over;      # high enough to clear the stones of the wall under it
    km = "metal" if c_end in ("gold", "iron", "steel", "brass") else "vc"
    for s in (1, -1):
        n = V((0, s*H, W)).normalized(); f = lambda u, t: (V(((.5-u)*2*E*s, s*W*(1-t), z0+H*t)), n)
        for i in range(rows):
            m = max(1, round(2*E/tw)); J = [0]+[(j+(.5 if i % 2 else 1)+Q.uniform(-.1, .1))/m for j in range(m if i % 2 else m-1)]+[1]
            for a, b in zip(J, J[1:]): q = -Q.uniform(.12, .3)/rows if Q.random() < slip and i else 0; tile(mb, f, a, b, i/rows-(.1/rows if i else 0)+q, min(1, (i+1.3)/rows)+q, tone(Q.choice(colors), .09, .4, Q), Q, chip=chip)
        K = [V((-E, s*W, z0-.004)), V((E, s*W, z0-.004)), V((E, 0, top-.004)), V((-E, 0, top-.004))]; under = mul(colors[-1], .45); mb.face(K, under, n); mb.face([p-UP*.012 for p in K], mul(timber, .8), -n)
    out += [spare(mb.obj()), ridge([(-E-.02, 0, top), (E+.02, 0, top)], .05, c_end, max(3, round(2*E/.18)), Q, km, end=False)]; g = MB()
    for x in (-1, 1):
        X = x*(l/2+.012); tri = [(-w/2, z-.01), (w/2, z-.01), (w/2, z+dz-.01), (0, top-.01), (-w/2, z+dz-.01)]
        if gable == "planks":
            N = max(3, round(w/.09)); hh = lambda y: z+dz-.012+h*(1-abs(y)/(w/2))
            for j in range(N): a, b = -w/2+w*j/N, -w/2+w*(j+1)/N; cc = tone("wood", .12, .7, Q); d = Q.uniform(0, .006)*x; a_, b_ = a+.003, b-.003; P = [(a_, z), (b_, z), (b_, hh(b_))]+([(0, top-.012)] if a_ < 0 < b_ else [])+[(a_, hh(a_))]; g.face([V((X+d, y, q)) for y, q in P], [mul(cc, .8), mul(cc, .8)]+[mul(cc, 1.1)]*(len(P)-2), (x, 0, 0))
        if gable: g.face([V((X-(.006*x if gable == "planks" else 0), y, q)) for y, q in tri], "3a2417" if gable == "planks" else gable, (x, 0, 0))
        if gable == "plaster": out += [beam((X, -w/2, z+.02), (X, w/2, z+.02), .05, .03, timber, cuts=1, rings=False, seed=Q.random()), beam((X, 0, z), (X, 0, top-.02), .045, .03, timber, (x, 0, 0), 1, False, Q.random())]
        for s in (-1, 1): p, q = V((x*(E+.012), s*(W+.015), z0-.008)), V((x*(E+.012), 0, top+.016)); out.append(beam(p, q, .034, .062, c_end, cuts=0, rings=False, seed=Q.random()) if km == "vc" else along(cbox((.034, .062, (q-p).length), color=c_end, ch=.011, kind="metal"), p, q-p))
        if fin: out.append(place(finial(0, .55, c_end) if km == "metal" else cone(.03, .12, sides=4, color=c_end, bevel=0), (x*(E+.012), 0, top+.03)))
    return join(out+[g.obj()], "gable_roof")
def finial(z=0, s=1.0, color="gold"):
    """A turned golden finial. finial(2.5)"""
    return lathe([(.045*s, z-.04*s), (.022*s, z+.03*s), (.05*s, z+.085*s), (.016*s, z+.14*s), (0, z+.3*s)], color=color, sides=6, bevel=0, kind="metal")
# ================================================================ metal
def hoop(R, z, h=.045, sides=14, rivets=14, c="gold", d=.02, spin=0.0, seed=None, kind="metal"):
    """A hammered band round something of radius R: every facet a little different, a bright worn upper edge, rivets. hoop(.42, .9, .05, 14)  ~110 triangles."""
    Q = rng(seed); mb = MB(); A = [2*math.pi*(i+spin)/sides for i in range(sides)]; J = [R+d+Q.uniform(-.0035, .0035) for _ in A]; P = lambda i, r, zz: V((math.cos(A[i % sides])*r, math.sin(A[i % sides])*r, zz)); q = min(.012, h*.25)
    for i in range(sides):
        j = (i+1) % sides; m = P(i, 1, 0)+P(j, 1, 0); cc = tone(c, .1, .5, Q); a, b = J[i], J[j]; mb.face((P(i, a, z), P(j, b, z), P(j, b, z+h-q), P(i, a, z+h-q)), [mul(cc, .78), mul(cc, .78), cc, cc], m)
        mb.face((P(i, a, z+h-q), P(j, b, z+h-q), P(j, b-q, z+h), P(i, a-q, z+h)), mix(mul(cc, 1.15), "ffe9ae", .45) if c != "iron" else mul(cc, 1.7), m+UP); mb.face((P(i, a-q, z+h), P(j, b-q, z+h), P(j, R-.03, z+h), P(i, R-.03, z+h)), mul(cc, .95), UP)
    for i in range(rivets): a = 2*math.pi*(i+.5+spin)/rivets; n = V((math.cos(a), math.sin(a), 0)); nail(mb, n*((R+d)*math.cos(math.pi/sides)/math.cos(((a-2*math.pi*spin/sides) % (2*math.pi/sides))-math.pi/sides)-.001)+UP*(z+h*.45), n, h*.24, mul(c, 1.15))
    return mb.obj(kind, "hoop")
def star(R=.1, r=.035, depth=.02, n=4, color="gold", color2=None, kind="metal", R2=None):
    """A faceted star in the XZ plane, centred, ridge toward +Y and -Y. star(.12, .04, .03)  R2 = length of every second point."""
    mb = MB(); N = n*2; P = []
    for i in range(N): a = math.pi/2+2*math.pi*i/N; q = r if i % 2 else (R if (i//2) % 2 == 0 or R2 is None else R2); P.append(V((q*math.cos(a), 0, q*math.sin(a))))
    for y in (depth, -depth):
        for i in range(N): mb.face((P[i], P[(i+1) % N], (0, y, 0)), mul(color, .85) if i % 2 else (color2 or mix(color, "snow", .28)), (0, y, 0))
    return mb.obj(kind, "star")
def crest(w=.6, h=.05, spike=.1, n=3, c="gold", d=.022):
    """A crown strip for an eave or parapet, one straight side w long: a band with n leaf points, the middle one taller; faces +Y, base at z=0. at_ang(crest(.6), .53, 30, 1.9)  ~60 triangles."""
    mb = MB(); P = [(-w/2, h)]
    for i in range(n): x = -w/2+w*(i+.5)/n; q = w/n; t = h+spike*(1.35 if i == n//2 and n % 2 else 1); P += [(x-q*.42, h), (x-q*.26, h+.3*spike), (x-q*.12, h+.42*spike), (x, t), (x+q*.12, h+.42*spike), (x+q*.26, h+.3*spike), (x+q*.42, h)]
    P.append((w/2, h)); L = [V((0, z*.16, 0)) for x, z in P]
    for y, o, k in ((d/2, 1, 1), (-d/2, -1, .75)):
        for (x0, z0), (x1, z1) in zip(P, P[1:]):
            if x1 > x0: mb.face((V((x0, y+z0*.2, z0)), V((x1, y+z1*.2, z1)), V((x1, y, 0)), V((x0, y, 0))), [mul(c, k*(.8+3*z0)), mul(c, k*(.8+3*z1)), mul(c, .72*k), mul(c, .72*k)], (0, o, 0))
    for (x0, z0), (x1, z1) in zip(P, P[1:]): mb.face((V((x0, d/2+z0*.2, z0)), V((x1, d/2+z1*.2, z1)), V((x1, -d/2+z1*.2, z1)), V((x0, -d/2+z0*.2, z0))), mix(mul(c, 1.12), "ffe08a", .4), V((-(z1-z0), 0, abs(x1-x0)+.001)))
    return mb.obj("metal", "crest")
def lantern(s=1.0, glow="window", frame="iron"):
    """A hanging lantern (frame="gold" only on level 2 or the castle): its ring is at the origin, it hangs down .24*s. pivot(o, hook) and swing it in the idle clip. ~95 triangles."""
    k = lambda P, c: lathe([(r*s, z*s) for r, z in P], color=c, sides=6, bevel=0, kind="metal"); out = [k([(.012, -.055), (.008, 0)], "iron"), k([(.066, -.095), (.05, -.085), (.014, -.045), (0, -.04)], frame), k([(.05, -.235), (.06, -.225), (.06, -.21), (.045, -.205)], frame), k([(0, -.262), (.022, -.235)], mul(frame, .8))]
    out.append(lathe([(.034*s, -.207*s), (.044*s, -.15*s), (.034*s, -.093*s)], color="gold", sides=6, bevel=0, kind="glow_"+glow)); mb = MB()
    for i in range(6): a = math.pi/3*i; o = V((math.cos(a), math.sin(a), 0)); t = V((-o.y, o.x, 0))*.006*s; p, q = o*.053*s-UP*.21*s, o*.056*s-UP*.092*s; mb.face((p-t, p+t, q+t, q-t), mul(frame, .85), o)
    return join(out+[mb.obj("metal")], "Lantern")
# ================================================================ cloth
def cloth(w=.26, h=.6, c="royal", trim="gold", point=.09, fold=.016, emblem=True, rod=True, seed=None, back=False):
    """A heavy hanging banner facing +Y, top centre at the origin: folds that deepen downward, hem with stitches, embroidered star, rod. at_ang(cloth(.26, .6), .67, 270, 1.1)  ~210 triangles."""
    Q = rng(seed); mb = MB(); X = [-1, -.84, -.5, -.17, .17, .5, .84, 1]; Z = [0, .16, .34, .54, .74, .9, 1]; sg = Q.choice((1, -1)); Y = [.2, -.35, 1, -.9, .8, -1, .35, -.2]; K = [Q.uniform(.75, 1.2)*sg for _ in X]; hem = lambda i, j: i in (0, 6) or j == 5; lean = Q.uniform(-.03, .03)
    p = lambda i, j: V((X[i]*w/2*(1+.05*Z[j])+lean*Z[j]*w, .014+fold*(.25+1.15*Z[j])*Y[i]*K[i]+fold*1.3+.02*math.sin(math.pi*Z[j]), -Z[j]*(h+point*(1-abs(X[i])))))
    sh = lambda i, j, cc: mul(cc, (1+.2*Y[i]*K[i]*(.3+Z[j]))*(1.05-.12*Z[j]))
    for j in range(6):
        for i in range(7): cc = trim if hem(i, j) else c; mb.face((p(i, j), p(i+1, j), p(i+1, j+1), p(i, j+1)), [sh(i, j, cc), sh(i+1, j, cc), sh(i+1, j+1, cc), sh(i, j+1, cc)], (0, 1, 0))
    if back:
        for j in range(6):
            for i in range(7): o = V((0, .004, 0)); mb.face((p(i, j)-o, p(i+1, j)-o, p(i+1, j+1)-o, p(i, j+1)-o), mul(c, .7), (0, -1, 0))
    for i in (1, 6):
        for j in range(5):
            a, b = p(i, j), p(i, j+1)
            for f in (.2, .65): q, r = a.lerp(b, f), a.lerp(b, f+.25); e = V((w*.016, 0, 0)); y = V((0, .005, 0)); mb.face((q-e+y, q+e+y, r+e+y, r-e+y), mix(trim, "snow", .6), (0, 1, 0))
    out = [spare(mb.obj())]
    if emblem: o = star(w*.27, w*.09, .012, R2=w*.2); out.append(place(o, (0, fold*2.6+.026, -h*.45)))
    if rod: out += [aim(lathe([(.0, -w/2-.06), (.02, -w/2-.045), (.013, -w/2-.025), (.013, w/2+.025), (.02, w/2+.045), (0, w/2+.06)], color="gold", sides=6, bevel=0, kind="metal"), (0, .018, .004), (1, 0, 0))]
    return join(out, "cloth")
def pennant(at, l=.42, h=.13, n=3, par=None, name="Pennant", T=2.4, c="royal", trim="gold", ang=0, amp=1.0, ph=0.0):
    """A waving flag of n hinged pieces; returns (first piece, keys for clip("idle", T, keys, loop=True)). o, keys = pennant((0,0,2.9), par=base)"""
    at = V(at); prev = par; keys = {}; first = None; L = l/n; H = [h*(1-.30*j/n) for j in range(n)]+[0]; d = V((math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0)); s = V((-d.y, d.x, 0))
    for j in range(n):
        mb = MB(); a, b = H[j]/2, H[j+1]/2
        for sg in (1, -1):
            y = s*.004*sg; q = lambda x, z: at+d*(L*(j+x))+UP*z+y
            if j < n-1: mb.face((q(-.03, -a*.6), q(1.03, -b*.6), q(1.03, b*.6), q(-.03, a*.6)), [c, mul(c, 1.12), mul(c, 1.12), c], s*sg); [mb.face((q(-.03, k*a*.6), q(1.03, k*b*.6), q(1.03, k*b), q(-.03, k*a)), trim, s*sg) for k in (1, -1)]
            else: mb.face((q(-.03, -a*.6), q(.55, 0), q(-.03, a*.6)), c, s*sg); [mb.face((q(-.03, k*a*.6), q(.55, 0), q(1.1, k*a*1.1), q(-.03, k*a)), trim, s*sg) for k in (1, -1)]
        o = spare(mb.obj(name=name+(str(j+1) if j else ""))); pivot(o, at+d*L*j)
        if prev: parent(o, prev)
        A = (13, 22, 28, 30)[j]*amp; keys[o] = {"rot": [(T*k/8, (0, (2.5 if j == 0 else 0)*math.sin(2*math.pi*k/8+ph), A*math.sin(2*math.pi*k/8+ph-1.2*j))) for k in range(9)]}; first = first or o; prev = o
    return first, keys
# ================================================================ openings
def arch(w, h, n=2):
    """Pointed elven arch outline [(x, z)], counter-clockwise from the lower left, base at z=0."""
    s = h-w*.75; L = [(w/2*(1-(k/n)**1.7), s+(h-s)*(k/n)) for k in range(n)]; return [(-w/2, 0), (w/2, 0)]+L+[(0, h)]+[(-x, z) for x, z in L[::-1]]
def surround(mb, w, h, t=.045, d=.05, c="marble", R=RND, n=3):
    """Stones round a pointed opening, a bigger key stone on top."""
    A, B = arch(w, h, n), arch(w+2*t, h+t*1.5, n); A, B = A[1:]+A[:1], B[1:]+B[:1]
    for i in range(len(A)-1):
        k = 1 if i == n or i == n-1 else 0
        poly = [A[i], B[i], B[i+1], A[i+1]]; m = [(p[0]*.97+sum(q[0] for q in poly)/4*.03, p[1]*.97+sum(q[1] for q in poly)/4*.03) for p in poly]
        stone(mb, lambda x, z, q: V((x, q, z)) if 0 else V((-x, q, z)), [(-x, z) for x, z in m][::-1], d*(1.0+.15*(i % 2)), mix(stone_color(c, R), "snow", .15), .009, R, False, .1, -.03)
def window(w=.1, h=.24, frame="marble", bars=True, sill=True, seed=None, glow="window", t=.03):
    """A lit pointed window with stone surround, lead bars and a sill; faces +Y, sill at z=0, back sunk .03. against(window(), sk.at(210, .5))  ~190 triangles; frame="gold" is lighter, ~70."""
    R = rng(seed); g, m, mt = MB(), MB(), MB(); P = arch(w, h, 2); g.face([V((x, .012, z)) for x, z in P], "gold", (0, 1, 0))
    if frame == "gold":
        q = arch(w+2*t*.7, h+t*1.4, 2)
        for i in range(len(P)): j = (i+1) % len(P); a, b, e, f = V((P[i][0], .03, P[i][1])), V((P[j][0], .03, P[j][1])), V((q[j][0], .026, q[j][1]-t*.5)), V((q[i][0], .026, q[i][1]-t*.5)); mt.face((a, b, e, f), mul("gold", 1.12 if a.z+b.z > h else .95), (0, 1, 0)); o = (e+f)/2-V((0, .03, h/2)); mt.face((f, e, e-V((0, .06, 0)), f-V((0, .06, 0))), "gold_dark", o)
    else: surround(m, w, h, t, .035, frame, R, 2)
    if bars:
        e = w*.05
        for a, b in (((-w/2, h*.18), (w/2, h*.5)), ((w/2, h*.18), (-w/2, h*.5)), ((-w/2, h*.5), (w*.18, h*.78)), ((w/2, h*.5), (-w*.18, h*.78))): a, b = V((a[0], .017, a[1])), V((b[0], .017, b[1])); s = (b-a).cross(V((0, 1, 0))).normalized()*e; mt.face((a-s, b-s, b+s, a+s), "5b4a30", (0, 1, 0))
    if sill: stone(m, lambda x, y, q: V((x-w/2-t*1.4, y-.03, -.045+q)), [(0, 0), (w+t*2.8, 0), (w+t*2.8, .085), (0, .085)], .045, mix(stone_color("marble", R), "snow", .2), .01, R, False, .05, -.0)
    return join([o for o in (g.obj("glow_"+glow), m.obj(), mt.obj("metal")) if o], "window")
def door(w=.24, h=.38, c="wood", seed=None, step=True, c_stone="marble", fan=False, ring="iron"):
    """A heavy door: carved planks in a stone arch, iron straps with nails, a ring, a worn step; faces +Y. fan=True: the arch above the planks is a lit fanlight (take h about .44), so the door glows at night. at_ang(door(.23, .44, fan=True), .5, 270, .18)  ~420 triangles."""
    R = rng(seed); m, w_, mt = MB(), MB(), MB(); surround(m, w, h, .055, .07, c_stone, R, 3); n = 4; A = arch(w, h, 3); hh = h-w*.75 if fan else h; top = lambda x: hh if fan else h-(w*.75)*(abs(x)/(w/2))**.6*.98; out = []
    for i in range(n):
        x0, x1 = -w/2+w*i/n+.003, -w/2+w*(i+1)/n-.003; cc = tone(c, .12, .7, R); y = .022+R.uniform(0, .006); Q = [V((x0, y, 0)), V((x1, y, 0)), V((x1, y, top(x1))), V((x0, y, top(x0)))]
        w_.face(Q, [mul(cc, .75), mul(cc, .75), mul(cc, 1.1), mul(cc, 1.1)], (0, 1, 0)); e = V((0, .02, 0)); w_.face((Q[1], Q[1]-e, Q[2]-e, Q[2]), mul(cc, .45), (1, 0, 0)); w_.face((Q[0], Q[0]-e, Q[3]-e, Q[3]), mul(cc, 1.3), (-1, 0, 0)); grain(w_, lambda a, b, k=(x0+x1)/2, y=y: V((k-b, y+.003, a)), hh*(.9 if fan else .55), w/n*.8, 1, cc, R)
    w_.face([V((x, .004, z)) for x, z in A], "2e1d14", (0, 1, 0))
    if fan:
        gl = MB(); gl.face([V((x, .014, max(z, hh))) for x, z in A if z > 0 or 1], "gold", (0, 1, 0)); out.append(gl.obj("glow_window")); w_.face([V((-w/2, .032, hh-.018)), V((w/2, .032, hh-.018)), V((w/2, .032, hh+.012)), V((-w/2, .032, hh+.012))], mul(c, .8), (0, 1, 0)); w_.face([V((-w/2, .032, hh+.012)), V((w/2, .032, hh+.012)), V((w/2, .012, hh+.016)), V((-w/2, .012, hh+.016))], mul(c, 1.3), UP)
        for x in (-.62, 0, .62): q = V((x*w/2, .02, hh+w*(.72 if x == 0 else .36))); p = V((0, .02, hh)); e = (q-p).cross(V((0, 1, 0))).normalized()*.006; w_.face((p-e, p+e, q+e, q-e), "5b4a30", (0, 1, 0))
    for z in (hh*.2, hh*(.66 if fan else .56)):
        a = [V((-w*.44, .036, z-.014)), V((w*.36, .036, z-.010)), V((w*.44, .036, z)), V((w*.36, .036, z+.012)), V((-w*.44, .036, z+.016))]; mt.face(a, [mul("iron", 1.0)]*3+[mul("iron", 1.5)]*2, (0, 1, 0)); mt.face([a[0], a[1], a[1]-V((0, .012, .004)), a[0]-V((0, .012, .004))], "iron_dark", -UP)
        for x in (-.36, -.1, .16): nail(mt, V((w*x, .036, z+.001)), (0, 1, 0), .010, mul("iron", 1.6))
    out += [m.obj(), w_.obj(), mt.obj("metal"), place(torus(.022, .006, color=ring, rot=(90, 0, 0), seg=8, sides=4), (w*.27, .042, hh*.42))]
    if step: s = MB(); stone(s, lambda x, y, q: V((x-w*.75, y, -.03+q)), chipped(w*1.5, .15, .7, R, 0), .05, stone_color("stone", R), .016, R, False, .08, -.02); out.append(s.obj())
    return join(out, "door")
# ================================================================ finishing: contact shade, clips, pictures, export
def shade_scene(keep=.72, **k):
    """kit.shade_all, but faces marked with spare() keep most of their own colour."""
    old = {}
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and "spare" in o.data.attributes:
            la = o.data.color_attributes["Col"].data; at = o.data.attributes["spare"].data; old[o] = [(l, la[l].color[:3]) for p in o.data.polygons if at[p.index].value for l in p.loop_indices]
    shade_all(**k)
    for o, L in old.items():
        la = o.data.color_attributes["Col"].data
        for l, c in L: n = la[l].color; la[l].color = (*[n[i]+(c[i]-n[i])*keep for i in range(3)], 1)
        o.data.attributes.remove(o.data.attributes["spare"])
def frame(yaw, pitch, fill=.9, only=None):
    """Target and distance so the whole scene fills `fill` of a square picture."""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    P = np.array([(o.matrix_world @ v.co)[:] for o in bpy.context.scene.objects if o.type == "MESH" and not o.hide_render for v in o.data.vertices]); y, p = math.radians(yaw), math.radians(pitch)
    b = np.array((math.sin(y)*math.cos(p), -math.cos(y)*math.cos(p), math.sin(p))); r = np.array((math.cos(y), math.sin(y), 0)); u = np.cross(b, r); T = P.mean(0); D = 5.0
    for _ in range(12):
        q = P-T; dep = D-q@b; x, z = (q@r)/dep/.3, (q@u)/dep/.3; T = T+(r*(x.max()+x.min())/2+u*(z.max()+z.min())/2)*.3*D; D *= max(x.max()-x.min(), z.max()-z.min())/2/fill
    return tuple(T), D
_pose = pose
def pose(name=None, t=0.0):
    """kit.pose(None) puts turning and scale back but not position; a slid part would be exported where the last picture left it."""
    _pose(name, t)
    if name is None:
        for o in bpy.context.scene.objects:
            if "rest" in o: o.location = o["rest"]
        bpy.context.view_layer.update()
_clip = clip
def clip(name, length, keys, loop=False):
    """Keys land on whole frames: the exporter samples 30 a second, so a peak between two frames would be lost."""
    out = {}
    for o, ch in keys.items():
        out[o] = {}; o["rest"] = list(o.location)
        for k, seq in ch.items():
            last = -1; q = []
            for t, v in seq: f = max(last+1, round(t*FPS)); last = f; q.append((f/FPS, v))
            out[o][k] = q
    _clip(name, length, out, loop)
def look(name, views, res=(480,480), lv1=False):
    """views: (suffix, yaw, pitch, clip, t). yaw 0 = the side the game camera sees, 180 = the front."""
    for suf, yaw, pitch, cl, t in views:
        pose(cl, t) if cl else pose(None); T, D = frame(yaw, pitch, .86); shot(name+suf, T, D, yaw, pitch, res)
    pose(None)
def pic(name, yaw=205, pitch=25, fill=.94):
    T, D = frame(yaw, pitch, fill); icon("icon_"+name, T, D, yaw, pitch)
def hide(names, on=True):
    for o in bpy.context.scene.objects:
        q = o
        while q:
            if q.name in names: o.hide_render = on
            q = q.parent
def finish(name, views, yaw=205, pitch=28, reach=.9, ao=.5, turn=0):
    """Shade, pictures (skip with --noshots, two only with --quick), icon and export in one call. finish("archer", [("", 25, 40, None, 0), ("_f", 25, 40, "fire", .06)])"""
    shade_scene(reach=reach, ao=ao); hd = bpy.data.objects.get("Head")          # turn: degrees the Head is turned in the pictures and the icon only
    if hd and turn: hd.rotation_euler.z = math.radians(turn)
    if "--noshots" not in sys.argv:
        if "--quick" in sys.argv: views = views[:2]
        look(name, views); hide(["Lv2"]); look(name, [("_lv1", views[0][1], views[0][2], None, 0)]); pic(name, yaw, pitch); hide(["Lv2"], False)
    if hd and turn: hd.rotation_euler.z = 0
    export("towers", name)
if __name__ == "__main__":        # craft.png: the table of samples. craft_walls.png: every wall, the house roof, moss and fern close up. --walls draws only that one
    M = dict(c="f7f2e8", low="marble_shade")
    if "--walls" not in sys.argv:
        reset(); at = lambda o, x, y, z=0, a=0: place(o, (x, y, z), (0, 0, a))
        w = round_wall(.5, .42, .17, .95, 5, 9, 1, .02, holes=[(255, 285, .6)], **M); b = [w, plinth()]; sk = Skin(b); b += [crack(sk, sk.at(302, .85), l=.3, seed=1), moss(sk, sk.at(245, .34), .16, .07, 2), ivy(sk, [(345, .2), (347, .45), (338, .74), (318, .84)], 34, seed=2), at_ang(door(.23, .44, seed=3, fan=True), .505, 270, .18), against(window(.12, .26), sk.at(210, .4)), against(window(.12, .26), sk.at(330, .4)), hoop(.42, .92, c="iron"), fern((.56, -.22, .18), .13, seed=1), ring_stones(.41, .95, .06, 13, .05, seed=2)]
        for o in b: at(o, -2.6, .4)
        at(poly_wall(.62, .56, 0, .8, 4, 3, seed=4, **M), -1.05, .4); at(ring_stones(.5, .8, .07, 12, .06, seed=1, sides=6), -1.05, .4)
        at(tiled_roof(.62, .1, .75, 6, 7, .17, seed=1), .45, .4); at(tiled_roof(.55, .1, .8, 0, 7, .17, seed=2), 1.85, .4); at(rect_wall(.6, .7, 0, .4, 3, .2, 5, **M), 3.2, .4, 0, 60); at(gable_roof(.6, .7, .4, .42, seed=3), 3.2, .4, 0, 60)
        for i in range(5): at(plank(.7, .12, seed=i), -2.7, -.75-.14*i)
        for o in (beam((0, 0, 0), (0, 0, .7), .09, seed=1), strap((0, 0, .25), UP, .09), lash((0, 0, .5), UP, .05, square=True)): at(o, -2.05, -1.1)
        beam((-1.85, -1.4, .05), (-1.25, -1.4, .05), .09, seed=3); rope((-1.85, -1.1, .3), (-1.25, -1.1, .3), .1); at(cloth(seed=1), -.95, -1.1, .65, 180); at(door(seed=1), -.4, -1.1, 0, 180); at(window(seed=2), 0, -1.1, .1, 180); at(lantern(1.4), .4, -1.1, .5); at(corbel(), .7, -1.1, .4, 130); at(merlon(seed=1), 1.2, -1.1); at(hewn(.22, .22, .25, seed=1), 1.55, -1.1); at(crest(), 2.05, -1.1, 0, 180)
        at(tuft((0, 0, 0), .2, seed=1), 2.6, -1.1); at(fern((0, 0, 0), .2, seed=2), 2.95, -1.1); at(flowers((0, 0, 0), 4), 3.3, -1.1); at(pebble((0, 0, 0), .08, seed=2), 3.6, -1.1); at(star(), 3.6, -.8, .15, 180); pennant((-.6, -1.6, .2), ang=0)
        shade_scene(); shot("craft", (.45, -.3, .2), 13.2, 0, 42, (1800, 760), ground=False)
    reset(); at = lambda o, x, y, z=0, a=0: place(o, (x, y, z), (0, 0, a))
    for i, n in enumerate((8, 10, 14)): at(round_wall(.5, .42, 0, .8, 5, n, i+1, .02, **M), -2.9+1.2*i, .7)
    at(poly_wall(.55, .48, 0, .8, 4, 3, seed=4, **M), .75, .7, 0, 25); at(plinth(), 2.35, .6)
    for x, a, gb, c_ in ((-2.7, 65, "plaster", "gold"), (-1.3, 115, "planks", "wood")): at(rect_wall(.6, .7, 0, .4, 3, .2, 5, **M), x, -.9, 0, a); at(gable_roof(.6, .7, .4, .42, seed=3, gable=gb, c_end=c_), x, -.9, 0, a)
    w = flat_wall((-.75, 0), (.75, 0), 0, .8, 3, 3, 6, depth=.07, bevel=.035, gap=.014, **M); sk = Skin([w]); T = [w, moss(sk, (V((-.25, 0, .5)), V((0, -1, 0))), .7, .24, 2, t=.03), ivy(sk, [(272, 0), (279, .4), (276, .75)], 26, .12, .10, 3)]
    for o in T: at(o, .55, -.75)
    at(fern((0, 0, 0), .5, 7, .3, seed=2), 2.3, -1.0); shade_scene(); shot("craft_walls", (.1, -.1, .2), 11.5, 0, 36, (1800, 860), ground=False); print("OK craft")
