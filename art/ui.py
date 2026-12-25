"""Everything on screen that is not the world: carved marble frames, pieces of land with the game's own towers on them, small icons.
  python art/ui.py                               models and photographs all of it (about 3 minutes), then bakes game/assets/ui/*.png
  python art/ui.py --only=card_archer,panel*     only these pieces.   After new towers, castle or units:  --only=card_*,chip_*,foe_*,portrait
  python art/ui.py --only=towers                 the cards and chips of all twelve towers, as their models are now: the ONE command after new towers. A tower without a model gets a scaffold (card_scaffold and its like: what the game itself shows for a tower without pictures).
                   --models=<folder>,<folder>    looks for newer models of the towers in other copies of the game too.  --cpu  no graphics card (by itself while League is open)
  python art/ui.py --bake                        only the last step: shadows, outlines, compositions, import files
Frames: 1 Blender unit = 100 pixels of the 1600x900 layout, X right, Y up the screen, Z toward the player; the camera leans TILT degrees, so the
lower side of every slab shows, as hexagon fronts do in the valley. Light from the upper left. Pictures hold 2 pixels per layout pixel.
The nine-patch margins of the frames live in game/scripts/nine.gd."""
import sys, os, math, random, json, fnmatch
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(HERE, "shots", "ui"); DST = os.path.join(os.path.dirname(HERE), "game", "assets", "ui")
os.makedirs(RAW, exist_ok=True); os.makedirs(DST, exist_ok=True)
ARG = [a for a in sys.argv if a.startswith("--")]; ONLY = next((a[7:].split(",") for a in ARG if a.startswith("--only=")), None); SPP = int(next((a[6:] for a in ARG if a.startswith("--spp=")), "40"))
MODELS = next((a[9:] for a in ARG if a.startswith("--models=")), None)
want = lambda n: not ONLY or any(fnmatch.fnmatch(n, o) for o in ONLY)
PAD = 24; TOWERS = ["archer", "pikes", "mangonel", "frost", "knight", "little_trebuchet", "ballista", "trebuchet", "spire", "cannon", "bastion", "cathedral", "colossus"]; WORKS = ["farm", "lumber_camp", "mine", "mana_well"]; FOES = ["goblin", "orc", "wolf_rider", "troll", "lich"]
HORDE = ["harpy", "wyvern", "sneak", "shade", "ironclad", "juggernaut", "shaman", "necromancer", "skeleton", "champion", "newtling", "orc_raft", "river_troll", "troll_king", "iron_king", "wyvern_queen", "barrow_king", "rat_king"]          # units2.py, units3.py, units4.py and the four kings: faces for the panel, no land of their own
HORDE += ["shadow_king", "twin_ogres", "siege_turtle", "drowned_king"]          # mini bosses: painted, no render behind them
HORDE += ["hollow_king", "ash_wyrm", "night_mother", "spiderling", "brood_sac"]          # the big bads of night 50 (art/beasts.py) and what the last of them brings
TOWERS += ["axes", "kettle", "hammer", "rockets"]          # the dwarves
TOWERS += ["magma", "volcano", "dragon"]; TOWERS += ["boiling_oil", "drill_ring", "spear_thrower", "little_trebuchet"]          # and the Humans' tower for a cliff edge, the squire on his platform
TOWERS += ["grave_lantern", "burial_cart", "coffin_nailer"]          # sw2.py
TOWERS += ["ragged_scarecrow", "quill_fan", "offering_bowl"]          # art/sw3.py
TOWERS += ["roost_tree", "ledger_house", "grudge_urn"]          # sw4: Ravenfolk
TOWERS += ["gargoyle_ledge", "black_ferry", "locked_mausoleum"]          # Ravenfolk, art/sw5.py
TOWERS += ["toll_house", "hiring_hall", "old_raven"]          # the Ravenfolk of art/sw6.py
TOWERS += ["nine_black_bells", "raven_parliament"]          # art/sw7.py
TOWERS += ["caltrop_barrow", "watch_post", "swinging_log"]          # shared, art/sw8.py
TOWERS += ["foragers_hut", "barrel_ramp", "long_parapet"]          # sw9.py, shared
TOWERS += ["giant_slingshot", "war_drum", "hound_kennels"]          # art/sw10.py: nobody's towers
TOWERS += ["salvage_yard", "great_storehouse", "stone_terrace"]          # shared, art/sw11.py
TOWERS += ["chain_carousel", "mast_nets", "falling_wall"]          # art/sw12.py: nobody's towers
TOWERS += ["council_ring", "great_turntable", "great_portcullis"]          # art/sw13.py: nobody's towers
TOWERS += ["conch_horn", "harpoon_skiff", "rain_drum", "eel_run", "whirlpool_ring", "gulper_serpent", "kraken_cradle", "sky_whale", "twin_turrets", "thorn_hedge", "burr_thistle", "bough_bow", "owl_hollow", "wild_hives", "elven_treewalk", "vine_serpent", "hundredeyed_peacock"]          # the Tide Admiral, art/sw14.py, sw15.py; sw16.py for the Marshal
CASTLES = [w for w in ("marshal", "thane", "tollkeeper", "admiral", "druid") if os.path.exists(os.path.join(os.path.dirname(HERE), "game", "assets", "towers", "castle_"+w+".glb"))]; TOWERS += ["seat_"+w for w in CASTLES if os.path.exists(os.path.join(os.path.dirname(HERE), "game", "assets", "towers", "seat_"+w+".glb"))]          # chip_castle_<who>_<rank> and the houses of allies, card_seat_<who>
if ONLY and "towers" in ONLY: ONLY.remove("towers"); ONLY += [k+t for k in ("card_", "top_", "chip_") for t in TOWERS]
if ONLY: ONLY += ["top_"+o[5:] for o in ONLY if o.startswith("card_")]          # the game lays top_X over card_X: never one without the other
PXU = 180                                                      # raw pixels per hexagon unit for the pieces of land
CARD = (2.44, 2.40, 1.62); CHIP = (2.16, 2.14, .97)            # width, room above and below the middle of the grass
def model():
    global bpy, bmesh
    sys.path.insert(0, HERE); import kit, terrain as T; g = globals(); g.update({k: v for k, v in vars(kit).items() if not k.startswith("__")}); g["T"] = T
    TILT = math.radians(21); K60 = math.tan(math.radians(30)); rad = math.radians
    # ------------------------------------------------------------ materials
    def nodes(name, build):
        m = bpy.data.materials.get(name)
        if m: return m
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); build(nt, p); return m
    def noise_n(nt, scale, detail=3, dist=0.0, rough=.5):
        c = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise")
        for k, v in dict(Scale=scale, Detail=detail, Distortion=dist, Roughness=rough).items(): n.inputs[k].default_value = v
        nt.links.new(c.outputs["Object"], n.inputs["Vector"]); return n.outputs[0]
    def ramp(nt, fac, stops):
        r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for x, (pos, c) in zip(e, stops): x.position = pos; x.color = (*col(c), 1)
        nt.links.new(fac, r.inputs[0]); return r.outputs[0]
    def marble(shade=0):
        base = [("f6f1e7", "e8e2d8", "bcc0c9"), ("fffbf2", "f4eee2", "c9cdd6"), ("a8a9b0", "9a9ba4", "767a88"), ("6a6776", "565363", "423f4e")][shade]
        def b(nt, p):
            nt.links.new(ramp(nt, noise_n(nt, .9, 5, 1.1), [(.30, base[1]), (.468, base[0]), (.487, base[2]), (.506, base[0]), (.70, base[1])]), p.inputs["Base Color"])
            p.inputs["Roughness"].default_value = .42; p.inputs["Coat Weight"].default_value = .12
        return nodes("marble%d" % shade, b)
    def gold(shade=0):
        c = [("f6c648", "cf9128"), ("ffdc6e", "eeb03a"), ("8f8a86", "66636a"), ("ff9a4a", "c9562a")][shade]
        def b(nt, p):
            nt.links.new(ramp(nt, noise_n(nt, 7, 5, .4, .7), [(.36, c[1]), (.52, c[0]), (.8, c[0])]), p.inputs["Base Color"]); p.inputs["Metallic"].default_value = .5; p.inputs["Roughness"].default_value = .34
        return nodes("gold%d" % shade, b)
    ENAMEL = dict(ruby="8c1a16", wine="6a141b", blue="0f1a3c", bright="2450a8", sky="3a76dc", sky2="2f62c4", sky3="4f8df0", red="5a1420", ember="e0532b", slate="3b4461", night="16275e", azure="3aa0ee", goldface="e29a24", goldhot="f2b43a", golddim="b97d1c", goldtop="ffd873", goldtop2="ffe89c", goldtop3="e0a83a", steel="6b7288", dark="0a1022", cinder="6a201a", low="b0231c", pale="8fd6ff")
    def enamel(c, c2=None, y0=-.5, y1=.5):
        """Flat colour, or two colours from low to high on the screen (only behind pictures)."""
        def b(nt, p):
            p.inputs["Base Color"].default_value = (*lin(ENAMEL[c]), 1); p.inputs["Roughness"].default_value = .32; p.inputs["Coat Weight"].default_value = .25; p.inputs["Coat Roughness"].default_value = .14; p.inputs["Specular IOR Level"].default_value = .04
            if c.startswith("gold"): p.inputs["Metallic"].default_value = .10; p.inputs["Roughness"].default_value = .62; p.inputs["Coat Weight"].default_value = 0          # wide and calm: a shiny one burns out on its left bevel
            if c2:
                t = nt.nodes.new("ShaderNodeTexCoord"); x = nt.nodes.new("ShaderNodeSeparateXYZ"); m = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(t.outputs["Object"], x.inputs[0]); nt.links.new(x.outputs[1], m.inputs[0]); m.inputs[1].default_value = y0; m.inputs[2].default_value = y1
                r = nt.nodes.new("ShaderNodeMix"); r.data_type = "RGBA"; nt.links.new(m.outputs[0], r.inputs[0]); r.inputs[6].default_value = (*lin(ENAMEL[c]), 1); r.inputs[7].default_value = (*lin(ENAMEL[c2]), 1); nt.links.new(r.outputs[2], p.inputs["Base Color"])
        return nodes("enamel_%s_%s" % (c, c2), b)
    def plain(c, rough=.8, coat=0.0):
        def b(nt, p): p.inputs["Base Color"].default_value = (*col(c), 1); p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = coat
        return nodes("plain_%s_%s" % (c, rough), b)
    def obj(bm, m, smooth=False, name="o"):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = smooth
        me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
    # ------------------------------------------------------------ outlines (counter-clockwise, corners cut at the hexagon's own 60 degrees)
    def rect(w, h, c=.12): x, y, k = w/2, h/2, c*K60; return [(x, -y+c), (x, y-c), (x-k, y), (-x+k, y), (-x, y-c), (-x, -y+c), (-x+k, -y), (x-k, -y)]
    def hexa(w): r = w/2; return [(r*math.cos(rad(60*i)), r*math.sin(rad(60*i))) for i in range(6)]
    def lozenge(w, h): x, y = w/2, h/2; k = y*K60; return [(x, 0), (x-k, y), (-x+k, y), (-x, 0), (-x+k, -y), (x-k, -y)]
    def disc(r, n=28): return [(r*math.cos(2*math.pi*i/n), r*math.sin(2*math.pi*i/n)) for i in range(n)]
    class Path:
        """Points round an outline. The same points at another depth make the next ring, so bevels, chips and seams run true.
        joints: {edge: [distance from the edge's middle]} = seams between blocks, where a nine-patch may be cut and tiled."""
        def __init__(s, poly, seed=1, step=.13, joints=None, chips=.10, clear=.12):
            s.poly = poly; R = random.Random(seed); n = len(poly); s.pts = []; joints = joints or {}
            s.dir = [Vector((poly[(j+1) % n][0]-poly[j][0], poly[(j+1) % n][1]-poly[j][1])) for j in range(n)]
            for j in range(n):
                L = s.dir[j].length; s.pts.append((j, None, 0, 0, 0)); js = sorted(L/2+d for d in joints.get(j, [])); ends = [clear]+js+[L-clear]
                for a, b in zip(ends, ends[1:]):
                    if a in js: s.pts += [(j, a-.012, 0, 0, 0), (j, a, 0, 0, 1), (j, a+.012, 0, 0, 0)]
                    d = a+(.05 if a in js else 0); stop = b-(.05 if b in js else 0)
                    while d < stop:
                        s.pts.append((j, d, R.uniform(-1, 1), 0, 0))
                        if R.random() < chips and d+.16 < stop:   # a chip: down, across, up
                            w = R.uniform(.03, .075); k = R.uniform(.5, 1); s.pts += [(j, d+w*.6, 0, k, 0), (j, d+w*1.3, 0, k*R.uniform(.5, 1), 0), (j, d+w*2, 0, 0, 0)]; d += w*2
                        d += step*R.uniform(.6, 1.4)
        def ring(s, off, z, jig=0.0, chip=0.0, drop=0.0, seam=.03):
            out = []
            for j, d, r, c, q in s.pts:
                a = s.dir[j].normalized(); n1 = Vector((-a.y, a.x)); p = Vector(s.poly[j])
                if d is None: b = s.dir[j-1].normalized(); n0 = Vector((-b.y, b.x)); m = n0+n1; v = p+m*(off*2/m.length_squared)
                else: v = p+a*d+n1*(off+r*jig+c*chip)
                out.append((v.x, v.y, z-c*drop-q*seam-abs(r)*jig*.5))
            return out
    def loft(rings, m, cap=False, smooth=False):
        bm = bmesh.new(); R = [[bm.verts.new(p) for p in r] for r in rings]; n = len(R[0])
        for a, b in zip(R, R[1:]):
            for i in range(n): bm.faces.new((a[i], a[(i+1) % n], b[(i+1) % n], b[i]))
        if cap: bm.faces.new(R[-1])
        o = obj(bm, m, smooth)
        if cap: o.data.polygons[-1].use_smooth = False           # the calm middle stays dead flat, whatever its outline
        return o
    def seams(period, n): return [period*(i-n/2) for i in range(n+1)]          # n blocks side by side in the middle of a rail: nine.gd takes them in turn, so no crack returns at every step
    def smoothpath(poly): return Path(poly, 1, 9, None, 0, clear=99)
    def slab(poly, z, h, m, b=.02, smooth=False): P = smoothpath(poly); return loft([P.ring(0, z, seam=0), P.ring(0, z+h-b, seam=0), P.ring(b, z+h, seam=0)], m, cap=True, smooth=smooth)
    # ------------------------------------------------------------ the parts everything is made of
    def frame(poly, w=.13, h=.16, face="blue", seed=1, joints=None, shade=0, inlay=True, chips=.12, bead=.022, bev=.035, gshade=0, dome=.018, step=.13, pillow=.08, floor=0.0):
        """Marble rail w wide with a chiselled edge, a gold line let into it, a gold wire, and the enamel lying below."""
        P = Path(poly, seed, step, joints, chips, clear=max(.06, w*.75)); b = bev
        loft([P.ring(-.012, -.02), P.ring(-.004, h-b*1.15, .005, .016, .045), P.ring(b, h, .010, .058, .006), P.ring(w-b*.8, h, .003), P.ring(w-.004, h-b*.9, .002), P.ring(w, .0)], marble(shade))
        if inlay: a = w*.36; t = max(.016, w*.15); loft([P.ring(a, h-.004), P.ring(a+t*.3, h+.010), P.ring(a+t*.7, h+.010), P.ring(a+t, h-.004)], gold(gshade))
        Q = smoothpath(poly)
        if bead: loft([Q.ring(w-.006, .02, seam=0), Q.ring(w-.004, h*.52, seam=0), Q.ring(w+bead*.5, h*.52+bead*.5, seam=0), Q.ring(w+bead, h*.50, seam=0), Q.ring(w+bead, 0, seam=0)], gold(gshade))
        e = w+bead; z = max(h*.30, floor); u = pillow; loft([Q.ring(e-.01, z-dome*1.6, seam=0), Q.ring(e+u*.26, z-dome*.5, seam=0), Q.ring(e+u*.65, z-dome*.08, seam=0), Q.ring(e+u, z, seam=0)], enamel(face) if isinstance(face, str) else face, cap=True, smooth=True)
    def star(x, y, z, r, h=.05, thin=.24, m=None, long=1.0, n=4, turn=0.0):
        h *= .62; bm = bmesh.new(); top = bm.verts.new((x, y, z+h)); o = []
        for i in range(2*n): a = math.pi*i/n+math.pi/2+turn; q = r*(long if i % (2*n) in (0, n) else 1) if i % 2 == 0 else r*thin; o.append(bm.verts.new((x+q*math.cos(a), y+q*math.sin(a), z)))
        for i in range(2*n): bm.faces.new((o[i], o[(i+1) % (2*n)], top))
        return obj(bm, m or gold(1))
    def gem(x, y, z, r, c="azure", h=.04, sides=6, setting=True, line=1):
        ring_ = lambda q: smoothpath([(x+q*math.cos(2*math.pi*i/sides), y+q*math.sin(2*math.pi*i/sides)) for i in range(sides)])
        if setting: S = ring_(r+.018); loft([S.ring(0, z-.02), S.ring(.003, z+h*.4), S.ring(.016, z+h*.45), S.ring(.02, z)], gold(line))
        P = ring_(r); loft([P.ring(0, z), P.ring(r*.12, z+h*.55), P.ring(r*.42, z+h)], enamel(c), cap=True)
    def boss(x, y, w=.36, h=.24, face="bright", seed=3, st=True, shade=0, line=0):
        """A hexagon of marble that locks a corner: enamel eye, gold star."""
        q = [(x+a, y+b) for a, b in hexa(w)]; P = Path(q, seed, .09, None, .16, clear=.05); r = w*.17
        loft([P.ring(-.01, -.02), P.ring(0, h-.035, .003, .010, .03), P.ring(.034, h, .006, .035, .004), P.ring(r, h, .002), P.ring(r+.008, h-.03)], marble(shade))
        loft([P.ring(r-.004, h-.02), P.ring(r+.004, h+.004), P.ring(r+.018, h+.004), P.ring(r+.024, h-.03)], gold(line)); Q = smoothpath(q); loft([Q.ring(r+.018, h-.04), Q.ring(r+.03, h-.022), Q.ring(r+.045, h-.018)], enamel(face), cap=True, smooth=True)
        if st: star(x, y, h-.018, w*.31, .055, .34, gold(1))
    def crack(pts, z, w=.007):
        bm = bmesh.new(); L = []
        for i, (x, y) in enumerate(pts): a = Vector(pts[max(i-1, 0)]); b = Vector(pts[min(i+1, len(pts)-1)]); d = (b-a).normalized(); t = w*(1-i/(len(pts)-1)*.8); L.append((bm.verts.new((x-d.y*t, y+d.x*t, z)), bm.verts.new((x+d.y*t, y-d.x*t, z))))
        for a, b in zip(L, L[1:]): bm.faces.new((a[0], a[1], b[1], b[0]))
        return obj(bm, plain("8b8894", .9))
    def moss(pts, z, r=.05, n=26, seed=1, hang=.10, flowers=0):
        """Chunky cushions along a line, a few hanging over the edge."""
        R = random.Random(seed); C = ["6f9a3a", "82ad42", "5b8433", "9abf4f"]; segs = [(Vector(a), Vector(b)) for a, b in zip(pts, pts[1:])]; tot = sum((b-a).length for a, b in segs)
        for i in range(n):
            d = R.random()*tot
            for a, b in segs:
                if d <= (b-a).length: break
                d -= (b-a).length
            u = (b-a).normalized(); p = a+u*min(d, (b-a).length); e = 1-abs(2*(i/n)-1)*.35; q = 1.12*r*R.uniform(.45, 1.05)*e; off = R.uniform(-1, 1)*r*.8
            ball(q, (p.x-u.y*off, p.y+u.x*off-R.random()**3*hang, z+R.uniform(-.02, .012)), "moss", (1.25, 1, .62), 2, .55, seed*31+i).data.materials[0] = plain(R.choice(C), .95)
        for i in range(n//4):
            a, b = R.choice(segs); p = a.lerp(b, R.random()); t = R.uniform(-.5, .5); l = r*R.uniform(1.2, 1.9); tube([(p.x, p.y, z), (p.x+t*l*.5, p.y+l*.6, z+.05), (p.x+t*l, p.y+l, z+.05)], [r*.16, r*.13, 0], "moss", 5).data.materials[0] = plain("8fbb45", .9)
        for i in range(flowers):
            a, b = R.choice(segs); p = a.lerp(b, R.random())
            for k in range(5): t = k*1.2566; ball(.016, (p.x+.02*math.cos(t), p.y+.02*math.sin(t), z+.065), "snow", (1, 1, .5), 1).data.materials[0] = plain("ffffff", .7)
            ball(.012, (p.x, p.y, z+.075), "gold", (1, 1, .7), 1).data.materials[0] = plain("f3bd48", .7)
    # ------------------------------------------------------------ the photograph
    import subprocess
    try: BUSY = "--cpu" in ARG or "league" in subprocess.run(["tasklist"], capture_output=True, text=True, errors="replace", creationflags=0x08000000).stdout.lower()
    except Exception: BUSY = True
    def card_gpu(s):          # never the graphics card while he plays
        s.render.engine = "CYCLES"; s.cycles.samples = SPP; s.cycles.use_denoising = True; s.cycles.max_bounces = 4; s.render.film_transparent = True; s.view_settings.view_transform = "Standard"; s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"; s.render.resolution_percentage = 100
        if BUSY: s.cycles.device = "CPU"; return
        try:
            p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "CUDA"; p.get_devices()
            for d in p.devices: d.use = d.type == "CUDA"
            s.cycles.device = "GPU"
        except Exception as e: print("NOTE cpu", e)
    def snap(name, w, h, z=.16, pad=PAD/100, k=2):
        """Straight on: w x h layout units plus pad, k pixels per layout pixel."""
        s = bpy.context.scene; card_gpu(s); s.render.resolution_x = round((w+2*pad)*100*k); s.render.resolution_y = round((h+2*pad)*100*k); q = 1/math.cos(TILT)
        for o in s.objects:
            if o.type == "MESH": o.data.transform(Matrix.Diagonal((1, q, 1, 1)))
        wd = bpy.data.worlds.new("w"); s.world = wd; wd.use_nodes = True; nt = wd.node_tree; b = next(n for n in nt.nodes if n.type == "BACKGROUND"); c = nt.nodes.new("ShaderNodeTexCoord"); d = nt.nodes.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; d.inputs[1].default_value = Vector((-.62, .52, .58)).normalized(); nt.links.new(c.outputs["Generated"], d.inputs[0])
        nt.links.new(ramp(nt, d.outputs["Value"], [(.05, "5c6fa8"), (.6, "b9cdf0"), (.97, "fff6e0")]), b.inputs[0]); b.inputs[1].default_value = .72
        for v, en, cl, an in (((-.60, .58, .72), 2.35, (1, .93, .80), .10), ((.7, -.5, .8), .25, (.7, .8, 1), .5)): sun(-Vector(v), en, cl, an)
        cd = bpy.data.cameras.new("c"); cd.type = "ORTHO"; cd.clip_end = 60; cd.ortho_scale = max(w, h)+2*pad; o = bpy.data.objects.new("_cam", cd); s.collection.objects.link(o); s.camera = o; o.rotation_euler = (TILT, 0, 0); o.location = Vector((0, 0, z))+Vector((0, -math.sin(TILT), math.cos(TILT)))*20; shoot(name)
    def sun(d, en, cl, an): l = bpy.data.lights.new("l", "SUN"); l.energy = en; l.color = cl; l.angle = an; o = bpy.data.objects.new("_sun", l); o.rotation_euler = Vector(d).to_track_quat("-Z", "Y").to_euler(); bpy.context.scene.collection.objects.link(o)
    def shoot(name): bpy.context.scene.render.filepath = os.path.join(RAW, name+".png"); bpy.ops.render.render(write_still=True); print("OK", name, flush=True)
    P_ = {}
    def piece(f): P_[f.__name__] = f; return f
    # ------------------------------------------------------------ frames
    def _window(name, face, eye):
        w, h = 6.4, 5.0; J = {i: seams(1.4, 3 if i in (2, 6) else 2) for i in (0, 2, 4, 6)}; frame(rect(w, h, .30), .23, .20, face, 5, J, chips=.16, bead=.03, bev=.05)
        for x in (-1, 1):
            for y in (-1, 1): boss(x*(w/2-.20), y*(h/2-.18), .50, .27, eye, 7+x+2*y)
        crack([(-1.16, 2.50), (-1.12, 2.42), (-1.15, 2.37), (-1.09, 2.30)], .202); crack([(1.36, 2.28), (1.32, 2.36), (1.36, 2.41), (1.33, 2.49)], .202); crack([(3.20, -.55), (3.13, -.58), (3.10, -.52), (3.02, -.56)], .202); crack([(.40, -2.50), (.44, -2.42), (.41, -2.37), (.46, -2.30)], .202); snap(name, w, h, .20)
    P_["window"] = lambda: _window("window", "blue", "bright"); P_["window_red"] = lambda: _window("window_red", "red", "cinder")
    @piece
    def panel(): w = h = 3.9; frame(rect(w, h, .17), .115, .14, "blue", 11, {i: seams(1.0, 3) for i in (0, 2, 4, 6)}, chips=.17, bead=.02); crack([(-.62, 1.95), (-.60, 1.90), (-.63, 1.87), (-.60, 1.83)], .142, .006); crack([(1.95, .22), (1.90, .20), (1.87, .23), (1.83, .20)], .142, .006); snap("panel", w, h, .14)
    @piece
    def stand(): w, h = 3.9, 1.3; frame(rect(w, h, .14), .105, .15, "blue", 23, {0: [-.2, .2], 4: [-.2, .2], 2: seams(.5, 6), 6: seams(1.0, 3)}, chips=.18, bead=.02, bev=.036, pillow=.045); crack([(.62, .65), (.60, .61), (.63, .58), (.61, .55)], .152, .006); snap("stand", w, h, .15)
    @piece
    def plaque(): w, h = 4.5, .52; frame(lozenge(w, h), .078, .12, "blue", 4, {1: seams(.9, 4), 4: seams(.9, 4)}, chips=.16, bead=.017, bev=.026); snap("plaque", w, h, .12)
    @piece
    def nameplate(): w, h = 1.4, .34; frame(lozenge(w, h), .05, .10, "blue", 19, {1: [-.3, .3], 4: [-.3, .3]}, inlay=False, chips=.10, bead=.015, bev=.020, dome=.004); snap("nameplate", w, h, .10)
    def _hang(name, face, eye, shade, line):
        w, h = 4.30, .555; f = 1.74; top = f+(h+.5)*K60; frame([(-f, -h/2), (f, -h/2), (top, h/2+.5), (-top, h/2+.5)], .105, .16, face, 8, {0: [-1.2, -.42, .42, 1.2], 1: [0], 3: [.1]}, shade, chips=.20, bead=.022, bev=.036, gshade=line)
        if line: frame([(x, y-h/2+.055) for x, y in lozenge(2*(f-.015)+.16, .22)], .052, .27, "dark", 19, {1: [-1.0, 0, 1.0], 4: [-1.0, 0, 1.0]}, shade, inlay=False, chips=.14, bead=0, bev=.026, gshade=3, dome=0, floor=.175)          # a channel cut into the rail: its dark floor lies above the marble of the banner itself, else that shows through
        else:
            for x in (-1, 1): stone(x*(f-.015), -h/2+.055, .23, eye, 12+x, shade, line)
        snap(name, w, h, .16)
    def stone(x, y, w, eye, seed, shade, line): boss(x, y, w, .24, eye, seed, False, shade, line); gem(x, y, .22, w*.13, "azure" if line == 0 else "ember", .03, 6, False)
    P_["stone_night"] = lambda: (stone(0, 0, .36, "cinder", 13, 2, 3), snap("stone_night", .36, .32, .16, .10))
    P_["hang_day"] = lambda: _hang("hang_day", "blue", "bright", 0, 0); P_["hang_night"] = lambda: _hang("hang_night", "red", "cinder", 2, 3)
    @piece
    def bar(): w, h = 3.4, .28; frame(lozenge(w, h), .045, .09, "dark", 19, {1: seams(.9, 3), 4: seams(.9, 3)}, inlay=False, chips=.10, bead=.014, bev=.018, dome=.004); snap("bar", w, h, .09)
    def _button(name, face, sh, gs, low=0):
        w, h = 2.8, .80; J = {2: seams(.9, 2), 6: seams(.9, 2)}; H_ = .17; q = rect(w, h, .22); P = Path(q, 15, .13, J, .16, clear=.09); Q = smoothpath(q); z = H_+.02-low
        loft([P.ring(-.012, -.02), P.ring(-.004, H_-.045, .004, .012, .035), P.ring(.034, H_, .007, .045, .004), P.ring(.076, H_, .002), P.ring(.086, H_-.03), P.ring(.086, 0)], marble(sh))
        loft([P.ring(.088, 0, seam=0), P.ring(.090, z-.035, seam=0), P.ring(.115, z, seam=0), P.ring(.130, z, seam=0), P.ring(.142, z-.018, seam=0)], gold(gs)); loft([Q.ring(.140, z-.03), Q.ring(.165, z-.010), Q.ring(.20, z-.002), Q.ring(.235, z)], enamel(face, {"goldface": "goldtop", "goldhot": "goldtop2", "golddim": "goldtop3"}.get(face), -.28, .28), cap=True, smooth=True)
        E = smoothpath(rect(w-.37, h-.37, .15)); loft([E.ring(0, z-.001), E.ring(.004, z+.008), E.ring(.010, z+.008), E.ring(.014, z-.001)], gold(1 if gs < 2 else 2)); snap(name, w, h, H_)          # a fine engraved line inside the face
    for n_, a_ in dict(gold_normal=("goldface", 0, 1), gold_hover=("goldhot", 1, 1), gold_pressed=("golddim", 0, 0, .06), gold_disabled=("steel", 2, 2), blue_normal=("bright", 0, 0), blue_hover=("sky", 1, 1), blue_pressed=("night", 0, 0, .06), blue_disabled=("slate", 2, 2)).items(): P_["button_"+n_] = (lambda n, a: lambda: _button("button_"+n, *a))(n_, a_)
    def _slim(name, face, gs, low=0):
        """The second kind of button: no marble, a slip of enamel in a gold wire. Fixed height."""
        w, h = 1.6, .46; q = rect(w, h, .13); P = Path(q, 9, .2, None, 0, clear=.1); z = .085-low; loft([P.ring(-.004, -.03), P.ring(0, z-.02), P.ring(.010, z), P.ring(.026, z), P.ring(.034, z-.018)], gold(gs)); loft([P.ring(.032, z-.03), P.ring(.045, z-.018), P.ring(.075, z-.006), P.ring(.105, z-.004)], enamel(face, {"bright": "sky2", "sky": "sky3"}.get(face), -.16, .22), cap=True, smooth=True); snap(name, w, h, .085)
    for n_, a_ in dict(normal=("bright", 0), hover=("sky", 1), pressed=("night", 0, .03), disabled=("slate", 2), warn=("low", 1)).items(): P_["slim_"+n_] = (lambda n, a: lambda: _slim("slim_"+n, *a))(n_, a_)
    def _hint(name, face): w, h = 1.6, .34; P = smoothpath(lozenge(w, h)); loft([P.ring(0, -.03), P.ring(.002, .045), P.ring(.008, .058), P.ring(.020, .058), P.ring(.026, .044)], gold(0)); loft([P.ring(.024, .036), P.ring(.036, .046), P.ring(.055, .048)], enamel(face), cap=True, smooth=True); snap(name, w, h, .05)
    P_["hint"] = lambda: _hint("hint", "blue"); P_["hint_red"] = lambda: _hint("hint_red", "wine")
    @piece
    def tag():
        """The red plate under a price that cannot be paid."""
        w, h = .8, .24; P = smoothpath(rect(w, h, .055)); loft([P.ring(0, 0), P.ring(.001, .035), P.ring(.007, .046), P.ring(.014, .046), P.ring(.018, .036)], gold(0)); loft([P.ring(.016, .028), P.ring(.026, .037), P.ring(.040, .039)], enamel("ruby"), cap=True, smooth=True); snap("tag", w, h, .04, .03)
    @piece
    def drape():
        """A long blue banner on a gold rod, behind the Marshal in the title window: slow folds, a hem of gold, a star woven in the cloth."""
        nx, ny = 280, 420; tip = lambda t, n, R, q: (lambda a: R*q*math.sin(math.pi/n)/(R*math.sin(a)+q*math.sin(math.pi/n-a)))(abs((t+math.pi/n) % (2*math.pi/n)-math.pi/n)); W, H = 1.06, 1.98; bm = bmesh.new(); la = bm.loops.layers.float_color.new("Col"); G = []
        def at(u, v): x = u*W*(1-.03*math.sin(v*2.2)); return (x+.012*math.sin(v*6+u*3), 1.98-v*(3.92-.55*(1-abs(u))), .10+(.028+.050*v)*math.sin(u*8.2+.6*math.sin(v*2.1)+.5)+.018*math.sin(u*17+v*1.3))
        for j in range(ny+1): G.append([bm.verts.new(at(-1+2*i/nx, j/ny)) for i in range(nx+1)])
        for j in range(ny):
            for i in range(nx):
                f = bm.faces.new((G[j][i], G[j+1][i], G[j+1][i+1], G[j][i+1])); f.smooth = True; u = -1+2*(i+.5)/nx; v = (j+.5)/ny; px, py, _ = at(u, v); x, y = px, py-at(0, .285)[1]; a = math.atan2(y, x); d = math.hypot(x, y); c = "1a3680"
                if .905 > abs(u) > .855 or .955 < v < .972: c = "d9a43a"
                elif d < tip(a, 4, .60, .17) or d < tip(a+math.pi/4, 4, .40, .17) or .66 < d < .69 or .73 < d < .745: c = "3560bd"
                for l in f.loops: l[la] = (*col(c), 1)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new("d"); bm.to_mesh(me); bm.free(); me.materials.append(mat("vc")); o = bpy.data.objects.new("d", me); bpy.context.scene.collection.objects.link(o)
        for k, r_ in ((1.10, .034),): tube([(-k, 2.0, .12), (k, 2.0, .12)], r_, "gold", 14).data.materials[0] = gold(1)
        for x in (-1.13, 1.13): ball(.062, (x, 2.0, .12), "gold", (1, 1, 1), 3).data.materials[0] = gold(1)
        for x in (-.86, -.43, 0, .43, .86): tube([(x-.045, 2.0, .12), (x+.045, 2.0, .12)], .052, "gold", 14).data.materials[0] = gold(0)
        snap("drape", 2.5, 4.3, .12, .06)
    def _ribbon(name, cloth, back, hem):
        """The cloth that carries an announcement: a calm middle that may grow, folds only near the ends, two tails cut like a swallow's behind it."""
        W, H, D = 2.6, .82, .20; ease = lambda t: max(0, min(1, t))**2*(3-2*max(0, min(1, t)))
        def cloth_(nx, ny, at, color):
            bm = bmesh.new(); la = bm.loops.layers.float_color.new("Col"); G = [[bm.verts.new(at(-1+2*i/nx, -1+2*j/ny)) for i in range(nx+1)] for j in range(ny+1)]
            for j in range(ny):
                for i in range(nx):
                    f = bm.faces.new((G[j][i], G[j][i+1], G[j+1][i+1], G[j+1][i])); f.smooth = True; c = (*col(color(-1+2*(i+.5)/nx, -1+2*(j+.5)/ny)), 1)
                    for l in f.loops: l[la] = c
            me = bpy.data.meshes.new("r"); bm.to_mesh(me); bm.free(); me.materials.append(mat("vc")); o = bpy.data.objects.new("r", me); bpy.context.scene.collection.objects.link(o)
        def band(v, k): v = abs(v); return hem if .872 < v < .925 or .840 < v < .852 else k
        def main(u, v): x = u*W; e = ease((abs(x)-1.45)/.9); return (x, D/2+v*(H+.030*e*math.sin(x*5.2)), .20+.055*e*math.sin(abs(x)*8.4+v*.35)-.05*abs(v)**7-.10*ease((abs(x)-2.38)/.22))
        cloth_(520, 120, main, lambda u, v: band(v, cloth))
        for s_ in (-1, 1):
            X0, X1 = 2.22, 3.42
            def tail(u, v, s_=s_): t = (u+1)/2; w = (H-.05)+.03*math.sin(t*5+v); x = X0+(X1-.34*(1-abs(v))-X0)*t; return (s_*x, -D/2-.03-.05*t+v*w, .045+.045*ease(t*3)*math.sin(t*9.5+v*.5+.6)-.03*abs(v)**7)
            G_ = lambda u, v: hem if abs(v) < .925 and (1-u)/2*1.2 < .105 and (1-u)/2*1.2 > .055 else band(v, back)
            cloth_(180, 110, tail, G_)
            y0 = D/2-H; me = bpy.data.meshes.new("f"); me.from_pydata([(s_*W*.998, y0+.01, .10), (s_*X0, y0+.01, .10), (s_*X0, -D/2-.03-(H-.05), .05)], [], [(0, 1, 2)]); me.materials.append(mat("vc")); la = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
            for q in la.data: q.color = (*col(mix(back, "05070f", .55)), 1)
            bpy.context.scene.collection.objects.link(bpy.data.objects.new("f", me))
        for o in bpy.context.scene.objects:
            if o.type == "MESH": bm = bmesh.new(); bm.from_mesh(o.data); [f.normal_flip() for f in bm.faces if f.normal.z < 0]; bm.to_mesh(o.data); bm.free()
        snap(name, 7.0, 1.90, .10)
    @piece
    def ribbon(): _ribbon("ribbon", "102a7c", "0b1d58", "dca83e")
    @piece
    def ribbon_night(): _ribbon("ribbon_night", "5e0d1a", "3e0812", "cf8a3a")
    @piece
    def back():
        """The portrait's hexagon; the Marshal is laid over it in the bake."""
        w = 1.66; frame(hexa(w), .135, .20, enamel("night", "sky", -.6, .8), 12, None, 0, chips=.17, bead=.026, bev=.042, step=.14)
        for i in range(6): a = rad(60*i); r = w/2-.09; gem(r*math.cos(a), r*math.sin(a), .198, .038, "azure", .035, 6)
        crack([(.40, .72), (.38, .66), (.42, .62), (.40, .58)], .203); snap("back", w, w*math.sqrt(3)/2, .20)
    @piece
    def medal(): w = .60; frame(hexa(w), .066, .14, "blue", 17, None, 0, inlay=False, chips=.12, bead=.018, bev=.026, step=.10, pillow=.05); snap("medal", w, w*.866, .14)
    @piece
    def token(): w = .72; frame(hexa(w), .070, .14, enamel("cinder", "ember", -.4, .5), 6, None, 3, inlay=False, chips=.22, bead=.018, bev=.030, step=.09, gshade=3, pillow=.05); snap("token", w, w*.866, .14, .08)
    def _key(name, face, line, m): w = .31; P = smoothpath(hexa(w)); loft([P.ring(0, 0), P.ring(.002, .05), P.ring(.014, .07), P.ring(.030, .07), P.ring(.036, .055)], m); loft([P.ring(.034, .04), P.ring(.045, .052), P.ring(.055, .054)], enamel(face), cap=True, smooth=True); snap(name, w, w*.866, .07, .05)
    P_["key"] = lambda: _key("key", "night", 0, gold(0)); P_["key_on"] = lambda: _key("key_on", "goldhot", 1, marble(1)); P_["key_off"] = lambda: _key("key_off", "slate", 2, gold(2))
    def _key2(name, face, line, m): w, h = .62, .31*.866; P = smoothpath(lozenge(w, h)); loft([P.ring(0, 0), P.ring(.002, .05), P.ring(.014, .07), P.ring(.030, .07), P.ring(.036, .055)], m); loft([P.ring(.034, .04), P.ring(.045, .052), P.ring(.055, .054)], enamel(face), cap=True, smooth=True); snap(name, w, h, .07, .05)
    P_["key2"] = lambda: _key2("key2", "night", 0, gold(0)); P_["key2_on"] = lambda: _key2("key2_on", "goldhot", 1, marble(1)); P_["key2_off"] = lambda: _key2("key2_off", "slate", 2, gold(2))
    def _size(n, ink):
        """How many hexagons a tower takes: one, three or seven little cells, set like the land."""
        d = {1: .145, 3: .104, 7: .071}[n]; c = [(d*math.cos(rad(30+60*k)), d*math.sin(rad(30+60*k))) for k in range(6)]; at = {1: [(0, 0)], 3: [(0, 0), c[0], c[5]], 7: [(0, 0)]+c}[n]; mx = sum(p[0] for p in at)/n
        for x, y in at: P = smoothpath([(x-mx+a, y+b) for a, b in hexa(d*1.02)]); loft([P.ring(0, 0), P.ring(.003, .020), P.ring(d*.16, .032)], plain("3a2408", .7) if ink else plain("ffdf94", .5), cap=True)
        snap("size%s_%d" % ("_on" if ink else "", n), .26, .26, .02, .02)
    for n_ in (1, 3, 7): P_["size_%d" % n_] = (lambda n: lambda: _size(n, False))(n_); P_["size_on_%d" % n_] = (lambda n: lambda: _size(n, True))(n_)
    def _pip(name, c, line, st=False): gem(0, 0, .05, .085, c, .05, 6, True, line); snap(name, .26, .24, .06, .05)
    P_["pip_done"] = lambda: _pip("pip_done", "azure", 1); P_["pip_now"] = lambda: _pip("pip_now", "goldhot", 1); P_["pip_later"] = lambda: _pip("pip_later", "slate", 2)
    @piece
    def rule():
        """The line under a heading: gold wire swelling to a star."""
        for s in (-1, 1): P = smoothpath([(s*.10, -.014), (s*1.3, -.003), (s*1.3, .003), (s*.10, .014)][::s]); loft([P.ring(0, 0), P.ring(.0025, .02)], gold(1), cap=True); gem(s*.18, 0, .01, .026, "azure", .02, 6)
        star(0, 0, 0, .095, .05, .30, gold(1)); snap("rule", 2.7, .22, .02, .03)
    @piece
    def pointer(): P = Path([(.17, .06), (-.17, .06), (0, -.13)], 2, .1, None, .1, clear=.05); loft([P.ring(0, -.02), P.ring(0, .10, .002, .01, .02), P.ring(.026, .125, .003), P.ring(.030, .125)], marble(0), cap=True); P = smoothpath([(.10, .035), (-.10, .035), (0, -.075)]); loft([P.ring(0, .12), P.ring(.008, .136)], gold(0), cap=True); snap("pointer", .36, .22, .12, .08)
    P_["moss"] = lambda: (moss([(-.42, -.22), (-.40, .16), (-.28, .25), (.10, .27)], .02, .058, 46, 3, .10, 2), snap("moss", 1.1, .80, .02, .08))
    def _arr(name, lit):
        """One step of speed: a socket in gold wire, filled with gold when it runs."""
        P = smoothpath([(.13, 0), (-.10, .17), (-.10, -.17)]); loft([P.ring(0, 0), P.ring(.002, .03), P.ring(.010, .042), P.ring(.022, .042), P.ring(.028, .028)], gold(1 if lit else 0))
        loft([P.ring(.024, .020), P.ring(.034, .046), P.ring(.052, .056)] if lit else [P.ring(.024, .016), P.ring(.036, .012)], plain("ffd25e", .45) if lit else enamel("night"), cap=True); snap(name, .30, .40, .04, .04)
    P_["fast"] = lambda: _arr("fast", True); P_["fast_off"] = lambda: _arr("fast_off", False)
    @piece
    def chevron(): P = smoothpath([(0, -.085), (.125, .025), (.125, .095), (0, -.005), (-.125, .095), (-.125, .025)]); loft([P.ring(0, 0), P.ring(.002, .02), P.ring(.014, .032)], plain("ffffff", .7), cap=True); snap("chevron", .28, .22, .03, .02, 4)
    @piece
    def tick(): P = smoothpath([(-.03, -.115), (.155, .10), (.10, .145), (-.035, -.02), (-.095, .035), (-.145, -.015)]); loft([P.ring(0, 0), P.ring(.003, .03), P.ring(.016, .045)], gold(1), cap=True); snap("tick", .34, .32, .04, .02, 4)
    @piece
    def horn():
        N = 44; pts = []; R = []
        for i in range(N+1): t = i/N; a = rad(206+t*150); rr = .46-.04*t; pts.append((rr*math.cos(a)*1.10-.02, rr*math.sin(a)*.92+.18, .22+.05*t)); R.append(.042+.155*t**1.35)
        def bone(nt, p): v = nt.nodes.new("ShaderNodeVertexColor"); v.layer_name = "Col"; nt.links.new(v.outputs["Color"], p.inputs["Base Color"]); p.inputs["Roughness"].default_value = .35; p.inputs["Coat Weight"].default_value = .3
        ivory = lambda c, n: mix("6a4426", "d2a86e", min(1, (c.x+.55)/.35)) if c.x < -.2 else mix("d2a86e", "fff3d6", min(1, (c.x+.2)/.35)); o = tube(pts, R, ivory, 26); o.data.materials[0] = nodes("ivory", bone)
        def hoop(i, n, r): tube([pts[i], pts[i], pts[i+n], pts[i+n]], [R[i], R[i]+r, R[i+n]+r, R[i+n]], "gold", 26).data.materials[0] = gold(1)
        hoop(1, 3, .035); hoop(14, 3, .030); hoop(17, 1, .018); hoop(29, 3, .032); hoop(32, 1, .018); e = Vector(pts[-1]); d = (e-Vector(pts[-3])).normalized()
        tube([e-d*.07, e+d*.03, e+d*.05], [R[-1]+.012, R[-1]+.055, R[-1]+.02], "gold", 30).data.materials[0] = gold(1); tube([e+d*.045, e+d*.056], [R[-1]-.02]*2, "black", 26).data.materials[0] = plain("2a160c")
        a, b = Vector(pts[15]), Vector(pts[30]); q = [a, a+Vector((-.03, .30, .05)), Vector((.02, .38, .3)), b+Vector((-.06, .26, .05)), b]; c = [q[0]*(1-t)**4+q[1]*4*t*(1-t)**3+q[2]*6*t*t*(1-t)**2+q[3]*4*t**3*(1-t)+q[4]*t**4 for t in [i/24 for i in range(25)]]; tube(c, .026, "royal", 10).data.materials[0] = plain("2f6ae0", .6); snap("horn", 1.2, 1.05, .16, .10)
    # ------------------------------------------------------------ prices: one coin, one log, one block, one crystal, readable at 18 pixels
    def mini_gold(): P = smoothpath(disc(.19)); loft([P.ring(0, 0, seam=0), P.ring(0, .05, seam=0), P.ring(.012, .07, seam=0), P.ring(.038, .07, seam=0), P.ring(.046, .05, seam=0)], gold(1)); P = smoothpath(disc(.15)); loft([P.ring(0, .05), P.ring(.004, .052)], gold(0), cap=True); star(0, 0, .055, .125, .07, .36, plain("fff0ae", .4))
    def mini_wood():
        a, b = Vector((-.090, -.050, .24)), Vector((.105, .065, .0)); d = (b-a).normalized(); tube([a, b], [.132, .128], lambda c, n: mix("9a5f38", "61361a", .5+.5*math.sin(math.atan2(n.y, n.x+n.z)*9)), 18); tube([a-d*.02, a-d*.001], [.122, .136], "f0bd74", 22); tube([a-d*.026, a-d*.021], [.088, .092], "b87840", 22); tube([a-d*.031, a-d*.027], [.062, .064], "f6cd90", 22); tube([a-d*.036, a-d*.032], [.022, .024], "b87840", 14)
    def mini_stone():
        for x, y, w, h, c, l in ((.0, -.100, .40, .185, "93a0ba", "c3cde0"), (-.030, .098, .285, .170, "aeb9cf", "eaf0fa")): q = [(x+a, y+b) for a, b in rect(w, h, .035)]; slab(q, 0, .12, plain(c, .6), .030); slab([(x+a, y+b) for a, b in rect(w-.10, h-.085, .015)], .11, .025, plain(l, .6), .014)
    def mini_mana():
        q = [(0, .21), (-.135, .09), (-.135, -.09), (0, -.21), (.135, -.09), (.135, .09)]; t = [(x*.42, y*.5) for x, y in q]; cs = ("8fd4ff", "c4ecff", "5fb8ff", "2f7de8", "1a50b8", "2468d6")
        for i in range(6): bm = bmesh.new(); j = (i+1) % 6; bm.faces.new([bm.verts.new(p) for p in ((*q[i], .02), (*q[j], .02), (*t[j], .09), (*t[i], .09))]); obj(bm, plain(cs[i], .3, .3))
        bm = bmesh.new(); bm.faces.new([bm.verts.new((*p, .09)) for p in t]); obj(bm, plain("5fb4ff", .25, .3))
    for f_ in (mini_gold, mini_wood, mini_stone, mini_mana): P_[f_.__name__] = (lambda f: lambda: (f(), snap(f.__name__, .44, .44, .06, .03, 4)))(f_)
    # ------------------------------------------------------------ pieces of land
    PITCH = 34.0; V3 = lambda *a: Vector(a); nz = lambda x, y, z=0, k=1.0: noise.noise(V3(x*k, y*k, z*k))
    LAND = dict(
     grass=dict(top="5f9c2c", light="86bd3c", rim="c9e56a", lip="4f8a26", lipd="33611b", soil=["7c4a2c", "64371f", "874f2d", "5a301c", "74432a"], hl="e0a870"),
     forest=dict(top="528d30", light="6fae3e", rim="b9e060", lip="3f7426", lipd="284f1b", soil=["6d4229", "58311d", "76482c", "4f2b1a", "664026"], hl="d09a68"),
     rock=dict(top="8f8d97", light="a9a7b0", rim="d9d8de", lip="7d7b86", lipd="5c5a66", soil=["86848f", "716f7b", "8f8d97", "65636f", "7d7b87"], hl="dddce4"),
     ash=dict(top="54444a", light="6b5558", rim="e0783a", lip="2f2a35", lipd="1f1b26", soil=["3b2f37", "2c232b", "443640", "251d25", "382c35"], hl="8a7480"))
    def hexpt(u): k = int(u) % 6; f = u-int(u); a, b = (V3(math.cos(rad(60*q)), math.sin(rad(60*q)), 0) for q in (k, k+1)); return a.lerp(b, f)
    def column(kind="grass", deep=2.4, seed=1, R=.985):
        """One hexagon of land: calm top, bright cut rim, overhanging turf, layered earth down to -deep."""
        P = LAND[kind]; m = T.M(); rnd = random.Random(seed); n = 72; us = [6*i/n for i in range(n)]; objs = []
        ring_ = lambda q, z: [m.v(*(hexpt(u)*(q(i) if callable(q) else q))[:2], z(i) if callable(z) else z) for i, u in enumerate(us)]
        tint = lambda x, y, e=0: mix(P["top"], P["light"], max(0, min(1, .45+.75*nz(x, y, seed, 1.6)+.25*nz(x, y, seed+5, 4.5)+e))); prev = None; c = m.v(0, 0, 0)
        for s in [.12, .3, .46, .6, .72, .82, .90, .945]:
            r = ring_(s*R, 0); cs = [tint(*m.V[i][:2], -.05 if s > .85 else .08) for i in r]
            if prev is None: m.fan(c, r, tint(0, 0), lambda i, cs=cs: cs[i])
            else: m.strip(prev, r, lambda i, q=pc: q[i], lambda i, cs=cs: cs[i])
            prev, pc = r, cs
        nick = [max(0, (.5 if kind == "rock" else .22)*nz(u*(3.1 if kind == "rock" else 2.3), seed)) for u in us]; rim = P["rim"]; hl = P["hl"]
        a = ring_(lambda i: R*(.962-.03*nick[i]), .012); b = ring_(lambda i: R*(.985-.03*nick[i]), .004); d = ring_(lambda i: R*(1-.03*nick[i]), -.035); m.strip(prev, a, lambda i: pc[i], mix(rim, P["light"], .35)); m.strip(a, b, rim); m.strip(b, d, rim, mix(rim, P["lip"], .55))
        drop = [-.13-.05*nz(u*1.7, 3, seed) if kind == "rock" else -(.14+.085*nz(u*2.0, 3, seed)+.05*max(0, nz(u*7, 9, seed))) for u in us]
        e = ring_(R*1.0, lambda i: drop[i]); m.strip(d, e, P["lip"], P["lipd"]); f = ring_(R*.955, lambda i: drop[i]+.02); m.strip(e, f, mix(P["lipd"], "black", .45)); z = -.02; k = 0; hs = []
        while z > -deep: h = rnd.choice([.34, .5, .66] if kind == "rock" else [.07, .13, .17, .24])*rnd.uniform(.9, 1.1); hs.append((z, z-h)); z -= h
        for z0, z1 in hs:      # beds of earth: each bulges a little, dark seams between them
            cc = P["soil"][k % 5]; bul = rnd.uniform(.945, .965); w = lambda i, zz: zz+.05*nz(us[i]*1.1, zz*2, seed)+.012*nz(us[i]*5, zz*3, seed)
            q = [ring_(R*(bul-.018), lambda i: w(i, z0)), ring_(lambda i: R*(bul+.006*nz(us[i]*6, z0, seed)), lambda i: w(i, z0)-.02), ring_(lambda i: R*(bul+.006*nz(us[i]*6, z0, seed)), lambda i: w(i, z1)+.018), ring_(R*(bul-.02), lambda i: w(i, z1))]
            va = [mix(cc, "c3c2ca" if int(u*2.5+z0*7) % 2 else "5f5d69", .30) for u in us] if kind == "rock" else [cc if nz(u*2.2, z0*9, seed) < .12 else mix(cc, "c98d57" if kind != "ash" else "6b5a66", .22) for u in us]
            m.strip(q[0], q[1], mix(cc, hl, .30), lambda i: mix(va[i], hl, .18)); m.strip(q[1], q[2], lambda i: va[i], lambda i: mix(va[i], "2a130a", .14)); m.strip(q[2], q[3], mix(cc, "1c0d07", .55)); k += 1
        objs.append(m.obj("Land")); p = T.M()
        for i in range(16): u = rnd.uniform(.1, 2.9); v = hexpt(u)*.955*R; T.pebble(p, v.x, v.y, -rnd.uniform(.3, deep), rnd.uniform(.022, .05), i+seed*20, rnd.choice(["b3a28e", "8f8379", "a08c78"]) if kind != "ash" else "6a6070", .5, hexpt(int(u)+.5).normalized(), (0, 0, 1))
        objs.append(p.obj("Peb"))
        if kind in ("grass", "forest"):
            t = T.M(True); g_ = ("4f8f2a", "b9dc5c") if kind == "grass" else ("3a7326", "93c84c")
            for i, (u, q) in enumerate(((.12, .84), (.95, .87), (1.45, .88), (2.06, .86), (2.9, .84), (3.5, .8), (4.4, .86), (5.4, .85))): v = hexpt(u)*q; T.tuft(t, v.x, v.y, 5+i % 3, rnd.uniform(.10, .16), seed*9+i, *g_, .05)
            for u0 in (.18, .9, 1.22, 1.8, 2.12, 2.85):        # clumps leaning out over the near rim
                u0 += rnd.uniform(-.06, .06)
                for j in range(4): u = u0+.045*(j-1.5); v = hexpt(u)*.955; nn = hexpt(int(u)+.5); T.blade(t, v.x, v.y, rnd.uniform(.12, .18), .026, math.atan2(nn.y, nn.x)+(j-1.5)*.4, rnd.uniform(.7, 1.1), *g_, .0)
            objs.append(t.obj("Tufts"))
        return objs
    def file(folder, n):          # with --models: the newest one there is
        own = os.path.join(ASSETS, folder, n+".glb"); l = [own]+([os.path.join(q, n+".glb") for q in MODELS.split(",")] if MODELS and folder == "towers" else []); return max((q for q in l if os.path.exists(q)), key=os.path.getmtime, default=own)
    RANK = [1]
    def later(o):          # what only an upgrade adds, and the paving of all its hexagons (a card has one)
        while o:
            q = o.name.split(".")[0]
            if len(q) == 4 and q[0] == "R" and q[2] == "_" and not int(q[1]) <= RANK[0] <= int(q[3]): return True          # another rank of a castle, another level of an ally's house
            if o.name.split(".")[0] in ("Lv2", "Lv3", "Foot", "ShotCow", "ShotGoat") or "Lvl2" in o.name or o.name.lower().startswith("level2"): return True
            o = o.parent
        return False
    LAMP = dict(window=("ffb84d", .80), eye=("ffd640", 2.5), fire=("ff9a2a", 3.4), ember=("ff4a18", 1.9), magic=("3fa9ff", 1.15), frost=("8fe2ff", 1.05), mana=("3a9cff", .95))
    def lamp(q):
        """What glows in the game glows here too, in the game's order of brightness, but each only a little over its own colour: at full strength a small picture shows white holes instead of fire, windows and rays."""
        m = mat(q)
        if q[5:] in LAMP and q.startswith("glow_"): c, e = LAMP[q[5:]]; p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); p.inputs["Emission Color"].default_value = (*lin(c), 1); p.inputs["Emission Strength"].default_value = e; p.inputs["Base Color"].default_value = (*(v*(.12 if q == "glow_window" else .5) for v in lin(c)), 1)
        return m
    def bring(folder, n, rot=0):
        """A model of the game with its first pose frozen."""
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=file(folder, n)); new = [o for o in bpy.data.objects if o not in before]
        for o in new:
            if o.animation_data:
                for tr in o.animation_data.nla_tracks: tr.mute = True
                o.animation_data.action = None
        bpy.context.scene.frame_set(0); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); made = []; up = Matrix.Rotation(rad(rot), 4, "Z")
        for o in new:
            if o.type != "MESH" or later(o): continue
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); k = bpy.data.objects.new(n, me); k["part"] = o.name.split(".")[0]; k.matrix_world = up @ o.matrix_world.copy(); bpy.context.scene.collection.objects.link(k); made.append(k)
            ms = [s.material.name.split(".")[0] for s in o.material_slots]; ix = [p.material_index for p in me.polygons]; me.materials.clear(); [me.materials.append(lamp(q)) for q in ms]; me.polygons.foreach_set("material_index", ix)          # clear() forgets which face has which material: fire, windows and the comet's tail would all lose their light
            if len(me.color_attributes): me.color_attributes[0].name = "Col"
        for o in new: bpy.data.objects.remove(o)
        return made
    def size(made): v = [o.matrix_world @ p.co for o in made for p in o.data.vertices]; return [Vector([f(p[i] for p in v) for i in range(3)]) for f in (min, max)]
    def grow(made, k):
        for o in made: o.matrix_world = Matrix.Diagonal((k, k, k, 1)) @ o.matrix_world
    def studio(w, h, res, center, pitch, power=3.0, sky=.85):
        s = bpy.context.scene; card_gpu(s); s.render.resolution_x = round(w*res); s.render.resolution_y = round(h*res); wd = bpy.data.worlds.new("w"); s.world = wd; wd.use_nodes = True; nt = wd.node_tree; b = next(n for n in nt.nodes if n.type == "BACKGROUND")
        tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); mp = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs["Z"], mp.inputs[0]); mp.inputs[1].default_value = -1; mp.inputs[2].default_value = 1
        nt.links.new(ramp(nt, mp.outputs[0], [(0, "4a4038"), (.42, "6d6258"), (.52, "fff3dc"), (.66, "d5e6fb"), (1, "a8cdf5")]), b.inputs[0]); b.inputs[1].default_value = sky; sun((-.62, -.50, -.95), power, (1, .94, .82), .06)
        c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = max(w, h); c.clip_end = 5000; o = bpy.data.objects.new("_c", c); p = rad(pitch); d = V3(0, math.cos(p), math.sin(p)); o.location = Vector(center)+d*400; o.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); s.collection.objects.link(o); s.camera = o
    MAN = -64          # where the archer on his card looks: so his bow is seen from its broad side
    LONG = ("pikes", "mangonel", "ballista", "trebuchet", "cannon", "bastion", "cathedral")
    LOOK = dict(archer=20, knight=0, cannon=60, spire=0, frost=0, pikes=20, mangonel=35, ballista=35, trebuchet=48, bastion=24, cathedral=24, colossus=12, farm=0, lumber_camp=0, mine=0, mana_well=0, barrier=0, scaffold=20, keg=20, frenzy=16, little_trebuchet=20); UP = V3(0, -math.sin(rad(PITCH)), math.cos(rad(PITCH)))
    LONG += ("raven_parliament",); LOOK.update(nine_black_bells=180, raven_parliament=180)          # sw7: the bells stand with their three posts on three corners of the card's hexagon
    LONG += ("magma", "volcano", "dragon"); LOOK.update(magma=24, volcano=12, dragon=-30)          # dwarf_b
    LONG += ("kettle", "hammer", "rockets", "drill_ring", "little_trebuchet"); LOOK.update(boiling_oil=20, drill_ring=24, spear_thrower=62, little_trebuchet=158, axes=20, kettle=24, hammer=205, rockets=118)
    LONG += ("burial_cart", "coffin_nailer"); LOOK.update(grave_lantern=180, burial_cart=180, coffin_nailer=180)          # sw2.py
    LONG += ("quill_fan",); LOOK.update(ragged_scarecrow=164, quill_fan=196, offering_bowl=168)          # art/sw3.py
    LONG += ("roost_tree", "ledger_house"); LOOK.update(roost_tree=0, ledger_house=0, grudge_urn=16)          # sw4
    LONG += ("gargoyle_ledge", "black_ferry", "locked_mausoleum"); LOOK.update(gargoyle_ledge=24, black_ferry=-14, locked_mausoleum=205)          # sw5
    LONG += ("toll_house", "hiring_hall", "old_raven"); LOOK.update(toll_house=188, hiring_hall=180, old_raven=-30)          # sw6.py
    LONG += ("caltrop_barrow", "swinging_log"); LOOK.update(caltrop_barrow=20, watch_post=20, swinging_log=20)          # sw8
    LONG += ("barrel_ramp", "long_parapet"); LOOK.update(foragers_hut=166, barrel_ramp=-25, long_parapet=78)          # sw9
    LONG += ("giant_slingshot", "hound_kennels"); LOOK.update(giant_slingshot=168, war_drum=165, hound_kennels=-150)          # art/sw10.py: as the player sees them, from behind
    LONG += ("salvage_yard", "great_storehouse", "stone_terrace"); LOOK.update(salvage_yard=16, great_storehouse=14, stone_terrace=164)          # sw11
    LONG += ("chain_carousel", "mast_nets", "falling_wall"); LOOK.update(chain_carousel=0, mast_nets=30, falling_wall=200)          # art/sw12.py
    LONG += ("council_ring", "great_turntable", "great_portcullis"); LOOK.update(council_ring=180, great_turntable=180, great_portcullis=5)          # art/sw13.py
    LONG += ("harpoon_skiff", "eel_run", "whirlpool_ring", "gulper_serpent", "kraken_cradle", "sky_whale", "twin_turrets"); LOOK.update(conch_horn=200, harpoon_skiff=140, rain_drum=170, eel_run=0, whirlpool_ring=0, gulper_serpent=0, kraken_cradle=0, sky_whale=0, twin_turrets=0)          # sw14.py to sw16.py
    LONG += ("thorn_hedge", "bough_bow", "owl_hollow", "wild_hives", "elven_treewalk", "vine_serpent", "hundredeyed_peacock"); LOOK.update(thorn_hedge=20, burr_thistle=-20, bough_bow=-15, owl_hollow=8, wild_hives=-15, elven_treewalk=-10, vine_serpent=60, hundredeyed_peacock=150)          # the green towers of the Druid, sw17.py, sw18.py
    LOOK.update(seat_marshal=-14, seat_thane=20, seat_tollkeeper=-2, seat_admiral=-34, seat_druid=62); LONG += ("seat_marshal", "seat_thane", "seat_tollkeeper", "seat_admiral", "seat_druid")
    def thing(n):
        """What stands on the piece of land, scaled to fit it."""
        if n in ("raise", "lower"):
            c = (lambda c, n: mix("f0a91f", "ffe9a0", max(0, n.z))) if n == "raise" else (lambda c, n: mix("2f86e6", "bfe6ff", max(0, n.z))); o = T.arrow(n == "raise", c, .22, 1.05); place(o, rot=(0, 0, -20)); return [o]
        if n == "star":
            made = bring("towers", "proj_star")          # the comet of the game as it comes down: leaning, its star turned to the eye, its tails fuller than in flight, or nothing of them is left at the size of a card
            for o in made:
                o.data.transform(o.matrix_world); o.matrix_world = Matrix(); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4); bm.normal_update(); left = set(bm.verts); names = [m.name for m in o.data.materials]
                while left:
                    part, edge = set(), [left.pop()]
                    while edge: v = edge.pop(); part.add(v); new = {e.other_vert(v) for e in v.link_edges} & left; left -= new; edge += new
                    lo, hi = min(v.co.z for v in part), max(v.co.z for v in part); kind = names[next(iter(part)).link_faces[0].material_index]
                    if kind in ("glow_magic", "glow_frost") and hi-lo > .5:
                        for v, q in [(v, v.normal*.075*min(1, max(0, (hi-v.co.z)/.8))) for v in part]: v.co += q+Vector((0, -.13, 0))
                    elif hi-lo > .5 or abs(hi+lo) < .3:
                        for v in part: v.co *= 1.22
                bm.to_mesh(o.data); bm.free()
            k = 1.24; turn = Matrix.Rotation(rad(PITCH), 4, "X") @ Matrix.Rotation(rad(33), 4, "Y")
            for o in made: o.matrix_world = Matrix.Translation((-.26, 0, .62)) @ Matrix.Diagonal((k, k, k, 1)) @ turn
            return made
        if n in TOWERS and not os.path.exists(file("towers", n)): print("NOTE no model yet, a scaffold stands in for", n); made = bring("terrain", "scaffold", 20)
        else: made = bring("towers" if n in TOWERS+["barrier", "keg", "frenzy"] else "terrain", n, LOOK[n])
        if n == "archer":          # the man is a model of his own (art/archer.py): on the card he stands in the middle, a little larger than he is
            men = bring("towers", "archer_man", MAN); more = [o for o in men if "Royal" in o["part"] or o["part"].startswith("BowB")]
            for o in more: men.remove(o); bpy.data.objects.remove(o)
            for o in men: o.matrix_world = Matrix.Translation((0, 0, 1.20)) @ Matrix.Diagonal((1.28, 1.28, 1.28, 1)) @ o.matrix_world
            made += men
        a, b = size(made)
        if n in LONG:          # made for more than one hexagon: its middle on ours, and it may stand out over the rim a little
            for o in made: o.matrix_world = Matrix.Translation((-(a.x+b.x)/2, -(a.y+b.y)/2, 0)) @ o.matrix_world
            k = min(2.05/b.z, 2.16/(b.x-a.x), 2.0/(b.y-a.y)); grow(made, k*(.96 if n == "little_trebuchet" else 1))
            if n == "seat_tollkeeper":          # bent like an elbow: both ends over the broadest part of the land, or her table hangs in the air
                for o in made: o.matrix_world = Matrix.Translation((.02, -.26, 0)) @ Matrix.Diagonal((.90, .90, .90, 1)) @ o.matrix_world
            if n == "little_trebuchet":          # so far from above its pigs are small: one is on its way, large enough to see what it throws
                fly = bring("towers", "proj_pig")
                for o in fly: o.matrix_world = Matrix.Translation((.52, 0, 1.50)) @ Matrix.Rotation(rad(-24), 4, "Y") @ Matrix.Rotation(rad(-42), 4, "Z") @ Matrix.Rotation(rad(14), 4, "X") @ Matrix.Diagonal((.82, .82, .82, 1)) @ o.matrix_world
                made += fly
            return made
        grow(made, min(2.05/b.z, 1.72/max(b.x-a.x, b.y-a.y))); return made
    ground = lambda n: "forest" if n == "lumber_camp" else "rock" if n == "mine" else "ash" if n in FOES else "grass"; seed_ = lambda n: sum(map(ord, n)) % 40
    def card(n):
        w, up, dn = CARD; land = column(ground(n), seed=seed_(n), deep=3.0); thing(n); studio(w, up+dn, PXU, UP*((up-dn)/2), PITCH, 4.2 if n == "lumber_camp" else 3.0); shoot("card_"+n)
        for o in land: o.is_holdout = True
        shoot("top_"+n)
    def chip(n):
        w, up, dn = CHIP; column(ground(n), .55, seed_(n)); res = PXU
        if n.startswith("castle"): RANK[0] = int(n[-1]) if n[-1].isdigit() else 1; made = bring("towers", n.rstrip("_1234")); a, b = size(made); grow(made, 1.9/max(b.x-a.x, b.y-a.y)); res = 240; up = 2.5
        elif n in FOES: made = bring("units", n, 26 if n != "wolf_rider" else 50); grow(made, dict(goblin=1.45, orc=1.75, wolf_rider=1.75, troll=2.05, lich=2.1)[n]/size(made)[1].z)
        else: thing(n)
        studio(w, up+dn, res, UP*((up-dn)/2), PITCH); shoot("chip_"+n)
    for n_ in TOWERS+WORKS+["raise", "lower", "barrier", "star", "keg", "frenzy", "scaffold"]: P_["card_"+n_] = (lambda n: lambda: card(n))(n_)
    for n_ in TOWERS+WORKS+["raise", "goblin", "castle", "scaffold"]: P_["chip_"+n_] = (lambda n: lambda: chip(n))(n_)
    for n_ in ["castle_%s_%d" % (w, r) for w in CASTLES for r in (1, 2, 3, 4)]: P_["chip_"+n_] = (lambda n: lambda: chip(n))(n_)
    # heads: turn, middle of the picture as a share of the height, picture height as a share of the height, sideways
    HEAD = dict(orc_raft=(28, .46, .92, 0), goblin=(26, .735, .76, 0), orc=(24, .775, .46, 0), wolf_rider=(18, .635, .47, -.135), troll=(20, .685, .45, -.045), lich=(16, .835, .42, 0), worker=(22, .72, .52, 0))
    FACE = dict(harpy=(24, .075, .095, .76), wyvern=(52, .14, .035, 1.02), sneak=(24, .05, .065, .72), shade=(20, .08, .110, .98), ironclad=(24, .06, .145, .82), juggernaut=(16, .117, .22, 1.58), shaman=(20, .06, .150, .92), necromancer=(18, .100, .155, 1.16), skeleton=(24, .04, .165, .74), champion=(20, .08, .230, 1.16), newtling=(26, .08, .12, .94), river_troll=(20, .13, .14, 1.32), troll_king=(22, .20, .12, 2.1), iron_king=(22, .05, .32, 1.55), wyvern_queen=(38, .14, .14, 1.55), barrow_king=(20, .08, .26, 1.45))          # the horde: turn, how far before and above its neck joint the face is, picture height, in units
    AWAY = dict(harpy=("HandR", "HandL", "WingR", "WingL"), wyvern=("HandR", "HandL", "WingR", "WingL", "Tail", "Tip"), sneak=("ArmR", "ArmL"), shade=("ArmR", "ArmL"), ironclad=("ArmL",), necromancer=("ArmL", "Book"), newtling=("ArmR", "ArmL"), river_troll=("ArmL",), troll_king=("ArmR", "ForeL", "ForeR", "Tree"), iron_king=("ArmR", "ForeL", "ForeR", "Sword"), wyvern_queen=("HandR", "HandL", "WingR", "WingL", "HindR", "HindL", "Tail", "Tip", "Cage", "Shut", "Orcs"), barrow_king=("ArmR", "ArmL", "ForeL", "ForeR", "Sword", "Lantern", "Ship", "Pall", "MournFR", "MournFL", "MournRR", "MournRL", "FeetR", "FeetL"))
    FACE.update(hollow_king=(20, .16, .52, 2.30), ash_wyrm=(48, .50, .06, 2.30), night_mother=(18, .16, .46, 2.30)); HEAD.update(brood_sac=(20, .50, 1.15, 0), spiderling=(32, .48, 1.45, 0))
    AWAY.update(hollow_king=("Sword", "ArmL", "ForeL", "ForeR", "Crown1", "Crown2", "Crown3", "Crown4"), ash_wyrm=("HandR", "HandL", "WingR", "WingL", "Tail", "Tail2", "Tail3"), night_mother=("ForeR", "ForeL"))
    def head(n):
        t, mid, tall, side = HEAD[n] if n in HEAD else (FACE[n][0], 0, 0, 0); made = bring("units", n, t); arms = [o for o in made if o.get("part") in ("ForeR", "RiderArm") or (n == "worker" and o.get("part") == "ForeL") or o.get("part") in AWAY.get(n, ())]
        for o in arms: made.remove(o); bpy.data.objects.remove(o)          # no weapons: a face is read faster
        for o in made:
            if o.get("part") == "Rider": o.matrix_world = Matrix.Translation((0, 0, -9)) @ o.matrix_world          # the wolf is the sign: two faces in one small frame are none
            if o.get("part") == "WolfHead": c = Vector(o.matrix_world.translation); o.matrix_world = Matrix.Translation(c) @ Matrix.Diagonal((1.25, 1.25, 1.25, 1)) @ Matrix.Translation(-c) @ o.matrix_world
        for o in made:          # the Hollow King wears the last crown in his picture
            if o.get("part") == "Crown5": o.matrix_world = Matrix.Translation(Matrix.Rotation(rad(t), 4, "Z") @ Vector((0, .10, 3.72))) @ Matrix.Diagonal((1.12, 1.12, 1.12, 1)) @ Matrix.Translation(-o.matrix_world.translation) @ o.matrix_world
        a, b = size(made); h = b.z; k = h*tall*1.6; at = (side*h, 0, h*mid)
        if n in FACE: k = FACE[n][3]; at = next(o for o in made if o.get("part") == "Head").matrix_world @ Vector((0, FACE[n][1], FACE[n][2])); at = (at.x, 0, at.z)
        studio(k, k, 320/k, at, 6, 4.2, 1.15); shoot("head_"+n)
        if n in ("troll", "wolf_rider") or n in FACE:          # shoulders and back would be sawn off by the frame: outside it only the head itself shows
            for o in made: o.hide_render = o.get("part") not in ("Head", "WolfHead", "Jaw", "Crown5")
            shoot("crest_"+n)
    for n_ in FOES+HORDE: P_["foe_"+n_] = (lambda n: lambda: head(n))(n_)
    P_["mini_worker"] = lambda: head("worker")
    P_["portrait"] = lambda: (P_["back"](), __import__("ui_face").bust())         # the head is sculpted in ui_face.py, for this one picture
    P_["marshal"] = lambda: __import__("ui_face").bust(True)          # the same head, larger, with armour and spear: beside the title
    for n, f in P_.items():
        if want(n) and not (n == "back" and not ONLY): reset(); f()
