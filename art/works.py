"""The work buildings, the scaffold and the enemy gate, carved with the shared detail kit (craft.py).
python art/build.py works.py [--only=farm,mine] [--noshots] [--quick]
A building's FRONT is +Y: the game turns it to the camera (straight, or 60 degrees left or right), so everything that tells its story stands on that side.
Object and clip names are the game's: farm (Sails), lumber_camp (Blade), mine (LanternL, LanternR), mana_well (Float), portal (Swirl, Shards), all in the loop "idle"."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
WORKS = {}
def asset(f): WORKS[f.__name__] = f; return f
rad = math.radians
OAK, OAKD, PALE = "8f6238", "6f4929", "c99c63"; TAN = "c2aa86"; GREY = "918f97"; BASALT = "36323d"
# ================================================================ helpers
def count(): return sum(len(p.vertices)-2 for o in bpy.context.scene.objects if o.type == "MESH" for p in o.data.polygons)
def even(fn):
    """Runs a clip() and takes the easing out of it, so a turning wheel never hitches at a key."""
    fn()
    for act in bpy.data.actions:
        for la in act.layers:
            for st in la.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation = "LINEAR"
def soften(lean=.8):
    """Faces marked soft (wheat) take normals that lean upward, so the field shades as one bright mass."""
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or "soft" not in o.data.attributes: continue
        me = o.data; f = [a.value for a in me.attributes["soft"].data]; N = [V(c.vector) for c in me.corner_normals]
        for p in me.polygons:
            if f[p.index]:
                for l in p.loop_indices: N[l] = N[l].lerp(UP, lean).normalized()
        me.normals_split_custom_set(N); me.attributes.remove(me.attributes["soft"])
def done(name, reach=.9, ao=.5, yaw=205, pitch=26, extra=(), icon_=True):
    """Shade, pictures, icon, export. The game sees the front from yaw 180, 120 or 240 at 50 degrees."""
    print("NOTE", name, count(), "triangles"); shade_scene(reach=reach, ao=ao); soften()
    if "--noshots" not in sys.argv:
        look(name, ([("", 180, 48, None, 0), ("_r", 122, 48, None, 0)] if "--quick" in sys.argv else [("", 180, 48, None, 0), ("_r", 122, 48, None, 0), ("_l", 238, 48, None, 0), ("_low", 205, 22, None, 0)])+list(extra), (560, 560))
        if icon_ and name not in ("scaffold", "portal"): pic(name, yaw, pitch)
    export("terrain", name)
def rock(pts, c=GREY, bevel=.02, seed=0, edge=.34, foot=.8, z0=None, z1=None, kind="vc", own=False):
    """A hewn boulder or cliff block round a cloud of points: broad planes, every edge knocked to a light chamfer, darker toward the foot."""
    R = random.Random(seed); bm = bmesh.new(); [bm.verts.new(p) for p in pts]; r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.delete(bm, geom=list({g for g in r["geom_interior"]+r["geom_unused"] if isinstance(g, bmesh.types.BMVert)}), context="VERTS")
    bmesh.ops.dissolve_limit(bm, angle_limit=.2, verts=bm.verts[:], edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); lay = bm.faces.layers.int.new("e"); bm.normal_update()
    es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .3]
    top = [e for e in es if e.link_faces[0].normal.z+e.link_faces[1].normal.z > .55]; side = [e for e in es if e not in top and R.random() < .55]; wide = [e for e in top if R.random() < .4]
    for E, w in ((wide, bevel*1.7), ([e for e in top if e not in wide], bevel*.75), (side, bevel*.9)):
        E = [e for e in E if e.is_valid]
        if bevel and E: [f.__setitem__(lay, 1) for f in bmesh.ops.bevel(bm, geom=E, offset=w, segments=1, profile=.5, affect="EDGES", clamp_overlap=True)["faces"]]
    bm.normal_update(); cc = stone_color(c, R) if kind == "vc" and not own else col(c); zs = [v.co.z for v in bm.verts]; z0 = min(zs) if z0 is None else z0; z1 = max(zs) if z1 is None else z1
    me = bpy.data.meshes.new("rock"); la = bm.loops.layers.float_color.new("Col")
    for f in bm.faces:
        n = f.normal; k = mix(mul(cc, 1.06), "snow", edge*min(1, max(.10, 1.15*n.z-.05))) if f[lay] and n.z > -.15 else mul(cc, .62) if f[lay] else mul(tone(cc, .05, .7, R), .86+.24*max(0, n.z)+.07*n.y-.16*max(0, -n.z))
        for l in f.loops: l[la] = (*mul(k, foot+(1.03-foot)*min(1, max(0, (l.vert.co.z-z0)/max(.01, z1-z0)))), 1)
        f.smooth = True
    bm.faces.layers.int.remove(lay); bm.to_mesh(me); bm.free(); me.materials.append(mat(kind)); o = bpy.data.objects.new("rock", me); bpy.context.scene.collection.objects.link(o); return o
def lump(r, at, seed, c=GREY, sq=(1, 1, 1), n=13, bevel=None, edge=.34, own=False):
    """A loose cut stone sitting at `at`."""
    R = random.Random(seed); P = []
    for i in range(n): z = 1-2*(i+.5)/n; a = i*2.399963+R.uniform(-.35, .35); q = math.sqrt(1-z*z); k = R.uniform(.84, 1.1)*r; P.append((at[0]+q*math.cos(a)*k*sq[0], at[1]+q*math.sin(a)*k*sq[1], at[2]+max(-.3*r, z*k)*sq[2]))
    return rock(P, c, r*.13 if bevel is None else bevel, seed, edge, own=own)
def snug(sk, o, d=.022):
    """Cuts off what hangs past the edge of the stone it was laid on."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if (lambda h: h[0] is None or h[3] > d)(sk.t.find_nearest(o.matrix_world @ v.co))], context="VERTS"); bm.to_mesh(o.data); bm.free(); return o
def column(x, y, r, h, seed, cuts=(.55,), n=6, sq=(1, 1), lean=(0, 0), c=GREY, ymax=None, bevel=.022, tip=.80):
    """A pillar of cliff like the crags of the map: blocks standing on each other, a split between them, a broken sloping top."""
    R = random.Random(seed); zs = [0]+[h*k for k in cuts]+[h]; out = []; ph = R.random(); J = [R.uniform(.88, 1.1) for _ in range(n)]; tl = R.uniform(0, 6.28); c = stone_color(c, R)
    for a, b in zip(zs, zs[1:]):
        P = []; last = b == h; w = R.uniform(.95, 1.05); ox, oy = R.uniform(-.018, .018), R.uniform(-.018, .018)
        for i in range(n):
            t = 2*math.pi*(i+ph+R.uniform(-.1, .1))/n; q = r*J[i]*w; cx, cy = math.cos(t)*sq[0], math.sin(t)*sq[1]
            for z, k in (((a, 1.0), (b-.012, .97)) if not last else ((a, .99), (a+(b-a)*.68, .97), (b*(1+.09*math.cos(t-tl)), tip*R.uniform(.92, 1.08)))):
                p = V((x+ox+lean[0]*z+cx*q*k, y+oy+lean[1]*z+cy*q*k, z+(R.uniform(-.014, .014) if z > 0 and not last else 0))); p.y = min(p.y, ymax) if ymax is not None else p.y; P.append(p)
        out.append(rock(P, c, bevel, seed*7+int(a*100), .34, .76, 0, h))
    return join(out, "column")
def bar(mb, a, b, w=.03, d=.03, c=OAKD, y=0.0):
    """A flat strip of timber or metal on a wall that faces +Y, from (x, z) to (x, z). 10 triangles."""
    a, b = V((a[0], y, a[1])), V((b[0], y, b[1])); s = (b-a).cross(V((0, 1, 0))).normalized()*w/2; f = V((0, d, 0)); Q = [a-s, b-s, b+s, a+s]; T = [p+f for p in Q]; m = (a+b)/2
    mb.face(T, mul(c, 1.08), (0, 1, 0))
    for i in range(4): p, q = Q[i], Q[(i+1) % 4]; o = (p+q)/2-m; mb.face((p, q, T[(i+1) % 4], T[i]), mul(c, 1.35 if o.z > abs(o.x)*.6 else .68), o)
def pane(w=.11, h=.13, c=OAKD, sill=True):
    """A lit cottage window in a timber frame with crossed bars; faces +Y, sill at z=0. ~60 triangles."""
    g, m = MB(), MB(); g.face([(-w/2, .006, 0), (w/2, .006, 0), (w/2, .006, h), (-w/2, .006, h)], "gold", (0, 1, 0)); t = .026
    for a, b in (((-w/2-t/2, -t*.6), (-w/2-t/2, h+t)), ((w/2+t/2, -t*.6), (w/2+t/2, h+t)), ((-w/2-t, h+t/2), (w/2+t, h+t/2))): bar(m, a, b, t, .032, c)
    bar(m, (0, 0), (0, h), .012, .016, c); bar(m, (-w/2, h*.5), (w/2, h*.5), .012, .016, c)
    if sill: bar(m, (-w/2-t*1.5, -t*.7), (w/2+t*1.5, -t*.7), t*1.3, .055, mul(c, 1.25))
    return join([g.obj("glow_window"), m.obj()], "pane")
STRAW = ("cba257", "bd944a", "d4af63", "c59b51")          # a warmer tan than the wheat, so roof and field stay two things, by moonlight too
def thatch(mb, P, rows, n, R, th=.055, loop=False):
    """Laid straw on the surface P(u, t) -> (point, outward), t = 0 at the eave: a few thick courses, each one whole from end to end, with a softly wavering cut edge and combed grooves. loop = the course closes on itself (a cap); n = columns, or a function of t. 6 triangles a column."""
    for i in range(rows):
        t0, t1 = i/rows-(.10/rows if i else 0), min(1, (i+1.22)/rows); m = n(i/rows) if callable(n) else n; W_ = [R.uniform(.7, 1.3)*(.20 if k % 3 == 2 else 1) for k in range(m)]; s = sum(W_); B = [0]
        for w in W_: B.append(B[-1]+w/s)
        p0, p1 = R.random()*6, R.random()*6; wob = [(.080*math.sin(4*math.pi*u+p0)+.028*math.sin(8*math.pi*u+p1)+R.uniform(-.012, .012))/rows for u in B]; hi_ = [th*(1+.10*math.sin(6*math.pi*u+p1)+R.uniform(-.02, .02)) for u in B]; base = tone(mix(STRAW[i % 4], "f0d294", .12 if loop else .30), .03, .5, R)
        if loop: wob[-1], hi_[-1] = wob[0], hi_[0]
        X = lambda u, t, l: (lambda p: p[0]+p[1]*l)(P(u, t)); tm = lambda k: t0+wob[k]+(t1-t0)*.38; pts = [(X(u, t0+wob[k]+.05/rows, -.014), X(u, t0+wob[k], hi_[k]*.86), X(u, tm(k), hi_[k]*1.05), X(u, t1, .004)) for k, u in enumerate(B)]
        if loop: pts[-1] = pts[0]
        for k in range(m):
            gv = k % 3 == 2; c = mul(base, .87 if gv else R.uniform(.985, 1.02)); lt = mix(mul(c, 1.10), "f4dda6", .10 if gv else .34); a, b = pts[k], pts[k+1]; N = P((B[k]+B[k+1])/2, (t0+t1)/2)[1]; dn = X(B[k], t0, 0)-X(B[k], t1, 0)
            mb.face((a[0], b[0], b[1], a[1]), [mul(c, .52), mul(c, .52), mix(lt, "f4dda6", .25), mix(lt, "f4dda6", .25)], dn); mb.face((a[1], b[1], b[2], a[2]), [lt, lt, c, c], N); mb.face((a[2], b[2], b[3], a[3]), [c, c, mul(c, .66), mul(c, .66)], N)
        if not loop:
            for k, o in ((0, pts[1][1]-pts[0][1]), (-1, pts[-2][1]-pts[-1][1])): q = pts[k]; mb.face((q[0], q[1], q[2], q[3]), [mul(base, .60), mul(base, 1.05), mul(base, .95), mul(base, .60)], -o)
