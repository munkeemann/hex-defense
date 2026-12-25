"""Creatures: goblin, orc, wolf_rider, troll, lich, worker, marshal.   python art/build.py units.py --only=orc [--film] [--icons]
Rigid parts on a small rig: legs (and some arms) are solved with two-bone IK and baked at 30 fps, so planted feet never slide.
All face +Y; the creature's right hand is +X. Rotation +x leans back / swings a limb forward."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from kit import _studio
R_, D_ = math.radians, math.degrees
ARGS = sys.argv[sys.argv.index("--")+1:] if "--" in sys.argv else []
# ------------------------------------------------------------------ shapes
def mk(bm, color, kind="vc", bevel=0, pal=None, seg=1):
    """pal: colours picked by the face int layer 'c'."""
    if bevel: 
        bm.normal_update(); es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .5]
        if es: bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=seg, profile=.6, affect="EDGES", clamp_overlap=True)
    bm.normal_update(); lay = bm.faces.layers.int.get("c"); me = bpy.data.meshes.new("m"); la = bm.loops.layers.float_color.new("Col")
    for f in bm.faces:
        c = pal[min(f[lay], len(pal)-1)] if pal else color
        c = c(f.calc_center_median(), f.normal) if callable(c) else col(c)
        for l in f.loops: l[la] = (*c[:3], 1)
        f.smooth = True
    bm.to_mesh(me); bm.free(); me.materials.append(mat(kind)); o = bpy.data.objects.new("m", me); bpy.context.scene.collection.objects.link(o); return o
def edge(base, light, t=.93):
    """bevels and thin sides catch the light: worn, crafted plate edges"""
    b, l = col(base), col(light); return lambda c, n: l if max(abs(n.x), abs(n.y), abs(n.z)) < t else b
def bx(size, loc, color, rot=(0,0,0), bevel=.012, taper=1.0, kind="vc", shift=(0,0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); tx, ty = taper if isinstance(taper, tuple) else (taper, taper)
    for v in bm.verts:
        up = v.co.z > 0; v.co = Vector((v.co.x*size[0]*(tx if up else 1)+(shift[0] if up else 0), v.co.y*size[1]*(ty if up else 1)+(shift[1] if up else 0), (v.co.z+.5)*size[2]))
    return place(mk(bm, color, kind, bevel), loc, rot)
def sp(v, p): return math.copysign(abs(v)**p, v)
def loft(secs, color, sides=10, kind="vc", axis="z", sq=2.0, ridge=False, loc=(0,0,0), rot=(0,0,0), pal=None):
    """sections (pos, rx, ry | (front, back), cx, cy). axis z: rings lie flat; axis y: rings stand (ry = (up, down)). 10+ sides = smooth, 8 or 6 = faceted plate."""
    spin = .5 if sides % 4 == 0 else 0
    if ridge: spin = .5-spin
    bm = bmesh.new(); lay = bm.faces.layers.int.new("c"); rings = []
    for s in secs:
        p, rx, ry = s[:3]; cx = s[3] if len(s) > 3 else 0; cy = s[4] if len(s) > 4 else 0; f, b = ry if isinstance(ry, tuple) else (ry, ry); ring = []
        for i in range(sides):
            a = 2*math.pi*(i+spin)/sides; x = rx*sp(math.cos(a), 2/sq)+cx; q = sp(math.sin(a), 2/sq); y = (f if q > 0 else b)*q+cy
            ring.append(bm.verts.new((x, y, p) if axis == "z" else ((x, p, y) if axis == "y" else (p, x, y))))
        rings.append(ring)
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(sides): j = (i+1) % sides; bm.faces.new((a[i], a[j], b[j], b[i]))[lay] = k
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])[lay] = len(rings)-2
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=5e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return place(mk(bm, color, kind, 0, pal), loc, rot)
def stack(outline, rings, pal, kind="vc", loc=(0,0,0), rot=(0,0,0), bend=0, scale=1):
    """outline in XZ, scaled per ring [(scale, y)] going forward (+Y): shields, blades, buckles, gems, ears. pal = [back cap, segments..., front cap]"""
    bm = bmesh.new(); lay = bm.faces.layers.int.new("c"); rs = []; n = len(outline); pal = pal if isinstance(pal, list) else [pal]
    for r in rings: s, y = r[:2]; ox, oz = r[2] if len(r) > 2 else (0, 0); rs.append([bm.verts.new((x*s+ox, y-bend*(x*s)**2, z*s+oz)) for x, z in outline])
    bm.faces.new(rs[0])[lay] = 0
    for k, (a, b) in enumerate(zip(rs, rs[1:])):
        for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))[lay] = k+1
    bm.faces.new(rs[-1])[lay] = len(rs)
    if abs(rings[-1][0]) < .03 or abs(rings[0][0]) < .03: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-3)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return place(mk(bm, None, kind, 0, pal), loc, rot, scale)
def sheet(f, nu, nv, thick, color, inner=None, kind="vc"):
    """cloth: f(u, v) -> point; v runs down. color / inner may be functions (u, v)."""
    bm = bmesh.new(); la = []; lay = bm.faces.layers.int.new("c"); pal = []
    def cl(c, u, v): pal.append(c(u, v) if callable(c) else c); return len(pal)-1
    P = [[Vector(f(i/nu, j/nv)) for i in range(nu+1)] for j in range(nv+1)]; A = []; B = []
    for j in range(nv+1):
        ra = []; rb = []
        for i in range(nu+1):
            du = P[j][min(i+1, nu)]-P[j][max(i-1, 0)]; dv = P[min(j+1, nv)][i]-P[max(j-1, 0)][i]; n = du.cross(dv); n = n.normalized() if n.length > 1e-9 else Vector((0,1,0))
            ra.append(bm.verts.new(P[j][i]+n*thick/2)); rb.append(bm.verts.new(P[j][i]-n*thick/2))
        A.append(ra); B.append(rb)
    for j in range(nv):
        for i in range(nu):
            u, v = (i+.5)/nu, (j+.5)/nv
            bm.faces.new((A[j][i], A[j+1][i], A[j+1][i+1], A[j][i+1]))[lay] = cl(inner or color, u, v); bm.faces.new((B[j][i], B[j][i+1], B[j+1][i+1], B[j+1][i]))[lay] = cl(color, u, v)
    e, e0, es_ = cl(color, .5, .99), cl(color, .5, .01), cl(color, .01, .5)
    for i in range(nu):
        for j in (0, nv): bm.faces.new((A[j][i], A[j][i+1], B[j][i+1], B[j][i]))[lay] = e if j else e0
    for j in range(nv):
        for i in (0, nu): bm.faces.new((A[j][i], A[j+1][i], B[j+1][i], B[j][i]))[lay] = es_
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return mk(bm, None, kind, 0, pal)
def spike(a, b, r, color, sides=5, kind="vc"):
    a, b = Vector(a), Vector(b); q = (b-a).to_track_quat("Z", "Y"); bm = bmesh.new(); t = bm.verts.new(b); R = [bm.verts.new(a+q @ Vector((r*math.cos(2*math.pi*(i+.5)/sides), r*math.sin(2*math.pi*(i+.5)/sides), 0))) for i in range(sides)]
    for i in range(sides): bm.faces.new((R[i], R[(i+1) % sides], t))
    bm.faces.new(R[::-1]); return mk(bm, color, kind)
_tube = tube
def tube(points, radii, color="wood", sides=8, kind="vc"):
    """kit tube with real points where the radius is 0"""
    o = _tube(points, radii, color, sides, kind)
    if hasattr(radii, "__len__") and 0 in radii: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0042); bm.to_mesh(o.data); bm.free()
    return o
def loop(c, rx, rz, r, color, n=8, sides=4, rot=(0,0,0), kind="vc"):
    """a ring standing in XZ (rope coils, buckles, earrings)"""
    bm = bmesh.new(); rs = []
    for i in range(n):
        a = 2*math.pi*i/n; d = Vector((math.cos(a), 0, math.sin(a))); p = Vector((rx*d.x, 0, rz*d.z)); rs.append([bm.verts.new(p+(d*math.cos(b)+Vector((0,1,0))*math.sin(b))*r) for b in (2*math.pi*(k+.5)/sides for k in range(sides))])
    for i in range(n):
        a, b = rs[i], rs[(i+1) % n]
        for k in range(sides): bm.faces.new((a[k], a[(k+1) % sides], b[(k+1) % sides], b[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return place(mk(bm, color, kind), c, rot)
def grp(os_, loc=(0,0,0), rot=(0,0,0), scale=1.0): return [place(o, loc, rot, scale) for o in os_]
def mir(o): return copy(o, scale=(-1,1,1))
def both(*os_): return [q for o in os_ for q in (o, mir(o))]
def rivets(pts, r=.009, color="steel", d=(0,1,0)):
    q = Vector(d).to_track_quat("Z", "Y").to_euler(); return [place(lathe([(r,0),(r*.6,r*.7)], (0,0,0), color, 4, bevel=0, kind="metal"), p, [D_(a) for a in q]) for p in pts]
def hexo(r, rz=None, sq=False): return [(r*math.cos(R_(60*i+(30 if sq else 0))), (rz or r)*math.sin(R_(60*i+(30 if sq else 0)))) for i in range(6)]
def eye(x, y, z, w, h, kind, yaw=20):
    o = [(-w/2,-.05*h),(-w*.25,-.5*h),(w*.25,-.5*h),(w/2,0),(w*.46,.5*h)]; s = 1 if x > 0 else -1
    e = stack(o, [(1,-.01),(1,.004),(.6,.009)], ["fff"*2], kind)
    if s < 0: place(e, scale=(-1,1,1))
    return place(e, (x,y,z), (0,0,-yaw*s))
def fist(s, color, rot=(0,0,0), loc=(0,0,0), side=1, kind="vc", dark=None):
    """gripping a shaft that runs along Y through the origin; the arm comes from +Z"""
    dark = dark or color; f = [bx((1.05*s,1.25*s,.95*s), (0,0,-.35*s), color, bevel=.2*s, taper=(.85,.9), kind=kind)]
    for i in range(4): f.append(bx((1.12*s,.27*s,.62*s), (.03*s*side,(-.47+.315*i)*s,-.74*s), color if i % 2 else dark, bevel=0, kind=kind, taper=(1,.92)))
    f.append(bx((.34*s,.75*s,.36*s), (-.42*s*side,.42*s,-.18*s), color, (0,0,14*side), 0, (.8,.8), kind)); return grp(f, loc, rot)
def skirt(z0, z1, r0, r1, n, rows, jag, fold, color, inner=None, a0=0, a1=360, sy=1.0, seed=1, thick=.012, bow=1.2, trim=None):
    """ragged cloth around Z: alternating folds, torn hem. angle 90 = front"""
    R = random.Random(seed); z = [R.uniform(-jag, jag) for _ in range(n+1)]
    if a1-a0 >= 359: z[n] = z[0]
    def f(u, v):
        i = round(u*n); a = R_(a0+(a1-a0)*u); r = (r0+(r1-r0)*v**bow)*(1+fold*v*(1 if i % 2 else -1)); return (r*math.cos(a), sy*r*math.sin(a), z0+(z1+z[i]-z0)*v)
    def c(u, v): 
        i = int(u*n)
        if trim and a1-a0 < 359 and i in (0, n-1): return trim
        return mix(color, "black", .22) if i % 2 else col(color)
    return sheet(f, n, rows, thick, c, inner)
def dome(r, h, color, sides=10, rim="iron", kind="metal", th=.02, flat=1.0):
    """pauldron / knee cop / cap: a shell with a raised rim, opening down"""
    return loft([(-th*.5,r*1.08,r*1.08*flat),(th,r*1.10,r*1.10*flat),(th*1.4,r,r*flat),(h*.45,r*.90,r*.9*flat),(h*.8,r*.58,r*.58*flat),(h,r*.12,r*.12*flat)], None, sides, kind, pal=[rim,rim,color,color,color])
# ------------------------------------------------------------------ rig
def ang(v): return math.atan2(v[1], v[0])
def Rx(a): return Matrix.Rotation(a, 3, "X")
def eul(m, prev=None): e = m.to_euler("XYZ", prev) if prev else m.to_euler("XYZ"); return e
class Rig:
    """parts: name -> (object, parent name | None, pivot). ThighR/ShinR/FootR (and L) get foot IK, ArmR/ForeR (and L) hand IK. Lengths in model units; S scales to game units."""
    most = 12          # parts of one creature; the Tide Admiral stands on his ray and has more (art/admiral.py)
    def __init__(s, S, parts, ball=.08, heel=.05, knee=-1, legs="RL"):
        s.S = S; s.vz = {}; s.over = 0; s.root = empty("Root"); s.o = {}; s.par = {}; s.piv = {}; s.ball = ball; s.heel = heel; s.kn = knee if isinstance(knee, dict) else {k: knee for k in legs}; s.legs = legs
        for n, (o, p, at) in parts.items():
            o.name = n; o.data.name = n; place(o, scale=S); pivot(o, Vector(at)*S); s.o[n] = o; s.par[n] = p; s.piv[n] = Vector(at)
            parent(o, s.o[p] if p else s.root)
        s.rest = {n: s.piv[n]-(s.piv[s.par[n]] if s.par[n] else Vector()) for n in s.o}
        assert len(s.o) <= s.most, len(s.o)
        for q in [q for q in bpy.context.scene.objects if q.type == "MESH" and q not in s.o.values()]: bpy.data.objects.remove(q)   # mirrored originals
    def m(s, P, n):
        M = s.m(P, s.par[n]) if s.par[n] else Matrix(); q = P.get(n, {})
        return M @ Matrix.Translation(s.rest[n]+Vector(q.get("loc", (0,0,0)))) @ Euler([R_(a) for a in q.get("rot", (0,0,0))]).to_matrix().to_4x4()
    def leg(s, P, k, dx, dy, dz, pitch, yaw=0):
        T, H, F = "Thigh"+k, "Shin"+k, "Foot"+k; foot = F in s.o; ank = s.piv[F] if foot else s.piv.get("ank"+k)
        a = ank.z if foot else 0; ph = R_(pitch); off = Vector((0,0,0))
        if foot:
            c = Vector((0, s.ball if pitch < 0 else -s.heel, -a)); off = c-Rx(ph) @ c
        tgt = ank+Vector((dx,dy,dz))+off; par = s.par[T]; M = s.m(P, par) if par else Matrix(); hip = s.rest[T]; d = M.inverted() @ tgt-hip
        b = math.atan2(-d.x, -d.z); t2 = Vector((d.y, -math.hypot(d.x, d.z))); kv = s.piv[H]-s.piv[T]; av = ank-s.piv[H]; kv = Vector((kv.y,kv.z)); av = Vector((av.y,av.z)); L = min(t2.length, (kv.length+av.length)*.998); s.over = max(s.over, t2.length-L); L = max(L, abs(kv.length-av.length)*1.02)
        g = s.kn[k]*math.acos(max(-1, min(1, (L*L-kv.length_squared-av.length_squared)/(2*kv.length*av.length)))); ka = g-(ang(av)-ang(kv)); ka = (ka+math.pi) % (2*math.pi)-math.pi
        c, q = math.cos(ka), math.sin(ka); e = kv+Vector((av.x*c-av.y*q, av.x*q+av.y*c)); al = ang(t2)-ang(e); al = (al+math.pi) % (2*math.pi)-math.pi
        P[T] = {"rot": (D_(al), D_(b), 0)}; P[H] = {"rot": (D_(ka), 0, 0)}
        if foot: W = s.m(P, H).to_3x3(); P[F] = {"rot": [D_(x) for x in eul(W.inverted() @ (Matrix.Rotation(R_(yaw), 3, "Z") @ Rx(ph)))]}
    def hand(s, P, k, tgt, pole):
        """two-bone arm to a world point (model units); pole: where the elbow points"""
        A, F = "Arm"+k, "Fore"+k; M = s.m(P, s.par[A]); d = M.inverted() @ Vector(tgt)-s.rest[A]; pole = M.to_3x3().inverted() @ Vector(pole); kv = s.piv[F]-s.piv[A]; av = s.hp[k]-s.piv[F]
        L = min(d.length, (kv.length+av.length)*.995); best = None
        lo, hi = -.2, 2.7   # bend about x until the length fits
        for _ in range(30):
            mid = (lo+hi)/2; v = kv+Rx(mid) @ av
            if v.length > L: lo = mid
            else: hi = mid
        v = kv+Rx(lo) @ av
        def basis(a, b): x = a.normalized(); y = (b-x*b.dot(x)).normalized(); return Matrix((x, y, x.cross(y))).transposed()
        W = basis(d, pole) @ basis(v, kv).transposed(); P[A] = {"rot": [D_(x) for x in eul(W)]}; P[F] = {"rot": (D_(lo), 0, 0)}
    def world_rot(s, P, n, rot):
        """gives part n a fixed world orientation"""
        W = s.m(P, s.par[n]).to_3x3(); P.setdefault(n, {})["rot"] = [D_(x) for x in eul(W.inverted() @ Euler([R_(a) for a in rot]).to_matrix())]
    def low(s, P, names):
        z = 9
        for n in names:
            M = s.m(P, n); r = M.row[2]; q = s.vz.setdefault(n, [v.co/s.S for v in s.o[n].data.vertices]); z = min(z, min(r[0]*v.x+r[1]*v.y+r[2]*v.z for v in q)+r[3])
        return z
    def settle(s, P, core, arms):
        """death poses: nothing sinks into the ground. Lifts the core, then swings each arm the shortest way out."""
        z = s.low(P, core) if core else 0
        if z < 0: r = core[0]; P[r]["loc"] = tuple(Vector(P[r].get("loc", (0,0,0)))+Vector((0,0,-z)))
        for a, kids in arms.items():
            r0 = P.get(a, {}).get("rot", (0,0,0)); P.setdefault(a, {})
            for k in range(0, 120):
                done = False
                for sg in (1, -1):
                    P[a]["rot"] = (r0[0]+sg*k*1.5, r0[1], r0[2])
                    if s.low(P, [a]+kids) > -.012: done = True; break
                if done: break
    def bake(s, name, T, fn):
        n = round(T*FPS); keys = {o: {} for o in s.o.values()}; prev = {}
        for i in range(n+1):
            t = i/FPS; P = fn(t)
            st = P.pop("settle", None)
            if st: s.settle(P, *st)
            for k, (lo, ro) in P.pop("world", {}).items():   # free of its parent (a thrown rider)
                for _ in range(2):
                    L = s.m(P, s.par[k]).inverted() @ Matrix.Translation(lo) @ Euler([R_(a) for a in ro]).to_matrix().to_4x4(); P[k] = {"loc": tuple(L.translation-s.rest[k]), "rot": [D_(a) for a in L.to_euler("XYZ")]}
                    z = s.low(P, [k])
                    if z >= 0: break
                    lo = (lo[0], lo[1], lo[2]-z)
            feet = P.pop("feet", {}); core = next(iter(s.o))
            for _ in range(14):   # the hips come down until every leg reaches its foothold: planted feet never skate
                s.over = 0
                for k, f in feet.items(): s.leg(P, k, *f)
                if s.over < 2e-4 or st: break
                l = P[core].get("loc", (0,0,0)); P[core]["loc"] = (l[0], l[1], l[2]-s.over*1.1)
            for k, f in feet.items():
                s.leg(P, k, *f)
                if st or "Foot"+k not in s.o:
                    for _ in range(3):
                        z = s.low(P, [q for q in ("Thigh"+k,"Shin"+k,"Foot"+k) if q in s.o])
                        if z < -.004: f = (f[0], f[1], f[2]-z*1.1, *f[3:]); s.leg(P, k, *f)
            for k, f in P.pop("hands", {}).items(): s.hand(P, k, *f)
            for k, f in P.pop("grip", {}).items():   # other hand on the shaft held by the right hand
                M = s.m(P, "ForeR"); s.hand(P, k, M @ (s.hp["R"]-s.piv["ForeR"]+s.shaft*f[0]), f[1])
            for k, f in P.pop("fix", {}).items(): s.world_rot(P, k, f)
            for nm, o in s.o.items():
                q = P.get(nm, {}); r = Euler([R_(a) for a in q.get("rot", (0,0,0))])
                if nm in prev: r.make_compatible(prev[nm])
                prev[nm] = r; ch = keys[o]; ch.setdefault("rot", []).append((t, [D_(a) for a in r])); ch.setdefault("loc", []).append((t, Vector(q.get("loc", (0,0,0)))*s.S))
                if "scale" in q or "scale" in ch: ch.setdefault("scale", []).append((t, q.get("scale", 1.0)))
        for ch in keys.values():
            if all(Vector(v).length < 1e-6 for _, v in ch["loc"]): ch["loc"] = ch["loc"][:1]
            if all(Vector(v).length < 1e-4 for _, v in ch["rot"]): ch["rot"] = ch["rot"][:1]
        clip(name, T, keys)
def K(t, *ks):
    """keys (time, value, ease): s smooth, i accelerate, o decelerate, l linear, b overshoot"""
    if t <= ks[0][0]: return ks[0][1]
    for a, b in zip(ks, ks[1:]):
        if t <= b[0]+1e-6:
            u = (t-a[0])/(b[0]-a[0]); e = b[2] if len(b) > 2 else "s"
            u = u*u*(3-2*u) if e == "s" else u**2.4 if e == "i" else 1-(1-u)**2.4 if e == "o" else u if e == "l" else 1+2.7*(u-1)**3+1.7*(u-1)**2
            return a[1]+(b[1]-a[1])*u if not hasattr(a[1], "__len__") else tuple(p+(q-p)*u for p, q in zip(a[1], b[1]))
    return ks[-1][1]
def sm(u): u = max(0, min(1, u)); return u*u*(3-2*u)
def step(q, s, D, lift, toe=14, heel=-38, spread=0, up=None):
    """foot path for phase q (0 = heel strike): exact ground speed while planted. -> (dx, dy, dz, pitch)"""
    q %= 1; h = D*s/2
    if q < s: u = q/s; return (spread, h-2*h*u, 0, toe*(1-sm(u/.18)) if u < .5 else heel*sm((u-.58)/.42)**1.2)
    w = (q-s)/(1-s); e = sm(w)*.65+w*.35; pi = heel*1.25 if up is None else up
    return (spread, -h+2*h*e, lift*math.sin(math.pi*min(1, w*1.08) if w < .926 else math.pi)**.9 if w < .92 else lift*.0, K(w, (0,heel),(.3,pi),(.85,toe),(1,toe)))
def walk(T, D, s, base, bob, sway=.02, lean=-6, roll=3, hyaw=8, byaw=14, arm=24, lift=.05, extra=None, late=.06, spread=0, toe=14, heel=-38, dy=0):
    def fn(t):
        p = (t/T) % 1; c = math.cos(2*math.pi*p); sn = math.sin(2*math.pi*p); w = 2*math.pi; bb = -math.cos(2*w*(p-late))
        P = {"Hips": {"loc": (sway*math.sin(w*(p-.02)), dy, base+bob*bb), "rot": (lean*.35, -roll*math.sin(w*p), hyaw*c)},
             "Body": {"rot": (lean*.65+1.6*math.cos(2*w*(p-.12)), roll*1.3*math.sin(w*(p-.04)), -(hyaw+byaw)*math.cos(w*(p-.03)))},
             "Head": {"rot": (-lean*.8-2.5*math.cos(2*w*(p-.2)), -roll*.6*sn, byaw*.9*math.cos(w*(p-.05)))},
             "ArmR": {"rot": (-arm*math.cos(w*(p-.05)), 0, 0)}, "ArmL": {"rot": (arm*math.cos(w*(p-.05)), 0, 0)}, "ForeR": {"rot": (arm*.4-arm*.35*math.cos(w*(p-.12)), 0, 0)},
             "feet": {"R": step(p, s, D, lift, toe, heel, spread), "L": step(p+.5, s, D, lift, toe, heel, -spread)}}
        if extra: extra(P, p)
        return P
    return fn
# ------------------------------------------------------------------ pictures
def sheet_render(name, cells, cols, H, W=None, px=230, fast=True):
    """one render of many poses: cells = [(clip, t, yaw, pitch, zoom)]. fast = Workbench (flat colours, for motion), else Eevee."""
    s = bpy.context.scene; ms = [o for o in s.objects if o.type == "MESH"]; cps = []; W = W or H*1.25; Hc = H*1.3; rows = -(-len(cells)//cols); g = lathe([(H*.42,-.02),(H*.45,0)], (0,0,0), "grass", 6, bevel=0)
    for i, (cl, t, yaw, pit, z) in enumerate(cells):
        pose(cl, t); bpy.context.view_layer.update()
        at = Vector(((i % cols-(cols-1)/2)*W, 0, ((rows-1)/2-i//cols)*Hc)); M = Matrix.Translation(at) @ Matrix.Rotation(R_(pit), 4, "X") @ Matrix.Rotation(R_(-yaw), 4, "Z") @ Matrix.Scale(z, 4) @ Matrix.Translation((0,0,-H*.5))
        for o in ms+[g]:
            c = bpy.data.objects.new("_f", o.data); c.matrix_world = M @ (o.matrix_world if o is not g else Matrix()); s.collection.objects.link(c); cps.append(c)
    pose(None)
    for o in ms+[g]: o.hide_render = True; o.data.color_attributes.active_color_index = 0; o.data.color_attributes.render_color_index = 0
    made = _studio((int(cols*W/H*px), int(rows*Hc/H*px)), False)
    if fast:
        s.render.engine = "BLENDER_WORKBENCH"; d = s.display.shading; d.light = "STUDIO"; d.color_type = "VERTEX"; d.show_shadows = False; d.show_cavity = True; s.display.render_aa = "5"
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = max(cols*W, rows*Hc); o = bpy.data.objects.new("_c", c); o.location = (0,-30,0); o.rotation_euler = (math.pi/2,0,0); s.collection.objects.link(o); made.append(o); s.camera = o
    s.render.filepath = os.path.join(SHOTS, name+".png"); bpy.ops.render.render(write_still=True)
    for m_ in made+cps+[g]: bpy.data.objects.remove(m_)
    for o in ms: o.hide_render = False
def finish(name, H, clips, head, hw, S=1.0, yaw=208, icon_pose=None, res=256, ip=12, gap=None):
    """shade, export, pictures. clips: [(name, seconds)]; head: icon target; hw: icon frame height.  --film motion sheet, --look beauty sheet, --icons"""
    bpy.context.view_layer.update(); zs = [o.matrix_world @ v.co for o in bpy.context.scene.objects if o.type == "MESH" for v in o.data.vertices]
    print("NOTE %s height=%.2f width=%.2f length=%.2f objects=%d" % (name, max(v.z for v in zs), max(v.x for v in zs)-min(v.x for v in zs), max(v.y for v in zs)-min(v.y for v in zs), sum(o.type == "MESH" for o in bpy.context.scene.objects)))
    print("NOTE   " + " ".join("%s=%d" % (o.name, sum(len(p.vertices)-2 for p in o.data.polygons)) for o in bpy.context.scene.objects if o.type == "MESH"))
    shade_all(ao=.5, reach=.5*H, angle=44, ground=True); export("units", name); c0 = clips[0][0]
    if "--film" in ARGS:
        cells = []
        for c, T in clips:
            for yaw_, pit in ((90,4),(215,30)): cells += [(c, T*i/(8 if c in ("walk","idle","work") else 7), yaw_, pit, 1) for i in range(8)]
        sheet_render(name+"_film", cells, 8, H, gap)
    for m in bpy.data.materials:   # pictures only: keep the glow colours readable (the game has its own glow materials)
        if m.name.startswith("glow_"): next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .85
    if "--look" in ARGS:
        c1 = clips[1]; sheet_render(name+"_look", [(c0,0,205,16,1),(c0,0,180,4,1),(c0,0,90,6,1),(c0,0,330,48,1),(c0,0,215,48,1),(c0,0,205,50,.4),(c1[0],.27 if name != "marshal" else .5,215,20,1),(c1[0],.4,205,20,1)], 4, H, gap, 330, False)
    if "--icons" in ARGS:
        pose(*(icon_pose or (c0, 0))); shot("icon_"+name, head, hw/.6, yaw, ip, (res,res), True, folder=os.path.join(ASSETS, "icons"))
    pose(None)
# ------------------------------------------------------------------ heads
def orc_head(skin="orc", dark="orc_dark", kind="glow_eye", hair="black", band="red"):
    """neck at the origin, .24 tall, faces +Y"""
    ear = [(0,-.03),(.05,-.035),(.12,.02),(.155,.075),(.09,.055),(.03,.045),(0,.03)]
    return [loft([(-.03,.055,(.07,.045)),(-.012,.088,(.125,.06)),(.03,.106,(.135,.08)),(.075,.100,(.115,.10)),(.12,.094,(.098,.115)),(.17,.090,(.092,.115)),(.212,.066,(.062,.085)),(.232,.025,.035)], skin, 10, sq=2.3),
        bx((.125,.05,.04), (0,.112,-.008), skin, (-8,0,0), .014, (.92,.8)), bx((.108,.03,.013), (0,.128,.036), "3b2420", bevel=0),
        *both(tube([(.043,.135,.030),(.055,.160,.055),(.052,.160,.098)], [.015,.013,0], "bone", 5), spike((.018,.146,.03),(.018,.15,.052),.007,"bone",4)),
        bx((.058,.055,.052), (0,.112,.052), dark, (0,0,0), .012, (.5,.55), shift=(0,-.012)),
        *both(bx((.088,.05,.034), (.043,.092,.122), dark, (8,-15,-16), .011, (.9,.7)), eye(.043,.103,.109,.046,.026,kind,22), stack(ear, [(1,-.012),(1,.006),(.62,.002,(.022,.004))], [skin,skin,dark,mix(dark,"red",.35)], loc=(.082,-.02,.085), rot=(0,-12,-28)), bx((.03,.05,.045), (.083,.05,.045), skin, (0,0,-35), .012)),
        loft([(.215,.034,.034,0,-.03),(.246,.028,.028,0,-.034)], band, 8), tube([(0,-.034,.24),(0,-.045,.285),(0,-.095,.31),(0,-.145,.27),(0,-.155,.19)], [.024,.044,.046,.034,0], hair, 7),
        loop((-.135,-.045,.065), .016, .018, .005, "gold", 6, 4, (0,0,60), "metal")]
# ------------------------------------------------------------------ orc
BLK, BLE = "3a3c48", "838a9b"
def cleaver(s=1.0):
    """grip along +Y through the origin, edge down"""
    o = [(-.035,.0),(.02,-.045),(.10,-.075),(.22,-.085),(.33,-.055),(.375,.025),(.30,.045),(.0,.045)]
    b = stack(o, [(1,-.013),(1.0,.013)], ["98a2b2","c9d2de","98a2b2"], "metal"); e = stack([(.03,-.050),(.10,-.077),(.22,-.087),(.33,-.057),(.32,-.036),(.22,-.058),(.10,-.050)], [(1,-.015),(1,.015)], ["dfe6ef"]*3, "metal")
    os_ = grp([b, e], rot=(0,0,90)); os_ = grp(os_, (0,.10,.0))
    return grp(os_+[tube([(0,-.10,0),(0,.075,0)], .017, "leather_dark", 6), bx((.035,.03,.10), (0,.075,-.05), "gold_dark", kind="metal"), bx((.045,.04,.045), (0,-.115,-.022), "gold_dark", kind="metal")], scale=s)
def orc():
    reset(); G, D = "orc", "orc_dark"; E = edge(BLK, BLE)
    tab = [(-.055,0),(.055,0),(.068,-.15),(.036,-.205),(.005,-.165),(-.03,-.215),(-.068,-.15)]
    hips = [loft([(.31,.10,.085),(.37,.142,.105),(.45,.138,.10)], "leather_dark", 10), loft([(.415,.155,.122),(.42,.163,.128),(.47,.163,.128),(.475,.155,.122)], "leather", 12),
        stack(hexo(.045,.04), [(1,0),(1,.018),(.7,.026),(.55,.018),(.3,.03)], ["steel","steel","steel","iron","brass","brass"], "metal", (0,.12,.445)),
        stack(tab, [(1,0),(1,.016)], ["red_dark","red_dark","red"], loc=(0,.112,.43), rot=(6,0,0)), stack(tab, [(1,0),(1,.016)], ["red_dark"], loc=(0,-.115,.43), rot=(6,0,180)),
        stack([(-.055,0),(.055,0),(.058,-.03),(-.058,-.03)], [(1,0),(1,.02)], ["gold_dark"], "metal", (0,.126,.27), (6,0,0)),
        *both(bx((.03,.17,.15), (.158,0,.295), E, (0,-14,0), .014, (1,.82), "metal"), bx((.036,.13,.05), (.172,0,.40), E, (0,-14,0), .012, 1, "metal"))]
    body = [loft([(.42,.120,.092),(.50,.142,.115),(.58,.185,(.150,.125)),(.655,.205,(.155,.14)),(.70,.185,(.125,.125)),(.735,.115,.095)], BLK, 10, "metal", sq=2.3),
        loft([(.455,.150,.118),(.462,.158,.126),(.500,.166,.134),(.508,.155,.124)], None, 10, "metal", sq=2.3, pal=[BLE,BLK,BLE]), loft([(.510,.158,.130),(.517,.170,.140),(.555,.182,.152),(.563,.17,.14)], None, 10, "metal", sq=2.3, pal=[BLE,BLK,BLE]),
        # breastplate: two raised plates with a bright rim and a centre ridge
        stack([(-.165,.055),(-.11,.09),(0,.075),(.11,.09),(.165,.055),(.155,-.03),(.06,-.075),(0,-.095),(-.06,-.075),(-.155,-.03)], [(1,0),(1,.022),(.90,.030),(.5,.046),(.08,.056)], ["iron",BLE,BLE,BLK,"454856","454856"], "metal", (0,.142,.635), bend=1.6),
        loft([(.70,.128,.115),(.712,.142,.128),(.752,.115,.105),(.762,.105,.095)], None, 10, "metal", pal=[BLE,BLK,BLE], sq=2.2),
        tube([(0,.0,.70),(0,.02,.79)], [.075,.068], D, 8), *rivets([(-.125,.150,.685),(.125,.150,.685)], .011),
        bx((.10,.05,.13), (0,-.135,.58), "iron", (8,0,0), .015, .8, "metal")]
    head = grp(orc_head(), (0,.03,.745), scale=1.12)
    def pauld(big):
        p = [dome(.098, .10, BLK, 8, BLE, th=.022), loft([(-.055,.080,.086),(-.05,.092,.098),(.0,.094,.100)], None, 8, "metal", pal=[BLE,BLK])]
        p.append(lathe([(.030,0),(.026,.018),(.018,.03),(0,.10)], (0,0,.082), "b9c1cd", 6, bevel=0, kind="metal")); return p
    armR = [*grp(pauld(1), (.02,0,-.012), (0,24,0)), tube([(0,0,.0),(.022,-.008,-.08),(.030,-.018,-.16)], [.06,.066,.052], G, 8)]; armR = grp(armR, (.215,0,.685))
    fore = [tube([(0,0,0),(.004,.015,-.05),(.004,.035,-.13)], [.052,.055,.042], G, 8), loft([(-.142,.050,.050),(-.135,.054,.054),(-.05,.066,.066),(-.03,.074,.074),(-.018,.064,.064)], None, 8, "metal", loc=(.004,.018,0), rot=(14,0,0), pal=[BLE,BLK,BLK,BLE])]
    hand = [*fist(.062, G, dark=D), *cleaver(1.0)]; fore += grp(hand, (.006,.05,-.185), (-32,0,0)); fore = grp(fore, (.245,-.018,.525))
    # shield arm: one piece, forearm across, shield facing forward and out
    so = [(0,.215),(.135,.165),(.145,-.06),(.0,-.255),(-.145,-.06),(-.135,.165)]
    sh = [stack(so, [(.96,-.012),(1,0),(1,.022),(.94,.032),(.86,.032),(.85,.018),(.45,.026),(.3,.030)], ["leather_dark","iron",BLE,BLE,"9aa2b0","iron_dark","red","c4362d","c4362d"], "metal", bend=1.3),
        lathe([(.052,0),(.052,.012),(.034,.034),(.012,.045),(0,.09)], (0,.024,.02), "b9c1cd", 8, (-90,0,0), 0, "metal"),
        *[bx((.012,.012,.27 if i else .30), (x,.012-1.3*x*x,-.13), "red_dark", bevel=0) for i, x in enumerate((-.075,.075))],
        *rivets([(0,.034,.195),(.122,.012,.150),(-.122,.012,.150),(.13,.012,-.055),(-.13,.012,-.055),(0,.034,-.232)], .012)]
    armL = [*grp(pauld(1), (-.02,0,-.012), (0,-24,0)), tube([(0,0,0),(-.028,0,-.08),(-.042,.01,-.15)], [.06,.066,.052], G, 8), tube([(-.042,.0,-.145),(-.035,.08,-.165),(-.015,.145,-.16)], [.052,.054,.044], G, 8),
        loft([(.03,.066,.066),(.04,.072,.072),(.12,.058,.058),(.13,.05,.05)], None, 8, "metal", "y", loc=(-.04,.0,-.155), rot=(0,0,-10), pal=[BLE,BLK,BLE]), *grp(sh, (-.075,.185,-.13), (4,0,30))]; armL = grp(armL, (-.215,0,.685))
    th = [tube([(0,0,.02),(.006,.012,-.08),(.004,.018,-.17)], [.082,.082,.062], "4a3a34", 8), stack([(-.05,.05),(.05,.05),(.056,-.03),(0,-.06),(-.056,-.03)], [(1,0),(1,.016),(.7,.026)], [BLK,BLE,BLE,BLK], "metal", (.012,.066,-.075), (-6,0,0), 2)]; th = grp(th, (.092,0,.375))
    shn = [loft([(-.165,.046,.050,0,-.01),(-.155,.054,.058,0,-.01),(-.06,.064,.070,0,.0),(-.01,.060,.066,0,.004),(.012,.05,.055,0,.004)], None, 8, "metal", pal=[BLE,BLK,BLK,BLE], ridge=False),
        stack([(-.045,.02),(0,.06),(.045,.02),(.04,-.03),(0,-.055),(-.04,-.03)], [(1,0),(1,.016),(.5,.034)], [BLK,BLE,BLE,"9aa2b0"], "metal", (0,.052,.012), bend=3), bx((.02,.02,.10), (0,.064,-.135), BLE, (-6,0,0), .006, .8, "metal")]; shn = grp(shn, (.098,.018,.205))
    ft = [loft([(-.075,.040,.042,0,.042),(-.03,.054,.052,0,.052),(.04,.062,.046,0,.046),(.10,.056,.034,0,.034),(.145,.028,.018,0,.018)], None, 8, "metal", "y", sq=3, pal=[BLK,BLK,BLK,"6d7484"]), bx((.12,.026,.05), (0,.045,.05), BLE, (-14,0,0), .01, (.7,1), "metal"), bx((.108,.022,.036), (0,.088,.036), BLE, (-18,0,0), .008, (.7,1), "metal"), lathe([(.05,0),(.052,.05)], (0,-.012,.05), BLK, 8, bevel=0, kind="metal")]; ft = grp(ft, (.098,.0,0), (0,0,-9))
    legs = {"Thigh": th, "Shin": shn, "Foot": ft}; L = {k: join([mir(o) for o in v], k+"L") for k, v in legs.items()}; Rr = {k: join(v, k+"R") for k, v in legs.items()}
    r = Rig(.95, {"Hips": (join(hips,"Hips"), None, (0,0,.42)), "Body": (join(body,"Body"), "Hips", (0,0,.46)), "Head": (join(head,"Head"), "Body", (0,.02,.745)), "ArmR": (join(armR,"ArmR"), "Body", (.215,0,.685)), "ForeR": (join(fore,"ForeR"), "ArmR", (.245,-.018,.525)), "ArmL": (join(armL,"ArmL"), "Body", (-.215,0,.685)),
        "ThighR": (Rr["Thigh"], "Hips", (.092,0,.375)), "ThighL": (L["Thigh"], "Hips", (-.092,0,.375)), "ShinR": (Rr["Shin"], "ThighR", (.098,.018,.205)), "ShinL": (L["Shin"], "ThighL", (-.098,.018,.205)), "FootR": (Rr["Foot"], "ShinR", (.098,-.01,.065)), "FootL": (L["Foot"], "ShinL", (-.098,-.01,.065))}, ball=.138, heel=.07)
    T, Dd, s = .9, .56, .6
    def ex(P, p):
        w = 2*math.pi; P["ForeR"]["rot"] = (58-8*math.cos(w*(p-.12)), 0, 0); P["ArmR"]["rot"] = (-6-15*math.cos(w*(p-.05)), -7, 0); P["ArmL"]["rot"] = (4+7*math.cos(w*(p-.05)), 5, 0)
    r.bake("walk", T, walk(T, Dd, s, -.028, .016, .022, -9, 3.5, 7, 9, 18, .055, ex, spread=.012, heel=-30)); print("NOTE orc walk speed %.2f" % (Dd*.95/T))
    def atk(t):
        P = {"Hips": {"loc": K(t, (0,(0,0,-.02)),(.24,(.01,-.06,-.035)),(.4,(-.01,.10,-.06),"i"),(.52,(-.01,.10,-.065)),(.8,(0,0,-.02))), "rot": K(t, (0,(-3,0,0)),(.24,(3,0,-14)),(.4,(-8,0,14),"i"),(.52,(-9,0,16)),(.8,(-3,0,0)))},
            "Body": {"rot": K(t, (0,(-5,0,-4)),(.24,(9,-4,-30)),(.4,(-20,3,26),"i"),(.52,(-23,3,30)),(.8,(-5,0,-4)))}, "Head": {"rot": K(t, (0,(7,0,4)),(.24,(-4,0,28)),(.4,(18,0,-24),"i"),(.52,(20,0,-26)),(.8,(7,0,4)))},
            "ArmR": {"rot": K(t, (0,(-6,-7,0)),(.24,(146,-42,-8)),(.29,(152,-42,-8)),(.4,(52,-4,14),"i"),(.5,(26,2,18),"o"),(.8,(-6,-7,0)))}, "ForeR": {"rot": K(t, (0,(58,0,0)),(.24,(82,0,0)),(.31,(80,0,0)),(.4,(6,0,0),"i"),(.52,(14,0,0)),(.8,(58,0,0)))},
            "ArmL": {"rot": K(t, (0,(4,5,0)),(.24,(26,2,10)),(.4,(-20,20,-6),"i"),(.52,(-22,22,-6)),(.8,(4,5,0)))},
            "feet": {"R": K(t, (0,(.012,-.03,0,0)),(.2,(.02,-.09,0,-8)),(.3,(.02,.03,.06,-10)),(.39,(.02,.13,0,6),"i"),(.42,(.02,.13,0,0)),(.6,(.02,.13,0,0)),(.7,(.012,.05,.03,-10)),(.8,(.012,-.03,0,0))), "L": K(t, (0,(-.012,.03,0,0)),(.24,(-.02,.03,0,0)),(.4,(-.02,.03,0,-24)),(.55,(-.02,.03,0,-22)),(.8,(-.012,.03,0,0)))}}
        return P
    r.bake("attack", .8, atk)
    def dth(t):   # hit, knees go, crashes forward and settles
        return {"Hips": {"loc": K(t, (0,(0,0,-.02)),(.14,(0,-.07,-.01),"o"),(.42,(.02,.02,-.21),"i"),(.66,(.02,.10,-.325),"i"),(.74,(.02,.11,-.30),"o"),(.84,(.02,.11,-.325),"i")), "rot": K(t, (0,(-3,0,0)),(.14,(12,0,-10),"o"),(.42,(-10,4,6)),(.66,(-82,6,10),"i"),(.74,(-79,6,10),"o"),(.84,(-84,6,10)))},
            "Body": {"rot": K(t, (0,(-5,0,0)),(.14,(18,4,-16),"o"),(.42,(-14,-5,10)),(.66,(-2,-4,8),"i"),(.74,(3,-4,8)),(.84,(-3,-4,8)))}, "Head": {"rot": K(t, (0,(7,0,0)),(.14,(24,0,10),"o"),(.42,(-24,8,-8)),(.66,(20,20,-20),"i"),(.84,(6,26,-30)))},
            "ArmR": {"rot": K(t, (0,(-6,-7,0)),(.18,(50,-60,0),"o"),(.42,(30,-40,0)),(.68,(10,-72,0),"i"),(.84,(0,-78,0)))}, "ForeR": {"rot": K(t, (0,(58,0,0)),(.18,(30,0,0)),(.68,(10,0,86),"i"),(.84,(6,0,90)))}, "ArmL": {"rot": K(t, (0,(4,5,0)),(.18,(20,44,0),"o"),(.45,(-10,30,0)),(.68,(-18,58,6),"i"),(.84,(-14,62,6)))},
            "settle": (["Hips","Body","Head"], {"ArmR": ["ForeR"], "ArmL": []}),
            "feet": {"R": K(t, (0,(.012,-.03,0,0)),(.42,(.02,-.06,0,-40)),(.68,(.03,-.36,0,-86),"i"),(.84,(.03,-.38,0,-88))), "L": K(t, (0,(-.012,.03,0,0)),(.42,(-.03,-.0,0,-30)),(.68,(-.05,-.32,.0,-84),"i"),(.84,(-.05,-.34,.0,-86)))}}
    r.bake("death", .9, dth)
    finish("orc", .95, [("walk",T),("attack",.8),("death",.9)], (.01,.04,.800), .60)
# ------------------------------------------------------------------ goblin
def goblin():
    reset(); G, D = "goblin", "goblin_dark"; V, VD = "8a5a36", "leather_dark"
    ear = [(0,-.035),(.09,-.055),(.21,-.01),(.335,.10),(.22,.095),(.10,.075),(0,.045)]
    head = [loft([(-.055,.018,(.03,.02),0,.085),(-.035,.055,(.075,.05),0,.05),(.02,.112,(.108,.10),0,.03),(.075,.138,(.118,.13),0,.02),(.13,.136,(.108,.135),0,.012),(.185,.105,(.085,.11),0,.005),(.22,.05,(.045,.055),0,0),(.232,.01,.01)], G, 12, sq=2.1),
        # leather cap with a rim, a crest seam and ear straps
        loft([(.116,.150,(.120,.150),0,.004),(.122,.158,(.129,.158),0,.004),(.146,.155,(.125,.155),0,.004),(.152,.147,(.117,.147),0,.004),(.205,.112,(.092,.120)),(.244,.048,(.044,.054)),(.252,.01,.01)], None, 12, sq=2.1, pal=[VD,VD,VD,V,V,V]),
        tube([(0,.124,.15),(0,.092,.215),(0,0,.258),(0,-.090,.228),(0,-.145,.15)], [.012]*5, VD, 4),
        tube([(0,.105,.082),(0,.175,.070),(0,.222,.022),(0,.218,-.030)], [.034,.036,.026,0], mix(G,"d06a3a",.38), 7), *both(bx((.03,.03,.03), (.024,.135,.040), mix(G,"d06a3a",.25), bevel=0, taper=.6)),
        *both(eye(.058,.130,.080,.066,.046,"glow_eye",22), bx((.10,.045,.032), (.058,.118,.106), D, (10,-17,-20), .010, (.9,.6)), stack(ear, [(1,-.014),(1,.006),(.60,-.004,(.035,.006))], [G,G,D,mix("c9785a",G,.35)], loc=(.115,-.01,.055), rot=(0,-2,-20)), bx((.045,.05,.05), (.088,.075,.012), G, (0,0,-40), .014)),
        stack([(-.072,.028),(-.035,-.012),(.035,-.012),(.072,.028),(.035,.012),(-.035,.012)], [(1,-.02),(1,.004)], ["3a1f1a"], loc=(0,.132,-.008), bend=5), *[spike((x,.132-.9*abs(x)*.5,.004+abs(x)*.25),(x,.138-.9*abs(x)*.5,.026+abs(x)*.2),.009,"bone",4) for x in (-.042,-.014,.014,.042)],
        loop((.292,-.105,.075), .017, .02, .006, "gold", 6, 4, (0,0,60), "metal")]
    head = grp(head, (0,.075,.625), (4,0,0), 1.08)
    body = [loft([(.31,.088,.070,0,-.02),(.38,.100,(.088,.080),0,-.012),(.46,.122,(.095,.095),0,.012),(.535,.135,(.082,.10),0,.035),(.585,.085,.065,0,.06),(.60,.05,.05,0,.07)], None, 10, pal=[V,V,V,V,VD]), tube([(0,.055,.56),(0,.085,.66)], [.052,.05], D, 8),
        stack([(-.04,.05),(.04,.05),(.028,-.05),(0,-.085),(-.028,-.05)], [(1,-.02),(1,.006)], [G], loc=(0,.106,.51), rot=(18,0,0)), *[bx((.075,.008,.010), (0,.119,.47+i*.035), "bone", (18,24*(-1)**i,0), 0) for i in range(3)],
        place(skirt(.60,.525,.095,.165,10,1,.018,.10,VD,sy=.78,seed=4), (0,.045,0))]
    body += [place(loop((0,0,0), .172, .128, .017, c, 12, 5, (90,0,0)), at, (6,52,0)) for c, at in (("cfa65a",(-.004,.012,.475)),("b98f49",(.016,.012,.449)),("d9b56c",(.012,.018,.490)))]
    hips = [loft([(.255,.075,.066,0,-.02),(.30,.098,.082,0,-.02),(.345,.095,.078,0,-.02)], "6b5136", 10), loft([(.315,.106,.090,0,-.02),(.32,.112,.096,0,-.02),(.352,.112,.096,0,-.02),(.356,.104,.088,0,-.02)], VD, 10), bx((.045,.02,.045), (0,.078,.312), "gold", kind="metal", bevel=.008),
        place(skirt(.33,.225,.105,.135,10,1,.03,.09,"7a5a3a",sy=.86,seed=7), (0,-.02,0)), bx((.05,.075,.075), (-.122,.01,.255), V, (0,8,10), .014, .85), bx((.056,.08,.03), (-.124,.01,.305), VD, (0,8,10), .008)]
    armR = [tube([(0,0,.01),(.028,-.028,-.07),(.042,-.052,-.135)], [.042,.040,.032], G, 7), lathe([(.054,-.02),(.058,-.012),(.052,.012),(.03,.04),(0,.045)], (.008,0,.0), V, 8, (0,30,0), 0)]
    armL = [mir(o) for o in armR]; armR = grp(armR, (.145,.035,.545)); armL = grp(armL, (-.145,.035,.545))
    fore = lambda: [tube([(0,0,0),(.004,.03,-.055),(0,.075,-.105)], [.032,.036,.028], G, 7), loft([(-.112,.034,.034),(-.105,.038,.038),(-.045,.046,.046),(-.036,.04,.04)], None, 7, loc=(.002,-.008,.0), rot=(38,0,0), pal=["bone","d8cba8","bone"])]
    sick = [(0,.012),(.07,.018),(.145,.0),(.20,-.055),(.205,-.125),(.165,-.18),(.095,-.20),(.135,-.15),(.150,-.105),(.140,-.06),(.105,-.030),(.05,-.018),(0,-.018)]
    blade = grp([stack(sick, [(1,-.010),(1,.010)], ["c3ccd8","e4eaf2","c3ccd8"], "metal")], (0,.075,.0), (0,0,90)) + [tube([(0,-.085,0),(0,.085,0)], .016, "wood_dark", 6), bx((.04,.028,.044), (0,.078,-.022), "gold_dark", bevel=0, kind="metal"), bx((.036,.02,.036), (0,-.095,-.018), "iron", bevel=0, kind="metal")]
    fR = grp(fore()+grp(fist(.052, G, dark=D)+grp(blade, scale=1.12), (0,.095,-.150), (-12,0,0)), (.187,-.017,.41))
    fL = grp([mir(o) for o in fore()]+grp(fist(.050, G, dark=D, side=-1), (0,.093,-.145), (20,0,0)), (-.187,-.017,.41))
    armL = join(armL+fL, "ArmL")
    th = grp([tube([(0,-.005,.02),(.010,.045,-.06),(.02,.078,-.12)], [.056,.052,.038], "6b5136", 7)], (.062,-.012,.315)); sh = grp([tube([(0,.004,.005),(0,-.03,-.07),(0,-.072,-.14)], [.036,.036,.026], G, 7), loft([(-.145,.031,.031),(-.05,.043,.043),(-.04,.038,.038)], None, 7, rot=(-27,0,0), pal=["d8cba8","bone"])], (.082,.066,.195))
    ft = grp([loft([(-.055,.028,.03,0,.03),(-.01,.036,.045,0,.045),(.05,.05,.032,0,.032),(.085,.052,.022,0,.022),(.095,.045,.012,0,.014)], G, 8, axis="y", sq=2.6), *[bx((.027,.06,.03), (x,.105-abs(x)*.3,0), D if i % 2 else G, (0,0,-x*300), 0, (.8,.7)) for i, x in enumerate((-.034,0,.034))]], (.082,-.0,0), (0,0,-14))
    P = {"Thigh": th, "Shin": sh, "Foot": ft}; L = {k: join([mir(o) for o in v], k+"L") for k, v in P.items()}; Q = {k: join(v, k+"R") for k, v in P.items()}
    S = .70
    r = Rig(S, {"Hips": (join(hips,"Hips"), None, (0,-.02,.32)), "Body": (join(body,"Body"), "Hips", (0,-.02,.345)), "Head": (join(head,"Head"), "Body", (0,.075,.62)), "ArmR": (join(armR,"ArmR"), "Body", (.145,.035,.545)), "ForeR": (join(fR,"ForeR"), "ArmR", (.187,-.017,.41)), "ArmL": (armL, "Body", (-.145,.035,.545)),
        "ThighR": (Q["Thigh"], "Hips", (.062,-.012,.315)), "ThighL": (L["Thigh"], "Hips", (-.062,-.012,.315)), "ShinR": (Q["Shin"], "ThighR", (.082,.066,.195)), "ShinL": (L["Shin"], "ThighL", (-.082,.066,.195)), "FootR": (Q["Foot"], "ShinR", (.082,-.006,.055)), "FootL": (L["Foot"], "ShinL", (-.082,-.006,.055))}, ball=.118, heel=.05)
    T, Dd, s = .5, .80, .46; w = 2*math.pi
    def ex(P, p):
        P["ArmR"]["rot"] = (22-26*math.cos(w*(p-.05)), -26, 0); P["ForeR"]["rot"] = (52-14*math.cos(w*(p-.12)), 0, 0); P["ArmL"]["rot"] = (8+44*math.cos(w*(p-.05)), 16, 0)
        P["Head"]["rot"] = (19-4*math.cos(2*w*(p-.2)), 5*math.sin(w*p), 8*math.cos(w*(p-.05)))
    r.bake("walk", T, walk(T, Dd, s, -.02, .026, .016, -20, 5, 12, 14, 30, .085, ex, late=-.13, heel=-34)); print("NOTE goblin walk speed %.2f" % (Dd*S/T))
    def atk(t):   # coils low, leaps at the target and hooks downward
        return {"Hips": {"loc": K(t, (0,(0,0,-.02)),(.22,(0,-.07,-.085)),(.33,(0,.08,.12),"o"),(.42,(0,.17,-.03),"i"),(.54,(0,.17,-.06)),(.8,(0,0,-.02))), "rot": K(t, (0,(-6,0,0)),(.22,(-14,0,-16)),(.33,(8,0,-10)),(.42,(-14,0,16),"i"),(.54,(-16,0,18)),(.8,(-6,0,0)))},
            "Body": {"rot": K(t, (0,(-12,0,0)),(.22,(-8,0,-28)),(.33,(14,0,-24)),(.42,(-32,0,28),"i"),(.54,(-36,0,30)),(.8,(-12,0,0)))}, "Head": {"rot": K(t, (0,(18,0,0)),(.22,(24,0,30)),(.33,(2,0,24)),(.42,(34,0,-28),"i"),(.54,(38,0,-30)),(.8,(18,0,0)))},
            "ArmR": {"rot": K(t, (0,(0,-26,0)),(.22,(70,-40,0)),(.32,(168,-20,0),"o"),(.42,(58,-6,14),"i"),(.54,(34,0,18),"o"),(.8,(0,-26,0)))}, "ForeR": {"rot": K(t, (0,(42,0,0)),(.22,(80,0,0)),(.32,(62,0,0)),(.42,(8,0,0),"i"),(.8,(42,0,0)))},
            "ArmL": {"rot": K(t, (0,(20,16,0)),(.22,(-40,30,0)),(.33,(70,50,0)),(.42,(-50,46,0),"i"),(.54,(-54,44,0)),(.8,(20,16,0)))},
            "settle": ([], {"ArmR": ["ForeR"]}), "feet": {"R": K(t, (0,(.01,-.02,0,0)),(.22,(.02,-.05,0,-8)),(.33,(.02,.02,.14,-46),"o"),(.42,(.02,.22,0,0),"i"),(.58,(.02,.22,0,0)),(.7,(.01,.08,.05,-14)),(.8,(.01,-.02,0,0))), "L": K(t, (0,(-.01,.02,0,0)),(.22,(-.03,.02,0,-4)),(.33,(-.03,-.02,.10,-60),"o"),(.42,(-.03,.06,0,-30),"i"),(.6,(-.03,.06,0,-26)),(.8,(-.01,.02,0,0)))}}
    r.bake("attack", .8, atk)
    def dth(t):   # knocked off his feet: flips onto his back, bounces, limbs splay
        return {"Hips": {"loc": K(t, (0,(0,0,-.02)),(.20,(0,-.14,.16),"o"),(.44,(0,-.30,-.22),"i"),(.55,(0,-.34,-.13),"o"),(.68,(0,-.37,-.23),"i"),(.9,(0,-.37,-.23))), "rot": K(t, (0,(-6,0,0)),(.20,(46,8,10),"o"),(.44,(92,6,18),"i"),(.55,(80,4,20),"o"),(.68,(94,3,22),"i"),(.9,(94,3,22)))},
            "Body": {"rot": K(t, (0,(-12,0,0)),(.20,(-18,0,6),"o"),(.44,(12,0,0),"i"),(.55,(-6,0,0)),(.68,(10,0,0)),(.9,(10,0,0)))}, "Head": {"rot": K(t, (0,(18,0,0)),(.20,(-26,0,0),"o"),(.44,(20,0,0),"i"),(.55,(-14,10,0)),(.70,(10,28,20)),(.9,(10,32,24)))},
            "ArmR": {"rot": K(t, (0,(0,-26,0)),(.22,(120,-50,0),"o"),(.46,(20,-74,0),"i"),(.9,(6,-80,0)))}, "ForeR": {"rot": K(t, (0,(42,0,0)),(.25,(20,0,30)),(.5,(16,0,84)),(.9,(14,0,88)))}, "ArmL": {"rot": K(t, (0,(20,16,0)),(.22,(130,46,0),"o"),(.46,(40,84,0),"i"),(.9,(20,96,0)))},
            "settle": (["Hips","Body"], {"ArmR": ["ForeR"], "ArmL": []}),
            "feet": {"R": K(t, (0,(.01,-.02,0,0)),(.22,(.03,.10,.22,40),"o"),(.44,(.05,.02,.16,60),"i"),(.55,(.05,-.02,.20,60)),(.68,(.06,-.06,.02,20),"i"),(.9,(.06,-.05,0,10))), "L": K(t, (0,(-.01,.02,0,0)),(.22,(-.05,.12,.16,50),"o"),(.44,(-.08,.04,.20,70),"i"),(.55,(-.09,.03,.16,70)),(.68,(-.10,.02,.03,78),"i"),(.9,(-.10,.02,.02,80)))}}
    r.bake("death", .9, dth)
    finish("goblin", .66, [("walk",T),("attack",.8),("death",.9)], (.005,.10,.490), .52, icon_pose=("walk",.12), yaw=214)
# ------------------------------------------------------------------ worker
def worker():
    reset(); B = "3f7ad6"; K1, K2 = "skin", "skin_dark"; H, HD = "b5652b", "8f4a1e"
    head = [loft([(-.03,.04,(.06,.04),0,.02),(-.01,.082,(.095,.07),0,.015),(.04,.108,(.108,.10),0,.01),(.10,.112,(.108,.115)),(.16,.108,(.10,.118)),(.205,.075,(.07,.085)),(.225,.02,.02)], K1, 12, sq=2.25),
        # beard: a chunky wrapped wedge; hair cap with a swept fringe
        loft([(-.075,.030,(.045,.02),0,.07),(-.045,.075,(.085,.045),0,.045),(.0,.106,(.110,.06),0,.022),(.042,.117,(.112,.05),0,.008),(.075,.118,(.070,.05),0,.004)], None, 10, pal=[HD,H,H,H], sq=2.3), *both(tube([(0,.128,.047),(.030,.131,.046),(.060,.112,.030)], [.013,.015,0], HD, 5)), stack([(-.034,.012),(-.020,-.010),(.020,-.010),(.034,.012)], [(1,-.02),(1,.003)], ["f6efe2"], loc=(0,.124,.022)),
        loft([(.085,.112,(.03,.122),0,-.02),(.13,.122,(.10,.130),0,-.006),(.185,.118,(.112,.126)),(.228,.08,(.085,.09)),(.246,.02,.02)], H, 10, sq=2.2), *[tube([(x0,.075,.185),(x0+.03,.118,.215),(x0+.075,.112,.190),(x0+.10,.085,.150)], [.022,.040,.034,0], c, 6) for x0, c in ((-.085,H),(-.035,"c4743a"),(.012,H))], *[tube([(sx*.10,.02,.13),(sx*.128,.035,.09),(sx*.115,.045,.045)], [.03,.024,0], HD, 5) for sx in (-1,1)], *[tube([(x,-.03,.225),(x*1.2,-.105,.185),(x*1.3,-.140,.10),(x*1.1,-.135,.015)], [.026,.042,.036,0], c, 6) for x, c in ((-.062,H),(.0,"c4743a"),(.062,H))],
        bx((.042,.05,.052), (0,.106,.066), mix(K1,"d9765a",.3), (0,0,0), .014, (.6,.5)), *both(bx((.030,.012,.034), (.042,.103,.094), "f7f3ea", (0,0,-12), 0), bx((.017,.012,.026), (.040,.109,.096), "2b3a5c", (0,0,-12), 0), bx((.05,.02,.014), (.044,.103,.134), HD, (0,-6,-14), 0), loft([(-.026,.012,.02),(0,.018,.028),(.026,.012,.02)], K2, 6, loc=(.115,-.005,.085)))]
    head = grp(head, (0,.01,.665), scale=1.10)
    body = [loft([(.285,.150,.118),(.30,.156,.124),(.40,.128,.102),(.45,.126,.100),(.55,.155,(.120,.112)),(.61,.155,(.10,.11)),(.65,.085,.075)], None, 10, pal=["e9d9a8",B,B,B,B,B], sq=2.3), tube([(0,0,.62),(0,.01,.69)], [.06,.058], K1, 8), loft([(.632,.098,.09),(.638,.105,.097),(.665,.090,.082),(.67,.08,.075)], "e9d9a8", 10),
        loft([(.405,.140,.114),(.41,.146,.120),(.450,.146,.120),(.455,.138,.112)], "leather_dark", 10), bx((.05,.02,.05), (0,.112,.405), "gold", bevel=.008, kind="metal"), stack([(-.075,.0),(.075,0),(.085,-.15),(-.085,-.15)], [(1,0),(1,.014)], ["leather","leather","9a6a42"], loc=(0,.108,.41), rot=(9,0,0)),
        *[sheet(lambda u, v, x=x: (x*(1+.25*v)+(u-.5)*.036, .010+K(v, (0,.098),(.55,.090),(.8,.105),(1,.03)), .425+.215*v), 1, 5, .014, "leather") for x in (-.066,.066)], bx((.055,.085,.08), (-.155,.0,.33), "leather", (0,0,0), .014, .9), bx((.06,.09,.03), (-.156,.0,.385), "leather_dark", bevel=.008), bx((.03,.03,.10), (.150,-.03,.30), "wood_light", (0,-10,0), 0)]
    arm = [tube([(0,0,.01),(.022,-.010,-.06),(.035,-.022,-.115)], [.060,.062,.054], B, 8), loft([(-.135,.058,.058),(-.13,.064,.064),(-.095,.066,.066),(-.09,.056,.056)], "f0ece0", 8, loc=(.012,-.018,0), rot=(0,-12,0))]
    fore = [tube([(0,0,.0),(.004,.022,-.05),(.004,.062,-.095)], [.044,.044,.034], K1, 8), loft([(-.10,.040,.040),(-.09,.045,.045),(-.065,.046,.046),(-.06,.04,.04)], "leather", 8, loc=(.004,-.002,0), rot=(36,0,0))]
    pick = [tube([(0,-.12,0),(0,.42,0)], [.017,.020], "wood_light", 6), tube([(0,.395,.21),(0,.415,.12),(0,.42,0),(0,.41,-.12),(0,.375,-.215)], [0,.022,.032,.022,0], "aeb9c8", 5, "metal"), bx((.055,.06,.075), (0,.42,-.037), "iron", bevel=.01, kind="metal"), bx((.042,.02,.042), (0,-.125,-.021), "iron", bevel=0, kind="metal")]
    P0, E0, H0 = (.162,0,.595), (.200,-.024,.468), (.204,.05,.348)
    armR = grp([copy(o) for o in arm], P0); armL = grp([mir(o) for o in arm], (-P0[0],0,P0[2])); hl = (0, H0[1]-E0[1], H0[2]-E0[2])
    foreL = grp([mir(o) for o in fore]+grp(fist(.050, K1, dark=K2, side=-1), hl), (-E0[0],E0[1],E0[2])); foreR = grp(fore+grp(fist(.050, K1, dark=K2)+pick, hl), E0)
    for o in arm: bpy.data.objects.remove(o)
    th = grp([tube([(0,0,.03),(.004,.008,-.07),(.004,.012,-.13)], [.072,.066,.054], "6b4d36", 8)], (.072,0,.33)); sh = grp([tube([(0,0,.01),(0,-.008,-.06)], [.054,.052], "6b4d36", 8), loft([(-.135,.046,.050,0,-.008),(-.055,.058,.060,0,-.004),(-.05,.066,.068,0,-.004),(-.02,.066,.068,0,-.002),(-.015,.055,.057)], None, 8, pal=["leather","leather_dark","9a6a42","9a6a42"])], (.076,.012,.20))
    ft = grp([loft([(-.065,.038,.045,0,.045),(-.02,.050,.050,0,.050),(.04,.056,.042,0,.042),(.09,.050,.034,0,.034),(.115,.03,.022,0,.022)], "leather", 8, axis="y", sq=3), bx((.105,.185,.018), (0,.022,-.001), "leather_dark", bevel=0)], (.076,-.0,0), (0,0,-8))
    PP = {"Thigh": th, "Shin": sh, "Foot": ft}; L = {k: join([mir(o) for o in v], k+"L") for k, v in PP.items()}; Q = {k: join(v, k+"R") for k, v in PP.items()}; S = .655
    r = Rig(S, {"Body": (join(body,"Body"), None, (0,0,.36)), "Head": (join(head,"Head"), "Body", (0,.005,.665)), "ArmR": (join(armR,"ArmR"), "Body", P0), "ForeR": (join(foreR,"ForeR"), "ArmR", E0), "ArmL": (join(armL,"ArmL"), "Body", (-P0[0],0,P0[2])), "ForeL": (join(foreL,"ForeL"), "ArmL", (-E0[0],E0[1],E0[2])),
        "ThighR": (Q["Thigh"], "Body", (.072,0,.33)), "ThighL": (L["Thigh"], "Body", (-.072,0,.33)), "ShinR": (Q["Shin"], "ThighR", (.076,.012,.20)), "ShinL": (L["Shin"], "ThighL", (-.076,.012,.20)), "FootR": (Q["Foot"], "ShinR", (.076,-.004,.065)), "FootL": (L["Foot"], "ShinL", (-.076,-.004,.065))}, ball=.105, heel=.06)
    r.hp = {"R": Vector(H0), "L": Vector((-H0[0],H0[1],H0[2]))}; r.shaft = Vector((0,1,0)); w = 2*math.pi; pole = (-1,-.7,-.5)
    def idle(t):   # pick on the shoulder, weight shifts, a look around
        p = t/2.4; b = math.sin(w*p); q = math.sin(w*p-.7)
        return {"Body": {"loc": (.010*math.sin(w*p),0,-.012+.005*b), "rot": (1+1.2*b, 1.4*math.sin(w*p), 2*q)}, "Head": {"rot": (1-1.5*q, -2*math.sin(w*p), K(t,(0,0),(.4,0),(.8,20),(1.4,20),(1.9,-10),(2.4,0)))}, "ArmR": {"rot": (18+1.5*q, -12, 0)}, "ForeR": {"rot": (110+2*b, 0, 0)}, "ArmL": {"rot": (3*q, 12+1.5*b, 0)}, "ForeL": {"rot": (22+3*q, 0, 0)}, "feet": {"R": (.02,-.03,0,0,-8), "L": (-.02,.03,0,0,8)}}
    r.bake("idle", 2.4, idle)
    T, Dd, s = .72, .60, .58
    base = walk(T, Dd, s, -.02, .018, .016, -7, 3, 7, 10, 22, .06, heel=-32)
    def wk(t):
        P = base(t); h = P.pop("Hips"); bd = P["Body"]["rot"]; P["Body"] = {"loc": h["loc"], "rot": (h["rot"][0]+bd[0]*.8, h["rot"][1], h["rot"][2]*.3+bd[2]*.3)}
        c = math.cos(w*(t/T-.05)); P["ArmR"] = {"rot": (14-8*c,-10,0)}; P["ForeR"] = {"rot": (108-6*c,0,0)}; P["ArmL"] = {"rot": (30*c,8,0)}; P["ForeL"] = {"rot": (26+14*c,0,0)}; return P
    r.bake("walk", T, wk); print("NOTE worker walk speed %.2f" % (Dd*S/T))
    def work(t):   # both hands: lift, hang, drive it down, jolt, pull free
        return {"Body": {"loc": K(t, (0,(0,.05,-.055)),(.12,(0,.045,-.045)),(.46,(0,-.02,.0)),(.56,(0,-.022,.0)),(.76,(0,.05,-.06),"i"),(.84,(0,.045,-.048),"o"),(1.0,(0,.05,-.055))), "rot": K(t, (0,(-29,0,6)),(.12,(-24,0,4)),(.46,(13,0,-16)),(.56,(14,0,-17)),(.76,(-32,0,8),"i"),(.84,(-27,0,6),"o"),(1.0,(-29,0,6)))},
            "Head": {"rot": K(t, (0,(12,0,-4)),(.46,(-8,0,14)),(.56,(-8,0,14)),(.76,(14,0,-6),"i"),(1.0,(12,0,-4)))},
            "ArmR": {"rot": K(t, (0,(34,0,22)),(.14,(44,-4,20)),(.46,(136,-16,8)),(.56,(141,-16,8)),(.76,(35,0,22),"i"),(.84,(40,0,22),"o"),(1.0,(34,0,22)))}, "ForeR": {"rot": K(t, (0,(6,0,0)),(.14,(18,0,0)),(.40,(56,0,0)),(.58,(60,0,0)),(.76,(2,0,0),"i"),(.84,(9,0,0),"o"),(1.0,(6,0,0)))},
            "grip": {"L": (K(t, (0,.11),(.14,.13),(.46,.22),(.56,.22),(.76,.10,"i"),(1.0,.11)), pole)}, "feet": {"R": (.03,-.10,0,K(t,(0,-16),(.46,0),(.56,0),(.76,-20,"i"),(1.0,-16)),-14), "L": (-.03,.09,0,0,10)}}
    r.bake("work", 1.0, work)
    finish("worker", .64, [("idle",2.4),("walk",T),("work",1.0)], (.0,.01,.505), .40, icon_pose=("idle",0))
# ------------------------------------------------------------------ troll
def troll():
    reset(); G, D = "troll", "troll_dark"; LT = "a9b3b4"; ST = "iron"; E = edge("50535f","9aa1b0"); PL = "50535f"; PE = "9aa1b0"
    ear = [(0,-.03),(.06,-.035),(.13,.01),(.17,.06),(.10,.055),(.03,.045),(0,.03)]
    head = [loft([(-.05,.07,(.10,.05),0,.02),(-.03,.105,(.150,.07),0,.02),(.02,.125,(.150,.09),0,.015),(.07,.110,(.115,.11)),(.12,.100,(.098,.12)),(.17,.092,(.088,.115)),(.21,.066,(.06,.085)),(.23,.02,.03)], G, 12, sq=2.3),
        bx((.165,.065,.05), (0,.118,-.028), LT, (-10,0,0), .018, (.9,.75)), bx((.135,.03,.014), (0,.145,.024), "2f2226", bevel=0), *both(tube([(.056,.150,.012),(.078,.178,.045),(.070,.178,.108)], [.020,.018,0], "bone", 6), spike((.022,.166,.015),(.022,.170,.042),.009,"bone",4)),
        tube([(0,.095,.125),(0,.150,.088),(0,.160,.066)], [.026,.038,.030], mix(G,"a8707a",.28), 7), *both(bx((.034,.035,.03), (.026,.138,.045), mix(G,"a8707a",.20), bevel=0, taper=.7)),
        *both(bx((.100,.06,.040), (.047,.090,.122), D, (8,-14,-16), .012, (.9,.7)), eye(.047,.104,.110,.044,.024,"glow_eye_red",20), stack(ear, [(1,-.013),(1,.007),(.6,.002,(.022,.004))], [G,G,D,mix(D,"a8565c",.5)], loc=(.090,-.02,.075), rot=(0,-6,-30)), bx((.035,.06,.05), (.098,.06,.03), G, (0,0,-35), .014)),
        loft([(.205,.040,.040,0,-.03),(.262,.032,.032,0,-.036)], "leather", 8), tube([(0,-.036,.25),(0,-.045,.315),(0,-.105,.36),(0,-.175,.32),(0,-.205,.22),(0,-.20,.14)], [.028,.055,.062,.050,.030,0], "red", 8), loop((-.155,-.05,.045), .018, .021, .006, "gold", 6, 4, (0,0,60), "metal")]
    head = grp(head, (0,.115,.725), (3,0,0), .98)
    body = [loft([(.33,.165,(.125,.115)),(.40,.205,(.180,.135),0,.005),(.47,.218,(.190,.145),0,.008),(.54,.225,(.170,.150),0,.0),(.62,.262,(.175,.170)),(.69,.265,(.150,.175),0,-.005),(.745,.20,(.12,.15),0,-.01),(.785,.10,.10,0,.02)], None, 12, sq=2.25, pal=[G,G,G,G,G,G,D]),
        loft([(.36,.10,.03,0,.125),(.41,.135,.055,0,.145),(.47,.135,.055,0,.158),(.53,.10,.03,0,.150)], LT, 8, sq=2.4), *both(stack([(-.10,.045),(-.02,.065),(.085,.055),(.105,-.01),(.05,-.06),(-.06,-.055),(-.105,-.02)], [(1,0),(1,.012),(.78,.036)], [LT,G,LT,LT], loc=(.112,.146,.635), rot=(8,0,-12), bend=1.2)),
        tube([(0,.05,.72),(0,.12,.80)], [.105,.095], D, 8)]
    def strap(sx):
        def f(u, v):
            a = R_(150-120*v) if sx > 0 else R_(30+120*v); z = .735-.30*v+(u-.5)*.055; k = 1.0; zz = (z-.33)/.42; rx = .238+.045*math.sin(max(0,min(1,(zz-.2)))*math.pi*.9); ry = .200+.012*math.sin(zz*math.pi)
            return (rx*math.cos(a), ry*math.sin(a)+.002, z)
        return sheet(f, 1, 8, .016, "leather", kind="vc")
    body += [strap(1), strap(-1), stack(hexo(.040), [(1,0),(1,.018),(.72,.026),(.6,.012)], [PE,PE,PE,"leather_dark","leather_dark"], "metal", (0,.205,.585)), loft([(.70,.215,(.13,.165)),(.71,.235,(.145,.180)),(.755,.205,(.125,.160)),(.765,.18,.13)], "6e4a34", 12, sq=2.2), *[spike((.215*math.cos(R_(a)),.16*math.sin(R_(a))-.01,.735),(.300*math.cos(R_(a)),.235*math.sin(R_(a))-.015,.70+.03*(i%2)),.040,"5b3b2a" if i % 2 else "7d563c",4) for i, a in enumerate(range(150,391,20))]]
    cl = [(-.10,0),(.10,0),(.115,-.13),(.07,-.21),(.02,-.165),(-.035,-.225),(-.075,-.17),(-.115,-.19)]
    hips = [loft([(.24,.135,.10),(.30,.185,.135),(.38,.195,.150)], "5a3a2c", 12), loft([(.335,.208,.168),(.342,.218,.178),(.415,.226,.196),(.422,.215,.186)], "leather", 12), stack(hexo(.082,.072,True), [(1,0),(1,.022),(.84,.032),(.80,.020),(.35,.026)], [PE,PE,PE,PE,PL,PL], "metal", (0,.180,.375)), lathe([(.026,0),(.02,.02),(0,.05)], (0,.205,.375), "b9c1cd", 6, (-90,0,0), 0, "metal"), *rivets([(x*.055,.202,.375+z*.034) for x in (-1,1) for z in (-1,1)], .012),
        *[place(lathe([(.020,0),(.016,.014),(0,.022)], (0,0,0), PE, 6, bevel=0, kind="metal"), (.222*math.cos(R_(a)),.186*math.sin(R_(a)),.380), (-90,0,a-90)) for a in (40,140,10,170,230,270,310)],
        stack(cl, [(1,0),(1,.018)], ["7a3226","7a3226","93402d"], loc=(0,.158,.345), rot=(5,0,0)), stack(cl, [(1,0),(1,.018)], ["7a3226"], loc=(0,-.150,.345), rot=(5,0,180)), *both(stack([(-.07,0),(.07,0),(.075,-.09),(.02,-.13),(-.03,-.10),(-.07,-.12)], [(1,0),(1,.018)], ["6a2b22"], loc=(.182,0,.345), rot=(-6,0,-90)))]
    def pauld():
        return [dome(.145, .13, PL, 8, PE, th=.032), loft([(-.085,.118,.128),(-.076,.136,.146),(-.005,.140,.150)], None, 8, "metal", pal=[PE,PL]), *[place(lathe([(.034,0),(.030,.02),(.022,.03),(0,.115)], (0,0,0), "c2cad6", 6, bevel=0, kind="metal"), p, q) for p, q in (((.01,0,.108),(0,8,0)),((.072,.0,.075),(0,52,0)))], *rivets([(.0,.150,.0),(.075,.128,.0),(.0,-.150,.0)], .014)]
    up = lambda: [tube([(0,0,.02),(.045,-.012,-.10),(.075,-.024,-.215)], [.105,.112,.082], G, 9), loft([(-.185,.098,.098),(-.178,.104,.104),(-.15,.108,.108),(-.143,.10,.10)], "leather", 9, loc=(.022,-.018,0), rot=(0,-14,0))]
    fo = lambda: [tube([(0,0,0),(.006,.028,-.08),(.004,.055,-.17)], [.082,.092,.066], G, 9), loft([(-.165,.074,.074),(-.157,.082,.082),(-.055,.102,.102),(-.047,.094,.094)], None, 8, "metal", loc=(.005,.012,0), rot=(18,0,0), pal=[PE,PL,PE]), *[spike((.098,.03+.0*i,-.075-.05*i),(.150,.03,-.068-.05*i),.020,"c2cad6",5,"metal") for i in range(2)]]
    P0, E0 = (.270,0,.675), (.345,-.024,.465)
    ham = [tube([(0,-.17,0),(0,.60,0)], [.026,.030], "wood_dark", 7), *[bx((.066,.05,.066), (0,y,-.033), "leather", bevel=.01) for y in (-.12,.16,.22)], lathe([(.044,0),(.05,.02),(.04,.05),(0,.06)], (0,-.16,0), PL, 6, (90,0,0), 0, "metal"),
        loft([(-.205,.092,.092),(-.185,.118,.112),(-.10,.128,.120),(.0,.122,.116),(.10,.130,.120),(.19,.116,.112),(.215,.088,.09)], None, 8, sq=3.4, loc=(0,.60,0), pal=["b2b0b6","9b99a1","8d8b93","8d8b93","9b99a1","b2b0b6"]),
        *[loft([(z-.022,.139,.130),(z-.018,.146,.137),(z+.018,.146,.137),(z+.022,.139,.130)], None, 8, "metal", sq=3.4, loc=(0,.60,0), pal=[PE,PL,PE]) for z in (-.105,.105)], bx((.30,.055,.17), (0,.60,-.085), "leather", bevel=.008), *both(*rivets([(.151,.60,.0)], .024, PE, (1,0,0)))]
    H0 = (0,.062,-.232)
    foreR = grp(fo()+grp(fist(.098, G, dark=D)+ham, H0, (-38,0,0)), E0); armR = grp(up()+grp(pauld(), (.012,0,.005), (0,20,0)), P0)
    hand = [bx((.075,.12,.12), (0,0,-.09), G, bevel=.025, taper=(.9,.95)), *[tube([(-.006,(-.048+.032*i),-.075),(-.012,(-.055+.037*i),-.13),(-.040,(-.052+.035*i),-.165)], [.021,.021,.016], G if i % 2 else D, 5) for i in range(4)], tube([(-.015,.055,-.02),(-.035,.085,-.06),(-.05,.08,-.10)], [.022,.021,.015], G, 5)]
    left = up()+grp(pauld(), (.012,0,.005), (0,20,0)) + grp(fo()+grp(hand, (0,.065,-.155), (22,0,0)), (E0[0]-P0[0],E0[1],E0[2]-P0[2])); armL = grp([mir(o) for o in left], (-P0[0],0,P0[2])); [bpy.data.objects.remove(o) for o in left]
    th = grp([tube([(0,0,.03),(.018,.018,-.06),(.020,.022,-.13)], [.118,.112,.088], G, 9)], (.118,0,.29)); sh = grp([tube([(0,0,.01),(.002,-.008,-.06),(0,-.012,-.12)], [.084,.082,.072], G, 9), loft([(-.115,.080,.082,0,-.008),(-.108,.089,.091,0,-.008),(-.03,.100,.102,0,0),(-.022,.092,.094,0,0)], None, 8, "metal", pal=[PE,PL,PE]), stack([(-.055,.03),(0,.07),(.055,.03),(.05,-.03),(0,-.065),(-.05,-.03)], [(1,0),(1,.02),(.5,.040)], [PL,PE,PE,PL], "metal", (0,.082,.0), bend=3), *rivets([(-.05,.092,-.085),(.05,.092,-.085)], .012)], (.138,.022,.165))
    ft = grp([loft([(-.10,.055,.055,0,.055),(-.04,.075,.075,0,.075),(.04,.092,.062,0,.062),(.10,.098,.046,0,.046),(.125,.09,.03,0,.032)], G, 9, axis="y", sq=2.7), *[bx((.045,.075,.05), (x,.145-abs(x)*.35,0), G if i % 2 else D, (0,0,-x*170), .012, (.85,.7)) for i, x in enumerate((-.072,-.024,.024,.072))], *[bx((.028,.022,.012), (x,.180-abs(x)*.35,.028), "bone", (-20,0,-x*170), 0) for x in (-.072,-.024,.024,.072)]], (.138,0,0), (0,0,-12))
    PP = {"Thigh": th, "Shin": sh, "Foot": ft}; L = {k: join([mir(o) for o in v], k+"L") for k, v in PP.items()}; Q = {k: join(v, k+"R") for k, v in PP.items()}; S = 1.70
    r = Rig(S, {"Hips": (join(hips,"Hips"), None, (0,0,.32)), "Body": (join(body,"Body"), "Hips", (0,0,.37)), "Head": (join(head,"Head"), "Body", (0,.085,.73)), "ArmR": (join(armR,"ArmR"), "Body", P0), "ForeR": (join(foreR,"ForeR"), "ArmR", E0), "ArmL": (join(armL,"ArmL"), "Body", (-P0[0],0,P0[2])),
        "ThighR": (Q["Thigh"], "Hips", (.118,0,.29)), "ThighL": (L["Thigh"], "Hips", (-.118,0,.29)), "ShinR": (Q["Shin"], "ThighR", (.138,.022,.165)), "ShinL": (L["Shin"], "ThighL", (-.138,.022,.165)), "FootR": (Q["Foot"], "ShinR", (.138,-.006,.055)), "FootL": (L["Foot"], "ShinL", (-.138,-.006,.055))}, ball=.165, heel=.095)
    T, Dd, s = 1.4, .50, .64; w = 2*math.pi; A0, F0 = (30,-14,-10), (138,0,0)
    def ex(P, p):   # hammer over the shoulder, free arm swings like an ape's
        P["ArmR"]["rot"] = (A0[0]-6*math.cos(w*(p-.06))+1.5*math.cos(2*w*(p-.15)), A0[1], A0[2]); P["ForeR"]["rot"] = (F0[0]+4*math.cos(2*w*(p-.18)), 0, 0); P["ArmL"]["rot"] = (4+28*math.cos(w*(p-.07)), 7, 0)
        P["Head"]["rot"] = (13-3*math.cos(2*w*(p-.2)), -3*math.sin(w*p), 13*math.cos(w*(p-.05)))
    r.bake("walk", T, walk(T, Dd, s, -.016, .015, .040, -15, 6, 9, 9, 25, .05, ex, late=.09, heel=-24, toe=10)); print("NOTE troll walk speed %.2f" % (Dd*S/T))
    def atk(t):   # both feet braced, hammer up and back, whole body crashes it into the ground
        return {"Hips": {"loc": K(t, (0,(0,0,-.01)),(.25,(.01,-.06,-.02)),(.4,(0,.07,-.055),"i"),(.55,(0,.075,-.06)),(.8,(0,0,-.01))), "rot": K(t, (0,(-5,0,0)),(.25,(9,0,-10)),(.4,(-14,0,8),"i"),(.55,(-15,0,8)),(.8,(-5,0,0)))},
            "Body": {"rot": K(t, (0,(-10,0,0)),(.25,(16,0,-20)),(.30,(18,0,-20)),(.4,(-34,0,16),"i"),(.55,(-37,0,17)),(.8,(-10,0,0)))}, "Head": {"rot": K(t, (0,(13,0,0)),(.25,(-8,0,18)),(.4,(34,0,-14),"i"),(.55,(36,0,-15)),(.8,(13,0,0)))},
            "ArmR": {"rot": K(t, (0,A0),(.25,(150,-14,-4)),(.30,(154,-14,-4)),(.4,(82,0,8),"i"),(.46,(80,0,8),"o"),(.56,(80,0,8)),(.8,A0))}, "ForeR": {"rot": K(t, (0,F0),(.25,(66,0,0)),(.30,(64,0,0)),(.4,(0,0,0),"i"),(.56,(4,0,0)),(.8,F0))},
            "ArmL": {"rot": K(t, (0,(4,7,0)),(.25,(60,24,0)),(.4,(-34,30,0),"i"),(.56,(-38,30,0)),(.8,(4,7,0)))},
            "settle": ([], {"ArmR": ["ForeR"]}), "feet": {"R": K(t, (0,(.02,-.03,0,0)),(.22,(.04,-.08,0,-6)),(.31,(.04,.0,.05,-10)),(.39,(.05,.10,0,4),"i"),(.42,(.05,.10,0,0)),(.6,(.05,.10,0,0)),(.7,(.03,.03,.03,-8)),(.8,(.02,-.03,0,0))), "L": K(t, (0,(-.02,.03,0,0)),(.25,(-.04,.03,0,0)),(.4,(-.04,.03,0,-18),"i"),(.56,(-.04,.03,0,-18)),(.8,(-.02,.03,0,0)))}}
    r.bake("attack", .8, atk)
    def dth(t):   # staggers, topples like a tree onto its back, one heavy bounce
        return {"Hips": {"loc": K(t, (0,(0,0,-.01)),(.16,(0,.03,-.02),"o"),(.32,(.01,-.06,-.03)),(.60,(.02,-.26,-.17),"i"),(.68,(.02,-.27,-.13),"o"),(.78,(.02,-.275,-.17),"i"),(.9,(.02,-.275,-.17))), "rot": K(t, (0,(-5,0,0)),(.16,(-12,0,8),"o"),(.32,(14,4,-6)),(.60,(86,5,-8),"i"),(.68,(80,5,-8),"o"),(.78,(88,5,-8),"i"),(.9,(88,5,-8)))},
            "Body": {"rot": K(t, (0,(-10,0,0)),(.16,(-22,0,8),"o"),(.32,(8,-4,-8)),(.60,(4,0,0),"i"),(.68,(-4,0,0)),(.78,(3,0,0)),(.9,(3,0,0)))}, "Head": {"rot": K(t, (0,(13,0,0)),(.16,(-14,0,0),"o"),(.32,(-22,6,0)),(.60,(14,8,8),"i"),(.68,(-26,10,12),"o"),(.80,(16,12,18)),(.9,(16,14,20)))},
            "ArmR": {"rot": K(t, (0,A0),(.32,(70,-50,0)),(.60,(20,-66,0),"i"),(.9,(6,-72,0)))}, "ForeR": {"rot": K(t, (0,F0),(.32,(60,0,0)),(.60,(20,0,84),"i"),(.9,(14,0,88)))}, "ArmL": {"rot": K(t, (0,(4,7,0)),(.32,(80,50,0)),(.60,(24,76,0),"i"),(.9,(8,80,0)))},
            "settle": (["Hips","Body"], {"ArmR": ["ForeR"], "ArmL": []}),
            "feet": {"R": K(t, (0,(.02,-.03,0,0)),(.32,(.03,-.04,.0,4)),(.60,(.05,.0,.05,34),"i"),(.68,(.05,.0,.08,40),"o"),(.78,(.05,.0,0,8),"i"),(.9,(.05,.0,0,6))), "L": K(t, (0,(-.02,.03,0,0)),(.32,(-.03,.05,.0,16)),(.60,(-.06,.03,.10,74),"i"),(.68,(-.06,.03,.12,78),"o"),(.78,(-.07,.03,.02,82),"i"),(.9,(-.07,.03,.02,82)))}}
    r.bake("death", .9, dth)
    finish("troll", 1.75, [("walk",T),("attack",.8),("death",.9)], (.02,.20,1.40), 1.22, gap=2.3)
# ------------------------------------------------------------------ lich
def lich():
    reset(); P1, P2 = "6a4a9c", "3f2c66"; GL = "gold"; BN, BD = "e6dcc0", "b7ab8c"; IN = "1c3a35"
    skull = [loft([(.055,.070,(.085,.05),0,.035),(.09,.088,(.098,.09),0,.02),(.14,.106,(.104,.125),0,.0),(.19,.112,(.102,.135),0,-.008),(.24,.095,(.080,.115),0,-.01),(.272,.05,(.045,.06),0,-.01),(.284,.01,.01,0,-.01)], BN, 12, sq=2.1), bx((.105,.085,.060), (0,.070,-.012), BD, (0,0,0), .014, (1.08,1.05)), bx((.088,.06,.012), (0,.092,.044), "2a1f33", bevel=0),
        *[bx((.013,.014,.030), (x,.128-abs(x)*.35,.036), BN, bevel=0) for x in (-.040,-.020,0,.020,.040)], *both(stack([(-.030,.012),(-.022,-.022),(.012,-.026),(.030,-.004),(.026,.026),(-.006,.028)], [(1,-.02),(1,.006)], ["1d1526"], loc=(.043,.098,.138), rot=(0,0,-14)), lathe([(.013,0),(.013,.008),(.005,.013)], (.041,.103,.137), "fff"*2, 6, (-90,0,-10), 0, "glow_lich"), bx((.080,.035,.022), (.045,.098,.166), BD, (0,-16,-14), .007, (.9,.7)), bx((.040,.05,.026), (.076,.062,.088), BD, (0,0,-38), .008)), stack([(-.014,-.018),(.014,-.018),(0,.020)], [(1,-.02),(1,.006)], ["1d1526"], loc=(0,.112,.098))]
    crown = [loft([(.205,.118,.128,0,-.006),(.208,.128,.138,0,-.006),(.248,.132,.142,0,-.006),(.251,.120,.130,0,-.006)], None, 12, "metal", pal=["gold_dark",GL,GL,"gold_dark"])]
    crown.append(loft([(.215,.118,.128,0,-.006),(.262,.106,.116,0,-.008),(.292,.06,.066,0,-.01),(.300,.01,.01,0,-.01)], P1, 10))
    for i in range(8):
        a = 90+i*45; h = .20 if i == 0 else .10+.045*(i % 2 == 0); c, q = math.cos(R_(a)), math.sin(R_(a)); o = [(-.032,0),(.032,0),(.020,.045),(.026,.06),(0,h),(-.026,.06),(-.020,.045)]
        crown.append(stack(o, [(1,-.009),(1,.009)], ["gold_dark",GL,"f4d06a"], "metal", (.128*c,.138*q-.006,.243), (-10,0,a-90)))
    crown.append(stack([(0,.034),(.022,0),(0,-.034),(-.022,0)], [(1,0),(.35,.022)], ["fff"*2], "glow_lich", (0,.136,.236)))
    head = grp(skull+crown, (0,.045,1.435), (-3,0,0), 1.06)
    ribs = [tube([(sx*.014,.128-.004*i,1.165+.052*i),(sx*.085,.108,1.180+.052*i),(sx*.128,.035,1.200+.052*i),(sx*.105,-.05,1.215+.052*i)], [.013,.015,.015,.012], BN, 4) for i in range(4) for sx in (-1,1)]
    def trim(u, v): return None
    body = [loft([(1.00,.085,.065),(1.10,.095,.075),(1.30,.105,.08),(1.36,.08,.07)], IN, 8), *ribs, bx((.028,.02,.20), (0,.124,1.150), BD, (4,0,0), .006), lathe([(0,-.075),(.052,-.045),(.070,0),(.052,.045),(0,.075)], (0,.050,1.245), "fff"*2, 7, bevel=0, kind="glow_lich"),
        # the royal coat: open at the chest, gold edged, high fanned collar
        skirt(1.40,.985,.165,.150,16,3,0,.035,P1,P2,a0=128,a1=412,sy=.86,seed=3,thick=.022,trim=GL), skirt(1.345,1.66,.120,.235,12,2,.035,.02,"2b2150",P1,a0=152,a1=388,sy=.95,seed=5,thick=.018,bow=1.0,trim=GL),
        loft([(.965,.150,.128),(.972,.162,.140),(1.022,.162,.140),(1.03,.150,.128)], None, 12, "metal", pal=["gold_dark",GL,"gold_dark"]), stack(hexo(.058,.05,True), [(1,0),(1,.018),(.7,.026)], ["gold_dark",GL,GL,"gold_dark"], "metal", (0,.132,.995)), stack(hexo(.030,.027,True), [(1,0),(.4,.014)], ["fff"*2], "glow_lich", (0,.158,.995)), tube([(0,0,1.34),(0,.03,1.47)], [.04,.034], BD, 6)]
    robe = [skirt(1.0,.40,.140,.285,16,4,.085,.085,P1,IN,sy=.88,seed=11,thick=.016,bow=1.25), skirt(1.0,.60,.150,.235,12,2,.05,.06,P2,IN,a0=205,a1=335,sy=.9,seed=8,thick=.014,trim="gold_dark"),
        sheet(lambda u, v: ((u-.5)*(.13+.07*v), .150+.115*v**1.2+.012*math.cos((u-.5)*7), .985-.50*v-(.07*(1-abs(u-.5)*2) if v > .99 else 0)), 4, 3, .014, lambda u, v: GL if abs(u-.5) > .3 or v > .9 else P2), *[stack([(0,.045),(.020,0),(0,-.045),(-.020,0)], [(1,0),(.5,.012)], ["fff"*2], "glow_lich", (0,.215,.79), (-14,0,0))],
        *[tube([(x,y,.56),(x*1.25,y-.02,.36),(x*.9,y-.09,.22),(x*1.1,y-.17,.12)], [.030,.040,.022,0], "fff"*2, 5, "glow_lich") for x, y in ((-.075,.0),(.080,-.02),(.0,-.10))]]
    def tail(w0, w1, L, seed, back):
        R = random.Random(seed); j = [R.uniform(-.06,.06) for _ in range(5)]
        return sheet(lambda u, v: ((u-.5)*(w0+(w1-w0)*v), -.02-back*v**1.6+.014*math.cos(u*4*math.pi)*v, .02-L*v-(j[round(u*4)] if v > .99 else 0)), 4, 5, .014, lambda u, v: GL if v < .10 else (P1 if int(u*4) % 2 else mix(P1,"black",.25)), IN)
    tB = grp([tail(.17,.27,.66,2,.22)], (0,-.125,1.0)); tL = grp([tail(.10,.17,.60,5,.13)], (-.135,-.03,1.0), (0,0,-66)); tR = grp([tail(.10,.17,.63,9,.13)], (.135,-.03,1.0), (0,0,66))
    def pauld():
        o = [(-.115,0),(-.06,-.03),(.06,-.03),(.115,0),(.09,.06),(0,.10),(-.09,.06)]
        return [dome(.110, .085, "4a3678", 8, GL, th=.022), loft([(-.062,.096,.104),(-.055,.108,.116),(.0,.108,.116)], None, 8, "metal", pal=[GL,"4a3678"]), *[tube([(x,y,.05),(x+.045,y*1.3,.12),(x+.050,y*1.5,.21-.04*abs(k))], [.024,.018,0], BN, 5) for k, x, y in ((-1,.030,-.055),(0,.050,.0),(1,.030,.055))]]
    P0, E0 = (.205,0,1.335), (.290,-.03,1.125)
    up = lambda: [tube([(0,0,.0),(.045,-.012,-.10),(.085,-.03,-.215)], [.060,.066,.070], P1, 8)]
    def fo(): return [tube([(0,0,0),(.008,.11,-.045),(.016,.165,-.085)], [.058,.080,.105], None or P1, 8), tube([(.008,.12,-.05),(.016,.172,-.090)], [.066,.090], IN, 8), *[spike((.016+.085*math.cos(R_(a)),.150-.01*math.sin(R_(a)),-.085+.075*math.sin(R_(a))),(.016+.075*math.cos(R_(a)),.170,-.175+.05*math.sin(R_(a))),.036,P2,4) for a in (200,250,290,340)], tube([(.010,.08,-.03),(.022,.235,-.065)], [.020,.017], BN, 5)]
    HR = (.024,.265,-.070)
    st = [tube([(0,0,-.72),(.006,0,-.30),(-.006,0,.10),(.004,0,.52)], [.014,.021,.020,.024], "3a2b33", 6), spike((0,0,-.70),(0,0,-.80),.022,GL,5,"metal"), lathe([(.030,0),(.036,.012),(.030,.03)], (0,0,.30), GL, 6, bevel=0, kind="metal"), lathe([(.026,0),(.044,.03),(.03,.06)], (0,0,.50), GL, 6, bevel=0, kind="metal"), *[tube([(.028*math.cos(a),.028*math.sin(a),.54),(.088*math.cos(a),.088*math.sin(a),.61),(.090*math.cos(a),.090*math.sin(a),.70),(.036*math.cos(a),.036*math.sin(a),.80)], [.018,.018,.014,0], "4a3678", 5, "metal") for a in (R_(45+90*i) for i in range(4))],
        lathe([(0,-.095),(.050,-.01),(.044,.03),(0,.115)], (0,0,.675), "fff"*2, 6, bevel=0, kind="glow_lich")]
    foreR = grp(fo()+grp(fist(.046, BN, (90,0,0), dark=BD), HR)+grp(st, HR), E0); armR = grp(up()+grp(pauld(), (.018,0,.012), (0,18,0)), P0)
    claw = [bx((.062,.026,.066), (0,.03,-.02), BN, (-70,0,0), .010), *[tube([(-.034+.023*i,.055,-.01),(-.042+.028*i,.100,.012),(-.036+.024*i,.112,.062)], [.011,.010,.003], BN if i % 2 else BD, 4) for i in range(4)], tube([(-.03,.02,-.01),(-.065,.035,.03),(-.055,.045,.07)], [.011,.010,.003], BN, 4), lathe([(0,-.045),(.034,-.012),(.030,.018),(0,.085)], (0,.055,.095), "fff"*2, 6, bevel=0, kind="glow_lich")]
    lf = up()+grp(pauld(), (.018,0,.012), (0,18,0)); armL = grp([mir(o) for o in lf], (-P0[0],0,P0[2])); lg = fo()+grp(claw, (.022,.235,-.065)); foreL = grp([mir(o) for o in lg], (-E0[0],E0[1],E0[2])); [bpy.data.objects.remove(o) for o in lf+lg]
    sh = []
    for i in range(5):
        a = R_(72*i+36); z = 1.06+.13*(i % 2)+.05*(i % 3); o = [(0,.105),(.034,.03),(.022,-.05),(0,-.10),(-.030,-.03),(-.026,.05)]
        sh += [stack(o, [(.5,-.022),(1,0),(.45,.022)], ["2c3a48","45566a","6b7f92","6b7f92"], loc=(.50*math.cos(a),.50*math.sin(a),z), rot=(10,14*(-1)**i,72*i+36-90)), stack([(0,.06),(.012,0),(0,-.055),(-.012,0)], [(1,.018),(.6,.030)], ["fff"*2], "glow_lich", (.50*math.cos(a),.50*math.sin(a),z), (10,14*(-1)**i,72*i+36-90))]
    r = Rig(1.0, {"Body": (join(body,"Body"), None, (0,0,1.0)), "Robe": (join(robe,"Robe"), "Body", (0,0,1.0)), "Head": (join(head,"Head"), "Body", (0,.03,1.45)), "ArmR": (join(armR,"ArmR"), "Body", P0), "ForeR": (join(foreR,"ForeR"), "ArmR", E0), "ArmL": (join(armL,"ArmL"), "Body", (-P0[0],0,P0[2])), "ForeL": (join(foreL,"ForeL"), "ArmL", (-E0[0],E0[1],E0[2])),
        "TailB": (join(tB,"TailB"), "Body", (0,-.125,1.0)), "TailL": (join(tL,"TailL"), "Body", (-.135,-.03,1.0)), "TailR": (join(tR,"TailR"), "Body", (.135,-.03,1.0)), "Shards": (join(sh,"Shards"), None, (0,0,1.10))}, legs="")
    T = 2.0; w = 2*math.pi
    def fly(t):   # drifts forward, robes trail behind and answer late
        p = t/T; b = math.sin(w*p); q = lambda d, k=1: math.sin(k*w*p-d)
        return {"Body": {"loc": (.018*q(0),0,.035*b), "rot": (-9+2.5*q(.6), 2.2*q(0), 3.5*q(.4))}, "Robe": {"rot": (-5+3.5*q(1.3), 1.5*q(.9), -1.5*q(.9))}, "Head": {"rot": (8-2.5*q(1.3), 0, -5*q(.6))}, "TailB": {"rot": (-20+9*q(1.7)+3*q(.5,2), 3*q(1.0), 0)}, "TailL": {"rot": (-12+7*q(2.1), 5+4*q(1.2), 0)}, "TailR": {"rot": (-12+7*q(2.7), -5+4*q(1.9), 0)},
            "ArmR": {"rot": (10+3*q(1.2), -5, 0)}, "ForeR": {"rot": (2+3*q(1.6), 0, 0)}, "ArmL": {"rot": (14+7*q(1.4), 12+3*q(.8), 0)}, "ForeL": {"rot": (18+8*q(2.0), 0, 10)}, "Shards": {"loc": (0,0,.03*q(1.5)), "rot": (0,0,72*p)}}
    r.bake("walk", T, fly)
    B = fly(0)
    def atk(t):   # draws the staff back, rises, thrusts it: shards converge and fling out
        k = lambda n, *ks: {"rot": K(t, (0,B[n]["rot"]), *ks, (.8,B[n]["rot"]))}
        return {"Body": {"loc": K(t, (0,B["Body"]["loc"]),(.26,(0,-.09,.10)),(.4,(0,.16,.0),"i"),(.54,(0,.17,-.02)),(.8,B["Body"]["loc"])), "rot": K(t, (0,B["Body"]["rot"]),(.26,(18,0,-26)),(.4,(-32,0,24),"i"),(.54,(-34,0,25)),(.8,B["Body"]["rot"]))}, "Robe": k("Robe",(.26,(-20,0,12)),(.44,(6,0,-14),"o"),(.56,(2,0,-14))), "Head": k("Head",(.26,(-6,0,18)),(.4,(24,0,-16),"i"),(.54,(25,0,-16))),
            "ArmR": k("ArmR",(.26,(46,-62,-6)),(.4,(74,-2,14),"i"),(.54,(70,0,14))), "ForeR": k("ForeR",(.26,(24,0,0)),(.4,(-52,0,0),"i"),(.54,(-50,0,0))), "ArmL": k("ArmL",(.26,(74,40,0)),(.4,(-20,46,0),"i"),(.54,(-24,46,0))), "ForeL": k("ForeL",(.26,(60,0,0)),(.4,(10,0,0),"i"),(.54,(8,0,0))),
            "TailB": k("TailB",(.26,(-6,0,0)),(.44,(-44,0,0),"o"),(.56,(-40,0,0))), "TailL": k("TailL",(.26,(4,0,0)),(.44,(-34,10,0),"o")), "TailR": k("TailR",(.26,(4,0,0)),(.44,(-34,-10,0),"o")), "Shards": {"loc": K(t,(0,(0,0,-.03)),(.26,(0,0,.20)),(.4,(0,.18,.10),"i"),(.8,(0,0,-.03))), "rot": K(t,(0,(0,0,0)),(.26,(0,0,40)),(.4,(0,0,150),"i"),(.8,(0,0,216),"o")), "scale": K(t,(0,1.0),(.26,.62),(.4,1.25,"i"),(.8,1.0))}}
    r.bake("attack", .8, atk)
    def dth(t):   # arches as the light leaves him, then the empty robes fold straight down and he topples back on them
        k = lambda n, *ks: {"rot": K(t, (0,B[n]["rot"]), *ks)}
        return {"Body": {"loc": K(t,(0,B["Body"]["loc"]),(.18,(0,.02,.09),"o"),(.52,(0,-.06,-.80),"i"),(.66,(0,-.24,-.86),"i"),(.72,(0,-.25,-.83),"o"),(.80,(0,-.25,-.86),"i"),(.9,(0,-.25,-.86))), "rot": K(t,(0,B["Body"]["rot"]),(.18,(24,0,-10),"o"),(.40,(2,0,4)),(.52,(16,4,8)),(.66,(80,6,14),"i"),(.72,(74,6,14),"o"),(.80,(82,6,14),"i"),(.9,(82,6,14)))},
            "Robe": {"rot": K(t,(0,B["Robe"]["rot"]),(.18,(-26,0,0)),(.40,(-2,0,-4)),(.52,(-14,-4,-8)),(.66,(-76,-6,-14),"i"),(.72,(-70,-6,-14),"o"),(.80,(-78,-6,-14),"i"),(.9,(-78,-6,-14))), "scale": K(t,(0,(1,1,1)),(.22,(1,1,1)),(.52,(1.35,1.35,.28),"i"),(.66,(1.6,1.6,.16)),(.9,(1.65,1.65,.15)))},
            "Head": {"loc": K(t,(0,(0,0,0)),(.60,(0,0,0)),(.68,(.02,.0,.06),"o"),(.78,(.05,-.02,.10)),(.9,(.06,-.02,.11))), "rot": K(t,(0,B["Head"]["rot"]),(.18,(26,0,0),"o"),(.52,(-30,0,0),"i"),(.66,(10,10,10),"i"),(.80,(4,34,36),"o"),(.9,(4,38,40)))},
            "ArmR": k("ArmR",(.18,(40,-60,0),"o"),(.52,(30,-44,0)),(.68,(8,-66,0),"i"),(.9,(8,-70,0))), "ForeR": k("ForeR",(.52,(-10,0,0)),(.68,(-64,0,0),"i"),(.9,(-70,0,0))), "ArmL": k("ArmL",(.18,(50,64,0),"o"),(.52,(40,50,0)),(.68,(0,70,0),"i"),(.9,(-4,76,0))), "ForeL": k("ForeL",(.52,(20,0,0)),(.68,(-40,0,0),"i"),(.9,(-46,0,0))),
            "TailB": k("TailB",(.24,(20,0,0)),(.52,(72,0,0),"i"),(.68,(12,0,0)),(.9,(10,0,0))), "TailL": k("TailL",(.24,(20,0,0)),(.52,(70,24,0),"i"),(.68,(12,26,0)),(.9,(12,28,0))), "TailR": k("TailR",(.24,(20,0,0)),(.52,(70,-24,0),"i"),(.68,(12,-26,0)),(.9,(12,-28,0))), "settle": (["Body"], {"ArmR": [], "ArmL": ["ForeL"]}),
            "fix": {"ForeR": K(t,(0,(0,-5,3)),(.18,(56,-20,0),"o"),(.46,(62,40,-14)),(.68,(88,84,-22),"i"),(.9,(90,90,-26)))},
            "Shards": {"loc": K(t,(0,(0,0,-.03)),(.20,(0,0,.08),"o"),(.56,(0,0,-1.05),"i"),(.64,(0,0,-.98),"o"),(.72,(0,0,-1.05),"i")), "rot": K(t,(0,(0,0,0)),(.6,(0,0,60),"o")), "scale": K(t,(0,(1,1,1)),(.2,(1.15,1.15,1.1)),(.6,(1.1,1.1,.35)))}}
    r.bake("death", .9, dth)
    finish("lich", 1.92, [("walk",T),("attack",.8),("death",.9)], (.02,.05,1.545), .94, gap=1.9, icon_pose=("walk",0))
# ------------------------------------------------------------------ wolf rider
def wolf_rider():
    reset(); W, WD, WL = "4d5060", "363846", "6e7182"; G, D = "orc", "orc_dark"; PL, PE = "444753", "959cac"
    def arc(y0, y1, r0, r1, zc, a0, a1, color, th=.018, n=6, sq=1.0, trim=None, kind="metal", bulge=0):
        """a curved plate or cloth over the back, between angles"""
        return sheet(lambda u, v: ((r0+(r1-r0)*v+bulge*math.sin(math.pi*v))*math.cos(R_(a0+(a1-a0)*u)), y0+(y1-y0)*v, zc+sq*(r0+(r1-r0)*v+bulge*math.sin(math.pi*v))*math.sin(R_(a0+(a1-a0)*u))), n, 2, th, (lambda u, v: trim if trim and (v > .6 or u < .17 or u > .83) else color), kind=kind)
    body = [loft([(-.50,.045,(.05,.05),0,.51),(-.44,.110,(.10,.12),0,.49),(-.30,.138,(.12,.135),0,.475),(-.12,.122,(.125,.105),0,.475),(.04,.140,(.135,.135),0,.475),(.18,.172,(.150,.185),0,.480),(.29,.160,(.145,.170),0,.505),(.38,.115,(.115,.12),0,.56),(.44,.09,.09,0,.60)], None, 12, axis="y", pal=[W]*8),
        tube([(0,-.44,.53),(0,-.56,.555),(0,-.70,.52),(0,-.84,.47),(0,-.95,.47)], [.045,.075,.090,.062,0], W, 7), *[spike((x,-.72,.50),(x*2.2,-.90,.43),.045,WD,4) for x in (-.03,.03)]]
    for i in range(11):   # ruff
        a = R_(-60+i*30); c, q = math.cos(a), math.sin(a); body.append(spike((.095*c,.36,.555+.095*q),(.205*c,.235,.545+.205*q),.062,WD if i % 2 else WL,4))
    body += [spike((x,.30,.36),(x*1.2,.24,.24),.055,WD,4) for x in (-.06,.0,.06)] + [spike((0,y,.60),(0,y-.09,.655),.035,WD,4) for y in (-.36,-.28)]
    body += [arc(.40,.27,.125,.150,.555,28,152,PL,trim=PE), arc(.30,.17,.150,.178,.530,24,156,PL,trim=PE), arc(-.24,-.42,.150,.128,.482,18,162,PL,trim=PE), *[spike((0,y,z),(0,y-.05,z+.10),.026,"c2cad6",5,"metal") for y,z in ((.33,.675),(.22,.69),(-.33,.615))],
        arc(-.25,.10,.150,.158,.480,-22,202,"red",.014,8,1.0,None,"vc"), *both(bx((.016,.36,.035), (.152,-.075,.405), "gold_dark", (0,-14,0), 0)), bx((.15,.21,.05), (0,-.075,.605), "leather", (3,0,0), .02, (.85,.9)), bx((.12,.045,.07), (0,-.185,.62), "leather_dark", (14,0,0), .015), bx((.045,.045,.07), (0,.04,.625), "leather_dark", (-14,0,0), .014),
        *both(stack(hexo(.115,.125), [(1,0),(1,.018),(.86,.030),(.80,.022),(.2,.040)], [PE,PE,PE,PE,PL,PL], "metal", (.150,.205,.455), (0,8,-90), 1.2), spike((.185,.205,.455),(.265,.215,.470),.028,"c2cad6",5,"metal")),
        *both(*rivets([(.180,.205+.075*math.cos(R_(a)),.455+.082*math.sin(R_(a))) for a in (0,120,240)], .011, PE, (1,0,0))), loft([(.150,.182,(.160,.195),0,.480),(.156,.186,(.164,.199),0,.480),(.184,.187,(.164,.199),0,.482),(.190,.182,(.160,.194),0,.482)], "leather", 12, axis="y")]
    hd = [loft([(-.07,.095,(.090,.10),0,.0),(.03,.122,(.106,.110),0,.012),(.11,.112,(.096,.088),0,.014),(.165,.072,(.058,.060),0,-.006),(.25,.056,(.046,.036),0,-.018),(.300,.046,(.038,.028),0,-.020),(.318,.022,(.018,.016),0,-.016)], None, 10, axis="y", pal=[W,W,W,WL,WL,WL]), bx((.046,.03,.034), (0,.318,-.018), "1c1c24", bevel=.010),
        loft([(.05,.070,.030,0,-.080),(.16,.050,.024,0,-.108),(.25,.036,.018,0,-.128),(.275,.018,.010,0,-.128)], WL, 8, axis="y"), bx((.055,.17,.03), (0,.165,-.090), "a8323a", (-12,0,0), 0), *both(spike((.036,.272,-.040),(.038,.278,-.098),.015,"bone",4), spike((.050,.205,-.045),(.051,.208,-.080),.011,"bone",4), spike((.050,.16,-.055),(.051,.163,-.083),.010,"bone",4), spike((.028,.258,-.115),(.030,.266,-.070),.011,"bone",4), spike((.038,.20,-.105),(.040,.205,-.072),.009,"bone",4)),
        *both(stack([(-.042,0),(.045,-.01),(.055,.06),(.022,.155),(-.02,.09)], [(1,-.016),(1,.006),(.55,.0,(.005,.022))], [W,W,WD,"7c4a50"], loc=(.062,-.005,.085), rot=(12,14,-24)), spike((.090,.03,-.02),(.165,-.08,-.055),.052,WD,4), spike((.085,.02,-.06),(.130,-.07,-.125),.048,WL,4), eye(.080,.126,.032,.062,.036,"glow_eye_red",40), bx((.075,.05,.026), (.062,.115,.052), PE, (14,-18,-26), .008, .8, "metal")),
        arc(.115,-.04,.110,.122,.010,38,142,PL,trim=PE), stack([(-.040,-.07),(.040,-.07),(.030,.07),(-.030,.07)], [(1,-.012),(1,.006),(.6,.014)], [PE,PE,PE,PL], "metal", (0,.195,.034), (-104,0,0)), spike((0,.075,.105),(0,.125,.215),.028,"c2cad6",5,"metal")]
    hp = (0,.385,.615); hd = grp(hd, (0,.405,.640), (-9,0,0))
    # legs
    pw = lambda: [loft([(-.055,.040,.036,0,.036),(-.01,.054,.044,0,.044),(.05,.056,.034,0,.034),(.078,.040,.022,0,.022)], WD, 8, axis="y", sq=2.6), *[spike((x,.070,.020),(x*1.1,.110,.006),.013,"bone",4) for x in (-.032,0,.032)]]
    fu = [tube([(0,-.02,.06),(.012,.012,-.08),(.010,.030,-.215)], [.085,.078,.048], W, 8)]; fl = [tube([(0,0,.012),(0,-.012,-.09),(0,-.030,-.190)], [.048,.038,.034], WD, 7), loft([(-.165,.040,.042,0,-.022),(-.158,.046,.048,0,-.022),(-.045,.056,.058,0,-.006),(-.038,.05,.052,0,-.004)], None, 8, "metal", pal=[PE,PL,PE])] + grp(pw(), (0,-.022,-.225))
    ru = [tube([(0,.03,.05),(.012,.030,-.07),(.012,-.045,-.16),(.010,-.115,-.235)], [.095,.100,.066,.040], W, 8), spike((.02,-.05,-.12),(.03,-.16,-.13),.05,WD,4)]; rl = [tube([(0,-.004,.014),(0,.018,-.09),(0,.048,-.185)], [.040,.034,.036], WD, 7), loft([(-.15,.040,.042,0,.036),(-.143,.046,.048,0,.034),(-.075,.050,.052,0,.014),(-.068,.044,.046,0,.012)], None, 8, "metal", pal=[PE,PL,PE])] + grp(pw(), (0,.058,-.225))
    J = {"FR": ((.118,.235,.440),(.128,.265,.225),(.128,.243,0)), "RR": ((.108,-.330,.460),(.118,-.445,.225),(.118,-.387,0))}
    # rider
    rd = [loft([(.605,.105,.085,0,-.075),(.65,.110,.090,0,-.072),(.70,.115,(.095,.09),0,-.062),(.765,.150,(.11,.105),0,-.050),(.805,.140,(.09,.10),0,-.045),(.835,.07,.06,0,-.035)], G, 10, sq=2.2), loft([(.600,.120,.100,0,-.075),(.606,.128,.108,0,-.075),(.648,.128,.108,0,-.073),(.654,.12,.10,0,-.073)], "leather_dark", 10), stack(hexo(.034), [(1,0),(1,.014),(.6,.022)], [PE,PE,PE,PL], "metal", (0,.028,.627)),
        loft([(.735,.140,(.105,.105),0,-.052),(.742,.158,(.120,.118),0,-.052),(.800,.155,(.106,.110),0,-.046),(.822,.115,(.085,.085),0,-.042)], None, 10, "metal", sq=2.2, pal=[PE,PL,PL]), stack([(-.022,-.13),(.022,-.13),(.022,.10),(-.022,.10)], [(1,0),(1,.014)], ["leather"], loc=(-.02,.046,.72), rot=(-6,36,0)),
        *grp(orc_head(), (0,-.015,.832), scale=.90), *both(tube([(.06,-.07,.63),(.165,.03,.605),(.185,.045,.565)], [.062,.062,.052], "4a3a34", 7), tube([(.186,.045,.58),(.190,.0,.46),(.190,-.02,.38)], [.052,.046,.038], "4a3a34", 7), loft([(-.02,.045,.048),(-.012,.052,.055),(.085,.062,.064),(.092,.055,.057)], None, 8, "metal", loc=(.190,-.01,.385), rot=(-8,0,0), pal=[PE,PL,PE]), loft([(-.05,.032,.034,0,.034),(.03,.042,.032,0,.032),(.09,.022,.018,0,.018)], PL, 8, "metal", "y", sq=3, loc=(.190,-.02,.335)))]
    ps = lambda k: [dome(.078*k, .075*k, PL, 8, PE, th=.018), lathe([(.022,0),(.018,.014),(0,.075)], (0,0,.062*k), "c2cad6", 5, bevel=0, kind="metal")]
    rd += grp(ps(1.0), (-.158,-.045,.795), (0,-26,0)) + [tube([(-.150,-.045,.785),(-.200,-.03,.70),(-.205,.0,.665)], [.048,.050,.042], G, 7), tube([(-.205,-.005,.670),(-.150,.09,.685),(-.095,.135,.700)], [.042,.042,.032], G, 7), *grp(fist(.045, G, dark=D, side=-1), (-.075,.150,.705), (60,0,-50)), loft([(.025,.044,.044),(.03,.05,.05),(.085,.044,.044),(.09,.038,.038)], None, 7, "metal", "y", loc=(-.202,.0,.672), rot=(6,0,-32), pal=[PE,PL,PE])]
    A0 = (.158,-.045,.790); ra = grp(ps(1.0), (.0,0,.005), (0,26,0)) + [tube([(-.008,0,-.005),(.035,-.012,-.075),(.042,-.018,-.13)], [.048,.050,.042], G, 7), tube([(.042,-.018,-.125),(.046,.015,-.18),(.044,.055,-.225)], [.042,.044,.032], G, 7), loft([(-.095,.040,.040),(-.088,.046,.046),(-.03,.052,.052),(-.022,.046,.046)], None, 7, "metal", loc=(.044,-.018,-.125), rot=(36,0,0), pal=[PE,PL,PE])] + grp(fist(.050, G, dark=D)+cleaver(.92), (.044,.075,-.250), (20,0,0)); ra = grp(ra, A0)
    parts = {"Wolf": (join(body,"Wolf"), None, (0,-.02,.46)), "WolfHead": (join(hd,"WolfHead"), "Wolf", hp), "Rider": (join(rd,"Rider"), "Wolf", (0,-.075,.62)), "RiderArm": (join(ra,"RiderArm"), "Rider", A0)}
    for k, (u, l) in {"FR": (fu,fl), "RR": (ru,rl)}.items():
        a, b, c = J[k]; up, lo = grp(u, a), grp(l, b); kl = k[0]+"L"
        parts["Thigh"+kl] = (join([mir(o) for o in up],"T"), "Wolf", (-a[0],a[1],a[2])); parts["Shin"+kl] = (join([mir(o) for o in lo],"S"), "Thigh"+kl, (-b[0],b[1],b[2])); parts["Thigh"+k] = (join(up,"T"), "Wolf", a); parts["Shin"+k] = (join(lo,"S"), "Thigh"+k, b)
    r = Rig(1.0, parts, knee={"FR":-1,"FL":-1,"RR":1,"RL":1}, legs=("FR","FL","RR","RL"))
    for k in ("FR","RR"): c = J[k][2]; r.piv["ank"+k] = Vector(c); r.piv["ank"+k[0]+"L"] = Vector((-c[0],c[1],c[2]))
    T, Dd, s = .56, 1.18, .40; w = 2*math.pi; ph = {"RL": .0, "RR": .10, "FL": .46, "FR": .56}
    def paw(q, front):
        q %= 1; h = Dd*s/2; o = .02 if front else .03
        if q < s: return (0, h-2*h*q/s+o, 0, 0)
        v = (q-s)/(1-s); e = sm(v)*.75+v*.25; return (0, -h+2*h*e+o, (.17 if front else .13)*math.sin(math.pi*v**.85), 0)
    def gallop(t):   # rear legs drive, front legs catch, all four gathered in the air
        p = (t/T) % 1; c = lambda d: math.cos(w*(p-d))
        return {"Wolf": {"loc": (0,.02*c(.3),.012+.042*c(.93)), "rot": (9.5*c(.06), 1.5*c(.5), 0)}, "WolfHead": {"rot": (-3-11*c(.13), 0, 0)}, "Rider": {"loc": (0,0,.018+.018*c(.10)), "rot": (-17-9*c(.16), 0, 3*c(.4))}, "RiderArm": {"rot": (128+13*c(.25), -16, 0)}, "feet": {k: paw(p-v, k[0] == "F") for k, v in ph.items()}}
    r.bake("walk", T, gallop); print("NOTE wolf_rider walk speed %.2f" % (Dd/T))
    st = {"FR": (0,.05,0,0), "FL": (0,-.02,0,0), "RR": (0,-.03,0,0), "RL": (0,.04,0,0)}
    def atk(t):   # crouch, lunge and bite while the rider chops down past its neck
        f = lambda k, x: K(t, (0,st[k]), *x, (.8,st[k])); g = lambda a, b, h: ((.20,a),(.31,(0,(a[1]+b)/2,h,0)),(.4,(0,b,0,0),"i"),(.56,(0,b,0,0)),(.68,(0,b*.5,.05,0)))
        return {"Wolf": {"loc": K(t,(0,(0,0,0)),(.20,(0,-.10,-.09)),(.31,(0,.06,.10),"o"),(.4,(0,.20,.0),"i"),(.56,(0,.20,-.03)),(.8,(0,0,0))), "rot": K(t,(0,(0,0,0)),(.20,(6,0,0)),(.30,(17,0,0),"o"),(.4,(-9,0,0),"i"),(.56,(-10,0,0)),(.8,(0,0,0)))}, "WolfHead": {"rot": K(t,(0,(-3,0,0)),(.20,(8,0,10)),(.31,(18,0,6)),(.4,(-24,0,-8),"i"),(.47,(-16,0,14)),(.55,(-20,0,-10)),(.8,(-3,0,0)))},
            "Rider": {"rot": K(t,(0,(-8,0,0)),(.24,(10,0,-26)),(.4,(-26,8,24),"i"),(.56,(-28,9,26)),(.8,(-8,0,0)))}, "RiderArm": {"rot": K(t,(0,(116,-16,0)),(.24,(176,-24,0)),(.30,(180,-24,0)),(.42,(52,-10,10),"i"),(.52,(24,-6,10),"o"),(.8,(116,-16,0)))},
            "feet": {"FR": f("FR", g((0,.05,0,0),.30,.16)), "FL": f("FL", g((0,-.02,0,0),.24,.13)), "RR": f("RR", ((.20,(0,-.03,0,0)),(.4,(0,-.03,0,0)),(.5,(0,.06,.05,0)),(.58,(0,.12,0,0)),(.7,(0,.05,.03,0)))), "RL": f("RL", ((.20,(0,.04,0,0)),(.4,(0,.04,0,0)),(.56,(0,.04,0,0))))}}
    r.bake("attack", .8, atk)
    def dth(t):   # forelegs fold, the wolf ploughs in and rolls on its side; the rider is thrown clear
        k = lambda a, *x: {"rot": K(t, (0,a), *x)}
        return {"Wolf": {"loc": K(t,(0,(0,0,0)),(.10,(0,.03,.03),"o"),(.32,(0,.16,-.20),"i"),(.60,(-.06,.26,-.25)),(.9,(-.08,.28,-.27))), "rot": K(t,(0,(0,0,0)),(.10,(8,0,0),"o"),(.32,(-20,-8,0),"i"),(.60,(-4,-84,8),"i"),(.68,(-3,-78,8),"o"),(.78,(-2,-86,8),"i"),(.9,(-2,-86,8)))}, "WolfHead": k((-3,0,0),(.12,(22,0,0),"o"),(.32,(20,0,0)),(.6,(-14,0,-14),"i"),(.70,(-4,0,-8)),(.8,(-16,0,-14)),(.9,(-16,0,-14))),
            "ThighFR": k((0,0,0),(.14,(30,0,0)),(.34,(-46,0,0)),(.62,(30,0,0)),(.9,(26,0,0))), "ShinFR": k((0,0,0),(.34,(-70,0,0)),(.62,(-40,0,0)),(.9,(-34,0,0))), "ThighFL": k((0,0,0),(.14,(20,0,0)),(.34,(-60,0,0)),(.62,(4,0,0)),(.9,(0,0,0))), "ShinFL": k((0,0,0),(.34,(-80,0,0)),(.62,(-52,0,0)),(.9,(-48,0,0))),
            "ThighRR": k((0,0,0),(.32,(-20,0,0)),(.62,(16,0,0)),(.9,(10,0,0))), "ShinRR": k((0,0,0),(.32,(20,0,0)),(.62,(26,0,0)),(.9,(20,0,0))), "ThighRL": k((0,0,0),(.32,(-34,0,0)),(.62,(-10,0,0)),(.9,(-14,0,0))), "ShinRL": k((0,0,0),(.32,(30,0,0)),(.62,(34,0,0)),(.9,(28,0,0))),
            "settle": (["Wolf","WolfHead"], {}), "world": {"Rider": (K(t,(0,(0,-.075,.62)),(.12,(0,-.05,.68),"o"),(.34,(.22,.34,.86),"o"),(.60,(.46,.52,.12),"i"),(.68,(.47,.55,.20),"o"),(.78,(.48,.57,.10),"i"),(.9,(.48,.57,.10))), K(t,(0,(-8,0,0)),(.12,(10,0,0),"o"),(.34,(-60,10,-14)),(.60,(-108,16,-30),"i"),(.68,(-92,14,-32),"o"),(.80,(-96,12,-34),"i"),(.9,(-96,12,-34))))},
            "RiderArm": k((116,-16,0),(.34,(150,-60,0)),(.62,(200,-30,50)),(.9,(205,-30,60)))}
    r.bake("death", .9, dth)
    def thr(t):   # a pike takes him out of the saddle: the wolf rears to a stop, he turns over in the air and lands behind it on his back, and is up again before it runs on (Foe.unseat, 0.9 s)
        def leap(a, b, p, q, h): u = max(0, min(1, (t-a)/(b-a))); return tuple(x+(y-x)*u for x, y in zip(p, q[:2]))+(p[2]+(q[2]-p[2])*u+4*h*u*(1-u),)
        SAD, LAY = (0,-.075,.62), (.04,-.98,.13); at = SAD if t < .06 else leap(.06,.46,SAD,LAY,1.45) if t < .46 else leap(.46,.56,LAY,LAY,.10) if t < .56 else LAY if t < .64 else leap(.64,.86,LAY,SAD,.42)
        f = lambda k, *x: K(t, (0,st[k]), *x, (.9,st[k]))
        return {"Wolf": {"loc": K(t,(0,(0,0,0)),(.08,(0,.06,-.06),"o"),(.24,(0,-.16,.15),"o"),(.38,(0,-.17,.14)),(.52,(0,-.02,-.06),"i"),(.62,(0,0,.01),"o"),(.84,(0,0,.01)),(.87,(0,0,-.07)),(.9,(0,0,-.05))), "rot": K(t,(0,(3,0,0)),(.08,(-7,0,0),"o"),(.24,(42,4,6),"o"),(.38,(37,-4,-5)),(.52,(-8,0,0),"i"),(.62,(2,0,0),"o"),(.9,(0,0,0)))},
            "WolfHead": {"rot": K(t,(0,(-3,0,0)),(.08,(-16,0,0)),(.22,(24,0,-10),"o"),(.32,(14,0,12)),(.40,(18,0,-8)),(.54,(-20,0,0),"i"),(.64,(-8,16,14)),(.72,(-8,-16,-14)),(.80,(-6,8,6)),(.9,(-3,0,0)))},
            "world": {"Rider": (at, K(t,(0,(-8,0,0)),(.06,(14,0,0)),(.46,(446,0,8),"l"),(.51,(436,0,8),"o"),(.56,(450,0,8),"i"),(.64,(424,0,4)),(.86,(352,0,0)),(.9,(352,0,0))))}, "RiderArm": {"rot": K(t,(0,(116,-16,0)),(.12,(190,-50,0),"o"),(.24,(120,-80,0)),(.36,(200,-60,0)),(.48,(170,-86,0),"i"),(.62,(150,-60,0)),(.76,(196,-30,0),"o"),(.9,(116,-16,0)))},
            "feet": {"FR": f("FR",(.08,(0,.12,0,0)),(.20,(0,.0,.46,0),"o"),(.29,(0,.06,.62,0)),(.38,(0,.02,.44,0)),(.52,(0,.07,0,0),"i")), "FL": f("FL",(.08,(0,.10,0,0)),(.22,(0,.05,.60,0),"o"),(.31,(0,.0,.44,0)),(.38,(0,.06,.52,0)),(.54,(0,.0,0,0),"i")), "RR": f("RR",(.10,(0,.03,0,0)),(.52,(0,.03,0,0))), "RL": f("RL",(.10,(0,.06,0,0)),(.52,(0,.06,0,0)))}}
    r.bake("thrown", .9, thr)
    finish("wolf_rider", 1.17, [("walk",T),("attack",.8),("death",.9),("thrown",.9)], (0,.27,.80), 1.02, gap=1.75, yaw=222, icon_pose=("walk",.10))
# ------------------------------------------------------------------ marshal
def marshal():
    reset(); WH, WS = "eef1f6", "c3ccdb"; BL, BD = "2c63d2", "1f4391"; GL = "gold"; K1, K2 = "f0c9a4", "d39e78"; H, HD = "f0cc62", "cf9f3c"; SV = "dfe5ee"; NV = "24325c"
    gem = lambda s, at, rot=(0,0,0): stack([(0,1.25*s),(.75*s,0),(0,-1.25*s),(-.75*s,0)], [(1,0),(1,.10*s),(.45,.5*s)], ["fff"*2], "glow_magic", at, rot)
    HL = "ffe08a"; LD = "7a5a1e"
    strand = lambda c, n: col((H, HD, HL)[int((math.degrees(math.atan2(c.y, c.x))+360)//22) % 3])
    head = [loft([(-.060,.020,(.030,.03),0,.050),(-.042,.044,(.056,.045),0,.028),(-.005,.068,(.076,.072),0,.010),(.035,.080,(.082,.088),0,.002),(.075,.086,(.082,.095)),(.115,.084,(.080,.096)),(.150,.068,(.064,.080)),(.172,.03,.035)], K1, 12, sq=2.15),
        stack([(-.011,-.026),(.011,-.026),(.006,.034),(-.006,.034)], [(1,-.02),(1,.003),(.5,.017,(0,-.010))], [K1,K1,"f8dcbc","f8dcbc"], loc=(0,.082,.044)), bx((.036,.012,.0075), (0,.0835,-.008), "a04a42", bevel=0), bx((.024,.012,.007), (0,.0815,-.019), "dba083", bevel=0),
        *both(bx((.030,.010,.015), (.034,.0805,.060), "f8f8f4", (0,0,-13), 0), bx((.013,.010,.015), (.032,.0835,.060), "2a6be0", (0,0,-13), 0), bx((.036,.013,.006), (.035,.0815,.074), "5a3d1c", (0,-5,-13), 0), bx((.040,.014,.009), (.035,.082,.086), LD, (0,-13,-13), 0),
            stack([(0,-.022),(.05,-.012),(.140,.056),(.045,.028),(0,.022)], [(1,-.009),(1,.005),(.6,.0,(.012,.004))], [K1,K1,K2,"e2a183"], loc=(.076,-.005,.050), rot=(0,-8,-30)),
            tube([(.074,.052,.128),(.094,.030,.070),(.098,.028,-.020),(.096,.062,-.110),(.086,.084,-.200)], [.012,.020,.020,.017,0], H, 6), tube([(.082,.020,.120),(.102,.002,.050),(.106,.004,-.05),(.100,.045,-.150)], [.012,.020,.019,0], HD, 5)),
        # swept back from a high forehead, strand by strand
        loft([(.080,.090,(.0,.102),0,-.010),(.118,.095,(.040,.108),0,-.006),(.142,.090,(.070,.103),0,-.004),(.168,.066,(.058,.082),0,-.004),(.186,.03,.04),(.192,.01,.01)], strand, 12, sq=2.1), *[tube([(x*.96,.090-6.5*x*x,.122),(x,.074-7*x*x,.158-3*x*x),(x*1.04,.015,.190-6.5*x*x),(x*1.02,-.060,.180-6*x*x),(x*.9,-.112+3*x*x,.110)], [.004,.017,.021,.021,.012], c, 6) for x, c in ((-.078,H),(-.052,HD),(-.026,H),(0,HL),(.026,HD),(.052,H),(.078,HD))],
        loft([(.112,.099,(.088,.112),0,-.004),(.115,.104,(.093,.117),0,-.004),(.129,.103,(.091,.116),0,-.004),(.132,.098,(.086,.111),0,-.004)], SV, 12, "metal", sq=2.1), stack([(0,.030),(.018,.004),(0,-.024),(-.018,.004)], [(1,0),(1,.008)], [SV], "metal", (0,.088,.122)), gem(.013, (0,.097,.122))]
    N = (0,.005,.835); head = grp(head, N, scale=1.17)
    hair = [sheet(lambda u, v: ((u-.5)*(.185-.03*v), -.105-.035*math.sin(math.pi*min(1,v*1.2))*(1-abs(u-.5))+.03*v-.018*math.cos((u-.5)*3)*(1 if v < .99 else .5)+.010*(-1)**round(u*6), .955-.34*v-(.035*(1-abs(u-.5)*2) if v > .99 else 0)), 6, 4, .030, lambda u, v: H if int(u*6) % 2 else HD)]
    # torso: white plate, narrow waist, sapphire heart
    body = [loft([(.52,.098,.078),(.58,.096,.078),(.66,.125,(.108,.095)),(.735,.150,(.118,.105)),(.79,.140,(.092,.095)),(.825,.07,.06)], WH, 10, "metal", sq=2.25), stack([(-.125,.05),(-.07,.085),(0,.066),(.07,.085),(.125,.05),(.105,-.045),(0,-.125),(-.105,-.045)], [(1,0),(1,.012),(.90,.022),(.86,.018),(.08,.042)], [GL,GL,GL,GL,WH,"ffffff"], "metal", (0,.098,.715), bend=1.8), gem(.030, (0,.137,.715)),
        *[loft([(z,.106-.0*i,.086),(z+.004,.113,.093),(z+.030,.112,.092),(z+.034,.104,.084)], None, 10, "metal", sq=2.25, pal=[WS,WH,WS]) for i, z in enumerate((.560,.594))], loft([(.505,.108,.090),(.510,.115,.097),(.548,.114,.096),(.553,.106,.088)], BL, 10), stack(hexo(.036,.034,True), [(1,0),(1,.014),(.75,.020)], [GL], "metal", (0,.090,.529)), stack([(0,.022),(.013,0),(0,-.022),(-.013,0)], [(1,0),(.4,.010)], [BL], "metal", (0,.110,.529)),
        loft([(.785,.110,.095),(.79,.118,.103),(.835,.092,.082),(.842,.084,.074)], None, 10, "metal", pal=[GL,WH,GL]), tube([(0,0,.80),(0,.008,.90)], [.056,.05], BD, 8), *both(lathe([(.034,0),(.034,.012),(.024,.018)], (.098,.093,.785), GL, 8, (-80,0,0), 0, "metal"), lathe([(.022,0),(.012,.012)], (.098,.108,.787), BL, 8, (-80,0,0), 0, "metal"))]
    # legs and skirts stand still: planted, left foot forward
    def leg(s, y, yaw):
        g = [tube([(0,0,.02),(.012,.006,-.10),(.014,.008,-.20)], [.070,.066,.050], NV, 8), loft([(-.42,.036,.040,.016,-.016),(-.41,.043,.047,.016,-.016),(-.30,.056,.062,.015,-.006),(-.225,.052,.056,.014,.004),(-.215,.044,.048,.014,.004)], None, 8, "metal", pal=[GL,WH,WH,GL]), stack([(-.040,.02),(0,.075),(.040,.02),(.034,-.03),(0,-.060),(-.034,-.03)], [(1,0),(1,.013),(.86,.020),(.3,.034)], [GL,GL,GL,WH,"ffffff"], "metal", (.014,.050,-.200), bend=3), stack([(-.05,.055),(.05,.055),(.046,-.04),(0,-.065),(-.046,-.04)], [(1,0),(1,.012)], [GL,GL,WH], "metal", (.010,.055,-.085), (-4,0,0), 2.4),
            loft([(-.065,.034,.040,0,.040),(-.02,.044,.050,0,.050),(.045,.048,.038,0,.038),(.10,.034,.024,0,.024),(.145,.006,.010,0,.012)], WH, 8, "metal", "y", sq=2.8, loc=(.016,-.014,-.475)), bx((.092,.022,.05), (.016,.034,-.475), GL, (-14,0,0), 0, (.72,1), "metal")]
        return grp([mir(o) for o in g] if s < 0 else g, (s*.070,y,.475), (0,0,yaw))
    lg0 = leg(1,-.030,-16)+leg(-1,.035,10)
    tab = [(-.055,0),(.055,0),(.070,-.24),(0,-.31),(-.070,-.24)]
    legs = lg0 + [loft([(.42,.120,.095),(.47,.128,.102),(.525,.112,.090)], NV, 10), stack(tab, [(1,0),(1,.010),(.86,.013)], [SV,SV,SV,BL], loc=(0,.108,.515), rot=(6,0,0)), stack([(0,.055),(.026,0),(.009,-.012),(.012,-.055),(-.012,-.055),(-.009,-.012),(-.026,0)], [(1,0),(1,.006)], [SV], "metal", (0,.144,.300), (6,0,0)), stack(tab, [(1,0),(1,.010)], [BD], loc=(0,-.104,.515), rot=(6,0,180)),
        *both(*[stack([(-.058,0),(.058,0),(.068,-.085),(.02,-.115),(-.05,-.085)], [(1,0),(1,.012),(.86,.018)], [GL,GL,GL,WH], "metal", (.126*math.cos(R_(a))+.020,.112*math.sin(R_(a)),z), (15,0,a-90), 2.2) for a, z in ((38,.520),(-8,.522),(-50,.520))])]
    [bpy.data.objects.remove(o) for o in []]
    def pauld():
        return [dome(.082, .085, WH, 10, GL, th=.018), loft([(-.075,.066,.072),(-.069,.074,.080),(-.028,.080,.086),(-.022,.074,.08)], None, 10, "metal", pal=[GL,WH,GL]), stack([(-.052,-.01),(.052,-.01),(.034,.030),(0,.055),(-.034,.030)], [(1,-.012),(1,.006)], [GL,GL,WH], "metal", (.030,0,.058), (-28,0,-90)), lathe([(.026,0),(.026,.012),(.017,.018)], (.030,.076,.030), GL, 8, (-66,0,-20), 0, "metal"), lathe([(.016,0),(.008,.010)], (.036,.092,.036), BL, 6, (-66,0,-20), 0, "metal")]
    P0, E0, H0 = (.165,0,.765), (.212,-.028,.640), (.216,.075,.555)
    up = lambda: [tube([(0,0,0),(.026,-.012,-.07),(.047,-.028,-.125)], [.048,.050,.042], BL, 8)]
    fo = lambda: [tube([(0,0,0),(.004,.10,-.08)], [.040,.032], BL, 8), loft([(-.118,.034,.034),(-.110,.042,.042),(-.030,.050,.050),(-.012,.056,.060),(-.006,.048,.05)], None, 8, "metal", rot=(51,0,0), pal=[GL,WH,WH,GL])]
    hl = Vector(H0)-Vector(E0)
    foreR = grp(fo()+grp(fist(.044, "aeb7c8", (90,0,0), kind="metal", dark="8d97ab"), tuple(hl)), E0); armR = grp(up()+grp(pauld(), (.004,0,.004), (0,20,0)), P0)
    m3 = lambda p: (-p[0],p[1],p[2]); lf = up()+grp(pauld(), (.004,0,.004), (0,20,0)); armL = grp([mir(o) for o in lf], m3(P0)); lg = fo(); foreL = grp([mir(o) for o in lg]+grp(fist(.044, "aeb7c8", (90,0,0), kind="metal", dark="8d97ab", side=-1), (0,hl.y,hl.z)), m3(E0))
    # spear: star of sapphire under a long leaf blade
    star = [(math.cos(R_(90+22.5*i))*(1.0 if i % 4 == 0 else .74 if i % 2 == 0 else .30), math.sin(R_(90+22.5*i))*(1.0 if i % 4 == 0 else .74 if i % 2 == 0 else .30)) for i in range(16)]
    sp_ = [tube([(0,0,.05),(0,0,1.10)], [.014,.015], SV, 6, "metal"), tube([(0,0,.42),(0,0,.70)], [.019,.019], BD, 6), *[lathe([(.020,0),(.026,.010),(.020,.020)], (0,0,z), GL, 6, bevel=0, kind="metal") for z in (.40,.70,1.02)], spike((0,0,.10),(0,0,0),.026,GL,4,"metal"), lathe([(.018,0),(.034,.04),(.020,.10)], (0,0,1.03), GL, 6, bevel=0, kind="metal"),
        stack(star, [(.10,-.034),(1,0),(.10,.034)], [GL,"f3d272","f3d272",GL], "metal", (0,0,1.17), (0,0,0), scale=.115), gem(.034, (0,.022,1.17)), gem(.034, (0,-.022,1.17), (0,0,180)),
        stack([(0,-.03),(.030,.02),(.052,.085),(.026,.13),(.020,.17),(0,.31),(-.020,.17),(-.026,.13),(-.052,.085),(-.030,.02)], [(.3,-.020),(1,0),(.3,.020)], [WS,"f4f7fb","f4f7fb",WS], "metal", (0,0,1.235)), *[stack([(0,.10),(.012,.0),(0,-.06),(-.012,.0)], [(1,0),(.5,.008)], ["fff"*2], "glow_magic", (0,q*.014,1.345), (0,0,0 if q > 0 else 180)) for q in (1,-1)]]
    sp_ = grp(sp_, (H0[0],H0[1],0))
    def cp(z0, z1, w0, w1, y0, y1, b0, b1, f0, f1, trim):   # two lengths of one cape, meeting exactly at the hinge
        return sheet(lambda u, v: ((u-.5)*(w0+(w1-w0)*v), y0+(y1-y0)*v-(b0+(b1-b0)*v)*(1-(2*u-1)**2)+(f0+(f1-f0)*v)*(-1)**round(u*8), z0+(z1-z0)*v), 8, 4, .014, lambda u, v: (SV if trim and v > .8 else (BL if int(u*8) % 2 else mix(BL,"black",.14))), lambda u, v: BD)
    c1 = cp(.800,.44,.27,.38,-.085,-.135,.022,.045,.005,.013,False); c2 = cp(.446,.045,.379,.50,-.134,-.225,.045,.062,.013,.018,True)
    r = Rig(1.0, {"Legs": (join(legs,"Legs"), None, (0,0,0)), "Body": (join(body,"Body"), None, (0,0,.52)), "Head": (join(head,"Head"), "Body", (0,0,.83)), "Hair": (join(hair,"Hair"), "Head", (0,-.09,.93)), "ArmR": (join(armR,"ArmR"), "Body", P0), "ForeR": (join(foreR,"ForeR"), "ArmR", E0), "Spear": (join(sp_,"Spear"), "ForeR", H0), "ArmL": (join(armL,"ArmL"), "Body", m3(P0)), "ForeL": (join(foreL,"ForeL"), "ArmL", m3(E0)), "CapeU": (join([c1],"CapeU"), "Body", (0,-.085,.80)), "CapeL": (join([c2],"CapeL"), "CapeU", (0,-.145,.45))}, legs="")
    r.hp = {"R": Vector(H0), "L": Vector(m3(H0))}; hip = (-.168,.052,.545); pl = (-1,-.75,.1); w = 2*math.pi; pole = (1,-.5,-.55); H1 = (.275,.115,.600); up_ = lambda P: P
    def idle(t):   # breathes, cape stirs, spear planted
        p = t/3.0; b = math.sin(w*p); q = lambda d: math.sin(w*p-d)
        return {"Body": {"loc": (0,0,.004*b), "rot": (1.0+1.2*b, 0, -4+1.2*q(.6))}, "Head": {"rot": (-1.2*q(.5), 0, 6+5*q(1.2))}, "Hair": {"rot": (-1+2*q(1.5), 0, 0)}, "CapeU": {"rot": (-2-2.0*q(1.0), 0, 1.5*q(1.7))}, "CapeL": {"rot": (-3-4.0*q(1.9), 0, 2.5*q(2.5))}, "hands": {"R": (H1, pole), "L": (hip, pl)}, "fix": {"Spear": (0,0,0)}}
    r.bake("idle", 3.0, idle); I = {k: v for k, v in idle(0).items()}
    def cast(t):   # gathers, raises the spear high, holds it blazing, brings it home with a stamp
        g = lambda n, *ks: {"rot": K(t, (0,I[n]["rot"]), *ks, (1.0,I[n]["rot"]))}
        return {"Body": {"loc": K(t,(0,(0,0,0)),(.18,(0,-.01,-.022)),(.46,(0,.012,.012),"o"),(.74,(0,.012,.012)),(.94,(0,0,-.012),"i"),(1.0,(0,0,0))), "rot": K(t,(0,I["Body"]["rot"]),(.18,(-9,0,-14)),(.46,(9,0,12),"o"),(.74,(10,0,13)),(.94,(-4,0,-6),"i"),(1.0,I["Body"]["rot"]))}, "Head": g("Head",(.18,(-8,0,10)),(.46,(14,0,-8),"o"),(.74,(15,0,-9)),(.94,(-2,0,6),"i")), "Hair": g("Hair",(.18,(6,0,0)),(.5,(-16,0,0)),(.74,(-8,0,0)),(.94,(8,0,0))),
            "CapeU": g("CapeU",(.18,(4,0,0)),(.5,(-24,0,0),"o"),(.74,(-15,0,0)),(.94,(2,0,0))), "CapeL": g("CapeL",(.20,(6,0,0)),(.54,(-24,0,0),"o"),(.76,(-15,0,0)),(.96,(4,0,0))),
            "hands": {"R": (K(t,(0,H1),(.18,(.26,.09,.50)),(.46,(.215,.13,1.06),"o"),(.74,(.215,.13,1.07)),(.94,H1,"i"),(1.0,H1)), pole), "L": (K(t,(0,hip),(.18,(-.20,.12,.50)),(.46,(-.36,.16,.66),"o"),(.74,(-.37,.17,.67)),(.96,hip),(1.0,hip)), pl)}, "fix": {"Spear": K(t,(0,(0,0,0)),(.18,(-10,0,0)),(.46,(7,-7,0),"o"),(.74,(8,-8,0)),(.94,(0,0,0),"i"),(1.0,(0,0,0)))}}
    r.bake("cast", 1.0, cast)
    finish("marshal", 1.05, [("idle",3.0),("cast",1.0)], (0,.0,.895), .52, gap=1.15, res=512, yaw=203, ip=5)
UNITS = dict(goblin=globals().get("goblin"), orc=globals().get("orc"), wolf_rider=globals().get("wolf_rider"), troll=globals().get("troll"), lich=globals().get("lich"), worker=globals().get("worker"), marshal=globals().get("marshal"))
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in ARGS if a.startswith("--only=")), list(UNITS))
    import traceback
    for n in only:
        try: UNITS[n]()
        except Exception: print("NOTE FAILED", n, traceback.format_exc().replace("\n", " | ")[-900:], flush=True)
