"""How much of the picture do the panels hide, and how many are there? python tools/cover.py out/run1_day9 ...      (two pictures each, name_black.png and name_white.png, made by tools/shot.sh with MORE="--alone")
A dot counts as hidden from an opacity of 0.4 on. What touches is one panel; what is smaller than 0.04% of the picture (an arrow, a small sign) counts for the share, not as a panel."""
import sys
import numpy as np
from PIL import Image
def pieces(on):
    """The connected pieces of a picture of yes and no: [dots, left, right, top, bottom], the largest first."""
    on = on.copy(); high, wide = on.shape; out = []
    for y0, x0 in zip(*np.nonzero(on)):
        if not on[y0, x0]: continue
        on[y0, x0] = False; todo = [(y0, x0)]; n = 0; a, b, c, d = x0, y0, x0, y0
        while todo:
            y, x = todo.pop(); n += 1; a, b, c, d = min(a, x), min(b, y), max(c, x), max(d, y)
            for v, u in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= v < high and 0 <= u < wide and on[v, u]: on[v, u] = False; todo.append((v, u))
        out.append([n, a, c, b, d])
    return sorted(out, reverse=True)
for name in sys.argv[1:]:
    b, w = (np.asarray(Image.open("%s_%s.png" % (name, k)).convert("RGB"), dtype=float) for k in ("black", "white"))
    ground = w.max(axis=(0, 1)) - b.min(axis=(0, 1)); solid = 1 - ((w - b) / ground).mean(axis=2) >= 0.4; half = solid[::2, ::2]
    l = [p for p in pieces(half) if p[0] > half.size * 0.0004]; print("%s: hides %.1f%% of the picture, %d panels" % (name, solid.mean() * 100, len(l)))
    for n, *r in l: print("      %4.1f%%   x %4d to %4d, y %4d to %4d" % ((n / half.size * 100,) + tuple(q * 2 for q in r)))
