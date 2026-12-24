"""The castle, the heart of the valley: a walled hexagon with six round towers, a gatehouse on +Y and ONE proud keep under a great two-tiered roof.
castle() in towers.py calls build(). The default game camera looks from model angle 30 (shot yaw 120), so the front is the curtain wall between corners 0 and 60 and the keep face above it; the gate (angle 90) shows on its right."""
from craft import *
import craft
RW = 1.97; AP = math.cos(math.pi/6); WHITE = "f9eedb"; M = dict(c=WHITE, low="cfc6b4"); PAVE = "dccaa6"; ROOF = ("2e64ce", "2757bb", "3872dc", "2a4db0")
GT, GM, GL, LEAD = "ffcb4a", "ffc040", "f0a234", "77511f"       # gold from above, gold, gold from below (leaning to orange: the blue shade pulls it to olive), dark gold for tracery
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
side = lambda k, t: hx(1, 60*k).lerp(hx(1, 60*k+60), t)          # a point on side k of a hexagon with corner radius 1
def joints(n, R, j=.12): return [0]+[(i+R.uniform(-j, j))/n for i in range(1, n)]+[1]
def joint(c): return mul(mix(c, "8f8794", .42), .60)          # deeper joints than craft's: the low evening sun washes shallow ones out
def stone_color(c, R, k=1.0, low=None):
    """craft's next stone, with bolder neighbours: greyer, honey-coloured and cool blue ones stand among the pale, so the wall stays alive in golden light."""
    r = R.random(); c = tone(c, .055, 1.0, R); c = mix(c, "a9a2a0", .34) if r < .13 else mix(c, "dcb980", .30) if r < .27 else mix(c, "aab9d8", .34) if r < .40 else c
    return mix(low, c, min(1, k)) if low else c
