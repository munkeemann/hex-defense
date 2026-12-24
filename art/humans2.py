"""The human towers on their own ground, second part: python art/build.py humans2.py --only=frost,knight,spire,cannon,trebuchet,proj_boulder  -> game/assets/towers/<id>.glb
The giant, the crystal, the needle and the bear are the ones of art/towers.py, taken as they are (old) and set larger into a building that owns every hexagon of its shape; the trebuchet is new.
    --shots         pictures while building (processor only): art/shots/<id>_*.png
    --board=frost   no building: the finished .glb beside the castle at three turns, from the game's camera -> art/shots/board_frost.png;  --level=1..3, --clip=fire@.18, --near
Parts: Foot (paving, footing.pave), Big (the old model, larger), Head and Muzzle in it, Lv2, Lv3 (hidden by the game until then). z = 0 is the ground, footing.TOP the top of the paving."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
import footing, shapes, engines_parts as EP
from footing import pave, offset, rim, clip_to, pol, shade_big, TOP
ARG = {a[2:].split("=")[0]: a.split("=", 1)[1] if "=" in a else "1" for a in sys.argv if a.startswith("--")}
CREAM = dict(c="f7f2e8", low="marble_shade"); hx = lambda r, a, z=0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
# ================================================================ the older models
class Old: pass
def old(name):
    """Builds one of art/towers.py without its pictures and its export; the scene then holds it, clips and all."""
    global _old
    if not _old:
        src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "towers.py"), encoding="utf-8").read().split("\nALL = dict(")[0]; _old = {"__file__": __file__, "__name__": "towers_old"}; exec(compile(src, "towers.py", "exec"), _old); _old["finish"] = lambda *a, **k: None
    if "--noshots" not in sys.argv: sys.argv.append("--noshots")
    _old["RND"].seed(7); _old[name]()
_old = None
def big(k, at=(0, 0, 0), turn=0):
    """Takes everything in the scene under one node "Big", k times as large, standing at `at`."""
    roots = [o for o in bpy.context.scene.objects if not o.parent]; b = empty("Big", at); b.scale = (k,)*3; b.rotation_euler.z = math.radians(turn)
    for o in roots: o.parent = b
    bpy.context.view_layer.update(); return b
def hang(o, par):
    """Fastens something modelled at its place in the world to a part that is scaled or moved: it stays where it is, its own size and turn stay 1 and 0, so that clips can move it."""
    bpy.context.view_layer.update(); m = par.matrix_world.inverted(); w = o.location.copy(); r = m.to_3x3().to_4x4()
    if o.type == "MESH": o.data.transform(r)
    o.parent = par; o.location = m @ w; return o
def add_clip(name, length, keys): clip(name, length, keys, loop=name == "idle")
OB = lambda n: bpy.data.objects[n]
# ================================================================ stonework that follows any outline
def coping(O, w, z0, z1, c="f3ede1", seed=1, step=.42, lean=0.0, chip=.3, bevel=.018, skip=None, K=None, base=None):
    """One course of long worn blocks round a closed outline [(x, y)] (counter-clockwise), w wide, from z0 to z1; a block wraps every corner. The kerb of a terrace, the top of a wall."""
    R = rng(seed); n = len(O); K = K or offset(O, w); mb = MB(); J = []; pt = lambda L, t: V((*L[int(t) % n], 0)).lerp(V((*L[(int(t)+1) % n], 0)), t % 1)
    for k in range(n):
        l = math.dist(O[k], O[(k+1) % n]); m = max(1, round(l/step)); J += [k+(i+.5+R.uniform(-.10, .10))/m for i in range(m)] if l > .16 else []
    h = z1-z0
    for a, b in zip(J, J[1:]+[J[0]+n]):
        g = .008; la = math.dist(O[int(a) % n], O[(int(a)+1) % n]); T = [a+g/max(la, .1)]+[k for k in range(int(a)+1, int(b)+1)]+[b-g/max(la, .1)]; A = [pt(O, t) for t in T]; B = [pt(K, t) for t in T]
        if skip and skip(sum(A, V())/len(A)): continue
        if R.random() < chip: A[0] = A[0].lerp(B[0], R.uniform(.10, .25)); A[0:1] = [A[0], A[0].lerp(A[1], .25)+(pt(O, T[0])-A[0])*.8]
        e = R.uniform(-.006, .006); stone(mb, lambda x, y, d: V((x, y, z1-.024+d+e)), [(p.x, p.y) for p in A]+[(p.x, p.y) for p in B[::-1]], .024, stone_color(c, R), bevel, R, tilt=.10, base=-h+.02 if base is None else base)
    return mb.obj(name="coping")
def terrace(shape, d, z0, z1, seed=2, c="efe8da", flag=None, w=.23, hide=None):
    """A step that follows the outline of a shape, d inside its edges: high kerb stones and flags on top at z1."""
    R = rng(seed); P = [e[0] for e in rim(shape)]; open_ = {(i, k) for _, i, k in rim(shape)}; C = shapes.centres(shape); mb = MB(); flag = flag or mix("stone", "marble_shade", .75); gap = mix(joint(flag), "moss", .25)
    for i, h in enumerate(C):
        for out, fl in ((d+.03, 0), (d+w+.004, 1)):
            H = [(h[0]+pol(1, 60*k)[0], h[1]+pol(1, 60*k)[1]) for k in range(6)]
            for k in range(6): m = pol(1, 60*k+30); H = clip_to(H, m, h[0]*m[0]+h[1]*m[1]+.8660254-(out if (i, k) in open_ else .006*fl))
            if not fl: mb.face([(*p, z1-.03) for p in H], gap, UP); continue
            t = R.uniform(0, 60); S = [(h[0]+pol(r, a+t)[0], h[1]+pol(r, a+t)[1]) for r, a in ((.08, 0), (.55, 20), (.55, 110), (.55, 200), (.55, 290))]
            for a, p in enumerate(S):
                G = H
                for b, q in enumerate(S):
                    if a != b and G: nn = (q[0]-p[0], q[1]-p[1]); G = clip_to(G, nn, (q[0]**2+q[1]**2-p[0]**2-p[1]**2)/2)
                G = [x for x, y in zip(G, G[1:]+G[:1]) if math.dist(x, y) > .03]
                if len(G) > 2 and not (hide and all(hide(*x) for x in G)): stone(mb, lambda x, y, e: V((x, y, z1-.028+e)), inset(G, .009), .022, stone_color(flag, R), .015, R, tilt=.1, base=-.015)
    return join([mb.obj(), coping(offset(P, d), w, z0, z1, c, seed+3)], "terrace")
def low_wall(O, z0, z1, rows=2, bw=.34, seed=1, cap=.05, over=.03, capw=.17, c="f7f2e8", lean=.02):
    """A closed low wall round a convex outline: courses with real corner stones and a broad coping on top."""
    I = offset(O, lean); o = ring_wall(O, I, z0, z1, rows, bw, seed, c, "marble_shade", depth=.030, cap=True, lo=True); return join([o, coping(offset(I, -over), capw+over, z1-.004, z1+cap, "f3ede1", seed+9, .40)], "low_wall")
def out_(p, a, l, w, tip=.5):
    """A long outline from p along angle a: straight sides, a blunt point at the far end (a wing, an arm)."""
    d = V((*pol(1, a), 0)); s = V((-d.y, d.x, 0)); p = V((*p, 0)); q = p+d*l; return [(v.x, v.y) for v in (p-s*w, q-s*w-d*w*tip, q-s*w*.42, q+s*w*.42, q+s*w-d*w*tip, p+s*w)]
def gold_line(O, z, w=.022, h=.022, c="e7ae35"):
    """A thin gold rim that runs along a closed outline."""
    from statues_parts import sweep
    return sweep([V((*p, z)) for p in O], [(w, 0), (w*.7, h), (-w*.7, h), (-w, 0)], c)
def done(name, views=()):
    """Shade, pictures if asked for, export."""
    print("NOTE", name, {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.context.scene.objects if o.type == "MESH"})
    shade_big(reach=.9, ao=.5)
    if "shots" in ARG: footing.cpu(10); look(name, views, (560, 560))
    export("towers", name)
# ================================================================ FROST: chevron
def frost():
    """The heart of winter stands in the middle; from its basin two troughs of marble run back along the wings, and out of them a ridge of ice falls away to both sides like a wave. Open to the front, half round."""
    from statues_parts import cut, icicles, splinter, sweep, CORE, HALO, cprism2
    old("frost"); k, c0 = 1.14, V((0, .43, .03)); b = big(k, c0); drop_islands(OB("Base"), lambda lo, hi: (lo.y+hi.y)/2 < -.64 and hi.z < .09 and hi.x-lo.x < .2); foot = pave("chevron", hide=lambda x, y: math.hypot(x, y-.43) < .74); W = []; L2 = []; L3 = []; g, g2, g3 = ((MB(), MB()) for _ in range(3)); fix = []
    for s in (1, -1):
        a = -30 if s > 0 else 210; d = V((*pol(1, a), 0)); n = V((-d.y, d.x, 0))*s; p0 = V((s*.42, .17, 0)); at = lambda t, o=0, z=0: p0+d*t+n*o+UP*z; O = out_((p0.x, p0.y), a, 1.62, .37, .75)
        fix.append(low_wall(O, TOP-.03, .37, 1, .40, 5+s, .055, .025, .13, "ebe6e2")); I = offset(O, .05); fix.append(gold_line(offset(O, -.004), .418, .020, .022))
        mb = MB(); N = len(I); I2 = offset(O, .20); mz = lambda i: .44+.03*math.sin(i*2.3)          # snow in the trough, round-backed
        for i in range(N): j = (i+1) % N; m = V(((I[i][0]+I[j][0])/2, (I[i][1]+I[j][1])/2, 0)); mb.face((V((*I[i], .40)), V((*I[j], .40)), V((*I2[j], mz(j)+.06)), V((*I2[i], mz(i)+.06))), ["c9e2f6", "c9e2f6", "ffffff", "ffffff"], UP)
        mb.face([V((*p, mz(i)+.06)) for i, p in enumerate(I2)], "f4faff", UP); fix.append(spare(mb.obj())); sk = Skin(fix[-3:])
        for t, o in ((.45, -.36), (1.0, -.36), (1.36, -.30), (.75, .36), (1.25, .36)):          # snow over the rim, icicles under it
            q = at(t, o); w_ = n*(1 if o > 0 else -1); fix += [icicles((q+w_*.055+UP*.385, w_), ((.13, .20, .10), (.10, .22, .15), (.18, .09))[int(t*7) % 3], .08, int(t*40)+3), moss(sk, (at(t, o*1.0, .425), w_), .34, .08, int(t*9)+2, 3, "eef5fd", "ffffff", "b9d3ee", .022)]
        for t, o, r, h, l, ln, lit in ((.36, .02, .150, 1.16, .16, .10, 1), (.70, -.06, .165, 1.02, .26, -.06, 1), (1.13, .02, .215, 1.22, .22, .10, 2), (1.46, -.02, .120, .66, .62, 0, 0), (.52, .17, .10, .62, .2, .6, 0), (.90, -.20, .095, .56, .3, -.7, 0), (.93, .19, .10, .66, .3, .55, 0), (1.32, .18, .085, .50, .5, .6, 0), (1.32, -.19, .085, .46, .5, -.7, 0)):
            ld = d*l+n*ln+UP; W.append(cut(r, h, at(t, o, .40), ld, 6 if r > .14 else 5, .38, int(t*50)+s, e=.024 if r > .14 else .012, glow=g if lit else None, light={i: (.60, .66+.05*(i % 3)) for i in ((0, 2, 4) if lit < 2 else (0, 1, 3, 4))} if lit else {}, tone_=1.04))
        # level 2: a taller blade in gold claws in the middle of each wing
        L2.append(cut(.255, 1.78, at(1.10, 0, .40), d*.20+n*.08+UP, 6, .32, 21+s, e=.028, glow=g2, light={i: (.62, .76) for i in range(6)}, split=(0,), star_=.4))
        for q in range(3): u = 120*q+a; m = V((*pol(1, u), 0)); L2.append(tube([at(1.10, 0, .40)+m*r+UP*z for r, z in ((.36, -.02), (.40, .16), (.36, .34), (.27, .47))], [.050, .054, .042, 0], "e2a62c", 6, "metal"))
        # level 3: the ridge becomes a fan of long blades that lean out over both wings
        for t, r, h, l in ((.30, .150, 1.95, .16), (.70, .165, 1.95, .34), (1.40, .150, 1.62, .46)): L3.append(cut(r, h, at(t, 0, .40), d*l+UP, 6, .30, int(t*31)+40+s, e=.024, glow=g3, light={i: (.56, .80) for i in (0, 1, 3, 4)}, star_=.4))
    base = join(fix, "Trough"); wing = join(W+[g[0].obj(HALO), g[1].obj(CORE)], "Wings"); pivot(wing, (0, .1, .40)); hang(wing, OB("Head")); lv = OB("Lv2"); w2 = join(L2+[g2[0].obj(HALO), g2[1].obj(CORE)], "Lv2Wings"); hang(w2, lv)
    l3 = empty("Lv3"); w3 = join(L3+[g3[0].obj(HALO), g3[1].obj(CORE)], "Lv3Fan"); pivot(w3, (0, .1, .40)); parent(w3, l3); S = []
    for q in range(6): S.append(place(gem(.075, .30, sides=4, kind=CORE), hx(.98, 60*q+30))); S.append(at_ang(cprism2([(-.05, 0), (.05, 0), (.03, .10), (0, .26), (-.03, .10)], .04, "e7b13a", .008, kind="metal"), .93, 60*q, .0))
    r3 = place(join([torus(.93, .034, color="f4c04a", seg=30, sides=6)]+S, "Lv3Ring"), (0, .43, 1.30)); pivot(r3, (0, .43, 1.30)); parent(r3, l3)
    puls = {"scale": [(0, 1), (.08, (.97, .97, .93)), (.20, (1.05, 1.05, 1.13)), (.38, (.99, .99, .98)), (.6, 1)]}; T = 8.0
    add_clip("fire", .6, {wing: puls, w3: puls, r3: {"scale": [(0, 1), (.08, .86), (.2, 1.22), (.6, 1)], "rot": [(0, (0,0,0)), (.6, (0,0,120))]}}); add_clip("idle", T, {r3: {"rot": [(0, (0,0,0)), (T/2, (0,0,180)), (T, (0,0,360))], "loc": [(T*q/8, (0, 0, .05*math.sin(2*math.pi*q/8))) for q in range(9)]}})
    done("frost", [("", 0, 52, None, 0), ("_side", 40, 30, None, 0), ("_f", 180, 35, None, 0)])
# ================================================================ smaller helpers of the four below
def drop_islands(o, test):
    """Takes loose pieces out of a joined mesh (stones that now lie under the paving): test(lowest corner, highest corner) in the mesh's own measures."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); seen = set(); gone = []
    for v in bm.verts:
        if v.index in seen: continue
        st, L = [v], []; seen.add(v.index)
        while st:
            u = st.pop(); L.append(u)
            for e in u.link_edges:
                w = e.other_vert(u)
                if w.index not in seen: seen.add(w.index); st.append(w)
        lo, hi = (V([f(u.co[i] for u in L) for i in range(3)]) for f in (min, max))
        if test(lo, hi): gone += L
    bmesh.ops.delete(bm, geom=gone, context="VERTS"); bm.to_mesh(o.data); bm.free(); return o
