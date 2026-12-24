"""Little Trebuchet, the Humans' small thrower of dead farm animals: a slim oak trebuchet along the four hexagons, a cream stone for its weight; on its right a sty with a heap of stiff pigs and the farm hand who lays them in the sling.
    python art/build.py littletreb.py [--only=tower,proj]              the tower and what flies (proj_pig, proj_cow, proj_goat)
    python art/build.py trim_a.py --only=little_trebuchet --check       its six upgrade parts (treb_trim below)
    python art/build.py look.py --out=x "--put=little_trebuchet@0,0+3^aba" --anim=fire --times=0,.2,.33,.8,1.2,1.6
It never turns (no Head). Everything but the Foot is made looking north and hangs under Base, which is turned 30 degrees to the front of its ground: at(...) does the same for the upgrade parts.
Parts that move: Arm > Weight, Sling. Shot = the animal, in the sling or in the farm hand's arms, on it ShotPig, ShotCow, ShotGoat (two goats): the scripts show one of them. Loader > LegL LegR Torso > Skull ArmL>ForeL ArmR>ForeR. Winch, Catch (the rope that holds the arm down).
Joints without a body, for the upgrades: Flies (round the heap), Stink (the vapour over the barrow), Mate (the second loader). Muzzle = the animal as the sling opens, at .35 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big
import units as U, spear as S, drill
from spear import put, rail, lit, knob, smooth
OAK, OAKD, OAKL, IRON_ = "a06c3a", "6f4727", "c79558", "5a5f70"; CREAM = "f7f2e8"; ASH = "dcb277"; SICK = "86c93a"
SHAPE = "little_trebuchet"; TURN = -30.0          # the front of its ground, for Blender
T, TI, GO = 2.2, 2.4, .35          # "fire", "idle", the moment the sling opens
AX = V((0, .35, 1.46)); LA, LB, LS = 1.75, .58, .68; A0, S0 = 208.0, 331.0          # the axle; long arm, short arm, sling; how arm and sling lie at rest (degrees, 0 = to the front, 90 = up)
HEAP = V((1.02, .06, TOP)); BARROW = V((-1.06, -.02, TOP)); HOME = V((.66, -.66, TOP)); MATE = V((-.68, -.72, TOP))
di = lambda a: V((0, math.cos(math.radians(a)), math.sin(math.radians(a))))
TIP = AX+di(A0)*LA; POUCH = TIP+di(S0)*LS
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
R30 = Matrix.Rotation(math.radians(TURN), 4, "Z")
def world(L):
    """From the frame of the machine into that of the ground."""
    for o in L: o.data.transform(R30)
    return L
# ================================================================ the animals: stiff, round, cross-eyed, four legs like table legs. +Y = the head, legs down, the middle of the belly at the origin
def dome(p, d, r, c, h=.75, n=7): return aim(lathe([(r, 0), (r*.74, r*h*.7), (0, r*h)], color=c, sides=n, bevel=0), p, d)
def eyes(x, y, z, r, d=(.30, 1, .55), n=7):
    """Two great white eyes that look at each other."""
    b = []
    for s in (-1, 1): e = V((s*d[0], d[1], d[2])).normalized(); p = V((s*x, y, z)); b += [dome(p, e, r, "fffdf4", .75, n), dome(p+e*r*.52+V((-s*r*.40, r*.16, -r*.10)), (e+V((-s*.5, .1, 0))), r*.46, "1c1a20", .8, n-2)]
    return b
def trunk(R, c, n=9):
    """A body through rings [(y, half width, half height, middle height)], back lighter than belly."""
    return U.loft([(y, a, b, 0, z) for y, a, b, z in R], c, n, axis="y")
def legs(X, Y, z, l, r, c, hoof, spread=1.35, n=5):
    b = []
    for y, k in Y:
        for s in (-1, 1): p, q = V((s*X, y, z)), V((s*X*spread, y+k, z-l)); m = p.lerp(q, .74); b.append(tube([p, m, q], [r, r*.84, r*.98], lambda f, u, zz=m.z-.002: col(hoof) if f.z < zz else col(c(f, u)), n))
    return b
def ear(p, d, l, w, c, n=(0, 1, 0)):
    """A flat ear that hangs out along d."""
    p, d = V(p), V(d).normalized(); s = d.cross(V(n)).normalized()*w; f = d.cross(s).normalized()*w*.35; mb = MB(); A = [p, p+d*l*.5+s+f, p+d*l, p+d*l*.5-s+f]
    for k in (1, -1): mb.face([a+f*.12*k for a in A], mul(c, 1.05 if k > 0 else .8), f*k)
    return mb.obj()
def pig(c="f7b2ae", low=False):
    sh = lambda p, n: mul(c, 1.10 if n.z > .5 else 1.0 if n.z > -.4 else .93); dk = mix(c, "d2606a", .45)
    b = [trunk([(-.235, .05, .05, .02), (-.200, .115, .118, 0), (-.095, .174, .174, -.005), (.055, .178, .176, -.01), (.165, .130, .134, .005), (.225, .122, .124, .02), (.285, .098, .100, .02)], sh, 7 if low else 9)]
    b += [aim(lathe([(.056, 0), (.062, .062), (.046, .074)], color=lambda p, n: mul(dk, 1.15 if n.z > .8 else .95), sides=7, bevel=0), (0, .275, -.018), (0, 1, .04))]
    b += ([U.bx((.056, .010, .020), (0, .349, -.024), "7c2c38", bevel=0)] if low else [U.bx((.016, .012, .026), (s*.020, .349, -.026), "7c2c38", bevel=0) for s in (-1, 1)])+eyes(.056, .272, .066, .048, (.12, 1, .22), 6 if low else 7)+[ear((s*.075, .180, .125), (s*.9, .15, .30), .13, .048, dk, (0, .5, 1)) for s in (-1, 1)]+legs(.095, ((-.125, -.035), (.115, .035)), -.10, .215, .044, sh, "6d3a38", n=4 if low else 5)
    b += [tube([(.030, .275, -.065), (.050, .325, -.090), (.062, .322, -.145)], [.016, .020, .017], "d84a62", 4)]          # his tongue hangs out
    if not low: b.append(tube([V((.030*math.sin(k*1.5), -.225-.014*k, .055+.030*math.cos(k*1.5))) for k in range(7)], [.013]*6+[.006], dk, 3))
    return b
def cow(low=False):
    spots = [(V(p), r) for p, r in (((.16, -.12, .10), .135), ((-.15, .06, .13), .125), ((-.17, -.19, -.02), .11), ((.14, .15, .02), .10), ((-.02, -.27, .10), .09))]; sh = lambda p, n: mul("4a3026" if any((p-q).length < r for q, r in spots) else "fbf6ea", 1.06 if n.z > .4 else .95 if n.z > -.4 else .88); W = "fbf6ea"; mz = "efab9e"
    b = [trunk([(-.295, .06, .07, .03), (-.255, .140, .145, .01), (-.170, .185, .185, 0), (-.060, .205, .205, -.01), (.080, .203, .200, -.005), (.180, .160, .162, .01), (.225, .115, .125, .045)], sh, 10)]
    b += [trunk([(.190, .070, .075, .085), (.240, .104, .106, .095), (.345, .096, .096, .080)], lambda p, n: mul("4a3026" if p.x > .02 and p.y < .34 else W, 1.0), 8), trunk([(.340, .070, .060, .035), (.375, .092, .070, .025), (.440, .080, .058, .022)], lambda p, n: mul(mz, 1.06 if n.z > 0 else .92), 8)]
    b += [U.bx((.018, .012, .024), (s*.034, .441, .030), "7c3a38", bevel=0) for s in (-1, 1)]+eyes(.054, .338, .128, .049, (.12, 1, .25))+[ear((s*.085, .235, .125), (s, -.05, -.10), .135, .045, "4a3026" if s > 0 else W, (0, .5, 1)) for s in (-1, 1)]
    b += [tube([(s*.050, .240, .185), (s*.115, .235, .215), (s*.130, .245, .285)], [.026, .021, .005], "efe2bd", 5) for s in (-1, 1)]+legs(.110, ((-.165, -.035), (.130, .035)), -.12, .245, .050, lambda p, n: mul(W, 1.0 if n.z > -.3 else .9), "3c2a24")
    b += [dome((0, -.115, -.180), (0, 0, -1), .085, mz)]+[tube([(s*.03, -.115+q, -.235), (s*.035, -.115+q, -.280)], [.016, .012], "e58f86", 4) for s in (-1, 1) for q in (0,)]
    b += [tube([(0, -.285, .07), (.025, -.335, .06), (.045, -.350, -.03)], [.016, .013, .011], W, 4), tube([(.045, -.350, -.02), (.050, -.352, -.075), (.048, -.348, -.115)], [.014, .028, .006], "4a3026", 5), tube([(-.028, .415, -.012), (-.045, .450, -.045), (-.055, .445, -.105)], [.018, .023, .019], "d84a62", 4)]
    b += [aim(lathe([(.120, 0), (.136, .004), (.136, .032), (.118, .036)], color=lit("royal", 1.2, .9), sides=9, bevel=0), (0, .195, .050), (0, 1, .15)), place(lathe([(.030, -.045), (.026, -.01), (.012, .012), (0, .014)], color="gold", sides=7, bevel=0, kind="metal"), (0, .215, -.085))]          # a blue collar, a gold bell
    return b
def goat(c="f3ecdf", low=False):
    sh = lambda p, n: mul("8a6a4c" if p.z > .075 and p.y < .16 else c, 1.08 if n.z > .4 else .98 if n.z > -.4 else .88); H = "7a6650"
    b = [trunk([(-.225, .045, .050, .03), (-.190, .100, .108, .01), (-.090, .128, .138, 0), (.040, .130, .140, -.005), (.130, .105, .118, .01), (.180, .060, .070, .055)], sh, 7 if low else 8), tube([(0, .125, .03), (0, .195, .125), (0, .225, .175)], [.080, .062, .058], sh, 6)]
    b += [trunk([(.165, .040, .045, .190), (.205, .070, .070, .195), (.270, .062, .060, .178), (.345, .042, .040, .148), (.365, .024, .024, .143)], lambda p, n: mul(c if p.y > .24 else "8a6a4c", 1.05 if n.z > 0 else .9), 7), U.bx((.036, .014, .018), (0, .362, .146), "6b4038", bevel=0)]
    b += eyes(.044, .262, .212, .042, (.30, 1, .35), 6)+[ear((s*.058, .200, .205), (s, -.1, -.35), .105, .032, c, (0, .5, 1)) for s in (-1, 1)]+[tube([(s*.030, .205, .245), (s*.045, .175, .325), (s*.065, .095, .355), (s*.080, .040, .310)], [.024, .021, .016, .005], lambda p, n: mul(H, 1.25 if int(p.y*60) % 2 else .85), 4) for s in (-1, 1)]
    b += [tube([(0, .315, .118), (0, .320, .065), (0, .300, .020)], [.026, .020, .003], "fffaf0", 5), tube([(.020, .345, .130), (.040, .372, .110), (.052, .365, .062)], [.012, .016, .013], "d84a62", 4), tube([(0, -.21, .06), (0, -.26, .13), (0, -.245, .165)], [.022, .026, .004], "fffaf0", 5)]
    return b+legs(.070, ((-.135, -.030), (.095, .030)), -.08, .245, .032, lambda p, n: mul(c, 1.0 if n.z > -.3 else .9), "3c2a24", 1.5, 4)
def on_back(L, p, yaw=0.0, side=0.0, k=1.0, nod=0.0): return [place(place(o, rot=(0, side, 0), scale=k), p, (180+nod, 0, yaw)) for o in L]          # legs in the air, the head toward -Y (yaw turns it on)
# where the five pigs of the heap lie: place, turn, roll, nod
LIE = [((-.20, -.20, .170), 6, 12, 0), ((.23, -.16, .170), 40, -16, 0), ((.02, .24, .170), 96, 6, 0), ((.02, -.08, .465), 26, 168, 10), ((.02, .24, .490), 74, -30, 6)]
def heap(): return [o for i, (p, y, s, n) in enumerate(LIE) for o in on_back(pig(("f7b2ae", "f2a7a4", "fac2b2", "f5a9ac", "fbc3bd")[i], i < 3), HEAP+V(p), y, s, 1.0, n)]
# ================================================================ the farm hand: straw hat, leather apron, a peg on his nose
def fellow(hat="straw", coat="royal"):
    """{part: its pieces} on the joints of the squire (art/spear.py), broader, with a paunch."""
    H = S.HIP; P = {}; tb = lambda R_, c: spare(lathe(R_, color=lambda p, n: mul("8a5a34" if p.y > .02 and abs(p.x) < .085 else c, 1.12 if n.z > .3 else 1.0 if n.x < .2 else .86), sides=10, bevel=0))
    P["Loader"] = [place(tb([(-.135, .172), (-.11, .168), (0, .138), (.05, .130)], coat), scale=(1, .86, 1))]
    for s, n in ((-1, "LegL"), (1, "LegR")): P[n] = [tube([(0, 0, .02), (s*.014, .010, -.12), (s*.018, .004, -.20)], [.064, .056, .050], "7a5638", 6), U.bx((.100, .175, .080), (s*.020, .028, -H), "4a2d19", (0, 0, -s*12), .018, (.85, .8))]
    P["Torso"] = [place(tb([(.02, .134), (.10, .158), (.19, .150), (.26, .110), (.295, .060)], coat), scale=(1, .88, 1)), place(lathe([(.030, .140), (.036, .150), (.072, .156), (.078, .150)], color="4a2d19", sides=10, bevel=0), scale=(1, .88, 1)), U.bx((.05, .02, .045), (0, .136, .030), "gold", bevel=0, kind="metal"), place(torus(.070, .026, color="f3ead6", seg=8, sides=3, kind="vc"), (0, 0, .292))]
    sk = mix("skin", "f0b48c", .4); h = "8a4f22"
    P["Skull"] = [ball(.098, (0, .012, .100), sk, (.98, .98, 1.0), 1), aim(lathe([(.028, 0), (.034, .03), (.022, .058), (0, .064)], color=mix("skin", "e0705a", .45), sides=6, bevel=0), (0, .095, .090), (0, 1, .1))]+[U.bx((.020, .010, .026), (s*.040, .100, .115), "3a2517", bevel=0) for s in (-1, 1)]+[lathe([(.075, .040), (.106, .120)], (0, -.020, 0), h, 8, bevel=0)]
    P["Skull"] += [U.bx((.020, .125, .030), (s*.020, .175, .092), "fbeec4", (12, 0, s*7), 0) for s in (-1, 1)]+[tube([(-.036, .150, .108), (.036, .150, .108)], [.013, .013], IRON_, 4, "metal")]+[tube([(s*.006, .106, .054), (s*.050, .098, .040), (s*.078, .080, .058)], [.018, .016, .004], h, 4) for s in (-1, 1)]          # the peg, his moustache
    st = lambda p, n: mul("f0c75e", (1.12 if n.z > .2 else .80)*(1.0 if int(math.degrees(math.atan2(p.y, p.x))/20) % 2 else .93))
    if hat == "straw": P["Skull"] += [place(place(o, (0, .02, -.14), (22, 0, 0)), (0, -.02, .14)) for o in (lathe([(.106, .136), (.180, .122), (.188, .130), (.112, .158), (.100, .215), (.060, .238), (0, .242)], (0, -.005, 0), st, 12, bevel=0), lathe([(.113, .156), (.115, .160), (.109, .186), (.104, .186)], (0, -.005, 0), lit("royal", 1.35, .95), 12, bevel=0))]
    else: P["Skull"] += [lathe([(.106, .118), (.120, .135), (.112, .178), (.075, .215), (0, .228)], (0, -.012, 0), lit(coat, 1.35, .95), 10, bevel=0), tube([(0, -.05, .215), (0, -.14, .215), (0, -.18, .14)], [.050, .034, .006], lit(coat, 1.3, .9), 6), lathe([(.112, .108), (.122, .114), (.122, .138), (.112, .144)], (0, -.012, 0), "gold", 10, bevel=0, kind="metal")]
    for a, f in (("ArmL", "ForeL"), ("ArmR", "ForeR")): P[a] = [tube([(0, 0, -.052), (0, 0, -.02), (0, 0, S.L1)], [.034, .060, .050], lit("f3ead6", 1.05, .86), 7)]; P[f] = [tube([(0, 0, -.015), (0, 0, .045)], [.054, .050], lit("fffaf0", 1.05, .86), 6), tube([(0, 0, .03), (0, 0, S.L2*.95)], [.038, .034], sk, 6), tube([(0, 0, S.L2-.038), (0, 0, S.L2+.005), (0, 0, S.L2+.040)], [.034, .044, .026], lit(sk, 1.08, .95), 6)]
    return P
TREE = dict(Loader=None, LegL="Loader", LegR="Loader", Torso="Loader", Skull="Torso", ArmL="Torso", ForeL="ArmL", ArmR="Torso", ForeR="ArmR")
STAND = dict(x=0, y=0, up=0, yaw=158, lean=9, twist=0, side=0, hr=(.185, .055, .035), hl=(-.185, .055, .035), step=0, look=0)          # hands on his hips
# x, y = how far he has gone; step = the turn of his legs in half strides; hands from the hip, in the frame of his body
WORK = [(0, STAND), (.10, dict(yaw=70, lean=6, hr=(.13, .13, .40), hl=(-.13, .13, .40))), (.22, dict(yaw=28, up=-.05, lean=-14, hr=(.10, .07, .42), hl=(-.10, .07, .42))), (.35, dict(yaw=10, up=-.02, lean=16, hr=(.13, .12, .54), hl=(-.18, .05, .05), look=0)), (.47, dict(yaw=0, up=.05, lean=10, hr=(.12, .10, .56), hl=(-.20, .05, .30))),
    (.60, dict(yaw=-22, up=0, lean=-14, x=.07, y=.07, hr=(.13, .24, .16), hl=(-.13, .24, .16), step=1, look=.6)), (.72, dict(yaw=-42, up=-.05, lean=-46, x=.13, y=.13, hr=(.12, .27, .17), hl=(-.12, .27, .17), step=2, look=.2)), (.80, dict(up=-.05, lean=-42, hr=(.12, .26, .17), hl=(-.12, .26, .17))), (1.00, dict(yaw=-10, up=0, lean=16, hr=(.12, .22, .14), hl=(-.12, .22, .14), step=2)),
    (1.24, dict(yaw=62, lean=15, x=.03, y=.07, hr=(.12, .22, .16), hl=(-.12, .22, .16), step=4, look=.5)), (1.42, dict(yaw=90, lean=6, x=-.14, y=.05, hr=(.11, .24, .17), hl=(-.11, .24, .17), step=5)), (1.58, dict(yaw=90, up=-.04, lean=-34, x=-.19, y=.05, hr=(.11, .27, .18), hl=(-.11, .27, .18), step=5, look=.2)), (1.68, dict(yaw=92, up=-.03, lean=-24, x=-.17, hr=(.15, .24, .20), hl=(-.15, .24, .20))),
    (1.86, dict(yaw=118, up=0, lean=4, x=-.07, y=.02, hr=(.20, .10, .22), hl=(-.20, .10, .22), step=6)), (2.05, dict(STAND, step=7)), (T, dict(STAND, step=7))]
GRAB, LAID = .78, 1.60
def full(K):
    out = []; last = dict(STAND)
    for t, k in K: last = {**last, **k}; out.append((t, last))
    return out
def pose_at(K, t):
    p = {c: smooth([(q, k[c]) for q, k in K], t) for c in STAND}; return {c: (V(v) if len(v) > 1 else float(v[0])) for c, v in p.items()}
def joints(p, home, breath=0.0):
    q = {**p, "go": 0, "sp": V((0, 0, 1))}; J = S.joints(q, home+V((p["x"], p["y"], p["up"])), breath); del J["Spear"]; J["Loader"] = J.pop("Squire"); Y = S.rot(p["yaw"], "Z"); w = math.sin(math.pi*p["step"])
    for s, n in ((-1, "LegL"), (1, "LegR")): J[n] = (J[n][0], Y @ S.rot(s*30*w, "X")); 
    return J
def hands(J): return [J[n][0]+J[n][1] @ V((0, 0, S.L2)) for n in ("ForeL", "ForeR")]
def turned(L, q, R): return S.turned(L, q, R)
def raise_him(P, home, par):
    J = joints(pose_at(full([(0, STAND)]), 0), home); O = {}
    for n, u in TREE.items(): q, R = J[n]; O[n] = join(turned(P[n], q, R), n); pivot(O[n], q); parent(O[n], O[u] if u else par)
    return O
def moves(O, home, K, length, breath=None):
    """Keys for every joint, one a frame (as spear.moves)."""
    J0 = joints(pose_at(K, 0), home); ks = {o: {"rot": [], "loc": []} for o in O.values()}; last = {}
    for f in range(round(length*FPS)+1):
        t = f/FPS; J = joints(pose_at(K, t), home, breath(t) if breath else 0)
        for n, o in O.items():
            u = TREE[n]; Dn = J[n][1] @ J0[n][1].inverted()
            if u: Du = J[u][1] @ J0[u][1].inverted(); Dn = Du.inverted() @ Dn; off = Du.inverted() @ (J[n][0]-J[u][0])-(J0[n][0]-J0[u][0])
            else: off = J[n][0]-J0[n][0]
            e = Dn.to_euler("XYZ", last[n]) if n in last else Dn.to_euler("XYZ"); last[n] = e; ks[o]["rot"].append((t, [math.degrees(a) for a in e])); ks[o]["loc"].append((t, off))
    for ch in ks.values():
        if all(V(v).length < 1e-4 for _, v in ch["loc"]): del ch["loc"]
    return ks
# ================================================================ the machine
ARM = [(0, A0), (.07, 205), (.15, 187), (.23, 152), (.30, 116), (.35, 95), (.42, 70), (.52, 51), (.62, 47), (.80, 76), (.92, 70), (1.42, A0-1), (1.50, A0), (T, A0)]
SLING = [(0, 331), (.07, 320), (.15, 284), (.23, 216), (.30, 142), (.35, 99), (.42, 40), (.52, -20), (.70, -112), (.90, -76), (1.10, -98), (1.34, -84), (1.50, -29), (T, -29)]
BOX = [(0, 0), (.10, 5), (.24, -10), (.40, -24), (.60, 20), (.88, -13), (1.15, 8), (1.45, -3), (1.8, 0), (T, 0)]
val = lambda K, t: float(smooth(K, t)[0])
def little_trebuchet():
    foot = pave(SHAPE); b = []; X = .42; z0 = TOP+.12
    # ---- blocks of cream stone, two long sills on them, cross timbers
    for y, w in ((1.72, .24), (.98, .30), (-.28, .30), (-1.72, .24)):
        for s in (-1, 1): b.append(hewn(.27, w, .145, (s*X, y, TOP-.02), CREAM, ch=.022, rough=.04, seed=int(y*7+s)+30))
    for s in (-1, 1): b += [S.beam((s*X, -2.02, z0+.065), (s*X, 2.02, z0+.065), .13, .13, OAK, cuts=1, seed=3+s)]+[strap((s*X, y, z0+.065), (0, 1, 0), .13, .13, .045, IRON_, nails=False) for y in (-1.92, 1.92)]
    for y in (1.72, -1.30): b.append(S.beam((-X-.12, y, z0+.18), (X+.12, y, z0+.18), .11, .10, OAKD, cuts=1, seed=int(y*5)))
    # ---- the trestle: on either side two leaning legs, a post, a tie; a long stay to the front end, which makes it long and low
    for s in (-1, 1):
        top = V((s*.36, AX.y, AX.z)); b += [S.beam((s*X, AX.y+q*.62, z0+.12), top+V((0, q*.045, .02)), .115, .115, OAK, V((1, 0, 0)), 0, False, 7+q+s) for q in (-1, 1)]
        b += [S.beam((s*X*.99, AX.y-.36, .82), (s*X*.99, AX.y+.36, .82), .085, .085, OAKD, cuts=0, seed=s), S.beam((s*X, 1.80, z0+.12), top+V((s*.02, .10, -.10)), .085, .085, OAKL, V((1, 0, 0)), 0, False, 21+s), S.beam((s*X, -1.12, z0+.12), (s*.40, AX.y-.30, .80), .075, .075, OAKD, V((1, 0, 0)), 0, False, 23+s)]
        b += [cbox((.14, .22, .20), (s*.36, AX.y, AX.z-.09), OAKD, ch=.02), aim(lathe([(.095, 0), (.105, .02), (.095, .045), (.045, .07), (0, .075)], color=lambda p, n: mul("gold", 1.1), sides=9, bevel=0, kind="metal"), (s*.43, AX.y, AX.z), (s, 0, 0))]
    b.append(aim(cyl(.052, .80, color=IRON_, sides=7, bevel=0, kind="metal"), (-.40, AX.y, AX.z), (1, 0, 0)))
    # ---- the trough the animal lies in; the posts of the winch, a lantern on the right one
    for x in (-.115, .115): b.append(place(plank(1.10, .20, .035, "b88350", 0, 1, int(x*90)+40), (x, -.66, TOP+.045), (0, 0, 90)))
    WI = V((0, -1.72, .52)); w = [aim(cyl(.075, .70, color=lambda p, n: mul(OAKL, 1.0), sides=8, bevel=0), WI-V((.35, 0, 0)), (1, 0, 0)), lash(WI, (1, 0, 0), .078, 5, .028, 7)]
    for s in (-1, 1):
        b += [S.beam((s*.38, WI.y, z0+.12), (s*.38, WI.y, WI.z+.13), .11, .12, OAKD, (0, 1, 0), 0, False, 50+s), knob((s*.38, WI.y, WI.z+.13), .080, .07, OAKL)]
        for a in (20, 110): d = V((0, math.cos(math.radians(a+40*(s > 0))), math.sin(math.radians(a+40*(s > 0)))))*.24; c = WI+V((s*.50, 0, 0)); w.append(tube([c-d, c+d], [.020, .020], OAKL, 4))
        w.append(aim(cyl(.034, .13, color=IRON_, sides=6, bevel=0, kind="metal"), WI+V((s*.43-.065, 0, 0)), (1, 0, 0)))
    p = V((.38, WI.y, WI.z+.18)); b += [tube([p-UP*.03, p+UP*.40, p+V((.07, -.04, .50)), p+V((.17, -.09, .47))], [.020, .018, .016, .012], IRON_, 5, "metal")]; hk = p+V((.17, -.09, .465)); ln = place(lantern(1.25), hk)
    # ---- the sty: a low wall of cream stone round the outer side of the heap, straw under it
    C = V((.866, 0, 0)); q = [C+hx(k, a) for k, a in ((.80, -28), (.83, 30), (.80, 82))]
    b += [flat_wall(u[:2], v[:2], TOP-.02, TOP+.21, 2, 3, 4+i, c=CREAM, low="marble_shade", depth=.05, lo=True) for i in (0, 1) for u, v in ((q[i], q[i+1]), (q[i+1], q[i]))]+[beam_(q[i], q[i+1], TOP+.205+.014*i) for i in (0, 1)]
    R = random.Random(4); mb = MB(); O = [HEAP+hx((.54 if i % 2 else .46)*R.uniform(.9, 1.08), 18*i, .012+.01*(i % 2)) for i in range(20)]
    for u, v in zip(O, O[1:]+O[:1]): mb.face((HEAP+UP*.05, u, v), mul("e3bd62", R.uniform(.85, 1.12)), UP)
    b.append(mb.obj()); b += heap()
    # ---- a slim staff at the front left, a blue pennant on it
    F = V((-.62, 1.40, 2.45)); b += [hewn(.24, .24, .13, (F.x, F.y, TOP-.02), CREAM, ch=.02, rough=.03, seed=8), tube([(F.x, F.y, TOP+.09), (F.x, F.y, F.z+.14)], [.036, .024], lit(OAKL, 1.1, .85), 6), ball(.045, (F.x, F.y, F.z+.16), "gold", detail=1, kind="metal")]
    if "--count" in sys.argv: S.count(b)
    base = drill.unseen(strip_down(join(b, "Base"), -.8)); pivot(ln, hk); parent(ln, base); idle, fire = {}, {}
    pn, k_ = pennant(F, .62, .27, 3, base, ang=170); idle.update(k_)
    for j, o in enumerate(k_): fire[o] = {"rot": [(T*k/15, (0, 0, (13, 22, 28)[j]*(1+.8*math.sin(math.pi*k/15))*math.sin(2*math.pi*k/15-1.2*j))) for k in range(16)]}
    sw = lambda k, n, a=1.0: (a*7*math.sin(2*math.pi*k/n), a*5*math.sin(2*math.pi*k/n), 0); idle[ln] = {"rot": [(TI*k/8, sw(k, 8)) for k in range(9)]}; fire[ln] = {"rot": [(T*k/8, sw(k, 8, 1.4)) for k in range(9)]}
    # ---- the arm of pale ash, blue bindings; the stone that pulls it hangs on the short end
    d = di(A0); n = di(A0-90); hi = AX-d*LB; at = lambda t: AX+d*t; wd = lambda t: .150+(.075-.150)*max(0, t+LB)/(LA+LB); A = [tube([at(-LB-.07), at(-.2), at(.25), at(1.0), at(LA)], [.082, .092, .090, .066, .046], lit(ASH, 1.12, .84), 7)]
    A += [tube([at(a), at(c)], [r, r*.97], lit("royal", 1.25, .9), 7) for a, c, r in ((.34, .58, .097), (1.12, 1.30, .071))]+[tube([at(a-.02), at(a+.02)], [r, r], "gold", 7, "metal") for a, r in ((.33, .106), (.59, .100), (LA-.10, .062))]
    A += [aim(cbox((.21, .24, .20), (0, 0, -.10), OAKD, ch=.02), AX, d), aim(cyl(.032, .40, color=IRON_, sides=6, bevel=0, kind="metal"), hi-V((.20, 0, 0)), (1, 0, 0)), tube([at(LA-.02), at(LA+.05), at(LA+.10)+n*.03], [.024, .020, .009], IRON_, 5, "metal")]
    arm = join(A, "Arm"); pivot(arm, AX); parent(arm, base)
    W, D_, H_ = .43, .50, .50; bz = hi.z-.13-H_; B = [hewn(W, D_, H_, (0, hi.y, bz), "ddd0b8", ch=.035, rough=.02, seed=12)]
    B += [S.beam((s*.175, hi.y, bz+H_-.03), (s*.175, hi.y, hi.z+.05), .05, .10, IRON_, (0, 1, 0), 0, False) for s in (-1, 1)]+[cbox((W+.035, D_+.035, .07), (0, hi.y, bz+z), IRON_, ch=.010, kind="metal") for z in (.045, H_-.115)]
    for s in (-1, 1): B += [place(star(.150, .050, .025, 4, "royal", R2=.110, kind="vc"), (s*(W/2+.012), hi.y, bz+.215), (0, 0, -90*s)), place(star(.150, .050, .025, 4, "royal", R2=.110, kind="vc"), (0, hi.y+s*(D_/2+.012), bz+.215), (0, 0, 90-90*s))]
    wt = join(B, "Weight"); pivot(wt, hi); parent(wt, arm)
    # ---- the sling: two ropes, a leather cradle. The rope that holds the arm down
    e = TIP; r = .195; sl = [rope(e+V((s*.015, 0, 0)), POUCH+V((s*r, -.13, .02)), .03, .014, 5) for s in (-1, 1)]; mb = MB(); N = 5
    for i in range(N): a, c = math.pi*(1+i/N), math.pi*(1+(i+1)/N); f = lambda t, y, k=1.0: POUCH+V((math.cos(t)*r*k, y, math.sin(t)*r*k)); [mb.face((f(a, -.15, k), f(c, -.15, k), f(c, .15, k), f(a, .15, k)), tone(cc, .1), f((a+c)/2, 0)*g-POUCH*g) for k, g, cc in ((1, 1, "8a5a34"), (.96, -1, "6a4126"))]
    sling = join(sl+[mb.obj()], "Sling"); pivot(sling, e); parent(sling, arm)
    ca = join([tube([WI+V((0, .02, .10)), TIP+V((0, -.05, .02))], [.016, .016], ROPE[0], 5), torus(.050, .014, tuple(TIP+V((0, -.02, 0))), ROPE[1], (60, 0, 0), 8, 4, "vc")], "Catch"); pivot(ca, WI+V((0, .02, .10))); parent(ca, base)
    wi = join(w, "Winch"); pivot(wi, WI); parent(wi, base)
    # ---- the animal
    PZ = POUCH+V((0, 0, .015)); sh = empty("Shot", PZ, base)
    for n_, L in (("ShotPig", on_back(pig(), PZ)), ("ShotCow", on_back(cow(), PZ+UP*.035, 0, 0, .92)), ("ShotGoat", on_back(goat(low=True), PZ+V((.140, .03, .01)), 7, 20, .92)+on_back(goat("dcb98a", True), PZ+V((-.140, -.03, .03)), 173, -20, .92))): o = join(L, n_); pivot(o, PZ); parent(o, sh)
    # ---- the farm hand
    me = raise_him(fellow(), HOME, base); K = full(WORK); br = lambda t: 1.6*math.sin(2*math.pi*t/TI); IDLE = full([(0, STAND), (.75, dict(yaw=170, lean=6)), (1.1, dict(yaw=170, lean=0)), (1.35, dict(yaw=170, lean=6)), (TI, STAND)])
    idle.update(moves(me, HOME, IDLE, TI, br)); fire.update(moves(me, HOME, K, T))
    ks = {k: [] for k in ("arm", "wt", "sl", "ro", "lo", "sc", "wi", "ca")}
    for f in range(round(T*FPS)+1):
        t = f/FPS; a, s_ = val(ARM, t), val(SLING, t); s_ = s_ if t < .36 else s_+360 if s_ < 0 and t > 9 else s_; ks["arm"].append((t, (a-A0, 0, 0))); ks["wt"].append((t, (val(BOX, t)-(a-A0), 0, 0))); ks["sl"].append((t, ((s_-S0 if t < .36 else s_+360-S0-360)-(a-A0), 0, 0)))
        ks["ca"].append((t, 1 if t < .03 or t > 1.50 else .001)); ks["wi"].append((t, (val([(0, 0), (.07, 0), (.45, 400), (.80, 380), (1.45, 0), (T, 0)], t), 0, 0)))
        if t <= GO or t >= LAID: L = AX+di(a)*LA+di(s_)*LS+(PZ-POUCH); ro = (s_-S0 if t < 1 else 0, 0, 0); k = 1 if t < .34 or t >= LAID else .001
        else:          # in his arms, on its back, its head to his right
            J = joints(pose_at(K, t), HOME); hd = hands(J); m = (hd[0]+hd[1])/2; y = pose_at(K, t)["yaw"]; L = m+UP*.125+S.rot(y, "Z") @ V((0, .03, 0)); u = max(0, min(1, (t-1.50)/(LAID-1.50))); L = L.lerp(PZ, u*u*(3-2*u)); ro = (0, 0, (y-90)*(1-u)); k = 1 if t > GRAB else .001
            if t < .36: k = .001
        ks["ro"].append((t, ro)); ks["lo"].append((t, L-PZ)); ks["sc"].append((t, k))
    for i, (t, v) in enumerate(ks["sl"]): ks["sl"][i] = (t, (v[0] if t < .36 else v[0], 0, 0))
    fire[arm] = {"rot": ks["arm"]}; fire[wt] = {"rot": ks["wt"]}; fire[sling] = {"rot": ks["sl"]}; fire[sh] = {"rot": ks["ro"], "loc": ks["lo"], "scale": ks["sc"]}; fire[wi] = {"rot": ks["wi"]}; fire[ca] = {"scale": ks["ca"]}; idle[wt] = {"rot": [(TI*k/8, (1.5*math.sin(2*math.pi*k/8), 0, 0)) for k in range(9)]}
    mz = AX+di(val(ARM, GO))*LA+di(val(SLING, GO))*LS; empty("Muzzle", mz, base)
    # ---- joints for the upgrades: flies, vapour, the second loader
    fl = empty("Flies", HEAP+UP*.80, base); st_ = empty("Stink", BARROW+UP*.62, base); mt = empty("Mate", MATE, base)
    for A_, L_ in ((idle, TI), (fire, T)):
        A_[fl] = {"rot": [(L_*k/12, (6*math.sin(2*math.pi*k/12), 6*math.cos(2*math.pi*k/12)-6, 360*k/12)) for k in range(13)], "loc": [(L_*k/12, V((0, 0, .04*math.sin(4*math.pi*k/12)))) for k in range(13)]}
        A_[st_] = {"rot": [(L_*k/12, (0, 0, 14*math.sin(2*math.pi*k/12))) for k in range(13)], "scale": [(L_*k/12, (1, 1, 1+.16*math.sin(2*math.pi*k/12))) for k in range(13)]}
    idle[mt] = {"rot": [(TI*k/12, (1.6*math.sin(2*math.pi*k/12), 2.4*math.sin(2*math.pi*k/12+1), 0)) for k in range(13)]}
    fire[mt] = {"loc": [(t, V((0, 0, z))) for t, z in ((0, 0), (.27, 0), (.37, .10), (.47, 0), (.57, .06), (.67, 0), (T, 0))], "rot": [(t, (a, 0, 0)) for t, a in ((0, 0), (.15, 7), (.37, -8), (.70, 0), (1.45, 0), (1.62, 9), (1.9, 0), (T, 0))]}
    # ---- level 2: gold caps on the trestle, blue cloth over its sides, a gilded band round the stone. Level 3: at the front right a gold staff, on it a pig that flies
    L = []
    for s in (-1, 1):
        L += [place(cap_stone(.17, .27, .045), (s*.36, AX.y-.135, AX.z+.115)), place(cone(.115, .15, (0, 0, 0), "gold", 4, bevel=0, kind="metal", spin=.5), (s*.36, AX.y, AX.z+.16)), place(cloth(.46, .40, seed=5+s, point=.10, back=True), (s*(X+.07), AX.y, 1.02), (0, 0, -90*s))]
        L += [place(hewn(.17, .06, .17, (0, 0, 0), "gold", ch=.012, rough=.02, seed=3, kind="metal"), (s*X, y, z0-.015)) for y in (-2.05, 2.05)]
    lv = join(L, "Lv2"); parent(lv, base); ga = empty("Lv2Arm", AX, lv); g = join([cbox((W+.06, D_+.06, .06), (0, hi.y, bz+z), "gold", ch=.010, kind="metal") for z in (-.01, H_-.10)]+[place(star(.17, .058, .030, 8, "gold", R2=.125), (s*(W/2+.022), hi.y, bz+.215), (0, 0, -90*s)) for s in (-1, 1)], "Lv2Weight"); pivot(g, hi); parent(g, ga)
    fire[ga] = {"rot": ks["arm"]}; fire[g] = {"rot": ks["wt"]}; idle[g] = dict(idle[wt])
    G = V((.62, 1.40, 2.12)); L = [hewn(.24, .24, .13, (G.x, G.y, TOP-.02), CREAM, ch=.02, rough=.03, seed=9), tube([(G.x, G.y, TOP+.09), (G.x, G.y, G.z)], [.036, .026], "gold", 6, "metal"), ball(.050, (G.x, G.y, G.z), "gold", detail=1, kind="metal")]
    l3 = join(L, "Lv3"); parent(l3, lv); v = join(put(flying_pig(), G+UP*.24, (0, 0, -68), 1.25), "Vane"); pivot(v, G); parent(v, l3)
    for A_, L_ in ((idle, TI), (fire, T)): A_[v] = {"rot": [(L_*k/12, (4*math.sin(2*math.pi*k/12), 0, 18*math.sin(2*math.pi*k/12))) for k in range(13)]}
    base.rotation_euler.z = math.radians(TURN); bpy.context.view_layer.update()
    for o in (sh, *sh.children):          # the animals lie in each other: each throws its shade alone, on itself
        if o.type == "MESH": o.location.z += 40*(1+list(sh.children).index(o))
    bpy.context.view_layer.update(); clip("idle", TI, idle, loop=True); clip("fire", T, fire); shade_big(reach=.7, ao=.46)
    for i, o in enumerate(sh.children): o.location.z -= 40*(1+i)
    base.rotation_euler.z = math.radians(TURN); bpy.context.view_layer.update()
    n = lambda o: (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(n(c_) for c_ in o.children); print("NOTE little_trebuchet", tris(), "triangles; Foot", n(foot), "Base", sum(len(p.vertices)-2 for p in base.data.polygons), "Shot", [n(o) for o in sh.children], "Loader", n(me["Loader"]), "Lv2+3", n(lv), "Muzzle (Blender)", tuple(round(x, 2) for x in R30 @ mz)); export("towers", "little_trebuchet")
def beam_(p, q, z): p, q = V(p)+UP*z, V(q)+UP*z; e = (q-p).normalized()*.045; return S.beam(p-e, q+e, .17, .065, "d8ccb4", cuts=0, seed=2)          # the light stones that cap the wall
def flying_pig():
    """All of gold: a round pig with wings, as a weathervane."""
    g = lambda p, n: mul(mix(GOLD, "ffe08a", .25), 1.30 if n.z > .4 else 1.0 if n.z > -.3 else .72); b = [trunk([(-.215, .05, .05, .01), (-.16, .105, .105, 0), (-.04, .130, .130, 0), (.08, .118, .118, .005), (.17, .085, .085, .03), (.215, .045, .045, .03)], g, 9), aim(lathe([(.045, 0), (.050, .05), (0, .052)], color=g, sides=7, bevel=0), (0, .20, .03), (0, 1, 0))]
    b += [ear((s*.05, .13, .10), (s*.4, .1, 1), .11, .035, GOLD, (0, 1, .2)) for s in (-1, 1)]+[tube([(s*.065, y, -.07), (s*.07, y+k, -.19)], [.030, .022], g, 5) for s in (-1, 1) for y, k in ((-.10, -.05), (.09, .06))]; mb = MB()
    for s in (-1, 1):          # two short wings, spread upwards: a strong front edge, four broad feathers
        q = lambda y, z: V((s*(.085+.62*z), y, .075+.80*z)); E = [(.085, 0), (.120, .20), (.085, .36), (-.035, .40), (-.055, .30), (-.150, .305), (-.150, .215), (-.225, .185), (-.195, .11), (-.235, .06), (-.075, 0)]
        for k in (1, -1): [mb.face((q(.02, .06), q(*u), q(*v)), mul("ffe9a4" if i % 2 else "f3c84c", 1.12 if k > 0 else .80), V((-s*.8, 0, .62))*k) for i, (u, v) in enumerate(zip(E, E[1:]+E[:1]))]
    for o in b: o.data.materials.clear(); o.data.materials.append(mat("metal"))
    return b+[mb.obj("metal")]
# ================================================================ what flies: legs stiffly out, a little larger than in the sling, so that one sees from above what comes. The game tumbles it round its middle
def flyer(L, name):
    o = join([place(q, scale=1.4) for q in L], name); shade_scene(ao=.2, ground=False); print("NOTE", name, tris(), "triangles"); export("towers", name)
# ================================================================ the upgrades (built by trim_a.py, which calls this)
def wave(p, h, a=.045, w=.017, ph=0.0, c=SICK, n=7):
    """A line of stink: it climbs in waves and grows thin."""
    p = V(p); s = hx(1, ph*57); o = tube([p+s*a*math.sin(k*1.45+ph)*(.4+k/n)+UP*h*k/(n-1) for k in range(n)], [w*(1.15-.9*abs(k/(n-1)-.35)) for k in range(n)], lambda q, m: mul(c, 1.35 if m.z > 0 else 1.1), 4); return spare(o)
def spots(L, n, r, seed=1, c="7fb52a"):
    """Green patches on what has been built: flat warts on faces that look up or out."""
    R = random.Random(seed); sk = Skin(L); P = [q.matrix_world @ v.co for q in L for v in q.data.vertices]; m = sum(P, V())/len(P); out = []
    for i in range(n*6):
        if len(out) >= n: break
        d = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.2, 1))).normalized(); h = sk.t.ray_cast(m+d*1.2, -d)
        if h[0]: k = r*R.uniform(.7, 1.25); out.append(aim(lathe([(k, -.004), (k*.75, .014), (0, .018)], color=lambda p, q: mul(c, 1.2 if q.z > .8 else .85), sides=6, bevel=0), h[0], h[1]))
    return out
def treb_trim(T_):
    m = {}; d = di(A0)
    # A1: a dead cow on top of the heap. B1: two goats there
    m["A1"] = on_back(cow(), HEAP+V((.06, .10, .80)), 40, 16, 1.0, -6)
    m["B1"] = on_back(goat(), HEAP+V((-.10, -.04, .74)), 34, 150, 1.0, 12)+on_back(goat("dcb98a"), HEAP+V((.20, .26, .72)), 60, -24, 1.0, 4)
    # A2: green spots on the heap and on the animal in the sling, flies round it. They ride on Flies
    old = set(bpy.data.objects); H = heap(); m["A2"] = spots(H, 24, .052, 3); [bpy.data.objects.remove(o) for o in H]; m["A2"] += [wave(HEAP+V(p), h, .050, .022, q) for p, h, q in (((-.32, -.10, .34), .62, .3), ((.36, .10, .36), .66, 2.0), ((-.02, .42, .40), .60, 3.4))]
    for n, L in (("Pig", on_back(pig(low=True), POUCH+UP*.015)), ("Cow", on_back(cow(), POUCH+UP*.05, 0, 0, .92)), ("Goat", on_back(goat(), POUCH+V((.140, .03, .025)), 7, 20, .92)+on_back(goat(), POUCH+V((-.140, -.03, .045)), 173, -20, .92))): m["A2_Shot"+n] = spots(L, 9, .040, 5); [bpy.data.objects.remove(o) for o in L]
    f = []; R = random.Random(8); wg = MB()
    for i in range(8):
        p = HEAP+UP*.80+hx(R.uniform(.26, .50), 45*i+R.uniform(-12, 12), R.uniform(-.14, .30)); f.append(place(ball(.036, (0, 0, 0), lambda p_, n: mul("26352a", 1.6 if n.z > .3 else 1.0), (.8, 1.35, .8), 1), p, (0, 0, 45*i)))
        for s in (-1, 1): q = S.rot(45*i, "Z"); A = [p+q @ V(v) for v in ((s*.008, 0, .018), (s*.066, -.050, .045), (s*.050, .008, .050))]; wg.face(A, "eef6ff", UP); wg.face(A, "c9d6e6", -UP)
    m["A2_Flies"] = f+[wg.obj()]
    # B2: a barrow on the other side, in it a pig and a cow blown up like bladders, green vapour over them
    c = BARROW; w = []; at = lambda L, r=(0, 0, 0): put(L, c, (0, 0, 150))
    w += [cprism([(-.30, 0), (.30, 0), (.42, .22), (-.42, .22)], .46, (0, 0, .20), lambda p, n: mul("dba868", 1.0 if abs(n.y) > .5 else .85)), cbox((.70, .40, .02), (0, 0, .415), "4a321f", ch=0)]+[rail((-.46, s*.21, .42), (.46, s*.21, .42), .045, .04, OAK, 3) for s in (-1, 1)]
    w += [rail((-.95+.30, s*.20, .30), (.52, s*.15, .22), .045, .05, OAKD, 5+s) for s in (-1, 1)]+[rail((-.30, s*.20, .22), (-.34, s*.22, 0), .045, .045, OAKD, 7+s) for s in (-1, 1)]+[aim(lathe([(.17, -.03), (.17, .03)], color=lambda p, n: mul(OAKL, 1.1 if abs(n.z) > .5 else .7), sides=12, bevel=0), (.52, 0, .17), (0, 1, 0)), aim(torus(.165, .018, color=IRON_, seg=12, sides=4), (.52, 0, .17), (0, 1, 0)), rail((.52, -.18, .17), (.52, .18, .17), .03, .03, IRON_, 9)]
    bl = lambda L, k: [place(o, scale=k) for o in L]; w += put(on_back(bl(pig("c9b77e"), (1.42, 1.0, 1.36)), V((.20, .02, .62)), 80, 10), k=1.0)+put(on_back(bl(pig("d6a68c"), (1.32, .95, 1.30)), V((-.20, .0, .60)), -84, -12), k=1.0)
    m["B2"] = at(w); m["B2_Stink"] = [wave(c+V(p), h, .055, .024, q, k) for p, h, q, k in (((-.22, .10, .72), .62, .4, SICK), ((.02, -.10, .78), .74, 1.7, "a8dc4a"), ((.24, .12, .70), .58, 3.0, SICK))]+[spare(ball(r, c+V(p), lambda q, n: mul("a3c456", 1.15 if n.z > .1 else .9), (1.25, 1, .8), 1)) for p, r in (((-.20, .05, 1.40), .085), ((.04, -.02, 1.58), .105), ((.25, .08, 1.36), .075))]
    m["B2_Shot"] = [wave(POUCH+V(p), .34, .035, .016, q) for p, q in (((-.08, .16, .20), .5), ((.09, -.18, .20), 2.2))]
    # A3: a longer end of the arm with a gold tip; it rides on the arm
    e = lambda t: AX+d*t; m["A3_Arm"] = [tube([e(LA-.46), e(LA-.06)], [.074, .064], lit("royal", 1.35, .95), 7), tube([e(LA-.10), e(LA+.20)], [.050, .042], lit("f0cf94", 1.12, .86), 7)]+[tube([e(t-.022), e(t+.022)], [r, r], "gold", 7, "metal") for t, r in ((LA-.47, .086), (LA-.05, .074), (LA+.02, .064))]+[aim(lathe([(.044, 0), (.078, .03), (.074, .075), (.036, .12), (.046, .15), (0, .25)], color=lambda p, n: mul("f0b93a", 1.25 if n.z > .3 else .95), sides=8, bevel=0, kind="metal"), e(LA+.18), d)]
    # B3: a second loader on the other side, a stiff pig on his shoulder
    K = full([(0, dict(yaw=-128, lean=4, side=7, hr=(.20, .06, .05), hl=(-.20, .13, .40)))]); J = joints(pose_at(K, 0), MATE); g = [o for n, L in fellow("cap", "royal").items() for o in turned(L, *J[n])]
    q, R_ = J["Torso"]; Y = S.rot(-128, "Z"); L = pig("f4b0a2"); g += [o for o in turned([place(o, (-.235, .0, .42), (0, -14, 0), .90) for o in L], q, Y)]; m["B3_Mate"] = g
    return {n: world(L) for n, L in m.items()}
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), ["tower", "proj"])
    if "tower" in only: RND.seed(7); reset(); little_trebuchet()
    if "proj" in only:
        for n, f in (("proj_pig", pig), ("proj_cow", cow), ("proj_goat", goat)): RND.seed(7); reset(); flyer(f(), n)
