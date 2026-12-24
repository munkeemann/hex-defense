"""What each choice adds to a tower of the Humans (Ups.STEPS): python art/build.py trim_b.py --only=trebuchet,spire,cannon,bastion,cathedral,colossus  -> game/assets/upgrades/<tower>.glb
Made on the finished tower (game/assets/towers/<tower>.glb), only the parts are written. A part is called
    A1 .. B3             it stands with the building
    HA1                  it turns with the Head
    A1_Hammer            it hangs on the tower's own part "Hammer" and moves with it (tower.gd: ride); like all others it is written at its place in the resting model
Pictures:  python art/build.py trim_b.py --board=spire [--sets=A1,B1,A1+A2+A3] [--yaw=0] [--pitch=52] [--near=1.0] [--anim=fire@.3] [--turn=0]  -> art/shots/t_spire_<set>.png, what the .glb holds on the tower as the game's camera sees it"""
import sys, os, json, mathutils; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
import shapes
ARG = {a[2:].split("=", 1)[0]: a.split("=", 1)[1] if "=" in a else "1" for a in sys.argv if a.startswith("--")}
TOWERS = dict(trebuchet="hook", spire="propeller", cannon="zigzag", bastion="crescent", cathedral="cross", colossus="flower"); TOP = .16
OB = lambda n: bpy.data.objects[n]; pol = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
# ================================================================ the tower as it stands, the parts on it
def bring(path, clip_="fire", t=0.0):
    """A .glb with the kit's paints, in the pose of the first moment of `clip_`; returns its objects by name."""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new = [o for o in bpy.data.objects if o not in old]
    for o in new:
        if o.type == "MESH":
            if o.data.color_attributes: o.data.color_attributes[0].name = "Col"
            for i, m in enumerate(o.data.materials): o.data.materials[i] = mat(m.name.split(".")[0] if m else "vc")
        if o.animation_data:
            o.animation_data.action = None; has = {tr.name.split(".")[0] for tr in o.animation_data.nla_tracks}
            for tr in o.animation_data.nla_tracks: tr.mute = tr.name.split(".")[0] != (clip_ if clip_ in has else "idle")
    bpy.context.scene.frame_set(round(t*FPS)); bpy.context.view_layer.update(); return {o.name: o for o in new}
def tower(name): return bring(os.path.join(ASSETS, "towers", name+".glb"))
def rest(name, n):
    """Where the part `n` stands in the file of the tower before any movement (that is what the game measures from)."""
    b = open(os.path.join(ASSETS, "towers", name+".glb"), "rb").read(); N = json.loads(b[20:20+int.from_bytes(b[12:16], "little")])["nodes"]; up = {c: i for i, q in enumerate(N) for c in q.get("children", [])}; i = next(i for i, q in enumerate(N) if q.get("name") == n); M = Matrix()
    while i is not None:
        q = N[i]; a = q.get("rotation", (0, 0, 0, 1)); M = (Matrix(q["matrix"] and [q["matrix"][k::4] for k in range(4)]) if "matrix" in q else Matrix.LocRotScale(V(q.get("translation", (0, 0, 0))), mathutils.Quaternion((a[3], a[0], a[1], a[2])), V(q.get("scale", (1, 1, 1))))) @ M; i = up.get(i)
    C = Matrix.Rotation(math.radians(90), 4, "X"); assert abs(M.determinant()) > 1e-6, n; return C @ M @ C.inverted()          # y up in the file, z up here
PARTS = {}
def part(key, objs, to=None):
    """Keeps what was built at its place in the world as part `key`; to = the tower's own part it moves with."""
    n = "H"+key if to == "Head" else key+("_"+to if to else ""); o = join(objs, n); PARTS[n] = (o, to); return o
def finish(name):
    """Contact shade from the tower and from the part itself, then only the parts go into the file."""
    dg = bpy.context.evaluated_depsgraph_get(); mine = {o for o, _ in PARTS.values()}; TV, TF = [], []
    def take(o, V_, F_): n = len(V_); V_ += [o.matrix_world @ v.co for v in o.data.vertices]; F_ += [[n+i for i in p.vertices] for p in o.data.polygons]
    for o in bpy.context.scene.objects:
        if o.type == "MESH" and o not in mine: take(o, TV, TF)
    R = random.Random(1); dirs = []
    while len(dirs) < 28:
        d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))
        if .1 < d.length < 1: dirs.append(d.normalized())
    whole = BVHTree.FromPolygons(TV, TF)
    for n, (o, to) in PARTS.items():
        o.data.set_sharp_from_angle(angle=math.radians(38)); PV, PF = [], []; take(o, PV, PF); own = BVHTree.FromPolygons(PV, PF); me = o.data; la = me.color_attributes["Col"].data if "Col" in me.color_attributes else None; cache = {}
        keep = [d.value for d in me.attributes["spare"].data] if "spare" in me.attributes else None
        for p in me.polygons if la else []:
            if me.materials[p.material_index].name.startswith("glow_"): continue
            for li in p.loop_indices:
                vi = me.loops[li].vertex_index; k = (vi, *(round(q, 1) for q in p.normal)); a = cache.get(k)
                if a is None:
                    pos = me.vertices[vi].co.lerp(p.center, .06)+p.normal*.008; hit = w = 0
                    for d in dirs:
                        d = d if d.dot(p.normal) > 0 else -d; q = d.dot(p.normal); w += q; h = [x[3] for x in (own.ray_cast(pos, d, .7), whole.ray_cast(pos, d, .7)) if x[0] is not None]
                        if h: hit += q*(1-min(h)/.7)
                    a = 1-.5*min(1, 1.5*hit/w); cache[k] = a
                if keep and keep[p.index]: a = 1-(1-a)*.3
                c = la[li].color; la[li].color = (c[0]*(a+.05*(1-a)), c[1]*a, c[2]*(a+.10*(1-a)), 1)
        if "spare" in me.attributes: me.attributes.remove(me.attributes["spare"])
    for n, (o, to) in PARTS.items():
        if to: o.data.transform(rest(name, to) @ OB(to).matrix_world.inverted())          # built in the first moment of the blow, written for the model at rest
    print("NOTE", name, {n: sum(len(p.vertices)-2 for p in o.data.polygons) for n, (o, _) in PARTS.items()})
    for o in list(bpy.context.scene.objects):
        if o not in mine: bpy.data.objects.remove(o)
    export("upgrades", name)
