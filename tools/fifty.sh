#!/bin/bash
# whole long runs side by side, headless: tools/fifty.sh fair 1 6 [more args]     seeds 1 to 6 in two parts; out/fifty.txt says how far each came
cd "$(dirname "$0")/.."; S=$1; A=$2; B=$3; shift 3; M=$(((A + B) / 2)); export SECS=${SECS:-14000}
bash tools/bot50.sh $S $A --runs=$((M - A + 1)) "$@" > /dev/null & [ $B -gt $M ] && bash tools/bot50.sh $S $((M + 1)) --runs=$((B - M)) "$@" > /dev/null & wait
cat out/$S$A${TAG}.txt out/$S$((M + 1))${TAG}.txt | grep -aE "^RUN" | cut -c1-420
