"""Mini boss: the Ogre Twins, two models: twin_ogres (red, the club in his right hand) and twin_ogres_b (blue, his mirror image, a boulder instead).   python art/build.py twin_ogres.py [--only=twin_ogres] [--look] [--film] [--out=folder]
Rules of units.py (rig, +Y is the front); a blow lands at 0.4 s of "attack", death lasts 1.0 s; "shake" = the roar of the one who is left (scripts/boss/twin_ogres.gd).
Known from above by the one great horn each wears: they split one helmet between them, he has the left half and his brother the right. On the free wrist the end of the chain that once held them together.
RageBody and RageHead are his war paint and his eyes on fire: the game shows them only when his brother has fallen."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units2 import *
import units
OUT = next((a[6:] for a in ARGS if a.startswith("--out=")), None)
if OUT: units.SHOTS = OUT
def flip(P):
    """the same pose seen in a mirror"""
    sw = lambda n: n[:-1]+{"R":"L","L":"R"}[n[-1]] if n[-1] in "RL" and n[:-1] in ("Arm","Fore","Thigh","Shin","Foot") else n; Q = {}
    for n, q in P.items():
        if n == "feet": Q[n] = {{"R":"L","L":"R"}[k]: (-v[0], *v[1:4], *[-w for w in v[4:]]) for k, v in q.items()}
        elif n == "settle": Q[n] = ([sw(x) for x in q[0]], {sw(k): [sw(x) for x in v] for k, v in q[1].items()})
        else: Q[sw(n)] = {k: (-v[0],v[1],v[2]) if k == "loc" else (v[0],-v[1],-v[2]) if k == "rot" else v for k, v in q.items()}
    return Q
def twin(name, second):
    reset(); G, D, LT = "a8719f", "7a4a78", "caa0bd"; CL, CLD, CLL = ("26789a","174c66","4fb0cf") if second else ("c23a2c","7d2320","e8694a"); PA = "bfeef7" if second else "ffd9c4"; LE, LED = "6b4226", "4a2c1a"; FU, FUD = "e2d3b2", "b39f78"; IR, IRL = "5d6478", "9aa1b0"
    rn = random.Random(3+second)
    # all belly and shoulders, the head pushed forward between them
    body = [loft([(.27,.185,(.150,.130)),(.33,.240,(.215,.165))], CLD, 12), loft([(.32,.240,(.215,.165)),(.39,.285,(.275,.180),0,.010),(.47,.305,(.310,.190),0,.016),(.56,.308,(.295,.200),0,.016),(.65,.330,(.255,.220),0,.008),(.74,.360,(.220,.240),0,.0),(.82,.335,(.170,.235),0,-.015),(.88,.235,(.12,.180),0,-.02),(.925,.12,(.08,.10),0,-.015)], None, 14, sq=2.2, pal=[G,G,G,G,G,D,D,D]),
        loft([(.36,.13,.03,0,.262),(.43,.190,.055,0,.285),(.51,.200,.055,0,.298),(.59,.165,.045,0,.285),(.64,.09,.02,0,.262)], LT, 10, sq=2.3), lathe([(.020,0),(.012,-.008)], (0,.352,.475), D, 6, (-90,0,0), 0),
        *both(stack([(-.120,.030),(-.050,.078),(.070,.074),(.125,.020),(.110,-.050),(.030,-.085),(-.075,-.075),(-.118,-.030)], [(1,-.02),(1,.010),(.74,.034)], [LT,G,LT,LT], loc=(.135,.232,.725), rot=(16,0,-16), bend=1.4)),
        loft([(.325,.246,(.222,.172)),(.333,.264,(.242,.190)),(.405,.296,(.285,.198),0,.010),(.413,.280,(.270,.185),0,.010)], None, 14, sq=2.2, pal=[IRL,LE,LED]), stack(hexo(.095,.080,True), [(1,-.01),(1,.018),(.80,.030),(.74,.018),(.30,.030)], [IRL,IRL,IRL,CL,CL,IRL], "metal", (0,.262,.365), (12,0,0)),
        place(skirt(.360,.170,.268,.375,18,2,.05,.08,CL,CLD,sy=.92,seed=6+second,thick=.018,trim=CLL), (0,0,0)),
        # a pelt round the neck, a broad sash across the back
        *[spike((.250*math.cos(R_(a)),.205*math.sin(R_(a))-.02,.895),(.395*math.cos(R_(a)),.320*math.sin(R_(a))-.02,.800+.03*(i % 2)),.075,FU if i % 2 else FUD,4) for i, a in enumerate(range(140,416,17))], loft([(.840,.300,(.13,.215),0,-.02),(.885,.262,(.12,.200),0,-.02),(.920,.150,(.08,.12),0,-.02)], FU, 12)]
    def sash(u, v): a = R_(152-126*v); z = .800-.385*v+(u-.5)*.105; k = math.sin(max(0,min(1,(z-.33)/.55))*math.pi); return ((.306+.030*k)*math.cos(a), (.232+.082*math.sin(max(0,min(1,(.84-z)/.5))*math.pi))*math.sin(a)+.012, z)
    body += [sheet(sash, 2, 10, .020, lambda u, v: CLL if v < .06 or v > .94 else CL, CLD)]
    # paint: three broad strokes over the belly, two over each shoulder blade; the same strokes burn when he rages
    def stroke(a, z0, z1, w, lift):
        def f(u, v): z = z0+(z1-z0)*v; t = max(0,min(1,(z-.33)/.55)); rx = .305+.050*math.sin(t*math.pi*.8); ry = (.325-.100*t if a < 180 else .200+.055*math.sin(t*math.pi*.9)); q = R_(a+(u-.5)*w*(1.15-1.08*abs(2*v-1))+10*v); return ((rx+lift)*math.cos(q), (ry+lift)*math.sin(q)+.010, z)
        return f
    ST = [(38,.46,.70,15),(142,.70,.46,15),(215,.52,.78,20),(250,.50,.76,20),(290,.52,.78,20),(325,.50,.76,20)]
    body += [sheet(stroke(a, z0, z1, w, .012), 2, 4, .012, PA) for a, z0, z1, w in ST]
    rbody = [sheet(stroke(a, z0, z1, w*1.12, .022), 2, 4, .014, "fff"*2, kind="glow_ember") for a, z0, z1, w in ST]
    # head: a heavy jaw, a nose that has been broken twice, a braid, and his half of the helmet with its one horn
    head = [loft([(-.065,.100,(.120,.07),0,.012),(-.030,.148,(.178,.09),0,.012),(.030,.152,(.176,.11),0,.008),(.085,.128,(.134,.12)),(.135,.112,(.112,.126)),(.185,.102,(.100,.118)),(.228,.074,(.070,.086)),(.250,.028,.03)], G, 12, sq=2.3), bx((.190,.075,.062), (0,.142,-.052), LT, (-10,0,0), .022, (.9,.75)), bx((.140,.03,.020), (0,.180,.008), "3b1e2a", bevel=0), tube([(0,.10,.135),(.012,.165,.105),(-.004,.186,.078)], [.026,.044,.038], "c98a9c", 7),
        *both(tube([(.066,.176,-.012),(.096,.210,.030),(.086,.212,.112)], [.026,.023,0], "bone", 6), spike((.024,.190,.0),(.024,.196,.034),.011,"bone",4), bx((.100,.06,.042), (.054,.100,.132), D, (8,-14,-16), .012, (.9,.7)), eye(.054,.114,.118,.054,.030,"glow_eye",20)),
        stack([(0,-.03),(.06,-.03),(.13,.02),(.10,.045),(.03,.05),(0,.03)], [(1,-.013),(1,.008),(.6,.002)], [G,G,D,D], loc=(.118,-.02,.065), rot=(0,-6,-30)), loop((.205,-.05,.045), .024, .028, .008, "gold", 7, 4, (0,0,60), "metal"),
        tube([(.05,-.03,.235),(.045,-.085,.290),(.04,-.185,.285),(.035,-.260,.180),(.03,-.275,.050)], [.034,.052,.050,.038,0], "2b2230", 7), *[lathe([(.052,-.012),(.056,0),(.052,.012)], p, CLL, 7, q, 0) for p, q in (((.043,-.125,.290),(80,0,0)),((.037,-.225,.235),(40,0,0)))]]
    # the half helmet, on his left (the side away from the club): cut clean through the middle
    def shell(u, v): a = R_(92+176*u); q = R_(4+84*v); return Vector((.148*math.cos(a)*math.cos(q)-.004, .168*math.sin(a)*math.cos(q)-.004, .095+.178*math.sin(q)))
    head += [sheet(shell, 8, 5, .030, lambda u, v: IRL if v < .16 or u < .10 or u > .90 else IR, "20222a", kind="metal"), *rivets([shell(u, .09)*1.03 for u in (.2,.4,.6,.8)], .013), lathe([(.076,-.01),(.080,.02),(.062,.045)], (-.128,-.01,.185), IRL, 8, (0,-72,0), 0, "metal"),
        tube([(-.135,-.01,.190),(-.245,-.015,.235),(-.345,-.005,.335),(-.385,.030,.475),(-.355,.085,.600)], [.066,.062,.050,.034,0], lambda c, n: mix("b59a66", "f4e9cc", max(0,min(1,(c.z-.20)/.22))), 9), *[lathe([(.066-.006*i,-.010),(.072-.006*i,0),(.066-.006*i,.010)], p, IRL, 8, q, 0, "metal") for i, (p, q) in enumerate((((-.205,-.013,.218),(0,-68,0)),((-.265,-.014,.250),(0,-56,0))))]]
    HP = (0,.170,.800); k_ = 1.10; head = grp(head, HP, (6,0,0), k_); rhead = grp([*both(eye(.054,.122,.118,.070,.044,"glow_eye_red",20)), *both(tube([(.070,.165,.060),(.110,.120,.030),(.128,.060,-.010)], [.012,.015,.008], "fff"*2, 5, "glow_ember")), tube([(0,.115,.175),(0,.090,.232)], [.012,.009], "fff"*2, 5, "glow_ember")], HP, (6,0,0), k_)
    P0, E0 = (.375,.015,.790), (.480,-.020,.555); H0, HF = (0,.064,-.255), -31
    up = lambda: [tube([(0,0,.03),(.050,-.010,-.10),(.100,-.028,-.235)], [.140,.138,.098], G, 10), *[sheet(lambda u, v, i=i: ((.036+.036*i)+(.142-.008*i)*math.cos(R_(20+140*v)), -.010-.008*i+(.142-.008*i)*math.sin(R_(20+140*v)), -.045-.065*i+(u-.5)*.032), 1, 4, .012, PA) for i in range(2)]]
    fo = lambda: [tube([(0,0,0),(.005,.028,-.09),(.003,.060,-.20)], [.100,.118,.082], G, 10), loft([(-.185,.092,.092),(-.176,.103,.103),(-.090,.124,.124),(-.080,.112,.112)], None, 9, loc=(.004,.012,0), rot=(18,0,0), pal=[LED,LE,LED])]
    if not second:          # a stump torn out with its roots
        w = [loft([(-.20,.040,.040),(-.17,.050,.050),(.45,.062,.062),(.62,.098,.098),(.74,.150,.150),(.90,.170,.170),(.97,.130,.130)], None, 9, axis="y", pal=[LED,"8a5f38","8a5f38","7a5230","7a5230","6a4528","c79a62"]), *[tube([(.10*math.cos(a),.80,.10*math.sin(a)),(.235*math.cos(a),.84+.06*(i % 2),.235*math.sin(a)),(.305*math.cos(a+.2),.93+.07*(i % 2),.305*math.sin(a+.2))], [.070,.050,0], "7a5230" if i % 2 else "8a5f38", 6) for i, a in enumerate(W2*j/7 for j in range(7))], *[spike((.05*math.cos(a),.93,.05*math.sin(a)),(.10*math.cos(a),1.10,.10*math.sin(a)),.055,"8a5f38",5) for a in (.4,2.5,4.6)], *[loft([(.02+.05*i,.054,.054),(.04+.05*i,.076,.076),(.06+.05*i,.054,.054)], CLL if i % 2 else CL, 8, axis="y") for i in range(3)], loft([(.52,.090,.090),(.525,.104,.104),(.575,.112,.112),(.58,.100,.100)], None, 9, "metal", axis="y", pal=[IRL,IR,IRL])]
    else:          # a boulder lashed into a forked bough
        w = [loft([(-.20,.040,.040),(-.17,.050,.050),(.55,.062,.062)], None, 9, axis="y", pal=[LED,"8a5f38"]), *both(tube([(0,.50,0),(.13,.60,0),(.225,.76,0),(.200,.95,0)], [.062,.058,.050,.030], "7a5230", 7)), vary(ball(.215, (0,.79,0), "9aa0ae", (.98,1.06,1.0), 1, .30, 9), .12, 3), *[tube([(.225*math.cos(a),.79+dy,.225*math.sin(a)) for a in (W2*i/12 for i in range(13))], .028, "d8c39a", 5) for dy in (-.06,.05)], tube([(0,.79+.235*math.cos(a),.235*math.sin(a)) for a in (W2*i/12 for i in range(13))], .028, "d8c39a", 5), *[loft([(.02+.05*i,.054,.054),(.04+.05*i,.076,.076),(.06+.05*i,.054,.054)], CLL if i % 2 else CL, 8, axis="y") for i in range(3)]]
    foreR = grp(fo()+grp(fist(.130, G, dark=D)+w, H0, (HF,0,0)), E0); armR = grp(up(), P0)
    # the free hand: a manacle, and the chain that broke
    chain = [loop((0,0,-.052-.082*i), .036, .056, .014, IRL if i % 2 else "6c7280", 8, 4, (0,0,90*(i % 2)), "metal") for i in range(4)]
    left = fo()+grp(fist(.128, G, (0,0,0), dark=D), (0,.064,-.235), (-14,0,0))+[loft([(-.236,.100,.100),(-.230,.118,.118),(-.170,.122,.122),(-.164,.104,.104)], None, 9, "metal", loc=(.004,-.002,0), rot=(18,0,0), pal=[IRL,IR,IRL])]+grp(chain, (.112,.045,-.180), (-10,-10,0)); la = up()
    armL = grp([mir(o) for o in la], (-P0[0],P0[1],P0[2])); foreL = grp([mir(o) for o in left], (-E0[0],E0[1],E0[2]))
    th = grp([tube([(0,0,.03),(.018,.018,-.06),(.020,.022,-.13)], [.140,.134,.108], CLD, 10)], (.140,0,.29))
    sh = grp([tube([(0,0,.02),(.002,-.004,-.06),(0,-.010,-.12)], [.106,.098,.090], LE, 9), loft([(-.125,.098,.098),(-.107,.116,.116),(-.080,.114,.114),(-.068,.098,.098)], FU, 8)], (.162,.022,.165))
    ft = grp([loft([(-.105,.068,.062,0,.062),(-.04,.092,.084,0,.084),(.04,.114,.074,0,.074),(.11,.120,.058,0,.058),(.175,.096,.036,0,.036)], None, 9, "vc", "y", sq=2.7, pal=[LED,LED,LE,LE]), *[loft([(.150,.030,.030,x,.036),(.190,.028,.024,x,.032),(.205,.012,.010,x,.028)], "bone", 6, "vc", "y") for x in (-.062,0,.062)]], (.162,0,0), (0,0,-15))
    S = 2.12; Rig.most = 14; parts = {"Body": (body, None, (0,0,.36)), "Head": (head, "Body", (0,.140,.795)), "ArmR": (armR, "Body", P0), "ForeR": (foreR, "ArmR", E0), "ArmL": (armL, "Body", (-P0[0],P0[1],P0[2])), "ForeL": (foreL, "ArmL", (-E0[0],E0[1],E0[2])), **legset(th, sh, ft, (.140,0,.29), (.162,.022,.165), (.162,-.006,.055), "Body"), "RageBody": (rbody, "Body", (0,0,.36)), "RageHead": (rhead, "Head", (0,.140,.795))}
    parts = {n: (join(o, n) if isinstance(o, list) else o, p, at) for n, (o, p, at) in parts.items()}
    if second:
        sw = lambda n: n and (n[:-1]+{"R":"L","L":"R"}[n[-1]] if n[-1] in "RL" else n); parts = {sw(n): (place(o, scale=(-1,1,1)), sw(p), (-at[0],at[1],at[2])) for n, (o, p, at) in parts.items()}; order = ["Body","Head","ArmR","ForeR","ArmL","ForeL","ThighR","ShinR","FootR","ThighL","ShinL","FootL","RageBody","RageHead"]
        for n, (o, p, at) in parts.items(): o.name = "tmp_"+n
        parts = {n: parts[n] for n in order}
    r = Rig(S, parts, ball=.170, heel=.095); bake = lambda n, L, fn: r.bake(n, L, (lambda t: flip(fn(t))) if second else fn)
    A0, F0 = (56,-19,20), (118,0,0); L0, M0 = (14,12,0), (26,0,0); T, Dd, s = 1.5, .47, .62; ph = .0
    def wk(t):          # a heavy roll from one leg on to the other, knuckles low
        p = (t/T) % 1; c, n = math.cos, math.sin; b = -c(2*W2*(p-.07))
        return {"Body": {"loc": (.055*n(W2*(p-.02)), 0, -.020+.022*b), "rot": (-13+2.4*c(2*W2*(p-.12)), -8*n(W2*p), -10*c(W2*(p-.03)))}, "Head": {"rot": (11-3*c(2*W2*(p-.2)), 5*n(W2*p), 10*c(W2*(p-.05)))}, "ArmR": {"rot": (A0[0]-3*c(W2*(p-.06)), A0[1], A0[2])}, "ForeR": {"rot": (F0[0]+3*c(2*W2*(p-.18)), 0, 0)}, "ArmL": {"rot": (L0[0]+24*c(W2*(p-.07)), L0[1]+2*c(2*W2*(p-.15)), 0)}, "ForeL": {"rot": (M0[0]+10*c(W2*(p-.16)), 0, 0)},
            "feet": {k: step(p+o, s, Dd, .085, 16, -28) for k, o in (("R",0),("L",.5))}}
    bake("walk", T, wk); print("NOTE %s walk speed %.2f" % (name, Dd*S/T)); I = wk(0)
    def idle(t):
        q = lambda d, k=1: math.sin(k*W2*t/2.0-d); return {"Body": {"loc": (.012*q(0),0,-.020+.008*q(.3)), "rot": (-9+2.5*q(.3), 1.5*q(0), 2*q(.5))}, "Head": {"rot": (8-2*q(.8), 0, 12*q(.2))}, "ArmR": {"rot": (A0[0]+2*q(.5), A0[1], A0[2])}, "ForeR": {"rot": F0}, "ArmL": {"rot": (L0[0]+3*q(.7), L0[1], 0)}, "ForeL": {"rot": (M0[0]+3*q(.9),0,0)}, "feet": {"R": (.02,.02,0,0), "L": (-.02,-.02,0,0)}}
    bake("idle", 2.0, idle)
    fR, fL = step(0,s,Dd,.085,16), step(.5,s,Dd,.085,16,-28)
    def atk(t):          # over his head with both shoulders behind it
        g = lambda n, *ks: {"rot": K(t, (0,I[n]["rot"]), *ks, (.8,I[n]["rot"]))}
        return {"Body": {"loc": K(t, (0,I["Body"]["loc"]),(.25,(0,-.06,-.01)),(.4,(0,.09,-.070),"i"),(.56,(0,.09,-.072)),(.8,I["Body"]["loc"])), **g("Body",(.25,(18,0,-18)),(.30,(20,0,-18)),(.4,(-38,0,12),"i"),(.46,(-34,0,12),"o"),(.56,(-37,0,12)))}, "Head": g("Head",(.25,(-10,0,14)),(.4,(26,0,-8),"i"),(.56,(30,0,-8))), "ArmR": g("ArmR",(.25,(138,-14,-4)),(.30,(144,-14,-4)),(.4,(46,0,10),"i"),(.46,(52,0,10),"o"),(.56,(48,0,10))), "ForeR": g("ForeR",(.25,(54,0,0)),(.30,(52,0,0)),(.4,(4,0,0),"i"),(.56,(8,0,0))), "ArmL": g("ArmL",(.25,(48,22,0)),(.4,(-26,24,0),"i"),(.56,(-28,24,0))), "ForeL": g("ForeL",(.25,(50,0,0)),(.4,(14,0,0),"i")), "settle": ([], {"ArmR": ["ForeR"], "ArmL": ["ForeL"]}),
            "feet": {"R": K(t, (0,fR),(.22,(.02,.0,.05,-10)),(.31,(.03,.06,.05,-6)),(.39,(.04,.11,0,4),"i"),(.42,(.04,.11,0,0)),(.6,(.04,.11,0,0)),(.7,(.02,.13,.03,-6)),(.8,fR)), "L": K(t, (0,fL),(.25,(-.02,-.10,0,-4)),(.4,(-.03,-.10,0,-22),"i"),(.56,(-.03,-.10,0,-22)),(.8,fL))}}
    bake("attack", .8, atk)
    def roar(t):          # sees his brother is gone, beats his breast, and howls
        g = lambda n, *ks: {"rot": K(t, (0,I[n]["rot"]), *ks, (1.6,I[n]["rot"]))}; q = math.sin(t*34)*(2.2 if .7 < t < 1.3 else 0); b = abs(math.sin(t*math.pi*4.2)) if .25 < t < .72 else 0
        return {"Body": {"loc": K(t, (0,I["Body"]["loc"]),(.3,(0,.02,-.05)),(.75,(0,-.05,-.005),"o"),(1.3,(0,-.05,-.005)),(1.6,I["Body"]["loc"])), **g("Body",(.3,(-20,0,8)),(.75,(14,0,q),"o"),(1.3,(16,0,q)))}, "Head": g("Head",(.3,(-4,0,24)),(.75,(24,0,q*2),"o"),(1.3,(26,0,q*2))), "ArmR": g("ArmR",(.3,(40,-24,10)),(.75,(24,-64,0),"o"),(1.3,(26,-60,0))), "ForeR": g("ForeR",(.3,(110,0,0)),(.75,(96,0,0),"o"),(1.3,(92,0,0))), "ArmL": {"rot": K(t, (0,I["ArmL"]["rot"]),(.25,(30+34*b,34,-20)),(.72,(30+34*b,34,-20)),(.85,(16,64,0),"o"),(1.3,(18,60,0)),(1.6,I["ArmL"]["rot"]))}, "ForeL": g("ForeL",(.25,(104,0,-30)),(.72,(104,0,-30)),(.85,(74,0,0),"o"),(1.3,(70,0,0))), "feet": {"R": K(t, (0,fR),(.3,(.05,.05,0,0)),(1.3,(.05,.05,0,0)),(1.6,fR)), "L": K(t, (0,fL),(.3,(-.05,-.06,0,0)),(1.3,(-.05,-.06,0,0)),(1.6,fL))}}
    bake("shake", 1.6, roar)
    def dth(t):          # sits down hard, looks for his brother, and rolls over on his back
        g = lambda n, *ks: {"rot": K(t, (0,I[n]["rot"]), *ks)}
        return {"Body": {"loc": K(t, (0,I["Body"]["loc"]),(.18,(0,-.06,-.02),"o"),(.42,(.0,-.20,-.19),"i"),(.50,(.0,-.21,-.17),"o"),(.76,(.0,-.32,-.13),"i"),(1.0,(.0,-.32,-.13))), **g("Body",(.18,(16,0,-8),"o"),(.42,(22,3,0),"i"),(.50,(14,3,0),"o"),(.76,(84,8,6),"i"),(.84,(79,8,6),"o"),(.92,(86,8,6),"i"))}, "Head": g("Head",(.18,(18,0,10),"o"),(.42,(-14,0,0),"i"),(.52,(-18,0,20)),(.76,(10,8,12),"i"),(.92,(14,10,20))), "ArmR": g("ArmR",(.18,(70,-44,0),"o"),(.42,(40,-60,0)),(.76,(14,-70,0),"i"),(1.0,(6,-74,0))), "ForeR": g("ForeR",(.42,(60,0,0)),(.76,(20,0,80),"i"),(1.0,(14,0,86))), "ArmL": g("ArmL",(.18,(60,40,0),"o"),(.42,(20,50,0)),(.76,(16,72,0),"i"),(1.0,(8,76,0))), "ForeL": g("ForeL",(.42,(50,0,0)),(1.0,(14,0,0))), "settle": ([], {"ArmR": ["ForeR"], "ArmL": ["ForeL"]}),
            "feet": {"R": K(t, (0,fR),(.18,(.02,.0,.0,4)),(.42,(.08,.16,.05,34),"i"),(1.0,(.08,.12,0,20))), "L": K(t, (0,fL),(.18,(-.03,.04,.0,12)),(.42,(-.08,.18,.05,40),"i"),(1.0,(-.10,.16,.02,50)))}}
    bake("death", 1.0, dth)
    if "--calm" in ARGS:
        for n in ("RageBody","RageHead"): bpy.data.objects.remove(r.o[n])
    finish(name, 2.75, [("walk",T),("attack",.8),("shake",1.6),("idle",2.0),("death",1.0)], (.02,.24,2.0), 1.4, gap=3.9)
TW = {"twin_ogres": lambda: twin("twin_ogres", False), "twin_ogres_b": lambda: twin("twin_ogres_b", True)}
if __name__ == "__main__":
    for n in next((a[7:].split(",") for a in ARGS if a.startswith("--only=")), list(TW)): TW[n]()
