#!/bin/bash
# runs the exported pack invisibly in WSL: linux_run.sh <pck> <WxH> [game args...]          pictures go to ~/hexrun_<copy>/out
# Every copy of the game has a folder of its own there: with one for all, two helpers at once put their packs over each other's and took each other's pictures (26 Dec). SECS: at most so long, LP: threads
P="$1"; R="$2"; shift 2; D=$(dirname "$P"); H=~/hexrun_$(basename "$(dirname "$D")"); mkdir -p ~/hexrun "$H/out"
[ ~/hexrun/godot -nt "$D/godot_linux" ] || { cp "$D/godot_linux" ~/hexrun/godot; chmod +x ~/hexrun/godot; }
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json WAYLAND_DISPLAY= LP_NUM_THREADS=${LP:-3}
echo "start $(date +%T)"; ln -f ~/hexrun/godot "$H/godot"; cp "$P" "$H/godot.pck"; echo "copied $(date +%T)"; cd "$H"; rm -f out/*.png
timeout ${SECS:-275} xvfb-run -a -s "-screen 0 ${R}x24" nice ./godot --audio-driver Dummy --rendering-driver vulkan --windowed --resolution "$R" -- "--out=$H/out" "$@"
rm -f godot.pck; echo "end $(date +%T)"
