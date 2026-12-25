"""Three towers of the Ravenfolk: the Ragged Scarecrow, the Quill Fan, the Offering Bowl.
    python art/build.py sw3.py [--only=ragged_scarecrow,quill_fan,offering_bowl,proj]     the towers (proj = game/assets/towers/proj_quill.glb)
    python art/build.py trim_a.py --only=quill_fan --check                                 their six upgrade parts (scarecrow_trim, fan_trim, bowl_trim below)
    python art/build.py look.py --out=x "--put=ragged_scarecrow@0,0+3^aba" --anim=fire --times=0,.1,.3,.7,1.1
None of them has a Head: the scarecrow and the bowl work all round and look at the player (-Y), the fan throws to the north.
Ragged Scarecrow: Coat > SleeveL SleeveR Raven > Beak, Hat (> Lv3: a hat on the hat). Muzzle = his beak when he screeches, .30 s.
Quill Fan: Leaf1..Leaf9 turn on the pivot, on each rides its Quill1..Quill9: hide them one by one and the fan goes bald. The spray leaves at .42 s.
Offering Bowl: Hoard (coins and feathers), Coin1..Coin5 leap from it, Drop falls into it (.55 s), Flame, RavenL RavenR (the two handles, which stretch their necks for the silver)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big
import units as U, engines_parts as EP, shapes, craft
# ---- the colours of the Ravenfolk: dark, but with light edges, so that they read on grass by day and by lantern light
COAT, COATD, VIOL, VIOLD = "717698", "3f3b5c", "8a5cc4", "5b3c8c"
SLATE, SLATED, SILV, SILVD = "7b849c", "565d74", "ccd3e2", "8f98ac"
FEA, FEAL, BEAK, CLAW = "42465f", "7b84ac", "a9aebd", "8b8f9e"
BOG, BOGL, STRAW = "5a4540", "8a6a58", "e0b85e"
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
def put(L, at=(0, 0, 0), rot=(0, 0, 0), k=1.0): return [place(o, at, rot, k if isinstance(k, tuple) else (k,)*3) for o in L if o]
def lit(c, a=1.3, b=.85): return lambda p, n: mul(c, a if n.z > .45 else 1.0 if n.z > -.1 else b)
def feathery(p, n): return mix(FEA, FEAL, .75) if n.z > .62 else mix(FEA, FEAL, .32) if n.z > .15 else mul(FEA, .9)
def joint_(L, name, at, par=None):
    o = join([x for x in L if x], name); pivot(o, at); return parent(o, par) if par else o
def rod(a, b, r=.02, c=BOG, sides=6, kind="vc", r2=None): return tube([a, b], [r, r if r2 is None else r2], lit(c) if kind == "vc" else c, sides, kind)
def torus(R, r, loc=(0, 0, 0), color=SILV, rot=(0, 0, 0), seg=14, sides=5, kind="metal"):
    """As in craft.py, but the colour may be a function (point, normal)."""
    fn = color if callable(color) else None; o = craft.torus(R, r, (0, 0, 0), "stone" if fn else color, (0, 0, 0), seg, sides, kind)
    if fn:
        la = o.data.color_attributes["Col"].data
        for p in o.data.polygons:
            c = fn(p.center, p.normal)
            for i in p.loop_indices: la[i].color = (*c[:3], 1)
    return place(o, loc, rot)
def dusk(foot):
    """The paving of black towers: the stones that look out are violet and silver instead of blue and gold, the rest a breath cooler."""
    for l in foot.data.color_attributes["Col"].data:
        r, g, b, a = l.color
        if b > r*1.6 and b > g*1.3: l.color = (b*.42, b*.22, b*.95, a)
        elif r > b*4 and r > .35: l.color = (r*.80, r*.84, r*.95, a)
        elif abs(r-g) < .12 and r > b*.8: l.color = (r*.90, g*.92, b*1.02, a)
    return foot
def clawfoot(at, ang=0, k=1.0, c=CLAW):
    """A raven's foot, toes along -Y before it is turned: three toes forward with dark nails, one back."""
    b = []
    for a, l in ((-28, .17), (0, .20), (28, .17), (180, .10)):
        d = V((math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)); b += [tube([V((0, 0, .055)), d*l*.45+UP*.060, d*l*.85+UP*.028], [.034, .030, .022], lit(c, 1.25, .8), 5), U.spike(d*l*.80+UP*.030, d*l*1.25+UP*.002, .020, "2f3142", 4)]
    return put(b, at, (0, 0, ang), k)
def raven_head(r=.155, crest=True, lid=.35, glow="frost", skin=None, bill=None, fine=None):
    """(head, lower beak) of a grumbling raven, looking to -Y, the middle of the skull at the origin."""
    feathery = skin or globals()["feathery"]; BEAK = bill or globals()["BEAK"]; b = [ball(r, (0, 0, 0), feathery, (.95, 1.06, .96), 2 if (r > .13 if fine is None else fine) else 1)]
    if crest: b += [U.spike(V((x, r*.40, r*.55)), V((x*1.7, r*(1.45+.40*(x == 0)), r*(.72+.25*(x == 0)))), r*.36, feathery, 5) for x in (-r*.42, 0, r*.42)]
    up_ = lambda p, n: mul(BEAK, 1.22 if n.z > .4 else .95 if n.z > -.2 else .7); q = r/.155
    b.append(place(tube([(0, -.115*q, .015*q), (0, -.215*q, .022*q), (0, -.325*q, -.012*q), (0, -.405*q, -.085*q)], [.080*q, .066*q, .042*q, .004], up_, 7), scale=(.86, 1, 1)))
    for s in (-1, 1):
        e = V((s*.098*q, -.112*q, .040*q)); d = V((s*.72, -.80, .22)).normalized(); b += [aim(lathe([(.052*q, -.012*q), (.050*q, .008*q), (.034*q, .014*q)], color="23243a", sides=9, bevel=0), e, d), aim(lathe([(.038*q, .006*q), (.030*q, .021*q), (0, .025*q)], color="ice", sides=8, bevel=0, kind="glow_"+glow), e, d)]
        b.append(place(cbox((.115*q, .060*q, .026*q), (0, 0, 0), feathery, ch=.006), e+d*.020*q+UP*(.046-.03*lid)*q, (0, s*24, s*38)))          # the brow of somebody who has better things to do
    lo = place(tube([(0, -.10*q, -.040*q), (0, -.20*q, -.052*q), (0, -.305*q, -.085*q)], [.052*q, .036*q, .004], lambda p, n: mul(BEAK, .92) if n.z < .45 else col("c8486e"), 6), scale=(.86, 1, .8))
    return b, lo
def straws(at, d, n=7, l=.16, spread=.45, seed=1, r=.014):
    R = random.Random(seed); at, d = V(at), V(d).normalized(); return [U.spike(at+V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))*.02, at+(d+V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))*spread)*l*R.uniform(.75, 1.2), r, mul(STRAW, R.uniform(.85, 1.15)), 3) for _ in range(n)]
def cloak(rows, N=24, folds=8, deep=.07, jag=.07, c=COAT, hem=VIOL, inside="2b2740", seed=1, split=None, lean=None):
    """Cloth round a pole, rows [(z, rx, ry)] from the top down: folds that deepen, a torn hem with a light edge, dark inside. split = the angle at which it buttons."""
    R = random.Random(seed); mb = MB(); n = len(rows); G = []; tear = [(-jag if i % 3 == 0 else jag*.55)+R.uniform(-.02, .02) for i in range(N)]
    for j, (z, rx, ry) in enumerate(rows):
        t = j/(n-1); s = V(lean(z)) if lean else V((0, 0, 0)); G.append([s+V((math.cos(2*math.pi*i/N)*rx*(1+deep*t*t*math.cos(2*math.pi*i*folds/N)), math.sin(2*math.pi*i/N)*ry*(1+deep*t*t*math.cos(2*math.pi*i*folds/N)), z+(tear[i] if j == n-1 else 0))) for i in range(N)])
    sh = lambda i, j: (1.0+.20*(j/(n-1))*math.cos(2*math.pi*i*folds/N))*(1.12-.22*j/(n-1))
    for j in range(n-1):
        for i in range(N):
            q = (i+1) % N; cc = mix(c, hem, .75) if j == n-2 else c; mb.face((G[j][i], G[j][q], G[j+1][q], G[j+1][i]), [mul(cc, sh(i, j)), mul(cc, sh(q, j)), mul(cc, sh(q, j+1)*(1.25 if j == n-2 else 1)), mul(cc, sh(i, j+1)*(1.25 if j == n-2 else 1))], (G[j][i]+G[j][q])*.5-V((0, 0, G[j][i].z-.02)))
            if j >= n-3: mb.face([V((p.x*.94, p.y*.94, p.z)) for p in (G[j][i], G[j][q], G[j+1][q], G[j+1][i])], inside, V((0, 0, G[j][i].z))-(G[j][i]+G[j][q])*.5)
    return mb.obj(name="cloak")
def patch(w, h, c, seed=1, stitch=STRAW):
    """A sewn-on patch facing +Y, middle at the origin."""
    R = random.Random(seed); b = [cprism([(-w/2+R.uniform(-.01, .01), -h/2), (w/2, -h/2+R.uniform(-.015, .015)), (w/2+R.uniform(-.01, .01), h/2), (-w/2, h/2+R.uniform(-.015, .015))], .036, (0, .010, 0), lit(c, 1.15, .85))]
    for s in (-1, 1): b += [cbox((.012, .010, .045), (s*(w/2-.004), .030, z), stitch, (0, 90, 0), ch=0) for z in (-h*.25, h*.25)]+[cbox((.012, .010, .045), (x, .030, s*(h/2-.004)-.02), stitch, ch=0) for x in (-w*.22, w*.22)]
    return join(b, "patch")
class Hide(Skin):
    """A Skin whose at() gives the true slope of the cloth, so that what is sewn on lies flat on it."""
    def at(s, ang, z, c=(0, 0)):
        a = math.radians(ang); n = V((math.cos(a), math.sin(a), 0)); h, m = s.t.ray_cast(V((*c, z))+n*3, -n)[:2]; return (h, m if m.dot(n) > 0 else -m) if h else (V((*c, z))+n*.3, n)
