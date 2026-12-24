"""Offers Hex Defense to the Steam Deck on the home network and takes the matches played there.

    python serve.py        (in the build folder; Ctrl+C stops it)

The Deck can fetch the newest game archive and the update script, nothing else on this PC. What it sends (matches and
logs, plain text) is looked at, named here and kept in matches/ and matches/logs/; nothing of it is ever run.
Built by tools/build_deck.py. python serve.py 8765 127.0.0.1 tries it on this PC alone.
"""
import http.server
import json
import os
import re
import shutil
import socket
import sys
import threading
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = os.path.join(HERE, "download")
MATCHES = os.path.join(HERE, "matches")
LOGS = os.path.join(MATCHES, "logs")
MOST = {"match": 8 << 20, "log": 3 << 20}      # bytes of one
MANY = {"match": 1000, "log": 40}              # so many are kept: matches are refused then, of the logs the oldest go
ROOM = 300 << 20                               # bytes of all matches together
PORT = 8765                                    # the only one the firewall of this PC lets in
one = threading.Lock()

# What the Deck's browser shows.
PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>Hex Defense</title><style>
body{font:20px/1.5 sans-serif;background:#121726;color:#e8e6da;max-width:680px;margin:36px auto;padding:0 20px}
h1{color:#f0c878;font-weight:normal;margin-bottom:0} li{margin:14px 0} small,.v{color:#a9b0c4} a{color:#f0c878}
code{background:#070a14;padding:12px 14px;display:block;border-radius:6px;user-select:all;font-size:21px;margin-top:6px}</style></head>
<body><h1>Hex Defense for the Steam Deck</h1><p class="v">Version @VERSION@</p>
<ol><li>Copy this line: tap it once, then press L2 (right click) and choose <b>Copy</b>.
<code>curl -s http://@PC@/get | bash</code></li>
<li>Open <b>Konsole</b>: Steam icon at the bottom left, type <b>konsole</b> (Steam + X brings up the keyboard).</li>
<li>Press L2, choose <b>Paste</b>, then Enter. When it is done, go back to Gaming Mode: Hex Defense is in your library
under Non-Steam.</li></ol>
<p><small>New version later? In Desktop Mode: application menu &gt; Games &gt; <b>Update Hex Defense</b>. Your valley stays.<br>
No keyboard at hand? Instead of the three steps, <a href="/install-hex-defense.desktop">save this installer</a> and double-click it in your Downloads folder.</small></p></body></html>"""

INSTALLER = """[Desktop Entry]
Type=Application
Name=Install Hex Defense
Comment=Gets the game from the PC at @PC@ and installs it
Exec=bash -c "curl -fsS http://@PC@/get | bash; echo; read -r -p 'Press Enter to close.'"
Icon=applications-games
Terminal=true
"""


def say(text):
    print(time.strftime("%H:%M  ") + text, flush=True)


def version():
    try:
        with open(os.path.join(HERE, "HexDefense", "version.txt"), encoding="utf-8") as f:
            return f.readline().strip()
    except OSError:
        return "?"


def offered():
    """latest.txt ("<sha256> <archive>") and the archive it names."""
    with open(os.path.join(FILES, "latest.txt"), encoding="utf-8") as f:
        return ["latest.txt", f.read().split()[1]]


def match_name(data, build):
    """A match as it is kept, and the name it gets from its own first line: (name, bytes). ValueError if it is none."""
    lines = data.decode("utf-8").split("\n")
    events = []
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        try:
            e = json.loads(line)
        except ValueError:
            if i < len(lines) - 2:      # (the last one may be cut off, when the game was)
                raise
            continue
        if not isinstance(e, dict) or not isinstance(e.get("what"), str):
            raise ValueError("not an event")
        events.append(e)
    first = events[0] if events else {}
    day, clock = str(first.get("date", "")), str(first.get("clock", ""))
    if first.get("what") not in ("start", "back") or not re.fullmatch(r"20\d\d-\d\d-\d\d", day, re.A) or not re.fullmatch(r"\d\d:\d\d:\d\d", clock, re.A):
        raise ValueError("no beginning")
    if build and not first.get("version"):      # the game does not know its own version on the Deck
        first["version"] = build
        lines[next(i for i, l in enumerate(lines) if l.strip())] = json.dumps(first, ensure_ascii=False, separators=(",", ":"))
    return "%s_%s.jsonl" % (day, clock.replace(":", "-")), "\n".join(lines).encode("utf-8")


def keep(folder, name, data):
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, name)
    with open(path + ".new", "wb") as f:
        f.write(data)
    os.replace(path + ".new", path)


class Handler(http.server.BaseHTTPRequestHandler):
    timeout = 60                       # seconds a silent Deck is waited for
    protocol_version = "HTTP/1.1"

    def finish(self):
        """The other side hangs up first: when this PC did, now and then the end of a large file never arrived."""
        try:
            self.connection.settimeout(15)
            while self.connection.recv(1 << 16):
                pass
        except OSError:
            pass
        super().finish()

    def log_message(self, *_):
        pass

    def do_POST(self):
        """A match or a log of the Deck."""
        kind = self.path.strip("/")
        try:
            size = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            size = 0
        if kind not in MOST or not 0 < size <= MOST[kind]:
            self.close_connection = True
            return self.send_error(413 if kind in MOST and size > 0 else 400)
        data = self.rfile.read(size)
        if len(data) != size:      # it went away in the middle
            self.close_connection = True
            return
        build = re.sub(r"[^A-Za-z0-9 .,:()-]", "", self.headers.get("X-Version") or "")[:60]
        with one:
            if kind == "log":
                self.take_log(data, build)
                return self.head(0, "text/plain")
            try:
                name, data = match_name(data, build)
            except (ValueError, StopIteration, RecursionError):
                return self.send_error(400)
            path = os.path.join(MATCHES, name)
            new = not os.path.exists(path)
            there = [f.stat().st_size for f in os.scandir(MATCHES)] if os.path.isdir(MATCHES) else []
            if new and len(there) >= MANY[kind] or sum(there) + size > ROOM:
                say("The folder matches is full: move some of it away.")
                return self.send_error(507)
            if new or len(data) >= os.path.getsize(path):      # (the same match again, played on)
                keep(MATCHES, name, data)
                say("%s match from the Deck: %s   (python tools/match.py --deck reads it)" % ("A" if new else "More of a", name))
        self.head(0, "text/plain")

    def take_log(self, data, build):
        text = data.decode("utf-8", "replace").replace("\0", "")
        name = time.strftime("deck_%Y-%m-%d_%H-%M-%S")
        n = sum(f.startswith(name) for f in os.listdir(LOGS)) if os.path.isdir(LOGS) else 0
        keep(LOGS, "%s_%d.txt" % (name, n + 1), ("version %s\n%s" % (build or "?", text)).encode("utf-8"))
        for old in sorted(f for f in os.listdir(LOGS) if re.fullmatch(r"deck_[\d_-]+\.txt", f))[:-MANY["log"]]:
            os.remove(os.path.join(LOGS, old))

    def do_GET(self):
        name = self.path.split("?")[0].strip("/")
        host = self.headers.get("Host", "")
        if name == "hello":
            return self.text("hex-defense", "text/plain")
        if name in ("", "get", "update.sh", "install-hex-defense.desktop"):
            if not re.fullmatch(r"[A-Za-z0-9.-]+(:\d+)?", host):
                return self.send_error(400)
            if name == "":
                return self.text(PAGE.replace("@PC@", host).replace("@VERSION@", version()), "text/html; charset=utf-8")
            if name.endswith(".desktop"):
                return self.text(INSTALLER.replace("@PC@", host), "application/x-desktop", name)
            with open(os.path.join(FILES, "update.sh"), encoding="utf-8", newline="") as f:      # told where it came from
                return self.text(f.read().replace("@PC@", host), "text/plain; charset=utf-8")
        if name not in offered():
            return self.send_error(404)
        path = os.path.join(FILES, name)
        big = name.endswith(".gz")
        with open(path, "rb") as f:
            self.head(os.fstat(f.fileno()).st_size, "application/octet-stream")
            if big:
                say("The Deck is fetching version %s..." % version())
            try:
                shutil.copyfileobj(f, self.wfile, 1 << 20)
            except OSError:
                self.close_connection = True
                return say("The Deck went away in the middle.")
        if big:
            say("The Deck has it.")

    def text(self, words, kind, save_as=""):
        data = words.encode("utf-8")
        self.head(len(data), kind, save_as)
        self.wfile.write(data)

    def head(self, size, kind, save_as=""):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(size))
        self.send_header("Cache-Control", "no-store")
        if save_as:
            self.send_header("Content-Disposition", 'attachment; filename="%s"' % save_as)
        self.end_headers()


class Server(http.server.ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"      # (on Windows that would let two programs share the port, and neither work)
    daemon_threads = True

    def server_bind(self):
        if os.name == "nt":
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()

    def handle_error(self, request, client_address):      # a connection that broke off is nothing to worry about
        if not isinstance(sys.exc_info()[1], OSError):
            super().handle_error(request, client_address)


def my_address():
    """This PC's address on the home network (nothing is sent)."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.168.255.255", 9))
        return s.getsockname()[0]
    except OSError:
        return socket.gethostbyname(socket.gethostname())
    finally:
        s.close()


def is_us(port):
    """Is it this very program that has the port?"""
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/hello" % port, timeout=2) as r:
            return r.read(20) == b"hex-defense"
    except Exception:      # (whatever it is, it does not speak like us)
        return False


def main(port=PORT, bind=""):      # 127.0.0.1 to try it on this PC alone
    if not os.path.exists(os.path.join(FILES, "latest.txt")):
        sys.exit("There is nothing to offer yet: python tools/build_deck.py makes it.")
    try:
        server = Server((bind, port), Handler)
    except OSError:
        if is_us(port):
            return print("Hex Defense is being offered already, in another window. That one hands out the newest build by itself; leave it open.")
        sys.exit("Another program is using port %d, most likely the serve.py of another game. Close that one, then start this again.\n"
                 "(No other port will do: the firewall of this PC lets the Deck in at this one only.)" % port)
    with server:
        at = "%s:%d" % (bind or my_address(), port)
        print("Hex Defense %s is ready for the Deck.\n\nThe first time, in Desktop Mode, open this in the Deck's browser:   http://%s\n"
              "or type this in Konsole:                                          curl -s http://%s/get | bash\n"
              "Later: application menu > Games > Update Hex Defense.\n\n"
              "Leave this window open while you play, and the matches come here by themselves. Ctrl+C ends it.\n" % (version(), at, at), flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else PORT, sys.argv[2] if len(sys.argv) > 2 else "")
