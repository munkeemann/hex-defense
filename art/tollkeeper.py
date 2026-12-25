"""The Toll Keeper of the Ravenfolk, and the stone gargoyle that never leaves her side. After the owner's painting concept/round8/black_1_gargoyle.jpg.
   python art/build.py tollkeeper.py [--only=tollkeeper,gargoyle] [--film] [--look]
Both face +Y, her right hand is +X, like everybody in units.py. She: clips idle and cast, as the Thane. He: idle (crouches), takeoff, fly, strike, land; his origin is the ground below him in every clip."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import *
from craft import MB
from angel import feather
from mathutils import Quaternion
W2 = 2*math.pi
INK, COAL, SLATE, ASH = "2b2935", "3b3849", "504f62", "77788c"          # her feathers, dark to light
VI, VL, VD = "5e3d8a", "8a62bd", "452e68"; GR = "3a6a66"; SI, SL, ST_ = "b4bac6", "e3e7ee", "7f8592"          # violet, the green sheen of a raven, tarnished silver
WO, WL, WD = "6a4930", "8a6442", "4a3323"
PLUME = [(COAL,VI),(INK,VL),(COAL,"51567a"),(INK,GR),(SLATE,VI),(INK,VD)]
def coin(at, r=.021, d=(0,1,0), c=SI):
    """a worn silver coin with a rim, its face towards d"""
    q = Vector(d).to_track_quat("Z", "Y").to_euler(); return place(lathe([(r*.9,-.004),(r,0),(r*.92,.005),(r*.66,.005),(r*.60,.002)], (0,0,0), lambda p, n: col(SL if n.z > .8 and p.xy.length > r*.5 else c), 8, bevel=0, kind="metal"), at, [D_(a) for a in q])
def plumes(rows, seed=3, skip=None):
    """feathers in rows like shingles: (z, rx, ry, cy, length, width, how many, from angle, to angle, how far they stand out); lowest row first"""
    mb = MB(); R = random.Random(seed)
    for k, (z, rx, ry, cy, L, w, n, a0, a1, out) in enumerate(rows):
        for i in range(n):
            a = R_(a0+(a1-a0)*(i+.5)/n); c, s = math.cos(a), math.sin(a)
            if skip and skip(a, z): continue
            b, t = PLUME[(i*2+k+R.randrange(2)) % len(PLUME)]; o = Vector((c, s*ry/rx, 0)).normalized(); d = o*out+Vector((R.uniform(-.06,.06), R.uniform(-.06,.06), -1)); feather(mb, (rx*c, ry*s+cy, z+R.uniform(-.008,.008)), d, o, L*R.uniform(.90,1.12), w, b, t, .010)
    return mb.obj(name="plumes")
def lantern():
    """hangs from its ring at the origin: a slate cap, four panes of cold light between iron bars"""
    fr = "3a3944"; w0, w1, h = .070, .054, .155; z1 = -.115; z0 = z1-h; sq = lambda r: [(r*x, r*y) for x, y in ((1,1),(-1,1),(-1,-1),(1,-1))]
    out = [loop((0,0,-.022), .024, .026, .006, ST_, 10, 5, kind="metal"), loft([(z1-.004,.100,.100),(z1+.010,.104,.104),(z1+.048,.050,.050),(z1+.058,.034,.034),(z1+.070,.030,.030),(z1+.076,.012,.012)], None, 4, "metal", sq=2, pal=[fr,"56546a","56546a",fr,ST_]), loft([(z0-.060,.006,.006),(z0-.040,.018,.018),(z0-.022,.050,.050),(z0-.004,.078,.078),(z0+.006,.078,.078)], None, 4, "metal", pal=[ST_,fr,fr,ST_])]
    out.append(loft([(z0+.004,w1*1.30,w1*1.30),(z1,w0*1.30,w0*1.30)], "ffffff", 4, "glow_frost"))
    for x, y in sq(1): out.append(tube([(x*w1*.95,y*w1*.95,z0),(x*w0*.95,y*w0*.95,z1)], [.0095,.0095], fr, 4, "metal"))
    out.append(loft([(z1-h*.5-.004,(w0+w1)*.5*1.36,(w0+w1)*.5*1.36),(z1-h*.5+.004,(w0+w1)*.5*1.36,(w0+w1)*.5*1.36)], fr, 4, "metal")); return grp(out, scale=1.12)
def book():
    """open in the palm, pages to the sky, the names in rows; origin under its spine, read from -Y"""
    b = []
    for s in (1,-1):
        b += grp([bx((.130,.190,.012), (.066,0,0), VD, bevel=.004), bx((.116,.172,.022), (.060,0,.011), "efe4c8", bevel=.004, taper=(.96,.98)), *[bx((.078,.007,.002), (.060,y,.0325), "6d5a78", bevel=0) for y in (-.052,-.026,0,.026,.052)], *[bx((.030,.030,.016), (.118,y,-.002), SI, bevel=.003, kind="metal") for y in (.084,-.084)]], (0,0,0), (0,-16,0)) if s > 0 else []
    b += [mir(o) for o in b]; b.append(bx((.022,.194,.014), (0,0,-.006), VI, bevel=.003)); b.append(sheet(lambda u, v: ((u-.5)*.016+.012, -.09-.085*v, .040-.075*v*v), 1, 4, .003, VL)); return b
def claw_hand(s, side=1, rot=(90,0,0)):
    """scaly grey fingers round a shaft, a dark claw on each"""
    f = fist(s, SLATE, rot, (0,0,0), side, dark=ASH); c = [spike((.40*s*side,(-.47+.315*i)*s,-1.02*s),(-.10*s*side,(-.45+.315*i)*s,-1.34*s),.15*s,"15141a",4) for i in range(4)]; return f+grp(c, rot=rot)
def talons(at, yaw):
    """a raven's foot: three toes forward, one back"""
    out = [ball(.026, (0,0,.030), "3b3a46", detail=1)]
    for a, l in ((-28,.115),(0,.130),(28,.115),(180,.06)): x, y = math.sin(R_(a)), math.cos(R_(a)); out += [tube([(0,0,.034),(x*l*.55,y*l*.55,.036),(x*l,y*l,.018)], [.020,.019,.014], "4b4a58", 6), spike((x*l*.95,y*l*.95,.020),(x*(l+.045),y*(l+.045),.002),.013,"15141a",5)]
    return grp(out, at, (0,0,yaw))
