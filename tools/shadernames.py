"""A name inside a function that is also a uniform of the same shader: Godot says nothing, but takes the uniform instead, and where the name is written to the graphics card refuses the whole shader (26 Dec: the hexagons under the hand were gone). No window needed.
python tools/shadernames.py"""
import re, sys
from pathlib import Path
S = Path(__file__).resolve().parent.parent / "game" / "shaders"
TYPE = r"(?:float|int|uint|bool|[biu]?vec[234]|mat[234])"
def whole(f, seen):
    if f in seen or not f.exists(): return ""
    seen.add(f); t = re.sub(r"(?<!:)//[^\n]*|/\*.*?\*/", "", f.read_text("utf-8"), flags=re.S)
    return re.sub(r'#include\s+"([^"]+)"', lambda m: whole(S / m[1].split("/")[-1], seen), t)
def names(t):          # what is declared inside functions and as their arguments (the parts of a struct are no names of their own)
    t = re.sub(r"\bstruct\s+\w+\s*\{[^}]*\}", "", t); out = set(); deep = 0; at = 0
    for m in re.finditer(r"[{}]", t):
        if deep > 0: out |= declared(t[at:m.start()])
        else: out |= {a for a in re.findall(r"[(,]\s*(?:(?:in|out|inout|const)\s+)*%s\s+(\w+)" % TYPE, t[at:m.start()])}
        deep += 1 if m[0] == "{" else -1; at = m.end()
    return out
def declared(t):
    out = set()
    for m in re.finditer(r"\b%s\s+(\w+[^;]*)" % TYPE, t):
        flat = m[1]
        while True:          # what stands in brackets holds commas of its own
            less = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", "", flat)
            if less == flat: break
            flat = less
        out |= {n[0] for n in (re.match(r"\w+", p.strip()) for p in flat.split(",")) if n}
    return out
bad = 0; n = 0
for f in sorted(S.glob("*.gdshader")):
    t = whole(f, set()); n += 1; own = {a or b for a, b in re.findall(r"\buniform\s+(?:(?:lowp|mediump|highp)\s+)?(?:%s\s+(\w+)|sampler\w+\s+(\w+))" % TYPE, t)}
    for x in sorted(own & names(t)): bad += 1; print("BROKEN %s: '%s' is a uniform and a name inside a function" % (f.name, x))
print("%d shaders, %d names that clash" % (n, bad)); sys.exit(bad > 0)