# ================================================================ pictures
SETS = "A1,B1,A2,B2,A3,B3,A1+A2+A3,B1+B2+B3"
VIEW = dict(trebuchet=(0, .1, 1.1, 8.6), spire=(0, .3, 1.9, 7.6), cannon=(0, 0, 1.0, 8.2), bastion=(0, .1, 1.3, 7.2), cathedral=(0, .2, 1.6, 9.8), colossus=(0, .3, 2.2, 8.4))
def board(name):
    sets = ARG.get("sets", SETS).split(","); clip_, t = (ARG.get("anim", "fire@0")).split("@")
    for one in sets:
        reset(); [mat(k) for k in ["vc", "metal"]+["glow_"+g for g in GLOW]]; T = tower(name) if t == "0" else bring(os.path.join(ASSETS, "towers", name+".glb"), clip_, float(t)); picks = [] if one[0] == "L" else one.split("+"); lvl = int(one[1]) if one[0] == "L" else max(int(p[1]) for p in picks)
        def off(o): o.hide_render = True; [off(c) for c in o.children]
        for n, o in T.items():
            if n == "Lv2" and lvl < 2 or n == "Lv3" and lvl < 3: off(o)
        P = bring(os.path.join(ASSETS, "upgrades", name+".glb")) if picks else {}
        for n, o in P.items():
            k = n.split("_")[0]
            if k.lstrip("H") not in picks: o.hide_render = True; continue
            if "_" in n: h = n.split("_")[1]; o.parent = T[h]; o.matrix_parent_inverse = rest(name, h).inverted()
        turn = float(ARG.get("turn", 0))
        if turn and "Head" in T:          # the weapon looks aside: nothing may be in its way
            h = T["Head"]; at = h.matrix_world.translation.copy(); s = empty("swing"); s.parent = h.parent; s.location = h.location; s.rotation_euler.z = math.radians(turn); h.parent = s; h.location = (0, 0, 0); m = Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation(-at)
            for n, o in P.items():
                if n[0] == "H": o.matrix_world = m @ o.matrix_world
        bpy.context.view_layer.update(); C = shapes.centres(TOWERS[name])
        g = [lathe([(.97, -.6), (.985, -.03), (.955, 0)], (C[0][0]+1.5*q, C[0][1]-3**.5*(r+.5*q), 0), lambda c, n, k=(q*7+r*13) % 5: mix(mul("grass", .84+.05*k), "grass_light", .25) if n.z > .5 else (mul("grass", .55) if c.z > -.1 else mul("soil", .8)), 6, bevel=0) for q in range(-6, 7) for r in range(-7, 8) if abs(q+r) < 9]; join(g, "land")
        x, y, z, span = VIEW[name]; near = float(ARG.get("near", 1)); x, y, z = (float(a) for a in ARG["at"].split(",")) if "at" in ARG else (x, y, z); bpy.context.scene.world = None
        shot("t_%s_%s%s" % (name, one.replace("+", ""), ARG.get("as", "")), (x, y, z), span/near*1.45, float(ARG.get("yaw", 0)), float(ARG.get("pitch", 52)), (640, 600), ground=False)
    print("OK board", name)
def check(name):
    """What cuts through what, at rest, through the whole blow, and with the weapon turned: parts of different steps, and each part against the moving pieces of the tower it does not hang on."""
    seen = {}; path = os.path.join(ASSETS, "towers", name+".glb")
    for clip_ in ("idle", "fire"):
        for k in range(0, 13):
            reset(); T = bring(path, clip_, k/8); P = bring(os.path.join(ASSETS, "upgrades", name+".glb")); H = {}
            for n, o in P.items():
                if n[0] == "H": h = "Head"
                elif "_" in n: h = n.split("_")[1]
                else: continue
                H[n] = h; o.parent = T[h]; o.matrix_parent_inverse = rest(name, h).inverted()
            bpy.context.view_layer.update()
            def under(o, a): return o is not None and (o is a or under(o.parent, a))
            for turn in ((0, 45, 90, 180, 270, 315) if "Head" in T and k in (0, 3) else (0,)):
                B = {}; HD = [q for m, q in T.items() if m in ("Head", "Head2", "Head3", "Head4")]
                for o in list(T.values())+list(P.values()):
                    if o.type != "MESH" or not o.data.polygons: continue
                    h = next((q for q in HD if under(o, q)), None); at = h.matrix_world.translation if h else V(); M = (Matrix.Translation(at) @ Matrix.Rotation(math.radians(turn), 4, "Z") @ Matrix.Translation(-at) if turn and h else Matrix()) @ o.matrix_world
                    if abs(M.determinant()) > 1e-7: B[o] = BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [list(q.vertices) for q in o.data.polygons])
                for n, o in P.items():
                    if o not in B: continue
                    a = n.lstrip("H").split("_")[0]
                    for m, q in P.items():
                        b = m.lstrip("H").split("_")[0]
                        if q in B and a[1] < b[1]: c = len(B[o].overlap(B[q])); seen.setdefault((n, m), {})[(clip_, k, turn)] = c
                    for m, q in T.items():
                        if q not in B or n in H and under(q, T[H[n]]): continue
                        c = len(B[o].overlap(B[q])); seen.setdefault((n, "tower "+m), {})[(clip_, k, turn)] = c
    for (n, m), d in sorted(seen.items()):
        if m.startswith("tower"):
            r0 = d.get(("idle", 0, 0), 0); w = max(d, key=d.get)
            if d[w] > r0+2: print("NOTE", name, n, "x", m, "rest", r0, "worst", d[w], w)
            elif r0: print("NOTE", name, n, "touches", m, r0)
        elif max(d.values()): w = max(d, key=d.get); print("NOTE", name, n, "X", m, "worst", d[w], w, "in", sum(c > 0 for c in d.values()), "of", len(d))
    print("OK check", name)
# ================================================================ what several of them share
def ray(names, p, d, far=9):
    """Where a ray meets the tower's own parts: (point, outward), so that a part sits on what is there."""
    V_, F_ = [], []
    for n in names:
        o = OB(n); k = len(V_); V_ += [o.matrix_world @ v.co for v in o.data.vertices]; F_ += [[k+i for i in q.vertices] for q in o.data.polygons]
    h = BVHTree.FromPolygons(V_, F_).ray_cast(V(p), V(d).normalized(), far); assert h[0] is not None, (names, p, d); return h[0], h[1]
def floor(names, x, y, z=6): return ray(names, (x, y, z), (0, 0, -1))[0].z
def gbox(size, loc, rot=(0, 0, 0), c=GOLD, ch=.012, taper=1.0): return cbox(size, loc, c, rot, ch, taper, "metal")
def rod(p, q, r=.02, c=GOLD, sides=6, r2=None, kind="metal"): return tube([p, q], [r, r if r2 is None else r2], c, sides, kind)
def turned(prof, loc=(0, 0, 0), c=GOLD, sides=8, rot=(0, 0, 0), kind="metal", spin=0.0): return lathe(prof, loc, c, sides, rot, 0, kind, spin)
def rock(r, at, seed=1, c="b9a88f", sq=(1, .95, .85), cuts=14, detail=2):
    """A rough boulder with broad knocked planes, lighter on top."""
    R = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=r); D = []
    while len(D) < cuts:
        d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))
        if .2 < d.length < 1: D.append(d.normalized())
    for v in bm.verts:
        for d in D: v.co -= d*max(0, v.co.dot(d)-r*.74)
        v.co = V((v.co.x*sq[0], v.co.y*sq[1], v.co.z*sq[2]))
    o = new_obj("rock", bm, lambda p, n: mul(c, .82+.34*max(0, n.z)+.08*n.x)); return place(o, at, (R.uniform(-20, 20), R.uniform(-20, 20), R.uniform(0, 360)))
def flame(at, h=.4, w=.1, n=3, seed=1, out="glow_fire", core="glow_eye", d=(0, 0, 1), color=None):
    """A tall tongue and a few short brighter ones round it."""
    R = random.Random(seed); at = V(at); d = V(d).normalized(); s = d.cross(V((0, 1, .01))).normalized(); u = d.cross(s); O = []
    for i in range(n+1):
        a = 2*math.pi*i/n+R.uniform(-.4, .4); q = (s*math.cos(a)+u*math.sin(a))*(w*.8 if i < n else 0); l = h*(R.uniform(.5, .72) if i < n else 1); b = (s*R.uniform(-1, 1)+u*R.uniform(-1, 1))*l*.16; k = (.62, .8, .4) if i == n else (.42, .46, .22)
        O.append(tube([at+q, at+q*1.4+d*l*.3+b, at+q*1.25+d*l*.65-b*.6, at+q*1.1+d*l+b], [w*x for x in k]+[0], color or "gold", 5, out if i == n else core))
    return O
