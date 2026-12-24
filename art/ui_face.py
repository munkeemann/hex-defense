"""The Marshal's portrait for the interface: a head sculpted for one small picture, with the same hair, circlet, ears and armour as the little figure on the map.
Called by art/ui.py (piece "portrait"); alone:  python art/build.py ui_face.py   -> art/shots/ui/bust.png, with --hero the big picture of the title window -> hero.png
Skin is one smooth body made of blended volumes (no facets), hair is swept locks with carved grooves, metal is bevelled plates.
Space here: x to the right of the picture, y away from the viewer, z up; the head is one unit high, its middle at 0."""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
OUT = os.path.join(SHOTS, "ui", "bust.png")
V = lambda *a: Vector(a)
# ------------------------------------------------------------------ volumes
class Field:
    """Signed distance on a grid; parts are added and carved with soft seams."""
    def __init__(s, lo, hi, h):
        s.lo, s.h = np.array(lo, float), h; n = [int((b-a)/h)+1 for a, b in zip(lo, hi)]; s.x, s.y, s.z = np.meshgrid(*[lo[i]+h*np.arange(n[i]) for i in range(3)], indexing="ij", copy=False); s.d = np.full(s.x.shape, 9.0)
    def ell(s, c, r, rot=0.0, tilt=0.0):
        x, y, z = s.x-c[0], s.y-c[1], s.z-c[2]
        if rot: a = math.radians(rot); x, z = x*math.cos(a)+z*math.sin(a), -x*math.sin(a)+z*math.cos(a)
        if tilt: a = math.radians(tilt); y, z = y*math.cos(a)+z*math.sin(a), -y*math.sin(a)+z*math.cos(a)
        k = np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); q = np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2)+1e-9; return k*(k-1)/q
    def cap(s, a, b, ra, rb=None, flat=1.0):
        rb = ra if rb is None else rb; a = np.array(a, float); d = np.array(b, float)-a; t = np.clip(((s.x-a[0])*d[0]+(s.y-a[1])*d[1]+(s.z-a[2])*d[2])/d.dot(d), 0, 1)
        return np.sqrt((s.x-a[0]-t*d[0])**2+((s.y-a[1]-t*d[1])/flat)**2+(s.z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
    def add(s, q, k=.05): h = np.clip(.5+.5*(q-s.d)/k, 0, 1); s.d = q*(1-h)+s.d*h-k*h*(1-h); return s
    def cut(s, q, k=.03): h = np.clip(.5-.5*(-q-s.d)/k, 0, 1); s.d = -q*(1-h)+s.d*h+k*h*(1-h); return s
    def two(s, f, k, c, *a, op="add", **kw):
        """the same part on both sides"""
        for m in (-1, 1): getattr(s, op)(getattr(s, f)((c[0]*m, *c[1:]), *([(q[0]*m, *q[1:]) if f == "cap" and i == 0 else q for i, q in enumerate(a)]), **{q: (v*m if q == "rot" else v) for q, v in kw.items()}), k)
        return s
    def mesh(s, name, color, m="skin"):
        import openvdb
        g = openvdb.FloatGrid(9.0); g.copyFromArray(s.d.astype("float32")); g.transform = openvdb.createLinearTransform(voxelSize=s.h); p, t, q = g.convertToPolygons(0.0, 0.0); p = p+s.lo
        me = bpy.data.meshes.new(name); me.from_pydata(p.tolist(), [], [f[::-1].tolist() for f in q]+[f[::-1].tolist() for f in t]); me.update()
        la = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); c = np.ones((len(p), 4), "float32"); c[:, :3] = color(p); la.data.foreach_set("color", c.ravel()); me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); me.materials.append(paint(m)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def paint(k):
    """skin = soft with a warm glow inside, hair = satin, white / gold / silver = armour, gem = glass-like."""
    m = bpy.data.materials.get("F_"+k)
    if m: return m
    m = bpy.data.materials.new("F_"+k); m.use_nodes = True; nt = m.node_tree; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; nt.links.new(a.outputs["Color"], p.inputs["Base Color"])
    for q, v in dict(skin=dict(Roughness=.50, **{"Subsurface Weight": .22, "Subsurface Scale": .06}), hair=dict(Roughness=.42, **{"Coat Weight": .15}), white=dict(Roughness=.34, **{"Coat Weight": .25}), gold=dict(Roughness=.30, Metallic=.55), silver=dict(Roughness=.26, Metallic=.45), gem=dict(Roughness=.08, **{"Coat Weight": 1.0}), eye=dict(Roughness=.10, **{"Coat Weight": .8}), cloth=dict(Roughness=.8))[k].items(): p.inputs[q].default_value = v
    if k == "skin": p.inputs["Subsurface Radius"].default_value = (1.0, .35, .2)
    return m
def dress(o, k): o.data.materials.clear(); o.data.materials.append(paint(k)); return o
def blend(*stops):
    """colour from a value 0..1"""
    cs = [(p, np.array(col(c))) for p, c in stops]
    def f(t):
        t = np.asarray(t)[..., None]; out = np.broadcast_to(cs[0][1], (*t.shape[:-1], 3)).copy()
        for (p0, a), (p1, b) in zip(cs, cs[1:]): k = np.clip((t-p0)/(p1-p0), 0, 1); out = out*(1-k)+b*k if p0 > cs[0][0] else a*(1-k)+b*k
        return out
    return f
# ------------------------------------------------------------------ parts
EYE = (.128, -.292, .022); ER = .096; LID = (.086, .037, .010, -5)          # the open eye: half width, half height, how far above the eyeball's middle, turn
def skin():
    f = Field((-.52, -.60, -1.0), (.52, .56, .62), .0065)
    f.add(f.ell((0, .06, .15), (.345, .400, .390)), .01); f.add(f.ell((0, -.10, -.09), (.275, .280, .335)), .14); f.add(f.ell((0, -.262, -.395), (.085, .080, .066)), .11); f.two("ell", .10, (.150, -.04, -.265), (.080, .15, .085))
    f.two("ell", .09, (.170, -.250, -.090), (.085, .072, .070), rot=20)                                    # cheekbones
    f.two("cap", .05, (.045, -.352, .100), (.235, -.255, .142), .036, .026)                                # the brow
    f.two("ell", .035, (.128, -.405, .020), (.106, .085, .068), rot=-6, op="cut")                          # the hollow of the eye
    f.two("ell", .042, EYE, (ER*1.075,)*3); f.two("ell", .007, (EYE[0], -.405, EYE[2]+LID[2]), (LID[0], .115, LID[1]), rot=LID[3], op="cut")          # lids of skin over the eyeball, an almond left open
    f.add(f.cap((0, -.345, .10), (0, -.452, -.095), .026, .036), .045); f.two("ell", .022, (.034, -.405, -.112), (.027, .034, .022)); f.add(f.ell((0, -.462, -.105), (.030, .026, .024)), .02); f.two("ell", .012, (.021, -.425, -.140), (.013, .020, .010), op="cut")
    f.add(f.ell((0, -.325, -.225), (.105, .070, .065)), .05)                                               # the mouth's mound
    f.two("cap", .016, (.006, -.402, -.192), (.088, -.352, -.212), .020, .008); f.add(f.ell((0, -.394, -.243), (.066, .028, .025)), .018); f.two("cap", .010, (.0, -.428, -.216), (.098, -.355, -.214), .0085, .005, op="cut"); f.cut(f.ell((0, -.395, -.287), (.055, .028, .016)), .03)
    f.cut(f.cap((0, -.425, -.150), (0, -.418, -.180), .009), .014)
    f.add(f.cap((0, .08, -.30), (0, .12, -1.2), .165, .19), .05); f.two("cap", .04, (.115, -.02, -.42), (.03, -.10, -.86), .035)          # neck
    f.d = np.maximum(f.d, -(f.z+.97))
    def c(p):
        x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; g = lambda cx, cy, cz, r: np.exp(-(((x-cx)**2+(y-cy)**2+(z-cz)**2)/r**2))[:, None]; m = lambda b, w, q: b*(1-np.clip(w, 0, 1))+np.array(col(q))*np.clip(w, 0, 1)
        b = np.broadcast_to(np.array(col("f1c39f")), (len(p), 3)).copy(); b = m(b, .50*g(.20, -.28, -.12, .11), "e58f72"); b = m(b, .55*g(0, -.46, -.10, .055), "e08a6c"); b = m(b, .55*np.exp(-(((x-.128)/.10)**2+((z-.088)/.030)**2))[:, None]*(y < -.25)[:, None], "cf8f70"); b = m(b, .35*g(0, -.33, -.42, .10), "e2a282")
        lip = np.exp(-((np.minimum(np.abs(z+.203+.10*x), np.abs(z+.240-.12*x))/.020)**2))*(x < .092)*(y < -.32); b = m(b, .70*lip[:, None], "c9655a"); b = m(b, .6*(np.exp(-((z+.217)/.006)**2)*(x < .10)*(y < -.32))[:, None], "7c2f2c")
        return m(b, np.clip((-.38-z)*1.6, 0, .55)[:, None]*(y > -.24)[:, None], "a8684e")
    f.mesh("Skin", c)
def ear(m):
    f = Field((-.14, -.20, -.24), (.64, .30, .46), .0075); n = 26
    for i in range(n): t = i/n; u = (i+1)/n; P = lambda t: (.02+.47*t, .02+.12*t*t, -.02+.12*t+.22*t**1.7); r = lambda t: .108*(1-t)**.80*(1+.35*t)+.003; f.add(f.cap(P(t), P(u), r(t), r(u), .36), .045)
    for i in range(16): t = .02+.05*i; u = t+.05; P = lambda t: (.02+.47*t, -.032+.12*t*t, -.030+.12*t+.22*t**1.7); r = lambda t: .070*(1-t)**.75+.002; f.cut(f.cap(P(t), P(u), r(t), r(u), .42), .018)
    base, deep, tip = (np.array(col(c)) for c in ("eab592", "c4715a", "f0a488"))
    def c(p): d = np.exp(-((p[:, 1]+.005-.10*p[:, 0]**2)/.022)**2)[:, None]*(p[:, 0] > .0)[:, None]; k = np.clip(p[:, 0]/.5, 0, 1)[:, None]; return (base*(1-k)+tip*k)*(1-.5*d)+deep*.5*d
    o = f.mesh("Ear", c); place(o, (.270, -.005, .01), (0, 0, 14));
    if m < 0: place(o, scale=(-1, 1, 1))
def eyes():
    for m in (-1, 1):
        cx, cy, cz = EYE[0]*m, EYE[1], EYE[2]; look = V(.20, -1, .02).normalized(); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=360, v_segments=260, radius=ER)
        def c(p, n):
            a = math.degrees(p.normalized().angle(look))
            if a < 13: return col("081020")
            if a < 29: k = (a-13)/16; return mix(mix("1b3f9c", "6fc4ff", k*1.1 if k < .8 else .88), "4f9bf5", max(0, -p.normalized().z*2.2) if k < .9 else 0)
            if a < 32.5: return col("14235a")
            return mix("fbf6ee", "b9b3bf", max(0, min(1, (p.z/ER-.12)*1.5)))
        o = new_obj("Eye", bm, c); dress(o, "eye"); place(o, (cx, cy, cz))
        g = look*ER*1.0+V(-.022, 0, .026); g = g.normalized()*ER*1.01; dab = ball(.018, (cx+g.x, cy+g.y, cz+g.z), "ffffff", (1, .5, 1.15), 2); dab.data.materials.clear(); dab.data.materials.append(mat("glow_window")); mat("glow_window").node_tree.nodes  # a light dab
        for up in (1, -1):          # a dark lash line on the upper lid, a soft one below
            pts = []; tl = math.radians(LID[3])*m
            for i in range(29):
                t = -1+2*i/28; u, w = LID[0]*t*.985, up*LID[1]*math.sqrt(max(0, 1-t*t))*.97; x, z = u*math.cos(tl)-w*math.sin(tl), LID[2]+u*math.sin(tl)+w*math.cos(tl); R = ER*(1.085 if up > 0 else 1.05); pts.append((cx+x, cy-math.sqrt(max(.0001, R*R-x*x-z*z)), cz+z))
            dress(tube(pts, [(.0125 if up > 0 else .0045)*(1-.72*abs(-1+2*i/28)**3) for i in range(29)], "35190f" if up > 0 else "9c5c45", 8), "hair")
        b = [(m*.040, -.392, .124), (m*.098, -.384, .146), (m*.165, -.340, .172), (m*.225, -.276, .172), (m*.270, -.208, .142)]; dress(tube(curve(b, 20), [.024*(1-(i/19)**2.4)+.004 if i > 1 else .017 for i in range(20)], lambda c, n: mix("9c6420", "d99b38", max(0, n.z)), 9), "hair")
