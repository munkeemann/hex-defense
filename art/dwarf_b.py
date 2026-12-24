"""Three towers of the Thane: the Magma Vent, the Volcano Forge, the Iron Dragon, and what their upgrades add.
    python art/build.py dwarf_b.py --only=magma [--noshots] [--views=game,t2,fire]      game/assets/towers/magma.glb
    python art/build.py dwarf_b.py --only=magma_up [--views=A1,B1,...,all1,all2]        game/assets/upgrades/magma.glb: parts A1 B1 A2 B2 A3 B3, built on the finished tower
    python art/build.py dwarf_b.py --only=lava                                          the bomb the volcano throws
Rules: art/HUMANS.md (origin, Foot, Head, Muzzle, clips), the dwarves' look: art/DWARVES.md. Dark basalt, warm grey granite in big square-cut blocks, black iron, brass, deep red cloth, embers in the slits. A mountain forge, never a machine hall."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from humans3 import *
import humans3 as H, craft, kit, shapes, castle_parts as CP, engines_parts as EP
BAS, GRAN, GRANL, IRON, IRONL, RED, REDD = "3f3b45", "857b76", "a3978d", "33343d", "565a68", "a5242a", "6d161d"          # basalt, granite and its light cut edge, black iron and its rubbed edge, the red of the hall
BT, BM, BL = "edbb5c", "bd8638", "774c24"          # brass from above, brass, brass from below; painted, for true metal goes brown in the shade
CU = "b4623a"
def dwarf_stone(c, R, k=1.0, low=None):
    """The next block's colour: mostly its own, some browner, some nearly black. Nothing pale, nothing blue."""
    r = R.random(); c = tone(c, .085, .5, R); c = mix(c, "5a5058", .34) if r < .20 else mix(c, "9a8470", .24) if r < .36 else c
    return mix(low, c, min(1, k)) if low else c
def dwarf_joint(c): return mul(mix(c, "2a2329", .5), .55)
for m_ in (craft, CP): m_.stone_color, m_.joint = dwarf_stone, dwarf_joint
stone_color, joint = dwarf_stone, dwarf_joint
def brass(p, n): return col(BT if n.z > .35 else BL if n.z < -.25 else BM)
def iron(p, n): return mul(IRON, 1.45 if n.z > .5 else 1.0 if n.z > -.2 else .6)
# ================================================================ ground, blocks, lava
def dfoot(shape, hide=None):
    """The paving of the Humans in the dwarves' stone: warm dark granite, a red stone with a gold arrow where it looks out."""
    import footing; footing.stone_color, footing.joint = dwarf_stone, dwarf_joint; old = dict(kit.PAL)
    kit.PAL.update(stone="6f6766", marble_shade="8d817a", marble="a59a8f", royal="b3262c", moss="5c6a3a")
    try: return footing.pave(shape, hide=hide)
    finally: kit.PAL.update(old)
def dblock(w, d, h, loc=(0, 0, 0), c=GRAN, rot=(0, 0, 0), ch=.028, seed=0, taper=1.0):
    """A big square-cut block: true edges, a broad pale chamfer, no wobble. Stands on loc."""
    R = random.Random(seed*31+7); c = dwarf_stone(c, R); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: k = taper if v.co.z > 0 else 1; v.co = V((v.co.x*w*k, v.co.y*d*k, (v.co.z+.5)*h))
    return place(carved(bm, c, ch, k=.26, seed=seed), loc, rot)
def plate(outline, depth, c=IRON, ch=.012, k=.22, **kw):
    """A flat piece cut from an outline [(x, z)], pushed out along Y, with a worn edge."""
    bm = bmesh.new(); a = [bm.verts.new((x, -depth/2, z)) for x, z in outline]; b = [bm.verts.new((x, depth/2, z)) for x, z in outline]; n = len(a); bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i+1) % n], a[(i+1) % n]))
    return carved(bm, c, ch, k=k, **kw)
def repaint(o, fn):
    """Colours a finished part by place and way of facing."""
    la = o.data.color_attributes["Col"].data
    for p in o.data.polygons:
        c = col(fn(p.center, p.normal))
        for l in p.loop_indices: la[l].color = (*c[:3], 1)
    return o
def column(mb, x, y, r, h, R, z=0.0, lean=(0, 0), c=BAS, heat=0.0, sides=6):
    """One pillar of basalt: six flat sides, a worn rim, a top a little askew. heat = how much ember light its foot has. 28 triangles."""
    ph = R.uniform(0, 1.05); c = tone(c, .13, .6, R); tx, ty = R.uniform(-.10, .10), R.uniform(-.10, .10); q = [R.uniform(.92, 1.08) for _ in range(sides)]
    P = lambda i, k, zz, top=0: V((x+lean[0]*(zz-z)+r*k*q[i % sides]*math.cos(ph+2*math.pi*i/sides), y+lean[1]*(zz-z)+r*k*q[i % sides]*math.sin(ph+2*math.pi*i/sides), zz+(tx*math.cos(ph+2*math.pi*i/sides)+ty*math.sin(ph+2*math.pi*i/sides))*r*top)); t = z+h; e = min(.035, r*.22)
    for i in range(sides):
        o = V((math.cos(ph+2*math.pi*(i+.5)/sides), math.sin(ph+2*math.pi*(i+.5)/sides), 0)); f = R.uniform(.80, 1.12); lo = mix(mul(c, .62*f), "c2401a", heat)
        mb.face((P(i, 1.03, z), P(i+1, 1.03, z), P(i+1, 1, t-e, 1), P(i, 1, t-e, 1)), [lo, lo, mul(c, 1.05*f), mul(c, 1.05*f)], o); mb.face((P(i, 1, t-e, 1), P(i+1, 1, t-e, 1), P(i+1, 1-e/r, t, 1), P(i, 1-e/r, t, 1)), mix(mul(c, 1.35), "cfc4c0", .24), o+UP)
    mb.face([P(i, 1-e/r, t, 1) for i in range(sides)], mix(mul(c, 1.30), "a89c98", .14), UP)
def clip_to(P, n, k):
    out = []
    for a, b in zip(P, P[1:]+P[:1]):
        x, y = a[0]*n[0]+a[1]*n[1]-k, b[0]*n[0]+b[1]*n[1]-k
        if x <= 0: out.append(a)
        if x*y < 0: t = x/(x-y); out.append((a[0]+(b[0]-a[0])*t, a[1]+(b[1]-a[1])*t))
    return out
def round_band(prof, sides=8, spin=.5, fn=iron):
    """A band round the upright axis without lids: prof = [(radius, z)] from its lower edge outward and up."""
    mb = MB(); P = lambda i, q: V((q[0]*math.cos(2*math.pi*(i+spin)/sides), q[0]*math.sin(2*math.pi*(i+spin)/sides), q[1]))
    for i in range(sides):
        for a, b in zip(prof, prof[1:]):
            m = P(i+.5, (1, 0)); n = V((m.x*(b[1]-a[1]), m.y*(b[1]-a[1]), a[0]-b[0])).normalized(); mb.face((P(i, a), P(i+1, a), P(i+1, b), P(i, b)), fn(m, n), n)
    return mb.obj()
def lava(poly, F, R, n=8, crust=.55, gap=.016, lift=.022, dark="35191a"):
    """Creeping lava on a convex outline (counter-clockwise): bright cracks between plates of crust, some of them still red. F(x, y, h) puts it in the world, h = above its face. Returns its objects."""
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]; S = []; hot, red, skin = MB(), MB(), MB(); up = (F(0, 0, 1)-F(0, 0, 0)).normalized()
    inside = lambda p: all((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]) >= 0 for a, b in zip(poly, poly[1:]+poly[:1])); size = math.sqrt((max(xs)-min(xs))*(max(ys)-min(ys))/n)
    for _ in range(900):
        p = (R.uniform(min(xs), max(xs)), R.uniform(min(ys), max(ys)))
        if inside(p) and all(math.dist(p, s) > size*.72 for s in S): S.append(p)
        if len(S) >= n: break
    hot.face([F(*p, 0) for p in poly], "gold", up)
    for i, s in enumerate(S):
        C = list(poly)
        for j, q in enumerate(S):
            if i != j and C: C = clip_to(C, (q[0]-s[0], q[1]-s[1]), (q[0]**2+q[1]**2-s[0]**2-s[1]**2)/2)
        C = [a for a, b in zip(C, C[1:]+C[:1]) if math.dist(a, b) > .02]
        if len(C) < 3: continue
        m = (sum(p[0] for p in C)/len(C), sum(p[1] for p in C)/len(C)); sh = lambda k, g: [(m[0]+(p[0]-m[0])*max(.1, 1-g/max(.02, math.dist(p, m)))*k, m[1]+(p[1]-m[1])*max(.1, 1-g/max(.02, math.dist(p, m)))*k) for p in C]
        if R.random() > crust: red.face([F(*p, .004) for p in sh(1, gap*.8)], "gold", up); continue
        A, B = sh(1, gap*R.uniform(.9, 1.7)), sh(.86, gap*1.6); c = tone(dark, .2, .6, R)
        for k in range(len(C)): j = (k+1) % len(C); skin.face((F(*A[k], .002), F(*A[j], .002), F(*B[j], lift), F(*B[k], lift)), ["a8341a", "a8341a", mul(c, 1.25), mul(c, 1.25)], up)
        skin.face([F(*p, lift) for p in B], mul(c, 1.05), up)
    return [o for o in (hot.obj("glow_fire"), red.obj("glow_ember"), spare(skin.obj()) if skin.f else None) if o]
def ngon(r, n=12, at=(0, 0), ph=0.0): return [(at[0]+r*math.cos(2*math.pi*(i+ph)/n), at[1]+r*math.sin(2*math.pi*(i+ph)/n)) for i in range(n)]
def shine(o):
    """Spared from most of the baked shade: things that stand in their own firelight."""
    return spare(o)
def hammer_sign(s=1.0, depth=.03):
    """The sign of the hall: a gold hammer, head up. Faces +Y and -Y, middle at the origin."""
    return [repaint(plate([(-.13*s, .02*s), (.13*s, .02*s), (.16*s, .05*s), (.16*s, .13*s), (.13*s, .16*s), (-.13*s, .16*s), (-.16*s, .13*s), (-.16*s, .05*s)], depth, BM, .006*s), brass), repaint(plate([(-.028*s, -.18*s), (.028*s, -.18*s), (.028*s, .03*s), (-.028*s, .03*s)], depth*.8, BM, .004*s), brass)]
def red_cloth(w=.34, h=.7, seed=1, sign=True):
    """A heavy red banner on an iron rod, gold hem, the hammer on it. Faces +Y, top at the origin. ~170 triangles."""
    R = random.Random(seed); mb = MB(); X = [-1, -.86, -.45, 0, .45, .86, 1]; Yf = [0, .022, -.014, .016, -.014, .022, 0]; Z = [0, .5, .86, 1]; P = lambda i, j: V((X[i]*w/2, .03+Yf[i]*(.3+Z[j]), -Z[j]*h-(.10*w/.34*(1-abs(X[i])) if j > 1 else 0)))
    for i in range(6):
        for j in range(3):
            c = BM if i in (0, 5) or j == 2 else mul(RED, 1.22 if Yf[i+1] > Yf[i] else .84)
            for q in (1, -1): mb.face([P(i, j)+V((0, q*.004, 0)), P(i+1, j)+V((0, q*.004, 0)), P(i+1, j+1)+V((0, q*.004, 0)), P(i, j+1)+V((0, q*.004, 0))], c if q > 0 else mul(c, .7), (0, q, 0))
    o = [spare(mb.obj()), repaint(tube([(-w*.62, .03, .012), (w*.62, .03, .012)], [.022, .022], IRON, 6), iron)]
    if sign: o += [spare(place(x, (0, .062, -h*.44))) for x in hammer_sign(w*1.75, .02)]
    return o
def fire(c, k=1.0, seed=1, hot=True):
    """Open fire seen from above: orange and red tongues, a small pale heart low among them."""
    R = random.Random(seed); out = [EP.flame(c, (0, -.08, 1), .095*k, .56*k, .22, "glow_fire", 6, seed), EP.flame(c+V((0, -.05*k, .02*k)), (0, -.30, 1), .052*k, .26*k, .16, "glow_eye", 5, seed+3)] if hot else []; a0 = R.uniform(0, 1.5)
    for i in range(5): a = a0+math.pi*2*i/5+R.uniform(-.3, .3); d = V((math.cos(a), math.sin(a), 0)); out.append(EP.flame(c+d*.078*k, d*.42+UP, .066*k, R.uniform(.28, .46)*k, .24, "glow_fire" if i % 2 else "glow_ember", 5, seed+i))
    return out
