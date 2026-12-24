#!/bin/bash
# the Linux half of tools/hits.sh: <project> <WxH, or headless> <names> <threads>
W="$1"; R="$2"; D=~/hexhits; [ "$R" = headless ] && D=~/hexhits_dry; D=$D/$(basename "$(dirname "$W/x")"); mkdir -p $D/out; cd $D; trap "rm -f $D/godot.pck" EXIT          # a folder for each copy of the game: another one that starts meanwhile would lay its own game under this one
[ -L godot ] && rm godot; [ -e godot ] || ln ~/hexrun/godot godot; rm -f out/*.png; cp "$W/out/hits.pck" godot.pck; echo "start $(date +%T)"
if [ "$R" = headless ]; then timeout 170 nice -n 15 ./godot --headless --fixed-fps 60 -- --cold "--shot=$3" --out=$D/out; echo "ended with $?"; exit; fi
export VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json WAYLAND_DISPLAY= LP_NUM_THREADS=$4
timeout 540 xvfb-run -a -s "-screen 0 ${R}x24" nice -n 15 ./godot --fixed-fps 60 --audio-driver Dummy --rendering-driver vulkan --windowed --resolution "$R" -- --cold "--shot=$3" "--out=$D/out"
mv out/*.png "$W/out/"; echo "end $(date +%T)"
