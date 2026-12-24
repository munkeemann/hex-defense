"""The landmarks of the growing land: python art/build.py wonders.py [--only=oak,pier_*] [--shots]   -> game/assets/wonders/<name>.glb (placed by game/scripts/wonders.gd)
One idea each. All stand on z = 0 unless said otherwise; the game looks at them from -Y, about 40 degrees down.
oak                   the Golden Oak, 8 units tall; its leaves are the material "leaf" (oak.gdshader), colour alpha = 1 - how far the wind moves it.  oak_litter_a..b leaves on the ground of one hexagon, oak_leaf one leaf in the air
fort_keep             the broken great tower of Fortress Rock on three hexagons, the corner they share in the middle; door to -Y, one stair and a banner inside.  fort_wall_a..e one edge of the rock (edge at y = +APO): three, two, one course, and two that step down
pier_a..c             piers of the giants' bridge, origin at the level of the DECK, so they hang down to the ground; +Y = toward the river. a with the stump of an arch, b broken, c a stump in the water
cutstone_a..b         fallen cut stones on one hexagon
wheat_a..b            one hexagon of wheat, never turned: the rows run on over the seams
slab_a..c             broad worn slabs for a ford in high water, along Y, their tops .19 above the ground
gem_a..c              crystal springs: great, middle, low
lily_a..b, vine_a..b, ore_a..b, elder, menhir_a..b, waypost, ward, pine      one small thing each for lands that lack a face"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from land import *
WON = {}
def won(name, **k):
    def g(f): WON[name] = (f, k); return f
    return g
V = Vector; UP = V((0, 0, 1))
def ca(a): return V((math.cos(a), math.sin(a), 0))
SAND = ("dfccad", "d1bc9d", "e6d6b9", "c7b194"); MOSS = ("66793a", "7d8f45", "566a33")          # warm pale stone: what hands have built stands apart from the grey ridges
def panel(m, q, c, e=.055, d=.030, top=.22, low=.30):
    """One dressed stone face, q = its corners counterclockwise from outside, first two below: a calm middle in a worn frame, lit above, dark below. 10 triangles."""
    q = [V(p) for p in q]; n = (q[1]-q[0]).cross(q[3]-q[0]).normalized(); mid = sum(q, V((0, 0, 0)))/4; wide = min((q[1]-q[0]).length, (q[3]-q[0]).length); e = min(e, wide*.3)
    I = [p+((q[(i+1) % 4]-p).normalized()+(q[i-1]-p).normalized())*e for i, p in enumerate(q)]; O = [m.v(p-n*d) for p in q]; J = [m.v(p) for p in I]; up = mix(c, "fff3dc", top); dn = mix(c, "3a3038", low)
    m.f(J, [dim(c, .06), dim(c, .06), lite(c, .05), lite(c, .05)], smooth=False)
    for i, k in enumerate((dn, mix(c, "3a3038", low*.4), up, mix(c, "fff3dc", top*.5))): j = (i+1) % 4; m.f((O[i], O[j], J[j], J[i]), [dim(k, .18), dim(k, .18), k, k], smooth=False)
def quad(m, q, c, moss=False): m.f([m.v(p) for p in q], c, smooth=False, sway=[1]*len(q) if moss else None)
def top_(m, q, c, R, moss=.0):
    """The top of a stone: pale, or grown over."""
    g = R.random() < moss; quad(m, q, mix(R.choice(MOSS), c, .12) if g else [lite(c, .16), lite(c, .22), lite(c, .12), lite(c, .2)][:len(q)], g)
def cut_box(m, at_, size, rot, c, R, moss=.0, e=.05):
    """A loose cut stone: five dressed faces."""
    M_ = Euler([rad(a) for a in rot]).to_matrix(); a, b, h = size[0]/2, size[1]/2, size[2]; Q = lambda x, y, z: V(at_)+M_ @ V((x*a, y*b, z*h)); up = (M_ @ UP).z
    for s in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): (x0, y0), (x1, y1) = s; panel(m, [Q(x0, y0, 0), Q(x1, y1, 0), Q(x1, y1, 1), Q(x0, y0, 1)], mix(c, "8a7c78", R.uniform(0, .25)), e, .022)
    if up > .2: panel(m, [Q(-1, -1, 1), Q(1, -1, 1), Q(1, 1, 1), Q(-1, 1, 1)], lite(c, .10), e, .022, .3, .05)
    else: panel(m, [Q(-1, 1, 0), Q(1, 1, 0), Q(1, -1, 0), Q(-1, -1, 0)], c, e, .022)
# ------------------------------------------------------------------ THE GOLDEN OAK
GOLDS = ("ffd34d", "f7b52a", "ee9a1c", "ffc638", "e4861a"); DEEP = "8c4712"
def limb(m, pts, rad_, n, R, c0="4d3626", c1="94704c", ribs=4, twist=.6):
    """Bark: deep furrows and pale ridges run along it."""
    P_ = [V(p) for p in pts]; rings = []; up = V((0, 1, .2)); cols = []
    for i, p in enumerate(P_):
        d = (P_[min(i+1, len(P_)-1)]-P_[max(i-1, 0)]).normalized(); s = d.cross(up)
        if s.length < .05: s = d.cross(V((1, 0, 0)))
        s.normalize(); u = s.cross(d); row = []; cl = []
        for k in range(n): a = 2*math.pi*k/n; w = math.cos(a*ribs+twist*i+1.3)*(.13 if n > 8 else .07); f = 1+w+R.uniform(-.03, .03); row.append(m.v(p+(s*math.cos(a)+u*math.sin(a))*rad_[i]*f)); cl.append(mix(c0, c1, max(0, min(1, .45+w*4+.10*R.uniform(-1, 1)))))
        rings.append(row); cols.append(cl); up = u
    for (a, ka), (b, kb) in zip(zip(rings, cols), zip(rings[1:], cols[1:])):
        for i in range(n): j = (i+1) % n; m.f((b[i], b[j], a[j], a[i]), [kb[i], kb[j], ka[j], ka[i]])
    m.f(rings[-1][::-1], c1)
LOBES = [(.10, .20, 6.55, 1.55), (1.60, .70, 5.85, 1.30), (-1.55, .85, 5.95, 1.36), (-.80, -1.05, 5.75, 1.18), (1.05, -.95, 5.30, 1.14), (.20, 2.00, 5.45, 1.20),
    (2.85, -.10, 4.75, 1.24), (2.15, 2.00, 4.55, 1.12), (-.75, 2.85, 4.45, 1.08), (-2.65, 1.65, 4.75, 1.22), (-2.90, -.55, 4.85, 1.24), (-1.95, -2.00, 4.42, 1.06), (1.95, -2.00, 4.12, 1.00), (.00, -.20, 5.35, 1.30),
    (3.95, .90, 3.80, .88), (3.55, -1.45, 3.50, .82), (-4.00, .75, 3.86, .92), (-3.55, -1.65, 3.66, .80), (1.10, 3.20, 3.78, .84), (-2.3, 3.0, 3.68, .82)]
FLAT = .70          # how flat a cloud is
@won("oak", oak=True)
def _():
    R = rng(12); m = P(); lean = lambda z: (.10*math.sin(z*1.1), .06*math.sin(z*.9+1))
    Z = (-.25, .0, .22, .50, .90, 1.40, 1.95, 2.45, 2.80, 3.10, 3.35); W = (1.30, 1.18, .98, .80, .68, .62, .60, .64, .62, .44, .12); limb(m, [(*lean(z), z) for z in Z], W, 20, R, ribs=5, twist=.34)          # the trunk, twisted by age
    for i in range(9):          # roots grip the isle
        a = 2*math.pi*i/9+R.uniform(-.16, .16); d = ca(a); s = V((-d.y, d.x, 0)); L = R.uniform(1.35, 1.95); w = R.uniform(-.32, .32)
        limb(m, [d*.50+UP*.62, d*.92+UP*.30+s*w*.3, d*(L*.78)+UP*.11+s*w, d*L+UP*(-.05)+s*w*1.5], (.30, .26, .16, .07), 6, R, ribs=2)
    top = V((*lean(2.8), 2.40))
    for i, k in enumerate((6, 9, 10, 12, 11, 7, 8, 0, 14, 16)):          # great arms, each into one cloud of leaves
        x, y, z, r = LOBES[k]; e = V((x, y, z-.12*r)); d = V((x, y, 0)); s = V((-d.y, d.x, 0)).normalized()*R.uniform(-.25, .25) if d.length > .3 else V((.2, 0, 0)); a = top+d.normalized()*.30 if d.length > .3 else top
        limb(m, [a-UP*.35, a+d*.22+UP*(.25+.10*(z-3.5))+s, a+(e-a)*.62+UP*.12+s*.6, e], (.44, .34, .21, .10), 7, R, ribs=3)
    hollow = [V((math.cos(a)*.17, 0, math.sin(a)*.30)) for a in [2*math.pi*i/8 for i in range(8)]]; m.f([m.v(p+V((.12, -.665, 1.42))) for p in hollow], "1d1210")          # an owl's hole, toward the player
    for i, p in enumerate(hollow): q = hollow[(i+1) % 8]; m.f([m.v(x) for x in (p+V((.12, -.665, 1.42)), p*1.38+V((.12, -.60, 1.42)), q*1.38+V((.12, -.60, 1.42)), q+V((.12, -.665, 1.42)))], ["5b4230", "a37f58", "a37f58", "5b4230"])
    m.obj("wood")
    # the crown: every cloud is a dark heart under a coat of leaves that overlap like feathers
    L = P(); N = []; T_ = []; C0 = V((0, 0, 4.6))
    def add(ids, cs, n, sway, uv=((2, 2),)*3): L.f(ids, cs, "leaf", sway=sway); N.append(n); T_.append(uv)
    for q, (x, y, z, r) in enumerate(LOBES):
        c = V((x, y, z)); hue = R.choice(GOLDS); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r*.84); ids = {v: L.v(c+V((v.co.x, v.co.y, v.co.z*FLAT*(.95 if v.co.z > 0 else .50)))) for v in bm.verts}
        for f in bm.faces: t = f.normal.z*.5+.5; add([ids[v] for v in f.verts], mix("7e3c0e", "c8781c", t), [f.normal.copy()]*3, [.25]*3)
        bm.free(); n = int(150*r*r); g = math.pi*(3-5**.5)
        for i in range(n):
            t = 1-(i+.5)/n*1.42; a = g*i+q; h = math.sqrt(max(0, 1-t*t)); d = V((math.cos(a)*h, math.sin(a)*h, t)); p = c+V((d.x, d.y, d.z*FLAT*(1 if t > 0 else .62)))*r*R.uniform(.92, 1.05)
            if any(k != q and ((p-V(o[:3]))*1).length < o[3]*.80 for k, o in enumerate(LOBES)): continue
            side = V((-d.y, d.x, 0)); side = side.normalized() if side.length > .05 else V((1, 0, 0)); down = side.cross(d).normalized()*-1; down = down if down.z < 0 or t > .95 else -down
            ln = R.uniform(.40, .56); tw = R.uniform(-1.25, 1.25); ax = (down*math.cos(tw)+side*math.sin(tw)).normalized(); ax = (ax+d*R.uniform(.10, .60)).normalized(); sd = ax.cross(d).normalized(); nn = sd.cross(ax); w = ln*.48; b = p-ax*ln*.40          # one sheet, a sprig of three lobed leaves: oak.gdshader cuts them out
            hi = max(0, min(1, .5+.55*t+.12*(z-4.7))); base = mix(R.choice(GOLDS), hue, R.uniform(.2, .8)); base = mix("cf6f1c", base, .30+.70*hi); base = mix(base, "e8641e", .5) if R.random() < .07 else base; tip = mix(base, "ffd95e", .10+.30*hi); foot = mix(base, "b45a10", .40)
            Q = [L.v(b-sd*w-nn*.05), L.v(b+sd*w-nn*.05), L.v(b+ax*ln+sd*w-nn*.05), L.v(b+ax*ln-sd*w-nn*.05)]; U_ = ((0, 0), (1, 0), (1, 1), (0, 1)); C_ = (foot, foot, tip, dim(tip, .05))
            nr = lambda pt: ((pt-c).normalized()*.62+(pt-C0).normalized()*.34+nn*.16+UP*.12).normalized()
            for f in ((0, 1, 2), (0, 2, 3)): add([Q[k] for k in f], [C_[k] for k in f], [nr(V(L.V[Q[k]])) for k in f], [.35 if k < 2 else 1 for k in f], [U_[k] for k in f])
    o = L.obj("leaves"); flat = [n for f in N for n in f]; o["n"] = 1; LEAF_N["leaves"] = flat
    uv = o.data.uv_layers.new(name="UVMap").data; [setattr(uv[i], "uv", q) for i, q in enumerate(q for f in T_ for q in f)]
LEAF_N = {}
def oakleaf(m, p, a, s, c, z, R, roll=0.0):
    """One lying oak leaf with three soft lobes a side."""
    d = ca(a); e = V((-d.y, d.x, 0)); pts = [(0, 0), (.30, .20), (.42, .13), (.62, .27), (.74, .14), (1.0, 0)]; up = [m.v(V(p)+d*x*s+e*y*s+UP*(z+(y*.35+abs(x-.5)*.10)*s+roll*y*s)) for x, y in pts]; dn = [up[0]]+[m.v(V(p)+d*x*s-e*y*s+UP*(z+(y*.35+abs(x-.5)*.10)*s-roll*y*s)) for x, y in pts[1:-1]]+[up[-1]]
    k = mix(c, "fff0a0", .35); m.f([dn[1], dn[2], dn[3], dn[4], up[5], up[4], up[3], up[2], up[1], up[0]], [c, c, k, c, k, c, k, c, c, dim(c, .3)], sway=[1]*10)
for i, n in enumerate("ab"):
    def f(i=i):
        R = rng(40+i); m = P(True)
        for k in range(17): a = R.uniform(0, 6.28); r = .80*math.sqrt(R.random()); oakleaf(m, ca(a)*r, R.uniform(0, 6.28), R.uniform(.15, .24), mix(R.choice(GOLDS), "b8631a", R.uniform(0, .5)), .018+.004*(k % 4), R)
        m.obj()
    won("oak_litter_"+n, ao=.2, reach=.1, ground=True, soft=.8)(f)
@won("oak_leaf", ao=0)
def _(): m = P(); oakleaf(m, (-.13, 0, 0), 0, .27, "ffc93e", 0, rng(3), .3); m.obj()
# ------------------------------------------------------------------ FORTRESS ROCK
def drum(m, cx, cy, Ro, th, n, course, crest, R, c0=0.0, holes=None, inner=True, moss=.5):
    """A round wall of dressed stones; crest(angle) = how high it still stands, holes(angle, z) = openings. Stones are left out whole, so the break runs in steps."""
    holes = holes or (lambda a, z: False); C = V((cx, cy, 0)); st = 2*math.pi/n; on = lambda k, i: 0 <= k and (k+.62)*course+R0[(k, i % n)] < crest(((i+.5+.5*(k % 2))*st+c0) % (2*math.pi)) and not holes(((i+.5+.5*(k % 2))*st+c0) % (2*math.pi), (k+.5)*course)
    top = int(8/course); R0 = {(k, i): R.uniform(-.16, .16) for k in range(top+1) for i in range(n)}
    for k in range(top):
        for i in range(n):
            if not on(k, i): continue
            a0 = (i+.5*(k % 2))*st+c0; a1 = a0+st; z0, z1 = k*course, (k+1)*course; c = mix(R.choice(SAND), "8d7f80", R.uniform(0, .20)); c = mix(c, "7c7562", .35) if k == 0 else c; b = .10*max(0, 1-k/3)          # it stands on a broader foot
            O0, O1, I0, I1 = C+ca(a0)*(Ro+b), C+ca(a1)*(Ro+b), C+ca(a0)*(Ro-th), C+ca(a1)*(Ro-th); z = lambda p, h: p+UP*h
            panel(m, [z(O0, z0), z(O1, z0), z(O1, z1), z(O0, z1)], c, .06, .034)
            if inner: quad(m, [z(I1, z0), z(I0, z0), z(I0, z1), z(I1, z1)], [dim(c, .34), dim(c, .34), dim(c, .20), dim(c, .20)])
            h = .5 if k % 2 else -.5; above = on(k+1, i+(0 if h > 0 else -1)) and on(k+1, i+(1 if h > 0 else 0))
            top_(m, [z(O0, z1), z(O1, z1), z(I1, z1), z(I0, z1)], c, R, 0 if above else moss)
            if not on(k, i+1): panel(m, [z(O1, z0), z(I1, z0), z(I1, z1), z(O1, z1)], c, .05, .02)
            if not on(k, i-1): panel(m, [z(I0, z0), z(O0, z0), z(O0, z1), z(I0, z1)], c, .05, .02)
def near_a(a, b): return abs((a-b+math.pi) % (2*math.pi)-math.pi)
PALE_ = ("f0d9ae", "e8cd9d", "f4e2bd", "e3c596")          # warm sandstone, far lighter than the crag it stands on
def ring_wall(m, Ro, th, n, course, crest, R, gone=lambda k, i: False, foot=.10, moss=.35):
    """A round wall of great dressed stones, n to a course; crest(i) = how many courses stand there. Each course is turned by half a stone, so the break goes up in clean steps."""
    st = 2*math.pi/n; on = lambda k, i: k >= 0 and k < crest((i+(.5 if k % 2 else 0)) % n) and not gone(k, i % n); top = 12
    for k in range(top):
        for i in range(n):
            if not on(k, i): continue
            a0 = (i-.5+.5*(k % 2))*st; a1 = a0+st; z0, z1 = k*course, (k+1)*course; c = mix(R.choice(PALE_), "b79a78", R.uniform(0, .16)); c = mix(c, "a08c6c", .30) if k == 0 else c; b = foot if k == 0 else 0
            am = (a0+a1)/2; O = [ca(a)*(Ro+b)/(1 if a != am else math.cos(st/2)**.5) for a in (a0, am, a1)]; I = [ca(a)*(Ro-th) for a in (a0, a1)]; z = lambda p, h: p+UP*h
            panel(m, [z(O[0], z0), z(O[1], z0), z(O[1], z1), z(O[0], z1)], c, .05, .03); panel(m, [z(O[1], z0), z(O[2], z0), z(O[2], z1), z(O[1], z1)], lite(c, .03), .05, .008)
            quad(m, [z(I[1], z0), z(I[0], z0), z(I[0], z1), z(I[1], z1)], [dim(c, .26), dim(c, .26), dim(c, .12), dim(c, .12)])
            h = 0 if k % 2 == 0 else 1
            if not (on(k+1, i-1+h) and on(k+1, i+h)):
                g = R.random() < moss; t = mix(R.choice(MOSS), c, .25) if g else lite(c, .24); quad(m, [z(O[0], z1), z(O[1], z1), z(O[2], z1), z(I[1], z1), z(I[0], z1)], t, g)
            for j, q in ((i+1, (O[2], I[1])), (i-1, (I[0], O[0]))):
                if not on(k, j): panel(m, [z(q[0], z0), z(q[1], z0), z(q[1], z1), z(q[0], z1)], lite(c, .05), .05, .02)
@won("fort_keep", ao=.42, reach=.8, ground=True)
def _():
    """On three hexagons round one corner. High at the back left, from there the break falls in one line to the right and to the front; a door toward the player, one stair inside, a torn banner on the tall wall."""
    R = rng(5); m = P(); n = 10; st = 2*math.pi/n; co = .72; back = rad(122)
    def crest(i): d = near_a(i*st, back); return max(1.0, 7.9-max(0, d-.50)*2.75)
    ring_wall(m, 1.46, .36, n, co, crest, R, lambda k, i: (k == 0 and i in (7, 8) and False) or (i == 7 and k < 2) or (k == 3 and i == 1))          # stone 7 looks to the front: the door. One stone out high on the right: a window
    N_ = 9          # the one stair, broad steps up along the wall to where a floor once was
    for i in range(N_):
        a = rad(-46+i*17); da = rad(17.6); z = .34*(i+1); r0, r1 = .52, 1.12; c = mix("e6d0a6", "d2b98f", R.random()); q = [ca(a)*r0, ca(a)*r1, ca(a+da)*r1, ca(a+da)*r0]; t = [p+UP*z for p in q]; bz = max(0, z-.80)
        quad(m, t, [lite(c, .30), lite(c, .30), lite(c, .12), lite(c, .12)]); quad(m, [q[0]+UP*bz, q[1]+UP*bz, t[1], t[0]], [dim(c, .30), dim(c, .30), dim(c, .10), dim(c, .10)]); quad(m, [q[3]+UP*bz, q[0]+UP*bz, t[0], t[3]], [dim(c, .34), dim(c, .34), dim(c, .14), dim(c, .14)])
    fl = [ca(2*math.pi*i/14)*1.14+UP*.05 for i in range(14)]; quad(m, fl, "c9ae84")
    # the banner of the old lords: faded blue with a gold sun, torn below; it hangs from a beam on the inner side of the tall wall
    a = back+.10; d = ca(a); e = V((-d.y, d.x, 0))*-1; o = d*1.02; X = (-.40, -.20, 0, .20, .40); Zt = 5.10; Zb = (3.05, 3.30, 2.80, 3.42, 3.10); rows = 5
    pt = lambda i, j: o+e*X[i]*(1-.05*j/rows)-d*(.05+.05*math.sin(i*1.7+j*.9)*j/rows)+UP*(Zt+(Zb[i]-Zt)*j/rows)
    for j in range(rows):
        for i in range(4): c = "d9ae4a" if i in (0, 3) and False else mix("3f6fd0", "6f97e0", .5-.12*j+.12*(i % 2)); quad(m, [pt(i, j+1), pt(i+1, j+1), pt(i+1, j), pt(i, j)], c)
    quad(m, [o-d*.10+e*x+UP*z for x, z in ((-.44, Zt-.10), (.44, Zt-.10), (.44, Zt+.02), (-.44, Zt+.02))], "f1c75c")
    for k in range(8): a_ = 2*math.pi*k/8; r_ = .17; ce = o-d*.125+UP*(Zt-.78); f_ = lambda t, r: ce+e*math.cos(t)*r+UP*math.sin(t)*r; m.f([m.v(f_(a_-.24, .10)), m.v(f_(a_, r_*1.25)), m.v(f_(a_+.24, .10)), m.v(ce)], "ffd566", smooth=False)
    m.obj(); beam_ = tube([tuple(o-e*.56+UP*Zt), tuple(o+e*.56+UP*Zt)], [.055, .055], "6b4a2f", 6)
    m = P()
    for x, y, s_, r in ((.98, -1.66, (.70, .50, .44), (0, 0, 24)), (-.10, -1.86, (.56, .42, .30), (0, 0, -20))): cut_box(m, (x, y, 0), s_, r, R.choice(PALE_), R, e=.06)          # only two stones fell to where one sees them
    m.obj()
def fortwall(seed, left, right, moss=.35):
    """A piece of the ring wall along the edge at y = +APO: one great stone to a course (two halves in every second); left, right = courses that stand at its two ends."""
    R = rng(seed); m = P(); y1, y0 = APO-.02, APO-.36; ch = .60; q = lambda x, y, z: V((x, y, z)); H = lambda x: left+(right-left)*(x+.5)
    for k in range(max(left, right)):
        for a, b in (((-.5, .5),) if k % 2 == 0 and left > k and right > k else ((-.5, 0), (0, .5))):
            if H((a+b)/2) < k+.7: continue
            c = mix(R.choice(PALE_), "b79a78", R.uniform(0, .16)); c = mix(c, "a08c6c", .25) if k == 0 else c; z0, z1 = k*ch-(.08 if k == 0 else 0), (k+1)*ch; up = H((a+b)/2) >= k+1.7
            panel(m, [q(a, y0, z0), q(b, y0, z0), q(b, y0, z1), q(a, y0, z1)], c, .06, .03); panel(m, [q(b, y1, z0), q(a, y1, z0), q(a, y1, z1), q(b, y1, z1)], c, .06, .03)
            if not up: g = R.random() < moss; quad(m, [q(a, y0, z1), q(b, y0, z1), q(b, y1, z1), q(a, y1, z1)], mix(R.choice(MOSS), c, .25) if g else lite(c, .10), g)
            panel(m, [q(b, y0, z0), q(b, y1, z0), q(b, y1, z1), q(b, y0, z1)], c, .05, .02); panel(m, [q(a, y1, z0), q(a, y0, z0), q(a, y0, z1), q(a, y1, z1)], c, .05, .02)
    m.obj()
for i, (n, h) in enumerate((("a", (3, 3)), ("b", (2, 2)), ("c", (1, 1)), ("d", (3, 2)), ("e", (2, 3)))): won("fort_wall_"+n, ao=.4, reach=.4, ground=True)(lambda i=i, h=h: fortwall(60+i, *h))
# ------------------------------------------------------------------ THE GIANTS' BRIDGE
PLAN = [(-.56, -.84), (.56, -.84), (1.34, 0), (.56, .84), (-.56, .84), (-1.34, 0)]          # a pier with a sharp nose up and down the river (x); the bridge runs along y
def pier(m, R, z0, z1, gone=lambda i, z: False, course=.62, batter=.10, foot=1.0):
    n = max(1, round((z1-z0)/course)); ch = (z1-z0)/n; S = []
    for i in range(6): a, b = V((*PLAN[i], 0)), V((*PLAN[(i+1) % 6], 0)); S.append((a, b))
    size = lambda z: 1+batter*(-z)/5.0; joints = [[(0, .5), (.5, 1)], [(0, .34), (.34, 1)]]; col_ = {}
    for k in range(n):
        lo, hi = z0+k*ch, z0+(k+1)*ch; base = lo < z0+foot; f0, f1 = size(lo)+(.12 if base else 0), size(hi)+(.12 if base else 0)
        for i, (a, b) in enumerate(S):
            if gone(i, hi): continue
            c = mix(R.choice(SAND), "857a80", R.uniform(0, .22)); c = mix(c, "6e6a58", .30) if base else c
            for u, v in ([(0, 1)] if i % 3 and (k+i) % 2 else joints[(k+i) % 2]): p, q = a.lerp(b, u), a.lerp(b, v); panel(m, [p*f0+UP*lo, q*f0+UP*lo, q*f1+UP*hi, p*f1+UP*hi], tone_(c, R), .065, .036)
        if base and lo+ch >= z0+foot:
            for a, b in S: quad(m, [a*f1+UP*hi, b*f1+UP*hi, b*size(hi)+UP*(hi+.05), a*size(hi)+UP*(hi+.05)], R.choice(MOSS) if R.random() < .5 else "cdbea4", False)
        for i, (a, b) in enumerate(S):          # what a broken course leaves open: a rough top, seen from above
            if gone(i, hi+ch) and not gone(i, hi) and k < n-1: quad(m, [a*f1+UP*hi, b*f1+UP*hi, UP*(hi-.04)], mix("c4b496", R.choice(MOSS), .5 if R.random() < .5 else 0))
    f = size(z1); return f
def tone_(c, R): return mix(c, R.choice(("ffffff", "4a4048")), R.uniform(0, .07))
def arch(m, R, y0, steps, w, spring=-1.75, half=4.6, thick=.50, upto=1.0, sgn=1, deck=True):
    """The beginning of an arch that sprang from the pier's face at y0: great wedge stones, and what is left of the deck on them."""
    rise = -spring-thick-.12; pt = lambda t, o: V((0, y0+half*(1-math.cos(t))*1.0, spring+rise*math.sin(t)))+V((0, -math.cos(t), math.sin(t)))*o*(1 if o else 0); T = [i*rad(9.2) for i in range(steps+1)]
    for i in range(steps):
        c = mix(R.choice(SAND[:2]), "8d7f80", R.uniform(0, .25)); a, b, d, e = pt(T[i], 0), pt(T[i+1], 0), pt(T[i+1], thick), pt(T[i], thick); ww = w+.05; X = V((ww/2, 0, 0))
        panel(m, [a+X, b+X, d+X, e+X], c, .05, .03); panel(m, [b-X, a-X, e-X, d-X], c, .05, .03); panel(m, [b+X, a+X, a-X, b-X], dim(c, .20), .06, .03)
        if i == steps-1: panel(m, [b-X, b+X, d+X, d-X], c, .06, .03); quad(m, [e-X, e+X, d+X, d-X], lite(c, .08))
        # the filling above the ring, up to the deck
        for s in (1, -1):
            q = [e+X*s*.94, d+X*s*.94, V((s*ww*.47, d.y, -.16)), V((s*ww*.47, e.y, -.16))]
            if d.z < -.20: panel(m, q if s > 0 else [q[1], q[0], q[3], q[2]], mix(c, "7d7272", .22), .05, .025)
    return pt(T[steps], thick*.5).y