def band(P, r, at, c="iron", w=.04, n=(0, 0, 1), seg=14, t=.018): return aim(turned([(r-.02, -w/2), (r+t, -w/2), (r+t, w/2), (r-.02, w/2)], c=c, sides=seg), V(at), V(n))
def spike(p, d, r=.04, l=.12, c="steel", sides=5): return aim(turned([(r, 0), (0, l)], c=c, sides=sides), V(p), V(d))
# ================================================================ trebuchet: weight and sling move, the middle row must stay free for them
def heart(n):
    "The middle of the stone in the sling (Load) or on the hoist."
    o = OB(n); P = [o.matrix_world @ v.co for v in o.data.vertices]; mid = lambda i: (min(p[i] for p in P)+max(p[i] for p in P))/2; return V((mid(0), mid(1), max(p.z for p in P)-.265 if n == "Load" else mid(2)))
def trebuchet():
    F = ["Frame", "Foot"]; X = -.375
    z = floor(["Foot"], X, 2.45); O = []          # the sled lies between the rails, beyond the swing of the weight
    for s in (-1, 1): O += [beam((X+s*.24, 1.98, z+.05), (X+s*.24, 2.92, z+.05), .07, .09, "wood_dark", rings=False), ]
    O += [cbox((.62, .10, .05), (X, y, z+.09), "wood", ch=0) for y in (2.10, 2.46, 2.80)]
    O += [rock(.37, (X-.03, 2.27, z+.38), 3), rock(.27, (X+.06, 2.76, z+.30), 8, "ab9a82")]
    part("A1", O)
    for n in ("Load", "Hoist"): part("A1", [rock(.43, heart(n), 5 if n == "Load" else 9, sq=(.92, 1, .95))], n)          # and the stone in the sling and the one on the hoist are as large
    L = OB("Weight"); O = []          # a second tier on the counterweight, one half on either side of the arm
    for s in (-1, 1):
        x = X+s*.265; O.append(cbox((.23, .82, .44), (x, 1.39, 3.00), mul("iron", 1.15), ch=.03, kind="metal"))
        for y in (1.10, 1.68): O += [gbox((.27, .09, .48), (x, y, 2.99))]
        O.append(gbox((.09, .16, .12), (x, 1.39, 3.42), c=mul("iron", 1.5)))
    part("B1", O, "Weight")
    O = []; y = .07                    # the fork: two stout posts that hold the arm close, the arm leaves upwards
    for s in (-1, 1):
        x0, x1 = X+s*.34, X+s*.27; t = V((X+s*.40, y-.10, 2.56)); O += [beam((x0, y, .30), (x1, y, 1.98), .13, .13, "wood_light", rings=False), rod((x1, y, 1.92), t, .085, "royal", 8, .075, "vc"), turned([(.0, -.05), (.115, -.02), (.115, .04), (0, .20)], t, sides=8)]
        for f in (.12, .55): O.append(band(None, .085, V((x1, y, 1.92)).lerp(t, f), GOLD, .07, t-V((x1, y, 1.92)), 8, .025))
        O.append(lash((x0-(x0-x1)*.75, y, 1.55), (0, 0, 1), .095, 3, .035))
    O += [beam((X-.33, y, 1.02), (X+.33, y, 1.02), .10, .10, "wood_light", rings=False)]
    part("A2", O)
    x, y = .70, -2.22; z = floor(F, x, y)-.05; c = V((x, y, 1.46)); O = [turned([(.20, 0), (.17, .10), (.05, .18), (.05, c.z-z-.42), (.10, c.z-z-.36), (.04, c.z-z-.30)], (x, y, z)), ball(.17, c, "royal", detail=2, kind="metal")]          # clear of the hoist, which swings to the other side
    for R_, rot in ((.36, (90, 0, 25)), (.335, (62, 0, -50)), (.31, (14, 12, 0))): O.append(torus(R_, .036, c, "f0b93a", rot, 18, 4, "vc"))
    d = V((.25, .35, .9)).normalized(); O += [rod(c-d*.46, c+d*.44, .022), aim(turned([(.07, 0), (0, .16)], c="f0b93a", sides=4), c+d*.42, d), place(star(.09, .03, .03), c-d*.50)]
    part("B2", O)
    for key in ("A3", "B3"):
        for n in ("Load", "Hoist"):
            c = heart(n); r = .385; O = []
            if key == "A3":          # a stone of sunfire: molten gold with a crust of dark plates
                O.append(ball(r+.01, c, "gold", detail=2, kind="glow_fire")); R = random.Random(4); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); mb = MB()
                for f in list(bm.faces):
                    if R.random() < .30: continue          # here the crust has fallen off
                    m = f.calc_center_median(); k = r+R.uniform(.03, .07); A = [c+(m+(v.co-m)*.80).normalized()*k for v in f.verts]; cc = mul("a4541c", R.uniform(.7, 1.1)); mb.face(A, [mix(cc, "f0a83a", .55), cc, cc], m)
                    for a, b in zip(A, A[1:]+A[:1]): mb.face((a, b, c+(b-c)*.88, c+(a-c)*.88), mul(cc, .5), (a+b)/2-c-m*r)
                bm.free(); O.append(mb.obj())
                O += flame(c+UP*(r-.02), .30, .10, 3, 3, "glow_fire", "glow_eye")
            else:
                for a in ((0, 0, 1), (1, 0, .25), (.2, 1, 0)): O.append(band(None, r+.012, c, mul("iron", 1.1), .06, a, 12, .03))
                for d in ((1, 1, 1), (-1, 1, 1), (1, -1, 1), (-1, -1, 1), (0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)): d = V(d).normalized(); O.append(spike(c+d*(r+.01), d, .055, .12, "steel"))
            part(key, O, n)