def felled(a, b, r, seed=0, bark="6f4c31", sides=11, cuts=9, kerf=None):
    """A trunk: ridged bark with carved grooves, pale ringed ends with a split. ~170 triangles."""
    R = random.Random(seed); a, b = V(a), V(b); L = (b-a).length; mb = MB(); q = [R.uniform(.92, 1.06) for _ in range(sides)]; d = [R.uniform(.9, 1.12) for _ in range(sides)]; zs = [0, L*.06, L*R.uniform(.4, .6), L*.94, L]
    G = [[V((math.cos(2*math.pi*i/sides)*r*q[i]*k*R.uniform(.98, 1.02), math.sin(2*math.pi*i/sides)*r*q[i]*k*R.uniform(.98, 1.02), z)) for i in range(sides)] for z, k in zip(zs, (.95, 1, R.uniform(.97, 1.03), 1, .95))]
    for u, v in zip(G, G[1:]):
        for i in range(sides): j = (i+1) % sides; c = mul(bark, d[i]*(1.18 if i % 2 else .84)); mb.face((u[i], u[j], v[j], v[i]), c, u[i]+u[j]-V((0, 0, 2*u[i].z)))
    for i in range(cuts):
        k = R.randrange(sides); t = (k+.5)*2*math.pi/sides; z = L*R.uniform(.06, .75); l = L*R.uniform(.08, .2); w = r*.09; n = V((math.cos(t), math.sin(t), 0)); s = V((-n.y, n.x, 0)); p = n*r*q[k]*.985; o = n*.004
        mb.face([p+o+UP*z, p+o+s*w+UP*(z+l*.5), p+o+UP*(z+l), p+o-s*w+UP*(z+l*.5)], mul(bark, .45), n); mb.face([p+o+s*w+UP*(z+l*.5), p+o+s*w*2+UP*(z+l*.5), p+o+UP*(z+l)], mul(bark, 1.55), n)
    for z, T, s in ((0, G[0], -1), (L, G[-1], 1)):
        C = V((r*.08, 0, z)); n = V((0, 0, s)); prev = T
        for f, c in ((.86, "7d5836"), (.80, "e6c084"), (.55, "d8ab6c"), (.49, "a97a45"), (.22, "e0b678"), (.0, "a97a45")):
            if f == 0: mb.face(prev, c, n)
            else: g = [C+(p-C)*f for p in T]; [mb.face((prev[i], prev[(i+1) % sides], g[(i+1) % sides], g[i]), c, n) for i in range(sides)]; prev = g
        t = R.uniform(0, 6.28); e = V((math.cos(t), math.sin(t), 0)); w = V((-e.y, e.x, 0))*r*.05; mb.face([C+n*.003-w, C+n*.003+e*r*.78, C+n*.003+w], "7d5836", n)
    return along(mb.obj(name="felled"), a, b-a)
def heap(x, y, rx, ry, h, R, z=0.0, c=("b98545", "f3dba4")):
    """A small cone of sawdust, broad facets, each its own tone: light toward the top and the front. ~50 triangles."""
    mb = MB(); N = (11, 11, 6); L = []
    for (f, k), n in zip(((0, 1.0), (.36, .66), (.80, .24)), N): L.append([V((x+math.cos(2*math.pi*(i+.5*(k == .66)+R.uniform(-.16, .16))/n)*rx*k*R.uniform(.88, 1.10), y+math.sin(2*math.pi*(i+.5*(k == .66)+R.uniform(-.16, .16))/n)*ry*k*R.uniform(.88, 1.10), z+h*f*R.uniform(.94, 1.06))) for i in range(n)])
    top = V((x-.01, y-.01, z+h)); C = V((x, y, z)); F = [t for i in range(11) for t in ((L[0][i], L[0][(i+1) % 11], L[1][i]), (L[1][i], L[0][(i+1) % 11], L[1][(i+1) % 11]))]
    F += [t for i in range(6) for t in ((L[1][round(i*11/6) % 11], L[1][round((i+1)*11/6) % 11], L[2][i]), (L[2][i], L[1][round((i+1)*11/6) % 11], L[2][(i+1) % 6]), (L[2][i], L[2][(i+1) % 6], top))]+[(L[1][round(i*11/6) % 11], L[1][(round(i*11/6)+1) % 11], L[1][round((i+1)*11/6) % 11]) for i in range(6) if round((i+1)*11/6)-round(i*11/6) == 2]
    for t in F: m = sum(t, V())/3; n = (t[1]-t[0]).cross(t[2]-t[0]).normalized(); n = n if n.dot(m-C+UP*.05) > 0 else -n; mb.face(t, mul(mix(c[0], c[1], max(0, min(1, .15+.55*n.z+.30*n.y+R.uniform(-.13, .13)))), .80+.26*(m.z-z)/h), m-C+UP*.05)
    return crisp(mb.obj(name="heap"))
def crisp(o):
    """Every edge stays an edge: the parts of the mesh no longer share corners."""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.split_edges(bm, edges=bm.edges[:]); bm.to_mesh(o.data); bm.free(); return o
def swing(o, T, a=9, b=6, ph=0.0, turns=2): return {o: {"rot": [(T*k/16, (a*math.sin(2*math.pi*turns*k/16+ph), b*math.sin(2*math.pi*turns*k/16+ph+1.1), 0)) for k in range(17)]}}
def hung(p, s=1.0, frame="iron", name="Lantern", par=None): o = lantern(s, frame=frame); place(o, p); pivot(o, p); o.name = name; return parent(o, par) if par else o
def fits(x, y, R): return abs(y) < R*.866 and abs(x)+abs(y)/1.732 < R
# ================================================================ FARM: a thatched windmill standing in its own wheat
def poppy(mb, p, h, R):
    top = p+UP*h; n = V((R.uniform(-.2, .2), R.uniform(.05, .4), 1)).normalized(); s = n.cross(V((.3, .2, 1))).normalized(); u = s.cross(n); a0 = R.random()*6; r = R.uniform(.030, .034); c = tone("d5301f", .07, .3, R)
    for i in range(4):          # a cup: four petals that stand up round a dark heart
        a = a0+math.pi*i/2; d, t = s*math.cos(a)+u*math.sin(a), u*math.cos(a)-s*math.sin(a); L = (top, top+d*r*.80+t*r*.72+n*r*.62, top+d*r*1.0+n*r*1.05, top+d*r*.80-t*r*.72+n*r*.62); C_ = [mul(c, .40), mul(c, .95), mul(c, 1.35), mul(c, .9)]; mb.face(L, C_, n); mb.face([v-d*.0015-n*.0015 for v in L], [mul(v, .8) for v in C_], d-n*.5)
    mb.face([top+(s*math.cos(a)+u*math.sin(a))*r*.34+n*r*.26 for a in (0, 1.57, 3.14, 4.71)], "2a1a20", n)
