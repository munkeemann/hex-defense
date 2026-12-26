"""Four green towers of the Druid: Thorn Hedge, Burr Thistle, Bough Bow, Owl Hollow; and the burr that flies.
    python art/build.py sw17.py [--only=owl_hollow] [--see=1,3,f.2]          python art/build.py trim_a.py --only=owl_hollow --check"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from green import *
def flag(at, par, T=4.0, ang=20, h=.75, c=MOSS):
    """The Druid's small green ribbon on a hazel stick."""
    at = V(at); pn, kp = pennant(at+UP*(h-.08), .40, .13, 3, par, T=T, c=c, trim="gold", ang=ang); pole = join([tube([at-UP*.05, at+V((.02, 0, h*.5)), at+UP*h], [.026, .020, .014], lit(BARKL), 5), ball(.030, at+UP*(h+.02), "a8713a", (1, 1, 1.2), 1), cone(.034, .03, at+UP*(h+.03), BARKD, 6, bevel=0)], "Pole"); parent(pole, par); return kp
# ================================================================ 1 the Thorn Hedge
HL = [(-2.16, 1.26, 0), (-1.5, .87, 0), (-.75, .43, 0), (0, 0, 0), (.75, -.43, 0), (1.5, -.87, 0), (2.12, -1.24, 0)]
def thorn(p, d, l=.24, r=.036, c="f3e3bd", bend=.25):
    p, d = V(p), V(d).normalized(); return tube([p-d*.04, p+d*l*.55, p+d*l+UP*l*bend], [r, r*.62, .002], lambda q, n: mix("a5703f", c, min(1, (q-p).length/l*1.6)), 5)
def hedge_at(u, a, k=1.0):
    """A point on the hedge: u along it 0 to 1, a = degrees round (0 = north side low, 90 = its top)."""
    L = line(HL, 40); i = min(39, int(u*40)); p = L[i].lerp(L[i+1], u*40-i); d = (L[i+1]-L[i]).normalized(); s = V((-d.y, d.x, 0)); w = .62+.13*math.cos(u*P2*3+math.pi)-.10*(abs(u-.5)*2)**6; h = .92+.10*math.cos(u*P2*3+math.pi)-.28*(abs(u-.5)*2)**5; a = math.radians(a); o = s*math.cos(a)*w*k+UP*(max(0, math.sin(a))**.8*h*k+.06); return p+o, (s*math.cos(a)+UP*math.sin(a)).normalized()
def thorn_hedge():
    S = "thorn_hedge"; foot = join(floor(S, near_line(HL, .55, .90), .11, 5, 40, 8, 2, 5, 2), "Foot"); mb = MB(); N, M = 28, 10
    g = lambda i, j: hedge_at(min(1, max(0, i/N)), 180*j/M, .84+.09*noise.noise(V((i*.55, j*.8, 3))))[0]          # the dark heart of it
    for i in range(N):
        for j in range(M): q = (g(i, j), g(i+1, j), g(i+1, j+1), g(i, j+1)); mb.face(q, [mix("1c3a22", "33632f", x.z) for x in q], hedge_at((i+.5)/N, 180*(j+.5)/M)[1])
    for e in (0, N): mb.face([g(e, j) for j in range(M+1)], "1c3a22", V(HL[0])-V(HL[-1]) if e == 0 else V(HL[-1])-V(HL[0]))
    B = [mb.obj()]; R = random.Random(8); lv = MB()
    for i in range(460):          # leaves in shingles, brightest along the top
        u = (i+.5)/460; a = (i*137.5) % 176+2; p, n = hedge_at(u, a, .93+R.uniform(-.05, .08)); d = V((R.uniform(-.6, .6), R.uniform(-.6, .6), -1 if 25 < a < 155 else -.5)); d = d-n*d.dot(n); d = d if d.length > .2 else V((1, 0, 0)); z = math.sin(math.radians(a)); leaf(lv, p, (n+V((R.uniform(-.2, .2), R.uniform(-.2, .2), .25))).normalized(), d, .162*R.uniform(.8, 1.25), tone(mul(R.choice(("2f6a36", "3f7f3a", "28583a", "568f40", "4b7a30")), .72+.55*z), .07, .5, R))
    B.append(lv.obj()); base = empty("Base")
    for k in range(9):          # old canes weave in and out of it
        u = .04+.105*k; s = 1 if k % 2 else -1; P = [hedge_at(u+.0, 90-s*84, 1.0)[0], hedge_at(u+.035, 90-s*45, 1.09)[0], hedge_at(u+.06, 90, 1.12)[0], hedge_at(u+.09, 90+s*40, 1.08)[0], hedge_at(min(1, u+.11), 90+s*82, .95)[0]]; B.append(bark(P, [.055, .050, .042, .034, .020], 6, 14, k, .2, ("5c1f1a", "9c3a2a", "d9774a"), .10, ends=(False, False)))
        L = line(P, 14); B += [thorn(L[j], (L[j]-hedge_at(u+.055, 90, .4)[0])+V((0, 0, .1)), .23) for j in (3, 6, 8, 11)]
    for s in (0, 1): B += [bark([hedge_at(s, 90, .15)[0]-UP*.1, hedge_at(s*.97+.015, 60+60*s, .75)[0]], [.13, .06], 8, 6, s+3, .4)]
    B += [thorn(*hedge_at(R.random(), R.uniform(8, 172), .98), l=R.uniform(.20, .30)) for _ in range(46)]
    B += [ball(.036, hedge_at(u+dx, a, 1.04)[0], lambda p, n: mul("cf2f2a", 1.35 if n.z > .6 else .9), detail=1) for u, a in ((.12, 62), (.30, 120), (.44, 70), (.63, 108), (.80, 58), (.92, 112)) for dx in (0, .014, -.012)]
    for i in range(9): B += rose(*hedge_at(.07+.108*i, 90+(34 if i % 2 else -30), 1.10), .17+.02*(i % 3), ("ffd9a0", "ff9a3c", "ffc061")[i % 3])          # wild roses of amber: a sweet hedge that cuts
    body_ = join(B, "Hedge"); parent(body_, base); empty("Muzzle", (0, 0, .7), base); T = 4.0; tw = []
    for n_, s in (("TwigsL", 1), ("TwigsR", -1)):          # the canes that whip out
        X = []
        for u in (.10, .24, .38, .52, .66, .80, .92): p, n = hedge_at(u, 90-s*48, .9); q, m = hedge_at(u+.025*s, 90-s*32, 1.28); P = [p, p+(q-p)*.6+UP*.10, q+UP*.10, q+m*.16-UP*.02]; X += [tube(P, [.040, .034, .026, .010], lit("8a5a34"), 6)]+[thorn(P[i], m*.6+V((0, 0, (-1)**i*.7)), .19, .030) for i in (1, 2)]
        o = pivot(join(X, n_), (0, 0, .25)); parent(o, base); tw.append((o, s))
    kp = flag((-2.02, 1.52, .05), base, T, 150, 1.0); L = []; lv = MB()
    for i in range(150): u = (i+.5)/150; p, n = hedge_at(u, 90+R.uniform(-62, 62), 1.10); leaf(lv, p, n, V((R.uniform(-1, 1), R.uniform(-1, 1), -.7)), .155, tone(R.choice(("6aa345", "4f8f3c", "86b84e")), .08, .5, R))
    L = [lv.obj()]+[ball(.040, hedge_at(u+dx, a, 1.13)[0], lambda p, n: mul("d8342c", 1.35 if n.z > .6 else .9), detail=1) for u, a in ((.18, 118), (.37, 60), (.55, 122), (.72, 64), (.86, 116)) for dx in (0, .015, -.014, .004)]; l2 = join(L, "Lv2"); parent(l2, base); L = []
    for k in range(11): u = .05+.09*k; p, n = hedge_at(u, 90+14*(-1)**k, .95); q = p+V((.10*math.cos(k*2), .10*math.sin(k*2), .50+.12*(k % 3))); L += [tube([p, p.lerp(q, .6)+V((.03, .02, 0)), q], [.050, .036, .003], lambda x, n: mix("8a5a34", "f6e3b0", min(1, max(0, (x.z-1.05)*2.2))), 6)]+[thorn(p.lerp(q, .5), polar(1, k*130, .5), .17, .028)]
    l3 = join(L, "Lv3"); parent(l3, base); F = .5
    idle = {**kp, body_: {"scale": [(T*i/8, (1, 1, 1+.012*math.sin(P2*i/8))) for i in range(9)]}, **{o: {"rot": [(T*i/8, (1.5*math.sin(P2*i/8+s), 1.5*math.cos(P2*i/8), 0)) for i in range(9)]} for o, s in tw}}
    ax = V((.866, -.5, 0)); fire = {body_: {"scale": soft([(0, 1), (.10, (.985, .97, 1.03)), (.17, (1.03, 1.05, .95)), (.30, 1), (F, 1)], F)}, **{o: {"rot": soft([(0, (0, 0, 0)), (.09, tuple(ax*(10*s))), (.17, tuple(ax*(-24*s))), (.28, tuple(ax*(-8*s))), (F, (0, 0, 0))], F), "scale": soft([(0, 1), (.17, (1.10, 1.10, 1.0)), (F, 1)], F)} for o, s in tw}}
    built(S, idle, fire, F, T)
