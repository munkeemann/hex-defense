"""Tier I of the Humans and the ballista: archer, pikes, mangonel, ballista and what they shoot (proj_stone, proj_bolt).   python art/build.py humans1.py [--only=pikes,ballista] [--noshots]
Contract: art/HUMANS.md. Every model lies on its own ground (art/shapes.py) at turn 0, north = +Y; `Head` looks to +Y and is what the game turns; Lv3 hangs under Lv2, so hiding Lv2 hides both.
Pictures from the game's camera, of what is in the .glb:  python art/build.py look.py (see there)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big, cpu
import units as U, engines_parts as EP, shapes
M = dict(c="f7f2e8", low="marble_shade"); OAK, OAKD, OAKL, OAKM = "84572f", "5f3d23", "b9854f", "a06e3e"; STEEL = "bcc7d6"; IVORY = lambda p, n: mul("f3ead6", 1.06 if n.z > .3 else .92 if n.z > -.3 else .72); INK = lambda p, n: mul("royal", 1.15 if n.z > .3 else .8)
def towers_py():
    """The parts of towers.py (its archer, her arrow) without building its towers."""
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "towers.py"); d = {"__name__": "towers_parts", "__file__": p}; exec(compile(open(p, encoding="utf-8").read().split("\nALL = dict(")[0], p, "exec"), d); return d
# ================================================================ people
def man(seed=1, plume=False, coat="royal", bare=False):
    """A soldier of the valley, .80 tall, feet at z=0, facing +Y: broad steel hat, blue coat with a gold hem, a blue mantle, cream skirt, belt, boots. No arms: limb() gives them. bare = a craftsman: leather cap and apron."""
    R = random.Random(seed); b = []; mb = MB(); N = 12
    H = [(.17, .162, 1, coat), (.26, .140, .7, coat), (.355, .115, .2, coat), (.46, .138, .1, coat), (.555, .136, 0, coat), (.60, .07, 0, coat)]; F = lambda i, k: 1+.12*k*(1 if i % 2 else -1)
    G = [[V((math.cos(2*math.pi*i/N)*r*F(i, k), math.sin(2*math.pi*i/N)*r*.80*F(i, k), z)) for i in range(N)] for z, r, k, _ in H]
    for j in range(len(G)-1):
        for i in range(N): q = (i+1) % N; s = lambda a: mul("cloth_white" if j < 2 and not bare else coat, (1.16 if a % 2 else .80)*(.86+.07*j)); mb.face((G[j][i], G[j][q], G[j+1][q], G[j+1][i]), [s(i), s(q), s(q), s(i)])
    for i in range(N):          # gold hem below, ivory mantle cut in points above
        q = (i+1) % N; lo = lambda p: V((p.x*1.05, p.y*1.05, .148)); mb.face((lo(G[0][i]), lo(G[0][q]), G[0][q]*1.01, G[0][i]*1.01), mul("gold", 1.05 if i % 2 else .85)) if not bare else None
        a0, a1 = 2*math.pi*i/N, 2*math.pi*q/N if q else 2*math.pi; am = (a0+a1)/2; e = lambda a, r, z: V((math.cos(a)*r, math.sin(a)*r*.82, z)); cc = mul("cloth_white", 1.05 if i % 2 else .86) if bare else mul("royal", 1.35 if i % 2 else 1.08)
        mb.face((e(a0, .168, .515), e(am, .176, .480), e(a1, .168, .515), e(a1, .108, .600), e(a0, .108, .600)), [cc, mul(cc, .8), cc, cc, cc], e(am, 1, 1)); mb.face((e(a0, .108, .600), e(a1, .108, .600), e(a1, .05, .64), e(a0, .05, .64)), mul(cc, 1.08), e(am, 1, 1))
    b.append(spare(mb.obj())); b.append(lathe([(.118, .325), (.126, .335), (.126, .375), (.118, .385)], color="leather_dark", sides=N, bevel=0)); place(b[-1], scale=(1, .82, 1))
    for s in (-1, 1): b += [tube([(s*.066, 0, .20), (s*.070, 0, .05)], [.060, .052], "6b4d36", 6), U.bx((.10, .175, .085), (s*.072, .028, 0), "leather_dark", bevel=.02, taper=(.85, .8))]
    b += [ball(.076, (0, .008, .675), "skin", (.95, .95, 1.05), 1), U.bx((.022, .03, .03), (0, .080, .655), mix("skin", "d9765a", .3), bevel=0)]
    if bare: b += [lathe([(.086, .685), (.094, .70), (.080, .755), (.04, .785), (0, .79)], color=lambda p, n: mul("leather", 1.25 if n.z > .5 else .95), sides=9, bevel=0), U.bx((.15, .02, .30), (0, .118, .16), "9a6a42", bevel=.006, taper=(.7, 1))]
    else:
        c = lambda p, n: mul(STEEL, 1.12 if n.z > .45 else .82 if n.z > -.2 else .5); b += [lathe([(.150, .690), (.158, .700), (.100, .728), (.094, .765), (.062, .812), (0, .835)], color=c, sides=12, bevel=0, kind="metal"), lathe([(.099, .728), (.103, .734), (.101, .752), (.096, .756)], color="royal", sides=12, bevel=0)]
        b.append(tube([(0, .095, .775), (0, .03, .838), (0, -.05, .828), (0, -.095, .765)], [.008, .013, .013, .008], "steel", 4, "metal"))
        if plume: b.append(plume_())
    return b
def plume_(): return spare(join([tube([(0, .06, .83), (0, .02, .93), (0, -.08, .95), (0, -.17, .87), (0, -.20, .76)], [.016, .034, .042, .034, 0], lambda p, n: mul("royal", 1.35 if n.z > .3 else .9), 6)], "plume"))
def limb(sh, el, ha, c="2a56b4", glove="leather"):
    """An arm: sleeve from the shoulder to the elbow, bracer to the wrist, fist."""
    sh, el, ha = V(sh), V(el), V(ha); w = el.lerp(ha, .82); return [tube([sh, el], [.050, .043], c, 6), tube([el, w], [.044, .034], "8a97a8", 6, "metal"), ball(.043, ha, glove, (1, 1.15, .95), 1)]
def pike(l0=-.62, l1=1.30, r=.033):
    """A pike along +Y: ash shaft, long steel leaf with a gold collar, a small blue pennon behind it."""
    P = [tube([(0, l0, 0), (0, l1-.30, 0)], [r, r*.86], lambda p, n: mul("wood_light", 1.18 if n.z > .3 else .88), 6), tube([(0, l1-.36, 0), (0, l1-.26, 0)], [r*1.35, r*1.2], "gold", 6, "metal"), tube([(0, l0-.03, 0), (0, l0+.05, 0)], [r*1.2, r*1.2], "iron", 5, "metal")]; mb = MB()
    a, t = V((0, l1-.28, 0)), V((0, l1, 0))
    for s in (1, -1):
        for u in (1, -1): w = V((s*.066, l1-.19, 0)); q = V((0, l1-.17, u*.026)); mb.face((a, w, q), mul(STEEL, .85), (s, -1, u)); mb.face((w, t, q), mul(STEEL, 1.4 if u > 0 else .95), (s, .3, u))
    P.append(mb.obj("metal")); f = MB()
    for s in (1, -1): y = V((s*.004, 0, 0)); f.face([V((0, l1-.38, -.01))+y, V((0, l1-.38, -.10))+y, V((0, l1-.62, -.055))+y, V((0, l1-.58, -.01))+y], [mul("royal", 1.2), "royal", "royal", mul("royal", 1.2)], (s, 0, 0))
    P.append(spare(f.obj())); return P
def lamp(at, d=(0, -1, 0), l=.14, s=1.0):
    """A lit lantern on an iron arm that leaves the post at `at` along d: a little warmth at night."""
    at, d = V(at), V(d).normalized(); e = at+d*l; return [tube([at, at+d*l*.6+UP*.03, e], [.016, .014, .012], "iron", 5, "metal"), place(lantern(s), e)]
# ================================================================ PIKES
def pales(u0, u1, n, h, v, z, seed=1, cut=None, w=None):
    """Upright pointed oak pales side by side along X; cut(u) = another height there (openings)."""
    R = random.Random(seed); b = []; mt = MB(); w = (u1-u0)/n
    for i in range(n):
        u = u0+w*(i+.5); H = (cut(u) if cut else None) or h; low = H < h*.75; H += R.uniform(-.018, .018); c = tone(R.choice(("wood", "a87746", OAKL)), .10, .7, R); a = w/2-.004; k = .014; t = 0 if low else .055
        O = [(-a, 0), (a, 0), (a, H-t), (R.uniform(-.015, .015), H), (-a, H-t)] if not low else [(-a, 0), (a, 0), (a, H), (-a, H)]
        o = cprism(O, .085, (u, v+R.uniform(-.006, .006), z), lambda p, q, c=c: mul(c, 1.38 if q.z > .3 else .95 if abs(q.y) > .8 else .62), ch=k); b.append(o); g = MB(); grain(g, lambda x, y, s=1: V((u+y, v-.0475, z+x)), H*.8, w*.8, 1, c, R); grain(g, lambda x, y: V((u-y, v+.0475, z+x)), H*.8, w*.8, 1, c, R); b.append(g.obj())
        for y in (-1, 1): nail(mt, V((u, v+y*.044, z+.10)), (0, y, 0), .014, "iron")
    return b+[mt.obj("metal")]
def shield(w=.42, h=.54, star_=True):
    """A heater shield facing +Y, its middle at the origin: gold rim, royal blue field with a ridge, oak back."""
    O = [(-.5, .5), (0, .54), (.5, .5), (.5, .05), (.40, -.22), (.20, -.42), (0, -.54), (-.20, -.42), (-.40, -.22), (-.5, .05)][::-1]; O = [(x*w, z*h) for x, z in O]; b = [U.stack(O, [(1, -.02), (1.03, 0), (1.03, .022), (.90, .032), (.86, .020), (0, .050)], [OAKD, mul("gold", .8), "gold", mix("gold", "ffe9ae", .4), mul("gold", .8), "royal", "royal"], bend=.5)]
    if star_: b.append(place(star(w*.30, w*.10, .030, 4, "gold", kind="metal", R2=w*.24), (0, .040, h*.06)))
    return join(b, "shield")
def pikes():
    """A rampart of oak pales on a stone foot, blue shields between the openings; four pikemen thrust together."""
    dk = TOP+.055; A = 30; b = []; MEN = [(-1.14, 13), (-.40, 0), (.40, 0), (1.14, -13)]; y0 = -.21; gap = [m[0]-math.sin(math.radians(m[1]))*.5 for m in MEN]
    foot = pave("pair")
    # ---- stone foot and the oak wall on it
    b.append(ring_wall([(-1.50, .12), (1.50, .12), (1.50, .46), (-1.50, .46)], [(-1.48, .14), (1.48, .14), (1.48, .44), (-1.48, .44)], .06, .40, 2, .30, 5, depth=.028, **M)); sk = Skin(b)
    b += [crack(sk, (V((.72, .46, .33)), V((0, 1, 0))), (.2, 0, -1), .2, .014, 2)]
    b += [beam((-1.52, .28, .425), (1.52, .28, .425), .27, .07, OAK, cuts=2, rings=True, seed=4)]
    b += pales(-1.40, 1.40, 18, .47, .29, .45, 3, lambda u: .135 if min(abs(u-g) for g in gap) < .15 else None)
    for x0, x1 in ((-1.40, gap[0]-.17), (gap[0]+.17, gap[1]-.17), (gap[1]+.17, gap[2]-.17), (gap[2]+.17, gap[3]-.17), (gap[3]+.17, 1.40)):
        if x1-x0 > .1: b.append(beam((x0, .225, .75), (x1, .225, .75), .055, .07, OAKD, cuts=1, rings=False, seed=x0))
    for x in (-1.47, 1.47): b += [beam((x, .29, .08), (x, .29, 1.03), .17, None, OAK, (0, 1, 0), 2, False, x), strap((x, .29, .50), UP, .17, None, .05, "iron", (0, 1, 0)), strap((x, .29, .88), UP, .17, None, .05, "iron", (0, 1, 0)), place(cone(.115, .12, (0, 0, 0), "wood_light", 4, bevel=0, spin=.5), (x, .29, 1.03))]
    for x in (-.77, 0, .77): b.append(place(shield(), (x, .385, .70), (7, 0, 0)))
    b += lamp((1.47, .20, .93), l=.12)
    # ---- the fighting step of oak boards
    for i, v in enumerate((-.42, -.245, -.07, .075)):
        w = .165 if i < 3 else .11; L = [(-1.38, -.5), (-.5, .42), (.42, 1.38)] if i % 2 else [(-1.38, -.05), (-.05, .75), (.75, 1.38)]
        for j, (p, q) in enumerate(L): b.append(place(plank(q-p-.012, w-.008, .05, "wood_light" if (i+j) % 3 else "b07d4a", 1, 2, i*5+j), ((p+q)/2, v, dk-.05)))
    turn = lambda o: place(o, rot=(0, 0, A)); base = turn(strip_down(join(b, "Base"), -.8))
    # ---- four men; each one's pike and arms move, his body lunges after them
    crew = empty("Crew"); keys, idle = {}, {}; zp = .515; tilt = -5
    for nm, who in (("L", MEN[:1]), ("C", MEN[1:3]), ("R", MEN[3:])):
        bd, pk = [], []; an = who[0][1]; dirn = Matrix.Rotation(math.radians(A+an), 3, "Z") @ V((0, 1, 0))
        for i, (x, a) in enumerate(who):
            put = lambda o: turn(place(o, (x, y0, dk), (0, 0, a))); s = int(x*50)
            bd += [put(place(o, (-.05, 0, 0), (0, 0, -14))) for o in man(s)]
            g = [place(o, rot=(tilt, 0, 0)) for o in pike()]+limb((.0, -.03, .025), (.095, -.20, -.06), (.0, -.12, .0))+limb((-.25, .035, .025), (-.17, .20, -.06), (.0, .27, -.022)); pk += [put(place(o, (.085, 0, zp))) for o in g]
        B, P = join(bd, "Men"+nm), join(pk, "Pikes"+nm); c = turn(place(ball(.01), (sum(m[0] for m in who)/len(who), y0, dk))); at = sum((v.co for v in c.data.vertices), V())/len(c.data.vertices); bpy.data.objects.remove(c)
        for o in (B, P): pivot(o, at); parent(o, crew)
        d = dirn*math.cos(math.radians(tilt))+UP*math.sin(math.radians(tilt)); lean = lambda k: tuple(V((-dirn.y, dirn.x, 0))*0+V((-k*dirn.y, k*dirn.x, 0)))
        keys[P] = {"loc": [(0, V()), (.067, d*-.14), (.167, d*.56), (.267, d*.54), (.5, d*.10), (.7, V())]}
        keys[B] = {"loc": [(0, V()), (.067, d*-.05), (.167, dirn*.17), (.267, dirn*.16), (.5, dirn*.03), (.7, V())], "rot": [(0, (0, 0, 0)), (.067, lean(-5)), (.167, lean(13)), (.267, lean(12)), (.5, lean(2)), (.7, (0, 0, 0))]}
        ph = {"L": 0, "C": .9, "R": 1.8}[nm]; idle[P] = {"loc": [(2.4*k/8, UP*.010*math.sin(2*math.pi*k/8+ph)) for k in range(9)]}; idle[B] = {"loc": [(2.4*k/8, UP*.006*math.sin(2*math.pi*k/8+ph-.4)) for k in range(9)]}
    # ---- level 2: gold on posts and shields, an iron point on every pale, streamers. Level 3: the royal standard
    L = []
    for x in (-1.47, 1.47): L += [turn(place(hewn(.24, .24, .06, c="gold", ch=.016, rough=.02, seed=1, kind="metal"), (x, .29, 1.02))), turn(place(cone(.125, .20, (0, 0, 0), "gold", 4, bevel=0, kind="metal", spin=.5), (x, .29, 1.08)))]
    for i in range(18):          # an iron point on every pale
        u = -1.40+2.80*(i+.5)/18
        if min(abs(u-g) for g in gap) >= .15: L.append(turn(place(cone(.078, .17, (0, 0, 0), lambda p, n: mul(STEEL, 1.25 if n.x < 0 else .8), 4, bevel=0, kind="metal", spin=.5), (u, .29, .89), scale=(1, .8, 1))))
    L.append(turn(place(cbox((2.98, .36, .035), color="gold", ch=.012, kind="metal"), (0, .29, .385))))
    for x in (-.77, 0, .77): L.append(turn(place(crest(.44, .045, .10, 3), (x, .36, .97))))
    for x in (-1.14, 1.14): L.append(turn(place(cloth(.30, .30, seed=4, point=.08), (x*1.0, .10, .42), (0, 0, 180))))
    lv = join(L, "Lv2"); parent(lv, base); w = Matrix.Rotation(math.radians(A), 3, "Z"); k2 = {}
    for x, n in ((-1.47, "StreamerL"), (1.47, "StreamerR")): p, k = pennant(w @ V((x, .29, 1.42)), .40, .15, 3, lv, n, ang=200, ph=x); k2.update(k); m = turn(place(cyl(.018, .30, color="gold", sides=6, kind="metal", bevel=0), (x, .29, 1.22))); m.name = n+"Pole"; parent(m, lv)
    S = [beam((0, .06, .10), (0, .06, 1.95), .085, None, OAKD, (0, 1, 0), 1, False, 2), beam((-.40, .06, 1.80), (.40, .06, 1.80), .055, None, OAKD, cuts=1, rings=False, seed=3)]
    S += [place(cloth(.68, .74, seed=2, point=.16, fold=.024, back=False), (0, .03, 1.78), (0, 0, 180)), place(cloth(.68, .74, seed=2, point=.16, fold=.024), (0, .09, 1.78))]+[place(cap_stone(.10, .10, .10, "gold", "metal"), (x, .01, 1.75)) for x in (-.42, .42)]+[place(star(.17, .055, .05, R2=.12), (0, .06, 2.10)), hoop(.055, 1.62, .05, 8, 0, d=.02)]
    place(S[-1], (0, .06, 0)); l3 = turn(join(S, "Lv3")); parent(l3, lv); idle.update(k2)
    clip("idle", 2.4, idle, loop=True); clip("fire", .7, keys); done("pikes")
# ================================================================ MANGONEL
def mangonel():
    """One heavy catapult on the paved corner of three hexagons: a twisted skein of rope between two oak beams throws the arm up against a blue cushion. Beside it a craftsman at the winch and his stones."""
    foot = pave("triangle"); b = []; zf = TOP+.075
    # ---- on the ground: a round bed of oak the frame turns on, the rack of stones in the left hexagon
    b.append(place(EP.turntable(.80, TOP-.01, 3), scale=(1, 1, 1)))
    for y in (-.36, .36): b += [beam((-1.63, y, TOP+.02), (-1.19, y, TOP+.02), .10, .09, OAKD, cuts=1, seed=y), beam((-1.61, y, TOP+.03), (-1.61, y, TOP+.34), .08, None, OAK, (0, 1, 0), 1, False, y), beam((-1.21, y, TOP+.03), (-1.21, y, TOP+.24), .08, None, OAK, (0, 1, 0), 1, False, y+1)]
    for x, z in ((-1.61, .12), (-1.61, .27), (-1.21, .12)): b.append(beam((x, -.46, TOP+z), (x, .46, TOP+z), .06, .07, OAKL, cuts=2, rings=True, seed=z+x))
    for i, (x, y, z) in enumerate(((-1.41, -.29, .19), (-1.42, .0, .19), (-1.40, .29, .19), (-1.42, -.15, .42), (-1.41, .15, .42))): b.append(place(boulder(.165, i+4), (x, y, TOP+z), (40*i, 25*i, 0)))
    b += [beam((-1.61, -.36, TOP+.30), (-1.61, -.36, TOP+.74), .07, None, OAK, (0, 1, 0), 0, False, 3)]+lamp((-1.61, -.36, TOP+.72), (.3, -1, 0), .14)
    base = strip_down(join(b, "Base"), -.8); head = empty("Head", (0, 0, zf)); f = []
    # ---- the frame: two great side beams, three cross beams, two posts leaned on by braces
    X, YP, ZP = .43, .10, zf+.24; zb = zf+.17
    for s in (-1, 1):
        f += [beam((s*X, -.92, zb), (s*X, 1.24, zb), .17, .23, OAKM, cuts=3, seed=s), strap((s*X, -.70, zb), (0, 1, 0), .17, .23, .06), strap((s*X, 1.04, zb), (0, 1, 0), .17, .23, .06), strap((s*X, .50, zb), (0, 1, 0), .17, .23, .06)]
        f += [beam((s*X, .30, zb+.08), (s*X, .30, zf+1.22), .15, .17, OAKM, (0, 1, 0), 2, False, s+3), beam((s*X, 1.06, zb+.09), (s*X, .36, zf+1.02), .12, .12, OAKD, (1, 0, 0), 2, False, s+5), strap((s*X, .30, zf+.86), UP, .15, .17, .055, up=(0, 1, 0)), place(cap_stone(.20, .22, .06, "wood_light", "vc"), (s*X, .19, zf+1.24)), place(cone(.12, .10, (0, 0, 0), "wood_light", 4, bevel=0, spin=.5), (s*X, .30, zf+1.265))]
        # the big washers that hold the skein, a bar through each
        f += [place(lathe([(.17, 0), (.18, .02), (.165, .05), (.11, .06), (.10, .035), (0, .035)], color=lambda p, n: mul("iron", 1.7 if n.z > .3 and p.length > .1 else .9), sides=14, bevel=0, kind="metal"), (s*(X+.083), YP, ZP), (0, 90*s, 0)), place(cbox((.05, .07, .36), color="gold", ch=.012, kind="metal"), (s*(X+.13), YP, ZP-.18+.0), (0, 0, 0))]
    for y, z, w in ((1.10, zb-.02, .15), (-.80, zb-.02, .15), (.46, zb-.05, .12)): f.append(beam((-X-.10, y, z), (X+.10, y, z), w, w*1.05, OAKD, cuts=2, seed=y))
    # the crossbar and its cushion: royal blue, roped, gold at the ends: here the blow lands
    zc = zf+1.06; f += [beam((-X-.12, .33, zc), (X+.12, .33, zc), .12, .15, OAKD, cuts=2, seed=9)]
    cu = lathe([(.085, -.30), (.115, -.26), (.120, -.12), (.100, -.10), (.120, -.08), (.124, .08), (.100, .10), (.120, .12), (.115, .26), (.085, .30)], color=lambda p, n: mul("royal", 1.25 if n.y > .3 else .95), sides=10, bevel=0); f += [place(cu, (0, .225, zc), (0, 90, 0))]+[place(torus(.105, .018, color=ROPE[0], seg=10, sides=4, kind="vc"), (x, .225, zc), (0, 90, 0)) for x in (-.10, .10)]
    sk = lathe([(.105, -.35), (.115, -.25), (.09, -.10), (.12, 0), (.09, .10), (.115, .25), (.105, .35)], color="marble", sides=10, bevel=0); la = sk.data.color_attributes["Col"].data          # the skein: twisted cords
    for n, p in enumerate(sk.data.polygons):
        for l in p.loop_indices: la[l].color = (*mul(ROPE[(n+n//10) % 2], 1.0), 1)
    f.append(place(sk, (0, YP, ZP), (0, 90, 0)))
    for i in range(9):          # twisted harder toward the arm
        for sg in (-1, 1): f.append(tube([V((sg*x, YP+.108*k*math.cos(2*math.pi*i/9+sg*x*5.5), ZP+.108*k*math.sin(2*math.pi*i/9+sg*x*5.5))) for x, k in ((.35, 1), (.27, 1.02), (.19, .94), (.11, .80))], [.034, .034, .031, .028], ROPE[0] if i % 2 else mul(ROPE[1], .9), 5))
    for s in (-1, 1): f.append(beam((s*.30, -.52, zb+.08), (s*.30, -.52, zb+.26), .07, .12, OAKD, (0, 1, 0), 0, False))
    fr = strip_down(join(f, "Frame"), -.8); parent(fr, head); keys, idle = {}, {}; T = 1.75
    # ---- the arm: pale ash, blue cloth, gold bands, an iron-bound bowl with the stone
    L = 1.16; th = 9; P0 = V((0, YP, ZP)); d = V((0, -math.cos(math.radians(th)), math.sin(math.radians(th)))); nrm = V((0, d.z, -d.y)); at = lambda t, h=0: P0+d*L*t+nrm*h; ar = []
    ar.append(tube([at(-.10), at(.05), at(.35), at(.70), at(.88)], [.075, .085, .078, .062, .055], lambda p, n: mul("d9b27c", 1.12 if n.z > .3 else .84), 8)); ar.append(tube([at(.30), at(.36), at(.46), at(.52)], [.088, .092, .086, .080], INK, 8))
    for t, r in ((.29, .094), (.53, .084), (.76, .070)): ar.append(tube([at(t-.018), at(t+.018)], [r, r], "gold", 8, "metal"))
    ar.append(aim(lathe([(0, -.10), (.10, -.085), (.175, -.02), (.195, .05), (.205, .055), (.205, .085), (.180, .085), (.150, .02), (0, -.03)], color=lambda p, n: mul(OAKL, 1.15 if n.z > .2 else .7), sides=12, bevel=0), at(1.0), nrm)); ar.append(aim(torus(.20, .020, color="iron", seg=14, sides=5), at(1.0, .075), nrm))
    arm = join(ar, "Arm"); st = boulder(.165, 2); place(st, at(1.0, .10)); st.name = "Stone"; pivot(arm, P0); pivot(st, at(1.0, .10)); parent(arm, head); parent(st, arm); up_ = -(90-th)+3
    A = [(0, 0), (.10, 2.5), (.20, 2), (.267, -26), (.333, up_), (.367, up_+.5), (.433, up_+9), (.50, up_), (.567, up_+3), (.633, up_), (.70, up_)]+[(.70+.80*k/6, up_*(1-k/6)) for k in range(1, 7)]; keys[arm] = {"rot": [(t, (a, 0, 0)) for t, a in A]+[(T, (0, 0, 0))]}
    keys[st] = {"scale": [(0, 1), (.333, 1), (.367, .001), (1.55, .001), (1.65, 1), (T, 1)], "loc": [(0, V()), (1.52, V()), (1.55, V((0, 0, .26))), (1.65, V((0, 0, .20))), (T, V())]}
    keys[fr] = {"rot": [(0, (0, 0, 0)), (.333, (0, 0, 0)), (.367, (-2.6, 0, 0)), (.467, (1.1, 0, 0)), (.567, (-.4, 0, 0)), (.667, (0, 0, 0))]}
    q = Matrix.Rotation(math.radians(up_), 3, "X") @ (at(1.0, .10)-P0)+P0; empty("Muzzle", q, head)
    # ---- the winch and the craftsman who turns it
    wz = V((0, -.52, zb+.16)); w = [place(cyl(.060, .62, (0, 0, -.31), lambda p, n: mul(OAKL, 1.1 if n.y > 0 else .85), sides=8, bevel=0), rot=(0, 90, 0))]
    for s in (-1, 1): w += [place(cyl(.05, .16, (0, 0, 0), "iron", sides=6, bevel=0, kind="metal"), (s*.40-.08, 0, 0), (0, 90, 0))]+spokes(.27, x=s*.60, n=5)+[place(cyl(.040, .22, (0, 0, -.11), OAKD, sides=6, bevel=0), (s*.50, 0, 0), (0, 90, 0))]
    w = join([place(o, wz) for o in w], "Winch"); pivot(w, wz); parent(w, head); keys[w] = {"rot": [(0, (0, 0, 0)), (.267, (0, 0, 0)), (.367, (-140, 0, 0)), (.70, (-140, 0, 0)), (1.50, (220, 0, 0)), (T, (220, 0, 0))]}
    g = man(4, bare=True, coat="cloth_blue")+limb((.13, .02, .53), (.19, .17, .44), (.07, .34, .55), "ece8dd", "skin")+limb((-.13, .02, .53), (-.19, .16, .40), (-.06, .30, .36), "ece8dd", "skin"); c = V((.62, -.90, TOP+.01)); m = join([place(o, c) for o in g], "Man"); pivot(m, c); parent(m, head)
    keys[m] = {"rot": [(0, (0, 0, 0)), (.10, (-9, 0, 0)), (.267, (-10, 0, 0)), (.40, (9, 0, 0)), (.60, (3, 0, 0))]+[(.70+.80*k/6, (-13 if k % 2 else 5, 0, 0)) for k in range(7)]+[(T, (0, 0, 0))]}; idle[m] = {"rot": [(2.4*k/8, (1.6*math.sin(2*math.pi*k/8), 0, 5*math.sin(2*math.pi*k/8+.7))) for k in range(9)]}
    # ---- level 2: a blue shield wall before the frame, gold on posts and beams. Level 3: a crown on the crossbar, streamers, a second band of gold
    Q = [beam((-.40, 1.16, zb+.10), (-.40, .74, zf+1.00), .06, None, OAKD, (1, 0, 0), 0, False), beam((.40, 1.16, zb+.10), (.40, .74, zf+1.00), .06, None, OAKD, (1, 0, 0), 0, False), place(pavise(1.06, .92), (0, 1.22, zb+.05), (24, 0, 0))]
    for s in (-1, 1): Q += [place(hewn(.24, .25, .07, c="gold", ch=.018, rough=.02, seed=1, kind="metal"), (s*X, .30, zf+1.24)), place(cone(.135, .19, (0, 0, 0), "gold", 4, bevel=0, kind="metal", spin=.5), (s*X, .30, zf+1.31)), place(hewn(.20, .10, .26, c="gold", ch=.018, rough=.02, seed=2, kind="metal"), (s*X, 1.26, zb-.13)), place(hewn(.20, .10, .26, c="gold", ch=.018, rough=.02, seed=2, kind="metal"), (s*X, -.94, zb-.13))]
    lv = join(Q, "Lv2"); parent(lv, head); Y = [place(crest(.74, .06, .17, 3, d=.04), (0, .35, zc+.08)), place(star(.20, .065, .05, R2=.14), (0, .37, zc+.40))]; l3 = join(Y, "Lv3"); parent(l3, lv)
    for s, nm in ((-1, "StreamerL"), (1, "StreamerR")): p, k = pennant((s*X, .30, zf+1.92), .46, .18, 3, l3, nm, ang=200, ph=s); idle.update(k); m = cyl(.022, .56, (s*X, .30, zf+1.44), "gold", sides=6, kind="metal", bevel=0); m.name = nm+"Pole"; parent(m, l3)
    clip("idle", 2.4, idle, loop=True); clip("fire", T, keys); linear(w, "rotation_euler"); done("mangonel")
# ================================================================ BALLISTA
def bow_limbs(K, rad, z, wraps, tip_w=1.22):
    """Two great limbs of ivory, blue cloth and gold through the points K (right side, x >= 0): returns {side: (parts, at(t))}. rad = radii at t = 0..len(K)-1; wraps = [(t0, t1)] in blue."""
    P = [V(p) for p in K]; n = len(P)-1
    def curve(t):
        t = max(0, min(n-.0001, t)); i = int(t); f = t-i; a, b_, c, d = P[max(0, i-1)], P[i], P[i+1], P[min(n, i+2)]; return (b_*2+(c-a)*f+(a*2-b_*5+c*4-d)*f*f+(b_*3-a-c*3+d)*f*f*f)*.5
    r_ = lambda t: float(np.interp(t, range(n+1), rad)); out = {}
    for s in (1, -1):
        at = lambda t, s=s: (lambda p: V((s*p.x, p.y, z+p.z)))(curve(t)); run = lambda a, b_, m, f, cc, kind="vc", sd=8: tube([at(a+(b_-a)*i/m) for i in range(m+1)], [r_(a+(b_-a)*i/m)*f(i/m) for i in range(m+1)], cc, sd, kind)
        g = [run(.1, n-1.6, 14, lambda f: 1, IVORY), run(n-1.8, n, 6, lambda f: tip_w-.1*f, lambda p, q: mul("gold", 1.1 if q.z > .3 else .85), "metal", 6)]
        for a, b_ in wraps: g += [run(a, b_, 5, lambda f: 1.12+.06*math.sin(math.pi*f), INK)]+[run(t-.045, t+.045, 1, lambda f: 1.26, "gold", "metal") for t in (a, b_)]
        out[s] = (g, at)
    return out
def spokes(r=.30, w=.05, n=6, x=0.0):
    """A capstan wheel on an axle along X: hub, spokes that stand out over an iron-bound rim."""
    N = 12; ring_ = place(torus(r*.70, .026, color=OAKL, seg=N, sides=5, kind="vc"), rot=(0, 90, 0)); b = [ring_, place(lathe([(.07, -.05), (.085, -.02), (.085, .03), (.05, .06), (0, .065)], color="iron", sides=8, bevel=0, kind="metal"), rot=(0, 90, 0))]
    for i in range(n): a = 2*math.pi*i/n; d = V((0, math.cos(a), math.sin(a))); b += [tube([d*.05, d*r], [.024, .020], lambda p, q: mul(OAKL, 1.2 if q.z > .2 else .85), 5), ball(.030, d*r, "gold_dark", detail=1, kind="metal")]
    for o in b: place(o, (x, 0, 0))
    return b
def ballista():
    """One long line over three hexagons: the great bow on its marble pier in front, the slide on oak trestles, the winch and its two men behind. It looks along its own row and never turns."""
    b = []; Z = .92; TIP = 2.02          # the top of the slide, and where its nose ends
    foot = pave("row"); by = 1.56
    # ---- the pier under the bow, the slide, its trestles
    b += [place(plinth(((.60, .11), (.47, .09)), 7, moss=(200,), cracks=((300, .57, 60, .12),)), (0, 1.50, TOP-.02))]; oc = lambda r, y: [(r*math.cos(math.radians(45*k+22.5)), y+r*math.sin(math.radians(45*k+22.5))) for k in range(8)]
    b += [ring_wall(oc(.36, 1.50), oc(.29, 1.50), .30, .70, 2, .24, 3, depth=.024, **M), place(hoop(.30, .64, .06, 8, 8, "iron", spin=.5, seed=2), (0, 1.50, 0)), place(hewn(.50, .56, .10, c=OAK, ch=.02, rough=.03, seed=4), (0, 1.50, .69))]
    b += [beam((0, -2.12, Z-.085), (0, TIP-.05, Z-.085), .25, .17, OAK, cuts=3, seed=2)]
    for x in (-.10, .10): b.append(beam((x, -2.02, Z+.025), (x, TIP-.12, Z+.025), .062, .055, OAKL, cuts=1, rings=False, seed=x))
    for y in (-1.98, -1.18, -.42, .42, 1.02): b.append(strap((0, y, Z-.085), (0, 1, 0), .25, .17, .06, "iron"))
    b += [place(hewn(.31, .15, .25, c="gold", rough=.02, ch=.03, seed=1, kind="metal"), (0, TIP-.02, Z-.20)), place(cone(.13, .20, (0, 0, 0), "gold", 4, bevel=0, kind="metal", spin=.5), (0, TIP+.045, Z-.075), (-90, 0, 0))]
    for y, w in ((.10, .46), (-1.42, .46)):          # two trestles, legs well apart
        b += [beam((-w-.10, y, TOP+.03), (w+.10, y, TOP+.03), .13, .10, OAKD, cuts=1, seed=y), beam((-.17, y, .60), (.17, y, .60), .10, .08, OAKD, cuts=0, rings=False, seed=y)]
        for s in (-1, 1): b += [beam((s*w, y, TOP+.05), (s*.10, y, Z-.16), .115, None, OAK, (0, 1, 0), 1, False, y*3+s), strap((s*(w*.52+.048), y, (TOP+Z)/2-.05), (-s*(w-.10), 0, Z-.21-TOP), .115, None, .05, "iron", (0, 1, 0))]
    b += [beam((0, -1.42, .34), (0, 1.16, .34), .10, .12, OAKD, cuts=2, rings=False, seed=8)]
    for y0, y1 in ((.98, .22), (-1.20, -.50)): b.append(beam((0, y0, .38), (0, y1, Z-.18), .085, None, OAK, (1, 0, 0), 1, False, y0))
    # the winch frame on the slide's end, a few pegs along the slide for the claw
    for x in (-.20, .20): b.append(beam((x, -1.80, Z-.16), (x, -1.80, Z+.20), .085, .15, OAK, (0, 1, 0), 1, True, x))
    b += [beam((.27, -1.42, .62), (.27, -1.42, Z+.42), .075, None, OAK, (0, 1, 0), 0, False, 5)]+lamp((.27, -1.42, Z+.39), (1, -.2, 0), .15)
    base = strip_down(join(b, "Base"), -.8); parts, idle = {}, {}; T = 1.7
    # ---- the bow: ivory, blue and gold, as the archers' bows are
    zc = Z+.10; zl = zc-.10; g0 = V((0, by+.10, zl)); K = [(0, by+.10, 0), (.24, by+.20, 0), (.52, by+.17, 0), (.78, by+.0, 0), (.96, by-.24, 0), (1.05, by-.44, 0), (1.13, by-.47, 0), (1.17, by-.36, 0)]; L = bow_limbs(K, (.105, .118, .108, .088, .066, .052, .042, .016), zl, ((1.45, 2.35),))          # the limbs lie a hand lower than the bolt, so that it can be seen from end to end
    grip = [place(hewn(.34, .28, .22, c="royal", ch=.035, rough=.03, seed=2), (0, by+.10, zl-.15)), place(hewn(.17, .34, .24, c="gold", ch=.03, rough=.02, seed=3, kind="metal"), (0, by+.10, zl-.17))]+[place(hewn(.05, .30, .10, c="gold", ch=.015, rough=.02, seed=4, kind="metal"), (x, by+.10, zl+.03)) for x in (-.115, .115)]; parent(join(grip, "Grip"), base)
    drawn, free_ = .52, 1.30; tip0 = {}; cock = V((0, drawn, zc))
    def string(s, deg, y):          # what the half string must do when its limb is sprung by deg and the claw holds it at y (None = straight across)
        tip = tip0[s]; q = Matrix.Rotation(math.radians(deg*s), 3, "Z") @ (tip-g0)+g0; to = V((0, q.y if y is None else y, zl))-q; was = cock-tip; a = math.degrees(math.atan2(to.y, to.x)-math.atan2(was.y, was.x)); return ((a+180) % 360-180-deg*s, to.length/V((was.x, was.y, 0)).length)
    keep = [(0, 0, drawn), (.033, 9, None), (.067, 15, None), (.133, 10, None), (.20, 13, None), (.30, 12, None), (.60, 12, None)]+[(.60+.80*k/6, 12*(1-k/6), None) for k in range(1, 7)]; pull = lambda t: free_-.0+(drawn-free_)*min(1, max(0, (t-.60)/.80))
    for s, nm in ((1, "R"), (-1, "L")):
        g, at = L[s]; l = join(g, "Limb"+nm); pivot(l, g0); parent(l, base); tip = tip0[s] = at(5.6); st = tube([tip, cock], [.017, .017], lambda p, n: mul("f6efe0", 1.05 if n.z > 0 else .8), 5); st = join([st], "String"+nm); pivot(st, tip); parent(st, l)
        parts[l] = {"rot": [(t, (0, 0, d*s)) for t, d, _ in keep]+[(T, (0, 0, 0))]}; q = [(t, string(s, d, drawn if t == 0 else None if t < .62 else pull(t))) for t, d, _ in keep]; parts[st] = {"rot": [(t, (0, 0, a)) for t, (a, k) in q]+[(T, (0, 0, 0))], "scale": [(t, k) for t, (a, k) in q]+[(T, 1)]}
    y_free = (Matrix.Rotation(math.radians(12), 3, "Z") @ (tip0[1]-g0)+g0).y; free_ = y_free          # where the straight string lies: there the claw picks it up
    for s, nm in ((1, "R"), (-1, "L")): st = bpy.data.objects["String"+nm]; q = [(t, string(s, d, drawn if t == 0 else None if t < .62 else pull(t))) for t, d, _ in keep]; parts[st] = {"rot": [(t, (0, 0, a)) for t, (a, k) in q]+[(T, (0, 0, 0))], "scale": [(t, k) for t, (a, k) in q]+[(T, 1)]}
    # ---- claw and its rope, the bolt, the capstan
    cl = join([place(hewn(.17, .15, .12, c="iron", ch=.02, rough=.02, seed=1, kind="metal"), (0, drawn-.09, Z+.03)), place(cone(.04, .12, (0, 0, 0), "gold", 5, bevel=0, kind="metal"), (0, drawn-.10, Z+.14))], "Claw"); pivot(cl, (0, drawn-.09, zc)); parent(cl, base)
    rp = V((0, -1.74, Z+.12)); rl = (V((0, drawn-.14, Z+.10))-rp).length; ro = join([rope(rp+V((x, 0, 0)), (x, drawn-.14, Z+.10), 0, .018, 14) for x in (-.03, .03)], "Rope"); pivot(ro, rp); parent(ro, base); go = free_-drawn
    parts[cl] = {"loc": [(0, V()), (.25, V()), (.55, V((0, go, 0))), (.60, V((0, go, 0)))]+[(.60+.80*k/6, V((0, go*(1-k/6), 0))) for k in range(1, 7)]+[(T, V())]}; parts[ro] = {"scale": [(0, (1, 1, 1)), (.25, (1, 1, 1)), (.55, (1, 1+go/rl, 1)), (.60, (1, 1+go/rl, 1))]+[(.60+.80*k/6, (1, 1+go/rl*(1-k/6), 1)) for k in range(1, 7)]+[(T, (1, 1, 1))]}
    for f in (parts[cl], ): pass
    bo = join([place(o, (0, drawn, zc)) for o in bolt(1.66)], "Bolt"); pivot(bo, (0, drawn, zc)); parent(bo, base)
    parts[bo] = {"loc": [(0, V()), (.067, V((0, 1.0, 0))), (.10, V((0, 1.5, 0))), (.133, V((0, -.05, .22))), (1.43, V((0, -.05, .22))), (1.60, V()), (T, V())], "scale": [(0, 1), (.067, 1), (.10, .001), (1.40, .001), (1.45, 1), (T, 1)]}
    wz = V((0, -1.80, Z+.12)); wh = [place(cyl(.062, .62, (0, 0, -.31), lambda p, n: mul(OAKL, 1.1 if n.y > 0 else .85), sides=8, bevel=0), rot=(0, 90, 0))]+spokes(.30, x=-.34)+spokes(.30, x=.34)+[place(o, (0, .0, 0)) for o in [aim(lathe([(.080, 0), (.090, .03), (.080, .06), (.090, .09), (.080, .12), (.090, .15), (.080, .18)], color=ROPE[0], sides=8, bevel=0), (-.09, 0, 0), (1, 0, 0))]]
    wh = [place(o, wz) for o in wh]; wh = join(wh, "Winch"); pivot(wh, wz); parent(wh, base); parts[wh] = {"rot": [(0, (0, 0, 0)), (.25, (0, 0, 0)), (.55, (-150, 0, 0)), (.60, (-150, 0, 0)), (1.0, (90, 0, 0)), (1.40, (300, 0, 0)), (1.43, (300, 0, 0)), (T, (300, 0, 0))]}
    muz = empty("Muzzle", (0, 1.75, zc), base)
    # ---- two men at the winch
    for s, nm in ((1, "ManR"), (-1, "ManL")):
        g = man(3+s)+limb((.13, .02, .53), (.19, .14, .44), (.10, .30, .62))+limb((-.13, .02, .53), (-.19, .16, .42), (-.10, .28, .50)); g = [place(o, (s*.56, -2.10, TOP), (0, 0, s*17)) for o in g]; o = join(g, nm); pivot(o, (s*.56, -2.06, TOP)); parent(o, base)
        w = [(.60+.80*k/8, (-11 if k % 2 == (s > 0) else 5, 0, 0)) for k in range(9)]; parts[o] = {"rot": [(0, (0, 0, 0)), (.067, (6, 0, 0)), (.20, (-2, 0, 0)), (.30, (-6, 0, 0)), (.45, (4, 0, 0))]+w+[(T, (0, 0, 0))], "loc": [(0, V()), (.067, V((0, -.03, 0))), (.25, V()), (T, V())]}
        idle[o] = {"rot": [(2.4*k/8, (1.6*math.sin(2*math.pi*k/8+s), 0, 2.5*math.sin(2*math.pi*k/8+s*.7))) for k in range(9)]}
    # ---- level 2: two blue pavises before the bow, gold on the trestles. Level 3: gilded wings over the bow, streamers at the winch
    X = []
    for s in (-1, 1):
        X += [place(pavise(h=.70), (s*.58, 1.90, TOP+.01), (7, 0, -s*20)), place(hewn(.20, .20, .05, c="gold", ch=.012, rough=.02, seed=2, kind="metal"), (s*.46, .10, TOP+.10)), place(hewn(.20, .20, .05, c="gold", ch=.012, rough=.02, seed=3, kind="metal"), (s*.46, -1.42, TOP+.10))]
        X += [place(cloth(.62, .26, seed=5+s, point=.10), (s*.135, -.66, Z-.02), (0, 0, -90*s))]
    lv = join(X, "Lv2"); parent(lv, base); Y = []
    for s in (-1, 1):
        for k, (l, a) in enumerate(((.62, 62), (.52, 40), (.40, 16))): Y.append(place(EP.feather(l, .20, .045, "gold", "ffe9ae"), (s*.13, by+.10, zc+.12+.02*k), (0, s*a, 0)))
    for o in Y: o.data.materials.clear(); o.data.materials.append(mat("metal"))
    l3 = join(Y+[place(ball(.10, detail=1, color="gold", kind="metal"), (0, by+.10, zc+.20))], "Lv3"); parent(l3, lv)
    for s, nm in ((-1, "StreamerL"), (1, "StreamerR")): p, k = pennant((s*.20, -1.80, Z+.92), .46, .17, 3, l3, nm, ang=200 if s < 0 else 200, ph=s); idle.update(k); m = cyl(.02, .82, (s*.20, -1.80, Z+.20), "gold", sides=6, kind="metal", bevel=0); m.name = nm+"Pole"; parent(m, l3)
    clip("idle", 2.4, idle, loop=True); clip("fire", T, parts); [linear(o, "rotation_euler") for o in (wh, )]; done("ballista")
def pavise(w=.40, h=.78):
    """A standing shield as tall as a man's chest, facing +Y, foot at z=0: blue boards in a gold frame, a star."""
    O = [(-.5, 0), (.5, 0), (.5, .84), (.30, .96), (0, 1), (-.30, .96), (-.5, .84)]; O = [(x*w, z*h) for x, z in O]; c = (0, .45*h); P = [(x-c[0], z-c[1]) for x, z in O]
    o = U.stack(P, [(1, -.03), (1.03, -.005), (1.03, .020), (.90, .032), (.86, .018), (.5, .045), (0, .055)], [OAKD, mul("gold", .8), "gold", mix("gold", "ffe9ae", .4), mul("gold", .8), "royal", "royal", mul("royal", 1.12)], bend=.6); return join([place(o, (0, 0, c[1])), place(star(.13, .042, .03, R2=.10), (0, .055, h*.52)), beam((0, -.03, 0), (0, -.03, h*.9), .06, .05, OAK, (0, 1, 0), 0, False)], "pavise")
