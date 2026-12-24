"""Theme music with the ElevenLabs music API (costs credits, a take of two minutes costs about 810). Three concepts, each one tune in two halves: day, then night with the drums.
  python tools/make_music.py wheel|cloister|warcamp ...    -> art/music/<name>.mp3 (never over one that is there; --take=2 makes <name>_2.mp3)
The key comes from ELEVENLABS_API_KEY and is never printed. All stand on D like every sound of the game (D E G A)."""
import json, os, sys, threading, urllib.error, urllib.request
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "art", "music")
NOT = ["vocals", "singing", "key change", "cinematic orchestra", "brass", "epic trailer music", "synthesizer", "ambient pad", "electric guitar", "modern drum kit", "fade out"]
SAME = ["instrumental", "repeating hypnotic loop", "acoustic medieval ensemble", "clear plucked notes", "dry close recording"]
C = {
	"wheel": {"day": 60000, "night": 60000, "all": ["medieval estampie dance", "D Dorian", "96 BPM", "3/4 time"],
		"d": ["plucked lute and citole playing a lively two bar riff that repeats", "simple catchy five note fiddle tune every eight bars", "soft hurdy-gurdy underneath", "warm sunny village morning"],
		"n": ["loud tabor drum and tambourine", "driving hurdy-gurdy playing the riff with buzzing accents", "fiddle tune an octave lower", "handclaps", "urgent torchlit dance"]},
	"cloister": {"day": 60000, "night": 60000, "all": ["medieval minimalism", "D minor", "72 BPM", "4/4 time"],
		"d": ["bright psaltery and harp plucking an interlocking nine note pattern", "small hand bells answering", "gentle recorder phrase every eight bars", "clockwork, delicate, cold clear morning"],
		"n": ["deep frame drum heartbeat", "psaltery pattern twice as fast", "low pipe organ bass notes that move", "large church bell", "ominous vigil at midnight"]},
	"warcamp": {"day": 57600, "night": 57600, "all": ["nordic folk", "D Phrygian", "100 BPM", "4/4 time"],
		"d": ["tagelharpa bowed riff that repeats", "bone flute melody of three notes", "jaw harp", "plucked lyre", "smoky camp fire, waiting"],
		"n": ["huge frame drums, five strikes then a rest", "stamping and wooden sticks", "shawm and war horn calls", "tagelharpa riff harder and lower", "shield wall, battle"]}}
def make(n, take):
	c = C[n]; out = os.path.join(OUT, n + ("_%s" % take if take else "") + ".mp3")
	if os.path.exists(out): return print(n, "is there already:", out)
	chunk = lambda t, k, ms: {"text": t, "duration_ms": ms, "positive_styles": c["all"] + c[k] + SAME, "negative_styles": NOT + (["drums", "percussion"] if k == "d" else []), "context_adherence": "high"}
	night = dict(chunk("[Night] {drums enter loud on the first beat, same riff, twice the energy}", "n", c["night"]), context_adherence="low")
	body = {"model_id": "music_v2_5", "composition_plan": {"chunks": [chunk("[Day] {riff starts at once and repeats}", "d", c["day"]), night]}}
	q = urllib.request.Request("https://api.elevenlabs.io/v1/music?output_format=mp3_44100_128", data=json.dumps(body).encode(), method="POST", headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
	try:
		with urllib.request.urlopen(q, timeout=560) as r: data = r.read(); cost = r.headers.get("character-cost", "?")
	except urllib.error.HTTPError as e: return print(n, "refused", e.code, e.read()[:500].decode("utf-8", "replace"))
	os.makedirs(OUT, exist_ok=True); open(out, "wb").write(data); print(n, "%.1f MB, %s credits" % (len(data) / 1e6, cost))
if __name__ == "__main__":
	take = next((a[7:] for a in sys.argv if a.startswith("--take=")), ""); gate = threading.Semaphore(2); T = [threading.Thread(target=lambda n=n: [gate.acquire(), make(n, take), gate.release()]) for n in sys.argv[1:] if n in C]
	for t in T: t.start()
	for t in T: t.join()
