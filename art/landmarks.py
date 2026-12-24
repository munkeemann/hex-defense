"""The landmarks of the valley: python art/build.py landmarks.py [--only=king_a,mount_*]   -> game/assets/landmarks/<name>.glb (placed by game/scripts/scenery.gd)
king_a, king_b        colossal weathered stone kings, 15 units tall, on the ground (z=0), front +Y; b mirrors a. Colours: vertex colour = stone tone with baked shade.
mount_a..d            one mountain with a blunt round top, radius 1, peak at z 1, drawn by mount.gdshader. Vertex colour: R height, G 1 on ridges .. 0 in gullies, B shade.
bridge_a..c           one cell of the natural bridge: one broad slab, top at z 0, short pillars below; bridge_end_a..b grows out of the pillar at the +Y edge
icefall               a frozen fall one hexagon wide, lip at z 0, hangs down 1 unit (stretched to its real height), comes out at the +Y side
lantern               wayside lantern; puff = a lump of foam"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
LAND = {}
def piece(name, **kw):
    def deco(f): LAND[name] = (f, kw); return f
    return deco
def rad(a): return math.radians(a)
def fbm(p, n=4): return sum(noise.noise(p*(2**i))/(2**i) for i in range(n))
APO = .8660254
# ------------------------------------------------------------------ the kings
def loft(rings, color="stone", name="loft", cap=True):
    """rings of points with the same count, bottom to top -> closed skin"""
    bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rings]; n = len(R[0])
    for a, b in zip(R, R[1:]):
        for i in range(n): j = (i+1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap: bm.faces.new(R[0][::-1]); bm.faces.new(R[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return new_obj(name, bm, color)
def oval(cx, cy, rx, ry, z, n=24, f=None): return [Vector((cx+rx*math.cos(2*math.pi*i/n)*(f(2*math.pi*i/n, z) if f else 1), cy+ry*math.sin(2*math.pi*i/n)*(f(2*math.pi*i/n, z) if f else 1), z)) for i in range(n)]
def king(long_beard=False):
    P = []; add = lambda o: (P.append(o), o)[1]; ST = "9a948f"
    # the block it was hewn from
    add(lathe([(3.0, -.6), (2.95, .45), (2.84, .62), (2.72, .62), (2.66, 1.42), (2.52, 1.58)], color=ST, sides=6, bevel=.10))
    # legs in plate, set a little apart
    for s in (-1, 1):
        x = s*.72
        add(loft([oval(x, .75, .52, .85, 1.55, 14), oval(x, .72, .50, .80, 1.95, 14), oval(x, .42, .42, .50, 2.3, 14)], ST))                                     # sabaton
        for k in range(3): add(box((.98-.06*k, .20, .20), (x, 1.36-.30*k, 1.72+.17*k), ST, (-22, 0, 0), .05))
        add(lathe([(.56, 2.1), (.70, 3.2), (.62, 4.0), (.48, 4.4), (.62, 4.9), (.56, 5.3), (.74, 6.6), (.78, 7.6)], (x, .12, 0), ST, 14, bevel=0))
        add(ball(.46, (x, .55, 4.75), ST, (1, .75, 1.05))); add(prism([(-.30, 0), (.30, 0), (.0, .62)], .22, (x, .78, 4.85), ST, bevel=.05))                                        # knee
        add(prism([(-.14, 0), (.14, 0), (.09, 1.75), (-.09, 1.75)], .2, (x, .60, 2.45), ST, (-4, 0, 0), .06))                                                           # shin ridge
    # coat of plates: skirt, belt, breast
    add(loft([oval(0, .0, 1.62, 1.12, 4.1, 28, lambda a, z: 1+.09*math.cos(7*a)), oval(0, .0, 1.46, 1.04, 5.3, 28, lambda a, z: 1+.07*math.cos(7*a)), oval(0, 0, 1.36, .98, 6.3, 28, lambda a, z: 1+.05*math.cos(7*a)), oval(0, 0, 1.18, .90, 7.6, 28)], ST))
    for s in (-1, 1):
        for k in range(3): add(box((.92-.05*k, .16, .72), (s*(.82+.03*k), .86+.05*(2-k), 6.85-.55*k), ST, (8, 0, s*-14), .06, 1.0))                                                           # tassets
    add(prism([(-.36, 0), (.36, 0), (.42, 3.4), (-.42, 3.4)], .22, (0, 1.05, 4.0), ST, (3, 0, 0), .07)); add(prism([(-.36, 0), (0, -.5), (.36, 0)], .22, (0, 1.05, 4.02), ST, (3, 0, 0), .06))        # hanging cloth in front
    add(place(lathe([(1.26, 0), (1.34, .08), (1.34, .46), (1.26, .54)], color=ST, sides=24, bevel=.03), (0, 0, 7.35), (0, 0, 0), (1, .80, 1)))
    add(loft([oval(0, 0, 1.18, .88, 7.7, 28), oval(0, .06, 1.42, 1.06, 8.7, 28), oval(0, .10, 1.66, 1.20, 9.8, 28), oval(0, .04, 1.62, 1.10, 10.6, 28), oval(0, 0, 1.10, .85, 11.3, 28), oval(0, 0, .66, .62, 11.7, 28)], ST))
    for k in range(3): add(place(prism([(-1.0+.18*k, 0), (0, -.42), (1.0-.18*k, 0), (1.05-.18*k, .24), (0, -.14), (-1.05+.18*k, .24)], .22, (0, 0, 0), ST, (0, 0, 0), .04), (0, 1.14-.06*k, 9.9-.62*k), (6, 0, 0)))                                       # plates on the breast
    # shoulders: three broad overlapping domes each
    for s in (-1, 1):
        for k, (r, z, x) in enumerate(((1.02, 9.75, 2.02), (1.10, 10.2, 1.92), (1.12, 10.65, 1.72))):
            add(place(lathe([(r, -.12), (r*1.03, 0), (r*.96, .22), (r*.70, .55), (r*.30, .74), (0, .78)], color=ST, sides=16, bevel=.03), (s*x, .02, z), (0, s*(34-8*k), 0), (1, 1.08, 1)))
        add(cone(.30, .75, (s*2.10, .02, 11.15), ST, 8, rot=(0, s*24, 0)))
        # arms: down, then forward to the sword
        add(tube([(s*1.98, .05, 10.3), (s*2.20, .02, 9.2), (s*2.12, .10, 8.25)], [.56, .56, .46], ST, 12)); add(ball(.54, (s*2.14, .02, 8.15), ST, (1, 1, .9)))
        add(tube([(s*2.12, .08, 8.15), (s*1.40, .92, 8.02), (s*.52, 1.62, 8.12)], [.48, .50, .32], ST, 12)); add(tube([(s*1.62, .68, 8.06), (s*1.32, 1.0, 8.02)], [.60, .56], ST, 12))
    # hands one over the other on the pommel, the sword before him
    add(box((.98, .62, .42), (0, 1.86, 7.86), ST, (6, 0, 6), .14)); add(box((.90, .56, .36), (.04, 1.90, 8.18), ST, (4, 0, -10), .13)); add(ball(.34, (0, 1.9, 8.72), ST))
    for k in range(4): add(box((.17, .16, .40), (-.33+.22*k, 2.17, 7.86), ST, (6, 0, 4), .05))
    add(cyl(.17, 1.0, (0, 1.88, 7.0), ST, sides=10)); add(place(prism([(-1.28, .0), (-1.0, .30), (0, .20), (1.0, .30), (1.28, .0), (1.0, -.10), (0, -.16), (-1.0, -.10)], .42, color=ST, bevel=.06), (0, 1.88, 6.75)))
    add(loft([[Vector((x*w, 1.88+y*t, z)) for x, y in ((1, 0), (.35, 1), (-.35, 1), (-1, 0), (-.35, -1), (.35, -1))] for w, t, z in ((.06, .05, 1.45), (.40, .13, 2.1), (.46, .15, 4.0), (.50, .16, 6.8))], ST))
    # cloak: hangs from the shoulders to the ground in deep folds, open in front
    n = 46; rings = []
    for k in range(15):
        t = k/14; z = 11.25-9.72*t; g = t**1.5; w = 1.62+.42*min(1, t*4)+.55*g; d = .95+.35*min(1, t*4)+.85*g; deep = .02+.15*min(1, t*1.6); out = []; inn = []
        for i in range(n):
            a = rad(14-208*i/(n-1)); f = 1+deep*(math.cos(a*11+.6*math.sin(t*4)+1.0)*.62+.38*math.cos(a*23+2*t))*(.35+.65*t); out.append(Vector((math.cos(a)*w*f, math.sin(a)*d*f-.12-.25*g, z-(.10*math.cos(a*11) if k == 14 else 0)))); inn.append(Vector((math.cos(a)*(w-.42)*.94, math.sin(a)*(d-.42)*.94-.12-.25*g, z)))
        rings.append(out+inn[::-1])
    add(loft(rings, ST, "cloak"))
    for i in range(11): a = rad(-6-168*i/10); add(ball(.40, (math.cos(a)*1.30, math.sin(a)*1.02-.05, 11.32), ST, (1, 1, .74), 2, .22, i))                                       # fur on the shoulders
    for s in (-1, 1): add(ball(.36, (s*1.02, .86, 11.12), ST)); add(tube([(s*1.0, .95, 11.1), (s*.5, 1.18, 10.86), (0, 1.24, 10.78)], .10, ST, 8))
    # head: broad brow, straight nose, a big beard in locks
    add(cyl(.55, .8, (0, -.02, 11.4), ST, sides=14)); add(ball(.86, (0, .04, 12.72), ST, (.92, 1.0, 1.16), 3))
    add(box((1.30, .42, .26), (0, .70, 12.92), ST, (-10, 0, 0), .09)); add(prism([(-.16, 0), (.16, 0), (.09, .62), (-.09, .62)], .34, (0, .90, 12.38), ST, (8, 0, 0), .06))
    for s in (-1, 1):
        add(ball(.20, (s*.33, .70, 12.70), ST, (1.1, .5, .6))); add(ball(.30, (s*.46, .60, 12.42), ST, (1, .7, .8)))
        add(tube([(s*.05, .98, 12.30), (s*.34, .96, 12.18), (s*.62, .72, 11.90), (s*.70, .60, 11.62)], [.15, .19, .14, .03], ST, 8))                                          # moustache
        for k in range(4): a = rad(8-34*k); add(tube([(s*.78*math.cos(a), .78*math.sin(a)-.05, 13.1), (s*.98*math.cos(a), .98*math.sin(a)-.10, 12.3), (s*1.02*math.cos(a), 1.0*math.sin(a)-.12, 11.5)], [.26, .30, .12], ST, 8))        # hair
    L = 1.45 if long_beard else 1.0
    for i, (x, l, r) in enumerate(((-.62, .85, .24), (-.42, 1.25, .27), (-.20, 1.62, .29), (.02, 1.80, .30), (.22, 1.55, .29), (.44, 1.20, .27), (.63, .80, .24))):
        l *= L; add(tube([(x, .58, 12.25), (x*1.05, .92, 11.95-l*.12), (x*.92+.05*math.sin(i*2.1), 1.16, 11.9-l*.55), (x*.70, 1.24, 11.9-l)], [r, r*1.15, r*.95, .05], ST, 9))
    # crown: a band with stones and tall points
    add(place(lathe([(.88, 0), (.96, .06), (.96, .42), (.90, .48), (.90, .62), (.70, .64)], color=ST, sides=20, bevel=.03), (0, .02, 13.22), (-3, 0, 0)))
    for i in range(8):
        a = 2*math.pi*i/8+math.pi/2; big = i % 2 == 0; h = (1.25 if i == 0 else 1.02) if big else .62
        if long_beard and i == 3: h *= .4                                                                                  # one point broke off
        add(place(prism([(-.30 if big else -.20, 0), (.30 if big else .20, 0), (.24 if big else .14, h*.55), (0, h), (-.24 if big else -.14, h*.55)], .20, color=ST, bevel=.05), (math.cos(a)*.86, math.sin(a)*.86+.02, 13.72), (-7, 0, math.degrees(a)-90))) if h > .5 else None
        if big: add(ball(.15, (math.cos(a)*.97, math.sin(a)*.97+.02, 13.46), ST, (1, 1, 1.2)))
    o = join(P, "king"); m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .062; m.use_smooth_shade = True
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="r")
    for v in o.data.vertices:                                                                                               # worn and chipped; the rock moves in big soft lumps
        n1 = fbm(v.co*.55+Vector((3, 1, 7)), 3)*.055+max(0, noise.noise(v.co*1.3+Vector((9, 2, 4)))-.42)*-.35; c = Vector((v.co.x, v.co.y, 0)); v.co += (c.normalized() if c.length > .01 else Vector((0, 0, 1)))*n1
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = 13000/max(1, sum(len(p.vertices)-2 for p in o.data.polygons)); bpy.ops.object.modifier_apply(modifier="d")
    me = o.data
    if not me.color_attributes.get("Col"): me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    me.materials.clear(); me.materials.append(mat("vc")); la = me.color_attributes["Col"].data
    for p in me.polygons:
        p.use_smooth = True; c = p.center; f = 1+.10*noise.noise(c*.9)+.05*noise.noise(c*3.1); base = mix("a39d98", "857f80", max(0, min(1, .5+fbm(c*.35)*.9))); up = max(0, p.normal.z)
        base = mix(base, "b9b3aa", up*.45)
        for i in p.loop_indices: la[i].color = (base[0]*f, base[1]*f, base[2]*f, 1)
    return o
@piece("king_a", ao=.72, rays=26, reach=1.5, angle=52, ground=False)
def _(): king()
@piece("king_b", ao=.72, rays=26, reach=1.5, angle=52, ground=False)
def _(): o = king(True); place(o, scale=(-1, 1, 1))
# ------------------------------------------------------------------ the mountains
def mount(seed, main, lean, lead=1.6, subs=2, tris=3800, steep=2.5, blunt=.045, size=120):
    """A mountain built like a roof: a few unequal ridges run down from a blunt top and bend, side ridges branch off them, and between them lie broad smooth planes that meet in gullies. lead: where the strongest ridge goes."""
    import numpy as np
    R = random.Random(seed); lines = []; a = lead
    def ridge(x, y, a, h, long, power, end=0.0, bend=0.0, n=9, knob=0.0, where=.4):          # a line that falls from height h to end, in broad steps; knob = a shoulder on the way down
        pts = [(x, y, h)]; ph = R.uniform(0, 6)
        for k in range(1, n+1):
            t = k/n; a += bend/n+R.uniform(-.10, .10); x += math.cos(a)*long/n; y += math.sin(a)*long/n
            pts.append((x, y, end+(h-end)*max(0, (1-t)**power+.045*math.sin(t*9+ph)*t*(1-t)*4+knob*math.exp(-((t-where)/.11)**2))))
        lines.append(pts); return pts
    for i in range(main):
        m = ridge(0, 0, a, 1.0, 1.10 if i == 0 else R.uniform(.80, 1.02), 1.45 if i == 0 else R.uniform(1.60, 2.10), bend=R.uniform(.2, .6)*R.choice((-1, 1)), n=12, knob=(.15, 0, .12, .05, .10)[i], where=R.uniform(.34, .50))
        for k in range(subs):
            q = m[R.choice((3, 4)) if k == 0 else R.choice((5, 6))]; ang = math.atan2(q[1], q[0])+R.uniform(.55, .95)*(1 if (k+i) % 2 else -1); ridge(q[0], q[1], ang, q[2]-.015, R.uniform(.34, .52), 1.25, .03, n=5)
        a += 2*math.pi/main*R.uniform(.80, 1.20)
    g = np.linspace(-1, 1, size+1); X, Y = np.meshgrid(g, g, indexing="ij"); S = Vector((seed*5.7, seed*2.3, seed*.9))
    W = np.array([[(*noise.noise_vector(Vector((x, y, 0))*2.3+S)[:2], noise.noise(Vector((x, y, 0))*5.5+S), noise.noise(Vector((x, y, 0))*2.0+S)) for y in g] for x in g])
    r0 = np.hypot(X, Y); much = np.minimum(1, r0/.25); X2 = X+.050*W[..., 0]*much; Y2 = Y+.050*W[..., 1]*much; H = np.full(X.shape, -9.0); D = np.full(X.shape, 9.0)
    for pts in lines:
        for (x0, y0, h0), (x1, y1, h1) in zip(pts, pts[1:]):
            dx, dy = x1-x0, y1-y0; t = np.clip(((X2-x0)*dx+(Y2-y0)*dy)/(dx*dx+dy*dy), 0, 1); d = np.sqrt((X2-x0-t*dx)**2+(Y2-y0-t*dy)**2+blunt**2)-blunt
            v = h0+(h1-h0)*t-steep*d**.96; D = np.where(v > H, d, D); H = np.maximum(H, v)
    foot = .30*np.maximum(0, 1-r0)**1.5; k = .10; H = np.maximum(H, foot)+np.maximum(0, k-np.abs(H-foot))**2/(4*k)          # it runs out wide at the bottom
    H = H+(.018*W[..., 2]+.022*W[..., 3])*np.minimum(1, r0/.2)*np.clip((1-r0)*5, 0, 1); H = np.where(r0 > .985, 0, np.maximum(H*np.clip((1-r0)*9, 0, 1), 0))
    for _ in range(2): P = np.pad(H, 1, mode="edge"); H = .5*H+.125*(P[:-2, 1:-1]+P[2:, 1:-1]+P[1:-1, :-2]+P[1:-1, 2:])          # weathered
    H /= H.max(); G = np.clip(1-D/.20, 0, 1)
    bm = bmesh.new(); V = {}
    for i in range(size+1):
        for j in range(size+1):
            if r0[i, j] < 1.0: V[i, j] = bm.verts.new((g[i]+lean[0]*H[i, j]*.22, g[j]+lean[1]*H[i, j]*.22, H[i, j]))
    for i in range(size):
        for j in range(size):
            q = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]
            if not all(c in V for c in q): continue
            if abs(H[i, j]-H[i+1, j+1]) < abs(H[i+1, j]-H[i, j+1]): bm.faces.new((V[q[0]], V[q[1]], V[q[2]])); bm.faces.new((V[q[0]], V[q[2]], V[q[3]]))
            else: bm.faces.new((V[q[0]], V[q[1]], V[q[3]])); bm.faces.new((V[q[1]], V[q[2]], V[q[3]]))
    o = new_obj("mount", bm, "snow"); m = o.modifiers.new("few", "DECIMATE"); m.ratio = tris/len(o.data.polygons); m.use_collapse_triangulate = True; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier="few")
    for f in o.data.polygons: f.use_smooth = True
    dirs = [Vector((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))) for a in [rad(30*q) for q in range(12)] for e in (rad(12), rad(38), rad(66))]
    tree = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [list(p.vertices) for p in o.data.polygons]); la = o.data.color_attributes["Col"].data
    shade = [1-sum(1 for d in dirs if tree.ray_cast(v.co+Vector((0, 0, .004))+v.normal*.004, d, .5)[0] is not None)/len(dirs) for v in o.data.vertices]
    for l in o.data.loops:
        co = o.data.vertices[l.vertex_index].co; i, j = (min(size, max(0, round((c-lean[n]*co.z*.22+1)/2*size))) for n, c in enumerate(co[:2])); la[l.index].color = (co.z, G[i, j], shade[l.vertex_index], 1)
    return o
@piece("mount_a", raw=True)
def _(): mount(1, 5, (.10, 0))
@piece("mount_b", raw=True)
def _(): mount(2, 4, (-.08, .06), subs=2)
@piece("mount_c", raw=True)
def _(): mount(3, 4, (0, -.10), subs=2, tris=2600, steep=2.3)
@piece("mount_d", raw=True)
def _(): mount(4, 4, (.06, .10), subs=1, tris=1600, steep=2.0, size=80)
# ------------------------------------------------------------------ the natural bridge
def cut(poly, p, d):
    """splits a convex polygon along a line"""
    n = Vector((-d.y, d.x)); A, B = [], []
    for i, a in enumerate(poly):
        b = poly[(i+1) % len(poly)]; sa, sb = (a-p).dot(n), (b-p).dot(n)
        (A if sa >= 0 else B).append(a)
        if sa*sb < 0: q = a.lerp(b, sa/(sa-sb)); A.append(q); B.append(q)
    return A, B
def inset(poly, by):
    c = sum(poly, Vector((0, 0)))/len(poly); return [c+(v-c)*max(.2, 1-by/max(.05, (v-c).length)) for v in poly]
HEX = [Vector((math.cos(rad(60*i)), math.sin(rad(60*i)))) for i in range(6)]
def pale(o, tint, top="dccdb6", rim="f1e6d4"):
    la = o.data.color_attributes["Col"].data
    for p in o.data.polygons:
        c = top if p.normal.z > .9 else rim if p.normal.z > .25 else None
        if c:
            for i in p.loop_indices: la[i].color = (*mix(tint, c, .92), 1)
def slabs(seed, deep, n=2):
    """one broad flat slab as wide as the hexagon, calm and pale on top with chipped edges and one fine crack, and under it a short bundle of pillars, blunt at the end: a row of them is one band with a soft arch below"""
    R = random.Random(seed); tone = mix("a0969f", "8d8492", R.random())
    def course(k, z1, z0, turn, taper, tint, bev, chips=0):
        pts = []
        for i, v in enumerate(HEX): u, w = HEX[i-1], HEX[(i+1) % 6]; c = R.uniform(.04, .11); pts += [v.lerp(u, c), v.lerp(w, c), v.lerp(w, R.uniform(.35, .46)), v.lerp(w, R.uniform(.54, .65))]
        q = Matrix.Rotation(rad(turn), 2); wear = [1-(R.uniform(.02, .055) if chips and R.random() < .34 else R.uniform(0, .012)) for _ in pts]; drop = [R.uniform(.02, .05) if w < .98 else 0 for w in wear]
        L = lambda s, z, on=0: [Vector((*(q @ (v*s*(w if on else 1))), z-(d if on else 0))) for v, w, d in zip(pts, wear, drop)]
        o = loft([L(k*taper, z0), L(k, z0+(z1-z0)*.34), L(k, z1-bev*1.2, 1), L(k-bev, z1)], tint); pale(o, tint); return o
    vary(course(.99, 0, -.42, 0, .96, tone, .06, 1), .05, seed)
    a = R.uniform(0, 180); pts = [Vector((math.cos(rad(a))*x+R.uniform(-.09, .09)*(abs(x) < .9), math.sin(rad(a))*x+R.uniform(-.09, .09)*(abs(x) < .9), 0)) for x in (-.80, -.45, -.12, .2, .52, .80)]          # the crack
    for p, u in zip(pts, pts[1:]): d = (u-p); m = Vector((-d.y, d.x, 0)).normalized()*.011; polys("crack", [p-m+Vector((0, 0, .004)), u-m+Vector((0, 0, .004)), u+m+Vector((0, 0, .004)), p+m+Vector((0, 0, .004))], "85786f")
    o = course(.90, -.38, -.42-deep*.42, R.uniform(-3, 3), .90, mix(tone, "7d7488", .45), .03); fade(o, "6a627a", None, -deep, -.3, .5)
    for k in range(3+n % 2):          # the pillars under it, of unequal length
        a = rad(360/(3+n % 2)*k+R.uniform(-14, 14)); d = R.uniform(.34, .44); l = deep*R.uniform(.80, 1.12); c = Vector((math.cos(a)*d, math.sin(a)*d)); w = R.uniform(.36, .44)
        o = loft([[Vector((*(c+v*w*s), z)) for v in HEX] for s, z in ((.55, -l), (.92, -l+.14), (1, -l+.3), (1, -.5))], mix(tone, "756c80", .5)); fade(o, "5f5872", None, -deep*1.1, -.4, .75)
def polys(name, p, color):
    bm = bmesh.new(); bm.faces.new([bm.verts.new(v) for v in p]); bm.normal_update(); return new_obj(name, bm, color)
@piece("bridge_a", ao=.55, reach=.5, ground=False)
def _(): slabs(3, 1.15)
@piece("bridge_b", ao=.55, reach=.5, ground=False)
def _(): slabs(8, 1.45)
@piece("bridge_c", ao=.55, reach=.5, ground=False)
def _(): slabs(14, 1.0, 3)
def corbel(seed):
    """steps of rock that lean out of the pillar under the first slab"""
    R = random.Random(seed)
    for k, (z, h, out, w) in enumerate(((-.06, .62, .98, .96), (-.60, .60, .70, .84), (-1.12, .66, .44, .70), (-1.70, .70, .20, .52))):
        for s in ((-1, 1) if k % 2 == 0 else (0,)):
            ww = w*(.50 if s else .82); x = s*w*.26+R.uniform(-.03, .03); tone = mix("a39d9d", "8a848c", R.random()); y1 = APO+.02; y0 = y1-out*R.uniform(.85, 1.05)
            o = loft([[Vector((x+ww*a*(.78 if zz == 0 else .97 if zz == 2 else 1), y1 if b > 0 else y0+(y1-y0)*(.22 if b == -.55 else 0)+(.18 if zz == 0 else .03 if zz == 2 else 0), z-(h if zz == 0 else .05 if zz == 1 else 0))) for a, b in ((-.5, 1), (-.5, -.55), (-.34, -1), (.34, -1), (.5, -.55), (.5, 1))] for zz in (0, 1, 2)], tone); fade(o, "716b78", None, amount=.5)
            la = o.data.color_attributes["Col"].data
            for p in o.data.polygons:
                if p.normal.z > .3:
                    for i in p.loop_indices: la[i].color = (*mix(tone, "ded6c8", .6), 1)
@piece("bridge_end_a", ao=.5, reach=.5, ground=False)
def _(): corbel(2)
@piece("bridge_end_b", ao=.5, reach=.5, ground=False)
def _(): corbel(9)
@piece("bridge_step", ao=.5, reach=.4, ground=False)
def _():
    """where the bridge climbs one level: two broad steps of the same pale stone, up to the +Y edge"""
    R = random.Random(4)
    for w, y0, y1, top in ((1.12, .30, .90, .235), (1.02, .56, .92, .47)):
        tint = mix("a0969f", "8d8492", R.random()); q = [Vector((a*w/2+R.uniform(-.015, .015), y)) for a, y in ((-.93, y0), (.93, y0), (1, y0+.05), (1, y1), (-1, y1), (-1, y0+.05))]; c = Vector((0, (y0+y1)/2)); L = lambda s, z: [Vector((*(c+(v-c)*s), z)) for v in q]
        o = loft([L(1, -.03), L(1, top-.045), L(.955, top)], tint); pale(o, tint); vary(o, .04, int(top*90))
@piece("stones", ao=.5, reach=.3, ground=True)
def _():
    """a few round stones at the water's edge"""
    R = random.Random(8)
    for x, y, r in ((0, 0, .20), (.26, .06, .13), (-.22, .10, .11), (.10, .22, .09), (-.06, -.20, .10), (.36, -.12, .07)): o = ball(r, (x, y, r*.25), mix("b4aea6", "8b8790", R.random()), (1, R.uniform(.75, .95), .62), 2, .22, R.randint(0, 99), rot=(0, 0, R.uniform(0, 180))); fade(o, "6d6862", "cfc8bd", 0, r*.8, .6)