def fire_bowl(c, k=1.0, seed=1):
    """A square granite foot, a black iron bowl with a brass lip, fire in it."""
    return [dblock(.26*k, .26*k, .16*k, c, GRAN, (0, 0, seed*17), .02*k, seed), place(lathe([(.075*k, .15*k), (.07*k, .20*k), (.17*k, .32*k), (.185*k, .36*k)], color=iron, sides=8, bevel=0), c), place(lathe([(.185*k, .355*k), (.205*k, .375*k), (.20*k, .405*k), (.155*k, .40*k), (.12*k, .37*k)], color=brass, sides=8, bevel=0), c), *fire(c+UP*.37*k, .95*k, seed)]
RUNE = [(((0, -.5), (0, .5)), ((0, .5), (.3, .2)), ((0, .1), (.3, -.2))), (((-.25, -.5), (-.25, .5)), ((-.25, .5), (.25, .1)), ((.25, .1), (.25, -.5))), (((-.28, -.5), (0, .5)), ((0, .5), (.28, -.5)), ((-.14, 0), (.14, 0))), (((-.25, .5), (.25, -.5)), ((.25, .5), (-.25, -.5))), (((0, -.5), (0, .5)), ((-.25, .2), (0, .5)), ((.25, .2), (0, .5)))]
def rune(i, h=.2, w=.022, kind="glow_ember"):
    """A carved letter of ember light in the XZ plane, facing +Y, its middle at the origin."""
    mb = MB()
    for a, b in RUNE[i % len(RUNE)]: a, b = V((a[0]*h, 0, a[1]*h)), V((b[0]*h, 0, b[1]*h)); s = (b-a).cross(V((0, 1, 0))).normalized()*w/2; e = (b-a).normalized()*w*.3; mb.face((a-s-e, b-s+e, b+s+e, a+s-e), "gold", (0, 1, 0))
    return mb.obj(kind)
def rest_of(path, names, hidden=()):
    """The exporter writes the first moment of the fire clip as a part's rest. These parts begin that clip in the middle of a blow; at rest they are as they were built."""
    import json, struct
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20+n]); rest = b[20+n:]
    for x in j["nodes"]:
        if x["name"] in names: x.pop("scale", None); x.pop("rotation", None)
        if x["name"] in hidden: x["scale"] = [.001]*3
    t = json.dumps(j, separators=(",", ":")).encode(); t += b" "*(-len(t) % 4); open(path, "wb").write(b"glTF"+struct.pack("<III", 2, 20+len(t)+len(rest), len(t))+b"JSON"+t+rest)
def quiet(idle, *parts):
    """Bursts are nothing but a point until a blow, also while the tower idles."""
    for o in parts: idle[o] = {"scale": [(0, .001), (1.0, .001)]}
VIEWS = lambda G, F, times: {"game": dict(G), "lv1": dict(G, hide=["Lv2", "Lv3"]), "lv2": dict(G, hide=["Lv3"]), "night": dict(G, night=True), **{"t%d" % i: dict(G, turn=i, hide=["Lv2", "Lv3"]) for i in range(1, 6)}, **{"f%d" % i: dict(F, cl="fire", t=t) for i, t in enumerate(times)}}
# ================================================================ MAGMA VENT
ARMS = (90, 210, 330); WAY = (30, 150, 270)          # the three channels run to the outer hexagons; between them stand the rune stones
def basin(c, a, R, seed):
    """The end of a channel: a square-cut trough of granite with an iron band, lava standing in it, a stub of basalt behind."""
    b = []; d, s = V((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)), V((-math.sin(math.radians(a)), math.cos(math.radians(a)), 0))
    for k in range(1, 8): t = a+180+45*k; b.append(place(dblock(.40, .20, .36, (0, 0, 0), GRAN, ch=.03, seed=seed+k), c+at_((0, 0), .47, t, .10), (0, 0, t+90)))
    b.append(place(round_band([(.575, .20), (.60, .22), (.60, .30), (.575, .32)]), c, (0, 0, a))); b += [aim(ball(.026, color=BT, detail=1), c+at_((0, 0), .592, a+180+45*k, .26), at_((0, 0), 1, a+180+45*k)) for k in range(1, 8)]
    mb = MB()
    for x, y, r, h in ((.60, .13, .15, .62), (.62, -.13, .13, .42)): p = c+d*x+s*y; column(mb, p.x, p.y, r, h, R, .09, (d.x*.05, d.y*.05))
    return b+[mb.obj()]
def magma():
    """A broken ring of basalt round a glowing shaft; from it lava creeps down three iron-bound channels into three troughs. The shaft swells and bursts."""
    R = random.Random(5); b = []; mb = MB()
    near = lambda a, L: min(abs((a-x+180) % 360-180) for x in L)
    for k in range(27):          # the outer row, high between the channels, broken low beside them
        a = 360*k/27+R.uniform(-3, 3); q = near(a, ARMS)
        if q < 17: continue
        r = .735+R.uniform(-.02, .02); h = .30+.52*max(0, 1-abs(near(a, WAY))/44)+R.uniform(-.07, .10); p = at_((0, 0), r, a); column(mb, p.x, p.y, .118, h, R, .09, (p.x*.10, p.y*.10))
    for k in range(18):
        a = 360*k/18+9+R.uniform(-3, 3)
        if near(a, ARMS) < 14: continue
        p = at_((0, 0), .555, a); column(mb, p.x, p.y, .105, .40+.24*max(0, 1-near(a, WAY)/44)+R.uniform(-.05, .07), R, .09, (0, 0), heat=.7)
    b.append(mb.obj())
    for i, a in enumerate(WAY):          # three rune stones of the dwarves hold the ring together
        o = [dblock(.34, .24, .98, c=GRAN, ch=.045, seed=i+40, taper=.86), dblock(.39, .29, .10, (0, 0, .70), IRON, ch=.018, seed=i), place(rune(i, .26, .030), (0, .118, .42), (3.4, 0, 0))]+[place(ball(.024, color=BT, detail=1), (x, .15, .75)) for x in (-.13, 0, .13)]
        b += [place(x, at_((0, 0), .72, a, .09), (0, 0, a-90)) for x in o]
    b += lava(ngon(.50, 14), lambda x, y, h: V((x, y, .40+h)), R, 9, .45)
    zc = lambda r: .37-.10*(r-.45)/(1.40-.45)          # the lava falls a little on its way out
    for i, a in enumerate(ARMS):
        rot = Matrix.Rotation(math.radians(a), 3, "Z"); F = lambda x, y, h: rot @ V((x, y, zc(x)+h)); b += lava([(.44, -.135), (1.42, -.135), (1.42, .135), (.44, .135)], F, R, 11, .5, .013, .018)
        for s in (-1, 1):
            for j in range(3): b.append(place(dblock(.265, .17, .385-.03*j, (.735+.275*j, s*.215, .09), GRAN, ch=.026, seed=i*9+j+s), rot=(0, 0, a)))
        for x in (.80, 1.10):          # iron bands over both walls and across
            z = .50-.03*(x > 1); P = [(-.325, .10), (-.325, z), (-.29, z+.035), (.29, z+.035), (.325, z), (.325, .10), (.30, .10), (.30, z-.01), (.28, z+.005), (-.28, z+.005), (-.30, z-.01), (-.30, .10)]
            mb = MB(); w = .045
            for (p, q) in zip(P[:5], P[1:6]):
                n = V((0, -(q[1]-p[1]), q[0]-p[0])); mb.face([V((x-w, p[0], p[1])), V((x+w, p[0], p[1])), V((x+w, q[0], q[1])), V((x-w, q[0], q[1]))], mul(IRON, 1.5 if n.z > .1 else 1), n)
            for e in (-1, 1):
                for (p, q) in zip(P[:5], P[1:6]): pi, qi = [(u[0]*.92, u[1]-.03) if abs(u[1]-z) < .04 else (u[0]*.92, u[1]) for u in (p, q)]; mb.face([V((x+e*w, *u)) for u in (p, q, qi, pi)], mul(IRON, 1.15), (e, 0, 0))
            b += [place(mb.obj(), rot=(0, 0, a))]+[place(ball(.026, (x, s*.215, z+.04), BT, detail=1), rot=(0, 0, a)) for s in (-1, 1)]
        c = at_((0, 0), 1.732, a); b += basin(c, a, R, 60+i*10); b += lava(ngon(.375, 8, (c.x, c.y), .5), lambda x, y, h: V((x, y, .265+h)), R, 6, .45, .015)
    base = join(b, "Base"); C = shapes.centres("propeller"); dfoot("propeller", lambda x, y: math.hypot(x, y) < .72 or any(math.dist((x, y), c) < .50 for c in C[1:]))
    # ---- what moves: the swelling dome in the shaft, the burst, three small ones in the troughs
    o = lava(ngon(.43, 12), lambda x, y, h: V((x, y, .40+.20*math.cos(min(1, math.hypot(x, y)/.44)*math.pi/2)+h)), R, 1, 0); [bpy.data.objects.remove(x) for x in o]
    sw = EP.magma(.36, 5); place(sw, scale=(.96, .96, .62)); sw = join([sw, ball(.374, color="gold", detail=2, kind="glow_fire", squash=(.96, .96, .61))], "Swell"); place(sw, (0, 0, .42)); pivot(sw, (0, 0, .36)); parent(sw, base)
    J = [EP.flame((0, 0, .30), (.05, .03, 1), .24, 1.75, .06, "glow_eye", 8, 3)]
    for i in range(7): a = 2*math.pi*i/7+.3; d = V((math.cos(a), math.sin(a), 0)); J.append(EP.flame(d*.16+UP*.30, d*R.uniform(.28, .55)+UP, .17, R.uniform(.95, 1.45), .12, "glow_fire" if i % 2 else "glow_ember", 6, i+20))
    for i in range(6): a = 2*math.pi*i/6; d = V((math.cos(a), math.sin(a), 0)); J.append(place(EP.magma(.075, i+3), d*R.uniform(.5, .8)+UP*R.uniform(1.15, 1.75)))
    jet = join(J, "Jet"); pivot(jet, (0, 0, .34)); parent(jet, base); S = .001
    fk = {sw: {"scale": [(0, 1), (.1, (1.12, 1.12, 1.35)), (.1667, (1.24, 1.24, 1.9)), (.2333, (1.1, 1.1, .5)), (.45, (.9, .9, .7)), (.9, 1)]}, jet: {"scale": [(0, S), (.1333, S), (.2, (1.0, 1.0, .85)), (.2667, (1.18, 1.18, 1.12)), (.3667, (1.12, 1.12, 1.0)), (.5, (.8, .8, .62)), (.6333, (.4, .4, .2)), (.7, S), (.9, S)], "rot": [(0, (0, 0, 0)), (.1333, (0, 0, 0)), (.7, (0, 0, 40)), (.9, (0, 0, 0))]}}
    for i, a in enumerate(ARMS):
        c = at_((0, 0), 1.732, a, .24); q = join(fire(V((0, 0, 0)), 1.75, i+5), "Pop%d" % i); place(q, c); pivot(q, c); parent(q, base); fk[q] = {"scale": [(0, S), (.1667, S), (.2333, .9), (.3, 1.1), (.4333, .8), (.6, S), (.9, S)]}
    parent(empty("Muzzle", (0, 0, .75)), base); idle = {sw: {"scale": [(2.0*i/8, (1+.03*math.sin(math.pi*i/4), 1+.03*math.sin(math.pi*i/4), 1+.16*math.sin(math.pi*i/4))) for i in range(9)]}}; quiet(idle, *[o for o in fk if o is not sw])
    # ---- level 3: brass caps and a second rune ring on the stones; level 4: burning bowls on the troughs' backs, brass on the bands
    L = []
    for a in WAY: L += [place(x, at_((0, 0), .72, a, .09), (0, 0, a-90)) for x in (place(repaint(dblock(.35, .26, .11, c=BM, ch=.03, seed=1), brass), (0, 0, .97)), place(repaint(lathe([(.17, 0), (.11, .06), (0, .24)], color=BM, sides=4, bevel=0, spin=.5), brass), (0, 0, 1.07)))]
    parent(join(L, "Lv2"), base); L = []
    for a in ARMS:
        c = at_((0, 0), 1.732, a)
        L.append(place(round_band([(.575, .335), (.625, .355), (.625, .425), (.575, .465), (.52, .468), (.50, .44)], fn=brass), c, (0, 0, a)))
        for s in (-1, 1): p = c+at_((0, 0), .50, a+s*68, .44); L += [place(repaint(plate([(-.075, 0), (.075, 0), (.06, .12), (0, .40), (-.06, .12)], .07, IRON), iron), p, (0, 0, a+s*68-90)), place(ball(.05, p+UP*.42, BT, detail=1))]
    parent(join(L, "Lv3"), base)
    clip("idle", 2.0, idle, loop=True); clip("fire", .9, fk); G = dict(target=(0, .1, .45), dist=13.5, cl="idle")
    names = [o.name for o in fk if o is not sw]; H.done("magma", "propeller", VIEWS(G, dict(G, dist=12, res=(520, 440), hide=["Lv2", "Lv3"]), (.1, .17, .2, .27, .4, .55))|{"near": dict(cl="idle", turn=.35, pitch=36, target=(0, 0, .5), dist=9.5, res=(800, 610))}); rest_of(os.path.join(ASSETS, "towers", "magma.glb"), (), names)
