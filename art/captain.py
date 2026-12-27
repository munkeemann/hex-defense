"""What the captain of a night bears on his back (game/scripts/horde.gd, bear): a war banner of the horde.   python art/build.py captain.py [--look]
Measured in his own height: 0 = his belt at the back, he looks to +Y. "Pole" = pole, cross bar and the horned skull on top, "Cloth" = what the wind moves (the paint does it, foe_pose.gdshaderinc: the further below the bar, the more). It hangs above his head, so that from above and behind one sees both."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import *
WO, WL, BO, BD, RL, RD, GO, IR = "6b4527", "8f6238", "f6ecd2", "b8a67e", "c8322c", "7d1a22", "e2a62c", "3b3d48"
BAR = 1.20
def pole():
    o = [tube([(0,.02,-.16),(0,-.02,.30),(0,-.06,.85),(0,-.085,BAR+.10)], [.026,.030,.027,.022], WO, 6)]
    o += [tube([(-.37,-.105,BAR-.035),(-.18,-.108,BAR+.012),(0,-.110,BAR+.020),(.18,-.108,BAR+.012),(.37,-.105,BAR-.035)], [.016,.022,.025,.022,.016], WL, 5)]
    o += [lathe([(.040,-.020),(.043,.020)], (0,-.098,BAR+.012), BD, 6, bevel=0), lathe([(.038,-.014),(.038,.014)], (0,-.040,.55), IR, 6, bevel=0, kind="metal"), lathe([(.040,-.014),(.040,.014)], (0,-.020,.30), IR, 6, bevel=0, kind="metal")]
    o += both(spike((.355,-.105,BAR-.030),(.455,-.095,BAR+.055),.024,BO,5))
    s = (0,-.085,BAR+.155)          # the skull of some horned beast
    o += [loft([(-.075,.030,.026,0,-.012),(-.030,.046,.036,0,-.004),(.015,.064,.056,0,.004),(.060,.058,.050,0,.004),(.085,.030,.026,0,0)], BO, 7, loc=s)]
    o += both(place(ball(.021,(0,0,0),"241a1c",detail=1), (.030,s[1]+.050,s[2]+.006)))
    o += both(tube([(.045,s[1],s[2]+.035),(.130,s[1]-.005,s[2]+.045),(.200,s[1]+.010,s[2]+.105),(.205,s[1]+.030,s[2]+.200)], [.028,.026,.018,0], BD, 6))
    join(o, "Pole")
def cloth():
    n = 10; H = .56; X = lambda u: -.30+.60*u; y0 = -.118
    def tongue(u): return .74+.26*(1-abs((u*3.0) % 1-.5)*2)*(1.0 if .33 < u < .67 else .80)          # three torn tongues, the middle one the longest
    f = lambda u, v: (X(u)*(1-.10*v), y0-.030*math.sin(v*2.8)-.022*math.sin(u*11)*(.3+v), BAR+.004-.030*(2*u-1)**2-H*v*tongue(u))
    red = lambda u, v: GO if v < .10 else mix(RL, RD, max(0, v-.45)*1.7) if .09 < u < .91 else col(RD)
    sheet(f, n, 6, .014, red, lambda u, v: mix(red(u, v), RD, .35)); o = [bpy.context.scene.objects[-1]]
    for side in (1, -1):          # the mark of three claws on both sides
        for x, z0, l, w in ((-.115,-.105,.250,.030),(0,-.085,.330,.036),(.115,-.105,.250,.030)):
            P = []
            for k in range(7): t = k/6; h = max(.002, w*math.sin(math.pi*(t**.8))**.8); P.append((t, h))          # torn from the upper left to the lower right, thin at both ends
            mb = [];
            for t, h in P: u = (x-.045+.10*t+.30)/.60; v = min(.96, (-z0+l*t)/(H*tongue(u))); q = Vector(f(u, v)); mb.append((q+Vector((-h, side*.013, 0)), q+Vector((h, side*.013, 0))))
            bm = bmesh.new(); L = [(bm.verts.new(a), bm.verts.new(b)) for a, b in mb]
            for a, b in zip(L, L[1:]): bm.faces.new((a[0], a[1], b[1], b[0]) if side < 0 else (a[1], a[0], b[0], b[1]))
            o.append(new_obj("claw", bm, BO))
    join(o, "Cloth")
reset(); pole(); cloth()
shade_all(ao=.40, reach=.22, angle=40, ground=False); export("units", "captain_banner"); print("NOTE", {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.context.scene.objects if o.type == "MESH"})
if "--look" in ARGS: sheet_render("captain_look", [(None,0,180,10,1),(None,0,0,10,1),(None,0,205,48,1),(None,0,25,48,1)], 4, 1.45, None, 420, False)
