"""The three legends of the Humans, tier IV: the Crown Bastion, the Cathedral of Dawn, the King's Colossus.  python art/build.py humans3.py --only=bastion [--noshots] [--views=game,t2,fire]
Each is made at true size for its ground (art/shapes.py: centres), origin in the middle of it, north = +Y. Parts: Foot (paving), Base (stands still), Head (the game turns it), Muzzle, Lv2, Lv3 (art/HUMANS.md).
Pictures are drawn by the processor alone (Cycles), so they also work while the owner plays. --views names: game (turn 0), t1 .. t5 (turned), front, side, near, top, lv1, lv2, fire (four moments); --only=beside puts the finished models beside the castle."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from statues_parts import *          # brings craft.py and kit.py too
import kit, craft, shapes, castle_parts as CP, engines_parts as EP
from castle_parts import WHITE, M, PAVE, ROOF, GT, GM, GL, LEAD, banner, band, cull, dormer, fit, flag, gable_wall, gate, gild, glint, great_window, held, lit, paving, rib, tall_window, teeth, tooth
craft.stone_color, craft.joint = CP.stone_color, CP.joint; stone_color, joint = CP.stone_color, CP.joint          # the castle's own stone
OAK, OAKD, IVORY, STEEL = "9a6a3c", "5a3a22", "f3ead6", "c3cddb"; BLUE = "2c62d8"
at_ = lambda c, r, a, z=0.0: V((c[0]+r*math.cos(math.radians(a)), c[1]+r*math.sin(math.radians(a)), z)); tri = lambda o: sum(len(p.vertices)-2 for p in o.data.polygons)
OPT = {a[2:].split("=")[0]: (a.split("=")+[""])[1] for a in sys.argv if a.startswith("--")}
# ================================================================ pictures by the processor, finishing
def snap(name, turn=0, pitch=52, target=(0, 0, 1.2), dist=17, res=(760, 620), cl=None, t=0.0, samples=10, night=False, transparent=False, folder=None):
    """A picture from the game's camera: turn = the tower's turn in steps of 60 degrees; the sun stands still while the tower turns."""
    s = bpy.context.scene; pose(cl, t); s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.cycles.diffuse_bounces = 2; s.render.threads_mode = "FIXED"; s.render.threads = 4
    s.render.resolution_x, s.render.resolution_y = res; s.render.film_transparent = transparent; s.view_settings.view_transform = "Standard"; made = []; yaw = math.radians(60*turn)
    w = s.world or bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.10, .14, .30, 1) if night else (.55, .70, .95, 1); b.inputs[1].default_value = .5 if night else .85
    for e, rot, c in ((1.0 if night else 3.0, (44, 0, -38), (1, .93, .80)), (.5, (62, 0, 150), (.7, .8, 1))):
        l = bpy.data.lights.new("l", "SUN"); l.energy = e; l.color = c; l.angle = .03; o = bpy.data.objects.new("_l", l); o.rotation_euler = (math.radians(rot[0]), 0, math.radians(rot[2])+yaw); s.collection.objects.link(o); made.append(o)
    c = bpy.data.cameras.new("c"); c.lens = 60; o = bpy.data.objects.new("_c", c); p = math.radians(pitch); q = V(target)
    o.location = q+V((math.sin(yaw)*math.cos(p), -math.cos(yaw)*math.cos(p), math.sin(p)))*dist; o.rotation_euler = (q-o.location).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(o); made.append(o); s.camera = o
    path = os.path.join(folder or SHOTS, name+".png"); os.makedirs(os.path.dirname(path), exist_ok=True); s.render.filepath = path; bpy.ops.render.render(write_still=True)
    for m in made: bpy.data.objects.remove(m)
    pose(None); return path
def grass(shape, extra=()):
    """Green ground under a shape and round it, with its hexagons marked by gaps, for pictures only."""
    mb = MB(); C = shapes.centres(shape)
    for x in range(-5, 6):
        for y in range(-7, 8):
            c = V((C[0][0]+1.5*x, C[0][1]+3**.5*(y+.5*(x % 2)), 0)); own = any((c-V((*p, 0))).length < .1 for p in C)
            if c.length < 6: mb.face([c+V((*[.985*k for k in (math.cos(math.radians(60*j)), math.sin(math.radians(60*j)))], -.004)) for j in range(6)], "8dbb4e" if own else "6fa03f", UP)
    mb.face([(-9, -9, -.03), (9, -9, -.03), (9, 9, -.03), (-9, 9, -.03)], "4a6b33", UP); return mb.obj(name="_ground")
def foot(shape, hide=None):
    from footing import pave
    return pave(shape, hide=hide)
def done(name, shape, views, lvs=("Lv2", "Lv3"), reach=.75, ao=.48, big=.004):
    """Gold paint, hidden faces away, baked shade, pictures, export."""
    t0 = time.time()
    for o in [o for o in bpy.context.scene.objects if o.type == "MESH"]:
        ms = {m.name for m in o.data.materials}
        if "metal" in ms and "vc" in ms: gild(o); glint(o)
        if o.name in ("Base",)+tuple(lvs) and "--nocull" not in sys.argv: cull(strip_down(o, -.85), 40, big)
    if "count" in OPT: print("NOTE", name, sorted(((tri(o), o.name) for o in bpy.context.scene.objects if o.type == "MESH"), reverse=True)[:16])
    m = MB(); [m.face([V((c[0]+math.cos(math.radians(60*j)), c[1]+math.sin(math.radians(60*j)), -.001)) for j in range(6)], "grass", UP) for c in shapes.centres(shape)]; m = m.obj(name="ground"); shade_scene(reach=reach, ao=ao, ground=False); bpy.data.objects.remove(m); print("NOTE hidden faces and shade %.0f s" % (time.time()-t0), flush=True)
    top = {o.name: max((o.matrix_world @ v.co).z for v in o.data.vertices) for o in bpy.context.scene.objects if o.type == "MESH" and len(o.data.vertices)}; print("NOTE tops %s" % {k: round(v, 2) for k, v in top.items()}, flush=True)
    if "--noshots" not in sys.argv:
        g = grass(shape); want = OPT.get("views", "").split(",") if OPT.get("views") else list(views)[:1]
        for v in want if want != ["all"] else list(views):
            if v not in views: continue
            k = dict(views[v]); hide(k.pop("hide", [])); snap("%s_%s" % (name, v), **k); hide(["Lv2", "Lv3"], False)
        bpy.data.objects.remove(g); print("NOTE pictures after %.0f s" % (time.time()-t0), flush=True)
    pose(None); export("towers", name)
def settle(path, names):
    """The exporter writes the first moment of the fire clip as a part's rest. Where that moment is already ablaze, its size at rest is put back to 1, or a new tower would stand there shining before its first shot."""
    import json, struct
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20+n]); rest = b[20+n:]
    for x in j["nodes"]:
        if x["name"] in names: x.pop("scale", None)
    t = json.dumps(j, separators=(",", ":")).encode(); t += b" "*(-len(t) % 4); open(path, "wb").write(b"glTF"+struct.pack("<III", 2, 20+len(t)+len(rest), len(t))+b"JSON"+t+rest)
def place_at(L, c):
    for o in L: place(o, tuple(c))
    return L
# ================================================================ BASTION
HC = V((0, -.3464, 0)); RI, RO, BR, BC = 1.14, 1.83, .61, 1.665; A0, A1 = -57, 237; MOUNTS = (30, 150, -30, 210); DECK = 1.27; ZB = .42
def rout(a):
    """How far the outside of the curved wall lies from the middle of the hollow at an angle: a circle with a round bulge at each crossbow."""
    r = RO
    for m in MOUNTS:
        d = math.radians((a-m+180) % 360-180); s = BC*math.sin(d)
        if math.cos(d) > 0 and abs(s) < BR: r = max(r, BC*math.cos(d)+math.sqrt(BR*BR-s*s))
    return r
class Curve:
    """The outside line of the wall by length: at(t, out) for t 0..1 from the right end over the front to the left end."""
    def __init__(s, n=300):
        s.a = [A0+(A1-A0)*i/n for i in range(n+1)]; P = [at_(HC, rout(a), a) for a in s.a]; s.l = [0]
        for p, q in zip(P, P[1:]): s.l.append(s.l[-1]+(q-p).length)
        s.L = s.l[-1]; s.P = P
    def at(s, t, out=0.0, z=0.0):
        a = float(np.interp(t*s.L, s.l, s.a)); p = at_(HC, rout(a), a); return p+s.n(t)*out+UP*z
    def n(s, t):
        a = float(np.interp(t*s.L, s.l, s.a)); d = at_(HC, rout(a+.8), a+.8)-at_(HC, rout(a-.8), a-.8); return d.normalized().cross(UP)
def blaze(c, k=1.0, seed=1):
    """A fire that reads as fire from above: a bright tall tongue in the middle, four lower ones licking outward round it. ~110 triangles."""
    R = random.Random(seed); out = [EP.flame(c, (0, -.12, 1), .085*k, .50*k, .16, "glow_eye", 5, seed)]; a0 = R.uniform(0, 1.5)
    for i in range(4): a = a0+math.pi*i/2+R.uniform(-.3, .3); d = V((math.cos(a), math.sin(a), 0)); out.append(EP.flame(c+d*.062*k, d*.42+UP, .070*k, R.uniform(.26, .40)*k, .20, "glow_fire" if i % 2 else "glow_ember", 5, seed+i))
    return out
def standard(p, yaw, h=.98, w=.40, l=.50):
    """A royal standard: a gold pole with a crossbar, blue cloth hanging from it with a gold hem and a star on both sides. It hangs, so it never blows over the next tower."""
    q = p+UP*h; X = [-1, -.78, -.40, 0, .40, .78, 1]; Y = [.0, .022, -.018, .014, -.018, .022, 0]; Z = [0, .16, .82, 1]; P = lambda i, j: V((X[i]*w/2, Y[i]*(.4+.6*Z[j])+.03, h-.04-Z[j]*(l+.12*(1-abs(X[i]))))); mb = MB()
    for i in range(6):
        for j in range(3):
            c = GM if i in (0, 5) or j != 1 else mul("2c62d8", 1.12 if Y[i+1] > Y[i] else .86)
            for sg in (1, -1): mb.face([P(i, j)+V((0, sg*.004, 0)), P(i+1, j)+V((0, sg*.004, 0)), P(i+1, j+1)+V((0, sg*.004, 0)), P(i, j+1)+V((0, sg*.004, 0))], c, (0, sg, 0))
    o = [mb.obj(), place(tube([(0, 0, 0), (0, 0, h+.02)], [.026, .020], "gold", 5, "metal")), tube([(-w*.56, .02, h-.03), (w*.56, .02, h-.03)], [.020, .020], "gold", 5, "metal"), place(star(.12, .042, .03, 4, GM, GL, "vc", R2=.085), (0, .035, h-.33)), place(star(.13, .045, .035, 4, GM, GL, "vc", R2=.09), (0, 0, h+.12))]
    return [place(x, p, (0, 0, yaw)) for x in o]
