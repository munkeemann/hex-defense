"""Pictures of finished towers as the game shows them, without the graphics card (Cycles on the processor): what is in the .glb, on green hexagons, seen from the south at 52 degrees.
  python art/build.py look.py --out=name "--put=ballista@0,0*0;archer@3,-1*2+3;castle@-5,2" [--anim=fire@.1] [--times=0,.1,.3] [--at=x,y] [--span=9] [--size=900x600] [--pitch=52] [--yaws=0,90,180,270] [--night]
put: tower @ hexagon q,r * turn (steps of 60 degrees clockwise, as R does) + level ^ picks (aba, needs assets/upgrades) ~ degrees its head looks beside the front. span = how many units the picture is wide. Goes to art/shots/<name>.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import shapes
A = {a[2:].split("=", 1)[0]: a.split("=", 1)[1] if "=" in a else "1" for a in sys.argv if a.startswith("--")}
SHAPE = dict(archer="dot", pikes="pair", mangonel="triangle", ballista="row", frost="chevron", knight="rhombus", trebuchet="hook", spire="propeller", cannon="zigzag", bastion="crescent", cathedral="cross", colossus="flower", boiling_oil="dot", drill_ring="ring", spear_thrower="dot", little_trebuchet="little_trebuchet")
SHAPE.update(nine_black_bells="nine_black_bells", raven_parliament="raven_parliament")
SHAPE.update(axes="dot", kettle="pair", hammer="chevron", rockets="triangle")
SHAPE.update(magma="propeller", volcano="flower", dragon="crescent")
SHAPE.update(grave_lantern="dot", burial_cart="burial_cart", coffin_nailer="coffin_nailer")
SHAPE.update(ragged_scarecrow="dot", quill_fan="chevron", offering_bowl="dot")
SHAPE.update(roost_tree="propeller", ledger_house="ledger_house", grudge_urn="dot")          # sw4
SHAPE.update(gargoyle_ledge="gargoyle_ledge", black_ferry="black_ferry", locked_mausoleum="locked_mausoleum")
SHAPE.update(toll_house="toll_house", hiring_hall="hiring_hall", old_raven="old_raven")          # sw6.py
SHAPE.update(caltrop_barrow="caltrop_barrow", watch_post="dot", swinging_log="swinging_log")          # art/sw8.py
SHAPE.update(foragers_hut="dot", barrel_ramp="barrel_ramp", long_parapet="long_parapet")          # sw9.py
SHAPE.update(giant_slingshot="giant_slingshot", war_drum="dot", hound_kennels="hound_kennels")          # art/sw10.py
SHAPE.update({n: n for n in ("salvage_yard", "great_storehouse", "stone_terrace")})          # art/sw11.py
SHAPE.update({n: n for n in ("chain_carousel", "mast_nets", "falling_wall")})          # art/sw12.py
SHAPE.update({n: n for n in ("conch_horn", "harpoon_skiff", "eel_run", "whirlpool_ring", "gulper_serpent", "kraken_cradle", "sky_whale", "twin_turrets")}); SHAPE.update(rain_drum="dot", burr_thistle="dot"); SHAPE.update({n: n for n in ("thorn_hedge", "bough_bow", "owl_hollow", "wild_hives", "elven_treewalk", "vine_serpent", "hundredeyed_peacock")})          # sw14.py to sw16.py
SHAPE.update({n: n for n in ("council_ring", "great_turntable", "great_portcullis")})          # art/sw13.py
S3 = 3**.5
def cells(shape, at, turn):
    out = []
    for q, r in shapes.CELLS.get(shape, [(0, 0)]):
        for _ in range(turn % 6): q, r = -r, q+r          # 60 degrees clockwise, seen from above
        out.append((q+at[0], r+at[1]))
    return out
spot = lambda c: Vector((1.5*c[0], -S3*(c[1]+.5*c[0]), 0))
SHOT = "ShotPig"          # what lies in the sling of the little trebuchet: its first step decides (see main)
def bring(name, clip_=None, t=0.0, lvl=1, keep=()):
    """One .glb with the kit's materials, posed; returns its top objects."""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, "units" if name in ("goblin", "orc", "worker", "troll") else "towers", name+".glb")); new = [o for o in bpy.data.objects if o not in old]
    for o in new:
        if o.type == "MESH":
            if o.data.color_attributes: o.data.color_attributes[0].name = "Col"
            for i, m in enumerate(o.data.materials): o.data.materials[i] = mat(m.name.split(".")[0] if m else "vc")
        if o.animation_data:
            o.animation_data.action = None
            for tr in o.animation_data.nla_tracks: tr.mute = tr.name.split(".")[0] != "fire"
    bpy.context.scene.frame_set(0); bpy.context.view_layer.update()
    for o in new: o["rest_"] = [list(r) for r in (Matrix.Translation(o.matrix_world.translation) if name == "chain_carousel" else o.matrix_world)]          # rest: what "fire" begins with; whatever has no part in the wanted clip stays like this
    for o in new:
        if o.animation_data:
            for tr in o.animation_data.nla_tracks: tr.mute = tr.name.split(".")[0] != (clip_ or "idle")
    def off(o): o.hide_render = True; [off(c) for c in o.children]
    for o in new:
        n = o.name.split(".")[0]
        if n in ("ShotPig", "ShotCow", "ShotGoat") and n != SHOT: off(o)
        if n == "Lv2" and lvl < 2 or n == "Lv3" and lvl < 3: off(o)
    return [o for o in new if o.parent is None]
