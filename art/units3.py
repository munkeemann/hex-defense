"""The third horde: champion.   python art/build.py units3.py --only=champion [--film] [--look]
His face for the panel is a larger head of its own (champion_face):   python art/build.py units3.py --face   and then   python art/ui.py --bake --only=foe_champion   (needs art/shots/ui/token.png: python art/ui.py --only=token,foe_champion before that)
Same rules as units.py and units2.py (rig, clips, +Y is the front, the creature's right hand is +X); a blow lands at 0.4 s of "attack", death lasts 0.9 s."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units2 import *
import shutil, units
OUT = next((a[6:] for a in ARGS if a.startswith("--out=")), None)          # pictures of --film and --look go there
if OUT: units.SHOTS = OUT
# ------------------------------------------------------------------ champion: an ogre who wants to be shot at. What hit him he keeps: arrows, a bolt, a stone, and the pennants of the towers as a train
def arrow(at, d, L=.20, c="ece8dd", k=1.0):
    """stuck in him: at = where it went in, d = where it came from; the feathers are far too large, or nobody sees them from above"""
    q = [D_(a) for a in Vector(d).to_track_quat("Z", "Y").to_euler()]
    return grp([lathe([(.011,-.03),(.010,L)], color="wood_light", sides=5, bevel=0), *[place(prism([(.006,L-.115),(.046,L-.090),(.046,L-.015),(.006,L+.012)], .010, color=c, bevel=0), rot=(0,0,a)) for a in (0,120,240)], lathe([(.014,L-.005),(.012,L+.020)], color=c, sides=5, bevel=0)], at, q, k)
def flutes(o, n, k=.90):
    """every second corner of a lathe comes in: the grooves of a column"""
    for v in o.data.vertices:
        if round(math.atan2(v.co.y, v.co.x)/(2*math.pi/n)) % 2: v.co.x *= k; v.co.y *= k
    return o
def champion():
    reset(); G, D, LT = "c06a48", "94473a", "dc946c"; CL, CD = "40385c", "2c2743"; HR = "2b2230"; GO, GD = "f0bd3c", "b07a22"; M, MS, MD = "f1ece1", "cfc6b8", "a59c92"
    # barrel first: chest out, back hollow
    body = [loft([(.27,.170,(.125,.120)),(.33,.215,(.165,.150))], CL, 12), loft([(.33,.215,(.170,.150)),(.40,.243,(.212,.158),0,.004),(.48,.262,(.236,.166),0,.008),(.56,.288,(.246,.180),0,.010),(.64,.318,(.246,.198),0,.008),(.71,.322,(.222,.208),0,.0),(.775,.270,(.170,.185),0,-.004),(.825,.180,(.130,.140),0,.005),(.87,.135,(.115,.115),0,.02)], None, 14, sq=2.2, pal=[G,G,G,G,G,G,G,D]),
        *both(stack([(-.120,.030),(-.050,.075),(.070,.072),(.125,.020),(.110,-.050),(.030,-.085),(-.075,-.075),(-.118,-.030)], [(1,-.02),(1,.010),(.74,.036)], [LT,G,LT,LT], loc=(.128,.215,.668), rot=(14,0,-16), bend=1.5)),
        loft([(.455,.110,.03,0,.212),(.50,.150,.05,0,.216),(.55,.135,.04,0,.222),(.575,.08,.02,0,.225)], LT, 8, sq=2.4),
        loft([(.340,.232,(.192,.166)),(.348,.250,(.212,.182)),(.358,.252,(.214,.184)),(.450,.268,(.240,.186),0,.005),(.460,.268,(.240,.186),0,.005),(.468,.250,(.222,.168),0,.006)], None, 14, sq=2.2, pal=[GD,GD,"6b4226","5a3620",GD]),
        *[place(stack(hexo(.050,.052), [(1,-.01),(1,.012),(.70,.018),(.62,.010)], [GO,GO,GO,"c4362d","c4362d"], "metal"), (.262*math.cos(R_(a)),(.236 if a < 180 else .186)*math.sin(R_(a))+.004,.405), (0,0,a-90)) for a in (38,142,4,176)],
        *grp([stack([(math.cos(R_(30*i+15)),math.sin(R_(30*i+15))) for i in range(12)], [(.128,-.03),(.136,.006),(.128,.020),(.104,.022),(.098,.014),(.074,.018),(.070,.028),(.044,.032),(.010,.050)], [GO,GO,GO,GO,GO,"d23a2c",GO,"fbf4e2",GO,GO], "metal")], (0,.236,.412), (-4,0,0)),
        # the rope his train hangs from
        tube([((.268*math.cos(R_(a)),.205*math.sin(R_(a))+.004,.800-.030*max(0,math.sin(R_(a))))) for a in range(0,361,24)], .028, lambda c, n: col("d9b56c") if int(D_(math.atan2(c.y,c.x))//12) % 2 else col("a47e42"), 6)]
    # medals of a kind: the snapped bolt of a ballista with a ribbon on it, and arrows
    bolt = [lathe([(.030,-.05),(.030,.21)], color="wood_dark", sides=7, bevel=0), lathe([(.040,.055),(.040,.090)], color="c9d2de", sides=7, bevel=0, kind="metal"), *[place(prism([(.02,.120),(.105,.150),(.105,.255),(.02,.225)], .016, color="c4362d", bevel=0), rot=(0,0,a)) for a in (30,150,270)], *[spike((.012*x,.012*y,.20),(.022*x,.022*y,.285+.03*x),.014,"wood_light",4) for x, y in ((1,0),(-1,1),(0,-1))]]
    body += grp(bolt, (-.110,-.165,.735), (42,-16,0), 1.25)
    body += arrow((.050,-.190,.700), (.10,-.66,.74), .21, k=1.45)+arrow((-.250,-.110,.640), (-.72,-.62,.30), .19, "ece8dd", 1.35)+arrow((-.205,.150,.735), (-.45,.62,.70), .16, "ece8dd", 1.35)+arrow((.16,-.165,.600), (.35,-.80,.45), .19, "ece8dd", 1.35)
    def pennant(i, a, L, f, e, st):
        a = R_(a); w = .150; lay = .020 if i % 2 else 0
        def p(u, v):
            v0 = v; v = v*(1-.17*(1-abs(2*u-1))) if v > .99 else v; q = (u-.5)*w*(1-.22*v); out = v**1.9
            r = Vector(((.262+lay+.150*v)*math.cos(a), (.200+lay+.070*v+.235*out)*math.sin(a), .795-L*v**1.08+.012*math.sin(9*v+i*1.7)*v)); return r+Vector((-math.sin(a), math.cos(a)*.8, 0)).normalized()*q+Vector((math.cos(a),math.sin(a),0))*(.022*(1-(2*u-1)**2))
        def c(u, v):
            m = .3 < u < .7; return col(e) if (st == 0 and (m and .30 < v < .62)) or (st == 1 and .38 < v < .62) or (st == 2 and m) or v > .87 else col(f)
        return sheet(p, 3, 7, .012, c, mix(f, "black", .35))
    B_, W_, R__ = "2f62c8", "f2ecdc", "c4362d"
    cape = [pennant(i, a, L, *k) for i, (a, L, k) in enumerate(((196,.50,(R__,"e8b53c",1)),(219,.62,(B_,W_,0)),(243,.68,(W_,B_,1)),(270,.72,(B_,"e8b53c",2)),(297,.68,(W_,R__,1)),(321,.62,(B_,W_,0)),(344,.50,(R__,"e8b53c",1))))]
    # head: bald, chin up, a strongman's moustache, the victor's gilt laurel
    leaf = lambda a, z: grp([stack([(-.036,0),(-.008,.024),(.040,.004),(-.008,-.018)], [(1,-.004),(1,.004),(.4,.012)], [GO,GD,GO,"ffe08a"], "metal")], (.112*math.cos(R_(a)),.114*math.sin(R_(a))-.012,z), (0,-24,a-90))
    moust = [tube([(.004,.166,.052),(.050,.176,.036),(.105,.150,.026),(.150,.118,.052),(.166,.108,.098),(.142,.112,.122)], [.020,.036,.032,.024,.015,0], HR, 7)]
    head = [loft([(-.055,.085,(.100,.07),0,.01),(-.025,.128,(.152,.085),0,.01),(.030,.138,(.156,.10),0,.006),(.080,.120,(.122,.115)),(.130,.106,(.106,.122)),(.180,.096,(.096,.114)),(.222,.070,(.068,.084)),(.243,.026,.03)], G, 12, sq=2.3), bx((.150,.070,.052), (0,.126,-.040), LT, (-10,0,0), .020, (.9,.75)), bx((.090,.03,.016), (0,.156,.010), "3b1e1e", bevel=0),
        tube([(0,.095,.130),(0,.158,.096),(0,.176,.074)], [.024,.040,.034], "d2684e", 7), *both(*moust, tube([(.046,.150,-.006),(.066,.186,.006),(.062,.194,.056)], [.018,.016,0], "bone", 6), bx((.034,.075,.085), (.121,.035,.020), HR, (0,0,-12), .014, (.8,.7)),
            bx((.092,.055,.036), (.050,.094,.124), D, (6,-14,-16), .012, (.9,.7)), tube([(.012,.142,.136),(.055,.132,.158),(.104,.086,.160)], [.012,.018,0], HR, 5), eye(.050,.106,.110,.046,.025,"glow_eye",20), stack([(0,-.03),(.045,-.028),(.075,.01),(.055,.045),(.02,.05),(0,.03)], [(1,-.012),(1,.008),(.6,.002)], [G,G,D,D], loc=(.108,-.02,.065), rot=(0,-6,-30)),
            *[q for i, a in enumerate((78,56,34,12,-10,-32,-54)) for q in leaf(a, .176-.003*i)])]
    head = grp(head, (0,.045,.850), (4,0,0), 1.12)
    P0, E0 = (.320,0,.735), (.405,-.020,.515); H0, HF = (0,.062,-.235), -31; fur = lambda: loft([(-.030,.100,.100),(-.012,.122,.122),(.018,.120,.120),(.030,.098,.098)], "e9dcc0", 8)
    up = [tube([(0,0,.03),(.045,-.010,-.10),(.085,-.020,-.22)], [.122,.122,.090], G, 10), loft([(.045,.118,.122),(.075,.126,.130),(.112,.085,.090),(.120,.05,.05)], "6b4226", 10, loc=(.0,0,.0), rot=(0,16,0))]
    fo = [tube([(0,0,0),(.004,.026,-.08),(.003,.056,-.18)], [.092,.104,.074], G, 10), loft([(-.170,.084,.084),(-.160,.094,.094),(-.150,.094,.094),(-.080,.112,.112),(-.070,.112,.112),(-.060,.100,.100)], None, 9, loc=(.004,.012,0), rot=(18,0,0), pal=[GD,GD,"6b4226",GD,GD])]
    col_ = [flutes(lathe([(.108,.17),(.118,.21),(.114,.40),(.107,.60)], color=lambda c, n: mix(M, MS, .75) if c.z < .22 else col(M), sides=20, bevel=0), 20), lathe([(.120,.595),(.130,.610),(.130,.640),(.116,.655)], color=GO, sides=12, bevel=0, kind="metal"), lathe([(.108,.650),(.118,.685),(.160,.735),(.168,.765)], color=M, sides=12, bevel=0), bx((.370,.370,.062), (0,0,.760), M, bevel=.014), bx((.300,.300,.030), (0,0,.820), MS, bevel=.008),
        *[spike((.060*math.cos(R_(a)),.060*math.sin(R_(a)),.185),(.076*math.cos(R_(a)),.076*math.sin(R_(a)),.10+.035*(k%3)),.046,MS if k % 2 else MD,4) for k, a in enumerate(range(0,360,51))], lathe([(.030,-.150),(.050,-.120),(.046,.0),(.050,.17)], color=MD, sides=8, bevel=0), *[lathe([(.056,z),(.056,z+.022)], color="6b4226", sides=8, bevel=0) for z in (-.105,.075,.11)]]
    col_ = grp(col_, (0,0,0), (-90,0,0))
    foreR = grp(fo+grp(fist(.118, G, dark=D)+col_, H0, (HF,0,0)), E0); armR = grp(up, P0)
    # left: fist on the belt, elbow out; a stone from a mangonel stayed on the shoulder
    Q0 = Vector((-P0[0],0,P0[2])); Q1 = Vector((-.500,-.075,.555)); Q2 = Vector((-.300,.100,.440)); d = (Q2-Q1)
    armL = [tube([Q0+Vector((.02,0,.03)),Q0.lerp(Q1,.45)+Vector((-.012,0,.012)),Q1], [.122,.122,.092], G, 10), tube([Q1,Q1+d*.35,Q2], [.092,.102,.070], G, 10), tube([Q1+d*.36,Q1+d*.42,Q1+d*.82,Q1+d*.90], [.104,.114,.092,.080], "6b4226", 9), tube([Q1+d*.36,Q1+d*.44], [.118,.118], GD, 9), tube([Q1+d*.82,Q1+d*.90], [.098,.096], GD, 9), *grp(fist(.112, G, dark=D, side=-1), Q2+d*.12, (0,-62,-38)),
        vary(ball(.138, (-.350,-.030,.868), "a19c96", (1.08,.98,.90), 1, .42, 4), .13, 3), *arrow((-.425,.045,.735), (-.72,.40,.55), .17, "ece8dd", 1.35)]
    th = grp([tube([(0,0,.03),(.016,.018,-.06),(.020,.022,-.13)], [.130,.126,.100], CL, 10)], (.125,0,.29))
    sh = grp([tube([(0,0,.02),(.002,-.004,-.06),(0,-.010,-.12)], [.098,.090,.080], "5a3620", 9), grp([fur()], (0,0,-.012))[0]], (.145,.022,.165))
    ft = grp([loft([(-.105,.062,.060,0,.060),(-.04,.084,.080,0,.080),(.04,.102,.070,0,.070),(.11,.104,.056,0,.056),(.165,.080,.036,0,.036)], None, 9, "vc", "y", sq=2.7, pal=["5a3620","5a3620","6b4226","6b4226"]), loft([(.098,.112,.062,0,.060),(.112,.114,.062,0,.058),(.160,.092,.046,0,.044),(.178,.060,.028,0,.030)], GD, 9, "metal", "y", sq=2.7)], (.145,0,0), (0,0,-15))
    S = 1.98; r = Rig(S, {"Body": (join(body,"Body"), None, (0,0,.36)), "Head": (join(head,"Head"), "Body", (0,.030,.835)), "Cape": (join(cape,"Cape"), "Body", (0,-.170,.790)), "ArmR": (join(armR,"ArmR"), "Body", P0), "ForeR": (join(foreR,"ForeR"), "ArmR", E0), "ArmL": (join(armL,"ArmL"), "Body", tuple(Q0)), **legset(th, sh, ft, (.125,0,.29), (.145,.022,.165), (.145,-.006,.055), "Body")}, ball=.165, heel=.095)
    tip = lambda P, y: r.m(P, "ForeR") @ (Vector(H0)+Rx(R_(HF)) @ Vector((0,y,0)))
    A0, F0 = (54.5,-19,20), (123.4,0,0)          # they lay the column on his shoulder
    # the strut: heel first, knee high, chest out, and a look round for who is shooting
    T, Dd, s = 1.7, .43, .64
    def wk(t):
        p = (t/T) % 1; c, n = math.cos, math.sin; b = -c(2*W2*(p-.07))
        return {"Body": {"loc": (.046*n(W2*(p-.02)), 0, -.014+.018*b), "rot": (7+2.0*c(2*W2*(p-.12)), -6*n(W2*p), -9*c(W2*(p-.03)))}, "Head": {"rot": (1-2.5*c(2*W2*(p-.2)), 4*n(W2*p), 9*c(W2*(p-.05))+13*n(W2*(p-.1)))}, "Cape": {"rot": (-5-4*c(2*W2*(p-.30)), 4*n(W2*(p-.12)), 7*c(W2*(p-.16)))},
            "ArmR": {"rot": (A0[0]-3*c(W2*(p-.06)), A0[1], A0[2])}, "ForeR": {"rot": (F0[0]+2.5*c(2*W2*(p-.18)), 0, 0)}, "ArmL": {"rot": (7*c(W2*(p-.07)), 2+2*c(2*W2*(p-.15)), 0)}, "feet": {k: step(p+o, s, Dd, .100, 17, -26, x, -20) for k, o, x in (("R",0,.0),("L",.5,.0))}}
    r.bake("walk", T, wk); print("NOTE champion walk speed %.2f" % (Dd*S/T)); I = wk(0)
    def atk(t):          # the column goes up like a flagpole, then falls like a wall
        g = lambda n, *ks: K(t, (0,I[n]["rot"]), *ks, (.8,I[n]["rot"]))
        return {"Body": {"loc": K(t, (0,I["Body"]["loc"]),(.25,(0,-.06,-.01)),(.4,(0,.08,-.060),"i"),(.56,(0,.08,-.062)),(.8,I["Body"]["loc"])), "rot": g("Body",(.25,(20,0,-16)),(.30,(22,0,-16)),(.4,(-34,0,10),"i"),(.46,(-31,0,10),"o"),(.56,(-33,0,10)))}, "Head": {"rot": g("Head",(.25,(-10,0,14)),(.4,(24,0,-8),"i"),(.56,(28,0,-8)))}, "Cape": {"rot": g("Cape",(.25,(6,0,8)),(.4,(-6,0,-4)),(.50,(-26,0,-4),"o"),(.64,(2,0,0)))},
            "ArmR": {"rot": g("ArmR",(.25,(140,-14,-4)),(.30,(146,-14,-4)),(.4,(40,0,10),"i"),(.46,(45,0,10),"o"),(.56,(42,0,10)))}, "ForeR": {"rot": g("ForeR",(.25,(52,0,0)),(.30,(50,0,0)),(.4,(4,0,0),"i"),(.56,(7,0,0)))}, "ArmL": {"rot": g("ArmL",(.25,(24,10,0)),(.4,(-24,16,0),"i"),(.56,(-26,16,0)))}, "settle": ([], {"ArmR": ["ForeR"]}),
            "feet": {"R": K(t, (0,step(0,s,Dd,.100,0)),(.22,(.02,.0,.05,-10)),(.31,(.03,.06,.05,-6)),(.39,(.04,.10,0,4),"i"),(.42,(.04,.10,0,0)),(.6,(.04,.10,0,0)),(.7,(.02,.12,.03,-6)),(.8,step(0,s,Dd,.100,0))), "L": K(t, (0,step(.5,s,Dd,.100)),(.25,(-.02,-.10,0,-4)),(.4,(-.03,-.10,0,-22),"i"),(.56,(-.03,-.10,0,-22)),(.8,step(.5,s,Dd,.100)))}}
    r.bake("attack", .8, atk)
    def dth(t):          # stands it out a moment longer, cannot believe it, then goes over like the column: on his face, the train of pennants comes down over him
        g = lambda n, *ks: {"rot": K(t, (0,I[n]["rot"]), *ks)}
        return {"Body": {"loc": K(t, (0,I["Body"]["loc"]),(.18,(0,-.06,-.01),"o"),(.32,(.0,.0,-.03)),(.62,(.0,.24,-.140),"i"),(.70,(.0,.26,-.10),"o"),(.79,(.0,.27,-.140),"i"),(.9,(.0,.27,-.140))), "rot": K(t, (0,I["Body"]["rot"]),(.18,(20,0,-8),"o"),(.32,(4,3,2)),(.62,(-84,4,5),"i"),(.70,(-79,3,5),"o"),(.79,(-86,2,5),"i"),(.9,(-86,2,5)))}, "Head": g("Head",(.18,(20,0,10),"o"),(.32,(-14,0,0)),(.62,(34,0,-14),"i"),(.70,(24,0,-20)),(.80,(38,0,-26)),(.9,(38,0,-26))), "Cape": g("Cape",(.18,(8,0,0)),(.40,(-10,0,0)),(.62,(-34,0,0)),(.80,(21,0,2),"i"),(.9,(19,0,2))),
            "ArmR": g("ArmR",(.18,(60,-24,0),"o"),(.36,(100,-30,10)),(.64,(166,0,0),"i"),(.70,(174,0,0),"o"),(.80,(171,0,0),"i"),(.9,(171,0,0))), "ForeR": g("ForeR",(.18,(110,0,0)),(.36,(70,0,0)),(.64,(22,0,-80),"i"),(.9,(20,0,-90))), "ArmL": g("ArmL",(.18,(20,20,0),"o"),(.40,(50,24,0)),(.64,(20,30,0),"i"),(.9,(16,32,0))), "settle": (["Body","Head"], {"ArmR": ["ForeR"], "ArmL": []}),
            "feet": {"R": K(t, (0,step(0,s,Dd,.100,0)),(.18,(.02,.10,0,8)),(.34,(.02,.06,0,0)),(.62,(.03,-.10,0,-70),"i"),(.70,(.03,-.12,.06,-80),"o"),(.80,(.03,-.13,0,-80),"i"),(.9,(.03,-.13,0,-80))), "L": K(t, (0,step(.5,s,Dd,.100)),(.34,(-.02,-.10,0,-20)),(.62,(-.04,-.16,0,-74),"i"),(.70,(-.04,-.18,.05,-82),"o"),(.80,(-.04,-.19,0,-82),"i"),(.9,(-.04,-.19,0,-82)))}}
    r.bake("death", .9, dth)
    P = wk(0); print("NOTE champion head top %.2f, tip of the column at the blow %.2f" % (max((r.m(P, "Head") @ (v.co/S)).z for v in r.o["Head"].data.vertices)*S, tip({k: v for k, v in atk(.4).items() if k not in ("feet","settle")}, .85).z*S))
    finish("champion", 2.2, [("walk",T),("attack",.8),("death",.9)], (.02,.20,1.85), 1.3, gap=3.3)
def champion_face():
    """the same man at arm's length, for his picture in the panel: the head sculpted from lumps, smoothed, every hair of the moustache its own"""
    reset(); R = random.Random(5); s = bpy.context.scene; V = lambda *a: Vector(a)
    def soft(o): o.data.set_sharp_from_angle(angle=R_(60)); return o
    ear = lambda: [ball(.27, (.90,-.10,.06), "c06a48", (.42,.85,1.25), 3, rot=(0,18,-20)), tube([(.93,.06,-.20),(1.04,-.06,.0),(1.10,-.16,.26),(1.00,-.10,.42),(.90,.05,.34)], [.05,.07,.07,.06,.04], sides=8)]
    lumps = [ball(.80, (0,-.12,.52), squash=(.93,1.04,.94), detail=4), ball(.72, (0,.10,.08), detail=4), ball(.80, (0,.10,-.36), squash=(1.12,.95,.78), detail=4), ball(.34, (0,.70,-.72), squash=(1.45,.75,.72), detail=3), lathe([(.70,-1.45),(.66,-.4)], (0,-.12,.38), sides=24, bevel=0),
        tube([(-.66,.36,.40),(-.34,.68,.30),(0,.70,.22),(.34,.68,.30),(.66,.36,.40)], [.12,.17,.13,.17,.12], sides=12), tube([(0,.62,.30),(0,.88,.08),(0,.98,-.08)], [.12,.17,.21], sides=12), *both(ball(.14, (.17,.86,-.12), detail=3), ball(.29, (.44,.44,-.06), detail=3), tube([(.14,.76,.03),(.30,.80,-.02),(.47,.66,.02)], [.03,.055,.03], sides=8), *ear()),
        tube([(-.36,.70,-.50),(0,.86,-.54),(.36,.70,-.50)], [.07,.11,.07], sides=10), *[tube([(-.42+.05*i,.52-.13*i,.60+.13*i),(-.15,.66-.15*i,.56+.14*i),(.15,.66-.15*i,.565+.14*i),(.42-.05*i,.52-.13*i,.60+.13*i)], [0,.040,.040,0], sides=8) for i in range(3)], *both(tube([(.10,.72,.36),(.13,.70,.52)], [.045,0], sides=8))]
    o = join(lumps, "Skin"); bpy.context.view_layer.objects.active = o
    m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = .020; m = o.modifiers.new("s", "SMOOTH"); m.factor = .6; m.iterations = 7
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.materials.clear(); me.materials.append(mat("vc")); bpy.data.objects.remove(o); o = bpy.data.objects.new("Skin", me); s.collection.objects.link(o)
    for a in list(me.color_attributes): me.color_attributes.remove(a)
    la = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data; near = lambda p, c, w: math.exp(-((p-Vector(c)).length/w)**2)
    for i, v in enumerate(me.vertices):
        p = v.co; n = noise.noise(p*3.1)*.5+noise.noise(p*7)*.12; v.co = p+v.normal*(noise.noise(p*4)*.014); red = min(1, near(p,(0,1.0,-.05),.30)+.7*(near(p,(.46,.62,-.04),.26)+near(p,(-.46,.62,-.04),.26))+.6*(near(p,(1,-.05,.1),.35)+near(p,(-1,-.05,.1),.35)))
        c = mix(mix("bb6846", "dd9468", max(0, min(1, .35+n+.35*(p.z-.3)))), "c23c30", .62*red); c = mix(c, "5a2c30", .50*max(0, min(1, (-p.z-.45)*1.3))*(1-near(p,(0,.9,-.7),.4))); la[i].color = (*c, 1)
    for q in me.polygons: q.use_smooth = True
    def strands(P, W, n, r, cs, wild=.0):
        """hairs along a curve P with half widths W, dark below and lit on top"""
        P = [Vector(p) for p in P]; out = []
        for k in range(n):
            a = R.uniform(0, 2*math.pi); d = math.sqrt(R.random()); off = V(math.cos(a)*.5, abs(math.sin(a))*.7, math.sin(a+1.2))*d; j0 = R.choice((0,0,0,1)); pts = [p+off*w+V(*[R.uniform(-wild, wild) for _ in range(3)]) for p, w in zip(P, W)][j0:]
            fine = pts
            for _ in range(2): fine = [fine[0]]+[x for u, w in zip(fine, fine[1:]) for x in (u.lerp(w, .25), u.lerp(w, .75))]+[fine[-1]]
            m = len(fine); out.append(soft(tube(fine, [r*(1-(abs(2*i/(m-1)-.8)/1.2)**3) if i < m-1 else 0 for i in range(m)], mix(cs[0], cs[1], R.random()**1.6*max(.25, min(1, .5+off.z))), 6)))
        return out
    hair = ("1c1524", "5b4668"); M_ = [(.03,.98,-.26),(.30,1.00,-.38),(.66,.84,-.46),(1.00,.60,-.30),(1.17,.48,.02),(1.06,.50,.26),(.90,.54,.24)]
    for sx in (1, -1):
        f = lambda P: [(sx*x,y,z) for x,y,z in P]
        strands(f(M_), [.10,.20,.19,.13,.08,.04,.01], 95, .036, hair, .010); soft(tube(f(M_), [.08,.18,.17,.10,.05,.02,0], hair[0], 12))
        strands(f([(.10,.84,.27),(.34,.86,.38),(.60,.62,.50),(.80,.36,.52)]), [.07,.10,.08,.03], 40, .028, hair, .012); strands(f([(.86,.10,.10),(.88,.18,-.20),(.80,.34,-.44)]), [.10,.12,.06], 36, .034, hair, .02)
        soft(ball(.125, (sx*.31,.685,.115), "ffd23f", (1.15,.8,.8), 3, kind="glow_eye")); ball(.040, (sx*.33,.790,.115), "2a1208", (.8,.5,1.2), 2)
        soft(tube(f([(.25,.84,-.56),(.33,1.08,-.50),(.35,1.16,-.32),(.31,1.14,-.12)]), [.105,.100,.070,0], lambda c, n: mix("a98a5c", "f3e8cc", max(0, min(1, (c.z+.58)/.22))), 14))
        for i in range(11):          # the laurel: from the nape to the brow, two leaves at a time
            a = R_(-62+14.2*i); c = V(math.cos(a)*.79, math.sin(a)*.89-.12, .72+.03*math.sin(a))
            for up in (1, -1): soft(place(stack([(-.02,-.03),(.07,-.085),(.20,-.055),(.33,.0),(.20,.055),(.07,.085),(-.02,.03)], [(1,-.012),(1,.006),(.45,.040),(.05,.030)], ["a36f1c","d79d2c","f0bd3c","ffe08a","ffe08a"], "metal"), (sx*c.x,c.y,c.z), (R.uniform(-8,8),-24*up,D_(a)+90 if sx > 0 else 90-D_(a))))
    loop((-1.02,-.02,-.36), .11, .13, .030, "gold", 20, 8, (0,0,70), "metal")
    # paint-like light: warm from the upper left, a cold line along the right, embers from below
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = 40; s.cycles.use_denoising = True; s.render.threads_mode = "FIXED"; s.render.threads = 3; s.render.resolution_x = s.render.resolution_y = 640; s.render.film_transparent = True; s.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.35,.45,.80,1); b.inputs[1].default_value = .42
    for k in ("vc", "metal"):          # hollows darker and redder, edges lighter, as a painter would
        m = bpy.data.materials.get(k); nt = m.node_tree; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); a = next(n for n in nt.nodes if n.type == "VERTEX_COLOR"); g = nt.nodes.new("ShaderNodeNewGeometry"); rp = nt.nodes.new("ShaderNodeValToRGB"); e = rp.color_ramp.elements; e[0].position = .43; e[0].color = (.30,.17,.24,1); e[1].position = .58; e[1].color = (1.5,1.42,1.3,1); q = e.new(.50); q.color = (1,1,1,1); mx = nt.nodes.new("ShaderNodeVectorMath"); mx.operation = "MULTIPLY"
        nt.links.new(g.outputs["Pointiness"], rp.inputs[0]); nt.links.new(a.outputs["Color"], mx.inputs[0]); nt.links.new(rp.outputs["Color"], mx.inputs[1]); nt.links.new(mx.outputs[0], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .30 if k == "metal" else .46
    next(n for n in bpy.data.materials["glow_eye"].node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = 1.1
    head = empty("Turn")
    for o in list(s.objects):
        if o.type == "MESH": o.parent = head
    head.rotation_euler = (R_(-4), 0, R_(24)); t = Vector((0,.2,-.32)); eye_ = t+Vector((0,10,1.6))
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 4.05; k = bpy.data.objects.new("c", c); k.location = eye_; k.rotation_euler = (t-eye_).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(k); s.camera = k
    for at, e, size_, cl in (((3.6,4.6,4.6),620,2.2,(1,.90,.74)), ((-4.2,-2.2,2.0),2100,1.2,(.30,.62,1)), ((4.2,-2.6,1.0),420,1.2,(1,.55,.25)), ((.6,3.4,-4.0),70,2.5,(1,.45,.25))):
        l = bpy.data.lights.new("l", "AREA"); l.energy = e; l.size = size_; l.color = cl; o = bpy.data.objects.new("l", l); o.location = at; o.rotation_euler = (t-Vector(at)).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(o)
    to = os.path.join(ROOT, "art", "shots", "ui", "%s_champion.png"); s.render.filepath = to % "head"; bpy.ops.render.render(write_still=True); shutil.copy(to % "head", to % "crest")
    print("OK face")
UNITS3 = {"champion": champion}
if __name__ == "__main__":
    import traceback
    if "--face" in ARGS: UNITS3 = {"champion": champion_face}
    for n in next((a[7:].split(",") for a in ARGS if a.startswith("--only=")), list(UNITS3)):
        try: UNITS3[n]()
        except Exception: print("NOTE FAILED", n, traceback.format_exc().replace("\n", " | ")[-900:], flush=True)
