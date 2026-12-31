# Donor whales in the T-4957 calibration at `SAV2019-679`

Sensitivity analysis. [Result](../../theories/current/beginnings-savannah-later.md#sensitivity-to-the-donor-whales) · [#5123](https://github.com/DenisSergeevitch/whales2human/pull/5123) · [plan](plan.md) at `de88671df6` · runner, scorers and [notes](notes.md) committed in `0424334183`, before any crossed pair was planted. The original verdict of [T-4957](../savannah-later/README.md), 106 of 126 and calibration holds, is unchanged.

## From the published tables

Start in the root of the repository. `score.py` needs NumPy; the other two need only Python 3.

```sh
python3 experiments/savannah-donors/score.py
python3 -I experiments/savannah-donors/recount.py
python3 -I experiments/savannah-donors/after.py
```

Expected, as in [output.txt](output.txt) and [recount.txt](recount.txt): 1,884 of 2,520 pairs kept and 1,662 found; donor contrast +30.8 points against host contrast +2.7, main source donors; 88.0% with each donor once; 78.6% without 2020-08-17; verdict fragile. [after.txt](after.txt) holds looks chosen after the score.

## From the sound

Python 3 with NumPy, SciPy, Numba, PyArrow and SoundFile (run with 3.12.3, 2.5.5, 1.18.1, 0.68.1, 27.0.0 and 0.14.0). `CLICKS` holds `SAV2019-679.parquet` from the [T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes). `WORK` and `OUT` are empty folders outside the repository. The cut downloads 132 recordings (3.15 GB) and keeps 2.3 GB. The crossed search takes about five minutes on four cores.

```sh
python3 experiments/savannah-donors/run.py check CLICKS
python3 experiments/savannah-donors/run.py pick CLICKS WORK
python3 experiments/savannah-donors/run.py cut WORK 6
python3 experiments/savannah-donors/run.py rebuild WORK OUT 4
python3 experiments/savannah-donors/run.py cross WORK OUT 4
python3 experiments/savannah-donors/score.py OUT
python3 -I experiments/savannah-donors/recount.py OUT
python3 experiments/savannah-donors/second_check.py CLICKS WORK OUT 4
```

Expected: [rebuild.txt](rebuild.txt), with 106 of 126 and no differing row, and [second-check.txt](second-check.txt), with 199 of 200 finds in agreement. No step needs a manual decision.

## Files

- [inputs.sha256](inputs.sha256) pins the programs of T-3944, the tables of T-2986 and T-4957 and the click file. The recordings are those of [`files.csv.gz`](../savannah-later/files.csv.gz) that hold a host or a donor.
- [results/pairs.csv.gz](results/pairs.csv.gz) has one row for each of the 2,520 pairs: whether T-4957 used it, why it was excluded, and the score, degrees off and clicks at 5.8 dB beside the score and degrees off with nothing planted.
- [results/donors.csv](results/donors.csv) describes the 20 donors. `clicks_50s` counts planted clicks in the 50 searched seconds.

Sound: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences, NOAA NCEI. Clicks by @lemonleks ([T-2986](../../tools/whale-minutes.md)). Search by @codeproger ([T-3944](../../theories/current/already-clicking.md)). No sound is published.
