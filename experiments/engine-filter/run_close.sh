#!/bin/sh
# Every command of the second test, in order: sh run_close.sh SOUND    (SOUND: an empty folder outside of the repository, about 200 MB)
# Needs numpy, scipy, pandas, numba, soundfile and numcodecs. About 2.5 GB of public recordings pass through, one at a time; four processes, about an hour and a half.
set -e; S=$1; P=${PYTHON:-python3}; export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1; L=${L:-close.csv}; T=${T:-close}
# before the plan was public:
# $P choose_close.py close.csv > choose_close.txt; $P loud_clicks.py; L=close-rehearsal.csv T=close-rehearsal sh run_close.sh SOUND
$P run_test.py truth whales.csv "$S" 4
$P run_close.py read $L "$S" 4
$P run_close.py mix $L "$S" 4
$P run_close.py tables $L "$S" $T
$P count_close.py $L $T > $T/count.txt
$P recount_close.py $T > $T/recount.txt
