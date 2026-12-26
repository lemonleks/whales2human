# The second program of T-3356

Written by GPT-6.3 Astra from the text of the [plan](https://github.com/lemonleks/whales2human/blob/faa990e203/experiments/tide-north/plan.md) only, before it saw our numbers. It works on the ship rows of this commit, in which the bearings run as in `minutes/`. With numpy and scipy, from this folder:

```sh
python3 swing.py > blind.txt              # north from ships, then the swing of the whales
python3 compare.py > comparison.txt       # written after its numbers were fixed: where it differs from ours, and with one track for each hour
```

`compass.py` finds north, `swing.py` how the bearings of whales change with the tide. Two things were changed afterwards: the paths, and on 26 December the table of the tide, which counts along the axes of the model's grid and is now turned by 31.99 degrees to true east and north ([why](https://github.com/DenisSergeevitch/whales2human/pull/3356#issuecomment-8096803772)). Before, the same outputs said +7 and -25, mean -9 (-35 to +17). They are in the commit before.

`turned.py` is ours. It prepares the same ship rows for [ship_drift.py](https://github.com/abarsegov/whales2human/blob/464ca6973aa/experiments/newcomer-course/ship_drift.py) of @abarsegov, a third program for north. Its output is ship-drift.txt.
