"""What whole long runs of a bot say, side by side: python tools/fifty.py out/fair*_with.txt ...     how far, how much of all damage the best one and two kinds of tower did, how many of one kind stood at the end, night lengths, the kings' last seconds"""
import re, sys, statistics as S
rows = []
for f in sys.argv[1:]:
    t = open(f, encoding="utf-8", errors="replace").read()
    m = re.search(r"^RUN.*$", t, re.M); nights = [x for x in t.splitlines() if re.match(r" +\d+ \S+ +\d+ foes", x)]
    if not m or not nights: print(f, "has no end"); continue
    by = [int(x) for x in re.findall(r" (\d+)%", m.group(0).split("damage")[1].split("skills")[0])]; k = {}
    for a, b in re.findall(r"([a-z_]+?)\d?×(\d+)", nights[-1]): k[a] = k.get(a, 0) + int(b)
    most = max(k.items(), key=lambda q: q[1], default=("-", 0)); held = int(re.search(r"(?:WON|after) (\d+)", m.group(0)).group(1)); sec = [int(x) for x in re.findall(r" (\d+) s, castle", "\n".join(nights))]
    kings = ["%s:%ss" % (re.match(r" +(\d+)", x).group(1), y.group(1)) for x in nights for y in [re.search(r"king (\d+) s", x)] if y]
    rows.append((held, by[0], sum(by[:2]))); print("%-22s %s %2d  best %2d%%  best two %2d%%  kinds with 3%% or more %2d  most of one kind %s %d  %3.0f min at 3x  kings %s" % (f.split("/")[-1], "WON " if " WON " in m.group(0) else "fell", held, by[0], sum(by[:2]), sum(x >= 3 for x in by), *most, sum(sec) / 180, " ".join(kings)))
if rows: print("%d runs: %d reach the end, %d night 20 or more; middle night %g; best kind %.0f%%, best two %.0f%% on average" % (len(rows), sum(r[0] >= 50 for r in rows), sum(r[0] >= 20 for r in rows), S.median(r[0] for r in rows), S.mean(r[1] for r in rows), S.mean(r[2] for r in rows)))
