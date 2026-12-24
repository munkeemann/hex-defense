#!/bin/bash
# Shows the PC how the matches on this Deck went: sends what was written since the last time, the matches and the
# newest logs, nothing else (no saves, no settings). When the PC does not answer it is gone within a second.
#   send.sh                     quietly, to the PC the game came from (start.sh)
#   send.sh --say [address]     says what it did (update.sh)
here="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
say=""
[ "$1" = "--say" ] && { say=1; shift; }
pc="${1:-$(head -n 1 "$here/pc.txt" 2> /dev/null)}"
data="${XDG_DATA_HOME:-$HOME/.local/share}/godot/app_userdata/Hex Defense"
[[ "$pc" =~ ^[A-Za-z0-9.-]+(:[0-9]+)?$ ]] && [ -d "$data" ] || exit 0
[ "$(curl -fsS --connect-timeout 1 --max-time 2 "http://$pc/hello" 2> /dev/null)" = "hex-defense" ] || exit 0

mark="$data/sent"            # everything older than this file is on the PC
next="$data/.sent-$$"
trap 'rm -f "$next"' EXIT
touch "$next" || exit 0      # (before looking: what is written meanwhile goes along next time)
newer=()
[ -e "$mark" ] && newer=(-newer "$mark")
version="$(head -n 1 "$here/version.txt" 2> /dev/null | tr -cd 'A-Za-z0-9 .,:()-' | cut -c1-60)"

# one file; what the PC does not want (4xx) is not offered again, everything else is
give() {
	local code
	code="$(curl -sS --connect-timeout 2 --max-time 20 -o /dev/null -w '%{http_code}' -H "X-Version: $version" -H "Expect:" \
		-H "Content-Type: application/octet-stream" --data-binary "@$2" "http://$pc/$1" 2> /dev/null)"
	case "$code" in
		2??) return 0 ;;
		4??) return 1 ;;
		*) [ -n "$say" ] && echo "The PC stopped answering; the rest of your matches go along next time."; exit 1 ;;
	esac
}
matches=0
while IFS= read -r f; do
	give match "$f" && matches=$((matches + 1))
done < <(find "$data/matches" -maxdepth 1 -type f -name '*.jsonl' -size -8M "${newer[@]}" 2> /dev/null | sort | tail -n 60)
while IFS= read -r f; do
	give log "$f"
done < <(find "$data/logs" -maxdepth 1 -type f -name '*.log' -size -3M "${newer[@]}" -printf '%T@ %p\n' 2> /dev/null | sort -n | tail -n 3 | cut -d' ' -f2-)
mv -f "$next" "$mark"
if [ -n "$say" ] && [ "$matches" -gt 0 ]; then
	[ "$matches" = 1 ] && echo "Your last match is on the PC now." || echo "Your last $matches matches are on the PC now."
fi
exit 0