def skin_(o): c = copy(o); c.data.transform(o.matrix_world); s = Hide([c]); bpy.data.objects.remove(c); return s
def sew(o, at, lift=0.0):
    """Lays something that faces +Y flat on a point of cloth from Hide.at."""
    p, n = V(at[0]), V(at[1]).normalized(); z = (UP-n*n.z).normalized() if abs(n.z) < .98 else V((0, 1, 0)); x = n.cross(z); o.data.transform(Matrix.Translation(p+n*lift) @ Matrix((x, n, z)).transposed().to_4x4()); return o
def button(r=.036, c=SILV): return aim(lathe([(r, 0), (r*1.02, r*.35), (r*.62, r*.62), (0, r*.55)], color=lambda p, n: mul(c, 1.25 if n.z > .8 else .8), sides=9, bevel=0, kind="metal"), (0, 0, 0), (0, 1, 0))
def feather(l=.3, w=.09, c=FEA, tip=None, n=(0, 1, 0), bend=.0, shaft="b9c0d2", nick=True):
    """A feather along +Z from the origin, its flat side to +Y and -Y: a light shaft, a light edge, one vane brighter than the other."""
    mb = MB(); Z = [.04, .24, .56, .84, 1.0]; L_ = [.34, .84, 1.0, .80, 0]; q = lambda s, i, dz=0: V((s*w*L_[i], bend*(Z[i]**2)*l, (Z[i]+dz)*l)); m = lambda i, y: V((0, bend*(Z[i]**2)*l+y*.016, Z[i]*l))
    for y in (1, -1):
        for s in (-1, 1):
            k = 1.30 if s < 0 else .92; e = mix(c, SILV, .38 if s < 0 else .10); md = [mul(c, k*(1+.08*i)) for i in range(5)]
            for i in range(3): dz = -.05 if nick and (i == 1 and s < 0 or i == 0 and s > 0) else 0; mb.face((m(i, y), q(s, i), q(s, i+1, dz), m(i+1, y)), [md[i], e, e, md[i+1]], (0, y, 0))
            mb.face((m(3, y), q(s, 3), m(4, 0)), [tip or md[3], tip or e, tip or e], (0, y, 0))
    return [mb.obj(name="feather"), tube([(0, .0, -.06*l), (0, bend*.09*l, .30*l), (0, bend*.56*l, .75*l)], [.013, .012, .006], shaft, 4)]
def flag(at, par, l=.40, h=.16, ang=20, name="Pennant", ph=0.0): return pennant(at, l, h, 3, par, name, c=VIOL, trim=SILV, ang=ang, ph=ph)
def count(o): return (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(count(c_) for c_ in o.children)
ease = lambda u: (lambda x: x*x*(3-2*x))(max(0, min(1, u)))
def path(K, t):
    """Eased between keys [(t, number or tuple)]."""
    if t <= K[0][0]: return K[0][1]
    for (a, x), (b, y) in zip(K, K[1:]):
        if t <= b: u = ease((t-a)/(b-a)); return tuple(p+(q-p)*u for p, q in zip(x, y)) if isinstance(x, tuple) else x+(y-x)*u
    return K[-1][1]
def keyed(K, T, step=2): F = sorted(set(list(range(0, round(T*30)+1, step))+[round(T*30)]+[round(k[0]*30) for k in K])); return [(f/30, path(K, f/30)) for f in F]
def raven_man(coat=VIOL, k=1.0, lean=0, arms=((-.20, -.20, .34), (.20, -.20, .34)), seed=1):
    """A raven in a coat, standing, .78 tall, looking to -Y. arms = where the ends of his wings are. The caller adds what he holds and wears."""
    b = [ball(.150, (0, .01, .33), feathery, (1, .92, 1.25), 1), cloak([(.53, .085, .075), (.49, .145, .125), (.34, .165, .150), (.20, .195, .185), (.10, .215, .205)], 14, 7, .07, .025, coat, SILVD, seed=seed)]
    b += [ball(.024, (0, -.158, z), SILV, detail=1, kind="metal") for z in (.42, .33)]+[place(torus(.105, .035, color=lambda p, n: mul(SILV, 1.1 if n.z > .3 else .8), seg=9, sides=4, kind="vc"), (0, -.005, .525), (8, 0, 0))]
    h, lo = raven_head(.120, lid=.5); b += put(h+[lo], (0, -.030, .640), (6, 0, 0))
    for x in (-.05, .05): b += put(feather(.26, .05, FEA), (x, .16, .16), (-125, 0, x*120))
    for s, (x, y, z) in zip((-1, 1), arms):
        e = V((x, y, z)); sh = V((s*.135, -.01, .46)); el = sh.lerp(e, .5)+V((s*.05, .03, -.05)); b += [tube([sh, el, e], [.060, .056, .064], lambda p, n: mul(coat, 1.25 if n.z > .3 else .85), 6)]; d = (e-el).normalized(); b += [U.spike(e-d*.02+V((q*.022, 0, 0)), e+d*.10+V((q*.035, 0, -.01)), .024, FEAL, 4) for q in (-1, 0, 1)]
    b += clawfoot((-.075, -.05, 0), -10, .62)+clawfoot((.075, -.05, 0), 10, .62)
    return put(b, (0, 0, 0), (lean, 0, 0), k)
# ================================================================ Quill Fan
FP = V((0, .42, .42)); LEAVES = 9          # the pivot
def fan_dir(phi, back=0.0):
    """Which way a leaf points at phi degrees from upright: the middle leans to the road, the ends sweep back along the two arms of the ground."""
    a = math.radians(phi); q = abs(math.sin(a)); return V((math.sin(a), .22*math.cos(a)-.44*q**1.5-back, math.cos(a))).normalized()
def fan_frame(phi, back=0.0):
    d = fan_dir(phi, back); t = fan_dir(phi+1, back)-fan_dir(phi-1, back); t = (t-d*t.dot(d)).normalized(); return Matrix((t, d.cross(t), d)).transposed()          # across, off the fan, along the leaf
def long_(phi): return 2.02+.40*math.sin(math.radians(phi))**2
PHI = [-80+20*i for i in range(LEAVES)]; OFF = lambda i: .020*(i-4)
def lay_leaf(L, i, off=0.0, phi=None):
    m = Matrix.Translation(FP) @ fan_frame(PHI[i] if phi is None else phi).to_4x4() @ Matrix.Translation((0, OFF(i)+off, 0))
    for o in L: o.data.transform(m)
    return L
def quill(l, w, c, nib=SILV, bend=0.0):
    """A big black feather with an iron tip, along +Z from the origin."""
    b = put(feather(l, w, c, bend=bend, shaft="d5dbea")); mb = MB(); z0, z1 = l*.88, l+.17
    for y in (1, -1):
        for s in (-1, 1): mb.face((V((0, bend*l+y*.030, z0+.05)), V((s*.066, bend*l, z0+.08)), V((0, bend*l, z1))), mul(nib, 1.25 if s < 0 else .85), (s, y, 0)); mb.face((V((0, bend*l+y*.030, z0+.05)), V((s*.066, bend*l, z0+.08)), V((0, bend*l, z0-.02))), mul(nib, .8), (s, y, -.5))
    return b+[mb.obj("metal")]
def stick(i, c, r0=.09, r1=1.00, k=1.0, trim=SILV):
    """The blade of a leaf, as on a lady's fan: a lacquered wedge with a silver lip."""
    w0, w1 = .055*k, r1*.200; O = [(-w0, r0), (w0, r0), (w1, r1-.05), (0, r1+.05), (-w1, r1-.05)]; b = [cprism(O, .018, color=lambda p, n: mul(c, 1.0+.35*(p.z-r0)/(r1-r0)) if abs(n.y) > .5 else mul(c, .7))]; mb = MB(); q = lambda x, z, y: V((x, y, z))
    for y in (1, -1):
        for s in (-1, 1): mb.face((q(0, r1+.052, y*.013), q(s*w1*1.01, r1-.048, y*.013), q(s*w1*.93, r1-.12, y*.013), q(0, r1-.025, y*.013)), mul(trim, 1.0), (0, y, 0)); mb.face((q(0, r1*.62, y*.013), q(s*w1*.42, r1*.55, y*.013), q(0, r1*.48, y*.013)), mul(trim, .9), (0, y, 0))
    return b+[mb.obj("metal")]
def quill_fan():
    foot = dusk(pave("chevron")); b = []; idle, fire = {}, {}; T, TI = 1.4, 3.2
    # ---- the stand: a slate foot, two cheeks of dark wood, a rail along each arm of the ground, a fork that takes the fan's outer edge
    b += [lathe([(.44, TOP-.02), (.45, .20), (.38, .25), (0, .25)], (0, FP.y, 0), lambda p, n: mul(SLATE, 1.25 if n.z > .5 else .9), 8, bevel=.02), lathe([(.385, .25), (.385, .285), (.30, .29)], (0, FP.y, 0), SILVD, 8, bevel=0, kind="metal")]
    for s in (-1, 1): b.append(place(cprism([(-.24, .24), (.24, .24), (.19, .44), (.11, .56), (-.11, .56), (-.19, .44)], .075, (0, 0, 0), lit(BOG, 1.5, .95)), (0, FP.y+s*.185, 0)))
    b += [aim(lathe([(.150, 0), (.155, .02), (.12, .045), (.05, .06), (0, .062)], color=lambda p, n: mul(SILV, 1.2 if n.z > .3 else .85), sides=12, bevel=0, kind="metal"), FP+V((0, s*.222, 0)), (0, s, 0)) for s in (-1, 1)]+[aim(cyl(.05, .44, color="iron", sides=6, bevel=0, kind="metal"), FP-V((0, .22, 0)), (0, 1, 0))]
    for s in (-1, 1):
        A, B, C = V((s*.30, FP.y-.10, .235)), V((s*1.05, .02, .225)), V((s*2.02, -.56, .235)); b += [beam(A, B+(B-A)*.02, .15, .16, BOG, cuts=2, rings=False, seed=3+s), beam(B, C, .15, .16, BOG, cuts=2, seed=5+s), strap(B, B-A, .15, .16, .07, SILVD)]
        p = V((s*1.52, -.265, .30)); u = V((.52*s, .86, 0)).normalized(); b += [rod(p, p+UP*.10, .050, BOG)]+[rod(p+UP*.09, p+u*q*.14+UP*.34, .034, BOGL, 6, r2=.024) for q in (-1, 1)]
        b += clawfoot((s*1.98, -.66, TOP-.01), s*30, 1.5, SLATE)+clawfoot((s*1.06, -.12, TOP-.01), s*20, 1.2, SLATE)
        b += [aim(lathe([(.115, 0), (.115, .05), (.07, .10), (0, .12)], color=lambda p, n: mul(SILVD, 1.2 if n.z > .3 else .9), sides=8, bevel=0, kind="metal"), C, (C-B))]
    for x, y, a, c in ((-.92, -.62, 70, FEA), (.62, 1.02, 200, VIOLD), (1.62, .22, 120, FEA)): b += put(feather(.42, .07, c), (x, y, TOP+.012), (90, 0, a))          # it moults
    st = V((-1.62, -.80, TOP-.02)); b += [rod(st, st+UP*1.05, .026, BOGL, 6, r2=.018), ball(.036, st+UP*1.07, SILV, detail=1, kind="metal")]
    base = strip_down(join(b, "Base"), -.8); pn, k_ = flag(st+UP*.95, base, .44, .18, 200); idle.update(k_)
    # ---- a tassel on the rivet
    ts = FP+V((0, -.285, -.02)); tl = [rod(ts, ts-UP*.09, .012, SILVD, 4), ball(.038, ts-UP*.10, SILV, detail=1, kind="metal"), lathe([(.050, -.27), (.030, -.12), (0, -.11)], ts, VIOL, 7, bevel=0)]; ts_ = joint_(tl, "Tassel", ts, base); idle[ts_] = {"rot": [(TI*k/8, (3*math.sin(2*math.pi*k/8), 8*math.sin(2*math.pi*k/8), 0)) for k in range(9)]}
    fire[ts_] = {"rot": keyed([(0, (0, 0, 0)), (.30, (-20, 0, 0)), (.46, (30, 20, 0)), (.70, (-14, -14, 0)), (.95, (8, 8, 0)), (T, (0, 0, 0))], T)}
    # ---- nine leaves
    shut = [(0, 0), (.06, -.03), (.28, 1), (.34, 1.02), (.42, -.07), (.50, .035), (.58, -.015), (.68, 0), (T, 0)]; F = sorted(set(list(range(0, 24))+list(range(24, round(T*30)+1, 6))+[round(T*30)]))
    for i in range(LEAVES):
        ph = PHI[i]; l = long_(ph); c = [COATD, VIOL][i % 2]; M0 = fan_frame(ph); lf = joint_(lay_leaf(stick(i, mix(c, SLATE, .12), r1=1.12)+[rod(V((0, 0, .02)), V((0, 0, 1.12)), .019, BEAK, 4)], i), "Leaf%d" % (i+1), FP, base)
        qc = [mul(FEA, .82), mul(mix(FEA, VIOLD, .45), .88)][i % 2]; q = joint_(lay_leaf(put(quill(l-.98, .285, qc, bend=.03 if i % 2 else -.02), (0, 0, .92)), i, .004), "Quill%d" % (i+1), FP+fan_dir(ph)*.92, lf); prev = None; ks = []
        for f in F:
            u = path(shut, f/30); R = fan_frame(ph*(1-.90*u), .30*max(0, u)) @ M0.inverted(); prev = R.to_euler("XYZ", prev) if prev else R.to_euler("XYZ"); ks.append((f/30, [math.degrees(a) for a in prev]))
        fire[lf] = {"rot": ks}; d = fan_dir(ph); fire[q] = {"loc": keyed([(0, V((0, 0, 0))[:]), (.34, tuple(-d*.05)), (.42, tuple(d*.20)), (.52, tuple(d*.05)), (.75, (0, 0, 0)), (T, (0, 0, 0))], T)}
        prev = None; ks = []
        for k in range(13):
            u = .022*math.sin(2*math.pi*k/12+i*.12); R = fan_frame(ph*(1-u), .02*math.sin(2*math.pi*k/12+1)) @ M0.inverted(); prev = R.to_euler("XYZ", prev) if prev else R.to_euler("XYZ"); ks.append((TI*k/12, [math.degrees(a) for a in prev]))
        idle[lf] = {"rot": ks}
    mz = V((0, 1.0, 1.45)); empty("Muzzle", mz, base)
    # ---- level 2: two silver ravens at the ends of the rails. Level 3: a ruff of pale down behind the pivot, two pale lanterns
    L = []; silver = lambda p, n: mul(SILV, 1.15 if n.z > .4 else .85 if n.z > -.2 else .6)
    for s in (-1, 1): e = V((s*2.05, -.575, .50)); h, lo = raven_head(.150, True, .4, skin=silver, bill="e6ebf5", fine=False); L += put(h+[lo], e, (0, 0, s*52), .95)+[tube([V((s*1.92, -.50, .28)), V((s*2.03, -.56, .36)), e], [.105, .100, .110], silver, 8)]+put([torus(.115, .022, color=VIOL, seg=10, sides=4, kind="vc")], V((s*2.02, -.555, .385)), (0, s*20, 0))
    lv = joint_(L, "Lv2", (0, 0, 0), base); Q = []
    for a in range(-75, 76, 25): Q += [place(o, FP+V((0, -.32, .0)), (-13, 0, 0)) for o in put(feather(.66-.08*abs(a)/75, .125, mix(VIOL, "f1ecff", .50 if a % 50 else .78), bend=.0, shaft=SILV), rot=(0, a, 0))]
    for s in (-1, 1): g = V((s*1.16, .06, .28)); Q += [tube([g, g+V((s*.02, .12, .30)), g+V((s*.0, .06, .52)), g+V((0, -.06, .56))], [.028, .026, .022, .014], SILVD, 6, "metal"), place(lantern(1.7, "frost", SILV), g+V((0, -.06, .555)))]
    l3 = joint_(Q, "Lv3", (0, 0, 0), lv)
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); shade_big(reach=.7, ao=.40)
    print("NOTE quill_fan", tris(), "triangles; Foot", count(foot), "Lv2+3", count(lv)); export("towers", "quill_fan")