def deck(m, R, y0, y1, w, rail=True, torn=True):
    """Broad paving at z = 0 with a low kerb of standing stones."""
    n = max(1, round((y1-y0)/.62)); Y = [y0+(y1-y0)*i/n for i in range(n+1)]
    for i in range(n):
        for s in (-1, 1):
            c = mix(R.choice(("cdbea2", "c2b296", "d6c8ae")), "9b8e80", R.uniform(0, .2)); e = R.uniform(-.16, .10) if torn and i == n-1 else 0; x0, x1 = (0, w/2) if s > 0 else (-w/2, 0); q = [V((x0, Y[i], .05)), V((x1, Y[i], .05)), V((x1, Y[i+1]+e, .05)), V((x0, Y[i+1]+e, .05))]; panel(m, q, lite(c, .1), .045, .022, .25, .2)
            quad(m, [q[1]-UP*.21, q[2]-UP*.21, q[2], q[1]] if s > 0 else [q[3]-UP*.21, q[0]-UP*.21, q[0], q[3]], dim(c, .12));
            if i == n-1: quad(m, [q[2]-UP*.21, q[3]-UP*.21, q[3], q[2]], dim(c, .16))
            if rail and R.random() < .72: h = R.choice((.26, .30, .16)); cut_box(m, (s*(w/2-.10), (Y[i]+Y[i+1])/2, .04), (.20, (Y[i+1]-Y[i])*.92, h), (0, 0, 0), c, R, e=.035)