def inlay(O, d, z, w=.05, c="royal", gold=True):
    """A band of blue stone let into a floor, d inside an outline, between two thin gold lines."""
    mb, g = MB(), MB(); R = rng(int(d*100)+len(O))
    for x0, x1, m, cc, h in ((d, d+w, mb, c, 0), (d-.014, d+.004, g, GOLD, .003), (d+w-.004, d+w+.014, g, GOLD, .003)):
        A, B = offset(O, x0), offset(O, x1)
        for i in range(len(O)): j = (i+1) % len(O); k = tone(cc, .12, .4, R); m.face([V((*p, z+h)) for p in (A[i], A[j], B[j], B[i])], [mul(k, .92), mul(k, .92), mul(k, 1.1), mul(k, 1.1)], UP)
    return join([mb.obj(), g.obj("metal")], "inlay")
def bowl(at, r=.30, s=1.0, metal="gold"):
    """A broad fire bowl on a short foot, coals in it."""
    o = [lathe([(.16*r/.3, 0), (.09*r/.3, .05), (.10*r/.3, .09), (r*.86, .19), (r, .27), (r*.97, .30), (r*.86, .30), (r*.80, .25), (0, .22)], color=lambda p, n: mix(mul(metal, .95), "ffe08a", .35) if n.z > .5 and p.z > .28 else mul(metal, .8+.2*n.z), sides=12, bevel=0, kind="metal")]; mb = MB(); R = rng(5)
    for q in range(8): a = 45*q+R.uniform(-9, 9); o.append(ball(.075*r/.3, hx(r*.52, a, .265), "2a1a16", (1, 1, .7), 1, .2, q))
    return [place(x, at, scale=s) for x in o]