@asset
def farm():
    R = random.Random(3); b = []; mx, my, hx, hy = -.36, -.24, .20, -.36; L, W = .58, .40; F = .85; T = 4
    # ---- the field: a raised bed of dark earth, one row of wheat on every ridge with an open furrow beside it; the rows run away from the camera, so the earth shows between them
    N = 30; ring_ = [V((math.cos(2*math.pi*i/N), math.sin(2*math.pi*i/N), 0))*hex_r(2*math.pi*i/N, F)*R.uniform(.965, 1.015) for i in range(N)]; m = MB(); soil = "986c3e"
    m.face([p*.965+UP*.035 for p in ring_], mul(soil, .76), UP)
    for i in range(N): p, q = ring_[i], ring_[(i+1) % N]; c = tone(soil, .1, .5, R); m.face((p*.965+UP*.035, q*.965+UP*.035, q+UP*.02, p+UP*.02), mul(c, 1.35), UP); m.face((p+UP*.02, q+UP*.02, q*1.012-UP*.01, p*1.012-UP*.01), mul(c, .8), p)
    w = MB(); house = lambda x, y: abs(x-hx) < L/2+.06 and abs(y-hy) < W/2+.10; mill = lambda x, y: math.hypot(x-mx, y-my) < .345
    for k, x in enumerate((-.725, -.565, -.405, -.245, -.085, .072, .328, .485, .645, .755)):
        lim = min(F*.866, (F-abs(x)-.05)*1.732)-.055; Y = [-lim+2*lim*j/6 for j in range(7)]; g0 = mix("dc9a22", "f4bd3c", (.55, .15, .8, .35, 1, .45, .75, .2, .9, .4)[k]); y = -lim+.02; j = 0
        for y0, y1 in zip(Y, Y[1:]):
            if not (house(x, (y0+y1)/2) or mill(x, (y0+y1)/2)): [m.face((V((x+s*.055, y0, .034)), V((x+s*.055, y1, .034)), V((x, y1, .066)), V((x, y0, .066))), mul(soil, 1.25 if s > 0 else 1.0), (s, 0, 1)) for s in (1, -1)]
        while y < lim:
            if not (house(x, y) or mill(x, y)):          # an ear: a thin stalk, two tiers of grain, a pale tip; the whole row bows one way
                p = V((x+(-.030, .012, -.008, .030)[j % 4]+R.uniform(-.008, .008), y, .055)); H = R.uniform(.30, .37); ln = V((.050+.018*math.sin(y*6+x*3)+R.uniform(-.010, .010), .034+R.uniform(-.010, .010), 0)); r = R.uniform(.0235, .0275); ph = R.random()*2; g = tone(g0, .06, .3, R)
                A = [p+ln*.40+UP*H*.50+V((math.cos(ph+u*2.094), math.sin(ph+u*2.094), 0))*r*.92 for u in range(3)]; B = [p+ln*.75+UP*H*.76+V((math.cos(ph+1.05+u*2.094), math.sin(ph+1.05+u*2.094), 0))*r for u in range(3)]; tp = p+ln*1.12+UP*H; c0 = p+ln*.6+UP*H*.6
                for u in range(3): v = (u+1) % 3; w.face((p, A[u], A[v]), ["86602a", mul(g, .70), mul(g, .70)], (A[u]+A[v])/2-c0); w.face((A[u], A[v], B[u]), [mul(g, .84), mul(g, .84), g], (A[u]+A[v])/2-c0); w.face((A[v], B[v], B[u]), [mul(g, .84), g, g], (B[u]+B[v])/2-c0); w.face((B[u], B[v], tp), [mul(g, 1.06), mul(g, 1.06), "f0d690"], (B[u]+B[v])/2-c0)
            y += .0325; j += 1
    for x, y in ((-.335, .585), (-.405, .525), (-.315, .505), (-.455, .600), (.565, .345), (-.645, .075)): poppy(w, V((x, y, .03)), R.uniform(.255, .285), R)
    o = spare(w.obj(name="wheat")); a = o.data.attributes.new("soft", "INT", "FACE"); a.data.foreach_set("value", [1]*len(o.data.polygons)); b += [m.obj(), o]
    for i, y in enumerate((-.02, .13, .28, .43, .58)): b.append(hewn(.135, .115, .045, (hx+.014*(-1)**i, y, .018), "c9bfae", (0, 0, R.uniform(-9, 9)), .12, .9, .012, i))
    # ---- the cottage: stone foot, plaster between dark timbers, a deep roof of laid straw
    zf, zt, h = .12, .42, .30; b.append(place(rect_wall(L+.03, W+.03, 0, zf, 1, .15, 5, lo=True, c="b8b1a6"), (hx, hy, 0))); m = MB(); P = lambda x, y, z: V((hx+x, hy+y, z)); pl, pd = "f3e8cd", "d8c49a"
    for s in (1, -1):
        m.face((P(-L/2, s*W/2, zf), P(L/2, s*W/2, zf), P(L/2, s*W/2, zt), P(-L/2, s*W/2, zt)), [pd, pd, pl, pl], (0, s, 0)); m.face((P(s*L/2, -W/2, zf), P(s*L/2, W/2, zf), P(s*L/2, W/2, zt), P(s*L/2, 0, zt+h), P(s*L/2, -W/2, zt)), [pd, pd, pl, pl, pl], (s, 0, 0))
    b.append(m.obj()); bm_ = lambda p, q, w=.05, d=.035, up=UP, k=0: b.append(beam(p, q, w, d, OAKD, up, 1, False, k))
    for sx in (1, -1):
        for sy in (1, -1): bm_(P(sx*L/2, sy*W/2, zf-.01), P(sx*L/2, sy*W/2, zt+.01), .055, .055, (sx, 0, 0), 3+sx+sy)
        o = (sx, 0, 0); X = sx*(L/2+.006); bm_(P(X, -W/2, zt), P(X, W/2, zt), .035, .045, o, 1); bm_(P(X, 0, zt), P(X, 0, zt+h-.02), .045, .035, o, 2); bm_(P(X, -.13, zt+.02), P(X, 0, zt+h*.62), .035, .03, o, 3); bm_(P(X, .13, zt+.02), P(X, 0, zt+h*.62), .035, .03, o, 4)
    for sy in (1, -1): bm_(P(-L/2, sy*(W/2+.004), zt-.02), P(L/2, sy*(W/2+.004), zt-.02), .045, .035, UP, 7); bm_(P(-.13, sy*(W/2+.004), zf), P(-.13, sy*(W/2+.004), zt), .04, .03, (0, sy, 0), 8); bm_(P(.13, sy*(W/2+.004), zf), P(.13, sy*(W/2+.004), zt), .04, .03, (0, sy, 0), 9)
    b += [place(door(.15, .315, "9c3b2a", 3, True, "c9bfae", True), P(0, W/2, .02)), place(pane(.085, .115), P(.205, W/2, .215)), place(pane(.10, .115), P(L/2, 0, .24), (0, 0, -90)), place(pane(.11, .115), P(0, -W/2, .22), (0, 0, 180))]
    E, Wd = L/2+.075, W/2+.075; sl = h/(W/2); H = sl*Wd; z0 = zt+.02+h-H+.02; m = MB(); top = z0+H; sag = lambda x: .014*math.cos(x/E*3.14)
    for s in (1, -1):
        n = V((0, s*H, Wd)).normalized(); D = V((0, s*Wd, -H)).normalized(); thatch(m, lambda u, t, s=s, n=n: (P((.5-u)*2*E, s*Wd*(1-t), z0+H*t+sag((.5-u)*2*E)), n), 3, 27, R, .058)
        m.face((P(-E*.99, s*Wd, z0-.012), P(E*.99, s*Wd, z0-.012), P(E*.99, 0, top-.02), P(-E*.99, 0, top-.02)), "6a4a20", (0, -s, -1)); [m.face((P(e*E*.99, s*Wd, z0-.014), P(e*E*.99, s*Wd, z0+.03), P(e*E*.99, 0, top+.03), P(e*E*.99, 0, top-.05)), [mul(STRAW[1], .62), STRAW[1], STRAW[1], mul(STRAW[1], .62)], (e, 0, 0)) for e in (1, -1)]
        # the ridge: one thick saddle of straw with a waved hem, held by a rod and cross pegs of hazel
        K = 16; q = lambda x, d, l, D=D, n=n: P(x, 0, top+sag(x)+.030)+D*d+n*l; hem = [.118+.020*math.cos(2*math.pi*k/4) for k in range(K+1)]; X = [-E*1.012+2.024*E*k/K for k in range(K+1)]
        for k in range(K):
            x0, x1, d0, d1 = X[k], X[k+1], hem[k], hem[k+1]; c = mul("cfa657", R.uniform(.95, 1.06)); lt = mix(mul(c, 1.08), "f4dda6", .45); m.face((q(x0, 0, .052), q(x1, 0, .052), q(x1, d1, .052), q(x0, d0, .052)), [c, c, lt, lt], n); m.face((q(x0, d0, .052), q(x1, d1, .052), q(x1, d1-.006, -.004), q(x0, d0-.006, -.004)), [lt, lt, mul(c, .5), mul(c, .5)], D)
        for e in (1, -1): x = X[0] if e < 0 else X[-1]; m.face((q(x, -.01, -.02), q(x, 0, .052), q(x, hem[0], .052), q(x, hem[0], -.004)), [mul(c, .6), c, c, mul(c, .6)], (e, 0, 0))
        def rod(a, b_, w_, c): x = (b_-a).cross(n).normalized()*w_/2; m.face((a-x, b_-x, b_+x, a+x), mul(c, 1.15), n); [m.face((a+x*e, b_+x*e, b_+x*e*1.1-n*.014, a+x*e*1.1-n*.014), mul(c, .6), x*e) for e in (1, -1)]
        rod(q(X[0]*.985, .078, .066), q(X[-1]*.985, .078, .066), .022, "80562c"); [rod(q(x, .0, .066), q(x, .078, .067), .020, "80562c") for x in (-E*.86+2*E*.86*k/6 for k in range(7))]
    m.face([P(x, y_, top+z_) for x, y_, z_ in ()] or [P(-E*1.012, -.03, top+.078), P(E*1.012, -.03, top+.078), P(E*1.012, .03, top+.078), P(-E*1.012, .03, top+.078)], "cfa657", UP)
    b.append(m.obj())
    for z, wd, dp, c in ((.50, .15, .13, "a9a197"), (.62, .14, .125, "bdb5a9"), (.74, .145, .13, "a9a197"), (.85, .135, .12, "b8b0a4"), (.955, .18, .165, "8f887d")): b.append(hewn(wd, dp, .125 if z < .9 else .05, P(.185, -.09, z), c, (0, 0, R.uniform(-4, 4)), .06, 1, .014, int(z*100)))
    b.append(place(cbox((.075, .065, .012), color="2b2320", ch=.0), P(.185, -.09, 1.0)))
    # ---- the mill: field stone below, plaster and posts above, a straw cap like a hat
    r = lambda z: .275-.105*z/1.12; b.append(place(round_wall(r(0)+.012, r(.40)+.008, 0, .40, 3, 8, 6, .02, c="b8b1a6", lo=True, depth=.026), (mx, my, 0))); b.append(fade(place(lathe([(r(.38)-.006, .38), (r(1.16)-.006, 1.16)], color=pl, sides=8, bevel=0, spin=.5), (mx, my, 0)), pd, None, .38, .62))
    hx8 = lambda k, z, q=0: V((mx+(r(z)+q)*math.cos(rad(45*k+22.5)), my+(r(z)+q)*math.sin(rad(45*k+22.5)), z))
    for k in range(8): bm_(hx8(k, .40), hx8(k, 1.15), .042, .035, hx8(k, 0)-V((mx, my, 0)), k); [bm_(hx8(k, z, .004), hx8(k+1, z, .004), .035, .045, UP, k+3) for z in (.42, .80)]
    b += [place(hoop(r(1.12)-.01, 1.10, .05, 8, 8, "iron", spin=.5), (mx, my, 0)), place(pane(.095, .14), (mx, my+r(.55)*.93, .53)), place(pane(.085, .13), (mx-r(.55)*.93, my, .54), (0, 0, 90)), place(pane(.085, .13), (mx+r(.92)*.93, my, .88), (0, 0, -90))]
    m = MB(); C = lambda u, t: (lambda a, q: (V((mx+math.cos(a)*q, my+math.sin(a)*q, 1.12+.47*t)), V((math.cos(a)*.47, math.sin(a)*.47, .33)).normalized()))(2*math.pi*u, .335*(1-t)**.86+.012); thatch(m, C, 4, lambda t: max(9, round(8*(1-t*.75))*3), R, .055, True); m.face([V((mx+math.cos(2*math.pi*i/12)*.33, my+math.sin(2*math.pi*i/12)*.33, 1.115)) for i in range(12)], "5a3d1c", -UP); b.append(m.obj())
    b += [place(lash((0, 0, 1.56), UP, .042, 3, .02, 8), (mx, my, 0)), place(lathe([(.03, 1.56), (.05, 1.62), (0, 1.70)], color="dcb363", sides=7, bevel=0), (mx, my, 0))]
    hk = P(-.225, W/2+.115, .45); b.append(tube([P(-.225, W/2+.03, .43), P(-.225, W/2+.09, .475), hk], [.011, .011, .008], "iron", 5, "metal"))
    hub = V((mx, my+.36, 1.03)); b += [beam((mx, my+.05, 1.03), (mx, my+.33, 1.03), .085, None, OAK, cuts=1, seed=3), strap((mx, my+.27, 1.03), (0, 1, 0), .085, None, .03)]
    for i in range(5): a = (.2, 1.35, 2.5, 3.7, 5.3)[i]; q = hex_r(a, F)*1.005; b.append(tuft((math.cos(a)*q, math.sin(a)*q, 0), .10, 5, .03, seed=i))
    base = strip_down(join(b, "Farm"), -.8); ln = hung(hk, .85, par=base)
    # ---- four sails: a spar, a lattice and a bellied cloth with a blue hem
    s = [lathe([(0, -.05), (.075, -.04), (.08, .02), (.05, .05), (0, .055)], color=OAKD, sides=8, bevel=0), lathe([(.045, .05), (.04, .075), (0, .09)], color="gold", sides=8, bevel=0, kind="metal")]; s = [place(o, rot=(-90, 0, 0)) for o in s]
    for i in range(4):
        m = MB(); X = (.012, .085, .165); Z = [.16, .27, .38, .49, .60]; bl = lambda j, k: V((X[j], .012+.030*math.sin(math.pi*j/2)*math.sin(math.pi*(k+.6)/4.6)-.012*j, Z[k]))
        for k in range(4):
            for j in range(2): c = "royal" if k == 3 else ("f6efdc" if (k+j) % 2 else "ece2c8"); q4 = [(bl(j, k), .9), (bl(j+1, k), 1.05), (bl(j+1, k+1), 1.05), (bl(j, k+1), .9)]; [m.face([q4[t][0]+o for t in tr], [mul(c, q4[t][1] if g > 0 else .85) for t in tr], (0, g, 0)) for g, o in ((1, V((0, .005, 0))), (-1, V())) for tr in ((0, 1, 2), (0, 2, 3))]          # both sides split along one diagonal, or the back pokes through
        for k in range(5): bar(m, (-.045, Z[k]), (.178, Z[k]), .017, .02, OAKD, -.022+.0)
        bar(m, (.168, Z[0]-.01), (.168, Z[4]+.01), .017, .02, OAKD, -.02); bar(m, (-.04, Z[0]-.01), (-.04, Z[4]+.01), .014, .02, OAKD, -.02)
        q = (bl(1, 3)+bl(1, 4))/2; sr = place(star(.042, .014, .010), q+V((0, .008, 0)))
        s.append(place(join([spare(m.obj()), sr, beam((0, -.004, .03), (0, -.004, .655), .036, .034, OAK, (0, 1, 0), 1, False, i)], "sail"), rot=(0, 45+90*i, 0)))
    S = place(join(s, "Sails"), hub, scale=1.24); pivot(S, hub); even(lambda: clip("idle", T, {S: {"rot": [(t, (0, 90*t, 0)) for t in range(T+1)]}, **swing(ln, T, 8, 5)}, True)); done("farm")