def trims(name, tops, picks):
    """Hangs the chosen parts of assets/upgrades/<name>.glb on a model just brought, as Tower.trim does: ^aba = the picks of the three steps."""
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS, "upgrades", name+".glb")); new = [o for o in bpy.data.objects if o not in old]; want = [p.upper()+str(i+1) for i, p in enumerate(picks) if p in "ab"]; mine = [c for o in tops for c in [o]+list(o.children_recursive)]
    for c in mine:          # what a choice takes the place of (NotB2), as Tower.trim hides it
        if c.name.split(".")[0] in ["Not"+w for w in want]: c.hide_render = True
    for o in new:
        n = o.name.split(".")[0]
        if o.type != "MESH" or n.lstrip("H").split("_")[0] not in want:
            if o.type == "MESH": bpy.data.objects.remove(o)
            continue
        if o.data.color_attributes: o.data.color_attributes[0].name = "Col"
        for i, m in enumerate(o.data.materials): o.data.materials[i] = mat(m.name.split(".")[0] if m else "vc")
        on = n.split("_", 1)[1] if "_" in n else "Head" if n[0] == "H" else None; q = next((c for c in mine if c.name.split(".")[0] == on), None) if on else None
        if q: o.parent = q; o.matrix_parent_inverse = Matrix([list(r) for r in q["rest_"]]).inverted()
        else: tops.append(o)
    return tops
