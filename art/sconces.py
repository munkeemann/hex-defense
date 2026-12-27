"""python art/sconces.py [--only=archer,castle_thane]   -> game/scripts/sconces.gd: where torches hang and stand on every tower, castle and workplace (Torches), read from the models themselves.
Again after a tower was changed. W = on a wall: a level ray from outside meets solid, upright, unmoving stone or wood there, also a hand's breadth to all sides, and the flame before it is clear of all that stands or swings.
G = on its own ground, where nothing stands. Each [x, y, z, the way it looks: (x, z)], the best first; the game takes those one sees (Torches.pick)."""
import json, struct, os, sys, math, multiprocessing
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish import turn
import stands
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); S3 = 3**.5
FLAME_W, FLAME_G = np.array([0, .24, .21]), .42          # where the flame burns, from the wall or the ground: as in art/torches.py and Torches.FLAME
def still(path, rank=0, every=False, only=""):
    """the triangles of all that never moves and is there from the first level on (rank: of what a castle shows at that rank; every: also what moves, as it rests)"""
    b = open(path, "rb").read(); n = struct.unpack_from("<I", b, 12)[0]; j = json.loads(b[20:20+n]); start = 20+n+8; T = []
    def acc(a):
        a = j["accessors"][a]; v = j["bufferViews"][a["bufferView"]]; w = {"SCALAR": 1, "VEC3": 3, "VEC4": 4}[a["type"]]; t = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[a["componentType"]]
        return np.frombuffer(b, t, a["count"]*w, start+v.get("byteOffset", 0)+a.get("byteOffset", 0)).reshape(-1, w).astype(float)
    moves = {c["target"]["node"] for a in j.get("animations", []) for c in a["channels"]}; kids = {c for x in j["nodes"] for c in x.get("children", [])}
    def walk(i, m):
        x = j["nodes"][i]; s = x.get("name", "")
        grows = s[:1] == "R" and s[2:3] == "_"
        if grows and not (int(s[1]) <= (rank or 1) <= int(s[3]) and (rank or int(s[3]) > 3)): return
        if not every and (i in moves or s.startswith(("Lv", "Head", "Muzzle", "Flag", "Penn", "Streamer", "Not", "Leaves"))): return
        z = np.eye(4); z[:3, :3] = turn(x.get("rotation", (0, 0, 0, 1)))*np.array(x.get("scale", (1, 1, 1))); z[:3, 3] = x.get("translation", (0, 0, 0)); m = m@z
        for p in j["meshes"][x["mesh"]]["primitives"] if "mesh" in x else ():
            if not every and j["materials"][p["material"]]["name"].startswith("glow"): continue
            v = acc(p["attributes"]["POSITION"])@m[:3, :3].T+m[:3, 3]; T.append(v[acc(p["indices"]).astype(int).reshape(-1, 3)])
        for c in x.get("children", []): walk(c, m)
    for i in range(len(j["nodes"])):
        if i not in kids and only in ("", j["nodes"][i].get("name")): walk(i, np.eye(4))
    return np.vstack(T) if T else np.zeros((0, 3, 3))
def rays(T, O, D):
    """how far along each ray the first triangle is, and which way it looks"""
    a = T[:, 0]; e1, e2 = T[:, 1]-a, T[:, 2]-a; N = np.cross(e1, e2); N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-12; far, look = np.full(len(O), 99.), np.zeros((len(O), 3))
    lo, hi = T[:, :, 1].min(1), T[:, :, 1].max(1); full = (a, e1, e2, N); band = {}
    for i, (o, d) in enumerate(zip(O, D)):          # all rays are level: only triangles at that height count
        h = round(float(o[1]), 4)
        if h not in band: w = (lo <= h) & (hi >= h); band[h] = tuple(q[w] for q in full)
        a, e1, e2, N = band[h]
        if not len(a): continue
        p = np.cross(d, e2); det = (e1*p).sum(1); ok = np.abs(det) > 1e-9; q = 1/np.where(ok, det, 1); s = o-a; u = (s*p).sum(1)*q; r = np.cross(s, e1); v = (r@d)*q; t = (e2*r).sum(1)*q
        hit = ok & (u >= -1e-6) & (v >= -1e-6) & (u+v <= 1+1e-6) & (t > 0)
        if hit.any(): k = np.where(hit, t, 99).argmin(); far[i] = t[k]; look[i] = N[k]*(-1 if N[k]@d > 0 else 1)
    return far, look