def fan_trim(T):
    m = {}; R = random.Random(4); W = mix(SILV, "f4f0ff", .5)
    # A1: four longer quills with white vanes between the black ones: they fold with the leaf beside them
    for i in (1, 3, 5, 7): ph = PHI[i]+(-10 if i < 4 else 10); l = long_(ph)+.24; m["A1_Leaf%d" % (i+1)] = lay_leaf(put(quill(l-1.05, .11, W, "8fd8f0"), (0, 0, 1.0))+[rod((0, 0, .75), (0, 0, 1.1), .016, W, 4)], i, .034, ph)
    # B1: a wicker basket full of quills beside the left arm
    c = V((-1.12, -.66, TOP-.02)); b = []
    for j in range(5): z = .06*j; b.append(place(torus(.170+.012*j, .034, color=mul("b98a52", 1.15 if j % 2 else .85), seg=12, sides=4, kind="vc"), c+UP*(z+.03)))
    b += [place(lathe([(.17, .02), (.205, .27), (0, .20)], color="4b3524", sides=10, bevel=0), c)]
    for i in range(8): a = 45*i+R.uniform(-9, 9); d = hx(.34 if i else 0, a, 1); q = put(quill(.46+R.uniform(-.05, .08), .075, [FEA, VIOLD, FEAL][i % 3])); b += [aim(place(o, (0, 0, .0), (0, 0, a)), c+hx(.10, a, .14), d) for o in q]
    m["B1"] = b
    # A2: a pot of bad ink that has run over the stones. B2: steel nibs in a rack. Both beside the right arm
    c = V((1.12, -.66, TOP-.02)); INK = lambda p, n: mul("5a2f9a", 1.7 if n.z > .6 else .9)
    b = [place(o, c) for o in (lathe([(.16, 0), (.235, .06), (.250, .17), (.20, .27), (.135, .31), (.135, .35), (.175, .375), (.170, .395), (.125, .385), (.12, .33)], color=lambda p, n: mul("dfe3ee", 1.05 if n.z > .3 else .82), sides=14, bevel=0), lathe([(.127, .345), (0, .352)], color=INK, sides=12, bevel=0, kind="metal"), torus(.240, .018, (0, 0, .115), VIOL, seg=14, sides=4, kind="vc"))]
    b += [aim(o, c+V((.03, .02, .22)), (.42, .10, 1)) for o in put(quill(.62, .105, FEA))]+[tube([c+hx(.12, a, .385), c+hx(.185, a, .375), c+hx(.225, a, .25), c+hx(.262, a, l)], [.022, .026, .022, .030], INK, 5, "metal") for a, l in ((250, .06), (300, .14), (205, .16))]
    b += [place(lathe([(r, 0), (r*.92, .016), (0, .018)], color=INK, sides=11, bevel=0, kind="metal"), c+V((x, y, .018)), scale=(1.25, .8, 1)) for x, y, r in ((-.10, -.24, .15), (.12, -.29, .10), (-.33, -.20, .06), (.34, -.12, .05))]; m["A2"] = b
    b = [beam(c+V((-.30, .06, .0)), c+V((-.30, .06, .30)), .07, None, BOG, cuts=0, rings=False), beam(c+V((.30, .06, .0)), c+V((.30, .06, .30)), .07, None, BOG, cuts=0, rings=False), beam(c+V((-.36, .06, .27)), c+V((.36, .06, .27)), .07, .08, BOGL, cuts=1, rings=True), beam(c+V((-.34, -.05, .05)), c+V((.34, -.05, .05)), .08, .07, BOG, cuts=0, rings=False)]
    for i in range(5):
        x = -.235+.1175*i; f = MB(); q = lambda u, z, y=0: c+V((x+u, -.07+z*.36+y, .06+z)); P = [(-.034, 0), (.034, 0), (.054, .20), (0, .48+.05*(i % 2)), (-.054, .20)]
        for y in (-1, 1): f.face([q(u, z) for u, z in P[:3]]+[q(0, .20, y*.03)], mul("dfe9f7", .8), (0, y, .2)); f.face((q(*P[2]), q(*P[3]), q(0, .20, y*.03)), mul("dfe9f7", 1.0), (1, y, .2)); f.face((q(*P[3]), q(*P[4]), q(0, .20, y*.03)), mul("f4faff", 1.2), (-1, y, .2)); f.face((q(*P[4]), q(*P[0]), q(0, .20, y*.03)), mul("dfe9f7", .9), (-1, y, .2))
        b += [f.obj("metal"), ball(.016, q(0, .21, -.026), "2b2740", detail=1)]
    m["B2"] = b
    # A3: a second, smaller fan before the first: it folds and snaps with it
    for i in range(2, 7): ph = PHI[i]*1.35; m["A3_Leaf%d" % (i+1)] = lay_leaf(stick(i, "c8486e" if i % 2 else "e9e3f6", .09, .58, 1.0)+put(quill(.40, .135, mix("c8486e", FEA, .35) if i % 2 else VIOL), (0, 0, .52)), i, -.25 if fan_frame(0).col[1].y > 0 else .25, ph)
    # B3: the tailor, on a stool, with a needle as long as his arm
    c = V((.50, -.12, TOP-.02)); b = put([lathe([(.17, .20), (.18, .22), (.17, .25), (0, .25)], color=lambda p, n: mul(BOGL, 1.35 if n.z > .5 else .85), sides=9, bevel=0)]+[rod(hx(.13, a, 0), hx(.10, a, .21), .024, BOG, 5) for a in (45, 165, 285)], c)
    r = raven_man("b0893f", .82, 6, ((-.22, -.22, .52), (.20, -.24, .40)), 3); r += put([rod((-.36, -.36, .50), (-.12, -.20, .56), .011, "eef4ff", 5, "metal"), tube([(-.12, -.20, .56), (.0, -.30, .42), (.12, -.30, .36), (.20, -.26, .42)], [.007]*4, "c8486e", 4), lathe([(.045, -.05), (.05, -.045), (.028, -.03), (.028, .03), (.05, .045), (.045, .05)], (.22, -.31, .42), "c8486e", 8, bevel=0), lathe([(.13, .74), (.135, .755), (.085, .765), (.075, .85), (0, .86)], (0, .0, 0), COATD, 10, bevel=0)], k=.82)
    m["B3"] = b+put(r, c+UP*.25, (0, 0, 150)); return m
