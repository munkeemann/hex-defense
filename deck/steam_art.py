#!/usr/bin/env python3
"""Puts the pictures of Hex Defense into Steam's library on this Deck: the tall one, the wide one, the big one behind
the game's page and its lettering.

    steam_art.py               for everybody who has the game in the library here
    steam_art.py --wait=25     Steam was just asked to add it: waits so many seconds until it has written that down
    steam_art.py --quiet       says nothing and only puts up what has never been there (start.sh)

Steam names such pictures after the number it gave the game, and that number stands in its list of other games
(userdata/<who>/config/shortcuts.vdf). The list is only read here. A picture you chose yourself stays; only ours are
replaced by newer ones (steam_art.json beside the game's saves remembers which those are).

The little icon stands in the list itself. Steam keeps the list in its head and writes it anew when it closes, so it is
only filled in here while Steam is closed, only if it is empty, and only if the list can be written back byte for byte;
a copy of the list is made first. Otherwise it is left to Steam, which was handed the icon with the menu entry.
"""
import hashlib
import json
import os
import re
import struct
import sys
import time

HERE = os.path.dirname(os.path.realpath(__file__))
NAME = "Hex Defense"
PROGRAMS = ("start.sh", "hex_defense.x86_64")
PICTURES = {"capsule.png": "p", "header.png": "", "hero.png": "_hero", "logo.png": "_logo"}
ENDINGS = (".png", ".jpg", ".jpeg", ".webp")
FIXED = {2: 4, 3: 4, 7: 8, 10: 8}      # kinds of numbers in the list, and their bytes
quiet = "--quiet" in sys.argv


def say(text):
    if not quiet:
        print(text)


def read_map(b, i, depth=0):
    """A map of Steam's binary list from place i on, as [kind, key, value] in its order, and the place behind it."""
    if depth > 8:
        raise ValueError("too deep")
    out = []
    while True:
        kind = b[i]                    # (IndexError at a list that is cut off)
        i += 1
        if kind == 8:
            return out, i
        end = b.index(0, i)
        key, i = b[i:end], end + 1
        if kind == 0:
            value, i = read_map(b, i, depth + 1)
        elif kind == 1:
            end = b.index(0, i)
            value, i = b[i:end], end + 1
        elif kind in FIXED:
            value = b[i:i + FIXED[kind]]
            if len(value) != FIXED[kind]:
                raise ValueError("cut off")
            i += FIXED[kind]
        else:
            raise ValueError("unknown kind %d" % kind)
        out.append([kind, key, value])


def write_map(items):
    out = b""
    for kind, key, value in items:
        out += bytes([kind]) + key + b"\0" + (write_map(value) if kind == 0 else value + b"\0" if kind == 1 else value)
    return out + b"\x08"


def read_list(b):
    """The whole list; ValueError if anything in it is not as it should be."""
    if len(b) > 16 << 20:
        raise ValueError("too large")
    try:
        top, end = read_map(b, 0)
    except IndexError:
        raise ValueError("cut off")
    if end != len(b) or len(top) != 1 or top[0][0] != 0 or top[0][1].lower() != b"shortcuts" or any(e[0] != 0 for e in top[0][2]):
        raise ValueError("not a list of games")
    if write_map(top) != b:
        raise ValueError("does not come out the same")
    return top


def field(entry, name, kind):
    found = [f for f in entry[2] if f[1].lower() == name and f[0] == kind]
    return found[0] if len(found) == 1 else None


def is_ours(entry):
    exe, title = field(entry, b"exe", 1), field(entry, b"appname", 1)
    if not exe:
        return False
    path = os.fsdecode(exe[2]).strip()
    path = path[1:].split('"')[0] if path.startswith('"') else path
    if os.path.basename(path) not in PROGRAMS:
        return False
    return os.path.realpath(os.path.dirname(path)) == HERE or bool(title and title[2] == NAME.encode())


def number(entry):
    """The number Steam gave the game, or None. Numbers of games that are not from Steam have their highest bit set."""
    f = field(entry, b"appid", 2)
    n = struct.unpack("<I", f[2])[0] if f else 0
    return n if n & 0x80000000 else None


def lists():
    """Steam's lists of other games, of everybody who has signed in on this Deck."""
    home, seen = os.path.expanduser("~"), {}
    for steam in (".local/share/Steam", ".steam/steam", ".steam/root", ".var/app/com.valvesoftware.Steam/.local/share/Steam"):
        users = os.path.join(home, steam, "userdata")
        for who in sorted(os.listdir(users)) if os.path.isdir(users) else []:
            config = os.path.join(users, who, "config")
            if re.fullmatch(r"[1-9][0-9]*", who) and os.path.isdir(config):
                seen[os.path.realpath(config)] = 1
    return list(seen)


