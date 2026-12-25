"""Builds Hex Defense for the Steam Deck, with everything the Deck needs to install and update it.

    python tools/build_deck.py [--serve] [--out FOLDER] [--art FOLDER]

    <out>/HexDefense/      what goes on the Deck: the game, its pictures, start, install, update, buttons, README.txt
    <out>/download/        the same as one archive, and latest.txt with its checksum and its version
    <out>/serve.py         offers it to the Deck on the home network (--serve starts it right away)
    <out>/matches/         what was played on the Deck (python tools/match.py --deck); a build never touches it

It takes about a minute. It stops, and leaves the last build as it was, when a script does not parse, when something the game
needs was left out of the package, when a picture in deck/art is missing or has the wrong size, and when anything in the
package names the person or the folders of this PC.
Needs the export templates of Godot 4.7.1. What stays out of the game is the filter in game/export_presets.cfg.
"""
import argparse
import getpass
import hashlib
import os
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "game")
DECK = os.path.join(ROOT, "deck")
GODOT = os.environ.get("GODOT") or os.path.expanduser("~/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe")
OUT = os.path.join(os.path.expanduser("~"), "Vibe code", "builds", "steamdeck-hex-defense")
PRESET = "Linux (Steam Deck)"
PICTURES = {"capsule.png": (600, 900), "header.png": (920, 430), "hero.png": (3840, 1240), "logo.png": None, "icon.png": (256, 256)}
SCRIPTS = ("start.sh", "send.sh", "update.sh", "install.sh", "install_controls.sh", "steam_art.py", "controller_neptune.vdf", "README.txt")


def say(text):
    print(time.strftime("%H:%M:%S ") + text, flush=True)


def look_at_pictures(art):
    """Steam's pictures: there, real PNGs, of the size Steam shows them in."""
    wrong = []
    for name, size in PICTURES.items():
        path = os.path.join(art, name)
        if not os.path.exists(path):
            wrong.append("%s is missing" % name)
            continue
        with open(path, "rb") as f:
            head = f.read(26)
        if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
            wrong.append("%s is not a PNG" % name)
            continue
        w, h = struct.unpack(">II", head[16:24])
        if size and (w, h) != size:
            wrong.append("%s is %dx%d, it has to be %dx%d" % (name, w, h, *size))
        if not size and not (w <= 1280 and h <= 720 and head[25] in (4, 6)):
            wrong.append("%s is %dx%d%s, it has to be transparent and at most 1280x720" % (name, w, h, "" if head[25] in (4, 6) else " and not transparent"))
    if wrong:
        sys.exit("The pictures for Steam's library (%s) are not ready:\n  %s" % (art, "\n  ".join(wrong)))


def godot(args, log, what, game=("--path", GAME)):
    """Runs Godot without a window and out of the way of whatever else the PC does; stops the build at any error."""
    with open(log, "w", encoding="utf-8") as f:
        code = subprocess.run([GODOT, "--headless", *game] + args + ["--", "--x"], stdout=f, stderr=subprocess.STDOUT, cwd=os.path.dirname(log),
                              creationflags=0x4000 if os.name == "nt" else 0).returncode
    with open(log, encoding="utf-8", errors="replace") as f:
        bad = [x for x in f if re.match(r"(SCRIPT )?ERROR|.*Parse Error|BROKEN", x)]
    if code or bad:
        print("".join(bad[:12]) or "ended with %d" % code)
        sys.exit("%s failed (all of it: %s). The last build is as it was." % (what, log))


def version():
    git = lambda *a: subprocess.run(["git", "-C", ROOT] + list(a), capture_output=True, text=True).stdout.strip()
    return "%s (%s%s)" % (time.strftime("%Y-%m-%d %H:%M"), git("rev-parse", "--short=7", "HEAD") or "no git",
                          ", with changes" if git("status", "--porcelain", "-uno") else "")


def nobody_named(*places):
    """Nothing that leaves this PC may name its user or one of their folders. Looks at every byte, also as wide letters."""
    who = {getpass.getuser(), os.path.basename(os.path.expanduser("~"))}
    words = [w for w in who if len(w) > 2] + ["C:/Users", "C:\\Users", "/mnt/c/", "/c/Users"]
    looks = [(w, re.compile(re.escape(w.encode(code)), re.I)) for w in words for code in ("utf-8", "utf-16-le", "utf-32-le")]
    for place in places:
        for dp, dirs, names in os.walk(place):
            dirs[:] = [d for d in dirs if d not in (".godot", "native")]
            for n in names:
                with open(os.path.join(dp, n), "rb") as f:
                    b = f.read()
                for w, look in looks:
                    if look.search(b) or w.lower() in n.lower():
                        sys.exit("%s names this PC or its user (%s...): not building. The last build is as it was." % (os.path.join(dp, n), w[:3]))


