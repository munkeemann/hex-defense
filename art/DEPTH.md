# Depth: skill trees, picks, traits, the Red Thane (24 Dec 2026)
Asked for by the owner: "Each commander has a unique skill tree that can be built up with resources. For humans the focus is on things from the white color in mtg. Each tower also needs three choices between 2 upgrades. Each option gives it a unique minor visual upgrade too. I'd also like flying, stealthed, and armored enemies that are vulnerable to specific towers. ... plus new enemies, plus a new commander. We'll make this one red themed and he's a redheaded dwarf."

- **Commanders** (`commanders.gd`): the Marshal (white, blue) and the Red Thane (red). The Marshal has 12 towers, the Thane 11, in four tiers; each has a tree of three branches with four skills. Four towers are shared: mangonel, ballista, trebuchet, cannon.
- **Skills** (`skills.gd` what may be learnt, `deeds.gd` what it does, `skill_tree.gd` the window, `heavens.gd` angel, dragon and shields): bought by day, in order down a branch, for the whole game. Marshal: Order, Light, Realm. Thane: Fire, Forge, Greed.
- **Picks** (`upgrades.gd` table, `choices.gd` cards, `blows.gd` rules, `woes.gd` what one sees): 19 towers, three steps, two picks each, 114 in all. Each has its own part in `assets/upgrades/<tower>.glb` (A1 to B3).
- **Traits** (`traits.gd`, `flight.gd`, `trait_sign.gd`): `air` is struck only by towers with `can: air`; `armor` takes 35% unless the tower breaks it; `stealth` is aimed at only within reach of a tower with `sight`, or near the castle. A pick can give a tower an answer it lacked.
- **Eight new enemies**: harpy, wyvern (air), sneak, shade (stealth), ironclad, juggernaut (armor), shaman (heals), necromancer (raises skeletons). Never more than two new kinds in a night.
- **The Thane's fire** (`forge_shots.gd`, `fx_forge.gd`): burning, blasts and embers of his towers. `thane.gd` holds only his colours. (Powers cast by hand are gone since 24 December: a night is for watching and for upgrades.)

## Balance on 24 Dec (24 valleys each, seeds 1 to 24)
| commander | strong test player | average one |
|---|---|---|
| Marshal | 24 of 24 | 11 of 24 |
| Red Thane | 23 of 24 | 8 of 24 |

## The Tide Admiral, 25 Dec (average player, no ally)
| commander | seeds 1 to 24 | seeds 25 to 36, on which nothing was tuned |
|---|---|---|
| Tide Admiral | 11 of 24 | 6 of 12 |
| Marshal (Twin Turrets in the place of frost and lightning) | 13 of 24 | 4 of 12 |
| Red Thane | 8 of 24 | 7 of 12 |
| Toll Keeper | 11 of 24 | 9 of 12 |

Twelve runs say little: three wins more or less are chance. With his first numbers he won 5 of 12, before the last step 9 of 24; he became even by the mana of the first throw (2, a big one 6), a start with less stone, cheaper Conch Horn (65 gold) and Harpoon Skiff (80 gold), and more damage on seven towers. The longest night of a run lasts as long as with the others (136 s against 136 to 140).
As an ally he first lent only what throws and holds, and the Toll Keeper won 1 of 12 with him. With his lightning in the place of the Rain Drum: 5 of 12. Whoever leads never gets lent what he has himself (`Alliance.lends`).
The Kraken Cradle squeezes whom it holds once a second (3436 for every 100 paid, the mean of its tier is 3800); the bots seldom buy the Harpoon Skiff.

First the kettle and the vent did two thirds of the Thane's damage, and nights of flyers broke him: only his rockets and dragon reached them. So: axes strike flyers too (a dot for every start), kettle 9 to 7.5, vent 34 to 29, rockets 27 to 34, dragon 62 to 74. Again: `python tools/table.py runs --seeds=1-24 --commander=thane --at-once=4`.
The first valley got two ironclads and three sneaks in night 3 and no flyers: with more, `tools/start.sh check` was no longer fair.

## All four after the join, 25 Dec (tactics, champion, water, Admiral; fair player, no ally)
| commander | seeds 1 to 24 | seeds 25 to 36, on which nothing was tuned | Three Roads, 1 to 12 |
|---|---|---|---|
| Marshal | 12 of 24 | 7 of 12 | 4 of 12 |
| Red Thane | 11 of 24 | 4 of 12 | 2 of 12 |
| Toll Keeper | 13 of 24 | 4 of 12 | 6 of 12 |
| Tide Admiral | 12 of 24 | 6 of 12 | 3 of 12 |

Before the prices were set right: Toll Keeper 7, Admiral 18 of 24. His own towers became dearer, her strikers cheaper; enemies, Marshal and Thane stayed. A cheaper Hiring Hall made her worse (3 of 24): the bot then buys more of them and it strikes little for its gold.
