"""What every tower of the dwarves is made of (art/DWARVES.md): their stone, iron, brass and red cloth, their paving, a dwarf, fire, axes.
    from dwarves import *          brings craft.py, kit.py, footing (TOP, shade_big), units as U, engines_parts as EP, shapes
Importing it turns the kit's palette dark: "marble" is warm granite now, "stone" darker granite, "royal" deep red, "gold" brass, so ring_wall, hewn, pave, tiled_roof, cloth come out dwarven without another word."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from craft import *
import craft, kit, footing, units as U, engines_parts as EP, shapes
from footing import TOP, shade_big
PAL.update(marble="968a7e", marble_shade="5c5450", stone="756b64", stone_dark="47423f", snow="d8c5ad", iron="4b4850", iron_dark="2a282e", steel="b4b8c0", royal="b02a20", royal_dark="6e1a18", sky="ee9050", gold="d29a3e", gold_dark="8f6124", moss="4f5236",
    **{"e2cda6": "a08a70", "c3cde0": "76727a", "6d8a3f": "5d6238", "93b04f": "7f8448", "48602f": "3c4128", "173067": "38110f", "e2a62c": "dba043", "f0b93a": "eab04a", "ffe9ae": "ffdf9c", "77727c": "38343a", "fffaf0": "b8a898"})
GRANITE, BASALT = "968a7e", "4d484c"; REDS = ("951f1a", "821814", "a52a20", "741412"); OAK, OAKD, OAKL = "7c4f2b", "53341f", "b07c49"; BRASS, COPPER = "d29a3e", "b5663a"; HAIR, HAIRD, HAIRL = "d2521c", "a53a14", "ee7a2c"; SKIN = "e2a27a"
WALL = dict(c=GRANITE, low="marble_shade"); DARK = dict(c=BASALT, low="332f33")
IRON = lambda p, n: mul("55525c", 1.45 if n.z > .55 else 1.05 if n.z > .1 else .72)          # black iron with a worn upper side
BR = lambda p, n: mul(BRASS, 1.2 if n.z > .5 else .92 if n.z > -.2 else .65)
def lit(c, hi=1.2, lo=.72): return lambda p, n: mul(c, hi if n.z > .5 else 1 if n.z > -.2 else lo)
def paving(shape, **k): return footing.pave(shape, **k)
def octo(w, d, ch=.12, at=(0, 0)):
    """A square-cut block with chamfered corners, seen from above, counter-clockwise: for ring_wall."""
    a, b = w/2, d/2; return [(at[0]+x, at[1]+y) for x, y in ((-a+ch, -b), (a-ch, -b), (a, -b+ch), (a, b-ch), (a-ch, b), (-a+ch, b), (-a, b-ch), (-a, -b+ch))]
def tower_block(w, d, z0, z1, rows, at=(0, 0), ch=.12, lean=.03, bw=.32, seed=1, cap=.07, c=None, over=.035):
    """A squat granite block of big courses with a dark basalt slab on top. Returns its parts."""
    b = [ring_wall(octo(w, d, ch, at), octo(w-2*lean, d-2*lean, ch, at), z0, z1, rows, bw, seed, depth=.035, bevel=.02, gap=.008, **(c or WALL))]
    if cap: b.append(slab(octo(w-2*lean+2*over, d-2*lean+2*over, ch, at), z1-.01, cap, BASALT))
    return b
def slab(P, z, h, c=BASALT, ch=.02, kind="vc"):
    """A flat plate over an outline: dark sides, a light worn edge."""
    mb = MB(); I = inset(P, ch); n = len(P); hi = mix(mul(c, 1.25), "snow", .28)
    for i in range(n):
        a, b, p, q = P[i], P[(i+1) % n], I[i], I[(i+1) % n]; o = V((b[1]-a[1], a[0]-b[0], 0)); mb.face(((*a, z), (*b, z), (*b, z+h-ch), (*a, z+h-ch)), [mul(c, .72)]*2+[mul(c, .95)]*2, o); mb.face(((*a, z+h-ch), (*b, z+h-ch), (*q, z+h), (*p, z+h)), hi, o.normalized()+UP)
    mb.face([(*p, z+h) for p in I], mul(c, 1.12), UP); mb.face([(*p, z) for p in P], mul(c, .5), -UP); return mb.obj(kind, "slab")
def rivet_row(p, q, n, d, r=.018, c="iron"):
    mt = MB(); p, q = V(p), V(q)
    for i in range(n): nail(mt, p.lerp(q, (i+.5)/n), d, r, mul(c, 1.5))
    return mt.obj("metal")
def hammer_sign(s=.2, d=.012, c=BRASS):
    """The sign of the house: a hammer in the XZ plane, facing +Y, centred, s high."""
    P = [(-.09, -.5), (.09, -.5), (.09, .10), (.42, .10), (.42, .42), (.30, .50), (-.42, .50), (-.42, .10), (-.09, .10)]; return cprism([(x*s, z*s) for x, z in P], d, color=lambda p, n: mul(c, 1.15 if abs(n.y) > .5 or n.z > .4 else .7), kind="metal")
def banner(w=.3, h=.5, seed=3, point=.09, back=False):
    """Deep red cloth with a brass hem and the hammer; hangs like cloth(): facing +Y, top centre at the origin."""
    f = .016; return join([cloth(w, h, seed=seed, point=point, emblem=False, back=back, fold=f), place(hammer_sign(min(w, h)*.62), (0, f*2.6+.020, -h*.50))], "banner")
def slit(w=.10, h=.26, glow="fire"):
    """A narrow opening with forge light behind it, facing +Y, sill at z=0: a basalt frame, one iron bar."""
    b = [cprism([(-w/2-.045, -.03), (w/2+.045, -.03), (w/2+.045, h+.02), (w/2, h+.06), (-w/2, h+.06), (-w/2-.045, h+.02)], .05, color=lit(BASALT, 1.5, .7), ch=.012)]; g = MB(); g.face([V((x, .030, z)) for x, z in ((-w/2, 0), (w/2, 0), (w/2, h-w*.3), (0, h), (-w/2, h-w*.3))], "gold", (0, 1, 0)); b.append(g.obj("glow_"+glow))
    return join(b+[cbox((.018, .014, h*.94), (0, .036, 0), "iron_dark", ch=.004, kind="metal"), cbox((w, .014, .018), (0, .036, h*.45), "iron_dark", ch=.004, kind="metal")], "slit")
def rune(pts, w=.02, n=(0, 1, 0), kind="glow_ember"):
    """A thin glowing line through points on a face with normal n."""
    mb = MB(); n = V(n).normalized(); P = [V(p) for p in pts]
    for a, b in zip(P, P[1:]): d = (b-a).normalized(); s = n.cross(d)*w/2; e = d*w*.4; mb.face((a-s-e, b-s+e, b+s+e, a+s-e), "gold", n)
    return mb.obj(kind, "rune")
RUNES = ([[(-.3, -.5), (-.3, .5), (.3, .15), (-.3, -.1)]], [[(0, -.5), (0, .5)], [(-.35, .15), (0, .5), (.35, .15)]], [[(-.3, -.5), (-.3, .5), (.3, -.5), (.3, .5)]], [[(-.3, -.5), (.3, 0), (-.3, .5)], [(.3, -.5), (.3, .5)]], [[(0, -.5), (0, .5)], [(-.3, .35), (.3, 0)], [(-.3, 0), (.3, -.35)]])
def rune_sign(i, s, F, n, w=.022, kind="glow_ember"):
    """One rune of the row, s high, laid by F(x, y) -> point."""
    return [rune([F(x*s, y*s) for x, y in l], w, n, kind) for l in RUNES[i % len(RUNES)]]
def bowl(r=.15, h=.16, seed=1, fire=True, l=.30):
    """An iron fire bowl on a short foot, base at z=0; returns (bowl, [flames])."""
    b = [lathe([(r*.55, 0), (r*.4, h*.2), (r*.45, h*.35), (r*.95, h*.8), (r*1.05, h*.86), (r*1.05, h), (r*.86, h), (r*.75, h*.8)], color=IRON, sides=10, bevel=0, kind="metal"), hoop(r*.99, h*.82, h*.2, 10, 5, BRASS, .008)]; b += coals(r*.78, h*.86, seed, 5)
    return b, ([EP.flame((0, 0, h*.9), (0, 0, 1), r*.62, l, .25, "glow_fire", 6, seed), EP.flame((r*.15, -r*.2, h*.9), (0, 0, 1), r*.38, l*.62, .3, "glow_window", 5, seed+3)] if fire else [])
def coals(r, z, seed=1, n=7, s=.42, sq=1.0):
    """A bed of coals: dark lumps over a glowing ground."""
    R = random.Random(seed); b = [lathe([(r, z), (r*.6, z+r*.12), (0, z+r*.16)], color="gold", sides=9, bevel=0, kind="glow_ember")]
    for i in range(n): a = 2.4*i; q = r*.82*math.sqrt((i+.3)/n); k = r*s*R.uniform(.7, 1.1)*(.9 if n < 9 else .6); b.append(ball(k, (q*math.cos(a), q*math.sin(a), z+r*.10), lit("37302f", 1.5, .8), (1, .9, .75), 1, .5, i+seed) if i % 3 else ball(k*.9, (q*math.cos(a), q*math.sin(a), z+r*.12), "gold", (1, 1, .8), 1, .4, i, "glow_fire"))
    return [place(o, scale=(1, sq, 1)) for o in b]
# ================================================================ people
def dwarf(seed=1, cap=False, apron=False, coat="8e2420", back_braid=True):
    """A dwarf, .80 tall, nearly as broad, feet at z=0, facing +Y: round iron helm with a brass crest, fur collar, red coat, a great fiery beard in braids with brass rings. No arms: arm() gives them. cap/apron = a smith."""
    R = random.Random(seed); b = []; mb = MB(); N = 12
    H = [(.13, .200), (.24, .205), (.36, .215), (.47, .195), (.54, .12)]; G = [[V((math.cos(2*math.pi*i/N)*r*(1+.05*(1 if i % 2 else -1)*(k < 2)), math.sin(2*math.pi*i/N)*r*.84, z)) for i in range(N)] for k, (z, r) in enumerate(H)]
    for j in range(len(G)-1):
        for i in range(N): q = (i+1) % N; s = lambda a: mul(coat, (1.18 if a % 2 else .86)*(.85+.08*j)); mb.face((G[j][i], G[j][q], G[j+1][q], G[j+1][i]), [s(i), s(q), s(q), s(i)])
    for i in range(N): q = (i+1) % N; mb.face((G[0][i]*1.03-UP*.034, G[0][q]*1.03-UP*.034, G[0][q]*1.02, G[0][i]*1.02), mul(BRASS, 1.0 if i % 2 else .8))
    b.append(spare(mb.obj())); b += [place(lathe([(.212, .255), (.224, .265), (.224, .315), (.212, .325)], color="leather_dark", sides=N, bevel=0), scale=(1, .85, 1)), cbox((.10, .03, .085), (0, .185, .248), BR, ch=.012, kind="metal")]
    for s in (-1, 1): b += [tube([(s*.095, 0, .18), (s*.10, 0, .05)], [.072, .066], "4a332a", 6), U.bx((.135, .21, .095), (s*.10, .03, 0), "3a2a22", bevel=.022, taper=(.85, .78)), U.bx((.125, .05, .05), (s*.10, .115, 0), IRON, bevel=0, taper=(.9, .7), kind="metal")]
    for i in range(9): a = 2*math.pi*(i+.5)/9; b.append(ball(.066, (math.cos(a)*.135, math.sin(a)*.105, .535), lit(R.choice(("6d5442", "5c4536", "7d6350")), 1.3, .75), (1.1, 1.1, .85), 1, .35, i))          # fur
    b += [ball(.105, (0, .015, .635), SKIN, (1, .95, 1), 1), ball(.036, (0, .125, .632), mix(SKIN, "d9654a", .45), (1, 1, .9), 1)]
    for s in (-1, 1): b += [U.bx((.030, .012, .016), (s*.042, .108, .660), "20181a", bevel=0), tube([(s*.012, .122, .682), (s*.075, .100, .694)], [.016, .010], HAIRD, 5)]
    hr = lambda c: (lambda p, n: mul(c, 1.18 if n.z > .3 else .95 if n.z > -.4 else .75))
    # beard: a broad apron of five locks, three of them braided with a ring
    for x, l, c, r in ((-.105, .20, HAIRD, .046), (-.055, .30, HAIR, .056), (0, .36, HAIRL, .062), (.055, .30, HAIR, .056), (.105, .20, HAIRD, .046)):
        y = .118-abs(x)*.35; b.append(tube([(x*.75, y-.03, .625), (x*1.05, y+.045, .575), (x*1.25, y+.095, .60-l*.55), (x*1.1, y+.085, .60-l), (x*.95, y+.070, .575-l*1.08)], [.034, r, r*.92, r*.55, 0], hr(c), 7))
        if abs(x) != .105: b.append(tube([(x*1.12, y+.087, .615-l), (x*1.08, y+.084, .585-l)], [r*.74, r*.70], BRASS, 7, "metal"))
    for s in (-1, 1): b.append(tube([(s*.012, .128, .612), (s*.07, .135, .600), (s*.13, .115, .575), (s*.155, .10, .60)], [.022, .032, .020, 0], hr(HAIRL), 6))          # moustache
    for a in (-60, -30, 0, 30, 60): x = math.sin(math.radians(a)); b.append(tube([(x*.09, -.055*math.cos(math.radians(a)), .67), (x*.125, -.105*math.cos(math.radians(a))-.01, .60), (x*.135, -.13*math.cos(math.radians(a))-.012, .52)], [.03, .045, .012], hr(HAIR if a % 60 else HAIRL), 6))
    if back_braid: b += [tube([(0, -.115, .60), (0, -.185, .50), (.01, -.215, .40), (.0, -.205, .30), (0, -.20, .24)], [.046, .056, .050, .036, .0], hr(HAIR), 7), tube([(0, -.208, .325), (0, -.206, .295)], [.048, .046], BRASS, 7, "metal")]
    if cap: b += [lathe([(.118, .690), (.126, .705), (.108, .775), (.055, .815), (0, .82)], color=lit("6b4329", 1.3, .8), sides=10, bevel=0)]
    else:
        b += [lathe([(.128, .672), (.137, .682), (.136, .715), (.126, .722), (.112, .775), (.066, .818), (0, .83)], color=lambda p, n: mul("716d78", 1.35 if n.z > .45 else 1.0 if n.z > -.1 else .6), sides=12, bevel=0, kind="metal"), hoop(.126, .682, .036, 12, 8, BRASS, .012)]
        b += [tube([(0, .132, .735), (0, .085, .808), (0, 0, .85), (0, -.085, .81), (0, -.130, .735)], [.016, .024, .028, .024, .014], BR, 5, "metal"), U.bx((.030, .02, .075), (0, .134, .645), BR, bevel=0, kind="metal", taper=(1.3, 1))]
    if apron: b += [U.bx((.26, .022, .34), (0, .185, .10), lit("6b4329", 1.3, .8), bevel=.006, taper=(.78, 1))]
    return b
def arm(sh, el, ha, sleeve="8e2420"):
    """A bare thick arm: rolled red sleeve, skin, leather bracer with a brass edge, fist."""
    sh, el, ha = V(sh), V(el), V(ha); w = el.lerp(ha, .85); return [tube([sh-(el-sh)*.12, sh.lerp(el, .5)], [.074, .066], sleeve, 7), tube([sh.lerp(el, .4), el, el.lerp(ha, .35)], [.056, .058, .05], SKIN, 7), tube([el.lerp(ha, .30), w], [.056, .048], "5a3823", 7), tube([el.lerp(ha, .27), el.lerp(ha, .36)], [.061, .060], BRASS, 7, "metal"), ball(.055, ha, SKIN, (1, 1.1, 1), 1)]
def axe(l=.56, s=1.0, hot=False):
    """A dwarven axe: ash handle along +Z from z=0, broad bearded blade toward +Y, a short spike behind, brass collar. hot = its edge glows."""
    b = [tube([(0, 0, 0), (0, .012, l*.5), (0, 0, l)], [.020*s, .018*s, .021*s], lit(OAKL, 1.2, .8), 6), tube([(0, 0, -.015), (0, 0, .03)], [.028*s, .028*s], BRASS, 6, "metal")]; z = l-.075*s; mb = MB(); g = MB()
    O = [(.012, .040), (.085, .070), (.155, .135), (.185, .055), (.185, -.045), (.150, -.150), (.085, -.055), (.012, -.040)]; q = lambda y, h, t: V((t, y*s, z+h*s))          # (y, z) round the blade
    for sg in (1, -1):
        T = lambda y: sg*max(.004, .026-.10*y)*s; rim = {2, 3, 4, 5}
        mb.face([q(y, h, T(y)) for y, h in O[:2]+O[6:]], mul("8d8f9a", 1.1), (sg, 0, 0)); I = [(.085, .070), (.135, .105), (.150, .045), (.150, -.040), (.128, -.115), (.085, -.055)]; mb.face([q(y, h, T(y)) for y, h in I], mul("8d8f9a", 1.0), (sg, 0, 0))
        E = [O[1], O[2], O[3], O[4], O[5], O[6]]
        for i in range(5): (g if hot else mb).face((q(*I[i], T(I[i][0])), q(*E[i], T(E[i][0])*.3), q(*E[i+1], T(E[i+1][0])*.3), q(*I[i+1], T(I[i+1][0]))), "e6e9ee" if not hot else "gold", (sg, .4, 0))
    for i in range(len(O)): a, c = O[i], O[(i+1) % len(O)]; mb.face((q(*a, .024*s if a[0] < .02 else .010*s), q(*c, .024*s if c[0] < .02 else .010*s), q(*c, -.024*s if c[0] < .02 else -.010*s), q(*a, -.024*s if a[0] < .02 else -.010*s)), mul("8d8f9a", .8 if a[1]+c[1] < 0 else 1.35), V((0, c[1]-a[1], -(c[0]-a[0])))*-1)
    b += [mb.obj("metal"), g.obj("glow_fire"), cbox((.062*s, .062*s, .095*s), (0, 0, z-.047*s), BR, ch=.012*s, kind="metal"), aim(cone(.026*s, .095*s, (0, 0, 0), "8d8f9a", 4, bevel=0, kind="metal"), (0, -.028*s, z), (0, -1, 0))]
    return [o for o in b if o]
def join_at(b, name, at, par=None):
    """Joins parts, puts the joint at a point, hangs them on a parent."""
    o = join([x for x in b if x], name); pivot(o, at)
    if par: parent(o, par)
    return o
def flicker(flames, name, par, idle, T=2.4, n=8, k=.16, base=None):
    """Joins flames into one part that leaps in the idle clip."""
    o = join(flames, name); at = base or V((sum(v.co.x for v in o.data.vertices)/len(o.data.vertices), sum(v.co.y for v in o.data.vertices)/len(o.data.vertices), min(v.co.z for v in o.data.vertices))); pivot(o, at); parent(o, par); ph = random.Random(name).uniform(0, 6)
    idle[o] = {"scale": [(T*i/n, (1-.06*math.sin(2*math.pi*2*i/n+ph), 1-.06*math.sin(2*math.pi*2*i/n+ph), 1+k*math.sin(2*math.pi*2*i/n+ph)+k*.5*math.sin(2*math.pi*3*i/n+ph*2))) for i in range(n+1)]}; return o
def done(name, reach=.7, ao=.42):
    """Contact shade and export of a tower."""
    shade_big(reach=reach, ao=ao); print("NOTE", name, tris(), "triangles"); export("towers", name)
def parts(tower, made, turn=0):
    """The six parts of assets/upgrades/<tower>.glb: made = {"A1": [objects], "HB1": ..., "A1_Hammer": ... (rides on the part Hammer of the model)}, everything in the place of the model at rest. turn = degrees the static ones are turned with their ground."""
    for k, L in made.items():
        o = join([x for x in L if x], k); o.data.name = k
        if turn and k[0] != "H": place(o, rot=(0, 0, turn))
    shade_scene(reach=.4, ao=.32, ground=False); print("NOTE", tower, {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.context.scene.objects}); export("upgrades", tower)
