"""The four great towers of the Tide Admiral: Whirlpool Ring, Gulper Serpent, Kraken Cradle, Sky Whale; and the small crab his Sea Change makes of an enemy.
    python art/build.py sw15.py [--only=sky_whale] [--see=1,3,f.9]          python art/build.py trim_a.py --only=sky_whale --check"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sea import *
P2 = 2*math.pi; polar = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
loops = lambda K, T, k=1: {o: {"rot": [(T*i/(8*k)+T*j/k, v) for j in range(k) for i, (_, v) in enumerate(K[o]["rot"]) if i or not j]} for o in K}          # the flag's own clip, fitted into another one
# ================================================================ 1 the Whirlpool Ring
def edge_out(a): return 2.42-.52*(1-abs(math.sin(math.radians(3*a))))**1.1 if False else 2.44-.50*(abs(math.cos(math.radians(3*a))))**2.2          # how far out its six hexagons reach at an angle
def whirlpool_ring():
    S = "whirlpool_ring"; N = 72; mb = MB(); f = far(S); bed_ = bed(S, .10, lambda x, y: 1 if math.hypot(x, y) > .98 else 0, c=("7f8a8c", STONE, STONEL), rough=.03, edge=.25)
    # the inner lip: a low ring of worn stones round the open eye
    B = []; R = random.Random(5)
    for i in range(18): a = 360*i/18; B.append(place(hewn(.30, .20, .27+R.uniform(-.03, .05), (1.06, 0, 0), STONEL, (0, 0, 90), .09, .82, .035, seed=i), (0, 0, 0), (0, 0, a)))
    foot = join([bed_], "Foot")
    # six giant scallops, hinge down, hollow side to the water
    for i in range(6):
        a = 30+60*i; s = scallop(1.12, (CREAM, CORAL if i % 2 else "e9a0a0"), 9, .26); L = put([x for x in s], (0, 0, 0), (-20, 0, 0)); L = put(L, (0, 0, .02), (0, 0, 0), (1.03, 1, .93)); B += put(L, polar(2.12, a), (0, 0, a+90)); q = polar(1.90, a+30); B += [ball(.21, (q.x, q.y, .16), lambda p, n: mix(STONED, STONEL, max(0, n.z)), (1.1, 1, 1), 2, .25, i)]
    base = join(B, "Base")
    # the water: one sloping band that turns about the eye
    w = MB(); RR = [1.16, 1.34, 1.52, 1.70, 1.84]; zz = lambda r: .24+.38*((r-1.16)/.68)**1.5
    for i in range(N):
        for j in range(4):
            g = lambda i, j: polar(RR[j], 360*i/N, zz(RR[j])+.03*math.sin(math.radians(360*i/N*6+RR[j]*260)))
            def tone_(i, j): a = 360*i/N; k = math.sin(math.radians((a+RR[j]*95)*6)); base_ = mix(mul(WATER, .80), WATER, j/4) if k < .2 else WATERL; return mix(base_, FOAM, .95) if k > .72 else base_
            w.face((g(i, j), g(i+1, j), g(i+1, j+1), g(i, j+1)), [tone_(i, j), tone_(i+1, j), tone_(i+1, j+1), tone_(i, j+1)], UP)
    arms = [worm([polar(r, 60*k-(r-1.2)*95+8, zz(r)+.035) for r in (1.20, 1.36, 1.52, 1.68, 1.82)], [.015, .045, .06, .05, .015], lambda u, a: mix(WATERL, "ffffff", .5+.5*a), 5, 8, flat=.6) for k in range(6)]
    swirl = join([w.obj()]+arms, "Swirl"); parent(swirl, base)
    q = polar(2.36, 90, 1.02); pn, kp = pennant(q+UP*.10, .44, .14, 3, base, T=4.0, c=TEALL, trim=TEAL, ang=20); pole = join([tube([q-UP*.45, q+UP*.20], [.024, .016], lit(DRIFTL), 5)], "Pole"); parent(pole, base); empty("Muzzle", (0, 0, .6), base)
    L = []
    for i in range(6): q = polar(1.98, 60*i, .26); L += coral(q, .42, (CORAL, CORALL, "c46a9a")[i % 3], i, 4)+[limpet(polar(1.84, 60*i+9, .30), .07, CREAM)]
    L += [pearl(.055, polar(1.08, 10*i, .335)) for i in range(0, 36, 2)]; l2 = join(L, "Lv2"); parent(l2, base); L = []
    for i in range(6):
        a = 30+60*i; e = [V((1.12*1.03*math.sin(math.radians(x)), 0, 1.12*.93*math.cos(math.radians(x)))) for x in range(-62, 63, 6)]; m = Matrix.Rotation(math.radians(-20), 3, "X"); e = [m @ (p+V((0, -.24, 0))) for p in e]; L.append(tube(put_pts(e, polar(2.12, a, .02), a+90), [.032]*len(e), "gold", 5, "metal")); t = put_pts([m @ V((0, -.24, 1.12*.93+.08))], polar(2.12, a, .02), a+90)[0]; L.append(pearl(.11, t))
    l3 = join(L, "Lv3"); parent(l3, base); T = 2.6
    idle = {**kp}; fire = {base: {"scale": soft([(0, 1), (.45, (1.0, 1.0, 1.04)), (.60, (.975, .975, .97)), (.8, 1), (1.28, 1), (1.36, (1.015, 1.015, .97)), (1.6, 1), (T, 1)], T)}, swirl: {"loc": soft([(0, (0, 0, 0)), (.5, (0, 0, .05)), (.62, (0, 0, -.05)), (1.28, (0, 0, -.03)), (1.38, (0, 0, .06)), (1.7, (0, 0, -.02)), (2.0, (0, 0, .015)), (T, (0, 0, 0))], T), "scale": soft([(0, 1), (.5, (1.0, 1.0, 1.35)), (.65, (.985, .985, 1.5)), (1.28, (1, 1, 1.4)), (1.38, (1, 1, .8)), (1.8, 1), (T, 1)], T)}, **loops(kp, T)}
    built(S, idle, fire, T)
def put_pts(P, at, yaw): Q = rot(yaw, "Z"); return [V(at)+Q @ p for p in P]
def whirlpool_ring_trim(T):
    m = {"A1": [], "B1": [], "A2": [], "B2_Swirl": [], "A3": [], "B3_Swirl": []}; fish = lambda: [worm([(0, -.22, .0), (0, -.05, .05), (0, .12, .07), (0, .24, .04)], [.05, .12, .13, .07], lambda u, a: mix(STONED, STONEL, .5+.5*a), 8, 8, flat=1.15), prism([(-.02, -.12), (.02, -.12), (.03, .16), (-.03, .16)], .16, (0, -.28, 0), STONEL, bevel=.01), ball(.075, (0, .24, .045), TEALD, (.9, .5, .8), 1)]+[ball(.022, (s*.115, .14, .11), "2b3340", detail=1) for s in (1, -1)]
    for a in (0, 120, 300): m["A1"] += put(fish(), polar(2.00, a, .42), (0, 0, a+90), 1.25)+[tube([polar(1.70, a, .48), polar(1.56, a, .50), polar(1.46, a, .33)], [.045, .055, .075], lit(WATERL, 1.3, 1), 6)]
    for k in range(6): a = 60*k; m["B1"].append(worm([polar(1.86, a+18, .55), polar(2.02, a+6, .82), polar(2.13, a-6, .84), polar(2.10, a-14, .68), polar(2.00, a-11, .66)], [.10, .085, .065, .04, .012], lambda u, x: mix(WATERL, "ffffff", .4+.6*u), 7, 12))
    for a in (60, 180): q = polar(2.02, a, .52); m["A2"] += put([lathe([(.08, 0), (.17, .10), (.18, .24), (.09, .36), (.12, .44)], (0, 0, 0), lambda p, n: mix(SEA, SEAL, .5+.5*n.x), 10, bevel=0), lathe([(.10, 0), (0, .01)], (0, 0, .42), WATERL, 10, bevel=0), torus(.115, .02, (0, 0, .44), "gold", seg=10, sides=4)], q, (0, 0, 0), 1.2)
    for k in range(4): a = 90*k+15; o = lathe([(.05, -.055), (.20, -.055), (.215, 0), (.20, .055), (.05, .055)], (0, 0, 0), lambda p, n: mul(STONEL, 1.05 if abs(n.z) > .5 else .85), 14, bevel=0); m["B2_Swirl"] += put([o, lathe([(.055, -.06), (.055, .06)], (0, 0, 0), STONED, 8, bevel=0)], polar(1.52, a, .55), (90, 0, a), 1.0)
    for k in range(3):
        P = [polar(.99+.13*u, 120*k+118*u, .345-.0*u) for u in (i/14 for i in range(15))]; m["A3"].append(tube(P, [.012]+[.030]*13+[.012], "ffd24a", 5, "glow_window"))
    for k in range(6):
        a = 60*k+28; q = polar(1.48+.14*(k % 2), a, .44+.12*(k % 2)); m["B3_Swirl"] += put([lathe([(.13, 0), (.135, .05), (.10, .13), (0, .17)], (0, 0, 0), lit("9aa4ae", 1.2, .8), 9, bevel=0, kind="metal"), torus(.135, .016, (0, 0, .01), BRONZE, seg=9, sides=4)] if k % 2 else [lathe([(0, .02), (.15, .02), (.15, .045), (.05, .07), (0, .10)], (0, 0, 0), lambda p, n: mix("a8433a", "d9b25a", 1 if p.xy.length < .06 else 0), 10, bevel=0)], q, (12, -8, a))
    return m
# ================================================================ 2 the Gulper Serpent
SPINE = [(-3.35, 1.05, .52), (-3.12, .82, .24), (-2.55, 1.05, .26), (-1.9, 1.50, .50), (-1.45, 1.66, .56), (-.85, 1.48, .38), (-.18, 1.05, .40), (.0, .45, .48), (.0, -.40, .48), (.12, -1.05, .40), (.62, -1.52, .62), (1.30, -1.72, 1.08), (1.95, -1.52, .80), (2.42, -1.20, .52), (2.66, -1.05, .78)]
THICK = [(0, .05), (.06, .11), (.16, .22), (.26, .34), (.40, .42), (.55, .47), (.66, .45), (.76, .38), (.88, .36), (1, .34)]
AH = V((.866, .5, 0)); SIDE = V((.5, -.866, 0)); GN, GNL, GB = "1f7f86", "45b3a6", "f4e7c2"
def scaled(u, a):
    c = hide(GN, GB)(u, a); k = math.sin(u*150); return mix(c, GNL, .35) if a > .1 and k > .35 else mul(c, .92) if a <= .1 and k > .2 else c
def coat(u0=0.0, u1=1.0, first=0):
    """Scales of three tones: dark saddles over the back, bright teal between, a gold-green flank, broad plates of cream below."""
    def c(u, a, i, k):
        w = u0+(u1-u0)*u; j = first+i; q = (j*7+k*13) % 5
        if a < -.42: return mix(GB, "d9bd84", .75 if j % 2 else .1), True
        if a < -.12: return mix("8fc7a0", GNL, .25*q/2), False
        saddle = (j % 9) in (0, 1, 2, 3) and a > .30+.22*abs((j % 9)-1.5)
        return mul("17505f", 1+.10*(q-2)) if saddle else mul(mix(GN, GNL, .9 if (j % 9) in (4, 8) and a > .2 else .18*q), 1+.07*(q-2)), False
    return c
def fins(P, h, n, u0, u1, c=(CORAL, CORALL)):
    """A row of fin rays along the back of a line."""
    L = line(P, 60); mb = MB(); I = [u0+(u1-u0)*i/n for i in range(n+1)]
    for u, v in zip(I, I[1:]):
        p, q = L[int(u*60)], L[min(60, int(v*60))]; r = ease(THICK, (u+v)/2)*1.0; d = (q-p).normalized(); s = d.cross(UP).normalized()*.012; k = 1.3*h*math.sin(math.pi*(((u+v)/2-u0)/(u1-u0)))**.5
        for o in (1, -1): mb.face((p+UP*r+s*o, q+UP*r+s*o, q+UP*(r+k*.55)-d*.10+s*o*.2, q+UP*(r+k)-d*.02), [c[0], c[0], c[1], c[1]], s*o)
    return mb.obj()
def head_(scale=1.0):
    """Looks along +Y, hinge of the jaw at the origin."""
    top = [worm([(0, -.42, .02), (0, -.15, .10), (0, .15, .13), (0, .52, .10), (0, .86, .07), (0, .98, .05)], [.30, .38, .40, .36, .30, .17], lambda u, a: mix(CORALD, hide(GN, GN)(u, a), 1 if a > -.75 else 0), 12, 14, flat=.68, wide=1.12), scales([(0, -.46, .0), (0, -.15, .10), (0, .15, .13), (0, .52, .10), (0, .86, .07)], [.33, .39, .41, .37, .31], lambda u, a, i, k: (mix(CORALL, GB, .6), True) if a < -.45 else (mul(mix("17505f", GNL, (.10, .45, .20, .60, .30)[(i*7+k*3) % 5]+(.25 if a < .2 else 0)), 1.05), False), 16, 9, flat=.68, wide=1.12, lift=.05)]
    for s in (1, -1): top += [ball(.150, (s*.25, .14, .34), GN, (.95, 1.05, .95), 2), ball(.115, (s*.285, .20, .355), "f7c948", (1, 1, 1), 2), ball(.055, (s*.315, .285, .375), "20242c", (.8, .8, 1), 1), ball(.020, (s*.300, .325, .410), "ffffff", detail=1), place(ball(.155, (0, 0, 0), mul(GN, .85), (1, 1.05, .45), 2), (s*.26, .15, .415), (14, s*14, 0)), ball(.035, (s*.10, .92, .175), mul(GN, .6), (1, 1, .6), 1)]+[aim(cone(.075, .42, (0, 0, 0), lambda q, n: mix(CORAL, CORALL, n.z*.5+.5), 5, bevel=0), (s*.30, -.18+.10*k, .16+.06*k), (s*.9, -.65, .35+.25*k)) for k in range(3)]
    top += [aim(cone(.036, .11, (0, 0, 0), "fffaf0", 5, bevel=0), (x, y, -.13), (0, .1, -1)) for x, y in ((.28, .45), (-.28, .45), (.24, .70), (-.24, .70), (.10, .90), (-.10, .90))]
    for i in range(5):          # its brow and its snout in plates, a paler lip, freckles
        for s in ((-1, 1) if i else (0,)): top.append(ball(.082-.006*i, (s*(.07+.014*(i % 2)), -.02+.19*i, .405-.062*i-.012*i*(i > 2)), mix("17505f", GNL, .22*i), (1.1, 1.35, .34), 1))
    top += [ball(.030, (s*(.30-.03*i), .42+.13*i, .13), "f0d78a", (.5, 1, 1), 1) for s in (1, -1) for i in range(4)]+[tube([(s*(.33-.05*u), .30+.60*u, -.035+.03*math.sin(u*9)) for u in (0, .33, .66, 1)], [.022, .030, .026, .012], mix(CORALL, GB, .5), 5) for s in (1, -1)]
    jaw = [worm([(0, -.10, -.14), (0, .20, -.21), (0, .55, -.20), (0, .88, -.13), (0, .97, -.09)], [.22, .36, .38, .28, .10], lambda u, a: mix(GB, "e98f86", 1 if a > .55 else 0) if True else 0, 12, 12, flat=.42, wide=1.12)]+[aim(cone(.034, .10, (0, 0, 0), "fffaf0", 5, bevel=0), (x, y, -.08), (0, 0, 1)) for x, y in ((.33, .35), (-.33, .35), (.27, .66), (-.27, .66), (0, .92))]
    return top, jaw
def gulper_serpent():
    S = "gulper_serpent"; G = [(p[0], p[1], 0) for p in SPINE]+[(3.0, -.87, 0)]; L = line(G, 60); nl = near_line(G, .62, .98)
    foot = join([bed(S, .13, nl, dip=lambda x, y: .07*max(0, 1-min(math.hypot(x-p.x, y-p.y) for p in L)/.45)), starfish((-1.05, .95, .10), .13, CORAL), starfish((.75, -.85, .09), .12, CORALL, 20), limpet((-2.1, .95, .11), .08), limpet((.62, .55, .11), .08, CREAM), limpet((-.62, -.60, .11), .07), limpet((2.75, -.30, .10), .08, CREAM), kelp((-.62, .20, .06), .30, 4, 3), kelp((3.35, -1.25, .05), .30, 4, 6)]+put(scallop(.20, (CREAM, CORAL), 5, .05), (-2.55, 1.62, .10), (-60, 0, 20)), "Foot")
    LL = line(SPINE, 70); cuts = (0, 16, 30, 45, 58, 70); body = []
    base = join([worm([LL[0]+V((-.02, .02, .0)), LL[2], LL[5]], [.05, .08, .12], lambda u, a: scaled(.02, a), 8, 5)]+[ball(.03, LL[3], GN, detail=1)], "Base")
    for j in range(5):
        a, b = cuts[j], cuts[j+1]; a0 = max(0, a-2); P = LL[a0:b+1]; o = worm(P, [ease(THICK, (a0+i)/70)*(1.0 if (a0+i) >= a or j == 0 else .97) for i in range(len(P))], lambda u, x, a0=a0, n=len(P): mul(scaled((a0+u*(n-1))/70, x), .6), 10, 0, flat=.96); parts_ = [o, scales(P, [ease(THICK, (a0+i)/70)*(1.0 if (a0+i) >= a or j == 0 else .97) for i in range(len(P))], coat(first=a0), 16, 0, flat=.98)]+([fins(SPINE, .26, 9, .42, .66)] if j == 2 else [fins(SPINE, .20, 5, .20, .34)] if j == 1 else [fins(SPINE, .22, 5, .72, .88)] if j == 3 else [])
        if j == 0:          # the tail ends in a flat leaf
            t = LL[0]; mb = MB(); d = (LL[0]-LL[4]).normalized()
            for s in (1, -1): q = V((-.4, -.6, 0)).normalized()*s; [mb.face((t, t+(q*.34+UP*.18)+d*.10, t+q*.20+UP*.50+d*.16, t+UP*.28+d*.10), [CORAL, CORALL, CORALL, CORAL], n) for n in (d, -d)]
            parts_.append(mb.obj())
        m_ = LL[(a+b)//2]; body.append(pivot(join(parts_, "Loop%d" % (j+1)), (m_.x, m_.y, m_.z*.8))); parent(body[-1], base)
    # neck and head: at rest the neck bends up; it is made of six rings that follow the head
    N0, H0 = LL[-1], V((2.86, -.94, 1.66)); bow = lambda h, k: N0*(1-k)**2+(N0+(h-N0)*.35+UP*.75*(1 if (h-N0).length < 1.6 else .3))*2*k*(1-k)+h*k*k; M = 6; neck = []
    head = empty("Neck", H0, base); yaw_h = math.degrees(math.atan2(-AH.x, AH.y)); top, jaw = head_(); hk = 1.06; hd = pivot(join(put(put(top, (0, 0, 0), (-10, 0, 0)), H0, (0, 0, yaw_h), hk), "Skull"), H0); parent(hd, head); jo = V((0, -.10, -.10)); jw = pivot(join(put(put(jaw, (0, 0, 0), (-12, 0, 0)), H0, (0, 0, yaw_h), hk), "Jaw"), H0+rot(yaw_h, "Z") @ jo); parent(jw, hd); empty("Muzzle", H0+AH*.6, hd)
    for i in range(M):
        k0, k1 = i/M, (i+1.45)/M; p, q = bow(H0, k0), bow(H0, min(1.02, k1)); o = worm([p, (p+q)/2, q], [.35-.02*i, .36-.02*i, .33-.02*i], lambda u, a, i=i: mul(scaled(.9+i*.017+u*.02, a), .6), 10, 4, up=AH*-1); o = pivot(join([o, scales([p, (p+q)/2, q], [.35-.02*i, .36-.02*i, .33-.02*i], coat(first=70+3*i), 14, 4, up=AH*-1)], "Neck%d" % (i+1)), p); parent(o, base); neck.append((o, p, k0, (q-p).normalized()))
    def neck_keys(path, T):
        K = {o: {"loc": [], "scale": [], "rot": []} for o, *_ in neck}; n = round(T*FPS)
        for f_ in range(0, n+1, 2):
            t = min(T, f_/FPS); h = H0+V([float(x) for x in smooth(path, t)])
            for o, p, k, d0 in neck:
                a = bow(h, k); b = bow(h, k+.02); d = (b-a).normalized(); st = max(1, min(2.6, (h-N0).length/(H0-N0).length*.9)); r = d0.rotation_difference(d).to_euler("XYZ", K[o]["_"]) if "_" in K[o] else d0.rotation_difference(d).to_euler("XYZ"); K[o]["_"] = r; K[o]["loc"].append((t, tuple(a-p))); K[o]["rot"].append((t, tuple(math.degrees(x) for x in r))); K[o]["scale"].append((t, (1+(st-1)*abs(d0.x), 1+(st-1)*abs(d0.y), 1+(st-1)*abs(d0.z))))
        for c in K.values(): c.pop("_", 0)
        return K
    turn = lambda K, T: frame_keys(yaw_h, K, T)
    T = 3.9; way_ = [(0, (0, 0, 0)), (.34, tuple(AH*-.45+UP*.25)), (.50, tuple(AH*1.25-UP*1.05)), (.60, tuple(AH*1.2-UP*1.0)), (.80, (0, 0, .12)), (1.0, (0, 0, .20)), (2.4, (0, 0, .05)), (2.85, tuple(AH*-.2+UP*.10)), (3.0, tuple(AH*-.25+UP*.30)), (3.3, (0, 0, .05)), (T, (0, 0, 0))]
    fire = {head: {"loc": soft(way_, T, 1)}, hd: {"rot": turn([(0, (0, 0, 0)), (.34, (12, 0, 0)), (.50, (-22, 0, 0)), (.60, (-18, 0, 0)), (.80, (38, 0, 0)), (1.1, (26, 0, 0)), (1.5, (0, 0, 0)), (2.3, (0, 0, 0)), (2.8, (38, 0, 40)), (3.0, (52, 0, 40)), (3.3, (10, 0, 20)), (T, (0, 0, 0))], T)}, jw: {"rot": turn([(0, (0, 0, 0)), (.32, (-52, 0, 0)), (.45, (-50, 0, 0)), (.50, (4, 0, 0)), (.62, (4, 0, 0)), (.85, (-8, 0, 0)), (1.0, (3, 0, 0)), (2.8, (3, 0, 0)), (2.96, (-48, 0, 0)), (3.15, (-30, 0, 0)), (3.4, (0, 0, 0)), (T, (0, 0, 0))], T)}, **neck_keys(way_, T)}
    for j, o in enumerate(body):
        a, b = .9+.20*(4-j), 2.0+.15*j; o_ = [(0, 1), (a-.12, 1), (a+.06, (1.14, 1.14, 1.20)), (a+.26, 1), (b-.10, 1), (b+.06, (1.11, 1.11, 1.17)), (b+.22, 1), (T, 1)]; fire[o] = {"scale": soft(o_, T)}
    TI = 5.0; idle = {o: {"scale": soft([(0, 1), (.4+.7*j, 1), (.9+.7*j, (1.025, 1.025, 1.05)), (1.5+.7*j, 1), (TI, 1)], TI, 4)} for j, o in enumerate(body)}; bob = [(0, (0, 0, 0)), (1.3, (0, 0, .05)), (2.5, (0, 0, 0)), (3.8, (0, 0, .05)), (TI, (0, 0, 0))]; idle.update({head: {"loc": soft(bob, TI, 2)}, hd: {"rot": turn([(0, (0, 0, 0)), (1.2, (4, 0, 7)), (2.5, (0, 0, 0)), (3.7, (3, 0, -7)), (TI, (0, 0, 0))], TI)}, **neck_keys(bob, TI)})
    tp = LL[1]+UP*.05; pn, kp = pennant(tp+V((.02, .1, .62)), .40, .15, 3, base, T=TI, c=SEA, trim="f0f4f6", ang=100); pole = join([tube([tp, tp+V((.02, .1, .72))], [.020, .014], lit(DRIFTL), 5)], "Pole"); parent(pole, base); idle.update(kp); fire.update(loops(kp, T, 1))
    # an old rope that it once swam away with, a brass ring and a cork on it, and the scars of that day
    i = 38; p, d = LL[i], (LL[i+1]-LL[i-1]).normalized(); rr_ = ease(THICK, i/70); sd = d.cross(UP).normalized(); W_ = []
    for k in range(3): W_.append(aim(torus(rr_*1.07, .032, (0, 0, 0), ROPE[k % 2], seg=20, sides=5, kind="vc"), p+d*(.066*k-.066), d))
    e = p+(sd*.80+UP*.62)*rr_*1.08; W_ += [torus(.085, .024, e+sd*.05, BRONZE, (70, 0, math.degrees(math.atan2(sd.y, sd.x))+90), 12, 6), tube([e, e+sd*.16-UP*.14, e+sd*.26-UP*.36, e+sd*.42-UP*.44], [.022]*4, ROPE[0], 5), ball(.085, e+sd*.46-UP*.44, CORAL, (1, 1, 1.1), 2)]
    on = lambda x, b, k: (lambda i: (lambda p, d: p+(d.cross(UP).normalized()*math.cos(b)+d.cross(UP).normalized().cross(d)*math.sin(b))*ease(THICK, min(1, x/70))*k)(LL[i].lerp(LL[i+1], x-i), (LL[i+1]-LL[max(0, i-1)]).normalized()))(max(0, min(69, int(x))))
    for x0, b0 in ((24, 1.1), (25.2, 1.15), (26.4, 1.2), (49, 1.9), (50.3, 1.95)): W_.append(gash(on, [(x0+1.6*t, b0-.55+1.1*t) for t in (0, .25, .5, .75, 1)], .035, "f0d9c8", "123c46", 1.06))
    W_ += crust(on, 20, 2.3, 5, .06, 2)+crust(on, 43, .9, 6, .065, 3)+crust(on, 57, 2.2, 5, .06, 4)
    wo = join(W_, "Wear"); parent(wo, base)
    X = []
    for k, (u, s) in enumerate(((.33, .16), (.36, -.2), (.47, .3), (.53, -.28), (.60, .2), (.80, .16), (.83, -.18))): i = int(u*70); p = LL[i]; d = (LL[i+1]-LL[i-1]).normalized().cross(UP).normalized(); r = ease(THICK, u); n = (UP+d*s*3).normalized(); X.append(limpet(p+n*r*.96, .085, (CREAM, CREAMD, CORALL)[k % 3], n))
    X += coral((-1.0, 1.05, .08), .28, CORAL, 3, 3)+coral((.55, -.70, .08), .30, CORALL, 5, 3); l2 = join(X, "Lv2"); parent(l2, base); X = []
    for u in (.22, .43, .64, .90): i = int(u*70); p = LL[i]; d = (LL[i+1]-LL[i-1]).normalized(); X += [aim(torus(ease(THICK, u)*1.03, .038, (0, 0, 0), "gold", seg=16, sides=6), p, d), pearl(.075, p+(UP-d*d.z).normalized()*(ease(THICK, u)*1.03+.05))]
    l3 = join(X, "Lv3"); parent(l3, base)
    cr = put([lathe([(.17, 0), (.19, .10), (.17, .10), (.15, .02)], (0, 0, 0), "gold", 9, bevel=0, kind="metal")]+[aim(cone(.045, .15, (0, 0, 0), "gold", 4, bevel=0, kind="metal"), polar(.175, 60*i, .08), polar(.25, 60*i, 1)) for i in range(6)]+[pearl(.03, polar(.185, 60*i+30, .06)) for i in range(6)], (0, .47, .37), (-14, 0, 0), .85); lc = join(put(cr, H0, (0, 0, yaw_h), hk), "Lv3Crown"); parent(lc, hd)
    built(S, idle, fire, T, TI)
def on_head(L, T): return [place(o, T["Skull"].matrix_world.translation, (0, 0, math.degrees(math.atan2(-AH.x, AH.y))), 1.06) for o in L]
def gulper_serpent_trim(T):
    m = {}; LL = line(SPINE, 70)
    m["A1_Jaw"] = on_head([place(worm([(0, -.10, -.24), (0, .18, -.42), (0, .50, -.44), (0, .82, -.26)], [.14, .36, .36, .10], lambda u, a: mix("fbeed2", "f0b7a4", .5+.5*math.sin(u*30)), 11, 10, flat=.72), (0, 0, 0), (-12, 0, 0))], T)
    m["B1"] = []
    for i, n in enumerate(("Neck2", "Neck4", "Neck6")):
        o = T[n]; c = sum((o.matrix_world @ v.co for v in o.data.vertices), V())/len(o.data.vertices); d = {"Neck2": V((.1, .05, 1)), "Neck4": V((.05, .02, 1)), "Neck6": V((.35, .2, .8))}[n]; m["B1_"+n] = [aim(torus(.36-.02*i, .045, (0, 0, 0), "gold", seg=16, sides=6), c, d)]
    m.pop("B1"); m["A2"] = []
    for i in range(14, 66, 4):
        p = LL[i]; d = (LL[i+1]-LL[i-1]).normalized(); s = d.cross(UP).normalized(); r = ease(THICK, i/70)
        for k in (1, -1): n = (s*k-UP*.10).normalized(); m["A2"].append(aim(lathe([(.075, 0), (.055, .022), (0, .03)], color="b6ff5a", sides=6, bevel=0, kind="glow_lich"), p+n*r*.985, n))
    h = MB(); 
    for i in range(6):
        a, b = -.46+.13*i, -.46+.13*(i+1); q = lambda x, z: V((0, x, z)); ht = lambda i: .42+.52*math.sin(math.pi*(i+.6)/7.2)
        for s in (1, -1): h.face((q(a, .30)+V((s*.012, 0, 0)), q(b, .30)+V((s*.012, 0, 0)), q(b-.16, ht(i+1)), q(a-.16, ht(i))), [CORAL, CORAL, CORALL, CORALL] if i % 2 else [CORALD, CORALD, CORAL, CORAL], (s, 0, 0))
    m["B2_Skull"] = on_head([h.obj()]+[tube([(0, -.46+.13*i, .32), (0, -.62+.13*i, .43+.52*math.sin(math.pi*(i+.6)/7.2))], [.022, .010], CORALD, 5) for i in range(7)], T)
    P = [V((-1.55, 1.05, .12)), V((-1.35, .92, .45)), V((-1.0, .82, .52)), V((-.66, .62, .40)), V((-.52, .42, .08))]; m["A3"] = [worm(P, [.16, .24, .27, .23, .14], lambda u, a: scaled(u*.4, a), 10, 14)]
    t = V((.27, .70, -.10)); m["B3_Jaw"] = on_head(put([lathe([(.15, 0), (.155, .06), (.12, .15), (0, .20)], (0, 0, 0), lit("8c97a3", 1.25, .8), 9, bevel=0, kind="metal"), torus(.155, .02, (0, 0, .01), BRONZE, seg=10, sides=4), cbox((.03, .03, .13), (0, .145, -.10), "8c97a3", ch=0, kind="metal")], t+V((.03, 0, .06)), (0, 24, 0), 1.0), T); return m
# ================================================================ 3 the Kraken Cradle
KR, KRL, KRD, ROSE = "1f8296", "62c8c6", "14506a", "f2a58e"          # the Admiral's teal with coral suckers: violet belongs to the Tollkeeper
def arm_line(k, up=1.0): return [rot(-120*k, "Z") @ V(p) for p in ((.0, .55, .18), (-.02, 1.05, .40), (.02, 1.60, .34), (.38, 2.16, .30), (.95, 2.48, .32), (1.48, 2.66, .42), (1.86, 2.60, .72), (1.80, 2.52, 1.00), (1.52, 2.50, 1.02), (1.46, 2.52, .78), (1.62, 2.54, .70))]
ARM = [(0, .36), (.2, .37), (.45, .30), (.65, .22), (.8, .16), (.92, .10), (1, .04)]
kskin = lambda u, a: mix(mix(ROSE, KR, max(0, min(1, (a+.72)*3))), KRL, max(0, a-.25)*.9+(.25 if a > .2 and math.sin(u*70) > .75 else 0))
def arm_(P, R, n=40, sides=10):
    L = line(P, n); o = [worm(P, R, kskin, sides, n)]
    for i in range(7, n-2, 2):
        d = (L[i+1]-L[i-1]).normalized(); s = d.cross(UP); s = s.normalized() if s.length > .2 else V((1, 0, 0)); w = s.cross(d).normalized(); r = ease(R, i/n)
        for k in (1, -1): q = (s*k*.93-w*.40).normalized(); o.append(aim(lathe([(r*.30, -.01), (r*.27, r*.12), (r*.12, r*.05)], color=ROSE, sides=6, bevel=0), L[i]+q*r*.97, q))
    return o
def kraken_cradle():
    S = "kraken_cradle"; AR = [arm_line(k) for k in range(3)]; G = [near_line([V((p.x, p.y, 0)) for p in P[:8]], .42, .80) for P in AR]; mid_ = lambda x, y: 1 if math.hypot(x, y) < .95 else 0
    F = [bed(S, .12, lambda x, y: max([mid_(x, y)]+[g(x, y) for g in G]), dip=lambda x, y: .30 if math.hypot(x, y) < .72 else 0, rough=.04)]
    F += [hewn(.36, .26, .26+.05*(i % 3), polar(.80, 30*i+15), STONEL if i % 3 else STONE, (0, 0, 30*i+105), .10, .85, .04, seed=i) for i in range(12) if i not in (2, 3, 6, 7, 10, 11)]+[starfish((-.65, 1.95, .08), .13), limpet((.72, 1.45, .10), .08), limpet((2.05, -1.7, .10), .08, CREAM), starfish((-2.3, -.80, .09), .12, CORALL), kelp((-1.0, -1.45, .05), .3, 4, 4)]
    foot = join(F, "Foot"); wat = pool([polar(.80, 20*i) for i in range(18)], .22, WATER, WATERL)
    # the head: a soft dome with heavy lids and a bonnet of coral
    H = [fuse([ball(.60, (0, -.05, .95), KR, (1.05, .98, 1.12), 3), ball(.50, (0, .08, .50), KR, (1.15, 1.0, .8), 3), ball(.24, (.40, .30, .60), KR, (1, 1, .9), 2), ball(.24, (-.40, .30, .60), KR, (1, 1, .9), 2)], .075, lambda p, n: mix(KRD if p.z < .35 else KR, KRL, max(0, n.z)*.8+(.35 if noise.noise(p*5) > .33 and p.z > .8 else 0)), 1100, 3)]
    eyes = []
    for s in (1, -1):
        e = V((s*.33, .50, .70)); eyes += [ball(.155, e, "fff3c4", detail=2), ball(.060, e+V((s*.02, .125, -.01)), "20202c", (1.5, .7, .9), 1), ball(.018, e+V((s*.02-.03, .175, .035)), "ffffff", detail=1)]; H.append(place(ball(.180, (0, 0, 0), KRL, (1, 1, .60), 2), e+V((0, -.02, .085)), (-16, 0, 0)))
    H += [tube([(-.14, .60, .47), (0, .635, .44), (.14, .60, .47)], [.012, .018, .012], KRD, 5)]
    for i in range(13):          # the frilled bonnet
        a = math.radians(-20+220*i/12); q = V((math.cos(a)*.60, .06+math.sin(a)*.30*0-.10, .98+math.sin(a)*.62)); d = V((math.cos(a), .50, math.sin(a))); H += [aim(cone(.115, .20, (0, 0, 0), lambda p, n, i=i: mix(CORAL if i % 2 else CORALL, "ffd0b8", max(0, n.z)*.4), 6, bevel=0), q+d*.02, -d), aim(lathe([(.125, 0), (.15, .035), (.08, .06), (0, .05)], color=CORALL if i % 2 else CORAL, sides=7, bevel=0), q, d)]
    H += [tube([(math.cos(a)*.61, -.09, .98+math.sin(a)*.63) for a in (math.radians(-20+220*i/14) for i in range(15))], [.045]*15, "fff1dc", 6)]
    head = pivot(join(H+eyes, "Nurse"), (0, 0, .3)); st = [tube([(-.46, -.52, .10), (-.50, -.60, .8), (-.46, -.62, 1.45)], [.045, .038, .025], lit(DRIFT), 6)]; base = join([wat]+st, "Base"); parent(head, base); arms = []
    for k, P in enumerate(AR): o = pivot(join(arm_(P, ARM), "Arm%d" % (k+1)), rot(-120*k, "Z") @ V((0, .55, .2))); parent(o, base); arms.append(o)
    pn, kp = pennant((-.46, -.62, 1.36), .46, .22, 3, base, T=5.0, c=SEAD, trim="e8e0cc", ang=200); empty("Muzzle", (0, .72, .35), base)
    X = [pearl(.055, (math.cos(a)*.70, .0, .98+math.sin(a)*.72)) for a in (math.radians(-10+200*i/8) for i in range(9))]; l2h = join(X, "Lv2Bonnet"); parent(l2h, head)
    X = [pearl(.060, polar(.80, 30*i+15, .32)) for i in (0, 1, 4, 5, 8, 9)]+coral((.62, -.62, .10), .34, CORAL, 3, 4)+put(scallop(.24, (CREAM, CORAL), 7, .07), (.92, .10, .22), (-20, 0, -90)); l2 = join(X, "Lv2"); parent(l2, base)
    X = put([lathe([(.22, 0), (.25, .13), (.23, .13), (.20, .02)], (0, 0, 0), "gold", 10, bevel=0, kind="metal")]+[aim(cone(.055, .19, (0, 0, 0), "gold", 4, bevel=0, kind="metal"), polar(.23, 72*i, .11), polar(.25, 72*i, 1)) for i in range(5)]+[pearl(.04, polar(.245, 72*i+36, .08)) for i in range(5)], (.10, -.06, 1.56), (4, 12, 0)); l3 = join(X, "Lv3"); parent(l3, head)
    X = [x for i in (1, 4, 9) for q in [polar(.62, 30*i+40, .235)] for x in [lathe([(.10, 0), (.13, .012), (0, .02)], q, "5fa85a", 8, bevel=0)]+[ball(.045, q+UP*.05, "fff0c0", detail=1, kind="glow_window")]+[aim(cone(.028, .10, (0, 0, 0), "f6b8d0", 4, bevel=0), q+UP*.03, polar(1, 72*j, .8)) for j in range(5)]]; l3b = join(X, "Lv3Lilies"); parent(l3b, base)
    TI, T = 5.0, 3.6; idle = {head: {"loc": soft([(0, (0, 0, 0)), (1.25, (0, 0, .06)), (2.5, (0, 0, 0)), (3.75, (0, 0, .06)), (TI, (0, 0, 0))], TI, 4), "rot": soft([(0, (0, 0, 0)), (1.25, (0, 0, 5)), (3.75, (0, 0, -5)), (TI, (0, 0, 0))], TI, 4)}, **kp}
    fire = {head: {"loc": soft([(0, (0, 0, 0)), (.25, (0, 0, .10)), (.60, (0, 0, -.08)), (1.0, (0, 0, .02)), (T, (0, 0, 0))], T), "rot": soft([(0, (0, 0, 0)), (.25, (-5, 0, 0)), (.6, (6, 0, 0)), (1.2, (0, 4, 0)), (2.0, (0, -4, 0)), (2.8, (0, 3, 0)), (T, (0, 0, 0))], T)}, **loops(kp, T)}
    for k, o in enumerate(arms):
        Q = rot(-120*k, "Z"); d = Q @ V((0, 1, 0)); axis = lambda a: tuple(math.degrees(x) for x in (Q @ Euler((math.radians(a), 0, 0)).to_matrix() @ Q.transposed()).to_euler("XYZ")); lift = lambda K, T: [(t, axis(a)) for t, a in soft(K, T)]
        idle[o] = {"rot": lift([(0, 0), (.6+1.2*k, 0), (1.1+1.2*k, 2.5), (1.9+1.2*k, 0), (TI, 0)], TI)}; b = .04*k
        fire[o] = {"rot": lift([(0, 0), (.22+b, 5), (.34+b, 0), (T, 0)], T), "scale": soft([(0, 1), (.25+b, 1), (.58, .16), (2.55+b, .16), (3.05+b, 1.04), (3.3, 1), (T, 1)], T), "loc": soft([(0, (0, 0, 0)), (.25+b, (0, 0, 0)), (.60, tuple(d*-.35-UP*.55)), (2.5+b, tuple(d*-.35-UP*.55)), (3.05+b, (0, 0, 0)), (T, (0, 0, 0))], T)}
    built(S, idle, fire, T, TI)
def kraken_cradle_trim(T):
    m = {"A1": [], "B1": [], "A3": []}; up_ = lambda i, L: ((L[i+1]-L[i-1]).normalized())
    for k in range(3):
        L = line(arm_line(k), 40); m["A1_Arm%d" % (k+1)] = [aim(torus(ease(ARM, i/40)*1.05, .045, (0, 0, 0), "gold", seg=14, sides=6), L[i], up_(i, L)) for i in (9, 16)]
        q = L[38]; Q = rot(-120*k, "Z"); m["B1_Arm%d" % (k+1)] = [worm([q+Q @ V(p) for p in ((0, 0, 0), (.14, .02, .14), (.02, .0, .32), (-.20, -.02, .30), (-.24, 0, .10), (-.12, 0, .06))], [.075, .085, .075, .06, .04, .012], kskin, 8, 16)]+[aim(torus(.155, .040, (0, 0, 0), CORAL, seg=11, sides=5, kind="vc"), L[32], up_(32, L))]+[aim(cone(.03, .09, (0, 0, 0), CORALL, 4, bevel=0), L[32]+n*.18, n) for n in [(up_(32, L).cross(UP).normalized()*math.cos(a)+up_(32, L).cross(up_(32, L).cross(UP).normalized())*math.sin(a)).normalized() for a in (P2*i/6 for i in range(6))]]
    del m["A1"], m["B1"]; L = line(arm_line(0), 40); k_ = L[34]+V((.10, .05, .85)); b = MB(); F = [V((0, 0, .42)), V((.26, 0, .06)), V((0, 0, -.36)), V((-.26, 0, .06))]
    for i in range(4):
        for s in (1, -1): b.face((k_+V((0, .03*s, .06)), k_+F[i], k_+F[(i+1) % 4]), CORALL if i % 2 else "ffe0a0", (0, s, 0))
    m["A2_Arm1"] = [b.obj(), tube([k_-UP*.36, L[34]+V((.08, .03, .20)), L[34]], [.010]*3, "f2f0e6", 4)]+[place(cbox((.12, .02, .06), (0, 0, 0), c, (0, 25*s, 0), ch=0), k_+V((.03*s, 0, -.50-.13*i))) for i, (c, s) in enumerate(((CORAL, 1), (SEAL, -1), (CORAL, 1)))]
    e = V((.33, .69, .70)); m["B2_Nurse"] = [aim(torus(.185, .032, (0, 0, 0), "d9a94e", seg=16, sides=6), e, (0.05, 1, 0)), aim(lathe([(.17, 0), (.10, .03), (0, .04)], color="9ff0ff", sides=12, bevel=0, kind="glow_frost") if False else torus(.140, .012, (0, 0, 0), "8fe6ff", seg=14, sides=4, kind="glow_frost"), e+V((0, .015, 0)), (.05, 1, 0)), tube([e+V((.18, 0, -.05)), e+V((.28, -.10, -.25)), e+V((.36, -.30, -.10)), e+V((.36, -.46, .10))], [.012]*4, "d9a94e", 4, "metal")]
    P = [(.05, -.45, .20), (.10, -.66, .70), (.02, -.72, 1.35), (.18, -.72, 1.95), (.50, -.72, 2.12), (.62, -.72, 1.86), (.44, -.72, 1.72), (.36, -.72, 1.86)]; m["A3"] = arm_(P, [(0, .24), (.4, .20), (.7, .13), (.9, .07), (1, .03)], 28, 9)
    L = line(arm_line(1), 40); i = 12; q = L[i]; r = ease(ARM, i/40); d = up_(i, L); s = d.cross(UP).normalized(); w = s.cross(d); ch = [q+(s*math.cos(a)+w*math.sin(a))*(r+.035) for a in (P2*j/18 for j in range(18))]; m["B3_Arm2"] = [tube(ch+[ch[0]], [.028]*19, "4a525e", 5, "metal")]+[place(torus(.070, .022, (0, 0, 0), "59616e", (0, 0, 0), 7, 4), p, (90*(j % 2), 25*j, 0)) for j, p in enumerate(ch)]
    a = q+s*(r+.12)+UP*.10; a.z = .62; m["B3_Arm2"] += put([tube([(0, 0, .40), (0, 0, -.30)], [.040, .045], "59616e", 6, "metal"), torus(.075, .022, (0, 0, .46), "59616e", (90, 0, 0), 9, 5), tube([(-.18, 0, .30), (.18, 0, .30)], [.03, .03], "6b4a30", 6), tube([(-.27, 0, -.10), (-.20, 0, -.26), (0, 0, -.34), (.20, 0, -.26), (.27, 0, -.10)], [.012, .038, .045, .038, .012], "59616e", 6, "metal")], a, (0, 0, 60)); return m
# ================================================================ 4 the Sky Whale (made with its snout to -X, then turned onto its row)
WYAW = -30; WH = V((0, 0, 1.42)); BK, BKL, BKD = "2c5a9c", "5a92d4", "1b3a6b"; BELLY = "f3ead0"; WR = [(-3.72, .10), (-3.62, .42), (-3.35, .66), (-2.9, .84), (-2.3, .96), (-1.5, 1.0), (-.6, .95), (.3, .80), (1.2, .58), (2.0, .38), (2.6, .27), (2.8, .20), (2.98, .05)]
wr = lambda x: float(smooth(WR, x)[0]); wz = lambda x: .10*max(0, x)**1.5*.5
wall = lambda x, b, k=1.0: V((x, math.cos(b)*wr(x)*k, math.sin(b)*wr(x)*.80*k+wz(x)))          # a point of its skin: how far along, which way round (90 degrees = the back)
BKS, PALE = "3f6fa6", "a9cbe0"
def whale_skin(x, a):
    """Dark along the spine, blue on the flank, a light band above the water line, that line in waves, a cream belly under it."""
    t = -.20-.20*max(0, (x-.2)/2.4)+(.10 if x < -3.0 else 0)+.07*math.sin(x*4.1)+.05*math.sin(x*9.7+1); m = noise.noise(V((x*1.9, a*2.4, 1))); q = noise.noise(V((x*5.3, a*6, 4)))
    if a < t: return mul(mix(BELLY, "dcc8a0", .5+.5*q), 1.0)
    if a < t+.13: return mix(PALE, BKL, (a-t)/.13)
    return mul(mix(mix(BKL, BKS, min(1, (a-t-.13)/.30)), mix(BK, BKD, max(0, min(1, (a-.72)*4))), max(0, min(1, (a-.18)*2.2+.8*m))), 1+.16*q)
def slab_(x0, x1, n, sides=36):
    """A length of the whale. Its throat lies in pleats: every other strip of the belly sits deeper and is darker."""
    n = max(n, round((x1-x0)/.095)); mb = MB(); X = [x0+(x1-x0)*i/n for i in range(n+1)]; B = [P2*(k+.5)/sides for k in range(sides+1)]
    for x, y in zip(X, X[1:]):
        for k in range(sides):
            b, c = B[k], B[k+1]; m = (b+c)/2; pl = math.sin(m) < -.30 and max(x, y) < .55 and k % 2; f = .70 if pl else 1.0; g = lambda x, b: wall(x, b, .985 if pl and x < .4 else 1.0); q = [mul(whale_skin(u, math.sin(v)), f) for u, v in ((x, b), (x, c), (y, c), (y, b))]; mb.face((g(x, b), g(x, c), g(y, c), g(y, b)), q, wall(x, m, 2)-wall(x, m))
    for x, s in ((x0, -1), (x1, 1)): mb.face([wall(x, b) for b in B[:-1]], [whale_skin(x, math.sin(b)) for b in B[:-1]], (s, 0, 0))
    return mb.obj("vc", "slab")
def blade(P, c, top, low, thick, ribs):
    """A fin: a thin leaf with a worn pale rim, a dark middle and rays."""
    mb = MB(); n = len(P); T, L_ = c+UP*thick[0], c-UP*thick[1]
    for i in range(n):
        a, b = P[i], P[(i+1) % n]; a1, b1 = a.lerp(T, .11), b.lerp(T, .11); a2, b2 = a.lerp(T, .55), b.lerp(T, .55)
        mb.face((a, b, b1, a1), [mul(PALE, .82), mul(PALE, .82), BKL, BKL], UP); mb.face((a1, b1, b2, a2), [BKD, BKD, BK, BK], UP); mb.face((a2, b2, T), [BK, BK, BKS], UP); mb.face((a, b, L_), [mul(BELLY, .8), mul(BELLY, .8), mix(BKS, BELLY, .5)], -UP)
        if i in ribs: d = (P[i]-T); s = UP.cross(d).normalized()*.022; mb.face((T.lerp(P[i], .18)+UP*.012, T.lerp(P[i], .5)+s+UP*.012, T.lerp(P[i], .90)+UP*.010, T.lerp(P[i], .5)-s+UP*.012), BKL, UP)
    return mb.obj()
def fin(s, k=1.0, sail=False):
    """A side fin, spread out from the shoulder: outline in the plane, thicker in front, knobs and barnacles along its front edge."""
    O = [(-2.45, .60), (-2.58, .90), (-2.62, 1.20), (-2.55, 1.60), (-2.40, 1.92), (-2.16, 2.16), (-1.98, 2.17), (-1.88, 2.02), (-1.80, 1.80), (-1.72, 1.55), (-1.66, 1.10), (-1.62, .62)]; c = V((-2.1, 1.25*s, -.14)); P = [V((x, y*s, -.10-.16*(y-.6)/1.5)) for x, y in O]
    return join([blade(P, c, BKD, BELLY, (.10, .07), (2, 4, 5, 7, 9))]+[ball(.052-.006*i, P[1+i]+V((.02, 0, .01)), mix(BKS, PALE, .4), (1, 1.2, .8), 1) for i in range(5)]+[limpet(P[i]+V((.07+.05*j, .04*s*(j-1), .035)), .042, CREAM if j else CREAMD, (-.3, 0, 1)) for i, j in ((2, 0), (2, 1), (2, 2), (4, 0), (4, 1))], "fin")
def wput(L): return put(L, WH, (0, 0, WYAW))
WQ = rot(WYAW, "Z"); W4 = lambda p: WQ @ V(p)
OUT = [(-3.86, 0), (-3.80, .42), (-3.52, .74), (-3.10, .90), (-2.92, 1.30), (-2.86, 1.80), (-2.52, 2.30), (-1.92, 2.32), (-1.60, 1.85), (-1.42, 1.25), (-1.0, 1.02), (0, .92), (1.0, .78), (1.9, .62), (2.38, .80), (2.62, 1.40), (2.74, 2.10), (3.14, 2.36), (3.62, 2.02), (3.76, 1.45), (3.56, .82), (3.20, .30), (3.08, 0)]
def sling(x, w=.24, k=1.022):
    """A broad leather girth round the whale: lighter seams, stitches of cord, brass studs."""
    mb = MB(); N = 34; LE, LL_ = "7a4526", "b07a48"
    for i in range(N):
        a, b = P2*i/N, P2*(i+1)/N; m = (a+b)/2; o = wall(x, m, 2)-wall(x, m); g = lambda u, v, q=0: wall(x+w*u, v, k+q); f = 1+.10*math.sin(i*2.3)
        for u0, u1, c in ((-.5, -.36, LL_), (-.36, .36, LE), (.36, .5, LL_)): mb.face((g(u0, a), g(u0, b), g(u1, b), g(u1, a)), mul(c, f), o)
        for u in (-.29, .29): mb.face((g(u-.035, a+.03, .004), g(u-.035, b-.05, .004), g(u+.035, b-.05, .004), g(u+.035, a+.03, .004)), "e8d3a0", o)
    return [mb.obj()]+[ball(.034, wall(x, P2*(i+.5)/12, k+.012), "e0b04c", (1, 1, 1), 1, kind="metal") for i in range(12)]
def wicker(cx, z, a, b, h):
    """An open basket, woven: rods over and under, a thick plaited rim."""
    mb = MB(); O = [(-a, -b), (a, -b), (a, b), (-a, b)]; rows = 5; pts = []
    for (x0, y0), (x1, y1) in zip(O, O[1:]+O[:1]):
        n = max(5, round(math.hypot(x1-x0, y1-y0)/.10)); pts += [(x0+(x1-x0)*i/n, y0+(y1-y0)*i/n) for i in range(n)]
    n = len(pts); f = lambda i, j, o=0.0: (lambda q, e: V((cx+q[0]*e, q[1]*e, z+h*j/rows)))(pts[i % n], .90+.12*(j/rows)**.7+o)
    for i in range(n):
        for j in range(rows): t = (i+j) % 2; c = ("d6a75e", "a87436")[t]; o = .035 if t else 0; m = V((pts[i][0], pts[i][1], 0)); mb.face((f(i, j, o), f(i+1, j, o), f(i+1, j+1, o), f(i, j+1, o)), [mul(c, .72), mul(c, .85), mul(c, 1.12), c], m); mb.face((f(i, j, -.05), f(i+1, j, -.05), f(i+1, j+1, -.05), f(i, j+1, -.05)), "6e4a26", -m)
    mb.face([f(i, 0, -.04)+UP*.02 for i in range(n)], "7d5630", UP); R = [f(i, rows, .02) for i in range(n+1)]
    return [mb.obj(), tube(R, [.045]*(n+1), ROPE[0], 6)]+[tube([R[i]+UP*.03-V((.03, 0, 0)), R[i]+UP*.055, R[i+1]+UP*.02], [.018]*3, ROPE[1], 4) for i in range(0, n, 2)]
def sky_whale():
    S = "sky_whale"; full = [V((x, y, 0)) for x, y in OUT]+[V((x, -y, 0)) for x, y in OUT[-2:0:-1]]; full = [W4(p) for p in full]; full = [q for i in range(len(full)) for q in [full[i], None]]; n = len(full)
    pts = [p for p in full if p]; m = len(pts); ring_ = []
    for i in range(m):
        a, b, c, d = pts[(i-1) % m], pts[i], pts[(i+1) % m], pts[(i+2) % m]
        for u in (0, .5): ring_.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
    n = len(ring_); mb = MB(); nn = []
    for i in range(n): e = (ring_[(i+1) % n]-ring_[i-1]).normalized(); nn.append(V((e.y, -e.x, 0)))
    if nn[0].dot(W4((-1, 0, 0))) < 0: nn = [-x for x in nn]
    K = [(-.13, .10), (-.13, .22), (-.09, .27), (.03, .27), (.09, .20), (.12, -.03)]; cc = [mul(TEALD, 1.2), CREAMD, "fff6e0", CREAM, CREAMD, mul(CREAMD, .7)]
    for i in range(n):
        j = (i+1) % n; k = (.80, 1.04, .92, 1.0, .86)[(i*7) % 5]
        for (o0, z0), (o1, z1), c0, c1 in zip(K, K[1:], cc, cc[1:]): mb.face((ring_[i]+nn[i]*(o0-.10)+UP*z0, ring_[j]+nn[j]*(o0-.10)+UP*z0, ring_[j]+nn[j]*(o1-.10)+UP*z1, ring_[i]+nn[i]*(o1-.10)+UP*z1), [mul(c0, k), mul(c0, k), mul(c1, k), mul(c1, k)], (nn[i]*(1 if o1 > 0 else -1)+UP) if z1 < .27 or o1 < 0 else UP)
    wa = MB()
    ax_ = lambda p: (lambda x: W4((max(-3.5, min(2.95, x)), 0, .14)))(p.dot(W4((1, 0, 0))))
    for i in range(n):          # the water, from the shore to the middle line of the whale: between the flukes there is none
        a, b = ring_[i]+UP*.14, ring_[(i+1) % n]+UP*.14; c, d = ax_(b), ax_(a); f_ = lambda p, q, k: p.lerp(q, k)
        for k0, k1, c0, c1 in ((0, .35, WATERL, WATER), (.35, 1, WATER, mul(WATER, .72))): wa.face((f_(a, d, k0), f_(b, c, k0), f_(b, c, k1), f_(a, d, k1)), [c0, c0, c1, c1], UP)
    foot = join([mb.obj(), wa.obj()], "Foot"); pq = W4((-3.62, .98, 0))
    B = [lathe([(.12, 0), (.10, .10), (.075, .55), (.12, .62), (.10, .70), (0, .74)], pq, lambda p, k: mul(BRONZE, 1.2 if k.z > .3 else .9), 9, bevel=0, kind="metal")]+[torus(.15, .030, W4((-3.30, 1.22, .05+.05*i)), ROPE[i % 2], (0, 0, 30*i), 11, 5, "vc") for i in range(3)]+[starfish(W4((.35, 1.12, .02)), .12), limpet(W4((-.6, -1.25, .0)), .08), limpet(W4((1.5, 1.05, .0)), .07, CREAM)]+[kelp(W4((x, y, .0)), .30, 4, sd) for x, y, sd in ((-3.62, -.9, 3), (.9, 1.0, 5), (.1, 1.08, 6), (2.55, -.98, 7), (-1.35, -1.38, 8))]+[ball(.06, W4((x, y, .03)), STONEL, (1.2, 1, .6), 1) for x, y in ((-.3, 1.30), (.1, -1.15), (1.3, -1.02))]
    base = join(B, "Base"); wh = empty("Whale", WH, base); E = [slab_(-3.72, .55, 45)]
    for s in (1, -1): E += [ball(.115, (-2.98, s*.80, -.02), BKD, (1.1, .55, 1), 2), ball(.080, (-3.0, s*.84, -.02), "fff8e6", (1, .6, 1), 1), ball(.050, (-3.01, s*.875, -.015), "1c2230", (1, .5, 1), 1), tube([(-3.62, s*.30, -.16), (-3.35, s*.62, -.23), (-3.05, s*.80, -.24), (-2.85, s*.87, -.16)], [.014, .020, .020, .010], BKD, 5)]
    # what the years have left on it: rows of pale spots, barnacles, the marks of teeth, folds round the eye
    R = random.Random(9); D_ = lambda x: -2.62 < x < -1.20
    for q, b in enumerate((38, 58, 76, 104, 122, 142)):
        for i in range(13):
            x = -3.42+.31*i+.15*(q % 2)
            if x < .45 and not (D_(x) and 48 < b < 132): E.append(disc(wall, x, math.radians(b+R.uniform(-3, 3)), (.030+.030*R.random())*(1.25 if q % 5 else 1), mix(PALE, "dcecf2", R.random()*.6), 7))
    E += crust(wall, -3.40, math.radians(80), 8, .085, 1)+crust(wall, -3.22, math.radians(128), 6, .070, 2)+crust(wall, -.55, math.radians(52), 7, .080, 3)+crust(wall, .05, math.radians(118), 6, .070, 4)+crust(wall, -3.30, math.radians(28), 6, .065, 5)+crust(wall, -.9, math.radians(152), 5, .06, 6)
    E += [gash(wall, [(-.95+.17*k+.55*t, math.radians(112+42*t)) for t in (0, .2, .4, .6, .8, 1)], .040, "e6d3cd") for k in range(3)]+[gash(wall, [(-3.25+.62*t, math.radians(44+18*t)) for t in (0, .25, .5, .75, 1)], .034, "e6d3cd"), gash(wall, [(-.30+.42*t, math.radians(24+30*t)) for t in (0, .25, .5, .75, 1)], .034, "e6d3cd")]
    E += [gash(wall, [(-3.0+q*math.cos(t), (0 if s > 0 else math.pi)+s*(.02+q*1.15*math.sin(t))) for t in (math.radians(20+28*i) for i in range(6))], .016, BKL, BKD) for s in (1, -1) for q in (.16, .21)]
    body = join(wput(E), "Body"); body = pivot(body, WH); parent(body, wh); FI = {}
    for s, nm in ((1, "FinL"), (-1, "FinR")): p = WH+W4((-2.05, s*.70, -.12)); FI[nm] = pivot(join(wput([fin(s)]), nm), p); parent(FI[nm], wh)
    t1 = pivot(join(wput([slab_(.45, 1.95, 7)]+[disc(wall, x, math.radians(b), .045-.008*x, PALE, 6) for x in (.7, 1.0, 1.3, 1.6, 1.85) for b in (62, 88, 114)]+[gash(wall, [(.75+.7*t, math.radians(60-50*t)) for t in (0, .25, .5, .75, 1)], .034, "e6d3cd")]+crust(wall, 1.35, math.radians(140), 5, .055, 8)), "Tail1"), WH+W4((.55, 0, wz(.55)))); parent(t1, wh); fl = []; z = wz(2.6)
    for s in (1, -1):
        O = [(2.45, .0), (2.55, .45), (2.70, 1.25), (2.82, 1.68), (2.98, 2.02), (3.30, 2.12), (3.33, 1.86), (3.42, 1.55), (3.33, 1.22), (3.36, .85), (3.20, .55), (3.12, .28), (3.0, 0)]; P = [V((x, y*s, z+.10*(y/2)**2)) for x, y in O]; fl.append(blade(P, V((2.90, s*.80, z+.05)), BKD, BELLY, (.09, .06), (2, 4, 7, 9, 11))); fl += [limpet(P[i]+V((.08, 0, .045)), .045, CREAM) for i in (2, 3)]
    t2 = pivot(join(wput([slab_(1.85, 2.97, 4)]+fl), "Tail2"), WH+W4((1.95, 0, wz(1.95)))); parent(t2, t1)
    hoop_ = lambda x, r=.045, c=BRONZE, k=1.03: worm([V((x, math.cos(a)*wr(x)*k, math.sin(a)*wr(x)*.80*k+wz(x))) for a in (P2*i/22 for i in range(23))], [r]*23, lambda u, a: mul(c, 1.0+.25*max(0, a)), 6, 0, kind="metal", up=(1, 0, 0))
    ha = sling(-2.62)+sling(-1.25)
    # the saddle cloth with its hem, the basket upon it, its cords down to the girths, a net over each flank
    cl_ = MB(); A_ = [math.radians(46+88*i/14) for i in range(15)]; U_ = [-2.47+1.07*i/8 for i in range(9)]
    for i, (u, v) in enumerate(zip(U_, U_[1:])):
        for j, (a, b) in enumerate(zip(A_, A_[1:])): e = j in (0, 13) or i in (0, 7); c = "f0dcb0" if e else (CORALD, mul(CORALD, .82))[(i+j) % 2] if j not in (2, 11) else TEAL; cl_.face((wall(u, a, 1.035), wall(v, a, 1.035), wall(v, b, 1.035), wall(u, b, 1.035)), c, wall(u, (a+b)/2, 2)-wall(u, (a+b)/2))
    for a in (A_[0], A_[-1]):
        for u, v in zip(U_, U_[1:]): d = math.radians(-9 if a < 1.5 else 9); cl_.face((wall(u, a, 1.036), wall(v, a, 1.036), wall((u+v)/2, a+d, 1.045)), ["e0b04c", "e0b04c", "a87830"], wall(u, a, 2)-wall(u, a))
    zq = wr(-1.93)*.80; ha += [cl_.obj()]+wicker(-1.93, zq-.03, .37, .30, .36)+[torus(.13, .034, (-2.10, .10, zq+.06+.055*k), ROPE[k % 2], seg=11, sides=5, kind="vc") for k in range(4)]+[tube([(-1.98, -.16, zq+.30), (-1.62, -.12, zq+.30)], [.085, .085], lambda q, n: mul(CREAM, 1.05 if n.z > 0 else .8), 8), ball(.12, (-1.72, .13, zq+.20), "a98a54", (1, 1, 1.1), 2)]
    ha += [tube([(-1.93+sx*.35, sy*.29, zq+.30), wall(-1.93+sx*.62, math.radians(90-sy*30), 1.05)], [.020, .020], ROPE[0], 5) for sx in (1, -1) for sy in (1, -1)]
    for s in (1, -1):
        b_ = lambda q: math.radians(90-s*(52+46*q)); X_ = [-2.48+1.09*i/6 for i in range(7)]
        ha += [tube([wall(X_[i]+(X_[1]-X_[0])*m*t, b_(t/4), 1.035) for t in range(5) if 0 <= i+m*t <= 6], [.017]*sum(0 <= i+m*t <= 6 for t in range(5)), ROPE[(m+1)//2], 4) for m in (1, -1) for i in range(7) if sum(0 <= i+m*t <= 6 for t in range(5)) > 1]+[tube([wall(x, b_(1), 1.04) for x in X_], [.028]*7, ROPE[0], 5)]+[ball(.060, wall(X_[i], b_(1.12), 1.05), (CORAL, CREAM)[i % 2], detail=1) for i in range(1, 6, 2)]
    ha += [tube([(x, s*wr(x)*1.03*.80, .80*wr(x)*.62) for x in (-2.62, -2.2, -1.7, -1.25)], [.035]*4, lit("7a4a2c"), 5) for s in (1, -1)]+[torus(.10, .028, (-2.62, wr(-2.62)*1.05, -.05), BRONZE, (90, 0, 0), 10, 5)]
    h_ = pivot(join(wput(ha), "Harness"), WH); parent(h_, wh); a_ = WH+W4((-2.62, wr(-2.62)*1.05, -.12)); b_ = pq+UP*.64; ro = pivot(join([tube([a_, a_.lerp(b_, .5)-UP*.16, b_], [.030]*3, ROPE[0], 6), torus(.12, .03, b_-UP*.02, ROPE[1], seg=10, sides=5, kind="vc")], "Rope"), b_); parent(ro, base)
    pn, kp = pennant(pq+UP*1.12, .46, .17, 3, base, T=6.0, c=SEA, trim="gold", ang=215); pole = join([tube([pq+UP*.6, pq+UP*1.24], [.022, .015], lit(DRIFTL), 5)], "Pole"); parent(pole, base); empty("Muzzle", WH+W4((-1.3, 0, -.85)), wh)
    X = [hoop_(-2.62, .070, "e0b04c", 1.05), hoop_(-1.25, .070, "e0b04c", 1.05), hoop_(-.10, .060, "e0b04c", 1.05)]+[place(lathe([(.11, 0), (.09, .035), (0, .045)], color="e0b04c", sides=8, bevel=0, kind="metal"), (x, 0, wr(x)*.80*1.05+.05)) for x in (-2.62, -.10)]+[limpet((x, s*wr(x)*.82, -.80*wr(x)*.50), .08, CREAM, (0, s, -.6)) for x, s in ((-3.2, 1), (-3.0, -1), (-.8, 1), (-.4, -1))]; l2 = join(wput(X), "Lv2"); parent(l2, wh)
    # level 3: a small golden pavilion on its back, lanterns at its corners
    zb = wr(-1.75)*.80; X = [cbox((1.02, .86, .10), (-1.93, 0, zb-.05), "8a5a34", ch=.02)]+[rail((-1.93+sx*.42, sy*.35, zb), (-1.93+sx*.42, sy*.35, zb+.62), .06, .06, "e9c25a", 1) for sx in (1, -1) for sy in (1, -1)]
    R_ = MB(); r0 = [V((-1.93+sx*.62, sy*.54, zb+.58)) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; r1 = [V((-1.93+sx*.26, sy*.20, zb+.86)) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; tp = V((-1.93, 0, zb+1.12))
    for i in range(4):          # red and cream in stripes, a scalloped hem
        j = (i+1) % 4; o = (r0[i]+r0[j])/2-V((-1.93, 0, zb+.58)); M_ = 7
        for q in range(M_):
            u, v = q/M_, (q+1)/M_; c, h = ((CORAL, CORALL), ("f3e2bd", "fff4da"))[q % 2]; a, b, d, e = r0[i].lerp(r0[j], u), r0[i].lerp(r0[j], v), r1[i].lerp(r1[j], v), r1[i].lerp(r1[j], u); R_.face((a, b, d, e), [mul(c, .82), mul(c, .82), c, c], o+UP); R_.face((e, d, tp), [c, c, h], o+UP); m = (a+b)/2-UP*.12+o*.02; [R_.face((a, b, m), [c, c, mul(c, .75)], o*k) for k in (1, -1)]
        R_.face((r0[i], r0[j], r1[j]), CORALD, -UP)
    X += [R_.obj()]+[tube([r0[i], r0[(i+1) % 4]], [.032, .032], "gold", 5, "metal") for i in range(4)]+[tube([r0[i], r1[i], tp], [.024]*3, "gold", 5, "metal") for i in range(4)]+[ball(.075, tp+UP*.05, "gold", detail=2, kind="metal")]+[ball(.062, r0[i]-UP*.12, "ffd98a", (1, 1, 1.2), 1, kind="glow_window") for i in range(4)]; l3 = join(wput(X), "Lv3"); parent(l3, wh)
    X = [pearl(.070, ring_[i]+UP*.31-nn[i]*.12) for i in range(0, n, 6)]; l3b = join(X, "Lv3Kerb"); parent(l3b, base); X = [c_ for x, y in ((.55, 1.0), (.55, -1.0), (-3.35, -.98)) for c_ in coral(W4((x, y, .02)), .32, CORAL if y > 0 else CORALL, int(x*7), 3)]; l2b = join(X, "Lv2Kerb"); parent(l2b, base)
    Y = lambda K, T: frame_keys(WYAW, K, T); TI, T = 6.0, 3.4; tail = lambda a, o=0: [(0, (0, -a*math.sin(o), 0)), (1.5, (0, a, 0)), (3, (0, 0, 0)), (4.5, (0, -a, 0)), (TI, (0, -a*math.sin(o), 0))]
    idle = {wh: {"loc": soft([(0, (0, 0, 0)), (1.5, (0, 0, .13)), (3, (0, 0, 0)), (4.5, (0, 0, .13)), (TI, (0, 0, 0))], TI, 4)}, t1: {"rot": Y(tail(5), TI)}, t2: {"rot": Y([(0, (0, 0, 0)), (1.0, (0, -6, 0)), (2.2, (0, 11, 0)), (3.6, (0, -4, 0)), (5.0, (0, -11, 0)), (TI, (0, 0, 0))], TI)}, FI["FinL"]: {"rot": Y([(0, (0, 0, 0)), (1.5, (9, 0, 0)), (3, (0, 0, 0)), (4.5, (9, 0, 0)), (TI, (0, 0, 0))], TI)}, FI["FinR"]: {"rot": Y([(0, (0, 0, 0)), (1.5, (-9, 0, 0)), (3, (0, 0, 0)), (4.5, (-9, 0, 0)), (TI, (0, 0, 0))], TI)}, **kp}
    # the way through the air is the game's own (sky_whale.gd): here only what its body does
    fire = {t1: {"rot": Y([(0, (0, 0, 0)), (.12, (0, -10, 0)), (.35, (0, 15, 0)), (.60, (0, -13, 0)), (.85, (0, 14, 0)), (1.05, (0, -12, 0)), (1.40, (0, -4, 0)), (1.50, (0, 8, 0)), (2.0, (0, 0, 0)), (2.4, (0, -9, 0)), (2.8, (0, 8, 0)), (T, (0, 0, 0))], T)}, t2: {"rot": Y([(0, (0, 0, 0)), (.18, (0, -14, 0)), (.42, (0, 22, 0)), (.68, (0, -20, 0)), (.92, (0, 20, 0)), (1.10, (0, -20, 0)), (1.42, (0, -12, 0)), (1.52, (0, 14, 0)), (2.0, (0, 0, 0)), (2.5, (0, -14, 0)), (2.9, (0, 12, 0)), (T, (0, 0, 0))], T)},
        body: {"scale": soft([(0, 1), (1.36, 1), (1.42, (1.06, 1.06, .76)), (1.62, (.98, .98, 1.05)), (1.85, 1), (T, 1)], T, 1)}, h_: {"scale": soft([(0, 1), (1.36, 1), (1.42, (1.06, 1.06, .76)), (1.62, (.98, .98, 1.05)), (1.85, 1), (T, 1)], T, 1)}, ro: {"scale": [(0, 1), (.10, 1), (.14, .001), (3.15, .001), (3.3, 1), (T, 1)]}, **loops(kp, T, 1)}
    for s, nm in ((1, "FinL"), (-1, "FinR")): fire[FI[nm]] = {"rot": Y([(t, (s*a, 0, 0)) for t, a in ((0, 0), (.3, 18), (.55, -10), (.8, 16), (1.05, 30), (1.38, 34), (1.46, -14), (1.7, 0), (2.4, 12), (2.8, -6), (T, 0))], T)}
    built(S, idle, fire, T, TI)
def sky_whale_trim(T):
    m = {}; hb = lambda x, r, c, k: worm([V((x, math.cos(a)*wr(x)*k, math.sin(a)*wr(x)*.80*k)) for a in (math.radians(192+156*i/14) for i in range(15))], [r]*15, c, 6, 0, kind="metal" if c == "gold" else "vc", up=(1, 0, 0))
    b = MB()
    for i in range(9):          # A1: broad pale plates under the belly
        for j in range(5):
            x0, x1 = -1.95+.17*j, -1.95+.17*j+.15; a0, a1 = (math.radians(200+140*q/9) for q in (i, i+1)); g = lambda x, a, k=1.075: V((x, math.cos(a)*wr(x)*k, math.sin(a)*wr(x)*.80*k)); b.face((g(x0, a0), g(x1, a0, 1.10), g(x1, a1, 1.10), g(x0, a1)), ["fffaf0", "f0e0bc", "f0e0bc", "fffaf0"], g(-1.7, (a0+a1)/2))
    m["A1_Whale"] = wput([b.obj(), hb(-2.0, .045, "gold", 1.09), hb(-1.10, .045, "gold", 1.10)]); m["B1_FinL"], m["B1_FinR"] = [], []
    for s, nm in ((1, "L"), (-1, "R")):
        f = MB(); A = [V((-2.12, s*(.98+.30*i), -.02-.03*i)) for i in range(4)]; top = [p+V((.10+.05*math.sin(i*1.4), 0, .60-.09*i)) for i, p in enumerate(A)]
        for i in range(3):
            for o in (1, -1): f.face((A[i], A[i+1], top[i+1], top[i]), [SEAL, SEAL, "9cc8f4", "9cc8f4"] if i % 2 else ["f0f4f6", "f0f4f6", SEAL, SEAL], (o, 0, 0))
        m["B1_Fin"+nm] = wput([f.obj()]+[tube([A[i]-UP*.05, top[i]+UP*.05], [.020, .013], lit(DRIFTL), 5) for i in (0, 3)]+[tube([top[0], top[3]], [.012, .012], ROPE[0], 4)])
    m["A2_Tail1"] = wput([ball(.17+.04*(i % 3), (1.52+.05*(i % 2), math.cos(a)*.66, wz(1.5)+math.sin(a)*.58), lambda q, n: mix("b9cbe2", "ffffff", max(0, min(1, .55+.6*n.z))), (1, 1, .85), 2) for i, a in ((i, P2*i/8) for i in range(8))])
    R = random.Random(3); L = []
    for i in range(12): x = R.uniform(-3.3, -1.1); a = math.radians(R.uniform(215, 325)); n = V((0, math.cos(a), math.sin(a)*1.2)).normalized(); L.append(limpet((x, math.cos(a)*wr(x)*.985, math.sin(a)*wr(x)*.80*.985), .115, "59616e", n))
    for y in (-.42, -.14, .14, .42): L.append(aim(lathe([(.10, -.02), (.07, .10), (.03, .16), (0, .13)], color=lit("6b7482", 1.25, .8), sides=7, bevel=0, kind="metal"), (-3.48, y, -.22), (-.8, y, -.7)))
    for s in (1, -1): L += [limpet((x, s*wr(x)*.93, -.80*wr(x)*.36), .12, "59616e", (0, s, -.4)) for x in (-2.35, -1.75, -.85)]
    m["B2_Whale"] = wput(L)
    c = V((-.55, -1.85, -.35)); k = .27; sm = worm([V((-3.6+.65*i, 0, wz(-3.6+.65*i)))*k for i in range(10)], [wr(-3.6+.65*i)*k*1.12 for i in range(10)], lambda u, a: whale_skin(-3.6+5.9*u, a), 12, 0, flat=.85); fl = MB()
    for s in (1, -1):
        for q, up_ in (([(2.35, 0), (2.7, 1.3), (3.3, 1.9), (3.35, .8), (3.0, 0)], 1), ([(-2.5, .7), (-2.5, 1.7), (-2.0, 2.0), (-1.6, .8)], 1)):
            P = [V((x, y*s, wz(2.4)+.05 if q[0][0] > 0 else -.25))*k for x, y in q]; [fl.face([p+UP*o for p in P], [BK if o > 0 else BKD]*len(P), UP*o) for o in (.012, -.012)]
    m["A3_Whale"] = wput(put([sm, fl.obj()]+[ball(.036, (-3.0*k, s*.83*k*1.05, .0), "fff8e6", detail=1) for s in (1, -1)]+[ball(.022, (-3.06*k, s*.92*k*1.05, .0), "1c2230", detail=1) for s in (1, -1)], c, (0, 0, 8), 1.2))
    an = [tube([(0, 0, .30), (0, 0, -.30)], [.045, .05], BRONZE, 7, "metal"), torus(.085, .026, (0, 0, .37), BRONZE, (90, 0, 0), 10, 5), tube([(-.22, 0, .20), (.22, 0, .20)], [.035, .035], "7a4a2c", 6), tube([(-.32, 0, -.06), (-.24, 0, -.24), (0, 0, -.34), (.24, 0, -.24), (.32, 0, -.06)], [.012, .045, .055, .045, .012], BRONZE, 6, "metal")]; q = V((-3.12, 0, -.80*wr(-3.12)-.42)); m["B3_Whale"] = wput(put(an, q-UP*.02, (0, 0, 60), 1.0)+[place(torus(.052, .017, (0, 0, 0), "8a6a3a", (0, 0, 0), 7, 4), (-3.12, 0, q.z+.40+.075*i), (90*(i % 2), 0, 90)) for i in range(3)]); return m
# ================================================================ the crab of the Sea Change
def crab():
    B = [ball(.26, (0, 0, .27), lambda p, n: mix(CORAL, CORALL, max(0, n.z)) if n.z > -.2 else col("ffd9b8"), (1.25, .95, .62), 2)]+[ball(.024, (x, y, .425-.25*abs(x)), "ffe0c8", (1, 1, .5), 1) for x, y in ((.0, .02), (.12, -.07), (-.12, -.07), (.15, .08), (-.15, .08))]
    for s in (1, -1): B += [tube([(s*.09, .20, .36), (s*.10, .25, .50)], [.022, .018], CORAL, 5), ball(.048, (s*.10, .255, .53), "ffffff", detail=1), ball(.026, (s*.10, .295, .54), "1c2230", detail=1)]
    base = join(B, "Body"); base = pivot(base, (0, 0, .2)); K = {}; W = {}; T = .6
    for s, n_ in ((1, "R"), (-1, "L")):
        for i in range(3): y = .12-.13*i; o = pivot(join([tube([(s*.27, y, .24), (s*.42, y*1.5, .30), (s*.52, y*1.9, .01)], [.035, .030, .010], lit(CORALD, 1.2, .9), 5)], "Leg%s%d" % (n_, i+1)), (s*.27, y, .24)); parent(o, base); ph = P2*(i/3+(0 if s > 0 else .5)); W[o] = {"rot": [(T*k/8, (18*math.sin(P2*k/8+ph), 0, 14*math.cos(P2*k/8+ph))) for k in range(9)]}; K[o] = {"rot": [(0, (0, 0, 0)), (1, (0, s*3, 0)), (2, (0, 0, 0))]}
        c = pivot(join([tube([(s*.24, .16, .26), (s*.38, .30, .30)], [.045, .040], CORAL, 6), ball(.115, (s*.40, .40, .32), CORAL, (.85, 1.15, .7), 2), aim(cone(.055, .17, (0, 0, 0), CORALL, 5, bevel=0), (s*.44, .46, .33), (s*.1, 1, .1)), aim(cone(.045, .14, (0, 0, 0), CORALL, 5, bevel=0), (s*.34, .47, .33), (s*-.25, 1, .1))], "Claw"+n_), (s*.24, .16, .26)); parent(c, base); W[c] = {"rot": [(T*k/8, (6+8*math.sin(P2*k/8+(0 if s > 0 else 3.1)), 0, 0)) for k in range(9)]}; K[c] = {"rot": [(0, (0, 0, 0)), (.5, (22, 0, 0)), (1, (0, 0, 0)), (2, (0, 0, 0))]}
    W[base] = {"loc": [(T*k/8, (0, 0, .015+.015*math.sin(P2*k/4))) for k in range(9)], "rot": [(T*k/8, (0, 5*math.sin(P2*k/8), 0)) for k in range(9)]}; K[base] = {"loc": [(0, (0, 0, 0)), (1, (0, 0, .015)), (2, (0, 0, 0))]}
    clip("walk", T, W, loop=True); clip("idle", 2.0, K, loop=True); shade_scene(ao=.4, reach=.4); export("units", "crab")
    if any(a.startswith("--see") for a in sys.argv): cpu(8, 4); pose("walk", .2); bpy.context.view_layer.update(); shot("sea_crab_1", (0, 0, .3), 3.2, 150, 35, (560, 440)); print("OK pictures crab")
def kraken_arm():          # what comes out of the ground under him whom the Kraken holds: up behind him, once round his middle, the tip before his chest (tide.gd, grip)
    P = [V((.10, -.66, -.35)), V((.06, -.60, .10)), V((-.10, -.50, .42))]+[V((math.sin(a)*.42, -math.cos(a)*.42, .46+.34*i/9)) for i, a in enumerate(math.radians(-25-36*j) for j in range(10))]+[V((.18, -.52, .96)), V((.10, -.62, 1.16)), V((.00, -.54, 1.26)), V((.02, -.44, 1.18))]
    X = arm_(P, [(0, .24), (.2, .19), (.5, .13), (.8, .08), (1, .025)], 38, 9)+[ball(.10, (math.cos(a)*.34, -.60+math.sin(a)*.30, .02), SAND, (1.3, 1.1, .55), 1) for a in (P2*i/7 for i in range(7))]
    join(X, "Arm"); shade_scene(ao=.35, reach=.4, ground=False); export("units", "kraken_arm")
    if any(a.startswith("--see") for a in sys.argv): cpu(8, 4); shot("sea_kraken_arm_1", (0, 0, .5), 3.0, 150, 35, (560, 440)); print("OK pictures kraken_arm")
TRIMS = dict(whirlpool_ring=whirlpool_ring_trim, gulper_serpent=gulper_serpent_trim, kraken_cradle=kraken_cradle_trim, sky_whale=sky_whale_trim)
if __name__ == "__main__": run(globals(), ["whirlpool_ring", "gulper_serpent", "kraken_cradle", "sky_whale", "crab", "kraken_arm"])