def blaze(r, h, seed=1, tall=1.0):
    """A fire that stands: dark red outside, yellow heart. Base at the origin."""
    return join([EP.flame(V((.0, 0, 0)), (.05, 0, 1), r, h*tall, .14, "glow_ember", 7, seed), EP.flame(V((r*.35, -r*.2, 0)), (.25, -.1, 1), r*.62, h*.70, .2, "glow_fire", 6, seed+1), EP.flame(V((-r*.35, r*.1, 0)), (-.25, .1, 1), r*.62, h*.78, .2, "glow_fire", 6, seed+2), EP.flame(V((0, -r*.3, .02)), (0, -.12, 1), r*.42, h*.55, .1, "glow_eye", 6, seed+3)], "blaze")
def flicker(T, seed=0, k=1.0): return {"scale": [(T*q/12, (1+.07*k*math.sin(q*2.1+seed), 1+.07*k*math.cos(q*1.7+seed), 1+.15*k*math.sin(q*2.62+seed))) if 0 < q < 12 else (T*q/12, (1, 1, 1)) for q in range(13)]}
def panel(at, ang, i, w=.17, h=.26):
    """A plate of blue enamel in a gold frame with a rune of light in it, on a wall that looks to `ang`."""
    mb, g, m = MB(), MB(), MB(); F = lambda x, y, d: V((x, d, y)); mb.face((F(-w/2, 0, .008), F(w/2, 0, .008), F(w/2, h, .008), F(-w/2, h, .008)), [mul("royal", .75)]*2+[mul("royal", 1.15)]*2, (0, 1, 0)); e = .022
    for a, b, c, d in ((-w/2-e, -e, w/2+e, 0), (-w/2-e, h, w/2+e, h+e), (-w/2-e, 0, -w/2, h), (w/2, 0, w/2+e, h)): m.face((F(a, b, .020), F(c, b, .020), F(c, d, .020), F(a, d, .020)), GOLD, (0, 1, 0))
    m.face((F(-w/2-e, h+e, .020), F(w/2+e, h+e, .020), F(w/2+e, h+e, -.02), F(-w/2-e, h+e, -.02)), "f8cf66", UP); EP.rune(g, lambda x, y, o=0: F(-x, h/2+y, .014+o), i, h*.70, .036); return place(join([mb.obj(), m.obj("metal"), g.obj("glow_magic")], "panel"), at, (0, 0, ang-90))
# ================================================================ KNIGHT: rhombus
def knight():
    """The marble giant stands on a dais as wide as the whole rhombus; on its two far points burn the fires of his oath. His blade comes down on the hexagon before him. Level 3: the blade itself burns, blue and white."""
    old("knight"); k = 1.5; b = big(k, (0, 0, .03)); drop_islands(OB("Base"), lambda lo, hi: hi.z < .172); foot = pave("rhombus", hide=lambda x, y: abs(y) < 1.12 and abs(x) < 1.75); P = [e[0] for e in rim("rhombus")]; zt = .31
    dais = [terrace("rhombus", .33, TOP-.03, zt, 4, "f3ede1", hide=lambda x, y: math.hypot(x, y) < .92), inlay(offset(P, .33), .255, zt+.004, .055)]; sk = Skin(dais[:1])
    dais += [moss(sk, sk.at(a, .24), .28, .09, a, 4) for a in (252, 322)]+[crack(sk, sk.on(-.42, -.95), (.7, .3, 0), .3, .014, 4, False)]; F = []
    for s in (-1, 1):
        x = s*1.70; dais += [place(poly_wall(.40, .355, zt-.02, .56, 1, 1, seed=5+s, depth=.03, bevel=.02, **CREAM), (x, 0, 0)), place(ring_stones(.31, .54, .065, 6, .10, "f3ede1", 7+s, 6, .3), (x, 0, 0)), place(lathe([(.36, .58), (.36, .607)], color="e9e2d6", sides=6, bevel=0), (x, 0, 0))]+bowl((x, 0, .60), .33)
        for q in range(6): dais.append(place(at_ang(star(.07, .025, .02), .335, 60*q+30, .43), (x, 0, 0))) if q % 3 != (1 if s > 0 else 2) else None
        f = blaze(.21, .66, 3+s); place(f, (x, 0, .86)); f.name = "OathFire%d" % (s > 0); pivot(f, (x, 0, .86)); F.append(f)
    for y in (-1.16, 1.16): dais.append(place(star(.17, .06, .02, 4, R2=.13), (0, y, zt+.012), (90, 0, 0)))
    base = join(dais, "Dais")
    # level 3: a second, burning blade round the first one
    ax, ed, hand = V((.20, -.12, 1)).normalized(), V((1, .35, 0)).normalized(), V((.69, .14, 1.93)); ed = (ed-ax*ed.dot(ax)).normalized(); nn = ax.cross(ed); mbs = {"glow_mana": MB(), "glow_magic": MB(), "glow_frost": MB()}
    for kind, w, l0, l1, t, lick in (("glow_mana", .235, .20, 1.62, .030, .075), ("glow_magic", .170, .22, 1.56, .052, .05), ("glow_frost", .070, .24, 1.50, .070, .0)):
        m = mbs[kind]; N = 9
        for sg in (-1, 1):
            Z = [l0+(l1-l0)*i/N for i in range(N+1)]; W = [w*(1-.32*i/N)+(lick if i % 2 else -lick*.3)*(1-.4*i/N) if 0 < i < N else (w*.55 if i == 0 else 0) for i in range(N+1)]; up_ = [.055*(i % 2) if 0 < i < N else 0 for i in range(N+1)]
            for i in range(N):
                a, c = hand+ax*Z[i], hand+ax*Z[i+1]; e0, e1 = hand+ax*(Z[i]+up_[i])+ed*sg*W[i], hand+ax*(Z[i+1]+up_[i+1])+ed*sg*W[i+1]
                for q in (-1, 1): m.face((a+nn*t*q, c+nn*t*q*(i < N-1), e1, e0), "ice", nn*q+ed*sg*.2)
    from statues_parts import cprism2, turn
    l3 = join([m.obj(n_) for n_, m in mbs.items()]+[turn(cprism2([(-.44, .24), (-.40, .10), (-.20, .055), (0, .03), (.20, .055), (.40, .10), (.44, .24), (.33, .17), (.18, .20), (0, .235), (-.18, .20), (-.33, .17)], .13, "ffc93a", .016, kind="metal"), hand, ax, nn)], "Lv3"); l3.data.transform(b.matrix_world); hang(l3, OB("Sword"))
    T = 4.0; add_clip("idle", T, {f: flicker(T, i) for i, f in enumerate(F)}); add_clip("fire", 1.0, {f: {"scale": [(0, 1), (.27, (.9, .9, .8)), (.47, (1.3, 1.3, 1.55)), (.7, 1.1), (1.0, 1)]} for f in F})
    done("knight", [("", 0, 52, None, 0), ("_f1", 215, 40, "fire", .4667), ("_f2", 250, 35, "fire", .6333)])