# ================================================================ VOLCANO FORGE
ZT = 3.12; RT = .72          # the crater's rim
def slope_r(z): u = max(0, min(1, (z-.10)/(ZT-.10))); return RT+1.30*(1-u)**1.45          # how wide the mountain is at a height
def lobes(a, z): u = max(0, min(1, (z-.10)/(ZT-.10))); return 1+.085*(1-u)*math.cos(math.radians(6*(a-30)))          # its six feet stand on the six outer hexagons
def mountain(R):
    """The black rock itself: one hollow cone of broad broken planes on six feet, ledges like steps, a wall of basalt pillars under the rim."""
    bm = bmesh.new(); N = 84; Z = [-.05, .10, .32, .56, .60, .90, 1.24, 1.29, 1.62, 1.98, 2.03, 2.36, 2.72, ZT, ZT, ZT-.52, ZT-.60]; G = []
    for j, z in enumerate(Z):
        ring_ = []
        for i in range(N):
            a = 360*i/N; r = slope_r(z)*lobes(a, z) if j < 13 else (RT+.02, RT-.12, RT-.24, .02)[j-13]; led = {3: .05, 4: -.05, 6: .045, 7: -.05, 9: .04, 10: -.045}.get(j, 0); p = at_((0, 0), 1, a)
            if j < 13: r += led+.17*noise.noise(V((p.x*2.1, p.y*2.1, z*1.5+4)))*(1.1-z/ZT*.7)+.09*noise.noise(V((p.x*5.2, p.y*5.2, z*3.1)))
            x, y = p.x*r, p.y*r
            if abs(x) < .66 and z < 1.42 and abs(y) > 1.12: y = math.copysign(1.12, y)          # room for the hall behind both gates
            ring_.append(bm.verts.new((x, y, z)))
        G.append(ring_)
    for a, b in zip(G, G[1:]):
        for i in range(N): bm.faces.new((a[i], a[(i+1) % N], b[(i+1) % N], b[i]))
    bm.faces.new(G[0][::-1]); bm.faces.new(G[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); o = new_obj("rock", bm, BAS)
    m = o.modifiers.new("d", "DECIMATE"); m.ratio = .52; craft.apply_mods(o)
    def fn(c, n):
        q = mix(BAS, "5b525a", max(0, min(1, n.z*1.1))); q = mix(q, "2b2329", max(0, .55-c.z*.5)); inn = math.hypot(c.x, c.y) < RT-.10
        return mix(q, "c23a14", .55) if inn else q
    return EP.planes(o, fn, 9)
def vein(sk, pts, w, seed=1, core=True, lift=.020, crumbs=True):
    """A stream of lava down the rock through (angle, height) points: glowing red, a bright thread in it, dark crust along both banks."""
    R = random.Random(seed); P = []
    for (a0, z0), (a1, z1) in zip(pts, pts[1:]):
        for i in range(5): t = i/5; P.append((a0+(a1-a0)*t, z0+(z1-z0)*t))
    P.append(pts[-1]); L = [sk.at(a+R.uniform(-1.2, 1.2), z)[0] for a, z in P]; N_ = [V((math.cos(math.radians(a)), math.sin(math.radians(a)), .75)).normalized() for a, z in P]; ws = w if hasattr(w, "__len__") else (w, w); W = [ws[0]+(ws[1]-ws[0])*i/(len(L)-1) for i in range(len(L))]; W = [x*R.uniform(.80, 1.22) for x in W]; out = []
    def band_(k, h, kind, c="gold", edge=None):
        mb = MB()
        for i in range(len(L)-1):
            d = (L[i+1]-L[i]).normalized(); e = lambda j: (N_[j].cross((L[min(j+1, len(L)-1)]-L[max(j-1, 0)]).normalized())).normalized()*W[j]*k; p, q = L[i]+N_[i]*h, L[i+1]+N_[i+1]*h; mb.face((p-e(i), q-e(i+1), q+e(i+1), p+e(i)), c, N_[i])
            if edge:
                for s in (-1, 1): mb.face((p+e(i)*s, q+e(i+1)*s, q+e(i+1)*s*1.5-N_[i+1]*(h+.05), p+e(i)*s*1.5-N_[i]*(h+.05)), edge, e(i)*s+N_[i])
        return mb.obj(kind)
    out.append(spare(band_(.62, lift, "vc", "2a1a1c", "2a1a1c"))); out.append(band_(.50, lift+.010, "glow_ember")); out.append(band_(.24, lift+.018, "glow_fire")) if core else None
    return out
def forge_gate(seed=1):
    """The way into the mountain: a great square gate of granite, chamfered at its upper corners, white-hot light deep inside, the gold hammer over it, stairs before it. Faces +Y, the wall's face at y=0, the sill at z=.36. Its stairs come forward to y=.72."""
    b = []; sill = .36; w, h, e = .47, 1.00, .18; I = [(-w, 0), (w, 0), (w, h-e), (w-e, h), (-w+e, h), (-w, h-e)]; at = lambda p, y: V((p[0], y, p[1]+sill)); mb, g = MB(), MB(); dp = .24
    for i in range(6):          # the passage: dark stone that glows redder the deeper it goes
        p, q = I[i], I[(i+1) % 6]; n = V((-(q[1]-p[1]), 0, q[0]-p[0])); mb.face((at(p, .02), at(q, .02), at(q, -dp), at(p, -dp)), ["a04a30", "a04a30", "ff8a3a", "ff8a3a"], n)
    g.face([at(p, -dp) for p in I], "gold", (0, 1, 0)); b += [spare(mb.obj()), g.obj("glow_fire"), place(plate([(-.24, 0), (.24, 0), (.20, .40), (0, .62), (-.20, .40)], .02, "gold"), (0, -dp+.03, sill))]; b[-1].data.materials.clear(); b[-1].data.materials.append(mat("glow_eye"))
    for s in (-1, 1):          # posts of three great blocks, the wings of the wall beside them
        for j, (z, hh) in enumerate(((.10, .46), (.56, .42), (.98, .38))): b.append(dblock(.30, .46, hh-.012, (s*(w+.145), -.10, z), GRANL if j == 1 else GRAN, ch=.040, seed=seed+j+s*3))
        b.append(place(plate([(0, -e-.02), (0, .02), (-e-.02, .02)], .34, GRAN, .02, seed=seed), (s*(w+.0), -.02, sill+h), (0, 0, 0) if s > 0 else (0, 0, 180)))
        for j, (z, hh) in enumerate(((.08, .54), (.62, .46), (1.08, .22))): b.append(dblock(.34, .60, hh-.012, (s*(w+.46), -.24, z), BAS, ch=.04, seed=seed+j+s*3+9))
        b += [place(x, (s*(w+.46), .062, 1.24)) for x in red_cloth(.28, .72, seed+s)]
    b += [dblock(1.74, .50, .30, (0, -.14, 1.355), GRAN, ch=.05, seed=seed+4), dblock(1.30, .46, .20, (0, -.16, 1.65), IRON, ch=.035, seed=seed+5), dblock(.62, .56, .52, (0, -.12, 1.345), GRANL, ch=.055, seed=seed+6)]
    b += [spare(place(x, (0, .175, 1.61))) for x in hammer_sign(1.55, .05)]
    for i in range(7): b.append(place(ball(.030, color=BT, detail=1), (-.54+.18*i, .08, 1.75))) if abs(i-3) > 1 else None
    for j in range(3): b.append(dblock(1.02+.10*j, .30, .30-.085*j, (0, .24+.20*j, .10), mix(GRANL, "c0603a", (.26, .12, .04)[j]), ch=.026, seed=seed+20+j))
    for s in (-1, 1): b.append(dblock(.17, .66, .40, (s*.66, .40, .10), GRAN, ch=.035, seed=seed+30+s))
    return b
def iron_crown(R):
    """A forged ring on the crater's rim, twelve plates with brass nails, eight broad teeth that lean outward."""
    n = 12; b = [round_band([(RT+.10, ZT-.22), (RT+.17, ZT-.18), (RT+.17, ZT+.06), (RT+.12, ZT+.11), (RT-.02, ZT+.11), (RT-.06, ZT+.04), (RT-.06, ZT-.16)], n, 0), round_band([(RT+.17, ZT-.17), (RT+.20, ZT-.15), (RT+.20, ZT-.10), (RT+.17, ZT-.08)], n, 0, brass)]
    for i in range(n): b.append(aim(ball(.030, color=BT, detail=1), at_((0, 0), (RT+.17)*math.cos(math.pi/n), 30*i+15, ZT-.01), at_((0, 0), 1, 30*i+15)))
    for i in range(6):
        t = plate([(-.17, 0), (.17, 0), (.15, .16), (.055, .46), (0, .54), (-.055, .46), (-.15, .16)], .10, IRON, .022, seed=i); t = place(t, rot=(-14, 0, 0)); b.append(place(t, at_((0, 0), RT+.09, 60*i, ZT+.02), (0, 0, 60*i-90)))
    return b
def volcano():
    """A small mountain of black rock that dwarves have made their forge: a crater with an iron crown, a great square gate full of red light in front (and its twin behind, for the hall runs right through). The crater throws bombs."""
    R = random.Random(9); rock = mountain(R); sk = Skin([rock]); b = [rock]; mb = MB()
    for a0 in (30, 150, 210, 330):          # pillars of basalt lean against the four free feet
        for k, (da, r, rr, h) in enumerate(((-13, 1.96, .17, .46), (0, 1.82, .20, 1.05), (11, 1.98, .15, .66), (-9, 1.66, .20, 1.50), (9, 1.60, .19, 1.24), (1, 2.14, .14, .30), (1, 1.46, .19, 1.86))):
            p = at_((0, 0), r+R.uniform(-.03, .03), a0+da+R.uniform(-1.5, 1.5)); u = p.normalized(); column(mb, p.x, p.y, rr, h+R.uniform(-.06, .08), R, .08, (-u.x*.12, -u.y*.12))
    for k in range(26):          # and a broken ring of them holds the rim
        a = 360*k/26+R.uniform(-3, 3); p = at_((0, 0), RT+.17, a); column(mb, p.x, p.y, .118, .52+R.uniform(-.20, .05), R, ZT-.70, (-p.x*.10, -p.y*.10))
    b.append(mb.obj())
    for i, (a, w) in enumerate(((2, 1), (62, .8), (122, .8), (178, 1), (240, .85), (300, .85))): b += vein(sk, [(a+R.uniform(-3, 3), ZT-.30), (a+6, 2.40), (a-6, 1.86), (a+4, 1.30), (a-2, .70), (a, .13)], (.13*w, .30*w), i)
    for a in (0, 180): b += [place(x, (0, 1.50 if a == 0 else -1.50, 0), (0, 0, a)) for x in forge_gate(3+a//60)]
    b += iron_crown(R); base = join([x for x in b if x], "Base"); dfoot("flower", lambda x, y: math.hypot(x, y) < 1.62)
    # ---- the crater: lava that heaves; the burst (the bombs themselves are proj_lava, thrown by the game)
    P = lava(ngon(.73, 14), lambda x, y, h: V((x, y, ZT-.13+.07*math.cos(math.hypot(x, y)*2)+h)), R, 11, .42, .022, .03); pool = join(P, "Pool"); pivot(pool, (0, 0, ZT-.42)); parent(pool, base); S = .001
    J = [EP.flame((0, 0, ZT-.15), (.03, -.03, 1), .30, 1.55, .05, "glow_eye", 8, 3)]
    for i in range(9): a = 2*math.pi*i/9+.2; d = V((math.cos(a), math.sin(a), 0)); J.append(EP.flame(d*.30+UP*(ZT-.12), d*R.uniform(.25, .6)+UP, .20, R.uniform(.75, 1.25), .12, "glow_fire" if i % 2 else "glow_ember", 6, i+20))
    jet = join(J, "Jet"); pivot(jet, (0, 0, ZT-.12)); parent(jet, base); fk = {pool: {"scale": [(0, 1), (.1333, (1, 1, .72)), (.3, (1, 1, .60)), (.4, (1, 1, 1.75)), (.5, (1, 1, 1.35)), (.8, (1, 1, .85)), (1.3, 1)]}, jet: {"scale": [(0, S), (.3, S), (.4, (1.05, 1.05, .95)), (.4667, (1.2, 1.2, 1.15)), (.6, (1.05, 1.05, .9)), (.8, (.6, .6, .4)), (.9333, S), (1.3, S)]}}
    parent(empty("Muzzle", (0, 0, ZT+.45)), base); idle = {pool: {"scale": [(2.4*i/8, (1, 1, 1+.10*math.sin(math.pi*i/4))) for i in range(9)]}}; quiet(idle, *[o for o in fk if o is not pool])
    # ---- level 3: brass on the crown's teeth and a rune on each; level 4: four great fire bowls on the pillars' feet, brass horns over the gates
    L = []
    for i in range(6):
        L.append(place(place(repaint(plate([(-.10, .26), (.10, .26), (.075, .50), (0, .74), (-.075, .50)], .135, BM, .02), brass), rot=(-14, 0, 0)), at_((0, 0), RT+.09, 60*i, ZT+.02), (0, 0, 60*i-90))); L.append(place(place(rune(i, .20, .030, "glow_fire"), (0, .054, .13), (-14, 0, 0)), at_((0, 0), RT+.095, 60*i, ZT+.02), (0, 0, 60*i-90)))
    parent(join(L, "Lv2"), base); L = []
    for a in (30, 150, 210, 330): L += fire_bowl(at_((0, 0), 2.16, a, .10), 1.35, a)
    for a in (0, 180):
        for s in (-1, 1): L.append(place(repaint(tube([(s*.60, -.06, 1.84), (s*.80, -.06, 1.90), (s*.96, -.06, 2.08), (s*.99, -.06, 2.32)], [.105, .10, .065, 0], BM, 7), brass), (0, 1.50 if a == 0 else -1.50, 0), (0, 0, a)))
    parent(join(L, "Lv3"), base); clip("idle", 2.4, idle, loop=True); clip("fire", 1.3, fk); G = dict(target=(0, 0, 1.4), dist=17, cl="idle")
    names = [o.name for o in fk if o is not pool]; H.done("volcano", "flower", VIEWS(G, dict(G, dist=19, target=(0, 0, 2), res=(520, 520), hide=["Lv2", "Lv3"]), (.1, .3, .4, .47, .57, .7))|{"near": dict(cl="idle", turn=2.7, pitch=32, target=(0, 0, 1.3), dist=12, res=(800, 700), hide=["Lv2", "Lv3"])}); rest_of(os.path.join(ASSETS, "towers", "volcano.glb"), (), names)
# ================================================================ IRON DRAGON
WI, WO, WT, WM = 1.15, 1.80, .72, 1.48          # the wall it lies on: inside, outside, top, the line its back follows; round the hollow at HC
SK = "3a3b45"; SKL = "5d6070"
def curve(P, n):
    """n points (place, thickness) evenly along a smooth line through P = [(place, thickness)]."""
    L = []; Q = [P[0]]+list(P)+[P[-1]]
    for i in range(len(P)-1):
        a, b, c, d = Q[i:i+4]
        for k in range(12):
            t = k/12; f = lambda x, y, z, w: .5*(2*y+(z-x)*t+(2*x-5*y+4*z-w)*t*t+(3*y-x-3*z+w)*t**3); L.append((f(a[0], b[0], c[0], d[0]), f(a[1], b[1], c[1], d[1])))
    L.append(P[-1]); D = [0]
    for a, b in zip(L, L[1:]): D.append(D[-1]+(b[0]-a[0]).length/max(.10, (a[1]+b[1])/2)**.6)          # thin parts get shorter plates
    out = []
    for i in range(n+1):
        t = D[-1]*i/n; k = max(0, min(len(L)-2, next((j for j in range(len(D)-1) if D[j+1] >= t), len(L)-2))); f = (t-D[k])/(D[k+1]-D[k]); out.append((L[k][0].lerp(L[k+1][0], f), L[k][1]+(L[k+1][1]-L[k][1])*f))
    return out
def scales(P, n, up=UP, N=12, seed=1, glow=lambda i: True, rim=lambda i: i % 2 == 0, keel=.10):
    """A body of lapped iron plates along a line from the tail to the head: every plate lies over the one behind it, a brass edge here and there, ember light under the lips. Returns objects and [(top of plate, forward, up, thickness)]."""
    C = curve(P, n); out, tops = [], []; R = random.Random(seed)
    for i in range(n):
        (a, ra), (b, rb) = C[i], C[i+1]; d = (b-a).normalized(); u = up(i/n) if callable(up) else up; u = (u-d*u.dot(d)).normalized(); l = (b-a).length; o = lambda c, r: oval(c, d, u, r*1.02, r, N, keel, .25)
        c = tone(SK, .10, .5, R); q = loft([o(a-d*l*.16, ra*.93), o(a-d*l*.14, ra*1.13), o(a+d*l*.35, ra*1.08), o(b, rb*.98), o(b+d*l*.30, rb*.80)], c, .014, k=.20, seed=seed+i)
        mid = a.lerp(b, .5); repaint_by(q, lambda p, nn, c0, m=mid, u=u: mul(mix(c0, SKL, max(0, nn.dot(u))*.42), 1.0 if nn.dot(u) > -.1 else .62)); out.append(q)
        if rim(i): out.append(repaint(loft([o(a-d*(l*.16+.012), ra*1.115), o(a-d*(l*.16-.010), ra*1.165), o(a-d*(l*.16-.045), ra*1.155)], BM, 0), brass))
        if glow(i): g = loft([o(a-d*l*.30, ra*.96), o(a-d*l*.10, ra*1.00)], "gold", 0, caps=False); g.data.materials.clear(); g.data.materials.append(mat("glow_ember")); out.append(g)
        tops.append((a.lerp(b, .30)+u*(ra+rb)/2*1.06, d, u, (ra+rb)/2))
    return out, tops
def repaint_by(o, fn):
    la = o.data.color_attributes["Col"].data
    for p in o.data.polygons:
        for l in p.loop_indices: la[l].color = (*col(fn(p.center, p.normal, la[l].color[:3]))[:3], 1)
    return o
def fin(p, d, u, h, l, th=.05, c=None):
    """One blade of the comb on its back, swept towards the tail, brass with a dark root."""
    o = plate([(-l*.5, -.03), (l*.5, -.03), (l*.22, h*.42), (-l*.62, h), (-l*.40, h*.40)], th, BM, .012); repaint_by(o, lambda q, n, c0: mix("5a3a20", BT if n.z > .2 else BM, min(1, .25+q.z/h*1.2))); return stand(o, p, d, u)
def stand(o, p, d, u):
    """Puts something modelled with its front along +X and its top along +Z at p, looking along d."""
    d = d.normalized(); u = (u-d*u.dot(d)).normalized(); o.data.transform(Matrix.Translation(p) @ Matrix((d, u.cross(d), u)).transposed().to_4x4()); return o
def claw(p, d, l=.20, r=.045, glow=None):
    """A hooked talon from p along d, its tip bent down."""
    d = V(d).normalized(); return repaint(tube([p-d*l*.2, p+d*l*.35+UP*l*.16, p+d*l*.80+UP*l*.02, p+d*l*1.05-UP*l*.34], [r*.9, r, r*.66, 0], BM, 6), brass)
def polar(a, r, z): return at_(HC, r, a, z)
LINE = [(-55, 1.50, 1.10, .045), (-40, 1.46, .93, .10), (-20, 1.44, .90, .165), (2, WM, .96, .235), (24, WM, 1.06, .33), (44, WM, 1.15, .42), (64, WM, 1.17, .43), (84, WM, 1.17, .44), (104, WM, 1.17, .45), (120, WM, 1.10, .37), (128, WM, 1.05, .22)]
NP_ = polar(108, WM-.02, 1.30)          # where the neck turns
NECK = [((0, -.02, .02), .43), ((0, -.17, .40), .37), ((0, -.27, .80), .32), ((0, -.17, 1.18), .29), ((0, .10, 1.44), .27), ((0, .36, 1.50), .25)]
JOINT = V((0, .34, 1.50))          # where the skull sits on the neck
def back(a, f, up_=0.0):
    """A point on the dragon's back at an angle of its curve: f = degrees down from the ridge, outward +, inward -; up_ = how far off the skin."""
    q = sorted(LINE); z, t = (float(np.interp(a, [x[0] for x in q], [x[k] for x in q])) for k in (2, 3)); rad = at_((0, 0), 1, a); f = math.radians(f); return polar(a, WM, z)+(rad*math.sin(f)+UP*math.cos(f))*(t*1.08+up_)
def legs():
    """Two haunches, two arms stretched out before its breast, talons over the edge of the wall. Returns objects and the talons' places [(root, way)]."""
    b, T = [], []; ir = lambda o: repaint_by(o, lambda p, n, c0: mul(mix(c0, SKL, max(0, n.z)*.45), 1 if n.z > -.2 else .7))
    for s in (-1, 1):
        rad = lambda a: at_((0, 0), 1, a); fw = lambda a: at_((0, 0), 1, a+90)
        h, k, f = polar(35, WM+s*.27, 1.14), polar(58 if s < 0 else 54, WM+s*.50, 1.20), polar(42, WM+s*.30, .80); out = rad(45)*s
        b += [ir(limb(h, k, out, ((-.40, .18, .14), (.0, .34, .25), (.5, .33, .24), (1.0, .20, .16), (1.15, .09, .07)), SK, 12, k=.2, seed=3)), ir(limb(k, f, out, ((-.10, .13, .11), (.5, .10, .09), (1.05, .09, .08)), SK, 8, k=.2)), repaint(sweep(oval(h.lerp(k, .80), k-h, out, .245, .175, 12), [(-.01, -.022), (.014, -.018), (.014, .018), (-.01, .022)], BM, "vc", (k-h).normalized()), brass)]
        g = polar(52, WM+s*.31, WT+.02); b.append(ir(limb(f-UP*.02, g+fw(52)*.10+UP*.03, UP, ((-.1, .11, .08), (.5, .14, .08), (1.0, .12, .055)), SK, 8, k=.2)))
        for j in (-1, 0, 1): d = (fw(54)+rad(54)*(s*.35+j*.42)).normalized(); T.append((g+fw(52)*.09+rad(52)*j*.085+UP*.03, d))
        S, E, W = polar(100, WM+s*.30, 1.20), polar(119 if s > 0 else 122, WM+s*.45, 1.10), polar(141, WM+s*.20, .84); out = rad(112)*s
        b += [ir(limb(S, E, out, ((-.35, .14, .11), (.0, .26, .19), (.6, .22, .16), (1.05, .13, .10)), SK, 12, k=.2, seed=4)), ir(limb(E, W, UP, ((-.12, .12, .11), (.15, .145, .13), (.8, .105, .095), (1.1, .10, .08)), SK, 10, k=.2, seed=5)), repaint(sweep(oval(E.lerp(W, .55), W-E, UP, .135, .125, 10), [(-.01, -.03), (.02, -.024), (.02, .024), (-.01, .03)], BM, "vc", (W-E).normalized()), brass)]
        g = polar(148, WM+s*.18, WT+.02); b.append(ir(limb(W, g+UP*.02, UP, ((-.1, .11, .09), (.5, .15, .09), (1.0, .14, .055)), SK, 8, k=.2)))
        for j in (-1, 0, 1): d = (fw(150)+rad(150)*(s*.12+j*.34)).normalized(); T.append((g+rad(148)*j*.085+UP*.03, d))
    return b, T
def wall_of(R):
    """Half a ring of granite: great square blocks, a dark basalt foot, slits of forge light, a gate in the hollow, a heavy pier with an iron cap at each end."""
    b = []; mb = MB(); n = lambda r: round(math.radians(H.A1-H.A0)*r/.46); fl = lambda z: .07*max(0, 1-(z-.08)/.3); A0, A1 = H.A0, H.A1; out = lambda t, z: polar(A0+(A1-A0)*t, WO+fl(z), z); inn = lambda t, z: polar(A1+(A0-A1)*t, WI-fl(z), z)
    slits = [(a, .115) for a in (15, 45, 75, 105, 135, 165)]; skip = lambda p: .24 < p.z < .58 and any((V((p.x, p.y, 0))-V((*polar(a, WO, 0)[:2], 0))).length < .02 for a, w in slits)
    courses(mb, out, .08, .34, 1, n(WO), False, R, c=BAS, lo=True, depth=.05, bevel=.026, chip=.12, gap=.008); courses(mb, out, .34, WT-.10, 1, n(WO)+1, False, R, c=GRAN, lo=True, depth=.04, bevel=.024, chip=.12, gap=.008)
    courses(mb, inn, .08, .34, 1, n(WI), False, R, c=BAS, lo=True, depth=.05, bevel=.026, chip=.12, gap=.008); courses(mb, inn, .34, WT-.10, 1, n(WI), False, R, c=GRAN, lo=True, depth=.04, bevel=.024, chip=.12, gap=.008)
    K = 48; J = [A0+(A1-A0)*i/22 for i in range(23)]
    for i in range(K):
        a, c = A0+(A1-A0)*i/K, A0+(A1-A0)*(i+1)/K; m = at_((0, 0), 1, (a+c)/2); mb.face((polar(a, WO, .05), polar(c, WO, .05), polar(c, WO, WT-.08), polar(a, WO, WT-.08)), dwarf_joint(GRAN), m); mb.face((polar(a, WI, .05), polar(c, WI, .05), polar(c, WI, WT-.08), polar(a, WI, WT-.08)), dwarf_joint(GRAN), -m); mb.face((polar(a, WI, WT-.09), polar(c, WI, WT-.09), polar(c, WO, WT-.09), polar(a, WO, WT-.09)), dwarf_joint(BAS), UP)
    for p, q in zip(J, J[1:]):          # the walk on top: one course of long slabs that stand out over both faces
        c = dwarf_stone(GRANL, R); g = .35; p += g; q -= g; r0, r1 = WI-.075, WO+.075; e = .028; z = WT; m = at_((0, 0), 1, (p+q)/2); hi = mix(mul(c, 1.15), "d8ccc0", .25)
        mb.face((polar(p, r0+e, z), polar(q, r0+e, z), polar(q, r1-e, z), polar(p, r1-e, z)), [mul(c, .94), mul(c, .94), mul(c, 1.05), mul(c, 1.05)], UP)
        for r_, e_, sg in ((r0, e, -1), (r1, -e, 1)): mb.face((polar(p, r_, z-e), polar(q, r_, z-e), polar(q, r_+e_, z), polar(p, r_+e_, z)), hi, m*sg+UP); mb.face((polar(p, r_, z-.13), polar(q, r_, z-.13), polar(q, r_, z-e), polar(p, r_, z-e)), c, m*sg); mb.face((polar(p, r_, z-.13), polar(q, r_, z-.13), polar(q, r_-sg*.08, z-.13), polar(p, r_-sg*.08, z-.13)), mul(c, .5), -UP)
    b.append(mb.obj())
    for a, w in slits+[(60, 0), (120, 0)]:          # square slits in iron frames, ember light in them
        o = [place(plate([(-.13, 0), (.13, 0), (.13, .20), (.08, .25), (-.08, .25), (-.13, .20)], .09, IRON, .014), (0, .02, 0)), plate([(-.075, .05), (.075, .05), (.075, .175), (.05, .20), (-.05, .20), (-.075, .175)], .02, "gold", 0)]; place(o[1], (0, .072, 0)); o[1].data.materials.clear(); o[1].data.materials.append(mat("glow_fire")); r_ = WO+.045 if w else WI-.045; b += [place(x, polar(a, r_, .33), (0, 0, a-90 if w else a+90)) for x in o]
    for a, s in ((A0, -1), (A1, 1)):
        c = polar(a-s*4, (WI+WO)/2, .08); b += [dblock(.88, .52, .34, c, BAS, (0, 0, a), .045, 3+s), dblock(.80, .46, .42, c+UP*.33, GRAN, (0, 0, a), .05, 5+s), dblock(.88, .54, .10, c+UP*.745, IRON, (0, 0, a), .025, 7+s)]
        q = at_((0, 0), 1, a+s*90); b += [place(x, c+UP*.80+q*.275, (0, 0, a+s*90-90)) for x in red_cloth(.40, .58, 3+s)]; b += [place(ball(.028, color=BT, detail=1), c+UP*.80+q*.272+at_((0, 0), x, a)) for x in (-.36, .36)]
    return b
def skull():
    """The head, its joint at the origin, looking along +Y: long wedge of iron plates, heavy brows, brass horns swept back, burning eyes. -> (upper head, lower jaw round its hinge)"""
    sec = lambda y, w, zb, zt, tw, m=.5: [V(p) for p in ((-w*.62, y, zb), (w*.62, y, zb), (w, y, zb+(zt-zb)*.30), (w*.97, y, zb+(zt-zb)*m), (tw, y, zt), (-tw, y, zt), (-w*.97, y, zb+(zt-zb)*m), (-w, y, zb+(zt-zb)*.30))]; hue = lambda o: repaint_by(o, lambda p, n, c0: mul(mix(c0, SKL, max(0, n.z)*.5), 1 if n.z > -.3 else .55))
    u = [hue(loft([sec(-.16, .20, -.12, .20, .10), sec(.02, .29, -.14, .31, .15), sec(.24, .315, -.12, .33, .17), sec(.42, .25, -.09, .25, .13)][::1], SK, .022, k=.2)), hue(loft([sec(.34, .235, -.10, .19, .10), sec(.62, .185, -.09, .155, .08), sec(.88, .185, -.10, .155, .09), sec(1.04, .17, -.12, .11, .08), sec(1.11, .11, -.15, .02, .06)], tone(SK, .1), .020, k=.2))]
    for s in (-1, 1):
        u.append(repaint(tube([(s*.17, .02, .24), (s*.27, -.16, .38), (s*.36, -.42, .47), (s*.40, -.72, .62), (s*.37, -.92, .84)], [.105, .10, .078, .046, 0], BM, 8), brass)); u.append(repaint(tube([(s*.27, .02, -.02), (s*.38, -.16, .02), (s*.46, -.40, .10)], [.075, .055, 0], BM, 6), brass)); u.append(repaint(tube([(s*.24, -.02, -.10), (s*.32, -.16, -.13), (s*.38, -.32, -.10)], [.055, .04, 0], BM, 6), brass))
        br = plate([(-.20, -.02), (.17, -.04), (.20, .015), (.04, .065), (-.24, .11)], .17, SK, .018); u.append(hue(stand(br, V((s*.215, .27, .245)), V((-s*.30, 1, -.32)), V((s*.22, 0, 1)))))          # the brow juts over the eye
        P = [V((s*x, y, z)) for x, y, z in ((.322, .24, .115), (.262, .44, .085), (.250, .43, .160), (.300, .26, .200))]; e = MB(); n = V((s, .3, .25)); e.face([p+n*.012 for p in P], "gold", n); u.append(e.obj("glow_eye"))
        u.append(repaint(tube([(s*.09, .98, .13), (s*.115, 1.04, .185), (s*.12, .98, .24)], [.05, .042, 0], BM, 5), brass)); g = ball(.030, (s*.135, 1.075, .035), "gold", detail=1, kind="glow_ember"); u.append(g)
        for y, l, x in ((.99, .15, .125), (.84, .105, .165), (.70, .12, .165), (.56, .09, .18), (.44, .08, .20)): u.append(EP.tooth(V((s*x, y, -.085)), V((s*.10, .10, -1)), .032, l, "f0e2c0"))
    for y, h, l in ((-.02, .22, .22), (.20, .17, .20), (.44, .10, .16), (.62, .075, .13)): u.append(fin(V((0, y, {-.02: .30, .20: .32, .44: .22, .62: .15}[y])), V((0, 1, 0)), UP, h, l, .045))
    m = MB(); m.face([V((x, y, z)) for x, y, z in ((-.17, .10, -.115), (.17, .10, -.115), (.12, .98, -.108), (-.12, .98, -.108))], "gold", -UP); u.append(m.obj("glow_ember"))
    j = [hue(loft([sec(-.02, .23, -.13, .02, .19), sec(.26, .225, -.13, .0, .18), sec(.60, .16, -.10, .0, .13), sec(.88, .135, -.10, .03, .11), sec(.99, .08, -.05, .035, .06)], tone(SK, .1), .018, k=.2))]
    m = MB(); m.face([V((x, y, z)) for x, y, z in ((-.16, .02, .024), (.16, .02, .024), (.09, .84, .036), (-.09, .84, .036))], "gold", UP); j.append(m.obj("glow_ember")); m = MB(); m.face([V((x, y, z)) for x, y, z in ((-.09, .02, .032), (.09, .02, .032), (.04, .62, .040), (-.04, .62, .040))], "gold", UP); j.append(m.obj("glow_fire"))
    for s in (-1, 1):
        for y, l, x in ((.90, .13, .095), (.74, .09, .125), (.58, .10, .14), (.42, .07, .17)): j.append(EP.tooth(V((s*x, y, .02)), V((s*.12, .05, 1)), .028, l, "f0e2c0"))
        j.append(repaint(tube([(s*.19, .16, -.08), (s*.25, .02, -.17), (s*.27, -.14, -.22)], [.05, .035, 0], BM, 6), brass))
    j.append(repaint(tube([(0, .86, -.09), (0, .84, -.19), (0, .74, -.28)], [.05, .035, 0], BM, 6), brass)); return u, j
def dragon():
    """A dragon of black iron and brass, lying round a free hollow on a granite wall as if it had been carved there and had woken: the tail runs out over one arm of the wall, its claws hold the other, neck and head rise over the front and turn."""
    R = random.Random(12); b = wall_of(R); dfoot("crescent", lambda x, y: WI+.05 < math.hypot(x, y-HC.y) < WO-.05)
    body, tops = scales([(polar(a, r, z), t) for a, r, z, t in LINE], 19, seed=2, glow=lambda i: i % 3 == 1 or i > 12); b += body
    for i, (p, d, u, t) in enumerate(tops[1:-2]): b.append(fin(p-u*.02, d, u, .12+.42*t, .14+.38*t, .035+.05*t))
    tip = polar(-55, 1.50, 1.10); d = (tip-polar(-46, 1.47, .98)).normalized(); b.append(stand(repaint(plate([(-.05, -.05), (.02, -.17), (.36, 0), (.02, .17), (-.05, .05)], .06, BM, .014), brass), tip, d, UP))          # the blade at the end of its tail
    L, T = legs(); b += L+[claw(p, q) for p, q in T]
    folded = []
    for s in (-1, 1):          # the wings lie folded along its back: a brass joint, three ribs, dark copper between them
        on = lambda a, f, up_=.0: back(a, s*f, up_); r0 = on(98, 42, .02); m = MB(); ribs = [[r0]+[on(98+(a1-98)*t, f0+(f1-f0)*t, .075+.05*math.sin(math.pi*t)) for t in (.2, .4, .6, .8, 1)] for a1, f0, f1 in ((14, 34, 26), (20, 44, 50), (28, 54, 76), (38, 64, 100))]
        for q in ribs: folded.append(repaint(tube(q, [.058, .052, .046, .038, .028, .006], BM, 5), brass))
        for A, B in zip(ribs, ribs[1:]):
            for i in range(5):
                o = on(98-14*i, 50)-on(98-14*i, 50, -.3); c = mul("93402e", (1.15, 1.0, .9, .8, .7)[i]); sag = o.normalized()*.02; m.face((A[i]-sag, A[i+1]-sag, B[i+1]-sag, B[i]-sag), c, o)
        folded.append(m.obj()); b.append(repaint(ball(.125, r0, BM, detail=2), brass))
    base = join([x for x in b if x], "Base"); parent(join(folded, "NotA2"), base)          # Tower.trim takes this part away when A2 spreads the wings
    # ---- what turns: neck, skull, jaw
    hd = empty("Head", NP_); nk, nt = scales([(V(p), r) for p, r in NECK], 9, up=lambda t: V((0, -1, .25+t*1.2)), seed=5, rim=lambda i: i % 2 == 1, glow=lambda i: True); nk.append(ball(.42, (0, 0, .02), SK, detail=2))
    for p, d, u, t in nt[1:]: nk.append(fin(p-u*.02, d, u, .24, .26, .05))
    nk = join(nk, "Neck"); place(nk, NP_); pivot(nk, NP_); parent(nk, hd)
    u, j = skull(); k = 1.14; tilt = (-9, 0, 0); at = NP_+JOINT; sk = join(u, "Skull"); place(sk, at, tilt, k); pivot(sk, at); parent(sk, nk); hinge = at+Euler([math.radians(a) for a in tilt]).to_matrix() @ V((0, .06, -.15))*k; jw = join(j, "Jaw"); place(jw, hinge, (tilt[0]-7, 0, 0), k); pivot(jw, hinge); parent(jw, sk)
    mz = at+Euler([math.radians(a) for a in tilt]).to_matrix() @ V((0, 1.02, -.20))*k; parent(empty("Muzzle", mz), hd); S = .001
    m0 = at+Euler([math.radians(a) for a in tilt]).to_matrix() @ V((0, .42, -.16))*k; w = Euler((math.radians(-20), 0, 0)).to_matrix() @ V((0, 1, 0)); B = [EP.flame(m0, w, .16, 1.25, .02, "glow_fire", 8, 2), EP.flame(m0+w*.05, w, .10, .95, .02, "glow_eye", 7, 3)]          # it ends just before the lips: from there on it is the stream of fire the game draws
    for i in range(5): a = 2*math.pi*i/5; e = V((math.cos(a), 0, math.sin(a))); B.append(EP.flame(m0+e*.05+w*.20, w+e*.16, .09, R.uniform(.65, .9), .10, "glow_ember" if i % 2 else "glow_fire", 5, i+9))
    br = join(B, "Breath"); pivot(br, m0); parent(br, sk)
    # ---- the breath: it goes on as long as blow follows blow, for the clip begins with the jaw already open
    op = -30; fk = {jw: {"rot": [(0, (op, 0, 0)), (.1, (op-4, 0, 0)), (.2333, (op, 0, 0)), (.3667, (op-3, 0, 0)), (.5333, (op, 0, 0)), (.8, (-8, 0, 0)), (.9333, (0, 0, 0))]}, sk: {"rot": [(0, (5, 0, 0)), (.1, (6.5, 0, 0)), (.3, (5, 0, 0)), (.5333, (5, 0, 0)), (.8, (1, 0, 0)), (.9333, (0, 0, 0))]}, br: {"scale": [(0, .85), (.0667, 1.05), (.1667, .92), (.2667, 1.08), (.3667, .94), (.5, 1.0), (.6, .55), (.7, S), (.9333, S)]}}
    n_ = 13; T_ = 3.6; wv = lambda q, a: [(T_*i/(n_-1), (a*(math.sin(2*math.pi*i/(n_-1)+q)-math.sin(q)), 0, 0)) for i in range(n_)]; idle = {sk: {"rot": wv(0, 2.2)}, jw: {"rot": [(t, (-abs(x[0]), 0, 0)) for t, x in wv(0, 3.0)]}, br: {"scale": [(0, S), (T_, S)]}}
    # ---- level 3: brass plates on brow and shoulders, a crown of horns; level 4: fire bowls on both piers, brass on the wall's edge
    L = []
    for i, (p, d, u, t) in enumerate(tops[4:-3]): C_ = p-u*t*1.06; L.append(repaint(loft([oval(C_+d*x, d, u, t*q, t*q*.985, 12, .10, .25) for x, q in ((-.045, 1.125), (-.03, 1.19), (.03, 1.18), (.045, 1.11))], BM, 0), brass)) if i % 3 == 0 else None
    for s in (-1, 1): L.append(repaint(place(ball(.20, color=BM, detail=2, squash=(1, 1, .8)), back(98, s*42, .03)), brass)); L.append(repaint(aim(cone(.075, .30, sides=6, bevel=0), back(98, s*48, .16), (polar(98, 1, 0)-HC)*s*.8+UP), brass))
    parent(join(L, "Lv2"), base); L = []
    for a, s in ((H.A0, -1), (H.A1, 1)): L += fire_bowl(polar(a-s*4, (WI+WO)/2, .92), 1.15, 3+s)
    for a in (0, 60, 120, 180): L += [place(x, polar(a, WO+.10, .66), (0, 0, a-90)) for x in red_cloth(.36, .50, a+1)]
    parent(join(L, "Lv3"), base); clip("idle", T_, idle, loop=True); clip("fire", .9333, fk); G = dict(target=(0, .1, 1.0), dist=15.5, cl="idle")
    H.done("dragon", "crescent", VIEWS(G, dict(turn=2.6, pitch=42, target=(-.2, .9, 1.6), dist=13, res=(520, 440), hide=["Lv2", "Lv3"]), (0, .1, .27, .5, .6, .8))|{"near": dict(cl="idle", turn=.4, pitch=34, target=(0, .3, 1.4), dist=10.5, res=(800, 660), hide=["Lv2", "Lv3"]), "face": dict(cl="idle", turn=2.55, pitch=30, target=(-.2, .8, 1.7), dist=10, res=(800, 660), hide=["Lv2", "Lv3"])})
    rest_of(os.path.join(ASSETS, "towers", "dragon.glb"), ("Skull", "Jaw"), ("Breath",))
# ================================================================ THE BOMB
def soft(o, fn):
    """Round and without edges, painted from point to point: smoke, where flat faces would look like boulders."""
    me = o.data; la = me.color_attributes["Col"].data; me.polygons.foreach_set("use_smooth", [True]*len(me.polygons)); N_ = [v.normal.copy() for v in me.vertices]
    for l in me.loops: v = me.vertices[l.vertex_index]; la[l.index].color = (*col(fn(v.co, N_[l.vertex_index]))[:3], 1)
    return o
def lump(r, seed=1):
    """A bomb that lies ready: twelve plates of dark crust of very different size, set wide apart over burning rock; nothing below, where it lies on the rim. ~140 triangles."""
    R = random.Random(seed); S = []
    while len(S) < 12:          # twelve middles, none too near another, so the plates are of all sizes
        p = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))
        if .2 < p.length < 1 and all((p.normalized()-q).length > .62+.02*R.random() for q in S): S.append(p.normalized())
    mb = MB()
    for i, c in enumerate(S):
        u = c.cross(V((.31, .52, .79))).normalized(); v = c.cross(u); P = [c+u*a+v*b for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for j, o in enumerate(S):
            if j != i and P:
                n = c-o; Q = []
                for a, b in zip(P, P[1:]+P[:1]):
                    x, y = a.dot(n), b.dot(n)
                    if x >= 0: Q.append(a)
                    if x*y < 0: Q.append(a.lerp(b, x/(x-y)))
                P = Q
        if c.z < -.45: continue
        m = sum(P, V())/len(P); k = R.uniform(1.02, 1.14); A = [(m+(p-m)*.86).normalized()*r*.97 for p in P]; B = [(m+(p-m)*.66).normalized()*r*k for p in P]; q = tone("3a2627", .2, .7, R)
        for a in range(len(P)): b = (a+1) % len(P); mb.face((A[a], A[b], B[b], B[a]), ["a5361a", "a5361a", q, q], c)
        t = c*r*(k+.05); [mb.face((B[a], B[(a+1) % len(B)], t), mul(q, (1.35 if c.z > .3 else 1)*R.uniform(.88, 1.14)), c) for a in range(len(B))]
    return [spare(mb.obj()), ball(r*.97, color="gold", detail=1, kind="glow_fire")]
def lava_ball():
    """What the crater throws: a lump of burning rock as big as a man, fire torn back from it. Flies along +Y, as the shot of the bear does."""
    P = [EP.magma(.25, 8), ball(.215, color="gold", detail=2, kind="glow_fire"), EP.flame((0, -.08, 0), (0, -1, .02), .23, .80, .05, "glow_ember", 8, 1), EP.flame((0, -.14, .04), (0, -1, .06), .16, .62, .03, "glow_fire", 7, 2), EP.flame((0, -.18, .06), (0, -1, .05), .09, .42, .02, "glow_eye", 6, 3)]
    for x, z, l, r_, k in ((.17, .06, .42, .07, "glow_fire"), (-.17, .05, .48, .075, "glow_ember"), (.08, -.14, .40, .06, "glow_ember"), (-.07, .18, .42, .065, "glow_fire")): P.append(EP.flame((x, -.09, z), (x*1.1, -1, z*1.1), r_, l, .14, k, 5, int(x*100)+9))
    join(P, "Ball"); shade_scene(ao=.25, ground=False)
    if "--noshots" not in sys.argv: H.snap("lava", 1.3, 30, (0, -.2, 0), 4, (420, 360))
    export("towers", "proj_lava")
# ================================================================ WHAT THE UPGRADES ADD
def bake(o, others, ao=.45, rays=28, reach=.75):
    """The baked shade of kit.shade_all for one part alone; the tower it stands on throws shade on it but is not touched itself."""
    P, F = [], []
    for q in [o]+others: n = len(P); mw = q.matrix_world; P += [mw @ v.co for v in q.data.vertices]; F += [[n+i for i in f.vertices] for f in q.data.polygons]
    t = BVHTree.FromPolygons(P, F); R = random.Random(1); D = []
    while len(D) < rays:
        d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))
        if .1 < d.length < 1: D.append(d.normalized())
    me = o.data; me.set_sharp_from_angle(angle=math.radians(38)); names = [m.name for m in me.materials]; sp = me.attributes.get("spare"); sp = [x.value for x in sp.data] if sp else [0]*len(me.polygons); la = me.color_attributes.get("Col")
    for p in me.polygons:
        if names[p.material_index].startswith("glow") or not la: continue
        for li in p.loop_indices:
            pos = me.vertices[me.loops[li].vertex_index].co.lerp(p.center, .06)+p.normal*.008; hit = w = 0
            for d in D:
                dd = d if d.dot(p.normal) > 0 else -d; q = dd.dot(p.normal); w += q; h = t.ray_cast(pos, dd, reach)
                if h[0] is not None: hit += q*(1-h[3]/reach)
            a = 1-ao*min(1, 1.5*hit/w)*(.3 if sp[p.index] else 1); c = la.data[li].color; la.data[li].color = (c[0]*(a+.05*(1-a)), c[1]*a, c[2]*(a+.10*(1-a)), 1)
    if "spare" in me.attributes: me.attributes.remove(me.attributes["spare"])