DROP = -5.75          # the deck lies seven levels above the meadow: this deep a pier reaches, into the ground
@won("pier_a", ao=.5, reach=1.1)
def _():
    R = rng(3); m = P(); pier(m, R, DROP, -.42); f = 1.0
    for z, s in ((-2.02, 1.10), (-.42, 1.12)):          # two bands of corbels: where the arch springs, and under the deck
        q0 = [V((x, y, 0)) for x, y in PLAN]; h = .26
        for i in range(6): a, b = q0[i]*s, q0[(i+1) % 6]*s; panel(m, [a+UP*z, b+UP*z, b+UP*(z+h), a+UP*(z+h)], "cfc0a4", .04, .02); quad(m, [a+UP*(z+h), b+UP*(z+h), b/s*.96+UP*(z+h+.03), a/s*.96+UP*(z+h+.03)], lite("c8b89c", .2)); quad(m, [b+UP*z, a+UP*z, a/s+UP*(z-.12), b/s+UP*(z-.12)], dim("a99a86", .3))
    quad(m, [V((x*1.08, y*1.08, -.17)) for x, y in PLAN], "cdbea4", False)
    y = arch(m, R, .80, 7, 1.62, half=5.4, thick=.56); deck(m, R, -.84, y+.05, 1.66); deck(m, R, -2.25, -.84, 1.62, torn=False)
    quad(m, [V((-.81, -.84, -.16)), V((-.81, -2.25, -.16)), V((.81, -2.25, -.16)), V((.81, -.84, -.16))], "85786f"); m.obj()