# ================================================================ SPIRE: propeller
def spire():
    """The white needle in the middle; three arches leap from it to three rune stones, one in every arm, each with a floating stone of light."""
    old("spire"); k = 1.3; b = big(k, (0, 0, .0)); drop_islands(OB("Base"), lambda lo, hi: hi.z < .106 or lo.z < .10 and math.hypot(lo.x+hi.x, lo.y+hi.y)/2 > .70); foot = pave("propeller", hide=lambda x, y: math.hypot(x, y) < .72); B = []; L2 = []; l3 = empty("Lv3"); idle, fire = {}, {}; T = 4.0
    for q, a in enumerate((270+180, 210, 330)):
        a %= 360; u = V((*pol(1, a), 0)); at = u*1.70; R_ = lambda o: place(o, rot=(0, 0, a-90))          # built along +Y, then turned
        P = [place(poly_wall(.50, .47, TOP-.03, .30, 1, 1, seed=3+q, depth=.03, bevel=.02, **CREAM), (0, 1.70, 0)), place(ring_stones(.41, .285, .06, 6, .085, "f3ede1", 5+q, 6, .3), (0, 1.70, 0)), place(lathe([(.44, .30), (.44, .344)], color="e9e2d6", sides=6, bevel=0), (0, 1.70, 0))]
        P += [hewn(.46, .46, .42, (0, 1.70, .34), "f7f2e8", taper=.90, ch=.03, rough=.03, seed=11+q), hewn(.47, .47, .07, (0, 1.70, .75), "gold", ch=.018, rough=.015, seed=q, kind="metal"), hewn(.40, .40, .22, (0, 1.70, .815), "f3ede1", taper=.92, ch=.025, rough=.03, seed=21+q), hewn(.44, .44, .06, (0, 1.70, 1.03), "gold", ch=.018, rough=.015, seed=q+4, kind="metal")]
        for v in range(4): P.append(place(tube([(0, .17, 0), (0, .215, .10), (0, .17, .22), (0, .09, .30)], [.034, .036, .028, 0], "gold", 5, "metal"), (0, 1.70, 1.08), (0, 0, 90*v+45)))
        A = [(1.56-1.18*(1-math.cos(math.radians(t))), .70+.60*math.sin(math.radians(t))) for t in range(0, 91, 15)]
        for i, ((y0, z0), (y1, z1)) in enumerate(zip(A, A[1:])): d = V((0, y1-y0, z1-z0)); P.append(along(hewn(.19, .19-.008*i, d.length+.02, (0, 0, 0), "f7f2e8" if i % 2 else "efe8da", ch=.018, rough=.035, seed=31+i+7*q), V((0, y0, z0)), d, V((0, .3, 1))))
        P.append(tube([V((0, y+.02+.075*(1-i/6), z+.115)) for i, (y, z) in enumerate(A)], [.022]*7, "gold", 5, "metal"))
        P = [R_(o) for o in P]
        for v in range(4): P.append(panel(at+V((*pol(.222, a+90*v), .39)), a+90*v, q*4+v+1, .17, .27)) if v != 2 else None
        B += P; c = EP.cut_crystal(.155, .44, .28, 6, 7+q); c.name = "Rune%d" % q; o_ = at+UP*1.62; c.location = o_; idle[c] = {"rot": [(T*i/8, (0, 0, 120*i/8)) for i in range(9)], "loc": [(T*i/8, (0, 0, .05*math.sin(2*math.pi*i/8+q*2.1))) for i in range(9)]}
        fire[c] = {"scale": [(0, 1), (.07, (1.45, 1.45, 1.6)), (.2, (.86, .86, .9)), (.34, 1.06), (.5, 1)], "rot": [(0, (0,0,0)), (.5, (0,0,240))]}
        L2 += [place(torus(.235, .026, (0, 0, 0), "gold", (12, 0, 0), 18, 6), o_)]+[place(at_ang(crest(.40, .05, .13, 3), .225, 90*v+a, 1.03), at) for v in range(4)]
        g3 = [place(EP.cut_crystal(.10, .62, .16, 6, 9+v), hx(.40, a+120*v+60, 0), (0, 0, 40*v)) for v in range(3)]+[torus(.40, .030, (0, 0, 0), "f4c04a", seg=22, sides=6)]; o = join(g3, "Lv3Stones%d" % q); o.location = at+UP*1.62; parent(o, l3); idle[o] = {"rot": [(T*i/8, (0, 0, -120*i/8)) for i in range(9)], "loc": [(T*i/8, (0, 0, .05*math.sin(2*math.pi*i/8+q*2.1))) for i in range(9)]}; fire[o] = {"scale": [(0, 1), (.09, 1.3), (.5, 1)], "rot": [(0, (0,0,0)), (.5, (0,0,-120))]}
    base = join(B, "Arches"); hang(join(L2, "Lv2Rings"), OB("Lv2"))
    ring = [torus(1.05, .045, (0, 0, 0), "gold", (0, 0, 0), 42, 6)]          # level 3: a great ring of runes turns round the needle
    for v in range(6): d = V((*pol(1.05, 60*v), 0)); ring += [place(EP.cut_crystal(.085, .27, .20, 6, 5+v), d), aim(lathe([(.085, -.05), (.085, .05)], color="gold", sides=6, bevel=0, kind="metal"), d, V((-d.y, d.x, 0)))]
    rg = join(ring, "Lv3Ring"); rg.location = (0, 0, 2.62); parent(rg, l3); sway = lambda i, st, dg: (dg*math.cos(2*math.pi*i/8), dg*math.sin(2*math.pi*i/8), st*i/8); idle[rg] = {"rot": [(T*i/8, sway(i, 60, 9)) for i in range(9)]}; fire[rg] = {"rot": [(0, (9, 0, 0)), (.12, (-16, 0, 100)), (.3, (12, 0, 200)), (.5, (9, 0, 240))], "scale": [(0, 1), (.09, 1.15), (.5, 1)]}
    add_clip("idle", T, idle); add_clip("fire", .5, fire)
    for o in idle:
        for tr in o.animation_data.nla_tracks:
            if tr.name == "idle": _old["linear"](tr.strips[0].action, "rotation_euler")
    EP.gild(); done("spire", [("", 0, 52, None, 0), ("_f1", 25, 40, "fire", .0667)])