def proj():
    b = put(quill(.42, .085, FEA), (0, 0, -.22))+put(quill(.42, .085, mix(FEA, VIOL, .5)), (0, 0, -.22), (0, 0, 90)); join(put(b, (0, 0, 0), (-90, 0, 0)), "Quill"); shade_scene(ao=.2, ground=False); export("towers", "proj_quill")
# ================================================================ Ragged Scarecrow
NECK = V((0, -.02, 1.62)); HAT = V((0, .03, 1.80))
def scarecrow_hat():
    """A slouched hat, pushed back so that two eyes can keep watch below it."""
    fe = lambda p, n: mul(COATD, 2.0 if n.z > .6 else 1.35 if n.z > .1 else .85); mb = MB(); N = 18; R = random.Random(4); wave = [.035*math.sin(3*2*math.pi*i/N+.6)+R.uniform(-.008, .008) for i in range(N)]
    at = lambda i, r, z, k: V((math.cos(2*math.pi*i/N)*r, math.sin(2*math.pi*i/N)*r, z+wave[i % N]*k))
    for i in range(N):
        cut_ = .88 if i in (3, 4, 11) else 1; cu2 = .88 if (i+1) % N in (3, 4, 11) else 1
        for (r0, z0, k0), (r1, z1, k1), c, d in (((.20, .02, 0), (.42, 0, 1), mul(COATD, 1.9), 1), ((.42, 0, 1), (.415, -.03, 1), mul(VIOL, 1.05), 0), ((.415, -.03, 1), (.18, -.01, 0), "2b2740", -1)):
            mb.face((at(i, r0, z0, k0), at(i+1, r0, z0, k0), at(i+1, r1*(cu2 if r1 > .4 else 1), z1, k1), at(i, r1*(cut_ if r1 > .4 else 1), z1, k1)), c, (0, 0, d) if d else at(i, 1, 0, 0))
    b = [mb.obj(name="brim"), tube([(0, 0, -.01), (0, 0, .10), (.01, .02, .21), (.05, .07, .31), (.13, .13, .37), (.22, .16, .35)], [.215, .205, .165, .120, .075, .012], fe, 11), lathe([(.222, .015), (.228, .03), (.218, .085), (.205, .088)], color=lambda p, n: mul(SILVD, 1.35 if n.z > .3 else 1), sides=14, bevel=0, kind="metal")]
    b += put(feather(.42, .055, VIOL), (.19, -.03, .05), (28, 34, 0))+[place(patch(.12, .11, SLATE, 3), (-.09, -.175, .165), (14, 0, 200))]
    return put(b, HAT, (-24, 0, -8))
