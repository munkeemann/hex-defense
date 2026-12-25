#!/bin/bash
# Gets Hex Defense, or its newest version, from GitHub and installs it. Your valley, your settings and your matches
# live elsewhere and stay as they are.
#   update.sh                        the newest version on GitHub
#   update.sh 192.168.1.5:8765       a version from the PC it is made on (python serve.py in the build folder there)
# The game's own update button uses the same steps, one by one (game/scripts/updater.gd and start.sh):
#   update.sh --news FILE            is there a newer version? Writes "new" into FILE, or nothing
#   update.sh --fetch FILE           gets it and lays it ready beside the game, which runs on. Writes into FILE how far it
#                                    is: 0 to 100, "unpacking", "ready" or "failed" and why. Stops when FILE is taken away or the game is gone
#   update.sh --swap                 puts what lies ready in the place of the game; start.sh does this before it starts it
main() {
	local pc="@PC@" web="${HEX_DEFENSE_FROM:-https://github.com/munkeemann/hex-defense/releases/latest/download}" wait="" result
	[ "$1" = "--wait" ] && { wait=1; shift; }
	local home="${HEX_DEFENSE_DIR:-$HOME/Games/HexDefense}" up ready note="" from who sum name date tmp why
	up="$(dirname "$home")"
	ready="$up/.hex-defense-ready"      # a whole version, checked and unpacked; it is there or it is not
	cd "$HOME" || return 1      # (the game's folder is about to be replaced)
	case "$1" in
		--news | --fetch)
			from="$web" note="$2"
			exec 3> "$note" > /dev/null 2>&1 || return 1
			"${1#--}"
			return ;;
		--swap) swap; return ;;
	esac
	case "$pc" in @*) pc="" ;; esac      # (a PC that hands this file out writes its address there)
	[ -n "$1" ] && pc="$1"
	if [ -n "$pc" ]; then from="http://$pc" who="the PC at $pc"; else from="$web" who="GitHub"; fi
	get
	result=$?
	[ -n "$wait" ] && read -r -p "Press Enter to close."
	return $result
}

running() { pgrep -f "/hex_defense.x86_64" > /dev/null || pgrep -x "hex_defense.x86" > /dev/null; }

# What is the newest version? latest.txt: its checksum and its file, and in the second line when it was made
look() {
	sum="" name="" date=""
	{ read -r sum name; read -r date; } < <(curl -fsSL --connect-timeout 8 --max-time 30 "$from/latest.txt" 2> /dev/null)
	[ "$name" = "HexDefense.tar.gz" ] && [[ "$sum" =~ ^[0-9a-f]{64}$ ]]
}

# --- the whole way, in Desktop Mode
get() {
	local have old
	if running; then
		echo "Hex Defense is running. Close it first."
		return 1
	fi
	if ! look; then
		if [ -n "$name" ]; then echo "That is not Hex Defense. Nothing was changed."
		elif [ -n "$pc" ]; then echo "The PC at $pc does not answer. Is serve.py running there, and is it on the same network?"
		else echo "GitHub does not answer. Is the Deck online?"; fi
		return 1
	fi
	[ -f "$home/send.sh" ] && bash "$home/send.sh" --say $pc < /dev/null      # (your last matches go to the PC you once got the game from, if it listens)
	for old in "$up"/.hex-defense-*/old; do      # an update that was cut off at the worst moment: the game is still there
		[ -d "$old" ] && [ ! -e "$home" ] && mv "$old" "$home" && echo "(The last update was cut off; the version from before is back.)"
	done
	rm -rf "$up"/.hex-defense-?????? "$ready"
	have="$(cat "$home/build.txt" 2> /dev/null)"
	if [ "$sum" = "$have" ] && [ -f "$home/hex_defense.x86_64" ]; then
		[ -n "$pc" ] && echo "$pc" > "$home/pc.txt"
		echo "This is the newest version already: $(head -n 1 "$home/version.txt" 2> /dev/null)"
		bash "$home/install.sh" < /dev/null      # (menu, buttons and pictures are looked after all the same)
		return 0
	fi
	mkdir -p "$up" || return 1
	echo "Getting Hex Defense from $who..."
	if ! bring; then
		case "$why" in
			net) echo "The download broke off. Nothing was changed." ;;
			damaged) echo "The download is damaged. Nothing was changed; try again." ;;
			*) echo "It could not be unpacked (is the Deck full?). Nothing was changed." ;;
		esac
		return 1
	fi
	put_in || return 1
	echo "Hex Defense $(head -n 1 "$home/version.txt") is installed in $home."
	bash "$home/install.sh" < /dev/null
}

# --- the same in three steps, for the game
news() {
	find "$up" -maxdepth 1 -name '.hex-defense-??????' -mmin +60 -exec rm -rf {} + 2> /dev/null      # (left over when the power went)
	look || return 1
	[ "$sum" = "$(cat "$home/build.txt" 2> /dev/null)" ] && return 0
	local mine; mine="$(head -n 1 "$home/version.txt" 2> /dev/null)"
	[[ "${date:0:16}" > "${mine:0:16}" ]] || return 0      # (a build of our own can be newer than the one on GitHub)
	if [ "$sum" = "$(cat "$ready/HexDefense/build.txt" 2> /dev/null)" ]; then echo ready >&3; else echo new >&3; fi
}

