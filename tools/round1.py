"""Concept art round 1: three candidate worlds. python tools/round1.py [name ...] [--force]  (runs all pictures at once)"""
import subprocess, sys, os
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "concept", "round1")
CAM = ("In-game screenshot style concept art for a premium 3D fantasy tower defense video game. Three-quarter top-down strategy camera, about 50 degrees, "
 "whole battlefield visible, crisp and instantly readable: calm uncluttered ground, clear enemy path, towers with bold silhouettes, enemies easy to tell from ground. "
 "The ground is unmistakably built of large regular hexagons. No text, no letters, no user interface, no watermark, no modern or industrial objects. ")
SHEET = ("No text, no letters, no labels, no watermark, no modern objects. Match the attached picture's art style, materials, palette and lighting exactly. ")
CW = ("Art style: stylized, sculptural, simple chunky shapes with bevelled edges, matte hand-painted stone, restrained detail. Palette: charcoal-blue basalt, "
 "sea-foam green, bone white, with warm copper firelight used only for the player's side and cold pale turquoise glow only for the enemy. ")
SB = ("Art style: storybook adventure, soft rounded stylized 3D shapes, painterly textures, big sky, bright morning light. Palette: moss green, warm ochre shell, cream sails and coral red roofs against airy blue. ")
WT = ("Art style: everything is a hand-carved, hand-painted wooden miniature with visible chisel facets, worn paint edges and small brass fittings, shot like macro photography with shallow depth of field, candlelit. "
 "Palette: walnut, deep crimson, ivory, tarnished gold, ink-blue shadow. ")
P = {
"causeway_game": (CAM+CW+"Setting: a sea causeway made entirely of hexagonal basalt columns, like the Giant's Causeway. The columns stand at clearly different heights, forming terraces and walls. "
 "The tide has pulled back and a winding low road of wet, sunken columns runs from the sea in the far distance up to a small stout lighthouse keep with a copper beacon fire in the foreground. "
 "Drowned warriors with barnacled armour and faint turquoise glow march in a column along the low road. On taller dry columns beside the road stand five defence towers, each one single bold idea: "
 "a giant stone fist about to slam the road, a harpoon crossbow, a bell tower rippling sound rings, a copper brazier throwing fire, a stone giant's head breathing wind. "
 "Two columns are visibly rising out of the ground with seawater pouring off them, blocking a side path. Around it all, dark sea held back as a curling wall of water. Overcast dawn.", "16:9", []),
"shellback_game": (CAM+SB+"Setting: the battlefield is the back of a colossal living tortoise walking slowly across a wide land; its shell is a dome of huge hexagonal scutes, and each scute carries terrain: meadow, pine grove, pond, village. "
 "The tortoise's huge wise head, neck and one front leg are clearly visible at the edge, with tiny forests and a river far below. A dirt road winds across the scutes from the shell's rim to a small windmill citadel at the crown. "
 "Goblin raiders on ropes and ladders climb over the rim and run along the road. Beside the road are four towers, each one bold idea: a roost with a giant falcon diving on a raider, a treehouse catapult, a windmill whose blades sweep the road, a stag statue firing light.", "16:9", []),
"wartable_game": (CAM+WT+"Setting: an old king's war table in a dark castle chamber at night. On it, a battlefield of thick hexagonal wooden tiles, each a carved bit of land: road, wheat field, forest, hill, river. The tiles fit together into a map with an irregular growing edge; one new tile is being lowered into place by an old man's ringed hand entering at the corner. "
 "A carved crimson castle stands at one end. Carved ivory-and-black skeleton soldier figurines, come to life, march along the inlaid road. Four carved towers beside the road, each one bold idea: a dragon's head breathing painted flame, a trebuchet, a knight statue swinging a huge sword down onto the road, an archer tower. "
 "Around the table: candles, a goblet, a spare stack of hexagonal tiles, rolled maps, soft darkness beyond.", "16:9", []),
}
def sheets(k, key, towers, foes):
    P[k+"_key"] = (SHEET+key, "16:9", [k+"_game"])
    P[k+"_towers"] = (SHEET+"Tower design line-up for the same game: exactly four defence towers side by side on a plain softly graded backdrop, evenly spaced, same scale, same three-quarter view slightly from above, each on its own single hexagonal base from this world. Each tower is one bold idea in one clear silhouette, nothing scattered around it. Left to right: "+towers, "21:9", [k+"_game"])
    P[k+"_foes"] = (SHEET+"Enemy design line-up for the same game: exactly five enemies side by side on a plain softly graded backdrop, full body, facing three-quarters toward us, true relative scale from small to towering, each with an instantly different silhouette. Left to right: "+foes, "21:9", [k+"_game"])