def ragged_scarecrow():
    foot = dusk(pave("dot")); b = []; idle, fire = {}, {}; T, TI = 1.5, 3.0; S = "front looks to -Y"
    # ---- the pole in a heap of slates, his own two feet, which nobody is to mention, six pegs that hold the hem
    b.append(tube([(.02, .02, TOP-.03), (-.015, .02, .7), (.01, .02, 1.2), (0, .02, 1.70)], [.062, .055, .050, .045], lit(BOG, 1.4), 7))
    for i in range(6): p = hx(.17+.03*(i % 2), 60*i+20, TOP-.015); b.append(hewn(.20, .16, .12+.03*(i % 3), p, SLATE if i % 2 else mix(SLATE, SILV, .35), (0, 0, 60*i+R_(i)), .06, .85, .02, i+2))
    b += clawfoot((-.19, -.60, TOP), -14, 1.15)+clawfoot((.20, -.57, TOP), 18, 1.15)
    for s in (-1, 1): b.append(rod((s*.195, -.585, TOP+.03), (s*.17, -.42, .60), .028, CLAW, 5))
    pegs = []
    for k in range(6):
        a = 60*k+(9 if k % 2 else -7); p, q = hx(.80, a, TOP-.02), hx(.545, a, .40)
        if k in (4, 5): p, q = hx(.80, a+(9 if k == 5 else -9), TOP-.02), hx(.545, a+(9 if k == 5 else -9), .40)
        o = hx(1, a); pegs += [beam(p-o*.02, p+o*.05+UP*.17, .06, None, BOGL, cuts=0, rings=False), tube([p+UP*.10, p.lerp(q, .5)+UP*(.10*.5-.02), q], [.014]*3, ROPE[0], 4)]
    b += pegs+[tuft(hx(.62, a, TOP-.03), .15, 6, .05, "grass", a) for a in (35, 128, 200)]
    st = hx(.80, 48, TOP-.02); b += [tube([st, st+V((.02, .01, .9)), st+V((0, 0, 2.02))], [.030, .026, .020], lit(BOGL), 6), ball(.040, st+UP*2.04, SILV, detail=1, kind="metal")]
    base = strip_down(join(b, "Base"), -.8); pn, k_ = flag(st+UP*1.90, base, .46, .19, 25); idle.update(k_)
    # ---- the coat: one big hexagonal bell on a pole
    lean = lambda z: (.025*math.sin(z*3.1), .01, 0)
    rows = [(1.665, .12, .10), (1.62, .24, .17), (1.52, .315, .215), (1.32, .305, .225), (1.10, .285, .235), (.92, .37, .33), (.68, .475, .455), (.50, .555, .545), (.40, .60, .59)]
    cl = cloak(rows, seed=3, lean=lean); sk = Hide([cl]); c = [cl]; on = lambda o, a, z, l=0.0: sew(o, sk.at(a, z), l)
    c += [on(patch(.19, .20, SLATE, 1), 238, .64), on(patch(.15, .15, VIOL, 2), 306, 1.02), on(patch(.17, .15, "a07a52", 5), 322, .62), on(patch(.18, .18, VIOLD, 6), 60, .62), on(patch(.15, .19, SLATE, 7), 150, .60)]
    for s in (-1, 1): c.append(on(cprism([(0, -.18), (s*.135, .06), (s*.10, .13), (0, .10)][::s], .035, (0, 0, 0), lit(VIOL, 1.25, .8)), 270+s*3, 1.43, .006))          # lapels
    edge_ = MB()          # the edge where it buttons, a light line from the lapels to the hem
    Zs = [1.30, 1.15, 1.0, .85, .70, .56, .46]; P = [sk.at(270, z) for z in Zs]
    for (p, n), (q, m) in zip(P, P[1:]): edge_.face((p+n*.012+V((-.013, 0, 0)), p+n*.012+V((.013, 0, 0)), q+m*.012+V((.013, 0, 0)), q+m*.012+V((-.013, 0, 0))), mix(COAT, SILV, .55), n)
    c.append(edge_.obj()); c += [on(button(), 278, z, .0) for z in (1.24, 1.00, .84, .68)]
    ring_ = [V((lean(1.1)[0]+math.cos(a)*.305, .01+math.sin(a)*.252, 1.10+.012*math.sin(a*2))) for a in (2*math.pi*i/14 for i in range(15))]; c += [tube(ring_, [.030]*15, ROPE[0], 6), tube([(.05, -.262, 1.10), (.09, -.33, .98), (.07, -.37, .84)], [.024, .020, .024], ROPE[0], 5), tube([(.05, -.262, 1.10), (.00, -.32, 1.00), (-.01, -.355, .90)], [.024, .020, .022], ROPE[0], 5), ball(.045, (.05, -.262, 1.10), ROPE[0], detail=1)]
    c.append(U.skirt(1.60, 1.80, .15, .27, 9, 1, .025, .02, mul(COATD, 1.45), VIOLD, -40, 220, .92, 2, .02)); c += straws((0, -.15, 1.60), (0, -.7, -.5), 9, .22, .9, 3, .020)+[x for a in (205, 335, 20, 160) for x in straws(hx(.52, a, .46), hx(.8, a, -.6), 4, .20, .5, a, .020)]
    coat = joint_(c, "Coat", (0, 0, 1.55), base)
    # ---- the sleeves on their crossbar, twigs for hands
    for s, n in ((-1, "SleeveL"), (1, "SleeveR")):
        dz = -.02*s; q = lambda x, z: V((s*x, .01, z+dz)); sl = [tube([q(.18, 1.545), q(.42, 1.55), q(.66, 1.525), q(.80, 1.50)], [.120, .118, .135, .165], lambda p, m: mul(COAT, 1.35 if m.z > .5 else 1.0 if m.z > -.2 else .75), 9), tube([q(.795, 1.501), q(.83, 1.494)], [.172, .172], lit(VIOL, 1.3, .85), 9), tube([q(.832, 1.494), q(.834, 1.494)], [.145, .145], "2b2740", 9)]
        mb = MB(); rag = random.Random(3+s)
        for i in range(5):
            x = .42+.095*i; w = .052; z = 1.545-.115; l = .16+.045*i+rag.uniform(-.03, .03)
            for y in (1, -1): mb.face((q(x-w, z), q(x+w, z-.01*i), q(x+rag.uniform(-.02, .02), z-l)), [mul(COAT, 1.0), mul(COAT, .9), mul(VIOL, 1.15)], (0, y, 0))
        sl += [mb.obj(), rod(q(.70, 1.50), q(.97, 1.485), .030, BOG, 6, r2=.024)]+[U.spike(q(.95, 1.486), q(.95, 1.486)+V((s*x, y, z)), .017, BOGL, 4) for x, y, z in ((.15, -.05, .06), (.16, .03, -.02), (.10, -.10, -.09), (.05, .02, .13))]
        sl += straws(q(.80, 1.46), (s*.9, -.25, -.55), 11, .27, .55, 5+s, .022)
        o = joint_(sl, n, q(.20, 1.55), coat); idle[o] = {"rot": [(TI*k/12, (0, s*3.0*math.sin(2*math.pi*k/12+s), 2.5*math.sin(2*math.pi*k/12+1))) for k in range(13)]}
        fire[o] = {"rot": keyed([(0, (0, 0, 0)), (.10, (0, s*22, 0)), (.27, (0, -s*46, s*10)), (.42, (0, s*24, -s*6)), (.57, (0, -s*34, s*8)), (.72, (0, s*12, 0)), (.90, (0, -s*8, 0)), (1.08, (0, s*14, 0)), (1.25, (0, -s*4, 0)), (T, (0, 0, 0))], T)}
    # ---- nobody
    h, lo = raven_head(.165); at = NECK+V((0, -.075, .065)); g = put(h, at, (-4, 0, 0))+[tube([(0, .0, 1.28), (0, -.01, 1.50), NECK+V((0, -.05, .02))], [.10, .105, .115], feathery, 8)]+[U.spike(NECK+hx(.09, a, -.03), NECK+hx(.20, a, -.13), .045, feathery, 4) for a in range(0, 360, 45)]
    raven = joint_(g, "Raven", NECK, coat); lower = joint_(put([lo], at, (-4, 0, 0)), "Beak", at+V((0, -.07, -.03)), raven); hat = joint_(scarecrow_hat(), "Hat", HAT, coat)
    fire[coat] = {"scale": keyed([(0, (1, 1, 1)), (.12, (1.05, 1.05, .93)), (.27, (.96, .96, 1.06)), (.42, (1.03, 1.03, .97)), (.60, (1, 1, 1)), (1.06, (1, 1, 1)), (1.16, (1.05, 1.05, .93)), (1.32, (.99, .99, 1.01)), (T, (1, 1, 1))], T), "rot": keyed([(0, (0, 0, 0)), (.27, (5, 4, 0)), (.42, (3, -5, 0)), (.57, (2, 4, 0)), (.75, (0, 0, 0)), (T, (0, 0, 0))], T)}
    fire[raven] = {"loc": keyed([(0, (0, 0, 0)), (.12, (0, 0, -.05)), (.26, (0, -.04, .30)), (1.02, (0, -.03, .28)), (1.14, (0, 0, -.04)), (1.28, (0, 0, 0)), (T, (0, 0, 0))], T), "rot": keyed([(0, (0, 0, 0)), (.26, (-44, 0, 0)), (.46, (-38, 0, 0)), (.62, (4, 0, 44)), (.74, (4, 0, 44)), (.86, (4, 0, -44)), (.97, (4, 0, -44)), (1.08, (0, 0, 0)), (T, (0, 0, 0))], T)}
    fire[lower] = {"rot": keyed([(0, (0, 0, 0)), (.18, (0, 0, 0)), (.27, (40, 0, 0)), (.44, (34, 0, 0)), (.54, (0, 0, 0)), (T, (0, 0, 0))], T)}
    fire[hat] = {"loc": keyed([(0, (0, 0, 0)), (.12, (0, 0, -.06)), (.30, (.02, .06, .66)), (.46, (.02, .05, .50)), (.60, (0, .05, .40)), (1.02, (0, .04, .38)), (1.13, (0, 0, -.05)), (1.24, (0, 0, .03)), (1.34, (0, 0, 0)), (T, (0, 0, 0))], T), "rot": keyed([(0, (0, 0, 0)), (.30, (-22, 10, 30)), (.48, (-6, -12, 0)), (.62, (0, 9, 30)), (.74, (0, 9, 30)), (.88, (0, -9, -30)), (1.0, (0, -9, -30)), (1.13, (0, 0, 0)), (T, (0, 0, 0))], T)}
    si = lambda k, n=1, ph=0: math.sin(2*math.pi*n*k/12+ph); idle[coat] = {"rot": [(TI*k/12, (1.2*si(k, 1, .5), 1.6*si(k), 0)) for k in range(13)]}
    idle[raven] = {"rot": [(0, (0, 0, 0)), (.5, (0, 0, 0)), (.7, (0, 0, 24)), (1.3, (0, 0, 24)), (1.55, (0, 0, -24)), (2.2, (0, 0, -24)), (2.45, (0, 0, 0)), (TI, (0, 0, 0))]}; idle[hat] = {"loc": [(TI*k/12, (0, 0, .008+.008*si(k, 2))) for k in range(13)]}
    mz = at+V((0, -.34, .32)); empty("Muzzle", mz, base)
    # ---- level 2: silver on the shoulders, a watch on a chain. Level 3: a hat on the hat, a pale lantern on its brim
    L = []
    for s in (-1, 1): L += put([lathe([(.135, 0), (.150, .02), (.118, .058), (.05, .085), (0, .088)], color=lambda p, n: mul(SILV, 1.15 if n.z > .4 else .75), sides=10, bevel=0, kind="metal")], (s*.36, .0, 1.640), (0, s*10, 0), (1.25, 1.15, 1.2))+[tube([V((s*.36, 0, 1.645))+hx(.172, a), V((s*.375, 0, 1.52))+hx(.200, a)], [.026, .020], SILV, 4, "metal") for a in range(198, 343, 24)]
    p0, n0 = sk.at(290, 1.22); p1, n1 = sk.at(252, 1.20); L += [tube([p0+n0*.02, p0.lerp(p1, .3)+V((0, -.06, -.10)), p0.lerp(p1, .7)+V((0, -.06, -.10)), p1+n1*.02], [.013]*4, SILV, 5, "metal"), sew(join([button(.088, SILV), place(torus(.060, .010, color=VIOL, seg=10, sides=4), (0, .036, 0), (90, 0, 0))], "watch"), (p0.lerp(p1, .5)+V((0, -.055, -.17)), V((0, -1, .3))), .0)]
    L.append(cloak([(1.09, .335, .285), (.94, .435, .395), (.82, .500, .470), (.70, .560, .545)], seed=8, deep=.09, jag=.06, c=VIOL, hem=SILV, inside=VIOLD, lean=lean))          # a second, better coat over the first
    L.append(place(U.skirt(1.60, 1.27, .20, .37, 14, 2, .05, .09, VIOL, VIOLD, 20, 160, .74, 5, .016), (0, 0, .012)))          # a short cape behind
    lv = joint_(L, "Lv2", (0, 0, 1.55), coat)
    X = HAT+V((.045, .19, .285)); q = [lathe([(.0, 0), (.185, 0), (.190, .014), (.120, .022), (.112, .20), (.128, .235), (0, .24)], color=lambda p, n: mul(VIOL, 1.3 if n.z > .6 else .95), sides=12, bevel=0), lathe([(.122, .024), (.124, .065), (.116, .066)], color=SILV, sides=12, bevel=0, kind="metal")]
    l3 = put(q, X, (-10, 12, 0)); K_ = HAT+V((-.40, .06, .05)); l3 += [rod(K_+V((.14, -.02, .02)), K_+V((-.10, 0, .045)), .013, SILV, 5, "metal")]; ln = place(lantern(1.5, "frost", SILVD), K_+V((-.09, 0, .04))); l3.append(ln); joint_(l3, "Lv3", HAT, hat)
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); shade_big(reach=.7, ao=.42)
    print("NOTE ragged_scarecrow", tris(), "triangles; Foot", count(foot), "Lv2+3", count(lv)+count(bpy.data.objects["Lv3"]), "Muzzle", [round(x, 2) for x in mz]); export("towers", "ragged_scarecrow")
