"""Voices of the enemies, what a shot strikes and what the towers most used let fly: asked from ElevenLabs (that costs credits), measured, cut and brought to one loudness for each class. Nobody has to listen for that, but nobody has listened either: out/listen is for ears.
  python tools/make_sfx.py                     what there is, what is missing, what the missing ones would cost
  python tools/make_sfx.py --ask [names]       asks for what is missing (all, or only names that begin so); what lies in art/sfx is never asked for again. --more=1: one take more of each. Prints the credits of the account before and after
  python tools/make_sfx.py --cut [names]       the best takes by their numbers -> game/assets/audio (free, any number of times). The game reads them after its next import
  python tools/make_sfx.py --check             measures every finished file and says what is wrong with it; exit code 1 if anything is
  python tools/make_sfx.py --sheet [names]     out/sfx/sheet_*.png: the wave and the pitches of every finished file, for where the numbers leave a doubt
  python tools/make_sfx.py --listen            out/listen/enemies.mp3 and shots.mp3, with a list beside each
  python tools/make_sfx.py --night <new.json> [old.json]     out/listen/night.mp3 from nights that tools/soundtest.sh fight has written down, and how loud they are
The key is the user's variable ELEVENLABS_API_KEY. It goes into the request and nowhere else.
Raw takes: art/sfx/<name>.<take>.ogg, what they were asked with and what they cost in art/sfx/takes.json. While one works on them they lie unpacked in out/sfx (Blender packs and unpacks)."""
import json, os, re, subprocess, sys, time, wave
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(ROOT, "game", "assets", "audio"); ART = os.path.join(ROOT, "art", "sfx"); RAW = os.path.join(ROOT, "out", "sfx"); LISTEN = os.path.join(ROOT, "out", "listen")
BLENDER = r"E:\Blender\blender-5.2.2-windows-x64\blender.exe"; API = "https://api.elevenlabs.io/v1"; R = 44100
MOST = 4000          # credits this whole table may cost, ever
ARG = sys.argv[1:]; WORDS = [a for a in ARG if not a.startswith("--")]
DRY = " Dry and very close, no reverb, no echo, no music, no words."          # goes behind every prompt
# class: how loud (dB A in its loudest eighth of a second, as tools/sounds.py measures), how long at most, the middle of its pitches must lie between
CLASS = {
	"small": (-22.5, 0.95, 350, 6500),          # the voice of a small one
	"mid": (-21.5, 1.2, 200, 5000),
	"great": (-19.0, 1.9, 90, 3500),
	"air": (-24.0, 1.7, 250, 7500),             # whispers, breath
	"hit": (-24.0, 0.40, 150, 7500),            # what is struck
	"crash": (-22.0, 1.1, 90, 5000),
	"shot": (-24.5, 0.55, 200, 7000),           # what is let fly by the many
	"string": (-26.5, 0.50, 250, 7000),         # the bow: many of them, all night
	"arm": (-21.5, 1.3, 100, 5000),             # and by the great
	"bed": (-27.0, 9.0, 80, 3000)}
