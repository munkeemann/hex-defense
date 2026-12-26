"""Shared modelling kit: every model in the game is made with this, so everything matches.
Run a build script:  python art/build.py <script.py> [--only=name,name]   (background Blender, no window)
Blender: Z up, +Y is a model's FRONT (Godot -Z). 1 unit = 1 Godot unit. A hexagon has corner radius 1 (flat-top: corners on +-X).
One terrain level is LEVEL high. Models stand on z=0, centred on their hexagon.

Look: chunky, clean, big readable shapes; soft bevels; colour per face with a gentle top-light gradient; no textures.
"""
import bpy, bmesh, math, os, sys, random
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
LEVEL = 0.7
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "game", "assets"); SHOTS = os.path.join(ROOT, "art", "shots")
FPS = 30
# ---- palette (sRGB hex). Use these names; add a shade only when nothing fits.
PAL = dict(
 grass="7fb347", grass_light="98c655", grass_dark="5f9440", moss="6d8a3f", hill="a3a058", soil="8a5f3e", soil_dark="5e4030", sand="dcbf86", road="cdb48b", road_dark="a98f6c",
 rock="8d8b91", rock_light="aeacb0", rock_dark="66656f", crag="8b7560", snow="f2f6fb", snow_shade="c4d4ea", water="4aa3d6", water_deep="1f5f9e",
 marble="efeae0", marble_shade="cfc8bd", stone="b5b0aa", stone_dark="85817f", royal="2f62c8", royal_dark="1f4391", sky="6fb1f2", gold="e8b53c", gold_dark="b07f22",
 wood="9a6a3c", wood_light="c0905a", wood_dark="6b4527", leaf="4f8f3c", leaf_dark="35703a", pine="2f6b4a", pine_dark="235540", wheat="e9bb3f", wheat_dark="c08e2a", bark="6d4c33",
 thatch="cfa65a", plaster="ece0c4", red="c4362d", red_dark="8a2424", iron="4a4d58", iron_dark="2f313b", steel="a9b4c2", brass="c9973f", bronze="8f5f2f",
 goblin="86b23c", goblin_dark="5f8a2c", orc="5f8f3f", orc_dark="44702f", troll="7f93a6", troll_dark="5d6f84", wolf="5f6270", wolf_dark="41434f", bone="e6dcc0", leather="7a4f30", leather_dark="543420",
 skin="e2ad83", skin_dark="b97f58", hair="7b4a25", beard="c2622a", cloth_blue="3f74c9", cloth_white="ece8dd", cloth_brown="8d6a48", purple="5b3f86", purple_dark="3a2859", lich="2d5a4c", lich_dark="1c3a35", black="23232b",
 bear="8a5530", bear_dark="5f3820", ice="a9e2f7", ice_deep="4fb4e6")
GLOW = dict(window=("ffc862", 3.0), fire=("ff8a2a", 5.0), ember=("ff4a1c", 4.0), magic=("58b8ff", 5.0), frost=("8fe6ff", 3.0), lich=("4dffa0", 5.0), eye=("ffd23f", 3.0), eye_red=("ff3a2a", 4.0), mana=("4aa8ff", 4.0), white=("fff4e0", 3.0))
def lin(h):
    v = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(c/12.92 if c <= .04045 else ((c+.055)/1.055)**2.4 for c in v)
def col(c): return lin(PAL.get(c, c)) if isinstance(c, str) else tuple(c)
def mix(a, b, t): a, b = col(a), col(b); return tuple(x+(y-x)*t for x, y in zip(a, b))

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.fps = FPS; s.unit_settings.system = "NONE"
def mat(kind="vc"):
    """vc = matte vertex colour, metal = shiny vertex colour, glow_<name> = emissive. The game swaps these by NAME."""
    m = bpy.data.materials.get(kind)
    if m: return m
    m = bpy.data.materials.new(kind); m.use_nodes = True; nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    if kind.startswith("glow_"):
        h, s = GLOW[kind[5:]]; c = (*lin(h), 1)
        p.inputs["Base Color"].default_value = c; p.inputs["Emission Color"].default_value = c; p.inputs["Emission Strength"].default_value = s
    else:
        a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; nt.links.new(a.outputs["Color"], p.inputs["Base Color"])
        p.inputs["Roughness"].default_value = .38 if kind == "metal" else .85; p.inputs["Metallic"].default_value = .75 if kind == "metal" else 0
    return m
