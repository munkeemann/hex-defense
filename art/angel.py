"""The two great skills with a body of their own: the Angel of Dawn (Marshal) and the Old Wyrm (Thane).   python art/build.py angel.py [--only=angel,wyrm] [--look]
Both fly, so nothing stands on the ground: their origin is where the game carries them (heavens.gd). Seen from about 50 degrees above: wings lie rather flat and show their backs."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import *
from craft import MB
W2 = 2*math.pi
def feather(mb, at, d, n, long, wide, base, tip, thick=.012):
    """one feather: a long leaf with a ridge on both sides, from `at` along d, its broad side towards n"""
    d = Vector(d).normalized(); s = d.cross(Vector(n)).normalized(); n = s.cross(d).normalized(); at = Vector(at)
    rows = [(0,.30),(.22,.86),(.62,1.0),(.86,.70),(1.0,.0)]; P = []
    for v, w in rows:
        m = at+d*long*v-n*.05*long*v*v; P.append((m-s*wide*.5*w, m+n*thick*(1.6-v), m+s*wide*.5*w, m-n*thick*(1.2-v), mix(base, tip, v)))
    for a, b in zip(P, P[1:]):
        for i, j, o in ((0,1,n-s*.4),(1,2,n+s*.4),(2,3,-n+s*.4),(3,0,-n-s*.4)): mb.face([a[i], a[j], b[j], b[i]], mul(mix(a[4], b[4], .5), 1.0 if i < 2 else .84), o)
def mul(c, f): return tuple(min(1, x*f) for x in col(c))
def joined(objs, name, at, par):
    o = join([q for q in objs if q], name); pivot(o, Vector(at)); parent(o, par); return o
def flat_shots(name, H, cells, W=None): sheet_render(name, cells, 4, H, W, 300, False)

# ================================================================ the Angel of Dawn
def angel():
    reset(); WH, WS, GD, GL, HA, HD, SK = "fbf8f0", "d9deea", "c98f2a", "f0c04a", "f6d27a", "d9a544", "f0c9a4"; root = empty("Root")
    # gown: narrow waist, long folds that stream behind her
    def gown(u, v):
        a = W2*u; f = 1+.13*v*math.cos(a*9); r = .115+.05*v+.17*v*v; y = -.10*v-.62*v*v; return (r*f*math.cos(a), r*f*.86*math.sin(a)+y, -.02-1.02*v+.16*v*v+.05*math.sin(a*3)*v)
    skirt_ = sheet(gown, 36, 9, .014, lambda u, v: GL if v > .90 else mix(WS, WH, .5+.5*math.cos(W2*u*9)) if v > .08 else GD)
    sash = lambda s: sheet(lambda u, v: (s*(.07+.05*u+.10*v), .115-.16*v-.55*v*v+.03*math.sin(6*v+s), .0-.80*v+.02*u), 2, 8, .012, lambda u, v: GL if v > .92 else "4d86e0", lambda u, v: "3a6bc4")
    chest = [loft([(-.04,.108,.086),(.03,.112,.090),(.13,.142,(.122,.098)),(.21,.158,(.128,.100)),(.265,.140,(.092,.092)),(.30,.06,.06)], WH, 12, "metal", sq=2.2), loft([(-.055,.114,.092),(-.045,.124,.102),(-.010,.124,.102),(0,.114,.092)], GL, 12, "metal"),
        stack([(-.12,.055),(0,.095),(.12,.055),(.085,-.05),(0,-.115),(-.085,-.05)], [(1,0),(1,.012),(.85,.022),(.1,.036)], [GL,GL,GL,WH,WH], "metal", (0,.108,.185), bend=1.8), stack([(0,.034),(.024,0),(0,-.034),(-.024,0)], [(1,0),(.4,.016)], "ffffff", "glow_eye", (0,.140,.190)), tube([(0,0,.27),(0,.008,.38)], [.050,.044], SK, 8)]
    body = joined([skirt_, sash(1), sash(-1)]+chest, "Body", (0,0,0), root)
    # head: calm face, hair that streams back, a ring of light
    face = [loft([(-.060,.020,(.030,.03),0,.050),(-.042,.044,(.056,.045),0,.028),(-.005,.068,(.076,.072),0,.010),(.035,.080,(.082,.088),0,.002),(.075,.086,(.082,.095)),(.115,.084,(.080,.096)),(.150,.068,(.064,.080)),(.172,.03,.035)], SK, 12, sq=2.15),
        *both(bx((.034,.012,.008), (.034,.081,.056), "6a4a28", (0,-4,-13), 0)), bx((.030,.012,.007), (0,.0825,-.012), "b0584a", bevel=0),
        loft([(.070,.092,(.0,.106),0,-.012),(.120,.098,(.050,.112),0,-.006),(.150,.088,(.072,.103),0,-.004),(.180,.05,.06),(.194,.01,.01)], lambda c, n: col(HA if int((math.degrees(math.atan2(c.y, c.x))+360)//20) % 2 else HD), 14, sq=2.1), loft([(.106,.100,(.090,.114),0,-.004),(.112,.107,(.097,.121),0,-.004),(.126,.106,(.096,.120),0,-.004),(.132,.098,(.088,.112),0,-.004)], GL, 12, "metal")]
    for i, (x, c) in enumerate(((-.075,HD),(-.045,HA),(-.015,HD),(.015,HA),(.045,HD),(.075,HA))): face.append(tube([(x,-.06,.13),(x*1.3,-.15,.06),(x*1.7,-.26,-.02),(x*2.1,-.40-.02*(i % 2),-.05),(x*2.0,-.56-.05*(i % 2),-.02)], [.030,.040,.036,.024,0], c, 6))
    N = (0,.008,.385); halo = [tube([(.165*math.cos(W2*i/24), .165*math.sin(W2*i/24), 0) for i in range(25)], [.0145]*25, "ffffff", 6, "glow_eye")]; grp(halo, (0,-.03,.235), (-12,0,0))
    head = joined(grp(face+halo, N, scale=1.12), "Head", N, body)
    # arms: the right one lifts the star of dawn on its staff, the left lies open
    def pauld(s): return [dome(.080, .085, WH, 10, GL, th=.018)]
    P0, E0, H0 = (.165,0,.235), (.27,.06,.115), (.33,.22,.20); m3 = lambda p: (-p[0],p[1],p[2])
    limb = lambda A, B, r0, r1, c: tube([A, tuple((Vector(A)+Vector(B))/2), B], [r0,(r0+r1)/2*1.04,r1], c, 8)
    star = [(math.cos(R_(90+22.5*i))*(1.0 if i % 4 == 0 else .62 if i % 2 == 0 else .30), math.sin(R_(90+22.5*i))*(1.0 if i % 4 == 0 else .62 if i % 2 == 0 else .30)) for i in range(16)]
    armR = [limb(P0,E0,.046,.040,WH), limb(E0,H0,.040,.030,WH), lathe([(.040,0),(.046,.03),(.040,.06)], tuple(Vector(E0).lerp(Vector(H0),.62)), GL, 8, (-60,0,-20), 0, "metal")]+grp(pauld(1), (P0[0]+.006,P0[1],P0[2]), (0,24,0))+[bx((.055,.06,.065), (H0[0],H0[1],H0[2]-.03), SK, bevel=.012),
        tube([(H0[0],H0[1],H0[2]-.62),(H0[0],H0[1],H0[2]+.74)], [.014,.016], GL, 6, "metal"), spike((H0[0],H0[1],H0[2]-.60),(H0[0],H0[1],H0[2]-.74),.024,GL,4,"metal")]
    A = joined(armR, "ArmR", P0, body); S0 = (H0[0],H0[1],H0[2]+.92)
    joined([stack(star, [(.15,-.045),(1,0),(.15,.045)], "ffffff", "glow_eye", (0,0,0), scale=.215), loop((0,0,0), .135, .135, .013, GL, 16, 5, kind="metal"), lathe([(.018,0),(.036,.05),(.018,.11)], (0,0,-.24), GL, 6, bevel=0, kind="metal")], "Star", (0,0,0), A); st = bpy.data.objects["Star"]; st.location = Vector(S0)-Vector(P0)
    E1, H1 = m3((.285,.03,.10)), (-.40,.17,.075)
    armL = [limb(m3(P0),E1,.046,.040,WH), limb(E1,H1,.040,.028,WH), bx((.05,.075,.03), (H1[0]-.02,H1[1]+.03,H1[2]-.012), SK, (0,0,35), .010)]+[mir(o) for o in grp(pauld(1), (P0[0]+.006,P0[1],P0[2]), (0,24,0))]; joined(armL, "ArmL", m3(P0), body)
    # wings, two lengths each: quills in three rows, white with a breath of gold at the root
    U = Vector((.93,-.02,.36)); T = Vector((.05,-.86,-.50)); NN = U.cross(T); NN = NN if NN.z > 0 else -NN; SH = Vector((.07,-.10,.21)); EL = SH+U*.72+T*-.12; TIP = EL+U*.74+T*.05
    def wing(outer):
        mb = MB(); lift = NN*.022; a, b = (EL,TIP) if outer else (SH,EL); BASE, MID, END = "f3dfae", "fffdf6", "dfe6f4"
        if outer:
            for i in range(9): k = i/8; q = R_(78*(1-k)**.85); feather(mb, a.lerp(b,.28+.72*k), U*math.sin(R_(8)+R_(72)*k)+T*math.cos(R_(8)+R_(72)*k), NN, .86+.40*math.sin(1.9*k+.35), .165, MID, END)
            for i in range(8): k = i/7; feather(mb, a.lerp(b,.06+.90*k)+lift, U*math.sin(R_(10)+R_(60)*k)+T*math.cos(R_(10)+R_(60)*k), NN, .48+.16*k, .135, BASE, MID)
            for i in range(8): k = i/7; feather(mb, a.lerp(b,.0+.98*k)+lift*2, U*math.sin(R_(16)+R_(56)*k)+T*math.cos(R_(16)+R_(56)*k), NN, .25, .105, GL, MID)
        else:
            for i in range(7): k = i/6; feather(mb, a.lerp(b,.10+.98*k), T+U*(.02+.12*k), NN, .56+.30*k, .165, MID, END)
            for i in range(7): k = i/6; feather(mb, a.lerp(b,.06+.98*k)+lift, T+U*(.05+.12*k), NN, .36+.12*k, .135, BASE, MID)
            for i in range(7): k = i/6; feather(mb, a.lerp(b,.02+.98*k)+lift*2, T+U*(.10+.16*k), NN, .20+.05*k, .105, GL, MID)
        return [mb.obj(), tube([tuple(a+NN*.02), tuple(a.lerp(b,.5)-T*.05+NN*.02), tuple(b+NN*.02)], [.046,.044,.034] if not outer else [.036,.030,.010], WH, 7)]
    for s, k in ((1,"R"),(-1,"L")):
        f = (lambda o: o) if s > 0 else mir; i_ = [f(o) for o in wing(False)]; o_ = [f(o) for o in wing(True)]
        q = joined(i_, "Wing"+k, SH if s > 0 else m3(SH), body); joined(o_, "Tip"+k, EL if s > 0 else m3(EL), q)
    for o in [q for q in bpy.context.scene.objects if q.type == "MESH" and q.parent is None]: bpy.data.objects.remove(o)
    O = {o.name: o for o in bpy.context.scene.objects}
    def cyc(T_, f, n=16): return [(T_*i/n, f(W2*i/n)) for i in range(n+1)]
    s = math.sin
    clip("idle", 2.6, {O["Body"]: {"loc": cyc(2.6, lambda p: (0,0,.055*s(p-.9))), "rot": cyc(2.6, lambda p: (-6+2*s(p),0,1.5*s(p)))}, O["Head"]: {"rot": cyc(2.6, lambda p: (4-2*s(p),0,5*s(p)))}, O["ArmR"]: {"rot": cyc(2.6, lambda p: (3*s(p-.5),0,0))}, O["ArmL"]: {"rot": cyc(2.6, lambda p: (3*s(p-.8),4*s(p),0))},
        O["WingR"]: {"rot": cyc(2.6, lambda p: (0,-4-17*s(p),0))}, O["WingL"]: {"rot": cyc(2.6, lambda p: (0,4+17*s(p),0))}, O["TipR"]: {"rot": cyc(2.6, lambda p: (0,-2-15*s(p-.9),0))}, O["TipL"]: {"rot": cyc(2.6, lambda p: (0,2+15*s(p-.9),0))}}, True)
    clip("strike", .9, {O["Body"]: {"rot": [(0,(-6,0,0)),(.10,(20,0,8)),(.45,(16,0,6)),(.9,(-6,0,0))], "loc": [(0,(0,0,0)),(.10,(0,.10,-.08)),(.45,(0,.10,-.08)),(.9,(0,0,0))]}, O["Head"]: {"rot": [(0,(4,0,0)),(.12,(-14,0,0)),(.45,(-12,0,0)),(.9,(4,0,0))]}, O["ArmR"]: {"rot": [(0,(0,0,0)),(.10,(-82,0,6)),(.45,(-78,0,6)),(.9,(0,0,0))]}, O["ArmL"]: {"rot": [(0,(0,0,0)),(.12,(10,26,0)),(.45,(10,24,0)),(.9,(0,0,0))]},
        O["WingR"]: {"rot": [(0,(0,-4,0)),(.10,(0,-34,0)),(.45,(0,-28,0)),(.9,(0,-4,0))]}, O["WingL"]: {"rot": [(0,(0,4,0)),(.10,(0,34,0)),(.45,(0,28,0)),(.9,(0,4,0))]}, O["TipR"]: {"rot": [(0,(0,-2,0)),(.12,(0,-20,0)),(.45,(0,-16,0)),(.9,(0,-2,0))]}, O["TipL"]: {"rot": [(0,(0,2,0)),(.12,(0,20,0)),(.45,(0,16,0)),(.9,(0,2,0))]}})
    shade_all(ao=.35, reach=.35, angle=40, ground=False); export("units", "angel")
    if "--look" in ARGS: soften(); flat_shots("angel_look", 2.2, [("idle",0,25,50,1),("idle",.65,180,8,1),("idle",1.9,205,48,1),("strike",.3,150,20,1)], 3.4)

# ================================================================ the Old Wyrm
def wyrm():
    reset(); root = empty("Root"); R1, R2, R3 = "c8301f", "8e1c18", "e0532a"; BE, BD = "e6a552", "b8742e"; HO, HK = "e9dcb8", "3a2624"
    hide = lambda c, n: mix(BE, BD, .5+.5*math.sin(c.y*22)) if n.z < -.55 else mix(R3, R1, .5+.5*math.sin(c.y*17+c.x*3)) if n.z > .55 else mix(R1, R2, .35-.5*n.z)
    def trunk(pts, sides=12):   # (y, z, half width, half height)
        return loft([(p[0], p[2], (p[3], p[3]*.92), 0, p[1]) for p in pts], hide, sides, axis="y", sq=2.2)
    def plate(at, h, long, thick=.05):   # a horn plate on the back, leaning backwards
        mb = MB(); x, y, z = at; a, b, t = Vector((0,y+long*.5,z)), Vector((0,y-long*.5,z)), Vector((0,y-long*.75,z+h)); l, r = Vector((-thick,y,z)), Vector((thick,y,z))
        for p, q, o in ((a,r,(1,1,0)),(r,b,(1,-1,0)),(b,l,(-1,-1,0)),(l,a,(-1,1,0))): mb.face([p,q,t], [HK,HK,"d08a4a"], o)
        return mb.obj()
    # trunk: deep chest, narrow hips, hind legs drawn up
    body = [trunk([(1.05,.10,.30,.32),(.75,.08,.46,.50),(.25,.02,.56,.60),(-.30,.0,.50,.50),(-.85,.02,.36,.36),(-1.25,.03,.27,.27)]), *[plate((0,y,.55-.10*abs(y-.2)-(.10 if y < -.6 else 0)), .30, .34) for y in (.80,.42,.04,-.34,-.72,-1.05)]]
    def leg():
        o = [tube([(.30,-.72,-.12),(.46,-.98,-.34),(.42,-1.42,-.30)], [.19,.16,.085], R1, 8), tube([(.42,-1.42,-.30),(.44,-1.74,-.36)], [.085,.075], R2, 8)]
        for d in (-.09,0,.09): o.append(tube([(.44+d,-1.72,-.36),(.44+d*1.5,-1.92,-.40),(.44+d*1.6,-2.04,-.50)], [.042,.036,0], HO, 5))
        o += [tube([(.40,.62,-.22),(.52,.42,-.50),(.46,.70,-.62)], [.11,.085,.055], R1, 7)]
        for d in (-.06,0,.06): o.append(tube([(.46+d,.68,-.62),(.46+d*1.4,.82,-.70)], [.030,0], HO, 5))
        return o
    B = joined(body+both(*leg()), "Body", (0,0,0), root)
    # neck in two lengths and the head
    NA, NB, HE = (0,.98,.12), (0,1.75,.42), (0,2.42,.56)
    na = joined([trunk([(.90,.11,.31,.33),(1.25,.24,.25,.27),(1.60,.38,.205,.225),(1.85,.44,.19,.21)]), *[plate((0,y,z), .22, .26, .04) for y, z in ((1.15,.42),(1.45,.54),(1.72,.61))]], "NeckA", NA, B)
    nb = joined([trunk([(1.66,.40,.195,.215),(1.95,.49,.180,.195),(2.25,.55,.170,.180),(2.50,.57,.175,.180)]), *[plate((0,y,z), .19, .22, .035) for y, z in ((1.98,.66),(2.24,.71))]], "NeckB", NB, na)
    hx, hy, hz = HE
    skull = [loft([(hy-.10,.16,(.17,.15),0,hz),(hy+.12,.235,(.20,.10),0,hz+.03),(hy+.34,.215,(.19,.07),0,hz+.02),(hy+.60,.145,(.11,.045),0,hz-.02),(hy+.86,.115,(.095,.04),0,hz-.04),(hy+.98,.07,(.06,.03),0,hz-.05)], hide, 12, axis="y", sq=2.4),
        *both(tube([(.13,hy+.02,hz+.15),(.22,hy-.24,hz+.30),(.26,hy-.56,hz+.36),(.21,hy-.86,hz+.52)], [.070,.060,.042,0], HO, 7), tube([(.18,hy+.0,hz+.0),(.30,hy-.18,hz+.02),(.35,hy-.42,hz+.10)], [.045,.034,0], HO, 6), tube([(.09,hy+.40,hz+.17),(.17,hy+.24,hz+.22),(.21,hy+.02,hz+.21)], [.022,.050,.03], R2, 6),
            stack([(-.07,-.02),(.0,-.045),(.07,.02),(.0,.04)], [(1,0),(.6,.02)], "ffffff", "glow_eye", (.196,hy+.30,hz+.10), (0,0,-72)), ball(.030, (.055,hy+.93,hz+.045), R2, detail=1)), plate((0,hy+.0,hz+.18), .16, .20, .035),
        *[spike((s*x,hy+y,hz-.05),(s*x*.98,hy+y+.01,hz-.15),.026,HO,4) for s in (1,-1) for x, y in ((.16,.42),(.135,.56),(.12,.70),(.095,.86))]]
    H = joined(skull, "Head", HE, nb)
    jaw = [loft([(hy+.02,.17,(.03,.10),0,hz-.10),(hy+.30,.175,(.03,.10),0,hz-.11),(hy+.60,.115,(.03,.07),0,hz-.12),(hy+.88,.075,(.02,.05),0,hz-.12)], lambda c, n: col("7a1512" if n.z > .5 else BE if n.z < -.4 else R2), 10, axis="y", sq=2.4), *[spike((s*x,hy+y,hz-.09),(s*x*.95,hy+y,hz+.0),.022,HO,4) for s in (1,-1) for x, y in ((.135,.46),(.105,.62),(.07,.80))]]
    joined(jaw, "Jaw", (0,hy+.05,hz-.08), H)
    mz = empty("Muzzle", (0,0,0), H); mz.location = Vector((0,.95,-.08))
    # tail, three lengths with a blade at the end
    TA, TB, TC = (0,-1.15,.03), (0,-2.05,.0), (0,-2.95,-.02)
    ta = joined([trunk([(-1.05,.03,.285,.285),(-1.6,.02,.215,.215),(-2.15,.0,.160,.160)]), *[plate((0,y,z), .21, .26, .035) for y, z in ((-1.35,.27),(-1.68,.21),(-1.98,.16))]], "TailA", TA, B)
    tb = joined([trunk([(-1.98,.0,.170,.170),(-2.5,-.01,.120,.120),(-3.05,-.02,.082,.082)], 10), *[plate((0,y,z), .15, .22, .028) for y, z in ((-2.28,.13),(-2.60,.10),(-2.88,.07))]], "TailB", TB, ta)
    joined([trunk([(-2.90,-.02,.088,.088),(-3.5,-.02,.050,.050),(-4.05,-.02,.030,.030)], 8), stack([(0,.34),(.20,-.02),(.06,-.12),(0,-.26),(-.06,-.12),(-.20,-.02)], [(.8,-.02),(1,0),(.2,.045)], [R2,R1,R3,R3], loc=(0,-4.22,-.02), rot=(-90,0,0))], "TailC", TC, tb)
    # wings: arm, three long fingers, skin that hangs between them and is pale where the light comes through
    SH, EL, WR = Vector((.36,.46,.34)), Vector((1.55,.10,.74)), Vector((2.45,.86,.92)); HIP = Vector((.30,-.98,.16)); EB = Vector((1.78,-1.62,.34)); F1, F2, F3 = Vector((4.75,.22,.66)), Vector((4.25,-1.42,.44)), Vector((3.05,-2.02,.34))
    arc_ = lambda a, b, h: (lambda v: a.lerp(b, v)+Vector((0,0,h*math.sin(math.pi*v))))
    def skin(a, b, nu=5, nv=7, cut=.17, sag=.16):
        def f(u, v): k = v*(1-cut*math.sin(math.pi*u)*v); p = a(k).lerp(b(k), u); p.z -= sag*math.sin(math.pi*u)*k; return p
        return sheet(f, nu, nv, .018, lambda u, v: mix("7c1614", "e0662c", .15+.75*math.sin(math.pi*u)*v**.7), lambda u, v: mix("6a1212", "d2752f", .15+.75*math.sin(math.pi*u)*v**.7))
    def bone(f, r0, r1, c=R1, n=6): return tube([tuple(f(i/n)+Vector((0,0,.012))) for i in range(n+1)], [r0+(r1-r0)*i/n for i in range(n+1)], c, 7)
    inner = lambda: [bone(arc_(SH,EL,.05), .125, .085), skin(arc_(SH,HIP,0), arc_(EL,EB,.10), 6, 7, .13, .12), bone(arc_(EL,EB,.10), .040, .014, R2)]
    # the first cut of the outer skin hangs between elbow and wrist, the others between the fingers, all from the wrist
    fore = lambda v: EL.lerp(WR, v)
    outer = lambda: [bone(arc_(EL,WR,.05), .090, .070), skin(arc_(EL,EB,.10), arc_(WR,F3,.16), 5, 7, .13, .12), skin(arc_(WR,F3,.16), arc_(WR,F2,.20)), skin(arc_(WR,F2,.20), arc_(WR,F1,.22)), bone(arc_(WR,F1,.22), .062, .016, R1, 8), bone(arc_(WR,F2,.20), .050, .014, R2, 8), bone(arc_(WR,F3,.16), .046, .014, R2, 8),
        tube([tuple(WR), tuple(WR+Vector((.05,.20,.06))), tuple(WR+Vector((.0,.36,-.04)))], [.050,.036,0], HO, 6)]
    m3 = lambda p: Vector((-p[0],p[1],p[2]))
    for s, k in ((1,"R"),(-1,"L")):
        f = (lambda o: o) if s > 0 else mir; i_, o_ = [f(o) for o in inner()], [f(o) for o in outer()]
        q = joined(i_, "Wing"+k, SH if s > 0 else m3(SH), B); joined(o_, "Tip"+k, EL if s > 0 else m3(EL), q)
    for o in [q for q in bpy.context.scene.objects if q.type == "MESH" and q.parent is None]: bpy.data.objects.remove(o)
    O = {o.name: o for o in bpy.context.scene.objects}; s = math.sin
    def beat(T_, up, lag, mid, neck, jaw_, bob, sway=5):
        c = lambda f, n=18: [(T_*i/n, f(W2*i/n)) for i in range(n+1)]
        return {O["Body"]: {"loc": c(lambda p: (0,0,-bob*s(p-.5))), "rot": c(lambda p: (3*s(p-.3),0,0))}, O["NeckA"]: {"rot": c(lambda p: (neck[0]-3*s(p-.3),0,sway*.5*s(p)))}, O["NeckB"]: {"rot": c(lambda p: (neck[1]-3*s(p-.6),0,sway*.5*s(p-.5)))}, O["Head"]: {"rot": c(lambda p: (neck[2]+2*s(p-.9),0,sway*.4*s(p-1)))}, O["Jaw"]: {"rot": c(lambda p: (jaw_+1.5*s(p*2),0,0))},
            O["TailA"]: {"rot": c(lambda p: (-3+5*s(p-1.0),0,sway*s(p-.6)))}, O["TailB"]: {"rot": c(lambda p: (2+7*s(p-1.7),0,1.5*sway*s(p-1.3)))}, O["TailC"]: {"rot": c(lambda p: (3+9*s(p-2.4),0,2*sway*s(p-2.1)))},
            O["WingR"]: {"rot": c(lambda p: (4*math.cos(p),-mid-up*s(p),0))}, O["WingL"]: {"rot": c(lambda p: (4*math.cos(p),mid+up*s(p),0))}, O["TipR"]: {"rot": c(lambda p: (0,-lag*s(p-1.0)+6,0))}, O["TipL"]: {"rot": c(lambda p: (0,lag*s(p-1.0)-6,0))}}
    clip("idle", 1.1, beat(1.1, 30, 24, 4, (6,2,-10), -4, .16), True); clip("fire", 1.4, beat(1.4, 16, 13, 10, (-12,-14,-6), -34, .08, 3), True)
    shade_all(ao=.4, reach=.7, angle=42, ground=False); export("units", "wyrm")
    if "--look" in ARGS: soften(); flat_shots("wyrm_look", 5.2, [("idle",.28,30,50,1),("idle",.83,205,40,1),("fire",.2,140,24,1),("fire",.9,90,6,1)], 9.4)
def soften():
    for m in bpy.data.materials:
        if m.name.startswith("glow_"): next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .85
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in ARGS if a.startswith("--only=")), ["angel", "wyrm"])
    for n in only: {"angel": angel, "wyrm": wyrm}[n]()
