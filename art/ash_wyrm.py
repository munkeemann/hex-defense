"""The Ash Wyrm, second of the big bads of night 50: a dragon burnt black, with the fire still in him.   python art/build.py ash_wyrm.py [--look] [--film=walk]
Clips: walk = he FLIES (as every flyer's), crawl = he walks, land, rise = he takes wing, breathe = fire from the air, spew = fire from the ground, and what all three have (art/beasts.py). scripts/boss/ash_wyrm.gd changes walk and crawl when he comes down.
Node Maw = where the fire comes out."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beasts import *
BK, SI, BE, BE2 = "524b58", "6b6170", "b87a58", "8d5642"; PL, PT = "2b2731", "a89a96"; HO, HT = "2f2a33", "e3d3b4"; M1, M2, M3 = "a8382a", "7a2530", "45222e"; BO = "6e6270"
def hide(c, n):
    if n.z < -.42: return mix(BE, BE2, .9 if int((c.y+9)*5.2) % 2 else .0)
    k = noise.noise(c*2.3); return mix(mix(SI, BK, max(0, min(1, n.z*1.1+.35))), "8b7f86", max(0, k)*.45)
def crack(p, d, n, L, w):
    """a split in the hide: the fire shows. p on the skin, d along it, n outward"""
    d = V(*d).normalized(); n = V(*n).normalized(); x = d.cross(n); M = Matrix((x, d, n)).transposed().to_4x4(); o = [(-w,-.15*L),(-.2*w,-.5*L),(.5*w,-.2*L),(w,.12*L),(.1*w,.5*L),(-.5*w,.18*L)]
    bm = bmesh.new(); top = [bm.verts.new((a, b, .014)) for a, b in o]; low = [bm.verts.new((a*1.15, b*1.05, -.05)) for a, b in o]; bm.faces.new(top)
    for i in range(6): bm.faces.new((low[i], low[(i+1) % 6], top[(i+1) % 6], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); q = mk(bm, "fff"*2, "glow_ember"); q.data.transform(Matrix.Translation(p) @ M); return q
def crest(pts, h, lean=.55, every=1):
    """the plates down his back, burning at the root"""
    out = []
    for i, (y, z, k) in enumerate(pts):
        a = h*k; o = [(-.30*a,-.16*a),(.26*a,-.16*a),(.10*a,.34*a),(-lean*a,1.0*a),(-.34*a,.30*a)]
        out.append(place(stack(o, [(.72,-.055*k),(1,0),(.72,.055*k)], [PL,PT,PT,PL], loc=(0,0,0)), (0,y,z), (0,0,90)))
        out.append(place(stack([(-.36*a,-.12*a),(.34*a,-.12*a),(.22*a,.13*a),(-.34*a,.15*a)], [(.8,-.085*k),(1,0),(.8,.085*k)], ["fff"*2]*4, "glow_ember"), (0,y,z), (0,0,90)))
    return out
def wyrm():
    reset()
    body = [loft([(-1.32,.26,(.25,.22),0,1.58),(-1.05,.42,(.38,.36),0,1.58),(-.70,.50,(.46,.44),0,1.58),(-.25,.47,(.44,.44),0,1.60),(.25,.56,(.52,.54),0,1.62),(.65,.62,(.58,.60),0,1.68),(1.0,.54,(.52,.48),0,1.78),(1.24,.38,(.37,.33),0,1.90)], hide, 16, axis="y", sq=2.15),
        *crest([(-1.12,2.00,.62),(-.78,2.10,.78),(-.42,2.10,.86),(-.04,2.13,1.0),(.36,2.19,1.08),(.76,2.27,1.0),(1.08,2.31,.84)], .52)]
    for sx in (-1, 1):
        for y, a, L in ((.80,18,.52),(.52,-14,.60),(.20,22,.44),(-.12,-10,.42),(-.44,16,.40),(-.76,-6,.32)): r_ = .60 if y > .3 else .51; body.append(crack((sx*r_*math.cos(R_(a))*.985, y, 1.64+r_*.95*math.sin(R_(a))), (0,.55,.8 if a > 0 else -.7), (sx*math.cos(R_(a)),0,math.sin(R_(a))), L, .058))
    N1, N2, HD = V(0,1.10,1.88), V(0,1.62,2.46), V(0,1.98,3.10)
    neck1 = [tube([(0,.92,1.76),N1+V(0,.06,.04),(0,1.42,2.18),(0,1.60,2.44),(0,1.66,2.56)], [.42,.40,.345,.300,.27], hide, 14), *crest([(1.12,2.34,.74),(1.32,2.56,.68)], .48, .75), *both(crack((.33,1.36,2.13),(0,.6,.8),(1,0,.05),.42,.046))]
    neck2 = [tube([(0,1.54,2.34),N2+V(0,.02,.04),(0,1.80,2.78),(0,1.94,3.06),(0,2.02,3.18)], [.27,.295,.255,.235,.20], hide, 13), *crest([(1.50,2.76,.62),(1.62,3.02,.56),(1.74,3.24,.48)], .46, .85), *both(crack((.245,1.80,2.76),(0,.4,.9),(1,0,0),.36,.040))]
    hd = [loft([(-.22,.17,(.16,.15),0,.02),(-.05,.275,(.215,.18),0,.02),(.16,.290,(.205,.15),0,.02),(.36,.225,(.150,.10),0,.01),(.62,.175,(.110,.07),0,-.015),(.86,.150,(.105,.06),0,-.030),(.98,.085,(.060,.04),0,-.030)], hide, 13, axis="y", sq=2.5),
        *both(tube([(.17,-.02,.15),(.30,-.30,.30),(.36,-.66,.40),(.30,-1.00,.62),(.24,-1.16,.86)], [.115,.105,.082,.050,0], lambda c, n: mix(HO, HT, max(0, min(1, (-c.y-.35)*1.5))), 8), tube([(.24,.02,-.02),(.42,-.22,-.04),(.50,-.48,.06)], [.075,.058,0], HO, 6), tube([(.22,.06,-.10),(.34,-.12,-.22),(.38,-.34,-.22)], [.06,.045,0], HO, 6),
            bx((.12,.32,.075), (.165,.20,.155), PL, (10,-18,-14), .022, (.8,.75)), eye(.262,.215,.085,.200,.100,"glow_eye",66), bx((.05,.30,.05), (.235,.20,.150), PL, (8,-10,-12), .014), tube([(.05,.92,.02),(.075,.90,.085),(.060,.80,.10)], [.030,.034,.0], PL, 6), *[spike((.150-.012*i,.44+.13*i,-.055),(.156-.012*i,.46+.13*i,-.185+.02*(i%2)),.030,HT,5) for i in range(4)], *[spike((.02+.07*i,-.10-.02*i,.21-.04*i),(.04+.10*i,-.44,.44-.10*i),.060,PL,5) for i in range(2)]),
        spike((0,.80,.06),(0,.90,.26),.050,HO,6), spike((0,.60,.09),(0,.66,.22),.040,HO,6), bx((.24,.70,.03), (0,.48,-.080), "fff"*2, kind="glow_fire", bevel=0)]
    hd = grp(hd, tuple(HD+V(0,.08,.06)), (-8,0,0)); JW = HD+V(0,.13,-.05)
    jw = [loft([(-.10,.19,(.03,.10),0,-.05),(.10,.225,(.03,.11),0,-.06),(.40,.150,(.03,.075),0,-.065),(.68,.115,(.03,.055),0,-.060),(.82,.06,(.02,.03),0,-.05)], lambda c, n: col(BE) if n.z < -.3 else col(SI), 10, axis="y", sq=2.4), bx((.17,.62,.03), (0,.36,-.035), "fff"*2, kind="glow_fire", bevel=0), *both(*[spike((.135-.012*i,.32+.14*i,-.04),(.140-.012*i,.33+.14*i,.085),.027,HT,5) for i in range(4)], spike((.17,-.02,-.10),(.24,-.26,-.20),.05,PL,5))]
    jw = grp(jw, tuple(JW), (-20,0,0))
    # wings: shoulder to wrist, then four long fingers; the skins are torn and singed at the rim
    S0, W0 = V(.40,.62,2.12), V(1.95,.98,2.52); hin = V(1.95,-1.05,2.40)
    def inner(u, v): f = S0.lerp(W0, u); b = V(.34,-.80,1.90).lerp(hin, u); b.y += .34*math.sin(PI*u); q = f.lerp(b, v); q.z += .10*math.sin(PI*u)*math.sin(PI*v)-.05*v*math.sin(PI*u); return q
    tips = [V(4.15,.62,2.56),V(4.00,-.55,2.50),V(3.30,-1.35,2.44),hin]
    hole = [.0,.30,.16,.05,.0,.36,.12,.24,.0,.22,.30,.10,.0]
    def outer(u, v):
        x = u*3; i = min(2, int(x)); w = x-i; a, b = tips[i], tips[i+1]; e = 1-(.20*math.sin(PI*w)+hole[round(u*12)]*.42 if v > .99 else .20*math.sin(PI*w)*v); p = a.lerp(b, w); q = W0+(p-W0)*(v*e); q.z += .075*math.sin(PI*w)*v; return q
    # (red where the light comes through, black where it burnt)
    sk = lambda u, v: M3 if v > .84 else mix(M2, M1, max(0, 1-abs(v-.35)*2.2)); arm_c = lambda c, n: mix(SI, BO, .5) if n.z > .2 else col(BK)
    In = [tube([S0-V(.10,.05,.06),S0.lerp(W0,.30)+V(0,.03,.10),S0.lerp(W0,.55)+V(0,.0,.10),W0], [.175,.135,.110,.090], arm_c, 9), sheet(inner, 8, 5, .022, sk, sk), tube([W0,W0+V(.02,.22,.10),W0+V(.10,.40,.02)], [.060,.050,0], HT, 6), ball(.115, tuple(W0), BK, detail=1), *[spike(tuple(S0.lerp(W0,q)+V(0,.03,.16)), tuple(S0.lerp(W0,q)+V(.05,-.10,.36)), .05, PL, 5) for q in (.35,.65)]]
    Out = [sheet(outer, 12, 5, .020, sk, sk), *[tube([W0, W0.lerp(tp,.5)+V(0,.03,.045), W0.lerp(tp,.82)+V(0,.015,.02), tp+(tp-W0).normalized()*.10], [.075,.052,.034,0], arm_c, 6) for tp in tips[:3]], *[spike(tuple(tp), tuple(tp+(tp-W0).normalized()*.26), .036, HT, 5) for tp in tips[:2]]]
    lIn, lOut = [mir(o) for o in In], [mir(o) for o in Out]
    # legs
    def paw(k=1.0): return [loft([(-.16,.10,.10,0,.10),(-.02,.155,.135,0,.135),(.14,.165,.095,0,.095),(.24,.12,.055,0,.055)], BK, 9, axis="y", sq=2.6), *[tube([(x,.16,.10),(x*1.35,.33,.10),(x*1.5,.46,.015)], [.062,.054,0], HT, 6) for x in (-.115,0,.115)], tube([(0,-.10,.10),(0,-.26,.12),(0,-.34,.02)], [.05,.04,0], HT, 5)]
    F = (V(.56,.72,1.50), V(.80,.46,.84), V(.80,.72,.20)); H = (V(.48,-.86,1.50), V(.80,-.50,.86), V(.76,-.98,.20)); legs = {}
    def limb(a, b, r0, r1, r2, c): m = a.lerp(b, .45); o = (V(m.x,0,0)-V(a.x*.5,0,0)).normalized()*.05; return tube([a.lerp(b,-.10), m+o, b.lerp(a,-.06)], [r0,r1,r2], c, 10)
    for nm, J, big in (("F",F,.92),("H",H,1.12)):
        a, b, c = J
        up = [limb(a, b, .30*big, .29*big, .165*big, hide), spike(tuple(b+V(0,.05 if nm == "H" else -.05,.02)), tuple(b+V(.05,.30 if nm == "H" else -.34,.12)), .085, PL, 5)]
        if nm == "H": up.append(crack(tuple(a.lerp(b,.35)+V(.315,.02,0)), (0,.4,-.9), (1,0,.15), .34, .045))
        lo = [limb(b, c, .165*big, .135*big, .115*big, lambda c_, n: col(SI) if n.y > 0 else col(BK))]; ft = grp(paw(), (c.x, c.y, 0), (0,0,-8), big)
        for s_, k in ((1, nm+"R"), (-1, nm+"L")):
            f = (lambda l: l) if s_ > 0 else (lambda l: [mir(o) for o in l]); m = lambda p: (s_*p.x, p.y, p.z)
            for n, g, at, par in (("Thigh",up,a,"Body"),("Shin",lo,b,"Thigh"+k),("Foot",ft,c,"Shin"+k)): legs[n+k] = (join(f([copy(o) for o in g]) if s_ > 0 else [place(copy(o), scale=(-1,1,1)) for o in g], n+k), par, m(at))
    T1, T2, T3 = V(0,-1.18,1.58), V(0,-2.15,1.34), V(0,-3.10,1.05)
    t1 = [tube([(0,-1.02,1.60),(0,-1.45,1.52),(0,-1.85,1.42),(0,-2.24,1.31)], [.30,.255,.215,.175], hide, 12), *crest([(-1.42,1.80,.58),(-1.76,1.68,.52),(-2.06,1.55,.46)], .50)]
    t2 = [tube([(0,-2.08,1.36),(0,-2.45,1.24),(0,-2.80,1.13),(0,-3.18,1.03)], [.178,.155,.128,.105], hide, 10), *crest([(-2.40,1.42,.42),(-2.72,1.31,.38),(-3.00,1.20,.34)], .48)]
    t3 = [tube([(0,-3.02,1.07),(0,-3.45,.96),(0,-3.85,.92),(0,-4.15,.95)], [.106,.080,.055,.04], hide, 8), place(stack([(0,-.10),(.20,.14),(.13,.34),(.0,.80),(-.13,.34),(-.20,.14)], [(.55,-.05),(1,0),(.55,.05)], [PL,PT,PT,PL]), (0,-4.02,.93), (90,0,0)), *both(spike((.05,-3.95,.94),(.42,-4.20,1.02),.06,PL,5))]
    m = lambda p: (-p.x,p.y,p.z)
    r = Beast(1.0, {"Body": (join(body,"Body"), None, (0,0,1.60)), "Neck": (join(neck1,"Neck"), "Body", tuple(N1)), "Neck2": (join(neck2,"Neck2"), "Neck", tuple(N2)), "Head": (join(hd,"Head"), "Neck2", tuple(HD)), "Jaw": (join(jw,"Jaw"), "Head", tuple(JW)),
        "WingR": (join(In,"WingR"), "Body", tuple(S0)), "HandR": (join(Out,"HandR"), "WingR", tuple(W0)), "WingL": (join(lIn,"WingL"), "Body", m(S0)), "HandL": (join(lOut,"HandL"), "WingL", m(W0)), "Tail": (join(t1,"Tail"), "Body", tuple(T1)), "Tail2": (join(t2,"Tail2"), "Tail", tuple(T2)), "Tail3": (join(t3,"Tail3"), "Tail2", tuple(T3)), **legs}, ball=.18, heel=.12, knee={"FR":1,"FL":1,"HR":-1,"HL":-1}, tips={k: (0,0,0) for k in ("FR","FL","HR","HL")})
    for k in ("FR","FL","HR","HL"): r.piv.pop("ank"+k)
    e = empty("Maw", HD+V(0,1.12,-.10), r.o["Head"])
    W_ = 2*PI; LEG = ("FR","FL","HR","HL")
    two = lambda n, x, y, z: {n+"R": {"rot": (x,-y,-z)}, n+"L": {"rot": (x,y,z)}}          # y lifts both wings, z sweeps them back... (as in units2.wyvern)
    TUCK = {"ThighFR": (62,0,0), "ShinFR": (-96,0,0), "FootFR": (54,0,0), "ThighHR": (74,0,0), "ShinHR": (30,0,0), "FootHR": (46,0,0)}
    def tuck(k=1.0, d=0.0): o = {}; [o.update({n: {"rot": (a*k*(-1 if n[-2] == "F" and "Thigh" in n else -1 if "Thigh" in n else 1)+d, 0, 0)}, n[:-1]+"L": {"rot": (a*k*(-1 if "Thigh" in n else 1)+d, 0, 0)}}) for n, (a, _, _) in TUCK.items()]; return o
    # ---- in the air: slow strokes, the whole body answers
    Tf = 1.8
    def fly(t, k=1.0, base=4):
        p = t/Tf; c = lambda d: math.cos(W_*(p-d)); a, b = base+30*k*c(0), 2+26*k*c(.16)
        return {"Body": {"loc": (0,0,.16*c(.52)), "rot": (-3+3.5*c(.72), 0, 0)}, "Neck": {"rot": (-38-3*c(.60), 0, 0)}, "Neck2": {"rot": (-24-3*c(.64), 0, 0)}, "Head": {"rot": (46+5*c(.68), 0, 5*c(.3))}, "Jaw": {"rot": (4+4*c(.2), 0, 0)}, "Tail": {"rot": (8+6*c(.80), 0, 4*c(.1))}, "Tail2": {"rot": (4+8*c(.92), 0, 6*c(.24))}, "Tail3": {"rot": (-2+11*c(1.04), 0, 8*c(.36))}, **two("Wing", 5*c(.27), a, 4*c(.25)), **two("Hand", 0, b, 0), **tuck(.55, 3*c(.66))}
    r.bake("walk", Tf, fly)
    # ---- on the ground: wings half shut over his back, head low before him
    FW, FH = 50, -128          # the wing goes up, the hand folds down along it
    REST = {"FR": (0,.10,0,0), "FL": (0,-.10,0,0), "HR": (0,-.10,0,0), "HL": (0,.08,0,0)}
    def ground(t, c=lambda d: 0.0, **o):
        q = {"bl": (0,0,-.06), "br": (0,0,0), "n1": (2,0,0), "n2": (4,0,0), "he": (-16,0,0), "ja": (6,0,0), "wx": 0, "wy": FW, "wz": 22, "hy": FH, "t1": (-6,0,0), "t2": (-5,0,0), "t3": (6,0,0), "feet": REST}; q.update(o)
        return {"Body": {"loc": q["bl"], "rot": q["br"]}, "Neck": {"rot": q["n1"]}, "Neck2": {"rot": q["n2"]}, "Head": {"rot": q["he"]}, "Jaw": {"rot": q["ja"]}, "Tail": {"rot": q["t1"]}, "Tail2": {"rot": q["t2"]}, "Tail3": {"rot": q["t3"]}, **two("Wing", q["wx"], q["wy"], q["wz"]), **two("Hand", 0, q["hy"], 0), "feet": dict(q["feet"])}
    Tc, Dd, s = 2.0, .95, .66; ph = {"HR": .0, "FR": .22, "HL": .5, "FL": .72}
    def crawl(t):
        p = (t/Tc) % 1; c = lambda d, k=1: math.cos(k*W_*(p-d))
        return ground(t, bl=(.05*c(.25),0,-.10+.03*c(.05,2)), br=(1.2*c(.1,2), 3.0*c(.25), 4*c(.0)), n1=(-8+3*c(.2,2),0,-7*c(.05)), n2=(0+3*c(.26,2),0,-8*c(.10)), he=(0-4*c(.32,2),0,9*c(.02)), ja=(4+3*c(.3),0,0), wy=FW+3*c(.12,2), hy=FH-3*c(.2,2), t1=(-7,0,9*c(.10)), t2=(-6,0,11*c(.22)), t3=(6,0,14*c(.34)), feet={k: step(p+1-v, s, Dd, .20 if k[0] == "F" else .16, 10, -24, 0) for k, v in ph.items()})
    r.bake("crawl", Tc, crawl); print("NOTE ash_wyrm crawl speed %.2f" % (Dd/Tc))
    Ti = 3.2
    r.bake("idle", Ti, lambda t: (lambda c: ground(t, bl=(0,0,-.06+.02*c(0)), n1=(2+2.5*c(.1),0,3*c(.3)), n2=(4+2.5*c(.16),0,4*c(.34)), he=(-16-3*c(.2),0,6*c(.4)), wy=FW+3*c(.1), t1=(-6,0,5*c(.2)), t2=(-5,0,7*c(.3)), t3=(6,0,9*c(.4))))(lambda d: math.cos(W_*(t/Ti-d))))
    kk = lambda t, end: (lambda b, *ks: K(t, (0,b), *ks, (end,b)))
    def atk(t):          # rears, and the jaws come down on it
        k = kk(t, .9)
        return ground(t, bl=k((0,0,-.06),(.26,(0,-.24,.10)),(.4,(0,.34,-.16),"i"),(.58,(0,.34,-.14))), br=k((0,0,0),(.26,(17,0,0)),(.4,(-9,0,0),"i"),(.58,(-8,0,0))), n1=k((2,0,0),(.26,(24,0,0)),(.4,(-62,0,0),"i"),(.58,(-60,0,0))), n2=k((4,0,0),(.26,(20,0,0)),(.4,(-26,0,0),"i"),(.58,(-24,0,0))), he=k((-16,0,0),(.26,(-34,0,0)),(.4,(44,0,0),"i"),(.58,(42,0,0))), ja=k((6,0,0),(.24,(-14,0,0)),(.34,(-34,0,0)),(.4,(6,0,0),"i"),(.58,(6,0,0))),
            wy=k(FW,(.26,FW+16),(.42,14,"i"),(.62,24)), hy=k(FH,(.26,-70),(.42,-30,"i"),(.62,-60)), t1=k((-6,0,0),(.26,(-14,0,0)),(.44,(16,0,0),"o")), t2=k((-5,0,0),(.28,(-10,0,0)),(.48,(16,0,0),"o")), t3=k((6,0,0),(.30,(-8,0,0)),(.52,(22,0,0),"o")), feet={"FR": k(REST["FR"],(.24,(0,.10,.46,-20)),(.4,(0,.46,0,0),"i"),(.62,(0,.46,0,0))), "FL": k(REST["FL"],(.26,(0,.06,.34,-20)),(.4,(0,.34,0,0),"i"),(.62,(0,.34,0,0))), "HR": REST["HR"], "HL": REST["HL"]})
    r.bake("attack", .9, atk)
    def shk(t):          # wounded: his head goes down, then up with all wings spread, and he roars fire at the sky
        k = kk(t, 1.8)
        return ground(t, bl=k((0,0,-.06),(.16,(0,-.10,.02),"o"),(.44,(0,.02,-.34),"i"),(.72,(0,.02,-.32)),(1.0,(0,-.16,.10),"o"),(1.5,(0,-.16,.08))), br=k((0,0,0),(.44,(-6,4,0),"i"),(.72,(-6,-3,0)),(1.0,(14,0,0),"o"),(1.5,(13,0,0))), n1=k((2,0,0),(.16,(16,0,-10),"o"),(.44,(-56,0,14),"i"),(.72,(-52,0,-12)),(1.0,(26,0,0),"o"),(1.5,(24,0,0))), n2=k((4,0,0),(.16,(10,0,-14),"o"),(.44,(-30,0,18),"i"),(.72,(-28,0,-16)),(1.0,(16,0,0),"o"),(1.5,(15,0,0))), he=k((-16,0,0),(.44,(24,0,20),"i"),(.72,(24,0,-22)),(1.0,(6,0,0),"o"),(1.5,(8,0,0))),
            ja=k((6,0,0),(.44,(2,0,0)),(.80,(-8,0,0)),(1.0,(-40,0,0),"o"),(1.5,(-38,0,0))), wy=k(FW,(.44,16,"i"),(.72,22),(1.02,34,"o"),(1.5,30)), wz=k(22,(.44,30),(1.02,0,"o"),(1.5,2)), hy=k(FH,(.44,-96),(.72,-110),(1.04,-6,"o"),(1.5,-12)), t1=k((-6,0,0),(.44,(4,0,-14)),(.72,(4,0,16)),(1.04,(-12,0,0),"o"),(1.5,(-10,0,0))), t2=k((-5,0,0),(.48,(4,0,-18)),(.76,(4,0,20)),(1.08,(-14,0,0),"o")), t3=k((6,0,0),(.52,(4,0,-24)),(.80,(4,0,26)),(1.12,(-20,0,0),"o")))
    r.bake("shake", 1.8, shk)
    def spew(t):          # draws breath, neck back, then the long stream
        k = kk(t, 2.0); sw = 8*math.sin((t-.7)*5.2) if .7 < t < 1.6 else 0
        return ground(t, bl=k((0,0,-.06),(.55,(0,-.16,.04)),(.72,(0,.12,-.10),"i"),(1.6,(0,.12,-.10))), n1=k((2,0,0),(.55,(14,0,0)),(.72,(-36,0,0),"i"),(1.6,(-36,0,0))), n2=k((4,0,0),(.55,(18,0,0)),(.72,(-22,0,0),"i"),(1.6,(-22,0,0))), he=tuple(a+b for a, b in zip(k((-16,0,0),(.55,(-22,0,0)),(.72,(34,0,0),"i"),(1.6,(34,0,0))),(0,0,sw))), ja=k((6,0,0),(.55,(4,0,0)),(.72,(-36,0,0),"i"),(1.6,(-36,0,0))), wy=k(FW,(.55,FW+12),(.76,36),(1.6,38)), hy=k(FH,(.55,-100),(.76,-70,"o"),(1.6,-76)))
    r.bake("spew", 2.0, spew)
    def breathe(t):          # the same from the air, down between his claws; he beats on
        P = fly(t*Tf/2.0*1.0, .8); k = kk(t, 2.0)
        for n, b, a in (("Neck",(16,0,0),(-10,0,0)),("Neck2",(18,0,0),(-28,0,0)),("Head",(-20,0,0),(-26,0,0)),("Jaw",(0,0,0),(-38,0,0))): o = P[n]["rot"]; d = K(t,(0,(0,0,0)),(.55,b),(.72,a,"i"),(1.6,a),(2.0,(0,0,0))); P[n]["rot"] = tuple(x+y for x, y in zip(o, d))
        return P
    r.bake("breathe", 2.0, breathe)
    def blend(A, B, u):
        """from one pose into another, both without footholds"""
        o = {}
        for n in r.o: a, b = A.get(n, {}), B.get(n, {}); o[n] = {q: tuple(x+(y-x)*u for x, y in zip(a.get(q, (0,0,0)), b.get(q, (0,0,0)))) for q in ("loc","rot")}
        return o
    def solid(P):
        """a pose whose feet are already placed"""
        P = {n: dict(q) if isinstance(q, dict) else q for n, q in P.items()}
        for q, f in P.pop("feet", {}).items(): r.leg(P, q, *f)
        return P
    def land(t):          # wings wide against the air, hind claws first, then his whole weight
        A = fly(0); G = solid(ground(0)); u = sm(t/.62); P = blend(A, G, u if t < .62 else 1); lift = K(t,(0,0),(.30,.30,"o"),(.62,0,"i"),(.74,-.22,"o"),(1.1,0))
        b = P["Body"]; b["loc"] = (b["loc"][0], b["loc"][1], b["loc"][2]+lift*.6); b["rot"] = (b["rot"][0]+K(t,(0,0),(.30,24,"o"),(.62,0,"i"),(.76,-4),(1.1,0)), 0, 0)
        w = K(t,(0,34),(.16,48),(.34,-4,"i"),(.62,30),(.86,12,"o"),(1.1,FW)); h = K(t,(0,28),(.34,6),(.62,-10),(.80,-20),(1.1,FH)); P.update(two("Wing", 0, w, K(t,(0,0),(.7,0),(1.1,22)))); P.update(two("Hand", 0, h, 0)); return P
    r.bake("land", 1.1, land)
    def rise(t):          # crouches, throws himself up on one great stroke
        G = solid(ground(0)); A = fly(0); u = sm((t-.42)/.62); P = blend(G, A, u); b = P["Body"]; b["loc"] = (0, b["loc"][1], b["loc"][2]+K(t,(0,0),(.36,-.26),(.56,.20,"o"),(1.1,0))); b["rot"] = (b["rot"][0]+K(t,(0,0),(.36,-6),(.60,22,"o"),(1.1,0)), 0, 0)
        P.update(two("Wing", 0, K(t,(0,FW),(.36,66),(.58,-20,"i"),(.82,30),(1.1,34)), K(t,(0,22),(.36,0)))); P.update(two("Hand", 0, K(t,(0,FH),(.36,10),(.60,-26),(.84,20),(1.1,28)), 0)); return P
    r.bake("rise", 1.1, rise)
    r.bake("enter", 2.6, lambda t: (lambda P, d: [P[n].__setitem__("rot", tuple(x+y for x, y in zip(P[n]["rot"], [q*d for q in a]))) for n, a in (("Neck",(44,0,0)),("Neck2",(30,0,0)),("Head",(-30,0,0)),("Jaw",(-42,0,0)),("Body",(16,0,0)))] and P)(fly(t*Tf*2/2.6, 1.1, 14), sm(t/.6)*sm((2.6-t)/.5)))
    def dth(t):          # he fights for his feet, burns out from within, and lies down for good: neck, then wings, then the tail
        c = lambda *ks: K(t, *ks)
        P = ground(t, bl=c((0,(0,0,-.06)),(.24,(0,-.20,.12),"o"),(.62,(0,.02,-.44),"i"),(1.1,(0,.0,-.18)),(1.7,(.02,.06,-.86),"i"),(1.86,(.02,.06,-.80),"o"),(2.05,(.02,.06,-.88),"i"),(3.4,(.02,.06,-.90))), br=c((0,(0,0,0)),(.24,(16,0,0),"o"),(.62,(-8,6,0),"i"),(1.1,(6,-5,0)),(1.7,(-2,9,4),"i"),(3.4,(-2,10,4))),
            n1=c((0,(2,0,0)),(.24,(30,0,0),"o"),(.62,(-40,0,16)),(1.1,(30,0,-6),"o"),(1.5,(26,0,0)),(2.2,(-80,0,14),"i"),(2.34,(-74,0,14),"o"),(2.5,(-80,0,14),"i"),(3.4,(-80,0,14))), n2=c((0,(4,0,0)),(.24,(18,0,0),"o"),(.62,(-20,0,14)),(1.1,(22,0,0),"o"),(1.5,(20,0,0)),(2.26,(0,0,20),"i"),(3.4,(0,0,20))), he=c((0,(-16,0,0)),(.24,(-10,0,0),"o"),(.62,(20,0,16)),(1.1,(4,0,0),"o"),(1.5,(2,0,0)),(2.26,(74,0,14),"i"),(3.4,(80,0,14))), ja=c((0,(6,0,0)),(.24,(-36,0,0),"o"),(.62,(-6,0,0)),(1.0,(-40,0,0),"o"),(1.5,(-38,0,0)),(2.3,(-6,0,0)),(3.4,(-10,0,0))),
            wy=c((0,FW),(.24,30,"o"),(.62,18,"i"),(1.1,60,"o"),(1.5,54),(2.1,-4,"i"),(3.4,-8)), wz=c((0,22),(.24,4),(1.1,0),(2.1,16),(3.4,18)), hy=c((0,FH),(.24,-20,"o"),(.62,-70),(1.1,-8,"o"),(1.6,-20),(2.2,-6,"i"),(3.4,-4)), t1=c((0,(-6,0,0)),(.62,(10,0,-10)),(1.1,(-10,0,8)),(1.9,(10,0,14)),(3.4,(10,0,16))), t2=c((0,(-5,0,0)),(.66,(8,0,-14)),(1.14,(-14,0,10)),(2.1,(10,0,18)),(3.4,(10,0,20))), t3=c((0,(6,0,0)),(.70,(8,0,-20)),(1.18,(-24,0,14)),(2.3,(8,0,24)),(3.4,(8,0,26))),
            feet={"FR": c((0,REST["FR"]),(.6,(.10,.18,0,0)),(1.2,(.10,.18,0,0)),(1.8,(.22,.56,0,0))), "FL": c((0,REST["FL"]),(.7,(-.10,.10,0,0)),(1.2,(-.10,.10,0,0)),(1.8,(-.24,.44,0,0))), "HR": c((0,REST["HR"]),(1.2,REST["HR"]),(1.8,(.26,-.10,0,0))), "HL": c((0,REST["HL"]),(1.2,REST["HL"]),(1.8,(-.26,.06,0,0)))})
        P = solid(P)
        if t > 1.4:
            for n, st_ in (("Neck",1.0),("Tail",-1.5),("Tail2",-1.5),("Tail3",-1.5)):
                for _ in range(70):
                    if r.low(P, ["Neck","Neck2","Head","Jaw"] if n == "Neck" else [n]) > -.05: break
                    a = P[n]["rot"]; P[n]["rot"] = (a[0]+st_,a[1],a[2])
            for n, sg in (("WingR",-1),("HandR",-1),("WingL",1),("HandL",1)):
                for _ in range(60):
                    if r.low(P, [n]) > -.03: break
                    a = P[n]["rot"]; P[n]["rot"] = (a[0],a[1]+sg*2,a[2])
        return P
    r.bake("death", 3.4, dth)
    done("ash_wyrm", 5.0, [("walk",Tf),("crawl",Tc),("idle",Ti),("attack",.9),("shake",1.8),("spew",2.0),("breathe",2.0),("land",1.1),("rise",1.1),("enter",2.6),("death",3.4)], 9.0, look=[("walk",0,205,20,1),("walk",.9,215,52,1),("crawl",.3,205,14,1),("crawl",0,90,6,1),("crawl",0,215,52,1),("crawl",.6,330,52,1)])
wyrm()