def rose(p, n, r=.13, c="f08fae"):
    p, n = V(p), V(n).normalized(); s = n.cross(V((.3, .2, 1))).normalized(); u = s.cross(n); mb = MB()
    for i in range(5): a = P2*i/5; d, t = s*math.cos(a)+u*math.sin(a), u*math.cos(a)-s*math.sin(a); mb.face((p+n*.01, p+d*r*.6+t*r*.52+n*r*.16, p+d*r*1.05+t*r*.25+n*r*.32, p+d*r*.96+n*r*.24, p+d*r*1.05-t*r*.25+n*r*.32, p+d*r*.6-t*r*.52+n*r*.16), ["fff0e4", c, mul(c, 1.1), mul(c, .92), mul(c, 1.1), c], n)
    return [mb.obj(), ball(r*.24, p+n*r*.10, "f2c23a", (1, 1, .7), 1)]
def thorn_hedge_trim(T):
    m = {}; R = random.Random(3); m["A1"] = [thorn(*hedge_at(.04+.92*i/21, 90+(62 if i % 2 else -62)+R.uniform(-12, 12), 1.0), l=.46, r=.050, c="fff2cc", bend=.12) for i in range(22)]
    m["B1"] = []
    for i in range(12): p, n = hedge_at(.07+.86*i/11, 90+(44 if i % 2 else -44), 1.02); s = V((n.x, n.y, 0)).normalized(); m["B1"].append(tube([p-n*.05, p+n*.20, p+n*.30+UP*.10, p+n*.20+UP*.22-s*.02, p+n*.10+UP*.18], [.045, .042, .032, .020, .004], lambda q, k: mix("a34a2a", "f0c890", max(0, min(1, k.z))), 6))
    for u, c in ((.27, "b5483a"), (.58, "d9c08a"), (.83, "5a78a8")): p, n = hedge_at(u, 40, 1.22); mb = MB(); s = V((.866, -.5, 0)); [mb.face((p, p+s*.20, p+s*.17-UP*.20, p+s*.10-UP*.12, p+s*.03-UP*.24), [c, c, mul(c, .7), mul(c, .8), mul(c, .7)], n*o) for o in (1, -1)]; m["B1"].append(mb.obj())
    m["A2"] = [aim(lathe([(.075, 0), (.052, .16), (.028, .34), (0, .52)], color=lambda p, n: mul("59606e", 1.5 if n.z > .1 else .95), sides=5, bevel=0, kind="metal"), hedge_at(.05+.9*i/17, 4 if i % 2 else 176, .92)[0]+UP*.06, hedge_at(.05+.9*i/17, 26 if i % 2 else 154)[1]) for i in range(18)]
    q = hedge_at(.42, 90, 1.08)[0]; nest = [torus(.17-.012*i, .032, q+UP*(.02+.045*i), ("a77b48", "7e5832", "c39a62")[i], seg=13, sides=5, kind="vc") for i in range(3)]+[cyl(.15, .03, q, "6b4a2a", sides=9, bevel=0)]
    for s in (1, -1):
        b = q+V((s*.075, 0, .15)); nest += [ball(.095, b, lambda p, n: mul("9a6237", 1.15) if n.z > 0 else col("e8cda0"), (.85, 1.15, .95), 2), ball(.062, b+V((0, .07, .085)), "a86d3e", detail=2), aim(cone(.018, .07, (0, 0, 0), "3a2c20", 4, bevel=0), b+V((0, .125, .085)), (0, 1, .1)), prism([(-.02, 0), (.02, 0), (.025, .16), (-.025, .16)], .018, b-V((0, .09, -.01)), "7a4a28", (40, 0, 0), 0)]+[ball(.011, b+V((o*.038, .108, .105)), "17120e", detail=1) for o in (1, -1)]
    m["B2"] = nest; m["A3"] = []
    for i in range(20): p, n = hedge_at(.05+.047*i, 90+(-1)**i*(20+(i*29) % 48), 1.12); m["A3"] += rose(p, n, .125+.02*(i % 3), ("f08fae", "f7b6c8", "e8688f")[i % 3])
    m["B3"] = []
    for e, s in ((V((-2.2, 1.28, .25)), -1), (V((2.2, -1.28, .25)), 1)):
        for a in (-52, -10, 34): b = (150 if s < 0 else -30)+a; P = [e*1.0-V((0, 0, .1)), e+polar(.22, b, .20), e+polar(.36, b+14, -.06), e+polar(.44, b+38, -.17)]; m["B3"] += [tube(P, [.042, .036, .028, .010], lit("6d8a3a"), 6)]+[thorn(x, polar(1, b+90*(-1)**j, .6), .12, .022) for j, x in enumerate(line(P, 6)[1:6])]
    return m
