"""The Rat King, a mini boss of the Fifty Nights: no king with a big body but ninety rats.   python art/build.py rat_king.py [--look] [--out=folder]
Two meshes for one MultiMesh and one marcher (game/scripts/boss/rat_king.gd): units/rat = one rat, at most 150 triangles; units/rat_crown = what the crowned one wears: crown, pole and a tattered banner.
The legs run in the shader (game/shaders/rat.gdshader): whatever is lower than the belly (LEG) swings, the back bends. Eyes: the only strong yellow, by night the shader lets them shine."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from units import *
import units
OUT = next((a[6:] for a in ARGS if a.startswith("--out=")), None)
if OUT: units.SHOTS = OUT
def done(name, look):
    bpy.context.view_layer.update(); ms = [o for o in bpy.context.scene.objects if o.type == "MESH"]; o = join(ms, name) if len(ms) > 1 else ms[0]; o.name = name
    shade_all(ao=.45, reach=.12, angle=38, ground=False); export("units", name); print("NOTE %s tris=%d" % (name, tris()))
    if "--look" in ARGS: sheet_render(name+"_look", [(None,0,205,16,1),(None,0,90,6,1),(None,0,330,40,1),(None,0,215,50,1)], 4, look, None, 330, False)
def rat():
    reset(); F, FD, FL, SK = "80654f", "4c3a33", "c0a68c", "c98478"
    fur = lambda c, n: col(FL) if n.z < -.35 else mix(F, FD, .8) if n.z > .75 else col(F)
    face = lambda c, n: col(SK) if c.y > .275 else fur(c, n)
    loft([(-.225,.050,(.050,.040),0,.115),(-.165,.112,(.105,.072),0,.125),(-.040,.122,(.128,.078),0,.130),(.075,.082,(.082,.064),0,.135),(.150,.094,(.084,.060),0,.142),(.235,.060,(.050,.044),0,.128),(.315,.018,(.018,.016),0,.108)], face, 6, axis="y", sq=2.0)
    tube([(0,-.215,.120),(0,-.320,.170),(0,-.400,.280),(0,-.430,.400)], [.027,.022,.016,0], SK, 3)
    both(place(spike((0,0,0),(.052,-.026,.098),.056,SK,3), (.056,.130,.186)))
    both(spike((.064,.085,.115),(.084,.135,.0),.044,FD,3)); both(spike((.080,-.120,.120),(.100,-.060,.0),.058,FD,3))
    both(spike((.046,.196,.166),(.084,.236,.184),.024,"ffd21f",3))
    spike((0,.285,.105),(0,.300,.045),.017,"f4ead0",3)
    spike((0,-.060,.235),(0,-.170,.305),.040,FD,3)
    done("rat", .50)
def crown():
    reset(); GO, GD, RD, RL = "ffcf45", "b07a1e", "8e1f2a", "c23a3c"
    n = 7; pts = []          # the crown sits on the brow, tipped a little
    c = [tube([(.066*math.cos(a), .066*math.sin(a), 0) for a in [2*math.pi*i/n for i in range(n+1)]], .014, GD, 4, "metal")]
    c += [spike((.064*math.cos(a), .064*math.sin(a), .004), (.092*math.cos(a), .092*math.sin(a), .110 if i % 2 == 0 else .080), .026, GO, 4, "metal") for i, a in enumerate([2*math.pi*i/n for i in range(n)])]
    grp(c, (0,.130,.222), (-12,0,0))
    tube([(0,-.040,.170),(0,-.085,.560),(0,-.120,1.020)], [.016,.014,.012], "6b4a2c", 5); tube([(-.215,-.100,.930),(0,-.116,.945),(.215,-.100,.930)], [.012,.013,.012], "6b4a2c", 5)
    ball(.034, (0,-.122,1.045), "f0e6cc", detail=1); both(spike((.030,-.122,1.055),(.105,-.122,1.130),.016,"f0e6cc",4))
    def cloth(u, v):          # five torn tongues
        w = abs((u*5) % 1-.5)*2; L = .30+.20*(1-w)*(.6+.4*math.sin(u*17+1)**2); return (-.19+.38*u, -.108-.05*math.sin(v*2.6)-.025*math.sin(u*9), .925-L*v*1.15)
    sheet(cloth, 10, 4, .010, lambda u, v: GO if v < .1 else (GO if abs(u-.5) < .17 and .25 < v < .62 else RL if v < .7 else RD), lambda u, v: RD)
    done("rat_crown", 1.1)
rat(); crown()
