"""The Night Mother, third of the big bads of night 50: a crone in a midnight shawl who is a spider from the hips down, in plates of old silver, her brood in white sacs on her back.   python art/build.py night_mother.py [--only=mother,spiderling,brood_sac] [--look] [--film=walk]
Clips beside those all three have (art/beasts.py): spin = she throws a web, lay = she sets a sac down.
Nodes the game takes hold of (scripts/boss/night_mother.gd): Sac1 to Sac5 on her back (each one she lays is gone from there), Shell = the plates over her belly, they break away in the last phase, Hand = where the thread comes from, Tail = where a sac comes from."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beasts import *
CH, CL, CD = "54405e", "7d6488", "33263c"; SI, SL, SD = "8f93ae", "d3d8ea", "5a5d78"; BL, BD, BI = "33467c", "232f59", "151a33"; SK, SKD = "d2c3ae", "a08d80"; WH, WS = "f0eee8", "c3c0cc"; HR = "d9d6de"; VO = "17111f"
def chitin(c, n): k = noise.noise(c*2.1); return mix(mix(CH, CD, max(0, -n.z*.8)), CL, max(0, min(1, n.z*.55+k*.5)))
def sac(r=.30, seed=1, glow=True):
    """a brood in silk: threads round it, and something that shines inside"""
    o = [loft([(-.95*r,.20*r,.20*r),(-.70*r,.72*r,.72*r),(-.15*r,1.0*r,1.0*r),(.40*r,.86*r,.86*r),(.85*r,.45*r,.45*r),(1.10*r,.12*r,.12*r)], lambda c, n: mix(WH, WS, max(0, -n.z+.2)), 10)]
    for i in range(3): a = 60*i+seed*17; o.append(place(loop((0,0,0), 1.02*r, .98*r, .045*r, WS, 12, 3), rot=(18*(-1)**i, 0, a)))
    if glow: o += [place(stack([(0,.30*r),(.16*r,.05*r),(.09*r,-.28*r),(-.10*r,-.24*r),(-.17*r,.04*r)], [(1,0),(.7,.05*r)], ["fff"*2], "glow_lich"), (.0,.955*r,.02*r), (0,0,0)) for _ in (0,)]; o += [place(copy(o[-1]), rot=(0,0,a)) for a in (118, 236)]
    return o
def leg(a, b, c, k=1.0):
    """one long leg: thigh in a silver sleeve, a spur at the knee, a shin like a lance"""
    d = (b-a).normalized(); q = [D_(x) for x in d.to_track_quat("Z", "Y").to_euler()]; L = (b-a).length; out = V(b.x, b.y, 0).normalized()
    up = [tube([a-d*.10, a.lerp(b,.30)+V(0,0,.05), a.lerp(b,.72)+V(0,0,.03), b], [.17*k,.165*k,.125*k,.115*k], chitin, 8), *grp([loft([(.30*L,.155*k,.155*k),(.32*L,.200*k,.200*k),(.62*L,.180*k,.180*k),(.64*L,.140*k,.140*k)], None, 8, "metal", pal=[SL,SI,SL])], tuple(a+V(0,0,.035)), q)]
    lo = [ball(.145*k, tuple(b), CD, detail=1), spike(tuple(b+V(0,0,.05)), tuple(b+out*.16+V(0,0,.42*k)), .075*k, SL, 5, "metal"), tube([b, b.lerp(c,.30)+out*.09, b.lerp(c,.70)+out*.05, c], [.115*k,.100*k,.066*k,0], lambda p, n: mix(CL, CD, max(0, min(1, 1-p.z/2.6))), 7), *[spike(tuple(b.lerp(c,q_)+out*.07), tuple(b.lerp(c,q_-.05)+out*.27), .040, CD, 4) for q_ in (.28,.46)]]
    return up, lo
ANG = (62, 24, -16, -52); REACH = (2.55, 2.45, 2.45, 2.75)
def mother():
    reset()
    body = [loft([(-.78,.30,(.24,.24),0,2.02),(-.45,.56,(.42,.38),0,2.02),(.0,.68,(.50,.44),0,2.02),(.42,.60,(.46,.40),0,2.04),(.72,.38,(.32,.28),0,2.06),(.86,.16,(.14,.14),0,2.04)], chitin, 14, axis="y"),
        *both(tube([(.16,.74,1.94),(.24,.98,1.84),(.17,1.13,1.58),(.07,1.10,1.38)], [.12,.11,.07,0], CD, 7)),
        # a breastplate of three scales over her shoulders
        *[sheet(lambda u, v, y=y, r_=r_: ((r_+.03*v)*math.cos(R_(24+132*u)), y-.34*v, 2.02+(r_*.80+.05*v)*math.sin(R_(24+132*u))), 8, 2, .035, lambda u, v: SL if v > .5 or u < .13 or u > .87 else SI, SD, "metal") for y, r_ in ((.10,.70),(-.18,.66),(-.44,.54))]]
    # belly: chitin, and on it a shell of silver ribs that leaves room for the sacs down the middle
    B0 = V(0,-.72,2.06); ab = [loft([(-.62,.16,(.14,.14),0,2.06),(-.90,.52,(.50,.48),0,2.10),(-1.35,.98,(.92,.82),0,2.20),(-1.90,1.16,(1.08,.94),0,2.26),(-2.45,1.02,(.96,.84),0,2.24),(-2.92,.62,(.60,.56),0,2.12),(-3.18,.26,(.26,.26),0,1.98),(-3.30,.10,(.10,.10),0,1.92)], chitin, 18, axis="y"),
        *both(tube([(.07,-3.22,1.95),(.12,-3.42,1.86),(.10,-3.56,1.70)], [.075,.060,0], CD, 6)), tube([(0,-3.22,1.98),(0,-3.46,1.96),(0,-3.62,1.84)], [.070,.055,0], CL, 6)]
    PR = [(-.62,(.16,.14,2.06)),(-.90,(.52,.50,2.10)),(-1.35,(.98,.92,2.20)),(-1.90,(1.16,1.08,2.26)),(-2.45,(1.02,.96,2.24)),(-2.92,(.62,.60,2.12)),(-3.18,(.26,.26,1.98))]
    prof = lambda y: next(tuple(p+(q-p)*(y-a[0])/(b[0]-a[0]) for p, q in zip(a[1], b[1])) for a, b in zip(PR, PR[1:]) if a[0] >= y >= b[0])
    shell = []
    for i, (y0, y1) in enumerate(((-.98,-1.46),(-1.36,-1.90),(-1.80,-2.36),(-2.26,-2.80),(-2.68,-3.06))):
        def rib(u, v, y0=y0, y1=y1): y = y0+(y1-y0)*v; rx, rz, cz = prof(y); k = 1.045+.055*v; a = R_(-24+84*u); return (rx*k*math.cos(a), y, cz+rz*k*math.sin(a))
        shell += both(sheet(rib, 7, 2, .045, lambda u, v: SL if v > .5 or u > .86 else SI, SD, "metal")); y = y0+(y1-y0)*.8; rx, rz, cz = prof(y)
        shell += both(*[spike((rx*1.09*math.cos(R_(a)), y, cz+rz*1.09*math.sin(R_(a))), (rx*1.36*math.cos(R_(a)), y-.24, cz+rz*1.36*math.sin(R_(a))), .075, SL, 5, "metal") for a in (12, 42)])
    # the crone: bent forward, shawl and hood of midnight blue, lace of webs at every hem
    lace = lambda n: lambda u, v: WH if v > .84 else (BD if int(u*n)%2 else BL)
    tors = [loft([(2.18,.36,(.34,.34),0,.50),(2.42,.27,(.24,.25),0,.54),(2.66,.28,(.25,.24),0,.60),(2.92,.33,(.27,.26),0,.70),(3.08,.27,(.22,.24),0,.78),(3.18,.13,(.12,.13),0,.86)], BD, 12),
        skirt(2.52,1.98,.30,.66,20,3,.09,.07,BL,BI,sy=.92,seed=7,thick=.022,bow=.8)]
    tors[1:] = [place(o, (0,.40,0)) for o in tors[1:]]
    shawl = lambda u, v: V((.20+.36*v**.8+.018*(-1)**round(u*20))*math.cos(R_(90+360*u)), .82+(.17+.31*v**.8)*math.sin(R_(90+360*u))-.10*v, 3.20-.55*v-(.10 if round(u*20)%2 else 0)*(v > .99)-.10*v*math.sin(R_(90+360*u)))
    tors += [sheet(shawl, 20, 4, .024, lace(20), BI), tube([V(.30*math.cos(R_(a)), .80+.27*math.sin(R_(a)), 3.13-.05*math.sin(R_(a))) for a in range(0,361,30)], .035, WH, 5),
        # a silver moon holds the shawl together
        stack([(.13*math.cos(R_(a)),.13*math.sin(R_(a))) for a in range(-150,151,30)]+[(.085*math.cos(R_(a))+.05,.085*math.sin(R_(a))) for a in range(120,-121,-40)], [(1,0),(1,.03)], [SL], "metal", (-.02,1.105,2.98), (-22,0,0))]
    # head: hook of a nose, chin to meet it, six red eyes, white hair out of the hood
    hd = [loft([(-.26,.09,(.13,.06),0,.10),(-.17,.16,(.19,.14),0,.05),(-.02,.215,(.205,.20),0,.02),(.14,.225,(.190,.22),0,.0),(.26,.16,(.13,.17),0,-.01),(.31,.04,.05,0,-.01)], lambda c, n: mix(SK, SKD, max(0, min(1, .35-n.z*.6-(c.z)*.8))), 12), tube([(0,.17,.09),(0,.31,.03),(0,.375,-.07),(0,.335,-.14)], [.045,.062,.050,0], SK, 7), tube([(0,.13,-.23),(0,.22,-.265),(0,.26,-.235)], [.060,.045,0], SK, 7), tube([(-.105,.170,-.185),(-.05,.222,-.160),(0,.236,-.168),(.05,.222,-.160),(.105,.170,-.185)], [.010,.026,.020,.026,.010], "6d2233", 5),
        *both(stack([(-.070,.048),(-.052,-.022),(.012,-.042),(.066,-.006)], [(1,-.01),(1,.006),(.6,.012)], ["fff"*2], "glow_eye_red", (.098,.196,.070), (0,0,-24)), eye(.155,.140,.150,.070,.050,"glow_eye_red",40), eye(.052,.180,.165,.055,.042,"glow_eye_red",14), bx((.13,.05,.030), (.100,.185,.118), SKD, (0,16,-22), .010), tube([(.09,.165,-.02),(.150,.150,-.09),(.125,.150,-.17)], [.020,.030,.012], SKD, 5),
            tube([(.17,.10,.20),(.25,.14,-.02),(.27,.20,-.30),(.22,.26,-.62)], [.05,.062,.045,0], HR, 6), tube([(.20,.02,.20),(.31,.06,-.06),(.34,.09,-.42)], [.05,.060,0], WS, 6))]
    hood = lambda u, v: V((.285+.03*math.sin(PI*v))*math.cos(R_(-28+236*u))*(1 if v < .8 else .86), .19-.52*v, .06+(.33-.02*v-.16*max(0,v-.5))*math.sin(R_(-28+236*u))*(1 if v < .8 else .70))
    hd += [sheet(hood, 14, 4, .030, lambda u, v: WH if v < .22 else BL, BI), ball(.265, (0,-.18,.07), BD, (1.0,.95,1.05), 2)]
    # the moon behind her head: nobody else has that outline
    R0 = .80; arc = [(R0*math.sin(R_(a)), -R0*math.cos(R_(a))) for a in range(-142,143,20)]; inn = [(.70*math.sin(R_(a)), .23-.70*math.cos(R_(a))) for a in range(118,-119,-24)]
    hd += [stack(arc+inn, [(.97,-.035),(1,0),(.97,.035)], ["c9a13c","f3e3a8","f3e3a8","c9a13c"], "metal", (0,-.22,.42), (10,0,0)), *[lathe([(.050,0),(.020,.030)], (.745*math.sin(R_(a)), -.145-.02, .42-.745*math.cos(R_(a))*1.0), "fff"*2, 6, (-80,0,0), 0, "glow_lich") for a in (-60,-30,0,30,60)]]
    HP = V(0,.90,3.20); hd = grp(hd, (0,1.02,3.46), (-6,0,0), 1.22)
    A0, A1, A2 = V(.32,.80,3.02), V(.80,.62,2.62), V(.72,1.22,2.44)
    def arm():
        up = [tube([A0-V(.05,0,0), A0.lerp(A1,.5)+V(0,0,.04), A1], [.13,.135,.115], BL, 9)]; d = A2-A1
        fo = [tube([A1, A1+d*.5+V(0,0,-.03), A1+d*.88], [.115,.145,.185], BL, 9), tube([A1+d*.86, A1+d*.92], [.200,.196], WH, 9), tube([A1+d*.6, A2], [.055,.045], SKD, 7), bx((.11,.13,.055), tuple(A2+V(0,.03,-.03)), SK, (-10,0,0), .015)]
        for i in range(4): x = -.05+.034*i; fo.append(tube([A2+V(x,.07,0), A2+V(x*1.9,.21,.03), A2+V(x*2.3,.33,-.05), A2+V(x*2.3,.40,-.15)], [.024,.022,.018,0], SK if i%2 else SKD, 5))
        fo.append(tube([A2+V(-.05,.0,.0), A2+V(-.13,.09,.05), A2+V(-.12,.20,.04)], [.026,.022,0], SK, 5)); return up, fo
    u1, f1 = arm(); u2, f2 = arm(); aL = [place(o, scale=(-1,1,1)) for o in u2]; fL = [place(o, scale=(-1,1,1)) for o in f2]
    # her right hand holds a distaff: the thread for the webs
    staff = [tube([(0,0,-1.05),(.02,0,-.2),(-.02,0,.55),(0,0,.95)], [.030,.038,.036,.03], "4a3444", 7), loft([(.34,.05,.05),(.46,.17,.17),(.68,.20,.20),(.86,.13,.13),(.96,.04,.04)], lambda c, n: col(WH if int(c.z*26)%2 else WS), 10), *[tube([(.02*math.cos(R_(a)),.02*math.sin(R_(a)),.92),(.17*math.cos(R_(a)),.17*math.sin(R_(a)),1.02),(.19*math.cos(R_(a)),.19*math.sin(R_(a)),1.20),(.07*math.cos(R_(a)),.07*math.sin(R_(a)),1.36)], [.030,.030,.024,0], SL, 5, "metal") for a in (0,90,180,270)], ball(.095, (0,0,1.14), "fff"*2, detail=1, kind="glow_lich")]
    f1 += grp(staff, tuple(A2+V(0,.10,.02)), (-12,8,0))
    # she towers over her own knees: all of the crone grows from the hips
    G = 1.42; C = V(0,.40,2.12); up_ = lambda p: C+(V(*p)-C)*G
    for o in tors+hd+u1+f1+aL+fL: place(o, tuple(-C)); place(o, scale=G); place(o, tuple(C))
    A0, A1, A2, HP = up_(A0), up_(A1), up_(A2), up_(HP)
    mm = lambda p: (-p.x,p.y,p.z); legs = {}; tips = {}; star = []
    for i, (a, q) in enumerate(zip(ANG, REACH)):
        e = V(math.cos(R_(a)), math.sin(R_(a)), 0); H = V(.42*e.x, .52*e.y+.02, 2.02); Kn = H+e*(q*.50)+V(0,0,1.30+.08*(i in (0,3))); Tp = V(H.x, H.y, 0)+e*(q*.98)
        for sx, k in ((1,"R%d" % (i+1)),(-1,"L%d" % (i+1))):
            m = (lambda p: V(sx*p.x, p.y, p.z)); up, lo = leg(m(H), m(Kn), m(Tp), 1.06 if i in (0,3) else .96)
            legs["Thigh"+k] = (join(up,"T"), "Body", tuple(m(H))); legs["Shin"+k] = (join(lo,"S"), "Thigh"+k, tuple(m(Kn))); tips[k] = tuple(m(Tp)); star.append(k)
    r = Beast(1.0, {"Body": (join(body,"Body"), None, (0,0,2.02)), "Belly": (join(ab,"Belly"), "Body", tuple(B0)), "Shell": (join(shell,"Shell"), "Belly", (0,-1.9,2.26)), "Torso": (join(tors,"Torso"), "Body", (0,.50,2.20)), "Head": (join(hd,"Head"), "Torso", tuple(HP)), "ArmR": (join(u1,"ArmR"), "Torso", tuple(A0)), "ForeR": (join(f1,"ForeR"), "ArmR", tuple(A1)), "ArmL": (join(aL,"ArmL"), "Torso", mm(A0)), "ForeL": (join(fL,"ForeL"), "ArmL", mm(A1)), **legs}, tips=tips, star=star)
    # the brood on her back, each a thing of its own
    for i, (y, x, k) in enumerate(((-1.12,.0,.86),(-1.55,.17,1.12),(-1.80,-.20,1.16),(-2.30,.14,1.10),(-2.74,-.05,.84))):
        rx, rz, cz = prof(y); o = join(sac(.30*k, i), "Sac%d" % (i+1)); at = V(x, y, cz+rz+.17*k); place(o, rot=(-8,0,40*i)); place(o, tuple(at)); pivot(o, tuple(at)); parent(o, r.o["Belly"])
    empty("Hand", (A2.x,A2.y+.2,A2.z+1.7), r.o["ForeR"]); empty("Tail", (0,-3.5,1.85), r.o["Belly"])
    W_ = 2*PI; T, Dd, s = 1.8, 1.05, .62; PH = {"R1":0,"L2":.06,"R3":.12,"L4":.18,"L1":.5,"R2":.56,"L3":.62,"R4":.68}
    def pose_(c=lambda d, k=1: 0.0, **o):
        q = {"bl": (0,0,0), "br": (0,0,0), "be": (0,0,0), "to": (0,0,0), "he": (0,0,0), "ar": (0,0,0), "fr": (0,0,0), "al": (0,0,0), "fl": (0,0,0), "feet": {}}; q.update(o)
        return {"Body": {"loc": q["bl"], "rot": q["br"]}, "Belly": {"rot": q["be"]}, "Torso": {"rot": q["to"]}, "Head": {"rot": q["he"]}, "ArmR": {"rot": q["ar"]}, "ForeR": {"rot": q["fr"]}, "ArmL": {"rot": q["al"]}, "ForeL": {"rot": q["fl"]}, "feet": {k: q["feet"].get(k, (0,0,0,0)) for k in PH}}
    def wk(t):
        p = (t/T) % 1; c = lambda d, k=1: math.cos(k*W_*(p-d)); f = {}
        for k, v in PH.items(): x = step(p+1-v, s, Dd, .55); f[k] = (0, x[1], x[2], 0)
        return pose_(bl=(.05*c(.2),0,-.05+.045*c(.08,2)), br=(1.5*c(.15,2),2.2*c(.25),3*c(.05)), be=(3+3.5*c(.25,2),0,-6*c(.15)), to=(-4+2.5*c(.2,2),-2*c(.3),-5*c(.1)), he=(5-3*c(.28,2),4*c(.35),11*c(.40)), ar=(4*c(.1),0,0), fr=(-3+3*c(.2),0,0), al=(-8*c(.1),0,0), fl=(6*c(.3),0,0), feet=f)
    r.bake("walk", T, wk); print("NOTE night_mother walk speed %.2f" % (Dd/T))
    Ti = 3.2
    r.bake("idle", Ti, lambda t: (lambda c: pose_(bl=(0,0,-.04+.035*c(0)), be=(3*c(.12),0,4*c(.3)), to=(-3+2.5*c(.1),0,5*c(.4)), he=(3-3*c(.2),7*c(.5),12*c(.45)), al=(-8+8*c(.2),0,0), fl=(10*c(.3),0,0), feet={"R1": (0,0,.30*max(0,c(.7))**3,0), "L1": (0,0,.30*max(0,c(.25))**3,0)}))(lambda d: math.cos(W_*(t/Ti-d))))
    kk = lambda t, end: (lambda b, *ks: K(t, (0,b), *ks, (end,b))); O = (0,0,0); O4 = (0,0,0,0)
    def atk(t):          # both front legs go up like lances and come down through whatever stands there
        k = kk(t, .9)
        return pose_(bl=k(O,(.26,(0,-.30,.22)),(.4,(0,.34,-.30),"i"),(.58,(0,.34,-.28))), br=k(O,(.26,(20,0,0)),(.4,(-10,0,0),"i"),(.58,(-9,0,0))), be=k(O,(.26,(-16,0,0)),(.42,(12,0,0),"o")), to=k(O,(.26,(12,0,0)),(.4,(-22,0,0),"i"),(.58,(-20,0,0))), he=k(O,(.26,(-6,0,0)),(.4,(16,0,0),"i"),(.58,(14,0,0))), ar=k(O,(.26,(60,0,0)),(.4,(-6,0,0),"i"),(.58,O)), al=k(O,(.26,(70,0,0)),(.4,(10,0,0),"i"),(.58,(10,0,0))),
            feet={"R1": k(O4,(.26,(-.35,.30,2.9,0)),(.4,(-.55,1.0,0,0),"i"),(.60,(-.55,1.0,0,0))), "L1": k(O4,(.28,(.35,.30,2.7,0)),(.42,(.55,.9,0,0),"i"),(.60,(.55,.9,0,0))), "R2": k(O4,(.26,(0,.2,.5,0)),(.4,(0,.5,0,0),"i"),(.62,(0,.5,0,0))), "L2": k(O4,(.26,(0,.2,.4,0)),(.4,(0,.4,0,0),"i"),(.62,(0,.4,0,0)))})
    r.bake("attack", .9, atk)
    def shk(t):          # her legs give way, then she stands on her toes and screams, arms wide
        k = kk(t, 1.8); hi = lambda x, y: k(O4,(.44,(x*.3,y*.3,0,0)),(1.0,(-x*.25,-y*.25,0,0),"o"),(1.5,(-x*.25,-y*.25,0,0)))
        return pose_(bl=k(O,(.16,(0,-.1,.12),"o"),(.44,(0,0,-.95),"i"),(.74,(0,0,-.90)),(1.02,(0,-.12,.42),"o"),(1.5,(0,-.12,.38))), br=k(O,(.44,(-5,6,0),"i"),(.74,(-5,-5,0)),(1.02,(15,0,0),"o"),(1.5,(13,0,0))), be=k(O,(.44,(10,0,0)),(1.04,(-20,0,0),"o"),(1.5,(-17,0,0))), to=k(O,(.44,(-34,0,10),"i"),(.74,(-32,0,-10)),(1.02,(22,0,0),"o"),(1.5,(20,0,0))), he=k(O,(.44,(-14,0,0)),(1.02,(26,0,0),"o"),(1.5,(24,0,0))),
            ar=k(O,(.44,(-20,0,0)),(1.02,(74,50,0),"o"),(1.5,(70,50,0))), al=k(O,(.44,(-20,0,0)),(1.02,(80,-54,0),"o"),(1.5,(76,-54,0))), fl=k(O,(1.02,(-20,0,0))), feet={**{q: hi(*r.piv["ank"+q][:2]) for q in PH}, "R1": k(O4,(.44,O4),(1.02,(0,-.2,2.3,0),"o"),(1.5,(0,-.2,2.1,0))), "L1": k(O4,(.44,O4),(1.06,(0,-.2,2.0,0),"o"),(1.5,(0,-.2,1.9,0)))})
    r.bake("shake", 1.8, shk)
    def spin(t):          # winds up with the distaff and flings the web from it
        k = kk(t, 1.4)
        return pose_(bl=k(O,(.5,(0,-.14,.06)),(.66,(0,.16,-.12),"i"),(1.0,(0,.16,-.12))), br=k(O,(.5,(7,0,-10)),(.66,(-5,0,8),"i"),(1.0,(-5,0,8))), be=k(O,(.5,(-10,0,8)),(.70,(12,0,-6),"o")), to=k(O,(.5,(14,0,-26)),(.66,(-20,0,24),"i"),(1.0,(-20,0,24))), he=k(O,(.5,(0,0,16)),(.66,(10,0,-10),"i"),(1.0,(10,0,-10))), ar=k(O,(.5,(100,20,0)),(.66,(24,0,0),"i"),(1.0,(24,0,0))), fr=k(O,(.5,(30,0,0)),(.66,(-24,0,0),"i"),(1.0,(-24,0,0))), al=k(O,(.5,(40,-20,0)),(.66,(60,-10,0)),(1.0,(56,-10,0))))
    r.bake("spin", 1.4, spin)
    def lay(t):          # the belly comes down behind her, she looks round to it
        k = kk(t, 1.6)
        return pose_(bl=k(O,(.6,(0,.10,-.46)),(1.0,(0,.10,-.50))), br=k(O,(.6,(9,0,0)),(1.0,(10,0,0))), be=k(O,(.45,(-8,0,0)),(.72,(26,0,0)),(1.0,(30,0,0))), to=k(O,(.6,(10,0,34)),(1.0,(10,0,38))), he=k(O,(.6,(0,0,40)),(1.0,(0,0,46))), ar=k(O,(.6,(20,0,0))), al=k(O,(.6,(36,-30,0)),(1.0,(36,-34,0))))
    r.bake("lay", 1.6, lay)
    def ent(t):          # rears over the road, all of her: front legs feel the air
        k = kk(t, 2.6); w = 14*math.sin(t*9)
        return pose_(bl=k(O,(.35,(0,.1,-.5)),(.9,(0,-.34,.40),"o"),(2.1,(0,-.34,.36))), br=k(O,(.35,(-6,0,0)),(.9,(24,0,0),"o"),(2.1,(22,0,0))), be=k(O,(.9,(-26,0,0),"o"),(2.1,(-22,0,0))), to=k(O,(.35,(-20,0,0)),(.9,(6,0,0),"o"),(2.1,(4,0,0))), he=tuple(a+b for a, b in zip(k(O,(.35,(-10,0,0)),(1.0,(8,0,0),"o"),(2.1,(8,0,0))),(0,w*.4*sm(t-.6)*sm((2.5-t)/.4),0))), ar=k(O,(.9,(80,30,0),"o"),(2.1,(76,30,0))), al=k(O,(.9,(84,-40,0),"o"),(2.1,(80,-40,0))),
            feet={"R1": tuple(a+b for a, b in zip(k(O4,(.35,O4),(.9,(-.5,.5,3.3,0),"o"),(2.1,(-.5,.5,3.2,0))),(0,0,.25*math.sin(t*8)*sm((t-.6)/.4)*sm((2.2-t)/.4),0))), "L1": tuple(a+b for a, b in zip(k(O4,(.35,O4),(1.0,(.5,.5,3.0,0),"o"),(2.1,(.5,.5,3.1,0))),(0,0,.25*math.cos(t*8)*sm((t-.6)/.4)*sm((2.2-t)/.4),0))), "R2": k(O4,(.35,O4),(.95,(0,.3,1.1,0),"o"),(2.1,(0,.3,1.0,0))), "L2": k(O4,(.35,O4),(1.05,(0,.3,1.0,0),"o"),(2.1,(0,.3,1.1,0)))})
    r.bake("enter", 2.6, ent)
    def dth(t):          # screams, sinks, tries to rise, and then the legs draw in as a dead spider's do; the crone bows over them last
        c = lambda *ks: K(t, *ks); f = {}
        for i, q in enumerate(PH): x, y = r.piv["ank"+q][:2]; d = .05*(i%4); f[q] = c((0,O4),(.3,(-x*.15,-y*.15,.25 if i%3 == 0 else 0,0)),(.7,(x*.12,y*.12,0,0)),(1.2,(0,0,0,0)),(1.45+d,(0,0,0,0)),(2.25+d,(-x*.52,-y*.52,.10,0),"s"),(3.2,(-x*.58,-y*.58,.06,0)))
        P = pose_(bl=c((0,O),(.26,(0,-.2,.40),"o"),(.70,(0,.05,-.85),"i"),(1.15,(0,0,-.30)),(1.45,(0,0,-.24)),(1.95,(0,0,-1.24),"i"),(2.08,(0,0,-1.16),"o"),(2.25,(0,0,-1.26),"i"),(3.2,(0,0,-1.27))), br=c((0,O),(.26,(16,0,0),"o"),(.70,(-6,8,0),"i"),(1.15,(5,-6,0)),(1.95,(-3,10,4),"i"),(3.2,(-3,11,4))), be=c((0,O),(.26,(-24,0,0),"o"),(.70,(8,0,0)),(1.15,(-12,0,0)),(1.95,(1,0,6),"i"),(3.2,(1,0,6))),
            to=c((0,O),(.26,(24,0,0),"o"),(.70,(-26,0,14),"i"),(1.15,(16,0,-10)),(1.9,(10,0,-8)),(2.6,(-62,0,8),"i"),(2.72,(-56,0,8),"o"),(2.85,(-62,0,8),"i"),(3.2,(-62,0,8))), he=c((0,O),(.26,(28,0,0),"o"),(.70,(-10,0,10)),(1.15,(24,0,-20)),(1.9,(18,0,-16)),(2.7,(-24,10,10),"i"),(3.2,(-26,10,10))), ar=c((0,O),(.26,(80,50,0),"o"),(.70,(10,0,0)),(1.15,(90,30,0)),(1.9,(70,30,0)),(2.6,(26,30,0),"i"),(3.2,(22,30,0))), al=c((0,O),(.26,(86,-54,0),"o"),(.70,(10,0,0)),(1.15,(110,-20,0)),(1.9,(90,-20,0)),(2.6,(40,-30,0),"i"),(3.2,(36,-30,0))), feet=f)
        return P
    r.bake("death", 3.2, dth)
    done("night_mother", 5.0, [("walk",T),("idle",Ti),("attack",.9),("shake",1.8),("spin",1.4),("lay",1.6),("enter",2.6),("death",3.2)], 7.0)
def spiderling():
    """one of the brood: small, quick, silver on its back"""
    reset()
    b = [ball(.155, (0,.06,.23), chitin, (1,1.1,.75), 1), ball(.23, (0,-.24,.29), chitin, (1,1.18,.9), 2), stack([(0,.17),(.10,.02),(.05,-.15),(-.05,-.15),(-.10,.02)], [(1,0),(.6,.045)], [SI,SL,SL], "metal", (0,-.25,.475), (-90,0,0)), *both(eye(.055,.215,.27,.060,.050,"glow_eye_red",24), spike((.04,.18,.17),(.02,.27,.08),.030,CD,4))]
    def lg(ks):
        o = []
        for sx, a in ks: e = V(sx*math.cos(R_(a)), math.sin(R_(a)), 0); o += [tube([e*.09+V(0,.03,.23), e*.30+V(0,.03,.46), e*.50+V(0,.03,.0)], [.040,.032,0], CL, 4)]
        return o
    A = [(1,60),(-1,22),(1,-16),(-1,-54)]; B = [(-x,a) for x, a in A]
    r = Rig(1.0, {"Body": (join(b,"Body"), None, (0,0,.23)), "LegsA": (join(lg(A),"LegsA"), "Body", (0,.03,.23)), "LegsB": (join(lg(B),"LegsB"), "Body", (0,.03,.23))}, legs=""); T = .36; W_ = 2*PI
    def run(t): p = t/T; c = lambda d: math.cos(W_*(p-d)); return {"Body": {"loc": (0,0,.02*c(.1)), "rot": (3*c(.2),0,0)}, "LegsA": {"rot": (8*c(.25),0,17*c(0)), "loc": (0,0,.03*max(0,c(.25)))}, "LegsB": {"rot": (-8*c(.25),0,-17*c(0)), "loc": (0,0,.03*max(0,-c(.25)))}}
    r.bake("walk", T, run)
    r.bake("attack", .8, lambda t: {"Body": {"loc": K(t,(0,(0,0,0)),(.26,(0,-.12,.05)),(.4,(0,.22,.06),"i"),(.8,(0,0,0))), "rot": K(t,(0,(0,0,0)),(.26,(22,0,0)),(.4,(-12,0,0),"i"),(.8,(0,0,0)))}, "LegsA": {}, "LegsB": {}})
    r.bake("death", .7, lambda t: {"Body": {"loc": K(t,(0,(0,0,0)),(.16,(0,-.05,.25),"o"),(.40,(0,-.08,.06),"i"),(.7,(0,-.08,.06))), "rot": K(t,(0,(0,0,0)),(.40,(0,182,20),"l"),(.7,(0,180,20)))}, "LegsA": {"scale": K(t,(0,1.0),(.36,1.0),(.6,.62)), "rot": (0,0,0)}, "LegsB": {"scale": K(t,(0,1.0),(.36,1.0),(.6,.62)), "rot": (0,0,0)}})
    done("spiderling", .55, [("walk",T),("attack",.8),("death",.7)], 1.2)
def brood_sac():
    """what she leaves on the road: a sac as high as an orc, held by threads; it swells until it opens"""
    reset(); o = grp(sac(.46, 2), (0,0,.52)); foot = []
    for i in range(7): a = R_(51.4*i+12); foot.append(tube([(.30*math.cos(a),.30*math.sin(a),.48),(.52*math.cos(a+.1),.52*math.sin(a+.1),.14),(.84*math.cos(a),.84*math.sin(a),.012)], [.035,.028,.014], WH, 4))
    foot.append(lathe([(.62,.0),(.56,.035),(.30,.07),(.10,.10)], color=lambda c, n: col(WH if int(D_(math.atan2(c.y,c.x))/17+40)%2 else WS), sides=14, bevel=0))
    r = Rig(1.0, {"Web": (join(foot,"Web"), None, (0,0,0)), "Sac": (join(o,"Sac"), "Web", (0,0,.06))}, legs=""); T = 1.2; W_ = 2*PI
    for n in ("walk", "idle"): r.bake(n, T, lambda t: {"Web": {"rot": (0,0,0)}, "Sac": {"scale": (1+.05*math.sin(W_*t/T), 1+.05*math.sin(W_*t/T), 1-.045*math.sin(W_*t/T)), "rot": (3*math.sin(W_*t/T), 2*math.cos(W_*t/T), 0)}})
    r.bake("death", .6, lambda t: {"Web": {"scale": K(t,(0,(1,1,1)),(.5,(1.1,1.1,.4)))}, "Sac": {"scale": K(t,(0,(1,1,1)),(.12,(1.35,1.35,1.2),"o"),(.32,(1.25,1.25,.18),"i"),(.6,(1.3,1.3,.10)))}})
    done("brood_sac", 1.1, [("walk",T),("death",.6)], 2.0)
ALL = dict(mother=mother, spiderling=spiderling, brood_sac=brood_sac)
for n in arg("only", ",".join(ALL)).split(","): ALL[n]()