def crossbow(seed=1):
    """A great crossbow looking along +Y on its turning post, foot at the origin, bolt on. Returns (what turns, string, bolt)."""
    R = random.Random(seed); z = ZB; b = [lathe([(.34, 0), (.34, .05), (.27, .075)], color="6d4a2c", sides=12, bevel=0), lathe([(.31, .06), (.31, .135), (.28, .14), (0, .141)], color="gold", sides=12, bevel=0, kind="metal")]
    b += [beam((s*.13, 0, .10), (s*.095, 0, z+.04), .10, .20, OAKD, (0, 1, 0), 0, False, seed+s) for s in (-1, 1)]          # two cheeks carry the stock
    b += [beam((0, -.74, z), (0, .60, z), .15, .13, OAK, cuts=1, rings=False, seed=seed), place(cbox((.055, 1.24, .035), color=IVORY, ch=.008), (0, -.06, z+.062)), place(cbox((.235, .13, .19), color="gold", ch=.03, kind="metal"), (0, .57, z-.10))]
    for y in (-.62, -.22, .22): b.append(strap((0, y, z), (0, 1, 0), .15, .13, .05, "gold", nails=False))
    b.append(place(star(.105, .036, .03, R2=.075), (0, .64, z-.005)))
    # limbs: horn and yew, swept back, wound with blue, tipped with gold
    K = [V((0, .50, z+.03)), V((.20, .545, z+.035)), V((.42, .50, z+.045)), V((.60, .37, z+.05)), V((.705, .20, z+.05)), V((.77, .17, z+.05)), V((.79, .235, z+.05))]; rad = [.082, .082, .070, .054, .040, .032, .012]
    for s in (-1, 1):
        P = [V((s*p.x, p.y, p.z)) for p in K]; b += [tube(P[:5], rad[:5], lambda p, n: mul(IVORY, 1.05 if n.z > .3 else .92 if n.z > -.3 else .7), 6), tube(P[4:], [.047, .040, .012], "gold", 5, "metal"), tube([P[1].lerp(P[2], .25), P[1].lerp(P[2], .95)], [.088, .084], lambda p, n: mul(BLUE, 1.15 if n.z > .3 else .8), 6)]
    for s in (-1, 1): b += [place(torus(.115, .020, (0, 0, 0), "gold", (0, 90, 0), 8, 3), (s*.125, -.60, z-.01)), beam((s*.125, -.60, z-.12), (s*.125, -.60, z+.10), .025, .025, "gold_dark", (0, 1, 0), 0, False)]
    yt, yn = .20, -.40; mb = MB(); w = .013          # the string: drawn in a V, flat when it is loose
    for s in (-1, 1):
        a, c = V((s*.705, 0, z+.052)), V((0, yn-yt, z+.085)); u = (c-a).cross(UP).normalized()*w
        for p, o in ((u, UP), (UP*w, u), (UP*w, -u)): mb.face((a-p, a+p, c+p, c-p), "fdf6e2", o)
    st = mb.obj(name="String"); st.location = (0, yt, 0)
    q = V((0, yn, z+.10)); f = MB(); B = [tube([q, q+V((0, 1.02, 0))], [.026, .026], "d8b27a", 6)]; tip = q+V((0, 1.27, 0)); bk = q+V((0, .98, 0))          # the bolt: ash wood, a broad steel head, two blue vanes
    for s in (-1, 1):
        wg = q+V((s*.095, 1.03, 0))
        for u in (1, -1): r = q+V((0, 1.05, u*.036)); f.face((bk, wg, r), mul(STEEL, .85), (s, -1, u)); f.face((wg, tip, r), mul(STEEL, 1.15 if u > 0 else .8), (s, .3, u))
        V_ = [q+V((s*x, y, .012)) for x, y in ((.02, .24), (.085, .17), (.095, .0), (.02, .05))]; f.face(V_, [BLUE, mix(BLUE, "sky", .5), mix(BLUE, "sky", .4), BLUE], UP); f.face([v-UP*.006 for v in V_], mul(BLUE, .6), -UP)
    return join(b, "Bow"), st, join(B+[f.obj()], "Bolt")
