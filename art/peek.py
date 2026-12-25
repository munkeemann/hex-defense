"""A quick look at finished towers without Blender and without the graphics card: reads the .glb files and paints them with numpy, one thread, about a second a tower. Plain light and no shadows, but the true shapes, colours and moments.
    python art/peek.py out/x.png "burial_cart^aba+3;burial_cart^bab+3@.7" [--cell=460x420] [--span=4.6] [--cols=4] [--z=.7] [--turn=0]
Each entry is one picture: tower ^ picks + level @ second of "fire"."""
import json, math, os, struct, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = os.path.join(ROOT, "game", "assets"); ARG = {a[2:].split("=")[0]: a.split("=", 1)[1] for a in sys.argv if a.startswith("--") and "=" in a}
KIND = {5120: "i1", 5121: "u1", 5122: "i2", 5123: "u2", 5125: "u4", 5126: "f4"}; WIDE = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16)
def load(path):
    d = open(path, "rb").read(); n = struct.unpack("<I", d[12:16])[0]; g = json.loads(d[20:20+n]); b = d[28+n:]
    def acc(i):
        a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; t = np.dtype("<"+KIND[a["componentType"]]); w = WIDE[a["type"]]; o = v.get("byteOffset", 0)+a.get("byteOffset", 0); s = v.get("byteStride") or t.itemsize*w
        x = np.ndarray((a["count"], w), t, b, o, (s, t.itemsize)).astype(float); return x/np.iinfo(t).max if a.get("normalized") else x
    g["acc"] = acc; g["up"] = {c: i for i, x in enumerate(g["nodes"]) for c in x.get("children", [])}; return g
def mat(t, q, s):
    x, y, z, w = q; R = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]]); m = np.eye(4); m[:3, :3] = R*np.array(s); m[:3, 3] = t; return m
def worlds(g, clip=None, t=0.0):
    """The place of every node, at rest or in a moment of a clip."""
    P = [dict(translation=x.get("translation", [0, 0, 0]), rotation=x.get("rotation", [0, 0, 0, 1]), scale=x.get("scale", [1, 1, 1])) for x in g["nodes"]]
    for a in g.get("animations", []):
        if a["name"] != clip: continue
        for c in a["channels"]:
            s = a["samplers"][c["sampler"]]; T, V = g["acc"](s["input"])[:, 0], g["acc"](s["output"]); i = int(np.clip(np.searchsorted(T, t)-1, 0, max(0, len(T)-2))); j = min(i+1, len(T)-1); u = 0 if T[j] == T[i] else float(np.clip((t-T[i])/(T[j]-T[i]), 0, 1)); p, q = V[i], V[j]
            if c["target"]["path"] == "rotation": q = q if p@q > 0 else -q
            v = p*(1-u)+q*u; P[c["target"]["node"]][c["target"]["path"]] = v/np.linalg.norm(v) if c["target"]["path"] == "rotation" else v
    M = {}
    def w(i):
        if i not in M: m = mat(P[i]["translation"], P[i]["rotation"], P[i]["scale"]); M[i] = w(g["up"][i])@m if i in g["up"] else m
        return M[i]
    return [w(i) for i in range(len(P))]
def above(g, i, name):
    while i is not None:
        if g["nodes"][i]["name"] == name: return True
        i = g["up"].get(i)
    return False
def triangles(g, W, wanted, move=None):
    out = []
    for i, x in enumerate(g["nodes"]):
        if "mesh" not in x or not wanted(i): continue
        m = W[i] if move is None else move(x["name"])@W[i]
        for p in g["meshes"][x["mesh"]]["primitives"]:
            v = g["acc"](p["attributes"]["POSITION"])@m[:3, :3].T+m[:3, 3]; f = g["acc"](p["indices"]).astype(int).reshape(-1, 3); mt = g["materials"][p["material"]]["name"].split(".")[0] if "material" in p else "vc"
            if mt.startswith("glow_"): c = np.array(g["materials"][p["material"]].get("emissiveFactor", [1, 1, 1])); c = np.tile(c/max(c.max(), .01), (len(f), 1)); lit = False
            else: c = g["acc"](p["attributes"]["COLOR_0"])[:, :3][f].mean(1); lit = True
            out.append((v[f], c, np.full(len(f), lit)))
    return out
