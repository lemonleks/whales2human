# T-1374 · Neighboring gaps in a call

[Result](../../theories/current/inner-clock.md) · [Plan](plan.md) · [T-1374 follow-up (#2314) plan](quantization-plan.md) · [T-1374 follow-up (#2314) result](quantization-results.md) · Why: [plan](why-plan.md), [second plan](why-plan-2.md) · [Saved output](results/)

Python 3.11 or newer with NumPy, SciPy and pandas. Tested on 3.14.11, 2.5.5, 1.18.1 and 3.1.2. `check.py` needs only the standard library. Download the four tables into a folder `D` outside the checkout: [S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues) and [S19A](../../SOURCES.md#s19a-retagged-deployment). `score.py` checks their digests.

```sh
curl -fLsS "https://osf.io/download/9hwmj/?version=2" -o "$D/S02.csv"
curl -fLsS https://osf.io/download/hvj6k/ -o "$D/S782M.csv"
curl -fLsS https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv -o "$D/S01.csv"
curl -fLsS https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/S19A.csv"
python3 -I experiments/inner-clock/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv" --planted
python3 -I experiments/inner-clock/score.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv" --real
python3 -I experiments/inner-clock/rivals.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv"
python3 -I experiments/inner-clock/check.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv"
for p in "why.py --simulate" "why.py --real" noise.py types.py endings.py; do
    set -- $p
    python3 -I "experiments/inner-clock/$1" "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv" "$D/S19A.csv" $2
done
python3 -I experiments/inner-clock/why_check.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv"
python3 -I experiments/inner-clock/endings_check.py "$D/S02.csv" "$D/S782M.csv" "$D/S01.csv"
```

Expect a scatter of 3 ms found in .980 of planted sets and 0 ms in .050. The real run and the second program both print D of +0.0539, +0.1850 and +0.0611. The rival check prints +0.0933 for one identified whale at a time. A negative `click scatter` means that no clock scatter fits. For uneven Pacific calls on held-out dates `why.py` prints a gain of +0.0653 for Tilt. `endings.py` prints D of +0.002 for long even calls and .493 against .183 for a slow last gap. Each takes under a minute.


## T-1374 follow-up (#2314): millisecond quantization

The deterministic bound and its limits are in [the result](quantization-results.md). The [post hoc review plan](quantization-review-plan.md) covers the phase draws and tighter enclosure. Run these checks with `$S02_CSV` set to the pinned S02 v2 table and the numerical libraries configured for one thread:

~~~sh
python -I -X utf8 experiments/inner-clock/quantization.py "$S02_CSV"
python -I -X utf8 experiments/inner-clock/quantization.py --self-test
python -I -X utf8 experiments/inner-clock/quantization-check.py "$S02_CSV"
python -I -X utf8 experiments/inner-clock/quantization-review.py "$S02_CSV"
python -I -X utf8 experiments/inner-clock/quantization-review.py "$S02_CSV" --check
python -I -X utf8 experiments/inner-clock/quantization-median-audit.py "$S02_CSV"
~~~