def trims(name, shape, make, G):
    """Builds the parts of one tower on the finished tower, shades each for itself, shows each at the step it is chosen at, then all of A and all of B, and exports the parts alone."""
    tower = {l: H.bring(name, lvl=l) for l in (1, 2, 3)}; parts_ = {}
    for l in (1, 3): [setattr(o, "hide_render", True) for o in tower[l]]
    for k, L in make().items(): o = join([x for x in L if x], k); o.name = k; bake(o, [x for x in tower[3] if not any(m.name.startswith("glow") for m in x.data.materials) or len(x.data.materials) > 1]); parts_[k] = o
    known = set(parts_.values()) | {o for l in tower for o in tower[l]}; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in known]          # pieces a maker built and did not use
    print("NOTE triangles", {k: tri(o) for k, o in parts_.items()}, flush=True)
    if "--noshots" not in sys.argv:
        g = H.grass(shape); sets = {k: ([k, "H"+k], int(k[1])) for k in ("A1", "B1", "A2", "B2", "A3", "B3")} | {"none": ([], 1), "all1": (["A1", "A2", "A3", "HA1", "HA2", "HA3"], 3), "all2": (["B1", "B2", "B3", "HB1", "HB2", "HB3"], 3), "mix": (["A1", "B2", "A3", "HA1", "HB2", "HA3"], 3), "mix2": (["B1", "A2", "B3", "HB1", "HA2", "HB3"], 3)}; want = [v for v in OPT.get("views", "").split(",") if v in sets] or list(sets)
        for v in want:
            ks, l = sets[v]
            for q in tower: [setattr(o, "hide_render", q != l) for o in tower[q]]
            for k, o in parts_.items(): o.hide_render = k not in ks
            H.snap("%s_%s" % (name, v), **G)
        bpy.data.objects.remove(g)
    for l in tower: [bpy.data.objects.remove(o) for o in tower[l]]
    for o in parts_.values(): o.hide_render = False
    export("upgrades", name)
