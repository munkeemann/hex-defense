"""Parts of the Bear Cannon, the Wizard Spire, the Wall of Light and their shots (used by towers.py). Built on craft.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
BZ, BZD, BZL = "a25829", "3d1c0c", "f3b56c"          # bear bronze: body, recess, worn edge
OAK, OAKD = "8a5a30", "5e3a1f"; SOOT = "231a18"; GOLDL = "f8cf66"; HIDE = "vc"          # the hide is carved and painted, only the fittings shine: bare metal made the snout look like plastic
smooth = lambda a, b, x: (lambda t: t*t*(3-2*t))(max(0, min(1, (x-a)/(b-a))))
def gild():
    """Painted gold: every gold face leaves the mirror-like metal for bright matte paint, sunny above and warm orange below. Metal turns brown as soon as the evening shade falls on it. Call before finish()."""
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or not any(m and m.name == "metal" for m in o.data.materials): continue
        me = o.data; names = [m.name for m in me.materials]; src = names.index("metal"); la = me.color_attributes["Col"].data
        if "vc" not in names: me.materials.append(mat("vc")); names.append("vc")
        for p in me.polygons:
            if p.material_index != src: continue
            c = la[p.loop_indices[0]].color
            if not (c[0] > .16 and .40 < c[1]/c[0] < .90 and c[2]/c[0] < .42): continue
            z = p.normal.z; g = mix("d28314", "f8b524", smooth(-.7, .15, z)) if z < .15 else mix("f8b524", "ffdd62", smooth(.15, .85, z)); p.material_index = names.index("vc")
            for i in p.loop_indices: f = min(1.03, (la[i].color[0]/.80)**.6); la[i].color = (*mul(g, f), 1)
# ================================================================ carving
def lock(mb, sk, p, n, d, L=.2, w=.1, lift=.04, c=BZ, R=RND, con=.6):
    """One carved lock of fur: rooted flat, swelling, its cut tip standing off the skin. con = how far root and tip differ from the body colour (0 calm, 1 strong). ~14 triangles."""
    d = V(d); d = (d-n*d.dot(n)).normalized(); s = n.cross(d); cc = tone(c, .07, .5, R); bend = s*R.uniform(-.12, .12)*L; on = lambda q, l: sk.lay(q, n, l)
    A = [on(p+s*w*.40*e, -.004) for e in (-1, 1)]; C0 = on(p, .012+w*.08); M = [on(p+d*L*.50+bend*.3+s*w*.56*e, lift*.35) for e in (-1, 1)]; C1 = on(p+d*L*.48+bend*.3, lift*.55+w*.20); T = on(p+d*L+bend, lift)
    lo, hi = mul(cc, 1-.62*con), mix(mul(cc, 1.12), BZL, .62*con); mid = cc
    for i, e in ((0, -1), (1, 1)):
        k = 1+.13*con*e; mb.face((A[i], C0, C1, M[i]), [lo, mul(lo, 1.1), mul(mid, k*1.06), mul(mid, k)], n+s*e*.3); mb.face((M[i], C1, T), [mul(mid, k), mix(mul(mid, k*1.06), hi, .4), hi], n+s*e*.3)
        u = M[i]-n*(lift*.35+.03); v = T-n*(lift+.02)-d*L*.12; mb.face((A[i], M[i], u), mul(cc, .45), s*e); mb.face((M[i], T, v, u), [mul(cc, .66), mul(cc, .8), mul(cc, .34), mul(cc, .34)], s*e+d*.5)
        if L >= .2:           # a carved stroke down each half of a big lock
            q = lambda t, k: (C0.lerp(C1, t*2) if t < .5 else C1.lerp(T, t*2-1)).lerp(A[i].lerp(M[i], t*2) if t < .5 else M[i].lerp(T, t*2-1), k)+n*.0035
            for f in ((q(.16, .50), q(.5, .40), q(.5, .60)), (q(.5, .40), q(.5, .60), q(.84, .52))): mb.face(f, mul(cc, .40), n)
def furs(sk, rings, seed=1, c=BZ, kind="vc", slant=0.0):
    """Rows of locks round the Y axis. rings = [(y, centre z, count, from angle, to angle, length, width, lift, outward lean, contrast)], angle 90 = up. slant = how much further forward the rows run on top (the head is thrown back, the collar is not)."""
    R = rng(seed); mb = MB()
    for y, z0, n, a0, a1, L, w, lf, out, con in rings:
        for i in range(n):
            a = math.radians(a0+(a1-a0)*(i+.5+R.uniform(-.14, .14))/n); r = V((math.cos(a), 0, math.sin(a))); o = V((0, y+R.uniform(-.015, .015)+slant*max(0, math.sin(a)), z0)); h = sk.t.ray_cast(o+r*1.5, -r)
            if h[0] is None: continue
            p, nn = h[0], (h[1] if h[1].dot(r) > 0 else -h[1]); nn = (nn+r*.6).normalized(); d = V((0, -1, 0))+r*out+V((0, 0, -.30))*(1-abs(r.z)); k = R.uniform(.9, 1.12)
            lock(mb, sk, p, nn, d, L*k, w*R.uniform(.92, 1.10), lf*k, c, R, con)
    return mb.obj(kind, "fur")
def groove(sk, pts, n=UP, w=.016, c=BZD, light=BZL, kind="metal", lift=.004):
    """A carved line on a surface with a lit lower lip, thin at both ends."""
    n = V(n).normalized(); mb = MB(); P = [sk.lay(V(p), n, 0) for p in pts]; N = len(P); W = [w*math.sin(math.pi*(.06+.88*i/(N-1))) for i in range(N)]
    for i in range(N-1):
        d = (P[i+1]-P[i]).normalized(); s = n.cross(d)
        for o0, o1, cc, l in ((-.5, .5, c, lift), (.5, 1.15, light, lift*1.2)): mb.face([sk.lay(P[i]+s*W[i]*o0, n, l), sk.lay(P[i]+s*W[i]*o1, n, l), sk.lay(P[i+1]+s*W[i+1]*o1, n, l), sk.lay(P[i+1]+s*W[i+1]*o0, n, l)], cc, n)
    return mb.obj(kind, "groove")
def tooth(at, d, r=.03, l=.12, c="bone", bend=(0, 0, 0)):
    """A curved tooth: darker root, bright tip."""
    d = V(d).normalized(); at = V(at); b = V(bend); return tube([at-d*l*.12, at+d*l*.35+b*l*.12, at+d*l*.72+b*l*.5, at+d*l+b*l], [r, r*.95, r*.55, 0], lambda p, n: mix(mix(c, "a07a48", .75), mix(c, "snow", .45), smooth(.05, .65, (p-at).dot(d)/l)), 6)
def flame(at, d, r=.08, l=.3, sway=.25, kind="glow_fire", sides=6, seed=1, spin=0.0):
    """A licking tongue of fire, fat at the root, bent to one side at the tip."""
    R = rng(seed); at, d = V(at), V(d).normalized(); s = d.cross(V((.3, .2, 1))).normalized(); u = d.cross(s); a = R.uniform(0, 6.3)+spin; w = (s*math.cos(a)+u*math.sin(a))*sway*l
    return tube([at-d*l*.08, at+d*l*.14, at+d*l*.38+w*.22, at+d*l*.68+w*.35, at+d*l+w*1.1], [r*.6, r, r*.82, r*.4, 0], "gold", sides, kind)
def eye(sk, s, P, n, kind="glow_eye", rim=1.5):
    """A burning slanted eye in a dark socket: P = outline points for the right side, mirrored by s."""
    P = [V((s*p[0], p[1], p[2])) for p in P]; n = V((s*n[0], n[1], n[2])).normalized(); C = sum(P, V())/len(P); g, m = MB(), MB(); q = lambda k, l: [sk.lay(C+(p-C)*k, n, l) for p in P]
    a, b, e = q(rim, .002), q(1.0, .010), q(.62, .017); N = len(P)
    for i in range(N): j = (i+1) % N; m.face((a[i], a[j], b[j], b[i]), "1c0f08", n)
    g.face(b, "gold", n); w = (b[2]-b[0])*.13; t = (b[3]+b[4])/2-(b[0]+b[1])/2; o = (b[0]+b[1]*1.4+b[4]*1.2)/3.6; m.face([p+n*.006 for p in (o-w*.8, o-t*.42, o+w*.8, o+t*.42)], "2a0d04", n); return [m.obj("vc"), g.obj(kind)]
def planes(o, fn, angle=13, worn=.0, kind="vc", keep=lambda c, n: True):
    """Turns a smooth sculpted skin into broad hammered planes with crisp edges, each its own shade. worn = width of the bright rubbed line on every ridge."""
    m = o.modifiers.new("p", "DECIMATE"); m.decimate_type = "DISSOLVE"; m.angle_limit = math.radians(angle); m.delimit = set(); apply_mods(o); R = random.Random(2); o.data.materials.clear(); o.data.materials.append(mat(kind))
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 6]); la = bm.loops.layers.float_color.get(o.data.color_attributes[0].name); bm.normal_update()
    for f in bm.faces:
        c = f.calc_center_median(); q = mul(tone(fn(c, f.normal), .08, .5, R), 1+.20*max(-.6, f.normal.z)); f.smooth = False
        for l in f.loops: l[la] = (*q, 1)
    if worn:
        E = [e for e in bm.edges if len(e.link_faces) == 2 and e.is_convex and e.calc_face_angle(0) > .62 and all(keep(f.calc_center_median(), f.normal) for f in e.link_faces)]
        for f in bmesh.ops.bevel(bm, geom=E, offset=worn, segments=1, profile=.5, affect="EDGES", clamp_overlap=True)["faces"]:
            c = f.calc_center_median(); q = mix(fn(c, f.normal), BZL, .36); f.smooth = False
            for l in f.loops: l[la] = (*q, 1)
    bm.to_mesh(o.data); bm.free(); o.data.color_attributes[0].name = "Col"; return o
# ================================================================ the foot
def clump(ang, R, seed=1, k=1.0):
    """Moss, a grass tuft and two or three pebbles packed against the edge of the paving at one angle."""
    Q = rng(seed); a = math.radians(ang); d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); r = hex_r(a, R)+.035; at = d*r; out = []
    for x, q in ((0, .062), (.075*Q.choice((-1, 1)), .044)): out.append(spare(strip_down(ball(q*k, at+s*x*k-d*.012+UP*.004, lambda p, n: mix("6d8a3f", "93b04f", smooth(.3, .95, n.z)) if n.z > .2 else mix("48602f", "6d8a3f", max(0, n.z*4)), (1.25, 1.05, .62), 1, .35, seed, rot=(0, 0, ang)), -.1)))
    sg = Q.choice((-1, 1)); out.append(tuft(at+s*sg*.055*k+d*.015, .15*k, 6, .028, "84b446", seed)); L = [(-.095, .035), (-.045, .025)]+([(.115, .022)] if Q.random() < .6 else [])
    for x, q in L: out.append(pebble(at+s*sg*x*k+d*Q.uniform(-.005, .02), q*k, seed=seed*7+int(x*100)))
    return join(out, "clump")
def foot(seed, clumps, sink=(), moss=(), cracks=(), R=.765, c="f7f2e8"):
    """The paving a tower stands on, grown into its hexagon: one or two edge stones sunk and turned, small packed clumps at the corners. sink = angles; cracks = (angle, corner radius, heading, length)."""
    o = plinth(((R, .10), (.66, .08)), seed, c, cracks=(), moss=moss, chip=0); bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen = set(); I = []
    for v in bm.verts:
        if v.index in seen: continue
        st, L = [v], []; seen.add(v.index)
        while st:
            u = st.pop(); L.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w.index not in seen: seen.add(w.index); st.append(w)
        C = sum((u.co for u in L), V())/len(L); I.append((C, L))
    for k, ang in enumerate(sink):
        a = math.radians(ang); q = V((math.cos(a), math.sin(a), 0))*R*.8+UP*.06; C, L = min(((C, L) for C, L in I if math.hypot(C.x, C.y) > .45 and C.z < .1), key=lambda i: (i[0]-q).length); T = Matrix.Translation(C+V((0, 0, -.034 if k % 2 == 0 else -.022))-C.normalized()*.012) @ Matrix.Rotation(math.radians((4, -5)[k % 2]), 4, V((-C.y, C.x, 0)).normalized()) @ Matrix.Rotation(math.radians((3, -2.5)[k % 2]), 4, "Z") @ Matrix.Translation(-C)
        for u in L: u.co = T @ u.co
    bm.to_mesh(o.data); bm.free(); sk = Skin([o]); X = [o]
    for a, r, h, l in cracks:           # a thin broken line: two short pieces, the second a little to the side
        a, h = math.radians(a), math.radians(h); d = V((math.cos(h), math.sin(h), 0)); s = V((-d.y, d.x, 0)); p = V((math.cos(a), math.sin(a), 0))*hex_r(a, r)
        for q, m in ((p, .55), (p+d*l*.62+s*.012, .38)): X.append(crack(sk, sk.on(q.x, q.y), d, l*m, .008, 3+int(l*100), False))
    return join(X+[clump(a, R, seed*3+i, 1.12) for i, a in enumerate(clumps)], "foot")
# ================================================================ the bear
def snub(objs):
    """A bear, not a fox: everything in front of the eyes shorter and broader."""
    for o in objs:
        for v in o.data.vertices:
            t = max(0, v.co.y-.24); v.co.y -= t*.20; v.co.x *= 1+.24*min(1, t/.28)
    return objs
def bear_ear(s):
    """A thick round ear: closed furry back with three locks, a shallow warm cup in front. Stands upright once the head is thrown back."""
    q = lambda p: math.hypot(p.x, p.y); cup = lambda p, n: mix("6e3b1e", "94552c", smooth(.0, .07, q(p))) if q(p) < .078 and p.z > .0 else mix(BZ, BZL, .22) if n.z > .35 else tone(mix(BZ, BZD, .12), .09, .4)
    o = lathe([(0, -.105), (.060, -.098), (.110, -.062), (.136, -.008), (.132, .036), (.108, .056), (.078, .046), (.046, .026), (0, .018)], color=cup, sides=10, bevel=0, spin=.5)
    for p in o.data.polygons: p.use_smooth = False
    sk = Skin([o]); mb = MB(); R = rng(5+s)
    for x, y, l, w in ((-.055, .070, .15, .085), (.050, .078, .15, .085), (0, .035, .17, .095)):
        h = sk.t.ray_cast(V((x, y, -.4)), UP)
        if h[0]: lock(mb, sk, h[0], V((x*2, y*1.5, -1)).normalized(), V((x*1.2, -1, -.15)), l, w, .018, BZ, R, .5)
    for x, l in ((-.045, .10), (.04, .12)): lock(mb, sk, V((x, -.115, .045)), V((0, .1, 1)).normalized(), V((-x*1.5, 1, 0)), l, .085, .016, BZ, R, .4)          # tufts from the skull close the cup from below
    e = join([o, mb.obj()], "ear"); a, el = math.radians(26), math.radians(-24); return along(e, V((s*.285, .030, 1.305)), V((s*math.sin(a)*math.cos(el), math.cos(a)*math.cos(el), math.sin(el))), UP)
def lip(sk, c, z, a0, a1, n=18, r=.020, c0="3a1c12", c1="6b3a22"):
    """A dark rolled lip that follows the edge of the mouth."""
    P = []
    for i in range(n): a = math.radians(a0+(a1-a0)*i/(n-1)); d = V((math.cos(a), math.sin(a), 0)); h = sk.t.ray_cast(V((*c, z))+d*1.2, -d)[0]; P.append((h or V((*c, z))+d*.2)+d*.004)
    P = [P[0]]+[(P[i-1]+P[i]*2+P[i+1])/4 for i in range(1, n-1)]+[P[-1]]; return tube(P, [r*(.35+.65*min(1, 4*i/(n-1), 4*(1-i/(n-1)))) for i in range(n)], lambda p, q: col(c1 if q.z > .4 else c0), 6)
def bear_top():
    """Upper head looking along +Y, the roof of its mouth near z .84: broad hammered planes, big locks on cheeks and neck, a calm crown. -> (body parts, glow parts, bare skin)"""
    def fur(p, n):
        c = mix(BZ, BZD, .06+.30*smooth(.95, .6, p.z)); sn = smooth(.34, .56, p.y); c = mix(c, "bd8048", .42*sn*(1-smooth(.12, .20, abs(p.x)))); return "5a1410" if n.z < -.6 and p.y > .1 else c
    P = [ball(.38, (0, .0, .97), squash=(1.08, 1, .9)), ball(.36, (0, -.13, .87), squash=(1.08, .78, 1.0)), tube([(0, .15, .99), (0, .40, .965), (0, .60, .955)], [.27, .225, .19], sides=14), ball(.19, (0, .62, .965), squash=(1.12, .75, .86)), box((.23, .52, .16), (0, .42, .985), rot=(-5, 0, 0), bevel=.03, taper=.72)]
    for s in (-1, 1): P += [ball(.175, (s*.27, .09, .90)), ball(.12, (s*.19, .24, 1.17), squash=(1.25, 1.0, .62), rot=(0, s*24, 0)), ball(.125, (s*.16, .50, .885), squash=(.90, 1.3, .9))]
    cut = cprism([(.06, .30), (.10, .66), (.24, .80), (.50, .845), (1.0, .835), (1.0, .3)], .70, rot=(0, 0, 90))
    raw = fuse(P, .024, fur, 1500, 2, cut); sk = Skin([raw]); mouth = lambda c, n: not (n.z < -.5 and c.y > .1); skin = planes(raw, fur, 15, .009, HIDE, mouth); M = [skin]; G = []
    side = lambda y, a, z0=.95: (lambda r: (lambda h: h[0])(sk.t.ray_cast(V((0, y, z0))+r*1.5, -r)))(V((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))))
    F = []
    for a in (0, 180): f = (lambda lo, hi, a=a: (lo, hi) if a == 0 else (180-hi, 180-lo)); F += [(.21, .93, 2, *f(-36, 20), .30, .22, .055, .15, .85), (.07, .93, 3, *f(-48, 38), .30, .24, .080, .30, .85), (-.03, .90, 3, *f(-46, 44), .22, .24, .060, .30, .95)]
    M.append(furs(sk, F+[(-.03, .92, 4, 50, 130, .21, .17, .040, .05, .7), (.08, .95, 3, 58, 122, .16, .13, .025, 0, .4)], 3, kind=HIDE, slant=.10))
    cr, RC = MB(), rng(8)
    for s in (-1, 1):                         # brow, ear, snarl folds, carved strokes, eye
        b = [sk.on(s*x, y)[0]+UP*z for x, y, z in ((.030, .420, -.006), (.065, .392, .002), (.110, .358, .010), (.158, .318, .012), (.205, .270, .008), (.250, .215, .0), (.290, .160, -.010))]; M.append(tube(b, [.006, .028, .044, .050, .044, .030, .006], lambda p, n: mix(BZ, BZL, .10+.22*smooth(.3, .95, n.z)) if n.z > .25 else mul(BZ, .82) if n.z > -.25 else col(BZD), 9, HIDE))
        for x0, y0, l, w in ((.105, .335, .12, .070), (.165, .285, .13, .078), (.225, .215, .13, .074)): lock(cr, sk, sk.on(s*x0, y0)[0]+UP*.026, V((s*.35, .1, 1)).normalized(), V((s*.45, -1, 0)), l, w, .010, mix(BZ, BZL, .08), RC, .28)
        M.append(bear_ear(s))
        for k, (y, a1) in enumerate(((.430, 26), (.505, 22), (.575, 20))):
            Q = [side(y+.035*(t*2-1)**2-.05*t, 90+s*0-s*(16+(74-a1)*t)) for t in np.linspace(0, 1, 6)]; Q = [q for q in Q if q]
            M.append(tube(Q, [.004, .014, .018, .017, .012, .003], lambda p, n: mix(BZ, BZL, .30) if n.z > .45 else mul(BZ, .55), 5, HIDE)); M.append(groove(sk, [q+V((0, -.022, 0)) for q in Q], (s*.4, .1, 1), .015, BZD, mix(BZ, BZL, .25), HIDE))
        for x0, y0, l, w in ((.050, .275, .15, .062), (.128, .235, .14, .066), (.070, .145, .13, .070), (.200, .165, .12, .062)): lock(cr, sk, sk.on(s*x0, y0)[0], V((s*.3, 0, 1)).normalized(), V((s*.22, -1, 0)), l, w, .013, BZ, RC, .5)
        G += eye(sk, s, [(.085, .398, 1.06), (.155, .372, 1.045), (.245, .278, 1.075), (.235, .275, 1.115), (.15, .352, 1.095)], (.45, .75, .5))
    M.append(cr.obj(HIDE)); M.append(lip(sk, (0, .40), .862, -28, 208, 20))
    pits = MB()
    for s in (-1, 1):          # whisker pits
        for y, a in ((.655, 58), (.60, 66), (.645, 74), (.585, 82), (.545, 72)):
            r = V((math.sin(math.radians(a))*s, 0, math.cos(math.radians(a)))); h = sk.t.ray_cast(V((0, y, .93))+r*1.2, -r)
            if h[0]: u = V((0, 1, 0)); v = h[1].cross(u).normalized(); pits.face([h[0]+h[1]*.004+(u*math.cos(k*1.2566)+v*math.sin(k*1.2566))*.0095 for k in range(5)], BZD, h[1])
    M.append(pits.obj())
    nose = join([cprism([(-.110, .050), (-.06, .068), (.06, .068), (.110, .050), (.090, -.035), (.03, -.075), (-.03, -.075), (-.090, -.035)][::-1], .10, color="2b2a33", ch=.040, kind="metal")]+[ball(.024, (s*.055, .053, -.012), "0c0c10", (1.2, .6, .8), 1, kind="metal") for s in (-1, 1)]+[cprism([(-.045, 0), (.045, 0), (.028, .016), (-.028, .016)], .012, (0, .040, .052), "7d8398", ch=0, kind="metal")], "nose"); place(nose, (0, .765, .992), (14, 0, 0)); M.append(nose)
    T = []
    for s in (-1, 1): T += [tooth((s*.135, .635, .855), (s*.10, .10, -1), .044, .235, bend=(0, -.18, 0)), tooth((s*.045, .705, .85), (0, .12, -1), .026, .085), tooth((s*.085, .685, .85), (s*.05, .1, -1), .022, .075)]+[tooth((s*x, y, .85), (s*.08, 0, -1), .03, l) for x, y, l in ((.185, .52, .10), (.20, .43, .12), (.215, .34, .10))]
    return snub(M), snub(G+T)
def bear_jaw():
    """Lower jaw round the hinge at y .02, z .60, lying level. -> parts"""
    def fur(p, n):
        if n.z > .55 and abs(p.x) < .15 and p.y < .60: return col("9c1f18")
        return mix(BZ, BZD, .10+.32*smooth(.52, .36, p.z))
    P = [tube([(0, -.02, .50), (0, .28, .455), (0, .50, .445)], [.24, .21, .18], sides=14), ball(.18, (0, .52, .45), squash=(1.08, .75, .72)), ball(.17, (.17, .04, .54)), ball(.17, (-.17, .04, .54)), ball(.1, (0, .56, .38))]
    cut = cprism([(-.3, .66), (.02, .60), (.14, .545), (.9, .545), (.9, .95), (-.3, .95)], .8, rot=(0, 0, 90)); raw = fuse(P, .024, fur, 700, 2, cut); sk = Skin([raw]); M = [planes(raw, fur, 15, .009, HIDE, lambda c, n: n.z < .5)]
    M.append(furs(sk, [(.24, .52, 3, 178, 232, .24, .18, .055, .35, .95), (.24, .52, 3, 308, 362, .24, .18, .055, .35, .95), (.06, .52, 3, 168, 236, .28, .22, .070, .5, .95), (.06, .52, 3, 304, 372, .28, .22, .070, .5, .95)], 5, kind=HIDE)); M.append(lip(sk, (0, .36), .532, -22, 202, 16, .018))
    M.append(ball(.105, (0, .36, .535), "c23a35", (.95, 1.75, .36))); M.append(groove(Skin([M[-1]]), [(0, y, .56) for y in (.2, .28, .36, .44, .5)], UP, .02, "7a1a1a", "e8736a", "vc"))
    for s in (-1, 1): M += [tooth((s*.125, .575, .53), (s*.12, .12, 1), .042, .19, bend=(0, -.12, 0)), tooth((s*.042, .64, .53), (0, .1, 1), .024, .07), tooth((s*.08, .62, .53), (0, .1, 1), .022, .065)]+[tooth((s*x, y, .535), (s*.05, 0, 1), .029, l) for x, y, l in ((.165, .47, .09), (.18, .38, .10), (.19, .29, .085))]
    return snub(M)
# ================================================================ cannon: barrel, carriage, wheel
def lay_y(o, z=.80): return place(o, (0, 0, z), (90, 0, 0))          # something built upwards ends up pointing backwards (-Y), axis at height z
def staves(r0, r1, z0, z1, n=12, seed=1):
    """A barrel of oak staves standing on end, each its own shade, with grain."""
    R = rng(seed); mb = MB()
    for i in range(n):
        a0, a1 = 2*math.pi*i/n, 2*math.pi*(i+1)/n; g = .012; cc = tone(R.choice((OAK, "96643a", "7c4f2a")), .09, .7, R); e = R.uniform(-.006, .006); P = lambda t, z, d=0: (lambda a, r: V((math.cos(a)*r, math.sin(a)*r, z)))(a0+g+(a1-a0-2*g)*t, (r0+(r1-r0)*(z-z0)/(z1-z0)+.02*math.sin(math.pi*(z-z0)/(z1-z0))+e+d)*(1 if .05 < t < .95 else .975))
        Z = [z0, (z0+z1)/2, z1]; T = (0, .1, .9, 1); m = V((math.cos((a0+a1)/2), math.sin((a0+a1)/2), 0))
        for u, v in zip(Z, Z[1:]):
            for j in range(3): mb.face((P(T[j], u), P(T[j+1], u), P(T[j+1], v), P(T[j], v)), mul(cc, 1.25) if j == 2 else mul(cc, .6) if j == 0 else cc, m)
        grain(mb, lambda x, y: P(.5+y, z0+x, .004), z1-z0, .8, 2, cc, R)
    return join([mb.obj(), lathe([(r0-.03, z0), (r1-.03, z1)], color="2c1a0e", sides=n, bevel=0)], "staves")
def wheel(r=.33, w=.10, n=6, seed=1):
    """A heavy dwarven wheel, axle along X, outside toward +X: iron tyre with nails, wooden rim in pieces, thick spokes, iron hub."""
    R = rng(seed); mt, wd = MB(), MB(); N = 18; ri, rf = r-.035, r-.115; pt = lambda a, q, x: V((x, math.cos(a)*q, math.sin(a)*q))
    for i in range(N):
        a, b = 2*math.pi*i/N, 2*math.pi*(i+1)/N; m = pt((a+b)/2, 1, 0); cc = tone("687084", .10, .4, R); j = R.uniform(-.004, .004)
        mt.face((pt(a, r+j, -w/2), pt(b, r+j, -w/2), pt(b, r+j, w/2-.014), pt(a, r+j, w/2-.014)), cc, m); mt.face((pt(a, r+j, w/2-.014), pt(b, r+j, w/2-.014), pt(b, r-.014, w/2), pt(a, r-.014, w/2)), mix(mul(cc, 1.6), "snow", .25), m+V((1, 0, 0))); mt.face((pt(a, r-.014, w/2), pt(b, r-.014, w/2), pt(b, ri-.012, w/2), pt(a, ri-.012, w/2)), mul(cc, 1.05), (1, 0, 0)); mt.face((pt(a, ri-.012, w/2), pt(b, ri-.012, w/2), pt(b, ri-.012, w/2-.03), pt(a, ri-.012, w/2-.03)), mul(cc, .5), -m)
        if i % 2: nail(mt, pt((a+b)/2, r-.027, w/2), V((1, 0, 0)), .014, mul("steel", 1.1))
    F = lambda i: 2*math.pi*i/n
    for i in range(n):          # the rim in curved pieces
        cc = tone("9b6a3a", .1, .7, R); A = [F(i)+.03+(F(1)-.06)*k/3 for k in range(4)]
        for a, b in zip(A, A[1:]): m = pt((a+b)/2, 1, 0); x = w/2-.022; wd.face((pt(a, ri, x), pt(b, ri, x), pt(b, rf, x), pt(a, rf, x)), [mul(cc, 1.08), mul(cc, 1.08), mul(cc, .92), mul(cc, .92)], (1, 0, 0)); wd.face((pt(a, rf, x), pt(b, rf, x), pt(b, rf, -w/2+.02), pt(a, rf, -w/2+.02)), mul(cc, .7), -m); wd.face((pt(a, ri, -w/2+.02), pt(b, ri, -w/2+.02), pt(b, rf, -w/2+.02), pt(a, rf, -w/2+.02)), mul(cc, .6), (-1, 0, 0))
        for a, sg in ((A[0], -1), (A[-1], 1)): t = pt(a, 1, 0); wd.face((pt(a, ri, w/2-.022), pt(a, rf, w/2-.022), pt(a, rf, 0), pt(a, ri, 0)), mul(cc, .45), V((0, -t.z, t.y))*sg)
    out = [mt.obj("metal"), wd.obj()]
    for i in range(n): a = F(i+.5); out.append(beam(pt(a, .05, .0), pt(a, rf+.012, .0), .062, .05, "c08a50", (1, 0, 0), 1, False, seed*9+i))
    hub = lathe([(.082, -w*.6), (.092, w*.28), (.092, w*.46), (.07, w*.56), (.05, w*.62), (.05, w*.80), (.03, w*.9), (0, w*.92)], color=lambda p, n: mul("687084", 1.35 if n.z > .3 else .95), sides=10, bevel=0, kind="metal"); return join(out+[place(hub, rot=(0, 90, 0))], "wheel")
def cheek(seed=1):
    """One side of the carriage in the YZ plane, outside toward +X: stepped oak, a royal blue painted field, an iron edge with nails."""
    O = [(-.80, .24), (-.62, .215), (.34, .24), (.40, .36), (.33, .56), (.12, .64), (-.18, .60), (-.42, .48), (-.80, .36)]; t = .085; mb, mt = MB(), MB(); R = rng(seed); I, J = inset(O, .016), inset(O, .050); n = len(O); q = lambda p, x: V((x, p[0], p[1])); C = (sum(p[0] for p in O)/n, sum(p[1] for p in O)/n)
    for i in range(n):
        j = (i+1) % n; o = V((0, O[j][1]-O[i][1], -(O[j][0]-O[i][0]))); top = o.z > .02; mb.face((q(O[i], -t/2), q(O[j], -t/2), q(O[j], t/2-.012), q(O[i], t/2-.012)), OAKD if not top else "9a6636", o); mb.face((q(O[i], t/2-.012), q(O[j], t/2-.012), q(I[j], t/2), q(I[i], t/2)), mul("b07c46", 1.1 if top else .8), o+V((1, 0, 0)))
        mb.face((q(I[i], t/2), q(I[j], t/2), q(J[j], t/2), q(J[i], t/2)), tone(OAK, .06, .5, R), (1, 0, 0)); mb.face((q(J[i], t/2), q(J[j], t/2), q(J[j], t/2-.012), q(J[i], t/2-.012)), "2a1a10", (0, C[0]-(O[i][0]+O[j][0])/2, C[1]-(O[i][1]+O[j][1])/2))
        if top: a, b = V(q(O[i], 0)), V(q(O[j], 0)); u = o.normalized()*.012; mt.face((a+u+V((-t/2-.006, 0, 0)), b+u+V((-t/2-.006, 0, 0)), b+u+V((t/2+.006, 0, 0)), a+u+V((t/2+.006, 0, 0))), mul("687084", .95), o); mt.face((a+u+V((t/2+.006, 0, 0)), b+u+V((t/2+.006, 0, 0)), b-u*1.6+V((t/2+.006, 0, 0)), a-u*1.6+V((t/2+.006, 0, 0))), mix("687084", "snow", .25), (1, 0, 0)); nail(mt, (a+b)/2+u+V((0, 0, 0)), o, .016, "steel")
    mb.face([q(p, t/2-.012) for p in J], "royal", (1, 0, 0)); mb.face([q(p, -t/2) for p in O], OAKD, (-1, 0, 0)); return join([mb.obj(), mt.obj("metal")], "cheek")
def turntable(r=.565, z=.18, seed=2):
    """A round oak platform with an iron rim the cannon turns on."""
    R = rng(seed); mb = MB(); n = 8; h = .035
    for i in range(n):
        x0, x1 = -r+2*r*i/n+.005, -r+2*r*(i+1)/n-.005; cc = tone(R.choice((OAK, "96643a", "a5713f")), .08, .6, R); y = lambda x: math.sqrt(max(0, (r-.02)**2-x*x)); P = [V((x0, -y(x0), z+h)), V((x1, -y(x1), z+h)), V((x1, y(x1), z+h)), V((x0, y(x0), z+h))]; mb.face(P, [mul(cc, .9), mul(cc, 1.05), mul(cc, 1.05), mul(cc, .9)], UP); grain(mb, lambda a, b, m=(x0+x1)/2, Y=y((x0+x1)/2): V((m+b, -Y+a, z+h+.003)), 2*y((x0+x1)/2), x1-x0, 2, cc, R)
    return join([mb.obj(), lathe([(r-.02, z), (r-.02, z+h-.004)], color="24160d", sides=20, bevel=0), hoop(r-.012, z, h+.012, 20, 10, "687084", d=.014, seed=seed)], "turntable")
# ================================================================ magic: crystals, stars, runes
def cut_crystal(r, up, down, sides=6, seed=1, glow="glow_magic", c0="124fd0", c1="55b9fa", spin=0.0):
    """A double-ended cut stone round the origin: every face its own shade, a light worn girdle, glowing windows on every second face."""
    R = rng(seed); mb, g = MB(), MB(); pt = lambda i, q, z: V((q*math.cos(2*math.pi*(i+spin)/sides), q*math.sin(2*math.pi*(i+spin)/sides), z)); T, B = V((0, 0, up)), V((0, 0, -down)); h = min(up, down)*.16
    for i in range(sides):
        a, b, c, d = pt(i, r, h), pt(i+1, r, h), pt(i+1, r*.96, -h), pt(i, r*.96, -h); m = (a+b); f = (.15, .75, .4, .95, .3, .6)[i % 6]
        mb.face((d, c, b, a), mix(c1, "snow", .6), m); mb.face((a, b, T), [mix(c0, c1, f), mix(c0, c1, f), mix(c1, "snow", .10+.42*f)], m+UP*r); mb.face((d, c, B), [mix(c0, c1, f*.7), mix(c0, c1, f*.7), mul(c0, .8)], m-UP*r)
        for tri, k in (((a, b, T), .62), ((d, c, B), .55)):
            if (i % 2 == 0) == (k > .6): C = sum(tri, V())/3; n = (tri[1]-tri[0]).cross(tri[2]-tri[0]).normalized(); n = n if n.dot(m) > 0 else -n; g.face([C+(p-C)*k+n*.004 for p in tri], c1, n)
    return join([mb.obj(), g.obj(glow)], "cut")
def star_ring(R1=.36, R2=.27, n=8, w=.045, t=.028, c="gold", sym=4):
    """A crown seen from above: a flat star-shaped frame with a ridge, long and short points, lying flat."""
    mb, g = MB(), MB(); N = 2*n; L = []; q = lambda i, r: V((math.cos(math.pi*i/n)*r, math.sin(math.pi*i/n)*r, 0)); base = R2*.80
    for i in range(N): r = (R1 if (i//2) % 2 == 0 else R2) if i % 2 == 0 else base; k = w*(1.6 if i % 2 == 0 else .9); L.append((q(i, r), q(i, (r+base-k)/2 if i % 2 == 0 else base-k*.5), q(i, base-k)))
    for i in range(N):
        a, b = L[i], L[(i+1) % N]; cc = mul(c, (1.0, .93, 1.06, .97)[i*sym//N % 1 or i % 4]); o = a[0]+b[0]
        for s in (1, -1): z = UP*t*s*.6; mb.face((a[0], b[0], b[1]+z, a[1]+z), mix(mul(cc, 1.1), "ffe9ae", .35 if i % 2 else .1) if s > 0 else mul(cc, .8), UP*s*2+o); (g if s > 0 else mb).face((a[1]+z, b[1]+z, b[2], a[2]), mul(cc, .65), UP*s*2-o)          # the inner edge catches the light of the stone
    return join([mb.obj("metal"), g.obj("glow_window")], "star_ring")
RUNES = [(((0, -.5), (0, .5)), ((0, .5), (.3, .2)), ((0, .1), (.3, -.2))), (((-.25, -.5), (-.25, .5)), ((-.25, .5), (.25, .1)), ((.25, .1), (-.25, -.1))), (((-.28, -.5), (0, .5)), ((0, .5), (.28, -.5))), (((-.25, .5), (.25, -.5)), ((.25, .5), (-.25, -.5))), (((0, -.5), (0, .5)), ((-.28, .15), (0, .5)), ((.28, .15), (0, .5))), (((-.25, -.5), (-.25, .5)), ((.25, -.5), (.25, .5)), ((-.25, .15), (.25, -.15)))]
def rune(mb, F, i, h=.1, w=.02, c="ice"):
    """A carved letter of light: F(x, y) -> point on the surface."""
    for (x0, y0), (x1, y1) in RUNES[i % len(RUNES)]:
        x0, y0, x1, y1 = (k*h for k in (x0, y0, x1, y1)); l = math.hypot(x1-x0, y1-y0); sx, sy = -(y1-y0)/l*w/2, (x1-x0)/l*w/2; e = w*.3; dx, dy = (x1-x0)/l*e, (y1-y0)/l*e; mb.face([F(x0-dx+sx, y0-dy+sy), F(x0-dx-sx, y0-dy-sy), F(x1+dx-sx, y1+dy-sy), F(x1+dx+sx, y1+dy+sy)], c, F(0, 0, 1)-F(0, 0))
def rune_band(r, z, h=.13, n=9, r1=None, edge="gold", seed=1, glow="glow_magic", spin=0.0):
    """A royal blue enamel band with a row of glowing runes between two metal lips, round a tower of radius r (r1 at the top)."""
    R = rng(seed); r1 = r if r1 is None else r1; N = 2*n; mb, g = MB(), MB(); d = .016; rad = lambda y: r+(r1-r)*y/h+d
    for i in range(N): a, b = 2*math.pi*(i+spin)/N, 2*math.pi*(i+1+spin)/N; cc = tone("royal", .07, .4, R); q = lambda t, y: V((math.cos(t)*rad(y), math.sin(t)*rad(y), z+y)); mb.face((q(a, 0), q(b, 0), q(b, h), q(a, h)), [mul(cc, .75), mul(cc, .75), mul(cc, 1.1), mul(cc, 1.1)], q((a+b)/2, 0)-UP*z)
    for i in range(n): a = 2*math.pi*(i+.5)/n; F = lambda x, y, o=0, a=a: (lambda t: V((math.cos(t)*(rad(h/2+y)+.004+o), math.sin(t)*(rad(h/2+y)+.004+o), z+h/2+y)))(a-x/r); rune(g, F, i*5+seed, h*.62, h*.13)
    return join([mb.obj(), g.obj(glow), hoop(r+.004, z-.022, .026, N, 0, edge, d=.02, seed=seed), hoop(r1+.004, z+h-.004, .026, N, 0, edge, d=.02, seed=seed+1)], "rune_band")
# ================================================================ the collar, and level 2 of the cannon
def collar(z):
    """One broad royal blue ring with two riveted gold hoops, proud of the fur all the way round."""
    gd = lambda p, n: tone(mix("gold", GOLDL, .7) if abs(n.z) > .4 and math.hypot(p.x, p.y) > .41 else "gold", .07, .4); out = [lathe([(.36, .326), (.410, .326), (.417, .34), (.413, .430), (.405, .445), (.36, .445)], color=lambda p, n: tone(mix("royal", "sky", .12), .07, .4), sides=20, bevel=0)]; mb = MB()
    for a, b, r in ((.286, .334, .447), (.434, .480, .436)):
        out.append(lathe([(.30, a), (r-.012, a), (r, a+.011), (r, b-.011), (r-.012, b), (.30, b)], color=gd, sides=20, bevel=0, kind="metal"))
        for i in range(10): t = math.radians(36*i+9); n = V((math.cos(t), math.sin(t), 0)); nail(mb, n*(r-.0045)+UP*(a+b)/2, n, .016, GOLDL)
    return [lay_y(o, z) for o in out+[mb.obj("metal")]]
def breech(z, y=.735):
    """The back of the gun: a hammered iron dome in a gold rim, a gold star boss with a blue heart round the knob. It is what the player sees when the bear looks away."""
    dome = lathe([(.29, y), (.285, y+.030), (.255, y+.046), (.10, y+.062), (.05, y+.064)], color=lambda p, n: tone(mix("4a5268", "7d889f", .5+.5*n.z), .09, .3), sides=12, bevel=0, kind="metal")
    for p in dome.data.polygons: p.use_smooth = False
    rim = lathe([(.27, y-.018), (.318, y-.018), (.330, y-.004), (.330, y+.040), (.314, y+.060), (.285, y+.060), (.275, y+.046)], color=lambda p, n: tone(mix("gold", GOLDL, .7) if n.z > .4 else "gold", .07, .4), sides=16, bevel=0, kind="metal")
    st = place(star(.262, .098, .052, 4, "gold", mix("gold", GOLDL, .8), R2=.200), rot=(90, 0, 0)); st2 = place(star(.120, .060, .066, 4, "royal", "sky", "vc"), rot=(90, 0, 45))
    knob = lathe([(.05, 0), (.036, .03), (.036, .05), (.062, .072), (.066, .098), (.042, .125), (0, .132)], color=lambda p, n: mix("gold", GOLDL, .7) if n.z > .5 else col("gold"), sides=8, bevel=0, kind="metal")
    return [lay_y(o, z) for o in (dome, rim, place(st, (0, 0, y+.066)), place(st2, (0, 0, y+.070)), place(knob, (0, 0, y+.110)))]
def feather(l=.34, w=.13, t=.03, c="royal", edge="sky"):
    """One stiff plume standing along +Z in the YZ plane, swept back, thick with a light front edge."""
    O = [(.5, 0), (.62, .35), (.55, .7), (.20, 1.0), (-.25, 1.12), (-.12, .85), (-.34, .55), (-.5, .2), (-.5, 0)]; P = [V((0, y*w, z*l)) for y, z in O]; mb = MB(); C = V((0, 0, l*.5)); n = len(P)
    for s in (1, -1):
        for i in range(n): a, b = P[i], P[(i+1) % n]; x = V((s*t/2, 0, 0)); f = lambda p: mix(mul(c, .7+.65*p.z/l), edge, .25*max(0, p.z/l-.6)); mb.face((a+x*.35, b+x*.35, C+x*1.6), [f(a), f(b), mul(c, 1.0)], (s, 0, 0))
    for i in range(n): a, b = P[i], P[(i+1) % n]; x = V((t*.175, 0, 0)); mb.face((a-x, a+x, b+x, b-x), mix(edge, "snow", .25), V((0, b.z-a.z, -(b.y-a.y))))
    return mb.obj(name="feather")
def sunburst(z):
    """A half sun behind the mane: one solid gold plate with nine broad points and a blue enamel kite in each, growing out of a riveted ring."""
    C = V((0, -.318, z)); mb, bl = MB(), MB(); n = 9; A0, A1 = math.radians(6), math.radians(174); da = (A1-A0)/n; at = lambda a, r, y=0.0: C+V((math.cos(a)*r, y+max(0, r-.45)*(.26*math.sin(a)-.42*abs(math.cos(a))**1.5), math.sin(a)*r))          # upright on top, swept back at the sides: it has a face for the camera from every direction
    for k in range(n):
        a0 = A0+da*k; m = a0+da/2; a1 = a0+da; R3 = .775+.105*math.sin(m)-(.045 if k % 2 else 0); rv = lambda a: .575+.045*math.sin(a); t = .030; cc = tone("gold", .05, .3); hi = mix(cc, GOLDL, .65)
        for s in (1, -1):
            y = lambda q: s*q; B0, B1, V0, V1, T, M0, M1 = at(a0, .43, y(.020)), at(a1, .43, y(.020)), at(a0, rv(a0), y(.008)), at(a1, rv(a1), y(.008)), at(m, R3, 0), at(m, .43, y(.034)), at(m, .615, y(t+.006)); e = V((0, s, 0))
            mb.face((B0, V0, M1, M0), mul(cc, .88), e); mb.face((M0, M1, V1, B1), cc, e); mb.face((V0, T, M1), mul(cc, .96), e); mb.face((M1, T, V1), hi, e)
            K = [at(m, .500, y(.044)), at(m-da*.25, .575, y(.034)), at(m, .695, y(.034)), at(m+da*.25, .575, y(.034))]; O = at(m, .580, y(.052))
            for i in range(4): bl.face((K[i], K[(i+1) % 4], O), mul("royal", (.85, 1.0, 1.25, 1.05)[i]) if i != 2 else mix("royal", "sky", .35), e)
        for p, q in ((at(a0, rv(a0), .008), at(m, R3, 0)), (at(m, R3, 0), at(a1, rv(a1), .008))): o = V((0, .016, 0)); mb.face((p, q, q-o*.2, p-o), GOLDL, (p+q)/2-C)
    N = 24; B0, B1 = math.radians(-4), math.radians(184)
    for i in range(N):
        a, b = B0+(B1-B0)*i/N, B0+(B1-B0)*(i+1)/N; o = at((a+b)/2, 1)-C; o.y = 0; cc = tone("gold", .06, .3); y0, y1 = .046, -.046; F = lambda t, r, y: C+V((math.cos(t)*r, y, math.sin(t)*r))
        mb.face((F(a, .484, y0-.012), F(b, .484, y0-.012), F(b, .484, y1+.012), F(a, .484, y1+.012)), mix(cc, GOLDL, .7), o)
        for y, w, s in ((y0, -.012, 1), (y1, .012, -1)): mb.face((F(a, .484, y+w), F(b, .484, y+w), F(b, .470, y), F(a, .470, y)), mix(cc, GOLDL, .4), o+V((0, s, 0))); mb.face((F(a, .470, y), F(b, .470, y), F(b, .40, y), F(a, .40, y)), mul(cc, .9), (0, s, 0))
        if i % 2: nail(mb, F((a+b)/2, .447, y1), (0, -1, 0), .016, GOLDL); nail(mb, F((a+b)/2, .447, y0), (0, 1, 0), .016, GOLDL)
    for a, s in ((B0, -1), (B1, 1)): mb.face((F(a, .484, .034), F(a, .484, -.034), F(a, .40, -.046), F(a, .40, .046)), mul("gold", .7), V((-math.sin(a), 0, math.cos(a)))*s)
    return [mb.obj("metal"), bl.obj()]
def helm(hinge, rx, zc):
    """Level 2: a gold brow plate with a blue stone, two splayed rows of plumes on a gold saddle, a half sun of blades growing out of the collar."""
    H = []; c = V((0, -.02, .96)); mb = MB(); at = lambda a, r, x=0: c+V((x, math.cos(a)*r, math.sin(a)*r)); N = 6
    for i in range(N):          # the saddle that carries the crest: a ridged gold strip from the brow to the neck
        a0, a1 = math.radians(36+i*11), math.radians(36+(i+1)*11); r = .405; cc = tone("gold", .08, .4)
        for s in (-1, 1): mb.face((at(a0, r+.03), at(a1, r+.03), at(a1, r, s*.095), at(a0, r, s*.095)), mix(cc, GOLDL, .5), at((a0+a1)/2, 1, s*.4)-c); mb.face((at(a0, r, s*.095), at(a1, r, s*.095), at(a1, r-.09, s*.110), at(a0, r-.09, s*.110)), mul(cc, .78), (s, 0, 0)); nail(mb, at((a0+a1)/2, r-.03, s*.102), V((s, 0, .2)), .015, mul("gold", 1.2)) if i % 2 == 0 else None
    e = math.radians(36+N*11); mb.face((at(e, .435), at(e, .405, .095), at(e, .315, .11), at(e, .315, -.11), at(e, .405, -.095)), mul("gold", .7), at(e+1.57, 1)-c)
    H.append(mb.obj("metal"))
    for s, n, l, w, th, out in ((0, 5, .40, .24, .110, 0), (-1, 4, .27, .19, .090, .55), (1, 4, .27, .19, .090, .55)):          # a tall middle row, a shorter one leaning out on each side: a full plume from every direction
        for i in range(n): a = math.radians(50+i*(36 if s else 33)/(n-1)); o = place(feather(l*(.74+.38*math.sin(math.pi*(i+.8)/(n+.4))), w, th), rot=(0, 0, s*22)); H.append(along(o, at(a, .40, s*.055), at(a, 1)-c+V((s*out, 0, 0)), at(a+math.pi/2, -1)-c))
    H += [place(cprism([(0, -.17), (.070, -.05), (.090, .05), (.05, .13), (0, .19), (-.05, .13), (-.090, .05), (-.070, -.05)][::-1], .055, color=lambda p, n: mul("gold", .95 if n.z > .2 else .8), ch=.016, kind="metal"), (0, .350, 1.215), (-44, 0, 0)), place(gem(.055, .17, sides=4), (0, .384, 1.250), (-44, 0, 0))]
    for o in H: o.data.transform(rx(17, hinge))
    return H+sunburst(zc-.02)+[lay_y(hoop(.318, .515, .075, 16, 10, "gold", d=.034, seed=7), zc-.02)]
def gilding():
    """Gold on the carriage: a star of blades over each hub, studs round the tyre, gold shoes on the cheeks."""
    K = []
    for s in (-1, 1):
        o = star(.235, .085, .035, 8, "gold", R2=.165); K.append(place(place(o, rot=(0, 0, 90)), (s*.545, -.17, .545))); K.append(place(lathe([(.075, 0), (.06, .03), (0, .05)], color="royal", sides=8, bevel=0), (s*.565, -.17, .545), (0, s*90, 0)))
        K.append(place(torus(.335, .022, seg=18, sides=6, rot=(0, 90, 0)), (s*.475, -.17, .545))); K += [place(cone(.026, .06, sides=4, color="gold", bevel=0, kind="metal"), (s*.475, -.17+.345*math.sin(a), .545+.345*math.cos(a)), (-math.degrees(a), 0, 0)) for a in (2*math.pi*k/9 for k in range(9)) if .545+.345*math.cos(a) > .3]
    return K
# ================================================================ spire
def star_crown(z):
    """Gold collar on the tip of the roof and four curled prongs that hold the stone."""
    P = [lathe([(.05, z-.40), (.085, z-.37), (.095, z-.33), (.07, z-.315), (.055, z-.30), (.075, z-.275), (0, z-.255)], color=lambda p, n: mix("gold", GOLDL, .7) if n.z > .5 else mul("gold", .95), sides=8, bevel=0, kind="metal")]
    for k in range(4):
        a = math.radians(90*k+45); d = V((math.cos(a), math.sin(a), 0)); P.append(tube([d*.05+UP*(z-.33), d*.14+UP*(z-.325), d*.205+UP*(z-.23), d*.215+UP*(z-.12), d*.165+UP*(z-.02), d*.185+UP*(z+.03)], [.026, .028, .025, .021, .014, 0], lambda p, n: mix("gold", "ffe9ae", .45) if n.z > .3 else mul("gold", .85), 6, "metal"))
    return P
def flying(k, seed=1):
    """A buttress of hewn stones that leaps from its pier in to the tower, gold cap on the pier. Stands along +Y from the centre."""
    P = [hewn(w, d, h, (0, y, z), c, ch=.017, rough=.075, seed=seed+i) for i, (w, d, h, y, z, c) in enumerate(((.185, .25, .19, .585, .10, "efe8da"), (.155, .215, .165, .58, .29, "f7f2e8"), (.17, .20, .15, .578, .455, "f3ede1"), (.14, .175, .16, .575, .605, "f7f2e8")))]+[hewn(.17, .20, .05, (0, .575, .765), "gold", ch=.014, rough=.02, seed=seed, kind="metal"), place(lathe([(.085, 0), (.045, .07), (.022, .19), (0, .24)], color=lambda p, n: mix("gold", "ffe9ae", .3+.3*n.x), sides=4, bevel=0, kind="metal", spin=.5), (0, .575, .812))]
    A = [V((0, .53, .60)), V((0, .465, .79)), V((0, .39, .95)), V((0, .305, 1.08)), V((0, .20, 1.17))]
    for i in range(4): o = hewn(.10, .115-.006*i, (A[i+1]-A[i]).length+.012, (0, 0, 0), "f7f2e8" if i % 2 else "efe8da", ch=.012, rough=.05, seed=seed+5+i); P.append(along(o, A[i], A[i+1]-A[i], V((0, 1, 1))))
    return join(P, "flying")
def halo(R=.54, r=.026, n=4, gemr=.055):
    """The outer ring of the grander star crown: one round gold hoop with four glowing stones set in it, lying flat."""
    o = torus(R, r, (0, 0, 0), "gold", (0, 0, 0), 36, 6); o.data.materials.append(mat("glow_window")); P = [o]
    for p in o.data.polygons:
        c = p.center; p.material_index = 1 if p.normal.z > .1 and p.normal.x*c.x+p.normal.y*c.y < -.1*R else 0          # the inner edge catches the light of the stones
    for k in range(n): a = math.radians(360*k/n+30); d = V((math.cos(a), math.sin(a), 0)); P += [place(gem(gemr, .17, sides=6), d*R), aim(lathe([(r*1.9, -.035), (r*1.9, .035)], color="gold", sides=6, bevel=0, kind="metal"), d*R, V((-d.y, d.x, 0)))]
    return P
# ================================================================ wall of light
def light_pane(w, h, spring=.62, seed=1, c0="1550c4", c1="4fb2f7", c2="d8f6ff"):
    """One tall blade of light in the XZ plane, foot at the origin: deep blue below, almost white at the tip, cut in facets either side of a ridge, a burning rim. Both faces."""
    R = rng(seed); mb, g, e = MB(), MB(), MB(); O = [(-w/2, 0), (w/2, 0), (w/2, h*spring), (w*.30, h*(spring+(1-spring)*.55)), (0, h), (-w*.30, h*(spring+(1-spring)*.55)), (-w/2, h*spring)]; t = .034; I = [(x*(1-2*t/w), t*.5+z*(1-t*1.9/h)) for x, z in O]; J = [(x*.42, h*.10+z*.74) for x, z in O]; n = len(O); f = lambda z, k=1.0: mul(mix(c0, c1, z/h*2) if z < h*.5 else mix(c1, c2, z/h*2-1), k)
    for s in (1, -1):
        y0, y1, y2 = s*.018, s*.030, s*.062; o = V((0, s, 0))
        for i in range(n):
            j = (i+1) % n; a, b, c, d = O[i], O[j], I[i], I[j]; p, q = J[i], J[j]; P = lambda v, y: V((v[0], y, v[1])); lit = .86+.28*((i*2+(s > 0)) % 3)/2; g.face((P(a, y0), P(b, y0), P(d, y1), P(c, y1)), c2, o)
            mb.face((P(c, y1*.9), P(d, y1*.9), P(q, y2), P(p, y2)), [f(c[1], lit), f(d[1], lit), f(q[1], lit*1.12), f(p[1], lit*1.12)], o)
        top = [V((x, y2, z)) for x, z in J]; m = V((0, s*.075, h*.45))
        for i in range(n): j = (i+1) % n; k = 1.18 if top[i].x+top[j].x > 0 else .98; mb.face((top[i], top[j], m), [f(top[i].z, k), f(top[j].z, k), f(m.z, k*1.05)], o)
        K = [(-w*.085, h*.42), (0, h*.13), (w*.085, h*.42), (0, h*.83)]; mid = [V((x, s*(.080 if i % 2 == 0 else .066), z)) for i, (x, z) in enumerate(K)]; e.face(mid, c2, o)          # a heart of light down the middle, so it still shines at night
    for i in range(n): a, b = O[i], O[(i+1) % n]; g.face((V((a[0], .018, a[1])), V((b[0], .018, b[1])), V((b[0], -.018, b[1])), V((a[0], -.018, a[1]))), c2, V((b[1]-a[1], 0, -(b[0]-a[0]))))
    return [spare(mb.obj()), g.obj("glow_magic"), e.obj("glow_frost")]
def sunstar(R=.30, k=1.0):
    """The marshal's star: long gold points, blue star on it, a burning heart. Faces +Y and -Y."""
    return [star(R, R*.27, .05*k, 4, "gold", mix("gold", "ffe9ae", .45), R2=R*.8), place(star(R*.52, R*.2, .045*k, 4, "gold_dark", "gold"), rot=(0, 45, 0)), star(R*.55, R*.19, .072*k, 4, "royal", "sky", "vc"), star(R*.26, R*.10, .088*k, 4, "ice", kind="glow_frost")]
