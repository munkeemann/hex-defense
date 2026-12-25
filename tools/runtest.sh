#!/bin/bash
# proves the growing valley, no window.   tools/runtest.sh            the first three nights with real clicks, one growth, one save and load, both ends (about 1 min)
#   tools/runtest.sh --leave             leaves the game in the middle of a choice, on the way and while the land rises
#   tools/runtest.sh whole 4 [1]         all twelve nights of seed 4 through the real game, in four parts of about a minute that go on from the kept run (a number: only that part)
#   tools/runtest.sh whole3 4 [1]        the same for Three Roads: it joins roads as soon as that is offered
#   tools/runtest.sh check                 what a tester found once: one strike at the gate, the trader, leaving by day, by night and at dawn, the title (about 30 s)
#   tools/runtest.sh ally                  the castles by rank, the alliance of day 7, the ally's house, a file from before there were any (about a minute)
#   tools/runtest.sh ally --break [--pair=2]   every leader with every ally, left and taken up again at each step, pad alone, undone, lost, won (20 s to a minute for each pair)
#   tools/runtest.sh kept                  a copy of the run the owner is playing: it opens, no tower is missing, its next night can be played (half a minute). KEPT=<file>: another one
#   tools/runtest.sh bots 1 8 good,fair      runs of the bots by the rules alone: first seed, how many, which players (fair, good, big, only-archer ...); more words go on to the bot (--land=random, --hard=1.2, --long).
#   About 8 runs of one player a minute: split longer trials into several calls, at most two at once.
cd "$(dirname "$0")/.."; ME=$(basename "$PWD")          # the name of this copy: several copies are tested at once, and all share one user://
if [ "$1" = whole ] || [ "$1" = whole3 ]; then T=""; [ "$1" = whole3 ] && T=--three; S=$2; P=${3:-1 2 3 4}; for p in $P; do bash "$0" $T --seed=$S --part=$p --keep=whole${S}_$ME | grep -vE "^ok|material|at: |RID" ; done; exit; fi
if [ "$1" = bots ]; then S=$2; N=$3; W=$4; shift 4; SECS=${SECS:-110} tools/bot.sh --run --seed=$S --runs=$N --skill=$W "$@"; exit; fi
cd game; G="$HOME/OneDrive/Documents/Godot/Godot_v4.7.1-stable_win64_console.exe"
C=$(timeout 30 "$G" --headless --path . --script res://check.gd -- --x 2>&1) || { echo "$C" | grep -E "Error|BROKEN|at: GDScript"; exit 1; }
ALONE="--ally=none"; [[ "$*" == *--part=* ]] && ALONE=""          # only the whole run and "ally" meet the offer of an alliance, the others are about something else
WHAT="--runsmoke $ALONE --keep=runsmoke_$ME"; [ "$1" = check ] && { WHAT="--runcheck $ALONE --keep=runcheck_$ME --records=user://records_$ME.cfg"; shift; }
[ "$1" = ally ] && { WHAT="--allycheck --keep=allycheck_$ME"; shift; }
[ "$1" = kept ] && { shift; U="$(cygpath "$APPDATA")/Godot/app_userdata/Hex Defense"; [ -e "${KEPT:-$U/valley.run}" ] || { echo "no kept run"; echo "RUN CHECK failures: 0"; exit; }; cp "${KEPT:-$U/valley.run}" "$U/valley_kept_$ME.run"; rm -f "$U/valley_kept_$ME.run.tmp"; WHAT="--runcheck --kept --keep=kept_$ME"; }          # each with a kept run of its own: all copies of the game share one user://
O=$(timeout ${SECS:-240} "$G" --headless --path . --resolution 1600x900 -- $WHAT "$@" 2>&1); echo "$O" | grep -vE "^$|Godot Engine|StringName|string_name|RID alloc|PagedAlloc|paged_alloc|Thread object|wait_to_finish|thread.cpp|leaked|Unreferenced"
echo "$O" | grep -q "SCRIPT ERROR" && { echo "FAIL a script error, see above"; exit 1; }          # it once stopped the falls of the Crystal Gorge and no test said so
echo "$O" | grep -qE "failures: 0" || { echo "FAIL not finished, or with failures"; exit 1; }
