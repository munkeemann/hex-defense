"""The Tide Admiral's three branch signs (branch_tide, branch_fleet, branch_pearl) and the emblems of his twelve skills (skill_<id>), 160 x 160, cut out, in game/assets/ui.
   python art/build.py admiral_signs.py [--only=boots,crab,tide]
One plain object each, big, its outline to be read at 40 dots: turquoise for what is thrown and soaked, navy, wood and brass for what sails, pearl and coral for what the sea gives."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import *
from craft import MB, torus
import castle_admiral as ca
TQ, TL, TD, FO = "1fa7a4", "6fe0d6", "117079", "f0fbf8"; NV, NL, ND = "2b559c", "5f8fd4", "1b3566"; BR, BL, BD = "e0a83e", "ffdc86", "9a6c26"; PE, PS = "faf1e4", "e2cfc8"; RD, RL, RK = "e8604c", "ff9d84", "a83a30"; WO, WL, WD = "8a5a34", "b98a58", "5b3a22"
def turned(f, at=(0,0,0), rot=(0,0,0), k=1.0):
    was = set(bpy.context.scene.objects); f(); return grp([o for o in bpy.context.scene.objects if o not in was], at, rot, k)
def drop(at, r=.10, rot=(0,0,0), c=TL): return place(lathe([(0,-r),(r*.72,-r*.72),(r,0),(r*.72,r*.8),(r*.30,r*1.6),(0,r*2.3)], (0,0,0), lambda p, n: mix(c, FO, max(0,min(1,.2+n.z*.6-n.x*.3))), 14, bevel=0), at, rot)
def curl(k=1.0, c1=TQ, c2=TL):
    """one breaking wave from the side: a body that rises, bends over and ends in foam"""
    def curve(P, m=5):
        P = [P[0]]+P+[P[-1]]; o = []
        for a, b, c, d in zip(P, P[1:], P[2:], P[3:]): o += [tuple(.5*(2*b[z]+(c[z]-a[z])*u+(2*a[z]-5*b[z]+4*c[z]-d[z])*u*u+(3*b[z]-a[z]-3*c[z]+d[z])*u**3) for z in (0,1)) for u in (j/m for j in range(m))]
        return o+[P[-1]]
    O = curve([(-.74,-.50),(-.50,-.34),(-.36,.0),(-.14,.36),(.20,.55),(.50,.42),(.62,.14),(.54,-.06)]); I_ = curve([(.74,-.50),(.36,-.46),(.10,-.34),(-.0,-.06),(.10,.18),(.30,.26),(.45,.14),(.50,-.04)]); n = len(O)-1; mb = MB(); V_ = Vector          # back and hollow, bulging between the two
    def w(j, f): u = f/6; return V_(((O[j][0]+(I_[j][0]-O[j][0])*u)*k, (.05+.17*math.sin(math.pi*u))*(1-.6*(j/n)**2)*k, (O[j][1]+(I_[j][1]-O[j][1])*u)*k))
    for i in range(n):
        for f in range(6):
            c = (c1,c1,c2,c1,mix(c1,"0b4a58",.35),FO)[f]; q = (w(i,f), w(i+1,f), w(i+1,f+1), w(i,f+1)); mb.face(q, c, (0,1,0)); mb.face([V_((v.x,-v.y,v.z)) for v in q], c, (0,-1,0))
        for L in (0, 6): a, b_ = w(i,L), w(i+1,L); mb.face((a, b_, V_((b_.x,-b_.y,b_.z)), V_((a.x,-a.y,a.z))), c1 if L == 0 else FO, (a-w(i,3)))
    return [mb.obj()]+[ball(r*k, (x*k,.08*k,z*k), FO, detail=3) for x, z, r in ((.52,-.10,.085),(.63,.02,.085),(.66,.17,.085),(.60,.32,.08),(.49,.44,.075),(.35,.52,.07))]
def spray(): curl(.95); [drop((x,.04,z), r) for x, z, r in ((-.42,.26,.085),(-.18,.50,.10),(-.56,.02,.06))]
def boots():
    def one():
        loft([(-.42,.30,(.15,.15),.10),(-.30,.31,(.15,.15),.10),(-.22,.24,(.155,.15),.04),(-.10,.165,(.15,.15),-.03),(.18,.160,(.155,.15),-.04),(.34,.185,(.175,.17),-.04)], lambda c, n: mix(WO, WL, max(0,n.z)*.8+max(0,n.y)*.3), 16)
        loft([(.30,.205,.19,-.04),(.44,.215,.20,-.04),(.46,.18,.165,-.04)], WD, 16); loft([(-.50,.32,(.165,.165),.10),(-.42,.33,(.17,.17),.10)], WD, 16); torus(.180, .022, (0,-.03,-.04), BR, seg=16, sides=6)
    turned(one, (-.20,-.10,.05), (0,0,-62)); turned(one, (.20,.10,-.02), (0,0,-74)); [drop((x,.30,z), r) for x, z, r in ((-.52,-.18,.07),(.56,.22,.08),(.0,.30,.07))]; lathe([(.62,-.56),(.64,-.53),(.60,-.51),(0,-.505)], (0,0,0), lambda p, n: mix(TQ, TL, .6 if n.z > .5 else 0), 22, bevel=0)
def undertow():
    """a whirl that goes down"""
    n = 60; tube([(.60*(1-i/n)**.8*math.cos(i*.32)+.0, .50*(1-i/n)**.8*math.sin(i*.32), .34-.86*(i/n)) for i in range(n+1)], [.115*(1-.75*i/n) for i in range(n+1)], lambda p, m: mix(TQ, FO, max(0,m.z)**2*.85), 9); loft([(-.52,.03,.03),(-.2,.16,.14),(.1,.34,.28),(.30,.48,.40)], TD, 20)
def squall():
    b = [ball(r, (x,y,z), lambda p, n: mix("51658a", "c4d6ea", max(0,min(1,.35+n.z*.7))), (1,.8,.9), 3) for x, y, z, r in ((-.34,0,.20,.24),(-.06,.05,.34,.31),(.28,0,.24,.26),(.10,.12,.14,.24),(-.20,.12,.12,.20))]
    stack([(.10,.10),(-.16,-.20),(-.02,-.20),(-.12,-.56),(.22,-.10),(.07,-.10),(.20,.10)], [(1,0),(1,.05)], [BL], "vc", (.0,.22,.0)); [drop((x,.10,z), .075, (0,18,0)) for x, z in ((-.38,-.30),(-.30,-.02-.08),(.36,-.18),(.30,-.48))]
def seas():
    turned(lambda: curl(.72) and None, (-.16,-.10,-.16)); turned(lambda: curl(.80, NV, NL) and None, (.10,.14,.04))
def headwind():
    """a ribbon of wind before the bird that cannot get on"""
    for z, x, L, r in ((.34,.0,1.0,.070),(.04,.12,1.1,.080),(-.28,-.06,.86,.066)):
        P = [(-.60*L+x+i*.10*L, .03*math.sin(i), z+.05*math.sin(i*.9)) for i in range(9)]; e = P[-1]; P += [(e[0]+.105*math.sin(a), .02, e[2]+.105-.105*math.cos(a)) for a in (.6,1.2,1.8,2.4,3.0,3.6,4.2,4.8)]; tube(P, [r*min(1,.25+i*.2) if i < 5 else r*max(.45,1-(i-9)*.06) if i > 9 else r for i in range(len(P))], lambda p, n: mix(TL, FO, max(0,min(1,.4+n.z*.6))), 9)
def landing():
    """an anchor that comes down hard"""
    turned(lambda: [tube([(0,0,-.46),(0,0,.36)], [.075,.060], NV, 12, "metal"), loop((0,0,.50), .12, .12, .038, BR, 18, 8, kind="metal"), tube([(-.30,0,.24),(.30,0,.24)], [.050,.050], WL, 10), tube([(-.52,0,-.06),(-.42,0,-.32),(-.20,0,-.47),(0,0,-.52),(.20,0,-.47),(.42,0,-.32),(.52,0,-.06)], [.0,.065,.080,.090,.080,.065,.0], NV, 12, "metal"), *[spike((s*.40,0,-.18),(s*.58,0,.02),.10,NL,6) for s in (1,-1)]] and None, (0,0,.06), (0,10,0)); [spike((x*.5,0,-.60),(x,0,-.42),.055,BL,5) for x in (-.62,.66)]
def ride(): turned(lambda: turned(lambda: ca.flat_ray(1.0, 3) and None, rot=(0,0,180)), rot=(-62,0,24))
def shell_(r=.62, c=TQ, at=(0,0,-.40), tilt=0, rim=BL): return [place(o, at, (tilt,0,0)) for o in ca.scallop(r, 9, 196, 4, .20, PE, c, .07, rim)]
def pearls():
    turned(lambda: shell_(.80, "f08a78", (0,-.10,-.34), 10) and None); turned(lambda: shell_(.72, "f08a78", (0,-.06,-.36), -84) and None); ball(.23, (0,.26,-.16), lambda p, n: mix(PS, "ffffff", max(0,min(1,.4+n.z*.7-n.x*.2))), detail=4)
def salt():
    """crystals of salt that have eaten a hole into a plate of armor"""
    loft([(-.50,.03,(.06,.02),0),(-.34,.24,(.14,.02)),(-.04,.40,(.20,.03)),(.24,.42,(.20,.03)),(.36,.34,(.16,.03))], lambda c, n: mix("6d7c92", "aab8cc", max(0,min(1,.4+n.z*.5-n.x*.3))), 18, "metal"); [tube([(s*.40,.02,.30),(s*.24,.12,.42)], [.05,.05], BR, 8, "metal") for s in (1,-1)]
    R = random.Random(3)
    for x, z, h, a in ((.02,-.10,.40,0),(-.16,-.16,.30,-30),(.18,-.16,.32,28),(-.05,-.22,.24,-62),(.12,-.26,.22,58)): place(loft([(-.02,.085,.085),(h*.7,.095,.095),(h,.02,.02)], lambda c, n: mix("bfe6ea", "ffffff", max(0,min(1,.5+n.z*.4-n.x*.4))), 6), (x,.20,z), (-28,a,0))
def shore():
    """the lighthouse"""
    for i in range(5): loft([(-.54+.17*i,.225-.018*i,.225-.018*i),(-.37+.17*i,.207-.018*i,.207-.018*i)], PE if i % 2 else RD, 18)
    lathe([(.15,0),(.23,.03),(.23,.07),(.12,.08)], (0,0,.31), WD, 18, bevel=0); lathe([(.12,0),(.12,.15)], (0,0,.39), "gold", 12, bevel=0, kind="glow_window"); lathe([(.17,0),(.13,.07),(.03,.15),(0,.20)], (0,0,.54), TQ, 18, bevel=0)
    for s in (1,-1): stack([(s*.13,.42),(s*.13,.50),(s*.62,.66),(s*.62,.24)], [(1,-.01),(1,.01)], ["fff0b0"]); 
    lathe([(.44,-.62),(.40,-.55),(.24,-.52)], (0,0,0), "8b93a4", 9, bevel=0)
def crab():
    ball(.36, (0,0,-.06), lambda p, n: mix(RD, RL, max(0,min(1,.1+n.z*.8))), (1.12,.85,.68), 3); [ball(.030, (x,.27+.02,.02), RK, detail=1) for x in (-.14,0,.14)]
    for s in (1,-1):
        tube([(s*.10,.20,.14),(s*.13,.24,.32)], [.030,.030], RD, 7); ball(.070, (s*.13,.25,.36), "ffffff", detail=2); ball(.034, (s*.125,.312,.365), "14202c", detail=1)
        tube([(s*.34,.08,.0),(s*.52,.14,.06),(s*.54,.18,.24)], [.055,.062,.055], RD, 9); grp([loft([(-.02,.05,.05),(.10,.15,.10),(.22,.13,.08,-.05),(.36,.02,.02,-.10)], lambda c, n: mix(RD, RL, max(0,n.z)), 12), loft([(.06,.04,.05,.11),(.18,.055,.05,.15),(.30,.01,.01,.12)], RL, 10)], (s*.52,.20,.26), (0,s*-8,0) if s > 0 else (0,8,180))
        for i, (x, z) in enumerate(((.60,-.18),(.56,-.34),(.44,-.46))): tube([(s*.30,.06-.05*i,-.12-.04*i),(s*(x-.06),.06-.05*i,z+.12),(s*x,.08-.05*i,z-.10)], [.042,.036,.0], RD, 7)
def tide(): curl(1.0)
def fleet():
    """a ship under sail, seen from the bow a little to the side"""
    def one():
        loft([(-.58,.05,(.03,.10),0,-.20),(-.40,.15,(.10,.12),0,-.27),(-.05,.20,(.14,.12),0,-.30),(.30,.19,(.13,.13),0,-.28),(.52,.14,(.09,.16),0,-.22)], lambda c, n: mix(WD, WL, max(0,min(1,.35+n.z*.5+n.y*.3))), 16, axis="x"); tube([(.0,0,-.2),(.0,0,.56)], [.036,.026], WD, 8); tube([(-.5,0,-.18),(-.78,0,-.06)], [.034,.02], WD, 7)
        for z0, z1, w0, w1 in ((-.10,.24,.42,.34),(.27,.50,.31,.22)): sheet(lambda u, v, z0=z0, z1=z1, w0=w0, w1=w1: ((u-.5)*2*(w0+(w1-w0)*v), .04+.13*math.sin(math.pi*u)*math.sin(math.pi*(.2+.7*v)), z0+(z1-z0)*v), 10, 6, .02, lambda u, v: TQ if .32 < u < .68 else PE, lambda u, v: PS)
        stack([(.0,.0),(.0,.13),(-.26,.065)], [(1,0),(1,.02)], [NV], loc=(0,0,.52))
    turned(one, (.02,0,.03), (0,-3,-16))
def pearl(): turned(lambda: shell_(.86, TQ, (0,-.06,-.44), 0) and None); ball(.20, (0,.24,-.10), lambda p, n: mix(PS, "ffffff", max(0,min(1,.4+n.z*.7-n.x*.2))), detail=4)
BRANCH = ("tide", "fleet", "pearl"); SIGN = {f.__name__: f for f in (spray, boots, undertow, squall, seas, headwind, landing, ride, pearls, salt, shore, crab, tide, fleet, pearl)}
if __name__ == "__main__":
    for n in next((a[7:].split(",") for a in ARGS if a.startswith("--only=")), list(SIGN)):
        try: reset(); SIGN[n]()
        except Exception as e: import traceback; print("NOTE FAILED", n, repr(e), traceback.extract_tb(e.__traceback__)[-2].lineno); continue
        ps = [o.matrix_world @ v.co for o in bpy.context.scene.objects if o.type == "MESH" for v in o.data.vertices]; lo, hi = (Vector([f(p[i] for p in ps) for i in range(3)]) for f in (min, max)); s = max(hi.x-lo.x, hi.z-lo.z)
        shade_all(ao=.35, reach=.35, angle=40, ground=False)
        for m in bpy.data.materials:
            if m.name.startswith("glow_"): next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .8
        print("OK", shot(("branch_" if n in BRANCH else "skill_")+n, tuple((lo+hi)/2), s*2.02+.28, 192, 12, (160,160), True, folder=os.path.join(ASSETS, "ui")))
