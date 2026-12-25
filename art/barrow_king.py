"""The Barrow King, a mini boss of the Fifty Nights.   python art/build.py barrow_king.py [--film] [--look] [--out=folder]
One idea: a dead king who is still being carried to his grave: he sits in his burial ship on the shoulders of four mourners, a cold lantern at the prow.
The sign of his trick: the lantern ("Lantern", glow_frost), and the mist that wells out from under the ship (game/scripts/boss/barrow_king.gd).
Same rules as units.py (rig, clips, +Y is the front, the creature's right hand is +X); a blow lands at 0.4 s of "attack"."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units2 import *
import units
OUT = next((a[6:] for a in ARGS if a.startswith("--out=")), None)
if OUT: units.SHOTS = OUT
def barrow_king():
    reset(); W, WL, WD = "4b3a35", "735746", "2f2527"; BN, BD = "ece2c6", "b9ac8a"; C, CL, CD, IN = "c3d2e6", "eef5fc", "93a6c2", "171c2a"; GO, GD = "d9a93a", "96691f"; IR, IL = "4d5668", "a9b6c8"; FU, FL, FD = "a9b4c6", "f4f7fb", "7f8ba0"; BR = "f2efe8"
    plank = lambda c, n: col((W,WL,WD,W)[int((c.z-.8)*17+abs(c.x)*3) % 4])
    # the ship: a shallow hull, stem and stern curled, shields along the rail
    curl = lambda y0, sg, h, k: [(0,y0,.99),(0,y0+sg*.20,1.09),(0,y0+sg*.34,1.30),(0,y0+sg*.36,1.30+h*.55),(0,y0+sg*.27,1.30+h*.92),(0,y0+sg*.10,1.30+h),(0,y0-sg*.03,1.30+h*.86),(0,y0+sg*.02,1.30+h*.68),(0,y0+sg*.12,1.30+h*.70)]
    prow, stern = curl(.80,1,1.05,1), curl(-.80,-1,1.02,1)
    ship = [loft([(-.95,.03,(.04,.04),0,1.05),(-.72,.215,(.085,.115),0,1.045),(-.35,.335,(.085,.155),0,1.035),(.05,.360,(.085,.165),0,1.03),(.40,.325,(.085,.150),0,1.035),(.74,.205,(.085,.110),0,1.045),(.95,.03,(.04,.04),0,1.05)], plank, 10, axis="y", sq=2.6),
        *both(tube([(.02,-.95,1.10),(.225,-.72,1.135),(.350,-.35,1.125),(.375,.05,1.120),(.340,.40,1.125),(.215,.74,1.135),(.02,.95,1.10)], .034, GO, 5)),
        *[tube(p, [.075,.080,.075,.068,.060,.054,.046,.036,.020], lambda c, n: col(WL) if int(c.z*11) % 3 else col(GO), 7) for p in (prow, stern)],
        *both(tube([(.315,-1.12,.915),(.315,1.12,.915)], .040, WL, 7), *[lathe([(.052,0),(.052,.05)], (.315,y,.915), GO, 7, (-90,0,0), 0, "metal") for y in (-1.12,1.07)])]
    for i, y in enumerate((-.44,-.10,.24,.56)):
        x = (.348,.376,.366,.292)[i]; c = ("8a2f3a",CL,"31507e","c9a24a")[i]; ship += both(*grp([stack([(math.cos(R_(36*k)),math.sin(R_(36*k))) for k in range(10)], [(.140,-.01),(.148,.008),(.128,.020),(.055,.026),(.050,.050),(.012,.062)], [GD,GO,c,c,GO,GO], "vc")], (x,y,1.045), (0,0,-90+(-8,-2,6,20)[i])))
    # his chair: two carved boards and grave goods beside it
    ship += [bx((.50,.34,.24), (0,-.36,1.06), WD, bevel=.02), bx((.52,.36,.035), (0,-.36,1.30), GO, bevel=.008), bx((.46,.07,.62), (0,-.555,1.25), W, (10,0,0), .02, (.72,1)), *both(tube([(.21,-.55,1.25),(.235,-.61,1.70),(.20,-.68,2.02),(.30,-.71,2.16),(.375,-.70,2.06)], [.042,.040,.036,.028,.012], WL, 6)),
        lathe([(.085,0),(.12,.05),(.10,.13),(.060,.17),(.075,.20)], (.17,.47,1.10), GO, 9, bevel=0, kind="metal"), *[lathe([(.040,0),(.040,.014)], (x,y,z), "f0c24e", 7, (r_,0,0), 0, "metal") for x, y, z, r_ in ((.05,.52,1.115,10),(-.03,.46,1.115,-12),(.02,.40,1.13,20),(.12,.33,1.115,0),(-.10,.55,1.115,14))], bx((.20,.15,.13), (-.15,.48,1.10), WL, (0,0,14), .012), bx((.21,.045,.14), (-.15,.48,1.10), GD, (0,0,14), .006, kind="metal")]
    # the king: huge in the shoulders, furs, mail, a white beard down to his belt
    P0, E0, H0 = (.340,-.330,1.880), (.500,-.265,1.600), (.480,.030,1.500); hl = tuple(Vector(H0)-Vector(E0)); m = lambda p: (-p[0],p[1],p[2])
    mail = lambda c, n: mix(IR, IL, .45 if int(c.z*42)+int(math.atan2(c.y,c.x)*5) & 1 else 0)
    king = [loft([(1.30,.215,.170,0,-.36),(1.45,.225,.180,0,-.36),(1.62,.265,(.200,.180),0,-.355),(1.80,.310,(.195,.190),0,-.35),(1.92,.230,.160,0,-.34),(1.99,.10,.09,0,-.32)], mail, 14, sq=2.3), loft([(1.375,.240,.195,0,-.36),(1.385,.252,.207,0,-.36),(1.440,.252,.207,0,-.36),(1.45,.24,.195,0,-.36)], "5b3f2b", 12, sq=2.3), stack(hexo(.070,.062,True), [(1,0),(1,.022),(.6,.034)], [GD,GO,GO,GO], "metal", (0,-.150,1.41)),
        place(skirt(2.02,1.66,.150,.440,16,3,.045,.075,FU,FD,sy=.80,seed=4,thick=.05,bow=.75), (0,-.34,0)), place(skirt(2.05,1.82,.125,.335,14,2,.035,.085,FL,FD,sy=.82,seed=9,thick=.05,bow=.8), (0,-.33,0)),
        *both(tube([(.13,-.28,1.38),(.185,-.02,1.41),(.190,.055,1.395)], [.105,.098,.085], CD, 8), tube([(.190,.040,1.40),(.190,.065,1.24),(.190,.050,1.12)], [.078,.062,.050], BN, 7), loft([(1.17,.075,.078),(1.19,.088,.090),(1.33,.096,.098),(1.35,.080,.082)], None, 8, "metal", loc=(.190,.055,0), pal=[GO,IR,GO]), loft([(-.08,.055,.05,0,.05),(.05,.068,.045,0,.045),(.13,.045,.03,0,.03)], "5b3f2b", 7, axis="y", loc=(.195,.07,1.09))),
        tube([(.205*math.cos(R_(a)),-.33+.175*math.sin(R_(a)),1.955-.035*math.sin(R_(a))) for a in range(-60,241,30)], [.022]+[.032]*9+[.022], GO, 6, "metal"), *both(ball(.045, (.105,-.485,1.985), GO, detail=1, kind="metal")),
        sheet(lambda u, v: ((u-.5)*(.50-.10*v+.12*math.sin(math.pi*v)), -.165+.27*min(1,v*1.8)-.03*math.cos((u-.5)*6), 1.42-.05*min(1,v*1.8)-max(0,v-.55)*.55-(.05*(-1)**round(u*6) if v > .99 else 0)), 6, 5, .022, lambda u, v: GO if v > .84 else CD if int(u*6) % 2 else C, CD)]
    sk = [loft([(.055,.070,(.085,.05),0,.035),(.09,.088,(.098,.09),0,.02),(.14,.106,(.104,.125),0,.0),(.19,.112,(.102,.135),0,-.008),(.24,.095,(.080,.115),0,-.01),(.272,.05,(.045,.06),0,-.01)], BN, 12, sq=2.1), bx((.105,.085,.055), (0,.066,-.014), BD, (4,0,0), .014, (1.08,1.05)), bx((.088,.06,.014), (0,.092,.042), "1d1a22", bevel=0), *[bx((.015,.014,.030), (x,.128-abs(x)*.35,.036), BN, bevel=0) for x in (-.040,-.013,.013,.040)],
        *both(stack([(-.034,.014),(-.024,-.026),(.014,-.030),(.034,-.004),(.028,.028),(-.006,.030)], [(1,-.02),(1,.006)], ["14121a"], loc=(.044,.098,.134), rot=(0,0,-14)), lathe([(.021,0),(.021,.010),(.008,.018)], (.043,.103,.133), "fff"*2, 6, (-90,0,-10), 0, "glow_frost"), bx((.086,.040,.026), (.046,.096,.166), BD, (0,-16,-14), .007, (.9,.7))), stack([(-.014,-.018),(.014,-.018),(0,.020)], [(1,-.02),(1,.006)], ["14121a"], loc=(0,.112,.095)),
        # beard, moustache and long hair, white as rime
        *[tube([(x,.085-.6*abs(x),.0),(x*1.5,.125-.5*abs(x),-.09),(x*1.15,.125-.3*abs(x),-.12-L*.55),(x*.55,.105,-.12-L)], [.030,.044,.034,0], (BR,"d5dce6",BR)[i % 3], 5) for i, (x, L) in enumerate(((-.075,.10),(-.045,.20),(0,.30),(.045,.22),(.075,.10),(-.022,.27),(.022,.25)))], *both(tube([(.006,.134,.060),(.050,.138,.048),(.092,.112,.004),(.105,.105,-.060)], [.014,.022,.018,0], BR, 5), tube([(.095,-.02,.18),(.140,-.03,.05),(.150,-.02,-.09),(.125,.01,-.21)], [.030,.044,.036,0], "d5dce6", 5), tube([(.06,-.10,.18),(.10,-.15,.03),(.09,-.16,-.14)], [.040,.055,0], BR, 5)),
        # the crown of a barrow: a dark band, tall thin spikes, bent and bare
        loft([(.185,.118,(.112,.140),0,-.008),(.192,.134,(.128,.156),0,-.008),(.240,.138,(.132,.160),0,-.008),(.248,.124,(.118,.146),0,-.008)], None, 12, "metal", sq=2.1, pal=[GD,GO,GD])]
    for i in range(9):
        a = 90+40*i; c, q = math.cos(R_(a)), math.sin(R_(a)); h = (.27,.15,.21,.14,.22,.22,.14,.21,.15)[i]; sk.append(tube([(.128*c,.142*q-.008,.235),(.140*c,.156*q-.008,.235+h*.5),(.168*c,.186*q-.008,.235+h)], [.021,.016,0], GO, 4, "metal"))
    sk.append(stack([(0,.034),(.024,0),(0,-.034),(-.024,0)], [(1,0),(.4,.022)], ["fff"*2], "glow_frost", (0,.150,.216)))
    N = (0,-.285,2.000); head = grp(sk, N, (-2,0,0), 1.58)
    up = lambda: [tube([(-.03,0,.03),(.08,.02,-.12),(.155,.060,-.265)], [.115,.105,.085], CD, 9), loft([(-.05,.105,.105),(.0,.125,.125),(.03,.10,.10)], FL, 9, loc=(.145,.058,-.245), rot=(0,-28,0))]
    fo = lambda: [tube([(0,0,0),(-.008,.14,-.045),hl], [.050,.036,.044], BN, 7), tube([(-.004,.07,-.025),(-.006,.10,-.035),(-.014,.215,-.075),(-.016,.235,-.080)], [.066,.078,.066,.055], IR, 8, "metal"), tube([(-.013,.205,-.070),(-.015,.232,-.079)], [.072,.070], GO, 8, "metal")]
    q0 = up(); q1 = fo()+grp(fist(.088, BN, (62,0,0), dark=BD), hl); armR = grp([copy(o) for o in q0], P0); armL = grp([mir(o) for o in q0], m(P0)); foreR = grp([copy(o) for o in q1], E0); foreL = grp([mir(o) for o in q1], m(E0)); [bpy.data.objects.remove(o) for o in q0+q1]
    o = [(-.062,0),(.062,0),(.070,.55),(.052,.80),(0,.98),(-.052,.80),(-.070,.55)]
    sw = grp([stack(o, [(.86,-.018),(1,0),(.86,.018)], ["7f93a8","d5e4f2","d5e4f2","8fa5ba"], "metal", (0,0,.10)), bx((.022,.046,.58), (0,0,.16), "fff"*2, bevel=0, taper=(.6,.9), kind="glow_frost"), bx((.27,.060,.055), (0,0,.065), GO, bevel=.012, kind="metal"), tube([(0,0,-.13),(0,0,.07)], .024, "3a2b26", 6), lathe([(.026,0),(.050,.026),(.050,.044),(.024,.066)], (0,0,-.19), GO, 6, bevel=0, kind="metal")], H0, (0,0,90))
    # the lantern on the prow
    TIP = Vector(prow[-1]); LA = (0,TIP.y+.02,TIP.z-.02); lan = [tube([(0,0,0),(0,0,-.10)], .012, IR, 4, "metal"), lathe([(.012,0),(.115,-.075),(.125,-.095)], (0,0,-.09), GD, 6, bevel=0, kind="metal"), lathe([(.066,0),(.090,.10),(.066,.21)], (0,0,-.40), "fff"*2, 6, bevel=0, kind="glow_frost"), *[bx((.018,.018,.23), (.096*math.cos(R_(60*i)),.096*math.sin(R_(60*i)),-.41), IR, bevel=0, kind="metal") for i in range(6)], lathe([(.050,0),(.118,.022),(.112,.045)], (0,0,-.44), GD, 6, bevel=0, kind="metal"), spike((0,0,-.43),(0,0,-.52),.035,GD,5,"metal")]; lan = grp(lan, LA, scale=(1.75))
    # the pall: from his shoulders over the stern down to the road, in rags
    R = random.Random(6); jag = [R.uniform(-.10,.10) for _ in range(9)]; pts = [(-.52,1.96),(-.74,1.62),(-.98,1.36),(-1.17,1.12),(-1.27,.72),(-1.38,.32),(-1.62,.06)]
    def pall(u, v): x = v*6; i = min(5, int(x)); w = x-i; y, z = (pts[i][k]+(pts[i+1][k]-pts[i][k])*w for k in (0,1)); s_ = (u-.5); return (s_*(.46+.55*v), y+.10*abs(s_)*2*(1-v)+(jag[round(u*8)] if v > .99 else 0)+.018*(-1)**round(u*8), z+.012*(-1)**round(u*8)+(.10 if .3 < v < .6 else 0)*(1-(2*s_)**2)-.02)
    pl = [sheet(pall, 8, 9, .020, lambda u, v: GO if .80 < v < .92 else "f1f6fc" if int(u*8) % 2 else "c4d3e8", "2a1c40")]
    # a mourner: hooded, faceless but for two cold sparks, one hand at the pole
    def mourner(sx, y, seed):
        x = sx*.515; g = [skirt(.90,.025,.120,.250,14,4,.022,.075,"2b3246",IN,sy=.95,seed=seed,thick=.018,bow=1.2), skirt(.985,.60,.090,.215,12,2,.035,.06,"3d4761",IN,sy=.92,seed=seed+3,thick=.022,bow=.8), stack([(-.030,0),(.030,0),(.034,-.36),(-.034,-.36)], [(1,0),(1,.012)], [GD], loc=(0,.190,.66), rot=(9,0,0)),
            *grp([ball(.108, (0,.012,.095), IN, (1,.80,1.15), 1), skirt(.215,-.075,.128,.140,12,2,.018,.03,"2b3246",IN,a0=124,a1=416,sy=1.05,seed=3,thick=.028,trim="8c7436",bow=.7), loft([(.150,.130,(.120,.140),0,-.004),(.165,.146,(.150,.150),0,-.002),(.235,.108,(.090,.125),0,-.022),(.285,.040,(.03,.06),0,-.060),(.292,.012,.02,0,-.075)], None, 10, pal=["333c54","c9a24a","3d4761","333c54"]), *both(ball(.021, (.042,.098,.105), "fff"*2, detail=0, kind="glow_frost"))], (0,.035,.930), (14,0,0), 1.02),
            tube([(-sx*.10,.0,.88),(-sx*.10,.16,.80),(-sx*.165,.165,.90)], [.062,.066,.060], "333c54", 7), bx((.075,.085,.075), (-sx*.190,.165,.895), BN, (0,0,0), .014)]
        return grp(g, (x,y,0))
    BS = {"MournFR": (1,.60,2), "MournFL": (-1,.60,5), "MournRR": (1,-.68,8), "MournRL": (-1,-.68,11)}; shoe = lambda x, y: grp([loft([(-.06,.036,.034,0,.034),(.0,.050,.046,0,.046),(.07,.044,.030,0,.030),(.125,.016,.014,0,.018)], "2b3040", 7, axis="y", sq=2.6)], (x,y,0))
    feet = {k: join([q for sx, y, _ in BS.values() for q in shoe(sx*.515+o_, y+.05)], "Feet"+k) for k, o_ in (("R",.085),("L",-.085))}
    Rig.most = 18
    r = Rig(1.38, {"Ship": (join(ship,"Ship"), None, (0,0,.95)), "King": (join(king,"King"), "Ship", (0,-.36,1.36)), "Head": (join(head,"Head"), "King", (0,-.300,2.000)), "ArmR": (join(armR,"ArmR"), "King", P0), "ForeR": (join(foreR,"ForeR"), "ArmR", E0), "Sword": (join(sw,"Sword"), "ForeR", H0), "ArmL": (join(armL,"ArmL"), "King", m(P0)), "ForeL": (join(foreL,"ForeL"), "ArmL", m(E0)), "Lantern": (join(lan,"Lantern"), "Ship", LA), "Pall": (join(pl,"Pall"), "Ship", (0,-1.0,1.36)),
        **{k: (join(mourner(*v),k), None, (v[0]*.515,v[1],0)) for k, v in BS.items()}, "FeetR": (feet["R"], None, (0,0,0)), "FeetL": (feet["L"], None, (0,0,0))}, legs="")
    r.hp = {"R": Vector(H0), "L": Vector(m(H0))}; pR, pL = (1,-.4,-.7), (-1,-.4,-.7); T, Dd, s = 1.5, .52, .62; hR, hL = (.475,-.02,1.56), (-.440,-.07,1.50); c, n = math.cos, math.sin
    def wk(t):          # the slow step of a funeral: all left, all right, the ship dips to the side that carries
        p = t/T; q = lambda d, k=1: n(k*W2*p-d); lo = (.026*q(.1), 0, .014*q(1.0,2)); P = {"Ship": {"loc": lo, "rot": (1.0*q(.4,2), 2.4*q(.1), 1.5*q(.9))}, "King": {"rot": (-1.5+1.2*q(.9,2), -2.6*q(.5), -1.5*q(1.1))}, "Head": {"rot": (3-1.6*q(1.5,2), 1.5*q(.2), 9*q(.8))},
            "hands": {"R": ((hR[0]+lo[0],hR[1],hR[2]+lo[2]), pR), "L": ((hL[0]+lo[0],hL[1],hL[2]+lo[2]), pL)}, "fix": {"Sword": (-8+1.5*q(.7,2), 9+2*q(.4), 0), "Lantern": (9*q(1.4,2), 11*q(1.0), 0)}, "Pall": {"rot": (-2+2.5*q(1.8,2), 2*q(.9), 2.5*q(1.4))}}
        for k, (sx, y, sd) in BS.items(): P[k] = {"loc": (lo[0]*.9,0,.012*q(1.0+.3*(y < 0),2)), "rot": (-4+1.6*q(.7+.3*(y < 0),2), 3.0*q(.3), 3*q(1.2)), "scale": (1,1,1)}
        for k, o_ in (("R",0),("L",.5)): x = step(p+o_, s, Dd, .050, 8, -16); P["Feet"+k] = {"loc": (0,x[1],x[2]), "scale": 1.0}
        return P
    r.bake("walk", T, wk); print("NOTE barrow_king walk speed %.2f" % (Dd*1.38/T)); I = wk(0)
    def idle(t):
        p = t/3.0; q = lambda d, k=1: n(k*W2*p-d); P = wk(0); lo = (0,0,.004*q(0)); P.update({"Ship": {"loc": lo, "rot": (0,.6*q(.4),0)}, "King": {"rot": (-1+1.0*q(.3),0,0)}, "Head": {"rot": (3-1.2*q(.9),0,K(t,(0,0),(.6,0),(1.1,20),(1.7,20),(2.2,-18),(2.6,-18),(3.0,0)))}, "hands": {"R": (hR,pR), "L": (hL,pL)}, "fix": {"Sword": (-8+q(.4),9,0), "Lantern": (3*q(1.2),4*q(.5),0)}, "Pall": {"rot": (1.5*q(1.0),0,q(1.8))}})
        for k, (sx, y, sd) in BS.items(): P[k] = {"rot": (-3+.8*q(sd),0,0), "scale": (1,1,1)}
        P["FeetR"] = {"loc": (0,-.04,0), "scale": 1.0}; P["FeetL"] = {"loc": (0,.04,0), "scale": 1.0}; return P
    r.bake("idle", 3.0, idle); g = lambda t, k, *ks, end=.8: {"rot": K(t, (0,I[k].get("rot",(0,0,0))), *ks, *([(end,I[k].get("rot",(0,0,0)))] if end else []))}; h0, l0 = I["hands"]["R"][0], I["hands"]["L"][0]; f0, n0 = I["fix"]["Sword"], I["fix"]["Lantern"]
    def atk(t):          # he rises from his chair, the bearers in front go down on their knees, and the blade falls over the prow
        P = {"Ship": {"loc": K(t,(0,I["Ship"]["loc"]),(.25,(0,-.06,.05)),(.4,(0,.10,-.07),"i"),(.56,(0,.10,-.07)),(.8,I["Ship"]["loc"])), **g(t,"Ship",(.25,(7,0,0)),(.4,(-13,0,0),"i"),(.46,(-11,0,0),"o"),(.56,(-13,0,0)))}, "King": {"loc": K(t,(0,(0,0,0)),(.25,(0,.06,.09),"o"),(.4,(0,.24,.10),"i"),(.56,(0,.24,.09)),(.8,(0,0,0))), **g(t,"King",(.25,(14,0,-14)),(.4,(-30,0,12),"i"),(.56,(-33,0,12)))}, "Head": g(t,"Head",(.25,(-8,0,12)),(.4,(18,0,-10),"i"),(.56,(20,0,-10))),
            "hands": {"R": (K(t,(0,h0),(.25,(.40,-.36,2.62)),(.30,(.38,-.40,2.64)),(.4,(.36,.72,1.46),"i"),(.56,(.36,.72,1.40)),(.8,h0)), pR), "L": (K(t,(0,l0),(.25,(-.66,.10,1.95)),(.4,(-.56,.10,1.45),"i"),(.56,(-.56,.10,1.45)),(.8,l0)), pL)}, "fix": {"Sword": K(t,(0,f0),(.25,(40,0,0)),(.30,(46,0,0)),(.4,(-128,0,4),"i"),(.45,(-122,0,4),"o"),(.56,(-127,0,4)),(.8,f0)), "Lantern": K(t,(0,n0),(.25,(-20,0,0)),(.42,(38,0,0),"o"),(.56,(-22,0,0)),(.68,(12,0,0)),(.8,n0))},
            "Pall": g(t,"Pall",(.25,(6,0,0)),(.44,(-12,0,0),"o"),(.6,(-3,0,0)))}
        for k, (sx, y, sd) in BS.items(): f = y > 0; z = I[k]; P[k] = {"loc": K(t,(0,z["loc"]),(.25,(0,-.03,.02)),(.4,(0,.04,0),"i"),(.56,(0,.04,0)),(.8,z["loc"])), "rot": K(t,(0,z["rot"]),(.25,(5,0,0)),(.4,(-13 if f else -8,0,0),"i"),(.56,(-13 if f else -8,0,0)),(.8,z["rot"])), "scale": K(t,(0,(1,1,1)),(.27,(1,1,1.03)),(.4,(1.07,1.07,.80 if f else 1.04),"i"),(.56,(1.07,1.07,.80 if f else 1.04)),(.8,(1,1,1)))}
        for k in "RL": P["Feet"+k] = {"loc": K(t,(0,I["Feet"+k]["loc"]),(.15,(0,I["Feet"+k]["loc"][1]*.5,.02)),(.25,(0,.05 if k == "R" else -.08,0)),(.6,(0,.05 if k == "R" else -.08,0)),(.7,(0,I["Feet"+k]["loc"][1]*.6,.02)),(.8,I["Feet"+k]["loc"]))}
        return P
    r.bake("attack", .8, atk)
    def dth(t):          # the mourners sink into their robes one after the other, the ship comes down on its keel and leans over, the king bows for the last time
        P = {"Ship": {"loc": K(t,(0,I["Ship"]["loc"]),(.14,(0,0,.05),"o"),(.46,(.0,.05,-.80),"i"),(.55,(.03,.06,-.70),"o"),(.66,(.05,.07,-.78),"i")), **g(t,"Ship",(.14,(3,0,0)),(.40,(-7,6,2)),(.48,(2,10,3),"i"),(.68,(0,24,4),"i"),(.76,(0,20,4),"o"),(.86,(0,23,4)),end=0)}, "King": g(t,"King",(.16,(14,0,-6),"o"),(.46,(4,0,0)),(.68,(-52,0,-10),"i"),(.76,(-47,0,-10),"o"),(.86,(-52,0,-10),"i"),end=0), "Head": g(t,"Head",(.16,(16,0,8),"o"),(.46,(-8,0,0)),(.68,(-14,8,-14),"i"),(.86,(-18,10,-18)),end=0),
            "ArmR": {"rot": K(t,(0,(0,0,0)),(.18,(60,-50,0),"o"),(.46,(40,-40,0)),(.70,(30,-20,0),"i"))}, "ArmL": g(t,"King",(.18,(50,40,0),"o"),(.46,(30,30,0)),(.70,(34,14,0),"i"),end=0), "world": {"Sword": (K(t,(0,(h0[0],h0[1],h0[2])),(.18,(.60,.10,1.75),"o"),(.52,(.95,.30,.07),"i"),(.60,(.98,.32,.17),"o"),(.70,(1.0,.33,.06),"i")), K(t,(0,f0),(.18,(-20,40,0)),(.52,(-88,60,20),"i"),(.70,(-90,90,30))))},
            "fix": {"Lantern": K(t,(0,n0),(.16,(-26,0,0)),(.46,(30,10,0)),(.60,(-24,24,0)),(.75,(14,24,0)),(.9,(0,24,0)))}, "Pall": g(t,"Pall",(.16,(-6,0,0)),(.44,(-34,0,0)),(.66,(-46,0,0),"i"),(.86,(-44,0,0)),end=0)}
        for i, (k, (sx, y, sd)) in enumerate(BS.items()): d = .035*i; P[k] = {"loc": K(t,(0,I[k]["loc"]),(.10+d,(sx*.02,0,.02)),(.44+d,(sx*.16,.05 if y > 0 else -.10,0),"i")), "rot": K(t,(0,I[k]["rot"]),(.12+d,(8,0,0),"o"),(.44+d,(-10,sx*16,20*sx),"i")), "scale": K(t,(0,(1,1,1)),(.12+d,(1,1,1.04)),(.44+d,(1.30,1.30,.17),"i"),(.9,(1.38,1.38,.10)))}
        for k in "RL": P["Feet"+k] = {"loc": I["Feet"+k]["loc"], "scale": K(t,(0,1.0),(.3,1.0),(.45,.05))}
        if t < .02: P.pop("world"); P.pop("ArmR"); P.pop("ArmL"); P["hands"] = I["hands"]; P["fix"] = I["fix"]
        return P
    r.bake("death", .9, dth)
    finish("barrow_king", 3.0, [("walk",T),("attack",.8),("death",.9),("idle",3.0)], (.0,-.2,2.3), 1.3, gap=4.2)
if __name__ == "__main__": barrow_king()
