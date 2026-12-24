"""The grounds the human towers stand on, for Blender: the same table as SHAPES in game/scripts/hex.gd (change it there AND here).
    from shapes import centres, front      centres("hook") -> [(x, y), ...] of its hexagons, the middle of the ground at (0, 0), north = +Y (Godot -Z)"""
import math
S3 = 3**.5
CELLS = {"dot": [(0,0)], "pair": [(0,0),(1,-1)], "triangle": [(0,0),(-1,1),(0,1)], "row": [(0,0),(0,1),(0,2)], "chevron": [(0,0),(1,0),(-1,1)], "rhombus": [(0,0),(1,0),(-1,1),(0,1)],
    "hook": [(0,0),(0,1),(0,2),(1,2)], "propeller": [(0,0),(0,-1),(1,0),(-1,1)], "zigzag": [(0,0),(-1,1),(1,0),(2,-1)], "crescent": [(0,0),(1,0),(1,1),(-1,2),(-1,1)], "cross": [(0,0),(0,1),(0,2),(0,3),(1,1),(-1,2)], "flower": [(0,0),(0,-1),(1,-1),(1,0),(0,1),(-1,1),(-1,0)],
    "ring": [(0,0),(1,0),(0,-1),(1,-1),(-1,0)],
    "little_trebuchet": [(0,0),(0,1),(-1,1),(-1,2)]}
FRONT = {"pair": -1, "triangle": 1, "ring": 1, "little_trebuchet": 1}          # steps of 30 degrees clockwise from north; all others look north
def centres(shape):
    P = [(1.5*q, -S3*(r+.5*q)) for q, r in CELLS[shape]]; mx, my = sum(p[0] for p in P)/len(P), sum(p[1] for p in P)/len(P); return [(x-mx, y-my) for x, y in P]
def front(shape): a = math.radians(30*FRONT.get(shape, 0)); return (math.sin(a), math.cos(a))          # a direction (x, y)
