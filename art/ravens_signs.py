"""The Toll Keeper's three branch signs (branch_silver, branch_debts, branch_feathers) and the emblems of her twelve skills (skill_<name>), 160 x 160, cut out, in game/assets/ui.
   python art/build.py ravens_signs.py [--only=coin,book,silver]
One plain object each, big, its outline to be read at 40 dots: silver for what she takes, violet for what she writes down, dark feathers and cold light for what flies."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import *
from craft import MB
from angel import feather
SI, SL, SD = "aeb6c6", "eef1f7", "747c90"; VI, VL, VD = "6a3fa8", "a47be0", "43286e"; DK, DM, DL = "2f2d3c", "4a4860", "77789a"; WO, WL, WD = "8a5a34", "b07c4a", "5b3a22"; PA, PD = "f1e6ca", "cdbb95"; WX, WH_ = "b0263a", "dc4658"
def disc(at, r, rot=(0,0,0), c=SI, th=.09, sign=None):
    """a thick coin that lies flat before it is turned: rim, sunk field, and on the field a raven's claw mark or nothing"""
    o = [lathe([(r*.92,0),(r,th*.22),(r,th*.78),(r*.92,th),(r*.80,th),(r*.76,th*.80)], (0,0,0), lambda p, n: col(SL if p.xy.length > r*.77 and n.z > -.2 else c), 28, bevel=0, kind="metal")]
    if sign:
        for a in (90,40,140,270): x, y = math.cos(R_(a)), math.sin(R_(a)); L = r*(.60 if a != 270 else .42); o.append(tube([(0,-r*.10,th*.86),(x*L*.6,-r*.10+y*L*.6,th*.95),(x*L,-r*.10+y*L,th*.82)], [r*.085,r*.085,0], SD, 6))
    return grp(o, at, rot)
def coin(): disc((0,-.06,0), .56, (90,0,0), SI, .16, True) and None; grp([o for o in bpy.context.scene.objects], rot=(0,0,180))
def turned(f, at, rot=(0,0,0), k=1.0):
    """a sign within a sign: smaller, turned, set aside"""
    was = set(bpy.context.scene.objects); f(); return grp([o for o in bpy.context.scene.objects if o not in was], at, rot, k)
