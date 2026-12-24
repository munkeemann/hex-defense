# Hex Defense
![The Red Thane before a valley](docs/title.jpg)

High fantasy tower defense on hexagonal land. Good against Evil: build by day, defend by night. A valley of twelve nights that grows every second morning, two commanders with skill trees, towers of many shapes that have to fit the ground, and an enemy that flies, sneaks and wears armor.

![Upgrades, enemies, the angel and the dragon](docs/game.jpg)

## Play it on a Steam Deck
In Desktop Mode open Konsole, paste this line, Enter. No password is needed.

```
curl -L https://github.com/munkeemann/hex-defense/releases/latest/download/update.sh | bash
```

Back in Gaming Mode it is in the library, under Non-Steam. A new version later: application menu > Games > Update Hex Defense. Your valley stays.

## Play it on Windows
It runs from the source for now: Godot 4.7.1, open `game/project.godot`, press F5.

Made by munkeemann with Claude. Sounds and music: noise and sine waves (`tools/sounds.py`) and ElevenLabs. Paintings: Gemini. Fonts: Alegreya and Fira Sans, SIL Open Font License (`game/assets/fonts`).

Everything below is for whoever works on it.

## The first level (23 Dec 2026)
A sunset valley between two high ridges, built after the approved picture `concept/round6/blend.jpg`: glacier, waterfall, stone kings, a high road over table mountains. The White-Blue marshal, three days and nights. Godot 4.7.1 project in `game/`.

**Keys:** F11 switches full screen (also in the pause menu). Tab shows the next tier of towers by day (Shift and Tab the one before); 1 to 3 pick one of them (8 and 9 the fourth and fifth), 4 to 7 a workplace. R turns the tower in the hand (Shift and R back). K raises the castle, which opens the next tier. F raises the ground, V lowers it, 1 and 2 with a tower chosen take the left or right card of its next step (by day for its price and a worker, by night for its price alone: the only order one can give in a night), Del take down, H hire a worker for a day (from day 2), Space sound the horn, at night Tab for speed (kept for the nights after it and the next game). Mouse wheel zooms, hold it and move the mouse to tilt and turn the view (two quick clicks: the usual view again; the angle is kept for the next game), right button drags the land, Q and E turn, WASD or arrows move, hold C to look from above, F11 full screen, Esc puts the tool away.

- `scripts/data.gd`: every number and word (costs, towers, enemies, waves). `world.gd`: the rules of the land (heights, routes, reach, sight, ground for towers of every shape). `land.gd` and `valley.gd`: land as data, made by `tools/valley.py`. `game.gd`: the match.
- What you see: `board.gd` and `landmap.gd` (ground), `scenery.gd` (water, mountains, landmarks), `daylight.gd` (sun, moon, air), `high.gd`, `waves.gd`, `hud.gd`, `marks.gd`, `fx.gd`.
- Tops of rock are one flat slab (`Board.slab_mesh`), and neighbours of the same kind and height join without a rim (`High.joined`). Everything on them is painted into sheets that lie over the land by its place in the world, one read of the texture each, so it runs on across hexagons: `sandstone.png` and `granite.png` for tops, `cliff.png` for walls (`shaders/stone.gdshaderinc`; it follows the border of the hexagons round every corner), `snow.png` with drifts, ripples and the tracks of animals. `python art/stone.py [sandstone] [granite] [snow] [cliff]` paints them (a minute or two each) and shows each one tiled in `art/shots/`; then import. Moss creeps in only at sides without a neighbour of the same rock (`edge_of` in `tile.gdshader`). Dead trees, tips of rock and dry grass in the snow: `Board.poked`; they stop nobody from building and go when something is built. How it looks: `MORE="--zoom=18 --bare=1" tools/shot.sh run7_brown8,run7_grey8,run7_snow8`, with `--hour=night` by night
- `life.gd`: smoke over farms, lumber camps and mines, birds by day, fireflies by night, and what blows do to the castle. All of it moves in shaders (`smoke`, `bird`, `firefly`) and is made with the scene; `rehearse` draws each of them once behind the title. How it looks: `tools/shot.sh run4_birds5,run4_glow5,run4_hurt5,run4_sore6,run4_fall20,run4_fall60,run4_fall95`, with `MORE=--clock=12` twelve seconds later
- `deck.gd`: the Steam Deck. The table `LOOK` holds everything that is drawn more cheaply there, PC and Deck side by side. The word `--deck` plays that this PC is one (any `tools/shot.sh` too: `MORE=--deck`), `--full` gives a Deck the PC's picture. The match log gets one line `ran` after each night: how smoothly it went
- Models are made by scripts in background Blender: `art/*.py`, built by `python art/build.py towers.py --only=castle`; the interface by `art/ui.py` (after new tower models: `python art/ui.py --only=towers` makes the cards and chips of all twelve). After a rebuild run Godot `--headless --import`.
- Icon, opening picture and the pictures for Steam's library on the Deck (`deck/art`): paintings and their prompts in `art/painted/steam`, put together by `python art/steam.py` (the wide one before that by `join.py` and `mend.py` there), which also lays them out as Steam does: `out/library.png`. The opening picture melts into the title in `scripts/opening.gd`.
- Shared notes: `art/FIRST.md` (the look), `art/WHOLE.md` (what came from where), `art/BRIEF2.md` (tools and style).