# ================================================================ 2 the Burr Thistle
def hook(p, d, l=.26, c=("7a3a24", "e9b27a"), r=.026):
    """A stiff hair with a hook at its tip."""
    p, d = V(p), V(d).normalized(); s = (-UP-d*(-UP).dot(d)); s = s.normalized() if s.length > .1 else V((1, 0, 0)); return tube([p, p+d*l*.62, p+d*l*.94-s*l*.05, p+d*l+s*l*.12, p+d*l*.86+s*l*.22], [r, r*.75, r*.6, r*.45, .002], lambda q, n: mix(c[0], c[1], min(1, (q-p).length/l)), 5)
BP = [(0, 0, .10), (0, 0, .28), (0, 0, .60), (0, 0, .95), (0, 0, 1.18)]; BR = [(0, .34), (.17, .60), (.48, .72), (.80, .55), (1, .34)]
def ball_at(z, a, k=1.0): u = (z-.10)/1.08; r = float(smooth(BR, u)[0])*k; n = V((math.cos(math.radians(a)), math.sin(math.radians(a)), (z-.58)*1.35)).normalized(); return V((math.cos(math.radians(a))*r, math.sin(math.radians(a))*r, z)), n
def blade_leaf(p, a, l=.75, w=.26, c=("8fae6e", "b9cf90"), h=.16, seed=1, gold=False):
    """A long jagged thistle leaf that arches outward, a pale rib, a spine on every tooth."""
    d = polar(1, a); s = V((-d.y, d.x, 0)); p = V(p); K = 7; mb = MB(); M = [p+d*l*k/K+UP*(h*math.sin(math.pi*.80*(k/K)**.8)) for k in range(K+1)]; W = (.35, .85, 1, .92, .78, .56, .32, 0)
    for k in range(K):
        for o in (1, -1): a_, b_ = M[k]+s*o*w*W[k]*.55, M[k+1]+s*o*w*W[k+1]*.55; t = M[k]+(M[k+1]-M[k])*.65+s*o*w*(W[k]*.6+.5)*1.0+UP*.025; mb.face((M[k], a_, t, b_, M[k+1]), [mul(c[0], 1.15), mul(c[0], .82), "f2ddb0" if not gold else GOLD, mul(c[0], .85), c[1]], UP); mb.face((M[k], a_, t, b_, M[k+1]), mul(c[0], .5), -UP)
    return [mb.obj(), tube([m+UP*.012 for m in M], [.026-.002*i for i in range(K)]+[.004], lit("d9e2b0"), 4)]
def crown_(r, z, h, n=150, c=("7c2f96", "c34fb0", "f09ad0"), spread=.42, seed=2, k0=0.0):
    R = random.Random(seed); mb = MB()
    for i in range(n):
        q = math.sqrt(k0+(1-k0)*(i+.5)/n); a = i*2.39996; o = V((math.cos(a), math.sin(a), 0)); p = o*r*q+UP*z; t = p+o*spread*h*q*q+UP*h*(1-.30*q*q)*R.uniform(.85, 1.08); s = V((-o.y, o.x, 0))*.030; m = p.lerp(t, .6)+o*.02; cc = mix(c[1], c[2], R.random()*.7)
        for e in (1, -1): mb.face((p-s*.6, p+s*.6, m+s, m-s), [c[0], c[0], cc, cc], o*e+UP*.1); mb.face((m-s, m+s, t), [cc, cc, mix(cc, "ffe0f2", .5)], o*e+UP*.1)
    return [mb.obj(), lathe([(r*.97, z-.02), (r*1.0, z+h*.40), (0, z+h*.52)], (0, 0, 0), lambda p, n: mix(c[0], c[1], .4), 12, bevel=0)]
def burr_ball(r=.2, n=30, c=("7d9a4e", "8a3f28")):
    L = [ball(r*.62, (0, 0, 0), lambda p, k: mul(c[0], 1.15 if k.z > .3 else .85), detail=2)]
    for i in range(n): z = 1-2*(i+.5)/n; a = i*2.39996; k = math.sqrt(1-z*z); d = V((math.cos(a)*k, math.sin(a)*k, z)); L.append(hook(d*r*.55, d, r*.62, (c[0], "e8a468"), r*.075))
    return L