def purse():
    loft([(-.52,.20,.17),(-.46,.34,.28),(-.28,.45,.36),(-.06,.40,.32),(.12,.24,.20),(.20,.15,.13),(.27,.17,.15),(.38,.27,.23),(.41,.24,.20)], lambda c, n: col(VL if int((math.degrees(math.atan2(c.y,c.x))+360)//20) % 2 and c.z > .1 else VI), 18, sq=2.1); loft([(.155,.175,.155),(.175,.200,.180),(.225,.200,.180),(.245,.175,.155)], SI, 18, "metal")
    for s in (1,-1): tube([(s*.05,.17,.20),(s*.13,.25,.08),(s*.10,.31,-.06)], [.020,.020,.020], SL, 7); ball(.042, (s*.10,.31,-.08), SI, detail=2, kind="metal")
    disc((-.20,.34,-.44), .17, (-72,0,-10), SI, .06); disc((.24,.36,-.46), .16, (-66,0,14), SI, .06)
def scale():
    lathe([(.26,0),(.27,.04),(.17,.09),(.07,.13)], (0,0,-.56), SD, 18, bevel=0, kind="metal"); tube([(0,0,-.48),(0,0,.44)], [.064,.052], SI, 10, "metal"); ball(.095, (0,0,.49), VL, detail=2); T_ = 9
    beam = [tube([(-.50,0,.0),(-.25,0,.035),(0,0,.04),(.25,0,.035),(.50,0,.0)], [.036,.048,.060,.048,.036], SI, 8, "metal")]; grp(beam, (0,0,.33), (0,T_,0))
    for s in (1,-1):
        x = s*.50*math.cos(R_(T_)); z = .33-s*.50*math.sin(R_(T_))
        for a in (30,150,270): tube([(x,0,z),(x+.19*math.cos(R_(a)),.19*math.sin(R_(a)),z-.42)], [.017,.017], SL, 5)
        lathe([(.02,-.13),(.15,-.10),(.25,.0),(.27,.0),(.27,.024),(.24,.024)], (x,0,z-.43), SI, 18, bevel=0, kind="metal")
        if s > 0:
            for i in range(3): disc((x+.01*(i-1),.0,z-.45+.055*i), .155, (0,0,0), SL if i == 2 else SI, .055)
        else: feather_ = MB(); feather(feather_, (x-.10,.05,z-.38), (.75,.1,.42), (0,1,.2), .42, .15, DK, VL, .02); feather_.obj()
def chest():
    w, d = .46, .30
    bx((2*w,2*d,.36), (0,0,-.50), WO, bevel=.02); B = bx
    TH = 58; at = (0, -d+d*math.cos(R_(TH)), -.32+d*math.sin(R_(TH))); lid = lambda x0, x1, k, c, kind="vc": loft([(x0,d*k,(.27*k,.02)),(x1,d*k,(.27*k,.02))], c, 16, kind, "x", loc=at, rot=(TH,0,0))          # the lid stands open on its hinge
    lid(-w, w, 1.0, lambda c, n: col(WD if n.y > .5 and n.z < .3 and c.z < 9 and n.z > -.95 and c.length < 9 and n.y*math.sin(R_(TH))-n.z*math.cos(R_(TH)) > .6 else WL))
    for x in (-w+.05,0,w-.05): B((.075,2*d+.03,.38), (x,0,-.51), DM, bevel=.008, kind="metal")
    for x in (-w+.05,0,w-.05): lid(x-.04, x+.04, 1.05, DM, "metal")
    R = random.Random(2)
    for i in range(26): disc((R.uniform(-.34,.34),R.uniform(-.14,.13),-.31+R.uniform(0,.11)), .125, (R.uniform(-26,26),R.uniform(-26,26),0), (SI,SL)[i % 2], .035)
    disc((.17,.10,-.10), .17, (-66,0,12), SI, .05); disc((-.20,.12,-.13), .15, (-56,0,-16), SI, .05); B((.17,.05,.19), (0,d+.01,-.37), SI, bevel=.012, kind="metal"); B((.035,.02,.075), (0,d+.045,-.32), DK, bevel=0)
def book():
    b = [bx((.66,.13,.84), (.0,0,-.42), VI, bevel=.02), bx((.60,.105,.78), (.045,0,-.39), PA, bevel=.004), bx((.09,.150,.84), (-.30,0,-.42), VD, bevel=.03)]
    for x, z in ((.27,.36),(.27,-.36)): b.append(stack([(-.09,.0),(.075,0),(.075,.0)], [(1,0),(1,.01)], [SI], "metal") if 0 else bx((.13,.150,.13), (x,0,z-.065), SI, bevel=.02, kind="metal"))
    b += [bx((.05,.155,.84), (-.23,0,-.42), VD, bevel=.012), *[bx((.12,.160,.045), (-.29,0,z), SI, bevel=.010, kind="metal") for z in (.22,-.26)], bx((.14,.155,.10), (.29,0,-.05), SI, bevel=.02, kind="metal")]
    star = [(-.0,.20),(.055,.02),(.13,-.02),(.045,-.06),(.0,-.17),(-.045,-.06),(-.13,-.02),(-.055,.02)]; b.append(stack(star, [(1,.06),(1,.085),(.5,.10)], [SL,SL,SI,SL], "metal", (.04,0,.0), scale=1.15)); grp(b, (0,0,0), (8,-10,-14))
def seal():
    p = [sheet(lambda u, v: ((u-.5)*.86, .06*math.sin(v*4.2)+.02*math.cos(u*3), .56-1.0*v), 6, 10, .022, lambda u, v: PA if .04 < v < .95 else PD, lambda u, v: PA)]
    for k, wd in enumerate((.56,.62,.48,.60,.36)): z = .40-.115*k; v = (.56-z)/1.0; p.append(bx((wd,.012,.030), (-.31+wd/2 if 1 else 0,.06*math.sin(v*4.2)+.028,z), "7b6a86", bevel=0))
    for z, y in ((.57,.0),(-.45,-.045)): p.append(loft([(-.46,.045,.045),(-.44,.060,.060),(.44,.060,.060),(.46,.045,.045)], PD, 12, axis="x", loc=(0,y,z)))
    for s in (1,-1): p.append(stack([(-.05,0),(.05,0),(.055,-.30),(0,-.25),(-.055,-.30)], [(1,0),(1,.015)], [VI], loc=(.20+s*.05,.05,-.30), rot=(0,-s*14,0)))
    w = [(1+.09*math.sin(5*a+1)+.05*math.sin(9*a), a) for a in (2*math.pi*i/30 for i in range(30))]; p.append(stack([(.205*r*math.cos(a), .205*r*math.sin(a)) for r, a in w], [(1,0),(1.02,.03),(.90,.06),(.66,.06),(.62,.04)], [WX,WX,WH_,WH_,WX,WX], loc=(.20,.06,-.24)))
    for a in (90,38,142,270): x, z = math.cos(R_(a)), math.sin(R_(a)); p.append(tube([(.20,.115,-.26),(.20+x*.10,.118,-.26+z*.10)], [.020,.010], "f08a90", 6))
    grp(p, rot=(0,6,0))
def link(at, rot, c=SI, r=.062, a=.20, b=.13):
    n = 22; pts = [(a*math.copysign(abs(math.cos(t))**.75, math.cos(t)), 0, b*math.copysign(abs(math.sin(t))**.75, math.sin(t))) for t in (2*math.pi*i/n for i in range(n+1))]; return place(tube(pts, [r]*(n+1), c, 10, "metal"), at, rot)
def chain():
    D = Vector((.60,0,.80)).normalized(); an = -math.degrees(math.atan2(D.z, D.x))
    for i, t in enumerate((-.52,-.26,0,.26,.52)): link(tuple(D*t), (0,an,0) if i % 2 == 0 else (90,0,-0) if 0 else (0,an,0), SI if i % 2 == 0 else SL) if i % 2 == 0 else grp([link((0,0,0), (90,0,0), SL)], tuple(D*t), (0,an,0))
    b = [bx((.38,.17,.32), (0,0,-.16), VI, bevel=.04), bx((.40,.18,.05), (0,0,.09), SI, bevel=.012, kind="metal"), bx((.40,.18,.05), (0,0,-.14), SI, bevel=.012, kind="metal"), tube([(-.12,0,.12),(-.125,0,.26),(-.07,0,.35),(0,0,.38),(.07,0,.35),(.125,0,.26),(.12,0,.12)], [.036]*7, SL, 9, "metal"), ball(.042, (0,.085,.02), DK, (1,.4,1), 2), bx((.030,.03,.09), (0,.090,-.08), DK, bevel=0)]; grp(b, (.10,.20,-.14), (0,8,0), 1.15)
def hourglass():
    for z in (-.56,.46): lathe([(.31,0),(.35,.02),(.35,.07),(.31,.10)], (0,0,z), VI if 0 else SI, 20, bevel=0, kind="metal"); lathe([(.27,-.01),(.27,.112)], (0,0,z), VI, 20, bevel=0)
    glass = [(-.46,.24),(-.36,.265),(-.22,.22),(-.08,.09),(0,.040),(.08,.09),(.22,.22),(.36,.265),(.46,.24)]; loft([(z,r,r) for z, r in glass], lambda c, n: mix("9fc3e6","dff0ff",.5+.5*max(0,n.y)*max(0,-n.x)), 20)
    # the sand lies on the front of the glass, so that one sees it: silver dust
    loft([(-.455,.250,.250),(-.36,.275,.275),(-.24,.236,.236),(-.20,.12,.12),(-.17,.01,.01)], SL, 20); loft([(.02,.052,.052),(.08,.098,.098),(.20,.215,.215),(.225,.22,.22)], SL, 20); tube([(0,.0,.02),(0,.0,-.18)], [.052,.052], SL, 8)
    for a in (35,145,215,325): x, y = .285*math.cos(R_(a)), .285*math.sin(R_(a)); tube([(x,y,-.47),(x*1.06,y*1.06,-.24),(x*1.06,y*1.06,.24),(x,y,.47)], [.030,.036,.036,.030], SI, 8, "metal"); ball(.052, (x*1.06,y*1.06,0), VL, detail=2)
def feather_():
    """one great flight feather, dark, with a violet edge and the green sheen; a silver nib: one can write with it"""
    n = 13; P = lambda t: Vector((-.34+.78*t-.10*math.sin(math.pi*t), 0, -.40+.98*t+.10*math.sin(math.pi*t)))
    def f(side):
        def g(u, v):
            t = .14+.86*v; w = (.235*math.sin(math.pi*min(1,.12+.80*v))**.7)*(1-.96*max(0,(v-.82)/.18)**2); d = (P(min(1,t+.02))-P(t-.02)).normalized(); s = Vector((d.z,0,-d.x))*side; j = .030*((v*9) % 1)*u; return P(t)+s*(w*u*(.78 if side < 0 else 1))-d*(j+.10*u*u)+Vector((0,.05*math.sin(math.pi*u)*1.0,0))
        return sheet(g, 4, 27, .020, lambda u, v: mix(mix(DK, VI, min(1,u*1.3)), "3c9a86", .75*math.exp(-((v-.55+.25*u)/.10)**2)) if u < .74 else VL)
    f(1); f(-1); tube([tuple(P(i/n)+Vector((0,.035,0))) for i in range(n+1)], [.030-.024*i/n for i in range(n+1)], SL, 8); q = P(0); d = (P(.05)-q).normalized(); tube([tuple(q+d*.02),tuple(q-d*.10),tuple(q-d*.24)], [.034,.044,0], SI, 8, "metal")
def raven():
    """he sits on a silver rail and keeps a coin in his beak"""
    F0, F1, F2 = "403e54", "6d6b8c", "8f8db4"; rk = lambda c, n: mix(F0, F1, max(0,n.z)*.8+max(0,n.y)*.2)
    b = [tube([(-.34,0,-.20),(-.20,0,-.10),(-.02,0,.03),(.12,0,.16),(.20,0,.30)], [.10,.20,.245,.215,.14], rk, 14), ball(.165, (.24,0,.38), rk, (1.08,.92,1), 3), *[spike((.22+.03*i,.10,.24-.05*i),(.27+.03*i,.12,.08-.05*i),.055,F1,5) for i in range(3)],
        loft([(.34,.070,(.062,.055),0,.375),(.46,.056,(.058,.030),0,.370),(.56,.036,(.044,.020),0,.350),(.64,.010,(.016,.012),0,.310)], "a9b0c4", 10, "metal", "x"), ball(.040, (.29,.135,.415), SL, detail=2), ball(.021, (.297,.170,.418), "0c0c12", detail=1), tube([(.20,.130,.48),(.29,.150,.475),(.37,.110,.445)], [.018,.024,0], F0, 6)]
    mb = MB()
    for i in range(4): feather(mb, (-.30,-.03+.03*i,-.18), (-.80+.05*i,0,-.52-.09*i), (0,1,.2), .40, .13, F0, VI, .02)
    for k, (n, L, w, c, t) in enumerate(((6,.52,.135,F0,VI),(6,.36,.125,F1,VL),(5,.23,.115,F1,"4fb09c"))):
        for i in range(n): u = i/(n-1); feather(mb, (.13-.10*u-.03*k*0,.215+.022*k,.20-.24*u), (-.86,-.05,-.50+.10*u), (0,1,0), L*(1-.10*u), w, c, t, .02)
    b.append(mb.obj()); b += [tube([(x,.05,-.18),(x+.02,.06,-.40)], [.030,.024], SD, 6) for x in (-.06,.08)]+[tube([(x+.02+d,.11,-.36),(x+.02+d*1.2,.14,-.44)], [.024,.016], SD, 5) for x in (-.06,.08) for d in (-.05,0,.05)]
    b += [tube([(-.50,.04,-.46),(.50,.04,-.46)], [.055,.055], SI, 12, "metal"), *[ball(.085, (s*.52,.04,-.46), VL, detail=2) for s in (1,-1)]]; b += grp(disc((0,0,0), .15, (-90,0,0), SI, .05), (.62,.03,.20), (0,0,0)); grp(b, (-.06,0,.0))
def lantern_():
    fr, fl = "5d5b78", "8482a4"; r0, r1 = .25, .33; z0, z1 = -.36, .16
    loop((0,0,.52), .10, .11, .028, SI, 16, 8, kind="metal"); loft([(z1-.01,.46,.46),(z1+.04,.48,.48),(z1+.20,.25,.25),(z1+.23,.17,.17),(z1+.28,.16,.16),(z1+.30,.05,.05)], None, 4, "metal", pal=[fr,fl,fl,fr,SI]); loft([(z0-.20,.02,.02),(z0-.14,.07,.07),(z0-.10,.18,.18),(z0-.05,.37,.37),(z0,.37,.37)], None, 4, "metal", pal=[SI,fr,fl,fr])
    loft([(z0,r0*1.28,r0*1.28),(z1,r1*1.28,r1*1.28)], lambda c, n: "bfe9ff" if 0 else mix("5fb4e8","c8efff",.5), 4)
    for x, y in ((1,1),(-1,1),(1,-1),(-1,-1)): tube([(x*r0*.93,y*r0*.93,z0),(x*r1*.93,y*r1*.93,z1)], [.036,.036], fr, 6, "metal")
    fl_ = [(0,-.20),(.09,-.17),(.13,-.07),(.09,.05),(.04,.12),(0,.25),(-.05,.10),(-.10,.04),(-.13,-.07),(-.09,-.17)]
    for a in (0,90,180,270): place(stack(fl_, [(1,.0),(1,.02)], ["ffffff"]*3, "glow_white", (0,.262,-.12), (-8,0,0), scale=.86), rot=(0,0,a))
    grp([o for o in bpy.context.scene.objects], rot=(0,0,24))
def gargoyle():
    """his face: horns, ears, a fang, eyes of cold light"""
    G1, G2, G3 = "777a8e", "a3a7ba", "4c4e62"; rk = lambda c, n: mix(G1, G2, max(0,n.z)) if n.z > 0 else mix(G1, G3, -n.z)
    loft([(-.40,.16,(.22,.1),0,.06),(-.30,.27,(.31,.2),0,.03),(-.10,.33,(.32,.27)),(.10,.35,(.27,.33)),(.28,.30,(.22,.31)),(.40,.18,(.13,.20)),(.44,.04,.04)], rk, 14, sq=2.2); bx((.40,.16,.13), (0,.28,-.40), rk, (-6,0,0), .04, (.9,.85)); bx((.34,.05,.030), (0,.355,-.255), "24232f", bevel=0); bx((.17,.17,.14), (0,.33,-.18), G2, (-14,0,0), .035, (.55,.7))
    both(ball(.034, (.055,.42,-.16), "24232f", detail=1), bx((.31,.13,.10), (.16,.25,.02), G2, (12,-16,-16), .035, (.9,.7)), stack([(-.10,-.012),(-.03,-.05),(.08,-.035),(.10,.022),(.015,.038)], [(1,-.03),(1,.012),(.5,.024)], ["ffffff"]*3, "glow_frost", (.155,.315,-.045), (0,-14,-18)), spike((.13,.35,-.28),(.145,.37,-.12),.040,"f2efe4",6), tube([(.17,.08,.32),(.26,.07,.47),(.25,.12,.62)], [.085,.062,0], G2, 8),
        stack([(0,-.13),(.20,-.07),(.38,.12),(.50,.34),(.32,.25),(.14,.17),(0,.13)], [(1,-.03),(1,.02),(.66,.0,(.06,.015))], [G1,G2,G1,"5b4a78"], loc=(.28,-.02,.02), rot=(0,-8,-20)))
    tube([(-.08,.235,.30),(-.02,.225,.36),(-.09,.16,.41),(-.03,.10,.44)], [.014]*4, "2b2a38", 5)
def silver(): turned(lambda: [disc((x,y,-.52+.075*i), .20, (0,0,0), SL if i % 2 else SI, .068) for x, y, n in ((-.30,-.04,4),(.30,-.06,6)) for i in range(n)] and None, (0,0,0)); turned(lambda: disc((0,0,0), .42, (90,0,180), SI, .13, True) and None, (0,.10,.08), (-6,8,0))
def debts(): turned(book, (-.06,-.05,.06), (0,-4,0), .92); turned(feather_, (.18,.20,.0), (0,16,0), .74)
def feathers():
    for a, k, y in ((-34,.80,-.06),(34,.80,-.03),(0,.98,.06)): turned(feather_, (.36*math.sin(R_(a)),y,.0-.04*abs(a)/34), (0,a-38,0), k)
    ball(.085, (0,.12,-.46), SI, detail=2, kind="metal")
SIGN = dict(coin=coin, purse=purse, scale=scale, chest=chest, book=book, seal=seal, chain=chain, hourglass=hourglass, feather=feather_, raven=raven, lantern=lantern_, gargoyle=gargoyle, silver=silver, debts=debts, feathers=feathers)
if __name__ == "__main__":
    for n in next((a[7:].split(",") for a in ARGS if a.startswith("--only=")), list(SIGN)):
        reset(); SIGN[n](); ps = [o.matrix_world @ v.co for o in bpy.context.scene.objects if o.type == "MESH" for v in o.data.vertices]; lo, hi = (Vector([f(p[i] for p in ps) for i in range(3)]) for f in (min, max)); s = max(hi.x-lo.x, hi.z-lo.z)
        shade_all(ao=.35, reach=.35, angle=40, ground=False)
        for m in bpy.data.materials:
            if m.name.startswith("glow_"): next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .8
        print("OK", shot(("branch_" if n in ("silver","debts","feathers") else "skill_")+n, tuple((lo+hi)/2), s*2.02+.28, 192, 12, (160,160), True, folder=os.path.join(ASSETS, "ui")))
