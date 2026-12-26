"""The lantern that stands along the stone road: python art/build.py lanterns.py [--shots]   -> game/assets/landmarks/roadlamp.glb (placed by game/scripts/lanterns.gd)
A slim crooked post on three field stones, a curved arm of iron, the lantern hangs toward -Y (the road). Its glass is a material of its own ("glow_window"): the game lights it at dusk."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
def post():
    R = rng(5); b = [hewn(.20, .17, .15, (.02, -.01, .05), "a9a2a0", (0, 0, 20), .10, .85, .03, 2), hewn(.14, .13, .10, (-.13, -.04, .03), "938d92", (0, 0, 50), .12, .85, .03, 3), hewn(.12, .13, .09, (.09, -.12, .03), "b7aea6", (0, 0, -15), .12, .85, .03, 4)]
    b.append(tube([(0, .02, 0), (.012, .03, .45), (-.012, .035, .9), (0, .02, 1.42)], [.052, .043, .037, .031], "7a4f32", 6))
    b.append(tube([(0, .02, 1.22), (0, -.10, 1.40), (0, -.26, 1.46), (0, -.38, 1.40)], [.020, .018, .016, .013], "4a4652", 5, "metal"))          # the arm, and a curl of iron under it
    b.append(tube([(0, .01, 1.02), (0, -.10, 1.10), (0, -.15, 1.26), (0, -.12, 1.36)], [.013, .012, .011, .009], "4a4652", 4, "metal"))
    b += [torus(.046, .012, (0, .02, 1.23), "gold", seg=8, sides=4), torus(.050, .012, (0, .03, .98), "gold", seg=8, sides=4), ball(.040, (0, .02, 1.455), "gold", detail=1, kind="metal")]
    b.append(place(lantern(2.15, frame="gold"), (0, -.38, 1.40))); return b
if __name__ == "__main__":
    reset(); join(post(), "roadlamp"); shade_scene(reach=.5, ao=.4)
    if "--shots" in sys.argv: shot("w_roadlamp", (0, 0, .7), 2.2, 30, 30, (420, 480))
    export("landmarks", "roadlamp")