# ================================================================ CANNON: zigzag
def cannon():
    """A bent rampart runs through all four hexagons and carries the roaring bear on a round platform in its middle. Level 3: a channel of fire feeds him from both ends."""
    old("cannon"); k, zt = 1.24, .58; zp = zt+.13; b = big(k, (0, 0, zp-.105*k)); drop_islands(OB("Base"), lambda lo, hi: hi.z < .106 or lo.z < .10 and math.hypot(lo.x+hi.x, lo.y+hi.y)/2 > .70); C = shapes.centres("zigzag"); C = sorted(C); P = [e[0] for e in rim("zigzag")]; foot = pave("zigzag", hide=lambda x, y: True)
    W = [coping(offset(P, .285), .30, TOP-.03, .34, "f7f2e8", 3, .46, bevel=.022), terrace("zigzag", .325, .335, zt+.02, 6, "f3ede1", hide=lambda x, y: math.hypot(x, y) < .84)]
    I = offset(P, .345); mb = MB()
    for a, c in zip(I, I[1:]+I[:1]): mb.face((V((*a, .05)), V((*c, .05)), V((*c, zt-.02)), V((*a, zt-.02))), joint("f7f2e8"), V((c[1]-a[1], a[0]-c[0], 0)))          # what one sees in the joints
    W.append(mb.obj()); O = offset(P, .375); sk = Skin(W[:2])
    # teeth on every side that looks to the front, a plain edge behind
    for i in range(len(O)):
        a, c = V((*O[i], 0)), V((*O[(i+1) % len(O)], 0)); d = (c-a).normalized(); n = V((d.y, -d.x, 0)); l = (c-a).length
        if n.y < .4: continue
        m = max(1, round(l/.34))
        for j in range(m):
            q = a+d*l*(j+.5)/m
            if math.hypot(q.x, q.y) > 1.02: W.append(place(merlon(.20, .13, .20, "f7f2e8", i*7+j), q+UP*(zt+.015), (0, 0, math.degrees(math.atan2(n.y, n.x))-90)))
    # the round platform: a drum that swells out over the two notches of the wall on corbels
    W += [round_wall(.58, .86, TOP, zt-.02, 2, 10, 9, 0, **CREAM), ring_stones(.80, zt-.03, .165, 13, .16, "f3ede1", 11, 0, .35), lathe([(.84, zt+.02), (.84, zp-.012)], color="e9e2d6", sides=20, bevel=0)]
    for a in (60, 240, 30, 90, 210, 270): W.append(at_ang(corbel(.24, .30, .11, "marble", False, a), .72, a, zt-.03))
    # a round bastion at each end: it closes the wall and holds the fire of level 3
    for s in (-1, 1): p = V((s*2.25, s*.433, 0)); W += [place(o, p) for o in (round_wall(.36, .33, zt, zt+.20, 1, 7, 13+s, .03, **CREAM), ring_stones(.29, zt+.185, .06, 8, .085, "f3ede1", 15+s), lathe([(.33, zt+.2), (.33, zt+.238)], color="e9e2d6", sides=12, bevel=0), place(star(.20, .075, .03, 4, R2=.15), (0, 0, zt+.245), (90, 0, 0)))]
    W += [moss(sk, sk.at(a, z, c), w, .10, a, 4) for a, z, w, c in ((262, .33, .34, (-1.6, -.1)), (283, .33, .30, (1.0, -.4)), (240, .33, .26, (-2.2, -.4)))]+[ivy(sk, [(268, .14), (274, .30), (262, .50)], 22, .05, .05, 4, at=(1.9, .3))]
    for x, y, a in ((.75, -.433, 270), (-2.25, -.433, 270), (2.25, .433, 270)): h_ = sk.at(a, .40, (x, y)); W.append(place(cloth(.30, .26, point=.07, seed=int(x*9)), h_[0]+h_[1]*.02+UP*.15, (0, 0, a-90)))
    join(W, "Rampart")
    # level 3: the channel of fire along the wall's top and a bowl at each end
    l3 = empty("Lv3"); mt, em, fi = MB(), MB(), MB(); idle, fire, licks = {}, {}, []; T = 3.0; Z = zt+.036
    for s in (-1, 1):
        A, M, E = V((s*1.98, s*.277, Z)), V((s*.75, -s*.433, Z)), V((s*.62, -s*.20, Z)); Q = [A, V((s*.98, -s*.30, Z)), V((s*.80, -s*.18, Z))]
        for p, q in zip(Q, Q[1:]):
            d = (q-p).normalized(); n = V((-d.y, d.x, 0))
            for w0, w1, m, c, h in ((-.135, -.085, mt, "f8c43a", .035), (.085, .135, mt, "f8c43a", .035), (-.088, .088, em, "ice", .012), (-.040, .040, fi, "ice", .018)):
                m.face((p+n*w0+UP*h, q+n*w0+UP*h, q+n*w1+UP*h, p+n*w1+UP*h), c, UP)
                if m is mt: m.face((p+n*w0, q+n*w0, q+n*w0+UP*h, p+n*w0+UP*h), "b07f22", -n); m.face((p+n*w1, q+n*w1, q+n*w1+UP*h, p+n*w1+UP*h), "b07f22", n)
        e = V((s*2.25, s*.433, zt+.25)); bw = join(bowl(e, .36), "Lv3Bowl%d" % (s > 0)); parent(bw, l3); f = blaze(.24, .80, 5+s); place(f, e+UP*.27); pivot(f, e+UP*.27); f.name = "Lv3Fire%d" % (s > 0); parent(f, l3); idle[f] = flicker(T, s); fire[f] = {"scale": [(0, 1), (.0667, (1.4, 1.4, 1.7)), (.28, (.8, .8, .7)), (.7, 1)]}
        for t in (.25, .55, .85): licks.append(place(blaze(.075, .24, int(t*20)+s), A.lerp(Q[1], t)+UP*.02))
    lk = join(licks, "Lv3Licks"); pivot(lk, (0, 0, Z)); parent(lk, l3); idle[lk] = {"scale": [(T*q/12, (1, 1, 1+(.28*math.sin(q*2.1) if 0 < q < 12 else 0))) for q in range(13)]}; fire[lk] = {"scale": [(0, 1), (.0667, (1, 1, 2.2)), (.28, (1, 1, .5)), (.7, 1)]}
    parent(join([mt.obj("metal"), em.obj("glow_ember"), fi.obj("glow_fire")], "Lv3Channel"), l3); add_clip("idle", T, idle); add_clip("fire", .7, fire)
    EP.gild(); done("cannon", [("", 0, 52, None, 0), ("_f1", 60, 24, "fire", .0667), ("_f", 180, 40, None, 0)])
# ================================================================ TREBUCHET: hook
def spar(p0, p1, w0, w1, c="8a5a30", up=UP, seed=1, cuts=2):
    """A timber that grows thinner toward p1."""
    p0, p1 = V(p0), V(p1); L = (p1-p0).length; o = beam((0, 0, 0), (0, 0, L), w0, None, c, V((0, 1, 0)), cuts, True, seed)
    for v in o.data.vertices: f = 1+(w1/w0-1)*max(0, min(1, v.co.z/L)); v.co.x *= f; v.co.y *= f
    return along(o, p0, p1-p0, up)
def boulder(r, seed=1, detail=2, c="a39c98"):
    """A boulder knocked roughly round: broad planes, light above, dark below, every plane its own shade."""
    o = ball(r, (0, 0, 0), c, (1, 1, .94), detail, .34, seed); m = o.modifiers.new("p", "DECIMATE"); m.decimate_type = "DISSOLVE"; m.angle_limit = math.radians(17 if detail > 1 else 5); apply_mods(o); R = rng(seed); la = o.data.color_attributes["Col"].data
    for p in o.data.polygons:
        p.use_smooth = False; q = mul(stone_color(c, R), .92+.22*p.normal.z)
        for i in p.loop_indices: la[i].color = (*q, 1)
    return o
def track(keys, n):
    """Key points [(second, value), ...] -> a value for every frame 0..n, without overshooting (Fritsch and Carlson)."""
    X, Y = [k[0]*FPS for k in keys], [k[1] for k in keys]; D = [(b-a)/(q-p) for a, b, p, q in zip(Y, Y[1:], X, X[1:])]; M = [0]+[0 if a*b <= 0 else 2*a*b/(a+b) for a, b in zip(D, D[1:])]+[0]; out = []
    for f in range(n+1):
        i = max(0, min(len(D)-1, next((j-1 for j, x in enumerate(X) if x > f), len(D)-1))); h = X[i+1]-X[i]; t = max(0, min(1, (f-X[i])/h)); out.append(Y[i]*(1+2*t)*(1-t)**2+h*M[i]*t*(1-t)**2+Y[i+1]*t*t*(3-2*t)+h*M[i+1]*t*t*(t-1))
    return out
