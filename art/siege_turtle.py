"""Mini boss: the Siege Turtle, a walking fort.   python art/build.py siege_turtle.py [--look] [--film] [--out=folder]
Rules of units.py (rig, +Y is the front); a blow lands at 0.4 s of "attack", death lasts 1.2 s. "shake" = he draws in head and legs, drops on his belly, the archers duck and two iron doors slam shut over them: it stays shut at its last picture until the game plays "open" (scripts/boss/siege_turtle.gd).
Known from above by the long oval of great scutes with a palisade on top. Open: two red doors laid out to both sides like wings, three archers between them. Shut: one ridge of spiked iron, no head, no legs."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units2 import *
import units
OUT = next((a[6:] for a in ARGS if a.startswith("--out=")), None)
if OUT: units.SHOTS = OUT
SK, SKD, SKL = "7f9448", "566a30", "c2c882"; SH, SHD, SHL, RIM = "9a6530", "5c3a20", "e0a850", "43301f"; WO, WD, WL = "8a5f38", "5f3f26", "b98a58"; IR, IRL, IRD = "555c70", "a3abbd", "343947"; RE, RED, REL = "c4362d", "7e2320", "ea6b4a"; BO = "e6dcc0"
RX, RY, Z0, RZ = .82, 1.08, .56, .66
def dome_(a, e, k=1.0):
    """a point of the shell: a = round it (90 = front), e = 0 at the rim .. 90 on top"""
    c, s = math.cos(R_(e)), math.sin(R_(e)); return Vector((RX*k*c*math.cos(R_(a)), RY*k*c*math.sin(R_(a)), Z0+RZ*k*s**.92))
def archer_(x, y, yaw, look):
    """an orc to the waist, bow drawn"""
    G = "orc"; o = [loft([(.0,.105,.085),(.10,.135,(.110,.100)),(.21,.170,(.120,.115)),(.28,.120,.09)], BLK, 9, "metal", sq=2.3), loft([(.02,.128,.105),(.03,.140,.115),(.07,.142,.117),(.08,.130,.108)], None, 9, "metal", pal=[BLE,RE,BLE]), *grp(orc_head(), (0,.030,.300), (4,0,look), 1.14), *both(*grp([dome(.088,.085,BLK,8,BLE,th=.02)], (.185,0,.235), (0,24,0)))]
    o += [tube([(-.18,.0,.22),(-.19,.16,.235),(-.10,.33,.25)], [.050,.046,.036], G, 6), tube([(.18,.0,.22),(.29,.02,.235),(.10,.09,.255)], [.050,.048,.036], G, 6)]
    b = [tube([(-.10+.02*0,.33-.13*abs(k)**1.6*1.0,.25+.34*k) for k in (-1,-.7,-.3,0,.3,.7,1)], [.012,.020,.026,.026,.026,.020,.012], WL, 6), tube([(-.10,.20,-.09),(.03,.09,.25),(-.10,.20,.59)], .007, "f2ecdc", 4), tube([(.05,.08,.25),(-.10,.42,.25)], .012, WL, 5), spike((-.10,.42,.25),(-.13,.50,.25),.026,"d6dce8",4,"metal")]
    return grp(o+b, (x,y,0), (0,0,yaw))
def siege_turtle():
    reset()
    # ---- shell: a low dome, a turned-up rim, and thirteen great plates, each lighter toward its middle and with a boss of horn
    bm = bmesh.new(); lay = bm.faces.layers.int.new("c"); N = 28; rings = [[bm.verts.new(dome_(360*i/N, e)) for i in range(N)] for e in (0,14,28,42,56,70)]
    for a, b in zip(rings, rings[1:]):
        for i in range(N): j = (i+1) % N; bm.faces.new((a[i],a[j],b[j],b[i]))
    bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); shell = [mk(bm, SHD)]
    def scute(a0, a1, e0, e1, tall=.06):
        am, em = (a0+a1)/2, (e0+e1)/2; o = [(a0,e0+.0),(am,e0-2.5),(a1,e0),(a1+.0,(e0+e1)/2),(a1-(a1-a0)*.10,e1),(am,e1+2),(a0+(a1-a0)*.10,e1),(a0,(e0+e1)/2)]; bm = bmesh.new(); lay = bm.faces.layers.int.new("c"); rs = []
        for t, k in ((1.0,.985),(.96,1.0+tall*.75),(.62,1.0+tall*1.15),(.30,1.0+tall*1.5)): rs.append([bm.verts.new(dome_(am+(a-am)*t, em+(e-em)*t, k)) for a, e in o])
        for q, (a, b) in enumerate(zip(rs, rs[1:])):
            for i in range(8): j = (i+1) % 8; bm.faces.new((a[i],a[j],b[j],b[i]))[lay] = q
        bm.faces.new(rs[-1])[lay] = 3; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return mk(bm, None, "vc", 0, [RIM, SH, mix(SH,SHL,.55), SHL])
    shell += [scute(90+36*i-16.8, 90+36*i+16.8, 10, 42) for i in range(10)]+[scute(108+60*i-28, 108+60*i+28, 46, 66, .04) for i in range(6)]
    # rim: small plates like the teeth of a wheel, iron shod in front
    for i in range(20):
        a = 18*i+9; p = dome_(a, 2, 1.0); shell.append(place(stack([(-.13,-.02),(.13,-.02),(.105,.09),(-.105,.09)], [(1,-.02),(1,.09),(.7,.13)], [RIM,RIM,mix(SH,RIM,.35) if i % 2 else SH,SHL if i % 2 else SH], loc=(0,0,0), rot=(-28,0,0)), (p.x*.97,p.y*.97,p.z-.05), (0,0,D_(math.atan2(p.y*RX/RY, p.x*RY/RX))-90)))
    shell += [loft([(.34,.52,.80),(.42,.68,.96),(.52,.78,1.04),(.57,.79,1.05)], None, 16, pal=[SKL,SKD,RIM])]
    # moss that grew there in a hundred years
    shell += [place(ball(.13, (0,0,0), c, (1.3,1,.34), 1, .25, i), tuple(dome_(a, e, 1.05)), (0,0,a)) for i, (a, e, c) in enumerate(((228,36,"6d8a3f"),(243,30,"7fa045"),(322,33,"6d8a3f"),(20,40,"7fa045")))]
    # ---- the fort: stakes round a deck, bound with iron, a gap for the bows
    FX, FY, FZ = .43, .56, 1.13; fort = [loft([(FZ-.10,FX-.02,FY-.02),(FZ+.02,FX+.02,FY+.02),(FZ+.04,FX+.02,FY+.02)], WD, 14, sq=3.2)]
    for i in range(22):
        a = 360*(i+.5)/22; c, s = math.cos(R_(a)), math.sin(R_(a)); x, y = FX*sp(c, 2/3.4), FY*sp(s, 2/3.4); h = .27 if i % 2 else .23; side = abs(c) > .75
        if side: h = .20
        fort.append(loft([(0,.056,.056),(h-.06,.054,.054),(h,.010,.010)] if not side else [(0,.056,.056),(h,.054,.054)], (WO, WL, "7a5230")[i % 3], 6, loc=(x,y,FZ-.02), rot=(0,0,a)))
    fort += [tube([((FX+.060)*sp(math.cos(R_(t)), 2/3.4), (FY+.060)*sp(math.sin(R_(t)), 2/3.4), FZ+z) for t in range(0,361,15)], .024, IRL if z > .1 else IR, 5, "metal") for z in (.06,.145)]
    # girths that hold it on: two chains of iron over the shell
    for a in (52,128,232,308): fort += [tube([tuple(dome_(a, e, 1.09)) for e in (62,45,28,12,2)], .034, IR, 6, "metal"), *[place(ball(.058, (0,0,0), IRL, (1,1,.8), 1, kind="metal"), tuple(dome_(a, e, 1.10))) for e in (45,20)]]
    body = shell+fort
    # his banner behind the fort, torn, red
    body += [tube([(0,-.60,1.05),(0,-.68,1.98)], [.030,.022], WD, 6), tube([(-.20,-.665,1.90),(.20,-.665,1.90)], .020, WD, 5), sheet(lambda u, v: ((u-.5)*.36*(1-.08*v), -.70-.12*v-.03*math.sin(4*v), 1.89-.52*v-(.08 if v > .99 and round(u*4) % 2 else 0)), 4, 5, .014, lambda u, v: REL if v < .12 else BO if abs(u-.5) < .16 and .30 < v < .70 else RE, RED), spike((0,-.68,1.96),(0,-.695,2.14),.045,IRL,4,"metal")]
    # ---- doors, modelled shut: from the hinge at the side up to the ridge. Planks under iron bands, painted, spikes on them
    def door():
        W, L, z = .485, FY+.08, .125; pts = lambda x: z*(x/W); d = []
        for i in range(5): x0, x1 = W*i/5+.006, W*(i+1)/5-.006; q = L-(.03 if i % 2 else 0)-(.10 if i == 0 else 0); d.append(place(bx((x1-x0, 2*q, .045), (0,0,0), (RE, RED, RE, "a92c26", RE)[i], bevel=.008), ((x0+x1)/2,0,pts((x0+x1)/2)), (0,-D_(math.atan2(z,W)),0)))
        for y in (-.40,0,.40): d += [place(bx((W+.01,.085,.028), (0,0,0), IR, bevel=.008, kind="metal"), (W/2,y,z/2+.040), (0,-D_(math.atan2(z,W)),0)), *[place(lathe([(.045,0),(.036,.02),(0,.15)], (0,0,0), IRL, 6, bevel=0, kind="metal"), (x,y,pts(x)+.06), (0,-14,0)) for x in (.14,.34)]]
        d += [place(bx((.055,2*L+.02,.075), (0,0,0), IRL, bevel=.012, kind="metal"), (W-.02,0,z-.02)), tube([(0,-L+.08,0),(0,L-.08,0)], .040, IR, 7, "metal")]; return d
    dl = door(); HX, HZ = FX+.045, FZ+.225; doorL = grp(dl, (-HX,0,HZ)); doorR = grp([place(o, rot=(0,0,180)) for o in door()], (HX,0,HZ))
    crew = grp(archer_(-.13,.20,14,0)+archer_(.17,-.02,-52,14)+archer_(-.15,-.27,112,-6), (0,0,FZ+.02))
    # ---- head: beak like a ram, brow of iron with the horn that broke many gates
    neck = [tube([(0,-.34,-.02),(0,-.10,.03),(0,.16,.13),(0,.30,.17)], [.225,.220,.190,.180], lambda c, n: col(SKL) if n.z < -.55 else col(SK), 10), *[tube([(.215*math.cos(R_(t)), y, .02+.35*(y+.1)*.6+.215*math.sin(R_(t))) for t in range(-10,191,25)], .026, SKD, 5) for y in (-.12,.02,.15)]]
    face_ = [loft([(-.16,.150,(.13,.13)),(-.06,.215,(.190,.165)),(.08,.235,(.200,.170)),(.22,.200,(.165,.140),0,-.015),(.34,.135,(.110,.110),0,-.040),(.42,.055,(.045,.075),0,-.070)], None, 12, axis="y", sq=2.3, pal=[SK,SK,SK,SK,BO]), loft([(.02,.200,(.05,.08),0,-.125),(.16,.180,(.045,.08),0,-.130),(.30,.110,(.035,.055),0,-.130),(.35,.05,(.02,.03),0,-.120)], SKL, 10, axis="y"), tube([(.385,.02,-.095)][:0] or [(-.225,.06,-.080),(-.170,.235,-.085),(0,.385,-.105),(.170,.235,-.085),(.225,.06,-.080)], .014, "3a2a1a", 5),
        spike((0,.375,-.03),(0,.470,-.150),.060,BO,6), *both(eye(.208,.150,.040,.125,.085,"glow_eye",62), bx((.10,.19,.05), (.180,.130,.085), SKD, (8,-16,14), .014, (.9,.8)), *[ball(.030, (.205,-.02+.09*i,.05-.02*i), SKD, (1,1,1), 1) for i in range(2)])]
    face_ += [loft([(-.10,.190,(.215,.02)),(-.08,.205,(.230,.02)),(.10,.215,(.232,.02)),(.20,.150,(.190,.03)),(.215,.130,(.175,.03))], None, 12, "metal", axis="y", sq=2.4, pal=[IRL,IR,IR,IRL]), tube([(0,.08,.200),(0,.17,.300),(0,.30,.385),(0,.44,.410)], [.095,.080,.050,0], lambda c, n: mix("a98a5c", "f4e9cc", max(0,min(1,(c.y-.10)/.2))), 9), loft([(-.02,.100,.100),(0,.112,.112),(.03,.104,.104)], IRL, 10, "metal", loc=(0,.095,.215), rot=(-38,0,0)), *rivets([(x,-.02,.225-.10*abs(x)/.15) for x in (-.13,.13)], .022, IRL, (0,0,1))]
    head = neck+grp(face_, (0,.44,.20), (-6,0,0), 1.12); NP = (0,.86,.60); head = grp(head, NP)
    # ---- legs like tree trunks, three claws, an iron greave in front
    def leg_(front):
        o = [tube([(0,0,.06),(.05,.01,-.08),(.08,.02,-.26),(.08,.02,-.40)], [.190,.185,.160,.150], SK, 10), loft([(-.545,.165,.175,.08,.03),(-.50,.200,.205,.08,.03),(-.42,.170,.175,.08,.02),(-.38,.150,.150,.08,.02)], SKD, 10), *[spike((.08+.10*k,.18-.03*abs(k),-.475),(.08+.135*k,.30-.05*abs(k),-.535),.058,BO,5) for k in (-1,0,1)], *[tube([(.08+.165*math.cos(R_(t)), .02+.165*math.sin(R_(t)), z) for t in range(200,521,32)], .020, SKD, 4) for z in (-.20,-.30)]]
        if front: o += [stack([(-.10,-.13),(.10,-.13),(.13,.06),(0,.15),(-.13,.06)], [(1,-.03),(1,.02),(.72,.05)], [IRL,IRL,IR,IR], "metal", (.095,.165,-.24), (6,0,0), bend=2.0)]
        return o
    LP = {"LegFR": (.56,.62,.545), "LegFL": (-.56,.62,.545), "LegBR": (.56,-.60,.545), "LegBL": (-.56,-.60,.545)}; legs = {}
    for n, p in LP.items(): o = leg_("F" in n); legs[n] = grp(o if n[-1] == "R" else [place(q, scale=(-1,1,1)) for q in o], p, (0,0,(-18 if "F" in n else 26)*(1 if n[-1] == "R" else -1)))
    tail = grp([tube([(0,.12,0),(0,-.12,-.03),(0,-.34,-.13),(0,-.48,-.16)], [.13,.10,.065,.05], SK, 8), lathe([(.03,-.10),(.10,-.05),(.115,.02),(.07,.09),(0,.11)], (0,-.50,-.165), IR, 8, (90,0,0), 0, "metal"), *[spike((.08*math.cos(a),-.50,-.165+.08*math.sin(a)),(.19*math.cos(a),-.52,-.165+.19*math.sin(a)),.034,IRL,4,"metal") for a in (0,1.26,2.51,3.77,5.03)]], (0,-1.0,.52))
    Rig.most = 12; J = lambda o, n: join(o, n); P0 = (0,0,.56)
    r = Rig(1.0, {"Body": (J(body,"Body"), None, P0), "Head": (J(head,"Head"), "Body", NP), "Crew": (J(crew,"Crew"), "Body", (0,0,FZ)), "DoorL": (J(doorL,"DoorL"), "Body", (-HX,0,HZ)), "DoorR": (J(doorR,"DoorR"), "Body", (HX,0,HZ)), "Tail": (J(tail,"Tail"), "Body", (0,-.98,.52)), **{n: (J(o, n), "Body", LP[n]) for n, o in legs.items()}}, legs="")
    OP, T, ST = 158, 2.0, .21          # how far the doors lie open; a stride; how far a foot goes before and behind its hip
    D = lambda k: {"DoorL": {"rot": (0,-OP*k,0)}, "DoorR": {"rot": (0,OP*k,0)}}
    def feet(P, p, go=1.0):          # one leg after the other, three always on the ground; what stands moves back as fast as he goes on
        B = Vector(P["Body"].get("loc", (0,0,0)))
        for n, o in (("LegFR",.0),("LegBL",.25),("LegFL",.5),("LegBR",.75)):
            q = (p+o) % 1; s_ = .74; y = ST*(1-2*q/s_) if q < s_ else -ST+2*ST*sm((q-s_)/(1-s_)); z = 0 if q < s_ else .11*math.sin(math.pi*(q-s_)/(1-s_)); P[n] = {"rot": (D_(math.atan2(y*go, .50)), 0, 0), "loc": (0,0,z*go-B.z+.012*(1-math.cos(y*2)))}
        return P
    def wk(t, go=1.0):
        p = t/T; q = lambda d, k=1: math.sin(k*W2*p-d)
        return feet({"Body": {"loc": (.022*q(.6)*go,0,.016*q(.4,2)*go+.006*q(.4)), "rot": (1.2*q(.9,2)*go, 2.6*q(.5)*go, 1.6*q(1.1)*go)}, "Head": {"loc": (0,.03*q(.2,2)*go,0), "rot": (3*q(.7,2)*go+2*q(.3), 0, (6+4*(1-go))*q(.2))}, "Crew": {"loc": (0,0,.012*q(1.2,2)), "rot": (0,-2.0*q(.7)*go,3*q(.2))}, "Tail": {"rot": (4*q(1.4,2), 0, 13*q(1.0))}, **D(1+.018*q(.8,2)*go)}, p, go)
    r.bake("walk", T, wk); print("NOTE siege_turtle walk speed %.2f" % (2*ST/(.74*T))); r.bake("idle", T, lambda t: wk(t, 0.0)); I = wk(0); L_ = list(LP)
    def shut(k, bump=0.0):
        """k = how far he is drawn in"""
        P = {"Body": {"loc": (0,0,I["Body"]["loc"][2]*(1-k)-.325*k+bump), "rot": tuple(x*(1-k) for x in I["Body"]["rot"])}, "Head": {"loc": (0,-.62*k,-.05*k), "rot": (6*k,0,0), "scale": 1-.30*k}, "Crew": {"loc": (0,0,-.30*k), "scale": (1-.10*k,1-.10*k,1-.52*k)}, "Tail": {"loc": (0,.42*k,.02*k), "rot": (0,0,40*k), "scale": 1-.35*k}, **D(1-k)}
        for n in L_: x, y, _ = LP[n]; a = I[n]; P[n] = {"loc": (-.24*k*(1 if x > 0 else -1), -.20*k*(1 if y > 0 else -1), a["loc"][2]*(1-k)+.24*k), "rot": tuple(v*(1-k) for v in a["rot"]), "scale": 1-.38*k}
        return P
    def close(t):          # legs first, then the doors slam: a jolt goes through him
        P = shut(K(t,(0,0.0),(.30,1.0,"i"),(.55,1.0)), K(t,(0,0.0),(.30,0.0),(.36,.030,"o"),(.42,0.0,"i"),(.55,0.0))); d = K(t,(0,0.0),(.10,0.0),(.38,1.0,"i"),(.42,.94,"o"),(.47,1.0,"i"),(.55,1.0)); P.update(D(1-d)); return P
    r.bake("shake", .55, close); r.bake("open", .55, lambda t: shut(K(t,(0,1.0),(.55,0.0,"b"))))
    def atk(t):          # draws the neck in and rams
        P = feet({"Body": {"loc": K(t,(0,I["Body"]["loc"]),(.27,(0,-.12,.02)),(.4,(0,.16,-.03),"i"),(.55,(0,.15,-.03)),(.8,I["Body"]["loc"])), "rot": K(t,(0,I["Body"]["rot"]),(.27,(5,0,0)),(.4,(-5,0,0),"i"),(.55,(-4,0,0)),(.8,I["Body"]["rot"]))}, "Head": {"loc": K(t,(0,(0,0,0)),(.27,(0,-.24,.03)),(.4,(0,.20,-.04),"i"),(.55,(0,.18,-.04)),(.8,(0,0,0))), "rot": K(t,(0,I["Head"]["rot"]),(.27,(-20,0,0)),(.4,(13,0,0),"i"),(.55,(11,0,0)),(.8,I["Head"]["rot"]))}, "Crew": {"rot": K(t,(0,(0,0,0)),(.27,(-6,0,0)),(.42,(12,0,0),"o"),(.8,(0,0,0)))}, "Tail": {"rot": K(t,(0,(0,0,0)),(.27,(-18,0,0)),(.4,(22,0,0),"i"),(.8,(0,0,0)))}, **D(1)}, 0)
        y = P["Body"]["loc"][1]
        for n in L_: P[n]["rot"] = (P[n]["rot"][0]-D_(math.atan2(y,.5)), 0, 0)
        return P
    r.bake("attack", .8, atk)
    def dth(t):          # the legs give way one after the other, the fort breaks loose, he lies still like a hill
        P = shut(0); z = K(t,(0,I["Body"]["loc"][2]),(.18,.04,"o"),(.55,-.325,"i"),(.62,-.295,"o"),(.70,-.325,"i"),(1.2,-.325))
        P["Body"] = {"loc": (0,0,z), "rot": K(t,(0,I["Body"]["rot"]),(.18,(3,0,0)),(.45,(-5,7,0),"i"),(.70,(0,0,0)),(1.2,(0,0,0)))}; P["Head"] = {"rot": K(t,(0,I["Head"]["rot"]),(.20,(30,0,0),"o"),(.62,(-11,0,14),"i"),(1.2,(-12,0,18))), "loc": K(t,(0,(0,0,0)),(.62,(0,.02,.10)),(1.2,(0,.02,.09)))}
        for i, n in enumerate(L_): sx = 1 if LP[n][0] > 0 else -1; P[n] = {"loc": K(t,(0,I[n]["loc"]),(.20+.05*i,(0,0,0)),(.55,(.10*sx,0,.235),"i"),(1.2,(.10*sx,0,.235))), "rot": K(t,(0,I[n]["rot"]),(.20+.05*i,I[n]["rot"]),(.55,(0,-58*sx,0),"i"),(1.2,(0,-62*sx,0)))}
        P["Crew"] = {"loc": K(t,(0,(0,0,0)),(.30,(0,0,.05)),(.7,(0,0,-.42),"i")), "scale": K(t,(0,1.0),(.45,1.0),(.75,.45),(1.2,.45))}; P["DoorL"] = {"rot": (0,-K(t,(0,float(OP)),(.55,OP-20.0),(.70,OP+18.0,"i"),(1.2,OP+18.0)),0)}; P["DoorR"] = {"rot": (0,K(t,(0,float(OP)),(.55,OP-30.0),(.75,28.0,"i"),(1.2,24.0)),0)}; P["Tail"] = {"rot": K(t,(0,I["Tail"]["rot"]),(.6,(24,0,20),"i"),(1.2,(22,0,24)))}; return P
    r.bake("death", 1.2, dth)
    finish("siege_turtle", 2.3, [("walk",T),("attack",.8),("shake",.55),("open",.55),("idle",T),("death",1.2)], (.0,1.1,.95), 1.3, gap=3.6)
if __name__ == "__main__": siege_turtle()
