#!/bin/sh
# Every command of this test, in order: sh run.sh SOUND    (SOUND: an empty folder outside of the repository)
# Needs numpy, scipy, pandas, numba, soundfile and numcodecs. 47 GB of public recordings pass through, one at a time; four processes, about two hours.
set -e; S=$1; P=${PYTHON:-python3}; export OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1; U=..; W="$P places_six.py"
# before the plan was public: look_here.py list, read; look_again.py enough, more, read; choose_here.py test.csv
$P read_here.py test.csv "$S/read" 4
$P read_here.py tables "$S/read" new
for v in first new; do                                       # the two numbers of the ground, by the programs of T-3821 and T-3987
  $W $U/two-numbers/two_numbers.py "$S/$v-whales.csv" "$S/$v-courses.csv" "$S/read/ground-$v"/p_*.pkl
  $W $U/two-numbers/two_numbers.py minutes "$S/$v-minutes.csv" "$S/read/ground-$v"/p_*.pkl
  $W $U/two-numbers/beside.py "$S/$v-beside.csv" "$S/read/ground-$v"/p_*.pkl
  $W $U/rocky-islands/who_counts.py "$S/$v-whales.csv" "$S/$v-minutes.csv" "$S/$v-beside.csv" "new/ground-$v.csv"
done
# the weather only after the tables above are public
if [ -n "$WEATHER" ]; then
  $P $U/echo-and-waves/weather.py new/weather_in.csv new/weather.csv
  $P count_six.py test.csv new > new/count.txt
  $P recount_six.py test.csv new > new/recount.txt
  # after the count: the half-minutes of ships out of steps 2 and 4, too, as plan.md says (about fifteen minutes of reading)
  $P clean_again.py read test.csv new "$S/again" 4
  $P clean_again.py table "$S/again" new/clicks.csv.gz
  $P count_clean.py test.csv new/clicks.csv.gz > new/count_clean.txt
  $P recount_clean.py test.csv new/clicks.csv.gz > new/recount_clean.txt
  $P waves_clean.py test.csv new > waves_clean.txt
  $P recount_waves.py test.csv new > recount_waves.txt
  $P beats_clean.py new > beats_check.txt
  $P figure_six.py test.csv new six-regions.png
fi