def pack(game, path):
    """The archive a Deck downloads. Returns its checksum."""
    def plain(i):
        i.uid = i.gid = 0
        i.uname = i.gname = ""
        i.mode = 0o755 if i.isdir() or i.name.endswith((".sh", ".x86_64")) else 0o644
        return i
    with tarfile.open(path, "w:gz", compresslevel=5) as t:
        t.add(game, "HexDefense", filter=plain)
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--art", default=os.path.join(DECK, "art"))
    ap.add_argument("--serve", action="store_true", help="offer it to the Deck when it is done")
    a = ap.parse_args()
    out = os.path.abspath(a.out)
    look_at_pictures(a.art)
    new = os.path.join(out, ".new")          # the build grows here; what is offered changes at the very end
    shutil.rmtree(new, ignore_errors=True)
    game = os.path.join(new, "HexDefense")
    os.makedirs(os.path.join(game, "art"))
    nobody_named(GAME, DECK)                 # (inside the package much of it is compressed: so the sources too)

    say("Reading the scripts and importing...")
    godot(["--import"], os.path.join(new, "import.log"), "The import")
    godot(["--script", "res://check.gd"], os.path.join(new, "check.log"), "Reading the scripts")
    say("Exporting...")
    binary = os.path.join(game, "hex_defense.x86_64")
    godot(["--export-release", PRESET, binary], os.path.join(new, "export.log"), "The export")
    if not os.path.exists(binary) or not os.path.exists(binary[:-7] + ".pck"):
        sys.exit("The export made nothing. Are the export templates of this Godot installed (Editor > Manage Export Templates)?")
    godot(["--script", os.path.join(ROOT, "tools", "packcheck.gd")], os.path.join(new, "pack.log"), "Opening everything in the package", ("--main-pack", binary[:-7] + ".pck"))

    for name in SCRIPTS:
        with open(os.path.join(DECK, name), "rb") as f:
            data = f.read().replace(b"\r\n", b"\n")      # (Linux wants its own line ends)
        with open(os.path.join(game, name), "wb") as f:
            f.write(data)
    for name in PICTURES:
        shutil.copyfile(os.path.join(a.art, name), os.path.join(game, "icon.png") if name == "icon.png" else os.path.join(game, "art", name))
    now = version()
    with open(os.path.join(game, "version.txt"), "w", newline="\n") as f:
        f.write(now + "\n")
    nobody_named(game)

    say("Packing...")
    down = os.path.join(out, "download")
    os.makedirs(down, exist_ok=True)
    os.makedirs(os.path.join(out, "matches"), exist_ok=True)
    archive = os.path.join(new, "HexDefense.tar.gz")
    sha = pack(game, archive)
    with open(os.path.join(new, "latest.txt"), "w", newline="\n") as f:
        f.write("%s HexDefense.tar.gz\n%s\n" % (sha, now))          # the second line tells the game which of two versions is the newer one (update.sh --news)
    try:
        os.replace(archive, os.path.join(down, "HexDefense.tar.gz"))
        os.replace(os.path.join(new, "latest.txt"), os.path.join(down, "latest.txt"))
        shutil.copyfile(os.path.join(game, "update.sh"), os.path.join(down, "update.sh"))
        shutil.copyfile(os.path.join(ROOT, "tools", "serve_deck.py"), os.path.join(out, "serve.py"))
        shutil.rmtree(os.path.join(out, "HexDefense"), ignore_errors=True)      # (last: the Deck never asks for this one)
        os.replace(game, os.path.join(out, "HexDefense"))
    except PermissionError as e:
        sys.exit("%s is in use (is the Deck fetching it right now?). Build again in a moment." % e.filename)
    shutil.rmtree(new, ignore_errors=True)
    size = lambda p: os.path.getsize(p) / 1e6
    say("Done: version %s. The game is %.0f MB, the download %.0f MB, in %s" % (now, size(os.path.join(out, "HexDefense", "hex_defense.x86_64")) + size(os.path.join(out, "HexDefense", "hex_defense.pck")), size(os.path.join(down, "HexDefense.tar.gz")), out))
    if a.serve:
        try:
            subprocess.run([sys.executable, os.path.join(out, "serve.py")])
        except KeyboardInterrupt:
            pass
    else:
        print('Now offer it to the Deck:   python "%s"' % os.path.join(out, "serve.py"))


if __name__ == "__main__":
    main()
