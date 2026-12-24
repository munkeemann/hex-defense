"""OLD LAND (rules 3, straight roads). The game no longer grows this: its land is game/scripts/grow.gd (rules 4). Kept only for the old paintings of tools/round7.py.
THE GROWING VALLEY: land that is added piece by piece during a run. Rules in plain words: art/LAND.md. Pictures: tools/growdraw.py. Proof: tools/growcheck.py.
python tools/grow.py [seed] [pieces]     -> plays one run with the simple player and prints what happened

HOW IT WORKS
1. The world is a TREE OF VALLEY LINES. A line is a chain of nodes 1.5 units apart; each node knows its place, heading, floor half width, river, road lane and floor level.
2. The height of ANY hexagon = a stair of its distance beyond the nearest floor. Slow waves from the seed push the stairs in and out, so ridges run on along the lines, also where
   nobody owns the land (the mist). Between two valleys the stairs are drawn together so that a real crest stands in the middle.
3. A land card adds one line (a fork: two) at an open mouth. It starts with exactly the place, heading, width, river, lane and level of that mouth, so both sides of the joint obey the
   same rule. Then the card sets its landforms in valley coordinates: u along 0..1, v across in units (v > 0 is right of someone walking outward).
4. Hexagons that are owned are never written again. Where the new line changes the rule beside owned land, the difference is faded out over five new hexagons.
5. EVERY MOUTH KEEPS A FREE WAY NORTH, for itself alone: at most four bends, then straight on to the rim of the world, wide enough for four of the cards (The Narrows, The Balcony,
   Rock Steps, Broken Bridge). A card that would take away the way of any mouth does not fit; those four always fit along the way itself. So no mouth can ever be shut in.
6. ROADS NEVER MOVE: the old gate becomes a milestone, and the new road is only worked out from the new gate to the milestone.
7. SIGHT RULE: south of a floor the land rises at most 2.4 levels per row, so no wall hides the floor from the game camera."""
import copy, ctypes, math, sys, time
import numpy as np
try: _k = ctypes.windll.kernel32; _k.GetCurrentProcess.restype = ctypes.c_void_p; _k.SetPriorityClass(ctypes.c_void_p(_k.GetCurrentProcess()), 0x40)
except Exception: pass
S3 = math.sqrt(3.0); STEP = .7; RAD = math.pi / 180.0
# ==================== THE SAME IN BOTH LANGUAGES ==================== game/scripts/grow.gd is this file once more in GDScript and must give the same land to the last hexagon. So: random numbers from whole
# 32-bit steps, sine and cosine from plain sums and products, no powers, no hypot, nothing that a library may round in its own way
M32 = 0xFFFFFFFF
class Dice:
    def __init__(s, *seeds):
        s.s = 0x9E3779B9
        for k in seeds: s.s = Dice.mix(s.s ^ (int(k) & M32))
    @staticmethod
    def mix(z): z = ((z ^ (z >> 16)) * 0x21F0AAAD) & M32; z = ((z ^ (z >> 15)) * 0x735A2D97) & M32; return z ^ (z >> 15)
    def next(s): s.s = (s.s + 0x9E3779B9) & M32; return Dice.mix(s.s)
    def integers(s, n): return s.next() * n >> 32
    def random(s): return s.next() / 4294967296.0
    def uniform(s, a, b): return a + (b - a) * s.random()
    def choice(s, w):          # an index, by whole-number weights
        x = s.integers(sum(w)); i = 0
        while x >= w[i]: x -= w[i]; i += 1
        return i
    def permutation(s, n):
        p = list(range(n))
        for i in range(n - 1, 0, -1): j = s.integers(i + 1); p[i], p[j] = p[j], p[i]
        return p
_S = [a / float(1 << b) for a, b in ((-6004799503160649, 55), (4803839602522278, 59), (-7320136532976085, 65), (6506786730409597, 71), (-7571127717829867, 78), (6149819165824380, 85))]
_C = [a / float(1 << b) for a, b in ((6004799503160652, 57), (-6405119470031223, 62), (7320136533611920, 68), (-5205429506036397, 74), (5047440159060420, 81), (-7031281271978196, 89))]
def trig(a):          # sine, cosine
    a = np.asarray(a, float); k = np.floor(a * .636619772367581 + .5); y = (a - k * (1686629713 / 1073741824.0)) - k * (4701928774853425 / float(1 << 86)); z = y * y; S, C = _S, _C
    s = y + y * z * (S[0] + z * (S[1] + z * (S[2] + z * (S[3] + z * (S[4] + z * S[5]))))); c = 1.0 - z * .5 + z * z * (C[0] + z * (C[1] + z * (C[2] + z * (C[3] + z * (C[4] + z * C[5]))))); q = k.astype(np.int64) & 3
    return np.where(q == 0, s, np.where(q == 1, c, np.where(q == 2, -s, -c))), np.where(q == 0, c, np.where(q == 1, -s, np.where(q == 2, -c, s)))
def trig1(a): s, c = trig(a); return float(s), float(c)
def rnd(x): return np.floor(np.asarray(x) + .5)          # halves always up
# ---- the sheet all land is written on: 512 columns, so number & 1 says whether a hexagon lies in an odd column
C0, C1, R0, R1 = -256, 255, -282, 34; NC, NR = C1 - C0 + 1, R1 - R0 + 1; NN = NC * NR; WEST, NORTH = 340.0, -430.0          # no line goes further out than that
_r, _c = np.mgrid[R0:R1 + 1, C0:C1 + 1]; ODD = _c & 1; X = 1.5 * _c; Z = S3 * (_r + .5 * ODD); FX, FZ = X.ravel(), Z.ravel()
def _nb(d): o = ODD; dc = (0, 1, 1, 0, -1, -1)[d]; dr = (o * 0 - 1, o - 1, o, o * 0 + 1, o, o - 1)[d]; return np.clip(_r + dr - R0, 0, NR - 1) * NC + np.clip(_c + dc - C0, 0, NC - 1)
NB = np.stack([_nb(d).ravel() for d in range(6)], 1)          # the six neighbours, in the game's order of directions
def cells(x, z):          # the hexagon a point lies in
    x = np.asarray(x, float); z = np.asarray(z, float); c = rnd(x / 1.5).astype(int); r = rnd(z / S3 - .5 * (c & 1)).astype(int); b = np.clip(r - R0, 0, NR - 1) * NC + np.clip(c - C0, 0, NC - 1)
    k = np.concatenate([b[..., None], NB[b]], -1); dx = FX[k] - x[..., None]; dz = FZ[k] - z[..., None]; return np.take_along_axis(k, (dx * dx + dz * dz).argmin(-1)[..., None], -1)[..., 0]
def cell(x, z): return int(cells(x, z))
KINDS = "none forest crystal rocks ice tarn fall field oak king ruin pier castle gate turf brook moor foot post".split()
NONE, FOREST, CRYSTAL, ROCKS, ICE, TARN, FALL, FIELD, OAK, KING, RUIN, PIER, CASTLE, GATE, TURF, BROOK, MOOR, FOOT, POST = range(19)
SOLID = np.isin(np.arange(19), [FOREST, CRYSTAL, ROCKS, ICE, TARN, FALL, OAK, KING, RUIN, PIER, CASTLE, FOOT, POST])          # nobody walks or builds there. TARN: water on high land, BROOK: a ford through it, TURF: green on high land, MOOR: flat stone that carries every tower, FOOT: the six hexagons round a king, POST: the marshal's place
HOLY = np.isin(np.arange(19), [ICE, TARN, FALL, OAK, KING, RUIN, PIER, CASTLE, FOOT, POST])          # never levelled for a glade
LOOKS = [0, 1, 2, 2, 3, 3, 3, 4, 4, 4, 4, 4, 4, 5, 5, 5, 5]

W0 = 8.0; OWN = 5.0; FAN = 80.001 * RAD; MOUTHS = 4; RIDGE = 13.0; CREST = 13.0; HIGH = 3          # floor half width at a mouth; owned ridge; steepest heading; most open mouths; least ridge between two valleys; where the crest stands; level of a high valley
# four characters of wall: (distance beyond the floor, level). A very slow wave decides which one stands where, so each runs on over three or four pieces
WALLS = [[(0, 1), (3.4, 2), (6.6, 5), (9.4, 9), (12.6, 13), (16, 15)],          # meadow terraces: green steps, gold, brown, then giant stairs
         [(0, 1), (2.2, 4), (6.0, 8), (10.6, 12), (14.2, 14)],          # broad crag shelves with sheer faces
         [(0, 1), (1.9, 3), (4.8, 7), (8.0, 11), (11.6, 14), (15, 15)],          # giant stairs
         [(0, 1), (2.1, 9), (6.0, 13), (10.5, 15)]]          # a sheer wall
TURNS = (-45, -22, 0, 22, 45)
def smooth(t): t = np.minimum(np.maximum(t, 0), 1); return t * t * (3 - 2 * t)
def through(pts, u):          # a value led softly through (u, value) points; flat at both ends, so joints have no kink
    o = np.full_like(u, pts[0][1], dtype=float)
    for (a, x), (b, y) in zip(pts, pts[1:]): o = np.where(u >= a, x + (y - x) * smooth((u - a) / (b - a + 1e-9)), o)
    return o
def steps(pts, u):          # the same with straight ramps: floor levels
    o = np.full_like(u, pts[0][1], dtype=float)
    for (a, x), (b, y) in zip(pts, pts[1:]): o = np.where(u >= a, x + (y - x) * np.minimum((u - a) / (b - a), 1.0), o)
    return o

# ==================== THE CARDS ====================
# L length, w half width of the floor in the middle; river, lane: (u, v) points on the way; walls: -1 terraces .. +1 sheer (left, right); fork: headings of the two arms;
# level: (u, floor level) points; needs: floor level of the mouth it wants. role: room strong riches wonder fork. often: how common it is
# hang: where along the valley a shelf with a lake hangs in the wall. look, why, danger: what the card says; all of it is true in the game as it is. gift: (rule, words), something the game itself must learn first; the card is silent about it until then
CARDS = {}
def card(name, role, often, look, why, danger, **k):
    def add(f): CARDS[name] = dict(name=name, role=role, often=often, look=look, why=why, danger=danger, do=f, **{**dict(w=8.5, L=15.0, river=[(.5, 3.4)], lane=[(.5, -2.4)], walls=(0, 0), fork=None, turns=TURNS, needs=None, level=None, ford=.5, wide=1.0, gift=None), **k}); return f
    return add