def tower(name, picks="", lvl=1, t=None):
    g = load(os.path.join(A, "towers", name+".glb")); W0 = worlds(g); W = worlds(g, "fire" if t is not None else "idle", t or 0.0); want = [p.upper()+str(i+1) for i, p in enumerate(picks)]
    out = triangles(g, W, lambda i: not (lvl < 2 and above(g, i, "Lv2") or lvl < 3 and above(g, i, "Lv3") or any(above(g, i, "Not"+w) for w in want)))
    if picks:
        u = load(os.path.join(A, "upgrades", name+".glb")); at = {x["name"]: i for i, x in enumerate(g["nodes"])}
        def move(n): q = n.partition("_")[2]; return W[at[q]]@np.linalg.inv(W0[at[q]]) if q else np.eye(4)
        out += triangles(u, worlds(u), lambda i: u["nodes"][i]["name"].split("_")[0] in want, move)
    return out
def paint(T, w, h, span, z, turn):
    a = math.radians(60*turn); p = math.radians(52); R = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); V = np.concatenate([x[0] for x in T])@R.T; C = np.concatenate([x[1] for x in T]); L = np.concatenate([x[2] for x in T])
    n = np.cross(V[:, 1]-V[:, 0], V[:, 2]-V[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; back = np.array([0, math.sin(p), math.cos(p)]); see = n@back > 0; V, C, L, n = V[see], C[see], L[see], n[see]
    k = w/span; sun = np.array([-.5, .77, .42]); f = np.where(L, .42+.75*np.maximum(0, n@(sun/np.linalg.norm(sun)))+.12*n[:, 1], 1.25)[:, None]; C = np.clip(C*f, 0, 1); C = np.where(C <= .0031, C*12.92, 1.055*np.maximum(C, 1e-6)**(1/2.4)-.055)
    X = V[:, :, 0]*k+w/2; Y = h/2-((V[:, :, 1]-z)*math.cos(p)-V[:, :, 2]*math.sin(p))*k; D = V@back; img = np.full((h, w, 3), (.52, .68, .33)); deep = np.full((h, w), -1e9)
    for i in range(len(V)):
        x, y, d = X[i], Y[i], D[i]; x0, x1, y0, y1 = max(0, int(x.min())), min(w, int(x.max())+2), max(0, int(y.min())), min(h, int(y.max())+2); q = (x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if x0 >= x1 or y0 >= y1 or abs(q) < 1e-6: continue
        gx, gy = np.arange(x0, x1)[None, :]+.5, np.arange(y0, y1)[:, None]+.5; u = ((gx-x[0])*(y[2]-y[0])-(x[2]-x[0])*(gy-y[0]))/q; v = ((x[1]-x[0])*(gy-y[0])-(gx-x[0])*(y[1]-y[0]))/q; e = d[0]+u*(d[1]-d[0])+v*(d[2]-d[0]); s = deep[y0:y1, x0:x1]; m = (u >= -.001) & (v >= -.001) & (u+v <= 1.001) & (e > s)
        s[m] = e[m]; img[y0:y1, x0:x1][m] = C[i]
    return Image.fromarray((img*255).astype("uint8"))
if __name__ == "__main__":
    out, what = [a for a in sys.argv[1:] if not a.startswith("--")]; w, h = (int(x) for x in ARG.get("cell", "460x420").split("x")); L = what.split(";"); cols = min(len(L), int(ARG.get("cols", 4))); S = Image.new("RGB", (w*cols, h*-(-len(L)//cols)))
    for i, e in enumerate(L):
        e, _, t = e.partition("@"); e, _, lvl = e.partition("+"); name, _, picks = e.partition("^"); T = tower(name, picks, int(lvl or max(1, len(picks))), float(t) if t else None)
        S.paste(paint(T, 2*w, 2*h, float(ARG.get("span", 4.6)), float(ARG.get("z", .7)), int(ARG.get("turn", 0))).resize((w, h), Image.LANCZOS), (w*(i % cols), h*(i//cols)))
    S.save(out); print("OK", out)
