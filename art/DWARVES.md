# The Dwarves: the look of the Red Thane's towers (24 Dec 2026)

A mountain forge, not a machine hall. Rules for origin, north, Foot, Head, Muzzle, Lv2, Lv3 and the clips are those of HUMANS.md.

- **Stone**: dark basalt and warm grey granite in big square-cut blocks with chamfered corners. Few rows, large blocks, a dark basalt slab on top. No cream stone.
- **Metal**: black iron with rivets, brass and copper trim. Brass takes the place of the Humans' gold.
- **Cloth**: deep red with a brass hem and the hammer sign. No blue anywhere.
- **Light**: embers and forge light in narrow slits, coals, fire bowls. Runes only as thin glowing lines.
- **Proportions**: short and thick, wider than high.
- **People**: broad dwarves with fiery braided beards, brass rings, round iron helms.
- **Never**: pipes, gauges, factory chimneys, fuel drums. Kegs, crates, ingots, chains, anvils.
- One idea per tower; it must read from the game's camera, 52 degrees from above.

## Tools
`from dwarves import *` (art/dwarves.py) turns the kit's palette: "marble" is granite, "royal" deep red, "gold" brass, so ring_wall, hewn, pave, tiled_roof, cloth come out dwarven. Its own things: paving, tower_block, slab, slit, banner, hammer_sign, rune, bowl, coals, dwarf, arm, axe, flicker, done (tower), parts (upgrades).

    python art/build.py dwarf_a.py --only=axes            the tower
    python art/build.py dwarf_a.py --only=axes_trim       its six upgrade parts
    python art/build.py look.py --out=x "--put=axes@0,0+3^aba"     as the game shows it: +1..+3 = which of Lv2, Lv3 stand, ^aba = the picks

## Upgrade parts
`A1 B1 A2 B2 A3 B3` stand still, `HA1` turns with the Head, `A1_Hammer` rides on the model's moving part `Hammer` (Tower.ride). All are made in the place of the model at rest. Look at all eight combinations, with the Head turned as far as its reach goes: nothing may stand inside anything else.
