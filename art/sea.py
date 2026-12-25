"""What the blue towers of the Tide Admiral share (art/sw14.py, art/sw15.py): round bodies along a line (worm), beds of wet sand, water, merfolk, shells, coral, pearls.
Blue wears deep sea leather, teal, cream shell, coral red, pearl; warm wet sand under it. Nothing stands on a plate: the ground is what the thing itself has pressed into the land."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import shade_big, hexes, cpu
from spear import smooth, rail, lit, put, rot
import shapes
SAND, SANDL, SANDW = "d9c08c", "ecd9ae", "a98f66"; TEAL, TEALL, TEALD = "1f8a90", "4fc0b8", "14585f"; SEA, SEAL, SEAD = "2a5f9e", "4d8fce", "173a68"; CREAM, CREAMD = "f2e6c8", "cdb88e"; CORAL, CORALL, CORALD = "ea6a52", "ffa184", "b53f35"
PEARL = "f3f0ec"; WATER, WATERL, FOAM = "2aa3ad", "7fe0da", "effbfa"; DRIFT, DRIFTD, DRIFTL = "8c7a62", "5f5243", "b8a688"; KELP, KELPL = "3f7d4c", "7bb35f"; BRONZE = "b9853f"; SKIN = "8fc3b0"; STONE, STONEL, STONED = "8f9aa3", "b9c3c8", "636d78"
def line(P, n):
    """A soft line through the points, n+1 of them."""
    P = [V(p) for p in P]; Q = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; out = []
    for k in range(n+1):
        t = k/n*(len(P)-1); i = min(int(t), len(P)-2); u = t-i; a, b, c, d = Q[i:i+4]; out.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    return out
def ease(R, u):
    """A number out of a list spread evenly over 0 to 1, or out of [(u, number), ...]."""
    if not hasattr(R, "__len__"): return R
    if hasattr(R[0], "__len__"): return float(smooth(R, u)[0])
    t = u*(len(R)-1); i = min(int(t), len(R)-2); return R[i]+(R[i+1]-R[i])*(t-i)
def worm(P, R, c, sides=10, n=14, flat=1.0, up=UP, kind="vc", ends=(True, True), wide=1.0):
    """A round body along a soft line. R: its radius (number, list, or [(u, r)]); c(u, a) = the colour at u of its length, a = -1 belly .. 1 back. flat = height by width."""
    L = line(P, n) if n else [V(p) for p in P]; n = len(L)-1; mb = MB(); ring_ = []; cs = []
    for i, p in enumerate(L):
        d = (L[min(i+1, n)]-L[max(i-1, 0)]).normalized(); s = d.cross(V(up)); s = s if s.length > .05 else d.cross(V((0, 1, 0))); s.normalize(); w = s.cross(d); r = max(.0015, ease(R, i/n)); A = [2*math.pi*(k+.5)/sides for k in range(sides)]
        ring_.append([p+s*math.cos(a)*r*wide+w*math.sin(a)*r*flat for a in A]); cs.append([c(i/n, math.sin(a)) if callable(c) else col(c) for a in A])
    for i in range(n):
        for k in range(sides): j = (k+1) % sides; q = (ring_[i][k], ring_[i][j], ring_[i+1][j], ring_[i+1][k]); mb.face(q, [cs[i][k], cs[i][j], cs[i+1][j], cs[i+1][k]], sum(q, V())/4-(L[i]+L[i+1])/2)
    for e, i, f in ((ends[0], 0, 1), (ends[1], n, n-1)):
        if e: mb.face(ring_[i], cs[i], L[i]-L[f])
    return mb.obj(kind, "worm")
def scales(P, R, c, sides=16, n=0, flat=1.0, up=UP, lift=.045, wide=1.0):
    """The coat of a scaly body along a line, scale upon scale like shingles, every other row shifted by half: each one is dark where it slips under the last and light at its worn edge. c(u, a, i, k) = the colour of one scale, and whether it is a belly plate."""
    L = line(P, n) if n else [V(p) for p in P]; n = len(L)-1; mb = MB(); F = []
    for i, p in enumerate(L):
        d = (L[min(i+1, n)]-L[max(i-1, 0)]).normalized(); s = d.cross(V(up)); s = s if s.length > .05 else d.cross(V((0, 1, 0))); s.normalize(); F.append((p, s, s.cross(d), max(.0015, ease(R, i/n))))
    def at(i, a, k): p, s, w, r = F[i]; return p+s*math.cos(a)*r*k*wide+w*math.sin(a)*r*flat*k
    for i in range(n):
        for k in range(sides):
            o = .5*(i % 2); a, b = (2*math.pi*(k+o)/sides, 2*math.pi*(k+1+o)/sides); m = (a+b)/2; q, plate = c(i/n, math.sin(m), i, k); f0, f1 = (.72, 1.06) if not plate else (.86, 1.04)
            if plate: mb.face((at(i, a, 1.0), at(i, b, 1.0), at(i+1, b, 1+lift*.7), at(i+1, a, 1+lift*.7)), [mul(q, f0), mul(q, f0), mul(q, f1), mul(q, f1)], at(i, m, 2)-at(i, m, 1)); continue
            e = .22*(b-a); mid = lambda x: at(i, x, 1.0).lerp(at(i+1, x, 1.0), .62)+(at(i, x, 1+lift*.75)-at(i, x, 1.0))          # a round lower edge: a tongue of five corners
            mb.face((at(i, a, 1.0), at(i, b, 1.0), mid(b), at(i+1, b-e, 1+lift), at(i+1, a+e, 1+lift), mid(a)), [mul(q, f0), mul(q, f0), q, mul(q, f1), mul(q, f1), q], at(i, m, 2)-at(i, m, 1))
    return mb.obj("vc", "scales")
def disc(on, x, b, r, c, n=7, k=1.006, long=1.0):
    """A spot that lies on a curved skin. on(x, b, k) = its point there; r along x and, by the point's own way round, across."""
    m = on(x, b, k); w = (on(x, b+.05, k)-m).length/.05; P = [on(x+math.cos(t)*r*long, b+math.sin(t)*r/w, k) for t in (2*math.pi*(i+.3)/n for i in range(n))]; mb = MB(); q = on(x, b, k*1.004); u = q-on(x, b, .5)
    for a, e in zip(P, P[1:]+P[:1]): mb.face((a, e, q), [mul(c, .88), mul(c, .88), c], u)
    return mb.obj()