def torn_pier(m, R, z0, hs, course=.62, foot=1.0):
    """A pier whose top fell: each of its six wedges still stands to its own height, whole stones all the way in."""
    n = round((max(hs)-z0)/course); C = V((0, 0, 0))
    for i in range(6):
        a, b = V((*PLAN[i], 0)), V((*PLAN[(i+1) % 6], 0)); kn = max(1, round((hs[i]-z0)/course)); nb = [round((hs[j]-z0)/course) for j in ((i-1) % 6, (i+1) % 6)]
        for k in range(kn):
            lo, hi = z0+k*course, z0+(k+1)*course; base = lo < z0+foot; f0, f1 = 1-lo*.02+(.12 if base else 0), 1-hi*.02+(.12 if base else 0); c = mix(R.choice(SAND), "857a80", R.uniform(0, .22)); c = mix(c, "6e6a58", .30) if base else c
            for u, v in (((0, .5), (.5, 1)) if (k+i) % 2 else ((0, .34), (.34, 1)) if i % 3 == 0 else ((0, 1),)): p, q = a.lerp(b, u), a.lerp(b, v); panel(m, [p*f0+UP*lo, q*f0+UP*lo, q*f1+UP*hi, p*f1+UP*hi], tone_(c, R), .065, .036)
            for s, e, j in ((0, a, 0), (1, b, 1)):
                if k >= nb[j]: q = [e*f0+UP*lo, C+UP*lo, C+UP*hi, e*f1+UP*hi]; panel(m, q if s else [q[1], q[0], q[3], q[2]], dim(c, .06), .06, .02)
            if k == kn-1: quad(m, [a*f1+UP*hi, b*f1+UP*hi, C+UP*(hi+.02)], [lite(c, .2), lite(c, .12), lite(c, .05)] if R.random() > .4 else mix(R.choice(MOSS), c, .60), False)
        f = 1-(z0+2*course)*.02; quad(m, [a*(f+.12)+UP*(z0+2*course), b*(f+.12)+UP*(z0+2*course), b*f+UP*(z0+2*course+.04), a*f+UP*(z0+2*course+.04)], R.choice(MOSS) if R.random() < .5 else "cdbea4")
