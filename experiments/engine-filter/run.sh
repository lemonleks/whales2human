#!/bin/sh
# Every command of this test, in order: sh run.sh SOUND    (SOUND: an empty folder outside of the repository, about 250 MB)
# Needs numpy, scipy, pandas, numba, soundfile and numcodecs. About 3.5 GB of public recordings pass through, one at a time; four processes, about an hour and a half.
set -e; S=$1; P=${PYTHON:-python3}; export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1; L=${L:-test.csv}; T=${T:-new}
# before the plan was public:
# $P choose.py ships.csv test.csv > choose.txt; $P donors.py whales.csv > donors.txt; $P engine_filter.py; L=rehearsal.csv T=rehearsal sh run.sh SOUND
$P run_test.py truth whales.csv "$S" 4
$P run_test.py read $L "$S" 4
$P run_test.py mix $L "$S" 4
$P run_test.py tables $L "$S" $T
$P count.py $L $T > $T/count.txt
$P recount.py $T > $T/recount.txt
