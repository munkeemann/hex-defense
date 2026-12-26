"""The castle of the White-Blue Marshal in its four ranks, and the smaller house he gets as an ally (four levels).
    python art/build.py castle_marshal.py --only=castle          game/assets/towers/castle_marshal.glb and pictures of all four ranks side by side
    python art/build.py castle_marshal.py --only=seat            game/assets/towers/seat_marshal.glb, likewise
    --noshots: the model alone   --sheet: large pictures   --count: what the triangles go to
Every part hangs under a node R<from>_<to>, seen while from <= rank <= to. Rank 1 is a yard behind a palisade, rank 2 is stone, rank 3 has the blue roofs, rank 4 is the old castle.glb (castle_parts.py) and its crown."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
import craft, castle_parts as CP
from castle_parts import RW, AP, WHITE, M, PAVE, GT, GM, GL, hx, side, joints, tri, tooth, band, rib, roof, lit, fit, held, gild, glint, flag, banner, cushion, fissure, teeth, cornice, hex_paving, poly_wall, tall_window
BROWN = ("9a6538", "865430", "a8744a", "77492a"); OAK, OAKL, OAKD = "8a5a34", "b07c4a", "5f3d24"; NAMES = ("Militia", "Guard", "Crown", "Legends")
own = lambda o: o.name.split(".")[0]
# ================================================================ the ranks
class Ranks:
    """Parts by the ranks in which they stand: K.add(2, 4, parts). K.finish() makes one mesh of each group, drops what nobody can see and lays the contact shade as it is in that rank."""
    def __init__(s, reach=.75, ao=.48, ground=()): s.g, s.flags, s.reach, s.ao, s.ground, s.keys, s.foot = {}, [], reach, ao, ground, {}, None
    def add(s, a, b, *L):
        for o in L:
            if isinstance(o, (list, tuple)): s.add(a, b, *o)
            elif o: s.g.setdefault((a, b), []).append(o)
    def fly(s, a, b, at, **k): s.flags.append((a, b, V(at), k))
    def seen(s, r): return [o for (a, b), o in s.mesh.items() if a <= r <= b]+([s.foot] if s.foot else [])
    def finish(s, root, T=1.6, foot=None, big=.006):
        if "--count" in sys.argv:
            for k, L in s.g.items():
                D = {}
                for o in L: D[own(o)] = D.get(own(o), 0)+tri(o)
                print("NOTE R%d_%d" % k, sum(D.values()), sorted(D.items(), key=lambda x: -x[1])[:9])
        s.mesh = {k: glint(strip_down(gild(join(L, "R%d_%d" % k)), -.8)) for k, L in sorted(s.g.items())}
        # seconds instead of minutes: no shade, nothing dropped
        for (a, b), o in s.mesh.items() if "--draft" not in sys.argv or "--cull" in sys.argv else (): hide_deep(o, [q for (c, d), q in s.mesh.items() if c <= a and d >= b], big=big)
        for (a, b), o in s.mesh.items() if "--draft" not in sys.argv else (): shade_one(o, s.seen(3 if a <= 3 <= b else b), s.ground, s.reach, s.ao)
        if foot and "--draft" not in sys.argv: shade_one(foot, [foot]+s.seen(3), s.ground, s.reach, s.ao)
        s.foot = foot; base = empty(root); [parent(o, base) for o in s.mesh.values()]
        for n, (a, b, at, k) in enumerate(s.flags): f, q = flag(at, par=s.mesh[(a, b)], name="Flag%d" % (n+1), T=T, ph=-.9*n, **k); s.keys.update(q); [o.data.attributes.remove(o.data.attributes["spare"]) for o in q if "spare" in o.data.attributes]
        for o in [o for o in bpy.context.scene.objects if o.type == "MESH" and not o.parent and o is not foot]: print("NOTE left out:", o.name); bpy.data.objects.remove(o)          # what no rank took would hang in the air at every rank
        return base
    def tally(s): return [sum(tri(o)+sum(tri(c) for c in o.children_recursive if c.type == "MESH") for o in s.seen(r)) for r in (1, 2, 3, 4)]
def tree(L, ground=()):
    P, F = [], []
    for o in L: n = len(P); P += [v.co for v in o.data.vertices]; F += [[n+i for i in p.vertices] for p in o.data.polygons]
    for c in ground: n = len(P); P += [V(c)+hx(1, 60*j, -.001) for j in range(6)]; F.append(list(range(n, n+6)))
    return BVHTree.FromPolygons(P, F)
def hide_deep(o, stands, n=44, big=.004):
    """castle_parts.cull, with everything that always stands beside the group in the way of the eye."""
    R = random.Random(3); D = []
    while len(D) < n: a, e = R.uniform(0, 2*math.pi), math.radians(R.uniform(6, 84)); D.append(V((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))))
    t = tree(stands); bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); dead = []
    for f in bm.faces:
        if f.calc_area() > big: continue
        c = f.calc_center_median(); K = [v.co.lerp(c, .06) for v in f.verts]; P = [c]+K+[(a+b)/2 for a, b in zip(K, K[1:]+K[:1])]; q = [d for d in D if d.dot(f.normal) > .02]
        if not any(t.ray_cast(p+f.normal*.0015, d)[0] is None for p in P for d in q): dead.append(f)
    bmesh.ops.delete(bm, geom=dead, context="FACES"); bm.to_mesh(o.data); bm.free()
def shade_one(o, stands, ground, reach, ao, keep=.72, angle=38):
    """kit.shade_all and craft.shade_scene for one group: only what is seen together with it throws shade on it."""
    t = tree(stands, ground); me = o.data; me.set_sharp_from_angle(angle=math.radians(angle)); R = random.Random(1); D = []; la = me.color_attributes["Col"].data; sp = me.attributes.get("spare"); sp = [d.value for d in sp.data] if sp else [0]*len(me.polygons); done = {}
    while len(D) < 24:
        d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))
        if .1 < d.length < 1: D.append(d.normalized())
    for p in me.polygons:
        n = p.normal; C = p.center; e = ao*(1-keep) if sp[p.index] else ao
        for l in p.loop_indices:
            v = me.loops[l].vertex_index; k = (v, round(n.x, 1), round(n.y, 1), round(n.z, 1)); h = done.get(k)
            if h is None:
                q = me.vertices[v].co.lerp(C, .06)+n*.008; h = w = 0
                for d in D:
                    c = d.dot(n); d = d if c > 0 else -d; c = abs(c); w += c; x = t.ray_cast(q, d, reach)
                    if x[0] is not None: h += c*(1-x[3]/reach)
                h = done[k] = min(1, 1.5*h/w)
            a = 1-e*h; c = la[l].color; la[l].color = (c[0]*(a+.05*(1-a)), c[1]*a, c[2]*(a+.10*(1-a)), 1)
    if "spare" in me.attributes: me.attributes.remove(me.attributes["spare"])
# ================================================================ pictures: all ranks side by side, from the game's camera
def studio(night, w, h, span, at, pitch=50, samples=10):
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.threads_mode = "FIXED"; s.render.threads = 4; s.render.resolution_x, s.render.resolution_y = w, h; s.view_settings.view_transform = "Standard"
    wd = s.world or bpy.data.worlds.new("w"); s.world = wd; wd.use_nodes = True; b = next(n for n in wd.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.07, .10, .24, 1) if night else (.60, .74, .98, 1); b.inputs[1].default_value = .5 if night else .62
    l = bpy.data.lights.new("l", "SUN"); l.energy = .9 if night else 3.1; l.color = (.6, .75, 1) if night else (1, .93, .80); l.angle = .02; o = bpy.data.objects.new("_l", l); o.rotation_euler = [math.radians(a) for a in (40, 0, -48)]; s.collection.objects.link(o)
    c = bpy.data.cameras.new("c"); c.sensor_fit = "HORIZONTAL"; c.type = "ORTHO"; c.ortho_scale = span; q = bpy.data.objects.new("_c", c); s.collection.objects.link(q); s.camera = q; p = math.radians(pitch); q.location = V(at)+V((0, -math.cos(p), math.sin(p)))*60; q.rotation_euler = (V(at)-q.location).to_track_quat("-Z", "Y").to_euler(); return [o, q]
def side_by_side(K, name, cells, turns, step, z, w, h, night=(False, True), pitch=50, samples=10, rows=5.6):
    peek = "--peek" in sys.argv          # a small quick look on one thread
    who = [int(q) for q in next((a[7:] for a in sys.argv if a.startswith("--near=")), "1234")]
    if peek: turns, night, w, h, samples = turns[-1:] if len(who) < 4 else turns[:1], (False,), 760, 330 if len(who) == 4 else 520, 4
    """One picture for day and one for night: ranks 1 to 4 from left to right, one row for each turn (model angle that looks at us)."""
    made = []; col_ = bpy.context.scene.collection; base = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for j, a in enumerate(turns):
        for i, r in enumerate(who):
            e = Matrix.Translation(((i-(len(who)-1)/2)*step, -j*rows/math.sin(math.radians(pitch)), 0)) @ Matrix.Rotation(math.radians(-90-a), 4, "Z")
            for m in K.seen(r):
                for o in [m]+[c for c in m.children_recursive if c.type == "MESH"]: n = bpy.data.objects.new("_i", o.data); col_.objects.link(n); n.matrix_world = e @ o.matrix_world; made.append(n)
            for c in cells: g = lathe([(.97, -.8), (.985, -.03), (.955, -.004)], (0, 0, 0), lambda p, n: mul("grass", .9) if n.z > .5 else mul("grass", .55) if p.z > -.1 else mul("soil", .8), 6, bevel=0); g.data.transform(e @ Matrix.Translation((c[0], c[1], 0))); made.append(g)
    for o in base: o.hide_render = True
    for n in night:
        m = studio(n, w, h, step*len(who)+.4, (0, -(len(turns)-1)*rows/2/math.sin(math.radians(pitch)), z), pitch, samples); bpy.context.scene.render.threads = 1 if peek else 4; f = os.path.join(ROOT, "out", name+("_peek" if peek else "_night" if n else "_day")+".png"); os.makedirs(os.path.dirname(f), exist_ok=True); bpy.context.scene.render.filepath = f; bpy.ops.render.render(write_still=True); print("OK", f); [bpy.data.objects.remove(o) for o in m]
    for o in base: o.hide_render = False
    for o in made: bpy.data.objects.remove(o)
# ================================================================ timber and shingles of the first ranks
def brown(o):
    """The dark lining under the tiles is navy in the kit: under shingles it is old wood."""
    for l in o.data.color_attributes["Col"].data:
        c = l.color
        if c[2] > c[0]*1.6: l.color = (*mul("4a2f1c", .55+.9*c[2]), 1)
    return o
def shingled(R, z, h, sides, rows, w, curve=1.2, seed=1, ribs=True, rw=.045, top=0.0):
    """A roof of split wooden shingles with plain wooden ridge beams."""
    Q = rng(seed); out = [brown(tiled_roof(R, z, h, sides, rows, w, curve, top=top, seed=seed, colors=BROWN, ridges=False, band=False, chip=.2, slip=.1, th=.022))]
    for l in out[0].data.color_attributes["Col"].data:          # weathered blue paint on the wood: his colour from the first rank on, duller than the glazed tiles to come
        if l.color[0] > .13: l.color = (*mul("6a8fc8", l.color[0]/.30), 1)
    rad = lambda t: top+(R-top)*max(0, 1-t)**curve
    if ribs and sides:
        for i in range(sides): a = 2*math.pi*i/sides; out.append(ridge([V((math.cos(a)*(rad(t)+.02), math.sin(a)*(rad(t)+.02), z+h*t+.004)) for t in (0, .25, .55, .98)], rw, OAKL, 3, Q, "vc", False))
    return join(out, "shingled")
def staves(r, z0, z1, n, R, c=OAK, t=.035):
    """A round breastwork of upright boards, uneven at the top. 8 triangles a board."""
    mb = MB(); P = lambda a, q, z: V((math.cos(a)*q, math.sin(a)*q, z))
    for i in range(n):
        a, b = 2*math.pi*(i+.03)/n, 2*math.pi*(i+.97)/n; k = tone(c, .14, .7, R); h = z1+R.uniform(-.02, .025); o = P((a+b)/2, 1, 0)
        mb.face((P(a, r, z0), P(b, r, z0), P(b, r, h), P(a, r, h)), [mul(k, .72), mul(k, .72), mul(k, 1.1), mul(k, 1.1)], o); mb.face((P(a, r, h), P(b, r, h), P(b, r-t, h), P(a, r-t, h)), mul(k, 1.55), UP); mb.face((P(a, r-t, z0), P(b, r-t, z0), P(b, r-t, h), P(a, r-t, h)), mul(k, .6), -o); mb.face((P(b, r, z0), P(b, r, h), P(b, r-t, h), P(b, r-t, z0)), mul(k, .5), P(b+1.57, 1, 0))
    return mb.obj(name="staves")
def pole(p, h, r=.02, c=OAKL): return [tube([p, V(p)+UP*h], [r, r*.8], c, 5), held(ball(.036, V(p)+UP*(h+.02), "gold", detail=1, kind="metal"))]
def shield(s=.2, at=(0, 0, 0)):
    """The arms of the realm: a blue shield with a gold rim and star. Faces +Y, its back at y=0."""
    q = lambda k: [(x*k*s, z*k*s) for x, z in ((-.58, .5), (-.58, -.1), (-.37, -.5), (0, -.78), (.37, -.5), (.58, -.1), (.58, .5), (0, .62))]
    return [spare(place(o, at)) for o in (cprism(q(1.15), .05, (0, .02, 0), lambda p, n: col(GT if n.z > .3 else GL if n.z < -.3 else GM)), cprism(q(.86), .07, (0, .025, 0), "2f66d8"), place(star(s*.46, s*.165, .014, color=GM, color2="ffdc78", kind="vc", R2=s*.37), (0, .064, -.05*s)))]
def coronet(R, z, h=.08, spike=.2, sides=6, n=3, lean=-.03):
    """A crown of sheet gold round something many-sided: a band and n leaf points on every side, the middle one tallest. About 20 triangles a side."""
    mb = MB(); C = [V((R*math.cos(2*math.pi*i/sides), R*math.sin(2*math.pi*i/sides), z)) for i in range(sides)]
    for a, b in zip(C, C[1:]+C[:1]):
        o = ((a+b)/2-UP*z).normalized(); q = lambda t, y: a.lerp(b, t)+UP*y+o*(y*lean/(h+spike))
        for s, k in ((1, 1.0), (-1, 1.12)):
            e = o*.012*s; mb.face([q(t, y)+e for t, y in ((0, 0), (1, 0), (1, h), (0, h))], [mul(GM, k), mul(GM, k), mul(GT, k), mul(GT, k)], o*s)
            for i in range(n): m = (i+.5)/n; g = .5/n; top = h+spike*(1.3 if i*2 == n-1 else .85); mb.face([q(m-g*.8, h)+e, q(m+g*.8, h)+e, q(m+g*.42, h+(top-h)*.4)+e, q(m, top)+e, q(m-g*.42, h+(top-h)*.4)+e], [mul(GT, k), mul(GT, k), mul(GT, 1.05*k), mix(GT, "snow", .4*k), mul(GT, 1.05*k)], o*s)
    return spare(mb.obj(name="coronet"))
def gold_cap(R, z, h, curve, t0=.52, sides=8, spin=0.0, up=.030):
    """A hood of gold leaf over the top of a roof (R, z, h, curve as the roof's), its lower edge in points. 5 triangles a side."""
    mb = MB(); q = lambda i, t: (lambda r, a: V((r*math.cos(a), r*math.sin(a), z+h*t+.012)))(R*max(0, 1-t)**curve+up*(1-.4*t), 2*math.pi*(i+spin)/sides); t1 = t0+(1-t0)*.42
    for i in range(sides):
        k = 1.05 if i % 2 else .93; o = q(i+.5, 0)-UP*z; a, b, c, d, m = q(i, t0), q(i+1, t0), q(i+1, t1), q(i, t1), q(i+.5, t0-.13); mb.face((a, m, b, c, d), [mul(GM, k), mul(GM, k), mul(GM, k), mul(GT, k), mul(GT, k)], o+UP); mb.face((d, c, q(i+1, .97), q(i, .97)), [mul(GT, k), mul(GT, k), mix(GT, "snow", .25), mix(GT, "snow", .25)], o+UP)
    return spare(mb.obj(name="gold_cap"))
def leaf(w, l, z, h, n=7, over=.07, t=.20, d=.19):
    """Gold leaf along the ridge of craft.gable_roof (w, l, z, h, over as the roof's), its lower edge in points. 3 triangles a point."""
    mb = MB(); W, k, E = w/2+over, h/(w/2), l/2+over; top = z+.012+k*(w/2+.045); H = k*W
    for s in (1, -1):
        o = V((0, s*H, W)).normalized(); q = lambda i, y: V((-E+2*E*i/n, s*W*y, top-H*y))+(o*.052 if y else UP*.052/o.z)          # both sides meet on the ridge
        for i in range(n): c = 1.05 if i % 2 else .93; mb.face((q(i, 0), q(i+1, 0), q(i+1, t), q(i+.5, t+d), q(i, t)), [mix(GT, "snow", .25), mix(GT, "snow", .25), mul(GM, c), mul(GM, c), mul(GM, c)], o)
    return spare(mb.obj(name="leaf"))
def tent(r, h, wall, at, n=12, spin=0):
    """A knight's pavilion in blue and white stripes with a gold knob. 4 triangles a stripe."""
    mb = MB(); C = V(at); P = lambda i, q, z: C+V((q*math.cos(2*math.pi*(i+spin)/n), q*math.sin(2*math.pi*(i+spin)/n), z))
    for i in range(n):
        c = "2f66d8" if i % 2 else WHITE; o = P(i+.5, 1, 0)-C; mb.face((P(i, r*.92, 0), P(i+1, r*.92, 0), P(i+1, r, wall), P(i, r, wall)), [mul(c, .74), mul(c, .74), mul(c, .92), mul(c, .92)], o); mb.face((P(i, r*1.10, wall-.02), P(i+1, r*1.10, wall-.02), P(i+1, r*.30, wall+(h-wall)*.60), P(i, r*.30, wall+(h-wall)*.60)), [mul(c, .95), mul(c, .95), mul(c, 1.08), mul(c, 1.08)], o+UP); mb.face((P(i, r*.30, wall+(h-wall)*.60), P(i+1, r*.30, wall+(h-wall)*.60), C+UP*h), mul(c, 1.1), o+UP)
    return [spare(mb.obj(name="tent")), held(ball(.034, C+UP*(h+.01), "gold", detail=1, kind="metal"))]
def hat(R, z, h, rows, w, curve=1.35, top=0.0, seed=1, rw=.05):
    """castle_parts.roof for the small house: larger tiles, plain gold ridges."""
    rad = lambda t: top+(R-top)*max(0, 1-t)**curve; mb = MB()
    for i in range(6):
        d = hx(1, 60*i); s = V((-d.y, d.x, 0)); P = [d*(rad(t)+.02)+UP*(z+h*t) for t in (-.02, .3, .98)]
        for (a, b), (u, v) in zip(zip(P, P[1:]), ((1, .8), (.8, .5))): [mb.face((a+s*q*rw*u-UP*.02, b+s*q*rw*v-UP*.02, b+d*.02+UP*.025, a+d*.02+UP*.025), GT if q > 0 else GM, s*q+UP) for q in (1, -1)]
    return join([tiled_roof(R, z, h, 6, rows, w, curve, top=top, seed=seed, colors=CP.ROOF, ridges=False, band=False, chip=.14, slip=.07), band(R*.962, z-.07, .07, 6, .036, seed=seed), spare(mb.obj())], "hat")
# ================================================================ rank 1: the yard
def watch(i, R):
    """A stump of a tower: rough stone drum, a breastwork of boards, a lantern and a shingled hat on four posts."""
    z = .70; b = [round_wall(.395, .345, .09, z, 3, 7, 150+i, .03, lo=True, depth=.034, bevel=.018, c="ece2cf", low="b9b09f"), lathe([(.30, z-.02), (.475, z+.02), (.475, z+.06)], color=lambda p, n: mul(OAKD, 1.2 if n.z > .5 else .8), sides=12, bevel=0), staves(.468, z+.04, z+.27, 14, R)]
    for k in range(7): a = 360*k/7+8; b.append(tube([hx(.33, a, z-.17), hx(.46, a, z+.02)], [.030, .030], OAKD, 4))
    for k in range(4): a = 90*k+45-60*i; b.append(tube([hx(.40, a, z+.05), hx(.38, a, z+.56)], [.030, .026], OAKL, 4))
    b += [lathe([(.045, z+.34), (.058, z+.40), (.045, z+.47)], color="gold", sides=6, bevel=0, kind="glow_window"), lathe([(.066, z+.47), (.015, z+.53)], color="iron", sides=6, bevel=0, kind="metal")]
    b += [shingled(.535, z+.52, .48, 0, 4, .19, 1.15, 60+i), held(lathe([(r, z+.97+q) for r, q in ((.045, -.03), (.052, .03), (.022, .06), (.040, .10), (0, .17))], color="gold", sides=6, bevel=0, kind="metal"))]
    b += [at_ang(o, .475, 60*i, z+.17) for o in shield(.17)]
    q, n = Skin(b[:1]).at(60*i+(0 if i not in (1, 2) else (30 if i == 1 else -30)), .36); b.append(fit(b[0], lit(.075, .17, .018, False), q, n, .075, .17, .018)); c = hx(RW, 60*i); return [place(o, (c.x, c.y, 0)) for o in b]
def palisade(i, R):
    """Sharpened trunks between two towers, two rails and a rope, a blue shield in the middle; stones packed at their foot."""
    d = RW*AP; an = 60*i+30; b = []; n = 9
    for k in range(n):
        x = (k-(n-1)/2)*.134; h = .84+R.uniform(-.05, .05)-.05*abs(k-4)/4; r = .070*R.uniform(.92, 1.06); c = tone(OAK, .16, .8, R); L = (R.uniform(-.012, .012), R.uniform(-.012, .012))
        b.append(at_ang(lathe([(r, -.10), (r*.94, h-.13), (0, h+.03)], (x, L[0], 0), lambda p, m, c=c, h=h: mul("e0b27a", 1.0) if p.z > h-.14 else mul(c, .80 if p.z < .25 else 1.05), 6, (R.uniform(-1.5, 1.5), R.uniform(-1.5, 1.5), R.uniform(0, 60)), bevel=0), d-.03, an))
    for z in (.22, .56): b += [at_ang(beam((-.62, s*.082, z+e), (.62, s*.082, z-e), .05, .04, OAKL, UP, 0, False, R.random()), d-.03, an) for s, e in ((1, .01), (-1, 0))]
    x = -.58
    while x < .56: w = min(R.uniform(.17, .30), .58-x); b.append(at_ang(hewn(w, R.uniform(.12, .17), R.uniform(.16, .21), (x+w/2, R.uniform(.03, .06), -.11), "cfc6b4", (R.uniform(-4, 4), 0, R.uniform(-3, 3)), .05, .92, .02, R.random()), d, an)); x += w+.012
    b += [at_ang(o, d+.085, an, .55) for o in shield(.24)]; return b
def timber_gate(R):
    """The way in of the first rank: a low stone block with two heavy doors under a shingled roof, the arms above them."""
    y, f = 1.74, 1.98; b = [rect_wall(.98, .46, .05, .86, 3, .24, 13, at=(0, y), lo=True, depth=.034, bevel=.018, c="ece2cf", low="b9b09f"), at_ang(door(.46, .64, OAK, 5, False, WHITE), f, 90, .06)]
    for x0, x1 in ((.78, .46), (-.46, -.78)): b.append(flat_wall((x0, 1.72), (x1, 1.72), .02, .72, 3, 1, 7, lo=True, c="ece2cf", low="b9b09f", depth=.034))
    for s in (-1, 1):
        for q in (-.17, .17): b.append(beam((s*.43, y+q, .84), (s*.43, y+q, 1.08), .07, None, OAKD, (0, 1, 0), 0, False, s))
        b += [beam((-.52, y+s*.19, .87), (.52, y+s*.19, .87), .08, .07, OAK, UP, 0, False, s+3)]
    b += [spare(o) for o in [brown(gable_roof(.46, .92, 1.06, .36, 4, .19, .09, 5, BROWN, "wood", gable="planks", timber=OAKD, fin=False))]]; place(b[-1], (0, y, 0))
    b += [at_ang(o, f+.055, 90, .885) for o in shield(.19)]
    for s in (-1, 1): p = V((s*.40, f+.02, .62)); b += [held(place(CP.arm(.13), p)), held(place(lantern(1.1), p+V((0, .13, -.005))))]
    return b
def yard_keep(R):
    """The plain keep: six walls of rough stone, small windows, a broad shingled roof, one proud banner on every side."""
    c = dict(c="efe6d4", low="b9b09f"); b = [cornice(.98, .03, .08, .07, 3, R, "d8cfbc"), poly_wall(.96, .91, .09, 1.18, 4, 3, seed=121, depth=.036, bevel=.018, lo=True, **c)]; w = b[1]
    for k in range(6):
        a = 60*k+30; d = .93*AP
        if k != 1: b.append(at_ang(cloth(.28, .60, seed=k, point=.09, fold=.014), d+.04, a, 1.08))
        for s in (-1, 1): b.append(fit(w, lit(.10, .22, .022), hx(d+.030, a, .56)+hx(s*.29, a-90), hx(1, a), .10, .22, .022))
    b += [at_ang(door(.30, .46, seed=5, fan=True, step=False), d+.02, 90, .08), shingled(1.07, 1.19, .84, 6, 5, .21, 1.18, 7, rw=.06)]
    p = V((0, 0, 1.98)); return b+[held(lathe([(r, 1.98+q) for r, q in ((.085, -.05), (.095, .03), (.03, .07))], color="gold", sides=8, bevel=0, kind="metal"))]+pole(p, .92, .026)
def yard(R):
    """What a garrison leaves about in the ring between keep and palisade: straw, kegs, crates, a rack of spears."""
    m = MB(); m.face([hx(1.62, 60*j, .034) for j in range(6)], "b8955f", UP); b = [m.obj(name="earth")]
    for a, r in ((6, 1.40), (17, 1.34), (182, 1.38), (236, 1.42)): p = hx(r, a, .03); b += [lathe([(.070, 0), (.088, .075), (.070, .15)], p, lambda q, n: mul("a06a3a", 1.4 if n.z > .5 else 1.0), 8, bevel=0), torus(.084, .008, p+UP*.045, "iron", seg=8, sides=3), torus(.084, .008, p+UP*.105, "iron", seg=8, sides=3)]
    for a, r, w in ((-8, 1.36, .15), (170, 1.36, .16), (228, 1.36, .14), (292, 1.40, .16)): b.append(cbox((w, w, w*.9), hx(r, a, .03), OAKL, (0, 0, a*1.7), .012))
    for a, r in ((30, .27), (150, .25), (270, .28)): b += tent(r, .58, .24, hx(1.24, a, .03), spin=a)
    for a in (124, 308): b.append(ball(.13, hx(1.36, a, .06), lambda p, n: mul("d9b25a", 1.15 if n.z > .3 else .75), (1.2, 1, .7), 1, .25, a))
    return b
# ================================================================ the whole castle
def castle():
    was = craft.stone_color, craft.joint; craft.stone_color, craft.joint = CP.stone_color, CP.joint; K = Ranks(ground=[V((0, 0, 0))]+[hx(3**.5, 60*k+30) for k in range(6)]); R = random.Random(12)
    K.add(1, 4, lathe([(2.0, -.02), (1.98, .03)], color="7d7466", sides=6, bevel=0)); K.add(2, 4, hex_paving(1.12, 1.44, .03, 2, 5, R))
    # walls: the great banners come with the crown
    walls, tw = [], []; zt = (1.05, 1.05, 1.22, 1.38, 1.44, 1.30)
    for i in (0, 2, 3, 4, 5):
        L = CP.curtain(i, R); K.add(3, 4, [o for o in L if own(o) == "banner"]); L = [o for o in L if own(o) != "banner"]; K.add(2, 4, L); walls += L; K.add(1, 1, palisade(i, random.Random(90+i)))
        K.add(2, 2, at_ang(cloth(.27, .42, seed=i, point=.08, fold=.014), RW*AP+.055, 60*i+30, .80))
    CP.courses = lambda mb, P, z0, z1, rows, n, *a, **k: courses(mb, P, z0, z1, 3, 7, *a, **k)          # the feet under the land: larger blocks
    for i in range(6):
        L = CP.corner_tower(i, zt[i], R, i > 1, *((.475, .80) if i < 2 else (.525, .92))); c = hx(RW, 60*i); tw.append(L)
        K.add(1, 4, L[0], L[2]); K.add(2, 4, L[1], L[4], L[5], L[7:-2]); K.add(3, 4, L[3], L[6], L[-2:]); K.add(1, 1, watch(i, random.Random(70+i)))
        if i in (2, 5): K.fly(2, 2, (c.x, c.y, zt[i]+.80), l=.62, h=.25, ang=CP.WIND)
        # the bare stone head of the second rank: a floor and teeth, by night a fire basket
        z = zt[i]+.115; T = [lathe([(.415, z-.02), (.415, z+.03)], color=lambda p, n: mul("e4dac6", 1 if n.z > .5 else .8), sides=16, bevel=0), ring_stones(.375, z+.02, .10, 11, .05, seed=80+i, chip=.3)]+[at_ang(tooth(.165, .10, .16, R), .372, 360*k/7+60*i, z+.115) for k in range(7)]
        T += [lathe([(.03, z+.03), (.03, z+.17), (.10, z+.20), (.125, z+.30)], color="iron", sides=7, bevel=0, kind="metal"), lathe([(.105, z+.27), (.07, z+.37), (0, z+.50)], color="gold", sides=6, bevel=0, kind="glow_fire")] if i not in (2, 5) else pole((0, 0, z+.03), .86, .022); K.add(2, 2, [place(o, (c.x, c.y, 0)) for o in T])
    # the gate: its apron lies there from the start, its blue gable comes with the crown
    lo = lambda o: min(v.co.z for v in o.data.vertices); hi = lambda o: max(v.co.z for v in o.data.vertices); y0 = lambda o: min(v.co.y for v in o.data.vertices); G = CP.gatehouse(R); ap = [o for o in G if y0(o) > 2.05 and hi(o) < .7]; top = [o for o in G if lo(o) > 1.295 and own(o) != "tooth" and own(o) != "paving" and abs(sum(v.co.y for v in o.data.vertices)/len(o.data.vertices)-1.68) < .34]
    K.add(1, 4, ap); K.add(3, 4, top); K.add(2, 4, [o for o in G if o not in ap and o not in top]); K.add(1, 1, timber_gate(random.Random(31)))
    # the keep, by its layers: great hall 0-46 (its gold band is 2, its pinnacles 43-46), upper hall and skirt roof 47-74, lantern room and spire 75-91
    k = CP.keep(R); assert len(k) == 92, len(k); K.add(3, 4, k[2], [o for j, o in enumerate(k[43:75], 43) if not (own(o) == "cloth" and (j-50)//4 % 2)]); K.add(2, 4, k[:2], k[3:43]); [place(o, (0, 0, LIFT)) for o in k[77:]]; K.add(4, 4, k[75:], stair(120, 2.16, R, 81), stair(300, 2.42, R, 91)); K.add(1, 1, yard_keep(random.Random(51)), yard(random.Random(52)))
    Q = random.Random(61); up = [cornice(.86, 1.455, .06, .05, 3, Q), poly_wall(.84, .81, 1.50, 2.02, 2, 3, seed=122, depth=.03, bevel=.015, lo=True, **M)]
    for j in range(6):
        a = 60*j+30; d = .822*AP+.03; up += [fit(up[1], lit(.13, .28, .024), hx(d, a, 1.64)+hx(s*.22, a-90), hx(1, a), .13, .28, .024) for s in (-1, 1)]; up.append(at_ang(cloth(.15, .36, emblem=False, seed=j, point=.05, fold=.012), d+.01, a, 2.0))
    up += [shingled(1.04, 2.02, .98, 6, 6, .19, 1.25, 9, rw=.06), held(finial(3.0, 1.7))]+pole((0, 0, 3.0), .72, .024); K.add(2, 2, up)
    K.add(3, 3, roof(.52, 2.90, .92, 6, 5, .165, 1.3, seed=43, rw=.050, chip=.14, th=.018), held(lathe([(r, 3.79+z) for r, z in ((.075, -.03), (.10, .02), (.052, .06), (.030, .085), (.074, .135), (.03, .19), (.02, .30))], color="gold", sides=8, bevel=0, kind="metal")), pole((0, 0, 3.9), .66, .02))
    # what grows and cracks
    sk = Skin([o for o in walls+G if own(o) in ("flat_wall", "ring_wall")]+[t[1] for t in tw]); c1 = hx(RW, 60); at = lambda a, z, c: sk.at(a, z, (c.x, c.y)); g, w = [], []
    w += [ivy(sk, [(14, .06), (6, .40), (16, .74), (8, .97)], 84, .092, .185, 4, "63ab3e", at=(c1.x, c1.y)), ivy(sk, [(-20, .06), (-14, .30), (-24, .52)], 30, .085, .11, 5, "63ab3e", at=(c1.x, c1.y))]; r1 = c1+hx(.52, -4); g.append(fern((r1.x, r1.y, .02), .20, 7, .13, seed=5))
    for i in (0, 2, 3, 4, 5):
        d = RW*AP; an = 60*i+30; n = hx(1, an); u = hx(1, an+90)
        for x in (R.uniform(-.38, -.22), R.uniform(.22, .38)): p = n*(d+R.uniform(.20, .24))+u*x; g.append(tuft((p.x, p.y, 0), R.uniform(.10, .15), 5, .035, seed=R.random()))
    for i in range(6):
        c = hx(RW, 60*i); q = c+hx(.53, 60*i+R.choice((-1, 1))*R.uniform(98, 112)); g.append(tuft((q.x, q.y, 0), .14, 6, seed=R.random())); w.append(fissure(sk, at(60*i+(24 if i < 2 else 0)+R.uniform(-6, 6), .74, c), (.1, 0, -1), .36, .018, R.random()))
        for e in (R.uniform(-52, -30), R.uniform(12, 44)): n = hx(1, 60*i+e); g.append(cushion(c+n*.458+UP*.085, R.uniform(.24, .34), .070, .050, 60*i+e, R.random()))
        for e in (-1, 1):
            if (i, e) in ((1, 1), (2, -1)): continue
            g.append(cushion(c+hx(.50, 60*i+e*R.uniform(94, 102)), .20, .085, .05, 60*i+e*98, R.random()))
    for s in (-1, 1): g += [tuft((s*.56, 2.33, 0), .15, 6, seed=s+3), cushion(V((s*.62, 2.12, .0)), .22, .10, .05, 90, s+5)]
    K.add(1, 4, g); K.add(2, 4, w)
    # flags: the largest on the keep, in one wind; at rank 4 the star takes its place
    WIND = CP.WIND; K.fly(1, 1, (0, 0, 2.72), l=.92, h=.36, ang=WIND); K.fly(2, 2, (0, 0, 3.56), l=.80, h=.31, ang=WIND); K.fly(3, 3, (0, 0, 4.40), l=.80, h=.31, ang=WIND)
    for i in CP.FLAGS: c = hx(RW, 60*i); z = zt[i]+1.59; K.add(3, 4, cyl(.017, .60, (c.x, c.y, z), "gold", sides=5, bevel=0, kind="metal"), held(ball(.032, (c.x, c.y, z+.62), "gold", detail=1, kind="metal"))); K.fly(3, 4, (c.x, c.y, z+.43), ang=WIND)
    crown(K, zt, R)
    base = K.finish("Castle"); T = 1.6
    s = [o for r in (0, 90) for o in (place(star(.47, .165, .066, color=GM, color2=GT, kind="vc", R2=.37), rot=(0, 0, r)), place(star(.365, .115, .115, color="gold", kind="glow_window", R2=.285), rot=(0, 0, r)))]+[spare(torus(.36, .026, color=GT, rot=(90, 0, 0), seg=18, sides=4, kind="vc"))]
    st = join(s, "Star"); place(st, (0, 0, 5.12+LIFT)); pivot(st, (0, 0, 5.12+LIFT)); parent(st, K.mesh[(4, 4)]); N = 24
    K.keys[st] = {"rot": [(T*k/N, (0, 0, 90*k/N)) for k in range(N+1)], "loc": [(T*k/8, (0, 0, .018*math.sin(2*math.pi*k/8))) for k in range(9)]}; clip("idle", T, K.keys, loop=True)
    craft.stone_color, craft.joint = was; print("NOTE castle_marshal", dict(zip(NAMES, K.tally())), "(castle.glb has 58,778)"); cells = K.ground
    if "--draft" not in sys.argv: export("towers", "castle_marshal")
    if "--noshots" not in sys.argv: pose("idle", .4); big = "--sheet" in sys.argv; side_by_side(K, "castle_marshal", cells, (30, 75), 5.6, 1.03, 2200 if big else 1300, 1303 if big else 770, samples=24 if big else 6, rows=6.6)
LIFT = .44          # how much higher than in castle.glb the lantern room and its spire stand at rank 4
def stair(a, zt, R, seed, r_=1.13):
    """castle_parts.turret with half the stones: a slender stair turret on a corner of the keep, its cap half in gold."""
    b = [round_wall(.205, .185, .1, zt, 5, 4, seed, .03, lo=True, depth=.022, bevel=.012, **M), band(.203, zt-.055, .05, 12, .032, seed=seed), ring_stones(.19, zt-.005, .05, 8, .055, seed=seed), lathe([(.236, zt+.045), (.236, zt+.29)], color=lambda p, n: mul(WHITE, .95), sides=12, bevel=0)]
    for k in range(6): b.append(at_ang(lit(.09, .16, .018, False), .234, 60*k+a+30, zt+.085))
    sk = Skin(b[:1])
    for z in (1.05, 1.62): q, n = sk.at(a-20+25*z, z+.08); b.append(fit(b[0], lit(.065, .19, .018, False), q-UP*.08, n, .065, .19, .018))
    b += [roof(.325, zt+.28, .80, 0, 6, .14, 1.42, seed=seed+2, chip=.14, bh=.055), gold_cap(.325, zt+.28, .80, 1.42), held(finial(zt+1.07, 1.25))]; c = hx(r_, a); return [place(o, (c.x, c.y, 0)) for o in b]
def crown(K, zt, R):
    """What makes the fourth rank more than the old castle: a white storey that lifts the lantern room, a great gold crown round the spire, gold leaf on every roof, a star on each tower, white arches that spring from the towers to the hall."""
    A = K.add; A(4, 4, lathe([(.462, 2.94), (.452, 2.97+LIFT)], color=lambda p, n: mul(WHITE, .97), sides=6, bevel=0), band(.50, 2.93+LIFT, .06, 6, .05, seed=9), [place(lit(.085, .27, .018, False), hx(.458*AP+.004, 60*k+30, 3.03)+hx(q*.095, 60*k+120), (0, 0, 60*k-60)) for k in range(6) for q in (-1, 1)])          # two slim lights on every side: one round thing each made a face of it
    A(4, 4, coronet(.775, 3.27+LIFT, .13, .34), gold_cap(.695, 3.38+LIFT, 1.14, 1.45, .58, 6, 0, .045)); z = 3.335+LIFT
    for k in range(6): a = 60*k+30; A(4, 4, place(ball(.046, (0, 0, 0), "sky", (1, .6, 1), 1, kind="glow_magic"), hx(.775*AP+.02, a, z), (0, 0, a-90)))
    for i in range(6):
        c = hx(RW, 60*i); rr, rh = (.475, .80) if i < 2 else (.525, .92); A(4, 4, place(gold_cap(rr, zt[i]+.46, rh, 1.38, .50, 10), (c.x, c.y, 0)))
        z = zt[i]+(1.60 if i < 2 else 1.72 if i == 4 else 2.30); A(4, 4, [spare(place(star(.19, .066, .030, color=GM, color2=GT, kind="vc", R2=.145), (c.x, c.y, z), (0, 0, r))) for r in (0, 90)])
    for i in (0, 1, 3, 4):
        mb = MB(); n = 7; z0 = zt[i]+.10; P = []; o = hx(1, 60*i); s = V((-o.y, o.x, 0))*.062
        for j in range(n+1): t = j/n; P.append(o*(1.60-.80*t)+UP*(z0+(2.10-z0)*math.sin(t*math.pi/2)**.9))
        for j, (a, b) in enumerate(zip(P, P[1:])):
            c = CP.stone_color(WHITE, R); d = UP*.105; e = d*(1.8 if j == n-1 else 1.0)
            mb.face((a-s, a+s, b+s, b-s), mix(mul(c, 1.05), "snow", .5), UP); mb.face((a-s-d, a+s-d, b+s-e, b-s-e), mul(c, .6), -UP); [mb.face((a+s*q-d, b+s*q-e, b+s*q, a+s*q), [mul(c, .8), mul(c, .8), c, c], s*q) for q in (1, -1)]; [mb.face((a+s*q*1.02-UP*.018, b+s*q*1.02-UP*.018, b+s*q*1.02+UP*.012, a+s*q*1.02+UP*.012), GM, s*q) for q in (1, -1)]
        A(4, 4, mb.obj(name="arch"))
# ================================================================ the ally's house
def quoins(P0, P1, z0, z1, rows, bw, seed, c=WHITE, low="cfc6b4", depth=.03, bevel=.016, gap=.006):
    """craft.ring_wall for short sides: there the two corner stones meet, now left, now right of the middle, and no sliver is left between them."""
    R = rng(seed); N = len(P0); mb = MB(); Z = lambda k, z: V((*P0[k % N], 0)).lerp(V((*P1[k % N], 0)), (z-z0)/(z1-z0))+UP*z; D = [(V((*P0[(k+1) % N], 0))-V((*P0[k], 0))).normalized() for k in range(N)]; O = [d.cross(UP) for d in D]
    hs = [(1.15-.3*i/max(1, rows-1))*R.uniform(.9, 1.1) for i in range(rows)]; z = z0
    for i in range(rows):
        zb = z+hs[i]*(z1-z0)/sum(hs); tint = lambda: CP.stone_color(c, R, .5+.8*i/max(1, rows-1), low); A, B = [], []
        for k in range(N):
            L = (Z(k+1, z)-Z(k, z)).length; e = (.60 if (i+k) % 2 else .40)+R.uniform(-.03, .03); q = bw*(.5 if (i+k) % 2 else .95)*R.uniform(.92, 1.08); A.append(L*e if L < 1.6*bw else q); B.append(L*(1-e) if L < 1.6*bw else q)
        for k in range(N):
            ll, lr = B[k-1], A[k]; T = math.tan(math.acos(max(-1, min(1, D[k-1].dot(D[k]))))/2)*.55
            def F(x, y, d, k=k, ll=ll, lr=lr, T=T, z=z): x -= ll; q = d*T; return Z(k, z+y)+(D[k]*(x-q*(1-x/lr))+O[k]*d if x >= 0 else D[k-1]*(x+q*(1+x/ll))+O[k-1]*d)
            stone(mb, F, chipped(ll+lr, zb-z, .24, R, gap), depth*1.12, tint(), bevel, R, True, .1, cuts=[ll-.004, ll+.004])
            a0, a1, b0, b1 = Z(k, z)+D[k]*A[k], Z(k+1, z)-D[k]*B[k], Z(k, zb)+D[k]*A[k], Z(k+1, zb)-D[k]*B[k]; w = (a1-a0).length; m = max(1, round(w/bw))
            if w > .03: [block(mb, a0.lerp(a1, j/m), a0.lerp(a1, (j+1)/m), b0.lerp(b1, (j+1)/m), b0.lerp(b1, j/m), depth, tint(), .3, bevel, gap, R, True) for j in range(m)]
        z = zb
    for k in range(N): mb.face([Z(q, y)*1-O[k]*.010 for q, y in ((k, z0), (k+1, z0), (k+1, z1), (k, z1))], CP.joint(c), O[k])
    mb.face([Z(k, z1-.004) for k in range(N)], mul(CP.joint(c), 1.1), UP); return mb.obj(name="ring_wall")
def six(r0, r1, *a): return quoins([hx(r0, 60*k)[:2] for k in range(6)], [hx(r1, 60*k)[:2] for k in range(6)], *a)
def four(w, l, x, *a): P = [(x+p*w/2, q*l/2) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; return quoins(P, P, *a)
SKEW = 30          # the hall lies along the line between its two hexagons
def seat():
    """The knights' hall: a hall with crossing gables fills one hexagon, a six-sided tower the other. Level 1 lies under shingles beside a stump with a flag, 2 has the tower, 3 the blue roofs, 4 a lantern room with a crown and the star."""
    import footing, shapes
    was = craft.stone_color, craft.joint; cells = [V((*c, 0)) for c in shapes.centres("seat_marshal")]; K = Ranks(reach=.7, ao=.46, ground=cells); R = random.Random(8); X, Y, TX = .80, .46, -.866; D = footing.TOP-.02
    def under(x, y): a = math.radians(-SKEW); u, v = x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a); return -.3 < u < 1.5 and abs(v) < .42 or abs(u-.866) < .26 and abs(v) < .72 or math.hypot(u-TX, v) < .60
    foot = footing.pave("seat_marshal", hide=under); craft.stone_color, craft.joint = CP.stone_color, CP.joint; T_ = lambda L: [place(o, (TX, 0, 0)) for o in L]
    # the hall, 1.75 long, and the crossing bay with the door
    hall = four(1.76, 2*Y, X-.08, D, .74, 3, .46, 2); bay = four(.62, 1.56, .866, D, .74, 3, .46, 3); K.add(1, 4, hall, bay, at_ang(door(.25, .44, OAK, 5, False, WHITE, True), .80, 90, D, (.866, 0)))
    for x in (.16, 1.40): K.add(1, 4, [fit(hall, lit(.12, .27, .02), V((x, q*(Y+.028), .30)), V((0, q, 0)), .12, .27, .02) for q in (-1, 1)])
    K.add(1, 4, fit(bay, tall_window(.17, .40, 1), V((.866, -.805, .24)), V((0, -1, 0)), .17, .40, .024))
    def roofs(a, b, colors, end, gable, timber): L = [gable_roof(2*Y, 1.76, .74, .62, 3, .32, .07, 4, colors, end, gable=gable, timber=timber, fin=False), gable_roof(.62, 1.56, .74, .50, 3, .32, .07, 5, colors, end, gable=gable, timber=timber, fin=False)]; place(L[1], (0, 0, 0), (0, 0, 90)); place(L[0], (X-.08, 0, 0)); place(L[1], (.866, 0, 0)); K.add(a, b, [brown(o) for o in L] if a == 1 else L)
    roofs(1, 2, BROWN, "wood", "plaster", OAKD); roofs(3, 4, CP.ROOF, "gold", "f9eedb", GL)
    K.add(1, 3, [at_ang(o, X+.80+.036, 0, .26) for o in [tall_window(.19, .42, 1)]]); K.add(1, 4, [place(o, (.866, 0, 0)) for o in [at_ang(o, .815, 90, .885) for o in shield(.16)]])
    K.add(4, 4, at_ang(CP.great_window(.32, .56, 3), X+.80+.03, 0, .30))
    # the tower: a stump with a breastwork, then a storey with teeth, then its blue hat, then the lantern room
    K.add(1, 4, T_([cornice(.74, D-.02, .09, .05, 2, R, "e6decf"), six(.70, .66, D+.05, .78, 3, 1, 11)]))
    K.add(1, 1, T_([lathe([(.60, .74), (.60, .79)], color=lambda p, n: mul(OAKL, 1 if n.z > .5 else .6), sides=6, bevel=0), staves(.66, .72, .93, 20, R)]+tent(.46, .92, .34, (0, 0, .79))+pole((0, 0, 1.70), .60, .022)))
    st = six(.665, .625, .78, 1.52, 3, 1, 12); up = [st]
    for k in range(6):
        a = 60*k+30
        if k != 0: up.append(fit(st, lit(.12, .29, .02), hx(.645*AP+.03, a, 1.02), hx(1, a), .12, .29, .02))
    K.add(2, 4, T_(up)); K.add(2, 4, T_([cornice(.63, 1.55, .07, .09, 2, R)]))
    K.add(2, 2, T_([lathe([(.66, 1.60), (.66, 1.625)], color="e4dac6", sides=6, bevel=0)]+[at_ang(tooth(.17, .10, .17, R), .585, 60*k+30*q, 1.62) for k in range(6) for q in (0, 1)]+[place(o, (.06, -.31, 0)) for o in (lathe([(.03, 1.62), (.03, 1.76), (.10, 1.79), (.13, 1.90)], color="iron", sides=7, bevel=0, kind="metal"), lathe([(.11, 1.87), (.075, 1.98), (0, 2.12)], color="gold", sides=6, bevel=0, kind="glow_fire"))]+pole((0, 0, 1.62), .95, .024)))
    K.add(2, 4, T_([at_ang(cloth(.30, .60, seed=4, point=.09), .655*AP+.04, 90, 1.46)]+[at_ang(o, .645*AP+.02, 270, 1.22) for o in shield(.34)]))
    K.add(3, 3, T_([hat(.80, 1.63, 1.02, 5, .26, 1.3, seed=6), held(finial(2.62, 1.5))]+pole((0, 0, 2.66), .52, .018))); K.add(3, 4, T_([band(.655, 1.44, .06, 6, .04, seed=2)]))
    # level 4
    L = [lathe([(.515, 1.84), (.500, 2.55)], color=lambda p, n: mul(WHITE, .94), sides=6, bevel=0), hat(.80, 1.63, .26, 2, .38, 1.0, .52, 6), band(.52, 1.885, .05, 6, .04), coronet(.72, 2.45, .10, .26)]
    for k in range(6): L += [at_ang(tall_window(.27, .50, 1), .506*AP+.006, 60*k+30, 1.96)]
    L += [hat(.66, 2.54, 1.12, 4, .46, 1.4, seed=7), gold_cap(.66, 2.54, 1.12, 1.4, .58, 6, 0, .040)]; K.add(4, 4, T_(L), place(leaf(2*Y, 1.76, .74, .62), (X-.08, 0, 0)), place(leaf(.62, 1.56, .74, .50, 6), (.866, 0, 0), (0, 0, 90)))
    for (a, b), L in K.g.items():
        for o in L: place(o, rot=(0, 0, SKEW))
    p = lambda x, y, z: V((x*math.cos(math.radians(SKEW)), x*math.sin(math.radians(SKEW)), z)); w = CP.WIND; K.fly(1, 1, p(TX, 0, 2.14), l=.60, h=.26, ang=w); K.fly(2, 2, p(TX, 0, 2.38), l=.56, h=.24, ang=w); K.fly(3, 3, p(TX, 0, 3.0), l=.50, h=.22, ang=w)
    K.add(4, 4, [place(o, p(X+.80, 0, 0)) for o in pole((0, 0, 1.36), .56, .018)]); K.fly(4, 4, p(X+.80, 0, 1.78), l=.46, h=.20, ang=w); foot.name = "Foot"
    base = K.finish("Seat", foot=foot, big=.03); T = 1.6; at = p(TX, 0, 3.90); s = join([o for r in (0, 90) for o in (place(star(.27, .095, .04, color=GM, color2=GT, kind="vc", R2=.21), rot=(0, 0, r)), place(star(.21, .066, .066, color="gold", kind="glow_window", R2=.165), rot=(0, 0, r)))], "Star"); place(s, at); pivot(s, at); parent(s, K.mesh[(4, 4)])
    parent(foot, base); K.keys[s] = {"rot": [(T*k/24, (0, 0, 90*k/24)) for k in range(25)], "loc": [(T*k/8, (0, 0, .014*math.sin(2*math.pi*k/8))) for k in range(9)]}; clip("idle", T, K.keys, loop=True)
    craft.stone_color, craft.joint = was; print("NOTE seat_marshal, levels 1 to 4:", K.tally(), "triangles, 7,000 at most; Foot", tri(foot))
    if "--draft" not in sys.argv: export("towers", "seat_marshal")
    if "--noshots" not in sys.argv: pose("idle", .4); big = "--sheet" in sys.argv; side_by_side(K, "seat_marshal", cells, (110, 330), 4.0, 1.15, 1900 if big else 1200, 1130 if big else 700, samples=24 if big else 6, rows=4.4)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), ["castle", "seat"])
    for n in only: RND.seed(7); reset(); globals()[n]()