def burr_thistle():
    S = "burr_thistle"; shapes.CELLS.setdefault(S, [(0, 0)]); L = [bed(S, .09, lambda x, y: max(0, 1-math.hypot(x, y)*.55), .15, (EARTH, MOSS, MOSSL), 4, rough=.06), fallen(spots(S, 9, .15, 3), 3, h=lambda x, y: .05), tuft((.62, .60, .02), .18, 6, seed=2), tuft((-.70, -.42, .02), .2, 7, seed=5), pebble((.30, -.76, .02), .07, "8d8f86", 3)]
    for i in range(6): L += blade_leaf(polar(.30, 60*i, .10), 60*i, .60, .30, ("5f9440", "a9cc6a"), seed=i)
    foot = join(L, "Foot"); base = join([lathe([(.30, 0), (.22, .12), (.26, .24)], (0, 0, 0), lit("6f8a4a"), 9, bevel=0)], "Base"); head = empty("Head", (0, 0, 0), base); R = random.Random(6)
    G = lambda u, a, i, k: (mul(mix("3f6a34", "93b85a", (0, .55, .2, .8, .35)[(i*2+k*3) % 5]), 1.0), False)
    B = [worm(BP, BR, "35582e", 14, 10, up=(0, 1, 0)), scales(BP[::-1], [(1-u, r) for u, r in BR][::-1], G, 16, 9, lift=.13, up=(0, 1, 0))]
    for i in range(62):
        z = .26+.80*((i+.5)/62); a = i*137.5; p, n = ball_at(z, a, 1.03)
        if not (abs((a % 360)-90) < 22 and z > .75): B.append(hook(p, n+V((0, 0, .12)), .25*R.uniform(.85, 1.15)))
    B += crown_(.40, 1.14, .52, c=("8a2f9e", "cf54bb", "ffa6dc")); b = join(B, "Ball"); parent(b, head); pn = None
    st = V((0, .46, .92)); f = join([tube([st, st+V((0, .16, .16)), st+V((0, .25, .10))], [.050, .040, .030], lit("7d9a4e"), 6)]+put(burr_ball(.17), st+V((0, .33, .06))), "Flicker"); pivot(f, st); parent(f, b); empty("Muzzle", (0, .82, 1.02), head)
    kp = flag(polar(.70, 215, .05), base, 4.0, 200, .80); L = []
    for i in range(6): L += blade_leaf(polar(.24, 60*i+30, .14), 60*i+30, .52, .26, ("7da05e", "a8c27e"), .30, i)
    l2 = join(L, "Lv2"); parent(l2, base); l3 = join(crown_(.44, 1.18, .74, 90, ("a03aa0", "e070c4", "ffc4e6"), .62, 5, .35)+[torus(.46, .030, (0, 0, 1.16), "gold", seg=16, sides=5)]+[aim(cone(.05, .16, (0, 0, 0), "gold", 4, bevel=0, kind="metal"), polar(.48, 30*i, 1.15), polar(1, 30*i, .55)) for i in range(12)], "Lv3"); parent(l3, b); F = .55
    idle = {**kp, b: {"scale": [(4*i/8, (1+.010*math.sin(P2*i/8), 1+.010*math.sin(P2*i/8), 1-.012*math.sin(P2*i/8))) for i in range(9)]}, f: {"rot": [(4*i/8, (4*math.sin(P2*i/8), 0, 5*math.cos(P2*i/8))) for i in range(9)]}}
    fire = {b: {"scale": soft([(0, 1), (.09, (1.05, 1.05, .90)), (.16, (.96, .96, 1.08)), (.28, (1.02, 1.02, .98)), (F, 1)], F)}, f: {"rot": soft([(0, (0, 0, 0)), (.10, (34, 0, 0)), (.17, (-50, 0, 0)), (.30, (-10, 0, 0)), (F, (0, 0, 0))], F), "scale": soft([(0, 1), (.16, 1.08), (.18, (.45, .45, .45)), (.40, (.75, .75, .75)), (F, 1)], F)}}
    built(S, idle, fire, F, 4.0)
def proj_burr(): reset(); join(burr_ball(.15, 22), "Burr"); shade_scene(ao=.3, reach=.2, ground=False); export("towers", "proj_burr")
def burr_thistle_trim(T):
    m = {}; m["HA1"] = [hook(*ball_at(.30+.40*(i % 3)/2.0, 20*i+(i % 3)*7, 1.03), l=.40, c=("a02c1c", "ffc48a"), r=.036) for i in range(18) if not 60 < (20*i) % 360 < 120]
    m["HB1"] = []
    for s in (1, -1): P = [V((s*.22, -.10, 1.20)), V((s*.42, -.16, 1.72)), V((s*.62, -.08, 2.02)), V((s*.72, .06, 1.98))]; m["HB1"] += [tube(P, [.040, .034, .026, .020], lit("8fae5a"), 6)]+put(burr_ball(.15, 22), P[-1]+V((s*.04, .08, -.06)))
    q = V((-.60, .42, .05)); m["A2"] = [tube([q, q+UP*.20], [.05, .06], lit("6f8a4a"), 6)]+put([worm([(0, 0, 0), (0, 0, .12), (0, 0, .28), (0, 0, .36)], [.08, .16, .15, .07], "35582e", 10, 6, up=(0, 1, 0)), scales([(0, 0, .36), (0, 0, .28), (0, 0, .12), (0, 0, 0)], [.07, .15, .16, .08], lambda u, a, i, k: (mix("3f6a34", "93b85a", ((i+k*2) % 4)/3), False), 10, 6, lift=.14, up=(0, 1, 0))]+[hook(polar(.14, 40*i, .10+.05*(i % 3)), polar(1, 40*i, .2), .13, r=.018) for i in range(9)]+crown_(.09, .34, .20, 34, seed=4), q+UP*.18)
    R = random.Random(9); mb = MB(); c = V((.30, -.34, 1.42))
    for i in range(70): z = 1-1.4*(i+.5)/70; a = i*2.39996; k = math.sqrt(max(0, 1-z*z)); d = V((math.cos(a)*k, math.sin(a)*k, z)); t = c+d*.27*R.uniform(.9, 1.1); s = d.cross(UP).normalized()*.022 if abs(d.z) < .95 else V((.022, 0, 0)); [mb.face((c+d*.05, t-s, t+d*.03, t+s), ["d9d2c2", "ffffff", "ffffff", "ffffff"], e*d.cross(s)) for e in (1, -1)]
    m["HB2"] = [mb.obj(), ball(.12, c, "f4efe2", detail=1)]
    m["HA3"] = [ball(.15, (0, 0, 1.78), "gold", kind="metal", detail=2)]+[tube([polar(.12, 45*i, 1.78), polar(.26, 45*i, 1.84), polar(.36, 45*i, 1.76), polar(.38, 45*i, 1.64)], [.036, .030, .022, .004], "gold", 5, "metal") for i in range(8)]+[ball(.07, (0, 0, 1.92), "ffdf7a", kind="glow_window", detail=1)]
    m["HB3"] = [tube([polar(.42, 10*i, 1.12), polar(.60, 10*i+4, 1.26+.05*(i % 3)), polar(.78, 10*i+7, 1.30+.07*(i % 3))], [.012, .010, .002], "f4e6b4", 3) for i in range(36)]
    return m