G = "a small goblin creature with a raspy, high, nasal voice"; O = "a big brutish orc warrior with a deep gravelly voice"; T = "an enormous troll with a very deep cavernous throat"
# name: (how many the game has of it, seconds asked for, class, what is asked for)
SOUNDS = {
	"goblin_enter": (2, 1.0, "small", f"{G} shrieks one excited shrill battle yelp"),
	"goblin_taunt": (3, 0.9, "small", "a small goblin cackles in quick separate bursts, raspy, nasal and nasty, heh heh heh"),
	"goblin_hurt": (2, 0.5, "small", f"{G} squeals in pain, one short high yelp"),
	"goblin_strike": (1, 0.5, "small", f"{G} snarls with effort while slashing with a small rusty blade"),
	"goblin_die": (3, 0.7, "small", f"{G} dies with a shrill squeal that breaks off, a small body drops on dirt"),
	"sneak_enter": (1, 0.9, "small", "a small goblin giggles under its breath, four short breathy raspy snickers"),
	"orc_enter": (2, 1.1, "mid", f"{O} roars one fierce war cry"),
	"orc_taunt": (3, 0.7, "mid", f"{O} grunts and snorts gruffly, one short menacing growl"),
	"orc_hurt": (2, 0.5, "mid", f"{O} grunts in pain, short"),
	"orc_strike": (2, 0.6, "mid", f"{O} shouts with effort, swinging a heavy axe through the air"),
	"orc_die": (3, 0.9, "mid", f"{O} dies with a choked groan and falls, heavy leather-clad body thud on earth"),
	"shaman_taunt": (2, 1.3, "mid", "an old orc shaman hums a low guttural throat chant while shaking a bone rattle"),
	"wolf_enter": (1, 1.3, "mid", "a huge war wolf howls once, savage and close"),
	"wolf_taunt": (3, 0.7, "mid", "a huge war wolf snarls and barks once, vicious"),
	"wolf_hurt": (1, 0.5, "mid", "a big wolf yelps in pain once"),
	"wolf_strike": (1, 0.7, "mid", "a big wolf snarls and bites, a short vicious growl that ends with its jaws snapping shut"),
	"wolf_die": (2, 0.9, "mid", "a big wolf whimpers a last yelp and its body tumbles onto the ground"),
	"troll_enter": (1, 1.6, "great", f"{T} bellows one long furious roar"),
	"troll_taunt": (2, 1.1, "great", f"{T} grumbles and huffs, low and slow"),
	"troll_hurt": (2, 0.8, "great", f"{T} roars in pain, short and angry"),
	"troll_strike": (1, 0.9, "great", f"{T} grunts and smashes a tree trunk club into stone"),
	"troll_die": (2, 1.7, "great", f"{T} gives a last dying groan and crashes to the ground, earth-shaking heavy body fall"),
	"iron_enter": (1, 1.2, "mid", "a brute in loose iron plate armor stamps twice, loud bright clanking and rattling of heavy metal plates"),
	"iron_taunt": (2, 0.8, "mid", "thick iron armor plates clank with one heavy step, a muffled gruff grunt inside a helmet"),
	"iron_hurt": (1, 0.6, "mid", "iron armor plate buckles and cracks, a muffled grunt of pain inside a helmet"),
	"iron_strike": (1, 0.6, "mid", "an iron gauntlet swings a massive mace, armor clanks, dull metal slam"),
	"iron_die": (2, 1.2, "mid", "a warrior in heavy iron plate armor collapses, plates crash and clatter on the ground"),
	"bones_enter": (1, 1.0, "small", "a skeleton pulls itself together, dry bones rattling and clicking into place"),
	"bones_taunt": (2, 0.7, "small", "dry bones rattle while a skeleton walks, teeth clacking"),
	"bones_strike": (1, 0.5, "small", "a skeleton arm swings a rusty sword, bone clicks and a blade swish"),
	"bones_die": (3, 0.8, "small", "a skeleton falls apart, loose dry bones clatter and scatter on the ground"),
	"wraith_enter": (1, 1.7, "air", "an undead sorcerer gives a hollow ghostly wail, cold and drawn out"),
	"wraith_taunt": (2, 1.2, "air", "a sinister ghost whispers in quick hissing breathy syllables, nothing one could understand"),
	"wraith_hurt": (1, 0.7, "air", "an undead spirit hisses and moans in pain, short and hollow"),
	"wraith_strike": (1, 0.7, "air", "a burst of dark magic, a hollow whoosh with a ghostly hiss"),
	"wraith_die": (2, 1.5, "air", "an undead spirit screams a fading hollow wail as it dissolves into air"),
	"shade_enter": (1, 1.1, "air", "a shadow ghost exhales one long icy breath, airy and chilling"),
	"shade_taunt": (2, 0.8, "air", "a shadow ghost slips past, soft raspy inhale and a faint airy rush"),
	"shade_die": (2, 1.0, "air", "a shadow ghost bursts into a sighing gust of cold air"),
	"harpy_enter": (1, 1.0, "small", "a harpy screeches, half woman half bird of prey, piercing and angry"),
	"harpy_taunt": (3, 0.7, "small", "a harpy caws a harsh short shriek with a flutter of feathered wings"),
	"harpy_hurt": (1, 0.5, "small", "a harpy squawks in pain, one short shriek"),
	"harpy_strike": (1, 0.5, "small", "a bird of prey strikes with its talons, a fast wing whoosh and a rasping cry"),
	"harpy_die": (3, 0.9, "small", "a harpy dies with a falling shriek, feathers flutter and a light body hits the ground"),
	"wyvern_enter": (1, 1.6, "great", "a wyvern dragon screeches, a huge reptile cry both shrill and deep"),
	"wyvern_taunt": (2, 1.1, "great", "a wyvern beats its large leathery wings twice and hisses a raspy growl"),
	"wyvern_hurt": (1, 0.8, "great", "a wyvern dragon shrieks in pain, short and harsh"),
	"wyvern_strike": (1, 0.8, "great", "a dragon snaps its jaws with a short harsh screech and one whoosh of leathery wings"),
	"wyvern_die": (1, 1.7, "great", "a wyvern dragon gives a dying screech that falls in pitch and its big body crashes to the ground"),
	"newt_enter": (1, 0.8, "small", "a slimy amphibian creature pops out of the water with a bubbling croak"),
	"newt_taunt": (2, 0.7, "small", "a slimy amphibian creature gurgles and croaks, wet throat"),
	"newt_hurt": (1, 0.5, "small", "a slimy amphibian creature squeals wetly in pain"),
	"newt_strike": (1, 0.5, "small", "a slimy amphibian creature lunges with a wet gurgling snarl and a slap"),
	"newt_die": (3, 0.7, "small", "a slimy amphibian creature dies with a bubbling gurgle and a wet splat"),
	"river_enter": (1, 1.7, "great", "an enormous troll surges up out of a river, water pouring off it, a deep gurgling bellow"),
	"river_taunt": (1, 1.2, "great", "an enormous wet troll grumbles through a throat full of water, sloshing"),
	"raft_enter": (1, 1.7, "great", "a crew of rough orcs grunts one deep rowing call together, wooden oars hit the water"),
	"raft_taunt": (2, 1.2, "great", "heavy wooden oars pull through water in one stroke, log raft creaks, low grunts"),
	"raft_hurt": (1, 0.7, "great", "thick wooden planks of a raft crack and split"),
	"raft_die": (1, 1.8, "great", "a log raft breaks apart, timbers splinter loudly and it sinks with a big splash"),
	"spider_taunt": (2, 0.7, "small", "a dog-sized spider skitters over stone, quick clicking legs and a chittering hiss"),
	"spider_strike": (1, 0.5, "small", "a dog-sized spider hisses and bites, wet fang snap"),
	"spider_die": (2, 0.6, "small", "a dog-sized spider is squashed, a brittle shell crunch and a dying hiss"),
	"sac_taunt": (1, 1.0, "small", "a giant egg sac pulses, wet membrane throbbing with tiny things scratching inside"),
	"march": (1, 8.0, "bed", "a horde of dozens of armored monsters marching in the distance on a dirt road, steady trampling feet, leather and iron rattling, low murmur of growling voices, constant and even"),
	"hit_flesh": (3, 0.5, "hit", "an arrow thuds into a thick leather-clad body, one short meaty impact"),
	"hit_iron": (3, 0.5, "hit", "an arrowhead strikes a thick iron breastplate, one short hard metallic clank, damped"),
	"hit_bone": (2, 0.5, "hit", "an arrow smashes into dry bones, one short brittle crack"),
	"hit_wood": (1, 0.5, "hit", "an arrow strikes a thick wooden log, one short solid woody knock"),
	"hit_earth": (2, 0.5, "hit", "a heavy crossbow bolt drives into packed earth, one short gritty thud"),
	"hit_water": (2, 0.6, "hit", "an arrow plunges into a river, one short sharp splash"),
	"crash_earth": (2, 0.9, "crash", "a head-sized catapult stone smashes into the ground, a hard thud with gravel and dirt spraying"),
	"crash_water": (1, 1.2, "crash", "a big catapult stone plunges into a river, a deep heavy splash and falling drops"),
	"bow": (3, 0.6, "string", "a hunting bow shoots an arrow, loud twang of the string and a quick whoosh"),
	"quarrels": (2, 0.6, "shot", "four heavy crossbows fire in quick succession, string snaps and wooden clacks"),
	"siege_bolt": (2, 0.8, "arm", "a big siege ballista fires, thick ropes snap, a hard wooden thunk and a heavy bolt rushes away"),
	"sling_arm": (2, 0.9, "arm", "a wooden catapult arm slams against its padded beam and hurls a stone, creak, thud and whoosh"),
	"great_sling": (1, 1.4, "arm", "a huge trebuchet swings, heavy timber groans, chains rattle and the sling whips a boulder into the air"),
	"frost_wave": (2, 0.8, "shot", "a sheet of ice cracks and freezes over, crunchy crackle with a glassy chime"),
	"axe_throw": (2, 0.6, "shot", "a heavy throwing axe spins through the air, three quick deep whooshes"),
	"spear_throw": (1, 0.5, "shot", "a heavy spear is hurled, a grunt-free sharp whoosh with a wooden flutter"),
	"lightning": (2, 0.8, "arm", "a magic lightning bolt cracks, one sharp electric snap and a sizzling crackle"),
	"stone_sword": (2, 0.8, "arm", "a giant stone statue sweeps its marble sword, a heavy whoosh and grinding stone impact"),
	"bear_fire": (1, 1.2, "arm", "a cannon shoots a blast of fire, a bear growls inside the boom, then a short whoosh of flames"),
	"hot_oil": (1, 1.0, "arm", "a cauldron of boiling oil is poured out, thick splash and fierce sizzling")}
