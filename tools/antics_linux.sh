#!/bin/bash
# the Linux half of tools/antics.sh: <project> <WxH> <names> <threads> [words for the game...]
W="$1"; R="$2"; N="$3"; T="$4"; shift 4; D=~/hexantics/$(basename "$(dirname "$W/x")"); mkdir -p $D/out; cd $D; trap "rm -f $D/godot.pck" EXIT
[ -e godot ] || ln ~/hexrun/godot godot; rm -f out/*.png; cp "$W/out/hits.pck" godot.pck; echo "start $(date +%T)"; export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json WAYLAND_DISPLAY= LP_NUM_THREADS=$T
timeout ${SECS:-540} xvfb-run -a -s "-screen 0 ${R}x24" nice -n 15 ./godot --fixed-fps 60 --audio-driver Dummy --rendering-driver vulkan --windowed --resolution "$R" -- --cold "--shot=$N" "--out=$D/out" "$@"
mv out/*.png "$W/out/"; echo "end $(date +%T)"
