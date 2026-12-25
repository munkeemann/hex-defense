#!/bin/bash
# the blows of the towers: tools/hits.sh hits_ballista,hits_cannon [WxH] -> out/hex_hits_<tower>.png (four moments each); "hits_all" = all twelve
# tools/hits.sh check: rules, leftovers and cost, no picture (a minute). tools/hits.sh dry: all twelve scenes without drawing them, only to find errors (ten seconds)
# Software pictures in Linux (WSL): no graphics card, no window, no export. It works in a folder of its own there, so it can run beside tools/shot_soft.sh. New models and sounds must be imported before.
cd "$(dirname "$0")/.."; R="${2:-600x440}"; G="$(cygpath -m "$HOME")/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"; W="$(cygpath -m "$PWD" | sed 's#^\([A-Za-z]\):#/mnt/\L\1#')"; export MSYS_NO_PATHCONV=1
clean() { awk -f tools/errs.awk | grep -vE "^\s*$|WARNING: |SILENCE_ROOT|setup2|Godot Engine|Vulkan 1|screen size is bogus|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|leaked|Unreferenced|steady_locale|hud.gd:4[245]" | head -${LINES_MAX:-400}; }
if [ "$1" = turn ]; then python tools/pack.py out/hits.pck && wsl.exe -d Ubuntu -e bash "$W/tools/hits_linux.sh" "$W" "$2" "$3" ${LP:-2}; exit; fi          # its turn has come: with the scripts as they are now
C=$(cd game; timeout 60 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
case "$1" in
	check) python tools/quiet.py ${SECS:-200} bash tools/hits.sh turn headless hits_check 2>&1 | clean;;
	dry) python tools/quiet.py ${SECS:-200} bash tools/hits.sh turn headless hits_warm,hits_all 2>&1 | grep -v "  drawn\|posed" | clean;;
	*) python tools/quiet.py ${SECS:-560} bash tools/hits.sh turn "$R" "$1" 2>&1 | clean;;
esac