# ================================================================ spire
def spire():
    O = []
    for i in range(3):          # large crystals that ride round the point with the small ones
        p = pol(1.06, 60+120*i, 4.02); O += [gem(.15, .74, p, 6), turned([(.17, -.03), (.185, .0), (.17, .03)], p-UP*.02, sides=6), turned([(0, -.10), (.045, 0), (0, .16)], pol(1.06, 60+120*i, 4.52), sides=5)]
        O += [rod(p+pol(.165, a), p+pol(.10, a, .24), .022, GOLD, 4, .004) for a in (30, 150, 270)]
    part("A1", O, "Ring2")
    c = V((0, 0, 4.12)); A = [math.radians(-52+284*k/22) for k in range(23)]; ring_ = lambda r: [c+V((r*math.cos(a), -.18*math.sin(a), r*math.sin(a))) for a in A]          # an open ring, tipped back; the roof stands in the gap
    O = [tube(ring_(.97), [.075]*23, "f0b93a", 6), tube(ring_(.875), [.022]*23, "gold", 4, "glow_magic")]
    O += [turned([(0, -.13), (.11, 0), (0, .13)], ring_(.97)[k], "ice", 6, kind="glow_magic") for k in (0, 22)]
    for k in (5, 11, 17): p = ring_(.97)[k]; O.append(spike(p, p-c, .085, .26, mul(GOLD, 1.1), 4))
    part("B1", O, "Head")
    y = 2.36; z = floor(["Foot"], 0, y); O = [turned([(.15, 0), (.13, .08), (.05, .13), (.032, .3), (.032, 3.1), (.05, 3.13), (.02, 3.32)], (0, y, z), "c8703a", 6)]          # copper vane behind the northern stone, its cloud over the stone
    O += [rod((-.52, y, z+3.22), (.46, y, z+3.22), .022, "c8703a", 5), cprism([(.42, -.12), (.72, 0), (.42, .12)], .03, (0, y, z+3.22), "d98148", kind="metal"), cprism([(-.62, -.13), (-.40, 0), (-.62, .13), (-.74, .13), (-.56, 0), (-.74, -.13)], .03, (0, y, z+3.22), "d98148", kind="metal")]
    puff = lambda p, r, k: ball(r, p, lambda c_, n: mix("46506a", "95a3c2", .5+.5*n.z), (1.15, 1, .8), 1 if r < .2 else 2, .12, k)
    O += [puff((0, 1.72, 3.30), .30, 1), puff((-.30, 1.70, 3.24), .22, 2), puff((.31, 1.75, 3.25), .24, 3), puff((.06, 1.50, 3.20), .19, 4), puff((-.12, 1.93, 3.26), .19, 5)]
    for x, s in ((-.22, 1), (.24, -1)): O.append(cprism([(-.02*s, 0), (.09*s, 0), (.04*s, -.20), (.12*s, -.20), (-.07*s, -.66), (-.02*s, -.30), (-.10*s, -.30)], .03, (x, 1.62, 3.10), "gold", kind="glow_eye"))
    part("A2", O)
    O = []
    for s in (-1, 1):          # tall silver forks on the outer corners of the two southern stones
        b = V((s*2.06, -1.19, floor(["Foot"], s*2.06, -1.19))); t = V((-s*.866, .5, 0)); u = V((t.y, -t.x, 0)); q = lambda a, h: b+u*a+t*h*.10+UP*h
        O += [turned([(.17, 0), (.15, .09), (.06, .14)], b, "steel", 6), tube([b+UP*.1, q(0, 1.5)], [.06, .05], "d5dde8", 6, "metal"), turned([(.04, -.05), (.075, 0), (.04, .05)], q(0, 1.5), sides=6)]
        for k in (-1, 1): O.append(tube([q(0, 1.5), q(k*.22, 1.64), q(k*.26, 1.95), q(k*.20, 2.75)], [.065, .075, .065, .008], "e6edf7", 6, "metal"))
        O.append(tube([q(-.24, 1.98), q(-.09, 2.09), q(.03, 1.92), q(.24, 2.08)], [.03, .04, .04, .03], "ice", 4, "glow_magic")); O.append(tube([q(-.23, 2.36), q(-.05, 2.26), q(.07, 2.42), q(.22, 2.32)], [.028, .036, .036, .028], "ice", 4, "glow_magic"))
    part("B2", O)
    O = []
    for a in (30, 150, 270):          # three gilded balconies in the free corners between the arches, a star book open on each
        r0 = max(math.hypot(*ray(["Base"], pol(2, a+b, 1.62), -pol(1, a+b))[0][:2]) for b in (-6, 0, 6))-.05; m = lambda o: place(o, (0, 0, 0), (0, 0, a-90)); z = 1.52; B = []
        B += [cprism([(-.34, 0), (.34, 0), (.34, .07), (-.34, .07)], .46, (0, r0+.23, z), GOLD, kind="metal"), cprism([(-.12, -.26), (.12, -.26), (.26, 0), (-.26, 0)], .30, (0, r0+.15, z), "marble")]
        B += [rod((x, y_, z+.05), (x, y_, z+.24), .022, GOLD, 4) for x, y_ in ((-.31, r0+.43), (.31, r0+.43), (0, r0+.43))]+[rod((-.33, r0+.43, z+.24), (.33, r0+.43, z+.24), .025, GOLD, 4)]
        mb = MB(); P = lambda x, y_, h=0: V((x, r0+.25-y_*.8, z+.40+y_*.5+h+.10*abs(x)*(2-abs(x)*4)))
        for s in (-1, 1):
            X_ = [0, s*.13, s*.29]
            for x0, x1 in zip(X_, X_[1:]): mb.face((P(x0, -.17, .025), P(x1, -.17, .025), P(x1, .17, .025), P(x0, .17, .025)), ["f2e4bd", "fff8e2", "fff8e2", "f2e4bd"], UP); mb.face((P(x0*1.08, -.20), P(x1*1.08, -.20), P(x1*1.08, .20), P(x0*1.08, .20)), "royal", UP)
        B.append(spare(mb.obj())); B.append(gem(.055, .22, (0, r0+.22, z+.72), 4, "glow_eye")); B.append(rod((0, r0+.25, z+.05), (0, r0+.25, z+.40), .035, GOLD, 5)); O += [m(o) for o in B]
    part("A3", O)
    P, Q = [], []          # a coil of lightning down the roof
    for k in range(46):
        a = 100+k*33; z = 3.52-k*.0265; r = math.hypot(*ray(["Base"], pol(2.5, a, z), -pol(1, a))[0][:2])+.075; P.append(pol(r+(.035 if k % 2 else 0), a, z+(.03 if k % 2 else -.03)))
    O = [tube(P, [.012]+[.034]*44+[.012], "ice", 4, "glow_magic")]
    for k in (4, 12, 20, 28, 36, 43): d = V((P[k].x, P[k].y, 0)).normalized(); s = V((-d.y, d.x, 0)); O.append(tube([P[k], P[k]+d*.12+s*.05+UP*.05, P[k]+d*.17-s*.04+UP*.12, P[k]+d*.31+UP*.15], [.03, .024, .018, 0], "ice", 4, "glow_magic"))
    part("B3", O)