# ================================================================ 3 the Bough Bow
A_, B_, C_ = V((-1.0, 1.15, 0)), V((.5, .29, 0)), V((.5, -1.44, 0)); BOUGH = [A_+V((-.72, .42, .30)), A_+V((0, 0, .30)), V((-.25, .74, .34)), B_+V((-.03, .02, .42)), V((.53, -.55, .36)), C_+V((0, 0, .30)), C_+V((.02, -.76, .26))]
BLOSSOM = ("ffe2b0", "ffb347", "f58f2a", "ffcf7a")          # the bough flowers in amber: the only tree of the wood that does
def bough_bow():
    S = "bough_bow"; near = near_line(BOUGH, .5, .85); foot = join(floor(S, near, .10, 6, 40, 9, 4, 5, 2), "Foot"); R = random.Random(4)
    B = [bark(BOUGH, [(0, .24), (.2, .27), (.5, .40), (.8, .27), (1, .20)], 20, 44, 3, .50, deep=.16)]; base = join(B, "Base")
    tw = []; T = lambda P, r, s: tw.append(bark(P, r, 7, 8, s, .5, ends=(False, False)))          # twigs that feather out to the edges
    for i, (p, d, l) in enumerate(((A_+V((-.35, .2, .4)), 80, .55), (A_+V((.35, -.2, .4)), 230, .62), (B_+V((.05, .10, .55)), 20, .62), (B_+V((-.1, -.15, .5)), 215, .62), (C_+V((.05, .25, .4)), 15, .62), (C_+V((0, -.35, .35)), 185, .60), (A_+V((-.5, .3, .4)), 200, .5), (C_+V((.05, -.55, .3)), 330, .5))):
        q = p+polar(l*.55, d, .12); e = p+polar(l, d, -.05); T([p-UP*.1, q, e], [.075, .055, .018], i); tw.extend(clump(e+UP*.06, .23, i, 26, BLOSSOM, .16, core=False)); tw.extend(clump(q+UP*.05, .15, i+9, 12, size=.12, core=False))
    s_ = B_+V((.12, .16, .55)); T([s_, s_+V((.06, .02, .35)), s_+V((.02, .05, .68))], [.075, .055, .022], 40); tw += clump(s_+V((.04, .06, .74)), .30, 77, 44, BLOSSOM, .17)
    tw += shroom(V((.15, .30, .60)), .08, .10)+shroom(V((.27, .22, .68)), .055, .08); tw += [shelf(V((.88, -.15, .42)), (1, -.1, 0)), shelf(V((.86, -.30, .32)), (1, .0, 0), .10)]
    o = join(tw, "Twigs"); parent(o, base); kp = flag(s_+V((-.02, .02, .10)), base, 4.0, 160, .62)
    E1 = elf("", A_+V((.02, .0, .53)), -20, base, .95, True, 1); E2 = elf("2", C_+V((0, .02, .53)), -20, base, .95, True, 2, "5c7030"); L = []
    for i, u in enumerate((.08, .30, .42, .60, .72, .93)): q = line(BOUGH, 40)[int(u*40)]; r = (.27, .33, .36, .36, .32, .24)[i]; L += [torus(r+.03, .022, q, "gold", (90, 0, (-30 if u < .5 else 90)+90), seg=16, sides=5)]+[ball(.055, q+polar(r+.05, a, .12), "fff6e0", (1, 1, 1.2), 1) for a in (40, 130, 220)]
    l2 = join(L, "Lv2"); parent(l2, base); L = []
    for i, u in enumerate((.12, .26, .40, .52, .66, .78, .90)): q = line(BOUGH, 40)[int(u*40)]+UP*.22; e = q+V((.10*(-1)**i, .06, .50)); L += [tube([q, q.lerp(e, .5)+V((.03, 0, 0)), e], [.030, .024, .008], lit("8fc04e"), 5)]+clump(e, .13, i+30, 14, ("a4d056", "c2df6a", "7fbb48"), .13, core=False)
    for p, d in ((B_+V((.16, .20, .95)), (.34, .10)), (B_+V((.12, .2, 1.05)), (-.32, .14))): e = p+V((*d, .10)); L += [tube([p, e], [.024, .014], BARK, 5)]+lamp_(e, 1.1, .12)
    l3 = join(L, "Lv3"); parent(l3, base); F = .6
    built(S, {**kp, **elf_idle(E1, 4.0), **elf_idle(E2, 4.0, 2.1)}, {**elf_keys(E1, F), **elf_keys(E2, F)}, F, 4.0)
