"""Small things that bring life to the feet of cliffs and the corners of the land.   python art/build.py charm.py [--only=blossom_a,relic_*] [--shots]
Each lies along an edge like the stones under a wall: the wall is at y = +APO, the middle of the hexagon stays free. None of it can be clicked.
What is painted in magenta (no green at all) takes the accent colour of its region in the game (plant.gdshader, regions.gd), as light or dark as the magenta was."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from land import *
CHARM = {}
def charm(name, **k):
    def g(f): CHARM[name] = (f, dict(dict(ao=.40, reach=.25, soft=.6, ground=True), **k)); return f
    return g
def ink(v): return (v, 0.0, v)          # the accent colour, so light
def flower(m, x, y, z, s, R, n=5):
    ph = R.random()*6; w = z*1.7; v_ = R.uniform(.62, 1.0); k = m.v(x, y, z); tip = [m.v(x+math.cos(ph+math.pi*j/n)*s*(1 if j % 2 == 0 else .52), y+math.sin(ph+math.pi*j/n)*s*(1 if j % 2 == 0 else .52), z+(s*.22 if j % 2 == 0 else .0)) for j in range(2*n)]
    for j in range(2*n): m.f((k, tip[j], tip[(j+1) % (2*n)]), [ink(v_*.62), ink(v_), ink(v_)], sway=[w]*3)
    c = [m.v(x+math.cos(a)*s*.34, y+math.sin(a)*s*.34, z+s*.20) for a in (0, 2.1, 4.2)]; m.f(c, "ffd85a", sway=[w]*3)
def bush(x, y, r, h, seed, lo="24502c", hi="a9c656", spots=0.0, coded=False):
    """A round shrub: dark foot, light crown in soft lumps."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); off = Vector((seed*5.1, seed*2.3, seed*.7)); R = rng(seed)
    for v in bm.verts: v.co *= 1+.34*noise.noise(v.co*1.7+off)
    for v in bm.verts: v.co = Vector((v.co.x*r, v.co.y*r, (v.co.z*.62+.42)*h))
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.z for v in f.verts) < 0], context="FACES"); bm.normal_update(); ob = new_obj("bush", bm, lo); me = ob.data; la = me.color_attributes["Col"].data
    for p in me.polygons:
        spot = spots and p.normal.z > -.1 and R.random() < spots; j = R.uniform(-.10, .10)
        for l in p.loop_indices:
            q = me.vertices[me.loops[l].vertex_index].co; t = max(0, min(1, q.z/h*.75+p.normal.z*.30+j)); la[l].color = (*(ink(.25+.75*t) if coded or spot else mix(lo, hi, t*t*.35+t*.65)), 1)
    return place(ob, (x, y, -.02), (0, 0, 0))
def slabby(x, y, s, seed, rot, tilt, c="85705f", moss=.55):
    """A block that broke out of the wall: it leans, and moss lies on it."""
    R = rng(seed); w = [Vector((sx*s*.60*R.uniform(.75, 1.1), sy*s*.45*R.uniform(.75, 1.1), z*s*R.uniform(.85, 1.1))) for z in (-.35, 1) for sx in (-1, 1) for sy in (-1, 1)]
    up = Vector((0, 0, 1)); return place(hull(w, lambda c_, n_: mix("7f9440", "a9b95c", R.random()*.6) if n_.z > .72 and R.random() < moss else mix(c, "c4ab90", max(0, n_.z)*.55) if n_.z > .15 else dim(c, .18), s*.06), (x, y, -.02), (tilt[0], tilt[1], rot))
def under(m, R, spots, h=.20): [clump(m, x, y, k, h*R.uniform(.8, 1.2), R, spread=.10, w=.030, fine=True) for x, y, k in spots]
@charm("blossom_a")
def _():
    m = P(True); R = rng(71); at_ = []
    for cx, cy, n, sp in ((-.26, .54, 12, .20), (.22, .58, 11, .19), (.02, .26, 7, .18), (.44, .30, 5, .12), (-.48, .28, 4, .10)):
        for i in range(n):
            for _ in range(20):
                x, y = cx+R.gauss(0, sp*.7), cy+R.gauss(0, sp*.55)
                if y < APO-.05 and all((x-a)**2+(y-b)**2 > .0150 for a, b in at_): at_.append((x, y)); flower(m, x, y, R.uniform(.14, .30), R.uniform(.105, .150), R); break
    under(m, R, ((-.30, .50, 7), (-.12, .62, 6), (.18, .56, 7), (.32, .66, 5), (.04, .28, 5), (.42, .32, 4))); m.obj()