def gash(on, A, w=.03, c="d9c9c4", dark="24344a", k=1.007):
    """An old scar along [(x, b), ...] of a skin: pale, pointed at both ends, a dark lip on its lower side."""
    P = [on(x, b, k) for x, b in A]; n = len(P)-1; mb = MB(); W = []
    for i, p in enumerate(P): d = (P[min(i+1, n)]-P[max(i-1, 0)]).normalized(); u = (p-on(A[i][0], A[i][1], .5)).normalized(); W.append((p, d.cross(u).normalized()*w*math.sin(math.pi*(i+.15)/(n+.3)), u))
    for (p, s, u), (q, t, v) in zip(W, W[1:]): mb.face((p-s, p+s*.4, q+t*.4, q-t), c, u); mb.face((p+s*.4, p+s*1.25, q+t*1.25, q+t*.4), dark, u)
    return mb.obj()
def crust(on, x, b, n=6, r=.07, seed=1, c=(CREAM, CREAMD, "a9adb0")):
    """A patch of barnacles on a skin: large in the middle, small round it."""
    R = random.Random(seed); m = on(x, b, 1.0); w = (on(x, b+.05, 1.0)-m).length/.05; out = []
    for i in range(n): a = i*2.4; q = r*1.15*i**.62; X, B = x+math.cos(a)*q, b+math.sin(a)*q/w; p = on(X, B, .99); out.append(limpet(p, r*(1-.55*i/n)*R.uniform(.85, 1.1), c[i % len(c)], p-on(X, B, .5)))
    return out