# ------------------------------------------------------------------ ice, light, foam
@piece("icefall", ao=.35, reach=.3, ground=False)
def _():
    """long ice pillars side by side, thick at the lip, pointed at the end"""
    R = random.Random(5)
    for x, l, r, y in ((-.66, .46, .15, .90), (-.48, .78, .19, .95), (-.24, .97, .22, .99), (.02, .88, .24, 1.01), (.27, 1.0, .21, .98), (.49, .64, .18, .93), (.68, .40, .14, .89), (-.36, .58, .12, 1.09), (.14, .70, .13, 1.13), (.38, .50, .10, 1.08)):
        pts = [(x*.92, .72, -.02), (x, y-.10, -.015), (x, y, -.05), (x+R.uniform(-.03, .03), y+.04, -.28*l), (x+R.uniform(-.04, .04), y+.02, -.66*l), (x+R.uniform(-.03, .03), y, -l)]
        o = tube(pts, [r*.25, r*.55, r*.95, r, r*.60, .015], "bfe9f6", 7); fade(o, "6fc3e4", "d9f5fd", -1, .0, .9); vary(o, .05, int(x*50))
@piece("lantern", ao=.45, reach=.35, ground=True)
def _():
    lathe([(.17, 0), (.16, .09), (.11, .13)], color="stone", sides=6, bevel=.02); tube([(0, 0, .1), (.015, 0, .6), (0, 0, 1.18)], [.055, .045, .04], "wood_dark", 7); tube([(0, -.02, 1.12), (0, .16, 1.24), (0, .30, 1.20)], [.032, .03, .02], "wood_dark", 6)
    lathe([(.0, 1.30), (.05, 1.24), (.045, 1.15)], color="iron", sides=6, bevel=0); tube([(0, .29, 1.20), (0, .29, 1.10)], .010, "iron", 5)
    lathe([(.0, 1.12), (.115, 1.04), (.10, 1.02)], (0, .29, 0), "iron", 6, bevel=0); lathe([(.07, .80), (.085, .82), (.085, 1.03), (.07, 1.04)], (0, .29, 0), "gold", 6, bevel=0, kind="glow_window"); lathe([(.045, .74), (.10, .77), (.10, .81), (.08, .82)], (0, .29, 0), "iron", 6, bevel=0)
    for i in range(3): a = rad(120*i+30); tube([(math.cos(a)*.088, .29+math.sin(a)*.088, .80), (math.cos(a)*.088, .29+math.sin(a)*.088, 1.04)], .010, "iron", 4)