# ================================================================ Offering Bowl
RIM_ = 1.02          # height of the rim
def coin(r=.075, c=SILV): return lathe([(r, 0), (r, .022), (0, .026)], color=lambda p, n: mul(c, 1.15 if n.z > .5 else .62), sides=8, bevel=0, kind="metal")
def offering_bowl():
    foot = dusk(pave("dot", front=False)); b = []; idle, fire = {}, {}; T, TI = 1.6, 3.0; R = random.Random(6); ST = lambda p, n: mul(SLATE, (1.32 if n.z > .5 else 1.0 if n.z > -.3 else .72)*(1+.07*math.sin(math.atan2(p.y, p.x)*5+p.z*7)))
    # ---- a six-sided step, a stout foot with a silver ring, four talons that hold the bowl
    b += [lathe([(.70, TOP-.03), (.70, .20), (.655, .235), (0, .235)], (0, 0, 0), ST, 6, bevel=.02), lathe([(.36, .23), (.34, .28), (.21, .36), (.19, .44), (.27, .54), (.30, .60)], (0, 0, 0), ST, 12, bevel=0), torus(.205, .035, (0, 0, .40), lambda p, n: mul(SILVD, 1.25 if n.z > .2 else .85), seg=14, sides=5)]
    for a in (45, 135, 225, 315): b += [tube([hx(.20, a, .47), hx(.46, a, .50), hx(.72, a, .64), hx(.875, a, .84)], [.085, .078, .062, .048], lambda p, n: mul(SLATED, 1.35 if n.z > .3 else .9), 6), U.spike(hx(.880, a, .80), hx(.800, a, 1.16), .070, lambda p, n: mul(SILV, 1.1 if n.z > 0 else .8), 5, "metal")]
    # ---- the bowl: one block of slate, worn rim, light inside so that the silver shows
    b.append(lathe([(.24, .54), (.46, .585), (.66, .69), (.80, .84), (.862, .965), (.868, RIM_-.012), (.850, RIM_), (.752, RIM_), (.735, RIM_-.015), (.69, .90), (.54, .78), (.30, .72), (0, .70)], color=lambda p, n: ST(p, n) if math.hypot(p.x, p.y) > .74 and p.z < RIM_-.005 else mul(mix(SLATE, SILV, .55), 1.08+.05*math.sin(math.atan2(p.y, p.x)*9)) if p.z > RIM_-.012 else mul(mix(SLATED, VIOLD, .62), .55+.75*max(0, p.z-.70)/.3), sides=24, bevel=0))
    sk = Skin(b[-1:]); b += [crack(sk, sk.at(292, RIM_-.02), (0, 0, -1), .26, .016, 3), crack(sk, sk.at(205, RIM_-.02), (0, 0, -1), .20, .014, 5)]
    for a in range(12, 372, 30):          # feathers cut into the rim, inlaid with silver
        f = MB(); u = hx(1, a); t = V((-u.y, u.x, 0)); q = lambda x, y: u*(.801+y)+t*x+UP*(RIM_+.004); f.face((q(-.085, 0), q(-.02, -.026), q(.085, 0), q(-.02, .026)), mix(SILVD, SLATE, .25), UP); b.append(f.obj("metal"))
    for x, y, a in ((-.40, -.80, 0), (.18, -.84, 40), (.32, -.80, 10)): b.append(place(coin(.07, SILV if a else "d9b25a"), (x, y, TOP+.006), (4, 3, a)))
    st = hx(.86, 52, TOP-.02); b += [rod(st, st+UP*1.75, .026, BOGL, 6, r2=.018), ball(.036, st+UP*1.77, SILV, detail=1, kind="metal")]
    base = strip_down(join(b, "Base"), -.8); pn, k_ = flag(st+UP*1.65, base, .44, .18, 20); idle.update(k_)
    # ---- the hoard: silver, a little old gold, black feathers
    h = [lathe([(.72, .87), (.60, .955), (.36, 1.045), (.12, 1.10), (0, 1.105)], color=lambda p, n: mul(SILVD, .60+.10*math.sin(math.atan2(p.y, p.x)*6)*(1 if p.z > .98 else -1)), sides=16, bevel=0)]; P = []
    for i in range(400):
        a, r = R.uniform(0, 360), .60*math.sqrt(R.random())
        p = hx(r, a)
        if len(P) < 46 and all((p-q).length > .092 for q in P): P.append(p)
    top = lambda r: float(np.interp(r, (0, .12, .36, .60, .72), (1.105, 1.10, 1.045, .955, .87)))
    for i, p in enumerate(P): r = p.length; h.append(place(coin(R.uniform(.078, .098), "dcb04c" if i % 6 == 2 else mix(SILV, "f6f8ff", R.uniform(0, .6))), p+UP*(top(r)+.004), (R.uniform(-15, 15), R.uniform(-15, 15), R.uniform(0, 360))))
    for a, r, tl, c, l in ((128, .42, 40, mix(FEA, VIOLD, .5), .46), (152, .34, 58, FEA, .44), (24, .44, 52, FEA, .40)): h += [aim(place(o, (0, 0, 0), (0, 0, a)), hx(r, a, .98), hx(math.tan(math.radians(tl)), a+20, 1)) for o in put(feather(l, .075, c, bend=.12))]
    hoard = joint_(h, "Hoard", (0, 0, .85), base); C = []
    for i, (a, r) in enumerate(((250, .16), (330, .22), (30, .15), (110, .20), (185, .18))): p = hx(r, a, top(r)+.03); C.append((joint_(put([coin(.095, "e6b94e" if i == 1 else SILV)], p, (8*(i-2), 10, 0)), "Coin%d" % (i+1), p, hoard), p, a))
    # ---- a pale flame on the silver, and what falls into it
    FL = V((0, 0, 1.12)); fl = joint_([EP.flame(FL, UP, .085, .32, .22, "glow_frost", 7, 3), EP.flame(FL+V((.05, -.03, 0)), UP+V((.3, -.1, 0)), .050, .18, .25, "glow_frost", 6, 5), EP.flame(FL+V((-.05, .02, 0)), UP+V((-.4, 0, 0)), .055, .19, .25, "glow_frost", 6, 8)], "Flame", FL, base)
    D0 = V((0, 0, 1.18)); drop = joint_([lathe([(0, -.13), (.075, -.10), (.115, -.02), (.10, .06), (.05, .15), (0, .25)], D0, "red", 10, bevel=0, kind="glow_eye_red")], "Drop", D0, base)
    # ---- the two handles, who would like it to be noted that they are not staring
    necks = {}
    for s, n in ((-1, "RavenL"), (1, "RavenR")):
        q = lambda x, z, y=0: V((s*x, y, z)); neck = tube([q(.80, .78), q(.93, .92), q(.965, 1.10), q(.91, 1.27)], [.085, .105, .098, .105], lambda p, n: mul(FEA, 1.55 if n.z > .3 or n.x*s > .8 else 1.0), 8); hd, lo = raven_head(.168, True, .0, fine=False, skin=lambda p, n: mix(FEA, FEAL, .95 if n.z > .55 else .55 if n.z > 0 else .2), bill="e3e8f3")
        g = [neck]+put(hd+[lo], q(.91, 1.36), (-6, 0, s*-52))+[U.spike(q(.94, 1.19)+hx(.06, a), q(.96, 1.06)+hx(.145, a), .055, lambda p, n: mix(FEA, FEAL, .55 if n.z > .2 else .15), 4) for a in range(0, 360, 72)]
        o = joint_(g, n, q(.93, .92), base); necks[o] = s
        idle[o] = {"rot": [(0, (0, 0, 0)), (.6+.5*(s > 0), (0, 0, 0)), (.9+.5*(s > 0), (0, -s*9, 0)), (1.5+.5*(s > 0), (0, -s*9, 0)), (1.8+.5*(s > 0), (0, 0, 0)), (TI, (0, 0, 0))]}
        fire[o] = {"rot": keyed([(0, (0, 0, 0)), (.14, (0, 0, 0)), (.38, (0, -s*20, 0)), (.55, (0, -s*20, 0)), (.66, (0, s*14, 0)), (.86, (0, s*3, 0)), (1.02, (0, -s*14, 0)), (1.36, (0, -s*12, 0)), (T, (0, 0, 0))], T)}
    # ---- how it goes: the drop falls, the silver answers
    fire[drop] = {"loc": keyed([(0, (0, 0, 1.45)), (.10, (0, 0, 1.45)), (.55, (0, 0, .0)), (T, (0, 0, 0))], T, 1), "scale": keyed([(0, .001), (.05, .001), (.16, 1.0), (.50, 1.05), (.57, .001), (T, .001)], T, 1)}; idle[drop] = {"scale": [(0, .001), (TI, .001)]}
    for i, t in enumerate([k[0] for k in fire[drop]["loc"]]):
        if t <= .56: fire[drop]["loc"][i] = (t, (0, 0, 1.45*(1-max(0, (t-.12)/.43)**2)))
    fire[hoard] = {"loc": keyed([(0, (0, 0, 0)), (.52, (0, 0, 0)), (.58, (0, 0, -.05)), (.70, (0, 0, .07)), (.84, (0, 0, -.015)), (.96, (0, 0, 0)), (T, (0, 0, 0))], T, 1)}
    fire[fl] = {"scale": keyed([(0, (1, 1, 1)), (.45, (.8, .8, .7)), (.56, (.5, .5, .4)), (.68, (2.3, 2.3, 2.9)), (.88, (1.9, 1.9, 2.3)), (1.30, (1.1, 1.1, 1.1)), (T, (1, 1, 1))], T, 1), "rot": [(k*T/8, (0, 0, 45*k)) for k in range(9)]}
    for i, (o, p, a) in enumerate(C):
        t0, t1, hgt = .60+.03*(i % 3), 1.12+.06*(i % 3), .62+.13*((i*2) % 5)/2; ks, rs = [], []; F = [0]+[t0+(t1-t0)*k/8 for k in range(9)]+[T]
        for t in F: u = max(0, min(1, (t-t0)/(t1-t0))); ks.append((t, hx(.36*4*u*(1-u), a, 4*hgt*u*(1-u)))); rs.append((t, (360*u if i % 2 else -360*u, 180*4*u*(1-u)*.3, 0)))
        fire[o] = {"loc": ks, "rot": rs}
    si = lambda k, n=1, ph=0: math.sin(2*math.pi*n*k/16+ph); idle[fl] = {"scale": [(TI*k/16, (1-.06*si(k, 4), 1-.06*si(k, 4), 1+.15*si(k, 4)+.08*si(k, 3, 1))) for k in range(17)], "rot": [(TI*k/16, (5*si(k, 2), 6*si(k, 3, 2), 0)) for k in range(17)]}
    empty("Muzzle", (0, 0, 1.45), base)
    # ---- level 2: a silver band round the bowl, long points of violet enamel hanging from it, violet ruffs for the two handles. Level 3: two wings of slate and silver spread behind it
    L = [lathe([(.838, .900), (.862, .905), (.884, .955), (.880, .975), (.868, .975)], color=lambda p, n: mul(SILV, 1.1 if n.z > .1 else .85), sides=28, bevel=0, kind="metal")]+[place(o, hx(.884, a, .938), (90, 0, a+90)) for a in range(12, 372, 24) for o in (gem(.036, .026, sides=6, kind="metal", color=SILV if a % 48 == 12 else VIOL),)]
    mb = MB()
    for i in range(15):          # they lie on the outside of the bowl, silver below and violet on it: from far off the whole bowl changes its colour
        a = 12+24*i; w = lambda r, d, z: hx(r, a+d, z); n_ = hx(1, a, -.35)
        for h, k, c in ((.012, 1.0, SILV), (.024, .74, VIOL)):
            q = 1-k; A_, B_, C_, D_, E_ = w(.866+h, -11.8*k, .925-.03*q), w(.866+h, 11.8*k, .925-.03*q), w(.800+h, 9.6*k, .835), w(.655+h, 0, .690+.13*q), w(.800+h, -9.6*k, .835); M_ = w(.815+h*1.6, 0, .840)
            for x, y, f in ((A_, B_, 1.15), (B_, C_, 1.0), (C_, D_, .82), (D_, E_, .95), (E_, A_, 1.25)): mb.face((x, y, M_), mul(c, f), n_)
    L.append(mb.obj())
    for s in (-1, 1): L += [aim(torus(.108, .026, color=lambda p, n: mul(SILV, 1.15 if n.z > .2 else .85), seg=12, sides=5), V((s*.945, 0, 1.03)), (s*.25, 0, 1)), aim(lathe([(.105, .055), (.185, .0), (.200, -.03), (.120, .0)], color=lambda p, n: mul(VIOL, 1.3 if n.z > .3 else .8), sides=10, bevel=0), V((s*.940, 0, .985)), (s*.25, 0, 1))]
    L += [torus(.36, .030, (0, 0, .262), SILV, seg=16, sides=4)]
    lv = joint_(L, "Lv2", (0, 0, 0), base); Q = []
    for s in (-1, 1):
        r = V((s*.30, .80, .98)); Q += [tube([V((s*.24, .70, .80)), r, r+V((s*.10, .05, .22))], [.075, .080, .06], ST, 6)]
        for i, a in enumerate((10, 28, 46, 64, 82)): Q += [place(o, r+V((s*.02*i, .02+.018*i, .02)), (-8, s*a, 0)) for o in put(feather(.92-.09*i, .105, mix(SLATE, SILV, .15+.12*(i % 2)), tip=SILV, shaft=SILV))]
        Q += [place(ball(.075, (0, 0, 0), SILV, detail=1, kind="metal"), r+V((0, -.02, .05)))]
    l3 = joint_(Q, "Lv3", (0, 0, 0), lv)
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); shade_big(reach=.7, ao=.40)
    print("NOTE offering_bowl", tris(), "triangles; Foot", count(foot), "Lv2+3", count(lv), "Hoard", count(hoard)); export("towers", "offering_bowl")
