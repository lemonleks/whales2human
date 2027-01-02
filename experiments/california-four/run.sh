#!/bin/sh
# Every command of this test, in order: sh run.sh SOUND    (SOUND: an empty folder outside of the repository)
# Needs numpy, scipy, pandas, numba, soundfile and numcodecs. 68 GB of public recordings pass through, one at a time; four processes, about an hour.
set -e; S=$1; P=${PYTHON:-python3}; export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1; L=${L:-test.csv}; T=${T:-new}; U=..
# before the plan was public:
# $P choose_test.py T3412_SCREENS test.csv; $P known.py known_lines.csv.gz > known.txt; L=rehearsal.csv T=rehearsal WEATHER=1 sh run.sh SOUND
# after it
$P read_both.py $L "$S" 4
$P read_both.py tables "$S" $T
for v in first new; do                                       # the two numbers of the ground, by the programs of T-3821 and T-3987
  $P grounds.py $U/two-numbers/two_numbers.py "$S/$v-whales.csv" "$S/$v-courses.csv" "$S/mended/ground-$v"/p_*.pkl
  $P grounds.py $U/two-numbers/two_numbers.py minutes "$S/$v-minutes.csv" "$S/mended/ground-$v"/p_*.pkl
  $P grounds.py $U/two-numbers/beside.py "$S/$v-beside.csv" "$S/mended/ground-$v"/p_*.pkl
  $P grounds.py $U/rocky-islands/who_counts.py "$S/$v-whales.csv" "$S/$v-minutes.csv" "$S/$v-beside.csv" "$T/ground-$v.csv"
done
# the weather only after the tables above are public
if [ -n "$WEATHER" ]; then
  $P $U/echo-and-waves/weather.py $T/mended/weather_in.csv $T/mended/weather.csv
  $P count_here.py $L $T > $T/count.txt
  $P recount_here.py $L $T > $T/recount.txt
fi
# afterwards, no vote
# $P after_here.py $L $T > after_here.txt; $P beats_check.py $T > beats_check.txt; $P two_heard.py > two_heard.txt; $P ship_rows.py sound $L ship_rows.csv.gz; $P ship_rows.py count $L $T > ship_rows.txt; $P covered_days.py $L $T > coverage.txt; $P figure_here.py $L $T california-test.png