def great_crown(r, z, R=None, n=8, h=.56):
    """A king's crown of gold as large as a tower top: a broad band with blue stones, leaf points with pearls, a cushion of blue cloth inside."""
    mb = MB(); N = n*6; pr = [(r+.02, z), (r+.055, z+.03), (r+.045, z+.075), (r+.030, z+.085), (r+.045, z+.225), (r+.075, z+.24), (r+.075, z+.285), (r+.03, z+.30)]; P = lambda i, q: V((q[0]*math.cos(2*math.pi*i/N), q[0]*math.sin(2*math.pi*i/N), q[1]))
    for i in range(N):
        for k, (a, b) in enumerate(zip(pr, pr[1:])): m = P(i+.5, (1, 0)); d = V((m.x*(b[1]-a[1]), m.y*(b[1]-a[1]), a[0]-b[0])); mb.face((P(i, a), P(i+1, a), P(i+1, b), P(i, b)), GT if d.normalized().z > .35 else GL if d.z < -.001 else GM, d)
    zt = z+.27; f = [0, .10, .30, 1.0, .30, .10]          # the leaves: tall and short in turn, on both sides of the plate
    for i in range(N):
        def up(j): k = j % 6; big = 1 if (j//6) % 2 == 0 else .66; return zt+h*{0: .02, 1: .16, 2: .30, 3: 1.0, 4: .30, 5: .16}[k]*big
        rr = lambda q: r+.045+.10*max(0, (q-zt)/h); a, b = (rr(up(i)), up(i)), (rr(up(i+1)), up(i+1)); m = P(i+.5, (1, 0))
        mb.face((P(i, (r+.045, zt)), P(i+1, (r+.045, zt)), P(i+1, b), P(i, a)), [GM, GM, GT, GT], m); mb.face((P(i, (r+.0, zt)), P(i+1, (r+.0, zt)), P(i+1, (b[0]-.045, b[1])), P(i, (a[0]-.045, a[1]))), [GL, GL, GM, GM], -m); mb.face((P(i, a), P(i+1, b), P(i+1, (b[0]-.045, b[1])), P(i, (a[0]-.045, a[1]))), "ffdc78", UP)
    out = [spare(mb.obj())]
    for i in range(n): b = i % 2 == 0; t = zt+h*(1 if b else .66); out.append(spare(ball(.062 if b else .046, (*[(r+.022+.10*(t-zt)/h)*k for k in (math.cos(2*math.pi*(i+.5)/n), math.sin(2*math.pi*(i+.5)/n))], t+.03), lambda p, n_: mul("fff4d8", 1 if n_.z > -.2 else .8), detail=1)))
    for i in range(n): out.append(at_ang(place(lathe([(.062, 0), (.052, .028), (.0, .042)], color="gold", sides=6, bevel=0, kind="glow_magic" if i % 2 == 0 else "glow_frost"), rot=(-90, 0, 0)), r+.034, 360*(i+.5)/n, z+.155))
    m = MB(); Q = lambda i, k: (lambda a: V((math.cos(a)*r*k[0]*(1-.05*(1-abs(math.cos(n*a/2)))*(k[2])), math.sin(a)*r*k[0]*(1-.05*(1-abs(math.cos(n*a/2)))*(k[2])), k[1]-.05*k[2]*(1-abs(math.sin(n*a/2+math.pi/2))))))(2*math.pi*i/(n*4)); S = [(1.0, z+.26, 0), (.90, z+.43, 1), (.66, z+.53, 1), (.34, z+.52, 1), (.12, z+.47, 0)]
    for a, b in zip(S, S[1:]):
        for i in range(n*4): c = [mul("2458cc", 1.0-.28*(1-abs(math.cos(n*math.pi*j/(n*4))))*k[2]) for j, k in ((i, a), (i+1, a), (i+1, b), (i, b))]; m.face((Q(i, a), Q(i+1, a), Q(i+1, b), Q(i, b)), c, UP+Q(i+.5, a)*.3)
    m.face([Q(i, S[-1]) for i in range(0, n*4, 2)], "1b45a6", UP); return out+[spare(m.obj()), place(lathe([(.12, 0), (.10, .05), (0, .09)], color="gold", sides=8, bevel=0, kind="metal"), (0, 0, z+.46))]
def bastion():
    """A strong wall bent round a free hollow, its walk open to the sky, four great crossbows on its bulges; its front tower wears a king's crown."""
    R = random.Random(21); C = Curve(); W = dict(c=WHITE, low="cfc6b4"); b = []; ft = HC+V((0, 1.755, 0)); dr = .66          # the front tower
    inside = lambda p, r=dr: (V((p.x, p.y, 0))-ft).length < r
    fl = lambda z: .075*max(0, 1-(z-.08)/.42)**2; mb = MB(); n = round(C.L/.325); courses(mb, lambda t, z: C.at(t, fl(z), z), .08, 1.17, 4, n, False, R, lo=True, depth=.034, bevel=.018, skip=lambda p: inside(p, .60), **W)
    N = 84; core = MB()
    for i in range(N):
        t0, t1 = i/N, (i+1)/N; nn = C.n((t0+t1)/2)
        for z0, z1 in ((.05, .30), (.30, 1.2)): core.face([C.at(t, fl(z)-.012, z) for t, z in ((t0, z0), (t1, z0), (t1, z1), (t0, z1))], joint(WHITE), nn)
    # the wall head: brackets, one course that stands out, a parapet with teeth
    b.append(teeth([(C.at((i+.5)/40, .0, 1.18), C.n((i+.5)/40)) for i in range(40) if not inside(C.at((i+.5)/40), .72)], .075, .13, .085, R=R)); m2 = round(C.L/.36)
    courses(mb, lambda t, z: C.at(t, .055, z), 1.17, 1.40, 1, m2, False, R, lo=True, depth=.026, bevel=.016, skip=lambda p: inside(p, .62), c=WHITE)
    for i in range(N):
        t0, t1 = i/N, (i+1)/N; nn = C.n((t0+t1)/2); cc = stone_color("ece4d4", R); P = lambda t, o, z: C.at(t, o, z)
        if inside(P(t0, 0, 0), .60) and inside(P(t1, 0, 0), .60): continue
        core.face((P(t0, .045, 1.17), P(t1, .045, 1.17), P(t1, .045, 1.395), P(t0, .045, 1.395)), joint(WHITE), nn); core.face((P(t0, .075, 1.40), P(t1, .075, 1.40), P(t1, -.075, 1.40), P(t0, -.075, 1.40)), [mix(cc, "snow", .3)]*4, UP); core.face((P(t0, -.075, 1.40), P(t1, -.075, 1.40), P(t1, -.075, DECK), P(t0, -.075, DECK)), mul(cc, .82), -nn); core.face((P(t0, .055, 1.17), P(t1, .055, 1.17), P(t1, -.01, 1.17), P(t0, -.01, 1.17)), mul(cc, .55), -UP)
    a_ = math.degrees(math.acos((RO*RO+BC*BC-BR*BR)/(2*RO*BC))); cuts = sorted([A0, A1]+[m+s_*a_ for m in MOUNTS for s_ in (-1, 1)]); TS = []          # the teeth stand evenly on each bulge and on each stretch of wall between them
    for a0, a1 in zip(cuts, cuts[1:]):
        l0, l1 = (float(np.interp(a, C.a, C.l)) for a in (a0, a1)); q = max(1, round((l1-l0)/.34)) if l1-l0 > .16 else 0; TS += [(l0+(l1-l0)*(i+.5)/q)/C.L for i in range(q)]
    TS = [t for t in TS if not inside(C.at(t), .76)]
    for t in TS:
        p, nn = C.at(t, .0, 1.395), C.n(t); b.append(place(tooth(.215, .13, .165, R), p, (0, 0, math.degrees(math.atan2(nn.y, nn.x))-90)))
    # the inner face, towards the hollow: a gate under the crowned tower, high lit windows, a low kerb along the walk
    I = lambda t, z: at_(HC, RI-fl(z)*.4, A1+(A0-A1)*t, z); openings = [(a, .13) for a in (28, 152, -20, 200)]; hole = lambda p: abs(p.x) < .42 and p.y > 0 or any((V((p.x, p.y, 0))-at_(HC, RI, a)).length < w and .30 < p.z < .98 for a, w in openings)
    courses(mb, I, .08, DECK-.06, 4, 22, False, R, lo=True, depth=.030, bevel=.016, skip=hole, **W)
    for i in range(40): t0, t1 = i/40, (i+1)/40; o = HC-I((t0+t1)/2, 0); core.face([I(t, z)+(V((I(t, 0).x, I(t, 0).y, 0))-HC).normalized()*.012 for t, z in ((t0, .05), (t1, .05), (t1, DECK), (t0, DECK))], joint(WHITE), o)
    for a, _ in openings: b.append(place(great_window(.25, .52, a), at_(HC, RI-.035, a, .42), (0, 0, a+90)))
    J = [i/20 for i in range(21)]; K = lambda t, r, z: at_(HC, r, A0+(A1-A0)*t, z); kerb = MB()
    for s, t in zip(J, J[1:]):
        if abs((s+t)/2-.5) < .06: continue
        cc = stone_color(WHITE, R); g = .004; s, t = s+g, t-g; r0, r1, z = RI-.045, RI+.10, DECK+.085; kerb.face((K(s, r0, z), K(t, r0, z), K(t, r1, z), K(s, r1, z)), mix(cc, "snow", .35), UP); kerb.face((K(s, r0, DECK-.06), K(t, r0, DECK-.06), K(t, r0, z), K(s, r0, z)), [mul(cc, .8)]*2+[cc]*2, HC-K((s+t)/2, 1, 0)); kerb.face((K(s, r1, DECK), K(t, r1, DECK), K(t, r1, z), K(s, r1, z)), mul(cc, .8), K((s+t)/2, 1, 0)-HC); kerb.face((K(s, r0, DECK-.06), K(t, r0, DECK-.06), K(t, RI+.02, DECK-.06), K(s, RI+.02, DECK-.06)), mul(cc, .5), -UP)
    # the walk: two rows of broad slabs that follow the curve
    Q = []; G = MB(); J = [A0+(A1-A0)*(i+R.uniform(-.12, .12)*(0 < i < 27))/27 for i in range(28)]
    for j, (u0, u1) in enumerate(((0, .52), (.52, 1))):
        L = J if j else [J[0]]+[(p+q)/2 for p, q in zip(J, J[1:])]+[J[-1]]
        for p, q in zip(L, L[1:]):
            r = lambda a, u: RI+.09+(rout(a)-.07-RI-.09)*u; quad = [at_(HC, r(p, u1), p, DECK-.018), at_(HC, r(q, u1), q, DECK-.018), at_(HC, r(q, u0), q, DECK-.018), at_(HC, r(p, u0), p, DECK-.018)][::-1]
            if not inside(sum(quad, V())/4, .56): Q.append(quad[::-1])
    for j in range(60): p, q = A0+(A1-A0)*j/60, A0+(A1-A0)*(j+1)/60; G.face([at_(HC, rout(p)-.05, p, DECK-.021), at_(HC, rout(q)-.05, q, DECK-.021), at_(HC, RI, q, DECK-.021), at_(HC, RI, p, DECK-.021)], joint(PAVE), UP)
    b += [paving(Q, .022, "e6dbc4", R), G.obj()]
    # both ends: a flat face with a lit door, and a tall pier with a gold tip
    for a, s in ((A0, 1), (A1, -1)):
        p, q = at_(HC, RI, a), at_(HC, RO+.03, a); u, v = (p, q) if s > 0 else (q, p); nn = (v-u).normalized().cross(UP); b.append(flat_wall(u[:2], v[:2], .08, DECK-.02, 4, 2, 3+s, lo=True, depth=.03, bevel=.016, **W)); b.append(place(door(.22, .47, seed=3, fan=True, step=False), at_(HC, (RI+RO)/2, a, .10)+nn*.025, (0, 0, math.degrees(math.atan2(nn.y, nn.x))-90)))
        b.append(place(hewn(RO-RI+.12, .16, .12, c=WHITE, ch=.018, rough=.03, seed=5+s), at_(HC, (RI+RO)/2, a, DECK-.03)+nn*-.03, (0, 0, a)))
        for r in (RI+.05, RO-.02): c = at_(HC, r, a, DECK+.08)-nn*.04; b += [place(hewn(.17, .17, .26, c=WHITE, ch=.018, rough=.03, seed=round(r*10)+s), c, (0, 0, a)), place(hewn(.21, .21, .05, c="gold", ch=.014, rough=.02, seed=s, kind="metal"), c+UP*.25, (0, 0, a)), place(cone(.125, .17, sides=4, bevel=0, spin=.5, color=BLUE), c+UP*.295, (0, 0, a))]
    b += [mb.obj(), core.obj(), kerb.obj()]
    # ---- the front tower with the crown, the gate of the hollow at its foot, the banner of the realm at its front
    T = [round_wall(.70, .645, .08, 1.62, 6, 11, 7, .03, lo=True, depth=.034, bevel=.018, **W), teeth([(at_((0, 0), .64, 20*i+10, 1.70), at_((0, 0), 1, 20*i+10)) for i in range(18)], .085, .14, .10, R=R), ring_stones(.64, 1.685, .085, 16, .125, seed=5, chip=.4), lathe([(.69, 1.70), (.69, 1.762), (.0, 1.763)], color=joint(WHITE), sides=20, bevel=0)]+great_crown(.68, 1.765, R)
    for a in (40, 140): q, nn = Skin([T[0]]).at(a, 1.36); T.append(fit(T[0], lit(.13, .27), q-UP*.13+nn*.006, nn, .13, .27))
    T += [at_ang(banner(.50, .74, seed=4), .69, 90, 1.60), place(gate(R), (0, -.70, .085), (0, 0, 180))]
    sh = lambda k: [(-.115*k, .10*k), (-.115*k, -.02*k), (-.075*k, -.10*k), (0, -.155*k), (.075*k, -.10*k), (.115*k, -.02*k), (.115*k, .10*k), (0, .125*k)]; c = V((0, -.70, 1.27))
    T += [spare(cprism(sh(1.7), .10, c, lambda p, n: col(GT if n.z > .3 else GL if n.z < -.3 else GM), ch=.014)), spare(cprism(sh(1.3), .13, c, "2f66d8", ch=.008)), spare(place(star(.135, .048, .02, color=GM, color2="ffdc78", kind="vc", R2=.105), c+V((0, -.07, -.015))))]
    place_at(T, ft); b += T
    for a in (0, 60, 120, 180): b.append(place(banner(.34, .56, .08, seed=a), at_(HC, RO+.062, a, 1.10), (0, 0, a-90)))
    for a in MOUNTS: c = at_(HC, BC-.02, a); b.append(place(lathe([(.50, DECK-.02), (.50, DECK+.045), (.47, DECK+.06), (.38, DECK+.06)], color=lambda p, n: mix(WHITE, "snow", .3) if n.z > .3 else mul(WHITE, .86), sides=20, bevel=0), c)); b.append(place(band(.475, DECK+.035, .03, 20, .012, seed=1), c))
    sk = Skin([mb_ for mb_ in b if mb_.name.startswith(("mb", "round_wall"))]); th = lambda a, z: sk.at(a, z, (HC.x, HC.y))
    for a, z, w in ((14, .33, .3), (75, .30, .26), (168, .34, .3), (222, .32, .24)): b.append(moss(sk, th(a, z), w, .09, a, 4))
    for a, z in ((8, 1.0), (52, .95), (131, 1.0), (195, .9), (-40, .95)): b.append(crack(sk, th(a, z), (.1, 0, -1), .34, .016, a))
    base = join([o for o in b if o], "Base"); foot("crescent", lambda x, y: RI+.05 < math.hypot(x, y-HC.y) < RO-.05)
    # ---- the crossbows: one Head each
    fire, idle, T_ = {}, {}, .82
    for i, a in enumerate(MOUNTS):
        nm = "" if i == 0 else str(i+1); at = at_(HC, BC-.02, a, DECK+.06); h = empty("Head"+nm, at); bw, st, bo = crossbow(3+i)
        for o, q in ((bw, "Bow"), (st, "String"), (bo, "Bolt")): o.name = q+nm; o.location += at; parent(o, h if o is bw else bw)
        parent(empty("Muzzle"+nm, at+V((0, .92, ZB+.10))), h); w = .12; dt = .0
        fire[bw] = {"loc": [(0, (0,0,0)), (w, (0,-.015,0)), (w+.05, (0,-.15,.02)), (w+.13, (0,-.10,0)), (w+.36, (0,.015,0)), (w+.48, (0,0,0)), (T_, (0,0,0))], "rot": [(0, (0,0,0)), (w, (0,0,0)), (w+.05, (5,0,0)), (w+.18, (-1.5,0,0)), (w+.36, (0,0,0)), (T_, (0,0,0))]}
        fire[st] = {"scale": [(0, 1), (w-.03, (1,1.04,1)), (w+.02, (1,-.06,1)), (w+.07, (1,.16,1)), (w+.12, (1,.06,1)), (w+.28, (1,.06,1)), (T_-.12, (1,1,1)), (T_, 1)]}
        fire[bo] = {"loc": [(0, (0,0,0)), (w-.03, (0,-.02,0)), (w+.02, (0,.55,0)), (w+.06, (0,0,0)), (T_, (0,0,0))], "scale": [(0, 1), (w+.0, 1), (w+.035, .001), (T_-.20, .001), (T_-.08, 1), (T_, 1)]}
    # ---- level 2: the crown closes over the tower with four golden arches and an orb; long flags at both ends. level 3: golden caps on the teeth of the bulges, a burning star over the orb, spikes of gold below the parapet
    L = []; z = 2.04
    for k in range(4): a = 90*k+22.5; L.append(rib([ft+at_((0, 0), r, a, zz) for r, zz in ((.73, z+.02), (.76, z+.28), (.67, z+.52), (.47, z+.70), (.24, z+.77), (.05, z+.76))], .075, R)); L.append(rib([ft+at_((0, 0), r, a+180, zz) for r, zz in ((.73, z+.02), (.76, z+.28), (.67, z+.52), (.47, z+.70), (.24, z+.77), (.05, z+.76))], .075, R)) if 0 else None
    L += [place(ball(.135, color=lambda p, n: mul(BLUE, 1.25 if n.z > .3 else .9), detail=2), ft+UP*(z+.88)), place(torus(.137, .022, seg=16, sides=4), ft+UP*(z+.88))]
    for s in (-1, 1): L += standard(at_(HC, (RI+RO)/2, (A0+4) if s > 0 else (A1-4), DECK), 180+s*14)
    lv = join([o for o in L if o], "Lv2"); parent(lv, base)
    L = []
    for t in TS:
        p, nn = C.at(t, .0, 1.395), C.n(t); an = math.degrees(math.atan2(nn.y, nn.x))
        L.append(place(cap_stone(.25, .18, .075), p+UP*.215-nn*.09, (0, 0, an-90))); L.append(place(cone(.055, .16, sides=4, color="gold", bevel=0, spin=.5, kind="metal"), p+UP*.24, (0, 0, an-90)))
    for a in (0, 60, 120, 180): c = at_(HC, RO-.10, a, DECK); L += [place(lathe([(.10, 0), (.06, .06), (.055, .30), (.17, .40), (.20, .50), (.17, .50), (.10, .43)], color="gold", sides=8, bevel=0, kind="metal"), c), *blaze(c+UP*.46, 1.05, a+3)]
    l3 = join(L, "Lv3"); parent(l3, base); s = [spare(place(star(.36, .12, .055, color=GM, color2=GT, kind="vc", R2=.28), rot=(0, 0, r))) for r in (0, 90)]+[place(star(.28, .088, .092, color="gold", kind="glow_window", R2=.21), rot=(0, 0, r)) for r in (0, 90)]
    st = join(s, "Star"); q = ft+UP*(z+1.36); place(st, q); pivot(st, q); parent(st, l3); idle[st] = {"rot": [(1.6*i/16, (0, 0, 90*i/16)) for i in range(17)], "loc": [(1.6*i/8, (0, 0, .025*math.sin(2*math.pi*i/8))) for i in range(9)]}
    clip("idle", 1.6, idle, loop=True); clip("fire", T_, fire)
    G = dict(target=(0, .1, .9), dist=14.5)
    done("bastion", "crescent", {"game": dict(G), "lv1": dict(G, hide=["Lv2", "Lv3"]), "lv2": dict(G, hide=["Lv3"]), "t1": dict(G, turn=1), "t2": dict(G, turn=2, hide=["Lv2", "Lv3"]), "t3": dict(G, turn=3), "t5": dict(G, turn=5, hide=["Lv3"]), "near": dict(turn=.4, pitch=36, target=(0, .4, 1.1), dist=9, res=(800, 610), hide=["Lv2", "Lv3"]), "nearout": dict(turn=2.6, pitch=36, target=(0, .4, 1.1), dist=9.5, res=(800, 610), hide=["Lv3"]),
        **{"f%d" % i: dict(turn=4.4, pitch=45, target=(.3, .3, 1.3), dist=8, res=(520, 420), cl="fire", t=t, hide=["Lv2", "Lv3"]) for i, t in enumerate((0, .133, .2, .5))}})
# ================================================================ CATHEDRAL
ZE, RH = 1.05, .76          # where the roofs begin, how high they rise
def rose(r=.22, seed=1, n=8):
    """A round window of light: petals in gold tracery inside a ring of cut stones. Faces +Y, its middle at the origin. ~330 triangles."""
    R = rng(seed); g, mt, m = MB(), MB(), MB(); c = lambda q, a: (q*math.cos(a), q*math.sin(a)); N = n*2; W = 2*math.pi/n; g.face([V((*c(r, 2*math.pi*i/N), 0)).xzy+V((0, .010, 0)) for i in range(N)], "gold", (0, 1, 0))
    CP.bars(mt, [c(r-.008, 2*math.pi*i/N) for i in range(N+1)], .028, .018, GM); CP.bars(mt, [c(r*.36, W*i) for i in range(n+1)], .020, .019, GM)
    for i in range(n):
        a = W*i; CP.bars(mt, [c(r*.36, a), c(r*.72, a)], .013, .0175, LEAD); CP.bars(mt, [c(r*.70, a), c(r*.90, a+W*.24), c(r*.97, a+W*.5), c(r*.90, a+W*.76), c(r*.70, a+W)], .013, .0178, GM)
    k = 12
    for i in range(k): a, b = 2*math.pi*(i+.04)/k, 2*math.pi*(i+.96)/k; stone(m, lambda x, z, q: V((-x, q, z)), [(-x, z) for x, z in (c(r+.002, a), c(r+.062, a), c(r+.066, (a+b)/2), c(r+.062, b), c(r+.002, b))][::-1], .05, mix(stone_color(WHITE, R), "snow", .15), .010, R, True, .05, -.02)
    return join([g.obj("glow_window"), spare(mt.obj()), m.obj()], "rose")
def tent(R, z, h, sides, rows, w, curve=1.35, top=0.0, seed=1, bh=.05, rw=.036):
    """A roof of single tiles with a gold band and plain gold ridges: like the castle's, but a third of its triangles."""
    rad = lambda t: top+(R-top)*max(0, 1-t)**curve; out = [tiled_roof(R, z, h, sides, rows, w, curve, top=top, seed=seed, colors=ROOF, ridges=False, band=False), band(R*.962, z-bh-.004, bh, sides, .034, seed=seed)]; mb = MB()
    for i in range(sides):
        a = 2*math.pi*i/sides; T = (-.03, .22, .55, .98) if curve > 1.05 else (-.03, .98); P = [V((math.cos(a)*(rad(max(0, t))+.018+(.02 if t < 0 else 0)), math.sin(a)*(rad(max(0, t))+.018+(.02 if t < 0 else 0)), z+h*max(0, t)+.012)) for t in T]; s = V((-math.sin(a), math.cos(a), 0)); o = V((math.cos(a), math.sin(a), 0))
        for j, (p, q) in enumerate(zip(P, P[1:])):
            wa, wb = rw*(1-.45*j/len(P)), rw*(1-.45*(j+1)/len(P)); u = UP*.55+o*.4; mb.face((p-s*wa-u*.02, q-s*wb-u*.02, q+u*wb, p+u*wa), GT, u-s); mb.face((p+s*wa-u*.02, q+s*wb-u*.02, q+u*wb, p+u*wa), GM, u+s)
        p = P[0]; u = UP*.55+o*.4; mb.face((p-s*rw-u*.02, p+u*rw, p+s*rw-u*.02), GL, o)
    return join(out+[spare(mb.obj())], "tent")
def limb_of(l0, l1, hw, wins, seed, end=True, door_=None, n=None):
    """One arm of the church, built along +X from l0 to l1: two walls with high windows, a steep blue roof with a gold ridge, at its end a gable with a rose window."""
    W = dict(c=WHITE, low="cfc6b4", lo=True, depth=.03, bevel=.016); L = l1-l0; n = n or round(L/.42); b = [flat_wall((l0, -hw), (l1, -hw), .08, ZE, 4, n, seed, **W), flat_wall((l1, hw), (l0, hw), .08, ZE, 4, n, seed+1, **W)]
    b.append(place(gable_roof(2*hw+.04, L, ZE-.01, RH, 4, .265, .05, seed+2, ROOF, gable=None, fin=False), ((l0+l1)/2, 0, 0)))
    for x, w, h, z in wins:
        for s in (-1, 1): b.append(place(tall_window(w, h, 1), (x, s*(hw+.034), z), (0, 0, 0 if s > 0 else 180)))
    if end:
        E = [flat_wall((l1, -hw), (l1, hw), .08, ZE-.12, 3, 3, seed+3, **W), place(gable_wall(2*hw, ZE-.12, ZE, ZE+RH, 4, random.Random(seed)), (l1, 0, 0), (0, 0, -90)), place(rose(.225, seed), (l1+.028, 0, ZE+.20), (0, 0, -90))]
        if door_: E.append(place(door(*door_, seed=seed, fan=True, step=False), (l1+.03, 0, .12), (0, 0, -90)))
        for s in (-1, 1): E += [place(hewn(.15, .15, ZE+.10, c=WHITE, ch=.02, rough=.02, seed=seed+s), (l1-.03, s*(hw+.01), .06)), place(hewn(.19, .19, .045, c="gold", ch=.012, rough=.02, seed=seed+s, kind="metal"), (l1-.03, s*(hw+.01), ZE+.15)), place(cone(.115, .34, sides=4, bevel=0, spin=.5, color=lambda p, n: mul(WHITE, 1.0 if n.x+n.y > 0 else .86)), (l1-.03, s*(hw+.01), ZE+.19))]
        E.append(held(place(finial(0, .8), (l1+.05, 0, ZE+RH+.09)))); b += E
    return b
def sun_wheel(r=.62):
    """The sun of the cathedral, facing +Y round its own middle: a gold rim with twelve flames, a rose of lit glass, a cut crystal in the heart."""
    out = [torus(r, .050, color="gold", rot=(90, 0, 0), seg=24, sides=6), torus(r*.47, .032, color="gold", rot=(90, 0, 0), seg=16, sides=5)]; mb, gl = MB(), MB(); d = lambda a, q, y=0.0: V((q*math.cos(a), y, q*math.sin(a)))
    for i in range(12):
        a = math.pi*i/6+math.pi/2; t = r+(.27 if i % 2 == 0 else .16); w = .115 if i % 2 == 0 else .085; A, B, T, K = d(a-w/r, r+.035), d(a+w/r, r+.035), d(a+(.0 if i % 2 == 0 else .0), t), r+.07
        for y in (1, -1): q = d(a, K, .042*y); mb.face((A, T, q), GT, (0, y, 0)); mb.face((B, T, q), GL, (0, y, 0)); mb.face((A, B, q), GM, (0, y, 0))
        s = d(a+math.pi/2, .018)
        for y in (1, -1):
            mb.face((d(a, r*.5, .030*y)-s, d(a, r*.5, .030*y)+s, d(a, r*.96, .030*y)+s, d(a, r*.96, .030*y)-s), GT if y > 0 else GM, (0, y, 0)); e, f = a+.07, a+math.pi/6-.07; gl.face((d(e+.05, r*.53, .012*y), d(f-.05, r*.53, .012*y), d(f, r*.80, .012*y), d((e+f)/2, r*.92, .012*y), d(e, r*.80, .012*y)), "gold", (0, y, 0))
    out += [spare(mb.obj()), gl.obj("glow_window")]
    for k in range(6): a = math.pi*k/3; out.append(tube([d(a, r*.46), d(a, r*.30, .05), d(a, r*.20, .10)], [.020, .024, .008], "gold", 4, "metal"))
    cr, ht = MB(), MB()          # the crystal: clear facets, light standing in its middle
    for i in range(8):
        a, b = math.pi*i/4, math.pi*(i+1)/4
        for y in (1, -1): f, g_ = d(a, .185), d(b, .185); p, q = d(a, .105, .10*y), d(b, .105, .10*y); c = ("dff3ff", "8fd0ff", "fffbe6", "a9dcff")[(i+(y > 0)) % 4]; cr.face((f, g_, q, p), [mul(c, .82), mul(c, .82), c, c], d((a+b)/2, 1, y)); ht.face((p, q, d(0, 0, .15*y)), "gold", (0, y, 0))
    out += [spare(cr.obj()), ht.obj("glow_eye"), place(torus(.182, .016, color="gold", seg=12, sides=4), rot=(90, 0, 0))]; return out
def cathedral():
    """A small bright church on its own ground plan: a long nave, two arms, a choir with a ring of chapels to the front. Above the crossing a golden sun turns, gathers the light and throws it."""
    R = random.Random(9); W = dict(c=WHITE, low="cfc6b4", lo=True, depth=.03, bevel=.016); b = []; hw = .415
    turn_ = lambda L, a: [place(o, rot=(0, 0, a)) for o in L]
    b += turn_(limb_of(.40, 3.02, hw, ((1.72, .16, .56, .34), (2.20, .13, .52, .36), (.98, .11, .18, .82)), 3, True, (.27, .56), 6), -90)          # the nave, its door and rose to the south
    b += turn_(limb_of(.40, 2.60, hw, ((1.72, .16, .56, .34), (.98, .11, .18, .82)), 13, False, n=5), 90)          # the choir
    for a, sd in ((0, 23), (180, 33)): b += turn_(limb_of(.40, 2.13, .40, ((1.02, .15, .56, .34), (1.55, .15, .56, .34)), sd, True, (.21, .47)), a)
    # side aisles where the ground is wide: low walls under lean-to roofs
    for sx in (-1, 1):
        for sy in (-1, 1):
            y0, y1 = .42, 1.33; X = hw+.24; F = lambda p: V((sx*p[0], sy*p[1], p[2])); P = [(X, y0), (X, y1), (hw, y1)]; m = MB()
            for p, q in zip(P, P[1:]): u, v = V((sx*p[0], sy*p[1], 0)), V((sx*q[0], sy*q[1], 0)); u, v = (u, v) if sx*sy > 0 else (v, u); b.append(flat_wall(u[:2], v[:2], .08, .56, 2, 3 if p[0] == q[0] else 1, 7+sx+2*sy, **W))
            A, B, C_, D = F((X+.055, y0-.02, .545)), F((X+.055, y1+.05, .545)), F((hw, y1+.05, .83)), F((hw, y0-.02, .83)); A, B, C_, D = (A, B, C_, D) if sx*sy > 0 else (B, A, D, C_)
            CP.slope(m, A, B, C_, D, 2, 4, R); o = spare(m.obj()); m = MB(); m.face([p-UP*.012 for p in (A, B, C_, D)], "173067", UP); tr = [F((X, y1, .55)), F((hw, y1, .55)), F((hw, y1, .82))]; m.face(tr, WHITE, (0, sy, 0)); b += [o, m.obj()]
            for y in (.68, 1.05): b.append(place(lit(.10, .22, .018, False), F((X+.032, y, .20)), (0, 0, -90*sx)))
            b.append(place(rib([F((X+.05, y1+.055, .55)), F((hw+.10, y1+.055, .77)), F((hw, y1+.055, .85))], .024, R)))
    # the west front: two slim towers with blue spires beside the door
    for s in (-1, 1):
        c = (s*.505, -2.80); b += [rect_wall(.35, .35, .08, 1.86, 5, .19, 41+s, at=c, **W), place(hewn(.43, .43, .06, c="gold", ch=.014, rough=.015, seed=3, kind="metal"), (*c, 1.13)), place(hewn(.45, .45, .07, c="gold", ch=.016, rough=.015, seed=4, kind="metal"), (*c, 1.85))]
        for a in (0, 90, 180, 270):
            if not (a == (180 if s > 0 else 0)): b.append(place(tall_window(.12, .42, 1), at_(c, .206, a, 1.32), (0, 0, a-90)))
        b.append(place(cloth(.21, .52, seed=6+s, point=.06, fold=.014), (c[0], c[1]-.20, 1.10), (0, 0, 180))); q = tent(.335, 1.92, .86, 4, 5, .19, 1.25, seed=5+s, bh=.045); place(q, rot=(0, 0, 45)); b += [place(q, (*c, 0)), held(place(finial(2.80, 1.0), (*c, 0)))]
    # the choir head: a high eight-sided apse in a ring of low chapels
    c = (0, 2.60, 0); A = [lathe([(.46, .60), (.452, ZE)], color=lambda p, n: mul(WHITE, .93+.05*(n.x > 0)), sides=8, bevel=0), tent(.525, ZE-.01, RH+.03, 8, 4, .22, 1.12, seed=52, bh=.04), poly_wall(.715, .70, .08, .54, 2, 2, 8, seed=53, **W), tent(.79, .54, .30, 8, 2, .26, 1.0, top=.44, seed=54, bh=.045, rw=.032)]
    for k in range(8):
        a = 45*k+22.5
        if math.sin(math.radians(a+22.5)) > -.8: A += [at_ang(tall_window(.15, .27, 1), .707*math.cos(math.pi/8)+.030, a, .20), at_ang(lit(.12, .19, .018, False), .452*math.cos(math.pi/8)+.030, a, .84)]
    b += [place(o, c, (0, 0, 22.5)) for o in A]; b.append(held(place(finial(ZE+RH+.05, .9), c)))
    # ---- the crossing: an eight-sided lantern full of light, a skirt of blue tiles, a gold foot for the sun
    A = [poly_wall(.63, .60, ZE+.10, 1.66, 2, 1, 8, seed=61, **W), ring_stones(.60, 1.64, .07, 16, .065, seed=6, sides=8), lathe([(.555, 1.71), (.548, 2.22)], color=WHITE, sides=8, bevel=0), tent(.72, 2.24, .37, 8, 3, .22, 1.12, top=.30, seed=63, bh=.055, rw=.042)]
    for k in range(8): A += [at_ang(tall_window(.21, .40, 1), .55*math.cos(math.pi/8)+.032, 45*k+22.5, 1.745), at_ang(hewn(.07, .07, .50, c=WHITE, ch=.012, rough=.02, seed=k), .56, 45*k, 1.71)]
    b += [place(o, rot=(0, 0, 22.5)) for o in A]; b.append(lathe([(.33, 2.55), (.37, 2.60), (.37, 2.66), (.27, 2.70), (.20, 2.74), (.0, 2.74)], color="gold", sides=16, bevel=0, kind="metal"))
    sk = Skin([o for o in b if o.name.startswith(("flat_wall", "ring_wall"))])
    for p, n, w in (((-.45, -1.95, .16), (-1, 0, 0), .3), ((1.3, -.43, .15), (0, -1, 0), .34), ((-1.7, -.43, .15), (0, -1, 0), .3), ((.45, 1.75, .16), (1, 0, 0), .3)): b.append(moss(sk, (V(p), V(n)), w, .07, abs(p[0]), 4))
    for p, n in (((.45, -1.45, .95), (1, 0, 0)), ((-.45, -2.42, .9), (-1, 0, 0)), ((1.27, -.43, .95), (0, -1, 0)), ((-1.28, -.43, .9), (0, -1, 0))): b.append(crack(sk, (V(p), V(n)), (.1, .1, -1), .3, .013, p[1]))
    base = join([o for o in b if o], "Base"); foot("cross", lambda x, y: abs(x) < hw and abs(y) < 3 or abs(y) < .38 and abs(x) < 2.1)
    # ---- the sun: Head turns to the enemy, the wheel turns in its cradle, the flare lies folded in the crystal until it shines
    zh, zc = 2.72, 3.60; head = empty("Head", (0, 0, zh)); C = []
    for y in (.105, -.105): C.append(tube([(.76*math.cos(a), y, zc-zh+.76*math.sin(a)) for a in (math.radians(-172+164*i/12) for i in range(13))], [.012, .028, .040, .050, .056, .062, .066, .062, .056, .050, .040, .028, .012], "gold", 5, "metal"))
    C += [lathe([(.20, .0), (.22, .04), (.15, .08), (.10, .13), (.13, .17), (.05, .19)], color="gold", sides=10, bevel=0, kind="metal")]+[ball(.038, (s*.755, y, zc-zh-.11), "gold", detail=1, kind="metal") for s in (-1, 1) for y in (.105, -.105)]
    yk = join(C, "Cradle"); yk.location = (0, 0, zh); parent(yk, head); tl = empty("Lean", (0, 0, zc), head); wh = join(sun_wheel(), "Wheel"); wh.location = (0, 0, zc); parent(wh, tl); parent(empty("Muzzle", (0, .34, zc)), tl)
    f = [place(star(1.16, .15, .10, 6, "gold", kind="glow_eye", R2=.98), rot=(0, 30, 0)), star(.86, .14, .14, 6, "gold", kind="glow_window")]; fl = place(join(f, "Flare"), scale=.002); fl.location = (0, 0, zc); parent(fl, tl)
    # ---- level 2: flying arches with white pinnacles, gold crests on every ridge. level 3: a great halo of rays with crystals round the sun
    L = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for y in (.50, 1.24):
                p = V((sx*(hw+.30), sy*y, .08)); L += [place(hewn(.13, .15, .74, c=WHITE, ch=.018, rough=.03, seed=y), p), place(hewn(.17, .19, .045, c="gold", ch=.012, rough=.02, seed=2, kind="metal"), p+UP*.735), place(cone(.105, .40, sides=4, bevel=0, spin=.5, color=lambda p, n: mul(WHITE, 1.0 if n.x+n.y > 0 else .86)), p+UP*.775), held(place(ball(.028, color="gold", detail=1, kind="metal"), p+UP*1.19))]
                L.append(tube([(sx*(hw+.27), sy*y, .72), (sx*(hw+.17), sy*y, .90), (sx*(hw+.02), sy*y, .99)], [.045, .042, .045], lambda p, n: mul(WHITE, 1.02 if n.z > .3 else .82), 4))
    for a, l0, l1, k in ((-90, .72, 2.9, 7), (90, .72, 2.5, 6), (0, .72, 2.0, 4), (180, .72, 2.0, 4)):
        for i in range(k): x = l0+(l1-l0)*(i+.5)/k; q = cprism([(-.085, 0), (.085, 0), (.045, .045), (0, .16), (-.045, .045)], .028, color="gold", kind="metal"); L.append(place(q, (*(math.cos(math.radians(a))*x, math.sin(math.radians(a))*x), ZE+RH+.075), (0, 0, a)))
    for k in range(8): L.append(at_ang(crest(.46, .045, .11, 3), .735*math.cos(math.pi/8), 45*k, 2.20))
    lv = join(L, "Lv2"); parent(lv, base); L = []; mb = MB(); rr = 1.02
    for y in (.16, -.16): L.append(torus(rr, .028, (0, 0, 0), "gold", (90, 0, 0), 28, 4)) if y > 0 else None
    for i in range(16):
        a = 2*math.pi*(i+.5)/16; big = i % 2 == 0; d = lambda a, q, y=0: V((q*math.cos(a), y, q*math.sin(a))); t = rr+(.34 if big else .20); w = .075
        for y in (1, -1): q = d(a, rr+.05, .035*y); mb.face((d(a-w, rr+.02), d(a, t), q), GT, (0, y, 0)); mb.face((d(a+w, rr+.02), d(a, t), q), GL, (0, y, 0)); mb.face((d(a-w, rr+.02), d(a+w, rr+.02), q), GM, (0, y, 0))
        if i % 4 == 1: L.append(place(lathe([(0, -.075), (.055, 0), (0, .11)], color="ice", sides=5, bevel=0, kind="glow_frost"), d(a, rr+.27), (0, 90-math.degrees(a), 0)))
    L.append(spare(mb.obj())); l3 = join(L, "Lv3"); l3.location = (0, -.10, zc); parent(l3, tl)
    T = 6.0; clip("idle", T, {wh: {"rot": [(T*k/12, (0, 60*k/12, 0)) for k in range(13)]}}, loop=True)
    H = .34; clip("fire", .9, {wh: {"scale": [(0, 1.10), (H, 1.10), (.55, 1.04), (.9, 1)]}, fl: {"scale": [(0, 500), (H, 500), (.5, 320), (.8, 1), (.9, 1)]}})          # already bright in its first picture and even until .34 s: asked again every .25 s it stands still
    tl.rotation_euler.x = math.radians(-12)
    G = dict(target=(0, 0, 1.5), dist=18)
    done("cathedral", "cross", {"game": dict(G), "lv1": dict(G, hide=["Lv2", "Lv3"]), "lv2": dict(G, hide=["Lv3"]), "t1": dict(G, turn=1, hide=["Lv3"]), "t2": dict(G, turn=2, hide=["Lv2", "Lv3"]), "t3": dict(G, turn=3), "t5": dict(G, turn=5), "near": dict(turn=.5, pitch=36, target=(0, -.6, 1.5), dist=11, res=(760, 660), hide=["Lv2", "Lv3"]), "nearfront": dict(turn=2.5, pitch=34, target=(0, .4, 1.6), dist=11.5, res=(760, 660), hide=["Lv3"]),
        **{"f%d" % i: dict(turn=2.7, pitch=44, target=(0, 0, 2.6), dist=8.5, res=(440, 400), cl="fire", t=t, hide=["Lv3"]) for i, t in enumerate((0, .3, .54, .74))}}, lvs=("Lv2",))
    settle(os.path.join(ASSETS, "towers", "cathedral.glb"), ("Flare", "Wheel"))
# ================================================================ COLOSSUS
KY, Z0, HIP = .25, .66, V((0, .25, 2.25)); ROCK, HAIR = "ece2d2", "ddd2c0"          # where the king stands, the top of his base, his hip; his stone, his hair
def gown(R):
    """The king's long robe of carved stone from the belt to the base: deep folds, a gold hem. It never moves."""
    N = 44; S = [(Z0-.01, .80, .66, 1.0), (Z0+.05, .805, .665, 1.0), (Z0+.19, .79, .645, 1.0), (1.05, .72, .58, .85), (1.45, .62, .50, .62), (1.85, .54, .43, .38), (2.15, .50, .40, .15), (2.36, .47, .37, 0)]; mb = MB(); f = lambda a: math.cos(a*11+.6)*.62+math.cos(a*6+2)*.38
    P = lambda i, k: (lambda a, s: V((s[1]*math.cos(a)*(1+.085*s[3]*f(a)), KY+s[2]*math.sin(a)*(1+.085*s[3]*f(a)), s[0])))(2*math.pi*i/N, S[k]); sh = lambda i, k, c: mul(c, 1+.17*f(2*math.pi*(i % N)/N)*(.25+S[k][3]*.75))
    for k in range(len(S)-1):
        for i in range(N): c = GM if k == 1 else ROCK; mb.face((P(i, k), P(i+1, k), P(i+1, k+1), P(i, k+1)), [sh(i, k, c), sh(i+1, k, c), sh(i+1, k+1, c), sh(i, k+1, c)], V((P(i, k).x+P(i+1, k).x, P(i, k).y+P(i+1, k).y-2*KY, .1)))
    mb.face([P(i, 7) for i in range(N)], ROCK, UP); return spare(mb.obj(name="gown"))
def mantle(cape, nu=32):
    """The royal cloak in two layers, so that it can bend where he bends: cape = the short one over his back, that goes with his chest; else the long one that hangs from his hips to the base with the golden sun of the realm on it. Folds that open downward and leave the middle of the back calm, a broad gold hem, a pale lining. Returns the cloth and where(u, v) = a point on its outside."""
    f = lambda u: (math.cos(u*math.pi*4.5+.4)*.65+.35*math.cos(u*math.pi*8+1.2))*(.12+.88*max(0, min(1, (abs(u)-.16)/.30))); S = [(0, .36, .34, 3.60, 0), (.07, .62, .43, 3.52, .05), (.15, .84, .50, 3.36, .15), (.28, .90, .56, 2.98, .35), (.45, .94, .66, 2.42, .6), (.62, .99, .80, 1.80, .8), (.78, 1.05, .95, 1.24, .95), (.88, 1.09, 1.05, .92, 1.0), (.945, 1.12, 1.12, .76, 1.0), (1.0, 1.15, 1.17, Z0+.035, 1.0)]
    G = [q[0] for q in S]; g = lambda v, k: float(np.interp(v, G, [q[k] for q in S])); V_ = [0, .07, .15, .28, .40, .475, .525] if cape else [.43, .52, .62, .78, .88, .945, 1.0]; off = (lambda v: .02+.07*v/.5) if cape else (lambda v: 0)
    def P(u, v, th=0.0): a = math.radians(270+(97-9*v)*u); k = 1+.095*g(v, 4)*f(u); return V((math.cos(a)*(g(v, 1)*k+off(v)-th), KY-.02-.06*v+math.sin(a)*(g(v, 2)*k+off(v)-th), g(v, 3)+.02*g(v, 4)*f(u)*(v < .97)))
    U = [-1+2*i/nu for i in range(nu+1)]; U[1], U[-2] = -.945, .945; mb = MB(); n = len(V_)
    def c_(u, v, hem): q = max(0, min(1, (f(u)+1)/2)); return mix("c98a1c", "ffc84a", q) if hem else mix("0e2566", "4c88f4", max(0, min(1, (.06+.94*q**.85)*(1-.10*v)))) if abs(u) > .30 else mix("0e2566", "4c88f4", .52)
    for i in range(nu):
        for k in range(n-1):
            q = ((U[i], V_[k]), (U[i+1], V_[k]), (U[i+1], V_[k+1]), (U[i], V_[k+1])); hem = k == n-2 or i in (0, nu-1); m = V((math.cos(math.radians(270+95*U[i])), math.sin(math.radians(270+95*U[i])), .15)); mb.face([P(*a) for a in q], [c_(*a, hem) for a in q], m); mb.face([P(*a, .035) for a in q], [mul("8aa0cc" if not hem else GL, .55+.35*max(0, min(1, (1-f(a[0]))/2))) for a in q], -m)
        mb.face((P(U[i], V_[-1]), P(U[i+1], V_[-1]), P(U[i+1], V_[-1], .035), P(U[i], V_[-1], .035)), GM, -UP)
    def sew(L, w, c, lift=.016):          # gold thread along a line of (u, v) on the cloth
        Q = [P(*q) for q in L]; m = [V((q.x, q.y-KY, .1*q.y-.1*KY+.12)).normalized() for q in Q]; D = [(Q[min(i+1, len(Q)-1)]-Q[max(i-1, 0)]).normalized() for i in range(len(Q))]; E = [d.cross(o_).normalized()*w for d, o_ in zip(D, m)]
        for i in range(len(Q)-1): mb.face([Q[i]-E[i]+m[i]*lift, Q[i+1]-E[i+1]+m[i+1]*lift, Q[i+1]+E[i+1]+m[i+1]*lift, Q[i]+E[i]+m[i]*lift], c, m[i])
    if cape: sew([(-.9+1.8*i/40, .445) for i in range(41)], .013, GL)
    else:
        sew([(-.86+1.72*i/40, .888+.006*math.sin(i*.9)) for i in range(41)], .016, GL); ring_ = lambda r_, a: (r_*math.cos(a)/1.58, .695-r_*math.sin(a)/3.55)
        for r_, w in ((.36, .028), (.42, .010)): sew([ring_(r_, math.pi*i/20) for i in range(41)], w, GM, .02)
        for i in range(16): a = math.pi*i/8; sew([ring_(.45, a), ring_(.535 if i % 2 else .60, a)], .018 if i % 2 else .026, GM, .02)
    for k in range(n-1):
        for e in (-1, 1): mb.face((P(e, V_[k]), P(e, V_[k+1]), P(e, V_[k+1], .035), P(e, V_[k], .035)), GT, (e*.3, 1, 0))
    return spare(mb.obj(name="Cloak")), P
def leaf(w=.15, h=.46):
    """A pointed leaf of gold with a sharp ridge, standing, facing +Y and -Y."""
    mb = MB(); L = [(0, .10), (.10, .82), (.42, 1.0), (.74, .40), (1.0, 0)]
    for y in (1, -1):
        for (a, p), (b, q) in zip(L, L[1:]):
            for s in (-1, 1): mb.face([V((0, y*.034*(1-a), a*h)), V((0, y*.034*(1-b), b*h)), V((s*q*w, 0, b*h)), V((s*p*w, 0, a*h))][:4 if q or p else 3], GT if s*y > 0 else GM, (s*.4, y, .1))
    return spare(mb.obj())
def royal_head():
    """The king's head: a broad brow, blue light in deep eyes, a straight nose, long carved hair, a great beard. The crown sits on it."""
    Y = V((0, 1, 0)); o = lambda y, z, rx, ry, N=16, sq=.2: oval((0, KY+y, z), UP, Y, rx, ry, N, 0, sq); out = [loft([o(.06, 3.62, .15, .16), o(.05, 3.76, .20, .22), o(.05, 3.92, .235, .265), o(.05, 4.10, .245, .275), o(.04, 4.28, .235, .265), o(.03, 4.42, .15, .18)], "f2e8d8", .0, ang=9)]
    def locks(L, N, c, amp=.12, ph=0.0):          # grooved masses of hair: rings with every second point drawn in
        G = [[V((rx*math.cos(a)*(1+amp*(1 if i % 2 else -1)*w), KY+y+ry*math.sin(a)*(1+amp*(1 if i % 2 else -1)*w), z)) for i in range(N) for a in (2*math.pi*(i+ph)/N,)] for z, rx, ry, y, w in L]; m = MB()
        for a, b in zip(G, G[1:]):
            ca, cb = sum(a, V())/N, sum(b, V())/N
            for i in range(N): j = (i+1) % N; q = lambda k: mul(c, 1.10 if k % 2 else .66); m.face((a[i], a[j], b[j], b[i]), [q(i), q(j), q(j), q(i)], (a[i]+a[j]+b[i]+b[j])/4-(ca+cb)/2)
        m.face(G[-1], mul(c, .8), G[-1][0]-G[-2][0]+(sum(G[-1], V())-sum(G[-2], V()))/N); return spare(m.obj())
    out += [locks([(4.36, .235, .25, -.01, .4), (4.18, .295, .30, -.05, 1), (3.98, .325, .31, -.09, 1), (3.78, .36, .29, -.12, 1), (3.60, .40, .25, -.15, 1), (3.46, .37, .16, -.20, 1)], 26, HAIR), locks([(3.90, .225, .13, .19, .5), (3.78, .245, .17, .22, 1), (3.62, .235, .17, .27, 1), (3.44, .195, .145, .31, 1), (3.26, .125, .10, .34, 1), (3.12, .035, .03, .35, .5)], 20, HAIR, .13, .5)]
    f = KY+.05; mb = MB(); N_ = [(0, f+.262, 4.12), (-.032, f+.262, 4.08), (-.062, f+.262, 3.93), (0, f+.365, 3.945), (.062, f+.262, 3.93), (.032, f+.262, 4.08), (0, f+.255, 3.90)]
    for a, b, c, k in ((0, 1, 3, 1), (1, 2, 3, .92), (0, 5, 3, 1.0), (5, 4, 3, .9), (2, 6, 3, .6), (4, 6, 3, .6)): mb.face([N_[a], N_[b], N_[c]], mul("f4eadb", k), (0, 1, .2 if k > .7 else -1))
    for s in (-1, 1):
        mb.face([V((s*x, f+y, z)) for x, y, z in ((.045, .268, 4.075), (.175, .218, 4.085), (.185, .205, 4.00), (.11, .247, 3.965), (.045, .270, 4.00))], DEEP, (s*.2, 1, 0)); out.append(place(cbox((.165, .075, .05), color=mul(HAIR, 1.04), ch=.016), (s*.108, f+.262, 4.075), (0, s*-11, s*-24)))
        out.append(tube([(s*.01, f+.315, 3.895), (s*.09, f+.300, 3.875), (s*.17, f+.255, 3.80), (s*.215, f+.22, 3.70)], [.034, .050, .038, .006], lambda p, n: mul(HAIR, 1.12 if n.z > .1 else .84), 5))
    out.append(mb.obj()); e = MB()
    for s in (-1, 1): e.face([V((s*(.108+x), f+.258-abs(x)*.3, 4.022+z)) for x, z in ((-.042, .0), (0, -.022), (.042, .004), (0, .022))], "ice", (s*.2, 1, 0))
    out.append(e.obj("glow_magic")); cr = [place(o_, (0, KY+.02, 4.19), (4, 0, 0), .53) for o_ in great_crown(.66, 0, None, 7, .62)]; return out+cr
def war_hammer(y, zg):
    """The king's hammer standing on its head: a shaft of dark oak with gold rings, a gold pommel, a head of blue iron stone bound in gold. It stands at (0, y), its foot at z .38."""
    z = .68; IR, IL = "56658a", "7f90b6"; b = [lathe([(.075, z+.2), (.066, 1.4), (.066, zg+.42)], (0, y, 0), OAKD, 10, bevel=0), lathe([(.076, zg-.38), (.076, zg+.36)], (0, y, 0), "24489c", 10, bevel=0)]
    for q in (z+.34, 1.35, zg-.40, zg+.36): b.append(lathe([(.075, q-.035), (.098, q-.015), (.098, q+.015), (.075, q+.035)], (0, y, 0), "gold", 10, bevel=0, kind="metal"))
    for i in range(5): b.append(place(torus(.078, .013, (0, 0, 0), "5d86dd", (10, 0, 0), 10, 4, "vc"), (0, y, zg-.30+.14*i)))
    b += [lathe([(.06, zg+.40), (.13, zg+.46), (.165, zg+.56), (.13, zg+.66), (.05, zg+.71), (0, zg+.72)], (0, y, 0), "gold", 10, bevel=0, kind="metal")]
    b += [cbox((.78, .50, .52), (0, y, z-.26), IR, ch=.05), cbox((.17, .60, .62), (-.44, y, z-.31), IL, ch=.045), cbox((.17, .60, .62), (.44, y, z-.31), IL, ch=.045), cbox((.055, .56, .585), (-.325, y, z-.2925), "gold", ch=.018, kind="metal"), cbox((.055, .56, .585), (.325, y, z-.2925), "gold", ch=.018, kind="metal"), cbox((.24, .30, .10), (0, y, z+.24), "gold", ch=.03, kind="metal")]
    for s in (-1, 1): b += [place(star(.21, .070, .035, R2=.165), (0, y+s*.25, z)), place(cprism([(-.17, -.17), (.17, -.17), (.17, .17), (-.17, .17)], .03, color="gold", kind="metal", ch=.01), (s*.53, y, z), (0, 45, 90))]
    return join(b, "Hammer")
class Giant:
    """Poses of the king turned into turns of his parts, picture by picture: the torso leans, the hammer goes its way, both arms follow the hands that hold it."""
    def __init__(s, hip, sh, el, hand, g0): s.hip, s.sh, s.el, s.hd, s.g0 = hip, sh, el, hand, g0; s.l = [((el[i]-sh[i]).length, (hand[i]-el[i]).length) for i in (0, 1)]; s.n0 = [(el[i]-sh[i]).cross(hand[i]-el[i]) for i in (0, 1)]; s.B0 = frame3(V((0, 0, -1)), V((1, 0, 0)))
    def play(s, K, length):
        E = dict(lin=lambda p: p, io=lambda p: p*p*(3-2*p), out=lambda p: 1-(1-p)**2.2); E["in"] = lambda p: p**1.9; n = round(length*FPS); T = {k: [] for k in ("trot", "tloc", "hrot", "hloc", "a0", "f0", "a1", "f1")}; prev = {}; gap = 0
        def eul(k, m): q = m.to_euler("XYZ", prev[k]) if k in prev else m.to_euler("XYZ"); prev[k] = q; return tuple(math.degrees(x) for x in q)
        for f in range(n+1):
            t = f/FPS; i = next((i for i in range(len(K)-1) if t <= K[i+1][0]+1e-6), len(K)-2); (t0, _, a), (t1, e, b) = K[i], K[i+1]; p = E[e](max(0, min(1, (t-t0)/(t1-t0)))); L = lambda k: V(a[k]).lerp(V(b[k]), p); q = V(a["d"]).normalized().slerp(V(b["d"]).normalized(), p); M_ = Euler([math.radians(x) for x in L("rot")]).to_matrix(); B = frame3(q, L("a")) @ s.B0.transposed(); g = L("g")
            T["trot"].append((t, tuple(L("rot")))); T["tloc"].append((t, tuple(L("loc")))); T["hrot"].append((t, eul("h", B))); T["hloc"].append((t, tuple(g-s.g0)))
            for i_ in (0, 1):
                S = s.hip+L("loc")+M_ @ (s.sh[i_]-s.hip); H0 = g+B @ (s.hd[i_]-s.g0); po = L("pole"); po.x *= (1, -1)[i_]; E_, H = elbow(S, H0, *s.l[i_], po); gap = max(gap, (H-H0).length); nn = (E_-S).cross(H-E_); U = frame3(E_-S, nn) @ frame3(s.el[i_]-s.sh[i_], s.n0[i_]).transposed(); F = frame3(H-E_, nn) @ frame3(s.hd[i_]-s.el[i_], s.n0[i_]).transposed(); T["a%d" % i_].append((t, eul("a%d" % i_, M_.transposed() @ U))); T["f%d" % i_].append((t, eul("f%d" % i_, U.transposed() @ F)))
        print("NOTE hands miss the hammer by at most %.3f" % gap); return T
def colossus():
    """A giant king of stone on a round stepped base with seven bays, both hands on a great hammer that stands before him. He lifts it and drives it into the ground before his base."""
    R = random.Random(17); Y = V((0, 1, 0)); b = [plinth(((1.60, .28), (1.12, .28)), 6, WHITE, 24, z=.10, cracks=((215, 1.35, 100, .3), (330, .9, 200, .26)), moss=(200, 340))]; mb, gl = MB(), MB()
    for k in range(6):          # six low round bays, the front one as high as the first step: the hammer stands there
        a = 60*k+30; c = at_((0, 0), 1.732, a); h = .15 if k != 1 else .25; b += [place(ring_stones(.655, .10, h, 11, .055, WHITE, 20+k, chip=.4), c), place(lathe([(.655, .10), (.655, .10+h-.006), (.64, .10+h+.002)], color=mix(PAVE, WHITE, .45), sides=22, bevel=0), c)]; z = .10+h+.006; P = lambda i, r: c+V((r*math.cos(math.pi*i/12), r*math.sin(math.pi*i/12), z))
        for i in range(24):
            for r0, r1, col_, m in ((.545, .565, GM, gl), (.47, .545, tone("2a5cc2", .12, .4, R), mb), (.45, .47, GM, gl)): m.face((P(i, r0), P(i+1, r0), P(i+1, r1), P(i, r1)), col_, UP)
    b += [spare(mb.obj()), spare(gl.obj())]; mb = MB(); N = 40; z = Z0+.004
    for i in range(N):
        P = lambda j, r: V((r*math.cos(2*math.pi*j/N), r*math.sin(2*math.pi*j/N), z))
        for r0, r1, c in ((1.0, 1.02, GM), (.93, 1.0, tone("2a5cc2", .12, .4, R)), (.91, .93, GM)): mb.face((P(i, r0), P(i+1, r0), P(i+1, r1), P(i, r1)), c, UP)
    b += [spare(mb.obj()), gown(R)]
    for s, yaw in ((-1, 14), (1, -14)): b += sabaton((s*.33, .60, Z0), yaw, 1.95)
    b += [place(banner(.56, 1.36, .13, seed=5), (0, KY+.375, 2.18), (-8.5, 0, 0))]; sk = Skin([b[0]])
    for a, z, w in ((248, .30, .5), (128, .24, .36), (16, .32, .4)): b.append(moss(sk, sk.at(a, z), w, .10, a, 5))
    base = join([o for o in b if o], "Base"); foot("flower", lambda x, y: math.hypot(x, y) < 1.5 or any(math.hypot(x-c[0], y-c[1]) < .62 for c in shapes.centres("flower")[1:]))
    # ---- the torso: a carved breastplate, plates over the hips, a gold belt, the collar of white fur, the head
    o = lambda z, rx, ry, N=20, rd=.0, sq=.5: oval((0, KY, z), UP, Y, rx, ry, N, rd, sq); T = [loft([o(2.38, .47, .385), o(2.70, .58, .47, rd=.05), o(3.02, .67, .53, rd=.09), o(3.26, .66, .51, rd=.06), o(3.46, .48, .39), o(3.58, .28, .27)], ROCK, .022, seed=1, lip=0), place(ball(1.0, (0, 0, 0), ROCK, (.45, .36, .34), 2), HIP)]
    for i, (z, w, d) in enumerate(((2.02, .63, .52), (2.20, .565, .465))): T.append(loft([o(z, w, d), o(z+.05, w+.012, d+.012), o(z+.24, w-.075, d-.075)], (ROCK, "c4cbdc")[i], .016, seed=i+3, lip=0))
    T += [sweep(o(2.42, .515, .425, 24), [(-.02, -.05), (.03, -.042), (.03, .038), (-.02, .05)], "e2a62c"), place(star(.17, .06, .05, R2=.13), (0, KY+.455, 2.42)), place(star(.27, .085, .055, R2=.20), (0, KY+.555, 2.98), (4, 0, 0))]
    for s in (-1, 1): T += [place(p, (s*.74, KY, 3.40), (0, 0, 0), 1.72) for p in pauldron(s, 20, 3+s)]
    m = MB(); NN = 26; ring_ = [(.40, 3.40), (.56, 3.44), (.62, 3.53), (.56, 3.63), (.40, 3.68), (.27, 3.66)]; Q = lambda i, k: (lambda a, r, z: V((r*1.08*math.cos(a), KY-.01+r*.86*math.sin(a), z)))(2*math.pi*i/NN, ring_[k][0]*(1+.035*math.sin(i*2.4)), ring_[k][1]+.012*math.sin(i*1.9+k))
    for i in range(NN):
        for k in range(5): m.face((Q(i, k), Q(i+1, k), Q(i+1, k+1), Q(i, k+1)), mul("fbf6ec", (.70, .92, 1.0, 1.04, .9)[k]), Q(i+.5, k)-V((0, KY, 3.52))+UP*(.2*(k-2)))
        if i % 2 == 0:          # the dark tails of the fur
            p, q = Q(i+.5, 2).lerp(Q(i+.5, 3), .35), Q(i+.5, 1).lerp(Q(i+.5, 2), .5); n = (p-V((0, KY, 3.45))).normalized(); w = n.cross(UP).normalized()*.030; m.face((p+n*.016, q-w+n*.016, q-UP*.06+n*.012, q+w+n*.016), "2b2f3f", n); p, q = Q(i+1.5, 3).lerp(Q(i+1.5, 4), .55), Q(i+1.5, 3); n = (p-V((0, KY, 3.40))).normalized(); m.face((p+n*.012, q-w*.8+n*.014, q-(p-q)*.25+n*.016, q+w*.8+n*.014), "2b2f3f", n)
    T += [spare(m.obj())]+royal_head(); torso = join([x for x in T if x], "Torso"); sk = Skin([torso]); torso = gaps(join([torso]+[turn(star(.19, .065, .04, 4, GM, GL, "vc", R2=.14), sk.t.ray_cast(c+n*2, -n)[0]-n*.004, UP-n*n.z, n) for s in (-1, 1) for c, n in ((V((s*.77, KY, 3.42)), V((s*.38, -.55, .74)).normalized()),)]+[fissure(sk, [(.40, .5, 3.22), (.30, .7, 3.02), (.36, .7, 2.84), (.22, .7, 2.62)], .026, 3), fissure(sk, [(-.52, .5, 2.9), (-.42, .7, 2.74), (-.46, .7, 2.55)], .022, 5)], "Torso"))
    cp, _ = mantle(True); torso = join([torso, cp], "Torso"); pivot(torso, HIP); CP_ = V((0, -.36, 2.44)); ck, W = mantle(False); up_ = (W(0, .60)-W(0, .78)).normalized(); nn = up_.cross(V((-1, 0, 0))).normalized(); nn = nn if nn.y < 0 else -nn; em = [spare(star(.32, .10, .05, 4, GM, "ffdc78", "vc", R2=.24)), place(spare(star(.19, .07, .035, 4, GL, GT, "vc")), rot=(0, 45, 0))]; ck = join([ck]+[turn(e, W(0, .695)+nn*.05, up_, nn) for e in em], "Cloak"); pivot(ck, CP_); parent(ck, torso)
    # ---- the hammer with both fists on it, and the arms that follow
    hy, zg = 1.36, 2.74; g0 = V((0, hy, zg)); hd = [V((.02, hy, zg+.17)), V((-.02, hy, zg-.17))]; sh = [V((.72, KY, 3.38)), V((-.72, KY, 3.38))]; el = [elbow(sh[i], hd[i], .80, .82, ((1, -1)[i], -.15, -.75))[0] for i in (0, 1)]
    hm = join([war_hammer(hy, zg)]+fist(hd[0], (0, 0, 1), (-.35, 1, 0), 1.95, "e4dccf")+fist(hd[1], (0, 0, 1), (.35, 1, 0), 1.95, "e4dccf"), "Hammer"); pivot(hm, g0); parts = []
    for i, nm in enumerate("RL"):
        S, E_, H = sh[i], el[i], hd[i]; w = E_.lerp(H, .80); out = (E_-(S+H)/2).normalized()
        u = gaps(join([limb(S, E_, out, ((0, .185, .185), (.45, .205, .205), (1, .165, .165)), SHD, 12, ch=0), limb(S.lerp(E_, .30), E_, out, ((0, .205, .21), (.14, .235, .24), (.72, .205, .21), (.84, .185, .19)), "c4cbdc", 12, seed=1, lip=-1, ch=.016)], "Arm"+nm)); pivot(u, S); parent(u, torso)
        fo = gaps(join([ball(.195, E_, SHD, (1, 1, 1), 2), loft([oval(E_+out*y, out, UP, r, r*1.1, 10) for y, r in ((.09, .185), (.19, .165), (.26, .06))], ROCK, .016, seed=4), limb(E_, w, out, ((.05, .165, .165), (.22, .215, .215), (.74, .180, .185), (.90, .235, .24), (1.05, .25, .255), (1.06, .19, .20)), ROCK, 12, seed=2, lip=-1, ch=.016), sweep(oval(E_.lerp(w, .96), w-E_, out, .243, .248, 14, 0, .4), [(-.008, -.026), (.016, -.020), (.016, .020), (-.008, .026)], "e2a62c", up=(w-E_).normalized())], "Fore"+nm)); pivot(fo, E_); parent(fo, u); parts.append((u, fo))
    # ---- the blow: up over his right shoulder, down before the base at .53 s, a long breath, slowly back
    P = lambda rot, loc, g, d, a, pole: dict(rot=rot, loc=loc, g=g, d=d, a=a, pole=pole); X = (1, 0, 0); q0 = (1, -.15, -.75); rest = P((0,0,0), (0,0,0), g0, (0,0,-1), X, q0); hit = P((-43,0,-4), (0,.17,-.14), (0, 2.02, 1.98), (0, .62, -.785), (0, .785, .62), (1, .1, -.1))
    K = [(0, "lin", rest), (.1333, "io", P((3,0,-10), (0,-.02,0), (.16, 1.30, 3.02), (.62,.45,-.62), (.8,.1,.75), (1,-.1,-.6))), (.2333, "lin", P((9,0,-20), (0,-.05,.01), (.42, 1.02, 3.62), (.78,.25,.56), (.2,.9,-.6), (1,.0,-.5))), (.3333, "out", P((14,0,-22), (0,-.08,.02), (.46, .80, 3.92), (.30,-.62,.72), (0,.76,.65), (1,.1,-.5))), (.40, "lin", P((15,0,-22), (0,-.09,.02), (.46, .77, 3.95), (.28,-.68,.68), (0,.72,.70), (1,.1,-.5))),
        (.4667, "in", P((-10,0,-10), (0,.03,-.02), (.20, 1.52, 3.40), (.08,.62,.78), (0,.78,-.62), (1,.1,-.4))), (.5333, "lin", hit), (.60, "lin", P((-44.5,0,-4), (0,.18,-.155), (0, 2.03, 1.955), (0, .625, -.78), (0, .78, .625), (1,.1,-.1))), (.70, "out", hit), (1.0, "lin", hit), (1.4667, "io", P((-10,0,-3), (0,.05,-.03), (.05, 1.62, 2.96), (.10,.42,-.90), (.35,.90,.38), (1,-.05,-.5))), (1.9667, "io", rest)]
    T_ = 1.9667; k = Giant(HIP, sh, el, hd, g0).play(K, T_); idle, c0 = 5.0, 0
    late = lambda t, i: float(np.interp(t, [q[0] for q in k["trot"]], [q[1][i] for q in k["trot"]])); hang = [(t, (max(-late(max(0, t-.05), 0)*.94, -4.0)-7*math.exp(-((t-.44)/.07)**2)*1.0+4*math.exp(-((t-.72)/.08)**2), 0, -.8*late(max(0, t-.06), 2))) for t, _ in k["trot"]]; hang[0] = (0, (0, 0, 0)); hang[-1] = (hang[-1][0], (0, 0, 0))          # the long cloak hangs straight down from his hips whatever his back does, a breath late
    fire = {torso: {"rot": k["trot"], "loc": k["tloc"]}, hm: {"rot": k["hrot"], "loc": k["hloc"]}, ck: {"rot": hang}}
    for i, (u, fo) in enumerate(parts): fire[u] = {"rot": k["a%d" % i]}; fire[fo] = {"rot": k["f%d" % i]}
    empty("Strike", (0, 3.32, .02)); empty("Muzzle", (0, 3.32, .10))
    # ---- level 2: golden plates with leaf crests on his shoulders, a chain of honour. level 3: bowls of fire on the bays, light in the hammer
    L = []
    for s in (-1, 1):
        for dx, h, t in ((.03, .40, 4), (.17, .50, 20), (.31, .38, 38)): L.append(place(leaf(.135, h), (s*(.74+dx), KY-.02, 3.655-.16*dx-.75*dx*dx), (0, s*t, 0)))
        L += [place(sweep(oval((0, 0, 0), UP, Y, .335, .375, 18, 0, .6), [(-.02, -.05), (.035, -.045), (.035, .045), (-.02, .05)], "e7b13a"), (s*.80, KY, 3.40), (0, s*20, 0))]
    for i in range(9): a = math.radians(200+140*i/8+180); p = V((.60*math.cos(a), KY+.10+.47*math.sin(a), 3.40-.13*math.sin(a))); n = V((math.cos(a), math.sin(a), .2)).normalized(); L.append(aim(lathe([(.075, 0), (.080, .02), (.05, .035), (0, .04)], color="gold", sides=8, bevel=0, kind="metal"), p, n)); L.append(aim(lathe([(.036, .03), (0, .055)], color="ice", sides=5, bevel=0, kind="glow_magic"), p, n)) if i % 2 == 0 else None
    lv = join([x for x in L if x], "Lv2"); parent(lv, torso); L = []
    for k_ in (0, 2, 3, 4, 5):
        c = at_((0, 0), 1.80, 60*k_+30, .255); L += [place(lathe([(.21, 0), (.17, .05), (.08, .10), (.07, .26), (.20, .36), (.27, .48), (.255, .52), (.20, .46), (.0, .44)], color="gold", sides=10, bevel=0, kind="metal"), c), *blaze(c+UP*.46, 1.45, k_+3)]
    bo = join(L, "Bowls"); l3 = empty("Lv3"); parent(bo, l3); g = MB(); z = .68
    for s in (-1, 1):
        for x in (-.27, .27): g.face([V((x+u, hy+s*.254, z+w)) for u, w in ((-.018, -.20), (.018, -.20), (.018, .20), (-.018, .20))], "ice", (0, s, 0))
        for x in (-.44, .44):
            for v in ((-.13, 0), (0, .13), (.13, 0), (0, -.13)): g.face([V((x+v[0]*q-v[1]*e, hy+s*.304, z+v[1]*q+v[0]*e)) for q, e in ((.35, -.12), (1.15, -.12), (1.15, .12), (.35, .12))], "ice", (0, s, 0))
        g.face([V((x, hy+s*.13, z+.265)) for x in (-.3, -.14)]+[V((x, hy+s*.17, z+.265)) for x in (-.14, -.3)], "ice", UP); g.face([V((x, hy+s*.13, z+.265)) for x in (.14, .3)]+[V((x, hy+s*.17, z+.265)) for x in (.3, .14)], "ice", UP)
    ru = join([g.obj("glow_magic")]+[place(torus(.080, .016, (0, 0, 0), "ice", (0, 0, 0), 10, 4, "glow_magic"), (0, hy, q)) for q in (1.12, 1.24, 1.9)], "Runes"); pivot(ru, g0); parent(ru, l3); fire[ru] = {"rot": list(k["hrot"]), "loc": list(k["hloc"])}
    clip("idle", idle, {ck: {"rot": [(idle*i/10, (1.2*math.sin(2*math.pi*i/10), 0, 1.0*(math.sin(2*math.pi*i/10+1.2)-math.sin(1.2)))) for i in range(11)]}}, loop=True); clip("fire", T_, fire)
    shell(torso); G = dict(target=(0, .2, 1.9), dist=18); F = lambda t, **k: dict(dict(turn=2, pitch=40, target=(0, 1.0, 1.9), dist=17, res=(420, 400), cl="fire", t=t, hide=["Lv2", "Lv3"]), **k)
    done("colossus", "flower", {"game": dict(G), "lv1": dict(G, hide=["Lv2", "Lv3"]), "lv2": dict(G, hide=["Lv3"]), "t1": dict(G, turn=1, hide=["Lv3"]), "t2": dict(G, turn=2, hide=["Lv2", "Lv3"]), "t3": dict(G, turn=3, hide=["Lv2", "Lv3"]), "t5": dict(G, turn=5), "near": dict(turn=2.55, pitch=22, target=(0, .4, 2.6), dist=12, res=(720, 760), hide=["Lv2", "Lv3"]), "face": dict(turn=2.8, pitch=14, target=(0, .4, 3.7), dist=6, res=(640, 560), hide=["Lv3"]),
        **{"f%d" % i: F(t) for i, t in enumerate((.14, .24, .4, .47, .54, .8, 1.24, 1.5))}, **{"g%d" % i: F(t, turn=0, pitch=52) for i, t in enumerate((.24, .4, .54, 1.24))}}, lvs=("Lv2", "Bowls"))
# ================================================================ BESIDE THE CASTLE (pictures only)
def bring(n, at=(0, 0), turn=0, lvl=1):
    """A finished model as the game loads it, standing at a place in one of its six turns, in one of its three levels."""
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, "towers", n+".glb")); new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.animation_data:
            for tr in o.animation_data.nla_tracks: tr.mute = True
            o.animation_data.action = None
    bpy.context.scene.frame_set(0); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); up = Matrix.Translation((at[0], at[1], 0)) @ Matrix.Rotation(math.radians(60*turn), 4, "Z"); made = []
    def under(o, names):
        while o:
            if o.name.split(".")[0] in names: return True
            o = o.parent
    for o in new:
        for k in o.material_slots:
            if not k.material.name.startswith("in_"): k.material.name = "in_"+k.material.name          # the pictures use this folder's own materials: they glow
        if o.type != "MESH" or o.name.startswith("Flare") or (lvl < 2 and under(o, ("Lv2",))) or (lvl < 3 and under(o, ("Lv3",))): continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q = bpy.data.objects.new("_"+n, me); q.matrix_world = up @ o.matrix_world.copy(); bpy.context.scene.collection.objects.link(q); made.append(q); ms = [k.material.name[3:].split(".")[0] for k in o.material_slots]; ix = [f.material_index for f in me.polygons]; me.materials.clear(); [me.materials.append(kit.mat(k)) for k in ms]; me.polygons.foreach_set("material_index", ix)          # clear() forgets which face has which paint
        if len(me.color_attributes): me.color_attributes[0].name = "Col"
    for o in new: bpy.data.objects.remove(o)
    return made
