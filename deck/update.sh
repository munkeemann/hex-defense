#!/bin/bash
# Gets Hex Defense, or its newest version, from GitHub and installs it. Your valley, your settings and your matches
# live elsewhere and stay as they are.
#   update.sh                        the newest version on GitHub
#   update.sh 192.168.1.5:8765       a version from the PC it is made on (python serve.py in the build folder there)
main() {
	local pc="@PC@" web="${HEX_DEFENSE_FROM:-https://github.com/munkeemann/hex-defense/releases/latest/download}" wait="" result
	[ "$1" = "--wait" ] && { wait=1; shift; }
	local home="${HEX_DEFENSE_DIR:-$HOME/Games/HexDefense}"
	case "$pc" in @*) pc="" ;; esac      # (a PC that hands this file out writes its address there)
	[ -n "$1" ] && pc="$1"
	if [ -n "$pc" ]; then get "http://$pc" "the PC at $pc" "$home" "$pc"; else get "$web" "GitHub" "$home" ""; fi
	result=$?
	[ -n "$wait" ] && read -r -p "Press Enter to close."
	return $result
}

get() {
	local from="$1" who="$2" home="$3" pc="$4" up tmp sum name have old try got=""
	up="$(dirname "$home")"
	cd "$HOME" || return 1      # (this folder is about to be replaced)
	if pgrep -f "/hex_defense.x86_64" > /dev/null || pgrep -x "hex_defense.x86" > /dev/null; then
		echo "Hex Defense is running. Close it first."
		return 1
	fi
	read -r sum name < <(curl -fsSL --connect-timeout 8 --max-time 30 "$from/latest.txt" 2> /dev/null)
	if [ -z "$name" ]; then
		[ -n "$pc" ] && echo "The PC at $pc does not answer. Is serve.py running there, and is it on the same network?" || echo "GitHub does not answer. Is the Deck online?"
		return 1
	fi
	if [ "$name" != "HexDefense.tar.gz" ]; then
		echo "That is not Hex Defense. Nothing was changed."
		return 1
	fi
	[ -f "$home/send.sh" ] && bash "$home/send.sh" --say $pc < /dev/null      # (your last matches go to the PC you once got the game from, if it listens)
	for old in "$up"/.hex-defense-*/old; do      # an update that was cut off at the worst moment: the game is still there
		[ -d "$old" ] && [ ! -e "$home" ] && mv "$old" "$home" && echo "(The last update was cut off; the version from before is back.)"
	done
	rm -rf "$up"/.hex-defense-??????
	have="$(cat "$home/build.txt" 2> /dev/null)"
	if [ "$sum" = "$have" ] && [ -f "$home/hex_defense.x86_64" ]; then
		[ -n "$pc" ] && echo "$pc" > "$home/pc.txt"
		echo "This is the newest version already: $(head -n 1 "$home/version.txt" 2> /dev/null)"
		bash "$home/install.sh" < /dev/null      # (menu, buttons and pictures are looked after all the same)
		return 0
	fi
	mkdir -p "$up" || return 1
	tmp="$(mktemp -d "$up/.hex-defense-XXXXXX")" || return 1
	echo "Getting Hex Defense from $who..."
	for try in 1 2 3; do      # (a home network hiccups now and then)
		[ $try -gt 1 ] && echo "That broke off. Once more..." && sleep 2
		curl -fL --progress-bar --connect-timeout 8 --speed-limit 2000 --speed-time 15 -o "$tmp/game.tar.gz" "$from/$name" && got=1 && break
	done
	if [ -z "$got" ]; then
		echo "The download broke off. Nothing was changed."
		rm -rf "$tmp"
		return 1
	fi
	if [ "$(sha256sum "$tmp/game.tar.gz" | cut -d' ' -f1)" != "$sum" ]; then
		echo "The download is damaged. Nothing was changed; try again."
		rm -rf "$tmp"
		return 1
	fi
	if ! tar -xzf "$tmp/game.tar.gz" -C "$tmp" || [ ! -f "$tmp/HexDefense/hex_defense.x86_64" ] || [ ! -f "$tmp/HexDefense/hex_defense.pck" ]; then
		echo "It could not be unpacked (is the Deck full?). Nothing was changed."
		rm -rf "$tmp"
		return 1
	fi
	echo "$sum" > "$tmp/HexDefense/build.txt"
	if [ -n "$pc" ]; then echo "$pc" > "$tmp/HexDefense/pc.txt"; elif [ -f "$home/pc.txt" ]; then cp "$home/pc.txt" "$tmp/HexDefense/pc.txt"; fi
	trap '' INT TERM HUP      # (the next two steps belong together, even if somebody closes the window)
	if [ -e "$home" ] && ! mv "$home" "$tmp/old"; then
		echo "The old version could not be moved away. Nothing was changed."
		rm -rf "$tmp"
		trap - INT TERM HUP
		return 1
	fi
	if ! mv "$tmp/HexDefense" "$home"; then
		if [ -e "$tmp/old" ] && ! mv "$tmp/old" "$home"; then
			echo "The new version could not be put in place. The old one is in $tmp/old."
			trap - INT TERM HUP
			return 1
		fi
		echo "The new version could not be put in place; what was there before is back."
		rm -rf "$tmp"
		trap - INT TERM HUP
		return 1
	fi
	trap - INT TERM HUP
	rm -rf "$tmp"
	echo "Hex Defense $(head -n 1 "$home/version.txt") is installed in $home."
	bash "$home/install.sh" < /dev/null
}

main "$@"
