"""The Green Druid, the brown owl on the left shoulder, and what wakes in their woods. After the owner's painting concept/round8/green_2.jpg.
   python art/build.py druid.py [--only=druid,owl,bough] [--film] [--look]          -> game/assets/units/druid.glb, owl.glb, bough.glb
All face +Y, the right hand is +X, like everybody in units.py.
druid: clips idle (3 s) and cast (1 s, the staff's foot is on the ground at .52). Node Owl (with OwlHead) can be hidden while she hunts; Perch and StaffTip are empty nodes.
owl: idle, takeoff, fly, glide, strike (claws at .30), land; the origin is the place under her feet in every clip.  bough: wake, idle, lash (blow at .40), sleep."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import *
from craft import MB, mul, crystal, spare
from angel import feather
from mathutils import Quaternion
W2 = 2*math.pi
def flat(L): return [q for o in L for q in (flat(o) if isinstance(o, (list, tuple)) else [o]) if q]
_grp, _join = grp, join
def grp(L, *a, **k): return _grp(flat(L), *a, **k)
def join(L, n): return _join(flat(L), n)
BK, BKL, BKD = "7d5d45", "b8957a", "48352b"          # bark: plain, where light falls, in the cracks
MO, MOL, MOD = "76952f", "a9c44c", "4c6a28"          # moss
FALL = ("e0912a", "d4611f", "eab436", "c8481f", "b9a035", "dd7a22"); GREEN = ("6f9a34", "8fb43c", "567f2f", "a8b53a")          # leaves of the coat, leaves of the cloak
KH, KHL, KHD = "8f8260", "b3a67e", "675c43"; LE, LEL, LED = "71422a", "9a6240", "4a2b1d"; TR = "4b3a30"          # worn linen, leather, breeches
SK, SKL, SKD = "d2916d", "eeb793", "a9674a"; HA, HAL, HAD = "dfe1e2", "ffffff", "a9aeb8"          # skin, hair
BR, BRL = "b98a3e", "efc873"; CAP, CAPL = "c4702f", "efa65c"          # brass, mushrooms
OB, OBL, OBD, OC, OCL = "7a5237", "a87c55", "4a3022", "d9c09a", "f3e4c8"          # the owl: brown, edges, dark bars, breast, face
def spline(P, n):
    """a soft line through the points, n+1 of them"""
    P = [Vector(p) for p in P]; Q = [P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; out = []
    for k in range(n+1):
        t = k/n*(len(P)-1); i = min(int(t), len(P)-2); u = t-i; a, b, c, d = Q[i:i+4]; out.append(tuple(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)))
    return out
def radii(R, n): return [K(k/n, *[(i/(len(R)-1), r, "l") for i, r in enumerate(R)]) for k in range(n+1)]
def grain(k=0.0): return lambda c, n: mix(mix(BKD, BK, .35+.65*(.5+.5*math.sin(math.atan2(n.y, n.x)*5+1.2*math.sin(c.z*13)+k))), BKL, max(0, min(1, n.z*.55+.30*max(0, n.x)+.18*math.sin(c.z*41+k))))
def limb(P, R, n=8, sides=7, k=0.0, tip=False, c=None):
    r = radii(R, n)
    if tip: r[-1] = 0
    return tube(spline(P, n), r, c or grain(k), sides)
MAPLE = ((0,0),(.16,.10),(.50,.06),(.34,.30),(.62,.52),(.30,.58),(.24,.72),(0,1.0)); OAK = ((0,0),(.12,.12),(.30,.22),(.22,.36),(.40,.50),(.28,.62),(.34,.78),(0,1.0)); IVY = ((0,0),(.34,-.06),(.56,.22),(.32,.38),(.34,.66),(0,1.0))
def leaf(mb, at, d, n, L, c, shape=MAPLE, fold=.10, wide=.95, back=.62):
    """one leaf from its stalk at `at` along d, its face towards n; a bright vein, two halves that fold a little"""
    d = Vector(d).normalized(); s = d.cross(Vector(n)).normalized(); n = s.cross(d).normalized(); at = Vector(at); c = col(c)
    P = lambda x, y, q: at+d*L*y+s*L*wide*x*q+n*(L*fold*abs(x)*1.6-L*.16*y*y)
    for q in (1, -1):
        E = [P(x, y, q) for x, y in shape]; m = P(0, .5, 1)+n*L*.02; f = 1.10 if q > 0 else .90
        for i, (a, b) in enumerate(zip(E, E[1:])): mb.face((m, a, b), [mul(mix(c, "fff0a0", .22), f), mul(c, f*.92), mul(c, f*1.06)], n)
        if back: mb.face(E, mul(c, back), -n)
def moss(at, r, d=(0,0,1), seed=1, k=(1,1,.42)):
    q = Vector(d).to_track_quat("Z", "Y").to_euler(); return place(ball(r, (0,0,0), lambda c, n: mix(MOD, MOL, max(0, min(1, .35+.6*n.z+.2*math.sin(c.x*90+c.y*70)))), k, 1, .22, seed), at, [D_(a) for a in q])
def mushroom(at, h, r, d=(0,0,1), c=CAP):
    q = Vector(d).to_track_quat("Z", "Y").to_euler(); return grp([lathe([(r*.30,0),(r*.24,h*.6),(r*.30,h*.72)], (0,0,0), "f0dcb8", 6, bevel=0), lathe([(r*.35,h*.66),(r,h*.70),(r*.92,h*.88),(r*.52,h*1.08),(0,h*1.16)], (0,0,0), lambda p, n: mix(c, CAPL, max(0, n.z)*.8) if n.z > -.2 else col("e9cfa6"), 9, bevel=0)], at, [D_(a) for a in q])
def slab(w, h, t, seed=1, moss_=0):
    """a rough piece of bark, facing +Y, hanging from its upper edge at the origin; deep grooves"""
    R = random.Random(seed); n = max(3, round(w/.034)); mb = MB(); X = [(-.5+i/n)*w for i in range(n+1)]; T = [.006+R.uniform(0, .010) for _ in X]; B = [-h+T[i]*0-R.uniform(-.02, .03) for i in range(n+1)]
    for i in range(n):
        o = t+(.010 if i % 2 else 0)+R.uniform(0, .004); a, b = X[i]+.002, X[i+1]-.002; z0, z1 = -T[i], min(B[i], B[i+1])+R.uniform(0, .022); zm = z0+(z1-z0)*R.uniform(.35, .65); c = mix(BK, BKL, R.uniform(0, .42)); m = lambda p: Vector(p)
        F = [m((a,o,z0)), m((b,o,z0)), m((b,o+.004,zm)), m((a,o+.004,zm))]; G = [m((a,o+.001,zm-.008)), m((b,o+.001,zm-.008)), m((b,o-.002,z1)), m((a,o-.002,z1))]
        mb.face(F, [mul(c, 1.25), mul(c, 1.25), mul(c, .98), mul(c, .98)], (0,1,0)); mb.face(G, [mul(c, 1.12), mul(c, 1.12), mul(c, .80), mul(c, .80)], (0,1,0)); mb.face((F[3], F[2], G[1], G[0]), BKD, (0,1,0))
        for p, q in ((F[0], F[1]), (G[2], G[3])): mb.face((p, q, q-Vector((0,t+.004,0)), p-Vector((0,t+.004,0))), mul(BKL, 1.0) if p is F[0] else BKD, (0,0,1 if p is F[0] else -1))
        for x, L in ((a, (F[0], F[3])), (b, (F[1], F[2])), (a, (G[0], G[3])), (b, (G[1], G[2]))): d = Vector((0,t+.004,0)); mb.face((L[0], L[1], L[1]-d, L[0]-d), mul(BKD, 1.1), (-1 if x == a else 1,0,0))
    mb.face([(X[0],-.004,-.008), (X[-1],-.004,-.008), (X[-1],-.004,-h*.9), (X[0],-.004,-h*.9)], BKD, (0,-1,0)); out = [mb.obj()]
    if moss_: out += [moss((R.uniform(-.3,.3)*w, t+.012, -h*R.uniform(.05,.4)), R.uniform(.020,.032), (0,1,.3), seed+i) for i in range(moss_)]
    return out
def on(L, at, yaw, tilt=0, roll=0): return grp(L, at, (tilt, roll, yaw))
# ------------------------------------------------------------------ the owl, used twice: on the shoulder and by herself
def owl_body():
    """an egg of feathers, a freckled breast, short breeches of down, eight claws; feet at the origin"""
    def c(p, n):
        f = max(0, min(1, (n.y-.10)*1.8)); q = mix(OB, OBL, .35*max(0, n.z)+.25*(.5+.5*math.sin(p.z*120+p.x*80))); return mix(q, OC, f*.92)
    b = [loft([(.045,.040,.036,0,-.010),(.085,.078,(.070,.074),0,-.008),(.140,.098,(.090,.088),0,-.004),(.200,.100,(.090,.086),0,.002),(.250,.086,(.074,.074),0,.006),(.285,.062,.056,0,.008)], c, 14)]; mb = MB(); R = random.Random(2)
    for j in range(5):          # freckles in rows, like drops
        for i in range(5-(j % 2)):
            a = R_(90+(i-(4-(j % 2))/2)*24); z = .235-.036*j; r = K(z, (.08,.076,"l"),(.14,.092,"l"),(.20,.092,"l"),(.25,.078,"l")); feather(mb, (1.04*r*math.cos(a), .98*r*math.sin(a), z+.012), (0,0,-1), (math.cos(a),math.sin(a),.1), .034, .017, OBD, "8a5a38", .006)
    for s in (1,-1): b += [ball(.036, (s*.042,.020,.056), lambda p, n: mix(OBL, OC, .4+.4*n.y), (.9,1,1.05), 1), *[tube([(s*.044,.030,.026),(s*(.044+x),.058+.008*(x == 0),.020),(s*(.044+x*1.25),.074+.010*(x == 0),.004)], [.011,.010,.0], "e9c98c", 5) for x in (-.018,0,.018)], *[spike((s*(.044+x*1.1),.068+.008*(x == 0),.012),(s*(.044+x*1.35),.086+.010*(x == 0),-.004),.0065,"231d1c",4) for x in (-.018,0,.018)]]
    for i, x in enumerate((-.045,-.022,0,.022,.045)): feather(mb, (x*.8,-.066,.105), (x*.9,-.62,-1), (0,-1,.5), .165-.6*abs(x), .044, OB if i % 2 else OBL, OBD, .008)
    b.append(mb.obj()); return b
def owl_head():
    """broad, a cross brow, the ears stand up; neck at the origin"""
    h = [loft([(-.030,.062,.058),(.005,.092,(.082,.082)),(.045,.106,(.088,.094)),(.085,.102,(.080,.092)),(.118,.078,(.060,.074)),(.138,.040,(.030,.042))], lambda p, n: mix(mix(OB, OBL, .5*max(0, n.z)+.3*(.5+.5*math.sin(p.x*110+p.z*60))), OCL, max(0, min(1, (n.y-.55)*2.2))*.55), 14)]
    for s in (1,-1):
        disc = lambda r, y, c: place(lathe([(r,0),(r*.80,.010),(0,.013)], (0,0,0), c, 14, bevel=0), (s*.044, y, .054), (-90+4,0,-16*s))
        h += [disc(.050,.074,OBD), disc(.0445,.080,lambda p, n: mix(OCL, OC, min(1, p.xy.length/.045))), place(lathe([(.0265,0),(.024,.007),(0,.009)], (0,0,0), "ffffff", 12, bevel=0, kind="glow_window"), (s*.0425,.0925,.057), (-90+4,0,-16*s)), place(lathe([(.0125,0),(0,.004)], (0,0,0), "14100e", 9, bevel=0), (s*.0405,.1010,.057), (-90+4,0,-14*s))]
        h += [tube([(s*.004,.104,.064),(s*.034,.112,.082),(s*.076,.092,.104),(s*.104,.050,.128)], [.010,.015,.014,0], lambda c, n: mix(OB, OCL, max(0, n.z)*.85), 5)]
        mb = MB(); [feather(mb, (s*(.052+.010*i),.030-.018*i,.112), (s*(.42+.16*i),-.10-.12*i,1), (0,1,.2), .098-.016*i, .036, OBD if i == 1 else OB, OBL, .010) for i in range(3)]; h.append(mb.obj())
    return h+[stack([(-.016,.020),(.016,.020),(.012,-.004),(0,-.030),(-.012,-.004)], [(1,0),(1,.016),(.45,.034,(0,-.010))], ["2b2a30","2b2a30","43424c","5a5966"], loc=(0,.088,.040)), *both(ball(.014, (.016,.096,.018), OCL, (1,.8,1.3), 1))]
def folded(s):
    """a closed wing: three rows of feathers down her side"""
    mb = MB()
    for j, (n, z, L, w) in enumerate(((5,.140,.175,.042),(5,.185,.110,.040),(4,.225,.080,.040))):
        for i in range(n): u = i/(n-1); a = R_(22-88*u); r = .104+.006*j; feather(mb, (s*r*math.cos(a), .92*r*math.sin(a)-.002, z+.020-.012*u), (-s*.16*math.cos(a)+s*.02, -.30-.14*u, -1), (s*math.cos(a), math.sin(a), .15), L*(1.0-.22*(1-u)), w, (OB,OBD,OB,OBL)[(i+j) % 4], (OBL,OB)[(i+j) % 2], .010)
    return [mb.obj()]
# ------------------------------------------------------------------ the druid
def head_():
    c = lambda p, n: mix(SK, SKL, max(0, n.z)*.45+max(0, n.y)*.15)
    h = [loft([(-.055,.050,.05,0,.005),(-.012,.082,(.086,.080),0,.006),(.040,.096,(.102,.100)),(.090,.098,(.100,.108)),(.140,.092,(.092,.106),0,-.004),(.180,.070,(.066,.086),0,-.010),(.205,.02,.02,0,-.014)], c, 14, sq=2.15),
        stack([(-.017,-.030),(.017,-.030),(.020,-.012),(.010,.040),(-.010,.040),(-.020,-.012)], [(1,0),(.92,.020),(.42,.036,(0,-.004))], [SK,SK,SKL,SKL], loc=(0,.094,.062))]
    for s in (1,-1):
        h += [ball(.024, (s*.050,.082,.038), c, (1.1,.7,.8), 1), ball(.0165, (s*.040,.0855,.080), "f6f4ea", (1.05,.6,.72), 2), ball(.0085, (s*.038,.0950,.080), "4f7d3a", (1,.5,1), 1), ball(.0042, (s*.0375,.0990,.080), "10150e", (1,.5,1), 1), ball(.019, (s*.040,.0830,.0905), SKD, (1.1,.8,.42), 1),
            tube(spline([(s*.008,.106,.098),(s*.036,.112,.108),(s*.072,.094,.120),(s*.104,.058,.124)], 5), [.009,.015,.016,.012,.007,0], lambda p, n: mix(HAD, HAL, .4+.6*max(0, n.z)), 6),
            stack([(0,-.026),(.050,-.012),(.110,.036),(.165,.098),(.092,.062),(.036,.040),(0,.030)], [(1,-.011),(1,.006),(.62,.001,(.018,.005))], [SK,SKL,SKL,mix(SKD, SK, .35)], loc=(s*.090,-.006,.060), rot=(0,0,-22)) if s > 0 else mir(stack([(0,-.026),(.050,-.012),(.110,.036),(.165,.098),(.092,.062),(.036,.040),(0,.030)], [(1,-.011),(1,.006),(.62,.001,(.018,.005))], [SK,SKL,SKL,mix(SKD, SK, .35)], loc=(.090,-.006,.060), rot=(0,0,-22)))]
    h += [tube([(-.050,.104,.132+.014*k),(0,.108-.004*k,.136+.015*k),(.050,.104,.132+.014*k)], [0,.0045,0], SKD, 4) for k in range(2)]
    hc = lambda k: lambda p, n: mix(mix(HAD, HA, .5+.5*math.sin(p.x*95+k)), HAL, max(0, n.z)*.75)          # white hair swept back in broad locks
    h.append(loft([(.060,.103,(.030,.112),0,-.018),(.120,.106,(.076,.118),0,-.014),(.168,.094,(.084,.108),0,-.012),(.206,.066,(.056,.080),0,-.014),(.226,.026,(.022,.034),0,-.018)], hc(0), 16))
    for i, x in enumerate((-.092,-.062,-.031,0,.031,.062,.092)):
        q = abs(x); h.append(tube(spline([(x*.62,.082-q*.36,.166-q*.10),(x*1.02,.010,.226-q*.42),(x*1.22,-.082,.176-q*.30),(x*1.18,-.120,.050),(x*1.10,-.112,-.075-.020*(i % 2)),(x*.90,-.122,-.185+q*.35)], 9), [.008,.021,.026,.027,.027,.026,.025,.021,.014,0], hc(i), 6))
    for s in (1,-1): h.append(tube(spline([(s*.094,.050,.120),(s*.112,.030,.020),(s*.118,.040,-.060),(s*.112,.062,-.130)], 5), [.008,.017,.019,.018,.013,0], hc(s), 6))
    return h
def lock(P, r, n=10, k=0.0, sides=7): return tube(spline(P, n), radii([r*.75,r,r*.92,r*.62,0], n), lambda p, m: mix(mix(HAD, HA, .55+.45*math.sin(p.x*120+p.z*24+k)), HAL, max(0, min(1, .25+.55*m.z+.35*m.y))), sides)
def beard_():
    """down to the belt, a ring round its end, a braid on both sides; ivy climbs in it and three mushrooms live there"""
    b = [loft([(-.110,.055,(.060,.02),0,.085),(-.040,.082,(.068,.05),0,.058),(.015,.094,(.060,.075),0,.032),(.052,.090,(.020,.05),0,.030)], lambda p, n: mix(HA, HAL, .4+.4*n.z), 12)]
    b += [lock([(x,.108,-.010),(x*1.15,.150,-.10),(x*1.0,.168,-.20),(x*.55,.172,-.30),(x*.25,.172,-.355)], .036, k=i) for i, x in enumerate((-.066,-.034,0,.034,.066))]
    b += [lathe([(.026,0),(.031,.005),(.031,.030),(.026,.035)], (0,.172,-.362), lambda p, n: col(BRL if n.z > .3 else BR), 9, bevel=0, kind="metal"), lock([(0,.172,-.345),(.004,.180,-.400),(-.010,.178,-.450),(.004,.174,-.490)], .030, 6, 3)]
    for s in (1,-1):
        for k in range(4): b.append(ball(.026-.002*k, (s*(.098+.006*k),.112+.010*k,-.050-.040*k), lambda p, n: mix(HAD, HAL, max(0, .45+.5*n.z)), (1,.85,.95), 1))          # the braid
        b += [lathe([(.017,0),(.021,.004),(.021,.018),(.017,.022)], (s*.120,.148,-.212), BR, 8, bevel=0, kind="metal"), lock([(s*.120,.148,-.205),(s*.126,.150,-.240),(s*.120,.150,-.282)], .020, 5, 1)]
        b += [lock([(s*.004,.128,.026),(s*.040,.136,.020),(s*.082,.122,-.020),(s*.112,.112,-.070)], .021, 7, s, 6)]          # moustache
    b.append(tube([(-.028,.122,.012),(0,.130,.014),(.028,.122,.012)], [.007,.010,.007], SKD, 5))
    v = spline([(-.082,.150,-.040),(-.040,.186,-.110),(.030,.196,-.160),(.060,.190,-.225),(.004,.200,-.290)], 12); b.append(tube(v, .0052, MOD, 4)); mb = MB(); R = random.Random(5)
    for i, p in enumerate(v[::2]+[(.070,.160,-.070),(.082,.160,-.120),(-.074,.166,-.170)]): leaf(mb, p, (R.uniform(-.7,.7),.12,-1), (R.uniform(-.2,.2),1,.35), .058 if i % 2 else .068, GREEN[i % 3], IVY, back=0)
    b.append(mb.obj()); return b+[mushroom((.052,.180,-.150), .034, .025, (.25,1,.9)), mushroom((-.088,.140,-.120), .038, .028, (-.6,.8,.9)), mushroom((.040,.186,-.185), .026, .017, (.3,1,.7))]
def staff_(x, y):
    """living wood: a stem that two others have wound themselves round; at the top they open like a hand and hold the amber"""
    st = [limb([(x,y,0),(x-.012,y+.004,.20),(x+.012,y-.006,.42),(x-.002,y,.60),(x+.010,y+.004,.80),(x-.010,y,.98),(x-.004,y,1.10)], [.019,.024,.025,.026,.029,.034,.030], 12, 8)]
    for k in range(2):
        P = [(x+math.cos(a)*r, y+math.sin(a)*r, z) for z, r, a in ((.08+z*1.02, .021+.012*z, 2.2*math.pi*z+math.pi*k) for z in (i/11 for i in range(12)))]; st.append(limb(P, [.004,.012,.013,.014,.018,.018], 16, 5, k*2))
    for k, (a, w, h) in enumerate(((20,.070,1.42),(140,.078,1.37),(260,.066,1.45))):          # the fingers
        q = lambda r, z, o=0: (x+r*math.cos(R_(a+o)), y+r*math.sin(R_(a+o)), z); st.append(limb([q(.012,1.02), q(w*.80,1.12,14), q(w*1.12,1.23,30), q(w*.86,1.32,52), q(w*1.15,h,64)], [.024,.021,.018,.013,.008], 9, 6, k, True)); st.append(limb([q(w*1.05,1.21,28), q(w*1.65,1.25,24), q(w*1.75,1.31,30)], [.010,.007,.004], 4, 4, k, True))
    st += [limb([(x,y,.72),(x+.052,y+.020,.80),(x+.060,y+.030,.90)], [.013,.009,.004], 5, 5, 1, True), limb([(x+.012,y,.36),(x-.036,y+.034,.42),(x-.034,y+.040,.49)], [.012,.008,.004], 5, 5, 2, True), moss((x-.004,y+.030,1.00), .030, (0,1,.2), 3), moss((x+.022,y+.012,.84), .024, (1,.5,.2), 4), moss((x-.012,y+.024,.24), .022, (0,1,.2), 6)]
    mb = MB(); [leaf(mb, p, d, n, .055, c, OAK) for p, d, n, c in (((x+.060,y+.030,.90),(.5,.2,.8),(0,1,.4),GREEN[1]),((x+.056,y+.024,.84),(1,.3,.1),(0,1,.6),GREEN[0]),((x-.034,y+.040,.49),(-.6,.3,.8),(0,1,.4),GREEN[1]))]; st.append(mb.obj())
    amber = [(0,0,.044,.300,(0,0,1)),(.034,.018,.028,.175,(.35,.15,1)),(-.032,.022,.026,.150,(-.40,.2,1)),(.004,-.036,.026,.165,(.05,-.4,1))]
    for i, (a, b, r, h, d) in enumerate(amber):          # facets in two kinds of light
        o = crystal(r, h, (x+a,y+b,1.115), d, 6, .34, i+2, "ffffff", "ffffff"); o.data.materials.clear(); [o.data.materials.append(mat(k)) for k in ("glow_window","glow_fire")]
        for p in o.data.polygons: p.material_index = (p.index//3+p.index % 3+i) % 2
        st.append(o)
    return st
def druid():
    reset(); R = random.Random(11)
    # ---- legs and boots, a skirt of torn green cloth, on it leaves in rows; plates of bark at the hips
    robe = []
    for s, y, yaw in ((1,.050,-12),(-1,-.025,14)): robe += [tube([(s*.075,0,.42),(s*.092,y*.6,.27),(s*.096,y,.150)], [.078,.074,.058], TR, 9), loft([(.030,.056,(.060,.058),s*.098,y),(.105,.054,.054,s*.098,y),(.185,.070,.070,s*.098,y),(.205,.080,.080,s*.098,y),(.212,.066,.066,s*.098,y)], None, 10, pal=[LE,LE,LEL,KHL]), *grp([bx((.108,.205,.072), (0,.036,0), LE, bevel=.022, taper=(.80,.76), shift=(0,-.016)), bx((.116,.215,.018), (0,.036,0), LED, bevel=.004)], (s*.098,y,0), (0,0,yaw)), *[tube([(s*.098-.060,y+.045,.105+.036*k),(s*.098,y+.068,.120+.030*k),(s*.098+.060,y+.045,.112+.036*k)], .008, LED, 4) for k in range(2)]]
    robe += [skirt(.52, .130, .165, .290, 22, 5, .050, .060, "6d7f3c", "3b3a26", a0=114, a1=426, sy=.88, seed=3, thick=.014, bow=1.1)]
    robe += [sheet(lambda u, v: ((u-.5)*(.125+.070*v), .158+.062*v+.010*math.cos(u*W2*2), .505-(.300+.045*math.sin(u*19))*v), 7, 5, .013, lambda u, v: mix(KH, KHL, .5+.5*math.sin(u*31)*(1 if v < .9 else 0)) if v < .8 else KHD, KHD)]
    mb = MB()
    for k, (z, rx, ry, L, n, a0, a1, out) in enumerate(((.300,.236,.208,.135,15,116,424,.42),(.385,.208,.184,.130,14,112,428,.38),(.455,.184,.162,.115,13,108,432,.34))):
        for i in range(n): a = R_(a0+(a1-a0)*(i+.5)/n); c, s_ = math.cos(a), math.sin(a); leaf(mb, (rx*c,ry*s_,z), (c*out+R.uniform(-.22,.22),s_*out+R.uniform(-.1,.1),-1), (c,s_,.35), L*R.uniform(.9,1.12), FALL[(i*2+k*3) % 6] if (i+k) % 4 else GREEN[(i+k) % 4], MAPLE if i % 3 else OAK, back=.62 if k == 0 else 0)
    robe.append(spare(mb.obj()))
    for s in (1,-1): robe += on(slab(.115,.215,.018,8+s,1), (s*.150,.128,.492), -40*s, 14)+on(slab(.105,.180,.018,14+s), (s*.196,.020,.492), -88*s, 16)
    # ---- the body: linen, a waistcoat of leaves, two straps, a broad belt with a pouch
    body = [loft([(.455,.158,.134),(.52,.152,.130),(.60,.164,.138),(.68,.176,(.134,.142)),(.745,.140,(.110,.120)),(.80,.075,.075)], lambda c, n: mix(KH, KHL, max(0, n.z)*.7), 14, sq=2.2), loft([(.468,.164,.142),(.474,.174,.152),(.520,.171,.149),(.526,.160,.138)], None, 14, sq=2.2, pal=[LED,LE,LEL]), loft([(.522,.162,.140),(.532,.172,.150),(.550,.170,.148),(.556,.158,.136)], None, 14, sq=2.2, pal=[KHD,KHL,KH]),
        stack([(-.036,.034),(.036,.034),(.036,-.034),(-.036,-.034)], [(1,0),(1,.012),(.66,.014),(.60,.004)], ["98a0aa","98a0aa","dfe4ea","b7bec8",LED], "metal", (0,.150,.497)), sheet(lambda u, v: (.010+(u-.5)*.040, .166+.055*v, .492-.215*v), 1, 4, .012, LEL), stack([(-.020,.012),(.020,.012),(.020,-.016),(0,-.036),(-.020,-.016)], [(1,0),(1,.012)], ["aab2bc","dfe4ea"], "metal", (.010,.218,.276), (-14,0,0))]
    mb = MB()
    for j in range(4):
        for i in range(5-(j % 2)): x = (i-(4-(j % 2))/2)*.056; z = .605+.040*j; leaf(mb, (x,(.140 if j < 3 else .124)-.9*x*x,z), (x*.8+R.uniform(-.2,.2),.16,-1), (x*1.6,1,.3), .088, FALL[(i*2+j) % 6] if (i+j) % 5 else GREEN[1], MAPLE, back=0)
    body.append(spare(mb.obj()))
    for s in (1,-1): body.append(sheet(lambda u, v, s=s: ((lambda x, z: (x, 1.07*K(z, (.52,.150,"l"),(.60,.160,"l"),(.68,.158,"l"),(.76,.128,"l"))*max(0, 1-(x/.215)**2)**.5+.008, z))(s*(.140-.250*v), .755-.235*v+(u-.5)*.040)), 1, 7, .012, LE if s > 0 else LEL))
    body += [bx((.080,.050,.100), (.158,.085,.400), LE, (0,0,-34), .014, (.92,.9)), bx((.086,.056,.044), (.158,.087,.462), LEL, (0,0,-34), .012, (.9,.8)), rivets([(.170,.120,.470)], .008, "brass", (.5,.8,0))[0]]
    # ---- the cloak: moss green, leaves in long rows that turn from gold at the shoulders to green at the hem
    def cl(u, v): w = .34+.24*v; f = (-1)**round(u*8)*(.004+.014*v); xx = (u-.5)*w; return (xx, -.128-.130*v+.34*xx*xx*(1+v)+f, .765-(.690+.035*math.sin(u*23))*v)
    cape = [sheet(cl, 8, 5, .014, lambda u, v: "5d7031" if v < .85 else "46572a", "3a4424")]; mb = MB()
    for j, (v, L, n) in enumerate(((.80,.150,7),(.64,.150,7),(.48,.145,6),(.32,.140,6),(.16,.135,5),(.02,.130,5))):
        for i in range(n): u = (i+.5)/n; p = Vector(cl(u, v)); leaf(mb, p+Vector((0,-.016-.004*j,0)), (.5*(u-.5)+R.uniform(-.25,.25),-.32,-1), (.4*(u-.5),-1,.25), L*R.uniform(.9,1.15), GREEN[(i+j) % 4] if j < 3 else FALL[(i*2+j) % 6] if j > 3 or i % 2 else GREEN[3], OAK if (i+j) % 3 else MAPLE, back=0)
    cape.append(spare(mb.obj()))
    # ---- shoulders of bark over a fringe of leaves; moss, and on the right mushrooms
    P0, E0, H0 = (.190,.0,.690), (.292,-.030,.525), (.345,.165,.565); m3 = lambda p: (-p[0],p[1],p[2])
    def up(s):
        o = [tube([(0,0,.02),(s*.050,-.012,-.08),(s*.102,-.030,-.165)], [.064,.070,.058], lambda c, n: mix(KH, KHL, max(0, n.z)*.8+.25*math.sin(c.z*70)), 9)]; mb = MB()
        for j, (z, r, L, n) in enumerate(((-.030,.098,.120,7),(.010,.086,.110,6))):
            for i in range(n): a = R_((-95 if s > 0 else 85)+190*(i+.5)/n); c, q = math.cos(a), math.sin(a); leaf(mb, (s*.026+r*c*.9,-.004+r*q,z), (c*.75,q*.55,-1), (c,q,.5), L, FALL[(i*2+j*3+(1 if s > 0 else 0)) % 6], MAPLE, back=0)
        o.append(spare(mb.obj()))
        for j, (z, r, w, h, n, tilt) in enumerate(((.022,.098,.088,.092,5,24),(.062,.080,.082,.078,4,44),(.088,.044,.078,.062,3,66))):
            for i in range(n): a = (-90 if s > 0 else 90)+180*(i+.5)/n; c, q = math.cos(R_(a)), math.sin(R_(a)); o += on(slab(w, h, .016, 20+i+5*j+(9 if s > 0 else 0), 1 if (i+j) % 3 == 0 else 0), (s*.022+r*c,r*q*1.02,z), a-90, tilt)
        o += [bx((.105,.120,.034), (s*.014,0,.082), lambda c, n: mix(BK, BKL, .6*max(0, n.z)), (0,s*8,0), .012, (.8,.8))]
        if s > 0: o += [moss((.004,.012,.118), .042, (0,0,1), 5), moss((.058,.050,.098), .030, (.4,.6,.8), 7), mushroom((.010,.034,.118), .062, .040, (-.10,.25,1)), mushroom((.046,.016,.112), .044, .028, (.3,.1,1)), mushroom((-.024,.020,.116), .034, .020, (-.4,.1,1))]
        else: o += [moss((-.040,.066,.086), .034, (-.2,.8,.7), 5), moss((-.088,-.020,.066), .030, (-.9,-.2,.6), 7)]
        return o
    def fo(d, s):          # d: elbow to hand; a sleeve, bark and thorny tendrils round the forearm
        d = Vector(d); q = d.normalized(); x = q.cross(Vector((0,0,1))).normalized() if abs(q.z) < .9 else Vector((1,0,0)); z = x.cross(q); e = [D_(a) for a in d.to_track_quat("Z","Y").to_euler()]; l = d.length
        o = [tube([(0,0,0),tuple(d*.5),tuple(d*.94)], [.056,.048,.036], KH, 9), loft([(l*.26,.058,.058),(l*.32,.066,.066),(l*.38,.058,.058)], KHL, 9, rot=e), loft([(l*.42,.054,.054),(l*.80,.048,.048)], LE, 9, rot=e)]
        for i in range(5 if s < 0 else 3): a = W2*(i/(5 if s < 0 else 3)); u = x*math.cos(a)+z*math.sin(a); M = Matrix((u.cross(-q), u, -q)).transposed(); o += [grp_m(b, Matrix.Translation(d*.36+u*.046) @ M.to_4x4()) for b in slab(.046, l*.50, .010, 60+i)]
        o.append(tube([tuple(d*(.36+.5*k/12)+(x*math.cos(k*1.05)+z*math.sin(k*1.05))*(.068-.010*k/12)) for k in range(13)], [.004]+[.0075]*11+[0], MO if s < 0 else BKL, 5)); return o
    def grp_m(o, M): o.data.transform(M); return o
    G = dict(dark=SKL); dR = Vector(H0)-Vector(E0); foreR = grp(fo(dR, 1)+grp(fist(.054, SK, (90,0,0), **G), tuple(dR)), E0); armR = grp(up(1), P0)
    EL = (-.285,-.045,.520); HL_ = (-.300,.045,.372); dL = Vector(HL_)-Vector(EL); armL = grp(up(-1), m3(P0))
    hand = [bx((.040,.070,.070), (0,0,-.052), SK, bevel=.012, taper=(.85,.85)), *[tube([(0,y,-.050),(.004,y*1.12,-.092),(.020,y*1.05,-.118)], [.013,.012,.008], SK if i % 2 else SKL, 5) for i, y in enumerate((-.026,-.008,.010,.027))], tube([(.010,.030,-.020),(.026,.050,-.045),(.024,.052,-.072)], [.014,.012,.008], SKL, 5)]
    foreL = grp(fo(dL, -1)+grp(hand, tuple(dL), (24,0,0)), EL)
    N = (0,.022,.815); head = grp(head_(), N, scale=1.16); beard = grp(beard_(), N, scale=1.16); staff = staff_(H0[0], H0[1])
    PE = (-.222,-.004,.806); ow = lambda L: grp(L, PE, (0,0,14), .98); owl = ow(owl_body()+folded(1)+folded(-1)); NK = Vector(PE)+Vector((0,.008,.268)); oh = grp(owl_head(), tuple(NK), (0,0,14), .98)
    Rig.most = 14
    r = Rig(1.0, {"Robe": (join(robe,"Robe"), None, (0,0,0)), "Body": (join(body,"Body"), None, (0,0,.50)), "Cape": (join(cape,"Cape"), "Body", (0,-.125,.755)), "Head": (join(head,"Head"), "Body", (0,.01,.80)), "Beard": (join(beard,"Beard"), "Head", (0,.110,.815)), "ArmR": (join(armR,"ArmR"), "Body", P0), "ForeR": (join(foreR,"ForeR"), "ArmR", E0), "Staff": (join(staff,"Staff"), "ForeR", H0),
        "ArmL": (join(armL,"ArmL"), "Body", m3(P0)), "ForeL": (join(foreL,"ForeL"), "ArmL", EL), "Owl": (join(owl,"Owl"), "Body", PE), "OwlHead": (join(oh,"OwlHead"), "Owl", tuple(NK))}, legs="")
    empty("Perch", PE, r.o["Body"]); empty("StaffTip", (H0[0],H0[1],1.30), r.o["Staff"]); r.hp = {"R": Vector(H0), "L": Vector(HL_)}; pole, pl = (1,-.8,-.5), (-1,-.8,-.2); s = math.sin
    def idle(t):          # leans on the staff and breathes; now and then a look at the owl. She turns her head much too far, and looks back when nobody sees it
        p = t/3.0; b = s(W2*p); at = sm((p-.40)/.10)*(1-sm((p-.74)/.12)); o = K(p, (0,0),(.10,0),(.16,-95,"o"),(.34,-98),(.40,30,"o"),(.62,34),(.68,0,"o"),(.86,0),(.90,22),(.95,0),(1,0)); lean = 4+1.2*b
        return {"Robe": {"rot": (0,0,.8*s(W2*p-1))}, "Body": {"loc": (.006,.004,.004*b), "rot": (-2+.9*b,1.5,-5+2*at)}, "Cape": {"rot": (-1.5-1.8*s(W2*p-1.0),0,1.0*s(W2*p-1.7))}, "Head": {"rot": (-3-1.5*b+3*at,lean-7*at,-6+34*at)}, "Beard": {"rot": (1.8*s(W2*p-1.2),0,2.0*s(W2*p-1.9)-3*at)}, "Owl": {"rot": (-1.0*s(W2*p-.6),2.0*s(W2*p-.3),0)}, "OwlHead": {"rot": (0,-.10*o if abs(o) > 50 else .35*o,o)}, "hands": {"R": (H0, pole), "L": ((HL_[0],HL_[1]+.004*b,HL_[2]+.004*s(W2*p-.7)), pl)}, "fix": {"Staff": (0,0,0)}}
    r.bake("idle", 3.0, idle); I = idle(0)
    def cast(t):          # the staff goes up, stands, and its foot strikes the ground: the woods have heard it. The owl ducks, and is cross
        g = lambda n, *ks: {"rot": K(t, (0,I[n]["rot"]), *ks, (1.0,I[n]["rot"]))}; hx, hy, hz = H0; h0 = I["hands"]["L"][0]; L0 = I["Body"]["loc"]
        return {"Body": {"loc": K(t,(0,L0),(.32,(0,-.012,.018),"o"),(.42,(0,-.012,.020)),(.52,(0,.018,-.028),"i"),(.68,(0,.014,-.020)),(1.0,L0)), "rot": K(t,(0,I["Body"]["rot"]),(.32,(7,0,9),"o"),(.42,(8,0,10)),(.52,(-9,0,-5),"i"),(.68,(-7,0,-4)),(1.0,I["Body"]["rot"]))}, "Head": g("Head",(.30,(10,0,-8)),(.42,(11,0,-8)),(.54,(-2,0,-2),"i"),(.70,(0,0,-2))), "Beard": g("Beard",(.34,(-6,0,0)),(.46,(6,0,0)),(.60,(-12,0,0),"o"),(.80,(4,0,0))), "Cape": g("Cape",(.32,(3,0,0)),(.44,(-5,0,0)),(.60,(-14,0,0),"o"),(.80,(-5,0,0))), "Robe": g("Robe",(.40,(0,0,3)),(.56,(0,0,-3))),
            "Owl": {"loc": K(t,(0,(0,0,0)),(.50,(0,0,0)),(.60,(0,0,.030),"o"),(.70,(0,0,0),"i"),(1,(0,0,0))), "rot": g("Owl",(.34,(5,-4,0)),(.52,(-9,4,0),"i"),(.70,(5,-2,0)))["rot"]}, "OwlHead": g("OwlHead",(.34,(8,0,0)),(.54,(-14,0,0),"i"),(.72,(4,0,46),"o"),(.88,(4,0,46))),
            "hands": {"R": (K(t,(0,H0),(.32,(hx+.01,hy+.03,hz+.215),"o"),(.42,(hx+.01,hy+.03,hz+.225)),(.52,H0,"i"),(1.0,H0)), pole), "L": (K(t,(0,h0),(.32,(h0[0]-.05,h0[1]+.05,h0[2]+.060),"o"),(.52,(h0[0]-.03,h0[1]-.03,h0[2]+.02),"i"),(.70,(h0[0]-.02,h0[1]-.02,h0[2]+.02)),(1.0,h0)), pl)}, "fix": {"Staff": K(t,(0,(0,0,0)),(.32,(-5,3,0),"o"),(.42,(-5,3,0)),(.52,(0,0,0),"i"),(1.0,(0,0,0)))}}
    r.bake("cast", 1.0, cast)
    finish("druid", 1.30, [("idle",3.0),("cast",1.0)], (0,.04,.98), .60, gap=1.6, res=512, yaw=203, ip=5)
# ------------------------------------------------------------------ the owl by herself
def owl():
    reset(); S, W = Vector((.078,.012,.228)), Vector((.285,.055,.236)); T = Vector((.600,-.030,.232)); mb1, mb2 = MB(), MB()
    # wings modelled open and flat: an arm to the wrist, then the hand with seven fingers; two rows of coverts over them. The clips fold them.
    for i in range(6): p = S.lerp(W, (i+.3)/6); feather(mb1, p+Vector((0,.004,0)), (.10*(i/5),-1,-.02), (0,0,1), .200-.006*i, .056, OB if i % 2 else OBL, OBD, .010)
    for i in range(6): p = S.lerp(W, (i+.3)/6); feather(mb1, p+Vector((0,.014,.010)), (.08,-1,-.05), (0,0,1), .110, .050, OBL if i % 2 else OB, OC, .010)
    for i in range(8): u = i/7; p = W.lerp(T, .10+.62*u); a = R_(-86+78*u**1.2); feather(mb2, p, (math.cos(a),math.sin(a),0), (0,0,1), .205+.050*math.sin(math.pi*min(1, u*1.05))-.02*u, .050, OB if i % 2 else OBL, OBD, .009)
    for i in range(6): u = i/5; p = W.lerp(T, .04+.56*u); a = R_(-88+70*u); feather(mb2, p+Vector((0,.010,.010)), (math.cos(a),math.sin(a),0), (0,0,1), .115, .046, OBL if i % 2 else OB, OC, .010)
    arm = [tube([tuple(S-Vector((.03,0,0))),tuple(S.lerp(W,.5)+Vector((0,.012,.006))),tuple(W)], [.036,.028,.021], lambda c, n: mix(OB, OBL, max(0, n.z)), 7), mb1.obj()]; han = [tube([tuple(W),tuple(W.lerp(T,.45)+Vector((0,.012,0))),tuple(W.lerp(T,.80))], [.021,.015,0], lambda c, n: mix(OB, OBL, max(0, n.z)), 6), mb2.obj()]
    m3 = lambda p: (-p[0],p[1],p[2]); f = lambda q: [mir(o) for o in q]; NK = (0,.008,.272)
    b = owl_body(); armL_, hanL = f(arm), f(han); feet = b[1:15]; core = [o for o in b if o not in feet]
    r = Rig(1.0, {"Body": (join(core,"Body"), None, (0,0,.150)), "Head": (join(grp(owl_head(), NK),"Head"), "Body", NK), "Feet": (join(feet,"Feet"), "Body", (0,.010,.075)), "WingR": (join(arm,"WingR"), "Body", tuple(S)), "TipR": (join(han,"TipR"), "WingR", tuple(W)), "WingL": (join(armL_,"WingL"), "Body", m3(S)), "TipL": (join(hanL,"TipL"), "WingL", m3(W))}, legs="")
    s = math.sin; AX = lambda v: Vector(v).normalized()
    def basis(x, y): x = AX(x); y = Vector(y); y = (y-x*y.dot(x)).normalized(); return Matrix((x, y, x.cross(y))).transposed()
    # folded: the arm lies along her side with the wrist in front, its feathers hang down and back, the hand turns back under it
    ARM = basis((.04,.80,-.60), (-.10,.60,.80)).to_quaternion(); OPEN = Quaternion((1,0,0,0)); TIPF = Quaternion((0,0,1), R_(-78))
    def wing(w, up=0, lag=0, sweep=0, pitch=0):
        q = ARM.slerp(Quaternion((0,1,0), R_(-up)) @ Quaternion((0,0,1), R_(-sweep)) @ Quaternion((1,0,0), R_(pitch)), w); t = TIPF.slerp(Quaternion((0,1,0), R_(-lag)), w); e = lambda q: [D_(a) for a in q.to_euler("XYZ")]; a, c = e(q), e(t); k = .74+.26*w; l = (0,-.078*(1-w),0); return {"WingR": {"rot": a, "scale": k, "loc": l}, "WingL": {"rot": (a[0],-a[1],-a[2]), "scale": k, "loc": l}, "TipR": {"rot": c}, "TipL": {"rot": (c[0],-c[1],-c[2])}}
    def sit(t):
        p = t/3.0; b = s(W2*p); o = K(p, (0,0),(.08,0),(.15,150,"o"),(.36,152),(.44,-40,"o"),(.66,-42),(.72,0,"o"),(1,0)); return {"Body": {"loc": (0,0,.002*b), "rot": (0,0,0)}, "Head": {"rot": (0,.25*min(40,max(-40,o)),o)}, "Feet": {"rot": (0,0,0)}, **wing(0)}
    def air(t, T1=.9, up=34, z=.30):          # deep, slow, without a sound
        p = t/T1; c = lambda d: math.cos(W2*(p-d)); return {"Body": {"loc": (0,0,z-.035*c(.03)), "rot": (-58+3*c(.2),0,0)}, "Head": {"rot": (50-3*c(.22),0,0)}, "Feet": {"rot": (-62,0,0)}, **wing(1, 4+up*c(0), .9*up*c(.17), 4, 58)}
    def soar(t): p = t/2.0; q = s(W2*p); return {"Body": {"loc": (0,0,.30+.008*q), "rot": (-62+1.5*q,3*s(W2*p-.8),0)}, "Head": {"rot": (54,0,10*s(W2*p-.4))}, "Feet": {"rot": (-66,0,0)}, **wing(1, 10+2*q, 8+3*s(W2*p-.9), 8, 62)}
    def blend(a, b, w, wings_=None):
        out = {}
        for n in r.o: qa, qb = a.get(n, {}), b.get(n, {}); out[n] = {k: tuple(x+(y-x)*w for x, y in zip(qa.get(k,(0,0,0)), qb.get(k,(0,0,0)))) for k in ("loc","rot")}
        out.update(wings_ or {}); return out
    r.bake("idle", 3.0, sit); I = sit(0); r.bake("fly", .9, air); r.bake("glide", 2.0, soar); A = air(0); lag0 = .9*34*math.cos(W2*(-.17))
    def rise(t): w = K(t, (0,0),(.16,0),(.60,1)); d = K(t, (0,0),(.13,1),(.24,0),(.6,0)); P = blend(I, A, w, wing(K(t,(0,0),(.20,1,"o"),(.6,1)), K(t,(0,0),(.20,60,"o"),(.38,-30),(.6,38)), K(t,(0,0),(.20,26),(.40,-20),(.6,lag0)), 4*w, 58*w)); x, y, z = P["Body"]["loc"]; P["Body"]["loc"] = (x, y, z-.022*d); return P
    r.bake("takeoff", .6, rise)
    def down(t): w = K(t, (0,1),(.40,0),(.8,0)); return blend(I, A, w, wing(K(t,(0,1),(.44,1),(.74,0),(.8,0)), K(t,(0,38),(.18,52),(.36,24),(.46,36),(.8,0)), K(t,(0,lag0),(.22,22),(.46,8),(.8,0)), 4*w, 58*w))
    r.bake("land", .8, down)
    def strike(t):          # rears up, throws her claws forward; they close at .30
        L = lambda n, *ks: K(t, (0,A[n]["rot"]), *ks, (.7,A[n]["rot"])); return {"Body": {"loc": K(t,(0,A["Body"]["loc"]),(.16,(0,-.10,.42),"o"),(.30,(0,.16,.13),"i"),(.42,(0,.14,.16)),(.7,A["Body"]["loc"])), "rot": L("Body",(.16,(-30,0,0),"o"),(.30,(6,0,0),"i"),(.42,(0,0,0)))}, "Head": {"rot": L("Head",(.16,(20,0,0)),(.30,(-16,0,0),"i"),(.42,(-10,0,0)))}, "Feet": {"rot": L("Feet",(.16,(-30,0,0)),(.30,(58,0,0),"i"),(.42,(50,0,0)))}, **wing(1, K(t,(0,38),(.16,58,"o"),(.30,34,"i"),(.44,-22),(.7,38)), K(t,(0,lag0),(.16,30),(.32,26),(.50,-14),(.7,lag0)), 4, K(t,(0,58),(.16,30),(.30,0),(.44,20),(.7,58)))}
    r.bake("strike", .7, strike)
    finish("owl", .70, [("idle",3.0),("fly",.9),("glide",2.0),("strike",.7),("takeoff",.6),("land",.8)], (0,.02,.26), .34, gap=1.45, res=256, yaw=203, ip=8)
# ------------------------------------------------------------------ the bough that wakes
def bough():
    """a crooked bough with a hand of twigs, as thick as a man; in a knothole an amber eye"""
    reset(); seg = [((0,0,0),(-.05,.02,.30),(.02,-.04,.62)), ((.02,-.04,.62),(.10,-.02,.90),(.04,.10,1.16)), ((.04,.10,1.16),(.0,.24,1.30),(-.04,.40,1.34))]; R = random.Random(3)
    A_ = [limb(seg[0], [.150,.125,.110], 8, 9), *[limb([(.10*math.cos(R_(a)),.10*math.sin(R_(a)),.10),(.20*math.cos(R_(a+14)),.20*math.sin(R_(a+14)),.05),(.31*math.cos(R_(a+22)),.31*math.sin(R_(a+22)),-.02)], [.060,.045,.020], 5, 6, a) for a in (10,80,150,225,300)], moss((-.06,.08,.36), .070, (-.4,1,.3), 2), moss((.07,.05,.18), .080, (.7,.6,.4), 4), mushroom((-.10,.07,.24), .075, .058, (-.6,.6,.8)), mushroom((-.09,.10,.17), .050, .038, (-.4,.8,.7))]
    B_ = [ball(.112, seg[1][0], grain(1), detail=2), limb(seg[1], [.108,.112,.085], 8, 9, 1), place(lathe([(.090,0),(.074,.030),(.056,.026)], (0,0,0), lambda p, n: mix(BKD, BKL, .5+.4*n.z), 11, bevel=0), (.075,.065,.880), (-90+10,0,-14), (1,1,1)), place(lathe([(.058,.006),(.040,.020),(0,.026)], (0,0,0), "ffffff", 10, bevel=0, kind="glow_window"), (.075,.075,.880), (-90+10,0,-14)), place(stack([(-.012,-.040),(.012,-.040),(.012,.040),(-.012,.040)], [(1,0),(1,.012)], "1d120c"), (.082,.095,.882), (0,0,-14)), limb([(.09,-.05,.98),(.22,-.10,1.12),(.26,-.08,1.28)], [.050,.030,.010], 6, 6, 2, True)]
    B_ += [moss((.02,-.02,1.04), .070, (0,-.4,1), 6)]; C_ = [ball(.086, seg[2][0], grain(2), detail=2), limb(seg[2], [.082,.070,.050], 6, 8, 2)]
    for i, (x, z, k) in enumerate(((-.16,.10,1.0),(-.05,.16,1.15),(.08,.13,1.05),(.17,.03,.85))): C_.append(limb([(-.04,.38,1.34),(-.04+x*.7,.52*k**.2,1.34+z*.8),(-.04+x*1.1,.68*k,1.30+z*.4),(-.04+x*1.15,.80*k,1.16+z*.2)], [.038,.030,.020,.006], 7, 6, i, True))
    mb, m1 = MB(), MB(); tw = [((-.04+x*q, y*k**.4, 1.34+z*f)) for x, z, k in ((-.16,.10,1.0),(-.05,.16,1.15),(.08,.13,1.05),(.17,.03,.85)) for q, y, f in ((.45,.47,.55),(.72,.52,.80),(.95,.60,.62),(1.1,.68,.40))]
    for i in range(30): p = tw[(i*5) % 16]; leaf(mb, p, (R.uniform(-1,1),R.uniform(-.6,1),R.uniform(-.7,.4)), (R.uniform(-.4,.4),R.uniform(-.4,.4),1), R.uniform(.12,.17), (GREEN+FALL[:1])[i % 5], OAK)
    for i in range(14): p = ((.26,-.08,1.27),(.24,-.095,1.20),(.21,-.10,1.11))[i % 3]; leaf(m1, p, (R.uniform(-1,1),R.uniform(-1,1),R.uniform(-.5,.8)), (R.uniform(-.4,.4),R.uniform(-.4,.4),1), R.uniform(.12,.16), (GREEN+FALL[:1])[i % 5], OAK)
    B_.append(m1.obj())
    leaves = mb.obj(); C_.append(leaves)
    r = Rig(1.0, {"Base": (join(A_,"Base"), None, (0,0,0)), "Mid": (join(B_,"Mid"), "Base", seg[1][0]), "Hand": (join(C_,"Hand"), "Mid", seg[2][0])}, legs=""); s = math.sin
    def idle(t): p = t/2.4; return {"Base": {"rot": (1.5*s(W2*p),1.2*s(W2*p-.8),0)}, "Mid": {"rot": (2.5*s(W2*p-.7),0,7*s(W2*p-.3))}, "Hand": {"rot": (5*s(W2*p-1.3),0,4*s(W2*p-1.0))}}
    I = idle(0); g = lambda t, n, *ks: K(t, (0,I[n]["rot"]), *ks, (.9,I[n]["rot"])); lo = {"Base": ((0,-.06,-1.05),(26,0,-24)), "Mid": (None,(46,0,0)), "Hand": (None,(-70,0,0))}
    def wake(t, T1=.8, inv=False): u = 1-t/T1 if inv else t/T1; w = K(u, (0,0),(.7,1.06),(1,1)); return {n: {"rot": tuple(a+(b-a)*w for a, b in zip(lo[n][1], I[n]["rot"])), **({"loc": tuple(x*(1-w) for x in lo[n][0])} if lo[n][0] else {})} for n in lo}
    def lash(t): return {"Base": {"rot": g(t,"Base",(.24,(16,0,-10),"o"),(.40,(-26,0,4),"i"),(.55,(-22,0,4)))}, "Mid": {"rot": g(t,"Mid",(.24,(34,0,-8),"o"),(.40,(-24,0,2),"i"),(.55,(-20,0,2)))}, "Hand": {"rot": g(t,"Hand",(.24,(40,0,0),"o"),(.42,(-8,0,0),"i"),(.58,(0,0,0)))}}
    r.bake("idle", 2.4, idle); r.bake("wake", .8, wake); r.bake("sleep", .8, lambda t: wake(t, .8, True)); r.bake("lash", .9, lash)
    finish("bough", 1.55, [("idle",2.4),("lash",.9),("wake",.8),("sleep",.8)], (0,.1,.95), .60, gap=1.9, res=256, yaw=203, ip=8)
ALL_ = dict(druid=druid, owl=owl, bough=bough)
if __name__ == "__main__":
    for n in next((a[7:].split(",") for a in ARGS if a.startswith("--only=")), list(ALL_)): ALL_[n]()