def new_obj(name, bm, color="stone", kind="vc", bevel=0.0, seg=2, smooth=True):
    """bmesh -> object. color: palette name / rgb / function(face_center, normal)->rgb. bevel is applied to sharp edges."""
    if bevel > 0:
        bm.normal_update()
        es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .5]
        if es: bmesh.ops.bevel(bm, geom=es, offset=bevel, segments=seg, profile=.6, affect="EDGES", clamp_overlap=True)
    bm.normal_update()
    me = bpy.data.meshes.new(name); la = bm.loops.layers.float_color.new("Col")
    for f in bm.faces:
        c = color(f.calc_center_median(), f.normal) if callable(color) else col(color)
        for l in f.loops: l[la] = (*c[:3], 1)
        f.smooth = smooth
    bm.to_mesh(me); bm.free(); me.materials.append(mat(kind))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    return o
def place(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    """Moves the geometry itself (the object stays at the origin)."""
    if isinstance(scale, (int, float)): scale = (scale,)*3
    o.data.transform(Matrix.Translation(loc) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Diagonal((*scale, 1)))
    if scale[0]*scale[1]*scale[2] < 0: o.data.flip_normals()
    return o
# ---- shapes: all return an object; loc is the BASE centre unless said otherwise; rot in degrees
def box(size, loc=(0,0,0), color="stone", rot=(0,0,0), bevel=.03, taper=1.0, kind="vc", name="box"):
    """taper scales the top."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        t = taper if v.co.z > 0 else 1
        v.co = Vector((v.co.x*size[0]*t, v.co.y*size[1]*t, (v.co.z+.5)*size[2]))
    return place(new_obj(name, bm, color, kind, bevel), loc, rot)
def lathe(profile, loc=(0,0,0), color="stone", sides=12, rot=(0,0,0), bevel=.02, kind="vc", spin=0.0, name="lathe"):
    """profile: [(radius, z), ...] bottom to top; closed with caps (a radius of 0 makes a point). sides=6 gives a hexagon aligned with the tile."""
    bm = bmesh.new(); rings = []
    for r, z in profile:
        if r <= 1e-5: rings.append([bm.verts.new((0, 0, z))])
        else: rings.append([bm.verts.new((r*math.cos(2*math.pi*(i+spin)/sides), r*math.sin(2*math.pi*(i+spin)/sides), z)) for i in range(sides)])
    for a, b in zip(rings, rings[1:]):
        for i in range(sides):
            j = (i+1) % sides
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
            else: bm.faces.new((a[i], a[j], b[j], b[i]))
    if len(rings[0]) > 1: bm.faces.new(rings[0][::-1])
    if len(rings[-1]) > 1: bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return place(new_obj(name, bm, color, kind, bevel), loc, rot)
def cyl(r, h, loc=(0,0,0), color="stone", r2=None, sides=12, **k): return lathe([(r, 0), (r if r2 is None else r2, h)], loc, color, sides, **k)
def cone(r, h, loc=(0,0,0), color="royal", sides=12, **k): return lathe([(r, 0), (0, h)], loc, color, sides, **k)
def ball(r, loc=(0,0,0), color="stone", squash=(1,1,1), detail=2, rough=0.0, seed=0, kind="vc", rot=(0,0,0), name="ball"):
    """loc is the CENTRE. rough>0 makes boulders/foliage lumps."""
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=detail, radius=r)
    if rough:
        for v in bm.verts: v.co *= 1+rough*noise.noise(v.co*(1.7/r)+Vector((seed*7.3, seed*3.1, seed)))
    return place(new_obj(name, bm, color, kind), loc, rot, squash)
def tube(points, radii, color="wood", sides=8, kind="vc", name="tube"):
    """A round limb/branch/horn through 3D points; radii per point (0 at an end makes a tip)."""
    pts = [Vector(p) for p in points]; radii = radii if hasattr(radii, "__len__") else [radii]*len(pts)
    bm = bmesh.new(); rings = []; up = Vector((0, 0, 1))
    for i, p in enumerate(pts):
        d = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized(); s = d.cross(up)
        if s.length < .05: s = d.cross(Vector((0, 1, 0)))
        s.normalize(); u = s.cross(d); up = u
        rings.append([bm.verts.new(p+(s*math.cos(a)+u*math.sin(a))*max(radii[i], .002)) for a in (2*math.pi*k/sides for k in range(sides))])
    for a, b in zip(rings, rings[1:]):
        for i in range(sides): j = (i+1) % sides; bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return new_obj(name, bm, color, kind)
def prism(outline, depth, loc=(0,0,0), color="stone", rot=(0,0,0), bevel=.015, kind="vc", name="prism"):
    """2D outline [(x, z), ...] in the XZ plane, extruded along Y by depth, centred on y=0 (gables, blades, shields, flags)."""
    bm = bmesh.new(); a = [bm.verts.new((x, -depth/2, z)) for x, z in outline]; b = [bm.verts.new((x, depth/2, z)) for x, z in outline]; n = len(a)
    bm.faces.new(a); bm.faces.new(b[::-1])
    for i in range(n): bm.faces.new((a[i], b[i], b[(i+1) % n], a[(i+1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return place(new_obj(name, bm, color, kind, bevel), loc, rot)
def copy(o, loc=(0,0,0), rot=(0,0,0), scale=1.0):
    n = bpy.data.objects.new(o.name, o.data.copy()); bpy.context.scene.collection.objects.link(n); return place(n, loc, rot, scale)
def ring(o, n, r=0.0, start=0.0):
    """n copies turned around Z (o is modelled at angle 0; r pushes it out along +X first). Consumes o."""
    out = [place(copy(o, (r, 0, 0)), (0,0,0), (0, 0, start+360*i/n)) for i in range(n)]; bpy.data.objects.remove(o); return out
# ---- colour finishing
def vary(o, amount=.06, seed=0):
    """Small per-face value changes: stones, planks, leaves."""
    r = random.Random(seed); la = o.data.color_attributes["Col"].data
    for p in o.data.polygons:
        f = 1+r.uniform(-amount, amount)
        for i in p.loop_indices: c = la[i].color; la[i].color = (c[0]*f, c[1]*f, c[2]*f, 1)
    return o
def fade(o, low, high=None, z0=None, z1=None, amount=1.0):
    """Blends toward `low` at the bottom (and `high` at the top) by height."""
    zs = [v.co.z for v in o.data.vertices]; z0 = min(zs) if z0 is None else z0; z1 = max(zs) if z1 is None else z1
    la = o.data.color_attributes["Col"].data; lo = col(low); hi = col(high) if high else None
    for l in o.data.loops:
        t = max(0, min(1, (o.data.vertices[l.vertex_index].co.z-z0)/max(1e-6, z1-z0))); c = la[l.index].color
        b = hi or c[:3]; m = [lo[k]+(b[k]-lo[k])*t for k in range(3)]
        la[l.index].color = (*[c[k]+(m[k]-c[k])*amount for k in range(3)], 1)
    return o
def join(objs, name):
    """Merges objects into one mesh (materials kept)."""
    objs = [o for o in objs if o]; bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name; return o
def pivot(o, at):
    """Puts the object's origin at a point, geometry unmoved (joints, turntables)."""
    at = Vector(at); o.data.transform(Matrix.Translation(-at)); o.location = at; return o
def parent(child, par):
    """Keeps the child where it is in the world. Rest pose only: no rotations on parents yet."""
    w = Vector((0,0,0)); q = par
    while q: w += q.location; q = q.parent
    child.parent = par; child.location -= w; return child
def empty(name, loc=(0,0,0), par=None):
    e = bpy.data.objects.new(name, None); e.location = loc; bpy.context.scene.collection.objects.link(e)
    return parent(e, par) if par else e
def shade_all(ao=.55, rays=28, reach=.9, angle=38, ground=True):
    """Final pass on every mesh in the scene: sharp edges stay crisp, contact shade baked into the colours. Call once, before export."""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); V=[]; F=[]
    ms = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    for o in ms:
        n = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[n+i for i in p.vertices] for p in o.data.polygons]
    if ground: n = len(V); V += [Vector(p) for p in ((-3,-3,-.001),(3,-3,-.001),(3,3,-.001),(-3,3,-.001))]; F.append([n,n+1,n+2,n+3])
    tree = BVHTree.FromPolygons(V, F); R = random.Random(1); dirs = []
    while len(dirs) < rays:
        d = Vector((R.uniform(-1,1), R.uniform(-1,1), R.uniform(-1,1)))
        if .1 < d.length < 1: dirs.append(d.normalized())
    for o in ms:
        me = o.data
        me.set_sharp_from_angle(angle=math.radians(angle))
        if me.materials[0] and all(m.name.startswith("glow_") for m in me.materials): continue
        mw = o.matrix_world; la = me.color_attributes["Col"].data; cache = {}
        for p in me.polygons:
            pn = (mw.to_3x3() @ p.normal).normalized()
            for li in p.loop_indices:
                vi = me.loops[li].vertex_index; k = (vi, round(pn.x, 1), round(pn.y, 1), round(pn.z, 1)); a = cache.get(k)
                if a is None:
                    c = mw @ p.center; pos = (mw @ me.vertices[vi].co).lerp(c, .06)+pn*.008; hit = 0; w = 0
                    for d in dirs:
                        dd = d if d.dot(pn) > 0 else -d; q = dd.dot(pn); w += q; h = tree.ray_cast(pos, dd, reach)
                        if h[0] is not None: hit += q*(1-h[3]/reach)
                    a = 1-ao*min(1, 1.5*hit/w); cache[k] = a
                c = la[li].color; warm = 1-a
                la[li].color = (c[0]*(a+.05*warm), c[1]*a, c[2]*(a+.10*warm), 1)
