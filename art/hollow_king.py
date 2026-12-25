"""The Hollow King, first of the three big bads of night 50: a suit of royal armor with nobody in it, and over his head the crowns of all the kings.   python art/build.py hollow_king.py [--look] [--film=walk]
Nodes the game takes hold of (scripts/boss/hollow_king.gd): Crown1 to Crown5 in the ring over him (in the order of Kings.CROWNS: iron, mist, wings, shadow, troll), Brow = where the one he wears sits, Plate = the breastplate that breaks away, Core = the light behind it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beasts import *
ST, SL, SD = "3a3c55", "747b9e", "20202f"; GO, GD, GL_ = "b8923e", "6f5322", "ecd48e"; RE, RD, RI = "6a2a72", "431a50", "1a0c22"; ER, EB = "a9a7bd", "2a2532"; VO = "0d0b18"
def crown(k):
    """each king's own: one knows which one is broken"""
    r = .165
    def band(c1, c2, z=.075, m="metal"): return loft([(0,r*.94,r*.94),(.006,r*1.05,r*1.05),(z,r*1.09,r*1.09),(z+.010,r*.98,r*.98),(z-.030,r*.90,r*.90)], None, 14, m, pal=[c2,c1,c2,"17121f"])
    def tines(n, f): return [q for i in range(n) for q in [place(o, rot=(0,0,360*i/n)) for o in f(i)]]
    if k == 0:          # the Iron King: a wall with battlements
        return [band("8d97ab","4c5468",.09), *tines(6, lambda i: [bx((.030,.105,.085), (r*1.02,0,.088), "8d97ab", bevel=.008, kind="metal"), *rivets([(r*1.10,0,.045)], .016, "dfe6f2", (1,0,0))])]
    if k == 1:          # the Barrow King: ice
        return [band("bfe6f4","5f9fc4"), *tines(7, lambda i: [spike((r*1.02,0,.07), (r*1.12,.02,.24+.07*(i%2)), .042, "e2f7ff" if i%2 else "a6dcf2", 5)]), *tines(7, lambda i: [lathe([(.017,0),(.006,.012)], (r*1.08,0,.040), "fff"*2, 6, (0,90,0), 0, "glow_frost")])]
    if k == 2:          # the Wyvern King: horns and a pair of wings
        w = [(0,0),(.05,.10),(.02,.23),(.11,.17),(.13,.27),(.18,.15),(.20,.05),(.10,-.01)]
        return [band("b98ae6","5d3a92"), *both(stack(w, [(1,-.010),(1,.010)], ["5d3a92","d9b6ff","b98ae6"], "metal", (r*.80,-.02,.03), (0,14,-30))), tube([(0,r,.06),(0,r*1.45,.17),(0,r*1.25,.31)], [.036,.028,0], "eadfc4", 6), lathe([(.024,0),(.008,.018)], (0,r*1.08,.040), "fff"*2, 6, (-90,0,0), 0, "glow_eye")]
    if k == 3:          # the Shadow King: thorns
        return [band("4a4266","241f38"), *tines(8, lambda i: [tube([(r,0,.05),(r*1.18,.03*(-1)**i,.14),(r*1.02,-.02*(-1)**i,.21+.05*(i%2)),(r*1.22,.0,.27+.06*(i%2))], [.026,.022,.016,0], "5b5280" if i%2 else "3a3354", 5)]), *tines(4, lambda i: [lathe([(.018,0),(.006,.013)], (r*1.08,0,.040), "fff"*2, 6, (0,90,0), 0, "glow_eye_red")])]
    return [band(GO,GD), *tines(5, lambda i: [tube([(r,0,.05),(r*1.22,0,.15),(r*1.12,0,.27)], [.040,.032,0], "efe4c6", 6)]), *tines(5, lambda i: [place(o, rot=(0,0,36)) for o in [spike((r*1.02,0,.07),(r*1.06,0,.17),.036,GO,4,"metal"), lathe([(.022,0),(.008,.016)], (r*1.08,0,.040), "fff"*2, 6, (0,90,0), 0, "glow_lich")]])]          # the Troll King: tusks and gold