# ---- room
@card("Long Meadow", "room", 1.3, "a wide calm meadow with a low green rise and a wheat field", "Most room for the biggest towers", "Hardly any high ground for towers", L=16.5, w=13.5, river=[(.5, 9.0)], lane=[(.5, 2.4)], walls=(-.5, -.3))
def _(g): g.table(.46, -7.0, 6.4, 1, rv=5.0); g.field(.86, -9.6, 2.6, 2.2)
@card("Crescent Lake", "room", 1.0, "an old bend of the river, now a still lake round a wooded isle", "A wide shore, room for big towers", "The lake takes ground from the towers", w=13.0, river=[(.5, 8.8)], lane=[(.5, 1.4)], walls=(-.5, -.1))
def _(g): g.lake(.5, -8.4, 5.8, 3.5); g.table(.5, -10.6, 3.8, 1, rv=2.6, water=True); g.wood(.5, -11.0, 2.4, 1.6)
# ---- strong places
@card("Twin Tables", "strong", 1.0, "two flat-topped rocks, one on each side of the road", "High ground on both sides of the road", "The tables take room from the meadow", w=11.5, river=[(.5, 1.4)], lane=[(.3, -2.0), (.7, -2.4)], walls=(.1, -.2))
def _(g): g.table(.32, 7.9, 4.1, 7); g.table(.66, -7.6, 4.3, 6)
@card("The Narrows", "strong", 1.0, "two rock spurs reach out of the ridges and almost touch", "Everybody must pass one gap", "Little room between the spurs", w=8.4, river=[(.5, 2.0)], lane=[(.5, -1.4)], walls=(.6, .6))
def _(g): g.spur(-1, .5, 4.0, 7); g.spur(1, .54, 4.6, 9)
@card("The Balcony", "strong", 1.0, "a long shelf high in the ridge, right above the road", "A whole row of high places for towers", "Only one side is strong", w=8.6, river=[(.5, -3.8)], lane=[(.5, 4.0)], walls=(.1, .3))
def _(g): g.ledge(1, .08, .92, .4, 8.4, 5)
@card("Ford of the Islands", "strong", .8, "the river spreads out, the road wades between two rock islands", "Two high rocks right beside the ford", "Towers on the banks stand far apart", gift=("wade", "Whoever wades is slow"), w=11.0, river=[(.5, 0)], lane=[(.28, -2.0), (.5, 0), (.72, -2.0)], walls=(-.2, .2), ford=None)
def _(g): g.lake(.5, 0, 5.4, 7.6); g.table(.5, 5.0, 2.8, 5, water=True); g.table(.5, -5.0, 3.0, 6, water=True)
@card("The Stair", "strong", .7, "the valley climbs three broad steps, the river falls over them", "Broad steps, each higher than the last", "Enemies come down from a high valley", L=16, w=8.6, river=[(.5, 4.0)], lane=[(.5, -2.0)], walls=(.2, .2), needs=0, level=[(0, 0), (.14, 0), (.86, HIGH), (1, HIGH)])
def _(g): g.table(.80, -8.0, 3.2, 3); g.wood(.2, -8.6, 2.6, 1.7)
# ---- riches
@card("The Old Wood", "riches", 1.0, "a hill with old forest bars half the valley, the road bends round it", "Much timber for your lumber camps", "The hill hides the road from low towers", w=11.0, river=[(.5, 8.0)], lane=[(.22, -2), (.5, 3.4), (.78, -2)], walls=(-.3, -.2))
def _(g): g.table(.5, -5.8, 5.2, 2, rv=5.4); g.table(.5, -8.2, 3.2, 4, rv=3.0, kind=TURF); g.wood(.42, -4.6, 4.2, 3.0)
@card("Crystal Gorge", "riches", .9, "a deep side gorge full of blue crystal", "Crystal for magic towers", "No towers on the wall above the gorge", w=10.0, river=[(.5, -6.4)], lane=[(.5, 1.8)], walls=(.2, .8))
def _(g):
    g.gorge(1, .5, 11)
    for v, r in ((7.8, 1.2), (9.8, .9), (13.0, 1.8), (16.6, 1.8)): g.put(CRYSTAL, .5, v, r=r)
@card("Rock Steps", "riches", 1.0, "broad stone steps climb out of the valley, loose rock on each", "Broad stone steps, high tower places", "Bare steps, no wood near", gift=("boulders", "Loose rock feeds the mines beside it"), w=9.4, river=[(.5, 5.4)], lane=[(.5, 1.6)], walls=(.3, -.2))
def _(g): g.step(-1, .16, 6.0, 3.6, 2); g.step(-1, .40, 7.4, 3.8, 4); g.step(-1, .64, 8.8, 3.8, 6); g.step(-1, .88, 10.4, 3.2, 8); g.put(ROCKS, .14, -8.6, r=1.2); g.put(ROCKS, .42, -10.0, r=1.2); g.put(ROCKS, .66, -11.4, r=1.8)
@card("Broken Bridge", "riches", .7, "the piers of a giants' bridge from ridge to ridge", "Two stone platforms above the road", "Little room for big towers", gift=("boulders", "The old stones feed a mine beside them"), w=9.4, river=[(.5, 1.6)], lane=[(.5, -2.9)], walls=(.5, .5))
def _(g):
    g.table(.5, -10.0, 3.7, 7, rv=3.7); g.table(.5, 10.0, 3.7, 7, rv=3.7)
    g.put(ROCKS, .30, 6.2, r=1.2); g.put(ROCKS, .76, -6.6, r=1.2)
    for v in (-5.6, 5.6): g.put(PIER, .5, v)
# ---- wonders (each at most once in a run)
@card("Hanging Valley", "wonder", .7, "a high green shelf with a lake that falls down the wall into a pool", "A high green shelf carries every tower", "The pool makes the ground beside it wet", gift=("mana", "The falls give mana"), w=9.0, river=[(.5, .6)], lane=[(.5, -3.6)], walls=(-.2, .7), hang=.52)
def _(g): g.hang(1, .52, 6.2, 5.2, 7); g.wood(.80, 13.2, 2.4, 1.8); g.put(CRYSTAL, .2, 7.2)
@card("Glacier Bowl", "wonder", .7, "a round bowl under blue ice, a tongue of ice hangs over the wall", "Good level ground below the ice", "Nothing can be built on the ice", gift=("frost", "Frost towers near the ice are stronger"), w=8.8, river=[(.5, 3.8)], lane=[(.5, -1.2)], walls=(.7, 0))
def _(g): g.bowl(-1, .5, 6.0, 9); g.fan(-1, .5, 4.4)
@card("The Golden Oak", "wonder", .6, "an old golden oak on a green isle in the river", "Wide shores round the isle of the oak", "Some of the road is out of reach", gift=("oak", "Towers near the oak strike faster"), w=11.5, river=[(.5, .4)], lane=[(.24, -4.6), (.5, -7.8), (.76, -4.6)], walls=(-.4, -.4))
def _(g): g.lake(.5, .4, 5.6, 5.6); g.table(.5, .4, 3.6, 1, water=True); g.put(OAK, .5, .4)
@card("Stone Kings", "wonder", .6, "two giant kings of stone guard a sheer pass", "Everybody passes between the two kings", "A narrow pass, few places for towers", gift=("kings", "Between the kings enemies walk slower"), w=8.4, river=[(.5, 1.8)], lane=[(.5, -1.8)], walls=(.9, .9))
def _(g): g.spur(-1, .5, 6.2, 4, bluff=2); g.spur(1, .5, 6.2, 4, bluff=2); g.put(KING, .5, -7.2); g.put(KING, .5, 7.2)
@card("Lake beyond the Pass", "wonder", 1.6, "the high valley comes down to a new lake and a new river", "Enemies must climb up to your towers", "Beyond the pass the land lies low", L=18, w=11.0, river=[(.2, 1), (.70, 0)], lane=[(.45, -3.0), (.70, -7.6), (.90, -4.0)], walls=(-.2, .1), needs=HIGH, level=[(0, HIGH), (.04, HIGH), (.60, 0), (1, 0)], dry=(.12, .50), ford=None)
def _(g): g.lake(.74, .4, 4.6, 5.6); g.table(.74, 1.2, 2.3, 1, water=True); g.wood(.74, 1.2, 1.7, 1.7)
# ---- forks (one more mouth, one more front, double loot)
@card("Two Rivers", "fork", 1.0, "two valleys and two rivers meet at a wooded prow", "Room along two roads, a wooded hill", "Enemies come from two sides", gift=("loot", "The second road pays double loot"), L=19, w=8.6, fork=(-52, 52), turns=(-18, 0, 18), river=[(.5, 1.8)], lane=[(.5, -2.8)], walls=(-.1, .2))
def _(g): p = g.crotch(1.0); g.table_at(*p, 3.6, 2); g.wood(.55, 8.4, 2.4, 2)
@card("Fortress Rock", "fork", .7, "a ruined fortress on a great rock between two roads", "One great rock reaches both roads", "Enemies come from two sides", gift=("loot", "The second road pays double loot"), L=20, w=8.4, fork=(-52, 52), turns=(-15, 0, 15), river=[(.5, -2.6)], lane=[(.5, 0)], walls=(.3, .3), wide=.8, wonder=True)          # both roads run close under the rock and the ruin stands at its back: from its front a tower of range 2 reaches both
def _(g): p = g.crotch(4.5); g.table_at(*p, 5.5, 7); g.trio(RUIN, p[0], p[1] - 3.3, 7); g.wood(.6, -8.6, 3.0, 1.8)
@card("Wide Basin", "fork", .7, "a great round bowl with a lake, two valleys leave it", "Room for everything", "Two roads, with long ways between", gift=("loot", "The second road pays double loot"), L=21, w=12.5, fork=(-54, 54), turns=(-12, 0, 12), river=[(.4, 2.0)], lane=[(.4, -6.4)], walls=(-.7, -.7))
def _(g): g.lake(.34, 2.0, 5.4, 4.0); g.table(.42, -7.6, 4.2, 1, rv=2.8); g.wood(.58, -10.6, 3, 2.2)
@card("High Side Valley", "fork", .8, "a green side valley climbs away through the flank of the ridge", "A high corner of rock sees both roads", "The second road comes from above", gift=("loot", "The second road pays double loot"), L=20, w=8.4, fork=(-40, 62), turns=(-15, 0, 15), river=[(.5, -2.6)], lane=[(.5, 0)], walls=(.1, .1), wide=.8, needs=0, level2=[(0, 0), (.40, 0), (.94, HIGH), (1, HIGH)])
def _(g): p = g.crotch(3.0); g.table_at(*p, 4.6, 6); g.wood(.35, -8.4, 3.4, 1.8)
SEE = (2, 4, 5, 7, 9, 11, 13)          # how much higher the land may stand 1, 2, 3 ... rows south of something the player must see
PLAIN = dict(w=9.4, L=15.0, river=[(.5, 1.0)], lane=[(.5, -1.0)], walls=(0, 0), fork=None, level=None, wide=1.0)
ROLES = ("room", "strong", "riches", "wonder", "fork")

# ==================== THE HOME VALLEYS ==================== (always one of these, mirrored or not)
HOMES = {}
def home(name, **k):
    def add(f): HOMES[name] = dict(name=name, do=f, **{**dict(w=10.4, L=37.0, river=[(.3, 6.6), (.62, 2.0)], lane=[(.3, -2.6), (.6, -3.6)], walls=(-.5, .1), castle=(.30, -7.2), fork=None, level=None, wide=1.0, bend=0, rock=1), **k}); return f
    return add
