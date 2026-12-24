#!/bin/bash
# true pictures of the landmarks on grown land, nothing on screen: tools/wonders.sh "a|oak_close,oak_play,oak_eve" [WxH]   -> out/w_<name>.png      (runs and names: game/wondershow.gd; add "towers" for a few towers beside each)
# drawn on a hidden desktop like tools/shot.sh; it refuses while the user is in a game.
cd "$(dirname "$0")/.."; R="${2:-1280x800}"; G="$(cygpath -m "$HOME")/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; mkdir -p out
python tools/hidden.py ${SECS:-100} "$G" --path game --audio-driver Dummy --windowed --resolution "$R" --script res://wondershow.gd -- "--shot=$1" "--out=$(cygpath -m "$PWD")/out" "--size=$R" 2>&1 | grep -vE "^\s*$|Godot Engine|Vulkan 1|leaked|RID|at: (cleanup|clear|~)|StringName|string_name|PagedAlloc|paged_alloc|Unreferenced" | head -${LINES_MAX:-50}