# ================================================================ LUMBER CAMP: a great forged saw blade biting through a trunk
@asset
def lumber_camp():
    R = random.Random(7); b = []; y0 = -.12; cz = .90; rr = .585; T = 6; TL = 15; C = V((0, y0, cz)); N_ = V((0, math.cos(rad(TL)), math.sin(rad(TL)))); lean = lambda o: place(o, C, (TL, 0, 0))          # the blade leans back, so its face meets the camera
    # ---- a deck of split boards on corner stones
    st = [hewn(.25, .23, .078, (.660*math.cos(rad(60*k)), .660*math.sin(rad(60*k)), 0), "a9a49e", (0, 0, 60*k), .1, .92, .018, k) for k in range(6)]; b += st
    m = MB(); m.face([V((x, y, .050)) for x, y in ((.70, 0), (.40, .53), (-.40, .53), (-.70, 0), (-.36, -.62), (.36, -.62))], "2e1e14", UP); b.append(spare(m.obj())); y = -.60; i = 0          # shadow under the boards, so no grass shines through the gaps
    while y < .64:
        l = 2*(.775-(abs(y)+.05)/1.732); cut = R.uniform(-.25, .25); c = lambda: R.choice(("a97a48", "b98a56", "9c6d3e"))
        for a, e in ((-l/2+R.uniform(-.012, .012), cut-.005), (cut+.005, l/2+R.uniform(-.012, .012))): b.append(place(plank(e-a, .118, .036, c(), 1, 2, i), ((a+e)/2, y, .052))); i += 1
        y += .124
    # ---- the trunk on its two cradles, sawn open along the top as far as the blade
    zt = .315; r = .155; b.append(felled((-.79, y0, zt), (.79, y0, zt), r, 3, "70492d", 12, 40))
    m = MB(); X = [.10, .32, .55, .775]; [m.face((V((p, y0-w0, z)), V((q, y0-w0, z)), V((q, y0+w0, z)), V((p, y0+w0, z))), c, UP) for p, q in zip(X, X[1:]) for w0, z, c in ((.052, zt+r*.985+.006, "e9c487"), (.018, zt+r*.985+.009, "4a2f1a"))]; m.face((V((.794, y0-.018, zt-.12)), V((.794, y0+.018, zt-.12)), V((.794, y0+.018, zt+r)), V((.794, y0-.018, zt+r))), "4a2f1a", (1, 0, 0)); b.append(spare(m.obj()))
    for x in (-.55, .55):
        b.append(beam((x, y0-.27, .13), (x, y0+.27, .13), .10, .09, OAKD, cuts=1, seed=int(x*10)))
        for s in (1, -1): b += [beam((x, y0+s*.235, .13), (x, y0+s*.165, .40), .062, .055, OAK, (1, 0, 0), 1, False, int(x*7)+s)]
        b.append(aim(place(lash((0, 0, 0), UP, r+.006, 2, .022, 12)), (x*1.02, y0, zt), (1, 0, 0)))
    # ---- the frame stands behind the blade, so nothing covers its face: two leaning legs, a tie, two long props
    H = C-N_*.20; back = (0, -1, 0)
    for s in (1, -1):
        p, q = V((s*.50, y0-.23, .085)), H+V((-s*.035, 0, .17)); b += [beam(p, q, .105, .09, OAK, back, 2, True, s+3), strap(p.lerp(q, .10), q-p, .105, .09, .05, up=back), beam((s*.24, -.66, .085), H+V((s*.05, -.03, -.06)), .075, .07, OAKD, (s, 0, 0), 1, True, s+6)]
    b += [beam((-.37, y0-.225, .46), (.37, y0-.225, .46), .07, .06, OAKD, cuts=1, seed=5), place(lash((0, 0, 0), UP, .080, 4, .024, 9), H+UP*.115), aim(cbox((.24, .20, .12), color="iron", ch=.022, kind="metal"), H-N_*.05, N_), aim(lathe([(.040, 0), (.040, .24)], color="steel", sides=8, bevel=0, kind="metal"), H, N_)]
    # ---- a low heap of sawdust under the cut; boards already sawn, held by stakes
    b.append(heap(.12, .14, .30, .20, .175, R, .080))
    for i in range(5): b.append(place(plank(.62-.035*(i % 2), .17, .040, ("e6c084", "d8ab6c", "edcb94", "dcb277", "e9c68c")[i], 0, 2, i+40), (-.30+.012*(-1)**i, .47+.012*(-1)**i, .088+.044*i), (0, 0, 3+2.5*(-1)**i)))
    for x in (-.50, -.12): b.append(place(cbox((.034, .21, .236), color="a9824c", ch=.008), (x, .47, .083), (0, 0, 3)))
    rooted(b, ((64, .82, "t"), (71, .83, .044), (57, .84, .028), (118, .83, "t"), (124, .84, .036), (3, .86, "t"), (176, .85, "t"), (184, .86, .034), (240, .84, "t"), (296, .84, "t")), 9); sk = Skin(st); b.append(moss_line(sk, (.345, .665, .08), (.47, .565, .08), .04, 3, c="6d8a3f", light="8aa64a", dark="48602f"))
    hk = V((.585, y0+.40, .50)); b += [beam((.56, y0+.235, .13), (.575, y0+.27, .60), .05, .05, OAKD, (1, 0, 0), 1, True, 4), tube([(.575, y0+.27, .57), (.58, y0+.33, .60), (.585, y0+.39, .57), hk], [.013, .013, .012, .009], "iron", 5, "metal")]
    base = strip_down(join(b, "Lumber"), -.8); ln = hung(hk, 1.05, par=base)
    # ---- the blade, three clear bands: dark hammered heart, steel ring, bright ground edge with eleven deep hooks; a riveted boss of gold and iron
    n = 11; da = 2*math.pi/n; g, mt = MB(), MB(); P = lambda q, a, d: V((q*rr*math.sin(a), d, q*rr*math.cos(a))); E0 = ((.775, 0), (.90, .44), (1.0, .93), (.845, .74), (.735, .80), (.775, 1.0)); I0 = (0, .44, .80, 1.0)
    for s in (1, -1):
        O = V((0, s, 0)); e = s*.012; f = s*.024
        for i in range(n):
            a = da*i; X = [P(q, a+da*u, e*(.35 if q == 1 else 1)) for q, u in E0]; J = [P(.68, a+da*u, s*.019) for u in I0]; M_ = P(.80, a+da*.44, e*1.15); W = "e6edf4"
            for poly, c in (((J[0], X[0], M_, J[1]), [mul(W, .84), W, W, mul(W, .84)]), ((J[1], M_, X[3], X[4], J[2]), [mul(W, .90), W, W, W, mul(W, .90)]), ((J[2], X[4], X[5], J[3]), [mul(W, .90), W, W, mul(W, .90)]), ((X[0], X[1], M_), "ffffff"), ((X[1], X[2], X[3], M_), ["ffffff", "ffffff", "d3dde8", W])): g.face(poly, c, O)
            for u in range(5): o_ = X[u].cross(O)*0+(X[u]+X[u+1])/2; g.face((X[u], X[u+1], V((X[u+1].x, 0, X[u+1].z)), V((X[u].x, 0, X[u].z))), "aab6c6" if u in (0, 1) else "8794a8", (X[u+1]-X[u]).cross(V((0, 1, 0))) if (X[u+1]-X[u]).cross(V((0, 1, 0))).dot(o_) > 0 or u in (2, 3) else -(X[u+1]-X[u]).cross(V((0, 1, 0))))
            for h_ in (0, 1):
                a0, a1 = a+da*h_/2, a+da*(h_+1)/2; c = tone("8fa0b7", .08, .5, R); mt.face((P(.68, a0, s*.0195), P(.68, a1, s*.0195), P(.575, a1, f), P(.575, a0, f)), [mul(c, 1.10), mul(c, 1.10), mul(c, .92), mul(c, .92)], O)
            c = tone("425069", .16, .6, R); g.face((P(.575, a, f), P(.575, a+da, f), P(.42, a+da, f*1.08), P(.42, a, f*1.08)), [mul(c, 1.12), mul(c, 1.12), mul(c, .92), mul(c, .92)], O); c = tone("3e4c64", .14, .6, R); g.face((P(.42, a, f*1.08), P(.42, a+da, f*1.08), P(.24, a+da, f*1.12), P(.24, a, f*1.12)), c, O)
        for k in range(3):          # three long slots bend from the heart to the ring
            L = [(.33+.19*t, 2*math.pi*k/3+1.15*t, .026*math.sin(math.pi*(.10+.80*t))) for t in (j/6 for j in range(7))]
            for (q0, a0, w0), (q1, a1, w1) in zip(L, L[1:]): g.face((P(q0-w0, a0, f*1.16), P(q0+w0, a0, f*1.16), P(q1+w1, a1, f*1.16), P(q1-w1, a1, f*1.16)), "121722", O); g.face((P(q0-w0, a0, f*1.16), P(q0-w0-.012, a0, f*1.16), P(q1-w1-.012, a1, f*1.16), P(q1-w1, a1, f*1.16)), "8ea0b8", O)
        B_ = [(.265, .030, "c98f22"), (.262, .052, "f0b83c"), (.205, .056, "d99f28"), (.200, .050, "2f3440"), (.105, .060, "4a5160"), (.100, .092, "b9c4d2"), (.055, .100, "e8eef5")]
        for (q0, d0, c0), (q1, d1, c1) in zip(B_, B_[1:]): [mt.face((P(q0, da*k, s*d0), P(q0, da*(k+1), s*d0), P(q1, da*(k+1), s*d1), P(q1, da*k, s*d1)), tone(c1, .05, .3, R), O+P(1, da*(k+.5), 0)*.3) for k in range(n)]
        mt.face([P(.055, da*k, s*.100) for k in range(n)], "e8eef5", O); [nail(mt, P(.155, 2*math.pi*k/6, s*.054), O, .020, "f3bd3f") for k in range(6)]
    S = lean(join([spare(g.obj()), spare(mt.obj("metal"))], "Blade")); pivot(S, C); parent(S, base); e = None; K = []
    for k in range(T*FPS+1): e = Matrix.Rotation(2*math.pi*k/(T*FPS), 3, N_).to_euler("XYZ", e) if e else Matrix.Rotation(0, 3, N_).to_euler("XYZ"); K.append((k/FPS, tuple(math.degrees(a) for a in e)))
    even(lambda: clip("idle", T, {S: {"rot": K}, **swing(ln, T, 8, 5, 0, 3)}, True)); done("lumber_camp", yaw=205, pitch=24)
# ================================================================ MINE: a dwarven gate of warm stone set into four grey boulders
def boulder(x, y, r, h, seed, slope, lean=(0, 0), sq=(1, 1), c=GREY, bevel=.026, belly=1.02, dip=.24, turn=0.0):
    """A big calm boulder: few broad planes and one light sloping crown that rises to a point on its `slope` side (degrees)."""
    R = random.Random(seed); P = []; ph = rad(turn); up_ = rad(slope)
    for z, k, n in ((-.02, .96, 6), (h*.34, belly, 6), (h*.64, .84, 5)):
        for i in range(n):
            t = 2*math.pi*(i+R.uniform(-.16, .16)+.5*(n == 5))/n+ph; q = r*k*R.uniform(.92, 1.05); P.append((x+lean[0]*z+math.cos(t)*q*sq[0], y+lean[1]*z+math.sin(t)*q*sq[1], z*(1+R.uniform(-.05, .05) if z > 0 else 1)))
    for a, q, k in ((-14, .40, 1), (34, .46, 1-dip*.16), (105, .62, 1-dip*.62), (178, .66, 1-dip*1.2), (262, .60, 1-dip*.70)): t = up_+rad(a); z = h*k; P.append((x+lean[0]*z+math.cos(t)*r*q*sq[0], y+lean[1]*z+math.sin(t)*r*q*sq[1], z))
    return rock(P, c, bevel, seed, .34, .80, 0, h)
def rift(sk, p, n, d, l, w=.020, seed=0, c="4f4d5a", light="c6c5cd", bend=.10):
    """One long, nearly straight crack with a light lip on its sunny side."""
    R = random.Random(seed); p, n = V(p), V(n).normalized(); d = V(d); d = (d-n*d.dot(n)).normalized(); s = n.cross(d); k = max(3, round(l/.09)); m = MB(); L = []
    for i in range(k+1): f = i/k; L.append((p+d*l*f+s*(R.uniform(-bend, bend)*l*.5*math.sin(math.pi*f)), w*math.sin(math.pi*(.12+.80*f))**.7 if 0 < i < k else .003))
    for (a, wa), (b, wb) in zip(L, L[1:]):
        for o0, o1, cc, lf in ((-.5, .5, c, .006), (.5, .95, light, .0055)): m.face([sk.lay(a+s*wa*o0, n, lf), sk.lay(a+s*wa*o1, n, lf), sk.lay(b+s*wb*o1, n, lf), sk.lay(b+s*wb*o0, n, lf)], cc, n)
    return spare(m.obj())