@won("pier_b", ao=.5, reach=1.1)
def _():
    R = rng(9); m = P(); torn_pier(m, R, DROP, (-.42, -1.04, -2.28, -2.90, -1.66, -.42)); deck(m, R, -2.25, -.55, 1.62, torn=True); quad(m, [V((-.81, -.55, -.16)), V((-.81, -2.25, -.16)), V((.81, -2.25, -.16)), V((.81, -.55, -.16))], "85786f")
    cut_box(m, (.10, .30, -2.62), (.62, .46, .36), (10, -6, 24), SAND[2], R); m.obj()
@won("pier_c", ao=.45, reach=.7)
def _():
    """Only its foot still stands in the river; z = 0 is the deck that is gone. Three worn courses out of the water, sharp noses against the stream, of the fourth course only some stones"""
    R = rng(14); m = P(); W = -4.9-.28-.07; ch = .50; zs = [W-1.3, W-.12]+[W-.12+ch*(k+1) for k in range(3)]; J = [[(0, .5), (.5, 1)], [(0, .30), (.30, 1)]]; f = lambda k: 1.20-.045*k
    for k in range(4):
        lo, hi = zs[k], zs[k+1]
        for i in range(6):
            a, b = V((*PLAN[i], 0)), V((*PLAN[(i+1) % 6], 0)); c = mix(R.choice(SAND), "9a8a80", R.uniform(0, .18)); c = mix("4f5650", c, .25) if k == 0 else mix(c, "6e7a4c", .30) if k == 1 else c
            for u, v in ([(0, 1)] if i % 3 == 0 and k % 2 else J[(k+i) % 2]): p, q = a.lerp(b, u), a.lerp(b, v); panel(m, [p*f(k)+UP*lo, q*f(k)+UP*lo, q*f(k)*.985+UP*hi, p*f(k)*.985+UP*hi], tone_(c, R), .06, .034)
            quad(m, [a*f(k)*.985+UP*hi, b*f(k)*.985+UP*hi, b*f(k+1)*.97+UP*(hi+.03), a*f(k+1)*.97+UP*(hi+.03)], (R.choice(MOSS) if k == 1 or R.random() < .4 else lite(c, .2)))          # each course a hand further in
    hi = zs[4]; quad(m, [V((x, y, 0))*f(4)*.97+UP*(hi+.03) for x, y in PLAN], mix("b8a888", MOSS[0], .35))
    for x, y, s_, r in ((.62, .40, (.74, .52, .46), -56), (.16, .56, (.62, .40, .44), 0), (-.62, .42, (.70, .46, .24), 56), (-.56, -.40, (.56, .44, .40), -56)): cut_box(m, (x, y, hi), s_, (0, 0, r), SAND[R.randint(0, 2)], R, .35)          # what is left of the next course stands where it always stood
    for q in range(2):          # white water round its foot
        P_ = [V((x, y, 0)) for x, y in PLAN]; ring = [P_[i].lerp(P_[(i+1) % 6], t/4) for i in range(6) for t in range(4)]; N_ = len(ring)
        for i in range(N_):
            j = (i+1) % N_; w = lambda k: (.030+.022*math.sin(k*2.1+q)) if (k*5+q*3) % 7 > q*3 else .0; g = lambda k: f(0)+.05+.13*q+.02*math.sin(k*1.7+q*2)
            if w(i)+w(j) > 0: quad(m, [ring[i]*g(i)+UP*(W+.02), ring[i]*(g(i)+w(i)*1.6)+UP*(W+.02), ring[j]*(g(j)+w(j)*1.6)+UP*(W+.02), ring[j]*g(j)+UP*(W+.02)], "f2fbff")
    m.obj()
for i, (n, S) in enumerate((("a", ((-.12, .10, .92, .66, .56, (0, 0, 20)), (.55, -.32, .50, .44, .36, (0, 0, -34)), (-.05, .12, .60, .46, .34, (3, 5, -12)), (-.55, -.42, .40, .34, .28, (24, 0, 60)))), ("b", ((.10, .16, .98, .60, .50, (0, -16, 64)), (-.50, -.20, .54, .46, .40, (0, 0, 8)), (.42, -.50, .42, .36, .30, (0, 0, 40)))))):
    def f(i=i, S=S):
        R = rng(80+i); m = P()
        for k, (x, y, a, b, h, r) in enumerate(S): cut_box(m, (x, y, .54 if i == 0 and k == 2 else -.03), (a, b, h), r, SAND[(k+i) % 4], R)
        m.obj()
    won("cutstone_"+n, ao=.5, reach=.5, ground=True)(f)
