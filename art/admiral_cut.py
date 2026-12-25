"""Cuts head and shoulders of the Tide Admiral out of the owner's painting (concept/round8/blue_4.jpg, not in the repository) into art/painted/bust_admiral.png (1024 square); art/admiral_ui.py makes his portrait of it.
   python art/admiral_cut.py <painting.jpg>
The outline is drawn by hand (coordinates of the piece from 560, 460 on at double size); where the edge of the painting is sharp it is pulled onto it.
The large pictures arrival_, victory_ and defeat_admiral.jpg are paintings of their own (tools/make_image.py): the Marshal's painting for the land, blue_4.jpg for him, a render of castle_admiral.glb for his castle; the right side of the defeat is the Marshal's again, so that words can be read there."""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); L = Image.LANCZOS; im = Image.open(sys.argv[1]).convert("RGB").crop((560, 460, 1340, 1240)).resize((1560, 1560), L)
HIM = [(740,116),(775,113),(805,124),(828,148),(870,145),(888,156),(898,184),(925,212),(944,250),(966,218),(994,197),(993,235),(992,270),(996,294),(984,325),(977,372),(1020,394),(1065,428),(1098,464),(1110,496),(1135,487),(1160,506),(1184,497),(1200,528),(1228,540),(1246,558),(1276,543),(1330,533),(1385,546),(1412,580),(1410,608),(1399,634),(1392,594),(1372,577),(1335,580),(1300,602),(1268,640),(1290,660),(1312,698),(1310,718),(1332,745),(1328,762),(1356,800),(1332,808),(1360,865),(1390,908),(1425,950),(1450,1010),(1470,1050),(1486,1110),(1486,1200),(1560,1560),(0,1560),(8,1165),(72,1130),(70,1060),(98,1015),(122,985),(130,950),(122,945),(140,905),(106,906),(128,868),(120,840),(150,798),(143,790),(178,742),(160,715),(153,690),(175,658),(210,636),(243,622),(243,575),(258,550),(286,540),(318,560),(330,560),(334,540),(355,533),(380,546),(388,530),(440,515),(446,490),(480,430),(496,398),(520,374),(552,358),(528,336),(538,298),(515,258),(483,217),(520,232),(565,250),(604,262),(603,215),(645,190),(655,160),(690,152),(725,140)]
m = Image.new("L", (1560, 1560), 0); ImageDraw.Draw(m).polygon(HIM, fill=255); a = np.asarray(im).astype(np.float32); inner = np.asarray(m.filter(ImageFilter.MinFilter(15))) > 0; outer = np.asarray(m.filter(ImageFilter.MaxFilter(15))) > 0
# between a little inside and a little outside of the hand's line each dot goes to the side whose colour near by it is closer to
def soft(x, r):
    for ax in (0, 1, 0, 1): p = np.concatenate([np.repeat(x.take([0], ax), r+1, ax), x, np.repeat(x.take([-1], ax), r, ax)], ax).cumsum(ax, dtype=np.float64); n = x.shape[ax]; x = ((p.take(range(2*r+1, 2*r+1+n), ax)-p.take(range(n), ax))/(2*r+1)).astype(np.float32)
    return x
def near(where, r=14):
    w = where.astype(np.float32); f = lambda x: soft(x, r); q = f(w)+1e-5; return np.stack([f(a[..., k]*w)/q for k in range(3)], -1)
di, do = (((a-near(x))**2).sum(-1)**.5 for x in (inner, ~outer)); hand = np.asarray(m.filter(ImageFilter.GaussianBlur(4))).astype(np.float32)/255; own = np.clip((do-di)/60, -1, 1)*.35+hand
al = np.where(inner, 1, np.where(outer, np.clip((own-.42)/.16, 0, 1), 0)); al = Image.fromarray((al*255).astype("uint8")).filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.3))
core = np.asarray(al.filter(ImageFilter.MinFilter(5))) > 250; k = (np.asarray(al).astype(np.float32)/255)[..., None]; k = np.where(core[..., None], 1, np.clip((k-.5)*1.2, 0, 1)); c = a*k+near(core, 4)*(1-k)          # the meadow in the last dots of the edge is replaced by his own colour
o = Image.fromarray(np.dstack([np.clip(c, 0, 255), np.asarray(al).astype(np.float32)]).astype("uint8"), "RGBA"); x, y, s = 215, 20, 1100
os.makedirs(os.path.join(HERE, "painted"), exist_ok=True); o.crop((x, y, x+s, y+s)).resize((1024, 1024), L).save(os.path.join(HERE, "painted", "bust_admiral.png")); print("OK bust_admiral")