def lode(sk, P, w=.075, c="f4b52e", seed=0, spur=None):
    """A vein of gold standing proud of the rock: P = [(point, outward), ...] along its course; two faceted halves, a dark seam round it."""
    R = random.Random(seed); m, g = MB(), MB(); L = []; K = len(P)-1
    for i, (p, n) in enumerate(P): p, n = V(p), V(n).normalized(); a, b = V(P[max(0, i-1)][0]), V(P[min(K, i+1)][0]); d = (b-a).normalized(); s = n.cross(d).normalized(); f = i/K; L.append((p, n, s, w*(math.sin(math.pi*(.10+.80*f))**.6)*(1.0 if i % 2 else .72) if 0 < i < K else w*.10))
    for (p, n, s, a), (q, n1, s1, b) in zip(L, L[1:]):
        o = (n+n1)/2; X = lambda e, lf, u: (sk.lay(p+s*a*e, n, lf) if u == 0 else sk.lay(q+s1*b*e, n1, lf)); m.face([X(-.5, .005, 0)-s*.013, X(.5, .005, 0)+s*.013, X(.5, .005, 1)+s1*.013, X(-.5, .005, 1)-s1*.013], "5a5864", o)
        t = R.uniform(.92, 1.08); hi, lo = mix(mul(c, 1.2*t), "fff2c0", .30), mul(c, .74*t); A, B = X(R.uniform(-.1, .1), .010+a*.36, 0), X(R.uniform(-.1, .1), .010+b*.36, 1)
        for e, cc in ((-.5, hi if s.z < 0 else lo), (.5, lo if s.z < 0 else hi)): g.face([X(e, .004, 0), A, B, X(e, .004, 1)], cc, o+s*e*1.4)
    return [spare(m.obj()), spare(g.obj("metal"))]
def mine_parts(ic=False):
    """ic = the icon: one peak, one lantern, no small stones, a bigger heap of gold."""
    R = random.Random(5); b = []; yf = .27; hw = .235; ho = .70; TN = "d8b988"; zc = .10
    # ---- the hill: one peak, two shoulders, a knee stone at the foot
    C = [(-.06, -.36, .43, 1.46, 41, 215, (-.03, -.02), (1.06, .96), .24, 12), (.48, -.22, .29, .98, 43, 330, (.03, -.05), (.92, 1.12), .28, 40), (-.55, -.17, .265, .76, 47, 190, (-.05, -.03), (.94, 1.14), .30, 5), (-.605, .27, .160, .36, 44, 200, (0, 0), (.95, 1.1), .30, 20), (.645, .20, .135, .25, 46, 330, (0, 0), (.95, 1.2), .30, 50)]
    if ic: C = C[:1]+[(.50, -.10, .22, .62, 43, 330, (.03, -.05), (.95, 1.1), .28, 40)]
    rk = [boulder(x, y, r, h, sd, sl, le, sq, dip=dp, turn=tu, bevel=.034 if r > .2 else .022) for x, y, r, h, sd, sl, le, sq, dp, tu in C]; b += rk; sk = Skin(rk)
    ray = lambda o, d: (lambda h: (h[0], h[1]) if h[0] is not None else None)(sk.t.ray_cast(V(o), V(d).normalized()))
    see = lambda x, z, a=90, y=-.36: ray((x+math.cos(rad(a))*2, y+math.sin(rad(a))*2, z), (-math.cos(rad(a)), -math.sin(rad(a)), 0))          # the rock as someone meets it who looks at (x, y) from angle a
    b += lode(sk, [q for q in (see(x, z) for x, z in ((-.06, 1.34), (-.01, 1.24), (-.09, 1.13), (-.03, 1.01), (-.10, .90), (-.05, .78), (-.10, .64))) if q], .19, "ffc22e", seed=2)
    if not ic: b += lode(sk, [q for q in (see(x, z, 65, -.22) for x, z in ((.50, .84), (.54, .73), (.49, .62), (.53, .48))) if q], .125, "ffc22e", seed=4)
    [b.append(snug(sk, rift(sk, q[0], q[1], d, l, w, i), .03)) for i, (q, d, l, w) in enumerate(((see(-.26, 1.24, 105), (-.16, 0, -1), .66, .026),)) if q]
    for x, z, a, k in ((.16, 1.02, 90, .115), (-.24, .86, 100, .10), (.60, .44, 70, .085), (-.62, .42, 110, .085), (.24, 1.22, 75, .085)):          # nuggets as big as heads stand out of the rock
        q = see(x, z, a)
        if q: b.append(rock([q[0]+q[1]*k*.35+V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))).normalized()*k*R.uniform(.85, 1.1) for _ in range(13)], "ffc22e", .016, 5, .4, .9, kind="metal"))
    # ---- the tunnel: warm timber light at the mouth, black behind
    m = MB(); bk, wm = "1a0f0a", "c07a34"; x, y0, y1, z = hw, yf+.02, yf-.24, ho+.02; A = lambda sx, y, z_: V((sx*x, y, z_))
    m.face((A(-1, y1, 0), A(1, y1, 0), A(1, y1, z), A(-1, y1, z)), bk, (0, 1, 0)); m.face((A(-1, y0, .012), A(1, y0, .012), A(1, y1, .012), A(-1, y1, .012)), [wm, wm, bk, bk], UP); m.face((A(-1, y0, z), A(1, y0, z), A(1, y1, z), A(-1, y1, z)), [wm, wm, bk, bk], -UP); [m.face((A(s, y0, 0), A(s, y1, 0), A(s, y1, z), A(s, y0, z)), [wm, bk, bk, wm], (-s, 0, 0)) for s in (1, -1)]; b.append(spare(m.obj()))
    # ---- the gate: battered pillars, and over them courses that run back into the hill like a stepped roof, so it reads from the side as well
    F = lambda pts, d, c, k, back=.13: rock([V((x_*(1+R.uniform(-.012, .012)), yf-.02+(d/2*R.uniform(.97, 1.03) if sy > 0 else -d/2-back), zc+(z_ if z_ < .57 else .57+(z_-.57)*.84))) for x_, z_ in pts for sy in (1, -1)], c, .022, k, .34, .95); gate = []
    for s in (1, -1):
        X = s*(hw+.115)
        for w, d, h, z, c, k in ((.27, .30, .10, 0, mul(TN, .84), 1), (.225, .25, .22, .10, TN, 2), (.21, .235, .27, .32, mul(TN, 1.04), 3), (.265, .28, .11, .59, mul(TN, .94), 4)): gate.append(hewn(w, d+.10, h-.006, (X, yf-.07, z), c, (0, 0, 0), .035, .97 if k in (2, 3) else 1, .02, k*3+s))
        for x0, x1, z0, z1, z2, d, k, t in ((.50, .335, .605, .725, .735, .265, 1, 1.0), (.328, .195, .605, .74, .75, .255, 2, .95), (.485, .362, .745, .80, .825, .245, 3, .92), (.355, .240, .757, .85, .89, .25, 4, 1.04)): gate.append(F(((s*x0, z0), (s*x1, z0), (s*x1, z2), (s*x0, z1)), d, mul(tone(TN, .08, .9, R), t), k*3+s))
    # ---- the crest: one great wedge over the mouth, its face leaning back so the sign on it looks up at the player
    y0, z0, ly, lz = .435, .650, -.235, .430; Lc = math.hypot(ly, lz); tl = math.degrees(math.atan2(-ly, lz)); on = lambda o, t, lift=0.0: place(o, V((0, y0+ly*t/Lc, z0+lz*t/Lc))+V((0, lz, -ly))/Lc*lift, (tl, 0, 0))
    gate.append(rock([V((s*w, y, z)) for s in (1, -1) for w, y, z in ((.185, y0, z0), (.190, y0-.02, z0-.02), (.240, y0+ly, z0+lz), (.240, .04, z0+lz), (.185, .02, z0-.02))]+[V((0, y0+ly-.01, z0+lz+.065)), V((0, .04, z0+lz+.065))], mul(TN, 1.08), .024, 3, .34, .95)); b += gate
    sh = lambda k: [(-.140*k, .035-(k-1)*.12), (.140*k, .035-(k-1)*.12), (.196*k, .425+(k-1)*.10), (0, .478+(k-1)*.12), (-.196*k, .425+(k-1)*.10)]
    b += [on(cprism(sh(1.0), .034, color="e2a62c", ch=.008, kind="metal"), 0), on(cprism(sh(.86), .034, color=lambda p, n: mix("royal_dark", "royal", .35+p.z*1.6), ch=.0), 0, .007)]
    g = MB(); [bar(g, (s*.205, .658+zc), (s*.497, .655+zc), .036, .024, "e9ae2c", yf-.02+.124) for s in (1, -1)]; b.append(g.obj("metal"))
    # ---- the hammer of the dwarves, one bold sign: square head, two flared striking faces, long bound handle, pommel
    GD = "f3bb3c"; pale = lambda c: (lambda p, n: mul(c, 1.25) if n.z > .3 else mul(c, .66) if n.z < -.3 else col(c)); hm = [cbox((.190, .105, .135), (0, .035, -.0675), pale(GD), ch=.012, kind="metal"), cbox((.050, .060, .26), (0, .024, -.32), pale("dda02a"), ch=.010, kind="metal"), cbox((.086, .078, .052), (0, .026, -.355), pale(GD), ch=.014, kind="metal")]
    for s in (1, -1): hm.append(place(lathe([(.098, 0), (.124, .022), (.124, .044), (.094, .066)], color=lambda p, n: mul(GD, 1.30) if n.z > .5 else mul(GD, .95), sides=4, spin=.5, kind="metal", bevel=0), (s*.088, .040, 0), (0, 90*s, 0), (1, .78, 1)))
    for z in (.18, .235): hm.append(cbox((.060, .072, .022), (0, .024, -z), "7a4c1c", ch=.004, kind="metal"))
    b.append(on(place(join(hm, "hammer"), scale=1.42), .400, .022))
    # ---- pit props under the lintel
    for s in (1, -1): b += [beam((s*(hw-.035), yf+.055, 0), (s*(hw-.055), yf+.055, ho-.06), .07, .065, OAK, (0, 1, 0), 2, True, 3+s), strap((s*(hw-.04), yf+.055, .13), UP, .07, .065, .035)]
    b.append(beam((-hw-.01, yf+.06, ho-.045), (hw+.01, yf+.06, ho-.045), .08, .075, OAKD, cuts=2, seed=8))
    # ---- iron rails running out over the sleepers
    for i, y in enumerate((.36, .475, .59, .705)): b.append(place(plank(.40, .065, .035, ("7d5734", "6b4729")[i % 2], 1, 1, i), (0, y, .004), (0, 0, R.uniform(-3, 3))))
    for s in (1, -1): m = MB(); X = s*.115; Q = lambda dx, y, z: V((X+dx, y, z)); m.face((Q(-.013, .05, .07), Q(.013, .05, .07), Q(.013, .765, .07), Q(-.013, .765, .07)), "c3cbd6", UP); [m.face((Q(e*.013, .05, .07), Q(e*.013, .765, .07), Q(e*.018, .765, .035), Q(e*.018, .05, .035)), "6a7280", (e, 0, 0)) for e in (1, -1)]; m.face((Q(-.013, .765, .07), Q(.013, .765, .07), Q(.018, .765, .035), Q(-.018, .765, .035)), "8b93a0", (0, 1, 0)); b.append(m.obj("metal"))
    # ---- the cart, heaped with gold
    cy, cz = .60, .125; ct = []; W0, W1, D0, D1, H = .115, .165, .12, .145, .17; IR = "565c6c"
    for k in range(3):
        a0, a1 = k/3+.012, (k+1)/3-.012; L = lambda a, b_, t: a+(b_-a)*t; c = tone("9c6836", .1, .7, R); m = MB()
        for sx, sy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            pt = lambda e, t, o=0: V(((e*L(W0, W1, t)) if sx == 0 else sx*(L(W0, W1, t)+o), (e*L(D0, D1, t)) if sy == 0 else sy*(L(D0, D1, t)+o), H*t)); m.face((pt(-1, a0, .006), pt(1, a0, .006), pt(1, a1, .006), pt(-1, a1, .006)), [mul(c, .82)]*2+[mul(c, 1.12)]*2, (sx, sy, 0)); m.face((pt(-1, a1, .006), pt(1, a1, .006), pt(1, a1+.02, -.004), pt(-1, a1+.02, -.004)), mul(c, 1.4), (sx, sy, 1))
        ct.append(m.obj())
    m = MB(); [m.face((V((sx*W0, sy*D0, 0)), V((sx*W1, sy*D1, H)), V((sx*W1, sy*(D1-.05), H)), V((sx*W0, sy*(D0-.04), 0))), "3a2413", (sx, 0, 0)) for sx in (1, -1) for sy in (1, -1)]; m.face((V((-W1, -D1, H*.8)), V((W1, -D1, H*.8)), V((W1, D1, H*.8)), V((-W1, D1, H*.8))), "8a5f1e", UP); ct.append(m.obj())
    for sx in (1, -1): ct += [cbox((.032, .325, .034), (sx*.17, 0, H-.018), IR, ch=.008, kind="metal")]+[beam((sx*(W0+.012), sy*.10, -.01), (sx*(W1+.012), sy*.10, H), .04, .018, IR, (1, 0, 0), 0, False, 1) for sy in (1, -1)]
    for sy in (1, -1): ct += [cbox((.36, .032, .034), (0, sy*.15, H-.018), IR, ch=.008, kind="metal"), cbox((.30, .03, .03), (0, sy*.08, -.03), "3f424d", ch=0, kind="metal")]
    for sx in (1, -1):
        for y in (-.08, .08): ct.append(place(lathe([(.062, 0), (.068, .01), (.060, .034), (.03, .036), (.026, .05), (0, .052)], color=lambda p, n: mul("7d8592", 1.2 if n.z > .8 else .85), sides=9, kind="metal", bevel=0), (sx*.118, y, -.03), (0, 90*sx, 0)))
    for i, (x, y, z, r) in enumerate(((.0, .0, .235, .115), (-.085, .055, .185, .088), (.088, .045, .19, .090), (-.075, -.07, .19, .084), (.082, -.065, .185, .086))): r *= 1.15 if ic else 1.05; ct.append(rock([V((x, y, z))+V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.7, .9))).normalized()*r*R.uniform(.80, 1.0) for _ in range(11)], mul("ffc136", (1.0, .92, 1.06, 1.02, .94)[i]), .010, 80+i, .42, .94, own=True))
    b.append(place(join(ct, "cart"), (0, cy+(.06 if ic else 0), cz), scale=1.28 if ic else 1.18))
    if not ic:          # what holds it to the ground
        for i, (x, y, r_) in enumerate(((-.50, .47, .050), (-.43, .52, .030), (.52, .40, .040))): b.append(pebble((x, y, 0), r_, "97959e", i))
        for i, (x, y, h) in enumerate(((-.56, .43, .13), (-.76, .13, .11), (.57, .37, .12), (.72, .02, .10), (.40, .53, .09))): b.append(tuft((x, y, 0), h, 5, .03, "hill", i))
        b.append(fern((-.44, .16, .0), .15, 6, .10, seed=3)); DK = dict(c="59682f", light="75823f", dark="3c4a24"); O = V((-.70, .70, 0)).normalized()
        b.append(moss_line(sk, V((-.76, .28, .055)), V((-.63, .43, .05)), .045, 4, O, **DK)); p0, n0 = see(-.33, .60, 115); b.append(moss_line(sk, p0+V((-.02, .02, .08)), p0+V((.03, .01, -.16)), .035, 6, n0, **DK))
    H_ = [V((s*(hw+.135), yf+.255, .60)) for s in (1, -1)]; H_ = H_[:1] if ic else H_
    for h in H_: b.append(tube([(h.x, yf+.09, .66), (h.x, yf+.17, .70), (h.x, yf+.235, .67), h], [.014, .014, .012, .009], "iron", 5, "metal"))
    base = strip_down(join(b, "Mine"), -.8); return [hung(h, 1.05, name="LanternL" if i == 0 else "LanternR", par=base) for i, h in enumerate(H_)]