def curve(p, n):
    """a smooth line through points"""
    p = [Vector(q) for q in p]; q = [2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]; out = []
    for i in range(n):
        t = i/(n-1)*(len(p)-1); k = min(int(t), len(p)-2); t -= k; a, b, c, d = q[k:k+4]; out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out
GOLDEN = ("8a5414", "c98a26", "efbf4e", "ffe493")
def lock(pts, w, thick=.45, seed=0, n=30, face=None, shade=0.0, tipw=.0):
    """One lock of hair: a flat swept band with three carved grooves, thin at both ends. face = direction its broad side looks."""
    C = curve(pts, n); m = 26; bm = bmesh.new(); la = bm.verts.layers.float_color.new("Col"); rings = []; R = random.Random(seed); sh = R.uniform(-.10, .10)+shade; ph = R.uniform(0, 6); mid = sum(C, V(0, 0, 0))/n
    for i, p in enumerate(C):
        t = i/(n-1); d = (C[min(i+1, n-1)]-C[max(i-1, 0)]).normalized(); f = Vector(face) if face else V(p.x*1.2, p.y-.05, (p.z-.1)*.8); f = (f-d*f.dot(d)).normalized(); s = d.cross(f).normalized(); ww = w*(min(1, (t+.08)/.25)**.6)*(1-max(0, (t-.45)/.55)**1.8*(1-tipw))+.002; r = []
        for k in range(m):
            a = 2*math.pi*k/m; c, q = math.cos(a), math.sin(a); g = 1-.24*max(0, q)*(math.sin(c*5.2+ph+t*.8)**4) if q > 0 else 1; r.append(bm.verts.new(p+s*(c*ww)+f*(q*ww*thick*g)))
        rings.append(r)
    for a, b in zip(rings, rings[1:]):
        for k in range(m): j = (k+1) % m; bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("Lock"); cs = [np.array(col(x)) for x in GOLDEN]
    for i, r in enumerate(rings):
        t = i/(n-1)
        for k, v in enumerate(r):
            a = 2*math.pi*k/m; u = .52+sh+.26*math.sin(t*3.0+.4)-.20*t+(.17*math.cos(math.cos(a)*10.4+2*ph) if math.sin(a) > 0 else -.25); u = max(0, min(.999, u))*3; j = int(u); x = cs[j]*(1-(u-j))+cs[j+1]*(u-j); v[la] = (*x, 1)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free(); me.materials.append(paint("hair")); o = bpy.data.objects.new("Lock", me); bpy.context.scene.collection.objects.link(o); return o