hide = lambda back, belly, spot=None, k=0: (lambda u, a: mix(belly, mix(back, mul(back, 1.35), max(0, a-.6)), max(0, min(1, (a+.55)*2.2))))          # a pale belly, a dark back with a light edge
def far(shape):
    """p -> how deep it lies inside the ground of a shape (0 on its edge, less than 0 outside)."""
    C = shapes.centres(shape); co = lambda c, k: V((c[0]+math.cos(math.radians(60*k)), c[1]+math.sin(math.radians(60*k)), 0)); E = []
    for c in C:
        for k in range(6):
            n = (c[0]+3**.5*math.cos(math.radians(60*k+30)), c[1]+3**.5*math.sin(math.radians(60*k+30)))
            if not any(math.hypot(n[0]-q[0], n[1]-q[1]) < .1 for q in C): E.append((co(c, k), co(c, k+1)))
    def f(p):
        p = V((p[0], p[1], 0)); d = 9
        for a, b in E: e = b-a; t = max(0, min(1, (p-a).dot(e)/e.dot(e))); d = min(d, (p-a-e*t).length)
        return d if any(all((p.x-c[0])*math.cos(math.radians(60*k+30))+(p.y-c[1])*math.sin(math.radians(60*k+30)) < .8661 for k in range(6)) for c in C) else -d
    return f
def bed(shape, h=.12, on=None, step=.17, c=(SANDW, SAND, SANDL), seed=3, dip=None, rough=.05, edge=.42):
    """A low drift of wet sand (or stones) that runs out toward the edge of the ground. on(x, y) = 1 where the thing lies, 0 where the land stays grass; dip(x, y) = how deep a trough."""
    f = far(shape); C = shapes.centres(shape); X = [p[0] for p in C]; Y = [p[1] for p in C]; mb = MB(); S = step*.8660254; H = {}
    def z(i, j):
        if (i, j) not in H:
            x, y = i*step+(j % 2)*step/2, j*S; w = noise.noise(V((x*1.7, y*1.7, seed*3.7))); d = f((x, y))-.07+w*.06; k = max(0, min(1, d/edge)); k = k*k*(3-2*k); o = 1 if on is None else on(x, y)
            H[i, j] = V((x, y, -.05+(h+.05)*k*o+rough*k*o*noise.noise(V((x*3.1, y*3.1, seed)))-(dip(x, y) if dip else 0)*k))
        return H[i, j]
    i0, i1, j0, j1 = int((min(X)-1.1)/step)-1, int((max(X)+1.1)/step)+1, int((min(Y)-1)/S)-1, int((max(Y)+1)/S)+1
    tint = lambda p: mix(mix(c[0], c[1], max(0, min(1, p.z/h*1.5))), c[2], max(0, min(1, (p.z/h-.55)*1.6+.5*noise.noise(p*2.3))))
    for j in range(j0, j1):
        for i in range(i0, i1):
            a, b, q, r = (z(i, j), z(i+1, j), z(i, j+1), z(i+1, j+1)); T = ((a, b, q), (b, r, q)) if j % 2 == 0 else ((a, b, r), (a, r, q))
            for t in T:
                if max(p.z for p in t) > -.02: mb.face(t, [tint(p) for p in t], UP)
    return mb.obj("vc", "bed")
near_line = lambda P, r0, r1: (lambda L: (lambda x, y: max(0, min(1, (r1-min(math.hypot(x-p.x, y-p.y) for p in L))/(r1-r0)))))(line(P, 40))          # 1 within r0 of a line, 0 beyond r1
def pool(poly, z, c=WATER, light=WATERL, mid=None, kind="vc"):
    """A sheet of water: darker in the middle, light along its shore."""
    m = V((sum(p[0] for p in poly)/len(poly), sum(p[1] for p in poly)/len(poly), z)); mb = MB(); n = len(poly)
    for i in range(n):
        a, b = V((*poly[i][:2], z)), V((*poly[(i+1) % n][:2], z)); p, q = a.lerp(m, .22), b.lerp(m, .22); mb.face((a, b, q, p), [light, light, c, c], UP); mb.face((p, q, m), [c, c, mid or mul(c, .75)], UP)
    return mb.obj(kind, "pool")