# ---- animation: rigid parts (objects) keyed by transform. Same clip name on many parts = one clip in the game.
def clip(name, length, keys, loop=False):
    """keys: {object: {"rot": [(t, (x,y,z) degrees), ...], "loc": [(t, offset from rest), ...], "scale": [(t, (x,y,z)), ...]}}; t in seconds."""
    for o, ch in keys.items():
        rest = o.location.copy(); ad = o.animation_data_create(); ad.action = None; o.rotation_mode = "XYZ"
        for k, seq in ch.items():
            for t, v in seq:
                if k == "rot": o.rotation_euler = [math.radians(a) for a in v]; p = "rotation_euler"
                elif k == "loc": o.location = rest+Vector(v); p = "location"
                else: o.scale = (v,)*3 if isinstance(v, (int, float)) else v; p = "scale"
                o.keyframe_insert(p, frame=t*FPS)
        act = ad.action; act.name = name+"."+o.name; tr = ad.nla_tracks.new(); tr.name = name; tr.strips.new(name, 0, act); tr.mute = True
        ad.action = None; o.location = rest; o.rotation_euler = (0,0,0); o.scale = (1,1,1)
def pose(name=None, t=0.0):
    for o in bpy.context.scene.objects:
        if o.animation_data:
            for tr in o.animation_data.nla_tracks: tr.mute = tr.name != name
    bpy.context.scene.frame_set(int(t*FPS))
    if name is None:
        for o in bpy.context.scene.objects:
            if o.animation_data: o.rotation_euler = (0,0,0); o.scale = (1,1,1)
