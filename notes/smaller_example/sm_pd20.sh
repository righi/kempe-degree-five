#!/bin/sh
# finish the 4-connected order-20 census of planar_donly (slices 444..479 of 480 were never run); same binary pd, same call
D=$(cd "$(dirname "$0")" && pwd); PD=${PD:-./pd}   # our earlier census program, not included here
P=${PLANTRI:-plantri}; T0=$(date +%s)
seq 444 479 | xargs -P 6 -I{} sh -c "$P -c4 -a 20 {}/480 2>/dev/null | $PD 100 37 > $D/out/c4_20.{}.out"
echo "c4 20 slices 444..479 wall $(( $(date +%s) - T0 )) s" >> $D/out/times.txt
