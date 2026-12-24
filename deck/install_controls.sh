#!/bin/bash
# Tells Steam which button does what in Hex Defense (grips and trackpads too). Safe to run
# again. It touches nothing that belongs to another game, and a layout you changed yourself stays yours.
# install_controls.sh [the game's name in your Steam library]
here="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
title="${1:-Hex Defense}"
file="hex_defense_neptune.vdf"
# Steam files the layouts of non-Steam games under the title in small letters, without these characters
key="$(printf '%s' "$title" | tr '[:upper:]' '[:lower:]' | tr -d '/\?%*:|"<>.')"

steam=""
for d in "$HOME/.local/share/Steam" "$HOME/.steam/steam" "$HOME/.var/app/com.valvesoftware.Steam/.local/share/Steam"; do
	if [ -d "$d/steamapps" ] || [ -d "$d/userdata" ]; then
		steam="$d"
		break
	fi
done
by_hand() {
	echo "To choose it yourself: open the game in Gaming Mode, press the controller icon, open the layout, then Templates: \"Hex Defense\"."
}
if [ -z "$steam" ]; then
	echo "Controls: Steam's folder is not where it usually is, so the button layout was not installed. The game works without it."
	exit 0
fi

# the layout as a template: it can be picked by hand whatever happens below
templates="$steam/controller_base/templates"
if ! mkdir -p "$templates" 2>/dev/null || ! cp -f "$here/controller_neptune.vdf" "$templates/$file"; then
	echo "Controls: Steam's template folder could not be written to, so the button layout was not installed. The game works without it."
	exit 0
fi

configs="$steam/steamapps/common/Steam Controller Configs"
for u in "$steam"/userdata/*/; do             # everybody who has signed in to Steam on this Deck
	id="$(basename "$u")"
	[[ "$id" =~ ^[1-9][0-9]+$ ]] && mkdir -p "$configs/$id/config"
done
done_for=0
kept=0
for user in "$configs"/*/; do
	[ -d "${user}config" ] || continue
	set="${user}config/configset_controller_neptune.vdf"
	if [ ! -s "$set" ]; then
		printf '"controller_config"\n{\n}\n' > "$set"
	fi
	# what Steam has noted for this game so far: the lines between its name and the next closing bracket
	have="$(tr -d '\r' < "$set" | awk -v k="\"$key\"" '{ l = $0; gsub(/^[ \t]+|[ \t]+$/, "", l) } tolower(l) == k { on = 1; next } on && l == "}" { exit } on')"
	if [ -n "$have" ]; then
		if printf '%s' "$have" | grep -q "$file"; then
			done_for=$((done_for + 1))      # ours already: the new file above is all it needs
		else
			kept=$((kept + 1))              # the player's own choice
		fi
		continue
	fi
	if ! grep -q '^[[:space:]]*"controller_config"' "$set" || [ "$(tr -d '\r' < "$set" | sed -e 's/[[:space:]]*$//' -e '/^$/d' | tail -n 1)" != "}" ]; then
		echo "Controls: one of Steam's lists looks different than expected and was left alone."
		continue
	fi
	cp -p "$set" "$set.before-hex-defense"
	# our entry goes in front of the list's last bracket
	awk -v k="$key" -v f="$file" '
		{ line[NR] = $0; if ($0 ~ /^[ \t]*}[ \t\r]*$/) last = NR }
		END {
			for (i = 1; i <= NR; i++) {
				if (i == last) printf "\t\"%s\"\n\t{\n\t\t\"template\"\t\t\"%s\"\n\t}\n", k, f
				print line[i]
			}
		}' "$set.before-hex-defense" > "$set.new" && mv "$set.new" "$set" && done_for=$((done_for + 1))
done

if [ "$done_for" -gt 0 ]; then
	echo "Controls: Steam has the button layout. If the grips on the back do nothing in the game, restart Steam once."
elif [ "$kept" -gt 0 ]; then
	echo "Controls: you have a layout of your own for this game, so it stays."
else
	echo "Controls: the button layout is ready."
fi
by_hand
