"""The Wyvern Queen, a mini boss of the Fifty Nights.   python art/build.py wyvern_queen.py [--film] [--look] [--out=folder]
One idea: a queen moth among wyverns: four round crimson wings with golden eyes on them, a frill for a crown, and under her claws a cage full of orcs.
The sign of her trick: the parts "Orcs" and "Shut" (the floor) are there until she has let them down: then the cage swings empty and has no floor any more (game/scripts/boss/wyvern_queen.gd).
Same rules as units.py; she flies: the floor of the cage is at z = 0, the game lifts her (Data.FOES fly). A blow lands at 0.4 s of "attack"."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units2 import *
import units
OUT = next((a[6:] for a in ARGS if a.startswith("--out=")), None)
if OUT: units.SHOTS = OUT
def wyvern_queen():
    reset(); C, CL, CD = "4a3f56", "7d6c8e", "2e2738"; BE, BD = "e8b878", "b97f4a"; M1, M2, M3 = "c42a34", "8e1a2c", "ff9a3a"; BN = "f0e6cc"; GO, GD = "f0bd3c", "a87420"; IR, IL = "4a505e", "9aa4b4"; Z = .62
    skin = lambda c, n: col(BE) if n.z < -.45 else mix(CL, C, .35) if n.z > .75 else col(C)
    body = [tube([(0,-.520,.760+Z),(0,-.330,.745+Z),(0,-.100,.785+Z),(0,.140,.870+Z),(0,.330,.970+Z),(0,.440,1.060+Z)], [.085,.150,.225,.250,.190,.130], skin, 10), *[spike((0,y,z+Z),(0,y-.14,z+.13+Z),.050,GO if i % 2 == 0 else CD,4,"metal" if i % 2 == 0 else "vc") for i, (y, z) in enumerate(((.300,1.130),(.150,1.095),(0,1.030),(-.15,.970),(-.300,.880)))],
        # a collar of gold scales at the root of the neck
        *[place(stack([(-.052,.04),(.052,.04),(.046,-.05),(0,-.105),(-.046,-.05)], [(1,-.008),(1,.008),(.5,.020)], [GD,GO,"ffe08a","ffe08a"], "metal"), (.205*math.cos(R_(a)),.330+.10*math.sin(R_(a)),.985+Z+.165*math.sin(R_(a))), (-30*math.sin(R_(a)),0,a-90)) for a in range(-20,201,27)]]
    neck = [tube([(0,.380,1.010+Z),(0,.540,1.130+Z),(0,.610,1.280+Z),(0,.660,1.420+Z)], [.145,.108,.088,.082], lambda c, n: col(BE) if n.y > .45 and n.z < .5 else col(C), 9), *[spike((0,y,z+Z),(0,y-.13,z+.09+Z),.040,CD,4) for y, z in ((.410,1.140),(.490,1.260),(.545,1.380))], *[tube([(.115*math.cos(R_(a)),.545+.115*math.sin(R_(a))*.8,1.155+Z-.05*math.sin(R_(a))) for a in range(0,361,30)], .020, GO, 5, "metal")]]
    # the frill: nine rays with skin between, gold tips: from above a round crown
    hp = (0,.660,1.440+Z); FR = [(-104+26*i) for i in range(9)]
    def ray(a, L): return Vector((L*math.sin(R_(a)), -.10-.34*L, .03+L*.92*math.cos(R_(a))))
    def frill(u, v): x = u*8; i = min(7, int(x)); w = x-i; a = FR[i]+26*w; L = .10+(.40-.07*math.sin(math.pi*w))*v*(1 if v < 1 else 1); return ray(a, L)+Vector((0,-.03*math.sin(math.pi*w)*v,0))
    hd = [sheet(frill, 16, 3, .016, lambda u, v: M3 if v > .7 else M1 if int(u*16/2) % 2 else M2, lambda u, v: GO if v > .7 else M1), *[tube([ray(a,.08),ray(a,.30),ray(a,.585)], [.022,.017,0], BN if k % 2 else GO, 5) for k, a in enumerate(FR)],
        loft([(-.090,.074,(.066,.060),0,.0),(.0,.112,(.086,.070),0,.0),(.080,.106,(.076,.050),0,.0),(.180,.064,(.050,.030),0,-.004),(.290,.050,(.040,.022),0,-.012),(.355,.028,(.022,.014),0,-.020)], C, 10, axis="y", sq=2.4), *both(eye(.088,.080,.042,.080,.046,"glow_eye",46), bx((.080,.115,.030), (.068,.062,.066), CD, (6,-20,-18), .010, (.8,.8)), tube([(.055,.0,-.03),(.115,-.06,-.075),(.13,-.15,-.10)], [.026,.020,0], BN, 5), *[spike((.052-.004*i,.170+.055*i,-.020),(.054-.004*i,.176+.055*i,-.070),.013,BN,4) for i in range(3)]), spike((0,.320,.010),(0,.360,.100),.024,GO,5,"metal"),
        tube([(-.095,.015,.065),(-.050,.075,.098),(0,.100,.104),(.050,.075,.098),(.095,.015,.065)], .015, GO, 5, "metal"), stack([(0,.046),(.030,0),(0,-.040),(-.030,0)], [(1,0),(.45,.026)], ["fff"*2], "glow_ember", (0,.118,.112), (-30,0,0))]
    hd = grp(hd, (0,.680,1.465+Z), (-14,0,0))
    jw = grp([loft([(-.040,.075,(.020,.040),0,-.030),(.060,.076,(.018,.036),0,-.034),(.180,.048,(.014,.026),0,-.036),(.300,.026,(.010,.016),0,-.036)], BE, 8, axis="y"), bx((.070,.210,.014), (0,.120,-.026), "e06a6a", bevel=0), *both(*[spike((.044-.005*i,.170+.050*i,-.026),(.044-.005*i,.174+.050*i,.012),.011,BN,4) for i in range(2)])], (0,.680,1.465+Z), (-24,0,0))
    # wings: round as a moth's. arm to the wrist, then the hand; hind wings behind them
    S0, W0 = (.140,.200,.975+Z), (.800,.360,1.215+Z); hinge = (.780,-.300,1.200+Z)
    def inner(u, v): f = [a+(b-a)*u for a, b in zip(S0, W0)]; k = (.110,-.180,.860+Z); b = [a+(c-a)*u for a, c in zip(k, hinge)]; b[1] -= .07*math.sin(math.pi*u); return (f[0]+(b[0]-f[0])*v, f[1]+(b[1]-f[1])*v, f[2]+(b[2]-f[2])*v+.045*math.sin(math.pi*u)*math.sin(math.pi*v))
    rim_ = [(1.460,.580,1.235+Z),(1.790,.420,1.235+Z),(1.930,.110,1.225+Z),(1.800,-.200,1.215+Z),(1.470,-.420,1.205+Z),(1.110,-.440,1.200+Z),hinge]
    def outer(u, v):
        x = u*6; i = min(5, int(x)); w = x-i; a, b = rim_[i], rim_[i+1]; k = v*(1-.045*math.sin(math.pi*w)); return tuple(W0[n]+((a[n]+(b[n]-a[n])*w)-W0[n])*k+(.040*math.sin(math.pi*v)*math.sin(math.pi*u) if n == 2 else 0) for n in range(3))
    def disc(x, y, z, k, tl=0):          # an eye on the wing, seen from above and from below
        o = lambda r: [(r*k*math.cos(R_(30*i)), r*k*.86*math.sin(R_(30*i))) for i in range(12)]; g = []
        for r, c, h, kd in ((1.0,"241420",.022,"vc"),(.80,GO,.030,"vc"),(.50,"17303c",.038,"vc"),(.27,"9ff2e0",.046,"vc")): g.append(stack(o(r), [(1,-h),(1,h)], [c], kd, rot=(90,0,0)))
        return grp(g, (x,y,z), (0,tl,0))
    edge_ = lambda u, v: M3 if v > .86 else M2 if .55 < v < .70 else M1
    In = [tube([S0,(.460,.360,1.110+Z),W0], [.082,.058,.046], C, 7), sheet(inner, 6, 4, .016, lambda u, v: M3 if v > .86 else M2 if .55 < v < .70 else M1, M2), spike(W0,(.850,.520,1.290+Z),.032,GO,5,"metal")]
    Out = [sheet(outer, 12, 6, .014, edge_, edge_), *[tube([W0, tuple((a+b)/2+o for a, b, o in zip(W0, tp, (0,0,.030))), tuple(a+(b-a)*.98 for a, b in zip(W0, tp))], [.036,.022,0], C, 5) for tp in (rim_[0],rim_[1],rim_[3],rim_[5])], *disc(1.400,.075,1.262+Z,.225)]
    HS = (.120,-.170,.860+Z)
    def hind(u, v): a = R_(-6-78*u); L = (.95-.16*u+.05*math.sin(3*math.pi*u))*v; return (HS[0]+L*math.cos(a), HS[1]+.05-.20*u*(1-v)+L*math.sin(a), HS[2]+.02+.10*v-.04*u)
    Hi = [sheet(hind, 8, 5, .014, edge_, edge_), *[tube([hind(u,0),hind(u,.5),hind(u,.97)], [.030,.020,0], C, 5) for u in (.02,.5)], *disc(.600,-.520,HS[2]+.060,.150)]
    lIn, lOut, lHi = [mir(o) for o in In], [mir(o) for o in Out], [mir(o) for o in Hi]
    PL = (.140,-.080,.720+Z); CT = .985          # the ring of the cage she holds
    leg = [tube([(0,0,.05),(.040,.045,-.090),(.020,.080,-.185)], [.115,.105,.058], C, 9), tube([(.020,.080,-.165),(-.045,.060,-.260),(-.080,.080,-.345)], [.054,.042,.040], CL, 7), *[tube([(-.080,.080,-.335),(-.080+.07*math.sin(R_(a)),.080+.09*math.cos(R_(a)),-.345),(-.080+.06*math.sin(R_(a)),.080+.10*math.cos(R_(a)),-.415)], [.036,.030,.004], BN, 5) for a in (-50,0,50,180)]]
    lL = grp([mir(o) for o in leg], (-PL[0],PL[1],PL[2])); lR = grp(leg, PL)
    T1, T2 = (0,-.480,.760+Z), (0,-1.050,.740+Z); t1 = [tube([T1,(0,-.700,.740+Z),(0,-.900,.735+Z),T2], [.095,.075,.060,.050], skin, 8), *[spike((0,y,z+Z),(0,y-.11,z+.09+Z),.032,GO,4,"metal") for y, z in ((-.600,.815),(-.790,.795),(-.960,.785))]]
    def plume(sx): return [tube([(0,-1.04,.740+Z),(sx*.10,-1.26,.750+Z),(sx*.25,-1.48,.765+Z),(sx*.30,-1.70,.780+Z)], [.046,.032,.022,.012], C, 6), stack([(0,-.02),(.095,.09),(.115,.21),(.055,.31),(0,.34),(-.055,.31),(-.115,.21),(-.095,.09)], [(1,-.013),(1,.013)], [M1,M3,M1], loc=(sx*.285,-1.60,.775+Z), rot=(84,0,sx*8)), *grp(disc(0,0,0,.070), (sx*.312,-1.795,.790+Z))]
    t2 = plume(1)+plume(-1)
    # the cage: a broad iron basket on three chains
    R0 = .46; H = .58; bars = []
    for i in range(12):
        a = R_(30*i+15); c, q = math.cos(a), math.sin(a); bars.append(tube([(R0*c,R0*q,.03),(R0*1.06*c,R0*1.06*q,H*.55),(R0*c,R0*q,H)], .020, IR if i % 2 else IL, 5, "metal"))
    hoop = lambda z, r_, t, c=IR: tube([(r_*math.cos(R_(a)),r_*math.sin(R_(a)),z) for a in range(0,361,24)], t, c, 5, "metal")
    cage = bars+[hoop(.045,R0,.034), hoop(H*.5,R0*1.055,.024,IL), hoop(H,R0,.034), hoop(CT-.02,.115,.028,GO)]
    for i in range(4):
        a = R_(90*i+45); c, q = math.cos(a), math.sin(a)
        for k in range(5): u0, u1 = k/5, (k+1.25)/5; f = lambda u: (R0*c*(1-u)+.115*c*u, R0*q*(1-u)+.115*q*u, H+(CT-.02-H)*u); cage.append(tube([f(u0),f(min(1,u1))], .022 if k % 2 else .015, IL if k % 2 else IR, 4, "metal"))
    planks = lambda: [bx((.170, 2*math.sqrt(max(.01,(R0-.02)**2-(max(0,abs(x)-.05))**2)), .035), (x,0,.012), "6d4a31" if i % 2 else "855c3b", bevel=.006) for i, x in enumerate((-.35,-.175,0,.175,.35))]
    shut = planks()
    orcs = []; G_ = ("5f8f3f","6fa046","547f38")
    for i, (x, y, tw, k) in enumerate(((.0,.27,0,1.0),(.25,.10,-50,.95),(-.25,.12,45,1.0),(.17,-.20,-140,.95),(-.17,-.20,150,1.0),(0,.0,20,1.12))):
        g = G_[i % 3]; cap = ("4a4d58","8a2424","7a4f30")[i % 3]
        orcs += grp([loft([(.03,.095,.080),(.14,.120,.095),(.24,.130,.095),(.30,.070,.060)], ("3a3c48","5a3a2c")[i % 2], 8), ball(.095, (0,.02,.375), g, (1,.95,1), 1), bx((.110,.05,.050), (0,.085,.315), g, bevel=.012), *both(spike((.036,.115,.335),(.042,.122,.395),.013,"bone",4), bx((.030,.012,.016), (.036,.108,.392), "ffd23f", (0,-10,0), 0), spike((.08,.02,.38),(.165,-.01,.43),.030,g,4), tube([(.12,.0,.25),(.165,.06,.30),(.12,.13,.36)], [.040,.036,.030], g, 5)), loft([(.385,.100,.098,0,.01),(.415,.098,.096,0,.01),(.475,.050,.05,0,.01),(.49,.01,.01,0,.01)], cap, 8, "metal" if i % 3 == 0 else "vc")], (x,y,.03), (0,0,tw), k)
    Rig.most = 20; S = 1.22; m = lambda p: (-p[0],p[1],p[2]); HG = (0,0,CT-.02)
    r = Rig(S, {"Body": (join(body,"Body"), None, (0,0,.80+Z)), "Neck": (join(neck,"Neck"), "Body", (0,.400,1.020+Z)), "Head": (join(hd,"Head"), "Neck", hp), "Jaw": (join(jw,"Jaw"), "Head", (0,.670,1.445+Z)), "WingR": (join(In,"WingR"), "Body", S0), "HandR": (join(Out,"HandR"), "WingR", W0), "WingL": (join(lIn,"WingL"), "Body", m(S0)), "HandL": (join(lOut,"HandL"), "WingL", m(W0)), "HindR": (join(Hi,"HindR"), "Body", HS), "HindL": (join(lHi,"HindL"), "Body", m(HS)),
        "LegR": (join(lR,"LegR"), "Body", PL), "LegL": (join(lL,"LegL"), "Body", m(PL)), "Tail": (join(t1,"Tail"), "Body", T1), "Tip": (join(t2,"Tip"), "Tail", T2), "Cage": (join(cage,"Cage"), None, HG), "Shut": (join(shut,"Shut"), "Cage", HG), "Orcs": (join(orcs,"Orcs"), "Cage", (0,0,.05))}, legs="")
    T = 1.3
    def fly(t):          # slow strokes, the hind wings answer; the cage swings behind the body like a bell
        p = t/T; c = lambda d: math.cos(W2*(p-d)); a, b = 6+27*c(0), 1+21*c(.17); h = 4+22*c(.16); z = .060*c(.52)
        return {"Body": {"loc": (0,0,z), "rot": (-3+3*c(.72), 0, 0)}, "Neck": {"rot": (-3-5*c(.60), 0, 0)}, "Head": {"rot": (4+5*c(.66), 0, 0)}, "Jaw": {"rot": (-2+3*c(.2), 0, 0)}, "LegR": {"rot": (3-3*c(.72), 0, 0)}, "LegL": {"rot": (3-3*c(.72), 0, 0)}, "Tail": {"rot": (4+7*c(.80), 0, 4*c(.1))}, "Tip": {"rot": (4+11*c(.98), 0, 8*c(.3))},
            "WingR": {"rot": (5*c(.27),-a,-3*c(.25))}, "WingL": {"rot": (5*c(.27),a,3*c(.25))}, "HandR": {"rot": (0,-b,0)}, "HandL": {"rot": (0,b,0)}, "HindR": {"rot": (0,-h,0)}, "HindL": {"rot": (0,h,0)}, "Cage": {"loc": (0,0,z), "rot": (5*c(.35), 3*c(.1), 4*c(.4))}, "Orcs": {"loc": (0,0,.012+.012*math.cos(2*W2*(p-.6))), "rot": (2*c(.6),0,5*c(.8))}}
    r.bake("walk", T, fly); B = fly(0); r.bake("idle", T, fly); g = lambda t, k, *ks, end=.8: {"rot": K(t, (0,B[k]["rot"]), *ks, *([(end,B[k]["rot"])] if end else []))}
    pair = lambda t, a, b, end=.8: {a+"R": g(t,a+"R",*b,end=end), a+"L": g(t,a+"L",*[(x[0],(x[1][0],-x[1][1],-x[1][2]),*x[2:]) for x in b],end=end)}
    def atk(t):          # rises over whoever it is, all four wings open, the frill up, and comes down with jaws and cage
        lo = K(t,(0,B["Body"]["loc"]),(.26,(0,-.18,.22)),(.4,(0,.30,-.06),"i"),(.54,(0,.30,-.04)),(.8,B["Body"]["loc"]))
        return {"Body": {"loc": lo, **g(t,"Body",(.26,(22,0,0)),(.4,(-12,0,0),"i"),(.54,(-10,0,0)))}, "Neck": g(t,"Neck",(.26,(26,0,0)),(.4,(-48,0,0),"i"),(.54,(-46,0,0))), "Head": g(t,"Head",(.26,(-30,0,0)),(.4,(26,0,0),"i"),(.54,(24,0,0))), "Jaw": g(t,"Jaw",(.22,(-10,0,0)),(.33,(-42,0,0)),(.4,(4,0,0),"i"),(.54,(4,0,0))),
            "LegR": g(t,"LegR",(.26,(-22,0,0)),(.4,(12,0,0),"i"),(.54,(10,0,0))), "LegL": g(t,"LegL",(.26,(-22,0,0)),(.4,(12,0,0),"i"),(.54,(10,0,0))), "Cage": {"loc": lo, **g(t,"Cage",(.26,(20,0,0)),(.42,(-24,0,0),"i"),(.60,(10,0,0)))}, "Orcs": {"loc": (0,0,.02)}, "Tail": g(t,"Tail",(.26,(26,0,0)),(.42,(-22,0,0),"o"),(.56,(-14,0,0))), "Tip": g(t,"Tip",(.28,(30,0,0)),(.44,(-30,0,0),"o"),(.58,(-10,0,0))),
            **pair(t,"Wing",((.24,(0,-52,-6)),(.4,(0,20,10),"i"),(.56,(0,-14,0)))), **pair(t,"Hand",((.24,(0,-18,0)),(.31,(0,-30,0)),(.42,(0,26,0),"i"),(.58,(0,-6,0)))), **pair(t,"Hind",((.27,(0,-46,0)),(.43,(0,22,0),"i"),(.58,(0,-8,0))))}
    r.bake("attack", .8, atk)
    def dth(t):          # the cage strikes first and rolls aside, she comes down over it, four wings spread flat
        P = {"Body": {"loc": K(t,(0,B["Body"]["loc"]),(.14,(0,-.08,.10),"o"),(.52,(0,.08,-1.10),"i"),(.61,(0,.10,-1.02),"o"),(.70,(0,.10,-1.12),"i")), **g(t,"Body",(.14,(20,-10,0),"o"),(.52,(-10,14,12),"i"),(.61,(0,11,12),"o"),(.70,(-5,12,13)),end=0)}, "Neck": g(t,"Neck",(.14,(24,0,0),"o"),(.52,(10,0,10)),(.70,(-60,0,24),"i"),(.77,(-54,0,24),"o"),(.84,(-60,0,24),"i"),end=0), "Head": g(t,"Head",(.14,(20,0,0),"o"),(.52,(-20,0,0)),(.70,(46,0,16),"i"),(.84,(50,0,20)),end=0), "Jaw": g(t,"Jaw",(.14,(-34,0,0),"o"),(.6,(-20,0,0)),(.8,(-16,0,0)),end=0),
            "LegR": g(t,"LegR",(.2,(20,0,0)),(.52,(-60,-20,0),"i"),(.7,(-74,-24,0)),end=0), "LegL": g(t,"LegL",(.2,(10,0,0)),(.52,(-50,30,0),"i"),(.7,(-70,36,0)),end=0), "Tail": g(t,"Tail",(.2,(-20,0,0)),(.52,(30,0,-10)),(.72,(4,0,-16),"i"),end=0), "Tip": g(t,"Tip",(.2,(-30,0,0)),(.56,(44,0,-10)),(.80,(-4,0,-26),"i"),end=0),
            "Cage": {"loc": K(t,(0,B["Cage"]["loc"]),(.16,(-.10,.05,.04)),(.42,(-.80,.62,-.48),"i"),(.50,(-1.0,.70,-.42),"o"),(.60,(-1.22,.76,-.50),"i")), "rot": K(t,(0,B["Cage"]["rot"]),(.16,(8,10,0)),(.42,(-20,-62,0),"i"),(.60,(-24,-84,0)),(.74,(-24,-78,0)))}, "Orcs": {"loc": (0,0,.0)}, **pair(t,"Wing",((.2,(0,-66,0),"o"),(.52,(0,-34,0)),(.68,(0,10,-10),"i")),0), **pair(t,"Hand",((.2,(0,-40,0),"o"),(.54,(0,-34,0)),(.74,(0,6,0),"i")),0), **pair(t,"Hind",((.2,(0,-60,0),"o"),(.54,(0,-30,0)),(.74,(0,6,0),"i")),0)}
        r.settle(P, ["Body","Neck","Head","Jaw"], {}); z = r.low(P, ["Cage","Shut"])
        if z < 0: l = P["Cage"]["loc"]; P["Cage"]["loc"] = (l[0],l[1],l[2]-z)
        for k, d in (("Tail",-1.5),("Tip",-1.5),("LegR",-2),("LegL",-2)):
            for _ in range(60):
                if r.low(P, [k]) > -.012: break
                a = P[k]["rot"]; P[k]["rot"] = (a[0]+d,a[1],a[2])
        if t > .3: drape(r, P, (("WingR",1,0),("HandR",1,0),("WingL",-1,0),("HandL",-1,0),("HindR",1,0),("HindL",-1,0)))
        return P
    r.bake("death", .9, dth)
    finish("wyvern_queen", 2.9, [("walk",T),("attack",.8),("death",.9)], (.0,.60,2.3), 1.2, gap=5.2)
if __name__ == "__main__": wyvern_queen()