@piece("puff", raw=True)
def _():
    R = random.Random(2)
    for x, y, r in ((0, 0, .5), (.42, .1, .36), (-.38, .16, .38), (.1, -.36, .34), (-.16, .42, .30)): ball(r, (x, y, r*.45), (1, 1, 1), (1, 1, .8), 2, .12, R.randint(0, 99))
# ------------------------------------------------------------------
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(LAND)); only = [k for k in LAND if any(k == o or (o.endswith("*") and k.startswith(o[:-1])) for o in only)]
    look = "--look" in sys.argv
    for n in only:
        reset(); f, kw = LAND[n]; kw = dict(kw); raw = kw.pop("raw", False); f()
        if not raw: shade_all(**kw)
        else:
            for o in bpy.context.scene.objects:
                if o.type == "MESH": o.data.set_sharp_from_angle(angle=rad(75))
        o = [o for o in bpy.context.scene.objects if o.type == "MESH"]; join(o, n)
        if look:
            if n.startswith("king"): shot("lm_"+n, (0, 0, 7.6), 30, 160, 12, (620, 1000), ground=False); shot("lm_"+n+"_b", (0, 0, 7.6), 30, 235, 25, (620, 1000), ground=False)
            elif not n.startswith("mount"): shot("lm_"+n, (0, 0, -.3 if n != "lantern" else .7), 5.5, 150, 24, ground=False)
            else: shot("lm_"+n, (0, 0, .35), 4.2, 160, 14, (900, 520), ground=False)
        export("landmarks", n)