# ================================================================ cannon: the bear and his barrel turn and kick back
def cannon():
    G = OB("Gun"); g0 = G.matrix_world.translation.copy(); m = G.matrix_world.to_3x3().normalized(); ax = (m @ V((0, 1, 0))).normalized(); c0 = V((0, -.28, 1.42)); at = lambda y, r=0, a=90: c0+ax*(y+.28)+V((math.cos(math.radians(a)), 0, math.sin(math.radians(a))))*r
    skin = lambda y, a: (ray(["Gun"], at(y, 1.6, a), at(y)-at(y, 1.6, a))[0]-at(y)).length
    O = []; N = 25; A = [-30+240*k/(N-1) for k in range(N)]; mb = MB(); q = lambda k, r, y: at(y, r, A[k])          # a flared bronze bell round the maw, ribbed like a shell, open below
    def prof(k): e = (k % 4) in (1, 2, 3); w = (0, .055, .085, .055)[k % 4]; return [(.50, -.02), (.60, .10), (.72, .28), (.90+w, .46+w*.4), (.94+w, .54+w*.4), (.88+w, .56+w*.4), (.66, .36), (.50, .14)]
    for k in range(N-1):
        P0, P1 = prof(k), prof(k+1); dip = 0 if (k % 4) in (1, 2) else 1
        for j in range(8):
            a, b = P0[j], P0[(j+1) % 8]; a1, b1 = P1[j], P1[(j+1) % 8]; gold = j in (3, 4); cc = "f2bd42" if gold else mul("c98540", (1.05, 1.12, 1.2, 1, 1, .85, .7, .6)[j]*(1-.16*dip)); mb.face((q(k, *a), q(k+1, *a1), q(k+1, *b1), q(k, *b)), cc)
    for k in (0, N-1): mb.face([q(k, *a) for a in prof(k)], "f2bd42")
    o = mb.obj(); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); O.append(o)
    O += [ball(.075, at(.50, .90, a), "f2bd42", detail=1) for a in (-32, 212)]
    part("A1", O, "Gun")
    O = []
    for s in (-1, 1):          # kegs on both sides of the carriage's tail
        def keg(p, k, d=(0, 0, 1)):
            o = [turned([(.145*k, 0), (.19*k, .13*k), (.19*k, .27*k), (.145*k, .40*k), (.115*k, .40*k), (.115*k, .37*k), (0, .37*k)], c="b98049", sides=9, kind="vc")]+[place(turned([(r_, -.024*k), (r_+.014, -.024*k), (r_+.014, .024*k), (r_, .024*k)], c="d23a2c", sides=9, kind="vc"), (0, 0, z_*k)) for r_, z_ in ((.168*k, .07), (.168*k, .33))]
            return [aim(x, V(p), d) for x in o]
        O += [cprism([(-.25, 0), (.25, 0), (.25, .06), (-.25, .06)], .52, (s*.74, -.86, .955), "wood_dark")]+keg((s*.74, -.84, 1.015), 1.22)+keg((s*.72, -.86, 1.505), .95)
    part("B1", O, "Carriage")
    O = []; k = 0          # bronze vents along the barrel, small flames licking out
    for y in (-.62, -.98):
        for a in (56, 124):
            r_ = skin(y, a); d = at(y, 1, a)-at(y); O.append(aim(turned([(.14, -.05), (.14, .05), (.09, .10)], c="b8752c", sides=6), at(y, r_, a), d)); O += flame(at(y, r_+.06, a), .66, .10, 2, k, "glow_eye", "glow_fire", d*.75+UP*.45+ax*.35); k += 1
    part("A2", O, "Gun")
    O = []
    for s in (-1, 1):          # iron balls in a ring round both tower tops; the fire bowl of the last level stands in their middle
        for k in range(12): c = V((s*2.25, s*.433, 0))+pol(.455, 30*k+15); O.append(turned([(0, -.12), (.09, -.08), (.12, .01), (.078, .09), (0, .12)], c+UP*(floor(["Rampart"], c.x, c.y)+.105), "8b96ae", 6))
    part("B2", O)
    O = []
    for s in (-1, 1):          # great gilded tusks out of the corners of the maw, a gold torque behind the ears
        O.append(tube([at(.18)+V((s*.20, 0, -.16)), at(.52)+V((s*.34, 0, -.14)), at(.78)+V((s*.50, 0, .02)), at(.88)+V((s*.60, 0, .30)), at(.80)+V((s*.54, 0, .66))], [.10, .115, .10, .068, 0], lambda p, n: mix("f2bd42", "fff0b8", .5*max(0, n.z)), 8)); O.append(band(None, .10, at(.80)+V((s*.525, 0, .09)), "2f62c8", .07, (s*.35, .4, 1), 8, .02))
    part("A3", O, "Gun")
    O = [aim(turned([(.20, 0), (.26, 0), (.26, 1.18), (.33, 1.22), (.36, 1.42), (.31, 1.46), (.22, 1.38), (.16, .90)], c="b8752c", sides=12), at(.20, -.10), ax+UP*.12)]          # one more length of barrel, straight out of the maw
    O += [band(None, .262, at(.20, -.10)+(ax+UP*.12).normalized()*(y-.20), "f0b93a", .085, ax+UP*.12, 12, .035) for y in (.52, .84, 1.14)]
    part("B3", O, "Gun")
# ================================================================ bastion: the bows sweep .85 round their posts, the hollow stays free
def bastion():
    B_ = ["Base"]
    def bracket(at, d, w=.2, l=.30): return [place(cprism([(-w, 0), (w, 0), (w, .08), (-w, .08)], l, (0, 0, 0), "marble"), at, (0, 0, math.degrees(math.atan2(d[1], d[0]))-90)), aim(turned([(w*.95, 0), (w*.6, .16), (.03, .34)], c="marble_shade", sides=6, kind="vc"), V(at), -UP)]
    O = []; p = V((0, .42, 1.62)); up = math.radians(42); f = V((0, math.cos(up), math.sin(up))); n = V((0, -f.z, f.y)); h = p+UP*.60; O += bracket(p-UP*.08, (0, -1), .24, .46)          # a small fifth crossbow on a bracket over the gate, its nose up, over the crown
    O += [turned([(.24, 0), (.24, .07), (.15, .11), (.10, .16), (.09, .46), (.14, .50), (.14, .54)], p, "f0b93a", 8, kind="vc"), beam(h-f*.50, h+f*.28, .12, .11, "wood", rings=False), rod(h-f*.30+n*.085, h+f*.50+n*.085, .024, "wood_light", 5, kind="vc"), aim(turned([(.0, -.02), (.10, .0), (0, .26)], c="dfe7f2", sides=4, kind="vc"), h+f*.48+n*.085, f)]
    P = [h+f*.20+V((x, 0, 0))-f*(abs(x)**1.7*.62) for x in (-.62, -.42, -.2, 0, .2, .42, .62)]; O.append(tube(P, [.028, .05, .062, .07, .062, .05, .028], lambda c, q: col("royal") if .2 < abs(c.x) < .42 else col("f4efe4"), 6))
    O += [ball(.05, P[k], "f0b93a", detail=1) for k in (0, 6)]+[rod(P[k], h-f*.12+n*.07, .012, "f6f2e8", 4, kind="vc") for k in (0, 6)]
    part("A1", O)
    for k in ("", "2", "3", "4"):          # heavy steel quarrels on all four great bows
        o = OB("Bolt"+k); P = [o.matrix_world @ v.co for v in o.data.vertices]; y1, y0 = max(q.y for q in P), min(q.y for q in P); c = V(((min(q.x for q in P)+max(q.x for q in P))/2, 0, (min(q.z for q in P)+max(q.z for q in P))/2)); mb = MB(); q = lambda x, y, z=0: c+V((x, y, z))
        y1 -= .15; out = [(0, y1+.20), (.17, y1-.17), (.06, y1-.10), (.05, y1-.34), (-.05, y1-.34), (-.06, y1-.10), (-.17, y1-.17)]
        for a, b in zip(out, out[1:]+out[:1]):
            for sg in (1, -1): mb.face((q(*a), q(*b), q(0, y1-.14, .09*sg)), mix("steel", "snow", .15 if a[0] > 0 else .6), UP*sg)
        O = [mb.obj(), rod(q(0, y0+.05), q(0, y1-.2), .036, "c3cddb", 6, kind="vc")]+[band(None, .036, q(0, y, 0), "f0b93a", .06, (0, 1, 0), 6, .02) for y in (y1-.38, y1-.62)]
        part("B1", O, "Bolt"+k)
    O = []
    for s in (-1, 1):          # two beacons on high gilded posts, on brackets over the yard: here no bow comes by
        c = V((s*1.05, -.35, 1.36)); O += bracket(c-UP*.08, (-s, 0), .17, .34)+[turned([(.14, 0), (.14, .07), (.07, .14), (.055, .62), (.10, .68), (.05, .74), (.12, .82), (.29, .96), (.33, 1.09), (.27, 1.09), (.20, .99), (0, .95)], c, "f0b93a", 9, kind="vc")]
        O += [spike(c+pol(.31, a, 1.06), pol(.4, a, 1), .035, .13, "f0b93a", 4) for a in range(0, 360, 60)]+flame(c+UP*.98, .80, .21, 4, 3+s, "glow_eye", "glow_fire")
    part("A2", O)
    O = []
    for s in (-1, 1):          # in the same place a sheaf of heavy spears
        c = V((s*1.05, -.35, 1.36)); O += bracket(c-UP*.08, (-s, 0), .17, .34)+[turned([(.13, 0), (.15, .30), (.11, .30), (.10, .1), (0, .1)], c, "wood_dark", 8, kind="vc"), band(None, .145, c+UP*.24, "f0b93a", .06, UP, 8, .02)]
        for k in range(5): a = 72*k+18; b0, b1 = c+pol(.05, a, .08), c+pol(.18, a, 1.00+.12*(k % 2)); d = (b1-b0).normalized(); O += [rod(b0, b1, .028, "wood_light", 4, kind="vc"), aim(turned([(.03, -.10), (.045, 0), (.105, .10), (.055, .24), (0, .42)], c="c3cddb", sides=4, kind="vc"), b1, d), aim(turned([(.05, -.05), (.05, .05)], c="2f62c8", sides=5, kind="vc"), b1-d*.12, d)]
    part("B2", O)
    O = []
    for i, (cx, cy, a) in enumerate(((-1.5, -1.39, 180), (-1.5, -1.39, 262), (1.5, -1.39, 0), (1.5, -1.39, 278), (-1.5, .346, 150), (1.5, .346, 30))):          # long royal banners that hang from the battlements almost to the paving
        d = pol(1, a); w = max((ray(B_, V((cx, cy, z_))+d*1.6, -d)[0]-V((cx, cy, z_))).dot(d) for z_ in (.5, .8, 1.1, 1.3)); o = cloth(.42, .98, point=.13, seed=i); O.append(place(o, V((cx, cy, 1.42))+d*(w+.02), (0, 0, a-90)))
    part("A3", O)
    z = 3.0; c = V((0, 1.41, z)); O = [turned([(.0, -.13), (.11, -.06), (.13, 0), (.11, .06), (0, .11)], c, "f0b93a", 8, kind="vc")]          # the scales: their beam goes through the orb of the crown, under the star
    O.append(tube([c+V((x, 0, .14*(1-(abs(x)/1.05)**2)*(1 if abs(x) > .1 else .4))) for x in (-1.05, -.75, -.45, -.12, .12, .45, .75, 1.05)], [.035, .05, .06, .07, .07, .06, .05, .035], "f0b93a", 6))
    for s, l in ((-1, .62), (1, .50)):
        e = c+V((s*1.05, 0, 0)); q = e-UP*l; O += [ball(.065, e, "f0b93a", detail=1), turned([(0, -.10), (.14, -.08), (.23, .02), (.25, .06), (.21, .05), (.12, -.03), (0, -.05)], q, "f0b93a", 10, kind="vc")]+[rod(e, q+pol(.23, a, .04), .013, "f0b93a", 4, kind="vc") for a in (30, 150, 270)]
        O.append(gem(.09, .24, q+UP*.10, 6, "glow_magic") if s < 0 else ball(.10, q+UP*.06, "f6d56a", detail=1, kind="metal"))
    part("B3", O)
