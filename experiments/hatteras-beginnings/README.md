# Faint trains before beginnings at Cape Hatteras

[Page](../../theories/current/beginnings-hatteras.md) · [#4988](https://github.com/DenisSergeevitch/whales2human/pull/4988) · [plan](plan.md) at `84e5587fc5` · runner and scorers committed in `29f8a20877`, before any result was read. Python 3 with NumPy, SciPy, Numba, PyArrow and SoundFile. Start in the root of the repository. `CLICKS` holds `HAT2018-501.parquet` from the [T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), SHA-256 in [inputs.sha256](inputs.sha256). `WORK` and `OUT` are empty folders outside the repository.

```sh
python3 experiments/hatteras-beginnings/run.py check CLICKS
python3 experiments/hatteras-beginnings/run.py pick CLICKS WORK
python3 experiments/hatteras-beginnings/run.py cut WORK 6
python3 experiments/hatteras-beginnings/run.py search CLICKS WORK OUT 4
python3 experiments/hatteras-beginnings/run.py around CLICKS OUT
python3 experiments/hatteras-beginnings/score.py OUT
python3 -I experiments/hatteras-beginnings/recount.py OUT
python3 experiments/hatteras-beginnings/score.py experiments/turn-to-starter/results BLE2018-384
python3 experiments/hatteras-beginnings/second_check.py CLICKS WORK OUT
```

Without the sound, score the published tables in `results/`:

```sh
python3 experiments/hatteras-beginnings/score.py
python3 -I experiments/hatteras-beginnings/recount.py
```

The score and the recount run from the published tables in a second. Expected: calibration fails, 116 of 150 planted trains at 5.8 dB found and 22 of 150 with nothing planted; 159 of 214 finds; corrected share 70.6%; both votes "search not calibrated here". The Blake replay reproduces T-3944's calibration and the 48.3% corrected share. The second program agrees on every find among 200 beginnings and 1,377 turned directions.

[files.csv.gz](files.csv.gz) lists the 178 recordings that were cut, with the MD5 of the archive. The listing of the deployment, 4,671 files, matched the digest in the plan. `power.py` and `power.txt` are the sensitivity check made before scoring. `run.py` checks the inputs and sets the recorder name and the archive folder; every search, planted train and rhythm rule is T-3944's program, unchanged.

The planted check was written down before any share. These dates were already opened for other questions. The search uses the published T-2986 directions. Half the followed clicks moved by 10 degrees or more after the direction correction. 75 of the 214 beginnings sit on days of empty kind.

## Input pins, revised 30 December 2026

[inputs.sha256](inputs.sha256) keeps all 25 checksums as they were written before scoring. `run.py check` compares 23 of them with the files in use: every table, every program, the two method texts of T-3944 and `lean.txt`. A difference stops the run.

The other two pins are for the guides [tools/whale-minutes.md](../../tools/whale-minutes.md) and [tools/whale-north.md](../../tools/whale-north.md). No program reads them, and they are edited over time. `run.py check` skips them. This optional command compares both pins with the text at `8eceb7bbb2`, the `main` revision the plan was based on, and says whether a guide has been edited since:

```sh
python3 experiments/hatteras-beginnings/run.py guides
```

It needs that revision in the local git history. The [pinned text of whale-minutes.md](https://github.com/DenisSergeevitch/whales2human/blob/8eceb7bbb24ce91930b75a7c737e2b0a26f79d09/tools/whale-minutes.md) and [of whale-north.md](https://github.com/DenisSergeevitch/whales2human/blob/8eceb7bbb24ce91930b75a7c737e2b0a26f79d09/tools/whale-north.md) can also be read online. See [notes.md](notes.md) for why this changed.