@asset
def mine():
    T = 4
    if "--noshots" not in sys.argv: mine_parts(True); shade_scene(reach=.9, ao=.5); pic("mine", 201, 32); reset()
    A, B = mine_parts(); clip("idle", T, {**swing(A, T, 9, 6, 0), **swing(B, T, 8, 6, 2)}, True); done("mine", icon_=False)
# ================================================================ MANA WELL: a marble basin brimming with light, one great crystal hanging over it between three carved blades
def rooted(b, P, seed=0, grass="grass", h=.11):
    """What packs a foot into its ground: P = [(angle, distance in hexagons, "t" for a tuft of grass or a pebble's radius)]."""
    for i, (a, q, w) in enumerate(P): q *= hex_r(rad(a), 1); p = (q*math.cos(rad(a)), q*math.sin(rad(a)), 0); b.append(tuft(p, h*(.85+.12*(i*7 % 4)), 6, .03, grass, seed+i) if w == "t" else pebble(p, w, None, seed+i))
def spire(r, h, loc, d, lo, hi, seed, pale=1, kind="vc", foot=.82):
    """A six-sided crystal, deep below and bright above; `pale` of its tip faces catch the light."""
    R = random.Random(seed); m = MB(); ph = R.random(); rr = [R.uniform(.90, 1.10) for _ in range(6)]; T = V((R.uniform(-.2, .2)*r, R.uniform(-.2, .2)*r, h)); X = lambda i, k, z: V((r*k*rr[i % 6]*math.cos(2*math.pi*(i+ph)/6), r*k*rr[i % 6]*math.sin(2*math.pi*(i+ph)/6), z)); up_ = [h*(.62+R.uniform(-.09, .09)) for _ in range(6)]; best = R.randrange(6)
    for i in range(6):
        j = (i+1) % 6; f = R.uniform(.0, .55); c = lambda t: mix(lo, hi, min(1, f+t)); a, b, p, q = X(i, foot, 0), X(j, foot, 0), X(i, 1.08, up_[i]), X(j, 1.08, up_[j]); o = a+b
        m.face((a, b, q, p), [mul(c(0), .8), mul(c(0), .8), c(.45), c(.45)], o); m.face((p, q, T), "cfeeff" if pale and i == best else [c(.35), c(.35), mix(c(.8), "ffffff", .12)], o+UP*r)
    return aim(m.obj(kind, "spire"), loc, d)
@asset
def mana_well():
    R = random.Random(8); M_ = dict(c="f7f2e8", low="marble_shade"); zp = .16; z1 = .50; T = 6
    foot = plinth(((.80, .09), (.67, .07)), 6, moss=(62, 128), cracks=((232, .765, 60, .12),), chip=0); b = [foot, round_wall(.475, .455, zp-.01, z1, 2, 10, 3, .02, depth=.03, **M_), ring_stones(.435, z1-.005, .085, 12, .075, "fbf7ee", 5)]
    m = MB(); n = 24; ri = .405; q = lambda i, r, z: V((r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n), z))          # inside of the basin and the pool
    for i in range(n): m.face((q(i, ri, z1+.082), q(i+1, ri, z1+.082), q(i+1, ri-.01, .50), q(i, ri-.01, .50)), ["dfe9f7", "dfe9f7", "5f8fd6", "5f8fd6"], -q(i+.5, 1, 0))
    P = [(ri, "1a57c8"), (.32, "2a86ea"), (.20, "4fc0fa"), (.09, "9beeff")]
    for (r0, c0), (r1, c1) in zip(P, P[1:]): [m.face((q(i, r0, .520), q(i+1, r0, .520), q(i+1, r1, .525), q(i, r1, .525)), [c0, c0, c1, c1], UP) for i in range(n)]
    m.face([q(i, .09, .525) for i in range(n)], "9beeff", UP); b.append(spare(m.obj("glow_mana"))); g = MB()
    for r, w, a0, a1 in ((.33, .012, 0, 9), (.33, .012, 13, 21), (.245, .014, 4, 14)): [g.face((q(i, r-w*k0, .530), q(i+1, r-w*k1, .530), q(i+1, r+w*k1, .530), q(i, r+w*k0, .530)), "ice", UP) for i in range(a0, a1) for k0, k1 in ((math.sin(math.pi*(i-a0)/(a1-a0)), math.sin(math.pi*(i+1-a0)/(a1-a0))),)]
    b.append(g.obj("glow_mana")); b.append(hoop(.408, z1+.072, .024, 24, 0, d=.024))
    for i, (x, y, r, h, d, k) in enumerate(((0, -.01, .100, .47, (.05, .04, 1), "vc"), (.15, .03, .066, .27, (.42, .1, 1), "vc"), (-.14, .06, .068, .29, (-.36, .2, 1), "vc"), (.05, -.17, .055, .24, (.1, -.45, 1), "vc"), (-.02, .16, .052, .20, (-.1, .5, 1), "vc"))): b.append(spare(spire(r, h, (x, y, .47), d, "2a78e6", ("8fe0ff", "62c6ff")[i > 0], i+2, 0, k)))
    for a in (35, 145):          # a small shrine either side of the spill: blue glaze and a gold star in a stone frame that stands clear of the wall, on the step
        f = MB(); A = arch(.135, .190, 3); f.face([V((x, .068, z+.028)) for x, z in A], [mul("royal", .75), mul("royal", .75)]+["3b73de"]*(len(A)-2), (0, 1, 0))
        b.append(at_ang(join([cprism(arch(.235, .300, 3), .12, (0, 0, -.005), "f7f2e8", ch=.014), cprism(arch(.180, .240, 3), .05, (0, .038, .008), "e2a62c", ch=.008, kind="metal"), spare(f.obj()), place(star(.056, .018, .016), (0, .072, .118))], "niche"), .478, a, zp))
    # ---- the spill: a carved lip at the front, light running over it into a small round bowl
    b += [place(hewn(.20, .20, .075, (0, 0, 0), "fbf7ee", rough=.03, ch=.018, seed=2), (0, .505, z1-.01)), lathe([(.10, zp-.05), (.155, zp-.04), (.165, zp+.03), (.145, zp+.045), (.105, zp+.045), (.10, zp+.0)], (0, .655, 0), "f7f2e8", 10, bevel=0), lathe([(.150, zp+.040), (.153, zp+.054), (.125, zp+.054), (.122, zp+.040)], (0, .655, 0), "gold", 10, bevel=0, kind="metal")]; g = MB(); w = .042
    L = [(.40, z1+.074), (.50, z1+.070), (.60, z1+.066), (.622, z1+.02), (.632, z1-.12), (.64, zp+.06)]
    for (y0, z0), (y1, z1_) in zip(L, L[1:]): g.face((V((-w, y0, z0)), V((w, y0, z0)), V((w*1.05, y1, z1_)), V((-w*1.05, y1, z1_))), "ice", (0, .7, .7))
    g.face([V((math.cos(2*math.pi*i/10)*.115, .655+math.sin(2*math.pi*i/10)*.115, zp+.058)) for i in range(10)], "ice", UP); b.append(g.obj("glow_mana")); m = MB(); fo = "f2fdff"          # bright threads in the falling light, and a broken ring of foam where it lands
    for x0, x1, a, c_ in ((-.030, -.016, 0, 5), (.012, .022, 1, 5), (-.004, .003, 2, 4)): [m.face((V((x0, p[0]+.003, p[1]+.004)), V((x1, p[0]+.003, p[1]+.004)), V((x1, q_[0]+.004, q_[1]+.003)), V((x0, q_[0]+.004, q_[1]+.003))), fo, (0, .7, .7)) for p, q_ in zip(L[a:c_], L[a+1:c_+1])]
    for i in range(5): t0, t1 = 2*math.pi*(i+R.uniform(.05, .15))/5, 2*math.pi*(i+R.uniform(.6, .8))/5; o_ = lambda t, r_: V((math.cos(t)*r_, .655+math.sin(t)*r_, zp+.062)); m.face((o_(t0, .064), o_((t0+t1)/2, .080), o_(t1, .066), o_((t0+t1)/2, .056)), fo, UP)
    b.append(spare(m.obj()))
    # ---- the three blades: low, so the crystal hangs alone above them
    K = 10; f = lambda t: V((.60+.12*math.sin(math.pi*min(1, t*1.15)*.92)-.40*max(0, t-.45)**1.5, 0, zp+.02+.98*t)); wd = lambda t: (.105-.045*t)*(1-max(0, t-.72)/.28*.93); th = lambda t: .058-.040*t
    for k in range(3):          # they stand round the back like a crown, so the pool is open from every side the game shows
        m, au = MB(), MB(); S = []
        for i in range(K+1):
            t = i/K; p = f(t); d = (f(min(1, t+.02))-f(max(0, t-.02))).normalized(); nr = V((d.z, 0, -d.x)); w, h = wd(t), th(t); S.append([p+nr*w*u+V((0, h*v, 0)) for u, v in ((1.10, .32), (.80, .78), (.42, 1.0), (-.18, 1.0), (-.72, .8), (-1.0, .0), (-.72, -.8), (-.18, -1.0), (.42, -1.0), (.80, -.78), (1.10, -.32))])
        for i in range(K):
            A, B = S[i], S[i+1]; mid = sum(A, V())/11
            for j in range(11):
                j2 = (j+1) % 11; gd = j in (0, 9); c = "e2a62c" if gd else "royal" if (j in (2, 7) and 1 <= i <= 6) or (j == 10 and 1 <= i <= 5) else "f7f2e8"; (au if gd else m).face((A[j], A[j2], B[j2], B[j]), mul(tone(c, .025, .4, R), 1.08 if j in (4, 5) else 1.0), (A[j]+A[j2])/2-mid)
        o = [m.obj(), au.obj("metal"), hewn(.25, .20, .13, (.655, 0, zp-.07), "f7f2e8", rough=.04, ch=.022, seed=k), place(hewn(.20, .165, .05, (0, 0, 0), "gold", rough=.02, ch=.014, seed=k, kind="metal"), (.645, 0, zp+.055))]
        b.append(place(join(o, "blade"), rot=(0, 0, (198, 270, 342)[k])))
    rooted(b, ((66, .84, "t"), (72, .85, .040), (58, .83, .026), (112, .84, "t"), (4, .82, "t"), (12, .84, .034), (176, .83, "t"), (184, .85, .030), (236, .85, "t"), (303, .84, "t")), 5)
    body = strip_down(join(b, "Well"), -.8)
    # ---- the hovering crystal, deep to bright blue with one pale face, and its two splinters
    zc = 1.56; m = {"vc": MB(), "glow_mana": MB()}; hi = ("49a4ff", "2a78ee", "dff4ff", "3a92fa", "55b0ff", "2166e0"); lo = ("2264dc", "3a8ff4", "1d58ce", "1748b0", "2a74e6", "1c50c4"); N = 6; ph = .3; s = 1.22
    A = [V((math.cos(2*math.pi*(i+ph)/N)*.155, math.sin(2*math.pi*(i+ph)/N)*.155, .045+.03*(-1)**i))*s for i in range(N)]; B = [V((p.x*.62, p.y*.62, -.13*s)) for p in A]; tp, bt = V((0, 0, .34*s)), V((0, 0, -.33*s))
    for i in range(N): j = (i+1) % N; o = A[i]+A[j]; o.z = 0; m["glow_mana" if i in (0, 4) else "vc"].face((A[i], A[j], tp), [mul(hi[i], .85), mul(hi[i], .85), mix(hi[i], "8fd8ff", .45)], o); m["glow_mana" if i in (1,) else "vc"].face((A[i], A[j], B[j], B[i]), [mul(lo[i], 1.15)]*2+[mul(lo[i], .85)]*2, o); m["vc"].face((B[i], B[j], bt), [lo[(i+2) % 6], lo[(i+2) % 6], "0f3690"], o)
    parts = [spare(x.obj(k)) for k, x in m.items()]+[gem(.034, .13, (math.cos(a)*.31, math.sin(a)*.31, z), 5, "glow_mana") for a, z in ((.4, .06), (3.6, -.08))]
    F = place(join(parts, "Float"), (0, 0, zc)); pivot(F, (0, 0, zc)); parent(F, body); n = 36; even(lambda: clip("idle", T, {F: {"rot": [(T*i/n, (0, 0, 360*i/n)) for i in range(n+1)], "loc": [(T*i/n, (0, 0, .05*math.sin(4*math.pi*i/n))) for i in range(n+1)]}}, True)); done("mana_well", yaw=200, pitch=26)
