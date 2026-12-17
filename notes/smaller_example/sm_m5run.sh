#!/bin/sh
# usage: sm_m5run.sh N MOD PAR MODE  -> plantri -m5 -a N res/MOD | sm_n32 MODE  (MODE N: only graphs that are NOT internally 6-connected)
# output out/m5_N_MODE_res_of_MOD.txt written to .tmp and renamed when the part is complete; completed parts are skipped
D=$(cd "$(dirname "$0")" && pwd); P=${PLANTRI:-plantri}   # path to a plantri 5.x binary
N=$1; MOD=$2; PAR=$3; MODE=$4; T0=$(date +%s)
seq 0 $((MOD-1)) | xargs -P $PAR -I{} sh -c "[ -f $D/out/m5_${N}_${MODE}_{}_of_$MOD.txt ] || { $P -m5 -a $N {}/$MOD 2>$D/out/m5_${N}_${MODE}_{}_of_$MOD.pl | $D/sm_n32 $MODE > $D/out/m5_${N}_${MODE}_{}_of_$MOD.tmp && mv $D/out/m5_${N}_${MODE}_{}_of_$MOD.tmp $D/out/m5_${N}_${MODE}_{}_of_$MOD.txt; }"
echo "m5 $N mode $MODE mod $MOD wall $(( $(date +%s) - T0 )) s" >> $D/out/times.txt