def tri(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
# ================================================================ stone helpers
def paving(quads, depth=.022, c=PAVE, R=RND, chip=.35):
    """Worn slabs, one on each quad (counter-clockwise seen from above). ~14 triangles each."""
    mb = MB()
    for q in quads: block(mb, *q, depth, stone_color(c, R), chip, .016, .007, R, True)
    return mb.obj(name="paving")
def hex_paving(r0, r1, z, rows, n, R, c=PAVE, skip=()):
    Q = []
    for j in range(rows):
        a, b = r0+(r1-r0)*j/rows, r0+(r1-r0)*(j+1)/rows
        for k in range(6):
            if k in skip: continue
            for t0, t1 in (lambda J: zip(J, J[1:]))(joints(n+j, R)): Q.append((side(k, t0)*b+UP*z, side(k, t1)*b+UP*z, side(k, t1)*a+UP*z, side(k, t0)*a+UP*z))
    return paving(Q, c=c, R=R)
def cornice(r, z, h, out, n, R, c=WHITE):
    """One course of standing-out stones round a hexagon, mitred at its corners. ~8 triangles each."""
    mb = MB(); ro = r+out; w = min(.016, h*.3)
    for k in range(6):
        m = side(k, .5)
        for t0, t1 in (lambda J: zip(J, J[1:]))(joints(n, R)):
            g = .005/ro; cc = stone_color(c, R); a, b = side(k, t0+(g if t0 else 0)), side(k, t1-(g if t1 < 1 else 0)); e = R.uniform(-.005, .005); o = ro+e; P = lambda s, q, zz: s*q+UP*zz
            mb.face((P(a, o, z), P(b, o, z), P(b, o, z+h-w), P(a, o, z+h-w)), [mul(cc, .8), mul(cc, .8), cc, cc], m); mb.face((P(a, o, z+h-w), P(b, o, z+h-w), P(b, o-w, z+h), P(a, o-w, z+h)), mix(mul(cc, 1.05), "snow", .5), m+UP)
            mb.face((P(a, o-w, z+h), P(b, o-w, z+h), P(b, r-.03, z+h), P(a, r-.03, z+h)), [mul(cc, 1.03), mul(cc, 1.03), mul(cc, .92), mul(cc, .92)], UP); mb.face((P(a, r-.02, z), P(b, r-.02, z), P(b, o, z), P(a, o, z)), mul(cc, .55), -UP)
    core = lathe([(r+out-.02, z+.004), (r+out-.02, z+h-.012)], color=joint(c), sides=6, bevel=0); return join([core, mb.obj()], "cornice")
def teeth(L, w=.07, h=.11, d=.07, c="efe8da", R=RND):
    """Small carved brackets under a parapet: L = [(point at the top on the wall, outward)]. 8 triangles each."""
    mb = MB()
    for p, n in L:
        cc = stone_color(c, R); s = n.cross(UP)*(w/2)*R.uniform(.9, 1.1); a, b, e = p+n*d, p+n*d-UP*h*.42, p-UP*h
        mb.face((a-s, a+s, b+s, b-s), mul(cc, 1.02), n); mb.face((b-s, b+s, e+s, e-s), [mul(cc, .9), mul(cc, .9), mul(cc, .62), mul(cc, .62)], n-UP*.5)
        for q in (1, -1): mb.face((p+s*q, a+s*q, b+s*q, e+s*q), mul(cc, .72), s*q)
    return mb.obj(name="teeth")
def tooth(w=.165, d=.11, h=.165, R=RND):
    """A battlement tooth: hewn block with a worn, overhanging cap stone. Faces +Y, base at the origin. ~40 triangles."""
    cc = stone_color(WHITE, R); mb = MB(); q = lambda x, y, z: [V((a*x/2+R.uniform(-.004, .004), b*y/2+R.uniform(-.004, .004), z+R.uniform(-.004, .004))) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; e = .015; cap = mix(cc, "snow", .35)
    L = [q(w, d, 0), q(w, d, h), q(w+2*e, d+2*e, h-.002), q(w+2*e, d+2*e, h+.030), q(w-.008, d-.012, h+.056)]
    for a, b, c in ((L[0], L[1], mul(cc, .97)), (L[2], L[3], cap), (L[3], L[4], mix(cap, "snow", .6))):
        for i in range(4): j = (i+1) % 4; n = a[i]+a[j]; mb.face((a[i], a[j], b[j], b[i]), [mul(c, .88), mul(c, .88), c, c], V((n.x/w, n.y/d, .1)) if i % 2 == 0 and 0 else (V((0, n.y, .01)) if i % 2 == 0 else V((n.x, 0, .01))))
    mb.face(L[2], mul(cc, .6), -UP); mb.face(L[4], mul(cap, 1.02), UP); return mb.obj(name="tooth")
def pile(sizes, c="f3ede1", seed=0, gold=True):
    """A stepped buttress of hewn blocks standing on z=0, back at y=0, with a marble pinnacle and a gold tip."""
    z = 0; S = []
    for i, (w, d, h) in enumerate(sizes): S.append(hewn(w, d, h, (0, d/2-.02, z-.004), c, ch=.016, rough=.045, taper=.95, seed=seed+i)); z += h-.006
    w, d, h = sizes[-1]; y = d/2-.02; S += [hewn(w+.045, d+.045, .05, (0, y, z), WHITE, ch=.014, rough=.03, seed=seed+8), place(cone(w*.62, .27, sides=4, bevel=0, spin=.5, color=lambda p, n: mul(WHITE, 1.0 if n.x+n.y > 0 else .86)), (0, y, z+.045))]
    if gold: S.append(held(place(ball(.026, color="gold", detail=1, kind="metal"), (0, y, z+.325))))
    return join(S, "pile")
def arm(l=.17):
    """A forged bracket for a lantern: a bar with a curl under it. Faces +Y, back at y=0, the hook hangs at (0, l, -.01)."""
    pts = lambda L, r: tube([(0, y, z) for y, z in L], r, lambda p, n: mul("gold_dark", 1.25 if n.z > .3 else .9), 5, "metal")
    return join([pts([(0, 0), (l+.02, .01), (l+.045, .035), (l+.03, .055)], [.013, .012, .010, .006]), pts([(0, -.13), (l*.35, -.115), (l*.72, -.05), (l*.86, .0)], [.012, .010, .010, .009]), cbox((.045, .014, .15), (0, .004, -.135), "gold_dark", ch=.004, kind="metal")], "arm")
# ================================================================ gold that stays gold
def held(o):
    """Marks true metal (finials, lanterns): gild() leaves it alone."""
    a = o.data.attributes.new("held", "INT", "FACE"); a.data.foreach_set("value", [1]*len(o.data.polygons)); return o
def band(R, z, h=.06, sides=16, out=.03, spin=0.0, seed=0):
    """A broad gold band round something of radius R: a lip, then a face that leans back and catches the light of the sky. ~6 triangles a side."""
    Q = rng(seed); mb = MB(); P = lambda i, r, zz: V((math.cos(2*math.pi*(i+spin)/sides)*r, math.sin(2*math.pi*(i+spin)/sides)*r, zz)); r0 = R+out; r1 = R+out*.15; m = z+h*.42
    for i in range(sides):
        j = (i+1) % sides; o = P(i, 1, 0)+P(j, 1, 0); v = Q.uniform(.94, 1.04); mb.face((P(i, r0, z), P(j, r0, z), P(j, r0, m), P(i, r0, m)), [mul(GL, v), mul(GL, v), mul(GM, v), mul(GM, v)], o); mb.face((P(i, r0, m), P(j, r0, m), P(j, r1, z+h), P(i, r1, z+h)), mul(GT, v), o+UP); mb.face((P(i, r0, z), P(j, r0, z), P(j, R-.02, z), P(i, R-.02, z)), mul(GL, .8), -UP)
    return spare(mb.obj(name="band"))
def rib(pts, w=.05, R=RND):
    """One long gold ridge from the eave to the top, narrowing, with a curled stop. ~75 triangles."""
    pts = [V(p) for p in pts]; mb = MB(); n = len(pts); L = []
    for i, p in enumerate(pts): d = (pts[min(i+1, n-1)]-pts[max(i-1, 0)]).normalized(); s = d.cross(UP).normalized(); u = s.cross(d); W = w*(1-.45*i/(n-1)); L.append((p-s*W-u*.02, p-s*W*.45+u*W*.62, p+s*W*.45+u*W*.62, p+s*W-u*.02, s, u))
    for a, b in zip(L, L[1:]):
        v = R.uniform(.93, 1.05)
        for j, (c, nn) in enumerate(((mix(GL, GM, .35), -a[4]), (GT, a[5]), (mix(GL, GM, .6), a[4]))): mb.face((a[j], a[j+1], b[j+1], b[j]), mul(c, v), nn+a[5]*.3)
    p = pts[0]; d = (pts[1]-p).normalized(); return join([mb.obj(name="rib"), tube([p+d*w*.6, p-d*w*.5, p-d*w*1.1+UP*w*.6, p-d*w*.7+UP*w*1.15], [w*.7, w*.66, w*.46, w*.2], lambda q, m: col(GT if m.z > .2 else GL), 5)], "rib")
def roof(R, z, h, sides, rows, w, curve=1.35, top=0.0, seed=None, bh=.075, rw=.05, **k):
    """tiled_roof with a broad gold band under the eave and long gold ridges."""
    Q = rng(seed); rad = lambda t: top+(R-top)*max(0, 1-t)**curve; out = [tiled_roof(R, z, h, sides, rows, w, curve, top=top, seed=seed, colors=ROOF, ridges=False, band=False, **k), band(R*.962, z-bh-.004, bh, sides or 18, .036, seed=seed)]
    for i in range(sides): a = 2*math.pi*i/sides; out.append(rib([V((math.cos(a)*(rad(t)+.022), math.sin(a)*(rad(t)+.022), z+h*t+.004)) for t in (0, .09, .2, .33, .5, .72, .98)], rw, Q))
    return join(out, "roof")
def gild(o):
    """Broad gold turns into plain light gold paint: real metal mirrors the dark ground in the shade and goes olive from the play distance."""
    me = o.data; la = me.color_attributes["Col"].data; g0 = col("gold")[0]; h = me.attributes.get("held"); h = [d.value for d in h.data] if h else [0]*len(me.polygons); vc = next(i for i, m in enumerate(me.materials) if m.name == "vc"); M_ = {i for i, m in enumerate(me.materials) if m.name.startswith("metal")}
    if "spare" not in me.attributes: me.attributes.new("spare", "INT", "FACE")
    sp = me.attributes["spare"].data; a, b, c_ = col(GL), col(GM), col(GT)
    for p in me.polygons:
        if p.material_index not in M_ or h[p.index]: continue
        k = la[p.loop_indices[0]].color
        if not (k[0] > 2.2*k[2] and k[0] > .06): continue
        p.material_index = vc; sp[p.index].value = 1
        for l in p.loop_indices: v = max(0, min(1, (la[l].color[0]/g0-.45)/.5)); q = c_ if p.normal.z > .35 else a if p.normal.z < -.2 else tuple(x+(y-x)*v for x, y in zip(a, b)); la[l].color = (*q, 1)
    if "held" in me.attributes: me.attributes.remove(me.attributes["held"])
    return o
# ================================================================ windows and dormers
def bars(mt, P, w, y, c=LEAD):
    for a, b in zip(P, P[1:]): a, b = V((a[0], y, a[1])), V((b[0], y, b[1])); s = (b-a).cross(V((0, 1, 0))).normalized()*w/2; mt.face((a-s, b-s, b+s, a+s), c, (0, 1, 0))
def lit(w=.13, h=.21, t=.022, up=True, out=.014, deep=.05, n=2):
    """A clean lit window sunk in the wall: a warm pane in a light gold frame that lies nearly flush, its sides closed back into the stone; one thin upright, no lattice. Faces +Y, pane from z=0. ~40 triangles."""
    g, m = MB(), MB(); P = arch(w, h, n); Q = [(x, z if z > 0 else -t*.8) for x, z in arch(w+2*t, h+t*1.7, n)]; N = len(P); g.face([V((x, .005, z)) for x, z in P], "gold", (0, 1, 0))
    for i in range(N):
        j = (i+1) % N; a, b, e, f = V((P[i][0], .006, P[i][1])), V((P[j][0], .006, P[j][1])), V((Q[j][0], out, Q[j][1])), V((Q[i][0], out, Q[i][1])); hi = a.z+b.z > h*1.2; d = V((0, deep, 0)); o = (e+f)/2-V((0, 0, h/2)); o.y = 0
        m.face((a, b, e, f), GT if hi else GL if a.z+b.z < .001 else GM, (0, 1, 0)); m.face((f, e, e-d, f-d), GT if hi else GL if a.z+b.z < .001 else mix(GM, GL, .4), o)
    if up: bars(m, [(0, 0), (0, h-w*.12)], w*.075, .008)
    return join([g.obj("glow_window"), spare(m.obj())], "lit")
def carve(o, p, n, P):
    """Cuts a pocket into the blocks of a wall: P = convex outline [(x, z)] round the point p, seen from outside with x to the right-hand side of n x up."""
    X = n.cross(UP); bm = bmesh.new(); bm.from_mesh(o.data); us, zs = [q[0] for q in P], [q[1] for q in P]
    def near():
        F = []
        for f in bm.faces:
            q = [((v.co-p).dot(X), v.co.z-p.z, (v.co-p).dot(n)) for v in f.verts]
            if max(a[2] for a in q) > -.018 and min(a[2] for a in q) < .1 and min(a[0] for a in q) < max(us) and max(a[0] for a in q) > min(us) and min(a[1] for a in q) < max(zs) and max(a[1] for a in q) > min(zs): F.append(f)
        return F
    for (x0, z0), (x1, z1) in zip(P, P[1:]+P[:1]):
        F = near(); G = F+list({e for f in F for e in f.edges})+list({v for f in F for v in f.verts}); no = X*(z1-z0)-UP*(x1-x0); bmesh.ops.bisect_plane(bm, geom=G, dist=1e-5, plane_co=p+X*x0+UP*z0, plane_no=no.normalized())
    def inside(f): c = f.calc_center_median()-p; u, z = c.dot(X), c.z; return all((x1-x0)*(z-z0)-(z1-z0)*(u-x0) > -1e-6 for (x0, z0), (x1, z1) in zip(P, P[1:]+P[:1]))
    bmesh.ops.delete(bm, geom=[f for f in near() if inside(f)], context="FACES"); bm.to_mesh(o.data); bm.free()
def fit(wall, win, p, n, w, h, t=.022):
    """Sets a window made by lit() or tall_window() into its own pocket in a wall, so no stone runs across the pane."""
    s = h-w*.72; carve(wall, p, n, [(-w/2-t*.8, -t*.6), (w/2+t*.8, -t*.6), (w/2+t*.8, s), (w*.27, h-w*.27), (0, h+t), (-w*.27, h-w*.27), (-w/2-t*.8, s)]); return place(win, p, (0, 0, math.degrees(math.atan2(n.y, n.x))-90))
def great_window(w=.34, h=.62, seed=1):
    """The cathedral window of the great hall: two lights and a rose in gold tracery, deep marble stones round it, a sill on brackets. Faces +Y. ~330 triangles."""
    R = rng(seed); g, m, mt = MB(), MB(), MB(); P = arch(w, h, 3); g.face([V((x, .014, z)) for x, z in P], "gold", (0, 1, 0)); surround(m, w, h, .055, .065, WHITE, R, 3)
    q = arch(w-.016, h-.014, 3); y = .024; bars(mt, q+q[:1], .030, y, GM); s = h-w*.75; bars(mt, [(0, 0), (0, s+.02)], .018, y+.002)
    for x in (-1, 1): bars(mt, [(x*w/2, s*.86), (x*w*.40, s*1.02), (x*w/4, s*1.16), (x*w*.10, s*1.02), (0, s*.86)], .014, y+.001); bars(mt, [(x*w/2, s*.42), (0, s*.42)], .010, y)
    r = w*.185; C = [(r*math.cos(2*math.pi*i/8), s+w*.30+r*math.sin(2*math.pi*i/8)) for i in range(9)]; bars(mt, C, .015, y+.003)
    for i in range(4): a = math.pi*i/4; bars(mt, [(r*math.cos(a), s+w*.30+r*math.sin(a)), (-r*math.cos(a), s+w*.30-r*math.sin(a))], .007, y)
    stone(m, lambda x, y, q: V((x-w/2-.09, y-.03, -.055+q)), [(0, 0), (w+.18, 0), (w+.18, .12), (0, .12)], .055, mix(stone_color("marble", R), "snow", .25), .012, R, False, .05, 0)
    t = teeth([(V((x, .0, -.05)), V((0, 1, 0))) for x in (-w*.42, w*.42)], .05, .10, .075, R=R); return join([g.obj("glow_window"), m.obj(), spare(mt.obj()), t], "great_window")
def tall_window(w=.15, h=.46, cross=2):
    """A high lit window: the frame of lit(), a middle bar and two small pointed lights at the top. Faces +Y. ~60 triangles."""
    mt = MB(); s = h-w*.75; y = .010; bars(mt, [(0, 0), (0, s+w*.3)], w*.075, y+.001)
    for x in (-1, 1): bars(mt, [(x*w/2, s*.93), (x*w*.25, s+w*.24), (0, s*.93)], w*.06, y)
    for i in range(cross): z = s*.93*(i+1)/(cross+1); bars(mt, [(-w/2, z), (w/2, z)], w*.05, y)
    return join([lit(w, h, .024, False), spare(mt.obj())], "tall_window")
def slope(mb, A, B, C, D, rows, n, Q, th=.014, lip=.016):
    """Roof tiles on the slanting quad A B (eave) C D (top)."""
    nn = (B-A).cross(D-A).normalized(); f = lambda u, t: (A.lerp(B, u).lerp(D.lerp(C, u), t), nn)
    for i in range(rows):
        J = [0]+[(j+(.5 if i % 2 else 1)+Q.uniform(-.1, .1))/n for j in range(n if i % 2 else n-1)]+[1]
        for a, b in zip(J, J[1:]): tile(mb, f, a, b, i/rows-(.1/rows if i else 0), min(1, (i+1.25)/rows), tone(Q.choice(ROOF), .09, .4, Q), Q, th=th, lip=lip)
def dormer(w=.25, h=.20, rh=.20, l=.36, seed=1):
    """A lit gable that sits on a roof: faces +Y with its front at y=0, foot at z=0. ~400 triangles."""
    Q = rng(seed); mb, wl, mt = MB(), MB(), MB(); e = w/2+.045; k = rh/(w/2); z0 = h-.045*k; y1 = .045; T = h+rh
    wl.face([V((-w/2, 0, 0)), V((w/2, 0, 0)), V((w/2, 0, h)), V((0, 0, T)), V((-w/2, 0, h))], [WHITE, WHITE, "marble", "marble_shade", "marble"], (0, 1, 0))
    for s in (1, -1):
        wl.face([V((s*w/2, 0, 0)), V((s*w/2, -l, 0)), V((s*w/2, -l, h)), V((s*w/2, 0, h))], mul("marble", .86), (s, 0, 0))
        A, B, C, D = V((s*e, y1, z0)), V((s*e, -l, z0)), V((0, -l, T+.01)), V((0, y1, T+.01))
        if s > 0: A, B, C, D = B, A, D, C
        slope(mb, A, B, C, D, 3, 3, Q)
        wl.face([V((s*e, y1, z0-.008)), V((s*e, -l, z0-.008)), V((0, -l, T)), V((0, y1, T))], "173067", (-s, 0, -1))
    out = [spare(mb.obj()), wl.obj(), ridge([(0, y1+.01, T+.010), (0, -l, T+.010)], .030, "2f5fc4", 3, Q, kind="vc", end=False)]
    for l in out[2].data.color_attributes["Col"].data: l.color = (*mix(l.color[:3], "2a5be0", .85), 1)      # blue lead like the tiles, not grey
    for s in (1, -1): p, q = V((s*(e+.012), y1+.012, z0-.012)), V((0, y1+.012, T+.022)); out.append(along(cbox((.030, .038, (q-p).length+.01), color="gold", ch=.008, kind="metal"), p, q-p))
    return join(out+[place(lit(.125, .235, .024), (0, .004, .04))], "dormer")
# ================================================================ parts of the castle
def bastion(a, R, r0=.50, r1=.462, z0=-1.45, z1=-.03):
    """The tower goes on down as rough mossy blocks on its outer side: where the land beside the castle lies lower, or the player digs, it still stands on something. ~500 triangles."""
    rad = lambda z: r0+(r1-r0)*(z-z0)/(z1-z0); o = hx(1, a); P = lambda t, z: V((rad(z)*math.cos(2*math.pi*t), rad(z)*math.sin(2*math.pi*t), z)); mb = MB()
    courses(mb, P, z0, z1, 4, 8, True, R, "d9d0bb", low="66733f", bend=rad, depth=.05, bevel=.024, chip=.6, gap=.007, lo=True, skip=lambda p: p.x*o.x+p.y*o.y < -.36*rad(p.z))
    N = 13; Q = [math.radians(a-125+250*i/N)/(2*math.pi) for i in range(N+1)]
    for t0, t1 in zip(Q, Q[1:]): mb.face((P(t0, z0), P(t1, z0), P(t1, z1), P(t0, z1)), mul("8d8a70", .8), P((t0+t1)/2, 0))
    b = mb.obj(name="bastion"); sk = Skin([b]); g = []; la = b.data.color_attributes["Col"].data
    for l in b.data.loops:      # old damp stone, green under the lip and darker with depth: nothing pale may shine up through the thin gaps between hexagons
        v = b.data.vertices[l.vertex_index].co; z = v.z; t = math.atan2(v.y, v.x); f = 1 if z > -.35 else max(0, 1-(-.35-z)/.85); c = mul(la[l.index].color[:3], .16+.42*f)
        la[l.index].color = (*mix(c, mul("5c8a30", .62), max(0, min(1, 1.25-(-.03-z)/(.17+.07*math.sin(5*t+a)+.04*math.sin(11*t))))*.85), 1)
    for e in (R.uniform(-42, -20), R.uniform(22, 44)): q, n = sk.at(a+e, -.14); g.append(moss(sk, (V((q.x, q.y, -.045)), n), R.uniform(.24, .34), .17, R.random(), 3, "7c9a40", "a5c054", "566f33", .016))
    return join([b]+g, "bastion")
def watch_room(r, z0, z1, a0, R, n=5, w=.135, h=.255):
    """A ring of hewn piers with broad lit windows sunk between them. a0 = angle of the first window. ~600 triangles."""
    mb = MB(); al = math.asin((w/2+.030)/r); m = z0+(z1-z0)*.52; out = [lathe([(r-.010, z0), (r-.010, z1)], color=mul(WHITE, .80), sides=20, bevel=0)]
    for k in range(n):
        b0, b1 = math.radians(a0+360*k/n)+al, math.radians(a0+360*(k+1)/n)-al; c = b0+(b1-b0)*R.uniform(.38, .62)
        for za, zb, J in ((z0, m, (b0, b1)), (m, z1, (b0, c, b1))) if k % 2 else ((z0, m, (b0, c, b1)), (m, z1, (b0, b1))):
            for x0, x1 in zip(J, J[1:]):
                l = (x1-x0)*r; F = lambda x, y, q: (lambda t: V((math.cos(t)*(r+q), math.sin(t)*(r+q), za+y)))(x0+(x1-x0)*x/l); stone(mb, F, chipped(l, zb-za, .25, R, .005), .030, stone_color(WHITE, R), .014, R, True, .1, cuts=[l/2] if l > .2 else ())
        out.append(at_ang(lit(w, h), r-.003, a0+360*k/n, z0+.022))
    return join(out+[mb.obj()], "watch_room")
def corner_tower(i, zt, R, lo, rr=.525, rh=.92):
    """A round tower: rough foot, big calm blocks, a gold band, carved brackets, a lit watch room and a tall blue cap. Its windows start one level up, so higher land beside it never cuts into them."""
    b = [ring_stones(.40, -.01, .115, 11, .085, "e9e2d4", 40+i, chip=.6), round_wall(.395, .325, .09, zt-.05, 5, 8 if i < 2 else 7, 50+i, .045, lo=lo, depth=.032, bevel=.018, **M)]; sk = Skin(b[1:])
    b += [bastion(60*i, R), band(.345, zt-.082, .066, 16, .044, seed=i), teeth([(hx(.325, 30*k+12, zt+.085), hx(1, 30*k+12)) for k in range(12)], .062, .12, .10, R=R)]
    b += [ring_stones(.395, zt+.075, .05, 13, .062, seed=i, chip=.3), watch_room(.408, zt+.115, zt+.45, 30, R)]
    for a, z in ((0, .80),) if i < 2 else ((-46, .80), (40, .88)): h = .15 if i < 2 else .19; q, n = sk.at(60*i+a, z+.08); b.append(fit(b[1], lit(.075, h, .018), q-UP*.08, n, .075, h, .018))
    b += [roof(rr, zt+.46, rh, 0, 7, .15 if i < 2 else .165, 1.38, seed=30+i, chip=.14, slip=.07), held(lathe([(r, zt+rh+z+.04) for r, z in ((.062, .33), (.090, .375), (.056, .43), (.030, .45), (.070, .51), (.026, .575), (.013, .72))], color="gold", sides=7, bevel=0, kind="metal"))]
    c = hx(RW, 60*i); return [place(o, (c.x, c.y, 0)) for o in b]
def banner(w=.46, h=.62, point=.10, seed=0):
    """The great banner of the realm: heavy cloth with deep folds at its sides, a broad gold hem with stitches, a large gold star on the calm middle, a rod. Faces +Y, top at the origin. ~260 triangles."""
    Q = rng(seed); mb = MB(); X = [-1, -.80, -.62, -.42, -.22, 0, .22, .42, .62, .80, 1]; Y = [.1, -.5, 1, -1, .30, .12, .30, -1, 1, -.5, .1]; Z = [0, .10, .32, .56, .78, .885, 1]; K = [Q.uniform(.8, 1.2) for _ in X]; blue = "2c62d8"; f = .034
    hem = lambda i, j: i in (0, 9) or j == 5; p = lambda i, j: V((X[i]*w/2*(1+.04*Z[j]), .020+f*(.35+.85*Z[j])*(1+Y[i]*K[i]), -Z[j]*(h+point*(1-abs(X[i]))))); sh = lambda i, j, c: mul(c, (1+.26*Y[i]*(.5+.5*Z[j]))*(1.06-.10*Z[j]))
    for j in range(6):
        for i in range(10): c = GM if hem(i, j) else blue; mb.face((p(i, j), p(i+1, j), p(i+1, j+1), p(i, j+1)), [sh(i, j, c), sh(i+1, j, c), sh(i+1, j+1, c), sh(i, j+1, c)], (0, 1, 0))
    for i in (1, 9):
        for j in range(5):
            a, b = p(i, j), p(i, j+1)
            for t in (.15, .62): q, r = a.lerp(b, t), a.lerp(b, t+.25); e, y = V((w*.012, 0, 0)), V((0, .005, 0)); mb.face((q-e+y, q+e+y, r+e+y, r-e+y), "fff3cf", (0, 1, 0))
    for sg in (-1, 1): mb.face([V((sg*w/2, 0, 0)), p(0 if sg < 0 else 10, 0), p(0 if sg < 0 else 10, 5), V((sg*w/2, 0, -h))], GL, (sg, 0, 0))
    st = star(.160, .054, .018, color=GM, color2="ffdc78", kind="vc", R2=.122); place(st, (0, f*1.6+.030, -h*.47)); rod = lathe([(0, -w/2-.07), (.026, -w/2-.05), (.016, -w/2-.025), (.016, w/2+.025), (.026, w/2+.05), (0, w/2+.07)], color="gold", sides=6, bevel=0, kind="metal")
    return join([spare(mb.obj()), spare(st), aim(rod, (0, .030, .006), (1, 0, 0))], "banner")
def cushion(p, w=.22, d=.10, h=.05, ang=0, seed=0):
    """A low cushion of moss packed against a wall: w along it, d out of it, uneven outline, light on top. ~50 triangles."""
    R = rng(seed); mb = MB(); N = 9; a0 = math.radians(ang); T = V((-math.sin(a0), math.cos(a0), 0)); O = V((math.cos(a0), math.sin(a0), 0)); J = [R.uniform(.74, 1.2) for _ in range(N)]; c = tone("7d9f42", .07, .5, R); sk = V(p)+T*w*R.uniform(-.12, .12)
    G = [[V(p).lerp(sk, z)+(T*(w*.5*k*math.cos(2*math.pi*i/N))+O*(d*k*math.sin(2*math.pi*i/N)))*(1+(J[i]-1)*k)+UP*(h*z*R.uniform(.85, 1.15)-.014) for i in range(N)] for k, z in ((1.0, 0), (.80, .62), (.36, 1.0))]; tint = (mul(c, .60), c, mix(mul(c, 1.08), "a3bd55", .4))
    for q in range(2):
        for i in range(N): j = (i+1) % N; mb.face((G[q][i], G[q][j], G[q+1][j], G[q+1][i]), [tint[q], tint[q], tint[q+1], tint[q+1]], (G[q][i]+G[q][j])/2-V(p)+UP*.03)
    mb.face(G[2], tint[2], UP); return spare(mb.obj(name="cushion"))
def fissure(sk, at, d=(0,0,-1), l=.32, w=.016, seed=0):
    """A long crack that follows the stones it runs over, with a light worn edge. ~50 triangles."""
    R = rng(seed); p, n = at; d = V(d).normalized(); s = n.cross(d); k = round(l/.03); mb = MB(); L = []; x = 0; m = 0; X = V((n.y, -n.x, 0))
    for i in range(k+1):
        q = p+d*(l*i/k)+s*x; W = w*(.3+.7*math.sin(math.pi*(.12+.88*i/k))) if i < k else .001; h = max((sk.lay(q+s*W*e, n, 0) for e in (-1.2, 0, 1.2)), key=lambda v: v.dot(n)); q += n*((h-q).dot(n)+.005); L.append((q, W)); m = m if i % 3 else R.uniform(-1, 1); x += m*l/k*.9
    for (a, wa), (b, wb) in zip(L, L[1:]):
        for o0, o1, cc in ((-.5, .5, "8b8589"), (.5, 1.1, "fffaf0")): mb.face([a+s*wa*o0, a+s*wa*o1, b+s*wb*o1, b+s*wb*o0], cc, n)
    return spare(mb.obj(name="fissure"))
def curtain(i, R):
    """One stretch of wall: hewn courses, brackets, parapet with slabs and teeth, one great folded banner. Its foot is a closed row of worn stones, half sunk, with flat slabs and moss before it."""
    d = RW*AP; an = 60*i+30; n = hx(1, an); p, q = hx(RW, 60*i), hx(RW, 60*i+60); u = (q-p).normalized(); a, c = p+u*.3, q-u*.3; W = (c-a).length; far = i in (3, 4)
    b = [flat_wall((a-n*.02)[:2], (c-n*.02)[:2], .06, .74, 4, 5, 10+i, lean=.02, lo=far, depth=.034, bevel=.018, **M), teeth([(a+u*W*(k+.5)/9-n*.03+UP*.79, n) for k in range(9) if k not in (3, 4, 5)], .06, .12, .085, R=R)]
    o = n*.045; b += [flat_wall((a+o)[:2], (c+o)[:2], .775, .905, 1, 6, 20+i, depth=.022, lo=True, c=WHITE), flat_wall((c-n*.30)[:2], (a-n*.30)[:2], .06, .905, 3, 3, 30+i, lo=True, depth=.024, **M)]
    J = joints(6, R); b.append(paving([(a+u*W*s+n*.068+UP*.90, a+u*W*t+n*.068+UP*.90, a+u*W*t-n*.32+UP*.90, a+u*W*s-n*.32+UP*.90) for s, t in zip(J, J[1:])], .024, "ece4d4", R)); m = MB(); m.face((a+n*.05+UP*.897, c+n*.05+UP*.897, c-n*.3+UP*.897, a-n*.3+UP*.897), joint("marble"), UP); b.append(m.obj())
    for k in range(5): b.append(at_ang(place(tooth(.165, .11, .165, R), ((k-2)*.232, 0, 0)), d+.005, an, .92))
    b.append(at_ang(banner(seed=i+2), d+.070, an, .885))
    x = -.60
    while x < .58:
        w = min(R.choice((.13, .19, .26, .33))*R.uniform(.92, 1.08), .60-x); w = w if .60-x-w > .10 else .60-x; h = R.uniform(.05, .11); y = R.uniform(.13, .19); b.append(at_ang(hewn(w-.004, y, h+.12, (x+w/2, y/2-.005, -.12), "e2d9c6", (R.uniform(-3, 3), 0, R.uniform(-2.5, 2.5)), .035, .95, .022, R.random()), d, an)); x += w
    S = MB(); x = -.50+R.uniform(0, .1)
    while x < .44:
        w = R.uniform(.17, .30)
        if R.random() < .72: y0, y1 = .19, R.uniform(.29, .35); K = lambda t, y: hx(d+y, an)+u*t+UP*.004; block(S, K(x, y0), K(x, y1), K(x+w, y1+R.uniform(-.03, .03)), K(x+w, y0), .018, mix(stone_color(PAVE, R), "8d9a5e", .18), 1, .012, .006, R, True)
        x += w
    b.append(S.obj(name="slabs"))
    for s in (-1, 1): r = hx(d+.13, an)+u*(s*R.uniform(.44, .48)); b += [cushion(r+UP*.04, R.uniform(.22, .28), .11, .042, an, R.random()), cushion(hx(d+.24, an)+u*(s*R.uniform(.36, .42)), R.uniform(.14, .20), .07, .03, an, R.random())]
    r = hx(d+.18, an)+u*R.uniform(-.2, .2); b.append(cushion(r, .20, .06, .035, an, R.random()))
    return [o for o in b if o]
def gate(R, w=.56, h=.75):
    """The way in: one tall dark arch. Oak leaves stand a hand open with warm light between them, an iron portcullis hangs before them, and a broad gold rim shines inside the stone arch. Faces +Y, sill at z=0. ~700 triangles."""
    s = h-w*.75; top = lambda x: s+(h-s)*max(0, 1-2*abs(x)/w)**.588; dk, g, ir, gd, st = MB(), MB(), MB(), MB(), MB(); F = lambda x, y, z: V((x, y, z)); up = (0, 1, 0); P = arch(w, h, 5)
    g.face([F(x, .002, z) for x, z in ((-.02, 0), (.02, 0), (.02, top(.02)), (-.02, top(.02)))], "gold", up)
    for sg in (-1, 1):
        for k in range(3):
            x0, x1 = .010+.090*k, .010+.090*(k+1)-.004; c = tone("2c1a11", .12, .8, R); M_ = [(x0, 0), (x1, 0), (x1, top(x1)), ((x0+x1)/2, top((x0+x1)/2)), (x0, top(x0))]; y = .010+.002*k
            dk.face([F(sg*x, y, z) for x, z in M_], [mul(c, .62), mul(c, .62), mul(c, 1.05), mul(c, 1.05), mul(c, 1.05)], up)
            if k == 0: dk.face([F(sg*x0, y, 0), F(sg*x0, -.02, 0), F(sg*x0, -.02, top(x0)), F(sg*x0, y, top(x0))], mul(c, 1.7), (-sg, 0, 0))
        dk.face([F(sg*x, .0065, z) for x, z in [(.01, 0), (w/2, 0)]+[(w/2*(1-t/5), top(w/2*(1-t/5))) for t in range(5)]+[(.01, top(.01))]], "120b08", up)
    # the portcullis: broad flat bars with a light worn edge, a stud where they cross
    V_ = [-.232, -.139, -.046, .046, .139, .232]; H_ = [.15, .30, .45, .60]; ic, il = "3b4456", "7a88a2"; q = .0115
    for x in V_:
        t = top(abs(x)+q)-.004; ir.face([F(x-q, .040, .045), F(x+q, .040, .045), F(x+q, .040, t), F(x-q, .040, t)], [mul(ic, .7), mul(ic, .7), ic, ic], up); ir.face([F(x-q, .040, .045), F(x-q, .040, t), F(x-q, .022, t), F(x-q, .022, .045)], mul(ic, .55), (-1, 0, 0)); ir.face([F(x+q, .040, .045), F(x+q, .040, t), F(x+q, .022, t), F(x+q, .022, .045)], il, (1, 0, 0)); ir.face([F(x-q, .040, .045), F(x+q, .040, .045), F(x, .034, .0)], il, up)
    for z in H_:
        x = w/2 if z < s else next(t/200*w/2 for t in range(200, 0, -1) if top(t/200*w/2) > z); ir.face([F(-x, .046, z-q), F(x, .046, z-q), F(x, .046, z+q), F(-x, .046, z+q)], mul(ic, 1.06), up); ir.face([F(-x, .046, z+q), F(x, .046, z+q), F(x, .026, z+q), F(-x, .026, z+q)], il, UP); ir.face([F(-x, .046, z-q), F(x, .046, z-q), F(x, .026, z-q), F(-x, .026, z-q)], mul(ic, .45), -UP)
        for v in V_:
            if abs(v) < x-.02: nail(ir, F(v, .046, z), up, .015, il)
    # the gold rim: a face toward us, a bright reveal inside
    t = .046; Q = arch(w+2*t, h+t*1.5, 5); n = len(P)
    for i in range(1, n): j = (i+1) % n; a, b, e, f = P[i], P[j], Q[j], Q[i]; hi = min(1, max(0, (a[1]+b[1])/2/h)); m = V(((a[0]+b[0])/2, 0, (a[1]+b[1])/2-h*.4)); gd.face((F(a[0], .064, a[1]), F(b[0], .064, b[1]), F(e[0], .078, e[1]), F(f[0], .078, f[1])), [mix(GM, GT, z/h) for _, z in (a, b, e, f)], up); gd.face((F(a[0], .064, a[1]), F(b[0], .064, b[1]), F(b[0], .0, b[1]), F(a[0], .0, a[1])), GL, -m)
    surround(st, w+2*t, h+t*1.5, .068, .115, WHITE, R, 3); return join([spare(dk.obj()), g.obj("glow_window"), spare(ir.obj()), spare(gd.obj()), st.obj()], "gate")
def gable_wall(w, z0, z1, H, rows, R, depth=.026):
    """Hewn blocks filling a gable right up to its slopes: w wide, straight from z0 to z1, then in to the point at H. Faces +Y. ~260 triangles."""
    A = lambda z: w/2 if z <= z1 else w/2*(H-z)/(H-z1); mb = MB(); F = lambda x, y, q: V((-x, q, y)); mb.face([V((x, -.004, z)) for x, z in ((-w/2, z0), (w/2, z0), (w/2, z1), (0, H), (-w/2, z1))], joint(WHITE), (0, 1, 0))
    Z = [z0]+[z1+(H-z1)*(1-(1-(i+1)/rows)**.86) for i in range(rows)]
    for i, (a, b) in enumerate(zip(Z, Z[1:])):
        x0, x1 = A(a), A(b); m = (3, 3, 2, 1, 1)[min(i, 4)]; J = [0]+[(k+R.uniform(-.1, .1))/m for k in range(1, m)]+[1]
        for s, t in zip(J, J[1:]):
            l0, r0 = -x0+2*x0*s, -x0+2*x0*t; l1, r1 = (-x1 if s == 0 else min(x1, max(-x1, l0))), (x1 if t == 1 else min(x1, max(-x1, r0))); poly = [(l0, a), (r0, a), (r1, b), (l1, b)] if r1-l1 > .01 else [(l0, a), (r0, a), ((l1+r1)/2, b)]
            if i == 0: poly = [(l0, a), (r0, a)]+([(x0, z1)] if t == 1 else [])+[(r1, b), (l1, b)]+([(-x0, z1)] if s == 0 else [])
            stone(mb, F, inset(poly, .004), depth, stone_color(WHITE, R), .012, R, True, .1)
    return mb.obj(name="gable_wall")
def gatehouse(R):
    """The gate on +Y: one strong block with a tall dark arch, the arms of the realm above it, two lanterns, a parapet and a steep gabled roof; before it a threshold and a cobbled apron as wide as the stairs."""
    y = 1.74; f = 1.995; b = [rect_wall(.98, .51, .05, 1.14, 5, .2, 3, at=(0, y), depth=.032, bevel=.018, **M), at_ang(gate(R), f+.038, 90, .085)]
    # the arms of the realm over the arch: a blue shield with a gold rim and star
    sh = lambda k: [(-.115*k, .10*k), (-.115*k, -.02*k), (-.075*k, -.10*k), (0, -.155*k), (.075*k, -.10*k), (.115*k, -.02*k), (.115*k, .10*k), (0, .125*k)]; c = V((0, f+.10, 1.215))
    b += [spare(cprism(sh(1.15), .09, c, lambda p, n: col(GT if n.z > .3 else GL if n.z < -.3 else GM), ch=.012)), spare(cprism(sh(.86), .115, c, "2f66d8", ch=.008)), spare(place(star(.092, .033, .014, color=GM, color2="ffdc78", kind="vc", R2=.074), c+V((0, .062, -.012))))]
    # the gap between the gatehouse and its neighbour towers is walled up
    for x0, x1 in ((.76, .46), (-.46, -.76)): b += [flat_wall((x0, 1.74), (x1, 1.74), .02, 1.02, 5, 1, 7, lo=True, **M), hewn(.32, .22, .06, ((x0+x1)/2, 1.66, 1.01), WHITE, ch=.014, rough=.03, seed=3)]
    # parapet on brackets, slabs, teeth
    L = [(V((x, f, 1.20)), V((0, 1, 0))) for x in (-.42, -.27, .27, .42)]+[(V((s*.49, yy, 1.20)), V((s, 0, 0))) for s in (-1, 1) for yy in (1.56, 1.74, 1.92)]; b.append(teeth(L, .07, .13, .075, R=R))
    b.append(rect_wall(1.11, .64, 1.18, 1.31, 1, .2, 5, at=(0, y), depth=.022, lo=True, c=WHITE))
    Q = [(V((-.57+1.14*k/5, y+.335, 1.305)), V((-.57+1.14*(k+1)/5, y+.335, 1.305)), V((-.57+1.14*(k+1)/5, y-.335, 1.305)), V((-.57+1.14*k/5, y-.335, 1.305))) for k in range(5)]; b.append(paving([(D, C, B, A) for A, B, C, D in Q], .024, "ece4d4", R))
    for x in (-.465, -.16, .16, .465): b.append(place(tooth(.17, .11, .165, R), (x, y+.265, 1.325)))
    for s in (-1, 1):
        for yy in (y-.0, y-.24): b.append(place(tooth(.17, .11, .165, R), (s*.51, yy, 1.325), (0, 0, 90)))
    b.append(place(rect_wall(.40, .62, 1.31, 1.50, 1, .17, 6, at=(0, 0), depth=.018, lo=True, c=WHITE), (0, y-.06, 0))); b.append(place(gable_roof(.62, .40, 1.51, .50, 4, .145, .06, 5, ROOF, gable=None), (0, y-.06, 0), (0, 0, 90)))
    for a in (90, 270): b.append(place(gable_wall(.61, 1.49, 1.585, 2.075, 4, R), (0, .206, 0))); place(b[-1], (0, 0, 0), (0, 0, a-90)); place(b[-1], (0, y-.06, 0))
    b.append(fit(b[-2], lit(.145, .25, .024), V((0, y-.06+.206+.026, 1.59)), V((0, 1, 0)), .145, .25, .024))
    # piers with lanterns, a threshold, the cobbled apron between two curbs that run on into the walls of the stairs
    for s in (-1, 1):
        b += [hewn(.145, .15, .30, (s*.468, f+.06, .0), "ece4d6", ch=.018, seed=4+s), hewn(.13, .125, .26, (s*.468, f+.05, .29), WHITE, ch=.016, seed=7+s), hewn(.16, .155, .05, (s*.468, f+.055, .545), WHITE, ch=.014, seed=9+s)]
        p = V((s*.468, f+.035, .95)); b += [held(place(arm(.17), p)), held(place(lantern(1.25, frame="gold"), p+V((0, .17, -.005))))]
    J = joints(3, R, .1); w = .90
    for s, t in zip(J, J[1:]): b.append(hewn(w*(t-s)-.006, .17, .095, (-w/2+w*(s+t)/2, f+.105, -.005), "ebe1cc", ch=.018, rough=.04, seed=R.random()))
    ys = [2.185, 2.325, 2.465, 2.60]; mb = MB()
    for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
        n = (3, 4, 3)[j]; J = [0]+[(k+R.uniform(-.14, .14))/n for k in range(1, n)]+[1]; X = lambda t: -.335+.67*t
        for s, t in zip(J, J[1:]): e = lambda: R.uniform(-.010, .010); block(mb, V((X(s), y0+e(), .034)), V((X(t), y0+e(), .034)), V((X(t), y1+e(), .034)), V((X(s), y1+e(), .034)), .032, tone(R.choice(("ead9ba", "e2d1af", "efe2c8", "dccaa8")), .04, .5, R), 1, .020, .008, R, True)
    m = MB(); K = [V((-.36, 2.17, .032)), V((.36, 2.17, .032)), V((.36, 2.61, .032)), V((-.36, 2.61, .032))]; m.face(K, "a78c62", UP); m.face((K[2], K[3], K[3]-UP*.05, K[2]-UP*.05), "8f7f62", (0, 1, 0)); b += [mb.obj(), m.obj()]
    for s in (-1, 1): b += [hewn(.115, .33, .125, (s*.392, 2.325, -.01), "eae1ce", ch=.022, rough=.05, seed=11+s), hewn(.155, .155, .285, (s*.392, 2.520, -.01), WHITE, ch=.022, rough=.04, taper=.93, seed=14+s), hewn(.185, .185, .05, (s*.392, 2.520, .272), WHITE, ch=.016, rough=.03, seed=17+s), place(cone(.095, .085, sides=4, bevel=0, spin=.5, color=lambda p, n: mul(WHITE, 1.0 if n.x+n.y > 0 else .88)), (s*.392, 2.520, .318))]
    return [o for o in b if o]
def turret(a, zt, R, seed, r_=1.13):
    """A slender stair turret on a corner of the keep."""
    b = [round_wall(.205, .185, .1, zt, 7, 5, seed, .03, lo=True, depth=.022, bevel=.012, **M), band(.203, zt-.055, .05, 12, .032, seed=seed), teeth([(hx(.19, 36*k, zt+.05), hx(1, 36*k)) for k in range(10)], .04, .08, .05, R=R), round_wall(.235, .235, zt+.045, zt+.27, 1, 6, seed+1, lo=True, depth=.014, bevel=.01, c=WHITE)]
    for k in range(6): b.append(at_ang(lit(.08, .15, .018, False), .240, 60*k+a+30, zt+.085))
    sk = Skin(b[:1])
    for z in (1.05, 1.62): q, n = sk.at(a-20+25*z, z+.08); b.append(fit(b[0], lit(.065, .19, .018, False), q-UP*.08, n, .065, .19, .018))
    b += [roof(.325, zt+.28, .80, 0, 7, .125, 1.42, seed=seed+2, chip=.14, bh=.055), held(finial(zt+1.07, 1.25))]; c = hx(r_, a); return [place(o, (c.x, c.y, 0)) for o in b]
def keep(R):
    """The proud keep: great hall with cathedral windows, battlement terrace, upper hall, skirt roof with dormers, a lantern room full of light and the great blue spire."""
    b = [cornice(1.12, .05, .09, .08, 5, R, "e6decf"), poly_wall(1.10, 1.05, .12, 1.30, 6, 4, seed=21, depth=.034, bevel=.018, lo=True, **M)]; hall = b[1]
    b += [band(1.07, 1.18, .078, 6, .055, seed=1), teeth([(side(k, (j+.5)/6)*1.055+UP*1.375, hx(1, 60*k+30)) for k in range(6) for j in range(6)], .066, .12, .085, R=R), cornice(1.05, 1.37, .085, .095, 5, R), hex_paving(.76, 1.12, 1.445, 1, 4, R, "ece4d4")]
    for k in range(6):
        a = 60*k+30; b.append(at_ang(great_window(.37, .61, k), 1.077*AP+.042, a, .54))
        for s in (-1, 1): b.append(fit(hall, tall_window(.115, .37, 1), hx(.960, a, .67)+hx(s*.35, a-90), hx(1, a), .115, .37, .024))
        for j in (-1, 0, 1): b.append(at_ang(place(tooth(.16, .10, .15, R), (j*.27, 0, 0)), 1.09*AP, a, 1.45))
    b.append(at_ang(door(.24, .38, seed=5, fan=True, step=False), 1.10*AP+.03, 90, .1))
    for k, a in enumerate((0, 60, 180, 240)): b.append(at_ang(pile([(.23, .25, .40), (.21, .22, .36), (.19, .19, .34), (.16, .15, .30)], seed=60+9*k), 1.03, a, .06))
    # upper hall
    b += [cornice(.83, 1.46, .06, .05, 3, R), poly_wall(.825, .80, 1.50, 2.23, 4, 3, seed=22, depth=.028, bevel=.015, lo=True, **M), band(.838, 2.170, .06, 6, .035, seed=3)]; upper = b[-2]
    for k in range(6):
        a = 60*k+30; d = .812*AP; b.append(at_ang(cloth(.15, .44, emblem=False, seed=k+4, point=.05, fold=.014), d+.034, a, 2.13))
        for s in (-1, 1): b.append(fit(upper, tall_window(.165, .48), hx(d+.034, a, 1.55)+hx(s*.215, a-90), hx(1, a), .165, .48, .024))
        b.append(at_ang(dormer(.27, .21, .21, .38, seed=k), .815, a, 2.385))
    b.append(roof(1.03, 2.24, .68, 6, 5, .175, 1.3, top=.46, seed=41, rw=.052, chip=.15, slip=.08, th=.02))
    # the lantern room and the spire
    b += [cornice(.46, 2.90, .07, .10, 2, R), band(.540, 2.888, .072, 6, .055, seed=4), poly_wall(.45, .44, 2.95, 3.38, 2, 1, seed=23, depth=.018, bevel=.012, lo=True, c=WHITE)]; lantern_room = b[-1]
    for k in range(6): b += [fit(lantern_room, tall_window(.26, .33, 1), hx(.445*AP+.018, 60*k+30, 2.985), hx(1, 60*k+30), .26, .33, .024), at_ang(hewn(.075, .075, .42, (0, 0, 0), WHITE, rough=.02, ch=.012, seed=k), .455, 60*k, 2.95)]
    b += [roof(.695, 3.38, 1.14, 6, 8, .165, 1.45, seed=42, rw=.050, chip=.14, slip=.07, th=.018)]
    b += [held(lathe([(r, 4.445+z) for r, z in ((.095, .0), (.118, .035), (.062, .080), (.036, .10), (.088, .155), (.038, .215), (.026, .235), (.066, .27), (.05, .285), (.0, .26))], color="gold", sides=8, bevel=0, kind="metal"))]
    return b
# ================================================================ finishing touches
def glint(o, k=.42):
    """Brighter gold: metal in the shade mirrors the dark ground, and from the play distance the bands must still read as gold."""
    la = o.data.color_attributes["Col"].data; hi = col("ffd869"); m = [i for i, x in enumerate(o.data.materials) if x.name.startswith("metal")]          # only true metal is left here: see gild()
    for p in o.data.polygons:
        if p.material_index in m:
            for l in p.loop_indices:
                c = la[l].color
                if c[0] > 2.2*c[2] and c[0] > .12: v = min(1, c[0]/.75); la[l].color = (*[c[i]+(hi[i]*v-c[i])*k for i in range(3)], 1)
    return o
def cull(o, n=60, big=.004):
    """Drops small faces nobody can ever see: no free line from the face to any camera above the ground (sides of stones deep in a joint, tile edges under tiles). Broad faces always stay: they show through the joints."""
    R = random.Random(3); D = []
    while len(D) < n: a, e = R.uniform(0, 2*math.pi), math.radians(R.uniform(6, 84)); D.append(V((math.cos(a)*math.cos(e), math.sin(a)*math.cos(e), math.sin(e))))
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update(); t = BVHTree.FromBMesh(bm); dead = []
    for f in bm.faces:
        if f.calc_area() > big: continue
        c = f.calc_center_median(); K = [v.co.lerp(c, .06) for v in f.verts]; P = [c]+K+[(a+b)/2 for a, b in zip(K, K[1:]+K[:1])]+[k.lerp(c, .5) for k in K]; q = [d for d in D if d.dot(f.normal) > .02]
        if not any(t.ray_cast(p+f.normal*.0015, d)[0] is None for p in P for d in q): dead.append(f)
    bmesh.ops.delete(bm, geom=dead, context="FACES"); bm.to_mesh(o.data); bm.free(); return o
def flag(at, l=.74, h=.285, n=3, par=None, name="Flag", T=1.6, ang=150, ph=0.0):
    """A swallow-tailed flag of hinged pieces: a wide blue field with a gold hem; like pennant() in craft.py, only broader. Returns (first piece, keys)."""
    at = V(at); prev = par; keys = {}; first = None; L = l/n; H = [h*(1-.26*j/n) for j in range(n)]+[0]; d = hx(1, ang); s = V((-d.y, d.x, 0)); blue = "3a78ee"; k_ = .76
    for j in range(n):
        mb = MB(); a, b = H[j]/2, H[j+1]/2
        for sg in (1, -1):
            q = lambda x, z: at+d*(L*(j+x))+UP*z+s*.004*sg
            if j < n-1: mb.face((q(-.03, -a*k_), q(1.03, -b*k_), q(1.03, b*k_), q(-.03, a*k_)), [blue, mul(blue, 1.12), mul(blue, 1.12), blue], s*sg); [mb.face((q(-.03, e*a*k_), q(1.03, e*b*k_), q(1.03, e*b), q(-.03, e*a)), GM, s*sg) for e in (1, -1)]
            else: mb.face((q(-.03, -a*k_), q(.62, 0), q(-.03, a*k_)), blue, s*sg); mb.face((q(-.03, a*k_), q(.62, 0), q(1.12, a*.95)), blue, s*sg); mb.face((q(-.03, -a*k_), q(.62, 0), q(1.12, -a*.95)), blue, s*sg); [mb.face((q(-.03, e*a*k_), q(1.12, e*a*.95), q(1.2, e*a*1.2), q(-.03, e*a)), GM, s*sg) for e in (1, -1)]
        o = spare(mb.obj(name=name+(str(j+1) if j else ""))); pivot(o, at+d*L*j)
        if prev: parent(o, prev)
        A = (11, 18, 24)[j]; keys[o] = {"rot": [(T*k/8, (0, (2.5 if j == 0 else 0)*math.sin(2*math.pi*k/8+ph), A*math.sin(2*math.pi*k/8+ph-1.2*j))) for k in range(9)]}; first = first or o; prev = o
    return first, keys
# ================================================================ the whole castle
FLAGS = (2, 3, 5); WIND = 300
def build():
    own = craft.stone_color, craft.joint; craft.stone_color, craft.joint = stone_color, joint          # every wall of the castle; given back at the end
    R = random.Random(12); b = [lathe([(2.0, -.02), (1.98, .03)], color="7d7466", sides=6, bevel=0)]
    b.append(hex_paving(1.12, 1.44, .03, 2, 5, R))
    walls = []
    for i in range(6):
        if i != 1: walls += curtain(i, R)
    zt = (1.05, 1.05, 1.22, 1.38, 1.44, 1.30); tw = []
    for i in range(6): tw.append(corner_tower(i, zt[i], R, i > 1, *((.475, .80) if i < 2 else (.525, .92))))
    gate = gatehouse(R); kp = keep(R)+turret(120, 2.10, R, 81)+turret(300, 2.34, R, 91)
    # what grows and cracks: one tower wears the ivy, moss and grass sit in the corners
    sk = Skin([o for o in walls+gate if o.name.startswith(("flat_wall", "ring_wall"))]+[t[1] for t in tw]); g = []; c1 = hx(RW, 60); at = lambda a, z, c: sk.at(a, z, (c.x, c.y))
    g += [ivy(sk, [(14, .06), (6, .40), (16, .74), (8, .97)], 105, .092, .185, 4, "63ab3e", at=(c1.x, c1.y)), ivy(sk, [(-20, .06), (-14, .30), (-24, .52)], 34, .085, .11, 5, "63ab3e", at=(c1.x, c1.y))]
    r1 = c1+hx(.52, -4); g.append(fern((r1.x, r1.y, .02), .20, 7, .13, seed=5))
    for i in (0, 2, 3, 4, 5):
        d = RW*AP; an = 60*i+30; n = hx(1, an); u = hx(1, an+90)
        for x in (R.uniform(-.38, -.22), R.uniform(-.05, .12), R.uniform(.22, .38)): p = n*(d+R.uniform(.20, .24))+u*x; g.append(tuft((p.x, p.y, 0), R.uniform(.10, .15), 5, .035, seed=R.random()))
    for i in range(6):
        c = hx(RW, 60*i); q = c+hx(.53, 60*i+R.choice((-1, 1))*R.uniform(98, 112)); g.append(tuft((q.x, q.y, 0), .14, 6, seed=R.random())); g.append(fissure(sk, at(60*i+(24 if i < 2 else 0)+R.uniform(-6, 6), .74, c), (.1, 0, -1), .36, .018, R.random()))
        # growth packed on the ledge of the foot (right whatever the height of the land outside) and loose footing stones on the castle's own ground
        for e in (R.uniform(-52, -30), R.uniform(12, 44)): n = hx(1, 60*i+e); g += [cushion(c+n*.458+UP*.085, R.uniform(.24, .34), .070, .050, 60*i+e, R.random()), tuft(tuple(c+hx(.468, 60*i+e+R.choice((-1, 1))*R.uniform(18, 24))+UP*.09), R.uniform(.13, .17), 6, .030, seed=R.random())]
        for e in (-1, 1):
            if (i, e) in ((1, 1), (2, -1)): continue          # the gate's side stays clear
            q = c+hx(.535, 60*i+e*R.uniform(76, 88)); g += [place(hewn(R.uniform(.13, .19), R.uniform(.10, .13), .14, (0, 0, -.085), "e2d9c6", (R.uniform(-5, 5), R.uniform(-5, 5), 0), .06, .9, .024, R.random()), (q.x, q.y, 0), (0, 0, 60*i+e*82+90)), cushion(c+hx(.50, 60*i+e*R.uniform(94, 102)), .20, .085, .05, 60*i+e*98, R.random())]
    for s in (-1, 1): g += [tuft((s*.56, 2.33, 0), .15, 6, seed=s+3), cushion(V((s*.62, 2.12, .0)), .22, .10, .05, 90, s+5)]
    # flags on gold poles, all in one wind; none behind the spire, where it would swallow the star
    keys = {}; fl = []; T = 1.6
    for n, i in enumerate(FLAGS): c = hx(RW, 60*i); z = zt[i]+(1.47 if i < 2 else 1.59); b.append(place(cyl(.017, .60, color="gold", sides=5, bevel=0, kind="metal"), (c.x, c.y, z))); b.append(place(ball(.032, color="gold", detail=1, kind="metal"), (c.x, c.y, z+.62))); fl.append((n, V((c.x, c.y, z+.43))))
    parts = b+walls+[o for t in tw for o in t]+gate+kp+g; parts = [o for o in parts if o]
    if "--count" in sys.argv:
        for nm, L in (("walls", walls), ("towers", [o for t in tw for o in t]), ("gate", gate), ("keep", kp), ("growth", g)): print("NOTE", nm, sum(tri(o) for o in L if o))
        D = {}
        for o in parts: k = o.name.split(".")[0]; D[k] = D.get(k, 0)+tri(o)
        print("NOTE", sorted(D.items(), key=lambda x: -x[1])[:16])
    base = glint(cull(strip_down(gild(join(parts, "Castle")), -.8)))
    for n, p in fl: _, k = flag(p, par=base, name="Flag%d" % (n+1), T=T, ang=WIND, ph=-.9*n); keys.update(k)
    # the star of the realm turns slowly above the spire: a quarter turn is one loop
    s = []
    for r in (0, 90): s += [spare(place(star(.43, .15, .060, color=GM, color2=GT, kind="vc", R2=.34), rot=(0, 0, r))), place(star(.335, .105, .105, color="gold", kind="glow_window", R2=.26), rot=(0, 0, r))]
    st = join(s, "Star"); place(st, (0, 0, 5.06)); pivot(st, (0, 0, 5.06)); parent(st, base); N = 24
    keys[st] = {"rot": [(T*k/N, (0, 0, 90*k/N)) for k in range(N+1)], "loc": [(T*k/8, (0, 0, .018*math.sin(2*math.pi*k/8))) for k in range(9)]}
    clip("idle", T, keys, loop=True)
    m = MB()        # the ground that gives contact shade: only the castle's own seven hexagons, the land beside them may lie lower
    for c in [V((0, 0, 0))]+[hx(3**.5, 60*k+30) for k in range(6)]: m.face([c+hx(1, 60*j, -.001) for j in range(6)], "grass", UP)
    m = m.obj(name="ground"); shade_scene(reach=.75, ao=.48, ground=False); bpy.data.objects.remove(m)
    if "--noshots" not in sys.argv:
        g = cyl(3.4, .3, (0, 0, -.31), "grass", sides=6, bevel=0)
        V_ = [("_game", 120, 50, .4, (0, 0, 1.7), 11.5, (900, 900)), ("", 165, 34, 0, (0, 0, 1.75), 11.5, (900, 900)), ("_near", 120, 42, 0, (.6, .35, 1.0), 6.0, (1100, 800)), ("_gate", 165, 26, 0, (0, 1.4, .8), 5.6, (1100, 800)), ("_back", 300, 45, .8, (0, 0, 1.7), 11.5, (900, 900)), ("_top", 135, 38, 0, (0, 0, 3.0), 6.2, (900, 900))]
        for suf, yaw, pitch, t, tg, ds, res in (V_[:2] if "--quick" in sys.argv else V_): pose("idle", t); shot("castle"+suf, tg, ds, yaw, pitch, res, ground=False)
        bpy.data.objects.remove(g); pose(None)
    export("towers", "castle")
    if "--noshots" not in sys.argv: emblem()
    craft.stone_color, craft.joint = own
def emblem():
    """The icon is an emblem, not a small picture of the whole castle: the gate between its two towers and the keep's roofs close behind, so it still reads at 38 pixels."""
    for o in list(bpy.context.scene.objects): bpy.data.objects.remove(o)
    R = random.Random(5); b = gatehouse(R)+corner_tower(1, 1.0, R, True, .53, .84)+corner_tower(2, 1.0, R, True, .53, .84)+[place(o, (0, .35, -1.05)) for o in keep(R)]
    o = gild(join(b, "Castle")); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(v.co.z for v in f.verts) < -.03], context="FACES"); bm.to_mesh(o.data); bm.free()
    shade_scene(reach=.75, ao=.42); bpy.context.scene.view_settings.exposure = -.42; pic("castle", 172, 22, .98)