@charm("hedge_a")
def _():
    for q in ((-.36, .58, .26, .42, 3), (-.04, .60, .32, .56, 5), (.32, .58, .27, .44, 8), (.50, .40, .16, .24, 9)): bush(*q, spots=.10)
    m = P(True); R = rng(72); under(m, R, ((-.46, .40, 5), (.12, .38, 6), (.50, .32, 4))); m.obj()
@charm("fallen_a", soft=.3)
def _():
    slabby(-.22, .54, .54, 11, 14, (-16, 8)); slabby(.24, .58, .42, 12, -28, (-24, -10)); slabby(.44, .30, .24, 14, 40, (5, 12)); slabby(-.48, .26, .19, 15, 10, (0, 0), moss=.2)
    m = P(True); R = rng(73); under(m, R, ((-.02, .42, 6), (.34, .48, 5), (-.42, .44, 5)), .17); m.obj(); pebbles_ = M(); [stone(pebbles_, x, y, 0, r, R, "a59a8e", .6) for x, y, r in ((-.08, .26, .035), (.16, .28, .05), (.24, .20, .028))]; pebbles_.obj()
MARBLE = ("cfc3ae", "e6dcc8", "8d8072")
def drum(r, h, loc, rot=(0, 0, 0), seed=1):
    o = lathe([(r*.96, 0), (r, h*.06), (r*.97, h*.94), (r*.90, h)], (0, 0, 0), MARBLE[0], 10, bevel=.012); return fade(place(o, loc, rot), MARBLE[2], MARBLE[1])
@charm("relic_a", soft=.2)
def _():          # a broken column, its fallen drums
    fade(box((.44, .40, .10), (-.18, .56, .04), MARBLE[0], (0, 0, 8), bevel=.02), MARBLE[2], MARBLE[1]); drum(.145, .30, (-.18, .56, .09)); drum(.135, .24, (-.17, .555, .39), (5, 7, 0)); drum(.135, .26, (.24, .50, .12), (90, 0, 62)); drum(.12, .16, (.46, .34, .10), (90, 0, 20)); bush(-.36, .44, .13, .16, 21); bush(.10, .66, .15, .20, 22, spots=.12)
    m = P(True); R = rng(74); under(m, R, ((.06, .36, 6), (-.02, .48, 5), (.36, .62, 5))); m.obj()
@charm("relic_b", soft=.2)
def _():          # the stub of an old wall with half a window
    R = rng(75)
    for i, (x0, n) in enumerate(((-.40, 5), (-.40, 4), (-.37, 3), (-.40, 2), (-.38, 1))):
        for j in range(n): w = .155; fade(box((w*R.uniform(.90, 1.02), .17, .115), (x0+j*w+(i % 2)*.05, .60+R.uniform(-.012, .012), .06+i*.118), mix(MARBLE[0], "a59482", R.random()*.6), (0, 0, R.uniform(-3, 3)), bevel=.014), MARBLE[2], MARBLE[1], amount=.5)
    fade(box((.17, .15, .11), (.36, .40, .045), MARBLE[0], (0, 8, 34), bevel=.014), MARBLE[2], MARBLE[1]); fade(box((.14, .13, .10), (.18, .30, .04), MARBLE[0], (0, 0, -20), bevel=.014), MARBLE[2], MARBLE[1]); bush(-.44, .42, .14, .20, 23, spots=.14); bush(.34, .62, .17, .24, 24)
    m = P(True); under(m, R, ((-.14, .42, 6), (.10, .44, 5), (.46, .30, 4))); m.obj()