def main():
    global SHOT
    reset(); [mat(k) for k in ["vc", "metal"]+["glow_"+g for g in GLOW]]; s = bpy.context.scene; clip_, t = (A["anim"].split("@")+["0"])[:2] if "anim" in A else (None, 0); taken = set(); T = float(t)
    for p in A["put"].split(";"):
        head = p.split("@"); name = head[0]; rest = head[1] if len(head) > 1 else "0,0"; picks = rest.split("^")[1].split("~")[0] if "^" in rest else ""; rest = rest.replace("^"+picks, ""); rest, aim_ = (rest.split("~")+[A.get("aim", "0")])[:2]; lvl = int(rest.split("+")[1]) if "+" in rest else 1; rest = rest.split("+")[0]; turn = int(rest.split("*")[1]) if "*" in rest else 0; q, r = (int(x) for x in rest.split("*")[0].split(","))
        on = cells(SHAPE.get(name, "dot"), (q, r), turn); m = sum((spot(c) for c in on), Vector())/len(on); taken |= set(on); e = empty("at"); e.location = m; e.rotation_euler.z = -math.radians(60*turn)
        f0 = 30*shapes.FRONT.get(SHAPE.get(name), 0)
        SHOT = {"a": "ShotCow", "b": "ShotGoat"}.get(picks[:1], "ShotPig")
        for o in trims(name, bring(name, clip_, T, lvl), picks) if picks else bring(name, clip_, T, lvl):
            o.parent = e
        if name == "archer":          # the tower is one model, the man on it another (art/archer.py): one stands there
            a = empty("man"); a.parent = e; a.location = next(c for c in e.children_recursive if c.name.split(".")[0] == "Stand").matrix_world.translation; a.rotation_euler.z = -math.radians(float(aim_)); keep = "Bow"+"".join(p.upper()+str(i+1) for i, p in enumerate(picks) if p == "b")[-2:]
            for o in bring("archer_man", clip_, T):
                o.parent = a
                for c in o.children_recursive:
                    if c.name.startswith("Bow") and c.name.split(".")[0] not in (keep, "BowArm") or c.name.startswith("CloakRoyal"): c.hide_render = True; [setattr(x, "hide_render", True) for x in c.children_recursive]
        for o in [c for x in e.children_recursive for c in [x] if c.name.split(".")[0] == "Head"]:
            if f0 or float(aim_):
                h = empty("swing"); h.parent = o.parent; h.location = o.location; h.rotation_euler.z = -math.radians(f0+float(aim_))
                o.parent = h; o.location = (0, 0, 0)
    s.frame_set(round(T*FPS)+1)          # the importer lays the first moment on frame 1
    ax, ay = (float(x) for x in A.get("at", "0,0").split(",")); span = float(A.get("span", 9)); g = []
    for q in range(-9, 10):
        for r in range(-12, 13):
            p = spot((q, r))
            if abs(p.x-ax) < span*.8+2 and abs(p.y-ay) < span*.75+2: g.append(lathe([(.97, -.8), (.985, -.03), (.955, 0)], p, lambda c, n, k=(q*7+r*13) % 5: mix(mul_("grass", .84+.05*k), "grass_light", .25) if n.z > .5 else (mul_("grass", .55) if c.z > -.1 else mul_("soil", .8)), 6, bevel=0))
    join(g, "land")
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = int(A.get("n", 20)); s.cycles.use_denoising = True; s.cycles.max_bounces = 3; s.render.threads_mode = "FIXED"; s.render.threads = 4
    try: s.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    w_, h_ = (int(x) for x in A.get("size", "900x600").split("x")); s.render.resolution_x, s.render.resolution_y = w_, h_; s.view_settings.view_transform = "Standard"; night = "night" in A
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.07, .10, .24, 1) if night else (.60, .74, .98, 1); b.inputs[1].default_value = .5 if night else .62
    l = bpy.data.lights.new("l", "SUN"); l.energy = .9 if night else 3.1; l.color = (.6, .75, 1) if night else (1, .93, .80); l.angle = .02; o = bpy.data.objects.new("_l", l); o.rotation_euler = [math.radians(a) for a in (40, 0, -48)]; s.collection.objects.link(o)
    pitch, yaw = math.radians(float(A.get("pitch", 52))), math.radians(float(A.get("yaw", 0))); c = bpy.data.cameras.new("c"); c.sensor_fit = "VERTICAL"; c.angle = math.radians(24); o = bpy.data.objects.new("_c", c); s.collection.objects.link(o); s.camera = o
    dist = span*h_/w_/2/math.tan(math.radians(12)); at = Vector((ax, ay, float(A.get("z", .5))))
    def stand(yaw): o.location = at+Vector((math.sin(yaw)*math.cos(pitch), -math.cos(yaw)*math.cos(pitch), math.sin(pitch)))*dist; o.rotation_euler = (at-o.location).to_track_quat("-Z", "Y").to_euler()
    stand(yaw)
    for y in A["yaws"].split(",") if "yaws" in A else []:          # the same thing from several sides: <name>_0.png, <name>_90.png ...
        stand(math.radians(float(y))); path = os.path.join(SHOTS, A.get("out", "look")+"_"+y+".png"); s.render.filepath = path; bpy.ops.render.render(write_still=True); print("OK", path)
    if "yaws" in A: return
    for i, t in enumerate(A["times"].split(",") if "times" in A else [None]):          # several moments of one clip: <name>0.png, <name>1.png ...
        if t: s.frame_set(round(float(t)*FPS)+1)
        path = os.path.join(SHOTS, A.get("out", "look")+(str(i) if t else "")+".png"); s.render.filepath = path; bpy.ops.render.render(write_still=True); print("OK", path)
def mul_(c, f): return tuple(min(1, x*f) for x in col(c))
main()
