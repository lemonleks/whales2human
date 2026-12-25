# Is one whale ever read as two, because it turned?

[Page](../../discoveries/turned-whale.md), [plan](plan.md). Python 3.11 or later with numpy, scipy and matplotlib, no audio. A minute:

```sh
cd experiments/turned
python3 turned.py score test          # the planned score
python3 turned.py score 2022          # the season on which the rules were made
python3 turned.py limit               # how many errors would make the link. Seconds
python3 -I recount.py                 # second program, and other rules
python3 figure.py spacing-by-parts.png
```

Expect **r = 3.9% (1.7% to 6.6%) by time, 0.8% (0.0% to 2.2%) by loudness, EXCLUDED** ([output](test.txt)). No step needs a manual decision.

[`judged.csv`](judged.csv), made by `judged.py`, holds every judged track once by time and once by loudness: the peaks of both parts, the share of quick clicks and how it was read.

**From the audio.** `pull.py` reads the clicks of every track again from the recordings of [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). It needs the click tables of [`../aeon`](../aeon). About 4,900 files, an hour. Then `turned.py read` makes `parts.csv.gz`, `gaps.py` makes `gaps.csv`, `follow.py` makes `follow.csv`.
