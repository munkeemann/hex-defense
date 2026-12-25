#!/bin/bash
# the update button: the title with a made-up answer (no window, a few seconds), then the whole update in Linux with a small made-up game and a server on this computer (half a minute, needs WSL): tools/updatecheck.sh [title|rehearsal]
cd "$(dirname "$0")/.."; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; bad=0
if [ "$1" != rehearsal ]; then
	O=$(timeout 90 "$G" --headless --path game --resolution 1280x800 -- --updatecheck --small --deck --cold 2>&1); echo "$O" | grep -E "^(ok|FAIL|UPDATECHECK)|SCRIPT ERROR|Parse Error|at: .*\.gd"
	echo "$O" | grep -q "UPDATECHECK failures: 0" && ! echo "$O" | grep -q "SCRIPT ERROR" || { echo "FAIL the title: not finished, or with failures"; bad=1; }
fi
if [ "$1" != title ]; then
	mkdir -p out; git show 80fbbda:deck/update.sh > out/old_update.sh 2> /dev/null          # the last one from before the button: people who still have it come over with it
	W="$(cygpath -m "$PWD" | sed -E 's#^([A-Za-z]):#/mnt/\L\1#')"
	if MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu -e true < /dev/null > /dev/null 2>&1; then MSYS_NO_PATHCONV=1 timeout 200 wsl.exe -d Ubuntu -e bash "$W/tools/update_rehearsal.sh" "$W" < /dev/null 2>&1 | grep -vE "Killed|^Controls:"; [ ${PIPESTATUS[0]} = 0 ] || bad=1
	else echo "     (no Linux on this computer: the rehearsal was left out)"; fi
fi
echo "UPDATE CHECK failures: $bad"; exit $bad
