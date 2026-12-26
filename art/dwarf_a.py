"""The Red Thane's first four towers: axes, kettle, hammer, rockets; their upgrade parts (<name>_trim) and what they throw (proj_axe, proj_rocket).
    python art/build.py dwarf_a.py [--only=axes,axes_trim]          then look:  python art/build.py look.py --out=x "--put=axes@0,0+3^aba"
The look and the tools: art/DWARVES.md, art/dwarves.py. Rules for the parts: art/HUMANS.md."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dwarves import *
hx = lambda r, a, z=0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
def grp(L, loc=(0, 0, 0), rot=(0, 0, 0), k=1.0): return [place(o, loc, rot, k) for o in L if o]
# ================================================================ AXES
FL = .98          # the fighting floor
def axes():
    """A squat granite drum under a skirt of red tiles; on its open platform a dwarf, twice as large as life, who throws axes."""
    foot = paving("dot"); b = []; K = 1.28; idle, fire = {}, {}; T = .95
    b += [round_wall(.60, .55, TOP-.02, .80, 3, 7, 5, .03, depth=.035, bevel=.02, holes=[(253, 287, .56)], **WALL), at_ang(door(.24, .42, "6b4329", 3, fan=True), .585, 270, TOP)]
    for a in (30, 90, 150, 210, 330): b.append(at_ang(slit(.10, .24), .572, a, .34))
    # the skirt: a roof all round below the floor, carried by oak brackets
    for a in range(0, 360, 60): b.append(at_ang(corbel(.22, .24, .11, OAK, False, a), .55, a, .74))
    b += [tiled_roof(.84, .74, .235, 0, 3, .20, 1.0, top=.60, seed=4, colors=REDS, chip=.10, th=.022), lathe([(.60, .80), (.62, .90), (.62, FL), (0, FL)], color=lit(BASALT, 1.35, .8), sides=18, bevel=0)]
    for i, y in enumerate((-.40, -.20, 0, .20, .40)): b.append(place(plank(2*math.sqrt(.56**2-y*y)-.02, .19, .03, "d3a064" if i % 2 else "c08d55", 1, 2, i), (0, y, FL-.005)))
    for a in range(30, 390, 60): b += [at_ang(o, .575, a, 0) for o in [hewn(.40, .16, .22, (0, 0, FL-.04), "a3978a", ch=.03, rough=.05, seed=a, taper=.94)]]
    for a in (0, 120, 240): b += [tube([hx(.70, a, .70), hx(.90, a, .74)], [.02, .016], "iron", 5, "metal"), place(lantern(1.25, "fire"), hx(.89, a, .735))]
    base = strip_down(join(b, "Base"), -.8); head = empty("Head", (0, 0, FL))
    # ---- the dwarf: his body winds up and swings, the right arm throws, the axe leaves his hand
    q = lambda L: grp(L, (0, 0, FL+.02), (0, 0, 0), K); W = lambda p: V(p)*K+UP*(FL+.02)
    body = join_at(q(dwarf(3)+arm((-.19, .02, .46), (-.29, .07, .37), (-.21, .22, .45))+grp(axe(.44), (-.21, .23, .29), (-4, 0, 0))), "Thrower", (0, 0, FL+.02), head)
    S, H = (.20, 0, .47), (.33, .0, .74); ar = join_at(q(arm(S, (.34, -.02, .54), H)), "ArmR", W(S), body); ax = join_at(q(grp(axe(.56), (H[0], H[1], H[2]-.13), (16, 0, 0))), "Axe", W(H), ar)
    empty("Muzzle", W((.28, .42, .56)), head)
    fire[body] = {"rot": [(0, (0, 0, 0)), (.12, (-3, 0, -20)), (.25, (-9, 0, 22)), (.38, (-10, 0, 26)), (.62, (-2, 0, 6)), (T, (0, 0, 0))], "loc": [(0, V()), (.12, V((0, -.03, 0))), (.25, V((0, .06, 0))), (.4, V((0, .06, -.01))), (T, V())]}
    fire[ar] = {"rot": [(0, (0, 0, 0)), (.12, (48, 0, 0)), (.2, (0, 0, 0)), (.25, (-72, 0, 0)), (.36, (-112, 0, 0)), (.52, (-90, 0, 0)), (.72, (14, 0, 0)), (T, (0, 0, 0))]}
    fire[ax] = {"rot": [(0, (0, 0, 0)), (.12, (22, 0, 0)), (.25, (-24, 0, 0)), (.30, (0, 0, 0)), (T, (0, 0, 0))], "scale": [(0, 1), (.25, 1), (.28, .001), (.62, .001), (.72, 1), (T, 1)]}
    idle[body] = {"rot": [(2.4*k/8, (1.0*math.sin(2*math.pi*k/8), 0, 5*math.sin(2*math.pi*k/8+.6))) for k in range(9)]}; idle[ar] = {"rot": [(2.4*k/8, (4*math.sin(2*math.pi*k/8+1), 0, 0)) for k in range(9)]}
    # ---- level 2 (seen from the third on): brass on the battlements, red banners. Level 3: a crown of brass round the eave, two fire bowls
    L = [at_ang(o, .575, a) for a in range(30, 390, 60) for o in (cbox((.42, .19, .05), (0, 0, FL+.155), BR, ch=.018, kind="metal"), place(cone(.06, .09, (0, 0, 0), BR, 4, bevel=0, kind="metal", spin=.5), (0, 0, FL+.20)))]+[hoop(.822, .738, .045, 24, 24, BRASS, .02)]+[at_ang(banner(.26, .40, 3+a, .08), .70, a, .735) for a in (210, 330, 90)]
    lv = join_at(L, "Lv2", (0, 0, 0), base); L = [ridge([hx(.865, a, .765), hx(.72, a, .895), hx(.60, a, 1.0)], .062, BRASS, 4) for a in range(0, 360, 60)]; F = []
    for a in (30, 150): o, f = bowl(.125, .14, a, True, .25); at = hx(.60, a, FL+.20); L += grp(o, at); F += grp(f, at)
    l3 = join_at(L, "Lv3", (0, 0, 0), lv)
    for i in (0, 1): flicker(F[2*i:2*i+2], "Fire%d" % i, l3, idle)
    clip("idle", 2.4, idle, loop=True); clip("fire", T, fire); done("axes")
def axes_trim():
    Z = FL+.025; a1, b1, a2, b2 = 240, 240, 300, 300; m = {}
    h, e = V((.90, 0, -.436)), V((-.436, 0, -.90)); bite = axe(.60, 1.7); at = V((0, 0, .15))-e*.315-h*(.60-.075*1.7)          # the huge axe has bitten into the block: its handle stands out to the left, its blade shows its broad side to the south
    for o in bite: o.data.transform(Matrix.Translation(at) @ Matrix((e.cross(h), e, h)).transposed().to_4x4())
    p = hx(.50, a1); m["A1"] = grp([lathe([(.17, 0), (.15, .03), (.145, .17), (.155, .20), (0, .20)], color=lambda p, n: mul("c79a63" if n.z > .7 else "6b4a30", 1.1 if n.z > .7 else 1), sides=9, bevel=0), place(torus(.09, .008, (0, 0, .202), "8a6238", seg=9, sides=3, kind="vc"))]+bite, (p.x, p.y, Z), (0, 0, -8))
    k = [lathe([(.125, -.17), (.150, -.08), (.155, 0), (.150, .08), (.125, .17)], color=lambda p, n: mul("a06a38", 1.15 if (math.degrees(math.atan2(p.y, p.x)) // 30) % 2 else .85), sides=12, bevel=0), *[hoop(r, z, .035, 12, 0, "iron", .008) for r, z in ((.128, -.155), (.150, -.075), (.150, .045), (.128, .125))]]; k = grp(k, (0, 0, .20), (0, 90, 0))
    k += [beam((x, -.13, .03), (x, .13, .03), .07, .07, OAKD, cuts=0, rings=False) for x in (-.09, .09)]+[tube([(.17, 0, .15), (.23, 0, .15), (.23, 0, .11)], [.016, .016, .013], BRASS, 5, "metal")]
    for x, y, r in ((.05, .02, 0), (-.07, -.02, 140)): k += grp([lathe([(.045, 0), (.05, .01), (.045, .085), (.05, .09), (.038, .09), (.036, .075), (0, .075)], color=lambda p, n: col("f5e6c0") if n.z > .6 and p.z > .07 else mul("8a5a30", 1), sides=8, bevel=0), ball(.04, (0, 0, .085), "fbf0d8", (1, 1, .55), 1), U.loop((.062, 0, .045), .026, .03, .009, "iron", 6, 4, (0, 0, 0), "metal")], (x, y, .345), (0, 0, r))
    m["B1"] = grp(k, hx(.50, b1, Z), (0, 0, 60-90))
    c = [torus(.135-.012*i, .030, (0, 0, .03+.055*i), "8d8b98" if i % 2 else "65636f", seg=12, sides=5) for i in range(4)]; c += [U.loop(p_, .045, .03, .013, "7a7884", 6, 4, (r, 0, a), "metal") for p_, a, r in (((.10, .02, .20), 20, 0), ((.16, .03, .17), 70, 60), ((.19, .06, .11), 40, 0))]
    m["A2"] = grp(c+grp(axe(.42, 1.15), (.02, -.02, .12), (0, 26, 0))+[tube([(.0, -.02, .10), (-.05, -.02, .20), (-.13, -.02, .22), (-.17, -.02, .15)], [.018, .018, .016, 0], "8a8894", 5, "metal")], hx(.49, a2, Z), (0, 0, 30))
    o, f = bowl(.16, .17, 3, True, .20); m["B2"] = grp(o+f+[x for a in (215, 300, 25) for x in grp(grp(axe(.44, 1.05, True), (0, 0, 0), (0, 30, 0)), hx(.03, a, .13), (0, 0, a))], hx(.51, b2, Z))
    P = hx(.60, 180); po = [beam((0, 0, 0), (0, 0, 1.55), .055, None, OAKD, cuts=0, rings=False), beam((-.30, 0, 1.42), (.30, 0, 1.42), .045, None, OAKD, cuts=0, rings=False), place(cone(.045, .16, (0, 0, 0), BR, 4, bevel=0, kind="metal"), (0, 0, 1.54))]; f = cloth(.52, .66, seed=2, point=.14, fold=.022, emblem=False, back=True, rod=False)
    ban = [f]+[x for s in (-1, 1) for x in grp(grp(axe(.42, 1.1), (0, 0, -.21)), (0, .085, -.36), (0, s*38, 0))]; ban = grp(ban, (0, .03, 1.40)); b_ = copy(join(ban, "f"), rot=(0, 0, 180)); m["A3"] = grp(po+[bpy.data.objects["f"], b_], (P.x, P.y, FL-.06), (0, 0, 0))
    st = lambda p, n: mul("8f8d98", 1.25 if n.z > .55 else 1.0 if n.z > .1 else .7); h = [lathe([(.150, 0), (.165, .012), (.163, .06), (.150, .07), (.135, .15), (.08, .215), (0, .235)], color=st, sides=12, bevel=0, kind="metal"), hoop(.150, .012, .050, 12, 8, BRASS, .016), U.bx((.040, .02, .13), (0, -.165, -.06), BR, bevel=0, kind="metal"), tube([(0, -.158, .06), (0, -.115, .185), (0, 0, .25), (0, .115, .185), (0, .158, .06)], [.022, .030, .034, .030, .022], BR, 5, "metal")]
    for s in (-1, 1): h += [U.bx((.055, .015, .035), (s*.060, -.150, -.045), "1a1416", bevel=0), tube([(s*.12, 0, .07), (s*.24, 0, .08), (s*.32, 0, .17), (s*.31, 0, .32), (s*.25, 0, .40)], [.056, .052, .042, .026, 0], lambda p, n: mul(mix("b79a6c", "f6ead0", smooth_(.08, .24, p.z)), 1.0 if n.z > -.2 else .75), 7)]
    m["B3"] = grp([beam((0, 0, 0), (0, 0, .80), .06, None, OAKD, cuts=0, rings=False), beam((-.13, 0, .62), (.13, 0, .62), .05, None, OAKD, cuts=0, rings=False), ball(.12, (0, 0, .78), "8e2420", (1, 1, .9), 1)]+grp(h, (0, 0, .80), (0, 0, 0), 1.05), (P.x, P.y, FL-.06))
    parts("axes", m)
def smooth_(a, b, x): x = max(0, min(1, (x-a)/(b-a))); return x*x*(3-2*x)
# ================================================================ KETTLE
KX, KP, KT = 1.07, 1.10, .86          # the two bastions stand at x = -KX and KX, the axle lies KP high, their tops KT
KA = 30                    # the pair looks 30 degrees to the left of north: everything is built along X and turned
def yard(objs, a, name="Yard"):
    e = empty(name); e.rotation_euler.z = math.radians(a)
    for o in objs: o.parent = e
    return e
def kettle():
    """A thick low wall: two squat bastions, between them over a bed of coals one great iron cauldron on an axle, which tips its boiling oil over the front."""
    foot = paving("pair"); b = []; idle, fire = {}, {}; T = 1.35; R = .53
    for s in (-1, 1):
        b += tower_block(.98, .90, TOP-.03, KT-.07, 2, (s*KX, -.04), .15, .03, .36, 3+s, .075)
        for x in (-.27, .27): b.append(place(hewn(.30, .20, .20, c="a3978a", ch=.03, rough=.05, seed=int(9+x*9+s), taper=.94), (s*KX+x, .30, KT-.01)))          # two teeth to the enemy
        b.append(place(slit(.12, .26), (s*KX+.04*s, -.485, .36), (0, 0, 180)))
        # the yoke: an oak post painted red, shod with iron on the inner edge, the axle lies in its fork
        x = s*.70; b += [beam((x, -.04, KT-.02), (x, -.04, KP-.05), .20, .34, REDS[2], (0, 1, 0), 1, False, s), beam((x, -.17, KP-.10), (x, -.17, KP+.13), .18, .09, REDS[2], (0, 1, 0), 0, False, s+2), beam((x, .09, KP-.10), (x, .09, KP+.13), .18, .09, REDS[2], (0, 1, 0), 0, False, s+4), place(cbox((.23, .38, .06), color=IRON, ch=.015, kind="metal"), (x, -.04, KP-.17)), place(cbox((.22, .40, .05), color=BR, ch=.015, kind="metal"), (x, -.04, KP+.115))]
    b += [ring_wall([(-.70, -.36), (.70, -.36), (.70, .36), (-.70, .36)], None, TOP-.03, .36, 1, .34, 6, depth=.035, bevel=.02, **DARK), slab([(-.66, -.38), (.66, -.38), (.66, .38), (-.66, .38)], .35, .05, "332e31")]
    b += coals(.46, .385, 2, 16, .34, .72)
    for x in (-.45, -.27, -.09, .09, .27, .45): b.append(tube([(x, -.40, .40), (x*1.04, -.44, .56)], [.020, .016], IRON, 5, "metal"))          # a low iron grate keeps them in
    b.append(tube([(-.50, -.435, .55), (.50, -.435, .55)], [.018, .018], IRON, 5, "metal")); base = strip_down(join(b, "Base"), -.8)
    # ---- the cauldron: black iron, brass rim and bands, the oil glows in it
    P = V((0, -.04, KP)); c = [lathe([(0, -.55), (.22, -.53), (.41, -.41), (R, -.16), (R+.005, .04), (.485, .19), (.50, .24)], color=lambda p, n: mul("5a5762", 1.35 if n.z > .3 else .62+.5*max(0, min(1, (p.z+.5)/.6))), sides=18, bevel=0, kind="metal")]
    c += [lathe([(.485, .20), (.575, .245), (.59, .275), (.585, .315), (.50, .325), (.455, .28), (.445, .16)], color=lambda p, n: mul(BRASS, 1.25 if n.z > .6 else .95 if n.z > -.2 else .6), sides=18, bevel=0, kind="metal"), hoop(R-.005, -.09, .07, 18, 18, "iron", .016)]
    c += [lathe([(.462, .245), (.40, .262), (.39, .262)], color="5a160a", sides=18, bevel=0), lathe([(.425, .262), (.25, .275), (0, .28)], color="gold", sides=18, bevel=0, kind="glow_ember")]; bub = lambda L: [lathe([(r, .272), (r*.6, .272+r*.45), (0, .272+r*.55)], (x, y, 0), "gold", 8, bevel=0, kind="glow_fire") for x, y, r in L]
    c += [prism([(-.15, 0), (.15, 0), (.10, .05), (-.10, .05)], .20, (0, .60, .235), BR, kind="metal", bevel=.01)]          # the lip it pours from
    for s in (-1, 1): c += [aim(lathe([(.17, 0), (.17, .04), (.085, .06), (.075, .20)], color=IRON, sides=10, bevel=0, kind="metal"), (s*(R-.035), 0, 0), (s, 0, 0))]
    c += [place(hammer_sign(.27, .03), (0, -R-.012, -.055), (0, 0, 180)), place(hammer_sign(.27, .03), (0, R+.012, -.055))]; ca = join_at(grp(c, P), "Cauldron", P, base)
    for i, L in enumerate((((.14, .10, .10), (-.18, .16, .07), (.24, -.14, .06)), ((-.10, -.17, .11), (.02, .30, .05), (-.30, -.03, .06)))):          # it boils: two swarms of bubbles, one swells as the other sinks
        o = join_at(grp(bub(L), P), "Bubbles%d" % i, P+UP*.272, ca); idle[o] = {"scale": [(2.4*k/12, (1, 1, .75+.7*math.sin(2*math.pi*k/4+math.pi*i))) for k in range(13)]}
    tip = lambda a: Matrix.Rotation(math.radians(a), 3, "X") @ V((0, .66, .28))+P; lip = tip(-52); empty("Muzzle", lip, base)
    fire[ca] = {"rot": [(0, (0, 0, 0)), (.10, (7, 0, 0)), (.22, (-26, 0, 0)), (.30, (-52, 0, 0)), (.42, (-60, 0, 0)), (.62, (-54, 0, 0)), (.92, (6, 0, 0)), (1.08, (-3, 0, 0)), (T, (0, 0, 0))]}; idle[ca] = {"rot": [(2.4*k/8, (1.2*math.sin(2*math.pi*k/8), 0, 0)) for k in range(9)]}
    po = join_at([tube([lip+V((0, -.03, .02)), lip+V((0, .10, .0)), lip+V((0, .20, -.16)), lip+V((0, .25, -.42)), lip+V((0, .27, -.62))], [.10, .13, .11, .09, .0], "gold", 7, "glow_fire")], "Pour", lip, base); fire[po] = {"scale": [(0, .001), (.24, .001), (.32, 1), (.58, 1), (.70, .001), (T, .001)]}; idle[po] = {"scale": [(0, .001), (2.4, .001)]}
    # ---- the stoker: he stands on the left bastion and keeps the coals hot
    g = dwarf(5, cap=True, apron=True)+arm((.20, .03, .46), (.27, .17, .34), (.10, .34, .30))+arm((-.20, .03, .46), (-.29, .10, .30), (-.10, .20, .20)); g += [tube([(-.16, .04, .16), (.0, .27, .25), (.22, .62, .38)][::1], [.020, .020, .018], lit(OAKL), 6), U.bx((.17, .22, .03), (.27, .72, .40), IRON, (18, 0, -20), 0, (1, 1), "metal"), ball(.06, (.27, .72, .46), "gold", (1, 1, .7), 1, .4, 1, "glow_ember")]
    at = V((-KX-.08, -.16, KT)); m = join_at(grp(g, at, (0, 0, -112), .98), "Stoker", at, base); idle[m] = {"rot": [(2.4*k/8, (0, 4*math.sin(2*math.pi*k/8), 6*math.sin(2*math.pi*k/8+.9))) for k in range(9)]}; fire[m] = {"rot": [(0, (0, 0, 0)), (.15, (0, -8, 0)), (.30, (0, 12, 0)), (.6, (0, 8, 0)), (.9, (0, -3, 0)), (T, (0, 0, 0))]}
    # ---- level 2: brass on the battlements, red banners to the back. Level 3: fire bowls on the outer corners, a crown of brass teeth round the cauldron
    L = []; F = []
    for s in (-1, 1): L += [place(cbox((.32, .23, .05), color=BR, ch=.018, kind="metal"), (s*KX+x, .30, KT+.175)) for x in (-.27, .27)]+[place(banner(.30, .44, 4+s, .08), (s*(KX+.02)+s*.0, -.52, KT-.03), (0, 0, 180))]
    lv = join_at(L, "Lv2", (0, 0, 0), base); L = []
    for s in (-1, 1): o, f = bowl(.13, .16, s+4, True, .30); at = (s*(KX+.34), -.345, KT); L += grp(o, at); F.append(grp(f, at))
    l3 = join_at(L, "Lv3", (0, 0, 0), lv); [flicker(f, "Fire%d" % i, l3, idle) for i, f in enumerate(F)]
    yard([base], KA); clip("idle", 2.4, idle, loop=True); clip("fire", T, fire); po.scale = (.001,)*3; done("kettle")          # at rest nothing pours: cards and the picture in the hand show the rest
def kettle_trim():
    m = {}
    # A1: the coals are heaped up before and behind, flames lick at the iron
    A = []
    for y, s in ((-.475, 1), (.43, 2)): A += [U.bx((.98, .17, .16), (0, y, TOP+.18), IRON, bevel=.02, taper=(1.06, 1.25), kind="metal")]+[place(o, (x, y, TOP+.28), scale=(1.15, .85, 1.5)) for x in (-.30, .05, .36) for o in coals(.20, 0, int(9*x)+s, 4, .5)]+[EP.flame((x, y, TOP+.42), (0, 0, 1), .075, h, .3, k, 6, int(x*20)+s) for x, h, k in ((-.34, .34, "glow_fire"), (-.08, .24, "glow_window"), (.18, .38, "glow_fire"), (.40, .26, "glow_window"))]
    m["A1"] = A
    # B1: two more spouts on the rim of the cauldron, to the left and to the right of the one it has; they tip with it
    B = []
    for s in (-1, 1):
        g = [cprism([(-.115, 0), (.115, 0), (.155, .12), (.110, .12), (.08, .045), (-.08, .045), (-.110, .12), (-.155, .12)], .30, (0, .65, 0), IRON, kind="metal")]; f = MB(); f.face([(-.095, .47, .075), (.095, .47, .075), (.095, .79, .075), (-.095, .79, .075)], "gold", UP)
        B += grp(g+[f.obj("glow_ember"), place(cbox((.35, .06, .15), color=BR, ch=.012, kind="metal"), (0, .775, -.018))], (0, -.04, KP+.20), (0, 0, -s*39))
    m["B1_Cauldron"] = B
    # A2 / B2: on the right bastion
    P = V((KX+.10, -.05, KT)); A = []
    pot = lambda r, c, k: [lathe([(r*.7, 0), (r, r*.5), (r*1.02, r*1.0), (r*.8, r*1.5), (r*.92, r*1.62), (r*.92, r*1.74), (r*.72, r*1.74), (r*.70, r*1.5)], color=c, sides=11, bevel=0, kind=k)]
    for x, y, r in ((-.15, -.23, .115), (-.05, .02, .145), (.195, .05, .098)):
        A += grp(pot(r, lit("a5552f", 1.25, .7), "vc")+[lathe([(r*.74, r*1.62), (0, r*1.72)], color="120f12", sides=11, bevel=0, kind="metal")]+[tube([hx(r*.80, a, r*1.76), hx(r*1.0, a, r*1.70), hx(r*1.04, a, r*1.1), hx(r*1.03, a, r*l)], [r*.18, r*.22, r*.16, r*.20], "161216", 5, "metal") for a, l in ((250, .45), (290, .8), (205, .75), (20, .5), (120, .6))], P+V((x, y, 0)))
    m["A2"] = A; gr = "a8c832"; g = pot(.24, IRON, "metal")+[hoop(.245, .20, .05, 11, 11, BRASS, .012), lathe([(.18, .385), (0, .41)], color=gr, sides=11, bevel=0)]+[lathe([(r, .39), (r*.6, .39+r*.5), (0, .39+r*.6)], (x, y, 0), mul(c, 1.0), 8, bevel=0) for x, y, r, c in ((.06, .05, .075, "d8e85a"), (-.08, .02, .06, "c0dc40"), (.0, -.09, .06, "e8f07a"), (.10, -.05, .04, "d8e85a"))]+[tube([hx(.21, a, .41), hx(.25, a, .38), hx(.262, a, .26), hx(.255, a, l)], [.035, .045, .035, .045], gr, 5) for a, l in ((255, .10), (300, .2), (215, .18), (80, .15))]
    g += [ball(r, p, c, (1, 1, 1), 1) for r, p, c in ((.035, (.05, 0, .52), "d8e85a"), (.025, (-.05, .04, .58), "e8f07a"))]; m["B2"] = grp(g, P+V((0, -.03, 0)), (0, 0, 0), .90)
    # A3: a brass dragon rears up at the right end and breathes fire to the front; B3: burning oil in a trough along both bastions
    X = KX+.52; D = [tube([(X, .02, TOP), (X+.02, -.02, .45), (X+.0, -.06, .85), (X-.0, .02, 1.16), (X, .16, 1.28)], [.13, .125, .11, .10, .10], lambda p, n: mul(BRASS, 1.15 if n.z > .3 or n.y < -.3 else .8), 8, "metal")]+dragon_head((X, .15, 1.29), (0, 1, -.10), .80)
    for i, (y, z) in enumerate(((-.16, .40), (-.18, .60), (-.18, .80), (-.13, 1.0), (-.04, 1.18))): D.append(aim(cone(.05, .16, (0, 0, 0), COPPER, 4, bevel=0, kind="metal"), (X, y+.03, z), (0, -.9, .55)))
    D += [EP.flame((X, .50, 1.23), (0, 1, .10), .085, .42, .2, "glow_fire", 6, 3), EP.flame((X, .48, 1.24), (0, 1, .25), .05, .26, .3, "glow_window", 5, 5)]; m["A3"] = D; B = []
    for s in (-1, 1):
        B += [cbox((.80, .20, .15), (s*(KX+.07), .52, .60), IRON, ch=.03, taper=1.05, kind="metal"), cbox((.70, .12, .02), (s*(KX+.07), .52, .745), "gold", ch=.004, kind="glow_ember")]+[place(cbox((.05, .24, .19), color=BR, ch=.012, kind="metal"), (s*(KX+.07)+x, .52, .585)) for x in (-.37, .37)]+[beam((s*KX+x, .40, .40), (s*KX+x, .56, .61), .06, None, IRON("", UP), (1, 0, 0), 0, False) for x in (-.3, .3)]
        B += [EP.flame((s*(KX+.07)+x, .52, .74), (0, .12, 1), .075, h, .28, k, 6, int(x*30)+s) for x, h, k in ((-.28, .32, "glow_fire"), (-.14, .25, "glow_window"), (.0, .22, "glow_fire"), (.15, .26, "glow_window"), (.29, .34, "glow_fire"))]
    m["B3"] = B; parts("kettle", m, KA)
# ================================================================ HAMMER
HP, HL, HR = V((0, -.17, .98)), 1.07, 52          # the axle of the beam, how long the beam is to the middle of the head, how high it hangs at rest (degrees)
AZ, HH = .60, .345          # top of the anvil, half the height of the hammer's head
def raised(L):
    """What is built with the hammer lying on the anvil is lifted to where it hangs at rest."""
    M = Matrix.Translation(HP) @ Matrix.Rotation(math.radians(HR), 4, "X") @ Matrix.Translation(-HP)
    for o in L: o.data.transform(M)
    return L
def hammer():
    """A giant forge hammer on an oak beam, hung between two granite shoulders over an anvil as large as a cart."""
    foot = paving("chevron"); b = []; idle, fire = {}, {}; T = 1.5; HY = HP.y+HL
    for s in (-1, 1):
        b += tower_block(.86, 1.06, TOP-.03, .50, 1, (s*1.26, HP.y-.02), .16, .02, .40, 3+s, .06)+tower_block(.70, .84, .54, 1.24, 2, (s*1.22, HP.y-.02), .14, .05, .36, 6+s, .09, over=.05)
        b += [place(slit(.13, .34), (s*1.22, HP.y-.455, .68), (0, 0, 180)), place(slit(.13, .34), (s*1.585, HP.y, .68), (0, 0, -90*s))]
        # a low roof of the Thane's red tiles on each shoulder, cut off flat for the fire of level 3: from above it is most of what one sees of him
        b.append(tiled_roof(.60, 1.22, .26, 8, 3, .19, 1.0, top=.27, seed=6+s, colors=REDS, rw=.03, at=(s*1.22, HP.y-.02))); b.append(slab(octo(.44, .44, .12, (s*1.22, HP.y-.02)), 1.47, .05))
        # the bearing: an iron plate with brass studs on the inner face
        X = s*.845; b += [place(cbox((.08, .46, .46), color=IRON, ch=.03, kind="metal"), (X, HP.y, HP.z-.23)), aim(lathe([(.17, 0), (.17, .05), (.12, .08), (0, .085)], color=BR, sides=12, bevel=0, kind="metal"), (X-s*.03, HP.y, HP.z), (-s, 0, 0))]; mt = MB(); [nail(mt, V((X-s*.04, HP.y+y, HP.z+z)), (-s, 0, 0), .03, BRASS) for y in (-.18, .18) for z in (-.18, .18)]; b.append(mt.obj("metal"))
    # the anvil on its block of basalt
    b += [ring_wall(octo(1.12, .86, .18, (0, HY)), octo(1.04, .78, .18, (0, HY)), TOP-.03, .33, 1, .40, 4, depth=.035, bevel=.02, **DARK), slab(octo(1.04, .78, .18, (0, HY)), .315, .03, "3c383c")]
    b += [place(U.loft([(0, .33, .25), (.05, .31, .23), (.11, .25, .19), (.14, .27, .20), (.17, .41, .27), (.255, .42, .28)], IRON, 8, "metal", sq=3.2), (0, HY, .345)), place(U.loft([(0, .15, .07), (.12, .12, .055), (.26, .04, .02)], IRON, 8, "metal", "x", sq=2.6), (.40, HY, AZ-.075)), place(hammer_sign(.18, .03), (0, HY-.245, .445), (0, 0, 180))]
    base = strip_down(join(b, "Base"), -.8)
    # ---- the hammer: oak beam, iron straps, a head of black iron with brass bands
    B0, B1 = V((0, HP.y-.25, HP.z)), V((0, HY+.20, HP.z)); h = [beam(B0, B1, .25, .27, "8a5a32", cuts=3, seed=3)]+[strap((0, y, HP.z), (0, 1, 0), .25, .27, .07, "iron") for y in (HP.y+.24, HP.y+.50)]+[aim(cyl(.095, 1.60, (0, 0, -.80), IRON, sides=10, bevel=0, kind="metal"), HP, (1, 0, 0))]
    h += [cbox((.30, .10, .33), (0, HP.y-.25, HP.z-.165), IRON, ch=.03, kind="metal"), cbox((.36, .30, .36), (0, HP.y, HP.z-.18), IRON, ch=.04, kind="metal")]
    head = lambda w, d, z0, z1, c, ch=.05: cbox((w, d, z1-z0), (0, HY, HP.z+z0), c, ch=ch, kind="metal"); ir = lambda p, n: mul("757380", 1.35 if n.z > .55 else 1.05 if n.z > .1 or n.y < -.5 else .75)
    h += [head(.72, .52, -HH, -.19, ir, .045), head(.62, .43, -.22, .22, ir, .03), head(.72, .52, .19, HH, ir, .045), head(.66, .47, -.20, -.13, BR, .015), head(.66, .47, .13, .20, BR, .015)]
    h += [place(hammer_sign(.30, .02), (0, HY-.225, HP.z-.01), (0, 0, 180))]; ha = join_at(raised(h), "Hammer", HP, base); empty("Muzzle", (0, HY, AZ), base)
    fire[ha] = {"rot": [(0, (0, 0, 0)), (.14, (9, 0, 0)), (.30, (14, 0, 0)), (.40, (4, 0, 0)), (.467, (-14, 0, 0)), (.55, (-HR, 0, 0)), (.60, (-HR+3.5, 0, 0)), (.667, (-HR, 0, 0)), (.80, (-HR, 0, 0)), (1.05, (-HR+18, 0, 0)), (1.35, (-3, 0, 0)), (1.42, (1.5, 0, 0)), (T, (0, 0, 0))]}; idle[ha] = {"rot": [(2.4*k/8, (1.3*math.sin(2*math.pi*k/8), 0, 0)) for k in range(9)]}
    # ---- the smith at the right shoulder; he hauls at the chain that lifts it and ducks when it falls
    at = V((1.93, -.10, TOP)); g = dwarf(7, cap=True, apron=True)+arm((.20, .03, .46), (.31, .10, .52), (.17, .30, .60))+arm((-.20, .03, .46), (-.31, .12, .38), (-.17, .30, .42)); m = join_at(grp(g, at, (0, 0, 112)), "Smith", at, base)
    ch = [U.loop((0, 0, z), .032, .050, .013, "7a7884", 6, 4, (0, 0, 90*(i % 2)), "metal") for i, z in enumerate(x*.078 for x in range(9))]; b2 = grp(ch, at+V((-.30, -.02, .28))); c_ = join_at(b2+[place(cbox((.09, .44, .10), color=OAK, ch=.02), at+V((-.42, -.10, .96)), (0, 0, 90)) for _ in (0,)], "Chain", at+V((-.30, -.02, 1.0)), base)
    fire[m] = {"rot": [(0, (0, 0, 0)), (.14, (0, 5, 0)), (.40, (0, 0, 0)), (.55, (0, 9, -14)), (.80, (0, 9, -14)), (1.05, (0, -6, 0)), (1.35, (0, 6, 0)), (T, (0, 0, 0))], "loc": [(0, V()), (.42, V()), (.55, V((.02, 0, -.05))), (.80, V((.02, 0, -.05))), (1.05, V()), (T, V())]}; idle[m] = {"rot": [(2.4*k/8, (1.5*math.sin(2*math.pi*k/8), 0, 4*math.sin(2*math.pi*k/8+.6))) for k in range(9)]}
    # ---- level 2: brass slabs on the shoulders, red banners behind. Level 3: fires on both shoulders, brass teeth along the beam
    L = []; F = []
    for s in (-1, 1): L += [slab(octo(.50, .50, .13, (s*1.22, HP.y-.02)), 1.50, .05, BRASS, .018, "metal"), place(banner(.40, .62, 5+s, .10), (s*1.24, HP.y-.60, 1.22), (0, 0, 180))]
    lv = join_at(L, "Lv2", (0, 0, 0), base); L = []
    for s in (-1, 1): o, f = bowl(.24, .22, s+3, True, .46); at = (s*1.22, HP.y-.02, 1.53); L += grp(o, at); F.append(grp(f, at))
    l3 = join_at(L, "Lv3", (0, 0, 0), lv); [flicker(f, "Fire%d" % i, l3, idle) for i, f in enumerate(F)]
    clip("idle", 2.4, idle, loop=True); clip("fire", T, fire); done("hammer")
def hammer_trim():
    m = {}; HY = HP.y+HL; z1 = HP.z+HH; L = []; S = "8f8d98"; mt = MB(); st = lambda p, n: mul(S, 1.25 if abs(n.z) > .5 else 1.0 if n.y < 0 else .75)
    # A1: steel plates over the top and the sides of the head, big studs
    for y in (-.21, .21): L.append(cbox((.84, .16, .07), (0, HY+y, z1-.015), st, ch=.02, kind="metal"))
    for x in (-.33, .33): L.append(cbox((.17, .28, .07), (x, HY, z1-.018), st, ch=.02, kind="metal")); L.append(cbox((.08, .58, .62), (x*1.25, HY, HP.z-.31), st, ch=.025, kind="metal"))
    for x in (-.35, -.12, .12, .35): [nail(mt, V((x, HY+y, z1+.054)), UP, .038, BRASS) for y in (-.21, .21)]
    for s in (-1, 1): [nail(mt, V((s*.452, HY+y, HP.z+z)), (s, 0, 0), .036, BRASS) for y in (-.2, .2) for z in (-.22, .22)]
    m["A1_Hammer"] = raised(L+[mt.obj("metal")])
    # B1: the great bellows behind the left shoulder
    B = []; N = 6; O = lambda k, z, sq=1.0: [V((x*k, (y-.1)*k+.1, z)) for x, y in ((-.10, .52), (.10, .52), (.27, .16), (.33, -.14), (.22, -.40), (-.22, -.40), (-.33, -.14), (-.27, .16))]; zz = lambda p, t: .10+t*(.40-.40*(p.y+.4)/1.05); mb = MB(); lay = [[V((p.x, p.y, zz(p, i/N))) for p in O(1.0 if i % 2 == 0 else .82, 0)] for i in range(N+1)]
    for i in range(N):
        for j in range(8): q = (j+1) % 8; mb.face((lay[i][j], lay[i][q], lay[i+1][q], lay[i+1][j]), [mul("9a5c33", .7 if i % 2 else 1.25)]*2+[mul("9a5c33", 1.25 if i % 2 else .7)]*2, V(((lay[i][j]+lay[i][q]).x, (lay[i][j]+lay[i][q]).y, 0)))
    for t, up in ((0, 0), (1, 1)): P = O(1.10, 0); lo = [V((p.x, p.y, zz(p, t)-(0 if up else .05))) for p in P]; hi = [p+UP*.055 for p in lo]; mb.face(hi, mul(OAKL, 1.05), UP); [mb.face((lo[j], lo[(j+1) % 8], hi[(j+1) % 8], hi[j]), mul(OAK, 1.0), V((lo[j].x+lo[(j+1) % 8].x, lo[j].y+lo[(j+1) % 8].y, 0))) for j in range(8)]
    top = lambda x, y: V((x, y, zz(V((x, y, 0)), 1)+.06)); B += [mb.obj(), tube([(0, .46, .13), (0, .72, .13)], [.09, .05], BRASS, 8, "metal"), beam(top(0, -.34), top(0, .30), .08, .05, OAKD, cuts=0, rings=False), tube([top(0, -.30), top(0, -.44)+UP*.05, top(0, -.56)+UP*.02], [.035, .032, .032], OAKL, 6)]+[place(hammer_sign(.26, .02), rot=(-68, 0, 0), loc=top(.0, -.10)+UP*.045)]+[beam((x, -.40, .03), (x, .40, .03), .07, .07, OAKD, cuts=0, rings=False) for x in (-.18, .18)]
    m["B1"] = grp(B, (-1.99, -.27, TOP), (0, 0, -8), .92)
    # A2: a glowing ingot on the anvil. B2: a great bronze ring round it
    m["A2"] = [U.bx((.86, .25, .055), (0, HY, AZ-.005), "gold", bevel=.012, taper=(.95, .8), kind="glow_fire"), U.bx((.74, .13, .012), (0, HY, AZ+.045), "gold", bevel=0, kind="glow_window"), *[ball(r, (x, HY+y, AZ+z), "gold", (1, 1, 1), 1, kind="glow_window") for x, y, z, r in ((-.47, -.10, .09, .020), (-.42, .08, .16, .016), (-.53, .02, .19, .013), (.47, -.06, .10, .020), (.43, .10, .17, .016), (.54, .0, .20, .013))]]
    R = [place(torus(.60, .066, (0, 0, 0), COPPER, seg=20, sides=6), (0, HY, .44), scale=(1.0, .82, 1.0))]
    for i in range(10): a = 36*i+18; p = hx(1, a); R.append(place(cbox((.13, .17, .17), (0, 0, -.085), BR, ch=.025, kind="metal"), (p.x*.60, HY+p.y*.60*.82, .44), (0, 0, a+90)))
    m["B2"] = R
    # A3: runes burn on the top of the head. B3: a coin die with gold round it
    F = lambda x, y, o: V((o+x, HY+y, z1+.012)); m["A3_Hammer"] = raised([r for i, o in enumerate((-.155, 0, .155)) for r in rune_sign(i, .20, lambda x, y, o=o: F(x, y, o), UP, .030)]+[rune([V((x, HY-.265, HP.z+z)) for x, z in L], .026, (0, -1, 0)) for L in (((-.30, .27), (-.18, .24), (-.06, .30), (.08, .24), (.20, .29), (.30, .25)), ((-.30, -.24), (-.16, -.29), (0, -.23), (.14, -.29), (.30, -.25)))]+[rune([V((s*.317, HY-.14+.28*t, HP.z+z)) for t, z in ((0, .08), (.5, -.08), (1, .08))], .028, (s, 0, 0)) for s in (-1, 1)])
    P = [hewn(.44, .40, .24, (0, 0, 0), BASALT, ch=.03, rough=.04, seed=4), cbox((.30, .28, .07), (0, 0, .23), IRON, ch=.02, kind="metal"), coin(.115, .03, (0, 0, .305))]+[tube([(s*.17, 0, .22), (s*.17, 0, .74)], [.03, .03], IRON, 6, "metal") for s in (-1, 1)]+[cbox((.46, .20, .10), (0, 0, .70), IRON, ch=.025, kind="metal"), cyl(.05, .26, (0, 0, .62), IRON, sides=8, bevel=0, kind="metal"), cyl(.105, .12, (0, 0, .52), BR, sides=10, bevel=0, kind="metal"), beam((-.30, 0, .86), (.30, 0, .86), .06, None, OAKL, cuts=0, rings=False), ball(.05, (-.31, 0, .86), BR, detail=1, kind="metal"), ball(.05, (.31, 0, .86), BR, detail=1, kind="metal")]
    R = random.Random(4)
    for i in range(16): a = R.uniform(170, 380); r = R.uniform(.25, .40); P.append(coin(.062, .02, hx(r, a, .008+.018*(i % 3)+max(0, .30-r)*.5), (R.uniform(-22, 22), R.uniform(-22, 22), 0)))
    for x, y, n in ((-.30, -.20, 5), (.32, -.16, 3)): P += [coin(.066, .024, (x+R.uniform(-.008, .008), y, .026*i)) for i in range(n)]
    m["B3"] = grp(P, (1.86, -.72, TOP), (0, 0, 24), .98); parts("hammer", m)
def coin(r, h, loc, rot=(0, 0, 0)): return place(lathe([(r, 0), (r, h), (0, h)] if r < .1 else [(r, 0), (r, h), (r*.78, h), (r*.72, h*.8)], color=lambda p, n: mul("f2b93a", 1.2 if n.z > .5 else .8), sides=7 if r < .1 else 9, bevel=0, kind="metal"), loc, rot)
# ================================================================ ROCKETS
RA = 40; RD = V((0, math.cos(math.radians(RA)), math.sin(math.radians(RA)))); RN = V((0, -RD.z, RD.y)); RO = V((0, -.62, .50))          # how steeply the rack leans, along it, out of it, and the middle of its lower end
on = lambda x, t, h=0: RO+V((x, 0, 0))+RD*t+RN*h
def rocket(r=.15, l=.92, head=1.12, stick=True, paper=("a8231c", "c63325"), seed=1):
    """A fat red paper rocket of the festival kind along +Z from z=0, brow toward +Y: paper wound in stripes, brass bands, a carved dragon's head, a bamboo stick, a fuse."""
    mb = MB(); N = 12; M = 8; P = lambda i, k: V((r*math.cos(2*math.pi*i/N), r*math.sin(2*math.pi*i/N), l*k/M))
    for k in range(M):
        for i in range(N): c = paper[i // 2 % 2]; mb.face((P(i, k), P((i+1) % N, k), P((i+1) % N, k+1), P(i, k+1)), "e6c68c" if k in (2, 5) else c, P(i, k)+P(i+1, k)-V((0, 0, 2*l*k/M)))
    b = [mb.obj(), lathe([(r*.55, -.05), (r*1.02, .0), (r*1.02, .012), (0, .013)], color=lit("3a2a26", 1.2, .9), sides=N, bevel=0)]+[hoop(r, z, .05, N, 0, BRASS, .014) for z in (.02, l-.06)]
    if stick: b.append(tube([(0, -r*1.0, l*.72), (0, -r*1.0, -.34)], [.020, .017], lit("c9a65a", 1.2, .8), 5))
    b.append(tube([(0, 0, -.04), (.02, .03, -.10), (-.01, .05, -.16)], [.012, .011, .009], "e8dcc0", 4))
    if head: b += snout(r, l, head)
    return b
def snout(r, l, k_):
    """The carved head on a rocket: gilded wood, dark red horns and brow."""
    k = r/.15*k_; L = dragon_head((0, 0, 0), (0, 0, 1), k, "e3a63c", "7d1712", open_=24); return [place(o, (0, 0, l+.02)) for o in L]
def rockets():
    """An oak and iron rack on a turning ring, leaned to the sky, on it three fat red festival rockets with carved dragons' heads; a dwarf with a torch lights them."""
    foot = paving("triangle"); b = [place(EP.turntable(.84, TOP-.01, 3))]; idle, fire = {}, {}; T = 1.45; zf = TOP+.075
    # the left hexagon: an open chest with the next ones
    c = [cbox((.62, .86, .34), (0, 0, 0), lit("8a5a32", 1.25, .8), ch=.02), cbox((.52, .76, .02), (0, 0, .335), "2a1c14", ch=.004)]+[cbox((.66, .07, .37), (0, y, 0), IRON, ch=.012, kind="metal") for y in (-.33, .33)]+[beam((x, -.45, .345), (x, .45, .345), .07, .05, OAKL, cuts=0, rings=False) for x in (-.30, .30)]
    for x, y in ((-.14, -.20), (.13, -.22), (-.13, .06), (.14, .05), (.0, .29)): c += grp([lathe([(.095, 0), (.095, .30), (.105, .31), (0, .46)], color=lambda p, n: mul(BRASS if p.z > .31 else "a8231c" if int(p.z*14) % 2 else "c63325", 1.1), sides=8, bevel=0)], (x, y, .20), (8*x*10, 6*y*10, 0))
    b += grp(c, (-1.53, .03, TOP), (0, 0, 4), .78); base = strip_down(join(b, "Base"), -.8); head = empty("Head", (0, 0, zf))
    # ---- the rack
    f = []
    for x in (-.60, .60):
        f += [beam((x, -.80, zf+.06), (x, .62, zf+.06), .12, .13, OAKD, cuts=1, seed=x), beam(on(x, -.12, -.20), on(x, 1.14, -.20), .11, .13, "8a5a32", RN, 2, True, x+1), beam((x, .50, zf+.08), on(x, 1.0, -.24), .10, None, OAK, (0, 1, 0), 1, False, x+2)]+[strap(on(x, t, -.20), RD, .11, .13, .06, "iron", RN) for t in (.12, .86)]+[place(ball(.075, detail=1, color=BR, kind="metal"), on(x, 1.17, -.20))]
    for t in (.10, .84): f.append(beam(on(-.68, t, -.16), on(.68, t, -.16), .10, .09, OAK, RN, 1, True, t))
    f += [beam((-.66, y, zf+.05), (.66, y, zf+.05), .11, .10, OAKD, cuts=1, seed=y) for y in (-.70, .50)]
    for x in (-.37, 0, .37):          # iron cradles
        for t in (.10, .84): f.append(along(U.loop((0, 0, 0), .168, .168, .022, IRON, 12, 4, (90, 0, 0), "metal"), on(x, t), RD, RN))
    fr = strip_down(join(f, "Rack"), -.85); parent(fr, head); empty("Muzzle", on(0, 1.35), head); fire[fr] = {"rot": [(0, (0, 0, 0)), (.15, (0, 0, 0)), (.20, (2.2, 0, 0)), (.32, (-1, 0, 0)), (.45, (0, 0, 0)), (T, (0, 0, 0))]}
    for x, nm, d in ((0, "RocketC", 0), (-.37, "RocketL", .067), (.37, "RocketR", .133)):
        o = join_at([along(q, on(x, 0), RD, RN) for q in rocket(seed=int(9*x+9))], nm, on(x, 0), head)
        fire[o] = {"loc": [(0, V()), (.10+d, V()), (.15+d, RD*.10), (.25+d, RD*1.3), (.27+d, V()), (.95, RD*-.30), (1.25, V()), (T, V())], "scale": [(0, 1), (.25+d, 1), (.27+d, .001), (.92, .001), (1.0, 1), (T, 1)]}
    # ---- the gunner with his torch
    at = V((-.80, -.62, TOP)); g = dwarf(9, cap=False)+arm((.20, .03, .46), (.32, .12, .42), (.40, .32, .50))+arm((-.20, .02, .46), (-.32, -.02, .32), (-.22, .12, .24))
    g += [tube([(.36, .24, .42), (.46, .46, .64)], [.022, .028], OAKL, 6), aim(lathe([(.03, 0), (.055, .03), (.055, .09), (0, .10)], color="3a2a26", sides=7, bevel=0), (.45, .44, .62), (.10, .22, .22))]; m = join_at(grp(g, at, (0, 0, -38), 1.0), "Gunner", at, head)
    q = Matrix.Rotation(math.radians(-38), 3, "Z") @ V((.49, .54, .70))+at; flicker([EP.flame(q, (0, .15, 1), .062, .26, .25, "glow_fire", 6, 2), EP.flame(q+V((.01, -.03, 0)), (0, .1, 1), .036, .15, .25, "glow_window", 5, 4)], "Torch", m, idle)
    fire[m] = {"rot": [(0, (0, 0, 0)), (.067, (-9, 0, -8)), (.15, (-4, 0, 0)), (.30, (12, 0, 16)), (.70, (9, 0, 14)), (1.1, (0, 0, 0)), (T, (0, 0, 0))]}; idle[m] = {"rot": [(2.4*k/8, (1.5*math.sin(2*math.pi*k/8), 0, 5*math.sin(2*math.pi*k/8+.6))) for k in range(9)]}
    # ---- level 2: brass on the beams, a red cloth over the front of the rack. Level 3: two dragon posts with streamers
    L = []
    for x in (-.60, .60): L += [strap(on(x, t, -.20), RD, .125, .145, .10, BRASS, RN) for t in (-.06, .49)]+[place(cbox((.18, .12, .19), color=BR, ch=.03, kind="metal"), (x, y, zf-.03)) for y in (-.82, .64)]
    for s in (-1, 1): L.append(place(banner(.62, .40, 5+s, .09), on(s*.70, .46, -.15), (0, 0, -90*s)))
    lv = join_at(L, "Lv2", (0, 0, zf), head); L = []
    for s in (-1, 1): L += [beam((s*.60, .60, zf+.10), (s*.60, .60, 1.86), .085, None, OAKD, (0, 1, 0), 0, False)]+dragon_head((s*.60, .60, 1.90), (0, .9, .25), .62)
    l3 = join_at(L, "Lv3", (0, 0, zf), lv)
    for s, nm in ((-1, "StreamerL"), (1, "StreamerR")): p, k = pennant((s*.60, .57, 1.72), .50, .17, 3, l3, nm, ang=200, ph=s); idle.update(k)
    clip("idle", 2.4, idle, loop=True); clip("fire", T, fire); done("rockets")
def white(o):
    if o.data.materials[0].name == "vc":
        for c in o.data.color_attributes["Col"].data: c.color = (1, .99, .93, 1)
        spare(o)
    return o
def rockets_trim():
    m = {}; zf = TOP+.075; L = []
    # A1: two bamboo tubes bound with iron at the sides of the rack, a rocket looks out of each
    for s in (-1, 1):
        x = s*.84; t = lathe([(.150, 0), (.158, .02), (.150, .30), (.162, .32), (.150, .34), (.150, .62), (.162, .64), (.150, .66), (.150, .84), (.118, .84), (.112, .70), (0, .70)], color=lambda p, n: mul("cdb062", (1.12 if n.z > -.5 and abs(p.z-.32) > .03 and abs(p.z-.64) > .03 else .72)*(.95 if int(math.degrees(math.atan2(p.y, p.x))//45) % 2 else 1.05)), sides=12, bevel=0)
        L += [along(q, on(x, .56), RD, RN) for q in [t, hoop(.150, .10, .06, 12, 6, "iron", .016), hoop(.150, .74, .06, 12, 6, "iron", .016), lathe([(.10, .70), (.10, .90), (.115, .92), (0, 1.12)], color=lambda p, n: mul(BRASS if p.z > .91 else "c63325", 1.1), sides=9, bevel=0)]]+[beam(on(s*.60, t, -.17), on(s*.98, t, -.17), .08, .07, OAK, RN, 0, False) for t in (.70, 1.06)]
    m["HA1"] = L
    # B1: one fat rocket stands ready on its own block
    at = V((.80, -1.16, TOP)); m["B1"] = grp([place(o, (0, 0, .30)) for o in rocket(.235, .86, .80, stick=False)]+[lathe([(.30, 0), (.30, .06), (.20, .16), (.20, .24), (.27, .28), (.27, .31)], color=lit("8a5a32", 1.25, .75), sides=8, bevel=0), hoop(.20, .17, .06, 8, 8, "iron", .012)], at, (0, 0, 150))
    # A2: a white flare on a tall pole. B2: iron spikes on the rockets
    at = V((-1.42, -.64, TOP)); m["A2"] = grp([hewn(.24, .24, .12, (0, 0, 0), BASALT, seed=2), beam((0, 0, .08), (0, 0, 1.75), .065, None, OAKD, cuts=0, rings=False), lathe([(.05, 1.74), (.13, 1.80), (.15, 1.88), (.13, 1.90), (.10, 1.86)], color=IRON, sides=9, bevel=0, kind="metal")]+[white(EP.flame((x, y, 1.86), (x, y, 1), r, h, .18, k, 6, i+2)) for i, (x, y, r, h, k) in enumerate(((0, 0, .115, .50, "vc"), (.05, -.03, .08, .34, "glow_window"), (-.05, .02, .07, .30, "glow_window")))]+[aim(cone(.024, .17, (0, 0, 0), "fffef6", 4, bevel=0), hx(.16, a, 1.98), hx(1, a, .5)) for a in (20, 92, 164, 236, 308)], at)
    for x, nm in ((-.37, "L"), (0, "C"), (.37, "R")):
        k = [lathe([(.152, .80), (.172, .83), (.172, .92), (.150, .96)], color=IRON, sides=10, bevel=0, kind="metal")]+[aim(cone(.040, .15, (0, 0, 0), "9a98a4", 4, bevel=0, kind="metal"), hx(.165, a, .875), hx(1, a, .45)) for a in (42, 74, 106, 138)]+[place(cone(.055, .22, (0, 0, 0), "9a98a4", 5, bevel=0, kind="metal"), (0, .015, 1.27)), hoop(.045, 1.235, .05, 8, 0, "iron", .012)]; m["B2_Rocket"+nm] = [along(o, on(x, 0), RD, RN) for o in k]
    # A3: a wheel of small fireworks. B3: tall launching rails with coils of fuse
    at = V((1.02, 1.30, TOP)); W = [hewn(.28, .28, .12, (0, 0, 0), BASALT, seed=3), beam((0, .06, .08), (0, .06, 1.12), .085, None, OAKD, cuts=0, rings=False)]; w = [torus(.33, .026, (0, 0, 0), OAKL, (90, 0, 0), 16, 5, "vc"), aim(lathe([(.08, -.05), (.08, .05), (0, .09)], color=BR, sides=8, bevel=0, kind="metal"), (0, 0, 0), (0, -1, 0))]
    for i in range(8):
        a = 45*i; d = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); t = V((-d.z, 0, d.x)); w += [tube([d*.05, d*.33], [.018, .018], OAKL, 4)] if i % 2 == 0 else []; w += [aim(lathe([(.045, -.12), (.045, .08), (.052, .085), (0, .17)], color=lambda p, n, i=i: mul(BRASS if p.z > .08 else ("c63325", "e8a93a")[i % 2], 1.1), sides=7, bevel=0), d*.35+V((0, -.02, 0)), t), EP.flame(d*.35-t*.12, -t+d*.25, .045, .20, .3, ("glow_fire", "glow_window")[i % 2], 5, i)]
    m["A3"] = grp(W+grp(w, (0, -.03, 1.14)), at, (0, 0, -8)); R = []
    for x in (-.185, .185): R += [beam(on(x, .92, -.215), on(x, 2.12, -.215), .065, .085, OAKL, RN, 1, True, x)]+[strap(on(x, t, -.215), RD, .065, .085, .06, BRASS, RN, False) for t in (1.44, 2.06)]
    R += [beam(on(-.34, t, -.27), on(.34, t, -.27), .055, .055, OAKD, RN, 0, False) for t in (1.50, 1.98)]+[beam((s*.24, .60, zf+.10), on(s*.24, 1.72, -.28), .06, None, OAKD, (0, 1, 0), 0, False) for s in (-1, 1)]
    R += [along(torus(.112-.022*(i//2), .024, (0, 0, .040*(i % 2)), "eadfc2" if i % 2 else "c0a878", seg=12, sides=4, kind="vc"), on(0, 1.74, -.235), RN) for i in range(4)]+[tube([on(.0, 1.86, -.20), on(-.03, 1.95, -.20), on(.02, 2.06, -.21)], [.015, .014, .010], "eadfc2", 4)]          # the coil of fuse hangs between them
    m["HB3"] = R; parts("rockets", m)
def proj_rocket(): join(grp([along(o, (0, 0, 0), (0, 1, 0)) for o in rocket(.105, .52)], (0, -.40, 0)), "Rocket"); shade_scene(ao=.2, ground=False); export("towers", "proj_rocket")
def dragon_head(at, d, k=1.0, c=BRASS, c2=COPPER, kind="metal", open_=16):
    """A carved dragon's head whose neck ends at `at`, looking along d, about .42 k long."""
    F = lambda hi, lo: (lambda p, n: mul(c, hi if n.y > .3 else 1 if n.y > -.3 else lo)); E = lambda hi, lo: (lambda p, n: mul(c2, hi if n.y > .3 else 1 if n.y > -.3 else lo))          # along +Z, its brow toward +Y
    b = [U.loft([(-.06, .115, .115), (.03, .145, .135), (.10, .135, (.125, .10), 0, .01), (.17, .095, (.085, .05), 0, .02), (.30, .080, (.060, .04), 0, .02), (.37, .055, (.045, .035), 0, .02)], F(1.2, .7), 8, kind, sq=2.6)]
    b += [place(U.loft([(0, .095, .045), (.10, .085, .04), (.26, .06, .030), (.31, .03, .02)], F(1.0, .6), 8, kind, sq=2.6), (0, -.085, .06), (open_, 0, 0))]
    for s in (-1, 1): b += [tube([(s*.085, .09, .05), (s*.13, .16, -.05), (s*.15, .19, -.18), (s*.13, .17, -.28)], [.042, .036, .024, 0], E(1.3, .8), 6, kind), tube([(s*.05, .095, .20), (s*.095, .115, .11), (s*.11, .10, .03)], [.018, .034, .016], E(1.2, .8), 5, kind), ball(.026, (s*.098, .062, .145), "gold", (.6, 1, 1.2), 1, kind="glow_eye"), ball(.026, (s*.035, .065, .345), F(1.2, .8), (1, 1, 1.2), 1, kind=kind)]+[aim(cone(.014, .06, (0, 0, 0), "efe0bc", 4, bevel=0), (s*x, y, z), (0, -1, 0)) for x, y, z in ((.05, -.005, .33), (.065, -.01, .25))]+[aim(cone(.045, .15, (0, 0, 0), E(1.2, .8), 4, bevel=0, kind=kind), (s*.13, .0, .0), (s*.7, .1, -.8))]
    q = V(d).normalized(); return [along(place(o, scale=k), V(at), q, UP) for o in b]
def proj_axe(): join(grp(axe(.62, 1.15), (0, -.03, -.40)), "Axe"); shade_scene(ao=.2, ground=False); export("towers", "proj_axe")
ALL = {k: v for k, v in list(globals().items()) if k in ("axes", "axes_trim", "kettle", "kettle_trim", "hammer", "hammer_trim", "rockets", "rockets_trim", "proj_axe", "proj_rocket")}
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), list(ALL))
    for n in only: reset(); ALL[n]()