def near(P, q): return np.sqrt(((P-q)**2).sum(1)).min() if len(P) else 9.
def dots(T):          # points strewn evenly over triangles
    if not len(T): return np.zeros((0, 3))
    R_ = np.random.default_rng(1); a = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2; i = R_.choice(len(T), min(60000, int(a.sum()*260)+50), p=a/a.sum()); u = R_.random((len(i), 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1-u, u); return T[i, 0]+(T[i, 1]-T[i, 0])*u[:, :1]+(T[i, 2]-T[i, 0])*u[:, 1:]
def fall(T, p):          # how high the topmost face over or under a place lies, up to a quarter above it; None: nothing there
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; u, v = b-a, c-a; q = p-a; det = u[:, 0]*v[:, 2]-u[:, 2]*v[:, 0]; ok = np.abs(det) > 1e-9; k = 1/np.where(ok, det, 1); s = (q[:, 0]*v[:, 2]-q[:, 2]*v[:, 0])*k; t = (u[:, 0]*q[:, 2]-u[:, 2]*q[:, 0])*k
    y = (a[:, 1]+s*u[:, 1]+t*v[:, 1])[ok & (s >= -1e-6) & (t >= -1e-6) & (s+t <= 1+1e-6)]; y = y[(y < p[1]+.25) & (y > p[1]-.25)]; return float(y.max()) if len(y) else None
def held(T, wall, ground, foot=np.zeros((0, 3, 3)), grown=(1, 1, 1)):          # measured once more, as it will be written, against every face of the model, moving parts too: at a wall and free before it, on the ground and not above it
    wall = [(w, np.round(p, 2), np.round(o, 2)) for w, p, o in wall]; out = []
    if wall: O = np.array([p+np.array([o[0], 0, o[1]])*.35 for _, p, o in wall]); D = np.array([[-o[0], 0, -o[1]] for *_, o in wall]); D /= np.linalg.norm(D, axis=1, keepdims=True); aside = np.stack([-D[:, 2], D[:, 1], D[:, 0]], 1)*.02; up = np.array([0, .02, 0]); z = np.array([rays(T, O+k, D)[0] for k in (0, aside, -aside, up, -up)]); wall = [q for q, d in zip(wall, z.T) if (abs(d-.35) < .05).all()]          # (and wall on all sides of it: not on the very edge of a face)
    for w, p, o in ground:
        p = np.array([round(p[0], 2), p[1], round(p[2], 2)]); y = fall(T, p); big = fall(T*grown, p) if len(foot) else None          # (the house beside a place on the paving is drawn larger than it was made)
        if y is None and p[1] <= .02: y = 0.
        elif y is None or y-p[1] >= .12 or any((z := fall(T, p+[a, 0, b])) is None or abs(z-y) > .06 for a, b in ((.05, 0), (-.05, 0), (0, .05), (0, -.05))): continue
        paved = y == 0 or len(foot) and (z := fall(foot, p)) is not None and y-z <= .02
        if paved and big is not None and big-y > .06: continue
        out.append((w, np.array([p[0], y, p[2]]), o, not paved))
    return wall, out
def places(k, f, cells, front, extra=None, rank=0, st=()):
    T = still(f, rank); P = dots(still(f, rank, True)) if rank else stands.load(f)[0]
    if extra and os.path.exists(extra): P = np.vstack([P, stands.load(extra)[0]])
    C = np.array([(1.5*q, S3*(r+.5*q)) for q, r in cells], float); C -= C.mean(0); F = np.array([math.sin(math.radians(30*front)), -math.cos(math.radians(30*front))]); tall = P[:, 1].max(); wall, ground = [], []
    on = lambda x, z, m=1.02: (np.hypot(C[:, 0]-x, C[:, 1]-z) < m).any()
    mids = [np.zeros(2)]+([c for c in C] if len(C) > 1 else []); O, D, W = [], [], []
    for m in mids:
        for t in range(24):
            a = math.radians(15*t+7); d = np.array([math.cos(a), 0, math.sin(a)])
            for h in np.arange(.50, min(2.0 if len(C) > 3 else 1.55, max(.62, tall*.72)), .15): O.append(np.array([m[0], h, m[1]])+d*4.5); D.append(-d)
    if len(T):
        far, look = rays(T, np.array(O), np.array(D))
        for o, b, z, n in zip(O, D, far, look):
            d = -b; p = o-d*z
            if z > 90 or abs(n[1]) > .45 or not on(p[0], p[2], .98): continue
            w = np.array([n[0], 0, n[2]]); w /= np.linalg.norm(w)
            if w@d < .5: continue
            flame = p+w*FLAME_W[2]+[0, FLAME_W[1], 0]; room = near(P, flame+[0, .06, 0]); over = P[(np.hypot(P[:, 0]-flame[0], P[:, 2]-flame[2]) < .10) & (P[:, 1] > flame[1]), 1]
            if room < .105 or len(over) and over.min()-flame[1] < .35: continue
            side = np.array([-w[2], 0, w[0]]); q = p+w*.4; z4 = rays(T, np.array([q+side*.05, q-side*.05, q+[0, .09, 0], q-[0, .09, 0]]), np.array([-w]*4))[0]          # solid also a hand's breadth to all sides
            if abs(z4-.4).max() > .06: continue
            to = w[[0, 2]]@F; wall.append((abs(p[1]-1.05)*.9+(1.2 if to > .80 else 0)+(.7 if not on(*(p+w*.3)[[0, 2]]) else 0)-min(room, .3)*1.2, p, w[[0, 2]]))
    feet = C if len(C) else np.zeros((1, 2))
    for less in (1., .75, .55):          # with much room, and only where that is not to be had with less
        if len(ground) >= 2 or less < 1 and len(wall) > 3: break
        for c in feet:
            for ri in (.74, .62, .50):
                for t in range(12):
                    a = t*math.pi/6; e = c+ri*(1 if t % 2 == 0 else .90)*np.array([math.cos(a), math.sin(a)]); d = np.hypot(P[:, 0]-e[0], P[:, 2]-e[1]); under = P[d < .13*less, 1]; y = under.max() if len(under) else 0.
                    if y > (.36 if less > .9 else .6) or (len(under) and y-np.percentile(under, 40) > .19): continue
                    if ((d < .20*less) & (P[:, 1] > y+.07)).any() or ((d < .27*less) & (P[:, 1] > y+.30)).any(): continue
                    dg = np.hypot(P[:, 0]*1.25-e[0], P[:, 2]*1.25-e[1]); tight = ((dg < .16) & (P[:, 1] > y+.12)).any()          # a tower may be drawn a quarter larger than it was made, its paving is not
                    if any(np.hypot(e[0]-s_[0], e[1]-s_[2]) < .34*less for s_ in st): continue
                    out_ = e/(np.hypot(*e)+1e-9); ground.append(((.9 if out_@F > .80 else 0)+(.6 if tight else 0)-.12*np.hypot(*e), np.array([e[0], y, e[1]]), out_))
    if len(wall)+len(ground) < (3 if len(C) < 4 else 7) and len(T):          # a stump, a thicket: then up on it, where it is flat and nothing stands over it; and last where a lamp was found room for (stands.py)
        S = dots(T); tops = []
        for c in feet:
            for ri in (.70, .55, .40):
                for t in range(12):
                    a = t*math.pi/6; e = c+ri*np.array([math.cos(a), math.sin(a)]); u = S[np.hypot(S[:, 0]-e[0], S[:, 2]-e[1]) < .11, 1]
                    if len(u) < 4: continue
                    y = u.max(); d = np.hypot(P[:, 0]-e[0], P[:, 2]-e[1])
                    if y > (1.6 if len(C) < 4 else 2.3) or (u > y-.10).sum() < 4 or ((d < .12) & (P[:, 1] > y+.10)).any() or any(np.hypot(e[0]-s_[0], e[1]-s_[2]) < .20 for s_ in st[:2]): continue
                    out_ = e/(np.hypot(*e)+1e-9); tops.append((.5+(.9 if out_@F > .80 else 0)+.3*y, np.array([e[0], np.median(u[u > y-.10]), e[1]]), out_))
        ground += tops
    whole = still(f, rank, True); foot = still(f, rank, True, "Foot"); big_ = min(1+.16/(np.hypot(*C.T).max()+S3/2), 1.12); fit = lambda wall, ground: held(whole, wall, ground, foot, (big_, big_*1.09, big_)); wall, ground = fit(wall, ground)          # (as Tower.drawn)
    def spread(l, most, apart):
        out = []; l = sorted(l, key=lambda s: s[0])
        while l and len(out) < most:
            s = min(l, key=lambda s: s[0]+sum(max(0, apart-np.linalg.norm(s[1]-o[1]))*1.4+max(0, s[2]@o[2])*.35 for o in out))
            if out and min(np.linalg.norm(s[1]-o[1]) for o in out) < apart*.5: l = [q for q in l if min(np.linalg.norm(q[1]-o[1]) for o in out) >= apart*.5]; continue
            out.append(s)
        return out
    big = len(cells); W, G = spread(wall, 6 if big == 1 else 10, .55 if big == 1 else .9), spread(ground, 4 if big == 1 else 8, .8 if big == 1 else 1.2)
    if len(W)+len(G) < 3: ground += [(3., np.array(s_), np.array([s_[0], s_[2]])/(math.hypot(s_[0], s_[2])+1e-9)) for s_ in st[1:]]; G = spread(fit([], [q[:3] for q in ground])[1], 4, .8)
    if len(W)+len(G) < 2:          # still too few: anywhere on it where a hand's breadth is free above
        for q in (d_ := dots(whole))[np.random.default_rng(2).choice(len(d_), min(500, len(d_)), replace=False)]:
            if not .2 < q[1] < 1.7 or ((np.hypot(d_[:, 0]-q[0], d_[:, 2]-q[2]) < .09) & (d_[:, 1] > q[1]+.12)).any(): continue
            out_ = q[[0, 2]]/(np.hypot(q[0], q[2])+1e-9); ground.append((2.+(.9 if out_@F > .80 else 0)-.4*np.hypot(q[0], q[2]), q, out_))
        G = spread(fit([], [q[:3] for q in ground])[1], 4, .8)
    return W, G
def one(a): return places(*a)
def main():
    only = next((a[7:].split(",") for a in sys.argv if a.startswith("--only=")), None); ALL = stands.grounds(); src = open(R+"/game/scripts/stands.gd", encoding="utf8").read(); import re
    at = {m[1]: [tuple(map(float, v)) for v in re.findall(r"Vector3\(([-\d.]+), ([-\d.]+), ([-\d.]+)\)", m[2])] for m in re.finditer(r'"(\w+)": (\{.*\})', src)}
    todo = {k: ("towers", *v) for k, v in ALL.items()}; hexes = [(0, 0), (0, -1), (1, -1), (1, 0), (0, 1), (-1, 1), (-1, 0)]
    for k in ("castle_marshal", "castle_thane", "castle_admiral", "castle_druid", "castle_tollkeeper"): todo[k] = ("towers", hexes, 0)
    for k in ("farm", "lumber_camp", "mine", "mana_well"): todo[k] = ("terrain", [(0, 0)], 0)
    jobs = []
    for k in sorted(todo):
        folder, cells, front = todo[k]; f = R+"/game/assets/%s/%s.glb" % (folder, k)
        if only and k not in only or not os.path.exists(f): continue
        for rank in ([0] if not k.startswith(("castle_", "seat_")) else [1, 2, 3, 4]): jobs.append((k, f, cells, front, R+"/game/assets/upgrades/%s.glb" % k, rank, at.get(k, [])))          # what grows has places of its own at every rank
    out, bare = [], []
    with multiprocessing.Pool(4) as pool:
        for (k, _, cells, *_, rank, _), (W, G) in zip(jobs, pool.imap(one, jobs)):
            n = k+("_%d" % rank if rank else ""); say = lambda l: ", ".join("[%.2f, %.2f, %.2f, %.2f, %.2f%s]" % (*s[1], *s[2], ", 1" if len(s) > 3 and s[3] else "") for s in l); out.append('	"%s": {"W": [%s], "G": [%s]}' % (n, say(W), say(G))); print(n, len(cells), "hexagons: walls", len(W), "ground", len(G), flush=True)
            if len(W)+len(G) < 2: bare.append(n)
    if only:          # only their lines are new
        f = R+"/game/scripts/sconces.gd"; L = open(f, encoding="utf8").read().split("\n"); new = {l.split('"')[1]: l for l in out}
        for i, l in enumerate(L):
            if l.startswith('\t"') and l.split('"')[1] in new: L[i] = new.pop(l.split('"')[1])+("," if l.endswith(",") else "")
        open(f, "w", encoding="utf8", newline="\n").write("\n".join(L)); assert not new, "no line yet, run it for all: "+", ".join(new)
    else: open(R+"/game/scripts/sconces.gd", "w", encoding="utf8", newline="\n").write("class_name Sconces\n## Made by art/sconces.py, do not edit by hand: where torches find a wall (W) or room on the ground (G) on each tower, castle and workplace, in the model's own measure at turn 0: [x, y, z, the way they look (x, z), and 1 for what stands on the building and not on its paving], the best first.\nconst AT := {\n"+",\n".join(out)+"}\n")
    print("OK", len(out), "FEW PLACES:", bare)
if __name__ == "__main__": main()
