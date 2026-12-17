#!/bin/sh
# usage: sm_c4run.sh N MOD PAR MODE  -> plantri -c4 -a N res/MOD | sm_n32 MODE  (MODE N: only graphs that are NOT internally 6-connected)
# output out/c4_N_MODE_res_of_MOD.txt written to .tmp and renamed when the part is complete; completed parts are skipped
D=$(cd "$(dirname "$0")" && pwd); P=${PLANTRI:-plantri}   # path to a plantri 5.x binary
N=$1; MOD=$2; PAR=$3; MODE=$4; T0=$(date +%s)
seq 0 $((MOD-1)) | xargs -P $PAR -I{} sh -c "[ -f $D/out/c4_${N}_${MODE}_{}_of_$MOD.txt ] || { $P -c4 -a $N {}/$MOD 2>$D/out/c4_${N}_${MODE}_{}_of_$MOD.pl | $D/sm_n32 $MODE > $D/out/c4_${N}_${MODE}_{}_of_$MOD.tmp && mv $D/out/c4_${N}_${MODE}_{}_of_$MOD.tmp $D/out/c4_${N}_${MODE}_{}_of_$MOD.txt; }"
echo "m5 $N mode $MODE mod $MOD wall $(( $(date +%s) - T0 )) s" >> $D/out/times.txt
