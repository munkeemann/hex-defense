import os,re
from PIL import Image
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","board"); R3=B+"/../concept/round3/"
for n in "armies build defend hud_build hud_defend steps gb_map gb_raised gb_range_high gb_range_low cmd_rg cmd_rb commanders evil gb_grow1 gb_grow8 gb_grow24 big_day big_night".split():
    i=Image.open(R3+n+".jpg"); w=1200 if n[:2]=="gb" else 2752 if n[:3]=="big" else 1920
    i.resize((w,i.height*w//i.width),Image.LANCZOS).save(B+"/img/g_"+n+".jpg",quality=86)
if not os.path.exists(B+"/round2.html"): os.rename(B+"/index.html",B+"/round2.html")
css=re.search(r"<style>.*?</style>",open(B+"/round1.html",encoding="utf-8").read(),re.S)[0].replace("#151d26","#171a2b").replace("</style>",""".hp{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));margin-top:28px}.hp div{padding:16px}
@media(max-width:900px){.hp{grid-template-columns:minmax(0,1fr)}}.hp h3{color:inherit}h2+.lead{margin-bottom:0}
.q li{margin-bottom:12px}.num{font:700 30px Grenze,serif}</style>""")
def f(s,alt,cap,c=""): return f'<figure{c}><img src="img/g_{s}.jpg" alt="{alt}"><figcaption>{cap}</figcaption></figure>'
W=' class="wide"'
heights=[("-2","Deep river or ravine","Nobody on foot","Bridges only"),("-1","Shallows","Slow to wade, and the only way over a river","Fishing docks"),("0","Plain","Fast; the main road of any attack","Farms, large towers"),
("1","Low hill","A step up slows them","Halfling burrows, any tower"),("2","High hill","Walkable if there is a slope","Lumber camps, archers"),("3","Rock","Often a cliff, so they go around","Mines"),("4","Crag","Climbers and fliers only, unless there is a slope","Small towers"),("5","Summit","Climbers and fliers only, unless there is a slope","One small tower with a huge view")]
colors=[("White","#f3efe2","#23233a","Order. Walls, knights and healing. Strong when towers stand together."),("Blue","#3f7fd0","#fff","Knowledge. Frost, lightning and tricks. Long range, slow and stop."),("Black","#2b2333","#f0e6f5","Bargains. Pays with its own towers, land and the enemy dead."),("Red","#c23b27","#fff","Fury. Fire and blasts. Huge damage now, nothing held back."),("Green","#3e8a3f","#fff","Growth. Beasts and living towers that get bigger. Changes the land.")]
pairs=[("Red-Green","Dwarf beast-rider","Few, enormous beasts. Raises hills so they can charge down them."),("Red-Black","Human warlock","A crowd of cheap towers that blow themselves up. Digs pits, burns its own fields."),("White-Blue","Elven marshal","Walls hold them in the open while spires on the peaks take aim."),("Green-White","Halfling mayor","The best economy. Many small towers and a village militia."),("Blue-Black","Elven exile","Turns enemies on each other and lets the dead fight for you.")]
html=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hex defense concepts</title>
<meta name="claude:search" content="Concept art board, third round, for a high fantasy tower defense game on hexagonal terrain: Good against Evil. Shows a 24-segment endgame map by day and night, the Build round and Defend round, height levels from -2 to 5, how terrain changes enemy paths and tower range, five colours of commander in the style of a card game colour pie, and the evil army. Full-width painted pictures. Links to rounds 1 and 2.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya+Sans:wght@400;500;700&family=Grenze:wght@600;700&display=swap">
{css}</head><body>
<header><img src="img/g_armies.jpg" alt="The Alliance of Good faces the horde of Evil across a river valley"><div class="band"><div class="in top">
<h1>Good against Evil, on ground you can shape</h1>
<p class="lead">Humans, elves, dwarves and halflings hold the hills. By day you gather and build. At night the horde comes, and the land decides where it can go.</p>
<nav><a href="#endgame" style="background:#8fb4f5">Endgame map</a><a href="#rounds" style="background:#f2c14e">Two rounds</a><a href="#terrain" style="background:#9cc46a">Terrain</a><a href="#commanders" style="background:#e9e6dc">Commanders</a><a href="#evil" style="background:#e58474">Evil</a><a href="#decide" style="background:#a9b8ea">To decide</a></nav></div></div></header>

<section id="endgame" style="--g:#14204a;--i:#e9eefb"><img src="img/g_big_day.jpg" alt="The 24-segment map by day"><img src="img/g_big_night.jpg" alt="The same map in a night battle"><div class="band"><div class="in"><h2>The endgame: 24 segments, six fronts</h2>
<p class="lead">Day above, night below. This is a real test map of 3,840 hexes. The computer found all six enemy roads, and every one ends at your city. In play you would zoom in close and pull back to see the whole war.</p>
<h2 style="margin-top:56px">It starts as one valley</h2>
<div class="cols">{f("gb_grow1","One segment","1 segment. One road to learn on.")}{f("gb_grow8","Eight segments","8 segments. Roads from several sides, and a river worth holding.")}{f("gb_grow24","Twenty-four segments","24 segments. Too much to defend everywhere, so you choose where to fight.")}</div>
</div></div></section>
<section id="rounds" style="--g:#f1e7cb;--i:#25233a"><div class="band"><div class="in"><h2>One map, two rounds</h2>
<p class="lead">Everything you build by day stands on the same ground the enemy crosses at night.</p>
{f("hud_build","Build round screen","Build round, always by day. Every worker has a job, and the next wave is shown in advance.",W)}
<div class="cols"><div><h3>Gather</h3><p>Terrain decides what you can earn. Wheat grows on the plain, ore is in the rock, timber is on the hills, fish are in the shallows. Rare mana gathers in the lowest valleys.</p></div>
<div><h3>Build</h3><p>You get one build round before each battle, and each worker does one job in it: gather, raise a tower, open a mine, build a bridge, or dig. Digging moves one hex up or down by one level.</p></div>
<div><h3>Commit</h3><p>Sound the horn when you are ready, and night falls. Mines and farms outside your walls can be raided, so growing makes you harder to defend.</p></div></div>
{f("hud_defend","Defend round screen","Defend round. The same castle, mine and docks after dark. You fire two commander abilities; the towers do the rest.",W)}
</div></div></section>

<section id="terrain" style="--g:#1d3526;--i:#eef3e4"><div class="band"><div class="in"><h2>The land has eight levels</h2>
<p class="lead">From two below the plain to five above it. One step up or down is a slope. Two or more is a cliff.</p>
{f("steps","Eight terrain heights from river to summit","Left to right: levels -2, -1, 0, 1, 2, 3, 4 and 5.",W)}
<div class="sc"><table><thead><tr><th></th><th>Land</th><th>Enemies on foot</th><th>What you can build</th></tr></thead><tbody>{"".join(f'<tr><th class="num">{a}</th><td data-l="Land">{b}</td><td data-l="Enemies">{c}</td><td data-l="Build">{d}</td></tr>' for a,b,c,d in heights)}</tbody></table></div>
<h2 style="margin-top:56px">It decides where they walk</h2><p class="lead">These two are test maps, not paintings. The computer found the route.</p>
<div class="two">{f("gb_map","Test map with the enemy route","The horde takes the quickest way it can walk: around the peak, over the ford, down the valley. 18 hexes.")}{f("gb_raised","Test map with one hex raised","Raise one hex of the ford (red) by two levels and the march bends around it. 22 hexes, so your towers get longer to shoot.")}</div>
<h2 style="margin-top:56px">It decides what a tower can reach</h2><p class="lead">The same tower in two places. It gains one hex of range for each level it stands above its target, and high ground blocks its shots.</p>
<div class="two">{f("gb_range_high","Range from the summit","On the summit it covers 69 hexes, but it cannot see the slopes right below it.")}{f("gb_range_low","Range from the valley","In the valley below it covers 15.")}</div>
</div></div></section>

<section id="commanders" style="--g:#262238;--i:#eeeaf6"><div class="band"><div class="in"><h2>Choose a commander, get two colours</h2>
<p class="lead">Each colour is a way of fighting with its own towers. A commander has two colours, plus abilities that only make sense with that pair.</p>
<div class="hp">{"".join(f'<div style="background:{b};color:{i}"><h3>{n}</h3><p>{t}</p></div>' for n,b,i,t in colors)}</div>
{f("commanders","Five commanders","Left to right: "+", ".join(p[0]+" "+p[1].lower() for p in pairs)+".",W)}
<h2 style="margin-top:56px">Same map, same enemies, both red</h2>
<div class="two">{f("cmd_rg","The Red-Green board","Red-Green. A giant bear, a treant and a drake. Three towers do everything, and the hills are overgrown.")}{f("cmd_rb","The Red-Black board","Red-Black. A dozen braziers, one of them exploding. Woods and fields burnt for fuel, lava in a dug-out pit.")}</div>
<div class="sc"><table><thead><tr><th></th><th>Commander</th><th>How it plays</th></tr></thead><tbody>{"".join(f'<tr><th>{a}</th><td data-l="Commander">{b}</td><td data-l="Plays">{c}</td></tr>' for a,b,c in pairs)}</tbody></table></div>
<p style="margin-top:20px">Five colours make ten pairs, so there is room for ten commanders. Colours are not peoples: there can be a red elf and a blue dwarf.</p>
</div></div></section>

<section id="evil" style="--g:#4a1a1c;--i:#f7e6de"><img src="img/g_evil.jpg" alt="Six kinds of enemy"><div class="band"><div class="in"><h2>Every enemy asks a question about the land</h2>
<p class="lead">If they all walked the same road, one good valley would win every game.</p>
<div class="cols"><div><h3>Goblin climber</h3><p>Goes straight over cliffs two levels high.</p></div><div><h3>Orc soldier</h3><p>Walks the road in numbers. The baseline.</p></div><div><h3>Orc sapper</h3><p>Lowers your raised ground and opens a shorter way in.</p></div><div><h3>Boulder troll</h3><p>Throws rock at towers on low hills, and fills a ravine if it dies in one.</p></div><div><h3>Necromancer</h3><p>Raises whatever died nearby, so a killing ground can turn against you.</p></div><div><h3>Lich</h3><p>Floats over water and freezes it, so the horde behind can cross.</p></div></div>
</div></div></section>

<section id="decide" style="--g:#171a2b;--i:#e9e6dc"><div class="band"><div class="in"><h2>To decide</h2>
<p class="lead">You set the two armies, the commanders, the eight levels and the two rounds. The rest here is my proposal, so push back on any of it.</p>
<div class="cols q"><div><h3>How much can you dig?</h3><p>I suggest little: one level per worker per day. Then the land you are dealt still matters, and moving it feels important.</p></div>
<div><h3>Can you wall them out completely?</h3><p>I suggest no. If no road is left, the horde breaks through the weakest spot.</p></div>
<div><h3>How do you win new land?</h3><p>I suggest that you pick one of two or three segments after a battle, seeing its terrain and the enemy road it brings.</p></div></div>
<p style="margin-top:36px">Earlier boards: <a href="round2.html">round 2, three high fantasy looks</a> and <a href="round1.html">round 1</a>.</p></div></div></section></body></html>'''
open(B+"/index.html","w",encoding="utf-8").write(html)
