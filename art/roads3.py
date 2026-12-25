"""What Three Roads brings: python art/build.py roads3.py [--shots]   -> game/assets/wonders/market.glb (placed by game/scripts/market.gd where roads were led together)
market        one idea: where roads meet people trade. A stall under a striped awning, its wares before it, a great gold coin for a sign. On one hexagon, z = 0 is the ground, the game looks at it from -Y.
              No house and no beam: the Toll House is a tower of the Ravenfolk."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
rad = math.radians; BLUE, CREAM = "2f5fc0", "f3e8cf"
def awning(w=1.36, y0=.44, y1=-.46, z0=1.42, z1=.98, n=8, rows=5):
    """Striped canvas from the back beam (y0, z0) to the front one, hanging a little between them; its front edge falls in round flaps."""
    m = MB(); X = lambda i: -w/2+w*i/n; dy = y1-y0
    P = lambda i, j: V((X(i)*(1+.03*j/rows), y0+dy*j/rows, z0+(z1-z0)*j/rows-.075*math.sin(math.pi*j/rows)-.012*(i % 2)))
    for i in range(n):
        c = BLUE if i % 2 == 0 else CREAM
        for j in range(rows):
            q = (P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)); k = 1.12-.05*j; m.face(q, [mul(c, k), mul(c, k), mul(c, k-.05), mul(c, k-.05)], (0, -.4, 1)); m.face([p-UP*.012 for p in q], mul(c, .55), (0, .4, -1))
        a, b = P(i, rows), P(i+1, rows); L = [a+(b-a)*t-UP*(.10+.075*math.sin(math.pi*t))+V((0, -.02, 0)) for t in (0, .25, .5, .75, 1)]; m.face([b, a]+L, [mul(c, 1.0)]*2+[mul(c, .82)]*5, (0, -1, 0)); m.face([p+V((0, .012, 0)) for p in [b, a]+L], mul(c, .5), (0, 1, 0))
        for side, xx in ((-1, 0), (1, n)):          # and a narrow flap down each side
            if (i == 0) == (side < 0) and i in (0, n-1):
                for j in range(rows): p, q = P(xx, j), P(xx, j+1); m.face((p, q, q-UP*.09, p-UP*.09), mul(BLUE if side < 0 or n % 2 else CREAM, .86), (side, 0, 0))
    return m.obj()
def basket(at, r, h, wares, c="b98a4e", seed=1):
    """A round basket heaped with one kind of ware: [colour, size, how many]."""
    R = rng(seed); o = [lathe([(r*.74, 0), (r*.96, h*.55), (r, h), (r*.90, h), (r*.80, h*.72), (0, h*.72)], color=c, sides=10, bevel=0)]; o += [torus(r*k, .013, (0, 0, h*z), mix(c, "6b4a2f", .4), seg=10, sides=4, kind="vc") for k, z in ((.90, .36), (1.0, 1.0))]
    cc, s, n = wares
    for i in range(n): a = i*2.4; q = r*.62*math.sqrt(i/n); o.append(ball(s*R.uniform(.9, 1.1), (math.cos(a)*q, math.sin(a)*q, h*.82+s*.6+(r*.62-q)*.55), tone(cc, .12, .6, R), detail=1))
    return place(join(o, "basket"), at)
def market():
    b = []
    for x in (-.60, .60): b += [beam((x, .40, -.03), (x, .42, 1.50), .085, seed=int(x*10)+20), beam((x, -.36, -.03), (x*1.02, -.44, 1.02), .075, seed=int(x*10)+30)]
    b += [beam((-.74, .43, 1.42), (.74, .43, 1.42), .07, seed=3), beam((-.72, -.45, .985), (.72, -.45, .985), .06, seed=4), awning()]
    # the counter and what is sold over it
    b += [place(plank(1.22, .17, .05, "c69a5c", 1, 2, 5+i), (0, -.20-.17*i+.02, .52)) for i in range(2)]; b += [box((1.10, .05, .40), (0, -.30, .28), "8a5d38", bevel=.012)] + [box((.05, .06, .44), (x, -.325, .28), "6f4929", bevel=.01) for x in (-.36, 0, .36)]
    # before it, where the sun and the eye of the player come: the wares
    b += [basket((-.46, -.60, 0), .19, .20, ("d8402f", .058, 13), seed=2), basket((-.06, -.68, 0), .17, .16, ("f0b429", .062, 10), "a97b45", 3), basket((.27, -.56, 0), .15, .18, ("6fa83c", .055, 10), seed=4)]
    b.append(place(join([lathe([(.13, 0), (.165, .10), (.175, .20), (.165, .30), (.13, .40), (.10, .40), (.10, .37), (0, .37)], color="9a6a3c", sides=12, bevel=0)]+[lathe([(r-.004, z-.018), (r+.010, z-.018), (r+.010, z+.018), (r-.004, z+.018)], color="iron", sides=12, bevel=0, kind="metal") for r, z in ((.152, .07), (.152, .33))], "barrel"), (.60, -.62, 0)))
    b += [aim(cyl(.052, .46, color=c, sides=10, bevel=.01), (x, .02, z), (0, -1, .08)) for x, z, c in ((-.40, .60, "7a4fb0"), (-.28, .60, "d8a13a"), (-.34, .69, "2f8f86"))]          # rolls of cloth on the counter
    # the sign: a coin as large as a cartwheel on a pole over the roof, so it says from far above that gold comes in here
    b.append(beam((.0, .47, 1.35), (.0, .47, 1.86), .06, rings=False, seed=6)); at = V((0, .42, 1.96)); d = V((0, -math.sin(rad(58)), math.cos(rad(58))))
    b.append(place(lathe([(0, -.03), (.21, -.03), (.25, -.018), (.25, .018), (.215, .034), (.20, .022), (0, .022)], color="f2bd3a", sides=20, bevel=0, kind="metal"), tuple(at), (58, 0, 0))); b.append(place(star(.155, .055, .02, color="fff0b8"), tuple(at+d*.024), (148, 0, 0)))
    b += [place(lantern(1.15), (x, -.50, .95)) for x in (-.62, .62)]
    # small flags on a line from the pole to both ends of the roof
    f = MB()
    for s in (-1, 1):
        p0, p1 = V((0, .46, 1.72)), V((.74*s, .43, 1.46)); b.append(rope(tuple(p0), tuple(p1), .05, .009, 5))
        for i in range(3): t = (i+.6)/3.3; p = p0.lerp(p1, t)-UP*.05*4*t*(1-t); u = (p1-p0).normalized()*.055; c = ("d8402f", CREAM, BLUE)[i]; [f.face((p-u, p+u, p-UP*.13), mul(c, k), (0, o, 0)) for k, o in ((1.0, -1), (.7, 1))]
    b.append(f.obj()); return [o for o in b if o]
if __name__ == "__main__":
    reset(); join(market(), "market"); shade_scene(reach=.6, ao=.42)
    if "--shots" in sys.argv: shot("w_market", (0, 0, .8), 6.0, 0, 50, (640, 640)); shot("w_market_low", (0, 0, .8), 6.0, 28, 24, (640, 640))
    export("wonders", "market")
