"""Mini boss: the Drowned King. He has no legs: he rides a wave that never breaks.   python art/build.py drowned_king.py [--look] [--film] [--out=folder]
Rules of units.py (rig, +Y is the front, his right hand is +X); a blow lands at 0.4 s of "attack", death lasts 1.2 s; "shake" = he sounds the conch and the newtlings come (scripts/boss/drowned_king.gd).
Known from above by the red coral crown, wide as antlers, the anchor he carries for a sceptre, and the swirl of white water under him."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units2 import *
import units
OUT = next((a[6:] for a in ARGS if a.startswith("--out=")), None)
if OUT: units.SHOTS = OUT
SK, SKD, SKL = "8fc4b4", "4d8580", "c3e3cf"; CO, COL, COD = "f0573f", "ff9a78", "b8332d"; WI, WID, WIL = "7c2347", "4b1531", "b4476a"; VE, VEL = "4f8f7c", "9ad1b4"; GO, GD = "f0bd3c", "a9761f"; KE, KEL = "3f7a3a", "86b84a"; W0, W1_, W2_, FO = "0f5f86", "1f93ad", "6fd6da", "f2fbfb"; BA, BAD = "efe4c8", "b9a988"; IR, IRL = "4b5a66", "93a7b0"
def branch(p, d, l, r, seed, n=3, forks=2):
    """One arm of coral: bends upward, forks, thick blunt tips that catch the light."""
    R = random.Random(seed); p = Vector(p); d = Vector(d).normalized(); P = [p]
    for i in range(n): d = (d+Vector((0,0,.34))).normalized(); P.append(P[-1]+d*l/n)
    c = lambda q, k: mix(CO, COL, .75) if k.z > .45 else mix(CO, COD, .55) if k.z < -.2 else col(CO)
    out = [tube(P, [r*(1-.42*i/n) for i in range(n+1)], c, 6)]
    for k in range(forks):
        a = P[1+k % (n-1)]; s = Vector((R.uniform(-1,1), R.uniform(-1,1), R.uniform(.5,1.1))).normalized(); e = a+(s+d*.4).normalized()*l*R.uniform(.34,.48); out.append(tube([a, a.lerp(e,.55)+Vector((0,0,-.012)), e], [r*.62, r*.56, r*.42], c, 5))
    return out
def drowned_king():
    reset()
    # the wave: five ribs of water wind up and round him; a fifth of a turn brings it back to itself, so it can turn for ever
    N, H = 40, 11; prof = [(0,.455),(.03,.47),(.08,.43),(.15,.365),(.23,.315),(.32,.280),(.41,.262),(.50,.262),(.57,.285),(.62,.315),(.64,.285),(.62,.20)]
    bm = bmesh.new(); lay = bm.faces.layers.int.new("c"); rings = []; pal = [W0, W1_, W2_, FO, mix(W1_,W2_,.5)]
    for k, (z, rr) in enumerate(prof):
        ring_ = []
        for i in range(N):
            a = W2*i/N+2.1*z; q = math.cos(5*(a-2.1*z)); crest = max(0, q)**2; r_ = rr*(1+.10*q*(1 if k < 10 else .3)); ring_.append(bm.verts.new((r_*math.cos(a), r_*math.sin(a), max(0, z+(.055*crest if 1 < k < 10 else 0)))))
        rings.append(ring_)
    for k, (a, b) in enumerate(zip(rings, rings[1:])):
        for i in range(N):
            j = (i+1) % N; q = math.cos(5*W2*(i+.5)/N); s = math.sin(5*W2*(i+.5)/N);          # (the corners turn with the ribs, so the colours run in clean bands)
            bm.faces.new((a[i],a[j],b[j],b[i]))[lay] = 3 if k == 0 or k >= 8 and q > .3 or i % 8 == 0 and k > 1 else 2 if i % 8 == 7 or k == 1 else (2,4,1,0,0,1,4,2)[i % 8]
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])[lay] = 1; bmesh.ops.recalc_face_normals(bm, faces=bm.faces); wave = [mk(bm, None, "vc", 0, pal)]
    for i in range(5):          # where each rib meets the ground it curls over in foam
        a = 72*i; wave += [place(tube([(.40,-.10,.02),(.47,.0,.075),(.47,.11,.115),(.41,.19,.10),(.37,.20,.055)], [.03,.060,.060,.042,0], lambda c, n: col(FO) if n.z > .15 else col(W2_), 7), rot=(0,0,a)), ball(.052, (.50*math.cos(R_(a+34)),.50*math.sin(R_(a+34)),.03), FO, (1.2,1.2,.7), 1), ball(.034, (.545*math.cos(R_(a+50)),.545*math.sin(R_(a+50)),.02), FO, (1,1,.7), 1)]
    # what follows him: two long tongues of water, low on the ground
    def tongue(x, l, w, k):
        """a flat swell that rolls out behind him, foam along its back"""
        f = lambda u, v: Vector((x*(1+.9*v)+(u-.5)*w*(1-.55*v*v)+.05*math.sin(5*v+k), -.24-l*v+(.06*(1-(2*u-1)**2) if v > .99 else 0)*-1, .015+(.15*(1-v)**.8+.045*math.sin(v*9+k)*(1-v))*(1-(2*u-1)**4)))
        return sheet(f, 6, 7, .02, lambda u, v: FO if abs(u-.5) > .36 or v > .88 else W2_ if abs(u-.5) > .2 else W1_)
    trail = [tongue(-.22, .62, .26, 1), tongue(.22, .62, .26, 3), tongue(0, .86, .30, 0)]
    # a king's chest that lay on the sea bed: verdigris plate, a gilt collar, barnacles
    body = [loft([(.52,.17,.135),(.60,.19,(.155,.14)),(.70,.205,(.175,.145)),(.82,.255,(.200,.165),0,.004),(.94,.300,(.205,.180)),(1.03,.305,(.180,.180)),(1.10,.23,.15),(1.15,.12,.11)], None, 14, sq=2.25, pal=[WID,VE,VE,VE,VE,VE,SK]),
        loft([(.625,.206,(.178,.158)),(.633,.222,(.194,.172)),(.705,.226,(.200,.172)),(.713,.210,(.182,.160))], None, 14, "metal", pal=[GD,GO,GD]), stack(hexo(.062), [(1,-.01),(1,.018),(.7,.030),(.55,.022)], [GO,GO,GO,CO,COL], "metal", (0,.190,.668)),
        *[loft([(z,.10+.02*i,.03,0,.150+.013*i),(z+.035,.13+.02*i,.045,0,.155+.013*i),(z+.075,.12+.02*i,.03,0,.152+.013*i)], VEL, 8, sq=2.4) for i, z in enumerate((.745,.835))],
        loft([(1.035,.300,(.196,.186)),(1.045,.318,(.214,.200)),(1.085,.285,(.200,.182)),(1.095,.255,(.17,.16))], None, 14, "metal", sq=2.2, pal=[GD,GO,GD]), tube([(0,0,1.11),(0,.05,1.20)], [.105,.088], SKD, 8),
        *[lathe([(r,0),(r*.7,r*.7),(r*.35,r*.95),(r*.2,r*.6),(0,r*.6)], p, c, 7, q, 0) for r, p, q, c in ((.055,(-.17,.165,.91),(-70,0,30),BA),(.036,(-.225,.13,.85),(-70,0,50),BAD),(.034,(-.11,.195,.86),(-75,0,10),BAD),(.04,(.20,.14,.79),(-75,0,-40),BA))]]
    # the royal coat of wine red, torn at the hem, a fringe of weed on its shoulders
    rn = random.Random(4)
    cape = [skirt(1.12,.30,.235,.50,16,5,.05,.055,WI,WID,a0=172,a1=368,sy=.92,seed=7,thick=.026,bow=1.3,trim=GO), skirt(1.13,.84,.250,.365,14,2,.035,.06,WIL,WID,a0=176,a1=364,sy=.86,seed=9,thick=.026,bow=.9,trim=GO)]
    for a in range(182,362,18): l = rn.uniform(.24,.42); a_ = R_(a); cape.append(tube([(.25*math.cos(a_),.21*math.sin(a_),1.135),(.335*math.cos(a_),.29*math.sin(a_),1.05),(.375*math.cos(a_),.33*math.sin(a_),1.05-l*.6),(.38*math.cos(a_+.1),.35*math.sin(a_+.1),1.05-l)], [.026,.036,.030,0], KE if (a//18) % 2 else KEL, 5))
    cape += [place(q, (.10,-.420,.62), (100,0,12), 1.0) for q in [stack([((.13 if i % 2 == 0 else .055)*math.cos(R_(36*i+18)),(.13 if i % 2 == 0 else .055)*math.sin(R_(36*i+18))) for i in range(10)], [(1,-.012),(1,.010),(.3,.034)], [CO,CO,COL,COL], rot=(90,0,0))]]
    # the drowned face, a beard of weed, and the crown the reef has built on his gold one
    head = [loft([(-.05,.08,(.095,.07),0,.01),(-.02,.118,(.145,.085),0,.01),(.035,.126,(.146,.10),0,.006),(.085,.116,(.122,.115)),(.135,.108,(.108,.122)),(.185,.10,(.10,.116)),(.225,.07,.075),(.24,.02,.02)], SK, 12, sq=2.3), tube([(0,.10,.14),(0,.152,.095),(0,.158,.07)], [.022,.032,.022], SKD, 6), bx((.17,.05,.035), (0,.118,-.004), KE, bevel=.012),
        *both(bx((.090,.055,.034), (.050,.094,.128), SKD, (4,-14,-14), .010, (.9,.7)), eye(.050,.112,.110,.062,.036,"glow_frost",20), stack([(0,-.05),(.09,-.075),(.19,-.03),(.12,.0),(.20,.055),(.10,.045),(.0,.05)], [(1,-.012),(1,.008)], [CO,COD,CO], loc=(.105,-.01,.08), rot=(0,-10,-32)))]
    for i, x in enumerate((-.115,-.075,-.035,.005,.045,.085,.12)): l = .30-.9*abs(x)+.03*(i % 2); head.append(tube([(x,.105,.03),(x*1.25,.165,-.05),(x*1.2+.012*(-1)**i,.17,-.05-l*.55),(x*.8,.15-.02*(i%2),-.05-l)], [.026,.036,.030,0], (KE, KEL)[i % 2], 5))
    head += [tube([(sx*.02,.150,.052),(sx*.09,.155,.030),(sx*.165,.11,-.03),(sx*.185,.09,-.12)], [.018,.030,.024,0], KEL, 5) for sx in (-1,1)]
    head += [loft([(.160,.116,.128),(.166,.134,.146),(.222,.140,.152),(.228,.122,.134)], None, 12, "metal", pal=[GD,GO,GD])]+[stack([(0,.03),(.022,0),(0,-.03),(-.022,0)], [(1,0),(.5,.016)], [COL,COL,"fff0e0"], loc=(.140*math.cos(R_(a)),.152*math.sin(R_(a)),.194), rot=(0,0,a-90)) for a in (90,50,130)]
    for i, (a, up, l, r_) in enumerate(((18,.55,.44,.050),(162,.55,.44,.050),(58,1.5,.28,.040),(122,1.5,.28,.040),(-28,.7,.34,.044),(208,.7,.34,.044),(-90,1.3,.32,.044),(90,2.6,.24,.036))): c, s = math.cos(R_(a)), math.sin(R_(a)); head += branch((.115*c,.125*s,.215), (c,s*.8,up), l, r_, 20+i, 3, 3 if l > .4 else 2)
    head = grp(head, (0,.075,1.185), (2,0,0), 1.28)
    P0, E0 = (.315,0,1.03), (.400,-.02,.815); H0 = (0,.062,-.235)
    def up_(): return [tube([(0,0,.03),(.045,-.01,-.09),(.085,-.02,-.215)], [.105,.100,.075], SK, 9), dome(.150,.115,VE,10,GO,th=.03), *[lathe([(r,0),(r*.7,r*.7),(r*.35,r*.95),(0,r*.6)], p, BA, 7, q, 0) for r, p, q in ((.042,(.05,.07,.085),(-40,30,0)),(.03,(.10,.03,.075),(0,50,0)),(.028,(.0,.11,.055),(-70,0,0)))]]
    def fo(): return [tube([(0,0,0),(.004,.026,-.08),(.003,.056,-.18)], [.074,.082,.060], SK, 9), loft([(-.165,.070,.070),(-.158,.080,.080),(-.060,.100,.100),(-.052,.088,.088)], None, 9, "metal", loc=(.004,.012,0), rot=(18,0,0), pal=[GO,VE,GO]), stack([(-.02,.09),(.16,.0),(.10,-.03),(.13,-.10),(-.01,-.09)], [(1,-.010),(1,.010)], [CO], loc=(.075,-.02,-.08), rot=(0,14,-20))]
    # the anchor: its flukes high over him, a rope round the shank, reef on its iron
    an = [loft([(-.60,.030,.030),(-.55,.040,.040),(.62,.048,.048),(.66,.040,.040)], None, 8, "metal", axis="y", pal=[IR]*3), loop((0,-.66,0), .075, .075, .020, IRL, 10, 5, (90,0,0), "metal"), tube([(-.21,-.46,0),(0,-.46,0),(.21,-.46,0)], [.030,.038,.030], "8a6a44", 7), *both(ball(.045, (.215,-.46,0), "8a6a44", detail=1)),
        *both(tube([(0,.66,0),(.12,.64,0),(.23,.55,0),(.29,.41,0)], [.058,.062,.052,.040], lambda c, n: col(IRL) if n.y > .55 else col(IR), 7, "metal"), stack([(0,.17),(.115,-.06),(.03,-.035),(-.03,-.035),(-.115,-.06)], [(1,-.018),(1,.018),(.5,.040)], [IR,IRL,IRL,IRL], "metal", (.300,.38,0), (90,-28,0))), spike((0,.64,0),(0,.82,0),.055,IRL,6,"metal"),
        *[loft([(.12+.045*k,.050,.050),(.14+.045*k,.072,.072),(.16+.045*k,.050,.050)], "d8c39a", 8, axis="y") for k in range(4)], tube([(.05,.22,-.02),(.10,.18,-.06),(.09,.06,-.08),(.12,-.06,-.07)], [.020,.020,.018,.022], "d8c39a", 5), *[lathe([(r,0),(r*.7,r*.7),(r*.35,r*.95),(0,r*.6)], p, BA, 7, q, 0) for r, p, q in ((.05,(.16,.62,.05),(0,0,0)),(.036,(.23,.57,.045),(0,0,0)),(.045,(-.05,.52,.035),(0,-40,0)))], *branch((-.14,.63,.03), (-.2,.4,.6), .20, .028, 71, 3, 2), *[tube([(x,.60,-.04),(x*1.1,.50,-.10),(x*1.05,.38,-.08)], [.022,.026,0], KE, 5) for x in (-.20,.10)]]
    foreR = grp(fo()+grp(fist(.092, SK, dark=SKD)+an, H0, (0,0,0)), E0); armR = grp(up_(), P0)
    # the conch, as long as his forearm
    co = []; R0 = Vector((0,.0,0))
    for k in range(5): r_ = .125*(.70**k); co.append(loft([(-.5*r_,r_*.62,r_*.62),(-.1*r_,r_*1.05,r_*1.05),(.35*r_,r_*.92,r_*.92),(.95*r_,r_*.55,r_*.55)], (BA, "f0c9a0")[k % 2], 9, loc=(0,0,.17*(1-.68**k)*1.9), rot=(0,0,20*k)))
    co += [stack([(-.05,-.17),(.06,-.19),(.13,-.02),(.10,.12),(-.02,.10)], [(1,-.03),(1.0,.02),(.72,.045),(.55,.015)], [BA,BA,"ffd9c0","ff9d86","d9604f"], loc=(.055,.055,-.03), rot=(0,0,-35)), *[spike((.10*math.cos(a),.10*math.sin(a),.03),(.19*math.cos(a),.19*math.sin(a),.07),.03,BA,5) for a in (2.2,3.2,4.2)]]
    left = up_(); foreL = fo()+grp([bx((.10,.12,.10), (0,0,-.03), SK, bevel=.025), *[tube([(-.03+.0*i,-.05+.034*i,-.06),(-.07,-.055+.036*i,-.10),(-.10,-.05+.036*i,-.04)], [.022,.022,.016], SK if i % 2 else SKD, 5) for i in range(4)]]+grp(co, (-.09,0,-.06), (80,0,0), 1.1), (0,.066,-.205), (0,0,0))
    armL = grp([mir(o) for o in left], (-P0[0],0,P0[2])); foL = grp([mir(o) for o in foreL], (-E0[0],E0[1],E0[2]))
    S = 1.80
    r = Rig(S, {"Body": (join(body,"Body"), None, (0,0,.56)), "Head": (join(head,"Head"), "Body", (0,.05,1.16)), "Cape": (join(cape,"Cape"), "Body", (0,-.10,1.10)), "ArmR": (join(armR,"ArmR"), "Body", P0), "ForeR": (join(foreR,"ForeR"), "ArmR", E0), "ArmL": (join(armL,"ArmL"), "Body", (-P0[0],0,P0[2])), "ForeL": (join(foL,"ForeL"), "ArmL", (-E0[0],E0[1],E0[2])), "Wave": (join(wave,"Wave"), None, (0,0,0)), "Trail": (join(trail,"Trail"), None, (0,-.24,.10))}, legs="")
    A0, F0, B0, G0 = (16,-17,0), (74,0,0), (18,14,0), (58,0,24); T = 2.0
    def ride(t, go=1.0):
        p = t/T; q = lambda d, k=1: math.sin(k*W2*p-d)
        return {"Wave": {"rot": (0,0,144*p*1.0), "scale": (1+.02*q(0,2),1+.02*q(0,2),1+.045*q(1.2,2))}, "Trail": {"rot": (1.5*q(.5), 0, 9*q(.8)*(.5+.5*go)), "scale": (1,.35+.65*go+.05*q(0,2),1)}, "Body": {"loc": (.018*q(0),0,.028*q(.9,2)), "rot": (-9*go-2+1.8*q(.4,2), 3*q(0), 5*q(.5))}, "Head": {"rot": (7*go-2*q(.9,2), -2*q(.3), -6*q(.8))}, "Cape": {"rot": (-13*go-3+5*q(1.6,2), 2*q(.8), 3*q(1.2))},
            "ArmR": {"rot": (A0[0]+3*q(.7), A0[1], A0[2])}, "ForeR": {"rot": (F0[0]+9*go-3*q(.9), 0, 0)}, "ArmL": {"rot": (B0[0]+6*q(1.1), B0[1]+3*q(.4), 0)}, "ForeL": {"rot": (G0[0]+5*q(1.6), G0[1], G0[2])}}
    r.bake("walk", T, ride); r.bake("idle", T, lambda t: ride(t, 0.0)); I = ride(0); g = lambda t, L, n, *ks, end=True: {"rot": K(t, (0,I[n]["rot"]), *ks, *([(L,I[n]["rot"])] if end else []))}
    def turn_(t): return (0,0,144*t/T)
    def atk(t):          # the wave rears up under him, the anchor comes down before it
        k = lambda n, *ks: g(t, .8, n, *ks)
        return {"Wave": {"rot": turn_(t*2.5*.8/.8*1.0), "scale": K(t, (0,(1,1,1)),(.27,(.88,.88,1.28)),(.4,(1.12,1.12,.74),"i"),(.55,(1.10,1.10,.78)),(.8,(1,1,1)))}, "Trail": {"rot": (0,0,0)}, "Body": {"loc": K(t,(0,I["Body"]["loc"]),(.27,(0,-.09,.17)),(.4,(0,.12,-.15),"i"),(.55,(0,.12,-.14)),(.8,I["Body"]["loc"])), **k("Body",(.27,(16,0,-14)),(.4,(-30,0,9),"i"),(.55,(-31,0,9)))}, "Head": k("Head",(.27,(-6,0,10)),(.4,(20,0,-6),"i"),(.55,(22,0,-6))), "Cape": k("Cape",(.27,(-2,0,0)),(.42,(-34,0,0),"o"),(.6,(-16,0,0))),
            "ArmR": k("ArmR",(.27,(128,-14,0)),(.31,(132,-14,0)),(.4,(52,0,6),"i"),(.55,(50,0,6))), "ForeR": k("ForeR",(.27,(52,0,0)),(.31,(50,0,0)),(.4,(18,0,0),"i"),(.55,(20,0,0))), "ArmL": k("ArmL",(.27,(34,26,0)),(.4,(-20,30,0),"i"),(.55,(-22,30,0))), "ForeL": k("ForeL",(.27,(50,0,24)),(.4,(30,0,24)))}
    r.bake("attack", .8, atk)
    def call(t):          # the conch goes to his mouth, he leans back and blows
        k = lambda n, *ks: g(t, 1.8, n, *ks); q = math.sin(t*22)*(1.2 if .5 < t < 1.3 else 0)
        return {"Wave": {"rot": turn_(t), "scale": K(t, (0,(1,1,1)),(.5,(1.05,1.05,1.06)),(1.3,(1.10,1.10,.98)),(1.8,(1,1,1)))}, "Trail": {"rot": (0,0,0)}, "Body": {"loc": K(t,(0,I["Body"]["loc"]),(.5,(0,-.03,.05)),(1.3,(0,-.03,.05)),(1.8,I["Body"]["loc"])), **k("Body",(.45,(13,0,12)),(1.3,(17,0,10)))}, "Head": k("Head",(.45,(14,0,10+q)),(1.3,(16,0,10+q))), "Cape": k("Cape",(.45,(-14,0,0)),(1.3,(-20,0,0))), "ArmR": k("ArmR",(.45,(24,-24,0)),(1.3,(26,-26,0))), "ForeR": k("ForeR",(.45,(56,0,0)),(1.3,(54,0,0))), "ArmL": k("ArmL",(.45,(84,10,0)),(1.3,(88,10,0))), "ForeL": k("ForeL",(.45,(84,0,46)),(1.3,(84,0,46)))}
    r.bake("shake", 1.8, call)
    def dth(t):          # the wave runs out from under him; what is left is a coat, a crown and an anchor in a puddle
        k = lambda n, *ks: g(t, 0, n, *ks, end=False)
        return {"Wave": {"rot": turn_(t*2), "scale": K(t, (0,(1,1,1)),(.25,(.85,.85,1.25)),(.75,(1.35,1.35,.16),"i"),(1.2,(1.75,1.75,.03),"o"))}, "Trail": {"rot": (0,0,0), "scale": K(t,(0,(1,1,1)),(.75,(1.5,.5,.3)),(1.2,(1.6,.2,.05)))}, "Body": {"loc": K(t,(0,I["Body"]["loc"]),(.25,(0,-.05,.12),"o"),(.78,(0,.10,-.50),"i"),(1.2,(0,.12,-.52))), **k("Body",(.25,(18,0,-8),"o"),(.78,(-62,6,14),"i"),(1.2,(-68,6,16)))}, "Head": k("Head",(.25,(22,0,14),"o"),(.78,(20,0,-20),"i"),(1.2,(26,0,-26))), "Cape": k("Cape",(.25,(-26,0,0)),(.78,(-4,0,0),"i"),(1.2,(4,0,0))),
            "ArmR": k("ArmR",(.25,(70,-30,0),"o"),(.78,(120,-30,0),"i"),(1.2,(130,-30,0))), "ForeR": k("ForeR",(.25,(70,0,0)),(.78,(20,0,-50),"i"),(1.2,(14,0,-60))), "ArmL": k("ArmL",(.25,(60,40,0),"o"),(.78,(40,40,0),"i"),(1.2,(30,46,0))), "ForeL": k("ForeL",(.78,(30,0,24)),(1.2,(20,0,24))), "settle": (["Body","Head"], {"ArmR": ["ForeR"], "ArmL": ["ForeL"]})}
    r.bake("death", 1.2, dth)
    finish("drowned_king", 3.1, [("walk",T),("attack",.8),("shake",1.8),("idle",T),("death",1.2)], (.02,.24,2.5), 1.6, gap=3.9)
if __name__ == "__main__": drowned_king()
