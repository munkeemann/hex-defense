"""Packs the project as it lies there into one .pck, without Godot: a second instead of an export that has to wait for its turn. For pictures in Linux only (scripts stay text). Import new pictures, models and sounds before.
python tools/pack.py out/hits.pck"""
import os, struct, sys, hashlib
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game"); skip = (".godot/editor", ".godot/exported", ".godot/shader_cache", "native"); files = []
for d, _, names in os.walk(root):
    r = os.path.relpath(d, root).replace("\\", "/"); r = "" if r == "." else r + "/"
    if r.startswith(skip): continue
    files += [(r + n, os.path.join(d, n)) for n in names if not n.endswith((".glb", ".blend", ".tmp", ".md5")) or n.endswith(".import")]
pad = lambda n, k: (-n) % k
with open(sys.argv[1], "wb") as f:
    f.write(b"\0" * 112); table = []
    for name, path in sorted(files):
        b = open(path, "rb").read(); table.append((name.encode(), f.tell() - 112, len(b), hashlib.md5(b).digest())); f.write(b + b"\0" * pad(len(b), 16))
    at = f.tell(); f.write(struct.pack("<I", len(table)))
    for n, o, s, m in table: k = pad(len(n), 4); f.write(struct.pack("<I", len(n) + k) + n + b"\0" * k + struct.pack("<QQ", o, s) + m + struct.pack("<I", 0))
    f.seek(0); f.write(struct.pack("<6I2Q", 0x43504447, 4, 4, 7, 1, 2, 112, at))
print(len(table), "files,", os.path.getsize(sys.argv[1]) // 1000000, "MB")