def tris(): return sum(len(p.vertices)-2 for o in bpy.context.scene.objects if o.type == "MESH" for p in o.data.polygons)
def export(folder, name):
    """Everything in the scene -> game/assets/<folder>/<name>.glb"""
    for o in bpy.context.scene.objects:   # the exporter only writes the ACTIVE colours
        if o.type == "MESH" and len(o.data.color_attributes): o.data.color_attributes.active_color_index = 0; o.data.color_attributes.render_color_index = 0
    pose(None); path = os.path.join(ASSETS, folder, name+".glb"); os.makedirs(os.path.dirname(path), exist_ok=True)
    for o in bpy.context.scene.objects:
        if o.animation_data:
            for tr in o.animation_data.nla_tracks: tr.mute = False
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_yup=True, export_apply=True, export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True,
        export_animations=True, export_animation_mode="NLA_TRACKS", export_force_sampling=True, export_optimize_animation_size=True, export_cameras=False, export_lights=False)
    if folder in ("towers", "upgrades") or name in ("farm", "lumber_camp", "mine", "mana_well"): from finish import finish; finish(path)          # how high each point stands: built.gdshader
    pose(None); print("OK %s/%s tris=%d %dKB" % (folder, name, tris(), os.path.getsize(path)//1024), flush=True)
# ---- pictures (background Eevee)
def _studio(res, transparent, night=False):
    s = bpy.context.scene
    try: s.render.engine = "BLENDER_EEVEE"
    except TypeError: s.render.engine = "BLENDER_EEVEE_NEXT"
    s.render.resolution_x, s.render.resolution_y = res; s.render.film_transparent = transparent; s.view_settings.view_transform = "Standard"
    try: s.eevee.taa_render_samples = 24
    except Exception: pass
    w = s.world or bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")
    b.inputs[0].default_value = (.10,.14,.30,1) if night else (.62,.76,.95,1); b.inputs[1].default_value = .5 if night else .75
    made = []
    for e, rot, c in (((1.0 if night else 2.7), (46, 0, 165), (1,.94,.82)), (.7, (60, 0, -20), (.7,.8,1))):
        l = bpy.data.lights.new("l", "SUN"); l.energy = e; l.color = c; l.angle = .05; o = bpy.data.objects.new("_l", l); o.rotation_euler = [math.radians(a) for a in rot]; s.collection.objects.link(o); made.append(o)
    return made
def shot(name, target=(0,0,.8), dist=6.0, yaw=205, pitch=38, res=(560,560), transparent=False, night=False, ground=True, folder=None):
    """Renders to art/shots/<name>.png. yaw 180 looks at the FRONT (+Y side); 0 is behind. The game camera is about pitch 50, from any side."""
    made = _studio(res, transparent, night)
    if ground and not transparent:
        g = cyl(1.0, .3, (0,0,-.301), "grass", sides=6, bevel=.05, name="_g"); made.append(g)
    c = bpy.data.cameras.new("c"); c.lens = 60; o = bpy.data.objects.new("_c", c); y, p = math.radians(yaw), math.radians(pitch); t = Vector(target)
    o.location = t+Vector((math.sin(y)*math.cos(p), -math.cos(y)*math.cos(p), math.sin(p)))*dist; o.rotation_euler = (t-o.location).to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.collection.objects.link(o); made.append(o); bpy.context.scene.camera = o
    path = os.path.join(folder or SHOTS, name+".png"); os.makedirs(os.path.dirname(path), exist_ok=True); bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True)
    for m in made: bpy.data.objects.remove(m)
    return path
def icon(name, target=(0,0,.8), dist=6.0, yaw=205, pitch=25): return shot(name, target, dist, yaw, pitch, (256,256), True, folder=os.path.join(ASSETS, "icons"))
def contact(names, out, cols=4):
    """Joins shots into one sheet: run from plain Python via art/build.py --sheet=out:a,b,c"""