fetch() {
	echo 0 >&3
	look || { echo "failed net" >&3; return 1; }
	rm -rf "$up"/.hex-defense-?????? "$ready"
	bring || { echo "failed $why" >&3; return 1; }
	rm -f "$tmp/head"
	sync -f "$tmp" 2> /dev/null      # (all of it is really on the disk before it counts as ready)
	mv -T "$tmp" "$ready" || { rm -rf "$tmp"; echo "failed room" >&3; return 1; }
	echo ready >&3
}

swap() {
	running && return 1      # (a second one: it goes on reading from its folder)
	[ -f "$ready/HexDefense/hex_defense.x86_64" ] && [ -f "$ready/HexDefense/hex_defense.pck" ] || { rm -rf "$ready"; return 1; }
	# first out of the way: were the power to go after the swap, the old version would lie there and look like a new one
	tmp="$(mktemp -d "$up/.hex-defense-XXXXXX")" && mv -T "$ready" "$tmp" || { rm -rf "$tmp" "$ready"; return 1; }
	put_in || return 1
	bash "$home/install_controls.sh" < /dev/null
	return 0
}

# --- the steps
# Gets the archive into a new folder $tmp, checks it and unpacks it there. If not: $why is net, damaged, room or stop
bring() {
	local try got="" free
	why=room
	free="$(df -Pm "$up" 2> /dev/null | awk 'NR == 2 { print $4 }')"
	[ "${free:-9999}" -lt "${HEX_DEFENSE_ROOM:-500}" ] && return 1      # (twice what it takes: the valley wants to be kept meanwhile)
	tmp="$(mktemp -d "$up/.hex-defense-XXXXXX")" || return 1
	for try in 1 2 3; do      # (a home network hiccups now and then)
		[ $try -gt 1 ] && echo "That broke off. Once more..." && sleep 2
		why=net
		pull && got=1 && break
		[ $why != net ] && break
	done
	if [ -z "$got" ]; then
		rm -rf "$tmp"
		return 1
	fi
	[ -n "$note" ] && echo unpacking >&3
	if [ "$(sha256sum "$tmp/game.tar.gz" | cut -d' ' -f1)" != "$sum" ]; then
		why=damaged
		rm -rf "$tmp"
		return 1
	fi
	if ! tar -xzf "$tmp/game.tar.gz" -C "$tmp" || [ ! -f "$tmp/HexDefense/hex_defense.x86_64" ] || [ ! -f "$tmp/HexDefense/hex_defense.pck" ] || ! echo "$sum" > "$tmp/HexDefense/build.txt"; then
		why=room
		rm -rf "$tmp"
		return 1
	fi
	rm -f "$tmp/game.tar.gz"
	if [ -n "$pc" ] && [ -z "$note" ]; then echo "$pc" > "$tmp/HexDefense/pc.txt"; elif [ -f "$home/pc.txt" ]; then cp "$home/pc.txt" "$tmp/HexDefense/pc.txt"; fi
	return 0
}

pull() {      # one try
	local fair=(--connect-timeout 8 --speed-limit 2000 --speed-time 15 -o "$tmp/game.tar.gz") code job all now was=""
	if [ -z "$note" ]; then
		curl -fL --progress-bar "${fair[@]}" "$from/$name"
		code=$?
	else
		curl -fsL -D "$tmp/head" "${fair[@]}" "$from/$name" &
		job=$!
		while kill -0 $job 2> /dev/null; do
			if [ ! -e "$note" ] || ! kill -0 $PPID 2> /dev/null; then      # stopped, or the game is gone
				kill $job
				why=stop
			fi
			all="$(grep -i '^content-length:' "$tmp/head" 2> /dev/null | tail -n 1 | tr -cd 0-9)"
			now="$(stat -c %s "$tmp/game.tar.gz" 2> /dev/null || echo 0)"
			[ "${all:-0}" -gt 0 ] && now=$((now * 100 / all)) && [ $now != "$was" ] && echo $now >&3 && was=$now
			sleep 0.25
		done
		wait $job
		code=$?
	fi
	[ $code = 23 ] && why=room      # (curl could not write)
	return $code
}

# The new version out of $tmp to where the old one is. At every moment one of the two is there, whole
put_in() {
	trap '' INT TERM HUP      # (these steps belong together, even if somebody closes the window)
	# Both names change places in one step, so not even a power cut finds the place empty (renameat2, RENAME_EXCHANGE)
	if [ -d "$home" ] && python3 -c 'import ctypes, os, sys; a, b = map(os.fsencode, sys.argv[1:]); sys.exit(ctypes.CDLL(None).renameat2(-100, a, -100, b, 2) != 0)' "$tmp/HexDefense" "$home" 2> /dev/null; then
		trap - INT TERM HUP
		rm -rf "$tmp"
		return 0
	fi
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
	return 0
}

main "$@"