# ================================================================ SCAFFOLD: poles, boards and ropes round a rising stump of marble
@asset
def scaffold():
    R = random.Random(4); b = []; P0, P1, H = .515, .47, 1.55; at = lambda sx, sy, z: V((sx*(P0+(P1-P0)*z/H), sy*(P0+(P1-P0)*z/H), z)); G = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    # ---- the work itself: two courses of fresh blocks, the third just begun
    b.append(round_wall(.37, .355, 0, .46, 2, 7, 3, .02, c="f7f2e8", low="marble_shade", lo=True)); m = lathe([(.33, .44), (.33, .455)], color="b9b2a8", sides=14, bevel=0); b.append(m)
    for i, a in enumerate((205, 255, 305, 20)): b.append(at_ang(hewn(.25, .13, .17, (0, -.05, 0), "f7f2e8", (0, 0, R.uniform(-3, 3)), .05, .97, .02, i), .31, a, .455))
    for (sx, sy), k in zip(G, range(4)):
        c = ("9d6c3d", "aa7846", "93632f", "a37241")[k]; b += [beam(at(sx, sy, 0), at(sx, sy, H+(.13 if k % 2 else .03)), .078, None, c, (sx, sy, 0), 2, True, k), hewn(.155, .155, .07, (sx*P0, sy*P0, -.005), "a5a2a6", (0, 0, 20*k), .12, .85, .018, k)]
        for z in (.70, 1.34): b.append(lash(at(sx, sy, z), at(sx, sy, 1)-at(sx, sy, 0), .046, 3, .022, 8))
    for z in (.72, 1.36):
        for i in range(4):
            A, B = G[i], G[(i+1) % 4]; p, q = at(*A, z-.045), at(*B, z-.045); d = (q-p).normalized(); n = V((d.y, -d.x, 0)); n = n if n.dot(p+q) > 0 else -n; b.append(beam(p-d*.10+n*.055, q+d*.10+n*.055, .06, .055, OAKD, cuts=1, rings=True, seed=i+int(z*9)))
            for j in range(3 if z < 1 else 2): l = (q-p).length+(.12 if i % 2 == 0 else -.24)+R.uniform(-.03, .03); o = place(plank(l, .098, .03, R.choice(("c99c63", "bb8c54", "d6ac74")), 1, 2, i*5+j+int(z*30)), (0, 0, 0), (0, 0, math.degrees(math.atan2(d.y, d.x))+R.uniform(-1.2, 1.2))); b.append(place(o, (p+q)/2-n*(-.01+j*.105)+UP*(.028+(.003 if i % 2 else 0))))
    for i in range(4):          # crossed braces, one to a side
        A, B = G[i], G[(i+1) % 4]; p, q = at(*A, .10), at(*B, .62); n = V((p.x+q.x, p.y+q.y, 0)).normalized()*.05; b.append(beam(p+n, q+n, .045, .038, "80573a", cuts=1, rings=False, seed=i)); p, q = at(*B, .80), at(*A, 1.27); b.append(beam(p+n, q+n, .042, .036, "80573a", cuts=0, rings=False, seed=i+4))
    # ---- ladder on the camera's side
    lx = .22; [b.append(beam((lx+s*.085, -.755, .0), (lx+s*.075, -.535, .98), .036, .032, "c99c63", (0, -1, 0), 1, False, 5+s)) for s in (1, -1)]
    for k in range(6): t = (k+.6)/6.2; b.append(beam((lx-.095, -.755+.22*t, .98*t), (lx+.095, -.755+.22*t, .98*t), .028, .024, OAKD, cuts=0, rings=False, seed=k))
    # ---- the hoist: a cut stone on its way up
    q = V((-.46, -.48, 1.36)); b += [beam(q, q+UP*.52, .07, None, OAK, (1, 1, 0), 1, True, 9), beam((-.60, -.56, 1.80), (.0, -.22, 1.86), .062, None, "aa7846", cuts=1, seed=8), beam(q+UP*.18, (-.24, -.36, 1.80), .042, None, OAKD, cuts=0, rings=False, seed=3), lash(q+UP*.44, UP, .046, 3, .022, 8)]
    m = MB(); K = 7; fp = lambda k, u: q+V((.02+.42*k/K, .035*math.sin(k*1.25), .62+.075*u*(1-.72*k/K)+.012*math.sin(k*1.1)))          # a small royal flag, caught by the wind
    for k in range(K):
        for s_ in (1, -1): c = mul("royal", (.90, 1.0, 1.14)[k % 3]); o = V((0, .003*s_, 0)); [m.face((fp(k, u0)+o, fp(k+1, u0)+o, fp(k+1, u1)+o, fp(k, u1)+o), cc, (0, s_, 0)) for u0, u1, cc in ((-1, -.70, "gold"), (-.70, .70, c), (.70, 1, "gold"))]
    b += [spare(m.obj()), beam(q+UP*.50, q+UP*.72, .034, None, OAKD, cuts=0, rings=False, seed=2), place(lathe([(.030, 0), (.022, .035), (0, .060)], color="gold", sides=6, bevel=0, kind="metal"), q+UP*.72)]
    e = V((-.06, -.255, 1.80)); b += [place(lathe([(.018, -.018), (.055, -.014), (.042, 0), (.055, .014), (.018, .018)], color="5b606d", sides=9, kind="metal", bevel=0), e, (90, 0, 30)), tube([e+V((.045, .02, 0)), e+V((.045, .02, -.60))], .011, "d9bd84", 5), tube([e+V((-.045, -.02, 0)), q+V((.02, .02, .06))], .010, "d9bd84", 5)]
    s = e+V((.045, .02, -.60)); b += [place(hewn(.21, .16, .15, (0, 0, 0), "fbf7ee", (0, 0, 24), .05, 1, .02, 5), s-UP*.20), place(cbox((.030, .175, .162), color="cfae72", ch=.006), s-UP*.206, (0, 0, 24)), place(cbox((.222, .030, .162), color="cfae72", ch=.006), s-UP*.206, (0, 0, 24)), tube([s, s-UP*.045], [.012, .03], "cfae72", 6)]
    for i, (x, y, w) in enumerate(((-.62, -.44, "t"), (-.42, -.62, "t"), (-.39, -.55, .034), (.63, -.42, "t"), (.43, -.62, .040), (.38, -.60, .024), (.10, -.44, "t"), (-.63, .42, "t"), (.62, .44, "t"))): b.append(tuft((x, y, 0), .11+.01*(i % 3), 6, .03, "grass", i) if w == "t" else pebble((x, y, 0), w, None, i))
    b.append(moss_line(Skin(b[:1]), V((-.13, -.36, .07)), V((.13, -.36, .055)), .040, 3, V((0, -1, 0)))); strip_down(join(b, "Scaffold"), -.85); done("scaffold", extra=[("_game", 0, 50, None, 0)])
