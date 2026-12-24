#!/bin/bash
# Puts Hex Defense into this Steam Deck's menus and into Steam's library, with its pictures and its buttons. Run it in
# Desktop Mode, from the game's folder. Running it again is fine. It needs no password and changes nothing outside your
# own home folder.
here="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
apps="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
chmod +x "$here"/*.sh "$here/hex_defense.x86_64"
mkdir -p "$apps" || exit 1
cat > "$apps/hex-defense.desktop" <<END
[Desktop Entry]
Type=Application
Name=Hex Defense
Comment=Build by day, defend by night
Exec="$here/start.sh"
Path=$here
Icon=$here/icon.png
Categories=Game;
Terminal=false
END
cat > "$apps/hex-defense-update.desktop" <<END
[Desktop Entry]
Type=Application
Name=Update Hex Defense
Comment=Gets the newest version from GitHub
Exec="$here/update.sh" --wait
Path=$here
Icon=$here/icon.png
Categories=Game;
Terminal=true
END
chmod +x "$apps/hex-defense.desktop" "$apps/hex-defense-update.desktop"
echo "Hex Defense is in the application menu, under Games."

[ -f "$here/install_controls.sh" ] && bash "$here/install_controls.sh"      # which button does what

wait=0
in_library=1
asked="${XDG_DATA_HOME:-$HOME/.local/share}/godot/app_userdata/Hex Defense/steam_asked"
asked_already() {      # since Steam was started: it may not have written that down yet, and asked twice it would show the game twice
	local up age
	up="$(ps -o etimes= -p "$(pgrep -xo steam)" 2> /dev/null | tr -cd '0-9')"
	age=$(($(date +%s) - $(stat -c %Y "$asked" 2> /dev/null || echo 0)))
	[ -n "$up" ] && [ "$age" -lt "$up" ]
}
if grep -qsaF "$here/start.sh" "$HOME"/.local/share/Steam/userdata/*/config/shortcuts.vdf; then
	echo "It is in Steam's library already."
elif command -v steamos-add-to-steam > /dev/null && pgrep -x steam > /dev/null; then
	if asked_already; then
		echo "Steam was asked to add it a while ago. Should it be missing in Gaming Mode, run this once more from here."
	elif steamos-add-to-steam "$apps/hex-defense.desktop" > /dev/null 2>&1; then
		mkdir -p "$(dirname "$asked")" && touch "$asked"
		echo "Steam is adding it to your library. One moment..."
		wait=25
	else
		in_library=""
		echo "Steam did not take it. In Steam: Games > Add a Non-Steam Game to My Library, tick Hex Defense, Add."
	fi
else
	in_library=""
	echo "To see it in Gaming Mode: in Steam choose Games > Add a Non-Steam Game to My Library, tick Hex Defense, Add."
fi
python3 "$here/steam_art.py" --wait=$wait
[ -n "$in_library" ] && echo && echo "Done. Back to Gaming Mode now (the icon on the desktop): Hex Defense is in the library, under Non-Steam."
exit 0