def pale_flame(at, h=.13): return EP.flame(at, UP, h*.32, h, .15, "glow_frost", 6, 3)
def bowl_trim(T):
    m = {}; R = random.Random(9); SI = lambda p, n: mul(SILV, 1.18 if n.z > .4 else .9 if n.z > -.4 else .7)
    # A1: a tall silver collar on the rim, cut like a crown of feathers
    b = [lathe([(.765, RIM_-.01), (.800, RIM_+.12), (.812, RIM_+.13), (.790, RIM_+.135), (.745, RIM_)], color=SI, sides=28, bevel=0, kind="metal")]
    for a in range(0, 360, 20):
        if 8 < a % 180 < 172: b += [face_out(cprism([(-.115, 0), (.115, 0), (.080, .10), (0, .19), (-.080, .10)], .020, color=lambda p, n: mul(SILV, .95+1.2*p.z), kind="metal"), hx(.803, a, RIM_+.115), a, 14)]
    m["A1"] = b
    # B1: a velvet cloth over the rim, with tassels, so that it does not feel like a bill
    mb = MB(); A = [238+7.2*i for i in range(9)]; G = [(.66, .945), (.745, RIM_+.02), (.80, RIM_+.045), (.868, RIM_+.025), (.905, .955), (.915, .80), (.885, .66)]; g = lambda i, j: hx(G[j][0]+(.022*math.cos(i*math.pi)*max(0, j-2)/3), A[i], G[j][1]-(.10*(1-abs(i-4)/4) if j == 6 else 0))
    for i in range(8):
        for j in range(6): trim_ = j == 5 or i in (0, 7); mb.face((g(i, j), g(i+1, j), g(i+1, j+1), g(i, j+1)), mul(SILV if trim_ and (j == 5) else "a83a5c", (1.35 if i % 2 else 1.0)*(1.0 if j < 4 else .9)), hx(1, A[i], 1.2 if j < 3 else .2))
    b = [mb.obj()]
    for i in (0, 2, 4, 6, 8): p = g(i, 6); b += [ball(.026, p-UP*.015, SILV, detail=1, kind="metal"), lathe([(.036, -.13), (.020, -.03), (0, -.02)], p, VIOL if i % 4 else "e0b85e", 6, bevel=0)]
    m["B1"] = b
    # A2: the clerk on the rim, who counts aloud and twice. B2: black candles with pale flames
    c = hx(.835, 137, RIM_-.02); r = raven_man("3f7f86", .74, 0, ((-.14, -.24, .36), (.17, -.25, .40)), 4); r += put([cbox((.15, .22, .022), (-.07, 0, 0), "f4ead0", (0, 8, 0), ch=.004), cbox((.15, .22, .022), (.07, 0, 0), "fff8e4", (0, -8, 0), ch=.004), cbox((.31, .25, .018), (0, 0, -.018), "c8486e", ch=.004)], (-.03, -.30, .34), (26, 0, 0))+[tube([(.17, -.27, .40), (.20, -.25, .62)], [.008, .022], "f4f0ff", 4)]
    r += put([torus(.036, .007, color="e6b94e", rot=(90, 0, 0), seg=10, sides=4)], (.060, -.165, .665), (0, 0, 25)); m["A2"] = put(r, c, (0, 0, 30))
    b = []
    for i, a in enumerate((28, 48, 132, 152, 208, 230, 310, 332)): h = (.15, .22, .18, .25)[i % 4]; p = hx(.850, a, RIM_-.012); b += [cyl(.038, h, p, lambda q, n: mul("3a3750", 1.9 if n.z > .6 else 1.15), .034, 8, bevel=0), lathe([(.052, 0), (.049, .022), (.036, .03)], p, "3a3750", 8, bevel=0), pale_flame(p+UP*(h+.005), .17)]
    m["B2"] = b
    # A3: a second bowl above the first, on a silver stalk. B3: the contract, signed and sealed, over the rim
    c = V((0, .47, 0)); b = [tube([c+UP*.90, c+V((.0, .02, 1.15)), c+UP*1.36], [.055, .034, .050], SI, 8, "metal"), place(lathe([(.05, 1.34), (.16, 1.37), (.265, 1.45), (.300, 1.54), (.285, 1.55), (.255, 1.53), (.15, 1.46), (0, 1.45)], color=lambda p, n: mul(mix(SLATE, SILV, .3), 1.25 if n.z > .4 else .9), sides=16, bevel=0), c), place(torus(.292, .018, (0, 0, 1.54), SI, seg=18, sides=4), c), place(lathe([(.25, 1.49), (.12, 1.545), (0, 1.55)], color=mul(SILVD, .7), sides=12, bevel=0), c)]
    for i in range(11): q = hx(.18*math.sqrt((i+.3)/11), i*137.5); b.append(place(coin(.062, "dcb04c" if i % 4 == 1 else SILV), c+q+UP*(1.555-.25*q.length), (R.uniform(-20, 20), R.uniform(-20, 20), 0)))
    m["A3"] = b
    a = 304; u = hx(1, a); s_ = V((-u.y, u.x, 0)); P = [u*.70+UP*.975, u*.755+UP*(RIM_+.03), u*.82+UP*(RIM_+.055), u*.90+UP*(RIM_+.03), u*.945+UP*.93, u*.955+UP*.78, u*.94+UP*.62, u*.97+UP*.52, u*1.02+UP*.50]; b = [ribbon(P, .30, "f7eed6", s_, ragged=False)]; ink = MB()
    for i, (p, q) in enumerate(zip(P[1:7], P[2:8])):
        n_ = (q-p).cross(s_).normalized(); n_ = n_ if n_.dot(u+UP*.5) > 0 else -n_
        for j in range(2): e = p.lerp(q, .25+.5*j); d = (q-p).normalized()*.009; w = R.uniform(.07, .11); ink.face([e+n_*.010+s_*x+d*y for x, y in ((-.11, -1), (-.11+2*w, -1), (-.11+2*w, 1), (-.11, 1))], "4a3f66", n_)
    b += [ink.obj(), aim(lathe([(.082, 0), (.088, .014), (.066, .030), (.060, .024), (0, .026)], color=lambda p, n: mul(VIOL, 1.25 if n.z > .4 else .9), sides=11, bevel=0), u*.948+UP*.66+s_*.05, u+UP*.2), ribbon([u*.96+UP*.63+s_*.03, u*.985+UP*.52+s_*.01, u*.99+UP*.42], .05, VIOLD, s_), ribbon([u*.96+UP*.63+s_*.07, u*.985+UP*.54+s_*.09, u*.99+UP*.45+s_*.10], .05, VIOLD, s_)]
    m["B3"] = b; return m
def face_out(o, p, ang, tilt=0):
    """Something in the XZ plane, stood at a point of a circle so that it faces outward, leaning out by tilt degrees."""
    return place(place(o, (0, 0, 0), (-tilt, 0, 0)), p, (0, 0, ang-90))