def hair():
    f = Field((-.50, -.50, -.45), (.50, .62, .66), .011); f.add(f.ell((0, .075, .165), (.372, .425, .405)), .01); f.add(f.cap((0, .26, .0), (0, .30, -.6), .27, .22), .15); f.cut(f.ell((0, -.44, -.14), (.31, .44, .40)), .04); f.d = np.maximum(f.d, -(f.z+.42))
    dark, lite = np.array(col("8f5a18")), np.array(col("d49a34")); f.mesh("Cap", lambda p: dark+(lite-dark)*np.clip((p[:, 2]+.1)*1.2, 0, 1)[:, None], "hair")
    R = random.Random(5); top = lambda x, y: .165+.415*math.sqrt(max(0, 1-(x/.38)**2-((y-.075)/.435)**2))
    for j in range(11):       # combed back over the head from the circlet, broad and full
        x0 = -.265+.053*j; x1 = x0*1.35; y0 = -.345+1.55*x0*x0; pts = []
        for t in (0, .16, .38, .66, 1.0): x = x0+(x1-x0)*t; y = y0+(.44-y0)*t; pts.append((x, y-.010*(t < .05), (top(min(.35, abs(x)), y)+.026+.034*math.sin(math.pi*min(1, t*1.4))*(1+.5*(j % 2))) if t > 0 else .262+.35*x0*x0))
        lock(pts, .058+.006*(j % 2), .62, 20*j+3, 30, shade=(.14, -.02, .06)[j % 3], tipw=.5)
    for m in (-1, 1):       # the long locks: from the temple behind the cheek, over the armour
        L = [((.215, -.250, .32), (.318, -.185, .14), (.335, -.190, -.12), (.292, -.275, -.42), (.292, -.425, -.72), (.318, -.480, -1.04), .078), ((.270, -.150, .34), (.385, -.06, .12), (.420, -.07, -.16), (.405, -.18, -.48), (.415, -.365, -.80), (.445, -.430, -1.14), .092), ((.30, .02, .34), (.42, .09, .1), (.47, .10, -.25), (.50, .04, -.6), (.55, -.02, -1.0), .10)]
        for j, q in enumerate(L): *p, w = q; lock([(m*a, b, c) for a, b, c in p], w, .55, 100+j*7+m, 40, face=(m*(.35+.28*j), -1+.2*j, .10), shade=.06-.08*j)
        lock([(m*.18, -.320, .27), (m*.255, -.285, .15), (m*.285, -.280, -.03), (m*.262, -.315, -.20), (m*.285, -.340, -.36)], .036, .6, 300+m, 30, face=(m*.4, -1, .1), shade=.16)      # a thin loose strand by the cheek