## A Growing Valley: the run
The second choice on the title. Twelve nights from a small home valley; every second morning the player adds one of three pieces of land, and the enemy comes through it. The Troll King comes in night 6, the Lich King in night 12, after that it can go on without end. On the mornings of day 2, 6 and 10 he picks one of three decrees that hold for the run (`DECREES` in `scripts/data.gd`, a row each; `run.gd` deals and applies them). The run is kept every morning (as soon as the last enemy has fallen) and at the horn; the title then offers to go on, and asks before a new valley throws the old one away. A won valley stays too: the title then offers "On, without end". Whoever leaves in the middle of a night gets the day before it back once in a run; after that the night begins again at once. The file (`valley.run`) is written beside the old one, read back and only then put in its place, so a crash never costs the run. A tower in it that the game no longer knows, or whose ground no longer fits, is not built: all that was paid for it is back in the stores, and the morning says so (`game.gd`, `still_stands`); if a night was left, that day comes back even without a second try, to put something else there.

**The best run** stands under the Marshal on the title ("Won 2   Best 14 nights") and on the end card. `scripts/records.gd` keeps it in `records.cfg`: runs begun and won, the most nights held, the last ten runs. Tests write none, unless they name a file: `--records=user://records_mine.cfg`.

**A leak is not the end:** whoever reaches the gate strikes once and is gone (here `RUN.hit`; in the first valley the same rule with `FOES.hit`). The castle mends only a little each dawn, so its health is what one saves up for the last night. From night 7 every night has one thing more to answer, named by day under the faces at the top right (`TWISTS`: a pack that runs ahead, shields, orcs that stand up again, haste, fog, a troll with a purse).

**More keys in a run:** G flies to the next enemy gate by day, and by night to the group nearest to the castle, then to the next one. X or Home: to the castle. T: the trader (gold for wood, stone or mana). B, or a click on the portrait: the commander's skills (`scripts/skill_tree.gd`; rows in `commanders.gd`, effects in `deeds.gd`). When an order is refused only for those and the gold is there, the refusal names his price, and T then buys exactly what is missing. By night signs at the edge of the screen show groups out of sight; red ones are near the castle, a click flies there (`scripts/scouts.gd`). Esc opens the menu at any time of a run, also while land is chosen (with a card in the hand it first puts the card back).

- `scripts/data.gd`, table `RUN`: nights, how often land is added, start, dawn gold, workers, the health of all enemies per night (`budget`), first night of each enemy. `MOODS`, `TWISTS`, `BOSSES` and `GIFTS` stand beside it.
- `scripts/run.gd`: what a run knows, how a night is made from the seed and the land, saving. `scripts/grow.gd` makes the land (rules in `art/LAND.md`).
- `scripts/growth.gd` joins it all in the real game: the cards are worked out on a thread in the night, `choose.gd` asks in the morning, `grown.gd` lets the land rise, `wonders.gd` puts the landmarks on it. It also shows what a landmark gives (leaves round a tower near the oak, flakes near the ice, mana where the falls come down) and draws the golden mist while a run is loaded. The bots play without it.
- Command line: `-- --run --seed=4`.