# ------------------------------------------------------------------ wheat
for i, n in enumerate("ab"):
    def f(i=i):
        R = rng(100+i); m = P(); w = P(True); r = .955; lim = lambda x: min(r*APO, (r-abs(x))*R3)
        ring_ = [m.v(V((math.cos(rad(60*k)), math.sin(rad(60*k)), 0))*r+UP*.014) for k in range(6)]; m.fan(m.v(0, 0, .014), ring_, "c08a30", "bd9034")
        for k in range(-3, 4):          # rows along y, a quarter apart: they meet over the seams of the hexagons
            x = k*.25+.0; Y = lim(x)-.03
            if Y < .1: continue
            N = max(2, int(2*Y/.17)); ys = [-Y+2*Y*j/N for j in range(N+1)]; H = [.235+.035*math.sin(y*3.1+x*2+i)+R.uniform(-.02, .02) for y in ys]; g = [mix("d9a236", "ecc058", .5+.5*math.sin(y*1.7+x*1.3+i*2)*.8) for y in ys]
            A = [w.v(x+R.uniform(-.015, .015), y, h) for y, h in zip(ys, H)]; B = [[w.v(x+s*.122, y, .03) for y in ys] for s in (-1, 1)]
            for j in range(N):
                for s, b in ((0, B[0]), (1, B[1])): q = (A[j], A[j+1], b[j+1], b[j]); cs = [g[j], g[j+1], "cc9230", "cc9230"]; sw = [.45, .45, 0, 0]; w.f(q if s else q[::-1], cs if s else cs[::-1], sway=sw if s else sw[::-1])
                y = (ys[j]+ys[j+1])/2; h = (H[j]+H[j+1])/2; dx = R.uniform(-.03, .05)          # two ears lean out of the row, the same way everywhere
                for q in (-1, 1): p = V((x+q*.045, y+q*.03, h-.05)); t = p+V((.075+dx, .05, .125+R.uniform(0, .04))); s = V((.026, -.026, 0)); w.f([w.v(p), w.v(p.lerp(t, .5)+s), w.v(t), w.v(p.lerp(t, .5)-s)], [g[j], lite(g[j], .08), "f6dc92", lite(g[j], .12)], sway=[.4, .7, 1, .7])
        m.obj("soil"); w.obj("wheat")
    won("wheat_"+n, ao=.18, reach=.25, ground=True, soft=.75)(f)
# ------------------------------------------------------------------ a ford through high water
for i, n in enumerate("abc"):          # c = the two that lead in over the bank, from the edge at +Y
    def f(i=i):
        R = rng(120+i); m = P(); y = -.80 if i < 2 else -.20
        for k in range(3 if i < 2 else 2):
            L = (.56, .50, .54)[(k+i) % 3]; w = R.uniform(.40, .50); c = R.choice(("d3c6b0", "c5b7a4", "cbbfae")); pts = []
            for q in range(8): a = 2*math.pi*(q+.5)/8; pts.append(V((math.copysign(min(1, abs(math.cos(a))*1.25), math.cos(a))*w+R.uniform(-.03, .03), y+L/2+math.copysign(min(1, abs(math.sin(a))*1.25), math.sin(a))*L*.48+R.uniform(-.02, .02), 0)))
            ce = sum(pts, V((0, 0, 0)))/8; T = [m.v(ce+(p-ce)*.90+UP*.19) for p in pts]; E = [m.v(p+UP*.145) for p in pts]; D = [m.v(ce+(p-ce)*1.04-UP*.30) for p in pts]; m.fan(m.v(ce+UP*.195), T, lite(c, .10), lite(c, .04)); m.strip(T, E, lite(c, .35), lite(c, .15)); m.strip(E, D, c, "6b6a6e"); y += L+.035
        m.obj()
    won("slab_"+n, ao=.35, reach=.3)(f)
# ------------------------------------------------------------------ crystal springs
def gem(name, spec, pool, seed):
    @won(name, ao=.45, reach=.6, ground=True)
    def _():
        R = rng(seed); m = P()
        for (x, y, dx, dy, l, r) in spec:
            b = V((x, y, -.12)); t = V((x+dx, y+dy, l)); d = (t-b).normalized(); u = d.cross(V((.3, 1, .1))).normalized(); w = d.cross(u); ph = R.random()*6; L = (t-b).length; rg = lambda q, s: [m.v(b+d*(q*L+R.uniform(-.03, .03)*L)+(u*math.cos(ph+math.pi*k/3)+w*math.sin(ph+math.pi*k/3))*r*s) for k in range(6)]
            lo, hi, tp = rg(0, .74), rg(.72, 1), m.v(t+u*r*.10); cs = ["8fdcff", "2f7fe0", "c8f2ff", "3a8eea", "62bfff", "2a66cc"]; kd = (1, 3) if R.random() < .5 else (0, 4)
            for k in range(6): j = (k+1) % 6; g = "glow_mana" if k in kd and l > .5 else "vc"; m.f((hi[k], hi[j], lo[j], lo[k])[::-1], [lite(cs[k], .12), lite(cs[k], .12), mix(cs[k], "173f96", .6), mix(cs[k], "173f96", .6)][::-1], g, False); m.f((hi[k], tp, hi[j])[::-1], mix(cs[k], "ffffff", .50), "vc", False)
        m.obj("gems"); q = P()
        for k in range(pool): a = 2*math.pi*k/pool+R.uniform(-.2, .2); r = R.uniform(.62, .78); stone(q, math.cos(a)*r, math.sin(a)*r, 0, R.uniform(.12, .24), R, R.choice(("7d8092", "8d91a2", "6a6d80")), .75, big=True)
        q.obj("stones")
gem("gem_a", [(0, .1, .10, .12, 2.75, .34), (.36, -.12, .52, -.10, 1.75, .23), (-.36, .02, -.50, .06, 2.05, .26), (.02, -.42, .06, -.40, 1.20, .19), (-.22, .46, -.26, .34, 1.45, .20), (.34, .40, .42, .30, 1.15, .17), (-.52, -.34, -.30, -.24, .80, .14), (.62, -.40, .24, -.18, .66, .12)], 7, 3)
gem("gem_b", [(.05, .05, -.22, .05, 1.70, .26), (-.36, .12, -.40, .10, 1.10, .19), (.38, -.10, .40, -.16, 1.25, .20), (.0, -.40, .02, -.34, .80, .15), (.24, .42, .26, .30, .90, .15), (-.42, -.34, -.24, -.22, .55, .11)], 7, 7)
gem("gem_c", [(.10, .0, .30, .02, 1.00, .18), (-.26, .16, -.26, .14, .78, .15), (.02, -.34, -.04, -.26, .62, .13), (.42, .30, .20, .18, .52, .10), (-.48, -.20, -.18, -.12, .42, .09)], 6, 11)
# ------------------------------------------------------------------ small things
for i, (n, S) in enumerate((("a", ((-.30, .22, .26), (.20, .34, .20), (.02, -.20, .23), (-.46, -.22, .15), (.46, -.12, .16))), ("b", ((.26, -.10, .25), (-.12, .20, .21), (-.36, -.16, .17), (.10, .46, .15))))):
    def f(i=i, S=S):          # water lilies: round pads with one notch, on every second a flower. z = 0 is the water
        R = rng(140+i); m = P(True)
        for k, (x, y, r) in enumerate(S):
            a0 = R.uniform(0, 6.28); c = R.choice(("5f9a3c", "6fa843", "4f8a3a")); q = [m.v(x+math.cos(a0+.35+j*(5.58/9))*r, y+math.sin(a0+.35+j*(5.58/9))*r, .030) for j in range(10)]; ce = m.v(x, y, .018)
            for j in range(9): m.f((ce, q[j], q[j+1]), [dim(c, .15), lite(c, .10), lite(c, .10)])
            if k % 2 == 0:
                for w, (rr, h, nn, cc) in enumerate(((.115, .05, 7, "f6b8cf"), (.075, .10, 5, "ffe3ec"))):
                    for j in range(nn): a = 2*math.pi*j/nn+w*.4; d = ca(a); s = V((-d.y, d.x, 0))*rr*.34; o = V((x, y, .03)); m.f([m.v(o+d*.012), m.v(o+d*rr*.6+s+UP*h*.6), m.v(o+d*rr+UP*h), m.v(o+d*rr*.6-s+UP*h*.6)], [dim(cc, .15), cc, lite(cc, .5), cc])
                m.fan(m.v(x, y, .10), [m.v(x+math.cos(2*math.pi*j/5)*.03, y+math.sin(2*math.pi*j/5)*.03, .075) for j in range(5)], "ffd35a", "e8a02c")
        m.obj()
    won("lily_"+n, ao=.2, reach=.1, soft=.8)(f)