def shard(r, h, at, d, sides=5, tip=.5, seed=0, lo="1b1822", hi="4a4454", bulge=1.0):
    """A dark splinter of stone or black glass: every face one shade, the ones that look up or west catch the light."""
    o = crystal(r, h, at, d, sides, tip, seed, "000000", "000000", bulge); L = V((-.55, -.25, .8)).normalized(); R = random.Random(seed); return repaint(o, lambda p, n: mix(lo, hi, max(0, min(1, .5+.62*n.dot(L)+R.uniform(-.14, .14)))))
def slow_lava(c, a, seed=1):
    """Lava that has nearly set and creeps over the rim of a trough: four thick black rolls pushed over one another, ember light in the folds between them. c = the middle of the trough, a = where it runs to."""
    R = random.Random(seed); out = []; rot = Matrix.Rotation(math.radians(a), 3, "Z"); S = ((.34, .33, .17, .13), (.49, .44, .19, .14), (.62, .30, .20, .15), (.735, .155, .17, .13))          # out from the middle, height, half its width, half its length
    for i, (x, z, w, l) in enumerate(S):
        n = 7; h = .12 if i < 3 else .10; mb, g = MB(), MB(); P = lambda k, q, u: V(c)+rot @ V((x+l*q*math.cos(2*math.pi*k/n+.35)*(1.12 if math.cos(2*math.pi*k/n+.35) > 0 else .9), w*q*math.sin(2*math.pi*k/n+.35), z+u)); J = [R.uniform(.92, 1.08) for _ in range(n)]
        for k in range(n):
            j = (k+1) % n; m = P(k+.5, 1, 0)-P(0, 0, 0); m = V((m.x, m.y, 0)); g.face((P(k, 1.13*J[k], -.03), P(j, 1.13*J[j], -.03), P(j, .98*J[j], .035), P(k, .98*J[k], .035)), "gold", m+UP*.5)
            for (q0, u0), (q1, u1), c_ in (((1.0, .028), (.80, h*.80), "2e1c1e"), ((.80, h*.80), (.40, h*1.04), "493034")): mb.face((P(k, q0*J[k], u0), P(j, q0*J[j], u0), P(j, q1*J[j], u1), P(k, q1*J[k], u1)), c_, m*.8+UP*(.4 if q0 == 1 else 2))
        mb.face([P(k, .40*J[k], h*1.04) for k in range(n)], "5a3d3e", UP); out += [spare(mb.obj()), g.obj("glow_ember" if i % 2 else "glow_fire")]
    return out