def R_(i): return (i*37) % 17-8
def ribbon(P, w, c, side=(1, 0, 0), t=.0, ragged=True):
    """A strip of cloth or paper along points, seen from both sides; its end is torn."""
    mb = MB(); P = [V(p) for p in P]; s = V(side).normalized()*w/2; n = len(P)
    for i in range(n-1):
        a, b = P[i], P[i+1]; m = (b-a).cross(s).normalized(); k = [1.18, .92][i % 2]
        for d in (1, -1):
            o = m*.004*d
            if i == n-2 and ragged: mb.face((a-s+o, a+s+o, b+s*.9+o, (a+b)/2+o, b-s*.9+o), mul(c, k), m*d)
            else: mb.face((a-s+o, a+s+o, b+s+o, b-s+o), mul(c, k), m*d)
    return mb.obj(name="ribbon")
def scarecrow_trim(T):
    m = {}; sk = skin_(T["Coat"]); sl = lambda s, x, z: V((s*x, .01, z-.02*s)); R = random.Random(8)
    # A1: silver buttons as large as saucers, spoons and coins on strings under the sleeves
    m["A1_Coat"] = [sew(o, sk.at(270, z), .012 if z > 1.1 or z < .7 else .085) for z in (1.27, .98, .80, .60) for o in (button(.085, SILV), place(torus(.058, .010, color=SILVD, seg=10, sides=4), (0, .036, 0), (90, 0, 0)))]
    for s, n in ((-1, "SleeveL"), (1, "SleeveR")):
        b = []
        for i, x in enumerate((.46, .62, .78)):
            z = 1.40-.02*i; l = .13+.05*(i % 2); b.append(tube([sl(s, x, z), sl(s, x, z-l)], [.007]*2, ROPE[1], 4)); p = sl(s, x, z-l)
            if i == 1: b += [ball(.052, p-UP*.04, SILV, (.75, .35, 1.1), 1, kind="metal"), tube([p-UP*.08, p-UP*.23], [.014, .018], SILV, 5, "metal")]
            else: b += [place(cyl(.062, .018, color=lambda q, k: mul(SILV, 1.2 if abs(k.z) > .7 else .8), sides=10, bevel=0, kind="metal"), p-UP*.055+V((0, .009, 0)), (90, 0, 0))]
        m["A1_"+n] = b
    # B1: rags that crack in the wind, a scarf with long tails
    b = [place(torus(.205, .058, color=lambda p, n_: mul("c8486e", 1.3 if n_.z > .3 else .85), seg=14, sides=6, kind="vc"), (0, 0, 1.615), (-8, 0, 0), (1.05, .88, 1))]
    b += [ribbon([(-.12, -.21, 1.58), (-.17, -.31, 1.40), (-.15, -.36, 1.20), (-.21, -.40, 1.02), (-.18, -.45, .84)], .13, "c8486e"), ribbon([(-.06, -.21, 1.57), (-.06, -.33, 1.42), (-.09, -.37, 1.28), (-.06, -.38, 1.12)], .12, "a83a62")]; m["B1_Coat"] = b
    for s, n in ((-1, "SleeveL"), (1, "SleeveR")):
        b = []
        for i, (x, c, l) in enumerate(((.38, VIOL, .50), (.53, "c8486e", .62), (.68, STRAW, .52), (.83, VIOL, .74))):
            z = 1.53-.02*i; b.append(aim(torus(.150+.012*i, .022, color=mul(c, .95), seg=9, sides=4, kind="vc"), sl(s, x, z), (1, 0, 0))); P = [sl(s, x+.05*k*k/5, z-.14-l*k/5)+V((0, -.04-.035*math.sin(k*1.9+i), 0)) for k in range(6)]; b.append(ribbon(P, .085, c, (1, .25, 0)))
        m["B1_"+n] = b
    # A2: a heap of straw round the pole, straw out of every opening
    b = []
    for i, (x, y, r) in enumerate(((-.42, -.40, .20), (.02, -.62, .17), (.44, -.38, .20), (.60, .05, .17), (-.60, .02, .17), (.0, .55, .20))):
        b.append(ball(r, (x, y, TOP), lambda p, n_: mul(STRAW, 1.05 if n_.z > .5 else .72), (1.15, 1.05, .50), 1, .3, i)); b += [x_ for a in range(0, 360, 72) for x_ in straws((x, y, TOP+r*.36), hx(1, a+i*20, .35), 4, .30, .40, i*9+a, .017)]
    m["A2"] = b; m["A2_Coat"] = [x for a in range(200, 341, 28) for x in straws(hx(.20, a, 1.60), hx(1, a, .15), 5, .28, .45, a, .022)]
    for s, n in ((-1, "SleeveL"), (1, "SleeveR")): m["A2_"+n] = straws(sl(s, .82, 1.50), (s, -.1, -.1), 12, .34, .5, 40+s, .022)+[x for q in (.40, .58) for x in straws(sl(s, q, 1.65), (0, -.3, 1), 4, .16, .6, 44+s, .018)]
    # B2: iron spikes: on the shoulders, along the sleeves, round the brim of the hat
    sp = lambda p, d, l=.17, r=.030: [U.spike(V(p), V(p)+V(d).normalized()*l, r, lambda q, k: mul(SILV, 1.15 if k.z > .1 else .7), 5, "metal")]
    m["B2_Coat"] = [x for s in (-1, 1) for a in range(5) for x in sp(V((s*.275, 0, 1.67))+hx(.085 if a else 0, 90*a+45), hx(.45 if a else 0, 90*a+45, 1), .22 if not a else .17, .034)]
    for s, n in ((-1, "SleeveL"), (1, "SleeveR")): m["B2_"+n] = [x for q in (.46, .60, .74) for x in sp(sl(s, q, 1.645), (s*.12, 0, 1), .20)+sp(sl(s, q, 1.545)-V((0, .115, 0)), (s*.1, -1, .1), .16)]
    H = Euler([math.radians(a) for a in (-24, 0, -8)]).to_matrix(); m["B2_Hat"] = [x for a in range(0, 360, 40) for x in sp(HAT+H @ hx(.37, a+10, .035), H @ hx(1, a+10, .75), .17)]+[o for a in range(0, 360, 90) for o in put([lathe([(.03, 0), (0, .02)], color=SILV, sides=6, bevel=0, kind="metal")], HAT+H @ hx(.31, a, .03))]
    # A3: the small cousin, with a bucket for a hat. B3: everybody who ever did him wrong, and a light to read it by
    c = hx(.82, 219, TOP-.02); b = [rod(c, c+UP*.62, .024, BOGL), cloak([(.56, .05, .045), (.52, .095, .08), (.40, .10, .085), (.24, .165, .155), (.13, .21, .20)], 14, 7, .10, .035, VIOL, STRAW, seed=5)]; place(b[1], c); a = c+UP*.47
    b += [tube([a+V((-.27, .02, .03)), a, a+V((.27, .02, .00))], [.055, .075, .055], lit(VIOL), 7)]+[x for s in (-1, 1) for x in straws(a+V((s*.26, .02, .0)), (s, -.1, -.2), 6, .13, .5, 50+s, .014)]
    f = c+UP*.655; b += [ball(.095, f, "dcb984", (1, .95, 1.05), 1)]+[place(button(.024, "2b2740"), f+V((s*.040, -.082, .012)), (0, 0, 180)) for s in (-1, 1)]+[U.spike(f+V((0, -.08, -.02)), f+V((0, -.20, -.045)), .026, "d9853f", 5)]+put([lathe([(.135, -.02), (.142, -.02), (.105, .165), (0, .168)], color=lambda p, n_: mul(SILVD, 1.35 if n_.z > .6 else 1.0), sides=10, bevel=0, kind="metal"), lathe([(.145, -.024), (.148, .004), (.136, .010)], color=SILV, sides=10, bevel=0, kind="metal"), tube([(-.13, 0, .0), (-.10, -.12, -.03), (0, -.17, -.05), (.10, -.12, -.03), (.13, 0, .0)], [.008]*5, SILVD, 4, "metal")], f+V((0, .022, .070)), (-30, 10, 0)); m["A3"] = b
    P = [(sk.at(303, z), l) for z, l in ((1.36, .045), (1.20, .055), (1.03, .110), (.87, .145), (.71, .160), (.55, .100))]; P = [p+n_*l for (p, n_), l in P]; e = P[-1]; o = hx(1, 303); P += [V((o.x*.72, o.y*.72, .30)), V((o.x*.80, o.y*.80, TOP+.03)), V((o.x*.90, o.y*.90, TOP+.045)), V((o.x*.93, o.y*.93, TOP+.11)), V((o.x*.87, o.y*.87, TOP+.13))]; s = V((-o.y, o.x, 0)); b = [ribbon(P, .25, "f4ead0", s, ragged=False)]; ink = MB()
    for i, (p, q) in enumerate(zip(P[:8], P[1:8])):
        n_ = (q-p).cross(s).normalized(); n_ = n_ if n_.dot(o) > 0 or n_.z > .5 else -n_; k = 3 if (q-p).length > .12 else 2
        for j in range(k):
            u = p.lerp(q, (j+.5)/k); d = (q-p).normalized()*.011; w = R.uniform(.05, .085); ink.face([u+n_*.010+s*x+d*y for x, y in ((-w, -1), (w, -1), (w, 1), (-w, 1))], "4a3f66", n_)
            if (i+j) % 2: g = d*1.6; ink.face([u+n_*.013+s*(-w-.02)-g, u+n_*.013+s*(w+.02)+g, u+n_*.013+s*(w+.02)+g+d, u+n_*.013+s*(-w-.02)-g+d], "c8486e", n_)
    b += [ink.obj(), sew(button(.035, SILV), (P[0]+o*.012+UP*-.02, o), 0)]; m["B3_Coat"] = b
    q = hx(.82, 219, TOP-.02); m["B3"] = [tube([q, q+V((.01, 0, .45)), q+V((-.03, -.02, .82)), q+V((-.13, -.05, .90))], [.032, .028, .024, .016], lit(BOGL), 6), place(lantern(1.75, "frost", SILV), q+V((-.13, -.05, .895)))]
    return m
if __name__ == "__main__":
    ARG = {a[2:].split("=", 1)[0]: a.split("=", 1)[1] if "=" in a else "" for a in sys.argv if a.startswith("--")}
    for n in (ARG["only"].split(",") if ARG.get("only") else ["ragged_scarecrow", "quill_fan", "offering_bowl", "proj"]): RND.seed(7); reset(); globals()[n]()