# ================================================================ cathedral
def cathedral():
    W = V((0, 0, 3.6)); lean = Matrix.Translation(W) @ OB("Lean").matrix_world.to_3x3().normalized().to_4x4()          # the plane of the sun wheel: x to the right, z up in it
    O = [tube([(.93*math.sin(b), 0, .93*math.cos(b)) for b in (math.radians(-140+280*k/28) for k in range(29))], .035, "f0b93a", 4, "vc")]
    for i in range(16):          # a ring of amber glass round the sun wheel, between it and the ring of the last level
        if i in (7, 8, 9): continue          # the roof of the crossing is there
        a = 22.5*i; l = .20 if i % 2 else .13; g = cprism([(-.075, .0), (0, -.075), (.075, .0), (0, l)], .06, kind="glow_fire" if i % 2 else "glow_eye"); O.append(place(g, (0, 0, .93), (0, 0, 0))); g.data.transform(Matrix.Rotation(math.radians(a), 4, "Y"))
    for o in O: o.data.transform(lean)
    part("A1", O, "Wheel")
    O = []
    for p, a in (((0, -2.6, .42), 270), ((1.8, 0, .42), 0), ((-1.8, 0, .42), 180)):          # the three doors stand open, light falls out on the steps
        d = pol(1, a); h_ = ray(["Base"], V(p)+d*1.5, -d)[0]; e = V((h_.x, h_.y, TOP)) if a != 270 else V((0, h_.y, TOP)); B = []
        ar = lambda w, h: [(-w/2, 0), (w/2, 0), (w/2, h*.6), (w*.36, h*.8), (0, h), (-w*.36, h*.8), (-w/2, h*.6)]
        B += [cprism(ar(.60, .86), .10, (0, .03, 0), "f0b93a"), cprism(ar(.40, .68), .03, (0, .085, 0), "gold", kind="glow_window")]
        for s in (-1, 1): l = cprism([(0, 0), (.21, 0), (.21, .42), (.12, .52), (0, .60)], .035, (0, 0, 0), "f0b93a"); B += [place(l, (s*.21, .09, 0), (0, 0, 62 if s > 0 else -62), (s, 1, 1)), place(star(.06, .022, .012), (s*.25, .19, .30), (0, 0, 62 if s > 0 else -62))]
        B += [cprism([(-.34, .0), (0, .19), (.34, 0), (.34, .07), (0, .27), (-.34, .07)], .16, (0, .06, .70), "f0b93a"), ball(.05, (0, .06, 1.0), "f0b93a", detail=1)]
        mb = MB(); f = lambda x, y: V((x, y, .012)); mb.face((f(-.17, .10), f(.17, .10), f(.30, .26), f(-.30, .26)), "gold", UP); B.append(mb.obj("glow_window")); O += [place(o, e, (0, 0, a-90)) for o in B]
    part("B1", O)
    c = V((0, -2.30, 2.22)); S_ = Matrix.Translation(c) @ Matrix.Rotation(math.radians(-32), 4, "X"); mb = MB(); y = lambda z, a, b: [V((a, 0, z)), V((0, b, z)), V((-a, 0, z)), V((0, -b, z))]; Q0, Q1 = y(.26, .155, .07), y(1.00, .115, .06)          # a sword of light over the nave, point down, leaning back so that the player sees its whole length
    for i in range(4): j = (i+1) % 4; n = Q0[i]+Q0[j]; n = V((n.x*.3, n.y, 0)); mb.face((V(), Q0[i], Q0[j]), "gold", n); mb.face((Q0[i], Q1[i], Q1[j], Q0[j]), "gold", n)
    O = [mb.obj("glow_eye"), tube([V((x, 0, 1.02+.12*(abs(x)/.46)**2)) for x in (-.46, -.24, 0, .24, .46)], [.035, .06, .085, .06, .035], "f0b93a", 6), rod(UP*1.04, UP*1.40, .055, "fff4d8", 6, kind="vc"), ball(.10, UP*1.46, "f0b93a", detail=1), ball(.065, V((.46, 0, 1.14)), "f0b93a", detail=1), ball(.065, V((-.46, 0, 1.14)), "f0b93a", detail=1)]
    for k, (x, z_, l) in enumerate(((.28, .78, .28), (.31, .46, .22), (.24, .14, .17))):          # short rays beside the blade
        for s_ in (-1, 1): d = V((s_*.95, 0, -.25)).normalized(); O.append(rod(V((s_*(x-.05), 0, z_)), V((s_*(x-.05), 0, z_))+d*l, .032, "gold", 4, .002, "glow_window"))
    for o in O: o.data.transform(S_)
    part("A2", O)
    O = []
    for s in (-1, 1):          # a golden bell in an open arch on each arm of the church
        c = V((s*1.30, 0, 1.84)); O += [cbox((.17, .40, .20), c+V((x, 0, -.10)), "f7f2e8") for x in (-.37, .37)]+[tube([c+V((.37*math.cos(b), 0, .10+.86*math.sin(b)**.8)) for b in (math.pi*k/10 for k in range(11))], [.075]*11, "f7f2e8", 6), turned([(.075, -.05), (.075, .03), (0, .13)], c+UP*.99, "f7f2e8", 6, kind="vc")]
        O += [turned([(0, .86), (.045, .85), (.05, .79), (.15, .76), (.195, .68), (.205, .48), (.235, .36), (.31, .25), (.31, .20), (.24, .21), (0, .36)], c, "ffc93f", 10, kind="vc"), band(None, .21, c+UP*.44, "c98f22", .045, UP, 10, .018), ball(.065, c+UP*.21, "b07f22", detail=1)]
    part("B2", O)
    O = []
    for k, (x, y_) in enumerate(((-2.05, 0), (2.05, 0), (0, -2.98), (0, 2.55))):          # white fire on the ends of the four roofs
        c = V((x, y_, floor(["Base"], x, y_)-.05)); O += [turned([(.13, 0), (.06, .09), (.07, .16), (.20, .26), (.235, .36), (.19, .36), (0, .30)], c, "f0b93a", 7, kind="vc")]+flame(c+UP*.27, .86, .19, 3, k+2, "glow_white", "glow_eye")
    part("A3", O)
    c = V((0, -2.86, 1.84)); O = [turned([(.20, 0), (.20, .08), (.13, .12)], c, "f0b93a", 8, kind="vc"), turned([(.16, .10), (.12, .30), (.075, .50), (.11, .62), (.10, .70), (.04, .75)], c, "f8f5ee", 9, kind="vc"), ball(.085, c+UP*.83, "f8f5ee", detail=2), torus(.12, .020, c+UP*.97, "gold", (0, 0, 0), 14, 4, "glow_eye")]          # an angel of white marble on the front gable
    mb = MB()
    for s in (-1, 1):
        O.append(tube([c+V((s*.10, 0, .66)), c+V((s*.15, -.10, .55)), c+V((s*.02, -.18, .62))], [.04, .036, .03], "f8f5ee", 5))
        for i, (w_, l, t) in enumerate(((78, .50, 0), (55, .58, .03), (30, .54, .05), (4, .42, .06))):
            a = math.radians(w_); b0 = c+V((s*.06, .07+t*.4, .60)); d = V((s*math.cos(a), .18, math.sin(a))).normalized(); u = V((s*-math.sin(a), 0, math.cos(a))); n = d.cross(u).normalized(); P = [b0-u*.03, b0+d*l*.55-u*.085, b0+d*l, b0+d*l*.6+u*.085, b0+u*.03]
            for sg in (1, -1): mb.face([q+n*.016*sg for q in P], [mul("ffffff", .92), "ffffff", mul("e8eefb", 1), "ffffff", mul("ffffff", .92)], n*sg)
    O.append(spare(mb.obj())); part("B3", O)