## Commanders, skills, picks, kinds of enemy
Two commanders, chosen on the title: the Marshal and the Red Thane. B opens the skill tree, every upgrade is a choice of two, and flying, stealthed and armored enemies need towers that answer them. What is where, and the balance: `art/DEPTH.md`.

## With a gamepad, and on the Steam Deck
Any gamepad works at once, beside mouse and keys: whichever was used last has the word, and the signs on the screen show its keys or its letters. Every button: `deck/controls.md`; in the game: View (the two squares), or "What the buttons do" in the pause menu.

- `scripts/gamepad.gd`: the sticks, a pointer of its own that settles on hexagons and buttons (to the rest of the game it is a mouse), what each button means, the drawn signs (`Sign`), the shaking (pause menu, kept in `view.cfg`). `choose.gd` reads the pad itself while land is chosen.
- A new text that names a key: `by("R", "X")` in `hud.gd` gives the right one; a key drawn on a button: `sign_on` or `key_on`, and its letter in `Gamepad.letter`.
- `Hud.small` (the Deck, or a window less than 1400 wide): everything a tenth larger, small letters two points more, so that they are about 12 dots high on 1280x800; the marshal at the bottom left makes room. As the Deck shows it: `MORE="--deck --pad" tools/shot.sh day2place,help,pause 1280x800`.

## A new tower
A tower is one row in `Data.TOWERS`; no rule asks for one by name. `python tools/addtower.py <file.json>` puts one into the game that was drawn on the Tower Workshop page (its `to_game.py` writes the file; `tools/towers/sample_net.json` shows what is in it). `--dry` only says whether it fits: one line for each thing that does not. It can be played at once: until its model and its pictures are made, a plain stand-in and a scaffold take their place. A commander has five towers in a tier at most, the fourth is on key 8, the fifth on key 9. The file may say whose it is (`"commander": "thane"`, else the Marshal's), what it has an answer to (`"can": ["air"]`) and whether it burns (`"burn": [0.35, 3.0]`). A range painted by hand on that page goes in as `"sees": [[0, -1], [0, -2]]`: exactly these hexagons, turned with the tower, and no height makes it wider.

- First `tools/towercheck.sh <file.json>`: plays it in a copy of the game (its card and key, its help, building, a crowd that passes, upgrades, the save; half a minute).
- Then the balance: `python tools/table.py worth --towers=<id>` and `tools/start.sh check`.

## What a blow looks like
What a tower does must be what one sees. `game.gd` (`tower_fires`, `loose`, `rush`, `fly_shots`) says when somebody is struck, `fx.gd` what it looks like, `sfx.gd` what it sounds like. Music and sounds have a bus and a volume each (pause menu, kept in `sound.cfg`); the theme is picked below them (`THEMES`: a day and a night each, loops from `tools/loop_music.py`); all music stands on D, and so does every sound with a melody (`TUNED`). Shots that fly to one enemy: arrow, quarrel (bastion), stone, boulder. Blows that run outwards and strike everyone in the moment they come by (`PACE`): the long bolt, the bear's fire, the colossus' quake; their damage lands in `fly_shots`, up to half a second after the tower has struck. `Fx.kit` keeps what a tower's blows are made of (a sheet on exactly its hexagons, flames, stones, the ray), so a blow builds nothing; the paints are `shaders/blow_*.gdshader`, and `Fx.rehearse` draws each once behind the title. A tower with several crossbows has parts `Head`, `Head2`... and `Muzzle`, `Muzzle2`...

The Thane's weapons (kinds axe, spit, rocket, vent, lava, flame, and the smith's blow of a quake with `anvil`) have files of their own: `forge_shots.gd` says who is struck and when, `fx_forge.gd` with the `blow_*` shaders what it looks like. An axe, a rocket and a bomb do their damage when they arrive (`FLIGHT`), oil, ground fire and dragon fire when they come by (`PACE`). Their models are `proj_axe.glb`, `proj_rocket.glb` and `proj_lava.glb`; without them plain stand-ins fly.

## On the Steam Deck
`python tools/build_deck.py`, then `python tools/publish.py` puts the source and this build on GitHub; the Deck gets it from there. To try a build that is not public:

1. On this PC: `python tools/build_deck.py --serve` builds the Deck version (a minute) and offers it at the address it shows. Later `python "../builds/steamdeck-hex-defense/serve.py"` offers it again without building.
2. On the Deck, in Desktop Mode, open that address in the browser and do its three steps (copy a line, paste it into Konsole, Enter). Then back to Gaming Mode: Hex Defense is in the library under Non-Steam, with its pictures and buttons.
3. A new version from this PC: step 1 and 2 again. (Update Hex Defense in the menu asks GitHub.) The valley and the settings stay.

While that window is open on the PC, matches come over by themselves whenever the game starts or ends on the Deck, and with every update. `python tools/match.py --deck` reads the last one, with frames a second; the logs are in `matches/logs`.

- What goes to the Deck is `deck/` (scripts for the Deck, `deck/art/` for Steam's library, `controls.md` = what each button does, `controller_neptune.vdf` = the same for Steam) and the preset "Linux (Steam Deck)" in `game/export_presets.cfg`. New test scripts called `...check`, `...test`, `...show`, `...smoke`, `...shots`, `...stat` or `...cost` stay out of it by themselves. The second preset, "Linux", belongs to `tools/shot_soft.sh`.
- The build stops if a script does not parse, if something the game needs was left out of the package (`tools/packcheck.gd` opens every file in it), if a picture for Steam is missing or has the wrong size, or if anything in the package names this PC or its user.
- Only port 8765 gets through the firewall. If another game's `serve.py` runs, `serve.py` says so: close that one.
- `deck/steam_art.py` only reads Steam's list of games. It writes in the little icon while Steam is closed and the place for it is empty, after making a copy.

## Checks (none opens a window)
**`tools/all.sh` is the gate:** nothing goes to the owner before its last line says `ALL GOOD` (about five minutes on a quiet computer). It runs everything that proves something, two at a time and quietly, one line for each: `OK name` or `FAIL name: the first thing that was wrong`; the last line is `ALL GOOD` or `FAILED: names`. If a script does not parse it stops there. What fails is asked once more, alone, because a busy computer makes some checks come too late; if it holds then, its line says so and what it was. `tools/all.sh rules smoke` asks only these, the whole words of each are in `out/all/`. At the end it measures what the scripts of a late night cost: that only warns, and `BUDGET=0` leaves it out. A new check gets its line in the list there.

- `tools/barcheck.sh`: the bar, its little pictures of every tower's ground, the castle's ranks and the aim of a tower in the hand, with a real mouse and real keys (three parts beside each other, about a minute)
- `tools/padcheck.sh`: a growing valley with a gamepad alone at 1280x800: title, building, digging, the castle's orders, trader, horn, an upgrade in the night, pause, help, new land, a lost match; then mouse, keys and a finger again (a minute and a half). `tools/padcheck.sh 1280x800 --monkey=7`: any button in any order for as long, over every screen; `--deck` as on the Deck
- `tools/smoke.sh`: plays the real game with real clicks and keys through all three nights
- `tools/rules.sh`: ground for towers, roads and reach
- `tools/foes.sh`: flying, stealthed and armored enemies, shamans and necromancers, each against towers with and without the answer; what the panel says about them; who comes when in sixty growing valleys (half a minute)
- `tools/runtest.sh`: three nights of a run with real clicks, one growth, one save and load, both ends. `tools/runtest.sh check`: strikes at the gate, the trader, leaving by day, by night and at dawn, the title, the menu while land is chosen, a mouse button held into the choice, a won valley, towers in a save that are no more, a save cut in half, the records (a minute). `tools/runtest.sh kept`: a copy of the run the player has on this computer opens with all its towers and stores, and its next night can be played (`KEPT=<file>`: another one, for example from the Deck). `tools/runtest.sh --land --seed=1 --runs=8`: lets the drawn land grow by five pieces and looks for mountains over owned hexagons, for cards and falls that make errors (12 s a seed). Any script error fails these tests. `tools/runtest.sh whole 4`: all twelve nights of seed 4 through the real game, each quarter goes on from the kept run. `tools/runtest.sh bots 1 8 good,fair`: whole runs by the rules alone (`--cards=fork` or `--cards=nofork`: with or without forks). All copies of the game on this computer share one `user://`; `--keep=name` gives a test a kept run of its own. Pictures: `tools/shot.sh run4_day3,run4_choice3,run4_chosen,run4_rise90,run4_night8` (all names in `scripts/runshow.gd`); `run4_live2` lists the longest frames from evening to the next day and what each of them did, `start` those of loading a run
- `tools/splittest.sh small|play|find|look [--seed=1]`: roads that part and join again. `small`: a little land by hand, `play`: generated land by the rules, `look`: arrows, panel, preview times and a night in the real game
- `python tools/match.py`: how the player's last match went, day by day (what was built, what was refused and why, who got through, what did the damage). `-2` the one before, `--list` all that are kept (60), `--deck` those from the Steam Deck. The game writes it (`scripts/diary.gd`) only when it is started without words behind `--`
- `tools/start.sh check`: is the start fair? Matches that were really played (`tools/starts/`) are replayed under today's numbers, and three plans play side by side: all gold into towers, half of it, most of it into works. After every change to a number (half a minute). Without `check` it prints every night, `--run` does the same for the growing valleys
- `tools/bot.sh --skill=none,random,fair,good --seed=1 --runs=3`: rules only, for balance
- `tools/table.py worth`: what each tower does for 100 paid, on its best places in grown valleys, tier by tier. `tools/table.py runs --seeds=1-20`: whole runs of a good and a fair player on one page (`--commander=thane` for the other one) (won, ranks, money left, who did the damage)
- `tools/check.sh`: says in five seconds whether a script does not parse
- `tools/shot.sh day1,night3 1600x900`: true pictures from the graphics card on a hidden desktop, into `out/`. `gpu` prints the cost of a frame, `hitch` every frame a player would feel. It refuses while League is open; `tools/shot_soft.sh` draws in software then
- `tools/cost.sh 7 [--deck] [--only=day,night] [--parts] [--scripts]`: what a frame costs on this graphics card in a grown valley on day 7, scene by scene (1280x800, nothing on screen). `--parts` switches every part of the picture off once, `--look=inner:0.77,msaa:1` tries single values of the Deck's picture, `PASSES=1` before it prints the engine's own passes
- `tools/decktest.sh`: the guard that makes the land's picture smaller when a Deck is too slow, against made-up chips, and how frames are counted (5 s)
- `drill.gd`: the soldiers of the Drill Ring (kind `summon`). They come out on the hexagon before its front and walk up the road, never further than `LEASH`; whom they meet stands and fights. An enemy's `blow` in `Data.FOES` is what he does to a soldier. `tools/drill.sh` checks all of it, and what twenty of them cost a frame (half a minute).
- `tools/blows.sh`: what every pick of a tower does, one rule after the other (half a minute). `tools/panel.sh`: the panel of every tower at every step on Deck and PC: words in their cards, off the horn, what a pick costs and gives back (a minute).
- `tools/hits.sh hits_ballista,hits_cannon`: one tower beside a crowd, four moments of its attack in one picture (`hits_all` = all twelve; software, no graphics card; `scripts/hitshow.gd`). `tools/hits.sh check`: every tower does the same damage with and without effects, stones fall where the enemy will be, nothing is left lying about, and what a late night costs
- `tools/soundtest.sh`: the two volumes and their file, a file for every sound the scripts ask for, the quiet after the horn, the themes (choice, keeping, switching at any moment, no gap where a loop begins again), and what the sound files promise (length, tone, loudness). `tools/soundtest.sh fight 11`: a real night of day 11 at 3x, and how loud each sound is in it beside the music and the others
- `tools/make_music.py` (ElevenLabs, costs credits) makes a take of a theme, day and night in one, into `art/music` (not in git); `tools/loop_music.py` cuts the two loops out of it, `tools/drums.py` lays the drums under the night of The Mill Wheel, on the beat of the recording
- `tools/sounds.py`: makes the sounds (noise and sine waves, no download) and brings them into the game. `--check` measures every file, `--masks` tells whether each fight sound comes through the night of every theme, `--page` writes `out/review/listen.html` with old and new beside each other. `python tools/sounds.py --old horn` brings back a sound as it was before 24 Dec 2026, `--new horn` the new one (`game/assets/audio_old` keeps both)
- `tools/quiet.py <seconds> <command>`: runs anything at the lowest priority
- `tools/glbcheck.py game/assets`: every mesh has its colours

## Concept art
`board/` the comparison pages (the big pictures themselves are not in the repository), `tools/round*.py` and `greybox.py` that made them.
