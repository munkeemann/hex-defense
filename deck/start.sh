#!/bin/bash
# Starts Hex Defense. Beside it, without making anybody wait: the matches played since the last time go to the PC, if
# it is on and serve.py runs there, and the pictures in Steam's library are put up if they could not be before.
here="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
cd "$here" || exit 1
quietly() { env -u LD_LIBRARY_PATH -u LD_PRELOAD "$@" < /dev/null > /dev/null 2>&1; }      # (Steam lends games its own libraries; the system's programs want theirs)
{ quietly timeout 40 bash send.sh; quietly timeout 20 python3 steam_art.py --quiet; } &
./hex_defense.x86_64 "$@"
code=$?
if [ "$code" != 0 ]; then
	logs="${XDG_DATA_HOME:-$HOME/.local/share}/godot/app_userdata/Hex Defense/logs"
	[ -d "$logs" ] && echo "$(date '+%F %T') the game ended with $code, version $(head -n 1 version.txt 2> /dev/null)" >> "$logs/ends.log"
fi
quietly timeout 8 bash send.sh      # (what was just played; a second when the PC is off)
exit "$code"
