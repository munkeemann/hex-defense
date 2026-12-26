"""python art/build.py rank.py   -> game/assets/towers/rank.glb: what every tower gains with its levels (scripts/rank.gd, shaders/built.gdshader). No two houses raise the same thing:
the Marshal a long swallowtail, the Thane an iron plate on chains, the Toll Keeper a ragged cloth on a crooked gallows, the Admiral a small sail, the Druid a crook hung with leaves and amber.
Pole_<house> (its foot at the origin), Drape_<house> (what the wind moves, its origin where it hangs), Fin_<house> (the light that crowns it), Lamp (a crook with a lantern, for towers without a light of their own)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
H = 1.62          # to where the cloth hangs
def foot(c="stone"): return [lathe([(.10, 0), (.105, .05), (.06, .10), (.036, .13)], color=c, sides=8)]
def sheet(q, nu, nv, paint_):
    """A cloth seen from both sides: q(i, j, y) = its points, paint_(i, j) = its colours, None = a hole."""
    mb = MB()
    for j in range(nv):
        for i in range(nu):
            c = paint_(i, j)
            if c: [mb.face((q(i, j, .007*g), q(i+1, j, .007*g), q(i+1, j+1, .007*g), q(i, j+1, .007*g)), c, (0, g, 0)) for g in (1, -1)]
    return mb.obj()
def standard():
    reset(); F, D, z = {}, {}, H+.20
    # ---- the Marshal: a straight lance, a long narrow cloth that ends in two tails
    p = foot()+[cyl(.030, H+.10, (0, 0, .08), "wood", sides=6, bevel=0), lathe([(.045, 0), (.052, .035), (.04, .07)], (0, 0, H*.42), "gold", 6, bevel=0), lathe([(.04, 0), (.055, .03), (.03, .09)], (0, 0, H+.12), "gold", 6, bevel=0), aim(lathe([(0, -.29), (.04, -.26), (.02, -.22), (.02, .22), (.04, .26), (0, .29)], color="gold", sides=6, bevel=0), (0, .045, H), (1, 0, 0))]; join(p, "Pole_marshal")
    X = [-1, -.82, -.4, 0, .4, .82, 1]; W, L = .22, 1.30
    def q(i, j, y): t = j/9; x = X[i]; return V((x*W*(1+.12*t), .055+.022*math.sin(i*1.9+.4)*(.3+t)+y, H-.015-L*t*(1-.42*(1-abs(x)) if j == 9 else 1-.10*(1-abs(x))*(j == 8))))
    d = [sheet(q, 6, 9, lambda i, j: mul("gold" if i in (0, 5) or j == 8 else "royal", (1.15, 1.0, 1.15, 1.02, 1.18, .98)[i]))]
    for g in (1, -1): e = star(.13, .06, .016, R2=.085); place(e, (0, 0, 0), (0, 0, 0 if g > 0 else 180)); d.append(place(e, (0, .055+.045*g, H-.36)))
    D["marshal"] = d, (0, .055, H); F["marshal"] = [ball(.075, (0, 0, z+.05), "gold", detail=2), place(star(.21, .07, .035, R2=.12), (0, 0, z+.19))]
    # ---- the Thane: a thick post bound with copper, an iron plate with a red field and rivets, on two chains
    p = foot()+[cbox((.10, .10, H+.12), (0, 0, .06), "wood_dark", ch=.02)]+[cbox((.125, .125, .06), (0, 0, z_), "gold", ch=.01) for z_ in (.30, .80, H-.02)]+[cbox((.74, .08, .09), (0, .02, H+.05), "wood_dark", ch=.02)]+[cbox((.05, .10, .12), (s*.36, .02, H+.035), "gold", ch=.01) for s in (-1, 1)]; join(p, "Pole_thane")
    out = lambda k: [(-.29*k, -.30*k), (-.10*k, -.44*k), (.10*k, -.44*k), (.29*k, -.30*k), (.29*k, .26*k), (.20*k, .34*k), (-.20*k, .34*k), (-.29*k, .26*k)]; c = V((0, .10, H-.46))
    d = [cprism(out(1.0), .05, c, "iron", ch=.012), cprism(out(.86), .064, c, "gold", ch=0), cprism(out(.76), .078, c, "royal", ch=0)]+[tube([(s*.17, .06, H+.06), (s*.17, .10, H-.13)], [.022, .022], "iron", 5) for s in (-1, 1)]
    for g in (1, -1): d += [cbox((.09, .03, .30), c+V((0, .045*g, -.20)), "gold", ch=.006), cbox((.27, .04, .13), c+V((0, .048*g, .04)), "gold", ch=.012)]          # the hammer of the dwarves
    D["thane"] = d, (0, .06, H+.06); F["thane"] = [lathe([(.03, 0), (.12, .06), (.14, .13), (.11, .12), (0, .08)], (0, 0, z-.02), "iron", 8, bevel=0), lathe([(.07, 0), (.10, .07), (.06, .19), (0, .34)], (0, 0, z+.06), "gold", 7, bevel=0, kind="glow_fire")]
    # ---- the Toll Keeper: a crooked gallows, a torn cloth from its one arm, a cold flame in a cage
    p = foot()+[tube([(0, 0, .06), (.05, 0, .5), (-.03, 0, 1.0), (.02, 0, H-.05), (-.02, 0, H+.18)], [.046, .040, .038, .034, .026], "wood_dark", 6), tube([(.0, .03, H+.03), (.26, .05, H+.07), (.52, .05, H+.0)], [.030, .026, .012], "wood_dark", 5), tube([(-.01, .02, H-.32), (.20, .04, H+.04)], [.018, .018], "wood_dark", 4)]; join(p, "Pole_tollkeeper")
    ends = (.66, .98, .74, 1.12, .84, .58)
    def q(i, j, y): u = i/5; t = j/6; return V((.05+.44*u+.03*math.sin(j*1.7), .055+.03*math.sin(i*2.1+j*.5)*(.3+t)+y, H+.03-.03*u-t*ends[i]*(1+(.05 if j == 6 else 0))))
    d = [sheet(q, 5, 6, lambda i, j: None if (i, j) in ((1, 3), (3, 4), (0, 5), (4, 5)) else mul("6b4a96", (1.25, .95, 1.2, .9, 1.1)[i]*(1.0-.05*j)))]+[place(torus(.035, .010, color="gold", rot=(90, 0, 0), seg=7, sides=4, kind="vc"), (x, .055, H+.05)) for x in (.10, .27, .44)]; D["tollkeeper"] = d, (.27, .055, H+.04)
    F["tollkeeper"] = [lathe([(.03, 0), (.075, .05), (.075, .19), (.02, .27), (0, .34)], (0, 0, z), "purple", 6, bevel=0, kind="glow_magic")]+[tube([(.10*math.cos(a), .10*math.sin(a), z-.01), (.125*math.cos(a), .125*math.sin(a), z+.12), (.02*math.cos(a), .02*math.sin(a), z+.33)], [.014, .016, .008], "gold", 4) for a in (0, 1.571, 3.142, 4.712)]
    # ---- the Admiral: a mast with a slanting yard, a full three-cornered sail in stripes
    p = foot()+[cyl(.032, H+.16, (0, 0, .06), "wood", r2=.022, sides=6, bevel=0), tube([(-.34, .04, H-.44), (.05, .05, H-.02), (.36, .05, H+.40)], [.014, .024, .012], "wood", 5)]+[torus(.045, .016, (0, 0, z_), "gold", seg=8, sides=4, kind="vc") for z_ in (.55, H-.06)]; join(p, "Pole_admiral")
    A, B, C = V((-.32, .05, H-.45)), V((.35, .05, H+.37)), V((.36, .05, H-1.02))
    def q(i, j, y): u, t = i/6, j/5; e = A.lerp(B, u); f = A.lerp(C, u); r = e.lerp(f, t); return r+V((0, .16*math.sin(math.pi*min(1, u*1.02))*math.sin(math.pi*(.12+.76*t))+y, 0))
    D["admiral"] = [sheet(q, 6, 5, lambda i, j: mul("royal" if j % 2 == 0 else "f3ead4", 1.05-.04*(i % 2)))], (.0, .05, H+.38)
    F["admiral"] = [ball(.10, (0, 0, z+.07), "snow", detail=2, kind="glow_white"), lathe([(.02, 0), (.075, .02), (.05, .06)], (0, 0, z-.05), "gold", 7, bevel=0)]
    # ---- the Druid: a living crook that bends over, strands of leaves with drops of amber under it
    N = [(0, 0, .02), (-.04, 0, .5), (.03, 0, 1.0), (-.03, 0, H-.1), (.02, .02, H+.18), (.18, .04, H+.32), (.36, .05, H+.27), (.44, .05, H+.12)]
    p = [tube(N, [.065, .050, .044, .040, .036, .032, .026, .014], "wood", 7)]+[tube([(0, 0, .10), (.12*math.cos(a), .12*math.sin(a), .0)], [.035, .012], "wood", 5) for a in (.4, 2.4, 4.4)]; lv = MB()
    for i in range(10): a = i*2.4; leaf(lv, V((.02*math.cos(a), .02*math.sin(a), .35+.13*i)), V((math.cos(a), math.sin(a), .3)).normalized(), V((math.cos(a), math.sin(a), .5)), .15, ("569a3d", "79b04a", "3f7a35")[i % 3])
    join(p+[lv.obj()], "Pole_druid"); d = []; lv = MB()
    for k, (x, zt, n) in enumerate(((.10, H+.27, 7), (.23, H+.31, 9), (.37, H+.26, 6))):
        for i in range(n):
            for s in (1, -1): leaf(lv, V((x, .05, zt-.045-.115*i)), V((s*.25, .9*(1 if i % 2 else -1), .3)).normalized(), V((s, .1, -.75)), .165, ("79b04a", "569a3d", "a4d056")[(i+k) % 3])
        d.append(tube([(x, .05, zt), (x, .05, zt-.115*n)], [.009, .007], "wood", 4)); e = zt-.115*n-.05; d.append(lathe([(0, -.075), (.055, -.02), (.05, .03), (0, .085)], (x, .05, e), "f5a02a", 6, bevel=0))
        for i in (1, 4): d.append(ball(.050, (x+.03, .10, zt-.10-.115*i), "ffcf7a", (1, .7, 1), 1))
    D["druid"] = d+[lv.obj()], (.23, .05, H+.31); F["druid"] = [lathe([(0, -.13), (.085, -.05), (.09, .04), (.05, .12), (0, .17)], (.46, .05, H+.0), "gold", 7, bevel=0, kind="glow_window"), lathe([(.03, 0), (.075, .02), (.03, .07)], (.46, .05, H+.12), "wood_dark", 7, bevel=0)]
    for k, (l, at) in D.items(): pivot(join(l, "Drape_"+k), at)
    for k, l in F.items(): pivot(join(l, "Fin_"+k), (0, 0, z))
    lamp = [lathe([(.085, 0), (.09, .05), (.05, .09)], color="stone", sides=7), tube([(0, 0, .05), (0, 0, .78), (.03, 0, .92), (.13, 0, .97), (.21, 0, .92)], [.032, .026, .024, .02, .016], "wood_dark", 6), lathe([(.034, 0), (.034, .03)], (0, 0, .60), "gold", 6, bevel=0)]; l = lantern(1.55, frame="gold"); [l.data.materials.__setitem__(i, mat("vc")) for i, m in enumerate(l.data.materials) if m.name == "metal"]; lamp.append(place(l, (.21, 0, .93)))
    join(lamp, "Lamp")
    shade_all(ao=.18, ground=True); export("towers", "rank")
standard()