@home("The King's Meadow", walls=(-.2, -.4))          # as in the mood picture: castle and knoll left, broad river right, woods on both sides
def _(g): g.table(.44, -2.2, 3.3, 2, rv=3.0); g.wood(.60, -9.8, 4.6, 2.6); g.wood(.24, 13.0, 4.6, 2.8); g.put(CRYSTAL, .55, 8.6); g.put(ROCKS, .2, 1.0)
@home("Lake Home", river=[(.3, 7.4), (.62, 6.0)], lane=[(.3, -2.0), (.6, -2.6)], walls=(.2, -.6), bend=10)          # a lake with a wooded isle beside the castle
def _(g): g.lake(.52, 6.4, 7.0, 5.0); g.table(.55, 6.8, 2.6, 1, water=True); g.wood(.55, 6.8, 1.9, 1.9); g.wood(.30, -14.0, 3.6, 2.2); g.table(.60, -8.6, 3.6, 2, rv=3.2); g.put(CRYSTAL, .80, 7.2)
@home("Falls Home", river=[(.3, 6.0), (.62, 3.0)], walls=(-.5, .5), bend=-8)          # a waterfall comes down the wall opposite the castle
def _(g): g.hang(1, .50, 6.4, 5.2, 7); g.wood(.24, 12.2, 4.0, 2.6); g.wood(.60, -10.0, 4.4, 2.4); g.put(CRYSTAL, .74, 7.4)
@home("Table Home", river=[(.3, 5.6), (.62, 0.4)], lane=[(.3, -2.8), (.6, -5.4)], walls=(.5, -.5), bend=14)          # a table mountain keeps watch over the way in
def _(g): g.table(.62, 6.8, 3.9, 7); g.wood(.36, 12.4, 4.0, 2.6); g.wood(.72, -10.4, 4.0, 2.2); g.table(.44, -11.0, 3.2, 3); g.put(CRYSTAL, .46, 8.0); g.put(ROCKS, .8, -7.0)
@home("Castle Rock", river=[(.14, 8.0), (.34, 7.6), (.62, -3.0)], lane=[(.14, 2.6), (.34, 2.0), (.6, 3.2)], walls=(-.4, .3), castle=(.26, -4.6), rock=3, bend=-12)          # the castle stands high on a rock, the river bends round its foot
def _(g): g.wood(.56, -9.4, 4.4, 2.4); g.wood(.26, 14.2, 4.0, 2.2); g.table(.62, 8.6, 3.8, 2, rv=3.2); g.put(CRYSTAL, .80, 6.4); g.put(ROCKS, .46, -9.4)
@home("Twin Shores", w=11.5, river=[(.3, -.6), (.62, 1.0)], lane=[(.3, -3.8), (.6, -4.4)], walls=(-.6, -.6), castle=(.30, -9.0), bend=6)          # the river runs through the middle, meadow on both shores
def _(g): g.table(.42, 8.8, 5.0, 1, rv=3.6); g.field(.44, 9.4, 3.2, 2.2); g.wood(.66, 9.8, 4.2, 2.2); g.table(.56, -10.4, 3.6, 2, rv=3.0); g.wood(.22, 13.4, 3.2, 2.0); g.put(CRYSTAL, .8, -7.6)
ZONE = 19.0; MIST = 8; OUT = -9          # no new hexagon lies further from the new floor; rings of misty land kept round what is owned; a hexagon nobody has looked at
SIZES = (19, 62, 8, 17, 18, 19, 20, 21, 9, 21, 13)          # the slow waves: 0 pushes the walls, 1 picks the stair, 2 landforms, 3-7 the steps of the stairs, 8 floor levels, 9 swells, 10 the rim of what is owned
CAPS = ((16, 15), (15, 13), (14, 12), (13, 12), (12, 9), (11, 9), (9, 7), (8, 7), (7, 5), (5, 4), (4, 3), (3, 2)); LOW = np.empty((8, 17), int)          # the sight rule: LOW[k][level] is what may stand k rows south of a floor (0: no floor near)
for _k in range(8):
    for _l in range(17):
        LOW[_k, _l] = _l
        for _a, _b in CAPS:
            if _k and 1 + 2.4 * _k < _a <= LOW[_k, _l]: LOW[_k, _l] = _b