def tollkeeper():
    reset(); BY = .0
    # ---- the coat: heavy dark cloth to the ground, open in front over violet hems, long feathers laid on it like shingles
    robe = [skirt(.52, .015, .165, .285, 26, 5, .0, .055, "383444", a0=0, a1=360, sy=.86, seed=3, thick=.014, bow=1.1), plumes([(.200,.232,.200,0,.175,.092,13,112,428,.26),(.310,.212,.183,0,.195,.090,13,118,422,.24),(.415,.190,.165,0,.205,.086,12,112,428,.24),(.500,.170,.148,0,.200,.082,11,120,420,.26)]),
        *both(sheet(lambda u, v: (.022+.036*u+.050*v, .152+.094*v-.020*u, .500-.455*v), 1, 5, .012, lambda u, v: VI if u < .99 else VL)), sheet(lambda u, v: ((u-.5)*(.05+.10*v), .143+.090*v, .50-.46*v), 2, 5, .008, "1d1b25"), *talons((.085,.200,0), -14), *talons((-.085,.205,0), 16)]
    # ---- the body: narrow and old, a belt with a silver buckle, purse and keys on it
    body = [loft([(.445,.158,.136),(.52,.150,.128),(.60,.160,.134),(.69,.172,(.130,.140)),(.755,.135,(.105,.120)),(.80,.085,.085)], COAL, 14, sq=2.2), loft([(.462,.166,.146),(.468,.176,.156),(.508,.172,.152),(.514,.162,.142)], "7b4f34", 14, sq=2.2),
        stack([(-.040,.034),(.040,.034),(.040,-.034),(-.040,-.034)], [(1,0),(1,.014),(.72,.016),(.66,.004)], [ST_,ST_,SL,SI,"4a3020"], "metal", (0,.146,.490)), bx((.010,.012,.050), (.0,.156,.465), SL, bevel=0, kind="metal"),
        *both(sheet(lambda u, v: (.150*(1-v)+(.012+.030*(1-u))*v+.0, .055+.092*v**.7+.012, .775-.265*v-.030*u*(1-v)), 2, 4, .012, lambda u, v: VI if u > .5 else VL)),
        *[spike((x,.100+.012*(j % 2),.735-.052*j),(x*.7,.150,.655-.052*j),.032,(SLATE,ASH)[(i+j) % 2],4) for j in range(3) for i, x in enumerate((-.045,-.015,.015,.045)) if j < 2 or 0 < i < 3],
        ball(.050, (.150,.110,.405), "7b4f34", (1,.85,1.05), 2), tube([(.150,.110,.445),(.150,.108,.470)], [.018,.030], "5a3826", 7), loop((.150,.110,.448), .022, .020, .006, SI, 8, 4, (90,0,0), "metal"),
        *[tube([(-.150+.012*i,.112,.455),(-.158+.022*i,.128,.36-.012*(i % 2))], [.0055,.0055], SI, 5, "metal") for i in range(3)], loop((-.142,.116,.455), .022, .022, .005, SL, 10, 4, kind="metal"), *[bx((.022,.006,.018), (-.158+.022*i+.008,.128,.352-.012*(i % 2)), SI, bevel=0, kind="metal") for i in range(3)]]
    front = lambda a, z: abs((D_(a) % 360)-90) < 20
    body += [plumes([(.690,.240,.186,-.008,.235,.100,19,-250+360,110+360,.62),(.745,.210,.166,-.008,.205,.096,17,-246+360,106+360,.78),(.795,.150,.128,0,.170,.086,15,-250+360,110+360,.90)], 8, front)]
    # the collar: a violet band, silver coins on it all round
    body += [loft([(.772,.170,(.150,.140)),(.782,.180,(.160,.150)),(.812,.150,(.135,.130)),(.818,.138,(.120,.120))], None, 16, pal=[VL,VI,VI], sq=2.1)]
    for a in range(-38, 220, 17): c, s = math.cos(R_(a)), math.sin(R_(a)); r = 1.0; p = Vector((.204*c,.182*s,.742)); body += [coin(tuple(p), .0235, (c,s,.42), SI if (a//17) % 3 else ST_), loop((p.x*.96,p.y*.96,.768), .007, .010, .003, SL, 6, 3, (0,0,a-90), "metal")]
    # ---- the head: a great beak, a stern brow, all under a pointed hood hemmed with coins
    head = [loft([(-.07,.070,(.075,.06)),(-.01,.090,(.104,.085)),(.050,.104,(.116,.100)),(.105,.098,(.104,.100)),(.150,.066,(.064,.080)),(.172,.02,.02)], INK, 12, sq=2.1),
        loft([(.060,.056,(.050,.014),0,.062),(.115,.050,(.052,.010),0,.060),(.180,.036,(.044,.008),0,.052),(.240,.022,(.030,.008),0,.036),(.285,.010,(.014,.010),0,.010),(.302,.002,.002,0,-.018)], lambda c, n: mix("4d5060","8b90a2",max(0,n.z)**2), 10, "metal", "y", sq=2.0), loft([(.060,.050,(.004,.034),0,.050),(.150,.034,(.004,.026),0,.044),(.225,.014,(.004,.013),0,.030),(.245,.004,.004,0,.026)], "363845", 8, "metal", "y"),
        *both(ball(.0245, (.076,.074,.092), "dfe3ea", (.8,1,1), 2), place(ball(.0275, (0,0,0), SLATE, (.86,1.02,.60), 2), (.0765,.0735,.1055), (0,14,0)), ball(.0125, (.090,.088,.094), "0b0b10", (.8,1,1), 1), ball(.0045, (.094,.097,.101), "ffffff", detail=1), tube([(.020,.122,.112),(.062,.116,.128),(.102,.064,.126),(.108,.020,.108)], [.012,.020,.017,0], SLATE, 6), spike((.030,.090,.070),(.036,.165,.076),.016,SLATE,4), spike((.012,.095,.095),(.014,.170,.094),.016,SLATE,4)),
        *[spike((x,.080-.4*x*x,-.005-.045*j),(x*1.25,.135-.05*j,-.105-.050*j),.030,(SLATE,ASH,COAL)[(i+j) % 3],4) for j in range(2) for i, x in enumerate((-.060,-.030,0,.030,.060))]]
    A0, A1 = -62, 242
    def hood(u, v):
        a = R_(A0+(A1-A0)*u); t = v; e = lambda *q: K(t, *[(x, y, "l") for x, y in q]); rx = e((0,.128),(.18,.146),(.5,.150),(.78,.105),(1,.012)); rz = e((0,.158),(.18,.166),(.5,.166),(.78,.112),(1,.010)); y = e((0,.080),(.18,.045),(.5,-.050),(.78,-.150),(1,-.250)); zc = e((0,.045),(.5,.045),(.78,.068),(1,.090)); s = math.sin(a)
        return (rx*math.cos(a)*(1+.10*max(0,-s)), y-.045*max(0,-s)*(1-v)+.030*max(0,s)*(1-v), zc+rz*(s if s > 0 else 1.0*s)+.028*max(0,s)**6*(1-v))
    head.append(sheet(hood, 16, 7, .016, lambda u, v: VI if v < .14 else mix("34303f","4a3a63",.5+.5*math.sin(u*19+v*2)), lambda u, v: VD))
    for i in range(13):
        u = .04+.92*i/12; p = Vector(hood(u, .06)); a = R_(A0+(A1-A0)*u); head.append(coin((p.x+.010*math.cos(a), p.y+.006, p.z+.010*math.sin(a)), .0185, (math.cos(a)*.62, .78, math.sin(a)*.62), SI if i % 3 else SL))
    N = (0,.020,.815); head = grp(head, N, (4,0,0), scale=1.16)
    # ---- arms: sleeves of feathers, grey claws
    P0, E0, H0 = (.185,.0,.690), (.285,-.030,.520), (.330,.165,.560); m3 = lambda p: (-p[0],p[1],p[2])
    up = lambda: [tube([(0,0,.02),(.05,-.015,-.08),(.10,-.030,-.17)], [.062,.066,.058], COAL, 8)]
    def fo(d):          # d: from the elbow to the hand
        d = Vector(d); mb = MB(); q = d.normalized(); x = q.cross(Vector((0,0,1))).normalized(); z = x.cross(q)
        for j, (t, L, w) in enumerate(((.62,.11,.050),(.40,.13,.055),(.16,.13,.060))):
            for i in range(7): a = W2*(i+.5*(j % 2))/7; o = x*math.cos(a)+z*math.sin(a); feather(mb, d*t+o*(.036+.006*j), -q+o*.55, o, L, w, (SLATE,COAL)[i % 2], (ASH,VI,SLATE)[(i+j) % 3], .010)
        return [tube([(0,0,0),tuple(d*.5),tuple(d*.92)], [.055,.046,.030], COAL, 8), mb.obj(), loft([(0,.034,.034),(.004,.040,.040),(.020,.040,.040),(.024,.034,.034)], SI, 10, "metal", loc=tuple(d*.84), rot=[D_(a) for a in d.to_track_quat("Z","Y").to_euler()])]
    dR = Vector(H0)-Vector(E0); foreR = grp(fo(dR)+grp(claw_hand(.052), tuple(dR)), E0); armR = grp(up(), P0)
    HL_ = (-.150,.300,.560); EL_ = m3(E0); dL = Vector((-.300,.170,.560))-Vector(EL_); armL = grp([mir(o) for o in up()], m3(P0))
    palm = [bx((.062,.085,.030), (0,0,-.012), SLATE, bevel=.010), *[tube([(x,.030,-.008),(x*1.35,.080,-.006),(x*1.5,.108,.016)], [.013,.012,.009], ASH, 5) for x in (-.026,0,.026)], tube([(.036,-.010,-.006),(.066,.018,.008),(.070,.040,.024)], [.013,.011,.008], ASH, 5)]
    BK = grp(book(), (.010,.050,.018), (12,0,10), 1.12); foreL = grp(fo(dL)+grp(palm+BK, tuple(dL)), EL_)
    # ---- the staff: a crooked branch, its bend outwards, from it the lantern
    x, y, z = H0; HK = (x+.205, y+.010, 1.235)
    staff = [tube([(x+.006,y,.000),(x-.010,y+.004,.18),(x+.010,y-.004,.38),(x-.002,y,.56),(x+.012,y+.002,.76),(x-.014,y,.96),(x-.022,y,1.14),(x+.018,y,1.285),(x+.090,y+.004,1.345),(x+.160,y+.008,1.315),(x+.200,y+.010,1.250),(x+.232,y+.010,1.262),(x+.250,y+.010,1.312)], [.020,.023,.022,.024,.024,.026,.028,.029,.027,.023,.019,.014,0], lambda c, n: mix(WD, WL, .35+.45*math.sin(c.z*46+c.x*30)*.5+.25*max(0,n.y)), 8),
        *[ball(.030, (x+d,y,q), WO, (1,1,.75), 1) for d, q in ((.010,.38),(.012,.76),(-.022,1.13))], lathe([(.026,0),(.030,.004),(.030,.024),(.024,.030)], (x+.006,y,0), ST_, 8, bevel=0, kind="metal"), *[tube([(x,y,q),(x,y,q+.016)], [.031,.031], SI, 8, "metal") for q in (.650,.690)]]
    lan = grp(lantern(), (x+.203,y+.010,1.238))
    # ---- the cloak behind her: feathers in long rows
    def cl(u, v): w = .30+.30*v; f = (-1)**round(u*8)*(.004+.014*v); xx = (u-.5)*w; return (xx, -.120-.150*v+.30*xx*xx*(1+v)+f, .760-.725*v)
    cape = [sheet(cl, 8, 5, .014, lambda u, v: "2a2733" if v < .9 else VI, lambda u, v: VD)]
    mb = MB(); R = random.Random(5)
    for j, (v, L, n, w) in enumerate(((.70,.225,7,.105),(.52,.225,7,.100),(.34,.215,6,.095),(.17,.200,5,.092))):
        for i in range(n): u = (i+.5+(.0 if j % 2 else .0))/n; p = Vector(cl(u, v)); b, t = PLUME[(i*2+j*3+R.randrange(2)) % len(PLUME)]; feather(mb, p+Vector((0,-.018-.004*j,0)), Vector((.35*(u-.5),-.30,-1)), (0.3*(u-.5),-1,.1), L*R.uniform(.92,1.12), w, b, t, .010)
    cape.append(mb.obj())
    r = Rig(1.0, {"Robe": (join(robe,"Robe"), None, (0,0,0)), "Body": (join(body,"Body"), None, (0,0,.50)), "Head": (join(head,"Head"), "Body", (0,.01,.80)), "ArmR": (join(armR,"ArmR"), "Body", P0), "ForeR": (join(foreR,"ForeR"), "ArmR", E0), "Staff": (join(staff,"Staff"), "ForeR", H0), "Lantern": (join(lan,"Lantern"), "Staff", (x+.203,y+.010,1.238)),
        "ArmL": (join(armL,"ArmL"), "Body", m3(P0)), "ForeL": (join(foreL,"ForeL"), "ArmL", EL_), "Cape": (join(cape,"Cape"), "Body", (0,-.120,.750))}, legs="")
    HL = Vector(EL_)+dL; r.hp = {"R": Vector(H0), "L": HL}; pole, pl = (1,-.8,-.5), (-1,-.7,-.4); s = math.sin
    def idle(t):          # she counts: three short nods over the book, then a look up; the lantern swings, the staff stands
        p = t/3.0; b = s(W2*p); nod = sum(math.exp(-((p-c)/.035)**2) for c in (.18,.32,.46)); look = sm((p-.56)/.10)*(1-sm((p-.86)/.12))
        return {"Body": {"loc": (0,0,.004*b), "rot": (-2+1.0*b, 0, 3*look)}, "Head": {"rot": (-7-6*nod+9*look, 3*(1-look)+5*look, 14*(1-look)-16*look)}, "Cape": {"rot": (-1.5-1.8*s(W2*p-1.0), 0, 1.0*s(W2*p-1.7))}, "Lantern": {"rot": (4*s(W2*p-.4), 5*s(W2*p-1.2), 0)}, "hands": {"R": (H0, pole), "L": ((HL.x,HL.y,HL.z+.006*s(W2*p-.7)-.008*nod), pl)}, "fix": {"Staff": (0,0,0), "ForeL": (0,0,0)}}
    def bake(n, T, f):          # the book stays level: her forearm keeps its way in the world, only the upper arm gives
        def g(t): P = f(t); P["fix"].pop("ForeL", None); return P
        r.bake(n, T, g)
    bake("idle", 3.0, idle); I = idle(0)
    def cast(t):          # lifts staff and lantern high and sets it down hard: the toll is due. The blow is there at .52
        g = lambda n, *ks: {"rot": K(t, (0,I[n]["rot"]), *ks, (1.0,I[n]["rot"]))}; h0 = I["hands"]["L"][0]; hx, hy, hz = H0
        return {"Body": {"loc": K(t,(0,(0,0,0)),(.32,(0,-.01,.020),"o"),(.42,(0,-.01,.022)),(.52,(0,.02,-.030),"i"),(.68,(0,.015,-.022)),(1.0,(0,0,0))), "rot": K(t,(0,I["Body"]["rot"]),(.32,(7,0,10),"o"),(.42,(8,0,11)),(.52,(-10,0,-4),"i"),(.68,(-8,0,-3)),(1.0,I["Body"]["rot"]))},
            "Head": g("Head",(.30,(10,0,-8)),(.42,(11,0,-8)),(.54,(-2,0,-2),"i"),(.70,(0,0,-2))), "Cape": g("Cape",(.32,(3,0,0)),(.44,(-5,0,0)),(.60,(-13,0,0),"o"),(.80,(-5,0,0))), "Lantern": g("Lantern",(.30,(-10,12,0)),(.42,(6,-4,0)),(.52,(-6,4,0)),(.60,(26,-22,0),"o"),(.72,(-18,14,0)),(.84,(9,-7,0))),
            "hands": {"R": (K(t,(0,H0),(.32,(hx+.01,hy+.03,hz+.215),"o"),(.42,(hx+.01,hy+.03,hz+.225)),(.52,H0,"i"),(1.0,H0)), pole), "L": (K(t,(0,h0),(.32,(h0[0]-.03,h0[1]+.01,h0[2]+.045),"o"),(.52,(h0[0],h0[1],h0[2]-.02),"i"),(.70,(h0[0],h0[1],h0[2]-.01)),(1.0,h0)), pl)}, "fix": {"Staff": K(t,(0,(0,0,0)),(.32,(-5,3,0),"o"),(.42,(-5,3,0)),(.52,(0,0,0),"i"),(1.0,(0,0,0)))}}
    bake("cast", 1.0, cast)
    finish("tollkeeper", 1.25, [("idle",3.0),("cast",1.0)], (0,.04,.90), .60, gap=1.6, res=512, yaw=203, ip=5)
# ------------------------------------------------------------------ the gargoyle
G1, G2, G3, G4 = "6a6c7c", "8e91a2", "484a59", "32333f"          # his stone: plain, worn by hands and rain, shade, cracks
def rock(c, n): return mix(G1, G2, max(0, n.z)*.75) if n.z > 0 else mix(G1, G3, -n.z*.8)
def crack(pts, r=.0045): return tube(pts, [r]+[r*1.2]*(len(pts)-2)+[0], G4, 4)
def gargoyle():
    reset(); T = lambda pts, r, n=8: tube(pts, r, rock, n)
    # ---- a stocky little body bent forward over his knees
    body = [T([(0,-.120,.120),(0,-.105,.185),(0,-.050,.270),(0,.010,.340),(0,.045,.385)], [.080,.108,.118,.128,.075], 10), *both(ball(.058, (.100,.010,.352), rock, (1.05,1,.9), 2), ball(.046, (.045,.110,.300), rock, (1.1,.55,.85), 1)), *[spike((0,-.150+.050*i,.255+.052*i),(0,-.215+.050*i,.300+.060*i),.022,G2,4) for i in range(4)],
        crack([(.060,.118,.335),(.040,.140,.300),(.055,.140,.270),(.030,.130,.235)]), crack([(-.110,-.020,.330),(-.120,-.040,.285),(-.095,-.075,.260),(-.105,-.095,.215)]), crack([(.030,-.140,.320),(.055,-.150,.275),(.040,-.170,.230)])]
    # ---- the head: heavy brow, bat's ears, two stub horns, two fangs that stand up from the lower jaw, eyes of cold light
    head = [loft([(-.055,.040,(.060,.03),0,.030),(-.030,.074,(.092,.055),0,.018),(.010,.090,(.096,.075),0,.006),(.055,.096,(.080,.090)),(.100,.086,(.066,.086)),(.135,.055,(.040,.060)),(.150,.02,.02)], rock, 12, sq=2.2), bx((.110,.052,.038), (0,.092,-.046), rock, (-6,0,0), .014, (.9,.85)), bx((.096,.020,.010), (0,.118,-.010), G4, bevel=0), bx((.044,.048,.034), (0,.104,.010), G2, (-14,0,0), .010, (.6,.7)), *both(ball(.010, (.016,.128,.012), G4, detail=1)),
        *both(bx((.086,.040,.030), (.044,.082,.062), G2, (12,-16,-18), .010, (.9,.7)), stack([(-.026,-.004),(-.008,-.013),(.020,-.009),(.026,.006),(.004,.010)], [(1,-.01),(1,.006),(.5,.010)], ["ffffff"]*3, "glow_frost", (.043,.0985,.044), (0,-14,-20)), spike((.036,.112,-.016),(.040,.120,.022),.011,"cfd0d8",5), T([(.052,.030,.115),(.072,.030,.155),(.074,.052,.190)], [.021,.016,0], 6),
            stack([(0,-.032),(.060,-.018),(.125,.040),(.175,.115),(.110,.082),(.045,.050),(0,.034)], [(1,-.010),(1,.006),(.66,.001,(.020,.006))], [G1,G2,G1,G3], loc=(.080,-.005,.045), rot=(0,-10,-26))), crack([(-.020,.066,.112),(-.006,.050,.132),(-.024,.030,.146),(-.010,.0,.152)], .004), crack([(.070,.066,.020),(.090,.045,.005),(.084,.030,-.022)], .004)]
    N = (0,.085,.395); head = grp(head, N, scale=1.18)
    # ---- arms down between the knees, big hands; legs folded, long toes
    claw = lambda a, b, r: spike(a, b, r, G4, 5)
    def arm():
        o = [T([(.0,0,.0),(.050,.030,-.080),(.052,.050,-.150)], [.050,.052,.038]), T([(.052,.050,-.150),(.030,.110,-.215),(.012,.150,-.290)], [.040,.040,.030]), bx((.060,.062,.034), (.012,.160,-.325), rock, bevel=.010)]
        for x in (-.024,.0,.024): o += [T([(.012+x,.180,-.312),(.012+x*1.35,.212,-.318),(.012+x*1.5,.228,-.340)], [.013,.013,.010], 5), claw((.012+x*1.5,.226,-.334),(.012+x*1.6,.246,-.362),.010)]
        return o+[crack([(.090,.030,-.050),(.100,.040,-.090),(.084,.066,-.120)], .004)]
    PA = (.128,.020,.365)
    def leg():
        o = [T([(0,0,0),(.055,.085,.020),(.070,.150,.035)], [.066,.062,.046]), T([(.070,.150,.035),(.072,.070,-.070),(.070,.062,-.110)], [.048,.038,.032]), bx((.066,.110,.030), (.070,.090,-.140), rock, bevel=.010, taper=(.8,.7))]
        for a in (-22,0,22): x, y = math.sin(R_(a)), math.cos(R_(a)); o += [T([(.070+x*.05,.090+y*.05,-.122),(.070+x*.095,.090+y*.095,-.116),(.070+x*.125,.090+y*.125,-.128)], [.015,.016,.012], 5), claw((.070+x*.120,.090+y*.120,-.126),(.070+x*.150,.090+y*.150,-.142),.011)]
        return o
    PL = (.062,-.100,.145)
    tail = [T([(0,0,0),(.040,-.110,-.075),(.130,-.170,-.098),(.215,-.120,-.100),(.245,-.040,-.092)], [.036,.028,.020,.015,.010], 6), place(stack([(0,.052),(.030,.004),(.014,-.016),(-.014,-.016),(-.030,.004)], [(.4,-.012),(1,0),(.4,.012)], [G2,G1,G1,G2]), (.250,-.012,-.086), (-90,0,-6))]; PT = (0,-.170,.140)
    # ---- wings, modelled open and flat: an arm to the wrist, three fingers, skin between them. They are folded by the clips.
    S, W, F0 = Vector((.060,-.085,.345)), Vector((.330,.030,.345)), Vector((.075,-.270,.345)); F1, F2, F3 = Vector((.800,-.020,.345)), Vector((.700,-.300,.345)), Vector((.420,-.400,.345))
    arc = lambda a, b, h: (lambda v: a.lerp(b, v)+Vector((0,0,h*math.sin(math.pi*v))))
    def skin(a, b, cut, nu=4, nv=5):
        def f(u, v): k = v*(1-cut*math.sin(math.pi*u)*v); p = a(k).lerp(b(k), u); p.z -= .022*math.sin(math.pi*u)*k; return p
        return sheet(f, nu, nv, .010, lambda u, v: mix("5a5270","3f3a52",v), lambda u, v: mix("6d6488","4a4360",v))
    bone = lambda f, r0, r1: T([tuple(f(i/5)+Vector((0,0,.004))) for i in range(6)], [r0+(r1-r0)*i/5 for i in range(6)], 6)
    inner = lambda: [bone(arc(S,W,.02), .030, .022), skin(arc(S,F0,0), arc(W,F3,.03), .16, 5)]
    outer = lambda: [bone(arc(W,F1,.05), .020, .007), bone(arc(W,F2,.045), .017, .006), bone(arc(W,F3,.03), .017, .006), skin(arc(W,F3,.03), arc(W,F2,.045), .20), skin(arc(W,F2,.045), arc(W,F1,.05), .20), ball(.026, tuple(W), G2, detail=1), T([tuple(W),tuple(W+Vector((-.005,.045,.022))),tuple(W+Vector((.010,.085,.006)))], [.018,.014,0], 5)]
    m3 = lambda p: (-p[0],p[1],p[2]); f = lambda q: [mir(o) for o in q]
    r = Rig(1.0, {"Body": (join(body,"Body"), None, (0,-.040,.260)), "Head": (join(head,"Head"), "Body", (0,.060,.380)), "ArmR": (join(grp(arm(),PA),"ArmR"), "Body", PA), "ArmL": (join(grp(f(arm()),m3(PA)),"ArmL"), "Body", m3(PA)), "LegR": (join(grp(leg(),PL),"LegR"), "Body", PL), "LegL": (join(grp(f(leg()),m3(PL)),"LegL"), "Body", m3(PL)), "Tail": (join(grp(tail,PT),"Tail"), "Body", PT),
        "WingR": (join(inner(),"WingR"), "Body", tuple(S)), "TipR": (join(outer(),"TipR"), "WingR", tuple(W)), "WingL": (join(f(inner()),"WingL"), "Body", m3(S)), "TipL": (join(f(outer()),"TipL"), "WingL", m3(W))}, legs="")
    s = math.sin; AX = lambda v: Vector(v).normalized()
    def basis(x, y): x = AX(x); y = Vector(y); y = (y-x*y.dot(x)).normalized(); return Matrix((x, y, x.cross(y))).transposed()
    # two ways to hold a wing: folded behind the shoulders (arm up and back, fingers down the back) and open; w goes from one to the other
    ARM = basis((.42,-.52,.74), (.40,.80,.45)).to_quaternion(); OPEN = Quaternion((1,0,0,0)); TIPF = Quaternion((0,0,1), R_(-112))
    def wing(w, up=0, lag=0, sweep=0):
        q = ARM.slerp(Quaternion((0,1,0), R_(-up)) @ Quaternion((0,0,1), R_(-sweep)), w); t = TIPF.slerp(Quaternion((0,1,0), R_(-lag)), w); e = lambda q: [D_(a) for a in q.to_euler("XYZ")]; a, b = e(q), e(t); return {"WingR": {"rot": a}, "WingL": {"rot": (a[0],-a[1],-a[2])}, "TipR": {"rot": b}, "TipL": {"rot": (b[0],-b[1],-b[2])}}
    def sit(t):          # stone that breathes: he looks left and right in jerks, as a bird, the wings settle, the tail taps
        p = t/3.0; b = s(W2*p); look = K(p, (0,0),(.22,0),(.27,-26),(.48,-24),(.54,20),(.80,22),(.87,0),(1,0)); up = K(p, (0,0),(.50,0),(.56,5),(.80,4),(.88,0),(1,0)); q = wing(0); ru = 3.0*math.exp(-((p-.90)/.04)**2)
        for k, g in (("WingR",1),("WingL",-1)): a = q[k]["rot"]; q[k] = {"rot": (a[0]+1.2*b, a[1]-g*(1.5*b+3*ru), a[2])}
        return {"Body": {"loc": (0,0,0), "rot": (.0, 0, 0), "scale": 1.0}, "Head": {"loc": (0,0,.004*b), "rot": (up, .12*look, look)}, "Tail": {"rot": (0, 0, 5*s(W2*p*2-.6)*(.4+.6*(p > .5)))}, **q}
    UPZ = .55; T1 = .8
    def air(t, up=30, lean=-24):          # hangs under quick strokes, legs down, fists ready
        p = t/T1*2; c = lambda d: math.cos(W2*(p-d)); return {"Body": {"loc": (0,0,UPZ-.045*c(.02)), "rot": (lean+3*c(.2), 0, 0)}, "Head": {"rot": (-lean*.7-3*c(.25), 0, 0)}, "ArmR": {"rot": (30+5*c(.3), -8, 0)}, "ArmL": {"rot": (30+5*c(.3), 8, 0)}, "LegR": {"rot": (-52+7*c(.35), -6, 0)}, "LegL": {"rot": (-62+7*c(.4), 6, 0)}, "Tail": {"rot": (-34+8*c(.5), 0, 14*s(W2*p/2))}, **wing(1, up*c(0), .85*up*c(.20), 6)}
    def blend(a, b, w, wings_=None):
        out = {}
        for n in r.o: qa, qb = a.get(n, {}), b.get(n, {}); out[n] = {k: tuple(x+(y-x)*w for x, y in zip(qa.get(k,(0,0,0)), qb.get(k,(0,0,0)))) for k in ("loc","rot")}
        out.update(wings_ or {}); return out
    r.bake("idle", 3.0, lambda t: {k: {a: v for a, v in q.items() if a != "scale"} for k, q in sit(t).items()}); I = sit(0); I = {k: {a: v for a, v in q.items() if a != "scale"} for k, q in I.items()}
    r.bake("fly", T1, air)
    def rise(t):          # ducks, throws the wings open, one great stroke and he is up
        w = K(t, (0,0),(.18,0),(.60,1)); d = K(t, (0,0),(.14,1),(.26,0),(.6,0)); P = blend(I, air(0), w, wing(K(t,(0,0),(.20,1,"o"),(.6,1)), K(t,(0,0),(.20,58,"o"),(.38,-34),(.6,30)), K(t,(0,0),(.20,30),(.40,30),(.6,air_lag)), 6*w)); x, y, z = P["Body"]["loc"]; P["Body"]["loc"] = (x, y, z-.035*d); return P
    air_lag = .85*30*math.cos(W2*(-.20)); r.bake("takeoff", .6, rise)
    def down(t):          # wings wide against the air, drops the last hand's breadth, a heavy knock of stone, then folds
        w = K(t, (0,1),(.34,0,"i"),(.8,0)); P = blend(I, air(0), w, wing(K(t,(0,1),(.42,1),(.72,0),(.8,0)), K(t,(0,30),(.16,46),(.36,20),(.44,34),(.8,0)), K(t,(0,air_lag),(.20,22),(.44,8),(.8,0)), 6*K(t,(0,1),(.7,0)))); k = K(t,(0,0),(.33,0),(.40,1,"o"),(.62,0),(.8,0)); x, y, z = P["Body"]["loc"]; P["Body"]["loc"] = (x, y, z-.030*k); h = P["Head"]["rot"]; P["Head"]["rot"] = (h[0]-16*k, h[1], h[2]); return P
    r.bake("land", .8, down)
    def strike(t):          # from the air into the air: rears up, then both fists and all his weight; the blow is there at .35
        A = air(0); L = lambda n, *ks: K(t, (0,A[n]["rot"]), *ks, (.7,A[n]["rot"])); return {"Body": {"loc": K(t,(0,A["Body"]["loc"]),(.20,(0,-.16,UPZ+.16),"o"),(.35,(0,.26,UPZ-.26),"i"),(.46,(0,.24,UPZ-.24)),(.7,A["Body"]["loc"])), "rot": L("Body",(.20,(16,0,0),"o"),(.35,(-52,0,0),"i"),(.46,(-48,0,0)))}, "Head": {"rot": L("Head",(.20,(-6,0,0)),(.35,(34,0,0),"i"),(.46,(32,0,0)))}, "ArmR": {"rot": L("ArmR",(.20,(158,-10,0),"o"),(.35,(62,-4,0),"i"),(.46,(58,-4,0)))}, "ArmL": {"rot": L("ArmL",(.20,(158,10,0),"o"),(.35,(62,4,0),"i"),(.46,(58,4,0)))},
            "LegR": {"rot": L("LegR",(.20,(-30,-6,0)),(.35,(-66,-6,0)),(.46,(-64,-6,0)))}, "LegL": {"rot": L("LegL",(.20,(-34,6,0)),(.35,(-74,6,0)),(.46,(-70,6,0)))}, "Tail": {"rot": L("Tail",(.20,(-10,0,0)),(.35,(-50,0,0),"i"))}, **wing(1, K(t,(0,30),(.20,56,"o"),(.35,-30,"i"),(.46,-14),(.7,30)), K(t,(0,air_lag),(.20,34),(.35,-20),(.7,air_lag)), 6)}
    r.bake("strike", .7, strike)
    finish("gargoyle", .75, [("idle",3.0),("fly",T1),("land",.8),("takeoff",.6),("strike",.7)], (0,.06,.42), .60, gap=1.9, res=256, yaw=203, ip=8)
ALL_ = dict(tollkeeper=tollkeeper, gargoyle=gargoyle)
if __name__ == "__main__":
    for n in next((a[7:].split(",") for a in ARGS if a.startswith("--only=")), list(ALL_)): ALL_[n]()