def quiver_(p, k=1.0, n=6, lean=(0, 0, 0)): return put([tube([V((0, 0, 0)), V((0, 0, .34))], [.075, .095], lit("7a4f30"), 8), torus(.097, .016, (0, 0, .33), "gold", seg=9, sides=4), torus(.084, .014, (0, 0, .10), "gold", seg=9, sides=4)]+[x for i in range(n) for x in (tube([polar(.045, 60*i, .2), polar(.075, 60*i, .56)], [.009]*2, "e9d8ae", 3), cbox((.045, .010, .11), polar(.073, 60*i, .53), ("a8c95c", "f2ead0")[i % 2], (0, 0, 60*i), ch=0))], p, lean, k)
def bough_bow_trim(T):
    m = {}; a, c = A_+V((0, 0, .53)), C_+V((0, 0, .53)); m["A1"] = quiver_(a+V((.36, -.16, -.06)), 1.15, lean=(10, 0, 0))+quiver_(c+V((.02, .42, -.04)), 1.15, lean=(8, 0, 0)); m["B1"] = put(bow(1.35), a+V((-.42, .22, .50)), (14, 0, 70))+put(bow(1.35), c+V((.03, -.44, .48)), (12, 0, 200))
    q = B_+V((-.40, -.42, .06)); m["A2"] = [ball(.20, q, lambda p, n: mul("8d8f86", 1.15 if n.z > .4 else .8), (1.3, 1, .45), 2, .2, 2)]+[thorn(q+V((-.16+.08*i, -.05+.03*(i % 2), .10)), (.1*(-1)**i, 1, .15), .24, .026, "33262c", .05) for i in range(5)]+[tube([q+V((-.26, .02, 0)), q+V((-.36, .08, .24)), q+V((-.28, .16, .42))], [.03, .024, .008], lit("6b4a2e"), 5)]+[thorn(q+V((-.33, .07, .12+.07*i)), polar(1, 100*i, .3), .13, .018, "33262c") for i in range(4)]
    p = V((-.27, .74, .42)); m["B2"] = [torus(.34+.02*i, .034, p+V((.055*i, -.03*i, -.06)), ("7fae4a", "5f8f38", "98c254")[i], (90, 0, 60), seg=18, sides=6, kind="vc") for i in range(3)]; f = MB(); R = random.Random(2)
    for i in range(16): d = polar(1, 60); a_ = P2*i/16; o = polar(math.cos(a_)*.40, -30)*1.0+UP*math.sin(a_)*.40; leaf(f, p+V((.05, -.03, -.05))+o, o.normalized(), V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-.5, .8))), .13, R.choice(LEAVES))
    m["B2"].append(f.obj()); s = set(bpy.data.objects); par = empty("_p"); elf("3", B_+V((-.10, -.12, .74)), -20, par, .95, True, 3, "3f6f4a", True); bpy.context.view_layer.update(); L = [o for o in bpy.data.objects if o not in s and o.type == "MESH"]
    for o in L: w = o.matrix_world.copy(); o.parent = None; o.data.transform(w); o.matrix_world = Matrix.Identity(4)
    m["A3"] = L; q = B_+V((.46, .30, .42)); h = q+V((.06, .02, .66)); m["B3"] = [bark([q-UP*.1, q+V((.05, 0, .35)), h], [.06, .045, .028], 7, 8, 9, .4, ends=(False, True))]
    H = [ball(.115, (0, 0, .13), lambda p, n: col("e8cfa0") if n.y > .3 else mul("8a5a30", 1.1), (.85, .95, 1.35), 2), ball(.080, (0, .035, .31), lambda p, n: mul("7a4c28", 1.15 if n.z > 0 else .95), detail=2), aim(cone(.024, .07, (0, 0, 0), "2c2622", 4, bevel=0), (0, .105, .305), (0, 1, -.6))]+[ball(.015, (s*.036, .098, .330), "ffc53a", detail=1, kind="glow_eye") for s in (1, -1)]
    for s in (1, -1): f = MB(); leaf(f, V((s*.09, -.01, .20)), V((s, -.2, .2)).normalized(), V((0, -.5, -.9)), .27, "6b4022"); H.append(f.obj())
    f = MB(); leaf(f, V((0, -.09, .06)), V((0, -1, .3)).normalized(), V((0, -.5, -.9)), .24, "8a5a30"); H.append(f.obj()); m["B3"] += put(H, h, (0, 0, -20), 1.25); return m
