# Faint trains before beginnings at Jacksonville

[Page](../../theories/current/beginnings-jacksonville.md) · [#4981](https://github.com/DenisSergeevitch/whales2human/pull/4981) · [plan](plan.md) at `554fdffcfe` · runner and scorers committed in `bb5e5f9dbc`, before any result was read. Python 3 with NumPy, SciPy, Numba, PyArrow and SoundFile. Start in the root of the repository. `CLICKS` holds `JAX2020-495.parquet` from the [T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes), SHA-256 in [inputs.sha256](inputs.sha256). `WORK` and `OUT` are empty folders outside the repository.

```sh
python3 experiments/jacksonville-beginnings/run.py check CLICKS
python3 experiments/jacksonville-beginnings/run.py pick CLICKS WORK
python3 experiments/jacksonville-beginnings/run.py cut WORK 6
python3 experiments/jacksonville-beginnings/run.py search CLICKS WORK OUT 4
python3 experiments/jacksonville-beginnings/run.py around CLICKS OUT
cp -r OUT results
python3 experiments/jacksonville-beginnings/score.py
python3 -I experiments/jacksonville-beginnings/recount.py
python3 experiments/jacksonville-beginnings/score.py experiments/turn-to-starter/results BLE2018-384
python3 experiments/jacksonville-beginnings/second_check.py CLICKS WORK results
```

The score and the recount run from the published tables in a second. Expected: calibration fails, 111 of 129 planted trains at 5.8 dB found and 13 of 129 with nothing planted; 105 of 181 finds; corrected share 53.3%; both votes "search not calibrated here". The Blake replay reproduces T-3944's calibration and the 48.3% corrected share. The second program agrees on every find among 172 beginnings and 1,154 turned directions.

[files.csv.gz](files.csv.gz) lists the 148 recordings that were cut, with the MD5 of the archive. The listing of the deployment, 1,353 files, matched the digest in the plan. `power.py` and `power.txt` are the sensitivity check made before scoring. `run.py` only sets the recorder name and the archive folder; every search, planted train and rhythm rule is T-3944's program, unchanged.

The published tables take the mast as upright. A ship-suggested lean of about 7.5 degrees has not been checked. These dates were already opened for other questions.