def lit_star(R=.36, k=1.0):
    """The same star where it hangs in the wall: its lit facets glow like lamp light, so it stays the brightest gold on the wall by day and by night. Metal would only mirror the dark ground."""
    out = []
    for r, q, d, r2, a, dark in ((R, R*.27, .055, R*.82, 0, "f0ae00"), (R*.58, R*.21, .045, R*.58, 45, "c98d00")):
        mb, g = MB(), MB(); P = [V((e*math.cos(b), 0, e*math.sin(b))) for e, b in ((q if i % 2 else (r if (i//2) % 2 == 0 else r2), math.pi/2+math.pi*i/4) for i in range(8))]
        for y in (d*k, -d*k):
            for i in range(8): (mb if (i % 2 == 0) == (y > 0) else g).face((P[i], P[(i+1) % 8], (0, y, 0)), dark, (0, y, 0))
        out += [place(o, rot=(0, a, 0)) for o in (mb.obj(), g.obj("glow_eye"))]
    return out+[star(R*.50, R*.175, .078*k, 4, "royal", "sky", "vc"), star(R*.25, R*.10, .094*k, 4, "ice", kind="glow_frost")]
def clasp(w=.125, h=.38, d=.080):
    """A bright gold leaf that holds two blades at their feet, ridged on both faces; its light side glows like the star above."""
    P = [(-w*.48, 0), (w*.48, 0), (w*.54, h*.36), (w*.26, h*.62), (0, h), (-w*.26, h*.62), (-w*.54, h*.36)]; mb, g = MB(), MB(); n = len(P)
    for s in (1, -1):
        B = V((0, s*d*1.15, h*.38)); q = [V((x, s*d*.62, z)) for x, z in P]
        for i in range(n): a, b = q[i], q[(i+1) % n]; lit = i in (1, 2, 3); (g if lit else mb).face((a, b, B), mul("f2b400", .8) if i == 0 else "ffc21a", (0, s, 0))
    for i in range(n): a, b = P[i], P[(i+1) % n]; mb.face((V((a[0], -d*.62, a[1])), V((a[0], d*.62, a[1])), V((b[0], d*.62, b[1])), V((b[0], -d*.62, b[1]))), "ffd63e" if i else "c08c10", V((b[1]-a[1], 0, -(b[0]-a[0]))))
    return join([mb.obj(), g.obj("glow_eye")], "clasp")
# ================================================================ fireball
def magma(r=.16, seed=11):
    """A lump of burning rock: eight chunks of very different size, near black with ember edges, jagged cracks of uneven width between them."""
    R = rng(seed); S = [V(p).normalized() for p in ((.15, .55, .85), (-.75, .25, .55), (.85, .10, .20), (.25, -.75, .60), (-.35, -.30, .95), (-.55, .65, -.35), (.45, .60, -.55), (-.30, -.65, -.65), (.65, -.45, -.50))]; mb = MB(); lump = lambda n: 1+.13*noise.noise(n*1.9+V((3.1, 1.7, 5.2)))
    for i, c in enumerate(S):
        u = c.cross(V((.31, .52, .79))).normalized(); v = c.cross(u); P = [u*a+v*b for a, b in ((-4, -4), (4, -4), (4, 4), (-4, 4))]; P = [c+p for p in P]
        for j, o in enumerate(S):
            if j == i: continue
            n = c-o; Q = []
            for a, b in zip(P, P[1:]+P[:1]):
                da, db = a.dot(n), b.dot(n)
                if da >= 0: Q.append(a)
                if da*db < 0: Q.append(a.lerp(b, da/(da-db)))
            P = Q
        P = [p.normalized() for p in P]; L = []
        for a, b in zip(P, P[1:]+P[:1]):          # jagged edges: the same bends for both neighbours
            L.append(a); m = max(1, round((a-b).length/.30))
            for k in range(1, m):
                q = a.lerp(b, k/m) if (a.x, a.y, a.z) < (b.x, b.y, b.z) else b.lerp(a, (m-k)/m); s = q.cross(b-a).normalized(); s = s if s.x+s.y*.7+s.z*.3 > 0 else -s; L.append((q+s*.10*math.sin(q.x*37+q.y*53+q.z*71)).normalized())
        C = sum(L, V())/len(L); C.normalize(); w = lambda p: .030+.050*abs(noise.noise(p*2.6+V((9, 2, 4)))); cc = tone("2b2226", .22, .8, R); h = R.uniform(1.0, 1.07); Z = [[(p+(C-p).normalized()*w(p)*k).normalized()*r*lump(p)*q for p in L] for k, q in ((.7, .74), (1.0, .97), (2.4, 1.03*h))]; top = C*r*lump(C)*1.05*h; n = len(L)
        for k in range(n):
            j = (k+1) % n; o = (L[k]+L[j]); mb.face((Z[0][k], Z[0][j], Z[1][j], Z[1][k]), ["ff5a1c", "ff5a1c", "8a2410", "8a2410"], (L[k]+L[j])/2-C); mb.face((Z[1][k], Z[1][j], Z[2][j], Z[2][k]), ["b8330f", "b8330f", mix(cc, "5a1c10", .5), mix(cc, "5a1c10", .5)], o); g = 1.25 if o.z > .3 else .8; mb.face((Z[2][k], Z[2][j], top), mul(cc, g*R.uniform(.85, 1.2)), o)
    return spare(mb.obj())
def shroud(r=.18, n=9, seed=3):
    """Fire that wraps the front of the ball and is torn backwards into tongues. Front = +Y."""
    R = rng(seed); g = MB(); P = lambda th, a, q: V((math.cos(a)*math.sin(th)*q, math.cos(th)*q, math.sin(a)*math.sin(th)*q))
    for k in range(n):
        a, da = 2*math.pi*(k+R.uniform(-.12, .12))/n, math.pi/n; e = R.uniform(1.15, 1.75) if k % 2 == 0 else R.uniform(.80, 1.05); v = .52
        A = [P(0, 0, r*1.06), P(v*.55, a-da, r*1.08), P(v*.55, a+da, r*1.08), P(v, a-da, r*1.07), P(v, a+da, r*1.07), P((v+e)/2, a-da*.45, r*1.15), P((v+e)/2, a+da*.45, r*1.15), P(e, a+R.uniform(-.1, .1), r*1.24)]
        for f in ((0, 1, 2), (1, 3, 4, 2), (3, 5, 6, 4), (5, 7, 6)): q = [A[i] for i in f]; o = sum(q, V())/len(q); g.face(q, "gold", o); g.face([p*.985 for p in q], "gold", -o)
    return g.obj("glow_fire")
# ================================================================ pictures for the build cards
def polish(path, gain=1.15, sat=1.12, glows=()):
    """Makes a rendered icon carry on the dark card: a little brighter and richer, with soft light round what glows. glows = (test on the pixels r, g, b, colour, radius in pixels, strength)."""
    im = bpy.data.images.load(path, check_existing=False); w, h = im.size; a = np.array(im.pixels[:], dtype=np.float32).reshape(h, w, 4); rgb, al = a[..., :3], a[..., 3:]; g = rgb.mean(2, keepdims=True); rgb = np.clip((g+(rgb-g)*sat)*gain, 0, 1); under = np.zeros_like(a)
    for test, c, r, k in glows:
        m = (test(rgb[..., 0], rgb[..., 1], rgb[..., 2]) & (al[..., 0] > .5)).astype(np.float32); x = np.arange(-3*r, 3*r+1); q = np.exp(-x*x/(2*r*r)); q /= q.sum()
        for ax in (0, 1): m = np.apply_along_axis(lambda v: np.convolve(v, q, "same"), ax, m)
        m = np.clip(m*k, 0, .85)[..., None]; c = np.array([int(c[i:i+2], 16)/255 for i in (0, 2, 4)], dtype=np.float32); rgb = 1-(1-rgb)*(1-c*m*.35); o = under[..., 3:]; under = np.concatenate([(under[..., :3]*o*(1-m)+c*m)/np.maximum(1e-5, o*(1-m)+m), o*(1-m)+m], 2)
    A = al+under[..., 3:]*(1-al); out = np.concatenate([(rgb*al+under[..., :3]*under[..., 3:]*(1-al))/np.maximum(1e-5, A), A], 2); im.pixels = out.ravel().tolist(); im.filepath_raw = path; im.file_format = "PNG"; im.save()
def key(e=1.6, rot=(38, 0, 190), c=(1, .93, .80)):
    """One more warm light for an icon."""
    l = bpy.data.lights.new("key", "SUN"); l.energy = e; l.color = c; o = bpy.data.objects.new("key", l); o.rotation_euler = [math.radians(a) for a in rot]; bpy.context.scene.collection.objects.link(o); return o
def spire_bust():
    """The spire's icon: only the lit lamp room, a short roof and the great crystal in its star, so it reads at 60 pixels."""
    q6 = math.cos(math.pi/6); b = [ring_stones(.20, 1.225, .06, 10, .075, seed=3), ring_stones(.22, 1.285, .075, 12, .145, seed=4), hoop(.362, 1.285, .04, 24, 0, "gold", d=.016, seed=5), lathe([(.25, 1.355), (.25, 1.72)], color=joint("f7f2e8"), sides=6, bevel=0)]
    for k in range(6): b += [at_ang(window(.18, .31, "gold", bars=False, sill=False, seed=k), .25*q6+.006, 60*k+30, 1.375), at_ang(hewn(.07, .07, .34, (0, 0, 0), "f7f2e8", ch=.012, rough=.05, seed=k+3), .265, 60*k, 1.355)]
    b += [tiled_roof(.47, 1.665, .60, 6, 5, .19, 1.5, top=.06, seed=14, rw=.05, chip=.1, slip=0)]; z = 2.62; b += [place(o, (0, 0, z-3.06*1.25), scale=1.25) for o in star_crown(3.06)]
    return b+[place(cut_crystal(.27, .64, .40, 6, 3), (0, 0, z+.10)), place(star_ring(.66, .47, 8, .085, .05), (0, 0, z+.10), (16, 0, 0))]