def rivulet(P, w, R, up=UP):
    """A thread of lava over bare stone through true points: dark banks, ember, a bright middle."""
    P = [V(p) for p in P]; out = []; W = [w*R.uniform(.8, 1.25) for _ in P]
    def side_(i): d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]); return V((d.x, d.y, 0)).normalized().cross(UP) if V((d.x, d.y, 0)).length > .01 else V((1, 0, 0))
    S = [side_(i) for i in range(len(P))]; N_ = [S[i].cross((P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized()) for i in range(len(P))]; N_ = [n if n.z > -.01 else -n for n in N_]
    for k, h, kind in ((.62, .008, "vc"), (.46, .016, "glow_ember"), (.20, .022, "glow_fire")):
        mb = MB(); [mb.face([P[j]+S[j]*W[j]*k*q+N_[j]*h for j, q in ((i, -1), (i, 1), (i+1, 1), (i+1, -1))], "2c1a1b", N_[i]+N_[i+1]) for i in range(len(P)-1)]; out.append(mb.obj(kind))
    return out
def puddle(c, r, R, n=9):
    out = []
    for k, h, kind in ((1.12, .008, "vc"), (.95, .016, "glow_ember"), (.55, .022, "glow_fire")):
        R2 = random.Random(int(c[0]*100+c[1]*37)); mb = MB(); mb.face([V(c)+V((math.cos(2*math.pi*i/n), math.sin(2*math.pi*i/n), 0))*r*k*R2.uniform(.78, 1.15)+UP*h for i in range(n)], "2c1a1b", UP); out.append(mb.obj(kind))
    return out
def magma_up():
    R = random.Random(31); C = [at_((0, 0), 1.732, a) for a in ARMS]
    def make():
        P = {k: [] for k in ("A1", "B1", "A2", "B2", "A3", "B3")}
        for a in WAY:          # tall thorns of basalt out of the ring, split by glowing cracks
            for da, h, r in ((-27, 1.28, .115), (27, 1.45, .125), (-46, .92, .09), (46, 1.0, .09)):
                p = at_((0, 0), .665, a+da, .30); u = V((p.x, p.y, 0)).normalized(); d = (u*.20+UP).normalized(); P["A1"].append(shard(r, h, p, d, 5, .62, int(a+da), "221e26", "5e545f"))
                s = u.cross(UP); f = MB(); q = lambda t, x, o: p+d*h*t+s*x+u*o; W = ((.10, .0, .034), (.34, .02, .030), (.52, -.02, .024), (.80, .005, .0)); [f.face((q(t0, x0-w0, r*1.12*(1-max(0, t0-.35)*1.4)), q(t0, x0+w0, r*1.12*(1-max(0, t0-.35)*1.4)), q(t1, x1+w1, r*1.12*(1-max(0, t1-.35)*1.4)), q(t1, x1-w1, r*1.12*(1-max(0, t1-.35)*1.4))), "gold", u) for (t0, x0, w0), (t1, x1, w1) in zip(W, W[1:])]; P["A1"].append(f.obj("glow_fire"))
        for a, c in zip(ARMS, C):
            for da in (-124, -52, 52, 124):          # the troughs run over and lava spreads on the paving
                u = lambda r, z, j=0: at_(c, r, a+da+j, z); P["B1"] += rivulet([u(.36, .30), u(.42, .472), u(.60, .485), u(.655, .44), u(.665, .19), u(.69, .155, 2), u(.72, .152, 3)], .17, R)+puddle(u(.70, .150, 2), .125, R)
            for s in (-1, 1):
                for r, h, dx, ln, k in ((.115, .95, 0, .18, 1), (.09, .66, .15, .42, 2), (.075, .50, -.15, .30, 3)):          # black glass
                    p = at_(c, .70, a+s*90+dx*70, .10); d = (at_((0, 0), 1, a+s*90+dx*260)*ln+UP).normalized(); P["A2"].append(shard(r*1.2, h, p, d, 5, .45, k+int(a)+s, "0b0910", "655a80", 1.08))
                P["B2"] += slow_lava(c, a+s*90, int(a)+s)
        arc = lambda a, r1, top, end, t: at_((0, 0), .05+(r1-.05)*t, a, .45+(top-.45)*(1-((t-.42)/.42)**2) if t < .42 else top-(top-end)*((t-.42)/.58)**2)          # lava thrown high: a stem, and round it jets that rise, bend over and come down in drops
        P["A3"] += [EP.flame((0, 0, .42), (.02, .02, 1), .17, 2.05, .03, "glow_fire", 8, 4), EP.flame((0, 0, .44), (-.04, .03, 1), .10, 1.45, .05, "glow_eye", 6, 5)]
        for i in range(9):
            a = 40*i+R.uniform(-7, 7); r1, top, end = ((.60, 1.62, .92), (.42, 2.02, 1.30), (.56, 1.34, .72))[i % 3]; k_ = "glow_ember" if i % 3 == 1 else "glow_fire"
            P["A3"].append(tube([arc(a, r1, top, end, t) for t in (0, .14, .30, .46, .64, .82)], [.085, .080, .070, .062, .050, 0], "gold", 5, k_)); P["A3"].append(aim(gem(.055, .17, (0, 0, 0), 5, k_, "gold", .35), arc(a, r1, top, end, .98), UP))
        z = 1.33; P["B3"].append(round_band([(.68, z), (.76, z+.03), (.76, z+.16), (.70, z+.19), (.63, z+.16), (.63, z+.03), (.68, z)], 12, 0)); P["B3"].append(round_band([(.76, z+.06), (.79, z+.07), (.79, z+.12), (.76, z+.13)], 12, 0, brass))          # a crown that rests on the points of the three rune stones, wide enough for the burst
        for i in range(6): P["B3"].append(place(place(repaint(plate([(-.15, 0), (.15, 0), (.055, .20), (0, .40 if i % 2 else .52), (-.055, .20)], .07, IRON if i % 2 else BM, .014), iron if i % 2 else brass), rot=(-14, 0, 0)), at_((0, 0), .695, 60*i+30, z+.15), (0, 0, 60*i-60)))
        for a in WAY: P["B3"].append(place(plate([(-.10, 0), (.10, 0), (.13, .16), (.10, .30), (-.10, .30), (-.13, .16)], .34, IRON, .02), at_((0, 0), .71, a, z-.13), (0, 0, a-90)))          # the iron shoe on each stone
        for i in range(10): P["B3"].append(gem(.045+.014*(i % 3), .19, at_((0, 0), .10+.045*i, 137*i, z-.35+.17*i), 5, "glow_fire" if i % 2 else "glow_ember", "gold"))
        return P
    trims("magma", "propeller", make, dict(target=(0, .1, .6), dist=12.5, res=(560, 480)))
def bellows():
    """A great forge bellows, open like a jaw: two oak boards with brass edges, bright red leather in deep folds between them, a brass nozzle. Lies along +Y, nozzle at y=0, handles at y=1.3; the upper board is raised."""
    D = [(-.06, .12), (.06, .12), (.27, .36), (.37, .66), (.32, .92), (.15, 1.06), (.06, 1.08), (.055, 1.32), (-.055, 1.32), (-.06, 1.08), (-.15, 1.06), (-.32, .92), (-.37, .66), (-.27, .36)]; b = []; op = lambda y: .10+.50*max(0, y-.12)          # how far apart the boards stand
    def board(k, c, up_):
        mb = MB(); n = len(D); q = lambda p, h, f=1.0: V((p[0]*f, .60+(p[1]-.60)*f, (op(p[1])/2)*k+h)); m = V((0, .60, 0))
        for i in range(n): u, v = D[i], D[(i+1) % n]; o = V((u[0]+v[0], u[1]+v[1]-1.2, 0)); mb.face((q(u, -.035), q(v, -.035), q(v, .035), q(u, .035)), BM, o); mb.face((q(u, .035*up_), q(v, .035*up_), q(v, .035*up_, .86), q(u, .035*up_, .86)), BT if up_ > 0 else BL, UP*up_)
        mb.face([q(p, .035*up_, .86) for p in D], c, UP*up_); mb.face([q(p, -.035*up_) for p in D], mul(c, .5), -UP*up_); return mb.obj()
    b += [board(1, "d09354", 1), board(-1, "6b4329", -1)]; E = D[1:7]+D[9:14]+[D[0]]; n = len(E); L = [(-1, .90), (-.6, 1.12), (-.2, .88), (.2, 1.12), (.6, .88), (1, .92)]; P = lambda i, k: V((E[i % n][0]*L[k][1], .60+(E[i % n][1]-.60)*L[k][1], op(E[i % n][1])/2*L[k][0])); mb = MB()
    for i in range(n):
        for k in range(5): m = P(i, k)+P(i+1, k)-V((0, 1.2, 0)); mb.face((P(i, k), P(i+1, k), P(i+1, k+1), P(i, k+1)), "d23a2c" if k % 2 else "8a1d1d", V((m.x, m.y, .5 if k % 2 else -.5)))
    b += [spare(mb.obj()), repaint(tube([(0, .20, 0), (0, .0, 0), (0, -.26, -.02)], [.13, .095, .065], BM, 8), brass)]; b += [place(x, (0, .62, op(.62)/2+.055), (-90, 0, 0)) for x in hammer_sign(1.25, .03)]; return b
def chain(p, q, sag=.12, n=9, r=.045):
    """Iron links from p to q."""
    p, q = V(p), V(q); b = []; pt = lambda t: p.lerp(q, t)-UP*sag*4*t*(1-t)
    for i in range(n): d = (pt((i+1)/n)-pt(i/n)); o = repaint(torus(r, r*.34, seg=5, sides=3, kind="vc"), lambda c, m: mul("5d606d", 1.35 if m.z > .3 else .8)); place(o, rot=(0, 90, 0), scale=(1, 1, 1)); place(o, scale=(1, 1.0, 1)); place(o, rot=(0, 0, 0 if i % 2 else 90)); b.append(aim(place(o, scale=(1, 1, max(1, d.length/(r*1.5)))), pt((i+.5)/n), d))
    return b
def volcano_up():
    R = random.Random(41); rock = mountain(random.Random(9)); sk = Skin([rock]); bpy.data.objects.remove(rock)
    def make():
        P = {k: [] for k in ("A1", "B1", "A2", "B2", "A3", "B3")}
        for i in range(6): c = at_((0, 0), RT+.09, 60*i+30, ZT+.27); P["A1"] += [place(x, c, (0, 0, 60*i)) for x in lump(.225, i+2)]          # bombs lie ready between the teeth of the crown
        for a in (0, 180):          # a bellows on each flank, its nozzle in the rock, its tail on an iron bracket, hung on chains from the crown
            e = V((math.cos(math.radians(a)), 0, 0)); at = sk.at(a, 1.98)[0]+e*.10; d = (e-UP*.42).normalized(); up_ = (UP-d*UP.dot(d)).normalized(); L = bellows()
            for o in L: o.data.transform(Matrix.Translation(at) @ Matrix((d.cross(up_), d, up_)).transposed().to_4x4())
            P["B1"] += L
            for s in (-1, 1): P["B1"] += chain(at_((0, 0), RT+.18, a+s*16, ZT-.06), at+d*.92+V((0, s*.30, 0))+up_*.30, .06, 6, .062)
            P["B1"].append(aim(dblock(.30, .30, .62, c=IRON, ch=.03, seed=3), at+d*.70-up_*.90, up_))
        for i, (r, x, y, z) in enumerate(((.17, .02, .02, .10), (.21, -.10, .05, .32), (.24, .10, .06, .52), (.27, -.08, .11, .78), (.25, .20, .14, .98), (.31, -.12, .18, 1.20), (.28, .22, .23, 1.44), (.24, -.30, .25, 1.52), (.30, .02, .30, 1.72), (.20, .34, .33, 1.90), (.17, -.14, .39, 2.04))):          # ash that rolls out of the crater in a slim column and leans a little; the crater stays in sight from every side
            P["A2"].append(spare(soft(ball(r*1.12, (x, y, ZT+z), color="gold", detail=2, rough=.16, seed=i, squash=(1.05, 1.05, .92)), lambda p, n, z=z: mix(mix("2b2629", "7d7270", max(0, min(1, .38+.60*n.z-.28*n.x))), "e8601f", max(0, .95-(p.z-ZT)*1.1)*max(0, .75-.5*n.z)))))
        for a in (38, 142, 218, 322):          # four mouths that blow straight up
            c = at_((0, 0), 1.16, a, 1.86); P["B2"] += [place(lathe([(.17, 0), (.15, .30), (.19, .46)], color=lambda p, n: mul(BAS, 1.1), sides=8, bevel=0), c), place(round_band([(.18, .40), (.25, .46), (.27, .54), (.23, .60), (.16, .57), (.13, .48)], 10, 0, brass), c), place(lathe([(.16, .50), (0, .52)], color="gold", sides=8, bevel=0, kind="glow_ember"), c), *fire(c+UP*.46, 1.35, a)[:3]]
        for a in (90, 270):          # broad falls over the front, on both sides of the gate
            for s in (-1, 1): P["A3"] += [x for x in vein(sk, [(a+s*13, ZT-.24), (a+s*17, 2.45), (a+s*24, 2.0), (a+s*32, 1.4), (a+s*37, .75), (a+s*40, .16)], (.30, .52), s+5, lift=.05)]
            f = V((0, 1 if a == 90 else -1, 0)); g = V((0, 1.50, 0)).length; c = f*(g+.30)+UP*.86; o = [repaint_by(EP.cut_crystal(.36, .46, .42, 6, 3+a, "glow_eye_red", "6d0f1c", "e2343c"), lambda p, n, c0: mix("52060f", "e5141f", max(0, min(1, .40+.5*n.z+.35*n.x))))]; P["B3"] += [place(x, c, (0, 0, a+15)) for x in o]
            for k in range(4): e = at_((0, 0), 1, 90*k+45); P["B3"].append(repaint(tube([c+e*.16-UP*.47, c+e*.34-UP*.40, c+e*.40-UP*.14, c+e*.33+UP*.06], [.07, .06, .045, 0], BM, 6), brass))          # a brass claw holds it
            P["B3"].append(place(round_band([(.24, -.53), (.26, -.50), (.24, -.42), (.10, -.40)], 8, 0, brass), c))
        return P
    trims("volcano", "flower", make, dict(target=(0, 0, 1.6), dist=17, res=(560, 520)))
def dragon_up():
    R = random.Random(51); L, tops = scales([(polar(a, r, z), t) for a, r, z, t in LINE], 19, seed=2); [bpy.data.objects.remove(o) for o in L]; L, nt = scales([(NP_+V(p), r) for p, r in NECK], 9, up=lambda t: V((0, -1, .25+t*1.2)), seed=5); [bpy.data.objects.remove(o) for o in L]; L, T = legs(); [bpy.data.objects.remove(o) for o in L]
    k = 1.14; at = NP_+JOINT; M_ = Euler((math.radians(-9), 0, 0)).to_matrix(); W = lambda x, y, z: at+(M_ @ V((x, y, z)))*k
    def make():
        P = {k_: [] for k_ in ("HA1", "HB1", "A2", "B2", "A3", "HA3", "B3")}
        # white heat: a blazing tongue in the throat, white-hot gills down both sides of the neck
        P["HA1"] += [EP.flame(W(0, .10, -.13), M_ @ V((0, 1, -.10)), .13, .95, .02, "glow_eye", 7, 3), EP.flame(W(0, .20, -.13), M_ @ V((0, 1, -.10)), .075, .66, .02, "glow_window", 6, 4)]
        for i, (p, d, u, t) in enumerate(nt[1:]):
            for s in (-1, 1):
                x = u.cross(d)*s; c = p-u*t*1.06; m, m2 = MB(), MB(); q = lambda f, l, h: c+(u*math.cos(math.radians(f))+x*math.sin(math.radians(f)))*(t*h)+d*l
                for f0, f1 in ((38, 62), (62, 88), (88, 112)): w0, w1 = (.025 if f0 == 38 else .075), (.025 if f1 == 112 else .075); n = q((f0+f1)/2, 0, 1)-c; m.face((q(f0, -w0, 1.17), q(f1, -w1, 1.17), q(f1, w1, 1.17), q(f0, w0, 1.17)), "gold", n); m2.face((q(f0, -w0*.62, 1.19), q(f1, -w1*.62, 1.19), q(f1, w1*.62, 1.19), q(f0, w0*.62, 1.19)), "gold", n)
                P["HA1"] += [m.obj("glow_ember"), m2.obj("glow_eye")]          # (light, not white paint: that turned blue in the shade)
        # long neck: a broad brass collar and a fan of blades behind the skull
        p, d, u, t = nt[5]; c = p-u*t*1.06; P["HB1"].append(repaint(loft([oval(c+d*x, d, u, t*q, t*q, 14, .06, .2) for x, q in ((-.13, 1.18), (-.10, 1.36), (.0, 1.42), (.10, 1.36), (.13, 1.18))], BM, 0), brass)); P["HB1"] += [aim(gem(.055, .10, (0, 0, .02), 6, "glow_ember", "gold"), c+(u*math.cos(f)+u.cross(d)*math.sin(f))*t*1.42, u*math.cos(f)+u.cross(d)*math.sin(f)) for f in (math.radians(g) for g in (-90, -45, 45, 90))]
        for i in range(7):
            f = math.radians(-72+24*i); h = .62-.10*abs(i-3); w = V((math.sin(f), 0, math.cos(f))); o = repaint_by(plate([(-.075, 0), (.075, 0), (.10, h*.55), (0, h), (-.10, h*.55)], .045, BM, .012), lambda q, n, c0, h=h: mix("7c3a22", BT if n.y > 0 or n.z > .2 else BM, min(1, .2+q.z/h))); P["HB1"].append(turn(o, W(0, -.13, .06)+(M_ @ w)*.24*k, M_ @ (w*1.0+V((0, -.55, 0))), M_ @ V((0, 1, .5))))
        # wings: up from the brass joints, swept back over the tail
        for s in (-1, 1):
            r0 = back(72, s*38, .05); o_ = V((0, s, 0)); bk = V((1, -.12, 0)); el = r0+o_*.16+UP*.72+bk*.12; wr = el+o_*.12+UP*.62+bk*.36; tips = [wr+o_*.08+UP*.62+bk*.50, wr+o_*.12+UP*.05+bk*.84, wr+o_*.04-UP*.55+bk*.90, el+bk*.84-UP*.42+o_*.02]; root = r0+bk*.62-UP*.10
            P["A2"] += [repaint(tube([r0, r0.lerp(el, .5)+bk*.03, el, wr], [.085, .075, .075, .055], BM, 7), brass), claw(wr, UP+o_*.4-bk*.3, .22, .045)]; m = MB()
            bow = lambda a, b, h: [a, a.lerp(b, .35)+UP*h, a.lerp(b, .7)+UP*h*.8, b]; ribs = [bow(wr, tips[0], .06), bow(wr, tips[1], .10), bow(wr, tips[2], .10), bow(el, tips[3], .08), bow(r0, root, .05)]; P["A2"] += [repaint(tube(q, [.045, .038, .028, .006], BM, 5), brass) for q in ribs[:4]]
            for q0, q1 in zip(ribs, ribs[1:]):
                for i in range(3):
                    A, B, C, D = q0[i], q0[i+1], q1[i+1], q1[i]; mid = (B+C)/2+(A+D-B-C)*(.16 if i == 2 else 0)-o_*.03; c0 = mul("b0563a", (.80, 1.0, 1.18)[i]); n = o_+UP*.4
                    for f in ((A, mid, D), (A, B, mid), (D, mid, C)): m.face(f, c0, n); m.face([v-n.normalized()*.012 for v in f], mul(c0, .74), -n)
            P["A2"].append(spare(m.obj()))
        # molten claws: every talon glows, embers round the wrists, the stone they grip has begun to run
        for q, d in T: d = V(d).normalized(); P["B2"].append(tube([q-d*.03, q+d*.08+UP*.045, q+d*.18+UP*.012, q+d*.27-UP*.095], [.056, .062, .044, 0], "gold", 6, "glow_ember")); P["B2"].append(tube([q+d*.10+UP*.075, q+d*.19+UP*.045, q+d*.285-UP*.10], [.030, .034, 0], "gold", 5, "glow_eye"))
        for s in (-1, 1):
            for a, q in ((157, WM+s*.24),): e = at_((0, 0), 1, a)*s; r_ = WO+.075 if s > 0 else WI-.075; P["B2"] += rivulet([polar(a, q, WT+.012), polar(a, r_-s*.02, WT+.012), polar(a, r_+s*.012, WT-.03), polar(a+1, r_+s*.012, WT-.24), polar(a+1, r_+s*.012, WT-.38)], .12, R)
        # wildfire: tongues of fire along the comb
        for K, S, rng_ in (("A3", tops, range(1, 18)), ("HA3", nt, range(1, 9))):
            for i in rng_:
                p, d, u, t = S[i]; P[K].append(EP.flame(p-u*.03, u-d*.75, .055+.17*t, .24+.90*t, .16, ("glow_fire", "glow_ember", "glow_eye")[i % 3], 5, i+3))
                for s in (-1, 1)[i % 2::2]: P[K].append(EP.flame(p-u*t*.10+u.cross(d)*s*t*.36, u-d*.9+u.cross(d)*s*.35, .04+.10*t, .16+.45*t, .16, "glow_ember" if i % 3 else "glow_fire", 4, i*2+s))
        # the hoard: gold heaped on the free arm of the wall, before its claws
        prof = MB(); a0, a1 = 172, 222; nu, nv = 16, 7; hh = lambda u, v: WT-.01+.56*max(0, math.sin(math.pi*u))**.7*max(0, 1-(2*v-1)**2)**.8*(1+.30*noise.noise(V((u*7, v*4, 2)))); G = lambda i, j: polar(a0+(a1-a0)*i/nu, WI-.03+(WO-WI+.06)*j/nv, hh(i/nu, j/nv))
        for i in range(nu):
            for j in range(nv): A, B, C, D = G(i, j), G(i+1, j), G(i+1, j+1), G(i, j+1); [prof.face(f, mul(tone("d9a040", .14, .6, R), R.uniform(.92, 1.2)), UP) for f in ((A, B, C), (A, C, D))]
        P["B3"].append(spare(prof.obj()))
        for i in range(34): u_, v_ = R.uniform(.08, .92), R.uniform(.12, .88); c = polar(a0+(a1-a0)*u_, WI+(WO-WI)*v_, hh(u_, v_)+.012); P["B3"].append(aim(spare(repaint(lathe([(.062, 0), (.062, .022)], sides=7, bevel=0), lambda p_, n: "ffd873" if n.z > .4 else BM)), c, V((R.uniform(-.5, .5), R.uniform(-.5, .5), 1))))
        c = polar(196, WM, WT+.52); P["B3"] += [aim(repaint(lathe([(.09, 0), (.03, .05), (.03, .13), (.11, .20), (.13, .32), (.11, .32), (.07, .20)], sides=8, bevel=0), brass), polar(186, WM-.10, WT+.36), V((.35, -.2, 1))), aim(gem(.085, .20, (0, 0, .05), 6, "glow_eye_red", "gold"), c, V((-.2, .3, 1))), aim(gem(.07, .16, (0, 0, .04), 6, "glow_lich", "gold"), polar(207, WM+.12, WT+.40), V((.3, .1, 1))), aim(place(round_band([(.13, 0), (.15, .02), (.15, .08), (.12, .10), (.11, .02)], 10, 0, brass)), polar(203, WM-.12, WT+.46), V((-.3, -.3, 1)))]
        return P
    trims("dragon", "crescent", make, dict(target=(0, .2, 1.5), dist=15.5, res=(560, 560)))
ALL = dict(magma=magma, volcano=volcano, dragon=dragon, lava=lava_ball, magma_up=magma_up, volcano_up=volcano_up, dragon_up=dragon_up)
if __name__ == "__main__":
    for n in next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(ALL)): RND.seed(7); reset(); ALL[n]()