def bolt(l=1.42, k=1.0):
    """The ballista's bolt along +Y from y=0: an ash shaft as thick as a wrist, a steel head, three blue vanes with gold thread."""
    r = .034*k; P = [tube([(0, 0, 0), (0, l-.26, 0)], [r, r], lambda p, n: mul("cf9f68", 1.15 if n.z > .3 else .85), 7), tube([(0, l-.36, 0), (0, l-.22, 0)], [r*1.5, r*1.25], "gold", 7, "metal"), tube([(0, .36, 0), (0, .40, 0)], [r*1.35, r*1.35], "gold", 7, "metal"), tube([(0, -.01, 0), (0, .04, 0)], [r*1.2, r*1.2], "iron", 6, "metal")]; mb = MB(); a, t = V((0, l-.24, 0)), V((0, l+.10, 0))
    for i in range(4):          # a four-edged point
        p, q = (V((math.cos(math.pi/2*(i+j)), 0, math.sin(math.pi/2*(i+j)))) for j in (0, 1)); w0, w1 = p*r*2.5+V((0, l-.14, 0)), q*r*2.5+V((0, l-.14, 0)); n = p+q; mb.face((w0, w1, t), mul(STEEL, 1.35 if n.z > 0 else .8), n+V((0, .3, 0))); mb.face((w0, w1, a), mul(STEEL, .7), n-V((0, 1, 0)))
    P.append(mb.obj("metal")); f = MB()
    for i in range(3):
        a = math.radians(90+120*i); n = V((math.cos(a), 0, math.sin(a))); t = n.cross(V((0, 1, 0))); q = [n*r*.7+V((0, .36, 0)), n*.13*k+V((0, .24, 0)), n*.145*k+V((0, .10, 0)), n*.14*k+V((0, -.03, 0)), n*r*.7+V((0, .03, 0))]
        for s in (1, -1): f.face([p+t*s*.007 for p in q], [mul("royal", .85), mul("royal", 1.25), mul("sky", 1.0), mul("sky", 1.05), mul("royal", .8)], t*s)
        f.face((q[1]-t*.007, q[1]+t*.007, q[3]+t*.007, q[3]-t*.007), "cloth_white", n)
    return P+[spare(f.obj())]
