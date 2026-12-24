"""Parts of the Marble Knight and the Frost Crystal: carved armour plates with worn edges, a face, a fist, a cape, feathers, a jointed sword arm; ice panes, rime and icicles.
Brings craft.py and kit.py along:  from statues_parts import *"""
from craft import *
MAR, COOL, SHD, DEEP = "ece2d4", "aab6d2", "565b78", "2a2e47"      # carved plate, its cooler neighbour, the dark stone under the plates, the shade in the gaps
NP = math.pi
# ================================================================ carved plates
_LIP = [0]
def carved(bm, c, ch=.012, ang=.62, kind="vc", k=.85, seed=0, up=.13, lips=()):
    """bmesh -> object: every sharp edge gets one flat worn chamfer that is paler than the stone, darker where it looks down. lips = [(points, ways down, ways inward, closed)]: gaps() bakes shade under them later."""
    c = tone(c, .02, .5, random.Random(seed)); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update()
    es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > ang and e.is_convex]
    new = set(bmesh.ops.bevel(bm, geom=es, offset=ch, segments=1, profile=.5, affect="EDGES", clamp_overlap=True)["faces"]) if es and ch else set()
    bm.normal_update(); me = bpy.data.meshes.new("carved"); la = bm.loops.layers.float_color.new("Col"); hi = "ffe9a8" if kind == "metal" else "fffdf6"
    for f in bm.faces:
        n = f.normal; cc = (mix(mul(c, 1.06), hi, k) if n.z > -.25 else mul(c, .60)) if f in new else mul(c, .93+up*n.z if n.z > -.3 else .72)
        for l in f.loops: l[la] = (*cc[:3], 1)
        f.smooth = True
    if lips:          # carried along as loose edges, so every later move of the part moves them too
        q = bm.verts.layers.int.new("lip"); bm.verts.index_update(); top = len(bm.verts)
        for P, D, I, closed in lips:
            _LIP[0] += 1; k_ = _LIP[0]*2+(0 if closed else 1)
            for p, d, i in zip(P, D, I):
                v = [bm.verts.new(x) for x in (p, p+d, p+i)]
                for x in v: x[q] = k_; x.index = top; top += 1
                bm.edges.new(v[:2]); bm.edges.new((v[0], v[2]))
        bm.verts.sort()          # new points fill the holes the bevel left; gaps() needs them in order
    bm.to_mesh(me); bm.free(); me.materials.append(mat(kind)); o = bpy.data.objects.new("carved", me); bpy.context.scene.collection.objects.link(o); return o
def ringlip(R, body):
    """The lip of a closed ring of points whose plate lies on the side of `body`."""
    C = sum(R, V())/len(R); a = (body-C).normalized(); I = [(C-p) for p in R]; return (R, [-a]*len(R), [(i-a*i.dot(a)).normalized() for i in I], True)
def gaps(o, others=(), w=.050, c=DEEP):
    """The dark gap under every plate edge of a joined part: a strip of shade on whatever lies below, fading into that stone's own colour. 2 triangles a point."""
    at = o.data.attributes.get("lip")
    if not at: return o
    P, F, K = [], [], []; runs = {}
    for q in (o, *others):
        n = len(P); P += [v.co.copy() for v in q.data.vertices]; la = q.data.color_attributes["Col"].data
        for f in q.data.polygons: F.append([n+i for i in f.vertices]); cs = [la[l].color for l in f.loop_indices]; K.append(tuple(sum(x[j] for x in cs)/len(cs) for j in range(3)))
    tree = BVHTree.FromPolygons(P, F); ids = [a.value for a in at.data]; i = 0
    while i < len(ids):
        if ids[i]: p, d, n = (o.data.vertices[i+j].co.copy() for j in range(3)); runs.setdefault(ids[i], []).append((p, d-p, n-p)); i += 3
        else: i += 1
    mb = MB(); t = lambda x, dark: mix(mul(x[1], .96), c, dark)
    def cast(p, d, n, lying):          # what lies under the lip: a wall below it, or a slope running away from it
        h = []
        for f, up in ((.003, .010), (w, .005)): q = tree.ray_cast(p-n*f-d*.07, d, .19) if lying else tree.ray_cast(p+d*f-n*.07, n, .19); h.append((q[0]-(d if lying else n)*up, K[q[2]]) if q[0] else None)
        return h if all(h) and .3*w < (h[0][0]-h[1][0]).length < 1.7*w else None
    for k, L in runs.items():
        m = len(L); best = []
        for lying in (False, True):
            H = [cast(*x, lying) for x in L]; ok = [bool(H[a] and H[(a+1) % m] and a < m-(k % 2)) and all((H[a][r][0]-H[(a+1) % m][r][0]).length < 1.6*(L[a][0]-L[(a+1) % m][0]).length+.012 for r in (0, 1)) for a in range(m)]
            for a in range(m):          # no lonely dashes
                if ok[a] and not (ok[a-1] or ok[(a+1) % m]): ok[a] = False
            if sum(ok) > sum(x is not None for x in best): best = [(H[a], H[(a+1) % m]) if ok[a] else None for a in range(m)]
        for a, x in enumerate(best):
            if x: A, B = x; mb.face((A[0][0], B[0][0], B[1][0], A[1][0]), [t(A[0], .92), t(B[0], .92), t(B[1], 0), t(A[1], 0)], -L[a][2]-L[a][1]*.6)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS"); bm.to_mesh(o.data); bm.free(); o.data.attributes.remove(o.data.attributes["lip"]); n = o.name
    return join([o, spare(mb.obj(name="gaps"))], n)
def shell(*obs):
    """Drops the faces of each part that lie buried in that same part, where no eye can reach them: fewer triangles, and no hidden wall just under a surface to spoil the shadows."""
    R = random.Random(2); D = [d.normalized() for d in (V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))) for _ in range(90))]
    for o in obs:
        me = o.data; t = BVHTree.FromPolygons([v.co for v in me.vertices], [list(p.vertices) for p in me.polygons]); dead = []
        for p in me.polygons:
            c = V(p.center); n = V(p.normal); seen = False
            for q in [c]+[c.lerp(me.vertices[i].co, .86) for i in p.vertices]:
                if any(t.ray_cast(q+n*.0015, d, 6)[0] is None for d in D if d.dot(n) > .06): seen = True; break
            if not seen: dead.append(p.index)
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in dead], context="FACES"); bm.to_mesh(me); bm.free()
    return obs[0]
def fissure(sk, P, w=.015, seed=1, c="4a4e64", light="fffdf6", n=(0, 1, 0)):
    """One long crack through the given points, seen along n: thin, tapering to both ends, its lower edge worn pale."""
    R = random.Random(seed); n = V(n).normalized(); P = [V(p) for p in P]; L = []; m = 5
    for a, b in zip(P, P[1:]): s = (b-a).cross(n).normalized(); L += [a.lerp(b, i/m)+s*(R.uniform(-1, 1)*(b-a).length*.10 if i else 0) for i in range(m)]
    L.append(P[-1]); mb = MB(); k = len(L)-1; G = []
    for i, p in enumerate(L):
        d = (L[min(i+1, k)]-L[max(i-1, 0)]).normalized(); s = d.cross(n).normalized(); s = -s if s.z > 0 else s; W = w*(.12+.88*math.sin(NP*min(1, max(0, i/k)))**.6)*(1 if i % 2 else .72); G.append([(sk.t.ray_cast(p+s*x+n*.5, -n)[0] or p+s*x)+n*.004 for x in (-W*.5, W*.5, W*1.15)])
    for a, b in zip(G, G[1:]): mb.face((a[0], a[1], b[1], b[0]), c, n); mb.face((a[1], a[2], b[2], b[1]), light, n)
    return spare(mb.obj(name="fissure"))
def loft(rings, c=MAR, ch=.012, caps=True, flat=None, lip=None, **k):
    """Closed rings of points, lowest first, joined to a solid; a ring of one point is a tip. flat = a floor height nothing goes below. lip = 0 or -1: that ring is a plate edge with a dark gap under it."""
    bm = bmesh.new(); G = [[bm.verts.new(V((p.x, p.y, max(p.z, flat))) if flat is not None else p) for p in r] for r in rings]
    for a, b in zip(G, G[1:]):
        n = max(len(a), len(b))
        for i in range(n):
            j = (i+1) % n
            if len(a) == 1: bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
            else: bm.faces.new((a[i], a[j], b[j], b[i]))
    if caps:
        if len(G[0]) > 2: bm.faces.new(G[0][::-1])
        if len(G[-1]) > 2: bm.faces.new(G[-1])
    if lip is not None: k["lips"] = [ringlip([V(p) for p in rings[lip]], sum(rings[0 if lip else -1], V())/len(rings[0 if lip else -1]))]
    return carved(bm, c, ch, **k)
