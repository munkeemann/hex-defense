import round1 as r, sys
from concurrent.futures import ThreadPoolExecutor
F="first_tries/"
r.P={
"causeway_foes":("Repaint this picture exactly the same, with two changes only. The crab wears a bare old human skull as its shell, encrusted with barnacles, with no hat at all. The siren priestess in the water globe is fully covered by heavy long layered robes of dark kelp and a deep hood, face in shadow with two pale eyes, solemn and eerie. No text.","21:9",[F+"causeway_foes"]),
"shellback_towers":("Repaint this picture in the same storybook style with these changes. Each tower stands on a clean regular hexagonal slab with exactly SIX sides, one corner pointing toward us. Everything is in sharp focus, no motion blur and no haze: the windmill's four big sails with curved steel blade edges are crisp and clear. The oak tree's own trunk is bent back like a catapult arm with a boulder held in a cup of branches, ready to throw. Same falcon, same mossy stone stag with glowing antlers. No text.","21:9",[F+"shellback_towers"]),
"wartable_idea":("Same candlelit carved-wood miniature art style and same props as the attached picture, but a completely new composition from a much higher camera looking steeply down at a huge board. The board is made of about seventy separate hexagonal wooden tiles of equal size with an irregular stepped edge of bare tile corners, no baseboard. The crimson castle is in the CENTRE of the board. THREE separate ivory roads wind in to it from the left edge, the bottom edge and the right edge, each with its own column of small carved skeleton soldiers with black banners. On the bottom road a towering carved dead king on a throne is carried by skeletons. Carved towers guard all three roads: dragon heads breathing painted flame, crimson sword knights, trebuchets, ivory wizard towers. Around the board's edge: burned-down candle stubs, one just gone out with a thread of smoke, a goblet, few leftover tiles. No text.","16:9",[F+"wartable_idea"]),
}
sys.argv.append("--force")
with ThreadPoolExecutor(3) as ex:
    for s in ex.map(r.go,list(r.P)): print(s)