# ------------------------------------------------------------------ asking
def key():
	for n in ("ELEVENLABS_API_KEY", "ELEVENLABS"):
		if os.environ.get(n): return os.environ[n].strip()
	import winreg
	try:
		with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h: return str(winreg.QueryValueEx(h, "ELEVENLABS_API_KEY")[0]).strip()
	except OSError: sys.exit("there is no ELEVENLABS_API_KEY")
def call(path, body=None):
	"""the answer and its head. What goes wrong is said without the request, for the key is in that"""
	import urllib.error, urllib.request
	for again in range(4):
		try:
			with urllib.request.urlopen(urllib.request.Request(API + path, data=None if body is None else json.dumps(body).encode(), headers={"xi-api-key": key(), "Content-Type": "application/json"}), timeout=180) as r: return r.read(), r.headers
		except urllib.error.HTTPError as e:
			said = "%d %s" % (e.code, e.read()[:300].decode("utf-8", "replace"))
			if e.code not in (429, 500, 502, 503, 504): raise SystemExit("ElevenLabs refuses: " + said)
		except (urllib.error.URLError, TimeoutError) as e: said = str(e)
		time.sleep(4 * (again + 1))
	raise SystemExit("ElevenLabs does not answer: " + said)
def left(): d = json.loads(call("/user/subscription")[0]); return d["character_limit"] - d["character_count"]
def book(): p = os.path.join(ART, "takes.json"); return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
def keep(b): os.makedirs(ART, exist_ok=True); open(os.path.join(ART, "takes.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(b, indent=1, sort_keys=True) + "\n")
def mine(names): l = [n for n in SOUNDS if not names or any(n.startswith(w) for w in names)]; return l or sys.exit("no sound begins so")
SPARE = 2          # takes more than the game has, to throw away the worst
def words(n): _, _, kind, text = SOUNDS[n]; return text[0].upper() + text[1:] + "." + (DRY if kind != "bed" else " Dry, no music, no words.")
def takes(n): b = book(); l = [k for k in b if k.split(".")[0] == n]; now = [k for k in l if b[k]["asked"] == words(n)]; return sorted(int(k.split(".")[1]) for k in (now or l)), len(now), max((int(k.split(".")[1]) for k in l), default=0)          # asked with other words than today's: they count only as long as there is nothing newer
def lacks(n, more=0): _, now, last = takes(n); return list(range(last + 1, last + 1 + max(SOUNDS[n][0] + (0 if n == "march" else SPARE) - now, 0) + more))
def price(b): t = [(v["cost"], v["seconds"]) for v in b.values() if v.get("cost")]; return sum(a for a, _ in t) / max(sum(s for _, s in t), 1e-9) if t else 0.0
def ask(names, more):
	b = book(); todo = [(n, k) for n in mine(names) for k in lacks(n, more)]; spent = sum(v.get("cost", 0) for v in b.values()); per = price(b)
	if not todo: print("nothing is missing"); return
	want = per * sum(SOUNDS[n][1] for n, _ in todo); print("%d takes to ask for, about %d credits; %d spent so far of %d" % (len(todo), want, spent, MOST))
	before = left(); print("credits of the account before: %d" % before); os.makedirs(RAW, exist_ok=True); import threading; from concurrent.futures import ThreadPoolExecutor; lock = threading.Lock(); sum_ = [spent, per or 5.0]
	def one(q):
		n, k = q; _, secs, kind, text = SOUNDS[n]
		with lock:
			if sum_[0] + sum_[1] * secs > MOST: print("%s %d is left out: it would go over %d credits" % (n, k, MOST)); return
			sum_[0] += sum_[1] * secs          # counted before it is asked for, so that three at a time cannot go over it together
		body = {"text": words(n), "duration_seconds": max(0.5, secs), "prompt_influence": 0.55, "model_id": "eleven_text_to_sound_v2"}
		if kind == "bed": body["loop"] = True
		pcm, head = call("/sound-generation?output_format=pcm_44100", body); x = np.frombuffer(pcm[:len(pcm) // 2 * 2], "<i2").astype(np.float32) / 32768
		if len(x) > R * max(secs, 0.5) * 1.6: x = x[:len(x) // 2 * 2].reshape(-1, 2).mean(1)          # it comes in two ears
		cost = head.get("character-cost"); cost = int(float(cost)) if cost else None
		with lock: sum_[0] += (cost or 0) - sum_[1] * secs if cost else 0; write(os.path.join(RAW, "%s.%d.wav" % (n, k)), x); b["%s.%d" % (n, k)] = {"asked": body["text"], "seconds": body["duration_seconds"], "cost": cost}; keep(b); print("%-15s take %d   %.2f s   %s credits" % (n, k, len(x) / R, cost), flush=True)
	with ThreadPoolExecutor(3) as t: list(t.map(one, todo))
	spent = sum(v.get("cost") or 0 for v in b.values())
	after = left(); print("credits of the account after: %d, so this run took %d; the whole table so far %d of %d" % (after, before - after, spent, MOST))
# ------------------------------------------------------------------ files
def write(p, x): w = wave.open(p, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()); w.close()
def read(p):
	w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768; r = w.getframerate(); c = w.getnchannels(); w.close(); x = x.reshape(-1, c).mean(1)
	return x if r == R else np.interp(np.arange(0, len(x) - 1, r / R), np.arange(len(x)), x)
def blender(jobs):
	"""[from, to] each: Blender reads and writes what Python cannot"""
	if not jobs: return
	code = "import aud, json, sys, os\nfor a, b in json.loads(sys.argv[-1]):\n\ts = aud.Sound(a); e = b.rsplit('.', 1)[1]; r = int(s.specs[0]); c = {'ogg': (aud.FORMAT_FLOAT32, aud.CONTAINER_OGG, aud.CODEC_VORBIS, 96000), 'mp3': (aud.FORMAT_S16, aud.CONTAINER_MP3, aud.CODEC_MP3, 160000), 'wav': (aud.FORMAT_S16, aud.CONTAINER_WAV, aud.CODEC_PCM, 0)}[e]\n\ts.write(b, r, s.specs[1], *c)\n"
	for i in range(0, len(jobs), 60): subprocess.run([BLENDER, "-b", "--factory-startup", "--python-exit-code", "3", "--python-expr", code, "--", json.dumps(jobs[i:i + 60])], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=300, check=True)
def pack(): blender([[os.path.join(RAW, k + ".wav"), os.path.join(ART, k + ".ogg")] for k in book() if os.path.exists(os.path.join(RAW, k + ".wav")) and not os.path.exists(os.path.join(ART, k + ".ogg"))])
def unpack(): os.makedirs(RAW, exist_ok=True); blender([[os.path.join(ART, k + ".ogg"), os.path.join(RAW, k + ".wav")] for k in book() if not os.path.exists(os.path.join(RAW, k + ".wav")) and os.path.exists(os.path.join(ART, k + ".ogg"))])
# ------------------------------------------------------------------ measuring: as tools/sounds.py does it, so that old and new can be set beside each other
db = lambda v: 20 * np.log10(np.maximum(v, 1e-9)); amp = lambda d: 10 ** (d / 20)
def ear(f):
	"""the A curve: how much of each pitch the ear takes"""
	q = np.maximum(f, 1e-3) ** 2; return 12194 ** 2 * q ** 2 / ((q + 20.6 ** 2) * np.sqrt((q + 107.7 ** 2) * (q + 737.9 ** 2)) * (q + 12194 ** 2)) * 10 ** 0.1
small = lambda f: 1 / np.sqrt(1 + (250 / np.maximum(f, 1e-3)) ** 8)          # the speakers of a Steam Deck: next to nothing under 250 Hz
def through(x, curve): n = len(x) + R // 10; return np.fft.irfft(np.fft.rfft(x, n) * curve(np.fft.rfftfreq(n, 1 / R)), n)[:len(x)]
def loudest(x, secs=0.125): k = int(R * secs); c = np.concatenate([[0], np.cumsum(x ** 2)]); return float(db(np.sqrt((c[k:] - c[:-k]).max() / k if len(x) > k else c[-1] / k)))
def heard(x): return loudest(through(x, ear))
def env(x, secs=0.004): k = max(int(R * secs), 1); c = np.concatenate([[0], np.cumsum(x ** 2)]); i = np.arange(len(x)); return np.sqrt((c[np.minimum(i + k // 2 + 1, len(x))] - c[np.maximum(i - k // 2, 0)]) / k)
def middle(x): p = np.abs(np.fft.rfft(x)) ** 2 * ear(np.fft.rfftfreq(len(x), 1 / R)) ** 2; return float(np.fft.rfftfreq(len(x), 1 / R)[np.searchsorted(np.cumsum(p), p.sum() / 2)])          # half of what the ear gets of it lies under this pitch
EDGE = 60 * 2 ** (np.arange(19) / 2.2)
def print_of(x):
	"""its face: how loud it is in 18 bands and 12 pieces of its time"""
	n = max(len(x) // 12, 512); out = []
	for i in range(12): y = x[i * len(x) // 12:][:n]; p = np.abs(np.fft.rfft(y * np.hanning(len(y)), 4096)) ** 2; f = np.fft.rfftfreq(4096, 1 / R); out.append([p[(f >= a) & (f < b)].sum() for a, b in zip(EDGE[:-1], EDGE[1:])])
	v = np.maximum(10 * np.log10(np.array(out) + 1e-9), 10 * np.log10(np.max(out) + 1e-9) - 45); return (v - v.mean()).ravel() / (np.linalg.norm(v - v.mean()) + 1e-9)
alike = lambda a, b: float(print_of(a) @ print_of(b))
BURSTS = ["goblin_taunt", "sneak_enter", "wraith_taunt", "bones_taunt", "shaman_taunt"]          # these mutter: many short ones, not a single long cry
def bursts(x): e = db(env(x, 0.03) + 1e-9); return sum(1 for _ in turns(np.maximum(e - e.max(), -40)[::200]))
def turns(e, by=7.0):
	"""each time it has grown softer by so much and louder again"""
	high = low = e[0]; down = False
	for v in e:
		if not down: high = max(high, v); down = v < high - by; low = v if down else low
		else:
			low = min(low, v)
			if v > low + by: down = False; high = v; yield v
def cut(x, kind):
	"""from the first sound of it to the last, clean at both ends, as loud as its class. Also what was wrong with it: [so many bad points, why]"""
	loud, long, lo, hi = CLASS[kind]; bad = []; x = x - x.mean(); top = np.abs(x).max(); run = np.abs(x) > 0.995; clipped = int((run[2:] & run[1:-1] & run[:-2]).sum())
	if clipped > 20: bad.append((2 + min(clipped / 400, 3), "clipped %d" % clipped))
	if top < 0.05: bad.append((4, "hardly anything there"))
	x = through(x, lambda f: 1 / np.sqrt(1 + ((70 if kind in ("small", "air", "shot", "string", "hit") else 38) / np.maximum(f, 1e-3)) ** 8)); e = env(x); m = e.max(); begin = int(np.argmax(e > m * amp(-23))); last = len(e) - int(np.argmax(e[::-1] > m * amp(-36)))
	if db(e[-R // 50:].max() / m) > -13: bad.append((1.5, "breaks off"))
	floor = db(np.percentile(env(x, 0.02), 6) / m)
	if kind in ("hit", "shot", "string") and floor > -28: bad.append((min((floor + 28) / 6, 2), "noise under it %.0f dB" % floor))
	if kind in ("hit", "crash", "shot", "string", "arm"):          # one blow, not two
		top_at = begin + int(np.argmax(e[begin:begin + int(0.15 * R)])) if kind == "hit" else int(np.argmax(e)); rise = (top_at - begin) / R
		if kind == "hit" and rise > 0.05: bad.append((rise * 20, "slow to begin %.0f ms" % (rise * 1000)))
		if kind == "hit":
			q = env(x, 0.02); i = top_at + int(0.09 * R); low = q[top_at]
			while i < last:
				low = min(low, q[i])
				if q[i] > low * 2.8 and q[i] > m * 0.12: last = i - int(0.022 * R); bad.append((0.5, "a second blow cut off")); break
				i += 64
	begin = max(begin - int(0.003 * R), 0); soon = last - begin > long * R; last = min(last + int(0.03 * R), begin + int(long * R), len(x)); y = x[begin:last].copy(); n = len(y); out_ = min(int((0.16 if soon else 0.05) * R), n // 3); y -= y.mean(); y[:44] *= np.linspace(0, 1, 44); y[-out_:] *= np.linspace(1, 0, out_) ** 1.6
	if n / R < (0.08 if kind == "hit" else 0.16): bad.append((3, "too short %.2f s" % (n / R)))
	mid = middle(y); off = max(np.log2(lo / max(mid, 1)), np.log2(max(mid, 1) / hi), 0)
	if off > 0: bad.append((1 + 2 * off, "its middle lies at %.0f Hz" % mid))
	for _ in range(5):
		y *= amp(loud - heard(y)); y = np.where(np.abs(y) < 0.6, y, np.sign(y) * (0.6 + 0.3 * np.tanh((np.abs(y) - 0.6) / 0.3)))
	y -= y.mean() * np.hanning(n) * 2
	if heard(y) < loud - 1.5: bad.append((1, "all peak: %.1f dB too quiet" % (loud - heard(y))))
	return y, bad
GAME = {"bow": "arrow"}          # under another name in the game: whoever plays "arrow" there gets one of these
PICK = {}          # name: [takes], where the numbers are not to decide
def files(n): q = GAME.get(n, n); return [q] if SOUNDS[n][0] == 1 else [q + str(i + 1) for i in range(SOUNDS[n][0])]
def choose(n, say=True):
	all_ = {}; loop = SOUNDS[n][2] == "bed"
	for k in takes(n)[0]: x = read(os.path.join(RAW, "%s.%d.wav" % (n, k))); all_[k] = (x, []) if loop else cut(x, SOUNDS[n][2]); b = bursts(all_[k][0]); all_[k][1].extend([(2.0 - b, "one long cry")] if n in BURSTS and b < 2 else [])
	points = {k: sum(p for p, _ in v[1]) for k, v in all_.items()}; got = [k for k in PICK.get(n, []) if k in all_]
	while len(got) < SOUNDS[n][0] and len(got) < len(all_):
		rest = {k: points[k] + (0 if loop else sum(max(alike(all_[k][0], all_[g][0]) - 0.72, 0) * 9 for g in got)) for k in all_ if k not in got}; got.append(min(rest, key=rest.get))
	if say:
		for k, (x, bad) in all_.items(): print("%-15s %d %s %5.2f s  %6.0f Hz  %4.1f  %s" % (n, k, "*" if k in got else " ", len(x) / R, middle(x), points[k], "; ".join(w for _, w in bad)))
	return [(k, all_[k][0], points[k]) for k in got]
def round_(x):
	"""a bed that goes round: its end runs into its beginning, and no part of it stands out"""
	x = x - x.mean(); x = through(x, lambda f: 1 / np.sqrt(1 + (60 / np.maximum(f, 1e-3)) ** 8)); k = int(0.5 * R); q = np.linspace(0, np.pi / 2, k); y = x[k // 2: len(x) - k // 2].copy(); n = len(y) - k; y[:k] = y[:k] * np.sin(q) + y[n:] * np.cos(q); y = y[:n]
	e = np.sqrt(np.convolve(np.concatenate([y[-R:], y, y[:R]]) ** 2, np.ones(R) / R, "same"))[R:-R]; y = y * np.clip(np.sqrt((y ** 2).mean()) / e, 0.5, 2.0); loud = CLASS["bed"][0]
	for _ in range(3): y *= amp(loud - float(db(np.sqrt((through(np.tile(y, 2), ear)[n // 2:n // 2 + n] ** 2).mean()))))
	return np.clip(y, -0.9, 0.9)
def make(names):
	unpack(); os.makedirs(OUT, exist_ok=True)
	for n in mine(names):
		if SOUNDS[n][2] == "bed": write(os.path.join(OUT, n + ".wav"), round_(read(os.path.join(RAW, n + ".1.wav")))); continue
		for f, (k, x, p) in zip(files(n), choose(n)): write(os.path.join(OUT, f + ".wav"), x)
	l = [os.path.join(OUT, f + ".wav") for n in SOUNDS for f in files(n)]; l = [f for f in l if os.path.exists(f)]; print("%d files of this table in the game, %.1f MB, %.0f s" % (len(l), sum(map(os.path.getsize, l)) / 1e6, sum(os.path.getsize(f) for f in l) / R / 2))
def check():
	"""what every finished file promises"""
	wrong = []; rows = []
	for n, (many, _, kind, _) in SOUNDS.items():
		loud, long, lo, hi = CLASS[kind]; have = []
		for f in files(n):
			p = os.path.join(OUT, f + ".wav")
			if not os.path.exists(p): wrong.append(f + " is not there"); continue
			w = wave.open(p); form = (w.getnchannels(), w.getsampwidth(), w.getframerate()); w.close(); x = read(p); have.append(x); e = env(x); first = int(np.argmax(e > e.max() * amp(-26))) / R * 1000; h = heard(x) if kind != "bed" else float(db(np.sqrt((through(np.tile(x, 2), ear)[len(x) // 2:len(x) // 2 + len(x)] ** 2).mean()))); mid = middle(x); top = np.abs(x).max(); s = loudest(through(x, lambda q: ear(q) * small(q)))
			rows.append("%-15s %5.2f s  begins %3.0f ms  peak %.2f  to ear %6.1f  on a Deck %6.1f  middle %5.0f Hz" % (f, len(x) / R, first, top, h, s, mid))
			for good, why in ((form == (1, 2, R), "is not mono, 16 bit, 44.1 kHz"), (first < 20 or kind == "bed", "begins with %.0f ms of silence" % first), (top <= 0.92, "cuts off"), (abs(x.mean()) < 1e-3, "has its middle not at zero"), (max(abs(x[0]), abs(x[-1])) < 0.01 or kind == "bed", "clicks at an end"), (len(x) / R <= long + 0.01, "is longer than %.2f s" % long), (abs(h - loud) < 1.6, "is %.1f dB beside its class" % (h - loud)), (lo / 1.5 < mid < hi * 1.5, "has its middle at %.0f Hz" % mid), (s > h - 6 or kind in ("great", "bed"), "is nearly gone on a Deck (%.1f)" % s)):
				if not good: wrong.append(f + " " + why)
			if kind == "bed": k = int(0.1 * R); step = abs(x[0] - x[-1]); wrong += [f + " has a seam"] if step > 4 * np.percentile(np.abs(np.diff(x)), 99) or abs(db(np.sqrt((x[:k] ** 2).mean())) - db(np.sqrt((x[-k:] ** 2).mean()))) > 5 else []
		for i in range(len(have)):
			for j in range(i): a = alike(have[i], have[j]); wrong += ["%s: %d and %d are the same sound (%.2f)" % (n, j + 1, i + 1, a)] if a > 0.93 else []
	size = sum(os.path.getsize(os.path.join(OUT, f + ".wav")) for n in SOUNDS for f in files(n) if os.path.exists(os.path.join(OUT, f + ".wav"))) / 1e6; wrong += ["%.1f MB of new files, 12 are allowed" % size] if size > 12 else []
	print("\n".join(rows if "--rows" in ARG else [])); print("\n".join("FAIL " + w for w in wrong)); print("%d files measured, %.1f MB, %d wrong. Nobody has listened to them for that" % (len(rows), size, len(wrong))); return int(bool(wrong))
def sheet(names):
	import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; l = [f for n in mine(names) for f in files(n) if os.path.exists(os.path.join(OUT, f + ".wav"))]; paths = []
	for part in range(0, len(l), 40):
		row = l[part:part + 40]; fig, ax = plt.subplots(5, 8, figsize=(22, 13)); [a.axis("off") for a in ax.ravel()]
		for a, f in zip(ax.ravel(), row):
			x = read(os.path.join(OUT, f + ".wav"))[:3 * R]; k = max((len(x) - 1024) // 256, 1); S = np.stack([np.abs(np.fft.rfft(x[i * 256:i * 256 + 1024] * np.hanning(1024))) for i in range(k)], 1) if len(x) > 1300 else np.ones((513, 2)); y = np.geomspace(60, 16000, 90); G_ = S[np.minimum((y / R * 1024).astype(int), 512)]
			a.imshow(db(G_ / G_.max()), origin="lower", aspect="auto", vmin=-60, vmax=0, extent=(0, len(x) / R, 0, 90), cmap="magma"); t = np.linspace(0, len(x) / R, 400); e = env(x, 0.004)[np.minimum((t * R).astype(int), len(x) - 1)]; a.plot(t, 30 * e / e.max(), "c", lw=0.8); a.set_title("%s %.2fs" % (f, len(x) / R), fontsize=10); a.axis("on"); a.set_yticks([np.searchsorted(y, h) for h in (200, 1000, 5000)], ["200", "1k", "5k"], fontsize=6); a.tick_params(labelsize=6)
		fig.tight_layout(); q = os.path.join(RAW, "sheet_%d.png" % (part // 40 + 1)); fig.savefig(q, dpi=62); plt.close(fig); paths.append(q)
	print("\n".join(paths))
# ------------------------------------------------------------------ to listen to
FAMILIES = [("Goblin", "goblin", 1.0), ("Sneak", "sneak", 1.0), ("Orc", "orc", 1.0), ("Shaman", "shaman", 0.93), ("Wolf rider", "wolf", 1.0), ("Troll", "troll", 1.0), ("Champion, a troll's voice and lower", "troll", 0.86), ("River troll", "river", 0.95), ("Ironclad", "iron", 1.05), ("Juggernaut, the same plates and lower", "iron", 0.80), ("Skeleton", "bones", 1.0), ("Necromancer", "wraith", 1.06), ("Lich, the same and lower", "wraith", 0.86), ("Shade", "shade", 1.0), ("Harpy", "harpy", 1.0), ("Wyvern", "wyvern", 1.0), ("Newtling", "newt", 1.0), ("Orc raft", "raft", 1.0), ("Spiderling", "spider", 1.1), ("Brood sac", "sac", 1.0)]
MOMENT = {"enter": ("comes", -10.0), "taunt": ("on its way", -13.0), "hurt": ("is hurt", -13.0), "strike": ("strikes", -13.0), "die": ("dies", -12.0)}
BLOWS = [("Archer's bow", "arrow", ["arrow"], -13, 1), ("Crossbows, a volley", "quarrels", ["volley"], -13, 1), ("Siege bolt", "siege_bolt", ["ballista"], -9.5, 1), ("Catapult", "sling_arm", ["lob"], -8, 1), ("Trebuchet", "great_sling", ["lob"], -8, 1), ("Frost", "frost_wave", ["pulse"], -15, 1), ("Thrown axe", "axe_throw", ["whirl"], -15, 1), ("Thrown spear", "spear_throw", ["whirl"], -14, 1.1), ("Lightning", "lightning", ["chain"], -11, 1), ("Stone knight's sword", "stone_sword", ["maul"], -7, 1), ("Bear cannon", "bear_fire", ["roar"], -7, 1), ("Hot oil", "hot_oil", ["spit"], -10, 1),
	("It strikes hide", "hit_flesh", ["hit"], -13, 1), ("It strikes iron plates", "hit_iron", ["clank"], -13, 1), ("It strikes bones", "hit_bone", ["hit"], -13, 1), ("It strikes the raft's wood", "hit_wood", ["hit"], -13, 1), ("It strikes one who swims", "hit_water", ["hit"], -13, 1), ("A bolt in the ground", "hit_earth", ["stick"], -14, 1), ("A stone lands", "crash_earth", ["stone"], -10, 1), ("A stone falls into the water", "crash_water", ["stone"], -8, 1)]
def told(s): s = round(s, 1); return "%d:%04.1f" % (s // 60, s % 60)
def row_of(path, parts):
	"""one after the other: [text or "", numbers, pause after it]"""
	out = [np.zeros(R // 4)]; list_ = []; at = 0.25
	for text, x, rest in parts:
		if text: list_.append("%s  %s" % (told(at), text))
		out += [x, np.zeros(int(rest * R))]; at += len(x) / R + int(rest * R) / R
	x = np.concatenate(out); x = x * min(amp(10.0), 0.89 / np.abs(x).max()); mp3(path, x); open(os.path.splitext(path)[0] + ".txt", "w", encoding="utf-8", newline="\n").write("\n".join(list_) + "\n"); print("%s %s" % (path, told(len(x) / R)))
def mp3(path, x): w = path[:-4] + ".wav"; write(w, x); blender([[w, path]]); os.remove(w)
def bent(x, pitch): return np.interp(np.arange(0, len(x) - 1, pitch), np.arange(len(x)), x)
def sound_of(n, folder=OUT):
	q = [f for f in ([n] + [n + str(i) for i in range(1, 6)]) if os.path.exists(os.path.join(folder, f + ".wav"))]; return [read(os.path.join(folder, f + ".wav")) for f in q]
def listen():
	os.makedirs(LISTEN, exist_ok=True); parts = []
	for title, fam, pitch in FAMILIES:
		first = True
		for what, (word, d) in MOMENT.items():
			l = sound_of(fam + "_" + what)
			for i, x in enumerate(l): parts.append([(title + ": " if first else "    ") + word if i == 0 else "", bent(x, pitch) * amp(d), 0.35 if i < len(l) - 1 else 0.55]); first = False
		if parts: parts[-1][2] = 1.4
	x = read(os.path.join(OUT, "march.wav")); n = 8 * R; parts.append(["The tread of a large crowd, as it lies under a night", np.resize(x, n) * amp(-17) * np.clip(np.minimum(np.arange(n), np.arange(n)[::-1]) / R, 0, 1), 0.5]); row_of(os.path.join(LISTEN, "enemies.mp3"), parts); parts = []
	for title, new, old, d, pitch in BLOWS:
		for word, l in (("before", sum((sound_of(o) or sound_of(o, os.path.join(ROOT, "game/assets/audio_old")) for o in old), [])), ("now", sound_of(new))):
			for i, x in enumerate(l): parts.append([title + ", " + word if i == 0 else "", bent(x, pitch) * amp(d), 0.35])
			if parts: parts[-1][2] = 0.7 if word == "before" else 1.3
	row_of(os.path.join(LISTEN, "shots.mp3"), parts)
def music():
	"""the night's track of the first theme, as numbers"""
	p = os.path.join(RAW, "night_track.wav"); f = next(os.path.join(OUT, "music_grave" + e) for e in (".ogg", ".mp3") if os.path.exists(os.path.join(OUT, "music_grave" + e)))
	if not os.path.exists(p): blender([[f, p]])
	w = wave.open(p); c = w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float).reshape(-1, c).mean(1) / 32768; assert w.getframerate() == R; w.close(); return x
def lay(path, folder, start, secs, tune=True):
	"""what the game really played in a night (tools/soundtest.sh fight), laid over each other: from second start on"""
	q = json.load(open(path)); n = int((start + secs) * R); mix = np.zeros(n); dice = np.random.default_rng(1); have = {}
	for e in q["sounds"]:
		ms, k, d, pitch = e[:4]
		if not k or ms >= (start + secs) * 1000 or ms < start * 1000 - 12000: continue
		if k not in have: have[k] = sound_of(k, folder)
		x = bent(have[k][dice.integers(len(have[k]))], pitch) * amp(d); i = int(ms * R / 1000); mix[i:i + len(x)] += x[:n - i]
	c = [e for e in q.get("crowd", []) if e[2] > -90]
	if c: t = np.arange(n) / R; g = np.interp(t, [e[0] / 1000 for e in c], [amp(e[2]) for e in c], left=0, right=0); mix += np.resize(sound_of("march", folder)[0], n) * g
	bare = mix[int(start * R):].copy()
	if tune: m = music(); i = int(2.6 * R); mix[i:] += np.resize(m, n)[:n - i] * amp(-17)          # it begins 2.6 s after the horn, as loud as a new player hears it (Music 3)
	return mix[int(start * R):], bare, q
def loud_of(x):
	c = np.concatenate([[0], np.cumsum(through(x, ear) ** 2)]); k = int(R * 0.125); p = db(np.sqrt((c[k:] - c[:-k]) / k))[::200]; return [float(np.percentile(p, z)) for z in (50, 90, 99.5)] + [float(db(np.abs(x).max())), float(db(np.sqrt(c[-1] / len(x))))]
def night(new, old, secs=40):
	q = json.load(open(new)); c = np.array([[e[0] / 1000, e[1]] for e in q["crowd"]]); starts = np.arange(0, max(q["secs"] - secs, 0.5), 0.5); start = float(max(starts, key=lambda s: c[(c[:, 0] >= s) & (c[:, 0] < s + secs), 1].mean())); inside = c[(c[:, 0] >= start) & (c[:, 0] < start + secs), 1]; print("%.0f s of day %d at %gx from second %.1f on: %d to %d enemies, %d in the middle; %d voices at once" % (secs, q["day"], q["speed"], start, inside.min(), inside.max(), np.median(inside), q.get("voices", 0)))
	os.makedirs(LISTEN, exist_ok=True); done = {}
	for word, path, folder in [("now", new, OUT)] + ([("before", old, os.path.join(ROOT, "out/before/assets/audio"))] if old else []): m, bare, q_ = lay(path, folder, start, secs); done[word] = m; whole = lay(path, folder, 0, q_["secs"] + 1, False)[0]; print("%-7s without music: middle %.1f, loud moments %.1f, loudest %.1f dB A, peak %.1f dB, all of it %.1f; whole night %.1f / %.1f / %.1f, peak %.1f, %.1f; with music %.1f / %.1f / %.1f, peak %.1f, %.1f" % ((word,) + tuple(loud_of(bare)) + tuple(loud_of(whole)) + tuple(loud_of(m))))
	gain = min(amp(8.0), 0.89 / max(np.abs(m).max() for m in done.values()))
	for word, m in done.items(): p = os.path.join(LISTEN, "night.mp3" if word == "now" else "night_before.mp3"); mp3(p, m * gain); print(p, "%+.1f dB over the game's own volume" % db(gain))
	if old:
		a, b = loud_of(lay(new, OUT, 0, q["secs"], False)[0]), loud_of(lay(old, os.path.join(ROOT, "out/before/assets/audio"), 0, json.load(open(old))["secs"], False)[0]); d = [a[i] - b[i] for i in (0, 1, 4)]; bad = max(d) > 3.0 or a[3] > 0; print("%s the whole night beside before: in the middle %+.1f dB, in the loud moments %+.1f, all its energy %+.1f (3 are allowed); its peak lies at %.1f dB (under 0)" % (("FAIL" if bad else "ok  ",) + tuple(d) + (a[3],))); return int(bad)
	return 0
if __name__ == "__main__":
	if "--ask" in ARG: ask(WORDS, next((int(a[7:]) for a in ARG if a.startswith("--more=")), 0)); sys.exit()
	if "--cut" in ARG: make(WORDS); sys.exit()
	if "--sheet" in ARG: sheet(WORDS); sys.exit()
	if "--check" in ARG: sys.exit(check())
	if "--listen" in ARG: listen(); sys.exit()
	if "--night" in ARG: sys.exit(night(WORDS[0], WORDS[1] if len(WORDS) > 1 else None))
	if "--pack" in ARG: pack(); print(len(os.listdir(ART)) - 1, "takes in art/sfx,", sum(os.path.getsize(os.path.join(ART, f)) for f in os.listdir(ART)) // 1024, "KB"); sys.exit()
	b = book(); todo = {n: lacks(n) for n in SOUNDS}; secs = sum(SOUNDS[n][1] * len(k) for n, k in todo.items()); print("%d sounds, %d files in the game, %.0f s; %d takes there for %d credits; %d missing, %.0f s" % (len(SOUNDS), sum(v[0] for v in SOUNDS.values()), sum(v[0] * v[1] for v in SOUNDS.values()), len(b), sum(v.get("cost") or 0 for v in b.values()), sum(len(k) for k in todo.values()), secs) + (", about %d credits" % (price(b) * secs) if b else ""))
