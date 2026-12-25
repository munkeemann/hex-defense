"""The Troll King, a mini boss of the Fifty Nights.   python art/build.py troll_king.py [--film] [--look] [--out=folder]
One idea: a hill that has stood up. On his back moss, toadstools and a circle of standing stones, which is his crown from afar; he goes on his knuckles and on an uprooted tree.
The sign of his trick: the part "Runes" (the letters on the stones, the glowing caps in the moss) lights up while he heals (game/scripts/boss/troll_king.gd).
Same rules as units.py (rig, clips, +Y is the front, the creature's right hand is +X); a blow lands at 0.4 s of "attack"."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units2 import *
import units
OUT = next((a[6:] for a in ARGS if a.startswith("--out=")), None)          # pictures of --film and --look go there
if OUT: units.SHOTS = OUT
def troll_king():
    reset(); G, D, LT = "8496a5", "61717f", "aebcbf"; M, ML, MD = "7fa534", "a5c84a", "557a2a"; ST, SL, SD = "b4b0a8", "d6d2c8", "85817c"; BK, BL, BD = "6d4a31", "8f6643", "4a3122"; GO, GD = "f0bd3c", "b07a22"
    skin = lambda c, n: mix(G, D, max(0, min(1, (.50-c.z)*1.6))) if n.z < .6 else mix(G, LT, .35)
    moss = lambda c, n: mix(MD, ML, max(0, min(1, .25+.55*n.z+.55*noise.noise(c*9))))
    HZ = lambda x, y: .985-.95*(x*x)-1.35*(y+.10)**2          # how high the hill is
    body = [loft([(.23,.165,.13,0,-.02),(.31,.225,(.175,.155),0,-.01),(.42,.262,(.225,.175),0,.01),(.54,.285,(.225,.205),0,.02),(.66,.335,(.205,.255),0,.02),(.77,.350,(.170,.295),0,.0),(.87,.300,(.130,.270),0,-.03),(.94,.18,(.07,.18),0,-.07),(.965,.06,.06,0,-.09)], skin, 14, sq=2.15),
        loft([(.30,.12,.03,0,.135),(.38,.175,.065,0,.165),(.47,.185,.065,0,.185),(.56,.150,.05,0,.185),(.61,.08,.02,0,.180)], LT, 9, sq=2.3), *both(stack([(-.120,.030),(-.050,.075),(.070,.072),(.125,.020),(.110,-.050),(.030,-.085),(-.075,-.075),(-.118,-.030)], [(1,-.02),(1,.010),(.74,.034)], [LT,G,LT,LT], loc=(.130,.195,.655), rot=(8,0,-18), bend=1.4)),
        tube([(0,.06,.74),(0,.20,.76),(0,.29,.75)], [.17,.155,.13], D, 10)]
    # the hill: two lumps of moss, a fringe that hangs over shoulders and back
    body += [place(new_moss, (0,0,0)) for new_moss in (ball(.36, (0,-.085,.775), moss, (1.03,.86,.66), 3, .16, 3), ball(.17, (.215,-.02,.845), moss, (1.1,1,.62), 2, .2, 8), ball(.18, (-.215,-.03,.840), moss, (1.1,1,.62), 2, .2, 5))]
    R = random.Random(8)
    for i, a in enumerate(range(168,373,17)):
        c, q = math.cos(R_(a)), math.sin(R_(a)); L = R.uniform(.16,.30); body.append(tube([(.33*c,.285*q-.05,.80),(.385*c,.335*q-.05,.72),(.385*c,.335*q-.05,.72-L*.6),(.36*c,.315*q-.05,.72-L)], [.055,.062,.045,0], (M, MD, ML)[i % 3], 5))
    # standing stones, the tallest behind: a crown one sees from the castle
    runes = []; STONES = ((186,.20,.17,-8),(226,.215,.235,-5),(270,.22,.31,0),(314,.215,.245,6),(354,.20,.18,9))
    for i, (a, r_, h, tilt) in enumerate(STONES):
        x, y = r_*math.cos(R_(a))*1.12, r_*math.sin(R_(a))-.075; z = HZ(x, y)-.05; turn = a+90; w = .115 if i != 2 else .135
        o = box((w,.070,h+.05), (0,0,0), lambda c, n, h=h: col(SL) if n.z > .5 else mix(ST, SD, max(0, .7-c.z/h)), bevel=.014, taper=.78); vary(o, .09, i); lean = (8,tilt,turn)
        body.append(place(o, (x,y,z), lean)); cap = ball(.052, (0,0,h+.045), moss, (1.0,.75,.5), 1, .2, i); body.append(place(cap, (x,y,z), lean))
        for side in (1, -1):          # one letter to each side, thick enough for a hundred paces
            k = h/.24; zig = [(-.018,.35*h),(.020,.52*h),(-.016,.66*h),(.018,.84*h)]
            runes.append(place(tube([(p, side*(.039-.011*q/h), q+.02) for p, q in zig], .0095*min(1.25,k), "fff"*2, 4, "glow_lich"), (x,y,z), lean)); runes.append(place(tube([(-.026,side*(.036),.24*h+.02),(.028,side*.036,.30*h+.02)], .0085, "fff"*2, 4, "glow_lich"), (x,y,z), lean))
    def shroom(x, y, k, kind="vc", c="c93a2c"):
        z = HZ(x, y)-.03; g = [lathe([(.020*k,0),(.015*k,.07*k)], (x,y,z), "efe6d0", 6, bevel=0), lathe([(.030*k,.055*k),(.060*k,.060*k),(.050*k,.090*k),(.026*k,.112*k),(0,.118*k)], (x,y,z), c, 8, bevel=0, kind=kind)]
        if kind == "vc": g += [ball(.011*k, (x+dx*k,y+dy*k,z+.092*k+dz*k), "f6f0e0", (1,1,.6), 0) for dx, dy, dz in ((.030,.0,.008),(-.020,.026,.008),(-.012,-.030,.008))]
        return g
    body += shroom(.105,-.255,1.25)+shroom(-.275,.060,1.15)+shroom(-.05,.045,.95)+shroom(.300,.02,.95)
    for x, y, k in ((.03,-.02,.75),(.13,.035,.6),(-.15,-.04,.7),(-.10,-.31,.8),(.24,-.20,.65)): g = shroom(x, y, k, "glow_lich", "fff"*2); body.append(g[0]); runes.append(g[1])
    # a belt of root, a cloth of hide, bark plates
    body += [loft([(.300,.232,(.182,.162),0,-.01),(.310,.252,(.200,.180),0,-.01),(.352,.262,(.216,.186),0,-.005),(.362,.244,(.200,.170),0,-.005)], BK, 12, sq=2.2), stack([(-.115,0),(.115,0),(.130,-.13),(.07,-.20),(.02,-.155),(-.04,-.215),(-.09,-.16),(-.13,-.18)], [(1,0),(1,.018)], [BD,BD,BK], loc=(0,.185,.330), rot=(10,0,0)), stack([(-.125,0),(.125,0),(.135,-.14),(.05,-.20),(-.02,-.15),(-.10,-.19)], [(1,0),(1,.018)], [BD,BD,BK], loc=(0,-.165,.330), rot=(8,0,180)),
        stack([(math.cos(R_(30*i+15)),math.sin(R_(30*i+15))) for i in range(12)], [(.062,0),(.066,.018),(.050,.026),(.020,.022)], [GD,GO,GO,GD,GO], "metal", (0,.205,.332))]
    # head: low and forward, a nose like a root, a beard of moss, a heavy gold ring with five points
    ear = [(0,-.03),(.06,-.045),(.15,-.03),(.215,-.085),(.17,.03),(.08,.055),(0,.035)]
    head = [loft([(-.075,.080,(.100,.06),0,.02),(-.045,.125,(.160,.08),0,.015),(.010,.140,(.162,.10),0,.01),(.065,.122,(.125,.115)),(.115,.112,(.108,.122)),(.170,.098,(.092,.112)),(.210,.066,(.060,.080)),(.226,.02,.03)], G, 12, sq=2.3), bx((.120,.03,.016), (0,.156,.012), "2f2226", bevel=0),
        *both(tube([(.066,.150,-.008),(.100,.190,.020),(.106,.200,.075),(.088,.196,.125)], [.026,.024,.016,0], "bone", 6), spike((.026,.166,.004),(.026,.170,.036),.011,"bone",4)), tube([(0,.090,.128),(0,.166,.098),(0,.205,.040),(0,.196,.010)], [.028,.044,.046,.026], mix(G,"b86f62",.50), 8), *both(bx((.036,.038,.032), (.036,.150,.030), mix(G,"b86f62",.32), bevel=0, taper=.7)),
        *both(bx((.115,.065,.044), (.054,.098,.122), D, (8,-14,-16), .012, (.9,.7)), tube([(.012,.142,.146),(.060,.132,.166),(.112,.080,.150)], [.012,.020,0], MD, 5), eye(.054,.112,.106,.052,.030,"glow_eye",20), stack(ear, [(1,-.014),(1,.007),(.6,.002,(.026,.0))], [G,G,D,mix(D,"a8565c",.5)], loc=(.104,-.02,.060), rot=(0,6,-34))),
        loft([(.158,.118,(.112,.132),0,.0),(.163,.128,(.122,.142),0,.0),(.200,.130,(.124,.144),0,.0),(.206,.118,(.112,.132),0,.0)], None, 12, "metal", sq=2.1, pal=[GD,GO,GD])]
    for a, h in ((90,.120),(38,.095),(142,.095),(-20,.080),(200,.080),(-75,.08),(255,.08)):
        c, q = math.cos(R_(a)), math.sin(R_(a)); head.append(stack([(-.036,0),(.036,0),(.020,h*.5),(0,h),(-.020,h*.5)], [(1,-.009),(1,.009)], [GD,GO,"ffe08a"], "metal", (.124*c,(.118 if q > 0 else .138)*q,.196), (-8,0,a-90)))
    head += [tube([(x,.125-.4*abs(x),-.045),(x*1.12,.165-.5*abs(x),-.12),(x*.95,.150-.5*abs(x),-.12-L)], [.036,.040,0], (M,MD,ML,MD,M,ML,MD)[i], 5) for i, (x, L) in enumerate(((-.115,.07),(-.078,.13),(-.038,.19),(.0,.23),(.040,.18),(.080,.14),(.115,.08)))]
    N = (0,.285,.735); head = grp(head, N, (4,0,0), 1.24)
    # arms as long as an ape's
    P0, E0, H0 = (.315,.030,.745), (.415,-.050,.480), (.405,.055,.120); hl = tuple(Vector(H0)-Vector(E0))
    up = lambda: [tube([(-.03,0,.03),(.040,-.020,-.09),(.100,-.080,-.265)], [.135,.140,.098], skin_a, 10)]
    skin_a = lambda c, n: mix(G, LT, .35) if n.z > .7 else col(G)
    def fo(): return [tube([(0,0,.02),(.006,.030,-.12),(.008,.070,-.24),(.010,.095,-.345)], [.100,.122,.108,.078], G, 10), *[tube([(.095*math.cos(R_(a)),.040+.095*math.sin(R_(a)),-.10),(.118*math.cos(R_(a)),.065+.115*math.sin(R_(a)),-.20),(.085*math.cos(R_(a)),.085+.085*math.sin(R_(a)),-.30)], [.030,.034,0], (M,MD,ML)[k % 3], 4) for k, a in enumerate((-10,-55,-100,-150,190))],
        loft([(-.320,.082,.082,.010,.092),(-.312,.096,.096,.010,.090),(-.270,.104,.104,.010,.080),(-.262,.090,.090,.010,.078)], None, 9, "metal", pal=[GD,GO,GD])]
    armR = grp(up(), P0); q0 = up(); armL = grp([mir(o) for o in q0], (-P0[0],P0[1],P0[2])); foreR = grp(fo()+grp(fist(.120, G, (0,0,0), dark=D), hl), E0); q1 = fo()+grp(fist(.128, G, (0,0,90), dark=D), hl); foreL = grp([mir(o) for o in q1], (-E0[0],E0[1],E0[2])); [bpy.data.objects.remove(o) for o in q0+q1]
    # the tree, roots up: origin where he grips it
    bark = lambda c, n: col((BK,BL,BD)[int((math.degrees(math.atan2(c.y,c.x))+180)/24+c.z*3) % 3]); GR = .30
    tree = [tube([(.01,0,-GR),(-.012,.008,-.18),(.012,0,.10),(-.006,.01,.38),(0,0,.62)], [.048,.054,.056,.068,.092], bark, 8), spike((0,0,-GR+.01),(0,0,-GR-.05),.046,BL,6), tube([(.03,0,.16),(.10,.02,.24),(.12,.03,.31)], [.026,.018,0], BD, 5), tube([(-.03,0,.27),(-.10,-.03,.33)], [.024,.012], BL, 5), ball(.125, (0,0,.67), "5b4030", (1,1,.8), 1, .3, 2), ball(.075, (.05,.05,.735), moss, (1.2,1.1,.6), 1, .2, 1)]
    for i in range(8):
        a = R_(45*i+10); L = (.15,.12,.14,.11)[i % 4]; c, q = math.cos(a), math.sin(a); c2, q2 = math.cos(a+.5), math.sin(a+.5)
        tree.append(tube([(.05*c,.05*q,.64),(.15*c,.15*q,.70+.03*(i % 2)),(.05*c+L*.72*c2,.05*q+L*.72*q2,.76-.05*(i % 3)),(.05*c+L*1.05*c2,.05*q+L*1.05*q2,.88-.14*(i % 3))], [.050,.040,.026,0], (BK,BL,BD)[i % 3], 5))
    GP = (H0[0],H0[1],H0[2]-.075); tree = grp(tree, GP)
    th = grp([tube([(0,0,.05),(.016,.022,-.06),(.020,.026,-.13)], [.145,.140,.112], G, 10)], (.145,0,.29)); sh = grp([tube([(0,0,.02),(.002,-.004,-.06),(0,-.010,-.12)], [.108,.102,.090], G, 9), *[spike((.10*math.cos(R_(a)),.10*math.sin(R_(a)),.0),(.115*math.cos(R_(a)),.115*math.sin(R_(a))-.01,-.10),.036,(MD,M)[k % 2],4) for k, a in enumerate((-20,-65,-115,-160))]], (.165,.026,.165))
    ft = grp([loft([(-.115,.062,.060,0,.060),(-.04,.088,.082,0,.082),(.05,.108,.066,0,.066),(.115,.112,.050,0,.050),(.140,.10,.034,0,.036)], G, 9, axis="y", sq=2.7), *[bx((.058,.085,.056), (x,.160-abs(x)*.35,0), G if i % 2 else D, (0,0,-x*170), .013, (.85,.7)) for i, x in enumerate((-.076,0,.076))], *[bx((.036,.026,.018), (x,.202-abs(x)*.35,.030), "bone", (-20,0,-x*170), 0) for x in (-.076,0,.076)]], (.165,0,0), (0,0,-14))
    Rig.most = 16; S = 2.92; m = lambda p: (-p[0],p[1],p[2])
    r = Rig(S, {"Body": (join(body,"Body"), None, (0,-.02,.34)), "Runes": (join(runes,"Runes"), "Body", (0,-.08,.90)), "Head": (join(head,"Head"), "Body", (0,.215,.750)), "ArmR": (join(armR,"ArmR"), "Body", P0), "ForeR": (join(foreR,"ForeR"), "ArmR", E0), "Tree": (join(tree,"Tree"), "ForeR", GP), "ArmL": (join(armL,"ArmL"), "Body", m(P0)), "ForeL": (join(foreL,"ForeL"), "ArmL", m(E0)), **legset(th, sh, ft, (.145,0,.29), (.165,.026,.165), (.165,-.006,.055), "Body")}, ball=.175, heel=.10)
    r.hp = {"R": Vector(H0), "L": Vector(m(H0))}; pR, pL = (.5,-1,-.1), (-.5,-1,-.1)
    T, Dd, s = 2.0, .46, .64; c, n = math.cos, math.sin
    def wk(t):          # foot and far fist together, the tree set down like a staff: the hill rolls from side to side
        p = (t/T) % 1; b = -c(2*W2*(p-.08)); kn = step(p+.52, .66, Dd, .10, 0, 0); tr = step(p+.02, .66, Dd, .075, 0, 0)
        return {"Body": {"loc": (.040*n(W2*(p-.02)), 0, -.020+.014*b), "rot": (-13+1.8*c(2*W2*(p-.12)), -5*n(W2*p), 7*c(W2*(p-.03)))}, "Head": {"rot": (11-2.5*c(2*W2*(p-.2)), 3*n(W2*p), -6*c(W2*(p-.05))+7*n(W2*(p-.1)))},
            "hands": {"R": ((.345,.262+tr[1]*.8,.435+tr[2]), pR), "L": ((-.330,.280+kn[1]*.8,.110+kn[2]), pL)}, "fix": {"Tree": (-tr[1]*26-3, -5, 0)}, "feet": {k: step(p+o, s, Dd, .085, 14, -26, 0, -22) for k, o in (("R",.5),("L",0))}}
    r.bake("walk", T, wk); print("NOTE troll_king walk speed %.2f" % (Dd*S/T)); I = wk(0); hR, hL, fT = I["hands"]["R"][0], I["hands"]["L"][0], I["fix"]["Tree"]; fR, fL = I["feet"]["R"], I["feet"]["L"]
    def idle(t):          # breathes like a cave; looks left and right
        p = t/3.0; b = n(W2*p); q = n(W2*p-.8)
        return {"Body": {"loc": (0,0,-.022+.006*b), "rot": (-11+1.6*b, 0, 1.5*q)}, "Head": {"rot": (8-2*q, 0, K(t,(0,0),(.5,0),(1.0,22),(1.6,22),(2.2,-18),(2.6,-18),(3.0,0)))}, "hands": {"R": ((.345,.262,.435), pR), "L": ((-.330,.280,.110), pL)}, "fix": {"Tree": (-3+q, -5, 0)}, "feet": {"R": (.01,-.05,0,0,-6), "L": (-.01,.05,0,0,6)}}
    r.bake("idle", 3.0, idle)
    def atk(t):          # up on his short legs, the tree high behind the stones, and the whole hill comes down with it
        g = lambda k, *ks: K(t, (0,I[k]["rot"]), *ks, (.8,I[k]["rot"]))
        return {"Body": {"loc": K(t, (0,I["Body"]["loc"]),(.25,(0,-.06,.012)),(.30,(0,-.06,.014)),(.4,(0,.09,-.055),"i"),(.56,(0,.09,-.060)),(.8,I["Body"]["loc"])), "rot": g("Body",(.25,(17,0,-12)),(.30,(19,0,-12)),(.4,(-30,0,10),"i"),(.46,(-27,0,10),"o"),(.56,(-29,0,10)))}, "Head": {"rot": g("Head",(.25,(-12,0,10)),(.4,(20,0,-6),"i"),(.56,(24,0,-6)))},
            "hands": {"R": (K(t, (0,hR),(.25,(.42,.02,1.10)),(.30,(.41,.0,1.12)),(.4,(.27,.62,.36),"i"),(.56,(.27,.62,.34)),(.68,(.45,.42,.42)),(.8,hR)), pR), "L": (K(t, (0,hL),(.25,(-.56,.30,.50)),(.4,(-.50,.36,.105),"i"),(.58,(-.50,.36,.105)),(.8,hL)), pL)},
            "fix": {"Tree": K(t, (0,fT),(.25,(38,8,0)),(.30,(42,8,0)),(.4,(-103,0,8),"i"),(.45,(-97,0,8),"o"),(.56,(-102,0,8)),(.68,(-50,4,4)),(.8,fT))},
            "feet": {"R": K(t, (0,fR),(.22,(.02,-.06,0,-6)),(.31,(.03,.04,.05,-8)),(.39,(.03,.08,0,4),"i"),(.42,(.03,.08,0,0)),(.6,(.03,.08,0,0)),(.7,(.02,fR[1]*.5,.03,-6)),(.8,fR)), "L": K(t, (0,fL),(.25,(-.02,-.02,0,-4)),(.4,(-.03,-.05,0,-20),"i"),(.56,(-.03,-.05,0,-20)),(.8,fL))}}
    r.bake("attack", .8, atk)
    def dth(t):          # the knees give, the hill comes down along the road on its face and lies there; the tree falls beside it
        g = lambda k, *ks: K(t, (0,I[k]["rot"]), *ks)
        P = {"Body": {"loc": K(t, (0,I["Body"]["loc"]),(.18,(0,-.07,.0),"o"),(.38,(0,-.02,-.12)),(.62,(0,.02,-.16),"i"),(.70,(0,.02,-.12),"o"),(.80,(0,.02,-.16),"i")), "rot": g("Body",(.18,(12,0,-10),"o"),(.38,(-12,5,4)),(.62,(-92,5,6),"i"),(.70,(-84,4,6),"o"),(.80,(-92,5,6),"i"))}, "Head": {"rot": g("Head",(.18,(24,0,12),"o"),(.42,(6,0,-6)),(.62,(76,0,-10),"i"),(.70,(58,6,-14)),(.82,(68,10,-24)))},
            "hands": {"L": (K(t, (0,hL),(.18,(-.50,.28,.44),"o"),(.42,(-.46,.52,.20)),(.66,(-.44,.66,.080),"i")), (-1,0,.6))}, "ArmR": {"rot": K(t, (0,(20,0,0)),(.18,(66,-24,0),"o"),(.40,(74,-18,0)),(.64,(150,-24,0),"i"),(.72,(144,-24,0),"o"),(.80,(150,-24,0),"i"))}, "ForeR": {"rot": K(t, (0,(30,0,0)),(.18,(40,0,0)),(.64,(16,0,0)))}, "settle": (["Body"], {"ArmR": ["ForeR"]}),
            "world": {"Tree": (K(t, (0,(hR[0],hR[1],hR[2]-.07)),(.20,(.50,.26,.56),"o"),(.62,(.56,.50,.12),"i"),(.69,(.56,.50,.18),"o"),(.78,(.56,.50,.11),"i")), K(t, (0,fT),(.20,(6,12,0)),(.62,(-84,0,-10),"i"),(.78,(-90,0,-12))))} if t > .03 else {}, **({} if t > .03 else {"fix": {"Tree": fT}}),
            "feet": {"R": K(t, (0,fR),(.38,(.02,-.08,0,-24)),(.62,(.04,-.26,.02,-80),"i"),(.84,(.04,-.27,.02,-84))), "L": K(t, (0,fL),(.38,(-.02,-.06,0,-20)),(.62,(-.04,-.22,.02,-78),"i"),(.84,(-.04,-.23,.02,-82)))}}
        if t < .02: P.pop("ArmR"); P.pop("ForeR"); P["hands"]["R"] = I["hands"]["R"]
        return P
    r.bake("death", .9, dth)
    finish("troll_king", 3.3, [("walk",T),("attack",.8),("death",.9),("idle",3.0)], (.02,.75,2.1), 1.5, gap=4.2)
if __name__ == "__main__": troll_king()