def oval(C, ax, fr, rx, ry, N=16, ridge=0.0, sq=.5, ph=0.0):
    """A ring of points round C, square to ax, its front toward fr; ridge = a keel at the front as on plate armour, sq = 0 round, 2 nearly square."""
    z = V(ax).normalized(); fr = V(fr); y = (fr-z*fr.dot(z)).normalized(); x = y.cross(z); out = []; p = 2+sq
    for i in range(N):
        a = 2*NP*(i+ph)/N; ca, sa = math.cos(a), math.sin(a); k = 1/(abs(ca)**p+abs(sa)**p)**(1/p); out.append(V(C)+x*rx*ca*k+y*ry*sa*k*(1+ridge*max(0, 1-abs(a-NP/2)/.576)))
    return out
def limb(A, B, fr, rows, c=MAR, N=14, ridge=.0, sq=.4, ch=.012, ph=0.0, **k):
    """An armour plate or limb from A to B: rows = (part of the way, half width, half depth[, pushed to the front])."""
    A, B, fr = V(A), V(B), V(fr); z = (B-A).normalized(); y = (fr-z*fr.dot(z)).normalized(); return loft([oval(A.lerp(B, r[0])+y*(r[3] if len(r) > 3 else 0), z, fr, r[1], r[2], N, ridge, sq, ph) for r in rows], c, ch, **k)
def cprism2(outline, depth, c=MAR, ch=.012, lip=(), **k):
    """A plate cut from a 2D outline [(x, z)], pushed out along Y, worn edges. Faces +Y, centred on y=0. lip = numbers of the outline points (in a row) along its hanging edge."""
    bm = bmesh.new(); a = [bm.verts.new((x, -depth/2, z)) for x, z in outline]; b = [bm.verts.new((x, depth/2, z)) for x, z in outline]; n = len(a); bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i+1) % n], a[(i+1) % n]))
    if lip:
        P = [V((outline[i][0], -depth/2, outline[i][1])) for i in lip]; Q = [P[0]]
        for p, q in zip(P, P[1:]): Q += [p.lerp(q, .5), q]
        k["lips"] = [(Q, [V((0, 0, -1))]*len(Q), [V((0, -1, 0))]*len(Q), False)]
    return carved(bm, c, ch, **k)
def turn(o, at, z=None, y=None):
    """Stands a part modelled along +Z (front +Y) at a point, its Z along z and its front toward y."""
    z = V(z or UP).normalized(); y = V(y or (0, 1, 0)); y = (y-z*y.dot(z)).normalized(); x = y.cross(z); o.data.transform(Matrix.Translation(at) @ Matrix((x, y, z)).transposed().to_4x4()); return o
def sweep(P, prof, c, kind="metal", up=UP):
    """A moulding: prof [(out, up)], from its lower outer edge up and inward, carried along points P, out = away from the middle of the points. For gold rims and inlays."""
    mb = MB(); P = [V(p) for p in P]; M = sum(P, V())/len(P); n = len(P); X = [(p-M-up*(p-M).dot(up)).normalized() for p in P]; Q = [[p+x*a+up*b for a, b in prof] for p, x in zip(P, X)]
    for i in range(n):
        j = (i+1) % n
        for k in range(len(prof)-1): t = (prof[k+1][0]-prof[k][0], prof[k+1][1]-prof[k][1]); o = (X[i]+X[j])*t[1]-up*t[0]*2; mb.face((Q[i][k], Q[j][k], Q[j][k+1], Q[i][k+1]), mix(mul(c, 1.1), "ffe9a8", .35) if o.normalized().z > .4 else mul(c, .9), o)
    return mb.obj(kind, "sweep")