@charm("relic_c", soft=.2)
def _():          # three old standing stones, worn runes no longer to be read
    for x, y, r, h, s, t in ((-.30, .54, .13, .62, 31, (4, -6)), (.02, .62, .15, .80, 32, (-3, 3)), (.32, .52, .12, .48, 33, (6, 10))):
        R = rng(s); w = [Vector((sx*r*R.uniform(.8, 1.05)*(1 if z < .5 else .74), sy*r*.62*R.uniform(.8, 1.05)*(1 if z < .5 else .74), z*h*(1 if z < .5 else R.uniform(.86, 1.08)))) for z in (-.1, .45, 1) for sx in (-1, 1) for sy in (-1, 1)]; place(hull(w, lambda c_, n_: mix("7f9440", "a9b95c", .4) if n_.z > .7 else mix("8a8590", "ddd3cc", max(0, n_.z)*.6+R.random()*.16), .016), (x, y, 0), (*t, R.uniform(-14, 14)))
    m = P(True); R = rng(76); under(m, R, ((-.14, .46, 6), (.18, .46, 6), (-.42, .40, 4), (.44, .40, 4))); m.obj()
@charm("log_a", soft=.3)
def _():          # a fallen trunk under moss, with ferns
    R = rng(77); a, b = Vector((-.46, .50, .12)), Vector((.40, .62, .14)); o = tube([a, a.lerp(b, .35)+Vector((0, .01, .02)), a.lerp(b, .7), b], [.125, .12, .11, .10], "6a4a32", 8); la = o.data.color_attributes["Col"].data
    for p in o.data.polygons:
        for l in p.loop_indices: la[l].color = (*(mix("70883a", "a3b654", R.random()*.7) if p.normal.z > .45 else dim("7a5638", R.random()*.25)), 1)
    m = P(True); q = [m.v(a+Vector((-.004, math.cos(t)*.10, math.sin(t)*.10))) for t in [k*math.pi/4 for k in range(8)]]; m.f(q[::-1], "d8b98a"); fern(m, -.10, .32, .22, R); fern(m, .42, .40, .18, R, 6); [shroom(m, x, y, s, R, "c8643a") for x, y, s in ((.12, .40, .075), (.20, .36, .055), (.06, .34, .05))]; under(m, R, ((-.36, .34, 5), (.26, .70, 5))); m.obj()
@charm("thorn_a", soft=.3)
def _():          # brambles: dark bows with thorns, a few dull blossoms
    m = P(); R = rng(78)
    for i in range(11):
        x = -.48+.96*i/10+R.uniform(-.05, .05); y = .58+R.uniform(-.14, .10); d = Vector((R.uniform(-1, 1), R.uniform(-.5, .2), 0)).normalized(); L = R.uniform(.28, .46); h = R.uniform(.22, .44); p = [Vector((x, y, 0))+d*L*t+Vector((0, 0, h*4*t*(1-t)*.9+.02)) for t in (0, .25, .5, .75, 1)]; s = Vector((-d.y, d.x, 0)); w = (.024, .022, .018, .013, .004)
        rows = [(m.v(q+s*k), m.v(q+Vector((0, 0, k*1.6))), m.v(q-s*k)) for q, k in zip(p, w)]
        for A, B in zip(rows, rows[1:]): m.f((A[0], B[0], B[1], A[1]), ["4a3040", "5c3c4c", "7a566a", "644659"]); m.f((A[1], B[1], B[2], A[2]), ["644659", "7a566a", "3c2836", "332230"])
        for q in p[1:4]: e = s*R.choice((-1, 1)); m.f((m.v(q+d*.02), m.v(q+e*.07+Vector((0, 0, .05))), m.v(q-d*.02)), ["7a566a", "d6b9b0", "7a566a"]); m.f((m.v(q-d*.02), m.v(q+e*.07+Vector((0, 0, .05))), m.v(q+d*.02)), ["7a566a", "d6b9b0", "7a566a"])
        for t in (.3, .6): q = p[0].lerp(p[4], t)+Vector((0, 0, h*3.4*t*(1-t))); leaf(m, q.x, q.y, .13, .035, R.uniform(0, 6.28), .9, "2c4a30", "4a6a3a", "7f9450", z=q.z, fine=True, k=.2)
    for x, y, z in ((-.30, .48, .30), (-.05, .52, .36), (.22, .46, .30), (.40, .56, .26)): flower(m, x, y, z, .062, R)
    m.obj()