# ================================================================ colossus: torso, arms and hammer swing; the ground stays
def colossus():
    F = ["Base", "Foot"]; R = random.Random(11); mb, gl = MB(), MB()
    def vein(P, w0, w1):          # a crack over the paving: dark lips, gold light within
        n = 0; L = [V(p) for p in P]; T = []
        for a, b in zip(L, L[1:]): m = max(1, round((b-a).length/.11)); T += [a.lerp(b, k/m) for k in range(m)]
        T.append(L[-1])
        for k in range(len(T)-1):
            a, b = T[k], T[k+1]; d = (b-a).normalized(); s = V((-d.y, d.x, 0)); q = (a+b)/2; z = floor(F, q.x, q.y); wa, wb = (w0+(w1-w0)*x/(len(T)-1) for x in (k, k+1))
            mb.face([V((p.x, p.y, z+.010)) for p in (a-s*(wa+.028), b-s*(wb+.028), b+s*(wb+.028), a+s*(wa+.028))], "5d5348", UP); gl.face([V((p.x, p.y, z+.018)) for p in (a-s*wa, b-s*wb, b+s*wb, a+s*wa)], "gold", UP)
    for i in range(6):          # one long crack out over each round stone, past the place of the fire bowl, with two short twigs
        s = 1 if i % 2 else -1; a = 30+60*i; J = [(r_, a+s*(12+R.uniform(-1, 1)+(3 if k % 2 else -2.5)*(1 if r_ > 1.1 else 0))) for k, r_ in enumerate((1.08, 1.27, 1.46, 1.68, 1.90, 2.10, 2.30))]; vein([pol(*q) for q in J], .058, .012)
        vein([pol(*J[2]), pol(1.60, J[2][1]+s*9), pol(1.80, J[2][1]+s*10)], .034, .008); vein([pol(*J[1]), pol(1.38, J[1][1]-s*13), pol(1.50, J[1][1]-s*21)], .036, .008)
    part("A1", [spare(mb.obj()), gl.obj("glow_eye")])
    H = OB("Hammer"); P = [H.matrix_world @ v.co for v in H.data.vertices]; P = [p for p in P if p.z < 1.15]; lo = V([min(p[k] for p in P) for k in range(3)]); hi = V([max(p[k] for p in P) for k in range(3)]); m = (lo+hi)/2; S = hi-lo; ln = 0 if S.x > S.y else 1; print("NOTE hammer", [round(x, 2) for x in (*lo, *hi)])
    O = []          # gold bands on his hammer
    for t in (-.40, .40):
        c = m.copy(); c[ln] += S[ln]*t; q = [S.x+.07, S.y+.07, S.z+.03]; q[ln] = S[ln]*.15; O.append(cbox(q, V((c.x, c.y, lo.z+.005)), "f2bd42", ch=.02))
        d = V((0, 0, 0)); d[ln] = 1 if t > 0 else -1
        O.append(spike(c+d*S[ln]*.07, d, .15, .20, "f2bd42", 4))
    part("B1", O, "Hammer")
    y0 = min(ray(["Torso", "Cloak"], (x, -4, z), (0, 1, 0))[0].y for x, z in ((-.5, 2.6), (0, 3.0), (.5, 3.4), (0, 2.6), (.3, 3.2), (-.3, 2.8)))-.10; a, b = V((-.62, y0, 2.30)), V((.46, y0, 3.42)); d = (b-a).normalized(); O = [rod(a, b, .05, "wood_dark", 6, kind="vc"), aim(turned([(0, -.10), (.09, -.04), (.09, .02), (.05, .06)], c="f2bd42", sides=6, kind="vc"), a, d)]          # and a second one slung on his back, where the player sees it
    u = d.cross(V((0, 1, 0))).normalized()
    for t, w_, c_ in ((0, .28, "6d7a96"), (-.32, .34, "f2bd42"), (.32, .34, "f2bd42"), (-.17, .30, "f2bd42"), (.17, .30, "f2bd42")):
        l = .78 if t == 0 else .12 if abs(t) > .3 else .05; o = cbox((l, w_, w_), (0, 0, -w_/2), c_, ch=.03); o.data.transform(Matrix.Translation(b+u*t) @ Matrix((u, V((0, 1, 0)), u.cross(V((0, 1, 0))))).transposed().to_4x4()); O.append(o)
    O.append(place(star(.13, .045, .03, color="fff0c0"), b+V((0, -.16, 0))))
    part("B1", O, "Torso")
    O = []
    def chunk(p, r_, k): return [rock(r_*1.3, p, k, "a99e90", (1.15, .9, .8), 12, 2 if r_ > .2 else 1), gem(r_*.62, r_*1.9, V(p)-UP*r_*1.0, 5, "glow_magic", up=.35)]
    for k, (a, r_, z, w_) in enumerate(((0, 1.62, 1.15, .24), (180, 1.62, 1.35, .24), (238, 1.58, 1.10, .22), (302, 1.58, 1.42, .25), (180, 1.75, .80, .12), (0, 1.72, 1.62, .13), (270, 1.32, 1.66, .14), (222, 1.50, 1.66, .12), (318, 1.52, .84, .12), (252, 1.62, 1.62, .10))): O += chunk(pol(r_, a, z), w_, k+1)          # rubble hangs in the air round him, between the fire bowls
    part("A2", O)
    O = []
    for k, (x, y_, z) in enumerate(((-1.5, .5, .3), (1.5, .4, .5), (-.8, 1.5, .8), (.9, 1.6, .1), (.1, 1.7, .7))): q = V((m.x+x*(S.x/2+.20), m.y+y_*(S.y/2+.18), m.z+z*(S.z/2+.12))); O += chunk(q, .12+.02*(k % 3), k+20)
    part("A2", O, "Hammer")
    T = OB("Torso"); C = [T.matrix_world @ v.co for v in T.data.vertices]; top = max(p.z for p in C); K = [p for p in C if p.z > top-.32]; cx, cy = (min(p.x for p in K)+max(p.x for p in K))/2, (min(p.y for p in K)+max(p.y for p in K))/2; rk = max(p.x for p in K)-cx; print("NOTE crown", round(cx, 2), round(cy, 2), round(rk, 2), round(top, 2))
    glow = [i for i, q in enumerate(T.data.materials) if q.name.startswith("glow_")]; E = [T.matrix_world @ p.center for p in T.data.polygons if p.material_index in glow]; fy = max(p.y for p in E if p.z > 3.9); E = [p for p in E if 3.85 < p.z < 4.27 and p.y > cy+.12 and abs(p.x-cx) < .2]
    O = []
    for s in (-1, 1):
        Q = [p for p in E if (p.x-cx)*s > .02]; e = sum(Q, V())/len(Q) if Q else V((cx+s*.1, fy, 4.13)); O += [ball(.075, e, "ice", (1.35, .6, .75), 1, kind="glow_magic"), tube([e, e+V((s*.12, .03, .03)), e+V((s*.26, -.04, .12))], [.05, .035, 0], "ice", 5, "glow_magic")]
    g = V((cx, cy, top+.42)); O += [gem(.19, .60, g, 6, "glow_magic"), torus(.30, .034, g, "f2bd42", (90, 0, 0), 16, 4, "vc"), torus(.30, .030, g, "f2bd42", (90, 0, 90), 16, 4, "vc")]+[spike(g+pol(.30, a), pol(1, a), .05, .16, "f2bd42", 4) for a in (0, 90, 180, 270)]          # the blazing eyes and a seeing stone over the crown
    part("B2", O, "Torso")
    O = []
    for s in (-1, 1):          # marble pauldrons, a lion's head on each looking outwards
        c = V((s*1.10, .04, 3.52)); f = V((s*.68, -.36, .64)).normalized(); r_ = V((0, 0, 1)).cross(f).normalized(); up = f.cross(r_); at = lambda x, y_, z: c+r_*x+up*y_+f*z; A_ = Matrix((r_, up, f)).transposed().to_4x4()
        def lay(o, p): o.data.transform(Matrix.Translation(p) @ A_); return o
        O += [lay(turned([(.42, -.22), (.43, -.10), (.36, .06), (.20, .14)], c="f6f1e6", sides=10, kind="vc"), c), lay(turned([(.42, -.24), (.46, -.24), (.46, -.15), (.42, -.15)], c="f2bd42", sides=10, kind="vc"), c)]
        O.append(lay(turned([(.25, -.02), (.27, .05), (0, .16)], c="b8741f", sides=10, kind="vc"), at(0, 0, .10)))
        for k in range(12): a = 2*math.pi*(k+.5)/12; b = k % 2; o = turned([(.10, 0), (.085, .13), (0, .34 if b else .26)], c="e0a030" if b else "b8741f", sides=4, kind="vc"); O.append(aim(o, at(.17*math.cos(a), .17*math.sin(a), .16 if b else .20), r_*math.cos(a)+up*math.sin(a)+f*.30))
        O += [lay(ball(.19, (0, 0, 0), "f6c552", (1, 1.05, .8), 1), at(0, .02, .26)), lay(cbox((.17, .13, .14), (0, 0, -.07), "fff0c4", ch=.03, taper=.85), at(0, -.055, .42)), lay(cbox((.09, .05, .05), (0, 0, 0), "4a2c16", ch=0), at(0, .0, .455))]          # a golden lion: dark mane, pale muzzle, heavy brow
        for x in (-1, 1): O += [turned([(.065, 0), (.05, .07), (0, .09)], at(x*.16, .17, .22), "f6c552", 5, kind="vc"), lay(cbox((.055, .035, .03), (0, 0, 0), "3a2412", (0, 0, x*18), 0), at(x*.085, .045, .395)), lay(cbox((.11, .04, .06), (0, 0, 0), "dc9f2c", (0, 0, x*22), 0), at(x*.085, .092, .39))]
    part("A3", O, "Torso")
    z = top-.40; O = [turned([(rk+.0, -.05), (rk+.10, -.06), (rk+.13, .02), (rk+.09, .08), (rk+.0, .06)], (cx, cy, z), "f2bd42", 16, kind="vc")]          # a sun of golden rays round the crown
    for k in range(16):
        a = 22.5*k; l = .62 if k % 2 == 0 else .38; p = V((cx, cy, z))+pol(rk+.05, a); d = (pol(1, a)+UP*.42).normalized(); t = V((-d.y, d.x, 0)).normalized(); n = d.cross(t); w_ = .075 if k % 2 == 0 else .055; mb = MB(); Q = [p+t*w_, p+d*l, p-t*w_]
        for sg in (1, -1): h_ = p+d*l*.22+n*.045*sg; mb.face((Q[0], Q[1], h_), "ffdc7a", n*sg+t); mb.face((Q[1], Q[2], h_), "e0a22c", n*sg-t)
        O.append(mb.obj())
        if k % 2 == 0: O.append(gem(.045, .13, p+d*(l+.03), 4, "glow_eye"))
    part("B3", O, "Torso")
ALL = dict(trebuchet=trebuchet, spire=spire, cannon=cannon, bastion=bastion, cathedral=cathedral, colossus=colossus)
if __name__ == "__main__":
    if "check" in ARG:
        for n in ARG["check"].split(","): check(n)
        sys.stdout.flush(); os._exit(0)
    if "board" in ARG: [board(n) for n in ARG["board"].split(",")]
    else:
        for n in ARG.get("only", ",".join(ALL)).split(","): RND.seed(7); reset(); PARTS.clear(); T = tower(n); ALL[n](); finish(n)
