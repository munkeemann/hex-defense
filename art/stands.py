"""python art/stands.py   -> game/scripts/stands.gd: where on each tower's own ground there is room for a standard and a lamp (Rank), read from the models themselves: the edge of its hexagons where nothing stands and nothing swings.
Again after a tower was changed. tower: [standard, second standard, lamp], each [x, y, z]; lit = it has a window or a fire of its own and needs no lamp."""
import json, struct, glob, os, sys, subprocess, math, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import turn
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S3 = 3**.5
rng = np.random.default_rng(3)
def grounds():          # the hexagons every tower stands on and where it looks, asked of the game itself
    ask = R+"/out/grounds.gd"; os.makedirs(R+"/out", exist_ok=True); open(ask, "w").write("extends SceneTree\nfunc _init():\n\tvar o := {}\n\tfor k in Data.TOWERS: var s: Dictionary = Hex.SHAPES[Data.TOWERS[k].shape]; o[k] = [Array(s.cells).map(func(v): return [v.x, v.y]), posmod(int(s.front), 12)]\n\tprint(\"GROUNDS\", JSON.stringify(o)); quit()\n")
    said = subprocess.run([os.path.expanduser("~/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"), "--headless", "--path", R+"/game", "--script", ask, "--", "--x"], capture_output=True, text=True, encoding="utf8", timeout=60).stdout
    return json.loads(next(l for l in said.splitlines() if l.startswith("GROUNDS"))[7:])
def load(path):
    rng = np.random.default_rng(zlib.crc32(os.path.basename(path).encode()))          # of its own: another tower changed, this one stays
    b = open(path, "rb").read(); n = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20+n]); start = 20+n+8
    def acc(a):
        a = j["accessors"][a]; v = j["bufferViews"][a["bufferView"]]; w = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]; t = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[a["componentType"]]
        return np.frombuffer(b, t, a["count"]*w, start+v.get("byteOffset", 0)+a.get("byteOffset", 0)).reshape(-1, w).astype(float)
    kids = {c for x in j["nodes"] for c in x.get("children", [])}; clips = {}; calm = {}          # calm = as it stands at the start of its idle clip: what flies only when it fires is folded away
    for a in j.get("animations", []):
        for c in a["channels"]: clips.setdefault(c["target"]["node"], []).append((c["target"]["path"], acc(a["samplers"][c["sampler"]]["output"])))
        for c in a["channels"] if a["name"] == "idle" else (): calm.setdefault(c["target"]["node"], {})[c["target"]["path"]] = acc(a["samplers"][c["sampler"]]["output"])[0]
    P, G, S = [], [], []          # S = as it stands at rest
    def walk(i, ms, first=True):          # first = there from level 1.   ms = the part in each of a few moments of its clips
        x = j["nodes"][i]; k = clips.get(i, []); out = []
        for q, m in enumerate(ms):
            y = dict(x, **calm.get(i, {})) if q == 0 else x; r, s, t = y.get("rotation", (0, 0, 0, 1)), y.get("scale", (1, 1, 1)), y.get("translation", (0, 0, 0))
            for path_, v in k:
                if q == 0: continue
                w = v[(len(v)-1)*q//(len(ms)-1)]
                if path_ == "rotation": r = w
                elif path_ == "translation": t = w
                elif path_ == "scale": s = w
            z = np.eye(4); z[:3, :3] = turn(r)*np.array(s); z[:3, 3] = t; out.append(m@z)
        if "mesh" in x:
            for p in j["meshes"][x["mesh"]]["primitives"]:
                v = acc(p["attributes"]["POSITION"]); f = acc(p["indices"]).astype(int).reshape(-1, 3); a, b_, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; area = np.linalg.norm(np.cross(b_-a, c-a), axis=1)/2; name = j["materials"][p["material"]]["name"].split(".")[0]
                n_ = max(20, int(area.sum()*260)); pick = rng.choice(len(f), min(n_, 9000), p=area/area.sum()) if area.sum() > 0 else []; u = rng.random((len(pick), 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1-u, u)
                s = a[pick]+(b_[pick]-a[pick])*u[:, :1]+(c[pick]-a[pick])*u[:, 1:]
                for q, m in enumerate(out):
                    if q == 0 or k or any((out[q]-out[0]).ravel()): P.append(s@m[:3, :3].T+m[:3, 3])
                if first: S.append(s@out[0][:3, :3].T+out[0][:3, 3])
                if name.startswith("glow_") and x["name"] != "Muzzle": G.append((name, x["name"], (s@out[0][:3, :3].T+out[0][:3, 3]).mean(0), area.sum()))
        for c in x.get("children", []): walk(c, out, first and not j["nodes"][c]["name"].startswith("Lv"))
    for i in range(len(j["nodes"])):
        if i not in kids: walk(i, [np.eye(4)]*7)
    return np.vstack(P), G, np.vstack(S)
def main():
    out = ["class_name Stands", "## Made by art/stands.py, do not edit by hand: where a standard, a second one and a lamp find room on each tower's own ground.", "const AT := {"]; ALL = grounds()
    for k in sorted(ALL):
        cells, front = ALL[k]; f = R+"/game/assets/towers/%s.glb" % k
        if not os.path.exists(f): continue
        P, G, own = load(f); u = R+"/game/assets/upgrades/%s.glb" % k
        if os.path.exists(u): P = np.vstack([P, load(u)[0]])
        C = np.array([(1.5*q, S3*(r+.5*q)) for q, r in cells]); C -= C.mean(0); a = math.radians(30*front); F = np.array([math.sin(a), -math.cos(a)]); spots = []
        for c in C:
            for ri in (.80, .70, .55):
                for t in range(12):
                    e = c+ri*(.95 if t % 2 else 1)*np.array([math.cos(t*math.pi/6), math.sin(t*math.pi/6)]) if t % 2 == 0 else c+ri*.866*np.array([math.cos(t*math.pi/6), math.sin(t*math.pi/6)])
                    d = np.hypot(P[:, 0]-e[0], P[:, 2]-e[1]); near = P[d < .14, 1]; y = near.max() if len(near) else 0.0; wide = P[(d < .30), 1]; w = np.percentile(wide, 97) if len(wide) else 0.0
                    stand = own[np.hypot(own[:, 0]-e[0], own[:, 2]-e[1]) < .10, 1]; spots.append([y, w, e, float(e@F), float(np.hypot(*e)), stand.max() if len(stand) else 0.0])          # what a pick adds or what flies may be in the way, but nothing stands on it
        def best(taken, back, low):
            def cost(s): return max(0, s[0]-.12)*low+max(0, s[1]-.5)*1.1+back*s[3]-.25*s[4]+sum(max(0, 1.5-np.hypot(*(s[2]-t)))*1.6 for t in taken)
            s = min(spots, key=cost); return s
        A = best([], .75, 1.6); B = best([A[2]], .6, 1.6); L = best([A[2], B[2]], -.25, 3.0); warm = [g for g in G if g[0] in ("glow_window", "glow_fire", "glow_ember") and not g[1].startswith("Lv")]
        three = lambda s: "Vector3(%.2f, %.2f, %.2f)" % (s[2][0], max(0, min(s[5], 2.2)), s[2][1])
        out.append('	"%s": {"poles": [%s, %s], "lamp": %s, "lit": %s},' % (k, three(A), three(B), three(L), "true" if warm else "false"))
    out[-1] = out[-1].rstrip(",")+"}"; open(R+"/game/scripts/stands.gd", "w", encoding="utf8", newline="\n").write("\n".join(out)+"\n"); print("OK", len(out)-3)
if __name__ == "__main__": main()