# ================================================================ the knight's parts
def old_course(r=.775, h=.09, seed=3, c="efe7da", lost=(), sunk={}, rin=.58):
    """The lowest step of an old foot: twelve separate worn stones round a hexagon, one at each corner and one in the middle of each side. lost = stones that are gone (0 = the corner at 0 degrees, 1 = the middle at 30, 2 = the corner at 60 ...); sunk = {stone: (how far down, how far out, slant)}. ~30 triangles a stone."""
    R = random.Random(seed); mb = MB(); q = lambda t, r_: V((math.cos(NP/3*int(t//1)), math.sin(NP/3*int(t//1)), 0)).lerp(V((math.cos(NP/3*(int(t//1)+1)), math.sin(NP/3*(int(t//1)+1)), 0)), t % 1)*r_
    J = [k*.5+(.29 if k % 2 == 0 else .21)+R.uniform(-.05, .05) for k in range(12)]; rc = r-.02
    for k in range(12):
        if k in lost: continue
        a, b = (J[k-1]-(6 if k == 0 else 0))+.008, J[k]-.008; a, b = a % 6, b % 6; b = b+6 if b < a else b; dn, out, sl = sunk.get(k, (R.uniform(0, .010), R.uniform(-.008, .008), R.uniform(-.03, .03))); mid = k*.5
        P = [q(a, rc)]+([q(mid-R.uniform(.03, .08), rc), q(mid+R.uniform(.03, .08), rc)] if k % 2 == 0 else [])+[q(b, rc)]; e = R.uniform(.02, .05)
        P = ([P[0].lerp(P[1], e*3)] if R.random() < .5 else [P[0]])+P[1:]+[q(b, rin), q(a, rin)]; m = sum(P, V())/len(P); u = V((math.cos(NP/3*mid), math.sin(NP/3*mid), 0)); s = V((-u.y, u.x, 0)); P = [p+u*out for p in P]
        F = lambda x, y, d, s=s, m=m, dn=dn, sl=sl: V((x, y, d-dn+(V((x, y, 0))-m).dot(s)*sl)); stone(mb, F, [(p.x, p.y) for p in P], h, stone_color(c, R), .018, R, tilt=.06, base=-.02)
    return join([mb.obj(name="course"), lathe([(rin+.02, -.02), (rin+.02, h*.5)], color=joint(c), sides=6, bevel=0)], "course")
def cushion(at, r=.05, h=.035, seed=1, n=UP, c=("a3bd57", "7d9b45", "56702f")):
    """A thick cushion of moss: a lumpy dome, light on top, dark at its foot. ~55 triangles."""
    R = random.Random(seed); at, n = V(at), V(n).normalized(); s = n.cross(V((.3, 1, .1))).normalized(); u = s.cross(n); N = 8; J = [R.uniform(.78, 1.18) for _ in range(N)]; mb = MB(); W = lambda i, k, z: at+(s*math.cos(2*NP*i/N)+u*math.sin(2*NP*i/N))*r*k*(1+(J[i]-1)*min(1, k))+n*h*z
    G = [[W(i, k, z) for i in range(N)] for k, z in ((1.0, -.5), (.94, .38), (.60, .88))]; t = at+n*h
    for i in range(N):
        j = (i+1) % N; o = (G[1][i]+G[1][j])/2-at; mb.face((G[0][i], G[0][j], G[1][j], G[1][i]), [c[2], c[2], mul(c[1], .9), mul(c[1], .9)], o); mb.face((G[1][i], G[1][j], G[2][j], G[2][i]), [mul(c[1], .9*J[i]), mul(c[1], .9*J[j]), c[0], c[0]], o+n*.05); mb.face((G[2][i], G[2][j], t), [c[0], c[0], mul(c[0], 1.12)], n)
    return spare(mb.obj(name="cushion"))
def packed(ang, r, seed=1, wide=14, moss=(2, .055), blades=2, stones=2, z=0.0):
    """What gathers against an old foot at one angle: moss cushions, a tuft or two, pebbles; everything stays inside radius .80. ~250 triangles."""
    R = random.Random(seed); P = lambda a, q: V((q*math.cos(math.radians(a)), q*math.sin(math.radians(a)), z)); out = []
    for i in range(moss[0]): out.append(cushion(P(ang+wide*R.uniform(-.7, .7), r+R.uniform(-.01, .02)), moss[1]*R.uniform(.8, 1.2), moss[1]*.75, seed*7+i))
    for i in range(blades): out.append(tuft(P(ang+wide*(i-(blades-1)/2)*1.3+R.uniform(-2, 2), r+.03), .15*R.uniform(.8, 1.15), 6, .03, seed=seed*5+i))
    for i in range(stones): out.append(pebble(P(ang+wide*R.uniform(-1.4, 1.4), r+R.uniform(.03, .07)), R.uniform(.022, .038), seed=seed*3+i))
    return out
def pedestal(seed=3):
    """An old foot with a lost corner, a block of big hewn stones and a moulded slab on top, z .42, with a blue inlay round the feet."""
    foot = [old_course(seed=seed, lost=(8,), c="d3ccc6", sunk={7: (.028, .012, .12), 9: (.012, .018, -.10), 0: (.030, .014, .08), 3: (.018, .008, -.06)}), plinth(((.69, .10),), seed=seed, z=.06, c="d3ccc6", cracks=((300, .62, 40, .09),))]
    foot += [place(hewn(.13, .10, .07, c="d3ccc6", seed=4, rough=.12), (-.36, -.62, -.012), (6, -8, 40)), place(hewn(.07, .06, .05, c="c5bfbc", seed=6, rough=.14), (-.27, -.715, -.01), (0, 10, 15))]
    die = poly_wall(.605, .575, .15, .37, 1, 2, seed=seed+2, c="c9c2be", low="8f8a93", depth=.035, bevel=.018, chip=.45); h6 = lambda r, z: [V((r*math.cos(NP/3*k), r*math.sin(NP/3*k), z)) for k in range(6)]
    top = [ring_stones(.565, .350, .062, 12, .055, "ddd6cf", seed, 6, .5), loft([h6(.585, .315), h6(.613, .355)], DEEP, 0), lathe([(.57, .38), (.57, .421)], color="b4aeb2", sides=6, bevel=0)]; mb = MB()
    for k in range(6):
        for j in range(3):        # the inlay: blue glass pieces between two thin gold lines
            a = [h6(r, .4225) for r in (.462, .472, .515, .525)]; P = lambda i, t: a[i][k].lerp(a[i][(k+1) % 6], t); t0, t1 = j/3+.012, (j+1)/3-.012; mb.face((P(1, t0), P(2, t0), P(2, t1), P(1, t1)), tone("2a5cc2", .14, .4), UP)
    gl = [sweep(h6(r, .420), [(.007, 0), (.005, .007), (-.005, .007), (-.007, 0)], "e0a52e") for r in (.467, .520)]
    return join(foot+[die]+top+[mb.obj()]+gl, "ped")
def sabaton(at, yaw, s=1.0):
    """An armoured boot: lapped plates from heel to toe, sole on the ground."""
    f = lambda y, w, h: [V((p.x, y, p.z)) for p in oval((0, 0, h*.42), (0, -1, 0), (0, 0, 1), w, h*.58, 12, 0, .9)]
    P = [loft([f(-.13, .062, .085), f(-.10, .082, .13), f(.03, .088, .15)], COOL, .010, flat=0, seed=1), loft([f(-.0, .088, .125), f(.02, .098, .128), f(.13, .100, .098)], MAR, .010, flat=0, seed=2, lip=-1), loft([f(.10, .094, .086), f(.12, .102, .088), f(.215, .090, .064), f(.275, .045, .035)], COOL, .010, flat=0, seed=3)]
    return [place(o, at, (0, 0, yaw), s) for o in P]
def fist(at, grip, knuckles, s=1.0, c=MAR):
    """A closed gauntlet round a grip: four finger plates, thumb, back of the hand. knuckles = the way the fingers point."""
    g, k = V(grip).normalized(), V(knuckles); k = (k-g*k.dot(g)).normalized(); out = [turn(place(cbox((.115, .10, .165), (0, -.035, -.0825), c, ch=.026), scale=s), at, g, k)]
    for i in range(4): out.append(turn(place(carved(_cube((.105, .068, .043)), c, .010, seed=i), (0, .040, -.066+.044*i), scale=s), at, g, k)); out.append(turn(place(carved(_cube((.045, .06, .038)), mul(c, .93), .009, seed=i+5), (.056, .010, -.066+.044*i), scale=s), at, g, k))
    out.append(turn(place(carved(_cube((.05, .085, .055)), c, .012), (-.058, .022, .052), (0, 0, 24), s), at, g, k)); return out
def _cube(size): bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, "co", V((v.co.x*size[0], v.co.y*size[1], v.co.z*size[2]))) for v in bm.verts]; return bm
def pauldron(s, tilt, seed=1):
    """A shoulder: ridged top plate with a gold rim line, two smaller plates lapped under it. Modelled at the shoulder joint, s = side."""
    out = []; ax = V((s*math.sin(math.radians(tilt)), 0, math.cos(math.radians(tilt)))); side = V((ax.z, 0, -ax.x))*s; fr = V((0, 1, 0))
    R = lambda h, rx, ry, dx=0: oval(ax*h+side*dx, ax, fr, rx, ry, 16, 0, .6)
    out.append(loft([R(-.165, .125, .135, .055), R(-.14, .142, .152, .055), R(-.03, .135, .145, .04)], COOL, .010, seed=seed, lip=0)); out.append(loft([R(-.095, .15, .165, .035), R(-.07, .165, .180, .035), R(.03, .15, .16, .02)], MAR, .010, seed=seed+1, lip=0))
    out.append(loft([R(-.025, .178, .196), R(.010, .192, .210), R(.050, .186, .204), R(.092, .165, .182), R(.128, .127, .142), R(.153, .075, .085), R(.164, .02, .024)], MAR, .012, ang=.75, seed=seed+2, lip=0)); out.append(sweep(R(.018, .190, .208), [(-.004, -.012), (.010, -.010), (.010, .010), (-.006, .014)], "e2a62c", up=ax))
    for a in (-1, 0, 1): d = Matrix.Rotation(math.radians(38*a), 3, ax) @ side; q = [ax*(.160*math.cos(b)+.004)+d*(.186*math.sin(b)) for b in (.35, .75, 1.12, 1.42)]; out.append(tube(q, [.009, .016, .017, .011], mul(MAR, 1.08), 4))
    return out
def fine(R):
    """Twice as many points on a closed ring, the new ones on the curve."""
    n = len(R); return [p for i in range(n) for p in (R[i], (R[i]+R[(i+1) % n])*.5625-(R[i-1]+R[(i+2) % n])*.0625)]
def helm(zc=2.0):
    """An open helm with a pointed brow and cheek plates; the face looks out from the shade inside."""
    N = 16; L = [(1.785, .118, .135), (1.82, .146, .168), (1.90, .170, .196), (1.975, .180, .207), (2.055, .181, .207), (2.115, .173, .198), (2.165, .156, .179), (2.21, .131, .151), (2.248, .098, .113), (2.275, .060, .070), (2.288, .020, .024)]; G = [oval((0, 0, z), UP, (0, 1, 0), rx, ry, N, .05 if z < 2.05 else .11, .3 if z < 2.05 else .0) for z, rx, ry in L]; f0 = N//4; hole = {0: (f0-1, f0), 1: (f0-1, f0), 2: (f0-2, f0-1, f0, f0+1), 3: (f0-2, f0-1, f0, f0+1)}
    G[1][f0-1] += V((-.030, 0, 0)); G[1][f0+1] += V((.030, 0, 0)); G[0][f0-1] += V((-.020, 0, 0)); G[0][f0+1] += V((.020, 0, 0)); G[2][f0-2] += V((-.010, .010, 0)); G[2][f0+2] += V((.010, .010, 0)); G[4][f0] += UP*.022
    G = [fine(g) for g in G]; N, f0 = 32, 8; hole = {r: [2*i+k for i in h for k in (0, 1)] for r, h in hole.items()}; mb = MB()      # twice as round as it was designed: no shadow teeth on a smooth skull
    for r in range(len(L)-1):
        for i in range(N):
            j = (i+1) % N
            if i in hole.get(r, ()): continue
            m = (G[r][i]+G[r][j]+G[r+1][i]+G[r+1][j])/4; mb.face((G[r][i], G[r][j], G[r+1][j], G[r+1][i]), [mul(MAR, .92+.02*r)]*2+[mul(MAR, .95+.02*r)]*2, V((m.x, m.y, .02 if r < 5 else .1)))
            for (p, q), (rr, cc) in (((G[r][j], G[r+1][j]), (r, j)), ((G[r+1][i], G[r][i]), (r, i-1))):      # the thickness of the plate beside the opening
                if cc % N in hole.get(rr, ()): inn = lambda v: V((v.x*.86, v.y*.86, v.z)); lip = lambda v: V((v.x*1.012, v.y*1.012, v.z)); w = (q-p).cross(UP); mb.face((p, q, inn(q), inn(p)), DEEP, V((0, .4, 0))-V((m.x, 0, 0)))
    mb.face(G[-1], mul(MAR, 1.05), UP)
    for i in hole[3]: p, q = G[4][i], G[4][i+1]; mb.face((p, q, V((q.x*.86, q.y*.86, q.z)), V((p.x*.86, p.y*.86, p.z))), DEEP, -UP)
    out = [mb.obj()]
    # brow band: a pointed carved rim over the eyes, all round; cheek rims; a keel over the skull
    N = 16; f0 = 4; br = [oval((0, 0, z), UP, (0, 1, 0), rx, ry, N, .06, .3) for z, rx, ry in ((2.036, .182, .208), (2.040, .200, .227), (2.082, .196, .222), (2.096, .178, .203))]
    for g in br: g[f0] += UP*.046; g[f0-1] += UP*.014; g[f0+1] += UP*.014
    br = [fine(g) for g in br]; N, f0 = 32, 8; b = MB()
    for r in range(3):
        for i in range(N): j = (i+1) % N; m = (br[r][i]+br[r][j])/2; b.face((br[r][i], br[r][j], br[r+1][j], br[r+1][i]), (DEEP, mix(MAR, "fffdf6", .5), MAR)[r], V((m.x, m.y, (-.3, 0, .3)[r])))
    out.append(b.obj()); gl = MB(); up_ = [[p+UP*q+V((p.x, p.y, 0)).normalized()*o for p in br[2]] for q, o in ((.012, -.012), (.024, -.004), (.034, -.018))]
    for r in range(2):
        for i in range(N): j = (i+1) % N; m = (up_[r][i]+up_[r][j])/2; gl.face((up_[r][i], up_[r][j], up_[r+1][j], up_[r+1][i]), ("e2a62c", "f6cf6c")[r], V((m.x, m.y, .15*r)))
    out.append(gl.obj("metal"))          # one thin gold line over the brow
    for s in (-1, 1): out.append(place(loft([oval((0, y, 0), (0, 1, 0), UP, r, r, 8) for y, r in ((0, .056), (.022, .052), (.034, .026))], "e2a62c", .006, kind="metal"), (s*.176, .015, 1.985), (0, 0, -90*s)))      # hinge discs at the temples
    for s in (-1, 1): out.append(tube([G[4][f0-4*s]*1, G[3][f0-4*s], G[2][f0-4*s], G[1][f0-2*s], G[0][f0-2*s]], [.012, .014, .014, .014, .010], mix(MAR, "fffdf6", .5), 5))
    # the face: broad brow, straight nose, closed mouth, strong chin; only the sockets, the nostrils and the short mouth line are dark
    f = MB(); SK = "f3ebdf"; H = [((0, .158), (.036, .158), (.080, .130), (.128, .07)), ((0, .150), (.030, .118), (.076, .108), (.122, .062)), ((0, .172), (.026, .140), (.074, .138), (.119, .07)), ((0, .198), (.027, .146), (.070, .136), (.114, .07)), ((0, .154), (.026, .147), (.064, .128), (.108, .063)), ((0, .160), (.026, .152), (.060, .124), (.103, .06)), ((0, .150), (.027, .145), (.058, .121), (.100, .058)), ((0, .161), (.024, .151), (.055, .118), (.096, .055)), ((0, .150), (.026, .142), (.052, .113), (.090, .05)), ((0, .170), (.034, .158), (.060, .114), (.084, .045)), ((0, .138), (.030, .124), (.052, .092), (.072, .03))]
    Z = (2.075, 2.014, 1.985, 1.950, 1.930, 1.914, 1.905, 1.896, 1.876, 1.846, 1.805); C = {(1, 1): DEEP, (1, 2): DEEP, (0, 1): "ded6ca", (0, 2): "d2cac0", (4, 0): "b3adb0", (4, 1): "c9c2bd", (6, 0): "75717d", (6, 1): "8d8991", (8, 0): "cfc8bf", (8, 1): "d6cfc6", (10, 0): SHD, (10, 1): SHD, (10, 2): SHD}
    for r in range(len(H)-1):
        for i in range(3):
            for s in (-1, 1): Q = ((r, i), (r, i+1), (r+1, i+1), (r+1, i)); f.face([V((s*H[a][b_][0], H[a][b_][1], Z[a])) for a, b_ in Q], [C.get(q, mul(SK, .80) if q[1] == 3 else mul(SK, .93) if q[1] == 2 else SK) for q in Q], (s*.3, 1, 0))
    out.append(spare(f.obj())); e = MB()
    for s in (-1, 1): e.face([V((s*x, y, z)) for x, y, z in ((.028, .131, 2.004), (.050, .128, 1.999), (.078, .118, 2.012), (.050, .129, 2.017))], "ice", (s*.2, 1, 0))
    out.append(e.obj("glow_magic")); return out
def plume(c="2a5cc2", sides=12):
    """One great carved plume that rises from the crown of the helm and sweeps back over the neck: deep grooves between its strands, three curled ends."""
    out = []; mb = MB()
    def strand(P, rad, wide, ph=0.0, lobes=7):
        P = [V(p) for p in P]; N = lobes*2; G = []
        for i, p in enumerate(P):
            d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); u = V((1, 0, 0)); w = u.cross(d); G.append([p+(u*math.cos(a)*wide+w*math.sin(a))*rad[i]*(1.12 if k % 2 == 0 else .74) for k, a in ((k, 2*NP*(k+.5+ph)/N) for k in range(N))])
        for i in range(len(P)-1):
            t = i/(len(P)-1); lo, hi = mix("16358a", c, .25+.3*t), mix(c, "5d97f0", .30+.35*t)
            for k in range(N): j = (k+1) % N; m = (G[i][k]+G[i][j])/2-P[i]; q = lambda n: hi if n % 2 == 0 else lo; mb.face((G[i][k], G[i][j], G[i+1][j], G[i+1][k]), [q(k), q(j), q(j), q(k)], m if m.length > 1e-4 else P[i+1]-P[i])
    strand(((0, .02, 2.245), (0, .045, 2.36), (0, .0, 2.475), (0, -.11, 2.545), (0, -.26, 2.535), (0, -.395, 2.44), (0, -.485, 2.29), (0, -.52, 2.13), (0, -.50, 2.01)), (.045, .085, .112, .124, .122, .110, .092, .062, .006), .74)
    for x, dy, dz in ((.055, -.03, .06), (-.055, -.05, -.04)): strand(((x*.5, -.26, 2.50+dz*.3), (x, -.42+dy, 2.42+dz), (x*1.5, -.55+dy, 2.30+dz), (x*1.8, -.60+dy, 2.17+dz)), (.07, .065, .045, .004), .7, .5, 4)
    return [spare(mb.obj())]
def cape(body, top=1.725, hem=.50, w0=.27, w1=.47, seed=2, nu=18, nv=7, c="2a5cc2"):
    """A heavy cloak from both shoulders: folds that open downward, a gold hem with stitches on both sides, a mid blue lining. body = what it hangs over: the cloth lies clear of it everywhere."""
    R = random.Random(seed); f1 = lambda u: math.cos(u*NP*3.5+.5)+.45*math.cos(u*NP*6.1+1.9); mb = MB(); sk = Skin(body); memo = {}
    def base(u, v):
        k = (round(u, 4), round(v, 4))
        if k in memo: return memo[k]
        w = w0+(w1-w0)*v**.75; f = f1(u); p = V((u*w+.10*v*v+.012*math.sin(v*5+u*3)*v, -.20-.045*min(1, v*9)-.13*v-.11*v*v+.11*u*u*(1-.55*v)+.034*f*(.12+v), top-(top-hem)*v-.028*v*f+.02*abs(u)*v-.035*u*u*(1-v)))
        lim = min((h[0].y for h in (sk.t.ray_cast(V((p.x+dx, -2, p.z+dz)), V((0, 1, 0))) for dx in (-.035, 0, .035) for dz in (-.05, 0, .04)) if h[0] and h[0].y < .05), default=9)-.030
        p.y = min(p.y, lim) if v < .72 else p.y; memo[k] = p; return p
    def p(u, v, th=0): return base(u, v)-V((0, th, 0))
    U = [-1+2*i/nu for i in range(nu+1)]; U[1], U[-2] = -.955, .955; VV = [j/nv for j in range(nv)]+[.945, 1.0]; VV[nv-1] = .885
    def cc(u, v, hemmed, k=1.0): f = max(0, min(1, (f1(u)+1.4)/2.8)); return mul(mix(mul("c98e22", .8), "f0bd48", 1-f), k) if hemmed else mul(mix("17398c", mix(c, "4a86ea", .45*(1-v)+.1), (1-f)**.8), k)
    for i in range(nu):
        for j in range(len(VV)-1):
            u0, u1, v0, v1 = U[i], U[i+1], VV[j], VV[j+1]; h = j == len(VV)-2 or i in (0, nu-1); q = ((u0, v0), (u1, v0), (u1, v1), (u0, v1)); mb.face([p(*a, .018) for a in q], [cc(*a, h) for a in q], (0, -1, .2)); mb.face([p(*a) for a in q], [cc(a[0], a[1], h, .80) if h else mix("1c47a4", "3a6fd2", max(0, min(1, (f1(a[0])+1.4)/2.8))) for a in q], (0, 1, -.2))
        for v, o in ((0, 1), (1, -1)): mb.face((p(U[i], v), p(U[i+1], v), p(U[i+1], v, .018), p(U[i], v, .018)), "f0bd48", (0, 0, o))
        if 0 < i < nu-1: a, b = p(U[i], .92, .022), p(U[i+1], .92, .022); m, d = a.lerp(b, .5), (b-a)*.28; mb.face((m-d-UP*.006, m+d-UP*.006, m+d+UP*.006, m-d+UP*.006), "fff0c0", (0, -1, .2))
    for j in range(len(VV)-1):
        for s in (-1, 1): mb.face((p(s, VV[j]), p(s, VV[j+1]), p(s, VV[j+1], .018), p(s, VV[j], .018)), "f0bd48", (s, 0, 0))
    return spare(mb.obj(name="cape")), base
def yoke(at):
    """The collar the cloak hangs from: a carved band between two gold lines over the shoulder blades, a round clasp with a blue stone at each end. at(u) = the top edge of the cloth."""
    mb, mt = MB(), MB(); U = [-1.02+2.04*i/12 for i in range(13)]; P = [at(max(-1, min(1, u)))+V((.02*u*(abs(u) > 1), 0, 0)) for u in U]; S = [(.012, -.062), (.030, -.052), (.036, .004), (.020, .034), (-.040, .040)]
    for a, b, i in zip(P, P[1:], range(99)):
        for (o0, z0), (o1, z1), c in zip(S, S[1:], (DEEP, "e2a62c", MAR if i % 2 else COOL, "f0bd48")):
            y = lambda p, o, z: V((p.x, p.y-.018-o, p.z+z)); (mt if c in ("e2a62c", "f0bd48") else mb).face((y(a, o0, z0), y(b, o0, z0), y(b, o1, z1), y(a, o1, z1)), c, (0, -(z1-z0)-.01, abs(o1-o0)+.3*(z1-z0)+(-.2 if c is DEEP else 0)))
    out = [mb.obj(), mt.obj("metal")]
    for s in (-1, 1): q = P[0 if s < 0 else -1]+V((s*.012, -.055, .005)); out += [aim(lathe([(.074, 0), (.078, .018), (.066, .032), (.050, .034), (.046, .026), (.0, .030)], color="e8b03a", sides=14, bevel=0, kind="metal"), q, (s*.35, -1, .55)), aim(lathe([(.040, .022), (.034, .040), (.0, .050)], color="3f7be0", sides=8, bevel=0), q, (s*.35, -1, .55))]
    return out
def shield(seed=1):
    """A great heater shield with a keel: thick chipped marble rim, gold line, blue field, gold star. Faces +Y, its middle at the origin."""
    out = [(0, .47), (.10, .435), (.24, .445), (.345, .485), (.365, .45), (.362, .30), (.335, .285), (.352, .24), (.335, .06), (.27, -.16), (.15, -.38), (0, -.56), (-.15, -.38), (-.235, -.235), (-.232, -.20), (-.27, -.16), (-.335, .06), (-.365, .28), (-.365, .45), (-.345, .485), (-.24, .445), (-.10, .435)][::-1]
    ks = [i for i, p in enumerate(out) if p[0] == 0]; F = lambda p, y: V((p[0], y-abs(p[0])*.30, p[1])); mb, mt = MB(), MB(); I = lambda d: inset(out, d); R0, R1, R2, R3, R4, R5 = out, out, I(.016), I(.062), I(.070), I(.086); Y = (-.03, .022, .038, .040, .022, .024); n = len(out)
    def band_(m, A, ya, B, yb, c, o):
        for i in range(n): j = (i+1) % n; a = F(A[i], 0)+F(A[j], 0); m.face((F(A[i], ya), F(A[j], ya), F(B[j], yb), F(B[i], yb)), c(a) if callable(c) else c, V((a.x*o[0], o[1], a.z*o[0])))
    band_(mb, R0, Y[0], R1, Y[1], lambda a: mul(MAR, .95 if a.z > 0 else .8), (1, 0)); band_(mb, R1, Y[1], R2, Y[2], lambda a: mix(MAR, "fffdf6", .8), (.6, 1)); band_(mb, R2, Y[2], R3, Y[3], MAR, (0, 1)); band_(mb, R3, Y[3], R4, Y[4], mul(SHD, .75), (-1, .4)); band_(mt, R4, Y[4], R5, Y[5], "e2a62c", (0, 1))
    a, b = ks; half = [list(range(a, b+1)), list(range(b, n))+list(range(0, a+1))]
    for h in half:
        s = 1 if sum(out[i][0] for i in h) > 0 else -1; mb.face([F(R5[i], Y[5]) for i in h], [mul("2a5cc2", (.78+.5*(R5[i][1]+.5))*(1.1 if s > 0 else .92)) for i in h], (s*.3, 1, 0)); mb.face([F(R4[i], -.012) for i in h], [mul("8b91a8", .75+.4*(R4[i][1]+.5)) for i in h], (s*-.3, -1, 0))
    band_(mb, R0, Y[0], R3, Y[0]-.008, lambda a: mul(MAR, .92 if a.z > 0 else .8), (0, -1)); band_(mb, R3, Y[0]-.008, R4, -.012, DEEP, (-1, -.4))      # the back: a raised rim, a cross brace, two arm straps with rivets
    B = lambda x, z, d=0.0: F((x, z), -.028-d); L = []
    for a, b, w in (((0, -.42), (0, .40), .062), ((0, .16), (.30, .20), .056), ((0, .16), (-.30, .20), .056)): L.append(along(cbox((w, .034, (B(*b)-B(*a)).length), color=MAR, ch=.010), B(*a), B(*b)-B(*a), (0, -1, 0)))
    L.append(place(cbox((.13, .05, .13), color=COOL, ch=.014), (0, -.045, .095)))
    for z in (.29, -.10):
        q = [B(-.235, z), B(-.17, z, .045), B(0, z, .062), B(.17, z, .045), B(.235, z)]
        for a, b in zip(q, q[1:]): L.append(along(cbox((.052, .016, (b-a).length+.006), color="8a5a36", ch=.004), a, b-a, (0, -1, 0)))
        for x in (-.235, .235): nail(mt, B(x, z, .010), (0, -1, 0), .020, "f0bd48")
    for x, z in ((0, .33), (0, -.34), (.26, .195), (-.26, .195)): nail(mt, B(x, z, .018), (0, -1, 0), .018, "f0bd48")
    o = join([mb.obj(), mt.obj("metal")]+L, "shield"); sk = Skin([o]); X = [place(star(.19, .055, .035, R2=.145), (0, .028, .06))]; cut = lambda x, z, d, l, sd, **k: X.append(crack(sk, (V((x, .02, z)), V((0, 1, 0))), d, l, seed=sd, **k))
    cut(-.20, .28, (.35, 0, -1), .22, 4, w=.011, c="15306f", light="7fa5ee", branch=False); cut(.20, -.02, (-.6, 0, -1), .2, 5, w=.011, c="15306f", light="7fa5ee", branch=False); return join([o]+X, "shield")
def greatsword(L=1.42, seed=1):
    """The blade along +Z, flat side toward +-Y, the grip round the origin: gold guard and pommel, wound grip; a carved steel-blue blade with a deep groove, four runes in it, bright worn edges and two sharp chips."""
    W = {1: [(.17, .134), (.60, .127), (.625, .082), (.70, .125), (1.14, .114), (L, 0)], -1: [(.17, .134), (.95, .119), (.985, .092), (1.005, .117), (1.14, .114), (L, 0)]}; mb = MB()
    lin_ = lambda T, z: next(a[1]+(b[1]-a[1])*(z-a[0])/(b[0]-a[0]) for a, b in zip(T, T[1:]) if z <= b[0]+1e-6); full = lambda z: lin_([(.17, .134), (1.14, .114), (L, 0)], z); th = lambda z: lin_([(.17, .044), (1.0, .034), (1.14, .031), (L, .003)], z); fu = lambda z: lin_([(.17, 0), (.19, 0), (.26, .036), (.95, .029), (1.07, 0), (L, 0)], z)
    for s in (1, -1):
        Z = sorted({z for z, _ in W[s]} | {.19, .26, .95, 1.07})
        for y in (1, -1):
            f_ = "7199cc" if s*y > 0 else "9dbfe6"; q = lambda z, x, d=0.0: V((s*x, y*max(0, th(z)*(1-.42*min(1, x/.13))-d), z)); e = lambda z: min(max(0, full(z)-.034), max(0, lin_(W[s], z)-.010)); o = V((s*.25, y, 0))
            for a, b in zip(Z, Z[1:]):
                g = lambda z: .86+.20*(z/L); mb.face((q(a, 0, .018*(fu(a) > 0)), q(b, 0, .018*(fu(b) > 0)), q(b, fu(b)*.62, .018*(fu(b) > 0)), q(a, fu(a)*.62, .018*(fu(a) > 0))), "2c4a86", (0, y, 0))          # the floor of the groove, its walls, the flat, the edge
                mb.face((q(a, fu(a)*.62, .018*(fu(a) > 0)), q(b, fu(b)*.62, .018*(fu(b) > 0)), q(b, fu(b)), q(a, fu(a))), "20376a" if s*y > 0 else "c9def6", (-s*.8, y, 0)); mb.face((q(a, fu(a)), q(b, fu(b)), q(b, e(b)), q(a, e(a))), [mul(f_, g(a)), mul(f_, g(b)), mul(f_, g(b)*1.08), mul(f_, g(a)*1.08)], o)
                mb.face((q(a, e(a)), q(b, e(b)), V((s*lin_(W[s], b), 0, b)), V((s*lin_(W[s], a), 0, a))), "f4faff" if s*y < 0 else "c3d8f0", (s, y*.8, 0))
    P = [mb.obj()]; g = MB()
    for y in (-1, 1):
        for z, k in ((.36, 1), (.52, .9), (.70, .95), (.86, .75)):
            h = .046*k; x = .0165*k; t = y*(th(z)-.0165); g.face((V((-x, t, z)), V((0, t, z-h)), V((x, t, z)), V((0, t, z+h))), "ice", (0, y, 0))
    P += [g.obj("glow_frost"), lathe([(.032, -.16), (.036, -.05), (.036, .03), (.031, .11)], color="2b3d78", sides=10, bevel=0)]+[torus(.036, .010, (0, 0, z), "1d2c5c", (7, 0, 0), 10, 4, "vc") for z in (-.12, -.075, .07)]
    G = [(0, .200), (-.05, .172), (-.15, .165), (-.24, .195), (-.315, .255), (-.345, .225), (-.29, .125), (-.17, .088), (-.05, .092), (0, .070), (.05, .092), (.17, .088), (.29, .125), (.345, .225), (.315, .255), (.24, .195), (.15, .165), (.05, .172)]
    P += [cprism2(G, .095, "e2a62c", .016, kind="metal", k=.45), loft([oval((0, 0, z), UP, (0, 1, 0), r, r*.8, 10) for z, r in ((-.27, .028), (-.245, .058), (-.205, .060), (-.175, .034))], "e2a62c", .008, kind="metal"), gem(.036, .09, (0, .045, .13), 4, "glow_frost"), gem(.036, .09, (0, -.045, .13), 4, "glow_frost")]
    return join(P, "Sword")
def feather(mb, p, d, n, l, w, c="f3ece0", bend=0.0, gold=.74, nick=None, dark=1, lo=False):
    """One carved wing feather from p along d with its flat side toward n: broad, raised rib, pale worn edges, a gold tip from `gold` of its length on (painted, not metal: metal goes brown in the shade). bend = sideways sweep, nick = (part of the length, side) of a cut in the edge, dark = the side in shade. 48 to 112 triangles."""
    d, n = V(d).normalized(), V(n); n = (n-d*n.dot(d)).normalized(); s = d.cross(n).normalized(); T = [(0, .34), (.24, .84), (.55, 1.0), (gold, .80), (1.0, 0)] if not lo else [(0, .40), (.36, .95), (.72, .92), (1.0, 0)]
    if nick: T = sorted(T+[(nick[0]-.02, .99), (nick[0], .991), (nick[0]+.055, .992)])
    Q = lambda k, x, y: p+d*l*T[k][0]+s*(x*w*(T[k][1]*(.66 if nick and abs(T[k][0]-nick[0]) < 1e-6 and x*nick[1] > 0 else 1))+bend*l*T[k][0]**2)+n*(y-.10*w*x*x)
    k_ = {1: (.80, .66), -1: (1.0, 1.04)} if dark > 0 else {-1: (.80, .66), 1: (1.0, 1.04)}
    for y in (1, -1):
        for k in range(len(T)-1):
            tip = T[k][0] >= gold-1e-6 and not lo; m = mb; g = lambda q: mix("8d93ad", c, min(1, .10+1.5*T[q][0])) if not tip else mix("d9982a", "f6c044", (T[q][0]-gold)/(1-gold)); a, b = g(k), g(k+1); r0, r1 = .017*(1-T[k][0]**3), .017*(1-T[k+1][0]**3)
            for x in (1, -1):
                e = .74; m.face((Q(k, 0, r0*y), Q(k+1, 0, r1*y), Q(k+1, x*e, r1*.45*y), Q(k, x*e, r0*.45*y)), [mul(a, k_[x][0]), mul(b, k_[x][0]), mul(b, k_[x][1]), mul(a, k_[x][1])], n*y)
                hi = "fffdf6" if not tip else "ffe08a"; m.face((Q(k, x*e, r0*.45*y), Q(k+1, x*e, r1*.45*y), Q(k+1, x, 0), Q(k, x, 0)), [mix(a, hi, .55), mix(b, hi, .8), mix(b, hi, .8), mix(a, hi, .55)], n*y+s*x*.25)
def wing(s):
    """A carved wing of the crowned knight, raised in a tall V: a gold leading arm that swings back and then forward, six broad long feathers and five short ones on either face, each turned further round its length than the last, so some always face the camera. s = side."""
    X = lambda x, y, z: V((s*x, y, z)); mb = MB(); J = [X(.05, -.36, 1.62), X(.21, -.45, 1.74), X(.37, -.53, 1.92), X(.49, -.58, 2.13), X(.55, -.59, 2.37), X(.575, -.55, 2.60)]
    def arm(t): t = max(0, min(1, t))*(len(J)-1); i = min(int(t), len(J)-2); a, b = J[i], J[i+1]; f = t-i; return a.lerp(b, f)
    def mid(A, B, C, q): a = V(A).lerp(V(B), q*2) if q < .5 else V(B).lerp(V(C), q*2-1); return X(*a).normalized()
    way = lambda q: mid((.24, .04, 1), (.76, -.48, .82), (.88, -.62, .28), q); face_ = lambda q: mid((-.04, 1, .02), (.50, .82, .16), (.12, .50, .85), q)
    for i in range(6): q = i/5; w = way(q); feather(mb, arm(1-.84*q)+w*.02, w, face_(q), (.70, .78, .78, .74, .64, .52)[i], .146-.014*q, (MAR, "f6f1e8")[i % 2], bend=.06*s, nick={1: (.60, s), 3: (.55, s)}.get(i), dark=s)
    for side in (1, -1):          # the short row, in front and behind
        for i in range(4): q = (i+.45)/4.6; w = way(q*.98); feather(mb, arm(.98-.78*q)+w*.03+face_(q)*.032*side, w, face_(q), (.42, .46, .44, .36)[i], .110, "ccd3e6", bend=.06*s, lo=True, dark=s)
    ga = tube([arm(t/8)+V((0, 0, 0)) for t in range(9)]+[X(.585, -.49, 2.71), X(.59, -.41, 2.78)], [.056, .056, .055, .055, .055, .056, .058, .056, .050, .034, .0], "f0b83c", 8, "metal"); L = [spare(mb.obj()), ga]
    for t in (.30, .72): a = arm(t); d = (arm(t+.05)-arm(t-.05)).normalized(); L.append(aim(lathe([(.066, -.020), (.080, -.010), (.080, .010), (.066, .020)], color="f3c95c", sides=8, bevel=0, kind="metal"), a, d))
    return join(L, "Wing"+("R" if s > 0 else "L"))
# ================================================================ a jointed arm: hand and blade say where, the elbow follows
def frame3(a, b): a = V(a).normalized(); b = V(b); b = (b-a*b.dot(a)).normalized(); return Matrix((a, b, a.cross(b))).transposed()
def elbow(S, H, l1, l2, pole):
    d = H-S; L = min(d.length, (l1+l2)*.985); d.normalize(); x = (l1*l1-l2*l2+L*L)/(2*L); h = math.sqrt(max(1e-6, l1*l1-x*x)); p = V(pole); p = (p-d*p.dot(d)).normalized(); return S+d*x+p*h, S+d*L
class SwordArm:
    """Turns poses (torso turn and shift, hand, blade direction, edge direction) into turns for Torso, Arm, Fore and Sword, frame by frame."""
    def __init__(s, hip, sh, el, hand, blade, edge): s.hip, s.sh, s.el, s.hd = hip, sh, el, hand; s.l1, s.l2 = (el-sh).length, (hand-el).length; s.n0 = (el-sh).cross(hand-el); s.U, s.F, s.B = frame3(el-sh, s.n0), frame3(hand-el, s.n0), frame3(blade, edge)
    def solve(s, rot, loc, hand, blade, edge, pole):
        T = Euler([math.radians(a) for a in rot]).to_matrix(); S = s.hip+V(loc)+T @ (s.sh-s.hip); E, H = elbow(S, V(hand), s.l1, s.l2, pole); n = (E-S).cross(H-E); U = frame3(E-S, n) @ s.U.transposed(); F = frame3(H-E, n) @ s.F.transposed(); B = frame3(blade, edge) @ s.B.transposed(); return T.transposed() @ U, U.transposed() @ F, F.transposed() @ B, H
    def play(s, keys, length):
        """keys: (time, ease, dict(rot, loc, hand, blade, edge, pole)); ease = how the way TO this key runs: in, out, io, lin. Returns keys for clip()."""
        E = dict(lin=lambda p: p, io=lambda p: p*p*(3-2*p), out=lambda p: 1-(1-p)**2.2); E["in"] = lambda p: p**1.8; out = [[], [], [], [], []]; prev = [None]*3; n = round(length*FPS); H = []
        for f in range(n+1):
            t = f/FPS; i = next((i for i in range(len(keys)-1) if t <= keys[i+1][0]+1e-6), len(keys)-2); (t0, _, a), (t1, e, b) = keys[i], keys[i+1]; p = E[e](max(0, min(1, (t-t0)/(t1-t0)))) if t1 > t0 else 1; L = lambda k: V(a[k]).lerp(V(b[k]), p); D = V(a["blade"]).normalized().slerp(V(b["blade"]).normalized(), p); ed = V(b["edge"]); ed = -ed if ed.dot(V(a["edge"])) < 0 and 0 else ed
            r = s.solve(L("rot"), L("loc"), L("hand"), D, V(a["edge"]).lerp(ed, p), L("pole")); out[0].append((t, tuple(L("rot")))); out[1].append((t, tuple(L("loc")))); H.append(r[3])
            for k in range(3): q = r[k].to_euler("XYZ", prev[k]) if prev[k] else r[k].to_euler("XYZ"); prev[k] = q; out[2+k].append((t, tuple(math.degrees(x) for x in q)))
        return out, H
# ================================================================ ice
ICE = {"light": ("2c86e6", "86dcff"), "mid": ("1766cc", "4fb6f8"), "deep": ("0c49a6", "2788e2")}; CROWN = {"light": "c2f6ff", "mid": "86e4ff", "deep": "4fbff8"}      # a face goes from its root colour to its shoulder colour; the crown above is paler
EDGE = "a8f2ff"; HALO, CORE = "glow_mana", "glow_frost"
def flame(mb, glow, F, w, h, seed, hue, k=1.0):
    """Light standing in the ice on one face: a pale heart in a blue halo, wide at the root, running out in a long vein. F(x, y) = the point at x (-1 to 1 across the face), y (0 to 1 up it) and lift. The ice round it glows and falls back to the face's own colour. glow = (halo, heart)."""
    R = random.Random(seed); Y = [0, .20, .42, .64, .84, 1.0]; W = [1.0, .98, .74, .42, .17, 0]; lean = R.uniform(-.22, .22)*w; mid = lambda y: lean*y*y*1.6; J = [1+R.uniform(-.14, .14) for _ in range(12)]; hot = lambda y: mix(mix("8ff0ff", hue(y*h), .15+.75*y**1.5), hue(y*h), 0 if y < .5 else .4*(y-.5))
    L = lambda s, q, j: [(mid(y)+s*w*a*q*J[i+j], y*h) for i, (y, a) in enumerate(zip(Y, W))]
    for s, j in ((-1, 0), (1, 6)):
        A, B = L(s, 1.75, j), L(s, 1.0, j); A = [(max(-.97, min(.97, x)), y*(1.10 if i == 5 else 1)) for i, (x, y) in enumerate(A)]
        for i in range(5): mb.face((F(*A[i], .0012), F(*A[i+1], .0012), F(*B[i+1], .0016), F(*B[i], .0016)), [hue(A[i][1]), hue(A[i+1][1]), hot(Y[i+1]), hot(Y[i])], F.n)
        A = B; B = [(mid(y), y*h) for y in Y]
        for i in range(5): glow[0].face((F(*A[i], .003), F(*A[i+1], .003), F(*B[i+1], .003), F(*B[i], .003)), "ice", F.n)
        A = [(mid(y*.84)+(x-mid(y))*.50, y*h*.84) for (x, _), y in zip(L(s, 1.0, j), Y)]; B = [(mid(y*.84), y*h*.84) for y in Y]
        for i in range(5): glow[1].face((F(*A[i], .006), F(*A[i+1], .006), F(*B[i+1], .006), F(*B[i], .006)), "ice", F.n)
class Face:
    """One flat face of a crystal, by x across it (-1 to 1) and y up it (0 to 1)."""
    def __init__(s, a, b, c, d, n): s.q, s.n = (a, b, c, d), n
    def __call__(s, x, y, lift=0.0): a, b, c, d = s.q; x = (x+1)/2; return a.lerp(b, x).lerp(d.lerp(c, x), y)+s.n*lift
def cut(r, h, at=(0,0,0), d=(0,0,1), sides=6, tip=.36, seed=0, foot=.78, e=.026, glow=None, light=(), split=(), tone_=1.0, star_=0):
    """A cut crystal from `at` along d: faces of one light, one middle and one deep value, rich blue at the root; bright bevels only on its true outer edges, thin at the root and broad at the shoulder; a pale clear crown with a chisel tip.
    light = {face: (width, height)}: light standing inside those faces (needs glow = (halo MB, heart MB)); split = faces with one long fracture; star_ = how far down from the tip a pale vein of light runs on the crown's faces."""
    R = random.Random(seed); mb = MB(); q = UP.rotation_difference(V(d).normalized()).to_matrix(); at = V(at); W = lambda p: at+q @ p; A = [2*NP*(i+R.uniform(-.16, .16))/sides+seed for i in range(sides)]; rr = [R.uniform(.90, 1.10) for _ in A]; light = dict(light)
    P = lambda k, z, a, s_: V((r*k*s_*math.cos(a), r*k*s_*math.sin(a), z)); lo = [P(foot, 0, a, s_) for a, s_ in zip(A, rr)]; up_ = [P(1.08, h*(1-tip), a, s_) for a, s_ in zip(A, rr)]; hi = [a.lerp(b, 1+R.uniform(-.15, .13)) for a, b in zip(lo, up_)]
    a0 = R.uniform(0, 6); tp = V((r*.20*math.cos(a0), r*.20*math.sin(a0), h)); w = r*.17; T = [tp+V((-math.sin(a0)*w, math.cos(a0)*w, 0)), tp+V((math.sin(a0)*w, -math.cos(a0)*w, -h*.03))]; V3 = ("light", "deep", "mid", "light", "mid", "deep") if sides == 6 else ("light", "deep", "mid", "light", "deep"); near = [min((0, 1), key=lambda k: (V((p.x, p.y, 0)).normalized()-(T[k]-tp).normalized()).length) for p in hi]
    for i in range(sides):
        j = (i+1) % sides; v = V3[i]; c0, c1 = (mul(x, tone_*R.uniform(.96, 1.04)) for x in ICE[v]); c0 = mix(c0, c1, .42 if glow and i in light else 0); a, b, c, d_ = lo[i], lo[j], hi[j], hi[i]; n = (b-a).cross(d_-a).normalized(); n = -n if n.dot(V((a.x+b.x, a.y+b.y, 0))) < 0 else n; o = q @ n; x0, x1 = (b-a).normalized(), (c-d_).normalized(); wb = min(e, .20*(b-a).length)
        I = [a+x0*wb*.25, b-x0*wb*.25, c-x1*wb*R.uniform(.8, 1.2), d_+x1*wb*R.uniform(.8, 1.2)]; el, eh = mix(c0, EDGE, .25), mix(c1, EDGE, .85)
        mb.face([W(p) for p in (a, I[0], I[3], d_)], [el, el, eh, eh], o); mb.face([W(p) for p in (b, I[1], I[2], c)], [mix(c0, EDGE, .10), mix(c0, EDGE, .10), mix(c1, EDGE, .38), mix(c1, EDGE, .38)], o); hue = lambda y, c0=c0, c1=c1: mix(c0, c1, max(0, min(1, y))**.9); F = Face(*[W(p) for p in I], o); hc = (lambda y, hue=hue, q=min(1, light[i][1]*1.04): mix("7ae6ff", hue(y), min(1, .15+.85*(y/q)**.85))) if glow and i in light else hue; ys = (0, light[i][1]*.5, .97, 1) if hc is not hue else (0, .5, 1)
        for y0, y1 in zip(ys, ys[1:]): mb.face((F(-1, y0), F(1, y0), F(1, y1), F(-1, y1)), [hc(y0), hc(y0), hc(y1), mix(hc(y1), EDGE, .12 if y1 == 1 else 0)], o)
        if glow and i in light: flame(mb, glow, F, *light[i], seed*7+i, hc)
        if i in split: y0, y1 = R.uniform(.62, .72), R.uniform(.84, .92); mb.face((F(-1, y0, .002), F(.1, (y0+y1)/2-.012, .002), F(1, y1, .002), F(.1, (y0+y1)/2+.022, .002)), [c1, mix(c1, EDGE, .75), c1, mix(c1, EDGE, .75)], o)
        g = CROWN[v]; Q = [hi[i], hi[j]]+([T[near[i]]] if near[i] == near[j] else [T[near[j]], T[near[i]]]); n = V((0, 0, 0))          # the crown: a pale facet inside one bright line
        for x, y in zip(Q, Q[1:]+Q[:1]): n += x.cross(y)
        n = (n if n.z > 0 else -n).normalized(); C = sum(Q, V())/len(Q); K = [p+(C-p).normalized()*min(e*(.95, .30, .40, .24)[k], (C-p).length*.3) for k, p in enumerate(Q)]; o = q @ n
        for k in range(len(Q)): l = (k+1) % len(Q); mb.face([W(p) for p in (Q[k], Q[l], K[l], K[k])], mix(g, "c8faff", .9) if k == 0 else mix(g, "e4fdff", .6 if k == len(Q)-1 else .12), o)
        gr = mix("c8faff", g, .25) if star_ else g; mb.face([W(p) for p in K], [mix(g, c1, .45)]*2+[gr]*(len(K)-2), o)
        if star_ and glow:          # light gathers in the tip and runs down the middle of each face
            tp_ = sum(K[2:], V())/len(K[2:]); dn = (K[0]+K[1])/2-tp_; sd = (K[1]-K[0]).normalized(); L_ = star_*(1.0, .72, .86)[i % 3]; w_ = (K[1]-K[0]).length*.085*(1.25 if v != "deep" else .8); q_ = lambda x, y: W(tp_+dn*y+sd*x*w_+n*.003)
            glow[1].face([q_(0, .03), q_(-1, .20*L_/.5), q_(-.45, .55*L_/.5), q_(0, L_*1.6), q_(.45, .55*L_/.5), q_(1, .20*L_/.5)], "ice", o)
    return spare(mb.obj(name="cut"))
def icicles(at, hs, w=.05, seed=None, sides=5):
    """Icicles under a ledge, one for each length in hs, hanging from a knob of snow: at = (point, outward). ~25 triangles each."""
    R = rng(seed); p, o = at; s = o.cross(UP).normalized(); mb = MB()
    for i, h in enumerate(hs):
        x = (i-(len(hs)-1)/2)*w*R.uniform(.85, 1.15); r = .014+.085*h; c = p+s*x; g = [[c+(s*math.cos(a)+o*math.sin(a))*r*k-UP*z for a in (2*NP*q/sides for q in range(sides))] for k, z in ((.7, -.04), (1.15, -.012), (.80, h*.22))]
        for q in range(sides):
            j = (q+1) % sides; m = (g[1][q]+g[1][j])/2-c; mb.face((g[0][q], g[0][j], g[1][j], g[1][q]), "ffffff", m+UP*.02); mb.face((g[1][q], g[1][j], g[2][j], g[2][q]), ["fbfeff"]*2+["9fd8f4"]*2, m); mb.face((g[2][q], g[2][j], c-UP*h), ["9fd8f4", "8accf0", "f4fdff"], m)
        mb.face(g[0], "ffffff", UP)
    return spare(mb.obj(name="icicles"))
def splinter(r, up, down, at, seed=0, sides=5):
    """A small floating piece of ice, pointed at both ends, `at` its middle; three values and bright edges. ~60 triangles."""
    R = random.Random(seed); mb = MB(); at = V(at); G = [at+V((r*R.uniform(.85, 1.15)*math.cos(a), r*R.uniform(.85, 1.15)*math.sin(a), R.uniform(-.12, .12)*up)) for a in (2*NP*(i+R.uniform(-.12, .12))/sides for i in range(sides))]
    for i in range(sides):
        a, b = G[i], G[(i+1) % sides]; m = (a+b)/2-at; m.z = 0; v = ("light", "deep", "mid", "light", "deep")[i % 5]
        for t, c in ((at+UP*up, CROWN[v]), (at-UP*down, ICE[v][1])): o = m+(t-at)*.3; x = a.lerp(b, .16); mb.face((a, x, t), EDGE, o); mb.face((x, b, t), [mix(c, ICE[v][1], .3), mix(c, ICE[v][1], .3), c], o)
    return spare(mb.obj(name="splinter"))
def rime(ang, wide, r0, seed=1, thick=.024, n=9):
    """Frost creeping outward: a lobed sheet of rime that runs from the basin over the steps to the ground, ang = its middle, wide = degrees. sk is what it lies on: rime(...)(sk). ~160 triangles."""
    def lay(sk):
        R = random.Random(seed); mb = MB(); K = [.0, .22, .42, .62, .80, .95]; S = []; ph = R.uniform(0, 6)
        for i in range(n):
            t = i/(n-1); a = math.radians(ang+wide*(t-.5)); env = math.sin(NP*(.06+.88*t))**.6; lob = .62+.38*(.5+.5*math.cos(i*2.1+ph)); reach = min(.80, r0+(.80-r0)*env*lob*1.12); d = V((math.cos(a), math.sin(a), 0)); row = []
            for k, q in enumerate(K):
                r = r0+(reach-r0)*q; z = max(sk.on(d.x*(r+e), d.y*(r+e))[0].z for e in (-.012, 0, .02)); row.append(d*r+UP*(z+thick*(1.0 if k < 5 else .25)*(.7+.6*env)))
            row.append(d*(reach+.004)+UP*(sk.on(d.x*(reach+.01), d.y*(reach+.01))[0].z-.004)); S.append(row)
        for a, b in zip(S, S[1:]):
            for k in range(len(K)):
                drop = (a[k].z-a[k+1].z) > .035; c0, c1 = ("fbfdff", "fbfdff") if not drop else ("e4f2fd", "a9cdee"); o = V(((a[k].x+b[k].x), (a[k].y+b[k].y), 0)).normalized(); mb.face((a[k], a[k+1], b[k+1], b[k]), [c0, c1, c1, c0] if k < 5 else ["dff0fd", "8fbfe8", "8fbfe8", "dff0fd"], UP+o)
        for row, sg in ((S[0], -1), (S[-1], 1)):
            for k in range(len(K)): d = V((row[0].x, row[0].y, 0)).normalized(); s = V((-d.y, d.x, 0))*sg; mb.face((row[k], row[k+1], row[k+1]-UP*thick*1.5, row[k]-UP*thick*1.5), "a9cdee", s+UP*.1)
        return spare(mb.obj(name="rime"))
    return lay
def drift(r, h, z, seed=1, n=22, top=.0):
    """A low bank of packed snow round the roots of the ice, uneven at the rim."""
    R = random.Random(seed); mb = MB(); J = [R.uniform(.88, 1.06) for _ in range(n)]; S = [(1.0, 0), (.93, .55), (.74, .92), (.40, 1.0)]; G = [[V((r*k*(1+(J[i]-1)*(1.4-k*.4))*math.cos(2*NP*i/n), r*k*(1+(J[i]-1)*(1.4-k*.4))*math.sin(2*NP*i/n), z+h*q*(.75+.5*(J[i]-.88)/.18))) for i in range(n)] for k, q in S]
    for a, b, c0, c1 in zip(G, G[1:], ("b4d2f0", "e6f3fd", "ffffff"), ("e6f3fd", "ffffff", "9fe6ff")):
        for i in range(n): j = (i+1) % n; m = (a[i]+a[j])/2; mb.face((a[i], a[j], b[j], b[i]), [c0, c0, c1, c1], V((m.x, m.y, .2)))
    return spare(mb.obj(name="drift"))