def scallop(r=.5, c=(CREAM, CORAL), ribs=7, deep=.16, seed=1, kind="vc"):
    """Half a scallop shell: its hinge at the origin, its fan up along +Z, its hollow side to +Y. Seen from both sides."""
    mb = MB(); N = ribs*2; A = [math.radians(-62+124*i/N) for i in range(N+1)]; rows = 5
    def p(i, j, s=0): t = j/rows; a = A[i]; R = r*t*(1+(.045 if i % 2 else -.02)*t); w = (i-N/2)/(N/2); return V((R*math.sin(a), -deep*math.sin(t*math.pi*.55)*(1-.55*w*w)-(.018*r*2 if i % 2 else 0)*t-s, R*math.cos(a)))
    for i in range(N):
        for j in range(rows):
            t = (j+.5)/rows; k = mix(c[0], c[1], (.15, .75, .25, .8, .1)[j]); k = mul(k, 1.06 if i % 2 else .92)
            mb.face([p(i, j), p(i+1, j), p(i+1, j+1), p(i, j+1)], k, (0, -1, .2)); mb.face([p(i, j, -.03*r*2), p(i+1, j, -.03*r*2), p(i+1, j+1, -.004), p(i, j+1, -.004)], mix(mul(c[0], 1.04), c[1], .12), (0, 1, 0))
    return [mb.obj(kind, "scallop")]+[ball(r*.14, (0, -.02, r*.03), mul(c[0], .92), (1.7, .7, .7), 1)]
def pearl(r, p): return ball(r, p, lambda q, n: mix(PEARL, "e9c9cf", max(0, -n.z*.6+.2)) if n.z < .55 else col("ffffff"), detail=2 if r > .07 else 1, kind="metal")
def coral(p, h=.3, c=CORAL, seed=1, n=4, lean=(0, 0, 0)):
    """A little tree of coral."""
    R = random.Random(seed); out = []; p = V(p)
    for i in range(n):
        a = 2*math.pi*(i+R.random()*.5)/n; d = V((math.cos(a)*.5, math.sin(a)*.5, 1))+V(lean); q = p+d*h*R.uniform(.4, .6); e = q+V((math.cos(a+.8)*.15, math.sin(a+.8)*.15, .5))*h; out.append(tube([p-UP*.02, q, e], [h*.12, h*.10, h*.05], lit(c, 1.2, .85), 5)); out.append(tube([q, q+V((math.cos(a-1)*.35, math.sin(a-1)*.35, .35))*h], [h*.08, h*.045], lit(mix(c, CORALL, .5), 1.15, .9), 5))
    return out
def starfish(p, r=.13, c=CORAL, spin=0.0):
    mb = MB(); p = V(p); P = [p+V((math.cos(a)*q, math.sin(a)*q, 0)) for a, q in ((math.radians(36*i+spin), r if i % 2 == 0 else r*.42) for i in range(10))]; t = p+UP*r*.34
    for a, b in zip(P, P[1:]+P[:1]): mb.face((a, b, t), [mul(c, .85), mul(c, .85), mix(c, CORALL, .6)], UP)
    return mb.obj()
def limpet(p, r=.07, c=CREAMD, d=UP): return aim(lathe([(r, -.01), (r*.62, r*.6), (r*.22, r*.95), (0, r*.8)], color=lambda q, n: mul(c, 1.12 if n.z > .5 else .85), sides=7, bevel=0), p, d)
def kelp(p, h=.35, n=4, seed=1, c=KELP):
    """Broad blades that lean outward."""
    R = random.Random(seed); mb = MB(); p = V(p)
    for i in range(n):
        a = 2*math.pi*(i+R.random()*.6)/n; d = V((math.cos(a), math.sin(a), 0)); s = V((-d.y, d.x, 0)); l = h*R.uniform(.7, 1.1); w = h*.11; Q = [(p+d*l*t*t*.55+UP*(l*t*(1.35-.5*t))+s*w*.5*math.sin(5*t+i), w*(1-t)**.6+.004) for t in (0, .3, .6, .85, 1)]
        for (x, u), (y, v) in zip(Q, Q[1:]):
            for o in (d*.002, -d*.002): mb.face((x-s*u+o, x+s*u+o, y+s*v+o, y-s*v+o), [mul(c, .7), mul(c, .8), mix(c, KELPL, .7), mix(c, KELPL, .5)], o)
    return mb.obj()
