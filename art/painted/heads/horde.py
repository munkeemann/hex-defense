"""The painted faces of the horde (harpy to skeleton, Gemini, prompts/) to head_*.png and crest_*.png:   python art/painted/heads/horde.py   then   python art/ui.py --bake --only=foe_harpy,...
Of each: side of the painting in the 320 picture, the point (u,v) of it that comes to (x,y), and v below which nothing may stand over the frame. The sneak is our painted goblin under a blue-grey cap: Gemini would not paint him."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); PAINT = os.path.dirname(HERE); sys.path.insert(0, os.path.dirname(PAINT)); import cut, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
P = dict(harpy=(215, .57, .52, 160, 165, .52), wyvern=(212, .60, .42, 160, 160, .50), shade=(235, .55, .42, 160, 165, .30), ironclad=(190, .56, .52, 160, 165, .55), juggernaut=(212, .52, .60, 160, 172, .42),
    shaman=(296, .49, .60, 160, 172, .60), necromancer=(290, .50, .46, 160, 165, .40), skeleton=(215, .55, .46, 160, 165, .42), sneak=(296, .57, .60, 165, 175, .62),
    champion=(222, .52, .50, 160, 160, .66), newtling=(250, .58, .52, 160, 166, .62), orc_raft=(236, .50, .62, 160, 172, .42), river_troll=(226, .56, .52, 160, 166, .60))
KEEP = dict(orc_raft=[[(.18, .08), (.46, .06), (.47, .01), (.52, .01), (.52, .06), (.75, .06), (.75, .11), (.77, .16), (.80, .41), (.64, .45), (.29, .47), (.27, .35), (.29, .23), (.23, .13), (.18, .13)], [(.17, .42), (.29, .44), (.64, .43), (.80, .40), (.84, .47), (.72, .79), (.68, .84), (.33, .84), (.29, .79), (.14, .48)]])          # what stays: Gemini would not leave out the frame of the picture it was given
def sneak(i):          # brown leather becomes blue-grey cloth, the face lies in its shade
    a = np.asarray(i).astype(np.float32).copy(); c = a[..., :3]; r, g, b = c[..., 0], c[..., 1], c[..., 2]; H, W = r.shape; m = Image.new("L", (W, H)); d = ImageDraw.Draw(m); box = lambda q: d.polygon([(u*W, v*H) for u, v in q], fill=255)
    box([(.36, .22), (.74, .22), (.76, .52), (.62, .54), (.34, .52)]); box([(.25, .72), (.60, .72), (.80, .84), (.80, 1), (.20, 1)]); k = np.asarray(m.filter(ImageFilter.GaussianBlur(6))).astype(np.float32)/255; w = (k*np.clip((r-g-4)/16, 0, 1))[..., None]; l = c.mean(2, keepdims=True)
    a[..., :3] = np.clip(c*(1-w)+l*np.array([.80, 1.0, 1.42])*1.12*w, 0, 255); return Image.fromarray(a.astype("uint8"), "RGBA")
TIPS = dict(juggernaut=[[(-.01, -.01), (.085, -.01), (.045, .10), (.012, .20), (-.01, .30)], [(.085, -.01), (.30, -.01), (.30, .10), (.155, .13)], [(1.01, -.01), (.915, -.01), (.955, .10), (.988, .20), (1.01, .30)], [(.915, -.01), (.70, -.01), (.70, .10), (.845, .13)]],
    wyvern=[[(.035, -.01), (.175, -.01), (.175, .11)], [(.195, -.01), (.34, -.01), (.34, .10), (.30, .11)]])          # horns the painting cuts off flat end in a point
for n, (S, u, v, x, y, low) in P.items():
    if sys.argv[1:] and n not in sys.argv[1:]: continue
    i = cut.cut(os.path.join(HERE, ("goblin2" if n == "sneak" else n)+".jpg"), S*2)
    if n == "sneak": i = sneak(i)
    if n in KEEP:
        t = Image.new("L", (i.width*4, i.height*4), 0); d = ImageDraw.Draw(t); [d.polygon([(a*t.width, b*t.height) for a, b in q], fill=255) for q in KEEP[n]]; i.putalpha(ImageChops.multiply(i.getchannel("A"), t.resize(i.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8))))
    if n in TIPS:
        t = Image.new("L", (i.width*4, i.height*4), 255); d = ImageDraw.Draw(t); [d.polygon([(a*t.width, b*t.height) for a, b in q], fill=0) for q in TIPS[n]]; i.putalpha(ImageChops.multiply(i.getchannel("A"), t.resize(i.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8))))
    big = Image.new("RGBA", (1600, 1600)); at = (480+round(x*2-u*i.width), 480+round(y*2-v*i.height)); big.alpha_composite(i, at); o = big.crop((480, 480, 1120, 1120)); o.save(os.path.join(PAINT, f"head_{n}.png"))
    m = Image.new("L", o.size); ImageDraw.Draw(m).rectangle((0, 0, 640, at[1]-480+low*i.height), fill=255); q = o.copy(); q.putalpha(ImageChops.multiply(o.getchannel("A"), m.filter(ImageFilter.GaussianBlur(3)))); q.save(os.path.join(PAINT, f"crest_{n}.png"))