# ================================================================== the last step, in ordinary Python
def bake():
    import numpy as np
    from PIL import Image, ImageFilter, ImageChops, ImageDraw, ImageEnhance
    PAINT = os.path.join(HERE, "painted"); painted = {f[:-4] for f in os.listdir(PAINT) if f.endswith(".png")}          # what Gemini painted (cut out by cut.py) goes before what Blender made
    raw = lambda n: Image.open(os.path.join(PAINT if n in painted else RAW, n+".png")).convert("RGBA"); L = Image.LANCZOS; done = []
    def save(i, n): i.save(os.path.join(DST, n+".png"), optimize=True); done.append(n)
    def shadow(i, k=1.0):
        """The soft shadow a slab throws on the land behind it."""
        a = i.getchannel("A"); s = Image.new("L", i.size, 0)
        for dy, blur, op in ((3, 1.6, .50), (7, 5, .42)): t = Image.new("L", i.size, 0); t.paste(a, (0, round(dy*2*k))); t = t.filter(ImageFilter.GaussianBlur(blur*2*k)).point(lambda v, o=op: int(v*o)); s = ImageChops.screen(s, t)
        b = Image.new("RGBA", i.size, (8, 12, 34, 0)); b.putalpha(s); b.alpha_composite(i); return b
    def outline(i, line, blur, drop, k):
        """A thin dark line and a small shadow, so a piece of land stands out from the land behind it."""
        a = i.getchannel("A"); s = Image.new("L", i.size, 0); s.paste(a, (0, drop)); s = s.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, int(v*k))); l = a.filter(ImageFilter.GaussianBlur(line)).point(lambda v: min(255, int(v*2.2))); s = ImageChops.lighter(s, l.point(lambda v: int(v*.86)))
        b = Image.new("RGBA", i.size, (7, 10, 28, 0)); b.putalpha(s); b.alpha_composite(i); return b
    def level(a, lo, hi, r0, r1, ramp=36):
        """Inside the rail, the columns lo..hi (the part that repeats) become their own average, and the corners lead into it softly."""
        m = a[r0:r1, lo:hi].mean(1, keepdims=True); x = np.arange(a.shape[1]); k = np.clip(np.minimum((x-(lo-ramp))/ramp, ((hi+ramp)-x)/ramp), 0, 1)[None, :, None]; a[r0:r1] = a[r0:r1]*(1-k)+m*k; return a
    CUT = dict(window=(26, 110, 110, 110, 110), window_red=(26, 110, 110, 110, 110), panel=(13, 45, 45, 45, 45), stand=(12, 45, 45, 45, 45), plaque=(9, 45, 25, 45, 25), nameplate=(6, 40, 16, 40, 16), hint=(4, 40, 16, 40, 16), slim=(8, 30, 22, 30, 22), bar=(5, 35, 13, 35, 13), button=(9, 50, 36, 50, 36))   # rail width, then the nine-patch cuts
    have = {f[:-4] for f in os.listdir(RAW) if f.endswith(".png")} | painted
    for n in sorted(have):
        if not want(n) and not (n.startswith(("head_", "back", "bust", "hero")) and any(want(q) for q in ("portrait", "marshal", n.replace("head_", "foe_"), n.replace("head_", "mini_")))): continue
        c = CUT.get(n) or CUT.get(n.split("_")[0])
        if c:
            i = raw(n); a = np.asarray(i).astype(np.float32).copy(); e = (PAD+c[0])*2; l, t, r, b = [(x+PAD)*2 for x in c[1:]]; h, w = a.shape[:2]; a = level(a, l, w-r, e, h-e)
            if h-t-b > 20: a = level(a.transpose(1, 0, 2).copy(), t, h-b, e, w-e).transpose(1, 0, 2)
            save(shadow(Image.fromarray(np.clip(a+.5, 0, 255).astype("uint8"), "RGBA")), n)
        elif n.startswith("hang"): i = shadow(raw(n)); save(i.crop((0, PAD*2, i.width, i.height)), n)
        elif n == "medal": save(shadow(raw(n), .6), n)
        elif n.startswith("ribbon"): save(shadow(raw(n)), n)
        elif n.startswith(("key", "pip", "pointer", "tag")): save(shadow(raw(n), .22 if n != "tag" else .12), n)
        elif n == "stone_night": save(shadow(raw(n), .45), n)
        elif n in ("chevron", "tick"): i = outline(raw(n), 3, 4, 2, .5); save(i.resize((i.width//2, i.height//2), L), n)
        elif n.startswith("horn"): save(shadow(raw(n), .55), n)
        elif n.startswith("mini"): i = raw(n); i = outline(i, 3.4, 5, 4, .6); i = i.resize((i.width//2, i.height//2), L); q = i.getchannel("A").point(lambda v: 255 if v > 150 else 0).getbbox(); save(i.crop((q[0], 0, q[2], i.height)), n)          # no empty border left and right: signs line up with the words
        elif n.startswith(("card_", "top_")):
            k = (120 if n.split("_")[1] in ("barrier", "star", "keg", "frenzy") else 90)*2/(2*PXU); i = raw(n); i = i.resize((round(i.width*k), round(i.height*k)), L); a = np.asarray(i).astype(np.float32).copy(); a[..., :3] = np.clip(a[..., :3]*1.08+3, 0, 255); i = Image.fromarray(a.astype("uint8"), "RGBA"); thing_ = i; i = outline(i, 2.1, 9, 2, 1.0) if n[0] == "c" else i          # a little brighter than the valley, a dark line and a dark halo: the cards never melt into the land behind
            if n == "card_star":          # the comet shines: a wide blue haze and a narrow white one behind it, over the dark line
                t = raw("top_star").resize(i.size, L).getchannel("A")
                for blur, c, q in ((13, (70, 165, 255), 1.5), (5, (190, 236, 255), 1.0)): h = Image.new("RGBA", i.size, (*c, 0)); h.putalpha(t.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: min(255, int(v*q*.62)) if v > 5 else 0)); i.alpha_composite(h)
                f = thing_.copy(); f.putalpha(ImageChops.multiply(thing_.getchannel("A"), t)); i.alpha_composite(f)
            save(i, n)
        elif n.startswith("chip_"): i = raw(n); k = .80 if n.startswith("chip_castle") else .58; i = i.resize((round(i.width*k), round(i.height*k)), L); save(outline(i, 2 if k > .6 else 1.4, 5, 3, .75), n)
        elif n == "head_worker":          # head and shoulders, cut to the point of a hexagon below
            k = 168; h = raw(n).resize((k, k), L); m = Image.new("L", (k*4, k*4), 0); c = k/2; r = 47; ImageDraw.Draw(m).polygon([(x*4, y*4) for x, y in ((0, 0), (k, 0), (k, c+18), (c+r, c+18), (c+r*.5, c+18+r*.62), (c-r*.5, c+18+r*.62), (c-r, c+18), (0, c+18))], fill=255); h.putalpha(ImageChops.multiply(h.getchannel("A"), m.resize((k, k), L)))
            h = outline(h, 1.7, 2.5, 2, .6); q = h.getbbox(); w = max(q[2]-q[0], q[3]-q[1]); x, y = (q[0]+q[2]-w)//2, (q[1]+q[3]-w)//2; h = h.crop((x, y, x+w, y+w)).resize((100, 100), L); q = h.getchannel("A").point(lambda v: 255 if v > 150 else 0).getbbox(); save(h.crop((q[0], 0, q[2], 100)), "mini_worker")
        elif n.startswith("head_"):
            t = shadow(raw("token"), .45) if "token" in have else None
            if t is None: continue
            W, H = t.size; up = 52; side = 24; size_, sink = dict(head_troll=(1.0, 0), head_wolf_rider=(1.0, 0), head_goblin=(.93, 0), head_orc=(.94, 2)).get(n, (1.0, 0)); k = round(234*size_); o = Image.new("RGBA", (W+side*2, H+up), 0); o.alpha_composite(t, (side, up)); W += side*2; h = raw(n).resize((k, k), L); cx, cy, r = W/2, up+H/2, 72-20; deep = (lambda i: ImageEnhance.Contrast(ImageEnhance.Color(i).enhance(1.35)).enhance(1.18)) if n[5:] in HORDE and n not in painted else (lambda i: i); h = deep(h); lay = Image.new("RGBA", (W+k*2, H+up+k*2), 0); lay.alpha_composite(outline(h, 1.2, 3, 2, .7), (round(k+cx-k/2), round(k+cy-6+sink-k/2))); lay = lay.crop((k, k, k+W, k+H+up))
            m = Image.new("L", (W*4, (H+up)*4), 0); d = ImageDraw.Draw(m); q = [(cx+r*math.cos(math.radians(60*i)), cy+r*math.sin(math.radians(60*i))) for i in range(6)]; d.polygon([(x*4, y*4) for x, y in q], fill=255); top = Image.new("L", m.size, 0); ImageDraw.Draw(top).rectangle((0, 0, W*4, (cy+dict(head_goblin=12, head_orc=10, head_wolf_rider=14, head_troll=10).get(n, 12 if n[5:] in HORDE else -14))*4), fill=255); crest = n.replace("head_", "crest_")
            cut = lambda l, q: (l.putalpha(ImageChops.multiply(l.getchannel("A"), q.resize(o.size, L))), o.alpha_composite(l))
            if crest in have: h2 = deep(raw(crest).resize((k, k), L)); l2 = Image.new("RGBA", (W+k*2, H+up+k*2), 0); l2.alpha_composite(outline(h2, 1.2, 3, 2, .7), (round(k+cx-k/2), round(k+cy-6+sink-k/2))); cut(l2.crop((k, k, k+W, k+H+up)), top); cut(lay, m)
            else: cut(lay, ImageChops.lighter(m, top))
            save(o, n.replace("head_", "foe_"))
        elif n == "bust" and "back" in have:
            t = shadow(raw("back")); W, H = t.size; up = 40; o = Image.new("RGBA", (W, H+up), 0); o.alpha_composite(t, (0, up)); k = 330; h = outline(raw(n).resize((k, k), L), 1.6, 5, 3, .7); cx, cy, r = W/2, up+H/2, 166-27-9
            y, x = np.mgrid[0:H+up, 0:W].astype(np.float32); glow = np.clip(1-np.hypot((x-cx)/125, (y-cy+22)/118), 0, 1)**1.1*170; g = np.zeros((H+up, W, 4), "uint8"); g[..., :3] = (142, 190, 255); g[..., 3] = glow.astype("uint8"); hx = Image.new("L", o.size, 0); ImageDraw.Draw(hx).polygon([(cx+(r+1)*math.cos(math.radians(60*i)), cy+(r+1)*math.sin(math.radians(60*i))) for i in range(6)], fill=255); gi = Image.fromarray(g, "RGBA"); gi.putalpha(ImageChops.multiply(gi.getchannel("A"), hx)); o.alpha_composite(gi)          # a light sky behind the head, so the hair stands out
            lay = Image.new("RGBA", o.size, 0); lay.alpha_composite(h, (round(cx-k*.515), round(cy+15-k*.555)))
            m = Image.new("L", (W*4, (H+up)*4), 0); d = ImageDraw.Draw(m); q = [(cx+r*math.cos(math.radians(60*i)), cy+r*math.sin(math.radians(60*i))) for i in range(6)]; d.polygon([(cx*4+(x-cx)*4*1.09, cy*4+(y-cy)*4*1.09) for x, y in q], fill=255); d.rectangle(((cx-190)*4, 0, (cx+190)*4, (cy-20)*4), fill=255); m = m.resize(o.size, L); lay.putalpha(ImageChops.multiply(lay.getchannel("A"), m)); o.alpha_composite(lay)
            ring = Image.new("L", (W*4, (H+up)*4), 0); d = ImageDraw.Draw(ring); d.rectangle((0, (cy-14)*4, W*4, (H+up)*4), fill=255); d.polygon([(cx*4+(x-cx)*4*1.022, cy*4+(y-cy)*4*1.022) for x, y in q], fill=0); f = Image.new("RGBA", o.size, 0); f.alpha_composite(t, (0, up)); f.putalpha(ImageChops.multiply(f.getchannel("A"), ring.resize(o.size, L))); o.alpha_composite(f); save(o, "portrait")          # the lower rails lie over him again: hair and shoulders run down behind them
        elif n == "hero" and want("marshal"): save(outline(raw(n), 2, 6, 4, .7), "marshal")
        elif n not in ("back", "bust", "token", "hero") and not n.startswith("crest_"): save(raw(n), n)
    # the rim of a piece of land as light: red = the line, green = its glow. The card shader colours it and sweeps it round.
    def rim(n, half):
        w, up, dn = CARD; S = half*2; W, H = round(w*S), round((up+dn)*S); cx, cy = W/2, up*S; s = math.sin(math.radians(34)); k = 4; m = Image.new("L", (W*k, H*k), 0); d = ImageDraw.Draw(m)
        for r, f in ((1.0, 255), (.915, 0)): d.polygon([((cx+r*S*math.cos(math.radians(60*i)))*k, (cy+r*S*math.sin(math.radians(60*i))*s)*k) for i in range(6)], fill=f)
        m = m.resize((W, H), L); g = m.filter(ImageFilter.GaussianBlur(half*.17)).point(lambda v: min(255, int(v*2.4))); save(Image.merge("RGB", (m, g, Image.new("L", (W, H), 0))), n)
    if want("rim"): rim("rim", 45); rim("rim_big", 60)
    def fill(n, c, lite, deep):
        """The coloured part of a bar: pointed ends, and one shading from end to end, so it can be cut to any length without a seam."""
        W, H, k, p = 160, 15, 8, 2; w, h = (W+2*p)*k, (H+2*p)*k; y, x = np.mgrid[0:h, 0:w].astype(np.float32); y = y/k-p; x = x/k-p; d = np.minimum(np.minimum(x, W-x)-np.abs(y-H/2)*.577, H/2-np.abs(y-H/2)); a = np.clip(d*k/2+.5, 0, 1); v = np.clip(y/H, 0, 1)[..., None]
        C = lambda q: np.array([int(q[i:i+2], 16) for i in (0, 2, 4)], np.float32); rgb = np.where(v < .5, C(lite)+(C(c)-C(lite))*(v/.5), C(c)+(C(deep)-C(c))*((v-.5)/.5)); e = np.clip((np.minimum(x, W-x)-6)/7, 0, 1)[..., None]; line = np.exp(-((y-3.1)/.95)**2)[..., None]*e*.75; rgb = rgb*(1-line)+255*line
        tip = np.exp(-((W-x-np.abs(y-H/2)*.577-1.6)/1.3)**2)[..., None]*.55; rgb = rgb*(1-tip)+255*tip; rim_ = np.clip(1-d/1.1, 0, 1)[..., None]*.45; rgb = rgb*(1-rim_)+C(deep)*.5*rim_; o = np.dstack([rgb, a*255]).clip(0, 255).astype("uint8"); save(Image.fromarray(o, "RGBA").resize((w//4, h//4), Image.BOX), n)
    for n, *c in (("fill_life", "2f8ff0", "74c6ff", "1a58c0"), ("fill_wave", "ee6a2e", "ffab62", "b23a16"), ("fill_low", "e2342a", "ff7e62", "a01512")):
        if want(n): fill(n, *c)
    if want("glow"):       # light that spills round a carved button
        y, x = np.mgrid[0:320, 0:320].astype(np.float32)/2; q = np.maximum(np.abs(x-80)-46, np.abs(y-80)-46); q2 = np.hypot(np.maximum(np.abs(x-80)-46, 0), np.maximum(np.abs(y-80)-46, 0)); a = np.clip(1-q2/33, 0, 1)**1.6; g = np.full((320, 320, 4), 255, "uint8"); g[..., :3] = (255, 205, 96); g[..., 3] = (a*255).astype("uint8"); save(Image.fromarray(g, "RGBA"), "glow")
    if want("soft"):       # a soft dark patch behind pictures and words: feathered at both ends, fading upward
        y, x = np.mgrid[0:120, 0:240].astype(np.float32); f = np.clip(np.minimum(x, 239-x)/60, 0, 1); f = f*f*(3-2*f); g = np.full((120, 240, 4), 255, "uint8"); v = np.clip(y/119, 0, 1); g[..., 3] = (255*f*v*v*(3-2*v)).astype("uint8"); save(Image.fromarray(g, "RGBA"), "soft_up")
        v = np.clip(np.minimum(y, 119-y)/14, 0, 1); g[..., 3] = (255*f*v).astype("uint8"); save(Image.fromarray(g.copy(), "RGBA"), "soft")
    for n in done:         # small pictures of big textures need mipmaps, or they shimmer on a small screen
        p = os.path.join(DST, n+".png.import")
        if not os.path.exists(p): open(p, "w", newline="\n").write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\ncompress/mode=0\nmipmaps/generate=true\nprocess/fix_alpha_border=true\ndetect_3d/compress_to=0\n')
    size_ = lambda n: Image.open(os.path.join(DST, n+".png")).size if os.path.exists(os.path.join(DST, n+".png")) else None; odd = [f"top_{f[5:-4]} {size_('top_'+f[5:-4])}, {f[:-4]} {size_(f[:-4])}" for f in sorted(os.listdir(DST)) if f.startswith("card_") and f.endswith(".png") and size_("top_"+f[5:-4]) != size_(f[:-4])]
    if [n for n in done if n in painted]: print("NOTE painted ones were taken from art/painted, not the renders:", ", ".join(n for n in done if n in painted), "(after a new model: paint again, or take them away)")
    print(len(done), "pictures,", sum(os.path.getsize(os.path.join(DST, f)) for f in os.listdir(DST) if f.endswith(".png"))//1024, "KB in all")
    if odd: sys.exit("ERROR a card and its top picture differ in size, so the game would show the thing twice, bake both: "+"; ".join(odd))
try: import bpy; INSIDE = True
except ImportError: INSIDE = False
if INSIDE: model()
elif __name__ == "__main__":
    import subprocess
    if "--bake" not in ARG:
        r = subprocess.run([sys.executable, os.path.join(HERE, "build.py"), "ui.py"]+ARG)
        if r.returncode: sys.exit(r.returncode)
    bake()
