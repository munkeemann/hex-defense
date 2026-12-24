import os,re,glob
from PIL import Image
B=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","board")
for f in glob.glob(B+"/../concept/round2/*.jpg"):
    i=Image.open(f); i.resize((1920,i.height*1920//i.width),Image.LANCZOS).save(B+"/img/"+os.path.basename(f),quality=86)
if not os.path.exists(B+"/round1.html"): os.rename(B+"/index.html",B+"/round1.html")
css=re.search(r"<style>.*?</style>",open(B+"/round1.html",encoding="utf-8").read(),re.S)[0].replace("#151d26","#1b1a24")
W=[dict(k="dragon",id="dragons-hoard",n="Dragon's Hoard",c="#f2b23c",v="--g:#22303f;--i:#eef1f4;--a:#f2b23c;--ai:#22180a",
 lead="A great dragon sleeps on a mountain of gold. You lead the dwarves who guard it, and every thief in the north is coming. This is my pick.",
 cols=[("The twist","The gold pile is both your money and your life. Towers are paid for out of the hoard, thieves carry it off by the sackful, and when it is gone you lose."),
 ("Your big move","Wake the dragon. It burns the whole road clean, but it eats part of the hoard before it sleeps again. Use it too often and you have saved nothing."),
 ("How the map grows","Each wave you dig out or clear a new piece of the mountain: a mine with more gold, a rune circle, a second road you now have to hold.")],
 idea="The dragon awake. The heap under it is already smaller.",key="The warden and the dragon: a friendship to build the story on.",
 tow="Dwarf king slams his hammer on the road. Ballista pierces a line. Furnace pours fire. Rune stone freezes.",
 foe="Thief grabs gold and runs back, so you can still catch him. Orc raider. Bat-winged goblin flies in. Ram ogre breaks towers. Frost giant is a boss.",
 round=["Spend gold from the hoard on towers, knowing it is also your health.","Choose which piece of mountain to open.","The raid comes. Stop the thieves on the way in, or on the way out.","Recover dropped gold and choose a reward."],
 risk="Money and health in one pool can snowball: a bad wave leaves you poor and weak at once. It needs a comeback, such as cheap emergency towers or a dragon that wakes angry when the pile runs low."),
dict(k="kingdom",id="last-kingdom",n="The Last Kingdom",c="#6fa8ee",v="--g:#efe2bd;--i:#25233a;--a:#24489c;--ai:#fff",
 lead="Humans, elves and dwarves stand together in the last free land, and take it back from the shadow one field at a time.",
 cols=[("The twist","Three peoples, one army. Each brings its own towers, and neighbours from different peoples strengthen each other: elven arrows catch dwarven fire."),
 ("Your big move","You command one champion on the board. Send the knight to hold a bend, save a farm, or duel a boss while the towers work."),
 ("How the map grows","Each new tile pushes the shadow back and brings something home: an elven grove, a dwarven mine, a farm that pays taxes.")],
 idea="Between battles: a new elven grove pushes the ash back.",key="The alliance on the walls. The most classic picture of the three.",
 tow="Marble knight cleaves the road. Elf oak fires volleys. Bear cannon throws fireballs. Wizard spire chains lightning.",
 foe="Torch goblin burns farms. Orc soldier. Wolf rider is fast. Hammer troll soaks damage. The Dark Lord is a boss.",
 round=["Place a reclaimed tile.","Build from the peoples who have joined you.","Fight the wave, moving your champion.","Choose a reward: a tower, a relic or an ally."],
 risk="The most familiar setting, so it has to win on polish. A hero you steer also competes with the towers for your attention, especially on Steam Deck."),
dict(k="elder",id="elderwood",n="Elderwood",c="#7fd8cf",v="--g:#0f3238;--i:#e6f3f0;--a:#a3213f;--ai:#fff",
 lead="An elven queen wakes the oldest forest in the world against the thorns creeping in from its edge.",
 cols=[("The twist","Your towers are alive. They are planted small and grow by fighting, so an old treant you have kept safe since wave two is worth more than anything you can buy."),
 ("Your big move","Link three grown towers and the ground inside the triangle fills with moonlight that burns whatever walks through it."),
 ("How the map grows","You heal the forest outward, tile by tile. Leave a tile unguarded and the thorns take it back.")],
 idea="Late in a run: grown towers linked in a triangle of moonlight.",key="The queen, her forest and the antlered king.",
 tow="Treant stamps on the path. Moon owl snatches enemies. Moonflower fires a beam. Living bow shoots through a line.",
 foe="Thorn goblin. Bark swordsman. Stag rider is fast. Mushroom toad poisons towers. The antlered king is a boss.",
 round=["Heal a tile and plant a seedling.","Link towers that have grown enough.","The thorns come down the moonlit path.","Moonlight feeds the survivors. Choose a blessing."],
 risk="Night scenes can hide dark enemies, so they need bright rims. Growing towers also reward never changing your plan, which can make late waves less interesting.")]
def fig(s,alt,cap,c=""): return f'<figure{c}><img src="img/{s}.jpg" alt="{alt}"><figcaption>{cap}</figcaption></figure>'
def sec(w):
    k,n=w["k"],w["n"]; wide=' class="wide"'
    return f'''<section id="{w["id"]}" style="{w["v"]}"><img src="img/{k}_game.jpg" alt="In-game view of {n}"><div class="band"><div class="in"><h2>{n}</h2><p class="lead">{w["lead"]}</p>
<div class="cols">{"".join(f"<div><h3>{a}</h3><p>{b}</p></div>" for a,b in w["cols"])}</div>
<div class="two">{fig(k+"_idea",n+" big move or build phase",w["idea"])}{fig(k+"_key",n+" key art",w["key"])}</div>
{fig(k+"_towers","Four towers of "+n,w["tow"],wide)}{fig(k+"_foes","Five enemies of "+n,w["foe"],wide)}
<div class="cols"><div><h3>One round</h3><ol>{"".join(f"<li>{x}</li>" for x in w["round"])}</ol></div><div class="risk"><h3>Main risk</h3><p>{w["risk"]}</p></div></div></div></div></section>'''
rows=[("What is new","Your money is your health","A champion you command","Towers that grow and link"),("Mood","Weighty, warm fire in the snow","Heroic, sunny","Enchanted, dangerous"),
("Hardest art","One superb dragon, asleep and awake","Lots of human, elf and dwarf figures","Soft foliage, plants at several sizes"),("Easiest art","Carved stone, metal and snow","Clean castles and fields","Few buildings"),("Steam Deck","Good fit; the gold pile needs a trick","Good fit","Heaviest: dense leaves and glow")]
html=f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Hex defense concepts</title>
<meta name="claude:search" content="Concept art board, second round, for a new high fantasy tower defense game on hexagonal maps. Compares Dragon's Hoard, The Last Kingdom and Elderwood, each with in-game view, key art, towers, enemies, how a round plays and its main risk. Dark, full-width painted pictures; a pitch board or art direction page. Links to the first round.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya+Sans:wght@400;500;700&family=Grenze:wght@600;700&display=swap">
{css}</head><body><header><div class="band"><div class="in top"><h1>High fantasy, three ways</h1>
<p class="lead">Dragons, elves, dwarves and orcs on a hexagonal board. Each world has its own look and one twist on how tower defense plays. Names are placeholders.</p>
<nav>{"".join(f'<a href="#{w["id"]}" style="background:{w["c"]}">{w["n"]}</a>' for w in W)}<a href="#compare" style="background:#e9e6dc">Side by side</a></nav></div></div>
<div class="trio">{"".join(f'<img src="img/{w["k"]}_key.jpg" alt="{w["n"]} key art">' for w in W)}</div></header>
{"".join(map(sec,W))}
<section id="compare" style="--g:#1b1a24;--i:#e9e6dc"><div class="band"><div class="in"><h2>Side by side</h2><div class="sc"><table><thead><tr><th></th>{"".join(f'<th>{w["n"]}</th>' for w in W)}</tr></thead><tbody>
{"".join("<tr><th>"+r[0]+"</th>"+"".join(f'<td data-l="{w["n"]}">{c}</td>' for w,c in zip(W,r[1:]))+"</tr>" for r in rows)}</tbody></table></div>
<div class="cols"><div><h3>Why I would build Dragon's Hoard</h3><p>Every choice has a cost you can see: the pile gets smaller. It has the strongest single picture, and a thief running away with your gold gives you a second chance to stop him.</p></div>
<div><h3>They could share one world</h3><p>The dwarves, the kingdom and the elves could be three realms in one game. I would still finish one and make it fun before starting the next.</p></div>
<div><h3>Round 1</h3><p>The earlier worlds, Low Tide, Shellback and The War Table, are still here: <a href="round1.html">see round 1</a>.</p></div></div></div></div></section></body></html>'''
open(B+"/index.html","w",encoding="utf-8").write(html)