def field(w=11, h=9):
    mb = MB()
    for x in range(-w, w+1):
        for y in range(-h, h+1): c = V((1.5*x, 3**.5*(y+.5*(x % 2)), 0)); mb.face([c+V((*[.985*k for k in (math.cos(math.radians(60*j)), math.sin(math.radians(60*j)))], -.004)) for j in range(6)], "76a743", UP)
    mb.face([(-30, -30, -.03), (30, -30, -.03), (30, 30, -.03), (-30, 30, -.03)], "4a6b33", UP); return mb.obj(name="_ground")
def beside():
    """The three legends round the castle, from the camera of the game: once new, looking north, once fully grown and turned."""
    hx = lambda x, y: (1.5*x, 3**.5*(y+.5*(x % 2))); vs = [v for v in next((a[8:].split(",") for a in sys.argv if a.startswith("--views=")), ["new", "grown"]) if v in ("new", "grown")]
    for v in vs:
        reset(); field(); bring("castle", hx(0, 1)); g = v == "grown"
        for n, at, t in (("bastion", (-4, 1), 5 if g else 0), ("colossus", (0, -3), 1 if g else 0), ("cathedral", (4, 0), 2 if g else 0)): bring(n, hx(*at), t, 3 if g else 1)
        snap("beside_"+v, target=(0, -1.0, .8), dist=36, res=(1500, 960), samples=10)
ALL = dict(bastion=bastion, cathedral=cathedral, colossus=colossus, beside=beside)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), [n for n in ALL if n != "beside"])
    for n in only: RND.seed(7); reset(); ALL[n]()