def trebuchet():
    """A counterweight trebuchet: the tall oak frame stands along the row, a great box of stone hangs at the front end of its long arm. The weight drops, the arm swings over, the sling lets the boulder go at .35 s. In the fourth hexagon lies the stone store; its crane swings the next boulder over to the sling.
    Level 2: royal cloth and gold on the frame. Level 3: two treadwheels as tall as a house draw the arm down, and the weight wears a crown."""
    foot = pave("hook"); X0 = -.375; ax = V((X0, .65, 2.42)); L1, L2_, SL = 2.95, .95, 1.12; A0 = 223.6; OAK, DK = "bb8149", "926339"; up = lambda a, l: V((0, math.cos(math.radians(a))*l, math.sin(math.radians(a))*l)); z0 = TOP+.10; F = []; sd = lambda s, x: X0+s*x
    # ---- sills: two long sleds on blocks of stone, three broad cross timbers, one in the middle of each hexagon
    for y in (2.38, .65, -1.08):
        F.append(beam((X0-.80, y, z0+.13), (X0+.80, y, z0+.13), .17, .15, DK, UP, 1, True, int(y*9)+30))
        for s in (-1, 1): F.append(hewn(.26, .30, .13, (sd(s, .70), y, TOP-.02), "f7f2e8", ch=.02, rough=.04, seed=int(y*7+s)+20))
    for s in (-1, 1):
        x = sd(s, .42); F.append(beam((x, -1.72, z0+.02), (x, 3.04, z0+.02), .15, .16, OAK, UP, 3, True, 3+s)); F += [strap((x, y, z0+.02), (0, 1, 0), .15, .16, .05) for y in (-1.45, 1.55, 2.80)]
        # ---- the trestle: two leaning legs, a king post, a tie, struts out to the cross timbers
        top = V((sd(s, .40), .65, ax.z)); F += [spar((sd(s, .44), .65+q*1.30, z0+.08), top+V((0, q*.05, .02)), .17, .135, OAK, V((1, 0, 0)), 7+q+3*s) for q in (-1, 1)]+[beam((sd(s, .41), .65, z0+.08), top-UP*.02, .13, .13, DK, V((1, 0, 0)), 1, False, 5+s)]
        F += [beam((sd(s, .43), .65-.86, 1.02), (sd(s, .43), .65+.86, 1.02), .11, .12, DK, UP, 1, True, 11+s)]+[spar((sd(s, .82), .65+q*.03, z0+.18), (sd(s, .47), .65+q*.46, 1.46), .11, .09, DK, V((0, 1, 0)), 13+s+q, 1) for q in (-1, 1)]
        for q in (-1, 1): F.append(spar((sd(s, .74), .65+q*1.73, z0+.18), (sd(s, .47), .65+q*.74, 1.22), .11, .09, DK, V((0, 0, 1)), 15+s+q, 1))
        F += [lash((sd(s, .43), .65+q*.74, 1.12), V((0, -q*1.25, 2.1)), .082, 3, .022, 8, True) for q in (-1, 1)]
        F += [box((.17, .30, .26), (sd(s, .40), .65, ax.z-.13), DK, bevel=.03), lathe([(.13, -.03), (.15, .0), (.15, .03), (.10, .06), (0, .07)], (sd(s, .49), .65, ax.z), lambda p, n: mul("gold", 1.1 if n.z > .3 else .85), 10, (0, 90*s, 0), 0, "metal")]
    F += [beam((X0-.42, y, 1.02), (X0+.42, y, 1.02), .10, .10, DK, UP, 1, False, 40+int(y)) for y in (.65-.86,)]
    F.append(lathe([(.075, -.52), (.075, .52)], tuple(ax), "687084", 10, (0, 90, 0), 0, "metal"))
    # ---- the trough the boulder lies in, and the winch behind it
    for i in range(3): F.append(place(plank(2.3, .17, .035, "a5713f", 1, 3, 21+i), (X0+(i-1)*.18, -.62, z0+.02), (0, 0, 90)))
    wy = -1.60; F += [lathe([(.10, -.40), (.10, .40)], (X0, wy, .66), lambda p, n: tone(OAK, .1), 10, (0, 90, 0), 0)]+[beam((sd(s, .42), wy, z0+.05), (sd(s, .42), wy, .80), .12, .14, DK, V((0, 1, 0)), 1, True, 50+s) for s in (-1, 1)]+[lathe([(.115, x), (.13, x+.03), (.13, x+.05), (.115, x+.08)], (X0, wy, .66), "687084", 10, (0, 90, 0), 0, "metal") for x in (-.32, .24)]
    for s in (-1, 1):
        for q in range(4): a = 90*q+20+45*(s > 0); d = up(a, 1); F.append(beam(V((sd(s, .53), wy, .66))-d*.02, V((sd(s, .53), wy, .66))+d*.34, .045, .045, "c0905a", V((1, 0, 0)), 0, False, 60+q))
    F += [lash((X0, wy, .66), (1, 0, 0), .102, 5, .03, 9)]
    # ---- the store: a pen of stone open toward the sling, boulders in it, a crane on the border between the two hexagons
    C = V((1.125, -1.95, 0)); pen = offset([(C.x+pol(.80, 60*i)[0], C.y+pol(.80, 60*i)[1]) for i in range(6)], 0); F += [coping(pen, .17, TOP-.02, .40, "f7f2e8", 8, .40, bevel=.022, skip=lambda m: (m-C).x < -.15 and (m-C).y > -.10), coping(offset(pen, .02), .13, .40, .55, "f3ede1", 12, .36, bevel=.02, skip=lambda m: (m-C).x < .10 and (m-C).y > -.45)]
    for i, (x, y, z, r) in enumerate(((.18, .22, .26, .27), (.34, -.24, .25, .26), (-.10, -.34, .24, .25), (-.22, .12, .21, .21), (.13, -.08, .60, .25))): o = boulder(r, 3+i, 1); F.append(place(o, C+V((x, y, TOP+z-.02)), (17*i, 31*i, 50*i)))
    pc = V((.42, -1.42, 0)); F += [place(ring_stones(.14, TOP-.03, .13, 7, .10, "f3ede1", 4), pc), beam(pc+UP*.12, pc+UP*1.42, .17, .17, OAK, V((1, 0, 0)), 2, False, 71), place(hoop(.115, .30, .05, 8, 0, "687084"), pc), place(hoop(.115, 1.20, .05, 8, 0, "687084"), pc)]
    static = join([o for o in F if o], "Frame"); sk = Skin([static])
    # ---- the arm, at rest: drawn down at the back, the weight high in front. It turns about the axle
    d = up(A0, 1); n = up(A0-90, 1); tip, hi = ax+d*L1, ax-d*L2_; A = [spar(ax-d*1.10, tip, .27, .115, "c08a50", V((1, 0, 0)), 81, 4)]
    w_ = lambda t: .27+(.115-.27)*(t+1.10)/(L1+1.10)
    A += [strap(ax+d*t, d, w_(t), None, .055, "687084", V((1, 0, 0))) for t in (-.62, .42, 1.7, 2.6)]+[lash(ax+d*t, d, w_(t)*.52, 4, .028, 8, True) for t in (1.05, 2.2)]+[box((.36, .40, .34), (0, 0, -.17), DK, bevel=.03)]; A[-1].data.transform(Matrix.Translation(ax) @ Matrix.Rotation(math.radians(A0-180), 4, "X"))
    A += [tube([tip-d*.05, tip+d*.07, tip+d*.15+n*.05], [.035, .028, .012], "687084", 6, "metal"), lathe([(.06, -.36), (.06, .36)], tuple(hi), "687084", 8, (0, 90, 0), 0, "metal")]
    arm = join(A, "Arm"); pivot(arm, ax)
    # ---- the weight: an oak box as heavy as a house, blue shield with a gold star before and behind
    bz = hi.z-.20; W, D_, H_ = .62, .86, .82; B = []
    for s in (-1, 1):
        for i in range(4): B.append(place(plank(D_, H_/4-.008, .05, ("8a5a30", "96643a", "7c4f2a", "8a5a30")[i], 1, 2, 90+i+5*s), (X0+s*(W/2-.05), hi.y, bz-H_+H_/8+i*H_/4), (90, 0, 90*s)))
        for i in range(4): B.append(place(plank(W-.02, H_/4-.008, .05, ("7c4f2a", "8a5a30", "96643a", "8a5a30")[i], 1, 2, 120+i+5*s), (X0, hi.y+s*(D_/2-.05), bz-H_+H_/8+i*H_/4), (90, 0, 90+90*s)))
        B += [beam((X0+s*(W/2-.03), hi.y+q*(D_/2-.03), bz-H_-.03), (X0+s*(W/2-.03), hi.y+q*(D_/2-.03), bz+.03), .11, .11, DK, V((1, 0, 0)), 0, False, 130+q+s) for q in (-1, 1)]+[beam((X0+s*.24, hi.y, bz-.06), (X0+s*.24, hi.y, hi.z+.06), .075, .13, "687084", V((1, 0, 0)), 0, False, 5)]
        sh = [prism([(-.20, .22), (.20, .22), (.21, -.02), (.13, -.18), (0, -.28), (-.13, -.18), (-.21, -.02)], .05, color="gold", bevel=.01, kind="metal"), place(prism([(-.165, .185), (.165, .185), (.17, -.01), (.105, -.15), (0, -.235), (-.105, -.15), (-.17, -.01)], .05, color="royal", bevel=.008), (0, .012, 0)), place(star(.14, .05, .03, R2=.11), (0, .040, .0))]; B += [place(o, (X0, hi.y+s*(D_/2+.02), bz-H_*.47), (0, 0, 90-90*s)) for o in sh]
        B += [place(place(prism([(-.20, .22), (.20, .22), (.21, -.02), (.13, -.18), (0, -.28), (-.13, -.18), (-.21, -.02)], .05, color="royal", bevel=.01), (0, 0, 0)), (X0+s*(W/2+.02), hi.y, bz-H_*.47), (0, 0, -90*s)), place(star(.16, .055, .035, R2=.12), (X0+s*(W/2+.048), hi.y, bz-H_*.45), (0, 0, -90*s))]
    for z in (bz-H_+.07, bz-.13): B += [b_ for s in (-1, 1) for b_ in (box((W+.03, .02, .07), (X0, hi.y+s*(D_/2+.004), z), "687084", bevel=0, kind="metal"), box((.02, D_+.03, .07), (X0+s*(W/2+.004), hi.y, z), "687084", bevel=0, kind="metal"))]
    B.append(box((W-.08, D_-.08, .02), (X0, hi.y, bz-.10), "4a4340", bevel=0)); R = rng(3)
    for i in range(7): B.append(place(boulder(R.uniform(.13, .17), 30+i, 1), (X0+(-.15, .15, 0, -.16, .15, .02, 0)[i], hi.y+(-.28, -.24, -.05, .12, .10, .29, .0)[i], bz-.03+(.09 if i == 6 else 0)), (40*i, 0, 70*i)))
    wt = join(B, "Weight"); pivot(wt, hi); parent(wt, arm)
    # ---- the sling with its boulder, laid forward in the trough
    e = tip+d*.10; sl = []; r_ = .27; pz = V((X0, e.y+SL, z0+.055+r_*.94)); q_ = pz-e
    for s in (-1, 1): sl.append(rope(e+V((s*.02, 0, 0)), pz+V((s*(r_+.0), -.10, -.02)), .05, .018, 7))
    mb = MB(); N = 6
    for i in range(N):          # a leather cradle under it
        a, c_ = math.pi*(1.0+i/N), math.pi*(1.0+(i+1)/N); f = lambda t, y, k=1.0: pz+V((math.cos(t)*(r_+.015)*k, y, math.sin(t)*(r_*.94+.015)*k)); mb.face((f(a, -.15), f(c_, -.15), f(c_, .15), f(a, .15)), tone("7a4f30", .1), (math.cos((a+c_)/2), 0, math.sin((a+c_)/2))); mb.face((f(a, -.15, .97), f(c_, -.15, .97), f(c_, .15, .97), f(a, .15, .97)), tone("543420", .1), (-math.cos((a+c_)/2), 0, -math.sin((a+c_)/2)))
    sling = join(sl+[mb.obj()], "Sling"); pivot(sling, e); parent(sling, arm); load = place(boulder(r_, 2), pz); load.name = "Load"; pivot(load, pz); parent(load, sling)
    # ---- the crane
    J = [beam((0, -.30, 1.50), (0, 1.30, 1.62), .13, .13, DK, UP, 2, True, 141), spar((0, .06, 1.00), (0, .72, 1.52), .10, .085, OAK, V((1, 0, 0)), 143, 1), lathe([(.12, 1.38), (.14, 1.42), (.14, 1.46), (.08, 1.50)], color="687084", sides=8, bevel=0, kind="metal"), place(lathe([(.075, -.05), (.05, -.02), (.05, .02), (.075, .05)], color="687084", sides=10, bevel=0, kind="metal"), (0, 1.27, 1.54), (0, 90, 0)), hewn(.20, .20, .24, (0, -.27, 1.18), "b5b0aa", ch=.03, rough=.05, seed=5), strap((0, -.27, 1.50), (0, 1, 0), .13, .13, .06)]
    jib = place(join(J, "Crane"), pc); pivot(jib, pc); hk = pc+V((0, 1.30, 1.47)); drop = .36; bo = place(boulder(.25, 9), hk-UP*(drop+.24)); net = [tube([hk-UP*(drop+.02), hk+V((math.cos(a)*.20, math.sin(a)*.20, -drop-.12)), hk+V((math.cos(a)*.262, math.sin(a)*.262, -drop-.27)), hk+V((math.cos(a)*.13, math.sin(a)*.13, -drop-.47))], .014, "cfae72", 4) for a in (0, 2.1, 4.2)]; hoist = join([bo]+net, "Hoist"); pivot(hoist, hk-UP*drop); line = join([tube([hk+UP*.04, hk-UP*(drop+.02)], .016, "9c7a45", 5), torus(.04, .014, tuple(hk-UP*drop), "687084", (90, 0, 0), 8, 4)], "Line"); pivot(line, hk); parent(line, jib); parent(hoist, line)
    HOME, OVER = -130.0, 12.0          # the crane is modelled looking north: home is over the pile (south-east), over = beside the sling
    empty("Muzzle", (X0, .20, 6.30))
    # ---- level 2: gold caps and royal cloth on the trestle, gold round the weight
    lv = empty("Lv2"); G = []
    for s in (-1, 1):
        x = sd(s, .40); G += [hewn(.24, .38, .07, (x, .65, ax.z+.13), "gold", ch=.02, rough=.015, seed=5+s, kind="metal"), place(finial(0, 1.5), (x, .65, ax.z+.24)), place(cloth(.52, .50, point=.16, seed=3+s, back=True), (sd(s, .50), .65, 1.82), (0, 0, -90*s))]
        for y in (-1.76, 3.08): G.append(place(cap_stone(.19, .05, .20), (sd(s, .42), y-.025, z0+.02)))
        for y in (2.38, .65, -1.08): G.append(place(hewn(.05, .20, .18, (0, 0, 0), "gold", ch=.012, rough=.02, seed=3, kind="metal"), (sd(s, .82), y, z0+.04)))
    parent(join(G, "Lv2Frame"), lv); g2 = empty("Lv2Arm", ax); parent(g2, lv)
    G = [o for z in (bz-H_*.98, bz-.02) for s in (-1, 1) for o in (box((W+.07, .035, .10), (X0, hi.y+s*(D_/2+.018), z-.05), "gold", bevel=.01, kind="metal"), box((.035, D_+.07, .10), (X0+s*(W/2+.018), hi.y, z-.05), "gold", bevel=.01, kind="metal"))]+[strap(ax+d*t, d, w_(t)+.03, None, .09, "gold", V((1, 0, 0))) for t in (-.30, .75, 2.75)]
    gb = join(G[:8], "Lv2Weight"); pivot(gb, hi); ga = join(G[8:], "Lv2Bands"); pivot(ga, ax); parent(ga, g2); parent(gb, g2)
    # ---- level 3: treadwheels on both sides of the winch, a crown of gold and more stone on the weight
    l3 = empty("Lv3"); g3 = empty("Lv3Arm", ax); parent(g3, l3); wheels = []
    for s in (-1, 1):
        wh = EP.wheel(.58, .24, 8, 7+s); place(wh, scale=(s, 1, 1)); st = place(star(.24, .085, .05, 8, "gold", R2=.17), rot=(0, 0, 90)); wh = join([wh, place(st, (s*.17, 0, 0)), torus(.585, .026, (s*.10, 0, 0), "gold", (0, 90, 0), 22, 5)], "Lv3Wheel%d" % (s > 0)); wh.location = (sd(s, .63), wy+.48, .80); parent(wh, l3); wheels.append(wh)
    K = [at_ang(crest(.64 if q % 2 else .88, .07, .20, 3), (D_ if q % 2 else W)/2+.03, 90*q, 0) for q in range(4)]; K = [place(o, (X0, hi.y, bz+.01)) for o in K]
    for i in range(5): K.append(place(boulder(.17, 50+i, 1), (X0+(-.15, .15, .0, -.13, .13)[i], hi.y+(-.22, -.05, .1, .26, .27)[i], bz+.12), (40*i, 0, 70*i)))
    for s in (-1, 1): K += [place(star(.30, .10, .05, 8, "ffd24a", R2=.21), (X0, hi.y+s*(D_/2+.075), bz-H_*.45), (0, 0, 90-90*s))]
    k3 = join(K, "Lv3Weight"); pivot(k3, hi); parent(k3, g3)
    # ---- the clips. World angles of arm and sling, measured from the front, up; every frame is written, so that box and sling, which hang on the arm, keep their own way
    n_ = 96; T = n_/FPS; arm_ = track([(0, A0), (.0667, 219), (.1333, 203), (.20, 172), (.2667, 132), (.3333, 91), (.40, 68), (.50, 52), (.62, 50), (.90, 104), (1.15, 82), (1.40, 90), (1.60, 91), (2.90, A0-2), (3.05, A0), (T, A0)], n_)
    sl_ = track([(0, 360), (.0667, 350), (.1333, 318), (.20, 276), (.2667, 212), (.3333, 112), (.40, 40), (.50, -20), (.70, -118), (.95, -66), (1.2, -104), (1.5, -88), (2.45, -86), (2.75, -30), (2.95, 0), (T, 0)], n_); wt_ = track([(0, 0), (.10, 6), (.25, -10), (.40, -26), (.62, 20), (.92, -13), (1.25, 8), (1.6, -3), (2.0, 0), (T, 0)], n_)
    t_ = [f/FPS for f in range(n_+1)]; rx = lambda L: {"rot": [(t, (v, 0, 0)) for t, v in zip(t_, L)]}; ra = [a-A0 for a in arm_]; box_ = rx([w-r for w, r in zip(wt_, ra)]); cr = track([(0, HOME), (1.3, HOME), (2.25, OVER), (2.55, OVER), (3.15, HOME), (T, HOME)], n_); wind = track([(0, 0), (.0667, 0), (.5, 420), (1.5, 400), (2.95, 0), (T, 0)], n_)
    dot = lambda a, b: {"scale": [(t, 1 if a <= t < b else .001) for t in t_]}
    fire = {arm: rx(ra), g2: rx(ra), g3: rx(ra), wt: box_, gb: box_, k3: box_, sling: rx([s_-360-r for s_, r in zip(sl_, ra)]), load: {"scale": [(t, 1 if t < .334 or t > 2.62 else .001) for t in t_]}, jib: {"rot": [(t, (0, 0, v)) for t, v in zip(t_, cr)]}, hoist: {"scale": [(t, 1 if t < 2.62 else .001 if t < 2.95 else min(1, (t-2.95)/.2)) for t in t_]}, line: {"rot": [(t, (0, 5*math.sin(t*5)*min(1, max(0, t-1.3)*2)*max(0, min(1, (T-t)*2)), 0)) for t in t_]}}
    for w in wheels: fire[w] = rx(wind)
    clip("fire", T, fire); I = 4.0; clip("idle", I, {jib: {"rot": [(I*i/8, (0, 0, HOME+2.5*math.sin(2*math.pi*i/8))) for i in range(9)]}, line: {"rot": [(I*i/8, (0, 5*math.sin(2*math.pi*i/8+.8), 0)) for i in range(9)]}, wt: {"rot": [(I*i/8, (1.2*math.sin(2*math.pi*i/8), 0, 0)) for i in range(9)]}, **{o: {"rot": [(I*i/8, (1.2*math.sin(2*math.pi*i/8), 0, 0)) for i in range(9)]} for o in (gb, k3)}}, loop=True)
    jib.rotation_euler.z = math.radians(HOME); EP.gild(); bpy.context.view_layer.update(); done("trebuchet", [("", 0, 52, "idle", 0), ("_side", 90, 25, "idle", 0), ("_f1", 90, 25, "fire", .2), ("_f2", 90, 25, "fire", .3334), ("_f3", 90, 25, "fire", 1.4)])
