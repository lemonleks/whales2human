#!/bin/sh
# Every command of the third test, in order: sh run_real.sh SOUND    (SOUND: an empty folder outside of the repository, a few MB)
# Needs numpy, scipy, pandas, numba, soundfile and numcodecs. About 2.5 GB of public recordings pass through, one at a time; four processes, about an hour and a half.
set -e; S=$1; P=${PYTHON:-python3}; export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1; L=${L:-close.csv}; T=${T:-real}
# before the plan was public: $P run_real.py check; L=real-rehearsal.csv T=real-rehearsal sh run_real.sh SOUND
$P run_real.py mix $L "$S" 4
$P run_real.py tables $L "$S" $T
$P count_real.py $L $T > $T/count.txt
$P recount_real.py $T > $T/recount.txt
