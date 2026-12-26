"""The torches and lamps that hang on towers, workplaces and castles: python art/build.py torches.py [--shots]   -> game/assets/landmarks/torches.glb (placed by game/scripts/torches.gd)
Two for each house: W = it hangs on a wall (the wall is at the origin and looks to -Y), G = it stands on the ground. The game takes the flame from FLAME in torches.gd; what glows by night is of the material "glow_window".
fire: an iron bracket with a torch, a fire bowl on three legs (Marshal, Thane, workplaces); ship: a brass ship's lantern (Admiral); bloom: a bell of amber that glows (Druid); black: a cage of black iron for a violet flame (Toll Keeper)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
IRON = "3d3a45"; BLACK = "2a2630"
def plate(c=IRON, w=.085, h=.17): return [cbox((w, .022, h), (0, -.011, 0), c, ch=.008, kind="metal"), ball(.014, (0, -.026, h*.33), "gold", detail=1, kind="metal"), ball(.014, (0, -.026, -h*.33), "gold", detail=1, kind="metal")]
def torch_wall():
    b = plate(); b.append(tube([(0, -.01, -.05), (0, -.10, -.09), (0, -.165, -.03)], [.014, .013, .012], IRON, 5, "metal")); b.append(torus(.040, .011, (0, -.165, .0), IRON, seg=8, sides=4))
    b.append(tube([(0, -.125, -.17), (0, -.165, .0), (0, -.205, .17)], [.020, .026, .034], "7a4f32", 6)); b.append(tube([(0, -.196, .13), (0, -.207, .18), (0, -.216, .22)], [.042, .052, .030], "2b2020", 7))          # tarred rags at its head
    b.append(tube([(0, -.200, .150), (0, -.204, .168)], [.050, .054], "8a5a38", 7)); return b
def bowl_ground():
    b = [lathe([(.03, .17), (.10, .19), (.165, .27), (.175, .31), (.155, .31), (.10, .25)], color=IRON, sides=9, bevel=0, kind="metal"), torus(.172, .013, (0, 0, .305), "gold", seg=9, sides=4)]
    for i in range(3): a = 2.1*i+.5; b.append(tube([(.17*math.cos(a), .17*math.sin(a), 0), (.10*math.cos(a), .10*math.sin(a), .13), (.13*math.cos(a), .13*math.sin(a), .24)], [.018, .015, .014], IRON, 5, "metal"))
    b += [hewn(.10, .08, .07, (.03, .02, .29), "3a2622", (0, 0, 20), .15, .85, .02, 4), hewn(.08, .09, .06, (-.05, -.03, .29), "2b1d1b", (0, 0, 70), .15, .85, .02, 5)]
    b.append(ball(.075, (0, 0, .285), "gold", (1, 1, .35), detail=1, kind="glow_window")); return b          # the embers
def ship_lamp(at): return place(lantern(1.55, frame="gold"), at)
def ship_wall():
    b = plate("8a6a34"); b.append(tube([(0, -.01, .02), (0, -.06, .17), (0, -.15, .20), (0, -.19, .15)], [.015, .014, .013, .010], "c89a4a", 5, "metal")); b.append(ship_lamp((0, -.19, .15))); return b
def ship_ground():
    b = [hewn(.15, .14, .10, (0, 0, .04), "a9a2a0", (0, 0, 20), .10, .85, .03, 2), tube([(0, .02, 0), (0, .02, .30), (0, .02, .62)], [.036, .031, .026], "8a6240", 6), tube([(0, .02, .56), (0, -.05, .65), (0, -.12, .60)], [.013, .012, .010], "c89a4a", 5, "metal")]
    b += [torus(.040, .013, (0, .02, z), "d8c8a0", seg=8, sides=4, kind="vc") for z in (.24, .275)]; b.append(ship_lamp((0, -.12, .60))); return b
def bell(at, s=1.0):          # a flower that hangs its head, its heart glows
    x, y, z = at; k = [(.012, .01), (.040, -.02), (.058, -.07), (.062, -.12), (.082, -.16)]; b = [lathe([(r*s, h*s) for r, h in k[::-1]], at, "e8922a", 7, bevel=0), lathe([(.0, -.155*s), (.040*s, -.13*s), (.046*s, -.08*s), (.020*s, -.03*s)], at, "gold", 6, bevel=0, kind="glow_window")]
    b.append(lathe([(.030*s, -.012*s), (.016*s, .012*s), (0, .03*s)], at, "4f7a34", 6, bevel=0)); return b
def bloom_wall():
    b = [tube([(0, .0, -.12), (.02, -.04, .02), (.0, -.11, .15), (0, -.19, .17), (0, -.22, .12)], [.022, .019, .015, .012, .009], "4f7a34", 5)]; b += bell((0, -.22, .11), 1.25)
    mb = MB(); leaf(mb, V((.02, -.03, 0)), V((.4, -1, .3)).normalized(), V((.5, 0, 1)).normalized(), .09, "5f9440"); leaf(mb, V((0, -.06, .06)), V((-.4, -1, .3)).normalized(), V((-.6, 0, 1)).normalized(), .08, "4f8038"); b.append(mb.obj(name="leaves")); return b
def bloom_ground():
    b = [tube([(0, .05, 0), (.03, .07, .25), (.01, .02, .47), (0, -.07, .52), (0, -.12, .46)], [.028, .022, .017, .013, .009], "4f7a34", 5), tube([(0, .05, 0), (-.05, .06, .18), (-.13, .04, .29), (-.17, .02, .24)], [.020, .015, .011, .008], "4f7a34", 5)]
    b += bell((0, -.12, .45), 1.35)+bell((-.17, .02, .235), .85); mb = MB()
    for i in range(5): a = 1.26*i; d = V((math.cos(a), math.sin(a), 0)); leaf(mb, V((0, .05, .01))+d*.03, (UP+d*.2).normalized(), (d+UP*.7).normalized(), .15, "5f9440" if i % 2 else "4f8038")
    b.append(mb.obj(name="leaves")); return b
def cage(at, s=1.0):
    x, y, z = at; b = [lathe([(.02*s, 0), (.065*s, .02*s), (.075*s, .05*s), (.050*s, .05*s)], at, BLACK, 6, bevel=0, kind="metal")]
    for i in range(5): a = 1.2566*i; c, q = math.cos(a), math.sin(a); b.append(tube([(x+.070*s*c, y+.070*s*q, z+.04*s), (x+.090*s*c, y+.090*s*q, z+.13*s), (x+.055*s*c, y+.055*s*q, z+.25*s)], [.010*s, .009*s, .004*s], BLACK, 4, "metal"))
    b.append(ball(.040*s, (x, y, z+.055*s), "gold", (1, 1, .5), detail=1, kind="glow_window")); return b
def black_wall():
    b = plate(BLACK); b.append(tube([(0, -.01, -.06), (0, -.11, -.08), (0, -.18, .0)], [.016, .014, .013], BLACK, 5, "metal")); b.append(tube([(0, -.02, .05), (0, -.08, .02), (0, -.12, -.06)], [.009, .008, .006], "8a8794", 4, "metal")); return b+cage((0, -.18, .0), 1.1)
def black_ground():
    b = [hewn(.17, .16, .09, (0, 0, .035), "6a6474", (0, 0, 10), .10, .85, .03, 6), tube([(0, 0, .05), (0, 0, .38)], [.026, .020], BLACK, 6, "metal"), torus(.030, .012, (0, 0, .20), "8a8794", seg=7, sides=4)]
    for i in range(3): a = 2.1*i; b.append(tube([(.02*math.cos(a), .02*math.sin(a), .30), (.07*math.cos(a), .07*math.sin(a), .33), (.08*math.cos(a), .08*math.sin(a), .40)], [.009, .009, .003], BLACK, 4, "metal"))
    return b+cage((0, 0, .37), 1.35)
ALL = {"fire_W": torch_wall, "fire_G": bowl_ground, "ship_W": ship_wall, "ship_G": ship_ground, "bloom_W": bloom_wall, "bloom_G": bloom_ground, "black_W": black_wall, "black_G": black_ground}
if __name__ == "__main__":
    reset()
    if "--shots" in sys.argv:          # all in a row, to look at
        for i, (n, f) in enumerate(ALL.items()): o = join(f(), n); o.location = ((i//2)*.75-1.1, 0, .55 if i % 2 == 0 else -.15)
        shade_scene(reach=.4, ao=.4); shot("w_torches", (0, 0, .35), 3.1, 25, 18, (900, 520)); sys.exit()
    for n, f in ALL.items(): join(f(), n)
    shade_scene(reach=.4, ao=.4); export("landmarks", "torches")