def proj_boulder():
    """The boulder of the trebuchet in the air: broad planes whose greys differ much, two of them freshly hewn and pale, so that one sees it tumble."""
    o = boulder(.34, 9, 3); R = rng(4); la = o.data.color_attributes["Col"].data; big_ = sorted(o.data.polygons, key=lambda p: -p.area); P = [o]
    for n, p in enumerate(big_):
        for i in p.loop_indices: la[i].color = (*mul("c9bfb2", 1.0), 1) if n in (1, 4) else (*mul(la[i].color[:3], (.72, .88, 1.0, 1.12)[R.randrange(4)]), 1)
    join(P, "Boulder"); shade_scene(ao=.25, ground=False); footing.cpu(10) if "shots" in ARG else None; look("proj_boulder", [("", 230, 40, None, 0)], (300, 300)) if "shots" in ARG else None; export("towers", "proj_boulder")
# ================================================================ pictures of the finished models
def bring(name):
    """One finished tower out of its .glb -> (its root empty, its parts)."""
    had = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, "towers", name+".glb")); new = [o for o in bpy.data.objects if o not in had]; root = bpy.data.objects.new("_"+name, None); bpy.context.scene.collection.objects.link(root)
    for o in new:
        if not o.parent: o.parent = root
        if o.type == "MESH":
            for i, m in enumerate(o.data.materials): o.data.materials[i] = mat(m.name.split(".")[0])
            if o.data.color_attributes: o.data.color_attributes[0].name = "Col"
    return root, new
