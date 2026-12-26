#!/bin/bash
# software pictures in Linux (WSL), for when the graphics card is taken: tools/shot_soft.sh title,build,night3 [WxH]          SECS=900: more than about two pictures of late days, MORE="--zoom=30 --woes=1": further words for the game
# without edge smoothing (msaa): the software renderer gives the sheet of air no depth with it, and the whole colour of the night, the haze and the pools of light would be missing
cd "$(dirname "$0")/.."; R="${2:-1600x900}"; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
C=$(cd game; timeout 30 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
(cd game; "$G" --headless --path . --export-pack "Linux" ../out/hex.pck -- --x 2>&1 | grep -iE "^.*error" | head -5)
W="$(cygpath -m "$PWD" | sed 's#^\([A-Za-z]\):#/mnt/\L\1#')"
export SECS=${SECS:-275} WSLENV=SECS:LP; MSYS_NO_PATHCONV=1 timeout $((SECS + 5)) wsl.exe -d Ubuntu -e bash "$W/tools/linux_run.sh" "$W/out/hex.pck" "$R" "--shot=$1" --look=msaa:0 $MORE 2>&1 | grep -vE "^$|WARNING: Started|SILENCE_ROOT|setup2|Godot Engine|Vulkan 1" | sed -u "s/^/[$(date +%T)] /" | head -${LINES_MAX:-25}
date +%T; for n in ${1//,/ }; do MSYS_NO_PATHCONV=1 wsl.exe -d Ubuntu -e bash -c "mv ~/hexrun_$(basename "$PWD")/out/hex_$n.png '$W/out/'"; done