for i, n in enumerate("ab"):
    def f(i=i):          # green curtains over the brink of a shelf: from the edge at y = +APO, z = 0, down the wall
        R = rng(150+i); m = P(True); N = 5
        for q in range(N):
            x = -.40+.80*q/(N-1)+R.uniform(-.05, .05); L = (1.0, 1.9, 1.35, .8, 1.6, 1.1)[(q+i*2) % 6]*R.uniform(.9, 1.1); o = APO+.05; k = int(L/.125)
            for j in range(k):
                t = j/k; z = .07-L*t; s = .155*(1-.45*t)*R.uniform(.9, 1.15); c = mix(R.choice(("3f6f2e", "578836", "35602b")), "a9c85c", .45*(1-t)*R.random()+.08); xx = x+.045*math.sin(j*.8+q)
                for u in (-1, 1): a = V((xx, o+.02*(j % 2), z)); m.f([m.v(a), m.v(a+V((u*s*.95, .050, -s*.20))), m.v(a+V((u*s*.50, .075, -s*1.35))), m.v(a+V((0, .02, -s*.9)))], [lite(c, .05), lite(c, .18), dim(c, .12), dim(c, .05)], sway=[.1*t, .4*t, .5*t, .3*t])
        for j in range(5): clump(m, -.40+.2*j, APO-.05, 4, .12, R)
        m.obj()
    won("vine_"+n, ao=.25, reach=.15, soft=.6)(f)
for i, (n, S) in enumerate((("a", ((-.10, .10, .46), (.42, -.30, .30), (-.52, -.34, .24))), ("b", ((.14, .06, .42), (-.44, .20, .30), (.10, -.52, .24), (.62, .30, .18))))):
    def f(i=i, S=S):          # dark rock split open: copper and gold grow out of it
        R = rng(160+i); T = ("f6b73c", "d9822b", "ffdc7a", "e39a34", "f9c95a", "b9641f")
        for k, (x, y, r) in enumerate(S): boulderm(x, y, r*1.05, 20+i*7+k, c="8a8490", cover=.8, sink=.34, sq=(1.10, .95, .90), detail=1)
        m = P()
        for q, (x, y, r) in enumerate(S):
            for k in range(5 if r > .35 else 2):
                a = 1.25*k+q+R.uniform(-.2, .2); t = V((math.cos(a)*.52, math.sin(a)*.52, 1)) if k else V((.08, -.10, 1)); d = t.normalized(); L = r*R.uniform(1.05, 1.3)*(1.35 if k == 0 else 1); w = r*(.33 if k == 0 else .24); b0 = V((x, y, r*.42))+V((d.x, d.y, 0))*r*.35; u = d.cross(V((.3, 1, .1))).normalized(); v = d.cross(u); ph = R.random()*6
                rg = lambda z, f: [m.v(b0+d*z+(u*math.cos(ph+math.pi*j*.4)+v*math.sin(ph+math.pi*j*.4))*w*f) for j in range(5)]; lo, hi, tp = rg(0, .85), rg(L*.72, 1), m.v(b0+d*L)
                for j in range(5): e = (j+1) % 5; c = T[(j+k) % 6]; m.f((lo[k_] if False else lo[j], lo[e], hi[e], hi[j]), [dim(c, .35), dim(c, .35), c, c], "metal", False); m.f((hi[j], hi[e], tp), lite(c, .35), "metal", False)
        m.obj("ore")
    won("ore_"+n, ao=.4, reach=.35, ground=True)(f)
@won("elder", ao=.45, reach=.8, ground=True)
def _():
    """One of the oldest trees of the wood: a fir three times as high as the others, on roots like claws, with moss hanging from its boughs"""
    R = rng(170); m = P(); limb(m, [(0, 0, -.1), (0, 0, .25), (.03, .02, .9), (.05, .0, 1.8), (.02, .0, 3.2)], (.46, .32, .24, .20, .10), 10, R, "3c2a20", "7d5f44", 4)
    for i in range(7): a = 2*math.pi*i/7+R.uniform(-.2, .2); d = ca(a); s = V((-d.y, d.x, 0))*R.uniform(-.2, .2); limb(m, [d*.20+UP*.34, d*.50+UP*.14+s*.4, d*.86-UP*.04+s], (.14, .11, .04), 5, R, "3c2a20", "7d5f44", 2)
    m.obj("trunk"); w = P()
    for k, (z, r, h) in enumerate(((1.00, 1.12, .95), (1.62, 1.00, .95), (2.25, .82, .92), (2.86, .62, .88), (3.42, .40, .92))):
        n = 9 if k < 3 else 7; ap = w.v(.03, 0, z+h); ph = R.random()*6; rim, mid = [], []
        for i in range(2*n): a = ph+math.pi*i/n; o = i % 2 == 0; q = r*(R.uniform(.95, 1.15) if o else .66); rim.append(w.v(math.cos(a)*q, math.sin(a)*q, z-(R.uniform(.16, .28) if o else .02))); mid.append(w.v(math.cos(a)*r*(.52 if o else .44), math.sin(a)*r*(.52 if o else .44), z+h*(.34 if o else .28)))
        dk, md, tp = "1f4430", "2f6040", mix("6f9a4c", "a8c25a", k*.16); w.fan(ap, mid, mix(md, tp, .4), md); w.strip(mid, rim, md, lambda i: tp if i % 2 == 0 else dk); u = w.v(.03, 0, z+.10)
        for i in range(2*n): w.f((u, rim[(i+1) % (2*n)], rim[i]), "142d22")
        for i in range(0, 2*n, 4): p = V(w.V[rim[i]])*.96; L = R.uniform(.22, .40); [w.f([w.v(p+V((s*.05, 0, .03))), w.v(p+V((0, .03, -L))), w.v(p+V((-s*.02, .05, .03)))], ["8fa860", "b4c47c", "8fa860"], sway=[.1, .6, .1]) for s in (1, -1)]
    w.obj("boughs")
def menhir(m, R, x, y, h, w, t, yaw, lean, c, capped=.5):
    """One tall rough stone."""
    M_ = Euler((rad(lean), 0, rad(yaw))).to_matrix(); lv = ((-.12, 1.0), (.25, 1.08), (.62, 1.0), (.88, .84), (1.0, .46)); rings = []
    for z, s in lv: rings.append([m.v(V((x, y, 0))+M_ @ V((math.cos(rad(45*i+22))*w*s*R.uniform(.93, 1.05), math.sin(rad(45*i+22))*t*s*R.uniform(.88, 1.08), z*h+math.cos(rad(45*i+22))*w*(.10 if z > .95 else .34 if z > .5 else 0)))) for i in range(8)])
    for k, (a, b) in enumerate(zip(rings, rings[1:])): m.strip(b, a, [dim(c, .1), c, lite(c, .12), lite(c, .28)][k], [dim(c, .35), dim(c, .1), c, lite(c, .12)][k], smooth=False)
    m.f(rings[-1], mix("93a552", c, .45) if R.random() < capped else lite(c, .3), smooth=False)
