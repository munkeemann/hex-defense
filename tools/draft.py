"""Fills the empty picks of a draft in game/scripts/deed from the spec of its model: python tools/draft.py ../night/swarm/<tid>.json ...
Names, words and looks only; what a pick does ("does") and all numbers are for whoever writes the tower. What is written already stays."""
import json, os, re, sys
for p in sys.argv[1:]:
    tid = os.path.basename(p)[:-5]; f = os.path.join(os.path.dirname(__file__), "../game/scripts/deed", tid + ".json"); x = json.load(open(f, encoding="utf-8")); picks = json.load(open(p, encoding="utf-8")).get("picks", {})
    if x.get("ups") or not x.get("draft"): print(tid, "has its picks"); continue
    if any(s + i not in picks for i in "123" for s in "ab"): print(tid, "the spec does not name six picks yet"); continue
    x["ups"] = [{s: {"name": picks[s + i]["name"], "text": picks[s + i]["text"].rstrip("."), "does": {}, "look": picks[s + i].get("part", "")} for s in "ab"} for i in "123"]
    open(f, "w", encoding="utf-8", newline="\n").write(re.sub(r"\[\s+(-?\d+),\s+(-?\d+)\s+\]", r"[\1, \2]", json.dumps(x, ensure_ascii=False, indent="\t")) + "\n"); print(tid, "filled")