_BEND = {}
# ==================== THE RUN ====================
# columns of a node: 0 x, 1 z, 2 heading, 3 floor half width, 4 u, 5 s (way from the castle), 6 river v, 7 river half width, 8 lane v, 9 wall left, 10 wall right, 11 floor level, 12 cosine and 13 sine of the heading
class Run:
    def __init__(s, seed, home=None, mirror=None):
        s.seed = seed = seed & M32; r = Dice(seed, 1); s.lev = np.zeros(NN, np.int8); s.own = np.full(NN, -1, np.int16); s.arm = np.full(NN, -1, np.int16); s.kind = np.zeros(NN, np.int8); s.rule = np.zeros(NN, np.int8); s.flo = np.zeros(NN, bool); s.out = np.full(NN, OUT, np.int8); s.outk = np.zeros(NN, np.int8)          # rule: what the height rule alone said when this land was made; flo: floor; out, outk: the misty land round it
        ph = [[r.uniform(0.0, 2 * math.pi) for k in range(4)] for i in range(12)]; di = [[r.uniform(0.0, math.pi) for k in range(4)] for i in range(12)]; s.sway = ph[11][1]; s._waves(ph, di)
        s.lines = []; s.gates = []; s.log = []; s.names = []; s.par = {-1: None, 0: -1}; s.cache = {}; s.stamp = None
        a = list(HOMES)[r.integers(len(HOMES))]; m = 1 if r.integers(2) else -1; s._home(home or a, mirror or m, r)
    def _waves(s, ph, di):          # sin(a + b) = sin a cos b + cos a sin b: one table for the columns, one for the rows, and a wave costs two products of four small numbers
        c = np.arange(C0, C1 + 1); r = np.arange(R0, R1 + 1); f32 = np.float32; s.wv = []
        for i, size in enumerate(SIZES):
            t = [np.empty((NC, 4), f32), np.empty((NC, 4), f32), np.empty((NR, 4), f32), np.empty((NR, 4), f32)]
            for k in range(4):
                sn, cs = trig1(di[i][k]); f = 2 * math.pi / (size * (.75 + .24 * k)); kx, kz = cs * f, sn * f; a, b = trig(kx * (1.5 * c) + kz * (S3 * (.5 * (c & 1))) + ph[i][k]); p, q = trig(kz * (S3 * r)); t[0][:, k] = a / 2.4; t[1][:, k] = b / 2.4; t[2][:, k] = q; t[3][:, k] = p
            s.wv.append(t)
    def noise(s, i, ids):          # four slow waves, about -1..1
        sa, ca, cb, sb = s.wv[i]; c = ids % NC; r = ids // NC; dot = lambda a, b: (a[:, 0] * b[:, 0] + a[:, 1] * b[:, 1] + a[:, 2] * b[:, 2] + a[:, 3] * b[:, 3]).astype(float); return dot(sa[c], cb[r]) + dot(ca[c], sb[r])
    # ---------------- lines
    def _bend(s, a0, turn, L, k, early, sway):          # the shape of a line, remembered: the same few bends come again and again
        key = (a0, turn, L, k, early, sway); o = _BEND.get(key)
        if o is None:
            n = 5 * k; u = np.arange(n + 1) / float(n); ds = L / n; a1 = a0 + turn * RAD; a1 = 0.0 if abs(a1) < .21 else a1          # nearly north becomes north
            sn, _ = trig(2 * math.pi * u); a = a0 + (a1 - a0) * smooth(u / early) + sway * sn * smooth(u * 4) * smooth(4 - 4 * u); hs, hc = trig((a[1:] + a[:-1]) * .5); q, _ = trig(math.pi * u); q = q * q
            o = _BEND[key] = (u[::5], a[::5], (np.concatenate([[0], np.cumsum(hs)]) * ds)[::5], (np.concatenate([[0], np.cumsum(hc)]) * ds)[::5], q[::5])
        return o
    def line(s, g, turn, c, early=1.0, m=1, bare=False, sway=True):          # bare: only place, heading and width (enough to see whether it fits)
        far = min(1.0, max(0.0, (g["s"] - 120) / 60)); hi = g["b"] > 0 or c["level"]; L = c["L"] * (1.0 if g["b"] > 0 or c["level"] or c.get("level2") else 1 - .18 * far); k = max(6, int(rnd(L / 1.5)))          # far from home pieces are shorter and wider, or the nights get too long
        u, a, x, z, q = s._bend(g["a"], turn, L, k, early, 0.0 if c["fork"] or not sway else .34 * trig1(2.4 * g["seg"] + s.sway)[0]); o = np.zeros((k + 1, 14)); o[:, 0] = g["x"] + x; o[:, 1] = g["z"] - z; o[:, 2] = a; o[:, 3] = g["w"] + (W0 - g["w"]) * smooth(u) + (c["w"] + 1.2 * far - W0) * q; o[:, 4] = u; o[:, 5] = g["s"] + u * L; o[:, 13], o[:, 12] = trig(a)
        if bare: o[:, 11] = g["b"]; return o
        rv = through([(0, g["rv"])] + [(p, v * m) for p, v in c["river"]] + [(1, 3.0 * m)], u); lv = through([(0, g["lv"])] + [(p, v * m) for p, v in c["lane"]] + [(1, -2.6 * m)], u)
        r1 = (2.1 if hi else max(2.25, 2.75 - .004 * g["s"])) * c["wide"]; rw = g["rw"] + (r1 - g["rw"]) * smooth(u * 1.6)
        if c.get("dry"): d0, d1 = c["dry"]; rw = np.where((u > d0) & (u < d1), -2.0, rw)
        wl, wr = c["walls"] if m > 0 else c["walls"][::-1]; o[:, 6], o[:, 7], o[:, 8], o[:, 9], o[:, 10], o[:, 11] = rv, rw, lv, wl * q, wr * q, float(g["b"]) if not c["level"] else steps(c["level"], u); return o
    def end(s, p, seg): e = p[-1]; a = float(rnd(e[2] * 16777216.0)) / 16777216.0; return dict(x=float(e[0]), z=float(e[1]), a=a, w=float(e[3]), s=float(e[5]), rv=float(e[6]), rw=float(e[7]), lv=float(e[8]), b=int(rnd(e[11])), seg=seg, open=True)
    def arms(s, g, c, turn, m, bare=False, sway=True):          # the line of a card, or the two lines of a fork
        if not c["fork"]: return [s.line(g, turn, c, 1.0, m, bare, sway)]
        flip = lambda pts: [(p, -v) for p, v in pts]; a, b = c, dict(c, river=flip(c["river"]), lane=flip(c["lane"]), level=c.get("level2")); q1, q2 = c["fork"] if m > 0 else (-c["fork"][0], -c["fork"][1])
        return [s.line(g, turn + q1, a, .62, m, bare), s.line(g, turn + q2, b, .62, m, bare)]
    # ---------------- every mouth keeps a free way north
    def _far(s, seg):          # how far along the valleys from the far end of line seg back to every node of every line
        if s.stamp != len(s.lines): s.stamp = len(s.lines); s.cache = {}; s.P = np.concatenate([l[::2] for l in s.lines]); s.PI = np.concatenate([np.full(len(l[::2]), i) for i, l in enumerate(s.lines)])
        if ("far", seg) not in s.cache:
            up = set(); i = seg
            while i is not None and i >= 0: up.add(i); i = s.par[i]
            leave = {}          # where the way to line i leaves the way home
            for i in range(len(s.lines)):
                j = i; root = None
                while j not in up: root = j; j = s.par[j]
                leave[i] = None if root is None else s.lines[root][0, 5]
            e = s.lines[seg][-1, 5]; s.cache["far", seg] = np.array([e - q if leave[i] is None else e - leave[i] + q - leave[i] for i, q in zip(s.PI, s.P[:, 5])])
        return s.cache["far", seg]
    @staticmethod
    def _apart(t, st, P, sP, slack=0.0):          # nodes t (st: way from the common mouth), nodes P (sP: way to them). Is there room for a ridge between any two floors? More if one lies south of the other
        dx = t[:, 0, None] - P[:, 0]; dz = t[:, 1, None] - P[:, 1]; d = np.sqrt(dx * dx + dz * dz) + 1e-6; return bool((d >= np.minimum(t[:, 3, None] + P[:, 3] + RIDGE + 5 * np.abs(dz) / d, .54 * (st[:, None] + sP)) - slack).all())
    def _open(s, p, fork=False):          # may a floor lie along p, seen from the owned land?
        q = p[len(p) // 2 if fork else len(p) // 3:]; v = np.array([-.85, -.4, 0, .4, .85])[:, None] * q[:, 3]; return bool((s.own[cells(q[:, 0] + v * q[:, 12], q[:, 1] + v * q[:, 13])] < 0).all()) and np.abs(p[:, 0]).max() < WEST and p[:, 1].min() > NORTH
    @staticmethod
    def _long(q):          # what a kept way needs for itself: its bends, then straight north to the rim of the world. Its width and its bends belong to the place, not to the mouth, so what is left of it after one more card is still the same way
        e = q[-1]; k = np.arange(4.5, max(5.0, e[1] + 455), 4.5); r = np.empty((len(k), 6)); r[:, 0] = e[0]; r[:, 1] = e[1] - k; r[:, 2] = 0; r[:, 5] = e[5] + k; r[:, 3] = PLAIN["w"] + 1.2 * np.clip((r[:, 5] - 120) / 60, 0, 1); r[:, 4] = 0; return np.concatenate([q[1::2, :6], r])
    @staticmethod
    def _turns(w): return w[np.r_[True, np.diff(w[:, 4]) < 0], 14].astype(int).tolist()          # the turns of a way, one for each of its four parts
    def _way(s, g, first, others, rest=None, slack=0.0):          # a free way north from mouth g: first = nodes and distances it must keep clear of besides the lines; others = ways of the other mouths [(nodes, way to them)]; rest: what is left of the old way
        deg = g["a"] / RAD; north = lambda a: min(TURNS, key=lambda t: abs(a + t)); snap = lambda a: 0.0 if abs(a) < 12 else a
        for i, lead in enumerate(([rest] if rest else []) + [(), (0,), (22,), (-22,), (45,), (-45,), (0, 0), (22, 22), (-22, -22)]):
            a = deg; ts = []; sl = slack if rest and i == 0 else 0.0
            for i in range(4): t = lead[i] if i < len(lead) else north(a); a = snap(a + t); ts.append(t)
            if abs(snap(deg + ts[0])) > 80.001 or abs(snap(snap(deg + ts[0]) + ts[1])) > 80.001: continue
            q = s._along(g, ts, True)
            if abs(q[-1, 2]) > 1e-6 or not s._open(q): continue
            t = s._long(q); st = t[:, 5] - g["s"]
            if all(s._apart(t, st, P, sP, sl) for P, sP in first) and all(s._apart(t, st, P, sP, sl) for P, sP in others): return q
        return None
    def _along(s, g, ts, bare=False):          # the nodes of a plain valley that takes these turns from mouth g; the last column remembers the turns
        o = []; h = g
        for t in ts: p = s.line(h, t, PLAIN, bare=bare, sway=False); h = dict(s.end(p, g["seg"]), b=g["b"]); o.append(np.concatenate([p[1:], np.full((len(p) - 1, 1), t)], 1))
        return np.concatenate(o)
    def fits(s, gate, c, turn, m):          # None, or the ways all mouths would have afterwards
        g = s.gates[gate]; far = s._far(g["seg"]); key = (gate, turn, c["L"], c["w"], c["fork"] and (c["fork"], m), c["level"] is None, c.get("hang"))
        if key not in s.cache: s.cache[key] = s._fits(g, gate, c, turn, m, far, False) or (s._fits(g, gate, c, turn, m, far, True) if turn == s._turns(g["way"])[0] and c["L"] == PLAIN["L"] and c["w"] <= PLAIN["w"] and not c["fork"] else None)
        return s.cache[key]
    def _fits(s, g, gate, c, turn, m, far, keep):          # keep: the card follows the kept way exactly (no swing of its own). Then only what was true before has to be true again
        if c["fork"] and sum(x["open"] for x in s.gates) >= MOUTHS: return None
        ps = s.arms(g, c, turn, m, True, not keep); sl = 1.5 if keep else 0.0
        for p in ps:
            t = p[len(p) // 2:]
            if abs(p[-1, 2]) > FAN or not s._open(p, bool(c["fork"])) or not s._apart(t, t[:, 5] - g["s"], s.P, far, sl): return None
        new = [s.end(p, len(s.lines) + i) for i, p in enumerate(ps)]; ways = {"sway": not keep}; old = [(i, x) for i, x in enumerate(s.gates) if x["open"] and i != gate]; done = []; back = lambda f, seg: f[len(s.P) - 1 - np.argmax((s.PI == seg)[::-1])]
        for i, x in old:          # the other mouths: is the way they keep still free? otherwise look for another one
            f = s._far(x["seg"]); first = [(p[2:], p[2:, 5] - g["s"] + back(f, g["seg"])) for p in ps]; w = x["way"]; t = s._long(w)
            if not all(s._apart(t, t[:, 5] - x["s"], P, sP, sl) for P, sP in first): w = s._way(x, first + [(s.P, f)], [(o, d + back(s._far(y["seg"]), x["seg"])) for y, o, d in done] + [(s._long(y["way"]), s._long(y["way"])[:, 5] - y["s"] + back(s._far(y["seg"]), x["seg"])) for j, y in old if j > i])
            if w is None: return None
            t = s._long(w); ways[i] = w; done.append((x, t, t[:, 5] - x["s"]))
        for k, n in enumerate(new):
            L = n["s"] - g["s"]; first = [(s.P, far + L)] + [(p[1:-3], np.abs(n["s"] - p[1:-3, 5]) if j == k else L + p[1:-3, 5] - g["s"]) for j, p in enumerate(ps)]
            others = [(o, d + L + back(far, y["seg"])) for y, o, d in done[:len(old)]] + [(o, d + L + (y["s"] - g["s"])) for y, o, d in done[len(old):]]
            w = s._way(n, first, others, s._turns(g["way"])[1:] if keep else None, sl)
            if w is None: return None
            t = s._long(w); ways["new%d" % k] = w; done.append((n, t, t[:, 5] - n["s"]))
        return ways if c.get("hang") is None or s._hangs(gate, ps, ways, c["hang"]) else None
    # ---------------- the rule that gives every hexagon its height
    def _nodes(s, x0, x1, z0, z1, far=44):          # the valleys near a place: [(number, first nodes, second nodes)]. 1000 and more: the way that a mouth keeps free
        o = []
        for i, p in [(-1, s.south)] + list(enumerate(s.lines)) + [(1000 + g["seg"], g["way"]) for g in s.gates if g["open"] and "way" in g]:
            if i >= 1000: p = np.concatenate([s.lines[i - 1000][-1:], p[:, :14]])
            a, b = p[:-1], p[1:]; k = (np.maximum(a[:, 0], b[:, 0]) > x0 - far) & (np.minimum(a[:, 0], b[:, 0]) < x1 + far) & (np.maximum(a[:, 1], b[:, 1]) > z0 - far) & (np.minimum(a[:, 1], b[:, 1]) < z1 + far)
            if k.any(): o.append((i, a[k], b[k]))
        return o
    def _roots(s, i):
        o = {i}; i = i - 1000 if i >= 1000 else i
        while i is not None: o.add(i); i = s.par.get(i)
        return o
    @staticmethod
    def _near(x, z, ax, az, bx, bz, wa, wb):          # distance beyond a floor (or a river) that runs from a to b, and how far along
        dx, dz = bx - ax, bz - az; inv = 1.0 / (dx * dx + dz * dz); t = np.minimum(np.maximum(((x[:, None] - ax) * dx + (z[:, None] - az) * dz) * inv, 0.0), 1.0); px = x[:, None] - ax - t * dx; pz = z[:, None] - az - t * dz; return np.sqrt(px * px + pz * pz) - wa - (wb - wa) * t, t
    def field(s, ids):          # the rule for these hexagons
        x, z = FX[ids], FZ[ids]; ns = s._nodes(x.min(), x.max(), z.min(), z.max())
        A = np.concatenate([a for _, a, _ in ns]); B = np.concatenate([b for _, _, b in ns]); no = [i for i, _, _ in ns]; n = [len(a) for _, a, _ in ns]; I = np.repeat(no, n); st = np.concatenate([[0], np.cumsum(n)[:-1]])
        d, t = s._near(x, z, A[:, 0], A[:, 1], B[:, 0], B[:, 1], A[:, 3], B[:, 3]); j = d.argmin(1); M = np.arange(len(x)); raw = d[M, j]; t = t[M, j]; at = lambda c: A[j, c] + (B[j, c] - A[j, c]) * t; E = np.minimum.reduceat(d, st, axis=1); own = I[j]
        side = (x - at(0)) * at(12) + (z - at(1)) * at(13); up = [s._roots(i) for i in no]; e2 = np.full(len(x), 1e9)          # the nearest valley that is neither this one nor in line with it
        for k, i in enumerate(no):
            far = [q for q, w in enumerate(no) if not (w in up[k] or i in up[q])]; a = own == i
            if far and a.any(): e2[a] = E[a][:, far].min(1)
        e = raw + 1.7 * s.noise(0, ids) * np.minimum(np.maximum((raw + 3) * .25, 0.0), 1.0); gap = raw + e2; e = np.where((e > 0) & (gap > 3), e * np.minimum(np.maximum(2 * CREST / np.maximum(gap, .1), 1.0), 2.4), e); e = e - np.maximum(0.0, z - 10) * .6          # the ridges come down towards the player
        steep = .60 * s.noise(1, ids) + .62 * np.where(side > 0, at(10), at(9)); L = np.zeros(len(x), int); w = np.digitize(steep, (-.34, 0, .36))
        for q, stairs in enumerate(WALLS):
            here = w == q
            if here.any():
                for i, (a, l) in enumerate(stairs): L[here & (e >= a + (1.5 * s.noise(2 + i, ids) if i else 0))] = l
        L[(L == 0) & (s.noise(9, ids) > .80) & (raw < -1.6)] = 1          # low swells in the meadow
        fl = s.flo.copy(); up = np.unique(np.concatenate([ids - NC * k for k in range(8)])); up = up[s.own[up] < 0]; fl[up] = s._floor(up, A, B) < -.6; row = np.zeros(len(ids), int)          # the sight rule: how many rows north lies the nearest floor?
        for k in range(7, 0, -1): row[fl[ids - NC * k]] = k
        L = LOW[row, L]; base = np.floor(at(11) + .5 + .26 * s.noise(8, ids)).astype(int); rd = np.full(len(x), 9.0); k = np.flatnonzero(raw < 6)
        if len(k):
            q = lambda P: (P[:, 0] + P[:, 6] * P[:, 12], P[:, 1] + P[:, 6] * P[:, 13]); (ax, az), (bx, bz) = q(A), q(B); d, _ = s._near(x[k], z[k], ax, az, bx, bz, A[:, 7], B[:, 7]); rd[k] = d.min(1)
        L[rd < 0] = -1; L[rd < -1.15] = -2; return dict(x=x, z=z, e=e, raw=raw, line=own, u=at(4), v=side, L=L, rd=rd, base=base, idx=ids)
    def _floor(s, ids, A, B): return s._near(FX[ids], FZ[ids], A[:, 0], A[:, 1], B[:, 0], B[:, 1], A[:, 3], B[:, 3])[0].min(1) if len(ids) else np.zeros(0)
    @staticmethod
    def settle(L, K, base):          # heights above the floor -> true heights; water and green on high land
        w = (L < 0) & (base > 0); K = np.where(w, TARN, K); K = np.where(~w & (base >= 2) & (L < 2) & (K == 0), TURF, K); return np.where(w, base, np.where(L < 0, L, np.minimum(16, L + base))), K
    @staticmethod
    def tidy(L, ids, n=3, least=6):          # no hexagon alone, long smooth outlines
        if not len(ids): return
        for _ in range(n):
            v = L[NB[ids]]; same = (v == L[ids][:, None]).sum(1); ct = (v[:, :, None] == v[:, None, :]).sum(2); b = ct.argmax(1); k = np.arange(len(ids)); f = ((same < 2) & (ct[k, b] >= 3) | (ct[k, b] >= 5)) & (L[ids] >= 0) & (v[k, b] >= 0)
            if not f.any(): break
            L[ids[f]] = v[k, b][f]
        nb = NB[ids].tolist(); at = {v: i for i, v in enumerate(ids.tolist())}; lv = L[ids].tolist(); ln = L[NB[ids]].tolist(); seen = set()          # what is still smaller than six hexagons becomes its surroundings
        for v, i in at.items():
            if v in seen or lv[i] < 0: continue
            st = [i]; seen.add(v); g = []; edge = []; whole = True; h = lv[i]
            while st:
                a = st.pop(); g.append(a)
                for w, l in zip(nb[a], ln[a]):
                    if l == h:
                        if w not in at: whole = False
                        elif w not in seen: seen.add(w); st.append(at[w])
                    elif l >= 0: edge.append(l)
            if whole and len(g) < least and edge: L[ids[g]] = max(set(edge), key=lambda q: (edge.count(q), -abs(q - h), -q))
    @staticmethod
    def _box(ps, m=34):          # all hexagons round these lines
        x = np.concatenate([p[:, 0] for p in ps]); z = np.concatenate([p[:, 1] for p in ps]); r0, r1, c0, c1 = max(8, int(math.floor((z.min() - m) / S3)) - R0), min(NR - 2, int(math.floor((z.max() + m) / S3)) - R0 + 2), max(2, int(math.floor((x.min() - m) / 1.5)) - C0), min(NC - 2, int(math.floor((x.max() + m) / 1.5)) - C0 + 2); return (np.arange(r0, r1)[:, None] * NC + np.arange(c0, c1)[None]).ravel()
    @staticmethod
    def _fade(D, know, free):          # carries a difference into the hexagons beside it, ring by ring: the mean of what is known, a little weaker each time
        for q in (1.0, .85, .75, .6, .4):
            v = NB[free]; w = know[v]; n = w.sum(1); new = (n > 0) & ~know[free]; t = np.zeros(len(free))
            for d in range(6): t = t + D[v[:, d]] * w[:, d]
            D[free[new]] = t[new] / n[new] * q; know[free[new]] = True
    # ---------------- growing
    def _barred(s, f):          # the land before every mouth stays free, and no landform takes a hexagon of a way that a mouth keeps
        o = (f["line"] >= 1000) & (f["raw"] < 1.5)
        for q in s.gates:
            if not q["open"]: continue
            sn, cs = trig1(q["a"]); dx, dz = f["x"] - q["x"], f["z"] - q["z"]; t = dx * sn - dz * cs; v = dx * cs + dz * sn; o |= (t > -.1) & (t < 13) & (np.abs(v) < W0 + 4)
            if "way" in q: o |= (np.abs(f["x"] - q["way"][-1, 0]) < PLAIN["w"] + 2.7) & (f["z"] < q["way"][-1, 1])
        return o
    @staticmethod
    def spots(p, side, u):          # where a shelf with a lake may hang, the wanted place first: further along the wall, on the other side, at last a smaller lake nearer to the floor. (side, u, distance of the lake from the floor, half its width, the lake, the pool, the hexagons it needs)
        for back, wide in ((6.6, 2.9), (4.4, 2.0)):
            for sd in (side, -side):
                for d in (0, -.1, .1, -.2, .2, -.3, .3):
                    i = (u + d) * (len(p) - 1); k = min(int(i), len(p) - 2); q = p[k] + (p[k + 1] - p[k]) * (i - k); (ax, az), (bx, bz) = ((q[0] + v * q[12], q[1] + v * q[13]) for v in (sd * (q[3] + back), sd * (q[3] - 2.0)))
                    t = np.arange(33) / 32.0; v = np.unique(cells(ax + (bx - ax) * t, az + (bz - az) * t)); yield sd, u + d, back, wide, (ax, az, bx, bz), np.unique(np.concatenate([v, NB[v].ravel()]))
    def _hangs(s, gate, ps, ways, u):          # would one of these places be free if this card were laid? Asked of the land as it would be then
        n = len(s.lines); q = copy.copy(s); q.lines = s.lines + ps; q.par = {**s.par, **{n + i: s.gates[gate]["seg"] for i in range(len(ps))}}; q.gates = [dict(x, open=x["open"] and i != gate, **({"way": ways[i]} if i in ways else {})) for i, x in enumerate(s.gates)] + [dict(s.end(p, n + i), way=ways["new%d" % i]) for i, p in enumerate(ps)]
        for *_, v in s.spots(ps[0], 1, u):
            if (s.own[v] >= 0).any(): continue
            f = q.field(v)
            if (f["line"] == n).all() and not q._barred(f).any(): return True
        return False
    def _grow(s, segs, c, m, claim=OWN):
        ps = [s.lines[i] for i in segs]; idx = s._box(ps); idx = idx[s._floor(idx, np.concatenate([p[:-1] for p in ps]), np.concatenate([p[1:] for p in ps])) < ZONE]
        f = s.field(idx); has = s.own >= 0; old = has[idx]; g = Grower(s, f, ps, m); inn = np.isin(f["line"], segs); g.own = inn & (f["raw"] < claim + 1.2 * s.noise(10, idx)); bar = s._barred(f); g.free = inn & ~old & ~bar; c["do"](g)
        base = f["base"]; T, K = s.settle(g.L, g.K, base); B, _ = s.settle(f["L"], g.K * 0, base); L = np.full(NN, 12); L[idx] = T; L[has] = s.lev[has]; Kf = np.zeros(NN, np.int8); Kf[idx] = K; full = lambda a, t: (lambda o: (o.__setitem__(idx, a), o)[1])(np.zeros(NN, t)); raw = full(f["raw"], float)
        # the joint: on the floor what the rule said when the owned rim was made, in the walls what really stands there, against what the rule says now; faded out over five hexagons
        D = np.zeros(NN); D[idx[old]] = np.where((f["L"][old] < 0) | (s.rule[idx[old]] < 0), 0, np.where(f["raw"][old] > .5, s.lev[idx[old]], s.rule[idx[old]]) - B[old].astype(int)); free = idx[~old]; know = np.zeros(NN, bool); know[idx[old]] = True; s._fade(D, know, free)
        k = ~(g.L < 0)[~old] & ~g.still[~old] & (np.abs(D[free]) >= .6) & ~((f["raw"][~old] < -1) & (T[~old] <= base[~old] + 1)); L[free[k]] = np.minimum(np.maximum(rnd(L[free[k]] + D[free[k]]), base[~old][k]), 16)
        new = np.zeros(NN, bool); new[idx] = g.own & ~old
        near = has | new          # a strip of mist up to four hexagons wide between owned lands is taken too
        for _ in range(2): near[idx] |= near[NB[idx]].any(1)
        for _ in range(2): near[idx] &= near[NB[idx]].all(1)
        new[idx] |= near[idx] & ~old & ~((f["line"] >= 1000) & (f["raw"] < 3)); new[idx] &= ~bar
        for _ in range(2): new[idx] &= (new | has)[NB[idx]].sum(1) >= 3
        # one connected land
        at = lambda p, u, c: (lambda i: (lambda k: p[k, c] + (p[k + 1, c] - p[k, c]) * (i - k))(np.minimum(i.astype(int), len(p) - 2)))(u * (len(p) - 1)); u60 = np.arange(60) / 59.0
        lane = [np.stack([at(p, u60, 0) + at(p, u60, 8) * at(p, u60, 12), at(p, u60, 1) + at(p, u60, 8) * at(p, u60, 13)]) for p in ps]; v = np.unique(np.concatenate([cells(l[0], l[1]) for l in lane])); front = v[new[v]]; seen = np.zeros(NN, bool); seen[front] = True
        while len(front): v = np.unique(NB[front]); front = v[new[v] & ~seen[v]]; seen[front] = True
        new = seen; n = np.flatnonzero(new); s.tidy(L, n); pin = np.zeros(NN, bool); bs = full(base, int); wetm = full(np.where(g.L < 0, np.where(base > 0, -2, g.L), 0), int)
        # the river: one unbroken deep channel, open only at the fords and where the road crosses
        for p in ps:
            k = int(4 * (p[-1, 5] - p[0, 5])); u = np.arange(k) / float(k - 1); k = at(p, u, 7) > 1.2; cs = cells((at(p, u, 0) + at(p, u, 6) * at(p, u, 12))[k], (at(p, u, 1) + at(p, u, 6) * at(p, u, 13))[k]); wetm[cs[new[cs] & (wetm[cs] < 0)]] = -2
        for p in ps:
            if c.get("ford") is not None:
                i = int(c["ford"] * (len(p) - 1)); a = p[i]; dx, dz = FX[n] - (a[0] + a[6] * a[12]), FZ[n] - (a[1] + a[6] * a[13]); k = (np.abs(dx * a[13] - dz * a[12]) < 1.5) & (np.abs(dx * a[12] + dz * a[13]) < 5); wetm[n[k]] = np.maximum(wetm[n[k]], -1)
        # the lane: whatever the landforms do, a way two hexagons wide stays open
        laned = np.zeros(NN, bool); ld = np.full(len(n), 99.0)
        for l in lane: dx = FX[n][:, None] - l[0]; dz = FZ[n][:, None] - l[1]; ld = np.minimum(ld, (dx * dx + dz * dz).min(1))
        q = n[ld < 1.45 * 1.45]; wetm[q] = np.maximum(wetm[q], -1); L[q] = bs[q]; Kf[q] = 0; pin[q] = laned[q] = True; w = n[wetm[n] < 0]; hi = bs[w] > 0; L[w] = np.where(hi, bs[w], wetm[w]); Kf[w] = np.where(hi, np.where(wetm[w] < -1, TARN, BROOK), 0); pin[w] = True; dry = n[(wetm[n] >= 0) & (L[n] < 0)]; L[dry] = bs[dry]
        s.chain = []          # and along its middle no step is higher than one level: that is why there is always a road
        for l in lane:
            v = cells(l[0], l[1]); v = v[np.r_[True, np.diff(v) != 0]]; h = None; o = []
            for i in v.tolist():
                if not new[i]: h = max(int(L[i]), -1) if has[i] else h; continue
                a = max(int(L[i]), -1); b = a if h is None else min(max(a, h - 1), h + 1); o.append(i); h = b
                if b != a: L[i] = b; wetm[i] = 0 if b >= 0 and bs[i] == 0 else wetm[i]
            s.chain.append(o)
        # a stone king stands on seven level hexagons, or there is only a heap of stone
        s.kings = []
        for i in n[Kf[n] == KING].tolist():
            v = NB[i]
            if new[v].all() and not pin[v].any() and not pin[i]: L[v] = L[i]; Kf[v] = FOOT; pin[v] = pin[i] = True; s.kings.append(i)
            else: Kf[i] = ROCKS
        # falling water really falls: from the lake on the shelf straight to the pool, all that is high carries water at the lake's level, and what comes next is the pool
        s.spill = []; way = []
        for ax, az, bx, bz, h in g.spill:
            t = np.arange(49) / 32.0; v = cells(ax + (bx - ax) * t, az + (bz - az) * t); h = h + int(bs[v[0]]); k = n[(wetm[n] == 0) & np.isin(Kf[n], (TARN, FALL))]; L[k] = h; pin[k] = True; top = -1
            for i in v[np.r_[True, np.diff(v) != 0]].tolist():
                if not new[i]: break
                if L[i] > h - 4 and wetm[i] == 0 and not laned[i]: L[i] = h; Kf[i] = FALL if top >= 0 else TARN; pin[i] = True; top = i; way.append(i); continue
                if wetm[i] == 0: wetm[i] = -1; L[i] = bs[i] if bs[i] > 0 else -1; Kf[i] = BROOK if bs[i] > 0 else 0; pin[i] = True
                Kf[top] = FALL; s.spill.append((top, i)); break
        # between two valleys nobody finds a short cut: where the new rim meets the land of another valley, at least three levels of cliff
        root = s._roots(segs[0]); v = NB[n]; other = has[v] & ~np.isin(s.arm[v], list(root)); k = other.any(1) & ~pin[n]
        for i in n[k]: q = NB[i]; q = q[has[q] & ~np.isin(s.arm[q], list(root))]; h = s.lev[q].astype(int); L[i] = L[i] if (np.abs(h - L[i]) >= 3).all() else min(16, h.max() + 3) if h.max() <= 13 else max(0, h.min() - 3); pin[i] = True
        # the glades: beside the lane two level places for towers of seven hexagons, where the least has to change
        got = []
        for p in ps:
            for sd in (-1, 1):
                i = np.arange(max(1, int(len(p) * .15)), max(3, int(len(p) * .92))); best = None
                for o in (4.4, 5.6):
                    v = p[i, 8] + sd * o; k = cells(p[i, 0] + v * p[i, 12], p[i, 1] + v * p[i, 13]); c7 = np.concatenate([k[:, None], NB[k]], 1); l = L[c7]; ok = new[c7].all(1) & (wetm[c7] == 0).all(1) & ~laned[c7].any(1) & ~HOLY[Kf[c7]].any(1); mid = np.sort(l, 1)[:, 3]; cost = 10 * np.abs(l - mid[:, None]).sum(1) + 20 * SOLID[Kf[c7]].sum(1) + 3 * np.abs(mid - bs[k]) + 990 * ~ok + 990 * (mid > bs[k] + 8)
                    for a in got: dx, dz = FX[k] - FX[a], FZ[k] - FZ[a]; cost = cost + 990 * (dx * dx + dz * dz < 5.4 * 5.4)
                    b = int(cost.argmin())
                    if cost[b] < 240 and (best is None or cost[b] < best[0]): best = (cost[b], c7[b], mid[b])
                if best: q = best[1]; L[q] = best[2]; Kf[q] = np.where(SOLID[Kf[q]], 0, Kf[q]); Kf[q] = np.where((Kf[q] == 0) & (best[2] > 3), MOOR, Kf[q]); pin[q] = True; got.append(int(q[0]))
        s.tidy(L, n[~pin[n]], 2)
        for top, _ in s.spill:          # the lake runs out nowhere else: its shore toward lower ground is grass
            t = n[(Kf[n] == TARN) & (wetm[n] == 0) & (L[n] == L[top]) & ~np.isin(n, way)]; q = NB[t]; l = np.where(new[q], L[q], s.lev[q]); Kf[t[((new[q] | has[q]) & (l >= 0) & (l < L[top]) & ~np.isin(np.where(new[q], Kf[q], s.kind[q]), (TARN, FALL, BROOK))).any(1)]] = TURF
        k = Kf[n]; k = np.where((k == FOREST) & (L[n] > 6) | (L[n] < 0), 0, k); k = np.where((k == 0) & (bs[n] >= 2) & (L[n] <= bs[n] + 1) & (L[n] >= 2), TURF, k); k = np.where((k == TURF) & (L[n] < 2) | (k == MOOR) & (L[n] < 4), 0, k)
        i = len(s.names); Bf = np.zeros(NN, int); Bf[idx] = np.where(f["L"] < 0, -1, rnd(np.minimum(np.maximum(B + D[idx], 0), 16))); s.rule[n] = Bf[n]; s.lev[n] = L[n]; s.kind[n] = k; s.own[n] = i; s.arm[n] = full(np.where(inn, f["line"], segs[0]), int)[n]; s.flo[n] = raw[n] < -.6; s.names.append(c["name"]); s.last = n
    def _home(s, name, m, r):
        c = dict(HOMES[name], ford=.52); s.m = m; g = dict(x=0.0, z=21.0, a=0.0, w=13.5, s=0.0, rv=5.4 * m, rw=3.9, lv=-4.0 * m, b=0, seg=0); a0 = r.integers(13) - 6 + c["bend"] * m
        k = s.line(dict(g, a=math.pi, rv=-5.4 * m), 0, dict(PLAIN, w=9, L=45, river=[(.3, -7 * m)], wide=1.4)); k[:, 3] = 13.5 + 7 * k[:, 4]; k[:, 5] = 0; k[:, 7] = 3.9; s.south = k; do = c["do"]
        def land(g): g.own &= g.f["z"] < 17.0; do(g); x, z = g.P(*c["castle"]); s.castle = cell(x, z); x, z = FX[s.castle], FZ[s.castle]; g.own |= g.blob(x, z, 8.6, 8.6) < 1; g.table_at(x, z, 5.2, 1); c["rock"] > 1 and g.table_at(x, z, 3.7, c["rock"], kind=TURF); g.put(CASTLE, 0, 0, r=1.9, at=(x, z))
        s.homename = name; s.lines = [s.line(g, a0, c, m=m)]; s.gates = [s.end(s.lines[0], 0)]; s._grow([0], dict(c, do=land), m, OWN + 1.0); s._porch(2 if m > 0 else 4); s.log = []; s._doors(); s._far(0); w = s._way(s.gates[0], [(s.P, s._far(0))], []); s.gates[0]["way"] = s._along(s.gates[0], s._turns(w)); s._mist(s.last, [])
    def _porch(s, d):          # before the castle: its gate looks in direction d (the game's model has it two steps from the middle), the marshal beside it, and an even stair down to the meadow
        a = s.castle; h = max(1, int(s.lev[a])); s.lev[NB[a]] = s.lev[a] = h; s.kind[NB[a]] = s.kind[a] = CASTLE; step = int(NB[a][d]); s.door = int(NB[step][d]); post = int(NB[step][3]); s.lev[post] = s.lev[s.door] = h; s.kind[post] = POST; s.kind[s.door] = 0; v = s.door; way = []
        for _ in range(h): v = int(NB[v][d]); way.append(v)
        k = np.array(s.chain[0]); dx, dz = FX[k] - FX[v], FZ[k] - FZ[v]; e = k[(dx * dx + dz * dz).argmin()]          # then straight on to the lane
        for i in range(1, 25): u = i / 24.0; way.append(cell(FX[v] + (FX[e] - FX[v]) * u, FZ[v] + (FZ[e] - FZ[v]) * u))
        done = {s.door}
        for v in way:
            if s.kind[v] in (CASTLE, POST) or s.own[v] < 0: continue
            if v in done: h = int(s.lev[v]); continue
            done.add(v)
            h = min(max(int(s.lev[v]), h - 1, -1), h + 1); s.lev[v] = h; s.kind[v] = 0 if SOLID[s.kind[v]] or h < 2 else s.kind[v]
    # ---------------- gates and roads
    def _at_end(s, k, x, z):          # where the enemy gate stands: on the lane k near x, z, on dry ground. If the lane is wet for the last three steps: dry ground right beside it, else in the water
        far = lambda v: (FX[v] - x) ** 2 + (FZ[v] - z) ** 2; dry = lambda v: (s.lev[v] >= 0) & (s.kind[v] != BROOK); best = lambda v: min(((float(d), i) for i, d in enumerate(far(v))), default=(1e9, 0))
        a = k[dry(k)]; d, i = best(a)
        if d <= 25: return int(a[i])
        q = NB[k]; b = q[dry(q) & (s.own[q] == len(s.names) - 1) & ~SOLID[s.kind[q]] & (np.abs(np.maximum(s.lev[q], -1) - np.maximum(s.lev[k], -1)[:, None]) <= 1)]; e, j = best(b)
        return int(b[j]) if e <= 25 else int(k[best(k)[1]])
    def _doors(s, was=None):
        for g in s.gates:
            if g["open"] and "cell" not in g:          # on the lane, just inside the mouth
                p = s.lines[g["seg"]][-3]; g["cell"] = s._at_end(np.array(s.chain.pop(0)), p[0] + g["lv"] * p[12], p[1] + g["lv"] * p[13]); g["was"] = was; g["tail"] = {}
                for climb in (1, 2): g["tail"][climb] = s._tail(g, climb)
    def _tail(s, g, climb):          # the new road: from the new gate to the old one (the milestone), over new land and the last few steps of the old
        goal = s.door if g["was"] is None else s.gates[g["was"]]["cell"]; p = s.lines[g["seg"]][0]; dx, dz = p[0] + p[8] * p[12] - FX[goal], p[1] + p[8] * p[13] - FZ[goal]; r = 5 + math.sqrt(dx * dx + dz * dz); D = s.search(goal, climb, g["cell"], None if g["was"] is None else (len(s.names) - 1, max(9.0, r))); v = g["cell"]; o = [v]
        if v not in D: return []
        while v != goal:          # down the prices; of two equal ways the one in the lower direction
            v = min(((D.get(w, 1 << 40) + s._price(v, w, d, climb), d, w) for d, w in enumerate(NB[v].tolist())))[2]; o.append(v)
        return o
    def _price(s, a, b, d, climb):          # one step from a to b, as in world.gd
        up = max(int(s.lev[b]), -1) - max(int(s.lev[a]), -1); return 1 << 40 if abs(up) > climb else 1000 + 1200 * max(up, 0) + (1000 if s.lev[b] < 0 or s.kind[b] == BROOK else 0) + d
    def search(s, goal, climb=1, stop=None, only=None):          # outward from the goal: what the way from there costs, a thousand for a plain step. only = (piece, radius): that piece and whatever lies near the goal
        ok = (s.own >= 0) & (s.lev > -2) & ~SOLID[s.kind]
        if only: dx, dz = FX - FX[goal], FZ - FZ[goal]; ok &= (s.own == only[0]) | (dx * dx + dz * dz < only[1] * only[1])
        ids = np.flatnonzero(ok); at = np.full(NN, -1); at[ids] = np.arange(len(ids)); nb = at[NB[ids]].tolist(); lv = np.maximum(s.lev[ids], -1).tolist(); wet = ((s.lev[ids] < 0) | (s.kind[ids] == BROOK)).tolist(); a = int(at[goal]); z = -1 if stop is None else int(at[stop]); D = {a: 0}; trays = [[a]]; b = 0          # trays by whole price: no step costs less than one, so a tray is final once it is reached
        while b < len(trays) and D.get(z, 1 << 40) >= b * 1000:
            for u in trays[b]:
                c = D[u]
                if c // 1000 != b: continue
                w = 2000 if wet[u] else 1000; hu = lv[u]
                for k, v in enumerate(nb[u]):
                    if v < 0: continue
                    st = hu - lv[v]          # walked from v to u
                    if st > climb or -st > climb: continue
                    n = c + w + (1200 * st if st > 0 else 0) + (k + 3) % 6
                    if n < D.get(v, 1 << 40):
                        D[v] = n
                        while len(trays) <= n // 1000: trays.append([])
                        trays[n // 1000].append(v)
            b += 1
        return {int(ids[v]): c for v, c in D.items()}
    def road(s, i, climb=1):          # from gate i to the castle's door: tail by tail. An old tail never changes
        o = []
        while i is not None: g = s.gates[i]; o += g["tail"][climb][:-1] if g["was"] is not None else g["tail"][climb]; i = g["was"]
        return o
    def roads(s, climb=1): return {i: s.road(i, climb) for i, g in enumerate(s.gates) if g["open"]}
    # ---------------- the choice
    def mouths(s): return [i for i, g in enumerate(s.gates) if g["open"]]
    def places(s, name, quick=False, among=None):          # every (mouth, turn, mirror) where the card fits
        c = CARDS[name]; o = []
        for i in (among or s.mouths()) if s.allowed(name) else []:
            if c["needs"] is not None and s.gates[i]["b"] != c["needs"]: continue
            for t in sorted(c["turns"], key=abs):
                for m in (1, -1):
                    if s.fits(i, c, t, m): o.append((i, t, m))
                    if quick and o: return o
        return o
    def allowed(s, name):
        c = CARDS[name]
        if (c["role"] == "wonder" or c.get("wonder")) and name in s.names and name != "Lake beyond the Pass": return False
        return not (c["fork"] and len(s.mouths()) >= MOUTHS)
    def offers(s):          # three cards with three different purposes; the same seed and the same choices always give the same three
        rng = Dice(s.seed, len(s.log), 7); n = len(s.log); names = [k for k in CARDS if s.allowed(k)]; w = {}; o = []; ends = len(s.mouths()); forks = sum(bool(CARDS[k]["fork"]) for k in s.names[1:])
        for k in names:
            q = int(rnd(CARDS[k]["often"] * 100000))
            for _ in range(s.names.count(k)): q = q * 45 // 100
            w[k] = max(1, q * 12 // 100 if k in s.names[-3:] else q)
        want = []          # what must be among the three
        if ends < MOUTHS and (n >= 1 and forks == 0 or n > 5 * forks + 2 and ends < 3): want.append("fork")
        if not any(CARDS[k]["role"] == "room" or k == "Wide Basin" for k in s.names[-3:] if k in CARDS): want.append("room")
        def draw(pool):
            pool = [k for k in pool if k not in o]
            while pool:
                k = pool[rng.choice([w[k] for k in pool])]
                if s.places(k, True): o.append(k); return True
                pool.remove(k)
            return False
        for r in want: draw([k for k in names if CARDS[k]["role"] == r])
        while len(o) < 3:
            if not draw([k for k in names if CARDS[k]["role"] not in [CARDS[a]["role"] for a in o]]) and not draw(names): break
        return [o[i] for i in rng.permutation(len(o))]
    def add(s, name, gate, turn, m):          # THE ONE CALL OF THE GAME. The same seed and the same calls always give the same land
        c = CARDS[name]; g = s.gates[gate]; ok = s.fits(gate, c, turn, m); assert ok and g["open"], "does not fit"
        ways = dict(ok); ps = s.arms(g, c, turn, m, sway=ways.pop("sway")); segs = list(range(len(s.lines), len(s.lines) + len(ps))); moved = [s.gates[i] for i, w in ways.items() if not isinstance(i, str) and s._turns(w) != s._turns(s.gates[i]["way"])]
        for i, p in zip(segs, ps): s.par[i] = g["seg"]; s.lines.append(p); s.gates.append(s.end(p, i))
        g["open"] = False; k = len(s.gates) - len(ps)
        for i, w in ways.items(): i = k + int(i[3:]) if isinstance(i, str) else i; s.gates[i]["way"] = s._along(s.gates[i], s._turns(w))          # the same way, now with the true river of this card
        s._grow(segs, c, m); s.log.append((name, gate, turn, m)); s._doors(gate); s._mist(s.last, moved)
    # ---------------- the misty land that nobody owns
    def _mist(s, n, moved):          # after a piece: the rule for eight rings of hexagons round it, joined softly to what is owned. moved: mouths whose free way had to change
        own = s.own >= 0; s.out[n] = OUT; s.outk[n] = 0; seen = own.copy(); front = n; new = np.zeros(NN, bool)
        for i in range(MIST): v = np.unique(NB[front]); front = v[~seen[v]]; seen[front] = True; new[front] = True
        for g in moved: dx, dz = FX - g["x"], FZ - g["z"]; new |= (s.out != OUT) & (dx * dx + dz * dz < 22.0 * 22.0)
        s._misty(np.flatnonzero(new))
    def _misty(s, free):
        own = s.own >= 0; v = np.unique(NB[free]); rim = v[own[v]]; ids = np.union1d(free, rim); f = s.field(ids); T, K = s.settle(f["L"], f["L"] * 0, f["base"]); L = np.where(own, s.lev, np.where(s.out == OUT, 12, s.out)).astype(int); t = np.zeros(NN, int); t[ids] = T; D = np.zeros(NN); D[rim] = np.where((s.rule[rim] < 0) | (t[rim] < 0), 0, s.rule[rim].astype(int) - t[rim])
        know = np.zeros(NN, bool); know[rim] = True; s._fade(D, know, free); L[free] = np.where(t[free] >= 0, np.minimum(np.maximum(rnd(t[free] + D[free]), 0), 16), t[free]); s.tidy(L, free, 3, 5); s.out[free] = L[free]; k = np.zeros(NN, int); k[ids] = K; s.outk[free] = k[free]; s.fresh = free; s.beyond = f["raw"]
    def mist(s, far=24):          # for pictures: heights everywhere. steps: hexagons from owned land; e: distance beyond the nearest floor
        ids = np.flatnonzero(s.own >= 0); r, c = ids // NC, ids % NC; idx = (np.arange(max(8, r.min() - far), min(NR - 2, r.max() + far))[:, None] * NC + np.arange(max(2, c.min() - far - 4), min(NC - 2, c.max() + far + 4))[None]).ravel(); own = s.own >= 0; f = s.field(idx); T, K = s.settle(f["L"], f["L"] * 0, f["base"]); L = np.full(NN, -9); L[idx] = T; Kf = np.zeros(NN, np.int8); Kf[idx] = K
        steps = np.where(own, 0, 99); seen = own.copy(); front = ids
        for i in range(1, far + 1): v = np.unique(NB[front]); front = v[~seen[v]]; seen[front] = True; steps[front] = i
        k = (s.out != OUT) & (L > -9); L[k] = s.out[k]; Kf[k] = s.outk[k]; L[own] = s.lev[own]; Kf[own] = s.kind[own]; e = np.full(NN, 99.0); e[idx] = f["raw"]; return L, steps, e, Kf

class Grower:
    """What a card may do. All brushes work in valley coordinates and in levels above the valley floor; nothing owned is ever touched."""
    def __init__(s, run, f, ps, m): s.r = run; s.f = f; s.ps = ps; s.p = ps[0]; s.m = m; s.L = f["L"].copy(); s.K = np.zeros(len(s.L), np.int8); s.own = None; s.wob = run.noise(2, f["idx"]); s.still = np.zeros(len(s.L), bool); s.spill = []          # still: keeps its level at a joint
    def at(s, u): p = s.p; i = min(1, max(0, u)) * (len(p) - 1); k = min(int(i), len(p) - 2); return p[k] + (p[k + 1] - p[k]) * (i - k)
    def P(s, u, v): q = s.at(u); v = v * s.m; return q[0] + v * q[12], q[1] + v * q[13]
    def edge(s, u): return s.at(u)[3]
    def blob(s, x, z, ru, rv, u=None):          # 0 in the middle, 1 at the rim of a soft oval that lies along the valley at u
        dx, dz = s.f["x"] - x, s.f["z"] - z
        if u is None: t, n = dx / ru, dz / rv
        else: q = s.at(u); t = (dx * q[13] - dz * q[12]) / ru; n = (dx * q[12] + dz * q[13]) / rv
        return np.sqrt(t * t + n * n) * (1 + .08 * s.wob)
    def bar(s, a, b, wa, wb): d, t = s.r._near(s.f["x"], s.f["z"], *(np.array([v]) for v in (*a, *b, wa, wb))); return d[:, 0] + .35 * s.wob, t[:, 0]
    # ---- brushes
    def table(s, u, v, r, level, rv=None, water=False, kind=0): s.table_at(*s.P(u, v), r, level, rv, u, water, kind)          # flat-topped land: a rise, a hill, a table mountain
    def table_at(s, x, z, r, level, rv=None, u=None, water=False, kind=0):
        k = s.blob(x, z, r, rv or r, u) < 1
        if not water: k &= s.f["rd"] > 0
        if level > 3 and not kind and not water: q = (s.blob(x, z, r + 1.9, (rv or r) + 1.9, u) < 1) & (s.f["rd"] > .3) & (s.L < 2) & (s.L >= 0); s.L[q] = 1          # a green foot
        s.L[k] = level if level > 2 else np.where(s.L[k] > level + 1, s.L[k], level); s.K[k] = kind or (MOOR if level > 3 else 0); s.own |= k & (s.f["raw"] < 9)
    def step(s, side, u, v, r, level): x, z = s.P(u, side * v); k = (s.blob(x, z, r, r * 1.5, u) < 1) & (s.f["rd"] > .6); far = (s.f["v"] * side * s.m > v) & k; s.L[k] = level; s.K[k] = MOOR if level > 3 else 0; s.own |= k          # one broad step against the wall
    def spur(s, side, u, reach, level, bluff=3): a, b = s.P(u, side * (s.edge(u) + 8)), s.P(u, side * reach); d, t = s.bar(a, b, 4.6, 2.0); k = (d < 0) & (s.f["rd"] > .4); h = np.select([t < .42, t < .78], [level + bluff, level], max(4, level - bluff)); s.L[k] = np.maximum(s.L[k], h[k]); s.own |= k & (s.f["raw"] < 7)          # a rock bow out of the ridge; reach: how far from the middle its tip stands
    def gorge(s, side, u, depth):          # a deep cut into the wall
        d, t = s.bar(s.P(u, side * (s.edge(u) - 2)), s.P(u, side * (s.edge(u) + depth)), 3.2, 2.5); k = d < 0; s.L[k] = np.where(t[k] < .30, np.minimum(s.L[k], 0), np.where(t[k] < .68, 1, 2)); q = (d < 2.2) & (d >= 0) & (s.f["raw"] > 1.6); s.L[q] = np.maximum(s.L[q], 9); s.own |= d < 2.0
        i = s.f["idx"][k]; cap = np.full(NN + 8 * NC, 99); near = np.zeros(NN + 8 * NC, bool)          # and the player looks into it from the south: there the wall goes up in steps, never higher than the line of sight
        for r, up in enumerate(SEE): np.minimum.at(cap, i + (r + 1) * NC, s.L[k] + up); near[i + (r + 1) * NC] |= r < 5
        cap[i] = 99; cap = cap[s.f["idx"]]; q = s.L > cap; s.L[q] = cap[q]; s.own |= q & near[s.f["idx"]]
    def hang(s, side, u, ru, rv, level):          # a green shelf with a lake that spills over its lip, at the first place where the land can be taken
        for sd, u, back, wide, way, v in s.r.spots(s.p, side * s.m, u):
            i = np.minimum(np.searchsorted(s.f["idx"], v), len(s.L) - 1)
            if (s.f["idx"][i] == v).all() and s.free[i].all(): s.shelf(sd * s.m, u, ru, rv, level); s.fall(sd * s.m, u, level, back, wide); s.own[i] = True; s.spill.append((*way, level)); return
    def shelf(s, side, u, ru, rv, level): x, z = s.P(u, side * (s.edge(u) + 2.4 + rv)); b = s.blob(x, z, ru, rv, u); s.still |= b < 1; s.L[(b < 1.45) & (s.L < level + 5) & (b >= 1) & (s.f["raw"] > 3)] = level + 5; s.L[b < 1] = level; s.K[b < 1] = TURF; s.own |= b < 1.25          # a green valley hanging in the wall
    def fall(s, side, u, level, back=6.6, wide=2.9):          # a lake on the shelf that spills over its lip into a pool, and a brook from there to the river
        x, z = s.P(u, side * (s.edge(u) + back)); k = s.blob(x, z, 2.6, wide, u) < 1; s.L[k] = level; s.K[k] = TARN; d, t = s.bar(s.P(u, side * (s.edge(u) + back - 2.6)), s.P(u, side * (s.edge(u) + .4)), 1.1, 1.1); k = (d < 0) & (s.L >= 2); s.L[k] = level; s.K[k] = FALL
        x, z = s.P(u, side * (s.edge(u) - 2.0)); k = (s.blob(x, z, 2.9, 2.4, u) < 1) & (s.K == 0); s.L[k] = -1; k = (s.blob(x, z, 1.7, 1.4, u) < 1) & (s.K == 0); s.L[k] = -2; q = s.at(u)[6] * s.m; d, t = s.bar((x, z), s.P(u, q), 1.2, 1.2); k = (d < 0) & (s.L < level) & (s.L >= 0) & (s.K == 0); s.L[k] = -1
    def bowl(s, side, u, r, level): x, z = s.P(u, side * (s.edge(u) + 3.4 + r)); b = s.blob(x, z, r, r); s.L[(b < 1.5) & (b >= 1) & (s.f["raw"] > 5)] = level + 5; s.L[b < 1] = level; s.K[b < .9] = ICE; s.own |= b < 1.2; d, t = s.bar((x, z), s.P(u, side * (s.edge(u) + 1.6)), 2.7, 1.8); k = d < 0; s.L[k] = np.where(t[k] < .72, level, 6); s.K[k] = ICE          # a round bowl with a glacier
    def fan(s, side, u, r):          # fallen rock: a gentle ramp up to the wall
        x, z = s.P(u, side * s.edge(u))
        for q, l in ((r, 1), (r * .66, 2)): k = (s.blob(x, z, q, q) < 1) & (s.L < l) & (s.f["rd"] > .3) & (s.L >= 0); s.L[k] = l
    def ledge(s, side, u0, u1, a, b, level): q = s.f["raw"]; k = (s.f["v"] * side * s.m > 0) & (s.f["u"] > u0) & (s.f["u"] < u1) & (q > a - .8 + .8 * s.wob) & (s.f["line"] == len(s.r.lines) - 1); s.L[k & (q < b)] = level; s.K[k & (q < b)] = MOOR; s.L[k & (q >= b) & (s.L < level + 5)] = level + 5; s.own |= k & (q < b + 1.5)          # a long shelf in the wall
    def lake(s, u, v, ru, rv): b = s.blob(*s.P(u, v), ru, rv, u); s.L[(b < 1) & (s.L < 3)] = -1; s.L[(b < .72) & (s.L < 0)] = -2
    def wood(s, u, v, ru, rv): k = (s.blob(*s.P(u, v), ru, rv, u) < 1) & (s.L >= 0) & (s.L < 7); s.K[k] = FOREST
    def field(s, u, v, ru, rv): k = (s.blob(*s.P(u, v), ru, rv, u) < 1) & (s.L >= 0) & (s.L < 4) & (s.K == 0); s.K[k] = FIELD
    def put(s, kind, u, v, r=.9, at=None):
        x, z = at or s.P(u, v); dx, dz = s.f["x"] - x, s.f["z"] - z; d = dx * dx + dz * dz; k = d < r * r if r > 1 else s.f["idx"] == cell(x, z); s.L[k] = np.maximum(s.L[k], 0); s.K[k] = kind
    def trio(s, kind, x, z, level): i = cell(x, z); k = np.isin(s.f["idx"], [i, NB[i][5], NB[i][0]]) & (s.f["rd"] > 0); s.L[k] = level; s.K[k] = kind; s.own |= k          # three hexagons round one corner, level: room for one building
    def crotch(s, back):          # the point between the two ways of a fork where the ridge begins
        a, b = s.ps; n = min(len(a), len(b)); dx, dz = a[:n, 0] - b[:n, 0], a[:n, 1] - b[:n, 1]; d = np.sqrt(dx * dx + dz * dz) - a[:n, 3] - b[:n, 3]; i = int(np.argmax(d > 0)) or n - 1; x, z = (a[i, 0] + b[i, 0]) * .5, (a[i, 1] + b[i, 1]) * .5; dx, dz = x - s.p[0, 0], z - s.p[0, 1]; n = math.sqrt(dx * dx + dz * dz); return x - dx / n * (back - 4), z - dz / n * (back - 4)

# ==================== A SIMPLE PLAYER ==================== a taste per run; the last four try to break the system
TASTES = ("any", "forks", "long", "fan", "left", "right", "newest", "never fork")
def play(seed, n=20, taste=None, watch=None, home=None):
    r = Run(seed, home); rng = Dice(seed, 1000); taste = taste or TASTES[seed % 8]; r.taste = taste; r.fit = []; r.ms = []; r.wait = []
    if watch: watch(0, r)
    for i in range(n):
        t0 = time.perf_counter(); o = r.offers(); r.wait.append(1000 * (time.perf_counter() - t0)); r.fit.append(len(o))
        if not o: break
        ends = r.mouths(); c = []; some = [max(ends, key=lambda k: r.gates[k]["seg"])] if taste == "newest" else ends if taste in ("left", "right") else [ends[k] for k in rng.permutation(len(ends))[:2]]
        for name in o:
            k = CARDS[name]
            for p in r.places(name, among=some) or r.places(name):
                g = r.gates[p[0]]; a = g["a"] + p[1] * RAD; q = rng.random() * 12 - 5 * abs(a) + (4 if p[1] else 0)
                if taste == "long": q += -30 * bool(k["fork"])
                if taste == "never fork": q += -99 * bool(k["fork"])
                if taste == "forks": q += 25 * bool(k["fork"]) - .15 * g["s"]
                if taste in ("fan", "any"): q += 5 * bool(k["fork"]) - .12 * g["s"]
                if taste == "left": q += -.6 * p[1] - 40 * a
                if taste == "right": q += .6 * p[1] + 40 * a
                c.append((q, name, p))
        c.sort(key=lambda a: -a[0]); t0 = time.perf_counter(); r.add(c[0][1], *c[0][2]); r.ms.append(1000 * (time.perf_counter() - t0))
        if watch: watch(i + 1, r)
    return r
if __name__ == "__main__":
    t = time.time(); r = play(int(sys.argv[1]) if len(sys.argv) > 1 else 1, int(sys.argv[2]) if len(sys.argv) > 2 else 20); own = r.own >= 0
    print(r.homename, "| player:", r.taste); [print("%2d %-22s %4d hexagons, mouth %d, turn %d, mirror %d" % (i, n, (r.own == i).sum(), *(r.log[i - 1][1:] if i else (0, 0, 0)))) for i, n in enumerate(r.names)]
    print("hexagons %d, mouths %d, roads %s, fewest offers %d, a piece %.0f ms (worst %.0f), three offers %.0f ms (worst %.0f), %.1f s" % (own.sum(), len(r.mouths()), [len(p) for p in r.roads().values()], min(r.fit), np.mean(r.ms), max(r.ms), np.mean(r.wait), max(r.wait), time.time() - t))