def circlet():
    n = 72; pts = []
    for i in range(n+1): a = 2*math.pi*i/n; s, c = math.sin(a), math.cos(a); fr = max(0, c); pts.append(V(.368*s, .065-.424*c, .268-.052*fr**6+.020*(1-c)/2))
    for w, th, z, k, c in ((.034, .016, 0, "silver", ("dfe6f2", "9aa7bf")), (.0075, .026, .034, "gold", ("ffd76a", "c98a26")), (.0075, .026, -.034, "gold", ("ffd76a", "c98a26"))):
        bm = bmesh.new(); R = []
        for p in pts[:-1]:
            o = V(p.x, p.y-.065, 0).normalized(); R.append([bm.verts.new(p+o*(a*th)+V(0, 0, z+b*w)) for a, b in ((0, -1), (.75, -1), (1, -.72), (1, .72), (.75, 1), (0, 1))])
        for i in range(n):
            a, b = R[i], R[(i+1) % n]
            for j in range(5): bm.faces.new((a[j], b[j], b[j+1], a[j+1]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); dress(new_obj("Band", bm, lambda p, nn, c=c: mix(c[1], c[0], max(0, min(1, .55+nn.z)))), k)
    def leaf(poly, at, rot, k, c, th=.022):
        o = prism(poly, th, (0, 0, 0), c, bevel=.007); place(o, at, rot); return dress(o, k)
    for m in (-1, 1):       # two silver wings rising from the stone
        for q, r, l in ((0, 62, .150), (1, 38, .120), (2, 14, .090)): leaf([(0, -.013), (l*.5, -.024), (l, .004), (l*.55, .020), (0, .013)] if m > 0 else [(0, .013), (-l*.55, .020), (-l, .004), (-l*.5, -.024), (0, -.013)], (m*.020, -.382+.012*q, .232+.006*q), (4, -m*r, m*(9+3*q)), "silver", "e9eef8")
    gem((0, -.388, .222), .052, .072);
def gem(at, w, h, c=("9fe0ff", "2f7df0", "123a9c"), ringc="gold", rot=(0, 0, 0), sides=6):
    P = lambda k, y: [(k*w*math.cos(2*math.pi*(i+.5)/sides+math.pi/2+math.pi/sides), y, k*h*math.sin(2*math.pi*(i+.5)/sides+math.pi/2+math.pi/sides)) for i in range(sides)]
    def body(rings, color, k):
        bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rings]
        for a, b in zip(R, R[1:]):
            for i in range(sides): j = (i+1) % sides; bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = new_obj("Gem", bm, color, smooth=False); dress(o, k); return place(o, at, rot)
    body([P(1.34, .02), P(1.34, -.010), P(1.20, -.022), P(1.0, -.018)], lambda p, n: mix("a86e18", "ffd970", max(0, min(1, .5+.6*n.z-.4*n.x))), ringc); body([P(1.03, -.010), P(.62, -.040)], lambda p, n: mix(mix(c[1], c[2], max(0, -n.z)), c[0], max(0, n.z*.9-n.x*.5)), "gem")