def find():
    """[(config folder, our entry in it)] and how many lists could not be read."""
    out, odd = [], 0
    for config in lists():
        path = os.path.join(config, "shortcuts.vdf")
        try:
            with open(path, "rb") as f:
                b = f.read()
            if b:
                out += [(config, e) for e in read_list(b)[0][2] if is_ours(e)]
        except FileNotFoundError:
            pass
        except (OSError, ValueError):
            odd += 1
    return out, odd


def sha(b):
    return hashlib.sha256(b).hexdigest()


def replace(path, b):
    """The file is there whole, or as it was before."""
    new = path + ".hex-defense-new"
    try:
        with open(new, "wb") as f:
            f.write(b)
            f.flush()
            os.fsync(f.fileno())
        os.replace(new, path)
    finally:
        if os.path.exists(new):
            os.remove(new)


def put_up(config, n, art, ours):
    """Our pictures for game number n. Returns (how many are there, how many are the player's own)."""
    grid, there, own = os.path.join(config, "grid"), 0, 0
    os.makedirs(grid, exist_ok=True)
    for name, b in art.items():
        stem = os.path.join(grid, "%d%s" % (n, PICTURES[name]))
        path = stem + ".png"
        if any(os.path.lexists(stem + e) for e in ENDINGS if e != ".png"):
            own += 1
            continue
        if os.path.lexists(path):
            try:
                with open(path, "rb") as f:
                    now = sha(f.read())
            except OSError:
                now = ""
            if now == sha(b):
                ours[path] = now
                there += 1
                continue
            if ours.get(path) != now:
                own += 1
                continue
        elif quiet and path in ours:      # taken away by the player
            continue
        replace(path, b)
        ours[path] = sha(b)
        there += 1
    return there, own


def steam_runs():
    """Is Steam open? Also yes if that cannot be found out."""
    try:
        for p in os.listdir("/proc"):
            if p.isdigit():
                try:
                    with open("/proc/%s/comm" % p) as f:
                        if f.read().strip() in ("steam", "steamwebhelper"):
                            return True
                except OSError:
                    pass
        return False
    except OSError:
        return True


def fill_in_icon(config, icon):
    """The path of the little icon goes into Steam's list, if that is safe. True if it stands there now."""
    path = os.path.join(config, "shortcuts.vdf")
    with open(path, "rb") as f:
        old = f.read()
    top = read_list(old)
    fields = [field(e, b"icon", 1) for e in top[0][2] if is_ours(e)]
    empty = [f for f in fields if f and not f[2]]
    if not empty:
        return bool(fields) and all(fields)
    if steam_runs():
        return False
    for f in empty:
        f[2] = os.fsencode(icon)
    new = write_map(top)
    if len(new) != len(old) + len(os.fsencode(icon)) * len(empty) or read_list(new) != top:
        return False
    replace(path + ".before-hex-defense", old)
    with open(path, "rb") as f:
        if f.read() != old or steam_runs():
            return False
    replace(path, new)
    return True


def main():
    wait = max([int(a[7:]) for a in sys.argv if re.fullmatch(r"--wait=\d+", a)] or [0])
    art = {}
    for name in PICTURES:
        with open(os.path.join(HERE, "art", name), "rb") as f:
            art[name] = f.read()
    end = time.time() + wait
    while True:
        found, odd = find()
        if found or time.time() >= end:
            break
        time.sleep(1)
    if odd:
        say("Pictures: one of Steam's lists looks different than expected and was left alone.")
    if not found:
        say("Pictures: Steam has not noted the game yet. They come when you first start it from there, and show once Steam has been restarted.")
        return
    note = os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share"), "godot", "app_userdata", NAME, "steam_art.json")
    try:
        with open(note, encoding="utf-8") as f:
            ours = json.load(f)
        ours = {k: v for k, v in ours.items() if isinstance(v, str)}
    except (OSError, ValueError, AttributeError):
        ours = {}
    before, there, own, icons = dict(ours), 0, 0, 0
    for config, entry in found:
        n = number(entry)
        if n is None:
            say("Pictures: Steam has given the game no number yet. They come by themselves at the next start.")
            continue
        a, b = put_up(config, n, art, ours)
        there, own = there + a, own + b
        try:
            icons += fill_in_icon(config, os.path.join(HERE, "icon.png"))
        except (OSError, ValueError):
            pass
    if ours != before:
        os.makedirs(os.path.dirname(note), exist_ok=True)
        replace(note, json.dumps(ours, indent=1).encode())
    if there:
        say("Pictures: they are in Steam's library. You see them after going back to Gaming Mode.")
    if own:
        say("Pictures: %d of them you chose yourself, so those stay." % own)
    if there and not icons:
        say("(Should the little icon be missing in the list: Steam > the game > Properties > click the empty square > %s)" % os.path.join(HERE, "icon.png"))


if __name__ == "__main__":
    try:
        main()
    except OSError as e:
        say("Pictures: could not be put up (%s). The game works without them." % (e.strerror or e))