def drop_of(p, r=.05): return place(lathe([(0, -r), (r*.8, -r*.5), (r*.8, 0), (0, r*1.7)], color=lambda q, n: mix(WATERL, FOAM, .3+.5*max(0, n.z)), sides=6, bevel=0), p)
def mer(name, at, yaw, par, k=1.0, tail=(TEAL, TEALL), coat=SEA, hair=CORALD, skin=SKIN, hands=((-.16, .16, .36), (.16, .16, .36)), hold=None, curl=1, vest=True, hat=None, bend=0):
    """A merfolk: sits upright on the coil of its own tail. Faces +Y before the turn. Parts: <name> (body and tail), <name>Skull, <name>L, <name>R (arms, hung at the shoulder; what they hold rides with them). Returns them and a pivoted frame function."""
    Q = rot(yaw, "Z"); at = V(at); W = lambda p: at+Q @ (V(p)*k); turn_ = lambda L: put(L, at, (0, 0, yaw), k); sh = {s: V((s*.135, 0, .47)) for s in (-1, 1)}
    B = [worm([(0, 0, .22), (0, -.03, .10), (.03*curl, .04, .045), (.17*curl, .06, .045), (.24*curl, -.10, .045), (.12*curl, -.24, .05), (-.06*curl, -.27, .08), (-.20*curl, -.22, .13)], [.105, .11, .10, .085, .07, .052, .036, .022], hide(tail[0], tail[1]), 8, 16), worm([(0, 0, .20), (0, .005, .30), (0, 0, .42), (0, 0, .50), (0, 0, .545)], [.105, .10, .125, .10, .045], (lambda u, a: mul(coat, 1.0+.25*max(0, a))) if vest else (lambda u, a: skin), 8, 6, flat=.72, up=(0, -1, 0)), torus(.108, .020, (0, 0, .235), "gold", (0, 0, 0), 9, 4)]
    e = V((-.20*curl, -.22, .13)); mb = MB()
    for s in (-1, 1): q = [e, e+V((-.13*curl, .02+s*.10, .10)), e+V((-.17*curl, .02+s*.17, .17)), e+V((-.07*curl, s*.04, .09))]; [mb.face([x+UP*o for x in q], [tail[0], tail[1], tail[1], tail[0]], UP*o) for o in (.004, -.004)]
    B.append(mb.obj()); body_ = pivot(join(turn_(B), name), W((0, 0, .06))); parent(body_, par)
    face_ = [ball(.105, (0, .005, .645), lambda p, n: mul(skin, 1.08 if n.z > 0 else .92), (.92, .95, 1.06), 2), ball(.030, (0, .106, .632), mul(skin, 1.1), (.8, 1, .9), 1)]+[ball(.017, (s*.040, .094, .664), "1d2a33", detail=1) for s in (-1, 1)]+[cbox((.05, .012, .012), (s*.042, .100, .690), mul(hair, .7), (0, s*-8, 0), ch=0) for s in (-1, 1)]+[cbox((.055, .012, .010), (0, .101, .590), "7a4a44", ch=0)]
    for s in (-1, 1): m2 = MB(); m2.face([(s*.09, 0, .66), (s*.17, -.03, .70), (s*.16, -.02, .64), (s*.09, 0, .61)], CORALL, (0, 1, 0)); m2.face([(s*.09, 0, .66), (s*.17, -.03, .70), (s*.16, -.02, .64), (s*.09, 0, .61)], CORAL, (0, -1, 0)); face_.append(m2.obj())          # fins for ears
    face_ += [ball(.112, (0, -.028, .675), lambda p, n: mul(hair, 1.2 if n.z > .4 else .9), (.98, .92, .95), 1)] if not hat else hat
    if not hat: face_ += [tube([(0, -.10, .68), (.02, -.17, .56), (-.01, -.16, .42), (.02, -.14, .33)], [.055, .050, .040, .012], lit(hair, 1.2, .85), 6)]
    skull = pivot(join(turn_(face_), name+"Skull"), W((0, 0, .56))); parent(skull, body_); O = {"Body": body_, "Skull": skull}
    for s, h, c in ((-1, hands[0], "L"), (1, hands[1], "R")):
        h = V(h); el = (sh[s]+h)/2+V((s*.05, -.03, -.05)); L = [tube([sh[s], el, h], [.040, .034, .028], lit(coat if vest else skin, 1.15, .85), 6), ball(.040, h, skin, detail=1)]; L += put(hold(s) if hold else [], h)
        a = pivot(join(turn_(L), name+c), W(sh[s])); parent(a, body_); O[c] = a
    return O, W
