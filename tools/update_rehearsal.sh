#!/bin/bash
# The whole update as on a Deck, with a small made-up game in a made-up home folder and a server on this computer: runs in Linux (tools/updatecheck.sh starts it in WSL)
#   update_rehearsal.sh <the repo's folder>
REPO="$1"; [ -f "$REPO/deck/update.sh" ] || { echo "FAIL no repo at '$REPO'"; exit 1; }
T="$(mktemp -d /tmp/hex-update-XXXXXX)"; [[ "$T" == /tmp/hex-update-?????? ]] && [ -d "$T" ] || { echo "FAIL no folder to play in"; exit 1; }          # everything below happens in there and nowhere else
export HOME="${T:?}/home"; G="$HOME/Games/HexDefense"; WWW="$T/www"; bad=0; SERVER=""; unset XDG_DATA_HOME
trap '[ -n "$SERVER" ] && kill $SERVER 2> /dev/null; umount -l "$T/small" 2> /dev/null; rm -rf "${T:?}"' EXIT
ok() { if [ "$1" = 0 ]; then echo "ok   $2"; else echo "FAIL $2"; bad=$((bad + 1)); fi; }
is() { if [ "$1" = "$2" ]; then ok 0 "$3"; else ok 1 "$3 (is: '$1', should be: '$2')"; fi; }

