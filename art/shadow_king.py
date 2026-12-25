"""Mini boss: the Shadow King. He wears the night as a mantle and holds it open over whoever walks beside him.   python art/build.py shadow_king.py [--look] [--film] [--out=folder]
Rules of units.py (rig, +Y is the front, his right hand is +X); a blow lands at 0.4 s of "attack", death lasts 1.2 s; "shake" = he throws the mantle wide.
Known from above by the crescent moon behind his head and the wide starry mantle with its pale hem. In the dark between its folds gleam the eyes of those he hides."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units2 import *
import units
OUT = next((a[6:] for a in ARGS if a.startswith("--out=")), None)
if OUT: units.SHOTS = OUT
C, CM, CD, HEM, IN = "4a4fb0", "353a8c", "23265f", "cdd8ff", "0a0c1a"; SI, SIL, SID = "c9d3ee", "f4f7ff", "7f8bb4"
def star(p, d, r):
    """a small star of light on the cloth"""
    o = [((r if i % 2 == 0 else r*.34)*math.cos(R_(45*i+90)),(r if i % 2 == 0 else r*.34)*math.sin(R_(45*i+90))) for i in range(8)]
    q = [D_(a) for a in Vector(d).to_track_quat("Y", "Z").to_euler()]; return stack(o, [(1,-.006),(1,.004),(.3,.012)], ["fff"*2], "glow_frost", p, q)
def shadow_king():
    reset(); rn = random.Random(8)
    # the mantle: from the shoulders to the ground, open before him like the flap of a tent
    N = 26
    def m(u, v):
        a = R_(128+284*u); i = round(u*N); fold = 1+.050*v*(1 if i % 2 else -1); r_ = .185+.055*v+.255*v**1.8; z = 1.27-1.245*v
        return Vector((r_*fold*math.cos(a), r_*fold*math.sin(a)*1.02, z+(.035 if v > .99 and i % 2 else 0)))
    def mc(u, v): i = int(u*N); k = mix(C, CM, min(1, v*1.5)) if v < .6 else mix(CM, CD, (v-.6)*2); return col(HEM) if v > .90 or u < .04 or u > .96 else mix(k, CD, .30) if i % 2 else k
    def on(u, v): p = m(u, v); n = (m(min(1,u+.02), v)-m(u-.02, v)).cross(m(u, min(1,v+.03))-m(u, v-.03)).normalized(); n = n if n.x*p.x+n.y*p.y > 0 else -n; return p+n*.022, n
    robe = [sheet(m, N, 9, .026, mc, IN), loft([(.03,.41,.36,0,-.05),(.45,.30,.26,0,-.03),(.95,.20,.16),(1.25,.13,.11)], IN, 12)]
    robe += [star(*on(u, v), r_) for u, v, r_ in ((.27,.42,.050),(.36,.62,.036),(.44,.34,.040),(.53,.55,.060),(.62,.36,.036),(.68,.66,.045),(.76,.46,.036),(.30,.78,.034),(.50,.78,.034),(.60,.80,.030),(.84,.68,.040),(.17,.60,.040))]
    # who hides in there: three pairs of eyes, none at the same height
    for x, y, z, w, k in ((-.085,.285,.27,.030,"glow_eye"),(.095,.250,.42,.036,"glow_eye_red"),(-.030,.200,.60,.026,"glow_eye")): robe += [eye(x+s*w*1.05, y, z, w*1.35, w*.85, k, 14) for s in (-1,1)]
    def train(u, v):
        w = .52*(1+.18*v-.55*v**3); i = round(u*8); z = .035+.20*(1-v)**2.2+(.018 if i % 2 else 0); return Vector(((u-.5)*w, -.36-.62*v-(.09 if i % 2 and v > .99 else 0), z))
    tail = [sheet(train, 8, 5, .022, lambda u, v: HEM if v > .82 or abs(u-.5) > .44 else CM if int(u*8) % 2 else CD, IN), *[star(train(u, v)+Vector((0,0,.028)), (0,-.1,1), r_) for u, v, r_ in ((.3,.35,.045),(.66,.55,.036),(.45,.68,.030))]]
    # breast: a chain of office with a dark stone, a high collar like folded wings
    body = [loft([(1.02,.15,.115),(1.14,.205,.145),(1.24,.215,.140),(1.31,.13,.10),(1.36,.07,.07)], CD, 12), tube([((.205*math.cos(R_(a)),.150*math.sin(R_(a))+.012,1.265-.10*max(0,math.sin(R_(a)))**2) ) for a in range(0,361,20)], .020, SI, 5, "metal"), stack(hexo(.062,.075), [(1,-.01),(1,.018),(.68,.030),(.60,.020)], [SI,SI,SIL,CD,CD], "metal", (0,.165,1.13)), star((0,.200,1.13), (0,1,0), .036),
        skirt(1.24,1.60,.145,.275,14,2,.02,.02,CM,CD,a0=166,a1=374,sy=.95,seed=5,thick=.022,bow=1.0,trim=HEM)]
    # the moon he stole: a crescent, both horns up
    a0, a1, n = -218, 38, 26; outer = [(.45*math.cos(R_(a0+(a1-a0)*i/n)), .45*math.sin(R_(a0+(a1-a0)*i/n))) for i in range(n+1)]; e0, e1 = Vector((*outer[0],0)), Vector((*outer[-1],0)); cy = .165; r_ = math.hypot(e0.x, e0.y-cy); b0 = D_(math.atan2(e0.y-cy, e0.x)); b1 = D_(math.atan2(e1.y-cy, e1.x)); b0 -= 360 if b0 > 0 else 0
    inner = [(r_*math.cos(R_(b1+(b0-b1)*i/n)), cy+r_*math.sin(R_(b1+(b0-b1)*i/n))) for i in range(1, n)]
    strip = []; q = 13
    def cres(dep, k, c, kind):          # both arcs drawn as one band of quads, or the thin horns would tear
        bm = bmesh.new(); F = []
        for i in range(n+1):
            o = Vector((*outer[i], 0)); j = Vector((*(([outer[0]]+inner[::-1]+[outer[-1]])[i]), 0)); mid_ = (o+j)/2; o, j = mid_+(o-mid_)*k, mid_+(j-mid_)*k; F.append([bm.verts.new((v.x, y, v.y)) for v, y in ((o,-dep),(o,dep),(j,dep),(j,-dep))])
        for a, b in zip(F, F[1:]):
            for t in range(4): bm.faces.new((a[t], a[(t+1) % 4], b[(t+1) % 4], b[t]))
        bm.faces.new(F[0][::-1]); bm.faces.new(F[-1]); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return mk(bm, c, kind)
    moon = grp([cres(.022, 1, lambda c, k: col(SIL) if abs(k.y) > .5 else col(SI), "metal"), cres(.030, .42, "fff"*2, "glow_frost")], (0,-.120,1.70), (18,0,0)); body += moon
    # the face: a long silver mask under a deep hood, and a thin crown of black thorns
    head = [loft([(-.03,.13,(.115,.13),0,-.01),(.06,.150,(.125,.15),0,-.01),(.17,.150,(.130,.155),0,-.014),(.25,.120,(.115,.135),0,-.025),(.31,.070,(.075,.08),0,-.045),(.345,.015,.02,0,-.075)], None, 12, pal=[CM,C,C,CM,CM]), ball(.112, (0,.045,.12), IN, (1,.85,1.4), 2),
        stack([(0,-.155),(.050,-.095),(.078,.0),(.080,.075),(.050,.120),(0,.130),(-.050,.120),(-.080,.075),(-.078,.0),(-.050,-.095)], [(1,-.03),(1,.006),(.72,.036),(.22,.054)], [SID,SI,SI,SIL,SIL], "metal", (0,.120,.135), (-4,0,0), bend=3.0), bx((.016,.030,.150), (0,.168,.055), SIL, (-4,0,0), .006, (.6,.7), "metal"),
        *both(stack([(-.036,-.016),(.004,-.018),(.040,.012),(.044,.030),(.0,.016)], [(1,-.02),(1,.010)], ["fff"*2], "glow_frost", (.038,.158,.150), (0,0,-14)), stack([(-.03,.0),(.02,-.05),(.03,-.09),(.0,-.05)], [(1,-.01),(1,.004)], [CD], loc=(.046,.152,.10), rot=(0,0,-14)))]
    head += [loft([(.205,.142,(.132,.150),0,-.014),(.212,.156,(.146,.164),0,-.014),(.240,.150,(.140,.158),0,-.016),(.247,.134,(.124,.144),0,-.018)], None, 12, "metal", pal=[SID,"1b1c2c","1b1c2c"])]
    for i, a in enumerate(range(90, 450, 40)): c, s = math.cos(R_(a)), math.sin(R_(a)); h = (.22,.13)[i % 2]; head.append(tube([(.142*c,.142*s-.014,.225),(.180*c,.180*s-.014,.225+h*.45),(.168*c,.168*s-.014,.225+h)], [.022,.017,0], "23243a", 5, "metal"))
    head = grp(head, (0,.055,1.335), (4,0,0), 1.10)
    # an arm and the side of the mantle that hangs from it: one great wing of cloth
    PS = (.175,0,1.235); A_ = [Vector((0,0,0)), Vector((.22,.03,.070)), Vector((.42,.095,.200))]
    def rail_(u): return A_[0].lerp(A_[1], u*2) if u < .5 else A_[1].lerp(A_[2], u*2-1)
    def w_(u, v):
        i = round(u*8); d = (.98-.52*u)*(1-(.10 if i % 2 == 0 and v > .99 else 0)); p = rail_(u); return Vector((p.x+.10*v*u+.035*v, p.y-.02-.16*math.sin(v*1.9)*(.4+.6*u)-(.03 if i % 2 else 0)*v, p.z+.02-d*v))
    wing = [sheet(w_, 8, 6, .024, lambda u, v: HEM if v > .86 or u > .90 else mix(C if v < .4 else CM, CD, .30 if int(u*8) % 2 else 0), lambda u, v: mix(IN, CD, .55 if int(u*8) % 2 else .3)), *[star(w_(u, v)+Vector((0,-.034,0)), (0,-1,.2), r2) for u, v, r2 in ((.36,.35,.042),(.62,.55,.034),(.30,.68,.030))], *[star(w_(u, v)+Vector((0,.030,0)), (0,1,.1), r2) for u, v, r2 in ((.45,.40,.038),(.65,.62,.030))],
        tube([A_[0],A_[1],A_[2]], [.085,.080,.085], CM, 8), dome(.120,.085,CM,9,HEM,"vc",.022), tube([A_[2]-Vector((.03,.01,.03)),A_[2]+Vector((.012,.004,.018))], [.080,.094], HEM, 8), bx((.075,.050,.090), A_[2]+Vector((.015,.005,.005)), SI, (0,28,0), .014),
        *[tube([A_[2]+Vector((.050+.012*k,-.030+.026*k,.070-.012*k)), A_[2]+Vector((.082+.034*k,-.045+.036*k,.150-.030*k)), A_[2]+Vector((.070+.050*k,-.030+.050*k,.225-.050*k))], [.017,.016,0], SIL if k % 2 else SI, 5) for k in range(4)], tube([A_[2]+Vector((.005,.030,.045)),A_[2]+Vector((-.035,.060,.085)),A_[2]+Vector((-.040,.085,.140))], [.017,.015,0], SI, 5)]
    wL = grp([mir(o) for o in wing], (-PS[0],0,PS[2])); wR = grp(wing, PS); S = 1.76
    r = Rig(S, {"Body": (join(body,"Body"), None, (0,0,1.10)), "Robe": (join(robe,"Robe"), "Body", (0,0,1.22)), "Head": (join(head,"Head"), "Body", (0,.03,1.34)), "WingR": (join(wR,"WingR"), "Body", PS), "WingL": (join(wL,"WingL"), "Body", (-PS[0],0,PS[2])), "Tail": (join(tail,"Tail"), None, (0,-.30,.10))}, legs="")
    T = 2.4
    def glide(t, go=1.0):
        p = t/T; q = lambda d, k=1: math.sin(k*W2*p-d)
        return {"Body": {"loc": (.014*q(0),0,.018+.018*q(.4,2)), "rot": (-5*go+1.4*q(.6,2), 2*q(0), 3*q(.5))}, "Robe": {"rot": (4*go+1.8*q(1.4,2), -2*q(.3), -3*q(.8)), "scale": (1+.018*q(.2,2),1+.018*q(.2,2),1)}, "Head": {"rot": (3*go-2*q(1.0,2), -2*q(.2), -9*q(.7))}, "WingR": {"rot": (-7*go+4*q(1.5,2), -3+4*q(.9,2), 10-3*q(1.3,2))}, "WingL": {"rot": (-7*go+4*q(1.9,2), 3-4*q(1.2,2), -10+3*q(1.6,2))}, "Tail": {"rot": (1.5+1.5*q(1.0,2), 0, 7*q(1.0)), "scale": (1,.72+.28*go+.03*q(.4,2),1)}}
    r.bake("walk", T, glide); r.bake("idle", T, lambda t: glide(t, 0.0)); I = glide(0); g = lambda t, L, n, *ks: {"rot": K(t, (0,I[n]["rot"]), *ks, *([(L,I[n]["rot"])] if L else []))}
    def atk(t):          # both sides of the mantle go up like the wings of an owl and close over what stands before him
        k = lambda n, *ks: g(t, .8, n, *ks)
        return {"Body": {"loc": K(t,(0,I["Body"]["loc"]),(.27,(0,-.08,.14)),(.4,(0,.14,.0),"i"),(.55,(0,.14,.0)),(.8,I["Body"]["loc"])), **k("Body",(.27,(13,0,0)),(.4,(-27,0,0),"i"),(.55,(-28,0,0)))}, "Robe": k("Robe",(.27,(-12,0,0)),(.42,(20,0,0),"o"),(.55,(18,0,0))), "Head": k("Head",(.27,(-6,0,0)),(.4,(14,0,0),"i"),(.55,(15,0,0))), "WingR": k("WingR",(.27,(-10,-30,-22)),(.31,(-10,-32,-24)),(.4,(18,12,62),"i"),(.55,(20,14,66))), "WingL": k("WingL",(.27,(-10,30,22)),(.31,(-10,32,24)),(.4,(18,-12,-62),"i"),(.55,(20,-14,-66))), "Tail": {"rot": (1.5,0,0)}}
    r.bake("attack", .8, atk)
    def wide(t):          # throws the night open: whoever is near is gone from sight
        k = lambda n, *ks: g(t, 1.6, n, *ks); q = math.sin(t*9)*(2.5 if .4 < t < 1.2 else 0)
        return {"Body": {"loc": K(t,(0,I["Body"]["loc"]),(.35,(0,.02,-.02)),(.6,(0,-.02,.10),"o"),(1.2,(0,-.02,.09)),(1.6,I["Body"]["loc"])), **k("Body",(.35,(-10,0,0)),(.6,(8,0,0),"o"),(1.2,(7,0,0)))}, "Robe": {**k("Robe",(.35,(6,0,0)),(.6,(-6,0,0))), "scale": K(t,(0,(1,1,1)),(.35,(.92,.92,1)),(.6,(1.10,1.10,1),"o"),(1.2,(1.08,1.08,1)),(1.6,(1,1,1)))}, "Head": k("Head",(.35,(-12,0,0)),(.6,(12,0,0),"o"),(1.2,(10,0,0))), "WingR": k("WingR",(.35,(6,22,34)),(.6,(-4,-16+q,-14),"o"),(1.2,(-4,-14+q,-12))), "WingL": k("WingL",(.35,(6,-22,-34)),(.6,(-4,16-q,14),"o"),(1.2,(-4,14-q,12))), "Tail": {"rot": (1.5,0,0)}}
    r.bake("shake", 1.6, wide)
    def dth(t):          # there was nobody in it: the mantle sinks into itself, the moon goes down last
        k = lambda n, *ks: g(t, 0, n, *ks)
        return {"Body": {"loc": K(t,(0,I["Body"]["loc"]),(.25,(0,-.05,.13),"o"),(.85,(0,-.10,-1.00),"i"),(1.2,(0,-.12,-1.06))), **k("Body",(.25,(14,0,0),"o"),(.85,(34,0,12),"i"),(1.2,(58,0,16)))}, "Robe": {**k("Robe",(.25,(-10,0,0)),(.85,(-34,0,-10)),(1.2,(-58,0,-14))), "scale": K(t,(0,(1,1,1)),(.25,(.92,.92,1.02)),(.85,(1.30,1.30,.10),"i"),(1.2,(1.42,1.42,.05)))}, "Head": k("Head",(.25,(16,0,8),"o"),(.85,(-14,0,-16),"i"),(1.2,(-20,0,-20))), "WingR": {**k("WingR",(.25,(0,-34,-10),"o"),(.85,(-62,24,0),"i"),(1.2,(-128,20,-10))), "scale": K(t,(0,(1,1,1)),(.25,(1,1,1)),(.85,(1.1,1,.35)),(1.2,(1.1,1,.25)))}, "WingL": {**k("WingL",(.25,(0,34,10),"o"),(.85,(-62,-24,0),"i"),(1.2,(-128,-20,10))), "scale": K(t,(0,(1,1,1)),(.25,(1,1,1)),(.85,(1.1,1,.35)),(1.2,(1.1,1,.25)))}, "Tail": {"rot": (1.5,0,0), "scale": K(t,(0,(1,1,1)),(1.2,(1.1,1,.5)))}}
    r.bake("death", 1.2, dth)
    finish("shadow_king", 3.2, [("walk",T),("attack",.8),("shake",1.6),("idle",T),("death",1.2)], (.02,.24,2.6), 1.6, gap=3.7)
if __name__ == "__main__": shadow_king()