sheets("causeway", "Cinematic key art, low dramatic angle: a lone lighthouse keeper in a heavy oilskin cloak stands on a tall hexagonal basalt column, one hand raised, and a rank of hexagonal columns surges up out of the wet seabed at the command. Beyond, the sea has drawn back into a towering dark wall of water, and inside the water looms the silhouette of an immense drowned king with a crown of coral and two pale turquoise eyes. Warm copper beacon light behind the keeper. Grave, mythic, awe-inspiring.",
 "(1) a colossal basalt fist and forearm rising from the column, clenched to slam down; (2) a bronze-bound harpoon crossbow with a chain, on a stone turntable; (3) a great cracked bronze bell hanging in a simple stone arch, faint rings of sound around it; (4) a carved giant's head with puffed cheeks blowing a visible gale.",
 "(1) a small scuttling crab wearing a sailor's skull as its shell; (2) a drowned soldier with barnacled shield and rusted sword; (3) a hooded siren priestess floating in a drifting globe of water; (4) a hulking brute with an anchor as a club and a ship's hull plank for armour; (5) a towering tide giant made of wreckage: broken ship ribs, masts and nets around a turquoise core.")
sheets("shellback", "Cinematic key art from ground level: the colossal tortoise strides across a misty valley at sunrise, a whole hexagon-scuted country with windmill citadel, villages and towers on its back, waterfalls spilling off the shell's rim; in the foreground a horde of goblin riders with grappling hooks races to catch its leg. Enormous sense of scale, wonder and adventure.",
 "(1) a tall perch pole with one giant armoured falcon spreading its wings; (2) a gnarled oak whose bent trunk is itself a catapult arm; (3) a stout windmill with huge blade-edged sails; (4) a mossy stone stag with glowing antlers.",
 "(1) a small goblin raider with a grappling hook; (2) a goblin on a leaping mountain goat; (3) a goblin glider under a patched leather kite; (4) a burly troll carrying a siege ladder and shield; (5) a towering parasite beetle queen with a goblin howdah on her back.")
sheets("wartable", "Cinematic key art: an aged king with a white beard and tired, burning eyes leans over the hexagonal war table in the dark, his face lit from below by tiny battle fires on the board; his hand hovers over a carved queen-like figurine of a knight. Behind him the giant shadow on the wall shows not the king but an army of the dead marching. Melancholy, intimate, epic.",
 "(1) a carved dragon's head on a coiled neck breathing painted wooden flame; (2) a trebuchet with a brass counterweight; (3) a crimson knight statue with an enormous two-handed sword raised overhead; (4) a slim ivory wizard tower topped by a turning brass star-globe.",
 "(1) a small carved skeleton footman; (2) a skeleton lancer on a rocking-horse-like bone steed; (3) a black raven-winged wraith on a brass wire stand; (4) a heavy armoured ghoul with a tower shield; (5) a towering dead king on a throne carried by skeletons.")
P["causeway_idea"] = (SHEET+"The same place and same camera as the attached picture, one hour earlier at HIGH TIDE, a calm moment between attacks: the sea has risen and covers the whole sunken road and all the low columns with still dark water, only the tallest pale hexagonal column terraces stand above it as small islands with the same towers on them, and the lighthouse keep glows warmly. No enemies on land; deep under the water's surface, many faint pale turquoise lights are gathering. Quiet, ominous, beautiful.", "16:9", ["causeway_game"])
P["shellback_idea"] = (SHEET+"The same colossal tortoise with the same windmill citadel and same towers on its hexagonal shell, same camera, but days later: it now wades through a frozen northern sea at blue dusk under green northern lights. Snow lies on the shell's hexagon lands, the pond is ice, windows glow gold. Frost-raiders in white furs climb ropes from longships beached against the shell's rim and run up the snowy road.", "16:9", ["shellback_game"])
P["wartable_idea"] = (SHEET+"The same war table and same art style, later that night, seen from the same strategy camera: the board has grown to more than twice as many hexagonal tiles, sprawling to the table's edge, with three separate ivory roads leading in to the same crimson castle. A towering carved dead king figurine on a throne advances along the middle road among skeleton soldiers; many more carved towers fight back. Candles burned down to stubs, one just gone out with a thread of smoke.", "16:9", ["wartable_game"])
def go(n):
    prompt, asp, refs = P[n]
    pf = os.path.join(OUT, n+".prompt.txt"); open(pf, "w", encoding="utf-8").write(prompt)
    c = [sys.executable, os.path.join(HERE, "make_image.py"), "--prompt-file="+pf, "--out="+os.path.join(OUT, n+".jpg"), "--aspect="+asp, "--size="+os.environ.get("IMG_SIZE","2K"), "--model=gemini-3-pro-image"]
    c += ["--ref="+os.path.join(OUT, r+".jpg") for r in refs]
    if "--force" in sys.argv: c.append("--force")
    r = subprocess.run(c, capture_output=True, text=True); return n+": "+(r.stdout+r.stderr).strip()[-300:]
if __name__ == "__main__":
    names = [a for a in sys.argv[1:] if a[0] != "-"] or list(P)
    with ThreadPoolExecutor(6) as ex:
        for s in ex.map(go, names): print(s, flush=True)