def fur(R, r, z, sy, n, cy, seed, col1=ER, tall=.10, a0=0, a1=360):
    """a roll of ermine: thick tufts, here and there a black tail"""
    q = random.Random(seed); o = []
    for i in range(n):
        a = R_(a0+(a1-a0)*(i+.5)/n); c, s = math.cos(a), math.sin(a); j = q.uniform(-.02, .02); p = V(R*c, sy*R*s+cy, z+j)
        o.append(ball(r, tuple(p), lambda c_, n_: mix(col1, "b9ae9f", .55) if n_.z < -.15 else col(col1), (1.0,1.0,.82), 1, .18, i+seed)); 
        d = V(c, sy*s, -.55).normalized()
        o.append(spike(tuple(p+d*r*.55), tuple(p+d*(r+tall)+V(0,0,-.02)), r*.62, "d9d0c0" if i%2 else col1, 5))
        if i % 3 == 1: o.append(spike(tuple(p+V(c*r*.62,s*r*.62,r*.45)), tuple(p+V(c*(r+.055),s*(r+.055),-.055)), .026, EB, 4))
    return o
def king():
    reset()
    helm = [loft([(-.03,.105,(.115,.105),0,.0),(.02,.135,(.165,.130),0,.006),(.10,.148,(.182,.146),0,.004),(.20,.150,(.176,.152),0,.0),(.27,.138,(.150,.142),0,-.004),(.325,.098,(.102,.104),0,-.008),(.355,.03,.03,0,-.01)], None, 14, "metal", pal=[SD,ST,ST,SL,ST,SL,SL]),
        # the front stands open: a black slit from the brow to the chin, two cold lights deep inside
        stack([(-.030,-.190),(.030,-.190),(.052,-.060),(.108,-.020),(.116,.052),(.060,.086),(-.060,.086),(-.116,.052),(-.108,-.020),(-.052,-.060)], [(1,-.03),(1,.012),(.86,.004)], [VO], loc=(0,.166,.172), bend=2.4), *both(tube([(.030,.180,.176),(.056,.178,.196),(.088,.160,.214),(.118,.140,.262)], [.014,.026,.020,0], "fff"*2, 6, "glow_frost")),
        *both(tube([(.004,.196,.262),(.070,.182,.268),(.132,.130,.236)], [.016,.020,.012], GO, 5, "metal")),
        *both(stack([(-.045,-.11),(.030,-.16),(.055,.02),(.02,.10),(-.05,.07)], [(1,-.012),(1,.010),(.8,.018)], [SD,GD,SL,ST], "metal", (.108,.118,.085), (0,0,-44))), tube([(0,.176,.262),(0,.140,.330),(0,.02,.374),(0,-.11,.330)], [.020,.024,.024,.012], GO, 6, "metal"), bx((.026,.05,.10), (0,.186,.155), GO, (4,0,0), .008, (.6,.8), "metal")]
    helm = grp(helm, (0,.055,1.560), (-4,0,0), 1.12)
    core = [loft([(1.02,.10,.07,0,.02),(1.15,.17,.11,0,.03),(1.34,.20,.12,0,.03),(1.44,.11,.08,0,.02)], None, 10, "glow_frost", pal=["fff"*2]*4)]
    cage = [q for i in range(4) for q in both(tube([(.02,.215-.012*i,1.09+.095*i),(.13,.190-.006*i,1.105+.095*i),(.225,.090,1.13+.095*i)], [.016,.020,.018], "2b2f42", 5, "metal"))]
    body = [loft([(.86,.200,(.150,.150)),(.95,.225,(.165,.165)),(1.02,.235,(.170,.180))], SD, 12, "metal"),
        # the back and the sides of a cuirass, open in front
        sheet(lambda u, v: ((.245+.075*math.sin(PI*v*.8))*math.cos(R_(142+256*u)), (.205+.05*math.sin(PI*v*.8))*math.sin(R_(142+256*u))+.01, 1.00+.50*v), 14, 4, .030, lambda u, v: GO if u < .07 or u > .93 else (SL if v > .8 else ST), VO, "metal"),
        *cage, loft([(.965,.262,(.200,.200)),(.975,.280,(.215,.215)),(1.040,.280,(.215,.215)),(1.050,.262,(.200,.200))], None, 14, "metal", pal=[GD,GO,GD]), stack([(math.cos(R_(36*i+18))*(1 if i%2 else .70),math.sin(R_(36*i+18))*(1 if i%2 else .70)) for i in range(10)], [(.115,0),(.125,.024),(.075,.040),(.02,.052)], [GD,GO,GL_,GO], "metal", (0,.212,1.008)),
        loft([(1.44,.150,(.150,.140)),(1.50,.175,(.180,.160)),(1.60,.160,(.165,.150)),(1.62,.13,(.135,.12))], None, 12, "metal", pal=[SD,GO,GD]),
        *fur(.355, .105, 1.515, .70, 17, -.01, 3), *[q for x in (-1,1) for q in [stack(hexo(.075), [(1,0),(1,.022),(.72,.036),(.3,.052)], [GD,GO,GD,"c4323c"], "metal", (x*.215,.262,1.485), (-20,0,-x*22))]],
        tube([(-.215,.285,1.475),(-.10,.330,1.405),(0,.342,1.382),(.10,.330,1.405),(.215,.285,1.475)], [.020]*5, GO, 6, "metal")]
    plate = [loft([(1.015,.150,.05,0,.150),(1.10,.215,.075,0,.165),(1.24,.262,.095,0,.172),(1.36,.255,.090,0,.160),(1.455,.170,.06,0,.150)], None, 14, "metal", sq=2.3, pal=[ST,ST,SL,ST,SD]), tube([(0,.226,1.03),(0,.268,1.23),(0,.232,1.44)], [.018,.022,.014], SL, 5, "metal"),
        stack([(-.095,-.05),(.095,-.05),(.115,.06),(.055,.015),(0,.095),(-.055,.015),(-.115,.06)], [(1,0),(1,.022),(.8,.030)], [GD,GO,GL_,GO], "metal", (0,.258,1.245), (4,0,0)), *both(tube([(.235,.150,1.05),(.290,.110,1.22),(.262,.110,1.38)], [.014,.018,.014], GO, 5, "metal"))]
    # faulds and the cloth under them; a long red tabard in front
    hip = []
    for i, (z, r) in enumerate(((.955,.262),(.880,.300),(.800,.340))): hip.append(loft([(z-.105,r*1.10,(r*.86,r*.86)),(z-.098,r*1.13,(r*.89,r*.89)),(z-.080,r*1.11,(r*.87,r*.87)),(z,r*.95,(r*.74,r*.74))], None, 14, "metal", pal=[GD,GO,ST if i%2 else SL]))
    hip += [skirt(.80,.30,.300,.440,18,3,.06,.07,RD,RI,sy=.80,seed=4,thick=.022,bow=1.1), sheet(lambda u, v: ((u-.5)*(.26+.10*v), .272+.115*v+.014*math.cos((u-.5)*9), .92-.72*v-(.08*(1-abs(u-.5)*2) if v > .99 else 0)), 6, 5, .022, lambda u, v: RI, lambda u, v: GO if abs(u-.5) > .33 or v > .8 else RE),
        stack([(-.080,-.04),(.080,-.04),(.095,.05),(.045,.012),(0,.080),(-.045,.012),(-.095,.05)], [(1,0),(1,.014)], [GO], "metal", (0,.345,.56), (-9,0,0))]
    # the cloak in two lengths: it falls from the ermine and drags behind him over the ground
    fold = lambda u, v: .030*v*math.sin(u*PI*9)
    capeA = [sheet(lambda u, v: ((.36+.22*v+fold(u,v))*math.cos(R_(196+148*u)), -.10+(.24+.20*v+fold(u,v))*math.sin(R_(196+148*u)), 1.50-.74*v), 18, 5, .024, lambda u, v: GO if u < .05 or u > .95 else (RD if int(u*18)%2 else RE), RI)]
    def tr(u, v):          # down, then out behind him
        a = R_(194+152*u); r = .56+.30*v; w = u-.5; y = -.10+(.42+.12*v)*math.sin(a); d = max(0, v-.42)/.58; z = .80-.80*min(1, v/.46)**1.05; tear = (.0,.34,.10,.05,.42,.16,.0,.26,.08,.36,.05,.0,.30,.12,.44,.10,.02,.28,.0)[round(u*18)]; d = d*(1-tear) if v > .99 else min(d, .86)*1.0; return ((r+.04*math.sin(u*PI*9)*(.6+.4*v))*math.cos(a)*(1+.10*d), y-1.02*d*(1-.9*abs(w)**1.7*1.6)-.06*v, max(.018+.022*abs(math.sin(u*PI*9))*(1-.4*d), z))
    capeB = [sheet(tr, 18, 10, .024, lambda u, v: mix(RD, "0e0a18", .75*max(0, v-.55)/.45) if int(u*18)%2 else mix(RE, "0e0a18", .75*max(0, v-.55)/.45) if .05 < u < .95 else GD, RI)]
    def pauldron():
        o = [dome(.235,.215,ST,12,GO,th=.030)]; o += [loft([(-.115-.075*i,.205-.012*i,.215-.012*i),(-.105-.075*i,.222-.012*i,.232-.012*i),(-.03-.075*i,.215-.012*i,.225-.012*i)], None, 12, "metal", pal=[GO,SL if i else ST]) for i in range(2)]
        o += [tube([(.02,y,.12),(.10+.03*k,y*1.55,.25),(.075+.03*k,y*1.8,.40-.10*(k==0)*0)], [.052,.038,0], "efe4c6", 7) for k, y in ((0,-.11),(1,.0),(0,.11))]; return o
    P0, E0, H0 = V(.455,-.01,1.420), V(.585,-.050,1.085), V(.625,.030,.780)
    up = lambda: [tube([(0,0,.02),(.06,-.02,-.17),(.13,-.04,-.335)], [.105,.105,.085], SD, 9, "metal"), *grp(pauldron(), (.040,0,.035), (0,24,0))]
    d = H0-E0; L = d.length
    def fo():
        o = [loft([(-.02,.080,.080),(.02,.105,.110),(.12,.112,.118),(.24,.090,.094),(.29,.112,.116),(.315,.118,.122),(.325,.10,.104)], None, 11, "metal", pal=[SD,ST,SL,ST,GO,GD]), dome(.098,.085,ST,9,GO,th=.018), spike((0,-.08,.02),(0,-.23,-.05),.045,GO,5,"metal")]
        for q in o[1:2]: place(q, (0,-.045,.0), (112,0,0))
        return grp(o, (0,0,0), [D_(a) for a in V(*d).to_track_quat("Z", "Y").to_euler()])
    hand = lambda side=1: grp(fist(.105, ST, dark=SD, side=side, kind="metal"), tuple(d*.96+V(0,0,.09)))
    # a blade as long as he is tall: gold guard, a notch for every king
    bl = [(-.075,.16),(.075,.16),(.085,.50),(.066,.56),(.085,.62),(.088,1.00),(.068,1.06),(.086,1.12),(.080,1.46),(.0,1.72),(-.080,1.46),(-.088,1.0),(-.075,.5)]
    sw = [stack(bl, [(1,-.006),(1,.006)], ["dfe6f4"], "metal"), stack([(x*.52,z*.92+.03) for x, z in bl], [(1,-.020),(1,.020)], ["7d879e"], "metal"), *[place(stack([(0,.034),(.018,0),(0,-.034),(-.018,0)], [(1,0),(.5,.010)], ["fff"*2], "glow_frost"), (0,sy*.021,.34+.20*i), (0,0,0 if sy > 0 else 180)) for i in range(5) for sy in (1,-1)],
        loft([(.105,.060,.045),(.125,.090,.060),(.165,.075,.050),(.19,.04,.03)], GO, 8, "metal"), *both(tube([(.03,0,.14),(.17,0,.145),(.27,0,.19),(.30,0,.26)], [.034,.030,.026,0], GO, 6, "metal")), lathe([(.026,-.17),(.030,.12)], color="2c2840", sides=7, bevel=0), ball(.052, (0,0,-.205), GO, detail=1, kind="metal")]
    th = lambda: [tube([(0,0,.02),(.01,.012,-.20),(.012,.010,-.40)], [.125,.118,.090], SD, 9, "metal"), loft([(-.36,.100,.100),(-.35,.118,.120),(-.12,.135,.140),(-.10,.12,.12)], None, 10, "metal", pal=[GO,ST,GO], loc=(.008,.012,0))]
    kn = lambda: [*grp([dome(.105,.090,SL,9,GO,th=.018)], (0,.045,0), (-90,0,0)), loft([(-.36,.080,.085),(-.345,.100,.108),(-.20,.120,.125,0,-.006),(-.06,.108,.112),(-.03,.09,.09)], None, 10, "metal", pal=[GO,ST,SL,ST]), spike((0,.10,.02),(0,.235,.10),.040,GO,5,"metal")]
    ft = lambda: [loft([(-.13,.060,.070,0,.070),(-.05,.092,.110,0,.110),(.05,.104,.082,0,.082),(.15,.098,.060,0,.060),(.25,.060,.036,0,.036),(.33,.012,.012,0,.026)], None, 10, "metal", "y", sq=2.6, pal=[SD,ST,SL,ST,GO])]
    A, B, C = V(.170,0,.830), V(.190,.020,.430), V(.190,-.010,.085)
    legs = {}
    for k, sx in (("R",1),("L",-1)):
        f = (lambda l: l) if sx > 0 else (lambda l: [mir(o) for o in l]); m = lambda p: tuple(V(sx*p.x,p.y,p.z))
        for n, g, at, par in (("Thigh",th,A,"Hips"),("Shin",kn,B,"Thigh"+k),("Foot",ft,C,"Shin"+k)): legs[n+k] = (join(grp(f(g()), (m(at)[0],m(at)[1],0 if n == "Foot" else at.z), (0,0,-8*sx if n == "Foot" else 0)), n+k), par, m(at))
    mm = lambda p: (-p.x,p.y,p.z)
    claw = [bx((.10,.05,.11), (0,.0,-.09), ST, (0,0,0), .014, kind="metal"), *[tube([(-.045+.030*i,.02,-.18),(-.055+.036*i,.07,-.25),(-.055+.037*i,.13,-.28),(-.050+.035*i,.18,-.25)], [.022,.020,.016,0], SL if i%2 else ST, 5, "metal") for i in range(4)], tube([(-.05,.02,-.11),(-.10,.07,-.15),(-.09,.13,-.19)], [.024,.020,0], ST, 5, "metal")]
    ringc = V(0,-.02,2.20)
    r = Beast(2.0, {"Hips": (join(hip,"Hips"), None, (0,0,.90)), "Body": (join(body,"Body"), "Hips", (0,0,1.0)), "Core": (join(core,"Core"), "Body", (0,.02,1.22)), "Plate": (join(plate,"Plate"), "Body", (0,.16,1.24)), "Head": (join(helm,"Head"), "Body", (0,.03,1.56)),
        "CapeA": (join(capeA,"CapeA"), "Body", (0,-.20,1.50)), "CapeB": (join(capeB,"CapeB"), None, (0,-.42,.80)), "ArmR": (join(grp(up(), tuple(P0)),"ArmR"), "Body", tuple(P0)), "ForeR": (join(grp(fo()+hand(), tuple(E0)),"ForeR"), "ArmR", tuple(E0)), "Sword": (join(grp(sw, tuple(H0)),"Sword"), "ForeR", tuple(H0)),
        "ArmL": (join(grp([mir(o) for o in up()], mm(P0)),"ArmL"), "Body", mm(P0)), "ForeL": (join(grp([mir(o) for o in fo()+grp(claw, tuple(d*.96+V(0,0,.09)))], mm(E0)),"ForeL"), "ArmL", mm(E0)), **legs}, ball=.17, heel=.10, tips={}, knee={"R": -1, "L": -1})
    r.legs = ("R","L"); S = r.S
    halo = empty("Halo", ringc*S, r.o["Hips"]); empty("Brow", V(0,.050,1.86)*S, r.o["Head"])
    for i in range(5):
        a = R_(90+72*i); o = join(crown(i), "Crown%d" % (i+1)); place(o, (.66*math.cos(a),.66*math.sin(a),0), (0,0,72*i), 1.12); place(o, tuple(ringc)); place(o, scale=S); pivot(o, (ringc+V(.66*math.cos(a),.66*math.sin(a),0))*S); parent(o, halo)
    # ---- how he moves: slow, upright, the blade ploughs the ground behind him
    T, Dd, s = 2.2, .62, .62; w = 2*PI
    def wk(t):
        p = (t/T) % 1; c, n = math.cos, math.sin; b = -c(2*w*(p-.07))
        return {"Hips": {"loc": (.030*n(w*(p-.02)), 0, -.020+.016*b), "rot": (-1, -2.5*n(w*p), 5*c(w*p))}, "Body": {"rot": (-3+1.4*c(2*w*(p-.12)), 3*n(w*(p-.04)), -10*c(w*(p-.03)))}, "Head": {"rot": (3-1.5*c(2*w*(p-.2)), -1.5*n(w*p), 6*c(w*(p-.05))+9*n(w*(p-.1)))},
            "CapeA": {"rot": (-5-3*c(2*w*(p-.28)), 2*n(w*(p-.12)), 4*c(w*(p-.16)))}, "CapeB": {"loc": (.030*n(w*(p-.10)), 0, 0), "rot": (0, 0, 3*c(w*(p-.2)))}, "hands": {"R": ((.66+.02*n(w*p), -.10-.05*c(w*(p-.05)), .80+.012*b), (.5,-1,0)), "L": ((-.62, .20+.13*c(w*(p-.05)), .98+.02*b), (-.6,-1,-.2))},
            "fix": {"Sword": (119-1.0*b, 0, -5+4*c(w*(p-.1)))}, "feet": {k: step(p+o, s, Dd, .085, 15, -26, 0) for k, o in (("R",0),("L",.5))}}
    r.hp = {"R": H0, "L": V(-H0.x,H0.y,H0.z)}
    r.bake("walk", T, wk); print("NOTE hollow_king walk speed %.2f" % (Dd*S/T))
    ST_ = {"R": (.02,.10,0,0), "L": (-.02,-.12,0,0)}; G = {"R": (.66,-.10,.80), "L": (-.62,.20,.98)}
    def stand(t, **over):
        """the stance all clips begin and end with; over: name -> value at this moment"""
        q = {"hl": (0,0,-.03), "hr": (0,0,0), "br": (-3,0,-6), "he": (3,0,6), "ca": (-4,0,0), "R": G["R"], "L": G["L"], "sw": (119,0,-5), "fr": ST_["R"], "fl": ST_["L"], "cb": (0,0,0)}; q.update(over)
        return {"Hips": {"loc": q["hl"], "rot": q["hr"]}, "Body": {"rot": q["br"]}, "Head": {"rot": q["he"]}, "CapeA": {"rot": q["ca"]}, "CapeB": {"loc": q["cb"]}, "hands": {"R": (q["R"], (.5,-1,0)), "L": (q["L"], (-.6,-1,-.2))}, "fix": {"Sword": q["sw"]}, "feet": {"R": q["fr"], "L": q["fl"]}}
    Ti = 3.0
    r.bake("idle", Ti, lambda t: (lambda c: stand(t, hl=(0,0,-.035+.010*c(0)), br=(-3+1.6*c(.1),0,-6), he=(3-2*c(.2),0,6+8*math.sin(w*t/Ti)), ca=(-4-2*c(.3),0,0), L=(-.62,.20,.98+.03*c(.15)), sw=(119+.8*c(.1),0,-5)))(lambda d: math.cos(w*(t/Ti-d))))
    def k_(t, base, *ks, end): return K(t, (0,base), *ks, (end,base))
    def atk(t):          # both hands on the hilt, straight over the crown, and down
        k = lambda b, *ks: k_(t, b, *ks, end=.9); f = k(0.0, (.12,1.0), (.60,1.0)); R = k(G["R"], (.14,(.45,.20,1.10)), (.27,(.12,.05,2.02)), (.4,(.10,.66,.86),"i"), (.58,(.10,.66,.84))); Lh = tuple(a*(1-f)+(b_)*f for a, b_ in zip(G["L"], (R[0]-.13,R[1]-.04,R[2]-.13)))
        return stand(t, hl=k((0,0,-.03), (.26,(0,-.06,-.01)), (.4,(0,.12,-.15),"i"), (.60,(0,.12,-.15))), br=k((-3,0,-6), (.27,(16,0,-4)), (.4,(-32,0,6),"i"), (.60,(-32,0,6))), he=k((3,0,6), (.27,(-10,0,2)), (.4,(22,0,-4),"i"), (.60,(24,0,-4))), ca=k((-4,0,0), (.27,(6,0,0)), (.46,(-26,0,0),"o"), (.66,(4,0,0))), R=R, L=Lh, sw=k((119,0,-5), (.14,(70,0,20)), (.27,(38,0,0)), (.4,(-100,0,0),"i"), (.44,(-94,0,0),"o"), (.60,(-98,0,0))), fr=k(ST_["R"], (.24,(.03,.16,.10,-6)), (.39,(.04,.34,0,0),"i"), (.64,(.04,.34,0,0))))
    r.bake("attack", .9, atk)
    def shk(t):          # a crown breaks: he goes down on one knee, holds himself by the sword, and gets up taller
        k = lambda b, *ks: k_(t, b, *ks, end=1.6)
        return stand(t, hl=k((0,0,-.03), (.16,(0,-.04,.0),"o"), (.42,(0,.05,-.36),"i"), (.80,(0,.05,-.37)), (1.12,(0,.0,.01),"o"), (1.36,(0,0,.01))), br=k((-3,0,-6), (.16,(14,0,-14),"o"), (.44,(-34,0,4),"i"), (.80,(-36,0,4)), (1.12,(16,0,0),"o"), (1.36,(15,0,0))), he=k((3,0,6), (.16,(18,0,10),"o"), (.46,(-26,0,0)), (.80,(-28,0,0)), (1.10,(22,0,0),"o"), (1.36,(20,0,0))),
            ca=k((-4,0,0), (.44,(14,0,0)), (.80,(10,0,0)), (1.12,(-30,0,0),"o"), (1.40,(-10,0,0))), R=k(G["R"], (.20,(.55,.30,1.25)), (.44,(.40,.52,.98),"i"), (.80,(.40,.52,.96)), (1.14,(.92,.10,1.45),"o"), (1.36,(.92,.10,1.44))), L=k(G["L"], (.18,(-.20,.42,1.62),"o"), (.46,(-.34,.40,.72),"i"), (.80,(-.34,.40,.70)), (1.14,(-.92,.12,1.62),"o"), (1.36,(-.92,.12,1.60))),
            sw=k((119,0,-5), (.22,(170,0,0)), (.42,(182,0,0),"i"), (.80,(182,0,0)), (1.14,(100,40,-40),"o"), (1.36,(102,38,-40))), fr=k(ST_["R"], (.40,(.04,.32,0,0)), (1.16,(.04,.30,0,0)), (1.3,(.03,.2,.05,0))), fl=k(ST_["L"], (.42,(-.02,-.34,0,-48),"i"), (.84,(-.02,-.34,0,-48)), (1.12,(-.02,-.20,0,-10))))
    r.bake("shake", 1.6, shk)
    def ent(t):          # plants the sword before him, both hands on it, looks up: the crowns answer
        k = lambda b, *ks: k_(t, b, *ks, end=2.6)
        P = stand(t, hl=k((0,0,-.03), (.4,(0,-.03,.01)), (.62,(0,.02,-.05),"i"), (2.2,(0,.02,-.02))), br=k((-3,0,-6), (.4,(10,0,-8)), (.62,(-12,0,0),"i"), (1.0,(-8,0,0)), (1.5,(8,0,0)), (2.2,(6,0,0))), he=k((3,0,6), (.62,(-16,0,0)), (1.0,(-14,0,0)), (1.5,(20,0,0),"o"), (2.2,(16,0,0))), ca=k((-4,0,0), (.66,(8,0,0)), (1.5,(-14,0,0)), (2.2,(-8,0,0))),
            R=k(G["R"], (.4,(.20,.52,1.60)), (.62,(.05,.62,1.30),"i"), (1.1,(.05,.62,1.30)), (1.6,(.05,.62,1.30)), (2.2,(.05,.60,1.32))), L=k(G["L"], (.4,(-.10,.50,1.52)), (.62,(-.08,.60,1.26),"i"), (1.0,(-.08,.60,1.26)), (1.5,(-.86,.24,1.86),"o"), (2.2,(-.84,.24,1.82))), sw=k((119,0,-5), (.4,(180,0,0)), (2.2,(180,0,0))))
        return P
    r.bake("enter", 2.6, ent)
    def dth(t):          # to his knees, holds on to the sword; the light goes out of him, and what falls is only iron: helm, arms, breast and the cloak over it
        g = lambda *ks: K(t, *ks); k = lambda *ks: {"rot": g((0,(0,0,0)), *ks)}
        if t < 1.5:
            P = stand(t, hl=g((0,(0,0,-.03)),(.2,(0,-.06,.0),"o"),(.62,(0,.03,-.38),"i"),(1.5,(0,.03,-.40))), br=g((0,(-3,0,-6)),(.2,(18,0,-10),"o"),(.66,(-24,0,2),"i"),(1.1,(-18,0,2)),(1.5,(-30,0,2))), he=g((0,(3,0,6)),(.2,(20,0,0),"o"),(.7,(-20,0,0),"i"),(1.15,(16,0,0)),(1.5,(10,0,0))), ca=g((0,(-4,0,0)),(.66,(16,0,0)),(1.5,(10,0,0))), R=g((0,G["R"]),(.4,(.40,.50,1.35)),(.62,(.12,.62,.96),"i"),(1.5,(.12,.62,.92))), L=g((0,G["L"]),(.24,(-.40,.40,1.70),"o"),(.66,(-.02,.60,.92),"i"),(1.5,(-.02,.60,.88))),
                sw=g((0,(119,0,-5)),(.42,(176,0,0)),(.62,(181,0,0),"i"),(1.5,(181,0,0))), fr=g((0,ST_["R"]),(.6,(.03,-.18,0,-46)),(1.5,(.03,-.18,0,-46))), fl=g((0,ST_["L"]),(.6,(-.03,-.20,0,-46)),(1.5,(-.03,-.20,0,-46))))
            return P
        return fall(t)
    # the pieces after 1.5 s: each part goes its own way from where it is then, straight into the world
    held = {}
    def pieces():
        P = dth(1.4999); hd = P.pop("hands"); ft_ = P.pop("feet"); fx = P.pop("fix")
        for q, f in ft_.items(): r.leg(P, q, *f)
        for q, f in hd.items(): r.hand(P, q, *f)
        for q, f in fx.items(): r.world_rot(P, q, f)
        for n in r.o: M = r.m(P, n); held[n] = (M.translation.copy(), M.to_euler("XYZ"))
    #        lands where, turned how, when it begins, how long it falls
    GO_ = {"Head": ((.42,.95,.17),(20,95,40),.10,.62), "Body": ((0,.18,.34),(-58,8,10),.16,.52), "Plate": ((-.40,.80,.05),(-88,0,30),.05,.50), "Core": ((0,.20,.40),(-60,0,0),.0,.4), "ArmR": ((.62,.40,.20),(70,60,20),.12,.46), "ForeR": ((.86,.66,.12),(84,20,-50),.10,.40), "Sword": ((.30,1.10,.05),(-91,90,-24),.55,.75), "ArmL": ((-.60,.34,.20),(60,-70,-10),.18,.46), "ForeL": ((-.80,.72,.12),(80,-20,40),.14,.42),
        "Hips": ((0,.02,.30),(-6,3,0),.20,.44), "ThighR": ((.24,.0,.30),(-70,0,-20),.20,.4), "ThighL": ((-.24,.0,.30),(-72,0,20),.20,.4), "ShinR": ((.30,-.10,.10),(80,0,0),.20,.4), "ShinL": ((-.30,-.10,.10),(80,0,0),.20,.4), "FootR": ((.30,-.45,.09),(60,0,0),.20,.4), "FootL": ((-.30,-.45,.09),(60,0,0),.20,.4), "CapeA": ((0,.10,.42),(-74,4,0),.24,.80), "CapeB": ((0,-.36,.80),(0,0,0),.0,.1)}
    def fall(t):
        if not held: pieces()
        W = {}; P = {}
        for n in r.o:          # parents come first in r.o, so each is given its place in the world and then written as a turn against its parent
            lo, ro, t0, dt = GO_[n]; a, e = held[n]; u = max(0, min(1, (t-1.5-t0)/dt)); f = u*u; b = V(*lo); hop = 0
            if u >= 1: x = min(1, (t-1.5-t0-dt)/.22); hop = .07*4*x*(1-x) if n not in ("CapeA","CapeB","Core") else 0
            rot = Euler([e[i]+(R_(ro[i])-e[i])*(u if u < 1 else 1) for i in range(3)]); p = V(a.x+(b.x-a.x)*u, a.y+(b.y-a.y)*u, a.z+(b.z-a.z)*f+hop+(.10*4*u*(1-u) if n in ("Head","Plate") else 0)); M = Matrix.Translation(p) @ rot.to_matrix().to_4x4()
            par = r.par[n]; Lm = (W[par].inverted() if par else Matrix()) @ M; W[n] = M; P[n] = {"loc": tuple(Lm.translation-r.rest[n]), "rot": [D_(x) for x in Lm.to_euler("XYZ")]}
            if n == "Core": P[n]["scale"] = max(.02, 1-u*1.4)
            z = r.low({**P}, [n]) if n not in ("CapeB","Core") else 0
            if z < 0: M = Matrix.Translation(p+V(0,0,-z+.004)) @ rot.to_matrix().to_4x4(); Lm = (W[par].inverted() if par else Matrix()) @ M; W[n] = M; P[n]["loc"] = tuple(Lm.translation-r.rest[n])
        return P
    r.bake("death", 3.2, dth)
    done("hollow_king", 5.0, [("walk",T),("idle",Ti),("attack",.9),("shake",1.6),("enter",2.6),("death",3.2)], 5.4)
king()