def proj_bolt(): join([place(o, (0, -.45, 0)) for o in bolt(.95, .92)], "Bolt"); shade_scene(ao=.25, ground=False); export("towers", "proj_bolt")
def proj_stone(): o = boulder(.155, 3); o.name = "Stone"; shade_scene(ao=.2, ground=False); export("towers", "proj_stone")
def boulder(r=.16, seed=1):
    """A hewn round stone: broad knocked planes, light edges."""
    R = random.Random(seed); bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r); D = []
    while len(D) < 9:
        d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1)))
        if .2 < d.length < 1 and all(d.normalized().dot(e) < .55 for e in D): D.append(d.normalized())
        elif R.random() < .02: break
    for v in bm.verts:
        for d in D: k = v.co.dot(d)-r*R.uniform(.80, .82); v.co -= d*max(0, k)
    c = tone("c9c3ba", .05, .6, R); return new_obj("boulder", bm, lambda p, n: mul(c, .80+.30*max(0, n.z)+.10*max(-.5, n.x)))
def linear(o, path):
    """Straight lines between the keys of one channel (wheels that turn on)."""
    for tr in o.animation_data.nla_tracks:
        for st in tr.strips:
            for la in st.action.layers:
                for s in la.strips:
                    for bag in s.channelbags:
                        for f in bag.fcurves:
                            if f.data_path == path:
                                for k in f.keyframe_points: k.interpolation = "LINEAR"
