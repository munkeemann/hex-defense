"""The Green Druid's three branch signs (branch_roots, branch_claws, branch_growth) and the emblems of the twelve skills (skill_<id>), 160 x 160, cut out, in game/assets/ui.
   python art/build.py druid_signs.py [--only=ivy,owl,roots]
One plain object each, big, its outline to be read at 40 dots: leaf green for what holds, fur and amber for what hunts, wood and blossom for what grows."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import *
from craft import MB, torus
import druid as dr, castle_druid as cd
from castle_druid import V, mul
G, GL, GD = "6fae3c", "b9dd5e", "3b6d28"; W, WL, WD = "8a5a34", "c08f5a", "533621"; AM, AL = "f0a22a", "ffd874"; F, FL, FD = "9a6a42", "d0a070", "5c3d28"; CR = "f4e6c4"; PK, PL = "f59ab4", "ffe3ea"; ST, SL = "9da394", "d8dccb"
sh = lambda c1, c2: (lambda p, n: mix(c1, c2, max(0, min(1, .35+n.z*.6-n.x*.25))))
def flat(L, at=(0,0,0), rot=(0,0,0), k=1.0): return [place(o, at, rot, k) for o in cd.one(L)]
def leaf_(at, a, l, c=G, c2=GL, w=.42, y=.10, lobes=0):
    """a thick leaf in the plane of the picture, pointing along a (degrees, 90 = up), folded at its middle"""
    d = V((math.cos(math.radians(a)), 0, math.sin(math.radians(a)))); s = V((-d.z, 0, d.x)); at = V(at); mb = MB(); n = 14; f = lambda t: w*l*math.sin(math.pi*t**.80)*(1+(.30*math.cos(t*lobes*6.283) if lobes else 0))*(1 if t < .97 else .5)
    P = [at+d*l*i/n+V((0, y*math.sin(math.pi*i/n)*.4, 0)) for i in range(n+1)]
    for i in range(n):
        for k, c_ in ((1, c2), (-1, c)): e = lambda j: P[j]+s*k*f(j/n)+V((0, y*(.1 if 0 < j < n else 0), 0)); r = lambda j: P[j]+V((0, y, 0)); mb.face((r(i), e(i), e(i+1), r(i+1)), [mul(c_, .9), c_, c_, mul(c_, .9)], (0, 1, 0)); mb.face((P[i]-V((0, y*.4, 0)), e(i), e(i+1), P[i+1]-V((0, y*.4, 0))), mul(c, .5), (0, -1, 0))
    return [mb.obj(), tube([tuple(P[0]-d*l*.16), tuple(P[n//2]+V((0, y, 0))), tuple(P[n]+V((0, y*.3, 0)))], [.026*l+.012, .020*l+.008, .004], mix(c, "2f4a1c", .35), 6)]
def ivy():
    """ivy that has hold of a boot"""
    k = lambda c, n: mix("a5653a", "dda06a", max(0, n.z)*.7+max(0, n.y)*.35); a = [dr.loft([(-.46,.17,(.15,.15),0,0),(-.38,.20,(.17,.17)),(-.2,.17,.15),(.10,.165,.15),(.34,.20,.18),(.46,.21,.19)], k, 14), dr.loft([(.38,.23,.21),(.50,.24,.22),(.52,.19,.17)], WD, 14), dr.loft([(-.10,.17,(.14,.10),0,-.34),(.18,.18,(.15,.10),0,-.35),(.40,.17,(.12,.10),0,-.37),(.50,.08,.06,0,-.40)], k, 12, axis="y"), dr.loft([(-.18,.19,.035,0,-.475),(.20,.20,.035,0,-.475),(.44,.18,.035,0,-.475),(.53,.08,.03,0,-.475)], WD, 12, axis="y")]
    flat(a, (.06,-.05,.05), (0,0,-68)); P = [(.23*math.cos(t)*(1+.12*math.sin(t))+.04, .24*math.sin(t), -.44+.115*t) for t in [i*.35 for i in range(22)]]; tube(P, [.042]*18+[.038,.032,.024,.01], sh(GD, G), 8)
    for x, z, a, l in ((.24,-.02,15,.30),(-.18,.14,155,.30),(.22,.34,35,.28),(-.24,-.22,200,.26)): flat(leaf_((x,.26,z), a, l, w=.50, lobes=2))
def edge():
    """a watchtower at the edge of the wood"""
    loft([(-.52,.20,.20),(-.40,.17,.17),(.16,.15,.15),(.20,.21,.21),(.36,.21,.21)], sh(ST, SL), 8); cone = lambda x, y, z, r, h, c1, c2: lathe([(r,0),(r*.92,.03),(0,h)], (x,y,z), sh(c1, c2), 9, bevel=0); [stack([(-.05,-.05),(.05,-.05),(.05,.05),(-.05,.05)], [(1,0),(1,.08)], [SL], loc=(x,.17,.40)) for x in (-.13,.0,.13)]; lathe([(.24,0),(0,.32)], (0,0,.38), sh(GD, G), 9, bevel=0); stack([(-.045,-.10),(.045,-.10),(.045,.06),(0,.12),(-.045,.06)], [(1,0),(1,.02)], [AL], "glow_window", (0,.165,-.06))
    for x, y, h, s in ((.42,.10,.98,1),(-.42,-.02,.80,.85)): tube([(x,y,-.56),(x,y,-.30)], [.055*s,.05*s], WD, 7); [cone(x,y,-.40+h*.24*i,(.30-.06*i)*s,h*.42,"2f6a34","8cc850") for i in range(3)]
    lathe([(.78,-.60),(.74,-.55),(0,-.52)], (0,0,0), sh(GD, G), 16, bevel=0)
def overgrown():
    """the road, closed by thorns"""
    for i, (w, z) in enumerate(((.62,-.52),(.50,-.30),(.40,-.10))): [stack([(-w/3.4,-.09),(w/3.4,-.09),(w/3.6,.09),(-w/3.6,.09)], [(.92,-.03),(1,0),(.9,.05)], [mul(CR,.9-.06*((i+k) % 3))], loc=(k*w*.62,-.08,z)) for k in (-1,0,1)]
    for P, r in (([(-.70,.10,-.44),(-.40,.16,-.02),(.0,.18,.02),(.36,.14,-.24),(.68,.08,-.10)],.075),([(-.66,.02,.10),(-.30,.08,.30),(.10,.12,.20),(.40,.08,.02),(.70,.02,.34)],.070),([(.62,.12,-.52),(.22,.20,-.38),(-.16,.20,-.14),(-.40,.12,.18),(-.26,.06,.46)],.062)):
        Q = dr.spline(P, 14); tube(Q, dr.radii([r*.6,r,r,r*.9,r*.2],14), sh(GD, G), 8); [spike(Q[i], tuple(V(Q[i])+V((.05*(-1)**i,.10,.15*(-1)**(i//2)))), .045, GL, 5) for i in range(2,14,3)]
    for x, z, a in ((-.44,.06,120),(.10,.10,70),(.40,-.02,40),(.02,-.24,-60),(-.32,.34,100),(.46,.16,80),(.30,-.34,-20)): flat(leaf_((x,.18,z), a, .30, w=.48))
def bole(r=.42, h=1.1, k=1):
    m, at = cd.trunk([(0,0,-h/2),(0,0,0),(0,0,h/2)], [r*1.02, r*.92, r*.96], 9, 26, 7, .10, .5, .5, 3, .35, .25); return m
def eyeball(x, z, r, y=.4): ball(r, (x,y,z), AL, (1,.45,1), 3, kind="glow_eye"); ball(r*.52, (x,y+r*.36,z), "1c1208", (.62,.4,1.05), 2); ball(r*.17, (x-r*.22,y+r*.55,z+r*.34), "ffffff", detail=1)
def wakes():
    """a knothole that looks at you"""
    bole(.46, 1.12); place(torus(.25, .075, (0,0,0), WL, seg=20, sides=8), (0,.42,.04), (90,0,0)); ball(.235, (0,.36,.04), "2a1a0e", (1,.4,1), 3); eyeball(0, .04, .175, .43); tube([(-.30,.44,.30),(-.02,.52,.20),(.28,.44,.33)], [.02,.075,.02], WD, 8); [flat(leaf_((x,.36,z), a, .32, w=.46)) for x, z, a in ((-.34,.44,130),(.30,.46,50),(-.40,-.30,200))]
def prey():
    """the print of a paw"""
    ball(.33, (0,0,-.20), sh(FD, F), (1.12,.40,.86), 4); [ball(r, (x,0,z), sh(FD, F), (.82,.45,1.12), 3) for x, z, r in ((-.42,.12,.155),(-.16,.34,.175),(.16,.34,.175),(.42,.12,.155))]; [spike((x,.03,z), (x*1.16,.05,z+.24), .055, CR, 7) for x, z in ((-.45,.27),(-.17,.51),(.17,.51),(.45,.27))]
def eyes():
    """two eyes in the dark between leaves"""
    ball(.60, (0,-.10,0), lambda p, n: mix("10201a", "24402a", max(0,n.z)), (1.12,.5,.72), 4); [eyeball(x, .0, .185, .20) for x in (-.24,.24)]
    for i in range(14): a = i*360/14; flat(leaf_((.52*math.cos(math.radians(a)),.10,.34*math.sin(math.radians(a))), a+(20 if i % 2 else -20), .32, GD if i % 2 else G, G if i % 2 else GL, .46))
def herd():
    """a horn, broken off"""
    P = dr.spline([(-.46,0,-.42),(-.10,.02,-.44),(.26,.04,-.20),(.38,.04,.16)], 12); tube(P, dr.radii([.26,.24,.19,.145],12), lambda p, n: mix(mix("8a7350", CR, max(0,min(1,.4+n.z*.5-n.x*.2))), "6b5233", max(0, -n.z)*.4), 16); o = torus(.27, .045, (0,0,0), AM, seg=18, sides=6, kind="metal"); place(o, (-.44,0,-.42), (0,88,0)); place(loft([(0,.140,.140),(.16,.115,.115),(.40,.02,.02)], sh("bfa578", "fff6dc"), 14), (.40,.04,.36), (0,-16,0)); [spike((.38+x,.10,.18), (.38+x*1.8,.10,.32), .045, CR, 5) for x in (-.10,.0,.10)]; [dr.bx((.07,.07,.07), (x,.12,z), CR, (20,30*i,15), .01) for i, (x, z) in enumerate(((.62,.22),(.14,.28),(.64,.44)))]
def owl():
    """the owl comes down, claws first"""
    c = lambda p, n: mix(F, FL, max(0,n.z)*.5); fr = lambda c_, n: mix(sh(FD, F)(c_, n), CR, max(0,min(1,(n.y-.25)*1.6))); loft([(-.30,.06,.06),(-.14,.19,.16),(.08,.22,.18),(.24,.17,.15),(.36,.21,.18),(.50,.15,.13),(.56,.05,.04)], fr, 16)
    for s in (1,-1):
        ball(.105, (s*.095,.15,.37), CR, (1,.5,1), 2); eyeball(s*.095, .37, .066, .205); dr.spike((s*.12,.02,.48), (s*.21,0,.68), .055, FD, 6); mb = MB()
        for i in range(7):
            u = i/6; a = math.radians(-64+104*u); p = V((s*(.16+.20*u), -.03-.012*(i % 2), .14+.16*u)); d = V((s*math.cos(a), 0, math.sin(a))); q = V((-d.z,0,d.x)); l = .40+.12*math.sin(u*3); w = .064
            for t0, t1, k in ((0,.5,F),(.5,.7,CR),(.7,.88,FD),(.88,1,F)): e = lambda t: w*(.8+.5*t)*(1 if t < .95 else .5); A = [p+d*l*t0-q*e(t0), p+d*l*t0+q*e(t0), p+d*l*t1+q*e(t1), p+d*l*t1-q*e(t1)]; mb.face(A, k, (0,1,0)); mb.face(A, FD, (0,-1,0))
        mb.obj(); tube([(s*.10,.06,-.18),(s*.15,.16,-.34)], [.06,.045], AM, 8); [tube([(s*.15,.16,-.34),(s*.15+x,.24,-.40),(s*.15+x*1.5,.24,-.54)], [.045,.040,.0], AM, 7) for x in (-.09,.0,.09)]
    spike((0,.20,.33), (0,.27,.22), .045, "2b2a30", 6)
def rings():
    """the rings of a felled trunk, and a young shoot on it"""
    lathe([(.60,-.16),(.62,-.10),(.60,.0),(0,.0)], (0,0,0), WD, 26, bevel=0); o = bpy.context.scene.objects[-1]; L = [o]
    for i, r in enumerate((.55,.45,.35,.25,.14)): L.append(lathe([(r,.0),(r,.02+.012*i),(0,.02+.012*i)], (0,0,0), (CR,"c99a62")[i % 2], 26, bevel=0))
    flat(L, (0,0,-.10), (-52,0,0)); tube([(.10,.30,.04),(.12,.40,.24),(.06,.44,.44)], [.035,.03,.02], G, 7); flat(leaf_((.06,.44,.42), 140, .34)); flat(leaf_((.06,.44,.42), 40, .36))
def windfall():
    """a basket of branches after the storm"""
    R = random.Random(2)
    for i, (x, a, l) in enumerate(((-.30,112,.70),(-.14,98,.86),(.02,84,.80),(.18,74,.86),(.32,60,.70))): d = V((math.cos(math.radians(a)),0,math.sin(math.radians(a)))); p = V((x*.8,.02*(i % 2),-.16)); q = p+d*l; tube([tuple(p), tuple(p+d*l*.55+V((.02,0,0))), tuple(q)], [.062,.055,.045], sh(W, WL), 8); ball(.045, tuple(q), CR, (1,1,.6), 1); [flat(leaf_(tuple(q-d*.16*j+V((0,.06,0))), a+s*52, .24)) for j, s in ((1,1),(2,-1))]
    loft([(-.56,.30,.24),(-.52,.34,.27),(-.10,.46,.35),(-.04,.46,.35)], WD, 20)
    for j in range(5):
        for i in range(16): a = 360*(i+.5*(j % 2))/16; r = .35+.024*j; ball(.062, (1.03*r*math.cos(math.radians(a))*1.02, .80*r*math.sin(math.radians(a)), -.50+.095*j), WL if (i+j) % 2 else "a87a48", (1.15,.7,.70), 1) if math.sin(math.radians(a)) > -.2 else None
    torus(.47, .045, (0,0,-.04), WL, seg=22, sides=6); place(bpy.context.scene.objects[-1], (0,0,-.01), (0,0,0), (1,.78,1))
def long_roots():
    """a root that reaches out under the ground, as a hand does"""
    stack([(-.72,.24),(.72,.24),(.72,.36),(-.72,.36)], [(1,-.12),(1,.12)], ["4f9434"]); [spike((x,.0,.36), (x+.03,.02,.50), .035, GL, 4) for x in (-.6,-.44,.44,.58)]; place(bole(.17,.40), (-.20,0,.50))
    for P, r in (([(-.20,.06,.24),(-.26,.12,-.04),(.02,.16,-.22),(.36,.16,-.20),(.70,.10,-.40)],.125),([(-.22,.06,.2),(-.44,.10,-.06),(-.52,.10,-.34),(-.40,.08,-.60)],.085),([(.10,.14,-.22),(.26,.14,-.42),(.44,.10,-.62)],.065),([(.30,.16,-.20),(.52,.14,-.06),(.74,.10,-.10)],.060),([(-.32,.10,.0),(-.20,.12,-.34),(-.04,.10,-.58)],.055)): tube(dr.spline(P, 12), dr.radii([r,r*.95,r*.75,r*.5,.004],12), sh(W, WL), 9)
def bloomtree(k=1):
    m, at = cd.trunk([(0,0,-.60),(.05,0,-.20),(-.03,0,.10)], [.15,.115,.11], 7, 14, 5, .14, .6, .9, 3, .2, .35); [dr.limb([(0,0,.0),(s*.18,.03,.16),(s*.34,.03,.26)], [.08,.06,.04], 4, 6, s) for s in (1,-1)]
def summers():
    """a tree in full bloom"""
    bloomtree(); [cd.cloud((x,y,z), (r,r*.8,r*.82), n, 5+i, .24, pink=True, floor=-.8) for i, (x, y, z, r, n) in enumerate(((0,0,.40,.38,70),(-.40,.04,.18,.27,44),(.40,.04,.20,.28,44)))]; cd.blossoms([(V((x,.42,z)), V((0,1,.2))) for x, z in ((-.12,.44),(.18,.30),(-.40,.20),(.44,.18),(.05,.62))], 2, .10)
def roots():
    """a thorny vine in a knot"""
    for q in (0, math.pi): P = [((.44+.10*math.cos(5*t+q))*math.sin(t), .10*math.sin(5*t+q), (.44+.10*math.cos(5*t+q))*math.cos(t)) for t in [i*6.283/60 for i in range(61)]]; tube(P, .066, sh(GD, G) if q else sh(W, WL), 8); [spike(P[i], tuple(V(P[i])*1.36+V((0,.10,0))), .055, CR, 5) for i in range(4 if q else 9,60,12)]
    [flat(leaf_((.40*math.cos(math.radians(a)),.14,.40*math.sin(math.radians(a))), a+30, .34, w=.48, lobes=2)) for a in (80, 200, 320)]
def claws():
    """three claws of a bear, and what they leave"""
    for i, x in enumerate((-.34,0,.34)): z = .06*(1-abs(i-1)); tube([(x-.02,0,.46+z),(x+.04,.16,.20+z),(x+.02,.20,-.14),(x-.10,.08,-.50-z)], [.150,.150,.105,.0], lambda p, n: mix("6e4a2e", CR, max(0,min(1,.75-p.z*1.3+n.z*.2-n.x*.15))), 12); ball(.17, (x-.02,-.03,.50+z), sh(FD, F), (1,.9,.8), 3)
def growth():
    """an acorn that sprouts"""
    lathe([(0,-.50),(.05,-.44),(.22,-.32),(.30,-.12),(.30,.02)], (0,0,0), sh("b5752e", AL), 20, bevel=0); lathe([(.33,-.06),(.38,.0),(.35,.12),(.20,.22),(.05,.25)], (0,0,0), sh(WD, WL), 20, bevel=0); [ball(.05, (.33*math.cos(a)*c,.33*math.sin(a)*c,z), WL, detail=1) for z, c, m in ((.02,1.08,11),(.11,1.02,10),(.18,.75,8)) for a in [i*6.283/m for i in range(m)]]; tube([(0,.0,.22),(.02,.02,.40),(-.01,.04,.52)], [.045,.038,.03], G, 8); flat(leaf_((-.01,.05,.48), 148, .46, w=.40)); flat(leaf_((-.01,.05,.48), 36, .50, w=.40))
BRANCH = ("roots", "claws", "growth"); SIGN = {f.__name__: f for f in (ivy, edge, overgrown, wakes, prey, eyes, herd, owl, rings, windfall, long_roots, summers, roots, claws, growth)}
if __name__ == "__main__":
    for n in next((a[7:].split(",") for a in ARGS if a.startswith("--only=")), list(SIGN)):
        try: reset(); SIGN[n]()
        except Exception as e: import traceback; print("NOTE FAILED", n, repr(e), [(q.lineno, q.name) for q in traceback.extract_tb(e.__traceback__)]); continue
        ps = [o.matrix_world @ v.co for o in bpy.context.scene.objects if o.type == "MESH" for v in o.data.vertices]; lo, hi = (Vector([f(p[i] for p in ps) for i in range(3)]) for f in (min, max)); s = max(hi.x-lo.x, hi.z-lo.z)
        shade_all(ao=.35, reach=.35, angle=40, ground=False)
        for m in bpy.data.materials:
            if m.name.startswith("glow_"): next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .8
        print("OK", shot(("branch_" if n in BRANCH else "skill_")+n, tuple((lo+hi)/2), s*2.02+.28, 192, 12, (160,160), True, folder=os.path.join(ASSETS, "ui")))
