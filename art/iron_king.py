"""The Iron King, a mini boss of the Fifty Nights.   python art/build.py iron_king.py [--film] [--look] [--out=folder]
One idea: a king of plates who wears the swords of all he has beaten, spread behind him like the rays of a sun; his own drags along behind.
The sign of his trick: every surface of "glow_ember" (the grooves of the swords, bands on shoulders and skirt, the heart) takes the color of the tower he has hardened against (game/scripts/boss/iron_king.gd).
Same rules as units.py (rig, clips, +Y is the front, the creature's right hand is +X); a blow lands at 0.4 s of "attack"."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units2 import *
import units
OUT = next((a[6:] for a in ARGS if a.startswith("--out=")), None)
if OUT: units.SHOTS = OUT
HARD = "glow_ember"
def great_sword(L, w, base, light, hot=True):
    """upright, its cross at 0, blade along +Z"""
    o = [(-w*.5,0),(w*.5,0),(w*.46,L*.80),(0,L),(-w*.46,L*.80)]; g = [stack(o, [(.86,-.020),(1,0),(.86,.020)], [base,light,light,base], "metal")]
    if hot: g += [bx((w*.24,.050,L*.66), (0,0,L*.09), "fff"*2, bevel=0, taper=(.6,.9), kind=HARD)]
    return g
def iron_king():
    reset(); B, L, K_ = "596275", "cdd7e4", "2f3644"; SK = "2a2f3b"; GO, GD = "f0bd3c", "a87420"; CR, CD, CI = "7c1f2c", "561520", "300d14"; RV = "f4f7fb"
    band = lambda z, h, rx, ry, cy=0: loft([(z,rx,ry,0,cy),(z+h,rx,ry,0,cy)], "fff"*2, 12, HARD, sq=2.35)
    # the skirt of plates: eight tall ones like the foot of a chess king
    hips = [loft([(.44,.12,.10),(.56,.165,.135),(.62,.150,.120)], SK, 10), loft([(.555,.178,.148),(.565,.192,.160),(.625,.188,.156),(.635,.172,.140)], None, 12, "metal", sq=2.3, pal=[GD,GO,GD]), stack(hexo(.070,.066,True), [(1,0),(1,.020),(.80,.030),(.72,.020)], [GO,GO,GO,GD], "metal", (0,.150,.590)), stack(hexo(.040,.038,True), [(1,0),(.5,.022)], ["fff"*2], HARD, (0,.168,.590))]
    for i in range(8):
        a = 45*i+22.5; c, q = math.cos(R_(a)), math.sin(R_(a)); w = .082
        pl = [stack([(-w*.80,0),(w*.80,0),(w*1.42,-.300),(0,-.375),(-w*1.42,-.300)], [(.97,-.012),(1,0),(1,.012),(.86,.022),(.84,.014)], [K_,L,L,L,B,B], "metal", bend=1.2), bx((.200,.016,.022), (0,.010,-.255), "fff"*2, bevel=0, kind=HARD), *rivets([(0,.016,-.045),(-.05,.014,-.055),(.05,.014,-.055)], .012, RV)]
        hips += grp(pl, (.168*c,.140*q,.585), (21,0,a-90))
    body = [loft([(.58,.140,.115),(.66,.180,(.150,.130)),(.76,.240,(.195,.165)),(.86,.285,(.205,.185)),(.93,.265,(.165,.175)),(.985,.160,.130)], None, 14, "metal", sq=2.35, pal=[K_,B,B,B,L]),
        *[loft([(z,rx,ry),(z+.010,rx*1.06,ry*1.06),(z+.034,rx*1.04,ry*1.04),(z+.042,rx*.97,ry*.97)], None, 14, "metal", sq=2.35, pal=[L,B,L]) for z, rx, ry in ((.640,.170,.142),(.695,.200,.165))],
        stack([(-.20,.075),(-.13,.120),(0,.095),(.13,.120),(.20,.075),(.165,-.070),(0,-.175),(-.165,-.070)], [(1,-.01),(1,.018),(.90,.030),(.86,.024),(.08,.052)], [L,L,L,L,B,"6b768b"], "metal", (0,.180,.850), bend=1.5), stack([(0,.085),(.050,.020),(0,-.080),(-.050,.020)], [(1,0),(1,.012),(.4,.036)], ["fff"*2], HARD, (0,.226,.850)),
        loft([(.955,.150,.135),(.970,.190,.172),(1.050,.215,.195),(1.060,.195,.175)], None, 12, "metal", pal=[L,B,GO], sq=2.2)]
    # the sun of swords
    C = (0,-.205,.880); body += grp([lathe([(.150,0),(.165,.018),(.150,.045),(.060,.060),(0,.075)], color=lambda c, n: col(L) if n.z < .75 else col(B), sides=12, bevel=0, kind="metal"), lathe([(.085,.050),(.070,.078),(0,.085)], color="fff"*2, sides=12, bevel=0, kind=HARD)], C, (90,0,0))
    for i, a in enumerate((-62,-42,-21,0,21,42,62)):
        LN = (.45,.50,.55,.62,.55,.50,.45)[i]; w = .104
        s_ = great_sword(LN, w, B, L)+[bx((.130,.045,.036), (0,0,-.030), GO, bevel=.008, kind="metal"), *both(bx((.034,.050,.060), (.064,0,-.012), GD, bevel=.006, kind="metal")), tube([(0,0,-.16),(0,0,-.02)], .020, "4a3024", 6)]
        body += grp(grp(s_, (0,0,.215), (0,0,0)), (C[0],C[1]-.022*(i % 2),C[2]), (15,a,0))
    # helm: a tall pot with a pointed chin, two slits, the crown grown together with it
    head = [loft([(-.075,.045,(.125,.05)),(-.02,.100,(.150,.10)),(.060,.122,(.150,.125)),(.150,.122,(.142,.128)),(.215,.112,(.128,.118))], None, 10, "metal", sq=2.5, pal=[L,B,B,B]), bx((.026,.026,.215), (0,.142,-.040), L, (2,0,0), .006, 1, "metal"), bx((.225,.026,.026), (0,.132,.128), L, bevel=.006, kind="metal"), *both(bx((.088,.014,.030), (.055,.140,.092), "14161d", (0,-10,-8), 0), eye(.056,.146,.106,.070,.026,"glow_eye_red",8), *[bx((.014,.014,.050), (.045+.030*i,.142-.012*i,-.005), "14161d", (0,0,-10), 0) for i in range(2)]),
        loft([(.185,.124,(.142,.130)),(.192,.140,(.158,.146)),(.246,.150,(.168,.156)),(.254,.136,(.154,.142))], None, 12, "metal", sq=2.2, pal=[GD,GO,GD]), loft([(.245,.128,.136),(.300,.095,.100),(.325,.02,.02)], K_, 10, "metal")]
    for i in range(8):
        a = 90+45*i; c, q = math.cos(R_(a)), math.sin(R_(a)); h = .230 if i == 0 else .190 if i % 2 == 0 else .135; head.append(stack([(-.044,0),(.044,0),(.030,h*.42),(.040,h*.55),(0,h),(-.040,h*.55),(-.030,h*.42)], [(1,-.012),(1,.012)], [GD,GO,"ffe08a"], "metal", (.142*c,.158*q,.238), (-13,0,a-90)))
    head.append(stack([(0,.036),(.026,0),(0,-.036),(-.026,0)], [(1,0),(.4,.022)], ["fff"*2], HARD, (0,.166,.222)))
    N = (0,.020,1.030); head = grp(head, N, scale=1.12)
    def pauld():          # three square lames, each with a hot band under its rim
        g = []
        for k, (z, r_, h) in enumerate(((-.115,.158,.10),(-.045,.180,.10),(.030,.190,.115))):
            top = k == 2; g.append(loft([(z,r_*.94,r_*1.00),(z+.012,r_*1.06,r_*1.12),(z+.040,r_*1.05,r_*1.11),(z+.048,r_*.98,r_*1.04),(z+h,r_*(.62 if top else .80),r_*(.68 if top else .86)),*([(z+h+.028,r_*.20,r_*.24)] if top else [])], None, 8, "metal", sq=3.0, pal=[L,L,L,B,B])); g.append(loft([(z+.050,r_*1.00,r_*1.06),(z+.072,r_*.955,r_*1.015)], "fff"*2, 8, HARD, sq=3.0))
        return g+[place(lathe([(.040,0),(.034,.022),(0,.120)], color=RV, sides=6, bevel=0, kind="metal"), (.02,0,.150), (0,10,0))]
    P0, E0, H0 = (.315,0,.930), (.395,-.030,.690), (.400,.075,.485); hl = tuple(Vector(H0)-Vector(E0))
    up = lambda: grp(pauld(), (.010,0,.030), (0,17,0))+[tube([(0,0,0),(.040,-.010,-.11),(.080,-.030,-.24)], [.082,.090,.072], SK, 9)]
    def fo(): return [tube([(0,0,0),(.002,.045,-.09),(.005,.105,-.205)], [.074,.080,.056], SK, 9), loft([(-.200,.068,.068),(-.188,.080,.080),(-.060,.100,.100),(-.038,.112,.112),(-.024,.095,.095)], None, 8, "metal", rot=(26,0,0), pal=[L,B,B,L]), loft([(-.150,.087,.087),(-.128,.092,.092)], "fff"*2, 8, HARD, rot=(26,0,0)), spike((.0,-.04,.0),(.015,-.165,.045),.050,L,6,"metal")]
    q0, q1 = up(), fo()+grp(fist(.090, B, (0,0,0), kind="metal", dark=K_), hl); armR = grp([copy(o) for o in q0], P0); armL = grp([mir(o) for o in q0], (-P0[0],P0[1],P0[2])); foreR = grp([copy(o) for o in q1], E0); foreL = grp([mir(o) for o in q1], (-E0[0],E0[1],E0[2])); [bpy.data.objects.remove(o) for o in q0+q1]
    GP = (H0[0],H0[1],H0[2]-.055); LB = 1.02
    sw = grp(great_sword(LB, .175, B, L), (0,0,.105))+[bx((.330,.062,.055), (0,0,.075), GO, bevel=.012, kind="metal"), *both(spike((.150,0,.100),(.215,0,.190),.034,GO,5,"metal")), tube([(0,0,-.17),(0,0,.08)], .028, "4a3024", 7), lathe([(.030,0),(.054,.028),(.030,.060)], (0,0,-.225), GO, 8, bevel=0, kind="metal")]; sw = grp(sw, GP, (0,0,90))
    def cp(z0, z1, w0, w1, y0, y1, f0, f1, hem):
        return sheet(lambda u, v: ((u-.5)*(w0+(w1-w0)*v), y0+(y1-y0)*v+.05*(2*u-1)**2+(f0+(f1-f0)*v)*(-1)**round(u*8), z0+(z1-z0)*v), 8, 4, .018, lambda u, v: GO if hem and v > .8 else (CR if int(u*8) % 2 else CD), CI)
    c1 = cp(.955,.50,.40,.50,-.235,-.300,.008,.020,False); c2 = cp(.506,.050,.499,.60,-.299,-.440,.020,.028,True)
    th, sh, ft = steel_legs(B, L, K_, SK); lift = lambda l, k, dz: grp([place(o, scale=k) for o in l], (0,0,dz))
    th = [tube([(0,0,.04),(.004,.010,-.10),(.004,.014,-.215)], [.100,.098,.076], SK, 8)]; th = grp(th, (.105,0,.480))
    sh = [loft([(-.205,.060,.066,0,-.01),(-.190,.074,.080,0,-.01),(-.07,.088,.094,0,.0),(-.01,.080,.086,0,.004),(.015,.06,.065,0,.004)], None, 8, "metal", pal=[L,B,B,L]), stack([(-.064,.02),(0,.09),(.064,.02),(.056,-.04),(0,-.08),(-.056,-.04)], [(1,0),(1,.022),(.5,.048)], [B,L,L,L], "metal", (0,.066,.012), bend=3), loft([(-.150,.082,.088),(-.128,.084,.090)], "fff"*2, 8, HARD)]; sh = grp(sh, (.110,.018,.265))
    ft = [loft([(-.090,.055,.056,0,.056),(-.03,.074,.068,0,.068),(.05,.086,.060,0,.060),(.12,.076,.045,0,.045),(.190,.030,.020,0,.020)], None, 8, "metal", "y", sq=3, pal=[B,B,B,L]), bx((.165,.032,.062), (0,.055,.06), L, (-14,0,0), .01, (.7,1), "metal"), bx((.146,.026,.046), (0,.108,.044), K_, (-18,0,0), .008, (.7,1), "metal")]; ft = grp(ft, (.110,0,0), (0,0,-9))
    Rig.most = 16; S = 2.67; m = lambda p: (-p[0],p[1],p[2])
    r = Rig(S, {"Hips": (join(hips,"Hips"), None, (0,0,.56)), "Body": (join(body,"Body"), "Hips", (0,0,.61)), "Head": (join(head,"Head"), "Body", (0,.015,1.010)), "ArmR": (join(armR,"ArmR"), "Body", P0), "ForeR": (join(foreR,"ForeR"), "ArmR", E0), "Sword": (join(sw,"Sword"), "ForeR", GP), "ArmL": (join(armL,"ArmL"), "Body", m(P0)), "ForeL": (join(foreL,"ForeL"), "ArmL", m(E0)), "CapeU": (join([c1],"CapeU"), "Body", (0,-.230,.955)), "CapeL": (join([c2],"CapeL"), "CapeU", (0,-.300,.505)), **legset(th, sh, ft, (.105,0,.480), (.110,.018,.265), (.110,-.01,.080))}, ball=.180, heel=.09)
    r.hp = {"R": Vector(H0), "L": Vector(m(H0))}; pR = (1,-.8,-.2)
    T, Dd, s = 1.8, .52, .64; c, n = math.cos, math.sin; DR = (118,0,-9)
    def wk(t):          # a slow procession: chest out, one fist swings, the sword draws its line in the road
        p = (t/T) % 1; b = -c(2*W2*(p-.08))
        return {"Hips": {"loc": (.024*n(W2*(p-.02)), 0, -.026+.014*b), "rot": (0,-3*n(W2*p),6*c(W2*p))}, "Body": {"rot": (-2+1.5*c(2*W2*(p-.12)), 3*n(W2*(p-.04)), -11*c(W2*(p-.03)))}, "Head": {"rot": (-2-1.8*c(2*W2*(p-.2)), 0, 6*c(W2*(p-.05)))},
            "hands": {"R": ((.440,-.055-.020*c(W2*p),.560+.012*b), pR)}, "fix": {"Sword": (DR[0]+1.5*c(2*W2*(p-.1)), 0, DR[2]+3*n(W2*p))}, "ArmL": {"rot": (4+20*c(W2*(p-.06)), 5, 0)}, "ForeL": {"rot": (22+10*c(W2*(p-.13)), 0, 0)},
            "CapeU": {"rot": (-4-3*c(2*W2*(p-.25)), 0, 4*c(W2*(p-.2)))}, "CapeL": {"rot": (-7-5*c(2*W2*(p-.36)), 0, 3*c(W2*(p-.3)))}, "feet": {k: step(p+o, s, Dd, .070, 14, -26) for k, o in (("R",0),("L",.5))}}
    r.bake("walk", T, wk); print("NOTE iron_king walk speed %.2f" % (Dd*S/T)); I = wk(0); hR = I["hands"]["R"][0]; fS = I["fix"]["Sword"]; fR, fL = I["feet"]["R"], I["feet"]["L"]
    def idle(t):
        p = t/3.0; b = n(W2*p); q = n(W2*p-.8)
        return {"Hips": {"loc": (0,0,-.016+.003*b)}, "Body": {"rot": (1.0*b, 0, 1.5*q)}, "Head": {"rot": (-2-1*q, 0, K(t,(0,0),(.6,0),(1.0,18),(1.6,18),(2.1,-16),(2.6,-16),(3.0,0)))}, "hands": {"R": ((.440,-.055,.562), pR)}, "fix": {"Sword": DR}, "ArmL": {"rot": (8+2*q, 7, 0)}, "ForeL": {"rot": (28+2*b, 0, 0)}, "CapeU": {"rot": (-3-1.5*q, 0, 0)}, "CapeL": {"rot": (-4-2.5*n(W2*p-1.6), 0, 0)}, "feet": {"R": (.01,-.05,0,0,-6), "L": (-.01,.05,0,0,6)}}
    r.bake("idle", 3.0, idle)
    def atk(t):          # the sword comes up behind the sun, stands there, and falls before his feet
        g = lambda k, *ks: K(t, (0,I[k]["rot"]), *ks, (.8,I[k]["rot"]))
        return {"Hips": {"loc": K(t, (0,I["Hips"]["loc"]),(.25,(0,-.05,-.01)),(.4,(0,.10,-.060),"i"),(.56,(0,.10,-.066)),(.8,I["Hips"]["loc"])), "rot": g("Hips",(.25,(4,0,-12)),(.4,(-8,0,10),"i"),(.56,(-9,0,10)))}, "Body": {"rot": g("Body",(.25,(12,0,-18)),(.30,(13,0,-18)),(.4,(-26,0,14),"i"),(.46,(-23,0,14),"o"),(.56,(-26,0,14)))}, "Head": {"rot": g("Head",(.25,(-8,0,18)),(.4,(18,0,-14),"i"),(.56,(20,0,-14)))},
            "hands": {"R": (K(t, (0,hR),(.13,(.52,-.05,.80)),(.25,(.34,.06,1.34)),(.30,(.32,.04,1.36)),(.4,(.12,.62,.46),"i"),(.56,(.12,.62,.42)),(.68,(.42,.34,.55)),(.8,hR)), pR)}, "fix": {"Sword": K(t, (0,fS),(.13,(78,0,-12)),(.25,(34,0,-4)),(.30,(38,0,-4)),(.4,(-102,0,4),"i"),(.45,(-97,0,4),"o"),(.56,(-101,0,4)),(.68,(-20,30,-6)),(.8,fS))},
            "ArmL": {"rot": g("ArmL",(.25,(48,20,0)),(.4,(-30,22,0),"i"),(.56,(-32,22,0)))}, "ForeL": {"rot": g("ForeL",(.25,(60,0,0)),(.4,(24,0,0),"i"))}, "CapeU": {"rot": g("CapeU",(.25,(4,0,0)),(.46,(-9,0,0),"o"),(.6,(-3,0,0)))}, "CapeL": {"rot": g("CapeL",(.25,(6,0,0)),(.48,(-20,0,0),"o"),(.62,(-6,0,0)))},
            "feet": {"R": K(t, (0,fR),(.22,(.02,.06,0,-6)),(.31,(.02,.14,.05,-8)),(.39,(.02,.20,0,4),"i"),(.42,(.02,.20,0,0)),(.6,(.02,.20,0,0)),(.7,(.01,.24,.03,-4)),(.8,fR)), "L": K(t, (0,fL),(.25,(-.02,-.10,0,-10)),(.4,(-.02,-.10,0,-26),"i"),(.56,(-.02,-.10,0,-26)),(.8,fL))}}
    r.bake("attack", .8, atk)
    def dth(t):          # the knees break, the sword drops, he goes over on his face and the swords on his back stand like a fence
        g = lambda k, *ks: {"rot": K(t, (0,I[k]["rot"]), *ks)}
        P = {"Hips": {"loc": K(t, (0,I["Hips"]["loc"]),(.16,(0,-.06,-.01),"o"),(.42,(.0,.03,-.24),"i"),(.68,(.0,.18,-.40),"i"),(.75,(.0,.19,-.37),"o"),(.84,(.0,.19,-.40),"i")), **g("Hips",(.16,(10,0,-8),"o"),(.42,(-8,4,6)),(.68,(-76,4,8),"i"),(.75,(-72,4,8),"o"),(.84,(-78,4,8),"i"))}, "Body": g("Body",(.16,(12,0,-10),"o"),(.42,(-10,-3,6)),(.68,(-6,-3,4),"i"),(.84,(-6,-3,4))), "Head": g("Head",(.16,(18,0,8),"o"),(.42,(-20,0,-6)),(.68,(22,12,-16),"i"),(.84,(18,16,-22))),
            "ArmL": g("ArmL",(.18,(20,40,0),"o"),(.42,(40,30,0)),(.68,(120,30,0),"i"),(.84,(124,34,0))), "ForeL": g("ForeL",(.42,(30,0,0)),(.68,(20,0,0))), "ArmR": {"rot": K(t, (0,(0,0,0)),(.18,(20,-50,0),"o"),(.42,(30,-40,0)),(.68,(90,-50,0),"i"),(.84,(94,-54,0)))}, "CapeU": g("CapeU",(.42,(-8,0,0)),(.72,(12,0,0),"i"),(.84,(15,0,0))), "CapeL": g("CapeL",(.42,(-18,0,0)),(.74,(10,0,0),"i"),(.84,(14,0,0))),
            "settle": (["Hips","Body","Head"], {"ArmR": ["ForeR"], "ArmL": ["ForeL"]}), "world": {"Sword": (K(t, (0,(hR[0],hR[1],hR[2]-.05)),(.18,(.52,.0,.60),"o"),(.48,(.62,.0,.05),"i"),(.55,(.63,.0,.12),"o"),(.64,(.64,.0,.05),"i")), K(t, (0,fS),(.18,(100,10,-20)),(.48,(90,80,-30),"i"),(.64,(90,90,-34))))},
            "feet": {"R": K(t, (0,fR),(.42,(.02,-.10,0,-44)),(.68,(.03,-.38,0,-86),"i"),(.84,(.03,-.40,0,-88))), "L": K(t, (0,fL),(.42,(-.03,-.12,0,-40)),(.68,(-.05,-.36,.0,-84),"i"),(.84,(-.05,-.38,.0,-86)))}}
        if t < .02: P.pop("world"); P.pop("ArmR"); P["hands"] = I["hands"]; P["fix"] = I["fix"]
        return P
    r.bake("death", .9, dth)
    finish("iron_king", 3.4, [("walk",T),("attack",.8),("death",.9),("idle",3.0)], (.02,.10,2.2), 1.5, gap=4.0)
if __name__ == "__main__": iron_king()
