"""One shader with all it includes in one file, for a trial: python tools/oneshader.py tile > out/trial/name.gdshader     (then change it by hand and compare: tools/cost.sh 9 --deck --parts --pick=trialname --trials=name)"""
import re, sys, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "game", "shaders")
seen = set()
def read(n):
    if n in seen: return ""
    if n.endswith("inc"): seen.add(n)
    return re.sub(r'#include "(?:res://shaders/)?([^"]+)"', lambda m: read(m.group(1)), open(os.path.join(D, n), encoding="utf-8").read())
if __name__ == "__main__": sys.stdout.reconfigure(encoding="utf-8", newline="\n"); print(read(sys.argv[1] + ".gdshader"))