# ================================================================ PORTAL: a horned gate of cracked basalt, fire in every seam
def ember(sk, at, d, l, w=.024, seed=0, forks=2):
    """A crack with fire in it: a dark lip and a glowing core."""
    R = random.Random(seed); p, n = at; d = V(d).normalized(); s = n.cross(d); k = max(3, round(l/.06)); g = MB(); L = []; x = 0
    for i in range(k+1): L.append((p+d*(l*i/k)+s*x, w*(1-.75*i/k) if i < k else .002)); x += R.choice((-1, 1))*R.uniform(.4, 1)*l/k*.55
    for (a, wa), (b, wb) in zip(L, L[1:]): g.face([sk.lay(a-s*wa/2, n, .006), sk.lay(a+s*wa/2, n, .006), sk.lay(b+s*wb/2, n, .006), sk.lay(b-s*wb/2, n, .006)], "red", n)
    for i in range(forks): a, wa = L[1+(i*2) % (k-1)]; e = a+(d*.5+s*(1 if i % 2 else -1)).normalized()*l*R.uniform(.22, .34); g.face([sk.lay(a-d*wa*.45, n, .006), sk.lay(a+d*wa*.45, n, .006), sk.lay(e, n, .006)], "red", n)
    return g.obj("glow_ember")
@asset
def portal():
    R = random.Random(9); b = []; cz, ri, ro = 1.06, .60, .87; T = 4; W = 3.1416
    # ---- scorched ground: slabs of black crust, broken in rings round the gate, embers in the gaps close to it
    m = MB(); N = 26; rg = [V((math.cos(2*W*i/N), math.sin(2*W*i/N), 0))*R.uniform(.80, .93)*hex_r(2*W*i/N, 1) for i in range(N)]; m.face([p*.86+UP*.040 for p in rg], "1b171c", UP); [m.face((rg[i]*.86+UP*.040, rg[(i+1) % N]*.86+UP*.040, rg[(i+1) % N]+UP*.004, rg[i]+UP*.004), ["1b171c", "1b171c", "4a3a2a", "4a3a2a"], UP) for i in range(N)]; b.append(spare(m.obj()))
    g = MB(); g.face([V((math.cos(2*W*i/14)*.60, math.sin(2*W*i/14)*.56, .046)) for i in range(14)], "red", UP); b.append(g.obj("glow_ember")); m = MB(); F = lambda x, y, d: V((x, y, .038+d))
    for r0, r1, n, dp in ((.0, .30, 5, .055), (.315, .56, 10, .048), (.58, .79, 13, .030)):
        A = [2*W*(i+R.uniform(-.2, .2))/n+r0 for i in range(n)]; A.append(A[0]+2*W); J = [R.uniform(-.035, .035) for _ in range(n)]; J.append(J[0]); K = [R.uniform(-.04, .04) for _ in range(n)]; K.append(K[0])
        for i in range(n):
            if r0 > .5 and R.random() < .16: continue
            a, c = A[i]+.018/(r0+.12), A[i+1]-.018/(r0+.12); q = lambda t, r: (math.cos(t)*r*(hex_r(t, 1.06) if r > .5 else 1), math.sin(t)*r*(hex_r(t, 1.06) if r > .5 else 1)); md = (a+c)/2; poly = [q(a, r1+K[i]), q(a, r0+.012+J[i])] if r0 else [(math.cos(md)*.02, math.sin(md)*.02)]
            poly = (poly[::-1] if r0 else poly)+([] if r0 else [q(a, r1+K[i])])+[q(md, r1+R.uniform(-.02, .04)), q(c, r1+K[i+1])]+([q(c, r0+.012+J[i+1])] if r0 else []); stone(m, F, poly, dp, tone("3d3843", .12, .8, R), .016, R, True, .25, -.01)
    b.append(m.obj())
    # ---- the fire inside the stones: seen only through the seams
    g = MB(); k = 14; q = [(math.cos(W*i/k), math.sin(W*i/k)) for i in range(k+1)]; path = lambda r: [V((r, 0, .02))]+[V((x*r, 0, cz+z*r)) for x, z in q]+[V((-r, 0, .02))]; A, B = path(ri+.045), path(ro-.095)
    for i in range(len(A)-1):
        for y in (.150, -.150): o = V((0, y, 0)); g.face((A[i]+o, A[i+1]+o, B[i+1]+o, B[i]+o), "red", o)
        g.face((B[i]+V((0, .15, 0)), B[i+1]+V((0, .15, 0)), B[i+1]-V((0, .15, 0)), B[i]-V((0, .15, 0))), "red", (A[i]+A[i+1])/2-V((0, 0, .7)))
    b.append(g.obj("glow_ember")); st = []
    # ---- nine wedge stones and a horned keystone over two piles of blocks
    def wedge(a0, a1, r0, r1, dep, sd, edge=.26):
        Q = random.Random(sd); P = []
        for a in (a0, (a0+a1)/2, a1):
            for r in (r0, r1):
                for s in (1, -1): t = rad(a+Q.uniform(-.8, .8)); k = r*(1+Q.uniform(-.025, .05) if r == r1 else 1); P.append((k*math.cos(t), s*dep/2*Q.uniform(.86, 1.08), cz+k*math.sin(t)))
        return rock(P, tone(BASALT, .16, .9, Q), .022, sd, edge, .9, own=True)
    cu = [0, 17, 37, 56, 77, 103, 124, 143, 163, 180]
    for i in range(9): st.append(wedge(cu[i]+1.4, cu[i+1]-1.4, ri-(.05 if i == 4 else 0), ro+(.12 if i == 4 else R.uniform(-.02, .04)), .50 if i == 4 else (.44 if i % 2 else .39), i))
    for s in (1, -1):
        for z, h, w, d in ((0, .27, .245, .345), (.295, .235, .245, .37), (.555, .235, .265, .40), (.815, .225, .285, .44)):
            P = [(s*(ri-.02+(w+R.uniform(-.02, .02))*u), v*d/2*R.uniform(.92, 1.06), z+h*t+R.uniform(-.008, .008)) for u in (0, 1) for v in (1, -1) for t in (0, 1)]; st.append(rock(P, tone(BASALT, .16, .9, R), .024, int(z*50)+s, .26, .85, 0, 1, own=True))
    sk = Skin(st); b += st
    for i, (x, y, z, d, l) in enumerate(((.74, 1, .50, (.1, 0, -1), .34), (-.76, 1, .78, (0, 0, -1), .40), (.60, 1, 1.52, (.5, 0, -1), .26), (-.50, 1, 1.66, (-1, 0, -.6), .26), (.76, -1, .7, (0, 0, -1), .4), (-.74, -1, .4, (0, 0, -1), .3), (-.55, -1, 1.55, (-.6, 0, -1), .26))): b.append(snug(sk, ember(sk, (V((x, y*.24, z)), V((0, y, 0))), d, l, .030, i), .03))
    # ---- the keystone looks at you: two slanted eyes, front and back, a heavy brow, a horn on each side
    zk = cz+ro-.075
    for y in (1, -1):
        g = MB()
        for s in (1, -1): g.face([V((s*x, y*.262, zk+z)) for x, z in ((.022, -.060), (.105, .004), (.118, .058), (.028, .004))], "red", (0, y, 0))
        b.append(g.obj("glow_fire")); b.append(rock([V((x, y*d, zk+z)) for x, z in ((-.15, .115), (.15, .115), (.14, .066), (-.14, .066), (0, .018)) for d in (.22, .30)], mul(BASALT, 1.15), .012, 5+y, .3, .95, own=True)); b.append(rock([V((x, y*d, zk+z)) for x, z, d in ((-.05, -.055, .2), (.05, -.055, .2), (0, .015, .22), (0, -.01, .30), (-.03, -.15, .2), (.03, -.15, .2), (0, -.17, .27))], mul(BASALT, 1.1), .010, 8+y, .3, .95, own=True))
    ht = lambda p, n: mix("2c2831", "8b8494", max(0, n.z)*.7+.15)
    for s in (1, -1):
        b.append(tube([(s*.10, 0, cz+ro+.02), (s*.24, 0, cz+ro+.13), (s*.42, 0, cz+ro+.20), (s*.58, .0, cz+ro+.33), (s*.62, .0, cz+ro+.52)], [.115, .105, .078, .045, .0], ht, 7)); [b.append(aim(lathe([(r_+.018, -.018), (r_+.022, .0), (r_+.012, .02)], color="8a5a3a", sides=7, bevel=0, kind="metal"), p, d)) for p, d, r_ in ((V((s*.20, 0, cz+ro+.105)), (s*1, 0, .75), .105), (V((s*.37, 0, cz+ro+.185)), (s*1, 0, .45), .082))]
    for a, l, r in ((46, .20, .070), (26, .24, .075), (7, .20, .065), (134, .22, .070), (154, .24, .075), (173, .19, .065)): t = rad(a); p = V((math.cos(t)*(ro-.02), 0, cz+math.sin(t)*(ro-.02))); d = V((math.cos(t), 0, math.sin(t)*.9+.25)); b.append(aim(lathe([(r, 0), (r*.62, l*.5), (0, l)], color=ht, sides=5, bevel=0), p, d))
    # ---- the mouth: red heat rising from the floor into the dark
    m = MB(); O = path(ri-.005); C = V((0, 0, .85))
    for y in (1, -1):
        h = lambda p: mix("c8331a", "240c18", min(1, max(0, p.z-.02)/1.15)**.8); fr = (1, .72, .42, 0)
        for f0, f1 in zip(fr, fr[1:]):
            for i in range(len(O)): p, q_ = O[i], O[(i+1) % len(O)]; Y = V((0, y*.02, 0)); Q = [C+(p-C)*f0, C+(q_-C)*f0, C+(q_-C)*f1, C+(p-C)*f1]; m.face([v+Y for v in Q], [mix(h(v), "4a1018", .35*(1-f)) for v, f in zip(Q, (f0, f0, f1, f1))], (0, y, 0))
    b.append(spare(m.obj())); body = strip_down(join(b, "Gate"), -.85)
    # ---- the swirl: three great arms of fire and three thin ones, turning by a third per loop so it never jumps
    g, e = MB(), MB(); sg = 11
    for y in (1, -1):
        for k in range(6):
            big = k % 2 == 0; prev = None
            for i in range(sg+1):
                t = i/sg; r = .045+(.50 if big else .43)*t; a = 2*W*k/6+(2.5 if big else 2.2)*(1-t)**1.25; w = (.115 if big else .055)*max(0, math.sin(W*min(1, .10+.90*t)))**.9*(1-.25*t)+.003; c = V((r*math.cos(a), y*(.036+.035*(1-t)), r*math.sin(a))); nr = V((math.cos(a+.5), 0, math.sin(a+.5))); p = (c-nr*w*.55, c+nr*w*.55)
                if prev: (g if big else e).face((prev[0], prev[1], p[1], p[0]), "red", (0, y, 0))
                prev = p
        [g.face((V((0, y*.09, 0)), V((.085*math.cos(W*i/5), y*.074, .085*math.sin(W*i/5))), V((.085*math.cos(W*(i+1)/5), y*.074, .085*math.sin(W*(i+1)/5)))), "red", (0, y, 0)) for i in range(10)]
    S = place(join([g.obj("glow_fire"), e.obj("glow_ember")], "Swirl"), (0, 0, .92)); pivot(S, (0, 0, .92)); parent(S, body)
    sh = join([lump(r, p, 90+i, BASALT, (.75, .7, 1.45), 9, None, .26, True) for i, (p, r) in enumerate((((-.93, .02, 1.84), .075), ((.98, -.03, 1.70), .09), ((.20, .03, 2.38), .055), ((-.16, -.04, 2.52), .042), ((-1.02, 0, 1.46), .05), ((1.05, .02, 2.06), .045)))], "Shards"); pivot(sh, (0, 0, 2.0)); parent(sh, body); K = 24
    even(lambda: clip("idle", T, {S: {"rot": [(t, (0, -30*t, 0)) for t in range(T+1)]}, sh: {"loc": [(T*i/K, (0, 0, .05*math.sin(2*W*i/K))) for i in range(K+1)]}}, True)); done("portal", ao=.42)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(WORKS))
    for n in only: reset(); WORKS[n](); print("OK", n)
