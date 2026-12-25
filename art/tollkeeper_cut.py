"""Cuts the Toll Keeper out of the owner's painting (concept/round8/black_1_gargoyle.jpg, not in the repository) into art/painted/hero_tollkeeper.png (1000 square) and bust_tollkeeper.png (1024 square).
   python art/tollkeeper_cut.py <painting.jpg>
She is dark and the evening behind her is light: inside a rough outline drawn by hand everything lighter than the ink line is flooded away from the outside."""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "painted"); L = Image.LANCZOS
im = Image.open(sys.argv[1]).convert("RGB"); W, H = im.size
def flood(open_, seeds):
    """everything that can be reached from the seeds over open ground"""
    m = Image.fromarray(np.where(open_, 255, 0).astype("uint8"), "L").copy()
    for s in seeds:
        if m.getpixel(s) == 255: ImageDraw.floodfill(m, s, 128)
    return np.asarray(m) == 128
# where the picture changes quickly there is a painted edge; the hills behind her are soft
a = np.asarray(im.filter(ImageFilter.GaussianBlur(1.0))).astype(np.float32); g = np.zeros((H, W), np.float32)
for d in (1, 2):
    for ax in (0, 1): q = np.abs(np.roll(a, -d, ax)-np.roll(a, d, ax)).max(2)/d; g = np.maximum(g, q)
g[:3] = g[-3:] = 0; g[:, :3] = g[:, -3:] = 0
# what is certainly she, he, the staff and the lantern, traced by hand a little inside the line (coordinates of the picture at half its size)
HER = [(345,205),(400,166),(440,150),(480,145),(518,150),(550,166),(562,190),(585,218),(572,215),(583,250),(598,283),(608,314),(625,335),(633,352),(622,376),(680,410),(712,440),(705,446),(738,468),(722,474),(765,512),(745,522),(772,566),(760,568),(778,628),(772,640),(779,656),(788,650),(792,610),(782,560),(765,550),(738,545),(775,535),(830,556),(890,600),(896,605),(896,840),(883,885),(868,850),(858,806),(842,812),(840,832),(843,846),(869,905),(850,880),(836,850),(820,900),(820,950),(850,950),(875,985),(880,1100),(870,1185),(480,1190),(290,1190),(275,1125),(285,1100),(295,1000),(275,930),(262,868),(248,905),(250,790),(233,800),(245,725),
    (228,690),(216,650),(212,592),(228,580),(255,612),(285,630),(274,606),(290,583),(275,580),(290,550),(305,520),(288,514),(300,505),(318,480),(335,456),(352,446),(336,432),(327,408),(333,390),(333,343),(312,345),(296,352),(300,330),(318,290),(335,275),(338,235)]
STAFF = [(80,82),(74,95),(77,118),(92,132),(108,133),(135,120),(163,105),(180,133),(200,185),(198,242),(190,291),(176,346),(157,386),(167,420),(171,485),(197,485),(193,440),(188,390),(193,340),(207,290),(215,250),(227,207),(230,180),(215,152),(196,122),(183,84),(170,71),(157,71),(122,110),(100,122),(87,110),(83,95)]
FOOT = [(182,575),(190,665),(194,710),(191,800),(177,900),(184,1000),(189,1198),(214,1198),(210,1000),(205,880),(212,740),(220,710),(212,665),(204,570)]; FIST = [(148,500),(170,490),(200,496),(215,492),(227,498),(228,530),(222,565),(205,572),(180,570),(150,552),(144,530)]; LAMP = [(45,218),(97,174),(110,174),(161,215),(157,226),(142,332),(146,338),(137,350),(113,370),(106,396),(98,370),(76,350),(64,340),(67,332),(52,226)]
two = lambda P: [(x*2, y*2) for x, y in P]
sure = Image.new("L", (W, H), 0); d = ImageDraw.Draw(sure)
for P in (HER, STAFF, FOOT, FIST, LAMP): d.polygon(two(P), fill=255)
# his far wing runs out of the picture: it gets an edge of its own, lit from behind like the rest
EDGE = [(850,562),(868,582),(880,612),(887,660),(888,730),(886,800),(885,850),(884,900)]; im = im.copy(); lit = Image.new("L", (W, H), 0); ImageDraw.Draw(lit).line(two(EDGE), fill=255, width=13, joint="curve"); im.paste((52,140,164), (0, 0), lit.filter(ImageFilter.GaussianBlur(1.6)).point(lambda v: int(v*.85))); ink = Image.new("L", (W, H), 0); ImageDraw.Draw(ink).line([(x-14, y) for x, y in two(EDGE)], fill=255, width=7, joint="curve"); im.paste((30,31,44), (0, 0), ink.filter(ImageFilter.GaussianBlur(2)).point(lambda v: int(v*.7)))
ImageDraw.Draw(sure).polygon(two(EDGE+[(900,900),(900,562)]), fill=0)
s = np.asarray(sure) > 0; bg = flood((g < 14) & ~s, [(20,20),(1700,20),(20,2000),(1700,900),(300,600),(20,1200),(500,1500),(520,900),(480,1000),(230,330),(200,292),(420,1700),(1568,1190),(1572,1150),(1780,1900),(1715,1735),(1706,1690)]); bg |= np.asarray(sure) < 0
beyond = Image.new("L", (W, H), 0); ImageDraw.Draw(beyond).polygon(two(EDGE+[(900,900),(900,562)]), fill=255); bg |= np.asarray(beyond) > 0
fig = flood(~bg, [(900,900),(400,1700),(330,1100),(400,330),(200,500),(210,740),(1700,1300)])          # what hangs together with her; specks in the grass go
m = Image.fromarray(np.where(fig, 255, 0).astype("uint8"), "L").filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.1))
# the evening light in the last dots of the edge is replaced by her own colour from further in
core = np.asarray(m.filter(ImageFilter.MinFilter(5))).astype(np.float32)/255*(np.asarray(m) > 250); c = np.asarray(im).astype(np.float32); blur = lambda x: np.asarray(Image.fromarray(np.clip(x, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)
w = blur(core*255)/255; near = np.stack([blur(c[..., k]*core)/np.maximum(w, .02) for k in range(3)], -1); k = np.clip((np.asarray(m.filter(ImageFilter.GaussianBlur(1.5))).astype(np.float32)/255-.35)/.6, 0, 1)[..., None]; k = np.where(w[..., None] > .03, k, 1); c = c*k+near*(1-k)
out = Image.fromarray(np.dstack([np.clip(c, 0, 255), np.asarray(m).astype(np.float32)]).astype("uint8"), "RGBA")
def part(box, size, name, clear=None):
    i = out.copy()
    if clear: i.paste((0, 0, 0, 0), clear)
    i.crop(box).resize((size, size), L).save(os.path.join(OUT, name), optimize=True); print("OK", name)
part((60, 112, 1790, 1842), 1000, "hero_tollkeeper.png"); part((392, 158, 1442, 1208), 1024, "bust_tollkeeper.png", (0, 0, 490, H))
if "--whole" in sys.argv: out.save(os.path.join(HERE, "..", "out", "whole_tollkeeper.png"))          # for art/tollkeeper_ends.py
