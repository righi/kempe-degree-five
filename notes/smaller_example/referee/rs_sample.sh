#!/bin/sh
# rs_sample.sh N PROB SEED : random sample of plantri -c4 -a N (awk rand), then rs_kempe A (all lines) and, for comparison,
# the audited program sm_n32 P on the SAME file.  Output rs_sample_N.out
P=${PLANTRI:-plantri}; N=$1
$P -c4 -a $N 2>/dev/null | awk -v p=$2 -v s=$3 'BEGIN{srand(s)} rand()<p' > /tmp/rs_samp_$N.txt
{ echo "sample n=$N prob=$2 seed=$3 lines=$(wc -l < /tmp/rs_samp_$N.txt)"; echo "rs_kempe:"; ./rs_kempe A 1 1.0 < /tmp/rs_samp_$N.txt; echo "sm_n32 P:"; ../sm_n32 P < /tmp/rs_samp_$N.txt; } > rs_sample_$N.out 2>&1
