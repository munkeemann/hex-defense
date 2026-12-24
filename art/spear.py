"""Spear Thrower, the Humans' small tower with a boy on it: a round plinth of cream stone, four oak posts, a square plank deck; on it a squire who hurls spears to the north and takes a new one from the rack behind him.
    python art/build.py spear.py [--only=tower,proj]             the tower and what flies (proj_spear)
    python art/build.py trim_a.py --only=spear_thrower --check    its six upgrade parts (spear_trim below)
    python art/build.py look.py --out=x "--put=spear_thrower@0,0+3^aba" --anim=fire --times=0,.07,.18,.3,.7
Head = the turntable under his feet (the rack is straight behind it, so he meets a spear whichever way he looked). On it: Squire > LegL LegR Torso > Skull ArmL>ForeL ArmR>ForeR>Spear. Muzzle = the spear's tip at .18 s.
Mate... = the same joints without a body: the second squire (A3) hangs on them. In "fire" he only draws and holds; in "fire2" both throw (Muzzle2 = his spear's tip).
Everybody is made in the pose he waits in, so a joint at rest has no turn: the game and trim_a hang parts on by that."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
from footing import pave, TOP, shade_big
import units as U, craft
M = dict(c="f7f2e8", low="marble_shade"); OAK, OAKD, OAKL = "84572f", "5f3d23", "b9854f"; STEEL = "c3cedc"; ASH = "e0b577"
D, S = 1.45, .60          # top of the deck, half its side
Q0 = .42                  # where the posts stand
AT = V((.13, .22, D)); MATE = V((-.35, .18, D))          # the two squires
HIP, SHO, L1, L2 = .27, V((.135, 0, .245)), .155, .155          # hip height, shoulder above the hip, upper arm, forearm to the palm
T, TI = 1.5, 2.4
hx = lambda r, a, z=0.0: V((r*math.cos(math.radians(a)), r*math.sin(math.radians(a)), z))
def put(L, at=(0, 0, 0), rot=(0, 0, 0), k=1.0): return [place(o, at, rot, k) for o in L if o]
lit = lambda c, a=1.2, b=.86: (lambda p, n: mul(c, a if n.z > .25 else b))
def rail(p, q, w=.05, h=.045, c=OAKL, seed=1, up=UP):
    """A plain squared timber, 12 triangles: rails, struts, small posts."""
    p, q = V(p), V(q); z = (q-p).normalized(); up = V(up); x = z.cross(up if abs(z.dot(up)) < .98 else V((0, 1, 0))).normalized(); y = x.cross(z); c = tone(c, .08, .7, random.Random(seed)); mb = MB(); F = lambda e, i: e+x*(w/2*(1 if i in (0, 1) else -1))+y*(h/2*(1 if i in (1, 2) else -1))
    for i in range(4): j = (i+1) % 4; n = (F(p, i)+F(p, j))/2-p; mb.face((F(p, i), F(p, j), F(q, j), F(q, i)), mul(c, 1.28 if n.normalized().z > .5 else .72 if n.normalized().z < -.5 else 1.0 if n.x+n.y < 0 else .88), n)
    for e, s in ((p, -1), (q, 1)): mb.face([F(e, i) for i in range(4)], mix(c, "wood_light", .6), z*s)
    return mb.obj()
def beam(p, q, w=.07, h=None, c=OAKD, up=UP, cuts=2, rings=True, seed=1): return craft.beam(p, q, w, h, c, up, cuts, rings, seed) if cuts else rail(p, q, w, h or w, c, seed, up)
def knob(p, r=.062, h=.07, c=OAKL, kind="vc"): return place(cone(r, h, (0, 0, 0), c, 4, bevel=0, kind=kind, spin=.5), p)
# ================================================================ a spear
def spear(back=.46, tip=.52, r=.0165, k=1.0, band="royal", iron=False, c=ASH):
    """A throwing spear along +Y, the hand at the origin: ash shaft, long steel leaf (k = its size), a gold collar, a blue binding where one holds it. iron = bound with iron rings."""
    hl = .23*k; w = .046*k; a = tip-hl; P = [tube([(0, -back, 0), (0, a+.02, 0)], [r*.85, r], lit(c), 5), tube([(0, a-.035, 0), (0, a+.02, 0)], [r*1.7, r*1.45], "gold", 5, "metal")]; mb = MB(); A, B = V((0, a, 0)), V((0, tip, 0))
    for s in (1, -1):
        for u in (1, -1): e, q = V((s*w, a+hl*.33, 0)), V((0, a+hl*.36, u*w*.42)); mb.face((A, e, q), mul(STEEL, .9), (s, -1, u)); mb.face((e, B, q), mul(STEEL, 1.35 if u > 0 else .95), (s, .3, u))
    P.append(mb.obj("metal"))
    if band: P.append(tube([(0, -.055, 0), (0, .055, 0)], [r*1.35, r*1.35], lit(band, 1.25, .95), 5))
    if iron: P += [tube([(0, y-.018, 0), (0, y+.018, 0)], [r*1.35, r*1.35], "iron", 5, "metal") for y in (-back+.03, -back*.55, a-.12)]
    return P
def stand(L, p, d): return [aim(place(o, rot=(90, 0, 0)), p, d) for o in L]          # +Y of a spear along d
# ================================================================ the squire: his parts, each with its joint at the origin, facing +Y
def ring(z, rx, ry, N=12): return [V((math.cos(2*math.pi*(i+.5)/N)*rx, math.sin(2*math.pi*(i+.5)/N)*ry, z)) for i in range(N)]
def tabard(R, hem=0, c="royal"):
    """A blue coat through rings [(z, rx, ry)], a gold stripe down breast and back."""
    mb = MB(); G = [ring(*r) for r in R]; N = 12
    for j in range(len(G)-1):
        for i in range(N): q = (i+1) % N; gold = i in (2, 8) or j < hem; k = (1.12 if i % 2 else .9)*(.9+.05*j); mb.face((G[j][i], G[j][q], G[j+1][q], G[j+1][i]), mul("f0b93a" if gold else c, k if not gold else 1.0), (G[j][i]+G[j][q])*.5-V((0, 0, (G[j][i]).z)))
    return spare(mb.obj())
def body(hair="8a4f22", cap=None):
    """{part: its pieces}. A boy: big head, a mop of hair, cream sleeves, blue tabard, brown hose."""
    P = {"Squire": [tabard([(HIP-.13, .148, .118), (HIP-.105, .143, .114), (HIP, .112, .090), (HIP+.05, .108, .084)], 1)]}
    for s, n in ((-1, "LegL"), (1, "LegR")): f = V((s*.022, -s*.085, -HIP+.05)); P[n] = [tube([(0, 0, .02), f*.5+V((0, .012, 0)), f], [.058, .050, .042], "7a5638", 6), tube([f+UP*.07, f+UP*.055], [.056, .054], "5a371f", 6), U.bx((.084, .155, .07), (f.x+s*.006, f.y+.026, -HIP), "4a2d19", (0, 0, -s*14), .016, (.85, .8))]
    P["Torso"] = [tabard([(.02, .108, .084), (.13, .130, .092), (.235, .142, .090), (.285, .085, .062)]), lathe([(.112, .015), (.120, .024), (.120, .058), (.112, .066)], color="4a2d19", sides=12, bevel=0), cbox((.05, .02, .045), (0, .098, .018), "gold", ch=.006, kind="metal"), place(torus(.066, .022, color="f3ead6", seg=9, sides=4, kind="vc"), (0, 0, .292))]; place(P["Torso"][1], scale=(1, .80, 1))
    h = lambda p, n: mul(hair, 1.45 if n.z > .55 else 1.12 if n.z > .1 else .85); sk = mix("skin", "f6cfa4", .35)
    P["Skull"] = [tube([(0, 0, -.03), (0, .004, .04)], [.040, .040], sk, 6), ball(.092, (0, .012, .100), sk, (.95, .98, 1.05), 1), U.bx((.024, .03, .03), (0, .102, .088), mix("skin", "d9765a", .3), bevel=0)]+[ball(.020, (s*.093, .008, .092), sk, detail=1) for s in (-1, 1)]+[U.bx((.018, .010, .026), (s*.036, .098, .098), "3a2517", bevel=0) for s in (-1, 1)]
    P["Skull"] += [lathe([(.092, .062), (.112, .085), (.114, .135), (.092, .180), (.050, .208), (0, .214)], (0, -.012, 0), h, 9, bevel=0)]+[aim(cone(.046, .075, (0, 0, 0), h, 4, bevel=0), p, d) for p, d in (((-.03, .075, .125), (-.5, 1, -.55)), ((.045, .070, .130), (.3, 1, -.6)), ((.01, -.045, .190), (.45, -1, .35)), ((-.045, -.095, .085), (-.3, -1, -.75)), ((.05, -.095, .09), (.35, -1, -.9)))]          # a fringe, a cowlick, locks in his neck
    if cap: P["Skull"].pop(-3); P["Skull"] += [lathe([(.120, .118), (.128, .140), (.118, .185), (.070, .222), (0, .232)], (0, -.012, 0), lit(cap, 1.35, .95), 9, bevel=0), lathe([(.122, .112), (.131, .118), (.131, .142), (.122, .148)], (0, -.012, 0), "gold", 9, bevel=0, kind="metal")]
    for s, a, f in ((-1, "ArmL", "ForeL"), (1, "ArmR", "ForeR")):
        P[a] = [ball(.054, (0, 0, 0), "f3ead6", detail=1), tube([(0, 0, 0), (0, 0, L1)], [.050, .042], lit("f3ead6", 1.05, .86), 6)]; P[f] = [tube([(0, 0, -.01), (0, 0, L2*.45)], [.043, .038], lit("f3ead6", 1.05, .86), 6), tube([(0, 0, L2*.40), (0, 0, L2*.85)], [.043, .036], "6b4226", 6), ball(.038, (0, 0, L2), sk, (1, .9, 1.1), 1)]
    P["Spear"] = spear(); return P
# ================================================================ how he moves
def smooth(K, t):
    """A curve through keys [(t, number or vector)] that runs through them without stopping and never swings past them (monotone cubic)."""
    X = [k[0] for k in K]; Y = [np.atleast_1d(np.array(k[1], float)) for k in K]
    if t <= X[0]: return Y[0]
    if t >= X[-1]: return Y[-1]
    h = [b-a for a, b in zip(X, X[1:])]; d = [(b-a)/q for a, b, q in zip(Y, Y[1:], h)]; m = [np.zeros_like(Y[0])]
    for i in range(1, len(X)-1): w1, w2 = 2*h[i]+h[i-1], h[i]+2*h[i-1]; ok = d[i-1]*d[i] > 0; m.append(np.where(ok, (w1+w2)/(w1/np.where(ok, d[i-1], 1)+w2/np.where(ok, d[i], 1)), 0))
    m.append(np.zeros_like(Y[0])); i = max(j for j in range(len(X)-1) if X[j] <= t); u = (t-X[i])/h[i]; return Y[i]*(1+2*u)*(1-u)**2+m[i]*h[i]*u*(1-u)**2+Y[i+1]*u*u*(3-2*u)+m[i+1]*h[i]*u*u*(u-1)
READY = dict(yaw=0, go=0, lean=4, twist=-24, side=3, hr=(.200, -.075, .405), hl=(-.115, .235, .260), sp=(-.06, 1, .10), look=.9)
# go = how far he has walked to the rack; hr, hl = his hands, from the hip, before the body leans; sp = where the spear points, in the frame of his body
THROW = [(0, READY), (.07, dict(lean=15, twist=-46, side=7, hr=(.215, -.235, .355), hl=(-.10, .27, .34), sp=(-.12, 1, .10))), (.18, dict(lean=-17, twist=22, side=-5, hr=(.100, .190, .435), hl=(-.20, .05, .15), sp=(0, 1, .29))),
    (.29, dict(lean=-33, twist=44, side=-6, hr=(.00, .235, .105), hl=(-.215, -.13, .10), sp=(.3, 1, -.4))), (.42, dict(yaw=-25, go=0, lean=-13, twist=20, side=0, hr=(.11, .17, .06), hl=(-.19, -.02, .03), sp=(0, .5, 1), look=.6)),
    (.68, dict(yaw=-180, go=1, lean=-27, twist=14, hr=(.10, .245, .235), hl=(-.18, -.04, .06), sp=(0, .23, 1), look=.3)), (.76, dict(yaw=-180, go=1, lean=-23, twist=12, hr=(.10, .235, .250), hl=(-.18, -.02, .06), sp=(0, .23, 1), look=.3)),
    (.88, dict(yaw=-150, go=.8, lean=2, twist=-6, hr=(.17, .16, .33), hl=(-.17, .08, .08), sp=(0, .10, 1), look=.5)), (1.14, dict(yaw=-6, go=.05, lean=5, twist=-20, side=2, hr=(.205, -.02, .37), hl=(-.14, .19, .20), sp=(-.10, .55, 1), look=.8)), (1.32, dict(READY, lean=7, twist=-27)), (T, READY)]
HOLD = [(0, READY), (.09, dict(lean=10, twist=-36, side=5, hr=(.210, -.120, .395), hl=(-.105, .262, .31), sp=(-.10, 1, .12))), (.34, dict(lean=8, twist=-34, side=4, hr=(.210, -.110, .40), hl=(-.105, .26, .30), sp=(-.10, 1, .12))), (.75, READY), (T, READY)]          # the second one draws, and thinks better of it
def full(K):
    out = []; last = dict(READY)
    for t, k in K: last = {**last, **k}; out.append((t, last))
    return out
def pose_at(K, t):
    p = {c: smooth([(q, k[c]) for q, k in K], t) for c in READY}; return {c: (V(v) if len(v) > 1 else float(v[0])) for c, v in p.items()}
rot = lambda a, x: Matrix.Rotation(math.radians(a), 3, x)
def facing(d, x):
    """A frame whose z runs along d and whose x stays as near to x as it can."""
    z = V(d).normalized(); y = z.cross(V(x)).normalized(); return Matrix((y.cross(z), y, z)).transposed()
def bend(sh, ha, pole):
    """Shoulder and hand -> elbow and the hand he really reaches."""
    d = ha-sh; l = min(d.length, (L1+L2)*.985); d = d.normalized(); a = (L1*L1-L2*L2+l*l)/(2*l); n = (pole-d*pole.dot(d)).normalized(); return sh+d*a+n*math.sqrt(max(0, L1*L1-a*a)), sh+d*l
def joints(p, at, breath=0.0):
    """Where every part is and how it is turned, {part: (place, rotation)}, for a pose."""
    Y = rot(p["yaw"], "Z"); w = p["go"]; st = math.sin(w*math.pi*2)*(1 if 0 < w < 1 else 0); o = V(at)+V((0, -.235*w, .022*abs(st))); J = {"Squire": (o+UP*HIP, Y)}          # his root is the hip
    for s, n in ((-1, "LegL"), (1, "LegR")): J[n] = (o+Y @ V((s*.062, 0, HIP)), Y @ rot(s*(24*st)+(s*-14 if 0 < w else 0)*min(1, w*3), "X"))
    R = Y @ rot(p["lean"]+breath, "X") @ rot(p["side"], "Y") @ rot(p["twist"], "Z"); h = o+UP*HIP; J["Torso"] = (h, R); up_ = Y @ rot((p["lean"]+breath)*(1-p["look"]*.8), "X") @ rot(p["twist"]*(1-p["look"]), "Z"); J["Skull"] = (h+R @ V((0, .004, .300)), up_)
    B = Y @ rot(p["lean"]+breath, "X") @ rot(p["side"], "Y")          # the hands are told in the frame of his body before the shoulders twist
    for s, n, key, pole in ((-1, "L", "hl", V((-.7, -.2, -1))), (1, "R", "hr", V((1, -.35, -.35)))):
        sh = h+R @ V((s*SHO.x, 0, SHO.z)); el, ha = bend(sh, h+B @ p[key], B @ pole); x = B @ V((0, -1, .2)) if n == "R" else B @ V((1, 0, 0)); J["Arm"+n] = (sh, facing(el-sh, x)); J["Fore"+n] = (el, facing(ha-el, x))
        if n == "R": d = B @ p["sp"]; J["Spear"] = (ha, facing(d, Y @ V((1, 0, 0))) @ rot(90, "X"))
    return J
TREE = dict(Squire=None, LegL="Squire", LegR="Squire", Torso="Squire", Skull="Torso", ArmL="Torso", ForeL="ArmL", ArmR="Torso", ForeR="ArmR", Spear="ForeR")
REST = full([(0, READY)])
def raise_him(at, par, pre="", hair="8a4f22"):
    """Builds him (or with pre only his joints) in the pose he waits in. -> {part: object}"""
    J = joints(pose_at(REST, 0), at); P = body(hair) if not pre else {}; O = {}
    for n, up_ in TREE.items():
        q, R = J[n]; name = pre+n if pre and n != "Squire" else pre or n
        if pre: O[n] = empty(name, q)
        else: O[n] = join(turned(P[n], q, R), name); pivot(O[n], q)
        parent(O[n], O[up_] if up_ else par)
    return O
def turned(L, q, R):
    for o in L: o.data.transform(Matrix.Translation(q) @ R.to_4x4())
    return L
def moves(O, at, K, length, thrown=None, breath=None):
    """Keys for every joint, one a frame. thrown = (from, to): in between his hand is empty."""
    J0 = joints(pose_at(K, 0), at); ks = {o: {"rot": [], "loc": []} for o in O.values()}; last = {}; ks[O["Spear"]]["scale"] = []
    for f in range(round(length*FPS)+1):
        t = f/FPS; J = joints(pose_at(K, t), at, breath(t) if breath else 0)
        for n, o in O.items():
            u = TREE[n]; Dn = J[n][1] @ J0[n][1].inverted()
            if u: Du = J[u][1] @ J0[u][1].inverted(); Dn = Du.inverted() @ Dn; off = Du.inverted() @ (J[n][0]-J[u][0])-(J0[n][0]-J0[u][0])
            else: off = J[n][0]-J0[n][0]
            e = Dn.to_euler("XYZ", last[n]) if n in last else Dn.to_euler("XYZ"); last[n] = e; ks[o]["rot"].append((t, [math.degrees(a) for a in e])); ks[o]["loc"].append((t, off))
        ks[O["Spear"]]["scale"].append((t, .001 if thrown and thrown[0] < t < thrown[1] else 1))
    for o, ch in ks.items():          # what never moves needs no keys
        if all(V(v).length < 1e-4 for _, v in ch["loc"]): del ch["loc"]
        if "scale" in ch and all(v == 1 for _, v in ch["scale"]): del ch["scale"]
    return ks
# ================================================================ the tower
def spear_thrower():
    foot = pave("dot"); b = []; z0 = .46          # z0 = top of the plinth
    # ---- a short round plinth of cream stone, a lit slit on either side of the ladder
    b += [round_wall(.690, .665, TOP-.02, z0-.06, 2, 9, 5, .02, depth=.032, bevel=.018, lo=True, **M), ring_stones(.655, z0-.065, .065, 12, .050, "f7f2e8", 2), lathe([(.64, z0-.03), (.64, z0-.004), (0, z0)], color=lambda p, n: mul("f0e9da", 1.0), sides=16, bevel=0)]; sk = Skin(b)
    b += [against(window(.105, .155, seed=i, bars=False, sill=False), sk.at(a, .185), -.004) for i, a in enumerate((258, 200, 340))]+[crack(sk, sk.at(228, .36), (.1, 0, -1), .16, .014, 2)]
    # ---- under the deck a crate, and a bundle of shafts that wait for their points
    b += [cbox((.24, .20, .17), (-.13, -.20, z0), "a8754a", (0, 0, 14), .012), strap((-.13, -.20, z0+.085), UP, .245, .205, .035, "iron", rot(14, "Z") @ V((0, 1, 0)), False)]
    for i, (y, z) in enumerate(((-.36, .03), (-.42, .03), (-.48, .03), (-.39, .082), (-.45, .082))): b.append(tube([(-.30+.02*(i % 2), y-.02, z0+z), (.17+.015*(i % 3), y-.02, z0+z)], [.028, .028], lit(ASH, 1.1, .85), 5))
    for x in (-.18, .06): b.append(cbox((.03, .20, .115), (x, -.44, z0), ROPE[1], ch=.03))
    # ---- four thick posts, struts, the beams the deck lies on
    for x in (-1, 1):
        for y in (-1, 1):
            p = V((x*Q0, y*Q0, 0)); b += [beam(p+UP*(z0-.02), p+UP*(D-.10), .135, None, OAK, (0, 1, 0), 2, False, 3*x+y), strap(p+UP*(z0+.05), UP, .135, None, .05, "iron", (0, 1, 0), False)]
            b += [beam(p+UP*(D-.40), p+V((x*.15, 0, D-.09)), .062, None, OAKD, (0, 1, 0), 0, False, x), beam(p+UP*(D-.40), p+V((0, y*.15, D-.09)), .062, None, OAKD, (1, 0, 0), 0, False, y)]
        b += [beam((x*Q0, -S+.01, D-.095), (x*Q0, S-.01, D-.095), .10, .10, OAKD, cuts=1, seed=x), beam((-S, x*(S-.04), D-.075), (S, x*(S-.04), D-.075), .075, .09, OAK, cuts=1, rings=True, seed=x+5)]
    for s in (-1, 1): b += [beam((s*(Q0+.02), -Q0, z0+.10), (s*(Q0+.02), Q0, D-.42), .05, None, OAKD, cuts=0, rings=False, seed=s)]          # one long brace on either side
    y = -S+.066; i = 0
    while y < S: b.append(place(plank(2*S+.02, .126, .045, "dcb27a" if i % 2 else "cda069", 0, 1, i+3), (0, y, D-.045))); y += .1335; i += 1
    # ---- the rail: open where the ladder arrives; its middle on either side is a part of its own (the wide deck takes its place)
    E, H = S-.045, .30; P4 = [(-E, E), (E, E), (-E, -E), (E, -E)]
    for x, y in P4: b += [beam((x, y, D-.14), (x, y, D+H+.05), .082, None, OAK, (0, 1, 0), 0, False, x+y), knob((x, y, D+H+.05), .070, .075)]
    b += [rail((-E, E, D+H-.06), (E, E, D+H-.06), .055, .05, OAKL, 3), rail((-E, E, D+.11), (E, E, D+.11), .04, .04, OAKL, 4), rail((-E, -E, D+H-.02), (.20, -E, D+H-.02), .055, .05, OAKL, 5), beam((.20, -E, D-.02), (.20, -E, D+H+.02), .06, None, OAK, (0, 1, 0), 0, False, 6), knob((.20, -E, D+H+.02), .05, .05)]
    mid = []
    for s in (-1, 1):
        for y0, y1 in ((-E, -.25), (.25, E)): b += [rail((s*E, y0, D+h), (s*E, y1, D+h), .05, .045, OAKL, y0+h) for h in (H-.03, .12)]
        b += [beam((s*E, y, D-.02), (s*E, y, D+H), .055, None, OAK, (0, 1, 0), 0, False, y) for y in (-.25, .25)]; mid += [rail((s*E, -.25, D+h), (s*E, .25, D+h), .05, .045, OAKL, h+s) for h in (H-.03, .12)]
    # ---- the rack: two bars, five spears lean in it, their points over the south rail
    R0, R1 = -.33, .17; b += [beam((x, -.415, D-.01), (x, -.50, D+.44), .045, None, OAKD, (1, 0, 0), 0, False, x) for x in (R0, R1)]+[rail((R0-.04, -.478, D+.36), (R1+.04, -.478, D+.36), .045, .05, OAK, 7), rail((R0, -.40, D+.05), (R1, -.40, D+.05), .05, .04, OAKD, 8)]
    for i in range(5): x = R0+.05+.10*i; d = V((.02*(i % 3-1), -.20, 1)).normalized(); b += stand(spear(band="royal"), V((x, -.352, D+.01))+d*.46, d)
    # ---- the ladder on the south side
    lad = lambda t, s: V((.385+s*.115, -.805+.175*t, TOP-.02+(D+.26-TOP)*t))
    for s in (-1, 1): b.append(tube([lad(0, s), lad(1, s)], [.032, .028], lit("d0a066", 1.12, .9), 5))
    for i in range(8): t = .085+.105*i; b.append(tube([lad(t, -1.2), lad(t, 1.2)], [.021, .021], lit("dcae74"), 4))
    # ---- the tall pole at the south-west corner, a lantern at the south-east one
    F = V((-E, -E-.005, 2.58)); b += [tube([(F.x, F.y, D+.3), (F.x, F.y, 2.74)], [.030, .021], lit(OAKL, 1.1, .85), 6), lash((F.x, F.y, D+H+.13), UP, .032, 3, .018, 7), ball(.040, (F.x, F.y, 2.76), OAKL, detail=1)]
    p = V((E, -E, D+H)); b += [tube([p-UP*.02, p+V((.09, -.07, .10)), p+V((.17, -.13, .06))], [.017, .015, .012], "iron", 5, "metal")]; hk = p+V((.17, -.13, .055)); ln = place(lantern(1.25), hk)
    if "--count" in sys.argv: count(b)
    base = strip_down(join(b, "Base"), -.8); mid = join(mid, "NotB3"); parent(mid, base); pivot(ln, hk); parent(ln, base); idle, fire, both = {}, {}, {}
    swing = lambda k, n, a=1: (a*7*math.sin(2*math.pi*k/n), a*5*math.sin(2*math.pi*k/n), 0); idle[ln] = {"rot": [(TI*k/8, swing(k, 8)) for k in range(9)]}; fire[ln] = {"rot": [(T*k/8, swing(k, 8, 1.3)) for k in range(9)]}
    pn, k_ = pennant(F, .56, .25, 3, base, ang=200); idle.update(k_)
    for j, o in enumerate(k_): A = (13, 22, 28)[j]; fire[o] = {"rot": [(T*k/15, (0, 0, A*(1+1.1*math.sin(math.pi*k/15))*math.sin(2*math.pi*k/15-1.2*j))) for k in range(16)]}          # it flaps once, wide, and ends as it hung
    # ---- the squire on his turntable, and the joints of the second one
    head = empty("Head", AT); parent(head, base); me = raise_him(AT, head); mate = raise_him(MATE, base, "Mate"); TH, HO = full(THROW), full(HOLD); br = lambda t: 1.6*math.sin(2*math.pi*t/TI)
    idle.update(moves(me, AT, REST, TI, breath=br)); idle.update(moves(mate, MATE, REST, TI, breath=lambda t: -br(t)))
    gone = (.185, .69); fire.update(moves(me, AT, TH, T, gone)); T2 = [(0, TH[0][1])]+[(t+.16*(1-max(0, t-.88)/(T-.88)), {**k, "go": .35*k["go"]}) for t, k in TH[1:]]; both.update(fire); fire.update(moves(mate, MATE, HO, T)); both.update(moves(mate, MATE, T2, T, (.345, .85)))          # he throws 0.16 s after the first one (Blows.TWIN)
    for at, n, up_ in ((AT, "Muzzle", head), (MATE, "Muzzle2", base)): q, R = joints(pose_at(TH, .18), at)["Spear"]; m = q+R @ V((0, .52, 0)); empty(n, m, up_); print("NOTE", n, tuple(round(x, 3) for x in m), "it points", tuple(round(x, 2) for x in R @ V((0, 1, 0))))
    # ---- level 2: a second deck between the posts with a blue banner before it, a gold cap on the pole
    z1, W = .90, .555; L = [place(plank(2*W+.02, .132, .04, "cda069" if i % 2 else "dcb27a", 0, 1, i+30), (0, -W+.068+.1405*i, z1-.04)) for i in range(8)]
    for s in (-1, 1): L += [beam((-W, s*(W-.03), z1-.075), (W, s*(W-.03), z1-.075), .075, .08, OAK, cuts=1, seed=s), beam((s*(W-.03), -W+.04, z1-.075), (s*(W-.03), W-.04, z1-.075), .07, .075, OAKD, cuts=0, rings=False, seed=s)]
    for x, y in ((-1, -1), (1, -1), (-1, 1), (1, 1)): L += [beam((x*(W-.03), y*(W-.03), z1-.04), (x*(W-.03), y*(W-.03), z1+.17), .06, None, OAK, (0, 1, 0), 0, False, x), knob((x*(W-.03), y*(W-.03), z1+.17), .052, .07, "gold", "metal")]
    for a, l0, l1 in ((270, -W+.03, .20), (90, -W+.03, W-.03), (180, -W+.03, W-.03), (0, -W+.03, W-.03)): L.append(at_ang(rail((-l0, 0, 0), (-l1, 0, 0), .04, .04, OAKL, a), W-.03, a, z1+.12))
    L += [place(cloth(.40, .34, seed=4, point=.09), (-.14, -W-.012, z1-.03), (0, 0, 180))]
    L += [lathe([(.026, 2.60+.07), (.050, 2.70), (.050, 2.73), (.028, 2.75), (.055, 2.80), (.045, 2.85), (0, 2.95)], (F.x, F.y, 0), "gold", 8, bevel=0, kind="metal")]
    if "--count" in sys.argv: count(L)
    lv = join(L, "Lv2"); parent(lv, base)
    # ---- level 3: a small blue tent roof on four posts, so high above the squire that the eye comes in under it; a gold shield on the north rail
    L = []; zc, X0, X1, Y0, Y1 = 2.99, -E, E, .07, E; C = V((0, (Y0+Y1)/2, 0))
    for x in (X0, X1):
        for y in (Y0, Y1): L += [tube([(x, y, D+(H if y > 0 else -.02)), (x, y, zc+.02)], [.028, .024], lit(OAKL, 1.1, .85), 5), tube([(x, y, zc-.02), (x, y, zc+.05)], [.036, .036], "gold", 5, "metal")]
    L += [canopy(X1+.055, (Y1-Y0)/2+.055, C, zc, .27)]+[lathe([(.040, 0), (.055, .03), (.028, .06), (.045, .10), (0, .20)], (C.x, C.y, zc+.25), "gold", 7, bevel=0, kind="metal")]
    if "--count" in sys.argv: count(L)
    roof = join(L, "Lee"); l3 = join(put([shield_()], (.33, E+.035, D+.20)), "Lv3"); parent(roof, l3); parent(l3, lv)          # Lee: the game turns the roof to the side away from the player (Tower.show_level)
    clip("idle", TI, idle, loop=True); clip("fire", T, fire); clip("fire2", T, both); shade_big(reach=.7, ao=.46)
    n = lambda o: (sum(len(p.vertices)-2 for p in o.data.polygons) if o.type == "MESH" else 0)+sum(n(c_) for c_ in o.children); print("NOTE spear_thrower", tris(), "triangles; Foot", n(foot), "Lv2+3", n(lv), "squire", n(head)); export("towers", "spear_thrower")
def count(L):
    C = {}
    for o in L: k = o.name.split(".")[0]; C[k] = C.get(k, 0)+sum(len(p.vertices)-2 for p in o.data.polygons)
    print("NOTE", sorted(C.items(), key=lambda c: -c[1]))
def canopy(w, d, c, z, h):
    """A four-sided tent roof of sewn blue cloth: it sags between its ridges, a scalloped valance with a gold hem hangs from its eave."""
    mb = MB(); N = 5; C = [(-w, -d), (w, -d), (w, d), (-w, d)]; A = c+UP*(z+h)
    for k in range(4):
        a, b = V((*C[k], 0)), V((*C[(k+1) % 4], 0)); out = V((b.y-a.y, a.x-b.x, 0)).normalized(); rows = []
        for t in (0, .33, .66, 1): rows.append([c+(a.lerp(b, i/N))*(1-t)+UP*(z+h*t**1.35-.035*math.sin(math.pi*i/N)*(1-t)) for i in range(N+1)])
        for r, s in zip(rows, rows[1:]):
            for i in range(N): cc = mul("royal" if i % 2 else "3f78dc", 1.12 if k in (0, 3) else .95); mb.face((r[i], r[i+1], s[i+1], s[i]), cc, out+UP)
            mb.face([q-UP*.05 for q in (r[0], r[N//2], r[N], s[N], s[0])], mul("royal", .55), -out-UP)
        for i in range(N):
            p, q = rows[0][i], rows[0][i+1]; m = (p+q)/2-UP*.115; cc = "3f78dc" if i % 2 else "royal"
            for s in (1, -1): mb.face([v+out*.004*s for v in (p, q, q-UP*.06, m, p-UP*.06)], mul(cc, 1.0 if s > 0 else .7), out*s)
            mb.face([v+out*.007 for v in (p-UP*.045, m+UP*.015, m-UP*.012, p-UP*.072)], "gold", out); mb.face([v+out*.007 for v in (m+UP*.015, q-UP*.045, q-UP*.072, m-UP*.012)], "gold", out)
    R = [tube([c+V((*q, 0))*(1-t)+UP*(z+h*t**1.35+.004) for t in (0, .33, .66, .97)], [.020, .017, .014, .012], "gold", 4, "metal") for q in C]; return join([spare(mb.obj())]+R, "canopy")
def shield_():
    """A gold shield facing +Y, gold behind as well: his eye and the player's see its back."""
    O = [(-.5, .46), (0, .54), (.5, .46), (.5, .02), (.36, -.28), (0, -.56), (-.36, -.28), (-.5, .02)][::-1]; k = .36; return join([U.stack([(x*k, z*k*1.12) for x, z in O], [(.94, -.03), (1.03, -.022), (1.03, .014), (.88, .024), (.84, .014), (0, .045)], [mul("gold", 1.1), "gold", mix("gold", "ffe9ae", .4), mul("gold", .8), "f0b93a", "f0b93a"], kind="metal", bend=.5), place(star(.10, .034, .02, 4, "royal", R2=.075, kind="vc"), (0, .042, .02))], "shield")