def armour():
    """Collar, breastplate and shoulders: white plates with gold rims, seen only in the lower third of the picture."""
    wh = lambda p, n: mix(mix("b7c3dc", "fbf8f1", max(0, min(1, .55+.6*n.z-.25*n.x))), "fbf8f1", .25); gl = lambda c, n: mix("a86e18", "ffd970", max(0, min(1, .5+.6*n.z)))
    def shell(rows, c, k, close=False):
        bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rows]; n = len(R[0])
        for a, b in zip(R, R[1:]):
            for i in range(n if close else n-1): j = (i+1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return dress(new_obj("Plate", bm, c), k)
    N = 48       # collar: open in front, higher at the back
    def ringc(r, z, dip=.0): return [(r*1.05*math.sin(a), .09-r*math.cos(a), z-dip*max(0, math.cos(a))**3) for a in (2*math.pi*i/N for i in range(N))]
    shell([ringc(.215, -.60, .10), ringc(.255, -.555, .13), ringc(.268, -.56, .13), ringc(.285, -.70, .10), ringc(.36, -.82, .05)], wh, "white", True); dress(tube([V(*p) for p in ringc(.262, -.556, .13)]+[V(*ringc(.262, -.556, .13)[0])], .017, lambda c, n: mix("b07820", "ffdc78", max(0, min(1, .5+.7*n.z))), 10), "gold")
    def plate(NU, NV, at, look, k="white"):
        """A thick plate worked like metal: at(u, v, h) gives the place h above its base, look(u, v) -> (height, colour, metal). Every step in height is a small bevel."""
        bm = bmesh.new(); la = bm.loops.layers.float_color.new("Col"); G = [[None]*(NU+1) for _ in range(NV+1)]; mats = {}; C = {}
        for j in range(NV+1):
            for i in range(NU+1): u, v = i/NU, j/NV; q = look(u, v); G[j][i] = p = bm.verts.new(at(u, v, q[0])); C[p] = col(q[1])
        for j in range(NV):
            for i in range(NU):
                f = bm.faces.new((G[j][i], G[j][i+1], G[j+1][i+1], G[j+1][i])); m = look((i+.5)/NU, (j+.5)/NV)[2]; f.smooth = True; f.material_index = mats.setdefault(m, len(mats))
                for l in f.loops: l[la] = (*C[l.vert], 1)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("Plate"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("Plate", me); bpy.context.scene.collection.objects.link(o)
        for m in mats: me.materials.append(paint(m))
        return o
    st = lambda d, w=.010: max(0, min(1, .5+d/(2*w)))          # a soft step: 0 outside, 1 inside
    def chest(u, v):
        x = (u-.5)*2; ax = abs(x); w = .150+.030*math.cos(v*3.1)+.07*max(0, v-.5); d = ax-w/1.0          # d: beside the blue field that runs down the middle
        if d < 0: k = st(-d-.016, .008); n = 0; return -.004*k, mix("2a55b8", "183482", v), "cloth"
        if d < .034: return .022*st(min(d, .034-d), .009)+.008, "f0bc48", "gold"
        e = v-(.50+.16*ax-.10*math.sin(ax*3.0))          # a second, lower plate begins under the first
        h = .034*st(-e, .014); g = -e
        if 0 < g < .034: return h+.016*st(min(g, .034-g), .008), "f0bc48", "gold"
        q = min(abs(d-.085), abs(g-.080) if g > 0 else abs(-g-.05)); h -= .010*(1-st(q-.006, .005))*(ax < .80)          # an engraved line that follows both edges
        return h, "fbf8f1" if q > .006 or ax >= .80 else "c3cbe0", "white"
    def torso(u, v, h):
        a = (u-.5)*3.3; z = -.70-.90*v; r = .235+.42*math.sin(min(1, v/.42)*math.pi/2)**.8-.17*max(0, (v-.42)/.58)**1.4; k = max(0, 1-abs(a)/.9); x = (r+h)*1.06*math.sin(a); y = .17-(r*.72+.075*math.sin(min(1, v/.5)*math.pi/2)+h)*math.cos(a)-.030*k**2; return x, y, z
    plate(620, 380, torso, chest)
    for m in (-1, 1):
        for q, (cx, cz, r, tilt) in enumerate(((.62, -.985, .315, 24), (.72, -1.125, .300, 38), (.79, -1.265, .275, 50))):       # three plates a shoulder, the upper one on top
            def dome(u, v, h, r=r): el = math.radians(88-94*v); R = r+h; a = 2*math.pi*u; return R*1.12*math.cos(el)*math.cos(a), R*math.cos(el)*math.sin(a), R*.92*math.sin(el)
            def look(u, v, q=q, m=m):
                a = 2*math.pi*u; g = 1-v
                if g < .075: return .030*st(min(g+.02, .075-g), .02)+.004, "f0bc48", "gold"          # rim
                if q == 0:
                    c = math.cos(a)*math.cos(math.radians(88-94*v)); b = .115*(1-.25*v)          # a gold band from the neck side over the crown
                    if abs(c) < b*.62: return .020, "2f62c8", "cloth"
                    if abs(c) < b: return .028*st(min(abs(c)-b*.62, b-abs(c)), .010)+.012, "f0bc48", "gold"
                    e = min(abs(g-.155), abs(abs(c)-b-.07))
                else: e = abs(g-.155)
                return -.010*(1-st(e-.012, .008)), "fbf8f1" if e > .012 else "c3cbe0", "white"
            place(plate(420, 180, dome, look), (m*cx, .08-.03*q, cz), (0, m*tilt, 0))
        dress(tube([V(m*.80, .06, -1.1), V(m*.86, .04, -1.5), V(m*.88, .0, -2.0)], [.17, .165, .15], "24489c", 20), "cloth")
        gem((m*.425, -.345, -.985), .058, .066, rot=(-8, 0, m*24))
    gem((0, -.355, -.905), .070, .094, rot=(-14, 0, 0))
    rows = []          # the cloak: behind the shoulders, in slow folds
    for j in range(40): v = j/39; rows.append([((.30+.72*v**.5)*(-1+2*i/120), .34+.10*v+(.02+.05*v)*math.sin(i*.42+1.5*v), -.60-1.5*v-.10*(-1+2*i/120)**2) for i in range(121)])
    shell(rows, lambda p, n: mix("16307e", "2f62c8", max(0, min(1, .5-.5*n.x))), "cloth")
def spear(x=-1.02, y=-.16):
    """His staff: a blade of blue crystal rising from a star of silver and gold, as on the little figure."""
    gd = lambda p, n: mix("a86e18", "ffd970", max(0, min(1, .5+.55*n.z-.35*n.x))); sv = lambda p, n: mix("8894b4", "f4f7ff", max(0, min(1, .5+.5*n.z-.45*n.x)))
    dress(tube([V(x, y, -2.0), V(x, y, .30)], .034, lambda c, n: mix("1c3a86", "4a7fe0", max(0, min(1, .5-.6*n.x))), 14), "white")
    for z, h, w in ((-.62, .05, .052), (-.52, .02, .044), (.16, .16, .056), (.29, .04, .072)): dress(tube([V(x, y, z-h*.5), V(x, y, z-h*.3), V(x, y, z+h*.3), V(x, y, z+h*.5)], [w*.8, w, w, w*.8], gd, 14), "gold")
    for i in range(8):          # eight rays round the stone
        a = math.pi*i/4+math.pi/8*0; l = .225 if i % 2 == 0 else .135; w = .034; d = V(math.cos(a), 0, math.sin(a)); q = V(-d.z, 0, d.x); c = V(x, y, .40); bm = bmesh.new(); tip, l1, l2, f, b = (bm.verts.new(c+v) for v in (d*l, d*.05+q*w, d*.05-q*w, d*.06+V(0, -.045, 0), d*.06+V(0, .045, 0)))
        for t in ((tip, l1, f), (tip, f, l2), (tip, l2, b), (tip, b, l1)): bm.faces.new(t)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); dress(new_obj("Ray", bm, gd if i % 2 else sv, smooth=False), "gold" if i % 2 else "silver")
    gem((x, y-.055, .40), .058, .072)
    rows = [(.50, .030, .022), (.60, .092, .036), (.72, .078, .032), (1.14, 0, 0)]; bm = bmesh.new(); R = [[bm.verts.new((x+a, y+b, z)) for a, b in ((-w, 0), (0, -t), (w, 0), (0, t))] if w else [bm.verts.new((x, y, z))] for z, w, t in rows]
    for a, b in zip(R, R[1:]):
        for i in range(4): j = (i+1) % 4; bm.faces.new((a[i], a[j], b[j], b[i]) if len(b) > 1 else (a[i], a[j], b[0]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); dress(new_obj("Blade", bm, lambda p, n: mix("2f74e6", "d8f2ff", max(0, min(1, .45-.55*n.x+.25*n.z))), smooth=False), "gem")
def bust(hero=False):
    """hero = the big picture beside the title: head, shoulders and spear. Else the head for the portrait."""
    reset(); random.seed(1); skin(); ear(1); ear(-1); eyes(); hair(); circlet(); was = set(bpy.data.objects); armour(); [place(o, (0, 0, .12)) for o in bpy.data.objects if o not in was]; head = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    turn = Matrix.Rotation(math.radians(17), 4, "Z") @ Matrix.Rotation(math.radians(3), 4, "X")
    for o in head: o.data.transform(turn)
    if hero: spear()
    s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.samples = int(next((a[6:] for a in sys.argv if a.startswith("--spp=")), "64")); s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.render.film_transparent = True; s.view_settings.view_transform = "Standard"; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
    try:
        p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "CUDA"; p.get_devices()
        for d in p.devices: d.use = d.type == "CUDA"
        s.cycles.device = "GPU"
    except Exception as e: print("NOTE cpu", e)
    s.render.resolution_x, s.render.resolution_y = (1000, 1000) if hero else (720, 720); w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (*lin("9fb6e6"), 1); b.inputs[1].default_value = .62
    m = mat("glow_window"); q = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); q.inputs["Emission Color"].default_value = (1, 1, 1, 1); q.inputs["Base Color"].default_value = (1, 1, 1, 1)
    def sun(d, e, c, a): l = bpy.data.lights.new("l", "SUN"); l.energy = e; l.color = c; l.angle = a; o = bpy.data.objects.new("_s", l); o.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(o)
    sun((.50, .72, -.55), 3.3, (1, .90, .74), .12); sun((-.9, -.45, -.05), .30, (.62, .76, 1), .35); sun((-.3, .8, .25), .35, (1, .75, .6), .6)      # warm key from the upper left, cool edge from the right behind, a little bounce
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 2.62 if hero else 1.72; o = bpy.data.objects.new("_c", c); d = V(0, -math.cos(.05), math.sin(.05)); o.location = V(-.04 if hero else 0, 0, -.11 if hero else -.06)+d*20; o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(o); s.camera = o
    s.render.filepath = OUT.replace("bust", "hero") if hero else OUT; bpy.ops.render.render(write_still=True); print("OK", "hero" if hero else "bust", flush=True)
if __name__ == "__main__": bust("--hero" in sys.argv)
