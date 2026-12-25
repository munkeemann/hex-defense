#!/bin/bash
# the bar with 23 more towers, invented ones (tools/many.py), in a copy of the game: tools/many.sh barcheck.sh bar | tools/many.sh padcheck.sh | tools/many.sh shot.sh run4_page1 1600x900          (any script of tools/ and its words; pictures come back to out/)
# the game's own tables stay as they are. KEEP=1: leaves the copy in out/many_<this copy> and takes it again as it is
D=$(cd "$(dirname "$0")/.." && pwd); T="$D/out/many_$(basename "$D")"
if [ "$KEEP" ] && [ -d "$T/game" ]; then for f in "$D"/game/scripts/*.gd; do case "$f" in */data.gd|*/commanders.gd) ;; *) cp "$f" "$T/game/scripts/";; esac; done; cp "$D"/game/shaders/*.gdshader* "$T/game/shaders/"; else python "$D/tools/many.py" "$T" || exit 1; fi
cp "$D"/tools/*.sh "$T/tools/"; bash "$T/tools/$1" "${@:2}"; R=$?; mv "$T"/out/hex_*.png "$D/out/" 2>/dev/null
[ "$KEEP" ] || rm -rf "$T"; exit $R
