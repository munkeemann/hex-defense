"""The grounds the human towers stand on, for Blender: the same table as SHAPES in game/scripts/hex.gd (change it there AND here).
    from shapes import centres, front      centres("hook") -> [(x, y), ...] of its hexagons, the middle of the ground at (0, 0), north = +Y (Godot -Z)"""
import math
S3 = 3**.5
CELLS = {"dot": [(0,0)], "pair": [(0,0),(1,-1)], "triangle": [(0,0),(-1,1),(0,1)], "row": [(0,0),(0,1),(0,2)], "chevron": [(0,0),(1,0),(-1,1)], "rhombus": [(0,0),(1,0),(-1,1),(0,1)],
    "hook": [(0,0),(0,1),(0,2),(1,2)], "propeller": [(0,0),(0,-1),(1,0),(-1,1)], "zigzag": [(0,0),(-1,1),(1,0),(2,-1)], "crescent": [(0,0),(1,0),(1,1),(-1,2),(-1,1)], "cross": [(0,0),(0,1),(0,2),(0,3),(1,1),(-1,2)], "flower": [(0,0),(0,-1),(1,-1),(1,0),(0,1),(-1,1),(-1,0)],
    "ring": [(0,0),(1,0),(0,-1),(1,-1),(-1,0)],
    "little_trebuchet": [(0,0),(0,1),(-1,1),(-1,2)]}
CELLS["burial_cart"] = [(0,0),(1,0)]          # box and poles
CELLS["coffin_nailer"] = [(0,0),(1,0),(2,0)]          # a row that lies slantwise
CELLS["nine_black_bells"] = [(0,0),(1,0),(2,0),(3,0),(0,1),(0,2),(0,3),(1,2),(2,1)]
CELLS["raven_parliament"] = [(0,0),(1,0),(2,0),(-1,1),(-2,2),(0,-1),(0,-2)]
CELLS["seat_tollkeeper"] = [(0,0),(1,-1),(-1,0)]          # the counting house of an allied Toll Keeper (art/castle_tollkeeper.py): bent like an elbow, its tower in the bend, the yard between its wings looks north
FRONT = {"pair": -1, "triangle": 1, "ring": 1, "little_trebuchet": 1}          # steps of 30 degrees clockwise from north; all others look north
FRONT["burial_cart"] = 4
FRONT["coffin_nailer"] = -2
CELLS["ledger_house"] = [(0,0),(1,0),(0,1),(1,1)]          # two pages side by side, each two fields long
CELLS["gargoyle_ledge"] = [(0,0),(1,0),(2,-1),(3,-1)]
CELLS["black_ferry"] = [(0,0),(1,0),(2,0),(3,0),(0,1),(1,1)]
CELLS["locked_mausoleum"] = [(0,0),(1,0),(0,1),(1,1),(1,-1)]
CELLS["toll_house"] = [(0,0),(-1,0),(-1,1),(1,0),(2,0)]
CELLS["hiring_hall"] = [(0,0),(1,0),(2,0),(-1,1),(-2,2)]
CELLS["old_raven"] = [(0,0),(1,0),(-1,0),(0,-1),(0,-2),(-1,1),(-2,2)]
FRONT.update(toll_house=4)
FRONT.update(old_raven=4)
CELLS["caltrop_barrow"] = [(0,0),(1,0)]; FRONT["caltrop_barrow"] = -2          # name: caltrop_barrow. The box, the handles
CELLS["swinging_log"] = [(0,0),(1,0),(2,0)]; FRONT["swinging_log"] = 1          # name: swinging_log. A row, it looks across itself
CELLS["barrel_ramp"] = [(0,0),(1,0)]          # the lip first, the stack behind it
CELLS["long_parapet"] = [(0,0),(1,0),(2,0),(3,0)]
FRONT["barrel_ramp"] = -2; FRONT["long_parapet"] = 1
CELLS["chain_carousel"] = [(0,0),(1,-1),(0,1),(-1,1),(0,-1)]          # an X: the hub and one hexagon under each arm
CELLS["mast_nets"] = [(0,0),(1,0),(2,0),(3,0)]; FRONT["mast_nets"] = 1          # a straight row, it looks across
CELLS["falling_wall"] = [(0,0),(1,0),(2,0),(3,0),(2,-1)]; FRONT["falling_wall"] = 7          # a straight row of wall, the winch behind its middle
CELLS["seat_thane"] = CELLS["triangle"]; FRONT["seat_thane"] = 1          # the forge hall of the Red Thane as an ally: the hall on two hexagons, the anvil porch on the one in front
def centres(shape):
    P = [(1.5*q, -S3*(r+.5*q)) for q, r in CELLS[shape]]; mx, my = sum(p[0] for p in P)/len(P), sum(p[1] for p in P)/len(P); return [(x-mx, y-my) for x, y in P]