def board():
    """The finished tower at turns 0, 1 and 2 beside the castle, as large as the game shows it (52 degrees down, from the south)."""
    PARTS = lambda: [mat(k) for k in ["vc", "metal"]+["glow_"+g for g in GLOW]]; names = ARG["board"].split(","); lvl = int(ARG.get("level", 1)); cl, _, t = ARG.get("clip", "").partition("@"); near = "near" in ARG
    for name in names:
        reset(); PARTS(); D = {l.split('"')[1]: l.split('"shape": "')[1].split('"')[0] for l in open(os.path.join(ROOT, "game", "scripts", "data.gd"), encoding="utf-8") if l.startswith('\t"') and '"shape": "' in l}; shape = D[name]; land = []
        if not near: r, _ = bring("castle"); r.location = (-7.2, 0, 0); land.append(hexes_at("flower", (-7.2, 0), 0))
        for q in range(1 if near else 3):
            r, new = bring(name); x = 0 if near else (-2.0, 3.6, 9.6)[q]; q = int(ARG.get("turn", q)); r.location = (x, 0, 0); r.rotation_euler.z = -q*math.pi/3; land.append(hexes_at(shape, (x, 0), q))
            for o in new:
                u = o; hid = False
                while u: hid = hid or u.name.startswith("Lv2") and lvl < 2 or u.name.startswith("Lv3") and lvl < 3; u = u.parent
                o.hide_render = hid
        for o in bpy.data.objects:
            if o.animation_data:
                for tr in o.animation_data.nla_tracks: tr.mute = tr.name.split(".")[0] != (cl or "idle")
                o.animation_data.action = None
        bpy.context.scene.frame_set(int(float(t or 0)*FPS)); footing.cpu(int(ARG.get("samples", 12))); made = kit_studio(((760, 640) if near else (1500, 620))); c = bpy.data.cameras.new("c"); o = bpy.data.objects.new("_c", c); c.angle = math.radians(24 if near else 38 if False else 30); yaw = math.radians(float(ARG.get("yaw", 0))); p = math.radians(float(ARG.get("pitch", 52))); tg = V((0, 0, .9)) if near else V((1.4, .3, .8)); dist = float(ARG.get("dist", 17 if near else 41))
        o.location = tg+V((math.sin(yaw)*math.cos(p), -math.cos(yaw)*math.cos(p), math.sin(p)))*dist; o.rotation_euler = (tg-o.location).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o); bpy.context.scene.camera = o
        path = os.path.join(SHOTS, ("near_" if near else "board_")+name+ARG.get("as", "")+".png"); bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True); print("OK", path)
def kit_studio(res): return footing.kit._studio(res, False)
def hexes_at(shape, at, q): o = footing.hexes(shape); return place(o, (*at, 0), (0, 0, -60*q))
ALL = dict(frost=frost, knight=knight, spire=spire, cannon=cannon, trebuchet=trebuchet, proj_boulder=proj_boulder)
if __name__ == "__main__":
    if "board" in ARG: board()
    else:
        for n in ARG.get("only", ",".join(ALL)).split(","): RND.seed(7); reset(); ALL[n]()