def frame_keys(yaw, K, length, step=2):
    """Turns told in the frame of somebody who looks to yaw (0 = +Y): [(t, (x, y, z) degrees)] -> keys for the part itself."""
    Q = rot(yaw, "Z"); out = []; n = round(length*FPS)
    for f in list(range(0, n, step))+[n]:
        a = smooth(K, f/FPS); m = Q @ Euler([math.radians(x) for x in a], "XYZ").to_matrix() @ Q.transposed(); e = m.to_euler("XYZ", out[-1][2]) if out else m.to_euler("XYZ"); out.append((f/FPS, [math.degrees(x) for x in e], e))
    return [(t, r) for t, r, _ in out]
def soft(K, length, step=2):
    """Keys between the keys, so that nothing jerks."""
    n = round(length*FPS); return [(f/FPS, (lambda q: float(q[0]) if len(q) == 1 else tuple(float(x) for x in q))(smooth(K, f/FPS))) for f in list(range(0, n, step))+[n]]
def built(name, idle, fire, T, TI=4.0, more={}, reach=.7, ao=.44):
    """The clips, the shade, the file, the pictures."""
    clip("idle", TI, idle, loop=True); clip("fire", T, fire)
    for n, (t, K) in more.items(): clip(n, t, K)
    odd = [o.name for o in bpy.context.scene.objects if o.parent is None and o.name not in ("Foot", "Base")]; f = far(name) if name in shapes.CELLS else None
    if odd: print("NOTE left lying about:", odd)
    if f:
        bpy.context.view_layer.update(); out_ = {}
        for o in bpy.context.scene.objects:
            if o.type == "MESH":
                w = min([(f(o.matrix_world @ v.co), tuple(round(x, 2) for x in o.matrix_world @ v.co)) for v in o.data.vertices if (o.matrix_world @ v.co).z > 0], default=(0, ()))
                if w[0] < -.05: out_[o.name] = (round(w[0], 2), w[1])
        if out_: print("NOTE", name, "over the edge of its ground:", out_)
    shade_big(reach=reach, ao=ao); print("NOTE", name, tris(), "triangles"); export("towers", name); see(name)
def see(name):
    """--see=1,3,f.35,x:clip:t: pictures from the game's camera, by the processor."""
    a = next((a for a in sys.argv if a.startswith("--see")), None)
    if not a: return
    views = a[6:].split(",") if "=" in a else ["1", "3", "f.35", "f.9"]; hexes(name) if name in shapes.CELLS else None; cpu(int(next((x[4:] for x in sys.argv if x.startswith("--n=")), 8)), 4)
    zoom = float(next((x[7:] for x in sys.argv if x.startswith("--zoom=")), 1)); at = next((tuple(float(q) for q in x[5:].split(",")) for x in sys.argv if x.startswith("--at=")), (0, 0, .5)); yaw = float(next((x[6:] for x in sys.argv if x.startswith("--yaw=")), 0))
    down = lambda o, on: [setattr(x, "hide_render", on) for x in [o]+list(o.children_recursive)]
    for v in views:
        lvl = int(v) if v.isdigit() else 3
        for n, k in (("Lv2", 2), ("Lv3", 3)):
            for o in bpy.context.scene.objects:
                if o.name.startswith(n): down(o, lvl < k)
        cl, t = (None, 0) if v.isdigit() else ("fire", float(v[1:])) if v[0] == "f" else (v.split(":")[1], float(v.split(":")[2])); pose(cl or "idle", t); bpy.context.view_layer.update(); shot("sea_%s_%s" % (name, v.replace(":", "_")), at, 13*zoom, yaw, 52, (560, 440), ground=False)
    pose(None); print("OK pictures", name, flush=True)
def run(G, names):
    for n in next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), names): RND.seed(7); reset(); G[n]()