# ================================================================ ARCHER
def archer():
    """The approved archer tower, now with a front: a shooting gallery with a blue banner under a gabled roof whose golden arrow points where it looks, and tall closed boards at its back."""
    P = towers_py(); elf, arrow_parts = P["elf"], P["arrow_parts"]
    R = random.Random(11); hx = lambda r, a, z=0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z)); q6 = math.cos(math.pi/6); WD = OAK; back = (3, 4, 5)
    # Layout of both levels: door 270, windows 210 330 (90), buttresses on the corners, ivy round the right window, lantern on the deck edge between door and window
    # ---- the round marble shaft on its wide pale plinth
    shaft = round_wall(.49, .415, .17, .96, 5, 9, 5, .025, holes=[(253, 287, .60)], **M); foot = plinth(seed=4, moss=(222, 318)); b = [shaft, foot]; sk = Skin(b)
    b += [at_ang(door(.225, .45, seed=3, fan=True), .492, 270, .18), ring_stones(.405, .93, .055, 13, .055, seed=2), hoop(.425, .872, .05, 15, 15, "iron", seed=3)]
    for a in (210, 330, 90, 150, 30): b.append(against(window(.12, .26, seed=a), sk.at(a, .40), -.006))
    for a, z, l, d in ((234, .84, .3, (.15, 0, -1)), (60, .8, .36, (0, 0, -1)), (180, .78, .36, (.1, .2, -1))): b.append(crack(sk, sk.at(a, z), d, l, .014, R.random()))
    b += [ivy(sk, [(350, .17), (353, .42), (348, .68), (334, .8), (318, .86)], 46, .055, .055, 4), fern(hx(.585, 344, .18), .12, 6, .09, seed=5), moss(sk, sk.at(188, .34), .17, .06, 2)]
    # ---- the carved timber deck on six curled brackets (the hub closes the middle: the stand rocks when the bow fires)
    b.append(lathe([(.2, 1.1), (.2, 1.15), (.0, 1.151)], color="7a4f2c", sides=6, bevel=0))
    for k in range(6):
        a = 60*k; b.append(at_ang(corbel(.27, .25, .09, "wood", False, k), .435, a, 1.055))
        p, q = hx(.70, a, 1.095), hx(.70, a+60, 1.095); b += [beam(p, q, .085, .075, WD, cuts=2, rings=False, seed=k)]
        for j, d in enumerate((.18, .325, .47)): w = .148; L = 2*(d+w/2)*math.tan(math.pi/6)-.02; b.append(at_ang(plank(L, w-.008, .03, "wood_light" if (j+k) % 3 else "b07d4a", 1 if j else 0, 3 if j else 2, k*5+j), d+.012, a+30, 1.125))
        # breastwork: upright boards with cut tips, a rail lashed to the posts; tall at the back, none in front where the gallery opens
        for j in range(5 if k != 1 else 0):
            x = (j-2)*.112; h = (.31 if k in back else .17)+R.uniform(-.012, .03); c = tone(R.choice(("wood", "aa7846", "wood_light")), .1, .8, R); m = MB(); t = R.uniform(-.012, .012); P = [(-.05, 0), (.05, 0), (.05, h-.035), (t, h), (-.05, h-.035)]
            m.face([V((-x_, .016, z)) for x_, z in P], [mul(c, .7), mul(c, .7), c, mul(c, 1.2), c], (0, 1, 0)); m.face([V((-x_, -.012, z)) for x_, z in P], mul(c, .85), (0, -1, 0))
            for u in range(1, 5): A, B = P[u], P[(u+1) % 5]; m.face([V((-A[0], .016, A[1])), V((-B[0], .016, B[1])), V((-B[0], -.012, B[1])), V((-A[0], -.012, A[1]))], mul(c, 1.45 if u in (2, 3) else .7), (-(A[0]+B[0])/2, 0, .12 if u in (2, 3) else 0))
            grain(m, lambda a_, b_: V((-b_, .0185, a_)), h*.8, .09, 1, c, R); b.append(at_ang(place(m.obj(), (x, 0, 0)), .70*q6-.03, a+30, 1.13))
        rz = 1.385 if k in back else 1.262
        if k != 1: b.append(beam(hx(.675, a, rz), hx(.675, a+60, rz), .056, .04, "cf9f68", cuts=1, rings=False, seed=k+9))
        ph = 1.45 if k in (4, 5) else 1.33; b += [beam(hx(.695, a, 1.03), hx(.695, a, ph), .1, None, WD, hx(1, a), 0, False, k), strap(hx(.695, a, 1.095), UP, .1, None, .075, "iron", hx(1, a)), place(place(cap_stone(.125, .125, .05, "wood_light", "vc"), (0, -.0625, .02)), hx(.695, a, ph-.005), (0, 0, a)), place(cone(.055, .06, (0, 0, 0), "wood_light", 4, bevel=0, spin=.5), hx(.695, a, ph+.035), (0, 0, a))]
        # roof posts under the ridges: from the camera side the view between them stays open
        b += [beam(hx(.40, a, 1.14), hx(.40, a, 2.12), .058, None, WD, hx(1, a), 1, False, k+20), strap(hx(.40, a, 1.2), UP, .058, None, .04, "iron", hx(1, a), False), lash(hx(.40, a, 1.92), UP, .034, 3, .016, 8, True)]
    # ---- the front: a gallery that juts out like a bow of a ship, blue boards, a banner under it
    y0, y1, w0, w1 = .585, .90, .345, .245
    for i in range(3): t = (i+.5)/3; b.append(place(plank(2*(w0+(w1-w0)*t)-.02, .10, .03, "wood_light" if i % 2 else "b07d4a", 1, 2, i+60), (0, y0+(y1-y0)*t, 1.125)))
    for s in (-1, 1):
        b += [beam((s*w0, y0, 1.095), (s*w1, y1, 1.095), .085, .075, WD, cuts=1, rings=False, seed=s), place(corbel(.40, .30, .08, "wood", False, 5+s), (s*.17, .37, 1.055)), beam((s*w1, y1, 1.03), (s*w1, y1, 1.31), .09, None, WD, (0, 1, 0), 0, False, s), strap((s*w1, y1, 1.095), UP, .09, None, .07, "iron", (0, 1, 0)), place(place(cap_stone(.115, .115, .045, "gold", "metal"), (0, -.0575, .02)), (s*w1, y1, 1.30)), place(cone(.055, .07, (0, 0, 0), "gold", 4, bevel=0, kind="metal", spin=.5), (s*w1, y1, 1.34))]
        q = cbox((.30, .028, .125), color=lambda p, n: mul("royal", 1.2 if n.z > .5 else .95), ch=.008); a_ = math.degrees(math.atan2(y1-y0, w1-w0)); b.append(place(q, (s*(w0+w1)/2, (y0+y1)/2, 1.14), (0, 0, s*a_)))
    b += [beam((-w1, y1, 1.095), (w1, y1, 1.095), .085, .075, WD, cuts=1, rings=False, seed=8), place(cbox((2*w1-.06, .03, .125), color=lambda p, n: mul("royal", 1.2 if n.z > .5 else .95), ch=.008), (0, y1, 1.14)), beam((-w1, y1, 1.275), (w1, y1, 1.275), .06, .03, "gold", cuts=0, rings=False), place(cloth(.36, .42, seed=3, point=.12), (0, y1+.045, 1.10))]
    vis = gable_roof(.38, .66, 2.045, .20, 3, .13, .055, 4, gable=None, fin=False); b.append(place(vis, (0, .50, 0), (0, 0, 90))); sk2 = 2.045+.012+.20/.19*(.19+.045)
    b += [aim(lathe([(0, -.10), (.022, -.10), (.020, .02), (.075, .02), (0, .22)], color="gold", sides=4, bevel=0, kind="metal"), (0, .90, sk2+.02), (0, 1, 0))]
    for s in (-1, 1): b += [beam((s*.19, .33, 1.74), (s*.19, .70, 2.05), .045, None, WD, (1, 0, 0), 0, False, s), beam((s*.19, .30, 2.045), (s*.19, .84, 2.045), .045, .04, WD, cuts=0, rings=False, seed=s)]
    # ---- the great blue roof, small and high so the archer shows; a golden arrow for a spire
    b.append(tiled_roof(.47, 2.09, .54, 6, 6, .15, 1.3, seed=6, rw=.042, chip=.14, slip=.07))
    b += [lathe([(.06, 2.56), (.04, 2.61), (.02, 2.64), (.018, 2.78)], color="gold", sides=6, bevel=0, kind="metal"), ball(.036, (0, 0, 2.67), "gold", (1, 1, .8), 1, kind="metal"), aim(lathe([(.02, 0), (.065, .035), (0, .18)], color="gold", sides=4, bevel=0, kind="metal"), (0, 0, 2.76), UP)]
    if "--count" in sys.argv: print("NOTE", sorted(((sum(len(p.vertices)-2 for p in o.data.polygons), o.name) for o in b), reverse=True)[:14])
    base = strip_down(join(b, "Base"), -.8)
    # ---- the turning head: ONE great ivory bow on a dark wooden stand, the elf at the grip
    head = empty("Head", (0, 0, 1.16)); zc = 1.47; dk = "5a3a22"
    st = [lathe([(.13, 1.15), (.13, 1.18), (.07, 1.21), (.05, 1.3), (.05, zc-.06), (.085, zc-.045)], color=dk, sides=8, bevel=0), lathe([(.05, 1.3), (.07, 1.31), (.07, 1.345), (.05, 1.355)], color="gold", sides=8, bevel=0, kind="metal")]
    st += [beam((0, -.14, zc-.02), (0, .66, zc-.02), .085, .07, dk, cuts=1, rings=False, seed=2), strap((0, .1, zc-.02), (0, 1, 0), .085, .07, .04, "iron"), strap((0, .47, zc-.02), (0, 1, 0), .085, .07, .04, "iron")]
    st += [place(hewn(.17, .13, .16, c="gold", rough=.03, ch=.03, seed=1, kind="metal"), (0, .66, zc-.08))]
    bow = join(st+elf(), "Bow"); parent(bow, head); muz = empty("Muzzle", (0, .85, zc), head); parts = {}; g0 = V((0, .66, zc))
    K = [V(p) for p in ((0, .66, 0), (.2, .735, 0), (.45, .71, .0), (.68, .55, .0), (.84, .32, .0), (.93, .15, .0), (1.02, .14, .0), (1.05, .25, .0))]
    def curve(t):          # one smooth line through the points
        t = max(0, min(len(K)-1.0001, t)); i = int(t); f = t-i; a, b_, c, d = K[max(0, i-1)], K[i], K[i+1], K[min(len(K)-1, i+2)]; return (b_*2+(c-a)*f+(a*2-b_*5+c*4-d)*f*f+(b_*3-a-c*3+d)*f*f*f)*.5
    rad = lambda t: np.interp(t, (0, .8, 2, 3.5, 4.6, 5.4, 6.4, 7), (.07, .088, .084, .066, .05, .044, .032, .012))
    for s, nm in ((1, "LimbR"), (-1, "LimbL")):
        at = lambda t: (lambda p: V((s*p.x, p.y, zc)))(curve(t)); run = lambda a, b_, n, f, cc, kind="vc", sd=8: tube([at(a+(b_-a)*i/n) for i in range(n+1)], [rad(a+(b_-a)*i/n)*f(i/n) for i in range(n+1)], cc, sd, kind); iv = lambda p, n: mul("f3ead6", 1.06 if n.z > .3 else .92 if n.z > -.3 else .72)
        g = [run(.15, 5.5, 15, lambda f: 1, iv), run(5.3, 7, 6, lambda f: 1.22-.1*f, "gold", "metal", 6), run(1.7, 2.75, 4, lambda f: 1.12+.07*math.sin(math.pi*f), lambda p, n: mul("royal", 1.15 if n.z > .3 else .8))]
        l = join(g, nm); pivot(l, g0); parent(l, bow); tip = at(5.5); nock = V((0, -.03, zc)); g = join([tube([tip, nock], [.011, .011], "snow", 4)], "String"+nm[-1]); pivot(g, tip); parent(g, l)
        # released: limbs spring forward by 14 deg, the string straightens
        dl = 14*s; rt = Matrix.Rotation(math.radians(dl), 3, "Z") @ (tip-g0)+g0; L = (nock-tip).length; want = V((0, rt.y+.0, zc))-rt
        ang = math.degrees(math.atan2(want.y, want.x)-math.atan2((nock-tip).y, (nock-tip).x)); ang = (ang+180) % 360-180-dl
        parts[l] = {"rot": [(0, (0,0,0)), (.05, (0,0,dl)), (.1, (0,0,dl*.7)), (.2, (0,0,dl*.85)), (.4, (0,0,0))]}
        parts[g] = {"rot": [(0, (0,0,0)), (.05, (0,0,ang)), (.1, (0,0,ang*.8)), (.2, (0,0,ang*.85)), (.4, (0,0,0))], "scale": [(0, 1), (.05, want.length/L), (.2, want.length/L), (.4, 1)]}
    ar = arrow_parts(.98); [place(o, (0, -.02, zc+.055)) for o in ar]; ar = join(ar, "Arrow"); pivot(ar, (0, .3, zc+.04)); parent(ar, bow)
    parts[ar] = {"loc": [(0, (0,0,0)), (.03, (0,.25,0)), (.04, (0,0,0)), (.4, (0,0,0))], "scale": [(0, 1), (.03, 1), (.04, .001), (.26, .001), (.38, 1), (.4, 1)]}
    parts[bow] = {"rot": [(0, (0,0,0)), (.05, (5,0,0)), (.16, (-2,0,0)), (.3, (0,0,0)), (.4, (0,0,0))], "loc": [(0, (0,0,0)), (.05, (0,-.07,.01)), (.2, (0,.01,0)), (.4, (0,0,0))]}
    # ---- level 2: marble buttresses with gold caps, banners from the rail, a gold crown on the eave and a tall lit storey with its own roof
    L = []
    for k in range(6):
        a = 60*k; S = [hewn(.17, .22, .22, (0, .125, .10), "f3ede1", ch=.015, rough=.05, seed=k), hewn(.155, .19, .2, (0, .11, .315), "f7f2e8", ch=.014, rough=.05, seed=k+9), hewn(.14, .15, .16, (0, .085, .51), "f7f2e8", ch=.013, rough=.05, seed=k+20), hewn(.165, .19, .05, (0, .1, .665), "gold", ch=.014, rough=.02, seed=k, kind="metal"), place(cone(.075, .11, (0, 0, 0), "gold", 4, bevel=0, kind="metal", spin=.5), (0, .1, .71))]
        L.append(at_ang(join(S, "bt"), .47, a, 0))
        if k in (0, 2): L.append(at_ang(cloth(.3, .44, seed=k+3, point=.09), .70*q6+.045, a+30, 1.2))
        if k in (3, 5): L.append(at_ang(place(shield(.26, .32, False), rot=(-4, 0, 0)), .70*q6+.03, a+30, 1.24))
        L.append(at_ang(crest(.47, .05, .1, 3), .47*q6+.012, a+30, 2.07))
        L.append(at_ang(window(.13, .27, "gold", seed=k), .262*q6+.012, a+30, 2.33))
    L += [ring_wall([hx(.262, 60*k)[:2] for k in range(6)], None, 2.2, 2.66, 3, .16, 7, depth=.018, bevel=.009, c="f7f2e8", lo=True), hoop(.27, 2.28, .035, 6, 0, d=.022), tiled_roof(.345, 2.65, .48, 6, 5, .135, 1.3, seed=8, rw=.042)]
    L += [lathe([(.045, 3.07), (.034, 3.12), (.018, 3.14), (.016, 3.3)], color="gold", sides=6, bevel=0, kind="metal"), ball(.04, (0, 0, 3.16), "gold", (1, 1, .8), 1, kind="metal"), place(star(.12, .042, .045, R2=.08), (0, 0, 3.34))]
    lv = join(L, "Lv2"); parent(lv, base)
    # ---- level 3: two little blue-roofed turrets at the back corners, a golden star over the gallery
    L = []
    for a in (240, 300): p = hx(.64, a); L += [place(o, (p.x, p.y, 0)) for o in (lathe([(.02, .66), (.07, .72), (.15, .90), (.185, .98), (.185, 1.03), (.16, 1.03)], color=lambda p, n: mul("f3ede1", 1.0 if n.z > -.3 else .82), sides=10, bevel=0), round_wall(.158, .150, 1.03, 1.78, 4, 5, a, depth=.014, bevel=.008, lo=True, **M), hoop(.158, 1.70, .05, 10, 0, d=.02), tiled_roof(.235, 1.77, .46, 0, 4, .145, 1.2, seed=a), finial(2.20, .62), place(window(.075, .19, "gold", seed=a), hx(.150, a, 1.28), (0, 0, a-90)))]
    L += [place(star(.17, .055, .045, R2=.115), (0, .84, sk2+.24)), cyl(.016, .16, (0, .84, sk2-.02), "gold", sides=6, kind="metal", bevel=0)]
    parent(join(L, "Lv3"), lv); pn, idle = pennant((.02, 0, 3.23), .38, .13, 3, lv, ang=20)
    # ---- one small living thing at level 1: a lantern swinging from an iron arm on the deck edge
    hk = hx(.74, 335, 1.03); ln = lantern(1.1); place(ln, hk); pivot(ln, hk); parent(ln, base); T = 2.4; idle[ln] = {"rot": [(T*k/8, (9*math.sin(2*math.pi*k/8), 6*math.sin(2*math.pi*k/8+1.1), 0)) for k in range(9)]}
    clip("idle", T, idle, loop=True); clip("fire", .4, parts)
    done("archer")
# ================================================================ finish
def done(name):
    """Contact shade, triangle count, export. Pictures: look.py."""
    shade_big(reach=.8, ao=.5); n = lambda o: (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(n(c) for c in o.children)
    print("NOTE", name, {o.name: n(o) for o in bpy.context.scene.objects if n(o) and (o.parent is None or o.name in ("Lv2", "Lv3"))}, "parts:", sum(o.type == "MESH" for o in bpy.context.scene.objects)); 
    export("towers", name)
ALL = dict(archer=archer, pikes=pikes, mangonel=mangonel, ballista=ballista, proj_stone=proj_stone, proj_bolt=proj_bolt)
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(ALL))
    for n in only: RND.seed(7); reset(); ALL[n]()
