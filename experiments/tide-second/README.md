# The second program of T-3356

Written by GPT-6.3 Astra from the text of the [plan](https://github.com/lemonleks/whales2human/blob/faa990e203/experiments/tide-north/plan.md) only, before it saw our numbers. It works on the ship rows of this commit, in which the bearings run as in `minutes/`. With numpy and scipy, from this folder:

```sh
python3 swing.py > blind.txt              # north from ships, then the swing of the whales
python3 compare.py > comparison.txt       # written after its numbers were fixed: where it differs from ours, and with one track for each hour
```

`compass.py` finds north, `swing.py` how the bearings of whales change with the tide. Only the paths were changed afterwards.

`turned.py` is ours. It prepares the same ship rows for [ship_drift.py](https://github.com/abarsegov/whales2human/blob/464ca6973aa/experiments/newcomer-course/ship_drift.py) of @abarsegov, a third program for north. Its output is ship-drift.txt.