def front(shape): a = math.radians(30*FRONT.get(shape, 0)); return (math.sin(a), math.cos(a))          # a direction (x, y)
CELLS["giant_slingshot"] = [(0,0),(-1,0),(1,-1),(0,1)]          # a Y: two prongs to the north, the stem to the south
CELLS["hound_kennels"] = [(0,0),(-1,0),(0,-1),(1,-1),(1,0)]; FRONT["hound_kennels"] = 7          # the ground of the ring, but it looks out of its open side
CELLS["salvage_yard"] = [(0,0),(1,0),(0,1),(1,1)]          # a slanted block of four
CELLS["great_storehouse"] = [(0,0),(1,0),(2,0),(0,1),(1,1),(2,1)]          # a double row of bays, three long
CELLS["stone_terrace"] = [(0,0),(1,0),(2,0),(0,1),(1,1),(0,2)]; FRONT["stone_terrace"] = 1          # the low step of three looks out, the top one stands behind
CELLS["council_ring"] = [(0,0),(1,0),(1,1),(0,2),(-1,2),(-1,1)]          # six round an open middle
CELLS["great_turntable"] = [(0,0),(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)]          # one and a full ring
CELLS["great_portcullis"] = [(0,0),(-1,0),(-1,1),(3,0),(4,0),(4,-1)]; FRONT["great_portcullis"] = 1          # three under each tower; the road runs through between them
CELLS["seat_marshal"] = [(0,0),(1,-1)]; FRONT["seat_marshal"] = -1          # the knights' hall of an allied Marshal (art/castle_marshal.py): the hall on one hexagon, its tower on the other
CELLS["conch_horn"] = [(0,0),(0,1)]          # the blue towers of the Tide Admiral (art/sw14.py, art/sw15.py): the mouth in front, the coils behind it
CELLS["harpoon_skiff"] = [(0,0),(0,1),(0,2)]          # a rowing boat, bow in front
CELLS["eel_run"] = [(0,0),(-1,1),(1,0),(2,-1)]          # a channel that winds
CELLS["whirlpool_ring"] = [(0,0),(0,1),(1,1),(2,0),(2,-1),(1,-1)]          # six round an open eye
CELLS["gulper_serpent"] = [(0,0),(1,-1),(2,-1),(2,0),(3,0),(4,-1)]; FRONT["gulper_serpent"] = 2          # from the tail to the head
CELLS["kraken_cradle"] = [(0,0),(1,0),(1,1),(-1,1),(-2,1),(0,-1),(1,-2)]          # the pool and three bent arms
CELLS["sky_whale"] = [(0,0),(1,0),(2,0),(3,0),(1,-1),(0,1),(4,-1),(3,1)]; FRONT["sky_whale"] = 10          # snout, back, two fins, two flukes
CELLS["thorn_hedge"] = [(0,0),(1,0),(2,0)]          # the green towers of the Druid (art/sw17.py, art/sw18.py): a hedge in a wavy line
CELLS["bough_bow"] = [(0,0),(1,0),(1,1)]          # a bent branch, an elf at each end
CELLS["owl_hollow"] = [(0,0),(1,-1),(-1,0)]          # the trunk and two boughs
CELLS["wild_hives"] = [(0,0),(1,0),(1,1),(2,1)]          # a crooked branch
CELLS["elven_treewalk"] = [(0,0),(1,0),(-1,0),(2,0),(-2,0)]; FRONT["elven_treewalk"] = 1          # a bridge between two trees
CELLS["vine_serpent"] = [(0,0),(1,0),(1,1),(2,1),(3,0),(4,0),(4,1),(5,1)]; FRONT["vine_serpent"] = 4          # from the tail to the head
CELLS["hundredeyed_peacock"] = [(0,0),(0,-1),(0,-2),(0,1),(1,0),(-1,1),(0,2),(1,1),(-1,2)]          # body, neck, head, and the fan behind him
CELLS["twin_turrets"] = [(0,0),(1,0),(2,0),(2,1),(2,2)]; FRONT["twin_turrets"] = 8          # a turret at each end, a bent walk between them
CELLS["seat_admiral"] = [(0,0),(0,1)]          # the old flagship of an allied Tide Admiral (art/castle_admiral.py): a stout ship hauled ashore, bow to the north
CELLS["seat_druid"] = [(0,0),(0,1),(0,2)]          # the fallen oak of an allied Green Druid (art/castle_druid.py): one great hollow trunk that lies on the land, its door to the north
