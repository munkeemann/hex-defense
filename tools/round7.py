"""Concept art round 7: the growing valley. Paintings over the exact block pictures of tools/growdraw.py, in the mood the owner picked (round5/vale_dusk).
python tools/round7.py blocks [name ...]     the block pictures and close-ups they need -> concept/round7/ref (processor only, about 25 s each)
python tools/round7.py name[@2] ... [--force]     paint (about 14 cents each); @2 = a second try beside the first; --dry only writes the prompts
Paint grow_20 first and look at it: grow_8, grow_3 and grow_0 take it as their picture 2."""
import sys, os, math, subprocess
from concurrent.futures import ThreadPoolExecutor
H = os.path.dirname(os.path.abspath(__file__)); C = next((p for p in (os.path.join(H, "..", "concept"), os.path.join(H, "..", "..", "..", "hex-defense", "concept")) if os.path.isdir(p)), os.path.join(H, "..", "concept"))
OUT = os.path.abspath(os.path.join(C, "round7")); REF = os.path.join(OUT, "ref"); os.makedirs(REF, exist_ok=True)

# ==================== block pictures ====================
GROW = (0, 3, 8, 20); RUNS = {"run_a": (37, 9, "fan"), "run_b": (10, 8, "never fork"), "run_c": (3, 6, "fan"), "run_d": (16, 7, "right")}
CROPS = {"near_castle": ("round6/blend_oak", (560, 960, 1860, 1536)), "near_wall": ("round6/nature", (0, 330, 1150, 980)), "near_snow": ("round5/vale_dusk", (1780, 0, 2752, 640)), "near_river": ("round6/blend_oak", (830, 560, 1960, 1200)), "near_falls": ("round6/nature", (1760, 300, 2500, 820))}
def blocks(names):
    import types, numpy as np
    from PIL import Image
    src = open(os.path.join(H, "growdraw.py"), encoding="utf-8").read()          # the same renderer, with the sun lower (it stands on the end of the land), far mountains that rise out of the mist where the land ends (they hung in the air with a cut edge) and a dark backdrop for the sheet
    for a, b in (("math.cos(.085)", "math.cos(-.035)"), ("math.sin(.085)", "math.sin(-.035)"), ("(sh[0], .085, sh[1])", "(sh[0], -.035, sh[1])"), ("rgb(238, 226, 222) * np.ones", "rgb(62, 78, 100) * np.ones"), ("cc = cc * (1 - hzf) + FOG[k] * hzf", "cc = cc * (1 - hzf) + col * hzf"), ("for lay, (hh, cc, sn, seed, fr) in enumerate", "e = e + .13\n        for lay, (hh, cc, sn, seed, fr) in enumerate")): assert a in src, a; src = src.replace(a, b)
    D = types.ModuleType("growdraw7"); D.__file__ = os.path.join(H, "growdraw.py"); exec(compile(src, "growdraw.py", "exec"), D.__dict__); D.OUT = REF; SIZE, SS = ((800, 450), 1.0) if os.environ.get("SMALL") else ((1600, 900), 1.5)
    def camera(run, n):          # as in growdraw.hero
        q = min(1, n / 20) ** .8; t = D.trunk(run); x, z = D.FX[run.castle] * .4 + 6.0 * run.m, 45 + 7 * q; y = 18.5 + 11 * q; s = D.aim(t, x, z, 80 + 50 * q) * .75 + np.array((0, -.25)); s = np.array((np.clip(s[0], -.24, .24), -1.0)); s /= np.linalg.norm(s); p = math.radians(13.6 + 3.4 * q); return (x, y, z), (x + s[0] * 50, y - 50 * math.tan(p), z + s[1] * 50), 44 + 2 * q, D.aim(t, x, z, 105 + 50 * q)
    for n in names:
        if n.startswith("grow_"):          # one run, one camera, and towers that stay where they were built
            k = int(n[5:]); last = D.upto(7, 20, "fan"); road = {v for p in last.roads().values() for v in p}; T = {}; r = None; some = D.some_towers
            for i in GROW[:GROW.index(k) + 1]:
                r = D.upto(7, i, "fan")
                for v, s in some(r, 3 + i).items():
                    if len(T) < 3 + i and v not in road and all((D.FX[v] - D.FX[w]) ** 2 + (D.FZ[v] - D.FZ[w]) ** 2 > 60 for w in T): T[v] = s
            L, st, e, K = last.mist(38); M = D.peaks(last, L, st, e, 38, last.seed); old = D.peaks          # the mountains of the end, as far as they are out of the mist yet
            D.some_towers = lambda *a: T; D.peaks = lambda run, L, st, *a: {v: h for v, h in M.items() if st[v] < 35 and L[v] >= 6}; e, a, f, s = camera(last, 20); D.render(D.whole(r, 38, 9), e, a, f, n, SIZE, ss=SS, sunaz=s); D.some_towers, D.peaks = some, old
        elif n in RUNS: D.hero(D.upto(*RUNS[n]), n)
        elif n.startswith("sheet_"):          # nine cards on a dark backdrop, made in three goes (sheet_0, _1, _2)
            j = int(n[6:])
            for i in range(j * 3, j * 3 + 3): D.tile(40 + i, *D.SHEET[i], (533, 300), ss=2.0).save(os.path.join(REF, "tile_%d.png" % i))
            if j == 2:
                t = [Image.open(os.path.join(REF, "tile_%d.png" % i)) for i in range(9)]; im = Image.new("RGB", (1600, 900), t[0].getpixel((2, 2)))
                for i in range(9): im.paste(t[i], (i % 3 * 533, i // 3 * 300))
                im.save(os.path.join(REF, "pieces.png"))
        elif n in ("game", "choose"): Image.open(os.path.join(H, "..", "out", "box_%s.png" % n)).save(os.path.join(REF, n + ".png"))          # python tools/growdraw.py box game|choose
        elif n in CROPS: f, b = CROPS[n]; Image.open(os.path.join(C, f + ".jpg")).crop(b).save(os.path.join(REF, n + ".jpg"), quality=93)
        print(n, flush=True)

# ==================== paintings ====================
MOOD = "../round5/vale_dusk"; NEAR = ["ref/near_castle", "ref/near_wall", "ref/near_snow", "ref/near_river"]
BOX = ("Picture 1 is an exact block model of the scene, drawn with plain colours: keep its camera and the exact outline, position and height of every hexagonal column, terrace, cliff, island and river bend, and the exact place and size of everything that stands on them. "
 "The other pictures show ONLY the finished art style, materials and light of the same game; they are other places, so never copy their shapes or their layout. Paint picture 1 as a finished picture in that style. ")
KEYS = ("What the blocks mean: bright green = flat open calm meadow with fine clear hexagon seams; darker green = low grassy steps with a dark earth edge; yellow = tall golden grass; brown = bare terraces of layered brown rock; grey = sheer high granite walls of stacked hexagonal columns with cracked flat tops; white = thick smooth snow with small icicles along the rim; "
 "blue = the river, deep blue in the middle, clear and pebbly at the banks with a thin line of white foam; the thin pale line = a pale cobble road; dark green cones = dense dark pines; the pale blue pointed thing = a cluster of glowing blue crystals; every cone-roofed small tower = one slim white stone tower with a royal blue roof and lit windows; "
 "the big group of blue roofs = the ONE white castle with royal blue roofs and lit windows; the dark frame with a red disc = the evil gate, a small jagged arch of black iron with a swirling red portal; thin bright upright lines on a wall = column edges in the sun, never gaps. ")
BARE = KEYS.replace("the big group of blue roofs = the ONE white castle with royal blue roofs and lit windows; ", ""); assert BARE != KEYS          # for pictures without a castle
DUSK = ("Light: the sun is setting low at the far end of the valley, one big pale gold disc exactly where picture 1 has it, the only sun. Golden light runs down the river toward us and rims every crest; the walls that face us lie in cool violet-blue shadow, the snow glows rose and peach, long soft shadows reach toward us over the green. The angular mountains of picture 1 become smooth, softly sculpted snowy mountains with warm brown rock flanks, the farthest ones pale in rose haze; the sky is clear peach and pink with a few soft clouds. ")
MIST = "Where the land of picture 1 fades out, it fades into the same soft golden mist: no new land, no ridges and no buildings are added there. "
END = ("Everything is built of hexagonal columns with flat tops and straight edges; outlines run on in long smooth lines. Broad calm meadows and terraces stay empty and ready for building. No extra castles, no extra towers, no extra gates, no single stray columns. "
 "Heroic stylized high fantasy game art, chunky sculpted 3D forms, clean matte colours, crisp everywhere, never photoreal. No text, no letters, no labels, no interface, no frame, no watermark, nothing modern.")
FORK = "In the middle distance the valley splits round one great snowy rock massif: on its front stands a ruined pale stone fortress with broken round towers on a sheer grey rock above the river. "
KINGS = "The two tall dark figures with gold tops on the right arm are two colossal weathered stone kings with golden crowns, hands on their swords, one on each side of that river. "
P = {"grow_20": (BOX + KEYS + "This is the land at the end of a long game: one great valley with a river, with forks, high snowy ridges and many far parts that all belong together. " + FORK + KINGS + "The round golden thing behind them is one gigantic old oak with golden leaves on a river island. " + DUSK + MIST + END, ["ref/grow_20"] + NEAR)}
# the same run earlier: the finished end picture holds the place, the light and the camera together
SAME = ("Picture 1 is an exact block model of a scene, drawn with plain colours. Picture 2 is the finished painting of the SAME place from the SAME camera, but much later in the same game, when more land had been added. Paint picture 1 as a finished picture that belongs beside picture 2. "
 "Everything that both show, the castle, the small hill with its tower, the river, the terraces, the woods, the crystals, the near walls, the big snowy mountains, the sun and the sky, looks exactly as in picture 2 and stands in exactly the same place. But only the land of picture 1 exists: where picture 1 fades into mist, there is soft golden and rose mist and nothing else, none of the farther land, statues, trees or towers of picture 2. Towers and gates stand only where picture 1 has them. ")
P["grow_8"] = (SAME + KEYS + "This is the middle of the game. " + FORK + KINGS + "Two evil gates: one far up the left arm, one between the two kings on the right arm. " + DUSK + MIST + END, ["ref/grow_8", "grow_20", "ref/near_wall"])
P["grow_3"] = (SAME + KEYS + "This is early in the game: the valley has just split for the first time. " + FORK + "Two evil gates: one on the brown terrace at the left arm beside its tower, one on the green bank of the right arm. No stone kings yet. " + DUSK + MIST + END, ["ref/grow_3", "grow_20", "ref/near_wall"])
P["grow_0"] = (SAME + KEYS + "This is the very beginning of the game: only the home valley exists, with its castle and three towers. The one evil gate stands at the end of the short road beside the river; behind it the empty meadow, the river and both ridges run on for a while exactly as in picture 1 and then sink softly into a wide shining sea of golden mist. No fork, no fortress, no kings. " + DUSK + MIST + END, ["ref/grow_0", "grow_20", "ref/near_wall"])
# four other runs
RUN = BOX + KEYS
P["run_a"] = (RUN + "In front at the left a high green shelf lies inside the grey wall, with a small deep blue lake; its water falls from the lip of the shelf down the sheer wall as one tall white waterfall into the river. In the middle distance the valley splits round a grey massif with a pale blue glacier tongue and a thin fall on its left side; on the right arm the river comes down broad steps in small white cascades. No evil gate can be seen. " + DUSK + MIST + END, ["ref/run_a", "ref/near_castle", "ref/near_falls", "ref/near_snow", "ref/near_river"])
P["run_b"] = (RUN + "One single long valley without a fork. In the middle distance two colossal weathered stone kings with golden crowns, hands on their swords, stand left and right of the river on brown rock and guard the pass; behind them the river falls over broad steps in white cascades, and more towers and terraces go on up the valley toward the sun. The castle stands on a stepped green rock on the right; on the left bank a round table of golden grass lies in the bend of the river. " + DUSK + MIST + END, ["ref/run_b"] + NEAR)
P["run_c"] = (RUN + "In front the river widens to a still deep blue lake round one small green island with four tall pines. In the middle distance the valley opens into a very wide bright basin with two great free-standing snowy table mountains of grey rock, and a row of tall glowing blue crystals at the foot of the right one; one evil gate stands between them. Clusters of blue crystals stand at the right bank. " + DUSK + MIST + END, ["ref/run_c"] + NEAR)
P["run_d"] = (RUN + "Here the valley BENDS away to the right behind a grey rock and is lost from sight. On the other side of the river, left, at the foot of the grey wall, stands one tall broken pier of pale cut stone, the rest of an ancient giants' bridge, with fallen blocks near it; behind the rock broad steps of brown rock with loose boulders and a dark pine wood. The sun sinks at the upper right, half behind a big snowy mountain. A low round green hill with a crown of golden grass lies left of the river. No evil gate can be seen. " + DUSK + MIST + END, ["ref/run_d"] + NEAR)
# the choice, the cards, the game
P["choose"] = (BOX + BARE + "This is the moment in which the player chooses new land. In front, seen from above, lies the open end of a valley between high snowy ridges; the river and the road run to its far edge, where the land dissolves into a sea of golden and rose mist. There is no castle in this picture. Two flat brown table rocks stand left and right of the river, with one evil gate behind the left one. Above the mist float exactly three separate pieces of land, cut out cleanly like slices, with thick layered earth and rock sides and undersides, the river showing blue at the cut, a soft rim of golden light round each. "
 "Left: a broad calm meadow with a river bend and one evil gate at its far edge. Middle: a great grey rock with a ruined pale stone fortress in the fork of two rivers, with one evil gate on each side of the rock. Right: a high green shelf with a small lake in tall grey walls, whose water falls down the wall as a waterfall, with blue crystals at its foot and one evil gate at the end of its road. Each piece is clearly another landform and keeps exactly the shape, tilt and place of picture 1. Empty misty air lies between them; nothing links them. "
 "Light: warm low evening sun from behind and above, golden mist, violet-blue shadows on the walls that face us, rose snow; the sun itself is not in the picture. " + END, ["ref/choose", "ref/near_wall", "ref/near_falls", "ref/near_river"])
P["pieces"] = (BOX + BARE + "It is a clean collector's sheet: exactly nine separate pieces of land in three tidy rows of three on a completely plain dark blue-grey backdrop, the same even colour everywhere, with empty space round each. Each piece is cut out like a slice, with thick layered earth and rock sides, and the river shows blue at the cut. Every piece has one small evil gate at the far end of its road, the last one has two. No castle, no towers, no sky, no mist, no ground under them. "
 "First row: a long calm meadow with a river bend; two flat-topped table rocks beside the river; a valley that climbs in green steps with the river falling over them in white cascades. Second row: a high green shelf with a small lake and a waterfall down the wall; one gigantic old oak with golden leaves on a round river island; a high bowl of pale blue glacier ice in grey walls. "
 "Third row: two colossal stone kings with golden crowns left and right of a river; a side gorge full of tall glowing blue crystals; a great rock with a ruined pale stone fortress in the fork of a river. Warm low evening light from the upper left, cool violet shadows. " + END, ["ref/pieces", "ref/near_wall", "ref/near_river", "ref/near_falls"])
P["game"] = (BOX + BARE + "This is the steep view the player has during the game, looking down from high above; no sky and no horizon can be seen. A river comes from below and splits into two arms round a great snowy grey rock; on the front spur of that rock stands a ruined pale stone fortress with broken round towers. The pale cobble road runs up the left bank, and at the fork a line of flat stepping stones crosses the shallow water to the right arm. The larger towers are broad white stone towers with blue roofs; every tower keeps its place and its size. No castle in this picture except the tip of one blue roof at the lower edge. "
 "Light: low evening sun from beyond the upper edge of the picture; warm gold on the meadows and on the rims, long soft violet-blue shadows that fall toward us, rose snow, golden glints on the water. Every meadow hexagon keeps its fine clear seam. " + END, ["ref/game", "ref/near_castle", "ref/near_wall", "ref/near_river"])
FORCE, DRY = "--force" in sys.argv, "--dry" in sys.argv; names = [a for a in sys.argv[1:] if not a.startswith("--")] or list(P)
def find(x): return next((p for p in (os.path.join(OUT, x), os.path.join(OUT, x + ".png"), os.path.join(OUT, x + ".jpg")) if os.path.isfile(p)), None)
def go(n):
    t, refs = P[n.split("@")[0]]; f = os.path.join(OUT, n.replace("@", "_")); miss = [x for x in refs if not find(x)]
    open(f + ".prompt.txt", "w", encoding="utf-8").write(t)
    if miss or DRY: return n + (": not painted, missing " + ", ".join(miss) if miss else ": ready")
    r = subprocess.run([sys.executable, os.path.join(H, "make_image.py"), "--model=gemini-3-pro-image", "--size=" + os.environ.get("IMG_SIZE", "2K"), "--aspect=16:9", "--out=" + f + ".jpg", "--prompt-file=" + f + ".prompt.txt"] + ["--ref=" + find(x) for x in refs] + (["--force"] if FORCE else []), capture_output=True, text=True)
    return n + ": " + (r.stdout + r.stderr).strip()[:300]
if __name__ == "__main__":
    import ctypes; k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = ctypes.c_void_p; k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x40)          # never in the way of a game
    if names[0] == "blocks": blocks(names[1:] or ["grow_%d" % i for i in GROW] + list(RUNS) + ["sheet_0", "sheet_1", "sheet_2", "game", "choose"] + list(CROPS)); sys.exit()
    late = [n for n in names if any(x in names for x in P[n.split("@")[0]][1])]          # these follow another painting of this call
    with ThreadPoolExecutor(12) as ex:
        for part in ([n for n in names if n not in late], late):
            for x in ex.map(go, part): print(x, flush=True)