# a version of the made-up game: make <folder> <name> <date>. It writes down that it ran, and presses the button if there is a file "press"
make() {
	mkdir -p "$1"; for f in start.sh send.sh update.sh install.sh install_controls.sh steam_art.py controller_neptune.vdf README.txt; do tr -d '\r' < "$REPO/deck/$f" > "$1/$f"; done
	echo "$3 ($2)" > "$1/version.txt"; head -c 3000000 /dev/urandom > "$1/hex_defense.pck"
	cat > "$1/hex_defense.x86_64" <<'GAME'
#!/bin/bash
echo "$(cut -d'(' -f2 version.txt | tr -d ')') $* parent $PPID" >> "$HOME/ran"
[ -e "$HOME/press" ] || exit 0
rm -f "$HOME/press"; note="$HOME/note"
HEX_DEFENSE_DIR="$PWD" bash "$PWD/update.sh" --fetch "$note"
[ "$(tail -n 1 "$note")" = ready ] && touch "$PWD/../.hex-defense-ready/again"
exit 0
GAME
	chmod +x "$1"/*.sh "$1/hex_defense.x86_64"; }
offer() {          # what GitHub has: offer <name> <date>
	rm -rf "${T:?}/pack" "${T:?}/www"; mkdir -p "$WWW"; make "$T/pack/HexDefense" "$1" "$2"; tar -czf "$WWW/HexDefense.tar.gz" -C "$T/pack" HexDefense
	printf '%s HexDefense.tar.gz\n%s (%s)\n' "$(sha256sum "$WWW/HexDefense.tar.gz" | cut -d' ' -f1)" "$2" "$1" > "$WWW/latest.txt"; }
fresh() {          # a Deck with version one and a kept valley
	[[ "$HOME" == "${T:?}"/* ]] || exit 1
	rm -rf "${HOME:?}/Games" "${HOME:?}/.local"; rm -f "$HOME/ran" "$HOME/press" "$HOME/note" "$HOME/fill"
	mkdir -p "$HOME/Games" "$HOME/.local/share/godot/app_userdata/Hex Defense"; echo "a kept valley" > "$HOME/.local/share/godot/app_userdata/Hex Defense/run.save"; make "$G" one "2026-12-24 15:00"; echo 0000 > "$G/build.txt"; }
left() { ls -A "$HOME/Games" | grep -v '^HexDefense$' | tr '\n' ' '; }
ran() { cut -d' ' -f1 "$HOME/ran" 2> /dev/null | tr '\n' ' '; }
play() { (cd / && "$G/start.sh" "$@") > /dev/null 2>&1; }
news() { HEX_DEFENSE_DIR="$G" timeout 20 bash "$G/update.sh" --news "$T/news"; cat "$T/news"; }
fetch() { rm -f "$HOME/note"; HEX_DEFENSE_DIR="$G" bash "$G/update.sh" --fetch "$HOME/note"; tail -n 1 "$HOME/note"; }
at_work() { pgrep -f "$T/.*update.sh --fetch" | tr '\n' ' '; }

cat > "$T/server.py" <<'SERVE'
import http.server, os, sys, time
class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        how = open(sys.argv[2]).read().strip(); p = os.path.join(sys.argv[1], os.path.basename(self.path))
        if self.path.startswith("/from/"): self.send_response(302); self.send_header("Location", self.path[5:]); self.send_header("Content-Length", "0"); self.end_headers(); return          # as GitHub: from the release to where the file lies
        if how == "page": b = b"<html>Please sign in to this network</html>"
        elif os.path.exists(p): b = open(p, "rb").read()
        else: self.send_error(404); return
        big = p.endswith(".gz"); self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers()
        if big and how == "damaged": b = b[:1000] + b"oh no" + b[1005:]
        if big and how == "cut": self.wfile.write(b[:len(b) // 2]); return
        if big and how == "slow":
            for i in range(0, len(b), len(b) // 40): self.wfile.write(b[i:i + len(b) // 40]); time.sleep(0.1)
            return
        self.wfile.write(b)
s = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); open(sys.argv[3], "w").write(str(s.server_port)); s.serve_forever()
SERVE
echo fine > "$T/how"; python3 "$T/server.py" "$WWW" "$T/how" "$T/port" 2> /dev/null & SERVER=$!; disown
for i in $(seq 50); do [ -s "$T/port" ] && break; sleep 0.1; done
export HEX_DEFENSE_FROM="http://127.0.0.1:$(cat "$T/port")/from"; NOBODY="http://127.0.0.1:9"

echo "--- is there a newer one?"
fresh; offer two "2026-12-24 18:00"
is "$(news)" new "a newer version is seen"
head -n 1 "$WWW/latest.txt" | cut -d' ' -f1 > "$G/build.txt"; is "$(news)" "" "the newest version is quiet"
echo 0000 > "$G/build.txt"; echo "2026-12-24 20:00 (own)" > "$G/version.txt"; is "$(news)" "" "a build of our own that is newer than GitHub's is left alone"
fresh; sed -i 2d "$WWW/latest.txt"; is "$(news)" "" "a release without a date is not offered"
offer two "2026-12-24 18:00"; echo page > "$T/how"; is "$(news)" "" "the page of a hotel's network is no version"; echo fine > "$T/how"
is "$(HEX_DEFENSE_FROM=$NOBODY news)" "" "without network it is quiet"; is "$(left)" "" "and leaves nothing behind"

echo "--- the button"
touch "$HOME/press"; play some words; is "$(ran)" "one two " "the game gets it, ends, and the new version starts"
is "$(cut -d' ' -f2- "$HOME/ran" | sort -u | wc -l)" 1 "with the same words and under the same process: one long run for Steam"
is "$(cat "$G/build.txt")" "$(head -n 1 "$WWW/latest.txt" | cut -d' ' -f1)" "it knows which one it is"; is "$(left)" "" "nothing is left beside it"
is "$(cat "$HOME/.local/share/godot/app_userdata/Hex Defense/run.save")" "a kept valley" "the valley is kept"
grep -qx 0 "$HOME/note" && grep -qx unpacking "$HOME/note"; ok $? "it said how far it was: $(tr '\n' ' ' < "$HOME/note")"
play; is "$(ran)" "one two two " "the next start is a plain one"; is "$(news)" "" "and there is nothing newer"

echo "--- what can go wrong"
fresh; echo damaged > "$T/how"; is "$(fetch)" "failed damaged" "a damaged download is refused"; is "$(left)" "" "and thrown away"
echo cut > "$T/how"; is "$(fetch)" "failed net" "a download that breaks off in the middle, three times"; is "$(left)" "" "is thrown away"
is "$(HEX_DEFENSE_FROM=$NOBODY fetch)" "failed net" "no network"
is "$(HEX_DEFENSE_ROOM=99999999 fetch)" "failed room" "too little room is seen before anything is fetched"
touch "$HOME/press"; play; is "$(ran)" "one " "the old version is still there, and starts once"
echo slow > "$T/how"; (fetch > /dev/null) & sleep 2; now="$(tail -n 1 "$HOME/note")"; [ "$now" -gt 5 ] && [ "$now" -lt 95 ]; ok $? "it is on its way: $now of 100"
rm -f "$HOME/note"; sleep 1.2; is "$(at_work)$(left)" "" "stopped: it ends within a second and leaves nothing"; wait $!
HEX_DEFENSE_DIR="$G" bash -c 'bash "$0/update.sh" --fetch "$1" & sleep 1.5; kill -9 $$' "$G" "$HOME/note" 2> /dev/null; [ -n "$(at_work)" ]; ok $? "the game is gone in the middle of it"; sleep 1.2; is "$(at_work)$(left)" "" "so it ends too, and Steam does not wait for it"
echo fine > "$T/how"; is "$(fetch)" ready "all is ready, but the Deck goes off before the game ends"; is "$(news)" ready "the game knows that it lies there"; play; is "$(ran)" "one two " "the next start puts it in place"; is "$(left)" "" "nothing is left"

echo "--- a full disk"
mkdir -p "$T/small"
if mount -t tmpfs -o size=16m none "$T/small" 2> /dev/null; then
	was="$HOME"; export HOME="$T/small/home"; G="$HOME/Games/HexDefense"; export HEX_DEFENSE_ROOM=0          # (not asked beforehand: it has to notice)
	for spare in 1500 4500; do          # KB: the archive does not fit; it fits, but what is in it does not
		fresh; head -c $(($(df -Pk "$T/small" | awk 'NR == 2 { print $4 }') - spare))K /dev/zero > "$HOME/fill"
		is "$(fetch)" "failed room" "$spare KB are left: refused"; is "$(left)" "" "nothing is left of it"; play; is "$(ran)" "one " "the old version starts"
	done; unset HEX_DEFENSE_ROOM; export HOME="$was"; G="$HOME/Games/HexDefense"; umount -l "$T/small"
else echo "     (not tried: no right to make a small disk here)"; fi

echo "--- the power goes, at any moment of the swap"
n=0; one=0; two=0; for i in $(seq 40); do
	fresh; fetch > /dev/null; setsid "$G/start.sh" > /dev/null 2>&1 & p=$!; while [ ! -d "$HOME/Games/.hex-defense-ready" ] && kill -0 $p 2> /dev/null; do :; done; sleep 0.$(printf %03d $((i * 3))); kill -9 -- -$p 2> /dev/null; wait $p 2> /dev/null
	is_="$(cat "$G/version.txt" 2> /dev/null)"; rm -f "$HOME/ran"; play; case "$(ran)" in "one ") one=$((one + 1)) ;; "two ") two=$((two + 1)) ;; *) n=$((n + 1)); echo "     '$is_' was there, then ran: '$(ran)'" ;; esac
done; is $n 0 "40 times: the next start always works ($two times it was the new version, $one times the old one)"

echo "--- the old way, in Desktop Mode"
fresh; "$G/update.sh" > "$T/out" 2>&1; ok $? "Update Hex Defense: $(grep installed "$T/out" | sed "s#$HOME#~#")"; play; is "$(ran)" "two " "the new version starts"; is "$(left)" "" "nothing is left"
"$G/update.sh" 2>&1 | grep -q "newest version already"; ok $? "once more: it is the newest already"
fresh; fetch > /dev/null; offer three "2026-12-24 21:00"; "$G/update.sh" > /dev/null 2>&1; play; is "$(ran)" "three " "what the game had laid ready is not put over it afterwards"
if [ -s "$REPO/out/old_update.sh" ]; then fresh; tr -d '\r' < "$REPO/out/old_update.sh" > "$G/update.sh"; "$G/update.sh" > /dev/null 2>&1; play; is "$(ran)" "three " "an update.sh from before the button still brings this version"; fi
echo "UPDATE failures: $bad"; [ $bad = 0 ]
