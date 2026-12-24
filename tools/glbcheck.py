"""python tools/glbcheck.py <folder>: which meshes in each .glb lack vertex colours, plus clips and triangles."""
import json, struct, sys, glob, os
for f in sorted(glob.glob(os.path.join(sys.argv[1], "**", "*.glb"), recursive=True)):
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20+n]); bad = tot = tri = 0
    for m in j.get("meshes", []):
        for p in m["primitives"]:
            tot += 1; mat = j["materials"][p["material"]]["name"] if "material" in p else ""; tri += j["accessors"][p["indices"]]["count"]//3
            if "COLOR_0" not in p["attributes"] and not mat.startswith("glow"): bad += 1
    print("%-22s no colour %d/%d  tris %d  clips %s" % (os.path.basename(f), bad, tot, tri, [a["name"] for a in j.get("animations", [])]))
