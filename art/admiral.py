"""The Tide Admiral on his manta ray. After the owner's painting concept/round8/blue_4.jpg.
   python art/build.py admiral.py [--film] [--look] [--faces]          -> game/assets/units/admiral.glb; --faces: his pictures, raw (art/admiral_ui.py lays them into their frames)
He faces +Y, his right hand is +X, like everybody in units.py. The ray hangs a hand's breadth over the ground, he stands on her back. Clips: idle (4 s, one slow beat), cast (1 s, the blow is there at .52, as with the others), fly (3.2 s, deep beats, for a journey over the land).
Node Ray carries everything: whoever wants to move them moves the model."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import *
from craft import MB
W2 = 2*math.pi
SK, SKL, SKD = "84a7a0", "cde2cf", "4c727a"          # his skin: grey-green of the deep, pale on the beard, dark in the folds
CO, COL_, COD = "23457f", "3563a6", "16294f"; SI, SL, ST_ = "b9c6d2", "eaf1f5", "8493a4"; BR, BRL = "cf9b45", "f3cf7c"          # sea leather, silver hems, brass
CR, CRL, CRD = "e8583f", "ff9c78", "b8362c"; BA, BAL, BAD_ = "c9b898", "ece0c6", "8a7860"          # coral, barnacles
RT, RL_, RD_, RB, PEARL = "5389a4", "98cbd6", "2c5877", "d3e2e2", "e6f2f2"          # the ray: back, edges, spine, belly, the pale marks on her shoulders
WA, WAL = "a6e6ee", "e8fbfb"
def spline(P, n):
    """a soft line through the points, n+1 of them"""
    P = [Vector(p) for p in P]; Q = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; out = []
    for k in range(n+1):
        t = k/n*(len(P)-1); i = min(int(t), len(P)-2); u = t-i; a, b, c, d = Q[i:i+4]; out.append(tuple(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)))
    return out
def tentacle(P, r, n=10, sides=7, tip=.007, seed=0):
    R = random.Random(seed); q = spline(P, n); rr = [r*(1-.9*(k/n)**1.35)+tip*(k/n) for k in range(n)]+[0]
    return tube(q, rr, lambda c, m: mix(mix(SK, SKL, max(0, min(1, .45+.55*m.z+.25*m.y))), SKD, .45 if R.random() < .13 else .12*R.random()), sides)
def barnacle(at, r, d):
    q = Vector(d).to_track_quat("Z", "Y").to_euler(); return place(lathe([(r,0),(r*.80,r*.62),(r*.46,r*.92),(r*.34,r*.86),(r*.28,r*.40)], (0,0,0), lambda p, n: col(BAD_ if p.xy.length < r*.36 and p.z < r*.8 else BAL if n.z > .45 else BA), 7, bevel=0), at, [D_(a) for a in q])
def scales(f, nu, nv, w, h, cs=(SI, SL, ST_), lift=.010, seed=1):
    """silver scales in rows like shingles over a surface f(u, v) -> (point, outward); v runs down"""
    mb = MB(); R = random.Random(seed)
    for j in range(nv-1, -1, -1):
        for i in range(nu+(j % 2)):
            u = (i+(0 if j % 2 else .5))/nu; v = (j+.2)/nv; p, n = f(min(1, max(0, u)), v); p, n = Vector(p), Vector(n).normalized(); s = n.cross(Vector((0,0,1))).normalized(); d = s.cross(n).normalized(); d = -d if d.z > 0 else d; c = col(cs[R.randrange(len(cs))]); k = R.uniform(.9, 1.1); c = tuple(min(1, x*k) for x in c); o = n*lift
            a, b, e, g, t = p-s*w/2, p+s*w/2, p+s*w*.46+d*h*.55+o, p-s*w*.46+d*h*.55+o, p+d*h+o*1.1; m = p+d*h*.4+o*1.9
            for q in ((a, b, m), (b, e, m), (e, t, m), (t, g, m), (g, a, m)): mb.face(q, tuple(x*(1.12 if q[0] in (a, b) else .92) for x in c), n)
    return mb.obj("metal", "scales")
def sabre():
    """grown, not forged: a broad curved blade of red coral with a pale edge, a guard of branches round the hand; the grip runs along Z through the origin, the flat looks to Y"""
    P = [(-.034,.06),(-.040,.16),(-.046,.30),(-.040,.42),(-.066,.50),(-.052,.60),(.010,.76),(.052,.62),(.060,.48),(.044,.32),(.036,.18),(.034,.06)]
    E_ = [(-.022,.08),(-.026,.18),(-.030,.31),(-.022,.43),(-.040,.51),(-.030,.60),(.010,.70),(.030,.60),(.034,.47),(.020,.32),(.016,.18),(.018,.08)]
    b = [stack(P, [(1,-.011),(1,.011)], ["f0c0a8","fbe3d6","f0c0a8"])]
    for s in (1,-1): b.append(stack(E_, [(1,s*.009),(1,s*.019)], [CR,CRD,CRL if s > 0 else CR]))
    b += [tube([(0,0,-.075),(0,0,.045)], [.021,.020], CRD, 7), ball(.034, (0,0,-.092), CR, (1,1,.85), 1), tube([(-.075,0,.085),(-.045,0,.050),(0,0,.048),(.055,0,.050),(.095,0,.080),(.110,0,.120)], [0,.020,.024,.022,.015,0], CR, 6)]
    b += [tube([(.045,0,.050),(.088,.004,.010),(.090,.004,-.050),(.050,0,-.095),(0,0,-.098)], [.017,.017,.015,.016,.014], CR, 6), tube([(.088,0,.0),(.122,0,-.012),(.135,0,-.040)], [.011,.009,0], CRL, 5), tube([(.080,0,-.062),(.108,0,-.085),(.110,0,-.110)], [.010,.008,0], CRL, 5), tube([(-.045,0,.052),(-.075,.0,.035),(-.090,0,.045)], [.012,.010,0], CRL, 5)]
    return b
# ------------------------------------------------------------------ the ray
LEAD = ((0,.46),(.12,.46),(.21,.43),(.32,.355),(.50,.275),(.70,.150),(.88,-.010),(1.0,-.170),(1.08,-.320)); TRAIL = ((0,-.47),(.12,-.45),(.21,-.40),(.32,-.345),(.50,-.275),(.70,-.255),(.88,-.275),(1.0,-.320),(1.08,-.370))
THICK = ((0,.105),(.12,.102),(.21,.088),(.32,.064),(.50,.040),(.70,.026),(.88,.017),(1.0,.012),(1.08,.004)); LIFT = ((0,0),(.32,.004),(.50,.024),(.70,.070),(.88,.140),(1.0,.200),(1.08,.245))
L_ = lambda T, x: K(x, *[(a, b, "l") for a, b in T])
def slab(x0, x1, n, sides=18, cap=(False, False)):
    """the ray between two places of her span: lens-shaped sections, the back higher than the belly"""
    S = []
    for i in range(n+1):
        x = x0+(x1-x0)*i/n; a = abs(x); y0, y1, t, z = L_(LEAD, a), L_(TRAIL, a), L_(THICK, a), L_(LIFT, a); k = .55 if (i == 0 and cap[0]) or (i == n and cap[1]) else 1; S.append((x, (y0-y1)/2, (t*k, t*.72*k), (y0+y1)/2, z))
    def c(p, m):          # asked at the corners, not at the faces: her marks run softly
        a = abs(p.x); y0, y1 = L_(LEAD, a), L_(TRAIL, a); v = (y0-p.y)/max(.01, y0-y1)
        if m.z < -.15: return mix(RB, RT, min(1, max(0, a-.5)*1.1))
        q = mix(RT, RD_, max(0, 1-a*3.0)*.6); q = mix(q, RL_, .85*max(sm((.16-v)/.16), sm((v-.86)/.14), sm((a-.86)/.22)))
        mark = sm((a-.13)/.10)*sm((.66-a)/.16)*(1-min(1, abs(p.y+.36*a-.215)/.095)**2)          # the pale marks every ray wears on her shoulders
        return mix(q, PEARL, max(0, mark)*.95)
    o = loft(S, "ffffff", sides, axis="x", sq=2.0); me = o.data; la = me.color_attributes["Col"].data
    for f in me.polygons:
        for l in f.loop_indices: la[l].color = (*c(me.vertices[me.loops[l].vertex_index].co, f.normal)[:3], 1)
    return o
def ray():
    out = [slab(-.34, .34, 16, 28), loft([(.415,.150,(.030,.026)),(.470,.158,(.034,.030)),(.482,.140,(.024,.022))], "16283a", 14, axis="y", loc=(0,0,.010)), loft([(.405,.185,(.052,.046)),(.455,.186,(.050,.044)),(.476,.168,(.040,.036)),(.470,.150,(.030,.028))], lambda c, n: mix(RT, RL_, .6), 14, axis="y", loc=(0,0,.010))]
    for s in (1,-1):          # head fins, rolled a little inward; the calm eye at their root
        f = lambda u, v, s=s: (s*(.205+.030*math.sin(math.pi*v)-.050*v*v+.026*math.sin(math.pi*(u-.5))*v), .400+.285*v, .012-.050*v*v+(u-.5)*(.110-.030*v)); out.append(sheet(f, 3, 6, .020, lambda u, v: mix(RT, RL_, .25+.6*v), lambda u, v: RL_))
        out += [ball(.036, (s*.232,.385,.030), RD_, (.9,1.2,.9), 2), ball(.022, (s*.254,.392,.036), "0c1420", (.7,1,.9), 2), ball(.0065, (s*.268,.400,.045), "ffffff", detail=1)]
        out += [tube(spline([(s*.055,.18,.098),(s*.050,.0,.106),(s*.040,-.22,.096)], 5), [0,.010,.012,.012,.010,0], RL_, 5)]
    for x, y, r in ((.25,-.20,.030),(.29,-.15,.020),(-.27,-.22,.026),(-.235,-.27,.018),(.30,-.215,.017)): out.append(barnacle((x,y,L_(THICK,abs(x))*.80), r, (x*.4,-.1,1)))
    return out
def whip():
    """the tail, and before it a small fin"""
    return [tube(spline([(0,-.40,.0),(0,-.62,.015),(.03,-.86,.10),(.09,-1.03,.27),(.19,-1.08,.47),(.30,-1.02,.62)], 13), [.050,.044,.037,.032,.028,.025,.022,.019,.017,.015,.012,.010,.007,0], lambda c, n: mix(RD_, RL_, max(0, n.z)*.7), 7), stack([(-.10,0),(.02,.105),(.055,.095),(.075,0)], [(1,-.012),(1,.012)], [RT,RL_,RT], loc=(0,-.47,.045), rot=(0,0,-90))]
def spray(s):
    """water she drags along from the tip of a wing: a thin curl and three drops"""
    y = -.33; return [tube(spline([(1.05,y-.02,.235),(1.10,y-.15,.25),(1.10,y-.32,.215),(1.02,y-.44,.23),(.95,y-.43,.285),(.97,y-.36,.30)], 11), [0,.012,.019,.023,.024,.022,.019,.016,.013,.010,.007,0], lambda c, n: mix(WA, WAL, max(0, n.z)), 6), *[ball(r, p, WAL, detail=1) for r, p in ((.019,(1.14,y-.42,.20)),(.013,(1.02,y-.55,.21)),(.011,(1.17,y-.22,.29)))]]
# ------------------------------------------------------------------ he
def head_():
    h = [loft([(-.055,.052,(.05,.05),0,.01),(-.01,.094,(.092,.086),0,.006),(.045,.108,(.106,.108)),(.10,.108,(.104,.118)),(.150,.102,(.096,.118),0,-.004),(.200,.082,(.074,.098),0,-.010),(.235,.045,(.040,.055),0,-.016),(.247,.012,.012,0,-.018)], lambda c, n: mix(SK, SKL, max(0, n.z)*.45), 14, sq=2.2),
        tube([(0,.098,.128),(0,.138,.092),(0,.158,.058),(0,.140,.040)], [.020,.028,.030,.014], mix(SK, SKL, .25), 7), *both(ball(.018, (.024,.122,.052), SK, detail=1)),
        *both(tube(spline([(.006,.112,.126),(.034,.112,.122),(.066,.100,.138),(.092,.070,.158),(.112,.030,.176)], 6), [.014,.025,.029,.027,.022,.014,0], lambda c, n: mix(SK, SKL, max(0, n.z)*.5), 7), ball(.030, (.050,.074,.096), SKD, (1.05,.8,.85), 2), ball(.0180, (.050,.0925,.098), "eef3e2", (1,.7,.9), 2), ball(.0098, (.0475,.1055,.0965), "2f86c0", (1,.6,1), 2), ball(.0050, (.047,.1110,.0965), "0b1626", (1,.6,1), 1), ball(.0215, (.050,.0890,.1050), SK, (1.12,.88,.72), 2), ball(.0200, (.050,.0880,.0830), SK, (1.1,.8,.42), 1), ball(.040, (.066,.062,.050), SK, (1.15,.85,.85), 2)),
        *[tube(spline([(-.045,.108-.002*k,.160+.022*k),(0,.113-.004*k,.166+.022*k),(.045,.108-.002*k,.160+.022*k)], 4), [0,.007,.008,.007,0], SK, 4) for k in range(2)]]
    for x, y1, z1 in ((0,-.165,.10),(.040,-.155,.075),(-.040,-.155,.075),(.076,-.125,.05),(-.076,-.125,.05)):          # ridges that run back over his skull, like short arms of a squid laid flat
        h.append(tube(spline([(x*.55,.070-abs(x)*.25,.188-abs(x)*.1),(x*.95,.010,.246-abs(x)*.45),(x*1.25,-.080,.222-abs(x)*.5),(x*1.3,y1+.02,.135),(x*1.2,y1-.02,z1-.05)], 7), [.010,.022,.027,.029,.027,.023,.016,0], lambda c, n, x=x: mix(SKD if x else mix(SK, SKD, .4), SKL, max(0, n.z)*.45), 6))
    for s in (1,-1):          # ears like the fins of a perch: three rays, skin between them
        O = Vector((s*.100,-.005,.085)); T = [Vector(p) for p in ((s*.235,-.045,.225),(s*.250,-.060,.120),(s*.215,-.060,.035))]
        for a, b in zip(T, T[1:]): h.append(sheet(lambda u, v, a=a, b=b: tuple(O.lerp(a.lerp(b, u), v*(1-.20*math.sin(math.pi*u)))), 2, 3, .007, lambda u, v: mix("e09a7c", SK, .25+.45*(1-v)), lambda u, v: mix("d98d72", SKD, .3)))
        for t in T: h.append(tube([tuple(O), tuple(O.lerp(t, .55)), tuple(t+(t-O)*.10)], [.014,.010,0], SK, 5))
    return h
def beard_():
    """seven thick arms, no two alike; an eighth, on his left, is a part of its own and never keeps still"""
    b = [loft([(-.075,.045,(.050,.02),0,.085),(-.030,.082,(.070,.05),0,.055),(.020,.096,(.070,.07),0,.030),(.050,.086,(.034,.06),0,.030)], lambda c, n: mix(SK, SKL, .35), 12, sq=2.2), tube([(-.040,.140,.022),(0,.148,.030),(.040,.140,.022)], [.007,.009,.007], SKD, 5),
        *both(tentacle([(.010,.146,.052),(.048,.142,.036),(.082,.118,-.010),(.092,.124,-.090),(.086,.170,-.170),(.112,.192,-.200),(.132,.176,-.176)], .029, 11, 7, seed=3))]
    b += [tentacle([(0,.105,-.015),(0,.150,-.10),(.010,.176,-.24),(-.012,.182,-.37),(.018,.190,-.46),(.056,.200,-.455),(.052,.202,-.415)], .044, 13, 8, seed=1), tentacle([(.042,.102,-.010),(.054,.146,-.10),(.062,.172,-.22),(.082,.180,-.32),(.124,.186,-.345),(.140,.188,-.305),(.118,.188,-.292)], .040, 12, 8, seed=2),
        tentacle([(-.042,.102,-.010),(-.054,.146,-.10),(-.060,.170,-.23),(-.048,.182,-.35),(-.082,.190,-.415),(-.118,.194,-.385),(-.100,.194,-.355)], .040, 12, 8, seed=4), tentacle([(.074,.080,.0),(.100,.112,-.09),(.112,.146,-.18),(.140,.156,-.235),(.172,.150,-.215)], .033, 10, 7, seed=6), tentacle([(-.074,.080,.0),(-.100,.112,-.09),(-.108,.148,-.19),(-.128,.164,-.265),(-.166,.160,-.262),(-.166,.158,-.226)], .033, 11, 7, seed=7)]
    return b
def curl_(): return [tentacle([(-.070,.100,.010),(-.125,.128,-.035),(-.185,.138,-.040),(-.250,.130,.010),(-.292,.122,.075),(-.268,.120,.122),(-.232,.122,.104)], .029, 12, 7, seed=5)]
def foot(s, at, yaw):
    """broad, webbed, with claws"""
    f = [ball(.050, (0,-.005,.045), SK, (.9,1.1,.95), 2)]; T = [(-.075,.150),(-.018,.180),(.050,.165)]
    for x, y in T: f += [tube([(x*.2,.02,.050),(x*.65,y*.60,.045),(x,y,.018)], [.034,.027,.017], lambda c, n: mix(SK, SKL, max(0, n.z)*.35), 6), spike((x*1.0,y-.008,.020),(x*1.18,y+.042,.004),.012,"2c3a40",4)]
    for a, b in zip(T, T[1:]): f.append(sheet(lambda u, v, a=a, b=b: (v*(a[0]+(b[0]-a[0])*u)*.9, .01+v*(a[1]+(b[1]-a[1])*u)*(.86-.18*math.sin(math.pi*u)), .034-.018*v), 2, 2, .008, mix(SK, SKD, .45)))
    return grp([mir(o) for o in f] if s < 0 else f, at, (0,0,yaw))
def admiral():
    reset(); HZ = .30; DZ = HZ+.088; DY = -.045; D = Vector((0,DY,DZ)); q3 = lambda p: tuple(Vector(p)+D); up_ = lambda L: grp(L, tuple(D))
    # ---- legs: wide on her back as on a deck, short breeches with a torn hem, bare webbed feet
    def leg(s, x, y, yaw):
        g = [tube([(s*.085,0,.40),(s*x*.9,y*.7,.27),(s*x,y,.150)], [.088,.082,.066], "3a3a44", 9), loft([(.128,.076,.076,s*x,y),(.140,.084,.084,s*x,y),(.172,.080,.080,s*x,y),(.180,.066,.066,s*x,y)], "6d5844", 9), tube([(s*x,y,.160),(s*x,y-.004,.055)], [.050,.044], SK, 8)]
        return g+foot(s, (s*x,y,-.004), yaw)
    legs = leg(1, .155, .045, -24)+leg(-1, .150, -.035, 22)+[loft([(.33,.165,.130),(.40,.185,.150),(.45,.180,.148)], "2c2f3a", 12)]
    # ---- the coat: sea leather to the shins, open in front, silver at the hems, eaten by salt below
    def skirt_(u, v):
        a = R_(118+304*u); i = round(u*18); r = (.196+.125*v**1.15)*(1+(.055*v)*(1 if i % 2 else -1)); j = .018*math.sin(i*2.7)*v+.012*(i % 3-1)*v; return (r*math.cos(a), .84*r*math.sin(a)-.030*v, .435-(.335+.0*u)*v+j)
    coat = [sheet(skirt_, 18, 6, .016, lambda u, v: SI if u < .06 or u > .94 else (ST_ if v > .84 else mix(CO, COL_, .55) if int(u*18) % 2 else CO), lambda u, v: "3a4a5c")]
    for i, (a, v, r) in enumerate(((150,.80,.022),(162,.70,.015),(158,.90,.017),(395,.82,.022),(386,.72,.014),(300,.86,.020),(286,.78,.014),(240,.84,.018),(205,.80,.015))): u = (a-118)/304; p = Vector(skirt_(u, v)); o = Vector((math.cos(R_(a)),math.sin(R_(a)),.1)); coat.append(barnacle(tuple(p+o*.006), r, o))
    for u in (.12,.88):          # pockets with a flap
        p = Vector(skirt_(u, .30)); a = 118+304*u; coat.append(place(stack([(-.050,.030),(.050,.030),(.052,-.030),(0,-.044),(-.052,-.030)], [(1,-.01),(1,.012),(.82,.016)], [SI,SI,SI,CO], bend=1.5), (p.x*1.03,p.y*1.03,p.z), (0,0,a-90)))
    # ---- the body: scale shirt between the open fronts, broad belt, brass and silver
    BX = lambda z: L_(((.40,.178),(.50,.196),(.60,.222),(.68,.222),(.75,.165),(.80,.10)), z); BY = lambda z: L_(((.40,.150),(.50,.166),(.60,.176),(.68,.160),(.75,.125),(.80,.08)), z)
    body = [loft([(z, BX(z), BY(z)) for z in (.40,.45,.52,.60,.66,.71,.76,.80)], lambda c, n: mix(CO, COL_, max(0, n.z)*.6+(.25 if n.y < -.5 else 0)), 16, sq=2.25)]
    def chest(u, v): a = R_(122-64*u); z = .735-.30*v; r = 1.035; return (r*BX(z)*math.cos(a), r*BY(z)*math.sin(a)+.004, z), (math.cos(a), math.sin(a), .05)
    body.append(scales(chest, 5, 8, .056, .062)); body.append(scales(lambda u, v: (((u-.5)*.17, .150+.030*v, .392-.135*v), (0,1,.15)), 3, 3, .060, .064, seed=4))
    for s in (1,-1):          # the fronts of the coat, turned back, with two rows of buttons
        F = lambda u, v, s=s: ((lambda a, z, k: (s*k*BX(z)*math.cos(a), k*BY(z)*math.sin(a)+.006, z))(R_(60-26*u+10*(1-v)-6*v), .770-.350*v, 1.075+.05*math.sin(math.pi*u))); body.append(sheet(F, 3, 6, .016, lambda u, v: SI if u < .34 else CO if v > .45 else COL_))
        for v in (.36,.54,.72,.90): p = Vector(F(.62, v)); body.append(place(lathe([(.0155,0),(.014,.008),(.006,.012)], (0,0,0), BRL, 7, bevel=0, kind="metal"), tuple(p*1.0+Vector((s*.006,.012,0))), (-90+20,0,-30*s)))
    body += [loft([(.408,.192,.168),(.414,.203,.180),(.460,.205,.182),(.466,.194,.172)], None, 16, sq=2.2, pal=["6a4630","7d5539","6a4630"]), stack([(-.052,.040),(.052,.040),(.052,-.040),(-.052,-.040)], [(1,0),(1,.016),(.70,.018),(.64,.004)], [ST_,ST_,SL,SI,"4a3020"], "metal", (0,.182,.437)), bx((.012,.012,.056), (.004,.190,.409), SL, bevel=0, kind="metal")]
    # the collar stands up behind his head, silver along its edge; the shoulder boards carry a small reef
    def coll(u, v): a = R_(138+264*u); r = .108+.054*v; k = .075+.050*math.sin(math.pi*u); return (1.14*r*math.cos(a), .96*r*math.sin(a)-.006, .755+(k+.05)*v)
    body.append(sheet(coll, 14, 3, .016, lambda u, v: SI if v > .66 or u < .07 or u > .93 else COL_, lambda u, v: CO))
    N = (0,.020,.800); head = grp(head_(), N, scale=1.17); beard = grp(beard_(), N, scale=(1.20,1.14,.86)); curl = grp(curl_(), N, scale=1.17)
    # ---- arms: shoulder boards, silver scales to the elbow, heavy cuffs, blue fists
    P0, E0, H0 = (.268,.0,.690), (.385,-.055,.515), (.425,.080,.410); m3 = lambda p: (-p[0],p[1],p[2])
    def up():
        o = [tube([(0,0,.012),(.046,-.022,-.075),(.100,-.052,-.165)], [.076,.078,.064], CO, 9), dome(.106, .078, COL_, 10, SI, th=.016), *[barnacle(p, r, d) for p, r, d in (((.030,.030,.074),.034,(.3,.3,1)),((-.018,.052,.066),.021,(0,.5,1)),((.066,-.012,.052),.024,(.8,0,1)),((.008,-.040,.076),.026,(0,-.4,1)),((.072,.042,.034),.017,(.8,.6,.8)),((-.030,-.012,.086),.016,(-.2,0,1)))]]
        def sl(u, v): a = R_(-100+230*u); return (.020+.052*v+(.100-.020*v)*math.cos(a), -.010-.030*v+(.100-.020*v)*math.sin(a), .000-.125*v), (math.cos(a), math.sin(a), .25)
        return o+[scales(sl, 7, 3, .060, .066, seed=8)]
    def fo(d):
        d = Vector(d); q = [D_(a) for a in d.to_track_quat("Z","Y").to_euler()]; l = d.length; return [tube([(0,0,0),tuple(d*.55)], [.062,.054], CO, 9), loft([(l*.36,.060,.060),(l*.40,.074,.074),(l*.80,.080,.080),(l*.84,.083,.083),(l*.92,.081,.081),(l*.94,.062,.062)], None, 11, rot=q, pal=[SI,CO,SI,SL,ST_]), barnacle(tuple(d*.62+Vector((.074,.004,.02))), .020, (1,.1,.3)), barnacle(tuple(d*.52+Vector((.056,.040,.045))), .014, (.6,.6,.6)), *[place(ball(.012, detail=1, color=BRL, kind="metal"), tuple(d*k+Vector((.030,.062,.044)))) for k in (.58,.78)]]
    G = dict(dark=SKL); dR = Vector(H0)-Vector(E0); foreR = grp(fo(dR)+grp(fist(.066, SK, (24,0,0), **G), tuple(dR)), E0); armR = grp(up(), P0, scale=1.12); EL = m3(E0); dL = Vector((.055,.125,-.100)); armL = grp([mir(o) for o in up()], m3(P0), scale=1.12)
    foreL = grp([mir(o) for o in fo((-dL.x,dL.y,dL.z))]+grp(fist(.066, SK, (62,-34,0), side=-1, **G), tuple(dL)), EL); HL = tuple(Vector(EL)+dL); sab = grp(sabre(), H0, (0,0,0), 1.08)
    for L, k in ((coat, (1.16,1.12,1)), (body, (1.17,1.08,1))):          # an old man, and a broad one
        for o in L: place(o, scale=k)
    for L in (legs, coat, body, head, beard, curl, armR, foreR, armL, foreL, sab): up_(L)
    # ---- the ray, her wings in two lengths each
    R1, R2 = .32, .66; z1, z2 = L_(LIFT, R1), L_(LIFT, R2); at = lambda L: grp(L, (0,0,HZ)); wing = lambda: [slab(R1-.030, R2+.018, 8, 28, cap=(True, True))]; tip = lambda: [slab(R2-.014, 1.08, 8, 24, cap=(True, False))]+spray(1); f = lambda q: [mir(o) for o in q]
    Rig.most = 18
    r = Rig(.97, {"Ray": (join(at(ray()),"Ray"), None, (0,0,HZ)), "WingR": (join(at(wing()),"WingR"), "Ray", (R1,0,HZ+z1)), "TipR": (join(at(tip()),"TipR"), "WingR", (R2,0,HZ+z2)), "WingL": (join(at(f(wing())),"WingL"), "Ray", (-R1,0,HZ+z1)), "TipL": (join(at(f(tip())),"TipL"), "WingL", (-R2,0,HZ+z2)), "Tail": (join(at(whip()),"Tail"), "Ray", (0,-.40,HZ)),
        "Legs": (join(legs,"Legs"), "Ray", tuple(D)), "Coat": (join(coat,"Coat"), "Legs", q3((0,0,.435))), "Body": (join(body,"Body"), "Legs", q3((0,0,.420))), "Head": (join(head,"Head"), "Body", q3((0,.010,.800))), "Beard": (join(beard,"Beard"), "Head", q3((0,.110,.800))), "Curl": (join(curl,"Curl"), "Head", q3((-.080,.135,.810))),
        "ArmR": (join(armR,"ArmR"), "Body", q3(P0)), "ForeR": (join(foreR,"ForeR"), "ArmR", q3(E0)), "Sabre": (join(sab,"Sabre"), "ForeR", q3(H0)), "ArmL": (join(armL,"ArmL"), "Body", q3(m3(P0))), "ForeL": (join(foreL,"ForeL"), "ArmL", q3(EL))}, legs="")
    r.hp = {"R": Vector(q3(H0)), "L": Vector(q3(HL))}; pole, pl = (1,-.9,-.1), (-1,-.9,-.1); s = math.sin; HIP = Vector((-.262,.120,.465))
    def flap(p, a, b, o=0):          # one beat: the tips follow a quarter late, up slower than down
        k = s(W2*p); t = s(W2*(p-.19)); w, v = o+a*k, b*t; return {"WingR": {"rot": (1.5*s(W2*(p-.1)),-w,0)}, "WingL": {"rot": (1.5*s(W2*(p-.1)),w,0)}, "TipR": {"rot": (2.2*t,-v,0)}, "TipL": {"rot": (2.2*t,v,0)}}
    def bake(n, T, fn):          # what his hands hold is told from the deck he stands on, and goes with it
        def g(t):
            P = fn(t); M = r.m(P, "Legs"); h = P.pop("deck"); P["hands"] = {k: (tuple(M @ Vector(v)), {"R": pole, "L": pl}[k]) for k, v in h.items()}; e = M.to_3x3().to_euler(); a = P["fix"]["Sabre"]; P["fix"]["Sabre"] = (a[0]+D_(e.x), a[1]+D_(e.y), a[2]+D_(e.z)); return P
        r.bake(n, T, g)
    HR = Vector(H0); SAB = (-82,-14,-26)
    def ride(p, bob, beat):          # what both long clips share; everything in it is slow
        q = lambda d: s(W2*(p-d)); return {"Ray": {"loc": (0,0,-bob*q(.10)), "rot": (1.6*q(.30),1.2*q(.55),0)}, "Tail": {"rot": (3*q(.35),0,7*q(.5))}, "Legs": {"rot": (-1.5*q(.33),-1.1*q(.58),0)}, "Coat": {"rot": (1.5*q(.4),0,1.2*q(.6))}, "Body": {"loc": (0,0,.004*q(.6)), "rot": (1.2*q(.45),0,-7+1.0*q(.7))}, "Beard": {"rot": (2.2*q(.62),0,2.2*q(.72))}, "Curl": {"rot": (5*q(.15),7*q(.40),9*q(.28))}, **beat}
    def idle(t):          # one beat in four seconds; he looks down the valley and over his shoulder, and is not impressed
        p = t/4.0; look = K(p, (0,8),(.30,8),(.48,-20),(.72,-20),(.90,8),(1,8)); P = ride(p, .022, flap(p, 11, 13)); P["Head"] = {"rot": (-3+1.2*s(W2*(p-.5)),0,look)}; P["deck"] = {"R": HR+Vector((0,0,.006*s(W2*(p-.4)))), "L": HIP}; P["fix"] = {"Sabre": (SAB[0]+1.6*s(W2*(p-.45)),SAB[1],SAB[2])}; return P
    bake("idle", 4.0, idle); I = idle(0)
    def fly(t):          # a journey: deep beats, he leans into the wind, the coat and the beard stream
        p = t/3.2; q = lambda d: s(W2*(p-d)); P = ride(p, .055, flap(p, 21, 24, 3)); P["Ray"]["rot"] = (-5+3*q(.30),1.5*q(.55),0); P["Tail"]["rot"] = (-14+6*q(.35),0,9*q(.5)); P["Legs"]["rot"] = (2-2.5*q(.33),-1.3*q(.58),0); P["Coat"]["rot"] = (-7+3*q(.4),0,2*q(.6)); P["Body"]["rot"] = (-4+1.5*q(.45),0,-4); P["Head"] = {"rot": (4,0,4)}; P["Beard"]["rot"] = (-6+3*q(.62),0,3*q(.72)); P["deck"] = {"R": HR+Vector((0,-.02,.008*q(.4))), "L": HIP}; P["fix"] = {"Sabre": (SAB[0]-8+2*q(.45),SAB[1],SAB[2]+4)}; return P
    bake("fly", 3.2, fly)
    def cast(t):          # the sabre goes up without haste, stands, and sinks to point down the road; with it her wings come down once. The blow is there at .52
        g = lambda n, *ks, k="rot": K(t, (0,I[n].get(k, (0,0,0))), *ks, (1.0,I[n].get(k, (0,0,0)))); a = K(t,(0,0),(.36,30,"o"),(.42,31),(.56,-22,"i"),(.76,-6),(1,0)); b = K(t,(0,I["TipR"]["rot"][1]*-1),(.40,16,"o"),(.62,-26),(.80,6),(1,I["TipR"]["rot"][1]*-1))
        return {"Ray": {"loc": K(t,(0,I["Ray"]["loc"]),(.40,(0,-.02,.030),"o"),(.54,(0,.03,-.020),"i"),(.70,(0,.02,.020)),(1,I["Ray"]["loc"])), "rot": g("Ray",(.38,(5,0,0)),(.54,(-5,0,0),"i"),(.74,(-1,0,0)))}, "WingR": {"rot": (0,-a,0)}, "WingL": {"rot": (0,a,0)}, "TipR": {"rot": (0,-b,0)}, "TipL": {"rot": (0,b,0)}, "Tail": {"rot": g("Tail",(.40,(8,0,0)),(.60,(-9,0,0)))},
            "Legs": {"rot": g("Legs",(.38,(-4,0,0)),(.54,(3,0,0),"i"))}, "Coat": {"rot": g("Coat",(.40,(3,0,0)),(.62,(-8,0,0)),(.82,(2,0,0)))}, "Body": {"loc": (0,0,0), "rot": g("Body",(.34,(7,0,-15),"o"),(.42,(7,0,-15)),(.52,(-7,0,8),"i"),(.72,(-6,0,7)))}, "Head": {"rot": g("Head",(.34,(4,0,10)),(.52,(-2,0,-4),"i"),(.72,(-2,0,-4)))}, "Beard": {"rot": g("Beard",(.40,(5,0,0)),(.58,(-9,0,0)),(.80,(3,0,0)))}, "Curl": {"rot": g("Curl",(.42,(0,14,0)),(.62,(0,-16,0)))},
            "deck": {"R": Vector(K(t,(0,tuple(HR)),(.18,(.40,.10,.62)),(.34,(.33,.02,.99),"o"),(.42,(.33,.01,1.0)),(.52,(.25,.335,.655),"i"),(.72,(.25,.335,.645)),(1,tuple(HR)))), "L": HIP}, "fix": {"Sabre": K(t,(0,SAB),(.18,(-40,-10,-16)),(.34,(12,-4,0),"o"),(.42,(14,-4,0)),(.52,(-98,0,2),"i"),(.72,(-98,0,2)),(1,SAB))}}
    bake("cast", 1.0, cast)
    if "--faces" in ARGS: faces(); return
    finish("admiral", 1.42, [("idle",4.0),("cast",1.0),("fly",3.2)], (0,.04,1.2), .62, gap=2.7, res=512, yaw=203, ip=5)
def faces():
    """his pictures for the title and the corner of the screen, raw, from this model (no paid painting of him was made): rounder than in the game, the evening sun from the left, the cool light of the sea behind him on the right, as in the owner's painting"""
    bpy.context.view_layer.update(); shade_all(ao=.55, reach=.45, angle=50, ground=False); sc = bpy.context.scene
    try: sc.render.engine = "BLENDER_EEVEE"
    except TypeError: sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.eevee.taa_render_samples = 64; sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"
    try: sc.eevee.use_raytracing = True
    except Exception: pass
    for m in bpy.data.materials:
        q = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
        if m.name == "metal": q.inputs["Roughness"].default_value = .36; q.inputs["Metallic"].default_value = .45
        else: q.inputs["Roughness"].default_value = .62
    R = random.Random(4); more = []
    for o in [o for o in sc.objects if o.name in ("Beard","Curl")]:          # seen so near the arms have cups, in twos, and dark freckles
        for f in list(o.data.polygons):
            c = o.matrix_world @ f.center
            if f.area < 1.5e-4 or f.area > 2e-3 or f.normal.y < .25: continue
            if R.random() < .16: more.append((o, place(ball(R.uniform(.004,.0075), detail=1, color=mix(SK, SKD, .55)), tuple(c), scale=(1,.35,1))))
    for o in [o for o in sc.objects if o.name in ("Head","Beard","Curl","Legs")]:          # and the colour runs from face to face
        me = o.data; la = me.color_attributes["Col"].data; q = {}
        for l in me.loops: q.setdefault(tuple(round(x*3000) for x in me.vertices[l.vertex_index].co), []).append(l.index)
        for ls in q.values(): c = [sum(la[i].color[k] for i in ls)/len(ls) for k in range(3)]; [setattr(la[i], "color", (*c, 1)) for i in ls]
    for o, m in more: w_ = m.matrix_world.copy(); m.parent = o; m.matrix_parent_inverse = o.matrix_world.inverted(); m.name = "Freckle"
    for o in sc.objects:
        if o.type != "MESH" or o.name.startswith("Freckle"): continue
        if o.name in ("Head","Beard","Curl","Ray","Tail","WingR","WingL","TipR","TipL","Legs"):          # flesh is round
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.to_mesh(o.data); bm.free(); a = o.data.attributes.get("sharp_edge"); a and o.data.attributes.remove(a); u = o.modifiers.new("s", "SUBSURF"); u.levels = u.render_levels = 2
        else: b = o.modifiers.new("b", "BEVEL"); b.width = .0035; b.segments = 2; b.limit_method = "ANGLE"; b.angle_limit = R_(28); b.harden_normals = True
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.40,.50,.62,1); b.inputs[1].default_value = .50
    def sun(d, e, c, a=.05): l = bpy.data.lights.new("l", "SUN"); l.energy = e; l.color = c; l.angle = a; o = bpy.data.objects.new("_l", l); o.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o)
    sun((-.62,-1.0,-.80), 3.3, (1,.88,.70), .1); sun((.25,-1.0,-.12), .9, (.95,.97,1), .3); sun((1.0,.80,-.15), 5.0, (.18,.80,1), .1); sun((-.9,.9,-.5), 1.2, (1,.80,.55))
    for n, at, span, yaw, pitch, res in PICS:
        pose(*(("fly", 1.0) if n == "hero" else ("idle", 1.0)))
        for o in sc.objects:
            if o.type == "MESH": o.hide_render = n == "bust" and o.name in ("Sabre","ForeR","TipR","TipL","WingR","WingL","Tail")
        c = bpy.data.cameras.new("c"); c.type = "PERSP"; c.lens = 90; o = bpy.data.objects.new("_c", c); y, p = R_(yaw), R_(pitch); d = Vector((math.sin(y)*math.cos(p), -math.cos(y)*math.cos(p), math.sin(p))); t = Vector(at); o.location = t+d*(span*90/36); o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); sc.camera = o
        sc.render.resolution_x = sc.render.resolution_y = res; os.makedirs(os.path.join(SHOTS, "ui"), exist_ok=True); sc.render.filepath = os.path.join(SHOTS, "ui", n+"_admiral.png"); bpy.ops.render.render(write_still=True); print("OK", n)
PICS = [("hero", (.07,0,.835), 1.94, 203, 7, 2000), ("bust", (.0,.02,1.12), .70, 200, 3, 1024), ("whole", (0,0,.76), 2.62, 206, 16, 1400)]
if __name__ == "__main__": admiral()
