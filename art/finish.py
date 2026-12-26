"""The last step of every building: python art/finish.py [name ...]     (kit.export calls it by itself)
The alpha of each vertex colour says how high the point stands above the building's foot at rest: 1 = the ground, 0 = 4 units up. built.gdshader makes the cool dark feet and the warm glow of the lamps from it. Colours and shapes stay as they are; done twice it changes nothing."""
import json, struct, sys, os, glob
import numpy as np
UP = 4.0
WORKS = ("farm", "lumber_camp", "mine", "mana_well")
def turn(q): x, y, z, w = q; return np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])
def finish(path):
    b = bytearray(open(path, "rb").read()); n = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20+n]); start = 20+n+8; made = 0
    if "meshes" not in j: return 0
    at = {}
    def walk(i, m):
        x = j["nodes"][i]; t = np.eye(4); t[:3, :3] = turn(x.get("rotation", (0, 0, 0, 1)))*np.array(x.get("scale", (1, 1, 1))); t[:3, 3] = x.get("translation", (0, 0, 0)); m = m@t
        if "mesh" in x: at.setdefault(x["mesh"], m)
        for c in x.get("children", []): walk(c, m)
    for r in j["scenes"][0]["nodes"]: walk(r, np.eye(4))
    def view(a, kind, wide):
        a = j["accessors"][a]; v = j["bufferViews"][a["bufferView"]]; step = v.get("byteStride", wide*np.dtype(kind).itemsize)//np.dtype(kind).itemsize
        return np.ndarray((a["count"], wide), kind, b, start+v.get("byteOffset", 0)+a.get("byteOffset", 0), (step*np.dtype(kind).itemsize, np.dtype(kind).itemsize))
    for i, m in enumerate(j["meshes"]):
        if i not in at: continue
        for p in m["primitives"]:
            c = p["attributes"].get("COLOR_0")
            if c is None or j["accessors"][c]["type"] != "VEC4": continue
            y = view(p["attributes"]["POSITION"], "<f4", 3)@at[i][1, :3]+at[i][1, 3]; k = j["accessors"][c]["componentType"]; most = {5123: 65535, 5121: 255, 5126: 1.0}[k]
            view(c, {5123: "<u2", 5121: "u1", 5126: "<f4"}[k], 4)[:, 3] = np.clip(1-y/UP, 0, 1)*most; made += 1
    open(path, "wb").write(b); return made
if __name__ == "__main__":
    A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "game", "assets"); only = sys.argv[1:]
    for f in sorted(glob.glob(A+"/towers/*.glb")+glob.glob(A+"/upgrades/*.glb")+[A+"/terrain/%s.glb" % w for w in WORKS]):
        if not only or os.path.basename(f)[:-4] in only: print(os.path.basename(f), finish(f))
