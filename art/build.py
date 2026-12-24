"""python art/build.py towers.py [--only=archer,castle]     builds in background Blender (low priority), prints OK lines or the error
   python art/build.py --sheet=out.png:a,b,c [--cols=4]   joins art/shots/<name>.png into art/shots/out.png"""
import subprocess, sys, os
H = os.path.dirname(os.path.abspath(__file__)); B = r"E:\Blender\blender-5.2.2-windows-x64\blender.exe"
if sys.argv[1].startswith("--sheet="):
    from PIL import Image
    out, names = sys.argv[1][8:].split(":"); cols = next((int(a[7:]) for a in sys.argv if a.startswith("--cols=")), 4)
    im = [Image.open(os.path.join(H, "shots", n+".png")).convert("RGB") for n in names.split(",")]; w, h = im[0].size
    s = Image.new("RGB", (w*min(cols, len(im)), h*(-(-len(im)//cols))))
    for i, m in enumerate(im): s.paste(m.resize((w, h)), (w*(i % cols), h*(i//cols)))
    s.save(os.path.join(H, "shots", out)); print(os.path.join(H, "shots", out)); sys.exit()
r = subprocess.run([B, "-b", "-t", "3", "--factory-startup", "--python-exit-code", "3", "--python", os.path.join(H, sys.argv[1]), "--"]+sys.argv[2:], capture_output=True, text=True, encoding="utf-8", errors="replace", creationflags=0x40)
bad = r.returncode != 0
print("\n".join(l for l in (r.stdout+r.stderr).splitlines() if l.startswith("OK ") or l.startswith("NOTE") or (bad and ("Error" in l or "File \"" in l or "Traceback" in l or l.startswith("    ")))))
sys.exit(r.returncode)