# ================================================================ 4 the Owl Hollow
TR = V((0, -.58, 0)); PR, PL = V((1.5, .29, 1.42)), V((-1.5, .29, 1.42))
def owl_hollow():
    S = "owl_hollow"; roots = [bark([TR+polar(.30, a, .42), TR+polar(.62, a+6, .20), TR+polar(l*.82, a-4, .10), TR+polar(l, a+8, -.04)], [.20, .15, .09, .03], 8, 10, i, .75, ends=(False, False)) for i, (a, l) in enumerate(((20, 1.30), (75, .82), (120, .82), (160, 1.30), (205, .84), (250, .86), (300, .86), (345, .84)))]
    foot = join(floor(S, lambda x, y: .8, .09, 7, 40, 8, 4, 5, 2)+roots+shroom(TR+V((.55, .62, .07)), .13, .19)+shroom(TR+V((.74, .52, .06)), .08, .12), "Foot"); mb = MB(); N, M = 26, 14; R = random.Random(5)
    prof = [(-.05, .66), (.15, .57), (.45, .50), (.85, .47), (1.25, .49), (1.60, .52), (1.92, .50)]; hole = lambda a, z: ((math.degrees(math.atan2(math.sin(math.radians(a-90)), math.cos(math.radians(a-90))))/34)**2+((z-1.12)/.34)**2)
    top = [1.92+.22*noise.noise(V((i*1.1, 0, 2)))+(.18 if i % 4 == 0 else 0) for i in range(N)]
    def g(i, j):
        i %= N; a = 360*i/N; t = j/M; z = -.05+(top[i]+.05)*t; r = float(smooth(prof, min(1.92, z))[0]); rib = 1 if i % 2 else -1; w = noise.noise(V((i*.8, j*.4, 7))); r *= 1+.055*rib+.08*w; h = hole(a, z)
        if h < 1: r *= .94+.06*h
        q = TR+polar(r, a, z); k = (rib*.5+.5)*.6+.4*(w+.5); c = mix(BARKD, BARK, min(1, k*1.6)) if k < .55 else mix(BARK, BARKL, min(1, (k-.55)*1.6)); ms = .75-z*1.1+noise.noise(q*2.2)*.9-.25*math.sin(math.radians(a)); c = mix(c, mix(MOSSD, MOSSL, max(0, min(1, ms))), max(0, min(.95, ms*1.8))); return q, tone(c, .06, .4, R), h
    G = [[g(i, j) for j in range(M+1)] for i in range(N)]
    for i in range(N):
        for j in range(M):
            A = (G[i][j], G[(i+1) % N][j], G[(i+1) % N][j+1], G[i][j+1])
            if sum(x[2] for x in A)/4 < 1.0: continue
            mb.face([x[0] for x in A], [x[1] for x in A], sum((x[0] for x in A), V())/4-TR-UP*A[0][0].z)
    B = [mb.obj("vc", "trunk")]; inn = MB()          # inside: warm wood, darker below
    for i in range(N):
        a, b = 360*i/N, 360*(i+1)/N
        for z0, z1 in ((.55, 1.0), (1.0, 1.5), (1.5, 1.95)): inn.face((TR+polar(.40, a, z0), TR+polar(.40, b, z0), TR+polar(.42, b, min(z1, top[(i+1) % N]-.02)), TR+polar(.42, a, min(z1, top[i]-.02))), [mul("5a3a20", .45+.55*z0/1.5)]*2+[mul("a87444", .45+.4*z1/1.5)]*2, -polar(1, (a+b)/2))
        inn.face((TR+polar(.42, a, top[i]-.02), TR+polar(.42, b, top[(i+1) % N]-.02), G[(i+1) % N][M][0], G[i][M][0]), [mul("cfa066", .9), mul("cfa066", .9), "e4c08a", "d2a56a"], UP)
    inn.face([TR+polar(.40, 360*i/10, .60) for i in range(10)], "2a1a10", UP); B.append(inn.obj()); B.append(ball(.10, TR+V((0, -.12, .74)), "ffb347", kind="glow_window", detail=1))
    lip = [TR+polar(.505, 90+37*math.cos(x), 1.12+.37*math.sin(x)) for x in (P2*i/18 for i in range(19))]; B.append(bark(lip, .070, 7, 0, 6, .5, (BARK, BARKL, "d9b07c"), ends=(False, False)))
    for a, z, r in ((158, .75, .15), (150, .93, .12), (163, 1.06, .10)): B.append(shelf(TR+polar(.47, a, z), polar(1, a), r))
    base = join(B, "Base"); bo = {}; ow = {}
    for n, s, q in (("BoughR", 1, PR), ("BoughL", -1, PL)):
        P = [TR+V((s*.28, .06, 1.02)), TR+V((s*.70, .30, 1.30)), q+V((-s*.40, .02, -.06)), q+V((0, 0, -.06)), q+V((s*.38, .10, .22)), q+V((s*.50, .10, .66))]; X = [bark(P, [(0, .27), (.35, .21), (.6, .18), (.8, .11), (1, .03)], 12, 20, 8+s, .72, ends=(False, False)), bark([q+V((s*.02, .02, -.10)), q+V((s*.06, .16, -.55)), q+V((-s*.02, .10, -1.05)), q+V((s*.10, .20, -1.46))], [.10, .085, .10, .17], 9, 12, 3+s, .6, ends=(False, False)), bark([q+V((s*.12, .02, 0)), q+V((s*.42, -.28, .20)), q+V((s*.52, -.42, .46))], [.085, .055, .02], 7, 8, 5+s, .4, ends=(False, False)), bark([q+V((s*.40, .10, .30)), q+V((s*.26, .30, .52)), q+V((s*.30, .38, .74))], [.05, .036, .012], 6, 7, 6+s, .3, ends=(False, False))]
        for i, (e, r) in enumerate(((V((s*.48, .10, .72)), .19), (V((s*.50, -.42, .50)), .20), (V((s*.30, .38, .78)), .15), (V((s*.44, -.10, -.02)), .15))): X += clump(q+e, r, i+20+s, 24, size=.15, core=i < 2)
        X += clump(TR+V((s*.62, .02, 1.50)), .15, 41+s, 16, size=.13, core=False); o = pivot(join(X, n), TR+V((s*.35, .1, 1.05))); parent(o, base); bo[s] = o; nn = "" if s > 0 else "2"; ow[s] = owl_(nn, q+V((-s*.06, .0, .10)), -s*10, o, 1.22, ("6b4426", "9f6c3c", "ecd6aa") if s > 0 else ("5d5566", "8d8496", "e8e2e6")); empty("Muzzle"+nn, q+V((-s*.06, .14, .55)), base)
    kp = flag(TR+V((-.34, -.30, 1.70)), base, 4.0, 200, .75); L = [shelf(TR+polar(.49, a, z), polar(1, a), .17, "e08a4a") for a, z in ((20, .55), (28, .80), (17, 1.02), (32, 1.28), (24, 1.50))]
    for i, (a, z) in enumerate(((200, 1.75), (260, 1.85), (320, 1.75), (290, 1.55), (230, 1.45))): L += clump(TR+polar(.52, a, z), .20, 60+i, 26, size=.15)
    l2 = join(L, "Lv2"); parent(l2, base); L = []
    for i in range(7): a = 185+28*i; L += clump(TR+polar(.50, a, 2.06+.10*(i % 2)), .24, 80+i, 34, ("e3b23c", "f0ca58", "d98a2b", "c9702a"), .17)
    for s, q in ((1, PR), (-1, PL)): L += lamp_(q+V((-s*.44, .10, -.16)), 1.35, .12)+lamp_(q+V((-s*.12, -.10, -.18)), 1.1, .18)
    l3 = join(L, "Lv3"); parent(l3, base); T = .9; bR, hR = ow[1]; bL, hL = ow[-1]
    idle = {**kp, hR: {"rot": soft([(0, (0, 0, 0)), (.8, (0, 0, 48)), (1.7, (0, 0, 50)), (2.2, (0, 0, -20)), (3.4, (0, 6, -22)), (4, (0, 0, 0))], 4.0)}, hL: {"rot": soft([(0, (0, 0, 0)), (1.2, (0, 0, -55)), (2.4, (0, 0, -52)), (2.9, (0, 0, 30)), (3.6, (0, 0, 28)), (4, (0, 0, 0))], 4.0)}, bR: {"scale": [(4*i/8, (1, 1, 1+.015*math.sin(P2*i/4))) for i in range(9)]}, bL: {"scale": [(4*i/8, (1, 1, 1+.015*math.cos(P2*i/4)-.015)) for i in range(9)]}}
    fire = {b: {"rot": soft([(0, (0, 0, 0)), (.12, (-14, 0, 0)), (.20, (16, 0, 0)), (.45, (0, 0, 0)), (T, (0, 0, 0))], T), "loc": soft([(0, (0, 0, 0)), (.12, (0, 0, -.05)), (.20, (0, .05, .05)), (.45, (0, 0, 0)), (T, (0, 0, 0))], T)} for b in (bR, bL)}
    fire.update({bo[s]: {"rot": soft([(0, (0, 0, 0)), (.20, (0, 0, 0)), (.28, (0, -s*3.0, 0)), (.42, (0, s*1.6, 0)), (.60, (0, -s*.6, 0)), (T, (0, 0, 0))], T)} for s in (1, -1)}); built(S, idle, fire, T, 4.0)
