"""Cuts a painted figure out of its flat green ground (Gemini paints it so): python art/cut.py in.jpg out.png [size] [x0,y0,x1,y1]      the box in parts of the picture, before the size
How far a point leans to green says how much of the ground shines through it, so hair, glow and glass stay soft; what is left of the green is taken out of the colour.
Green things (goblin, orc, grass) are painted on flat magenta instead: it sees by itself which ground a picture has, and then does the same with red and blue in the place of green.
That takes every purple, violet and pink out of the figure as well, also where it is solid: things with such colours (the lich, the troll) must be painted on green, never on magenta.
The word magenta at the end asks for the finer way for grass and buildings (used for the cards): python art/cut.py in.jpg out.png [size] [box] magenta. It leaves violet parts alone and gives the rim the colour of the paint inside."""
import sys, numpy as np
from PIL import Image, ImageFilter
from collections import deque
def magenta(p):
    """The same for a flat magenta ground. Purple cloth, violet crystals and stone in shadow must stay as they are, so only the few points beside the ground itself become soft or lose their magenta; and the outermost ones take the colour of the solid paint inside, or a pink line would run round the figure."""
    a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32); g0 = np.median(np.concatenate([a[:40].reshape(-1, 3), a[:60, :12].reshape(-1, 3)]), 0); lean = np.minimum(a[..., 0], a[..., 2])-a[..., 1]; full = min(g0[0], g0[2])-g0[1]; soft = lambda q, f: np.asarray(Image.fromarray((np.clip(q, 0, 1)*255).astype("uint8")).filter(f)).astype(np.float32)/255
    ground = (lean/full > .86) & (np.abs(a-g0).max(-1) < 60); near = soft(ground | (lean/full > .58), ImageFilter.MaxFilter(13)) > .5; al = np.where(near, 1-np.clip((lean/full-.10)/.62, 0, 1), 1.0); al = np.where(ground, 0, np.where(al > .97, 1, np.where(al < .06, 0, al)))          # .62, not .80: the edge comes in by about a point; .58: slits so narrow that the ground in them is never pure
    solid = 1-soft(al < .995, ImageFilter.MaxFilter(7)); w = solid[..., None]; c = a*w
    for r in (2, 3, 5):          # the colours of the solid paint, spread outwards
        k = soft(solid, ImageFilter.BoxBlur(r)); q = np.dstack([np.asarray(Image.fromarray(np.clip(c[..., m], 0, 255).astype("uint8")).filter(ImageFilter.BoxBlur(r))).astype(np.float32) for m in range(3)]); new = (solid < .5) & (k > .02); c[new] = (q/np.maximum(k, .02)[..., None])[new]; solid = np.where(new, 1, solid)
    k = np.maximum(al, .02)[..., None]; own = (a-(1-k)*g0)/k; thin = (solid < .5) & (al > 0); c = np.where(thin[..., None], np.minimum(own, own[..., 1:2]+60), c)          # hairs too thin to have a solid inside keep their own colour, without the ground
    return Image.fromarray(np.dstack([np.clip(c, 0, 255), al*255]).astype("uint8"), "RGBA")
def cut(p, size=0, box=None, ground="green"):
    i = Image.open(p).convert("RGB")
    a = np.asarray(i).astype(np.float32); g0 = np.median(np.concatenate([a[:40].reshape(-1, 3), a[:, :12].reshape(-1, 3)]), 0)          # the ground as it was really painted
    if min(g0[0], g0[2])-g0[1] > 60: pink = True; lean = np.minimum(a[..., 0], a[..., 2])-a[..., 1]; full = min(g0[0], g0[2])-g0[1]          # magenta ground
    else: pink = False; lean = a[..., 1]-np.maximum(a[..., 0], a[..., 2]); full = g0[1]-max(g0[0], g0[2])
    al = 1-np.clip((lean/full-.03)/.90, 0, 1)
    al = np.where(al > .97, 1, np.where(al < .04, 0, al)); k = al[..., None]; c = np.where(k > .02, (a-(1-k)*g0)/np.maximum(k, .02), 0)
    if pink: over = np.maximum(np.minimum(c[..., 0], c[..., 2])-c[..., 1], 0); c[..., 0] -= over; c[..., 2] -= over
    else: c[..., 1] = np.minimum(c[..., 1], np.maximum(c[..., 0], c[..., 2]))
    o = np.dstack([np.clip(c, 0, 255), al*255]).astype("uint8"); o = Image.fromarray(o, "RGBA")
    if ground == "magenta": o = magenta(p)
    if box: w, h = o.size; o = o.crop([round(v*s) for v, s in zip(box, (w, h, w, h))])
    if size:          # shrink with the alpha multiplied in, or dark edges appear
        f = np.asarray(o).astype(np.float32)/255; f[..., :3] *= f[..., 3:]; s = (size, round(size*o.height/o.width)); q = np.dstack([np.asarray(Image.fromarray(f[..., j]).resize(s, Image.LANCZOS)) for j in range(4)]); q = np.clip(q, 0, 1); q[..., :3] = np.where(q[..., 3:] > .002, q[..., :3]/np.maximum(q[..., 3:], .002), 0); o = Image.fromarray((np.clip(q, 0, 1)*255+.5).astype("uint8"), "RGBA")
    return o
if __name__ == "__main__":
    ground = "magenta" if sys.argv[-1] == "magenta" else "green"; sys.argv = [v for v in sys.argv if v != "magenta"]
    cut(sys.argv[1], int(sys.argv[3]) if len(sys.argv) > 3 else 0, [float(v) for v in sys.argv[4].split(",")] if len(sys.argv) > 4 else None, ground).save(sys.argv[2])
