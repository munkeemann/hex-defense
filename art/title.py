"""The pictures of the title (game/scripts/front.gd).
    python art/title.py words      the name of the game, cut into warm stone like the letters of art/steam.py but without a field behind them: game/assets/ui/title_words.png (a minute)
    python art/title.py flag       the flag over a land with a kept run: flag_pole.png, flag_cloth.png
    python art/title.py lands      the three levels as pieces of land, out of  tools/choose.sh faces 1600x900 --faces=stone_kings,golden_oak,three_kings_meet: game/assets/ui/level_*.png"""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import steam
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE); DST = "game/assets/ui/"
WARM = [(0, (70, 38, 30)), (.25, (122, 76, 54)), (.5, (186, 132, 92)), (.72, (226, 184, 134)), (.88, (250, 224, 178)), (1, (255, 246, 220))]
IMPORT = '[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\ncompress/mode=0\nmipmaps/generate=true\nprocess/fix_alpha_border=true\ndetect_3d/compress_to=0\n'
def save(i, n):
    i.save(DST+n+".png", optimize=True)
    if not os.path.exists(DST+n+".png.import"): open(DST+n+".png.import", "w", newline="\n").write(IMPORT)
    print(n, i.size)
def words(text="HEX DEFENSE", cap=150, S=3):
    f = ImageFont.truetype("game/assets/fonts/Alegreya.ttf", 1000); f.set_variation_by_axes([800]); px = round(1000*cap*S/-f.getbbox("H", anchor="ls")[1]); f = ImageFont.truetype("game/assets/fonts/Alegreya.ttf", px); f.set_variation_by_axes([800])
    sp = cap*S*.085; x = 0; at = []
    for i, c in enumerate(text):
        if i: x += f.getlength(text[i-1:i+1])-f.getlength(text[i])+sp
        at.append((c, x))
    pad = int(cap*S*.2); W = int(x+f.getlength(text[-1]))+2*pad; H = cap*S+2*pad; m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    for c, q in at: d.text((pad+q, pad+cap*S), c, 255, f, anchor="ls")
    m = np.asarray(m) > 127; u = cap*S/100.0; inn = steam.far(m, int(17*u)); ys = np.arange(H)[:, None]; own = np.clip(1-(ys-pad)/(cap*S), 0, 1)
    rnd = np.random.default_rng(7); grain = sum(steam.fblur(rnd.normal(size=(H, W)), r*u)*r*k for r, k in ((.5, 1.1), (1.6, 2.2), (6, 3.0)))*u          # the stone is not quite even
    flat = np.minimum(inn, 5.2*u); h = steam.fblur(flat, max(1, .5*u))+grain*.05*np.clip(inn/(5*u), 0, 1)          # a broad face with a cut edge, as a mason leaves it
    g = steam.lit(h, .95); t = .08+.66*np.clip(g, 0, 1)+.24*(own-.4)+np.clip(grain, -2, 2)*.018
    face = steam.ramp(t, WARM); rim = np.clip(1.4-inn/(1.0*u), 0, 1)[..., None]; bright = (steam.lit(steam.fblur(np.minimum(inn, 3*u), 1), .95) > .6)[..., None]; face = np.where(bright, face*(1-.6*rim)+np.array((255, 246, 214))*.6*rim, face*(1-.5*rim)+np.array((60, 28, 22))*.5*rim)
    a = Image.fromarray((np.clip(m, 0, 1)*255).astype("uint8")); o = Image.fromarray(np.dstack([np.clip(face, 0, 255), np.asarray(a)]).astype("uint8"), "RGBA")
    dark = np.clip(steam.far(~m, int(3*u))*-1/(1.0*u)+2.0, 0, 1); line = Image.new("RGBA", o.size, (58, 28, 26, 0)); line.putalpha(Image.fromarray((dark*225).astype("uint8")))          # a thin dark line, and a soft shadow that lets them stand off the bright sky
    fall = Image.new("L", o.size, 0); fall.paste(a, (0, int(3.2*u))); fall = fall.filter(ImageFilter.GaussianBlur(3.4*u)).point(lambda v: int(v*.6)); base = Image.new("RGBA", o.size, (84, 36, 34, 0)); base.putalpha(fall)
    base.alpha_composite(line); base.alpha_composite(o); save(steam.small(base, (W//S, H//S)), "title_words")
def lands():
    for src, n, flat in (("stone_kings", "first", 1), ("the_golden_oak", "grow", 1), ("three_kings_meet", "roads3", 1.55)):          # the widest land is seen from higher up, so that it fills as much room as the others
        b, w = (np.asarray(Image.open("out/"+p+src+".png").convert("RGB")).astype(np.float32) for p in ("face_", "faceW_")); a = np.clip(1-(w-b).mean(2)/max((w-b)[0, 0].mean(), 1), 0, 1)
        i = Image.fromarray(np.dstack([np.clip(b/np.maximum(a, .02)[..., None], 0, 255), a*255]).astype("uint8"), "RGBA"); i = i.crop(i.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()); i = i.resize((i.width, round(i.height*flat)), Image.LANCZOS); k = min(590/i.width, 400/i.height); i = i.resize((round(i.width*k), round(i.height*k)), Image.LANCZOS)
        q = np.asarray(i).astype(np.float32); c = q[..., :3]/255; grey = c.mean(2, keepdims=True); c = np.clip(grey+(c-grey)*1.28, 0, 1); c = np.clip((c-.5)*1.10+.5, 0, 1); H, W = grey.shape[:2]          # full colours, and the low sun from the upper right
        t = np.clip(np.linspace(0, 1, W)[None, :]*.6+np.linspace(1, 0, H)[:, None]*.4, 0, 1)[..., None]; c = np.clip(c*(np.array((.84, .84, 1.0))*(1-t)+np.array((1.26, 1.09, .86))*t), 0, 1)
        i = Image.fromarray(np.dstack([c*255, q[..., 3]]).astype("uint8"), "RGBA"); o = Image.new("RGBA", (600, 420), 0); o.alpha_composite(i, ((600-i.width)//2, 410-i.height)); save(o, "level_"+n)
def flag(S=6):
    """The sign of a kept run: a pole, and its cloth in white, which the game tints with the colour of whoever leads there."""
    W, H = 84*S, 104*S; p = Image.new("RGBA", (W, H), 0); d = ImageDraw.Draw(p); d.rectangle((13*S, 10*S, 19*S, 102*S), (58, 32, 30, 255)); d.rectangle((14.4*S, 11*S, 17.6*S, 101*S), (196, 150, 98, 255)); d.ellipse((9*S, 2*S, 23*S, 16*S), (58, 32, 30, 255)); d.ellipse((11*S, 4*S, 21*S, 14*S), (246, 200, 104, 255)); save(steam.small(p, (84, 104)), "flag_pole")
    c = Image.new("L", (W, H), 0); xs = np.linspace(18, 78, 60); wave = lambda x: 3.2*np.sin((x-18)/60*2*np.pi)
    ImageDraw.Draw(c).polygon([(x*S, (17+wave(x))*S) for x in xs]+[(62*S, (33+wave(62))*S)]+[(x*S, (50+wave(x))*S) for x in xs[::-1]], 255); inner = c.filter(ImageFilter.MinFilter(2*S+1)); shade = (205+50*np.cos((np.arange(W)/S-18)/60*2*np.pi))[None, :].repeat(H, 0)
    v = np.where(np.asarray(inner) > 127, shade, 80); o = Image.fromarray(np.dstack([v, v, v, np.asarray(c)]).astype("uint8"), "RGBA"); save(steam.small(o, (84, 104)), "flag_cloth")
if __name__ == "__main__":
    for k in sys.argv[1:]: {"words": words, "lands": lands, "flag": flag}[k]()