def feather(p, d, n, l=.42, w=.13, c=("6b4426", "ecd6aa")):
    """A long banded feather."""
    p, d, n = V(p), V(d).normalized(), V(n).normalized(); s = n.cross(d).normalized(); K = 8; mb = MB(); W = (.3, .75, 1, 1.05, 1, .92, .75, .45, 0)
    for k in range(K):
        for e in (1, -1): a, b = p+d*l*k/K, p+d*l*(k+1)/K; [mb.face((a, a+s*e*w*.5*W[k]-n*.012, b+s*e*w*.5*W[k+1]-n*.012, b), mul(c[k % 2], 1.08 if e > 0 else .92), n*o) for o in (1, -1)]
    return [mb.obj(), tube([p-d*.05, p+d*l*.95], [.009, .003], "f6ead0", 3)]
def owl_hollow_trim(T):
    m = {}; q = TR+V((-.62, .72, .05)); m["A1"] = [bark([q-UP*.05, q+UP*.62], [.15, .13], 11, 6, 3, 0, ("a87a4c", "d9b07c", "f2d8aa"), .07, .2)]+[tube([q+polar(.155, 90+o+4*j, .50-.03*j), q+polar(.165, 86+o, .36), q+polar(.155, 80+o, .18)], [.004, .013, .003], "5a3418", 4) for o in (-34, -14, 6, 26, 46) for j in (0,)]
    p = PR+V((-.52, .16, -.10)); m["B1"] = [tube([p+V((-.22, 0, .10)), p+V((0, .02, 0)), p+V((.22, 0, .10))], [.014]*3, "d9b36a", 5)]
    for i in (-1, 0, 1): m["B1"] += feather(p+V((i*.14, .04, .02+.03*abs(i))), (i*.12, .06, -1), (0, 1, .1), .52, .17, ("6b4426", "f2e0b8") if i else ("4a6b9a", "f2e0b8"))+[ball(.028, p+V((i*.14, .04, .02+.03*abs(i))), "d8462f", detail=1)]
    e = TR+V((.18, -.30, 1.75)); h = e+V((.10, -.02, 1.02)); m["A2"] = [bark([e-UP*.2, e+V((.04, 0, .5)), h], [.09, .065, .04], 8, 9, 4, .2, ends=(False, False)), torus(.24, .030, h+V((0, 0, .12)), "c9985a", (62, 0, 0), seg=16, sides=5, kind="vc")]+[torus(.24, .014, h+V((0, 0, .12)), "7e5832", (62, 0, 8*i), seg=16, sides=3, kind="vc") for i in (1,)]+[tube([h, h+V((s*.16, 0, .0))], [.022, .010], BARK, 5) for s in (1, -1)]
    R = random.Random(4); m["B2"] = []
    for i in range(16): a = 24*i; f = MB(); c = TR+polar(.50, a, 1.98+.10*math.sin(i*2.1)); [leaf(f, c+V((R.uniform(-.05, .05), R.uniform(-.05, .05), .03*k)), (polar(1, a+40*k, .8)).normalized(), polar(1, a+R.uniform(-60, 60), -.5), .17, ("ffffff", "efe9f2", "ded8ea")[k]) for k in range(3)]; m["B2"].append(f.obj())
    q = PL+V((.50, .06, .15)); N = [torus(.20-.012*i, .034, q+UP*(.045*i), ("a77b48", "7e5832", "c39a62")[i], seg=13, sides=5, kind="vc") for i in range(3)]+[cyl(.17, .03, q, "6b4a2a", sides=9, bevel=0)]; b = q+UP*.20; R = random.Random(8); fl = MB()
    for i in range(80): z = 1-1.5*(i+.5)/80; a = i*2.39996; k = math.sqrt(max(0, 1-z*z)); d = V((math.cos(a)*k, math.sin(a)*k, z)); leaf(fl, b+d*.165, d, V((d.x*.3, d.y*.3, -1)) if abs(z) < .9 else V((1, 0, 0)), .075, R.choice(("f4ecdc", "ddd0ba", "fffaf0")))
    m["A3"] = N+[ball(.165, b, "cfc2aa", detail=2), fl.obj()]+[x for s in (1, -1) for x in (ball(.052, b+V((s*.066, .135, .05)), "fff3da", (1, .5, 1), 1), ball(.036, b+V((s*.066, .155, .05)), "f7b52e", (1, .5, 1), 2, kind="glow_eye"), ball(.019, b+V((s*.068, .172, .05)), "14100c", (1, .5, 1), 1))]+[aim(cone(.022, .06, (0, 0, 0), "3a3238", 4, bevel=0), b+V((0, .165, .015)), (0, .5, -1))]
    m["B3"] = []
    for i in range(11): a = 33*i; m["B3"] += rose(TR+polar(.55, a, 1.92+.05*(i % 2)), polar(1, a, .9), .15, "cfe0ff")
    return m
TRIMS = dict(thorn_hedge=thorn_hedge_trim, burr_thistle=burr_thistle_trim, bough_bow=bough_bow_trim, owl_hollow=owl_hollow_trim)
if __name__ == "__main__": run(globals(), ["thorn_hedge", "burr_thistle", "bough_bow", "owl_hollow", "proj_burr"])