for i, (n, h) in enumerate((("a", 1.60), ("b", 1.10))):
    def f(i=i, h=h): R = rng(180+i); m = P(); menhir(m, R, 0, 0, h, .33, .24, 12*i, 4-6*i, ("cdbfa6", "bfb09a")[i], 1); [stone(m, x, y, 0, .10, R, "b4a892", .7, big=True) for x, y in ((.30, -.16), (-.26, -.22))]; m.obj()
    won("menhir_"+n, ao=.4, reach=.5, ground=True)(f)
@won("waypost", ao=.45, reach=.5, ground=True)
def _():
    """Where the road parts: a crooked old post in a heap of stones, two boards that point two ways"""
    R = rng(190); tube([(0, 0, -.1), (.03, .01, .7), (.0, .0, 1.62)], [.085, .070, .060], "6b4a2f", 7); cone(.12, .15, (.0, 0, 1.58), "8a6540", 7)
    for z, yaw, L, c in ((1.30, 24, .82, "b98a55"), (.98, 164, .74, "a97b4a")):
        o = prism([(-.14, -.10), (L-.20, -.115), (L, .0), (L-.20, .115), (-.14, .10)], .055, (0, 0, 0), c, bevel=.014); place(o, (.01, -.075 if yaw < 90 else -.07, z), (0, 0 if yaw < 90 else 180, 0)); place(o, (0, 0, 0), (0, 0, yaw-(0 if yaw < 90 else 180))); vary(o, .05, int(L*50))
    m = P(); [stone(m, x, y, 0, r, R, c, .7, big=True) for x, y, r, c in ((.16, -.10, .15, "b4aba0"), (-.15, -.12, .13, "a29a96"), (.02, .17, .14, "aaa29c"), (-.02, -.24, .09, "c0b6a8"), (.24, .10, .09, "9a928e"))]; m.obj()
@won("ward", ao=.4, reach=.5, ground=True)
def _():
    """A boundary stone taller than a man on a horse: a squared pale slab with a sloping head, a sun cut into it, on a low step"""
    R = rng(200); m = P(); cut_box(m, (0, 0, -.06), (1.02, .78, .22), (0, 0, 0), "d8c49c", R); lv = ((.14, .36, .22), (1.35, .33, .20), (2.05, .29, .17)); c = "ead3a6"
    for (z0, a0, b0), (z1, a1, b1), k in zip(lv, lv[1:], (.0, .04)):
        q = lambda x, y, z, a, b: V((x*a, y*b, z))
        for (x0, y0), (x1, y1) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): panel(m, [q(x0, y0, z0, a0, b0), q(x1, y1, z0, a0, b0), q(x1, y1, z1, a1, b1), q(x0, y0, z1, a1, b1)], lite(c, k), .05, .02)
    a, b, z = .29, .17, 2.05; T = [V((-a, -b, z)), V((a, -b, z+.24)), V((a, b, z+.24)), V((-a, b, z))]; B_ = [V((x, y, z)) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))]; quad(m, T, mix(MOSS[1], c, .30), True); m.f([m.v(p) for p in (B_[0], B_[1], T[1])], c, smooth=False); quad(m, [B_[1], B_[2], T[2], T[1]], c); m.f([m.v(p) for p in (B_[2], B_[3], T[2])], c, smooth=False)
    
    for k in range(8): a_ = 2*math.pi*k/8; f_ = lambda t, r: V((math.cos(t)*r, -.212, 1.42+math.sin(t)*r)); m.f([m.v(f_(a_-.26, .085)), m.v(f_(a_, .20)), m.v(f_(a_+.26, .085)), m.v(V((0, -.212, 1.42)))], "7a5a34", smooth=False)          # the sun of the old lords, as on the banner of the fortress
    m.obj()
@won("pine", ao=.35, reach=.6, ground=True)
def _():
    """One old pine on bare rock: the wind has bent it to +X, its needles lie in flat clouds"""
    R = rng(210); m = P(); path = [(0, 0, -.08), (-.06, .02, .35), (-.04, .0, .85), (.14, -.02, 1.35), (.48, .0, 1.78), (.90, .02, 2.02)]; limb(m, path, (.24, .17, .14, .12, .09, .05), 8, R, "4a2f22", "9a6d48", 3)
    for a in (0.6, 2.4, 4.1, 5.4): d = ca(a); limb(m, [d*.10+UP*.18, d*.32+UP*.05, d*.55-UP*.05], (.09, .06, .02), 5, R, "4a2f22", "9a6d48", 2)
    for p, q in (((-.02, 0, .95), (-.52, .10, 1.22)), ((.10, 0, 1.28), (.30, -.50, 1.42)), ((.30, 0, 1.55), (.20, .50, 1.80))): limb(m, [p, tuple((V(p)+V(q))/2+UP*.04), q], (.07, .05, .03), 5, R, "4a2f22", "9a6d48", 2)
    m.obj("wood"); w = P()
    for x, y, z, r in ((1.00, .02, 2.06, .62), (.30, .14, 2.22, .58), (.66, -.28, 1.86, .50), (-.56, .12, 1.36, .50), (.30, -.60, 1.46, .46), (.20, .56, 1.86, .52)):
        n = 7; ph = R.random()*6; ap = w.v(x-.04*r, y, z+.52*r+.06); rim, mid = [], []
        for i in range(2*n): a = ph+math.pi*i/n; o = i % 2 == 0; k = r*(R.uniform(.98, 1.08) if o else .90); rim.append(w.v(x+math.cos(a)*k*1.12, y+math.sin(a)*k, z-(.03 if o else -.02))); mid.append(w.v(x+math.cos(a)*r*.70, y+math.sin(a)*r*.66, z+.36*r+.03))
        dk, md, tp = "1f4634", "2f6445", "7aa050"; w.fan(ap, mid, tp, mix(md, tp, .55)); w.strip(mid, rim, mix(md, tp, .40), lambda i: md if i % 2 == 0 else dk); u = w.v(x, y, z-.02)
        for i in range(2*n): w.f((u, rim[(i+1) % (2*n)], rim[i]), "1b3a24")
    w.obj("needles")
# ------------------------------------------------------------------
def finish_won(name, ao=.45, reach=.5, ground=False, soft=None, oak=False):
    if name.startswith("pier"):          # its paving lies a hand above the rock, clear of the line the tile shader draws round every hexagon
        for o in bpy.context.scene.objects:
            if o.type == "MESH":
                for v in o.data.vertices: v.co.z += .07
    if oak: shade_all(ao=.42, reach=.8, ground=False)
    else: shade_all(ao=ao, reach=reach, ground=ground)
    if soft: soften(soft)
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
        if o.name.startswith("leaves"): o.data.normals_split_custom_set(LEAF_N["leaves"])
        if "sw" in o.data.attributes:
            w = [a.value for a in o.data.attributes["sw"].data]; la = o.data.color_attributes["Col"].data
            for i, q in enumerate(w): c = la[i].color; la[i].color = (c[0], c[1], c[2], 1-min(1, q))
            o.data.attributes.remove(o.data.attributes["sw"])
        elif len(o.data.color_attributes):
            pass
    obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    if len(obs) > 1: join(obs, name)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(WON)); only = [k for k in WON if any(k == o or (o.endswith("*") and k.startswith(o[:-1])) for o in only)]
    VIEW = {"oak": ((0, 0, 3.7), 19), "fort_keep": ((0, 0, 1.5), 11), "pier_a": ((0, .3, -2.6), 15), "pier_b": ((0, .3, -2.6), 15), "pier_c": ((0, 0, -4.6), 8), "elder": ((0, 0, 2.0), 10)}
    for n in only:
        reset(); f, kw = WON[n]; f(); finish_won(n, **kw)
        if "--shots" in sys.argv: t, d = VIEW.get(n, ((0, 0, .5), 5.5)); shot("w_"+n, t, d, 20, 34, (640, 640), ground=n not in ("oak", "fort_keep", "pier_a", "pier_b", "pier_c", "vine_a", "vine_b"))
        export("wonders", n)