# ================================================================ what flies
def proj_spear():
    """Like proj_bolt: along +Y, its middle a little behind the origin; larger than in his hand, for one must see it from high above."""
    P = put(spear(.52, .56, .024, 1.35), k=1.0); f = MB()
    for s in (1, -1):          # two blue ribbons stream from the collar
        for u in (1, -1): f.face([V(q)+V((0, 0, .003*u)) for q in ((s*.02, .20, 0), (s*.06, .10, 0), (s*.035, -.06, 0), (s*.012, .06, 0))], [mul("royal", 1.2), "sky", mul("royal", 1.2), "royal"], (0, 0, u))
    join(P+[spare(f.obj())], "Spear"); shade_scene(ao=.2, ground=False); export("towers", "proj_spear")
# ================================================================ the upgrades (built by trim_a.py, which calls this)
def spear_trim(T_):
    import trim_a as A; m = {}; rod = A.rod
    # A1: a barrel of thick spears bound with iron on the deck; the one in his hand is such a one too
    c = V((-.43, -.13, D)); b = A.keg(.112, .30, c, 4)
    for i in range(5): a = 72*i+20; d = (hx(.13, a)+V((-.05, 0, 1))).normalized(); b += stand(spear(.30, .50, .027, 1.2, None, True, "b9854f"), c+hx(.045, a, .33), d)
    m["A1"] = b; q, R = joints(pose_at(REST, 0), AT)["Spear"]; g = [tube([(0, y-.022, 0), (0, y+.022, 0)], [.027, .027], "iron", 6, "metal") for y in (-.42, -.27, .16)]; g += [place(o, (0, .02, 0)) for o in spear(-.27, .56, .019, 1.4, None)]; m["A1_Spear"] = turned(g, q, R)
    # B1: a carved throwing stick lies in two gold forks on the south rail, where the player looks
    y = -S+.03; P = [V((-.46+.62*t, y, D+.40+.07*math.sin(math.pi*t))) for t in (0, .12, .3, .5, .7, .88, 1)]; b = [tube(P, [.026, .038, .046, .044, .036, .028, .022], lambda p, n: mul("cf7a38", 1.3 if n.z > .3 else .9), 6), tube([P[-1], P[-1]+V((.035, 0, .05)), P[-1]+V((-.01, 0, .095))], [.024, .022, .006], "f3ead6", 5), tube([P[1]-V((.03, 0, 0)), P[1]*.5+P[2]*.5], [.044, .049], lit("royal", 1.35, .95), 6)]
    for p, r in ((P[2], .054), (P[3], .053), (P[5], .037)): b.append(tube([p-V((.016, 0, 0)), p+V((.016, 0, 0))], [r, r], "gold", 6, "metal"))
    for x in (-.33, .06): z = D+.27; b += [rod((x, y, z), (x, y, z+.10), .018, "gold", 5, "metal")]+[tube([(x, y, z+.10), (x, y+s*.055, z+.14), (x, y+s*.062, z+.21)], [.016, .015, .010], "gold", 4, "metal") for s in (-1, 1)]
    m["B1"] = b
    # A2: at the foot, south-west, a grindstone in an oak frame; barbed heads wait beside it
    c = V((-.42, -.685, TOP)); b = [place(cprism([(math.cos(2*math.pi*i/14)*.150, math.sin(2*math.pi*i/14)*.150) for i in range(14)], .075, color=lambda p, n: mul("b9b2a6", 1.25 if n.z > .3 else .95)), c+UP*.215), rod(c+V((0, -.10, .215)), c+V((0, .09, .215)), .018, "iron", 5, "metal"), rod(c+V((0, -.10, .215)), c+V((.075, -.10, .245)), .015, "iron", 5, "metal"), rod(c+V((.075, -.09, .245)), c+V((.075, -.15, .245)), .020, OAKL, 5)]
    b += [place(torus(.10, .010, color="8f887c", seg=12, sides=3, kind="vc"), c+V((0, -.038, .215)), (90, 0, 0))]
    for y in (-.065, .065): b += [beam(c+V((s*.13, y, 0)), c+V((s*.02, y, .245)), .042, None, OAKD, (0, 1, 0), 0, False, s) for s in (-1, 1)]
    for x, y, t in ((-.185, -.76, -.10), (-.075, -.735, .02), (.035, -.765, .10)): b += stand(put(barbed(), k=1.25), V((x, y, TOP)), (t, .22, 1))
    m["A2"] = b
    # B2: a long slim spear on two gold hooks under the south edge of the deck
    y, z = -.578, D-.185; b = put(spear(.62, .82, .017, 1.45, None), rot=(0, 0, -90)); b = [place(o, (-.10, y-.035, z)) for o in b]+[rod((x-.1, y-.035, z), (x+.06, y-.035, z), .022, "royal", 5) for x in (-.05,)]
    for x in (-.40, .08): b.append(tube([(x, y+.01, D-.06), (x, y-.012, z+.04), (x, y-.030, z-.022), (x, y-.062, z-.012), (x, y-.068, z+.026)], [.016, .016, .015, .013, .008], "gold", 5, "metal"))
    f = MB(); X = [.42, .30, .20]
    for s in (1, -1): f.face([V((p[0], y-.035-.004*s, z+p[1])) for p in ((.46, -.01), (.46, -.13), (.33, -.07), (.24, -.12), (.26, -.01))], [mul("royal", 1.3)]*5, (0, -s, 0))
    m["B2"] = b+[f.obj()]
    # A3: the second squire on the joints the tower keeps for him, a blue cap on his head
    J = joints(pose_at(REST, 0), MATE)
    for n, L in body("d9a441", "royal").items(): m["A3_Mate"+(n if n != "Squire" else "")] = turned(L, *J[n])
    # B3: a small deck on either side with a rail of its own, on two struts
    b = []
    for s in (-1, 1):
        for i, (x, h) in enumerate(((.645, .275), (.745, .235), (.845, .175))): b.append(place(plank(2*h, .096, .045, "dcb27a" if i % 2 else "cda069", 0, 1, i+50+s), (s*x, 0, D-.045), (0, 0, 90)))
        A_, B_ = [(s*.60, y*.275) for y in (-1, 1)], [(s*.885, y*.165) for y in (-1, 1)]
        for p, q in zip(A_, B_): b += [beam((*p, D-.075), (*q, D-.075), .055, .06, OAK, cuts=0, rings=False, seed=s), beam((s*(Q0+.03), p[1]*.9, D-.42), (q[0]*.93, q[1]*.9, D-.09), .055, None, OAKD, (0, 1, 0), 0, False, s), beam((*q, D-.10), (*q, D+.29), .058, None, OAK, (0, 1, 0), 0, False, s), knob((*q, D+.29), .052, .085, "gold", "metal"), rail((*p, D+.26), (*q, D+.24), .045, .04, OAKL, s), rail((*p, D+.12), (*q, D+.12), .035, .035, OAKL, s)]
        b += [rail((*B_[0], D+.24), (*B_[1], D+.24), .045, .04, OAKL, s), rail((*B_[0], D+.12), (*B_[1], D+.12), .035, .035, OAKL, s)]
        b.append(place(U.stack([(x*.24, z*.24) for x, z in [(-.5, .46), (0, .54), (.5, .46), (.5, .02), (.36, -.28), (0, -.56), (-.36, -.28), (-.5, .02)][::-1]], [(1, -.012), (1.05, 0), (1.05, .016), (.84, .022), (0, .036)], [OAKD, "gold", "gold", "royal", "royal"], bend=.5), (s*.915, 0, D+.13), (0, 0, -90*s)))
    m["B3"] = b; return m
def barbed():
    """A broad barbed head on a short piece of shaft, along +Y from its foot."""
    mb = MB(); O = [(0, .40), (.050, .28), (.085, .145), (.034, .195), (.020, .15), (-.020, .15), (-.034, .195), (-.085, .145), (-.050, .28)]; c = V((0, .24, 0))
    for u in (1, -1):
        for i in range(len(O)): a, b = V((*O[i], 0)), V((*O[(i+1) % len(O)], 0)); mb.face((a, b, c+UP*.022*u), mul(STEEL, 1.3 if a.x+b.x < 0 else .92), UP*u)
    return [tube([(0, 0, 0), (0, .17, 0)], [.017, .017], lit(ASH), 5), tube([(0, .12, 0), (0, .17, 0)], [.026, .024], "gold", 5, "metal"), mb.obj("metal")]
if __name__ == "__main__":
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), ["tower", "proj"])
    for n in only: RND.seed(7); reset(); dict(tower=spear_thrower, proj=proj_spear)[n]()