@charm("wood_d", ao=.5, reach=.55)
def _():          # two firs round a leafy tree whose crown has the colour of its region
    m = P(); fir(m, -.46, .30, 1.45, .38, 5, .2, 4); fir(m, .50, -.40, 1.30, .36, 6, .4, 4); m.obj(); o = tube([Vector((.02, .02, -.02)), Vector((.04, .02, .34)), Vector((-.02, .05, .72))], [.105, .070, .050], "6b4a34", 7); fade(o, "4a3224"); [tube([Vector((.02, .03, .48)), Vector((x, y, .82))], [.040, .022], "6b4a34", 5) for x, y in ((.28, .10), (-.24, -.12))]
    for q in ((.02, .06, .44, .62, 41, .74), (.34, .12, .28, .42, 42, .66), (-.30, -.10, .30, .44, 43, .62), (.06, -.26, .26, .36, 44, .58), (.02, .04, .30, .40, 45, 1.14)): b = bush(*q[:5], coded=True); place(b, (0, 0, q[5]))
# ---- what a building leaves on the ground beside it (board.gd, nature_in): the building is at y = +APO, outside that everything runs out ragged
def trodden(seed, spur, far=.12):
    """Bare earth, worn deepest at the wall; it runs out unevenly, spur = where it goes further (an angle), far = how much. As wide as the edge, so what lies beside the next edge joins on."""
    m = M(); R = rng(seed); n = 30; rows = []
    for k, z, c in ((1.0, -.012, "8c8a45"), (.88, .012, "9b8850"), (.64, .018, "ae8e5d"), (.30, .022, "bc9d6e")):
        r_ = []
        for i in range(n+1):
            a = math.pi*(1+i/n); d = 1-min(1, abs(a-spur)/.80); w = 1+(.07*math.sin(a*5+seed)+.05*math.sin(a*11+seed*2)+far*d*d*(3-2*d))*(1 if k > .5 else .5)
            r_.append(m.v(math.copysign(abs(math.cos(a))**.8, math.cos(a))*.60*k*min(w, 1.05), APO+.03-abs(math.sin(a))**.8*.40*k*w, z))
        rows.append((r_, c))
    for (o, co), (i_, ci) in zip(rows, rows[1:]): m.strip(i_, o, ci, co)
    m.f(rows[-1][0], "bf9f70"); return m
@charm("yard_a", soft=.2)
def _():          # only the earth, a few stones
    m = trodden(2, 5.2, .55); R = rng(83); [stone(m, x, y, .012, r, R, "a59a8e", .6) for x, y, r in ((-.30, .40, .046), (-.21, .34, .030), (.10, .22, .034), (.36, .58, .040), (.02, .60, .028))]; m.obj()
@charm("yard_b", soft=.2)
def _():          # stakes with a rope between them, a few crates, stones that were left over
    m = trodden(4, 4.35); R = rng(81); [stone(m, x, y, .012, r, R, "a59a8e", .6) for x, y, r in ((.16, .44, .050), (.27, .50, .034), (-.10, .30, .026), (.06, .56, .030), (-.24, .56, .030))]; m.obj()
    P_ = [(-.44, .60, .36, 5, -4), (-.34, .34, .33, -6, 5), (-.10, .16, .35, 4, 7)]
    for x, y, h, a, b in P_: fade(place(tube([(0, 0, -.05), (0, 0, h*.86), (0, 0, h)], [.030, .026, .004], "8a6240", 6), (x, y, 0), (a, b, 0)), "5a3f2c", "c49a68")
    T = [Vector((x+math.sin(math.radians(b))*h*.7, y-math.sin(math.radians(a))*h*.7, h*.70)) for x, y, h, a, b in P_]
    for p, q in zip(T, T[1:]): tube([p, p.lerp(q, .5)-Vector((0, 0, .055)), q], .011, "d9bd86", 5)
    for x, y, z, s, rot in ((.40, .56, 0, .21, 12), (.24, .62, 0, .16, -18), (.385, .57, .21, .14, 40)):
        fade(box((s, s, s), (x, y, z+s/2), "a87a4a", (0, 0, rot), bevel=0), "6d4a30", "d2a56c"); [fade(box((s*1.10, s*1.10, s*.15), (x, y, z+s*q), "7a5434", (0, 0, rot), bevel=0), "5a3c28", "9a7046") for q in (.10, .92)]
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), ["*"]); only = [k for k in CHARM if any(k == o or (o.endswith("*") and k.startswith(o[:-1])) for o in only)]
    for n in only:
        reset(); f, k = CHARM[n]; f(); finish_land(n, **k)
        if "--shots" in sys.argv: shot("charm_"+n, (0, .3, .3), 3.4, 20, 40, (420, 420))
