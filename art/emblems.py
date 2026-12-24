"""The six signs over the branches of the skill trees (skill_tree.gd): game/assets/ui/branch_<id>.png.   python art/build.py emblems.py [--only=order,light,realm,fire,forge,greed]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import *
GL, GD, ST, SD, WH, BL, BD = "f0c04a", "b8842a", "c3ccdb", "8d97ab", "f4f2ea", "2f62c8", "1f4391"
def order():
    out = [(-.40,.36),(0,.44),(.40,.36),(.40,-.02),(.24,-.34),(0,-.54),(-.24,-.34),(-.40,-.02)]
    stack(out, [(1,-.05),(1.0,.03),(.88,.07),(.84,.05),(.2,.12)], [GD,GL,GL,GL,BL,"3a74dc"], "metal", (0,.05,0))
    stack([(-.055,.36),(.055,.36),(.055,.09),(.30,.09),(.30,-.02),(.055,-.02),(.055,-.42),(-.055,-.42),(-.055,-.02),(-.30,-.02),(-.30,.09),(-.055,.09)], [(1,.05),(1,.15),(.94,.17)], [WH,WH,WH,"ffffff"], "vc", (0,.05,0))
    for s in (1,-1): tube([(s*.50,-.06,-.52),(-s*.46,-.06,.42)], [.030,.030], "9a6a3c", 8); d = Vector((-s*.96,0,.94)).normalized(); a = Vector((-s*.46,-.06,.42)); stack([(0,.22),(.075,.03),(.03,-.05),(-.03,-.05),(-.075,.03)], [(.3,-.03),(1,0),(.3,.03)], [ST,"eef2f8","eef2f8",ST], "metal", tuple(a+d*.05), (0,-s*45.6,0))
def light():
    star = [(math.cos(R_(90+22.5*i))*(1 if i % 4 == 0 else .72 if i % 2 == 0 else .36), math.sin(R_(90+22.5*i))*(1 if i % 4 == 0 else .72 if i % 2 == 0 else .36)) for i in range(16)]
    stack(star, [(.3,-.16),(1,0),(.30,.16)], [GD,GL,"ffd566",GL], "metal", scale=.60); ball(.225, (0,.10,0), "ffffff", (1,.7,1), 3, kind="glow_window"); loop((0,.06,0), .265, .265, .032, GL, 28, 8, kind="metal")
def realm():
    lathe([(.34,-.50),(.34,-.44),(.29,-.38),(.27,.10),(.35,.18),(.35,.32)], (0,0,0), "d9d2c4", 12, bevel=.012)
    for i in range(6): a = R_(60*i+30); bx((.17,.12,.15), (.30*math.cos(a),.30*math.sin(a),.31), "e8e2d6", (0,0,60*i+30+90), .015)
    stack([(-.09,-.50),(.09,-.50),(.09,-.26),(0,-.15),(-.09,-.26)], [(1,.22),(1,.34),(.8,.345)], ["6b4527","8a5a34","6b4527"], loc=(0,0,0)); stack([(-.04,-.09),(.04,-.09),(.04,.04),(0,.09),(-.04,.04)], [(1,.22),(1,.30)], ["ffffff"], "glow_window")
    loft([(.42,.20,.20),(.52,.225,.225),(.54,.21,.21)], GL, 16, "metal")
    for i in range(6): a = R_(60*i+30); spike((.20*math.cos(a),.20*math.sin(a),.50), (.255*math.cos(a),.255*math.sin(a),.74), .065, GL, 6, "metal"); ball(.036, (.26*math.cos(a),.26*math.sin(a),.745), "c4362d", detail=2)
def fire():
    def tongue(at, h, r, c, kind, lean=0, y=0): loft([(0,.02,.02),(.10*h,r*.75,r*.55),(.27*h,r,r*.7),(.48*h,r*.80,r*.55,lean*.35),(.72*h,r*.42,r*.3,lean*.9),(.90*h,r*.15,r*.1,lean*.8),(1.0*h,.005,.005,lean*.45)], c, 14, kind, loc=(at[0],y,at[1]))
    tongue((0,-.52), 1.10, .34, "c42a14", "vc", .16); tongue((-.23,-.50), .72, .20, "b0241a", "vc", -.13, -.04); tongue((.24,-.50), .66, .19, "d8431c", "vc", .15, -.03); tongue((.0,-.49), .78, .24, "ff8a26", "vc", .10, .13); tongue((-.01,-.47), .50, .15, "ffd95a", "vc", .04, .26)
def forge():
    bx((.52,.34,.14), (0,0,-.52), SD, bevel=.03, taper=.86, kind="metal"); bx((.26,.22,.20), (0,0,-.39), "5b6272", bevel=.03, taper=(1.1,1), kind="metal"); bx((.62,.32,.20), (.02,0,-.20), "7d879b", bevel=.03, kind="metal")
    loft([(-.30,.15,.09,0,-.10),(-.50,.09,.06,0,-.07),(-.70,.012,.012,0,-.03)], "7d879b", 10, "metal", axis="x", loc=(0,0,0))
    g = [bx((.36,.21,.21), (0,0,.30), ST, bevel=.03, kind="metal"), bx((.05,.225,.225), (-.12,0,.292), GL, bevel=.01, kind="metal"), bx((.05,.225,.225), (.12,0,.292), GL, bevel=.01, kind="metal"), tube([(0,0,-.34),(0,0,.34)], [.040,.036], "8a5a34", 8), ball(.055, (0,0,-.36), GL, kind="metal")]; grp(g, (.10,.10,.38), (0,-38,0))
    for a, l in ((20,.20),(62,.16),(118,.17),(160,.2)): spike((-.14+.12*math.cos(R_(a)),.12,.02+.10*math.sin(R_(a))), (-.14+(.12+l)*math.cos(R_(a)),.12,.02+(.10+l)*math.sin(R_(a))), .028, "ffd95a", 5)
def greed():
    R = random.Random(4)
    for z, n, r in ((-.50,11,.40),(-.41,9,.30),(-.32,6,.20),(-.23,4,.11)):
        for i in range(n): a = 2*math.pi*i/n+z*5; lathe([(.150,0),(.162,.012),(.162,.045),(.150,.057),(.110,.057),(.104,.048)], (r*math.cos(a),r*.62*math.sin(a),z+R.uniform(-.01,.02)), GL if i % 3 else "ffd76a", 16, (R.uniform(-16,16),R.uniform(-16,16),0), 0, "metal")
    lathe([(.185,0),(.20,.015),(.20,.052),(.185,.068),(.14,.068),(.13,.055)], (.02,.06,-.14), GL, 24, (-72,0,14), 0, "metal"); lathe([(0,0),(.075,.0),(.055,.03)], (.0,.13,.06), "c4362d", 6, (-72,0,14), 0)
    c = grp([loft([(-.20,.05,.05),(-.19,.13,.13),(-.16,.05,.05),(-.06,.035,.035),(.0,.10,.10),(.08,.19,.19),(.24,.21,.21),(.25,.185,.185),(.10,.13,.13)], GL, 18, "metal"), *[ball(.034, (.20*math.cos(R_(a)),.20*math.sin(R_(a)),.16), "c4362d") for a in range(0,360,45)]], (-.16,-.02,.23), (0,-14,0))
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in ARGS if a.startswith("--only=")), ["order", "light", "realm", "fire", "forge", "greed"])
    for n in only:
        reset(); globals()[n](); shade_all(ao=.35, reach=.35, angle=40, ground=False)
        for m in bpy.data.materials:
            if m.name.startswith("glow_"): next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .8
        print("OK", shot("branch_"+n, (0,0,{"realm": .12, "forge": .10}.get(n, -.02)), 3.05 if n == "forge" else 2.75, 192, 12, (160,160), True, folder=os.path.join(ASSETS, "ui")))
